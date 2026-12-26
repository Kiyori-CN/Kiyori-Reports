---
id: "84"
wave: 14
title: "本地音乐扫描、歌单与备份往返"
category: "离线媒体、模型与跨设备数据"
scope: ["apps/android/src/main/java/com/kiyori/runtime/player/", "apps/android/src/main/java/com/kiyori/feature/toolbox/music/", "apps/android/src/test/java/com/kiyori/runtime/player/", "apps/android/src/test/java/com/kiyori/feature/toolbox/music/", "apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardMusicLibraryTools.kt", "apps/android/src/main/java/com/kiyori/feature/files/", "docs/doc-src/architecture/music_player.md", "docs/user-guide/music_player.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261103-quality", "20261122-ui-matrix", "20261226-blueprint-d-dsh-ui-gaps"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 3
verification_pending_items: 8
---

# 84 本地音乐扫描、歌单与备份往返

[范围](#1-审计目标范围前置基线与扫描方法) · [热点](#2-现状量化画像与热点分布) · [诊断](#3-制度性与根因诊断) · [工单](#5-分阶段打磨与重构方案) · [源码](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

最先应封住两处错写。已有 100 个歌单时再选“新建列表并添加”或“存为歌单”，创建被拒后，界面仍能把选中项交给最后一个旧歌单。两条路径同根，计一条。另核本地文件在不同入口的身份、刷新是否覆盖旧标签、跨源清理与精确合并的区别，以及列表从预览到重启能否对账。

两库 main 的只读 Git 查询与页首一致。按两库 `AGENTS.md`、产品 `CONTEXT.md:136-146`、报告库 `_agents/START_HERE.md`、`README.md`、`CONTEXT.md` 与本批总索引校准。现行依据是 `docs/doc-src/architecture/music_player.md:7-9,476-485,594-595,622,639-647` 和 `docs/user-guide/music_player.md:100-116,165-175,186,227-239`。架构第 354、432、436、491、495-501 行含目标设计，不把 Room 音乐库、第二套目录扫描、完整迁移或云同步列为交付缺口。`docs/TODO/music_player_migration/index.md:26,72` 的旧阶段与设备待验不结转为本次通过。

- 报告库 `04-架构与代码质量/2026-11-03_全项目架构与质量审阅/26_project_quality_20261103.md:45` 确认工作区与会话分工。`03-UI与交互设计/2026-11-22_全应用设计与覆盖矩阵/02_module_coverage.md:26,99` 留出实际播放与下载。`10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md:154-163` 和 `work/20261226-blueprint-d-ui-gaps/blueprint.md:90` 的 D02-01 管搜索和榜单热区。旧图 A 的 `work/20261226-blueprint-a-subprocesses/blueprint.md:129` 属阅读背景音，B、C、E 按本题文件名与符号未命中可复用的列表事务工单。
- [46 合并表](46_synthesis_dedup_and_conflict_resolution.md) G048/F06-06、G054/F07-05 管占位和轮廓。[24](24_disk_cache_temp_files_and_storage_quota.md) 第 315、461-462 行只提供 SAF、加密文件、缓存落点。按 [50 文件清单](50_synthesis_execution_work_orders.md) 第 201、288、425、988、1005-1006 行，G037/F05-05 的 `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt` 归 W046，G233/F31-02 的 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` 和 `apps/android/src/test/java/com/kiyori/runtime/player/MusicPlaybackPolicyTest.kt` 归 W042。本篇只读会话的曲目传递，不评焦点、进度或音源传输。
- [45 文档核验](45_markdown_docs_drift_and_todo_governance.md) D20、F45-14/G367、V45-10 限定当前测试包，D66、V45-11 的旧安装激活与发声仍待验。`docs/user-guide/music_player.md:31` 对脚本写入的表述有旧范围。`docs/doc-src/architecture/music_player.md:9,50`、`extensions/music.ts:193,579` 和 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardMusicLibraryTools.kt:27-32,42-46,230-250,282-299` 区分只读 library 与已授权的 manage_library。把这一行为差量交 45 的权威文档维护者，不据此推断脚本已启用，不另列文档 F。

用 `git ls-files` 枚举下表四个路径模式，再以 `rg -n` 反查 `musicLocalFile`、`openLocal`、`findMusicPlaylistDuplicates`、`createList`、`removeLibraryTracks`、`importLists`、`store.write`、`manage_library` 和测试声明。目录外只追实际生产者、消费端和状态锁。未读媒体、未提取内容，所有示例均用虚构编号。全程未运行脚本、构建、测试、安装、设备或网络操作。completed 仅指静态交付。

## 2. 现状量化画像与热点分布

| HEAD 分母 | 路径内文件数 | 定位与覆盖界限 |
| --- | ---: | --- |
| `apps/android/src/main/java/com/kiyori/runtime/player/Music*.kt` | 31 | 重点 8 个，6 个指定文件按 rg -c 逐行统计共 1,612 行，另核模型与列表策略。其余 23 个未作全文件审计 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/*.kt` | 23 | 重点 6 个，即本地投影、下载、主页面、清理抽屉、队列保存和备份。其余 17 个仅追接线或排除 |
| `apps/android/src/test/java/com/kiyori/runtime/player/Music*Test.kt` | 17 | 定向 5 个文件，45 个 `@Test` 标记 |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/music/*Test.kt` | 5 | 定向 MusicRefactorTest，4 个标记。两个测试目录合计 6/22 个文件定向读，49 个标记含无关方法，未推断执行数量或覆盖率 |

| 热点 | 量化与当前行为 | 缺少的判别 |
| --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:17-46,113-132,214-339`，938 行 | 单例持有曲库，普通变更、导入、撤销、音源事务共用 writes。读异常阻止编辑 | 创建失败的目标身份、预览有效期、落盘前反馈 |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt:9-45`，52 行，`apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalMetadata.kt:85-124,160-179,224-230`，286 行 | 文件与文档两类位置。可读性检查、带时间大小的标签缓存、原本地身份保留 | 文件管理入口与列表入口产生的 id 不同，UI 按 URI 留存可绕过底层失效 |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicPlaylistDuplicates.kt:22-56`，87 行，`apps/android/src/main/java/com/kiyori/runtime/player/MusicLibraryModels.kt:7-24` | 近似分组看两个文本字段，列表精确键由来源与 id 组成 | 版本后缀、空歌手与同名不同来源 |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt:51-111,142-168`，206 行，`apps/android/src/main/java/com/kiyori/runtime/player/MusicLibraryStore.kt:16-32`，43 行 | 解码分派覆盖 8 个格式名，输入与展开各限 12 MiB，展开另限倍率，内库明文限 12 MiB 减 28 字节 | 外部结构合法与最终内库可写需分别核验 |

回归锚点为 `apps/android/src/test/java/com/kiyori/runtime/player/MusicLocalLibraryTest.kt:23-69` 的路径、SAF、完成状态及同位置优先级，`apps/android/src/test/java/com/kiyori/runtime/player/MusicLocalMetadataTest.kt:13-24` 的匹配歧义，`apps/android/src/test/java/com/kiyori/runtime/player/MusicListPolicyTest.kt:10-28,45-49` 的排序与容量，`apps/android/src/test/java/com/kiyori/runtime/player/MusicEnhancementsTest.kt:75-86` 的普通跨平台分组，`apps/android/src/test/java/com/kiyori/runtime/player/MusicListBackupTest.kt:21-103` 的五平台、信封、顺序、替换与容量，以及 `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicRefactorTest.kt:62-129,130-145` 的下载流和缓存。检索未见这六处直接走满额新建、预览期间并发修改或外层标签表失效。

## 3. 制度性与根因诊断

### 新建与添加的目标由谁决定

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:812-827` 的指定列表分支捕获真实 ID，新建分支只保留批次。第 766-778 行在可编辑且名称非空时调用 createList，再猜测列表尾项。`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt:1493-1498,1629-1641` 有同一模式。`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:277-284,300-311` 满 100 时只置错返回；若旧尾项 L100 尚有容量，添加 T101 成功还会清掉上一步错误。若尾项也满，添加拒绝但 UI 仍发成功提示。99 张时创建和添加产生两次 persist，第二步拒绝或失败可留下空列表。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardMusicLibraryTools.kt:265-272` 创建前有数量预检，不能据两个 UI 入口泛化到所有调用者。

### 本地曲目经两种入口写入同一曲库

`apps/android/src/main/java/com/kiyori/feature/files/FileManagerContentHost.kt:128-150` 将可读的普通文件转为 file URI，`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:806-811` 直接把 URI 当 id。`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:199-212` 用同样的文件 URI 调 `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt:22-25`，id 取解码路径。`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:771-780` 和 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:858-868` 显示原条目先记历史，再异步更新详情。故同一位置从两个入口受理可占两条历史，即使 UI 用 musicLocationKey 将索引和下载合成了一行。`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:264-272` 的收藏也是精确键。content URI 不应猜成某个 file 路径；同名移到另一目录也不能自动认回。

`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerCategoryCatalog.kt:129-150,161-173,190-203` 有订阅计数、权限变化清空、票号、取消重置和扫描期间脏标记。`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:185-191,372-375,521-523` 成对挂接与释放，显示扫描错误。`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt:113-138` 在 RESUMED 下每 16 项或末项发布，循环有取消检查；中断前未发布的条目可重读。`apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerCategoryIndex.kt:130-134` 排除符号链接，保存大小和修改时间；音乐页面第 201-204 行只将地址和显示名交给构造函数。问题发生在同 URI 的旧行已经发布时。上层只看 URI，索引即使刷新了大小与时间，转换成相等的 MusicTrack 后也可能根本不重启标签任务。临时读取失败还会把原始行当已完成，而 `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalMetadata.kt:224-229` 本来会拒绝缓存带警告结果。显式刷新通常可触发重读，不能声称永久丢失。

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDownloads.kt:102-132,215-223` 会复查打开权限，确认后委托 DELETE_RECORD。`apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt:18-20,38-45` 已优先使用最终 SAF 地址，按位置取最新完成项。索引行与可读下载的合并不证明文件未被换掉。`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:795-803,813-817` 的已存选择和详情均按 URI 找回，位置复用时不得靠显示名认定内容相同。文件缺失不清收藏，不恢复授权，不回写用户文件。

### 提示相似与执行删除的区别

`apps/android/src/main/java/com/kiyori/runtime/player/MusicListPolicy.kt:11-39` 排序只影响显示，批量添加按 incoming 在前精确去重，移动用 partition 保留选中项次序。`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:215-222,493-496,787-808` 将多选与可见项求交，移除请求冻结目标 ID 和键。清理抽屉另从原列表生成候选。`apps/android/src/main/java/com/kiyori/runtime/player/MusicPlaylistDuplicates.kt:22-40` 的范围覆盖全角数字和字母，虚构编号 T１ 与 T２ 可都只剩 t；若歌手同为 P01 或皆空，来源、时长均不阻止分组。`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDrawers.kt:551-556,588-616,641-659` 允许取消勾选，但打开时已选中首项之外的建议项。`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:667-679` 按键移除。风险只在用户确认后落到列表关系，不会自动删文件。

### 备份顺序、缺失项与并行变更

1. `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicSettingsPage.kt:219` → `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:48-59,94-116` → `apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt:51-111`。支持 JSON、gzip 和一层历史双序列化，限制尾随内容、深度、列表与曲目数。合法 local 项只增加省略计数，列表内重复精确键整批拒绝。allData_v3 中 userList 强制数组，另外三项用可空数组读取，存在但类型错误的分支可无计数地消失，只要仍有合法列表就可能进入预览。
2. `apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt:114-155` 对 kg 用 hash，其余用来源加 songId。love 映射收藏，default 映射 lx:default。以 L01 本机 [T02,T01]、导入 [T01,T03] 为例，合并反向传参给 mergeMusicTracks，得到 [T02,T01,T03] 且重合项留本机资料；替换得 [T01,T03]，保留本机列表位置和名称，新列表按输入顺序追加，未提供的 L02 不变。全为 local 的同 ID 列表过滤后为空，确认替换会清空该列表关系。该情形应按现有预览核实省略项，不能把明确替换等同于隐式删除。
3. `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:35-48,95-110` 只记备份及当前冲突数，未冻结目标内容。预览 L01 后，另一获准入口向 L01 添加 T04 并保存，冲突数仍可为 1。此时确认替换会移走 T04。`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:228-262` 锁内先写再发布并保留紧前旧值，因此可及时撤销；下一次 persist 或重启后无此保障。此风险需要两个入口交错，不推断已发生。普通删除路径另有不同问题，第 214-220、314-321 行先发结果再异步写，失败只报错，旧盘与新内存可分离。
4. `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:61-74,118-133` 冻结导出输入，页面重建后字节丢失会明示；目标流写失败有残件提示。`apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt:158-188` 先拒绝本地和直链，再把收藏放首位，依次写自建列表，回读验证可解析性。回读没有逐项比较，也不能证明提供方已完整落盘。只比较支持的在线身份与顺序，禁止恢复私有字段或以总数相等代替核验。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F84-01` | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:277-284`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:766-778`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt:1631-1641` | 第 101 次创建被拒，两个入口仍可写 L100，且报告创建成功。容量检查只挡了创建 | 调用方用旧集合尾项推测新目标，分两次写 | 中 | 是，原歌单与提交边界 |
| `F84-02` | P2 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt:22-25`、`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:774-780,806-810` | 同一 file URI 从文件管理和索引进入可产生两条历史，收藏选中也可不一致。位置去重仅作用于一张投影 | 本地 id 在路径与 URI 间分裂 | 中 | 是，历史键兼容 |
| `F84-03` | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt:113-135`、`apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalMetadata.kt:163-168,224-229` | 同地址换文件、标签更新或暂时读取失败后，已发布行可持续显示旧值，恢复时绕开底层戳校验 | 上层只按地址复用且不区分读取结果 | 中 | 是，权限收缩与原件保护 |
| `F84-04` | P2 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicPlaylistDuplicates.kt:22-26,35-40,54-56`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDrawers.kt:551-555,647-655` | 全角编号差异被抹去或歌手同时为空时，跨源不同条目可被预选为副本，确认后丢列表关系。用户可取消 | 相似文本直接转默认移除集 | 低 | 是，用户选择及列表顺序 |
| `F84-05` | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt:79-91,102-111`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:94-112` | allData_v3 有合法用户列表但收藏等字段类型错误时可少报并继续提交，省略数只记 local | 解码将可选字段缺失与已损坏混同 | 低 | 是，历史信封与整批失败 |
| `F84-06` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:94-110`、`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:228-246`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardMusicLibraryTools.kt:282-299` | 同 ID 在预览后又获准新增或移除，确认替换可覆盖新改动。锁和短时撤销不能证明确认对象仍相同 | 写锁只覆盖提交，缺预览目标版本 | 中 | 是，单一写者与并发确认 |
| `F84-07` | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:214-226,291-321`、`apps/android/src/main/java/com/kiyori/runtime/player/MusicLibraryStore.kt:26-32`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:675-677,804-808` | 普通增删先发布并作废撤销，容量或存储失败后旧盘和 UI 分叉，后续完整快照还可能带入已报错的删除 | 原子文件只保护一次落盘，调用者提前确认 | 高 | 是，持久一致与撤销 |

## 5. 分阶段打磨与重构方案

以 [48 强制条款](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 R48-10 为边界。先查 50 的逐文件表，再以本表每个文件名检索已归档 51–83 全文并核对第 5 章范围，未命中已认领的下列路径。所有跨单接口先按同一候选设计，C 独占共享工作区与主页面，A/B 仅交给 C 所需的差量和断言。测试与源码同持有人。下表外不领写权，未创建任何产品文件。

| 阶段与工单 | 唯一持有人及互斥文件 | 对应发现与验证 | 小步落点与撤回 |
| --- | --- | --- | --- |
| 一 · 84-A | LX 编解码维护人，`apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt`、`apps/android/src/test/java/com/kiyori/runtime/player/MusicListBackupTest.kt` | F84-05 → V84-05、08 | 先补各格式正反例，再收紧已存在字段的类型检查。遇合法历史件不再可读，暂停导入候选，撤此解析差量，保留原备份 |
| 一 · 84-B | 列表身份策略维护人，`apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt`、`apps/android/src/main/java/com/kiyori/runtime/player/MusicPlaylistDuplicates.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDrawers.kt`、`apps/android/src/test/java/com/kiyori/runtime/player/MusicLocalLibraryTest.kt`、拟建 `apps/android/src/test/java/com/kiyori/runtime/player/MusicPlaylistDuplicatesTest.kt` | F84-02、04 → V84-02、04 | 先交纯函数与旧键比对表，后收紧默认选择。若合并不同路径或误选版本，撤默认选择和键比较，停止批处理，不写回历史 |
| 二 · 84-C | MusicWorkspace 维护人，`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt`、拟建 `apps/android/src/test/java/com/kiyori/runtime/player/MusicLibraryCommitTest.kt`、`apps/android/src/test/java/com/kiyori/runtime/player/MusicBackupPreviewTest.kt` | F84-01、06、07 及 F84-02、03、04 接线 → V84-01、02、03、04、06、07、08 | 先封住误写尾项的路径，再令保存结果决定发布与撤销，最后接预览校验及 B/D 提供的参数。先停新提交、排空已受理写入，按消费者再工作区倒序撤候选，保留已验证新库与原件 |
| 三 · 84-D | 本地索引投影维护人，`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt`、`apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalMetadata.kt`、拟建 `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicLocalTagRefreshTest.kt` | F84-03 → V84-03、08 | 先验证恢复与取消，再接行复用判据。失效时由 C 撤调用增量，D 撤内存行缓存差量。重建派生投影，不动目录、授权或下载记录 |

**84-A。** 对每个已知信封区分未提供、合法空数组和类型错误。allData_v3 的可选数组只在没有键时省略，有键就按数组取并逐项验证，保留原来空 tempList 不建立列表的规则。错误只报字段名与序号，拒绝整个候选。保留历史单列表名、双重序列化、限额和白名单。导出后在内存用同一解析器回读，对照支持范围内的有序列表 ID 和每项来源键，拒绝差异后才允许创建文档，不保存原始载荷副本。

**84-B。** 复用 musicLocalFile 定义普通 file 的新建身份，给 C 一个只用于本地等价判断的函数。只有已知同一无主机 file URI 与解码路径才认作旧键别名，保留大小写、原 URI、原 id 及历史顺序。content 仅按确切文档地址，不推断跨协议等价。不批量改写旧键，不因发现历史双项而自动删除。清理统一先规范宽度，再只处理标点与空白，保留字母、数字及版本差异。歌手缺失或已有明显版本矛盾时不默认勾选；明确的原跨源组仍保留首项并允许逐项取消。候选集、默认选中集分开，首项不得由全选带入。C 在提交前核对列表 ID、选中键与原首项，变化则停止并更新原抽屉。

**84-C。** 先把两个 UI 的组合操作收回为 `createListWithTracks(name, batch)`，在工作区核名称、数量、可用条目及去重后容量，一次生成明确 ID 和完整候选。空候选或有不可转换队列项应显式拒绝，保留原队列。仅成功结果携带真实 ID 与实际新增数，失败保持输入和原选择；不再从尾项倒推。保留单独建空列表的既有入口。历史和收藏新增查重使用 B 的等价判据，显式移除仍只针对用户选中的具体键。

随后把普通增删、重排和上述组合操作纳入现有 writes 的单次变更流程。建议顺序为 `锁内读最新已提交值 → 核目标及前提 → 派生完整候选 → 原 store.write → 主线程发布一次 → 使旧撤销失效并反馈`。只在最终写与发布之间沿用短 NonCancellable 边界。写前取消直接传播，写失败保留旧内存、选择和撤销资格。已有异步接口的受理值只代表已接收，UI 终态等 owner 回执；工具协议不扩字段。锁内从最新事实组快照，禁止锁外冻结旧整库后排队覆盖。`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:607-622,774-780,857-885` 的音源提交、历史、手动匹配也须在挂起返回后重新核准，特别是 cancelAndJoin 后的手动保存。忙时按原合同等待或明示拒绝，禁止补发外部操作。

预览成功时在进程内绑定涉及的 ID、存在性、名称和有序条目快照，含收藏与预览时不存在的 ID。仅在替换前于同一锁内比较涉及对象；若有差异，不写盘，复用原预览重新确认。合并仍基于最新本机值计算并核容量。无关列表变更保持，历史更新不单独使预览过期，已成功导入后的任何持久修改仍使撤销失效。预览不持跨页面写锁，进程重建丢弃候选。

**84-D。** 由 C 从既有索引传递文件大小、修改时间或可用的输入代际，不改变 MusicTrack 持久结构。D 将上次成功的 URI、可用戳和本次授权范围一起用于行复用。SAF 无可靠戳时仅按显式刷新或有效代际重查；读取警告不写入成功集合，保留可见错误和用户主动刷新。分批结果在提交前校验活性与当前代际，受限范围立即撤下旧行。显式刷新在成功提交对应行后才算消费该行刷新意图，取消后只处理缺失或失效行。文件换位不按同名重绑；不对所有条目发起网络访问。

## 6. 兼容性、风险与红线核对表

| 约束 | 必须保持的行为与否决条件 |
| --- | --- |
| R48-01、04、05 | 自有版本 0.1.0/1、库 0.1.0、com.kiyori、com.ai.assistance.operit、兼容入口、既有路由、AIDL/JNI、协议与历史路径冻结。reader 不反依赖 app，Nightmare 执行器及命名空间、独立 webtoapp:shell、上游和来源锁、terminal 父仓引用不动 |
| R48-02、03 | FileManagerCategoryCatalog 管目录，BrowserDownloadManager 管任务，MusicWorkspace 管曲库，MusicLibraryStore 管原文件提交，PlayerSession 管活动队列。禁止另建持久库、静默换源、猜路径、重试未知写入或以旧快照覆盖并行更新 |
| R48-06、07 | 保留加密文件、旧 JSON 和 ID、备份原件、用户文件、ObjectBox 版本与模型 UID 备份、离线能力、本机输入和许可。拒绝清库、猜测恢复、清理移动后的原件或依靠恢复授权导入本地项。缺失本地构建输入不列为缺陷 |
| R48-08、09、10 | 保留双语 README、历史证据、待验标记及来源。无额外 CI、文档、播放器、音源或生成文件写权。提交前重新按路径与后续归档对账，重叠仅交既有负责人断言。验收只用隔离副本与虚构编号，不访问真实资料或服务 |

## 7. 防退化制度与自动化守卫设计

1. 84-C 在拟建测试中给原写入路径注入可阻塞、可失败的内存替身，记录操作编号、目标 ID、写入次数、发布次数和结果，不记录内容。拒绝应为零写零发布，写异常允许一次尝试但零新发布，成功为一次完整写入和一次发布。故意让创建返回失败且 L100 可写，任一尾项变化都须令测试失败。
2. 84-B 与 84-D 以虚构位置 P01、P02 和两代戳驱动同址、异址、大小写、权限撤销、后到取消和新建测试。断言同一来源键的精确去重与跨源近似建议完全分开。清理后保留项顺序应等于原序列剔除已确认键，文件删除调用数恒为零。
3. 84-A 调用真实 decode、merge、encode，只构造编号元数据。对每一信封轮换缺键、空数组、损坏字段和重复项，对成功结果按列表 ID、列表位置、曲目键序列逐项比较。失败时原列表、旧盘及撤销状态不变。84-C 在预览前后定序插入增删操作，禁止仅断言条目数。
4. 既有定向任务须查实际命中类、非零执行数和失败明细。新增类落地前，过滤器无命中只登记待验。主机替身无法证明生命周期、实际 SAF 提供方和设备持久性，独立执行 V84-08。禁止用历史构建结果抵扣。

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。主机项的共同前提为获准验证、产品根 Windows 工具链及本机依赖齐备。涉及新类和扩展断言的部分目前不存在。各项仅使用虚构编号、合成元数据、替身和隔离副本，不涉及任何音乐内容。

| 编号 | 状态 | 前提、建议命令与样本 | 通过与失败标准 |
| --- | --- | --- | --- |
| V84-01 | verification_pending | 84-C / F84-01，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicLibraryCommitTest"`。两入口分别给 99、100 张，L100 空或满，批次 1、2000 个不同键及重复键，2001 只在工作区边界作拒绝样本 | 99 张且合法只写一次新 ID，超限无空壳无旧项变更。尾项变化、虚报数量或拒绝后清选择即失败 |
| V84-02 | verification_pending | 84-B/C / F84-02，补现有用例后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicLocalLibraryTest"`。P01 的编码 URI、历史路径、不同大小写 P02、移动后 P03、独立 SAF D01 | 同位置两入口只新增一个历史身份，旧键仍可读，P02、P03、D01 分开。按名称归并或删除历史别名即失败 |
| V84-03 | verification_pending | 84-D/C / F84-03，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.toolbox.music.MusicLocalTagRefreshTest" --tests "com.kiyori.feature.toolbox.music.MusicRefactorTest"`。33 行分别在 15、16、17 后取消，同 URI 戳 S01 改 S02，再模拟权限收缩、空戳与一次警告 | 未变成功行可复用，失效行重读，旧代不能晚到覆盖。警告被永久当成功或已撤权行重现即失败 |
| V84-04 | verification_pending | 84-B/C / F84-04，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicPlaylistDuplicatesTest"`。跨源同编号 T01/P01、T１ 与 T２、空歌手、取消勾选与重排后确认 | 正常组保留首项，歧义项不预选，明确取消者不移除，旧分组拒绝提交。误删、改序或触及实体文件即失败 |
| V84-05 | verification_pending | 84-A / F84-05，扩展原类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicListBackupTest" --tests "com.kiyori.runtime.player.MusicListPolicyTest"`。八种信封、五平台编号、JSON 与 gzip、三种可选列表分别缺失、为空或错型，另有合法 L01 | 缺失按历史规则，合法空列表按映射，错型整批拒绝。少报仍成功、精确重复未拒或合并与替换顺序不符第 3 章即失败 |
| V84-06 | verification_pending | 84-C / F84-06，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicBackupPreviewTest"`。预览后通过同一 owner 插入 T04、移除 T02、仅修改 L02、令原先缺失的 L01 出现，分别合并与替换 | 目标变化使旧替换零写并重新确认，合并保留最新顺序，L02 无损。按冲突数相等直接覆盖、未改目标也被写回旧值即失败 |
| V84-07 | verification_pending | 84-C / F84-07，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicLibraryCommitTest"`。导入后移除 T03，模拟写失败、内库字节上限及加一、写中取消、历史和手动资料晚到、重读及撤销 | 已提交状态与重读一致，失败不清撤销、不发成功，后继写不携带失败删除。半代、重复提交或误报成功即失败 |
| V84-08 | verification_pending | 84-A/C/D / F84-01、03、05、06、07，已有获准隔离 Android 测试实例、候选应用、虚构列表和可控文档提供方后 `adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1`。按界面走满额新建、扫描中断、在线编号列表导出到全新文档、选择器重建、短写报错、导入、撤销、再导入并冷启。测试实例只挂载合成目录与元数据替身 | 两入口不动旧尾项，扫描可恢复，目标异常不报完成，正常往返各 ID 与顺序一致，撤销仅在本会话无后续修改时有效。原件改变、尝试还原本地权限、重启复活已提交删除或无证据却记通过均失败 |

### 可核验源码摘录

#### F84-01 · MusicWorkspace.createList

`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:280-283`

```kotlin
        if (playlists.size >= 100) { error = "列表已达 100 个，请先移除部分列表"; return }
        require(name.trim().isNotEmpty() && name.trim().length <= 80)
        val list = MusicUserList(UUID.randomUUID().toString(), name.trim(), emptyList())
        playlists = playlists + list; selectedList = list.id; persist()
```

满额分支直接返回，调用方没有新 ID 可用。合法创建须持有此次返回的实际目标。

#### F84-01 · MusicPlayerPage 的 pendingCreateAndAddTracks

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:770-773`

```kotlin
                                workspace.createList(name)
                                workspace.playlists.lastOrNull()?.let { created ->
                                    if (batch.isNotEmpty()) workspace.addTracksToLibrary(created.id, batch)
                                }
```

此处仍读取集合尾项。让 L100 有空位再拒绝创建，核对原尾项必须完全不变。

#### F84-01 · MusicQueueSheet 的 saveListName

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt:1635-1639`

```kotlin
                                workspace.createList(name)
                                workspace.playlists.lastOrNull()?.let { created ->
                                    workspace.addTracksToLibrary(created.id, tracks)
                                }
                                onFeedback?.invoke("已保存为歌单「${name.trim()}」")
```

队列入口复用相同推断，反馈未检查添加结果。两个入口应共享一次创建并添加的提交结果。

#### F84-02 · musicLocalFile

`apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt:22-24`

```kotlin
internal fun musicLocalFile(uri: String, name: String): MusicTrack {
    val id = runCatching { URI(uri).takeIf { it.scheme == "file" }?.path }.getOrNull() ?: uri
    return MusicTrack(id, "local", name.substringBeforeLast('.', name), localUri = uri)
```

file 分支以解码路径作 id，原 URI 单独保存。非 file 地址不能按同名路径折叠。

#### F84-02 · MusicWorkspace.openLocal

`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:806-809`

```kotlin
    fun openLocal(uri: String, name: String) {
        val track = MusicTrack(uri, "local", name.substringBeforeLast('.', name), localUri = uri)
        val session = PlayerSession.getInstance(context)
        session.playMusic(requests(listOf(track)), repeat = session.music.value.repeat, volume = session.music.value.volume)
```

文件管理打开时 URI 也直接充当 id。同一位置需对照两个入口生成的历史键，保留已存旧键。

#### F84-03 · rememberMusicLocalTags 的 validUris

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt:120-124`

```kotlin
            if (!forceRescan) {
                for ((uri, track) in tags) {
                    if (uri in validUris) result[uri] = track
                }
            }
```

非强制刷新时仅核对 URI 是否仍在，未进入带戳缓存的校验。同址换代时应只复用可证明有效的成功行。

#### F84-03 · rememberMusicLocalTags 的 pending

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt:128-133`

```kotlin
            val pending = if (forceRescan) inputs else inputs.filter { it.localUri !in result }
            pending.forEachIndexed { index, track ->
                ensureActive()
                val metadata = readLocalMusicTags(context, track, artwork = false)
                result[track.localUri] = metadata.track
                if (index % 16 == 15 || index == pending.lastIndex) {
```

已有行会被跳过，新行只取 track，读取警告没有成为复用条件。中断后要区分已成功、带警告以及尚未提交的行。

#### F84-04 · normalizeMusicDuplicatePart

`apps/android/src/main/java/com/kiyori/runtime/player/MusicPlaylistDuplicates.kt:23-26`

```kotlin
private val duplicateSeparators = Regex("[\\p{Punct}\\u3000-\\u303F\\uFF00-\\uFFEF]+")

internal fun normalizeMusicDuplicatePart(text: String): String =
    duplicateSeparators.replace(duplicateWhitespace.replace(text.trim().lowercase(Locale.ROOT), ""), "")
```

该字符区间连同全角字母、数字一起删除。以 T１、T２ 校验编号差异仍存在。

#### F84-04 · MusicDuplicateCleanerDrawer 的 checkedKeys

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDrawers.kt:551-552`

```kotlin
    val defaultRemovable = remember(groups) { musicDuplicateRemovableKeys(groups) }
    var checkedKeys by remember(groups) { mutableStateOf(defaultRemovable) }
```

建议项直接初始化为勾选项。必须同时核对误分组是否进入默认选择及手动取消是否生效。

#### F84-05 · MusicListBackups.decode 的 allData_v3

`apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt:82-86`

```kotlin
                    lists.optJSONArray("defaultList")?.let { put(listJson("default", "试听列表", it)) }
                    lists.optJSONArray("loveList")?.let { put(listJson("love", "我的收藏", it)) }
                    val users = lists.getJSONArray("userList")
                    for (i in 0 until users.length()) put(users.getJSONObject(i))
                    lists.optJSONArray("tempList")?.takeIf { it.length() > 0 }?.let { put(listJson("lx:temporary", "LX 临时列表", it)) }
```

userList 要求数组，其余三处可将错型当未提供。只要 L01 有效就应额外验证损坏的收藏字段能否阻断整批。

#### F84-06 · MusicBackupSettings 的 conflicts

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:94-96`

```kotlin
    preview?.let { backup ->
        val conflicts = backup.lists.count { imported -> imported.id == "love" || workspace.playlists.any { it.id == imported.id } }
        KiyoriAlertDialog(onDismissRequest = { if (!busy) preview = null }, title = { Text("导入列表预览") }, text = {
```

冲突数基于列表 ID，目标内部换了条目时数量可以完全不变。确认依据需绑定目标内容。

#### F84-06 · MusicWorkspace.importLists

`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:228-233`

```kotlin
    suspend fun importLists(backup: MusicListBackup, replace: Boolean) {
        check(canEdit && !importing) { "音乐资料尚未就绪或正在导入音源" }
        restoringLists = true
        try {
            writes.withLock {
                val result = MusicListBackups.merge(favorites, playlists, backup, replace)
```

写锁串行化了合并时点，入口没有携带预览时的目标状态。替换前须在锁内查明目标是否已变化。

#### F84-07 · MusicWorkspace.removeLibraryTracks

`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:317-321`

```kotlin
        if (listId == null) favorites = favorites.filterNot { it.key in keys }
        else playlists = playlists.map { if (it.id == listId) it.copy(tracks = it.tracks.filterNot { track -> track.key in keys }) else it }
        error = null; notice = "所选歌曲已从列表移除"
        persist()
        return true
```

工作区已先移除并发出成功消息。故障注入时须重新读取原文件，比对持久状态与 UI。

#### F84-07 · MusicWorkspace.persist

`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:217-220`

```kotlin
        previousLists = null; canUndoListImport = false
        val snapshot = librarySnapshot()
        scope.launch { try { writes.withLock { withContext(Dispatchers.IO) { store.write(snapshot) } } }
            catch (_: Exception) { error = "音乐资料保存失败，请检查存储空间" } }
```

异步写之前已清除撤销记录，失败分支只置错误。检验一次拒写后继续提交其他资料不会顺带删除先前条目。
