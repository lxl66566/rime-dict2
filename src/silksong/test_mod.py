from .sources import _add, _valid


def test_valid():
    assert _valid("苔藓洞穴")
    assert _valid("蕾丝")
    # 地图数据中带数量后缀或末尾是限定词的标题不是名称
    assert not _valid("苔藓之母 ×2")
    assert not _valid("被风暴诅咒的")
    assert not _valid("灵丝轴碎片包补给站")


def test_add_split_location_title():
    terms: dict[str, int] = {}
    _add(terms, "沙克拉 - 骸底镇", 40)
    assert terms == {"沙克拉": 40, "骸底镇": 40}


def test_add_keeps_max_weight():
    terms = {"蕾丝": 60}
    _add(terms, "蕾丝", 100)
    _add(terms, "蕾丝", 30)
    assert terms == {"蕾丝": 100}
