# Use from Python

<!-- agent-hint
covers: language handling, rerank, best sentence, summary and corpus search from Python
source: ovos_bm25_solver/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, question-answering.md
-->

This page shows how to use each class without a running OpenVoiceOS.

## Language

Give `lang` as a keyword argument. Without it, `rerank` and `query` use the `lang` of the solver. These methods try to detect the language instead: `select_answer`, `extract_answer`, `get_best_passage`, `tldr`, `get_spoken_answer`, `spoken_answer`, `long_answer`, `visual_answer`, `search` and `retrieve_from_corpus`. The methods `get_data`, `get_expanded_answer` and `stream_utterances` call `get_spoken_answer`, so they also try to detect it. The detection needs a language detection plugin of `ovos-plugin-manager`, and this package installs none.

The solver removes English stopwords when the language is English. It removes no stopwords for other languages. It gives `bm25s` no stemmer, so different forms of a word do not match.

## Rank answers

`BM25MultipleChoiceSolver` ranks a list of answers against a question.

```python
from ovos_bm25_solver import BM25MultipleChoiceSolver

solver = BM25MultipleChoiceSolver()
question = "what is the speed of light"
answers = ["very fast", "10m/s", "the speed of light is C"]

ranked = solver.rerank(question, answers, lang="en-US")
best = solver.select_answer(question, answers, lang="en-US")
index = solver.select_answer(question, answers, lang="en-US", return_index=True)
```

`rerank` returns a list of `(score, answer)` pairs, with the best score first. `select_answer` returns the best answer, or its position in the list with `return_index=True`.

## Take the best sentence

`BM25EvidenceSolverPlugin` splits a text at line breaks and at sentence ends. It returns the sentence that BM25 ranks first for the question.

```mermaid
flowchart LR
    T[text] --> L[lines]
    L --> S[sentences]
    S --> R[BM25 rank against the question]
    R --> B[first sentence]
```

```python
from ovos_bm25_solver import BM25EvidenceSolverPlugin

text = """Mars is the fourth planet from the Sun. It is a dusty, cold, desert world.
NASA has rovers that explore the surface of Mars."""

solver = BM25EvidenceSolverPlugin()
print(solver.extract_answer(text, "how many rovers explore Mars", lang="en-US"))
```

## Summarize a text

`BM25SummarizerPlugin` splits a document into sentences. It ranks each sentence against the whole document, and returns the first three. A blank line separates the sentences. They come in score order, which can differ from their order in the document.

```python
from ovos_bm25_solver import BM25SummarizerPlugin

document = (
    "Mars is the fourth planet from the Sun. Mars is a cold desert world. "
    "Mars has seasons and polar ice caps. Rovers explore the surface of Mars."
)

print(BM25SummarizerPlugin().tldr(document, lang="en-US"))
```

Give a document with three sentences or more.

## Search a corpus

`BM25CorpusSolver` indexes a list of documents in memory and searches it. Each `load_corpus` call replaces the index.

```python
from ovos_bm25_solver import BM25CorpusSolver

solver = BM25CorpusSolver({"lang": "en-US", "n_answer": 2})
solver.load_corpus([
    "a cat is a feline and likes to purr",
    "a dog is the human's best friend and loves to play",
    "a bird is a beautiful animal that can fly",
    "a fish is a creature that lives in water and swims",
])

print(solver.get_spoken_answer("does the fish purr like a cat?", lang="en-US"))
print(solver.retrieve_from_corpus("which animal can fly", lang="en-US", k=2))

for document, score in solver.query("which animal can fly", k=2):
    print(document, score)
```

| Method | Returns | Applies `min_conf` |
| --- | --- | --- |
| `get_spoken_answer` | `n_answer` documents, joined with `. ` | yes |
| `retrieve_from_corpus` | a list of `(score, document)` pairs | yes |
| `query` | `(document, score)` pairs, one at a time | no |

Keep `k` and `n_answer` at or below the number of documents.

Without `min_conf`, the solver returns documents even when no word matches. It returns only text from the corpus, and it matches words, not meaning. A large corpus needs more memory and more time to index.

To make your own plugin, make a subclass of `BM25CorpusSolver` that calls `load_corpus`. Declare it as an entry point in the `opm.solver.question` group.

---

[← Prev](plugins.md) · [Home](index.md) · [Next →](question-answering.md)
