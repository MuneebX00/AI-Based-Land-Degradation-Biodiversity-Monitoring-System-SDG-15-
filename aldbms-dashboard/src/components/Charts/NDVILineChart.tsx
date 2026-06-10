'use client';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  Legend, ReferenceLine, ResponsiveContainer,
} from 'recharts';
import type { District, TrendPoint } from '@/types';
import { DISTRICTS } from '@/types';

const DISTRICT_COLORS: Record<District, string> = {
  Lahore:     '#2ECC71',
  Faisalabad: '#F39C12',
  Multan:     '#3498DB',
  Rawalpindi: '#9B59B6',
  Gujranwala: '#E74C3C',
};

interface NDVILineChartProps {
  seriesData: Record<District, TrendPoint[]>;
  activeDistricts?: District[];
  title?: string;
}

export default function NDVILineChart({
  seriesData,
  activeDistricts = DISTRICTS,
  title = 'NDVI Time Series — Punjab Districts',
}: NDVILineChartProps) {
  // Merge all series into flat chart data keyed by date
  const allDates = Array.from(
    new Set(activeDistricts.flatMap((d) => (seriesData[d] || []).map((p) => p.date)))
  ).sort();

  const chartData = allDates.map((date) => {
    const point: Record<string, string | number> = { date: date.slice(0, 7) };
    activeDistricts.forEach((d) => {
      const match = (seriesData[d] || []).find((p) => p.date === date);
      if (match) point[d] = match.ndvi;
    });
    return point;
  });

  return (
    <div className="card">
      <div className="section-title">{title}</div>
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2a2a4a" />
          <XAxis dataKey="date" tick={{ fill: '#9999cc', fontSize: 10 }} interval={3} />
          <YAxis domain={[0.2, 0.8]} tick={{ fill: '#9999cc', fontSize: 11 }} tickFormatter={(v) => v.toFixed(2)} />
          <Tooltip
            contentStyle={{ background: '#1e1e3a', border: '1px solid #2a2a4a', borderRadius: 8, color: '#e0e0f0', fontSize: 12 }}
            formatter={(v: any, name: any) => [v.toFixed(4), name]}
          />
          <Legend formatter={(v) => <span style={{ color: '#c0c0e0', fontSize: 12 }}>{v}</span>} />
          <ReferenceLine y={0.55} stroke="#2ECC71" strokeDasharray="6 3" label={{ value: 'Healthy 0.55', position: 'right', fill: '#2ECC71', fontSize: 10 }} />
          <ReferenceLine y={0.35} stroke="#F39C12" strokeDasharray="6 3" label={{ value: 'At Risk 0.35', position: 'right', fill: '#F39C12', fontSize: 10 }} />
          {activeDistricts.map((d) => (
            <Line
              key={d} type="monotone" dataKey={d}
              stroke={DISTRICT_COLORS[d]} strokeWidth={2} dot={false}
              activeDot={{ r: 4, strokeWidth: 0 }}
              connectNulls
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
