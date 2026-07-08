"""
Basic Strategy lookup (standard 4-8 deck, dealer stands on soft 17,
double after split allowed -- the most common casino ruleset, and
what most published strategy charts assume).

Three tables: hard totals, soft totals (hand contains a usable Ace),
and pairs (for split decisions). Each maps (player_total_or_pair,
dealer_upcard) -> action.

Actions: H (hit), S (stand), D (double if allowed else hit),
DS (double if allowed else stand), P (split), PH (split if double
after split allowed, else hit).

This table is the well-known, published Basic Strategy chart --
not something invented here. Encoding a standard reference table
in code, so the trainer has something authoritative to check the
player's decision against.
"""
from cards import Card, hand_value

DEALER_UPCARDS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "A"]

# Hard totals: rows are player total (5-17, 18-21 always Stand), columns dealer upcard
HARD_TOTALS = {
    5:  {"2": "H", "3": "H", "4": "H", "5": "H", "6": "H", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    6:  {"2": "H", "3": "H", "4": "H", "5": "H", "6": "H", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    7:  {"2": "H", "3": "H", "4": "H", "5": "H", "6": "H", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    8:  {"2": "H", "3": "H", "4": "H", "5": "H", "6": "H", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    9:  {"2": "H", "3": "D", "4": "D", "5": "D", "6": "D", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    10: {"2": "D", "3": "D", "4": "D", "5": "D", "6": "D", "7": "D", "8": "D", "9": "D", "10": "H", "A": "H"},
    11: {"2": "D", "3": "D", "4": "D", "5": "D", "6": "D", "7": "D", "8": "D", "9": "D", "10": "D", "A": "H"},
    12: {"2": "H", "3": "H", "4": "S", "5": "S", "6": "S", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    13: {"2": "S", "3": "S", "4": "S", "5": "S", "6": "S", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    14: {"2": "S", "3": "S", "4": "S", "5": "S", "6": "S", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    15: {"2": "S", "3": "S", "4": "S", "5": "S", "6": "S", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    16: {"2": "S", "3": "S", "4": "S", "5": "S", "6": "S", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
}

# Soft totals: player total includes a usable Ace (e.g. Soft 18 = A+7)
SOFT_TOTALS = {
    13: {"2": "H", "3": "H", "4": "H", "5": "D", "6": "D", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},  # A,2
    14: {"2": "H", "3": "H", "4": "H", "5": "D", "6": "D", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},  # A,3
    15: {"2": "H", "3": "H", "4": "D", "5": "D", "6": "D", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},  # A,4
    16: {"2": "H", "3": "H", "4": "D", "5": "D", "6": "D", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},  # A,5
    17: {"2": "H", "3": "D", "4": "D", "5": "D", "6": "D", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},  # A,6
    18: {"2": "S", "3": "DS", "4": "DS", "5": "DS", "6": "DS", "7": "S", "8": "S", "9": "H", "10": "H", "A": "H"},  # A,7
    19: {"2": "S", "3": "S", "4": "S", "5": "S", "6": "DS", "7": "S", "8": "S", "9": "S", "10": "S", "A": "S"},  # A,8
}

# Pairs: player has two cards of the same rank
PAIRS = {
    "2": {"2": "PH", "3": "P", "4": "P", "5": "P", "6": "P", "7": "P", "8": "H", "9": "H", "10": "H", "A": "H"},
    "3": {"2": "PH", "3": "P", "4": "P", "5": "P", "6": "P", "7": "P", "8": "H", "9": "H", "10": "H", "A": "H"},
    "4": {"2": "H", "3": "H", "4": "H", "5": "PH", "6": "PH", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    "5": {"2": "D", "3": "D", "4": "D", "5": "D", "6": "D", "7": "D", "8": "D", "9": "D", "10": "H", "A": "H"},
    "6": {"2": "PH", "3": "P", "4": "P", "5": "P", "6": "P", "7": "H", "8": "H", "9": "H", "10": "H", "A": "H"},
    "7": {"2": "P", "3": "P", "4": "P", "5": "P", "6": "P", "7": "P", "8": "H", "9": "H", "10": "H", "A": "H"},
    "8": {"2": "P", "3": "P", "4": "P", "5": "P", "6": "P", "7": "P", "8": "P", "9": "P", "10": "P", "A": "P"},
    "9": {"2": "P", "3": "P", "4": "P", "5": "P", "6": "P", "7": "S", "8": "P", "9": "P", "10": "S", "A": "S"},
    "10": {"2": "S", "3": "S", "4": "S", "5": "S", "6": "S", "7": "S", "8": "S", "9": "S", "10": "S", "A": "S"},
    "A": {"2": "P", "3": "P", "4": "P", "5": "P", "6": "P", "7": "P", "8": "P", "9": "P", "10": "P", "A": "P"},
}

ACTION_NAMES = {
    "H": "Hit", "S": "Stand", "D": "Double (sonst Hit)",
    "DS": "Double (sonst Stand)", "P": "Split", "PH": "Split (sonst Hit)",
}


def optimal_action(player_cards: list[Card], dealer_upcard: Card) -> str:
    """Returns the raw action code (H/S/D/DS/P/PH) for this situation."""
    upcard = dealer_upcard.rank if dealer_upcard.rank != "A" else "A"
    dealer_key = "10" if dealer_upcard.rank in ("J", "Q", "K") else upcard

    # Pair check first (only meaningful with exactly 2 cards)
    if len(player_cards) == 2 and player_cards[0].rank == player_cards[1].rank:
        rank = player_cards[0].rank
        pair_rank = "10" if rank in ("J", "Q", "K") else rank
        if pair_rank in PAIRS:
            return PAIRS[pair_rank][dealer_key]

    total, is_soft = hand_value(player_cards)

    if is_soft and total in SOFT_TOTALS:
        return SOFT_TOTALS[total][dealer_key]

    if total >= 17:
        return "S"
    if total <= 8:
        return "H"
    return HARD_TOTALS[total][dealer_key]


def explain(action_code: str) -> str:
    return ACTION_NAMES.get(action_code, action_code)
