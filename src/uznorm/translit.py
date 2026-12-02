"""Kirill yozuvidan lotin yozuviga o'tkazish (1995-yilgi rasmiy alifbo asosida).

Kontekstga bog'liq qoidalar:

* ``е`` — so'z boshida va unlidan (yoki ``ъ``/``ь`` dan) keyin ``ye``, aks holda ``e``
  (ер → yer, поезд → poyezd, мен → men).
* ``ц`` — so'z boshida va undoshdan keyin ``s``, unlidan keyin ``ts``
  (цирк → sirk, концерт → konsert, милиция → militsiya).
* ``ь`` — ``о`` dan oldin ``y`` (батальон → batalyon), boshqa joyda tushib qoladi.
* ``ъ`` — tutuq belgisi ``ʼ`` (маъно → maʼno).
* ``щ`` — ``sh``.
"""

from __future__ import annotations

from .apostrophe import OKINA, TUTUQ, to_ascii

_VOWELS = set("аеёиоуэюяўыАЕЁИОУЭЮЯЎЫ")

_BASE = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ж": "j", "з": "z",
    "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
    "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "x",
    "ч": "ch", "ш": "sh", "щ": "sh", "ы": "i", "э": "e", "ю": "yu",
    "я": "ya", "ё": "yo", "ў": "o" + OKINA, "қ": "q", "ғ": "g" + OKINA,
    "ҳ": "h", "ъ": TUTUQ, "ь": "",
    # quyidagilar kontekstga qarab cyr_to_lat ichida hal qilinadi
    "е": "e", "ц": "s",
}  # fmt: skip


def has_cyrillic(text: str) -> bool:
    """Matnda kirill harfi bormi."""
    return any("Ѐ" <= ch <= "ӿ" for ch in text)


def _is_letter(ch: str) -> bool:
    return ch.isalpha() and ch not in (OKINA, TUTUQ)


def _apply_case(src: str, out: str, prev: str, nxt: str) -> str:
    if not out or not src.isupper():
        return out
    # So'z to'liq katta harfda yozilganmi (ШАҲАР -> SHAHAR) yoki faqat bosh harfmi (Шаҳар -> Shahar)
    if (nxt and nxt.isalpha() and nxt.isupper()) or (prev and prev.isalpha() and prev.isupper()):
        return out.upper()
    return out[0].upper() + out[1:]


def cyr_to_lat(text: str, style: str = "unicode") -> str:
    """O'zbekcha kirill matnni lotin yozuviga o'tkazadi.

    >>> cyr_to_lat("Ўзбекистон Республикаси")
    'Oʻzbekiston Respublikasi'
    >>> cyr_to_lat("маъно", style="ascii")
    "ma'no"

    Lotin harflari, raqamlar va tinish belgilari o'zgarmaydi.
    """
    out: list[str] = []
    n = len(text)
    for i, ch in enumerate(text):
        low = ch.lower()
        if low not in _BASE:
            out.append(ch)
            continue
        prev = text[i - 1] if i > 0 else ""
        nxt = text[i + 1] if i + 1 < n else ""
        word_start = not prev or not _is_letter(prev)
        if low == "е":
            if word_start or prev in _VOWELS or prev.lower() in ("ъ", "ь"):
                lat = "ye"
            else:
                lat = "e"
        elif low == "ц":
            lat = "ts" if (not word_start and prev in _VOWELS) else "s"
        elif low == "ь":
            lat = "y" if nxt.lower() == "о" else ""
        else:
            lat = _BASE[low]
        out.append(_apply_case(ch, lat, prev, nxt))
    result = "".join(out)
    if style == "ascii":
        result = to_ascii(result)
    return result
