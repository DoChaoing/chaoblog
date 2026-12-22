---
title: Agent 只走两步，为什么查了六次？读 smolagents 的执行循环
date: 2026-12-22 09:48:00
permalink: lab/agent-steps/
categories: [源码实验]
tags: [Agent, smolagents, Tool Calling]
track: agent
description: 给 ToolCallingAgent 装两个计数器。32 组离线运行里，有两次生成和查询次数完全相同，结束状态却相反。
---

我给 `ToolCallingAgent` 设置了 `max_steps=2`。任务结束，查表函数被调了 **6 次**，模型的 `generate()` 被调了 **3 次**，屏幕上还有一段回答。任务成功了吗？

先把步数从 2 拨到 3，其他参数别动。留意时间线最右边的圆点，看看下方的「兜底」变成了什么。

<!-- bench -->

## 两次运行，只差最后一个事件

我固定了模型的行为：前两轮每轮查三条记录，第三轮调用内置的 `final_answer`。框架、工具分派和内存记录都走 smolagents 1.26.1 的实现。脚本替代模型推理，让两次运行都走到同一个分岔口。

| 步数上限 | 生成 1 | 生成 2 | 生成 3 | `RunResult.state` |
|---:|---|---|---|---|
| 2 | 查 1-0 至 1-2 | 查 2-0 至 2-2 | 无工具的兜底摘要 | `max_steps_error` |
| 3 | 查 1-0 至 1-2 | 查 2-0 至 2-2 | 调用 `final_answer` | `success` |

两次都有输出，连生成次数都一样。若监控只统计「最终返回了一段文字」，第一行也会算进成功率。更隐蔽的是，第二行走了内置工具，所以这里刻意把**业务查询次数**和**所有工具调用次数**分开了。

## 沿执行路径读四处源码

下面的行号都固定到与本次安装包一致的提交 `8c31c0f`。

1. [外层循环](https://github.com/huggingface/smolagents/blob/8c31c0f02d0872039df52edfb39f54badbc5a2d7/src/smolagents/agents.py#L540-L611)在进入下一轮前检查 `step_number <= max_steps`。每轮创建一个 `ActionStep`，无论这一轮发出几个工具请求，`finally` 只递增一次步号。
2. [ToolCallingAgent 取回一条模型消息](https://github.com/huggingface/smolagents/blob/8c31c0f02d0872039df52edfb39f54badbc5a2d7/src/smolagents/agents.py#L1309-L1345)，消息里的 `tool_calls` 是列表。[分派代码](https://github.com/huggingface/smolagents/blob/8c31c0f02d0872039df52edfb39f54badbc5a2d7/src/smolagents/agents.py#L1416-L1434)对单调用直接执行，对多调用提交线程池。把线程数改成 1 也能依次执行完三个查询。
3. 若循环结束仍未交卷，[超限处理](https://github.com/huggingface/smolagents/blob/8c31c0f02d0872039df52edfb39f54badbc5a2d7/src/smolagents/agents.py#L625-L638)调用 `provide_final_answer`。它从历史构造提示，再调一次 [model.generate(messages)](https://github.com/huggingface/smolagents/blob/8c31c0f02d0872039df52edfb39f54badbc5a2d7/src/smolagents/agents.py#L810-L850)。这次没有传工具清单。
4. [run 的返回分支](https://github.com/huggingface/smolagents/blob/8c31c0f02d0872039df52edfb39f54badbc5a2d7/src/smolagents/agents.py#L523-L538)会检查最后一条记忆中的错误。开启 `return_full_result=True`，调用方才能直接读到这里讨论的 `state`。

```text
第 2 步结束，已拿到六行数据
  ├─ 还允许走一步 → 生成工具请求 → final_answer → success
  └─ 步数用完了   → 汇总已有历史 → 仍返回文本   → max_steps_error
```

这里的 `success` 只说明框架按正常路径结束。若模型提前交卷，漏查了一行，业务验收仍应失败。

## 怎么知道工具真的执行了

只数模型输出的 `tool_calls` 会把被拒绝的调用也算进去。我在 `lookup()` 入口写入线程安全队列，运行结束后排序比对所有键。并发任务完成的先后顺序可以变化，但缺一条或重复一条都应让测试失败。

```python
keys = sorted(seen.get() for _ in range(seen.qsize()))
expected = [f"{s}-{i}" for s in range(1, rounds + 1) for i in range(width)]
assert keys == expected
```

这里在 `run()` 返回、工作线程结束后才读取队列。第二个计数器放在模拟模型的 `generate()` 入口。它记录的是框架调用模型适配器的次数；接入带重试的 HTTP 客户端后，还需要[第三个计数器](/lab/retry-budget/)。

## 如果业务只允许四次查询

下一轮可能一次提出三项查询。此时已用三次，只剩一次。执行第一项再拒绝其余两项，会得到一个缺行的数据集。我会先确定业务能否接受部分结果。对需要整批比对的任务，在**提交线程池之前**检查整批并预留额度；拒绝就把缺口返回给规划器。

```python
def reserve_batch(calls, budget, lock):
    # 假设工具名、参数、权限已通过检查；budget 属于同一次任务。
    cost = sum(call.function.name == "lookup" for call in calls)
    with lock:
        if cost > budget["remaining"]:
            return False
        budget["remaining"] -= cost
        return True
```

这是单进程的预算设计草图。跨进程要让所有执行器争用同一份原子额度；恢复时还要知道某一批是否已扣过。即便只执行了一次写工具，响应丢失后也有另一层问题：参考[工具已提交，Agent 却没记住结果](/lab/agent-recovery/)。

## 复现与反驳

下载 [steps.py](/lab/files/steps.py)，安装 [uv](https://docs.astral.sh/uv/) 后执行。脚本声明了依赖，首次运行需要下载包，无需 API 密钥。

```sh
uv run --python 3.12 steps.py > observed.json
python3 -c 'import json; print([r for r in json.load(open("observed.json")) if r["width"] == 3 and r["finish"]])'
```

[32 组原始记录](/lab/files/steps.json)覆盖 4 种步数、4 种查询宽度和两种结束脚本。网页按同一规则计算，测试逐项核对记录。我又把 `max_tool_threads=1` 传给构造器重新运行，32 组的查询键集合、生成事件和结束状态均与默认配置相同。这项对照没有测耗时。

本次关闭规划、流式输出和外部重试。若开启 `planning_interval`，[规划分支](https://github.com/huggingface/smolagents/blob/8c31c0f02d0872039df52edfb39f54badbc5a2d7/src/smolagents/agents.py#L549-L567)还会单独生成计划。因此「步数加一」只能解释这组耗尽步数的轨迹，不能拿来给任意 Agent 估算账单。
