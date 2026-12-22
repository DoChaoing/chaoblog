---
title: 不用 LangChain，自己实现一个可评测的最小 RAG
date: 2026-08-17 09:00:00
categories:
  - AI 应用实战
tags:
  - RAG
  - Python
  - 向量检索
description: 用 Python 标准库实现段落检索、带来源的摘录和拒答。再替换检索器或模型，追踪失败发生在哪一步。
---

「什么时候 ACK？」和「什么时候确认消息？」意思很接近。我用同一份文档跑了这两个问题，前者找到答案，后者却拒答了。下面保留这个失败用例，作为替换检索器时的验收题。

## 最小系统边界

先用标准库跑通可评测的检索和引用，再接生成模型。离线基线直接摘录原文，便于区分检索错误和模型改写错误。

```text
文档 → 按空行切段 → 二元字符集合
问题 → 计算交集 → Top-k 检索 → 摘录 / 拒答 → 可选生成
```

## 一个可执行的基线

将下面的代码保存为 `mini_rag.py`，执行 `python3 mini_rag.py`。它使用 Python 3.9+。去掉空白，把英文转为小写，再提取相邻两个字符。查询至少命中两个不同的二元组才接受；这个阈值仅用于展示拒答。

```python
import re

docs = {
    "queue.md": "工单提交成功之后再 ACK。\n\n提前 ACK 会有丢单风险。",
    "model.md": "缓存显存随序列长度增长。",
}
chunks = {f"{file}:{n}": text for file, doc in docs.items()
          for n, text in enumerate(doc.split("\n\n"), 1)}

def grams(text):
    s = re.sub(r"\s+", "", text.lower())
    return {s[i:i+2] for i in range(len(s)-1)}

def search(question, k=2):
    query = grams(question)
    ranked = sorted(((-len(query & grams(t)), key) for key, t in chunks.items()))
    return [key for score, key in ranked if -score >= 2][:k]

def answer(question, k=2):
    ids = search(question, k)
    if not ids:
        return "证据不足"
    return "\n".join(f"[{i}] {chunks[i]}" for i in ids)

if __name__ == "__main__":
    cases = [
        ("什么时候 ACK？", {"queue.md:1"}),
        ("什么时候确认消息？", {"queue.md:1"}),
        ("缓存显存与序列长度？", {"model.md:1"}),
    ]
    for q, gold in cases:
        ids = set(search(q))
        print(q, answer(q), "Recall@2 =", len(ids & gold) / len(gold))
    assert search("什么时候 ACK？", 1) == ["queue.md:1"]
    assert answer("什么时候确认消息？") == "证据不足"
    assert answer("退款时限？") == "证据不足"
```

这三道题的 Recall@2 依次为 `1、0、1`。但第一题也有隐患：两个段落都只命中 `ac` 和 `ck`，正确段落排在前面靠的是 ID 字典序。交换两个段落的位置再看 `answer("什么时候 ACK？", 1)`，排名第一的摘录就只讲了风险。

先修第二题：在检索前把「确认消息」替换成领域词「ACK」，然后重新运行。这个规则能解决这一道题，仍然无法解决第一题的同分问题。保留原始查询和改写查询各自的结果，才能判断改写是否伤到了其他问题。

## 文档切分要保存来源

每个 chunk 至少保存：

- `chunk_id`；
- 文件路径；
- 标题或章节；
- 原始文本；
- 起止位置或页码；
- 文档版本。

固定字符数切分可以作为基线，但标题、段落和代码块边界通常比任意位置更有意义。重叠能减少信息被边界切断的问题，也会增加重复召回和索引体积。

加入 Embedding 时保持 `search(question, k)` 仍返回有序片段 ID。在入库时编码文档，在查询时用匹配的查询编码器取向量；换模型或改变切分后重建索引，并更新标注。不同检索器的分数尺度不同，不能原样复用上面的阈值。

## 用问题集评测检索

为每个问题标记至少一个相关 chunk，形成小型 golden set：

```json
{"query": "如何设置模型超时？", "relevant": ["api-timeout-01"]}
```

如果一道题有 3 个相关片段，前 5 条结果只找到了其中 1 个，那么 Hit@5 为 1（至少命中一次），Recall@5 为 1/3（找回的相关片段占全部相关片段的比例）。只有在每题恰好一个相关片段时，两者才等价。需要多个证据才能回答的问题，单看命中率会高估检索质量。还可以根据场景选择 MRR 或 NDCG@k；k 应与真实传给模型的片段数量一致。

## 再加入答案生成

如果已有本地 Ollama 服务和模型，把下面的代码放进同目录的 `generate.py`，将 `OLLAMA_MODEL` 环境变量设为已经下载的模型名。这个可选步骤不计入上述离线结果。

```python
import json, os, re, urllib.request
from mini_rag import answer, search

def generate(question):
    allowed = set(search(question))
    if not allowed:
        return "证据不足"
    prompt = ("仅根据材料回答，每个结论引用 [文件名:段号]，材料不足就回答证据不足。"
              f"\n材料：\n{answer(question)}\n问题：{question}")
    body = {"model": os.environ["OLLAMA_MODEL"], "prompt": prompt, "stream": False}
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        text = json.load(resp)["response"]
    refs = set(re.findall(r"\[([^\]]+)\]", text))
    return text if refs and refs <= allowed else "证据不足"

print(generate("什么时候 ACK？"))
```

这里仅验证至少一个引用存在，且所有引用都在候选集合里。假如模型回答「必须先 ACK 再提交 [queue.md:1]」，这个校验仍会通过。引用内容是否真的支持结论，需要逐条评估。还可以打开[十个片段的交互实验](/lab/retrieval-evidence/#play)，观察命中率不变但证据缺失的情况。

## 什么时候加入混合检索和重排

Dense 检索擅长语义相似，Sparse/BM25 对产品编号、函数名和精确关键词更敏感。Qdrant 当前 Query API 支持 dense 与 sparse 的混合检索，并使用 RRF 或 DBSF 融合；在候选集合上再使用 reranker，可以提高精度，但会增加延迟与计算成本。

不要因为“混合检索更先进”就直接启用。先分别测 dense-only、sparse-only 和 hybrid，确认它在自己的问题集上确实改善指标。

## 常见失败顺序

1. 文档根本没有答案；
2. 切分破坏了关键信息；
3. Embedding 不适合语言或领域；
4. Top-k 太小或过滤条件错误；
5. 检索正确，但生成忽略证据；
6. 引用存在，但并不支持答案。

按照链路定位问题，比不断修改 Prompt 更有效。

## 官方资料

- [Qdrant：Measuring Retrieval Relevance](https://qdrant.tech/documentation/improve-search/retrieval-relevance/)
- [Qdrant：Hybrid Queries](https://qdrant.tech/documentation/search/hybrid-queries/)
- [Qdrant：Hybrid Search with Reranking](https://qdrant.tech/documentation/tutorials-basics/reranking-hybrid-search/)
