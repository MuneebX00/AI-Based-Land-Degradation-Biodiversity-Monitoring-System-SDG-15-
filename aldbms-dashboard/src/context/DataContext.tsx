'use client';
import React, { createContext, useContext, useState, useEffect, useMemo } from 'react';
import type { District, DistrictStat, GlobalFilter, KPISummary, LandRecord, WeatherData } from '@/types';
import { generateDistrictStats, generateLandRecords, getKPISummary, MOCK_WEATHER } from '@/services/mockData';

interface DataContextValue {
  landRecords: LandRecord[];
  districtStats: DistrictStat[];
  weatherData: WeatherData[];
  kpi: KPISummary;
  filter: GlobalFilter;
  setFilter: (f: Partial<GlobalFilter>) => void;
  filteredRecords: LandRecord[];
}

const DataContext = createContext<DataContextValue | null>(null);

export function DataProvider({ children }: { children: React.ReactNode }) {
  const [landRecords] = useState<LandRecord[]>(() => generateLandRecords());
  const [districtStats] = useState<DistrictStat[]>(() => generateDistrictStats());
  const [kpi] = useState<KPISummary>(() => getKPISummary());
  const [filter, setFilterState] = useState<GlobalFilter>({
    district: 'All',
    risk_threshold: 0,
    months: 24,
  });

  const setFilter = (f: Partial<GlobalFilter>) =>
    setFilterState((prev) => ({ ...prev, ...f }));

  const filteredRecords = useMemo(() => {
    let recs = landRecords;
    if (filter.district !== 'All') {
      recs = recs.filter((r) => r.district === filter.district);
    }
    if (filter.risk_threshold > 0) {
      recs = recs.filter((r) => r.risk_score >= filter.risk_threshold);
    }
    return recs;
  }, [landRecords, filter]);

  return (
    <DataContext.Provider value={{
      landRecords, districtStats, weatherData: MOCK_WEATHER, kpi,
      filter, setFilter, filteredRecords,
    }}>
      {children}
    </DataContext.Provider>
  );
}

export function useData() {
  const ctx = useContext(DataContext);
  if (!ctx) throw new Error('useData must be used within DataProvider');
  return ctx;
}
