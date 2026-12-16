"""Çevirici ve ortak puanlayıcı sınamaları (PROTOKOL 8.6). Tohumlar: 810–829."""
import numpy as np
import pytest

from karsilastirma.cobweb import Cobweb
from karsilastirma.donusum import agactan_sistem, bellege_sigdir, en_kalabalik, etiketli_referans, kesit
from karsilastirma.olcu import (KavramKumesi, dogruluk, etiket_fark, etiket_oran, nra_dizin_bellegi,
                                nra_ogrenme_bellegi)
from nra import metrics as M
from nra.config import Config
from nra.harness import equivalent, query_set
from nra.invariants import check_structural
from nra.system import System
from nra.world import Stream, WorldConfig, make_world, run_stream


@pytest.fixture(scope="module")
def dunya():
    seed = 821
    w = make_world(WorldConfig(n_categories=20), seed=seed)
    recs = [r for _, rs in Stream(w, seed, 800).scenes() for r in rs]
    sch = w.schema
    rows = {r.observation_id: (sch.quantize(r.features, r.known_mask), np.asarray(r.known_mask, dtype=bool))
            for r in recs}
    truth = {r.observation_id: r.true_category for r in recs}
    tree = Cobweb(sch, acuity=0.1, cutoff=0.02)
    for r in recs:
        xq, m = rows[r.observation_id]
        tree.insert(r.observation_id, xq.astype(np.float64), m, r.true_category)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    return w, recs, rows, truth, tree, cfg


def test_cevrilen_grafta_nra_aramasi_tam_aramayla_ayni(dunya):
    w, recs, rows, truth, tree, cfg = dunya
    s, a2c = agactan_sistem(tree, w.schema, cfg, rows)
    assert s.n_concepts() == tree.ozet()["dugum"]
    assert check_structural(s.state, "full", s._probes(8)) == []
    kk = KavramKumesi(s.state)
    for rec in query_set(w, 822, 60, novel_frac=0.2):
        obs = s.observation(rec)
        e = s.exhaustive(obs)
        assert equivalent(s.recognize(obs, count_cost=False), e)
        r = kk.sec(kk.kanit(obs), cfg.params)
        assert r["best"] == e.best and r["known"] == (e.status != "NO_MATCH")
        if r["known"]:
            assert r["reported"] == e.reported and r["rivals"] == list(e.rivals)


def test_hizli_puanlayici_nra_metrics_ile_ayni(dunya):
    w, recs, rows, truth, tree, cfg = dunya
    probes = query_set(w, 823, 120, novel_frac=0.0)
    for keep in (None, en_kalabalik(tree, 15), kesit(tree, 15)):
        s, _ = agactan_sistem(tree, w.schema, cfg, rows, keep)
        mp = M.concept_majority(s.state, truth)
        ref = M.true_accuracy(s, w, probes, mp)
        kk = KavramKumesi(s.state)
        got = dogruluk(kk, w, probes, [s.observation(p) for p in probes], mp, cfg.params)
        assert abs(got["kati"] - ref["acc_exhaustive_strict"]) < 1e-12
        assert abs(got["kati"] - ref["acc_best_strict"]) < 1e-12
        assert abs(got["esnek"] - ref["acc_reported_lenient"]) < 1e-12


def test_yonlendirmesiz_ceviri_ayni_puani_verir(dunya):
    w, recs, rows, truth, tree, cfg = dunya
    probes = query_set(w, 823, 80, novel_frac=0.0)
    out = []
    for yon in (True, False):
        s, _ = agactan_sistem(tree, w.schema, cfg, rows, None, yonlendirme=yon)
        mp = M.concept_majority(s.state, truth)
        out.append(dogruluk(KavramKumesi(s.state), w, probes, [s.observation(p) for p in probes], mp, cfg.params))
    assert out[0] == out[1]


