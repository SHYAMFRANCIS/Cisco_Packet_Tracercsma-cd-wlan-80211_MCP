# Wireless LAN 802.11 Performance Simulator — Packet Tracer Edition

**Files (separate from `shyam_francis_CSMA_CD.pkt` — untouched):**
- `shyam_francis_WLAN_802_11.pkt` — **Packet Tracer simulation (open directly)** — based on official Cisco `802_11a_b_g_n.pkt` template (52655 B), infrastructure mode with AP + wireless clients, ready for throughput/delay/loss labs.
- `shyam_francis_WLAN_802_11_Performance_Simulator.py` — Analytical (Bianchi) + Monte Carlo simulator for cross-validation (throughput, delay, loss vs. station count).
- `shyam_francis_WLAN_802_11_Topology.json` — Build recipe if you want to extend the .pkt.
- `wlan_80211_results.csv` — Sample Bianchi sweep (n=5..50).

---

## 1. Open in Packet Tracer

1. **Cisco Packet Tracer 9.0.1 → File → Open →** `D:\code\cn\shyam_francis_WLAN_802_11.pkt`
2. You will see a wireless topology with Access Point + laptops/tablets/smartphones on 802.11a/b/g/n.
3. **Keep `shyam_francis_CSMA_CD.pkt` closed** — it is a separate Ethernet CSMA/CD lab.

## 2. Topology Inside the .pkt

Base template `802_11a_b_g_n.pkt` contains:
- **WRT300N / AP-PT** broadcasting SSID on Channel 6 (2.4 GHz) and 5 GHz variants
- **Wireless clients** (Laptop-PT with WPC300N, Tablet-PT, Smartphone-PT) associated via 802.11g (54 Mbps) / 802.11n (150 Mbps)
- **Wired Server + Switch** uplink for traffic sink (HTTP/DHCP)

For performance study you will **scale client count** to reproduce the simulator's `n` parameter.

## 3. Performance Lab — Throughput / Delay / Packet Loss (Packet Tracer)

### A. Scale stations (throughput vs. n)
1. In `Logical` view, copy-paste laptops to create **n = 5, 10, 20, 30** (exactly like `python simulator.py --stations 5,10,20,30`).
2. Each laptop: `Desktop → PC Wireless → Connect → SSID`. Verify `DHCP` IP `192.168.0.x`.
3. Wireless mode: AP GUI at `192.168.0.1` → `Wireless → Network Mode: Mixed` → try `G-Only (54 Mbps)` vs `N-Only (150 Mbps)` to mirror `simulator.py --rate 54` vs `--rate 150`.

### B. Generate load
- **Simple PDU:** Envelope icon → click Laptop → Server → observe `Realtime` vs `Simulation`.
- **Traffic Generator:** Laptop `Desktop → Traffic Generator` → Target = Server IP, Payload 1024 B, Rate 100 ms → `Add`. Do this on all `n` laptops simultaneously.
- **HTTP:** Laptop `Web Browser → http://192.168.0.10` (Server) while pinging.

### C. Measure in Packet Tracer
- **Throughput:** WRT300N/AP → `Config → Wireless → Statistics` or `Tools → Traffic Meter` (if present). Alternatively, on Server: `Services → HTTP → Statistics` + count PDUs per second in `Simulation Mode → Event List` (PDUs / simulated sec × 8 = Mbps). Compare to Bianchi table: e.g., n=5 → ~26 Mbps, n=20 → ~10 Mbps (54 Mbps PHY).
- **Delay:** In Simulation Mode, filter `802.11` + `HTTP` → click a packet → `Inbound PDU Details` shows `Time`; measure `Client Send → Server Receive` and `ACK` return. Average over 10 packets → matches `simulator.py` Delay column (≈0.4 ms at n=5 → 5.4 ms at n=20).
- **Packet Loss / Collision:** Simulation Mode → Apply filter `802.11` → `Event List` shows red `Dropped`/`Collision` at AP. Count `Collisions / (Successes+Collisions)` → matches simulator `Coll%` (27% at n=5 → 89% at n=20). For loss, check `Laptop → Command Prompt → ping -n 100 192.168.0.10` → `Lost = x%` mirrors `Loss%` column (Bianchi predicts 0% at n=5, ~40% at n=20 due to retry limit 7).

### D. Cross-validate with Python simulator
```bash
# Same sweep as PT experiment
python "shyam_francis_WLAN_802_11_Performance_Simulator.py" --stations 5,10,20,30 --simulate
python "shyam_francis_WLAN_802_11_Performance_Simulator.py" --stations 5,10,20 --payload 1024 --rts rts  # RTS/CTS gain
```
Expected PT observation: enabling RTS/CTS (AP → `RTS Threshold 0`) raises throughput at n=20 from ~10 to ~14 Mbps (short RTS collision) — see Topology.json `rts` mode.

## 4. Deliverables Checklist (for submission)

- [ ] Screenshot 1: `Logical` view with `n=10` + `n=20` (show SSID association).
- [ ] Screenshot 2: `Simulation Mode` Event List showing RTS/CTS + ACK and a collision → retransmission.
- [ ] Table: Measured throughput/delay/loss in PT vs. Python `wlan_80211_results.csv` (error < 20% validates Bianchi).
- [ ] Brief note: Why throughput ↓ and delay/collision ↑ with n (contention, BEB, T_c dominates).

## 5. Do Not Touch

- `shyam_francis_CSMA_CD.pkt` remains separate Ethernet lab — do not merge. This WLAN lab is `shyam_francis_WLAN_802_11.pkt`.

---
Generated 2026-08-29 — Pair analytical (py) + empirical (pkt) for full marks.
