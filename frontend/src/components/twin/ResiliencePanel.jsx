/**
 * ResiliencePanel — Circular gauge + breakdown stats
 */
export default function ResiliencePanel({ snapshot }) {
  if (!snapshot) return null;
  const { resilience, battery } = snapshot;

  const radius = 44;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - resilience.score / 100);

  const scoreColor =
    resilience.score >= 70 ? '#4fc3f7' :
    resilience.score >= 45 ? '#f0b429' :
    '#ef6c6c';

  return (
    <div className="dt-panel">
      <div className="dt-panel-head">
        <h3 className="dt-panel-title">Campus Resilience</h3>
        <span className={`dt-panel-badge ${resilience.score >= 65 ? 'green' : resilience.score >= 40 ? 'amber' : 'red'}`}>
          {resilience.score >= 65 ? 'Healthy' : resilience.score >= 40 ? 'Moderate' : 'At Risk'}
        </span>
      </div>

      <div className="dt-gauge-wrap">
        {/* Circular gauge */}
        <div className="dt-gauge-ring">
          <svg width="110" height="110" viewBox="0 0 110 110">
            <circle
              cx="55" cy="55" r={radius}
              fill="none" stroke="#162a44" strokeWidth="9"
            />
            <circle
              cx="55" cy="55" r={radius}
              fill="none" stroke={scoreColor} strokeWidth="9"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              style={{ transition: 'stroke-dashoffset 0.8s ease' }}
            />
          </svg>
          <div className="dt-gauge-center">
            <span className="dt-gauge-num" style={{ color: scoreColor }}>{resilience.score}</span>
            <span className="dt-gauge-label">Score</span>
          </div>
        </div>

        {/* Detail stats */}
        <div className="dt-gauge-details">
          <div className="dt-gauge-stat">
            <span className="dt-gauge-stat-val">{battery.autonomy_hours}h</span>
            <span className="dt-gauge-stat-label">Battery autonomy</span>
          </div>
          <div className="dt-gauge-stat">
            <span className="dt-gauge-stat-val">{battery.charge_pct}%</span>
            <span className="dt-gauge-stat-label">Battery charge ({battery.stored_kwh} kWh)</span>
          </div>
          <div className="dt-gauge-stat">
            <span className="dt-gauge-stat-val">{resilience.renewable_coverage_pct}%</span>
            <span className="dt-gauge-stat-label">Renewable coverage</span>
          </div>
          <div className="dt-gauge-stat">
            <span className="dt-gauge-stat-val">{resilience.grid_dependency_pct}%</span>
            <span className="dt-gauge-stat-label">Grid dependency</span>
          </div>
        </div>
      </div>
    </div>
  );
}
