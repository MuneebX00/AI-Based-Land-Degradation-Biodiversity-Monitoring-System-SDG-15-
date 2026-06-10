'use client';
import { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';

const NAV_ITEMS = [
  { href: '/',                label: 'Home',            icon: '🏠', desc: 'Dashboard Overview' },
  { href: '/analysis',        label: 'Analysis',        icon: '🔬', desc: 'Point Classification' },
  { href: '/trends',          label: 'Trends',          icon: '📈', desc: 'NDVI Time Series' },
  { href: '/forecast',        label: 'Forecast',        icon: '🔮', desc: '6-Month Prediction' },
  { href: '/recommendations', label: 'Recommendations', icon: '💡', desc: 'Conservation Actions' },
];

export default function Sidebar() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  return (
    <>
      {/* Mobile hamburger */}
      <button
        onClick={() => setOpen(!open)}
        style={{
          position: 'fixed', top: 16, left: 16, zIndex: 60,
          background: '#1a1a2e', border: '1px solid #2a2a4a',
          borderRadius: 8, padding: '8px 12px', cursor: 'pointer',
          display: 'none', color: '#e0e0f0', fontSize: 18,
        }}
        className="hamburger-btn"
        aria-label="Toggle sidebar"
      >
        {open ? '✕' : '☰'}
      </button>

      {/* Overlay */}
      {open && (
        <div
          className="sidebar-overlay"
          onClick={() => setOpen(false)}
          style={{ display: 'block' }}
        />
      )}

      {/* Sidebar */}
      <nav className={`sidebar${open ? ' open' : ''}`} role="navigation" aria-label="Main navigation">
        {/* Logo */}
        <div style={{ padding: '24px 20px 20px', borderBottom: '1px solid #2a2a4a' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 4 }}>
            <span style={{ fontSize: 24 }}>🌍</span>
            <span style={{ fontSize: 15, fontWeight: 800, color: '#e0e0f0', letterSpacing: '-0.02em' }}>ALDBMS</span>
          </div>
          <div style={{ fontSize: 11, color: '#6666aa', lineHeight: 1.4 }}>
            AI Land Degradation &<br />Biodiversity Monitoring
          </div>
        </div>

        {/* Nav items */}
        <div style={{ padding: '12px 12px', flex: 1 }}>
          <div style={{ fontSize: 10, fontWeight: 700, color: '#5555aa', letterSpacing: '0.1em', textTransform: 'uppercase', padding: '8px 8px 4px' }}>
            Navigation
          </div>
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setOpen(false)}
                style={{
                  display: 'flex', alignItems: 'center', gap: 10,
                  padding: '10px 12px', borderRadius: 8,
                  marginBottom: 2, textDecoration: 'none',
                  background: active ? 'rgba(46,204,113,0.1)' : 'transparent',
                  borderLeft: active ? '3px solid #2ECC71' : '3px solid transparent',
                  transition: 'all 0.15s ease',
                  color: active ? '#2ECC71' : '#9999cc',
                }}
                aria-current={active ? 'page' : undefined}
              >
                <span style={{ fontSize: 16, minWidth: 20 }}>{item.icon}</span>
                <div>
                  <div style={{ fontSize: 13, fontWeight: active ? 600 : 400, color: active ? '#2ECC71' : '#c0c0e0' }}>
                    {item.label}
                  </div>
                  <div style={{ fontSize: 10, color: '#6666aa', marginTop: 1 }}>{item.desc}</div>
                </div>
              </Link>
            );
          })}
        </div>

        {/* Status legend */}
        <div style={{ padding: '16px 20px', borderTop: '1px solid #2a2a4a' }}>
          <div style={{ fontSize: 10, fontWeight: 700, color: '#5555aa', letterSpacing: '0.1em', textTransform: 'uppercase', marginBottom: 8 }}>
            Status Legend
          </div>
          {[
            { color: '#2ECC71', label: 'Healthy',  desc: 'NDVI ≥ 0.55' },
            { color: '#F39C12', label: 'At Risk',  desc: '0.35–0.54' },
            { color: '#E74C3C', label: 'Degraded', desc: 'NDVI < 0.35' },
          ].map((s) => (
            <div key={s.label} style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
              <div style={{ width: 8, height: 8, borderRadius: '50%', background: s.color, flexShrink: 0 }} />
              <div>
                <span style={{ fontSize: 11, color: '#c0c0e0', fontWeight: 500 }}>{s.label}</span>
                <span style={{ fontSize: 10, color: '#6666aa', marginLeft: 4 }}>{s.desc}</span>
              </div>
            </div>
          ))}
        </div>

        {/* SDG Badge */}
        <div style={{
          margin: '0 12px 16px',
          background: 'rgba(46,204,113,0.08)',
          border: '1px solid rgba(46,204,113,0.2)',
          borderRadius: 8, padding: '8px 12px', textAlign: 'center',
        }}>
          <div style={{ fontSize: 11, color: '#2ECC71', fontWeight: 700 }}>🎯 SDG 15</div>
          <div style={{ fontSize: 10, color: '#7777aa', marginTop: 2 }}>Life on Land</div>
          <div style={{ fontSize: 9, color: '#5555aa', marginTop: 1 }}>Punjab, Pakistan</div>
        </div>
      </nav>

      <style>{`
        @media (max-width: 768px) {
          .hamburger-btn { display: flex !important; align-items: center; }
        }
      `}</style>
    </>
  );
}
