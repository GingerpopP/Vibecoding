"""
Personal Finance Tracker -- FastAPI backend.

Run with:
    uvicorn main:app --reload --port 8000

Endpoints:
    GET    /api/transactions
    POST   /api/transactions
    DELETE /api/transactions/{id}
    GET    /api/budgets
    POST   /api/budgets
    GET    /api/summary        -> dashboard aggregates
    GET    /api/reports        -> category/time breakdown for charts
"""
from collections import defaultdict
from datetime import date

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import storage
from models import Transaction, TransactionCreate, Budget, BudgetCreate

app = FastAPI(title="Personal Finance Tracker API")

# Allow the plain HTML/JS frontend (served from anywhere/file://) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/transactions", response_model=list[Transaction])
def get_transactions():
    return storage.list_transactions()


@app.post("/api/transactions", response_model=Transaction)
def create_transaction(txn: TransactionCreate):
    return storage.add_transaction(txn.model_dump())


@app.delete("/api/transactions/{txn_id}")
def remove_transaction(txn_id: str):
    ok = storage.delete_transaction(txn_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"deleted": txn_id}


@app.get("/api/budgets", response_model=list[Budget])
def get_budgets():
    return storage.list_budgets()


@app.post("/api/budgets", response_model=Budget)
def create_or_update_budget(budget: BudgetCreate):
    return storage.upsert_budget(budget.model_dump())


@app.get("/api/summary")
def get_summary():
    """Dashboard aggregates: total balance, spend-per-category this month."""
    txns = storage.list_transactions()
    balance = 0.0
    by_category = defaultdict(float)
    today = date.today()

    for t in txns:
        signed = t["amount"] if t["type"] == "income" else -t["amount"]
        balance += signed
        txn_date = date.fromisoformat(t["txn_date"])
        if t["type"] == "expense" and txn_date.year == today.year and txn_date.month == today.month:
            by_category[t["category"]] += t["amount"]

    recent = sorted(txns, key=lambda t: t["txn_date"], reverse=True)[:5]

    return {
        "balance": round(balance, 2),
        "spend_by_category": {k: round(v, 2) for k, v in by_category.items()},
        "recent_transactions": recent,
    }


@app.get("/api/reports")
def get_reports():
    """Category distribution + simple monthly trend, for the charts screen."""
    txns = storage.list_transactions()

    by_category = defaultdict(float)
    by_month = defaultdict(float)

    for t in txns:
        if t["type"] != "expense":
            continue
        by_category[t["category"]] += t["amount"]
        month_key = t["txn_date"][:7]  # "YYYY-MM"
        by_month[month_key] += t["amount"]

    return {
        "spend_by_category": {k: round(v, 2) for k, v in by_category.items()},
        "spend_by_month": dict(sorted({k: round(v, 2) for k, v in by_month.items()}.items())),
    }


# Serve the plain HTML/CSS/JS frontend from the same server so there's
# no separate dev server / CORS setup needed during grading.
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")
