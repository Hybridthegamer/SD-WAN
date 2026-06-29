#!/usr/bin/env python3
"""
Batch scenario runner — generates Chapter 4 results tables and CSVs.
Usage:  python run_scenarios.py
Outputs are saved to the results/ directory.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from simulation.scenarios       import ScenarioRunner
from simulation.metrics_collector import save_all, print_summary_table


def main():
    print('='*70)
    print('  First Rivers Hospital SD-WAN — Chapter 4 Scenario Analysis')
    print('  Cisco PPDIOO Methodology — Operate & Optimise Phase')
    print('='*70)
    print()
    print('  Running 6 test scenarios (120 simulated seconds each)...')
    print()

    runner  = ScenarioRunner()
    results = runner.run_all()

    print_summary_table(results)
    save_all(results)

    print('\n  Done. Use these results for Chapter 4 tables and discussion.')


if __name__ == '__main__':
    main()
