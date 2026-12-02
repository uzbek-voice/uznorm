"""uznorm — o'zbek matnini normalizatsiya qilish (STT, TTS va baholash uchun)."""

from .apostrophe import OKINA, TUTUQ, normalize_apostrophes, to_ascii
from .normalize import normalize, normalize_for_wer
from .numbers import (
    decimal_to_words,
    expand_numbers,
    number_to_words,
    ordinal_to_words,
    words_to_digits,
)
from .translit import cyr_to_lat, has_cyrillic

__version__ = "0.1.0"

__all__ = [
    "OKINA",
    "TUTUQ",
    "cyr_to_lat",
    "decimal_to_words",
    "expand_numbers",
    "has_cyrillic",
    "normalize",
    "normalize_apostrophes",
    "normalize_for_wer",
    "number_to_words",
    "ordinal_to_words",
    "to_ascii",
    "words_to_digits",
]
