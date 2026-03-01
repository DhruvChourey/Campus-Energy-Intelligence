/**
 * ScenarioSimulator — What-if analysis tool for decision-makers.
 * Variables: Temperature, Student Population, Solar Output,
 *            Grid Tariff, Equipment Failure.
 */
import { useState } from 'react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Legend,
} from 'recharts';
import { fetchScenario } from '../../api/twin';

/* ── Scenario Presets ─────────────────────────────────────────────── */

const PRESETS = {
  none: { label: 'Custom', overrides: {} },
  heatwave: {
    label: '🌡️ Heatwave',
    overrides: { temperature_offset_c: 6, solar_output_change_pct: -15 },
  },
  exam_season: {
    label: '📚 Exam Season',
    overrides: { population_change_pct: 25, temperature_offset_c: 0 },
  },
  cloudy_week: {
    label: '☁️ Cloudy Week',
    overrides: { solar_output_change_pct: -40 },
  },
  tariff_hike: {
    label: '💰 Tariff Hike +25%',
    overrides: { grid_tariff_change_pct: 25 },
  },
  equipment_fail: {
    label: '⚠️ Equipment Failure',
    overrides: { equipment_failure: true },
  },
  worst_case: {
    label: '🔴 Worst Case',
    overrides: {
      temperature_offset_c: 5,
      population_change_pct: 20,
      solar_output_change_pct: -30,
      grid_tariff_change_pct: 20,
      equipment_failure: true,
    },
  },
};

