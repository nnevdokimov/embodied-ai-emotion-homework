# Response to peer review

The [received review](HA2_Emotion_Peer_Review.pdf) examined [a6e39ac](https://github.com/nnevdokimov/embodied-ai-emotion-homework/tree/a6e39acc28a10dabbe310e5567b94f9058d1a40c/HA2_Emotion). Both review PDFs retain the original reviewers’ text about earlier submissions. The table below describes the current revision, not a new review by the other team.

| Comment | Current response |
| --- | --- |
| Distinguish source evidence from authored examples. | WordNet paths are verified. Context examples and the emotional-scar category edge are marked generated; the graph legend distinguishes their types and origins. |
| Identify the panic edit as a redundant ancestor shortcut. | The second parent changes compact path length, not panic’s ancestor set. Both paths span seven WordNet steps. |
| Explain disconnection and score units. | Removing feeling → emotion disconnects nine nodes. Deleting both incoming panic edges also isolates panic. Mood’s normalized depth rises by 0.133 points because the denominator changes. |
| Carry sense uncertainty into HA2. | Definitions, examples and mapping statuses match HA0 and HA1. Warmth denotes affection; heaviness denotes persistent sadness. Freeze is a fear response mapped to a general pause sense. Emotional scar has no exact WordNet noun mapping, and its graph parent is explicitly authored. |
| Report breadth coverage. | Thirteen of nineteen reachable inventory concepts are leaves. The coverage experiment adds rage’s two direct WordNet hyponyms. |
| Provide reproducibility checks. | The notebook saves all three graph versions. The independent verifier checks metrics, inventory consistency, unavailable WordNet scores and the manifest. The README includes headless execution instructions. |

The taxonomy retains twenty inventory concepts and five supporting categories. Literal sources for the context panel are listed separately. Our [outgoing review](HA2_Peer_Review_Team_10_Detailed.pdf) concerns the Space and Movement submission at e501db9.
