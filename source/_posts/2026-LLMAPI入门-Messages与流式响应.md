---
title: LLM API 调用入门：messages、流式响应与错误处理
date: 2026-11-19 09:00:00
categories:
  - AI 学习路线
tags:
  - LLM
  - API
  - Python
description: 从 messages 结构到流式响应到限流重试：调 LLM 接口和调普通 Web API 的差异，一次写清楚并给出可用的最小实现。
---

用 Anthropic Python SDK 写一次两轮对话，再把输出改成流式。最后处理一个容易漏掉的问题：同一段业务代码可能让 SDK 发送多次请求。示例使用纯文本消息，实际调用会消耗 API 额度。

## 准备：API Key 的正确放法

Key 从平台控制台创建（以 Claude 为例是 console），放到环境变量：

```bash
export ANTHROPIC_API_KEY='替换成你的密钥'
export ANTHROPIC_MODEL='替换成账户可用的模型 ID'
python -m pip install anthropic==2.24.0
```

三条纪律：不写进代码、不提交进 git、用 `.env` 文件时确认它被 `.gitignore` 覆盖。泄漏的 key 会被人拿来烧你的账单，平台也建议按项目分 key 方便单独吊销和限额。

## messages：多轮对话要自己维护

使用这里的 Messages API 时，客户端负责携带下一轮需要的历史。下面假设响应的第一个内容块是文本；启用工具或思考模式后，要根据块类型处理完整响应。

```python
import os
import anthropic

model = os.environ["ANTHROPIC_MODEL"]
client = anthropic.Anthropic(max_retries=2, timeout=30.0)
system = "你是一个简洁的技术助手"

messages = [{"role": "user", "content": "用一句话解释什么是上下文窗口"}]

response = client.messages.create(
    model=model,
    max_tokens=1024,        # 必填：本次最多生成多少 token
    system=system,
    messages=messages,
)
print(response.content[0].text)

# 第二轮：必须手动把第一轮拼进历史
messages.append({"role": "assistant", "content": response.content[0].text})
messages.append({"role": "user", "content": "那它和 KV Cache 有什么关系？"})
response = client.messages.create(
    model=model, system=system, max_tokens=1024, messages=messages
)
print(response.content[0].text)
```

在这个接口里，`system` 是请求顶层参数；`messages` 使用 `user` 和 `assistant` 角色。第二轮既要带上第一轮问答，也要重新传入仍需生效的系统提示。对话变长时，分别核对普通输入、缓存写入与缓存读取的 token 数量和单价。

## 流式响应

流式接口通过 SSE 逐步返回事件，客户端可以在整段回答生成完之前展示文本。首字等待时间仍受排队、网络和输入处理影响。下面是一次独立请求，沿用上面的 `client` 和 `model`：

```python
with client.messages.stream(
    model=model,
    max_tokens=1024,
    messages=[{"role": "user", "content": "写一首关于上下文的五言诗"}],
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
```

如果连接在输出半途断开，界面要标记回答不完整。整轮重发得到的文本可能不同，直接拼在残缺输出后面会出现重复甚至矛盾。

## 错误处理：LLM API 的特色

先区分需要修改请求的错误和短时间内可能自行恢复的错误：

| 状态 | 含义 | 处理 |
|---|---|---|
| 401 / 403 | key 无效或无权限 | 停止，检查配置 |
| 400 | 请求结构错误（messages 顺序、超限） | 修代码，别重试 |
| 413 | 请求体超过字节限制 | 减小附件或请求体；上下文 token 限制另查 |
| 429 | 限流（rate limit） | 指数退避重试 |
| 5xx / 529 | 服务端错误或过载 | 指数退避重试 |

```python
def chat_with_retry(messages, max_attempts=4):
    if max_attempts < 1:
        raise ValueError("max_attempts 必须包含第一次发送")
    return client.with_options(max_retries=max_attempts - 1).messages.create(
        model=model, max_tokens=1024, messages=messages
    )
```

**更正**：旧版在 SDK 外又循环了四次。我用持续 429 的模拟服务复查，四次应用尝试实际触发了十二次传输。新版让 SDK 单独管理重试，`max_attempts=4` 包含首次发送。可在[实验台里重现两种配置](/lab/retry-budget/#play)。任务总时限仍需单独控制。

## 成本预估

调用前心里要有数：

```text
成本 ≈ (输入 token 数 × 输入单价) + (预期输出 token 数 × 输出单价)
```

`max_tokens` 限制单次生成的输出 token 数。上式假设普通文本且没有缓存折扣或额外工具费用。用 `response.usage` 逐轮核对；标价若以百万 token 为单位，计算时记得换算。

## 官方资料

- [API 总览](https://platform.claude.com/docs/en/api/overview)
- [Messages API 参考](https://platform.claude.com/docs/en/api/messages)
- [流式响应](https://platform.claude.com/docs/en/build-with-claude/streaming)
- [错误处理参考](https://platform.claude.com/docs/en/api/errors)

下一步：[跟踪一次 Agent 运行中的模型生成和工具调用](/lab/agent-steps/)。
