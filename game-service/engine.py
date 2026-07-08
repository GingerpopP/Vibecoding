"""
Round and session engine.

A Session holds one shoe (6 decks) and the running Hi-Lo count for as
long as that shoe lasts. A Round is one hand within that session:
deal, player decisions (checked against Basic Strategy as they
happen), dealer plays out per standard rules (hit until 17+, stands
on soft 17), and a result is computed.
"""
import uuid
from dataclasses import dataclass, field

from cards import Card, new_shoe, hand_value, is_blackjack
import strategy

# Reshuffle when shoe gets low -- standard practice, avoids predictable
# end-of-shoe patterns and keeps hands statistically consistent.
RESHUFFLE_THRESHOLD = 20


@dataclass
class DecisionLog:
    player_total: int
    dealer_upcard: str
    action_taken: str
    action_optimal: str
    correct: bool


@dataclass
class Round:
    id: str
    player_cards: list = field(default_factory=list)
    dealer_cards: list = field(default_factory=list)
    decisions: list = field(default_factory=list)
    finished: bool = False
    result: str = None  # "win", "lose", "push", "blackjack"


class Session:
    """One player's active shoe + running count. Kept in memory per session_id."""

    def __init__(self):
        self.id = str(uuid.uuid4())
        self.shoe: list[Card] = new_shoe()
        self.running_count = 0
        self.cards_seen = 0
        self.current_round: Round | None = None

    def _draw(self) -> Card:
        if len(self.shoe) < RESHUFFLE_THRESHOLD:
            self.shoe = new_shoe()
            self.running_count = 0
            self.cards_seen = 0
        card = self.shoe.pop()
        self.running_count += card.count_value
        self.cards_seen += 1
        return card

    @property
    def true_count(self) -> float:
        """Running count adjusted for remaining deck depth -- the number
        that actually matters for betting/deviation decisions, since a
        +4 running count means very different things with 5 decks left
        vs half a deck left."""
        decks_remaining = max(len(self.shoe) / 52, 0.5)
        return round(self.running_count / decks_remaining, 1)

    def start_round(self) -> Round:
        round_ = Round(id=str(uuid.uuid4()))
        round_.player_cards = [self._draw(), self._draw()]
        round_.dealer_cards = [self._draw(), self._draw()]
        self.current_round = round_

        if is_blackjack(round_.player_cards):
            round_.finished = True
            round_.result = "blackjack" if not is_blackjack(round_.dealer_cards) else "push"
        return round_

    def player_action(self, action: str) -> Round:
        """action: 'hit' or 'stand'. Logs whether it matched Basic Strategy
        before applying it, then advances the round."""
        round_ = self.current_round
        if round_ is None or round_.finished:
            raise ValueError("No active round")

        dealer_upcard = round_.dealer_cards[0]
        optimal = strategy.optimal_action(round_.player_cards, dealer_upcard)
        # Collapse the 6 strategy codes down to Hit/Stand, since this
        # simplified engine only offers those two player actions (no
        # double/split). D and P/PH fall back to their "if not allowed"
        # counterpart, which for a no-double/no-split table is always Hit;
        # DS and S both mean Stand.
        OPTIMAL_TO_SIMPLE = {"H": "hit", "S": "stand", "D": "hit", "DS": "stand", "P": "hit", "PH": "hit"}
        optimal_simplified = OPTIMAL_TO_SIMPLE[optimal]

        player_total, _ = hand_value(round_.player_cards)
        round_.decisions.append(DecisionLog(
            player_total=player_total,
            dealer_upcard=str(dealer_upcard),
            action_taken=action,
            action_optimal=strategy.explain(optimal),
            correct=(action == optimal_simplified),
        ))

        if action == "hit":
            round_.player_cards.append(self._draw())
            total, _ = hand_value(round_.player_cards)
            if total > 21:
                round_.finished = True
                round_.result = "lose"
        elif action == "stand":
            self._play_dealer(round_)
        else:
            raise ValueError(f"Unknown action: {action}")

        return round_

    def _play_dealer(self, round_: Round):
        while True:
            total, soft = hand_value(round_.dealer_cards)
            if total > 21:
                round_.result = "win"
                break
            if total >= 17:
                # Dealer stands on soft 17 (S17 rule -- most common, matches
                # the Basic Strategy table used above).
                break
            round_.dealer_cards.append(self._draw())
        else:
            pass

        if round_.result is None:
            player_total, _ = hand_value(round_.player_cards)
            dealer_total, _ = hand_value(round_.dealer_cards)
            if dealer_total > 21 or player_total > dealer_total:
                round_.result = "win"
            elif player_total < dealer_total:
                round_.result = "lose"
            else:
                round_.result = "push"
        round_.finished = True