function ComparisonChart({ baseline, scenario }) {
  if (!baseline?.length) return null;
  const merged = baseline.map((b, i) => ({
    label: b.label,
    baseline_kw: b.consumption_kw,
    scenario_kw: scenario[i]?.consumption_kw ?? b.consumption_kw,
  }));

  return (
    <div className="dt-chart-wrap" style={{ marginTop: 14 }}>
      <ResponsiveContainer width="100%" height={220}>
        <AreaChart data={merged} margin={{ top: 8, right: 8, bottom: 4, left: -12 }}>
          <defs>
            <linearGradient id="fillBase" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#546a82" stopOpacity={0.15} />
              <stop offset="100%" stopColor="#546a82" stopOpacity={0.02} />
            </linearGradient>
            <linearGradient id="fillScen" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#4fc3f7" stopOpacity={0.22} />
              <stop offset="100%" stopColor="#4fc3f7" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke="#1a3050" strokeDasharray="4 6" vertical={false} strokeOpacity={0.5} />
          <XAxis
            dataKey="label" axisLine={false} tickLine={false}
            tick={{ fill: '#546a82', fontSize: 11 }} interval={3} dy={4}
          />
          <YAxis
            axisLine={false} tickLine={false}
            tick={{ fill: '#3d5570', fontSize: 10 }}
            width={44} tickCount={4}
          />
          <Tooltip
            contentStyle={{
              background: '#122240', border: '1px solid #1a3050',
              borderRadius: 8, fontSize: '0.8rem', color: '#c8d6e5',
            }}
          />
          <Legend
            iconType="circle" iconSize={8}
            wrapperStyle={{ fontSize: '0.72rem', color: '#546a82', paddingTop: 6 }}
          />
          <Area
            type="monotone" dataKey="baseline_kw" name="Baseline"
            stroke="#546a82" strokeWidth={1.8} strokeDasharray="5 3"
            fill="url(#fillBase)" dot={false}
          />
          <Area
            type="monotone" dataKey="scenario_kw" name="Scenario"
            stroke="#4fc3f7" strokeWidth={2.2}
            fill="url(#fillScen)" dot={false}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

export default function ScenarioSimulator() {
  const [preset, setPreset] = useState('none');
  const [form, setForm] = useState({
    temperature_offset_c: 0,
    population_change_pct: 0,
    solar_output_change_pct: 0,
    grid_tariff_change_pct: 0,
    equipment_failure: false,
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handlePreset = (key) => {
    setPreset(key);
    if (key !== 'none') {
      const p = PRESETS[key].overrides;
      setForm({
        temperature_offset_c: p.temperature_offset_c || 0,
        population_change_pct: p.population_change_pct || 0,
        solar_output_change_pct: p.solar_output_change_pct || 0,
        grid_tariff_change_pct: p.grid_tariff_change_pct || 0,
        equipment_failure: p.equipment_failure || false,
      });
    }
  };

  const run = async () => {
    setLoading(true);
    try {
      const overrides = {
        temperature_offset_c: Number(form.temperature_offset_c),
        population_change_pct: Number(form.population_change_pct),
        solar_output_change_pct: Number(form.solar_output_change_pct),
        grid_tariff_change_pct: Number(form.grid_tariff_change_pct),
        equipment_failure: Boolean(form.equipment_failure),
      };
      const data = await fetchScenario(overrides);
      setResult(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const fmt = (n) => Number(n).toLocaleString('en-IN', { maximumFractionDigits: 0 });

  return (
    <div className="dt-panel">
      <div className="dt-panel-head">
        <h3 className="dt-panel-title">Scenario Simulator</h3>
        <span className="dt-panel-badge green">What-If Analysis</span>
      </div>

      {/* Preset buttons */}
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 16 }}>
        {Object.entries(PRESETS).map(([key, p]) => (
          <button
            key={key}
            className={`dt-btn ${preset === key ? 'dt-btn-primary' : 'dt-btn-ghost'}`}
            onClick={() => handlePreset(key)}
            style={{ fontSize: '0.74rem', padding: '6px 14px' }}
          >
            {p.label}
          </button>
        ))}
      </div>

      {/* ── Scenario Variables ── */}
      <div className="dt-form-grid">
        <div className="dt-field">
          <label>Temperature Change (°C)</label>
          <input
            type="number" min="-10" max="15" step="0.5"
            value={form.temperature_offset_c}
            onChange={(e) => { setForm({ ...form, temperature_offset_c: e.target.value }); setPreset('none'); }}
          />
          <span className="dt-field-hint">
            {form.temperature_offset_c > 0 ? `+${form.temperature_offset_c}°C warmer` :
             form.temperature_offset_c < 0 ? `${form.temperature_offset_c}°C cooler` : 'No change'}
          </span>
        </div>

        <div className="dt-field">
          <label>Student Population Change (%)</label>
          <input
            type="number" min="-50" max="50" step="5"
            value={form.population_change_pct}
            onChange={(e) => { setForm({ ...form, population_change_pct: e.target.value }); setPreset('none'); }}
          />
          <span className="dt-field-hint">
            {form.population_change_pct > 0 ? `+${form.population_change_pct}% more students` :
             form.population_change_pct < 0 ? `${form.population_change_pct}% fewer students` : 'No change'}
          </span>
        </div>

        <div className="dt-field">
          <label>Solar Output Change (%)</label>
          <input
            type="number" min="-80" max="80" step="5"
            value={form.solar_output_change_pct}
            onChange={(e) => { setForm({ ...form, solar_output_change_pct: e.target.value }); setPreset('none'); }}
          />
          <span className="dt-field-hint">
            {form.solar_output_change_pct > 0 ? `+${form.solar_output_change_pct}% more solar` :
             form.solar_output_change_pct < 0 ? `${form.solar_output_change_pct}% reduced (cloud/dust)` : 'No change'}
          </span>
        </div>

        <div className="dt-field">
          <label>Grid Tariff Change (%)</label>
          <input
            type="number" min="-50" max="100" step="5"
            value={form.grid_tariff_change_pct}
            onChange={(e) => { setForm({ ...form, grid_tariff_change_pct: e.target.value }); setPreset('none'); }}
          />
          <span className="dt-field-hint">
            {form.grid_tariff_change_pct > 0 ? `+${form.grid_tariff_change_pct}% tariff hike` :
             form.grid_tariff_change_pct < 0 ? `${form.grid_tariff_change_pct}% tariff reduction` : 'No change'}
          </span>
        </div>
      </div>

      {/* Equipment Failure toggle */}
      <div className="dt-field" style={{ marginTop: 12 }}>
        <label style={{ display: 'flex', alignItems: 'center', gap: 10, cursor: 'pointer' }}>
          <span>Equipment Failure</span>
          <button
            type="button"
            className={`dt-toggle ${form.equipment_failure ? 'active' : ''}`}
            onClick={() => { setForm({ ...form, equipment_failure: !form.equipment_failure }); setPreset('none'); }}
          >
            <span className="dt-toggle-knob" />
          </button>
          <span style={{ fontSize: '0.76rem', color: form.equipment_failure ? '#ef6c6c' : '#546a82' }}>
            {form.equipment_failure ? 'YES — critical & lab loads +35%' : 'No'}
          </span>
        </label>
      </div>

      {/* Run button */}
      <div style={{ marginTop: 18 }}>
        <button className="dt-btn dt-btn-primary" onClick={run} disabled={loading}>
          {loading ? 'Simulating…' : 'Run Scenario'}
        </button>
      </div>

      {/* Results — Structured AI Analysis Report */}
      {result && (
        <>
          <hr className="dt-divider" style={{ margin: '20px 0 14px' }} />

          {/* ── 🔍 Scenario Summary ── */}
          <div className="dt-report-section">
            <h4 className="dt-report-heading">🔍 Scenario Summary</h4>
            <p className="dt-report-text">{result.analysis.scenario_summary}</p>
          </div>

          {/* ── ⚡ Energy Impact ── */}
          <div className="dt-report-section">
            <h4 className="dt-report-heading">⚡ Energy Impact</h4>
            <div className="dt-report-metrics">
              <div className="dt-report-metric">
                <span className="dt-report-metric-label">New Total Demand</span>
                <span className="dt-report-metric-value">{fmt(result.analysis.energy_impact.new_total_demand_kwh)} kWh/yr</span>
              </div>
              <div className="dt-report-metric">
                <span className="dt-report-metric-label">Change from Baseline</span>
                <span className="dt-report-metric-value" style={{ color: result.analysis.energy_impact.change_pct > 0 ? '#ef6c6c' : result.analysis.energy_impact.change_pct < 0 ? '#4fc3f7' : '#c8d6e5' }}>
                  {result.analysis.energy_impact.change_pct > 0 ? '+' : ''}{fmt(result.analysis.energy_impact.change_from_baseline_kwh)} kWh ({result.analysis.energy_impact.change_pct > 0 ? '+' : ''}{result.analysis.energy_impact.change_pct}%)
                </span>
              </div>
              <div className="dt-report-metric">
                <span className="dt-report-metric-label">New Peak Demand</span>
                <span className="dt-report-metric-value">{result.analysis.energy_impact.new_peak_demand_kw} kW
                  <span style={{ marginLeft: 8, fontSize: '0.78rem', color: result.analysis.energy_impact.peak_change_pct > 0 ? '#ef6c6c' : '#4fc3f7' }}>
                    ({result.analysis.energy_impact.peak_change_pct > 0 ? '+' : ''}{result.analysis.energy_impact.peak_change_pct}%)
                  </span>
                </span>
              </div>
            </div>
          </div>

          {/* ── ☀ Renewable Impact ── */}
          <div className="dt-report-section">
            <h4 className="dt-report-heading">☀️ Renewable Impact</h4>
            <div className="dt-report-metrics">
              <div className="dt-report-metric">
                <span className="dt-report-metric-label">Solar Contribution</span>
                <span className="dt-report-metric-value">{fmt(result.analysis.renewable_impact.solar_contribution_kwh)} kWh/yr
                  <span style={{ marginLeft: 8, fontSize: '0.78rem', color: result.analysis.renewable_impact.change_kwh >= 0 ? '#4fc3f7' : '#ef6c6c' }}>
                    ({result.analysis.renewable_impact.change_kwh >= 0 ? '+' : ''}{fmt(result.analysis.renewable_impact.change_kwh)} kWh)
                  </span>
                </span>
              </div>
              <div className="dt-report-metric">
                <span className="dt-report-metric-label">Renewable Percentage</span>
                <span className="dt-report-metric-value">{result.analysis.renewable_impact.renewable_pct}%
                  <span style={{ marginLeft: 8, fontSize: '0.78rem', color: result.analysis.renewable_impact.change_pp >= 0 ? '#4fc3f7' : '#ef6c6c' }}>
                    ({result.analysis.renewable_impact.change_pp >= 0 ? '+' : ''}{result.analysis.renewable_impact.change_pp} pp)
                  </span>
                </span>
              </div>
            </div>
          </div>

          {/* ── 💰 Financial Impact ── */}
          <div className="dt-report-section">
            <h4 className="dt-report-heading">💰 Financial Impact</h4>
            <div className="dt-report-metrics">
              <div className="dt-report-metric">
                <span className="dt-report-metric-label">New Annual Cost</span>
                <span className="dt-report-metric-value">₹{fmt(result.analysis.financial_impact.new_annual_cost)}</span>
              </div>
              <div className="dt-report-metric">
                <span className="dt-report-metric-label">Cost Difference</span>
                <span className="dt-report-metric-value" style={{ color: result.analysis.financial_impact.cost_difference > 0 ? '#ef6c6c' : result.analysis.financial_impact.cost_difference < 0 ? '#4fc3f7' : '#c8d6e5' }}>
                  {result.analysis.financial_impact.cost_difference > 0 ? '+' : ''}₹{fmt(Math.abs(result.analysis.financial_impact.cost_difference))} ({result.analysis.financial_impact.change_pct > 0 ? '+' : ''}{result.analysis.financial_impact.change_pct}%)
                </span>
              </div>
            </div>
            {result.analysis.financial_stress && (
              <div className="dt-warning-banner">
                <span className="dt-warning-icon">💸</span>
                <div>
                  <strong>Financial Stress Warning</strong>
                  <p style={{ margin: '4px 0 0', fontSize: '0.78rem' }}>{result.analysis.financial_stress_detail}</p>
                </div>
              </div>
            )}
          </div>

          {/* ── 🌍 Carbon Impact ── */}
          <div className="dt-report-section">
            <h4 className="dt-report-heading">🌍 Carbon Impact</h4>
            <div className="dt-report-metrics">
              <div className="dt-report-metric">
                <span className="dt-report-metric-label">Total CO₂ Emissions</span>
                <span className="dt-report-metric-value">{result.analysis.carbon_impact.total_emissions_tonnes} t CO₂/yr</span>
              </div>
              <div className="dt-report-metric">
                <span className="dt-report-metric-label">Emission Change</span>
                <span className="dt-report-metric-value" style={{ color: result.analysis.carbon_impact.emission_change_tonnes > 0 ? '#ef6c6c' : result.analysis.carbon_impact.emission_change_tonnes < 0 ? '#4fc3f7' : '#c8d6e5' }}>
                  {result.analysis.carbon_impact.emission_change_tonnes > 0 ? '+' : ''}{result.analysis.carbon_impact.emission_change_tonnes} t CO₂ ({result.analysis.carbon_impact.change_pct > 0 ? '+' : ''}{result.analysis.carbon_impact.change_pct}%)
                </span>
              </div>
            </div>
          </div>

          {/* ── ⚠ Risk Level ── */}
          <div className="dt-report-section">
            <h4 className="dt-report-heading">⚠️ Risk Level</h4>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <span className={`dt-risk-badge dt-risk-${result.analysis.risk_level.toLowerCase()}`}>
                {result.analysis.risk_level}
              </span>
              <span className="dt-report-text" style={{ margin: 0 }}>{result.analysis.risk_detail}</span>
            </div>
          </div>

          {/* ── 🤖 AI Optimization Recommendations ── */}
          <div className="dt-report-section">
            <h4 className="dt-report-heading">🤖 AI Optimization Recommendations</h4>
            <ul className="dt-reco-list">
              {result.analysis.recommendations.map((rec, i) => (
                <li key={i} className="dt-reco-item">{rec}</li>
              ))}
            </ul>
          </div>

          {/* ── 📌 Strategic Insight ── */}
          <div className="dt-report-section dt-report-highlight">
            <h4 className="dt-report-heading">📌 Strategic Insight</h4>
            <p className="dt-report-text" style={{ fontWeight: 500 }}>{result.analysis.strategic_insight}</p>
          </div>

          {/* ── Comparison Chart ── */}
          <ComparisonChart
            baseline={result.baseline.profile}
            scenario={result.scenario.profile}
          />
        </>
      )}
    </div>
  );
}
