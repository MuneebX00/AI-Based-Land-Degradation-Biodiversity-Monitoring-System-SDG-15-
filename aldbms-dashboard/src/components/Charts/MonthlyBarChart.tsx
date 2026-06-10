'use client';
import { BarChart, Bar, XAxis, YAxis, Tooltip, Cell, LabelList, ResponsiveContainer } from 'recharts';
import type { ForecastPoint } from '@/types';

function barColor(ndvi: number) {
  if (ndvi >= 0.55) return '#2ECC71';
  if (ndvi >= 0.35) return '#F39C12';
  return '#E74C3C';
}

interface MonthlyBarChartProps {
  predictions: ForecastPoint[];
  title?: string;
}

export default function MonthlyBarChart({ predictions, title = 'Monthly Predicted NDVI' }: MonthlyBarChartProps) {
  const data = predictions.map((p) => ({
    month: p.date.slice(0, 7),
    ndvi: p.ndvi,
    label: p.label,
  }));

  return (
    <div className="card">
      <div className="section-title">{title}</div>
      <ResponsiveContainer width="100%" height={240}>
        <BarChart data={data} margin={{ top: 24, right: 16, left: 0, bottom: 8 }}>
          <XAxis dataKey="month" tick={{ fill: '#9999cc', fontSize: 11 }} />
          <YAxis domain={[0, 0.9]} tick={{ fill: '#9999cc', fontSize: 11 }} tickFormatter={(v) => v.toFixed(2)} />
          <Tooltip
            contentStyle={{ background: '#1e1e3a', border: '1px solid #2a2a4a', borderRadius: 8, color: '#e0e0f0', fontSize: 12 }}
            formatter={(v: any, name: any) => [v.toFixed(4), 'NDVI']}
          />
          <Bar dataKey="ndvi" radius={[4, 4, 0, 0]} animationDuration={800}>
            {data.map((entry, i) => <Cell key={i} fill={barColor(entry.ndvi)} />)}
            <LabelList dataKey="ndvi" position="top" formatter={(v: any) => v.toFixed(3)} style={{ fill: '#c0c0e0', fontSize: 10 }} />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
