'use client';
import {
  ComposedChart, Line, Area, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ReferenceLine, ResponsiveContainer,
} from 'recharts';
import type { ForecastPoint, TrendPoint } from '@/types';

interface ForecastChartProps {
  historical: TrendPoint[];
  predictions: ForecastPoint[];
  title?: string;
}

export default function ForecastChart({ historical, predictions, title = 'NDVI Forecast' }: ForecastChartProps) {
  const histData = historical.map((p) => ({
    date: p.date.slice(0, 7),
    historical: p.ndvi,
    forecast: null as number | null,
    upper: null as number | null,
    lower: null as number | null,
  }));

  const forecastData = predictions.map((p) => ({
    date: p.date.slice(0, 7),
    historical: null as number | null,
    forecast: p.ndvi,
    upper: p.upper_bound,
    lower: p.lower_bound,
  }));

  const chartData = [...histData, ...forecastData];

  return (
    <div className="card">
      <div className="section-title">{title}</div>
      <ResponsiveContainer width="100%" height={320}>
        <ComposedChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2a2a4a" />
          <XAxis dataKey="date" tick={{ fill: '#9999cc', fontSize: 10 }} interval={2} />
          <YAxis domain={[0.2, 0.8]} tick={{ fill: '#9999cc', fontSize: 11 }} tickFormatter={(v) => v.toFixed(2)} />
          <Tooltip
            contentStyle={{ background: '#1e1e3a', border: '1px solid #2a2a4a', borderRadius: 8, color: '#e0e0f0', fontSize: 12 }}
            formatter={(v: any, name: any) => [v != null ? v.toFixed(4) : '-', name]}
          />
          <Legend formatter={(v) => <span style={{ color: '#c0c0e0', fontSize: 12 }}>{v}</span>} />
          <ReferenceLine y={0.55} stroke="#2ECC71" strokeDasharray="6 3" label={{ value: '0.55 Healthy', position: 'right', fill: '#2ECC71', fontSize: 10 }} />
          <ReferenceLine y={0.35} stroke="#F39C12" strokeDasharray="6 3" label={{ value: '0.35 At Risk', position: 'right', fill: '#F39C12', fontSize: 10 }} />
          {/* Confidence band */}
          <Area dataKey="upper" fill="rgba(243,156,18,0.1)" stroke="none" name="Upper Bound" connectNulls />
          <Area dataKey="lower" fill="rgba(15,15,26,1)" stroke="none" name="Lower Bound" connectNulls />
          {/* Lines */}
          <Line dataKey="historical" stroke="#3498DB" strokeWidth={2} dot={false} name="Historical NDVI" connectNulls />
          <Line dataKey="forecast" stroke="#F39C12" strokeWidth={2} strokeDasharray="6 3" dot={false} name="Forecast NDVI" connectNulls />
        </ComposedChart>
      </ResponsiveContainer>
      <div style={{ fontSize: 11, color: '#6666aa', marginTop: 8, textAlign: 'center' }}>
        Shaded area = Confidence band ±0.05 NDVI
      </div>
    </div>
  );
}
