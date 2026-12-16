"""8.2 / 7.5: M birden çok elemanlıyken kanonik sahip ve deterministik sıralama (doğrudan denetim)."""
import sys

sys.path.insert(0, __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2, "src")))

from nra import Config
from nra.selection import COMPLETED, QueryResult, select_result

cfg = Config()          # T_tanı = 6, δ_iniş = 1.0, s_min = 1.5


def run(ev, parents, counts):
    r = QueryResult(1, 0, COMPLETED, None, None, None)
    r.evidences, r.parents, r.counts = dict(ev), dict(parents), dict(counts)
    r.S_best = max(ev.values())
    return select_result(r, cfg)


R, A, B, C, D = "CONCEPT_1", "CONCEPT_2", "CONCEPT_10", "CONCEPT_11", "CONCEPT_12"
ok = True


def check(name, cond, got):
    global ok
    ok &= bool(cond)
    print(("GECTI " if cond else "KALDI ") + name + " -> " + str(got))


# 1) ROOT -> A, B -> ortak C; A ve B nitelikli, ROOT değil. M = {A, B}; sahip = C.
par = {R: (), A: (R,), B: (R,), C: (A, B)}
r = run({R: 2.0, A: 9.5, B: 9.6, C: 10.0}, par, {R: 100, A: 50, B: 40, C: 10})
check("1 best=C", r.best == C, r.best)
check("1 M={A,B}", set(r.M) == {A, B}, r.M)
check("1 reported=B (kaniti yuksek)", r.reported == B and r.alternatives == [A], (r.reported, r.alternatives))
check("1 canonical_owner=C", r.canonical_owner == C, r.canonical_owner)

# 2) Kanıt eşit: onaylanmış karşılaşması çok olan öne geçer.
r = run({R: 2.0, A: 9.5, B: 9.5, C: 10.0}, par, {R: 100, A: 40, B: 50, C: 10})
check("2 esit kanit -> sayimi cok olan (B)", r.reported == B, r.reported)

# 3) Kanıt ve sayım eşit: sayısal kimliği küçük olan (CONCEPT_2 < CONCEPT_10; sözlük sırası değil).
r = run({R: 2.0, A: 9.5, B: 9.5, C: 10.0}, par, {R: 100, A: 50, B: 50, C: 10})
check("3 esit kanit+sayim -> kucuk sayisal kimlik (A=CONCEPT_2)", r.reported == A, r.reported)

# 4) M'nin altında iki nitelikli düğüm (C ve torunu D): sahip en genel olan C.
par4 = {R: (), A: (R,), B: (R,), C: (A, B), D: (C,)}
r = run({R: 2.0, A: 9.5, B: 9.6, C: 9.8, D: 10.0}, par4, {R: 100, A: 50, B: 40, C: 10, D: 5})
check("4 best=D, sahip=C (M'nin altindaki en genel nitelikli)", r.best == D and r.canonical_owner == C,
      (r.best, r.canonical_owner))

# 5) M tek elemanlı: sahip = reported_concept (7.5 örneği: E(A)=5.00... eşik üstü sürümü).
par5 = {A: (), B: (A,)}
r = run({A: 9.00, B: 9.06}, par5, {A: 20, B: 10})
check("5 best=B, reported=A, sahip=A", r.best == B and r.reported == A and r.canonical_owner == A,
      (r.best, r.reported, r.canonical_owner))

# 6) Ata eşiğin altındaysa raporlanmaz.
r = run({A: 5.5, B: 6.2}, par5, {A: 20, B: 10})
check("6 esik alti ata raporlanmaz", r.reported == B and r.canonical_owner == B, (r.reported, r.canonical_owner))

print("SONUC:", "hepsi gecti" if ok else "HATA VAR")
