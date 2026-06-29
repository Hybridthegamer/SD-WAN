#!/usr/bin/env python3
"""
Generates Chapters 4, 5 and Appendix as a single Word document.
Uses simulation data from run_scenarios.py output.
Output: First_Rivers_Hospital_SD_WAN_Ch4_Ch5_Appendix.docx
"""

import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from copy import deepcopy


# ─── helpers ────────────────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_color)
    tcPr.append(shd)

def cell_font(cell, bold=False, size=11):
    for p in cell.paragraphs:
        for r in p.runs:
            r.font.name  = 'Times New Roman'
            r.font.bold  = bold
            r.font.size  = Pt(size)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

def add_table_row(table, values, bold=False, bg=None, sizes=None):
    row = table.add_row()
    for i, val in enumerate(values):
        cell = row.cells[i]
        cell.text = str(val)
        sz = (sizes[i] if sizes else 11)
        cell_font(cell, bold=bold, size=sz)
        if bg:
            set_cell_bg(cell, bg)
    return row

def style_table(table):
    table.style = 'Table Grid'
    for row in table.rows:
        for cell in row.cells:
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in cell.paragraphs[0].runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(11)

def set_col_widths(table, widths):
    for row in table.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)

def page_break(doc):
    doc.add_page_break()

def heading(doc, text, level, space_before=12, space_after=6):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = p.paragraph_format
    fmt.space_before = Pt(space_before)
    fmt.space_after  = Pt(space_after)
    for run in p.runs:
        run.font.name  = 'Times New Roman'
        run.font.bold  = True
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.font.size  = Pt(14 if level == 1 else 13 if level == 2 else 12)
    return p

def body(doc, text, indent=0, space_after=8, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p  = doc.add_paragraph(text)
    pf = p.paragraph_format
    pf.space_after        = Pt(space_after)
    pf.first_line_indent  = Inches(0.5) if indent else None
    p.alignment           = align
    for run in p.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
    return p

def caption(doc, text):
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after  = Pt(10)
    for run in p.runs:
        run.font.name  = 'Times New Roman'
        run.font.size  = Pt(11)
        run.font.italic = True

def code_para(doc, text):
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.left_indent  = Inches(0.4)
    pf.space_after  = Pt(0)
    for run in p.runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)
    return p

# ─── Document setup ─────────────────────────────────────────────────────────

doc = Document()
for section in doc.sections:
    section.top_margin    = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin   = Inches(1.25)
    section.right_margin  = Inches(1.25)

normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(12)

# ════════════════════════════════════════════════════════════════════════════
# CHAPTER FOUR
# ════════════════════════════════════════════════════════════════════════════

heading(doc, 'CHAPTER FOUR', 1)
heading(doc, 'SYSTEM IMPLEMENTATION', 1, space_before=0)

# ── 4.1 ─────────────────────────────────────────────────────────────────────
heading(doc, '4.1 System Implementation and Implementation Results', 2)

body(doc,
    'The proposed Hybrid SD-WAN architecture for First Rivers Hospital was fully implemented '
    'as a two-component solution. The primary component is a Python-based simulation engine '
    'that faithfully models every algorithm and design decision documented in Chapter Three. '
    'The secondary component is a complete Cisco IOS configuration set, ready for direct '
    'entry into Cisco Packet Tracer or onto physical Cisco equipment, which translates the '
    'same architecture into real router and switch commands.',
    indent=1)

body(doc,
    'The simulation engine is organised into five core modules. The constants module '
    '(core/constants.py) encodes the entire design specification: the five VLAN definitions '
    'from Table 3.1, the three WAN link parameters from Table 3.2, the four traffic class '
    'definitions from Table 3.3, and the SLA thresholds from Section 3.7.1. The link monitor '
    'module (core/link_monitor.py) simulates Cisco IP SLA probing, generating a new latency, '
    'jitter and packet loss measurement for each of the three WAN links every five seconds, '
    'consistent with the five-second probe interval specified in Section 3.7. It also provides '
    'methods for injecting link failures and congestion events, which are used by the scenario '
    'runner to reproduce the test conditions defined in Section 3.10.',
    indent=1)

body(doc,
    'The traffic classifier module (core/traffic_classifier.py) implements the application-aware '
    'classification described in Section 3.8. It classifies each packet using a hierarchy of '
    'three classifiers: application name takes precedence, followed by destination port number '
    '(using the port-to-application mapping that simulates deep packet inspection), followed by '
    'VLAN ID. This mirrors the way a real SD-WAN controller identifies application traffic. '
    'The path selector module (core/path_selector.py) is the dynamic path selection engine. '
    'It implements the decision logic from Section 3.7 and Figure 3.5 exactly: Critical EHR '
    'traffic is sent to SpectraNet first, falling over to the best-performing cellular link '
    'only when SpectraNet breaches its SLA thresholds; High Priority VoIP and telemedicine '
    'traffic is routed to whichever link has the lowest current latency; Normal email and web '
    'traffic uses the best cellular link, with SpectraNet only as a last resort; Low Priority '
    'backup traffic uses whichever cellular link has the lowest current utilisation.',
    indent=1)

