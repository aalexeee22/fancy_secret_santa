import { useState } from 'react';
import { FestiveLink } from '../components/christmas/FestiveButton';
import ChristmasSnow from '../components/christmas/ChristmasSnow';
import FloatingOrnaments from '../components/christmas/FloatingOrnaments';
import Character from '../components/christmas/Character';
import ThiefCharacter from '../components/dirty/ThiefCharacter';
import HomeGuide, { HomeFaq, type GuideGame } from '../components/home/HomeGuide';
import SnowEdge from '../components/home/SnowEdge';
import { useI18n } from '../i18n/i18nContext';
import '../styles/home.css';

const NAVBAR_HEIGHT = 64;

export default function Home() {
  const { t } = useI18n();
  const [game, setGame] = useState<GuideGame>('secret');

  return (
    <div>
      {/* Hero: jumătate Secret Santa, jumătate Dirty Santa */}
      <div className="home-hero">
        <FloatingOrnaments variant="hero" />
        <ChristmasSnow tone="light" />

        <div className="home-hero__inner">
          <div className="xmas-float" aria-hidden="true">
            <div className="home-face">
              <Character role="santa" />
              <ThiefCharacter role="santa" size="1.15em" />
            </div>
          </div>
          <h1 className="home-title" aria-label="Secret Santa · Dirty Santa">
            <span className="home-flip" aria-hidden="true">
              <span className="home-flip__secret">Secret</span>
              <span className="home-flip__dirty">Dirty</span>
            </span>{' '}
            <span aria-hidden="true">Santa</span>
          </h1>
          <p className="home-subtitle">{t.home.subtitle}</p>

          <div className="home-halves">
            <section className="home-half home-half--secret">
              <h2><Character role="santa" className="home-half__face" /> Secret Santa</h2>
              <p>{t.home.secretPitch}</p>
              <FestiveLink to="/create" tone="light" gift="🎁">{t.home.createGroup}</FestiveLink>
              <a className="home-half__more" href="#cum-functioneaza" onClick={() => setGame('secret')}>{t.home.learnMore}</a>
            </section>
            <section className="home-half home-half--dirty">
              <h2><ThiefCharacter role="santa" size="1.3em" className="home-half__face" /> Dirty Santa</h2>
              <p>{t.home.dirtyPitch}</p>
              <FestiveLink to="/dirty-santa" tone="gold" gift="😈">{t.home.startDirty}</FestiveLink>
              <a className="home-half__more" href="#cum-functioneaza" onClick={() => setGame('dirty')}>{t.home.learnMore}</a>
            </section>
          </div>

          <div className="home-extra">
            <FestiveLink to="/advent" tone="ghost" small>{t.home.movies}</FestiveLink>
            <FestiveLink to="/stats" tone="ghost" small>{t.home.stats}</FestiveLink>
          </div>
        </div>

        {/* Troianul de la bază: are culoarea secțiunii de dedesubt (crem sau negru). */}
        <SnowEdge variant="drift" color={game === 'dirty' ? '#16161c' : '#FFF8F0'} className="home-hero__drift" />

        {/* Scroll cue */}
        <a href="#cum-functioneaza" className="scroll-cue" style={{
          position: 'absolute',
          bottom: 'calc(var(--drift) + 22px)',
          left: '50%',
          transform: 'translateX(-50%)',
          color: 'rgba(255,255,255,0.85)',
          textDecoration: 'none',
          fontSize: '0.9rem',
          fontWeight: 600,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 4,
          zIndex: 2,
        }}>
          {t.home.howItWorks}
          <span className="scroll-arrow" style={{ fontSize: '1.4rem', lineHeight: 1 }}>↓</span>
        </a>
      </div>

      <HomeGuide game={game} onGame={setGame} />
      <HomeFaq />

      <style>{`
        .home-hero {
          min-height: calc(100vh - ${NAVBAR_HEIGHT}px + var(--drift));
          min-height: calc(100svh - ${NAVBAR_HEIGHT}px + var(--drift));
        }
        .scroll-arrow { animation: cueBounce 1.6s ease-in-out infinite; }
        @keyframes cueBounce {
          0%, 100% { transform: translateY(0); }
          50% { transform: translateY(6px); }
        }
        @media (prefers-reduced-motion: reduce) {
          .scroll-arrow { animation: none; }
        }
      `}</style>
    </div>
  );
}
