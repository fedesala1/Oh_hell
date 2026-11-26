from models import Tournament


def test_tournament_nome():
    t = Tournament("abc123", "Torneo Estate", 3)
    assert t.name == "Torneo Estate"


def test_tournament_add_player():
    t = Tournament("abc123", "Torneo", 3)
    result = t.add_player("Mario")
    assert result is True
    assert "Mario" in t.players


def test_tournament_pieno():
    t = Tournament("abc123", "Torneo", 2)
    t.add_player("Mario")
    t.add_player("Luigi")
    result = t.add_player("Peach")
    assert result is False


def test_tournament_is_full():
    t = Tournament("abc123", "Torneo", 2)
    t.add_player("Mario")
    assert t.is_full() is False
    t.add_player("Luigi")
    assert t.is_full() is True


def test_tournament_to_dict():
    t = Tournament("abc123", "Torneo", 2)
    t.add_player("Mario")
    d = t.to_dict()
    assert d['tournament_id'] == "abc123"
    assert d['name'] == "Torneo"
    assert d['num_players'] == 2
    assert "Mario" in d['players']
    assert d['is_full'] is False


def test_generate_matches_4_players():
    t = Tournament("abc123", "Torneo", 4)
    t.add_player("P1")
    t.add_player("P2")
    t.add_player("P3")
    t.add_player("P4")
    matches = t.generate_matches()
    assert len(matches) == 1
    assert len(matches[0]) == 4


def test_generate_matches_5_players():
    t = Tournament("abc123", "Torneo", 5)
    for i in range(1, 6):
        t.add_player(f"P{i}")
    matches = t.generate_matches()
    assert len(matches) == 5
    for match in matches:
        assert len(match) == 4


def test_generate_matches_6_players():
    t = Tournament("abc123", "Torneo", 6)
    for i in range(1, 7):
        t.add_player(f"P{i}")
    matches = t.generate_matches()
    assert len(matches) == 3
    for match in matches:
        assert len(match) == 4


def test_generate_matches_7_players():
    t = Tournament("abc123", "Torneo", 7)
    for i in range(1, 8):
        t.add_player(f"P{i}")
    matches = t.generate_matches()
    assert len(matches) == 7
    for match in matches:
        assert len(match) == 4


def test_generate_matches_8_players():
    t = Tournament("abc123", "Torneo", 8)
    for i in range(1, 9):
        t.add_player(f"P{i}")
    matches = t.generate_matches()
    assert len(matches) == 6
    for match in matches:
        assert len(match) == 4


def test_generate_matches_ogni_giocatore_stesso_numero_partite():
    for num in [4, 5, 6, 7, 8]:
        t = Tournament("abc123", "Torneo", num)
        for i in range(1, num + 1):
            t.add_player(f"P{i}")
        matches = t.generate_matches()
        conteggio = {p: 0 for p in t.players}
        for match in matches:
            for p in match:
                conteggio[p] += 1
        valori = list(conteggio.values())
        assert all(v == valori[0] for v in valori), \
            f"Con {num} giocatori le partite non sono bilanciate: {conteggio}"
