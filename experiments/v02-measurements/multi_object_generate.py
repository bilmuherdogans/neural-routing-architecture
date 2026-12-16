"""Cok nesneli sentetik goruntu akisi: her goruntu gercek ResNet-50'den gecer, 2048 ham sayi kaydedilir.

Nesne = (bicim, dolgu rengi, desen, kenar rengi). Gorunum = rastgele donme, olcek, konum, hafif renk ve isik
degisimi, gurultulu acik zemin. Tek bir goruntu bile diske yazilmaz; yalnizca sayilar.
Cikti npz: emb (N,2048) float32, obj (N,) int, role (N,) str: 'ogret' | 'sina' | 'yeni', view (N,) int.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]; DEMO = ROOT / "apps" / "webcam-demo"
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(DEMO))

OUT = Path(sys.argv[1])
BASE = int(sys.argv[2]) if len(sys.argv) > 2 else 0   # 0: gelistirme kumesi; baska deger: ayri katalog ve gorunumler
N_OBJ, N_TEACH, N_TEST, N_NOVEL, N_NOVEL_VIEWS = 48, 6, 4, 12, 3
rng = np.random.default_rng(20261122 + BASE)

SHAPES = ["daire", "kare", "ucgen", "altigen", "yildiz", "halka", "hilal", "kapsul"]
PATTERNS = ["duz", "cizgili", "noktali", "kareli", "capraz"]
PALETTE = [(220, 40, 40), (40, 160, 60), (40, 80, 220), (240, 200, 30), (200, 60, 200), (30, 190, 200),
           (250, 130, 20), (120, 70, 20), (90, 90, 90), (250, 170, 190), (130, 200, 60), (60, 40, 140)]


def make_catalog(n, seed_offset=0):
    cat = []
    r = np.random.default_rng(777 + 1000 * BASE + seed_offset)
    seen = set()
    while len(cat) < n:
        spec = (SHAPES[r.integers(len(SHAPES))], tuple(PALETTE[r.integers(len(PALETTE))]),
                PATTERNS[r.integers(len(PATTERNS))], tuple(PALETTE[r.integers(len(PALETTE))]))
        if spec in seen or spec[1] == spec[3]:
            continue
        seen.add(spec); cat.append(spec)
    return cat


def poly(shape, cx, cy, rad, rot):
    if shape == "daire":
        return None
    k = {"kare": 4, "ucgen": 3, "altigen": 6}.get(shape)
    pts = []
    if shape == "yildiz":
        for i in range(10):
            rr = rad if i % 2 == 0 else rad * 0.45
            a = rot + i * np.pi / 5
            pts.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    elif k:
        for i in range(k):
            a = rot + i * 2 * np.pi / k
            pts.append((cx + rad * np.cos(a), cy + rad * np.sin(a)))
    return pts


def render(spec, r):
    shape, fill, pattern, edge = spec
    S = 224
    base = int(r.integers(205, 240))
    img = np.full((S, S, 3), base, np.uint8) + r.integers(-8, 9, (S, S, 3)).astype(np.int16).clip(-255, 255).astype(np.uint8) * 0
    noise = r.normal(0, 6, (S, S, 3))
    img = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    jit = lambda c: tuple(int(np.clip(v + r.integers(-18, 19), 0, 255)) for v in c)
    f, e = jit(fill), jit(edge)
    rad = float(r.uniform(45, 85)); cx = float(r.uniform(rad + 10, S - rad - 10)); cy = float(r.uniform(rad + 10, S - rad - 10))
    rot = float(r.uniform(0, 2 * np.pi))
    box = [cx - rad, cy - rad, cx + rad, cy + rad]
    if shape == "daire":
        d.ellipse(box, fill=f, outline=e, width=6)
    elif shape == "halka":
        d.ellipse(box, fill=f, outline=e, width=6)
        d.ellipse([cx - rad * 0.45, cy - rad * 0.45, cx + rad * 0.45, cy + rad * 0.45], fill=(base, base, base), outline=e, width=4)
    elif shape == "hilal":
        d.ellipse(box, fill=f, outline=e, width=6)
        dx, dy = rad * 0.45 * np.cos(rot), rad * 0.45 * np.sin(rot)
        d.ellipse([cx - rad * 0.85 + dx, cy - rad * 0.85 + dy, cx + rad * 0.85 + dx, cy + rad * 0.85 + dy], fill=(base, base, base))
    elif shape == "kapsul":
        im2 = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
        d2.rounded_rectangle([cx - rad, cy - rad * 0.45, cx + rad, cy + rad * 0.45], radius=int(rad * 0.45), fill=f + (255,), outline=e + (255,), width=6)
        im2 = im2.rotate(np.degrees(rot), center=(cx, cy), resample=Image.BILINEAR)
        im.paste(im2, (0, 0), im2); d = ImageDraw.Draw(im)
    else:
        d.polygon(poly(shape, cx, cy, rad, rot), fill=f, outline=e)
        d.line(poly(shape, cx, cy, rad, rot) + [poly(shape, cx, cy, rad, rot)[0]], fill=e, width=6)
    # desen: bicimin icine maske ile
    if pattern != "duz":
        mask = Image.new("L", (S, S), 0); md = ImageDraw.Draw(mask)
        if shape in ("daire", "halka", "hilal"):
            md.ellipse([cx - rad * 0.8, cy - rad * 0.8, cx + rad * 0.8, cy + rad * 0.8], fill=255)
        elif shape == "kapsul":
            md.ellipse([cx - rad * 0.5, cy - rad * 0.3, cx + rad * 0.5, cy + rad * 0.3], fill=255)
        else:
            md.polygon(poly(shape, cx, cy, rad * 0.75, rot), fill=255)
        pat = Image.new("RGB", (S, S), f); pd = ImageDraw.Draw(pat)
        step = int(r.integers(10, 16)); ph = int(r.integers(0, step))
        if pattern == "cizgili":
            for y in range(ph, S, step): pd.line([(0, y), (S, y)], fill=e, width=3)
        elif pattern == "noktali":
            for y in range(ph, S, step):
                for x in range(ph, S, step): pd.ellipse([x - 2, y - 2, x + 2, y + 2], fill=e)
        elif pattern == "kareli":
            for y in range(ph, S, step): pd.line([(0, y), (S, y)], fill=e, width=2)
            for x in range(ph, S, step): pd.line([(x, 0), (x, S)], fill=e, width=2)
        elif pattern == "capraz":
            for k in range(-S, 2 * S, step): pd.line([(k, 0), (k + S, S)], fill=e, width=3)
        pat = pat.rotate(np.degrees(rot), center=(cx, cy), resample=Image.BILINEAR, fillcolor=f)
        im.paste(pat, (0, 0), mask)
    # isik degisimi
    gain = float(r.uniform(0.85, 1.15))
    arr = np.clip(np.asarray(im, np.float32) * gain, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def main():
    from eye import Eye as Calibration
    eye = Calibration()
    taught = make_catalog(N_OBJ)
    novel = [s for s in make_catalog(N_OBJ + N_NOVEL + 20, seed_offset=1) if s not in taught][:N_NOVEL]
    rows, objs, roles, views = [], [], [], []
    def add(spec, oid, role, k):
        im = render(spec, rng)
        rows.append(eye.embed(im)); objs.append(oid); roles.append(role); views.append(k)
    for oid, spec in enumerate(taught):
        for k in range(N_TEACH): add(spec, oid, "ogret", k)
        for k in range(N_TEST): add(spec, oid, "sina", k)
        print(f"nesne {oid+1}/{N_OBJ}", flush=True)
    for j, spec in enumerate(novel):
        for k in range(N_NOVEL_VIEWS): add(spec, 1000 + j, "yeni", k)
    np.savez(OUT, emb=np.stack(rows).astype(np.float32), obj=np.array(objs), role=np.array(roles), view=np.array(views),
             katalog=np.array([repr(s) for s in taught]), yeni_katalog=np.array([repr(s) for s in novel]), calib_id=eye.calib_id)
    print("yazildi", OUT, len(rows))


if __name__ == "__main__":
    main()
