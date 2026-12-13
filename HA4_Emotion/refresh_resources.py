"""Explicit online refresh; the normal analysis runs offline from saved inputs."""

import csv
import hashlib
import json
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = Path(__file__).resolve().parent
QUERY = """PREFIX isnet: <http://www.ontologydesignpatterns.org/ont/is/isnet.owl#>
SELECT ?frame ?schema WHERE {
  VALUES ?frame {
    <https://w3id.org/framester/data/framestercore/Motion>
    <https://w3id.org/framester/data/framestercore/SelfMotion>
    <https://w3id.org/framester/data/framestercore/Halt>
  }
  ?frame isnet:activates ?schema .
} ORDER BY ?frame ?schema
"""
ENDPOINT = "https://w3id.org/framester/sparql"


def refresh():
    from wordfreq import zipf_frequency

    # 1. Execute wordfreq and retain the values and provenance metadata.
    terms = list(csv.DictReader((BASE / "data/ha1_axes.csv").open()))
    rows = [
        dict(
            term=r["term"],
            zipf_frequency=zipf_frequency(r["term"], "en", wordlist="large"),
            log10_frequency_per_million=zipf_frequency(
                r["term"], "en", wordlist="large"
            )
            - 3,
        )
        for r in terms
    ]
    path = BASE / "data/word_frequency.csv"
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    stamp = datetime.now(timezone.utc).isoformat()
    metadata = dict(
        source="wordfreq",
        version=version("wordfreq"),
        language="en",
        wordlist="large",
        function="zipf_frequency(term, 'en', wordlist='large')",
        executed_at=stamp,
        conversion="log10 frequency per million = Zipf - 3",
        source_url="https://github.com/rspeer/wordfreq",
        data_license="CC BY-SA 4.0",
        attribution="Robyn Speer, wordfreq 3.1.1; see NOTICE_wordfreq.txt.",
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    )
    (BASE / "data/word_frequency_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n"
    )

    # 2. Query the physical frame/schema resource and preserve the raw response.
    # Keep the canonical endpoint; record its redirect, status, raw bytes
    # and timestamp.
    url = (
        ENDPOINT
        + "?"
        + urlencode(dict(query=QUERY, format="application/sparql-results+json"))
    )
    request = Request(
        url,
        headers={
            "Accept": "application/sparql-results+json",
            "User-Agent": "HA4-Emotion-coursework/1.0",
        },
    )
    with urlopen(request, timeout=30) as response:
        raw = response.read()
        info = dict(
            endpoint=ENDPOINT,
            final_url=response.url,
            http_status=response.status,
            executed_at=datetime.now(timezone.utc).isoformat(),
            query_file="imageschemanet_query.sparql",
            response_file="imageschemanet_response.json",
            response_sha256=hashlib.sha256(raw).hexdigest(),
            provenance=(
                "Live ImageSchemaNet isnet:activates triples via the "
                "Framester endpoint"
            ),
            scope=(
                "Physical frame-to-schema links only; not evidence that an "
                "emotional expression instantiates that frame."
            ),
        )
    payload = json.loads(raw)
    bindings = payload["results"]["bindings"]
    if not bindings:
        raise ValueError(
            "Live query returned no frame/schema triples; do not report lookup success."
        )
    resources = BASE / "resources"
    (resources / "imageschemanet_query.sparql").write_text(QUERY)
    (resources / "imageschemanet_response.json").write_bytes(raw)
    info["binding_count"] = len(bindings)
    (resources / "lookup_log.json").write_text(json.dumps(info, indent=2) + "\n")

    # 3. Export the sourced triples separately from generated applicability.
    links = []
    for row in bindings:
        frame, schema = row["frame"]["value"], row["schema"]["value"]
        name = frame.rsplit("/", 1)[-1]
        key = {
            "Motion": "ISN_MOTION_PATH",
            "SelfMotion": "ISN_SELF_MOTION_PATH",
            "Halt": "ISN_HALT_BLOCKAGE",
        }.get(name, "ISN_" + name.upper())
        links.append(
            dict(
                evidence_id=key,
                source=frame,
                relation="isnet:activates",
                target=schema,
                annotation_origin="sourced",
                executed_at=info["executed_at"],
            )
        )
    with (resources / "frame_schema_links.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(links[0]))
        writer.writeheader()
        writer.writerows(links)
    print(
        f'Executed wordfreq {metadata["version"]} for {len(rows)} terms; live lookup: '
        f'{info["http_status"]}, {len(bindings)} triples. Raw query/response saved.'
    )


if __name__ == "__main__":
    refresh()
