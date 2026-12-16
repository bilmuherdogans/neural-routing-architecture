"""Hiyerarşileri NRA biçimli grafa çevirme ve COBWEB ağacını indirme (PROTOKOL 4.2, 5.3, 5.4).

Çevrilen graf NRA'nın kendi ölçüm kodundan geçer; böylece her yöntem aynı puanlayıcıyla
puanlanır (şartname 7.5).
"""
from __future__ import annotations

import numpy as np

from . import KOK  # noqa: F401  (sys.path ayarı)

from nra.messages import Cost
from nra.model import prior_from_predictive
from nra.stats import SuffStats
from nra.structure import new_concept, place_in_routing
from nra.system import System


def stats_from_arrays(count, n, s1, s2) -> SuffStats:
    s = SuffStats(len(n))
    s.n = np.rint(n).astype(np.int64)
    s.s1 = np.rint(s1).astype(np.int64)
    s.s2 = np.rint(s2).astype(np.int64)
    s.count = int(count)
    return s


def hiyerarsiden_sistem(schema, cfg, dugumler: list, arka_plan: SuffStats, satirlar: list,
                        yonlendirme: bool = True):
    """Herhangi bir hiyerarşiyi NRA biçimli grafa çevirir.

    dugumler : [(anahtar, ebeveyn_anahtar | None, exclusive, aggregate)], ebeveyn çocuktan önce.
    arka_plan: bütün karşılaşmaların istatistiği (p_0).
    satirlar : [(obs_id, xq, mask, sahip_anahtar | None)] — puanlama kaydı (modelin dışında).
    yonlendirme=False: yönlendirme tabloları ve zarflar kurulmaz (yalnızca tam aramayla puanlama
    için; NRA'nın araması böyle bir grafta çalışmaz).

    Öngörü dağılımı NRA'daki gibidir: aggregate_stats + ebeveynin öngörüsünden κ ağırlıklı doğum
    önseli; en üstteki kavramların önseli arka plandır.
    """
    sysm = System(schema, cfg)
    st = sysm.state
    st.background.stats = arka_plan.copy()
    st.background._pred = None
    a2c: dict = {}
    derinlik: dict = {}
    for anahtar, ebeveyn, exc, agg in dugumler:
        cid = st.ids.new_concept_id("donusum")
        st.ids.activate(cid, f"dugum={anahtar}")
        if ebeveyn is None:
            pred = st.background.predictive(schema)
            parents = []
            derinlik[anahtar] = 0
        else:
            pred = st.predictive(st.concept(a2c[ebeveyn]))
            parents = [a2c[ebeveyn]]
            derinlik[anahtar] = derinlik[ebeveyn] + 1
        node = new_concept(st, cid, prior_from_predictive(pred, cfg.params.kappa, schema.D), parents)
        node.exclusive_stats = exc.copy()
        node.aggregate_stats = agg.copy()
        node._pred = None
        a2c[anahtar] = cid
    for oid, xq, mask, anahtar in satirlar:
        st.audit.append(int(oid), xq, mask, a2c[anahtar] if anahtar is not None else st.entry.id)
    if yonlendirme:
        cost = Cost()
        for anahtar in sorted(derinlik, key=lambda a: -derinlik[a]):
            place_in_routing(st, a2c[anahtar], cost)
    st.seq = len(satirlar)
    st.version += 1
    sysm.since_consolidation = 0
    return sysm, a2c


