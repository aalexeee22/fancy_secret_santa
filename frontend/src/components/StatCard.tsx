import { Card } from 'antd';
import type { ReactNode } from 'react';
import CountUpStatistic from './christmas/CountUpStatistic';
import RevealOnScroll from './christmas/RevealOnScroll';

interface StatCardProps {
  /** mica poveste animată de deasupra cifrei */
  scene: ReactNode | ((visible: boolean) => ReactNode);
  label: string;
  value: number;
  decimals?: number;
  color: string;
  sub?: string;
  delay?: number;
  /** pe fundal închis (Dirty Santa) */
  dark?: boolean;
}

export default function StatCard({ scene, label, value, decimals = 0, color, sub, delay = 0, dark = false }: StatCardProps) {
  return (
    <RevealOnScroll delay={delay} style={{ height: '100%' }}>
      {visible => (
        <Card
          className="xmas-stat xmas-hover-lift"
          style={{
            borderTop: `4px solid ${color}`,
            boxShadow: dark ? '0 6px 24px rgba(0,0,0,0.35)' : '0 4px 24px rgba(0,0,0,0.07)',
            ...(dark && { background: '#1c1c24', borderColor: 'rgba(255,255,255,0.09)', borderTopColor: color }),
          }}
          styles={{ body: { padding: '22px 16px' } }}
        >
          <div className="xmas-stat__scene" aria-hidden="true">
            <span className="xmas-stat__wiggle">{typeof scene === 'function' ? scene(visible) : scene}</span>
          </div>
          <CountUpStatistic value={value} start={visible} decimals={decimals} color={color} />
          <div style={{ fontWeight: 600, color: dark ? '#f4efe6' : '#2c3e50', marginTop: 4 }}>{label}</div>
          {sub && <div style={{ fontSize: '0.8rem', color: dark ? 'rgba(244,239,230,0.62)' : '#95a5a6', marginTop: 4 }}>{sub}</div>}
        </Card>
      )}
    </RevealOnScroll>
  );
}
