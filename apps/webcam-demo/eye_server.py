"""NRA webcam denemesi — "gerçek göz" sunucusu (yalnızca bu bilgisayardan erişilir).

    python apps/webcam-demo/eye_server.py      ->  http://localhost:8766

Sekiz sayılık düzenekten (server.py, 8765) AYRI çalışır ve belleği ayrıdır (goz_durum.pkl). Sayfa (eye.html)
nesneyi kameradan kırpar ve 224×224'lük küçük görüntüyü buraya yollar; burada hazır eğitilmiş bir görme modeli
(eye.py) onu 64 sayıya çevirir ve NRA'ya verir. Görüntü bu bilgisayardan çıkmaz. Modele giden görüntü diske
yazılmaz; sayfanın ayrıca yolladığı küçük resim (en çok 160 piksel, 20 kB JPEG) kavramların ne olduğunu
göstermek için goz_resimler/ klasöründe saklanır.

Ölçüm için saklananlar (görüntü değil): her gösterimin ve sorunun 2048 ham sayısı goz_ornekler.f32 dosyasına,
ne olduğu goz_ornekler.jsonl dosyasına yazılır. "Her şeyi sil" bunları da siler.

Gerekenler: torch, torchvision, Pillow, numpy, scipy ve projedeki ``nra`` paketi.
"""
from __future__ import annotations

import base64
import binascii
import json
import os
import socket
import sys
import threading
import time
import shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from core import MAX_THUMB_BYTES  # noqa: E402
from eye import RAW_DIM, Eye  # noqa: E402
from nra_objects import export_objects  # noqa: E402
from eye_core import SAMPLES_BIN, SAMPLES_IDX, STATE_FILE, THUMBS, GozBrain  # noqa: E402

PORT = int(os.environ.get("PORT", "8766"))
ALLOWED_HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}", f"[::1]:{PORT}"}
ALLOWED_ORIGINS = {f"http://{h}" for h in ALLOWED_HOSTS}
MAX_BODY = 700 * 1024                      # 224×224 JPEG'in base64 hâli bunun çok altındadır

_lock = threading.Lock()

print("Göz yükleniyor (model 98 MB; birkaç saniye sürer)…", flush=True)
eye = Eye()


def _load() -> GozBrain:
    if os.path.exists(STATE_FILE):
        try:
            b = GozBrain.load(STATE_FILE)
            if b.dim != eye.dim or b.calib_id != eye.calib_id:
                raise ValueError("kayıt başka bir göz ayarıyla yazılmış")
            return b
        except Exception as e:  # kod ya da göz ayarı değiştiyse eski durum okunamayabilir
            os.replace(STATE_FILE, STATE_FILE + ".okunamadi")
            print(f"[uyarı] kayıtlı durum okunamadı ({type(e).__name__}: {e}); yeni bir durumla başlanıyor", flush=True)
    return GozBrain(eye.dim, eye.calib_id, seed=1)


brain = _load()
if not hasattr(brain, "visual_memory"):
    # Keep the original pickle before the one-time, non-destructive migration.
    backup = STATE_FILE + ".before-visual-" + time.strftime("%Y%m%d-%H%M%S") + ".bak"
    if os.path.exists(STATE_FILE):
        shutil.copy2(STATE_FILE, backup)
    imported = brain.import_visual_samples(eye)
    brain.save()
    print(f"Görüntü belleğine {imported} kayıtlı öğretim aktarıldı; eski bellek yedeklendi.", flush=True)

if os.path.exists(STATE_FILE) and getattr(brain, "v02", None) is None:
    # 0.2 yükseltmesi: önce eski kaydın yedeği, sonra bir kerelik, yıkıcı olmayan geçiş.
    shutil.copy2(STATE_FILE, STATE_FILE + ".before-v02-" + time.strftime("%Y%m%d-%H%M%S") + ".bak")
if brain.upgrade():
    brain.save()
    print("NRA 0.2 ayarına geçildi (P2, P3, P4, P6); eski bellek korundu ve yedeklendi.", flush=True)

if os.environ.get("NRA_EXPERIENCE") == "1" and brain.enable_experience():
    # Araştırma uzantısı; varsayılan kapalı. Önce yedek, sonra açma (eski bellek değişmez).
    had = os.path.exists(STATE_FILE)
    if had:
        shutil.copy2(STATE_FILE, STATE_FILE + ".before-experience-" + time.strftime("%Y%m%d-%H%M%S") + ".bak")
    brain.save()
    print("Deneyim katmanı açıldı (NRA_EXPERIENCE=1)" + ("; eski bellek yedeklendi." if had else "."), flush=True)

_THUMB_PREFIX = "data:image/jpeg;base64,"


