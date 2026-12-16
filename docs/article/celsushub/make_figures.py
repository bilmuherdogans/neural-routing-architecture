# -*- coding: utf-8 -*-
"""Celsus Hub makalesinin çizimlerini üretir: her şekil bir SVG, sonra Chrome ile PNG.

Draws the figures of the Celsus Hub article: one SVG per figure, then a PNG through Chrome.
Turkish is the source; other languages come from ``figure_strings.json`` (Turkish text -> translation):

    python make_figures.py                     # Turkish: figure-NN-name.svg / .png
    python make_figures.py --lang en,de        # figure-NN-name.en.svg / .png, ...
    python make_figures.py --lang all          # every language
"""
import json
import pathlib
import subprocess
import sys
import unicodedata

OUT = pathlib.Path(__file__).resolve().parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

INK = "#191919"
SEC = "#666666"
BLUE = "#257de0"
ORG = "#f47230"
AQ = "#00b894"
GR = "#b9bfc9"
RED = "#dc3c3d"
LB = "#e8f1fd"
LO = "#fdece3"
LA = "#dff6f1"
LG = "#f3f4f6"
W = 1000


LANGS = ("tr", "en", "de", "fr", "es", "zh", "ar", "ja")
CATALOG = json.loads((OUT / "figure_strings.json").read_text(encoding="utf-8")) if (OUT / "figure_strings.json").exists() else {}
LANG = "tr"
MISSING = set()


def L(s):
    """Turkish figure text in the current language (unchanged in Turkish)."""
    if LANG == "tr" or not any(c.isalpha() for c in s):
        return s
    t = CATALOG.get(s, {}).get(LANG)
    if not t:
        MISSING.add(s)
        return s
    return t


def width(s):
    """Rough text width in em: wide (CJK) characters count 1, others about half."""
    return sum(1.0 if unicodedata.east_asian_width(c) in "WF" else 0.56 for c in s)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=20, fill=INK, anchor="middle", weight="400"):
    t = L(s)
    if t != s and width(t) > width(s) * 1.04:      # a longer translation keeps the Turkish layout: smaller type
        size = round(max(size * 0.62, size * width(s) * 1.04 / width(t)), 1)
    if LANG == "ar" and any("\u0600" <= c <= "\u06ff" for c in t):
        t = "\u202b" + t + "\u202c"            # right-to-left run inside the left-to-right layout of the figure
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{esc(t)}</text>')


def box(x, y, w, h, title, sub=None, fill=LB, stroke=BLUE, dash=False, tsize=21, tfill=INK, sfill=SEC, ssize=16):
    d = ' stroke-dasharray="8 6"' if dash else ''
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" '
         f'stroke="{stroke}" stroke-width="2"{d}/>')
    cy = y + h / 2
    subs = [] if sub is None else (sub if isinstance(sub, list) else [sub])
    total = tsize + len(subs) * (ssize + 6)
    ty = cy - total / 2 + tsize * 0.82
    s += text(x + w / 2, ty, title, tsize, tfill, weight="600")
    for i, line in enumerate(subs):
        s += text(x + w / 2, ty + (ssize + 8) + i * (ssize + 6), line, ssize, sfill)
    return s


def arrow(x1, y1, x2, y2, color=INK, label=None, dash=False, lw=2.5, lsize=16, ldy=-10, lfill=SEC, lanchor="middle", lx=None):
    d = ' stroke-dasharray="8 6"' if dash else ''
    mid = "a" + color.strip("#")
    s = (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
         f'stroke-width="{lw}" marker-end="url(#{mid})"{d}/>')
    if label:
        s += text(lx if lx is not None else (x1 + x2) / 2, (y1 + y2) / 2 + ldy, label, lsize, lfill, lanchor)
    return s


def svg(h, body, title, subtitle=None):
    markers = "".join(
        f'<marker id="a{c.strip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        f'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
        for c in [INK, SEC, BLUE, ORG, AQ, GR, RED])
    head = text(30, 46, title, 27, INK, "start", "700")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
            f'font-family="Segoe UI, Arial, sans-serif"><defs>{markers}</defs>'
            f'<rect width="100%" height="100%" fill="#ffffff"/>{head}{body}</svg>')


