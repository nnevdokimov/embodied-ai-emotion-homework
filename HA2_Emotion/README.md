# HA2 Emotion semantic network

The 25-node taxonomy contains the twenty Emotion concepts and five supporting WordNet categories. HA0, HA1 and HA2 share the same concept IDs, emotional definitions, examples and WordNet mapping statuses. Emotional scar has no matching WordNet noun sense. The context examples also use two literal source nodes, listed separately in `data/metaphor_sources.csv`. Team members and roles are listed in the notebook.

## Reproduce

Verified with Python 3.12.11 and the pinned packages in `requirements.txt`. In an activated virtual environment, run from this folder:

```bash
python -m pip install -r requirements.txt
python -m ipykernel install --sys-prefix --name emotion-hw2
python -m jupyter nbconvert --to notebook --execute --inplace HA2_network.ipynb --ExecutePreprocessor.kernel_name=emotion-hw2 --ExecutePreprocessor.timeout=180
```

`nbconvert==7.16.6` is the headless runner dependency. Run `python verify_submission.py` to independently check graph metrics and the SHA-256 manifest. The manifest covers input/output files and notebook source cells; execution metadata is excluded. After an intentional revision and successful execution, regenerate it with `python verify_submission.py --write-manifest`. All data inputs are bundled; execution needs no data download. The notebook writes `nodes.csv`, `network.png`, `perturbation.csv` and the graph variants and metrics in `results/`. Graphviz is not required: the figures use the instructor notebook's documented layered-layout fallback.

`edges.csv` is the baseline edge list. Its endpoints are listed in `data/concepts.csv` for the 25 taxonomy nodes and in `data/metaphor_sources.csv` for the two literal sources. `nodes.csv` reports specificity for the taxonomy. `data/perturbations.csv` fixes the three additions and three subsequent removals. The 300-word interpretation is in `interpretation.md`.

## Relations and sources

IS-A is stored parent → child. Edges labelled `provenance=wordnet` have a verified WordNet 3.0 ancestor path in `evidence`, with its number of original hypernym steps in `wordnet_hops`. The proposed psychological_feature → scar edge is authored (`seed` / `generated`) and has no WordNet hop count. It categorizes a lasting psychological effect, supported by the [psychological dictionary meaning](https://dictionary.cambridge.org/dictionary/english/scar), rather than a visible skin mark. Nodes omitted from this compact inventory are collapsed, so displayed depth counts compact edges rather than original WordNet steps. The bundled `data/wordnet.zip` includes the noun data, license and citation. Source: https://wordnet.princeton.edu/.

The other two relation types are ASSOCIATED-WITH (illustrative co-occurrence, without causality) and METAPHORICAL-SOURCE-FOR (literal source → emotional target). They are authored examples labelled `provenance=seed`, `annotation_origin=generated`; they are not corpus observations or WordNet relations. Only IS-A enters specificity. `motivating_literature_url` records contextual research separately from the source of an edge. Both freeze examples apply the general movement-pause noun in a context of fear. Warmth in the taxonomy means affection. The literal source labels physical weight and overflowing water have their own WordNet identifiers and appear only in the context panel.

## Scores and perturbation

All nodes are nouns. For root-reachable nodes, S_depth = shortest depth / maximum shortest depth. The multiple-parent range uses shortest and longest root paths with that same denominator. S_breadth = 1 − log(1 + descendant count) / log(1 + maximum descendant count). These follow lecture slides 9–10 and the instructor notebook. The alternative expression also present on slide 28 is not used. Disconnected nodes remain in all exports with NA specificity.

The baseline deliberately omits the authored psychological_feature → scar link. Additions insert it, add the redundant ancestor shortcut emotion → panic, and add anxiety → freeze as an association. The second parent is a valid ancestor shortcut, not a claim that WordNet gives panic two immediate hypernyms. Removals delete fear → panic, feeling → emotion, and the added emotion → panic edge. No nodes change across versions.

Scores are normalized within each graph. `perturbation.csv` also reports changes with the original denominators fixed, separating local structural changes from rescaling. Changes greater than 0.1 and lost/gained root connectivity are reported separately. A deterministic hierarchical layout follows the instructor notebook's fallback; it uses no force-directed placement or random seed.

## Cross-assignment checks

The bundled `data/ha1_depths.csv` records current HA1 depths, with NA for emotional scar, and matches the graph on concept ID and the available WordNet synset. Scar receives a graph-specific S after the authored HA2 edge is added; this is not a WordNet depth and is excluded from the WordNet comparison. The notebook compares compact edges and full depth on the 19 reachable inventory nouns. `verify_submission.py` also checks the reference against HA1 when the sibling assignment folder is available.

Separate tables report the effect of each removal and a coverage experiment adding the direct WordNet hyponyms of rage, which is a leaf in the compact graph. The quantity sense of flood has no direct WordNet noun hyponyms. The coverage table reports leaf fractions among all reachable taxonomy nodes and among reachable inventory concepts.

## Peer review

Both sides of the exchange are included:

- [Our review of Space and Movement](HA2_Peer_Review_Team_10_Detailed.pdf).
- [Received review of our Emotion network](HA2_Emotion_Peer_Review.pdf).
- [Response and changes](peer_review_response.md).

## Meaning consistency

`definition` and `example_sentence` describe the selected emotional meaning or fear response. Bodily meanings appear only as explicitly labelled metaphor sources, word-level norm limitations, or the historical weight-sense rating. The two peer-review PDFs describe earlier submissions; their historical descriptions are not the current inventory. `verify_submission.py` checks the current inventory snapshots, node definitions, examples, mapping statuses and HA1 proprioception rationales.
