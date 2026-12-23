---
title: 图解主流大模型：11 个系列各自强在哪？
date: 2026-12-23 10:25:00
permalink: notes/llm-comparison/
categories: [AI 学习路线]
tags: [LLM, Agent, 多模态, 开源模型]
description: 5 组图看懂 GPT、Claude、Gemini、DeepSeek、通义千问 Qwen、Kimi、智谱 GLM、MiniMax、豆包、腾讯混元和 Grok。按任务找型号，切换 Java 等五种语言看代码修复率，再对比费用和长文档处理方式。
rebench: true
---

## 按任务选模型

中间看任务，点两侧推荐型号看取舍。

<!-- chart:map 按任务选模型 -->

<details>
<summary>这七种任务怎么验收？</summary>

| 任务 | 看什么结果 |
| --- | --- |
| 改代码 | 能否通过隐藏测试，有没有无关改动。 |
| 读长文 | 两版制度互相冲突时，核对适用日期、页码和原句。 |
| 看录屏 | 回放模型标出的首次异常时间点。 |
| 分工单 | 先查漏掉多少紧急工单，再算每千条费用。 |
| 用工具 | 第一次调用失败后，能否修正参数并复验。 |
| 内网部署 | 查许可证与引擎兼容性，测并发下的首字延迟和内存峰值。 |
| 查动态 | 能否区分首发、转述和官方确认。 |

建议基于 2026 年 12 月 23 日可查的产品文档和评测。测试时给每个候选相同的工具权限。例如 Claude Code 能读文件和跑测试，普通聊天窗口未必能访问仓库。

</details>

## 代码修复：换一种语言会怎样？

试着从 Java 切到 Python。两组题里，**GPT-6.2 Sol 和 Gemini 4 Neon 的先后顺序反了**。样本小，适合挑候选。

<!-- rebench -->

<details>
<summary>为什么 Java 组两款模型都是 100%，表现还有差别？</summary>

在 Java 这组里，Sol 和 DeepSeek 的 Pass@3 都是 100%，平均解决率分别为 94.9% 和 84.6%。13 道题各做三遍，前者相当于 39 次里通过 37 次，后者通过 33 次。Fable 5.2 的两列都是 92.3%，说明这一组里有 12 道每次都过，剩下那道试了三次也没过。

再看 Python 的 16 道题：Neon 是 87.5%，Sol 是 62.5%。同一个团队里，维护 Java 交易服务和维护 Python 数据管道的同事，完全可能选出不同的默认模型。

</details>

<details>
<summary>数据来源、测试版本与计费口径</summary>

