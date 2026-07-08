"""
Interaktiver Kommandozeilen-Client fuer den Blackjack-Trainer.

Loggt einmalig ein, spielt danach beliebig viele Runden --
nur noch 'h' (hit) oder 's' (stand) tippen statt curl-Befehle.

Start:
    python play.py
"""
import requests

AUTH_URL = "http://127.0.0.1:8001"
GAME_URL = "http://127.0.0.1:8002"
STATS_URL = "http://127.0.0.1:8003"


def login_or_register(username: str, password: str) -> str:
    """Versucht Login; falls User nicht existiert oder Login fehlschlägt, registriert neu."""
    payload = {"username": username, "password": password}
    
    # 1. Versuch: Direkt einloggen
    resp = requests.post(f"{AUTH_URL}/login", json=payload)
    
    # Wenn User nicht existiert oder falsche Credentials (401 oder 404)
    if resp.status_code in (401, 404):
        print(f"User '{username}' konnte nicht eingeloggt werden -- registriere neu...")
        # Registrierung abschicken
        reg = requests.post(f"{AUTH_URL}/register", json=payload)
        
        if reg.status_code == 409:
            print("❌ Fehler: Passwort falsch für diesen existierenden User.")
            raise HTTPException("Wrong password")
            
        reg.raise_for_status()
        print("✓ Registrierung erfolgreich! Logge ein...")
        
        # Nach Registrierung erneut einloggen
        resp = requests.post(f"{AUTH_URL}/login", json=payload)
        
    resp.raise_for_status()
    return resp.json()["access_token"]


def print_state(state: dict):
    print()
    print(f"  Deine Karten:   {' '.join(state['player_cards'])}   (Summe: {state['player_total']})")
    dealer_display = ' '.join(state['dealer_cards'])
    if state['finished']:
        print(f"  Dealer-Karten:  {dealer_display}   (Summe: {state['dealer_total']})")
    else:
        print(f"  Dealer zeigt:   {dealer_display}")
    print(f"  Running Count: {state['running_count']:+d}   True Count: {state['true_count']:+.1f}")

    if state['last_decision_optimal'] is not None:
        mark = "✓ richtig" if state['last_decision_correct'] else f"✗ falsch (optimal war: {state['last_decision_optimal']})"
        print(f"  Letzte Entscheidung: {mark}")

    if state['finished']:
        result_text = {
            "win": "🎉 Gewonnen!",
            "lose": "❌ Verloren.",
            "push": "🤝 Unentschieden (Push).",
            "blackjack": "🂡 Blackjack!",
        }.get(state['result'], state['result'])
        print(f"  >> {result_text}")
    print()


def play_round(token: str):
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(f"{GAME_URL}/rounds", headers=headers)
    resp.raise_for_status()
    state = resp.json()
    print_state(state)

    while not state['finished']:
        choice = input("  Hit (h) oder Stand (s)? ").strip().lower()
        if choice not in ("h", "s"):
            print("  Bitte 'h' oder 's' eingeben.")
            continue
        action = "hit" if choice == "h" else "stand"
        resp = requests.post(f"{GAME_URL}/rounds/action", headers=headers, json={"action": action})
        resp.raise_for_status()
        state = resp.json()
        print_state(state)


def show_stats(username: str):
    resp = requests.get(f"{STATS_URL}/stats/{username}")
    if resp.status_code == 404:
        print("  Noch keine Statistik vorhanden.")
        return
    resp.raise_for_status()
    s = resp.json()
    print(f"  Runden gespielt: {s['rounds_played']}  |  Siege: {s['wins']}  |  "
          f"Niederlagen: {s['losses']}  |  Push: {s['pushes']}  |  Win-Rate: {s['win_rate']}%")


def main():
    print("=== Blackjack / Card-Counting Trainer ===")
    username = input("Username: ").strip()
    password = input("Passwort: ").strip()
    token = login_or_register(username, password)
    print(f"Eingeloggt als {username}.\n")

    while True:
        play_round(token)
        show_stats(username)
        again = input("\nNoch eine Runde? (j/n) ").strip().lower()
        if again != "j":
            break

    print("\nBis zum naechsten Mal!")


if __name__ == "__main__":
    main()
