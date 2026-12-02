import pytest

from uznorm import normalize_apostrophes


@pytest.mark.parametrize(
    ("src", "expected"),
    [
        ("o'zbek", "oʻzbek"),
        ("o`zbek", "oʻzbek"),
        ("o‘zbek", "oʻzbek"),
        ("o’zbek", "oʻzbek"),
        ("oʼzbek", "oʻzbek"),  # tutuq belgisi noto'g'ri ishlatilgan
        ("O'ZBEKISTON", "OʻZBEKISTON"),
        ("bog'lar", "bogʻlar"),
        ("tog'", "togʻ"),  # so'z oxiridagi gʻ
        ("ma'no", "maʼno"),
        ("san'at", "sanʼat"),
        ("maʻno", "maʼno"),  # okina noto'g'ri ishlatilgan
        ("mo''tadil", "moʻʼtadil"),
        ("'salom'", "'salom'"),  # qo'shtirnoq o'zgarmaydi
        ("ming'", "ming'"),  # "ng" dan keyin gʻ emas
        ("Bobo'", "Bobo'"),
    ],
)
def test_unicode(src, expected):
    assert normalize_apostrophes(src) == expected


def test_ascii():
    assert normalize_apostrophes("Oʻzbekiston maʼno", style="ascii") == "O'zbekiston ma'no"


def test_idempotent():
    text = "Oʻzbekiston bogʻlari maʼno"
    assert normalize_apostrophes(normalize_apostrophes(text)) == text


def test_bad_style():
    with pytest.raises(ValueError):
        normalize_apostrophes("x", style="foo")
