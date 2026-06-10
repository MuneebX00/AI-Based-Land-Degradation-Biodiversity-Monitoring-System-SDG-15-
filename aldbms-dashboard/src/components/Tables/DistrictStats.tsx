import type { DistrictStat } from '@/types';

const TREND_ICON = { improving: '↑', stable: '→', declining: '↓' };
const TREND_COLOR = { improving: '#2ECC71', stable: '#9999cc', declining: '#E74C3C' };

interface DistrictStatsProps { stats: DistrictStat[]; }

export default function DistrictStatsTable({ stats }: DistrictStatsProps) {
  return (
    <div className="card" style={{ overflowX: 'auto' }}>
      <div className="section-title">District Statistics</div>
      <table className="data-table">
        <thead>
          <tr>
            {['District','Mean NDVI','Trend','Seasonal Var.','Volatility','Latest NDVI'].map((h) => (
              <th key={h}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {stats.map((s) => (
            <tr key={s.name}>
              <td style={{ fontWeight: 600, color: '#e0e0f0' }}>{s.name}</td>
              <td>{s.avg_ndvi.toFixed(4)}</td>
              <td>
                <span style={{ color: TREND_COLOR[s.trend_direction], fontWeight: 700 }}>
                  {TREND_ICON[s.trend_direction]} {s.trend.toFixed(4)}
                </span>
              </td>
              <td>{s.seasonal_variation.toFixed(4)}</td>
              <td>{s.volatility.toFixed(4)}</td>
              <td style={{ fontWeight: 600, color: s.latest_ndvi >= 0.55 ? '#2ECC71' : s.latest_ndvi >= 0.35 ? '#F39C12' : '#E74C3C' }}>
                {s.latest_ndvi.toFixed(4)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
