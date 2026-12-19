# Kurulum ve Testler

Bu sayfa NRA deposunu çalıştırmak için gerekenleri, kurulum adımlarını (PowerShell ve bash), ResNet-50 gözlü kamera düzeneği için ağırlık dosyasının indirilmesini ve sınamaların nasıl çalıştırılacağını anlatır. Depo bir araştırma prototipidir (TRL 3): bağımlılıklar `requirements.txt` (çekirdek) ve `requirements-demo.txt` (kamera düzeneği) dosyalarındadır; kod `src/` altındadır ve `pyproject.toml` ile paket olarak kurulur; sürekli tümleştirme yoktur. Bazı dosyalar bilerek dağıtılmaz (özel kamera verisi, canlı bellek durumları, büyük ara durumlar, dışarıdan kurulan paketler); bu yüzden kamera düzeneğinin 9 sınamasından 5'i ve bazı ölçüm betikleri bu dosyalar olmadan çalışmaz. Ayrıntı en sondaki "Depoda bulunmayan dosyalar" bölümündedir.

## Gereksinimler

| Bileşen | Ne için | Not |
|---|---|---|
| Python 3.11 veya üstü | Her şey | Proje Python 3.13 ile geliştirildi ve sınandı (simülasyon raporu: "Python 3.13, numpy, scipy"). Bu sayfadaki komutlar Python 3.13.7 ile denendi |
| `numpy`, `scipy` | `src/nra/` çekirdeği, karşılaştırma tabanları, kamera düzeneklerinin çekirdeği | Zorunlu |
| `pytest` | `tests/` ve `src/comparison/tests/` | Sınamalar için |
| `matplotlib` | Şekil ve makale üreticileri (`apps/webcam-demo/article/`, `docs/management-review/charts/`) | Yalnızca şekil üretimi için |
| `torch`, `torchvision`, `Pillow` | ResNet-50 gözü (`apps/webcam-demo/eye.py`, `eye_server.py`, port 8766) ve görüntü üreten ölçüm betikleri (`experiments/v02-measurements/multi_object_generate.py`) | Yalnızca göz düzeneği için. Bu sayfadaki denemede `torch 2.10.0+cpu`, `torchvision 0.25.0+cpu` kurulu idi; CPU sürümü yeterlidir |
| `resnet50-0676ba61.pth` | ResNet-50 ağırlıkları | Depoda yok; aşağıda indirme adımı var |
| `concept_formation==0.3.9`, `faiss-cpu==1.16.0` | Yalnızca karşılaştırma tabanlarının çapraz denetimi (`src/comparison/crosscheck/`) | İsteğe bağlı; `src/comparison/_vendor/` altına kurulur |

Sekiz özellikli kamera düzeneği (`apps/webcam-demo/server.py`, port 8765) dış bağımlılık istemez: standart kütüphane, numpy, scipy ve depodaki `nra` paketi yeterlidir.

## Kurulum

### PowerShell (Windows)

```powershell
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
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
python -m pip install -e .
# Yalnızca ResNet-50 gözlü düzenek için:
python -m pip install -r requirements-demo.txt
```

Kod `src/` altındadır (`src/nra/`, `src/comparison/`). `python -m pip install -e .` iki paketi düzenlenebilir kipte kurar; böylece `python -m nra.…` ve `python -m comparison.…` çalışır. Komutları depo kökünden çalıştırın ki `results/…` gibi çıktı yolları doğru yere düşsün. `python -m pytest` çekirdek sınamalarını (`tests/`) ve karşılaştırma sınamalarını (`src/comparison/tests/`) birlikte koşar. Düzenlenebilir kurulum yapılmasa da sınamalar çalışır (`pyproject.toml` ve `tests/conftest.py` `src/` klasörünü yola ekler); kamera düzeneği ve deney betikleri de `src/` klasörünü `sys.path`'e kendileri ekler.

Windows konsolunda Türkçe karakterli çıktılar kod sayfası hatası verirse çıktıyı UTF-8'e çevirin:

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

```bash
export PYTHONIOENCODING=utf-8
```

Karşılaştırma koşuları `PYTHONDONTWRITEBYTECODE=1` ile yapılmıştır (protokol Ek C-16: `src/nra/__pycache__` altına yazılmasın diye); aynısını yapmak isterseniz bu ortam değişkenini de ayarlayın.

### ResNet-50 ağırlıklarını indirme

