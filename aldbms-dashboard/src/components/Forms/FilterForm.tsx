'use client';
import type { District } from '@/types';
import { DISTRICTS } from '@/types';

interface FilterFormProps {
  district: District | 'All';
  months: number;
  onDistrictChange: (d: District | 'All') => void;
  onMonthsChange: (m: number) => void;
}

export default function FilterForm({ district, months, onDistrictChange, onMonthsChange }: FilterFormProps) {
  return (
    <div className="card" style={{ marginBottom: 24 }}>
      <div className="grid-2">
        <div>
          <label className="form-label">District Filter</label>
          <select
            className="form-select"
            value={district}
            onChange={(e) => onDistrictChange(e.target.value as District | 'All')}
            id="district-filter"
          >
            <option value="All">All Districts</option>
            {DISTRICTS.map((d) => <option key={d} value={d}>{d}</option>)}
          </select>
        </div>
        <div>
          <label className="form-label">Date Range</label>
          <select
            className="form-select"
            value={months}
            onChange={(e) => onMonthsChange(Number(e.target.value))}
            id="months-filter"
          >
            <option value={6}>Last 6 months</option>
            <option value={12}>Last 12 months</option>
            <option value={24}>Last 24 months</option>
          </select>
        </div>
      </div>
    </div>
  );
}
