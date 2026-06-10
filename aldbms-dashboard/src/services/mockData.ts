import type {
  District, DistrictStat, ForecastPoint, ForecastResult,
  LandRecord, LandStatus, RecommendationItem,
  RecommendationSummary, TrendPoint, WeatherData
} from '@/types';
import { DISTRICTS, NDVI_THRESHOLDS, STATUS_COLORS } from '@/types';

// ─── Seeded random for deterministic data ────────────────────────────────────
let seed = 42;
function seededRandom(): number {
  seed = (seed * 9301 + 49297) % 233280;
  return seed / 233280;
}

function randBetween(min: number, max: number): number {
  return min + seededRandom() * (max - min);
}

// ─── District Bounding Boxes ─────────────────────────────────────────────────
const DISTRICT_BOUNDS: Record<District, { lat: [number, number]; lon: [number, number] }> = {
  Lahore:     { lat: [31.2, 31.8], lon: [74.0, 74.6] },
  Faisalabad: { lat: [31.2, 31.7], lon: [72.8, 73.4] },
  Multan:     { lat: [29.8, 30.4], lon: [71.3, 71.8] },
  Rawalpindi: { lat: [33.4, 33.8], lon: [72.9, 73.3] },
  Gujranwala: { lat: [32.0, 32.5], lon: [74.0, 74.5] },
};

function getStatus(ndvi: number): LandStatus {
  if (ndvi >= NDVI_THRESHOLDS.healthy) return 'healthy';
  if (ndvi >= NDVI_THRESHOLDS.at_risk) return 'at_risk';
  return 'degraded';
}

function getRiskScore(ndvi: number): number {
  return Math.max(0, Math.min(1, 1 - ndvi));
}

// ─── 500 Land Records ─────────────────────────────────────────────────────────
// Distribution: 66.2% healthy, 24.0% at_risk, 9.8% degraded
export function generateLandRecords(): LandRecord[] {
  seed = 42;
  const records: LandRecord[] = [];
  let id = 1;

  const statusDist: LandStatus[] = [];
  for (let i = 0; i < 100; i++) {
    const r = i / 100;
    if (r < 0.662) statusDist.push('healthy');
    else if (r < 0.902) statusDist.push('at_risk');
    else statusDist.push('degraded');
  }

  DISTRICTS.forEach((district) => {
    const bounds = DISTRICT_BOUNDS[district];
    for (let i = 0; i < 100; i++) {
      const status = statusDist[i];
      let ndvi: number;
      if (status === 'healthy') ndvi = randBetween(0.55, 0.90);
      else if (status === 'at_risk') ndvi = randBetween(0.35, 0.54);
      else ndvi = randBetween(0.10, 0.34);
      ndvi = Math.round(ndvi * 10000) / 10000;

      records.push({
        id: id++,
        latitude: Math.round(randBetween(bounds.lat[0], bounds.lat[1]) * 10000) / 10000,
        longitude: Math.round(randBetween(bounds.lon[0], bounds.lon[1]) * 10000) / 10000,
        district,
        ndvi_value: ndvi,
        land_status: status,
        risk_score: Math.round(getRiskScore(ndvi) * 10000) / 10000,
        confidence: Math.round(randBetween(0.72, 0.99) * 10000) / 10000,
      });
    }
  });

  return records;
}

// ─── Weather Data (matches spec exactly) ────────────────────────────────────
export const MOCK_WEATHER: WeatherData[] = [
  { district: 'Lahore',     temperature_c: 41.0, humidity_pct: 20.9, description: 'Few clouds',  emoji: '⛅', source: 'sample' },
  { district: 'Faisalabad', temperature_c: 43.4, humidity_pct: 15.0, description: 'Clear sky',   emoji: '☀️', source: 'sample' },
  { district: 'Multan',     temperature_c: 41.0, humidity_pct: 24.9, description: 'Haze',         emoji: '🌫️', source: 'sample' },
  { district: 'Rawalpindi', temperature_c: 36.7, humidity_pct: 30.9, description: 'Clear sky',   emoji: '☀️', source: 'sample' },
  { district: 'Gujranwala', temperature_c: 42.0, humidity_pct: 12.0, description: 'Few clouds',  emoji: '⛅', source: 'sample' },
];

// ─── 24-Month NDVI Time Series ────────────────────────────────────────────────
const DISTRICT_BASE_NDVI: Record<District, number> = {
  Lahore:     0.58,
  Faisalabad: 0.42,
  Multan:     0.60,
  Rawalpindi: 0.55,
  Gujranwala: 0.47,
};

