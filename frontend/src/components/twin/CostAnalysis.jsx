/**
 * CostAnalysis — Monthly cost trend + cost metrics
 */
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer,
} from 'recharts';

function Tip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="sw-tooltip">
      <span className="sw-tooltip-day">{label}</span>
      <span className="sw-tooltip-val">${(payload[0].value * 1000).toLocaleString()}</span>
    </div>
  );
}

export default function CostAnalysis({ snapshot, monthly }) {
  if (!snapshot) return null;
  const { cost } = snapshot;

  return (
    <div className="dt-panel">
      <div className="dt-panel-head">
        <h3 className="dt-panel-title">Energy Cost Analysis</h3>
        <span className={`dt-panel-badge ${cost.is_peak ? 'amber' : 'green'}`}>
          {cost.is_peak ? 'Peak Rate' : 'Off-Peak'}
        </span>
      </div>

      <div className="dt-kpi-row">
        <div className="dt-kpi-card">
          <span className="dt-kpi-label">This Hour</span>
          <span className="dt-kpi-value">₹{cost.current_per_hour.toFixed(2)}</span>
        </div>
        <div className="dt-kpi-card">
          <span className="dt-kpi-label">Daily Estimate</span>
          <span className="dt-kpi-value">₹{cost.daily_estimate.toFixed(0)}</span>
        </div>
        <div className="dt-kpi-card">
          <span className="dt-kpi-label">Monthly Estimate</span>
          <span className="dt-kpi-value">₹{cost.monthly_estimate.toLocaleString()}</span>
        </div>
      </div>

      {monthly?.length > 0 && (
        <div className="dt-chart-wrap" style={{ marginTop: 18 }}>
          <ResponsiveContainer width="100%" height={170}>
            <AreaChart data={monthly} margin={{ top: 8, right: 4, bottom: 4, left: -12 }}>
              <defs>
                <linearGradient id="fillCost" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#f0b429" stopOpacity={0.2} />
                  <stop offset="100%" stopColor="#f0b429" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="#1a3050" strokeDasharray="4 6" vertical={false} strokeOpacity={0.5} />
              <XAxis
                dataKey="month" axisLine={false} tickLine={false}
                tick={{ fill: '#546a82', fontSize: 11 }} dy={4}
              />
              <YAxis
                axisLine={false} tickLine={false}
                tick={{ fill: '#3d5570', fontSize: 10 }}
                width={38} tickCount={4}
                tickFormatter={(v) => `$${v}k`}
              />
              <Tooltip content={<Tip />} cursor={{ stroke: '#1a3050', strokeDasharray: '3 3' }} />
              <Area
                type="monotone" dataKey="cost_k" name="Cost"
                stroke="#f0b429" strokeWidth={2} fill="url(#fillCost)"
                dot={false} animationDuration={800}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
