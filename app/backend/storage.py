"""
Simple JSON-file storage layer.

Two files under data/:
  - transactions.json  -> list of Transaction dicts
  - budgets.json        -> list of Budget dicts

This keeps persistence dead simple (no DB setup) while still being a
real, swappable storage layer -- the rest of the app only talks to
the functions below, so replacing this with a database later would
not require touching any route code.
"""
import json
import uuid
from pathlib import Path
from typing import List

DATA_DIR = Path(__file__).parent / "data"
TRANSACTIONS_FILE = DATA_DIR / "transactions.json"
BUDGETS_FILE = DATA_DIR / "budgets.json"


def _ensure_files():
    DATA_DIR.mkdir(exist_ok=True)
    if not TRANSACTIONS_FILE.exists():
        TRANSACTIONS_FILE.write_text("[]")
    if not BUDGETS_FILE.exists():
        BUDGETS_FILE.write_text("[]")


def _read(path: Path) -> List[dict]:
    _ensure_files()
    return json.loads(path.read_text())


def _write(path: Path, data: List[dict]):
    _ensure_files()
    path.write_text(json.dumps(data, indent=2, default=str))


# ---- Transactions ----

def list_transactions() -> List[dict]:
    return _read(TRANSACTIONS_FILE)


def add_transaction(txn: dict) -> dict:
    txn = dict(txn)
    txn["id"] = str(uuid.uuid4())
    data = _read(TRANSACTIONS_FILE)
    data.append(txn)
    _write(TRANSACTIONS_FILE, data)
    return txn


def delete_transaction(txn_id: str) -> bool:
    data = _read(TRANSACTIONS_FILE)
    new_data = [t for t in data if t["id"] != txn_id]
    if len(new_data) == len(data):
        return False
    _write(TRANSACTIONS_FILE, new_data)
    return True


# ---- Budgets ----

def list_budgets() -> List[dict]:
    return _read(BUDGETS_FILE)


def upsert_budget(budget: dict) -> dict:
    data = _read(BUDGETS_FILE)
    existing = next((b for b in data if b["category"] == budget["category"]), None)
    if existing:
        existing["monthly_limit"] = budget["monthly_limit"]
        _write(BUDGETS_FILE, data)
        return existing
    budget = dict(budget)
    budget["id"] = str(uuid.uuid4())
    data.append(budget)
    _write(BUDGETS_FILE, data)
    return budget
