# AGENTS.md — CN Performance Simulators

> Packet Tracer + Python repo. Every line below is a mistake an agent actually made here.

## Repo Map

- `packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt` — Hub bus, CSMA/CD. **Keep `shyam_francis_` prefix (grading).**
- `packet-tracer/Lab02-WLAN-80211/shyam_francis_WLAN_802_11.pkt` — Primary WLAN (802.11g/n, 52 KB, clone of `802_11a_b_g_n.pkt`). Bonus `*HomeRouter_Template.pkt` in same dir.
- `simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py` — Bianchi + Monte Carlo, stdlib only. Writes to `simulator/wlan-80211/results/wlan_80211_results.csv` and `topology.json` **relative to itself** (`Path(__file__).parent`).
- `docs/WLAN_80211_LAB_GUIDE.md` — Condensed PT lab steps. `README.md` is the full spec.
- `archive/ospf-mcp/` — Legacy OSPF lab, ignore for CN grading.
- `.gitignore` ignores `__pycache__/`, `*.pka`, `wlan_80211_plot.png`. No `package.json`/`requirements.txt` — no install.

## Git Boundary (Critical)

- **Repo root is `D:\code\cn`**, not `D:\code`. `D:\code` has no commits and is **not** the remote. Always `git -C D:\code\cn …`.
- Remote: `https://github.com/SHYAMFRANCIS/Cisco_Packet_Tracercsma-cd-wlan-80211_MCP.git`, branch `main`. Already pushed as `582fab1`.
- Config: `user.name=SHYAM FRANCIS`, `user.email=samfrancis212006@gmail.com`. Do not change.

## Commands (Copy-Paste)

```bash
# WLAN simulator — default sweep (writes to simulator/wlan-80211/results/)
python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py
python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --stations 5,10,20,30 --simulate
python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --stations 5,10,20 --rts rts
python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --topology

# Packet Tracer — open, don't generate
# D:\Cisco Packet Tracer 9.0.1\bin\PacketTracer.exe
# File → Open → packet-tracer/Lab01-CSMA-CD/shyam_francis_CSMA_CD.pkt
# File → Open → packet-tracer/Lab02-WLAN-80211/shyam_francis_WLAN_802_11.pkt
```

- Single verification: `python simulator/wlan-80211/shyam_francis_WLAN_802_11_Performance_Simulator.py --stations 5,10 --simulate` — check `[CSV] Wrote .../results/wlan_80211_results.csv`.

## Gotchas — You Will Guess Wrong

- **`.pkt` is encrypted binary**, not ZIP. `Expand-Archive` / `zipfile.ZipFile` fails with `BadZipFile`. To inspect, open in Packet Tracer GUI only.
- **Lab01 must use `Hub-PT`**, not `2960` Switch. Switch hides collisions; no CD/jam will appear.
- **Lab02 scaling:** vary `n` by cloning `Laptop-PT` in PT GUI. No file edit.
- **`--csv` defaults to `simulator/wlan-80211/results/` via `Path(__file__).parent`**. Running from `cn/` with old `wlan_80211_results.csv` in cwd creates stray files in repo root — delete `cn/wlan_80211_results.csv` and `cn/topology.json` if they appear.
- **No deps to install.** `matplotlib` optional only for `wlan_80211_plot.png`. Do not `pip install` for default run.
- **No build/test/lint/typecheck/CI** in this repo. No `opencode.json`, no workflows. Don't invent them.
- **License is GPLv3** (`LICENSE` 35 KB, badge `GPLv3-blue` in `README.md:8`), not MIT. Keep `LICENSE` at repo root.
- **`archive/ospf-mcp/mcp-deploy.py` is legacy** — an offline `pt_full_build` emulator for an OSPF lab, not used for CN.

## What Not to Do

- Don't run `git` at `D:\code` — use `D:\code\cn`.
- Don't overwrite/move `shyam_francis_CSMA_CD.pkt` or rename away `shyam_francis_` prefix.
- Don't create `cn/wlan_80211_results.csv` or `cn/topology.json` in repo root — correct locations are under `simulator/wlan-80211/`.
- Don't try to unzip or programmatically edit `.pkt` files.
- Don't add `package.json` deps, Docker, or CI unless asked.

## References

- Full docs: `README.md` (TOC → Lab A/B, Architecture, Results, Troubleshooting)
- Per-lab: `packet-tracer/Lab*/README.md`, `simulator/wlan-80211/README.md`
opencode -s ses_fb1983dfdffeAtt42hCN6JrV28
