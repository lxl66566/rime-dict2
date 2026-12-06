"""Collect Japanese mahjong (riichi) terms from web sources."""

import hashlib
import json
import logging as log
import re
import tempfile
from pathlib import Path
from typing import Iterator
from urllib.parse import urlencode

from ..utils import download_to
from .text import normalize

WIKIPEDIA_API = "https://zh.wikipedia.org/w/api.php"
WIKIBOOKS_API = "https://zh.wikibooks.org/w/api.php"
HEADERS = {"User-Agent": "rime-dict2/0.1 (https://github.com/lxl66566/rime-dict2)"}

CACHE = Path(tempfile.gettempdir()) / "rime-dict2-mahjong"

# 由这些词构成的片段是叙述，不是术语
STOP_SUBSTRINGS = (
    "例子",
    "范例",
    "说明",
    "参考",
    "表示方式",
    "列表",
    "速算法",
    "不同",
    "依照",
    "牌型",
    "介绍",
    "简介",
    "方法",
    "规则",
    "限制",
    "条件",
    "速查表",
    "资料",
    "连结",
    "页面",
    "差异",
    "以上",
    "方式",
    "速记",
    "牌效率",
    "器具",
    "计算",
)
# 章节标题中的通用词
STOP_TERMS = {
    "优点",
    "缺点",
    "例题",
    "结论",
    "总结",
    "备注",
    "注释",
    "脚注",
    "概述",
    "概要",
    "简介",
    "防御",
    "速度",
    "观念",
    "复合",
    "道具",
    "术语",
    "目标",
    "基本点",
    "应得分数",
    "中文",
    "对对",
    "混一",
    "清一",
}
STOP_CHARS = set("的了是并与此那或为无按其之")

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]+")
SEPARATOR = re.compile(r"[/、，,；;：:·\s（）()\[\]“”\"'|]+")
QUOTED = re.compile(r"[「『]([^「」『』\n|]{2,10})[」』]")
BOLD = re.compile(r"'''(.+?)'''", re.S)


def _api(api: str, cache_name: str, **params) -> dict:
    """请求 MediaWiki API，结果缓存在临时目录"""
    CACHE.mkdir(parents=True, exist_ok=True)
    url = f"{api}?{urlencode(params)}"
    path = download_to(url, CACHE / cache_name, headers=HEADERS)
    return json.loads(path.read_text(encoding="utf-8"))


def _wikitext(api: str, page: str) -> str:
    cache_name = f"parse-{hashlib.md5(page.encode()).hexdigest()[:12]}.json"
    data = _api(
        api,
        cache_name,
        action="parse",
        page=page,
        prop="wikitext",
        format="json",
        formatversion=2,
        redirects=1,
    )
    if "parse" not in data:
        log.warning(f"页面不存在，跳过：{page}")
        return ""
    return data["parse"]["wikitext"]


def _first_argument(inner: str) -> str:
    """{{lang|ja|文本}} / {{nihongo|文本|...}} / {{link-ja|文本|...}} 取文本"""
    name, *args = inner.split("|")
    name = name.strip().lower()
    if name.startswith("lang") and len(args) > 1:
        return args[1]
    if name in ("nihongo", "link-ja") and args:
        return args[0]
    return ""


def _strip_markup(text: str) -> str:
    text = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    text = re.sub(r"<[^<>]+>", "\n", text)  # <br /> 等行内标签作为分隔
    text = re.sub(r"\{\{([^{}]*)\}\}", lambda m: _first_argument(m.group(1)), text)
    text = re.sub(r"-\{([^{}]*)\}-", r"\1", text)  # -{}- 繁简转换标记
    text = re.sub(r"\[\[[^|\]]*\|([^\]]*)\]\]", r"\1", text)
    text = re.sub(r"\[\[([^\]]*)\]\]", r"\1", text)
    text = re.sub(r"\[https?://[^\s\]]+\s*([^\]]*)\]", r"\1", text)
    return text.replace("'''", "").replace("''", "")


def _valid(term: str) -> bool:
    if not 2 <= len(term) <= 8:
        return False
    if not CJK.fullmatch(term):
        return False
    if term in STOP_TERMS:
        return False
    if STOP_CHARS.intersection(term):
        return False
    return not any(s in term for s in STOP_SUBSTRINGS)


