# AGENTS.md — CK3 1.19 Mod 开发指导

本文档是给 AI agent 阅读的开发约束和指导。修改 mod 前**必须先读本文档**。每次踩坑后**必须更新本文档**。

## 项目概述

CK3 战锤奇幻全面转换 mod，从 ThumbWar（1.17）迁移到 CK3 1.19 兼容版本。

- **工作区**: `C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\thumbawar1.9_2`
- **原 mod（只读参考）**: `C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\mod\ThumbWar`
- **旧版参考**: `D:\大学\College\Twar4`（Twar4）, Twar2 (Steam workshop ID: 3552666370)
- **沙盒模板**: Steam workshop ID: 3733797942（1.19 地图沙盒，作为基础模板）
- **Vanilla 游戏**: `D:\Steam\steamapps\common\Crusader Kings III`
- **Git**: https://github.com/ashesaa11/Thumbwar_mod, 分支 `1.19-migration`
- **进度文档**: `MIGRATION_PROGRESS.md`（详细的迁移进度和映射表）

## ⚠️ 核心约束（必须遵守）

### 1. replace_path 机制
**这是最重要的概念，不理解这个就会反复踩坑。**

- `replace_path` 定义在 `.mod` 和 `descriptor.mod` 两个文件中，**必须保持完全一致**
- 有 `replace_path` 的目录：vanilla 数据被**完全替换**，只加载 mod 文件
- 没有 `replace_path` 的目录：vanilla 数据和 mod 数据**合并加载**
- **踩坑记录**：replace_path 丢失过多次（原因不明，可能是文件被覆盖），导致 vanilla 数据和 mod 数据混合加载引发崩溃。**每次修改文件后都要检查 replace_path 是否完整**
- 添加新模块时，必须**同时更新** `.mod` 和 `descriptor.mod` 的 replace_path

当前 replace_path 列表（19条）:
```
common/bookmark_portraits, common/bookmarks,
common/religion/doctrine_types,
common/religion/holy_site_types, common/religion/religion_family_types,
common/religion/religion_types, common/landed_titles,
common/culture, common/modifiers, common/dynasties,
common/dynasty_houses, common/province_terrain,
history/characters, history/provinces, history/province_mappings,
history/titles, gfx/map/map_object_data/generated,
gfx/map/map_object_data, map_data
```
注意：`common/religion/religions` 已于阶段 0 删除（旧版重复目录，1.19 规范只用 `religion_types/`），不要再加回。

### 2. 本地化文件格式
- 所有 `.yml` 文件**必须**使用 **UTF-8 BOM** 编码（文件头 `EF BB BF`）
- 文件首行必须是 `l_simp_chinese:` 或 `l_english:`，**不能有任何前导空格**
- 使用 Python 读写时必须指定 `encoding='utf-8-sig'`
- **踩坑记录**：`thumb_name_l_simp_chinese.yml` 第 28 行 `l_simp_chinese:` 前有多余空格，导致引擎无法正确解析整个文件

### 3. 头衔 Key 命名规范
- **已完成重命名**：帝国(e_)、王国(k_)、公国(d_) 的 key 已从拼音改为英文战锤名称
- **伯爵领和男爵领**：使用数字 key（c_1~c_3698, b_1~b_9412），无需改名
- 新增头衔时：帝国/王国/公国用英文战锤名称，伯爵领/男爵领用数字 ID
- 详细映射表见 `MIGRATION_PROGRESS.md`
- **文化/信仰 key 也已英文化**（阶段 0 完成）：如 `empireman→empire`、`sigma→sigmar`、`hushenxiannv→lady_of_the_lake`。新增文化/信仰/pillar/圣地 key 一律用英文战锤名称，禁止再用拼音
- 例外：17 个 `*r` 后缀占位信仰（zhendanr 等，00_chaos.txt 内，无引用）仍为拼音，留待宗教重构时处理

