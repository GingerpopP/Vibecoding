"""Pydantic models for the Stats Service."""
from typing import Optional
from pydantic import BaseModel


class ResultIn(BaseModel):
    username: str
    result: str  # win / lose / push / blackjack
    player_total: int
    dealer_total: Optional[int] = None
    true_count: float


class StatsSummary(BaseModel):
    username: str
    rounds_played: int
    wins: int
    losses: int
    pushes: int
    blackjacks: int
    win_rate: float
