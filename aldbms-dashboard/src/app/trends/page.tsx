'use client';
import { useState, useEffect } from 'react';
import { useData } from '@/context/DataContext';
import { generateNDVITimeSeries } from '@/services/mockData';
import type { District, TrendPoint } from '@/types';
import FilterForm from '@/components/Forms/FilterForm';
import NDVILineChart from '@/components/Charts/NDVILineChart';
import DistrictStatsTable from '@/components/Tables/DistrictStats';
import { DISTRICTS } from '@/types';

export default function TrendsPage() {
  const { districtStats } = useData();
  const [district, setDistrict] = useState<District | 'All'>('All');
  const [months, setMonths] = useState<number>(24);
  const [seriesData, setSeriesData] = useState<Record<District, TrendPoint[]>>({} as any);

  useEffect(() => {
    // In a real app, this would fetch from useApi() /trends endpoint
    const allSeries = generateNDVITimeSeries();
    // Trim to months
    const trimmed = {} as Record<District, TrendPoint[]>;
    DISTRICTS.forEach((d) => {
      trimmed[d] = allSeries[d].slice(-months);
    });
    setSeriesData(trimmed);
  }, [months]);

  const activeDistricts = district === 'All' ? DISTRICTS : [district];

  return (
    <div className="animate-fade">
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: 28, fontWeight: 800, color: '#e0e0f0', margin: '0 0 8px 0' }}>NDVI Trends</h1>
        <p style={{ color: '#9999cc', margin: 0, fontSize: 15 }}>Historical vegetation index trends across Punjab districts</p>
      </div>

      <FilterForm
        district={district} months={months}
        onDistrictChange={setDistrict} onMonthsChange={setMonths}
      />

      <div style={{ marginBottom: 24 }}>
        {Object.keys(seriesData).length > 0 && (
          <NDVILineChart seriesData={seriesData} activeDistricts={activeDistricts} />
        )}
      </div>

      <DistrictStatsTable stats={districtStats} />

      <div className="card" style={{ marginTop: 24 }}>
        <div className="section-title">Summary Callouts</div>
        <ul style={{ listStyleType: 'none', padding: 0, margin: 0 }}>
          {districtStats.map((s) => (
            <li key={s.name} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 0', borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
              <span style={{ fontSize: 16 }}>{s.trend_direction === 'improving' ? '📈' : s.trend_direction === 'declining' ? '📉' : '➡️'}</span>
              <span style={{ color: '#e0e0f0', fontWeight: 600, width: 100 }}>{s.name}:</span>
              <span style={{ color: '#9999cc' }}>
                Trend = <span style={{ color: s.trend_direction === 'declining' ? '#E74C3C' : '#2ECC71' }}>{s.trend.toFixed(4)}</span>, 
                Latest NDVI = <span style={{ color: s.latest_ndvi >= 0.55 ? '#2ECC71' : s.latest_ndvi >= 0.35 ? '#F39C12' : '#E74C3C' }}>{s.latest_ndvi.toFixed(4)}</span>
              </span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