Göz düzeneği ağırlıkları `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` yolunda bekler (`eye.py`, `WEIGHTS`). Dosya torchvision'ın ResNet-50 ağırlıklarıdır (yaklaşık 97,8 MB; kaynak `download.pytorch.org`). `eye.py` dosyayı yalnızca `torch.load(..., weights_only=True)` ile okur ve ResNet'i yeniden eğitmez.

PowerShell:

```powershell
New-Item -ItemType Directory -Force apps/webcam-demo\eye_model | Out-Null
Invoke-WebRequest -Uri https://download.pytorch.org/models/resnet50-0676ba61.pth -OutFile apps/webcam-demo\eye_model\resnet50-0676ba61.pth
Get-FileHash apps/webcam-demo\eye_model\resnet50-0676ba61.pth -Algorithm SHA256
```

bash:

```bash
mkdir -p apps/webcam-demo/eye_model
curl -L -o apps/webcam-demo/eye_model/resnet50-0676ba61.pth https://download.pytorch.org/models/resnet50-0676ba61.pth
sha256sum apps/webcam-demo/eye_model/resnet50-0676ba61.pth
```

torchvision, ağırlık dosyasının adına SHA-256 özetinin ilk sekiz karakterini yazar; indirilen dosyanın özeti `0676ba61` ile başlamalıdır.

Kalibrasyon dosyası (`apps/webcam-demo/eye_calibration_v1.npz`: 64×2048 izdüşüm, merkez ve ölçek) depodadır. Bu kalibrasyon gerçek kamera verisiyle değil, yerel örnek görüntülerden üretilen vekil gösterimlerle hesaplanmıştır.

### İsteğe bağlı: çapraz denetim paketleri

Karşılaştırma tabanları (COBWEB/CLASSIT ve HNSW) proje içinde yazılmıştır; deney sayıları bu koddan gelir. İki hazır paket yalnızca bu kodun zayıf kurulmadığını görmek için, `src/comparison/crosscheck/` betiklerinde kullanılır. Protokolün Ek C-1 kaydına göre paketler genel Python ortamına değil, `src/comparison/_vendor/` klasörüne, bağımlılıksız kurulmuştur. `src/comparison/__init__.py` bu klasörü `PAKETLER` adıyla tanımlar ("yalnızca çapraz denetim"); `check_cobweb.py` ve `check_hnsw.py` onu `sys.path`'in başına ekler. Öteki hiçbir betik bu klasörü kullanmaz.

```bash
python -m pip install --target src/comparison/_vendor --no-deps concept_formation==0.3.9 faiss-cpu==1.16.0
python src/comparison/crosscheck/check_cobweb.py
python src/comparison/crosscheck/check_hnsw.py
```

`faiss-cpu`, `numpy` ve `packaging` ister; protokole göre `concept_formation`'ın bağımlılıkları (`py-search`, `munkres`) çapraz denetimde gerekmedi ve kurulmadı. Çapraz denetimin saklanan sonuçları `results/comparison/verification/` altındadır (`crosscheck_cobweb.json`, `crosscheck_hnsw.json`).

## Sınamalar

### Çekirdek sınamaları

```bash
python -m pytest tests
```

- 107 sınama: 0.1.0'ın 95 sınaması ve 0.2 uzantılarının 12 sınaması (`tests/test_ext_v02.py`).
- Beklenen sonuç: `107 passed`. Bu wiki yazılırken bir makinede yaklaşık 2,5 dakika sürdü; yönetim değerlendirme paketinin kaydında aynı takım 367 saniye sürmüştür (`docs/management-review/test-output-pytest.txt`). Süre makineye göre değişir.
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
python -m pytest src/comparison/tests -q
```

22 sınama (COBWEB/CLASSIT, HNSW, çevirici ve ortak puanlayıcı; tohumlar 810–829). Bu wiki yazılırken `22 passed` verdi, yaklaşık 20 saniye sürdü.

### Kamera düzeneği sınamaları

PowerShell:

```powershell
cd apps/webcam-demo
python -m unittest test_learning test_api test_i18n
```

bash:

```bash
cd apps/webcam-demo
python -m unittest test_learning test_api test_i18n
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

> **NRA'yı denemek için Göz düzeneğini (ResNet-50) kullanın: `apps/webcam-demo` klasöründe `python eye_server.py` (ya da `start.cmd` dosyasını çift tıklayın), sonra http://localhost:8766 adresini açın.** 8765 kapısındaki sekiz sayılık düzenek kayıt için tutulan eski bir deneydir; deneme için onu kullanmayın.

