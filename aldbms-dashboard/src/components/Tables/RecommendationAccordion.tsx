'use client';
import * as Accordion from '@radix-ui/react-accordion';
import type { RecommendationItem } from '@/types';
import StatusBadge from '../ui/StatusBadge';

interface RecommendationAccordionProps { items: RecommendationItem[]; }

export default function RecommendationAccordion({ items }: RecommendationAccordionProps) {
  return (
    <Accordion.Root type="single" collapsible className="card" style={{ padding: 0, overflow: 'hidden' }}>
      {items.map((item, index) => (
        <Accordion.Item key={index} value={`item-${index}`} style={{ borderBottom: index < items.length - 1 ? '1px solid #2a2a4a' : 'none' }}>
          <Accordion.Header style={{ margin: 0 }}>
            <Accordion.Trigger
              style={{
                width: '100%', padding: '16px 20px', background: 'transparent',
                border: 'none', color: '#e0e0f0', fontSize: 15, fontWeight: 600,
                display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                cursor: 'pointer', textAlign: 'left',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <span style={{ color: '#7777aa' }}>{index + 1}.</span>
                <span>{item.action_type}</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                <StatusBadge status={item.land_status} size="sm" />
                <span style={{ fontSize: 12, color: '#9999cc', background: '#1e1e3a', padding: '2px 8px', borderRadius: 4, border: '1px solid #2a2a4a' }}>
                  Score: <span style={{ color: '#e0e0f0', fontWeight: 700 }}>{item.priority_score}</span>
                </span>
                <span style={{ fontSize: 18, color: '#7777aa', transition: 'transform 0.2s', display: 'inline-block' }} className="accordion-chevron">
                  ▼
                </span>
              </div>
            </Accordion.Trigger>
          </Accordion.Header>
          <Accordion.Content style={{ padding: '0 20px 20px', color: '#c0c0e0', fontSize: 14, lineHeight: 1.6 }}>
            <div style={{ padding: '16px', background: 'rgba(255,255,255,0.02)', borderRadius: 8, borderLeft: '3px solid #2ECC71' }}>
              {item.description}
              {item.sdg_target && (
                <div style={{ marginTop: 12, fontSize: 12, color: '#2ECC71', fontWeight: 600 }}>
                  🎯 {item.sdg_target}
                </div>
              )}
            </div>
          </Accordion.Content>
        </Accordion.Item>
      ))}
      <style>{`
        [data-state=open] .accordion-chevron { transform: rotate(180deg); }
      `}</style>
    </Accordion.Root>
  );
}
