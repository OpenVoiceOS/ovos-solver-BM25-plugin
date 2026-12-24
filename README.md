# BM25 OpenVoiceOS Plugin

<!-- agent-hint
covers: what the package does, install, reranker configuration, solver keys, one example
source: ovos_bm25_solver/__init__.py, ovos_bm25_solver/demo.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) package ranks text with the [BM25](https://en.wikipedia.org/wiki/Okapi_BM25) algorithm. Its plugins rank candidate answers, take the best sentence from a text, and summarize a text. Its classes search a corpus of documents. BM25 compares the words of two texts and needs no model.

The two question solver plugins of the package do not answer. See [Question answering](docs/question-answering.md).

## Install

```bash
uv pip install --prerelease=allow ovos-solver-bm25-plugin
```

Release 0.1.0 does not load the plugin that takes the best sentence from a text, so allow prereleases.

Install the package in the environment that runs OpenVoiceOS. Then restart OpenVoiceOS.

## Configuration

The Common Query pipeline can rank the answers of the skills with `ovos-choice-solver-bm25`. Put this in `mycroft.conf`:

```json
{
  "intents": {
    "ovos-common-query-pipeline-plugin": {
      "reranker": "ovos-choice-solver-bm25"
    }
  }
}
```

The default configuration does not run the Common Query pipeline. Add `ovos-common-query-pipeline-plugin` to the `intents.pipeline` list, as the [manual](https://openvoiceos.github.io/beta-technical-manual/cq-pipeline/) shows. Your list replaces the default list, so keep the other entries in it.

The reranker, the sentence plugin and the summarizer read only `lang` from the keys below.

The corpus classes and the two dataset classes read these keys from the `config` dictionary that you give them:

| Key | Default | Effect |
| --- | --- | --- |
| `lang` | the `lang` of OpenVoiceOS | Language of the corpus. The two dataset classes always use `en-US`. |
| `method` | not set | BM25 variant: `robertson`, `lucene`, `bm25l`, `bm25+`, `atire`, `rank-bm25`, `bm25-pt`. When not set, `bm25s` selects it. |
| `idf_method` | not set | IDF variant: `robertson`, `lucene`, `atire`, `bm25l`, `bm25+`. The solver reads it only with a `method` other than `rank-bm25` and `bm25-pt`. |
| `min_conf` | `0.0` | `retrieve_from_corpus` and `get_spoken_answer` drop a result with a lower score. `0.0` keeps all results. |
| `n_answer` | `1` | Number of documents in the answer of `get_spoken_answer`. |

## Example

```python
from ovos_bm25_solver import BM25MultipleChoiceSolver

solver = BM25MultipleChoiceSolver()
answers = ["very fast", "10m/s", "the speed of light is C"]
for score, answer in solver.rerank("what is the speed of light", answers, lang="en-US"):
    print(score, answer)
```

`rerank` gives each answer with its score, with the best score first.

## Documentation

| Page | What you get there |
| --- | --- |
| [Plugins](docs/plugins.md) | The five entry points, the Common Query reranker and the persona handlers |
| [Use from Python](docs/python.md) | How to rank answers, take a sentence, summarize and search a corpus |
| [Question answering](docs/question-answering.md) | Question and answer corpora, the two dataset classes and their limit |
| [OVOS technical manual: agent plugins](https://openvoiceos.github.io/beta-technical-manual/agent-plugins/) | The solver plugin types and the agent engine types of OpenVoiceOS |

## Credits

![image](https://github.com/user-attachments/assets/809588a2-32a2-406c-98c0-f88bf7753cb4)

> This work was sponsored by VisioLab, part of [Royal Dutch Visio](https://visio.org/), is the test, education, and
> research center in the field of (innovative) assistive technology for blind and visually impaired people and
> professionals. We explore (new) technological developments such as Voice, VR and AI and make the knowledge and expertise
> we gain available to everyone.

## License

MIT, as `pyproject.toml` declares.
