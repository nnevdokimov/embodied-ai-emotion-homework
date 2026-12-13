# How well do source relations explain an emotion metaphor?

We tested 12 metaphorical contexts, two deliberately reversed mappings and two literal contexts. With balanced weights, the graph score detects both role reversals even though node coverage stays constant. It also gives a literal backpack description a perfect score.

## Where our judgment differs from the score

We find **“A flood of joy washed over her when the news arrived”** and **“His anger boiled over when the committee ignored his warning”** about equally coherent. In the first sentence, water sweeping over a person conveys how suddenly joy overwhelms her. In the second, overflowing liquid conveys the moment anger exceeds restraint. Both images fit the situation. This is the [Emotion team’s assessment](data/qualitative_comparisons.csv) after examining the cases.

The model scores them **0.583 and 1.000**. All five boiling relations have counterparts. In the flood example, the physical boundary has no counterpart, so two relations are omitted. Flood and current also map to the same emotional surge. The target lacks a self-link for flow, and having joy as content does not express the movement of water. That leaves two preserved relations out of six and two covered target relations out of four. None of the four tested links contradicts the target. The gap comes from the representation of the flood.

## Main experiment

We keep the edge selection from the first calculation, including unmapped physical details. The original score tables survive. We reconstructed missing graph rows using the change log and checked all counts and scores against those tables. [Reconstruction notes](INDEPENDENT_REVIEW.md) identify the uncertainty in the joy graph. The later graph revisions are a separate sensitivity analysis.

H = 0.40 P + 0.30 Cov + 0.30 NC. P counts preserved source relations, Cov counts distinct covered target relations and NC counts tested correspondences without a conflict. The baseline counts distinct mapped target nodes divided by all target nodes in scope.

| Case | P | Cov | NC | H | Node baseline |
| --- | --- | --- | --- | --- | --- |
| Bottled emotions | 3/5 | 3/5 | 3/3 | 0.720 | 0.800 |
| Anger boiled over | 5/5 | 5/5 | 5/5 | 1.000 | 1.000 |
| A flood of joy | 2/6 | 2/4 | 4/4 | 0.583 | 0.750 |
| Fear held him back | 5/6 | 5/6 | 5/5 | 0.883 | 1.000 |
| Heaviness weighed her down | 5/6 | 5/6 | 5/5 | 0.883 | 1.000 |
| Anxiety held her back | 3/5 | 3/5 | 3/3 | 0.720 | 0.800 |
| Rage held in check | 4/5 | 4/6 | 4/4 | 0.820 | 0.800 |
| Panic pushed him to leave | 4/6 | 4/6 | 5/5 | 0.767 | 0.800 |
| Nostalgia pulled her home | 4/6 | 4/6 | 5/5 | 0.767 | 1.000 |
| Resentment drove them apart | 5/6 | 5/6 | 5/5 | 0.883 | 1.000 |
| Joy lifted her spirits | 3/5 | 3/6 | 3/3 | 0.690 | 0.667 |
| She sank into sadness | 4/6 | 4/6 | 4/4 | 0.767 | 0.833 |
| Bottled emotions: reversed roles | 1/5 | 1/5 | 2/3 | 0.340 | 0.800 |
| Fear: reversed force roles | 1/6 | 1/6 | 4/5 | 0.357 | 1.000 |
| Bottled liquid: literal context | 5/5 | 5/7 | 5/5 | 0.914 | 0.714 |
| Backpack: literal physical load | 6/6 | 6/6 | 6/6 | 1.000 | 1.000 |

![Graph scores and node coverage for all 16 cases](figures/score_comparison.png)

## What changes under the controls?

Swapping restraint and expression makes the model predict that expression suppresses restraint. H falls from 0.720 to 0.340, but node coverage stays at 0.800. In the fear case, swapping effort and barrier reverses who overcomes what. H falls from 0.883 to 0.357 while node coverage stays at 1.000.

Changing the target from suppressed emotions to sealed liquid supplies physical counterparts for the opening and its closure. P rises from 3/5 to 5/5. Two extra inspection relations limit Cov to 5/7, giving H = 0.914. With a real backpack, even mass has a direct counterpart and H reaches 1.000. High structural alignment alone cannot identify metaphor.

## Weight sensitivity

The three profiles give the same ordering among the 12 metaphors. Four pairs involving controls change order in [eight profile comparisons](results/rank_reversals.csv). For example, sealed liquid outranks fear with balanced weights (0.914 versus 0.883). With coverage weighted at 0.70, fear leads (0.858 versus 0.800) because it covers 5/6 target relations versus 5/7. Restricting the P denominator to mapped endpoints changes balanced H by up to 0.160.

![Scores under three weight settings](figures/weight_sensitivity.png)

## Graph sensitivity

We also scored the later representations with the same weights and judgments about the sentences. [Seven balanced scores change](results/review_score_comparison.csv). For fear, excluding the barrier’s material changes P from 5/6 to 5/5 and H from 0.883 to 0.950. No new correspondence was found. In the lift case, a direct comparison between heights and a lifting cause replace two absolute positions above ground. H rises from 0.690 to 0.950. These differences measure the effect of graph design. The flood–anger discrepancy persists in both versions.

![Original fear graph with the unmapped material edge](figures/fear_graph_pair.png)

## Additional checks and limitations

Across 12 distinct metaphor targets, H and word frequency have Pearson r = −0.206 and Spearman ρ = −0.277. A two-sided permutation test gives p = 0.529 (10,000 shuffles, seed 20261213). The largest centered frequency adjustment is 0.056. Across all 20 course concepts, the separate grounding measure C has Pearson r = 0.404 and Spearman ρ = 0.385 with frequency.

![Frequency checks for C and H](figures/wordfreq_check.png)

The saved ImageSchemaNet query links Halt to BLOCKAGE and Motion and SelfMotion to SOURCE_PATH_GOAL. We chose how to apply these physical patterns to the emotional contexts. The small, selected sample, reconstructed graph details and AI-assisted annotations limit generalization. Our qualitative comparison is an interpretation of these cases. An independent test would require new contexts and judgments made without access to the scores.
