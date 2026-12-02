"""Apostroflarni yagona shaklga keltirish.

O'zbek lotin yozuvida bir xil tovush har xil belgilar bilan yoziladi:
``o'``, ``o`` ``, ``o‘``, ``oʻ``... Model o'qitish va WER hisoblash uchun
ularning hammasi bitta standart shaklga keltirilishi kerak.

Standart (rasmiy) shakl:

* ``oʻ``, ``gʻ`` — U+02BB (MODIFIER LETTER TURNED COMMA)
* tutuq belgisi ``maʼno`` — U+02BC (MODIFIER LETTER APOSTROPHE)

ASCII shakl: ``o'``, ``g'``, ``ma'no``.
"""

from __future__ import annotations

import re

OKINA = "ʻ"  # ʻ — oʻ, gʻ
TUTUQ = "ʼ"  # ʼ — tutuq belgisi

#: Turli klaviatura va manbalarda apostrof o'rnida uchraydigan belgilar.
APOSTROPHE_LIKE = "'`´‘’ʻʼʹʽʿ′‛"

STYLES = ("unicode", "ascii")

_AP = "[" + re.escape(APOSTROPHE_LIKE) + "]"
_LETTER = r"[^\W\d_]"

# o/O + apostrof + harf -> oʻ  (boʻlgan, oʻn, toʻqqiz, moʻʼtadil)
_O_RE = re.compile(r"([oO])" + _AP + r"(?=(?:" + _AP + r")?" + _LETTER + ")")
# g/G + apostrof -> gʻ, agar keyin harf kelsa (gʻisht) yoki so'z oxirida unli
# harfdan keyin kelsa (togʻ, bogʻ). "ming'" kabi qo'shtirnoq bilan adashmaslik
# uchun "ng" dan keyin almashtirilmaydi.
_G_RE = re.compile(
    r"(?<![nN])([gG])" + _AP + r"(?=" + _LETTER + ")"
    r"|(?<=[aeiouAEIOU" + OKINA + r"])([gG])" + _AP + r"(?!" + _LETTER + ")"
)
# harf + apostrof + harf -> tutuq belgisi (maʼno, sanʼat, sheʼr).
# o/g dan keyingi belgi yuqorida oʻ/gʻ ga aylangan, shuning uchun ular tashlab ketiladi.
_TUTUQ_RE = re.compile(r"(?<=" + _LETTER + r")(?<![oOgG])" + _AP + r"(?=" + _LETTER + ")")


def _g_repl(m: re.Match[str]) -> str:
    return (m.group(1) or m.group(2)) + OKINA


def normalize_apostrophes(text: str, style: str = "unicode") -> str:
    """Matndagi barcha apostrof variantlarini bitta shaklga keltiradi.

    >>> normalize_apostrophes("O`zbekiston bog'lari, ma'no")
    'Oʻzbekiston bogʻlari, maʼno'
    >>> normalize_apostrophes("Oʻzbekiston", style="ascii")
    "O'zbekiston"

    So'z ichida bo'lmagan apostroflar (qo'shtirnoq bo'lishi mumkin)
    o'zgartirilmaydi.
    """
    if style not in STYLES:
        raise ValueError(f"style {STYLES} dan biri bo'lishi kerak, berildi: {style!r}")
    text = _O_RE.sub(lambda m: m.group(1) + OKINA, text)
    text = _G_RE.sub(_g_repl, text)
    text = _TUTUQ_RE.sub(TUTUQ, text)
    if style == "ascii":
        text = to_ascii(text)
    return text


def to_ascii(text: str) -> str:
    """``ʻ`` va ``ʼ`` belgilarini oddiy ``'`` ga almashtiradi."""
    return text.replace(OKINA, "'").replace(TUTUQ, "'")
