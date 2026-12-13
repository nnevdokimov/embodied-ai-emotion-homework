We tested whether a graph score can distinguish a coherent metaphor from an incorrect mapping of the same words. We used twelve emotion metaphors, two reversed mappings and two literal contexts. We kept the first calculation as our main result, including physical details with no emotional counterpart. Our main score weights preservation at 0.40, coverage at 0.30 and non-conflict at 0.30.

Our team finds “a flood of joy washed over her” and “his anger boiled over” equally coherent in context. The first captures how suddenly joy overwhelms someone. The second captures the moment anger exceeds restraint. Yet the model gives them 0.583 and 1.000. The flood graph lacks an emotional boundary, and two physical roles map to one emotional surge. Only two of six source relations survive. All five boiling relations have counterparts.

Reversing the roles of restraint and expression lowers the bottled emotions score from 0.720 to 0.340. Reversing effort and resistance lowers the fear score from 0.883 to 0.357. Node coverage stays unchanged in both pairs, so it misses both errors.

The literal bottle scores 0.914 and the backpack scores 1.000. A perfect match can describe a purely physical situation. The score therefore cannot establish whether a sentence contains a metaphor.

Changing the weights preserves the ordering of the twelve metaphors across three settings. Changing the graphs has a larger effect in some cases. Removing the material of the barrier raises the fear score to 0.950 without explaining any additional relation. We report these later revisions separately.

The original score tables allowed us to verify all reconstructed counts. Some edge descriptions remain uncertain, especially for joy. The small sample and our knowledge of the seminar results also limit generalization. Independent judgments on unfamiliar contexts would help distinguish limitations of the graph representation from disagreements about the metaphors themselves.
