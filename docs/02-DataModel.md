# 02 — Datenmodell & Storage

## Modelle (`models.py`)

- **Transaction**: `amount`, `type` (expense/income), `category`, `merchant`, `note`, `txn_date`, `id`
- **Budget**: `category`, `monthly_limit`, `id`

`amount` ist immer positiv; ob es sich um Ausgabe oder Einnahme handelt, steckt im `type`-Feld — vermeidet Vorzeichenfehler in der Berechnung.

Kategorien sind als `Enum` definiert (Groceries, Rent, Transport, Entertainment, Health, Salary, Other), damit keine Tippfehler in der Kategorie-Zuordnung entstehen können.

## Storage (`storage.py`)

Zwei JSON-Dateien unter `app/backend/data/`:
- `transactions.json`
- `budgets.json`

Funktionen: `list_transactions()`, `add_transaction()`, `delete_transaction()`, `list_budgets()`, `upsert_budget()`.

Jede Funktion liest die komplette Datei, verändert sie im Speicher und schreibt sie zurück — für den Datenumfang eines persönlichen Finance-Trackers völlig ausreichend performant.

## Test durchgeführt

```python
t = storage.add_transaction({...})
storage.list_transactions()
b = storage.upsert_budget({...})
```

→ Transaktion und Budget wurden korrekt gespeichert und mit generierter `id` zurückgegeben.
