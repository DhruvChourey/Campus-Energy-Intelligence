/**
 * CarbonTracker — Carbon emissions metrics + net-zero progress
 */
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer,
} from 'recharts';

function Tip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="sw-tooltip">
      <span className="sw-tooltip-day">{label}</span>
      {payload.map((p) => (
        <span key={p.dataKey} className="sw-tooltip-val">
          {p.value.toFixed(1)} {p.dataKey.includes('carbon') ? 't CO₂' : 'MWh'}
        </span>
      ))}
    </div>
  );
}

export default function CarbonTracker({ snapshot, monthly }) {
  if (!snapshot) return null;
  const { carbon, net_zero } = snapshot;

  return (
    <div className="dt-panel">
      <div className="dt-panel-head">
        <h3 className="dt-panel-title">Carbon & Net-Zero Progress</h3>
        <span className={`dt-panel-badge ${net_zero.progress_pct >= 50 ? 'green' : 'amber'}`}>
          {net_zero.progress_pct}% to net-zero
        </span>
      </div>

      {/* Net-zero progress bar */}
      <div className="dt-progress-wrap">
        <div className="dt-progress-bar">
          <div
            className="dt-progress-fill"
            style={{ width: `${Math.min(100, net_zero.progress_pct)}%` }}
          />
        </div>
        <div className="dt-progress-labels">
          <span>Current</span>
          <span>Target {net_zero.target_year}</span>
        </div>
      </div>

      {/* Quick stats */}
      <div className="dt-kpi-row" style={{ marginTop: 16 }}>
        <div className="dt-kpi-card">
          <span className="dt-kpi-label">Daily Emissions</span>
          <span className="dt-kpi-value">
            {carbon.daily_estimate_kg.toFixed(0)}<span className="dt-kpi-unit">kg CO₂</span>
          </span>
        </div>
        <div className="dt-kpi-card">
          <span className="dt-kpi-label">Annual Estimate</span>
          <span className="dt-kpi-value">
            {carbon.annual_estimate_tonnes}<span className="dt-kpi-unit">t CO₂</span>
          </span>
        </div>
        <div className="dt-kpi-card">
          <span className="dt-kpi-label">Tree Equivalent</span>
          <span className="dt-kpi-value">
            {carbon.trees_equivalent.toLocaleString()}<span className="dt-kpi-unit">trees</span>
          </span>
          <span className="dt-kpi-sub">to offset annually</span>
        </div>
      </div>

      {/* Monthly trend chart */}
      {monthly?.length > 0 && (
        <div className="dt-chart-wrap" style={{ marginTop: 18 }}>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={monthly} margin={{ top: 8, right: 4, bottom: 4, left: -12 }}>
              <CartesianGrid stroke="#1a3050" strokeDasharray="4 6" vertical={false} strokeOpacity={0.5} />
              <XAxis
                dataKey="month" axisLine={false} tickLine={false}
                tick={{ fill: '#546a82', fontSize: 11 }} dy={4}
              />
              <YAxis
                axisLine={false} tickLine={false}
                tick={{ fill: '#3d5570', fontSize: 10 }}
                width={38} tickCount={4}
              />
              <Tooltip content={<Tip />} cursor={{ fill: 'rgba(26,48,80,0.3)' }} />
              <Bar dataKey="carbon_tonnes" name="Carbon" fill="#4fc3f7" radius={[4, 4, 0, 0]} barSize={20} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
