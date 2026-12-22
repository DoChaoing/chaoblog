---
title: 开源项目与复现脚本
date: 2026-08-28 09:10:00
layout: page
description: Agent Recovery、Chao Lab 故障实验与四个 AI 系统专题的可运行脚本和原始记录。
---

## 在浏览器里做实验

从[实验台](/lab/)直接调整参数。下面列出了每个实验能独立核对的部分。

| 实验 | 可下载的材料 | 验证范围 |
|---|---|---|
| [Agent 执行循环](/lab/agent-steps/) | [Python](/lab/files/steps.py) · [32 组记录](/lab/files/steps.json) | 真实 smolagents，脚本代替模型 |
| [SDK 重试](/lab/retry-budget/) | [Python](/lab/files/retries.py) · [40 组记录](/lab/files/retries.json) | 真实 SDK，模拟 HTTP 响应 |
| [检索证据](/lab/retrieval-evidence/) | [算法与语料](/lab/files/bench.js) | BM25 排序、事实覆盖率 |
| [KV Cache](/lab/kv-budget/) | [计算器](/lab/files/bench.js) · [数值测试](/lab/files/kv_check.py) | 理论容量、单层注意力输出 |

## Agent Recovery · 工具调用崩溃恢复

工具已写入，本地却没记下结果。用两个独立数据库复现这个故障窗口，比较 4 个进程退出点和 3 种恢复策略。Python 标准库即可运行，测试覆盖 8 个执行器竞争同一次操作。

[项目源码](https://github.com/DoChaoing/agent-recovery) · [切换退出点](/#agent-recovery) · [LAB 003 报告](/lab/agent-recovery/) · [12 组实测](https://github.com/DoChaoing/agent-recovery/blob/main/results.json)

## Chao Lab 002 · 写入成功，消息还没确认

消费者在 SQLite 提交后直接退出，另一个进程从同一订阅收取未确认消息。随后，生产者补发同一业务操作。用 9 条交付记录检查消息 ID 的去重边界。

[交互回放](/#pulsar-ack) · [实验报告](/lab/pulsar-ack/) · [原始数据与源码](https://github.com/DoChaoing/chao-lab/tree/main/02-pulsar-ack)

配套架构笔记：[Spring 事务提交了，Agent 的任务为什么还会丢？](/notes/spring-agent-outbox/)

## Chao Lab 001 · 工具调用的可靠性

一次建单超时、一次自动重试、一次用户主动再建。用四种去重策略对比，再让进程在 SQLite 提交前后退出，检查恢复时能否识别已完成的操作。

[交互回放](/#agent-retry) · [实验报告](/lab/agent-retry/) · [GitHub 仓库](https://github.com/DoChaoing/chao-lab) · [主程序](/lab/files/lab.py) · [故障测试](/lab/files/test_recovery.py)

## 新手可以先做的项目

### 7 个 Python AI 小项目｜已发布

从模型调用逐步进入界面、API、检索、Agent 和模型原理。每个项目只增加一个核心概念，并提供最小验收标准。

- [查看 7 个两天内能完成的项目](/2026/08/11/2026-Python新手可上手的开源AI项目/)

### 8 周大模型学习项目｜已发布

通过四个阶段分别理解模型原理、训练闭环、AI 应用和部署方向，避免一开始就陷入复杂 Agent 框架。

- [查看 8 周开源项目路线](/2026/08/10/2026-从0到1学习大模型-开源路线图/)
- [查看配套学习资料](/2026/08/10/2026-大模型优质学习资料库/)

## AI 项目实战：7 篇核心文章

1. [Python 新手学 AI：7 个两天内能做完的开源项目](/2026/08/11/2026-Python新手可上手的开源AI项目/)
2. [Ollama + Python 实战：让本地模型稳定返回结构化 JSON](/2026/08/15/2026-Ollama-Python结构化输出/)
3. [FastAPI 构建 AI 服务：响应模型、超时、测试一次讲清](/2026/08/16/2026-FastAPI-AI服务/)
4. [不用 LangChain，自己实现一个可评测的最小 RAG](/2026/08/17/2026-不用LangChain实现RAG/)
5. [Tool Calling Agent 实战：从工具调用到安全执行循环](/2026/08/18/2026-ToolCalling-Agent安全循环/)
6. [Mac 本地部署大模型：从 Ollama 安装到性能调优](/2026/08/28/2026-大模型部署与性能调优/)
7. [Mac AI 图片与视频生成：用 ComfyUI 跑通第一个完整工作流](/2026/08/29/2026-Mac-AI图片与视频生成/)

## 检索项目进度

[检索专题](/retrieval/)已公开小型评测样本和本地摘录基线。完整知识库的权限过滤、引用支持度评测和服务压测仍在规划中。
