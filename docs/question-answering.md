# Question answering

<!-- agent-hint
covers: question and answer corpora, the SQuAD and FreebaseQA classes, the methods that fail and the query method
source: ovos_bm25_solver/__init__.py, ovos_bm25_solver/demo.py
generated: no
verify: python3 docs/check_examples.py
see: python.md, plugins.md
-->

This page shows how to search question and answer pairs. It also states which methods fail.

## Limit

`get_spoken_answer`, `spoken_answer` and `retrieve_from_corpus` of `BM25QACorpusSolver` fail for every question. The `QACorpusSolver` base class of `ovos-plugin-manager` gives `lang` to its parent method as a positional argument. The parent method does not see it as a keyword. It tries to detect the language, and then gets `lang` two times. The error is `TypeError`.

When no language detection plugin loads, a question of more than one word raises a `ValueError` first. Methods that call these three, such as `stream_utterances`, fail too. With `lang`, `search` catches the error and returns an empty dictionary. See [ovos-plugin-manager issue 530](https://github.com/OpenVoiceOS/ovos-plugin-manager/issues/530).

The two dataset classes inherit from `BM25QACorpusSolver`, so their plugins do not answer.

## Get an answer with query

`load_corpus` takes a dictionary of questions and answers. It indexes the questions. `query` returns the closest questions and does not use the failing method. Read the answer from `answers`:

```python
from ovos_bm25_solver import BM25QACorpusSolver

solver = BM25QACorpusSolver({"lang": "en-US"})
solver.load_corpus({
    "what is the capital of France": "Paris",
    "what is the capital of Portugal": "Lisbon",
})

for question, score in solver.query("capital of Portugal", k=1):
    print(solver.answers[question], score)
```

`query` does not apply `min_conf`. Keep `k` at or below the number of questions. The default is 3.

## SQuAD

`BM25SquadQASolver` uses the [SQuAD dataset](https://rajpurkar.github.io/SQuAD-explorer/). It does not load the data when you create it. Call `load_squad_corpus`, which downloads the training file from the [chrischute/squad](https://github.com/chrischute/squad) repository. It keeps the first answer of each question. Its language is `en-US`.

```python
from ovos_bm25_solver.demo import BM25SquadQASolver

solver = BM25SquadQASolver()
solver.load_squad_corpus()

for question, score in solver.query("is there life on mars", k=1):
    print(solver.answers[question], score)
```

## FreebaseQA

`BM25FreebaseQASolver` uses the [FreebaseQA dataset](https://github.com/kelvin-jiang/FreebaseQA). It downloads the training file and indexes it when you create it. It keeps the first answer name of each question. Its language is `en-US`.

```python
from ovos_bm25_solver.demo import BM25FreebaseQASolver

solver = BM25FreebaseQASolver()

for question, score in solver.query("what is the capital of france", k=1):
    print(solver.answers[question], score)
```

---

[← Prev](python.md) · [Home](index.md)
