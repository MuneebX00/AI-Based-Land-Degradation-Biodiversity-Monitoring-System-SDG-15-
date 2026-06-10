'use client';
import dynamic from 'next/dynamic';
import type { LandRecord } from '@/types';

// Leaflet requires browser APIs — must be loaded client-side only
const MapInner = dynamic(() => import('./MapInner'), { ssr: false, loading: () => (
  <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#1a1a2e', borderRadius: 12 }}>
    <div style={{ color: '#7777aa', fontSize: 14 }}>Loading map…</div>
  </div>
) });

interface MapProps { records: LandRecord[]; }

export default function Map({ records }: MapProps) {
  return (
    <div className="map-wrapper">
      <MapInner records={records} />
    </div>
  );
}
