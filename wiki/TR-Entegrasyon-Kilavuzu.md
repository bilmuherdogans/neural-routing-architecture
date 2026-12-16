🌐 **Türkçe** · [English](EN-Integration-Guide)

# Entegrasyon Kılavuzu

Bu sayfa, Göz düzeneğinde (http://localhost:8766) öğrettiğiniz nesneleri başka bir programın nasıl kullanacağını anlatır. İki yol var:

| | 1. Dosya olarak indirmek | 2. Çalışan düzeneğe sormak |
|---|---|---|
| Nasıl | `nra-objects.json` + [`nra_objects.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/nra_objects.py) | `localhost:8766` adresine HTTP isteği |
| Düzenek çalışıyor olmalı mı? | Hayır | Evet, aynı bilgisayarda |
| Dil | Python (dosya biçimi açıktır, aşağıda) | HTTP isteği atabilen her dil |
| Yeni nesne öğretebilir mi? | Hayır, yalnızca tanır | Evet |
| NRA'nın kendi cevabı | Yok | `nra` alanında var |
| Ne zaman uygun | Başka bir bilgisayar, sunucu, Raspberry Pi türü cihaz | Bir fikri hızlıca denemek, düzeneğin yanında çalışan program |

> **Durum:** araştırma prototipi (TRL 3). İki yol da örnek resimlerle sınandı, gerçek bir üründe denenmedi. Lisans ticari kullanıma izin vermez (bkz. [Lisans](#lisans)).

## Ne aktarılıyor?

Sayfadaki asıl cevap **örnek belleğinden** gelir: her nesne için, sabit bir ResNet-50 modelinin ürettiği en çok 48 vektör (her biri 2048 sayı). İndirilen dosyada bu vektörler, nesne adları ve karar eşikleri vardır.

- **Kamera görüntüsü yoktur.**
- NRA'nın kendi kavram grafı **yoktur**. Dosya, sayfanın asıl cevabının aynısını verir; `[NRA: …]` notunu vermez.
- **Yüz ya da kişi öğrettiyseniz dosyayı kişisel veri sayın.** O sayılarla kişi tanınabilir.

## 1. yol: Dosya olarak indirmek

1. Nesnelerinizi öğretin. Her biri için en az 3 örnek gerekir; 6–10 farklı görünüm daha iyi sonuç verir.
2. **Ad verin.** Adsız nesneler dosyada "nesne 2" diye görünür.
3. Sayfada **Başka bir sistemde kullan** bölümünü açıp **Öğrettiklerimi indir (JSON)** düğmesine basın.
4. Öteki sisteme üç dosya kopyalayın: `nra-objects.json`, `nra_objects.py` ve ağırlık dosyası `resnet50-0676ba61.pth` ([indir](https://download.pytorch.org/models/resnet50-0676ba61.pth), 98 MB).
5. Paketleri kurun: `pip install numpy torch torchvision pillow`

Komut satırından:

```bash
python nra_objects.py nra-objects.json foto.png --weights resnet50-0676ba61.pth
```

```json
{"image": "foto.png", "tone": "known", "object": "OBJECT_1", "name": "kupa", "similarity": 0.986}
```

Kendi kodunuzdan:

```python
from nra_objects import ObjectRecognizer

tanıyıcı = ObjectRecognizer.load("nra-objects.json", weights="resnet50-0676ba61.pth")
cevap = tanıyıcı.recognize_image("foto.png")           # dosya yolu ya da PIL görüntüsü

if cevap["tone"] == "known":
    print("Bu:", cevap["name"])
elif cevap["tone"] == "unsure":
    print("Şu olabilir:", cevap["name"])
else:
    print("Bunu bilmiyorum.")
```

Yeni bir şey öğretince dosyayı yeniden indirin; dosya bir kopyadır, kendiliğinden güncellenmez.

### Cevabı okumak

| `tone` | Anlamı | Programınız ne yapmalı |
|---|---|---|
| `known` | Yeterince benziyor, birkaç örnek destekliyor ve öteki nesnelerden açıkça önde | `name` değerini kullanın |
| `unsure` | Benziyor ama desteği zayıf ya da başka bir nesneye çok yakın | Bir insana sorun ya da yeniden bakın |
| `unknown` | Öğretilen hiçbir şeye benzemiyor ya da nesnenin 3'ten az örneği var | Tahmin yürütmeyin |

`similarity` kosinüs benzerliğidir, **olasılık değildir**. 0,90 "yüzde 90 emin" demek değildir.

### Önce resmi kırpın

Sayfa, bakmadan önce nesneyi kamera görüntüsünden kesip alır. Programınız da aynısını yapmalı, yoksa tanıma bozulur:

- her resimde tek nesne;
- nesnenin çevresinde, uzun kenarının yaklaşık 1,3 katı bir **kare**;
- öğretirkenkine benzer arka plan, ışık ve kamera. Farklı kamera çoğunlukla yeni örnek ister.

## 2. yol: Çalışan düzeneğe sormak

`eye_server.py` çalışırken aynı bilgisayardaki programlar, sayfanın kullandığı API'yi kullanabilir.

```python
import base64, json, urllib.request

def sor(yol, govde):
    istek = urllib.request.Request("http://localhost:8766" + yol, json.dumps(govde).encode(),
                                   {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(istek))

resim = "data:image/png;base64," + base64.b64encode(open("foto.png", "rb").read()).decode()
cevap = sor("/api/recognize", {"image": resim})
print(cevap["tone"], cevap.get("object_label"), cevap.get("similarity"))
```

Aynısı JavaScript ile (Node.js 18 ya da üstü):

```js
import { readFileSync } from "node:fs";
const image = "data:image/png;base64," + readFileSync("foto.png").toString("base64");
const res = await fetch("http://localhost:8766/api/recognize", {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ image }),
});
const cevap = await res.json();
console.log(cevap.tone, cevap.object_label, cevap.similarity);
```

| İstek | Gövde | Ne yapar |
|---|---|---|
| `POST /api/recognize` | `{"image"}` | Tanır; hiçbir şey öğretmez |
| `POST /api/observe` | `{"image", "name"}` | Bir örnek **öğretir**; geri alınamaz |
| `GET /api/status` | – | Nesneleri (`objects`) ve belleğin durumunu listeler |
| `POST /api/object_name` | `{"object": "OBJECT_1", "name": "kupa"}` | Nesnenin adını değiştirir |
| `GET /api/export` | – | `nra-objects.json` dosyasını indirir |
| `POST /api/reset` | `{}` | **Öğretilen her şeyi siler** |

- `image`, JPEG ya da PNG veri adresidir: en çok 400 KB, her kenarı 16–1024 piksel. 224×224'e küçültülür; yukarıdaki kırpma kuralı burada da geçerlidir.
- Cevabın başlıca alanları: `tone`, `object_label` (ad), `best` (nesnenin kimliği), `similarity`, `message` (Türkçe metin) ve `nra` (NRA'nın kendi cevabı).
- Hatada cevap `{"ok": false, "message": "…"}` olur; HTTP kodu 400 ya da üstüdür.

> **Sunucu yalnızca bu bilgisayara cevap verir.** Parolası yoktur; bu yüzden yalnızca `localhost`'u dinler ve başka sitelerin sayfalarından gelen istekleri reddeder. Bu hâliyle ağa açmayın. Başka bir bilgisayar için 1. yolu kullanın ya da önüne kimlik doğrulaması olan kendi servisinizi koyun.

## Dosya biçimi

Dosyayı başka bir dilden okumak isteyenler için. `nra-objects.json`, sürüm 1:

| Alan | İçerik |
|---|---|
| `format`, `version` | `"nra-objects"`, `1` |
| `encoder` | Vektörleri hangi modelin ürettiği ve resmin nasıl hazırlandığı (boyut, ortalama, standart sapma) |
| `rules` | `min_similarity` 0,80, `min_support` 0,76, `margin` 0,04, `min_samples` 3 |
| `objects[]` | `id`, `name`, `named` (adı kullanıcı mı verdi?), `vectors[]` |

Her vektör, birim uzunluğa ölçeklenmiş 2048 adet little-endian float32 sayının base64 hâlidir. Karar kuralı:

1. Yeni resmin vektörünü birim uzunluğa ölçekleyin ve kayıtlı her vektörle iç çarpımını alın.
2. Her nesnenin puanı en yüksek değeri, desteği en yüksek üç değerinin ortalamasıdır.
3. En iyi puan `min_similarity` altındaysa: `unknown`.
4. İkinci nesne `margin` değerinden daha yakınsa: `unsure`.
5. Nesnenin vektör sayısı `min_samples` altındaysa: `unknown`.
6. Desteği en az `min_support` ise: `known`, değilse `unsure`.

Vektörler yalnızca aynı model ve aynı ağırlıklarla üretilenlerle karşılaştırılabilir. [`test_export.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/test_export.py), `nra_objects.py` ile düzeneğin kendi belleğinin aynı cevabı verdiğini denetler.

