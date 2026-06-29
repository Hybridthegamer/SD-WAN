"""
Simulates Cisco IP SLA probing on each WAN link.
Probes every SLA_PROBE_INTERVAL seconds; updates latency, jitter, and packet loss.
Supports injecting failures and congestion for scenario testing.
"""

import random
import math
import time
import threading
from core.constants import WAN_LINKS, CRITICAL_THRESHOLDS, NORMAL_THRESHOLDS, SLA_PROBE_INTERVAL


class LinkStatus:
    def __init__(self, name, config):
        self.name = name
        self.config = config
        self.latency_ms = float(config['base_latency_ms'])
        self.jitter_ms = float(config['base_jitter_ms'])
        self.packet_loss_pct = float(config['base_loss_pct'])
        self.available = True
        self.congested = False
        self.utilization_pct = 0.0
        self.bytes_sent = 0
        self.packets_routed = 0
        self._history = []   # (timestamp, latency, jitter, loss)

    def is_healthy(self, traffic_class='NORMAL'):
        if not self.available:
            return False
        thr = CRITICAL_THRESHOLDS if traffic_class == 'CRITICAL' else NORMAL_THRESHOLDS
        return (
            self.latency_ms < thr['latency_ms']
            and self.jitter_ms < thr['jitter_ms']
            and self.packet_loss_pct < thr['packet_loss_pct']
        )

    def record_history(self):
        self._history.append({
            'ts':   time.time(),
            'lat':  round(self.latency_ms, 2),
            'jit':  round(self.jitter_ms, 2),
            'loss': round(self.packet_loss_pct, 3),
            'up':   self.available,
        })
        # Keep last 120 samples (~10 min at 5s interval)
        if len(self._history) > 120:
            self._history.pop(0)

    def get_history(self):
        return list(self._history)

    def to_dict(self):
        return {
            'name':              self.name,
            'display_name':      self.config['display_name'],
            'interface':         self.config['interface'],
            'ip':                self.config['ip'],
            'role':              self.config['role'],
            'latency_ms':        round(self.latency_ms, 1),
            'jitter_ms':         round(self.jitter_ms, 1),
            'packet_loss_pct':   round(self.packet_loss_pct, 2),
            'available':         self.available,
            'congested':         self.congested,
            'utilization_pct':   round(self.utilization_pct, 1),
            'packets_routed':    self.packets_routed,
            'healthy_critical':  self.is_healthy('CRITICAL'),
            'healthy_normal':    self.is_healthy('NORMAL'),
            'cost_per_gb':       self.config['cost_per_gb'],
        }


class LinkMonitor:
    """
    Continuous IP SLA monitor for all three WAN links.
    Call start() to begin background probing.
    """

    def __init__(self):
        self.links = {name: LinkStatus(name, cfg) for name, cfg in WAN_LINKS.items()}
        self._running = False
        self._thread = None
        self._lock = threading.Lock()
        self._events = []          # failover / congestion events
        self._step = 0             # probe step counter

    # ------------------------------------------------------------------ #
    # Lifecycle
    # ------------------------------------------------------------------ #

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._probe_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _probe_loop(self):
        while self._running:
            self._run_probes()
            time.sleep(SLA_PROBE_INTERVAL)

    # ------------------------------------------------------------------ #
    # Probe Logic
    # ------------------------------------------------------------------ #

    def _run_probes(self):
        with self._lock:
            self._step += 1
            for name, link in self.links.items():
                if not link.available:
                    link.latency_ms = 9999.0
                    link.jitter_ms = 9999.0
                    link.packet_loss_pct = 100.0
                    link.record_history()
                    continue

                base = link.config

                if link.congested:
                    # Congested: high latency, jitter and loss
                    lat  = base['base_latency_ms'] * random.uniform(2.5, 4.0)
                    jit  = base['base_jitter_ms']  * random.uniform(3.0, 6.0)
                    loss = base['base_loss_pct']   * random.uniform(4.0, 8.0)
                else:
                    # Normal: Gaussian noise around baseline
                    lat  = max(1.0,  base['base_latency_ms'] + random.gauss(0, 8))
                    jit  = max(0.1,  base['base_jitter_ms']  + random.gauss(0, 2))
                    loss = max(0.0,  base['base_loss_pct']   + random.gauss(0, 0.05))

                link.latency_ms = round(lat, 2)
                link.jitter_ms  = round(jit, 2)
                link.packet_loss_pct = round(min(loss, 100.0), 3)
                link.record_history()

    # ------------------------------------------------------------------ #
    # Scenario controls
    # ------------------------------------------------------------------ #

    def simulate_failure(self, link_name: str):
        with self._lock:
            lnk = self.links[link_name]
            lnk.available = False
            self._log_event('LINK_DOWN', link_name, f'{WAN_LINKS[link_name]["display_name"]} link failed')

    def simulate_recovery(self, link_name: str):
        with self._lock:
            lnk = self.links[link_name]
            lnk.available = True
            lnk.congested = False
            lnk.latency_ms = WAN_LINKS[link_name]['base_latency_ms']
            lnk.jitter_ms  = WAN_LINKS[link_name]['base_jitter_ms']
            lnk.packet_loss_pct = WAN_LINKS[link_name]['base_loss_pct']
            self._log_event('LINK_UP', link_name, f'{WAN_LINKS[link_name]["display_name"]} link restored')

    def simulate_congestion(self, link_name: str, congested: bool = True):
        with self._lock:
            self.links[link_name].congested = congested
            state = 'CONGESTION' if congested else 'CONGESTION_CLEARED'
            msg = (f'{WAN_LINKS[link_name]["display_name"]} congestion detected'
                   if congested else
                   f'{WAN_LINKS[link_name]["display_name"]} congestion cleared')
            self._log_event(state, link_name, msg)

    def reset_all(self):
        with self._lock:
            for name in self.links:
                self.simulate_recovery(name)
            self._events.clear()

    # ------------------------------------------------------------------ #
    # Metric updates (called by simulator)
    # ------------------------------------------------------------------ #

    def record_packet(self, link_name: str, size_bytes: int = 1500):
        lnk = self.links.get(link_name)
        if lnk:
            lnk.packets_routed += 1
            lnk.bytes_sent += size_bytes

    def update_utilization(self):
        total = sum(lnk.packets_routed for lnk in self.links.values())
        if total == 0:
            return
        for lnk in self.links.values():
            lnk.utilization_pct = round((lnk.packets_routed / total) * 100, 1)

    # ------------------------------------------------------------------ #
    # Read helpers
    # ------------------------------------------------------------------ #

    def get_status(self):
        return {name: lnk.to_dict() for name, lnk in self.links.items()}

    def get_link(self, name: str) -> LinkStatus:
        return self.links.get(name)

    def get_events(self, last_n: int = 20):
        return list(self._events[-last_n:])

    # ------------------------------------------------------------------ #
    # Internal
    # ------------------------------------------------------------------ #

    def _log_event(self, event_type: str, link_name: str, message: str):
        self._events.append({
            'type':    event_type,
            'link':    link_name,
            'message': message,
            'ts':      time.time(),
            'ts_str':  time.strftime('%H:%M:%S'),
        })
        if len(self._events) > 200:
            self._events.pop(0)
