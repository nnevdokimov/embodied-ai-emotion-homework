# Independent review and revision record

Three separate agents audited the original package: (1) exact lecture requirements/methodology, (2) all twelve primary semantic graphs/mappings and resource provenance, (3) code, numerical reproduction, notebook and ZIP. They were instructed to inspect independently and initially made no changes.

## Findings and disposition

| Finding | Original issue | Reviewed correction |
| --- | --- | --- |
| P2: primary source scope | Imagined steel/wood/material/mass and an energy property reduced P without a relevant contextual role | Excluded arbitrary physical attributes; replaced rage energy with the effort implied by fighting the urge; kept original outputs for comparison |
| P2: missing UP-DOWN relation | Joy had absolute ground coordinates but no ending-height > starting-height comparison | Added `higher_than`→`improves_on` and a physical lifting cause→joy mapping; no weight or qualitative-label fitting |
| P2: non-local target evidence | Evidence for helper/memory/support relations repeated the short metaphor phrase instead of the supporting clause | Exact sentence substrings and explicit assertion/inference/potential statuses in the reviewed target tables |
| P2: undefined diagnostics | Scorer legitimately returned undefined H, but diagnostic regression crashed; constant frequency also divided by zero | Finite-pair selection with exclusions/actual n; explicit null correlations and residualization; guarded profile/scope comparisons and plots; two integration tests |
| P3: anger causality | `triggers anger` could imply onset, although the sentence describes boiling over | Narrowed to inferred `intensifies` existing anger |
| Clarification: qualitative mismatch | A label “coherent” alone did not define a numerical disagreement | Explicit post-review approximate qualitative tie between flood and anger, with its generated/post-hoc status and a graph-level explanation |

## Version history and numerical evidence

The original delivered `HA4_Emotion_2026-12-13.zip` remains unchanged outside this package. Its SHA-256 is recorded in `data/review_baseline.json`. `data/pre_review_scores.csv` and `pre_review_weight_sensitivity.csv` preserve the original outputs; `data/review_changes.csv` records the seven input-level corrections. `results/review_score_comparison.csv` shows every before/after H, including unchanged cases.

These are post-review representation corrections, not a preregistered scope or an outcome-blind study. Weights and qualitative case labels were not tuned. The corrected functional scope is primary; the original supplied configuration remains the stress-test version, rather than silently disappearing.

## Verification

The initial reviewers independently reproduced the sixteen-case arithmetic, 48 weighted scores, correlations, 13 tests, executed notebook and original ZIP. The revised implementation adds two integration tests, for **15 tests**. A follow-up semantic review confirmed the new central schema relation, source eligibility, exact evidence, and synchronized literal control, with no remaining blocking semantic contradictions in the delivered CSV/config.

Final notebook/ZIP and content checks are repeated on the revised package after this review. These checks establish consistency and reproducibility on the available data. They do not turn AI-generated case judgments into independent human annotation or prove cognitive validity.
