from . import keep_ascii, to_pinyin


def test_keep_ascii():
    assert keep_ascii("中文") == ""
    assert keep_ascii("你好，Hello World! 🌍") == ",Hello World! "


def test_to_pinyin():
    assert to_pinyin("立直") == "li zhi"
    assert to_pinyin("幺九牌") == "yao jiu pai"
    assert to_pinyin("绿一色") == "lv yi se"
    assert to_pinyin("丝之歌") == "si zhi ge"
    # 字级默认读音与词不符的词
    assert to_pinyin("大黄蜂") == "da huang feng"
    assert to_pinyin("长爪") == "chang zhao"
    assert to_pinyin("风蚀长阶") == "feng shi chang jie"
