/**
 * EnergyProfile — 24-hour area chart: consumption vs generation
 */
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Legend,
} from 'recharts';

function Tip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="sw-tooltip" style={{ minWidth: 130 }}>
      <span className="sw-tooltip-day">{label}</span>
      {payload.map((p) => (
        <div key={p.dataKey} style={{ display: 'flex', justifyContent: 'space-between', gap: 12 }}>
          <span style={{ fontSize: '0.74rem', color: '#7b8fa6' }}>{p.name}</span>
          <span style={{ fontSize: '0.82rem', fontWeight: 620, color: p.color }}>
            {p.value.toFixed(0)} kW
          </span>
        </div>
      ))}
    </div>
  );
}

export default function EnergyProfile({ profile }) {
  if (!profile?.length) return null;

  return (
    <div className="dt-panel">
      <div className="dt-panel-head">
        <h3 className="dt-panel-title">24-Hour Energy Profile</h3>
        <span className="dt-panel-badge green">Live Model</span>
      </div>
      <div className="dt-chart-wrap">
        <ResponsiveContainer width="100%" height={270}>
          <AreaChart data={profile} margin={{ top: 8, right: 8, bottom: 4, left: -12 }}>
            <defs>
              <linearGradient id="fillConsumption" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#f0b429" stopOpacity={0.2} />
                <stop offset="100%" stopColor="#f0b429" stopOpacity={0.02} />
              </linearGradient>
              <linearGradient id="fillGeneration" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#4fc3f7" stopOpacity={0.25} />
                <stop offset="100%" stopColor="#4fc3f7" stopOpacity={0.02} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="#1a3050" strokeDasharray="4 6" vertical={false} strokeOpacity={0.6} />
            <XAxis
              dataKey="label" axisLine={false} tickLine={false}
              tick={{ fill: '#546a82', fontSize: 11 }}
              interval={2} dy={6}
            />
            <YAxis
              axisLine={false} tickLine={false}
              tick={{ fill: '#3d5570', fontSize: 11 }}
              width={44} tickCount={5}
            />
            <Tooltip content={<Tip />} cursor={{ stroke: '#1a3050', strokeDasharray: '3 3' }} />
            <Legend
              iconType="circle" iconSize={8}
              wrapperStyle={{ fontSize: '0.72rem', color: '#546a82', paddingTop: 8 }}
            />
            <Area
              type="monotone" dataKey="consumption_kw" name="Demand"
              stroke="#f0b429" strokeWidth={2} fill="url(#fillConsumption)"
              dot={false} animationDuration={800}
            />
            <Area
              type="monotone" dataKey="generation_kw" name="Renewables"
              stroke="#4fc3f7" strokeWidth={2.2} fill="url(#fillGeneration)"
              dot={false} animationDuration={800}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
