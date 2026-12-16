"""Saklanan arama kolu sonuçlarını (results/search_arm/test_rows.json) bağımsız yeniden koşuyla karşılaştırır."""
import json
import os

ROOT = __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2))
HERE = os.path.dirname(os.path.abspath(__file__))

d = json.load(open(os.path.join(ROOT, "results", "search_arm", "test_rows.json"), encoding="utf-8"))
x0 = [x for x in d if x["seed"] == 3000 and x["N"] == 100][0]
arms = x0["arms"]
print("arms tipi:", type(arms).__name__)
if isinstance(arms, dict):
    k0 = list(arms.keys())[0]
    print("kollar:", list(arms.keys()))
    print("ornek kol alanlari:", {k: (round(v, 3) if isinstance(v, float) else (v if not isinstance(v, (dict, list)) else type(v).__name__))
                               for k, v in arms[k0].items()})
    sub = arms[k0]
    for kk, vv in sub.items():
        if isinstance(vv, dict):
            print("  alt:", kk, {a: (round(b, 3) if isinstance(b, float) else (b if not isinstance(b, (dict, list)) else type(b).__name__))
                                for a, b in list(vv.items())[:14]})
else:
    print("ornek:", arms[0])

NAMES = {"box+level": ("box", "level", 1), "box+best_first": ("box", "best_first", 1),
         "functional+level": ("functional", "level", 1), "functional+best_first": ("functional", "best_first", 1),
         "functional+best_first(toplu 8)": ("functional", "best_first", 8)}


def find_mean(arm: dict, field: str):
    """Kol sözlüğünde V_total ortalamasını bulmaya çalışır (yapı ne olursa olsun)."""
    stack = [arm]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            if field in cur:
                v = cur[field]
                return v.get("mean") if isinstance(v, dict) else v
            stack.extend(cur.values())
    return None


for x in d:
    p = os.path.join(HERE, f"out_search_arm_{x['N']}_{x['seed']}.json")
    if not os.path.exists(p):
        continue
    mine = json.load(open(p, encoding="utf-8"))
    print(f"--- N = {x['N']}, tohum = {x['seed']} | guvenlik ihlali = {mine['safety']['violations']} / {mine['safety']['checked']}"
          f" | uretimle fark = {mine['box_level_vs_production_mismatch']}")
    for name, arm in (x["arms"].items() if isinstance(x["arms"], dict) else []):
        key = name.replace(" ", "")
        m = None
        for mk, mv in mine["arms"].items():
            if mk.replace(" ", "") == key:
                m = mv
        v = find_mean(arm, "V_total")
        h = find_mean(arm, "hops")
        if m is not None:
            print(f"   {name:36s} ziyaret: saklanan {v:.2f} / benim {m['V']:.2f}   atlama: saklanan {h:.1f} / benim {m['hops']:.1f}"
                  f"   kesinlik hatasi {m['exactness_errors']}")
        else:
            print(f"   {name:36s} ziyaret: saklanan {v}   (bende bu kol yok)")
