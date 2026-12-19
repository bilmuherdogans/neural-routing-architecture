"""NRA v0.1 sistemi: tanıma + hızlı öğrenme + pekiştirme + hatırlama.

Yapısal değişiklikler (doğum, birleştirme, terfi, kısayol) bir aşamalı kopyada
uygulanır; INV-1..INV-7 doğrulanmadan yeni graf sürümü yayımlanmaz (INV-12).
"""
from __future__ import annotations

import copy

import numpy as np

from . import candidates as cand_mod
from . import merge as merge_mod
from . import promotion as promo_mod
from . import extensions as ext_mod
from .config import DEFAULT, Config, ext_of
from .graph import LinkCounter, State, sorted_ids
from .ids import id_key
from .invariants import InvariantViolation, check_structural
from .learning import STRONG, UNEXPLAINED, close_scene, learn, zone_of
from .messages import Cost, MessageIds
from .model import ObsView
from .recall import recall_associations, recall_episodes
from .recognition import Snapshot, exhaustive, recognize
from .schema import EncounterRecord, FeatureSchema, Observation
from .structure import move_assignment, update_set


class System:
    def __init__(self, schema: FeatureSchema, cfg: Config = DEFAULT):
        self.schema = schema
        self.cfg = cfg
        self.state = State(schema, cfg)
        self.rng = np.random.default_rng(cfg.seed)
        self.rng_reservoir = np.random.default_rng([cfg.seed, 1])
        self.rng_cluster = np.random.default_rng([cfg.seed, 2])
        self.rng_probe = np.random.default_rng([cfg.seed, 3])
        self.cost_recognition = Cost()
        self.cost_learning = Cost()
        self.cost_consolidation = Cost()
        self.cost_recall = Cost()
        self.since_consolidation = 0
        self.rejected_changes: list[dict] = []
        self.structural_enabled = True
        self.history: list[dict] = []      # deney düzeneği için sorgu özeti (modelin dışında)

    @property
    def msg_ids(self) -> MessageIds:
        """Kimlik sayacı graf durumundadır (aynı durumu paylaşan sistemler çakışmaz)."""
        return self.state.msg_ids

    # ------------------------------------------------------------------ tanıma
    def observation(self, rec: EncounterRecord) -> Observation:
        return Observation.from_record(self.schema, rec)

    def recognize(self, obs: Observation, budget: float | None = None, count_cost: bool = True):
        res = recognize(self.state, obs, self.msg_ids, budget)
        if ext_of(self.cfg).any_post():
            res = ext_mod.post(self.state, obs, res, self.cost_recognition if count_cost else None)
        if count_cost:
            self.cost_recognition.update(res.cost)
        return res

    def exhaustive(self, obs: Observation):
        return exhaustive(self.state, obs)

    # ------------------------------------------------------------------ öğrenme
    def observe(self, rec: EncounterRecord):
        """Bir karşılaşmayı tanır, sonra hızlı öğrenmeyi uygular."""
        obs = self.observation(rec)
        st = self.state
        if obs.observation_id in st.audit.row:
            raise ValueError(f"observation_id {obs.observation_id} benzersiz değil (Bölüm 2.2)")
        snap = Snapshot(st, obs)
        res = self.recognize(obs)
        outcome = learn(st, obs, res, snap, self.rng_reservoir, shadow_hook=self._shadow_hook)
        self.cost_learning.update(outcome.cost)
        self.history.append({"obs": obs.observation_id, "zone": outcome.zone, "best": res.best,
                             "reported": res.reported, "canonical_owner": outcome.canonical_owner,
                             "status": res.status, "V": res.cost.V_total,
                             "via": getattr(res, "via", "model"),
                             "provisional": getattr(res, "provisional", None)})
        self.since_consolidation += 1
        if self.structural_enabled and self.since_consolidation >= self.cfg.params.consolidation_trigger:
            self.consolidate()
        return res, outcome

    def _shadow_hook(self, state, obs, snap, U, assignment, zone):
        ov = snap.ov
        c = self.cost_learning
        cand_mod.observe_candidates(state, ov, obs.xq, obs.mask, obs.observation_id, U, c,
                                    obs, zone == UNEXPLAINED)
        merge_mod.observe_merges(state, ov, obs.xq, obs.mask, obs.observation_id, obs.scene_id, U, c)
        promo_mod.observe_promotions(state, ov, obs.xq, obs.mask, obs.observation_id, U, c)

    def close_scene(self, scene_id: int) -> None:
        present = close_scene(self.state, scene_id, self.cost_learning)
        merge_mod.merge_scene_closed(self.state, scene_id, present)

    # ------------------------------------------------------------------ atomik yayın
    def _probes(self, k: int) -> list[Observation]:
        """INV-5 için rastgele gözlemler (BACKGROUND'un öngörüsünden ve gürültüden)."""
        sch = self.schema
        pred = self.state.background.predictive(sch)
        out = []
        for i in range(k):
            x = np.zeros(sch.D)
            ci, bi = sch.cont_idx, sch.bin_idx
            x[ci] = np.round((pred.loc + pred.scale * 1.5 * self.rng_probe.standard_normal(len(ci)))
                             / sch.resolution) * sch.resolution
            x[bi] = (self.rng_probe.random(len(bi)) < 0.5).astype(float)
            m = self.rng_probe.random(sch.D) > 0.1
            out.append(Observation.from_record(sch, EncounterRecord(-1, -1, -1, 0.0, x, m)))
        return out

    def transaction(self, label: str, fn, *args):
        """Yapısal değişikliği aşamalı kopyada uygular; değişmezler geçerse yayımlar."""
        mode = self.cfg.impl.verify_structural
        if mode == "off":
            out = fn(self.state, *args)
            self.state.version += 1
            return out
        staged = copy.deepcopy(self.state)
        out = fn(staged, *args)
        probes = self._probes(self.cfg.impl.verify_probes) if mode == "full" else self._probes(2)
        errs = check_structural(staged, mode, probes)
        if errs:
            self.rejected_changes.append({"label": label, "errors": errs[:10], "seq": self.state.seq})
            raise InvariantViolation(f"{label}: " + "; ".join(errs[:5]))
        staged.version += 1
        self.state = staged
        return out

    # ------------------------------------------------------------------ pekiştirme
    def consolidate(self) -> None:
        self.since_consolidation = 0
        st = self.state
        c = self.cost_consolidation
        c["consolidations"] += 1
        # 1) Aday kararları
        act, ret = cand_mod.decide_candidates(st)
        for cid in ret:
            def _ret(s, cid=cid):
                cand = s.candidates.pop(cid)
                cand_mod.retire(s, cand, c, "window/host")
            self.transaction(f"retire {cid}", _ret)
        for cid in act:
            if cid not in self.state.candidates:
                continue

            def _act(s, cid=cid):
                cand = s.candidates.pop(cid)
                return cand_mod.activate(s, cand, c)
            self.transaction(f"birth {cid}", _act)
        # 2) Birleştirme kararları
        do, end = merge_mod.decide_merges(self.state)
        for pair in end:
            self.state.merge_trials.pop(pair, None)
            for x in pair:
                if x in self.state.nodes:
                    self.state.concept(x).last_struct_op = self.state.seq
        for pair in do:
            if pair not in self.state.merge_trials:
                continue

            def _merge(s, pair=pair):
                s.merge_trials.pop(pair)
                if not merge_mod.eligible_now(s, *pair):
                    return None
                return merge_mod.apply_merge(s, pair[0], pair[1], c,
                                             lambda cand, why: cand_mod.retire(s, cand, c, why))
            self.transaction(f"merge {pair}", _merge)
        # 3) Terfi kararları
        do_p, drop_p = promo_mod.decide_promotions(self.state)
        for iid in drop_p:
            self.state.nodes[iid].promotion = None
        for iid in do_p:
            if iid in self.state.nodes:
                self.transaction(f"promote {iid}", lambda s, iid=iid: promo_mod.apply_promotion(s, iid, c))
        # 4) Denetim araması: çözülmemiş kayıtlar
        self.audit_unresolved()
        # 4b) 0.2 (P2): işareti sonradan bir kavrama bağlanan havuz kayıtları o kavrama taşınır
        if ext_of(self.cfg).links:
            self.sweep_linked_pool()
        # 5) Yeni öneriler (gölgede; üretim grafını değiştirmez)
        st = self.state
        hosts = [st.entry.id] + sorted_ids(n.id for n in st.concepts())
        for h in hosts:
            cand_mod.propose_candidates(st, h, self.rng_cluster, c)
        merge_mod.propose_merges(st, c)
        promo_mod.propose_promotions(st, c)
        # 6) Kısayollar
        self.maintain_shortcuts()
        # 7) Süre aşımı
        st = self.state
        for node in [st.entry] + st.concepts():
            node.unresolved.expire(st.seq, self.cfg.params.unresolved_timeout, st.loss)

    def audit_unresolved(self) -> None:
        """Pekiştirmedeki denetim araması: çözülmemiş karşılaşmalar yeniden aranır;
        çözülürse sahiplik yeni kanonik sahibe taşınır (ikinci kez eklenmez; 8.2)."""
        st = self.state
        c = self.cost_consolidation
        moves = []
        for holder in [st.entry] + st.concepts():
            for oid in sorted(holder.unresolved.items):
                it = holder.unresolved.items[oid]
                obs = Observation(it.observation_id, it.encounter_id, it.scene_id, it.timestamp,
                                  it.xq, it.mask, it.x)
                res = ext_mod.recognize_ext(st, obs, self.msg_ids)
                c.update({k: v for k, v in res.cost.items()})
                c["audit_queries"] += 1
                z = zone_of(res, self.cfg.params.T_recog)
                if z == STRONG and res.canonical_owner != it.assigned_to:
                    moves.append((holder.id, oid, res.canonical_owner))
                elif z == "uncertain" and res.rivals:
                    for r in res.rivals:
                        pair = tuple(sorted((res.best, r), key=id_key))
                        from .learning import _space_saving
                        _space_saving(st.entry.rival_pairs, pair, self.cfg.impl.rival_table_size)
                elif z == UNEXPLAINED and holder.id == st.entry.id:
                    moves.append((holder.id, oid, None))
        if not moves:
            return

        def _apply(s):
            changed = []
            for hid, oid, new in moves:
                holder = s.node(hid)
                if oid not in holder.unresolved.items:
                    continue
                it = holder.unresolved.pop(oid)
                if new is None:
                    from .memory import PoolItem
                    s.entry.pool.add(PoolItem(it.observation_id, it.encounter_id, it.scene_id,
                                              it.xq, it.mask), self.rng_reservoir, s.loss)
                    continue
                if new not in s.nodes:
                    continue
                changed += move_assignment(s, oid, it.assigned_to, new, it.xq, it.mask, c)
            from .indexing import propagate_envelopes
            if changed:
                propagate_envelopes(s, [x for x in changed if x in s.nodes], c)
        self.transaction("audit-moves", _apply)

    def sweep_linked_pool(self) -> None:
        st = self.state
        c = self.cost_consolidation
        reserved = {it.observation_id for cd in st.candidates.values() for it in cd.members}
        moves = [(it, ext_mod.resolve_link(st, it.link)) for it in st.entry.pool.items
                 if getattr(it, "link", None) is not None and it.observation_id not in reserved]
        moves = [(it, cid) for it, cid in moves if cid is not None]
        if not moves:
            return

        def _apply(s):
            changed = []
            for it, cid in moves:
                if cid not in s.nodes:
                    continue
                s.entry.pool.remove_ids({it.observation_id})
                changed += move_assignment(s, it.observation_id, s.entry.id, cid, it.xq, it.mask, c)
                s.concept(cid).active_sample.add(it, self.rng_reservoir, s.loss)
            from .indexing import propagate_envelopes
            if changed:
                propagate_envelopes(s, [x for x in changed if x in s.nodes], c)
        self.transaction("link-sweep", _apply)

    def bind_link(self, token: str, cid: str) -> str:
        """0.2 (P2): var olan bir kavrama "aynı şey" işareti bağlar. İşaret başka bir
        kavrama bağlıysa iki kavram birleştirilir (eşitliği kullanıcı bildirmiştir).
        İşaretin bağlandığı güncel kavram kimliğini döndürür."""
        if not ext_of(self.cfg).links:
            raise ValueError("Ext.links kapalı")
        st = self.state
        cid = st.ids.resolve(cid)
        if cid not in st.nodes:
            raise KeyError(cid)
        other = ext_mod.resolve_link(st, token)
        old = ext_mod.token_of(st, cid)
        if other is not None and other != cid:
            if not merge_mod.eligible_now(st, cid, other, explicit=True):
                raise ValueError("Bağlı kavramlar birleştirilemiyor.")
            c = self.cost_consolidation

            def _merge(s):
                for pair in [pr for pr in s.merge_trials if cid in pr or other in pr]:
                    s.merge_trials.pop(pair)
                return merge_mod.apply_merge(s, cid, other, c,
                                             lambda cand, why: cand_mod.retire(s, cand, c, why))
            cid = self.transaction(f"link-merge {cid}+{other}", _merge)
        if old is not None and old != token:
            ext_mod.links_of(self.state).pop(old, None)
        ext_mod.links_of(self.state)[token] = cid
        return cid

    def maintain_shortcuts(self) -> None:
        st = self.state
        p, im = self.cfg.params, self.cfg.impl
        e = st.entry
        drop, add = [], []
        for x, link in e.shortcuts.items():
            gone = x not in st.nodes or not st.concept(x).semantic_parents
            bad = link.trials >= im.shortcut_drop_trials and link.successes / link.trials < im.shortcut_drop_rate
            if gone or bad:
                drop.append((x, bad))
        free = p.shortcut_quota - (len(e.shortcuts) - len(drop))
        dropped = {x for x, _ in drop}
        for x in sorted(e.hit_tracker, key=lambda k: (-e.hit_tracker[k], id_key(k))):
            if free <= 0:
                break
            if (x in st.nodes and st.concept(x).semantic_parents and x not in e.shortcuts
                    and x not in dropped and e.hit_tracker[x] >= im.shortcut_min_hits
                    and st.seq - e.shortcut_banned.get(x, -10 ** 12) >= p.cooldown):
                add.append(x)
                free -= 1
        for k in list(e.hit_tracker):
            e.hit_tracker[k] //= 2
            if e.hit_tracker[k] == 0:
                del e.hit_tracker[k]
        if not drop and not add:
            return

        def _apply(s):
            E = s.entry
            for x, bad in drop:
                if x in E.routing_table:
                    E.routing_table.remove(x)
                if x in s.nodes:
                    s.node(x).routing_parents.pop(E.id, None)
                del E.shortcuts[x]
                if bad:
                    E.shortcut_banned[x] = s.seq
            for x in add:
                X = s.concept(x)
                E.routing_table.set(x, X.envelope)
                X.routing_parents[E.id] = None
                E.shortcuts[x] = LinkCounter()
            self.cost_consolidation["shortcut_changes"] += len(drop) + len(add)
        self.transaction("shortcuts", _apply)

    # ------------------------------------------------------------------ hatırlama
    def recall_associations(self, cid: str, rings: int = 1, mode: str = "DIRECT"):
        return recall_associations(self.state, cid, self.cost_recall, rings, mode)

    def recall_episodes(self, cid: str):
        return recall_episodes(self.state, cid, self.cost_recall)

    # ------------------------------------------------------------------ yardımcı
    def n_concepts(self) -> int:
        return self.state.n_concepts()
