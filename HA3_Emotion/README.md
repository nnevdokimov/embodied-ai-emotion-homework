# HA3 Emotion Schema-Enriched Semantic Network

This submission extends the **HA2 Emotion semantic network** (25 taxonomy concepts, 2 literal metaphor sources, 26 baseline edges) with **image-schema annotations** for **20 contextualized expressions** covering all twenty Emotion inventory concepts (`EM01`–`EM20`). HA0, HA1, HA2, and HA3 share the same concept IDs, target senses, and WordNet mapping statuses.

## Deliverables

- **`annotations.csv`** — 20 contextualized expression annotations with `expression`, `target`, `schemas`, `confidence` (separate 1–3 confidences for primary and secondary schemas), `context_span`, `bodily_pattern`, `rationale`, `alternative_analysis`, and `provenance`.
- **`nodes.csv`** — 69 typed nodes across 5 explicit `node_type` categories: `Concept` (25), `SourceDomain` (2), `ImageSchema` (8: 7 canonical Class 04 schemas + 1 outside-repertoire finding `TEMPERATURE`), `Expression` (20), and `Frame` (14).
- **`edges.csv`** — 142 typed edges preserving all 26 HA2 baseline edges (`is_a`, `associated_with`, `metaphorical_source_for`) and adding `evokes`, `structured_by`, `co_activates_with`, `instantiates`, and `participates_in`.
- **`annotation_guide.md`** — One-page annotation guide (seven schemas + outside-repertoire policy, 1–3 confidence scale, primary/secondary co-activation rule, two worked examples, reconciliation rule).
- **`interpretation.md`** — 300-word analysis of which annotations would change if the context changed.
- **`rule_baseline.py`** & **`results/rule_baseline_audit.csv`** — Transparent lexical rule-based baseline and row-by-row manual error audit (`55%` primary accuracy, `9` primary errors across 5 failure categories).
- **`HA3_schema_graph.ipynb`** — Reproducible notebook generating all CSVs and figures (`network.png`, `results/rule_audit.png`).
- **`verify_submission.py`** & **`manifest.json`** — Independent stdlib regression and SHA-256 integrity checks.

## Reproduce

All input data are bundled under `data/` (no external downloads required). From this folder:

```bash
python3 -m pip install -r requirements.txt
python3 -m jupyter nbconvert --to notebook --execute --inplace HA3_schema_graph.ipynb
python3 verify_submission.py
```

To refresh `manifest.json` after an intentional revision, run `python3 verify_submission.py --write-manifest`.
