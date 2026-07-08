"""
Game Service -- Blackjack rounds with Basic Strategy feedback and a
running Hi-Lo count.

Depends on:
  - Auth Service (port 8001) for token verification (public key only)
  - Stats Service (port 8003) to report finished-round results

Run with:
    uvicorn main:app --reload --port 8002
"""
import httpx
from fastapi import Depends, FastAPI, HTTPException

from auth_client import get_current_user
from cards import hand_value
from engine import Session
from models import ActionRequest, RoundState

app = FastAPI(title="Game Service")

STATS_SERVICE_URL = "http://127.0.0.1:8003"

# One shoe/session per logged-in user, kept in memory for the process
# lifetime. Simplification vs. a real multi-table casino system, but
# matches the "one player practicing" scope of this trainer.
_sessions: dict[str, Session] = {}


def _get_session(username: str) -> Session:
    if username not in _sessions:
        _sessions[username] = Session()
    return _sessions[username]


def _to_round_state(session: Session, decision_note=None) -> RoundState:
    round_ = session.current_round
    dealer_total = None
    dealer_cards_display = [str(round_.dealer_cards[0]), "??"]
    if round_.finished:
        dealer_total, _ = hand_value(round_.dealer_cards)
        dealer_cards_display = [str(c) for c in round_.dealer_cards]

    player_total, _ = hand_value(round_.player_cards)

    return RoundState(
        round_id=round_.id,
        player_cards=[str(c) for c in round_.player_cards],
        player_total=player_total,
        dealer_cards=dealer_cards_display,
        dealer_total=dealer_total,
        finished=round_.finished,
        result=round_.result,
        last_decision_correct=decision_note.correct if decision_note else None,
        last_decision_optimal=decision_note.action_optimal if decision_note else None,
        running_count=session.running_count,
        true_count=session.true_count,
    )


@app.post("/rounds", response_model=RoundState)
def start_round(username: str = Depends(get_current_user)):
    session = _get_session(username)
    session.start_round()
    state = _to_round_state(session)
    if state.finished:
        _report_result(username, state)
    return state


@app.post("/rounds/action", response_model=RoundState)
def take_action(req: ActionRequest, username: str = Depends(get_current_user)):
    session = _get_session(username)
    if session.current_round is None:
        raise HTTPException(status_code=400, detail="No active round -- start one first")
    if req.action not in ("hit", "stand"):
        raise HTTPException(status_code=422, detail="action must be 'hit' or 'stand'")

    round_ = session.player_action(req.action)
    last_decision = round_.decisions[-1] if round_.decisions else None
    state = _to_round_state(session, decision_note=last_decision)
    if state.finished:
        _report_result(username, state)
    return state


def _report_result(username: str, state: RoundState):
    """Best-effort: a round result should be recorded even if Stats Service is down."""
    try:
        httpx.post(
            f"{STATS_SERVICE_URL}/results",
            json={
                "username": username,
                "result": state.result,
                "player_total": state.player_total,
                "dealer_total": state.dealer_total,
                "true_count": state.true_count,
            },
            timeout=2.0,
        )
    except httpx.HTTPError:
        pass


@app.get("/health")
def health():
    return {"status": "ok", "service": "game-service"}
