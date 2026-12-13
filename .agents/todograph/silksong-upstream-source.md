---
id: silksong-upstream-source
description: Silksong 词库依赖第三方汉化仓库，需关注上游数据漂移与失效
status: open
priority: 2
type: task
tags: [silksong]
created_at: 2026-12-14T10:20:18.6258418Z
updated_at: 2026-12-14T10:20:18.6258418Z
---
当前来源为 Sakura-pig/Silksong-InteractiveMap-zhCN 的 official_names.json 与 mapdata.zh-CN.修车组标准.json，按 main 分支拉取并缓存在临时目录。

- 上游改名/删库会导致构建失败，需要备用来源或固定提交。
- 地图数据成就条目混有进度标记，已排除该分类；若上游修正可重新评估。
- 上游存在重复字符错误（荒荒沼翼主主），以 STOP_TERMS 兜底。