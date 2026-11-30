"""Independent stdlib regression checks and submission-file integrity."""
import csv
import argparse
import hashlib
import json
import math
import zipfile
from collections import defaultdict, deque
from pathlib import Path

BASE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--write-manifest', action='store_true', help='Record current hashes after numerical checks pass.')
args = parser.parse_args()

def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

node_records = read(BASE / 'data/concepts.csv')
ids = {n['id'] for n in node_records}
offsets = {n['id']: n['wordnet_synset'].split('-')[1] for n in node_records if n['wordnet_synset']}
assert ids - set(offsets) == {'scar'}
context_sources = {r['id']: r for r in read(BASE / 'data/metaphor_sources.csv')}
assert not ids & context_sources.keys()
assert set(context_sources) == {'heaviness_literal', 'flood_literal'}
with zipfile.ZipFile(BASE / 'data/wordnet.zip') as archive:
    noun_data = archive.read('wordnet/data.noun')
assert hashlib.sha256(noun_data).hexdigest() == '489f145e0f68877c0be5bd0eb4117adaaac52f38f6204eb8d85dbe2158b614cc'
direct_parents = {}
first_lemmas = {}
for line in noun_data.decode().splitlines():
    if not line or not line[0].isdigit():
        continue
    fields = line.split('|', 1)[0].split()
    index = 4 + 2 * int(fields[3], 16)
    pointers = fields[index+1:index+1+4*int(fields[index])]
    direct_parents[fields[0]] = {
        offset for kind, offset, pos, _ in zip(
            pointers[::4], pointers[1::4], pointers[2::4], pointers[3::4]
        ) if kind in ('@', '@i') and pos == 'n'
    }
    first_lemmas[fields[0]] = fields[4]
for source in context_sources.values():
    offset = source['wordnet_synset'].split('-')[1]
    assert offset in direct_parents and offset != offsets[source['term']]
assert len(node_records) == len(ids) == 25
assert sum(n['origin'] == 'HA0 Emotion inventory' for n in node_records) == 20
assert len((BASE / 'interpretation.md').read_text().split()) == 300

variants = {
    'baseline': BASE / 'edges.csv',
    'added': BASE / 'results/edges_added.csv',
    'removed': BASE / 'results/edges_removed.csv',
}
metrics = {}
edge_sets = {}

def same(actual, expected):
    if expected is None:
        assert actual == 'NA', actual
    else:
        assert math.isclose(float(actual), expected, abs_tol=1e-12), (actual, expected)

for stage, path in variants.items():
    rows = read(path)
    assert len(rows) == (29 if stage == 'added' else 26)
    edge_sets[stage] = {(r['source'], r['target'], r['type']) for r in rows}
    assert len(rows) == len(edge_sets[stage])
    parents, children = defaultdict(list), defaultdict(list)
    for row in rows:
        assert row['target'] in ids
        assert row['source'] in (context_sources if row['type'] == 'metaphorical_source_for' else ids)
        assert row['provenance'] and row['evidence']
        assert row['annotation_origin'] == ('sourced' if row['provenance'] == 'wordnet' else 'generated')
        if row['type'] == 'is_a':
            if row['provenance'] == 'wordnet':
                path = row['evidence'].split(' > ')
                assert path[0] == offsets[row['source']] and path[-1] == offsets[row['target']]
                assert len(path) - 1 == int(row['wordnet_hops'])
                assert all(parent in direct_parents[child] for parent, child in zip(path, path[1:]))
            else:
                assert (row['source'], row['target'], row['provenance']) == ('psychological_feature', 'scar', 'seed')
                assert row['wordnet_hops'] == '' and row['evidence']
            parents[row['target']].append(row['source'])
            children[row['source']].append(row['target'])

    def root_paths(node, stack=()):
        assert node not in stack, ('cycle', stack, node)
        if node == 'entity':
            return [('entity',)]
        return [p+(node,) for parent in parents[node] for p in root_paths(parent, stack+(node,))]

    paths = {n: root_paths(n) for n in ids}
    desc = {}
    for node in ids:
        seen = set()
        pending = deque(children[node])
        while pending:
            child = pending.popleft()
            if child in seen:
                continue
            seen.add(child)
            pending.extend(children[child])
        desc[node] = len(seen)
    reachable = {n for n in ids if paths[n]}
    D = max(min(len(p)-1 for p in paths[n]) for n in reachable)
    M = max(desc[n] for n in reachable)
    expected = {}
    for n in ids:
        ds = [len(p)-1 for p in paths[n]]
        expected[n] = {
            'depth_min': min(ds) if ds else None, 'depth_max': max(ds) if ds else None,
            'descendants': desc[n], 'root_path_count': len(ds), 'parent_count': len(parents[n]),
            'S_depth': min(ds)/D if ds else None,
            'S_depth_max': max(ds)/D if ds else None,
            'S_breadth': 1-math.log1p(desc[n])/math.log1p(M) if ds else None,
            'normalizer_depth': D, 'normalizer_descendants': M,
        }
    saved = {r['id']: r for r in read(BASE / f'results/specificity_{stage}.csv')}
    assert set(saved) == ids
    for node in ids:
        assert (saved[node]['reachable'] == 'True') == (node in reachable)
        assert set(filter(None, saved[node]['parents'].split('; '))) == set(parents[node])
        for column, value in expected[node].items():
            same(saved[node][column], value)
    metrics[stage] = expected
    print(stage, 'independent verification:', len(reachable), 'reachable; normalizers', D, M)

