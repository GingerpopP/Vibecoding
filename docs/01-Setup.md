# 01 — Setup

## Stack-Entscheidung

- **Backend**: Python + FastAPI (schnell aufzusetzen, automatische OpenAPI-Docs, typsichere Requests via Pydantic)
- **Frontend**: reines HTML/CSS/JS (kein Build-Step nötig, direkt verständlich)
- **Speicherung**: JSON-Dateien statt Datenbank (kein DB-Setup nötig, für den Projektumfang ausreichend, Storage-Layer ist trotzdem austauschbar)

## Projektstruktur

```
app/
├── backend/
│   ├── main.py        # FastAPI-App, alle Endpunkte
│   ├── models.py       # Pydantic-Modelle (Transaction, Budget)
│   ├── storage.py      # JSON-Persistenzschicht
│   └── data/            # wird zur Laufzeit erzeugt (transactions.json, budgets.json)
└── frontend/
    ├── index.html      # 5 Screens als ein-/ausblendbare Sections
    ├── style.css        # Lumina-Fintech-Look (dunkles Theme, passend zu Stitch-Mockups)
    └── app.js            # API-Calls + Rendering-Logik
```

## Setup & Start

```bash
cd app/backend
pip install fastapi uvicorn pydantic
uvicorn main:app --reload --port 8000
```

Dann im Browser: `http://127.0.0.1:8000` — FastAPI liefert das Frontend direkt mit aus (`StaticFiles`-Mount), kein separater Dev-Server nötig.

## Warum dieser Aufbau?

- **Ein Server für Frontend + API** vermeidet CORS-Konfigurationsaufwand während der Abgabe/Bewertung.
- **JSON-Storage ist ein eigenes Modul** (`storage.py`), sodass eine spätere Umstellung auf eine echte Datenbank nur diese eine Datei betreffen würde — der Rest der App bleibt unverändert.
