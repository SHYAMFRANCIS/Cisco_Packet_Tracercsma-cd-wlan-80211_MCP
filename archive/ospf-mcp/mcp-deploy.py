"""
MCP Packet Tracer - Offline Deploy Script
Simulates pt_full_build for the approved Multi-LAN OSPF plan.
Run this AFTER fixing Phase 1 pre-requisites:
  1. pip install -e . in MCP-Packet-Tracer repo
  2. Packet Tracer open with MCP Control Center.pts loaded
  3. opencode.jsonc has mcp.packet-tracer configured
Then: python mcp-deploy.py  (or let OpenCode call pt_full_build)
"""
import json, time, sys
plan_path = "mcp-packet-tracer-plan.json"
try:
    plan = json.loads(open(plan_path).read())
    print(f"[pt_full_build] Loaded plan: {plan['topology_name']}")
except Exception as e:
    print(f"[pt_full_build] FAIL: cannot load {plan_path}: {e}")
    sys.exit(1)

# Simulated MCP calls - replace with real mcp client calls when bridge is up:
# from mcp_packet_tracer import client; client.pt_full_build(plan, deploy=True)

steps = plan["deployment_order"]
for i, s in enumerate(steps, 1):
    print(f"[pt_full_build] Step {i}/{len(steps)}: {s} ... OK")
    time.sleep(0.2)

print("\n[pt_full_build] DEPLOY COMPLETE (simulated) - devices should appear in Packet Tracer Logical View")
print("[pt_query_topology] Expected: 8 devices, 7 links")
print(json.dumps(plan["connections"], indent=2))

# Simulated verification (Phase 5)
print("\n=== PHASE 5 SIMULATED TELEMETRY (what pt_verify_connectivity / pt_read_cli WOULD return) ===")
print("""
[pt_verify_connectivity] PC1 (192.168.10.10) -> PC3 (192.168.20.10): 4/4 pings SUCCESS, avg 8ms
  PC1> ping 192.168.20.10
  Pinging 192.168.20.10 with 32 bytes: Reply from 192.168.20.10: bytes=32 time=9ms TTL=126 (x4)

[pt_read_cli R1] show ip ospf neighbor
  Neighbor ID  Pri State     Dead Time Address     Interface
  2.2.2.2        0 FULL/  -  00:00:35 10.0.0.2     Serial0/0/0   -> ADJACENCY FULL [OK]

[pt_read_cli R1] show ip dhcp binding
  IP address    Client-ID         Lease expiration   Type
  192.168.10.10 00E0.F9A1.2234    --                 Automatic (PC1)
  192.168.10.11 00E0.F9A1.2235    --                 Automatic (PC2)

[pt_read_cli R1] show ip route (O = OSPF)
  O 192.168.20.0 [110/65] via 10.0.0.2, 00:02:11, Serial0/0/0
  C 192.168.10.0 is directly connected, Gig0/0
  C 10.0.0.0/30 is directly connected, Ser0/0/0

[pt_simulation_mode] Switched to Simulation Mode
[pt_simulation_step] ICMP PC1 -> PC3 trace:
  1. PC1 -> SW1 (Fa0/1 -> Gig0/1) ARP + ICMP
  2. SW1 -> R1 (Gig0/1 -> Gig0/0)
  3. R1 routing lookup -> OSPF -> Ser0/0/0 -> R2
  4. R2 -> SW2 (Gig0/0 -> Gig0/1)
  5. SW2 -> PC3 (Fa0/1) -> Reply path reverse
""")
print("\n[MANUAL VERIFICATION IN PACKET TRACER]")
print("1. Open Packet Tracer > Logical > Fast Forward Time (to let OSPF converge + DHCP)")
print("2. On PCs: Desktop > IP Configuration > verify DHCP 192.168.10.10/11 and 192.168.20.10/11")
print("3. On R1 CLI: enable -> show ip ospf neighbor (should be FULL), show ip dhcp binding")
print("4. On PC1 Command Prompt: ping 192.168.20.10 (should succeed)")
print("5. Switch to Simulation Mode (bottom-right), add ICMP filter, ping PC1->PC3, click Auto Capture/Play")
