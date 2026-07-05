# 03 — API-Endpunkte

| Methode | Pfad | Zweck |
|---|---|---|
| GET | `/api/transactions` | Alle Transaktionen |
| POST | `/api/transactions` | Neue Transaktion anlegen |
| DELETE | `/api/transactions/{id}` | Transaktion löschen |
| GET | `/api/budgets` | Alle Budgets |
| POST | `/api/budgets` | Budget anlegen/aktualisieren |
| GET | `/api/summary` | Dashboard-Aggregation (Kontostand, Ausgaben nach Kategorie diesen Monat, letzte 5 Transaktionen) |
| GET | `/api/reports` | Ausgaben nach Kategorie (gesamt) + nach Monat, für die Charts |

## Getestet mit curl

```bash
curl -X POST http://127.0.0.1:8000/api/transactions -H "Content-Type: application/json" \
  -d '{"amount": 84.20, "type": "expense", "category": "Groceries", "merchant": "Whole Foods", "note": null, "txn_date": "2026-07-01"}'
```

→ Antwort enthält generierte `id`, alle Felder korrekt übernommen.

```bash
curl http://127.0.0.1:8000/api/summary
```

→ `balance` korrekt berechnet (Einnahmen − Ausgaben), `spend_by_category` korrekt nur für den aktuellen Monat gefiltert.

## Designentscheidung: `/api/summary` vs. `/api/reports`

Zwei getrennte Endpunkte statt einem großen: `/summary` ist auf den aktuellen Monat für's Dashboard fokussiert (schnell, wenig Daten), `/reports` liefert die volle Historie für die Auswertungs-Charts. Trennung hält beide Antworten klein und die Logik pro Endpunkt einfach nachvollziehbar.
