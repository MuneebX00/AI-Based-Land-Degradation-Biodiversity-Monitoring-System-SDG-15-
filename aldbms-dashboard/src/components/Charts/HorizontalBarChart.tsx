'use client';
import { BarChart, Bar, XAxis, YAxis, Tooltip, Cell, ResponsiveContainer, LabelList } from 'recharts';
import type { DistrictStat, District } from '@/types';

const DEFAULT_DATA: Pick<DistrictStat, 'name' | 'avg_risk'>[] = [
  { name: 'Lahore' as District,     avg_risk: 0.28 },
  { name: 'Rawalpindi' as District, avg_risk: 0.31 },
  { name: 'Multan' as District,     avg_risk: 0.24 },
  { name: 'Gujranwala' as District, avg_risk: 0.34 },
  { name: 'Faisalabad' as District, avg_risk: 0.35 },
];

function riskColor(r: number) {
  if (r < 0.3) return '#2ECC71';
  if (r < 0.5) return '#F39C12';
  return '#E74C3C';
}

interface HorizontalBarChartProps { data?: Pick<DistrictStat, 'name' | 'avg_risk'>[]; }

export default function HorizontalBarChart({ data = DEFAULT_DATA }: HorizontalBarChartProps) {
  const sorted = [...data].sort((a, b) => b.avg_risk - a.avg_risk);
  return (
    <div className="card">
      <div className="section-title">Average Risk Score by District</div>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={sorted} layout="vertical" margin={{ left: 10, right: 40, top: 8, bottom: 8 }}>
          <XAxis type="number" domain={[0, 0.6]} tick={{ fill: '#9999cc', fontSize: 11 }} />
          <YAxis type="category" dataKey="name" tick={{ fill: '#c0c0e0', fontSize: 12 }} width={90} />
          <Tooltip
            formatter={(v: any, name: any) => [v.toFixed(4), 'Risk Score']}
            contentStyle={{ background: '#1e1e3a', border: '1px solid #2a2a4a', borderRadius: 8, color: '#e0e0f0' }}
          />
          <Bar dataKey="avg_risk" radius={[0, 4, 4, 0]} animationDuration={800}>
            {sorted.map((entry, i) => (
              <Cell key={i} fill={riskColor(entry.avg_risk)} />
            ))}
            <LabelList dataKey="avg_risk" position="right" formatter={(v: any) => v.toFixed(3)} style={{ fill: '#c0c0e0', fontSize: 11 }} />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
