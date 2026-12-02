import pytest

from uznorm import cyr_to_lat, has_cyrillic


@pytest.mark.parametrize(
    ("src", "expected"),
    [
        ("Ўзбекистон", "Oʻzbekiston"),
        ("ғалаба", "gʻalaba"),
        ("ҳаёт", "hayot"),
        ("қиш", "qish"),
        ("ер", "yer"),
        ("поезд", "poyezd"),
        ("мен", "men"),
        ("цирк", "sirk"),
        ("концерт", "konsert"),
        ("милиция", "militsiya"),
        ("батальон", "batalyon"),
        ("премьер", "premyer"),
        ("маъно", "maʼno"),
        ("Шаҳар", "Shahar"),
        ("ШАҲАР", "SHAHAR"),
        ("ЎЗБЕКИСТОН", "OʻZBEKISTON"),
        ("Елена", "Yelena"),
        ("щётка", "shyotka"),
        ("Toshkent 2026", "Toshkent 2026"),  # lotin matn o'zgarmaydi
    ],
)
def test_cyr_to_lat(src, expected):
    assert cyr_to_lat(src) == expected


def test_ascii_style():
    assert cyr_to_lat("Ўзбекистон маъно", style="ascii") == "O'zbekiston ma'no"


def test_has_cyrillic():
    assert has_cyrillic("салом")
    assert has_cyrillic("ўзбек")
    assert not has_cyrillic("salom")
