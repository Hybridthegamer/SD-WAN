"""
Flask web dashboard for the First Rivers Hospital SD-WAN simulation.
Provides real-time monitoring, scenario controls, and metrics visualisation.
"""

import json
import time
from flask import Flask, render_template, jsonify, request, Response, stream_with_context

from simulation.simulator import Simulator

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sdwan-frh-2025'

# Single global simulator instance shared across requests
sim = Simulator()
sim.start()


# ------------------------------------------------------------------ #
# Pages
# ------------------------------------------------------------------ #

@app.route('/')
def index():
    return render_template('index.html')


# ------------------------------------------------------------------ #
# API: current state (polled every second by the dashboard)
# ------------------------------------------------------------------ #

@app.route('/api/state')
def api_state():
    return jsonify(sim.get_dashboard_state())


# ------------------------------------------------------------------ #
# API: scenario controls
# ------------------------------------------------------------------ #

@app.route('/api/scenario', methods=['POST'])
def api_scenario():
    data   = request.get_json(force=True, silent=True) or {}
    action = data.get('action', '')
    link   = data.get('link', '')

    dispatch = {
        'fail':      lambda: sim.trigger_link_failure(link),
        'recover':   lambda: sim.trigger_link_recovery(link),
        'congest':   lambda: sim.trigger_congestion(link, True),
        'decongest': lambda: sim.trigger_congestion(link, False),
        'reset':     lambda: sim.reset(),
    }

    fn = dispatch.get(action)
    if fn is None:
        return jsonify({'ok': False, 'error': f'Unknown action: {action}'}), 400

    fn()
    return jsonify({'ok': True, 'action': action, 'link': link})


# ------------------------------------------------------------------ #
# Server-Sent Events stream (used by JS EventSource for live updates)
# ------------------------------------------------------------------ #

@app.route('/api/stream')
def api_stream():
    def generate():
        while True:
            state = sim.get_dashboard_state()
            yield f"data: {json.dumps(state)}\n\n"
            time.sleep(1)

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
        }
    )


# ------------------------------------------------------------------ #
# Entry point
# ------------------------------------------------------------------ #

def run_dashboard(host='0.0.0.0', port=5000, debug=False):
    app.run(host=host, port=port, debug=debug, use_reloader=False, threaded=True)
