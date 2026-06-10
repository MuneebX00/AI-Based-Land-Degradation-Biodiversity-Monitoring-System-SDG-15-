interface AlertBannerProps {
  type: 'warning' | 'error' | 'success' | 'info';
  message: string;
  onDismiss?: () => void;
}
const ICONS = { warning: '⚠️', error: '🚨', success: '✅', info: 'ℹ️' };
export default function AlertBanner({ type, message, onDismiss }: AlertBannerProps) {
  return (
    <div className={`alert alert-${type} animate-fade`} role="alert">
      <span>{ICONS[type]}</span>
      <span style={{ flex: 1 }}>{message}</span>
      {onDismiss && (
        <button onClick={onDismiss} style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'inherit', fontSize: 16, opacity: 0.7 }}>✕</button>
      )}
    </div>
  );
}