### 4. 1.19 版本技术变化
- **Terrain mask 分辨率**: 从 8192×4096 → **9216×4608**（必须缩放，否则闪退）
- **Terrain 目录结构**: mask PNG 从 `terrain/` 根目录移到 `terrain/masks/`
- **新增 `masks_gen/`**: 自动生成的过渡层 mask，使用沙盒原版即可
- **landed_titles 格式**: 仍然是嵌套结构（e_ > k_ > d_ > c_ > b_），最大深度 7 层
- **男爵领**: 1.19 的 vanilla landed_titles 仍然包含男爵领定义

### 5. 地图定位文件（Locators）
- 7 个定位文件: building, combat, siege, stack, special_building, other_stack, player_stack
- 坐标从 `provinces.png` 计算: `x_game = pixel_x, z_game = pixel_y`
- 海洋省份优先使用 Twar2 原始坐标（部分有），其余用 provinces.png 中心坐标
- 4 个海洋省份 (9424, 9473, 9483, 9493) 在地图上无像素，无法定位

### 6. 修改前必须检查
- **永远不要一次性批量迁移所有文件**。逐个模块迁移，每次迁移后让用户验证
- 修改 `.mod` 或 `descriptor.mod` 后，检查 replace_path 是否完整
- 修改本地化文件后，检查 BOM 和 header 格式
- 批量替换 key 时，按 key 长度从长到短排序，避免部分匹配

## 踩坑记录

### 崩溃排查流程
1. 先检查 `crashes/` 目录最新崩溃的 `exception.txt`，记录崩溃地址
2. **读崩溃文件夹内的 `logs/game.log`**（不只是全局 error.log），过滤掉已知非阻塞错误，看崩溃前最后出现的错误类型
3. **相同崩溃地址 = 相同原因**，不同地址 = 不同原因
4. 错误数量不是关键——117K 错误可能不崩溃，8K 错误可能崩溃
5. 重点关注新增的错误类型，而不是总数
6. **用 `git diff --stat <上次能跑的commit>..HEAD` 定位是哪次提交引入的崩溃**，重点看 common/ 下的数据定义改动
7. 检查数据引用完整性：culture pillars、religion keys、trait keys、landed_titles 层级——凡是定义文件引用了不存在的 key 都可能导致空指针崩溃
8. 用脚本批量验证：枚举所有 culture 文件引用的 heritage/language pillar，与 pillars/ 下实际定义的 key 做差集

