#!/usr/bin/env python3
"""
Entry point — launches the SD-WAN live dashboard.
Usage:  python run.py [--port 5000]
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))


def main():
    parser = argparse.ArgumentParser(description='First Rivers Hospital SD-WAN Dashboard')
    parser.add_argument('--port', type=int, default=5000, help='Port (default 5000)')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='Host (default 0.0.0.0)')
    args = parser.parse_args()

    print('='*60)
    print('  First Rivers Hospital — Hybrid SD-WAN Simulation')
    print('='*60)
    print(f'  Dashboard: http://localhost:{args.port}')
    print('  Press Ctrl+C to stop')
    print('='*60)

    from dashboard.app import run_dashboard
    run_dashboard(host=args.host, port=args.port)


if __name__ == '__main__':
    main()
