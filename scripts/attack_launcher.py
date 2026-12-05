"""
NetSentinel Attack Launcher
============================
A simple web UI that runs on your laptop.
Open it from ANY device on the same WiFi — phone, tablet, etc.
Click buttons to launch attacks that NetSentinel will detect.

Run:
    python attack_launcher.py

Then open on any device:
    http://192.168.1.5:9999
"""

import threading
import time
import socket
import random
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
import json

TARGET_IP = "192.168.1.5"


# ── Attack functions ──────────────────────────────────────────────────────────

def do_port_scan(target):
    ports = [22, 23, 445, 3389, 1433, 3306, 8080, 135, 139]
    results = []
    run_id = random.randint(1000, 9999)
    for port in ports:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            r = s.connect_ex((target, port))
            status = "open" if r == 0 else "closed"
            results.append(f"[{run_id}] Port {port}: {status}")
            s.close()
            time.sleep(0.05)
        except Exception as e:
            results.append(f"[{run_id}] Port {port}: error")
    return results


def do_ssh_brute(target, attempts=25):
    results = []
    run_id = random.randint(1000, 9999)
    for i in range(attempts):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            s.connect_ex((target, 22))
            s.close()
            results.append(f"[{run_id}] Attempt {i+1}: sent")
        except Exception:
            results.append(f"[{run_id}] Attempt {i+1}: error")
        time.sleep(0.1)
    return results


def do_smb_probe(target, attempts=15):
    results = []
    run_id = random.randint(1000, 9999)
    for i in range(attempts):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            s.connect_ex((target, 445))
            s.close()
            results.append(f"[{run_id}] SMB probe {i+1}: sent")
        except Exception:
            results.append(f"[{run_id}] SMB probe {i+1}: error")
        time.sleep(0.1)
    return results


def do_rdp_probe(target, attempts=10):
    results = []
    run_id = random.randint(1000, 9999)
    for i in range(attempts):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            s.connect_ex((target, 3389))
            s.close()
            results.append(f"[{run_id}] RDP probe {i+1}: sent")
        except Exception:
            results.append(f"[{run_id}] RDP probe {i+1}: error")
        time.sleep(0.1)
    return results


def do_exfil(target):
    results = []
    run_id = random.randint(1000, 9999)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(3)
        s.connect_ex((target, 8080))
        data = b"X" * 65536
        for i in range(20):
            s.send(data)
            results.append(f"[{run_id}] Sent {(i+1)*64}KB")
            time.sleep(0.05)
        s.close()
    except Exception as e:
        results.append(f"[{run_id}] Transfer ended: {str(e)}")
    return results


def do_all(target):
    results = []
    results.append("=== PORT SCAN ===")
    results.extend(do_port_scan(target))
    time.sleep(1)
    results.append("=== SSH BRUTE FORCE ===")
    results.extend(do_ssh_brute(target, 20))
    time.sleep(1)
    results.append("=== SMB PROBE ===")
    results.extend(do_smb_probe(target, 10))
    time.sleep(1)
    results.append("=== RDP PROBE ===")
    results.extend(do_rdp_probe(target, 8))
    return results


