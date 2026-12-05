# Attack Simulator — Demo Tool

Generates realistic attack traffic on your own network for demonstrating NetSentinel detection.

## Setup on Second Device (Phone/Laptop on same WiFi)

```bash
# Install Python and run:
pip install scapy
python attack_simulator.py --target 192.168.1.5
```

Replace `192.168.1.5` with your laptop's IP (the one running NetSentinel).

## Find Your Laptop's IP

```powershell
# On your laptop (PowerShell):
(Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.IPAddress -like "192.168.*"}).IPAddress
```

## What Gets Detected

| Attack | NetSentinel Alert |
|---|---|
| Port scan | SSH/SMB/RDP probe alerts |
| SSH brute force | SSH Brute-Force alert |
| SMB probe | SMB Remote Service Probe — HIGH |
| RDP probe | RDP Access Probe — MEDIUM |
| Exfiltration | Large outbound transfer — HIGH |

## Run Individual Attacks

```bash
python attack_simulator.py --target 192.168.1.5 --attack portscan
python attack_simulator.py --target 192.168.1.5 --attack ssh_brute
python attack_simulator.py --target 192.168.1.5 --attack smb
python attack_simulator.py --target 192.168.1.5 --attack exfil
```
