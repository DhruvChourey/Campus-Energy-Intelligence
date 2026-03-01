import { useState, useEffect } from 'react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import './SustainabilityWeek.css';

const FALLBACK_DATA = [
  { day: 'Mon', points: 45 },
  { day: 'Tue', points: 60 },
  { day: 'Wed', points: 52 },
  { day: 'Thu', points: 70 },
  { day: 'Fri', points: 65 },
  { day: 'Sat', points: 48 },
  { day: 'Sun', points: 55 },
];

const FALLBACK_INSIGHT = {
  message: "You're 12% more consistent than last week.",
  weekTotal: 395,
  bestDay: 'Thu',
};

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="sw-tooltip">
      <span className="sw-tooltip-day">{label}</span>
      <span className="sw-tooltip-val">{payload[0].value} pts</span>
    </div>
  );
}

function CustomDot({ cx, cy, index, data }) {
  const isMax = data && data[index]?.points === Math.max(...data.map(d => d.points));
  return (
    <circle
      cx={cx}
      cy={cy}
      r={isMax ? 5 : 3.5}
      fill={isMax ? '#4fc3f7' : '#1a6dd4'}
      stroke="#0f1d32"
      strokeWidth={2}
    />
  );
}

export default function SustainabilityWeek() {
  const [weekData, setWeekData] = useState(null);
  const [insight, setInsight] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const res = await fetch('http://localhost:5000/api/sustainability/week');
        if (!res.ok) throw new Error('Network error');
        const json = await res.json();
        setWeekData(json.daily);
        setInsight(json.insight);
      } catch {
        // Use fallback data if backend is unavailable
        setWeekData(FALLBACK_DATA);
        setInsight(FALLBACK_INSIGHT);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  const data = weekData || FALLBACK_DATA;
  const info = insight || FALLBACK_INSIGHT;

  if (loading) {
    return (
      <section className="sw-section">
        <div className="sw-skeleton" />
      </section>
    );
  }

  return (
    <section className="sw-section">
      <div className="sw-header">
        <h2 className="sw-title">Your Sustainability This Week</h2>
        <p className="sw-insight">{info.message}</p>
      </div>

      <div className="sw-chart-wrap">
        <ResponsiveContainer width="100%" height={260}>
          <AreaChart
            data={data}
            margin={{ top: 16, right: 12, bottom: 4, left: -16 }}
          >
            <defs>
              <linearGradient id="greenFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#1a6dd4" stopOpacity={0.25} />
                <stop offset="100%" stopColor="#1a6dd4" stopOpacity={0.03} />
              </linearGradient>
            </defs>

            <CartesianGrid
              stroke="#1a3050"
              strokeDasharray="4 6"
              vertical={false}
              strokeOpacity={0.6}
            />

            <XAxis
              dataKey="day"
              axisLine={false}
              tickLine={false}
              tick={{ fill: '#546a82', fontSize: 13, fontWeight: 500 }}
              dy={8}
            />

            <YAxis
              axisLine={false}
              tickLine={false}
              tick={{ fill: '#3d5570', fontSize: 11 }}
              domain={[0, 'auto']}
              tickCount={4}
              width={36}
            />

            <Tooltip
              content={<CustomTooltip />}
              cursor={{ stroke: '#1a3050', strokeWidth: 1, strokeDasharray: '3 3' }}
            />

            <Area
              type="monotone"
              dataKey="points"
              stroke="#4fc3f7"
              strokeWidth={2.5}
              strokeLinecap="round"
              strokeLinejoin="round"
              fill="url(#greenFill)"
              dot={<CustomDot data={data} />}
              activeDot={{
                r: 6,
                fill: '#4fc3f7',
                stroke: '#0f1d32',
                strokeWidth: 2.5,
              }}
              animationDuration={900}
              animationEasing="ease-out"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="sw-footer">
        <div className="sw-stat">
          <span className="sw-stat-val">{info.weekTotal}</span>
          <span className="sw-stat-label">points this week</span>
        </div>
        <div className="sw-stat">
          <span className="sw-stat-val">{info.bestDay}</span>
          <span className="sw-stat-label">best day</span>
        </div>
      </div>
    </section>
  );
}