### 已知踩坑
| 问题 | 原因 | 解决方案 |
|---|---|---|
| 地图编辑器闪退 | terrain mask 分辨率不匹配 | 缩放到 9216×4608 |
| 117K 错误 + 崩溃 | replace_path 丢失，vanilla 数据混入 | 恢复 .mod 和 descriptor.mod 的 replace_path |
| landed_title_template.cpp:206 "color2" | ThumbWar landed_titles 与 1.19 格式不兼容 | 已用沙盒 landed_titles 替代 |
| localization_reader.cpp:483 | yml 文件 header 有前导空格 | 删除 `l_simp_chinese:` 前的空格 |
| dynasty_template.cpp:60 | 王朝缺少本地化 key | 在 localization 中添加 `dyn_placeholder` |
| gameobjectlocators.cpp:263 (18943) | 定位器错误 | 沙盒原版也有，不影响运行 |
| 另一个 mod 的错误混入 | 同时加载了多个 mod | 让用户确认只加载本 mod 测试 |
| Twar2 8个目录导致崩溃 | 不确定是文件本身还是 replace_path 丢失 | 已重新迁移，replace_path 补全后正常 |
| bash heredoc 超长脚本 | 脚本太长导致 syntax error | 写入 .py 文件再执行 |
| 非 mask 文件放入 masks/ | colormap.dds/flatmap.dds 放错目录 | 移到正确的 terrain/ 或 flat_maps/ |
| religions/ 与 religion_types/ 重复 | 旧版 religions/（1.17 格式）与新母本同时被 replace_path | 阶段 0 已删 religions/，1.19 只用 religion_types/ |
| vanilla 拷贝文件拼接重复 | 00_language.txt 等内容被复制了两遍（2x 行数） | dedup_scan.py 扫描去重 |
| replace_path 屏蔽 vanilla 子目录 | common/culture 的 traditions/name_lists 被整体屏蔽但文化仍在引用 | 把 vanilla 对应文件复制进 mod 补齐 |
| **王朝 name 用非 ASCII 字符直接闪退** | `name = "旁支"`（中文）写入 dynasty 定义导致加载时 EXCEPTION_ACCESS_VIOLATION | dynasty name 只用 ASCII；中文名走本地化 yml |
| dynasty "Missing name" 警告 | 占位王朝 name = "dyn_placeholder"（key 形态）在模板解析期无法解析 | 装饰性警告，王朝定义保持 ASCII 字面量即可 |
| trait "group but no level set" 警告 | group=race/pepole 无 level 字段，引擎自动 unset | 删除 group 行；种族判定用 `has_trait_with_flag = race_trait`（has_trait=组名 无效） |
| **间歇性加载崩溃 0x...FB76E7** | 脚本系统评估 vanilla 触发器阶段偶发 ACCESS_VIOLATION（同一地址），早于本次开发即存在；多数启动正常 | 无数据层修复手段，重新启动即可；属已知引擎级不稳定 |
| "not a valid trait" 错误 | 使用了 CK3 不存在的 trait key（如 cruel 是 CK2 残留） | 对照 vanilla trait 表，用 sadistic/callous 等有效 key |
| **culture pillar 缺失崩溃 0x...A076E7** | 文化定义引用了不存在的 heritage/language pillar（如 `heritage_cathay`），引擎评估文化触发器时空指针 | 在 `common/culture/pillars/01_tw_missing_pillars.txt` 补齐缺失的 pillar 定义；改文化后必须验证 pillar 引用完整性 |
| **landed_titles 层级跳级崩溃** | h_（hegemony）直接包含 k_（kingdom），1.19 要求 h_ > e_ > k_ 严格层级 | 在 h_china 下加 e_cathay 帝国做桥接，kingdoms 挂在 e_cathay 下 |
| **本地化文件缺少语言头崩溃** | yml 文件有 BOM 但缺少 `l_simp_chinese:` 首行，引擎报 "outside of a language" 后崩溃 | 确保每个 yml 文件第一行（BOM 后）是 `l_simp_chinese:` 或 `l_english:`，无前导空格 |
| **flavorization 不支持 `cultures =` 字段** | 头衔 flavorization 只认 `heritages =`，写 `cultures =` 会被静默忽略，头衔回退为默认"伯爵" | 所有 flavorization 条目必须用 `heritages = { heritage_X }`；若需按文化区分，必须给每个文化独立 heritage |
| **剧本选择页空白** | bookmark 背景图命名必须是 `bm_[bookmark_key].dds`（如 `bm_end_times.dds`），放在 `gfx/interface/bookmarks/`；vanilla 的 `_default.dds` 只有 384 字节是透明占位，不能用 | 复制一个真实的 vanilla bookmark .dds（~1MB）作为占位图 |
| **头衔历史日期 ≥ 角色出生日期导致崩溃** | 角色 2695.4.21 出生，但头衔历史写 2695.1.1 holder=该角色，引擎在角色不存在时解引用空指针 | 头衔 holder 日期必须**严格晚于**角色出生日期；建议公爵/伯爵用游戏开始日期（2696.1.1），帝国/王国用更早日期（2694.1.1） |
| **liege 目标头衔无持有者导致附庸独立** | 公爵写 `liege = k_xxx`，但 k_xxx 没有 holder 或 holder 日期晚于公爵日期，引擎无法建立附庸链 | liege 指向的头衔必须有 holder 且日期**早于**附庸的日期；或者 liege 直接指向帝国/霸权级别（跳过王国） |
| **ZZ 覆盖机制不可靠** | `zz_` 前缀文件理论上后加载覆盖 `TW_` 文件，但实际游戏中部分覆盖不生效（原因不明），导致公爵 liege=0 未被修正 | 不要依赖 ZZ 覆盖修正 TW 源文件的数据；直接在 TW 源文件写正确的 holder/liege |
| **language pillar 缺少 color 字段崩溃** | 自定义 language pillar 没有 `color = X` 字段，引擎在 culture_trait.cpp:597 报 "Pillar is a language so it should have a color" 后崩溃 | 所有 language 类型 pillar 必须有 `color = X`（用 vanilla 已有的颜色名如 chinese/greek/norse 等）；heritage 类型不需要 |
| **角色文件括号不平衡导致后续角色全部丢失** | 一个角色块缺少关闭 `}`，解析器把后续所有角色当作该块内容吞掉，error.log 报 "no such character" | 修改 zzz_lore_characters.txt 后必须验证括号平衡（opens == closes）；特别注意含 employer/death 等子块的角色 |
| **tradition 本地化显示为 key** | tradition 本地化 key 格式必须是 `tradition_X_name`（带 `_name` 后缀），不是 `tradition_X` | 对照 vanilla：`tradition_chivalry_name: "骑士精神"` |
| **帝国/王国不显示** | title history 中 kingdom 写了 `liege = 0`（强制独立），导致其 parent empire 无附庸、不显示 | kingdom 的 liege 应指向其 parent empire（如 `liege = e_naggaroth`），或删除 liege 字段让 landed_titles 层级自动生效 |
| **种族特质/王朝传承显示为 key** | 新增的 creature_X trait 和 dynasty perk track 从未添加本地化条目 | 每新增一个 trait/perk 必须同步添加 `trait_X: "名称"` 和 `track_key: "名称"` 到本地化 yml |
| **宗教缺少圣地定义导致运行 bug** | faith 引用的 holy_site 在 `common/religion/holy_sites/` 中未定义，引擎访问空指针 | 每个 faith 引用的 holy_site 必须在 holy_sites 目录有对应定义（含 county 和 character_modifier）；新增 faith 时必须同步创建圣地 |
| **宗教名称显示为 key（缺 _adj）** | 宗教本地化需要 `_name` + `_adj` + `_desc` 三个 key，缺 `_adj` 会在宗教界面显示 raw key | 每个 religion 和 faith 都必须有 `X: "名称"` + `X_adj: "形容词"` + `X_desc: "描述"` 三条本地化 |
| **dynasty perk 本地化 key 格式** | 游戏期望 `track_name`/`track_desc`/`perk_X_name`/`perk_X_desc` 后缀，不带后缀的 key 无效 | 对照 vanilla：`ep1_culture_legacy_track_name`、`ep1_culture_legacy_1_name`；图标放在 `gfx/interface/icons/dynasty/[track_name].dds` |

