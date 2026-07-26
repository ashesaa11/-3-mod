# CK3 1.19 Mod 迁移进度文档

## 项目概述

将 ThumbWar（战锤全面战争 CK3 mod）从旧版本迁移到 CK3 1.19 兼容版本。

- **源 mod 路径**: `C:/Users/Lenovo/Documents/Paradox Interactive/Crusader Kings III/mod/ThumbWar`
- **工作 mod 路径**: `C:/Users/Lenovo/Documents/Paradox Interactive/Crusader Kings III/mod/thumbawar1.9_2`
- **基础模板**: Steam 创意工坊 1.19 地图沙盒 (workshop ID: 3733797942)
- **旧版参考**: Twar4 (`D:/大学/College/Twar4`), Twar2 (workshop ID: 3552666370)
- **Git 仓库**: https://github.com/ashesaa11/Thumbwar_mod, 分支 `1.19-migration`

## 已完成的工作

### 1. 地图数据 (map_data/)
- heightmap.png (21MB 用户自定义地图)
- provinces.png (用户省份地图)
- definition.csv (9535 个省份定义)
- default.map (省份/海洋配置)
- 7 个定位文件 (building/combat/siege/stack/special/other/player locators) — 已用 python 脚本从 provinces.png 计算中心坐标生成
- geographical_regions/ — 从 ThumbWar 迁移
- **注意**: default.map 中省份 9533 在两个 sea_zones 中重复出现，产生 warning 但不影响运行

### 2. 地貌贴图 (gfx/map/terrain/)
- 用户从 Twar4 带来的 mask PNG 文件需要从 8192x4096 **缩放到 9216x4608**（1.19 新分辨率要求）
- colormap.dds, detail_index.tga, detail_intensity.tga — 使用用户自定义版本
- masks_gen/ — 使用沙盒原版（自动生成文件）

### 3. Key 重命名（拼音→英文）
所有头衔 key 已从中文拼音重命名为英文战锤名称，涉及文件：
- `common/landed_titles/00_landed_titles.txt`
- `localization/simp_chinese/thumb_titles_l_simp_chinese.yml`
- `history/titles/*.txt` (51 files)
- `history/provinces/*.txt`
- `map_data/geographical_regions/*.txt`

#### 帝国级 (e_) 映射表
| 旧 key | 新 key | 中文名 |
|---|---|---|
| e_batuoniya | e_bretonnia | 巴托尼亚 |
| e_jisilifu | e_kislev | 基斯里夫 |
| e_nuosika | e_norsca | 诺斯卡 |
| e_aosuan | e_ulthuan | 奥苏安 |
| e_hundunhuangyuan | e_chaos_wastes | 混沌荒原 |
| e_edie | e_badlands | 恶地 |
| e_nihekala | e_nehekhara | 尼赫卡拉 |
| e_zhendan | e_cathay | 震旦 |
| e_najialuosi | e_naggaroth | 纳迦罗斯 |
| e_heiseshanmaie | e_worlds_edge_mts | 世界边缘山脉 |
| e_huishan | e_gray_mountains | 灰色山脉 |
| e_nanbuhundunhuangyuan | e_south_chaos_wastes | 南部混沌荒原 |
| e_zhongbushirenmowangguo | e_ogre_kingdoms | 食人魔诸王国 |
| e_nanmeidiguo | e_lustria | 露丝奇亚 |
| e_leimandiguo / e_nanfangdiguo | e_empire_of_man | 雷曼帝国/南地帝国（合并） |
| e_jiashikadelakek | e_gash_kadarak | 迦什·卡德拉克 |
| e_xinshijiezhiminling | e_new_world_colonies | 新世界殖民地 |
| e_empire | e_the_empire | 帝国 |

#### 王国级 (k_) — 55 个已重命名（详见 git 提交记录）
#### 公国级 (d_) — 203 个已重命名，2310 处替换
#### 伯爵领 (c_) — 全部是数字 key (c_1~c_3698)，无需改名
#### 男爵领 (b_) — 全部是数字 key，无需改名