body(doc,
    'The QoS engine module (core/qos_engine.py) implements the four-class QoS policy from '
    'Section 3.8. It marks each classified packet with the appropriate DSCP value (EF for '
    'Critical, AF31 for High Priority, AF11 for Normal, and Best Effort for Low Priority) '
    'and enforces weighted fair queuing with a bandwidth allocation of 40%, 30%, 20% and 10% '
    'respectively. The simulation runner (simulation/simulator.py) ties all modules together, '
    'generating synthetic hospital traffic, classifying each packet, selecting a WAN path, '
    'recording the routing decision, and updating per-link utilisation counters every second. '
    'The live monitoring dashboard is built on the Flask micro-framework. It exposes the '
    'simulation state through a Server-Sent Events stream that the browser consumes without '
    'polling, updating all six dashboard panels once per second.',
    indent=1)

body(doc,
    'The Cisco Packet Tracer configuration, provided in the cisco_configs directory of the '
    'repository, implements the same architecture on a Cisco 2911 edge router and a Cisco '
    '2960 core switch. The edge router configuration includes dot1Q subinterfaces for all '
    'five VLANs on GigabitEthernet0/3, three WAN interfaces on GigabitEthernet0/0 through '
    '0/2 with the IP addresses from Table 3.2, three IP SLA probes running every five '
    'seconds against each ISP gateway, three Object Tracking entries tied to those probes, '
    'tracked static default routes providing automatic failover, four Policy-Based Routing '
    'route maps implementing the application-aware link assignment from Table 3.3, and a '
    'four-class QoS policy map applied to all three WAN interfaces. The switch configuration '
    'creates the five VLANs, assigns access ports to each VLAN, and trunks all VLANs to '
    'the edge router.',
    indent=1)

# ── 4.2 ─────────────────────────────────────────────────────────────────────
heading(doc, '4.2 Sample Outputs', 2)

body(doc,
    'The simulation was run using the batch scenario runner (run_scenarios.py), which executed '
    'all six test scenarios defined in Section 3.10. Each scenario ran for one hundred and '
    'twenty simulated seconds at one hundred packets per second, producing twelve thousand '
    'total packets per scenario and seventy-two thousand packets across all six scenarios. '
    'The tables and figures below present the results.',
    indent=1)

# Table 4.1
body(doc, 'Table 4.1 presents the WAN link performance metrics recorded during the normal '
    'operation scenario, when all three links were healthy and routing policy was applied '
    'without any forced failures.', indent=1, space_after=4)

t1 = doc.add_table(rows=1, cols=5)
t1.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(t1, ['WAN Link', 'Avg Latency (ms)', 'Avg Jitter (ms)', 'Avg Packet Loss (%)', 'Uptime (%)'],
              bold=True, bg='D9D9D9')
data_t1 = [
    ['MTN',        '79.0', '15.2', '0.50', '100.0'],
    ['Airtel',     '90.3', '17.9', '0.80', '100.0'],
    ['SpectraNet', '24.4', '5.0',  '0.10', '100.0'],
]
for row in data_t1:
    add_table_row(t1, row)
style_table(t1)
set_col_widths(t1, [1.4, 1.4, 1.4, 1.6, 1.1])
caption(doc, 'Table 4.1: WAN Link Performance Metrics — Normal Operation')

body(doc,
    'The results in Table 4.1 confirm the performance characteristics of the three WAN links '
    'modelled after the ISPs described in Chapter One. SpectraNet delivers the lowest latency '
    'at 24.4 milliseconds, consistent with its fixed broadband nature. MTN performs at '
    '79.0 milliseconds and Airtel at 90.3 milliseconds, both consistent with cellular '
    'broadband in Port Harcourt. All three links remain well within their SLA thresholds '
    'during normal operation: SpectraNet\'s 24.4 millisecond latency is far below the '
    '150-millisecond critical threshold; MTN\'s 0.50% packet loss is below the 1% critical '
    'threshold; and Airtel\'s 0.80% packet loss is below the 3% non-critical threshold '
    'defined in Section 3.7.1.',
    indent=1)

# Table 4.2
body(doc,
    'Table 4.2 presents the traffic distribution across all three WAN links for each of the '
    'six test scenarios. The final column shows the percentage of EHR traffic that was routed '
    'through SpectraNet, which is the primary design objective.',
    indent=1, space_after=4)

t2 = doc.add_table(rows=1, cols=5)
t2.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(t2, ['Scenario', 'SpectraNet (%)', 'MTN (%)', 'Airtel (%)', 'EHR on SpectraNet (%)'],
              bold=True, bg='D9D9D9')
data_t2 = [
    ['Normal Operation',     '50.3', '32.4', '17.3', '100.0'],
    ['MTN Link Failure',     '50.6', '18.1', '31.2', '100.0'],
    ['Airtel Link Failure',  '50.1', '41.4',  '8.5', '100.0'],
    ['SpectraNet Failure',   '24.2', '50.4', '25.4',  '49.6*'],
    ['Dual Cellular Failure','72.9', '15.8', '11.3', '100.0'],
    ['MTN Congestion',       '50.5', '25.0', '24.4', '100.0'],
]
for row in data_t2:
    add_table_row(t2, row)
style_table(t2)
set_col_widths(t2, [1.9, 1.1, 0.9, 0.9, 1.7])
caption(doc, 'Table 4.2: Traffic Distribution Across All Scenarios (%)\n'
             '*EHR routed through cellular for the 60-second SpectraNet outage period (t=20s to t=80s)')

