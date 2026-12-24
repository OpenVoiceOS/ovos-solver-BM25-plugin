# BM25 plugin documentation

<!-- agent-hint
covers: the reading order of the documentation pages
source: ovos_bm25_solver/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

Rank, extract and summarize text with BM25, with no model.

```mermaid
flowchart LR
    D[documents] --> I[BM25 index in memory]
    Q[query] --> I
    I --> R[documents with scores]
```

For the install and the configuration, read the [README](../README.md).

| Page | What you get there |
| --- | --- |
| [Plugins](plugins.md) | The five entry points, the Common Query reranker and the persona handlers |
| [Use from Python](python.md) | How to rank answers, take a sentence, summarize and search a corpus |
| [Question answering](question-answering.md) | Question and answer corpora, the two dataset classes and their limit |
