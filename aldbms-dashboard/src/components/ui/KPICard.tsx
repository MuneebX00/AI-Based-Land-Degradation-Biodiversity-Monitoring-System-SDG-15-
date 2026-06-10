interface KPICardProps {
  label: string;
  value: string | number;
  sub?: string;
  color?: string;
  icon?: string;
}
export default function KPICard({ label, value, sub, color = '#2ECC71', icon }: KPICardProps) {
  return (
    <div className="card animate-slide" style={{ textAlign: 'center', padding: '20px 16px' }}>
      {icon && <div style={{ fontSize: 28, marginBottom: 8 }}>{icon}</div>}
      <div style={{ fontSize: 32, fontWeight: 800, color, lineHeight: 1, marginBottom: 6 }}>{value}</div>
      <div style={{ fontSize: 13, fontWeight: 600, color: '#c0c0e0' }}>{label}</div>
      {sub && <div style={{ fontSize: 11, color: '#7777aa', marginTop: 4 }}>{sub}</div>}
    </div>
  );
}