def elbow(pts, color=INK, lw=2.5, dash=False):
    d = ' stroke-dasharray="8 6"' if dash else ''
    pp = " ".join(f"{x},{y}" for x, y in pts)
    return (f'<polyline points="{pp}" fill="none" stroke="{color}" stroke-width="{lw}" '
            f'stroke-linejoin="round" marker-end="url(#a{color.strip("#")})"{d}/>')


# ---------------------------------------------------------------- Şekil 1
def fig1():
    h = 670
    b = ""
    bw, bh = 270, 104
    xs = [40, 365, 690]
    y1, y2 = 110, 370
    row1 = [("Bilgisayar", ["192.168.1.10", "MAC: A"], LA, AQ),
            ("Anahtar (switch)", ["MAC tablosuna bakar", "2. katman"], "#ffffff", GR),
            ("Yönlendirici R1", ["ev · ağ geçidi", "192.168.1.1 · NAT"], LB, BLUE)]
    row2 = [("Yönlendirici R2", ["servis sağlayıcı", "OSPF + BGP"], LB, BLUE),
            ("Yönlendirici R3", ["hedef servis sağlayıcı", "BGP"], LB, BLUE),
            ("Web sunucusu", ["abc.com", "203.0.113.80"], LA, AQ)]
    for row, y in ((row1, y1), (row2, y2)):
        for (t, sub, f, st), x in zip(row, xs):
            b += box(x, y, bw, bh, t, sub, f, st, tsize=21, ssize=17)
    for y, ttls in ((y1, ["TTL 64", "TTL 64"]), (y2, ["TTL 62", "TTL 61"])):
        for i in range(2):
            b += arrow(xs[i] + bw + 3, y + bh / 2, xs[i + 1] - 4, y + bh / 2, INK)
            b += text((xs[i] + bw + xs[i + 1]) / 2, y + bh / 2 - 12, ttls[i], 15, SEC)
    b += elbow([(xs[2] + bw / 2, y1 + bh + 3), (xs[2] + bw / 2, 322), (xs[0] + bw / 2, 322), (xs[0] + bw / 2, y2 - 4)], INK)
    b += text(500, 313, "TTL 63  ·  internete çıkış", 15, SEC)
    def band(x1, x2, y, lab):
        return (f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{ORG}" stroke-width="5" stroke-linecap="round"/>'
                + text((x1 + x2) / 2, y + 26, lab, 17, INK))
    cx = [x + bw / 2 for x in xs]
    b += band(cx[0], cx[2], y1 + bh + 20, "Çerçeve 1 · MAC A → MAC R1")
    b += band(cx[0] + 10, cx[1] - 10, y2 + bh + 20, "Çerçeve 3 · R2 → R3")
    b += band(cx[1] + 10, cx[2], y2 + bh + 20, "Çerçeve 4 · R3 → sunucu")
    b += text(xs[0] + bw / 2 + 14, 350, "Çerçeve 2 · R1 → R2", 17, INK, "start")
    b += f'<rect x="30" y="554" width="940" height="92" rx="12" fill="{LA}" stroke="{AQ}" stroke-width="2"/>'
    b += text(500, 592, "IP paketinin hedef adresi (203.0.113.80) yol boyunca değişmez.", 19, INK, weight="600")
    b += text(500, 622, "Değişen: her atlamada yeniden yazılan çerçeve (turuncu) ve azalan TTL sayacı.", 18, INK)
    return svg(h, b, "Bir paketin yolculuğu")


