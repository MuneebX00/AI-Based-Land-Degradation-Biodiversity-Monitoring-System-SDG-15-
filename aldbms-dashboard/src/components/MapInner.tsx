'use client';
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import type { LandRecord } from '@/types';
import { STATUS_COLORS, STATUS_LABELS } from '@/types';

interface MapInnerProps { records: LandRecord[]; }

export default function MapInner({ records }: MapInnerProps) {
  return (
    <MapContainer
      center={[31.5, 73.0]}
      zoom={7}
      style={{ height: '100%', width: '100%', background: '#0f0f1a' }}
      scrollWheelZoom
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {records.map((rec) => (
        <CircleMarker
          key={rec.id}
          center={[rec.latitude, rec.longitude]}
          radius={6 + rec.risk_score * 8}
          pathOptions={{
            color: STATUS_COLORS[rec.land_status],
            fillColor: STATUS_COLORS[rec.land_status],
            fillOpacity: 0.75,
            weight: 1,
          }}
        >
          <Popup>
            <div style={{ minWidth: 160, fontFamily: 'Inter, sans-serif' }}>
              <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 6, color: STATUS_COLORS[rec.land_status] }}>
                ● {STATUS_LABELS[rec.land_status]}
              </div>
              <table style={{ fontSize: 12, borderCollapse: 'collapse', width: '100%' }}>
                <tbody>
                  {[
                    ['District', rec.district],
                    ['NDVI', rec.ndvi_value.toFixed(4)],
                    ['Risk Score', rec.risk_score.toFixed(4)],
                    ['Confidence', `${(rec.confidence * 100).toFixed(1)}%`],
                    ['Lat', rec.latitude.toFixed(4)],
                    ['Lon', rec.longitude.toFixed(4)],
                  ].map(([k, v]) => (
                    <tr key={k}>
                      <td style={{ color: '#888', paddingRight: 8, paddingBottom: 2 }}>{k}</td>
                      <td style={{ fontWeight: 500 }}>{v}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
  );
}