def test_indirme_kurallari(dunya):
    w, recs, rows, truth, tree, cfg = dunya
    byid = {d.id: d for d in tree.nodes()}
    for n in (5, 12, 30):
        keep = en_kalabalik(tree, n)
        assert len(keep) == min(n, len(byid) - 1)
        for i in keep:                                      # atalar da kümede
            p = byid[i].parent
            assert p is tree.root or p.id in keep
        fr = kesit(tree, n)
        assert 1 <= len(fr) <= max(n, len(tree.root.children))
        for i in fr:                                        # kesit: hiçbir üye ötekinin atası değil
            p = byid[i].parent
            while p is not None:
                assert p.id not in fr
                p = p.parent
        for k in (keep, fr):
            s, _ = agactan_sistem(tree, w.schema, cfg, rows, k, yonlendirme=False)
            st = s.state
            sahipli = sum(c.exclusive_stats.count for c in st.concepts())
            sahipsiz = sum(1 for a in st.audit.assign if a == st.entry.id)
            assert sahipli + sahipsiz == len(recs)
            for c in st.concepts():                          # tek sayım: aggregate = kendisi + torunlar
                tot = c.exclusive_stats.count + sum(st.concept(d).exclusive_stats.count for d in st.descendants(c.id))
                assert tot == c.aggregate_stats.count
    assert bellege_sigdir(tree, 10 ** 9) is None
    k = bellege_sigdir(tree, 51 * 11)
    assert len(k) == 10


def test_etiketli_referans(dunya):
    w, recs, rows, truth, tree, cfg = dunya
    s, a2c = etiketli_referans(w, cfg, recs, rows)
    gorulen = set(truth.values())
    assert set(a2c) >= gorulen
    for k, cid in a2c.items():
        assert s.state.concept(cid).aggregate_stats.count > 0
        own = sum(1 for v in truth.values() if v == k)
        assert s.state.concept(cid).exclusive_stats.count == own
    mp = M.concept_majority(s.state, truth)
    kimlik = {cid: k for k, cid in a2c.items()}
    probes = query_set(w, 824, 100, novel_frac=0.0)
    obs = [s.observation(p) for p in probes]
    kk = KavramKumesi(s.state)
    a = dogruluk(kk, w, probes, obs, kimlik, cfg.params)
    b = dogruluk(kk, w, probes, obs, mp, cfg.params)
    assert a["kati"] >= b["kati"] - 1e-12                   # kimlik eşlemesi çoğunluk eşlemesinden kötü olamaz


def test_nra_bellek_sayimi_ve_dogruluk_nra_durumunda():
    seed = 825
    w = make_world(WorldConfig(n_categories=20), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="cheap", verify_probes=2)
    s = System(w.schema, cfg)
    truth = {}
    run_stream(s, Stream(w, seed, 1500), lambda rec, r, out: truth.__setitem__(rec.observation_id, rec.true_category))
    bel = nra_ogrenme_bellegi(s.state)
    assert bel["toplam"] == sum(v for k, v in bel.items() if k != "toplam") and bel["ornek_deposu"] > 0
    mr = M.memory_report(s.state)
    assert bel["ornek_deposu"] == mr["pool_items"] * 35
    assert nra_dizin_bellegi(s.state)["kayit"] == mr["routing_records"]
    probes = query_set(w, seed + 7, 100, novel_frac=0.0)
    mp = M.concept_majority(s.state, truth)
    ref = M.true_accuracy(s, w, probes, mp)
    got = dogruluk(KavramKumesi(s.state), w, probes, [s.observation(p) for p in probes], mp, cfg.params)
    assert abs(got["kati"] - ref["acc_exhaustive_strict"]) < 1e-12
    assert abs(got["esnek"] - ref["acc_reported_lenient"]) < 1e-12


def test_etiketler():
    assert etiket_fark([0.10, 0.12, 0.09, 0.11], 0.05)["etiket"] == "NRA daha iyi"
    assert etiket_fark([-0.10, -0.12, -0.09, -0.11], 0.05)["etiket"] == "NRA daha kötü"
    assert etiket_fark([0.01, -0.02, 0.03, 0.00], 0.05)["etiket"] == "eşit"
    assert etiket_fark([0.30, -0.15, 0.25, -0.10], 0.05)["etiket"] == "kararsız"
    assert etiket_fark([-0.2, -0.22, -0.18], 0.10, nra_iyi_yonu=-1)["etiket"] == "NRA daha iyi"
    assert etiket_oran([0.5, 0.55, 0.6])["etiket"] == "NRA daha iyi"
    assert etiket_oran([2.0, 1.8, 2.2])["etiket"] == "NRA daha kötü"
    assert etiket_oran([1.0, 1.1, 0.95])["etiket"] == "eşit"
    assert etiket_oran([0.2, 2.0, 0.3, 0.9])["etiket"] == "kararsız"
