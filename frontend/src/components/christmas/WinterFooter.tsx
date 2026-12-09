import { useMemo } from 'react';
import ChristmasSnow from './ChristmasSnow';
import Character from './Character';
import ThiefCharacter from '../dirty/ThiefCharacter';
import { seededRandom } from './random';
import { useI18n } from '../../i18n/i18nContext';

/*
 * Peisajul e desenat lat (3000 de unități, căsuța la mijloc), ca pe ecrane mari să se
 * vadă mai mulți brazi spre margini, fără să fie mărit și tăiat sus. Pe ecrane înguste
 * se vede doar mijlocul.
 */
const SCENE_WIDTH = 3000;
const CENTER = SCENE_WIDTH / 2;
const TREES = [
  -1440, -1320, -1180, -1050, -910, -790, -680, -540, -460, -370, -270,
  300, 390, 480, 560, 700, 820, 940, 1070, 1200, 1330, 1450,
].map((dx, i) => ({ x: CENTER + dx, s: [1.1, 0.8, 1.3, 0.9, 1.2, 0.85, 1.35, 0.95][i % 8] }));

function Tree({ x, s }: { x: number; s: number }) {
  return (
    <g transform={`translate(${x} 128) scale(${s})`}>
      <rect x="-4" y="-6" width="8" height="10" fill="#4a3320" />
      <path d="M0 -70 L22 -32 L-22 -32 Z M0 -52 L28 -12 L-28 -12 Z M0 -34 L34 0 L-34 0 Z" fill="#1f5a3d" />
      {/* Zăpadă: o căciulă pe vârf și câte un pic pe vârful fiecărei crengi. */}
      <path d="M0 -70 L7.5 -57 Q4 -54.5 1.5 -57 Q-1.5 -54 -4 -56.5 Q-6 -55 -7.5 -57 Z" fill="#fff" />
      <g fill="#fff" opacity="0.9">
        <ellipse cx="-18" cy="-33" rx="5" ry="2" />
        <ellipse cx="18" cy="-33" rx="5" ry="2" />
        <ellipse cx="-23" cy="-13" rx="6" ry="2.2" />
        <ellipse cx="23" cy="-13" rx="6" ry="2.2" />
        <ellipse cx="-28" cy="-1" rx="7" ry="2.4" />
        <ellipse cx="28" cy="-1" rx="7" ry="2.4" />
      </g>
    </g>
  );
}

/** Peisaj de iarnă în subsolul tuturor paginilor: brazi, o căsuță luminată și zăpadă. */
export default function WinterFooter() {
  const { t } = useI18n();
  const stars = useMemo(() => {
    const rand = seededRandom(3);
    return Array.from({ length: 75 }, (_, i) => ({ id: i, x: rand() * SCENE_WIDTH, y: rand() * 70, r: 0.6 + rand() * 1.4, delay: `${rand() * 3}s` }));
  }, []);

  return (
    <footer className="xmas-footer">
      {/* Orizontul: un val care urcă peste partea de jos a paginii, ca trecerea spre noapte să nu fie o linie dreaptă. */}
      <svg className="xmas-footer__horizon" viewBox="0 0 1440 100" preserveAspectRatio="none" aria-hidden="true" focusable="false">
        <path d="M0 64 C240 28 480 92 720 62 C960 32 1200 86 1440 52 V100 H0 Z" />
      </svg>
      <ChristmasSnow tone="light" density={0.35} fall="230px" />
      <svg className="xmas-footer__scene" viewBox={`0 0 ${SCENE_WIDTH} 150`} preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">
        {stars.map(s => (
          <circle key={s.id} className="xmas-twinkle" cx={s.x} cy={s.y} r={s.r} fill="#fff7da" style={{ animationDelay: s.delay, transformBox: 'fill-box', transformOrigin: 'center' }} />
        ))}
        <path d="M0 112 Q220 88 440 110 T880 104 T1320 112 T1760 102 T2200 110 T2640 104 T3080 110 V150 H0 Z" fill="#dfe8ef" />
        {TREES.map(t => <Tree key={t.x} {...t} />)}

        {/* Căsuța cu ferestre luminate */}
        <g transform={`translate(${CENTER} 72)`}>
          <rect x="-46" y="10" width="92" height="56" fill="#7a4a2a" />
          <path d="M-58 14 L0 -26 L58 14 Z" fill="#990C0C" />
          <path d="M-58 14 L0 -26 L58 14 L50 16 L0 -18 L-50 16 Z" fill="#fff" />
          <rect x="22" y="-22" width="12" height="22" fill="#5c3a17" />
          <rect className="xmas-footer__window" x="-34" y="24" width="20" height="18" rx="2" fill="#ffd166" />
          <rect className="xmas-footer__window" x="14" y="24" width="20" height="18" rx="2" fill="#ffd166" style={{ animationDelay: '-1.5s' }} />
          <rect x="-8" y="40" width="16" height="26" rx="2" fill="#4a2a14" />
          <circle cx="4" cy="54" r="1.6" fill="#D5A538" />
          <circle cx="-24" cy="33" r="28" fill="#ffd166" opacity="0.12" />
          <circle cx="24" cy="33" r="28" fill="#ffd166" opacity="0.12" />
        </g>
        <path d="M0 132 Q375 120 750 136 T1500 130 T2250 136 T3000 128 V150 H0 Z" fill="#FFF7EB" />
      </svg>
      <div className="xmas-footer__text">
        <Character role="santa" /> <ThiefCharacter role="santa" size="1.2em" style={{ verticalAlign: '-0.2em' }} /> {t.footer}
      </div>
    </footer>
  );
}
