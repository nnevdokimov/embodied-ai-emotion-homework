# HA3 Emotion Schema-Enriched Semantic Network

This submission extends the **HA2 Emotion semantic network** (25 taxonomy concepts, 2 literal metaphor sources, 26 baseline edges) with **image-schema annotations** for **20 contextualized expressions** covering all twenty Emotion inventory concepts (`EM01`–`EM20`). HA0, HA1, HA2, and HA3 share the same concept IDs, target senses, and WordNet mapping statuses.

## Deliverables

- **`annotations.csv`** — 20 contextualized expression annotations with `expression`, `target`, `schemas`, `confidence` (separate 1–3 confidences for primary and secondary schemas), `context_span`, `bodily_pattern`, `rationale`, `alternative_analysis`, and `provenance`.
- **`nodes.csv`** — 69 typed nodes across 5 explicit `node_type` categories: `Concept` (25), `SourceDomain` (2), `ImageSchema` (8: 7 canonical Class 04 schemas + 1 outside-repertoire finding `TEMPERATURE`), `Expression` (20), and `Frame` (14).
- **`edges.csv`** — 141 typed edges preserving all 26 HA2 baseline edges (`is_a`, `associated_with`, `metaphorical_source_for`) and adding `evokes`, `structured_by`, `co_activates_with`, `instantiates`, and `participates_in`.
- **`annotation_guide.pdf`** — One-page guide with seven schema definitions, a confidence scale, a co-activation rule, two worked examples, and a reconciliation rule. The editable source is `annotation_guide.md`.
- **`interpretation.md`** — 300-word analysis of which annotations would change if the context changed.
- **`rule_baseline.py`** and **`results/rule_baseline_audit.csv`** — Lexical baseline with 55% primary accuracy and 25% exact label-set accuracy. The audit joins fifteen individual analyses covering nine primary errors and six additional secondary-schema omissions from `data/manual_error_analysis.csv`.
- **`HA3_schema_graph.ipynb`** — Reproducible notebook generating all CSVs and figures (`network.png`, `results/rule_audit.png`).
- **`network.png`** — Concept-level projection with `Expression` and `Frame` nodes omitted. Dashed links project expression-level `co_activates_with` relations onto target concepts; the complete graph is in `nodes.csv` and `edges.csv`.
- **`verify_submission.py`** and **`manifest.json`** — Independent checks of annotation spans, audit coverage, graph structure, and file integrity.

## Reproduce

All input data are bundled under `data/` (no external downloads required). Use Python 3.10 or later. From this folder:

```bash
python3 -m pip install -r requirements.txt
python3 -m jupyter nbconvert --to notebook --execute --inplace HA3_schema_graph.ipynb
python3 verify_submission.py
```

The verifier checks PNG structure and the embedded fingerprint of each figure's source code and input tables. Matplotlib and the local font renderer can produce different pixel bytes for those inputs. The manifest checks the contents of the other files, using the source cells for the notebook. A regular rerun uses the existing manifest. To record intentional changes after regenerating the outputs, run `python3 verify_submission.py --write-manifest`.
