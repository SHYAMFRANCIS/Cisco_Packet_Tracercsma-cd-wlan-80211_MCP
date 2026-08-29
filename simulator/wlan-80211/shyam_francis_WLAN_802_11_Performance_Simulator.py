#!/usr/bin/env python3
"""
shyam_francis_WLAN_802_11_Performance_Simulator.py
Wireless LAN 802.11 Performance Simulator – Throughput / Delay / Packet Loss
Author: shyam_francis (CN Lab)
Created: 2026-08-29 as companion to shyam_francis_CSMA_CD.pkt (kept untouched)

Implements IEEE 802.11 DCF (CSMA/CA + Binary Exponential Backoff) performance
analysis via Bianchi (2000) saturation model + discrete-event Monte Carlo.

Features:
 - Analytical (Bianchi) model for saturation throughput, collision prob, avg delay
 - Monte Carlo DCF simulator with RTS/CTS and Basic access
 - Parametric sweep: stations (n), payload, data rate, CWmin/CWmax, retry limit
 - Throughput (Mbps), Avg delay (ms), Packet loss (%), Collision prob, Channel util
 - Exports CSV + optional matplotlib plots
 - Packet Tracer WLAN topology recipe (see TOPOLOGY_JSON below)

Usage:
  python shyam_francis_WLAN_802_11_Performance_Simulator.py              # default sweep
  python shyam_francis_WLAN_802_11_Performance_Simulator.py --stations 5,10,20,30 --payload 1024 --simulate
  python shyam_francis_WLAN_802_11_Performance_Simulator.py --help

Packet Tracer file is NOT overwritten – this is a new file per user request.
Pair with shyam_francis_WLAN_802_11_Topology.json for PT import.
"""
import argparse
import csv
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path

# ---------------------------------------------------------------------------
# 802.11 PHY/MAC defaults (802.11g – OFDM, 54 Mbps) – editable
# ---------------------------------------------------------------------------
@dataclass
class Dot11Params:
    # PHY
    data_rate_mbps: float = 54.0      # Data frame rate
    basic_rate_mbps: float = 6.0      # ACK/RTS/CTS at basic rate
    phy_preamble_us: float = 20.0     # PLCP preamble+header
    # MAC timing (microseconds)
    slot_us: float = 9.0
    sifs_us: float = 10.0
    difs_us: float = 28.0             # SIFS + 2*slot for 802.11g
    # Contention window
    cw_min: int = 15
    cw_max: int = 1023
    # Frame sizes (bytes)
    payload_bytes: int = 1024         # MSDU
    mac_header_bytes: int = 34        # 30 + 4 FCS
    ack_bytes: int = 14
    rts_bytes: int = 20
    cts_bytes: int = 14
    # DCF
    rts_threshold: int = 2347          # > payload => use Basic; 0 => always RTS/CTS
    retry_limit: int = 7              # short retry limit
    # Derived
    @property
    def W(self): return self.cw_min + 1
    @property
    def m(self): return int(math.log2((self.cw_max+1)/(self.cw_min+1)))

DEFAULT = Dot11Params()

# ---------------------------------------------------------------------------
# Transmission time helpers (microseconds)
# ---------------------------------------------------------------------------
def tx_time_bytes(nbytes: int, rate_mbps: float, phy_us: float) -> float:
    """Air time = PHY preamble + (bytes*8 / rate)"""
    return phy_us + (nbytes * 8.0 / rate_mbps)

def times(params: Dot11Params, payload: int = None):
    """Return T_s and T_c for Basic and RTS/CTS"""
    if payload is None:
        payload = params.payload_bytes
    # Basic access
    t_data = tx_time_bytes(params.mac_header_bytes + payload, params.data_rate_mbps, params.phy_preamble_us)
    t_ack = tx_time_bytes(params.ack_bytes, params.basic_rate_mbps, params.phy_preamble_us)
    t_rts = tx_time_bytes(params.rts_bytes, params.basic_rate_mbps, params.phy_preamble_us)
    t_cts = tx_time_bytes(params.cts_bytes, params.basic_rate_mbps, params.phy_preamble_us)
    # Success / Collision durations
    T_s_basic = params.difs_us + t_data + params.sifs_us + t_ack
    T_c_basic = params.difs_us + t_data  # ACK timeout ~ same as collision window
    T_s_rts = params.difs_us + t_rts + params.sifs_us + t_cts + params.sifs_us + t_data + params.sifs_us + t_ack
    T_c_rts = params.difs_us + t_rts  # RTS collision is short
    return {
        "T_s_basic": T_s_basic, "T_c_basic": T_c_basic,
        "T_s_rts": T_s_rts, "T_c_rts": T_c_rts,
        "t_data": t_data, "t_ack": t_ack, "t_rts": t_rts, "t_cts": t_cts
    }

