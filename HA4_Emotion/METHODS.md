# Operational definitions and annotation rules

## Scope and formulas

Each compact graph has 5–8 nodes and 4–8 typed relations including explicit course anchors. Only rows with `scope=selected` enter the score. Anchor rows preserve links to expressions/schemas and do not enter either edge denominator. The primary run keeps all originally selected edges, even when a physical property has no matching emotional role. The first-run numerical exports are fixed references. Reconstructed input rows and the limits of their recovery are described in [the review record](INDEPENDENT_REVIEW.md).

A separate run uses the later representations in `sensitivity/`. It changes only graph, mapping and test files listed in `sensitivity/overrides.json`. Both runs apply the same three weight profiles to the same sentences. The team’s [qualitative comparison](data/qualitative_comparisons.csv) is an interpretation made after inspecting the cases. It never enters the formula.

- **P** = preserved selected source edges / all selected source edges.
- **Cov** = unique covered target edges / selected target edges.
- **NC** = non-conflicting tested correspondences / all tested correspondences.
- **H** = αP + βCov + γNC, with finite nonnegative weights summing to one.

The primary definition follows the practical instructions on slide 38. Slides 17–18 also use the term “testable.” To expose that ambiguity, `P_mapped_only` divides preserved edges by source edges whose endpoints are both mapped; `H_mapped_only` keeps Cov/NC fixed. This is a reported alternative, not a replacement of the primary scores.

Weights are balanced (.40/.30/.30), preservation-heavy (.70/.15/.15), and coverage-heavy (.15/.70/.15). They were inherited from the seminar and were not fitted to the qualitative judgments. Zero denominators produce `None`, JSON null or an empty CSV cell; missing files are errors. Undefined components make H undefined even if their weight is zero. No missing value becomes 0 or 1.

## Relation judgments

A preserved source edge needs an existing selected target edge, matching mapped endpoints and direction, a functionally comparable relation, compatible polarity, and a contextual rationale. These semantic equivalence decisions are explicit generated annotations. The program validates and aggregates them; it does not independently understand the sentence or verify predicate meanings. New target annotations distinguish assertions, inferences and potential events. Some inherited seminar examples abbreviate evidence with ellipses. A schema anchor is an annotation, not an asserted event.

`omitted`: at least one endpoint is unmapped. Keep the source edge in primary P; omit it from NC tests. `uncovered`: both endpoints are mapped but no accepted target relation exists. It lowers P and is not an explicit conflict. `conflicting`: an annotated direction or polarity reversal, with a specific existing target edge. Target-only relations are `extended`; they lower Cov, not NC. Multiple source edges explaining one target edge count once in Cov. Many-to-one mappings are allowed and their lost structure is visible, including the flood and panic cases.

One row per selected source edge records the decision, provenance, context and rationale. Confidence 3 means the context directly supports the role correspondence; 2 means a plausible inferred mapping; 1 means tentative. Confidence is documented, not an extra hidden score weight. Potential speaking, shouting, submission, and return events must not be interpreted as observed events unless the sentence states that they occurred.

## Baselines and counterexamples

The primary relation-blind baseline is unique matched target nodes / all selected target nodes. A second baseline uses Jaccard of normalized complete node labels, not technical IDs. High literal overlap and high structural alignment are possible without metaphor. No classification threshold, accuracy or cognitive-validity claim is derived from these scores.

The poor mappings use the same graph structures and contexts as their coherent counterpart. They swap roles without changing node coverage. Literal controls retain the physical structure while changing the target context. These pairs demonstrate a mechanism; they are not independent samples for significance testing.

## Frequency diagnostic

The executed wordfreq function is `zipf_frequency(term, 'en', wordlist='large')`; log10 occurrences per million = Zipf − 3. The frequency analysis uses the main scores for 12 coherent metaphors with distinct target terms. Pearson and Spearman correlations, a two-sided 10,000-shuffle test (seed 20261213), and centered OLS residualization are reported. This is an exploratory frequency-association screen on authored examples, not evidence about model-training contamination.

The inherited C check uses all 20 concepts separately. It exports C residuals and the resulting change in equal-weight A, keeping missing S unavailable. Pearson and Spearman answer different questions; their values must be labelled. Neither C nor S nor frequency enters H. The residualized H diagnostic can leave [0,1] and is not proposed as a revised coherence score.

## External evidence

The normal run uses a saved successful lookup, preserving reproducibility if the public endpoint becomes unavailable. `refresh_resources.py` actually executed `isnet:activates` queries through the canonical Framester SPARQL endpoint. `resources/frame_schema_links.csv` records the resulting Motion/SelfMotion→SOURCE_PATH_GOAL and Halt→BLOCKAGE triples. `case_resource_alignment.csv` separates the sourced triple from our generated applicability judgment.

The endpoint's actual redirect and HTTP response are logged. The physical resource anchors neither validate a whole metaphor nor justify changing an original HA3 schema retrospectively. All original utterances/annotations and compact taxonomy concepts remain in separate course snapshots.