### 已知非阻塞错误（可安全忽略）
以下错误在 error.log / game.log 中大量出现但**不会导致崩溃**，排查时直接过滤：
| 错误来源 | 内容 | 说明 |
|---|---|---|
| `title_links.cpp:214` | Failed to fetch a valid landed title (e_japan, e_byzantium, c_iwaki 等) | vanilla 脚本触发器引用 mod 中不存在的头衔，~11K 条，不影响运行 |
| `coat_of_arms_dynamic_definitions.cpp` | Could not find title / must have a pre-scripted coat of arms | vanilla CoA 定义引用不存在的头衔，装饰性 |
| `geographical_region.cpp:267` | county/duchy defined in region not found | vanilla 地区定义引用 mod 中不存在的头衔 |
| `event_theme_database.cpp:65` | Theme key economy/health/nature does not exist | TW 事件用了 vanilla 不存在的 theme key，事件仍能触发 |
| `opinion_modifier.cpp:88` | Decaying modifier should have a duration or monthly_change | TW opinion modifier 缺少衰减参数，不崩溃 |
| `culture_template.cpp:92/97` | Missing localization for xxx_collective_noun/prefix | 文化缺少集体名词/前缀本地化，显示为 key 但不崩溃 |
| `culture_template.cpp:317` | Gfx culture doesn't match existing sequence | 文化 gfx 序列不匹配，纯视觉 |
| `pdx_localize.cpp:279` | Duplicate localization key | 跨文件重复 key，后加载的覆盖前面的，不崩溃 |
| `pdx_localize.cpp:267` | Localization key hash collision | 极罕见的 key 哈希碰撞，不崩溃 |
| `jomini_map.cpp:499` / `mapgenerator.cpp:698` | Duplicate ID / Duplicated color for map | 地图数据小问题，不崩溃 |
| `dynasty_template.cpp:60` | Missing name for dynasty | 占位王朝缺 name，装饰性警告 |
| `lexer.cpp:306` | File should be in utf8-bom encoding | 非 yml 的 txt 文件缺 BOM，引擎会尝试正常解析 |
| `casus_belli.cpp` | missing war_name / on_invalidated_desc | CB 缺少描述字段，不崩溃 |
| `jomini_eventtarget.cpp:692` | Failed to find a valid event target link (counter_synergy_ai_weight_xxx) | vanilla MAA ai_quality 引用不存在的 script value |