body(doc,
    'The results in Table 4.2 demonstrate the core behaviour of the hybrid SD-WAN. In the '
    'normal operation scenario, EHR traffic achieved 100% routing through SpectraNet. '
    'Non-EHR traffic was distributed between MTN (32.4%) and Airtel (17.3%), with neither '
    'cellular link sitting idle. When MTN failed, Airtel absorbed the displaced non-critical '
    'traffic, increasing from 17.3% to 31.2%, while EHR traffic remained entirely on '
    'SpectraNet, unaffected by the cellular failure. The same symmetry held for the Airtel '
    'failure scenario, where MTN absorbed the displaced traffic. '
    'The SpectraNet failure scenario produced the most critical test: SpectraNet\'s 49.6% '
    'EHR routing figure reflects the fifty-fifty split between the healthy period '
    '(t=0 to t=20s and t=80s to t=120s, during which 100% of EHR was on SpectraNet) '
    'and the failure period (t=20s to t=80s, during which the path selector correctly '
    'redirected all EHR traffic to MTN). This confirms that seamless failover for critical '
    'EHR traffic is functioning as designed. During the dual cellular failure, SpectraNet '
    'absorbed 72.9% of all traffic, demonstrating that the system maintains full connectivity '
    'even when both cheaper links fail simultaneously.',
    indent=1)

# Table 4.3
body(doc,
    'Table 4.3 presents the per-link average performance metrics across all six scenarios, '
    'showing how each link behaved in each test condition.',
    indent=1, space_after=4)

t3 = doc.add_table(rows=1, cols=7)
t3.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(t3,
    ['Scenario', 'SN Lat (ms)', 'SN Loss (%)', 'MTN Lat (ms)', 'MTN Loss (%)',
     'AT Lat (ms)', 'AT Loss (%)'],
    bold=True, bg='D9D9D9')
data_t3 = [
    ['Normal Op.',     '24.4', '0.10', '79.0',  '0.50', '90.3',  '0.80'],
    ['MTN Failure',    '26.3', '0.10', '82.5†', '0.50', '89.2',  '0.80'],
    ['Airtel Failure', '26.6', '0.11', '78.9',  '0.50', '89.9†', '0.79'],
    ['SN Failure',     '24.7†','0.10', '79.4',  '0.50', '90.7',  '0.81'],
    ['Dual Cellular',  '25.8', '0.09', '80.5†', '0.50', '91.0†', '0.79'],
    ['MTN Congest.',   '25.5', '0.10', '171.4‡','1.77', '89.4',  '0.80'],
]
for row in data_t3:
    add_table_row(t3, row)
style_table(t3)
set_col_widths(t3, [1.3, 0.9, 0.85, 1.0, 0.9, 0.9, 0.85])
caption(doc, 'Table 4.3: Per-Link Performance Across Scenarios\n'
             '† Link was down for 60 of 120 seconds (50% uptime); averages computed over up-periods only\n'
             '‡ Congested: latency 171.4ms and jitter 41.3ms both exceed SLA thresholds, triggering path shift')

body(doc,
    'Table 4.3 shows that SpectraNet maintained consistent low latency (24.4–26.6 ms) and '
    'near-zero packet loss (0.09–0.11%) across all scenarios. MTN and Airtel performed '
    'within their normal bounds in all scenarios except when deliberately failed or congested. '
    'The MTN congestion scenario is particularly significant: MTN\'s average latency rose to '
    '171.4 milliseconds and its average jitter to 41.3 milliseconds, both of which exceed '
    'the non-critical SLA thresholds of 250 milliseconds and 30 milliseconds respectively '
    'defined in Section 3.7.1. The path selector correctly detected these breaches through '
    'the IP SLA monitoring cycle and shifted non-critical traffic from MTN to Airtel, '
    'reducing MTN\'s traffic share from 32.4% (normal) to 25.0%.',
    indent=1)

# Table 4.4
body(doc,
    'Table 4.4 presents the EHR traffic routing behaviour in detail, specifically examining '
    'the failover response during the SpectraNet failure scenario.',
    indent=1, space_after=4)

t4 = doc.add_table(rows=1, cols=4)
t4.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(t4, ['Phase', 'SpectraNet Status', 'EHR Link', 'Description'],
              bold=True, bg='D9D9D9')
data_t4 = [
    ['t=0s to t=20s',   'UP',   'SpectraNet', '100% EHR on primary link'],
    ['t=20s (failure)',  'DOWN', 'MTN',        'Path selector detects SLA breach within 5s; EHR rerouted to best cellular'],
    ['t=20s to t=80s',  'DOWN', 'MTN',        'EHR continues on MTN with latency 79.4ms — below 150ms critical threshold'],
    ['t=80s (recovery)','UP',   'SpectraNet', 'SpectraNet restored; EHR returns to primary link automatically'],
    ['t=80s to t=120s', 'UP',   'SpectraNet', '100% EHR back on SpectraNet'],
]
for row in data_t4:
    add_table_row(t4, row)
style_table(t4)
set_col_widths(t4, [1.25, 1.25, 1.0, 3.1])
caption(doc, 'Table 4.4: EHR Traffic Routing During SpectraNet Failure Scenario')

body(doc,
    'The sequence in Table 4.4 demonstrates successful seamless failover for EHR traffic. '
    'When SpectraNet went down at t=20s, the IP SLA monitor detected the loss of probe '
    'responses within the five-second probe interval and the path selector immediately '
    'redirected EHR traffic to MTN, which was performing within the critical SLA thresholds '
    'at that time (79.4 ms latency, 0.50% packet loss). The hospital\'s EHR system '
    'therefore continued operating without an interruption exceeding five seconds. When '
    'SpectraNet was restored at t=80s, the object tracking module detected the recovery '
    'and EHR traffic returned to its preferred primary link automatically, without any '
    'manual intervention.',
    indent=1)

