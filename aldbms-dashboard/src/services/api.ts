import axios from 'axios';
import type { AnalysisRequest, District, LandStatus } from '@/types';
import type { APIResponse, AnalyzeAPIData, DistrictsAPIData, ForecastAPIData, HealthAPIData, RecommendationsAPIData, TrendsAPIData } from '@/types/api';
import {
  generateForecast, generateLandRecords, generateNDVITimeSeries,
  generateDistrictStats, getKPISummary, getRecommendations, MOCK_WEATHER,
} from './mockData';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const API_TOKEN = process.env.NEXT_PUBLIC_API_TOKEN || 'dev-placeholder-token';

const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
});

apiClient.interceptors.request.use((config) => {
  config.headers.Authorization = `Bearer ${API_TOKEN}`;
  return config;
});

// ─── Helpers ─────────────────────────────────────────────────────────────────

function wrap<T>(data: T, message = 'OK'): APIResponse<T> {
  return { success: true, data, message, timestamp: new Date().toISOString() };
}

// ─── Health ──────────────────────────────────────────────────────────────────

export async function getHealth(): Promise<APIResponse<HealthAPIData>> {
  try {
    const res = await apiClient.get<APIResponse<HealthAPIData>>('/api/v1/health');
    return res.data;
  } catch {
    return wrap({ status: 'degraded', version: '1.0.0', database: { connected: false, records: 500 }, models: { classifier_loaded: false, forecaster_available: false }, api: 'mock' } as HealthAPIData, 'Using mock data');
  }
}

// ─── Districts ───────────────────────────────────────────────────────────────

export async function getDistricts(): Promise<APIResponse<DistrictsAPIData>> {
  try {
    const res = await apiClient.get<APIResponse<DistrictsAPIData>>('/api/v1/districts');
    return res.data;
  } catch {
    const districts = generateDistrictStats();
    return wrap({ districts, count: districts.length }, 'Mock district data');
  }
}

// ─── Analyze ─────────────────────────────────────────────────────────────────

export async function analyzePoint(req: AnalysisRequest): Promise<APIResponse<AnalyzeAPIData>> {
  try {
    const res = await apiClient.post<APIResponse<AnalyzeAPIData>>('/api/v1/analyze', req);
    return res.data;
  } catch {
    // Generate deterministic mock result based on coordinates
    const ndvi = Math.round((0.35 + Math.abs(Math.sin(req.latitude * req.longitude)) * 0.45) * 10000) / 10000;
    const land_status: LandStatus = ndvi >= 0.55 ? 'healthy' : ndvi >= 0.35 ? 'at_risk' : 'degraded';
    const confidence = Math.round((0.72 + Math.abs(Math.cos(req.latitude)) * 0.25) * 10000) / 10000;
    const risk_score = Math.round((1 - ndvi) * 10000) / 10000;
    const healthy_p = land_status === 'healthy' ? confidence : (1 - confidence) * 0.3;
    const at_risk_p = land_status === 'at_risk' ? confidence : (1 - confidence) * 0.4;
    const degraded_p = Math.max(0, 1 - healthy_p - at_risk_p);
    return wrap({
      latitude: req.latitude, longitude: req.longitude,
      ndvi, land_status, confidence, risk_score,
      probabilities: { healthy: Math.round(healthy_p * 10000) / 10000, at_risk: Math.round(at_risk_p * 10000) / 10000, degraded: Math.round(degraded_p * 10000) / 10000 },
      district: req.district, analyzed_at: new Date().toISOString().slice(0, 10),
    } as AnalyzeAPIData, 'Mock analysis result');
  }
}

// ─── Forecast ────────────────────────────────────────────────────────────────

export async function getForecast(district: District): Promise<APIResponse<ForecastAPIData>> {
  try {
    const res = await apiClient.get<APIResponse<ForecastAPIData>>(`/api/v1/forecast/${district}`);
    return res.data;
  } catch {
    const result = generateForecast(district);
    return wrap({ ...result, latitude: 31.52, longitude: 74.36 } as ForecastAPIData, 'Mock forecast data');
  }
}

// ─── Trends ──────────────────────────────────────────────────────────────────

export async function getTrends(district?: District, months = 24): Promise<APIResponse<TrendsAPIData>> {
  try {
    const params: Record<string, string | number> = { latitude: 31.52, longitude: 74.36, months };
    if (district) params.district = district;
    const res = await apiClient.get<APIResponse<TrendsAPIData>>('/api/v1/trends', { params });
    return res.data;
  } catch {
    const series = generateNDVITimeSeries();
    const trends = district
      ? series[district].slice(-months)
      : Object.values(series).flat().sort((a, b) => a.date.localeCompare(b.date)).slice(-months);
    const ndvi_mean = Math.round((trends.reduce((a, t) => a + t.ndvi, 0) / trends.length) * 10000) / 10000;
    return wrap({ latitude: 31.52, longitude: 74.36, district, trends, ndvi_mean, ndvi_trend_slope: 0.003, months } as TrendsAPIData, 'Mock trends data');
  }
}

// ─── Recommendations ─────────────────────────────────────────────────────────

export async function getRecommendationsAPI(
  land_status: LandStatus,
  risk_score: number,
  district?: District
): Promise<APIResponse<RecommendationsAPIData>> {
  try {
    const params = { latitude: 31.52, longitude: 74.36, land_status, risk_score, district };
    const res = await apiClient.get<APIResponse<RecommendationsAPIData>>('/api/v1/recommendations', { params });
    return res.data;
  } catch {
    const { recommendations, summary } = getRecommendations(land_status);
    return wrap({ latitude: 31.52, longitude: 74.36, land_status, risk_score, recommendations, summary } as RecommendationsAPIData, 'Mock recommendations');
  }
}

// ─── Weather (always mock for Phase 1) ──────────────────────────────────────
export { MOCK_WEATHER };
export { generateLandRecords, generateNDVITimeSeries, generateDistrictStats, getKPISummary };
