"""Ayrı deney kolu: lift alt güven sınırı yöntemlerinin yardımcıları (CUR, CP, BOOT)."""
import math

import numpy as np
import pytest
from scipy.stats import binomtest

from nra import lift_bounds as LB
from nra.coverage import exp_coverage
from nra.recall import lift_lcb


@pytest.mark.parametrize("k,n", [(0, 1), (0, 20), (1, 20), (3, 20), (7, 7), (19, 20), (50, 400), (0, 1000), (999, 1000)])
def test_cp_matches_scipy_exact(k, n):
    ci = binomtest(k, n).proportion_ci(confidence_level=0.95, method="exact")
    assert math.isclose(LB.cp_lower(k, n, 0.025), ci.low, rel_tol=1e-9, abs_tol=1e-12)
    assert math.isclose(LB.cp_upper(k, n, 0.025), ci.high, rel_tol=1e-9, abs_tol=1e-12)


def test_cp_lift_is_ratio_of_one_sided_bounds():
    n_ab, n_a, n_b, N = 6, 40, 90, 1000
    expect = LB.cp_lower(n_ab, n_a) / LB.cp_upper(n_b, N)
    assert math.isclose(LB.cp_lift_lcb(n_ab, n_a, n_b, N), expect)
    assert LB.cp_lift_lcb(0, 40, 90, 1000) == 0.0            # k = 0 → alt sınır 0
    assert LB.cp_lift_lcb(3, 0, 90, 1000) == 0.0             # n_A = 0 → tanımsız, 0
    # A başlatan kavramdır: sınır yöne bağlıdır (lift simetrik olsa da)
    assert LB.cp_lift_lcb(6, 40, 90, 1000) != LB.cp_lift_lcb(6, 90, 40, 1000)


def test_boot_reproducible_with_seed_and_edges():
    a = LB.boot_lift_lcb(12, 60, 80, 2000, np.random.default_rng([7, 1]))
    b = LB.boot_lift_lcb(12, 60, 80, 2000, np.random.default_rng([7, 1]))
    c = LB.boot_lift_lcb(12, 60, 80, 2000, np.random.default_rng([7, 2]))
    assert a == b and a != c
    point = 12 * 2000 / (60 * 80)
    assert 0 < a < point
    assert LB.boot_lift_lcb(0, 60, 80, 2000, np.random.default_rng(1)) == 0.0


def test_cur_is_the_frozen_formula():
    for args in [(0, 5, 7, 200), (4, 30, 50, 1000), (40, 50, 60, 10000)]:
        assert LB.cur_lift_lcb(*args) == lift_lcb(*args)[1]


def test_refuses_test_worlds():
    with pytest.raises(ValueError):
        LB.run_seed(2000, n_scenes=10)


def test_same_setup_as_coverage_experiment():
    """CUR'un 'sistem' seçimindeki toplam kapsaması, aynı düzenle koşan nra.coverage ile aynı."""
    lb = LB.run_seed(1000, n_scenes=600, checkpoints=(200,), B=50)
    cv = exp_coverage(1000, n_scenes=600, checkpoints=(200,))
    for owner, mode, cov_mode in (("NRA", "DIRECT", "DIRECT"), ("NRA", "SUBTREE", "SUBTREE"),
                                  ("gerçek kategori", "DIRECT", "DIRECT (gerçek kategori)")):
        mine = lb["results"][f"{owner}|{mode}|200"]["sistem"]["CUR"]["coverage"]
        sl = cv["checkpoints"]["200"][cov_mode]["slices"]
        theirs = sum(v[1] for v in sl.values()) / sum(v[0] for v in sl.values())
        assert math.isclose(mine, theirs, rel_tol=1e-12)
