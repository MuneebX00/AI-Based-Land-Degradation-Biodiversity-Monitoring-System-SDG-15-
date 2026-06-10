// ─── Domain Types ────────────────────────────────────────────────────────────

export type LandStatus = 'healthy' | 'at_risk' | 'degraded';
export type RiskLevel = 'low' | 'medium' | 'high';
export type TrendDirection = 'improving' | 'stable' | 'declining';
export type District = 'Lahore' | 'Faisalabad' | 'Multan' | 'Rawalpindi' | 'Gujranwala';

export const DISTRICTS: District[] = ['Lahore', 'Faisalabad', 'Multan', 'Rawalpindi', 'Gujranwala'];

export const STATUS_COLORS: Record<LandStatus, string> = {
  healthy: '#2ECC71',
  at_risk: '#F39C12',
  degraded: '#E74C3C',
};

export const STATUS_LABELS: Record<LandStatus, string> = {
  healthy: 'Healthy',
  at_risk: 'At Risk',
  degraded: 'Degraded',
};

export const NDVI_THRESHOLDS = {
  healthy: 0.55,
  at_risk: 0.35,
} as const;

// ─── Land Record ─────────────────────────────────────────────────────────────

export interface LandRecord {
  id: number;
  latitude: number;
  longitude: number;
  district: District;
  ndvi_value: number;
  land_status: LandStatus;
  risk_score: number;
  confidence: number;
}

// ─── Weather ─────────────────────────────────────────────────────────────────

export interface WeatherData {
  district: District;
  temperature_c: number;
  humidity_pct: number;
  description: string;
  emoji: string;
  source: 'openweathermap' | 'sample';
}

// ─── District Statistics ─────────────────────────────────────────────────────

export interface DistrictStat {
  name: District;
  records: number;
  avg_ndvi: number;
  avg_risk: number;
  healthy_pct: number;
  at_risk_pct: number;
  degraded_pct: number;
  trend: number;
  seasonal_variation: number;
  volatility: number;
  latest_ndvi: number;
  trend_direction: TrendDirection;
}

// ─── NDVI Trend ──────────────────────────────────────────────────────────────

export interface TrendPoint {
  date: string;
  ndvi: number;
  district?: District;
}

export interface DistrictTrendSeries {
  district: District;
  data: TrendPoint[];
}

// ─── Forecast ────────────────────────────────────────────────────────────────

export interface ForecastPoint {
  date: string;
  ndvi: number;
  lower_bound: number;
  upper_bound: number;
  risk_level: RiskLevel;
  label: string;
}

export interface ForecastResult {
  district: District;
  forecast_months: number;
  predictions: ForecastPoint[];
  trend: TrendDirection;
  degradation_risk: number;
  model_type: string;
  historical?: TrendPoint[];
}

// ─── Analysis ────────────────────────────────────────────────────────────────

export interface AnalysisRequest {
  latitude: number;
  longitude: number;
  district?: District;
  date?: string;
}

export interface AnalysisResult {
  latitude: number;
  longitude: number;
  ndvi: number;
  land_status: LandStatus;
  confidence: number;
  risk_score: number;
  probabilities: Record<LandStatus, number>;
  district?: string;
  analyzed_at: string;
}

// ─── Recommendation ──────────────────────────────────────────────────────────

export interface RecommendationItem {
  action_type: string;
  priority: 'high' | 'medium' | 'low';
  description: string;
  priority_score: number;
  land_status: LandStatus;
  sdg_target?: string;
}

export interface RecommendationSummary {
  urgency: 'HIGH' | 'MEDIUM' | 'LOW';
  primary_action: string;
  primary_description: string;
  risk_level: string;
}

// ─── KPI Summary ─────────────────────────────────────────────────────────────

export interface KPISummary {
  total_records: number;
  healthy_pct: number;
  at_risk_pct: number;
  degraded_pct: number;
  worst_district: District;
}

// ─── Global Filter State ─────────────────────────────────────────────────────

export interface GlobalFilter {
  district: District | 'All';
  risk_threshold: number;
  months: 6 | 12 | 24;
}
