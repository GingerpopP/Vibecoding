# 04 — Frontend

## Aufbau

Eine einzige `index.html` mit 5 `<section class="screen">`-Blöcken (Dashboard, Add Transaction, Transactions, Budget, Reports), die über die Bottom-Navigation ein-/ausgeblendet werden (`showScreen()` in `app.js`). Kein Framework, kein Build-Step — passend zur Stack-Entscheidung aus Schritt 1.

## Design

Übernimmt bewusst die **Lumina-Fintech-Optik** aus den Stitch-Mockups (Teil A): dunkler Hintergrund (`#0d0f14`), Blau (`#0047ff`) als Primärfarbe, Grün (`#00c896`) als Sekundärfarbe für Einnahmen/positive Werte, Rot für Ausgaben/Budget-Überschreitung.

## Verknüpfung mit der API

`app.js` enthält drei kleine Helper (`apiGet`, `apiPost`, `apiDelete`) und lädt bei jedem Screen-Wechsel die passenden Daten neu:
- Dashboard → `/api/summary`
- Transactions → `/api/transactions` (mit Client-seitigem Filtern nach Kategorie + Suchtext)
- Budget → `/api/budgets` + `/api/transactions` (für die Fortschrittsberechnung)
- Reports → `/api/reports`, gerendert mit Chart.js (Donut für Kategorien, Linie für den Trend)

## Manuell getestet

- Transaktion über das Formular angelegt → erscheint sofort im Dashboard und in der Transaktionsliste
- Budget gesetzt → Fortschrittsbalken färbt sich korrekt (grün/gelb/rot je nach Auslastung)
- Transaktion gelöscht → verschwindet aus beiden Listen, Kontostand aktualisiert sich
