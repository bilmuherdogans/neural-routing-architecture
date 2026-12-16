"""Öğrenme sırasında fonksiyonel zarf güncellemesi deneyinin (nra/envelope_dyn*.py, rapor 9.2.2)
bağımsız denetimi. Ana oturum tarafından yazıldı.

Bölümler (argv[1]):
  verdict                    : saklanan satırlardan toplamları, "geçti" koşulunu ve geliştirme seçimini
                               kendi koduyla yeniden hesaplar (simülasyon koşmaz)
  repro <S1|S2> <N> <seed>   : job_s1 / job_s2'yi şimdiki kodla yeniden koşar, saklanan satırla farkı sayar
  s1 <N> <seed> [n_enc]      : KENDİ gölgem (P1, P2) ve kendi sayımım; bağımsız kanıtla güvenlik ve kesinlik
  s2 <seed> [n_enc]          : öğrenilen grafta her sürümde bağımsız bölme koşulu, INV-5 ve kesinlik

Bağımsız olan: kavram yoğunlukları ve kanıt (şartname 5.1/5.2'den scipy ile, ham sayaçlardan), bölme içi
üst sınır, ızgara, politika kuralları (rapor 9.2.2'deki tanımdan), mesaj/girdi/bayt sayımı, alt ağ en
yüksek kanıtı. Simülasyondan alınan: dünya, graf kurulumu, üretimin tanıma+öğrenme adımı ve arama
motoru (motorun sayımı daha önce verify_search_arm.py ile ayrıca denetlendi).
"""
import json
import math
import os
import sys
import time

ROOT = __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2))
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(ROOT, "results", "envelope_dyn")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

import numpy as np
from scipy import stats as sps

BOX_FIELDS = ("mu_lo", "mu_hi", "s_lo", "s_hi", "nu_lo", "nu_hi", "q_lo", "q_hi")