# ---------------------------------------------------------------- Şekil 2
def fig2():
    h = 800
    lanes = [(130, "Bilgisayar"), (380, "Ağ geçidi (R1)"), (630, "DNS çözümleyici"), (870, "Web sunucusu")]
    b = ""
    for x, lab in lanes:
        b += box(x - 105, 78, 210, 52, lab, None, "#ffffff", INK, tsize=19)
        b += f'<line x1="{x}" y1="130" x2="{x}" y2="740" stroke="{GR}" stroke-width="2" stroke-dasharray="4 6"/>'
    msgs = [
        (0, 1, ORG, "1 · ARP isteği (yerel yayın)", True),
        (1, 0, ORG, "2 · ARP yanıtı: MAC R1", False),
        (0, 2, AQ, "3 · DNS sorgusu (UDP 53): “abc.com hangi adreste?”", False),
        (2, 0, AQ, "4 · DNS yanıtı: “203.0.113.80”", False),
        (0, 3, BLUE, "5 · TCP SYN (hedef port 443)", False),
        (3, 0, BLUE, "6 · TCP SYN-ACK", False),
        (0, 3, BLUE, "7 · TCP ACK — bağlantı kuruldu", False),
        (0, 3, BLUE, "8 · TLS el sıkışması (şifreleme anahtarları)", False),
        (0, 3, BLUE, "9 · HTTP GET /", False),
        (3, 0, BLUE, "10 · HTTP 200 OK + sayfa", False),
    ]
    y = 190
    for a, c, col, lab, dash in msgs:
        x1, x2 = lanes[a][0], lanes[c][0]
        pad = 6 if x2 > x1 else -6
        b += arrow(x1 + pad, y, x2 - pad, y, col, None, dash, lw=3)
        b += text(min(x1, x2) + 16, y - 11, lab, 17, INK, "start")
        y += 58
    ly = 776
    for x, col, lab in [(30, ORG, "Komşuyu bulma (ARP)"), (300, AQ, "Adı adrese çevirme (DNS)"), (600, BLUE, "Bağlantı ve sayfa (TCP · TLS · HTTP)")]:
        b += f'<line x1="{x}" y1="{ly - 6}" x2="{x + 36}" y2="{ly - 6}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
        b += text(x + 46, ly, lab, 17, SEC, "start")
    return svg(h, b, "Tarayıcıya abc.com yazdığınızda")


# ---------------------------------------------------------------- Şekil 3
def fig3():
    h = 686
    b = ""
    b += box(30, 76, 420, 64, "Gelen paket · hedef IP 203.0.113.80", None, LA, AQ, tsize=20)
    b += arrow(240, 143, 240, 172, INK)
    tx, tw = 30, 940
    cols = [0, 240, 470, 640]
    heads = ["Hedef ağ", "Sonraki durak", "Arayüz", "Eşleşme"]
    b += f'<rect x="{tx}" y="176" width="{tw}" height="50" rx="10" fill="{INK}"/>'
    for c, hd in zip(cols, heads):
        b += text(tx + c + 20, 209, hd, 19, "#ffffff", "start", "600")
    rows = [
        ("10.20.0.0/16", "10.0.0.2", "Gi0/0", "eşleşmiyor", False),
        ("203.0.0.0/8", "198.51.100.9", "Gi0/1", "ilk 8 bit uyuyor", False),
        ("203.0.113.0/24", "198.51.100.13", "Gi0/2", "ilk 24 bit uyuyor  ✓", True),
        ("0.0.0.0/0", "198.51.100.1", "Gi0/3", "her adrese uyar", False),
    ]
    y = 234
    for i, (net, nh, itf, m, win) in enumerate(rows):
        fill = LB if win else "#ffffff"
        stroke = BLUE if win else GR
        b += f'<rect x="{tx}" y="{y}" width="{tw}" height="58" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="{3 if win else 1.5}"/>'
        ink = SEC if i == 0 else INK
        wt = "700" if win else "400"
        for c, v in zip(cols, (net, nh, itf, m)):
            b += text(tx + c + 20, y + 37, v, 19, ink, "start", wt)
        y += 66
    b += arrow(500, y + 2, 500, y + 30, BLUE, lw=3)
    b += box(250, y + 34, 500, 60, "Gi0/2'den çıkar · sonraki durak 198.51.100.13", None, LB, BLUE, tsize=19)
    b += text(30, 634, "En uzun önek (en özgül ağ) kazanır. Hiçbir özgül satır uymazsa paket varsayılan rotaya", 18, INK, "start")
    b += text(30, 660, "(0.0.0.0/0) gider; o da yoksa paket düşürülür.", 18, INK, "start")
    return svg(h, b, "Yönlendirme tablosunda çıkış kapısını bulmak")


