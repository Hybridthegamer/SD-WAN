"""
Test scenarios for Chapter 4 evaluation.
Each scenario runs for a defined number of ticks and records metrics.
Scenarios match the evaluation criteria in Chapter 3, Section 3.10.
"""

import time
import random
import statistics
from collections import defaultdict

from core.constants   import WAN_LINKS, TRAFFIC_CLASSES, VLANS
from core.link_monitor   import LinkMonitor
from core.traffic_classifier import TrafficClassifier
from core.path_selector  import PathSelector
from core.qos_engine     import QoSEngine


TICKS       = 120          # 120 simulated seconds per scenario
PKTS_PER_TICK = 100        # packets per second (higher res than live mode)
AVG_PKT_BYTES = 1400

VLAN_APP_MAP = {
    10: ['web_browsing', 'email', 'general'],
    20: ['EHR', 'VoIP', 'patient_records'],
    30: ['EHR', 'patient_records', 'lab_results'],
    40: ['email', 'web_browsing', 'updates', 'backups'],
}


class ScenarioRunner:

    def __init__(self):
        self.classifier = TrafficClassifier()
        self.selector   = PathSelector()
        self.qos        = QoSEngine()

    def run_all(self) -> dict:
        results = {}
        for name, fn in [
            ('normal_operation',          self._scenario_normal),
            ('mtn_failure',               self._scenario_mtn_fail),
            ('airtel_failure',            self._scenario_airtel_fail),
            ('spectranet_failure',        self._scenario_spectranet_fail),
            ('dual_cellular_failure',     self._scenario_dual_cellular_fail),
            ('mtn_congestion',            self._scenario_mtn_congestion),
        ]:
            print(f'  Running scenario: {name} ...')
            results[name] = fn()
        return results

    # ------------------------------------------------------------------ #
    # Individual scenarios
    # ------------------------------------------------------------------ #

    def _scenario_normal(self):
        monitor = self._fresh_monitor()
        monitor.start()
        time.sleep(0.1)
        res = self._run_ticks(monitor, fail_events=[])
        monitor.stop()
        res['name']        = 'Normal Operation'
        res['description'] = 'All three WAN links healthy. Traffic routed per SD-WAN policy.'
        return res

    def _scenario_mtn_fail(self):
        monitor = self._fresh_monitor()
        monitor.start()
        time.sleep(0.1)
        fail_events = [{'tick': 20, 'action': 'fail',   'link': 'mtn'},
                       {'tick': 80, 'action': 'recover', 'link': 'mtn'}]
        res = self._run_ticks(monitor, fail_events)
        monitor.stop()
        res['name']        = 'MTN Link Failure'
        res['description'] = 'MTN fails at t=20s and recovers at t=80s. Non-critical traffic shifts to Airtel.'
        return res

    def _scenario_airtel_fail(self):
        monitor = self._fresh_monitor()
        monitor.start()
        time.sleep(0.1)
        fail_events = [{'tick': 20, 'action': 'fail',   'link': 'airtel'},
                       {'tick': 80, 'action': 'recover', 'link': 'airtel'}]
        res = self._run_ticks(monitor, fail_events)
        monitor.stop()
        res['name']        = 'Airtel Link Failure'
        res['description'] = 'Airtel fails at t=20s and recovers at t=80s. Non-critical traffic shifts to MTN.'
        return res

    def _scenario_spectranet_fail(self):
        monitor = self._fresh_monitor()
        monitor.start()
        time.sleep(0.1)
        fail_events = [{'tick': 20, 'action': 'fail',   'link': 'spectranet'},
                       {'tick': 80, 'action': 'recover', 'link': 'spectranet'}]
        res = self._run_ticks(monitor, fail_events)
        monitor.stop()
        res['name']        = 'SpectraNet Failure'
        res['description'] = 'SpectraNet fails at t=20s. EHR traffic must failover to best cellular link.'
        return res

    def _scenario_dual_cellular_fail(self):
        monitor = self._fresh_monitor()
        monitor.start()
        time.sleep(0.1)
        fail_events = [{'tick': 20, 'action': 'fail',    'link': 'mtn'},
                       {'tick': 25, 'action': 'fail',    'link': 'airtel'},
                       {'tick': 80, 'action': 'recover', 'link': 'mtn'},
                       {'tick': 85, 'action': 'recover', 'link': 'airtel'}]
        res = self._run_ticks(monitor, fail_events)
        monitor.stop()
        res['name']        = 'Dual Cellular Failure'
        res['description'] = 'Both MTN and Airtel fail. All traffic routes through SpectraNet.'
        return res

    def _scenario_mtn_congestion(self):
        monitor = self._fresh_monitor()
        monitor.start()
        time.sleep(0.1)
        fail_events = [{'tick': 20, 'action': 'congest',   'link': 'mtn'},
                       {'tick': 80, 'action': 'decongest', 'link': 'mtn'}]
        res = self._run_ticks(monitor, fail_events)
        monitor.stop()
        res['name']        = 'MTN Congestion'
        res['description'] = 'MTN becomes congested at t=20s. Dynamic path selection shifts traffic to Airtel.'
        return res

    # ------------------------------------------------------------------ #
    # Core tick runner
    # ------------------------------------------------------------------ #

    def _run_ticks(self, monitor, fail_events):
        qos     = QoSEngine()
        metrics = []

        link_packets    = defaultdict(int)
        class_packets   = defaultdict(int)
        failover_ticks  = []   # ticks where a failover was recorded
        prev_links      = {}   # traffic_class → selected link (to detect switchovers)

        for tick in range(1, TICKS + 1):
            # Apply scenario events
            for ev in fail_events:
                if ev['tick'] == tick:
                    if ev['action'] == 'fail':
                        monitor.simulate_failure(ev['link'])
                    elif ev['action'] == 'recover':
                        monitor.simulate_recovery(ev['link'])
                    elif ev['action'] == 'congest':
                        monitor.simulate_congestion(ev['link'], True)
                    elif ev['action'] == 'decongest':
                        monitor.simulate_congestion(ev['link'], False)

            # Update link probe metrics
            monitor._run_probes()

            tick_routing = defaultdict(int)
            tick_class   = defaultdict(int)
            ehr_on_spectranet = 0
            ehr_total         = 0
            failover_detected = False

            for _ in range(PKTS_PER_TICK):
                vlan_id     = random.choice([10, 20, 30, 40])
                application = random.choice(VLAN_APP_MAP.get(vlan_id, ['general']))
                tc          = self.classifier.classify(vlan_id=vlan_id, application=application)

                link, reason = self.selector.select(tc, monitor.links)
                if link:
                    monitor.record_packet(link, AVG_PKT_BYTES)
                    tick_routing[link] += 1
                    link_packets[link] += 1

                tick_class[tc] += 1
                class_packets[tc] += 1

                if tc == 'CRITICAL':
                    ehr_total += 1
                    if link == 'spectranet':
                        ehr_on_spectranet += 1

                # Detect failover (link changed for same class)
                if prev_links.get(tc) and prev_links[tc] != link and link:
                    failover_detected = True
                prev_links[tc] = link

            if failover_detected:
                failover_ticks.append(tick)

            monitor.update_utilization()
            link_s = monitor.get_status()

            metrics.append({
                'tick':    tick,
                'routing': dict(tick_routing),
                'classes': dict(tick_class),
                'links':   {n: {
                    'latency':  link_s[n]['latency_ms'],
                    'jitter':   link_s[n]['jitter_ms'],
                    'loss':     link_s[n]['packet_loss_pct'],
                    'util':     link_s[n]['utilization_pct'],
                    'up':       link_s[n]['available'],
                } for n in link_s},
                'ehr_on_spectranet': ehr_on_spectranet,
                'ehr_total':         ehr_total,
            })

        # Aggregate results
        total_pkts   = TICKS * PKTS_PER_TICK
        link_pct     = {n: round(link_packets[n] / total_pkts * 100, 1) for n in WAN_LINKS}
        class_pct    = {tc: round(class_packets[tc] / total_pkts * 100, 1) for tc in TRAFFIC_CLASSES}
        ehr_pct_on_sn = round(
            sum(m['ehr_on_spectranet'] for m in metrics) /
            max(1, sum(m['ehr_total'] for m in metrics)) * 100, 1
        )

        # Per-link average metrics (excluding down periods)
        link_avgs = {}
        for n in WAN_LINKS:
            lat_samples  = [m['links'][n]['latency']  for m in metrics if m['links'][n]['up'] and m['links'][n]['latency'] < 9000]
            jit_samples  = [m['links'][n]['jitter']   for m in metrics if m['links'][n]['up'] and m['links'][n]['latency'] < 9000]
            loss_samples = [m['links'][n]['loss']      for m in metrics if m['links'][n]['up'] and m['links'][n]['latency'] < 9000]
            uptime_pct   = round(sum(1 for m in metrics if m['links'][n]['up']) / len(metrics) * 100, 1)
            link_avgs[n] = {
                'avg_latency':  round(statistics.mean(lat_samples),  1) if lat_samples  else 'N/A',
                'avg_jitter':   round(statistics.mean(jit_samples),  1) if jit_samples  else 'N/A',
                'avg_loss':     round(statistics.mean(loss_samples), 2) if loss_samples else 'N/A',
                'uptime_pct':   uptime_pct,
            }

        # Failover time: IP SLA detects in ≤5 seconds, rerouting <1 second
        failover_time_s = len(failover_ticks) * SLA_DETECT_TIME if failover_ticks else 0

        return {
            'ticks':            TICKS,
            'total_packets':    total_pkts,
            'link_distribution': link_pct,
            'class_distribution': class_pct,
            'link_averages':    link_avgs,
            'ehr_pct_on_spectranet': ehr_pct_on_sn,
            'failover_events':  len(failover_ticks),
            'failover_ticks':   failover_ticks,
            'metrics':          metrics,
            'events':           monitor.get_events(),
        }

    def _fresh_monitor(self):
        return LinkMonitor()


# IP SLA detection latency (Chapter 3, Section 3.7)
SLA_DETECT_TIME = 5   # seconds
