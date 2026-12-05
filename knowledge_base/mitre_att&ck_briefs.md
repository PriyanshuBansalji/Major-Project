# NetSentinel Cybersecurity Knowledge Base & MITRE ATT&CK Briefs

---

## T1046: Network Service Discovery & Port Scanning
**Tactics:** Discovery
**Platforms:** Linux, macOS, Windows
**Description:** Adversaries may attempt to get a listing of services running on remote hosts, including port scans and banner grabbing. Common tools include Nmap, Masscan, and custom TCP SYN scanners.
**Indicators:** High volume of TCP SYN packets sent to disparate ports with no subsequent handshake completion (S0 state), or rapid sequential connection attempts across common administration ports (SSH 22, RDP 3389, SMB 445).
**Mitigation & Verification:** Inspect firewall state tables, filter external access, verify if vulnerability scanning is authorized, and enable host-based connection rate limiting.

---

## T1210: Exploitation of Remote Services (EternalBlue / SMB MS17-010)
**Tactics:** Lateral Movement
**Platforms:** Windows
**Description:** Adversaries may exploit remote services to gain unauthorized access or execute remote code without credentials. A notable example is MS17-010 (EternalBlue) targeting SMBv1 protocol flaws.
**Indicators:** Suricata Alert SID 2024217, unusual SMB transaction requests, buffer overflow attempts on port 445, followed by sudden creation of administrative named pipes or system-level processes.
**Mitigation & Verification:** Disable SMBv1, apply MS17-010 security updates, segment sensitive network zones, and restrict port 445 communication across internal subnets.

---

## T1110: Brute Force & Credential Guessing (SSH / RDP)
**Tactics:** Credential Access
**Platforms:** Linux, Windows, Cloud
**Description:** Adversaries may systematically attempt numerous passwords against exposed authentication interfaces such as SSH (Port 22) or RDP (Port 3389).
**Indicators:** Repeated failed login attempts from external IPs, multiple connection resets (RST), authentication log anomalies (Event ID 4625 on Windows, Failed password in auth.log on Linux).
**Mitigation & Verification:** Implement MFA, enforce account lockout thresholds, use fail2ban, and restrict administrative access behind a VPN.

---

## T1048: Exfiltration Over Alternative Protocol / High Volume Egress
**Tactics:** Exfiltration
**Platforms:** Linux, macOS, Windows
**Description:** Adversaries steal data by transferring it through unmonitored outbound channels such as high-volume TLS sessions or raw TCP sockets.
**Indicators:** Extreme asymmetry in flow byte transfer (source bytes in megabytes with minimal destination bytes), sustained high upload bitrates, or unapproved destination endpoints.
**Mitigation & Verification:** Correlate endpoint process network sockets with file access logs, inspect DLP alerts, enforce strict egress firewall policies.

---

## T1499: Endpoint Denial of Service (SYN Flood & Connection Exhaustion)
**Tactics:** Impact
**Platforms:** All
**Description:** Adversaries target critical network interfaces with high-rate packet bursts to exhaust system socket buffers or firewall state tables.
**Indicators:** Abrupt spikes in SYN packets without ACK completion, high packets-per-second with minimal duration, service latency spikes.
**Mitigation & Verification:** Enable SYN cookies on OS kernels, configure DDoS protection, rate-limit ingress SYN rates at border routers.

---

## T1059: Command and Scripting Interpreter
**Tactics:** Execution
**Platforms:** Windows, Linux, macOS
**Description:** Adversaries abuse command interpreters like PowerShell, Bash, Python, or cmd.exe to execute malicious commands or scripts. This is one of the most common attack techniques.
**Indicators:** Unusual PowerShell execution with encoded commands (-EncodedCommand), spawning of cmd.exe from unexpected parent processes, script execution from temp directories.
**Mitigation & Verification:** Enable PowerShell logging, use AppLocker or WDAC to restrict script execution, monitor for base64-encoded command-line arguments.

---