# ---------------------------------------------------------------- Şekil 4
def fig4():
    h = 800
    b = ""
    def panel(y0, lab, sub, r1, r2, miss):
        o = f'<rect x="30" y="{y0}" width="940" height="344" rx="16" fill="{LG}"/>'
        o += text(54, y0 + 38, lab, 22, INK, "start", "700")
        o += text(54, y0 + 64, sub, 17, SEC, "start")
        ya, yb = y0 + 88, y0 + 216
        (t1, s1), (t2, s2) = r1
        o += box(54, ya, 300, 80, t1, s1, "#ffffff", INK, tsize=20, ssize=16)
        o += arrow(358, ya + 40, 420, ya + 40, INK)
        o += box(424, ya, 522, 80, t2, s2, "#ffffff", INK, tsize=20, ssize=16)
        o += elbow([(685, ya + 83), (685, ya + 104), (164, ya + 104), (164, yb - 4)], BLUE, 3)
        x = 54
        for i, (t, sub2) in enumerate(r2):
            last = i == 2
            o += box(x, yb, 220, 80, t, sub2, LA if last else LB, AQ if last else BLUE, tsize=19, ssize=16)
            if not last:
                o += arrow(x + 224, yb + 40, x + 252, yb + 40, BLUE, lw=3)
            x += 256
        o += box(822, yb, 124, 80, miss[0], miss[1], "#ffffff", GR, True, tsize=17, tfill=SEC, ssize=14)
        return o
    b += panel(70, "Ağda: adres yazarsınız, adres bulunur", "nerede olduğuna göre yönlenir",
               [("abc.com", "yazdığınız ad"), ("DNS → 203.0.113.80", "ad, hedef IP adresine çevrilir")],
               [("yönlendirici", "tablosuna bakar"), ("yönlendirici", "tablosuna bakar"), ("abc.com sunucusu", "doğru hedef")],
               ("xyz.org", "gidilmez"))
    b += panel(434, "Zihinde: içerik düşünürsünüz, kavram bulunur", "ne olduğuna göre yönlenir",
               [("“kırmızı araba”", "aklınıza gelen düşünce"), ("kırmızı · tekerlek · cam · yol", "düşüncenin taşıdığı özellikler")],
               [("nöron grubu", "ilgili olan etkinleşir"), ("nöron grubu", "ilgili olan etkinleşir"), ("ARABA kavramı", "doğru hedef")],
               ("yeşil erik", "gelmez"))
    return svg(h, b, "İki ağ, tek soru: doğru hedefe nasıl varılır?")


# ---------------------------------------------------------------- Şekil 5
def fig5():
    h = 760
    b = ""
    b += box(30, 76, 330, 84, "Gözlem (sorgu)", "kırmızı · tekerlekli · camlı", "#ffffff", INK, tsize=20, ssize=17)
    b += arrow(364, 118, 426, 118, INK)
    b += box(430, 76, 220, 84, "ENTRY", "sorguyu başlatır", "#ffffff", INK, tsize=22, ssize=17)
    b += box(30, 260, 300, 104, "Kavram: taşıt", ["üst sınır 6,2 ≥ eşik", "dal açılır"], LB, BLUE, tsize=21, ssize=17)
    b += box(350, 260, 300, 104, "INDEX (yönlendirir)", ["üst sınır 3,1 ≥ eşik", "dal açılır"], LB, BLUE, tsize=21, ssize=17)
    b += box(670, 260, 300, 104, "Kavram: meyve", ["üst sınır 0,4 < eşik", "dal budanır"], "#ffffff", GR, True, tsize=21, tfill=SEC, ssize=17)
    b += arrow(500, 164, 190, 256, BLUE, lw=3)
    b += arrow(530, 164, 510, 256, BLUE, lw=3)
    b += arrow(580, 164, 810, 256, RED, dash=True, lw=3)
    b += text(720, 196, "✕ mesaj gönderilmez", 18, RED, "start", "600")
    b += box(20, 470, 170, 104, "araba", ["kanıt 5,8", "en iyi aday"], LA, AQ, tsize=21, ssize=17)
    b += box(200, 470, 170, 104, "kamyon", ["kanıt 5,1", "yakın rakip"], LB, BLUE, tsize=21, ssize=17)
    b += box(415, 470, 170, 104, "bisiklet", ["kanıt 1,3", "eşiğin altında"], "#ffffff", BLUE, tsize=21, ssize=17)
    b += box(640, 470, 160, 104, "yeşil erik", ["ziyaret", "edilmedi"], "#ffffff", GR, True, tsize=21, tfill=SEC, ssize=17)
    b += box(815, 470, 160, 104, "elma", ["ziyaret", "edilmedi"], "#ffffff", GR, True, tsize=21, tfill=SEC, ssize=17)
    b += arrow(150, 368, 110, 466, BLUE, lw=3)
    b += arrow(210, 368, 280, 466, BLUE, lw=3)
    b += arrow(500, 368, 500, 466, BLUE, lw=3)
    b += arrow(790, 368, 725, 466, GR, dash=True)
    b += arrow(850, 368, 890, 466, GR, dash=True)
    b += f'<rect x="30" y="612" width="940" height="124" rx="12" fill="{LG}"/>'
    b += text(50, 646, "Her düğüm, altındaki kavramların verebileceği en yüksek puan için güvenli bir üst sınır", 18, INK, "start")
    b += text(50, 672, "yayımlar (ağlardaki rota özetinin karşılığı). Üst sınırı eşiği geçemeyen dala girilmez.", 18, INK, "start")
    b += text(50, 712, "Tanıma eşiği bu örnekte 2,0 · sayılar temsilîdir.", 17, SEC, "start")
    return svg(h, b, "NRA'da bir gözlem kavramını nasıl bulur")


