"""Deneyim katmanının işlemlerini NRA çekirdeğine uygular.

Tek kanal, taslak 14.13'teki "aynı şey" işaretidir (``Ext.links``). Katman hiçbir
karşılaşmayı çekirdeğe ikinci kez vermez; yalnızca HAVUZDA bekleyen (hiçbir kavramın
sahiplenmediği) kayıtların işaretini değiştirir. Bir kavramın sahiplendiği kayıt
taşınmaz. İstatistik değiştiren her adım çekirdeğin kendi atomik işleminden geçer.

İşlemler:
    ("tag",   [gözlem no…], işaret)     havuzdaki işaretsiz kayıtlar işaretlenir
    ("untag", [gözlem no…], işaret)     henüz soğurulmamış işaret geri çekilir
    ("bind",  kalan, giden)             iki işaret aynı şeydir
"""
from __future__ import annotations

from .. import candidates as cand_mod
from .. import extensions as ext_mod
from ..config import ext_of


def apply_ops(system, ops: list) -> dict:
    out = {"tagged": 0, "untagged": 0, "bound": 0, "merged": 0, "skipped": 0, "requeued": 0}
    if not ops:
        return out
    if not ext_of(system.cfg).links:
        out["skipped"] = len(ops)
        return out
    # Not: bir kayıt bir kavrama yazılmışsa ya da işaretsiz bir adayın üyesiyse işaretlenmez.
    # Katman bunu izlemez; o kareler için çekirdeğin olağan kararı geçerli kalır.
    for op in ops:
        try:
            _apply(system, op, out)
        except AssertionError:                             # çekirdek değişmez denetimi adımı reddetti (INV-12)
            out["skipped"] += 1
    return out


def _apply(system, op, out: dict) -> None:
    if True:
        kind = op[0]
        st = system.state
        pool = st.entry.pool
        if kind == "tag":
            ids, token = set(op[1]), op[2]
            reserved = {it.observation_id for c in st.candidates.values() if getattr(c, "link", None) is None
                        for it in c.members}
            k = 0
            for it in pool.items:
                if it.observation_id in ids and getattr(it, "link", None) is None \
                        and it.observation_id not in reserved:
                    it.link = token
                    k += 1
            out["tagged"] += k
            if k:
                pool.new_since_cluster += k
                out["requeued"] += _requeue(system, token)
        elif kind == "untag":
            ids, token = set(op[1]), op[2]
            held = {it.observation_id for c in st.candidates.values() for it in c.members}
            for it in pool.items:
                if it.observation_id in ids and getattr(it, "link", None) == token \
                        and it.observation_id not in held:
                    it.link = None
                    out["untagged"] += 1
        elif kind == "bind":
            keep, gone = op[1], op[2]
            ck, cg = ext_mod.resolve_link(st, keep), ext_mod.resolve_link(st, gone)
            if cg is not None and ck is not None and cg != ck:
                n0 = st.n_concepts()
                system.bind_link(keep, cg)                 # önce çekirdeğin atomik işlemi; reddedilirse hiçbir şey değişmez
                out["merged"] += int(system.state.n_concepts() < n0)
            st = system.state                              # işlem yeni bir durum yayımlamış olabilir
            pool = st.entry.pool
            links = ext_mod.links_of(st)
            if cg is not None and ck is None:
                links[keep] = cg
            links.pop(gone, None)
            for it in pool.items:
                if getattr(it, "link", None) == gone:
                    it.link = keep
            for c in st.candidates.values():
                if getattr(c, "link", None) == gone:
                    c.link = keep
                    for it in c.members:
                        if getattr(it, "link", None) == gone:
                            it.link = keep
            out["bound"] += 1
            pool.new_since_cluster += 1
            out["requeued"] += _requeue(system, keep, dedupe=True)


def _requeue(system, token: str, dedupe: bool = False) -> int:
    """İşaretin bekleyen adayı, havuzdaki aynı işaretli kayıtlardan küçükse emekli edilir;
    bir sonraki pekiştirmede bütün kayıtlarla yeniden önerilir. (Aday yalnızca yeni
    gözlemlerle büyür; sonradan işaretlenen kayıtlar başka türlü ona katılamaz.)"""
    st = system.state
    n = 0
    in_pool = sum(1 for it in st.entry.pool.items if getattr(it, "link", None) == token)
    mine = [c for c, cd in st.candidates.items() if getattr(cd, "link", None) == token]
    twins = dedupe and len(mine) > 1                       # aynı işareti taşıyan iki aday: ikisi de yeniden önerilir
    for cid in mine:
        cand = st.candidates[cid]
        if twins or (ext_mod.resolve_link(st, token) is None and len(cand.members) < in_pool):
            def _ret(s, cid=cid):
                cd = s.candidates.pop(cid)
                cand_mod.retire(s, cd, system.cost_consolidation, "experience-requeue")
            system.transaction(f"requeue {cid}", _ret)
            n += 1
    return n