operations = read(BASE / 'data/perturbations.csv')
adds = {(r['source'], r['target'], r['type']) for r in operations if r['operation'] == 'add'}
removes = {(r['source'], r['target'], r['type']) for r in operations if r['operation'] == 'remove'}
assert len(adds) == len(removes) == 3
assert edge_sets['added'] == edge_sets['baseline'] | adds
assert edge_sets['removed'] == edge_sets['added'] - removes

root = metrics['baseline']['entity']
base_depth = root['normalizer_depth']
base_descendants = root['normalizer_descendants']
comparison_rows = read(BASE / 'perturbation.csv')
assert len(comparison_rows) == 75
assert len({(r['comparison'], r['id']) for r in comparison_rows}) == 75
for row in comparison_rows:
    before_name, after_name = row['comparison'].split(' → ')
    node = row['id']
    a, b = metrics[before_name][node], metrics[after_name][node]
    both = a['S_depth'] is not None and b['S_depth'] is not None
    status = ('connected' if both else 'newly reachable' if b['S_depth'] is not None else 'disconnected' if a['S_depth'] is not None else 'still disconnected')
    assert row['status'] == status
    for metric in ['S_depth', 'S_breadth']:
        same(row[metric+'_before'], a[metric])
        same(row[metric+'_after'], b[metric])
        same(row['delta_'+metric], b[metric]-a[metric] if both else None)
    changed = both and (abs(b['S_depth']-a['S_depth']) > .1+1e-12 or abs(b['S_breadth']-a['S_breadth']) > .1+1e-12)
    assert (row['moved_over_0_1'] == 'True') == changed
    same(row['delta_depth_fixed_scale'], (b['depth_min']-a['depth_min'])/base_depth if both else None)
    same(row['delta_breadth_fixed_scale'], (math.log1p(a['descendants'])-math.log1p(b['descendants']))/math.log1p(base_descendants) if both else None)

assert metrics['baseline']['nausea']['depth_min'] == metrics['baseline']['disgust']['depth_min'] + 1
assert metrics['baseline']['heaviness']['depth_min'] == metrics['baseline']['sadness']['depth_min'] + 1
assert metrics['baseline']['warmth']['depth_min'] == metrics['baseline']['emotion']['depth_min'] + 1
assert metrics['baseline']['scar']['S_depth'] is None
assert metrics['added']['scar']['depth_min'] == metrics['added']['psychological_feature']['depth_min'] + 1
assert metrics['added']['panic']['depth_min'] == 5 and metrics['added']['panic']['depth_max'] == 6
assert math.isclose(metrics['removed']['mood']['S_depth']-metrics['added']['mood']['S_depth'], 2/15)
assert metrics['removed']['mood']['depth_min'] == metrics['added']['mood']['depth_min']
nb = json.loads((BASE / 'HA2_network.ipynb').read_text())
intro = ''.join(nb['cells'][0]['source'])
for person in ['Nikolay Evdokimov', 'Aleksandr Mandrov', 'Ivan Tsarikov', 'Egor Antonov']:
    assert person in intro