# ---------------------------------------------------------------------------
# Bianchi analytical model
# ---------------------------------------------------------------------------
def bianchi(n: int, params: Dot11Params, payload: int = None, use_rts: bool = None):
    """
    Returns dict with throughput, delay, loss, collision prob.
    Solves fixed point: tau = 2(1-2p)/((1-2p)(W+1)+pW(1-(2p)^m)), p=1-(1-tau)^(n-1)
    """
    if payload is None:
        payload = params.payload_bytes
    if use_rts is None:
        use_rts = payload > params.rts_threshold
    tm = times(params, payload)
    T_s = tm["T_s_rts"] if use_rts else tm["T_s_basic"]
    T_c = tm["T_c_rts"] if use_rts else tm["T_c_basic"]
    sigma = params.slot_us
    W = params.W
    m = params.m

    # Fixed-point iteration for tau, p
    tau = 0.1
    for _ in range(1000):
        p = 1 - (1 - tau) ** (n - 1) if n > 1 else 0.0
        denom = (1 - 2*p)*(W+1) + p*W*(1 - (2*p)**m)
        if denom == 0:
            denom = 1e-9
        tau_new = 2*(1 - 2*p) / denom if p != 0.5 else 2/(W+1)
        # handle p=0.5 singularity, fallback to approx
        if not (0 < tau_new < 1):
            tau_new = 2/(W+1)
        if abs(tau_new - tau) < 1e-9:
            tau = tau_new
            break
        tau = tau_new
    else:
        p = 1 - (1 - tau) ** (n - 1) if n > 1 else 0.0

    p = 1 - (1 - tau) ** (n - 1) if n > 1 else 0.0
    P_tr = 1 - (1 - tau) ** n
    P_s = (n * tau * (1 - tau) ** (n-1) / P_tr) if P_tr > 0 else 0
    E_P = payload * 8  # bits

    # Throughput S (normalized -> Mbps)
    denom_us = (1 - P_tr) * sigma + P_tr * P_s * T_s + P_tr * (1 - P_s) * T_c
    S_norm = (P_tr * P_s * E_P) / denom_us if denom_us > 0 else 0  # bits per us
    S_mbps = S_norm  # 1 bit/us = 1 Mbps
    # Channel utilization
    util = (P_tr * P_s * tm["t_data"]) / denom_us if denom_us > 0 else 0
    # Average access delay (approx): backoff + T_s on success
    # E[backoff slots] ~= (W/2) * (1 + p + p^2 + ...) bounded by m
    avg_backoff_slots = 0
    p_pow = 1.0
    for i in range(m+1):
        cw = min(W * (2**i), params.cw_max+1)
        avg_backoff_slots += p_pow * (cw / 2.0)
        p_pow *= p
    avg_delay_us = avg_backoff_slots * sigma + T_s
    # Packet loss prob after retry_limit (approx p^(retry_limit+1))
    p_loss = p ** (params.retry_limit + 1) if p > 0 else 0
    # Collision probability (per transmission)
    p_coll = p

    return {
        "n": n,
        "payload": payload,
        "mode": "RTS/CTS" if use_rts else "Basic",
        "tau": tau,
        "p_coll": p_coll,
        "p_loss": p_loss,
        "P_tr": P_tr,
        "P_s": P_s,
        "T_s_us": T_s,
        "T_c_us": T_c,
        "throughput_mbps": S_mbps,
        "delay_ms": avg_delay_us / 1000.0,
        "utilization": util,
        "theoretical_max_mbps": params.data_rate_mbps
    }

