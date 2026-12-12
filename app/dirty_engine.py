"""Regulile Dirty Santa, fără bază de date.

Starea jocului nu se salvează: se recalculează mereu din ordinea jucătorilor și
lista de mutări. Așa, undo înseamnă doar „șterge ultima mutare”, iar starea nu
poate rămâne pe jumătate modificată.

Mutările:
- open:       jucătorul de la rând desface un cadou nou (cadoul primește un număr);
- steal:      jucătorul de la rând fură un cadou deja desfăcut; păgubitul e următorul la rând.

Când toată lumea are un cadou, jocul s-a terminat (nu mai există o „ultimă șansă”).

Un cadou e identificat prin `seq`-ul mutării `open` care l-a desfăcut.

Restricții la furt:
- cadoul se blochează după `steal_limit` furturi;
- cine a fost furat de `robbed_limit` ori e protejat: nu se mai fură de la el;
- păgubitul nu poate lua înapoi imediat cadoul care tocmai i-a fost luat. Dacă
  e furat din nou mai târziu, poate lua orice cadou, inclusiv pe acela.
Jocul se termină sigur: fiecare furt apropie un cadou de blocare.
"""
from dataclasses import dataclass, field

MIN_STEAL_LIMIT = 1
MAX_STEAL_LIMIT = 5
DEFAULT_STEAL_LIMIT = 3
MIN_ROBBED_LIMIT = 1
MAX_ROBBED_LIMIT = 5
DEFAULT_ROBBED_LIMIT = 3

# De ce nu poate fi luat un cadou de jucătorul de la rând (None = se poate).
BLOCK_OWN = 'own'
BLOCK_LOCKED = 'locked'            # cadoul a atins limita de furturi
BLOCK_PROTECTED = 'protected'      # cine îl are a fost furat de prea multe ori
BLOCK_STEAL_BACK = 'steal_back'    # tocmai i-a fost luat jucătorului de la rând

PHASE_MAIN = 'main'
PHASE_DONE = 'done'

# Mutări din jocurile pornite înainte să fie scoasă ultima șansă; la reluare sunt ignorate.
LEGACY_KINDS = ('final_swap', 'keep')


class RuleError(ValueError):
    """Mutare care nu respectă regulile. `key` e cheia mesajului din app/i18n.py."""

    def __init__(self, key):
        super().__init__(key)
        self.key = key


@dataclass
class Move:
    seq: int
    kind: str
    actor_id: int
    target_seq: int | None = None


@dataclass
class Gift:
    id: int
    number: int  # al câtelea cadou desfăcut (1, 2, 3…): așa îl recunosc oamenii din cameră
    opened_by: int
    holder_id: int
    steals: int = 0


@dataclass
class GameState:
    order: list[int]
    steal_limit: int
    robbed_limit: int | None = None  # None: jocuri vechi, fără limită per persoană
    gifts: dict[int, Gift] = field(default_factory=dict)
    holder: dict[int, int] = field(default_factory=dict)  # jucător -> cadou
    current: int | None = None
    phase: str = PHASE_MAIN
    next_index: int = 1  # următorul jucător din ordine care n-a avut încă rândul
    just_lost: int | None = None  # cadoul tocmai furat de la jucătorul de la rând
    # Pentru istoric și premii.
    victims: dict[int, int] = field(default_factory=dict)  # seq furt -> păgubit
    steals_by: dict[int, int] = field(default_factory=dict)
    robbed: dict[int, int] = field(default_factory=dict)

    @property
    def finished(self):
        return self.phase == PHASE_DONE

    @property
    def opened_count(self):
        return len(self.gifts)

    @property
    def unopened_count(self):
        return len(self.order) - len(self.gifts)

    def is_locked(self, gift):
        return gift.steals >= self.steal_limit

    def is_protected(self, player_id):
        return self.robbed_limit is not None and self.robbed.get(player_id, 0) >= self.robbed_limit

    def block_reason(self, gift_id):
        """De ce nu poate lua jucătorul de la rând cadoul; None dacă îl poate lua."""
        gift = self.gifts.get(gift_id)
        if gift is None or self.current is None or self.phase == PHASE_DONE:
            return BLOCK_LOCKED
        if gift.holder_id == self.current:
            return BLOCK_OWN
        if self.is_locked(gift):
            return BLOCK_LOCKED
        if self.is_protected(gift.holder_id):
            return BLOCK_PROTECTED
        if gift_id == self.just_lost:
            return BLOCK_STEAL_BACK
        return None

    def can_steal(self, gift_id):
        """Dacă jucătorul de la rând poate fura cadoul."""
        return self.block_reason(gift_id) is None

    def stealable_ids(self):
        return [gid for gid in self.gifts if self.can_steal(gid)]


