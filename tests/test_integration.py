from models import Game, Fase


def make_game(num_players=2):
    g = Game("test-game", num_players)
    for i in range(num_players):
        g.add_player(f"P{i}", f"sid{i}")
    return g


def test_round_completo():
    g = make_game(2)
    g.start_game()
    assert g.fase == Fase.BIDDING

    g.place_bid(g.current_player_idx, 0)
    g.place_bid(g.current_player_idx, 0)
    assert g.fase == Fase.PLAYING

    while g.fase == Fase.PLAYING:
        g.play_card(g.current_player_idx, 0)

    assert g.fase == Fase.ROUND_END
    assert sum(p.mani_vinte for p in g.players) == g.giri_da_fare[g.current_round - 1]


def test_bid_proibito_ultimo_giocatore():
    g = make_game(2)
    g.start_game()
    n_cards = g.n_cards_current

    g.place_bid(g.current_player_idx, 0)
    bid_proibito = n_cards - 0  # somma attuale è 0, proibito è n_cards
    result = g.place_bid(g.current_player_idx, bid_proibito)
    assert result is False


def test_follow_suit():
    g = make_game(2)
    g.start_game()

    g.place_bid(g.current_player_idx, 0)
    g.place_bid(g.current_player_idx, 0)

    first = g.current_player_idx
    g.play_card(first, 0)
    seme_comanda = g.seme_comanda

    second = g.current_player_idx
    mano = g.players[second].mano
    ha_seme = any(c.seme == seme_comanda for c in mano)

    carte_illegali = [
        i for i, c in enumerate(mano)
        if c.seme != seme_comanda and c.seme != g.briscola.seme
    ]

    if ha_seme and carte_illegali:
        result = g.play_card(second, carte_illegali[0])
        assert result['success'] is False


def test_transizione_bidding_playing():
    g = make_game(2)
    g.start_game()

    g.place_bid(g.current_player_idx, 0)
    assert g.fase == Fase.BIDDING
    g.place_bid(g.current_player_idx, 0)
    assert g.fase == Fase.PLAYING


def test_punti_accumulati_tra_round():
    g = make_game(2)
    g.start_game()

    for _ in range(2):
        while g.fase == Fase.BIDDING:
            g.place_bid(g.current_player_idx, 0)
        while g.fase == Fase.PLAYING:
            g.play_card(g.current_player_idx, 0)
        punti_dopo = [p.punti for p in g.players]
        if g.fase == Fase.ROUND_END:
            g.start_new_round()

    assert any(p != 0 for p in punti_dopo)


def test_mazzo_consumato_dopo_distribuzione():
    g = make_game(2)
    g.start_game()
    n_cards = g.n_cards_current
    carte_distribuite = n_cards * 2  # briscola NON viene estratta dal mazzo
    assert g.deck.remaining() == 40 - carte_distribuite


def test_game_end_dopo_tutti_i_round():
    g = make_game(4)
    g.start_game()

    while g.fase != Fase.GAME_END:
        if g.fase == Fase.BIDDING:
            g.place_bid(g.current_player_idx, 0)
        elif g.fase == Fase.PLAYING:
            player = g.players[g.current_player_idx]
            idx = 0
            if g.seme_comanda:
                ha_seme = any(c.seme == g.seme_comanda for c in player.mano)
                if ha_seme:
                    idx = next(
                        i for i, c in enumerate(player.mano)
                        if c.seme == g.seme_comanda or c.seme == g.briscola.seme
                    )
            g.play_card(g.current_player_idx, idx)
        elif g.fase == Fase.ROUND_END:
            g.start_new_round()

    assert g.fase == Fase.GAME_END
