"""Read-only architecture investigation; all outputs stay in this directory.

No webcam state is loaded. Natural runs and deliberately constructed fixtures
are labelled separately. Run from apps/webcam-demo: python article/nra-150-questions/trace_scenarios.py
"""
from pathlib import Path
import copy
import dataclasses
import hashlib
import json
import pickle
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent.parent
ROOT = DEMO.parent.parent
sys.path[:0] = [str(DEMO), str(ROOT / 'src')]
from core import DEMO_PARAMS, DEMO_IMPL
from eye_core import GozBrain
from nra import Config
from nra.system import System
from nra.schema import FeatureSchema, EncounterRecord
from nra.structure import new_concept, place_in_routing, update_set
from nra.learning import apply_stats, close_scene
from nra.model import prior_from_predictive, ObsView
from nra.messages import Cost
from nra.indexing import propagate_envelopes
from nra.invariants import check_structural
from nra import candidates, merge
from nra.memory import UnresolvedItem, PoolItem

CFG = Config(seed=1).with_params(**DEMO_PARAMS).with_impl(**DEMO_IMPL)
SCHEMA = FeatureSchema.make(8, 0)
RESULTS = {}


def clean(x):
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, np.generic):
        return x.item()
    if dataclasses.is_dataclass(x):
        return clean(dataclasses.asdict(x))
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)):
        return [clean(v) for v in x]
    if isinstance(x, float) and not np.isfinite(x):
        return str(x)
    return x


def stats(s):
    return {k: clean(getattr(s, k)) for k in ('count', 'n', 's1', 's2')}


def snapshot(s):
    st = s.state
    return {
        'version': st.version, 'seq': st.seq, 'entry': st.entry.id,
        'background': stats(st.background.stats), 'N_scenes': st.background.N_scenes,
        'entry_routes': st.entry.routing_table.ids[:],
        'pool': [i.observation_id for i in st.entry.pool.items],
        'unresolved': list(st.entry.unresolved.items),
        'shortcuts': {k: vars(v) if hasattr(v, '__dict__') else [v.trials, v.successes]
                      for k, v in st.entry.shortcuts.items()},
        'nodes': {c.id: {'exclusive': stats(c.exclusive_stats), 'aggregate': stats(c.aggregate_stats),
            'parents': list(c.semantic_parents), 'children': list(c.semantic_children),
            'routing': c.routing_table.ids[:], 'scene_count': c.scene_count,
            'aggregate_scene_count': c.aggregate_scene_count,
            'assoc': {k: [v.trials, v.successes] for k, v in c.association_out.items()},
            'spec': {k: [v.trials, v.successes] for k, v in c.spec_out.items()}}
            for c in st.concepts()},
        'indexes': {i.id: i.routing_table.ids[:] for i in st.indexes()},
        'candidates': {k: {'host': v.host, 'N': v.N, 'G': v.G,
                           'members': [i.observation_id for i in v.members]}
                       for k, v in st.candidates.items()},
        'assignments': dict(zip(st.audit.obs[:st.audit.n].tolist(), st.audit.assign)),
        'redirect': dict(st.ids.redirect),
    }


def result(r):
    return {k: clean(getattr(r, k)) for k in (
        'status', 'best', 'reported', 'canonical_owner', 'evidence_score', 'rivals',
        'Q', 'M', 'evidences', 'execution_path', 'unopened', 'pruned', 'shortcut_uses', 'attempts', 'cost')}


def record(s, x, oid=None, scene=1):
    if oid is None:
        oid = s.state.audit.n + 1
    x = np.round(np.asarray(x, dtype=float) / s.schema.resolution) * s.schema.resolution
    return EncounterRecord(oid, oid, scene, float(oid), x, np.ones(s.schema.D, bool))


def calls(fn):
    events = []
    def profile(frame, event, arg):
        p = Path(frame.f_code.co_filename)
        if event == 'call' and (p.parent == ROOT / 'src' / 'nra' or p.name in ('core.py', 'eye_core.py', 'visual_memory.py')):
            events.append(f'{p.name}:{frame.f_code.co_qualname}')
    sys.setprofile(profile)
    try:
        value = fn()
    finally:
        sys.setprofile(None)
    return value, events


