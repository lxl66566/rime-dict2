"""Collect Hollow Knight: Silksong terms from the official Chinese localisation and community map data."""

import json
import logging as log
import re
import tempfile
from pathlib import Path
from urllib.parse import quote

from ..utils import download_to

# 官方简中本地化（英文名 → 官方译名），由社区从 resources.assets 解密提取
# 地图数据（1898 个地点，名称已对齐官方译名）
BASE = "https://raw.githubusercontent.com/Sakura-pig/Silksong-InteractiveMap-zhCN/main/translations"
MAPDATA = "mapdata.zh-CN.修车组标准.json"
HEADERS = {"User-Agent": "rime-dict2/0.1 (https://github.com/lxl66566/rime-dict2)"}

CACHE = Path(tempfile.gettempdir()) / "rime-dict2-silksong"

CJK = re.compile(r"[\u4e00-\u9fff]+")
SEPARATOR = re.compile(r"\s+-\s+")

# 地图数据中收录的分类及其权重，未列出的分类（可破坏表面、上锁的门等）不收录
# 成就名取自官方本地化，地图数据的成就条目混有进度标记（如「已联结」），不收录
CATEGORY_WEIGHTS = {
    ("敌人", "Boss"): 100,
    ("装备", "能力"): 90,
    ("装备", "灵丝技艺"): 90,
    ("兴趣点", "兴趣点"): 80,
    ("装备", "徽记"): 70,
    ("装备", "工具"): 70,
    ("敌人", "笔记条目"): 60,
    ("兴趣点", "NPC"): 60,
    ("任务", "心愿"): 50,
    ("地点", "商贩"): 40,
    ("收集品", "纪念物"): 40,
    ("任务", "目标"): 30,
}
OFFICIAL_WEIGHT = 70

# 上游数据中的重复字符错误
STOP_TERMS = {"荒荒沼翼主主"}


def _fetch(name: str) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = download_to(
        f"{BASE}/{quote(name)}", CACHE / name, headers=HEADERS
    )
    return json.loads(path.read_text(encoding="utf-8"))


def _valid(term: str) -> bool:
    """名称由纯汉字组成，且长度适合输入法"""
    return (
        2 <= len(term) <= 8
        and CJK.fullmatch(term) is not None
        and not term.endswith("的")
        and term not in STOP_TERMS
    )


def _add(terms: dict[str, int], title: str, weight: int):
    """拆分形如「沙克拉 - 骸底镇」的标题，收录其中每个合法名称"""
    for part in SEPARATOR.split(title):
        part = part.strip()
        if _valid(part):
            terms[part] = max(terms.get(part, 0), weight)


def curated() -> dict[str, int]:
    """人工补充的常用名。每行：名称<TAB>权重"""
    terms: dict[str, int] = {}
    text = (Path(__file__).parent / "terms.txt").read_text(encoding="utf-8")
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        term, weight = line.split("\t")
        terms[term] = int(weight)
    return terms


def official_names() -> dict[str, int]:
    """官方简中本地化中的区域、敌人、NPC、物品与成就名"""
    terms: dict[str, int] = {}
    for name in _fetch("official_names.json").values():
        # 猎人日志中的描述条目同样以英文原文为键，由长度过滤排除
        if _valid(name):
            terms[name] = max(terms.get(name, 0), OFFICIAL_WEIGHT)
    return terms


def mapdata() -> dict[str, int]:
    """社区地图中的地点名，按分类取权重"""
    data = _fetch(MAPDATA)
    weights = {
        category["id"]: CATEGORY_WEIGHTS[(group["title"], category["title"])]
        for group in data["groups"]
        for category in group["categories"]
        if (group["title"], category["title"]) in CATEGORY_WEIGHTS
    }
    terms: dict[str, int] = {}
    for location in data["locations"]:
        weight = weights.get(location["category_id"])
        if weight is not None:
            _add(terms, location["title"], weight)
    log.debug(f"地图数据：{len(data['locations'])} 个地点")
    return terms
