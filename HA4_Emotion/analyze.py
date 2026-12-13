"""Offline diagnostics and optional publication figures for HA4."""

import argparse
import csv
import itertools
import json
import math
import random
from pathlib import Path
from statistics import mean

from score_metaphors import BASE, read_csv, run, weighted_score, write_csv


def finite_number(value):
    """Normalize missing/non-finite observations without treating them as zero."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def pearson(x, y):
    if len(x) != len(y) or len(x) < 3:
        return None
    if any(finite_number(v) is None for v in itertools.chain(x, y)):
        return None
    a = [v - mean(x) for v in x]
    b = [v - mean(y) for v in y]
    denominator = math.sqrt(sum(v * v for v in a) * sum(v * v for v in b))
    return sum(u * v for u, v in zip(a, b)) / denominator if denominator else None


def diagnostic_status(x, y):
    if len(x) < 3:
        return "insufficient finite paired observations"
    if max(x) == min(x):
        return "constant frequency"
    if max(y) == min(y):
        return "constant response"
    return "defined"


def ols_slope(x, y):
    if diagnostic_status(x, y) != "defined":
        return None
    return sum((a - mean(x)) * (b - mean(y)) for a, b in zip(x, y)) / sum(
        (a - mean(x)) ** 2 for a in x
    )


def ranks(values):
    result = []
    for v in values:
        lower = sum(other < v - 1e-12 for other in values)
        tied = sum(abs(other - v) <= 1e-12 for other in values)
        result.append(lower + (tied + 1) / 2)
    return result


def permutation_p(x, y, repeats=10000, seed=20261213):
    observed = pearson(x, y)
    if observed is None:
        return None
    rng = random.Random(seed)
    extreme = 0
    shuffled = list(y)
    for _ in range(repeats):
        rng.shuffle(shuffled)
        extreme += abs(pearson(x, shuffled)) >= abs(observed) - 1e-12
    return (extreme + 1) / (repeats + 1)


def diagnostics(base=BASE, output=None):
    output = Path(output) if output else base / "results"
    scores, sensitivity = run(base, output)

    # Apply the same scoring rules to the post-review graphs in a separate folder.
    _, reviewed = run(base, output, reviewed=True, quiet=True)
    reviewed_h = {r["case_id"]: r["H"] for r in reviewed if r["profile"] == "balanced"}
    comparison = []
    for r in sensitivity:
        if r["profile"] != "balanced":
            continue
        initial, alternative = r["H"], reviewed_h[r["case_id"]]
        comparison.append(
            dict(
                case_id=r["case_id"],
                before_H=initial,
                reviewed_H=alternative,
                delta=None if None in (initial, alternative) else alternative - initial,
            )
        )
    write_csv(output / "review_score_comparison.csv", comparison)

    # 1. Select finite H/frequency pairs; record all excluded observations.
    h = {(r["case_id"], r["profile"]): r["H"] for r in sensitivity}
    freq = {
        r["term"]: finite_number(r.get("log10_frequency_per_million"))
        for r in read_csv(base / "data/word_frequency.csv")
    }
    axes = read_csv(base / "data/ha1_axes.csv")
    primary = [
        r
        for r in scores
        if r["case_type"] == "coherent" and r["use_type"] == "figurative"
    ]
    if len(primary) < 12 or len({r["target_term"] for r in primary}) != len(primary):
        raise ValueError(
            "The primary frequency screen requires >=12 distinct metaphor target terms."
        )
    exclusions = {}
    paired = []
    for r in primary:
        x_value = freq.get(r["target_term"])
        y_value = finite_number(h.get((r["case_id"], "balanced")))
        reasons = []
        if x_value is None:
            reasons.append("missing/non-finite frequency")
        if y_value is None:
            reasons.append("undefined/non-finite H")
        if reasons:
            exclusions[r["case_id"]] = "; ".join(reasons)
        else:
            paired.append((r, x_value, y_value))
    x = [a for _, a, _ in paired]
    y = [b for _, _, b in paired]
    status = diagnostic_status(x, y)
    slope = ols_slope(x, y)
    adjusted = (
        [b - slope * (a - mean(x)) for a, b in zip(x, y)] if slope is not None else []
    )
    adjusted_by_id = {r["case_id"]: c for (r, _, _), c in zip(paired, adjusted)}
    frequency_rows = [
        dict(
            case_id=r["case_id"],
            target_term=r["target_term"],
            log10_frequency_per_million=freq.get(r["target_term"]),
            H=finite_number(h.get((r["case_id"], "balanced"))),
            H_frequency_residualized=adjusted_by_id.get(r["case_id"]),
            included=r["case_id"] not in exclusions,
            exclusion_reason=exclusions.get(r["case_id"], ""),
            note=(
                "Descriptive centered OLS residualization; undefined if "
                "insufficient/constant data; can leave [0,1]; not a new "
                "coherence score."
            ),
        )
        for r in primary
    ]
    write_csv(output / "frequency_check.csv", frequency_rows)

    # 2. Keep the inherited grounding-C diagnostic separate from H.
    c_exclusions = {}
    c_paired = []
    for r in axes:
        a, b = freq.get(r["term"]), finite_number(r.get("C_raw"))
        reasons = []
        if a is None:
            reasons.append("missing/non-finite frequency")
        if b is None:
            reasons.append("undefined/non-finite C_raw")
        if reasons:
            c_exclusions[r["term"]] = "; ".join(reasons)
        else:
            c_paired.append((r, a, b))
    cx = [a for _, a, _ in c_paired]
    cy = [b for _, _, b in c_paired]

    # 3. Summarize correlations, permutation results and residualization.
    r_frequency = pearson(x, y)
    stats = dict(
        primary_n=len(paired),
        primary_total=len(primary),
        excluded_case_ids=list(exclusions),
        exclusion_reasons=exclusions,
        diagnostic_status=status,
        selection=(
            "Coherent figurative contexts with distinct target terms and "
            "finite H/frequency; paired controls excluded"
        ),
        H_wordfreq_pearson=r_frequency,
        H_wordfreq_spearman=pearson(ranks(x), ranks(y)),
        H_wordfreq_permutation_p=permutation_p(x, y),
        permutations=10000,
        random_seed=20261213,
        threshold_0_4_exceeded=None if r_frequency is None else abs(r_frequency) > 0.4,
        residualization_slope=slope,
        max_frequency_adjustment=max(
            (abs(a - b) for a, b in zip(y, adjusted)), default=None
        ),
        H_residualized_rank_correlation=(
            pearson(ranks(y), ranks(adjusted)) if adjusted else None
        ),
        inherited_C_n=len(c_paired),
        inherited_C_total=len(axes),
        inherited_C_excluded_terms=list(c_exclusions),
        inherited_C_exclusion_reasons=c_exclusions,
        inherited_C_diagnostic_status=diagnostic_status(cx, cy),
        inherited_C_wordfreq_pearson=pearson(cy, cx),
        inherited_C_wordfreq_spearman=pearson(ranks(cy), ranks(cx)),
        limitation=(
            "Convenience sample and authored graphs; frequency is "
            "word-level, not sense-level. This screen does not test "
            "language-model training-data leakage or establish absence of"
            " confounding."
        ),
    )
    (output / "wordfreq_checks.json").write_text(
        json.dumps(stats, indent=2, allow_nan=False) + "\n"
    )

    # 4. Export the inherited C adjustment without changing old homework.
    c_slope = ols_slope(cx, cy)
    residuals = (
        [b - (mean(cy) + c_slope * (a - mean(cx))) for a, b in zip(cx, cy)]
        if c_slope is not None
        else []
    )
    span = max(residuals) - min(residuals) if residuals else 0
    c_adjusted = [(v - min(residuals)) / span for v in residuals] if span else []
    residual_by_term = {r["term"]: v for (r, _, _), v in zip(c_paired, residuals)}
    adjusted_c_by_term = {r["term"]: v for (r, _, _), v in zip(c_paired, c_adjusted)}
    c_rows = []
    for r in axes:
        s = finite_number(r.get("S_norm"))
        original_c = finite_number(r.get("C_norm"))
        adjusted_c = adjusted_c_by_term.get(r["term"])
        original_a = (
            None
            if s is None or original_c is None
            else 0.5 * (1 - original_c) + 0.5 * (1 - s)
        )
        adjusted_a = (
            None
            if s is None or adjusted_c is None
            else 0.5 * (1 - adjusted_c) + 0.5 * (1 - s)
        )
        c_rows.append(
            dict(
                term=r["term"],
                C_raw=finite_number(r.get("C_raw")),
                log10_frequency_per_million=freq.get(r["term"]),
                C_residual=residual_by_term.get(r["term"]),
                C_adjusted_norm=adjusted_c,
                A_original=original_a,
                A_adjusted=adjusted_a,
                delta_A=(
                    None
                    if original_a is None or adjusted_a is None
                    else adjusted_a - original_a
                ),
                included=r["term"] not in c_exclusions,
                exclusion_reason=c_exclusions.get(r["term"], ""),
            )
        )
    write_csv(output / "inherited_C_wordfreq_check.csv", c_rows)

    # 5. Compare pairwise rankings across the three weight profiles.
    pairs = []
    profiles = ["balanced", "preservation_heavy", "coverage_heavy"]
    skipped_comparisons = evaluated_comparisons = 0
    profile_exclusions = [
        r["case_id"]
        for r in scores
        if any(finite_number(h.get((r["case_id"], p))) is None for p in profiles)
    ]
    for a, b in itertools.combinations(scores, 2):
        for p, q in itertools.combinations(profiles, 2):
            values = [
                finite_number(h.get((c["case_id"], profile)))
                for c, profile in [(a, p), (b, p), (a, q), (b, q)]
            ]
            if any(v is None for v in values):
                skipped_comparisons += 1
                continue
            evaluated_comparisons += 1
            dp = values[0] - values[1]
            dq = values[2] - values[3]
            if dp * dq < -1e-12:
                pairs.append(
                    dict(
                        case_a=a["case_id"],
                        case_b=b["case_id"],
                        profile_a=p,
                        profile_b=q,
                        difference_profile_a=dp,
                        difference_profile_b=dq,
                    )
                )
    fields = [
        "case_a",
        "case_b",
        "profile_a",
        "profile_b",
        "difference_profile_a",
        "difference_profile_b",
    ]
    with (output / "rank_reversals.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(pairs)

    # 6. Report denominator sensitivity and a compact diagnostic summary.
    scope_rows = [r for r in sensitivity if r["profile"] == "balanced"]
    scope_exclusions = [
        r["case_id"]
        for r in scope_rows
        if finite_number(r["H"]) is None or finite_number(r["H_mapped_only"]) is None
    ]
    summary = dict(
        cases=len(scores),
        distinct_metaphorical_contexts=len(primary),
        poor_mapping_controls=sum(
            r["case_type"] == "deliberately_poor" for r in scores
        ),
        literal_controls=sum(r["use_type"] == "literal" for r in scores),
        strict_profile_reversals=len(pairs),
        evaluated_profile_comparisons=evaluated_comparisons,
        skipped_profile_comparisons=skipped_comparisons,
        profile_comparison_excluded_case_ids=profile_exclusions,
        primary_profile_reversals=sum(
            a["case_a"] in {r["case_id"] for r in primary}
            and a["case_b"] in {r["case_id"] for r in primary}
            for a in pairs
        ),
        scope_sensitivity_excluded_case_ids=scope_exclusions,
        max_scope_sensitivity=max(
            (
                abs(r["H_mapped_only"] - r["H"])
                for r in scope_rows
                if r["case_id"] not in scope_exclusions
            ),
            default=None,
        ),
    )
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return scores, sensitivity, stats, summary


def draw_figures(base=BASE):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch

    scores = read_csv(base / "results/scores.csv")
    sensitivity = read_csv(base / "results/weight_sensitivity.csv")
    h = {(r["case_id"], r["profile"]): finite_number(r["H"]) for r in sensitivity}
    dest = base / "figures"
    dest.mkdir(exist_ok=True)
    plt.rcParams.update(
        {"font.family": "DejaVu Sans", "font.size": 10, "svg.hashsalt": "HA4Emotion"}
    )
    labels = [r["title"] for r in scores]
    positions = list(range(len(scores)))
    fig, ax = plt.subplots(figsize=(12, 9))
    colors = [
        (
            "#286c8e"
            if r["case_type"] == "coherent"
            else "#b54736" if r["case_type"] == "deliberately_poor" else "#618442"
        )
        for r in scores
    ]

    def plot_value(value):
        value = finite_number(value)
        return value if value is not None else float("nan")

    ax.barh(
        [i - 0.17 for i in positions],
        [plot_value(h.get((r["case_id"], "balanced"))) for r in scores],
        height=0.3,
        color=colors,
        label="Graph H (.40/.30/.30)",
    )
    ax.barh(
        [i + 0.17 for i in positions],
        [plot_value(r["node_coverage_baseline"]) for r in scores],
        height=0.3,
        color="#d0d5da",
        label="Node coverage baseline",
    )
    for i, r in enumerate(scores):
        value = h.get((r["case_id"], "balanced"))
        ax.text(
            0.012 if value is None else value + 0.012,
            i - 0.17,
            "undefined" if value is None else f"{value:.3f}",
            va="center",
            fontsize=9,
        )
    ax.set(
        yticks=positions,
        yticklabels=labels,
        xlim=(0, 1.14),
        xlabel="Score on the declared compact graph",
        title="First-run graph scores and node coverage",
    )
    ax.invert_yaxis()
    fig.legend(loc="lower center", bbox_to_anchor=(0.66, 0.005), ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(dest / "score_comparison.png", dpi=160)
    svg = dest / "score_comparison.svg"
    fig.savefig(svg, metadata={"Date": None})
    svg.write_text("".join(line.rstrip() + "\n" for line in svg.read_text().splitlines()))
    plt.close(fig)

    profiles = ["balanced", "preservation_heavy", "coverage_heavy"]
    matrix = [[plot_value(h.get((r["case_id"], p))) for p in profiles] for r in scores]
    fig, ax = plt.subplots(figsize=(9, 9))
    image = ax.imshow(matrix, vmin=0, vmax=1, cmap="Blues", aspect="auto")
    for i, row in enumerate(matrix):
        for j, v in enumerate(row):
            ax.text(
                j,
                i,
                f"{v:.3f}" if math.isfinite(v) else "undefined",
                ha="center",
                va="center",
                color="white" if v > 0.65 else "#12202c",
            )
    ax.set(
        yticks=positions,
        yticklabels=labels,
        xticks=range(3),
        xticklabels=[".40 / .30 / .30", ".70 / .15 / .15", ".15 / .70 / .15"],
        xlabel="Weights for P / Cov / NC",
        title="Weight sensitivity with the original edge selection",
    )
    fig.colorbar(image, ax=ax, label="H", shrink=0.65)
    fig.tight_layout()
    fig.savefig(dest / "weight_sensitivity.png", dpi=160)
    plt.close(fig)

    freq = {
        r["term"]: finite_number(r.get("log10_frequency_per_million"))
        for r in read_csv(base / "data/word_frequency.csv")
    }
    data_sets = [
        (read_csv(base / "data/ha1_axes.csv"), "C_raw", "Inherited grounding C"),
        (
            read_csv(base / "results/frequency_check.csv"),
            "H",
            "HA4 H (distinct target terms)",
        ),
    ]
    fig, axs = plt.subplots(1, 2, figsize=(13, 5))
    for ax, (rows, key, title) in zip(axs, data_sets):
        paired = [
            (r.get("term", r.get("target_term")), finite_number(r.get(key)))
            for r in rows
        ]
        paired = [
            (term, value)
            for term, value in paired
            if value is not None and freq.get(term) is not None
        ]
        terms = [t for t, _ in paired]
        x = [freq[t] for t in terms]
        y = [v for _, v in paired]
        ax.scatter(x, y, s=35, color="#286c8e")
        if key == "H":
            for i, (t, a, b) in enumerate(zip(terms, x, y)):
                ax.annotate(
                    t,
                    (a, b),
                    xytext=(4, {"panic": 15, "flood": 6}.get(t, 6 if i % 2 else -12)),
                    textcoords="offset points",
                    fontsize=8,
                )
        slope = ols_slope(x, y)
        if slope is not None:
            ends = [min(x), max(x)]
            ax.plot(
                ends,
                [mean(y) + slope * (v - mean(x)) for v in ends],
                color="#bd733c",
                linewidth=1,
            )
        correlation = pearson(x, y)
        label = "undefined" if correlation is None else f"{correlation:.3f}"
        if not paired:
            ax.text(
                0.5,
                0.5,
                "No finite paired observations",
                transform=ax.transAxes,
                ha="center",
            )
        ax.set(
            xlabel="wordfreq log10 occurrences per million",
            ylabel=key,
            title=f"{title}\nPearson r = {label}; n = {len(paired)}",
        )
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(dest / "wordfreq_check.png", dpi=160)
    plt.close(fig)

    config = json.loads((base / "cases.json").read_text())
    case = next(c for c in config["cases"] if c["id"] == "fear_resistance")
    fig, axs = plt.subplots(1, 2, figsize=(15, 7))
    for ax, key, title in zip(
        axs,
        ["source_graph", "target_graph"],
        ["Physical resistance: source", "Fear and speaking: target"],
    ):
        edges = [r for r in read_csv(base / case[key]) if r["scope"] == "selected"]
        names = {r[k]: r[k + "_label"] for r in edges for k in ["source", "target"]}
        nodes = sorted(names)
        # Align corresponding roles spatially. A circle puts unrelated edge labels
        # on the same midpoint and obscures the direction/role comparison.
        coords = (
            {
                "S04_person": (-1, 0.8),
                "S04_effort": (0.1, 0.8),
                "S04_helper": (1.2, 0.8),
                "S04_barrier": (0.5, -0.3),
                "S04_motion": (-1, -1.1),
                "S04_steel": (1.4, -1.1),
            }
            if key == "source_graph"
            else {
                "T04_person": (-1, 0.8),
                "T04_effort": (0.1, 0.8),
                "T04_helper": (1.2, 0.8),
                "fear": (0.5, -0.3),
                "T04_speaking": (-1, -1.1),
            }
        )
        coords = {node: position for node, position in coords.items() if node in names}
        for r in edges:
            a, b = coords[r["source"]], coords[r["target"]]
            ax.add_patch(
                FancyArrowPatch(
                    a,
                    b,
                    arrowstyle="-|>",
                    mutation_scale=13,
                    color="#7a8a96",
                    shrinkA=32,
                    shrinkB=32,
                    connectionstyle="arc3,rad=.08",
                )
            )
            ax.text(
                (a[0] + b[0]) / 2,
                (a[1] + b[1]) / 2,
                r["relation"].replace("_", " "),
                fontsize=8,
                ha="center",
                bbox=dict(facecolor="white", alpha=0.9, edgecolor="none", pad=1),
            )
        for n, (x, y) in coords.items():
            ax.text(
                x,
                y,
                names[n],
                ha="center",
                va="center",
                fontsize=10,
                bbox=dict(
                    boxstyle="round,pad=.5", facecolor="#e4f0f5", edgecolor="#286c8e"
                ),
            )
        ax.set(xlim=(-1.6, 1.9), ylim=(-1.5, 1.3), title=title, aspect="equal")
        ax.axis("off")
    fig.suptitle("Fear held him back from speaking")
    fig.text(
        0.5, 0.035,
        "The barrier’s material has no emotional counterpart. Five of six source relations are preserved.",
        ha="center",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(dest / "fear_graph_pair.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", action="store_true")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    _, _, stats, summary = diagnostics(output=args.output_dir)
    print(json.dumps(dict(summary=summary, frequency=stats), indent=2))
    if args.figures:
        if args.output_dir:
            parser.error(
                "--figures uses the saved results directory; omit --output-dir."
            )
        draw_figures()
