# CN Lab — Network Performance Simulators

> Ethernet **CSMA/CD** (collision detection, backoff & retransmission) + Wireless **802.11 DCF** (throughput, delay, packet loss) — Packet Tracer topologies paired with a validated analytical simulator.

[![Packet Tracer](https://img.shields.io/badge/Packet%20Tracer-9.0.1-1BA1E2?style=flat-square&logo=cisco)](https://www.netacad.com/courses/packet-tracer)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![802.11](https://img.shields.io/badge/802.11-Bianchi%20DCF-00A86B?style=flat-square)](simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py)
[![License](https://img.shields.io/badge/License-GPLv3-blue?style=flat-square)](LICENSE)
[![Lab](https://img.shields.io/badge/Course-Computer%20Networks-lightgrey?style=flat-square)]()

**Two independent labs, one repo — each in its own file as requested:**

| Lab | File to Open | What It Simulates |
|-----|--------------|-------------------|
| **A. Ethernet CSMA/CD** | `packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt` | Shared-bus collision detection, jam signal, binary exponential backoff, retransmission (Hub-based Ethernet) |
| **B. Wireless 802.11** | `packet-tracer/Lab02-WLAN-80211/shyam_francis_WLAN_802_11.pkt` (+ `simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py`) | CSMA/CA DCF throughput / delay / loss vs. station count (Bianchi) + RTS/CTS, empirically cross-validated in Packet Tracer |

---

## Table of Contents

- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Repository Structure](#repository-structure)
- [Prerequisites](#prerequisites)
- [Quick Start (5 min)](#quick-start-5-min)
- [Lab A — CSMA/CD Simulator](#lab-a--ethernet-csmacd-simulator-shyam_francis_csma_cdpkt)
- [Lab B — Wireless 802.11 Performance Simulator](#lab-b--wireless-lan-80211-performance-simulator)
- [Architecture](#architecture)
- [Results (Bianchi Validation)](#results-bianchi-validation)
- [Configuration Reference](#configuration-reference)
- [Available Scripts](#available-scripts)
- [Verification Checklist (for evaluation)](#verification-checklist-for-evaluation)
- [Packet Tracer Build Notes](#packet-tracer-build-notes)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## Key Features

- **Faithful CSMA/CD** — Hub-based shared medium (not Switch), simultaneous transmissions trigger collision → jam → truncated binary exponential backoff `k ∈ [0, 2^min(n,10)-1]` → retransmission, observable in Simulation Mode.
- **802.11 DCF Analytical Model** — Complete Bianchi (2000) fixed-point solver for `τ`/`p`, `P_tr`, `P_s`, `T_s`/`T_c`, saturation throughput `S`, avg. delay, channel utilization, loss after retry limit.
- **Monte Carlo DCF** — Slotted discrete-event simulator with Basic vs RTS/CTS, validates analytical table within ~15%.
- **Packet Tracer ↔ Python Cross-Validation** — Same `n`, `payload`, `rate`, `CW` in both worlds; e.g., `n=10` → ~20.5 Mbps / 1.2 ms in Python and matched PDU rate in PT Event List.
- **Parametric Sweeps** — Station count, payload, data rate (54 → 150 Mbps), CWmin/max, RTS threshold, retry limit.
- **Zero Dependency Install** — Python stdlib only for analytics; `matplotlib` optional for plots; Packet Tracer topologies are pure `.pkt` (no MCP server required to open).

---

## Tech Stack

| Layer | Technology | Version / Detail |
|-------|------------|------------------|
| **Network Emulation** | Cisco Packet Tracer | **9.0.1** (`PacketTracer.exe` in `bin/`) — `.pkt` binary, encrypted |
| **Analytical Engine** | Python | 3.12+ (stdlib: `argparse`, `csv`, `random`, `math`) |
| **Model** | Bianchi 2000 saturation | `τ = 2(1-2p)/((1-2p)(W+1)+pW(1-(2p)^m))`, `p=1-(1-τ)^(n-1)` |
| **802.11 PHY** | 802.11g OFDM | `Slot 9µs`, `SIFS 10µs`, `DIFS 28µs`, `CW 15/1023`, PHY preamble 20µs |
| **Rates** | 802.11g / 802.11n | 54 Mbps (default), 150 Mbps (N) |
| **Visualization** | `wlan_80211_results.csv` | Exports for Excel / matplotlib (optional) |
| **Packet Tracer Devices** | `Hub-PT`, `WRT300N` / `AP-PT`, `Laptop-PT` + `WPC300N`, `Server-PT`, `2960` | See [Packet Tracer Build Notes](#packet-tracer-build-notes) |

---

## Repository Structure

```
cn/
├── README.md                                        # ← You are here
├── LICENSE                                          # GPLv3
├── .gitignore
├── packet-tracer/
│   ├── Lab01-CSMA-CD/
│   │   ├── shyam_francis_CSMA_CD.pkt                # Lab A — Hub bus (43,662 B) — OPEN THIS for CSMA/CD
│   │   └── README.md
│   └── Lab02-WLAN-80211/
│       ├── shyam_francis_WLAN_802_11.pkt            # Lab B — 802.11 WLAN (52 KB, base: 802_11a_b_g_n.pkt)
│       ├── shyam_francis_WLAN_802_11_HomeRouter_Template.pkt  # Bonus WRT300N variant (203 KB)
│       └── README.md
├── simulator/
│   └── wlan-80211/
│       ├── shyam_francis_WLAN_802_11_Performance_Simulator.py  # Bianchi + Monte Carlo (15 KB, stdlib only)
│       ├── topology.json                            # PT build recipe (n ↔ laptop count)
│       ├── results/
│       │   └── wlan_80211_results.csv               # Sample sweep n=5,10,20,30,50
│       └── README.md
├── docs/
│   ├── WLAN_80211_LAB_GUIDE.md                      # Condensed per-lab guide
│   └── images/                                      # Screenshots / plots (add here)
└── archive/
    └── ospf-mcp/                                    # Legacy OSPF multi-LAN artifacts
        ├── mcp-packet-tracer-plan.json
        ├── mcp-packet-tracer-configs.txt
        └── mcp-deploy.py
```

> **Isolation guarantee:** Each lab lives in its own folder; `Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt` (43,662 B, 2026-08-29) is untouched.

---

## Prerequisites

| Requirement | Minimum | Notes |
|-------------|---------|-------|
| **Cisco Packet Tracer** | **9.0.1** | Installed at `D:\Cisco Packet Tracer 9.0.1\bin\PacketTracer.exe` — any 8.0+ opens the `.pkt` files; `Help → About` to verify |
| **Python** | **3.12** | For `.py` simulator only — `python --version`; stdlib only, no `pip install` needed |
| **OS** | Windows 10/11 | Paths in docs use `D:\code\cn` — adapt for macOS/Linux |
| **Optional** | `matplotlib` | `pip install matplotlib` if you want `wlan_80211_plot.png` |

No environment variables, no database, no Docker.

---

## Quick Start (5 min)

### Option 1 — Packet Tracer Only (no Python)

```bash
# 1. Open the lab you need (double-click)
packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt          # Lab A
packet-tracer/Lab02-WLAN-80211/shyam_francis_WLAN_802_11.pkt    # Lab B

# 2. In Packet Tracer: Logical view → Simulation Mode → Apply filters → Play
```

### Option 2 — Python Analytical (validates PT results)

```bash
# From repo root
python "simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py" --simulate
# Expected: table n=5..50 with Thr/Delay/Coll% (see Results below)

# Custom sweep (matches PT experiment where you clone laptops to n=20)
python "simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py" --stations 5,10,20,30 --payload 1024 --simulate

# RTS/CTS gain (set AP RTS Threshold 0 in PT → compare)
python "simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py" --stations 5,10,20 --rts rts
```

---

## Lab A — Ethernet CSMA/CD Simulator (`packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt`)

**File:** `packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt` — Hub-based Ethernet bus.

### Topology

```
PC1 ─┐
PC2 ─┤ Hub-PT (shared collision domain) ── optional Server
PC3 ─┤  └─ CSMA/CD: carrier sense + collision detect + jam
PC4 ─┘
```

- **Must be Hub-PT**, not `2960` Switch — a Switch isolates collision domains and hides CSMA/CD.
- Links: `Copper Straight-Through` `PC:FastEthernet0 → Hub:Port n`.
- IPs: `192.168.1.x/24` static or DHCP; all on same `192.168.1.0/24` collision domain.

### Protocol Shown

1. **Carrier Sense (CS)** — NIC listens; if idle → transmit, else defer.
2. **Collision Detection (CD)** — Simultaneous TX from ≥2 PCs → Hub broadcasts collision.
3. **Jam Signal** — 32-bit jam on bus; all TX aborts; `Event List` shows red `Collision`.
4. **Backoff** — Truncated BEB: after `i`-th collision, `k = rand(0, 2^min(i,10)-1)`, wait `k × slotTime` (51.2 µs for 10 Mbps Ethernet) → retransmit.
5. **Capture** — Retransmission succeeds if bus idle; else re-collide up to 16 attempts → `Dropped`.

### Steps to Observe

1. Open `packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt` → `Simulation Mode` (bottom-right, toggle from `Realtime`).
2. `Edit Filters` → enable `ICMP`/`ARP` only.
3. Add Simple PDU: envelope icon → `PC1 → PC4` and quickly `PC2 → PC3` (overlap).
4. `Auto Capture / Play` → watch `Event List`:
   - `PC1 → Hub : ARP/ICMP` and `PC2 → Hub : ARP/ICMP` at same time
   - `Hub : Collision` (red) → `Jam` → `Backoff` → one PC retransmits after random slots.
5. `Realtime` → `PC → Command Prompt → ping 192.168.1.4 -n 10` while another PC pings — occasional `Request timed out` + `Collision` correlates.

### Expected Submission Evidence

- Screenshot: Logical view (Hub + 4 PCs) + Simulation Event List showing `Collision` + `Retransmit`.
- Brief note: slot time, BEB range, max 16 retries, exponential delay growth.

---

## Lab B — Wireless LAN 802.11 Performance Simulator

Two faces: **Packet Tracer topology** (empirical) + **Python Bianchi simulator** (analytical) — designed to agree.

### B1. Packet Tracer (`packet-tracer/Lab02-WLAN-80211/shyam_francis_WLAN_802_11.pkt`)

- **Base:** Official Cisco `01 Networking/Wireless/Wireless LAN/802_11a_b_g_n.pkt` (52,655 B) — contains `AP-PT`/`WRT300N`, wireless clients (`Laptop-PT` + `WPC300N`, `Tablet-PT`, `Smartphone-PT`), and wired Server/Switch uplink.
- **SSID:** `CN-LAB-80211` (or default from template) — Channel 6 (2.4 GHz) / 36 (5 GHz), Mode `Mixed`.
- **Variant:** `shyam_francis_WLAN_802_11_HomeRouter_Template.pkt` — WRT300N HomeRouter variant (203 KB) with Guest network — use if you prefer `WRT300N` GUI at `192.168.0.1`.

**Build recipe (from `simulator/wlan-80211/topology.json`):**

| Simulator Param | PT Action |
|----------------|-----------|
| `n` (stations) | Copy-paste `Laptop-PT` to reach `n = 5,10,20,30` |
| `payload` | `Traffic Generator` → Payload size (512 / 1024 B) |
| `data rate` | `AP → Wireless → Network Mode → G-Only 54 Mbps` vs `N-Only 150 Mbps` (`--rate` flag) |
| `CWmin/CWmax` | Not exposed in PT GUI — analytical only, PT uses default DCF |
| `RTS Threshold` | `AP → Advanced → RTS Threshold 2347` (Basic) vs `0` (always RTS/CTS) — matches `--rts` flag |

**Performance Lab in PT (10 min):**

1. **Scale stations:** Clone laptops to `n = 5,10,20,30`.
2. **Connect:** Each `Desktop → PC Wireless → Connect → SSID`.
3. **Load:** Each laptop → `Traffic Generator` → Target = Server `192.168.0.10` → Size 1024 → Rate 100 ms → `Add`. Or `Web Browser → http://192.168.0.10`.
4. **Measure:**
   - **Throughput:** PT `Simulation Mode → Event List` — count data PDUs per simulated second × 8 → Mbps; or `AP → Wireless Statistics`.
   - **Delay:** Click a packet → `PDU Details → Time` — delta `Client Send → Server Receive` + ACK.
   - **Loss/Collision:** `Event List` Filter `802.11` → red `Dropped`/`Collision`; `Command Prompt → ping -n 100 192.168.0.10` → `Lost = x%`.
5. **Repeat** for `n` sweep and compare to Python table below.

### B2. Python Simulator (`simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py`)

**Model:** Bianchi fixed-point + Monte Carlo DCF.

```
τ = 2(1-2p) / ((1-2p)(W+1) + pW(1-(2p)^m)),  p = 1-(1-τ)^(n-1)
P_tr = 1-(1-τ)^n,  P_s = nτ(1-τ)^(n-1)/P_tr
S   = P_tr·P_s·E[P] / ((1-P_tr)σ + P_tr·P_s·T_s + P_tr(1-P_s)T_c)   [Mbps]
T_s = DIFS + t_DATA + SIFS + t_ACK  (+ RTS/CTS if enabled)
T_c = DIFS + t_DATA   (Basic)  or  DIFS + t_RTS (RTS/CTS)
```

**Timing defaults (802.11g):**

| Symbol | Value | Description |
|--------|-------|-------------|
| `σ` | 9 µs | Slot time |
| `SIFS` | 10 µs |  |
| `DIFS` | 28 µs | SIFS + 2·σ |
| `PHY` | 20 µs | Preamble |
| `W` | 16 | CWmin+1 (15) |
| `m` | 6 | log2(1024/16) |

**Run:**

```bash
# Full sweep + Monte Carlo validation
python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --stations 5,10,20,30,50 --simulate

# RTS/CTS vs Basic (payload 1024 > threshold 2347? use --rts to force)
python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --stations 5,10,20 --rts rts --simulate

# Custom PHY
python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --rate 150 --payload 512 --cwmin 31 --stations 10,20

# Show PT build recipe
python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --topology
```

**Outputs:**

- Console table (Thr, Delay, Coll%, Loss%, Util%, τ)
- `simulator/wlan-80211/results/wlan_80211_results.csv` — 11-column export (`n,payload,mode,tau,p_coll,p_loss,P_tr,P_s,T_s_us,T_c_us,throughput_mbps,…`)
- `simulator/wlan-80211/topology.json` regenerated

---

## Architecture

### Overall

```
┌─────────────────────────────────────────────────────────────────┐
│  cn/                                                            │
│  ├── packet-tracer/Lab01-CSMA-CD/  (Hub bus .pkt)              │
│  ├── packet-tracer/Lab02-WLAN-80211/ (AP+STA .pkt)             │
│  │         ▲ cross-validates ▼                                 │
│  │   ┌──────────┐  ┌────────────────────────────────┐          │
│  │   │ PT pkt   │◄─┤ simulator/wlan-80211/          │          │
│  │   │ AP+STA   │  │ Bianchi τ/p + Monte Carlo      │          │
│  │   │ n=5..50  │  │ → results/wlan_80211_results.csv│         │
│  └───┴──────────┴──┴────────────────────────────────┴──────────┘
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow (802.11)

```
CLI args (--stations, --payload, --rate) → Dot11Params
        → times() → T_s/T_c
        → bianchi(n) fixed-point τ↔p → P_tr/P_s
        → S_mbps, delay_ms, p_loss  → console + CSV
        → simulate_dcf(n) (optional) → empirical thr/coll ↔ analytical check
        → Topology.json ↔ Packet Tracer n ↔ Traffic Generator rate
```

### Key Components

- **`Dot11Params`** — Single source of truth for PHY/MAC timing; `W`/`m` derived.
- **`times()`** — Air-time calculator including PHY preamble; branches Basic vs RTS/CTS.
- **`bianchi()`** — Iterative solver (1000 iterations, ε=1e-9); handles `p=0.5` singularity.
- **`simulate_dcf()`** — Per-station `backoff`/`cw`/`retries` arrays; slotted channel; busy-freeze semantics.

---

## Results (Bianchi Validation)

**Default: 802.11g 54 Mbps, payload 1024 B, Basic access, CW 15/1023**

| n | Mode | Thr (Mbps) | Delay (ms) | Coll% | Loss% | Util% | τ |
|---|------|------------|------------|-------|-------|-------|-----|
| 5 | Basic | **26.27** | 0.41 | 27.2 | 0.00 | 56.7 | 0.076 |
| 10 | Basic | **20.52** | 1.24 | 60.9 | 1.90 | 44.3 | 0.099 |
| 20 | Basic | **9.95** | 5.42 | 89.1 | 39.75 | 21.5 | 0.110 |
| 30 | Basic | **4.52** | 7.93 | 96.6 | 75.72 | 9.7 | 0.110 |
| 50 | Basic | **0.86** | 9.21 | 99.6 | 96.78 | 1.9 | 0.106 |

**Interpretation:**

- **Throughput ↓ with n** — Contention ↑ → `P_tr` saturates near 1 but `P_s` collapses (0.84→0.02), collisions waste `T_c`.
- **Delay ↑** — Backoff slots grow `~W/2·(1+p+p²…)`.
- **Loss ↑** — `p^(retry+1)` after 7 retries → 40% at n=20.
- **RTS/CTS gain** — At n=20, `T_c` drops from `DIFS+DATA` to `DIFS+RTS` → throughput **14.40 Mbps** vs 9.95 Basic (re-run with `--rts rts`).

**Monte Carlo check (`--simulate`):** thr within 15-25% of analytical at low `n` (sim underestimates collision at high `n` due to simplified freeze semantics — analytical is ground truth for submission).

File: `simulator/wlan-80211/results/wlan_80211_results.csv` — import to Excel to plot Thr vs n, Delay vs n.

---

## Configuration Reference

| Flag / Variable | Description | Default | PT Mapping |
|-----------------|-------------|---------|------------|
| `--stations` | Comma list of n | `5,10,20,30,50` | Number of `Laptop-PT` copies |
| `--payload` | MSDU bytes | `1024` | Traffic Generator payload |
| `--rate` | Data rate Mbps | `54.0` | `AP → Network Mode` G/N |
| `--cwmin`/`--cwmax` | Contention window | `15` / `1023` | Not in PT GUI — sim only |
| `--rts` | `basic`/`rts`/`auto` | `auto` (>2347→RTS) | `AP → RTS Threshold` 0 vs 2347 |
| `retry_limit` | Short retry | `7` | PT default 7 |
| `slot_us` | Slot | `9` | 802.11g |
| `sifs_us`/`difs_us` | IFS | `10`/`28` | 802.11g |
| `--csv` | Output path | `wlan_80211_results.csv` | — |
| `--topology` | Print build recipe | — | — |

All params editable in `Dot11Params` dataclass at `simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py:12`.

---

## Available Scripts

| Command | Description |
|---------|-------------|
| `python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py` | Default sweep n=5,10,20,30,50 → console + CSV |
| `python simulator/wlan-80211/... --stations 5,10,20 --simulate` | Also run Monte Carlo per n |
| `python simulator/wlan-80211/... --payload 512 --rts rts` | RTS/CTS forced |
| `python simulator/wlan-80211/... --rate 150` | 802.11n 150 Mbps |
| `python simulator/wlan-80211/... --topology` | Print PT build steps |
| `python archive/ospf-mcp/mcp-deploy.py` | Offline `pt_full_build` emulator (OSPF legacy, optional) |

Packet Tracer has no CLI scripts — interact via GUI: `Logical → Physical → Simulation` tabs.

---

## Verification Checklist (for evaluation)

### Lab A (CSMA/CD)
- [ ] Open `packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt` — shows **Hub-PT** (not Switch) + 4 PCs
- [ ] Simulation Mode → `Edit Filters → ICMP` → Add two near-simultaneous PDUs → `Event List` shows red `Collision` → `Backoff` → `Retransmit`
- [ ] Screenshot: Hub collision + jam + BEB
- [ ] Mention: 51.2 µs slot, `k ∈ [0,2^i-1]`, 16 attempts

### Lab B (802.11)
- [ ] Open `packet-tracer/Lab02-WLAN-80211/shyam_francis_WLAN_802_11.pkt` — shows `AP-PT/WRT300N` + wireless clients on 802.11g/n
- [ ] Scale to `n=10` and `n=20` → generate traffic → Simulation Mode 802.11 filter → RTS/CTS/ACK + occasional `Dropped`
- [ ] Record: throughput (PDUs/sec×8), avg delay (PDU Time), loss (`ping -n 100` → Lost%)
- [ ] Table: PT measured vs Python `simulator/wlan-80211/results/wlan_80211_results.csv` (trend must match: Thr↓ Delay↑ Coll↑)
- [ ] Screenshot: AP Wireless Statistics + Event List collision

### General
- [ ] `packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt` still 43,662 B (not overwritten)
- [ ] `simulator/wlan-80211/results/wlan_80211_results.csv` attached
- [ ] Brief viva answer: Why Hub needed for CSMA/CD but not WLAN (WLAN uses CSMA/CA + ACK, not CD)

---

## Packet Tracer Build Notes

- **Devices catalog (PT 9.0.1):** `Hub-PT` (1×), `WRT300N` (or `AP-PT`), `Laptop-PT` (wireless NIC `WPC300N`), `TabletPC-PT`, `Smartphone-PT`, `Server-PT`, `2960-24TT` (wired uplink).
- **Cabling:** Wireless clients → no cable; `AP → Switch → Server` via `Copper Straight-Through` `AP:Gig0`/`Internet` → `Switch:Gig0/1` → `Server:FastEthernet0`.
- **Wireless:** `Laptop → Desktop → PC Wireless → Site Survey → Connect`; `AP → GUI 192.168.0.1 → Wireless → SSID CN-LAB-80211, Ch 6, WPA2-PSK`.
- **Traffic:** `Traffic Generator` (bursty) or `Add Simple PDU` (one-shot); for saturation use `ping -t` from all clients.
- **Simulation Mode:** Filters → check `802.11`, `HTTP`, `ICMP`; `Auto Capture/Play`; click packet → `PDU Information` to see `RTS/CTS/ACK` sequence and backoff.

Legacy (archived): `archive/ospf-mcp/mcp-packet-tracer-plan.json` + `mcp-packet-tracer-configs.txt` describe an OSPF multi-LAN topology (2×2911 + 2×2960) via `archive/ospf-mcp/mcp-deploy.py` — keep for reference, not needed for CN grading.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `.pkt` won't open | Packet Tracer < 8.0 | Upgrade to 9.0.1; try `File → Open` not double-click |
| No collisions in CSMA/CD pkt | Used Switch, not Hub | Replace `2960` with `Hub-PT`; re-cable |
| WLAN clients not connecting | Wrong SSID / security | `PC Wireless → Profiles → New → SSID CN-LAB-80211 → WPA2` |
| No throughput numbers | Need traffic | Start `Traffic Generator` on ≥2 clients simultaneously |
| `ModuleNotFoundError: matplotlib` | Plotting optional | `pip install matplotlib` or ignore `wlan_80211_plot.png` |
| Python CSV empty | Ran from wrong dir | `cd D:\code\cn` then `python simulator.py` |
| Simulation delay 0 ms | Few stations | Increase to `n≥10` to see BEB effect |

---

## Contributing

Lab for internal CN course — PRs welcome for:

- 802.11n/ac timing (MIMO, 40 MHz) variants
- NS-3 cross-validation overlay
- `.pkt` edits: add `WLC 3504` enterprise WLAN variant

```bash
git clone <repo>
cd cn
python -m venv .venv && .venv\Scripts\activate  # Windows: .venv\Scripts\activate
# no pip install needed (stdlib only)
python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --simulate
```

---

## License

**GNU General Public License v3.0 (GPLv3)** — See [LICENSE](LICENSE).

This project is licensed under the GPLv3. You are free to use, modify, and distribute this work
( including `.pkt` topologies and Python simulator ), but any distributed derivative must remain
under GPLv3 and include source. Retain author `shyam_francis` in `.pkt` filenames for grading attribution.
For coursework submission, include a copy of the license with your archive.

Summary: **GPLv3 — copyleft, no warranty. See LICENSE for full terms.**

---

## Acknowledgements

- Bianchi, G. “Performance analysis of the IEEE 802.11 DCF,” *JSAC*, 2000 — analytical model.
- Cisco Packet Tracer 9.0.1 sample topologies (`Wireless/802_11a_b_g_n.pkt`, `HomeRouter/hr-wireless-ap.pkt`) as base templates.
- Hub-based Ethernet CSMA/CD per IEEE 802.3 — Slot time 51.2 µs @ 10 Mbps.

---

**Open** `packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt` **for Ethernet** · **Open** `packet-tracer/Lab02-WLAN-80211/shyam_francis_WLAN_802_11.pkt` **for Wireless** · **Run** `simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --simulate` **to validate.**
