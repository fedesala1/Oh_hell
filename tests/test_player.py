from models import Player


def test_player_nome():
    p = Player("Mario", "fake_sid")
    assert p.name == "Mario"


def test_reset_turno():
    p = Player("Mario", "fake_sid")
    p.mani_vinte = 3
    p.numero_detto = 2
    p.reset_turno()
    assert p.mani_vinte == 0
    assert p.numero_detto is None


def test_punti_iniziali():
    p = Player("Mario", "fake_sid")
    assert p.punti == 0
