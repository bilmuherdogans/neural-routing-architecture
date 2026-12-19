"""NRA webcam deneme düzeneği — çekirdek.

Kamera burada yoktur: tarayıcı her gösterimi sekiz sayıya indirir; NRA'ya yalnızca o sayılar gider.
Bu modül sayıları NRA v0.1 simülasyonuna (``nra.System``) karşılaşma kaydı olarak verir ve yanıtı
düz Türkçe cümlelere çevirir. Kavram adları NRA'nın DIŞINDA, yalnızca bu düzenekte tutulur
(şartname 3.2: isim kimliğin parçası değildir; kelime bağlama v0.1 kapsamı dışındadır).

Sayfa her gösterimle birlikte nesnenin küçük bir resmini de yollayabilir. Resimler de adlar gibi
yalnızca sayfanın yardımıdır: NRA'ya verilmez, NRA durumuna yazılmaz; ``resimler/`` klasöründe
gösterim numarasıyla durur ve sayfada her kavramın yanında gösterilir.

Uyarı: buradaki parametreler şartnamenin dondurulmuş deney değerleri DEĞİLDİR. Canlı denemede
bir kavramın onlarca gösterim yerine birkaç gösterimle doğabilmesi için küçültülmüştür.
"""
from __future__ import annotations

import os
import pickle
import sys
import time

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "src")
sys.path.insert(0, ROOT)

from nra import Config  # noqa: E402
from nra.schema import EncounterRecord, FeatureSchema  # noqa: E402
from nra.selection import NO_MATCH  # noqa: E402
from nra.system import System  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(HERE, "durum.pkl")
THUMB_DIR = os.path.join(HERE, "resimler")
MAX_THUMB_BYTES = 20_000      # tek resmin (JPEG dosyasının) üst sınırı
MAX_THUMB_SIDE = 160          # piksel
MAX_THUMBS = 400              # klasördeki resim sayısının üst sınırı; aşılınca en eski, gösterilmeyenler silinir
THUMBS_PER_CONCEPT = 4        # sayfada kavram başına gösterilen resim
RECENT_THUMBS = 8             # "Son gösterimler" şeridi


def jpeg_size(data: bytes):
    """JPEG başlığından (genişlik, yükseklik); geçerli bir JPEG değilse None. Dış kütüphane kullanılmaz."""
    if len(data) < 12 or data[:3] != b"\xff\xd8\xff" or data[-2:] != b"\xff\xd9":
        return None
    i = 2
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker == 0xFF:                       # dolgu baytı
            i += 1
            continue
        if marker in (0x01, 0xD8) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg = int.from_bytes(data[i + 2:i + 4], "big")
        if seg < 2:
            return None
        if marker in (0xC0, 0xC1, 0xC2):         # çerçeve başlığı: yükseklik, genişlik
            if i + 9 > len(data):
                return None
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        if marker == 0xDA:                       # tarama başladı; çerçeve başlığı yok
            return None
        i += 2 + seg
    return None


class ThumbStore:
    """Gösterimlerin küçük resimleri: ``<klasör>/<gösterim no>.jpg``. NRA durumunun dışındadır.

    Yalnızca küçük JPEG kabul eder (boyut, tür ve piksel denetimi); dosya adı yalnızca gösterim numarasından
    türetilir. Klasör ilk resimde oluşur."""

    def __init__(self, folder: str):
        self.folder = folder
        self._sizes = None                       # {gösterim no: bayt}; ilk kullanımda klasörden okunur

    def _load(self) -> dict:
        if self._sizes is None:
            self._sizes = {}
            if os.path.isdir(self.folder):
                for name in os.listdir(self.folder):
                    stem, ext = os.path.splitext(name)
                    if ext == ".jpg" and stem.isdigit():
                        try:
                            self._sizes[int(stem)] = os.path.getsize(os.path.join(self.folder, name))
                        except OSError:
                            pass
        return self._sizes

    def path(self, obs: int) -> str:
        return os.path.join(self.folder, f"{int(obs):06d}.jpg")

    def ids(self) -> set:
        return set(self._load())

    def total(self) -> tuple:
        sizes = self._load()
        return len(sizes), sum(sizes.values())

    def save(self, obs: int, data) -> bool:
        if not isinstance(data, (bytes, bytearray)) or not 100 <= len(data) <= MAX_THUMB_BYTES:
            return False
        size = jpeg_size(bytes(data))
        if size is None or not (8 <= size[0] <= MAX_THUMB_SIDE and 8 <= size[1] <= MAX_THUMB_SIDE):
            return False
        os.makedirs(self.folder, exist_ok=True)
        tmp = self.path(obs) + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, self.path(obs))
        self._load()[int(obs)] = len(data)
        return True

    def read(self, obs: int):
        if int(obs) not in self._load():
            return None
        try:
            with open(self.path(obs), "rb") as f:
                return f.read()
        except OSError:
            return None

    def remove(self, obs: int) -> None:
        if self._load().pop(int(obs), None) is not None:
            try:
                os.remove(self.path(obs))
            except OSError:
                pass

    def clear(self) -> None:
        for obs in list(self._load()):
            self.remove(obs)
        try:
            os.rmdir(self.folder)                # boşsa klasörü de kaldır
        except OSError:
            pass


