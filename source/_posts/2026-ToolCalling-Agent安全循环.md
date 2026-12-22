---
title: Tool Calling Agent 实战：从工具调用到安全执行循环
date: 2026-08-18 09:00:00
categories:
  - AI 应用实战
tags:
  - Agent
  - Tool Calling
  - Python
description: 用 Python 标准库实现只读工具循环。逐批校验工具、参数和权限，用断言检查未知工具、越权读取和超额调用。
---

Tool Calling 不是模型直接执行函数。模型只生成“希望调用哪个工具、参数是什么”，真正执行工具的是你的程序。这条边界决定了 Agent 能否被控制和审计。

## 一批里有一条越权调用，前一条执行吗？

假设用户只能看团队 A 的笔记。模型同一轮提议读取两篇，第一篇属于 A，第二篇属于 B。这里选一条明确的规则：**整批先校验，有一条不合格就全部拒绝**。这样下一轮不会拿着不完整的资料误以为查询已经成功。这条规则只适用于此处的只读任务。

把下面代码保存为 `loop.py`，用 Python 3.9+ 运行。`decide(history)` 是模型适配器的接口：返回文字代表结束，列表代表一批已解析的工具请求。内置脚本让每次测试都能精确复现相同的提议。

```python
NOTES = {"a1": ("A", "提交成功后再 ACK"), "b1": ("B", "内部资料")}

def loop(decide, tenant, budget=2):
    history, audit = [], []
    for step in range(1, 4):
        proposal = decide(history)
        if isinstance(proposal, str) and proposal.strip():
            return "done", proposal, audit
        if not isinstance(proposal, list) or not proposal:
            return "bad_format", None, audit
        if len(proposal) > budget:
            return "over_budget", None, audit
        checked = []
        for call in proposal:
            if not isinstance(call, dict) or set(call) != {"name", "args"}:
                return "bad_format", None, audit
            if call["name"] != "get_note":
                return "unknown_tool", None, audit
            args = call["args"]
            if not isinstance(args, dict) or set(args) != {"note_id"}:
                return "bad_args", None, audit
            key = args["note_id"]
            if not isinstance(key, str) or not 1 <= len(key) <= 32:
                return "bad_args", None, audit
            if key not in NOTES or NOTES[key][0] != tenant:
                return "unavailable", None, audit
            checked.append(key)
        budget -= len(checked)
        for key in checked:
            history.append({"note_id": key, "text": NOTES[key][1][:256]})
            audit.append((step, "get_note", "ok"))
    return "step_limit", None, audit

def get(key):
    return {"name": "get_note", "args": {"note_id": key}}

def scripted(*actions):
    stream = iter(actions)
    return lambda history: next(stream)

ok = loop(lambda h: h[0]["text"] if h else [get("a1")], "A")
assert ok == ("done", "提交成功后再 ACK", [(1, "get_note", "ok")])
for bad, reason in [
    (get("b1"), "unavailable"),
    (get(42), "bad_args"),
    ({"name": "get_note", "args": {"note_id": "a1", "tenant": "B"}}, "bad_args"),
    ({"name": "delete_note", "args": {}}, "unknown_tool"),
]:
    assert loop(scripted([get("a1"), bad]), "A") == (reason, None, [])
assert loop(scripted([get("a1")] * 3), "A") == ("over_budget", None, [])
assert loop(lambda h: [get("a1")], "A", budget=3)[0] == "step_limit"
print(ok)
```

留意失败用例最后的 `[]`。即使第一条合法，第二条非法时也没有一次成功读取。把第二个循环里的执行代码移到第一个循环中，测试就能抓到这次退化。`audit` 只记录成功读取，返回的状态单独说明拒绝原因。

## 换成真实模型时，边界放在哪里

`tenant` 由认证上下文传入。即使模型拿到了一个格式正确的 ID，也必须在实际读数据时按租户过滤。示例用静态字典；数据库实现可用 `WHERE tenant_id = :tenant AND id = :id`，在一次查询里完成授权过滤和读取。把不存在与无权访问都映射为 `unavailable`。

将适配器接入真实 SDK 时，保存模型原始的工具请求，按协议关联每个调用的 ID 和工具结果，再发给下一轮。示例的 `history` 只是本地业务结果，不能原样作为供应商的消息数组。切换到写工具还要另做[操作确认和幂等](/lab/agent-retry/)；整批校验不保证执行时的事务原子性。

模型生成的路径、URL、SQL 和命令都应视为不可信输入。

## 设置资源上限

上面的三个生成步骤和两个读取名额相互独立。可以在 [smolagents 实验](/lab/agent-steps/#play) 里看到同时放大每轮请求数的效果。接入外部服务时还要限制：

- 单工具超时；
- 单次返回数据大小；
- 并行工具数量；
- 整个请求的 token 和时间预算。

工具失败时返回结构化错误，让模型知道是“未找到、无权限、超时”还是“参数错误”。不要把内部堆栈直接交给模型或用户。

## 保存可审计记录

一次执行应该能还原：用户请求、模型版本、工具名、参数摘要、授权结果、开始结束时间、工具返回摘要和最终状态。敏感字段需要脱敏。

有了完整记录，才能回答“为什么调用了这个工具”和“失败发生在哪一步”。

这段程序没有网络调用，也没有覆盖超时、并发撤权和审计持久化。可以继续做一个测试：让读取超时，区分「未开始」「已发出但结果未知」和「已完成」。这三种状态对写操作的意义见[恢复实验](/lab/agent-recovery/)。

## 官方资料

- [Ollama：Tool calling](https://docs.ollama.com/capabilities/tool-calling)
- [OpenAI API：Function calling](https://platform.openai.com/docs/guides/function-calling)
