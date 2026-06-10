'use client';
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const DATA = [
  { name: 'Healthy',  value: 66.2, color: '#2ECC71' },
  { name: 'At Risk',  value: 24.0, color: '#F39C12' },
  { name: 'Degraded', value: 9.8,  color: '#E74C3C' },
];

const CustomTooltip = ({ active, payload }: any) => {
  if (active && payload?.length) {
    const d = payload[0];
    return (
      <div style={{ background: '#1e1e3a', border: '1px solid #2a2a4a', borderRadius: 8, padding: '10px 14px' }}>
        <div style={{ color: d.payload.color, fontWeight: 700, fontSize: 14 }}>{d.name}</div>
        <div style={{ color: '#e0e0f0', fontSize: 13 }}>{d.value}%</div>
      </div>
    );
  }
  return null;
};

interface LandPieChartProps { data?: { name: string; value: number; color: string }[]; }

export default function LandPieChart({ data = DATA }: LandPieChartProps) {
  return (
    <div className="card">
      <div className="section-title">Land Health Distribution</div>
      <ResponsiveContainer width="100%" height={260}>
        <PieChart>
          <Pie data={data} cx="50%" cy="50%" innerRadius={60} outerRadius={100} paddingAngle={3} dataKey="value" animationBegin={0} animationDuration={800}>
            {data.map((entry, i) => (
              <Cell key={i} fill={entry.color} stroke="rgba(0,0,0,0.2)" strokeWidth={1} />
            ))}
          </Pie>
          <Tooltip content={<CustomTooltip />} />
          <Legend formatter={(v) => <span style={{ color: '#c0c0e0', fontSize: 12 }}>{v}</span>} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