def learn_trace(s, x, scene, key, mode='natural'):
    before = snapshot(s)
    rec = record(s, x, scene=scene)
    (r, out), seq = calls(lambda: s.observe(rec))
    data = {'mode': mode, 'input': clean(rec), 'before': before, 'after': snapshot(s),
            'result': result(r), 'learning': clean(out), 'calls': seq}
    RESULTS[str(key)] = data
    return data


def owned(s, owner, x, scene=1):
    st = s.state
    ob = s.observation(record(s, x, scene=scene))
    apply_stats(st, sorted(update_set(st, owner)), owner, ob.xq, ob.mask)
    st.background.update(ob.xq, ob.mask)
    st.audit.append(ob.observation_id, ob.xq, ob.mask, owner)
    st.seq += 1
    return ob


def fixture(edges, centers, n=24):
    s = System(SCHEMA, CFG)
    s.structural_enabled = False
    st = s.state
    names = {}
    pred = st.background.predictive(s.schema)
    for name, parents in edges.items():
        cid = st.ids.new_concept_id(name)
        st.ids.activate(cid)
        new_concept(st, cid, prior_from_predictive(pred, .05, 8), [names[p] for p in parents])
        names[name] = cid
    rng = np.random.default_rng(33)
    for name, center in centers.items():
        for j in range(n):
            owned(s, names[name], np.full(8, center) + rng.normal(0, .08, 8), scene=j+1)
    for cid in reversed(list(names.values())):
        place_in_routing(st, cid, Cost())
    return s, names