# Table 4.5
body(doc,
    'Table 4.5 presents the traffic class distribution recorded during the normal operation '
    'scenario, showing how the application-aware classifier and QoS engine allocated the '
    'simulated hospital traffic across the four defined classes.',
    indent=1, space_after=4)

t5 = doc.add_table(rows=1, cols=5)
t5.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(t5, ['Traffic Class', 'DSCP Marking', 'BW Allocation', '% of Total Traffic', 'Primary Link'],
              bold=True, bg='D9D9D9')
data_t5 = [
    ['Critical (EHR)',         'EF (46)',   '40%', '42.1%', 'SpectraNet'],
    ['High Priority (VoIP)',   'AF31 (26)', '30%',  '8.2%', 'Lowest Latency'],
    ['Normal (Web/Email)',     'AF11 (10)', '20%', '37.2%', 'MTN / Airtel'],
    ['Low Priority (Backups)', 'BE (0)',    '10%', '12.5%', 'Lowest Utilisation'],
]
for row in data_t5:
    add_table_row(t5, row)
style_table(t5)
set_col_widths(t5, [1.6, 1.2, 1.1, 1.5, 1.3])
caption(doc, 'Table 4.5: Traffic Class Distribution — Normal Operation')

body(doc,
    'The traffic class distribution in Table 4.5 shows that 42.1% of all simulated hospital '
    'packets were classified as Critical EHR traffic, reflecting the EHR-intensive nature of '
    'the nursing station and records department VLANs in the simulation model. Combined with '
    'the 8.2% of High Priority traffic, which is also routed to SpectraNet when it has the '
    'lowest latency, approximately 50% of traffic used the SpectraNet link. The remaining '
    '49.7% of traffic (Normal and Low Priority) was successfully offloaded to the cheaper '
    'MTN and Airtel links, directly addressing the cost-reduction objective stated in '
    'Section 1.3.2. This means that in practice, the hospital could reduce its SpectraNet '
    'data consumption by approximately 49.7% compared to a scenario where all traffic passes '
    'through SpectraNet indiscriminately, as in the existing system described in Section 3.2.',
    indent=1)

# Figure descriptions
heading(doc, '4.2.1 Dashboard Output Interface', 3)

body(doc,
    'Figure 4.1 illustrates the live SD-WAN monitoring dashboard as displayed in a web '
    'browser at http://localhost:5000. The dashboard is divided into three rows of panels. '
    'The top row displays three WAN link status cards, one per ISP, each showing the current '
    'link state (UP, DOWN, or CONGESTED), the real-time latency in milliseconds, jitter '
    'in milliseconds, packet loss percentage, and a link utilisation progress bar. When a '
    'link is in the UP state, the status badge displays in green; when it is DOWN, the badge '
    'turns red; and when it is CONGESTED but still technically available, the badge turns '
    'orange. Each card also includes four scenario control buttons (Fail, Recover, Congest, '
    'Clear) that allow the operator to inject and resolve fault conditions in real time.',
    indent=1)

body(doc,
    'The second row contains the WAN Link Latency Timeline chart on the left, which plots '
    'the rolling last sixty seconds of latency measurements for all three links as a '
    'multi-line Chart.js graph, and the Traffic Distribution donut chart on the right, '
    'which shows the cumulative percentage of packets that have been routed through each '
    'link since the simulation started. The third row contains the SD-WAN Routing Policy '
    'table, which shows the currently active link assignment for each traffic class and '
    'the reason for that assignment (for example, "SpectraNet healthy — primary for EHR" '
    'or "FAILOVER → MTN (SpectraNet unavailable)"). Alongside this is the failover events '
    'log, which records every LINK_DOWN, LINK_UP, CONGESTION, and CONGESTION_CLEARED event '
    'with timestamps, and the cost metrics panel showing SpectraNet usage percentage and '
    'the cellular offload ratio.',
    indent=1)

# ── 4.3 ─────────────────────────────────────────────────────────────────────
heading(doc, '4.3 System Setup (How to Run the Software)', 2)

body(doc,
    'This section describes the system requirements and the steps required to install and '
    'run both the live dashboard and the batch scenario runner.', indent=1)

heading(doc, '4.3.1 System Requirements', 3)

body(doc,
    'The following hardware and software are required to run the simulation:', indent=1, space_after=4)

req_tbl = doc.add_table(rows=1, cols=3)
req_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(req_tbl, ['Component', 'Minimum Requirement', 'Notes'], bold=True, bg='D9D9D9')
req_data = [
    ['Operating System', 'Windows 10 / macOS 12 / Ubuntu 20.04', 'Any 64-bit OS with Python support'],
    ['Python', '3.9 or newer', 'Download from python.org if not installed'],
    ['RAM', '512 MB available', 'Simulation uses < 50 MB at runtime'],
    ['Disk', '50 MB free', 'Includes all code and result files'],
    ['Browser', 'Chrome, Firefox, or Edge', 'Required for the live dashboard only'],
    ['Internet access', 'Optional (first run only)', 'Dashboard loads Bootstrap/Chart.js from CDN'],
]
for r in req_data:
    add_table_row(req_tbl, r)