## T1055: Process Injection
**Tactics:** Defense Evasion, Privilege Escalation
**Platforms:** Windows, Linux
**Description:** Adversaries inject malicious code into legitimate running processes to evade detection and gain elevated privileges. Common techniques include DLL injection and process hollowing.
**Indicators:** Unusual memory allocation in legitimate processes, suspicious CreateRemoteThread calls, processes with unexpected network connections.
**Mitigation & Verification:** Use endpoint detection tools, monitor for unusual process behavior, implement application whitelisting.

---

## T1021: Remote Services (RDP, SSH, SMB Lateral Movement)
**Tactics:** Lateral Movement
**Platforms:** Windows, Linux
**Description:** Adversaries use legitimate remote access services like RDP, SSH, or SMB to move laterally through a network after gaining initial access.
**Indicators:** RDP connections from unusual source IPs (port 3389), SSH logins at odd hours, SMB file share access from new hosts, multiple authentication attempts across different systems.
**Mitigation & Verification:** Restrict RDP and SSH access, enable network-level authentication, monitor authentication logs for lateral movement patterns.

---

## T1078: Valid Accounts (Credential Theft & Reuse)
**Tactics:** Initial Access, Persistence, Privilege Escalation
**Platforms:** All
**Description:** Adversaries use stolen or compromised credentials to gain access. This includes using credentials from phishing, data breaches, or credential dumping tools like Mimikatz.
**Indicators:** Logins from unusual geographic locations, off-hours authentication, login with valid credentials followed by unusual activity, multiple failed logins then success.
**Mitigation & Verification:** Enable MFA everywhere, monitor for impossible travel, review privileged account usage, audit credential access logs.

---

## T1190: Exploit Public-Facing Application
**Tactics:** Initial Access
**Platforms:** All
**Description:** Adversaries exploit vulnerabilities in internet-facing applications like web servers, VPNs, or databases to gain initial access. Common examples include SQL injection and buffer overflows.
**Indicators:** Unusual HTTP request patterns, SQL keywords in URL parameters, error responses indicating application crashes, unexpected outbound connections from web servers.
**Mitigation & Verification:** Keep applications patched, use WAF (Web Application Firewall), perform regular vulnerability scanning, monitor application logs.

---

## T1566: Phishing (Email & Spear Phishing)
**Tactics:** Initial Access
**Platforms:** All
**Description:** Adversaries send deceptive emails to trick users into clicking malicious links, opening malware attachments, or providing credentials. Spear phishing targets specific individuals.
**Indicators:** Emails from spoofed domains, suspicious attachments (.exe, .doc with macros), links to lookalike domains, unusual email sending patterns.
**Mitigation & Verification:** Deploy email security gateway, enable DMARC/SPF/DKIM, train users on phishing awareness, sandbox email attachments.

---

## T1486: Data Encrypted for Impact (Ransomware)
**Tactics:** Impact
**Platforms:** Windows, Linux, macOS
**Description:** Adversaries encrypt victim files and demand ransom payment for decryption keys. Modern ransomware also exfiltrates data before encryption (double extortion).
**Indicators:** Rapid file modification across network shares, creation of ransom note files (README.txt, DECRYPT.txt), unusual CPU/disk activity, SMB traffic to file shares at high speed.
**Mitigation & Verification:** Maintain offline backups, monitor file system activity for mass encryption, restrict SMB access, deploy endpoint detection and response (EDR).

---

## T1562: Impair Defenses (Disabling Security Tools)
**Tactics:** Defense Evasion
**Platforms:** Windows, Linux
**Description:** Adversaries attempt to disable or tamper with security tools including antivirus, firewalls, logging, and monitoring systems to avoid detection.
**Indicators:** Security service stopped unexpectedly, firewall rules modified, audit logging disabled, antivirus processes terminated.
**Mitigation & Verification:** Monitor security tool health, alert on service stops, use tamper protection in endpoint security solutions.

---

