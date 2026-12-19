import numpy as np
import pytest
from eye_core import GozBrain
from nra.extensions import links_of

V = np.zeros(64)
X = np.eye(1, 2048, dtype="f")[0]


def teach(seq):
    b = GozBrain(64, "synthetic")
    b.thumb_store = None
    for i, name in enumerate(seq):
        out = b.observe_image(V, X, name)
        if i % 3 == 2:
            b.close_scene()
    return b, out["learned_object"]


@pytest.mark.parametrize("n", [3, 24, 60])
def test_delete_and_rename(n):
    b, oid = teach("A" * n)
    assert b.memory()["pool_max"] == b.system.state.entry.pool.quota
    b.set_object_name(oid, "B")
    if n >= 24:
        assert b.recognize_image(V, X)["nra"]["name"] == "B"
    b.forget_object(oid)
    assert not links_of(b.system.state)
    b.observe_image(V + 3, np.roll(X, 1), "C")
    assert b.recognize_image(V, X)["nra"]["tone"] == "unknown"


@pytest.mark.parametrize("seq", ["AAAABBBB", "ABABABAB"])
def test_tied_candidates(seq):
    b, _ = teach(seq)
    assert b.recognize_image(V, X)["nra"]["tone"] == "unsure"


def test_rejected_binding(monkeypatch):
    b, _ = teach("A" * 24)
    for i in range(24):
        b.observe_image(V + 3, np.roll(X, 1), "B")
        if i % 3 == 2:
            b.close_scene()
    links = links_of(b.system.state).copy()
    names = b.names.copy()

    def fail(*args):
        raise AssertionError("rejected")

    from nra.merge import eligible_now
    assert not eligible_now(b.system.state, links["a"], links["b"])
    monkeypatch.setattr(b.system, "transaction", fail)
    with pytest.raises(AssertionError):
        b.system.bind_link("a", links["b"])
    assert not b.set_name(links["b"], "A")["ok"]
    assert links_of(b.system.state) == links
    assert b.names == names

def test_rename_from_concept():
    b, oid = teach("A" * 24)
    cid = links_of(b.system.state)["a"]
    assert b.set_name(cid, "B")["ok"]
    assert b.visual_memory.label(oid) == "B"
    assert b.recognize_image(V, X)["nra"]["name"] == "B"

def test_relearn_after_delete():
    b, oid = teach("A" * 24)
    b.forget_object(oid)
    for i in range(24):
        b.observe_image(V, X, "A")
        if i % 3 == 2:
            b.close_scene()
    assert links_of(b.system.state)["a"] not in b.forgotten
    assert b.recognize_image(V, X)["nra"]["name"] == "A"

@pytest.mark.parametrize("n", [5, 24, 60])
def test_late_label(n):
    b, oid = teach(" " * n)
    b.set_object_name(oid, "Cup")
    assert b.recognize_image(V, X)["nra"]["name"] == "Cup"
    b.set_object_name(oid, "Mug")
    assert b.recognize_image(V, X)["nra"]["name"] == "Mug"


@pytest.mark.parametrize("delete_parent", [True, False])
def test_protect_named_relative(delete_parent):
    b, oid = teach(" " * 24)
    st = b.system.state
    root, child = [c.id for c in st.concepts()]
    assert root in st.ancestors(child)
    b.visual_memory.rename(oid, "Parent")
    other = b.visual_memory.learn(np.roll(X, 1), 900, "Child")
    links_of(st).update(parent=root, child=child)
    b.link_names.update(parent="Parent", child="Child")
    b._sync_link_names()
    b.forget_object(oid if delete_parent else other)
    assert (root in b.forgotten) == delete_parent
    assert (child in b.forgotten) != delete_parent
    assert b.recognize_image(V, X)["nra"]["name"] == ("Child" if delete_parent else "Parent")


def test_late_label_from_teaching():
    b, oid = teach(" " * 24)
    out = b.observe_image(V, X, "Cup")
    assert out["learned_object"] == oid
    assert b.recognize_image(V, X)["nra"]["name"] == "Cup"


def test_adaptive_identity(monkeypatch):
    from tempfile import TemporaryDirectory
    from pathlib import Path
    monkeypatch.setenv("NRA_ADAPTIVE", "1")
    b, oid = teach("A" * 24)
    assert b.adaptive.profiles[oid].mass == 8
    b.set_object_name(oid, "B")
    with TemporaryDirectory() as tmp:
        path = str(Path(tmp) / "synthetic.pkl")
        b.save(path)
        b = GozBrain.load(path)
    assert b.adaptive.profiles[oid].scenes == 8
    b.forget_object(oid)
    assert oid not in b.adaptive.profiles
