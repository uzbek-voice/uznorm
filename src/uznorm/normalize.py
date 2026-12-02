"""Yuqori darajadagi funksiyalar: o'qitish matni va WER uchun normalizatsiya."""

from __future__ import annotations

import re
import unicodedata

from .apostrophe import APOSTROPHE_LIKE, OKINA, TUTUQ, normalize_apostrophes, to_ascii
from .numbers import expand_numbers, words_to_digits
from .translit import cyr_to_lat, has_cyrillic

_WS_RE = re.compile(r"\s+")
# Harf, raqam, bo'sh joy va oʻ/tutuq belgisidan boshqa hamma narsa
_NON_WORD_RE = re.compile(r"[^\w\s" + OKINA + TUTUQ + r"]|_")
_STRAY_AP_RE = re.compile("[" + re.escape(APOSTROPHE_LIKE.replace(OKINA, "").replace(TUTUQ, "")) + "]")
_QUOTES_RE = re.compile('[«»"“”„‟‹›]')


def normalize(text: str, *, apostrophe: str = "unicode", latin: bool = True) -> str:
    """O'qitish va saqlash uchun matnni tozalaydi.

    Katta-kichik harflar va tinish belgilari saqlanadi. Bajariladigan ishlar:

    * Unicode NFC
    * kirill -> lotin (``latin=True`` bo'lsa)
    * apostroflarni yagona shaklga keltirish
    * ortiqcha bo'sh joylarni olib tashlash

    >>> normalize("Ўзбекистон  bog`lari")
    'Oʻzbekiston bogʻlari'
    """
    text = unicodedata.normalize("NFC", text)
    if latin and has_cyrillic(text):
        text = cyr_to_lat(text)
    text = normalize_apostrophes(text, style=apostrophe)
    return _WS_RE.sub(" ", text).strip()


def normalize_for_wer(text: str, *, apostrophe: str = "unicode", canonical_numbers: bool = True) -> str:
    """WER/CER hisoblashdan oldin ma'lumot va model natijasini bir xil shaklga keltiradi.

    Ikkala tomonga (reference va hypothesis) ham **bir xil** qo'llanishi kerak.

    * kirill -> lotin, apostroflar yagona shaklda
    * raqamlar so'zga (``25`` -> ``yigirma besh``)
    * sonlarning har xil aytilishi bitta shaklga (``bir yuz ellik`` = ``yuz ellik``,
      ``beshta`` = ``besh ta``) — ``canonical_numbers=False`` bilan o'chiriladi
    * kichik harflar
    * tinish belgilari va qo'shtirnoqlar olib tashlanadi, chiziqcha bo'sh joyga aylanadi

    >>> normalize_for_wer("Men 2026-yilda «O'zbekiston»ga bordim!")
    'men ikki ming yigirma oltinchi yilda oʻzbekistonga bordim'
    >>> normalize_for_wer("bir yuz ellik ming") == normalize_for_wer("150 000")
    True
    """
    text = unicodedata.normalize("NFC", text)
    if has_cyrillic(text):
        text = cyr_to_lat(text)
    text = expand_numbers(text)
    text = normalize_apostrophes(text)
    # Qo'shtirnoqlar bo'sh joysiz olib tashlanadi: «Oʻzbekiston»ga -> Oʻzbekistonga.
    # So'z ichida bo'lmagan apostroflar ham qo'shtirnoq hisoblanadi.
    text = _QUOTES_RE.sub("", text)
    text = _STRAY_AP_RE.sub("", text)
    text = text.lower()
    text = _NON_WORD_RE.sub(" ", text)
    text = _WS_RE.sub(" ", text).strip()
    if canonical_numbers:
        text = expand_numbers(words_to_digits(text, keep_small=False, group_thousands=False))
    if apostrophe == "ascii":
        text = to_ascii(text)
    return text
