"""
Dynamic Path Selection Engine.
Implements the failover algorithm from Chapter 3, Section 3.7 and Figure 3.5.

Decision logic:
  CRITICAL (EHR)     → SpectraNet primary  → best cellular fallback
  HIGH_PRIORITY      → lowest latency any  → SpectraNet if cellular fails
  NORMAL             → best cellular       → SpectraNet last resort
  LOW_PRIORITY       → lowest utilization  → any available
"""


class PathSelector:

    def select(self, traffic_class: str, links: dict) -> tuple:
        """
        Returns (link_name, reason).
        link_name is None if no link is available.
        """
        if traffic_class == 'CRITICAL':
            return self._critical(links)
        elif traffic_class == 'HIGH_PRIORITY':
            return self._high_priority(links)
        elif traffic_class == 'NORMAL':
            return self._normal(links)
        else:
            return self._low_priority(links)

    # ------------------------------------------------------------------ #
    # Per-class selection strategies (Chapter 3, Table 3.3)
    # ------------------------------------------------------------------ #

    def _critical(self, links):
        # 1. SpectraNet if healthy for critical SLA
        sn = links.get('spectranet')
        if sn and sn.is_healthy('CRITICAL'):
            return 'spectranet', 'SpectraNet healthy — primary for EHR'

        # 2. Failover: best cellular by latency
        best = self._best_latency(['mtn', 'airtel'], links, 'CRITICAL')
        if best:
            return best, f'FAILOVER → {best.upper()} (SpectraNet unavailable)'

        # 3. Emergency: any up link
        for name in ('spectranet', 'mtn', 'airtel'):
            lnk = links.get(name)
            if lnk and lnk.available:
                return name, f'EMERGENCY — only {name.upper()} available'

        return None, 'ALL LINKS DOWN — CRITICAL EHR FAILURE'

    def _high_priority(self, links):
        # Lowest latency among all healthy links
        best = self._best_latency(['mtn', 'airtel', 'spectranet'], links, 'NORMAL')
        if best:
            lat = round(links[best].latency_ms, 1)
            return best, f'{best.upper()} lowest latency ({lat} ms)'

        # Fallback: SpectraNet if available
        sn = links.get('spectranet')
        if sn and sn.available:
            return 'spectranet', 'Fallback to SpectraNet (cellular degraded)'

        return None, 'NO AVAILABLE LINKS'

    def _normal(self, links):
        # Best cellular link
        best = self._best_latency(['mtn', 'airtel'], links, 'NORMAL')
        if best:
            return best, f'{best.upper()} best cellular option'

        # Last resort: SpectraNet (expensive — minimise usage)
        sn = links.get('spectranet')
        if sn and sn.available:
            return 'spectranet', 'LAST RESORT → SpectraNet (cellular down)'

        return None, 'NO AVAILABLE LINKS'

    def _low_priority(self, links):
        # Lowest utilisation cellular
        best = self._lowest_util(['mtn', 'airtel'], links)
        if best:
            return best, f'{best.upper()} lowest utilisation'

        # Any available link
        for name in ('mtn', 'airtel', 'spectranet'):
            lnk = links.get(name)
            if lnk and lnk.available:
                return name, f'Only {name.upper()} available'

        return None, 'NO AVAILABLE LINKS'

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #

    def _best_latency(self, candidates, links, traffic_class):
        healthy = [
            (n, links[n]) for n in candidates
            if links.get(n) and links[n].is_healthy(traffic_class)
        ]
        if not healthy:
            return None
        return min(healthy, key=lambda x: x[1].latency_ms)[0]

    def _lowest_util(self, candidates, links):
        available = [
            (n, links[n]) for n in candidates
            if links.get(n) and links[n].available
        ]
        if not available:
            return None
        return min(available, key=lambda x: x[1].utilization_pct)[0]
