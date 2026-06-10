import type { KPISummary } from '@/types';
import KPICard from './ui/KPICard';

interface KPISummaryProps { kpi: KPISummary; }

export default function KPISummaryCards({ kpi }: KPISummaryProps) {
  return (
    <div className="grid-4" style={{ marginBottom: 24 }}>
      <KPICard label="Total Records" value={kpi.total_records} icon="📊" color="#3498DB" sub="Punjab districts" />
      <KPICard label="Healthy" value={`${kpi.healthy_pct}%`} icon="🌿" color="#2ECC71" sub="NDVI ≥ 0.55" />
      <KPICard label="At Risk" value={`${kpi.at_risk_pct}%`} icon="⚠️" color="#F39C12" sub="NDVI 0.35–0.54" />
      <KPICard label="Degraded" value={`${kpi.degraded_pct}%`} icon="🔴" color="#E74C3C" sub="NDVI < 0.35" />
    </div>
  );
}