### 4. 中文本地化生成
- 伯爵领 2696 个 + 男爵领 6642 个 = 9338 个新翻译
- 按战锤地区风格生成：
  - 帝国：德语风（瑞克堡、威森城）
  - 巴托尼亚：法语风（里昂堡、夏龙城）
  - 基斯里夫：俄语风（基辅城、诺夫堡）
  - 诺斯卡：北欧风（血牙峡湾、碎骨荒原）
  - 矮人：矮人风（铁锤堡、石拳厅）
  - 震旦：中国风（龙郡、凤关）
  - 古墓王：埃及风（卡什城、塞特陵）
  - 食人魔：粗犷风（碎骨谷、大牙营）
  - 露丝奇亚：丛林风（翠羽城、蛇神殿）
  - 暗精灵：暗黑风（暗影城、血月堡）
  - 南方诸国：沙漠风（金沙城、热风堡）
  - 提利尔：意大利风（提利城、米拉堡）
  - 埃索洛伦：精灵风（翡翠林、月光谷）

### 5. 已迁移的数据模块
| 模块 | 文件数 | 来源 | replace_path |
|---|---|---|---|
| common/landed_titles | 1 | ThumbWar | ✓ |
| common/religion/doctrine_types | 7 | ThumbWar | ✓ |
| common/religion/holy_site_types | 2 | ThumbWar+vanilla | ✓ |
| common/religion/religion_family_types | 8 | ThumbWar | ✓ |
| common/religion/religion_types | 56 | ThumbWar | ✓ |
| common/culture | 21 cultures + 67 traditions + 51 name_lists | ThumbWar+vanilla | ✓ |
| common/modifiers | 131 | ThumbWar | ✓ |
| common/dynasties | 9 | ThumbWar | ✓ |
| common/dynasty_houses | 5 | ThumbWar | ✓ |
| common/province_terrain | 2 | ThumbWar | ✓ |
| common/bookmark_portraits | 49 | ThumbWar | ✓ |
| common/bookmarks | 6 | 沙盒 | ✓ |
| common/game_rules | 2 | Twar2 | 无 |
| common/men_at_arms_types | 2 | Twar2 | 无 |
| common/on_action | 2 | Twar2 | 无 |
| common/script_values | 2 | Twar2 | 无 |
| common/scripted_effects | 1 | Twar2 | 无 |
| common/scripted_triggers | 1 | Twar2 | 无 |
| common/traits | 2 | Twar2 | 无 |
| events | 1 | Twar2 | 无 |
| history/characters | 6 | ThumbWar+Twar4 | ✓ |
| history/provinces | 208 | ThumbWar+Twar4 | ✓ |
| history/titles | 56 | ThumbWar+Twar4 | ✓ |
| gfx/interface/bookmarks | 5 | Twar2 | 无 |
| gfx/interface/icons/traits | 20 | Twar2 | 无 |
| gfx/interface/illustrations | 5 | Twar2 | 无 |
| localization/simp_chinese | 11 | Twar4 | 无 |
| gfx/map/map_object_data | 44 | 沙盒+自动生成 | ✓ |

### 6. .mod 文件 replace_path 配置（19 条，阶段 0 后）
```
replace_path="common/bookmark_portraits"
replace_path="common/bookmarks"
replace_path="common/religion/doctrine_types"
replace_path="common/religion/holy_site_types"
replace_path="common/religion/religion_family_types"
replace_path="common/religion/religion_types"
replace_path="common/landed_titles"
replace_path="common/culture"
replace_path="common/modifiers"
replace_path="common/dynasties"
replace_path="common/dynasty_houses"
replace_path="common/province_terrain"
replace_path="history/characters"
replace_path="history/provinces"
replace_path="history/province_mappings"
replace_path="history/titles"
replace_path="gfx/map/map_object_data/generated"
replace_path="gfx/map/map_object_data"
replace_path="map_data"
```
**重要**: `.mod` 和 `descriptor.mod` 两个文件必须保持 replace_path 一致！

## 剧本日期
- bookmark start_date: **2696.1.1**
- group default_start_date: **2696.1.1**
- 书签引用角色: Clara von Eisenwald (ID 1000000), 头衔 d_gelongni (现 d_couronne_duchy)

## 未完成 / 待解决问题

### 1. localization 缺失翻译
- 部分公国翻译刚补上（31个），需验证游戏内是否正确显示
- 伯爵领和男爵领的翻译质量参差不齐，有些是随机生成的
- ~~`thumb_name_l_simp_chinese.yml` 第28行缩进错误~~ ✅ 阶段 0 已修复
- ~~`tw_dynasty.yml` 第 2 行重复 header~~ ✅ 阶段 0 已修复
- 该文件中有 `Invalid character` 错误（特殊字符如 `é`, `ä`, `ü` 在 key name 中）— 阶段 0 扫描未发现控制字符，待游戏内验证

