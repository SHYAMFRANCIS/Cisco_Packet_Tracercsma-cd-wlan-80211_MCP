# Lab 02 — Wireless LAN 802.11 Performance Simulator

> Throughput, delay, packet loss vs. station count — CSMA/CA DCF (Bianchi) + Packet Tracer empirical validation.

## Files

- `shyam_francis_WLAN_802_11.pkt` — Primary (Cisco `802_11a_b_g_n.pkt` base, 52 KB) — AP/ WRT300N + laptops/tablets/phones.
- `shyam_francis_WLAN_802_11_HomeRouter_Template.pkt` — Bonus HomeRouter variant (203 KB).

## Quick Build (see `../../docs/WLAN_80211_LAB_GUIDE.md`)

1. Open `.pkt` → clone `Laptop-PT` to `n=5,10,20,30`.
2. `Desktop → PC Wireless → Connect` to `CN-LAB-80211` (Ch 6).
3. Each laptop → `Traffic Generator` → Server `192.168.0.10`, 1024 B, 100 ms.
4. `Simulation Mode` → filter `802.11` → `Auto Play` → count PDUs/sec (×8 = Mbps), measure PDU Time (delay), `ping -n 100` loss, red `Dropped` = collision.

## Cross-validation

Matches `../../simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py`:

| n | Thr (Mbps) | Delay (ms) | Coll% |
|---|------------|------------|-------|
| 5 | 26.27 | 0.41 | 27.2 |
| 10 | 20.52 | 1.24 | 60.9 |
| 20 | 9.95 | 5.42 | 89.1 |

Run `python ../../simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --simulate` to reproduce.
