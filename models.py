import random
from typing import List, Optional, Tuple

SEMI_ICON = {
    "cuori": "♥",
    "quadri": "♦",
    "fiori": "♣",
    "picche": "♠"
}


class Fase:
    WAITING = "waiting"
    BIDDING = "bidding"
    PLAYING = "playing"
    ROUND_END = "round_end"
    GAME_END = "game_end"


class Carta:
    def __init__(self, valore, seme) -> None:
        self.valore = valore
        self.seme = seme

    def __str__(self):
        icona = SEMI_ICON[self.seme]
        return f"({self.valore}, {icona})"

    def __repr__(self) -> str:
        return str(self)

    def to_dict(self):
        return {
            'valore': self.valore,
            'seme': self.seme,
            'icona': SEMI_ICON[self.seme]
        }

    def valore_vero(self):
        if self.valore == 1:
            return 12
        elif self.valore == 3:
            return 11
        else:
            return self.valore


class Mazzo:
    SEMI = ["cuori", "quadri", "fiori", "picche"]

    def __init__(self) -> None:
        self.mazzo: List[Carta] = [Carta(v, s) for s in self.SEMI for v in range(1, 11)]
        random.shuffle(self.mazzo)

    def draw(self) -> Carta:
        return self.mazzo.pop()

    def remaining(self) -> int:
        return len(self.mazzo)

    def __str__(self) -> str:
        return f"{self.mazzo}"


class Player:
    def __init__(self, name: str, socket_id: str) -> None:
        self.name = name
        self.socket_id = socket_id
        self.mano: List[Carta] = []
        self.punti = 0
        self.numero_detto: Optional[int] = None
        self.mani_vinte = 0

    def __str__(self) -> str:
        return self.name

    def to_dict(self, include_hand=False):
        data = {
            'name': self.name,
            'punti': self.punti,
            'numero_detto': self.numero_detto,
            'mani_vinte': self.mani_vinte,
        }
        if include_hand:
            data['mano'] = [c.to_dict() for c in self.mano]
        return data

    def reset_turno(self) -> None:
        self.mani_vinte = 0
        self.numero_detto = None