def _iter_terms(text: str) -> Iterator[str]:
    """提取片段内的全部术语"""
    for part in SEPARATOR.split(_strip_markup(text)):
        part = normalize(part.strip())
        if _valid(part):
            yield part


def _clean_title(title: str) -> str:
    """去掉条目名中用于消歧的括号"""
    return re.sub(r"\s*[（(][^）)]*[）)]\s*$", "", title)


def _category_members(category: str) -> list[dict]:
    cache_name = f"cat-{hashlib.md5(category.encode()).hexdigest()[:12]}.json"
    data = _api(
        WIKIPEDIA_API,
        cache_name,
        action="query",
        list="categorymembers",
        cmtitle=category,
        cmlimit="500",
        cmtype="page|subcat",
        format="json",
        formatversion=2,
    )
    return data["query"]["categorymembers"]


def _walk_category(category: str, depth: int, seen: set[str]) -> Iterator[str]:
    """递归遍历分类下的条目"""
    if category in seen:
        return
    seen.add(category)
    for member in _category_members(category):
        if member["ns"] == 14 and depth > 0:
            yield from _walk_category(member["title"], depth - 1, seen)
        elif member["ns"] == 0:
            yield member["title"]


def _first_cells(wikitext: str) -> Iterator[str]:
    """提取 wikitext 每张表各行首个单元格"""
    in_table = False
    row_started = False
    for line in wikitext.splitlines():
        if line.startswith("{|"):
            in_table, row_started = True, True
        elif line.startswith("|}"):
            in_table = False
        elif in_table and line.startswith("|-"):
            row_started = False
        elif in_table and line.startswith("!"):
            row_started = True
        elif in_table and line.startswith("|") and not row_started:
            row_started = True
            yield line[1:]


def curated() -> dict[str, int]:
    """人工校对的常用术语"""
    terms: dict[str, int] = {}
    for line in (Path(__file__).parent / "terms.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        term, weight = line.split("\t")
        terms[term] = int(weight)
    return terms


def wikipedia_category() -> dict[str, int]:
    """维基百科 Category:日本麻将 下的条目标题"""
    terms: dict[str, int] = {}
    for title in _walk_category("Category:日本麻将", 2, set()):
        for term in _iter_terms(_clean_title(title)):
            terms[term] = max(terms.get(term, 0), 20)
    return terms


def wikipedia_yaku() -> dict[str, int]:
    """维基百科役种列表表格中的中文名称与引号别名"""
    terms: dict[str, int] = {}
    for page in ("日本麻將的和牌牌型列表", "日本麻將古役"):
        wikitext = _wikitext(WIKIPEDIA_API, page)
        for cell in _first_cells(wikitext):
            for term in _iter_terms(cell):
                terms[term] = max(terms.get(term, 0), 60)
        for quoted in QUOTED.findall(wikitext):
            for term in _iter_terms(quoted):
                terms[term] = max(terms.get(term, 0), 40)
    return terms


def wikipedia_rules() -> dict[str, int]:
    """维基百科规则类条目的术语定义（加粗）"""
    terms: dict[str, int] = {}
    for page in ("日本麻将规则", "日本麻雀", "立直", "副露", "懸賞牌", "流局"):
        wikitext = _wikitext(WIKIPEDIA_API, page)
        for chunk in BOLD.findall(wikitext):
            for term in _iter_terms(chunk):
                terms[term] = max(terms.get(term, 0), 30)
    return terms


def wikibooks() -> dict[str, int]:
    """维基教科书《日本麻將》的章节目录"""
    data = _api(
        WIKIBOOKS_API,
        "wikibooks-japanese-mahjong.json",
        action="query",
        list="allpages",
        apprefix="日本麻將",
        aplimit="500",
        format="json",
        formatversion=2,
    )
    pages = [page["title"] for page in data["query"]["allpages"]]

    terms: dict[str, int] = {}
    for page in pages:
        for part in page.split("/")[1:]:
            for term in _iter_terms(part):
                terms[term] = max(terms.get(term, 0), 30)
    return terms
