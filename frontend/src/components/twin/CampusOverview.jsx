/**
 * CampusOverview — Top KPI cards showing live campus metrics
 */
export default function CampusOverview({ snapshot }) {
  if (!snapshot) return null;
  const { energy, carbon, cost, resilience, net_zero, weather } = snapshot;

  const kpis = [
    {
      label: 'Total Demand',
      value: energy.total_consumption_kw.toFixed(0),
      unit: 'kW',
      sub: `${energy.renewable_pct}% from renewables`,
      tone: 'good',
    },
    {
      label: 'Grid Draw',
      value: energy.grid_draw_kw.toFixed(0),
      unit: 'kW',
      sub: cost.is_peak ? 'Peak pricing active' : 'Off-peak rate',
      tone: energy.grid_draw_kw > 600 ? 'warn' : 'good',
    },
    {
      label: 'Carbon Rate',
      value: carbon.current_kg_per_hour.toFixed(1),
      unit: 'kg CO₂/h',
      sub: `≈ ${carbon.annual_estimate_tonnes} t/yr`,
      tone: carbon.current_kg_per_hour > 300 ? 'alert' : 'good',
    },
    {
      label: 'Hourly Cost',
      value: `₹${cost.current_per_hour.toFixed(2)}`,
      unit: '',
      sub: `≈ ₹${cost.monthly_estimate.toLocaleString()}/mo`,
      tone: 'warn',
    },
    {
      label: 'Resilience',
      value: resilience.score,
      unit: '/100',
      sub: `${resilience.battery_autonomy_hours}h battery`,
      tone: resilience.score >= 65 ? 'good' : resilience.score >= 40 ? 'warn' : 'alert',
    },
    {
      label: 'Net-Zero',
      value: `${net_zero.progress_pct}%`,
      unit: '',
      sub: `Target: ${net_zero.target_year}`,
      tone: net_zero.progress_pct >= 50 ? 'good' : 'warn',
    },
  ];

  return (
    <div className="dt-kpi-row">
      {kpis.map((k) => (
        <div key={k.label} className={`dt-kpi-card ${k.tone}`}>
          <span className="dt-kpi-label">{k.label}</span>
          <span className="dt-kpi-value">
            {k.value}
            {k.unit && <span className="dt-kpi-unit">{k.unit}</span>}
          </span>
          <span className="dt-kpi-sub">{k.sub}</span>
        </div>
      ))}
    </div>
  );
}