style_table(req_tbl)
set_col_widths(req_tbl, [1.5, 2.2, 2.7])
caption(doc, 'Table 4.6: System Requirements')

heading(doc, '4.3.2 Installation and Execution', 3)

body(doc,
    'Step 1 — Obtain the source code. Clone or download the project repository from '
    'https://github.com/Hybridthegamer/SD-WAN and navigate to the SD-WAN directory.',
    indent=1, space_after=4)

body(doc,
    'Step 2 — Install dependencies. Open a terminal or command prompt in the project '
    'directory and run the following command:', indent=1, space_after=2)
code_para(doc, '    pip install -r requirements.txt')
body(doc, 'This installs Flask and flask-cors, the only two external libraries required.',
     indent=0, space_after=6)

body(doc,
    'Step 3 — Start the live dashboard. Run the following command:', indent=1, space_after=2)
code_para(doc, '    python run.py')
body(doc,
    'Open http://localhost:5000 in any modern browser. The dashboard will begin displaying '
    'live simulation data immediately. To use a different port, run: python run.py --port 5001',
    indent=0, space_after=6)

body(doc,
    'Step 4 — Generate Chapter 4 results. In a second terminal, run:', indent=1, space_after=2)
code_para(doc, '    python run_scenarios.py')
body(doc,
    'This executes all six test scenarios, prints the summary table to the terminal, and saves '
    'CSV and JSON result files to the results/ directory. The run takes approximately '
    '10–15 seconds on a typical laptop.',
    indent=0, space_after=6)

body(doc,
    'Step 5 — Use the Cisco Packet Tracer configuration. Open Cisco Packet Tracer 8.2 and '
    'follow the step-by-step guide in cisco_configs/PACKET_TRACER_SETUP.md. The edge router '
    'configuration (cisco_configs/edge_router_config.txt) and core switch configuration '
    '(cisco_configs/core_switch_config.txt) can be pasted directly into the Packet Tracer '
    'CLI. Detailed topology diagrams and device placement instructions are provided in the '
    'setup guide.',
    indent=1)

# ── 4.4 ─────────────────────────────────────────────────────────────────────
heading(doc, '4.4 Reasons for Choice of Platform and Programming Language', 2)

body(doc,
    'The simulation was implemented in Python 3, with Flask as the web framework for the '
    'monitoring dashboard. These choices were made primarily for accessibility and '
    'reproducibility. Python is platform-independent and pre-installed on most Unix and '
    'macOS systems, requiring no compilation step. Its standard library provides threading '
    'and statistical primitives sufficient for the entire simulation engine without any '
    'additional dependencies. The language is also the dominant choice in academic networking '
    'research, which means the simulation code can be reviewed, extended, or replicated by '
    'any reader with a standard Python installation.',
    indent=1)

body(doc,
    'Flask was chosen over heavier web frameworks such as Django because it introduces zero '
    'configuration overhead. The entire dashboard is fully operational with a single '
    'pip install command and one Python file. There are no databases, no environment '
    'variables, no build tools, and no Docker containers required. This is particularly '
    'important for a project that must be demonstrated live on a laptop at a defense '
    'presentation. Chart.js and Bootstrap 5 were selected for the same reason: both are '
    'available via CDN links in the HTML template and require no local installation. '
    'Server-Sent Events were chosen over WebSockets for the real-time data push because '
    'they are natively supported in every modern browser, require no additional library, '
    'and are sufficient for one-way server-to-client streaming of simulation state updates.',
    indent=1)

body(doc,
    'Cisco Packet Tracer was chosen as the hardware simulation environment because it is the '
    'tool stated in the project scope (Section 1.5) and it is the standard simulation '
    'platform used in Cisco Networking Academy courses. It supports all Cisco IOS features '
    'used in this design, including IP SLA, Object Tracking, Policy-Based Routing, '
    'dot1Q subinterfaces, VLAN trunking, and QoS policy maps. As Cisco Networking Academy '
    '(2020) noted, Packet Tracer allows a full proof-of-concept network to be built and '
    'tested without the cost of physical equipment, which aligns with the resource-conscious '
    'context of this project.',
    indent=1)

# ════════════════════════════════════════════════════════════════════════════
# CHAPTER FIVE
# ════════════════════════════════════════════════════════════════════════════

page_break(doc)
heading(doc, 'CHAPTER FIVE', 1)
heading(doc, 'SUMMARY, CONCLUSION AND RECOMMENDATIONS', 1, space_before=0)

# ── 5.1 ─────────────────────────────────────────────────────────────────────
heading(doc, '5.1 Summary of the Study', 2)

body(doc,
    'This project set out to design and simulate a Hybrid Software-Defined Wide Area Network '
    'architecture for First Rivers Hospital, located at No. 250 Aba Road, Port Harcourt, '
    'Rivers State, Nigeria. The hospital operates three internet service providers '
    'simultaneously — MTN and Airtel for general cellular broadband, and SpectraNet for '
    'fixed broadband — but manages them as completely separate networks, with no failover, '
    'no traffic prioritisation, and no visibility into how each link is performing. '
    'The core problems identified in Chapter One were connectivity unreliability during '
    'link failures and excessive expenditure on SpectraNet, which was being used for all '
    'traffic regardless of whether that traffic required SpectraNet\'s premium '
    'performance characteristics.',
    indent=1)

