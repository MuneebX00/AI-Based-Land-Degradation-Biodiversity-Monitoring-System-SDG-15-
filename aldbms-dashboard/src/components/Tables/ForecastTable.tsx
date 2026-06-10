import type { ForecastPoint } from '@/types';

const LABEL_COLORS: Record<string, string> = { Healthy: '#2ECC71', 'At Risk': '#F39C12', Degraded: '#E74C3C' };
const BG: Record<string, string> = { Healthy: 'rgba(46,204,113,0.08)', 'At Risk': 'rgba(243,156,18,0.08)', Degraded: 'rgba(231,76,60,0.08)' };

interface ForecastTableProps { predictions: ForecastPoint[]; }

export default function ForecastTable({ predictions }: ForecastTableProps) {
  return (
    <div className="card" style={{ overflowX: 'auto' }}>
      <div className="section-title">Forecast Data</div>
      <table className="data-table">
        <thead>
          <tr>
            {['Date','NDVI','Lower Bound','Upper Bound','Risk Level','Label'].map((h) => <th key={h}>{h}</th>)}
          </tr>
        </thead>
        <tbody>
          {predictions.map((p, i) => (
            <tr key={i} style={{ background: BG[p.label] || 'transparent' }}>
              <td style={{ fontWeight: 500, color: '#e0e0f0' }}>{p.date}</td>
              <td style={{ color: LABEL_COLORS[p.label] || '#e0e0f0', fontWeight: 600 }}>{p.ndvi.toFixed(4)}</td>
              <td>{p.lower_bound.toFixed(4)}</td>
              <td>{p.upper_bound.toFixed(4)}</td>
              <td>
                <span className={`badge badge-${p.risk_level === 'low' ? 'healthy' : p.risk_level === 'medium' ? 'at_risk' : 'degraded'}`}>
                  {p.risk_level.toUpperCase()}
                </span>
              </td>
              <td>
                <span style={{ color: LABEL_COLORS[p.label], fontWeight: 600 }}>
                  {p.label}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
