# HA4 Emotion — Metaphor-coherence simulator

A reproducible Class 05 experiment: **12 distinct metaphor/context cases**, **2 deliberately poor mappings**, and **2 literal context shifts**. The concept IDs and selected emotional meanings continue HA0–HA3. Original homework and seminar files are unchanged.

Team: Nikolay Evdokimov · Aleksandr Mandrov · Ivan Tsarikov · Egor Antonov.

Start with [HA4_simulator.ipynb](HA4_simulator.ipynb), [REPORT.md](REPORT.md), and the [300-word interpretation](interpretation.md). The [rubric checklist](RUBRIC_CHECKLIST.md) maps the lecture requirements to actual files.

## Reproduce

Python 3.12. All ordinary calculations use bundled inputs and work offline.

```sh
python3 -B score_metaphors.py
python3 -B analyze.py
python3 -B -m unittest -v test_ha4.py
python3 -B verify_submission.py
```

Adjust weights without editing data:

```sh
python3 -B score_metaphors.py --weights 0.5 0.25 0.25 --output-dir /tmp/ha4-custom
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

A refresh can change source snapshots, timestamps or results. After intentional edits and successful checks, record a new manifest with `python3 -B verify_submission.py --write-manifest`. A routine rerun does not require updating it: numerical CSV comparisons tolerate floating-point roundoff, and figure files are tracked as fixed delivered artifacts.

## Data and outputs

- `cases.json`: full sentences, contexts, domains, intended inferences, qualitative judgments, reference IDs, and input paths.
- `cases/`: directed source/target edge lists, partial node mappings, and one justified judgment per selected source edge. Two poor controls share their corresponding coherent graph files, except the inherited bottled files are byte-equivalent after provenance normalization.
- `data/`: snapshots linking the previous concept, schema, C/S and word-frequency fields. C, S and H remain separate.
- `results/scores.csv`: P/Cov/NC with their integer numerators and denominators; node coverage and label Jaccard baselines.
- `results/weight_sensitivity.csv`: H at all three documented weight profiles, plus mapped-only P sensitivity.
- `results/edge_evaluation.csv` and `target_coverage.csv`: the complete explanation trace.
- `results/frequency_check.csv`, `wordfreq_checks.json`, and `inherited_C_wordfreq_check.csv`: executed wordfreq diagnostics and a separate continuity check of the inherited grounding axis.
- `resources/`: executed ImageSchemaNet SPARQL query, raw response, HTTP status/timestamp/hash, and exact sourced frame-to-schema triples.
- `figures/`: score/baseline comparison, weight sensitivity, wordfreq screen, and a directed example graph pair.

## Authorship and provenance

Contexts, reconstructed physical graphs, emotional graph extensions, role correspondences, relation-equivalence decisions and qualitative judgments were **AI-authored/generated**. They are transparent analytical proposals, not independent human gold labels or corpus observations. New context variants do not overwrite HA3 annotations. The inherited five-case scores were already known before HA4; this is not a blinded evaluation or a preregistered study. After independent review, representational and evidence defects were corrected without fitting weights or changing qualitative labels. Before/after scores and the original package hash are retained in `data/pre_review_*`, `data/review_changes.csv` and `data/review_baseline.json`; see [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md).

The live lookup returns physical frame/schema facts. Applying those facts to our scenarios, translating BLOCKAGE to the broad local FORCE category, and interpreting an emotional sentence remain generated decisions. No claim is made that FrameNet or ImageSchemaNet supplied our target graphs. Successful lookup evidence is saved; FrameNet is not claimed as an additionally executed source.

`wordfreq==3.1.1` was actually run for all 20 course terms. The 12-case H-frequency screen excludes paired controls; it checks word-frequency association, not training-data leakage. See [METHODS.md](METHODS.md) for definitions and limitations.

## Code formatting

Python scripts and notebook code cells use four-space indentation and Black
formatting with an 88-character target line length. Logical stages are separated
by blank lines and short comments. Formatting can be checked or reapplied with
the optional development dependency:

```sh
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m black --check .
.venv/bin/python -m black .
```
