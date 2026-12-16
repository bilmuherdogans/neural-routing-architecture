"""Duman denemelerinin ortak yardımcıları.

Bu klasördeki betikler 2. aşamanın uygulaması DEĞİLDİR. Yalnızca protokol yazılırken
"bu yol çalışıyor mu, ne kadar sürüyor" sorularına bakmak için yazıldı. Geliştirme ve
sınama tohumlarını kullanmaz; yalnızca aşağıdaki duman tohumlarıyla çalışır.

`nra` paketi yalnızca içe aktarılır; hiçbir dosyası değiştirilmez.
"""
from __future__ import annotations

import os
import sys

import numpy as np

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if KOK not in sys.path:
    sys.path.insert(0, KOK)

from nra.messages import Cost  # noqa: E402
from nra.model import prior_from_predictive  # noqa: E402
from nra.stats import SuffStats  # noqa: E402
from nra.structure import new_concept, place_in_routing  # noqa: E402
from nra.system import System  # noqa: E402

# Duman tohumları: geliştirme (1000–1009), görülmüş sınama (2000–2004, 3000–3004,
# 4000–4004), birim sınamaları (3001–3005, 5100–7522) ve yeni sınama (9000–9009)
# tohumlarının hiçbiriyle çakışmaz.
DUMAN_TOHUMLARI = (801, 802, 803)


def tohum_denetle(seed: int) -> None:
    if seed not in DUMAN_TOHUMLARI:
        raise ValueError(f"duman denemesi yalnızca {DUMAN_TOHUMLARI} tohumlarıyla koşar; verilen: {seed}")


def stats_from_arrays(count: int, n, s1, s2) -> SuffStats:
    s = SuffStats(len(n))
    s.n = np.rint(n).astype(np.int64)
    s.s1 = np.rint(s1).astype(np.int64)
    s.s2 = np.rint(s2).astype(np.int64)
    s.count = int(count)
    return s


def hiyerarsiden_sistem(schema, cfg, dugumler: list, arka_plan: SuffStats, satirlar: list):
    """Herhangi bir hiyerarşiyi NRA biçimli bir grafa çevirir (ortak puanlayıcı için).

    dugumler : [(anahtar, ebeveyn_anahtar | None, exclusive: SuffStats, aggregate: SuffStats)],
               ebeveyn çocuktan önce gelecek biçimde sıralı.
    arka_plan: bütün karşılaşmaların istatistiği (p_0).
    satirlar : [(obs_id, xq, mask, sahip_anahtar | None)] — puanlama kaydı (modelin dışında).

    Kavramın öngörü dağılımı NRA'daki gibi kurulur: aggregate_stats + ebeveynin öngörüsünden
    κ ağırlıklı doğum önseli (kökler için arka plan). Yönlendirme tabloları ve zarflar NRA'nın
    kendi işlemleriyle kurulur.
    """
    sysm = System(schema, cfg)
    st = sysm.state
    st.background.stats = arka_plan.copy()
    st.background._pred = None
    a2c: dict = {}
    derinlik: dict = {}
    for anahtar, ebeveyn, exc, agg in dugumler:
        cid = st.ids.new_concept_id("donusum")
        st.ids.activate(cid, f"dugum={anahtar}")
        if ebeveyn is None:
            pred = st.background.predictive(schema)
            parents = []
            derinlik[anahtar] = 0
        else:
            pred = st.predictive(st.concept(a2c[ebeveyn]))
            parents = [a2c[ebeveyn]]
            derinlik[anahtar] = derinlik[ebeveyn] + 1
        node = new_concept(st, cid, prior_from_predictive(pred, cfg.params.kappa, schema.D), parents)
        node.exclusive_stats = exc.copy()
        node.aggregate_stats = agg.copy()
        node._pred = None
        a2c[anahtar] = cid
    for oid, xq, mask, anahtar in satirlar:
        st.audit.append(int(oid), xq, mask, a2c[anahtar] if anahtar is not None else st.entry.id)
    cost = Cost()
    for anahtar in sorted(derinlik, key=lambda a: -derinlik[a]):
        place_in_routing(st, a2c[anahtar], cost)
    st.seq = len(satirlar)
    st.version += 1
    sysm.since_consolidation = 0
    return sysm, a2c
