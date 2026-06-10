'use client';
import { useState, useCallback } from 'react';
import { analyzePoint } from '@/services/api';
import type { AnalysisRequest, AnalysisResult, District, LandStatus } from '@/types';

export function useAnalysis() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const analyze = useCallback(async (req: AnalysisRequest) => {
    setLoading(true); setError(null); setSuccess(null);
    try {
      const res = await analyzePoint(req);
      if (res.success) {
        setResult(res.data);
        setSuccess(`Analysis complete for (${req.latitude}, ${req.longitude})`);
      } else {
        setError(res.message);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Analysis failed');
    } finally {
      setLoading(false);
    }
  }, []);

  const reset = useCallback(() => { setResult(null); setError(null); setSuccess(null); }, []);
  return { result, loading, error, success, analyze, reset };
}

// ─── Batch sample data ────────────────────────────────────────────────────────
export const BATCH_SAMPLE = [
  { district: 'Lahore' as District,     latitude: 31.5204, longitude: 74.3587, ndvi_value: 0.609, land_status: 'healthy' as LandStatus, risk_score: 0.391 },
  { district: 'Faisalabad' as District, latitude: 31.4504, longitude: 73.1350, ndvi_value: 0.412, land_status: 'at_risk' as LandStatus, risk_score: 0.588 },
  { district: 'Multan' as District,     latitude: 30.1575, longitude: 71.5249, ndvi_value: 0.642, land_status: 'healthy' as LandStatus, risk_score: 0.358 },
  { district: 'Rawalpindi' as District, latitude: 33.5651, longitude: 73.0169, ndvi_value: 0.524, land_status: 'at_risk' as LandStatus, risk_score: 0.476 },
  { district: 'Gujranwala' as District, latitude: 32.1617, longitude: 74.1883, ndvi_value: 0.318, land_status: 'degraded' as LandStatus, risk_score: 0.682 },
  { district: 'Lahore' as District,     latitude: 31.3800, longitude: 74.2200, ndvi_value: 0.710, land_status: 'healthy' as LandStatus, risk_score: 0.290 },
  { district: 'Faisalabad' as District, latitude: 31.3700, longitude: 73.0800, ndvi_value: 0.398, land_status: 'at_risk' as LandStatus, risk_score: 0.602 },
  { district: 'Multan' as District,     latitude: 30.2100, longitude: 71.4600, ndvi_value: 0.265, land_status: 'degraded' as LandStatus, risk_score: 0.735 },
  { district: 'Rawalpindi' as District, latitude: 33.6100, longitude: 73.1000, ndvi_value: 0.581, land_status: 'healthy' as LandStatus, risk_score: 0.419 },
  { district: 'Gujranwala' as District, latitude: 32.2000, longitude: 74.2500, ndvi_value: 0.471, land_status: 'at_risk' as LandStatus, risk_score: 0.529 },
];
