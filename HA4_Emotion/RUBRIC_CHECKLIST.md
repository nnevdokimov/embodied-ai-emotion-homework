# HA4 requirement-to-evidence checklist

Source: **Class 05 — Metaphorical coherence**, slide 42; methodological details on slides 14–23 and 34–41. Exact lecture filename/hash: `data/assignment_source.json`.

| Requirement | Delivered evidence |
| --- | --- |
| At least 12 metaphor/context cases | `cases.json`: 12 distinct figurative contexts/target terms, plus 4 controls |
| Source graph, target graph, explicit node mapping and context | Four input CSVs per case (or explicit shared graph references), with complete sentences, domain labels and intended inferences |
| Connect to the previous work | HA2/HA3 snapshots and `data/linked_course_fields.csv`; inherited concept IDs and separate C/S fields |
| Preservation, coverage, non-conflict | `score_metaphors.py`, integer counts and P/Cov/NC in `results/scores.csv` |
| Weights documented and adjustable; ≥3 settings | `weights.csv`, CLI `--weights`, notebook `simulate(...)`, `results/weight_sensitivity.csv` |
| First-run scope (slide 18) | [Original counts](data/pre_review_scores.csv), [original weights and H](data/pre_review_weight_sensitivity.csv) and [separate graph sensitivity check](results/review_score_comparison.csv) |
| Simple baseline | Unique target-node coverage and normalized label Jaccard |
| Coherent, poor and context-shifted cases | 12 coherent examples, 2 role-reversal mappings, 2 literal shifts; paired controls are excluded from frequency statistics |
| A mismatch with qualitative judgment | [Team judgment](data/qualitative_comparisons.csv) and [error analysis](REPORT.md) explain why two equally coherent expressions score 0.583 and 1.000 |
| Short interpretation and limitations | `interpretation.md` (300 words), `REPORT.md`, `METHODS.md` |
| Reproducibility | Executed notebook; input snapshots; 17 behavioral tests; independent checks, manifest and saved numerical outputs |
| Additional feedback: wordfreq check | Actual wordfreq 3.1.1 execution, 20-term cache/metadata; 12-case H screen and separate 20-concept C diagnostic |
| Additional feedback: live resource lookup | Executed ImageSchemaNet SPARQL query, 200 response, 3 sourced triples, timestamp/hash and generated case applicability |

[Reconstruction notes](INDEPENDENT_REVIEW.md) distinguish archived numerical evidence from restored graph rows.
