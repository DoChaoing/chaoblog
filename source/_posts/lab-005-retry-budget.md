---
title: 四次尝试，十二次请求：在 Anthropic SDK 的传输层数一遍
date: 2026-12-22 09:47:00
permalink: lab/retry-budget/
categories: [源码实验]
tags: [LLM, Python, 重试, 可观测性]
track: systems
description: 从站内的一段重试代码出发，用 MockTransport 注入 429，核对 40 组请求轨迹。一次成功也可能隐藏五次传输。
---

我在本站的 [LLM API 入门文章](/2026/11/19/2026-LLMAPI入门-Messages与流式响应/)里写过一个 `range(4)` 循环。遇到 429 就等待，再调一次 `messages.create()`。把计数器放在这个函数前面，日志里是 4 次。把它挪到 SDK 交给 HTTP 传输层的位置，计数变成了 **12 次**。

两处日志都对。下面每一列是一次应用层调用，格子里是模拟服务返回的状态码。先切到「第 5 次恢复」，再把 SDK 重试调到 0。

<!-- bench -->

## 哪一层先看见 429？

用 Python 3.12、`anthropic==2.24.0`、`httpx2==2.18.1`。保留真实客户端的请求构造、错误映射和重试逻辑，把发往网络的最后一步换成 `MockTransport`。计数点在回调里。没有真实 HTTP 出网、推理或扣费。

```text
业务第 1 次 → SDK 发送 → 429 → SDK 重试 → 429 → SDK 重试 → 429
                                                       ↓
业务第 2 次 ← 应用捕获 RateLimitError ← SDK 用尽本轮额度
```

在这个版本的[同步发送循环](https://github.com/anthropics/anthropic-sdk-python/blob/2cadad6b88c0abbf225e30b9ae880b1cdb776515/src/anthropic/_base_client.py#L1396-L1400)里，关键是 `range(max_retries + 1)`。默认允许重试两次，首次尝试另计。[状态码判断](https://github.com/anthropics/anthropic-sdk-python/blob/2cadad6b88c0abbf225e30b9ae880b1cdb776515/src/anthropic/_base_client.py#L1039-L1077)把 429 视为可重试，并优先检查 `x-should-retry`。接着[剩余次数和判定结果](https://github.com/anthropics/anthropic-sdk-python/blob/2cadad6b88c0abbf225e30b9ae880b1cdb776515/src/anthropic/_base_client.py#L1456-L1471)一起决定是否再次发送。

本实验没有设置 `x-should-retry`。假设应用最多尝试 A 次、SDK 每轮最多重试 R 次，只有这两层参与，发送上限就是 `A × (1 + R)`。持续 429 才会在这个模型里用满预算。

## 早一点放弃，还是再等一次？

| 应用尝试 / SDK 重试 | 持续 429 | 第五次恢复时每轮发送数 | 最后结果 |
|---|---:|---|---|
| 4 / 2 | 12 | 3 + 2 | 成功 |
| 4 / 0 | 4 | 1 + 1 + 1 + 1 | 失败 |
| 2 / 2 | 6 | 3 + 2 | 成功 |
| 5 / 0 | 5 | 1 + 1 + 1 + 1 + 1 | 成功 |

第二行能解释一个常见误判：关掉内层重试以后，故障注入测试反而失败。原来的测试实际上允许了更多次发送。比较重试策略时，先让双方得到相同的**总发送预算**。

再做一个对照：试试 [2 × 3](/lab/retry-budget/?lab=systems&v=2.2.1#play) 和 [3 × 2](/lab/retry-budget/?lab=systems&v=3.1.1#play)。两者上限都是 6，第 5 次都成功。前者应用只经历一次 `RateLimitError`，后者经历两次。若熔断器只围在 `messages.create()` 外面，它看到的故障样本也不同。

## 给原来的例子做一次最小修正

若需求是「一轮推理最多交给传输层四次」，最简单的实现是让 SDK 单独管理这四次机会：

```python
import anthropic

client = anthropic.Anthropic(max_retries=3, timeout=15.0)

def ask(model, messages):
    return client.messages.create(model=model, max_tokens=512, messages=messages)
```

这个例子里没有应用循环。`timeout=15.0` 约束底层请求的超时行为，无法保证包含退避和多次发送的整项任务在 15 秒内返回。若要跨模型、工具和队列统一控制，应用更适合接管预算，显式设 `max_retries=0`。

我会在任务上存一份到期时间和剩余发送次数。每次发起调用前检查两者，退避时遵循服务端的等待提示；如果等待后已经来不及完成，就返回可恢复状态，避免再发一轮。队列重投要读回这份记录。若每次重投都重新得到四次机会，原来的上限只在单次消费内有效。

有两件事值得单独记日志：

- **调用方**：任务号、业务尝试序号、剩余期限、最终异常。用于解释用户等了多久。
- **传输层**：同一任务号、发送序号、状态码、服务端请求 ID（如果有）。用于区分 SDK 内部消化的限流和应用看见的失败。请求正文和密钥不进入这份日志。

## 下载原始轨迹

下载 [retries.py](/lab/files/retries.py)，用 [uv](https://docs.astral.sh/uv/) 运行。脚本把每次 `messages.create()` 对应的传输记录放进一个子数组。默认两次重试那一组有意省略了参数，以便检测 SDK 默认值。

```sh
uv run --python 3.12 retries.py > observed.json
python3 -c 'import json; print([r["groups"] for r in json.load(open("observed.json")) if r["attempts"] == 4 and r["retries"] == 2])'
```

```text
持续限流  [[429,429,429], [429,429,429], [429,429,429], [429,429,429]]
中途恢复  [[429,429,429], [429,200]]
```

[40 组记录](/lab/files/retries.json)覆盖 1–5 次应用尝试、0–3 次 SDK 重试和两种服务行为。实验跳过实际等待，把恢复条件固定在**第几次发送**。真实服务通常按时间窗口恢复，因此这里不能比较退避策略的延迟或真实成功率。传输层的尝试次数也无法直接换算成计费次数。

最后一个边界：如果失败发生在工具已经写入、客户端尚未拿到结果的时刻，控制次数无法决定能否重放。那需要单独回答[这次写入到底提交了吗](/lab/agent-recovery/)。
