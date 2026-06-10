import type { WeatherData } from '@/types';

interface WeatherCardsProps {
  data: WeatherData[];
  liveCount?: number;
}

export default function WeatherCards({ data, liveCount = 0 }: WeatherCardsProps) {
  return (
    <div className="card" style={{ marginBottom: 24 }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 14 }}>
        <div className="section-title" style={{ marginBottom: 0 }}>🌤️ Live Weather — Punjab Districts</div>
        <div style={{ fontSize: 11, color: liveCount >= 1 ? '#2ECC71' : '#7777aa' }}>
          {liveCount >= 1 ? `🟢 OpenWeatherMap live — ${liveCount}/5 districts` : '📦 Sample climate data'}
        </div>
      </div>
      <div className="weather-row">
        {data.map((w) => (
          <div
            key={w.district}
            style={{
              minWidth: 160, flex: '0 0 160px',
              background: 'rgba(255,255,255,0.03)',
              border: '1px solid #2a2a4a',
              borderRadius: 10, padding: '14px 16px',
              textAlign: 'center',
            }}
          >
            <div style={{ fontSize: 26, marginBottom: 4 }}>{w.emoji}</div>
            <div style={{ fontSize: 12, fontWeight: 700, color: '#2ECC71', marginBottom: 6 }}>{w.district}</div>
            <div style={{ fontSize: 28, fontWeight: 800, color: '#e0e0f0', lineHeight: 1, marginBottom: 4 }}>
              {w.temperature_c}°C
            </div>
            <div style={{ fontSize: 11, color: '#9999cc', marginBottom: 4 }}>{w.description}</div>
            <div style={{ fontSize: 11, color: '#7777aa' }}>
              💧 {w.humidity_pct}% humidity
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
