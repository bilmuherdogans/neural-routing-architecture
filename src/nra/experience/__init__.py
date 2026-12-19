"""NRA deneyim katmanı (araştırma uzantısı; varsayılan KAPALI, ölçümle doğrulanmadı).

On iki mekanizma ve bulundukları yer:

     1  dikkat ve belirginlik            salience.py
     2  geçici iz belleği                trace.py
     3  fiziksel süreklilik              trace.py (Ct), layer.confirm
     4  alternatif hipotezler            hypotheses.py
     5  bilgi değeri                     infovalue.py
     6  kavram ağı                       çekirdek (nra.system); core_adapter.py üzerinden
     7  ayırt edici özellik öğrenimi     features.py
     8  beklenti hatası                  surprise.py
     9  bağ güvenilirliği                reliability.py
    10  geri alınabilir öğrenme          layer.undo + günlük
    11  öğrenme stratejisi               strategy.py
    12  etkin bilgi isteme               layer._ask, layer._probe, infovalue.question_gain

Ölçüler: metrics.py. Şartname hükmü DEĞİLDİR; hükme dönüşmesi belge sahibinin onayını ister.
"""
from .config import ExpConfig
from .core_adapter import apply_ops
from .layer import ExperienceLayer

__all__ = ["ExpConfig", "ExperienceLayer", "apply_ops"]
