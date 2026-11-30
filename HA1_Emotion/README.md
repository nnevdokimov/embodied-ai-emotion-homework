# HA1 Emotion group

The notebook contains results and plots; [interpretation.md](interpretation.md) contains the 300-word interpretation.

Install `requirements.txt` in a Python 3.12 environment, then run all notebook cells from the extracted folder. All input data are included. The bundled frequency cache also supports running without wordfreq installed.

## Inventory and method

HA1 retains all twenty instructor-supplied terms and their HA0 concept IDs. The spellings `angr` and `freeaze` are corrected to `anger` and `freeze`. The [HA1 inventory](data/emotion_inventory.csv) gives nausea, warmth, heaviness, freeze, flood, sting and scar definitions and examples in emotional contexts. Nausea denotes intense disgust. Freeze uses the general noun sense of a pause in a fear context. The notebook lists a contextual category for each term alongside its category parent. Nineteen mappings have direct WordNet parents; scar has an authored psychological_feature parent but no matching emotional WordNet noun sense. Some parents are broad, such as `batch` (a large quantity) for flood. The [source patterns](schema_examples.csv) include the bodily response freeze. The [metaphor examples](metaphor_examples.csv) cover figurative uses. HA2 uses the same selected meanings and mapping statuses. Its depth reference matches by concept ID and, where available, WordNet synset.

The notebook reads the HA1 inventory, adds the proprioception annotation by concept ID and joins the source means by ID and spelling. Both primary axes use sample min–max scaling: C uses twenty concepts, and S uses the nineteen mapped concepts. Emotional scar retains C, while S and A are NA; it is excluded from the scatter and comparisons of A. Values at 0.5 are listed separately. The notebook compares rank and z-score scaling, tests haptic alternatives for three ambiguous words, enumerates all possible assignments to the four provisional social scores, removes the entire social channel and tests the original held-out prediction.

The sensitivity analysis also averages normalized shortest WordNet depth and normalized inverse log descendant count. The comparison reports changes in abstractness at equal C and S weights and Spearman rank correlations for both specificity and abstractness.

## Sources and provenance

- Five channels: [Lancaster Sensorimotor Norms](https://osf.io/download/48wsc/) (Lynott et al., 2020), adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Columns: Visual.mean, Auditory.mean, Haptic.mean, Max_strength.action, Interoceptive.mean. Scores 0/1/2 use cutoffs 5/3 and 10/3 on the original 0–5 scale.
- Socialness: [Diveica et al. norms](https://raw.githubusercontent.com/DiveicaV/Socialness-LexicalSemanticProcessing/0c4dccc0e62664ea1c6afa101dcab67e00401753/Study1/Data/Properties_data/SocialnessNorms_DiveicaPexmanBinney2021.csv) (2023). Scores use cutoffs 3 and 5 on the original 1–7 scale. `heaviness`, `flood`, `sting` and `scar` use provisional scores of 1 (context-dependent) and have blank source means. The notebook tests all 81 possible assignments for these four scores.
- All twenty proprioception scores are generated; rationales are stored with the data. Overall, 116 of 140 feature values are sourced and 24 generated.
- Senses and hypernyms: [WordNet 3.0](https://wordnet.princeton.edu/). `data/wordnet.zip` includes the original noun data, license and citation. Nineteen entries have direct hypernyms; freeze and flood use broader senses in emotional contexts. Scar has no matching emotional noun sense. Its former visible-damage mapping through blemish and appearance is not used. The psychological meaning is supported by [Cambridge Dictionary](https://dictionary.cambridge.org/dictionary/english/scar); the stored definition is an authored paraphrase.
- Frequency: Robyn Speer, [wordfreq 3.1.1](https://pypi.org/project/wordfreq/3.1.1/), English large list. The bundled subset is under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); corpus attribution is in [wordfreq NOTICE](https://github.com/rspeer/wordfreq/blob/master/NOTICE.md). Zipf − 3 gives log10 occurrences per million words. Metadata record the cache hash and extraction settings.

Raw norm means are in `data/source_means.csv`, joined by lowercased exact word. Ratings and frequency describe words across their uses. For example, the haptic rating for warmth can reflect physical heat, so the notebook varies that bin to test how it affects the score for the affection sense. Definitions, examples and field-level provenance are in the HA1 inventory. The pipeline is deterministic. HA0_Emotion.csv is the canonical inventory; the notebook checks available sibling snapshots for exact agreement.

## Definitions and proprioception ratings

`proprioception_review.csv` separates `definition` and `example_sentence` from `rationale`, which explains the 0–2 proprioception score. A statement about posture or muscular effort is a score rationale, not a second concept definition. Definitions and examples are copied directly from the inventory when the notebook runs.

## Evidence for proprioception

The weight-matching experiment of Gandevia and McCloskey and the prompted team rating of 2 in `data/heaviness_review.csv` both concern physical weight. The selected HA1 sense of heaviness denotes persistent sadness and receives an authored proprioception score of 0. The historical human rating is labelled as a literal-source comparison and does not rate the selected emotional meaning. The notebook tests removal of the proprioception channel. [Primary experiment](https://pubmed.ncbi.nlm.nih.gov/592207/)