### 不要做的事
- **不要猜测崩溃原因**——必须读 error.log 和 crash dump
- **不要一次性复制所有文件**——逐个模块迁移并验证
- **不要修改 vanilla 游戏文件**——所有修改在 mod 目录内
- **不要删除 `.info` 文件**——它们是 CK3 的 schema 文档
- **不要在 bash heredoc 中写超长 Python 脚本**——写入 .py 文件再执行
- **不要把非 mask 文件放入 `masks/` 目录**（如 colormap.dds, flatmap.dds）
- **不要忽略 replace_path 的同步更新**——`.mod` 和 `descriptor.mod` 必须一致
- **不要用 `^` 锚定 grep 查文件第 1 行的 key**——UTF-8 BOM 会遮挡行首，导致漏匹配（用非锚定匹配或先读文件确认）
- **不要重建 `common/religion/religions/` 目录**——已废弃，1.19 只用 `religion_types/`
- **不要在数据定义文件（dynasty/trait/头衔等）里直接写中文等非 ASCII 文本**——王朝名写中文会直接闪退；显示文本一律走本地化 yml

## 诊断路径

1. **Error log**: `C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\logs\error.log`
2. **Crash dumps**: `C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\crashes\`
3. **Setup log**: `C:\Users\Lenovo\Documents\Paradox Interactive\Crusader Kings III\logs\setup.log`
4. **Vanilla 参考**: `D:\Steam\steamapps\common\Crusader Kings III\game\`

## 开发工具（repo 根目录）

| 脚本 | 用途 |
|---|---|
| `yml_check.py` | yml BOM/header/重复 key/控制字符扫描（改本地化后必跑） |
| `ref_check.py` | replace_path 目录交叉引用完整性检查（定义 vs 引用） |
| `dedup_scan.py` | 文件内重复定义块扫描与去重（`scan`/`dedup` 模式） |
| `enumerate_keys.py` | 枚举文化/信仰/pillar key（BOM 感知） |
| `rename_keys.py` | key 批量重命名（左边界防护+最长优先，`dry`/`apply` 模式） |

改动内容数据后建议依次跑：`python yml_check.py && python ref_check.py`

## 当前状态

- **剧本日期**: 2696.1.1
- **CK3 版本**: 1.19.0.6
- **Git 分支**: `1.19-migration`（主线，End Times 可玩）；`duchy-split`（公国拆分实验，效果不佳保留待调优，勿合并）
- **详细进度**: 见 `MIGRATION_PROGRESS.md`（**新对话先读末尾"📌 当前状态快照"章节**）

## 维护要求

- 每次发现新的踩坑点，**必须更新本文档的踩坑记录**
- 每次完成模块迁移，**必须更新 `MIGRATION_PROGRESS.md`**
- 每次修改 replace_path，**必须同时更新 `.mod` 和 `descriptor.mod`**
- 本文档和 `MIGRATION_PROGRESS.md` 是活文档，需要持续维护
