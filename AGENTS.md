# Agent notes

This package gives BM25 solver plugins for OpenVoiceOS: rerank, best sentence, summary and corpus search.

## Map

| Path | Holds |
| --- | --- |
| `ovos_bm25_solver/__init__.py` | The corpus, QA corpus, multiple choice, evidence and summarizer classes |
| `ovos_bm25_solver/demo.py` | The SQuAD and FreebaseQA question solvers |
| `ovos_bm25_solver/version.py` | The version block that the release workflows write |
| `pyproject.toml` | Dependencies, the `test` extra and the entry points |
| `test/` | The entry point tests and the stderr test |
| `docs/` | The documentation and `check_examples.py` |

The solver base classes are in `ovos_plugin_manager.templates.solvers` of `ovos-plugin-manager`.

## Test

`.github/workflows/build-tests.yml` calls the shared build workflow of `OpenVoiceOS/gh-automations`. That workflow runs `uv build`, installs the wheel with the `test` extra, and runs `pytest test -v`.

The same tests on an editable install:

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test -v
```

The documentation check needs no install:

```bash
python3 docs/check_examples.py
```

The workflow files run no lint command.

## Rules that the tests enforce

- The package declares five entry points (`test/test_entry_points.py`). Change the count there when you add or remove one.
- Each entry point loads the class that it names, and that class is a subclass of the base class of its group.

- The entry point test reads the installed metadata. Install the package again after you change an entry point.
- `load_corpus` and `query` write no `bm25s` progress output to stderr (`test/test_progress.py`). Give `show_progress=False` to each `bm25s` call.

## Releases

A merge into `dev` publishes a prerelease (`release_workflow.yml`). A push to `master` publishes a stable release (`publish_stable.yml`). Both write `version.py`, so do not edit it.

Open pull requests against `dev`.
