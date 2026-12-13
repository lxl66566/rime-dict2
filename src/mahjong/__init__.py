import logging as log
from collections import defaultdict
from pathlib import Path

from ..utils import to_pinyin
from ..utils.var import OUTPUT, frontmatter
from ..word import Word
from . import sources
from .text import normalize

NAME = "Mahjong"

SOURCES = (
    sources.curated,
    sources.wikipedia_category,
    sources.wikipedia_yaku,
    sources.wikipedia_rules,
    sources.wikibooks,
)


def collect() -> dict[str, int]:
    """合并全部信源，同一术语取最大权重"""
    weights: dict[str, int] = defaultdict(int)
    for source in SOURCES:
        terms = source()
        log.info(f"{source.__name__}: {len(terms)} 条")
        for term, weight in terms.items():
            term = normalize(term)
            weights[term] = max(weights[term], weight)
    return weights


def main():
    weights = collect()

    words: list[Word] = []
    for term in sorted(weights, key=lambda t: (-weights[t], t)):
        pinyin = to_pinyin(term)
        if not pinyin:
            log.warning(f"无法提取拼音，跳过：{term}")
            continue
        words.append(Word(term, pinyin, weights[term]))
    log.info(f"去重后共 {len(words)} 条")

    output = list(OUTPUT)
    output.append(frontmatter(NAME))
    output.extend(map(str, words))
    Path(f"{NAME}.dict.yaml").write_text("\n".join(output) + "\n", encoding="utf-8")
    log.info(f"已在当前目录生成 {NAME}.dict.yaml")