```bash
cd apps/webcam-demo
python eye_server.py      # ResNet-50 gözü: http://localhost:8766
python server.py          # sekiz özellikli eski düzenek: http://localhost:8765
```

Windows'ta `apps/webcam-demo\start.cmd` göz sunucusunu başlatır. Sunucular yalnızca bu bilgisayardan erişilir (`127.0.0.1` ve `::1`); port `PORT` ortam değişkeniyle değiştirilebilir. HTML dosyasını doğrudan açmayın; sayfayı sunucunun adresinden açın. Kullanım: [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]].

## Depoda bulunmayan dosyalar

Aşağıdaki dosyalar **bilerek dağıtılmaz**. Bazıları kişisel kamera verisidir, bazıları çalışma sırasında oluşan durumlardır, bazıları büyük ara dosyalar ya da dışarıdan kurulan ikili paketlerdir.

| Dosya ya da klasör | Ne | Neden yok | Etkisi |
|---|---|---|---|
| `apps/webcam-demo/test_data/phone_regression.npz` | Kayıtlı telefon dizisinin ResNet özellikleri (24 öğretim + 1 ayrı sorgu) | Özel kamera verisi | 4 kamera sınaması atlanır; `experiments/v02-measurements/` altındaki telefon ölçümleri (`measure.py`, `nra2048_*.py`, `sample_memory_measurement.py`, `p1_pre_measurement.py`) çalışmaz |
| `apps/webcam-demo/test_data/phone.jpg` | Tek nesne fotoğrafı | Özel kamera fotoğrafı | `test_api.py` atlanır |
| `goz_durum.pkl`, `durum.pkl` ve `*.bak` yedekleri | Kamera düzeneklerinin canlı bellek durumları | Kişisel çalışma durumu | Düzenekler ilk açılışta boş bellekle başlar |
| `goz_ornekler.f32`, `goz_ornekler.jsonl` | 2048 özellikli ayrı ölçüm kaydı varsayılan olarak kapalı. | Kişisel kamera verisi | `NRA_LOG_SAMPLES=1` |
| `resimler/`, `goz_resimler/` | Gösterimlerin küçük resimleri | Kişisel fotoğraflar | Yok; kullanımla yeniden oluşur |
| `deney_kayitlari/` | Göz sayfasının deney modu kayıtları | Kişisel deney kayıtları | Yok |
| `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` | ResNet-50 ağırlıkları | Büyük, dışarıdan gelen ikili dosya | Yukarıdaki adımla indirilir |
| `experiments/v02-measurements/cok_nesne.npz`, `cok_nesne_sinama.npz` | 48 + 12 sentetik nesnenin ResNet özellikleri (görüntü değil) | Büyük ara veri | `measure.py`, `measure_demo.py`, `multi_object_exam.py`, `p1_pre_measurement.py` çalışmaz. `multi_object_generate.py` ile yeniden üretilebilir (ResNet ağırlıkları gerekir); dondurulmuş özetler `STAGE0_freeze.json` içindedir. Yeniden üretilen dosyanın bu özetlerle aynı çıkıp çıkmadığı bu wiki için denenmedi |
| `results/comparison/<aşama>/durum/*.pkl` | Karşılaştırmanın öğrenme işinin kaydettiği NRA durumları | Büyük ara simülasyon durumları | Birleşim işi (`kos birlesim …`) bu durumları okur; önce öğrenme işi yeniden koşulmalıdır |
| `src/comparison/_vendor/` | `faiss-cpu` ve `concept_formation` | Dışarıdan kurulan ikili paketler | Yalnızca çapraz denetim betikleri etkilenir; yukarıdaki adımla kurulur |

Genel kural: kamera düzeneğinin fotoğrafları, kaydedilmiş özellikleri, canlı bellek durumları ve deney kayıtları; büyük ara simülasyon durumları (`*.pkl`) ve dışarıdan kurulan ikili paketler depoda yoktur. Saklanan deney sonuçları (`results/` altındaki JSON, günlük ve özet dosyaları) ise depodadır; raporlardaki sayılar bu dosyalardan okunabilir.

## Ayrıca bakınız

- [[Kod Rehberi|TR-Kod-Rehberi]] — klasörler ve modüller
- [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]] — deney komutları, tohumlar ve süreler
- [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]] — düzeneğin adım adım kullanımı
- [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]] — ResNet gözü ve örnek belleği
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]] — sınamaların dayandığı değişmezler
- [[SSS|TR-SSS]]
- [[Ana Sayfa|TR-Ana-Sayfa]]
