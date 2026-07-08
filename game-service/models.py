"""Pydantic models for the Game Service API."""
from typing import Optional
from pydantic import BaseModel


class CardOut(BaseModel):
    rank: str
    suit: str

    def __str__(self):
        return f"{self.rank}{self.suit}"


class RoundState(BaseModel):
    round_id: str
    player_cards: list[str]
    player_total: int
    dealer_cards: list[str]  # only upcard visible if round not finished
    dealer_total: Optional[int] = None  # hidden until round finishes
    finished: bool
    result: Optional[str] = None
    last_decision_correct: Optional[bool] = None
    last_decision_optimal: Optional[str] = None
    running_count: int
    true_count: float


class ActionRequest(BaseModel):
    action: str  # "hit" or "stand"