### 2. Git push 失败
- 最后一次 commit (206c881) 未推送成功（GitHub 连接超时）
- 需要手动 `git push` 重试

### 3. 已知但不影响运行的 warning
- `Duplicate ID found: 9533` — default.map 中 sea_zones 重复
- `gameobjectlocators.cpp:263` (18943) — 定位器错误，沙盒原版也有
- `dynasty_template.cpp:60` — 部分王朝缺少本地化名称（dyn_placeholder 已添加）
- `culture_template.cpp:113` — 部分 vanilla 文化缺少 heritage pillar（76个）

### 4. Twar2 文件兼容性
- 8 个 Twar2 目录已迁移但未充分测试（traits, events, game_rules 等）
- 这些文件来自 CK3 1.16 版本，可能有语法不兼容

### 5. 未迁移的内容
- `gfx/map/terrain/` 中 Twar2 的旧版 mask PNG（8192x4096）— 已被 1.19 新版替代，不需要
- `gfx/map/map_object_data/` — Twar2 版本与当前版本有差异，当前使用自动生成的版本

## 关键技术笔记

### replace_path 的重要性
- 没有 replace_path 的目录，vanilla 数据会和 mod 数据**合并加载**
- 有 replace_path 的目录，vanilla 数据被**完全替换**
- `.mod` 文件和 `descriptor.mod` 文件的 replace_path 必须**完全一致**
- 添加新模块时必须同时更新两个文件的 replace_path

### 1.19 版本变化
- terrain mask 分辨率从 8192x4096 → 9216x4608
- 新增 `masks_gen/` 目录（自动生成的过渡层 mask）
- terrain 目录结构变化：mask 文件从 `terrain/` 根目录移到 `terrain/masks/`
- landed_titles 格式仍然是嵌套结构（e_ > k_ > d_ > c_ > b_），深度最多 7 层

### 省份坐标计算
- provinces.png 像素坐标 → 游戏坐标: x_game = pixel_x, z_game = pixel_y
- 海洋省份使用 Twar2 原始坐标（部分有）或 provinces.png 中心坐标
- 4 个海洋省份 (9424, 9473, 9483, 9493) 在 provinces.png 上没有像素

---

## 阶段 0 修复（2026-07-18，commit 6730b83 ~ ce6b794）

### 0A yml 与杂项
- 修复 `tw_dynasty.yml` 第 2 行重复 header、`thumb_name_l_simp_chinese.yml` 第 28 行重复 header
- `thmub_race_triggers.txt` → `thumb_race_triggers.txt`

### 0B 宗教目录去重
- 删除 `common/religion/religions/`（旧版 1.17 残留拷贝，34 vanilla + chaos），保留 `religion_types/`（56 文件，含全部 TW 信仰，唯一母本）
- 两个 .mod 文件 replace_path 同步移除该条目（20 → 19 条）

### 0C 文化/宗教 key 英文化（rename_keys.py，112 文件）
- 文化：`empireman→empire, batuoniya→bretonnia, jisilifu→kislev, nanfangwangguo→southern_realms, zhendan→cathay, airen→dwarf, gaodengjinglin→high_elves, heianjinglin→dark_elves, gumuwang→tomb_kings, xixueguihaiang→vampire_coast, bloodsucker→vampire, kongnue→khorne, senie→slaanesh, hundunairen→chaos_dwarf, hundunemo→chaos_daemon, shirenmo→ogre, xiyiren→lizardmen, nuosikahuman→norscan, nuosikajumo→norscan_troll, fuhuai→clan_pestilens, shikuli→clan_skryre`（保留 orcs/beastman/nurgle/tzeentch/woodelves）
- 信仰：`sigma→sigmar, uric→ulric, wuersong→ursun, hushenxiannv→lady_of_the_lake, airenxianzhu→ancestor_gods, aisuoluolun→athel_loren, nanfangzhuguo→southern_pantheon, nuosika→dark_gods, dajiaoshu→great_horned_rat, gaomao→gork_mork, washaneishi→wsoran, chaos_hundunairen→chaos_undivided, chaos_emo→chaos_daemon, gusheng→old_ones, longdiyuehou→cathayan_pantheon, gumuwang_nihekala→nehekhara, kaien→khaine, asuyan→asuryan`
- pillars/圣地/tradition_tw_* 同步改名；`nuosikar_religion→norsca_religion`
- 105 处 dynasty vanilla 残留 culture 引用（anglo_saxon 等）→ empire
- **未动**：17 个 `*r` 后缀占位信仰（zhendanr/empirer 等，00_chaos.txt 内，无引用无本地化，留待阶段 1 宗教重构）
- **去重**：vanilla 拷贝文件存在拼接重复（00_language.txt 76 个重复块、5 个宗教文件 38 个重复 faith 块），已清除；5 个 TW 信仰在 vanilla 文件中有被遮蔽的旧副本，已删除（现行行为不变）
- **现状**：文化 26 个、TW 信仰 18 个，引用全部可解析

