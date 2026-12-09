"""Dirty Santa: regulile jocului, tokenurile și ștergerea jocurilor vechi."""
import os
import sys
import unittest
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ['DATABASE_URL'] = os.environ.get('TEST_DATABASE_URL', 'sqlite://')
os.environ['SECRET_KEY'] = 'isolated-dirty-santa-test-key'
os.environ['RATELIMIT_ENABLED'] = '0'
os.environ['FLASK_DEBUG'] = '0'

from app import create_app, db
from app.dirty_engine import (
    BLOCK_PROTECTED, BLOCK_STEAL_BACK, PHASE_DONE, PHASE_FINAL, Move, RuleError, apply_move, awards, replay,
)
from app.sarmale import QuantumSarmale
from app.dirty_santa import utcnow
from app.models import DirtyGame, DirtyGameSummary, DirtyMove, DirtyPlayer
from app.services.dirty_cleanup import purge_dirty_games


class EngineTests(unittest.TestCase):
    """Regulile, fără server: ordinea e A=1, B=2, C=3."""

    def play(self, moves, steal_limit=3, final_round=True, order=(1, 2, 3), robbed_limit=None):
        return replay(order, [Move(seq=i + 1, **m) for i, m in enumerate(moves)], steal_limit, final_round, robbed_limit)

    def refused(self, state, key, **move):
        before = (dict(state.holder), state.current)
        with self.assertRaises(RuleError) as caught:
            apply_move(state, Move(seq=99, **move))
        self.assertEqual(caught.exception.key, key)
        self.assertEqual((dict(state.holder), state.current), before)

    def test_turns_follow_the_order(self):
        state = self.play([dict(kind='open', actor_id=1)])
        self.assertEqual(state.current, 2)
        self.refused(state, 'dirty_not_your_turn', kind='open', actor_id=3)

    def test_victim_plays_next_and_chain_ends_on_open(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='steal', actor_id=2, target_seq=1),
        ])
        self.assertEqual(state.current, 1)
        self.assertEqual(state.gifts[1].holder_id, 2)
        self.assertNotIn(1, state.holder)
        apply_move(state, Move(seq=3, kind='open', actor_id=1))
        self.assertEqual(state.current, 3)
        # Cadourile n-au nume: sunt numerotate în ordinea în care au fost desfăcute.
        self.assertEqual([g.number for g in state.gifts.values()], [1, 2])

    def test_no_immediate_steal_back_but_later_yes(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='steal', actor_id=2, target_seq=1),
        ], order=(1, 2, 3, 4))
        # 1 trage din nou, dar nu poate lua înapoi chiar cadoul care tocmai i-a fost furat.
        self.assertEqual(state.current, 1)
        self.assertEqual(state.block_reason(1), BLOCK_STEAL_BACK)
        self.refused(state, 'dirty_no_steal_back', kind='steal', actor_id=1, target_seq=1)
        apply_move(state, Move(seq=3, kind='open', actor_id=1))
        # 3 îi fură lui 1 cadoul nou; acum 1 poate lua cadoul #1 de la 2.
        apply_move(state, Move(seq=4, kind='steal', actor_id=3, target_seq=3))
        self.assertEqual(state.current, 1)
        self.assertEqual(state.block_reason(3), BLOCK_STEAL_BACK)
        self.assertIsNone(state.block_reason(1))
        apply_move(state, Move(seq=5, kind='steal', actor_id=1, target_seq=1))
        # Iar 2, păgubit acum, nu-l poate lua înapoi imediat.
        self.assertEqual(state.current, 2)
        self.refused(state, 'dirty_no_steal_back', kind='steal', actor_id=2, target_seq=1)
        apply_move(state, Move(seq=6, kind='open', actor_id=2))
        self.assertEqual(state.current, 4)
        self.assertIsNone(state.just_lost)

    def test_player_protected_after_being_robbed_n_times(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='steal', actor_id=2, target_seq=1),
            dict(kind='open', actor_id=1),
        ], robbed_limit=1)
        # 1 a fost furat o dată: cadoul lui nou e protejat.
        self.assertTrue(state.is_protected(1))
        self.assertEqual(state.block_reason(3), BLOCK_PROTECTED)
        self.refused(state, 'dirty_player_protected', kind='steal', actor_id=3, target_seq=3)
        apply_move(state, Move(seq=4, kind='steal', actor_id=3, target_seq=1))
        self.assertTrue(state.is_protected(2))
        apply_move(state, Move(seq=5, kind='open', actor_id=2))
        # 1 e protejat, deci cadoul lui e fixat: nu mai are ultima șansă.
        self.assertEqual(state.phase, PHASE_DONE)

    def test_final_round_cannot_take_from_protected_players(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='open', actor_id=2),
            dict(kind='steal', actor_id=3, target_seq=2),
            dict(kind='open', actor_id=2),
        ], robbed_limit=1)
        # 2 a fost furat o dată, deci e protejat; 1 poate lua doar de la 3.
        self.assertEqual(state.phase, PHASE_FINAL)
        self.assertEqual(state.stealable_ids(), [2])
        self.assertEqual(state.block_reason(4), BLOCK_PROTECTED)

    def test_without_robbed_limit_nobody_is_protected(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='steal', actor_id=2, target_seq=1),
        ])
        self.assertFalse(state.is_protected(1))

    def test_gift_locks_at_the_limit(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='steal', actor_id=2, target_seq=1),
            dict(kind='open', actor_id=1),
            dict(kind='steal', actor_id=3, target_seq=1),
        ], steal_limit=2)
        self.assertTrue(state.is_locked(state.gifts[1]))
        apply_move(state, Move(seq=5, kind='open', actor_id=2))
        # Ultima șansă: A poate lua doar ce nu e blocat.
        self.assertEqual(state.phase, PHASE_FINAL)
        self.refused(state, 'dirty_gift_locked', kind='final_swap', actor_id=1, target_seq=1)

    def test_final_swap_and_finish(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='open', actor_id=2),
            dict(kind='open', actor_id=3),
        ])
        self.assertEqual((state.phase, state.current), (PHASE_FINAL, 1))
        apply_move(state, Move(seq=4, kind='final_swap', actor_id=1, target_seq=2))
        self.assertTrue(state.finished)
        self.assertEqual(state.holder, {1: 2, 2: 1, 3: 3})
        self.refused(state, 'dirty_game_over', kind='keep', actor_id=1)

    def test_without_final_round_game_ends_after_last_open(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='open', actor_id=2),
            dict(kind='open', actor_id=3),
        ], final_round=False)
        self.assertEqual(state.phase, PHASE_DONE)

    def test_final_round_skipped_when_own_gift_is_locked(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='open', actor_id=2),
            dict(kind='steal', actor_id=3, target_seq=1),
            dict(kind='steal', actor_id=1, target_seq=2),
            dict(kind='open', actor_id=2),
        ], steal_limit=1)
        # A are cadoul 2, blocat: n-are ce schimba.
        self.assertEqual(state.phase, PHASE_DONE)

    def test_cannot_open_more_gifts_than_players(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='open', actor_id=2),
            dict(kind='open', actor_id=3),
        ])
        self.refused(state, 'dirty_invalid_move', kind='open', actor_id=1)

    def test_awards(self):
        state = self.play([
            dict(kind='open', actor_id=1),
            dict(kind='steal', actor_id=2, target_seq=1),
            dict(kind='open', actor_id=1),
            dict(kind='steal', actor_id=3, target_seq=1),
            dict(kind='steal', actor_id=2, target_seq=3),
            dict(kind='open', actor_id=1),
            dict(kind='keep', actor_id=1),
        ])
        result = awards(state)
        self.assertEqual(result['biggest_thief'], [2])
        self.assertEqual(result['most_wanted_gift'], [1])
        self.assertEqual(result['unlucky'], [1])


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()

    def setUp(self):
        self.context = self.app.app_context()
        self.context.push()
        db.drop_all()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        self.context.pop()

    def create(self, **settings):
        response = self.client.post('/api/dirty', json=settings)
        self.assertEqual(response.status_code, 201)
        return response.json['code'], {'X-Host-Token': response.json['host_token']}

    def join(self, code, nickname):
        response = self.client.post(f'/api/dirty/{code}/join', json={'nickname': nickname})
        self.assertEqual(response.status_code, 201, response.json)
        return response.json['player_id'], {'X-Player-Token': response.json['token']}

    def started(self, players=('Ana', 'Bogdan', 'Cristi'), **settings):
        code, host = self.create(**settings)
        joined = {name: self.join(code, name) for name in players}
        state = self.client.post(f'/api/dirty/{code}/start', headers=host).json
        return code, host, joined, state

    def move(self, code, headers, version, **body):
        return self.client.post(f'/api/dirty/{code}/move', json={'version': version, **body}, headers=headers)

    def headers_of(self, joined, player_id):
        return next(h for pid, h in joined.values() if pid == player_id)

    def test_code_is_readable_and_normalized(self):
        code, _ = self.create()
        self.assertEqual(len(code), 6)
        self.assertFalse(set(code) & set('0O1IL'))
        spaced = code[:3].lower() + ' ' + code[3:].lower()
        self.assertEqual(self.client.get(f'/api/dirty/{spaced}/info').json['code'], code)

    def test_nothing_visible_without_a_token(self):
        code, host, joined, _ = self.started()
        response = self.client.get(f'/api/dirty/{code}')
        self.assertEqual(response.status_code, 403)
        self.assertNotIn('players', response.json)
        info = self.client.get(f'/api/dirty/{code}/info').json
        self.assertNotIn('players', info)
        self.assertEqual(info['status'], 'playing')
        # Tokenul unui joc nu merge la altul.
        other, _ = self.create()
        self.assertEqual(self.client.get(f'/api/dirty/{other}', headers=joined['Ana'][1]).status_code, 403)

    def test_no_new_players_after_start_but_old_ones_come_back(self):
        code, host, joined, _ = self.started()
        late = self.client.post(f'/api/dirty/{code}/join', json={'nickname': 'Dan'})
        self.assertEqual(late.status_code, 409)
        self.assertEqual(late.json['status'], 'playing')
        self.assertTrue(late.json['started_at'].endswith('Z'))
        # „Refresh”: același token, aceeași stare.
        state = self.client.get(f'/api/dirty/{code}', headers=joined['Ana'][1]).json
        self.assertEqual(state['me'], joined['Ana'][0])
        self.assertEqual(state['status'], 'playing')

    def test_duplicate_nickname_and_minimum_players(self):
        code, host = self.create()
        self.join(code, 'Ana')
        self.assertEqual(self.client.post(f'/api/dirty/{code}/join', json={'nickname': 'ana'}).status_code, 400)
        self.join(code, 'Bogdan')
        self.assertEqual(self.client.post(f'/api/dirty/{code}/start', headers=host).status_code, 400)

    def test_only_host_can_start(self):
        code, host = self.create()
        players = [self.join(code, n) for n in ('Ana', 'Bogdan', 'Cristi')]
        self.assertEqual(self.client.post(f'/api/dirty/{code}/start', headers=players[0][1]).status_code, 403)

    def test_full_game_with_steal_undo_and_finish(self):
        code, host, joined, state = self.started()
        version = state['version']
        order = [p['id'] for p in state['players']]
        first, second, third = (self.headers_of(joined, pid) for pid in order)

        # Al doilea nu poate juca în locul primului.
        self.assertEqual(self.move(code, second, version, kind='open').status_code, 400)

        state = self.move(code, first, version, kind='open').json
        gift = state['gifts'][0]['id']
        state = self.move(code, second, state['version'], kind='steal', gift_id=gift).json
        self.assertEqual(state['turn']['player_id'], order[0])
        self.assertEqual(state['moves'][-1]['victim_id'], order[0])
        # Furtul înapoi imediat e refuzat, iar telefonul află de ce.
        self.assertEqual(next(g for g in state['gifts'] if g['id'] == gift)['block'], 'steal_back')
        back = self.move(code, first, state['version'], kind='steal', gift_id=gift)
        self.assertEqual(back.status_code, 400)
        state = self.move(code, first, state['version'], kind='open').json
        self.assertEqual(state['turn']['player_id'], order[2])
        self.assertEqual(state['settings']['robbed_limit'], 3)
        robbed = {p['id']: p['robbed'] for p in state['players']}
        self.assertEqual(robbed[order[0]], 1)

        # Dublu-tap: a doua cerere cu aceeași versiune e refuzată.
        stale_version = state['version']
        state = self.move(code, third, stale_version, kind='open').json
        self.assertEqual(self.move(code, third, stale_version, kind='open').status_code, 409)
        self.assertEqual(state['turn']['phase'], 'final')

        # Undo, apoi din nou.
        undone = self.client.post(f'/api/dirty/{code}/undo', json={'version': state['version']}, headers=host).json
        self.assertEqual(len(undone['moves']), 3)
        self.assertEqual(undone['turn']['player_id'], order[2])
        state = self.move(code, third, undone['version'], kind='open').json
        self.assertEqual(state['turn']['phase'], 'final')

        # Organizatorul joacă în locul celui de la rând (ultima șansă: rămâne cu cadoul).
        state = self.move(code, host, state['version'], kind='keep').json
        self.assertTrue(state['moves'][-1]['by_host'])
        self.assertEqual(state['status'], 'finished')
        self.assertIsNotNone(state['finished_at'])
        self.assertEqual(state['awards']['biggest_thief'], [order[1]])
        self.assertEqual(self.move(code, first, state['version'], kind='keep').status_code, 409)

        # Undo după final redeschide jocul.
        undone = self.client.post(f'/api/dirty/{code}/undo', json={'version': state['version']}, headers=host).json
        self.assertEqual(undone['status'], 'playing')

    def test_host_adds_players_without_phones_and_plays_for_them(self):
        code, host = self.create()
        ana_id, ana = self.join(code, 'Ana')
        add = lambda name, headers=host: self.client.post(f'/api/dirty/{code}/players', json={'nickname': name}, headers=headers)

        # Doar organizatorul poate adăuga, iar numele rămân unice.
        self.assertEqual(add('Bunica', ana).status_code, 403)
        self.assertEqual(add('Bunica').status_code, 201)
        self.assertEqual(add('bunica').status_code, 400)
        state = add('Tata').json
        local = {p['nickname']: p['local'] for p in state['players']}
        self.assertEqual(local, {'Ana': False, 'Bunica': True, 'Tata': True})

        state = self.client.post(f'/api/dirty/{code}/start', headers=host).json
        self.assertEqual(add('Unchiul').status_code, 400)

        # Când e rândul unui jucător fără telefon, organizatorul mută pentru el.
        while state['turn']['player_id'] == ana_id:
            state = self.move(code, ana, state['version'], kind='open').json
        current = state['turn']['player_id']
        state = self.move(code, host, state['version'], kind='open').json
        self.assertEqual(state['moves'][-1]['actor_id'], current)
        self.assertTrue(state['moves'][-1]['by_host'])

        # Dacă primește totuși un telefon, joacă singur de acolo.
        bunica = next(p['id'] for p in state['players'] if p['nickname'] == 'Bunica')
        token = self.client.post(f'/api/dirty/{code}/players/{bunica}/reconnect', headers=host).json['token']
        me = self.client.get(f'/api/dirty/{code}', headers={'X-Player-Token': token}).json
        self.assertEqual(me['me'], bunica)
        self.assertFalse(next(p for p in me['players'] if p['id'] == bunica)['local'])

    def test_polling_returns_204_when_nothing_changed(self):
        code, host, joined, state = self.started()
        headers = joined['Ana'][1]
        self.assertEqual(self.client.get(f'/api/dirty/{code}?since={state["version"]}', headers=headers).status_code, 204)
        self.assertEqual(self.client.get(f'/api/dirty/{code}?since={state["version"] - 1}', headers=headers).status_code, 200)

    def test_reconnect_replaces_the_token(self):
        code, host, joined, _ = self.started()
        pid, old = joined['Ana']
        fresh = self.client.post(f'/api/dirty/{code}/players/{pid}/reconnect', headers=host).json
        self.assertEqual(self.client.get(f'/api/dirty/{code}', headers=old).status_code, 403)
        self.assertEqual(self.client.get(f'/api/dirty/{code}', headers={'X-Player-Token': fresh['token']}).json['me'], pid)

    def test_host_can_remove_from_lobby_only(self):
        code, host = self.create()
        pid, _ = self.join(code, 'Ana')
        self.assertEqual(self.client.delete(f'/api/dirty/{code}/players/{pid}', headers=host).status_code, 200)
        code, host, joined, _ = self.started()
        self.assertEqual(self.client.delete(f'/api/dirty/{code}/players/{joined["Ana"][0]}', headers=host).status_code, 400)

    def test_tokens_are_stored_hashed(self):
        code, host = self.create()
        _, player = self.join(code, 'Ana')
        stored = DirtyPlayer.query.one().token_hash
        self.assertNotEqual(stored, player['X-Player-Token'])
        self.assertNotEqual(DirtyGame.query.one().host_token_hash, host['X-Host-Token'])

    def test_settings_are_validated(self):
        for bad in ({'steal_limit': 0}, {'steal_limit': 6}, {'steal_limit': True}, {'final_round': 'da'},
                    {'robbed_limit': 0}, {'robbed_limit': 6}, {'robbed_limit': '2'}):
            self.assertEqual(self.client.post('/api/dirty', json=bad).status_code, 400, bad)

    def test_stats_count_only_finished_games_and_survive_cleanup(self):
        code, host, joined, state = self.started(players=('Ana', 'Bogdan', 'Cristi'))
        order = [p['id'] for p in state['players']]
        first, second, third = (self.headers_of(joined, pid) for pid in order)
        state = self.move(code, first, state['version'], kind='open').json
        state = self.move(code, second, state['version'], kind='steal', gift_id=state['gifts'][0]['id']).json
        state = self.move(code, first, state['version'], kind='open').json
        state = self.move(code, third, state['version'], kind='open').json
        state = self.move(code, first, state['version'], kind='keep').json
        self.assertEqual(state['status'], 'finished')
        self.started(players=('X', 'Y', 'Z'))  # în desfășurare: nu se numără
        self.create()  # în lobby: nu se numără

        def stats():
            return self.client.get('/api/stats').json['dirty']

        before = stats()
        self.assertEqual(before['total_games'], 1)
        self.assertEqual(before['total_players'], 3)
        self.assertEqual(before['avg_players_per_game'], 3)
        self.assertEqual(before['avg_steals_per_game'], 1)
        self.assertEqual(before['moves'], {'open': 3, 'steal': 1, 'final_swap': 0, 'keep': 1})
        self.assertEqual(before['most_stolen_gift'], 1)
        self.assertEqual(len(before['recent_games']), 1)

        # După ștergere rămân doar cifrele jocului terminat, fără porecle și fără cod.
        DirtyGame.query.update({'updated_at': utcnow() - timedelta(hours=49)})
        db.session.commit()
        self.assertEqual(purge_dirty_games(), 3)
        self.assertEqual(DirtyGameSummary.query.count(), 1)
        self.assertEqual(stats(), before)
        raw = self.client.get('/api/stats').get_data(as_text=True)
        for secret in ('Ana', 'Bogdan', 'Cristi', code):
            self.assertNotIn(secret, raw)

    def test_game_finished_by_newer_rules_is_closed(self):
        code, host, joined, state = self.started()
        for pid in [p['id'] for p in state['players']]:
            state = self.move(code, self.headers_of(joined, pid), state['version'], kind='open').json
        self.assertEqual(state['status'], 'playing')  # ultima șansă pentru primul
        # Ca după o schimbare de reguli: acum primul jucător e protejat.
        DirtyGame.query.filter_by(code=code).update({'robbed_limit': 0})
        db.session.commit()
        state = self.client.get(f'/api/dirty/{code}', headers=host).json
        self.assertEqual(state['status'], 'finished')
        self.assertIsNotNone(state['finished_at'])

    def test_cleanup(self):
        now = utcnow()
        finished_code, _, _, _ = self.started()
        fresh_code, _, _, _ = self.started(players=('X', 'Y', 'Z'))
        abandoned_code, _ = self.create()
        finished = DirtyGame.query.filter_by(code=finished_code).one()
        finished.status, finished.finished_at = 'finished', now - timedelta(hours=25)
        DirtyGame.query.filter_by(code=abandoned_code).one().updated_at = now - timedelta(hours=49)
        db.session.commit()

        self.assertEqual(purge_dirty_games(now), 2)
        self.assertEqual([g.code for g in DirtyGame.query.all()], [fresh_code])
        remaining = DirtyGame.query.one().id
        self.assertTrue(all(p.game_id == remaining for p in DirtyPlayer.query.all()))
        self.assertEqual(DirtyMove.query.filter(DirtyMove.game_id != remaining).count(), 0)




