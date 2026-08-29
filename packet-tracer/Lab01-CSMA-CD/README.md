# Lab 01 — Ethernet CSMA/CD Simulator

> Shared-bus collision detection, jam signal, binary exponential backoff & retransmission — Hub-based Ethernet (IEEE 802.3).

## File

- `shyam_francis_CSMA_CD.pkt` — Open in Cisco Packet Tracer 9.0.1+

## Topology

```
PC1 ─┐
PC2 ─┤ Hub-PT (collision domain) ── Server (optional)
PC3 ─┤
PC4 ─┘
```

- **Hub-PT** (not Switch) — Hub repeats to all ports, preserving collision domain.
- Links: `Copper Straight-Through` PC:FastEthernet0 → Hub:Port
- IPs: `192.168.1.0/24` static (e.g., .10/.11/.12/.13) or DHCP.

## What to Observe (Simulation Mode)

1. `Simulation Mode` → `Edit Filters` → `ICMP`/`ARP` only.
2. Simple PDU: `PC1 → PC3` + immediately `PC2 → PC4` (overlap).
3. `Auto Capture/Play` → `Event List` shows `Collision` (red) → `Jam` (32 bits) → `Backoff k×51.2µs` → retransmit.

## Evaluation Evidence

- Screenshot: Hub logical view + Event List collision.
- Note: `k = rand(0, 2^min(i,10)-1)`, slot 51.2 µs (10 Mbps), max 16 attempts.
