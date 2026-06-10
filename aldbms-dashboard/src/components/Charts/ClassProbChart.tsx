'use client';
import { BarChart, Bar, XAxis, YAxis, Tooltip, Cell, LabelList, ResponsiveContainer } from 'recharts';
import type { LandStatus } from '@/types';

const COLORS: Record<LandStatus, string> = { healthy: '#2ECC71', at_risk: '#F39C12', degraded: '#E74C3C' };
const LABELS: Record<LandStatus, string> = { healthy: 'Healthy', at_risk: 'At Risk', degraded: 'Degraded' };

interface ClassProbChartProps {
  probabilities: Record<LandStatus, number>;
}

export default function ClassProbChart({ probabilities }: ClassProbChartProps) {
  const data = (Object.keys(probabilities) as LandStatus[]).map((k) => ({
    status: LABELS[k],
    probability: probabilities[k],
    key: k,
  }));

  return (
    <div className="card">
      <div className="section-title">Class Probabilities</div>
      <ResponsiveContainer width="100%" height={200}>
        <BarChart data={data} layout="vertical" margin={{ left: 10, right: 60, top: 8, bottom: 8 }}>
          <XAxis type="number" domain={[0, 1]} tick={{ fill: '#9999cc', fontSize: 11 }} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
          <YAxis type="category" dataKey="status" tick={{ fill: '#c0c0e0', fontSize: 12 }} width={70} />
          <Tooltip
            contentStyle={{ background: '#1e1e3a', border: '1px solid #2a2a4a', borderRadius: 8, color: '#e0e0f0', fontSize: 12 }}
            formatter={(v: any, name: any) => [`${(v * 100).toFixed(1)}%`, 'Probability']}
          />
          <Bar dataKey="probability" radius={[0, 4, 4, 0]} animationDuration={600}>
            {data.map((entry, i) => <Cell key={i} fill={COLORS[entry.key]} />)}
            <LabelList dataKey="probability" position="right" formatter={(v: any) => `${(v * 100).toFixed(1)}%`} style={{ fill: '#c0c0e0', fontSize: 12 }} />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
