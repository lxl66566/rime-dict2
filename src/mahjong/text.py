"""Text helpers for mahjong terms."""

from opencc import OpenCC

T2S = OpenCC("t2s")

# 习惯写法与日文汉字
VARIANTS = {"么": "幺", "帯": "带", "飜": "翻", "栄": "荣", "圏": "圈"}


def normalize(term: str) -> str:
    """繁转简，并统一异体写法"""
    term = T2S.convert(term)
    for old, new in VARIANTS.items():
        term = term.replace(old, new)
    return term
