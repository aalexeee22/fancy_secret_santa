import { useState, type CSSProperties } from 'react';
import { Card, Col, Row } from 'antd';
import { FestiveLink } from '../christmas/FestiveButton';
import RevealOnScroll from '../christmas/RevealOnScroll';
import ThiefCharacter from '../dirty/ThiefCharacter';
import ChristmasSnow from '../christmas/ChristmasSnow';
import SnowEdge from './SnowEdge';
import { useI18n } from '../../i18n/i18nContext';

export type GuideGame = 'secret' | 'dirty';

const STEP_STYLES = [
  { icon: '🎄', color: '#C0392B' },
  { icon: '🔗', color: '#27AE60' },
  { icon: '📝', color: '#F39C12' },
  { icon: '🎁', color: '#8E44AD' },
];
const DIRTY_ICONS = ['📺', '📱', '🎁', '😈'];

/** Cât stă un joc pe ecran până trece la celălalt. */
const SLIDE_SECONDS = 15;

/** Pe carduri, mouse-ul oprește comutarea. */
interface HoverProps {
  onMouseEnter: () => void;
  onMouseLeave: () => void;
}

function SecretSteps({ hover }: { hover: HoverProps }) {
  const { t } = useI18n();
  return (
    <>
      <div className="home-guide__head">
        <h2>{t.home.secretHowTitle}</h2>
        <p>{t.home.howItWorksIntro}</p>
      </div>
      <Row gutter={[24, 24]} {...hover}>
        {t.home.steps.map((step, i) => {
          const { icon, color } = STEP_STYLES[i];
          return (
            <Col xs={24} md={12} key={step.title}>
              <RevealOnScroll delay={i * 120} style={{ height: '100%' }}>
                <Card
                  className="home-door-card xmas-hover-lift"
                  style={{ borderLeft: `4px solid ${color}`, boxShadow: '0 8px 32px rgba(0,0,0,0.06)', '--door': color } as CSSProperties}
                  styles={{ body: { padding: '24px 26px' } }}
                >
                  <div style={{ display: 'flex', gap: 18, alignItems: 'center', marginBottom: 14 }}>
                    <div className="home-door" aria-hidden="true">
                      <div className="home-door__back">{icon}</div>
                      <div className="home-door__front" style={{ transitionDelay: `${300 + i * 250}ms` }}>{i + 1}</div>
                    </div>
                    <div>
                      <span className="home-door-number" style={{ animationDelay: `${300 + i * 250}ms` }}>{t.home.door(i + 1)}</span>
                      <h3 style={{ fontFamily: 'Georgia, serif', color: '#2c3e50', fontSize: '1.3rem', lineHeight: 1.25 }}>{step.title}</h3>
                    </div>
                  </div>
                  <p style={{ color: '#5d6d7e', lineHeight: 1.7, marginBottom: 12 }}>{step.desc}</p>
                  <p style={{ background: `${color}12`, color: '#2c3e50', borderRadius: 10, padding: '10px 14px', fontSize: '0.9rem', lineHeight: 1.5 }}>
                    💡 {step.tip}
                  </p>
                </Card>
              </RevealOnScroll>
            </Col>
          );
        })}
      </Row>
      <div className="home-guide__cta">
        <FestiveLink to="/create" tone="red" gift="🎁">{t.home.createGroup}</FestiveLink>
      </div>
    </>
  );
}

function DirtySteps({ hover }: { hover: HoverProps }) {
  const { t } = useI18n();
  return (
    <>
      <div className="home-guide__head">
        <ThiefCharacter role="elf" size={84} className="home-dirty__elf" />
        <h2>{t.home.dirtyHowTitle}</h2>
        <p>{t.home.dirtyHowIntro}</p>
      </div>
      <div className="home-dirty__steps" {...hover}>
        {t.dirty.how.map((text, i) => (
          <RevealOnScroll key={text} delay={i * 120} style={{ height: '100%' }}>
            <div className="home-dirty__step xmas-hover-lift">
              <span className="home-dirty__icon" aria-hidden="true">{DIRTY_ICONS[i]}</span>
              <span className="home-dirty__num">{i + 1}</span>
              <p>{text}</p>
            </div>
          </RevealOnScroll>
        ))}
      </div>
      <div className="home-guide__cta">
        <FestiveLink to="/dirty-santa" tone="gold" gift="😈">{t.home.startDirty}</FestiveLink>
      </div>
    </>
  );
}

