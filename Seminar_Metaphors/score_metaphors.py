"""Score the fixed seminar graphs and explicit edge judgments using Python stdlib."""
import argparse
import csv
import json
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent


def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    if not rows:
        raise ValueError(f'No output records for {path}')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def validate_weights(weights):
    if len(weights) != 3 or any(not math.isfinite(w) or not 0 <= w <= 1 for w in weights):
        raise ValueError('Three finite weights in [0, 1] are required.')
    if not math.isclose(sum(weights), 1.0, rel_tol=0, abs_tol=1e-9):
        raise ValueError('Weights must sum to one.')


def weighted_score(components, weights):
    validate_weights(weights)
    if any(v is None for v in components):
        return None
    return sum(v*w for v, w in zip(components, weights))


def triple(row):
    return row['source'], row['relation'], row['target']


def selected(rows):
    return {triple(r): r for r in rows if r['scope'] == 'selected'}


def evaluate(case, base=BASE):
    source_rows = read_csv(base/case['source_graph'])
    target_rows = read_csv(base/case['target_graph'])
    source = selected(source_rows)
    target = selected(target_rows)
    for rows in [source_rows, target_rows]:
        ids = {r[k] for r in rows for k in ['source', 'target']}
        if not (5 <= len(ids) <= 8 and 4 <= len(rows) <= 8):
            raise ValueError('Graph size violates the seminar limits.')
        if len({triple(r) for r in rows}) != len(rows):
            raise ValueError('Duplicate graph edges.')
    source_ids = {n for edge in source for n in (edge[0], edge[2])}
    target_ids = {n for edge in target for n in (edge[0], edge[2])}
    mappings = read_csv(base/case['mapping'])
    node_map = {}
    for row in mappings:
        s, t = row['source_node'], row['target_node']
        if s in node_map or s not in source_ids or t not in target_ids:
            raise ValueError(f'Invalid or duplicate node mapping: {s} -> {t}')
        if not row['rationale'] or int(row['confidence']) not in {1, 2, 3}:
            raise ValueError('Mapping needs a rationale and confidence 1–3.')
        node_map[s] = t

    tests = read_csv(base/case['edge_tests'])
    if len(tests) != len(source) or {triple(r) for r in tests} != set(source):
        raise ValueError('Every selected source edge needs exactly one judgment.')
    preserved = conflicts = tested = 0
    covered = set()
    conflicting_targets = set()
    audit = []
    for row in tests:
        edge = triple(row)
        mapped = node_map.get(edge[0]), node_map.get(edge[2])
        testable = None not in mapped
        status = row['status']
        if not row['rationale'].strip():
            raise ValueError('Every edge judgment needs a rationale.')
        target_edge = row['target_source'], row['target_relation'], row['target_target']
        if status in {'preserved', 'conflicting'}:
            if not testable or target_edge not in target:
                raise ValueError('A relation test must reference an existing selected target edge.')
            endpoints = target_edge[0], target_edge[2]
            if status == 'preserved':
                if endpoints != mapped:
                    raise ValueError('Preserved edge violates the node mapping or direction.')
                preserved += 1
                covered.add(target_edge)
            else:
                if row['conflict_type'] == 'direction_reversal':
                    if endpoints != mapped[::-1] or mapped[0] == mapped[1]:
                        raise ValueError('Direction conflict must reverse mapped endpoints.')
                elif row['conflict_type'] == 'polarity_reversal':
                    if endpoints != mapped:
                        raise ValueError('Polarity conflict must preserve mapped roles.')
                else:
                    raise ValueError('Specify a supported conflict type.')
                conflicts += 1
                conflicting_targets.add(target_edge)
        elif status == 'omitted':
            if testable or any(target_edge):
                raise ValueError('Omitted / no-map requires an unmapped endpoint and no target edge.')
        elif status == 'uncovered':
            if not testable or any(target_edge):
                raise ValueError('Uncovered requires mapped endpoints but no accepted target counterpart.')
        else:
            raise ValueError(f'Unknown edge status: {status}')
        tested += testable
        audit.append(dict(case_id=case['id'], **row,
                          mapped_source=mapped[0] or '', mapped_target=mapped[1] or '',
                          tested_for_nc=testable))

    def label_set(rows):
        return {' '.join(r[f'{k}_label'].casefold().split())
                for r in rows if r['scope'] == 'selected' for k in ['source', 'target']}
    source_labels, target_labels = label_set(source_rows), label_set(target_rows)
    intersection, union = len(source_labels & target_labels), len(source_labels | target_labels)
    matched_nodes = len(set(node_map.values()))
    score = dict(case_id=case['id'], title=case['title'], case_type=case['case_type'],
        preserved_source_edges=preserved, selected_source_edges=len(source),
        covered_target_edges=len(covered), target_edges_in_scope=len(target),
        nonconflicting_tests=tested-conflicts, tested_correspondences=tested,
        conflicts=conflicts, P=ratio(preserved,len(source)), Cov=ratio(len(covered),len(target)),
        NC=ratio(tested-conflicts,tested), matched_target_nodes=matched_nodes,
        target_nodes_in_scope=len(target_ids), node_coverage_baseline=ratio(matched_nodes,len(target_ids)),
        label_intersection=intersection, label_union=union, label_jaccard=ratio(intersection,union))
    target_audit = [dict(case_id=case['id'], source=e[0], relation=e[1], target=e[2],
        status='covered' if e in covered else 'conflicting' if e in conflicting_targets else 'extended',
        preserved_source_count=sum(r['status']=='preserved' and
            (r['target_source'],r['target_relation'],r['target_target'])==e
            for r in tests),
        conflicting_source_count=sum(r['status']=='conflicting' and
            (r['target_source'],r['target_relation'],r['target_target'])==e for r in tests),
        rationale=('Explained by a preserved source relation.' if e in covered else
                   'Referenced by an explicitly conflicting source correspondence.' if e in conflicting_targets else
                   'No preserved selected source relation explains this target edge. This is not a conflict.'))
        for e in target]
    return score, audit, target_audit


