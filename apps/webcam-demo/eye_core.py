"""NRA webcam denemesi — "gerçek göz" için çekirdek: ``core.DemoBrain``'in 64 sayılık gözle çalışan türü.

``core.py`` ve sekiz sayılık düzeneğin belleği (``durum.pkl``) değişmez; bu deneme kendi dosyasını tutar
(``goz_durum.pkl``). NRA'nın kendisi (``nra`` paketi) aynıdır; yalnızca gelen sayıların sayısı ve kaynağı farklıdır.

Ayar farkı (yalnızca bu deneme için, şartnamenin dondurulmuş değeri DEĞİL): aynı anda sınanan aday kotası 8 yerine 64.
Vekil veriyle ölçümde (16 Kasım 2026) 64 sayılık gözle alt tür adayları çok kolay oluştu ve sekiz yuva yaklaşık
200 gösterimde doldu; kota 64 iken 18 nesnenin hepsi öğrenildi.
"""
from __future__ import annotations

import os
import pickle
import time
import copy
import json

import numpy as np

from core import DEMO_IMPL, DEMO_PARAMS, MAX_THUMBS, SPEC_PARAMS, DemoBrain, ThumbStore
from nra import Config
from nra import extensions as nra_ext

import sys
# Memory files saved before 16 December 2026 name this module by its old file name, goz_core.
sys.modules.setdefault("goz_core", sys.modules[__name__])
from nra.config import Ext
from nra.model import background_base_prior
from nra.schema import EncounterRecord, FeatureSchema
from nra.system import System
from visual_memory import VisualMemory

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(HERE, "goz_durum.pkl")
SAMPLES_BIN = os.path.join(HERE, "goz_ornekler.f32")      # her gösterimin ve sorunun 2048 ham sayısı (ölçüm için)
SAMPLES_IDX = os.path.join(HERE, "goz_ornekler.jsonl")    # her satırın ne olduğu
THUMB_DIR = os.path.join(HERE, "goz_resimler")            # gösterimlerin küçük resimleri (sekiz sayılık düzeneğinkinden ayrı)
THUMBS = ThumbStore(THUMB_DIR)
GOZ_PARAMS = dict(DEMO_PARAMS, candidate_quota=64)
# 0.2 önerileri (NRA_Iyilestirme_Onerisi.md; 22 Kasım 2026'da onaylandı). Bu düzenekte açık olanlar,
# geliştirme ölçümünde kabul ölçütünü geçenlerdir: P2 (ad = "aynı şey" işareti), P3 (geçici kavram),
# P4 (aday süre aşımı, orantılı kota, büyük havuz, toplaşmalı kümeleme) ve P6 (güçlü arka plan önseli:
# referans, kalibrasyon evreninin 50 sözde-gözlemiyle başlar). P1 ve P5 çekirdekte vardır ama burada kapalıdır.
GOZ_EXT = dict(links=True, provisional=True, cand_global_timeout=200, cand_quota_dynamic=True,
               entry_pool_quota=512, cluster_k_dynamic=True, cluster_method="agglo")
GOZ_BG = dict(bg_lam0=50.0, bg_a0=50.0, bg_b0=50.0)
GOZ_V02 = "0.2-p2-p3-p4a-p6g50"
# Uzlaşma kuralı: örnek belleği "emin değilim" derken NRA aynı adı "tanıyorum" diyorsa sonuç "tanıyorum"
# olur. Final sınamada (48 adlı nesne) doğru tanımayı %53'ten %87'ye çıkardı, ama hiç öğretilmemiş
# nesnelerde yanlış "tanıyorum" oranını %3'ten %47'ye çıkardı. Paketteki maddelerin dışında bir kural
# olduğu için VARSAYILAN KAPALIDIR; açmak belge sahibinin kararıdır.
NRA_AGREEMENT_UPGRADE = False


def link_token(name) -> str | None:
    t = (name or "").strip().casefold()
    return t or None