# ---------------------------------------------------------------- Şekil 6
def fig6():
    h = 960
    b = ""
    for y0, lab in [(70, "Klasik yapay sinir ağı"), (520, "NRA")]:
        b += f'<rect x="30" y="{y0}" width="940" height="{430 if y0 == 70 else 416}" rx="16" fill="{LG}"/>'
        b += text(54, y0 + 40, lab, 23, INK, "start", "700")
    layers = [4, 6, 6, 3]
    lx = [200, 400, 600, 800]
    pos = []
    for n, x in zip(layers, lx):
        pos.append([(x, 240 + (i - (n - 1) / 2) * 38) for i in range(n)])
    for a, c in zip(pos[:-1], pos[1:]):
        for (x1, yy1) in a:
            for (x2, yy2) in c:
                b += f'<line x1="{x1}" y1="{yy1}" x2="{x2}" y2="{yy2}" stroke="{GR}" stroke-width="1"/>'
    for layer in pos:
        for (x, y) in layer:
            b += f'<circle cx="{x}" cy="{y}" r="12" fill="{ORG}" stroke="#ffffff" stroke-width="2"/>'
    b += text(200, 366, "girdi", 17, SEC)
    b += text(500, 366, "gizli katmanlar", 17, SEC)
    b += text(800, 366, "çıktı", 17, SEC)
    for i, t in enumerate(["Bilgi bütün ağırlıklara yayılır; “araba” tek bir yerde durmaz.",
                           "Öğrenme: bütün veriyle, geri yayılımla, tur tur eğitim.",
                           "Yeni bir sınıf eklemek çoğunlukla yeniden eğitim ister."]):
        b += text(54, 408 + i * 30, "• " + t, 18, INK, "start")
    nodes = {
        "ENTRY": (500, 600, "#ffffff", INK, False),
        "taşıt": (270, 690, LB, BLUE, False),
        "meyve": (580, 690, LB, BLUE, False),
        "araba": (160, 780, LB, BLUE, False),
        "kamyon": (330, 780, LB, BLUE, False),
        "erik": (520, 780, LB, BLUE, False),
        "elma": (690, 780, LB, BLUE, False),
        "kupa (yeni)": (850, 690, LA, AQ, True),
    }
    edges = [("ENTRY", "taşıt", False), ("ENTRY", "meyve", False), ("taşıt", "araba", False), ("taşıt", "kamyon", False),
             ("meyve", "erik", False), ("meyve", "elma", False), ("ENTRY", "kupa (yeni)", True)]
    bw, bh = 140, 50
    for a, c, new in edges:
        x1, yy1 = nodes[a][0], nodes[a][1] + bh / 2
        x2, yy2 = nodes[c][0], nodes[c][1] - bh / 2
        b += arrow(x1, yy1, x2, yy2 - 3, AQ if new else BLUE, dash=new, lw=2.5)
    for name, (x, y, f, st, dash) in nodes.items():
        b += box(x - bw / 2, y - bh / 2, bw, bh, name, None, f, st, dash, tsize=19)
    for i, t in enumerate(["Her kavram ayrı, kimliği olan bir düğümdür.",
                           "Öğrenme: her karşılaşmada, yalnızca ilgili düğümlerde.",
                           "Yeni kavram yeni bir düğümdür; eskiler yerinde kalır."]):
        b += text(54, 848 + i * 30, "• " + t, 18, INK, "start")
    return svg(h, b, "Bilgi nerede duruyor?")


