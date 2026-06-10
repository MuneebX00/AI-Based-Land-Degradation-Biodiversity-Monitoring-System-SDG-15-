import { SDG_TABLE } from '@/services/mockData';

export default function SDGTable() {
  return (
    <div className="card" style={{ overflowX: 'auto', marginTop: 24 }}>
      <div className="section-title">SDG 15 Alignment</div>
      <table className="data-table">
        <thead>
          <tr>
            <th>Action</th>
            <th>SDG 15 Target</th>
          </tr>
        </thead>
        <tbody>
          {SDG_TABLE.map((row, i) => (
            <tr key={i}>
              <td style={{ fontWeight: 500, color: '#e0e0f0' }}>{row.action}</td>
              <td style={{ color: '#2ECC71' }}>{row.sdg_target}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