THUMBS = ThumbStore(THUMB_DIR)

# (anahtar, açıklama, merkez, kazanç): ölçekli değer = (ham − merkez) × kazanç.
# Kazançlar, aynı nesnenin gösterimleri arasındaki oynama yaklaşık 0,1–0,3 birim kalsın diye seçildi.
FEATURES = [
    ("renk_kirmizi", "kırmızı payı", 0.33, 20.0),
    ("renk_yesil", "yeşil payı", 0.33, 20.0),
    ("parlaklik", "parlaklık", 0.50, 4.0),
    ("boyut", "görüntüdeki büyüklük", 0.35, 4.0),
    ("uzunluk", "uzunluk oranı", 0.50, 2.5),
    ("doluluk", "şeklin doluluğu", 0.80, 5.0),
    ("doku", "kenar ve doku yoğunluğu", 0.08, 12.0),
    ("renk_cesitliligi", "renk çeşitliliği", 0.03, 25.0),
]

# Şartnamedeki dondurulmuş değerler: κ 4, n_aday 10, n_min 30, pekiştirme tetiği 50, pencere 400, bekleme 1000.
# κ burada 0,05: sahte verili denemede (kappa_trial.py) κ = 4 ile dört nesneden 15 kavram doğdu ve
# hiçbiri sonradan tanınmadı; κ = 0,05 ve n_aday = 6 ile dört kavram doğdu ve tanıma %99 oldu.
DEMO_PARAMS = dict(kappa=0.05, n_candidate=6, n_min=8, consolidation_trigger=4, trial_window=80, cooldown=20,
                   unresolved_timeout=200)
DEMO_IMPL = dict(cluster_min_new=2, verify_structural="full", verify_probes=4)
SPEC_PARAMS = dict(kappa=4.0, n_candidate=10, n_min=30, consolidation_trigger=50, trial_window=400, cooldown=1000)


