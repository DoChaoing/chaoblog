---
title: Agent 重启后，日志里那次工具调用到底执行了吗？
date: 2026-12-21 14:00:00
permalink: lab/agent-recovery/
categories: [故障实验]
tags: [Agent, 幂等, SQLite, 故障恢复]
description: 在四个位置退出进程，对照 12 组恢复记录。相同的 dispatching 日志背后，工具实际写入了零张或一张工单。
---

我把建单工具的调用前后各切断了一次。两次重启，Agent 读到的都是 `dispatching`，操作 ID 都是 `op-1`，本地都没有工单号。打开工具的数据库，一边是空的，另一边已经有了工单 1。

如果你在写自动恢复程序，下一步会做什么？

[切换退出点](/#agent-recovery) · [运行项目](https://github.com/DoChaoing/agent-recovery) · [核对 12 组原始记录](https://github.com/DoChaoing/agent-recovery/blob/main/results.json)

## 为什么必须分开两份存储

[第一期](/lab/agent-retry/)用一个事务解决了工单服务内的重复写入。这次我把执行器的日志放进 `agent.sqlite`，把工单放进 `tool.sqlite`。它们各自提交，执行器重启时只读自己的日志。实验程序作为观察者可以额外数工单，用来核查恢复决策。

| 退出码 | 退出前最后一个动作 | 日志 | 工单数 |
|---|---|---|---:|
| 71 | 保存用户确认过的请求 | prepared | 0 |
| 72 | 记录即将调用工具 | dispatching | 0 |
| 73 | 工具提交，执行器尚未记下结果 | dispatching | 1 |
| 74 | 执行器保存工单号 | done | 1 |

退出 72 和 73 的区别，恰好落在两次本地记账之间。把 `dispatching` 改成“已发出”，或者在调用前多写一行日志，都不能证明对方已经提交。

## 同一个恢复决定，两个相反结果

我让每种策略各跑四次。每次使用新的目录，子进程用 `os._exit` 直接退出，再让两个新进程先后恢复。下表只看最容易判断错的两个位置。

| 恢复策略 | 退出 72 后 | 退出 73 后 |
|---|---|---|
| 不带键直接重放 | 1 张 | **2 张，重复建单** |
| 暂停，等待人工核对 | 0 张，待核对 | 1 张，待核对 |
| 按原操作 ID 重放 | 1 张，新建 | 1 张，返回原单 |

这里有个容易误读的数字：退出 72 后，按原键恢复的 `attempts` 也是 2。计数器在调用前就增加了，工具实际只执行了一次。如果把它当成远端请求量，监控也会出错。

## 一次提交，要留下两样东西

我的执行器只接受 `create_ticket` 和 `title`。租户来自应用上下文，操作 ID 来自一次已经确认并持久化的请求。模型的调用 ID 可以变，恢复时读取保存过的操作和参数。

工单库用 `UNIQUE(tenant, op)` 约束操作。第一次建单时，工单号与操作键写在同一行。后续相同请求读回原工单号；同键换了标题则拒绝。把写入结果和去重记录拆成两次提交，就会在工具内部重新引入同样的故障窗口。

## 自己切断一次进程

```sh
git clone https://github.com/DoChaoing/agent-recovery.git
cd agent-recovery
python3 demo.py
python3 -m unittest -v
```

想保留现场，可以在新目录中使用下面的命令。第一条预期退出码为 73，之后逐条执行。最后一次恢复应当读回同一个工单号。

```sh
python3 recovery.py start --op order-17 --mode keyed --crash committed
python3 recovery.py status --op order-17
python3 recovery.py resume --op order-17
python3 recovery.py resume --op order-17
```

## 哪些地方需要停下来

第三方接口如果既不能按业务编号查单，又不接受幂等键，退出 72 和 73 就无法从本地日志区分。对支付、发券等操作，我会先把结果标记为待核对，交给对账流程。这里的 `manual` 只实现暂停，人工核对仍需业务系统处理。

这次实验使用固定工具调用 JSON 模拟模型输出，真实执行 Python 子进程退出和 SQLite 事务。同目录用文件锁串行化执行器，另有八进程竞争测试。它依赖操作键持续保留，未验证多机协调、断电恢复或生产吞吐量。
