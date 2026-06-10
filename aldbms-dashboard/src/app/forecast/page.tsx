'use client';
import { useState } from 'react';
import { useForecast } from '@/hooks/useForecast';
import type { District } from '@/types';
import { DISTRICTS } from '@/types';
import AlertBanner from '@/components/ui/AlertBanner';
import KPICard from '@/components/ui/KPICard';
import ForecastChart from '@/components/Charts/ForecastChart';
import MonthlyBarChart from '@/components/Charts/MonthlyBarChart';
import ForecastTable from '@/components/Tables/ForecastTable';

export default function ForecastPage() {
  const { result, loading, error, district, setDistrict, generate } = useForecast();

  return (
    <div className="animate-fade">
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: 28, fontWeight: 800, color: '#e0e0f0', margin: '0 0 8px 0' }}>6-Month Degradation Forecast</h1>
        <p style={{ color: '#9999cc', margin: 0, fontSize: 15 }}>MLP-based NDVI forecasting (scikit-learn) — no TensorFlow required. Confidence band: ±0.05 NDVI.</p>
      </div>

      <div className="card" style={{ marginBottom: 24, display: 'flex', gap: 16, alignItems: 'flex-end' }}>
        <div style={{ flex: 1, maxWidth: 300 }}>
          <label className="form-label">Select District for Forecast</label>
          <select className="form-select" value={district} onChange={(e) => setDistrict(e.target.value as District)}>
            {DISTRICTS.map((d) => <option key={d} value={d}>{d}</option>)}
          </select>
        </div>
        <button onClick={() => generate(district)} disabled={loading} className="btn btn-primary" style={{ padding: '10px 24px' }}>
          {loading ? '⏳ Generating…' : '🔮 Generate Forecast'}
        </button>
      </div>

      {error && <AlertBanner type="error" message={error} />}

      {!result && !loading && !error && (
        <div className="card" style={{ textAlign: 'center', padding: '60px 20px', color: '#7777aa' }}>
          <div style={{ fontSize: 32, marginBottom: 12 }}>📈</div>
          <div>Click Generate Forecast to run the 6-month NDVI prediction model.</div>
        </div>
      )}

      {result && (
        <div className="animate-slide">
          <div className="grid-4" style={{ marginBottom: 24 }}>
            <KPICard label="Forecast Horizon" value={`${result.forecast_months} months`} color="#3498DB" />
            <KPICard label="Trend" value={result.trend.charAt(0).toUpperCase() + result.trend.slice(1)} color={result.trend === 'declining' ? '#E74C3C' : '#2ECC71'} />
            <KPICard label="Degradation Risk" value={`${result.degradation_risk.toFixed(1)}%`} color={result.degradation_risk > 30 ? '#E74C3C' : '#F39C12'} />
            <KPICard label="Model Type" value={result.model_type} color="#9B59B6" />
          </div>

          <div style={{ marginBottom: 24 }}>
            <ForecastChart historical={result.historical || []} predictions={result.predictions} title={`NDVI Forecast — ${result.district}`} />
          </div>

          <div style={{ marginBottom: 24 }}>
            <MonthlyBarChart predictions={result.predictions} title={`Monthly Predicted NDVI — ${result.district}`} />
          </div>

          <ForecastTable predictions={result.predictions} />

          {result.degradation_risk > 0 ? (
            <div style={{ marginTop: 24 }}>
              <AlertBanner type="error" message="⚠️ Risk Alert: Some months predicted as Degraded or At Risk. Immediate conservation action recommended." />
            </div>
          ) : (
            <div style={{ marginTop: 24 }}>
              <AlertBanner type="success" message="✅ No degraded months predicted in the next 6 months." />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