# ---------------------------------------------------------------- Şekil 7
def fig7():
    h = 560
    b = ""
    y, bh = 84, 112
    b += box(30, y, 170, bh, "Kamera", "görüntü", "#ffffff", INK, tsize=21, ssize=17)
    b += arrow(204, y + bh / 2, 236, y + bh / 2, INK)
    b += box(240, y, 400, bh, "ResNet-50 · “göz”", ["hazır eğitilmiş, dondurulmuş", "sınıflandırma katmanı çıkarılmış"], LO, ORG, tsize=21, ssize=17)
    b += arrow(644, y + bh / 2, 676, y + bh / 2, INK)
    b += box(680, y, 290, bh, "2048 → 64 sayı", ["özellik vektörü", "anlam taşımaz"], LO, ORG, tsize=21, ssize=17)
    b += f'<line x1="30" y1="{y + bh + 20}" x2="970" y2="{y + bh + 20}" stroke="{ORG}" stroke-width="5" stroke-linecap="round"/>'
    b += text(500, y + bh + 50, "ALGI · görüntüyü sayıya çevirir; sizin nesnelerinizi öğrenmez", 19, INK, weight="600")
    y2 = 330
    b += elbow([(825, y + bh + 3), (825, 300), (200, 300), (200, y2 - 4)], INK)
    b += box(30, y2, 380, bh, "NRA kavram ağı", ["kavramı oluşturur, yönlendirir", "tanır ya da reddeder"], LB, BLUE, tsize=21, ssize=17)
    b += arrow(414, y2 + 36, 496, y2 + 22, BLUE)
    b += arrow(414, y2 + bh - 36, 496, y2 + bh - 22, BLUE)
    b += box(500, y2 - 8, 470, 56, "“Bunu tanıyorum: kupa”", None, LA, AQ, tsize=20)
    b += box(500, y2 + bh - 48, 470, 56, "“Bunu tanımıyorum”", None, "#ffffff", GR, tsize=20)
    b += f'<line x1="30" y1="{y2 + bh + 20}" x2="970" y2="{y2 + bh + 20}" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"/>'
    b += text(500, y2 + bh + 50, "ÖĞRENME VE HATIRLAMA · NRA", 19, INK, weight="600")
    b += text(30, 540, "Göz değiştirilebilir: ilk düzenekte ResNet yerine sekiz basit ölçüm kullanılıyordu.", 17, SEC, "start")
    return svg(h, b, "ResNet nerede durur, NRA nerede başlar")


# ---------------------------------------------------------------- Şekil 8 (grafik)
def fig8():
    h = 440
    b = ""
    rows = [("Tam arama", "her kavrama tek tek bakar", 10000.0, "10.000"),
            ("NRA 0.1", "yürürlükteki ana sürüm", 642.1, "642"),
            ("NRA deney kolu", "sıkı özet, önce umutlu dal", 130.6, "131")]
    x0, wmax = 290, 540
    y = 84
    b += f'<line x1="{x0}" y1="72" x2="{x0}" y2="{84 + 3 * 88}" stroke="{GR}" stroke-width="1.5"/>'
    for name, sub, v, lab in rows:
        w = max(v / 10000.0 * wmax, 3)
        b += text(x0 - 16, y + 28, name, 20, INK, "end", "600")
        b += text(x0 - 16, y + 52, sub, 16, SEC, "end")
        r = min(4, w / 2)
        b += (f'<path d="M{x0},{y + 8} h{w - r} a{r},{r} 0 0 1 {r},{r} v{50 - 2 * r} '
              f'a{r},{r} 0 0 1 -{r},{r} h-{w - r} z" fill="{BLUE}"/>')
        b += text(x0 + w + 12, y + 41, lab + " düğüm", 20, INK, "start", "600")
        y += 88
    b += text(30, 386, "Sorgu başına ziyaret edilen ortalama düğüm · hazır kurulmuş ağlar · doğrusal ölçek.", 16, SEC, "start")
    b += text(30, 412, "NRA simülasyonu sınama sonuçları: 5 tohum × 300 sorgu. Üç yöntem de aynı tanıma sonucunu verir.", 16, SEC, "start")
    return svg(h, b, "10.000 kavramlık ağda bir sorgu kaç düğüme uğruyor?")


