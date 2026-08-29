# WLAN 802.11 Analytical Simulator

Python Bianchi (2000) + Monte Carlo DCF — validates Packet Tracer measurements.

## Run

```bash
cd simulator/wlan-80211
python shyam_francis_WLAN_802_11_Performance_Simulator.py --simulate
python shyam_francis_WLAN_802_11_Performance_Simulator.py --stations 5,10,20,30 --payload 1024 --rts rts
python shyam_francis_WLAN_802_11_Performance_Simulator.py --topology  # prints PT build recipe
```

## Outputs

- Console table (Thr/Delay/Coll%/Loss%/Util%)
- `results/wlan_80211_results.csv` (11 columns)
- `topology.json` (PT mapping: n ↔ laptop count, rate ↔ Network Mode)
