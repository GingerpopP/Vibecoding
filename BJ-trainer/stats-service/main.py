"""
Stats Service -- records round results and aggregates them per user.

Run with:
    uvicorn main:app --reload --port 8003
"""
from fastapi import FastAPI, HTTPException

import storage
from models import ResultIn, StatsSummary

app = FastAPI(title="Stats Service")


@app.post("/results", status_code=201)
def record_result(result: ResultIn):
    storage.add_result(result.model_dump())
    return {"recorded": True}


@app.get("/stats/{username}", response_model=StatsSummary)
def get_stats(username: str):
    records = storage.results_for(username)
    if not records:
        raise HTTPException(status_code=404, detail="No results recorded for this user yet")

    wins = sum(1 for r in records if r["result"] == "win")
    losses = sum(1 for r in records if r["result"] == "lose")
    pushes = sum(1 for r in records if r["result"] == "push")
    blackjacks = sum(1 for r in records if r["result"] == "blackjack")
    total = len(records)
    # Blackjacks count as wins for win-rate purposes.
    win_rate = round((wins + blackjacks) / total * 100, 1) if total else 0.0

    return StatsSummary(
        username=username,
        rounds_played=total,
        wins=wins,
        losses=losses,
        pushes=pushes,
        blackjacks=blackjacks,
        win_rate=win_rate,
    )


@app.get("/health")
def health():
    return {"status": "ok", "service": "stats-service"}
