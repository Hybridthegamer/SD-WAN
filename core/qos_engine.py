"""
QoS Engine — enforces traffic prioritisation policies.
Implements the four-class QoS model from Chapter 3, Section 3.8.

Classes (with DSCP markings):
  CRITICAL      → EF  (DSCP 46) — 40% guaranteed bandwidth, strict priority
  HIGH_PRIORITY → AF31 (DSCP 26) — 30% bandwidth
  NORMAL        → AF11 (DSCP 10) — 20% bandwidth
  LOW_PRIORITY  → BE   (DSCP 0)  — 10% bandwidth (best-effort)
"""

from core.constants import TRAFFIC_CLASSES


QUEUE_WEIGHTS = {
    'CRITICAL':      40,
    'HIGH_PRIORITY': 30,
    'NORMAL':        20,
    'LOW_PRIORITY':  10,
}

_DSCP_NAMES = {
    46: 'EF',
    26: 'AF31',
    10: 'AF11',
    0:  'BE',
}


class QoSEngine:

    def __init__(self):
        self._queues = {tc: [] for tc in TRAFFIC_CLASSES}
        self._dropped = {tc: 0 for tc in TRAFFIC_CLASSES}
        self._served  = {tc: 0 for tc in TRAFFIC_CLASSES}

    def mark_and_enqueue(self, packet: dict) -> dict:
        """Set DSCP, add to queue, return annotated packet."""
        tc   = packet.get('traffic_class', 'NORMAL')
        dscp = TRAFFIC_CLASSES[tc]['dscp']
        packet['dscp']       = dscp
        packet['dscp_name']  = _DSCP_NAMES.get(dscp, str(dscp))
        packet['bw_percent'] = QUEUE_WEIGHTS[tc]
        self._queues[tc].append(packet)
        return packet

    def dequeue_batch(self, total_slots: int = 100) -> list:
        """
        Weighted fair queuing: dequeue packets proportionally to queue weights.
        Returns ordered list ready for forwarding.
        """
        out = []
        for tc, weight in QUEUE_WEIGHTS.items():
            slots = max(1, int(total_slots * weight / 100))
            q = self._queues[tc]
            batch = q[:slots]
            self._queues[tc] = q[slots:]
            self._served[tc] += len(batch)
            out.extend(batch)
        return out

    def get_stats(self) -> dict:
        return {
            tc: {
                'queued':   len(self._queues[tc]),
                'served':   self._served[tc],
                'dropped':  self._dropped[tc],
                'dscp':     TRAFFIC_CLASSES[tc]['dscp'],
                'dscp_name': _DSCP_NAMES.get(TRAFFIC_CLASSES[tc]['dscp'], ''),
                'bw_pct':   QUEUE_WEIGHTS[tc],
            }
            for tc in TRAFFIC_CLASSES
        }

    def reset(self):
        self._queues  = {tc: [] for tc in TRAFFIC_CLASSES}
        self._dropped = {tc: 0  for tc in TRAFFIC_CLASSES}
        self._served  = {tc: 0  for tc in TRAFFIC_CLASSES}
