"""Verify the data and plotting source associated with each generated PNG."""

import hashlib
import json
from pathlib import Path
import struct
import zlib

FIGURE_INPUTS = {
    "network.png": ("nodes.csv", "edges.csv", "data/schemas.csv", "results/schema_summary.csv"),
    "results/rule_audit.png": ("results/schema_summary.csv", "results/rule_metrics.csv"),
}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
METADATA_KEY = "HA3Inputs"


def notebook_source(path: Path) -> bytes:
    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
    content = [{"cell_type": c["cell_type"], "source": c["source"]} for c in cells]
    return json.dumps(content, sort_keys=True, ensure_ascii=False).encode("utf-8")


def figure_input_digest(base: Path, figure: str) -> str:
    inputs = {
        name: hashlib.sha256((base / name).read_bytes()).hexdigest()
        for name in FIGURE_INPUTS[figure]
    }
    inputs["HA3_schema_graph.ipynb"] = hashlib.sha256(
        notebook_source(base / "HA3_schema_graph.ipynb")
    ).hexdigest()
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode("utf-8")).hexdigest()


def verify_figure(base: Path, figure: str) -> str:
    raw = (base / figure).read_bytes()
    assert raw.startswith(PNG_SIGNATURE), f"Invalid PNG signature: {figure}"
    offset = len(PNG_SIGNATURE)
    chunk_types = []
    signatures = []
    while offset < len(raw):
        length, kind = struct.unpack_from(">I4s", raw, offset)
        end = offset + 8 + length
        assert end + 4 <= len(raw), f"Truncated PNG chunk: {figure}"
        payload = raw[offset + 8:end]
        crc, = struct.unpack_from(">I", raw, end)
        assert zlib.crc32(kind + payload) == crc, f"Invalid PNG checksum: {figure}"
        chunk_types.append(kind)
        if kind == b"tEXt":
            key, _, value = payload.partition(b"\0")
            if key == METADATA_KEY.encode("ascii"):
                signatures.append(value)
        offset = end + 4
        if kind == b"IEND":
            break
    assert (
        offset == len(raw) and chunk_types
        and chunk_types[0] == b"IHDR" and chunk_types[-1] == b"IEND"
        and b"IDAT" in chunk_types
    ), f"Incomplete PNG: {figure}"
    digest = figure_input_digest(base, figure)
    assert signatures == [digest.encode("ascii")], f"PNG inputs differ: {figure}"
    return digest
