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
from nra.adaptive import AdaptiveReadout
from nra import extensions as nra_ext
from nra.experience import ExpConfig, ExperienceLayer, apply_ops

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
GOZ_EXT = dict(links=True, link_exclusive=True, provisional=True, cand_global_timeout=200, cand_quota_dynamic=True,
               entry_pool_quota=512, cluster_k_dynamic=True, cluster_method="agglo")
GOZ_BG = dict(bg_lam0=50.0, bg_a0=50.0, bg_b0=50.0)
GOZ_V02 = "0.2-p2x-p3-p4a-p6g50"
# Uzlaşma kuralı: örnek belleği "emin değilim" derken NRA aynı adı "tanıyorum" diyorsa sonuç "tanıyorum"
# olur. Final sınamada (48 adlı nesne) doğru tanımayı %53'ten %87'ye çıkardı, ama hiç öğretilmemiş
# nesnelerde yanlış "tanıyorum" oranını %3'ten %47'ye çıkardı. Paketteki maddelerin dışında bir kural
# olduğu için VARSAYILAN KAPALIDIR; açmak belge sahibinin kararıdır.
NRA_AGREEMENT_UPGRADE = False
# Deneyim katmanı (nra.experience): iz belleği, hipotezler, bağ güvenilirliği, strateji, etkin soru.
# Araştırma uzantısıdır, ölçümle doğrulanmadı; VARSAYILAN KAPALIDIR. Açmak belge sahibinin kararıdır
# (sunucuyu NRA_EXPERIENCE=1 ile başlatmak ya da ``brain.enable_experience()``).
EXPERIENCE_SESSION_GAP = float(os.environ.get("NRA_EXPERIENCE_GAP", "600"))   # sn; bu kadar sessizlik yeni oturum sayılır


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
        self.adaptive = AdaptiveReadout() if v02 and os.getenv("NRA_ADAPTIVE") == "1" else None

    # ------------------------------------------------------------------ deneyim katmanı (varsayılan kapalı)
    def enable_experience(self, cfg: ExpConfig | None = None) -> bool:
        """Deneyim katmanını açar. Var olan kavramlar ve bellek değişmez; katman bundan sonraki
        gösterimleri izler. İşaretler (``Ext.links``) kapalıysa katman çekirdeğe hiçbir şey bildiremez."""
        if getattr(self, "experience", None) is not None:
            return False
        self.experience = ExperienceLayer(cfg or ExpConfig())
        self._exp_last_t = None
        self.log.append("Deneyim katmanı açıldı (araştırma uzantısı).")
        return True

    def disable_experience(self) -> bool:
        if getattr(self, "experience", None) is None:
            return False
        self.experience = None
        self.log.append("Deneyim katmanı kapatıldı; öğrendiği kimlikler silindi, NRA kavramları duruyor.")
        return True

    def _exp_apply(self, ops) -> dict:
        if not ops:
            return {}
        try:
            done = apply_ops(self.system, ops)
        except AssertionError as e:                    # çekirdek değişmez denetimi bir adımı reddetti (INV-12)
            self.log.append(f"Bir yapısal değişiklik reddedildi: {str(e)[:120]}")
            return {"rejected": True}
        self._sync_link_names()
        self._new_events()
        return done

    def _exp_frame(self, embedding, obs_id: int, token) -> None:
        exp = getattr(self, "experience", None)
        if exp is None:
            return
        now = time.time()
        last = getattr(self, "_exp_last_t", None)
        if last is not None and now - last > EXPERIENCE_SESSION_GAP:
            self._exp_apply(exp.close_trace("timeout"))
            exp.new_session()
        self._exp_last_t = now
        self._exp_apply(exp.frame(np.asarray(embedding, dtype=np.float64), obs_id, now, name=token, gap_break=False))

    def _exp_name_takes_over(self, token, out) -> None:
        """Kavramın tek işaret yuvası vardır. Katmanın işaretini taşıyan bir kavramı NRA bu gösterimde
        güçlü biçimde tanıdıysa ve kullanıcı ad yazdıysa, ad katmanın işaretinin yerini alır
        (katman kapalıyken ad o kavrama zaten bağlanırdı)."""
        exp = getattr(self, "experience", None)
        if exp is None or token is None:
            return
        st = self.system.state
        cid, ev = out.get("best"), out.get("evidence")
        if (cid is None or cid not in st.nodes or out.get("status") != "COMPLETED" or ev is None
                or ev < self.cfg.params.T_recog or nra_ext.resolve_link(st, token) is not None):
            return
        old = nra_ext.token_of(st, cid)
        if old is not None and old.startswith("exp:"):
            self._exp_apply([("bind", token, old)])
            exp.adopt(old, token)

    def close_scene(self) -> dict:
        exp = getattr(self, "experience", None)
        if exp is not None:                            # sahne sınırı = iz sınırı (sınırı kullanıcı ya da sayfa verir)
            self._exp_apply(exp.close_trace("button"))
        return super().close_scene()

    def experience_answer(self, qid, yes) -> dict:
        exp = getattr(self, "experience", None)
        if exp is None:
            return {"ok": False, "message": "Deneyim katmanı kapalı.", **self.status()}
        self._exp_apply(exp.answer(int(qid), None if yes is None else bool(yes)))
        return {"ok": True, "message": "Yanıt kaydedildi.", **self.status()}

    def experience_undo(self, event_id) -> dict:
        exp = getattr(self, "experience", None)
        if exp is None:
            return {"ok": False, "message": "Deneyim katmanı kapalı.", **self.status()}
        ev = next((e for e in exp.journal if e["id"] == int(event_id)), None)
        was = bool(ev and ev.get("undone"))
        done = self._exp_apply(exp.undo(int(event_id)))
        if ev is None or was or not ev.get("undone"):
            return {"ok": False, "message": "Bu karar geri alınamaz ya da zaten geri alındı.", **self.status()}
        left = "" if done.get("untagged") else " NRA'nın bu bağla öğrendiği gösterimler kavramda kalır (kavram bölme yoktur)."
        return {"ok": True, "message": "Bağ geri alındı." + left, **self.status()}

    def experience_status(self) -> dict | None:
        exp = getattr(self, "experience", None)
        if exp is None:
            return None
        out = json.loads(json.dumps(exp.status(), default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
        out["links"] = self._exp_links(exp)
        return out

    @staticmethod
    def _exp_links(exp, limit: int = 8) -> list:
        """Katmanın sormadan kurduğu, hâlâ geri alınabilir bağlar (en yenisi önce). Her biri için
        bağlanan gösterimin ve bağlandığı kimliğin birer gösterim numarası verilir; sayfa resimlerini gösterir."""
        out = []
        for ev in reversed(exp.journal):
            if len(out) >= limit:
                break
            if ev.get("undone") or ev["kind"] != "link":   # yanıtla ya da adla kurulan bağlar burada gösterilmez
                continue
            ident = exp.ids.get(ev.get("identity"))
            moved = [ev["trace"]]
            if ident is None:
                continue
            new = [ident.traces[t] for t in moved if t in ident.traces and ident.traces[t].obs_ids]
            if not new:
                continue
            old = [r for t, r in ident.traces.items() if t not in moved and r.obs_ids and r.seq < new[-1].seq]
            if not old:                                    # bağlandığı izler bellekten düşmüş
                continue
            out.append({"event": ev["id"], "obs": int(new[-1].obs_ids[-1]),
                        "target_obs": int(max(old, key=lambda r: r.seq).obs_ids[-1]), "target_name": ident.name})
        return out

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

    def name_of(self, cid) -> str:
        """Kavramın ya da adayın adı; kendi adı yoksa en yakın adlı atasınınki.

        NRA adlı bir kavramı kendiliğinden alt kavramlara böler ("kupa" → kupanın yandan görünüşü). Alt kavram da
        aynı nesnedir. En yakın adlı atalar farklı adlar taşıyorsa hangi nesne olduğu belli değildir: boş döner."""
        st = self.system.state
        cand = st.candidates.get(cid) if cid is not None else None
        if cand is not None:
            t = getattr(cand, "link", None)
            if t is not None:
                return getattr(self, "link_names", {}).get(t, "")
            cid = cand.host
        level, seen = [cid], set()
        while level:
            level = [st.ids.resolve(c) if c in st.ids.status else c for c in level]
            found = {self.names[c] for c in level if self.names.get(c)}
            if found:
                return found.pop() if len(found) == 1 else ""
            seen.update(level)
            level = [p for c in level if c in st.nodes and c != st.entry.id
                     for p in st.concept(c).semantic_parents if p not in seen]
        return ""

    def label(self, cid) -> str:
        name = self.name_of(cid)
        return f"“{name}”" if name else super().label(cid)

    def _sentence(self, res, zone):
        # Aynı nesnenin alt kavramları birbirine rakip sayılmaz: hepsi aynı cevabı verir.
        if res.status == "COMPLETED" and res.rivals:
            name = self.name_of(res.best)
            if name and all(self.name_of(c) == name for c in [res.reported or res.best, *res.rivals]):
                return "known", f"Bunu tanıyorum: “{name}”."
        return super()._sentence(res, zone)

    def _nra_answer(self, out) -> dict:
        """NRA'nın kendi cevabı (örnek belleğinden bağımsız), sayfada yan yana göstermek için."""
        cid = out.get("reported") or out.get("best")
        prov = out.get("provisional")
        name = ""
        if out.get("tone") == "known":
            if prov is not None and out.get("status") == "NO_MATCH":
                name = self.name_of(prov)
            elif cid is not None:
                name = self.name_of(cid)
        tone = out.get("tone", "unknown")
        if out.get("via") == "adaptive":
            return {"tone": "unsure", "name": "", "text": out["message"],
                    "via": "adaptive", "provisional": prov is not None}
        if out.get("via") == "provisional_tie":
            return {"tone": "unsure", "name": "", "text": "geçici adayları ayırt edemiyorum",
                    "via": "provisional_tie", "provisional": True}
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

    def _visual_result(self, out, embedding, *, match=None):
        if self._forgotten_answer(out):
            out.update(tone="unknown", best=None, reported=None, provisional=None, status="NO_MATCH",
                       message="Bunu tanımıyorum.")
        nra = self._nra_answer(out)
        out["nra"] = nra
        if match is None:
            match = self.visual_memory.match(embedding)
        oid = match["object"]
        if match["tone"] == "unknown":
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
        return self._visual_result(self.recognize(vec), embedding)

    def recognize(self, raw):
        out = super().recognize(raw)
        model = getattr(self, "adaptive", None)
        if model is not None and os.getenv("NRA_ADAPTIVE") == "1":
            return self._review(out, raw, model)
        return out

    def _review(self, out, raw, model):
        if out.get("tone") != "known":
            return out
        token = link_token(self._nra_answer(out)["name"])
        if not token:
            return out
        active = {link_token(obj["name"]): oid for oid, obj in self.visual_memory.objects.items()
                  if obj["name"]}
        verdict = model.assess(active.get(token), self._scale(raw), active.values())
        if verdict is not None:
            out["review"] = verdict
            if verdict["veto"]:
                out.update(tone="unsure", via="adaptive", reported=None,
                           message="Emin değilim. Öğrenilen örnekler bu kararı yeterince desteklemiyor.")
        return out

    def observe_image(self, vec, embedding, name="", auto=False, thumb=None):
        # Validate and prepare before NRA consumes an observation id.
        memory = copy.copy(self.visual_memory)
        memory.objects = {k: {**o, "vectors": list(o["vectors"]), "observations": list(o["observations"]),
                              "all_obs": list(o.get("all_obs", o["observations"]))}
                          for k, o in self.visual_memory.objects.items()}
        oid = memory.learn(embedding, self.next_obs, name)
        # 0.2 (P2): kullanıcının yazdığı ad = "aynı şey" işareti (yalnızca 0.2 ayarındaki durumda)
        token = link_token(memory.objects[oid]["name"]) if (name or "").strip() and getattr(self, "v02", None) else None
        scene = self.scene_id
        self._link = token
        try:
            out = super().observe(vec, auto=auto, thumb=thumb)
        finally:
            self._link = None
        if not out["ok"]:
            return out
        if token is not None:
            previous = self.visual_memory.objects.get(oid)
            if previous and not previous["name"] and not nra_ext.resolve_link(self.system.state, token):
                self._attach_name(memory.objects[oid], token)
            self.link_names[token] = memory.objects[oid]["name"]
            if getattr(self, "adaptive", None) is not None and not auto and os.getenv("NRA_ADAPTIVE") == "1":
                self.adaptive.learn(oid, self._scale(vec), scene)
        self._sync_link_names()
        self.visual_memory = memory
        try:                                           # katmandaki bir hata öğretimi ve kaydı engellemesin
            self._exp_name_takes_over(token, out)
            self._exp_frame(embedding, out["obs"], token)
        except Exception as e:
            self.log.append(f"Deneyim katmanı bu gösterimi işleyemedi: {type(e).__name__}: {str(e)[:100]}")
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
        if getattr(self, "adaptive", None) is not None:
            self.adaptive.profiles.pop(str(oid), None)
        mine = set(map(int, record.get("all_obs", record["observations"])))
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
        token = link_token(record["name"])
        root = nra_ext.resolve_link(st, token)
        protected, pending = set(), []
        for cid, label in self.names.items():
            if cid in st.ids.status:
                cid = st.ids.resolve(cid)
            if label and link_token(label) != token and cid in st.nodes:
                pending.append(cid)
        for t in list(nra_ext.links_of(st)):
            other = nra_ext.resolve_link(st, t)
            if other and t != token:
                pending.append(other)
        # Protect other families, stopping at the deleted branch. A named child
        # is also a starting point, even when its parent is being deleted.
        while pending:
            other = pending.pop()
            if other == root or other in protected:
                continue
            protected.add(other)
            pending.extend(st.concept(other).semantic_children)
        silenced -= protected
        if token and getattr(self, "v02", None):
            from nra import candidates
            if root:
                silenced.update(({root} | st.descendants(root)) - protected)
            nra_ext.links_of(st).pop(token, None)
            self.link_names.pop(token, None)
            for cid, cand in list(st.candidates.items()):
                if cand.link == token or (not cand.link and cand.host in silenced):
                    candidates.retire(st, st.candidates.pop(cid), self.system.cost_consolidation, "forgotten")
        st.entry.pool.remove_ids(mine | {it.observation_id for it in st.entry.pool.items
                                        if token and getattr(it, "link", None) == token})
        self.forgotten = getattr(self, "forgotten", set()) | silenced
        st.inactive_concepts = self.forgotten.copy()
        for cid in silenced:
            self.names.pop(cid, None)
        removed = 0
        store = getattr(self, "thumb_store", None)
        if store is not None:
            retained = {int(o) for obj in self.visual_memory.objects.values()
                        for o in obj.get("all_obs", obj["observations"])}
            drop = set(mine)
            for i in range(aud.n):
                if aud.assign[i] in silenced and int(aud.obs[i]) not in retained:
                    drop.add(int(aud.obs[i]))
            for d in st.decisions:
                if d["op"] == "birth" and (st.ids.resolve(d["concept"]) if d["concept"] in st.ids.status else d["concept"]) in silenced:
                    drop |= set(int(o) for o in d.get("members", []))
            have = store.ids()
            for o in (drop - retained) & have:
                store.remove(o)
                removed += 1
        name = record["name"] or str(oid).replace("OBJECT_", "nesne ")
        self.log.append(f"“{name}” silindi ({len(mine)} örnek, {removed} resim).")
        return {"ok": True, "message": f"“{name}” silindi.", **self.status()}

    def _attach_name(self, obj, token):
        """Only bind roots supported exclusively by this object's observations."""
        st = self.system.state
        mine = set(obj.get("all_obs", obj["observations"]))
        owners = {}
        for i in range(st.audit.n):
            cid = st.audit.assign[i]
            if cid in st.ids.status:
                cid = st.ids.resolve(cid)
            if cid in st.nodes and cid != st.entry.id:
                owners.setdefault(cid, set()).add(int(st.audit.obs[i]))
        for d in st.decisions:
            if d["op"] == "birth" and d["concept"] in st.ids.status:
                cid = st.ids.resolve(d["concept"])
                if cid in st.nodes:
                    owners.setdefault(cid, set()).update(d.get("members", ()))
        eligible = {cid for cid, ids in owners.items() if ids and ids <= mine
                    and cid not in getattr(self, "forgotten", ())
                    and not self.name_of(cid) and nra_ext.link_free(st, cid)}
        roots = [c for c in eligible if not (st.ancestors(c) & eligible)]
        self.link_names[token] = obj["name"]
        if len(roots) == 1:
            cid = roots[0]
            nra_ext.links_of(st)[token] = cid
            self.names[cid] = obj["name"]
            obj["concept"] = cid
        else:
            for cand in st.candidates.values():
                if (cand.host == st.entry.id and not cand.link and cand.members
                        and all(it.observation_id in mine for it in cand.members)):
                    cand.link = token
        for item in st.entry.pool.items:
            if item.observation_id in mine and not getattr(item, "link", None):
                item.link = token

    def set_object_name(self, oid, name):
        obj = self.visual_memory.objects.get(oid, {})
        old = link_token(obj.get("name"))
        new = link_token(VisualMemory.clean_name(name))
        st = self.system.state
        if getattr(self, "v02", None):
            if new and new != old and (new in self.link_names or nra_ext.resolve_link(st, new)):
                raise ValueError("Bu ad başka bir kavramda kullanılıyor.")
        self.visual_memory.rename(oid, name)
        if new and not old and getattr(self, "v02", None):
            self._attach_name(obj, new)
        if old and getattr(self, "v02", None):
            cid = nra_ext.resolve_link(st, old)
            self.link_names.pop(old, None)
            nra_ext.links_of(st).pop(old, None)
            if new:
                self.link_names[new] = obj["name"]
            if cid:
                self.names.pop(cid, None)
                if new:
                    nra_ext.links_of(st)[new] = cid
                    self.names[cid] = obj["name"]
            for item in [*st.entry.pool.items, *st.candidates.values()]:
                if getattr(item, "link", None) == old:
                    item.link = new
        return {"ok": True, "message": "Nesnenin adı kaydedildi.", **self.status()}

    def set_name(self, cid, name):
        if getattr(self, "v02", None):
            old = nra_ext.token_of(self.system.state, cid)
            for oid, obj in self.visual_memory.objects.items():
                if old and link_token(obj["name"]) == old:
                    try:
                        return self.set_object_name(oid, name)
                    except ValueError as e:
                        return {"ok": False, "message": str(e), **self.status()}
        previous = self.names.copy()
        out = super().set_name(cid, name)
        if out["ok"] and getattr(self, "v02", None):
            st = self.system.state
            token = link_token(name)
            old = nra_ext.token_of(st, cid)
            if token is None:
                if old is not None:
                    del nra_ext.links_of(st)[old]
            else:
                exp = getattr(self, "experience", None)
                if exp is not None and old is not None and old.startswith("exp:"):
                    exp.adopt(old, token)                   # katmanın kimliği de bu adı alır
                try:
                    new = self.system.bind_link(token, cid)   # aynı adı taşıyan başka kavram varsa birleşir
                except (AssertionError, ValueError) as e:
                    self.names = previous
                    return {"ok": False, "message": str(e), **self.status()}
                self.link_names[token] = self.names[cid]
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
        s["adaptive"] = getattr(self, "adaptive", None) is not None and os.getenv("NRA_ADAPTIVE") == "1"
        s["log_samples"] = os.environ.get("NRA_LOG_SAMPLES") == "1"
        s["objects"] = self.visual_memory.status() if hasattr(self, "visual_memory") else []
        s["experience"] = self.experience_status()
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
        out = {"file": STATE_FILE, "bytes": nbytes, "saved": saved, "pool_max": int(self.system.state.entry.pool.quota),
               "candidates_max": int(nra_ext.candidate_quota(self.system.state)), "trial_window": int(p.trial_window),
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
        if os.getenv("NRA_ADAPTIVE") == "1" and getattr(obj, "v02", None) and getattr(obj, "adaptive", None) is None:
            obj.adaptive = AdaptiveReadout()
        obj.system.state.inactive_concepts = set(getattr(obj, "forgotten", ()))
        return obj
