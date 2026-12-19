"""Öğrenme ölçüleri (yedi soru). Katmanın günlüğünden ve sayaçlarından hesaplanır.

Bunlar tanıma ölçülerinin (doğru, yanlış, susma, yabancı kabulü) yerine geçmez; yanına gelir.
Strateji öğrenimini bir deneyde okumak için nesne zorluğu ve hata oranı eşit tutulmalı,
``strategy_frozen=True`` ile bir kontrol kolu koşulmalıdır.
"""
from __future__ import annotations


def learned(ident, min_traces: int = 2) -> bool:
    """Kimlik "öğrenildi" sayılır: en az iki bağımsız iz ve çekirdeğe bildirilmiş."""
    return len(ident.traces) >= min_traces and not ident.tentative and ident.token is not None


def summary(layer, period: int = 100) -> dict:
    c = layer.counters
    ids = list(layer.ids.values())
    done = [i for i in ids if learned(i)]
    frames = sum(r.n_frames for i in ids for r in i.traces.values())
    traces = sum(len(i.traces) for i in ids)
    undos = [e for e in layer.journal if e["kind"] == "undo"]
    asked = c.get("question", 0)
    D = len(layer.bg.s) if layer.bg.s is not None else 0
    stored = traces + sum(len(i.exemplars) for i in ids) + sum(3 * 3 for _ in layer.sets)
    # 7) strateji öğrenimi: kimliğin doğumundan öğrenilmiş sayılmasına kadar geçen iz sayısı, doğum dönemine göre
    curve: dict = {}
    for i in done:
        seqs = sorted(r.seq for r in i.traces.values())
        curve.setdefault(i.born // period, []).append(seqs[1] - i.born)
    return {
        "learning_efficiency": {"learned": len(done),
                                "traces_per_learned": round(traces / len(done), 2) if done else None,
                                "frames_per_learned": round(frames / len(done), 2) if done else None},
        "error_correction": {"undone": len(undos),
                             "mean_delay_traces": round(sum(e["delay"] for e in undos) / len(undos), 2) if undos else None,
                             "hypotheses_rejected": c.get("hyp_rejected", 0)},
        "order_robustness": None,     # tek koşudan ölçülemez: aynı izleri farklı sırayla verip `compare_orders` kullanın
        "retention": {"retention_rejections": c.get("hyp_rejected", 0)},
        "user_load": {"questions": asked, "answers": c.get("answer", 0),
                      "questions_per_learned": round(asked / len(done), 2) if done else None},
        "memory": {"identities": len(ids), "stored_vectors": stored, "dim": D,
                   "bytes_estimate": int(stored * D * 4),
                   "vectors_per_learned": round(stored / len(done), 2) if done else None},
        "strategy_learning": {str(k * period): round(sum(v) / len(v), 2) for k, v in sorted(curve.items())},
        "decisions": {k: c.get(k, 0) for k in ("link", "new", "hyp_open", "hyp_resolve", "hyp_expire", "wait",
                                              "named", "commit")},
    }


def partition(layer) -> dict:
    """iz numarası → kimlik. Sıra dayanıklılığı ve doğruluk hesabı için."""
    return {tid: i.id for i in layer.ids.values() for tid in i.traces}


def compare_orders(part_a: dict, part_b: dict) -> float:
    """Aynı izlerin iki farklı sırayla işlenmesinden çıkan iki bölüntünün uyuşması (Rand indeksi, 0–1)."""
    keys = sorted(set(part_a) & set(part_b))
    n = len(keys)
    if n < 2:
        return 1.0
    agree = 0
    for i in range(n):
        for j in range(i + 1, n):
            agree += (part_a[keys[i]] == part_a[keys[j]]) == (part_b[keys[i]] == part_b[keys[j]])
    return agree / (n * (n - 1) / 2)