## Başka bir Göz düzeneğine taşımak

Öğretmeye başka bir bilgisayarda devam etmek için iki sunucuyu da durdurun, `goz_durum.pkl` dosyasını ve `goz_resimler/` klasörünü (küçük resimler, yani **kamera görüntüleri**) öteki `apps/webcam-demo` klasörüne kopyalayın. İki tarafta kodun aynı sürümü olmalı. Bu işlem oradaki belleğin yerine geçer; iki bellek henüz birleştirilemez.

> `.pkl` dosyası açılırken kod çalıştırabilir. Yalnızca kendi dosyanızı kopyalayın, başkasından geleni açmayın. `nra-objects.json` dosyasında bu risk yoktur.

## Henüz olmayanlar

- `nra-objects.json` dosyasını bir düzeneğe geri yüklemek ya da iki belleği birleştirmek.
- NRA'nın kavram grafını dışarı aktarmak.
- Kimlik doğrulamalı ağ erişimi, hazır paket (`pip install`) ya da mobil cihazlar için ONNX modeli.

## Lisans

Kod [PolyForm Noncommercial 1.0.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE) lisanslıdır: araştırma, eğitim ve kişisel kullanım serbesttir, ticari kullanıma izin verilmez.

Ayrıca bakın: [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]] · [[Göz: ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]] · [[Kod Rehberi|TR-Kod-Rehberi]]
