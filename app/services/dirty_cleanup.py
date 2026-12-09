"""Jocurile Dirty Santa sunt temporare: după petrecere nu mai rămâne nimic.

- un joc terminat se șterge la 24 de ore după final;
- un joc abandonat (în lobby sau în desfășurare) se șterge după 48 de ore fără nicio activitate.

Înainte de ștergere, din fiecare joc terminat se păstrează doar cifrele (câți jucători, câte
furturi etc.), pentru pagina de statistici. Poreclele și codul jocului dispar.
"""
from datetime import datetime, timedelta, timezone

from flask import current_app

from sqlalchemy import func

from ..models import DirtyGame, DirtyGameSummary, DirtyMove, DirtyPlayer, db

FINISHED_TTL = timedelta(hours=24)
ABANDONED_TTL = timedelta(hours=48)


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def summarize_games(games):
    """Cifrele fiecărui joc, ca dicționare în forma lui DirtyGameSummary."""
    ids = [g.id for g in games]
    if not ids:
        return []
    players = dict(db.session.query(DirtyPlayer.game_id, func.count(DirtyPlayer.id))
                   .filter(DirtyPlayer.game_id.in_(ids)).group_by(DirtyPlayer.game_id).all())
    phoneless = dict(db.session.query(DirtyPlayer.game_id, func.count(DirtyPlayer.id))
                     .filter(DirtyPlayer.game_id.in_(ids), DirtyPlayer.added_by_host.is_(True))
                     .group_by(DirtyPlayer.game_id).all())
    moves = {}
    for gid, kind, cnt in db.session.query(DirtyMove.game_id, DirtyMove.kind, func.count(DirtyMove.id)) \
            .filter(DirtyMove.game_id.in_(ids)).group_by(DirtyMove.game_id, DirtyMove.kind).all():
        moves[gid, kind] = cnt
    most_stolen = {}
    for gid, cnt in db.session.query(DirtyMove.game_id, func.count(DirtyMove.id)) \
            .filter(DirtyMove.game_id.in_(ids), DirtyMove.kind == 'steal') \
            .group_by(DirtyMove.game_id, DirtyMove.target_seq).all():
        most_stolen[gid] = max(most_stolen.get(gid, 0), cnt)
    return [{
        'status': g.status,
        'player_count': players.get(g.id, 0),
        'phoneless_count': phoneless.get(g.id, 0),
        'opens': moves.get((g.id, 'open'), 0),
        'steals': moves.get((g.id, 'steal'), 0),
        'final_swaps': moves.get((g.id, 'final_swap'), 0),
        'keeps': moves.get((g.id, 'keep'), 0),
        'most_stolen': most_stolen.get(g.id, 0),
        'created_at': g.created_at,
    } for g in games]


def purge_dirty_games(now=None):
    """Șterge complet jocurile expirate. Întoarce câte jocuri a șters."""
    now = now or utcnow()
    games = DirtyGame.query.filter(
        ((DirtyGame.status == 'finished') & (DirtyGame.finished_at < now - FINISHED_TTL))
        | (DirtyGame.updated_at < now - ABANDONED_TTL)
    ).all()
    if not games:
        db.session.rollback()
        return 0
    expired = [g.id for g in games]
    db.session.add_all(DirtyGameSummary(**row) for row in summarize_games([g for g in games if g.status == 'finished']))
    DirtyMove.query.filter(DirtyMove.game_id.in_(expired)).delete(synchronize_session=False)
    DirtyPlayer.query.filter(DirtyPlayer.game_id.in_(expired)).delete(synchronize_session=False)
    DirtyGame.query.filter(DirtyGame.id.in_(expired)).delete(synchronize_session=False)
    db.session.commit()
    current_app.logger.info('Am șters %s jocuri Dirty Santa expirate.', len(expired))
    return len(expired)