def _thumb_bytes(value):
    """Sayfanın yolladığı küçük resim (``data:image/jpeg;base64,…``); uygun değilse None (gösterim yine kaydedilir).
    Tür ve piksel denetimini ``core.ThumbStore.save`` yapar."""
    if not isinstance(value, str) or not value.startswith(_THUMB_PREFIX):
        return None
    payload = value[len(_THUMB_PREFIX):]
    if len(payload) > MAX_THUMB_BYTES * 4 // 3 + 8:
        return None
    try:
        return base64.b64decode(payload, validate=True)
    except (binascii.Error, ValueError):
        return None


def _log_sample(emb, info: dict) -> None:
    """Ölçüm kaydı: 2048 ham sayı + bir satır açıklama. Görüntü yazılmaz."""
    row = os.path.getsize(SAMPLES_BIN) // (RAW_DIM * 4) if os.path.exists(SAMPLES_BIN) else 0
    with open(SAMPLES_BIN, "ab") as f:
        f.write(emb.astype("<f4").tobytes())
    with open(SAMPLES_IDX, "a", encoding="utf-8") as f:
        f.write(json.dumps({"row": row, **info}, ensure_ascii=False) + "\n")


class Handler(BaseHTTPRequestHandler):
    server_version = "NRAGoz/0.1"
    protocol_version = "HTTP/1.1"        # bağlantı açık kalsın; her yanıt Content-Length taşır

    def log_message(self, fmt, *args):   # sessiz
        return

    # -- yardımcılar ---------------------------------------------------------------
    def _send(self, code: int, body: bytes, ctype: str, filename: str = "") -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj: dict, code: int = 200) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _local_only(self) -> bool:
        """Yalnızca bu bilgisayardaki sayfadan gelen istekler kabul edilir."""
        if self.headers.get("Host", "") not in ALLOWED_HOSTS:
            self._json({"ok": False, "message": "yalnızca localhost"}, 403)
            return False
        origin = self.headers.get("Origin")
        if (origin is not None or self.command == "POST") and origin not in ALLOWED_ORIGINS:
            self._json({"ok": False, "message": "yabancı kaynak"}, 403)
            return False
        return True

    def _body(self) -> dict | None:
        if "application/json" not in self.headers.get("Content-Type", ""):
            self._json({"ok": False, "message": "JSON bekleniyor"}, 415)
            return None
        n = int(self.headers.get("Content-Length", "0") or 0)
        if n > MAX_BODY:
            self.close_connection = True      # gövde okunmadı; kalan baytlar yeni istek sanılmasın
            self._json({"ok": False, "message": "istek çok büyük"}, 413)
            return None
        try:
            data = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except Exception:
            self._json({"ok": False, "message": "bozuk JSON"}, 400)
            return None
        if not isinstance(data, dict):
            self._json({"ok": False, "message": "nesne bekleniyor"}, 400)
            return None
        return data

    # -- GET -------------------------------------------------------------------------
    def do_GET(self):
        if not self._local_only():
            return
        url = urlparse(self.path)
        if url.path in ("/", "/index.html", "/eye.html", "/goz.html"):
            with open(os.path.join(HERE, "eye.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif url.path in ("/i18n.js", "/i18n-strings.js"):   # arayüz dili (yalnızca görüntü; NRA'ya dokunmaz)
            with open(os.path.join(HERE, url.path[1:]), "rb") as f:
                self._send(200, f.read(), "text/javascript; charset=utf-8")
        elif url.path == "/api/status":
            with _lock:
                self._json({"ok": True, **brain.status()})
        elif url.path == "/api/export":             # öğretilen nesneler başka programlar için (görüntü içermez; nra_objects.py)
            with _lock:
                data = export_objects(brain.visual_memory)
            self._send(200, json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8",
                       "nra-objects.json")
        elif url.path == "/api/thumb":              # bir gösterimin küçük resmi (yalnızca bu bilgisayardaki sayfaya)
            raw = (parse_qs(url.query).get("obs") or [""])[0]
            data = THUMBS.read(int(raw)) if raw.isdigit() and len(raw) <= 9 else None
            if data is None:
                self._json({"ok": False, "message": "resim yok"}, 404)
            else:
                self._send(200, data, "image/jpeg")
        elif url.path == "/api/recall":
            cid = (parse_qs(url.query).get("concept") or [""])[0]
            with _lock:
                self._json(brain.recall(cid))
        else:
            self._json({"ok": False, "message": "bulunamadı"}, 404)

    # -- POST ------------------------------------------------------------------------
    def do_POST(self):
        global brain
        if not self._local_only():
            return
        data = self._body()
        if data is None:
            return
        path = urlparse(self.path).path
        try:
            if path in ("/api/observe", "/api/recognize"):
                vec, emb = eye.see(data.get("image"))          # model hesabı bellek kilidinin dışında
                area = data.get("area")
                area = round(float(area), 4) if isinstance(area, (int, float)) and 0 <= area <= 1 else None
                with _lock:
                    if path == "/api/observe":
                        obs = brain.next_obs
                        auto = data.get("auto") is True         # sayfanın kendiliğinden öğrenme kipinden geldi
                        out = brain.observe_image(vec.tolist(), emb, name=data.get("name", ""),
                                                  auto=auto, thumb=_thumb_bytes(data.get("thumb")))
                        brain.save()
                        kind = "ogret-kendiliginden" if auto else "ogret"
                    else:
                        obs = None
                        out = brain.recognize_image(vec.tolist(), emb)
                        kind = "surekli" if data.get("live") else "sor"
                    # Per-object deletion cannot reliably identify historical query rows.
                    # Persist diagnostic features only when explicitly requested.
                    if os.environ.get("NRA_LOG_SAMPLES") == "1" and kind != "surekli" and out.get("ok"):  # başarısız öğretim ileride geri yüklenmez
                        _log_sample(emb, {"t": round(time.time(), 2), "kind": kind, "obs": obs, "scene": brain.scene_id,
                                          "tone": out.get("tone"), "best": out.get("best"), "reported": out.get("reported"),
                                          "area": area})
                    out["memory"] = brain.memory()             # dosya boyutları kayıttan SONRA okunur
                out["vector"] = [round(float(v), 3) for v in vec]
            else:
                with _lock:
                    if path == "/api/close_scene":
                        out = brain.close_scene()
                        brain.save()
                        out["memory"] = brain.memory()
                    elif path == "/api/name":
                        out = brain.set_name(str(data.get("concept", "")), str(data.get("name", "")))
                        brain.save()
                        out["memory"] = brain.memory()
                    elif path == "/api/object_name":
                        out = brain.set_object_name(str(data.get("object", "")), data.get("name", ""))
                        brain.save()
                        out["memory"] = brain.memory()
                    elif path == "/api/object_delete":
                        out = brain.forget_object(str(data.get("object", "")))
                        brain.save()
                        out["memory"] = brain.memory()
                    elif path == "/api/experience_answer":      # deneyim katmanının sorusuna yanıt (evet / hayır / yanıt yok)
                        yes = data.get("yes")
                        out = brain.experience_answer(data.get("question", -1), yes if isinstance(yes, bool) else None)
                        brain.save()
                        out["memory"] = brain.memory()
                    elif path == "/api/experience_undo":        # bir bağ kararını geri al
                        out = brain.experience_undo(data.get("event", -1))
                        brain.save()
                        out["memory"] = brain.memory()
                    elif path == "/api/exam_log":           # deney modunun sonuç kaydı (yalnızca sayılar ve adlar)
                        folder = os.path.join(HERE, "deney_kayitlari")
                        os.makedirs(folder, exist_ok=True)
                        fname = "deney-" + time.strftime("%Y%m%d-%H%M%S") + ".json"
                        with open(os.path.join(folder, fname), "w", encoding="utf-8") as f:
                            json.dump(data, f, ensure_ascii=False, indent=1)
                        out = {"ok": True, "file": "deney_kayitlari/" + fname}
                    elif path == "/api/reset":
                        was_on = getattr(brain, "experience", None) is not None
                        brain = GozBrain(eye.dim, eye.calib_id, seed=1)
                        if was_on:
                            brain.enable_experience()
                        for p in (STATE_FILE, SAMPLES_BIN, SAMPLES_IDX):
                            if os.path.exists(p):
                                os.remove(p)
                        THUMBS.clear()                         # resimler de silinir
                        out = {"ok": True, "message": "Her şey silindi; baştan başlıyoruz.", **brain.status()}
                    else:
                        self._json({"ok": False, "message": "bulunamadı"}, 404)
                        return
        except ValueError as e:
            self._json({"ok": False, "message": str(e)}, 400)
            return
        except Exception as e:   # beklenmeyen hata: sayfaya bildir, sunucu ayakta kalsın
            self._json({"ok": False, "message": f"iç hata: {type(e).__name__}: {str(e)[:160]}"}, 500)
            return
        self._json(out)


class _V6Server(ThreadingHTTPServer):
    address_family = socket.AF_INET6


def main() -> None:
    # Yalnızca geri döngü adresleri dinlenir (server.py ile aynı kural).
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    extra = []
    try:
        v6 = _V6Server(("::1", PORT), Handler)
        threading.Thread(target=v6.serve_forever, daemon=True).start()
        extra.append(v6)
    except OSError:
        pass                                  # IPv6 yoksa yalnızca IPv4
    print(f"NRA gerçek göz denemesi: http://localhost:{PORT}  (durdurmak için Ctrl+C)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        for s in extra:
            s.shutdown()
            s.server_close()
        srv.server_close()


if __name__ == "__main__":
    main()
