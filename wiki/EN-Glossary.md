🌐 [Türkçe](TR-Sozluk) · **English**

# Glossary

This page lists the computer networking, machine learning and NRA terms used in the NRA wiki, in alphabetical order of the English term. For each term the Turkish term used in the Turkish pages, the field, and a short definition are given; for abbreviations the English term includes the expansion. The definitions are based on the article (Celsus Hub, 14 December 2026), the frozen specification (`docs/spec/nra-v0.1-specification.tr.md`) and the code. The "Source page" column points to the wiki page where the term is explained in detail.

**Field abbreviations:** NET = computer networking term · NRA = NRA-specific term · ML = machine learning term

[A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [H](#h) · [I](#i) · [L](#l) · [M](#m) · [N](#n) · [O](#o) · [P](#p) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [W](#w)

---

## A

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Active sample | Örnek gözlem (etkin örnek) | NRA | At most 64 samples, stored as numbers, from the encounters a node owns; used for splitting or merging | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| Administrative distance | Yönetimsel uzaklık | NET | The value that determines which source enters the table when the same network is learned from more than one source: directly connected 0, static 1, eBGP 20, EIGRP 90, OSPF 110, RIP 120 | [Networking Primer](EN-Networking-Primer) |
| ARP (Address Resolution Protocol) | ARP | NET | Asks by local broadcast which MAC address an IP address corresponds to | [Networking Primer](EN-Networking-Primer) |
| Artificial neural network (ANN) | Yapay sinir ağı (YSA) | ML | A model in which knowledge is spread across weights, trained with large data and backpropagation | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| Association link | Çağrışım bağlantısı | NRA | The relation "when A is seen, B is also seen in the same scene"; used in recall, not in recognition | [Architecture](EN-Architecture) |
| Atomic write | Atomik yazma | NRA | Writing the state first to a temporary file and then putting it in place of the actual file; even if the power fails during writing, the previous save is not corrupted | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| Autonomous system (AS) | Özerk sistem (AS) | NET | A network unit (e.g. an organization or service provider) that, in BGP, advertises to its neighbours which networks can be reached through it; the AS path is the list of autonomous systems the path passes through | [Networking Primer](EN-Networking-Primer) |

## B

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Background node (`BACKGROUND`) | Arka plan düğümü | NRA | The node that holds the distribution of all encounters (`p_0`) and the total number of scenes; evidence is computed relative to this distribution. It is not a concept and is never returned as an answer | [Architecture](EN-Architecture) |
| Backpropagation | Geri yayılım | ML | Carrying the error backwards from the output to the input and correcting all the weights little by little. Not used in NRA | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| BGP (Border Gateway Protocol) | BGP | NET | Path-vector protocol between autonomous systems; the decision is made according to policies and the AS path; establishes adjacency over TCP 179 | [Networking Primer](EN-Networking-Primer) |
| Birth prior | Doğum önseli | NRA | The default starting knowledge about a concept when it is first formed; it is the current distribution of the parent under which it is born, and it does not change afterwards | [Architecture](EN-Architecture) |
| Broadcast | Yayın | NET | Sending a frame to all devices on the local network; it does not go beyond the router | [Networking Primer](EN-Networking-Primer) |
| Broadcast domain | Yayın alanı | NET | The local network a broadcast can reach; each local network is a separate broadcast domain | [Networking Primer](EN-Networking-Primer) |
| Budgeted search | Bütçeli arama | NRA | A search regime in which node visits per query are limited; cheaper, but may miss a concept | [Architecture](EN-Architecture) |

## C

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Candidate concept (`CANDIDATE`) | Aday kavram | NRA | A not-yet-permanent concept formed from similar but unrecognized observations in the pool, tested in the shadow during a probation period. If it passes the test it becomes a node; if not, it is retired | [Architecture](EN-Architecture) |
| Canonical owner | Kanonik sahip | NRA | The single node to which an encounter is counted; prevents double counting | [Architecture](EN-Architecture) |
| CEF (Cisco Express Forwarding) | CEF | NET | A Cisco mechanism that forwards packets using a forwarding table (FIB) precomputed from the routing table and an adjacency table, without redoing the lookup each time | [Networking Primer](EN-Networking-Primer) |
| Concept (`CONCEPT`) | Kavram | NRA | A learned category with a permanent identity; represented by a node | [Architecture](EN-Architecture) |
| Consolidation | Pekiştirme | NRA | The separate processing step in which structural changes (birth, merging, `INDEX` construction and promotion) are tested and applied | [Architecture](EN-Architecture) |
| Content-based routing | İçerikle yönlendirme | NRA | Routing a recognition message according to the features it carries, without a destination address | [Architecture](EN-Architecture) |
| Continual learning | Sürekli öğrenme | ML | Methods that aim to learn new things without forgetting old knowledge | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |

## D

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| DBD (Database Description) | DBD | NET | The message in which OSPF neighbours exchange only a summary list of the link records they hold | [Networking Primer](EN-Networking-Primer) |
| Decentralized | Merkezsiz | NRA | A way of making decisions in which no node sees the whole network. Today it describes the architecture, not the hardware | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| Default gateway | Varsayılan ağ geçidi | NET | The router to which a packet is handed when the destination is not on the sender's own network (`192.168.1.1` in the example) | [Networking Primer](EN-Networking-Primer) |
| Default route / gateway of last resort | Varsayılan rota | NET | The `0.0.0.0/0` route, used when no specific line matches | [Networking Primer](EN-Networking-Primer) |
| DHCP (Dynamic Host Configuration Protocol) | DHCP | NET | Address assignment protocol; provides the IP address, mask, gateway and DNS server through the Discover, Offer, Request and Ack steps (UDP 67/68) | [Networking Primer](EN-Networking-Primer) |
| Dijkstra's algorithm | Dijkstra algoritması | NET | The algorithm OSPF uses to compute shortest paths on the shared map | [Networking Primer](EN-Networking-Primer) |
| Distance vector | Uzaklık vektörü | NET | A protocol type in which a router sends its table to its neighbours (RIP; EIGRP is an advanced form) | [Networking Primer](EN-Networking-Primer) |
| DNS (Domain Name System) | DNS | NET | Translates a name into an IP address by hierarchical query (root, top-level domain, authoritative server) (UDP/TCP 53) | [Networking Primer](EN-Networking-Primer) |
| Domain name | Alan adı | NET | The name people use (`abc.com`); used at the application layer and translated into an IP address by DNS | [Networking Primer](EN-Networking-Primer) |
| DUAL | DUAL | NET | The algorithm EIGRP uses to precompute a backup path | [Networking Primer](EN-Networking-Primer) |

## E

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| eBGP / iBGP (external / internal BGP) | eBGP / iBGP | NET | A BGP path learned from an external / internal neighbour; the eBGP path is preferred. The administrative distance of eBGP is 20 | [Networking Primer](EN-Networking-Primer) |
| EIGRP (Enhanced Interior Gateway Routing Protocol) | EIGRP | NET | Cisco's advanced distance-vector protocol; its metric is bandwidth and delay, its administrative distance 90 | [Networking Primer](EN-Networking-Primer) |
| Encapsulation | Sarmalama | NET | Each layer adding its own header as data moves down to the lower layer (HTTP → TCP segment → IP packet → Ethernet frame) | [Networking Primer](EN-Networking-Primer) |
| Encounter | Karşılaşma | NRA | Observations in which the same entity is tracked without interruption; a single learning example | [Architecture](EN-Architecture) |
| Entry node / collector (`ENTRY`) | Giriş düğümü / toplayıcı | NRA | The node that starts a query and collects the results; holds a limited entry table and knows only the state of its own query | [Architecture](EN-Architecture) |
| Envelope | Zarf | NRA | A summary covering the parameters of all the concepts below a node, advertised to its parent; the safe upper bound is computed from it. The counterpart of a route summary in networks | [Architecture](EN-Architecture) |
| Episode / episodic memory | Olay kaydı / olay belleği | NRA | A record of when and in which scene a concept was last seen; at most 20 records per concept | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| Evidence | Kanıt | NRA | How much better a concept explains an observation than the background does (log-likelihood ratio): `E(c, x) = Σ [log p_c(x_k) − log p_0(x_k)]` | [Architecture](EN-Architecture) |
| Exact search (exact regime) | Kesin arama | NRA | The regime in which the budget is unlimited and the envelopes are safe; gives the same best candidate as exhaustive search | [Architecture](EN-Architecture) |
| Exhaustive search | Tam arama | NRA | A comparison baseline that looks at every concept one by one; NRA's correctness is measured against it | [Architecture](EN-Architecture) |
| Eye / perceiver | Göz | NRA | The sensor outside NRA that turns an image (or another signal) into a sequence of numbers. In today's setup, a frozen ResNet-50 | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |

## F

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Few-shot learning | Az örnekle öğrenme | ML | Methods that aim to learn a class from very few examples | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| FIB (Forwarding Information Base) | FIB | NET | The forwarding table; the structure CEF precomputes from the routing table | [Networking Primer](EN-Networking-Primer) |
| Fine-tuning | İnce ayar | ML | Training an already trained network for a short while longer on new data | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| Frame | Çerçeve | NET | The data unit at layer 2; rewritten at every hop | [Networking Primer](EN-Networking-Primer) |
| Frozen network | Dondurulmuş ağ | ML | A trained network whose weights no longer change and which is only used. The ResNet-50 in the setup is one | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |

## H

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Hello | Hello | NET | The message that lets OSPF routers notice each other and keeps the adjacency alive. Its counterpart in the NRA specification is `NEIGHBOR_HELLO` (not used in v0.1) | [Networking Primer](EN-Networking-Primer) |
| HTTP / HTTPS (Hypertext Transfer Protocol (Secure)) | HTTP / HTTPS | NET | Requesting and sending web pages (`GET /`, `200 OK`); HTTPS is HTTP encrypted with TLS | [Networking Primer](EN-Networking-Primer) |

## I

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| "I don't recognise this" (`NO_MATCH`) | "Tanımıyorum" | NRA | The answer given when it has been shown, through the bounds, that no concept can pass the recognition threshold; the counterpart of the ICMP "destination unreachable" message | [Architecture](EN-Architecture) |
| ICMP (Internet Control Message Protocol) | ICMP | NET | Protocol for reporting errors and status: unreachable, time exceeded, echo (`ping`). The "destination unreachable" message is the counterpart of NRA's "I don't recognise this" | [Networking Primer](EN-Networking-Primer) |
| Index node (`INDEX`) | Dizin düğümü | NRA | A node that only routes, carries no meaning and is never returned as an answer; built when a table exceeds `index_capacity` | [Architecture](EN-Architecture) |
| Invariant | Değişmez | NRA | A rule in the specification that must always remain true and is checked by automatic tests (INV-1 … INV-15) | [Specification and Invariants](EN-Specification-and-Invariants) |
| IP address | IP adresi | NET | An address valid end to end; answers the question "who is the final destination?" and does not change along the path | [Networking Primer](EN-Networking-Primer) |

## L

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Lease time | Kira süresi | NET | The validity period of an address assigned by DHCP | [Networking Primer](EN-Networking-Primer) |
| Link counters | Bağlantı sayaçları | NRA | Two numbers for each link: how many times it was tried, how many times it worked | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| Link state | Bağlantı durumu | NET | A protocol type in which every router advertises its links and everyone builds a shared map (OSPF) | [Networking Primer](EN-Networking-Primer) |
| LLM (Large Language Model) | LLM (büyük dil modeli) | ML | Trained with billions of weights on internet-scale text on the task of "predicting the next word piece" | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| Local preference | Local preference | NET | In BGP, the organization's preference for which exit to use toward external networks; the higher one wins | [Networking Primer](EN-Networking-Primer) |
| Local routing table | Yerel yönlendirme tablosu | NRA | A node's limited table containing only the summaries (envelope copies) of its own children | [Architecture](EN-Architecture) |
| Longest prefix match | En uzun önek eşleşmesi | NET | If more than one line matches the destination, choosing the line with the longest (most specific) mask | [Networking Primer](EN-Networking-Primer) |
| LSA (Link State Advertisement) | LSA (bağlantı durumu duyurusu) | NET | The record in which an OSPF router advertises its links. Its counterpart in NRA is a concept advertising its summary to its parents when it changes | [Networking Primer](EN-Networking-Primer) |
| LSR (Link State Request) | LSR | NET | Requesting missing records in OSPF | [Networking Primer](EN-Networking-Primer) |
| LSU (Link State Update) | LSU | NET | Sending the requested records in OSPF | [Networking Primer](EN-Networking-Primer) |

## M

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| MAC address | MAC adresi | NET | The hardware address assigned to every network card during manufacturing; valid only on the local network and answers the question "who is the next hop?" | [Networking Primer](EN-Networking-Primer) |
| MED (Multi-Exit Discriminator) | MED | NET | In BGP, the neighbouring organization's suggestion about which entry point should be used into its network; the lower one wins | [Networking Primer](EN-Networking-Primer) |
| Metric | Metrik | NET | The criterion for choosing among paths offered by the same protocol; the lower one is chosen (the second number in square brackets in the routing table) | [Networking Primer](EN-Networking-Primer) |

## N

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| NAT (Network Address Translation) | NAT | NET | Replaces the private source address and port with an external address and keeps a translation table | [Networking Primer](EN-Networking-Primer) |
| Node | Düğüm | NRA | The basic unit of NRA; can be a concept node or a directory node that only routes. The counterpart of a router in networks | [Architecture](EN-Architecture) |
| NRA (Neural Routing Architecture) | NRA (Sinirsel Yönlendirme Mimarisi) | NRA | An experimental learning architecture that carries the routing logic of networks over to learning | [Architecture](EN-Architecture) |

## O

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Open-set recognition | Açık küme tanıma | ML | Recognition that can separate a previously unseen input as "unknown" without forcing it into one of the known classes | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| Origin | Origin | NET | In BGP, the criterion that shows how a route entered BGP | [Networking Primer](EN-Networking-Primer) |
| OSPF (Open Shortest Path First) | OSPF | NET | Link-state protocol; a shared map is built from LSAs and the shortest path is computed with Dijkstra; administrative distance 110 | [Networking Primer](EN-Networking-Primer) |

## P

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Path vector | Yol vektörü | NET | A protocol type that advertises the list of ASes the path passes through (BGP) | [Networking Primer](EN-Networking-Primer) |
| Pool | Havuz | NRA | The stored sample of encounters owned by a node or that no concept could explain (the `ENTRY` pool); the source of new concept candidates | [Architecture](EN-Architecture) |
| Port number | Port numarası | NET | At the transport layer, determines to which program on the destination device the data is delivered (e.g. 443) | [Networking Primer](EN-Networking-Primer) |
| Pruning | Budama | NRA | Not opening a branch whose upper bound is below `max(T_tanı, S_best − s_min)`; with a safe envelope it does not miss the right concept | [Architecture](EN-Architecture) |

## R

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Recognition threshold (`T_tanı`) | Tanıma eşiği | NRA | The value, calibrated by experiment, that evidence must exceed for a concept to count as "recognized" | [Architecture](EN-Architecture) |
| ResNet-50 (Residual Network, 50 layers) | ResNet-50 | ML | A 50-layer network pre-trained for image recognition; in the setup, with its last layer removed and frozen, it serves as the "eye" | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| RIP (Routing Information Protocol) | RIP | NET | Distance-vector protocol; sends its whole table to its neighbours, its metric is hop count (at most 15); administrative distance 120 | [Networking Primer](EN-Networking-Primer) |
| Route summarization | Rota özetleme | NET | Advertising many networks behind a router as a single summary ("`10.20.0.0/16` is behind me"). Its counterpart in NRA is the envelope | [Networking Primer](EN-Networking-Primer) |
| Router | Yönlendirici | NET | A layer 3 device; chooses the exit port according to the IP packet's destination. Its counterpart in NRA is the node | [Networking Primer](EN-Networking-Primer) |
| Routing protocol | Yönlendirme protokolü | NET | A protocol through which routers advertise the networks they know to their neighbours and build their tables (RIP, EIGRP, OSPF, BGP) | [Networking Primer](EN-Networking-Primer) |
| Routing table | Yönlendirme tablosu | NET | A table made up of lines meaning "send a packet bound for the given network to the given neighbour" (`show ip route`) | [Networking Primer](EN-Networking-Primer) |

## S

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Scene | Sahne | NRA | The context of encounters observed together | [Architecture](EN-Architecture) |
| Separation margin (`s_min`) | Ayrışma payı | NRA | The parameter that ensures rivals within this margin of the winner are evaluated without being pruned | [Architecture](EN-Architecture) |
| Shadow evaluation | Gölge değerlendirme | NRA | Testing a candidate on the side without affecting the production graph or the answers | [Architecture](EN-Architecture) |
| Single counting | Tek sayım | NRA | The rule that every encounter is counted at a single canonical owner and that a descendant in a multi-parent graph is taken into account once | [Architecture](EN-Architecture) |
| Snapshot | Anlık görüntü | NRA | The fixed graph and model version a query uses from start to finish; updates are applied after the query finishes | [Architecture](EN-Architecture) |
| Specialization link | Özelleşme bağlantısı | NRA | The relation "B is a more specific form of A"; part of the recognition graph and cannot form cycles | [Architecture](EN-Architecture) |
| Subnet mask | Alt ağ maskesi | NET | Sets the boundary between the network part and the host part of an IP address. In `192.168.1.10/24` the first 24 bits indicate the network | [Networking Primer](EN-Networking-Primer) |
| Switch | Anahtar | NET | A layer 2 device; learns source MAC addresses together with their ports and forwards a frame only out of the corresponding port, or out of all ports if the destination is unknown | [Networking Primer](EN-Networking-Primer) |
| Synapse | Sinaps | — | The connection point linking neurons to one another | [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) |

## T

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| TCP (Transmission Control Protocol) | TCP | NET | Carrying data completely and in order: handshake, byte numbers, acknowledgement, retransmission, window | [Networking Primer](EN-Networking-Primer) |
| Three-way handshake | El sıkışma (üçlü) | NET | Establishing a TCP connection with `SYN`, `SYN-ACK`, `ACK` | [Networking Primer](EN-Networking-Primer) |
| Thumbnail | Önizleme resmi | NRA | A small image the webcam setup keeps in a separate folder to show concepts on screen; it is not part of NRA and is not used in recognition | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| TLS (Transport Layer Security) | TLS | NET | Certificate validation, key agreement and encryption | [Networking Primer](EN-Networking-Primer) |
| traceroute / tracert | traceroute / tracert | NET | A command that deliberately keeps the TTL small and reveals the hops a packet passes through one by one. In NRA, the record of a query's path is likened to this idea | [Networking Primer](EN-Networking-Primer) |
| TTL (Time To Live) | TTL | NET / NRA | In networks: a lifetime counter that decreases by one at every router and causes the packet to be discarded at zero. In NRA: the query's depth limit | [Networking Primer](EN-Networking-Primer), [Architecture](EN-Architecture) |

## U

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| UDP (User Datagram Protocol) | UDP | NET | Carrying data quickly without waiting for acknowledgement; connectionless and unacknowledged (DNS, voice, video) | [Networking Primer](EN-Networking-Primer) |
| Unicast | Tek adresli iletim | NET | Sending a frame or packet to a single recipient | [Networking Primer](EN-Networking-Primer) |
| Upper bound | Üst sınır | NRA | An evidence value, computed from the envelope, that no concept in the subnetwork can exceed; the pruning decision is made according to it | [Architecture](EN-Architecture) |

## W

| English term | Turkish term | Field | Definition | Source page |
|---|---|---|---|---|
| Weight | Weight | NET | In BGP, the priority set by hand by the administrator on that router (Cisco-specific); the higher one wins | [Networking Primer](EN-Networking-Primer) |

## See also

- [[Networking Primer|EN-Networking-Primer]]
- [[Architecture|EN-Architecture]]
- [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]]
- [[Eye, ResNet and Memory|EN-Vision-Eye-and-Memory]]
- [[Specification and Invariants|EN-Specification-and-Invariants]]
- [[FAQ|EN-FAQ]]
- [[References|EN-References]]