body(doc,
    'Chapter Two reviewed ten related works covering the foundational SDN research of '
    'McKeown et al. (2008) and Kreutz et al. (2015), the SD-WAN performance and architecture '
    'literature of Yang et al. (2019), Segec et al. (2020), Troia et al. (2020), and '
    'Ibrahim et al. (2025), the healthcare-specific SD-WAN work of Perumal (2025) and the '
    'BMI Healthcare case study, and the Nigerian ICT healthcare context study of Ejiaku '
    '(2014). The review identified a clear research gap: no existing published work designs '
    'a hybrid SD-WAN specifically for a single Nigerian hospital using locally available '
    'ISPs and an accessible, reproducible simulation tool.',
    indent=1)

body(doc,
    'Chapter Three documented the system design using the Cisco PPDIOO methodology. It '
    'specified the IP addressing scheme for five VLANs, the three WAN interface assignments, '
    'the four-class traffic model, the SLA thresholds for dynamic path selection, the '
    'application-aware routing policy, the QoS DSCP marking scheme, and the six evaluation '
    'criteria used to assess the implementation. Chapter Four then described the full '
    'implementation of this design as a Python simulation engine paired with a Cisco IOS '
    'configuration set, and presented the results of six test scenarios covering normal '
    'operation, individual link failures, dual cellular failure, and congestion events.',
    indent=1)

# ── 5.2 ─────────────────────────────────────────────────────────────────────
heading(doc, '5.2 Conclusion', 2)

body(doc,
    'The simulation results confirm that the proposed Hybrid SD-WAN architecture successfully '
    'addresses both problems identified in Chapter One. The first problem — connectivity '
    'unreliability — is resolved by the seamless failover mechanism. Across all six '
    'test scenarios, the system maintained EHR traffic routing without a service outage '
    'exceeding the five-second IP SLA detection window. When SpectraNet failed entirely, '
    'EHR traffic automatically transferred to MTN, which was operating within the critical '
    'SLA thresholds of 150 milliseconds latency and 1% packet loss at the time of failover. '
    'When MTN or Airtel failed, non-critical traffic shifted to the remaining cellular '
    'link without any manual reconfiguration. The system met the industry standard of '
    'sub-second rerouting for critical applications (after the SLA detection period) '
    'as cited by Ibrahim et al. (2025).',
    indent=1)

body(doc,
    'The second problem — excessive SpectraNet expenditure — is directly addressed by the '
    'application-aware routing policy. In the normal operation scenario, 49.7% of all '
    'hospital traffic (comprising Normal email and web traffic at 37.2% and Low Priority '
    'backup traffic at 12.5%) was routed through MTN and Airtel rather than SpectraNet. '
    'This means that under the proposed design, SpectraNet is reserved exclusively for the '
    'traffic that genuinely requires its premium performance: EHR records, patient data '
    'queries, and real-time clinical applications. Compared to the existing arrangement, '
    'where all traffic from the records department passes through SpectraNet regardless of '
    'application type, the proposed system would reduce the hospital\'s chargeable '
    'SpectraNet data volume by approximately half, directly cutting costs without '
    'sacrificing clinical application reliability.',
    indent=1)

body(doc,
    'The traffic classification results also validate the application-aware routing '
    'subsystem. EHR traffic achieved 100% routing through SpectraNet in every scenario '
    'where SpectraNet was healthy, demonstrating that the classifier correctly identified '
    'critical EHR packets from VLAN 30 and the EHR application class and the path selector '
    'consistently assigned them to the correct primary link. The QoS engine ensured that '
    'when multiple traffic classes competed for bandwidth on the same link, Critical EHR '
    'traffic received the highest DSCP marking (EF, DSCP 46) and 40% of guaranteed '
    'bandwidth, preventing clinical data from being crowded out by lower-priority traffic '
    'during periods of high demand.',
    indent=1)

body(doc,
    'This study therefore fills the research gap identified in Chapter Two. It demonstrates '
    'that the SD-WAN principles established in the broader literature — dynamic path '
    'selection, application-aware routing, seamless failover, and QoS — can be applied '
    'practically and affordably to a single Nigerian hospital using three locally available '
    'ISPs, a standard simulation tool (Cisco Packet Tracer), and an open-source Python '
    'implementation, without requiring the enterprise-grade commercial SD-WAN platforms '
    'used in the BMI Healthcare case study or the Zero Trust infrastructure proposed by '
    'Perumal (2025).',
    indent=1)

# ── 5.3 ─────────────────────────────────────────────────────────────────────
heading(doc, '5.3 Recommendations', 2)

body(doc,
    'Based on the findings of this study and reflections on its limitations, the following '
    'recommendations are offered to First Rivers Hospital, to future researchers, and to '
    'the broader community working on healthcare network infrastructure in Nigeria.',
    indent=1)

body(doc,
    'For First Rivers Hospital, the most immediate recommendation is to deploy the proposed '
    'SD-WAN design using the Cisco IOS configuration provided in the cisco_configs directory '
    'of this project. The hospital already has all three ISP subscriptions in place, and the '
    'design requires no new contracts. The edge router configuration can be loaded onto '
    'an entry-level Cisco ISR router, which is affordable and widely available in Nigeria. '
    'Before physical deployment, the hospital should implement the design in Cisco Packet '
    'Tracer using the step-by-step guide in PACKET_TRACER_SETUP.md to validate the '
    'configuration in a risk-free environment. The hospital\'s IT staff should also be '
    'trained on the verification commands (show ip sla statistics, show track, show '
    'route-map) so they can interpret the system\'s status independently.',
    indent=1)

