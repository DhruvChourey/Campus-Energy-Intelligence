from flask import Flask, jsonify, request
from flask_cors import CORS
import random
from engine import (
    campus_snapshot,
    daily_profile,
    compare_scenarios,
    generate_scenario_analysis,
    monthly_trend,
    BUILDINGS,
    ENERGY_SOURCES,
    CAMPUS_BASELINE,
)

app = Flask(__name__)
CORS(app)


# ─── Existing Sustainability Week Endpoint ─────────────────────────────────

def generate_week_data():
    """Return realistic-feeling weekly green-point data."""
    base = [45, 60, 52, 70, 65, 48, 55]
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    daily = []
    for i, d in enumerate(days):
        jitter = random.randint(-6, 6)
        daily.append({'day': d, 'points': max(10, base[i] + jitter)})
    return daily


def generate_insight(daily):
    """Pick a human, encouraging micro-copy line."""
    best = max(daily, key=lambda x: x['points'])
    week_total = sum(d['points'] for d in daily)
    options = [
        f"You're 12% more consistent than last week.",
        f"You saved more energy on {best['day']} — nice work 🌿",
        f"Your best day was {best['day']} — keep that momentum going.",
        f"Small steps add up — you've earned {week_total} points so far.",
    ]
    message = random.choice(options)
    return {
        'message': message,
        'weekTotal': week_total,
        'bestDay': best['day'],
    }


@app.route('/api/sustainability/week')
def sustainability_week():
    daily = generate_week_data()
    insight = generate_insight(daily)
    return jsonify({'daily': daily, 'insight': insight})


# ─── Digital Twin API Endpoints ────────────────────────────────────────────

@app.route('/api/twin/snapshot')
def twin_snapshot():
    """Real-time campus energy snapshot."""
    snap = campus_snapshot()
    return jsonify(snap)


@app.route('/api/twin/daily')
def twin_daily():
    """24-hour energy profile for today."""
    profile = daily_profile()
    snap = campus_snapshot()
    return jsonify({
        'profile': profile,
        'summary': snap,
    })


@app.route('/api/twin/buildings')
def twin_buildings():
    """Per-building energy breakdown."""
    snap = campus_snapshot()
    return jsonify({
        'buildings': snap['buildings'],
        'total_consumption_kw': snap['energy']['total_consumption_kw'],
    })


@app.route('/api/twin/scenario', methods=['POST'])
def twin_scenario():
    """
    Compare baseline vs proposed scenario.

    POST body (JSON):
      {
        "temperature_offset_c": 3,
        "population_change_pct": 15,
        "solar_output_change_pct": -20,
        "grid_tariff_change_pct": 25,
        "equipment_failure": true
      }
    """
    body = request.get_json(force=True, silent=True) or {}
    result = compare_scenarios(base_overrides=None, new_overrides=body)
    result['analysis'] = generate_scenario_analysis(body, result)
    return jsonify(result)


@app.route('/api/twin/monthly')
def twin_monthly():
    """12-month historical trend."""
    return jsonify({'months': monthly_trend()})


@app.route('/api/twin/sources')
def twin_sources():
    """Current energy source configuration."""
    return jsonify(ENERGY_SOURCES)


@app.route('/api/twin/meta')
def twin_meta():
    """Campus metadata — building list, source capacities, baseline."""
    return jsonify({
        'buildings': [{'id': b['id'], 'name': b['name'], 'type': b['type']}
                      for b in BUILDINGS],
        'sources': ENERGY_SOURCES,
        'baseline': CAMPUS_BASELINE,
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
