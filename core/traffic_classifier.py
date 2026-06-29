"""
Application-aware traffic classifier.
Identifies traffic class from VLAN, destination port, or application name.
Implements the classification described in Chapter 3, Section 3.8.
"""

from core.constants import VLANS, APP_TO_CLASS, PORT_TO_APP, TRAFFIC_CLASSES


class TrafficClassifier:

    def classify(self, vlan_id: int = None, dst_port: int = None, application: str = None) -> str:
        """
        Returns one of: CRITICAL, HIGH_PRIORITY, NORMAL, LOW_PRIORITY.
        Highest-specificity classifier wins (application > port > VLAN).
        """
        if application:
            tc = APP_TO_CLASS.get(application)
            if tc:
                return tc

        if dst_port:
            app = PORT_TO_APP.get(dst_port)
            if app:
                tc = APP_TO_CLASS.get(app)
                if tc and tc != 'NORMAL':
                    return tc

        if vlan_id:
            vlan = VLANS.get(vlan_id)
            if vlan:
                return vlan['traffic_class']

        return 'NORMAL'

    def get_dscp(self, traffic_class: str) -> int:
        return TRAFFIC_CLASSES.get(traffic_class, {}).get('dscp', 0)

    def describe(self, traffic_class: str) -> str:
        return TRAFFIC_CLASSES.get(traffic_class, {}).get('description', 'Unknown')
