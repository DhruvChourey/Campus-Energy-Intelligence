/**
 * DigitalTwinDashboard — Main orchestrator
 * Fetches all data and composes the full dashboard view.
 */
import { useState, useEffect, useCallback } from 'react';
import { fetchDaily, fetchMonthly } from '../../api/twin';

import CampusOverview from './CampusOverview';
import EnergyProfile from './EnergyProfile';
import BuildingBreakdown from './BuildingBreakdown';
import CarbonTracker from './CarbonTracker';
import ResiliencePanel from './ResiliencePanel';
import CostAnalysis from './CostAnalysis';
import ScenarioSimulator from './ScenarioSimulator';

import './Dashboard.css';

export default function DigitalTwinDashboard() {
  const [snapshot, setSnapshot] = useState(null);
  const [profile, setProfile] = useState([]);
  const [monthly, setMonthly] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);

  const loadData = useCallback(async () => {
    try {
      const [dailyRes, monthlyRes] = await Promise.all([
        fetchDaily(),
        fetchMonthly(),
      ]);
      setSnapshot(dailyRes.summary);
      setProfile(dailyRes.profile);
      setMonthly(monthlyRes.months);
      setLastUpdated(new Date());
    } catch (err) {
      console.error('Failed to load twin data:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
    // Refresh every 30 seconds to simulate live data
    const interval = setInterval(loadData, 30000);
    return () => clearInterval(interval);
  }, [loadData]);

  if (loading) {
    return (
      <div className="dt-dashboard">
        <div className="dt-dash-header">
          <h1 className="dt-dash-title">Campus Energy Intelligence</h1>
        </div>
        <div className="dt-skeleton" />
        <div className="dt-skeleton" style={{ height: 120 }} />
        <div className="dt-skeleton" />
      </div>
    );
  }

  return (
    <div className="dt-dashboard">
      {/* Header */}
      <div className="dt-dash-header">
        <h1 className="dt-dash-title">Campus Energy Intelligence</h1>
        <p className="dt-dash-sub">
          Digital Twin — Smart Net-Zero University Campus
        </p>
        {lastUpdated && (
          <p className="dt-dash-time">
            Last updated: {lastUpdated.toLocaleTimeString()}
            {' · '}
            <button
              onClick={loadData}
              style={{
                background: 'none', border: 'none', color: '#4fc3f7',
                cursor: 'pointer', fontFamily: 'inherit', fontSize: 'inherit',
                fontWeight: 580, textDecoration: 'underline', padding: 0,
              }}
            >
              Refresh
            </button>
          </p>
        )}
      </div>

      {/* KPI Strip */}
      <CampusOverview snapshot={snapshot} />

      {/* Energy Profile (full width) */}
      <EnergyProfile profile={profile} />

      {/* Two-column: Buildings + Resilience */}
      <div className="dt-grid-2">
        <BuildingBreakdown
          buildings={snapshot?.buildings}
          totalKw={snapshot?.energy?.total_consumption_kw}
        />
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <ResiliencePanel snapshot={snapshot} />
          <CostAnalysis snapshot={snapshot} monthly={monthly} />
        </div>
      </div>

      {/* Carbon & Net-Zero (full width) */}
      <CarbonTracker snapshot={snapshot} monthly={monthly} />

      {/* Scenario Simulator (full width) */}
      <ScenarioSimulator />
    </div>
  );
}
