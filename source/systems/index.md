---
layout: track
track: systems
title: Systems · AI 系统架构
description: 追踪一次模型请求、一笔用户确认和一条消息，定位重试、丢失与重复执行。
---
从调用方一路追到数据库，遇到超时就停下来：哪一方知道结果，哪一方有权重试？Spring 和 Pulsar 在这里各承担一段可以单独验证的工作。
