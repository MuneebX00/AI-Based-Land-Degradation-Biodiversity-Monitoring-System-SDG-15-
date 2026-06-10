'use client';
import { useData } from '@/context/DataContext';
import WeatherCards from '@/components/WeatherCards';
import KPISummaryCards from '@/components/KPISummary';
import Map from '@/components/Map';
import PieChart from '@/components/Charts/PieChart';
import HorizontalBarChart from '@/components/Charts/HorizontalBarChart';
import AlertBanner from '@/components/ui/AlertBanner';

export default function Home() {
  const { kpi, weatherData, districtStats, filteredRecords } = useData();

  const pieData = [
    { name: 'Healthy',  value: kpi.healthy_pct,  color: '#2ECC71' },
    { name: 'At Risk',  value: kpi.at_risk_pct,  color: '#F39C12' },
    { name: 'Degraded', value: kpi.degraded_pct, color: '#E74C3C' },
  ];

  const barData = districtStats.map((d) => ({ name: d.name, avg_risk: d.avg_risk }));

  return (
    <div className="animate-fade">
      {/* Header */}
      <div className="hero-gradient">
        <h1 style={{ margin: 0, color: '#fff', fontSize: 28, fontWeight: 800, letterSpacing: '-0.02em' }}>
          Punjab Land Health Monitor
        </h1>
        <p style={{ margin: '8px 0 0 0', color: 'rgba(255,255,255,0.9)', fontSize: 15, fontWeight: 500 }}>
          AI-based Land Degradation & Biodiversity Monitoring | SDG 15: Life on Land
        </p>
      </div>

      {/* Weather */}
      <WeatherCards data={weatherData} liveCount={5} />

      {/* KPI */}
      <KPISummaryCards kpi={kpi} />

      {/* Alert */}
      {kpi.degraded_pct > 10 ? (
        <AlertBanner type="error" message={`⚠️ ${kpi.degraded_pct.toFixed(0)}% of monitored areas are Degraded. Highest concern district: ${kpi.worst_district}. Immediate action recommended.`} />
      ) : kpi.at_risk_pct > 20 ? (
        <AlertBanner type="warning" message={`⚠️ ${kpi.at_risk_pct.toFixed(0)}% of areas are At Risk in ${kpi.worst_district} and other districts. Preventive monitoring recommended.`} />
      ) : (
        <AlertBanner type="success" message="✅ Land health is predominantly stable across the monitored Punjab districts." />
      )}

      {/* Map */}
      <div className="card" style={{ padding: '20px', marginBottom: 24 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
          <div>
            <div className="section-title" style={{ marginBottom: 4 }}>Punjab Land Health Map</div>
            <div className="section-subtitle">Click any point for land status details. Marker size reflects monitoring priority.</div>
          </div>
          <div style={{ fontSize: 12, color: '#9999cc', background: '#1e1e3a', padding: '6px 12px', borderRadius: 6, border: '1px solid #2a2a4a' }}>
            Showing {filteredRecords.length} records
          </div>
        </div>
        <Map records={filteredRecords} />
      </div>

      {/* Charts */}
      <div className="grid-2">
        <PieChart data={pieData} />
        <HorizontalBarChart data={barData} />
      </div>

      {/* Footer */}
      <footer style={{ marginTop: 40, padding: '20px 0', borderTop: '1px solid #2a2a4a', display: 'flex', justifyContent: 'space-between', color: '#7777aa', fontSize: 12 }}>
        <div>Data: Synthetic + API</div>
        <div>Last Updated: {new Date().toISOString().slice(0, 16).replace('T', ' ')}</div>
      </footer>
    </div>
  );
}
