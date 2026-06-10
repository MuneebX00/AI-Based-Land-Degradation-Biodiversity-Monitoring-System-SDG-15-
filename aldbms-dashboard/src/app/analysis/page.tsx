'use client';
import { useAnalysis, BATCH_SAMPLE } from '@/hooks/useAnalysis';
import AnalysisForm from '@/components/Forms/AnalysisForm';
import AlertBanner from '@/components/ui/AlertBanner';
import KPICard from '@/components/ui/KPICard';
import ClassProbChart from '@/components/Charts/ClassProbChart';
import StatusBadge from '@/components/ui/StatusBadge';

export default function AnalysisPage() {
  const { result, loading, error, success, analyze } = useAnalysis();

  return (
    <div className="animate-fade">
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: 28, fontWeight: 800, color: '#e0e0f0', margin: '0 0 8px 0' }}>Point Analysis</h1>
        <p style={{ color: '#9999cc', margin: 0, fontSize: 15 }}>Run AI classification on specific coordinates</p>
      </div>

      <AnalysisForm onSubmit={analyze} loading={loading} />

      {error && <AlertBanner type="error" message={error} />}
      {success && <AlertBanner type="success" message={success} />}

      {result && (
        <div className="animate-slide">
          <div className="grid-4" style={{ marginBottom: 24 }}>
            <KPICard label="NDVI Value" value={result.ndvi.toFixed(4)} color={result.land_status === 'degraded' ? '#E74C3C' : '#2ECC71'} />
            <div className="card" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '20px 16px' }}>
              <div style={{ marginBottom: 8 }}><StatusBadge status={result.land_status} size="lg" /></div>
              <div style={{ fontSize: 13, fontWeight: 600, color: '#c0c0e0' }}>Land Status</div>
            </div>
            <KPICard label="Confidence" value={`${(result.confidence * 100).toFixed(1)}%`} color="#3498DB" />
            <KPICard label="Risk Score" value={result.risk_score.toFixed(4)} color={result.risk_score > 0.5 ? '#E74C3C' : '#F39C12'} />
          </div>

          <div style={{ maxWidth: 600, margin: '0 auto 40px' }}>
            <ClassProbChart probabilities={result.probabilities} />
          </div>
        </div>
      )}

      {/* Batch Table */}
      <div className="card" style={{ overflowX: 'auto' }}>
        <div className="section-title">Recent Batch Analyses</div>
        <table className="data-table">
          <thead>
            <tr>
              <th>District</th>
              <th>Latitude</th>
              <th>Longitude</th>
              <th>NDVI</th>
              <th>Status</th>
              <th>Risk Score</th>
            </tr>
          </thead>
          <tbody>
            {BATCH_SAMPLE.map((r, i) => (
              <tr key={i}>
                <td style={{ fontWeight: 600, color: '#e0e0f0' }}>{r.district}</td>
                <td>{r.latitude.toFixed(4)}</td>
                <td>{r.longitude.toFixed(4)}</td>
                <td style={{ fontWeight: 600, color: r.ndvi_value >= 0.55 ? '#2ECC71' : r.ndvi_value >= 0.35 ? '#F39C12' : '#E74C3C' }}>
                  {r.ndvi_value.toFixed(4)}
                </td>
                <td><StatusBadge status={r.land_status} size="sm" /></td>
                <td>{r.risk_score.toFixed(4)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
