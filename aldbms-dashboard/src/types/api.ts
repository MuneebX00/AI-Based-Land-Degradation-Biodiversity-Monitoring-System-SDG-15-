import type {
  AnalysisRequest, AnalysisResult, DistrictStat,
  ForecastResult, RecommendationItem, RecommendationSummary,
  TrendPoint
} from '@/types';

// ─── Standard API Response Wrapper ───────────────────────────────────────────

export interface APIResponse<T = unknown> {
  success: boolean;
  data: T;
  message: string;
  timestamp: string;
}

// ─── Per-Endpoint Response Types ─────────────────────────────────────────────

export interface AnalyzeAPIData extends AnalysisResult {}

export interface ForecastAPIData extends Omit<ForecastResult, 'district'> {
  latitude: number;
  longitude: number;
}

export interface TrendsAPIData {
  latitude: number;
  longitude: number;
  district?: string;
  trends: TrendPoint[];
  ndvi_mean: number;
  ndvi_trend_slope: number;
  months: number;
}

export interface RecommendationsAPIData {
  latitude: number;
  longitude: number;
  land_status: string;
  risk_score: number;
  recommendations: RecommendationItem[];
  summary: RecommendationSummary;
}

export interface DistrictsAPIData {
  districts: DistrictStat[];
  count: number;
}

export interface HealthAPIData {
  status: 'healthy' | 'degraded';
  version: string;
  database: { connected: boolean; records: number };
  models: { classifier_loaded: boolean; forecaster_available: boolean };
  api: string;
}
