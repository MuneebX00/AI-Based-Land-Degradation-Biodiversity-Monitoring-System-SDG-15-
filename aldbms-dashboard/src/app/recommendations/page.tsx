'use client';
import { useState, useEffect } from 'react';
import type { District, LandStatus } from '@/types';
import { DISTRICTS } from '@/types';
import { getRecommendationsAPI } from '@/services/api';
import type { RecommendationsAPIData } from '@/types/api';
import RecommendationAccordion from '@/components/Tables/RecommendationAccordion';
import SDGTable from '@/components/Tables/SDGTable';

export default function RecommendationsPage() {
  const [status, setStatus] = useState<LandStatus>('degraded');
  const [district, setDistrict] = useState<District | 'All'>('All');
  const [riskScore, setRiskScore] = useState<number>(0.8);
  const [droughtIndex, setDroughtIndex] = useState<number>(0.6);
  const [data, setData] = useState<RecommendationsAPIData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    getRecommendationsAPI(status, riskScore, district === 'All' ? undefined : district)
      .then((res) => {
        if (res.success) setData(res.data);
      })
      .finally(() => setLoading(false));
  }, [status, district, riskScore]);

  return (
    <div className="animate-fade">
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: 28, fontWeight: 800, color: '#e0e0f0', margin: '0 0 8px 0' }}>Conservation Recommendations</h1>
        <p style={{ color: '#9999cc', margin: 0, fontSize: 15 }}>AI-powered conservation actions based on land health status</p>
      </div>

      <div className="card" style={{ marginBottom: 24 }}>
        <div className="grid-2">
          <div>
            <label className="form-label">Land Status</label>
            <select className="form-select" value={status} onChange={(e) => setStatus(e.target.value as LandStatus)}>
              <option value="healthy">Healthy</option>
              <option value="at_risk">At Risk</option>
              <option value="degraded">Degraded</option>
            </select>
          </div>
          <div>
            <label className="form-label">District</label>
            <select className="form-select" value={district} onChange={(e) => setDistrict(e.target.value as District | 'All')}>
              <option value="All">All Districts</option>
              {DISTRICTS.map((d) => <option key={d} value={d}>{d}</option>)}
            </select>
          </div>
          <div style={{ marginTop: 12 }}>
            <label className="form-label" style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span>Risk Score</span>
              <span style={{ color: '#e0e0f0' }}>{riskScore.toFixed(2)}</span>
            </label>
            <input type="range" min="0" max="1" step="0.05" value={riskScore} onChange={(e) => setRiskScore(parseFloat(e.target.value))} style={{ width: '100%' }} />
          </div>
          <div style={{ marginTop: 12 }}>
            <label className="form-label" style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span>Drought Index</span>
              <span style={{ color: '#e0e0f0' }}>{droughtIndex.toFixed(2)}</span>
            </label>
            <input type="range" min="0" max="1" step="0.05" value={droughtIndex} onChange={(e) => setDroughtIndex(parseFloat(e.target.value))} style={{ width: '100%' }} />
          </div>
        </div>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: '#7777aa' }}>Loading recommendations...</div>
      ) : data ? (
        <div className="animate-slide">
          <div className="hero-gradient" style={{ display: 'flex', gap: 20, alignItems: 'center' }}>
            <div style={{ background: 'rgba(0,0,0,0.2)', padding: '16px 24px', borderRadius: 8, textAlign: 'center' }}>
              <div style={{ fontSize: 11, fontWeight: 700, color: 'rgba(255,255,255,0.7)', letterSpacing: '0.05em', marginBottom: 4 }}>URGENCY</div>
              <div style={{ fontSize: 24, fontWeight: 800, color: data.summary.urgency === 'HIGH' ? '#E74C3C' : data.summary.urgency === 'MEDIUM' ? '#F39C12' : '#2ECC71' }}>
                {data.summary.urgency}
              </div>
            </div>
            <div>
              <h2 style={{ fontSize: 20, margin: '0 0 8px 0', color: '#fff' }}>{data.summary.primary_action}</h2>
              <p style={{ margin: 0, color: 'rgba(255,255,255,0.9)', fontSize: 14 }}>{data.summary.primary_description}</p>
            </div>
          </div>

          <div style={{ marginBottom: 24 }}>
            <div className="section-title">Recommended Actions</div>
            <RecommendationAccordion items={data.recommendations} />
          </div>

          <SDGTable />
        </div>
      ) : null}
    </div>
  );
}
