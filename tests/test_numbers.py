import random

import pytest

from uznorm import (
    decimal_to_words,
    expand_numbers,
    number_to_words,
    ordinal_to_words,
    words_to_digits,
)


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (0, "nol"),
        (7, "yetti"),
        (10, "oʻn"),
        (25, "yigirma besh"),
        (99, "toʻqson toʻqqiz"),
        (100, "yuz"),
        (125, "yuz yigirma besh"),
        (300, "uch yuz"),
        (1000, "ming"),
        (1100, "ming yuz"),
        (2026, "ikki ming yigirma olti"),
        (15000, "oʻn besh ming"),
        (101000, "yuz bir ming"),
        (1000000, "bir million"),
        (1001000, "bir million ming"),
        (2500000000, "ikki milliard besh yuz million"),
        (-5, "minus besh"),
    ],
)
def test_number_to_words(n, expected):
    assert number_to_words(n) == expected


def test_explicit_one():
    assert number_to_words(125, explicit_one=True) == "bir yuz yigirma besh"
    assert number_to_words(1000, explicit_one=True) == "bir ming"


def test_ascii_style():
    assert number_to_words(14, style="ascii") == "o'n to'rt"


@pytest.mark.parametrize(
    ("n", "expected"),
    [
        (1, "birinchi"),
        (2, "ikkinchi"),
        (6, "oltinchi"),
        (20, "yigirmanchi"),
        (25, "yigirma beshinchi"),
        (1000, "minginchi"),
    ],
)
def test_ordinal(n, expected):
    assert ordinal_to_words(n) == expected


def test_decimal():
    assert decimal_to_words("3", "5") == "uch butun oʻndan besh"
    assert decimal_to_words("0", "25") == "nol butun yuzdan yigirma besh"


@pytest.mark.parametrize(
    ("src", "expected"),
    [
        ("2026-yil", "ikki ming yigirma oltinchi yil"),
        ("25-noyabrda", "yigirma beshinchi noyabrda"),
        ("5ta kitob", "beshta kitob"),
        ("1ta", "bitta"),
        ("5 ta olma", "beshta olma"),
        ("1 tadan", "bittadan"),
        ("5 tanga", "besh tanga"),
        ("21tadan", "yigirma bittadan"),
        ("8 ga", "sakkizga"),
        ("soat 7 da", "soat yettida"),
        ("94 larga", "toʻqson toʻrtlarga"),
        ("5 dan 3 ni", "beshdan uchni"),
        ("40 ga", "qirqqa"),
        ("50 gacha", "ellikkacha"),
        ("40ga", "qirqqa"),
        ("8 gap", "sakkiz gap"),
        ("3 dona", "uch dona"),
        ("15 000 soʻm", "oʻn besh ming soʻm"),
        ("15.000 soʻm", "oʻn besh ming soʻm"),
        ("1.000.000", "bir million"),
        ("3,5 kg", "uch butun oʻndan besh kg"),
        ("50% chegirma", "ellik foiz chegirma"),
        ("5%dan", "besh foizdan"),
        ("-5 daraja", "minus besh daraja"),
        ("10-15 kun", "oʻn-oʻn besh kun"),
        ("mp3", "mp3"),
        ("Gapim yoʻq.", "Gapim yoʻq."),
    ],
)
def test_expand_numbers(src, expected):
    assert expand_numbers(src) == expected


@pytest.mark.parametrize(
    ("src", "expected"),
    [
        ("yigirma besh ming soʻm toʻladim", "25 000 soʻm toʻladim"),
        ("yigirma beshinchi noyabr", "25-noyabr"),
        ("bir kishi beshta olma", "bir kishi 5 ta olma"),
        ("ming rahmat", "ming rahmat"),
        ("ikki ming yigirma olti yil", "2026 yil"),
        ("Bir million ikki yuz ming so'm.", "1 200 000 so'm."),
        ("birinchi navbatda", "birinchi navbatda"),
        ("o'n besh, yigirma", "15, 20"),
        ("besh besh", "besh besh"),
        # qo'shimchali sonlar hozircha o'zgartirilmaydi
        ("yigirma beshga boʻlinadi", "yigirma beshga boʻlinadi"),
    ],
)
def test_words_to_digits(src, expected):
    assert words_to_digits(src) == expected


def test_roundtrip():
    rng = random.Random(42)
    numbers = list(range(0, 2100)) + [rng.randrange(0, 10**13) for _ in range(2000)]
    for n in numbers:
        words = number_to_words(n)
        assert words_to_digits(words, keep_small=False, group_thousands=False) == str(n), words


def test_roundtrip_explicit_one():
    for n in (100, 125, 1000, 1999, 101000, 1_100_100):
        words = number_to_words(n, explicit_one=True)
        assert words_to_digits(words, keep_small=False, group_thousands=False) == str(n), words
