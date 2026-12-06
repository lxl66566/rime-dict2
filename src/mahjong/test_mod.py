from .sources import _first_cells, _iter_terms, _strip_markup
from .text import normalize, to_pinyin


def test_strip_markup():
    assert _strip_markup("{{lang|ja|[[斷么九]]}}") == "斷么九"
    assert _strip_markup("{{nihongo|三元牌|サンゲンパイ}}") == "三元牌"
    assert _strip_markup("[[海底 (麻将)|海底撈月]]") == "海底撈月"
    assert _strip_markup("'''燕返'''<br />立直食い") == "燕返\n立直食い"


def test_iter_terms():
    assert list(_iter_terms("'''三色同順'''<br />サンショク")) == ["三色同顺"]
    # 含有虚词或过长的片段不是术语
    assert list(_iter_terms("大明槓的表示方式")) == []


def test_first_cells():
    wikitext = """{|class="wikitable"
! 中文名稱
|-
| [[立直]]
| {{lang|ja|立直}}
|-
| '''燕返'''
| {{lang|ja|燕返し}}
|}"""
    assert list(_first_cells(wikitext)) == [" [[立直]]", " '''燕返'''"]


def test_normalize():
    assert normalize("一盃口") == "一杯口"
    assert normalize("斷么九") == "断幺九"
    assert normalize("混全帶幺九") == "混全带幺九"
    assert normalize("飜數") == "翻数"
    assert normalize("栄和") == "荣和"


def test_to_pinyin():
    assert to_pinyin("立直") == "li zhi"
    assert to_pinyin("幺九牌") == "yao jiu pai"
    assert to_pinyin("绿一色") == "lv yi se"