# ---------------------------------------------------------------- Şekil 9 (kupa nerede)
def fig9():
    h = 760
    b = ""
    y, bh = 84, 96
    b += box(30, y, 170, bh, "Kamera", "görüntü", "#ffffff", INK, tsize=21, ssize=17)
    b += arrow(204, y + bh / 2, 236, y + bh / 2, INK)
    b += box(240, y, 300, bh, "Göz (ResNet)", "görüntü → 64 sayı", LO, ORG, tsize=21, ssize=17)
    b += arrow(544, y + bh / 2, 576, y + bh / 2, INK)
    b += box(580, y, 390, bh, "“kupa” düğümü", "sayaçları güncellenir", LB, BLUE, tsize=21, ssize=17)
    b += text(500, y + bh + 34, "ÖĞRENİRKEN · görüntü sayıya çevrilir, görüntünün kendisi tanımada kullanılmaz", 18, INK, weight="600")
    cy = 250
    b += f'<rect x="30" y="{cy}" width="610" height="282" rx="12" fill="{LB}" stroke="{BLUE}" stroke-width="2"/>'
    b += text(54, cy + 40, "“kupa” düğümünde tutulanlar", 22, INK, "start", "700")
    kept = ["Kaç kez görüldüğü", "Her özelliğin toplamı ve kareler toplamı",
            "    → ortalama ve yayılım buradan çıkar", "Zarf: ebeveyne duyurulan özet",
            "Bağlantı sayaçları: deneme / başarı", "En çok 64 örnek gözlem (sayı olarak), 20 olay", "Ad: “kupa”"]
    yy = cy + 78
    for line in kept:
        sub = line.startswith("    ")
        b += text(86 if sub else 54, yy, line.strip() if sub else "• " + line, 18 if sub else 19, SEC if sub else INK, "start")
        yy += 30
    b += f'<rect x="670" y="{cy}" width="300" height="282" rx="12" fill="#ffffff" stroke="{GR}" stroke-width="2" stroke-dasharray="8 6"/>'
    b += text(694, cy + 40, "Tutulmayanlar", 22, INK, "start", "700")
    for i, line in enumerate(["Kupanın resmi", "Eğitilmiş ağırlıklar", "Merkezi bir dizin", "Başka kavramların bilgisi"]):
        b += text(694, cy + 78 + i * 30, "✕ " + line, 19, SEC, "start")
    y3 = 590
    b += box(30, y3, 280, bh, "Kupayı yeniden gösterin", "yeni 64 sayı", "#ffffff", INK, tsize=20, ssize=17)
    b += arrow(314, y3 + bh / 2, 346, y3 + bh / 2, INK)
    b += box(350, y3, 310, bh, "Düğümün özetiyle karşılaştır", "puan eşiği geçiyor mu?", LB, BLUE, tsize=20, ssize=17)
    b += arrow(664, y3 + 30, 696, y3 + 20, BLUE)
    b += arrow(664, y3 + bh - 30, 696, y3 + bh - 20, BLUE)
    b += box(700, y3 - 6, 270, 50, "geçiyor: “kupa”", None, LA, AQ, tsize=19)
    b += box(700, y3 + bh - 44, 270, 50, "geçmiyor: “tanımıyorum”", None, "#ffffff", GR, tsize=19)
    b += text(500, y3 + bh + 38, "HATIRLARKEN · resim aranmaz; sayılar düğümün özetiyle karşılaştırılır", 18, INK, weight="600")
    return svg(h, b, "Bir kupa öğrenildi: nerede duruyor?")


