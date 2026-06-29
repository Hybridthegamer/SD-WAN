# First Rivers Hospital — Hybrid SD-WAN Simulation

**Final Year Project** | Department of Computer Science | 2025

Implements and simulates the Hybrid Software-Defined Wide Area Network (SD-WAN)
architecture designed for **First Rivers Hospital, Port Harcourt, Rivers State, Nigeria**.

The system combines three ISP links — **MTN**, **Airtel**, and **SpectraNet** —
under a single software-defined controller with dynamic path selection, application-
aware routing, seamless failover, and QoS prioritisation (Cisco PPDIOO methodology,
Chapter 3).

---

## System Requirements

| Component | Minimum |
|-----------|---------|
| OS | Windows 10 / macOS 12 / Ubuntu 20.04 |
| Python | 3.9 or newer |
| RAM | 512 MB |
| Disk | 50 MB |
| Browser | Chrome, Firefox, Edge (for dashboard) |
| Network | None required — fully offline simulation |

---

## Quick Setup (5 minutes)

### 1. Install Python
Check you have Python 3.9+:
```bash
python --version       # Windows
python3 --version      # Mac / Linux
```
Download from https://python.org/downloads if needed.

### 2. Install dependencies
```bash
cd SD-WAN
pip install -r requirements.txt
```
*(On some systems use `pip3` instead of `pip`)*

### 3. Start the live dashboard
```bash
python run.py          # Windows
python3 run.py         # Mac / Linux
```
Open **http://localhost:5000** in your browser.

### 4. Generate Chapter 4 scenario results
In a second terminal:
```bash
python run_scenarios.py      # Windows
python3 run_scenarios.py     # Mac / Linux
```
Results (CSV + JSON) are saved to the `results/` folder.

---

## Project Structure

```
SD-WAN/
├── run.py                        ← Live dashboard entry point
├── run_scenarios.py              ← Batch scenario runner (Chapter 4 data)
├── requirements.txt
│
├── core/                         ← Simulation engine
│   ├── constants.py              ← VLAN/WAN/SLA/traffic class definitions
│   ├── link_monitor.py           ← IP SLA probing simulation
│   ├── traffic_classifier.py     ← Application-aware classification
│   ├── path_selector.py          ← Dynamic path selection algorithm
│   └── qos_engine.py             ← QoS / DSCP marking
│
├── simulation/
│   ├── simulator.py              ← Live simulation loop (feeds dashboard)
│   ├── scenarios.py              ← 6 test scenarios for Chapter 4
│   └── metrics_collector.py      ← CSV/JSON export
│
├── dashboard/
│   ├── app.py                    ← Flask web application
│   └── templates/index.html      ← Live monitoring dashboard
│
├── cisco_configs/
│   ├── edge_router_config.txt    ← Cisco IOS commands (Packet Tracer)
│   ├── core_switch_config.txt    ← Cisco IOS switch configuration
│   └── PACKET_TRACER_SETUP.md   ← Step-by-step Packet Tracer guide
│
└── results/                      ← Auto-generated scenario CSVs/JSON
```

---

## What the Dashboard Shows

| Panel | Description |
|-------|-------------|
| Link Status Cards | Live latency, jitter, packet loss, utilisation per ISP |
| WAN Latency Timeline | Real-time line chart showing all 3 links |
| Traffic Distribution | Donut chart — % of traffic per link |
| SD-WAN Routing Table | Which link each traffic class is currently using |
| Failover Events Log | Every link failure, recovery, or congestion event |
| Cost & Efficiency | SpectraNet usage % + cellular offload ratio |
| Packet Routing Log | Last 20 individual routing decisions |

### Scenario Controls (Live Demo)
Each link card has four buttons:

| Button | Effect |
|--------|--------|
| **Fail** | Simulates complete link failure |
| **Recover** | Restores the link to healthy state |
| **Congest** | Simulates congestion (high latency/jitter) |
| **Clear** | Clears congestion |

**Reset Simulation** resets all counters and link states.

---

## Chapter 4 Scenarios

| # | Scenario | What it Tests |
|---|----------|---------------|
| 1 | Normal Operation | Baseline routing and link performance |
| 2 | MTN Failure | Non-critical traffic failover to Airtel |
| 3 | Airtel Failure | Non-critical traffic failover to MTN |
| 4 | SpectraNet Failure | EHR failover to best cellular |
| 5 | Dual Cellular Failure | Full load on SpectraNet (worst case) |
| 6 | MTN Congestion | Dynamic path selection shifts traffic |

Each scenario runs 120 simulated seconds at 100 packets/second.
Output CSV files contain per-tick latency, utilisation, and routing data for tables and charts.

