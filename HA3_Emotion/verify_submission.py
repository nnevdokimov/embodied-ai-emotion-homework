"""Independent stdlib verification and SHA-256 integrity check for HA3_Emotion."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

from rule_baseline import classify_error, predict_schemas

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--write-manifest",
    action="store_true",
    help="Record current SHA-256 hashes after all verification checks pass.",
)
args = parser.parse_args()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# 1. Cross-check bundled HA2 baseline inputs against sibling HA2_Emotion when present
ha2_dir = BASE.parent / "HA2_Emotion"
if ha2_dir.exists():
    for local_name, sibling_rel in [
        ("data/ha2_concepts.csv", "data/concepts.csv"),
        ("data/ha2_metaphor_sources.csv", "data/metaphor_sources.csv"),
        ("data/ha2_edges.csv", "edges.csv"),
    ]:
        assert (BASE / local_name).read_bytes() == (ha2_dir / sibling_rel).read_bytes(), (
            f"Bundled {local_name} diverged from HA2_Emotion/{sibling_rel}"
        )

ha2_concepts = read_csv(BASE / "data/ha2_concepts.csv")
ha2_sources = read_csv(BASE / "data/ha2_metaphor_sources.csv")
ha2_edges = read_csv(BASE / "data/ha2_edges.csv")
schemas = read_csv(BASE / "data/schemas.csv")
annotations = read_csv(BASE / "annotations.csv")
nodes = read_csv(BASE / "nodes.csv")
edges = read_csv(BASE / "edges.csv")
audit = read_csv(BASE / "results/rule_baseline_audit.csv")
metrics = read_csv(BASE / "results/rule_metrics.csv")
schema_summary = read_csv(BASE / "results/schema_summary.csv")

# 2. Verify annotations completeness & rubric constraints
assert len(annotations) == 20, f"Expected 20 annotations, got {len(annotations)}"
inv_targets = {r["id"] for r in ha2_concepts if r["origin"] == "HA0 Emotion inventory"}
assert {r["target"] for r in annotations} == inv_targets, "Annotations must cover all 20 Emotion concepts"
valid_schemas = {r["label"] for r in schemas}
required_fields = [
    "annotation_id", "concept_id", "target", "sentence", "expression",
    "context_span", "use_type", "frame", "primary_schema", "primary_confidence",
    "schemas", "confidence", "bodily_pattern", "rationale", "provenance",
]
for row in annotations:
    for col in required_fields:
        assert row[col].strip(), f"Empty required field {col} in {row['annotation_id']}"
    assert row["primary_schema"] in valid_schemas
    assert int(row["primary_confidence"]) in {1, 2, 3}
    if row["secondary_schema"]:
        assert row["secondary_schema"] in valid_schemas
        assert row["secondary_schema"] != row["primary_schema"]
        assert int(row["secondary_confidence"]) in {1, 2, 3}
    else:
        assert row["secondary_confidence"] == ""

# At least two schemas added (we have 8: 7 canonical + 1 outside-repertoire finding)
used_schemas = {r["primary_schema"] for r in annotations} | {
    r["secondary_schema"] for r in annotations if r["secondary_schema"]
}
assert len(used_schemas) == 8

# 3. Verify typed graph structure & referential integrity
node_ids = [r["id"] for r in nodes]
assert len(node_ids) == len(set(node_ids)), "Duplicate node IDs"
node_type_map = {r["id"]: r["node_type"] for r in nodes}
assert set(node_type_map.values()) == {"Concept", "SourceDomain", "ImageSchema", "Expression", "Frame"}
assert sum(1 for r in nodes if r["node_type"] == "Concept") == 25
assert sum(1 for r in nodes if r["node_type"] == "SourceDomain") == 2
assert sum(1 for r in nodes if r["node_type"] == "ImageSchema") == 8
assert sum(1 for r in nodes if r["node_type"] == "Expression") == 20

edge_triples = [(r["source"], r["target"], r["edge_type"]) for r in edges]
assert len(edge_triples) == len(set(edge_triples)), "Duplicate (source, target, edge_type) edges"
for r in edges:
    assert r["source"] in node_type_map, f"Missing source node {r['source']}"
    assert r["target"] in node_type_map, f"Missing target node {r['target']}"
    assert r["provenance"].strip() and r["rationale"].strip()

# Confirm all 26 HA2 baseline edges are preserved
ha2_triples = {(r["source"], r["target"], r["type"]) for r in ha2_edges}
exported_ha2_triples = {
    (r["source"], r["target"], r["edge_type"]) for r in edges if r["layer"] == "HA2"
}
assert exported_ha2_triples == ha2_triples

# 4. Independently recompute rule-based baseline and verify audit table
assert len(audit) == 20
primary_matches = 0
for ann, aud in zip(annotations, audit):
    assert ann["annotation_id"] == aud["annotation_id"]
    pred = predict_schemas(ann["expression"], ann["sentence"])
    cat, _ = classify_error(ann, pred)
    assert pred["rule_primary"] == aud["rule_primary"], (ann["annotation_id"], pred, aud)
    assert pred["rule_all_schemas"] == aud["rule_all_schemas"]
    assert cat == aud["error_category"]
    assert aud["manual_error_analysis"].strip()
    if pred["rule_primary"] == ann["primary_schema"]:
        primary_matches += 1

metrics_map = {r["metric"]: int(r["value"]) for r in metrics}
assert metrics_map["primary_exact_match"] == primary_matches == 11
assert metrics_map["primary_errors_total"] == 9
assert sum(int(r["primary_count"]) for r in schema_summary) == 20

# 5. Verify 300-word interpretation note & one-page annotation guide
interp_words = (BASE / "interpretation.md").read_text(encoding="utf-8").split()
assert len(interp_words) == 300, f"interpretation.md must be 300 words, got {len(interp_words)}"
guide_text = (BASE / "annotation_guide.md").read_text(encoding="utf-8")
for section in ["## 1.", "## 2.", "## 3.", "## 4.", "## 5."]:
    assert section in guide_text, f"Missing section {section} in annotation_guide.md"

# 6. Verify figures exist and are non-empty PNGs
for png_rel in ["network.png", "results/rule_audit.png"]:
    raw = (BASE / png_rel).read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n" and len(raw) > 10_000, f"Invalid PNG: {png_rel}"

# 7. SHA-256 manifest check / write
tracked_files = sorted([
    "HA3_schema_graph.ipynb",
    "README.md",
    "annotation_guide.md",
    "annotations.csv",
    "data/expressions.csv",
    "data/ha2_concepts.csv",
    "data/ha2_edges.csv",
    "data/ha2_metaphor_sources.csv",
    "data/schemas.csv",
    "edges.csv",
    "interpretation.md",
    "network.png",
    "nodes.csv",
    "requirements.txt",
    "results/rule_audit.png",
    "results/rule_baseline_audit.csv",
    "results/rule_metrics.csv",
    "results/schema_summary.csv",
    "rule_baseline.py",
    "verify_submission.py",
])


def file_digest(rel_path: str) -> dict[str, str]:
    path = BASE / rel_path
    if rel_path.endswith(".ipynb"):
        nb = json.loads(path.read_text(encoding="utf-8"))
        payload = json.dumps(
            [{"cell_type": c["cell_type"], "source": c["source"]} for c in nb["cells"]],
            sort_keys=True,
            ensure_ascii=False,
        ).encode("utf-8")
        return {"mode": "notebook_source", "sha256": hashlib.sha256(payload).hexdigest()}
    return {"mode": "bytes", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


manifest_path = BASE / "manifest.json"
computed = {"format": 1, "files": {rel: file_digest(rel) for rel in tracked_files}}

if args.write_manifest:
    manifest_path.write_text(json.dumps(computed, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote manifest.json covering {len(tracked_files)} files.")
else:
    recorded = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert recorded == computed, "manifest.json mismatch; run with --write-manifest after intentional edits."

print(
    f"Verified HA3_Emotion: 20 expressions, {len(nodes)} typed nodes, {len(edges)} typed edges, "
    f"8 schemas (7 canonical + 1 outside-repertoire), rule baseline {primary_matches}/20 (55%), "
    f"300-word interpretation, 5-section guide, 2 PNG figures."
)
print(f"Integrity verified: {len(tracked_files)} files in manifest.json.")
