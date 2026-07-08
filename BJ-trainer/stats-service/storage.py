"""JSON-file storage for round results, per user."""
import json
from pathlib import Path
from typing import List

DATA_DIR = Path(__file__).parent / "data"
RESULTS_FILE = DATA_DIR / "results.json"


def _ensure_file():
    DATA_DIR.mkdir(exist_ok=True)
    if not RESULTS_FILE.exists():
        RESULTS_FILE.write_text("[]")


def _read() -> List[dict]:
    _ensure_file()
    return json.loads(RESULTS_FILE.read_text())


def _write(data: List[dict]):
    _ensure_file()
    RESULTS_FILE.write_text(json.dumps(data, indent=2))


def add_result(record: dict):
    data = _read()
    data.append(record)
    _write(data)


def results_for(username: str) -> List[dict]:
    return [r for r in _read() if r["username"] == username]
