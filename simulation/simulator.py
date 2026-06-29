"""
Main SD-WAN Simulation Engine.
Generates synthetic hospital traffic, classifies it, selects WAN paths,
and collects metrics for Chapter 4 analysis.
"""

import random
import time
import threading
from collections import defaultdict

from core.constants import (
    TRAFFIC_MIX, VLAN_TRAFFIC_MIX, VLANS, WAN_LINKS, TRAFFIC_CLASSES
)
from core.link_monitor    import LinkMonitor
from core.traffic_classifier import TrafficClassifier
from core.path_selector   import PathSelector
from core.qos_engine      import QoSEngine


PACKETS_PER_SECOND = 50   # simulated packets/tick for web mode
AVG_PACKET_BYTES   = 1400


class Simulator:
    """
    Drives the simulation loop.
    Thread-safe; supports live dashboard queries and batch scenario runs.
    """

    def __init__(self):
        self.monitor    = LinkMonitor()
        self.classifier = TrafficClassifier()
        self.selector   = PathSelector()
        self.qos        = QoSEngine()

        self._lock      = threading.Lock()
        self._running   = False
        self._thread    = None

        # Cumulative counters
        self.total_packets  = 0
        self.total_bytes    = 0
        self.routing_log    = []          # last N routing decisions
        self.tick_metrics   = []          # per-tick summary (for charts)
        self._tick          = 0

        # Per-link packet counters (for this session)
        self.link_counters  = defaultdict(int)
        # Per-class packet counters
        self.class_counters = defaultdict(int)

        # Failover tracking
        self.failover_events = []

    # ------------------------------------------------------------------ #
    # Lifecycle
    # ------------------------------------------------------------------ #

    def start(self):
        self.monitor.start()
        self._running = True
        self._thread  = threading.Thread(target=self._sim_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        self.monitor.stop()

    def reset(self):
        with self._lock:
            self.monitor.reset_all()
            self.qos.reset()
            self.total_packets  = 0
            self.total_bytes    = 0
            self.routing_log.clear()
            self.tick_metrics.clear()
            self.link_counters.clear()
            self.class_counters.clear()
            self.failover_events.clear()
            self._tick = 0

    # ------------------------------------------------------------------ #
    # Main loop (1 tick = 1 simulated second)
    # ------------------------------------------------------------------ #

    def _sim_loop(self):
        while self._running:
            self._process_tick()
            time.sleep(1)

    def _process_tick(self):
        with self._lock:
            self._tick += 1
            tick_start = time.time()

            link_statuses = self.monitor.links

            # Generate PACKETS_PER_SECOND synthetic packets
            tick_routing = defaultdict(int)   # link → count this tick
            tick_class   = defaultdict(int)   # class → count this tick

            for _ in range(PACKETS_PER_SECOND):
                pkt = self._generate_packet()
                tc  = self.classifier.classify(
                    vlan_id=pkt['vlan_id'],
                    application=pkt['application']
                )
                pkt['traffic_class'] = tc
                pkt = self.qos.mark_and_enqueue(pkt)

                link, reason = self.selector.select(tc, link_statuses)
                pkt['selected_link'] = link
                pkt['reason']        = reason

                if link:
                    self.monitor.record_packet(link, pkt['size_bytes'])
                    tick_routing[link] += 1
                    self.link_counters[link] += 1

                tick_class[tc] += 1
                self.class_counters[tc] += 1
                self.total_packets += 1
                self.total_bytes   += pkt['size_bytes']

                # Keep a rolling log of recent decisions (for dashboard)
                self.routing_log.append({
                    'ts':    time.strftime('%H:%M:%S'),
                    'app':   pkt['application'],
                    'vlan':  pkt['vlan_id'],
                    'class': tc,
                    'link':  link or 'NONE',
                    'dscp':  pkt['dscp_name'],
                    'reason': reason,
                })

            if len(self.routing_log) > 200:
                self.routing_log = self.routing_log[-200:]

            self.monitor.update_utilization()

            # Record tick summary for timeline charts
            link_s = self.monitor.get_status()
            self.tick_metrics.append({
                'tick':   self._tick,
                'ts':     time.strftime('%H:%M:%S'),
                'links':  {n: {
                    'latency':  link_s[n]['latency_ms'],
                    'jitter':   link_s[n]['jitter_ms'],
                    'loss':     link_s[n]['packet_loss_pct'],
                    'util':     link_s[n]['utilization_pct'],
                    'up':       link_s[n]['available'],
                } for n in link_s},
                'routing': dict(tick_routing),
                'classes': dict(tick_class),
            })
            if len(self.tick_metrics) > 300:
                self.tick_metrics = self.tick_metrics[-300:]

            # Absorb any new failover events from monitor
            for ev in self.monitor.get_events():
                if ev not in self.failover_events:
                    self.failover_events.append(ev)
            if len(self.failover_events) > 50:
                self.failover_events = self.failover_events[-50:]

    # ------------------------------------------------------------------ #
    # Packet generator
    # ------------------------------------------------------------------ #

    def _generate_packet(self) -> dict:
        vlan_id = random.choice([10, 20, 30, 40])
        app_choices = VLAN_TRAFFIC_MIX.get(vlan_id, ['web_browsing'])
        application = random.choice(app_choices)
        size = random.randint(64, 1500)
        return {
            'vlan_id':    vlan_id,
            'application': application,
            'size_bytes': size,
            'ts':         time.time(),
        }

    # ------------------------------------------------------------------ #
    # Dashboard data helpers (thread-safe reads)
    # ------------------------------------------------------------------ #

    def get_dashboard_state(self) -> dict:
        with self._lock:
            link_statuses = self.monitor.get_status()
            total = self.total_packets or 1

            # Traffic distribution per link (%)
            distribution = {
                name: round((self.link_counters.get(name, 0) / total) * 100, 1)
                for name in WAN_LINKS
            }
            class_dist = {
                tc: round((self.class_counters.get(tc, 0) / total) * 100, 1)
                for tc in TRAFFIC_CLASSES
            }

            # Cost saving: ideal is 0% of total through SpectraNet for non-EHR
            spectranet_pct  = distribution.get('spectranet', 0)
            critical_pct    = class_dist.get('CRITICAL', 0)
            cost_saving_pct = max(0, round(100 - spectranet_pct - critical_pct, 1))

            # Current routing table (one row per class)
            routing_table = []
            for tc in TRAFFIC_CLASSES:
                fake_pkt  = {'traffic_class': tc}
                link, why = self.selector.select(tc, self.monitor.links)
                routing_table.append({
                    'class':    tc,
                    'label':    TRAFFIC_CLASSES[tc]['label'],
                    'link':     (link or 'NONE').upper(),
                    'reason':   why,
                    'dscp':     TRAFFIC_CLASSES[tc]['dscp'],
                    'color':    TRAFFIC_CLASSES[tc]['color'],
                })

            # Timeline data (last 60 ticks)
            timeline = self.tick_metrics[-60:]

            return {
                'links':          link_statuses,
                'distribution':   distribution,
                'class_dist':     class_dist,
                'routing_table':  routing_table,
                'timeline':       timeline,
                'events':         self.monitor.get_events(15),
                'routing_log':    self.routing_log[-20:],
                'total_packets':  self.total_packets,
                'total_mb':       round(self.total_bytes / 1_000_000, 2),
                'tick':           self._tick,
                'cost_saving_pct': cost_saving_pct,
                'spectranet_pct': spectranet_pct,
            }

    # ------------------------------------------------------------------ #
    # Scenario controls (exposed to dashboard API)
    # ------------------------------------------------------------------ #

    def trigger_link_failure(self, link_name: str):
        self.monitor.simulate_failure(link_name)

    def trigger_link_recovery(self, link_name: str):
        self.monitor.simulate_recovery(link_name)

    def trigger_congestion(self, link_name: str, on: bool = True):
        self.monitor.simulate_congestion(link_name, on)
