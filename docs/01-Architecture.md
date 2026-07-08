# 01 — Architektur

## Projektidee: Blackjack / Card-Counting Trainer

Drei unabhängige Services, kommunizierend über REST, kein gemeinsamer Prozess oder Speicher:

```
┌────────────────┐     REST      ┌───────────────────┐     REST     ┌──────────────────────┐
│  Auth Service   │ ─────────── │  Game Service       │ ──────────  │ Stats Service          │
│  Port 8001      │  public-key  │  Port 8002          │   /results  │  Port 8003             │
│                 │              │                    │             │                        │
│ - Register      │              │ - Blackjack-Engine  │             │ - Rundenergebnisse     │
│ - Login → JWT   │              │ - Basic-Strategy-   │             │   speichern            │
│ - /public-key   │              │   Check pro Zug     │             │ - Statistik pro User   │
│                 │              │ - Hi-Lo Running/     │             │   aggregieren          │
│                 │              │   True Count         │             │                        │
└────────────────┘              └───────────────────┘             └──────────────────────┘
```

## Designentscheidungen

**Auth Service komplett wiederverwendet** aus dem vorherigen Distributed-App-Versuch (Secure Messenger): gleiches RS256-JWT-Muster, gleicher Aufbau. Bewusste Entscheidung — das Muster "ein Service signiert, andere verifizieren nur mit Public Key" ist unabhängig vom fachlichen Inhalt der App und hat sich dort bereits bewährt.

**Basic-Strategy-Tabelle als Code, nicht als Datenbank-Tabelle:** Die Tabelle (Hard/Soft/Pairs) ist eine feste, publizierte Referenz (Standard-Basic-Strategy für 4-8 Decks, Dealer steht auf Soft 17) — sie ändert sich nicht zur Laufzeit, deshalb als Python-Dictionaries in `strategy.py` statt als editierbare Datenbank-Einträge. Wurde gegen mehrere bekannte Lehrbuch-Fälle verifiziert (siehe `02-GameService.md`).

**Vereinfachtes Aktions-Set (nur Hit/Stand):** Echtes Blackjack erlaubt auch Double Down und Split. Für den Trainer-Umfang wurden diese bewusst weggelassen — die Strategie-Tabelle kennt sie zwar (liefert z. B. "D" oder "P" zurück), aber die Engine reduziert das auf die Hit/Stand-Fallback-Antwort. Trade-off: realistischeres Spiel wäre mit vollem Aktions-Set möglich, aber der Kern des Übens (Basic-Strategy-Gefühl + Counting) funktioniert auch so.

**Hi-Lo Running Count vs. True Count:** Der Service trackt beide. Running Count ist die simple Summe (+1/0/-1 je Karte). True Count normalisiert das auf die verbleibende Deck-Tiefe (`running_count / decks_remaining`) — das ist die Zahl, die beim echten Karten-Zählen für Wett-Entscheidungen zählt, nicht der rohe Running Count. Bewusst beides zurückgegeben, damit der Unterschied im Trainer sichtbar wird.

**In-Memory Sessions im Game Service, JSON-Persistenz im Stats Service:** Ein laufendes Blackjack-Spiel (Shoe-Zustand, aktuelle Runde) ist von Natur aus flüchtig — stürzt der Service ab, ist ein neuer Shoe auch inhaltlich korrekt (keine Information geht "verloren", die man bräuchte). Ergebnisse einzelner Runden dagegen sollen über Neustarts hinweg erhalten bleiben (für die Fortschritts-Statistik) — deshalb dort JSON-Datei statt In-Memory.

**Best-effort Reporting an Stats Service:** Wie beim Messenger-Projekt: eine Spielrunde darf nicht daran scheitern, dass der Stats Service gerade nicht erreichbar ist. Ergebnis-Meldung ist "fire and forget" mit kurzem Timeout.

## Bug, der beim Bauen aufgetreten ist

Beim ersten Testlauf wurde eine korrekte Spieler-Entscheidung (`hit`, obwohl Optimum ebenfalls `Hit` war) fälschlich als `correct: false` geloggt. Ursache: die Vereinfachung von Strategie-Codes (`H`/`S`/`D`/`DS`/`P`/`PH`) auf das Trainer-Aktions-Set (`hit`/`stand`) nutzte `optimal.lower()` als Fallback für den einfachen Fall `"H"` → das ergab `"h"`, nicht `"hit"`, und der Vergleich schlug immer fehl. Fix: explizite, vollständige Mapping-Tabelle (`{"H": "hit", "S": "stand", ...}`) statt eines Teil-Mappings mit unvollständigem Fallback. Verifiziert mit gezielten Testfällen für sowohl korrekte als auch falsche Spieler-Entscheidungen (siehe `02-GameService.md`).
