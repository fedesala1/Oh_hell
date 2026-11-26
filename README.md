# Oh Hell Online

![CI](https://github.com/fedesala1/Oh_hell/actions/workflows/ci.yml/badge.svg)

Gioco di carte **Oh Hell** multiplayer in tempo reale, sviluppato come progetto
per il Laboratorio di Progettazione (Ingegneria del Software), Università di Milano-Bicocca.

> **Nota:** la demo online non è più attiva (il database gratuito su Render è scaduto).
> Il progetto si può eseguire in locale in pochi passaggi, vedi sotto.


## Funzionalità
- Partite multiplayer in tempo reale (WebSocket)
- Registrazione e login degli utenti
- Statistiche personali (partite giocate, vinte, punti totali)
- Tornei a più giocatori con classifica

## Tecnologie usate
- Python 3.11
- Flask + Flask-SocketIO (backend e WebSocket)
- Flask-SQLAlchemy (ORM)
- Flask-Login (sessioni utente) e Flask-Bcrypt (hashing delle password)
- SQLite in locale, PostgreSQL opzionale
- HTML/CSS/JavaScript (frontend)
- pytest (testing), flake8 (analisi statica), GitHub Actions (CI)

## Come avviare in locale
1. Clona il repository e installa le dipendenze:
   ```bash
   git clone https://github.com/fedesala1/Oh_hell.git
   cd Oh-hell
   pip install -r requirements.txt
   ```
2. Avvia il server:
   ```bash
   python app.py
   ```
3. Apri `http://localhost:5000`, registra un utente e accedi.

Per simulare più giocatori apri più finestre del browser (anche in incognito),
ognuna con un utente diverso.

Senza configurazione il database è SQLite (file `ohell.db`, creato automaticamente).
Per usare PostgreSQL imposta la variabile d'ambiente `DATABASE_URL`
(anche in un file `.env` nella root, non committarlo).

## Test e linter
```bash
pytest tests/ -v
flake8 app.py models.py database.py --max-line-length=120
```

## Struttura del progetto
- `app.py` — server Flask, route HTTP e gestione eventi WebSocket
- `models.py` — classi di gioco (Carta, Mazzo, Player, Game, Fase, Tournament)
- `database.py` — modelli SQLAlchemy (utenti, tornei, match)
- `templates/` — pagine HTML (Jinja2)
- `static/` — CSS, JavaScript e immagini delle carte
- `tests/` — test automatici (unit e integration)
- `docs/` — documentazione aggiuntiva