# ---------------------------------------------------------------- Şekil 10 (OSPF komşuluk)
def fig10():
    h = 720
    lanes = [(170, "Yönlendirici R1"), (830, "Yönlendirici R2")]
    b = ""
    for x, lab in lanes:
        b += box(x - 140, 78, 280, 52, lab, None, "#ffffff", INK, tsize=19)
        b += f'<line x1="{x}" y1="130" x2="{x}" y2="520" stroke="{GR}" stroke-width="2" stroke-dasharray="4 6"/>'
    msgs = [
        (0, 1, ORG, "1 · Hello (224.0.0.5, 10 saniyede bir): “Buradayım”", "Init"),
        (1, 0, ORG, "2 · Hello: “Seni gördüm, ben de buradayım”", "2-Way"),
        (0, 1, AQ, "3 · DBD: “Bildiğim bağlantıların özet listesi”", "Exchange"),
        (1, 0, AQ, "4 · DBD: “Benim özet listem”", "Exchange"),
        (0, 1, BLUE, "5 · LSR: “Şu kayıtlar bende yok, gönderir misin?”", "Loading"),
        (1, 0, BLUE, "6 · LSU: “İşte kayıtlar (LSA)”", "Loading"),
        (0, 1, BLUE, "7 · LSAck: “Aldım” — haritalar eşitlendi", "Full"),
    ]
    y = 186
    for a, c, col, lab, state in msgs:
        x1, x2 = lanes[a][0], lanes[c][0]
        pad = 6 if x2 > x1 else -6
        b += arrow(x1 + pad, y, x2 - pad, y, col, None, False, lw=3)
        b += text(190, y - 11, lab, 17, INK, "start")
        b += text(812, y - 11, state, 16, SEC, "end", "600")
        y += 52
    b += box(110, 548, 780, 76, "Herkes aynı haritaya sahip → Dijkstra (SPF) en kısa yolları hesaplar",
             "sonuç yönlendirme tablosuna “O” satırı olarak yazılır", LB, BLUE, tsize=19, ssize=17)
    ly = 664
    for x, col, lab in [(30, ORG, "Komşuyu tanıma"), (250, AQ, "Özet alışverişi"), (470, BLUE, "Eksik ayrıntının istenmesi")]:
        b += f'<line x1="{x}" y1="{ly - 6}" x2="{x + 36}" y2="{ly - 6}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
        b += text(x + 46, ly, lab, 17, SEC, "start")
    b += text(30, 700, "Hello 40 saniye gelmezse komşu düşer; değişiklik duyurulur, yollar yeniden hesaplanır.", 17, SEC, "start")
    return svg(h, b, "İki yönlendirici nasıl komşu olur? (OSPF)")


FIGS = {"figure-03-packet-journey": fig1, "figure-01-domain-name": fig2, "figure-02-routing-table": fig3,
        "figure-05-network-and-mind": fig4, "figure-06-recognition": fig5, "figure-07-ann-vs-nra": fig6,
        "figure-08-resnet": fig7, "figure-10-visits": fig8, "figure-09-where-is-the-mug": fig9, "figure-04-ospf-adjacency": fig10}

if __name__ == "__main__":
    args = sys.argv[1:]
    langs = ["tr"]
    if "--lang" in args:
        i = args.index("--lang")
        v = args[i + 1]
        langs = list(LANGS) if v == "all" else v.split(",")
        args = args[:i] + args[i + 2:]
    only = args
    for LANG in langs:
        suffix = "" if LANG == "tr" else "." + LANG
        for name, fn in FIGS.items():
            if only and name not in only:
                continue
            s = fn()
            if LANG == "ar":
                s = s.replace("<svg ", '<svg xml:lang="ar" ', 1)
            hh = int(s.split('height="')[1].split('"')[0])
            (OUT / f"{name}{suffix}.svg").write_text(s, encoding="utf-8")
            html = OUT / f"{name}{suffix}.html"
            html.write_text('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#fff}svg{display:block}</style>' + s, encoding="utf-8")
            png = OUT / f"{name}{suffix}.png"
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            "--force-device-scale-factor=2", f"--window-size={W},{hh}",
                            f"--screenshot={png}", html.as_uri()], check=True, capture_output=True)
            html.unlink()
            print(LANG, name, png.stat().st_size)
    if MISSING:
        print("untranslated:", len(MISSING))
        for m in sorted(MISSING):
            print("  ", m)