# ── HTML Page ──────────────────────────────────────────────────────────────────

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Attack Launcher</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #0a0f1a;
    color: #e2e8f0;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    padding: 20px;
    min-height: 100vh;
  }
  .header { border-bottom: 1px solid #1e293b; padding-bottom: 16px; margin-bottom: 24px; }
  .header h1 { font-size: 18px; font-weight: 600; color: #f1f5f9; }
  .header p { font-size: 13px; color: #64748b; margin-top: 4px; }
  .target-box {
    background: #0f172a; border: 1px solid #1e293b;
    border-radius: 8px; padding: 12px 16px; margin-bottom: 24px;
    font-size: 13px; color: #94a3b8;
  }
  .target-box span { color: #38bdf8; font-family: monospace; font-weight: 600; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }
  @media (max-width: 480px) { .grid { grid-template-columns: 1fr; } }
  .attack-btn {
    background: #0f172a; border: 1px solid #1e293b; border-radius: 10px;
    padding: 20px 16px; cursor: pointer; text-align: left;
    transition: border-color 0.15s, background 0.15s; width: 100%;
  }
  .attack-btn:hover { background: #1e293b; border-color: #334155; }
  .attack-btn:active { background: #334155; }
  .attack-btn.loading { opacity: 0.6; cursor: not-allowed; }
  .btn-icon { font-size: 22px; margin-bottom: 8px; display: block; }
  .btn-title { font-size: 14px; font-weight: 600; color: #f1f5f9; margin-bottom: 4px; }
  .btn-desc { font-size: 12px; color: #64748b; line-height: 1.4; }
  .btn-badge {
    display: inline-block; font-size: 10px; font-weight: 600;
    padding: 2px 8px; border-radius: 4px; margin-top: 8px;
    text-transform: uppercase; letter-spacing: 0.05em;
  }
  .badge-critical { background: #450a0a; color: #f87171; border: 1px solid #7f1d1d; }
  .badge-high     { background: #431407; color: #fb923c; border: 1px solid #7c2d12; }
  .badge-medium   { background: #422006; color: #fbbf24; border: 1px solid #78350f; }
  .btn-all {
    width: 100%; background: #0f172a; border: 1px solid #334155;
    border-radius: 10px; padding: 16px; cursor: pointer;
    color: #94a3b8; font-size: 13px; font-weight: 500; transition: all 0.15s;
  }
  .btn-all:hover { background: #1e293b; color: #f1f5f9; }
  .log-box {
    background: #0f172a; border: 1px solid #1e293b; border-radius: 8px;
    padding: 14px; margin-top: 20px; min-height: 120px; max-height: 300px;
    overflow-y: auto; font-family: monospace; font-size: 12px;
    color: #94a3b8; line-height: 1.6; display: none;
  }
  .log-box.visible { display: block; }
  .log-line { padding: 1px 0; }
  .log-line.ok   { color: #4ade80; }
  .log-line.info { color: #94a3b8; }
  .log-line.head { color: #38bdf8; font-weight: 600; margin-top: 6px; }
  .status-bar {
    display: flex; align-items: center; gap: 8px;
    font-size: 12px; color: #64748b; margin-top: 16px;
  }
  .dot { width: 7px; height: 7px; border-radius: 50%; background: #22c55e; }
  .dot.busy { background: #f59e0b; animation: pulse 1s infinite; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }
</style>
</head>
<body>

<div class="header">
  <h1>Attack Launcher</h1>
  <p>Select an attack — NetSentinel will detect it on the dashboard</p>
</div>

<div class="target-box">
  Target: <span id="target-ip">loading...</span>
</div>

<div class="grid">

  <button class="attack-btn" onclick="launch('portscan')">
    <span class="btn-icon">&#128270;</span>
    <div class="btn-title">Port Scan</div>
    <div class="btn-desc">Scans SSH, SMB, RDP, SQL ports</div>
    <span class="btn-badge badge-medium">Medium</span>
  </button>

  <button class="attack-btn" onclick="launch('ssh_brute')">
    <span class="btn-icon">&#128272;</span>
    <div class="btn-title">SSH Brute Force</div>
    <div class="btn-desc">Rapid connections to port 22</div>
    <span class="btn-badge badge-high">High</span>
  </button>

  <button class="attack-btn" onclick="launch('smb')">
    <span class="btn-icon">&#9888;</span>
    <div class="btn-title">SMB Probe</div>
    <div class="btn-desc">EternalBlue-style port 445 probe</div>
    <span class="btn-badge badge-critical">Critical</span>
  </button>

  <button class="attack-btn" onclick="launch('rdp')">
    <span class="btn-icon">&#128187;</span>
    <div class="btn-title">RDP Probe</div>
    <div class="btn-desc">Remote Desktop port 3389 scan</div>
    <span class="btn-badge badge-medium">Medium</span>
  </button>

</div>

<button class="btn-all" onclick="launch('all')">
  Run All Attacks in Sequence
</button>

<div class="log-box" id="log"></div>

<div class="status-bar">
  <div class="dot" id="dot"></div>
  <span id="status-text">Ready</span>
</div>

<script>
  let busy = false;
  fetch('/target').then(r => r.json()).then(d => {
    document.getElementById('target-ip').textContent = d.ip;
  });

  function launch(attack) {
    if (busy) return;
    busy = true;
    const dot = document.getElementById('dot');
    const status = document.getElementById('status-text');
    const log = document.getElementById('log');
    const btns = document.querySelectorAll('.attack-btn, .btn-all');
    btns.forEach(b => b.classList.add('loading'));
    dot.classList.add('busy');
    status.textContent = 'Running ' + attack + '...';
    log.innerHTML = '';
    log.classList.add('visible');
    addLog('Launching: ' + attack.toUpperCase(), 'head');

    fetch('/attack?type=' + attack)
      .then(r => r.json())
      .then(data => {
        data.results.forEach(line => {
          const cls = line.startsWith('===') ? 'head' : line.includes('error') ? 'info' : 'ok';
          addLog(line, cls);
        });
        addLog('Done — check NetSentinel Alerts page', 'head');
        status.textContent = 'Complete — check dashboard';
        dot.classList.remove('busy');
        btns.forEach(b => b.classList.remove('loading'));
        busy = false;
      })
      .catch(err => {
        addLog('Error: ' + err.message, 'info');
        status.textContent = 'Error';
        dot.classList.remove('busy');
        btns.forEach(b => b.classList.remove('loading'));
        busy = false;
      });
  }

  function addLog(text, cls) {
    const log = document.getElementById('log');
    const div = document.createElement('div');
    div.className = 'log-line ' + cls;
    div.textContent = '[' + new Date().toLocaleTimeString() + '] ' + text;
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
  }
</script>
</body>
</html>"""


# ── HTTP Handler ──────────────────────────────────────────────────────────────

class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        pass

    def send_json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def send_html(self, html):
        body = html.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            if self.path == "/" or self.path == "/index.html":
                self.send_html(HTML)

            elif self.path == "/target":
                self.send_json({"ip": TARGET_IP})

            elif self.path.startswith("/attack"):
                attack_type = "all"
                if "type=" in self.path:
                    attack_type = self.path.split("type=")[1].split("&")[0]

                print(f"[{time.strftime('%H:%M:%S')}] Running: {attack_type} on {TARGET_IP}")

                if attack_type == "portscan":
                    results = do_port_scan(TARGET_IP)
                elif attack_type == "ssh_brute":
                    results = do_ssh_brute(TARGET_IP)
                elif attack_type == "smb":
                    results = do_smb_probe(TARGET_IP)
                elif attack_type == "rdp":
                    results = do_rdp_probe(TARGET_IP)
                elif attack_type == "exfil":
                    results = do_exfil(TARGET_IP)
                elif attack_type == "all":
                    results = do_all(TARGET_IP)
                else:
                    results = ["Unknown attack type"]

                self.send_json({"results": results, "attack": attack_type})
            else:
                self.send_response(404)
                self.end_headers()
        except Exception:
            pass


# ── Entry point ───────────────────────────────────────────────────────────────

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


if __name__ == "__main__":
    TARGET_IP = get_local_ip()
    PORT = 9999

    server = HTTPServer(("0.0.0.0", PORT), Handler)

    print("=" * 50)
    print("  NetSentinel Attack Launcher")
    print(f"  Target : {TARGET_IP}")
    print()
    print(f"  Open on any device (same WiFi):")
    print(f"  http://{TARGET_IP}:{PORT}")
    print()
    print("  Ctrl+C to stop")
    print("=" * 50)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