def _advance_after_open(state):
    state.just_lost = None
    if state.next_index < len(state.order):
        state.current = state.order[state.next_index]
        state.next_index += 1
        return
    # Toată lumea are un cadou: gata.
    state.phase = PHASE_DONE
    state.current = None


def _take(state, gift_id, taker):
    """Mută cadoul la `taker` și întoarce fostul deținător."""
    gift = state.gifts[gift_id]
    victim = gift.holder_id
    gift.holder_id = taker
    gift.steals += 1
    state.holder[taker] = gift_id
    state.steals_by[taker] = state.steals_by.get(taker, 0) + 1
    state.robbed[victim] = state.robbed.get(victim, 0) + 1
    return victim


def apply_move(state, move):
    """Aplică o mutare pe stare sau aruncă RuleError. Nu modifică starea dacă mutarea e refuzată."""
    if state.finished or state.current is None:
        raise RuleError('dirty_game_over')
    if move.actor_id != state.current:
        raise RuleError('dirty_not_your_turn')

    if move.kind == 'open':
        if state.phase != PHASE_MAIN or state.unopened_count <= 0:
            raise RuleError('dirty_invalid_move')
        number = len(state.gifts) + 1
        state.gifts[move.seq] = Gift(id=move.seq, number=number, opened_by=move.actor_id, holder_id=move.actor_id)
        state.holder[move.actor_id] = move.seq
        _advance_after_open(state)
        return

    if move.kind == 'steal':
        if state.phase != PHASE_MAIN:
            raise RuleError('dirty_invalid_move')
        gift = state.gifts.get(move.target_seq)
        if gift is None:
            raise RuleError('dirty_gift_not_found')
        reason = state.block_reason(gift.id)
        if reason == BLOCK_OWN:
            raise RuleError('dirty_invalid_move')
        if reason == BLOCK_PROTECTED:
            raise RuleError('dirty_player_protected')
        if reason == BLOCK_STEAL_BACK:
            raise RuleError('dirty_no_steal_back')
        if reason is not None:
            raise RuleError('dirty_gift_locked')
        victim = _take(state, gift.id, state.current)
        del state.holder[victim]
        state.victims[move.seq] = victim
        state.current = victim
        state.just_lost = gift.id
        return

    raise RuleError('dirty_invalid_move')


def replay(order, moves, steal_limit=DEFAULT_STEAL_LIMIT, robbed_limit=None):
    """Starea după toate mutările salvate. Mutările salvate au trecut deja de validare."""
    state = GameState(order=list(order), steal_limit=steal_limit, robbed_limit=robbed_limit)
    state.current = state.order[0] if state.order else None
    for move in moves:
        if move.kind not in LEGACY_KINDS:
            apply_move(state, move)
    return state


def awards(state):
    """Premiile de la final: id-urile câștigătorilor (sau None dacă nimeni nu le merită)."""
    def top(counts):
        if not counts:
            return None
        best = max(counts.values())
        if best <= 0:
            return None
        return sorted(pid for pid, count in counts.items() if count == best)

    gift_steals = {gid: g.steals for gid, g in state.gifts.items()}
    return {
        'biggest_thief': top(state.steals_by),
        'most_wanted_gift': top(gift_steals),
        'unlucky': top(state.robbed),
    }