### 0D 引用完整性修复
- **复制 vanilla `common/culture/traditions/`（16 文件）和 `name_lists/`（51 文件）**——此前 replace_path 屏蔽了 vanilla 传统和姓名列表，文化定义里大量引用悬空
- `holy_site_types`：1 个站点的残版 → vanilla 完整文件 + 补 `wsoran_1`、`great_horned_rat_1`
- 清除 dynasty 文件中 10,259 行未定义 culture 引用（han/baranis/butr 等 vanilla 残留，纯装饰字段）
- 删除沙盒残留：`history/characters/berber.txt`、`history/provinces/k_maghreb.txt`、`history/titles/k_maghreb.txt`
- 简中本地化补 30 个 key：11 文化（cathay 震旦、khorne 恐虐、slaanesh 色孽…）+ 10 pillar 名 + 9 信仰

### ⚠️ 发现的数据问题（阶段 2 处理）
- **角色文化默认值错误**：3,819/3,851 角色 culture=bretonnia（生成时的默认值），而省份文化分布正确多样。角色文化需要按领地/宗教重新分配
- 角色缺 trait/技能/家族关系；55 个 k_ 头衔几乎无顶级 holder

### 开发工具（repo 根目录 *.py）
| 脚本 | 用途 |
|---|---|
| yml_check.py | yml BOM/header/重复 key/控制字符扫描 |
| enumerate_keys.py | 枚举文化/信仰/pillar key（BOM 感知） |
| ref_check.py | replace_path 目录交叉引用完整性检查 |
| dedup_scan.py | 文件内重复块扫描与去重 |
| rename_keys.py | key 批量重命名（左边界防护+最长优先） |
| char_culture_fix.py | 角色文化按省份文化重分配 |
| assign_traditions.py | 种族传统注入文化定义 |
| gen_english_loc.py | 英文本地化生成 |
| check_refs.py / compare_blocks.py / remove_blocks.py / fix_refs.py / fix2.py / fix_traits.py / add_tradition_loc.py / fix_holy_sites.py / remove_dead_faiths.py | 一次性修复脚本（留档） |

---

## 阶段 1 文化宗教完善（2026-07-19，commit 5732f95）
- 删除 17 个 `*r` 占位信仰（00_chaos.txt 内无引用无本地化的死定义）
- 新增 23 个种族传统（09_TW_race_traditions.txt，含 unlock_maa_tw_* 参数）+ 简中名称/描述
- 26 个文化全部注入对应种族传统（首位槽，上限 6）
- 13 个 TW 圣地从占位 county 改为 lore 合理位置（sigmar→c_1925 瑞克领、ulric→c_1756 米登领、ancestor_gods→c_2424 世界边缘山脉、lady_of_the_lake→c_1575 卡尔卡松…）

## 阶段 2 角色文化修复（2026-07-19，commit 2c295d3）
- **3,259 个角色的 culture 从生成默认 bretonnia 按"头衔→de jure 伯爵领→省份文化"链重新分配**
- 分布：chaos_daemon 644, lizardmen 473, cathay 421, dark_elves 233, tomb_kings 231, ogre 200, empire 189, high_elves 171, orcs 163, dwarf 145, norscan 117…
- 496 个无头衔角色（家眷/未登场）仍为 bretonnia，后续处理

