"""Bileşen sınamaları: olasılık modeli, zarf sınırı, lift LCB, olay belleği,
üç bölgeli kural ve onaylanan kuralların yapılandırma noktası."""
import math

import numpy as np
import pytest
from scipy import stats as sps

from nra import ApprovedRules, Config
from nra.envelope import Envelope, single_bound
from nra.learning import STRONG, UNCERTAIN, UNEXPLAINED, UNRESOLVED_BELOW, zone_of
from nra.memory import Episode, EpisodeMemory, LossCounters
from nra.model import (ObsView, Predictive, Prior, background_base_prior, logpdf_parts,
                       posterior_predictive, prior_from_predictive, t_const)
from nra.recall import lift_lcb
from nra.schema import FeatureSchema
from nra.selection import COMPLETED, NO_MATCH, PARTIAL_BUDGET, QueryResult
from nra.stats import SuffStats

SCH = FeatureSchema.make(3, 2)


def _stats(xs, ms):
    s = SuffStats(SCH.D)
    for x, m in zip(xs, ms):
        s.add(SCH.quantize(x, m), m)
    return s


def test_student_t_and_beta_bernoulli_predictive():
    rng = np.random.default_rng(0)
    prior = background_base_prior(SCH, Config().impl)
    xs = [np.concatenate([np.round(rng.normal(1, 2, 3) * 256) / 256, rng.integers(0, 2, 2)]) for _ in range(30)]
    ms = [np.ones(SCH.D, bool) for _ in xs]
    pred = posterior_predictive(SCH, prior, _stats(xs, ms))
    # elle NIG posterior
    c = np.array([x[:3] for x in xs])
    n = len(c)
    lam_n = 1.0 + n
    mu_n = c.sum(0) / lam_n
    a_n = 1.0 + n / 2
    b_n = 1.0 + 0.5 * ((c - c.mean(0)) ** 2).sum(0) + 0.5 * 1.0 * n * c.mean(0) ** 2 / lam_n
    assert np.allclose(pred.nu, 2 * a_n)
    assert np.allclose(pred.loc, mu_n)
    assert np.allclose(pred.scale, np.sqrt(b_n * (lam_n + 1) / (a_n * lam_n)))
    x = np.array([0.5, -1.0, 3.0, 1.0, 0.0])
    ov = ObsView(SCH, x, SCH.quantize(x, np.ones(5, bool)), np.ones(5, bool))
    lc, lb = logpdf_parts(pred, ov)
    assert np.allclose(lc, sps.t.logpdf(x[:3], df=pred.nu, loc=pred.loc, scale=pred.scale))
    ones = np.array([x[3:] for x in xs]).sum(0)
    q = (1.0 + ones) / (2.0 + n)
    assert np.allclose(lb, [math.log(q[0]), math.log(1 - q[1])])


def test_unknown_is_not_zero_and_missing_dims_use_prior():
    prior = background_base_prior(SCH, Config().impl)
    m = np.array([True, False, True, True, False])
    x = np.array([2.0, 0.0, 1.0, 1.0, 0.0])
    s = _stats([x] * 5, [m] * 5)
    pred = posterior_predictive(SCH, prior, s)
    pred0 = posterior_predictive(SCH, prior, SuffStats(SCH.D))
    assert pred.loc[1] == pred0.loc[1] and pred.scale[1] == pred0.scale[1]   # hiç gözlenmedi → önsel
    assert pred.q[1] == pred0.q[1]
    ov = ObsView(SCH, x, SCH.quantize(x, m), m)
    lc, lb = logpdf_parts(pred, ov)
    assert lc[1] == 0.0 and lb[1] == 0.0                                    # bilinmeyen boyut sayılmaz


def test_birth_prior_is_kappa_weighted_copy():
    prior = background_base_prior(SCH, Config().impl)
    parent = posterior_predictive(SCH, prior, _stats([np.array([1, 2, 3, 1, 0.0])] * 8, [np.ones(5, bool)] * 8))
    bp = prior_from_predictive(parent, 4.0, SCH.D)
    child = posterior_predictive(SCH, bp, SuffStats(SCH.D))
    assert np.allclose(child.loc, parent.loc) and np.allclose(child.q, parent.q)
    assert np.allclose(child.nu, 4.0)
    assert np.allclose(child.scale ** 2, parent.scale ** 2 * 5.0 / 4.0)


def test_t_const_increasing():
    nu = np.geomspace(0.5, 1e6, 200)
    assert np.all(np.diff(t_const(nu)) > 0)


