from database import db
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from database import User, TournamentMatch, TournamentTable

from dotenv import load_dotenv

import os
import uuid
from typing import Dict

from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_socketio import SocketIO, emit, join_room

from models import Carta, Mazzo, Player, Game, Fase, Tournament, SEMI_ICON

load_dotenv()

__all__ = ['Carta', 'Mazzo', 'Player', 'Game', 'Fase', 'SEMI_ICON']

games: Dict[str, Game] = {}
player_to_game: Dict[str, tuple] = {}
game_player_users: Dict[str, Dict[int, int]] = {}
tournaments: Dict[str, Tournament] = {}

app = Flask(__name__)
app.config['SECRET_KEY'] = 'oh-hell-secret-key-' + str(uuid.uuid4())
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///ohell.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login_page'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()

async_mode = 'gevent' if os.environ.get('RENDER') else None
socketio = SocketIO(app, cors_allowed_origins="*", async_mode=async_mode)


@app.route('/db-test')
def db_test():
    try:
        db.session.execute(db.text('SELECT 1'))
        return 'Database connesso OK'
    except Exception as e:
        return f'Errore: {e}', 500


def broadcast_game_state(game: Game) -> None:
    for idx, player in enumerate(game.players):
        socketio.emit('game_update', game.get_state(idx), room=player.socket_id)


def tournament_to_dict_with_matches(tournament):
    tournament_dict = tournament.to_dict()
    matches = TournamentMatch.query.filter_by(
        tournament_id=tournament.tournament_id
    ).order_by(TournamentMatch.match_index).all()

    if matches:
        tournament_dict['matches'] = [
            {
                'players': m.players.split(','),
                'completed': m.completed
            }
            for m in matches
        ]

    return tournament_dict


def save_game_stats(game: Game) -> None:
    user_map = game_player_users.get(game.game_id, {})
    if not user_map:
        return

    max_points = max(p.punti for p in game.players)

    for idx, player in enumerate(game.players):
        user_id = user_map.get(idx)
        if user_id is None:
            continue

        user = User.query.get(user_id)
        if user is None:
            continue

        user.games_played += 1
        user.total_points += player.punti
        if player.punti == max_points:
            user.games_won += 1

    db.session.commit()
    game_player_users.pop(game.game_id, None)


def save_tournament_match_stats(tournament_id: str, game: Game) -> None:
    matches = TournamentMatch.query.filter_by(
        tournament_id=tournament_id,
        completed=False
    ).order_by(TournamentMatch.match_index).all()

    if not matches:
        return

    current_match = matches[0]
    match_players = current_match.players.split(',')
    points_dict = {}
    for player in game.players:
        if player.name in match_players:
            points_dict[player.name] = player.punti

    current_match.points = str(points_dict)
    current_match.completed = True

    socketio.emit('tournament_match_completed', {
        'tournament_id': tournament_id
    }, room=tournament_id)

    all_matches = TournamentMatch.query.filter_by(tournament_id=tournament_id).all()
    if all(m.completed for m in all_matches):
        standings = {}
        for m in all_matches:
            if m.points:
                import ast
                pts = ast.literal_eval(m.points)
                for username, p in pts.items():
                    standings[username] = standings.get(username, 0) + p
        if standings:
            winner = max(standings, key=standings.get)
            for username in standings:
                user = User.query.filter_by(username=username).first()
                if user:
                    user.tournaments_played += 1
                    if username == winner:
                        user.tournaments_won += 1
        t = TournamentTable.query.filter_by(tournament_id=tournament_id).first()
        if t:
            t.completed = True  # ← spostato dentro l'if
    db.session.commit()


@app.route('/')
@login_required
def index():
    return render_template('index.html', username=current_user.username)


@app.route('/register')
def register_page():
    return render_template('register.html')