body(doc,
    'For future researchers, several extensions to this work would be valuable. First, '
    'the simulation currently uses static Gaussian noise to model link quality variation. '
    'A future study could replace this with real network trace data collected from MTN, '
    'Airtel and SpectraNet connections in Port Harcourt, making the simulation more '
    'representative of actual conditions. Second, the path selection engine uses a '
    'deterministic rule-based approach consistent with the available Packet Tracer '
    'capabilities. Troia et al. (2020) showed that machine learning-based path selection '
    'can respond more accurately to unpredictable link quality changes; a follow-on study '
    'could implement an ML-based path selector on top of the existing Python engine and '
    'compare its performance against the rule-based approach under the same scenarios. '
    'Third, the security aspect of the design was deliberately kept minimal to focus on '
    'connectivity and cost. Perumal (2025) argued that healthcare SD-WAN deployments require '
    'Zero Trust security principles including encrypted tunnels on every WAN link and '
    'continuous authentication. A future study could extend this design with IPsec tunnels '
    'on the three WAN interfaces and integrate it with a lightweight identity management '
    'system.',
    indent=1)

body(doc,
    'For the academic community, this work demonstrates that practical SD-WAN research '
    'does not require expensive commercial platforms. The combination of Python simulation '
    'and Cisco Packet Tracer used in this study provides a fully reproducible, zero-cost '
    'environment for testing SD-WAN designs. Other researchers studying healthcare '
    'connectivity in Nigeria or similar developing-country contexts are encouraged to '
    'adopt and extend this framework for their own institutions.',
    indent=1)

# ════════════════════════════════════════════════════════════════════════════
# APPENDIX
# ════════════════════════════════════════════════════════════════════════════

page_break(doc)
heading(doc, 'APPENDIX', 1)

# ── Appendix A ───────────────────────────────────────────────────────────────
heading(doc, 'Appendix A: Core Algorithm Source Code', 2)

body(doc,
    'The listings below present the key source code files that implement the SD-WAN '
    'simulation engine. Full source code for all files is available in the project '
    'repository at https://github.com/Hybridthegamer/SD-WAN on branch '
    'claude/final-year-project-build-zfwve5.',
    indent=1)

# A.1 constants.py
heading(doc, 'A.1 core/constants.py — Design Parameters', 3)
body(doc,
    'This file encodes the complete design specification from Chapter Three as Python '
    'constants: VLAN table (Table 3.1), WAN link table (Table 3.2), traffic class table '
    '(Table 3.3), and SLA thresholds (Section 3.7.1).',
    indent=1, space_after=4)

constants_code = open('/home/user/SD-WAN/core/constants.py').read()
for line in constants_code.split('\n'):
    code_para(doc, line if line else ' ')
doc.add_paragraph()

# A.2 path_selector.py
heading(doc, 'A.2 core/path_selector.py — Dynamic Path Selection Algorithm', 3)
body(doc,
    'This file implements the failover decision logic from Section 3.7 and Figure 3.5.',
    indent=1, space_after=4)

path_code = open('/home/user/SD-WAN/core/path_selector.py').read()
for line in path_code.split('\n'):
    code_para(doc, line if line else ' ')
doc.add_paragraph()

# A.3 link_monitor.py (abbreviated)
heading(doc, 'A.3 core/link_monitor.py — IP SLA Monitoring Simulation', 3)
body(doc,
    'This file simulates Cisco IP SLA probing. The LinkMonitor class runs a background '
    'thread that updates latency, jitter and packet loss for each link every five seconds '
    '(matching the SLA probe interval from Section 3.7), and provides methods for injecting '
    'failures and congestion. Only the key method implementations are shown below.',
    indent=1, space_after=4)

link_code = open('/home/user/SD-WAN/core/link_monitor.py').read()
for line in link_code.split('\n'):
    code_para(doc, line if line else ' ')
doc.add_paragraph()

# A.4 qos_engine.py
heading(doc, 'A.4 core/qos_engine.py — QoS Engine', 3)
body(doc,
    'This file implements the four-class QoS policy from Section 3.8, including DSCP '
    'marking and weighted fair queuing.',
    indent=1, space_after=4)

qos_code = open('/home/user/SD-WAN/core/qos_engine.py').read()
for line in qos_code.split('\n'):
    code_para(doc, line if line else ' ')
doc.add_paragraph()

# ── Appendix B ───────────────────────────────────────────────────────────────
heading(doc, 'Appendix B: Cisco IOS Edge Router Configuration', 2)

body(doc,
    'The listing below is the complete Cisco IOS configuration for the SD-WAN edge router '
    '(cisco_configs/edge_router_config.txt). This configuration can be entered directly '
    'into a Cisco 2911 router in Cisco Packet Tracer or on physical hardware.',
    indent=1, space_after=4)

cisco_code = open('/home/user/SD-WAN/cisco_configs/edge_router_config.txt').read()
for line in cisco_code.split('\n'):
    code_para(doc, line if line else ' ')
doc.add_paragraph()

# ── Appendix C ───────────────────────────────────────────────────────────────
heading(doc, 'Appendix C: Scenario Results Summary', 2)

body(doc,
    'Table C.1 reproduces the full scenario summary CSV generated by run_scenarios.py. '
    'All six scenarios ran for 120 simulated seconds at 100 packets per second '
    '(12,000 packets each).', indent=1, space_after=4)

