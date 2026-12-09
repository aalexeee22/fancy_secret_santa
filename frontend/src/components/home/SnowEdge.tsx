import type { CSSProperties } from 'react';

interface SnowEdgeProps {
  /** culoarea secțiunii care urmează (sau a celei de dedesubt) */
  color: string;
  /** drift = troian în două straturi; wave = un singur val moale */
  variant?: 'drift' | 'wave';
  className?: string;
  style?: CSSProperties;
}

/**
 * Marginea de jos a unei secțiuni: în loc de o linie dreaptă, un troian de zăpadă
 * sau un val, colorat ca secțiunea care urmează, ca trecerea să pară continuă.
 */
export default function SnowEdge({ color, variant = 'wave', className = '', style }: SnowEdgeProps) {
  return (
    <svg
      className={`snow-edge snow-edge--${variant} ${className}`}
      viewBox="0 0 1440 100"
      preserveAspectRatio="none"
      aria-hidden="true"
      focusable="false"
      style={{ '--edge': color, ...style } as CSSProperties}
    >
      {variant === 'drift' && (
        <path
          className="snow-edge__back"
          d="M0 46 C160 18 300 58 470 40 C640 22 760 66 940 44 C1110 24 1270 52 1440 30 V100 H0 Z"
        />
      )}
      <path
        className="snow-edge__front"
        d={variant === 'drift'
          ? 'M0 72 C180 48 330 84 520 66 C700 50 820 86 1010 70 C1190 56 1320 80 1440 62 V100 H0 Z'
          : 'M0 64 C240 28 480 92 720 62 C960 32 1200 86 1440 52 V100 H0 Z'}
      />
    </svg>
  );
}
