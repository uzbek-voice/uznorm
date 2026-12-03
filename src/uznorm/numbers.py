"""Raqamlar: ``25`` <-> ``yigirma besh``.

* :func:`number_to_words`, :func:`ordinal_to_words`, :func:`decimal_to_words` —
  raqamni so'z bilan yozish (TN, TTS va WER uchun).
* :func:`expand_numbers` — matndagi barcha raqamlarni so'zga aylantiradi.
* :func:`words_to_digits` — matndagi so'z bilan aytilgan sonlarni raqamga
  aylantiradi (ITN, STT natijasini chiroyli ko'rsatish uchun).

Ichki shakl rasmiy apostroflardan foydalanadi (``oʻn``, ``toʻrt``);
``style="ascii"`` berilsa ``o'n``, ``to'rt`` qaytariladi.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .apostrophe import OKINA, normalize_apostrophes, to_ascii

_O = "o" + OKINA

ONES = ["nol", "bir", "ikki", "uch", f"t{_O}rt", "besh", "olti", "yetti", "sakkiz", f"t{_O}qqiz"]
TENS = {
    1: f"{_O}n", 2: "yigirma", 3: f"{_O}ttiz", 4: "qirq", 5: "ellik",
    6: "oltmish", 7: "yetmish", 8: "sakson", 9: f"t{_O}qson",
}  # fmt: skip
HUNDRED = "yuz"
SCALES = [(10**12, "trillion"), (10**9, "milliard"), (10**6, "million"), (1000, "ming")]
MAX_VALUE = 10**15 - 1

_VOWELS = set("aeiou")


def _style(text: str, style: str) -> str:
    return to_ascii(text) if style == "ascii" else text


def _below_thousand(n: int, explicit_one: bool) -> list[str]:
    words: list[str] = []
    hundreds, rest = divmod(n, 100)
    if hundreds:
        if hundreds > 1 or explicit_one:
            words.append(ONES[hundreds])
        words.append(HUNDRED)
    tens, ones = divmod(rest, 10)
    if tens:
        words.append(TENS[tens])
    if ones:
        words.append(ONES[ones])
    return words


def _int_words(n: int, explicit_one: bool) -> list[str]:
    if n < 0:
        return ["minus", *_int_words(-n, explicit_one)]
    if n == 0:
        return [ONES[0]]
    if n > MAX_VALUE:
        raise ValueError(f"{n} juda katta (maksimum {MAX_VALUE})")
    words: list[str] = []
    for value, name in SCALES:
        q, n = divmod(n, value)
        if not q:
            continue
        if q == 1 and value == 1000 and not explicit_one:
            words.append(name)  # 1000 -> "ming"
        elif q == 1:
            words += [ONES[1], name]  # "bir million"
        else:
            words += [*_below_thousand(q, explicit_one), name]
    if n:
        words += _below_thousand(n, explicit_one)
    return words


def number_to_words(n: int, *, explicit_one: bool = False, style: str = "unicode") -> str:
    """Butun sonni so'z bilan yozadi.

    >>> number_to_words(2026)
    'ikki ming yigirma olti'
    >>> number_to_words(125)
    'yuz yigirma besh'
    >>> number_to_words(125, explicit_one=True)
    'bir yuz yigirma besh'

    ``explicit_one=True`` bo'lsa 100 va 1000 oldidan ``bir`` qo'shiladi
    (rasmiy hujjatlardagi kabi). Million va undan kattasi doim ``bir`` bilan.
    """
    return _style(" ".join(_int_words(n, explicit_one)), style)


def _ordinal_suffix(word: str) -> str:
    return "nchi" if word[-1] in _VOWELS else "inchi"


def ordinal_to_words(n: int, *, explicit_one: bool = False, style: str = "unicode") -> str:
    """Tartib sonni so'z bilan yozadi.

    >>> ordinal_to_words(2)
    'ikkinchi'
    >>> ordinal_to_words(25)
    'yigirma beshinchi'
    """
    words = _int_words(n, explicit_one)
    words[-1] = words[-1] + _ordinal_suffix(words[-1])
    return _style(" ".join(words), style)


def decimal_to_words(integer: str, fraction: str, *, style: str = "unicode") -> str:
    """O'nli kasrni so'z bilan yozadi: ``3,25`` -> ``uch butun yuzdan yigirma besh``.

    >>> decimal_to_words("3", "5")
    'uch butun oʻndan besh'
    """
    whole = number_to_words(int(integer))
    denominator = number_to_words(10 ** len(fraction))
    numerator = number_to_words(int(fraction))
    return _style(f"{whole} butun {denominator}dan {numerator}", style)


# ---------------------------------------------------------------------------
# Matndagi raqamlarni so'zga aylantirish (TN)
# ---------------------------------------------------------------------------

_SPACE_GROUP = r"\d{1,3}(?:[   ]\d{3})+(?!\d)"
_DOT_GROUP = r"\d{1,3}(?:\.\d{3}){2,}(?!\d)"
# Raqamdan keyin bo'sh joy bilan yozilgan qo'shimchalar: "5 ta", "8 ga", "94 larga"
_SPACED_SUFFIXES = (
    "ta|tadan|tasi|taga|tani|tagacha|tacha"
    "|ga|gacha|da|dagi|dan|ni|ning"
    "|lar|larga|largacha|larda|lardagi|lardan|larni|larning"
)
_NUM_RE = re.compile(
    r"(?<![\w.,])(?P<sign>[-−](?=\d))?"
    r"(?P<int>" + _SPACE_GROUP + "|" + _DOT_GROUP + r"|\d+)"
    r"(?:(?P<sep>[.,])(?P<frac>\d+))?"
    r"(?P<pct>\s?%)?"
    r"(?P<ord>-(?=[^\W\d_]|\s|$))?"
    r"(?P<suf>[^\W\d_]*)"
    # "5 ta" ham "beshta", "8 ga" ham "sakkizga" deb o'qiladi
    r"(?P<spaced>(?<=\d)\s+(?:" + _SPACED_SUFFIXES + r")(?![^\W\d_]))?"
)


def _attach(words: str, suffix: str) -> str:
    """Qo'shimchani songa qo'shadi: ``qirq`` + ``ga`` -> ``qirqqa``, ``ellik`` + ``gacha`` -> ``ellikkacha``."""
    if suffix[:1].lower() == "g" and words[-1:] in ("k", "q"):
        suffix = words[-1] + suffix[1:]
    return words + suffix


def _expand_match(m: re.Match[str]) -> str:
    digits = re.sub(r"[   .]", "", m.group("int"))
    sep, frac = m.group("sep"), m.group("frac")
    if sep == "." and frac is not None and len(frac) == 3:
        # "15.000" — ming ajratuvchi nuqta (o'nli kasr emas)
        digits, sep, frac = digits + frac, None, None
    value = int(digits)
    if m.group("sign"):
        value = -value
    if frac is not None:
        words = decimal_to_words(str(value), frac)
    elif m.group("ord"):
        words = ordinal_to_words(value)
    else:
        words = number_to_words(value)
    if m.group("pct"):
        words += " foiz"
    suffix = m.group("suf") or (m.group("spaced") or "").strip()
    if m.group("ord"):
        # "25-noyabr" -> "yigirma beshinchi noyabr"
        return words + (" " + suffix if suffix else "")
    if suffix.lower().startswith("ta") and (words == "bir" or words.endswith(" bir")):
        words = words[:-3] + "bit"  # 1ta -> bitta, 21ta -> yigirma bitta
    return _attach(words, suffix)


def expand_numbers(text: str, style: str = "unicode") -> str:
    """Matndagi raqamlarni so'z bilan almashtiradi.

    >>> expand_numbers("2026-yil 25-noyabrda 5ta kitob 15 000 so'm")
    "ikki ming yigirma oltinchi yil yigirma beshinchi noyabrda beshta kitob oʻn besh ming so'm"
    """
    return _style(_NUM_RE.sub(_expand_match, text), style)


# ---------------------------------------------------------------------------
# So'z bilan aytilgan sonlarni raqamga aylantirish (ITN)
# ---------------------------------------------------------------------------

_KIND_ZERO, _KIND_ONE, _KIND_TEN, _KIND_HUNDRED, _KIND_SCALE = range(5)

_WORDS: dict[str, tuple[int, int]] = {ONES[0]: (0, _KIND_ZERO)}
_WORDS.update({w: (i, _KIND_ONE) for i, w in enumerate(ONES) if i})
_WORDS.update({w: (i * 10, _KIND_TEN) for i, w in TENS.items()})
_WORDS[HUNDRED] = (100, _KIND_HUNDRED)
_WORDS.update({name: (value, _KIND_SCALE) for value, name in SCALES})

_PUNCT_EDGE = re.compile(r"^(\W*)(.*?)(\W*)$", re.S)

# Yolg'iz kelganda boshqa ma'noga ham ega so'zlar: "ming rahmat", "yuz ifodasi"
_AMBIGUOUS_SINGLE = {HUNDRED, "ming"}


@dataclass
class _Token:
    lead: str
    core: str  # kichik harfli, rasmiy apostrofli
    trail: str
    raw: str


def _tokenize(text: str) -> list[_Token]:
    tokens = []
    for raw in text.split():
        lead, core, trail = _PUNCT_EDGE.match(raw).groups()  # type: ignore[union-attr]
        core_n = normalize_apostrophes(core.lower())
        tokens.append(_Token(lead, core_n, trail, raw))
    return tokens


def _strip_suffix(core: str) -> tuple[str, str] | None:
    """``beshinchi`` -> (``besh``, ``ord``), ``uchta`` -> (``uch``, ``ta``)."""
    if core == "bitta":
        return ONES[1], "ta"
    for suf, kind in (("inchi", "ord"), ("nchi", "ord"), ("ta", "ta")):
        if core.endswith(suf) and core[: -len(suf)] in _WORDS:
            return core[: -len(suf)], kind
    return None


class _Number:
    """So'z ketma-ketligidan sonni yig'adi va grammatikani tekshiradi."""

    def __init__(self) -> None:
        self.total = 0
        self.group = 0
        self.last: int | None = None
        self.last_scale: int | None = None
        self.count = 0

    def can_feed(self, word: str) -> bool:
        snapshot = (self.total, self.group, self.last, self.last_scale, self.count)
        ok = self.feed(word)
        self.total, self.group, self.last, self.last_scale, self.count = snapshot
        return ok

    def feed(self, word: str) -> bool:
        if word not in _WORDS:
            return False
        value, kind = _WORDS[word]
        last = self.last
        if kind == _KIND_ZERO or last == _KIND_ZERO:
            if self.count:
                return False
        elif kind == _KIND_ONE:
            if last == _KIND_ONE:
                return False
            self.group += value
        elif kind == _KIND_TEN:
            if last in (_KIND_ONE, _KIND_TEN):
                return False
            self.group += value
        elif kind == _KIND_HUNDRED:
            if last == _KIND_ONE and self.group < 10:
                self.group *= 100
            elif last in (None, _KIND_SCALE):
                self.group = 100
            else:
                return False
        elif kind == _KIND_SCALE:
            if self.last_scale is not None and value >= self.last_scale:
                return False
            self.total += (self.group or 1) * value
            self.group = 0
            self.last_scale = value
        self.last = kind
        self.count += 1
        return True

    @property
    def value(self) -> int:
        return self.total + self.group


def _format_int(n: int, group_thousands: bool) -> str:
    if group_thousands and n >= 10000:
        return f"{n:,}".replace(",", " ")
    return str(n)


def _starts_with_number_word(core: str, num: _Number) -> bool:
    """``beshga``, ``mingdan`` kabi qo'shimchali son so'zi davom etadimi."""
    return any(core.startswith(w) and core != w and num.can_feed(w) for w in _WORDS)


def words_to_digits(text: str, *, keep_small: bool = True, group_thousands: bool = True) -> str:
    """So'z bilan aytilgan sonlarni raqamga aylantiradi.

    >>> words_to_digits("yigirma besh ming soʻm toʻladim")
    '25 000 soʻm toʻladim'
    >>> words_to_digits("yigirma beshinchi noyabr")
    '25-noyabr'
    >>> words_to_digits("bir kishi beshta olma")
    'bir kishi 5 ta olma'

    * ``keep_small=True``: bitta so'zdan iborat 10 dan kichik sonlar, shuningdek
      yolg'iz ``yuz`` va ``ming`` so'zligicha qoladi (``bir kishi``, ``ming rahmat``).
      ``-ta`` qo'shimchali sonlar bundan mustasno.
    * ``-ga``, ``-dan`` kabi boshqa qo'shimchali sonlar hozircha o'zgartirilmaydi.
    """
    tokens = _tokenize(text)
    out: list[str] = []
    i = 0
    while i < len(tokens):
        num = _Number()
        j = i
        suffix_kind: str | None = None
        while j < len(tokens):
            tok = tokens[j]
            if j > i and tok.lead:
                break
            if num.feed(tok.core):
                j += 1
                if tok.trail:
                    break
                continue
            stripped = _strip_suffix(tok.core)
            if stripped and num.feed(stripped[0]):
                suffix_kind = stripped[1]
                j += 1
            break
        consumed = j - i
        if consumed == 0:
            out.append(tokens[i].raw)
            i += 1
            continue
        # Son qo'shimchali so'z bilan davom etsa (yigirma beshga) — tegmaymiz
        if (
            suffix_kind is None
            and j < len(tokens)
            and not tokens[j - 1].trail
            and not tokens[j].lead
            and _starts_with_number_word(tokens[j].core, num)
        ):
            out.extend(t.raw for t in tokens[i : j + 1])
            i = j + 1
            continue
        value = num.value
        if (
            keep_small
            and consumed == 1
            and suffix_kind != "ta"
            and (value < 10 or tokens[i].core in _AMBIGUOUS_SINGLE)
        ):
            out.append(tokens[i].raw)
            i += 1
            continue
        digits = _format_int(value, group_thousands)
        lead, trail = tokens[i].lead, tokens[j - 1].trail
        if suffix_kind == "ord":
            if not trail and j < len(tokens) and not tokens[j].lead:
                # "beshinchi noyabr" -> "5-noyabr"
                out.append(f"{lead}{digits}-{tokens[j].raw}")
                i = j + 1
                continue
            out.append(f"{lead}{digits}-{trail}")
        elif suffix_kind == "ta":
            out.append(f"{lead}{digits} ta{trail}")
        else:
            out.append(f"{lead}{digits}{trail}")
        i = j
    return " ".join(out)