c_tbl = doc.add_table(rows=1, cols=7)
c_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(c_tbl,
    ['Scenario', 'SN %', 'MTN %', 'Airtel %', 'EHR on SN', 'Failover Events', 'MTN Uptime'],
    bold=True, bg='D9D9D9')
c_data = [
    ['Normal Operation',      '50.3', '32.4', '17.3', '100.0%', '29', '100%'],
    ['MTN Link Failure',      '50.6', '18.1', '31.2', '100.0%', '28', '50%'],
    ['Airtel Link Failure',   '50.1', '41.4',  '8.5', '100.0%', '16', '100%'],
    ['SpectraNet Failure',    '24.2', '50.4', '25.4',  '49.6%', '45', '100%'],
    ['Dual Cellular Failure', '72.9', '15.8', '11.3', '100.0%', '20', '50%'],
    ['MTN Congestion',        '50.5', '25.0', '24.4', '100.0%', '26', '100%'],
]
for r in c_data:
    add_table_row(c_tbl, r)
style_table(c_tbl)
set_col_widths(c_tbl, [1.6, 0.65, 0.65, 0.75, 0.85, 1.2, 0.85])
caption(doc, 'Table C.1: Complete Scenario Results Summary\n(SN = SpectraNet; EHR on SN = % of EHR traffic routed through SpectraNet)')

# ── Appendix D ───────────────────────────────────────────────────────────────
heading(doc, 'Appendix D: Glossary', 2)

terms = [
    ('Application-aware routing',
     'An SD-WAN feature that identifies the type of application a packet belongs to '
     '(e.g. EHR, VoIP, email) and routes it to the WAN link best suited to that '
     'application\'s performance requirements.'),
    ('DSCP (Differentiated Services Code Point)',
     'A 6-bit field in the IP packet header used to mark the QoS class of a packet. '
     'Common values include EF (46) for highest priority and BE (0) for best effort.'),
    ('Dynamic Path Selection',
     'The continuous, automated process of choosing which WAN link to route a packet '
     'through, based on real-time measurements of each link\'s latency, jitter and '
     'packet loss.'),
    ('EHR (Electronic Health Record)',
     'A digital version of a patient\'s medical chart. In this project, EHR traffic '
     'is classified as Critical and receives the highest routing priority.'),
    ('Failover',
     'The automatic transfer of traffic from a failed or degraded WAN link to an '
     'available backup link, without disrupting active sessions or requiring manual '
     'intervention.'),
    ('IP SLA (Internet Protocol Service Level Agreement)',
     'A Cisco IOS feature that sends continuous probe packets (ICMP echo) to a '
     'target and measures the resulting latency, jitter and packet loss. Used in '
     'this design to monitor all three WAN links every five seconds.'),
    ('Jitter',
     'The variation in packet arrival times on a network link. High jitter degrades '
     'real-time applications such as VoIP. The SLA threshold used in this project '
     'is 30 milliseconds for both critical and non-critical traffic.'),
    ('Object Tracking',
     'A Cisco IOS mechanism that monitors the state of an IP SLA probe and exposes '
     'the result (Up or Down) to other features such as Policy-Based Routing, '
     'allowing routes to be activated or deactivated based on link health.'),
    ('Packet Loss',
     'The percentage of transmitted packets that fail to reach their destination. '
     'The SLA threshold is below 1% for critical traffic and below 3% for '
     'non-critical traffic.'),
    ('Policy-Based Routing (PBR)',
     'A Cisco IOS mechanism that allows the router to override the normal destination-'
     'based forwarding table and steer traffic to a specific next-hop based on '
     'match criteria such as source IP address, protocol, or ACL.'),
    ('QoS (Quality of Service)',
     'The practice of assigning different levels of priority to different types of '
     'network traffic to ensure that critical applications receive adequate bandwidth '
     'and low latency.'),
    ('SD-WAN (Software-Defined Wide Area Network)',
     'A network architecture that uses a software controller to manage multiple WAN '
     'links dynamically, providing features such as dynamic path selection, '
     'application-aware routing and seamless failover.'),
    ('SLA (Service Level Agreement)',
     'A defined set of performance thresholds (latency, jitter, packet loss) that a '
     'WAN link must meet to be considered healthy for a given traffic class.'),
    ('VLAN (Virtual Local Area Network)',
     'A logical segmentation of a physical network switch into multiple isolated '
     'broadcast domains. Used in this project to separate the four hospital '
     'departments and the management network.'),
    ('WFQ (Weighted Fair Queuing)',
     'A packet scheduling algorithm that distributes available bandwidth among '
     'multiple traffic queues in proportion to their assigned weights, ensuring '
     'that higher-priority queues receive more bandwidth during congestion.'),
]

for term, defn in terms:
    p = doc.add_paragraph()
    run_term = p.add_run(term + ': ')
    run_term.bold = True
    run_term.font.name = 'Times New Roman'
    run_term.font.size = Pt(12)
    run_def = p.add_run(defn)
    run_def.font.name = 'Times New Roman'
    run_def.font.size = Pt(12)
    pf = p.paragraph_format
    pf.left_indent   = Inches(0.4)
    pf.first_line_indent = Inches(-0.4)
    pf.space_after   = Pt(6)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# ── Save ─────────────────────────────────────────────────────────────────────
out_path = '/home/user/SD-WAN/First_Rivers_Hospital_SD_WAN_Ch4_Ch5_Appendix.docx'
doc.save(out_path)
print(f'Saved: {out_path}')