code_cells = [c for c in nb['cells'] if c['cell_type'] == 'code']
assert all(c['execution_count'] is not None for c in code_cells)
assert not any(o['output_type'] == 'error' for c in code_cells for o in c['outputs'])
assert sum('image/png' in o.get('data', {}) for c in code_cells for o in c['outputs']) == 3
print('Verified: 25 taxonomy nodes, 2 context sources, 3 additions/3 removals, 75 comparisons, 300 words, 4 team members, 3 plots.')


# Regression cases: exact edits, fixed-root coverage, and association invariance.
assert adds == {('psychological_feature', 'scar', 'is_a'), ('emotion', 'panic', 'is_a'), ('anxiety', 'freeze', 'associated_with')}
assert removes == {('fear', 'panic', 'is_a'), ('feeling', 'emotion', 'is_a'), ('emotion', 'panic', 'is_a')}
assert {n for n, m in metrics['removed'].items() if m['S_depth'] is None} == {'emotion', 'fear', 'anger', 'joy', 'panic', 'rage', 'anxiety', 'resentment', 'warmth'}
association_only = edge_sets['baseline'] | {e for e in adds if e[2] != 'is_a'}
assert {e for e in association_only if e[2] == 'is_a'} == {e for e in edge_sets['baseline'] if e[2] == 'is_a'}
inventory_file = BASE / 'data/HA0_Emotion.csv'
with inventory_file.open(encoding='utf-8-sig', newline='') as stream:
    ha0 = {r['term']: r for r in csv.DictReader(stream, delimiter=';')}
assert len(ha0) == 20
reference = {r['term']: r for r in read(BASE / 'data/ha1_depths.csv')}
assert set(reference) == set(ha0)
results_dir = BASE / 'results'
exported = {r['id']: r for r in read(BASE / 'nodes.csv')}
assert set(exported) == ids
depth_comparison = {r['term']: r for r in read(results_dir / 'depth_comparison.csv')}
assert set(depth_comparison) == set(reference)
for row in node_records:
    if row['id'] in ha0:
        term = row['id']
        for field in ['concept_id', 'wordnet_synset', 'wordnet_mapping', 'definition', 'example_sentence', 'uncertain', 'uncertainty_note']:
            assert row[field] == ha0[term][field] == exported[term][field]
        for field in ['concept_id', 'wordnet_synset']:
            assert row[field] == reference[term][field] == depth_comparison[term][field]
        value = None if reference[term]['S_raw'] == 'NA' else float(reference[term]['S_raw'])
        same(depth_comparison[term]['S_raw'], value)
        if metrics['baseline'][term]['S_depth'] is not None:
            assert value is not None
            same(depth_comparison[term]['WordNet_steps'], value)

for snapshot in (
    BASE.parent / 'HA0_Emotion/HA0_Emotion.csv',
    BASE.parent / 'HA1_Emotion/data/emotion_inventory.csv',
):
    if snapshot.exists():
        assert inventory_file.read_bytes() == snapshot.read_bytes(), snapshot
ha1_results = BASE.parent / 'HA1_Emotion/results.csv'
if ha1_results.exists():
    actual = {r['term']: r for r in read(ha1_results)}
    assert set(actual) == set(reference)
    for term, row in reference.items():
        for field in ('concept_id', 'wordnet_synset', 'S_raw', 'S_norm'):
            assert row[field] == actual[term][field], (term, field)

