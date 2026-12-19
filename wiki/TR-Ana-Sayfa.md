# NRA — Sinirsel Yönlendirme Mimarisi (Türkçe Wiki)

NRA (Neural Routing Architecture), bilgisayar ağlarının merkezsiz yönlendirme mantığını öğrenmeye taşıyan bir araştırma prototipidir. Her kavram kimliği olan bir düğümdür. Düğümler yalnızca komşularıyla konuşur ve güvenli üst sınır özetleri (zarflar) yayımlar. Gözlem, ait olduğu kavrama durak durak yönlendirilir; uygun kavram yoksa sistem **"tanımıyorum"** der. Bu wiki projenin kavramlarını, kodunu, deneylerini ve bugünkü durumunu belgeler.

> **Durum:** Araştırma prototipi (TRL 3). Yönlendirme sınamalarda tam aramayla aynı sonucu veriyor. Öğrenme kalitesinde yerleşik yöntemlerden üstünlük **gösterilmedi**. Ayrıntı: [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]].

## Nereden başlamalı?

| Amacınız | Okuyun |
|---|---|
| Fikri anlamak | [Ağ Temelleri](TR-Ag-Temelleri) → [Beyin ve Yönlendirme Benzetmesi](TR-Beyin-ve-Yonlendirme-Benzetmesi) → [Mimari](TR-Mimari) |
| Sinir ağlarıyla farkı görmek | [NRA ve Yapay Sinir Ağları](TR-NRA-ve-Yapay-Sinir-Aglari) |
| Kamerayla denemek | [Kurulum ve Testler](TR-Kurulum-ve-Testler) → [Kamera Düzeneği Kullanım Kılavuzu](TR-Kamera-Duzenegi-Kullanim-Kilavuzu) |
| Öğrettiğimi kendi programımda kullanmak | [Entegrasyon Kılavuzu](TR-Entegrasyon-Kilavuzu) |
| Kodu incelemek | [Kod Rehberi](TR-Kod-Rehberi) → [Şartname ve Değişmezler](TR-Sartname-ve-Degismezler) |
| Sonuçları değerlendirmek | [Sonuçlar ve Değerlendirme](TR-Sonuclar-ve-Degerlendirme) → [Deneyleri Yeniden Üretme](TR-Deneyleri-Yeniden-Uretme) |
| Katkıda bulunmak | [Yol Haritası ve Katkı](TR-Yol-Haritasi-ve-Katki) |

## Bütün sayfalar

**Kavramlar**
1. [[Ağ Temelleri|TR-Ag-Temelleri]]: bir paketin yolculuğu, DHCP, DNS, ARP, yönlendirme protokolleri ve NRA'daki karşılıkları
2. [[Beyin ve Yönlendirme Benzetmesi|TR-Beyin-ve-Yonlendirme-Benzetmesi]]: benzetme ve sınırları
3. [[Mimari|TR-Mimari]]: düğümler, zarflar, tanıma, iki hızlı öğrenme, aday kavramlar
4. [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]]: bilginin yeri, öğrenme biçimi, izlenebilirlik
5. [[Göz: ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]]: ResNet-50 gözü, düğümde ne tutulur, kalıcılık
6. [[Kullanım Alanları|TR-Kullanim-Alanlari]]: az veriyle çalışan fabrika örneği

**Kullanım**

7. [[Kurulum ve Testler|TR-Kurulum-ve-Testler]]
8. [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]]
9. [[Kod Rehberi|TR-Kod-Rehberi]]
10. [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]]

**Kanıt ve durum**

11. [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]]
12. [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]] · [[Standart Veri Kümelerinde Kıyaslama|TR-Kiyaslama-Testleri]]
13. [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
14. [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]]

**Başvuru**

15. [[Sözlük|TR-Sozluk]]
16. [[Sık Sorulan Sorular|TR-SSS]]
17. [[Kaynaklar|TR-Kaynaklar]]

## Bir bakışta NRA

![Ağda adres, zihinde içerik hedefi belirler](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-05-network-and-mind.png)

*Ağda adres, zihinde içerik hedefi belirler.*

| Bilgisayar ağı | NRA |
|---|---|
| Yönlendirici | Kavram düğümü |
| Rota özeti | Zarf (güvenli üst sınır) |
| OSPF LSA | Ebeveyne özet duyurusu |
| TTL | Derinlik sınırı |
| ICMP "hedefe ulaşılamıyor" | "Tanımıyorum" |
| `traceroute` | Karar izi |

## Makale

Bu wikinin kavram sayfaları, [Celsus Hub'da yayımlanan makaleden](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c) belge düzenine aktarılmıştır: *"Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)"*.

## Lisans

Kod [PolyForm Noncommercial 1.0.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE), belgeler [CC BY-NC-SA 4.0](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/LICENSE-docs) lisanslıdır. Ticari kullanım izinli değildir.

## Diğer diller

[English](EN-Home) · [Deutsch](DE-Home) · [Français](FR-Home) · [Español](ES-Home) · [中文](ZH-Home) · [العربية](AR-Home) · [日本語](JA-Home)
