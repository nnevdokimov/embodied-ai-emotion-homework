"""Transparent rule-based baseline for image-schema assignment and error audit."""
from __future__ import annotations

import re
from typing import Any

# Ordered lexical rules: (schema_label, cue_patterns, rule_description)
# Intentionally simple, transparent, and keyword-driven (per Class 04 Rule Audit & HA3 brief).
LEXICAL_RULES: list[tuple[str, tuple[str, ...], str]] = [
    (
        "PATH",
        ("overcome", "overcame", "path", "route", "along", "toward", "stepped", "step"),
        "If the expression/sentence contains path or traversal cues (e.g., overcome/overcame, path, along, toward, stepped), assign PATH.",
    ),
    (
        "CONTAINER",
        ("inside", "into", "out of", "filled", "bottled up", "in"),
        "If the expression/sentence contains containment cues (inside, into, out of, filled, bottled up, in), assign CONTAINER.",
    ),
    (
        "UP-DOWN",
        ("lifted", "lift", "rose", "rise", "sank", "sink", "soared", "soar", "deep", "fell", "fall", "over"),
        "If the expression/sentence contains verticality cues (lifted, rose, sank, soared, deep, fell, over), assign UP-DOWN.",
    ),
    (
        "FORCE",
        ("heaviness", "weight", "pressure", "pushed", "force", "carried"),
        "If the expression/sentence contains explicit weight/force cues (heaviness, weight, pressure, pushed, force, carried), assign FORCE.",
    ),
    (
        "BALANCE",
        ("balance", "weigh", "equilibrium", "scale"),
        "If the expression/sentence contains equilibrium cues (balance, weigh, equilibrium, scale), assign BALANCE.",
    ),
    (
        "LINK",
        ("between", "bond", "tie", "ties", "connected", "linked"),
        "If the expression/sentence contains connection/separation cues (between, bond, tie, connected, linked), assign LINK.",
    ),
    (
        "PART-WHOLE",
        ("part of", "whole", "piece of", "fragment"),
        "If the expression/sentence contains composition cues (part of, whole, piece of, fragment), assign PART-WHOLE.",
    ),
]


def _find_matches(text: str) -> list[tuple[str, str, int]]:
    """Return list of (schema, matched_cue, start_position) sorted by match position."""
    lowered = text.lower()
    matches: list[tuple[str, str, int]] = []
    for schema, cues, _ in LEXICAL_RULES:
        for cue in cues:
            pattern = r"\b" + re.escape(cue) + r"\b"
            for m in re.finditer(pattern, lowered):
                matches.append((schema, cue, m.start()))
    matches.sort(key=lambda item: (item[2], -len(item[1])))
    return matches


def predict_schemas(expression: str, sentence: str | None = None) -> dict[str, Any]:
    """Run the lexical rule baseline on an expression (with optional sentence-level comparison).

    The primary baseline operates on the annotated expression span; we also record
    any extra sentence-level cues to illustrate context-span bleed (e.g., literal prepositions).
    """
    expr_matches = _find_matches(expression)
    ordered_schemas: list[str] = []
    matched_cues: list[str] = []
    for schema, cue, _ in expr_matches:
        matched_cues.append(f"{cue}->{schema}")
        if schema not in ordered_schemas:
            ordered_schemas.append(schema)

    primary = ordered_schemas[0] if ordered_schemas else "NONE"
    secondary = ordered_schemas[1] if len(ordered_schemas) > 1 else ""

    sentence_only_cues: list[str] = []
    if sentence:
        expr_cue_set = {(s, c) for s, c, _ in expr_matches}
        for schema, cue, _ in _find_matches(sentence):
            if (schema, cue) not in expr_cue_set:
                sentence_only_cues.append(f"{cue}->{schema}")

    return {
        "rule_primary": primary,
        "rule_secondary": secondary,
        "rule_all_schemas": "; ".join(ordered_schemas) if ordered_schemas else "NONE",
        "matched_cues": "; ".join(matched_cues) if matched_cues else "none",
        "sentence_only_cues": "; ".join(sentence_only_cues) if sentence_only_cues else "none",
    }


def classify_error(row: dict[str, Any], pred: dict[str, Any]) -> str:
    """Classify the baseline outcome against the reference annotation."""
    gold_p = row["primary_schema"]
    gold_s = row["secondary_schema"]
    pred_p = pred["rule_primary"]
    pred_all = set(pred["rule_all_schemas"].split("; ")) - {"NONE", ""}

    if pred_p == gold_p:
        if gold_s and gold_s not in pred_all:
            return "success_partial_coactivation"
        if pred_all - {gold_p, gold_s}:
            return "success_spurious_secondary"
        return "success"

    if gold_p == "TEMPERATURE":
        return "outside_repertoire_miss"

    if pred_p == "NONE":
        return "missed_implicit_schema"

    if gold_s and pred_p == gold_s:
        return "primary_secondary_swap"

    if row["use_type"] == "literal":
        return "false_positive_literal_cue"

    return "false_positive_keyword"
