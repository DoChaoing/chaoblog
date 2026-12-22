---
title: 四条 AI 系统工程阅读路线
date: 2026-08-28 09:05:00
layout: page
description: 从模型生成到工具、服务、知识检索和推理资源。每个方向都有一组可以在浏览器里操作的对照实验。
---

一次知识库问答可能要做四个决定：查几次工具，遇到限流谁来重试，取回哪些证据，给上下文留多少空间。下面四条路线分别追踪一个决定。每条都可以从[实验台](/lab/)开始。

## 01 · [Agent / 智能体工程](/agent/)

先[跟进 smolagents 的执行循环](/lab/agent-steps/)，把模型生成、工具调用和任务成功分别计数。然后[写一个受限的工具执行器](/2026/08/18/2026-ToolCalling-Agent安全循环/)，验证一批工具里只有最后一项越权时，前面几项会不会被执行。

## 02 · [Systems / AI 系统架构](/systems/)

[传输层的重试预算](/lab/retry-budget/)解释一次推理尝试能触发多少次发送。若调用产生业务写入，沿工单链路继续读：[用户意图](/lab/agent-retry/) → [事务与 Outbox](/notes/spring-agent-outbox/) → [Pulsar 确认](/lab/pulsar-ack/) → [崩溃恢复](/lab/agent-recovery/)。

## 03 · [Retrieval / 检索与知识工程](/retrieval/)

用[可运行的检索基线](/2026/08/17/2026-不用LangChain实现RAG/)复现一次同义问法漏召回。再看[同来源去重](/lab/retrieval-evidence/)为什么会同时改善和损害两道题，试着用逐题差异解释平均值。

## 04 · [Inference / 大模型推理](/inference/)

读[一次生成的过程](/2026/08/13/2026-Transformer入门-一次生成流程/)，再用[缓存计算器](/lab/kv-budget/)比较 MHA、GQA 和 MQA。最后回到[本地推理](/2026/08/28/2026-大模型部署与性能调优/)，把理论容量、实际输入长度与响应时间分开记录。

[查看全部文章](/archives/) · [下载复现材料](/projects/) · [订阅更新](/subscribe/)
