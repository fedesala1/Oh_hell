from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    games_played = db.Column(db.Integer, default=0)
    games_won = db.Column(db.Integer, default=0)
    total_points = db.Column(db.Integer, default=0)
    tournaments_played = db.Column(db.Integer, default=0)
    tournaments_won = db.Column(db.Integer, default=0)


class TournamentMatch(db.Model):
    __tablename__ = 'tournament_matches'

    id = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.String(8), nullable=False)
    match_index = db.Column(db.Integer, nullable=False)
    players = db.Column(db.String(200), nullable=False)
    game_id = db.Column(db.String(8), nullable=True)
    completed = db.Column(db.Boolean, default=False)
    points = db.Column(db.String(500), nullable=True)


class TournamentTable(db.Model):
    __tablename__ = 'tournaments'
    id = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.String(8), unique=True, nullable=False)
    name = db.Column(db.String(100), default='Torneo')
    num_players = db.Column(db.Integer, nullable=False)
    players = db.Column(db.Text, default='')
    completed = db.Column(db.Boolean, default=False)
