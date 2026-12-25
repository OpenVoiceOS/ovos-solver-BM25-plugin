#!/usr/bin/env python3
"""Compare the tables and code blocks of the docs with the source files.

Reads the source as text and AST. Imports the standard library only and never
the package. Exits 1 on a difference.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
MODULES = {
    "ovos_bm25_solver": ROOT / "ovos_bm25_solver" / "__init__.py",
    "ovos_bm25_solver.demo": ROOT / "ovos_bm25_solver" / "demo.py",
}
TREES = {name: ast.parse(path.read_text()) for name, path in MODULES.items()}
CLASSES = {name: {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
           for name, tree in TREES.items()}
errors = []


def compare(what, documented, source):
    if documented != source:
        errors.append(f"{what}: docs {documented!r}, source {source!r}")


def table(page, first_header):
    """Rows of the table of `page` whose first column is `first_header`."""
    rows, inside = [], False
    for line in (ROOT / page).read_text().splitlines():
        if line.startswith(f"| {first_header} |"):
            inside = True
        elif inside and not line.startswith("|"):
            break
        elif inside and not line.startswith("| ---"):
            rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows


def method(module, cls, name):
    return next(n for n in CLASSES[module][cls].body
                if isinstance(n, ast.FunctionDef) and n.name == name)


def class_list(cls, name):
    for node in CLASSES["ovos_bm25_solver"][cls].body:
        if isinstance(node, ast.Assign) and node.targets[0].id == name:
            return ast.literal_eval(node.value)


# entry points
project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
declared = {name: (group, value.split(":")[1])
            for group, eps in project["entry-points"].items()
            for name, value in eps.items()}
documented = {r[0].strip("`"): (r[1].strip("`"), r[2].strip("`"))
              for r in table("docs/plugins.md", "Entry point")}
compare("entry points", documented, declared)
print(f"entry points compared: {len(declared)}")

# configuration keys and defaults
defaults = next(ast.literal_eval(n.values[1])
                for n in ast.walk(method("ovos_bm25_solver", "BM25CorpusSolver", "__init__"))
                if isinstance(n, ast.BoolOp) and isinstance(n.values[1], ast.Dict))
expected = {k: "not set" if v is None else f"`{v}`" for k, v in defaults.items()}
expected["lang"] = "the `lang` of OpenVoiceOS"
keys = {r[0].strip("`"): (r[1], r[2]) for r in table("README.md", "Key")}
compare("config keys and defaults", {k: v[0] for k, v in keys.items()}, expected)
for key, source_name in (("method", "METHODS"), ("idf_method", "IDF_METHODS")):
    listed = re.findall(r"`([^`]+)`", keys.get(key, ("", ""))[1].split(". ")[0])
    compare(f"values of {key}", listed, class_list("BM25CorpusSolver", source_name))
print(f"config keys compared: {len(expected)}")

# language of the dataset classes
for cls in ("BM25SquadQASolver", "BM25FreebaseQASolver"):
    lang = next(n.value.value for n in ast.walk(method("ovos_bm25_solver.demo", cls, "__init__"))
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "internal_lang")
    compare(f"language of {cls}", "en-us", lang.lower())
print("dataset class languages compared: 2")

# number of sentences in a summary
top_k = next(kw.value.value
             for n in ast.walk(method("ovos_bm25_solver", "BM25SummarizerPlugin", "get_tldr"))
             if isinstance(n, ast.Call) for kw in n.keywords if kw.arg == "k")
row = next(r for r in table("docs/plugins.md", "Entry point") if "summarizer" in r[0])
compare("sentences in a summary", row[3], f"Takes {top_k} sentences from a text")
print("summary length compared: 1")

# code blocks
python_blocks = json_blocks = 0
for page in PAGES:
    text = page.read_text()
    for block in re.findall(r"^```python\n(.*?)^```", text, re.S | re.M):
        python_blocks += 1
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if alias.name not in CLASSES.get(node.module, {}):
                        errors.append(f"{page.name}: {node.module} has no class {alias.name}")
    for block in re.findall(r"^```json\n(.*?)^```", text, re.S | re.M):
        json_blocks += 1
        reranker = json.loads(block)["intents"]["ovos-common-query-pipeline-plugin"]["reranker"]
        compare(f"{page.name}: group of {reranker}",
                declared.get(reranker, ("no such entry point",))[0],
                "opm.solver.multiple_choice")
print(f"python blocks checked: {python_blocks}, json blocks checked: {json_blocks}")

# each page is in the index
index = (ROOT / "docs" / "index.md").read_text()
pages = [p.name for p in PAGES[1:] if p.name != "index.md"]
for name in pages:
    if f"]({name})" not in index:
        errors.append(f"docs/index.md does not link {name}")
print(f"pages checked against the index: {len(pages)}")

for error in errors:
    print("DIFF", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
