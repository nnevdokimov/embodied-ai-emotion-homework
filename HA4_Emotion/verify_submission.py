"""Independent input/count checks and a portable content manifest for HA4."""

import argparse
import csv
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def triple(row):
    return row["source"], row["relation"], row["target"]


def same(actual, expected):
    if expected is None:
        assert actual == "", (actual, expected)
    else:
        assert math.isclose(float(actual), expected, rel_tol=0, abs_tol=1e-10), (
            actual,
            expected,
        )


def verify():
    # 1. Validate case counts, graph structure, evidence and exact score counts.
    config = json.loads((BASE / "cases.json").read_text())
    cases = config["cases"]
    assert len(cases) == len({c["id"] for c in cases}) == 16
    primary = [
        c
        for c in cases
        if c["case_type"] == "coherent" and c["use_type"] == "figurative"
    ]
    assert (
        len(primary)
        == len({c["sentence"] for c in primary})
        == len({c["target_term"] for c in primary})
        == 12
    )
    assert sum(c["case_type"] == "deliberately_poor" for c in cases) == 2
    assert sum(c["use_type"] == "literal" for c in cases) == 2
    ha3 = {r["annotation_id"]: r for r in rows(BASE / "data/ha3_expressions.csv")}
    axes = {r["concept_id"]: r for r in rows(BASE / "data/ha1_axes.csv")}
    saved = {r["case_id"]: r for r in rows(BASE / "results/scores.csv")}
    assert set(saved) == {c["id"] for c in cases}
    for c in cases:
        assert (
            c["expression"] in c["sentence"] and c["context_span"] in c["sentence"]
        ), c["id"]
        assert axes[c["concept_id"]]["term"] == c["target_term"]
        assert ha3[c["ha3_expression"]]["target"] == c["target_term"]
        for field in [
            "source_domain",
            "target_domain",
            "intended_inference",
            "qualitative_judgment",
            "judgment_origin",
            "provenance",
        ]:
            assert c[field].strip(), (c["id"], field)
        graphs = {}
        for name in ["source_graph", "target_graph"]:
            data = rows(BASE / c[name])
            ids = {r[k] for r in data for k in ["source", "target"]}
            assert 5 <= len(ids) <= 8 and 4 <= len(data) <= 8, (
                c["id"],
                name,
                len(ids),
                len(data),
            )
            assert len({triple(r) for r in data}) == len(data)
            for r in data:
                assert all(
                    r[k].strip()
                    for k in [
                        "evidence",
                        "rationale",
                        "provenance",
                        "annotation_origin",
                    ]
                )
                assert r["annotation_origin"] == "generated", (
                    "Scenario annotations must not be mislabeled as resource "
                    "observations."
                )
            graphs[name] = {triple(r) for r in data if r["scope"] == "selected"}
        source, target = graphs["source_graph"], graphs["target_graph"]
        # The seminar examples use abbreviated evidence, including ellipses.
        if c["id"] not in {
            "bottled_good", "anger_good", "flood_good",
            "bottled_bad_mapping", "bottled_literal_context",
        }:
            for r in rows(BASE / c["target_graph"]):
                if r["scope"] == "selected":
                    assert r["evidence"] in c["sentence"], (
                        c["id"],
                        "non-local evidence",
                        r["evidence"],
                    )
                    assert r.get("evidence_status") in {
                        "asserted",
                        "figurative_assertion",
                        "inferred",
                        "potential_relation",
                    }
        source_nodes = {x for e in source for x in [e[0], e[2]]}
        target_nodes = {x for e in target for x in [e[0], e[2]]}
        map_rows = rows(BASE / c["mapping"])
        mapping = {r["source_node"]: r["target_node"] for r in map_rows}
        assert len(mapping) == len(map_rows)
        for r in map_rows:
            assert r["source_node"] in source_nodes and r["target_node"] in target_nodes
            assert r["rationale"] and int(r["confidence"]) in [1, 2, 3]
        tests = rows(BASE / c["edge_tests"])
        assert len(tests) == len(source) and {triple(r) for r in tests} == source
        covered = set()
        preserved = conflicts = tested = 0
        for r in tests:
            assert r["rationale"] and r["annotation_origin"] == "generated"
            a, b = mapping.get(r["source"]), mapping.get(r["target"])
            both = a is not None and b is not None
            tested += both
            t = (r["target_source"], r["target_relation"], r["target_target"])
            if r["status"] == "preserved":
                assert both and t in target and (a, b) == (t[0], t[2])
                preserved += 1
                covered.add(t)
            elif r["status"] == "conflicting":
                assert both and t in target
                assert (
                    r["conflict_type"] == "direction_reversal"
                    and (b, a) == (t[0], t[2])
                ) or (
                    r["conflict_type"] == "polarity_reversal" and (a, b) == (t[0], t[2])
                )
                conflicts += 1
            elif r["status"] == "omitted":
                assert not both and t == ("", "", "")
            elif r["status"] == "uncovered":
                assert both and t == ("", "", "")
            else:
                raise AssertionError(r["status"])
        s = saved[c["id"]]
        for field, value in [
            ("preserved_source_edges", preserved),
            ("selected_source_edges", len(source)),
            ("covered_target_edges", len(covered)),
            ("target_edges_in_scope", len(target)),
            ("tested_correspondences", tested),
            ("nonconflicting_tests", tested - conflicts),
            ("conflicts", conflicts),
        ]:
            assert int(s[field]) == value, (c["id"], field)
        for field, numerator, denominator in [
            ("P", preserved, len(source)),
            ("Cov", len(covered), len(target)),
            ("NC", tested - conflicts, tested),
            ("node_coverage_baseline", len(set(mapping.values())), len(target_nodes)),
        ]:
            same(s[field], numerator / denominator if denominator else None)

    # 2. Independently recompute the saved weighted scores.
    weights = {
        r["profile"]: [float(r[k]) for k in ["alpha", "beta", "gamma"]]
        for r in rows(BASE / "weights.csv")
    }
    assert len(weights) == 3
    for w in weights.values():
        assert all(0 <= v <= 1 for v in w) and math.isclose(sum(w), 1)
    sensitivity = rows(BASE / "results/weight_sensitivity.csv")
    assert len(sensitivity) == 48
    for r in sensitivity:
        s = saved[r["case_id"]]
        w = weights[r["profile"]]
        same(r["H"], sum(float(s[k]) * v for k, v in zip(["P", "Cov", "NC"], w)))

    # Check every field against the two independent first-run exports, including
    # raw denominators, both baselines and the alternative preservation rule.
    for stem in ("scores", "weight_sensitivity"):
        expected = rows(BASE / f"data/pre_review_{stem}.csv")
        observed = rows(BASE / f"results/{stem}.csv")
        assert len(observed) == len(expected)
        for old, new in zip(expected, observed):
            assert old.keys() == new.keys()
            for key, value in old.items():
                if new[key] != value:
                    same(new[key], float(value))

    reviewed = rows(BASE / "results/reviewed/weight_sensitivity.csv")
    assert len(reviewed) == len(sensitivity)
    review_scores = {r["case_id"]: r for r in rows(BASE / "results/reviewed/scores.csv")}
    assert set(review_scores) == set(saved)
    for r, original in zip(reviewed, sensitivity):
        for key in ("case_id", "profile", "alpha", "beta", "gamma"):
            assert r[key] == original[key]
        row = review_scores[r["case_id"]]
        terms = zip(("P", "Cov", "NC"), weights[r["profile"]])
        same(r["H"], sum(float(row[k]) * w for k, w in terms))
    deltas = rows(BASE / "results/review_score_comparison.csv")
    for records, column in [(sensitivity, "before_H"), (reviewed, "reviewed_H")]:
        balanced = {
            r["case_id"]: float(r["H"]) for r in records if r["profile"] == "balanced"
        }
        assert len(deltas) == len(balanced) == len(saved)
        assert {r["case_id"] for r in deltas} == set(saved)
        for r in deltas:
            same(r[column], balanced[r["case_id"]])
            same(r["delta"], float(r["reviewed_H"]) - float(r["before_H"]))

    # 3. Check the delivered interpretation, review history and executed notebook.
    assert len((BASE / "interpretation.md").read_text().split()) == 300
    assert (BASE / "data/review_changes.csv").exists()
    comparisons = rows(BASE / "data/qualitative_comparisons.csv")
    assert comparisons and all(
        r["case_a"] in saved and r["case_b"] in saved for r in comparisons
    )
    nb = json.loads((BASE / "HA4_simulator.ipynb").read_text())
    code = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert code and all(c["execution_count"] is not None for c in code)
    assert not any(o["output_type"] == "error" for c in code for o in c["outputs"])
    assert (
        sum("image/png" in o.get("data", {}) for c in code for o in c["outputs"]) >= 4
    )

    # 4. Verify saved live-resource evidence and executed frequency data.
    log = json.loads((BASE / "resources/lookup_log.json").read_text())
    raw = (BASE / "resources/imageschemanet_response.json").read_bytes()
    assert (
        log["http_status"] == 200 and datetime.fromisoformat(log["executed_at"]).tzinfo
    )
    assert hashlib.sha256(raw).hexdigest() == log["response_sha256"]
    bindings = json.loads(raw)["results"]["bindings"]
    triples = {(r["frame"]["value"], r["schema"]["value"]) for r in bindings}
    links = rows(BASE / "resources/frame_schema_links.csv")
    assert len(triples) == log["binding_count"] == len(links) == 3
    assert {(r["source"], r["target"]) for r in links} == triples
    assert all(r["annotation_origin"] == "sourced" for r in links)
    ids = {r["evidence_id"] for r in links}
    for r in rows(BASE / "resources/case_resource_alignment.csv"):
        assert (
            r["lookup_evidence_id"] in ids
            and r["binding_origin"] == "generated"
            and r["lookup_triple_origin"] == "sourced"
        )
    metadata = json.loads((BASE / "data/word_frequency_metadata.json").read_text())
    assert metadata["version"] == "3.1.1" and metadata["executed_at"]
    assert (
        hashlib.sha256((BASE / "data/word_frequency.csv").read_bytes()).hexdigest()
        == metadata["sha256"]
    )
    freq = rows(BASE / "data/word_frequency.csv")
    assert len(freq) == 20
    for r in freq:
        same(r["log10_frequency_per_million"], float(r["zipf_frequency"]) - 3)
    # Check snapshots against siblings where available; the ZIP also works alone.
    for local, sibling in [
        ("data/ha3_expressions.csv", "HA3_Emotion/data/expressions.csv"),
        ("data/ha3_edges.csv", "HA3_Emotion/edges.csv"),
        ("data/ha2_concepts.csv", "HA2_Emotion/data/concepts.csv"),
    ]:
        if (BASE.parent / sibling).exists():
            assert (BASE / local).read_bytes() == (BASE.parent / sibling).read_bytes()
    print(
        (
            "Independent checks passed: 12 metaphor contexts + 4 "
            "controls, 48 scores per graph version, 300 words, executed notebook, "
            "3 live resource triples, 20 executed wordfreq terms."
        )
    )


