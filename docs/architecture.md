# Architettura del sistema

## Componenti principali

- **Backend (app.py)**: Python/Flask gestisce tutta la logica di gioco e le route HTTP.
  Comunica con i client in tempo reale tramite WebSocket usando Flask-SocketIO.
  Gestisce anche autenticazione, registrazione e salvataggio statistiche.

- **Frontend (templates/ + static/)**: Pagine HTML/JS che mostrano l'interfaccia.
  Ricevono aggiornamenti dal server tramite WebSocket e aggiornano la UI.

- **Database (PostgreSQL su Render)**: Salva gli utenti registrati e le statistiche
  di gioco (partite giocate, vinte, punti totali). Gestito tramite Flask-SQLAlchemy.
  In locale si connette tramite variabile d'ambiente `DATABASE_URL` nel file `.env`.

## Classi principali

### models.py
- `Carta` — rappresenta una carta (valore + seme)
- `Mazzo` — 40 carte, gestisce la distribuzione
- `Player` — giocatore con mano, punti, dichiarazioni
- `Game` — gestisce partita, round, turni e punteggi
- `Fase` — stati della partita: WAITING → BIDDING → PLAYING → ROUND_END → GAME_END

### database.py
- `User` — utente registrato con username, password hashata e statistiche
  (games_played, games_won, total_points)

## Come funziona una partita

1. Il giocatore accede con il proprio account (login obbligatorio)
2. Giocatore 1 crea la partita → il server genera un codice
3. Gli altri giocatori inseriscono il codice e si uniscono
4. Il nome di ogni giocatore in partita corrisponde al suo username registrato
5. Quando tutti sono connessi, il server distribuisce le carte
6. Ogni azione (dichiarazione, giocata carta) viene inviata al server tramite WebSocket
7. Il server aggiorna lo stato e lo manda a tutti i giocatori
8. Al termine di ogni round vengono calcolati i punteggi
9. Finiti tutti i round appare la classifica finale e le statistiche vengono salvate automaticamente nel database

## Socket.IO Events

| Evento | Direzione | Descrizione |
|---|---|---|
| `create_game` | client → server | Crea una nuova partita |
| `join_game` | client → server | Entra in una partita esistente |
| `place_bid` | client → server | Dichiara il numero di mani |
| `play_card` | client → server | Gioca una carta |
| `next_round` | client → server | Passa al round successivo |
| `game_update` | server → client | Aggiorna lo stato della partita |
| `trick_won` | server → client | Annuncia il vincitore della mano |
| `error` | server → client | Segnala un errore |

## Pipeline CI/CD

La pipeline è definita in `.gitlab-ci.yml` su GitLab CI e si compone di 3 stage eseguiti in sequenza:
lint → unit-test → integration-test

| Stage | Tool | Cosa controlla |
|---|---|---|
| `lint` | flake8 | Qualità e stile del codice |
| `unit-test` | pytest | Singole classi in isolamento |
| `integration-test` | pytest | Flussi completi di gioco tra più classi |

La pipeline parte automaticamente su push verso `sprint-1`, `main` e su merge request.

## Livelli di test

| Livello | File | Descrizione |
|---|---|---|
| Unit test | `tests/test_carta.py`, `test_mazzo.py`, `test_player.py`, `test_game.py` | Testano ogni classe in isolamento |
| Integration test | `tests/test_integration.py` | Testano flussi completi di gioco |
| Test manuali | `docs/testbook.md` | Testano UI e scenari utente reali |