---

## Key Algorithms Implemented

### Dynamic Path Selection (Chapter 3, Section 3.7 / Figure 3.5)
```
CRITICAL (EHR):
  1. SpectraNet — if latency < 150ms, jitter < 30ms, loss < 1%
  2. FAILOVER → best of MTN/Airtel (same SLA thresholds)
  3. EMERGENCY → any available link

HIGH PRIORITY (VoIP/Video):
  1. Lowest latency across all healthy links
  2. FALLBACK → SpectraNet if cellular degraded

NORMAL (email/web):
  1. Best performing cellular (MTN or Airtel)
  2. LAST RESORT → SpectraNet (minimise expensive usage)

LOW PRIORITY (backups/updates):
  1. Lowest utilisation cellular link
  2. Any available link
```

### SLA Thresholds (Chapter 3, Section 3.7.1)
| Metric | Critical | Non-Critical |
|--------|----------|--------------|
| Latency | < 150 ms | < 250 ms |
| Jitter | < 30 ms | < 30 ms |
| Packet loss | < 1% | < 3% |
| Probe interval | 5 seconds | 5 seconds |

### Traffic Classes (Chapter 3, Table 3.3)
| Class | DSCP | BW % | Applications |
|-------|------|------|--------------|
| Critical | EF (46) | 40% | EHR, patient records, lab results |
| High Priority | AF31 (26) | 30% | VoIP, video consult, telemedicine |
| Normal | AF11 (10) | 20% | Email, web browsing |
| Low Priority | BE (0) | 10% | Updates, backups |

---

## Cisco Packet Tracer Integration

The `cisco_configs/` directory contains:

- **`edge_router_config.txt`** — Full Cisco IOS configuration for the SD-WAN edge router (Policy-Based Routing, IP SLA, Object Tracking, QoS, VLAN subinterfaces)
- **`core_switch_config.txt`** — Full Cisco IOS switch configuration (VLANs 10/20/30/40/99, trunk port, portfast)
- **`PACKET_TRACER_SETUP.md`** — Step-by-step guide to build and configure the topology in Packet Tracer 8.2

The Python simulation and the Packet Tracer simulation implement **identical algorithms** — the Python version provides live visualisation and automated metrics while the Packet Tracer version demonstrates the same logic on Cisco IOS.

---

## Tool Stack & Rationale

| Tool | Version | Role | Why Chosen |
|------|---------|------|------------|
| **Python 3** | 3.9+ | Simulation engine | Platform-independent, rapid development, excellent stdlib for threading and data processing. No compilation step. |
| **Flask** | 3.x | Web dashboard server | Lightweight, zero-config web framework. Single `pip install` with no database or external services required. Runs on any OS without Docker. |
| **Chart.js** | 4.4 | Real-time charts | CDN-loaded, no build step. Excellent animated line and doughnut charts for live dashboard display. |
| **Bootstrap 5** | 5.3 | Dashboard UI | CDN-loaded, responsive grid layout, dark theme. Zero CSS overhead to maintain. |
| **Server-Sent Events** | (browser native) | Live data push | Built into every modern browser. Simpler than WebSockets for one-way server→client streaming. No extra library needed. |
| **Cisco Packet Tracer** | 8.2 | Network simulation | Stated simulation tool in Chapter 3. Free from Cisco Networking Academy. Runs real Cisco IOS commands. |

**Why not a heavier stack (Django, React, WebSockets)?**
This project must run on a laptop in 2 minutes for a defense presentation.
Flask + vanilla Chart.js can be installed and running with a single `pip install -r requirements.txt` and one command. There are no databases, build tools, or environment variables to configure.

---

## Troubleshooting

**Port 5000 already in use:**
```bash
python run.py --port 5001
```

**`pip` not found:**
```bash
python -m pip install -r requirements.txt
```

**Charts not loading (no internet):**
The dashboard requires internet access to load Bootstrap and Chart.js from CDN on first load.
For fully offline use, download those CDN files and update the script/link tags in
`dashboard/templates/index.html`.

**Permission denied on Linux/Mac:**
```bash
chmod +x run.py
```

---

## References

See Chapter 2 Literature Review for full citations. Key references:
- McKeown et al. (2008) — OpenFlow
- Kreutz et al. (2015) — SDN comprehensive survey
- Segec et al. (2020) — SD-WAN architectures
- Perumal (2025) — Zero Trust SD-WAN in healthcare
- Ibrahim et al. (2025) — SD-WAN security + QoS
- Cisco Networking Academy (2020) — Packet Tracer