# Kurulum ve Testler

Bu sayfa NRA deposunu çalıştırmak için gerekenleri, kurulum adımlarını (PowerShell ve bash), ResNet-50 gözlü kamera düzeneği için ağırlık dosyasının indirilmesini ve sınamaların nasıl çalıştırılacağını anlatır. Depo bir araştırma prototipidir (TRL 3): bağımlılıklar `requirements.txt` (çekirdek) ve `requirements-demo.txt` (kamera düzeneği) dosyalarındadır; `pyproject.toml` ya da sürekli tümleştirme yoktur ve kod depo kökünden çalıştırılır. Bazı dosyalar bilerek dağıtılmaz (özel kamera verisi, canlı bellek durumları, büyük ara durumlar, dışarıdan kurulan paketler); bu yüzden kamera düzeneğinin 9 sınamasından 5'i ve bazı ölçüm betikleri bu dosyalar olmadan çalışmaz. Ayrıntı en sondaki "Depoda bulunmayan dosyalar" bölümündedir.

## Gereksinimler

| Bileşen | Ne için | Not |
|---|---|---|
| Python 3.11 veya üstü | Her şey | Proje Python 3.13 ile geliştirildi ve sınandı (simülasyon raporu: "Python 3.13, numpy, scipy"). Bu sayfadaki komutlar Python 3.13.7 ile denendi |
| `numpy`, `scipy` | `nra/` çekirdeği, karşılaştırma tabanları, kamera düzeneklerinin çekirdeği | Zorunlu |
| `pytest` | `tests/` ve `karsilastirma/sinamalar/` | Sınamalar için |
| `matplotlib` | Şekil ve makale üreticileri (`demo_webcam/makale/`, `reports/management-review/grafikler/`) | Yalnızca şekil üretimi için |
| `torch`, `torchvision`, `Pillow` | ResNet-50 gözü (`demo_webcam/goz.py`, `goz_server.py`, port 8766) ve görüntü üreten ölçüm betikleri (`iyilestirme_onerisi/cok_nesne_uret.py`) | Yalnızca göz düzeneği için. Bu sayfadaki denemede `torch 2.10.0+cpu`, `torchvision 0.25.0+cpu` kurulu idi; CPU sürümü yeterlidir |
| `resnet50-0676ba61.pth` | ResNet-50 ağırlıkları | Depoda yok; aşağıda indirme adımı var |
| `concept_formation==0.3.9`, `faiss-cpu==1.16.0` | Yalnızca karşılaştırma tabanlarının çapraz denetimi (`karsilastirma/capraz/`) | İsteğe bağlı; `karsilastirma/_paketler/` altına kurulur |

Sekiz özellikli kamera düzeneği (`demo_webcam/server.py`, port 8765) dış bağımlılık istemez: standart kütüphane, numpy, scipy ve depodaki `nra` paketi yeterlidir.

## Kurulum

### PowerShell (Windows)

```powershell
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
# Yalnızca ResNet-50 gözlü düzenek için:
python -m pip install -r requirements-demo.txt
```

### bash (Linux, macOS, Git Bash)

```bash
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
# Yalnızca ResNet-50 gözlü düzenek için:
python -m pip install -r requirements-demo.txt
```

Paket kurulmaz; `nra` ve `karsilastirma` depo kökünden içe aktarılır. Komutları depo kökünden çalıştırın (`python -m nra.…`, `python -m pytest tests`). `tests/conftest.py`, `karsilastirma/__init__.py` ve kamera düzeneğinin modülleri depo kökünü kendileri `sys.path`'e ekler.

Windows konsolunda Türkçe karakterli çıktılar kod sayfası hatası verirse çıktıyı UTF-8'e çevirin:

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

```bash
export PYTHONIOENCODING=utf-8
```

Karşılaştırma koşuları `PYTHONDONTWRITEBYTECODE=1` ile yapılmıştır (protokol Ek C-16: `nra/__pycache__` altına yazılmasın diye); aynısını yapmak isterseniz bu ortam değişkenini de ayarlayın.

### ResNet-50 ağırlıklarını indirme

Göz düzeneği ağırlıkları `demo_webcam/goz_modeli/resnet50-0676ba61.pth` yolunda bekler (`goz.py`, `WEIGHTS`). Dosya torchvision'ın ResNet-50 ağırlıklarıdır (yaklaşık 97,8 MB; kaynak `download.pytorch.org`). `goz.py` dosyayı yalnızca `torch.load(..., weights_only=True)` ile okur ve ResNet'i yeniden eğitmez.

PowerShell:

```powershell
New-Item -ItemType Directory -Force demo_webcam\goz_modeli | Out-Null
Invoke-WebRequest -Uri https://download.pytorch.org/models/resnet50-0676ba61.pth -OutFile demo_webcam\goz_modeli\resnet50-0676ba61.pth
Get-FileHash demo_webcam\goz_modeli\resnet50-0676ba61.pth -Algorithm SHA256
```

bash:

```bash
mkdir -p demo_webcam/goz_modeli
curl -L -o demo_webcam/goz_modeli/resnet50-0676ba61.pth https://download.pytorch.org/models/resnet50-0676ba61.pth
sha256sum demo_webcam/goz_modeli/resnet50-0676ba61.pth
```

torchvision, ağırlık dosyasının adına SHA-256 özetinin ilk sekiz karakterini yazar; indirilen dosyanın özeti `0676ba61` ile başlamalıdır.

Kalibrasyon dosyası (`demo_webcam/goz_kalibrasyon_v1.npz`: 64×2048 izdüşüm, merkez ve ölçek) depodadır. Bu kalibrasyon gerçek kamera verisiyle değil, yerel örnek görüntülerden üretilen vekil gösterimlerle hesaplanmıştır.

### İsteğe bağlı: çapraz denetim paketleri

Karşılaştırma tabanları (COBWEB/CLASSIT ve HNSW) proje içinde yazılmıştır; deney sayıları bu koddan gelir. İki hazır paket yalnızca bu kodun zayıf kurulmadığını görmek için, `karsilastirma/capraz/` betiklerinde kullanılır. Protokolün Ek C-1 kaydına göre paketler genel Python ortamına değil, `karsilastirma/_paketler/` klasörüne, bağımlılıksız kurulmuştur. `karsilastirma/__init__.py` bu klasörü `PAKETLER` adıyla tanımlar ("yalnızca çapraz denetim"); `capraz_cobweb.py` ve `capraz_hnsw.py` onu `sys.path`'in başına ekler. Öteki hiçbir betik bu klasörü kullanmaz.

```bash
python -m pip install --target karsilastirma/_paketler --no-deps concept_formation==0.3.9 faiss-cpu==1.16.0
python karsilastirma/capraz/capraz_cobweb.py
python karsilastirma/capraz/capraz_hnsw.py
```

`faiss-cpu`, `numpy` ve `packaging` ister; protokole göre `concept_formation`'ın bağımlılıkları (`py-search`, `munkres`) çapraz denetimde gerekmedi ve kurulmadı. Çapraz denetimin saklanan sonuçları `results/karsilastirma/dogrulama/` altındadır (`capraz_cobweb.json`, `capraz_hnsw.json`).

## Sınamalar

### Çekirdek sınamaları

```bash
python -m pytest tests
```

- 107 sınama: 0.1.0'ın 95 sınaması ve 0.2 uzantılarının 12 sınaması (`tests/test_ext_v02.py`).
- Beklenen sonuç: `107 passed`. Bu wiki yazılırken bir makinede yaklaşık 2,5 dakika sürdü; yönetim değerlendirme paketinin kaydında aynı takım 367 saniye sürmüştür (`reports/management-review/test-ciktisi-pytest.txt`). Süre makineye göre değişir.
- Daha kısa çıktı için `-q` ekleyin. Tek bir dosya: `python -m pytest tests/test_invariants.py -q` (INV-1 … INV-15).

| Dosya | Ne sınar |
|---|---|
| `test_invariants.py` | Her değişmez için bir sınama (INV-1 … INV-15) ve `INDEX` terfisinin tam denetimi |
| `test_v010.py` | 0.1.0'a özgü hükümler (kanonik sahip, tek sayım, çok ebeveynli çevrimiçi öğrenme, iki atlama sayımı) |
| `test_exact_equivalence.py` | Kesin rejimde her sorguda tam aramayla aynı en iyi aday |
| `test_reproducibility.py` | Aynı tohum → aynı öğrenme yolu, sayaçlar ve maliyetler |
| `test_components.py` | Olasılık modeli, zarf sınırı, lift LCB, olay belleği, üç bölgeli kural |
| `test_search_arm.py`, `test_envelope_dyn.py`, `test_lift_bounds.py` | Ayrı deney kolları |
| `test_ext_v02.py` | 0.2 önerileri (P1–P6) |

### Karşılaştırma tabanlarının birim sınamaları

```bash
python -m pytest karsilastirma/sinamalar -q
```

22 sınama (COBWEB/CLASSIT, HNSW, çevirici ve ortak puanlayıcı; tohumlar 810–829). Bu wiki yazılırken `22 passed` verdi, yaklaşık 20 saniye sürdü.

### Kamera düzeneği sınamaları

PowerShell:

```powershell
cd demo_webcam
python -m unittest test_learning test_api
```

bash:

```bash
cd demo_webcam
python -m unittest test_learning test_api
```

Ayrıntılı çıktı için `-v` ekleyin. Depodaki dosyalarla beklenen sonuç:

```text
Ran 9 tests
OK (skipped=5)
```

- `test_learning.py` 8 sınama içerir; bunların 4'ü özel kamera kaydı `test_data/phone_regression.npz` olmadan atlanır (telefon regresyonu ve 0.2 sınamaları).
- `test_api.py` 1 sınama içerir; özel kamera fotoğrafı `test_data/phone.jpg` olmadan atlanır. Sınama atlama iletisine göre oraya tek bir nesnenin herhangi bir JPEG görüntüsü konursa sınama çalışır; bu sınama görüntüyü gerçek ResNet modelinden geçirdiği için ağırlık dosyası da gerekir.
- Kalan 4 sınama (konuları: sentetik tek nesne öğretimi, ayırt etme, kararsızlık, sınırlar, kaydet/yükle) bu wiki yazılırken ağırlık dosyası olmadan da geçti.
- Sınamalar kullanıcı belleğini değiştirmez; öğretimler geçici klasörlere yazılır.