class DemoBrain:
    thumb_store = THUMBS          # sınıf özelliği: duruma (pickle) yazılmaz. None ise resim tutulmaz.
    AUTO_PREFIX = "Kendiliğinden öğrenildi"

    def __init__(self, seed: int = 1):
        self.schema = FeatureSchema.make(len(FEATURES), 0)
        self.cfg = Config(seed=seed).with_params(**DEMO_PARAMS).with_impl(**DEMO_IMPL)
        self.system = System(self.schema, self.cfg)
        self.names: dict[str, str] = {}
        self.next_obs = 1
        self.scene_id = 1
        self.in_scene = 0
        self.log: list[str] = []
        self.seen_decisions = 0

    # ------------------------------------------------------------------ yardımcılar
    def _scale(self, raw) -> np.ndarray:
        raw = np.asarray(raw, dtype=np.float64)
        if raw.shape != (len(FEATURES),) or not np.all(np.isfinite(raw)):
            raise ValueError(f"{len(FEATURES)} sonlu sayı bekleniyor")
        z = np.array([(raw[i] - c) * g for i, (_, _, c, g) in enumerate(FEATURES)])
        z = np.clip(z, -15.0, 15.0)
        return np.round(z / self.schema.resolution) * self.schema.resolution

    def _record(self, raw, obs_id: int) -> EncounterRecord:
        return EncounterRecord(obs_id, obs_id, self.scene_id, time.time(), self._scale(raw),
                               np.ones(len(FEATURES), dtype=bool))

    def label(self, cid) -> str:
        if cid is None:
            return "?"
        st = self.system.state
        cid = st.ids.resolve(cid) if cid in st.ids.status else cid
        name = self.names.get(cid)
        return f"“{name}”" if name else cid.replace("CONCEPT_", "kavram ")

    def _new_events(self) -> list[str]:
        st = self.system.state
        out = []
        for d in st.decisions[self.seen_decisions:]:
            if d["op"] == "birth":
                out.append(f"Yeni kavram doğdu: {self.label(d['concept'])} ({len(d.get('members', []))} gözlemden).")
            elif d["op"] == "retire":
                out.append("Bir aday sınamayı geçemedi ve emekli edildi.")
            elif d["op"] == "merge":
                out.append("İki kavram birleştirildi.")
            elif d["op"] == "promotion":
                out.append("Bir dizin düğümü kavrama terfi etti.")
        self.seen_decisions = len(st.decisions)
        # birleşen kavramın adı yaşayan kavrama geçsin
        for old, name in list(self.names.items()):
            if old not in st.nodes and old in st.ids.status:
                new = st.ids.resolve(old)
                if new in st.nodes and new not in self.names:
                    self.names[new] = name
        self.log.extend(out)
        self.log = self.log[-60:]
        return out

    def _sentence(self, res, zone: str | None) -> tuple[str, str]:
        """(ton, cümle). Ton: "known" tanıdı, "unsure" emin değil, "unknown" tanımadı."""
        prov = getattr(res, "provisional", None)
        if getattr(res, "via", None) == "provisional_tie":
            return "unsure", "Emin değilim. Birden fazla geçici aday birbirine çok yakın."
        if res.status == NO_MATCH and prov is not None:      # 0.2 (P3): deneme süresindeki aday eşiği geçti
            return "known", f"Bunu tanıyorum (geçici): {self.label(prov)}. Birkaç gösterim daha kalıcı yapar."
        if res.status == NO_MATCH or res.best is None or zone == "unexplained":
            pool = len(self.system.state.entry.pool)
            return "unknown", (f"Bunu tanımıyorum. Tanımadığım {pool} gözlem bekliyor; "
                               "benzerleri birikirse yeni bir kavram oluşturabilirim.")
        rivals = [r for r in res.rivals]
        if zone == "uncertain" or rivals or res.status != "COMPLETED":
            others = ", ".join(self.label(r) for r in rivals[:3]) or "başka adaylar"
            return "unsure", f"Emin değilim: {self.label(res.best)} olabilir, ama {others} de yakın."
        target = res.reported or res.best
        s = f"Bunu tanıyorum: {self.label(target)}."
        if self.label(res.best) != self.label(target):
            s += f" Daha özel olarak {self.label(res.best)} olabilir."
        return "known", s

    # ------------------------------------------------------------------ işlemler
    def observe(self, raw, auto: bool = False, thumb=None) -> dict:
        """Bir gösterim = bir karşılaşma: tanı, sonra öğren.

        ``auto``: gösterim kullanıcı düğmeye basmadan, sayfanın kendiliğinden öğrenme kipinde geldi; olanlar
        listesine yazılır. ``thumb``: nesnenin küçük JPEG resmi (bayt); NRA'ya verilmez, yalnızca saklanır."""
        obs_id = self.next_obs
        rec = self._record(raw, obs_id)
        self.next_obs += 1
        try:
            res, out = self.system.observe(rec)
        except AssertionError as e:      # yapısal değişiklik değişmez denetiminden geçemedi (INV-12)
            self.log.append(f"Bir yapısal değişiklik reddedildi: {str(e)[:120]}")
            return {"ok": False, "message": "Gözlem alındı, ama bir yapısal değişiklik reddedildi.", "events": [],
                    **self.status()}
        self.in_scene += 1
        events = self._new_events()
        if auto:
            self._note_auto(obs_id)
        saved = self._save_thumb(obs_id, thumb)
        tone, message = self._sentence(res, out.zone)
        return {"ok": True, "zone": out.zone, "status": res.status, "best": res.best, "reported": res.reported,
                "owner": out.canonical_owner if out.canonical_owner in self.system.state.nodes else None,
                "evidence": None if res.evidence_score is None else round(float(res.evidence_score), 2),
                "provisional": getattr(res, "provisional", None), "via": getattr(res, "via", "model"),
                "visited": int(res.cost.V_total), "tone": tone, "message": message, "events": events,
                "obs": obs_id, "auto": bool(auto), "thumb_saved": saved, **self.status()}

    # ------------------------------------------------------------------ kendiliğinden öğrenme ve resimler
    def _note_auto(self, obs_id: int) -> None:
        """Kendiliğinden öğrenilen gösterimi olanlar listesine yazar; aynı sahnenin gösterimleri tek satırda toplanır."""
        auto = getattr(self, "auto_obs", None)
        if auto is None:                         # eski kayıtlarda bu alan yoktur
            auto = self.auto_obs = {}
        auto[obs_id] = self.scene_id             # gösterim no → sahne
        for o in [o for o in auto if o < obs_id - 2000]:
            del auto[o]
        mine = sorted(o for o, sc in auto.items() if sc == self.scene_id)
        head = f"{self.AUTO_PREFIX} (sahne {self.scene_id}): "
        self.log = [t for t in self.log if not t.startswith(head)]
        span = f"{mine[0]}. gösterim" if len(mine) == 1 else f"{mine[0]}–{mine[-1]}. gösterimler ({len(mine)} gösterim)"
        self.log.append(head + span + ".")
        self.log = self.log[-60:]

    def _save_thumb(self, obs_id: int, thumb) -> bool:
        store = self.thumb_store
        if store is None or thumb is None:
            return False
        ok = store.save(obs_id, thumb)
        if ok and store.total()[0] > MAX_THUMBS:
            self._evict_thumbs()
        return ok

    def _thumb_lists(self) -> tuple:
        """(kavram → gösterilecek resimlerin gösterim numaraları, son gösterimler). Öncelik kavramın doğduğu
        gözlemlerdedir; sonra kavrama yazılan öteki gözlemler gelir (eskiden yeniye)."""
        store = self.thumb_store
        have = store.ids() if store is not None else set()
        if not have:
            return {}, []
        st = self.system.state
        nodes, aud, entry_id = st.nodes, st.audit, st.entry.id
        by: dict = {}
        for d in st.decisions:
            if d["op"] != "birth":
                continue
            cid = d["concept"]
            cid = st.ids.resolve(cid) if cid in st.ids.status else cid
            if cid in nodes:
                lst = by.setdefault(cid, [])
                lst.extend(o for o in d.get("members", []) if o in have and o not in lst)
        owner = {}
        for i in range(aud.n):
            o, cid = int(aud.obs[i]), aud.assign[i]
            owner[o] = cid
            if o in have and cid in nodes and cid != entry_id:
                lst = by.setdefault(cid, [])
                if len(lst) < THUMBS_PER_CONCEPT and o not in lst:
                    lst.append(o)
        by = {c: v[:THUMBS_PER_CONCEPT] for c, v in by.items() if v}
        auto = getattr(self, "auto_obs", {})
        recent = []
        for o in sorted(have, reverse=True)[:RECENT_THUMBS]:
            cid = owner.get(o)
            recent.append({"obs": o, "auto": o in auto,
                           "label": self.label(cid) if cid in nodes and cid != entry_id else ""})
        return by, recent

    def _evict_thumbs(self) -> None:
        """Üst sınır aşılınca en eski resimleri siler; sayfada gösterilenler ve kavram olmayı bekleyenler korunur."""
        store = self.thumb_store
        st = self.system.state
        by, recent = self._thumb_lists()
        keep = {o for v in by.values() for o in v} | {r["obs"] for r in recent}
        keep |= {it.observation_id for it in st.entry.pool.items}
        for cand in st.candidates.values():
            keep |= {it.observation_id for it in cand.members}
        for o in sorted(store.ids()):
            if store.total()[0] <= MAX_THUMBS:
                break
            if o not in keep:
                store.remove(o)

    def recognize(self, raw) -> dict:
        """Yalnızca tanıma; hiçbir şey öğrenilmez, hiçbir sayaç değişmez."""
        obs = self.system.observation(self._record(raw, -1))
        res = self.system.recognize(obs, count_cost=False)
        tone, message = self._sentence(res, None)
        return {"ok": True, "status": res.status, "best": res.best, "reported": res.reported,
                "evidence": None if res.evidence_score is None else round(float(res.evidence_score), 2),
                "provisional": getattr(res, "provisional", None), "via": getattr(res, "via", "model"),
                "visited": int(res.cost.V_total), "tone": tone, "message": message, **self.status()}

    def close_scene(self) -> dict:
        n = self.in_scene
        if n:
            self.system.close_scene(self.scene_id)
            self.scene_id += 1
            self.in_scene = 0
        return {"ok": True, "message": f"Sahne kapandı ({n} gösterim)." if n else "Bu sahnede gösterim yok.",
                **self.status()}

    def set_name(self, cid: str, name: str) -> dict:
        st = self.system.state
        if cid not in st.nodes:
            return {"ok": False, "message": "Böyle bir kavram yok.", **self.status()}
        name = (name or "").strip()[:40]
        if name:
            self.names[cid] = name
        else:
            self.names.pop(cid, None)
        return {"ok": True, "message": "Ad kaydedildi (NRA'nın dışında, yalnızca bu düzenekte).", **self.status()}

    def recall(self, cid: str) -> dict:
        st = self.system.state
        if cid not in st.nodes:
            return {"ok": False, "message": "Böyle bir kavram yok."}
        mode = "SUBTREE" if st.concept(cid).semantic_children else "DIRECT"
        a = self.system.recall_associations(cid, mode=mode)
        e = self.system.recall_episodes(cid)
        hits = [{"concept": h.concept_id, "label": self.label(h.concept_id), "together": float(h.n_ab),
                 "lift": round(float(h.lift), 2), "lcb": round(float(h.lcb), 2)} for h in a["hits"][:6]]
        return {"ok": True, "concept": cid, "label": self.label(cid), "mode": mode, "associations": hits,
                "total_encounters": int(e["total_encounters"]), "stored_episodes": int(e["stored_episodes"]),
                "episodes": [{"scene": int(x["scene_id"]), "kind": x["kind"]} for x in e["episodes"][:8]]}

    def status(self) -> dict:
        st = self.system.state
        thumbs, recent = self._thumb_lists()
        concepts = []
        for c in sorted(st.concepts(), key=lambda n: int(n.id.split("_")[1])):
            concepts.append({"id": c.id, "name": self.names.get(c.id, ""), "encounters": int(c.aggregate_stats.count),
                             "own": int(c.exclusive_stats.count), "scenes": int(c.scene_count),
                             "parents": [self.label(p) for p in c.semantic_parents], "thumbs": thumbs.get(c.id, [])})
        cands = [{"host": "giriş" if k.host == st.entry.id else self.label(k.host), "members": len(k.members),
                  "trials": int(k.N), "need": int(self.cfg.params.n_min), "gain": round(float(k.G), 3)}
                 for k in st.candidates.values()]
        return {"encounters": int(st.background.stats.count), "scene": self.scene_id, "in_scene": self.in_scene,
                "concepts": concepts, "candidates": cands, "pool": len(st.entry.pool),
                "unresolved": len(st.entry.unresolved), "log": self.log[-12:],
                "params": {"demo": {k: DEMO_PARAMS[k] for k in SPEC_PARAMS}, "spec": SPEC_PARAMS},
                "features": [{"key": k, "label": d} for k, d, _, _ in FEATURES], "memory": self.memory(),
                "recent": recent}

    def memory(self) -> dict:
        """Belleğin diskteki yeri ve boyutu ile sayfada gösterilen üst sınırlar. Yalnızca bilgi verir; durumu değiştirmez."""
        try:
            info = os.stat(STATE_FILE)
            size, saved = int(info.st_size), float(info.st_mtime)
        except OSError:                      # henüz hiç kaydedilmedi ya da silindi
            size, saved = 0, None
        p = self.cfg.params
        out = {"file": STATE_FILE, "bytes": size, "saved": saved, "pool_max": int(self.system.state.entry.pool.quota),
               "candidates_max": int(p.candidate_quota), "trial_window": int(p.trial_window)}
        if self.thumb_store is not None:
            n, total = self.thumb_store.total()
            out["thumbs"] = {"count": n, "bytes": total, "max": MAX_THUMBS, "folder": self.thumb_store.folder}
        return out

    # ------------------------------------------------------------------ kalıcılık
    def save(self, path: str = STATE_FILE) -> None:
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            pickle.dump(self, f)
        os.replace(tmp, path)

    @staticmethod
    def load(path: str = STATE_FILE) -> "DemoBrain":
        with open(path, "rb") as f:
            obj = pickle.load(f)
        if not isinstance(obj, DemoBrain):
            raise TypeError("beklenmeyen durum dosyası")
        return obj
