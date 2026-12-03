# uznorm

O'zbek matnini normalizatsiya qilish kutubxonasi: STT, TTS va modellarni baholash (WER) uchun.

[uzbek-voice](https://github.com/uzbek-voice) loyihasining bir qismi: o'zbek tili uchun ochiq va bepul nutq texnologiyalari.

## Nima qiladi

| Funksiya | Misol |
|---|---|
| Apostroflarni yagona shaklga keltirish | `o'`, `` o` ``, `o‘` → `oʻ`; `ma'no` → `maʼno` |
| Kirill → lotin | `Ўзбекистон` → `Oʻzbekiston`, `поезд` → `poyezd`, `концерт` → `konsert` |
| Raqam → so'z (TN) | `2026-yil 25-noyabr` → `ikki ming yigirma oltinchi yil yigirma beshinchi noyabr` |
| So'z → raqam (ITN) | `yigirma besh ming soʻm` → `25 000 soʻm` |
| WER uchun normalizatsiya | `«O'zbekiston»ga 5ta!` → `oʻzbekistonga beshta` |

Hech qanday tashqi kutubxonaga bog'liq emas. Python 3.10+.

## O'rnatish

```bash
pip install git+https://github.com/uzbek-voice/uznorm.git
```

## Foydalanish

```python
from uznorm import normalize, normalize_for_wer, words_to_digits, number_to_words

normalize("Ўзбекистон  bog`lari")  # 'Oʻzbekiston bogʻlari'
normalize("Oʻzbekiston", apostrophe="ascii")  # "O'zbekiston"

normalize_for_wer("Men 2026-yilda «O'zbekiston»ga bordim!")
# 'men ikki ming yigirma oltinchi yilda oʻzbekistonga bordim'

words_to_digits("yigirma beshinchi noyabr")  # '25-noyabr'
number_to_words(125)  # 'yuz yigirma besh'
number_to_words(125, explicit_one=True)  # 'bir yuz yigirma besh'
```

Buyruq qatori:

```bash
uznorm "Ўзбекистон bog'lari"
```

```bash
cat transcripts.txt | uznorm --mode wer --ascii
```

`--mode` qiymatlari: `clean` (tozalash), `wer` (baholash uchun), `tn` (raqam → so'z), `itn` (so'z → raqam).

## Qoidalar

### Apostroflar

Rasmiy shakl: `oʻ`, `gʻ` uchun **U+02BB** (`ʻ`), tutuq belgisi uchun **U+02BC** (`ʼ`).
ASCII shakl (`o'`, `ma'no`) ham qo'llab-quvvatlanadi (`apostrophe="ascii"`).

* `o`/`g` + apostrof + harf → `oʻ`/`gʻ`
* so'z oxirida unlidan keyingi `g'` → `gʻ` (`togʻ`, `bogʻ`)
* boshqa harflar orasidagi apostrof → tutuq (`maʼno`, `sanʼat`)
* so'z ichida bo'lmagan apostroflar (qo'shtirnoq) o'zgarmaydi

### Kirill → lotin

1995-yilgi rasmiy alifbo asosida. `е` so'z boshida va unlidan keyin `ye`, `ц` unlidan keyin `ts`, boshqa joyda `s`, `ъ` → `ʼ`, `щ` → `sh`.
O'zbekcha matn ichidagi ruscha so'zlar ham shu qoidalar bilan lotinga o'tkaziladi.

### Raqamlar

* `100` → `yuz`, `1000` → `ming` (`explicit_one=True` bo'lsa `bir yuz`, `bir ming`)
* `15 000` va `15.000` — ming ajratuvchi; `3,5` va `3.5` — o'nli kasr (`uch butun oʻndan besh`)
* `25-noyabr` → tartib son, `5ta` → `beshta`, `1ta` → `bitta`, `50%` → `ellik foiz`
* Raqamdan keyin bo'sh joy bilan yozilgan qo'shimcha songa qo'shiladi: `8 ga` va `8ga` → `sakkizga`, `94 larga` → `toʻqson toʻrtlarga`, `40 ga` → `qirqqa`. Shuning uchun WER'da `8 ga` va `sakkizga` bir xil hisoblanadi

### ITN cheklovlari (v0.1)

* Bitta so'zdan iborat 10 dan kichik sonlar va yolg'iz `yuz`/`ming` so'z holida qoladi (`bir kishi`, `ming rahmat`). O'chirish uchun `keep_small=False` bering.
* `-ga`, `-dan` kabi qo'shimchali sonlar (`yigirma beshga`) hozircha o'zgartirilmaydi.
* O'nli kasrlar (`butun`) va `minus` hali ITN'da yo'q.

## Ishlab chiqish

```bash
pip install -e '.[dev]'
```

```bash
pytest
```

```bash
ruff check . && ruff format --check .
```

Hissa qo'shish: [CONTRIBUTING.md](CONTRIBUTING.md).

## Litsenziya

MIT

---

## English

`uznorm` normalizes Uzbek text for speech recognition, speech synthesis and WER evaluation:
apostrophe unification (`oʻ`, `gʻ`, `ʼ`), Cyrillic → Latin transliteration, number verbalization
(TN) and inverse text normalization (ITN). Pure Python, no dependencies. MIT licensed.
