"""
NetSentinel Attack Simulator
============================
Generates realistic attack-pattern traffic detectable by NetSentinel.
Run on same machine — uses Scapy to craft packets on the real interface.

Requirements:
    pip install scapy
    Run as Administrator (packet crafting needs elevated privileges)

Usage:
    python attack_simulator.py --target 192.168.1.5
    python attack_simulator.py --target 192.168.1.5 --attack portscan
    python attack_simulator.py --target 192.168.1.5 --attack ssh_brute
    python attack_simulator.py --target 192.168.1.5 --attack all
"""

import argparse
import time
import sys

def log(msg: str):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")


def check_scapy():
    try:
        from scapy.all import IP, TCP, UDP, send, sr1, conf
        return True
    except ImportError:
        print("ERROR: scapy not installed. Run: pip install scapy")
        sys.exit(1)


# ── Attack 1: SYN Port Scan ───────────────────────────────────────────────────
def port_scan(target: str):
    """
    Sends real SYN packets to sensitive ports using Scapy.
    These appear on the network interface and Scapy captures them.
    """
    from scapy.all import IP, TCP, send, conf
    conf.verb = 0

    sensitive_ports = [22, 23, 445, 3389, 1433, 3306, 8080, 8443, 139, 135]

    log(f"SYN port scan on {target} — {len(sensitive_ports)} ports...")
    for port in sensitive_ports:
        pkt = IP(dst=target) / TCP(dport=port, flags="S")
        send(pkt, verbose=False)
        log(f"  SYN → {target}:{port}")
        time.sleep(0.1)

    log(f"Port scan done. NetSentinel should see TCP SYN packets to sensitive ports.")


# ── Attack 2: SSH Brute Force ─────────────────────────────────────────────────
def ssh_brute_force(target: str, attempts: int = 30):
    """
    Sends rapid SYN packets to port 22 — classic SSH brute force pattern.
    High packet count to port 22 from same source.
    """
    from scapy.all import IP, TCP, send, conf
    conf.verb = 0

    log(f"SSH brute force simulation — {attempts} SYN packets to {target}:22...")
    for i in range(attempts):
        pkt = IP(dst=target) / TCP(dport=22, flags="S", sport=10000 + i)
        send(pkt, verbose=False)
        if (i + 1) % 10 == 0:
            log(f"  {i+1}/{attempts} packets sent")
        time.sleep(0.05)

    log("SSH brute force done. Rule: SSH Brute-Force / Probe should trigger.")


# ── Attack 3: SMB EternalBlue-style Probe ────────────────────────────────────
def smb_probe(target: str, attempts: int = 15):
    """
    Sends SYN packets to SMB port 445 — EternalBlue reconnaissance pattern.
    """
    from scapy.all import IP, TCP, send, conf
    conf.verb = 0

    log(f"SMB probe on {target}:445 ({attempts} packets)...")
    for i in range(attempts):
        pkt = IP(dst=target) / TCP(dport=445, flags="S", sport=20000 + i)
        send(pkt, verbose=False)
        log(f"  SMB SYN {i+1}/{attempts}")
        time.sleep(0.1)

    log("SMB probe done. Rule: SMB Remote Service Probe — HIGH should trigger.")


# ── Attack 4: RDP Probe ───────────────────────────────────────────────────────
def rdp_probe(target: str, attempts: int = 10):
    """Sends SYN packets to RDP port 3389."""
    from scapy.all import IP, TCP, send, conf
    conf.verb = 0

    log(f"RDP probe on {target}:3389 ({attempts} packets)...")
    for i in range(attempts):
        pkt = IP(dst=target) / TCP(dport=3389, flags="S", sport=30000 + i)
        send(pkt, verbose=False)
        log(f"  RDP SYN {i+1}/{attempts}")
        time.sleep(0.1)

    log("RDP probe done. Rule: RDP Remote Desktop Access Probe — MEDIUM.")


# ── Attack 5: Large Data Transfer (Exfiltration) ─────────────────────────────
def exfil_simulation(target: str):
    """
    Sends many large packets to simulate data exfiltration.
    High src_bytes to external-looking destination.
    """
    from scapy.all import IP, TCP, Raw, send, conf
    conf.verb = 0

    log(f"Exfiltration simulation — sending large packets to {target}:8443...")

    # Send 200 large packets — simulates bulk data transfer
    payload = b"X" * 1400  # Max TCP segment size
    for i in range(200):
        pkt = IP(dst=target) / TCP(dport=8443, flags="PA", sport=40000) / Raw(load=payload)
        send(pkt, verbose=False)
        if (i + 1) % 50 == 0:
            log(f"  {(i+1) * 1400 // 1024} KB sent")
        time.sleep(0.01)

    log("Exfiltration simulation done. High src_bytes pattern sent.")


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    check_scapy()

    parser = argparse.ArgumentParser(
        description="NetSentinel Attack Simulator — your own network only."
    )
    parser.add_argument("--target", required=True, help="Target IP (e.g. 192.168.1.5)")
    parser.add_argument(
        "--attack",
        choices=["portscan", "ssh_brute", "smb", "rdp", "exfil", "all"],
        default="all"
    )
    parser.add_argument("--delay", type=float, default=1.5)
    args = parser.parse_args()

    print("=" * 55)
    print("  NetSentinel Attack Simulator")
    print(f"  Target : {args.target}")
    print(f"  Mode   : {args.attack}")
    print("  Demo use on your own network only")
    print("=" * 55)
    print()

    attacks = {
        "portscan":  lambda: port_scan(args.target),
        "ssh_brute": lambda: ssh_brute_force(args.target),
        "smb":       lambda: smb_probe(args.target),
        "rdp":       lambda: rdp_probe(args.target),
        "exfil":     lambda: exfil_simulation(args.target),
    }

    if args.attack == "all":
        for name in ["portscan", "ssh_brute", "smb", "rdp", "exfil"]:
            print(f"\n--- {name.upper()} ---")
            attacks[name]()
            print(f"Waiting {args.delay}s...")
            time.sleep(args.delay)
    else:
        attacks[args.attack]()

    print()
    print("=" * 55)
    print("  Done. Check NetSentinel Alerts page.")
    print("=" * 55)


if __name__ == "__main__":
    main()
