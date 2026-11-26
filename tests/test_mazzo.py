from models import Mazzo, Carta


def test_mazzo_ha_40_carte():
    m = Mazzo()
    assert m.remaining() == 40


def test_draw_rimuove_carta():
    m = Mazzo()
    m.draw()
    assert m.remaining() == 39


def test_draw_ritorna_carta():
    m = Mazzo()
    c = m.draw()
    assert isinstance(c, Carta)
