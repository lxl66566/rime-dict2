---
id: mahjong-pinyin-overrides
description: 为日麻多音字补充拼音覆盖表
status: open
priority: 2
type: task
tags: [mahjong]
created_at: 2026-12-06T06:06:55.7082902Z
updated_at: 2026-12-14T10:20:18.6225268Z
---
pypinyin 按默认读音转写，和牌、三家和了等词可能不符合玩家习惯读法。若出现实际输入不便，可在 mahjong/text.py 增加术语级读音覆盖。

2026-12-14: `src/utils/__init__.py` 已有词级读音覆盖表（`load_phrases_dict`），日麻术语可直接补充进去。