class GozBrain(DemoBrain):
    thumb_store = THUMBS          # denemenin kendi resim klasörü; sınıf özelliği olduğu için duruma yazılmaz

    def __init__(self, dim: int, calib_id: str, seed: int = 1, v02: bool = True):
        self.dim = int(dim)
        self.calib_id = str(calib_id)
        self.schema = FeatureSchema.make(self.dim, 0)
        self.cfg = (Config(seed=seed).with_params(**GOZ_PARAMS).with_impl(**dict(DEMO_IMPL, **GOZ_BG))
                    .with_ext(**GOZ_EXT))
        if not v02:                                  # 0.1.0 ayarı (eski kayıtların ve regresyon testinin hali)
            self.cfg = Config(seed=seed).with_params(**GOZ_PARAMS).with_impl(**DEMO_IMPL)
        self.system = System(self.schema, self.cfg)
        self.v02 = GOZ_V02 if v02 else None
        self.link_names: dict[str, str] = {}       # işaret → kullanıcının yazdığı ad
        self.names: dict[str, str] = {}
        self.next_obs = 1
        self.scene_id = 1
        self.in_scene = 0
        self.log: list[str] = []
        self.seen_decisions = 0
        self.visual_memory = VisualMemory()

    # ------------------------------------------------------------------ 0.2 yükseltmesi ve işaretler
    def upgrade(self) -> bool:
        """Eski kayıttan yüklenen durumu 0.2 ayarına geçirir (bir kez). Kavramlar, sayaçlar ve
        örnek belleği olduğu gibi kalır; değişen: uzantı bayrakları, arka planın taban önseli,
        havuz kotası ve adların "aynı şey" işaretine bağlanması."""
        if getattr(self, "v02", None) == GOZ_V02:
            return False
        import dataclasses
        old = self.cfg
        cfg = Config(params=old.params, rules=old.rules, impl=dataclasses.replace(old.impl, **GOZ_BG),
                     seed=old.seed, ext=Ext(**GOZ_EXT))
        st = self.system.state
        self.cfg = self.system.cfg = st.cfg = cfg
        st.background.base_prior = background_base_prior(self.schema, cfg.impl)
        st.background._pred = None
        st.entry.pool.quota = int(GOZ_EXT["entry_pool_quota"])
        links = nra_ext.links_of(st)
        self.link_names = dict(getattr(self, "link_names", {}))
        for cid in sorted(self.names):
            t = link_token(self.names[cid])
            if t and cid in st.nodes and t not in links:
                links[t] = cid
                self.link_names[t] = self.names[cid]
        self.v02 = GOZ_V02
        return True

    def _sync_link_names(self) -> None:
        if not getattr(self, "v02", None):
            return
        st = self.system.state
        for t in sorted(nra_ext.links_of(st)):
            cid = nra_ext.resolve_link(st, t)
            if cid is not None and t in self.link_names:
                self.names[cid] = self.link_names[t]

    def label(self, cid) -> str:
        cand = self.system.state.candidates.get(cid) if cid is not None else None
        t = getattr(cand, "link", None)
        if t is not None and t in getattr(self, "link_names", {}):
            return f"“{self.link_names[t]}”"
        return super().label(cid)

    def _nra_answer(self, out) -> dict:
        """NRA'nın kendi cevabı (örnek belleğinden bağımsız), sayfada yan yana göstermek için."""
        st = self.system.state
        cid = out.get("reported") or out.get("best")
        prov = out.get("provisional")
        name = ""
        if out.get("tone") == "known":
            if prov is not None and out.get("status") == "NO_MATCH":
                cand = st.candidates.get(prov)
                name = getattr(self, "link_names", {}).get(getattr(cand, "link", None), "")
            elif cid is not None:
                cid = st.ids.resolve(cid) if cid in st.ids.status else cid
                name = self.names.get(cid, "")
        tone = out.get("tone", "unknown")
        what = self.label(prov if (prov is not None and out.get("status") == "NO_MATCH") else cid)
        text = {"known": f"tanıyorum, {what}" + (" (geçici)" if prov is not None and out.get("status") == "NO_MATCH" else ""),
                "unsure": f"emin değilim, {what} olabilir", "unknown": "tanımıyorum"}[tone]
        return {"tone": tone, "name": name, "text": text, "via": out.get("via", "model"),
                "provisional": bool(prov is not None and out.get("status") == "NO_MATCH")}

    def import_visual_samples(self, eye) -> int:
        """Recover training embeddings from an older state, never query rows.

        Only samples assigned to a named NRA concept are imported: unassigned
        views cannot safely inherit the user's label. Original files stay intact.
        """
        if hasattr(self, "visual_memory"):
            return 0
        memory = VisualMemory()
        if os.path.exists(SAMPLES_BIN) and os.path.exists(SAMPLES_IDX):
            rows = os.path.getsize(SAMPLES_BIN) // (VisualMemory.DIM * 4)
            if rows:
                raw = np.memmap(SAMPLES_BIN, mode="r", dtype="<f4", shape=(rows, VisualMemory.DIM))
                audit = self.system.state.audit
                owners = {int(audit.obs[i]): audit.assign[i] for i in range(audit.n)}
                seen = set()
                with open(SAMPLES_IDX, encoding="utf-8") as f:
                    for line in f:
                        item = json.loads(line)
                        obs, row = item.get("obs"), item.get("row")
                        cid = owners.get(obs)
                        if (item.get("kind") not in ("ogret", "ogret-kendiliginden") or obs in seen
                                or cid not in self.names or not isinstance(row, int) or not 0 <= row < rows):
                            continue
                        # A stale sidecar from a reset must not label a different image.
                        i = audit.row[obs]
                        vector = self._scale(eye.reduce(raw[row]))
                        if not np.allclose(vector, audit.xq[i] * self.schema.resolution, atol=self.schema.resolution):
                            continue
                        memory.learn(raw[row], obs, self.names[cid], concept=cid)
                        seen.add(obs)
                del raw
        self.visual_memory = memory
        return sum(o["count"] for o in memory.objects.values())

    def _visual_result(self, out, embedding):
        nra = self._nra_answer(out)
        out["nra"] = nra
        match = self.visual_memory.match(embedding)
        oid = match["object"]
        if match["tone"] == "unknown":
            if self._forgotten_answer(out):        # silinen bir nesneden doğan kavram artık cevap vermez
                out.update(tone="unknown", best=None, reported=None, provisional=None, status="NO_MATCH",
                           message="Bunu tanımıyorum.")
                out["nra"] = self._nra_answer(out)
            return out
        label = self.visual_memory.label(oid)
        known = match["tone"] == "known"
        source = "visual"
        obj_name = self.visual_memory.objects[oid]["name"]
        if (not known and getattr(self, "agreement_upgrade", NRA_AGREEMENT_UPGRADE) and nra["tone"] == "known" and nra["name"]
                and link_token(nra["name"]) == link_token(obj_name)):
            known, source = True, "visual+nra"       # iki yol aynı adı veriyor
        out.update(tone="known" if known else match["tone"], best=oid, reported=oid if known else None,
                   status="COMPLETED" if known else "VISUAL_UNCERTAIN", evidence=None,
                   recognition_source="visual", agreement=source, object_label=label, similarity=match["similarity"],
                   message=f'Bunu tanıyorum: “{label}”.' if known else f'Emin değilim: “{label}” olabilir. Adını seçerek birkaç açı daha öğretin.')
        return out

    def recognize_image(self, vec, embedding):
        VisualMemory.normalize(embedding)
        return self._visual_result(super().recognize(vec), embedding)

    def observe_image(self, vec, embedding, name="", auto=False, thumb=None):
        # Validate and prepare before NRA consumes an observation id.
        memory = copy.deepcopy(self.visual_memory)
        oid = memory.learn(embedding, self.next_obs, name)
        # 0.2 (P2): kullanıcının yazdığı ad = "aynı şey" işareti (yalnızca 0.2 ayarındaki durumda)
        token = link_token(name) if getattr(self, "v02", None) else None
        if token is not None:
            self.link_names[token] = VisualMemory.clean_name(name)
        self._link = token
        try:
            out = super().observe(vec, auto=auto, thumb=thumb)
        finally:
            self._link = None
        if not out["ok"]:
            return out
        self._sync_link_names()
        self.visual_memory = memory
        # observe() reports the pre-learning answer; the UI needs the current one.
        current = self.recognize_image(vec, embedding)
        for key in ("tone", "best", "reported", "status", "evidence", "visited", "message",
                    "recognition_source", "object_label", "similarity", "nra", "agreement", "provisional", "via"):
            if key in current:
                out[key] = current[key]
        out["objects"] = memory.status()
        out["learned_object"] = oid
        count = len(memory.objects[oid]["vectors"])
        if count < memory.MIN_SAMPLES:
            out["message"] = f'“{memory.label(oid)}” için örnek kaydedildi ({count}/{memory.MIN_SAMPLES}). Biraz farklı açıdan tekrar gösterin.'
        return out

    def _forgotten_answer(self, out) -> bool:
        gone = getattr(self, "forgotten", None)
        if not gone:
            return False
        st = self.system.state
        for cid in (out.get("reported"), out.get("best")):
            if cid is not None:
                cid = st.ids.resolve(cid) if cid in st.ids.status else cid
                if cid in gone:
                    return True
        return False

    def forget_object(self, oid):
        """Kullanıcının sildiği nesneyi unutur.

        NRA kavramları silinemez (şartname: kavram unutma yoktur); bu yüzden gösterimlerinin en az yarısı bu
        nesneden gelen kavramlar susturulur: artık cevap olarak bildirilmez ve listede görünmez. Nesnenin ve
        susturulan kavramların kayıtlı resimleri de silinir.
        """
        record = self.visual_memory.forget(str(oid))
        mine = set(int(o) for o in record["observations"])
        st, aud = self.system.state, self.system.state.audit
        per, own = {}, {}
        for i in range(aud.n):
            o, cid = int(aud.obs[i]), aud.assign[i]
            per[cid] = per.get(cid, 0) + 1
            if o in mine:
                own[cid] = own.get(cid, 0) + 1
        for d in st.decisions:                      # doğum anındaki üyeler de sayılır
            if d["op"] == "birth" and mine & set(d.get("members", [])):
                cid = st.ids.resolve(d["concept"]) if d["concept"] in st.ids.status else d["concept"]
                own.setdefault(cid, 1); per.setdefault(cid, 1)
        silenced = {cid for cid, k in own.items() if cid in st.nodes and cid != st.entry.id and 2 * k >= per[cid]}
        self.forgotten = getattr(self, "forgotten", set()) | silenced
        for cid in silenced:
            self.names.pop(cid, None)
        removed = 0
        store = getattr(self, "thumb_store", None)
        if store is not None:
            drop = set(mine)
            for i in range(aud.n):
                if aud.assign[i] in silenced:
                    drop.add(int(aud.obs[i]))
            for d in st.decisions:
                if d["op"] == "birth" and (st.ids.resolve(d["concept"]) if d["concept"] in st.ids.status else d["concept"]) in silenced:
                    drop |= set(int(o) for o in d.get("members", []))
            have = store.ids()
            for o in drop & have:
                store.remove(o)
                removed += 1
        name = record["name"] or str(oid).replace("OBJECT_", "nesne ")
        self.log.append(f"“{name}” silindi ({len(mine)} örnek, {removed} resim).")
        return {"ok": True, "message": f"“{name}” silindi.", **self.status()}

    def set_object_name(self, oid, name):
        self.visual_memory.rename(oid, name)
        return {"ok": True, "message": "Nesnenin adı kaydedildi.", **self.status()}

    def set_name(self, cid, name):
        out = super().set_name(cid, name)
        if out["ok"] and getattr(self, "v02", None):
            st = self.system.state
            token = link_token(name)
            old = nra_ext.token_of(st, cid)
            if token is None:
                if old is not None:
                    del nra_ext.links_of(st)[old]
            else:
                self.link_names[token] = self.names[cid]
                try:
                    new = self.system.bind_link(token, cid)   # aynı adı taşıyan başka kavram varsa birleşir
                except AssertionError as e:
                    self.log.append(f"Bir yapısal değişiklik reddedildi: {str(e)[:120]}")
                    new = cid
                    nra_ext.links_of(self.system.state)[token] = cid
                if new != cid:
                    self.names[new] = self.link_names[token]
                    self._new_events()
                self._sync_link_names()
        if out["ok"]:
            for obj in self.visual_memory.objects.values():
                if obj.get("concept") == cid:
                    obj["name"] = self.names.get(cid, "")
            out.update(self.status())
        return out

    def _scale(self, vec) -> np.ndarray:
        z = np.asarray(vec, dtype=np.float64)
        if z.shape != (self.dim,) or not np.all(np.isfinite(z)):
            raise ValueError(f"{self.dim} sonlu sayı bekleniyor")
        z = np.clip(z, -15.0, 15.0)
        return np.round(z / self.schema.resolution) * self.schema.resolution

    def _record(self, vec, obs_id: int) -> EncounterRecord:
        return EncounterRecord(obs_id, obs_id, self.scene_id, time.time(), self._scale(vec),
                               np.ones(self.dim, dtype=bool), same_as=getattr(self, "_link", None))

    def status(self) -> dict:
        s = super().status()
        s["features"] = [{"key": f"g{i + 1:02d}", "label": f"göz sayısı {i + 1}"} for i in range(self.dim)]
        s["params"] = {"demo": {k: GOZ_PARAMS[k] for k in SPEC_PARAMS}, "spec": SPEC_PARAMS}
        s["eye"] = {"kind": "resnet50", "dim": self.dim, "calibration": self.calib_id}
        s["objects"] = self.visual_memory.status() if hasattr(self, "visual_memory") else []
        gone = getattr(self, "forgotten", None)
        if gone:
            s["concepts"] = [c for c in s["concepts"] if c["id"] not in gone]
        return s

    def memory(self) -> dict:
        def size(path):
            try:
                return int(os.path.getsize(path))
            except OSError:
                return 0
        try:
            info = os.stat(STATE_FILE)
            nbytes, saved = int(info.st_size), float(info.st_mtime)
        except OSError:
            nbytes, saved = 0, None
        p = self.cfg.params
        out = {"file": STATE_FILE, "bytes": nbytes, "saved": saved, "pool_max": int(p.reservoir_quota),
               "candidates_max": int(p.candidate_quota), "trial_window": int(p.trial_window),
               "samples_file": SAMPLES_BIN, "samples_bytes": size(SAMPLES_BIN) + size(SAMPLES_IDX)}
        if self.thumb_store is not None:
            n, total = self.thumb_store.total()
            out["thumbs"] = {"count": n, "bytes": total, "max": MAX_THUMBS, "folder": self.thumb_store.folder}
        return out

    def save(self, path: str = STATE_FILE) -> None:
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            pickle.dump(self, f)
        os.replace(tmp, path)

    @staticmethod
    def load(path: str = STATE_FILE) -> "GozBrain":
        with open(path, "rb") as f:
            obj = pickle.load(f)
        if not isinstance(obj, GozBrain):
            raise TypeError("beklenmeyen durum dosyası")
        return obj