export function generateNDVITimeSeries(): Record<District, TrendPoint[]> {
  seed = 100;
  const result = {} as Record<District, TrendPoint[]>;

  DISTRICTS.forEach((district) => {
    const base = DISTRICT_BASE_NDVI[district];
    const points: TrendPoint[] = [];
    const startDate = new Date('2024-07-01');

    for (let m = 0; m < 24; m++) {
      const date = new Date(startDate);
      date.setMonth(date.getMonth() + m);
      const seasonal = Math.sin((m / 12) * 2 * Math.PI) * 0.08;
      const trend = m * 0.003;
      const noise = (seededRandom() - 0.5) * 0.06;
      const ndvi = Math.max(0.1, Math.min(0.9, base + seasonal + trend + noise));
      points.push({
        date: date.toISOString().slice(0, 10),
        ndvi: Math.round(ndvi * 10000) / 10000,
        district,
      });
    }
    result[district] = points;
  });

  return result;
}

// ─── District Statistics ─────────────────────────────────────────────────────
export function generateDistrictStats(): DistrictStat[] {
  const series = generateNDVITimeSeries();
  const records = generateLandRecords();

  return DISTRICTS.map((district) => {
    const pts = series[district];
    const vals = pts.map((p) => p.ndvi);
    const mean = vals.reduce((a, b) => a + b, 0) / vals.length;
    const latest = vals[vals.length - 1];
    const slope = (vals[vals.length - 1] - vals[0]) / vals.length;
    const variance = vals.reduce((acc, v) => acc + Math.pow(v - mean, 2), 0) / vals.length;
    const distRecords = records.filter((r) => r.district === district);

    return {
      name: district,
      records: distRecords.length,
      avg_ndvi: Math.round(mean * 10000) / 10000,
      avg_risk: Math.round((distRecords.reduce((a, r) => a + r.risk_score, 0) / distRecords.length) * 10000) / 10000,
      healthy_pct: Math.round((distRecords.filter((r) => r.land_status === 'healthy').length / distRecords.length) * 1000) / 10,
      at_risk_pct: Math.round((distRecords.filter((r) => r.land_status === 'at_risk').length / distRecords.length) * 1000) / 10,
      degraded_pct: Math.round((distRecords.filter((r) => r.land_status === 'degraded').length / distRecords.length) * 1000) / 10,
      trend: Math.round(slope * 10000) / 10000,
      seasonal_variation: Math.round(Math.sqrt(variance) * 10000) / 10000,
      volatility: Math.round(Math.sqrt(variance) * 10000) / 10000,
      latest_ndvi: Math.round(latest * 10000) / 10000,
      trend_direction: slope > 0.005 ? 'improving' : slope < -0.005 ? 'declining' : 'stable',
    };
  });
}

// ─── 6-Month Forecast ────────────────────────────────────────────────────────
export function generateForecast(district: District): ForecastResult {
  seed = DISTRICTS.indexOf(district) * 77 + 13;
  const series = generateNDVITimeSeries();
  const historical = series[district];
  const lastNdvi = historical[historical.length - 1].ndvi;
  const predictions: ForecastPoint[] = [];
  const startDate = new Date('2026-06-01');

  for (let m = 0; m < 6; m++) {
    const date = new Date(startDate);
    date.setMonth(date.getMonth() + m);
    const trend = -0.008 * m;
    const noise = (seededRandom() - 0.5) * 0.04;
    const ndvi = Math.max(0.1, Math.min(0.9, lastNdvi + trend + noise));
    const rounded = Math.round(ndvi * 10000) / 10000;
    const label = rounded >= NDVI_THRESHOLDS.healthy ? 'Healthy' : rounded >= NDVI_THRESHOLDS.at_risk ? 'At Risk' : 'Degraded';
    const risk_level = rounded >= NDVI_THRESHOLDS.healthy ? 'low' : rounded >= NDVI_THRESHOLDS.at_risk ? 'medium' : 'high';
    predictions.push({
      date: date.toISOString().slice(0, 10),
      ndvi: rounded,
      lower_bound: Math.round((rounded - 0.05) * 10000) / 10000,
      upper_bound: Math.round((rounded + 0.05) * 10000) / 10000,
      risk_level,
      label,
    });
  }

  const atRiskCount = predictions.filter((p) => p.label !== 'Healthy').length;
  const degradedCount = predictions.filter((p) => p.label === 'Degraded').length;

  return {
    district,
    forecast_months: 6,
    predictions,
    trend: 'declining',
    degradation_risk: Math.round((atRiskCount / 6) * 1000) / 10,
    model_type: 'MLPRegressor',
    historical: historical.slice(-12),
  };
}

