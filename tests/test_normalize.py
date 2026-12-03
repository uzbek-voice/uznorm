from uznorm import normalize, normalize_for_wer
from uznorm.cli import main


def test_normalize_keeps_case_and_punctuation():
    assert normalize("Ўзбекистон  bog`lari!") == "Oʻzbekiston bogʻlari!"


def test_normalize_ascii():
    assert normalize("Oʻzbekiston", apostrophe="ascii") == "O'zbekiston"


def test_wer_basic():
    assert (
        normalize_for_wer("Men 2026-yilda «O'zbekiston»ga bordim!")
        == "men ikki ming yigirma oltinchi yilda oʻzbekistonga bordim"
    )


def test_wer_equivalent_spellings():
    variants = [
        "Oʻzbekiston bogʻlari, 25 ta",
        "O'zbekiston bog'lari 25 ta",
        "ЎЗБЕКИСТОН БОҒЛАРИ — йигирма беш та",
        "o`zbekiston bog‘lari yigirma besh ta",
    ]
    results = {normalize_for_wer(v) for v in variants}
    assert results == {"oʻzbekiston bogʻlari yigirma beshta"}


def test_wer_canonical_numbers():
    same = [
        "150 000 soʻm",
        "bir yuz ellik ming soʻm",
        "yuz ellik ming soʻm",
        "Bir yuz ellik ming so'm.",
    ]
    assert len({normalize_for_wer(v) for v in same}) == 1
    assert normalize_for_wer("beshta") == normalize_for_wer("5 ta") == normalize_for_wer("besh ta")
    # qo'shimcha raqamdan ajratib yozilsa ham, so'zga qo'shib yozilsa ham bir xil
    for variants, expected in (
        (["8 ga", "8ga", "sakkizga", "sakkiz ga"], "sakkizga"),
        (["94 larga", "94larga", "toʻqson toʻrtlarga", "toʻqson toʻrt larga"], "toʻqson toʻrtlarga"),
        (["40 ga", "qirqqa", "qirq ga"], "qirqqa"),
    ):
        assert {normalize_for_wer(v) for v in variants} == {expected}
    assert normalize_for_wer("bir ming") == normalize_for_wer("ming") == "ming"
    # oddiy so'zlar o'zgarmaydi
    assert normalize_for_wer("bir kishi ming rahmat dedi") == "bir kishi ming rahmat dedi"
    assert normalize_for_wer("birinchi navbatda") == "birinchi navbatda"


def test_wer_without_canonical_numbers():
    assert normalize_for_wer("bir yuz", canonical_numbers=False) == "bir yuz"


def test_wer_quotes_and_hyphens():
    assert normalize_for_wer("'Salom' dedi ota-ona") == "salom dedi ota ona"


def test_wer_ascii():
    assert normalize_for_wer("Мен 25 ёшдаман", apostrophe="ascii") == "men yigirma besh yoshdaman"


def test_cli(capsys):
    assert main(["--mode", "wer", "Salom, 5ta!"]) == 0
    assert capsys.readouterr().out.strip() == "salom beshta"