def run(base=BASE, output=None, custom_weights=None):
    config = json.loads((base/'cases.json').read_text())
    profiles = read_csv(base/'weights.csv')
    if custom_weights is not None:
        profiles.append(dict(profile='custom', alpha=custom_weights[0], beta=custom_weights[1], gamma=custom_weights[2]))
    for p in profiles:
        validate_weights(tuple(float(p[k]) for k in ['alpha','beta','gamma']))
    scores, audits, targets, sensitivity = [], [], [], []
    for case in config['cases']:
        score, audit, target = evaluate(case,base)
        scores.append(score); audits.extend(audit); targets.extend(target)
        for profile in profiles:
            weights = tuple(float(profile[k]) for k in ['alpha','beta','gamma'])
            sensitivity.append(dict(case_id=case['id'], profile=profile['profile'],
                alpha=weights[0], beta=weights[1], gamma=weights[2],
                H=weighted_score([score[k] for k in ['P','Cov','NC']],weights)))
    output = Path(output) if output else base/'results'
    for name,rows in [('scores',scores),('edge_evaluation',audits),('target_coverage',targets),('weight_sensitivity',sensitivity)]:
        write_csv(output/f'{name}.csv',rows)
    (output/'results.json').write_text(json.dumps(dict(scores=scores,sensitivity=sensitivity,
        edge_evaluation=audits,target_coverage=targets),ensure_ascii=False,indent=2)+'\n')
    for r in scores:
        display_profile='custom' if custom_weights is not None else 'balanced'
        h=next(v['H'] for v in sensitivity if v['case_id']==r['case_id'] and v['profile']==display_profile)
        fmt=lambda v: 'undefined' if v is None else f'{v:.3f}'
        print(f"{r['case_id']}: P={fmt(r['P'])}, Cov={fmt(r['Cov'])}, NC={fmt(r['NC'])}, H({display_profile})={fmt(h)}")
    return scores,sensitivity


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--weights',nargs=3,type=float,metavar=('ALPHA','BETA','GAMMA'))
    parser.add_argument('--output-dir',type=Path)
    args=parser.parse_args()
    run(output=args.output_dir,custom_weights=args.weights)