def rounded(value):
    if isinstance(value, float):
        return round(value, 10)
    if isinstance(value, list):
        return [rounded(x) for x in value]
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    return value


def records():
    result = {}
    for p in sorted(BASE.rglob("*")):
        rel = p.relative_to(BASE)
        if (
            not p.is_file()
            or p.is_symlink()
            or any(x.startswith(".") or x == "__pycache__" for x in rel.parts)
            or p.name == "manifest.json"
        ):
            continue
        mode = "bytes"
        raw = p.read_bytes()
        if p.suffix == ".ipynb":
            mode = "notebook_source"
            nb = json.loads(raw)
            raw = json.dumps(
                [
                    dict(cell_type=c["cell_type"], source="".join(c["source"]))
                    for c in nb["cells"]
                ],
                sort_keys=True,
                ensure_ascii=False,
            ).encode()
        elif rel.parts[0] == "results" and p.suffix == ".csv":
            mode = "numeric_csv"
            data = rows(p)

            def number(x):
                try:
                    return round(float(x), 10)
                except ValueError:
                    return x

            raw = json.dumps(
                [{k: number(v) for k, v in r.items()} for r in data], sort_keys=True
            ).encode()
        elif rel.parts[0] == "results" and p.suffix == ".json":
            mode = "numeric_json"
            raw = json.dumps(
                rounded(json.loads(raw)), sort_keys=True, ensure_ascii=False
            ).encode()
        result[rel.as_posix()] = dict(mode=mode, sha256=hashlib.sha256(raw).hexdigest())
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-manifest", action="store_true")
    args = parser.parse_args()
    verify()
    current = dict(format=1, files=records())
    path = BASE / "manifest.json"
    if args.write_manifest:
        path.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n")
    else:
        assert current == json.loads(
            path.read_text()
        ), "Content manifest differs; inspect changes before intentional refresh."
    print("Manifest verified:", len(current["files"]), "files.")
