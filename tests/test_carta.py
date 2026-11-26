from models import Carta


def test_str():
    c = Carta(7, "cuori")
    assert str(c) == "(7, ♥)"


def test_valore_vero_asso():
    c = Carta(1, "picche")
    assert c.valore_vero() == 12


def test_valore_vero_tre():
    c = Carta(3, "cuori")
    assert c.valore_vero() == 11


def test_valore_vero_normale():
    c = Carta(5, "quadri")
    assert c.valore_vero() == 5
