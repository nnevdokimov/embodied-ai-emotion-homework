# How the two graph versions are related

## First calculation

The original [component counts](data/pre_review_scores.csv) and [three weight profiles](data/pre_review_weight_sensitivity.csv) are the reference for the main experiment. We retain the source relations selected at that point, including details that have no target counterpart. This follows the scope rule on Class 05 slide 18.

The repository contained these numerical exports, a [change log](data/review_changes.csv) and the reviewed graphs. The log uses “primary graph” for the reviewed version, which we now use only for sensitivity analysis. The original ZIP was unavailable. Its recorded [hash](data/review_baseline.json) identifies the archive but cannot recover the input rows. We reversed the documented changes to reconstruct an executable representation. The first-run tables are used for verification only. The scorer calculates every result from the supplied graphs, mappings and edge tests.

| Case | Main representation | Later sensitivity check |
| --- | --- | --- |
| Fear and reversed fear | The barrier is made of steel. The material has no target role. | Omit material in both mappings. |
| Heaviness and literal backpack | A load has mass. Mass maps only in the literal control. | Omit mass on both sides of the literal pair and from the metaphor source. |
| Nostalgia and resentment | The attracted object is metal and the wedge is wooden. Neither material transfers. | Omit both material properties. |
| Rage | An impulse has energy. The energy has no mapped counterpart. | Replace energy with effort exerted by the person and map it to the effort of resisting the urge. |
| Joy | Both heights are above ground. The reference plane has no emotional counterpart. | Compare the two heights directly and map a lifting cause to joy. |
| Anger | Keep the seminar’s `triggers` relation as an inference about the outburst. | Use `intensifies` to avoid implying the onset of anger. |

The log specifies both absolute heights in the joy source but does not identify every original target predicate. We used `woman experiences joy` as an inferred, uncovered relation in place of the later `improves_on` comparison. The first export records six target relations with three covered. Several predicates could satisfy those counts. The reconstructed wording and role labels are therefore uncertain. Restored rows carry provenance in the CSVs.

## Graph sensitivity

The [overrides](sensitivity/overrides.json) select the post-review graphs and matching edge tests. All other inputs are shared. Both runs use the same code and weights. [The comparison](results/review_score_comparison.csv) shows the balanced scores side by side. The reviewed run reproduces the component scores and all 48 weighted results from Git revision `b752507`. The literal load control uses the backpack example for its context and schema anchor. These changes were proposed after seeing the first results, so they are exploratory.

The first-run counts, baselines and all 48 weighted results agree with the archived numerical exports. This verifies numerical reproduction only. The team’s comparison of the flood and anger metaphors is separate from the AI-assisted graph annotations.
