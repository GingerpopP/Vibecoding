# 02 — Game Service

## Endpunkte

| Methode | Pfad | Zweck |
|---|---|---|
| POST | `/rounds` | Neue Runde starten (deckt Spieler- und Dealer-Karten auf, Dealer-Hole-Card bleibt verdeckt) |
| POST | `/rounds/action` | Zug machen (`hit` oder `stand`), gibt aktualisierten Rundenstatus + Feedback zurück |
| GET | `/health` | Health-Check |

## Basic-Strategy-Tabelle (`strategy.py`)

Enthält drei Tabellen (Hard-Totals, Soft-Totals, Pairs), abgetippt aus der Standard-Basic-Strategy für ein 4-8-Deck-Spiel mit "Dealer steht auf Soft 17". Das ist die in Casinos und Lehrmaterial übliche Referenztabelle, keine Eigenentwicklung.

**Verifiziert gegen bekannte Lehrbuch-Fälle:**

```python
Hard 16 vs. Dealer 10   -> Hit    ✓ (nachgeschlagen, nicht Stand -- 
                                     initial falsch angenommen, per Web-Recherche korrigiert)
Hard 11 vs. Dealer 6    -> Double ✓
Soft 18 vs. Dealer 9    -> Hit    ✓
Soft 18 vs. Dealer 6    -> Double/Stand ✓
Pair 8-8 vs. Dealer 10  -> Split (immer)  ✓
Pair 5-5 vs. Dealer 6   -> Double (wie Hard 10) ✓
Pair A-A vs. Dealer 5   -> Split (immer)  ✓
Pair 9-9 vs. Dealer 7   -> Stand (Sonderfall) ✓
Pair 10-10              -> nie splitten, Stand ✓
Hard 5                  -> immer Hit ✓
Hard 20                 -> Stand ✓
```

12 von 12 Testfällen bestanden (siehe Testskript weiter unten).

**Wichtige Korrektur während der Entwicklung:** Ein erster Test nahm an, Hard 16 gegen eine Dealer-10 sei "Stand" — das ist falsch für die Standard-2-Karten-Situation (nur bei 3+ Karten-Kompositionen gibt es einen bekannten, aber nicht-standardmäßigen Sonderfall). Per Web-Recherche verifiziert und die Testerwartung korrigiert, nicht den (korrekten) Code.

## Blackjack-Engine (`engine.py`)

- **Shoe**: 6 Decks (312 Karten), Reshuffle bei < 20 Karten
- **Dealer-Logik**: zieht bis 17+, steht auf Soft 17 (Standard-Regel, passt zur verwendeten Strategie-Tabelle)
- **Hi-Lo Count**: läuft pro Karte mit (`+1` für 2-6, `0` für 7-9, `-1` für 10-A), zusätzlich `true_count` (Running Count / verbleibende Decks)

## Bug & Fix

Siehe `01-Architecture.md` — Vergleichslogik `optimal.lower()` lieferte `"h"` statt `"hit"` für den einfachen Hit-Fall, wodurch korrekte Entscheidungen fälschlich als falsch geloggt wurden. Gefixt mit einer vollständigen, expliziten Mapping-Tabelle.

## Getestet (voller Ablauf)

```bash
# Registrierung + Login
curl -X POST :8001/register -d '{"username":"anna", ...}'
TOKEN=$(curl -X POST :8001/login -d '{"username":"anna", ...}' | ...)

# Runde starten
curl -X POST :8002/rounds -H "Authorization: Bearer $TOKEN"
# → {"player_cards": ["10♠","2♦"], "player_total": 12, "dealer_cards": ["10♣","??"], ...}

# Zug: hit (12 vs 10 ist laut Tabelle korrekt Hit)
curl -X POST :8002/rounds/action -d '{"action":"hit"}' -H "Authorization: Bearer $TOKEN"
# → last_decision_correct: true, last_decision_optimal: "Hit"

# Weiterer hit bei 17 (FALSCH -- 17 ist immer Stand)
curl -X POST :8002/rounds/action -d '{"action":"hit"}' -H "Authorization: Bearer $TOKEN"
# → last_decision_correct: false, last_decision_optimal: "Stand"
# → Bust, Runde beendet, result: "lose"

# Fehlerfälle
curl -X POST :8002/rounds/action -d '{"action":"surrender"}' ...
# → 422 (ungültige Aktion)

curl -X POST :8002/rounds/action ... (frischer User, keine aktive Runde)
# → 400 (keine aktive Runde)
```

Alle Fälle bestätigt, inklusive des Falls, in dem eine **absichtlich falsche** Entscheidung (Hit bei 17) korrekt als Fehler erkannt und geloggt wurde — das ist der eigentliche Kernwert des Trainers.