def test_envelope_bound_dominates_random_parameters():
    rng = np.random.default_rng(1)
    for trial in range(300):
        dc, db = 3, 2
        mu = np.sort(rng.normal(0, 3, (2, dc)), axis=0)
        s = np.sort(rng.uniform(0.05, 3, (2, dc)), axis=0)
        nu = np.sort(rng.uniform(1, 2000, (2, dc)), axis=0)
        q = np.sort(rng.uniform(0.01, 0.99, (2, db)), axis=0)
        env = Envelope(mu[0], mu[1], s[0], s[1], nu[0], nu[1], q[0], q[1])
        x = rng.normal(0, 5, dc)
        xb = rng.integers(0, 2, db).astype(bool)
        mc, mb = np.ones(dc, bool), np.ones(db, bool)
        lp0c, lp0b = np.zeros(dc), np.zeros(db)
        U = single_bound(env, x, mc, xb, mb, lp0c, lp0b, 12, 0.0)
        best = -np.inf
        for _ in range(200):
            P = Predictive(rng.uniform(nu[0], nu[1]), rng.uniform(mu[0], mu[1]),
                           rng.uniform(s[0], s[1]), rng.uniform(q[0], q[1]))
            ov = ObsView(FeatureSchema.make(dc, db), np.concatenate([x, xb]), np.concatenate([np.zeros(dc, int), xb]),
                         np.ones(dc + db, bool))
            lc, lb = logpdf_parts(P, ov)
            best = max(best, lc.sum() + lb.sum())
        assert U >= best - 1e-9


def test_lift_lcb_formula_0_1_0():
    """11.2: 2×2 tablo, her hücreye +0.5, SE son terimi (2L−1)/N', tek taraflı z = 1.645."""
    L, lcb, clipped = lift_lcb(n_ab=10, n_a=20, n_b=30, N=100)
    a, b, c, d = 10.5, 10.5, 20.5, 60.5
    Np = a + b + c + d
    L_ref = a * Np / ((a + b) * (a + c))
    se = math.sqrt(1 / a - 1 / (a + b) - 1 / (a + c) + (2 * L_ref - 1) / Np)
    assert math.isclose(L, L_ref) and math.isclose(lcb, math.exp(math.log(L_ref) - 1.645 * se))
    assert not clipped
    # Büyük lift'te eski 1/N' biçimi belirsizliği küçük gösterir; yeni biçim daha geniş aralık verir.
    L2, lcb2, _ = lift_lcb(n_ab=40, n_a=50, n_b=60, N=10000)
    a, b, c, d = 40.5, 10.5, 20.5, 9930.5
    Np = a + b + c + d
    v_new = 1 / a - 1 / (a + b) - 1 / (a + c) + (2 * L2 - 1) / Np
    v_old = 1 / a - 1 / (a + b) - 1 / (a + c) + 1 / Np
    assert v_new > 0 > v_old          # 11.2: eski biçimde karekök içi negatif olabiliyor
    assert math.isclose(lcb2, math.exp(math.log(L2) - 1.645 * math.sqrt(v_new)))
    # az gözlemli çağrışım geriye düşer (aynı nokta tahmini)
    L_s, lcb_s, _ = lift_lcb(2, 4, 4, 16)
    L_b, lcb_b, _ = lift_lcb(50, 100, 100, 400)
    assert abs(L_s - L_b) < 0.2 and lcb_s < lcb_b


def test_episode_policy_section_14_5():
    mem, loss = EpisodeMemory(quota=4, k_first=2), LossCounters()
    for i in range(2):
        mem.add(Episode(i, i, 0, float(i), 1.0, math.inf, "first", True), loss)
    mem.add(Episode(10, 10, 0, 10.0, 1.0, 5.0, "surprise", False), loss)
    mem.add(Episode(11, 11, 0, 11.0, 1.0, 2.0, "surprise", False), loss)
    mem.add(Episode(12, 12, 0, 12.0, 1.0, 2.0, "surprise", False), loss)   # eşitlik: küçük id silinir
    ids = sorted(e.observation_id for e in mem.episodes)
    assert ids == [0, 1, 10, 12] and loss["episode_evicted"] == 1
    mem.add(Episode(13, 13, 0, 13.0, 1.0, 0.5, "surprise", False), loss)   # en düşük öncelik → kendisi
    assert 13 not in [e.observation_id for e in mem.episodes] and loss["episode_evicted"] == 2


def _res(status, best, E, rivals=()):
    r = QueryResult(1, 0, status, best, E, best)
    r.rivals = list(rivals)
    return r


def test_three_zone_rule():
    T = 6.0
    assert zone_of(_res(COMPLETED, "CONCEPT_1", 9.0), T) == STRONG
    assert zone_of(_res(COMPLETED, "CONCEPT_1", 9.0, ["CONCEPT_2"]), T) == UNCERTAIN
    assert zone_of(_res(PARTIAL_BUDGET, "CONCEPT_1", 9.0), T) == UNCERTAIN
    assert zone_of(_res(NO_MATCH, "CONCEPT_1", 2.0), T) == UNEXPLAINED
    assert zone_of(_res(PARTIAL_BUDGET, "CONCEPT_1", 2.0), T) == UNRESOLVED_BELOW


def test_approved_rules_single_configuration_point():
    Config()                                   # 0.1.0 hükümleri geçerli
    with pytest.raises(NotImplementedError):
        Config(rules=ApprovedRules(association_scope="with_ancestors"))
    with pytest.raises(NotImplementedError):
        Config(rules=ApprovedRules(control_transport="direct_to_collector"))
    assert ApprovedRules().lift_pseudocount == 0.5
    with pytest.raises(NotImplementedError):          # 0.1.0'da tek lift formülü (11.2, 13)
        Config(rules=ApprovedRules(lift_interval="rc1"))
    with pytest.raises(NotImplementedError):
        lift_lcb(1, 2, 3, 10, rule="rc1")
    import nra
    assert not hasattr(nra, "Section14")
