"""
Collects scenario results and writes CSV/JSON reports for Chapter 4.
"""

import csv
import json
import os
import time
from pathlib import Path

RESULTS_DIR = Path(__file__).parent.parent / 'results'


def save_all(results: dict):
    RESULTS_DIR.mkdir(exist_ok=True)
    ts = time.strftime('%Y%m%d_%H%M%S')

    # 1. Per-scenario summary CSV (Table 4.1 / 4.2 equivalent)
    summary_rows = []
    for scenario_id, data in results.items():
        row = {
            'scenario':              scenario_id,
            'name':                  data.get('name', scenario_id),
            'total_packets':         data['total_packets'],
            'spectranet_pct':        data['link_distribution'].get('spectranet', 0),
            'mtn_pct':               data['link_distribution'].get('mtn', 0),
            'airtel_pct':            data['link_distribution'].get('airtel', 0),
            'critical_pct':          data['class_distribution'].get('CRITICAL', 0),
            'high_priority_pct':     data['class_distribution'].get('HIGH_PRIORITY', 0),
            'normal_pct':            data['class_distribution'].get('NORMAL', 0),
            'low_priority_pct':      data['class_distribution'].get('LOW_PRIORITY', 0),
            'ehr_pct_on_spectranet': data['ehr_pct_on_spectranet'],
            'failover_events':       data['failover_events'],
        }
        # Add per-link averages
        for lname in ('mtn', 'airtel', 'spectranet'):
            avg = data['link_averages'].get(lname, {})
            row[f'{lname}_avg_latency_ms']  = avg.get('avg_latency', 'N/A')
            row[f'{lname}_avg_jitter_ms']   = avg.get('avg_jitter',  'N/A')
            row[f'{lname}_avg_loss_pct']    = avg.get('avg_loss',    'N/A')
            row[f'{lname}_uptime_pct']      = avg.get('uptime_pct',  'N/A')
        summary_rows.append(row)

    summary_path = RESULTS_DIR / f'scenario_summary_{ts}.csv'
    if summary_rows:
        _write_csv(summary_path, summary_rows)

    # 2. Per-scenario tick-level latency CSV (for timeline charts)
    for scenario_id, data in results.items():
        tick_rows = []
        for m in data.get('metrics', []):
            row = {'tick': m['tick']}
            for lname in ('mtn', 'airtel', 'spectranet'):
                row[f'{lname}_latency']  = m['links'][lname]['latency']
                row[f'{lname}_jitter']   = m['links'][lname]['jitter']
                row[f'{lname}_loss']     = m['links'][lname]['loss']
                row[f'{lname}_util']     = m['links'][lname]['util']
                row[f'{lname}_up']       = m['links'][lname]['up']
            tick_rows.append(row)

        path = RESULTS_DIR / f'{scenario_id}_ticks_{ts}.csv'
        if tick_rows:
            _write_csv(path, tick_rows)

    # 3. Master JSON (all data)
    json_path = RESULTS_DIR / f'all_results_{ts}.json'
    with open(json_path, 'w') as f:
        # metrics list is large; trim it for the JSON
        slim = {}
        for k, v in results.items():
            slim[k] = {x: y for x, y in v.items() if x != 'metrics'}
        json.dump(slim, f, indent=2, default=str)

    print(f'\n  Reports saved to {RESULTS_DIR}/')
    print(f'    Summary CSV  : {summary_path.name}')
    print(f'    Full JSON    : {json_path.name}')
    return str(RESULTS_DIR)


def print_summary_table(results: dict):
    header = f"\n{'='*70}\n  CHAPTER 4 SIMULATION RESULTS SUMMARY\n{'='*70}"
    print(header)

    for scenario_id, data in results.items():
        print(f"\n  {data.get('name', scenario_id).upper()}")
        print(f"  {data.get('description', '')}")
        print(f"  {'─'*60}")

        ld = data['link_distribution']
        print(f"  Traffic Distribution:")
        print(f"    SpectraNet : {ld.get('spectranet', 0):5.1f}%")
        print(f"    MTN        : {ld.get('mtn', 0):5.1f}%")
        print(f"    Airtel     : {ld.get('airtel', 0):5.1f}%")

        print(f"  EHR on SpectraNet  : {data['ehr_pct_on_spectranet']}%")
        print(f"  Failover Events    : {data['failover_events']}")

        print(f"  Link Performance:")
        for lname in ('spectranet', 'mtn', 'airtel'):
            avg = data['link_averages'].get(lname, {})
            lat  = avg.get('avg_latency', 'N/A')
            jit  = avg.get('avg_jitter',  'N/A')
            loss = avg.get('avg_loss',    'N/A')
            up   = avg.get('uptime_pct',  'N/A')
            print(f"    {lname:<12} lat={lat}ms  jitter={jit}ms  loss={loss}%  uptime={up}%")


def _write_csv(path: Path, rows: list):
    if not rows:
        return
    with open(path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
