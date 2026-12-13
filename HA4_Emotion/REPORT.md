# HA4 Emotion — reviewed results and error analysis

## Scores on the reviewed functional scope

Weights: α=.40, β=.30, γ=.30. Scope now excludes arbitrary physical attributes; the review corrections and pre-review scores are retained. NC counts only tests with two mapped endpoints. Omissions remain in P.

| Case | P | Cov | NC | H | Node baseline |
| --- | --- | --- | --- | --- | --- |
| Bottled emotions | 3/5 | 3/5 | 3/3 | 0.720 | 0.800 |
| Anger boiled over | 5/5 | 5/5 | 5/5 | 1.000 | 1.000 |
| A flood of joy | 2/6 | 2/4 | 4/4 | 0.583 | 0.750 |
| Fear held him back | 5/5 | 5/6 | 5/5 | 0.950 | 1.000 |
| Heaviness weighed her down | 5/5 | 5/6 | 5/5 | 0.950 | 1.000 |
| Anxiety held her back | 3/5 | 3/5 | 3/3 | 0.720 | 0.800 |
| Rage held in check | 5/5 | 5/6 | 5/5 | 0.950 | 1.000 |
| Panic pushed him to leave | 4/6 | 4/6 | 5/5 | 0.767 | 0.800 |
| Nostalgia pulled her home | 4/5 | 4/6 | 5/5 | 0.820 | 1.000 |
| Resentment drove them apart | 5/5 | 5/6 | 5/5 | 0.950 | 1.000 |
| Joy lifted her spirits | 5/5 | 5/6 | 5/5 | 0.950 | 0.833 |
| She sank into sadness | 4/6 | 4/6 | 4/4 | 0.767 | 0.833 |
| Bottled emotions: reversed roles | 1/5 | 1/5 | 2/3 | 0.340 | 0.800 |
| Fear: reversed force roles | 1/5 | 1/6 | 4/5 | 0.370 | 1.000 |
| Bottled liquid: literal context | 5/5 | 5/7 | 5/5 | 0.914 | 0.714 |
| Backpack: literal physical load | 5/5 | 5/5 | 5/5 | 1.000 | 1.000 |

![Scores and baseline](figures/score_comparison.png)

## Independent review and corrected representation

Three independent review tasks examined lecture compliance, semantic annotations, and implementation/reproducibility. The original arithmetic reproduced correctly, but review identified avoidable source-scope details, a missing central UP-DOWN comparison in joy, non-local target evidence, and a diagnostic crash for undefined H or constant frequencies. All were corrected; see `INDEPENDENT_REVIEW.md` and the input-level change log.

These are post-review corrections made after seeing the initial outputs. We do not present them as preregistered or claim the initial scope was unchanged. The original ZIP remains separately available with its hash in `data/review_baseline.json`; original scores/profiles and full before/after differences are bundled. Weights and qualitative labels were not fitted or relabeled.

## What the controls establish

For bottled emotions, role reversal reduces H from 0.720 to 0.340 while target-node coverage remains 0.800. For fear, reversal reduces H from 0.950 to 0.370 while node coverage remains 1.000. Effort-overcomes-barrier becomes fear-overcomes-effort, opposite to the target effort-overcomes-fear. Missing counterparts are left uncovered rather than mislabeled as contradictions.

The literal bottled case scores 0.914 and the physical backpack case 1.000. The backpack source graph is shared with emotional heaviness under the same functional scope. High H is compatible with no cross-domain metaphor. There is no metaphor-detection accuracy claim.

## An explicit disagreement with the qualitative comparison

Our explicit post-review qualitative comparison treats “a flood of joy washed over her” and “his anger boiled over” as approximately tied in contextual metaphor coherence: both are readily interpretable fluid-imagery expressions in the supplied sentences. This comparison is an authored interpretive expectation, not independent human gold data or a preregistered hypothesis; it is recorded in `data/qualitative_comparisons.csv`.

The graph model separates them strongly: H=0.583 versus 1.000. In flood, two boundary relations are omitted and two relations are uncovered after physical flood and current map to the same emotional node. Only 2 of 6 selected source edges survive and 2 of 4 target edges are covered. NC is still 1.000 because uncovered structure is not an explicit contradiction. This explains the disagreement through compact graph design, not an objective defect in the natural phrase.

The earlier joy graph did not explicitly represent ending-height > starting-height, although its labels said “upward.” It now represents that comparison and the lifting cause with corresponding target relations. Its H changes from 0.690 to 0.950. Unlike retaining a genuine representation limitation, failing to encode the central schema was a defect to correct. The original result remains in the review comparison.

## Weight and denominator sensitivity

No strict reversal occurs among the twelve coherent primary cases across the three profiles; ties are retained. Across all sixteen cases there are 2 pair/profile reversal records, involving the two poor mappings. Records are profile comparisons, not independent case pairs. Restricting P to mapped endpoints changes balanced H by up to 0.160; the full alternative is exported. These are illustrative checks, not an exhaustive robustness proof.

![Weight sensitivity](figures/weight_sensitivity.png)

## Executed lexical-frequency checks

wordfreq 3.1.1 was run for all twenty course terms; its values match the inherited frequency subset. The H screen uses twelve coherent contexts with distinct target terms, excluding repeated controls. Pearson r=-0.141, Spearman ρ=-0.033; two-sided permutation p=0.670 (10,000 shuffles, seed 20261213). Centered residualization changes H by at most 0.046; residualized/original rank correlation is 0.961. These are reviewed graph results; the earlier numbers are retained in the original ZIP.

Separately, inherited C over twenty concepts has Pearson r=0.404 and Spearman ρ=0.385. The prior 0.385 description refers to Spearman. C residuals and equal-weight A changes are recomputed in `inherited_C_wordfreq_check.csv`; earlier homework files remain untouched.

Diagnostics now explicitly list excluded case IDs/reasons and actual n. Missing or nonfinite H/frequency does not become zero. With fewer than three finite pairs or constant frequency/response, correlation and residualization are undefined. Profile/scope comparisons skip unavailable components and report the exclusions; plots label unavailable H as undefined.

The sample is small, selected, and annotated by the same authoring process. The permutation p value does not establish absence of confounding; word frequencies mix senses. No frequency enters H, and this analysis does not measure overlap with language-model training data.

![Frequency checks](figures/wordfreq_check.png)

## Executed external lookup and honest provenance

The saved live query returned HTTP 200 and three `isnet:activates` triples: Halt→BLOCKAGE, Motion→SOURCE_PATH_GOAL, and SelfMotion→SOURCE_PATH_GOAL. Raw query/response, redirect, timestamp and hash are preserved. These sourced triples anchor physical-source patterns; applying them to our fear, anxiety or nostalgia contexts is a separate generated decision. FrameNet is not presented as an additionally executed source.

All contexts, compact graph extensions, mappings, semantic-equivalence judgments and qualitative labels were AI-authored/generated, not independent human gold data or corpus evidence. The first five seminar scores were already known before the extension. Source evidence now localizes target claims and distinguishes assertion, figurative interpretation, inference and potential actions.

## Limits and a next validation step

P, Cov and NC depend on source detail, target coverage, graph collapse and selected scope. The numerical program checks structure and arithmetic; it cannot establish that predicates mean the same thing. A next evaluation would freeze inputs, obtain blinded independent human judgments on new contexts, adjudicate disagreement and evaluate held-out cases. The package demonstrates an inspectable simulator and its failure cases, not a validated account of human metaphor understanding.

![Example directed graphs](figures/fear_graph_pair.png)
