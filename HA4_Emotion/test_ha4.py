"""Behavioral regression tests for relation mapping, controls and diagnostics."""

import copy
import contextlib
import io
import json
import math
import shutil
import tempfile
import unittest
from pathlib import Path
from analyze import diagnostics, pearson, permutation_p, ranks
from score_metaphors import (
    BASE,
    evaluate,
    load_cases,
    read_csv,
    ratio,
    validate_weights,
    weighted_score,
    write_csv,
)


class HA4Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {
            c["id"]: c for c in json.loads((BASE / "cases.json").read_text())["cases"]
        }

    def score(self, name):
        return evaluate(self.cases[name])[0]

    def test_twelve_distinct_metaphorical_inputs(self):
        rows = [c for c in self.cases.values() if c["case_type"] == "coherent"]
        self.assertEqual(len(rows), 12)
        self.assertEqual(len({r["sentence"] for r in rows}), 12)
        self.assertEqual(len({r["target_term"] for r in rows}), 12)

    def test_hand_calculated_bottled_case(self):
        s = self.score("bottled_good")
        self.assertEqual(
            (s["preserved_source_edges"], s["selected_source_edges"]), (3, 5)
        )
        self.assertEqual(
            (s["covered_target_edges"], s["target_edges_in_scope"]), (3, 5)
        )
        self.assertEqual(
            (s["nonconflicting_tests"], s["tested_correspondences"]), (3, 3)
        )
        self.assertAlmostEqual(
            weighted_score([s[k] for k in ["P", "Cov", "NC"]], (0.4, 0.3, 0.3)), 0.72
        )

    def test_hand_calculated_flood_many_to_one(self):
        s = self.score("flood_good")
        self.assertEqual(
            (s["preserved_source_edges"], s["selected_source_edges"]), (2, 6)
        )
        self.assertEqual(
            (s["covered_target_edges"], s["target_edges_in_scope"]), (2, 4)
        )
        self.assertEqual(
            (s["nonconflicting_tests"], s["tested_correspondences"]), (4, 4)
        )
        self.assertAlmostEqual(
            weighted_score([s[k] for k in ["P", "Cov", "NC"]], (0.4, 0.3, 0.3)), 7 / 12
        )

    def test_paired_role_reversals_preserve_node_baseline(self):
        for good, bad in [
            ("bottled_good", "bottled_bad_mapping"),
            ("fear_resistance", "fear_bad_mapping"),
        ]:
            a, b = self.score(good), self.score(bad)
            self.assertEqual(a["node_coverage_baseline"], b["node_coverage_baseline"])
            self.assertGreater(b["conflicts"], 0)
            self.assertLess(
                weighted_score([b[k] for k in ["P", "Cov", "NC"]], (0.4, 0.3, 0.3)),
                weighted_score([a[k] for k in ["P", "Cov", "NC"]], (0.4, 0.3, 0.3)),
            )

    def test_literal_perfect_score_does_not_identify_metaphor(self):
        s = self.score("load_literal")
        self.assertEqual(s["use_type"], "literal")
        self.assertEqual([s[k] for k in ["P", "Cov", "NC"]], [1, 1, 1])

    def test_graph_sensitivity_cannot_replace_the_first_run(self):
        before = self.score("fear_resistance")
        variants = {c["id"]: c for c in load_cases(reviewed=True)}
        after = evaluate(variants["fear_resistance"])[0]
        self.assertAlmostEqual(before["P"], 5 / 6)
        self.assertEqual(after["P"], 1)
        for k in ("preserved_source_edges", "Cov", "NC", "node_coverage_baseline"):
            self.assertEqual(before[k], after[k])
        self.assertEqual(self.score("fear_resistance"), before)

    def test_controls_share_selected_source_edges_in_both_runs(self):
        def edges(case):
            return {
                (r["source"], r["relation"], r["target"])
                for r in read_csv(BASE / case["source_graph"])
                if r["scope"] == "selected"
            }

        for reviewed in (False, True):
            cases = {c["id"]: c for c in load_cases(reviewed=reviewed)}
            for c in cases.values():
                if c.get("control_of"):
                    self.assertEqual(edges(c), edges(cases[c["control_of"]]))

    def test_omissions_are_not_conflicts(self):
        s = self.score("anxiety_blockage")
        self.assertEqual(s["P"], 0.6)
        self.assertEqual(s["NC"], 1)
        self.assertEqual(s["tested_correspondences"], 3)

    def test_duplicate_target_coverage_is_counted_once(self):
        case = copy.deepcopy(self.cases["flood_good"])
        tests = read_csv(BASE / case["edge_tests"])
        first = tests[0]
        tests[3].update(
            status="preserved",
            target_source=first["target_source"],
            target_relation=first["target_relation"],
            target_target=first["target_target"],
        )
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "tests.csv"
            write_csv(path, tests)
            case["edge_tests"] = str(path)
            score, _, _ = evaluate(case)
        self.assertEqual(score["preserved_source_edges"], 3)
        self.assertEqual(score["covered_target_edges"], 2)

    def test_reversed_edge_cannot_be_preserved(self):
        case = copy.deepcopy(self.cases["fear_bad_mapping"])
        rows = read_csv(BASE / case["edge_tests"])
        rows[2]["status"] = "preserved"
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "tests.csv"
            write_csv(path, rows)
            case["edge_tests"] = str(path)
            with self.assertRaisesRegex(ValueError, "direction"):
                evaluate(case)

    def test_polarity_reversal_with_same_roles_is_a_conflict(self):
        case = copy.deepcopy(self.cases["fear_resistance"])
        target = read_csv(BASE / case["target_graph"])
        tests = read_csv(BASE / case["edge_tests"])
        # Synthetic counterfactual: enabling has the same ordered roles as
        # hindering, but the opposite effect. It must not be a direction error.
        target[0]["relation"] = "enables"
        tests[0].update(
            status="conflicting",
            conflict_type="polarity_reversal",
            target_relation="enables",
        )
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            write_csv(folder / "target.csv", target)
            write_csv(folder / "tests.csv", tests)
            case.update(
                target_graph=str(folder / "target.csv"),
                edge_tests=str(folder / "tests.csv"),
            )
            score = evaluate(case)[0]
        self.assertEqual(score["conflicts"], 1)
        self.assertEqual(score["tested_correspondences"], 5)
        self.assertAlmostEqual(score["NC"], 0.8)

    def test_duplicate_edges_and_missing_judgments_are_rejected(self):
        for modification in ["duplicate", "missing"]:
            case = copy.deepcopy(self.cases["bottled_good"])
            key = "source_graph" if modification == "duplicate" else "edge_tests"
            rows = read_csv(BASE / case[key])
            rows = rows + [rows[0]] if modification == "duplicate" else rows[:-1]
            with tempfile.TemporaryDirectory() as d:
                path = Path(d) / "rows.csv"
                write_csv(path, rows)
                case[key] = str(path)
                with self.assertRaises(ValueError):
                    evaluate(case)

    def test_no_testable_correspondences_stay_undefined(self):
        case = copy.deepcopy(self.cases["bottled_good"])
        tests = read_csv(BASE / case["edge_tests"])
        for r in tests:
            r.update(
                status="omitted",
                target_source="",
                target_relation="",
                target_target="",
                conflict_type="",
            )
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / "map.csv").write_text(
                "source_node,target_node,rationale,confidence\n"
            )
            write_csv(folder / "tests.csv", tests)
            case.update(
                mapping=str(folder / "map.csv"), edge_tests=str(folder / "tests.csv")
            )
            s = evaluate(case)[0]
        self.assertIsNone(s["NC"])
        self.assertIsNone(
            weighted_score([s[k] for k in ["P", "Cov", "NC"]], (0.4, 0.3, 0.3))
        )
        self.assertIsNone(ratio(0, 0))

    def test_weights_components_and_missing_data_fail_explicitly(self):
        for weights in [(0, 0, 0), (-0.1, 0.5, 0.6), (float("nan"), 0, 1), (1, 0)]:
            with self.assertRaises(ValueError):
                validate_weights(weights)
        with self.assertRaises(ValueError):
            weighted_score([1, 1, 2], (0.4, 0.3, 0.3))
        with self.assertRaises(ValueError):
            weighted_score([1, 1], (0.4, 0.3, 0.3))
        case = dict(self.cases["bottled_good"], mapping="missing.csv")
        with self.assertRaises(FileNotFoundError):
            evaluate(case)

    def test_statistical_diagnostics_handle_ties_and_constants(self):
        self.assertEqual(ranks([2, 1, 2]), [2.5, 1, 2.5])
        self.assertIsNone(pearson([1, 1, 1], [1, 2, 3]))
        self.assertAlmostEqual(pearson([1, 2, 3], [3, 2, 1]), -1)
        self.assertEqual(
            permutation_p([1, 2, 3], [3, 2, 1], 100, 7),
            permutation_p([1, 2, 3], [3, 2, 1], 100, 7),
        )

    def test_diagnostics_excludes_undefined_h_and_missing_frequency(self):
        # Exercise the complete scorer -> CSV -> diagnostic pipeline on copies,
        # rather than mocking the statistic whose missing-data guard is tested.
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "submission"
            shutil.copytree(
                BASE,
                base,
                ignore=shutil.ignore_patterns(
                    "__pycache__", ".venv", ".ipynb_checkpoints"
                ),
            )
            case = next(
                c
                for c in json.loads((base / "cases.json").read_text())["cases"]
                if c["id"] == "bottled_good"
            )
            (base / case["mapping"]).write_text(
                "source_node,target_node,rationale,confidence\n"
            )
            tests = read_csv(base / case["edge_tests"])
            for r in tests:
                r.update(
                    status="omitted",
                    target_source="",
                    target_relation="",
                    target_target="",
                    conflict_type="",
                )
            write_csv(base / case["edge_tests"], tests)
            with contextlib.redirect_stdout(io.StringIO()):
                _, _, stats, summary = diagnostics(base=base)
            self.assertEqual(stats["primary_n"], 11)
            self.assertEqual(stats["primary_total"], 12)
            self.assertEqual(stats["excluded_case_ids"], ["bottled_good"])
            self.assertIn(
                "bottled_good", summary["profile_comparison_excluded_case_ids"]
            )
            self.assertIn(
                "bottled_good", summary["scope_sensitivity_excluded_case_ids"]
            )
            self.assertEqual(summary["skipped_profile_comparisons"], 45)
            row = next(
                r
                for r in read_csv(base / "results/frequency_check.csv")
                if r["case_id"] == "bottled_good"
            )
            self.assertEqual(row["H"], "")
            self.assertEqual(row["H_frequency_residualized"], "")
            self.assertIn("undefined/non-finite H", row["exclusion_reason"])
            # Missing entries and textual NaN remain missing, never zero.
            freq = [
                r
                for r in read_csv(base / "data/word_frequency.csv")
                if r["term"] != "fear"
            ]
            for r in freq:
                if r["term"] == "joy":
                    r["log10_frequency_per_million"] = "nan"
            write_csv(base / "data/word_frequency.csv", freq)
            with contextlib.redirect_stdout(io.StringIO()):
                _, _, stats, _ = diagnostics(base=base)
            self.assertEqual(stats["primary_n"], 9)
            self.assertEqual(
                set(stats["excluded_case_ids"]),
                {"bottled_good", "fear_resistance", "joy_lift"},
            )
            self.assertEqual(set(stats["inherited_C_excluded_terms"]), {"fear", "joy"})
            self.assertEqual(stats["inherited_C_n"], 18)
            # An insufficient finite subset still exports explicit undefineds.
            write_csv(
                base / "data/word_frequency.csv",
                [r for r in freq if r["term"] == "anger"],
            )
            with contextlib.redirect_stdout(io.StringIO()):
                _, _, stats, _ = diagnostics(base=base)
            self.assertEqual(stats["primary_n"], 1)
            for key in [
                "H_wordfreq_pearson",
                "H_wordfreq_spearman",
                "H_wordfreq_permutation_p",
                "residualization_slope",
                "max_frequency_adjustment",
                "H_residualized_rank_correlation",
            ]:
                self.assertIsNone(stats[key], key)

    def test_diagnostics_constant_frequency_preserves_scores_and_exports_nulls(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "submission"
            shutil.copytree(
                BASE,
                base,
                ignore=shutil.ignore_patterns(
                    "__pycache__", ".venv", ".ipynb_checkpoints"
                ),
            )
            with contextlib.redirect_stdout(io.StringIO()):
                diagnostics(base=base)
            score_bytes = (base / "results/scores.csv").read_bytes()
            weight_bytes = (base / "results/weight_sensitivity.csv").read_bytes()
            freq = read_csv(base / "data/word_frequency.csv")
            for r in freq:
                r.update(zipf_frequency="4.0", log10_frequency_per_million="1.0")
            write_csv(base / "data/word_frequency.csv", freq)
            with contextlib.redirect_stdout(io.StringIO()):
                _, _, stats, _ = diagnostics(base=base)
            self.assertEqual(stats["primary_n"], 12)
            self.assertEqual(stats["excluded_case_ids"], [])
            self.assertEqual(stats["diagnostic_status"], "constant frequency")
            self.assertEqual(stats["inherited_C_n"], 20)
            for key in [
                "H_wordfreq_pearson",
                "H_wordfreq_spearman",
                "H_wordfreq_permutation_p",
                "residualization_slope",
                "max_frequency_adjustment",
                "H_residualized_rank_correlation",
                "inherited_C_wordfreq_pearson",
                "inherited_C_wordfreq_spearman",
                "threshold_0_4_exceeded",
            ]:
                self.assertIsNone(stats[key], key)
            self.assertEqual((base / "results/scores.csv").read_bytes(), score_bytes)
            self.assertEqual(
                (base / "results/weight_sensitivity.csv").read_bytes(), weight_bytes
            )
            self.assertTrue(
                all(
                    r["H_frequency_residualized"] == ""
                    for r in read_csv(base / "results/frequency_check.csv")
                )
            )
            self.assertTrue(
                all(
                    r["C_residual"] == r["C_adjusted_norm"] == r["A_adjusted"] == ""
                    for r in read_csv(base / "results/inherited_C_wordfreq_check.csv")
                )
            )


if __name__ == "__main__":
    unittest.main()
