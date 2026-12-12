"""Checks for scoring edge cases and the seminar controls."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from score_metaphors import BASE, evaluate, ratio, read_csv, validate_weights, weighted_score, write_csv


class ScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases=json.loads((BASE/'cases.json').read_text())['cases']

    def test_bad_roles_change_graph_score_but_not_node_coverage(self):
        good=evaluate(self.cases[0])[0]
        bad,_,targets=evaluate(self.cases[3])
        self.assertEqual(good['node_coverage_baseline'],bad['node_coverage_baseline'])
        self.assertEqual(bad['conflicts'],1)
        self.assertEqual(sum(r['status']=='conflicting' for r in targets),1)
        self.assertLess(weighted_score([bad[k] for k in ['P','Cov','NC']],(.4,.3,.3)),
                        weighted_score([good[k] for k in ['P','Cov','NC']],(.4,.3,.3)))

    def test_literal_high_alignment_is_not_metaphor_identification(self):
        self.assertEqual(self.cases[4]['use_type'],'literal')
        literal=evaluate(self.cases[4])[0]
        self.assertEqual(literal['P'],1)
        self.assertEqual(literal['NC'],1)

    def test_target_coverage_counts_unique_edges(self):
        case=copy.deepcopy(self.cases[2])
        tests=read_csv(BASE/case['edge_tests'])
        first=tests[0]
        # Deliberately feed two accepted judgments for the same target edge.
        tests[3].update(status='preserved',target_source=first['target_source'],
                        target_relation=first['target_relation'],target_target=first['target_target'])
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/'tests.csv';write_csv(file,tests);case['edge_tests']=str(file)
            score,_,target=evaluate(case)
        self.assertEqual(score['preserved_source_edges'],3)
        self.assertEqual(score['covered_target_edges'],2)
        self.assertEqual(max(t['preserved_source_count'] for t in target),2)

    def test_direction_error_cannot_be_marked_preserved(self):
        case=copy.deepcopy(self.cases[3]);tests=read_csv(BASE/case['edge_tests'])
        tests[3]['status']='preserved'
        with tempfile.TemporaryDirectory() as d:
            file=Path(d)/'tests.csv';write_csv(file,tests);case['edge_tests']=str(file)
            with self.assertRaisesRegex(ValueError,'direction'):
                evaluate(case)

    def test_zero_test_denominator_stays_undefined(self):
        self.assertIsNone(ratio(0,0))
        self.assertIsNone(weighted_score([0,0,None],(.4,.3,.3)))
        case=copy.deepcopy(self.cases[0]);tests=read_csv(BASE/case['edge_tests'])
        for r in tests:
            r.update(status='omitted',target_source='',target_relation='',target_target='',conflict_type='')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'map.csv').write_text('source_node,target_node,rationale,confidence\n')
            write_csv(p/'tests.csv',tests)
            case.update(mapping=str(p/'map.csv'),edge_tests=str(p/'tests.csv'))
            score=evaluate(case)[0]
        self.assertEqual(score['tested_correspondences'],0)
        self.assertIsNone(score['NC'])

    def test_invalid_weights_and_missing_input(self):
        for weights in [(0,0,0),(-.1,.5,.6),(float('nan'),0,1)]:
            with self.assertRaises(ValueError): validate_weights(weights)
        case=dict(self.cases[0],mapping='does_not_exist.csv')
        with self.assertRaises(FileNotFoundError): evaluate(case)


if __name__=='__main__': unittest.main()
