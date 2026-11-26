from models import Game, Fase, Carta


def _make_game(num_players=2):
    g = Game("test-game", num_players)
    for i in range(num_players):
        g.add_player(f"P{i}", f"sid{i}")
    return g


def test_distribuisci_carte():
    g = _make_game()
    g.distribuisci(5)
    for p in g.players:
        assert len(p.mano) == 5


def test_briscola_esiste():
    g = _make_game()
    g.distribuisci(5)
    assert g.briscola is not None


def test_calculate_scores_indovinato():
    g = _make_game()
    g.distribuisci(5)
    g.players[0].numero_detto = 3
    g.players[0].mani_vinte = 3
    g.players[1].numero_detto = 2
    g.players[1].mani_vinte = 2
    g.end_round()
    assert g.players[0].punti == 40
    assert g.players[1].punti == 30


def test_calculate_scores_sbagliato():
    g = _make_game()
    g.distribuisci(5)
    g.players[0].numero_detto = 3
    g.players[0].mani_vinte = 1
    g.players[1].numero_detto = 0
    g.players[1].mani_vinte = 0
    g.end_round()
    assert g.players[0].punti == -20
    assert g.players[1].punti == 10


def test_trova_vincitore_con_briscola():
    g = _make_game(2)
    g.distribuisci(1)
    seme_briscola = g.briscola.seme
    semi_non_briscola = [s for s in ["cuori", "quadri", "fiori", "picche"] if s != seme_briscola]
    g.seme_comanda = semi_non_briscola[0]
    g.board = [
        (0, Carta(7, g.seme_comanda)),
        (1, Carta(1, seme_briscola)),
    ]
    assert g.trova_vincitore() == 1


def test_trova_vincitore_senza_briscola():
    g = _make_game(2)
    g.distribuisci(1)
    semi_non_briscola = [s for s in ["cuori", "quadri", "fiori", "picche"] if s != g.briscola.seme]
    g.seme_comanda = semi_non_briscola[0]
    g.board = [
        (0, Carta(1, g.seme_comanda)),
        (1, Carta(7, g.seme_comanda)),
    ]
    assert g.trova_vincitore() == 0


def test_place_bid_fuori_turno():
    g = _make_game(2)
    g.distribuisci(3)
    g.fase = Fase.BIDDING
    g.current_player_idx = 0
    result = g.place_bid(1, 1)
    assert result is False


def test_play_card_fuori_turno():
    g = _make_game(2)
    g.distribuisci(3)
    g.fase = Fase.PLAYING
    g.current_player_idx = 0
    result = g.play_card(1, 0)
    assert result['success'] is False


def test_start_game_giocatori_insufficienti():
    g = Game("test", 2)
    g.add_player("Solo", "sid0")
    result = g.start_game()
    assert result is False