def main():
    s = System(SCHEMA, CFG)
    rng = np.random.default_rng(7)
    a = np.full(8, -3.)
    b = np.full(8, 3.)
    learn_trace(s, a, 1, 135)
    learn_trace(s, a, 1, 136)
    s.close_scene(1)
    stream = []
    first = None
    first_pre_state = None
    for i in range(2, 162):
        x = (a if i % 2 == 0 else b) + rng.normal(0, .1, 8)
        before = snapshot(s)
        candidate_pre_state = copy.deepcopy(s) if first is None else None
        (r, out), seq = calls(lambda: s.observe(record(s, x, scene=i)))
        stream.append({'obs': i+1, 'zone': out.zone, 'best': r.best,
                       'candidates': snapshot(s)['candidates'],
                       'concepts': list(s.state.nodes)})
        if first is None and s.n_concepts():
            first_pre_state = candidate_pre_state
            first = {'mode': 'natural', 'before': before, 'after': snapshot(s),
                     'result': result(r), 'calls': seq, 'decisions': copy.deepcopy(s.state.decisions)}
        s.close_scene(i)
    RESULTS['137'] = first
    RESULTS['training_stream'] = stream
    assert first is not None, 'Natural birth not observed'
    s.structural_enabled = False
    for key, x in ((138, a+.45), (139, np.full(8, 14.))):
        learn_trace(copy.deepcopy(s), x, 200, key)
    assoc = copy.deepcopy(s)
    ra, oa = assoc.observe(record(assoc, a, scene=201))
    rb, ob = assoc.observe(record(assoc, b, scene=201))
    before = snapshot(assoc)
    _, seq = calls(lambda: assoc.close_scene(201))
    RESULTS['140'] = {'mode': 'natural', 'owners': [oa.canonical_owner, ob.canonical_owner],
                      'before': before, 'after': snapshot(assoc), 'calls': seq}
    obs = s.observation(record(s, a+.08, oid=-1))
    before = snapshot(s)
    r, seq = calls(lambda: s.recognize(obs))
    RESULTS['141'] = {'mode': 'synthetic_view_change', 'input': clean(obs), 'result': result(r), 'calls': seq,
                      'before': before, 'after': snapshot(s)}

    GozBrain.thumb_store = None
    wrong, right = GozBrain(8, 'synthetic-fixture', 1), GozBrain(8, 'synthetic-fixture', 1)
    emb = np.zeros(2048, dtype=np.float32)
    emb[0] = 1
    for k in range(3):
        w, seq = calls(lambda: wrong.observe_image(a, emb, name='kitap'))
        correct = right.observe_image(a, emb, name='telefon')
    RESULTS['142'] = {'mode': 'synthetic_embedding_not_camera', 'wrong_response': w,
                      'right_response': correct, 'nra_states_equal': snapshot(wrong.system) == snapshot(right.system),
                      'wrong_nra_names': wrong.names, 'objects': wrong.visual_memory.status(),
                      'calls': seq, 'after': snapshot(wrong.system)}

    m, names = fixture({'A': [], 'B': []}, {'A': 3., 'B': 3.})
    A, B = names.values()
    m.state.entry.rival_pairs[(A, B)] = 5
    merge.propose_merges(m.state, Cost())
    assert (A, B) in m.state.merge_trials
    for i in range(12):
        obs = m.observation(record(m, np.full(8, 3.), oid=1000+i, scene=400+i))
        ov = ObsView(m.schema, obs.x, obs.xq, obs.mask)
        owner = A if i % 2 == 0 else B
        merge.observe_merges(m.state, ov, obs.xq, obs.mask, obs.observation_id, obs.scene_id, [owner], Cost())
        merge.merge_scene_closed(m.state, obs.scene_id, [owner])
    tr = m.state.merge_trials[(A, B)]
    decision = merge.decide_merges(m.state)
    assert (A, B) in decision[0], (tr.Gv, tr.Gc, decision)
    before = snapshot(m)
    evidence = {'Nv': tr.Nv, 'Nc': tr.Nc, 'Gv': tr.Gv, 'Gc': tr.Gc}
    def apply(st):
        st.merge_trials.pop((A, B))
        return merge.apply_merge(st, A, B, Cost(), lambda c, why: candidates.retire(st, c, Cost(), why))
    survivor, seq = calls(lambda: m.transaction('documented merge fixture', apply))
    RESULTS['143'] = {'mode': 'constructed_fixture; rival=5 and shadow update sets supplied explicitly',
                      'evidence': evidence, 'decision': decision, 'survivor': survivor,
                      'before': before, 'after': snapshot(m), 'calls': seq}

    child, names = fixture({'P': []}, {'P': 0.})
    P = names['P']
    st = child.state
    # Fixed pool under P; proposal selection still runs its real gain/cluster filters.
    for i in range(12):
        ob = owned(child, P, np.full(8, -3 if i < 6 else 3.), scene=500+i)
        st.concept(P).active_sample.add(PoolItem(ob.observation_id, ob.encounter_id, ob.scene_id, ob.xq, ob.mask),
                                      child.rng_reservoir, st.loss)
    propagate_envelopes(st, [P], Cost())
    ids = candidates.propose_candidates(st, P, child.rng_cluster, Cost())
    assert ids, 'Child candidate not proposed'
    cid = ids[0]
    cand = st.candidates[cid]
    target = cand.members[0].xq * child.schema.resolution
    # These observations are explicit eligible owner inputs, not a full stream.
    for i in range(80):
        ob = child.observation(record(child, target, oid=2000+i))
        cand.observe(ObsView(child.schema, ob.x, ob.xq, ob.mask), ob.xq, ob.mask, ob.observation_id)
        if cand.N >= CFG.params.n_min and cand.G > CFG.params.delta_split:
            break
    assert cid in candidates.decide_candidates(st)[0], (cand.N, cand.G)
    before = snapshot(child)
    def birth(t):
        return candidates.activate(t, t.candidates.pop(cid), Cost())
    _, seq = calls(lambda: child.transaction('documented child fixture', birth))
    RESULTS['144'] = {'mode': 'constructed pool and prospective eligible observations',
                      'before': before, 'after': snapshot(child), 'calls': seq, 'child': cid, 'parent': P}

    unresolved = copy.deepcopy(first_pre_state)
    st = unresolved.state
    ob = unresolved.observation(record(unresolved, a, scene=600))
    # Explicit retained-record fixture, inserted before the first natural birth.
    st.background.update(ob.xq, ob.mask)
    st.audit.append(ob.observation_id, ob.xq, ob.mask, st.entry.id)
    st.seq += 1
    st.entry.unresolved.add(UnresolvedItem(ob.observation_id, ob.encounter_id, ob.scene_id, ob.timestamp,
        ob.xq, ob.mask, ob.x, st.entry.id, st.seq, 'partial_below_T'), st.loss)
    before = snapshot(unresolved)
    (r, outcome), seq = calls(lambda: unresolved.observe(record(unresolved, a, scene=601)))
    assert st.entry.id == before['assignments'][ob.observation_id]
    assert unresolved.state.audit.assign[unresolved.state.audit.row[ob.observation_id]] != st.entry.id
    RESULTS['145'] = {'mode': 'constructed retained unresolved record in real pre-birth state; real observe/birth/audit',
                      'retained_obs': ob.observation_id, 'result': result(r),
                      'decisions': copy.deepcopy(unresolved.state.decisions),
                      'before': before, 'after': snapshot(unresolved), 'calls': seq}

    dag, ids = fixture({'R': [], 'A': ['R'], 'B': ['R'], 'C': ['A', 'B']},
                       {'R': -7., 'A': -3., 'B': 8., 'C': 3.})
    data = learn_trace(dag, np.full(8, 3.), 700, 146, 'constructed multi-parent graph; real System.observe')
    assert data['learning']['canonical_owner'] == ids['C'], data['result']
    limited = copy.deepcopy(dag)
    limited.cfg = limited.cfg.budgeted(1, 1)
    limited.state.cfg = limited.cfg
    ob = limited.observation(record(limited, np.full(8, 3.), oid=-1))
    before = snapshot(limited)
    r, seq = calls(lambda: limited.recognize(ob))
    RESULTS['147'] = {'mode': 'constructed graph; budget=budget_max=1', 'result': result(r), 'calls': seq,
                      'before': before, 'after': snapshot(limited)}
    assert r.status == 'PARTIAL_BUDGET'
    short = copy.deepcopy(dag)
    ob = short.observation(record(short, np.full(8, 3.), oid=-1))
    normal, normal_calls = calls(lambda: short.recognize(ob))
    short.state.entry.hit_tracker[ids['C']] = 5
    short.maintain_shortcuts()
    quick, seq = calls(lambda: short.recognize(ob))
    RESULTS['148'] = {'mode': 'constructed graph; hit_tracker=5 supplied', 'normal': result(normal),
                      'shortcut': result(quick), 'after': snapshot(short), 'calls': seq,
                      'normal_calls': normal_calls}
    assert normal.best == quick.best

    path = HERE / 'isolated_state.pkl'
    wrong.save(str(path))
    restored, seq = calls(lambda: GozBrain.load(str(path)))
    RESULTS['149'] = {'mode': 'isolated synthetic GozBrain snapshot', 'file': path.name,
        'same_nra_state': snapshot(wrong.system) == snapshot(restored.system),
        'result': restored.recognize_image(a, emb), 'nodes': list(restored.system.state.nodes), 'calls': seq}
    # Also persist the learned raw core to prove nonempty graph serialization.
    core_path = HERE / 'isolated_core.pkl'
    core_path.write_bytes(pickle.dumps(s))
    loaded = pickle.loads(core_path.read_bytes())
    RESULTS['149']['learned_core_nodes'] = list(loaded.state.nodes)
    RESULTS['149']['learned_core_equal'] = snapshot(s) == snapshot(loaded)
    query, seq = calls(lambda: loaded.recognize(loaded.observation(record(loaded, a, oid=-1))))
    RESULTS['150'] = {'mode': 'numeric core only', 'learned': snapshot(s), 'calls': seq,
                      'query': result(query),
                      'structural_errors': check_structural(loaded.state, 'full')}
    assert not RESULTS['150']['structural_errors']
    for label, instance in [('merge', m), ('child', child), ('dag', dag), ('unresolved', unresolved)]:
        errors = check_structural(instance.state, 'full')
        assert not errors, (label, errors)
    sources = list((ROOT/'src'/'nra').glob('*.py')) + [DEMO/p for p in ('core.py','eye.py','eye_core.py','eye_server.py','eye.html','visual_memory.py')]
    manifest = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    output = {'configuration': clean(CFG), 'sources_sha256': manifest, 'scenarios': clean(RESULTS)}
    (HERE/'scenario_traces.json').write_text(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    summary = {k: {'mode': v.get('mode'), 'result': v.get('result'), 'evidence': v.get('evidence')}
               for k,v in RESULTS.items() if k.isdigit()}
    (HERE/'trace_summary.json').write_text(json.dumps(clean(summary), ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'scenarios': len(summary), 'first_birth': first['after']['seq'],
                      'concepts': list(s.state.nodes), 'output': str(HERE/'scenario_traces.json')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