/**
 * Cum funcționează: toți pașii unui joc deodată, iar secțiunea trece singură de la
 * Secret Santa la Dirty Santa și înapoi, la 15 secunde. Bara de sus arată
 * cât a mai rămas; mouse-ul pe carduri sau butonul de pauză o opresc.
 */
export default function HomeGuide({ game, onGame }: { game: GuideGame; onGame: (game: GuideGame) => void }) {
  const { t } = useI18n();
  const [paused, setPaused] = useState(false);
  const [hovered, setHovered] = useState(false);
  const stopped = paused || hovered;
  const hover: HoverProps = { onMouseEnter: () => setHovered(true), onMouseLeave: () => setHovered(false) };
  const other: GuideGame = game === 'secret' ? 'dirty' : 'secret';

  return (
    <section
      id="cum-functioneaza"
      className={`home-guide home-guide--${game}`}
      aria-roledescription="carousel"
    >
      {/* Ninsoarea continuă și aici, mai rară; fulgii apar treptat sub troian. */}
      <ChristmasSnow key={game} tone={game === 'dirty' ? 'light' : 'ice'} density={0.3} fall="1400px" />
      <div className="home-guide__inner">
        <div className="home-guide__bar">
          <div className="home-games" role="tablist">
            {(['secret', 'dirty'] as const).map(key => (
              <button
                key={key}
                type="button"
                role="tab"
                aria-selected={game === key}
                className={game === key ? `is-active is-${key}` : ''}
                onClick={() => onGame(key)}
              >
                {key === 'secret' ? '🎁 Secret Santa' : '😈 Dirty Santa'}
              </button>
            ))}
          </div>
          <button type="button" className="home-guide__pause" onClick={() => setPaused(p => !p)} aria-label={paused ? t.home.play : t.home.pause}>
            <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" fill="currentColor">
              {paused
                ? <path d="M4.5 2.5v11l9-5.5z" />
                : <><rect x="3.5" y="2.5" width="3" height="11" rx="1" /><rect x="9.5" y="2.5" width="3" height="11" rx="1" /></>}
            </svg>
          </button>
        </div>
        {/* Bara de timp: când se umple, trece la celălalt joc. */}
        <div className="home-guide__timer" aria-hidden="true">
          <span
            key={game}
            className={stopped ? 'is-paused' : ''}
            style={{ '--slide-time': `${SLIDE_SECONDS}s` } as CSSProperties}
            onAnimationEnd={() => onGame(other)}
          />
        </div>

        <div key={game} className="home-guide__panel" role="tabpanel">
          {game === 'secret' ? <SecretSteps hover={hover} /> : <DirtySteps hover={hover} />}
        </div>
      </div>
      <SnowEdge color="#F3ECE3" className="home-guide__edge" />
    </section>
  );
}

/** „Bine de știut”, jos de tot: întrebările despre ambele jocuri. */
export function HomeFaq() {
  const { t } = useI18n();
  const groups = [
    { title: t.home.faqSecret, items: t.home.faqs },
    { title: t.home.faqDirty, items: t.home.dirtyFaqs },
  ];
  return (
    <section className="home-faq-section">
      <ChristmasSnow tone="ice" density={0.2} fall="700px" />
      <div className="home-faq-section__inner">
        <h2>{t.home.faqTitle}</h2>
        <div className="home-faqs">
          {groups.map(group => (
            <div key={group.title} className="home-faq">
              <h3>{group.title}</h3>
              {group.items.map(item => (
                <details key={item.q}>
                  <summary>{item.q}</summary>
                  <p>{item.a}</p>
                </details>
              ))}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