// ─── Recommendations ─────────────────────────────────────────────────────────
const ALL_RECOMMENDATIONS: Record<LandStatus, RecommendationItem[]> = {
  healthy: [
    { action_type: 'Biodiversity Survey', priority: 'low',    description: 'Conduct seasonal biodiversity surveys to monitor species diversity and ecosystem health.',    priority_score: 75, land_status: 'healthy', sdg_target: '15.5 — Reduce biodiversity loss' },
    { action_type: 'Grazing Control',     priority: 'low',    description: 'Implement rotational grazing schedules to prevent overgrazing in healthy zones.',             priority_score: 68, land_status: 'healthy', sdg_target: '15.4 — Conserve mountain ecosystems' },
    { action_type: 'Water Harvesting',    priority: 'medium', description: 'Install rainwater harvesting systems to conserve water resources during dry seasons.',        priority_score: 72, land_status: 'healthy', sdg_target: '15.1 — Conserve terrestrial ecosystems' },
  ],
  at_risk: [
    { action_type: 'Tree Plantation',   priority: 'high',   description: 'Plant native drought-resistant trees (Kikar, Shisham) on 20% of affected area.',               priority_score: 100, land_status: 'at_risk', sdg_target: '15.2 — Restore degraded ecosystems' },
    { action_type: 'Soil Conservation', priority: 'high',   description: 'Apply contour bunding and check dams to reduce soil erosion and retain moisture.',              priority_score: 92,  land_status: 'at_risk', sdg_target: '15.3 — Combat desertification' },
    { action_type: 'Water Harvesting',  priority: 'medium', description: 'Install drip irrigation systems to reduce water stress and improve vegetation cover.',           priority_score: 86,  land_status: 'at_risk', sdg_target: '15.1 — Conserve terrestrial ecosystems' },
    { action_type: 'Crop Rotation',     priority: 'medium', description: 'Implement seasonal crop rotation with nitrogen-fixing legumes to restore soil fertility.',      priority_score: 81,  land_status: 'at_risk', sdg_target: '15.3 — Combat desertification' },
  ],
  degraded: [
    { action_type: 'Emergency Reforestation', priority: 'high',   description: 'Immediate large-scale reforestation with native species covering at least 40% of degraded area.', priority_score: 100, land_status: 'degraded', sdg_target: '15.2 — Restore degraded ecosystems' },
    { action_type: 'Soil Restoration',        priority: 'high',   description: 'Apply organic compost and bio-fertilizers to restore soil structure and microbial activity.',       priority_score: 96,  land_status: 'degraded', sdg_target: '15.3 — Combat desertification' },
    { action_type: 'Erosion Control',         priority: 'high',   description: 'Install gabion walls and terracing to halt soil erosion on steep degraded slopes.',                priority_score: 93,  land_status: 'degraded', sdg_target: '15.3 — Combat desertification' },
    { action_type: 'Water Harvesting',        priority: 'medium', description: 'Construct farm ponds and percolation tanks to recharge groundwater in degraded zones.',             priority_score: 87,  land_status: 'degraded', sdg_target: '15.1 — Conserve terrestrial ecosystems' },
    { action_type: 'Community Mobilization',  priority: 'medium', description: 'Engage local communities in degraded land monitoring and participatory restoration programs.',      priority_score: 80,  land_status: 'degraded', sdg_target: '15.9 — Integrate biodiversity values' },
  ],
};

const URGENCY_MAP: Record<LandStatus, 'HIGH' | 'MEDIUM' | 'LOW'> = {
  healthy: 'LOW',
  at_risk: 'MEDIUM',
  degraded: 'HIGH',
};

export function getRecommendations(status: LandStatus): { recommendations: RecommendationItem[]; summary: RecommendationSummary } {
  const recommendations = ALL_RECOMMENDATIONS[status];
  const primary = recommendations[0];
  return {
    recommendations,
    summary: {
      urgency: URGENCY_MAP[status],
      primary_action: primary.action_type,
      primary_description: primary.description,
      risk_level: status === 'degraded' ? 'Critical' : status === 'at_risk' ? 'Moderate' : 'Low',
    },
  };
}

// ─── SDG Table ────────────────────────────────────────────────────────────────
export const SDG_TABLE = [
  { action: 'Tree Plantation',       sdg_target: '15.2 — Restore degraded land & forests' },
  { action: 'Soil Restoration',      sdg_target: '15.3 — Combat desertification' },
  { action: 'Water Harvesting',      sdg_target: '15.1 — Conserve terrestrial ecosystems' },
  { action: 'Biodiversity Survey',   sdg_target: '15.5 — Reduce biodiversity loss' },
  { action: 'Grazing Control',       sdg_target: '15.4 — Conserve mountain ecosystems' },
];

// ─── KPI Summary ─────────────────────────────────────────────────────────────
export function getKPISummary() {
  return {
    total_records: 500,
    healthy_pct: 66.2,
    at_risk_pct: 24.0,
    degraded_pct: 9.8,
    worst_district: 'Gujranwala' as District,
  };
}

// ─── Color helpers ────────────────────────────────────────────────────────────
export { STATUS_COLORS };