class SarmaleTests(unittest.TestCase):
    """Quantum Sarmale RNG: aceleași numere ca originalul în C++ și o ordine fără favoriți."""

    def test_matches_the_cpp_original(self):
        # Ieșirea programului C++ original pentru seed 12345.
        rng = QuantumSarmale(12345)
        self.assertEqual([rng.next() for _ in range(3)],
                         [16370181443761977178, 12570657563806011659, 18380231453228994330])

    def test_same_seed_same_order(self):
        a, b = list(range(10)), list(range(10))
        QuantumSarmale(7).shuffle(a)
        QuantumSarmale(7).shuffle(b)
        self.assertEqual(a, b)
        self.assertEqual(sorted(a), list(range(10)))

    def test_randbelow_stays_in_range(self):
        rng = QuantumSarmale(1)
        values = {rng.randbelow(3) for _ in range(500)}
        self.assertEqual(values, {0, 1, 2})
        self.assertTrue(all(1 <= rng.random(1, 6) <= 6 for _ in range(200)))

    def test_every_order_is_about_equally_likely(self):
        rng = QuantumSarmale(2026)
        counts = {}
        for _ in range(60000):
            order = [1, 2, 3]
            rng.shuffle(order)
            counts[tuple(order)] = counts.get(tuple(order), 0) + 1
        self.assertEqual(len(counts), 6)
        for count in counts.values():
            self.assertAlmostEqual(count, 10000, delta=500)

if __name__ == '__main__':
    unittest.main()
