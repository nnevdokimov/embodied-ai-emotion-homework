# HA4 Emotion — Metaphor-coherence simulator

We compare **12 emotion metaphors**, **two reversed mappings** and **two literal contexts**. All five seminar cases are included. Our team finds *a flood of joy* and *anger boiled over* equally coherent, yet their graph scores differ by 0.417.

Nikolay Evdokimov · Aleksandr Mandrov · Ivan Tsarikov · Egor Antonov.

Start with [HA4_simulator.ipynb](HA4_simulator.ipynb), [REPORT.md](REPORT.md), and the [300-word interpretation](interpretation.md). The [rubric checklist](RUBRIC_CHECKLIST.md) maps the lecture requirements to actual files.

## Which results to use

[Main results](results/scores.csv) use the first calculation, with every initially selected relation retained. We reconstructed missing input rows from the review log and checked all counts and 48 weighted scores against the original exports. The [reconstruction notes](INDEPENDENT_REVIEW.md) identify one uncertain target relation for joy.

[Graph sensitivity](results/review_score_comparison.csv) shows what changes under the later graph revisions. The [reviewed outputs](results/reviewed/) are separate from the main results.

## Reproduce

Python 3.12. All ordinary calculations use bundled inputs and work offline.

```sh
python3 -B score_metaphors.py
python3 -B analyze.py
python3 -B -m unittest -v test_ha4.py
python3 -B verify_submission.py
```

To try other weights or run only the reviewed graphs, use a separate output folder.

```sh
python3 -B score_metaphors.py --weights 0.5 0.25 0.25 --output-dir /tmp/ha4-custom
python3 -B score_metaphors.py --reviewed --output-dir /tmp/ha4-custom
```

For notebook execution, plots, or an explicit source refresh, install the optional dependencies in an isolated environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m ipykernel install --sys-prefix --name ha4-emotion --display-name "Python (HA4 Emotion)"
.venv/bin/python -B analyze.py --figures
```

Open the notebook with that kernel and Run All. It regenerates results and figures. The notebook and script share the same scoring functions. `refresh_resources.py` is an explicit online step, not part of the ordinary offline run:

```sh
.venv/bin/python -B refresh_resources.py
```

The verifier checks the delivered files, including the figure bytes. To reproduce the figures, use the versions in `requirements.txt`. A source refresh changes the snapshot and should be run on a copy.

## Inputs and outputs

- `cases.json` and `cases/` contain the contexts, source and target graphs, node mappings and edge judgments.
- `weights.csv` defines the three profiles. [Methods](METHODS.md) explains the denominators and missing values.
- `results/edge_evaluation.csv` and `results/target_coverage.csv` explain which relations contributed to each score.
- `results/weight_sensitivity.csv` contains three scores per case and the mapped-only alternative.
- `data/` includes the HA1–HA3 snapshots, the two original score exports and [our qualitative comparison](data/qualitative_comparisons.csv).
- `sensitivity/overrides.json` lists the input files that differ in the graph sensitivity analysis.
- [Sources](SOURCES.md) documents the saved ImageSchemaNet and wordfreq evidence.

The Emotion team made the qualitative comparison after inspecting the examples. We used AI assistance to draft contexts, graphs, mappings and individual case labels. The five seminar scores were already known when we extended the dataset.

## Code formatting

The optional development dependencies support checking Python and notebook code with Black.

```sh
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m black --check .
```
