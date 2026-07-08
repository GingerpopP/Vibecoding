# 03 — Stats Service

## Endpunkte

| Methode | Pfad | Zweck |
|---|---|---|
| POST | `/results` | Wird vom Game Service nach jeder beendeten Runde aufgerufen |
| GET | `/stats/{username}` | Aggregierte Statistik: Runden gespielt, Siege/Niederlagen/Pushes/Blackjacks, Win-Rate |
| GET | `/health` | Health-Check |

## Speicherung

JSON-Datei (`data/results.json`), ein Eintrag pro beendeter Runde mit Ergebnis, Spieler-/Dealer-Summe und dem True Count zum Rundenende. Bewusst persistent (anders als die In-Memory-Sessions im Game Service) — Fortschritt über die Zeit ist der Sinn dieses Services.

## Aggregation

Blackjacks zählen als Siege für die Win-Rate-Berechnung. `GET /stats/{username}` gibt `404` zurück, wenn noch keine Ergebnisse für den User vorliegen (kein leeres/irreführendes 0%-Ergebnis).

## End-to-End über alle drei Services getestet

```bash
# 5 Runden gespielt (jeweils bis zum Rundenende durchgespielt)
Round 1: lose  Round 2: lose  Round 3: win  Round 4: lose  Round 5: win

curl :8003/stats/milan
# → {"rounds_played": 5, "wins": 2, "losses": 3, "pushes": 0,
#    "blackjacks": 0, "win_rate": 40.0}

cat stats-service/data/results.json
# → 5 Einzeleinträge, stimmen mit der Aggregation überein
```

Verifiziert: Aggregation stimmt exakt mit den fünf Einzelergebnissen aus der Rohdatei überein (2 wins, 3 losses → 40.0% Win-Rate, korrekt berechnet).

## Zusammenspiel aller drei Services

1. `anna` registriert sich, loggt sich ein → JWT
2. Game Service startet eine Runde, prüft JWT selbst (Public Key vom Auth Service)
3. Bei jedem Zug: Vergleich mit Basic-Strategy-Tabelle, Ergebnis wird im Response mitgeliefert
4. Nach Rundenende: Game Service meldet Ergebnis an Stats Service (best-effort)
5. Stats Service speichert und aggregiert
6. `GET /stats/{username}` zeigt korrekt aggregierte Werte

Alle drei Services liefen als unabhängige Prozesse (Ports 8001/8002/8003), ausschließlich über HTTP/REST verbunden.
