# C) Blackjack / Card-Counting Trainer — Verteilte App

## Projektidee

Ein Blackjack-Trainer, der echte Runden simuliert (mit Dealer-Logik) und dabei zwei Dinge parallel übt: **Basic Strategy** (war die Hit/Stand-Entscheidung optimal?) und **Hi-Lo Card Counting** (laufender Count, live mitgezählt). Aufgeteilt in drei unabhängige Services, ausschließlich über REST/HTTP verbunden:

```
auth-service/    Port 8001 — Registrierung, Login, JWT-Ausstellung (RS256)
game-service/     Port 8002 — Blackjack-Engine, Basic-Strategy-Check, Hi-Lo-Count
stats-service/    Port 8003 — Rundenergebnisse speichern, Statistik pro User aggregieren
```

Architektur-Details, Trade-offs und Begründungen: `docs/01-Architecture.md`.

## Verwendeter Prompt (Kern-Build-Prompt)

```
Build a distributed Blackjack / card-counting trainer with three
independent FastAPI services communicating over REST (no message
broker):

1. Auth Service (port 8001): register, login (returns a JWT), and a
   /public-key endpoint. Sign JWTs with RS256 (asymmetric) so other
   services can verify tokens using only the public key, never a
   shared secret. Hash passwords with bcrypt.

2. Game Service (port 8002): a real Blackjack engine. 6-deck shoe,
   dealer plays standard rules (hit to 17, stand on soft 17), player
   can hit or stand. On every player action, check the decision
   against a standard Basic Strategy table (hard totals, soft totals,
   pairs) and report whether it was optimal. Track a running Hi-Lo
   count (+1 for 2-6, 0 for 7-9, -1 for 10-A) and a true count
   (running count normalized by decks remaining) as cards are dealt.
   Verify the JWT itself using the Auth Service's public key. After
   a round finishes, best-effort report the result to Stats Service.

3. Stats Service (port 8003): stores round results per user in a
   JSON file and exposes an aggregate endpoint (rounds played,
   win/loss/push/blackjack counts, win rate).

Keep each service in its own folder, runnable as a separate local
process (no Docker). Verify the Basic Strategy table against known
reference cases before trusting it.
```

Verify this Basic Strategy table against known textbook reference
cases (e.g. Hard 16 vs Dealer 10, Soft 18 vs Dealer 6, Pair 8-8)
before trusting it in the engine.

A correct player decision is being logged as incorrect. Trace through
the comparison logic between the Basic Strategy output and the
simplified hit/stand action set, and find where the mismatch happens.

The curl commands are too long and unreadable in the terminal. Build
a small interactive Python CLI client that logs in once, then lets
the user just type 'h' or 's' to play rounds, showing cards, count,
and decision feedback after each action.

## Lokal starten (Windows/PowerShell)

Drei Terminals gleichzeitig offen (z. B. 3 VS-Code-Terminal-Tabs):

**Terminal 1 — Auth Service:**
```powershell
cd auth-service
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8001
```

**Terminal 2 — Stats Service:**
```powershell
cd stats-service
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8003
```

**Terminal 3 — Game Service** (zuletzt starten, kontaktiert die anderen beiden):
```powershell
cd game-service
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8002
```

## Bequemer spielen: `play.py`

Statt jeden Zug per `curl` zu tippen, gibt es ein kleines interaktives Python-Skript. Braucht `requests` (`python -m pip install requests`), läuft nach dem Start der drei Services im Projekt-Hauptordner:

```powershell
python play.py
```

Fragt Username/Passwort ab (registriert automatisch, falls der User noch nicht existiert), zeigt danach jede Runde übersichtlich an und fragt nur noch `h` (Hit) oder `s` (Stand) ab -- inklusive Live-Feedback, ob die Entscheidung optimal war, und dem laufenden Count.

## Manuell durchtesten (falls du die reinen API-Calls sehen willst)

Ein viertes Terminal, `curl.exe` (nicht `curl`, wegen PowerShell-Alias-Problem — siehe Erfahrung aus Teil B):

```powershell
curl.exe -X POST http://127.0.0.1:8001/register -H "Content-Type: application/json" -d '{\"username\": \"milan\", \"password\": \"blackjack123\"}'
curl.exe -X POST http://127.0.0.1:8001/login -H "Content-Type: application/json" -d '{\"username\": \"milan\", \"password\": \"blackjack123\"}'
# TOKEN aus der Antwort kopieren

curl.exe -X POST http://127.0.0.1:8002/rounds -H "Authorization: Bearer TOKEN_HIER"
# → zeigt deine 2 Karten + Dealer-Upcard

curl.exe -X POST http://127.0.0.1:8002/rounds/action -H "Content-Type: application/json" -H "Authorization: Bearer TOKEN_HIER" -d '{\"action\": \"hit\"}'
# → last_decision_correct zeigt, ob dein Zug optimal war

curl.exe http://127.0.0.1:8003/stats/milan
# → aggregierte Statistik über alle gespielten Runden
```

## Was während des Baus schiefging (und wie es gelöst wurde)

1. **Falsche Testerwartung, nicht Code-Bug:** Hard 16 gegen Dealer-10 wurde zunächst fälschlich als "Stand" erwartet — per Web-Recherche verifiziert, dass Standard-Basic-Strategy hier "Hit" verlangt (nur bei 3+ Karten-Kompositionen gibt es einen bekannten Sonderfall). Testerwartung korrigiert, nicht der ursprünglich schon richtige Code.
2. **Echter Bug in der Vergleichslogik:** korrekte Spielerentscheidungen wurden fälschlich als "falsch" geloggt, weil `optimal.lower()` als Fallback `"h"` statt `"hit"` erzeugte. Gefixt mit einer vollständigen, expliziten Mapping-Tabelle (Details: `docs/01-Architecture.md`, `docs/02-GameService.md`).

## Sicherheits-/Design-Trade-offs (bewusst, nicht übersehen)

- **RS256 statt geteiltem Secret**: Nur Auth Service kann Tokens ausstellen; Game Service kann nur verifizieren.
- **Vereinfachtes Aktions-Set (Hit/Stand)**: kein Double Down oder Split spielbar, obwohl die Strategie-Tabelle diese Fälle kennt und intern korrekt behandelt.
- **In-Memory Spielzustand, aber persistente Statistik**: ein laufender Shoe ist bewusst flüchtig (Neustart = neuer Shoe, kein Informationsverlust), Rundenergebnisse sind bewusst dauerhaft (Fortschritt über Zeit ist der Zweck des Stats Service).

## Doku-Struktur

- `01-Architecture.md` — Gesamtarchitektur, Designentscheidungen, Bug-Fix
- `02-GameService.md` — Game Service im Detail, Basic-Strategy-Tabellen-Verifikation
- `03-StatsService.md` — Stats Service + End-to-End-Test aller drei Services
