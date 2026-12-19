"""NRA v0.1 yapılandırması — şartname 0.1.0 (dondurulmuş).

Üç ayrı blok vardır:

* ``ApprovedRules`` — rc1'de "onay bekliyor" olan, rc2'de revize edilip 0.1.0'da
  onaylanan altı ayrıntı. Hükümler artık şartnamenin ilgili bölümlerindedir
  (6.3, 7.3, 7.4, 7.5, 8.1–8.3, 11.2, 11.3; Bölüm 14 yalnızca onay kaydıdır).
  Hepsi tek bu sınıfta toplanır. Uygulanmamış bir seçenek açık bir
  ``NotImplementedError`` ile reddedilir (sessiz tahmin yok).
* ``Params``  — Bölüm 13'teki parametreler. Varsayılanlar YALNIZCA geliştirme
  dünyalarında (tohum 1000–1003, 100 kategorili, 10.000 karşılaşma) seçilmiş ve
  sınama dünyalarından (tohum ≥ 2000) önce dondurulmuştur (Bölüm 15.5).
  Seçim ölçütü önceden yazıldı: DCR'si taban yapılandırmayı aşmayanlar arasında en
  yüksek gerçek kategori doğruluğu. Dondurma: 15 Kasım 2026 (ızgara günlüğü raporda).
* ``Impl``    — Bölüm 17'deki "uygulama seçimleri" ve şartnamenin belirsiz
  bıraktığı noktalarda verilen kararlar. Her biri raporda listelenir.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

SPEC_VERSION = "0.1.0"

# Bölüm 11.2/13: lift güven düzeyi parametre değildir — tek taraflı %95.
LIFT_Z = 1.645


# ---------------------------------------------------------------------------
# Onaylanan altı ayrıntı (0.1.0) — tek yapılandırma noktası
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ApprovedRules:
    # (eski 14.1) 6.3, 7.3, 7.4: adaylar toplayıcıda birleştirilir; REPORT ve EXPAND
    # yürütme yolu üzerinden röleyle, EVALUATE ve CONFIRM anlamsal bağlantılar
    # üzerinden taşınır; her röle bir atlamadır. S_best sorguya özgüdür, yalnızca artar.
    control_transport: str = "execution_path_relay"
    # (eski 14.2) 7.5: deterministik sıralama — kanıt ↓, onaylı karşılaşma ↓, kimlik ↑.
    deterministic_order: tuple = ("evidence_desc", "confirmed_encounters_desc", "concept_id_asc")
    evaluate_counts_as_cost: bool = True
    # (eski 14.3) 8.1, 8.2: kanonik sahip ve tek sayım.
    canonical_owner_rule: str = "0.1.0"
    # (eski 14.4) 11.2: lift'in yaklaşık alt güven sınırı (2×2 tablo, +0.5,
    # SE son terimi (2L−1)/N', z = 1.645 tek taraflı). 0.1.0'da tek formül vardır.
    lift_interval: str = "two_by_two_0.1.0"
    lift_pseudocount: float = 0.5
    # (eski 14.5) 11.3: olay belleği — ilk karşılaşmalara ayrılmış kalıcı yuvalar +
    # şaşırtıcılık yuvaları; eşitlikte küçük observation_id silinir; şaşırtıcılık
    # hesaplandığı model sürümüyle saklanır.
    episode_policy: str = "reserved_first_then_surprise"
    episode_tie_evict: str = "smaller_observation_id"
    # (eski 14.6) 8.3, 11.2: çağrışım sayaçları yalnızca kanonik sahipler arasında;
    # iki sorgu modu DIRECT ve SUBTREE.
    association_scope: str = "canonical_owners_only"

    def validate(self) -> None:
        allowed = {
            "control_transport": ("execution_path_relay",),
            "deterministic_order": (("evidence_desc", "confirmed_encounters_desc", "concept_id_asc"),),
            "canonical_owner_rule": ("0.1.0",),
            "lift_interval": ("two_by_two_0.1.0",),
            "episode_policy": ("reserved_first_then_surprise",),
            "episode_tie_evict": ("smaller_observation_id",),
            "association_scope": ("canonical_owners_only",),
        }
        for name, values in allowed.items():
            if getattr(self, name) not in values:
                raise NotImplementedError(
                    f"Kural seçeneği '{name}={getattr(self, name)!r}' uygulanmadı; "
                    f"uygulanan: {values}")



# ---------------------------------------------------------------------------
# Bölüm 13 — parametreler
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Params:
    kappa: float = 4.0                 # κ: doğum önselinin sözde-sayaç ağırlığı
    link_alpha: float = 1.0            # bağlantı sayaçlarının Beta önseli
    link_beta: float = 1.0
    T_recog: float = 6.0               # T_tanı (nat)
    s_min: float = 1.5                 # ayrışma payı
    delta_descend: float = 1.0         # δ_iniş
    delta_split: float = 0.05          # δ_ayır
    delta_merge_view: float = 0.02     # δ_birleş_görünüm
    delta_merge_context: float = 0.02  # δ_birleş_bağlam
    n_candidate: int = 10              # n_aday
    n_min: int = 30                    # n_min
    trial_window: int = 400            # deneme penceresi (karşılaşma)
    cooldown: int = 1000               # bekleme süresi (karşılaşma)
    consolidation_trigger: int = 50    # pekiştirme tetiği (yeni karşılaşma)
    ttl: int = 64                      # TTL
    query_budget: float = math.inf     # sorgu başına en çok düğüm ziyareti (ilk deneme)
    budget_growth: float = 2.0         # kısmi sorgunun yinelenmesinde bütçe çarpanı
    budget_max: float = math.inf       # yinelemenin üst sınırı
    index_capacity: int = 8            # yönlendirme tablosu üst sınırı
    shortcut_quota: int = 2            # ENTRY tablosundaki kısayol sayısı
    reservoir_quota: int = 64          # düğüm başına etkin örnek
    unresolved_quota: int = 32         # düğüm başına çözülmemiş kayıt
    unresolved_timeout: int = 2000     # çözülmemiş kaydın süre aşımı (karşılaşma)
    candidate_quota: int = 8           # aynı anda sınanan aday sayısı
    merge_quota: int = 4               # aynı anda sınanan birleştirme çifti (Impl)
    episode_capacity: int = 20         # kavram başına toplam olay yuvası
    first_encounters_reserved: int = 3 # bu yuvaların içinden ilk karşılaşmalara ayrılan kalıcı yuvalar


# ---------------------------------------------------------------------------
# Bölüm 17 — uygulama seçimleri ve belirsizlik kararları
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Impl:
    # Zarfın gösterimi ve sup terimi: ν aralığı geometrik parçalara bölünür; her
    # parçada iki güvenli alt sınırın büyüğü kullanılır (envelope.py).
    nu_pieces: int = 12
    bound_eps: float = 1e-9            # kayan nokta güvenlik payı (boyut başına)
    envelope_shrink: bool = True       # zarf daraldığında da PROTOTYPE_UPDATE yolla
    # Toplayıcı tekilleştirmesi: daha önce ziyaret edilmiş/planlanmış düğüm yeniden
    # açılmaz (ALREADY_VISITED yalnızca bu kapalıyken görülür).
    collector_dedup: bool = True
    # Havuz kümeleme: sert EM (diyagonal Gauss + Bernoulli), K bileşen.
    cluster_k_concept: int = 3         # üst sınır; 1..K arasında BIC ile seçilir
    cluster_k_entry: int = 6
    cluster_iters: int = 12
    cluster_min_new: int = 10          # yeniden kümeleme için gereken yeni havuz kaydı
    cluster_min_gain: float = 1.0      # örnek içi ön süzgeç: küme modelinin ev sahibine göre ort. log kazancı
    max_candidates_per_host: int = 2
    merge_min_context: int = 10        # bağlam kanalında asgari sahne-gözlemi
    # INDEX gruplama: R-ağacı benzeri ikiye bölme, toplam zarf büyümesi en az.
    index_split: str = "quadratic_min_growth"
    # Bütçeli modda dal sırası: düzey içinde üst sınıra göre azalan (eşitlikte kimlik).
    budget_order: str = "level_then_bound_desc"
    # Gölge karışım güncellemesi: sorumluluğu yüksek bileşene sert atama.
    shadow_update: str = "hard_assignment"
    # Bağlam kanalı model ailesi: sahne arkadaşları üzerinde bağımsız Beta-Bernoulli.
    context_vocab_max: int = 32
    # SUBTREE modunda sahne tekilleştirmesi: düğüm başına KMV özeti (k en küçük karma).
    subtree_sketch_k: int = 512
    # Kısayol seçimi: ENTRY'nin sınırlı sonuç sayacı (space-saving) en sık b'leri.
    shortcut_tracker_size: int = 16
    shortcut_min_hits: int = 5
    shortcut_drop_trials: int = 20
    shortcut_drop_rate: float = 0.3
    # Birleştirme önerisi: iki kavramın rakip kalma sayısı bu eşiği geçince.
    merge_rival_threshold: int = 5
    rival_table_size: int = 16
    # Olay belleği: "alışılmadık düşük kanıt" eşiği (tipik − kanıt > pay).
    episode_surprise_margin: float = 3.0
    # Özelleşme sayacının başarı referansı: p_0 (kanıt > 0).
    specialization_reference: str = "background"
    # Yapısal değişiklikte yayından önce değişmez denetimi: full | cheap | off
    verify_structural: str = "cheap"
    # INV-5 için yayından önce rastgele gözlem sayısı (verify_structural != off).
    verify_probes: int = 8
    # Arka planın taban önseli (normalize sürekli özellikler için zayıf önsel).
    bg_mu0: float = 0.0
    bg_lam0: float = 1.0
    bg_a0: float = 1.0
    bg_b0: float = 1.0
    bg_alpha0: float = 1.0
    bg_beta0: float = 1.0


# ---------------------------------------------------------------------------
# 0.2 önerileri (NRA_Iyilestirme_Onerisi.md; belge sahibi 22 Kasım 2026'da onayladı)
# Hepsi varsayılan olarak KAPALIDIR: kapalıyken davranış 0.1.0 ile birebir aynıdır.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Ext:
    # P4 — aday tıkanması
    cand_global_timeout: int | None = None   # adayın doğumundan beri geçen karşılaşma; aşılırsa emekli
    cand_quota_dynamic: bool = False         # kota, açıklanamayan havuzun büyüklüğüyle orantılanır
    cand_quota_max: int = 64
    entry_pool_quota: int | None = None      # ENTRY havuzunun kotası (None: reservoir_quota)
    cluster_k_dynamic: bool = False          # kümeleme üst sınırı havuz büyüklüğüyle büyür
    cluster_k_max: int = 16
    # ENTRY havuzunun kümeleme yöntemi (Bölüm 17, uygulama seçimi): "hard_em" (0.1.0) ya da
    # "agglo" (ortalama bağlantılı toplaşmalı kümeleme; küme sayısı siluetle seçilir).
    cluster_method: str = "hard_em"
    cluster_min_silhouette: float = 0.10
    # P3 — hızlı geçici kavram
    provisional: bool = False
    provisional_min_members: int = 3
    provisional_min_scenes: int = 1
    # P2 — "aynı şey" işareti
    links: bool = False
    # P2 düzeltmesi (öneri, 17 Aralık 2026; şartname hükmü olarak onay bekliyor): bağlı olmayan işaret, tanınan
    # kavrama ancak o kavramın hiçbir atası ya da torunu başka bir işarete bağlı değilse bağlanır.
    link_exclusive: bool = False
    # P1 — kavram içi örnek kanıtı
    exemplar: bool = False
    ex_k: int = 3                            # en yakın kaç örneğin ortalaması
    ex_min_samples: int = 3
    ex_spread: float = 1.0                   # kavramın kendi iç yayılımına göre kabul çarpanı
    ex_margin: float = 0.85                  # en yakın rakip kavrama göre uzaklık oranı üst sınırı
    ex_veto: bool = False                    # model "tanıdım" derken örnekler çok uzaksa geri çek
    ex_veto_spread: float = 1.5
    rescore_limit: int = 256                 # ikinci bileşen en çok bu kadar kavramda tam taranır
    # P5(a) — kavram başına boyut ağırlığı
    dim_weights: bool = False
    dimw_tau: float = 0.5
    # P6 — sabit arka plan önseli (kanıtın referansı öğrenilmez)
    bg_fixed: bool = False

    def any_post(self) -> bool:
        return self.provisional or self.exemplar or self.dim_weights


DEFAULT_EXT = Ext()


def ext_of(cfg) -> Ext:
    """Eski kayıtlardan yüklenen yapılandırmalarda alan yoksa varsayılan (hepsi kapalı)."""
    return getattr(cfg, "ext", None) or DEFAULT_EXT


@dataclass(frozen=True)
class Config:
    params: Params = field(default_factory=Params)
    rules: ApprovedRules = field(default_factory=ApprovedRules)
    impl: Impl = field(default_factory=Impl)
    seed: int = 0
    ext: Ext = field(default_factory=Ext)

    def __post_init__(self):
        self.rules.validate()
        p = self.params
        if p.kappa <= 0:
            raise ValueError("κ > 0 olmalı")
        if p.index_capacity < 2 + p.shortcut_quota:
            raise ValueError("index_capacity, kısayol kotasından en az 2 büyük olmalı")
        if p.delta_merge_view > p.delta_split:
            raise ValueError("δ_birleş_görünüm ≤ δ_ayır olmalı (Bölüm 9.1)")

    def with_params(self, **kw) -> "Config":
        return replace(self, params=replace(self.params, **kw))

    def with_impl(self, **kw) -> "Config":
        return replace(self, impl=replace(self.impl, **kw))

    def with_ext(self, **kw) -> "Config":
        return replace(self, ext=replace(ext_of(self), **kw))

    def with_seed(self, seed: int) -> "Config":
        return replace(self, seed=seed)

    def exact(self) -> "Config":
        """Kesin rejim: bütçe sınırsız (Bölüm 7.7)."""
        return self.with_params(query_budget=math.inf, budget_max=math.inf)

    def budgeted(self, budget: float, budget_max: float | None = None) -> "Config":
        return self.with_params(query_budget=budget,
                                budget_max=budget if budget_max is None else budget_max)


DEFAULT = Config()
