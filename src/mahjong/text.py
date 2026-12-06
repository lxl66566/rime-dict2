"""Text helpers for mahjong terms."""

import unicodedata

from opencc import OpenCC
from pypinyin import lazy_pinyin

T2S = OpenCC("t2s")

# 习惯写法与日文汉字
VARIANTS = {"么": "幺", "帯": "带", "飜": "翻", "栄": "荣", "圏": "圈"}


def normalize(term: str) -> str:
    """繁转简，并统一异体写法"""
    term = T2S.convert(term)
    for old, new in VARIANTS.items():
        term = term.replace(old, new)
    return term


def to_pinyin(term: str) -> str:
    """转写为无声调拼音，ü 按普通字母处理"""
    syllables = []
    for syllable in lazy_pinyin(term):
        ascii_letters = "".join(
            c
            for c in unicodedata.normalize("NFKD", syllable)
            if c.isascii() and c.isalpha()
        )
        if ascii_letters:
            syllables.append(ascii_letters)
    return " ".join(syllables)
