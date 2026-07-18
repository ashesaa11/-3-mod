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
| common/religion/religions | 1 (00_chaos.txt) | ThumbWar | ✓ |
| common/religion/doctrine_types | 7 | ThumbWar | ✓ |
| common/religion/holy_site_types | 3 | ThumbWar | ✓ |
| common/religion/religion_family_types | 8 | ThumbWar | ✓ |
| common/religion/religion_types | 56 | ThumbWar | ✓ |
| common/culture | 32 | ThumbWar | ✓ |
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
| gfx/interface/illustrations | 55 | Twar2 | 无 |
| localization/simp_chinese | 11 | Twar4 | 无 |
| gfx/map/map_object_data | 44 | 沙盒+自动生成 | ✓ |

### 6. .mod 文件 replace_path 配置
```
replace_path="common/bookmark_portraits"
replace_path="common/bookmarks"
replace_path="common/religion/religions"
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
- `thumb_name_l_simp_chinese.yml` 第28行有缩进错误（`l_simp_chinese:` 前有多余空格）
- 该文件中有 `Invalid character` 错误（特殊字符如 `é`, `ä`, `ü` 在 key name 中）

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
