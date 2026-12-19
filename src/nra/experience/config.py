"""Deneyim katmanının ayarları.

Buradaki sayıların HİÇBİRİ ölçümle doğrulanmış değildir; başlangıç değerleridir.
Katman ``enabled=False`` iken hiçbir şey yapmaz.
"""
from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class ExpConfig:
    enabled: bool = True

    # --- 2. geçici iz belleği ve 3. fiziksel süreklilik
    trace_gap_s: float = 2.0          # kareler arası bu süre aşılırsa iz kapanır
    trace_break_cos: float = 0.30     # ardışık iki kare bu kadar benzemiyorsa iz kapanır (ham kosinüs)
    trace_max_frames: int = 64        # bir izde tutulan en çok kare (fazlası özet istatistiğe girer, saklanmaz)
    trace_min_frames: int = 2         # daha kısa iz kimlik kararına girmez
    recent_traces: int = 64           # kısa süreli bellek: kapanmış son izler
    recent_ttl_s: float = 900.0       # bu süreden eski iz kısa süreli bellekten düşer
    box_iou_min: float = 0.20         # kutu verilmişse ardışık karelerde en az örtüşme

    # --- benzerlik (merkezlenmiş kosinüs) ve bağ
    link_floor: float = 0.35          # bunun altındaki eşleşme aday bile sayılmaz
    link_high: float = 0.70           # bunun üstü ve belirgin farkla: belirsizlik düşük
    margin_ref: float = 0.15          # birinci-ikinci farkı bu değerde "tam ayrışmış" sayılır
    same_session_auto_link: bool = False   # aynı oturumda otomatik bağ yok (yalnız güvenilir çapa ile)

    # --- 4. alternatif hipotezler ve 10. geri alınabilir öğrenme
    u_low: float = 0.35               # belirsizlik bunun altındaysa olağan yol
    u_weights: tuple = (0.25, 0.25, 0.25, 0.25)   # (rakip ayrımı, süreklilik, geçmiş güven, iç tutarlılık)
    hyp_quota: int = 16               # aynı anda yaşayan hipotez kümesi
    hyp_ttl_traces: int = 40          # bu kadar yeni izden sonra karar yoksa küme kapanır
    hyp_min_evidence: int = 3         # karar için gereken bağımsız yeni iz
    hyp_margin: float = 0.05          # kazananın ikinciye üstünlüğü (boyut başına ortalama log yoğunluk)
    hyp_lambda: float = 0.01          # ek yapı (yeni kimlik, yeni görünüm) maliyeti
    hyp_dup_cos: float = 0.97         # daha önce sayılmış bir kanıta bu kadar benzeyen iz bağımsız sayılmaz
    hyp_unanchored: bool = False      # çapasız (yalnızca yoğunluk karşılaştırmasıyla) karar; bkz. README, ölçüm
    retention_drop_max: float = 0.0   # eski bilginin korunma oranındaki kabul edilebilir düşüş
    prior_kappa: float = 4.0          # kimlik modelinde arka plan varyansının sözde gözlem ağırlığı

    # --- 5. bilgi değeri
    nov_dup: float = 0.03             # yenilik bunun altında: neredeyse aynı görüntü
    nov_peak: float = 0.25            # en değerli yenilik
    nov_max: float = 0.60             # bunun üstü: başka nesne ya da bozuk kare olabilir
    views_per_identity: int = 12      # kimlik başına saklanan görünüm örneği
    traces_per_identity: int = 64     # kimlik başına saklanan iz özeti

    # --- 7. ayırt edici özellik öğrenimi
    feat_shrink_k: float = 4.0        # ρ = n_eff / (n_eff + k)
    feat_clip: tuple = (0.25, 4.0)    # ağırlık sınırları (ortalama 1'e yeniden ölçeklenmeden önce)
    feat_rivals: int = 3              # en yakın kaç rakibe göre ayrım
    feat_min_traces: int = 3          # bundan az doğrulanmış iz varsa ağırlık öğrenilmez

    # --- 8. beklenti hatası
    ctx_abrupt: float = 0.25          # bağlam değişimi bunun üstünde: ani
    surprise_gain: float = 1.0        # önsel log-oranın büyüklüğü

    # --- 9. bağ güvenilirliği ve 11. öğrenme stratejisi
    rel_min_bucket: float = 6.0       # kovada bundan az kanıt varsa gerekçe düzeyine geri çekil
    feedback_weight: tuple = (("user_confirm", 1.0), ("user_correct", 1.0),
                              ("continuity", 0.8), ("prediction", 0.3))
    strategy_frozen: bool = False     # True: strateji öğrenmez (deneylerde kontrol kolu)
    lam_memory: float = 0.02
    lam_error: float = 0.50
    lam_user: float = 0.10

    # --- 12. etkin bilgi isteme
    question_budget: int = 40
    ig_min: float = 0.25              # bit; bunun altındaki soru sorulmaz
    probe_after_traces: int = 20      # hipotez kümesi bu kadar iz bekledikten sonra bir kez yoklama ister
    probe_max_open: int = 2
    audit_every: int = 0              # > 0: her bu kadar bağ kararından biri, belirsizliğe bakmadan denetim sorusu olur

    # --- çekirdeğe bağlama
    commit_to_core: bool = True       # kesinleşen kimlikler "aynı şey" işaretiyle çekirdeğe bildirilir
    tag_single_traces: bool = False   # tek izlik kimlik işaretlenmez: olağan aday yolu yerinde kalır
    max_identities: int = 2000

    def with_(self, **kw) -> "ExpConfig":
        return replace(self, **kw)
