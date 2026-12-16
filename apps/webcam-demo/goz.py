"""NRA webcam denemesi — "gerçek göz" (deneme): kırpılmış nesne görüntüsünü sayılara çevirir.

    görüntü (224×224) → ResNet-50 (ImageNet'te eğitilmiş; sınıflandırıcı katmanı çıkarılmış) → 2048 sayı
    → birim uzunluğa ölçekleme → sabit izdüşüm (sınıflandırıcı ağırlıklarının ilk ana bileşenleri) → 64 sayı
    → sabit merkez ve ölçekle standartlaştırma

NRA'ya yalnızca bu 64 sayı gider; NRA'nın kendisi (``nra`` paketi) değişmez. Görmeyi NRA öğrenmez: görmeyi bu
hazır model yapar, NRA onun verdiği sayıların üstünde kavram kurar.

Dosyalar:
  goz_modeli/resnet50-0676ba61.pth   torchvision'ın ResNet-50 ağırlıkları (97,8 MB; kaynak download.pytorch.org).
                                     Yalnızca ``torch.load(weights_only=True)`` ile okunur.
  goz_kalibrasyon_v1.npz             izdüşüm (64×2048), merkez ve ölçek. Paketlerle gelen yerel örnek görüntülerden
                                     üretilen vekil gösterimlerle hesaplandı (16 Kasım 2026); gerçek kamera verisiyle değil.

Görüntü diske yazılmaz ve bu bilgisayardan çıkmaz.
"""
from __future__ import annotations

import base64
import io
import os
import threading

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WEIGHTS = os.path.join(HERE, "goz_modeli", "resnet50-0676ba61.pth")
CALIB = os.path.join(HERE, "goz_kalibrasyon_v1.npz")
SIZE = 224
RAW_DIM = 2048
MAX_IMAGE_BYTES = 400_000                 # çözülmeden önceki dosya boyutu sınırı
_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


class Eye:
    """Model bir kez yüklenir; ``see`` iş parçacığı güvenlidir (hesap tek kilit altında yapılır)."""

    def __init__(self):
        import torch
        import torchvision

        self._torch = torch
        state = torch.load(WEIGHTS, map_location="cpu", weights_only=True)
        net = torchvision.models.resnet50(weights=None)
        net.load_state_dict(state)
        net.fc = torch.nn.Identity()          # sınıflandırıcı katmanı kullanılmaz; 2048 sayılık özellik alınır
        net.eval()
        self._net = net
        cal = np.load(CALIB, allow_pickle=False)
        self.R = cal["R"].astype(np.float64)
        self.center = cal["center"].astype(np.float64)
        self.scale = cal["scale"].astype(np.float64)
        self.calib_id = str(cal["id"])
        self.dim = int(self.R.shape[0])
        if self.R.shape != (self.dim, RAW_DIM) or self.center.shape != (self.dim,) or self.scale.shape != (self.dim,):
            raise ValueError("kalibrasyon dosyası beklenen biçimde değil")
        self._lock = threading.Lock()

    @staticmethod
    def decode(data_url):
        """Sayfanın yolladığı ``data:image/jpeg;base64,…`` metnini 224×224 RGB görüntüye çevirir."""
        from PIL import Image

        if not isinstance(data_url, str) or not data_url.startswith(("data:image/jpeg;base64,", "data:image/png;base64,")):
            raise ValueError("görüntü bekleniyor (JPEG ya da PNG)")
        payload = data_url.split(",", 1)[1]
        if len(payload) > MAX_IMAGE_BYTES * 4 // 3 + 8:
            raise ValueError("görüntü çok büyük")
        try:
            raw = base64.b64decode(payload, validate=True)
            im = Image.open(io.BytesIO(raw))
            if im.format not in ("JPEG", "PNG") or max(im.size) > 1024 or min(im.size) < 16:
                raise ValueError("beklenmeyen görüntü")
            im = im.convert("RGB")
        except ValueError:
            raise
        except Exception as e:                 # bozuk dosya
            raise ValueError(f"görüntü okunamadı ({type(e).__name__})") from None
        if im.size != (SIZE, SIZE):
            im = im.resize((SIZE, SIZE), Image.BILINEAR)
        return im

    def embed(self, im) -> np.ndarray:
        """224×224 RGB görüntü → modelin 2048 sayısı (ham)."""
        x = (np.asarray(im, dtype=np.float32) / 255.0 - _MEAN) / _STD
        t = self._torch.from_numpy(np.ascontiguousarray(x.transpose(2, 0, 1)[None]))
        with self._lock, self._torch.inference_mode():
            return self._net(t)[0].numpy().astype(np.float32)

    def reduce(self, emb: np.ndarray) -> np.ndarray:
        """2048 sayı → NRA'ya giden ``dim`` sayı (standart ölçek)."""
        f = np.asarray(emb, dtype=np.float64)
        f = f / max(float(np.linalg.norm(f)), 1e-12)
        return (self.R @ f - self.center) / self.scale

    def see(self, data_url) -> tuple[np.ndarray, np.ndarray]:
        """(NRA'ya giden sayılar, modelin 2048 ham sayısı)."""
        emb = self.embed(self.decode(data_url))
        return self.reduce(emb), emb
