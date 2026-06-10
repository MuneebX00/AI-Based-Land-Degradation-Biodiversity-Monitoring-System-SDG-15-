'use client';
import { useState, useCallback } from 'react';
import { getForecast } from '@/services/api';
import type { District, ForecastResult } from '@/types';

export function useForecast() {
  const [result, setResult] = useState<ForecastResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [district, setDistrict] = useState<District>('Lahore');

  const generate = useCallback(async (d: District) => {
    setLoading(true); setError(null);
    try {
      const res = await getForecast(d);
      if (res.success) {
        setResult({ ...(res.data as unknown as ForecastResult), district: d });
      } else {
        setError(res.message);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Forecast failed');
    } finally {
      setLoading(false);
    }
  }, []);

  return { result, loading, error, district, setDistrict, generate };
}
