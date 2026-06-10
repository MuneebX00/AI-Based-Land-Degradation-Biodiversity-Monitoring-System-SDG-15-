'use client';
import { useState, useEffect } from 'react';
import { getDistricts } from '@/services/api';
import type { DistrictStat } from '@/types';

export function useDistricts() {
  const [districts, setDistricts] = useState<DistrictStat[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getDistricts()
      .then((res) => {
        if (res.success) setDistricts(res.data.districts as unknown as DistrictStat[]);
      })
      .catch((e) => setError(e instanceof Error ? e.message : 'Failed'))
      .finally(() => setLoading(false));
  }, []);

  return { districts, loading, error };
}
