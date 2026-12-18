---
title: Spring 事务提交了，Agent 的任务为什么还会丢？
date: 2026-12-18 15:00:00
permalink: notes/spring-agent-outbox/
categories: [架构笔记]
tags: [Spring, Agent, Outbox, Pulsar]
description: 对比事务内发送、AFTER_COMMIT 与 Outbox，推演四个故障窗口，并给出任务表、租约和重试的设计。
---

用户确认让 Agent 创建一张工单。接口返回了任务编号，页面显示“已受理”。十分钟后，工单没有出现，队列里也没有积压。第一步你会查哪里？

我会先查**任务记录和发件记录能不能对上**。消费者的监控只能告诉你它收到了什么，一条从来没发出去的消息不会出现在积压曲线里。

这篇是架构推演。下面的 Java 是简化示例，SQL 面向 PostgreSQL。假设 Spring 管理单个关系数据库的本地事务，消息通过独立的 Pulsar 客户端发送，没有跨资源事务。

## 把 send 放进事务，消息会跟着回滚吗？

```java
@Transactional
public UUID accept(CreateTicket request) {
    Task task = tasks.insert(request);
    sender.sendAndWait(task.toCommand());
    return task.id();
}
```

这里刻意等 Broker 确认发送成功。如果消费者足够快，它甚至能在数据库提交之前收到消息。此时读不到任务，是记录还没提交，还是它根本不会提交？

让数据库在方法返回后的提交阶段失败。Pulsar 已经接受的消息仍然有效，消费者却找不到对应任务。更糟的是，消费者如果只依赖消息正文，它可能已经创建了工单。Spring 回滚本地事务无法撤销这次远端写入。

## 把发送挪到 AFTER_COMMIT 呢？

```java
@TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
public void publish(TaskAccepted event) {
    sender.sendAndWait(event.command());
}
```

这样能避免因本地事务回滚而发出任务。现在把故障点往后挪一点：

```text
数据库       写入 task ── COMMIT 成功 ────────── 可查询
应用进程                      │   × 退出
事件监听器                    └────────────── 还没运行
消息队列                                     没收到消息
```

进程重启，`task` 还在，内存里的事件已经消失。`AFTER_COMMIT` 规定了回调顺序。需要跨重启恢复时，还得有一份持久化记录说明哪些事没做完。给监听器加 `@Async` 会改变调度位置，也不会把内存事件自动持久化。

如果丢的是一条缓存预热通知，我通常可以接受。如果丢的是已经承诺处理的工单，就要让“待发送”可查询、可恢复。

## 一次提交，保存两件事

把 `task` 和 `outbox` 放进同一数据库事务。只有这两行都提交成功时，接口才返回“已受理”。这个承诺只覆盖接收任务，最终执行结果要另外查询。

```sql
CREATE TABLE outbox (
    event_id     uuid PRIMARY KEY,
    tenant_id    uuid NOT NULL,
    operation_id uuid NOT NULL,
    event_type   text NOT NULL,
    payload      jsonb NOT NULL,
    available_at timestamptz NOT NULL DEFAULT now(),
    lease_token  uuid,
    attempts     integer NOT NULL DEFAULT 0,
    sent_at      timestamptz,
    UNIQUE (tenant_id, operation_id, event_type)
);
CREATE INDEX outbox_pending ON outbox (available_at, event_id)
    WHERE sent_at IS NULL;
```

这个唯一约束假设每个操作只发一个同类型事件。如果同一工单允许多次发送 `StatusChanged`，就必须引入事件序号或业务版本。照抄这个约束会吃掉正常更新。

还有更早的重试窗口：接口已经提交，但 HTTP 响应丢了。调用方需要复用确认操作时分配的 `operation_id`；服务端在任务表也要约束租户与操作 ID，重复请求要核对参数并返回原任务。每次 HTTP 请求现场生成一个新 UUID，无法识别同一次确认。

## 为什么不一直持有数据库锁等 Broker？

因为消息系统变慢时，等待会占住数据库连接。比较稳妥的起点是用一个短事务领取任务，提交后再执行网络请求。下面的 `:lease` 表示每次领取时新生成的 UUID。

```sql
WITH picked AS (
    SELECT event_id FROM outbox
    WHERE sent_at IS NULL AND available_at <= now()
    ORDER BY available_at, event_id
    LIMIT 20 FOR UPDATE SKIP LOCKED
)
UPDATE outbox AS o
SET lease_token = :lease,
    available_at = now() + interval '30 seconds',
    attempts = attempts + 1
FROM picked
WHERE o.event_id = picked.event_id
RETURNING o.*;
```

发送成功后，用新事务更新这条记录：

```sql
UPDATE outbox SET sent_at = now(), lease_token = NULL
WHERE event_id = :event AND lease_token = :lease AND sent_at IS NULL;
```

影响行数是 0 时，需要检查任务是否已被其他发布者重新领取。旧发布者的确认不能覆盖新发布者的状态。这里的 20 条和 30 秒只是示例，串行发送一批时，最后一条在开始前就可能已过期。还要根据延迟分布决定批量、续租和失败退避。

**租约可以阻止旧进程覆盖数据库状态，却拦不住它已经发出的网络请求。** 两个发布者仍可能分别发送一份相同的业务命令。`SKIP LOCKED` 也不保证同一业务对象的严格顺序；有顺序要求时，消费端还要检查版本或依赖关系。

## 设计评审时，我会在这四处切断进程

| 故障点 | 重启后能看到什么 | 恢复动作 |
|---|---|---|
| 本地事务提交前 | 任务与发件记录均未提交 | 保持操作 ID 重试请求 |
| 本地提交后，发布前 | 有待发记录 | 发布者重新领取 |
| Broker 收到后，写入 sent_at 前 | 有消息，记录仍待发 | 允许重发，消费端按业务操作去重 |
| 工单写入后，消费者 ACK 前 | 工单已存在，消息可能重投 | 返回原工单编号，再 ACK |

第三行与第四行最容易混淆。第三行可能出现两条不同的消息；第四行可能是同一条消息再次交付。只靠消息 ID 去重，能处理其中一类。

上线后我会先看三项：最老未发送记录的年龄、领取次数过多的记录数，以及已受理但长期没有终态的任务数。队列积压为零时，第三项仍可能很高。超过重试预算的任务需要保留失败原因和人工重放入口，重放也应沿用原业务标识。

## 什么情况下我会省掉这张表？

如果只有一个执行器，任务行已经包含完整命令，数据库轮询也满足延迟与并发要求，可以直接让执行器领取 `task`。当多个独立订阅者需要同一事件，或者状态变动必须留下不可变快照时，再单独引入发件表。

最终要验收的是：**任意一个已受理的任务，都能找到执行结果，或者找到一条仍可恢复、可解释的记录。**

### 继续验证

- [LAB 001：执行服务如何区分重试与新的用户意图？](/lab/agent-retry/)
- [LAB 002：用 Pulsar 实测消费重投和应用补发的区别](/lab/pulsar-ack/)
- [Spring Framework：事务绑定事件](https://docs.spring.io/spring-framework/reference/data-access/transaction/event.html)
- [PostgreSQL：SELECT 与 SKIP LOCKED](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE)
- [Transactional Outbox 模式](https://microservices.io/patterns/data/transactional-outbox.html)
