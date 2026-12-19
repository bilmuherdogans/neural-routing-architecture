import numpy as np
import pytest
from nra.adaptive import AdaptiveReadout


def test_novelty():
    m = AdaptiveReadout()
    assert m.learn("x", [0, 0], 1) == 1
    for i in range(100):
        assert m.learn("x", [0, 0], 1) == 0
    assert 0 < m.learn("x", [2, 0], 1) < 1
    for i in range(10):
        m.learn("x", [10+i, 0], 1)
    assert m.profiles["x"].mass <= 3
    assert m.learn("x", [0, 0], 2) == 1
    with pytest.raises(ValueError):
        m.learn("y", [np.nan, 0], 1)
    assert "y" not in m.profiles


def test_feature_and_rival_effects():
    m = AdaptiveReadout()
    for i in range(2):
        m.learn("a", [0, 0], i)
        m.learn("b", [2, 0], i)
    assert m.assess("a", [0, 0], ["a"]) is None
    def check(x):
        return m.assess("a", np.array(x), ["a", "b"])
    assert check([1, 0])["veto"]
    assert not check([0, 0])["veto"]
    assert check([1, 0])["distance"] > check([0, 1])["distance"]
    m.features = False
    assert check([1, 0])["distance"] == check([0, 1])["distance"]
    m.competition = False
    assert not check([1, 0])["veto"]
    assert check([10, 0])["veto"]
