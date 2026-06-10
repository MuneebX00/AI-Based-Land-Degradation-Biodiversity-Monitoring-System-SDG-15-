import type { LandStatus } from '@/types';
import { STATUS_COLORS, STATUS_LABELS } from '@/types';

interface StatusBadgeProps {
  status: LandStatus;
  size?: 'sm' | 'md' | 'lg';
}

export default function StatusBadge({ status, size = 'md' }: StatusBadgeProps) {
  const dots: Record<LandStatus, string> = { healthy: '●', at_risk: '●', degraded: '●' };
  const sz = { sm: { fontSize: 11, padding: '2px 8px' }, md: { fontSize: 13, padding: '3px 10px' }, lg: { fontSize: 15, padding: '5px 14px' } };
  return (
    <span className={`badge badge-${status}`} style={sz[size]}>
      <span style={{ fontSize: sz[size].fontSize - 2 }}>{dots[status]}</span>
      {STATUS_LABELS[status]}
    </span>
  );
}
