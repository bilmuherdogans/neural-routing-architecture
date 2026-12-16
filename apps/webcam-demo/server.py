"""NRA webcam deneme düzeneği — yerel sunucu (yalnızca bu bilgisayardan erişilir).

    python apps/webcam-demo/server.py          ->  http://localhost:8765

Tarayıcı kameradan aldığı görüntüyü kendi içinde sekiz sayıya indirir; NRA'ya yalnızca o sayılar
gider. Sayfa her gösterimle birlikte nesnenin küçük bir resmini (en çok 160 piksel, 20 kB JPEG) de
yollar; resimler ``resimler/`` klasöründe durur ve yalnızca sayfada kavramların ne olduğunu göstermek
içindir. Görüntü bu bilgisayardan çıkmaz. Dış bağımlılık yoktur: standart kütüphane, numpy, scipy ve
projedeki ``nra`` paketi.
"""
from __future__ import annotations

import base64
import binascii
import json
import os
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from core import MAX_THUMB_BYTES, STATE_FILE, THUMBS, DemoBrain  # noqa: E402

PORT = int(os.environ.get("PORT", "8765"))
ALLOWED_HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}", f"[::1]:{PORT}"}
ALLOWED_ORIGINS = {f"http://{h}" for h in ALLOWED_HOSTS}
MAX_BODY = 64 * 1024

_lock = threading.Lock()


def _load() -> DemoBrain:
    if os.path.exists(STATE_FILE):
        try:
            return DemoBrain.load(STATE_FILE)
        except Exception as e:  # kod değiştiyse eski durum okunamayabilir
            os.replace(STATE_FILE, STATE_FILE + ".okunamadi")
            print(f"[uyarı] kayıtlı durum okunamadı ({type(e).__name__}); yeni bir durumla başlanıyor", flush=True)
    return DemoBrain(seed=1)


brain = _load()

_THUMB_PREFIX = "data:image/jpeg;base64,"


def _thumb_bytes(value):
    """Sayfanın yolladığı ``data:image/jpeg;base64,…`` metninden baytlar; uygun değilse None (gösterim yine kaydedilir).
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


class Handler(BaseHTTPRequestHandler):
    server_version = "NRADemo/0.1"
    protocol_version = "HTTP/1.1"        # bağlantı açık kalsın; her yanıt Content-Length taşır

    def log_message(self, fmt, *args):   # sessiz
        return

    # -- yardımcılar ---------------------------------------------------------------
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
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
        if origin is not None and origin not in ALLOWED_ORIGINS:
            self._json({"ok": False, "message": "yabancı kaynak"}, 403)
            return False
        return True

    def _body(self) -> dict | None:
        if "application/json" not in self.headers.get("Content-Type", ""):
            self._json({"ok": False, "message": "JSON bekleniyor"}, 415)
            return None
        n = int(self.headers.get("Content-Length", "0") or 0)
        if n > MAX_BODY:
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
        if url.path in ("/", "/index.html"):
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif url.path in ("/i18n.js", "/i18n-strings.js"):   # arayüz dili (yalnızca görüntü; NRA'ya dokunmaz)
            with open(os.path.join(HERE, url.path[1:]), "rb") as f:
                self._send(200, f.read(), "text/javascript; charset=utf-8")
        elif url.path == "/api/status":
            with _lock:
                self._json({"ok": True, **brain.status()})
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
            with _lock:
                if path == "/api/observe":
                    out = brain.observe(data.get("raw"), auto=data.get("auto") is True, thumb=_thumb_bytes(data.get("thumb")))
                    brain.save()
                    out["memory"] = brain.memory()     # dosya boyutu kayıttan SONRA okunur
                elif path == "/api/recognize":
                    out = brain.recognize(data.get("raw"))
                elif path == "/api/close_scene":
                    out = brain.close_scene()
                    brain.save()
                    out["memory"] = brain.memory()
                elif path == "/api/name":
                    out = brain.set_name(str(data.get("concept", "")), str(data.get("name", "")))
                    brain.save()
                    out["memory"] = brain.memory()
                elif path == "/api/reset":
                    brain = DemoBrain(seed=1)
                    if os.path.exists(STATE_FILE):
                        os.remove(STATE_FILE)
                    THUMBS.clear()                             # resimler de silinir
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
    # Yalnızca geri döngü adresleri dinlenir. Windows'ta "localhost" önce IPv6'yı (::1) dener; orada
    # dinleyen yoksa her istek yaklaşık iki saniye bekler. Bu yüzden iki adres de dinlenir.
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    extra = []
    try:
        v6 = _V6Server(("::1", PORT), Handler)
        threading.Thread(target=v6.serve_forever, daemon=True).start()
        extra.append(v6)
    except OSError:
        pass                                  # IPv6 yoksa yalnızca IPv4
    print(f"NRA webcam deneme düzeneği: http://localhost:{PORT}  (durdurmak için Ctrl+C)", flush=True)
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
