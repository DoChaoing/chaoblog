---
title: 订阅 Chao Lab
description: 用 RSS 阅读器接收智能体、系统架构、检索和推理的实验与工程笔记。
layout: page
---

每次发布实验和工程笔记，都会同步更新到这个 Atom 订阅源。无需注册，支持 Feedly、Inoreader、NetNewsWire 等阅读器。

<div class="feed"><input aria-label="Atom 订阅地址" readonly value="https://dochaoing.github.io/atom.xml"><button hidden type="button">复制地址</button></div>

在阅读器里选择「添加订阅」，粘贴上方地址即可。也可以[直接查看 Atom 文件](/atom.xml)。

## 最近的实验

阅读器里可以直接读实验过程和对照数据。想动手改参数，请从文章标题回到网站，或进入[交互实验室](/lab/)。

- [Agent：步数上限为什么管不住查询次数](/lab/agent-steps/)
- [Systems：应用循环和 SDK 叠加，四次尝试变十二次发送](/lab/retry-budget/)
- [Retrieval：命中率没变，哪道题悄悄退化了](/lab/retrieval-evidence/)
- [Inference：算出缓存容量，再检查增量解码的掩码](/lab/kv-budget/)

## 一张工单的三次故障

[Agent 重启后，日志里那次工具调用到底执行了吗？](/lab/agent-recovery/) · 四个退出点、三种恢复策略，用两份数据库核对执行结果。

[工单已提交，消费者在 ACK 前退出](/lab/pulsar-ack/) · 从 Pulsar 真实交付记录里区分重投与补发。

[Agent 调工具超时了，工单到底建了几张？](/lab/agent-retry/) · 运行一组无需模型密钥的故障实验，比较四种去重策略。

也可以在 [GitHub 实验仓库](https://github.com/DoChaoing/chao-lab) 选择 Watch → All Activity，关注讨论和问题反馈。文章更新请使用上方的 Atom 订阅源。

[浏览全部文章](/archives/) · [在 GitHub 上关注 Chao](https://github.com/DoChaoing)