@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''

    if not username or not password:
        return jsonify({
            'success': False,
            'message': 'Username e password sono obbligatori'
        }), 400

    if len(password) < 4:
        return jsonify({
            'success': False,
            'message': 'La password deve avere almeno 4 caratteri'
        }), 400

    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        return jsonify({
            'success': False,
            'message': 'Username già esistente'
        }), 409

    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    new_user = User(username=username, password=hashed_password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Registrazione completata'})


@app.route('/login')
def login_page():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    return render_template('login.html')


@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''

    if not username or not password:
        return jsonify({
            'success': False,
            'message': 'Username e password sono obbligatori'
        }), 400

    user = User.query.filter_by(username=username).first()
    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify({
            'success': False,
            'message': 'Credenziali non valide'
        }), 401

    login_user(user)
    return jsonify({'success': True, 'message': 'Login effettuato'})


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login_page'))


@app.route('/stats')
@login_required
def stats():
    return render_template('stats.html', user=current_user)


@app.route('/lobby')
def lobby():
    return render_template('lobby.html')


@app.route('/game')
@login_required
def game():
    return render_template('game.html', username=current_user.username)


@app.route('/tournament_lobby')
def tournament_lobby():
    return render_template('tournament_lobby.html')


@app.route('/game_playing')
@login_required
def game_playing():
    return render_template('game_playing.html', username=current_user.username)


@app.route('/round_end')
def round_end():
    return render_template('round_end.html')


@app.route('/game_end')
def game_end():
    return render_template('game_end.html')


@app.route('/api/my_tournaments')
@login_required
def my_tournaments():
    username = current_user.username
    all_t = TournamentTable.query.all()
    result = []
    for t in all_t:
        players = t.players.split(',') if t.players else []
        if username in players and not t.completed:
            result.append({
                'tournament_id': t.tournament_id,
                'name': t.name,
                'num_players': t.num_players,
                'players_count': len(players)
            })
    return jsonify(result)


@socketio.on('create_game')
def handle_create_game(data):
    num_players = data.get('num_players', 2)
    player_name = data.get('player_name', 'Giocatore')

    game_id = str(uuid.uuid4())[:8]
    game = Game(game_id, num_players)
    success, player_idx = game.add_player(player_name, request.sid)

    if success:
        games[game_id] = game
        player_to_game[request.sid] = (game_id, player_idx)
        game_player_users.setdefault(game_id, {})[player_idx] = current_user.id

        join_room(game_id)
        emit('game_created', {
            'game_id': game_id,
            'player_idx': player_idx,
        })
        emit('game_update', game.get_state(player_idx))


@socketio.on('join_game')
def handle_join_game(data):
    game_id = data.get('game_id')
    player_name = data.get('player_name', 'Giocatore')

    if game_id not in games:
        emit('error', {'message': 'Partita non trovata'})
        return

    game = games[game_id]
    success, player_idx = game.add_player(player_name, request.sid)

    if success:
        join_room(game_id)
        player_to_game[request.sid] = (game_id, player_idx)
        game_player_users.setdefault(game_id, {})[player_idx] = current_user.id

        emit('game_joined', {
            'game_id': game_id,
            'player_idx': player_idx,
        })

    if len(game.players) == game.num_players and game.fase == Fase.WAITING:
        game.start_game()

    broadcast_game_state(game)

    if not success:
        emit('error', {'message': 'Partita piena'})


@socketio.on('rejoin_lobby')
def handle_rejoin_lobby(data):
    game_id = data.get('game_id')
    player_idx = data.get('player_idx')

    if game_id not in games:
        emit('error', {'message': 'Partita non trovata'})
        return

    game = games[game_id]
    if player_idx < len(game.players):
        game.players[player_idx].socket_id = request.sid
        player_to_game[request.sid] = (game_id, player_idx)
        join_room(game_id)
        emit('game_update', game.get_state(player_idx))


@socketio.on('place_bid')
def handle_place_bid(data):
    if request.sid not in player_to_game:
        return

    game_id, player_idx = player_to_game[request.sid]
    game = games[game_id]
    bid = data.get('bid')

    if game.place_bid(player_idx, bid):
        broadcast_game_state(game)
    else:
        emit('error', {'message': 'Puntata non valida'})


@socketio.on('play_card')
def handle_play_card(data):
    if request.sid not in player_to_game:
        return

    game_id, player_idx = player_to_game[request.sid]
    game = games[game_id]
    card_idx = data.get('card_idx')

    result = game.play_card(player_idx, card_idx)

    if result['success']:
        broadcast_game_state(game)

        if 'vincitore_name' in result:
            socketio.emit('trick_won', {
                'vincitore_idx': result['vincitore_idx'],
                'vincitore_name': result['vincitore_name'],
                'board_snapshot': result.get('board_snapshot', []),
                'is_last_trick': result.get('next_phase') == 'round_end'
            }, room=game_id)
    else:
        emit('error', {'message': result.get('error', 'Errore sconosciuto')})


@socketio.on('next_round')
def handle_next_round():
    if request.sid not in player_to_game:
        return

    game_id, player_idx = player_to_game[request.sid]
    game = games[game_id]

    if game.fase == Fase.ROUND_END:
        game.start_new_round()
        broadcast_game_state(game)

        if game.fase == Fase.GAME_END:
            save_game_stats(game)
            match = TournamentMatch.query.filter_by(game_id=game_id).first()
            if match:
                save_tournament_match_stats(match.tournament_id, game)


@socketio.on('create_tournament')
def handle_create_tournament(data):
    tournament_name = data.get('tournament_name', 'Torneo')
    num_players = data.get('num_players', 5)
    player_name = data.get('player_name', 'Giocatore')

    tournament_id = str(uuid.uuid4())[:8]
    tournament = Tournament(tournament_id, tournament_name, num_players)
    tournament.add_player(player_name)
    tournaments[tournament_id] = tournament

    t = TournamentTable(
        tournament_id=tournament_id,
        name=tournament_name,
        num_players=num_players,
        players=player_name
    )
    db.session.add(t)
    db.session.commit()

    join_room(tournament_id)
    emit('tournament_created', {
        'tournament_id': tournament_id,
        'tournament': tournament_to_dict_with_matches(tournament)
    })


@socketio.on('join_tournament')
def handle_join_tournament(data):
    tournament_id = data.get('tournament_id')
    player_name = data.get('player_name', 'Giocatore')

    if tournament_id not in tournaments:
        emit('error', {'message': 'Torneo non trovato'})
        return

    tournament = tournaments[tournament_id]

    if player_name in tournament.players:
        join_room(tournament_id)
        emit('tournament_update', tournament_to_dict_with_matches(tournament))
        return

    success = tournament.add_player(player_name)

    if not success:
        emit('error', {'message': 'Torneo pieno'})
        return

    t = TournamentTable.query.filter_by(tournament_id=tournament_id).first()
    if t:
        players_list = t.players.split(',') if t.players else []
        if player_name not in players_list:
            players_list.append(player_name)
            t.players = ','.join(players_list)
        db.session.commit()

    join_room(tournament_id)

    if tournament.is_full():
        existing = TournamentMatch.query.filter_by(tournament_id=tournament_id).first()
        if not existing:
            matches = tournament.generate_matches()
            for idx, match_players in enumerate(matches):
                match = TournamentMatch(
                    tournament_id=tournament_id,
                    match_index=idx,
                    players=','.join(match_players),
                    completed=False
                )
                db.session.add(match)
            db.session.commit()

    tournament_data = tournament_to_dict_with_matches(tournament)
    socketio.emit('tournament_update', tournament_data, room=tournament_id)


@socketio.on('rejoin_tournament')
def handle_rejoin_tournament(data):
    tournament_id = data.get('tournament_id')

    # se non è in memoria, ricostruiscilo dal db
    if tournament_id not in tournaments:
        t = TournamentTable.query.filter_by(tournament_id=tournament_id).first()
        if not t:
            emit('error', {'message': 'Torneo non trovato'})
            return
        players_list = t.players.split(',') if t.players else []
        tournament = Tournament(tournament_id, t.name, t.num_players)
        for p in players_list:
            tournament.add_player(p)
        tournaments[tournament_id] = tournament

    tournament = tournaments[tournament_id]
    join_room(tournament_id)
    emit('tournament_update', tournament_to_dict_with_matches(tournament))


@socketio.on('enter_tournament_match')
def handle_enter_tournament_match(data):
    tournament_id = data.get('tournament_id')
    player_name = data.get('player_name', 'Giocatore')

    if not player_name:
        emit('error', {'message': 'Nome giocatore mancante'})
        return

    if tournament_id not in tournaments:
        emit('error', {'message': 'Torneo non trovato'})
        return

    next_match = TournamentMatch.query.filter_by(
        tournament_id=tournament_id,
        completed=False
    ).order_by(TournamentMatch.match_index).first()

    if not next_match:
        emit('error', {'message': 'Nessun match disponibile'})
        return

    match_players = next_match.players.split(',')

    if player_name not in match_players:
        emit('error', {'message': f'Non sei assegnato a questo match. Tu: "{player_name}", Match: {match_players}'})
        return

    if next_match.game_id:
        game_id = next_match.game_id
        if game_id not in games:
            next_match.game_id = None
            db.session.commit()
            game_id = str(uuid.uuid4())[:8]
            game = Game(game_id, 4)
            games[game_id] = game
            next_match.game_id = game_id
            db.session.commit()
        emit('match_ready', {'game_id': game_id})
        return

    game_id = str(uuid.uuid4())[:8]
    game = Game(game_id, 4)
    games[game_id] = game
    next_match.game_id = game_id
    db.session.commit()

    emit('match_ready', {'game_id': game_id})


@app.route('/tournament_standings/<tournament_id>')
@login_required
def tournament_standings(tournament_id):
    matches = TournamentMatch.query.filter_by(tournament_id=tournament_id).all()
    t = TournamentTable.query.filter_by(tournament_id=tournament_id).first()

    standings = {}
    for m in matches:
        if m.completed and m.points:
            import ast
            pts = ast.literal_eval(m.points)
            max_pts = max(pts.values())
            for username, p in pts.items():
                if username not in standings:
                    standings[username] = {'username': username, 'points': 0, 'wins': 0}
                standings[username]['points'] += p
                if p == max_pts:
                    standings[username]['wins'] += 1

    sorted_standings = sorted(
        standings.values(),
        key=lambda x: (x['wins'], x['points']),
        reverse=True
    )

    return render_template(
        'tournament_standings.html',
        standings=sorted_standings,
        tournament_name=t.name if t else 'Torneo',
        tournament_id=tournament_id,
        completed=t.completed if t else False
    )


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)
