🌐 [Türkçe](TR-Ag-Temelleri) · **English**

# Networking Primer: How Does a Packet Find Its Destination?

This page summarizes, in reference-document form, the computer networking concepts that inspired NRA: layers, IP and MAC addresses, encapsulation, the subnet mask, DHCP, DNS, ARP and switching, the routing table and longest prefix match, administrative distance, the default route, TTL, NAT, CEF, routing protocols (RIP, EIGRP, OSPF, BGP), and arrival at the destination and the return trip (TCP, TLS, HTTP). The content is based on Sections 1 and 2 of the article the project owner published on Celsus Hub on 14 December 2026. The purpose of the page is not to teach networking but to make visible which idea NRA borrowed from networks; at the end of each section this connection is stated separately.

> **Why this page?** No device on the internet knows the whole internet, yet a packet reaches the right destination and does not knock on the wrong door. NRA attempts to carry this decentralized routing logic over to learning. Knowing how a network works makes it easier to understand the concepts of envelope, pruning and "I don't recognise this" on the [[Architecture|EN-Architecture]] page.

## Contents

1. [Layers](#1-layers)
2. [Encapsulation](#2-encapsulation)
3. [IP address, MAC address and subnet mask](#3-ip-address-mac-address-and-subnet-mask)
4. [What happens when you type a domain name? (overall flow)](#4-what-happens-when-you-type-a-domain-name-overall-flow)
5. [Step 0: DHCP](#5-step-0-dhcp--where-does-a-computer-get-its-own-address)
6. [Step 1: DNS](#6-step-1-dns--turning-a-name-into-an-address)
7. [Step 2: ARP, broadcast and switching](#7-step-2-arp-broadcast-and-switching)
8. [Step 3: The router finds the exit port](#8-step-3-the-router-finds-the-exit-port)
9. [Step 4: Routing protocols](#9-step-4-how-are-routing-tables-built-routing-protocols)
10. [Step 5: Arrival at the destination and the return trip](#10-step-5-arrival-at-the-destination-and-the-return-trip)
11. [Division of labour among protocols](#11-division-of-labour-among-protocols)
12. [Key takeaways](#12-key-takeaways)
13. [Network idea → NRA idea mapping](#13-network-idea--nra-idea-mapping)

---

## 1. Layers

Network communication is divided into layers, and each layer performs a specific task. In practice, knowing four layers is enough:

| Layer | Question it answers | Address it uses | Example protocol and device |
|---|---|---|---|
| Application | Which service and which content does the user want? | Domain name (`abc.com`) | HTTP, HTTPS, DNS |
| Transport | To which program on the destination device should the data be delivered, and must it arrive complete? | Port number (`443`) | TCP, UDP |
| Network (layer 3) | To which device on which network should the packet go? | IP address | IP, ICMP · router |
| Data link (layer 2) | To which device on the same local network should the frame be delivered? | MAC address | Ethernet, Wi-Fi, ARP · switch |

Brief roles of the protocols in the table:

| Protocol | Role |
|---|---|
| HTTP | Requesting and sending web pages |
| DNS | Translating domain names into IP addresses |
| TCP | Carrying data completely and in order |
| UDP | Carrying data quickly without waiting for acknowledgement |

A **MAC address** is the hardware address assigned to every network card during manufacturing.

## 2. Encapsulation

As data moves down from an upper layer to a lower one, each layer adds its own header. This process is called **encapsulation**:

1. The HTTP request is placed inside a **TCP segment**.
2. The TCP segment is placed inside an **IP packet**.
3. The IP packet is placed inside an **Ethernet frame**.

This structure can be likened to nested envelopes. On the receiving side the process runs in reverse order: each layer reads its own header and passes the content up to the layer above.

## 3. IP address, MAC address and subnet mask

### The difference between IP and MAC

| | IP address | MAC address |
|---|---|---|
| Scope of validity | End to end | Only within the same local network |
| Question it answers | "Who is the final destination?" | "Who is the next hop?" |
| Along the path | Does not change (destination IP) | Rewritten at every hop |

This distinction is fundamental for the rest of the page.

### Subnet mask

An IP address consists of two parts: the **network part** and the **host part**. The boundary between these two parts is set by the **subnet mask**.

Example: `192.168.1.10/24`

| Part | Number of bits | Value |
|---|---|---|
| Network | First 24 bits | `192.168.1.0` |
| Host | Remaining 8 bits | `.10` |

Before sending a packet, a computer compares the destination address with its own mask and makes a single decision: **is the destination on its own network or not?** If it is on its own network, it sends the frame directly to the destination; otherwise it hands it to the default gateway.

## 4. What happens when you type a domain name? (overall flow)

![Figure 1. The message exchange on the local network, in name resolution and in the connection before a page opens.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-01-domain-name.en.png)

*Figure 1. The message exchange on the local network, in name resolution and in the connection before a page opens (figure labels in Turkish).*

The order of events when `abc.com` is typed into the browser:

| Step | What happens | Protocol |
|---|---|---|
| 0 | The computer learns its own address, mask, gateway and DNS server | DHCP |
| 1 | The domain name is translated into an IP address (`abc.com` → `203.0.113.80`) | DNS |
| 2 | The gateway's MAC address is found and the frame is delivered to it | ARP, Ethernet |
| 3 | The router consults its table and chooses the exit port | IP, ICMP, NAT |
| 4 | (In the background) Routing tables are built from advertisements received from neighbours | RIP, EIGRP, OSPF, BGP |
| 5 | The packet reaches the destination; a connection is established, the page is requested and returned | TCP, TLS, HTTP |

## 5. Step 0: DHCP — Where does a computer get its own address?

A computer that has just joined a network has no address, nor does it know whom to ask for one. **DHCP** (Dynamic Host Configuration Protocol) solves this problem. The first message is sent as a broadcast to all devices on the local network, and the exchange is completed in four steps:

| # | Message | Direction | Meaning |
|---|---|---|---|
| 1 | **Discover** | Computer → everyone (broadcast) | "Is there a server on this network that hands out addresses?" From UDP 68 to 67, destination `255.255.255.255` |
| 2 | **Offer** | Server → computer | The DHCP server (in homes usually the router itself) offers an address |
| 3 | **Request** | Computer → server | The computer states that it accepts the offer |
| 4 | **Ack** | Server → computer | The server confirms the request and states the address's **lease time** |

At the end of the exchange the computer has obtained four pieces of information:

1. Its own IP address
2. The subnet mask
3. The default gateway
4. The address of the DNS server

Every subsequent step relies on these four pieces of information.

## 6. Step 1: DNS — Turning a name into an address

Networks work with numerical addresses, not names. The system that translates a domain name into an IP address is **DNS** (Domain Name System).

Resolution order:

1. The computer first checks **its own cache**.
2. If there is no answer, it asks the **DNS resolver** (usually UDP, port 53).
3. If the resolver does not know the answer, it forwards the query step by step:
   1. The **root servers** name the servers responsible for the `.com` extension.
   2. Those servers name the **authoritative server** for `abc.com`.
   3. The authoritative server gives the address: `203.0.113.80`.

> **Key point:** In DNS, too, there is no single server that knows everything; each server knows only the next step.

## 7. Step 2: ARP, broadcast and switching

### Is the destination on its own network?

The computer (`192.168.1.10/24`) compares the destination address (`203.0.113.80`) with its own mask and sees that the destination is not on its own network. In that case it cannot send the packet directly to the destination; it has to hand it to the **default gateway**, that is, the router at home or at the workplace.

### Finding the gateway's MAC address with ARP

The computer knows the gateway's IP address (`192.168.1.1`), but to send the frame it also needs the gateway's **MAC address**. It learns this address with **ARP** (Address Resolution Protocol):

1. The computer sends a **broadcast** frame to all devices on the local network: "Which device does the address 192.168.1.1 belong to?"
2. The switch forwards this frame out of all its ports.
3. All devices receive the frame, but **only the owner of the address** replies: "This address is mine; my MAC address is such-and-such."

### Broadcast stops at the router

A frequently confused point: **a broadcast does not go beyond the router.** Routers deliberately stop broadcast frames; each local network is a separate **broadcast domain**. A packet does not reach other networks by broadcast; it is delivered to the gateway as **unicast** and routed from there hop by hop.

> **Key point:** The internet has been able to grow to this scale because routing begins at the point where broadcast stops.

### How does a switch learn?

A switch, too, works only with local information:

1. For every incoming frame it writes the **source MAC address** and the **port** the frame arrived on into its MAC address table.
2. If the destination address **is** in the table, it sends the frame only out of the corresponding port.
3. If the destination address **is not** in the table, it forwards the frame out of all ports.

### Viewing the tables (Cisco)

Both the ARP table and the MAC address table fill up by learning, and entries are deleted automatically after a certain time. On Cisco devices both can be displayed:

```text
R1# show arp
Protocol  Address        Age (min)  Hardware Addr   Type   Interface
Internet  192.168.1.1           -   0011.2233.4401  ARPA   GigabitEthernet0/0
Internet  192.168.1.10          3   a4b1.c2d3.e4f5  ARPA   GigabitEthernet0/0
```

```text
SW1# show mac address-table
Vlan    Mac Address       Type        Ports
   1    0011.2233.4401    DYNAMIC     Gi0/1
   1    a4b1.c2d3.e4f5    DYNAMIC     Gi0/7
```

| Table | Default aging time (when unused) |
|---|---|
| ARP entry | 4 hours |
| MAC address table entry | 5 minutes |

Nobody writes these tables by hand; devices learn from the traffic they see and delete entries that have gone unused for a while.

> **NRA connection:** NRA has a similar rule: **candidate concepts** that prove useless when tested are removed from the system (retired). Details: [[Architecture|EN-Architecture]].

## 8. Step 3: The router finds the exit port

The packet has reached the gateway. The router opens the frame, looks at the destination address of the IP packet inside, and asks a single question: **to which neighbour, through which interface, should the packet be sent for this destination?** The answer is in the **routing table**.

![Figure 2. Longest prefix match in the routing table.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-02-routing-table.en.png)

*Figure 2. Longest prefix match in the routing table.*

### Example routing table (Cisco `show ip route`)

```text
R1# show ip route
Codes: C - connected, S - static, O - OSPF, D - EIGRP, B - BGP
       * - candidate default

Gateway of last resort is 198.51.100.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.51.100.1
C     192.168.1.0/24 is directly connected, GigabitEthernet0/0
O     10.20.0.0/16 [110/20] via 10.0.0.2, 00:12:41, GigabitEthernet0/1
D     172.16.8.0/22 [90/30720] via 10.0.0.6, 01:03:10, GigabitEthernet0/2
B     203.0.113.0/24 [20/0] via 198.51.100.13, 2d04h
```

Each line means: **"Send a packet bound for the given network to the given neighbour."** The two numbers in square brackets have the form `[administrative distance/metric]`.

| Code | Source | Example line |
|---|---|---|
| `C` | Directly connected | `192.168.1.0/24` |
| `S` | Static (`*` = candidate default) | `0.0.0.0/0 [1/0]` |
| `O` | OSPF | `10.20.0.0/16 [110/20]` |
| `D` | EIGRP | `172.16.8.0/22 [90/30720]` |
| `B` | BGP | `203.0.113.0/24 [20/0]` |

### Decision rules

When deciding, the router applies three rules:

1. **The longest prefix wins.** If more than one line matches the destination, the most specific one (the one with the longest mask) is chosen.
2. **Administrative distance.** If the same network has been learned from more than one source, the one with the lower administrative distance enters the table. This is the **first number** in the square brackets.
3. **Metric.** If the same protocol offers more than one path, the one with the lower metric is chosen. This is the **second number** in the square brackets.

### Administrative distance values

| Route source | Administrative distance |
|---|---|
| Directly connected | 0 |
| Static | 1 |
| eBGP | 20 |
| EIGRP | 90 |
| OSPF | 110 |
| RIP | 120 |

### The default route and "destination unreachable"

- If no specific line matches the destination, the packet is sent to the **default route** (`0.0.0.0/0`, the *gateway of last resort* in Cisco terminology).
- If there is no default route either, the packet is **dropped** and a **"destination unreachable"** message is sent back to the sender via **ICMP** (Internet Control Message Protocol, the protocol for reporting errors and status).

> **NRA connection:** The NRA counterpart of the network's "destination unreachable" message is the answer **"I don't recognise this"**. If there is no match, the system does not force the observation into a class.

### Three operations after the decision

1. **TTL is decremented.** The packet's TTL (Time To Live) counter is decreased by one; a packet whose counter reaches zero is discarded. This prevents packets caught in a loop from circulating forever.
2. **The old frame is discarded.**
3. **A new frame is built.** The packet is placed in a new frame carrying the MAC address of the next hop.

### NAT

In addition, the home router performs **NAT** (Network Address Translation): it replaces the private source address (`192.168.1.10`) with an external address that is valid on the internet. **The destination IP address, however, does not change along the path.**

![Figure 3. The IP address stays constant end to end; the frame is rewritten at every hop.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-03-packet-journey.en.png)

*Figure 3. The IP address stays constant end to end; the frame is rewritten at every hop.*

### CEF: not redoing the lookup for every packet

Cisco devices do not redo this lookup from scratch for every packet. **CEF** (Cisco Express Forwarding) builds two ready-made structures:

| Structure | Content |
|---|---|
| **FIB** (Forwarding Information Base) | Forwarding decisions precomputed from the routing table |
| **Adjacency table** | Layer 2 information about neighbours |

Packets are forwarded using these ready-made structures.

## 9. Step 4: How are routing tables built? Routing protocols

Apart from static routes in small networks, the routing table is not written by hand. Routers advertise the networks they know to their neighbours and build their tables themselves.

| Protocol | Type | How it works | Where it is used |
|---|---|---|---|
| **RIP** (Routing Information Protocol) | Distance vector | Sends its whole table to its neighbours; its metric is hop count (at most 15) | Very small networks, teaching |
| **EIGRP** (Enhanced Interior Gateway Routing Protocol) | Advanced distance vector (Cisco) | Precomputes a backup path with the DUAL algorithm; its metric is bandwidth and delay | Cisco-heavy enterprise networks |
| **OSPF** (Open Shortest Path First) | Link state | Each router advertises its links in LSA (Link State Advertisement) messages; all routers build a map of the area and compute the shortest path with Dijkstra's algorithm; its metric is a cost derived from bandwidth | Internal networks of enterprises and service providers |
| **BGP** (Border Gateway Protocol) | Path vector | Autonomous systems (AS) tell each other which networks can be reached through them and through which ASes; the decision is made according to policies and the AS path | The backbone of the internet; between service providers |

### 9.1 OSPF adjacency

The way OSPF works is one of the clearest answers to the question "how is shared knowledge built without a central administrator?"

![Figure 4. Two OSPF routers first recognise each other, then compare their summary lists and request only the missing entries.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-04-ospf-adjacency.en.png)

*Figure 4. Two OSPF routers first recognise each other, then compare their summary lists and request only the missing entries.*

Between two routers connected to the same link, adjacency is established in the following steps:

| # | Message | Expansion | Role |
|---|---|---|---|
| 1 | **Hello** | — | The two routers notice each other |
| 2 | **DBD** | Database Description | They send each other only a **summary list** of the link records they hold |
| 3 | **LSR** | Link State Request | Each router requests the records it does not have |
| 4 | **LSU** | Link State Update | The requested records are sent |

Result and what follows:

1. At the end of the process both routers hold **the same map** of the area.
2. Each router takes **itself as the starting point** on this map, computes the shortest paths with Dijkstra's algorithm, and writes the result into its routing table.

The state of the adjacency is displayed with this command:

```text
R1# show ip ospf neighbor
Neighbor ID     Pri   State        Dead Time   Address      Interface
10.0.0.2          1   FULL/DR      00:00:36    10.0.0.2     GigabitEthernet0/1
```

**Propagation of changes:** When a link goes down, only the record reporting this change is flooded through the area; all routers update their maps and recompute paths. The network is not rebuilt from scratch; **only the part that changed is advertised**.

### 9.2 Two features of OSPF that matter for NRA

1. **Communicating only with neighbours.** Neighbours recognise each other through regular Hello messages and communicate only with their neighbours.
2. **Route summarization.** At area boundaries, instead of advertising the hundreds of networks behind it one by one, a router advertises only **"the network `10.20.0.0/16` is behind me"**. The other side does not know the details, and it does not need to. The summary is enough to send the packet in the right direction.

> **NRA connection:** The NRA counterpart of a route summary is the **envelope**: a summary covering all the concepts below a node. The counterpart of an OSPF LSA is a concept advertising its summary to its parents when it changes. See [[Architecture|EN-Architecture]].

### 9.3 BGP: routing by policy, not by map

Because the internet is not the network of a single organization, no organization shares its internal map with others; each autonomous system advertises only which networks can be reached through it and which ASes the path passes through.

If there is more than one path to the same network, a Cisco router evaluates the following criteria **in order** and decides according to the **first criterion** on which the paths differ:

| Order | Criterion | Explanation | Winner |
|---|---|---|---|
| 1 | **Weight** | Priority set by hand by the administrator on that router (Cisco-specific) | Higher |
| 2 | **Local preference** | The organization's preference for which exit point to use toward external networks | Higher |
| 3 | **Locally originated route** | A route the router advertises itself | Preferred |
| 4 | **AS path** | Number of autonomous systems traversed | Shorter |
| 5 | **Origin** | How the route entered BGP | — |
| 6 | **MED** (Multi-Exit Discriminator) | The neighbouring organization's suggestion about which entry point should be used into its network | Lower |
| 7 | **eBGP > iBGP** | A path learned from an external neighbour is preferred over one learned from an internal neighbour | eBGP |
| 8 | **Nearest exit point** | — | Nearest |

Points to note:

- The first two criteria concern **preference**, not speed. On the internet backbone, the path is often determined not by the shortest distance but by agreements between organizations.
- The internet's IPv4 routing table today contains **around one million prefixes**. This table is not held in a single centre; it is made up of the information that tens of thousands of autonomous systems advertise to one another.

## 10. Step 5: Arrival at the destination and the return trip

### Along the way

In this way the packet passes through roughly **ten to fifteen routers**; each router looks only at its own table. The last router is directly connected to the destination network: it finds the server's MAC address with ARP and delivers the frame.

### The first thing to reach the server is not the page request

| Order | Stage | Detail |
|---|---|---|
| 1 | TCP three-way handshake | `SYN` → `SYN-ACK` → `ACK` |
| 2 | TLS handshake | For HTTPS, encryption keys are established with TLS (Transport Layer Security) |
| 3 | HTTP request | `GET /` |
| 4 | HTTP response | The page comes back with `200 OK` |

### TCP's ongoing duties

TCP's job does not end with the handshake:

- Every **byte** sent **is numbered**; the receiver **acknowledges** (ACK) up to which byte it has received.
- A segment whose acknowledgement does not arrive is **retransmitted**; segments that arrive out of order are **reordered** at the receiver.
- The receiver states how much data it can accept via the **window size**.
- When the network is congested, the sender **reduces its rate on its own**.

IP only makes a best effort and does not guarantee delivery; reliability is provided by **TCP at the two ends**. The routers in between are unaware that this connection exists.

### The return trip

- Return packets are likewise routed anew at every hop by the same logic, this time with the user's address as the destination address.
- The outbound and return paths **do not have to be the same**.
- The path a packet follows can be seen with the **`traceroute`** command (`tracert` on Windows). This command deliberately keeps the TTL counter small and reveals each hop one by one.

> **NRA connection:** In NRA, the nodes a query passes through, which branch was not opened and why, and the closest rival of the winning concept are recorded. This is like tracing the path a thought followed with `traceroute`. See [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]].

## 11. Division of labour among protocols

| Protocol | Question it answers | How it works |
|---|---|---|
| DHCP | What are the computer's address and gateway? | The computer asks by broadcast; the server leases an address (UDP 67/68) |
| ARP | Which MAC address does this IP address correspond to? | Asked by local broadcast; the owner of the address replies by unicast |
| DNS | Which IP address does this domain name correspond to? | Hierarchical query: root, top-level domain, authoritative server (UDP/TCP 53) |
| IP | To which device on which network should the packet go? | Connectionless; routed anew at every hop, TTL decreases |
| ICMP | What problem occurred while the packet was being forwarded? | Reports errors and status: unreachable, time exceeded, echo (`ping`) |
| TCP | Did the data arrive complete and in order? | Handshake, byte numbers, acknowledgement, retransmission, window |
| UDP | Can the data be sent quickly without waiting for acknowledgement? | Connectionless, unacknowledged; for DNS, voice and video |
| NAT | How does a device with a private address get onto the internet? | Translates the source address and port, keeps a translation table |
| OSPF | Which is the shortest path within the organization? | Adjacency, link-state records, shared map, Dijkstra |
| BGP | By which path are other organizations' networks reached? | Adjacency over TCP 179; selection by AS path and policy |
| TLS | Is the server on the other end really the one it claims to be, and is anyone eavesdropping? | Certificate validation, key agreement, encryption |
| HTTP | Which page is being requested? | Request and response: `GET /`, `200 OK` |

Each of these twelve protocols answers a single question and does not know the internal workings of the others. The system as a whole arises from these local answers coming together.

## 12. Key takeaways

> **Key points**
>
> - No device knows the whole internet; there is no central table containing all addresses.
> - Each hop makes only a local decision: to which neighbour should the packet be sent next?
> - Neighbours advertise summaries to each other, not details.
> - If there is no match, the system says so: "destination unreachable."
> - No device is restarted as the network grows; the new network is advertised and the tables are updated.
> - Tables are not written by hand; devices learn from the traffic they see and delete unused entries.

## 13. Network idea → NRA idea mapping

The table below collects what the networking concepts on this page correspond to in NRA. The first eight rows come from the mapping table in the article; the last rows are analogies the article draws in its running text.

| In a computer network | In NRA | Details |
|---|---|---|
| Router | Node (a concept, or a directory node that only routes) | [Architecture](EN-Architecture) |
| Routing table | The node's limited local table containing only its own children | [Architecture](EN-Architecture) |
| Route summary ("`10.20.0.0/16` is behind me") | Envelope: a summary covering all the concepts below the node | [Architecture](EN-Architecture) |
| Choosing the exit port by longest prefix match | Choosing which branches to open according to the safe upper bound computed from the envelope | [Architecture](EN-Architecture) |
| Routing update (OSPF LSA) | A concept advertising its summary to its parents when it changes | [Architecture](EN-Architecture) |
| TTL | The query's depth limit | [Architecture](EN-Architecture) |
| "Destination unreachable" (ICMP) | The answer "I don't recognise this" | [Architecture](EN-Architecture) |
| Advertising a new network | The birth of a new concept | [Architecture](EN-Architecture) |
| Deleting unused ARP/MAC entries | Removing candidate concepts that prove useless in testing from the system | [Architecture](EN-Architecture) |
| Routing by destination address ("where?") | Routing by content (a recognition message has no destination address) | [Brain and Routing Analogy](EN-Brain-and-Routing-Analogy) |
| Tracing the path with `traceroute` | A record of the nodes the query passed through and the branches not opened | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| The internet is not restarted when a new network is added | The system is not retrained from scratch when a new concept is added | [NRA vs Neural Networks](EN-NRA-vs-Neural-Networks) |
| Network card (turns the signal into bits, makes no direction decision) | Eye / ResNet-50 (turns the image into numbers, makes no concept decision) | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |
| A router has memory, but no list of the whole internet | Nodes have memory, but there is no central record saying "this picture = mug" | [Eye, ResNet and Memory](EN-Vision-Eye-and-Memory) |

> **Limit:** This mapping is an analogy. In a network the destination is determined by an **address**; in NRA it is determined by **content**. Where the analogy does not hold is discussed separately on the [[Brain and Routing Analogy|EN-Brain-and-Routing-Analogy]] page.

## See also

- [[Home|EN-Home]]
- [[Brain and Routing Analogy|EN-Brain-and-Routing-Analogy]]
- [[Architecture|EN-Architecture]]
- [[NRA vs Neural Networks|EN-NRA-vs-Neural-Networks]]
- [[Glossary|EN-Glossary]]
- [[References|EN-References]]
