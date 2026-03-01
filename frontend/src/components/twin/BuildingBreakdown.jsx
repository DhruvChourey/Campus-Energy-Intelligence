/**
 * BuildingBreakdown — Table of per-building energy with EUI bars
 */
export default function BuildingBreakdown({ buildings, totalKw }) {
  if (!buildings?.length) return null;

  const maxEui = Math.max(...buildings.map((b) => b.eui_w_per_m2));

  const typeIcon = {
    academic: '📚', lab: '🔬', office: '🏢', mixed: '🏛️',
    recreation: '🏃', residential: '🏠', critical: '🖥️',
  };

  return (
    <div className="dt-panel">
      <div className="dt-panel-head">
        <h3 className="dt-panel-title">Building Breakdown</h3>
        <span className="dt-panel-badge amber">{buildings.length} buildings</span>
      </div>
      <table className="dt-table">
        <thead>
          <tr>
            <th>Building</th>
            <th>kW</th>
            <th style={{ minWidth: 80 }}>EUI (W/m²)</th>
            <th style={{ minWidth: 90 }}>Share</th>
          </tr>
        </thead>
        <tbody>
          {buildings.map((b) => {
            const share = ((b.consumption_kw / totalKw) * 100).toFixed(1);
            return (
              <tr key={b.id}>
                <td>
                  <span style={{ marginRight: 6 }}>{typeIcon[b.type] || '🏢'}</span>
                  {b.name}
                </td>
                <td className="num">{b.consumption_kw.toFixed(0)}</td>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <span className="num" style={{ minWidth: 30 }}>{b.eui_w_per_m2}</span>
                    <div className="dt-eui-bar-bg" style={{ flex: 1 }}>
                      <div
                        className="dt-eui-bar-fill"
                        style={{ width: `${(b.eui_w_per_m2 / maxEui) * 100}%` }}
                      />
                    </div>
                  </div>
                </td>
                <td className="num">{share}%</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