def load(name):
    with open(os.path.join(RES, name), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# verdict: saklanan satırlardan yeniden hesap
# ---------------------------------------------------------------------------
def my_totals(r, arm):
    sr, up = r["search"][arm], r["update"][arm]
    msgs = sum(up[f"{c}:msgs"] for c in ("learn", "struct", "refresh"))
    bf = sum(up[f"{c}:bytes_full"] for c in ("learn", "struct", "refresh"))
    bd = sum(up[f"{c}:bytes_delta"] for c in ("learn", "struct", "refresh"))
    return {"hops": sr["hops"] + msgs, "link_full": sr["bytes_link"] + bf, "link_delta": sr["bytes_link"] + bd,
            "msg_full": sr["bytes_msg"] + bf, "msg_delta": sr["bytes_msg"] + bd}


def part_verdict():
    rows = load("test_rows.json")
    frozen = load("frozen_choice.json")
    stored_v = load("test_verdict.json")
    print(f"sinama satiri: {len(rows)}; donmus secim: {frozen['policy']} / {frozen['payload']}; "
          f"dondurma {frozen['frozen_at']}")
    # (0) parça dosyaları toplu dosyayla aynı mı; saklanan toplamlar benim toplamımla aynı mı
    part_diff = tot_diff = 0
    for r in rows:
        p = os.path.join(RES, "rows", f"test_{r['setup']}_{r['N']}_{r['seed']}.json")
        with open(p, encoding="utf-8") as f:
            if json.load(f) != r:
                part_diff += 1
        for arm in ["box"] + r["policies"]:
            t = my_totals(r, arm)
            for k, v in t.items():
                if abs(v - r["totals"][arm][k]) > 1e-6 * max(1.0, abs(v)):
                    tot_diff += 1
    print(f"parca dosyasi != toplu dosya: {part_diff}; saklanan toplam != benim toplamim: {tot_diff}")
    # (i) güvenlik ve kesinlik
    bad = []
    for r in rows:
        tag = f"{r['setup']}/{r['N']}/{r['seed']}"
        for nm in r["policies"]:
            if sum(r["violations"][nm]) or r["exact"][nm][0] != r["exact"][nm][1] or r["audit"][nm]["answer"] \
                    or r["audit"][nm]["decision"]:
                bad.append((tag, nm))
        if sum(r["violations"]["*"]) or r["safety_errors"] or r["probe_errors"] or r["box_arm_vs_production_mismatch"]:
            bad.append((tag, "*"))
        if r["setup"] == "S1" and r["production_pu_counter"] != r["box_diff_pu_messages"]:
            bad.append((tag, "PU sayaci"))          # önceden yazılan koşul yalnızca S1 içindi
        if r["setup"] == "S2" and (r["version_checks"]["errors"] or r["rejected_changes"]):
            bad.append((tag, "surum"))
    pu_s2 = [(r["seed"], r["production_pu_counter"], r["box_diff_pu_messages"]) for r in rows if r["setup"] == "S2"]
    print(f"bilgi - S2'de PROTOTYPE_UPDATE (tohum, uretim sayaci, fark modeli): {pu_s2}; "
          f"toplam {sum(x[1] for x in pu_s2)} / {sum(x[2] for x in pu_s2)}")
    n_cp = sum(len(r["checkpoints"]) for r in rows)
    n_ver = sum(r["version_checks"]["checked"] for r in rows if r["setup"] == "S2")
    n_q = sum(r["exact"]["P2"][1] for r in rows)
    n_enc = sum(r["encounters_measured"] for r in rows)
    print(f"(i) kosulu bozan satir: {len(bad)} {bad[:5]}  | denetim noktasi {n_cp}, surum {n_ver}, "
          f"sorgu {n_q}, olculen karsilasma {n_enc}")
    # (ii) toplam maliyet
    print("\n(ii) S1, karsilasma basina toplam = arama + guncelleme; oran = fonksiyonel / uretim (uretimde ucuz yuk)")
    my_ok = True
    for N in (1000, 10000):
        rs = [r for r in rows if r["setup"] == "S1" and r["N"] == N]
        box = [my_totals(r, "box") for r in rs]
        b_h = np.mean([b["hops"] for b in box])
        b_l = np.mean([min(b["link_full"], b["link_delta"]) for b in box])
        b_m = np.mean([min(b["msg_full"], b["msg_delta"]) for b in box])
        for nm in ("P2", "P1"):
            for pl in ("delta", "full"):
                f = [my_totals(r, nm) for r in rs]
                f_h = np.mean([x["hops"] for x in f])
                f_l = np.mean([x[f"link_{pl}"] for x in f])
                f_m = np.mean([x[f"msg_{pl}"] for x in f])
                wins = [sum(x["hops"] < b["hops"] for x, b in zip(f, box)),
                        sum(x[f"link_{pl}"] < min(b["link_full"], b["link_delta"]) for x, b in zip(f, box)),
                        sum(x[f"msg_{pl}"] < min(b["msg_full"], b["msg_delta"]) for x, b in zip(f, box))]
                ok = f_h < b_h and f_l < b_l and f_m < b_m
                mark = ""
                if nm == frozen["policy"] and pl == frozen["payload"]:
                    my_ok = my_ok and ok
                    mark = "  <-- donmus secim"
                print(f"  N={N:6d} {nm} {pl:5s}: atlama {f_h:8.1f}/{b_h:8.1f} ({f_h / b_h:.3f})  "
                      f"baglanti {f_l / 1e3:7.1f}/{b_l / 1e3:7.1f} kB ({f_l / b_l:.3f})  "
                      f"mesaj {f_m / 1e3:7.1f}/{b_m / 1e3:7.1f} kB ({f_m / b_m:.3f})  "
                      f"tutan tohum {wins}/{len(rs)}  {'TUTUYOR' if ok else 'TUTMUYOR'}{mark}")
    rs = [r for r in rows if r["setup"] == "S2"]
    box = [my_totals(r, "box") for r in rs]
    for nm, pl in (("P2", "delta"), ("P2", "full"), ("P1", "delta")):
        f = [my_totals(r, nm) for r in rs]
        print(f"  S2 (ogrenilen graf) {nm} {pl:5s}: atlama orani "
              f"{np.mean([x['hops'] for x in f]) / np.mean([b['hops'] for b in box]):.3f}  baglanti orani "
              f"{np.mean([x[f'link_{pl}'] for x in f]) / np.mean([min(b['link_full'], b['link_delta']) for b in box]):.3f}  "
              f"mesaj orani "
              f"{np.mean([x[f'msg_{pl}'] for x in f]) / np.mean([min(b['msg_full'], b['msg_delta']) for b in box]):.3f}")
    print(f"\nbenim hukmum: (i) {'tam' if not bad else 'BOZUK'}, (ii) {'tutuyor' if my_ok else 'TUTMUYOR'}  | "
          f"saklanan hukum: passed={stored_v['passed']} (i)={stored_v['i']} (ii)={stored_v['ii_ok']}")
    # güncelleme sıfır sayılsa
    for N in (1000, 10000):
        rs = [r for r in rows if r["setup"] == "S1" and r["N"] == N]
        sb = np.mean([r["search"]["box"]["hops"] for r in rs]), np.mean([r["search"]["box"]["bytes_link"] for r in rs]), \
            np.mean([r["search"]["box"]["bytes_msg"] for r in rs])
        f = [my_totals(r, "P2") for r in rs]
        print(f"  uretimin guncellemesi sifir sayilsa N={N}: atlama {np.mean([x['hops'] for x in f]):.0f} < {sb[0]:.0f}, "
              f"baglanti {np.mean([x['link_delta'] for x in f]) / 1e3:.1f} < {sb[1] / 1e3:.1f} kB, "
              f"mesaj {np.mean([x['msg_delta'] for x in f]) / 1e3:.1f} < {sb[2] / 1e3:.1f} kB")
    # bayt modeline duyarlılık: arama mesajları s katına, fonksiyonel güncelleme u katına çıksa başabaş nerede?
    print("\nbayt modeline duyarlilik (P2, fark yuku): basabas carpanlari")
    for N in (1000, 10000):
        rs = [r for r in rows if r["setup"] == "S1" and r["N"] == N]
        for key, lab in (("bytes_link", "baglanti"), ("bytes_msg", "mesaj")):
            sb = np.mean([r["search"]["box"][key] for r in rs])
            sf = np.mean([r["search"]["P2"][key] for r in rs])
            ub = np.mean([min(r["update"]["box"]["bytes_full"], r["update"]["box"]["bytes_delta"]) for r in rs])
            uf = np.mean([r["update"]["P2"]["bytes_delta"] for r in rs])
            s_be = (uf - ub) / (sb - sf)            # arama mesajları bu çarpanın altına inerse kazanç biter
            u_be = (sb + ub - sf) / uf              # güncelleme baytı bu çarpanı aşarsa kazanç biter
            print(f"  N={N:6d} {lab:8s}: arama {sf / 1e3:6.1f} / {sb / 1e3:6.1f} kB, guncelleme {uf / 1e3:5.1f} / {ub / 1e3:4.1f} kB"
                  f"  -> arama mesaji carpani < {s_be:.2f} ya da guncelleme carpani > {u_be:.2f} olursa kazanc biter")
    # geliştirme: seçim kuralını yeniden uygula
    dev = load("dev_rows.json")
    names = dev[0]["policies"]
    print(f"\ngelistirme satiri: {len(dev)}; tohumlar {sorted({r['seed'] for r in dev})}; adaylar {names}")
    unsafe = set()
    for r in dev:
        for nm in names:
            if sum(r["violations"][nm]) or sum(r["violations"]["*"]) or r["exact"][nm][0] != r["exact"][nm][1] \
                    or r["audit"][nm]["answer"] or r["audit"][nm]["decision"]:
                unsafe.add(nm)
    V = {N: {nm: np.mean([r["search"][nm]["V_total"] for r in dev if r["setup"] == "S1" and r["N"] == N])
             for nm in names} for N in (1000, 10000)}
    slow = {nm for nm in names if any(V[N][nm] > 1.10 * V[N]["P1"] for N in V)}
    cands = []
    for nm in names:
        for pl in ("full", "delta"):
            ent = {"nm": nm, "pl": pl, "out": nm in unsafe or nm in slow}
            for N in (1000, 10000):
                rs = [r for r in dev if r["setup"] == "S1" and r["N"] == N]
                ent[f"link{N}"] = np.mean([my_totals(r, nm)[f"link_{pl}"] for r in rs])
                ent[f"msg{N}"] = np.mean([my_totals(r, nm)[f"msg_{pl}"] for r in rs])
            cands.append(ent)
    alive = [c for c in cands if not c["out"]]
    pick = min(alive, key=lambda c: (c["link10000"], c["link1000"]))
    alt_msg = min(alive, key=lambda c: (c["msg10000"], c["msg1000"]))
    alt_small = min(alive, key=lambda c: (c["link1000"], c["link10000"]))
    print(f"guvensiz: {sorted(unsafe)}; ziyaret > %110: {sorted(slow)}")
    print(f"kural (10.000 kavramda toplam baglanti bayti): {pick['nm']} / {pick['pl']}  "
          f"(saklanan: {frozen['policy']} / {frozen['payload']})")
    print(f"baska okuma - 10.000 kavramda mesaj bayti: {alt_msg['nm']} / {alt_msg['pl']};  "
          f"1.000 kavramda baglanti bayti: {alt_small['nm']} / {alt_small['pl']}")


# ---------------------------------------------------------------------------
# repro: saklanan satırı yeniden üret
# ---------------------------------------------------------------------------
def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if "seconds" not in k}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append((path + "/" + k, "eksik"))
            else:
                diff(a[k], b[k], path + "/" + k, out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((path, f"uzunluk {len(a)} != {len(b)}"))
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                diff(x, y, f"{path}[{i}]", out)
    elif a != b:
        out.append((path, f"{a!r} != {b!r}"))


def part_repro(setup, N, seed):
    from nra.envelope_dyn_exp import job_s1, job_s2
    phase = "dev" if seed < 2000 else "test"
    stored_all = load("dev_rows.json" if phase == "dev" else "test_rows.json")
    stored = [r for r in stored_all if r["setup"] == setup and r["N"] == N and r["seed"] == seed][0]
    names = stored["policies"]
    t0 = time.time()
    row = job_s1(N, seed, names, phase) if setup == "S1" else job_s2(seed, names, phase)
    row = json.loads(json.dumps(row, ensure_ascii=False))
    d = []
    diff(strip(row), strip(stored), "", d)
    out = {"setup": setup, "N": N, "seed": seed, "phase": phase, "policies": names, "differences": len(d),
           "examples": d[:8], "seconds": round(time.time() - t0, 1)}
    print(json.dumps(out, ensure_ascii=False))
    with open(os.path.join(HERE, f"out_envdyn_repro_{setup}_{N}_{seed}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)


# ---------------------------------------------------------------------------
# ortak: bağımsız yoğunluk, bölme içi üst sınır
# ---------------------------------------------------------------------------
def my_edges(bg, G, width=4.0):
    _, mu0, sc0, _ = bg
    lo, hi = mu0 - width * sc0, mu0 + width * sc0
    return lo[:, None] + (hi - lo)[:, None] * np.linspace(0.0, 1.0, G + 1)[None, :]


class MyLayout:
    def __init__(self, edges, db):
        self.edges = edges
        self.dc, self.db = edges.shape[0], db
        self.G = edges.shape[1] - 1
        self.W = self.G + 2
        self.nc = self.dc * self.W
        self.L = self.nc + 2 * db
        self.coff = np.arange(self.dc, dtype=np.int64) * self.W
        self.a_lo = np.concatenate([np.full((self.dc, 1), -np.inf), edges], axis=1)
        self.a_hi = np.concatenate([edges, np.full((self.dc, 1), np.inf)], axis=1)

    def own(self, pr):
        """Kapalı bölmede Student-t log yoğunluğunun en yükseği: konum bölmedeyse tepe, değilse yakın uç."""
        nu, mu, sc, q = pr
        pt = np.clip(mu[:, None], self.a_lo, self.a_hi)
        lp = sps.t.logpdf(pt, df=nu[:, None], loc=mu[:, None], scale=sc[:, None])
        return np.concatenate([lp.ravel(), np.log(q), np.log1p(-q)])

    def bins(self, xc):
        return np.array([np.searchsorted(self.edges[k], xc[k], side="right") for k in range(self.dc)], dtype=np.int64)

    def bound(self, A, bins, x_b, m_c, m_b, lc0, lb0, eps=0.0):
        """U = Σ bilinen sürekli [g_k(bölme) − log p_0] + Σ bilinen ikili [...]; A: (R, L)."""
        vals = A[:, self.coff + bins]
        uc = np.where(m_c[None, :], vals - lc0[None, :] + eps, 0.0)
        ub = np.where(x_b[None, :], A[:, self.nc:self.nc + self.db], A[:, self.nc + self.db:])
        ub = np.where(m_b[None, :], ub - lb0[None, :] + eps, 0.0)
        return uc.sum(axis=1) + ub.sum(axis=1)


def make_probe(sch, x, mask):
    from nra.schema import EncounterRecord, Observation
    x = np.asarray(x, dtype=float).copy()
    ci = sch.cont_idx
    x[ci] = np.rint(x[ci] / sch.resolution) * sch.resolution
    return Observation.from_record(sch, EncounterRecord(-1, -1, -1, 0.0, x, np.asarray(mask, dtype=bool)))


# ---------------------------------------------------------------------------
# s1: kendi gölgem, kendi sayımım
# ---------------------------------------------------------------------------
def part_s1(N, seed, n_enc=5000, G=128, batch=8, probe_every=37):
    from nra import Config
    from nra.envelope_dyn import ByteModel, DynShadow, ShadowSystem, metered, policies_by_name
    from nra.graph import ConceptNode
    from nra.harness import build_constructed
    from nra.model import ObsView, background_logp
    from nra.selection import NO_MATCH
    from nra.world import Stream, WorldConfig, make_world
    from verify_nra import indep_pred

    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    sys0, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    s = ShadowSystem.adopt(sys0)
    s.structural_enabled = False
    st = s.state
    sch = st.schema
    ci, bi = sch.cont_idx, sch.bin_idx
    model = ByteModel(st.D)
    s.shadow = DynShadow(st, policies_by_name(["P1", "P2"]), G=G, model=model)
    sh = s.shadow
    simP = {p.name: p for p in sh.ps}
    T = cfg.params.T_recog
    eps = cfg.impl.bound_eps
    trigger = cfg.params.consolidation_trigger
    pu0 = s.cost_learning["PROTOTYPE_UPDATE"]

    # -- yapı (S1'de sabit) ---------------------------------------------------------
    entry = st.entry.id
    node_ids = list(st.nodes)
    row = {n: i for i, n in enumerate(node_ids)}
    kids = {n: list(st.nodes[n].routing_table.ids) for n in node_ids}
    kids[entry] = list(st.entry.routing_table.ids)
    holders = {n: list(st.nodes[n].routing_parents) for n in node_ids}
    is_concept = {n: isinstance(st.nodes[n], ConceptNode) for n in node_ids}
    height = {}

    def hgt(n):
        if n not in height:
            height[n] = 0 if not kids[n] else 1 + max(hgt(c) for c in kids[n])
        return height[n]
    for n in node_ids:
        hgt(n)
    topo = sorted(node_ids, key=lambda n: height[n])
    kid_rows = {n: np.array([row[c] for c in kids[n]], dtype=np.int64) for n in node_ids}
    kid_rows[entry] = np.array([row[c] for c in kids[entry]], dtype=np.int64)
    n_records = sum(len(v) for v in kids.values())

    # -- ızgara ve kendi vektörlerim ------------------------------------------------
    bg = indep_pred(sch, st.background.base_prior, st.background.stats)
    lay = MyLayout(my_edges(bg, G), len(bi))
    edge_diff = float(np.max(np.abs(lay.edges - sh.grid.edges)))
    L = lay.L
    concepts = [n for n in node_ids if is_concept[n]]
    crow = {c: j for j, c in enumerate(concepts)}
    P_nu = np.empty((len(concepts), lay.dc))
    P_mu = np.empty_like(P_nu)
    P_sc = np.empty_like(P_nu)
    P_q = np.empty((len(concepts), lay.db))
    OWN = np.full((len(node_ids), L), -np.inf)
    sig = {}

    def refresh_concept(c):
        node = s.state.nodes[c]
        pr = indep_pred(sch, node.birth_prior, node.aggregate_stats)
        j = crow[c]
        P_nu[j], P_mu[j], P_sc[j], P_q[j] = pr
        OWN[row[c]] = lay.own(pr)
        sig[c] = node.aggregate_stats.count

    for c in concepts:
        refresh_concept(c)
    PUB = {pol: np.empty((len(node_ids), L)) for pol in ("P1", "P2")}

    def comp(pol, n):
        i, kr = row[n], kid_rows[n]
        if len(kr) == 0:
            return OWN[i]
        m = PUB[pol][kr].max(axis=0)
        return np.maximum(OWN[i], m) if is_concept[n] else m

    for pol in PUB:
        for n in topo:
            PUB[pol][row[n]] = comp(pol, n)

    FULL = 72 + 8 * L
    BOXREC = 8 * (6 * lay.dc + 2 * lay.db)
    FULLB = 72 + BOXREC
    cnt = {a: {c: {"msgs": 0, "entries": 0, "bytes_full": 0, "bytes_delta": 0} for c in ("learn", "refresh")}
           for a in ("box", "P1", "P2")}

    def publish(pol, n, idx, vals, cause):
        k = int(len(idx))
        PUB[pol][row[n], idx] = vals
        nh = len(holders[n])
        c = cnt[pol][cause]
        c["msgs"] += nh
        c["entries"] += nh * k
        c["bytes_full"] += nh * FULL
        c["bytes_delta"] += nh * (73 + min(8 * L, 2 + 10 * k))

    def propagate(pol, changed):
        dirty = set(changed)
        todo = sorted(dirty, key=lambda n: height[n])
        seen = set(todo)
        pos = 0
        while pos < len(todo):
            n = todo[pos]
            pos += 1
            cv = comp(pol, n)
            pv = PUB[pol][row[n]]
            idx = np.flatnonzero(cv != pv) if pol == "P1" else np.flatnonzero(cv > pv)
            if len(idx):
                publish(pol, n, idx, cv[idx], "learn")
                new = [h for h in holders[n] if h != entry and h not in seen]
                if new:
                    seen.update(new)
                    todo = todo[:pos] + sorted(todo[pos:] + new, key=lambda m: height[m])

    def my_refresh(pol):
        for n in topo:
            cv = comp(pol, n)
            pv = PUB[pol][row[n]]
            idx = np.flatnonzero(pv > cv)
            if len(idx):
                publish(pol, n, idx, cv[idx], "refresh")

    box_seen = {n: {f: getattr(st.nodes[n].envelope, f).copy() for f in BOX_FIELDS} for n in node_ids}

    def box_step(changed):
        S, stack = set(), list(changed)
        while stack:
            n = stack.pop()
            if n in S or n == entry:
                continue
            S.add(n)
            stack.extend(holders[n])
        nodes = s.state.nodes
        for n in S:
            env = nodes[n].envelope
            old = box_seen[n]
            k = 0
            for f in BOX_FIELDS:
                v = getattr(env, f)
                d = int(np.count_nonzero(v != old[f]))
                if d:
                    k += d
                    old[f] = v.copy()
            if k:
                nh = len(holders[n])
                c = cnt["box"]["learn"]
                c["msgs"] += nh
                c["entries"] += nh * k
                c["bytes_full"] += nh * FULLB
                c["bytes_delta"] += nh * (73 + min(BOXREC, 2 + 9 * k))

    # -- benim tablolarımla arama: motor simülasyonun, zarf durumu benim ----------------
    class MyGrid:
        G = lay.G

        @staticmethod
        def bins(xc):
            return lay.bins(xc)

    class MyTable:
        __slots__ = ("ids", "rows", "pol")

        def __init__(self, ids, rows, pol):
            self.ids, self.rows, self.pol = list(ids), rows, pol

        def bounds(self, bins, mc, xb, mb, logp0_c, logp0_b, eps_):
            if not self.ids:
                return np.zeros(0)
            return lay.bound(PUB[self.pol][self.rows], bins, xb, mc, mb, logp0_c, logp0_b, eps_)

    class MyEnv:
        def __init__(self, pol):
            self.grid = MyGrid
            self.tables = {hid: MyTable(kids[hid], kid_rows[hid], pol) for hid in [entry] + node_ids}

    my_env = MyEnv("P2")

    # -- bağımsız kanıt ---------------------------------------------------------------
    def evidences(obs, bgp):
        x, m = obs.x, obs.mask
        xc, mc, xb, mb = x[ci], m[ci], x[bi], m[bi]
        lc = sps.t.logpdf(xc[None, :], df=P_nu, loc=P_mu, scale=P_sc)
        lb = np.where(xb[None, :] == 1.0, np.log(P_q), np.log1p(-P_q))
        nu0, mu0, sc0, q0 = bgp
        lc0 = sps.t.logpdf(xc, df=nu0, loc=mu0, scale=sc0)
        lb0 = np.where(xb == 1.0, np.log(q0), np.log1p(-q0))
        E = np.where(mc[None, :], lc - lc0[None, :], 0.0).sum(1) + np.where(mb[None, :], lb - lb0[None, :], 0.0).sum(1)
        return E, lc0, lb0

    def subtree_best(E):
        best = np.empty(len(node_ids))
        for n in topo:
            v = E[crow[n]] if is_concept[n] else -math.inf
            kr = kid_rows[n]
            if len(kr):
                v = max(v, float(best[kr].max()))
            best[row[n]] = v
        return best

    safety = {"probes": 0, "my_checked": 0, "my_viol": {"P1": 0, "P2": 0}, "sim_checked": 0,
              "sim_viol": {"P1": 0, "P2": 0}, "min_margin": {"P1": math.inf, "P2": math.inf}}

    def probe_check(obs):
        bgp = indep_pred(sch, s.state.background.base_prior, s.state.background.stats)
        E, lc0, lb0 = evidences(obs, bgp)
        best = subtree_best(E)
        x, m = obs.x, obs.mask
        bins = lay.bins(x[ci])
        safety["probes"] += 1
        for pol in ("P1", "P2"):                      # (a) benim tablolarım, benim sınır hesabım (pay yok)
            U = lay.bound(PUB[pol], bins, x[bi] == 1.0, m[ci], m[bi], lc0, lb0, 0.0)
            mg = U - best
            safety["my_checked"] += len(mg)
            safety["my_viol"][pol] += int(np.count_nonzero(mg < -1e-7))
        ov = ObsView(sch, obs.x, obs.xq, obs.mask)       # (b) simülasyonun tabloları, simülasyonun sınır işlevi
        lc, lb = background_logp(s.state.background.predictive(sch), ov)
        sbins = sh.grid.bins(ov.xc)
        for pol, p in simP.items():
            for hid, t in p.tables.items():
                if not t.ids:
                    continue
                U = t.bounds(sbins, ov.mc, ov.xb, ov.mb, lc, lb, eps)
                mg = U - best[kid_rows[hid]]
                safety["sim_checked"] += len(mg)
                safety["sim_viol"][pol] += int(np.count_nonzero(mg < -1e-7))
                safety["min_margin"][pol] = min(safety["min_margin"][pol], float(mg.min()))

    tabs = {"checks": 0, "max_abs": {"P1": 0.0, "P2": 0.0}, "over_1e-9": {"P1": 0, "P2": 0}, "id_mismatch": 0}

    def table_check():
        tabs["checks"] += 1
        for pol, p in simP.items():
            for hid, t in p.tables.items():
                if not t.ids:
                    continue
                if t.ids != kids[hid]:
                    tabs["id_mismatch"] += 1
                    continue
                d = np.abs(t.arr - PUB[pol][kid_rows[hid]])
                tabs["max_abs"][pol] = max(tabs["max_abs"][pol], float(d.max()))
                tabs["over_1e-9"][pol] += int(np.count_nonzero(d > 1e-9))

    rng = np.random.default_rng([seed, 4242])
    acc = {a: {"V": 0, "messages": 0, "hops": 0, "bytes_link": 0, "bytes_msg": 0, "rounds": 0, "exact_bad": 0}
           for a in ("box", "simP2", "myP2")}
    upd_set_mismatch = arm_disagree = 0
    deep = {c: None for c in concepts}
    deep_bad = 0
    i = 0
    for sid, recs in Stream(w, seed + 5, n_enc, obs_start=10 ** 6).scenes():
        for rec in recs:
            st = s.state
            obs = s.observation(rec)
            bgp = indep_pred(sch, st.background.base_prior, st.background.stats)
            E, _, _ = evidences(obs, bgp)
            j = int(np.argmax(E))
            gbest, gE = concepts[j], float(E[j])
            runs = {"box": metered(st, obs, "box", "level", 1, None, model),
                    "simP2": metered(st, obs, "functional", "best_first", batch, simP["P2"], model),
                    "myP2": metered(st, obs, "functional", "best_first", batch, my_env, model)}
            for a, r in runs.items():
                A = acc[a]
                A["V"] += r.cost["V_concept"] + r.cost["V_index"]
                A["messages"] += r.cost.messages
                A["hops"] += r.cost.hops
                A["bytes_link"] += r.bytes_link
                A["bytes_msg"] += r.bytes_msg
                A["rounds"] += r.rounds_search + r.rounds_eval
                if gE >= T + 1e-9:
                    if r.best != gbest:
                        A["exact_bad"] += 1
                elif gE < T - 1e-9 and r.status != NO_MATCH:
                    A["exact_bad"] += 1
            if runs["simP2"].comparable() != runs["myP2"].comparable():
                arm_disagree += 1
            if i % probe_every == 0 or i % trigger == trigger - 1 and i % (7 * trigger) == trigger - 1:
                probe_check(obs)
                for _ in range(3):                                    # kavram tepelerinde (sınır için en zor yer)
                    jc = int(rng.integers(len(concepts)))
                    x = np.zeros(sch.D)
                    x[ci] = P_mu[jc]
                    x[bi] = (P_q[jc] > 0.5).astype(float)
                    probe_check(make_probe(sch, x, np.ones(sch.D, dtype=bool)))
                for _ in range(2):                                    # ızgara kenarlarının hemen yanında
                    jc = int(rng.integers(len(concepts)))
                    x = np.zeros(sch.D)
                    je = rng.integers(0, G + 1, size=lay.dc)
                    x[ci] = lay.edges[np.arange(lay.dc), je] + rng.choice([-1.0, 0.0, 1.0], size=lay.dc) * sch.resolution
                    x[bi] = (rng.random(lay.db) < 0.5).astype(float)
                    probe_check(make_probe(sch, x, rng.random(sch.D) > 0.1))
                for _ in range(2):                                    # arka plandan rastgele
                    x = np.zeros(sch.D)
                    x[ci] = bgp[1] + bgp[2] * 1.5 * rng.standard_normal(lay.dc)
                    x[bi] = (rng.random(lay.db) < 0.5).astype(float)
                    probe_check(make_probe(sch, x, rng.random(sch.D) > 0.1))
                table_check()
            res, out = s.observe(rec)
            nodes = s.state.nodes
            changed = [c for c in concepts if nodes[c].aggregate_stats.count != sig[c]]
            if set(changed) != set(out.update_set):
                upd_set_mismatch += 1
            for c in changed:
                refresh_concept(c)
            for pol in ("P1", "P2"):
                propagate(pol, changed)
            box_step(changed)
            i += 1
            if i % trigger == 0:
                my_refresh("P2")
            if i % 500 == 0:                 # sayaç imzası dışında değişen kavram var mı (tam karşılaştırma)
                for c in concepts:
                    a = nodes[c].aggregate_stats
                    cur = (a.n.copy(), a.s1.copy(), a.s2.copy())
                    if deep[c] is not None and sig[c] == deep[c][3] and not all(
                            np.array_equal(u, v) for u, v in zip(cur, deep[c][:3])):
                        deep_bad += 1
                    deep[c] = cur + (sig[c],)
                table_check()
        s.close_scene(sid)
    n = i
    prod_pu = int(s.cost_learning["PROTOTYPE_UPDATE"] - pu0)

    def per(a):
        u = {}
        for f in ("msgs", "entries", "bytes_full", "bytes_delta"):
            u[f] = sum(cnt[a][c][f] for c in cnt[a]) / n
        u["learn:msgs"] = cnt[a]["learn"]["msgs"] / n
        u["refresh:msgs"] = cnt[a]["refresh"]["msgs"] / n
        return u
    mine_upd = {a: per(a) for a in cnt}
    mine_search = {a: {k: v / n for k, v in acc[a].items() if k != "exact_bad"} for a in acc}
    stored = None
    sp = os.path.join(RES, "rows", f"test_S1_{N}_{seed}.json")
    if os.path.exists(sp) and n_enc == 5000:
        with open(sp, encoding="utf-8") as f:
            stored = json.load(f)
    cmp_ = {}
    if stored:
        for a in ("box", "P1", "P2"):
            cmp_[f"update:{a}"] = {f: [round(mine_upd[a][f], 6), round(stored["update"][a][f], 6)]
                                   for f in ("msgs", "learn:msgs", "refresh:msgs", "entries", "bytes_full", "bytes_delta")}
        for a, sa in (("box", "box"), ("simP2", "P2"), ("myP2", "P2")):
            S = stored["search"][sa]
            cmp_[f"search:{a}"] = {"V_total": [round(mine_search[a]["V"], 6), round(S["V_total"], 6)],
                                   **{f: [round(mine_search[a][f], 6), round(S[f], 6)]
                                      for f in ("messages", "hops", "bytes_link", "bytes_msg", "rounds")}}
    worst_rel = 0.0
    for grp in cmp_.values():
        for mv, sv in grp.values():
            if sv != 0 or mv != 0:
                worst_rel = max(worst_rel, abs(mv - sv) / max(abs(sv), 1e-12))
    # benim sayılarımla (ii) koşulu: arama benim tablolarımla, güncelleme benim sayımımla
    tot = {}
    for a, sa in (("box", "box"), ("P2", "myP2")):
        S, U = mine_search[sa], mine_upd[a]
        tot[a] = {"hops": S["hops"] + U["msgs"], "link_delta": S["bytes_link"] + U["bytes_delta"],
                  "link_full": S["bytes_link"] + U["bytes_full"], "msg_delta": S["bytes_msg"] + U["bytes_delta"],
                  "msg_full": S["bytes_msg"] + U["bytes_full"]}
    b = tot["box"]
    ii = {"hops": [tot["P2"]["hops"], b["hops"]],
          "link_bytes": [tot["P2"]["link_delta"], min(b["link_full"], b["link_delta"])],
          "msg_bytes": [tot["P2"]["msg_delta"], min(b["msg_full"], b["msg_delta"])]}
    ii["ok"] = all(v[0] < v[1] for v in ii.values())
    ii["full_payload_ok"] = bool(tot["P2"]["link_full"] < min(b["link_full"], b["link_delta"])
                                 and tot["P2"]["msg_full"] < min(b["msg_full"], b["msg_delta"]))
    outd = {"N": N, "seed": seed, "encounters": n, "nodes": len(node_ids), "records": n_records,
            "edge_max_abs_diff_vs_sim": edge_diff,
            "update_set_mismatch_encounters": upd_set_mismatch, "stats_changed_without_count": deep_bad,
            "production_pu_counter": prod_pu, "my_box_msgs": sum(cnt["box"][c]["msgs"] for c in cnt["box"]),
            "tables_mine_vs_sim": tabs, "safety": safety,
            "exactness_errors": {a: acc[a]["exact_bad"] for a in acc},
            "simP2_vs_myP2_answer_differs": arm_disagree,
            "mine_update_per_encounter": mine_upd, "mine_search_per_encounter": mine_search,
            "mine_vs_stored": cmp_, "worst_relative_difference_vs_stored": worst_rel,
            "my_totals": tot, "criterion_ii_with_my_numbers": ii, "seconds": round(time.time() - t0, 1)}
    with open(os.path.join(HERE, f"out_envdyn_s1_{N}_{seed}.json"), "w", encoding="utf-8") as f:
        json.dump(outd, f, indent=1, ensure_ascii=False)
    print(json.dumps(outd, ensure_ascii=False, indent=1))


# ---------------------------------------------------------------------------
# s2: öğrenilen graf; her sürümde bağımsız bölme koşulu ve INV-5, her karşılaşmada kesinlik
# ---------------------------------------------------------------------------
def part_s2(seed, n_enc=10000, G=128, batch=8):
    from nra import Config
    from nra.envelope_dyn import ByteModel, DynShadow, ShadowSystem, metered, policies_by_name
    from nra.graph import ConceptNode
    from nra.model import ObsView, background_logp
    from nra.selection import NO_MATCH
    from nra.world import Stream, WorldConfig, make_world
    from verify_nra import indep_pred

    t0 = time.time()
    w = make_world(WorldConfig(n_categories=100), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="cheap", verify_probes=2)
    s = ShadowSystem(w.schema, cfg)
    sch = s.state.schema
    ci, bi = sch.cont_idx, sch.bin_idx
    model = ByteModel(s.state.D)
    s.shadow_factory = lambda st_: DynShadow(st_, policies_by_name(["P1", "P2"]), G=G, model=model)
    T = cfg.params.T_recog
    eps = cfg.impl.bound_eps
    rng = np.random.default_rng([seed, 4343])
    ctx = {"lay": None, "obs": None, "edge_diff": None}
    ver = {"checked": 0, "by_cause": {}, "bin_P1_not_equal": 0, "bin_P1_max_abs": 0.0, "bin_P2_below": 0,
           "bin_P2_worst": 0.0, "probes": 0, "inv5_checked": 0, "inv5_viol": {"P1": 0, "P2": 0},
           "inv5_min_margin": {"P1": math.inf, "P2": math.inf}, "struct_mismatch": 0, "max_slack_P2": 0.0}

    def preds(st):
        cs = st.concepts()
        P = [indep_pred(sch, c.birth_prior, c.aggregate_stats) for c in cs]
        return [c.id for c in cs], P

    def evid(P, bgp, obs):
        x, m = obs.x, obs.mask
        xc, mc, xb, mb = x[ci], m[ci], x[bi], m[bi]
        nu0, mu0, sc0, q0 = bgp
        lc0 = sps.t.logpdf(xc, df=nu0, loc=mu0, scale=sc0)
        lb0 = np.where(xb == 1.0, np.log(q0), np.log1p(-q0))
        if not P:
            return np.zeros(0), lc0, lb0
        nu = np.stack([p[0] for p in P])
        mu = np.stack([p[1] for p in P])
        sc = np.stack([p[2] for p in P])
        q = np.stack([p[3] for p in P])
        lc = sps.t.logpdf(xc[None, :], df=nu, loc=mu, scale=sc)
        lb = np.where(xb[None, :] == 1.0, np.log(q), np.log1p(-q))
        E = np.where(mc[None, :], lc - lc0[None, :], 0.0).sum(1) + np.where(mb[None, :], lb - lb0[None, :], 0.0).sum(1)
        return E, lc0, lb0

    def on_version(cause):
        st, sh = s.state, s.shadow
        bgp = indep_pred(sch, st.background.base_prior, st.background.stats)
        if ctx["lay"] is None:
            # ızgara gölge kurulurken (ilk pekiştirmenin başında) kuruldu; arka plan o andan beri değişmedi
            ctx["lay"] = MyLayout(my_edges(bgp, G), len(bi))
            ctx["edge_diff"] = float(np.max(np.abs(ctx["lay"].edges - sh.grid.edges)))
        lay = ctx["lay"]
        ver["checked"] += 1
        ver["by_cause"][cause] = ver["by_cause"].get(cause, 0) + 1
        ids, P = preds(st)
        own = {c: lay.own(p) for c, p in zip(ids, P)}
        true = {}

        def rec(nid):
            if nid not in true:
                node = st.nodes[nid]
                parts = [rec(ch) for ch in node.routing_table.ids]
                if isinstance(node, ConceptNode):
                    parts.append(own[nid])
                true[nid] = parts[0] if len(parts) == 1 else np.maximum.reduce(parts)
            return true[nid]
        for nid in st.nodes:
            rec(nid)
        simP = {p.name: p for p in sh.ps}
        for hid, node in [(st.entry.id, st.entry)] + list(st.nodes.items()):
            ids_h = list(node.routing_table.ids)
            for pol in ("P1", "P2"):
                t = simP[pol].tables.get(hid)
                if t is None or t.ids != ids_h:
                    ver["struct_mismatch"] += 1
                    continue
                if not ids_h:
                    continue
                tr = np.stack([true[c] for c in ids_h])
                d = t.arr - tr
                if pol == "P1":
                    ver["bin_P1_max_abs"] = max(ver["bin_P1_max_abs"], float(np.abs(d).max()))
                    ver["bin_P1_not_equal"] += int(np.count_nonzero(np.abs(d) > 1e-9))
                else:
                    ver["bin_P2_below"] += int(np.count_nonzero(d < -1e-9))
                    ver["bin_P2_worst"] = min(ver["bin_P2_worst"], float(d.min()))
                    ver["max_slack_P2"] = max(ver["max_slack_P2"], float(d.max()))
        if not ids:
            return
        # INV-5 sondaları: son gözlem, bir kavramın tepesi, arka plandan rastgele
        probes = []
        if ctx["obs"] is not None:
            probes.append(ctx["obs"])
        jc = int(rng.integers(len(ids)))
        x = np.zeros(sch.D)
        x[ci] = P[jc][1]
        x[bi] = (P[jc][3] > 0.5).astype(float)
        probes.append(make_probe(sch, x, np.ones(sch.D, dtype=bool)))
        x = np.zeros(sch.D)
        x[ci] = bgp[1] + bgp[2] * 1.5 * rng.standard_normal(lay.dc)
        x[bi] = (rng.random(lay.db) < 0.5).astype(float)
        probes.append(make_probe(sch, x, rng.random(sch.D) > 0.1))
        pred0 = st.background.predictive(sch)
        for obs in probes:
            E, lc0, lb0 = evid(P, bgp, obs)
            Ed = dict(zip(ids, E.tolist()))
            memo = {}

            def best(nid):
                if nid not in memo:
                    v = Ed.get(nid, -math.inf)
                    for ch in st.nodes[nid].routing_table.ids:
                        v = max(v, best(ch))
                    memo[nid] = v
                return memo[nid]
            ov = ObsView(sch, obs.x, obs.xq, obs.mask)
            lc, lb = background_logp(pred0, ov)
            sbins = sh.grid.bins(ov.xc)
            mbins = lay.bins(obs.x[ci])
            ver["probes"] += 1
            for pol, p in simP.items():
                for hid, t in p.tables.items():
                    if not t.ids:
                        continue
                    truth = np.array([best(c) for c in t.ids])
                    U_sim = t.bounds(sbins, ov.mc, ov.xb, ov.mb, lc, lb, eps)
                    U_my = lay.bound(t.arr, mbins, obs.x[bi] == 1.0, obs.mask[ci], obs.mask[bi], lc0, lb0, 0.0)
                    mg = np.minimum(U_sim, U_my) - truth
                    ver["inv5_checked"] += len(mg)
                    ver["inv5_viol"][pol] += int(np.count_nonzero(mg < -1e-7))
                    ver["inv5_min_margin"][pol] = min(ver["inv5_min_margin"][pol], float(mg.min()))

    s.on_version = on_version
    acc = {a: {"V": 0, "hops": 0, "bytes_link": 0, "bytes_msg": 0, "exact_bad": 0, "ties": 0} for a in ("box", "P1", "P2")}
    audit = {"answer_differs": 0, "s_best_differs": 0, "s_best_differs_when_recognized": 0, "measured": 0}
    seen = 0
    for sid, recs in Stream(w, seed, n_enc).scenes():
        for rec in recs:
            if s.shadow is None:
                s.observe(rec)
            else:
                st, sh = s.state, s.shadow
                obs = s.observation(rec)
                ctx["obs"] = obs
                ids, P = preds(st)
                bgp = indep_pred(sch, st.background.base_prior, st.background.stats)
                E, _, _ = evid(P, bgp, obs)
                if len(E):
                    j = int(np.argmax(E))
                    gbest, gE = ids[j], float(E[j])
                else:
                    gbest, gE = None, -math.inf
                Ed = dict(zip(ids, E.tolist()))
                simP = {p.name: p for p in sh.ps}
                runs = {"box": metered(st, obs, "box", "level", 1, None, model),
                        "P1": metered(st, obs, "functional", "best_first", batch, simP["P1"], model),
                        "P2": metered(st, obs, "functional", "best_first", batch, simP["P2"], model)}
                for a, r in runs.items():
                    A = acc[a]
                    A["V"] += r.cost["V_concept"] + r.cost["V_index"]
                    A["hops"] += r.cost.hops
                    A["bytes_link"] += r.bytes_link
                    A["bytes_msg"] += r.bytes_msg
                    if gE >= T + 1e-9:
                        if r.best != gbest:
                            if r.best is not None and abs(Ed.get(r.best, -math.inf) - gE) < 1e-9:
                                A["ties"] += 1
                            else:
                                A["exact_bad"] += 1
                    elif gE < T - 1e-9 and r.status != NO_MATCH:
                        A["exact_bad"] += 1
                res, _ = s.observe(rec)
                audit["measured"] += 1
                r = runs["P2"]
                same = (r.status == NO_MATCH) if res.status == NO_MATCH else (r.comparable() == res.comparable())
                audit["answer_differs"] += int(not same)
                if r.S_best != res.S_best:
                    audit["s_best_differs"] += 1
                    if res.status != NO_MATCH:
                        audit["s_best_differs_when_recognized"] += 1
            seen += 1
        s.close_scene(sid)
    n = max(audit["measured"], 1)
    mine = {a: {k: acc[a][k] / n for k in ("V", "hops", "bytes_link", "bytes_msg")} for a in acc}
    cmp_ = {}
    sp = os.path.join(RES, "rows", f"test_S2_100_{seed}.json")
    if os.path.exists(sp) and n_enc == 10000:
        with open(sp, encoding="utf-8") as f:
            stored = json.load(f)
        for a in acc:
            S = stored["search"][a]
            cmp_[a] = {"V_total": [round(mine[a]["V"], 6), round(S["V_total"], 6)],
                       **{f: [round(mine[a][f], 6), round(S[f], 6)] for f in ("hops", "bytes_link", "bytes_msg")}}
        cmp_["versions"] = [ver["checked"], stored["version_checks"]["checked"]]
        cmp_["measured"] = [audit["measured"], stored["encounters_measured"]]
    st = s.state
    outd = {"seed": seed, "encounters": seen, "measured": audit["measured"], "concepts_end": st.n_concepts(),
            "nodes_end": len(st.nodes), "edge_max_abs_diff_vs_sim": ctx["edge_diff"], "versions": ver,
            "exactness": {a: {"errors": acc[a]["exact_bad"], "ties": acc[a]["ties"]} for a in acc},
            "audit_P2_vs_production": audit, "mine_search_per_encounter": mine, "mine_vs_stored": cmp_,
            "seconds": round(time.time() - t0, 1)}
    with open(os.path.join(HERE, f"out_envdyn_s2_{seed}.json"), "w", encoding="utf-8") as f:
        json.dump(outd, f, indent=1, ensure_ascii=False)
    print(json.dumps(outd, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    part = sys.argv[1]
    if part == "verdict":
        part_verdict()
    elif part == "repro":
        part_repro(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    elif part == "s1":
        part_s1(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 5000)
    elif part == "s2":
        part_s2(int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 10000)
    else:
        raise SystemExit("bilinmeyen bolum")