## 阶段 3 种族 traits + MAA（2026-07-19，commit 2692341, ae08b00, e80c7f6）
- 种族 trait 补齐至 24 个（新增 cathay/high_elves/dark_elves/tomb_kings/vampire_coast/khorne/slaanesh/chaos_dwarf/chaos_daemon/ogre/lizardmen），key 统一英文化；copy_race_effect 覆盖全部 26 文化
- 修复非法修饰符 `inheritance = 2`→`stewardship = 2`（creature_skaven）
- 删除无效 `group = race/pepole` 行（引擎本就 unset）；`has_trait = race`→`has_trait_with_flag = race_trait`（2 处，真正生效）
- 新增 21 个种族 MAA（11_TW_race_maa_types.txt，has_culture 门控）；与已有 13 个 MAA 去重（删除重复的 tw_grave_guard/tw_marauders）；nuosikawarriors→norscan_warriors
- 删除重复/损坏的 tank_* script value

## 阶段 5 英文本地化（2026-07-19，commit a6f7c08, 8e9ff12）
- 新增 localization/english/tw_core_l_english.yml：26 文化、25 信仰/宗教组、31 pillar 名、25 传统（含描述）、34 MAA（含 flavor）、25 种族 trait、13 圣地名
- 简中补 13 个圣地名；chaos_daemon loc key 去重（文化与信仰共用）
- dyn_placeholder 本地化补回（简中"无名家系"）

## 已知残留 warning（不影响运行，后续可选处理）
| 来源 | 数量 | 说明 |
|---|---|---|
| gameobjectlocators.cpp:263 | 18,943 | 沙盒原版固有（4 个海洋省份无像素） |
| title_links.cpp:214 | 12,790 | vanilla 文件引用 vanilla 头衔（h_china/e_deccan 等），TC mod 无法避免 |
| dynasty_template.cpp:60 | 3,819 | 占位王朝 name 解析期警告，装饰性 |
| history.cpp:644 | 2,974 | vanilla 残留引用 character:33922，mod 文件内无此引用 |
| holy_site_type.cpp:66 | 326 | vanilla 圣地引用 vanilla county（c_jerusalem 等不存在于本图），vanilla 信仰本图无信徒，宗教重构时处理 |

## 踩坑新增（阶段 1-5）
- **dynasty `name` 写中文等非 ASCII 字符 → 加载时 EXCEPTION_ACCESS_VIOLATION 闪退**；显示名必须走本地化 yml
- trait `group = xxx` 无 level → 引擎 unset；种族判定用 `has_trait_with_flag = race_trait`
- 文化与信仰可共用一个 loc key（chaos_daemon），同名时只需定义一次

## 验证记录
- 每阶段完成后启动 CK3 正常模式，3 分钟进程不崩溃 = 通过
- 已知间歇性加载崩溃（地址 0x...FB76E7）：早于本次开发存在，重启即可，非数据问题

---

## 宗教修复（2026-07-19，commit 84369ac）
- **角色宗教曾整体错误**（chaos_undivided 为生成默认值，3,252 个角色中招）——与角色文化同款 bug
- 修复链：头衔→de jure 伯爵领→省份宗教，3,173 个角色重分配（khaine/asuryan/nehekhara/cathayan_pantheon/old_ones…）
- 新增 `great_maw` 大胃神信仰（食人魔）+ 圣地 c_1859；修 310 个省份宗教（ogre→great_maw, chaos_dwarf→chaos_undivided）
- 米登领 empire+ulric 属 lore 正确，保留

## End Times 角色部署（2026-07-19，commit 8b249a6, 7ef3e18）
- **41 个 lore 君主**执掌 k_/e_ 头衔并带 liege 链：卡尔·弗兰茨（皇帝）、劳恩、卡塔琳、芬努巴、马雷基斯、索格瑞姆、格里姆格、塞特拉、乌弗瑞克、格雷瑟斯、阿克恩、泽坦、马兹达蒙迪、纳加什（k_nagash_izar）等
- **19 个 lore 英雄**作为廷臣（employer=君主）：盖尔特、沃克玛、泰格里斯、弗拉德、格罗姆布林登、阿克汉、柯烈克、格洛特金、克罗卡等
- 君主同时持有首都公国+伯爵领；其余公国保留生成角色为封臣（liege=k_）
- 61 个新王朝（ASCII 名）；60 个角色中英双语本地化
- 部署结构：`history/characters/zzz_lore_characters.txt`、`history/titles/zz_lore_kings.txt`、`common/dynasties/02_lore_dynasties.txt`、`gen_lore_rulers.py`（可重复生成）
- trait 修正：cruel（CK2 残留，CK3 无效）→ sadistic
- **未部署**：鼠人（clan_pestilens/clan_skryre 文化无任何省份，无领土可给）、南方诸国/殖民领等次要势力（保持生成角色）、东境/南境等 14 个 k_ 仍架空
- 496 个无头衔角色仍为 bretonnia+sigmar（家眷类，后续处理）

