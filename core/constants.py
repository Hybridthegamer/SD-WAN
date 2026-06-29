# SLA Thresholds per Chapter 3, Section 3.7.1
CRITICAL_THRESHOLDS = {
    'latency_ms': 150,
    'jitter_ms': 30,
    'packet_loss_pct': 1.0,
}

NORMAL_THRESHOLDS = {
    'latency_ms': 250,
    'jitter_ms': 30,
    'packet_loss_pct': 3.0,
}

# IP SLA probe interval (seconds)
SLA_PROBE_INTERVAL = 5

# VLAN and IP Addressing Scheme - Table 3.1
VLANS = {
    10: {'name': 'Reception',       'network': '192.168.10.0/24', 'gateway': '192.168.10.1',  'traffic_class': 'NORMAL'},
    20: {'name': 'Nursing Station', 'network': '192.168.20.0/24', 'gateway': '192.168.20.1',  'traffic_class': 'HIGH_PRIORITY'},
    30: {'name': 'EHR Records',     'network': '192.168.30.0/24', 'gateway': '192.168.30.1',  'traffic_class': 'CRITICAL'},
    40: {'name': 'Admin Office',    'network': '192.168.40.0/24', 'gateway': '192.168.40.1',  'traffic_class': 'LOW_PRIORITY'},
    99: {'name': 'Management',      'network': '192.168.99.0/24', 'gateway': '192.168.99.1',  'traffic_class': 'NORMAL'},
}

# WAN Link Configuration - Table 3.2
WAN_LINKS = {
    'mtn': {
        'display_name':    'MTN',
        'interface':       'GigabitEthernet0/0',
        'ip':              '10.1.1.1/30',
        'gateway':         '10.1.1.2',
        'role':            'Primary for non-critical',
        'cost_per_gb':     0.5,       # relative cost units
        'base_latency_ms': 80,
        'base_jitter_ms':  15,
        'base_loss_pct':   0.5,
        'bandwidth_mbps':  20,
    },
    'airtel': {
        'display_name':    'Airtel',
        'interface':       'GigabitEthernet0/1',
        'ip':              '10.2.2.1/30',
        'gateway':         '10.2.2.2',
        'role':            'Secondary for non-critical',
        'cost_per_gb':     0.4,
        'base_latency_ms': 90,
        'base_jitter_ms':  18,
        'base_loss_pct':   0.8,
        'bandwidth_mbps':  18,
    },
    'spectranet': {
        'display_name':    'SpectraNet',
        'interface':       'GigabitEthernet0/2',
        'ip':              '10.3.3.1/30',
        'gateway':         '10.3.3.2',
        'role':            'Primary for EHR (critical)',
        'cost_per_gb':     2.5,       # most expensive
        'base_latency_ms': 25,
        'base_jitter_ms':  5,
        'base_loss_pct':   0.1,
        'bandwidth_mbps':  50,
    },
}

# Traffic Classes and Link Assignments - Table 3.3
TRAFFIC_CLASSES = {
    'CRITICAL': {
        'label':        'Critical',
        'applications': ['EHR', 'patient_records', 'lab_results'],
        'primary_link': 'spectranet',
        'fallback':     'best_cellular',
        'dscp':         46,   # EF - Expedited Forwarding
        'bw_percent':   40,
        'description':  'Electronic Health Records and Patient Data',
        'color':        '#dc3545',
    },
    'HIGH_PRIORITY': {
        'label':        'High Priority',
        'applications': ['VoIP', 'video_consult', 'telemedicine'],
        'primary_link': 'lowest_latency',
        'fallback':     'spectranet',
        'dscp':         26,   # AF31
        'bw_percent':   30,
        'description':  'Voice and Video Communications',
        'color':        '#fd7e14',
    },
    'NORMAL': {
        'label':        'Normal',
        'applications': ['email', 'web_browsing', 'general'],
        'primary_link': 'best_cellular',
        'fallback':     'spectranet',
        'dscp':         10,   # AF11
        'bw_percent':   20,
        'description':  'Email and General Web Traffic',
        'color':        '#0d6efd',
    },
    'LOW_PRIORITY': {
        'label':        'Low Priority',
        'applications': ['updates', 'backups', 'bulk_transfers'],
        'primary_link': 'lowest_utilization',
        'fallback':     'any',
        'dscp':         0,    # Best Effort
        'bw_percent':   10,
        'description':  'Background and Bulk Transfers',
        'color':        '#6c757d',
    },
}

# Port-to-Application mapping (simulates deep packet inspection)
PORT_TO_APP = {
    443:  'EHR',
    8443: 'EHR',
    8080: 'EHR',
    5060: 'VoIP',
    5061: 'VoIP',
    3478: 'VoIP',
    587:  'email',
    993:  'email',
    995:  'email',
    80:   'web_browsing',
    21:   'bulk_transfers',
    20:   'bulk_transfers',
}

APP_TO_CLASS = {
    'EHR':            'CRITICAL',
    'patient_records': 'CRITICAL',
    'lab_results':    'CRITICAL',
    'VoIP':           'HIGH_PRIORITY',
    'video_consult':  'HIGH_PRIORITY',
    'telemedicine':   'HIGH_PRIORITY',
    'email':          'NORMAL',
    'web_browsing':   'NORMAL',
    'general':        'NORMAL',
    'updates':        'LOW_PRIORITY',
    'backups':        'LOW_PRIORITY',
    'bulk_transfers': 'LOW_PRIORITY',
}

# Realistic traffic mix for a hospital (% of total packets)
TRAFFIC_MIX = {
    'EHR':           0.25,
    'patient_records': 0.08,
    'lab_results':   0.07,
    'VoIP':          0.10,
    'video_consult': 0.05,
    'telemedicine':  0.05,
    'email':         0.15,
    'web_browsing':  0.15,
    'updates':       0.05,
    'backups':       0.05,
}

VLAN_TRAFFIC_MIX = {
    10: ['web_browsing', 'email', 'general'],
    20: ['EHR', 'VoIP', 'patient_records'],
    30: ['EHR', 'patient_records', 'lab_results'],
    40: ['email', 'web_browsing', 'updates', 'backups'],
    99: ['general'],
}