## Kamera düzeneklerini başlatma

```bash
cd demo_webcam
python goz_server.py      # ResNet-50 gözü: http://localhost:8766
python server.py          # sekiz özellikli eski düzenek: http://localhost:8765
```

Windows'ta `demo_webcam\baslat.cmd` göz sunucusunu başlatır. Sunucular yalnızca bu bilgisayardan erişilir (`127.0.0.1` ve `::1`); port `PORT` ortam değişkeniyle değiştirilebilir. HTML dosyasını doğrudan açmayın; sayfayı sunucunun adresinden açın. Kullanım: [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]].

## Depoda bulunmayan dosyalar

Aşağıdaki dosyalar **bilerek dağıtılmaz**. Bazıları kişisel kamera verisidir, bazıları çalışma sırasında oluşan durumlardır, bazıları büyük ara dosyalar ya da dışarıdan kurulan ikili paketlerdir.

| Dosya ya da klasör | Ne | Neden yok | Etkisi |
|---|---|---|---|
| `demo_webcam/test_data/phone_regression.npz` | Kayıtlı telefon dizisinin ResNet özellikleri (24 öğretim + 1 ayrı sorgu) | Özel kamera verisi | 4 kamera sınaması atlanır; `iyilestirme_onerisi/` altındaki telefon ölçümleri (`olc.py`, `nra2048_*.py`, `ornek_bellegi_olcum.py`, `p1_on_olcum.py`) çalışmaz |
| `demo_webcam/test_data/phone.jpg` | Tek nesne fotoğrafı | Özel kamera fotoğrafı | `test_api.py` atlanır |
| `goz_durum.pkl`, `durum.pkl` ve `*.bak` yedekleri | Kamera düzeneklerinin canlı bellek durumları | Kişisel çalışma durumu | Düzenekler ilk açılışta boş bellekle başlar |
| `goz_ornekler.f32`, `goz_ornekler.jsonl` | Her gösterimin kaydedilmiş 2048 ham özelliği | Kişisel kamera verisi | Yok; kullanımla yeniden oluşur |
| `resimler/`, `goz_resimler/` | Gösterimlerin küçük resimleri | Kişisel fotoğraflar | Yok; kullanımla yeniden oluşur |
| `deney_kayitlari/` | Göz sayfasının deney modu kayıtları | Kişisel deney kayıtları | Yok |
| `demo_webcam/goz_modeli/resnet50-0676ba61.pth` | ResNet-50 ağırlıkları | Büyük, dışarıdan gelen ikili dosya | Yukarıdaki adımla indirilir |
| `iyilestirme_onerisi/cok_nesne.npz`, `cok_nesne_sinama.npz` | 48 + 12 sentetik nesnenin ResNet özellikleri (görüntü değil) | Büyük ara veri | `olc.py`, `olc_duzenek.py`, `cok_nesne_sinav.py`, `p1_on_olcum.py` çalışmaz. `cok_nesne_uret.py` ile yeniden üretilebilir (ResNet ağırlıkları gerekir); dondurulmuş özetler `ASAMA0_dondurma.json` içindedir. Yeniden üretilen dosyanın bu özetlerle aynı çıkıp çıkmadığı bu wiki için denenmedi |
| `results/karsilastirma/<aşama>/durum/*.pkl` | Karşılaştırmanın öğrenme işinin kaydettiği NRA durumları | Büyük ara simülasyon durumları | Birleşim işi (`kos birlesim …`) bu durumları okur; önce öğrenme işi yeniden koşulmalıdır |
| `karsilastirma/_paketler/` | `faiss-cpu` ve `concept_formation` | Dışarıdan kurulan ikili paketler | Yalnızca çapraz denetim betikleri etkilenir; yukarıdaki adımla kurulur |

Genel kural: kamera düzeneğinin fotoğrafları, kaydedilmiş özellikleri, canlı bellek durumları ve deney kayıtları; büyük ara simülasyon durumları (`*.pkl`) ve dışarıdan kurulan ikili paketler depoda yoktur. Saklanan deney sonuçları (`results/` altındaki JSON, günlük ve özet dosyaları) ise depodadır; raporlardaki sayılar bu dosyalardan okunabilir.

## Ayrıca bakınız

- [[Kod Rehberi|TR-Kod-Rehberi]] — klasörler ve modüller
- [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]] — deney komutları, tohumlar ve süreler
- [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]] — düzeneğin adım adım kullanımı
- [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]] — ResNet gözü ve örnek belleği
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]] — sınamaların dayandığı değişmezler
- [[SSS|TR-SSS]]
- [[Ana Sayfa|TR-Ana-Sayfa]]