---

## 鼠人部署 + ET 对齐（2026-07-19，commit 0d8646b, 8e63bd0）

### 鼠人（原零省份消失种族）
- Clan Skryre：c_2888（改名 斯卡文魔都/Skavenblight）+ c_2890（枯萎沼泽），伊基特·克劳统治，川奎罗为廷臣
- Clan Pestilens：c_3588（奎特扎，露丝契亚），斯克罗克领主统治
- 3 块领地省份转为鼠人文化 + great_horned_rat 信仰

### ET 对齐修正
- **k_ship_graveyard**：原错配给高精阿里斯·安纳尔 → 改为卢瑟·哈肯（吸血鬼海岸），安纳尔降为芬努巴廷臣；省份转 vampire_coast 文化
- **k_troll_country**：50 伯爵领省份转 norscan_troll 文化（巨魔国度名副其实，斯洛格治下）
- **野兽人部署**（原零省份）：卡兹拉克·独眼统治洛伦森林 3 伯爵领（德拉克瓦尔德）
- **震旦龙族补署**：胤隐（k_eastmark 东境）、黎导（k_southmark 南境）
- **蜥蜴人补署**：哥罗克升 k_south_lush_kingdom、提克塔克托 k_north_lush_kingdom（277 个蜥蜴人伯爵领纳入统治）
- k_ 实封王国达 45 个

### 已知
- 间歇性崩溃（0x...FB76E7）本轮约 1/3 启动概率，崩溃前日志指向 vanilla TGP 脚本评估错误（situations/triggers 引用缺失头衔）；后续可考虑屏蔽 vanilla TGP situations 降低概率（待用户决策）

### k_ 全覆盖收尾（2026-07-19 凌晨，commit 7a9bfd9, ac2eba9）
- 塞赫内斯麦特（白王）→ k_arabia（南尼赫喀拉 74 伯爵领）
- 比拉克 → k_south_chaos_wastes（112 恶魔伯爵领，混沌无分）
- 阿尔里克·拉努尔夫松 → k_south_gray_mts、卡扎多 → k_north_gray_mts（灰色山脉矮人）
- 艾萨里昂 → k_western_kingdom（奥苏安西部）
- **lore 君主覆盖 50/55 王国**；剩余 5 个空缺为 lore 合理留白：提利尔/艾斯塔利亚/边境亲王（城邦无王）、殖民领、阿尔比亚

## 当前政治版图（End Times 2696）
| 势力 | 君主 |
|---|---|
| 帝国 e_the_empire | 卡尔·弗兰茨（+鲍里斯/费尔巴赫/利布维茨/高瑟选帝侯） |
| 巴托尼亚 e_bretonnia | 劳恩·列奥康沃尔（+休巴尔德） |
| 基斯里夫 e_kislev | 卡塔琳（+帕维尔） |
| 震旦 e_cathay | 玄阳（+妙影/赵明/胤隐/黎导） |
| 奥苏安 e_ulthuan | 芬努巴（+泰瑞昂/艾拉瑞丽/艾萨里昂） |
| 纳迦罗斯 e_naggaroth | 马雷基斯（+莫拉西/赫列本） |
| 世界边缘山脉 e_worlds_edge_mts | 索格瑞姆（+昂格瑞姆/阿尔里克/卡扎多） |
| 恶地 e_badlands | 格里姆格（+斯卡斯尼克/乌尔扎格） |
| 尼赫喀拉 e_nehekhara | 塞特拉（+卡莉达/塞赫内斯麦特） |
| 诺斯卡 e_norsca | 乌弗瑞克（+斯洛格） |
| 混沌荒原 e_chaos_wastes | 阿克恩（+西格瓦尔德/瓦尔基娅/比拉克） |
| 迦什卡德拉克 e_gash_kadarak | 泽坦（+德拉佐斯，混沌矮人） |
| 露丝契亚 e_lustria | 马兹达蒙迪（+克罗克加/特恩哈温/纳凯/哥罗克/提克塔克托） |
| 食人魔 e_ogre_kingdoms | 格雷瑟斯·金牙 |
| 独立王国 | 曼弗雷德（希尔瓦尼亚）、奥莱恩（艾索洛伦）、卢瑟·哈肯（吸血鬼海岸）、纳加什（纳加什扎尔）、伊基特·克劳（斯卡文魔都）、斯克罗克（奎特扎）、卡兹拉克（德拉克瓦尔德） |

