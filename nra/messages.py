"""Mesajlaşma sözleşmesi (Bölüm 6) ve maliyet sayaçları.

Başlık alanları Bölüm 6.2'dekilerdir. Uygulama ekleri: ``sender_id`` (mesajı
fiilen gönderen düğüm; ``source_id`` sorguyu başlatan toplayıcıdır),
``in_reply_to`` (yanıtın hangi isteğe ait olduğu; INV-8 eşleştirmesi) ve
``hops`` (6.3: mesajın tanımlı taşıma yolu boyunca kaç röle/atlama yaptığı).
Mesaj sayısı ve atlama sayısı ayrı raporlanır (6.3, 15.2).
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Any

REQUEST_TYPES = ("RECOGNIZE", "EVALUATE", "RECALL_ASSOCIATIONS", "RECALL_EPISODES")
# İsteğe karşılık gelen yanıt tipleri (6.3: yanıtlar toplayıcıya yürütme yolundan röleyle gider).
REPLY_TYPES = {
    "RECOGNIZE": ("REPORT", "ALREADY_VISITED"),
    "EVALUATE": ("REPORT_EVAL",),
    "RECALL_ASSOCIATIONS": ("RECALL_ASSOCIATIONS_REPLY",),
    "RECALL_EPISODES": ("RECALL_EPISODES_REPLY",),
}
NOTIFY_TYPES = ("EXPAND", "CONFIRM", "PROTOTYPE_UPDATE")
ALL_TYPES = REQUEST_TYPES + ("REPORT", "ALREADY_VISITED", "REPORT_EVAL",
                             "RECALL_ASSOCIATIONS_REPLY", "RECALL_EPISODES_REPLY",
                             "RECALL_SUBTREE_COLLECT", "RECALL_SUBTREE_REPLY",
                             "NEIGHBOR_HELLO") + NOTIFY_TYPES


@dataclass
class Message:
    query_id: int
    message_id: int
    branch_id: int
    message_type: str
    source_id: str
    destination_id: str | None
    ttl: int
    priority: float
    schema_version: int
    graph_version: int
    payload: dict = field(default_factory=dict)
    sender_id: str | None = None
    in_reply_to: int | None = None
    hops: int = 1


class MessageIds:
    def __init__(self) -> None:
        self.next_message = 1
        self.next_query = 1
        self.next_branch = 1

    def message(self) -> int:
        m = self.next_message
        self.next_message += 1
        return m

    def query(self) -> int:
        q = self.next_query
        self.next_query += 1
        return q

    def branch(self) -> int:
        b = self.next_branch
        self.next_branch += 1
        return b


class Cost(Counter):
    """Mesaj, atlama ve ziyaret sayaçları. Anahtarlar: mesaj tipleri (mesaj
    sayısı), ``hops:<tip>`` (atlama sayısı), ``V_concept``, ``V_index``,
    ``evaluations``, ``attempts`` (yinelemeler dahil)."""

    def add(self, mtype: str, hops: int = 1, n: int = 1) -> None:
        """n mesaj, toplam ``hops`` atlama."""
        self[mtype] += n
        self["hops:" + mtype] += hops

    @property
    def V_total(self) -> int:
        return self["V_concept"] + self["V_index"]

    @property
    def messages(self) -> int:
        return sum(v for k, v in self.items() if k in ALL_TYPES)

    @property
    def hops(self) -> int:
        """Birleştirmesiz atlama sayısı (her mesaj kendi yolunu sayar; dondurulmuş varsayılan)."""
        return sum(v for k, v in self.items() if k.startswith("hops:"))

    @property
    def hops_merged(self) -> int:
        """Tam birleştirmeli atlama sayısı (Bölüm 17 seçeneği; yalnızca sayım): her düzeyde
        her yürütme yolu kenarı en çok bir REPORT rölesi ve bir EXPAND rölesi taşır.
        Diğer türler birleştirilmez."""
        return (self.hops - self["hops:REPORT"] - self["hops:EXPAND"]
                + self["hops_merged:REPORT"] + self["hops_merged:EXPAND"])

    def summary(self) -> dict[str, Any]:
        d = {k: int(v) for k, v in self.items()}
        d["V_total"] = self.V_total
        d["messages"] = self.messages
        d["hops"] = self.hops
        d["hops_merged"] = self.hops_merged
        return d