# Definitions and score rationales must remain distinct and synchronized.
assert ha0['scar']['wordnet_synset'] == '' and ha0['scar']['wordnet_mapping'] == 'unavailable'
assert ha0['scar']['category_parent'] == 'psychological_feature'
assert '04693900' not in ha0['scar']['provenance'] and '04692157' not in ha0['scar']['provenance']
assert reference['scar']['S_raw'] == reference['scar']['S_norm'] == 'NA'
ha1_dir = BASE.parent / 'HA1_Emotion'
if ha1_dir.exists():
    fields = ('concept_id', 'definition', 'example_sentence', 'wordnet_synset', 'wordnet_mapping',
              'category_parent', 'category_parent_synset', 'uncertain', 'uncertainty_note')
    for path in ha1_dir.glob('*.csv'):
        for row in read(path):
            term = row.get('term')
            if term in ha0:
                for field in fields:
                    if field in row:
                        assert row[field] == ha0[term][field], (path.name, term, field)
    review = {r['term']: r for r in read(ha1_dir / 'proprioception_review.csv')}
    extra = {r['concept_id']: r for r in read(ha1_dir / 'data/additional_features.csv')}
    assert set(review) == set(ha0)
    for term, row in review.items():
        source = extra[row['concept_id']]
        assert actual[term]['provenance'] == ha0[term]['provenance']
        assert row['rationale'] == source['proprioception_rationale'] == actual[term]['proprioception_rationale']
        assert int(row['proprioceptive']) == int(source['proprioceptive'])
    for field in ('S_raw', 'S_norm', 'depth_min', 'depth_max', 'descendants', 'A_0.2', 'A_0.5', 'A_0.8'):
        assert actual['scar'][field] == 'NA', field
    assert actual['scar']['root_path'] == '' and actual['scar']['quadrant'] == 'missing'
    for row in read(ha1_dir / 'metaphor_examples.csv'):
        assert row['Written example'] == ha0[row['Term']]['example_sentence']
    assert len((ha1_dir / 'interpretation.md').read_text().split()) == 300
    print('Synchronized: inventory meanings, examples, WordNet mappings and proprioception rationales; emotional scar has no HA1 S.')

coverage_by_scope = {r['scope']: r for r in read(results_dir / 'coverage_summary.csv')}
assert set(coverage_by_scope) == {'all reachable nodes', 'reachable HA0 concepts'}
for scope, candidates in [('all reachable nodes', ids), ('reachable HA0 concepts', ha0)]:
    row = coverage_by_scope[scope]
    reachable = [metrics['baseline'][node] for node in candidates if metrics['baseline'][node]['S_depth'] is not None]
    leaves = sum(m['descendants'] == 0 for m in reachable)
    assert int(row['reachable_nodes']) == len(reachable)
    assert int(row['leaves']) == leaves
    same(row['leaf_fraction'], leaves / len(reachable))
expansion = read(results_dir / 'rage_hyponyms.csv')
assert expansion
assert {r['child_synset'] for r in expansion} == {
    f'wn30-{child}-n' for child, parents in direct_parents.items() if offsets['rage'] in parents
}
for row in expansion:
    assert row['source'] == 'rage' and row['source_synset'] == f"wn30-{offsets['rage']}-n"
    assert row['child_lemma'] == first_lemmas[row['child_synset'].split('-')[1]]
    assert row['relation'] == 'is_a' and row['provenance'] == 'wordnet'

# Notebook hashes cover source cells, excluding execution timing and output metadata.
def file_records():
    records = {}
    for path in sorted(BASE.rglob('*')):
        rel = path.relative_to(BASE)
        if not path.is_file() or path.is_symlink() or any(p.startswith('.') or p == '__pycache__' for p in rel.parts):
            continue
        if rel.as_posix() == 'manifest.json':
            continue
        mode = 'bytes'
        data = path.read_bytes()
        if path.suffix == '.ipynb':
            cells = json.loads(data)['cells']
            source = [{'cell_type': c['cell_type'], 'source': ''.join(c['source'])} for c in cells]
            data = json.dumps(source, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
            mode = 'notebook_source'
        records[rel.as_posix()] = {'mode': mode, 'sha256': hashlib.sha256(data).hexdigest()}
    return records

current = file_records()
manifest_path = BASE / 'manifest.json'
if args.write_manifest:
    manifest_path.write_text(json.dumps({'format': 1, 'files': current}, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
else:
    recorded = json.loads(manifest_path.read_text(encoding='utf-8'))
    assert recorded['format'] == 1
    assert set(recorded['files']) == set(current), 'The submission file list has changed.'
    for name, details in current.items():
        assert recorded['files'][name] == details, f'Changed file: {name}'
print(f'Integrity verified: {len(current)} files; notebook source, all data, outputs and both peer reviews.')