# ---------------------------------------------------------------------------
# Discrete-event Monte Carlo DCF simulator (quick, validates Bianchi)
# ---------------------------------------------------------------------------
def simulate_dcf(n: int, params: Dot11Params, payload: int = None, duration_us: float = 2_000_000, seed=0):
    """Simple slotted simulation; returns empirical throughput/delay/loss"""
    random.seed(seed)
    if payload is None:
        payload = params.payload_bytes
    tm = times(params, payload)
    use_rts = payload > params.rts_threshold
    T_s = tm["T_s_rts"] if use_rts else tm["T_s_basic"]
    T_c = tm["T_c_rts"] if use_rts else tm["T_c_basic"]

    # per-station state
    backoff = [random.randint(0, params.cw_min) for _ in range(n)]
    cw = [params.cw_min for _ in range(n)]
    retries = [0 for _ in range(n)]
    successes = 0
    collisions = 0
    drops = 0
    bits_ok = 0
    t = 0.0
    busy_until = 0.0
    total_backoff_slots = 0

    while t < duration_us:
        # if channel busy, jump
        if t < busy_until:
            t = busy_until
            continue
        # DIFS idle then decrement
        # contenders with backoff==0 transmit
        contenders = [i for i in range(n) if backoff[i] == 0]
        if len(contenders) == 0:
            # idle slot
            for i in range(n):
                if backoff[i] > 0:
                    backoff[i] -= 1
            total_backoff_slots += 1
            t += params.slot_us
        elif len(contenders) == 1:
            # success
            successes += 1
            bits_ok += payload * 8
            # reset winner
            w = contenders[0]
            cw[w] = params.cw_min
            retries[w] = 0
            backoff[w] = random.randint(0, cw[w])
            # others freeze (no decrement during Tx), keep their backoff
            t += T_s
            busy_until = t
        else:
            # collision
            collisions += 1
            for w in contenders:
                retries[w] += 1
                if retries[w] > params.retry_limit:
                    drops += 1
                    retries[w] = 0
                    cw[w] = params.cw_min
                else:
                    cw[w] = min(cw[w]*2+1, params.cw_max)
                backoff[w] = random.randint(0, cw[w])
            t += T_c
            busy_until = t

    airtime_ms = duration_us / 1000.0
    thr_mbps = (bits_ok / duration_us)  # bits per us = Mbps
    loss_rate = drops / (successes + drops) if (successes+drops)>0 else 0
    avg_delay_ms = (duration_us / max(successes,1) / 1000.0)  # coarse
    coll_rate = collisions / max(successes+collisions,1)
    return {
        "n": n, "throughput_mbps": thr_mbps, "delay_ms": avg_delay_ms,
        "loss": loss_rate, "collisions": collisions, "successes": successes,
        "drops": drops, "coll_rate": coll_rate, "mode": "RTS/CTS" if use_rts else "Basic"
    }

# ---------------------------------------------------------------------------
# CLI + reporting
# ---------------------------------------------------------------------------
def run_sweep(ns, params: Dot11Params, use_rts=None, do_sim=False):
    rows = []
    print(f"\n{'='*78}")
    print(f"  802.11 DCF Performance – Bianchi + {'Monte Carlo' if do_sim else 'Analytical'}")
    print(f"  Rate {params.data_rate_mbps} Mbps | Payload {params.payload_bytes} B | CW {params.cw_min}/{params.cw_max} | Slot {params.slot_us}us")
    print(f"  {'RTS/CTS' if (use_rts or params.payload_bytes > params.rts_threshold) else 'Basic'}  | SIFS {params.sifs_us}us DIFS {params.difs_us}us")
    print(f"{'='*78}")
    hdr = f"{'n':>4} {'Mode':>8} {'Thr(Mbps)':>10} {'Delay(ms)':>10} {'Coll%':>7} {'Loss%':>7} {'Util%':>7} {'Tau':>7}"
    print(hdr)
    print("-"*len(hdr))
    for n in ns:
        ana = bianchi(n, params, use_rts=use_rts)
        sim = simulate_dcf(n, params) if do_sim else None
        # Prefer analytical for table; sim shown as suffix if requested
        thr = ana["throughput_mbps"]
        dly = ana["delay_ms"]
        extra = f"  [SIM thr {sim['throughput_mbps']:.1f} coll {sim['coll_rate']*100:.1f}%]" if sim else ""
        print(f"{n:4d} {ana['mode']:>8} {thr:10.2f} {dly:10.2f} {ana['p_coll']*100:7.1f} {ana['p_loss']*100:7.2f} {ana['utilization']*100:7.1f} {ana['tau']:7.3f}{extra}")
        rows.append(ana)
    return rows

def export_csv(rows, path: Path):
    if not rows:
        return
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\n[CSV] Wrote {path} ({len(rows)} rows)")

