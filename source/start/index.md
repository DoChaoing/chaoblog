---
title: 从这里开始
date: 2026-08-28 09:00:00
layout: page
description: 按可用时间选择一组交互实验、一篇源码笔记或一次本地复现。
---

## 先认识模型

给 Spring 项目挑编程助手、用模型对比两版财报，选谁更合适？看[11 个主流大模型系列的特点与取舍](/notes/llm-comparison/)，切换语言对比代码修复结果。

聊天、搜文档、读截图、把录音转成文字，各该用哪种模型？从[一张报修工单](/notes/model-types/)看不同模型的输入、输出和分工。

## 花一分钟做个实验

打开[智能体实验](/lab/?lab=agent&v=2.3.1#play)，把步数加一。看看模型生成次数、查询次数和最后一个动作，哪一个变了？

## 有十分钟，挑一道反例

- [工具查询次数完全相同，一次成功，另一次超限](/lab/agent-steps/)
- [第四次业务尝试之前，SDK 已发出九次请求](/lab/retry-budget/)
- [在检索里去掉同一来源，第一题变好，第二题变差](/lab/retrieval-evidence/)
- [每路多一个 token，并发上限从八路掉到七路](/lab/kv-budget/)

## 有一台能跑 Python 的电脑

用 [Agent Recovery](https://github.com/DoChaoing/agent-recovery) 在工具提交前后各退出一次。先只读执行器日志猜工单数，再查工具库。[实验报告](/lab/agent-recovery/)提供命令和十二组对照，不需要模型密钥。

更多入口：[专题路线](/series/) · [AI 入门](/ai-learning/) · [面试准备](/interview/) · [文章搜索](/archives/)