class Game:
    def __init__(self, game_id: str, num_players: int) -> None:
        self.game_id = game_id
        self.num_players = num_players
        self.players: List[Player] = []
        self.deck = Mazzo()
        self.briscola: Optional[Carta] = None
        self.giocatore_inizia = 0
        self.current_round = 0
        self.giri_da_fare: List[int] = []
        self.fase = Fase.WAITING
        self.current_player_idx = 0
        self.board: List[Tuple] = []
        self.seme_comanda: Optional[str] = None
        self.trick_number = 0
        self.n_cards_current = 0
        self.bidding_count = 0

    def add_player(self, name: str, socket_id: str) -> tuple:
        if len(self.players) < self.num_players:
            new_player = Player(name, socket_id)
            self.players.append(new_player)
            return (True, len(self.players) - 1)
        return (False, -1)

    def start_game(self) -> bool:
        if len(self.players) != self.num_players:
            return False
        self.giocatore_inizia = random.randrange(0, self.num_players)
        carte_massime = 40 // self.num_players
        self.giri_da_fare = list(range(1, carte_massime + 1)) + list(range(carte_massime - 1, 0, -1))
        self.current_round = 0
        self.start_new_round()
        return True

    def start_new_round(self) -> None:
        if self.current_round >= len(self.giri_da_fare):
            self.fase = Fase.GAME_END
            return

        if self.current_round > 0:
            self.giocatore_inizia = (self.giocatore_inizia + 1) % self.num_players

        self.board = []
        self.seme_comanda = None

        n_cards = self.giri_da_fare[self.current_round]
        self.n_cards_current = n_cards
        self.distribuisci(n_cards)
        self.fase = Fase.BIDDING
        self.current_player_idx = self.giocatore_inizia
        self.bidding_count = 0

        for p in self.players:
            p.reset_turno()

    def distribuisci(self, n_cards: int) -> None:
        self.deck = Mazzo()
        for p in self.players:
            p.mano.clear()

        for _ in range(n_cards):
            for p in self.players:
                p.mano.append(self.deck.draw())

        ordine_semi = ["cuori", "quadri", "fiori", "picche"]
        for p in self.players:
            p.mano = sorted(p.mano, key=lambda c: (ordine_semi.index(c.seme), c.valore_vero()))

        if self.deck.remaining() > 0:
            self.briscola = random.choice(self.deck.mazzo)
        else:
            self.briscola = Carta(1, random.choice(Mazzo.SEMI))

    def place_bid(self, player_idx: int, bid: int) -> bool:
        if self.fase != Fase.BIDDING:
            return False
        if player_idx != self.current_player_idx:
            return False

        if self.bidding_count == self.num_players - 1:
            totale = sum(p.numero_detto for p in self.players if p.numero_detto is not None)
            if totale + bid == self.n_cards_current:
                return False

        self.players[player_idx].numero_detto = bid
        self.bidding_count += 1
        self.current_player_idx = (self.current_player_idx + 1) % self.num_players

        if self.bidding_count >= self.num_players:
            self.start_playing()

        return True

    def start_playing(self) -> None:
        self.fase = Fase.PLAYING
        self.trick_number = 0
        self.current_player_idx = self.giocatore_inizia
        self.board = []
        self.seme_comanda = None

    def play_card(self, player_idx: int, card_idx: int) -> dict:
        if self.fase != Fase.PLAYING:
            return {'success': False, 'error': 'Fase sbagliata'}
        if player_idx != self.current_player_idx:
            return {'success': False, 'error': 'Non è il tuo turno'}

        player = self.players[player_idx]
        if card_idx < 0 or card_idx >= len(player.mano):
            return {'success': False, 'error': 'Carta non valida'}

        carta = player.mano[card_idx]

        if self.seme_comanda is not None:
            seme_briscola = self.briscola.seme  # type: ignore
            ha_seme = any(c.seme == self.seme_comanda for c in player.mano)
            if ha_seme and carta.seme not in [self.seme_comanda, seme_briscola]:
                return {'success': False, 'error': f'Devi seguire il seme {self.seme_comanda} o giocare briscola'}

        carta_giocata = player.mano.pop(card_idx)
        if self.seme_comanda is None:
            self.seme_comanda = carta_giocata.seme

        self.board.append((player_idx, carta_giocata))
        self.current_player_idx = (self.current_player_idx + 1) % self.num_players

        if len(self.board) == self.num_players:
            return self.end_trick()

        return {'success': True, 'next_phase': Fase.PLAYING}

    def end_trick(self) -> dict:
        vincitore_idx = self.trova_vincitore()
        self.players[vincitore_idx].mani_vinte += 1
        next_starter = vincitore_idx
        self.trick_number += 1

        result = {
            'success': True,
            'vincitore_idx': vincitore_idx,
            'vincitore_name': self.players[vincitore_idx].name,
            'board_snapshot': [(idx, c.to_dict()) for idx, c in self.board]
        }

        if self.trick_number >= self.n_cards_current:
            self.current_player_idx = next_starter
            self.end_round()
            result['next_phase'] = Fase.ROUND_END
        else:
            self.board = []
            self.seme_comanda = None
            self.current_player_idx = next_starter
            result['next_phase'] = Fase.PLAYING

        return result

    def trova_vincitore(self) -> int:
        seme_briscola = self.briscola.seme
        briscole = [(idx, c) for idx, c in self.board if c.seme == seme_briscola]
        if briscole:
            return max(briscole, key=lambda pc: pc[1].valore_vero())[0]
        carte_comando = [(idx, c) for idx, c in self.board if c.seme == self.seme_comanda]
        return max(carte_comando, key=lambda pc: pc[1].valore_vero())[0]

    def end_round(self) -> None:
        for p in self.players:
            if p.numero_detto == p.mani_vinte:
                p.punti += (p.numero_detto + 1) * 10
            else:
                p.punti -= abs(p.numero_detto - p.mani_vinte) * 10

        self.current_round += 1
        self.fase = Fase.ROUND_END

    def get_state(self, player_idx: Optional[int] = None) -> dict:
        state = {
            'game_id': self.game_id,
            'fase': self.fase,
            'current_round': self.current_round,
            'total_rounds': len(self.giri_da_fare),
            'n_cards_current': self.n_cards_current,
            'briscola': self.briscola.to_dict() if self.briscola else None,
            'players': [p.to_dict() for p in self.players],
            'current_player_idx': self.current_player_idx,
            'board': [(idx, c.to_dict()) for idx, c in self.board],
            'seme_comanda': self.seme_comanda,
            'trick_number': self.trick_number,
            'giocatore_inizia': self.giocatore_inizia,
            'last_trick_winner': None
        }

        if player_idx is not None and player_idx < len(self.players):
            state['your_hand'] = [c.to_dict() for c in self.players[player_idx].mano]
            state['your_index'] = player_idx

        return state


class Tournament:
    def __init__(self, tournament_id: str, name: str, num_players: int) -> None:
        self.tournament_id = tournament_id
        self.name = name
        self.num_players = num_players
        self.players: List[str] = []
        self.matches: List[List[str]] = []

    def add_player(self, player_name: str) -> bool:
        if len(self.players) < self.num_players:
            self.players.append(player_name)
            return True
        return False

    def is_full(self) -> bool:
        return len(self.players) == self.num_players

    def to_dict(self) -> dict:
        return {
            'tournament_id': self.tournament_id,
            'name': self.name,
            'num_players': self.num_players,
            'players': self.players,
            'is_full': self.is_full(),
            'matches': self.matches
        }

    def generate_matches(self) -> List[List[str]]:
        n = len(self.players)
        matches = []

        if n == 4:
            matches.append(self.players[:])

        elif n == 5:
            for i in range(5):
                match = [self.players[(i + j) % 5] for j in range(4)]
                matches.append(match)

        elif n == 6:
            matches.append([self.players[0], self.players[1],
                            self.players[2], self.players[3]])
            matches.append([self.players[2], self.players[3],
                            self.players[4], self.players[5]])
            matches.append([self.players[4], self.players[5],
                            self.players[0], self.players[1]])

        elif n == 7:
            for i in range(7):
                match = [self.players[(i + j) % 7] for j in range(4)]
                matches.append(match)

        elif n == 8:
            matches.append([self.players[0], self.players[1],
                            self.players[2], self.players[3]])
            matches.append([self.players[4], self.players[5],
                            self.players[6], self.players[7]])
            matches.append([self.players[0], self.players[1],
                            self.players[4], self.players[5]])
            matches.append([self.players[2], self.players[3],
                            self.players[6], self.players[7]])
            matches.append([self.players[0], self.players[2],
                            self.players[4], self.players[6]])
            matches.append([self.players[1], self.players[3],
                            self.players[5], self.players[7]])

        self.matches = matches
        return matches