# ---------------------------------------------------------------------------
# COBWEB ağacı
# ---------------------------------------------------------------------------
def agac_parcalari(tree, rows: dict, keep: set | None = None):
    """COBWEB ağacını (dugumler, satirlar, arka_plan) üçlüsüne çevirir. keep verilirse yalnızca o
    düğümler kavram olur; atılan düğümlerin karşılaşmaları en yakın tutulan ataya geçer, ata yoksa
    sahipsiz kalır."""
    root = tree.root
    order = tree.nodes()
    kept = [d for d in order if d is not root and (keep is None or d.id in keep)]
    kept_ids = {d.id for d in kept}

    def anchor(d):
        while d is not None and d is not root and d.id not in kept_ids:
            d = d.parent
        return None if (d is None or d is root) else d

    D = tree.D
    child_sum: dict = {}
    par: dict = {}
    for d in kept:
        p = anchor(d.parent)
        par[d.id] = p
        if p is not None:
            acc = child_sum.setdefault(p.id, [0, np.zeros(D), np.zeros(D), np.zeros(D)])
            acc[0] += d.count
            acc[1] += d.n
            acc[2] += d.s1
            acc[3] += d.s2
    dug = []
    for d in kept:
        agg = stats_from_arrays(d.count, d.n, d.s1, d.s2)
        cs = child_sum.get(d.id)
        exc = agg if cs is None else stats_from_arrays(d.count - cs[0], d.n - cs[1], d.s1 - cs[2], d.s2 - cs[3])
        p = par[d.id]
        dug.append((d.id, None if p is None else p.id, exc, agg))
    sat = []
    for d in order:
        a = None if d is root else anchor(d)
        for oid in d.owned:
            xq, mask = rows[oid]
            sat.append((oid, xq, mask, None if a is None else a.id))
    bg = stats_from_arrays(root.count, root.n, root.s1, root.s2)
    return dug, sat, bg


def agactan_sistem(tree, schema, cfg, rows: dict, keep: set | None = None, yonlendirme: bool = True):
    dug, sat, bg = agac_parcalari(tree, rows, keep)
    return hiyerarsiden_sistem(schema, cfg, dug, bg, sat, yonlendirme)


def en_kalabalik(tree, n: int) -> set:
    """En kalabalık n düğüm (hiyerarşi korunur). Bir düğüm çocuklarından kalabalık olduğu için
    küme atalarını da içerir; eşitlikte üstteki düğüm önce gelsin diye derinlik de sıralanır."""
    depth = {tree.root.id: 0}
    nodes = []
    for d in tree.nodes():
        if d is tree.root:
            continue
        depth[d.id] = depth[d.parent.id] + 1
        nodes.append(d)
    nodes.sort(key=lambda d: (-d.count, depth[d.id], d.id))
    return {d.id for d in nodes[:max(n, 0)]}


def kesit(tree, n: int) -> set:
    """n düğümlü kesit (düz): kökün çocuklarından başlanır; en kalabalık düğüm çocuklarıyla
    değiştirilir, sayı n'yi aşmayacak biçimde sürdürülür."""
    front = list(tree.root.children)
    while True:
        cand = [d for d in front if d.children and len(front) - 1 + len(d.children) <= n]
        if not cand:
            break
        big = max(cand, key=lambda d: (d.count, -d.id))
        front = [d for d in front if d is not big] + big.children
    return {d.id for d in front}


def bellege_sigdir(tree, max_sayi: float) -> set | None:
    """Ağacın belleği sınırı aşıyorsa sınıra sığan en kalabalık düğümlerin kümesi; aşmıyorsa None."""
    per = 3 * tree.D + 1 + 2
    if tree.bellek() <= max_sayi:
        return None
    n = int(max_sayi // per) - 1          # kök de sayılır
    return en_kalabalik(tree, max(n, 1))


# ---------------------------------------------------------------------------
# Etiketli referans (PROTOKOL 5.4)
# ---------------------------------------------------------------------------
def etiketli_referans(world, cfg, recs: list, rows: dict, yonlendirme: bool = False):
    """Aynı akış; her karşılaşma gerçek kategorisine yazılır, gerçek hiyerarşi kullanılır.
    Akışta (kendisi ya da torunları) hiç görülmeyen kategorinin kavramı olmaz."""
    sch = world.schema
    own = {k: SuffStats(sch.D) for k in range(world.K)}
    for r in recs:
        xq, mask = rows[r.observation_id]
        own[r.true_category].add(xq, mask)
    sub = {k: own[k].copy() for k in range(world.K)}
    for k in sorted(range(world.K), key=lambda c: -world.depth[c]):
        if world.parent[k] >= 0:
            sub[world.parent[k]].add_stats(sub[k])
    bg = SuffStats(sch.D)
    for k in range(world.K):
        bg.add_stats(own[k])
    dug = [(k, (world.parent[k] if world.parent[k] >= 0 else None), own[k], sub[k])
           for k in world.order if sub[k].count > 0]
    sat = [(r.observation_id, rows[r.observation_id][0], rows[r.observation_id][1], r.true_category) for r in recs]
    return hiyerarsiden_sistem(sch, cfg, dug, bg, sat, yonlendirme)