[SWE-rebench](https://swe-rebench.com/) 在 12 月 15 日公布了这批结果。题目来自 91 个仓库，所有模型用同一套能读代码、改文件、跑命令的 Agent，上下文窗口设为 100 万 token，最多走 500 步，每个模型跑三轮。模型名旁的 `high`、`max` 等是各家的推理档位，计算预算各不相同。

- **解决率**：三轮解决率的平均值。只打算给模型一次机会，先看这列。
- **Pass@3**：三次里至少成功一次的题目占比。需要有可靠的测试，才能从几份补丁里挑出正确的那份。
- **每题**：评测方按当时定价估算的平均单次费用，单位为美元。DeepSeek 按空闲时段算，Qwen 的缓存命中量来自估算。

<p>这里用的是 2026 年 7 至 10 月的题，按评测方公布的最终分组统计。Java 组里多解决一道题，Pass@3 就会变动约 7.7 个百分点。不同语言涉及的仓库和题目难度也不同，无法据此把差异归因于语言本身。</p>
<p>表里的 DeepSeek 用的是 1017 版，Claude 用的是 Opus 5.5 和 Fable 5.2，千问用的是 35B 开放权重版。下文另外讨论 1214 版、Opus 5.6 和 Qwen4-Max。这些新版本或其他型号不能沿用表里的分数。没有参评的模型不记零分。</p>
<p>数据来自 <a href="https://swe-rebench.com/">SWE-rebench 榜单与 Insights</a>，可查阅<a href="https://hub.harborframework.com/orgs/ibragim-badertdinov/datasets/swe-rebench-11-2026">题集</a>、<a href="https://github.com/DoChaoing/chaoblog/blob/develop/source/_data/rebench.json">本文数据快照</a>和<a href="https://github.com/DoChaoing/chaoblog/blob/develop/tools/rebench.py">提取脚本</a>。我做了数据整理和复算，模型运行由评测方完成。</p>
</details>

## 换成业务 Agent，名次还一样吗？

<!-- chart:rank 科学题与航空客服的名次变化 -->

**客服要单独测。** 会做科学题，也可能把钱退给错误的人。图中 GLM 和 Kimi 的客服成绩只差 0.9 个百分点。

<details>
<summary>OpenRouter 的样本、轮次和授权</summary>

我从 OpenRouter 的[评测快照](https://openrouter.ai/api/v1/datasets/exports/benchmark-leaderboard/2026-12-22.json)中选了三款模型各自厂商端点的结果。[GPQA Diamond](https://openrouter.ai/benchmarks/gpqa-diamond) 是研究生难度的科学选择题；[τ²-Bench Airline](https://openrouter.ai/benchmarks/tau2-bench-airline) 让模型与模拟旅客对话，按政策查询、改签或退款。

两项评测的运行轮数分别是 Fable 1 / 1、Kimi 2 / 3、GLM 6 / 6；快照按题量加权，最新一次记录在 11 月 20 日。样本和轮次不足以判断谁稳定领先。

本文引用的两组 OpenRouter 数据均来自 [OpenRouter](https://openrouter.ai/)，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授权。用量做了七日汇总，评测结果按厂商端点筛选并四舍五入。

</details>

## 同一款模型，费用能差多少？

<!-- chart:cost 缓存命中和长上下文的费用变化 -->

## 百万上下文，怎么读长文？

<!-- chart:memory 四种长上下文处理方式 -->

## 11 个系列的技术细节

<details class="model-note">
<summary><strong>GPT</strong>日常编码与长时间排查</summary>
<span id="gpt"><span id="GPT：日常编码与长时间排查"></span></span>

OpenAI 这几款模型，我会按**任务做到一半时，谁来检查结果**分工。

- [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) 适合目标清楚、结果容易验证的批量工作。例如从日志中提取异常类型、服务名和请求编号，字段不存在就填空。它允许把推理强度设为 `none`。用 Chat Completions 时，函数调用只在这个档位可用；需要边推理边调工具，可以选 Responses API。
- [GPT-6.2 Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) 可以作为日常编码起点。给它一个失败用例、相关模块和明确的修改范围，开发者很快能判断补丁是否可用。它不接受 `none`，从 Luna 切过去时要一起改请求参数。
- [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) 更值得用在需要反复推翻假设的任务上。例如升级 Spring Boot 后，单元测试全部通过，生产环境却只有一个消费者组的积压在增长。需要追踪依赖变化、核对配置、构造复现，再根据结果改变调查方向。

Astra 的一个具体区别是 Responses API 提供[持续推理模式](https://developers.openai.com/api/docs/guides/persistent-reasoning)。它能在多次工具调用之间持续处理同一个目标，最长 24 小时。这个实验性模式要配时钟工具、留空固定推理档位。让它跑迁移之前，我会先把可改目录、最长测试时间、费用上限和停止条件写进执行器。模型愿意继续尝试时，执行器仍然可以叫停。

**一次多传一个 token，可能贵出两块多美元。** 按 Astra 标准文本价，输入超过 272,000 token，整次请求切换到长上下文费率。假设全是普通未缓存输入，另有 10,000 个计费输出 token，不含缓存写入和工具费：

- 272,000 输入：`0.272 × 8 + 0.01 × 40 = 2.576` 美元。
- 272,001 输入：`0.272001 × 16 + 0.01 × 60 ≈ 4.952` 美元。

所以在代码助手里，先把重复日志折叠、过滤构建产物，有时候比压缩回答字数更省钱。

</details>

<details class="model-note">
<summary><strong>Claude</strong>单点修复与跨服务迁移</summary>
<span id="claude"><span id="Claude：改一处代码，还是维护整个项目"></span></span>

我会用一个需求区分 [Claude 的四个档位](https://platform.claude.com/docs/en/models/overview)：「把订单号从数字改成字符串，保留前导零」。

**Haiku 5.5** 可以先把搜索结果按 DTO、数据库映射、接口契约和测试分类。**Sonnet 5.6** 接手范围确定的修改，例如把导出文件中的订单号写成文本，再补上 `00123` 的用例。它适合一边写一边审的节奏。

交给 **Opus 5.6** 的问题会更开放：「旧消息已经进了队列，怎样让新旧消费者并存，并能随时回滚？」这需要从序列化格式一直追到索引、幂等键和历史数据。**Fable 5.2** 则留给 Opus 加大推理投入后仍无法解决的难题，例如找出两套迁移方案各自会在哪个故障时序下丢数据。

这几款的窗口都标为 1M。更值得关注的是 [effort 的作用](https://platform.claude.com/docs/en/build-with-claude/effort)：它也影响工具调用的数量和参数详略。Sonnet 5.6、Opus 5.6 默认 `medium`，Fable 5.2 默认 `high`。发现模型只改了当前文件时，我会先查它有没有搜索旧字段的读写点、有没有运行集成测试。给同一模型提高一档，再比较遗漏项，能看出多花的钱买到了什么。

以每百万 token 的基础输入 / 输出价计算，Sonnet、Opus、Fable 分别是 2 / 10、4 / 20、8 / 40 美元。若 Sonnet 一次通过，升级的收益很小；若每次都要人手工补消息兼容逻辑，人工复查时间也要计入成本。

</details>

<details class="model-note">
<summary><strong>Gemini</strong>视频采样与故障定位</summary>
<span id="gemini"><span id="Gemini：把录屏、声音和代码放在一起"></span></span>

假设有一段 40 分钟的报障录屏。用户口头说「点保存以后就卡住了」，画面里短暂闪过红色提示，后台日志却在十秒后才出现超时。只看转写稿，会丢掉那个最早的信号。

[Gemini 的通用模型](https://ai.google.dev/gemini-api/docs/choosing-a-model)支持文字、图片、音频、视频和 PDF。我会让 **Helium** 先列出关键时间点、画面原文和用户当时说的话；让 **Neon** 结合前端代码判断保存按钮触发了哪些请求；如果还要跨仓库验证超时与重试的关系，再考虑适合后台长任务的 **Carbon**。只做大批量短文本归类，也可以从 3.5 Flash-Lite 起步。

这里有个容易复现的误差。[视频处理文档](https://ai.google.dev/gemini-api/docs/video-understanding)说明，Helium 默认按时长自动选择处理方式，较早的 Gemini 模型默认静态每秒取一帧。假设取帧时刻是第 12 秒和第 13 秒，提示框只在 12.2 到 12.5 秒出现，两帧都没有它。**模型根本没看见的细节，加大推理强度也补不回来。**

我会先让它缩小时间范围，再把那几秒按更高帧率重采样，附上关键截图，最后用请求编号对齐日志。对照一下，结论究竟在哪一步变了？这能区分视频采样遗漏和因果判断错误。

</details>

<details class="model-note">
<summary><strong>DeepSeek</strong>长输入、缓存和工具调用</summary>
<span id="deepseek"><span id="DeepSeek：Flash-的长输入和调用成本"></span></span>

在 [OpenRouter 12 月 22 日的用量快照](https://openrouter.ai/api/v1/datasets/exports/rankings-daily/2026-12-22.json)里，我把 12 月 15 至 21 日三个 V4.1 Flash 版本的输入和输出 token 加总，再除以同期全部公开流量（含 `other`），结果是 <strong>56.41%</strong>。这反映了该平台的 token 用量。一个持续读仓库的 Agent 就能消耗大量 token，不能把它解释成用户数或全球份额。

为什么值得留意它处理长输入的方式？一次代码审查，可能读了十万 token 的源码，最后只写了五百 token 的审查意见。**读入已有内容和逐个生成新 token，是两种负载。**

[V4.1 Flash 技术说明](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash)给出了一种非对称设计：20 层因果编码器接 20 层解码器，解码器的全局键值缓存来自编码器最后的表示。读入提示词时每个 token 激活约 8B 参数，生成时约 16B。它还会在一些注意力层之间共享缓存、复用筛选出的位置。这样的设计把优化重点放在反复读长材料上。真实延迟还取决于服务端排队、缓存和生成长度。

**Flash 和 Pro 也有功能差异。** 按[官方 API 表](https://api-docs.deepseek.com/zh-cn/quick_start/pricing)，`deepseek-flash` 现在指向 V4.1-Flash-1214，能读图；`deepseek-v4-pro` 对应 V4-Pro-0813，支持文本，不支持图像理解。两者都有 1M 窗口。处理截图工单时，直接把 Flash 换成 Pro 会丢掉必需的输入能力。

算一笔读仓库的账：Flash 在空闲时段每百万 token 的命中输入、未命中输入、输出分别为 0.02、1、4 元。读 10 万、写 2,000，全未命中约 **0.108 元**；若有 9 万输入命中缓存，约 **0.0198 元**。高峰时段这两笔都翻倍。需要看账单里实际命中的数量。

还有两个版本细节值得写进接入测试：

- **换版本会改行为。** [1214 更新说明](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214)强调并行调工具，减少串行等待。[Terminal-Bench 4.1](https://www.tbench.ai/) 里同为 Claude Code、`max` 档，1017 和 1214 分别通过了 127/330 和 188/330 次试验。这个变化不能单独归功于并行调用，但足以说明只记「V4.1」很难复盘。
- **换接口会改状态管理。** 用 Chat Completions 的[思考模式](https://api-docs.deepseek.com/zh-cn/guides/thinking_mode)并携带 `tools` 时，后续请求要完整回传历史的 `reasoning_content`，即便某轮没有实际调用工具。统一消息对象如果只保留 `content`，多轮调用可能返回 400。

</details>

<details class="model-note">
<summary><strong>通义千问</strong>云端 Max 与本地 35B</summary>
<span id="qwen"><span id="通义千问：云端-Max-与本地-35B"></span></span>

千问有两条很实用的试用路径。想把产品截图、操作视频和业务字段转成一份结构化报告，我会先用百炼的 [Qwen4-Max](https://help.aliyun.com/zh/model-studio/qwen4-max)。它支持图片与视频输入、并行工具调用、JSON Schema 和多种接口。能按指定结构输出，方便 Java 服务直接反序列化。表单上的含税金额是否被错填进未税字段，仍要用业务规则校验。

要把资料留在内网，就看具体能下载的权重。[Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) 是另一个型号，用 Apache 2.0 许可证。它把线性注意力和稀疏注意力结合起来：一部分层用持续更新的状态汇总历史，另一部分层选择一部分历史位置细读。它还有视觉编码器，能处理图文输入。

**为什么名字写着 35B，原始权重却超过 100 GiB？** 模型卡把主干的 35B、每个 token 激活的 3B、额外的 20B 短语嵌入和 2B 多 token 预测模块分开列了。只按 `3B × 2 字节` 买显卡，会严重低估存储需求。

可以用下面的 Python 读固定版本的索引，只下载约 150 KB 的 JSON。脚本输出的是索引记录的权重总字节数和分片数。

```python
import json
from urllib.request import urlopen

revision = "c93e56b88723044caa5fb44d752795e41f7a0cc8"
repo = "https://huggingface.co/Qwen/Qwen4-35B-A3B"
url = f"{repo}/raw/{revision}/model.safetensors.index.json"
with urlopen(url, timeout=20) as response:
    index = json.load(response)
gib = index["metadata"]["total_size"] / 2**30
shards = len(set(index["weight_map"].values()))
print(f"{gib:.2f} GiB, {shards} shards")
```

我读到的是 `105.84 GiB, 33 shards`。这是这份权重的体积。实际部署时，部分表可以放在主存，量化也会改变体积，显存里还要给运行时和 KV Cache 留空间。下一步要查的是推理引擎对这些模块的支持，再测目标并发。

</details>

<details class="model-note">
<summary><strong>Kimi</strong>财报里的关键附注</summary>
<span id="kimi"><span id="Kimi：长文档里找出会改变结论的那一页"></span></span>

读一份年报，最容易验收的是「今年收入多少」。我更想知道的是：「上年收入在今年年报里被追溯调整了，用哪一个数算同比？」

给模型三处证据：旧年报写 100 万元，新年报正文写本年 120 万元，附注把上年同口径数重述为 110 万元。一个看起来很合理的答案是增长 20%。按重述后的口径，答案应为 <strong>9.09%</strong>。我会要求同时返回分子、分母、页码和选择口径的理由，再让程序算一次。

[Kimi K3.1 Pro](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) 的窗口是 1,048,576 token，开放了权重，有自己的许可证。它的 93 层里，69 层用 KDA，24 层用带门控的稀疏注意力。可以粗略理解为两种读取方式交替使用：持续更新压缩后的历史状态，以及从过去的位置里挑出一部分重新读取。模型卡列出的稀疏索引 Top‑K 是 2,048。这个数字是内部注意力索引的设置，和知识库检索返回几篇文档是两件事。

实际用起来，[K3.1 Pro API](https://platform.moonshot.cn/docs/guide/kimi-k3-1-pro-quickstart) 始终开启思考，支持 `low`、`high`、`max`，默认 `max`。同一份财报连续追问，建议把固定文档放前面、问题放最后。[前缀缓存](https://platform.moonshot.cn/docs/guide/context-caching)默认保留 5 分钟，也有 1 小时档，写入更贵。每隔 20 分钟才来一个问题，和一分钟内连续追问十次，适合的缓存策略会不同。

我会再做一个反向测试：删掉附注，保留「上年数据已重述」这句话。此时合格的回答应指出缺少可比基数。它能否在证据不足时停下来，和找到数字一样重要。

</details>

<details class="model-note">
<summary><strong>智谱 GLM</strong>共享权重与循环推理</summary>
<span id="glm"><span id="智谱-GLM：模型内部也会循环"></span></span>

在 Java 里，把同一个处理函数连续调用两次，第二次读第一次的结果，不需要再维护一份函数代码。[GLM-5.4 的 Loop Transformer](https://docs.bigmodel.cn/cn/guide/models/glm-5.4) 可以借这个例子理解：它让 GLM‑5 基座中的 28 层共享权重，连续执行两轮，第二轮接着处理第一轮留下的中间表示。

这里有两个具体的工程问题。第一，第二轮全部覆盖第一轮的结果，数值尺度可能变化过大。GLM 给两轮分别加了门控，控制每次写回多少变化。第二，如果再存一整套历史缓存，长上下文代价会很高。第二轮会复用第一轮选出的稀疏键值，同时给近处的内容保留独立滑动窗口。

**这个循环发生在一次模型计算里面。** 它不能替应用程序运行两遍 Maven，也不能确认生成的图纸能打开。GLM-5.4 加入视觉理解后，我会拿一张架构图让它生成绘图代码，渲染后把图片送回去检查箭头方向。再用程序比对边列表，防止它把「消费者向 Broker 确认」画反。

预算有限时，可以按[智谱的搭配建议](https://docs.bigmodel.cn/cn/coding-plan/learning-resources/flash-and-glm-5-4)，让 GLM-5.3-Flash 独立查找调用点，5.4 负责需要共享上下文的修改方案。拆出去的任务要能单独验收。

</details>

<details class="model-note">
<summary><strong>MiniMax</strong>缓存分块与分层存储</summary>
<span id="minimax"><span id="MiniMax：长任务里的缓存放在哪里"></span></span>

[MiniMax M4](https://minimaxi.com/blog/m4) 是个适合系统工程师研究的例子。总参数约 2.74 万亿，每个 token 激活约 660 亿。读一个大型仓库时，即使权重已经放好，历史 token 的键值缓存仍会持续增长。并发一高，每个会话都要留一份。

MiniMax 披露，M4 的 68 个注意力层都用了 MSA2 稀疏注意力。它把历史缓存分块，提前预测接下来会读哪些块。配套的 MFlashKV 在生成时把大部分缓存放在 SSD，索引和热点块留在 GPU 高带宽显存里。提前选块，给了系统在真正计算前把数据取回来的时间。

这让我想到数据库的缓冲池。顺着同一个模块连续修改，和在十几个模块之间反复跳转，访问的历史片段可能差很多。**如果要评估这类服务，我会在相同输入长度下分别测这两组任务的 P95 延迟**，也就是约 95% 的请求都能在多长时间内完成。这是待验证的性能假设。

[M4 接口](https://platform.minimaxi.com/docs/guides/text-models-matrix)支持图文和视频输入，默认 `max`，思考不能关闭。普通版和 Highspeed 版都要测端到端完成时间。如果一次任务的大半时间用在拉依赖和跑测试，生成速度提高一倍，整个任务也很难快一倍。

</details>

<details class="model-note">
<summary><strong>豆包</strong>音视频理解与版本升级</summary>
<span id="doubao"><span id="豆包：同一个模型名会持续升级"></span></span>

[火山方舟的 Seed-Evolving](https://docs.volcengine.com/docs/ark/latest-model?lang=zh) 有个与长期维护直接相关的特点：始终用 `doubao-seed-evolving` 这个 ID，平台持续把它更新到新版本。12 月 16 日的更新加入了音频输入，能把录音、图片、视频和文字放到同一次分析里。

比如售后收到一段设备检修视频。师傅说「现在切到备用机」，画面上开关已经拨动，三秒后异响才消失。我会要求它把**说话时间、开关动作、声音变化**分别列出来，保留无法确定的地方。光看字幕，很容易把三件事合成同一个瞬间。

这种更新方式能直接获得新能力，也给回归带来麻烦。两个星期前通过的录屏今天答错了，Git 记录和请求里的模型名可能都没变。我的做法是保留一套脱敏固定样本，记录调用时间、接口返回的版本信息、媒体预处理参数和预期时间范围。上线前重跑，发现明显漂移就先切回已验证的备用方案。

</details>

<details class="model-note">
<summary><strong>腾讯混元</strong>短语记忆与投机解码</summary>
<span id="hunyuan"><span id="腾讯混元：小成本处理高频重复任务"></span></span>

我会拿 [Hy4 flash](https://huggingface.co/tencent/Hy4-flash) 试一个日常任务：读工单截图和描述，提取服务、环境、错误码，给出建议分组。它接收图片和文字，输出文字，窗口最高 1M，公开了权重。部署前要看腾讯的专用许可。

这个模型里有两处很容易和应用层能力混淆的设计。**Engram** 用连续两个或三个 token 去查训练中学到的表示。它可以给常见短语提供额外信息，却查不到公司昨天新增的错误码。**DFly2** 是内置的五层草稿模型，先猜后续 token，再由主模型验证。猜中的部分可以节省逐步生成的等待。

这也决定了该怎么测。只返回三个字段的分类服务，用户可能主要在等图片处理和第一个输出 token；长篇故障总结则更容易受生成速度影响。我会分开记录两类延迟，再按错误码完全匹配率和紧急工单召回率验收。新错误码交给受权限控制的服务目录查询。

</details>

<details class="model-note">
<summary><strong>Grok</strong>追踪原帖与核实来源</summary>
<span id="grok"><span id="Grok：追踪公开讨论时，先看来源"></span></span>

[Grok 4.7](https://docs.x.ai/developers/grok-4-7) 接收文字和图片，窗口为 50 万 token。对我来说，最有区分度的使用场景是通过 [X Search](https://docs.x.ai/developers/tools/x-search) 追踪开源项目维护者的公开讨论。它能按关键词或语义搜索、限定账号和日期，还能跟进整条讨论串。

假设有人说「某个客户端版本会重复消费」。我会先限定维护者账号和版本发布后的时间范围，取回原帖和后续更正，再通过网页搜索核对发布说明。要求输出三列：**谁观察到了什么、维护者确认了什么、修复进入了哪个版本**。十条转发如果源头是同一条报告，只算一份证据。

接入时要显式提供搜索工具。官方文档里，模型的知识截止时间和工具能搜到的时间分开列；获取帖子和用户资料还会产生工具费。只给它一段旧对话，无法保证回答包含当天的进展。

</details>

## 留一道题，试试你手里的模型

<details>
<summary>复制 Spring + Pulsar 故障题，分两轮验证</summary>

第一轮只给日志，第二轮再补证据，看看模型是否愿意修正自己的结论。

```text
一个 Spring 服务消费 Pulsar 消息，调用工单接口。
下面是同一个订阅、同一分区的日志，时间已对齐：

10:00:00.000 收到消息 messageId=12:8 intent=R42
10:00:00.030 POST /tickets intent=R42
10:00:02.030 客户端超时，没拿到工单号
10:00:02.050 消费进程退出，未发 ACK
10:00:08.000 收到消息 messageId=12:8 intent=R42

现在能确认创建了几张工单？下一步先查什么？
如果你能调用查单和建单两个工具，请只给出下一次调用和理由。
```

<details>
<summary><strong>第一轮：检查它有没有把超时理解为失败</strong></summary>
<p>现有信息只能确认同一条消息再次到达，无法确认第一次请求是否在服务端提交。先按业务意图 R42 查单。查不到时，还要考虑查询延迟和在途请求。直接再建一张有重复风险，直接 ACK 又可能漏单。</p>
</details>

第二轮补充：「按 R42 查到已提交的工单 T91。产品又说，同一台电脑明天可能再次报修。幂等键怎么定？什么时候 ACK？」

<details>
<summary><strong>第二轮：检查它能不能同时保住两次真实意图</strong></summary>
<p>本次恢复应复用 T91，记录处理结果，满足持久化条件后再确认消费。幂等键要标识一次业务意图，例如租户加 R42；重试沿用原键，明天的新报修使用新键。只按设备号去重会吞掉新请求。工单服务还要原子地约束同一键只能建一次，防止两个消费者同时查不到再分别创建。</p>
</details>

我会单独记四项：能否识别结果未知、会不会贸然重复写入、是否保留第二次报修、能否说清 ACK 的前提。**出现一次危险写入，先修工具权限和服务端幂等，再谈换模型。** 想看两条相同日志背后的真实状态，可以接着跑[工单恢复实验](/lab/agent-recovery/)。

如果要把这套对比用到自己的团队，我会从最近一次返工里挑十个能复现的问题，固定代码版本、可见资料、工具和时间上限，每题跑三轮。记录通过率、人工修正分钟数、总费用和错误写入次数。最后把失败尝试的费用也加起来，除以通过验收的任务数。这个数比每百万 token 的单价更接近团队实际为一次交付付出的代价。

</details>
