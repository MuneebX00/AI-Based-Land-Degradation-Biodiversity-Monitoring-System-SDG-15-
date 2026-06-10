'use client';
import { useForm } from 'react-hook-form';
import { z } from 'zod';
import { zodResolver } from '@hookform/resolvers/zod';
import type { AnalysisRequest, District } from '@/types';
import { DISTRICTS } from '@/types';

const schema = z.object({
  latitude:  z.coerce.number().min(27.7, 'Min 27.7°N').max(34.2, 'Max 34.2°N'),
  longitude: z.coerce.number().min(69.3, 'Min 69.3°E').max(75.4, 'Max 75.4°E'),
  district:  z.enum(DISTRICTS as [District, ...District[]]).optional(),
});
type FormData = z.infer<typeof schema>;

interface AnalysisFormProps {
  onSubmit: (data: AnalysisRequest) => void;
  loading?: boolean;
}

export default function AnalysisForm({ onSubmit, loading }: AnalysisFormProps) {
  const { register, handleSubmit, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema) as any,
    defaultValues: { latitude: 31.5204, longitude: 74.3587, district: 'Lahore' },
  });

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="card animate-slide" style={{ marginBottom: 24 }}>
      <div className="section-title">🔬 Land Point Analysis</div>
      <div className="grid-3" style={{ marginBottom: 16 }}>
        <div>
          <label className="form-label">Latitude (27.7 – 34.2°N)</label>
          <input type="number" step="0.0001" {...register('latitude')} className="form-input" placeholder="31.5204" id="latitude-input" />
          {errors.latitude && <div className="form-error">{errors.latitude.message}</div>}
        </div>
        <div>
          <label className="form-label">Longitude (69.3 – 75.4°E)</label>
          <input type="number" step="0.0001" {...register('longitude')} className="form-input" placeholder="74.3587" id="longitude-input" />
          {errors.longitude && <div className="form-error">{errors.longitude.message}</div>}
        </div>
        <div>
          <label className="form-label">District</label>
          <select {...register('district')} className="form-select" id="district-select">
            {DISTRICTS.map((d) => <option key={d} value={d}>{d}</option>)}
          </select>
        </div>
      </div>
      <button type="submit" disabled={loading} className="btn btn-danger" id="analyze-btn">
        {loading ? '⏳ Analyzing…' : '🔬 Analyze Land'}
      </button>
    </form>
  );
}
