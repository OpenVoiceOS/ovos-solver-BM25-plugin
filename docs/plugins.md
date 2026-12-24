# Plugins

<!-- agent-hint
covers: the entry points of the package, the Common Query reranker and ovos-persona
source: pyproject.toml, ovos_bm25_solver/__init__.py, ovos_bm25_solver/demo.py
generated: no
verify: python3 docs/check_examples.py
see: python.md, question-answering.md
-->

This page lists the entry points of the package. It shows how the Common Query pipeline and `ovos-persona` use them. For the sentence plugin and the summarizer, see [Use from Python](python.md).

## Entry points

| Entry point | Group | Class | What it does |
| --- | --- | --- | --- |
| `ovos-choice-solver-bm25` | `opm.solver.multiple_choice` | `BM25MultipleChoiceSolver` | Ranks a list of answers against a question |
| `ovos-evidence-solver-bm25` | `opm.solver.reading_comprehension` | `BM25EvidenceSolverPlugin` | Takes the best sentence from a text |
| `ovos-summarizer-bm25` | `opm.solver.summarization` | `BM25SummarizerPlugin` | Takes 3 sentences from a text |
| `ovos-solver-bm25-squad-plugin` | `opm.solver.question` | `BM25SquadQASolver` | Does not answer |
| `ovos-solver-bm25-freebase-plugin` | `opm.solver.question` | `BM25FreebaseQASolver` | Does not answer |

`ovos-plugin-manager` marks the solver base classes as deprecated, and the classes log a warning. The [agent plugins page](https://openvoiceos.github.io/beta-technical-manual/agent-plugins/) of the manual maps each solver group to an agent engine group.

## Common Query reranker

The [Common Query pipeline](https://openvoiceos.github.io/beta-technical-manual/cq-pipeline/) asks the skills a question and can rank their answers with a reranker. The [README](../README.md#configuration) shows the configuration that selects `ovos-choice-solver-bm25`. The default configuration does not run this pipeline.

```mermaid
flowchart LR
    Q[question] --> S[skills]
    S --> A[answers]
    A --> R[BM25 rerank]
    Q --> R
    R --> F[scores of min_reranker_score or more]
    F --> B[best answer]
```

Two keys of the pipeline section change what you get with BM25:

- `min_reranker_score` (default `0.2`): the pipeline drops each answer with a lower score. BM25 scores are not limited to the range 0 to 1.

  An answer that shares no word with the question gets the score 0. The score also depends on the number of answers. Take an answer that shares one word with the question, one time in each. When it is the only answer, its score is below `0.2`.

  When the pipeline drops all answers, it gives no answer. Set `min_reranker_score` to `0` to stop this filter.
- `ignore_skill_scores` (default `true`): the order of the reranker replaces the confidence order of the skills.

## Persona

[ovos-persona](https://github.com/OpenVoiceOS/ovos-persona) uses plugins of the `opm.solver.question` group as handlers of a persona.

Do not list `ovos-solver-bm25-squad-plugin` or `ovos-solver-bm25-freebase-plugin` as a handler. Each question to them raises an error, and `ovos-persona` tries the next handler. The Freebase plugin also downloads its dataset when `ovos-persona` creates it. See [Question answering](question-answering.md).

The other three plugins are not persona handlers.

---

[Home](index.md) · [Next →](python.md)