## T1071: Application Layer Protocol (C2 Communication)
**Tactics:** Command and Control
**Platforms:** All
**Description:** Adversaries use standard application layer protocols like HTTP, HTTPS, DNS, or SMTP for Command and Control (C2) communication to blend in with normal traffic.
**Indicators:** Unusual DNS query patterns (high volume, long domain names for DNS tunneling), HTTP POST requests to unusual endpoints, beaconing behavior (regular interval connections).
**Mitigation & Verification:** Monitor DNS query volumes and lengths, inspect HTTP traffic for anomalous patterns, use network detection tools to identify beaconing.

---

## T1082: System Information Discovery
**Tactics:** Discovery
**Platforms:** All
**Description:** Adversaries gather information about the operating system, hardware, and configuration of compromised systems to plan further attacks.
**Indicators:** Execution of system commands (systeminfo, uname, ipconfig, hostname), WMI queries for system information, registry enumeration.
**Mitigation & Verification:** Monitor for unusual system enumeration commands, alert on bulk WMI queries, audit command-line logging.

---

## T1003: OS Credential Dumping (Mimikatz / LSASS)
**Tactics:** Credential Access
**Platforms:** Windows, Linux
**Description:** Adversaries attempt to dump credentials from operating system memory or storage. On Windows, tools like Mimikatz access LSASS memory to extract plaintext passwords and hashes.
**Indicators:** Access to LSASS process memory, volume shadow copy deletion, unusual access to SAM/NTDS files, Mimikatz strings in process memory.
**Mitigation & Verification:** Enable Credential Guard on Windows, restrict access to LSASS, monitor for suspicious LSASS access, use Protected Users security group.

---

## DOS vs DDoS Attacks
**DoS (Denial of Service):** A single attacker overwhelms a target system with traffic or requests, making it unavailable to legitimate users. Example: SYN flood from one machine.
**DDoS (Distributed Denial of Service):** Multiple compromised machines (botnet) simultaneously attack a target, making it much harder to block. Example: Mirai botnet attacking DNS servers.
**Key Difference:** DoS = one source, DDoS = many sources (botnet).
**Detection Indicators:** Sudden traffic spike, high SYN packet rate, service unavailability, source IP diversity (DDoS), single source IP (DoS).
**Mitigation:** Rate limiting, SYN cookies, upstream scrubbing centers, CDN protection (Cloudflare, AWS Shield).

---

## XSS (Cross-Site Scripting)
**Type:** Web Application Attack
**Tactics:** Initial Access, Credential Access
**Description:** Attackers inject malicious JavaScript into web pages viewed by other users. When victims visit the page, the script executes in their browser, potentially stealing cookies, session tokens, or redirecting to phishing pages.
**Types:** Stored XSS (saved in database), Reflected XSS (in URL), DOM-based XSS (client-side).
**Indicators:** Unusual script tags in HTTP requests, encoded JavaScript in URL parameters, unexpected cookie access patterns.
**Mitigation:** Input validation, Content Security Policy (CSP) headers, output encoding, use modern frameworks that auto-escape output.
**Note:** XSS is primarily a web application vulnerability — network IDS tools like Suricata can detect some patterns but WAF provides better coverage.

---

## SQL Injection
**Type:** Web Application Attack
**Tactics:** Initial Access, Data Exfiltration
**Description:** Attackers insert malicious SQL code into input fields to manipulate database queries. Can lead to unauthorized data access, authentication bypass, or complete database compromise.
**Indicators:** SQL keywords in HTTP requests (SELECT, UNION, DROP, INSERT), unusual error responses from web applications, abnormal database query volumes.
**Mitigation:** Use parameterized queries/prepared statements, input validation, WAF deployment, least privilege database accounts.

---

## Man-in-the-Middle (MitM) Attack
**Tactics:** Credential Access, Collection
**Platforms:** Network-level
**Description:** Attacker secretly intercepts and potentially alters communications between two parties. Common on unsecured networks. Techniques include ARP poisoning, SSL stripping.
**Indicators:** Duplicate ARP entries, unexpected SSL certificate changes, traffic routing anomalies, unusual network gateway entries.
**Mitigation:** Use encrypted protocols (HTTPS, SSH), implement certificate pinning, enable HSTS, use network monitoring for ARP anomalies.
    