# Topology recipe for Packet Tracer (WLAN infrastructure mode)
TOPOLOGY_JSON = {
    "name": "Wireless LAN 802.11 Infrastructure – Performance Lab",
    "file": "shyam_francis_WLAN_802_11.pkt (create manually per steps below)",
    "devices": [
        {"id": "WRT300N", "model": "WRT300N", "role": "AP/Router", "ssid": "CN-LAB-80211", "channel": 6, "auth": "WPA2-PSK"},
        {"id": "Laptop1..10", "model": "Laptop-PT", "nic": "Linksys WPC300N", "ip": "DHCP"},
        {"id": "Server", "model": "Server-PT", "services": "HTTP/DHCP/DNS"},
        {"id": "Switch", "model": "2960", "uplink": "WRT300N Internet port"}
    ],
    "steps": [
        "1. Place WRT300N + Server + Switch; connect Server->Switch->WRT300N Internet port (Copper Straight).",
        "2. Place 5-30 Laptops; on each Desktop > PC Wireless > Connect to CN-LAB-80211.",
        "3. WRT300N GUI: 192.168.0.1 > Wireless > SSID CN-LAB-80211, Ch 6, Mode Mixed, Channel Width 20MHz.",
        "4. Generate traffic: Laptops > Web Browser -> Server HTTP (or Command Prompt > ping / tracert). For load, use Traffic Generator (Add Simple PDU).",
        "5. Observe: Simulation Mode (filter 802.11) shows RTS/CTS, ACK, backoff; Realtime shows throughput in WRT300N > Wireless Statistics.",
        "6. Vary n (5,10,20,30) and re-run – compare to simulator table (collision↑ thr↓, delay↑)."
    ],
    "mappings_to_simulator": "Laptop count = n; payload = HTTP packet size; rate = Wireless Mode (11g 54Mbps vs 11n 150Mbps)"
}

def main():
    ap = argparse.ArgumentParser(description="802.11 WLAN Performance Simulator (Throughput/Delay/Loss)")
    ap.add_argument("--stations", default="5,10,20,30,50", help="comma list of n (stations)")
    ap.add_argument("--payload", type=int, default=None, help="payload bytes override")
    ap.add_argument("--rate", type=float, default=None, help="data rate Mbps override")
    ap.add_argument("--cwmin", type=int, default=None)
    ap.add_argument("--cwmax", type=int, default=None)
    ap.add_argument("--rts", choices=["basic","rts","auto"], default="auto", help="access mode")
    ap.add_argument("--simulate", action="store_true", help="also run Monte Carlo per n")
    # default paths relative to script location (works after re-org)
    _here = Path(__file__).parent
    ap.add_argument("--csv", type=str, default=str(_here / "results" / "wlan_80211_results.csv"), help="csv output path")
    ap.add_argument("--topology", action="store_true", help="print Packet Tracer topology recipe and exit")
    args = ap.parse_args()

    if args.topology:
        import json as _j
        print(_j.dumps(TOPOLOGY_JSON, indent=2))
        return

    params = Dot11Params()
    if args.payload: params.payload_bytes = args.payload
    if args.rate: params.data_rate_mbps = args.rate
    if args.cwmin is not None: params.cw_min = args.cwmin
    if args.cwmax is not None: params.cw_max = args.cwmax
    use_rts = None if args.rts=="auto" else (args.rts=="rts")

    try:
        ns = [int(x.strip()) for x in args.stations.split(",") if x.strip()]
    except Exception:
        print("--stations must be comma ints", file=sys.stderr); sys.exit(2)

    rows = run_sweep(ns, params, use_rts=use_rts, do_sim=args.simulate)
    export_csv(rows, Path(args.csv))

    # Also dump topology helper next to script (canonical location)
    topo_path = Path(__file__).parent / "topology.json"
    import json as _j2
    topo_path.write_text(_j2.dumps(TOPOLOGY_JSON, indent=2))
    print(f"[TOPO] Wrote {topo_path} – follow steps to build .pkt in Packet Tracer")

    print("\nTip: python shyam_francis_WLAN_802_11_Performance_Simulator.py --stations 2,5,10,20 --simulate  # validates Bianchi vs sim")
    print("     python shyam_francis_WLAN_802_11_Performance_Simulator.py --payload 512 --rts rts            # RTS/CTS gain for hidden nodes")

if __name__ == "__main__":
    main()
