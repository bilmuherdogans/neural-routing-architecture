"""Kimlik ataması ve kimlik günlüğü (Bölüm 3.2, INV-1).

Kimlikler düz, anlamsız ve kalıcıdır; bir kez verilir, yeniden kullanılmaz.
Üç ad alanı vardır: ``CONCEPT_n`` (adaylar da buradan ayrılır), ``INDEX_n`` ve
``ENTRY-n``. Birleşme (``MERGED_INTO``), aday emekliliği (``RETIRED``) ve
INDEX terfisi (``PROMOTED_TO``) günlüğe yazılır ve çözümlenebilir.
"""
from __future__ import annotations

from dataclasses import dataclass


def id_key(node_id: str) -> tuple:
    """Deterministik sıralama anahtarı: önce ad alanı, sonra numara."""
    if node_id.startswith("CONCEPT_"):
        return (0, int(node_id[8:]))
    if node_id.startswith("INDEX_"):
        return (1, int(node_id[6:]))
    if node_id.startswith("ENTRY-"):
        return (2, int(node_id[6:]))
    raise ValueError(f"bilinmeyen kimlik biçimi: {node_id}")


def is_concept_id(node_id: str) -> bool:
    return node_id.startswith("CONCEPT_")


def is_index_id(node_id: str) -> bool:
    return node_id.startswith("INDEX_")


@dataclass(frozen=True)
class IdEvent:
    seq: int
    event: str          # ALLOCATE | ACTIVATE | RETIRE | MERGED_INTO | PROMOTED_TO | REMOVED
    node_id: str
    info: str = ""


class IdRegistry:
    def __init__(self) -> None:
        self._next = {"CONCEPT": 1, "INDEX": 1, "ENTRY": 1}
        self.log: list[IdEvent] = []
        self.status: dict[str, str] = {}     # kimlik -> son statü
        self.redirect: dict[str, str] = {}   # eski kimlik -> yeni kimlik
        # 11.3: birleşen kavramın eski kimliği ve ilk olay kayıtları arşivde kalır.
        self.archive: dict[str, dict] = {}

    # -- atama -----------------------------------------------------------------
    def _alloc(self, ns: str, fmt: str, info: str) -> str:
        n = self._next[ns]
        self._next[ns] = n + 1
        node_id = fmt.format(n)
        assert node_id not in self.status, "kimlik yeniden kullanılamaz"
        self.status[node_id] = "ALLOCATED" if ns == "CONCEPT" else "ACTIVE"
        self.log.append(IdEvent(len(self.log), "ALLOCATE", node_id, info))
        return node_id

    def new_concept_id(self, info: str = "") -> str:
        return self._alloc("CONCEPT", "CONCEPT_{}", info)

    def new_index_id(self, info: str = "") -> str:
        return self._alloc("INDEX", "INDEX_{}", info)

    def new_entry_id(self) -> str:
        return self._alloc("ENTRY", "ENTRY-{}", "")

    # -- statü değişiklikleri ---------------------------------------------------
    def _event(self, event: str, node_id: str, status: str, info: str = "") -> None:
        if node_id not in self.status:
            raise KeyError(node_id)
        self.status[node_id] = status
        self.log.append(IdEvent(len(self.log), event, node_id, info))

    def activate(self, concept_id: str, info: str = "") -> None:
        self._event("ACTIVATE", concept_id, "ACTIVE", info)

    def retire(self, concept_id: str, info: str = "") -> None:
        self._event("RETIRE", concept_id, "RETIRED", info)

    def merge(self, old_id: str, new_id: str) -> None:
        self.redirect[old_id] = new_id
        self._event("MERGED_INTO", old_id, f"MERGED_INTO:{new_id}", new_id)

    def promote(self, index_id: str, concept_id: str) -> None:
        self.redirect[index_id] = concept_id
        self._event("PROMOTED_TO", index_id, f"PROMOTED_TO:{concept_id}", concept_id)

    def remove_index(self, index_id: str, info: str = "") -> None:
        self._event("REMOVED", index_id, "REMOVED", info)

    # -- çözümleme --------------------------------------------------------------
    def resolve(self, node_id: str) -> str:
        """MERGED_INTO / PROMOTED_TO zincirlerini izleyerek güncel kimliği verir."""
        seen = set()
        cur = node_id
        while cur in self.redirect:
            if cur in seen:
                raise RuntimeError(f"kimlik yönlendirmesinde döngü: {node_id}")
            seen.add(cur)
            cur = self.redirect[cur]
        return cur

    def allocated_count(self, ns: str) -> int:
        return self._next[ns] - 1
