"""
Card deck, Hi-Lo counting, and hand-value logic.

Hi-Lo count values (standard system):
    2-6   -> +1
    7-9   ->  0
    10-A  -> -1
"""
import random
from dataclasses import dataclass, field

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["♠", "♥", "♦", "♣"]

HI_LO_VALUES = {
    "2": 1, "3": 1, "4": 1, "5": 1, "6": 1,
    "7": 0, "8": 0, "9": 0,
    "10": -1, "J": -1, "Q": -1, "K": -1, "A": -1,
}


@dataclass
class Card:
    rank: str
    suit: str

    def __str__(self):
        return f"{self.rank}{self.suit}"

    @property
    def value(self) -> int:
        if self.rank in ("J", "Q", "K"):
            return 10
        if self.rank == "A":
            return 11  # soft value; hand_value() adjusts for busts
        return int(self.rank)

    @property
    def count_value(self) -> int:
        return HI_LO_VALUES[self.rank]


def new_shoe(num_decks: int = 6) -> list[Card]:
    """A shoe of `num_decks` standard decks, shuffled."""
    shoe = [Card(rank, suit) for _ in range(num_decks) for suit in SUITS for rank in RANKS]
    random.shuffle(shoe)
    return shoe


def hand_value(cards: list[Card]) -> tuple[int, bool]:
    """Returns (best total, is_soft). Soft = contains an Ace counted as 11."""
    total = sum(c.value for c in cards)
    aces = sum(1 for c in cards if c.rank == "A")
    is_soft = aces > 0
    while total > 21 and aces > 0:
        total -= 10  # demote an Ace from 11 to 1
        aces -= 1
        is_soft = aces > 0
    return total, is_soft


def is_blackjack(cards: list[Card]) -> bool:
    return len(cards) == 2 and hand_value(cards)[0] == 21