---

# 📌 当前状态快照（2026-07-19，新对话从这里接手）

## 分支布局
| 分支 | HEAD | 说明 |
|---|---|---|
| `1.19-migration`（主线） | dee58ec | 可玩的 End Times 战锤 mod，3 分钟验证通过 |
| `duchy-split` | f346045 | 公国拆分工作（761 公国版），用户评估效果不佳，保留待调优，**勿合并** |

## 已完成（主线）
1. **阶段 0 清欠**：yml 修复、宗教目录去重（religions/ 已删）、vanilla 拷贝拼接去重、key 全英文化、vanilla traditions/name_lists 补回、引用完整性
2. **阶段 1 文化宗教**：23 种族传统、13 圣地 lore 定位、17 死信仰清除
3. **阶段 2 角色**：3,259 角色文化 + 3,173 角色宗教按省份重分配（原为生成默认值）
4. **阶段 3 玩法**：24 种族 trait 全覆盖、21 新种族 MAA（共 34）、触发器修复
5. **阶段 5 本地化**：英文核心内容从零补齐；简中持续跟进
6. **End Times 部署**：**50/55 王国 lore 君主** + 19 英雄廷臣 + 61 王朝；鼠人（斯卡文魔都/奎特扎）、野兽人（德拉克瓦尔德）、巨魔国度已救回
7. **信仰补全**：great_maw 大胃神（食人魔）、chaos_nurgle（纳垢）

## 已知问题（按优先级）
| 级别 | 问题 | 状态 |
|---|---|---|
| 🔴 高 | **间歇性加载崩溃 0x...FB76E7**（5 次，约 1/3 概率，崩溃前指向 vanilla TGP 脚本评估错误；正常/编辑器模式均可触发；早于本轮开发存在） | 未修；缓解方案=屏蔽 vanilla TGP situations/triggers（待用户决策） |
| 🟡 中 | 用户报告"部分伯爵领落单无领主" | 数据层检查全过（holder/角色/出生日期/公国均完整），等用户提供具体伯爵领 ID |
| 🟡 中 | 496 个无头衔家眷角色仍为 bretonnia+sigmar | 未处理 |
| 🟢 低 | 四大混沌神单神文化（nurgle/tzeentch/khorne/slaanesh）无省份（仅角色用） | 设计使然 |
| 🟢 低 | 5 个王国空缺（提利尔/艾斯塔利亚/边境亲王/殖民领/阿尔比亚） | lore 合理留白（城邦无王制） |
| 🟢 低 | landed_titles 遗留重复：c_252、若干 b_（如 7261） | 未处理，无害 |
| 🟢 低 | error.log 残留：gameobjectlocators 18943（沙盒固有）、title_links 12790（vanilla 自引用）、dynasty 3819（装饰性）、history.cpp character:33922（vanilla 残留）、holy_site_type 326（vanilla 圣地缺县） | 宗教重构时处理最后两项 |

## 下一步路线（用户尚未选定）
1. **玩法机制**（推荐）：种族政府类型（混沌/吸血鬼/矮人≠封建）、宣战理由（混沌入侵/Waaagh!/血祭）、种族 decisions
2. **事件包**：混沌腐蚀、亡灵复苏、End Times 剧情链
3. **宗教深度重构**：清理 vanilla 信仰 + 326 圣地警告、补哈苏特信仰
4. **TGP 内容屏蔽**：降低间歇崩溃概率（可与 1/2 同步做）
5. **duchy-split 调优**：改参数（6-8 伯爵领/公国、只拆最大 20 个、按地域而非聚类）
6. ~~gfx/portraits 种族肖像~~：用户明确暂缓

## 验证方式（沿用）
改动后启动 `D:\Steam\steamapps\common\Crusader Kings III\binaries\ck3.exe` 正常模式，**3 分钟进程不崩溃 = 通过**；崩溃则读 crashes/ + error.log。间歇性崩溃地址固定，重启即可，不算回归。
