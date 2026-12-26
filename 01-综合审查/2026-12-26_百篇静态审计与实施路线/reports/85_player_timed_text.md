---
id: "85"
wave: 14
title: "字幕、弹幕时间轴与轨道切换"
category: "离线媒体、模型与跨设备数据"
scope: ["apps/android/src/main/java/com/kiyori/runtime/player/", "apps/android/src/main/java/com/kiyori/feature/player/", "apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/", "apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryActions.kt", "apps/android/src/main/java/com/kiyori/platform/bilibili/", "apps/android/src/main/java/com/kiyori/feature/anime/", "apps/android/src/test/java/com/kiyori/runtime/player/", "apps/android/src/test/java/com/kiyori/feature/anime/AnimeLibraryParityTest.kt"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261018-player", "20261226-blueprint-d-dsh-ui-gaps"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 2
verification_pending_items: 7
---

# 85 字幕、弹幕时间轴与轨道切换

## 1. 审计目标、范围、前置基线与扫描方法

在同一段视频上，用户回退、关闭字幕、换清晰度或编辑屏蔽词后，下一帧、下一条命令和下一次读取各自认什么值？以双仓 main 的上述 HEAD 为准。只读检查两库 AGENTS、产品 CONTEXT、契约和代码，未运行程序、测试、脚本或网络请求。下文时间均为合成输入，执行结果全部待验。

- 合同取 `docs/doc-src/dev-core/PLAYER_ARCHITECTURE.md:3-6,74-89,150`、`docs/doc-src/contracts/media_downloads.md:71-79`、`docs/user-guide/video_player.md:76-107,132-134` 与 `docs/doc-src/contracts/kazumi_anime.md:233-243,287-288`。媒体秒归 PlayerSession，mpv 执行选轨和字幕延迟，PlayerCompanions 管理弹幕数据，PlayerSettingsStore 持久化样式及屏蔽账本。
- 旧批 `02-产品与功能设计/2026-10-18_播放器对照与小窗验收/22_video_player_experience.md:34-38,47` 留有真实字幕待验项。施工图 `work/20261226-blueprint-d-ui-gaps/blueprint.md:27-33` 属 D2 窗口外观。检索其余 A/B/C/E 的播放器、字幕和弹幕引用，未见本篇的时序或合并判据。历史测试与布局结论不结转。
- 按总索引、46 的 G 表、48 的 R48-01 至 R48-10 与 50 逐路径表核对。F04-02/G028、F13-01/G097、F31-01/G232、F31-02/G233 的窗口、焦点、连接和歌曲快照归 W042。F05-11/G042 的整帧大小与本篇选轨次序分开，服务与连接归 W041。F19-01/G143 凭据恢复归 W006，F23-06/G183 密文迁移归 W018，24 的缓存路径及 25 的客户端清单只作反证。读者侧 VideoPlayerScreen 属 W074。86 负责列表和分页，本篇只追踪解析成功后送入播放器的分集数据。
- 用 `git ls-files` 取下表路径集，`git grep -l -E '([Dd]anmaku|[Ss]ubtitle|[Tt]rack[Dd]elay)' HEAD --` 后接同组路径，按文件去重。再用 `rg -n` 追踪 seek、loadGeneration、revision、shield、播放器面板与调用者。命中仅表示文本出现，未命中也可能负责关键转换。检索范围外只沿调用核点，未反编译 mpv、推断在线站点响应或遍历其他播放器。

## 2. 现状量化画像与热点分布

| 产品根相对路径集 | 文件 | 词命中 | 未命中 | 深读热点与例外 |
| --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/player/Player*.kt` | 18 | 9 | 9 | Session、Models、Companions、Danmaku、Clock、OnlineSubtitle、SettingsStore，另补不含关键词的 PlayerQualitySwitch 与 PlayerDanmakuShieldSync |
| `apps/android/src/main/java/com/kiyori/feature/player/Player*.kt` | 24 | 10 | 14 | 面板、绘制、设置，全屏与浮窗两处生产显示入口共用同一层 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/*.kt` | 10 | 6 | 4 | 只查 Connection、Service、MpvPlayerEngine 的命令与确认，插帧字幕保护不等于字幕轨 |
| `apps/android/src/test/java/com/kiyori/runtime/player/Player*.kt` | 10 | 3 | 7 | 补读 PlayerQualitySwitchTest，未将搜索命中数当作覆盖率 |
| 合计 | 62 | 28 | 34 | 62 份均作静态检索，未逐行审查全部文件。表外含分集来源、设置兼容模型、同步入口及番剧测试，不重复扩充分母 |

### 从分集到实际显示

1. `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryActions.kt:81-90,102-114` 按 part 构造新 requestId、cid 和 SRT 闭包。`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:125-132` 取字幕列表与正文，`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:200-218` 以有限非负秒乘 1000 后截为 SRT 毫秒，ASS 才乘 100。例 12.375 秒为 `00:00:12,375`。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerOnlineSubtitle.kt:5-5` 只封装标题、语言与挂起加载器，不持有选择权。
2. `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:3134-3159,1220-1236` 在解析后核队列引用与代次，失败仅当前代报错，成功后真正换集才重开附加资源并作废字幕任务。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerModels.kt:611-623,746-784` 同请求可只改展示，新集构造新状态，字幕与音频延迟为零。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt:17-24,41-50,80-81,155-168` 重开清来源、集表和延迟，旧 revision 不可提交；普通 clear 只清当前数据，保留同片延迟。
3. `apps/android/src/main/java/com/kiyori/feature/player/PlayerPanels.kt:65-79,235-269,415-437` 核选择器 requestId，在线列表按请求与重试序号加载。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1806-1855,2762-2765` 核在线文件 8 MiB、会话 32 份，取消清理临时件，关闭清已登记文件。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:84-87,133-138,666-698` 在外轨增删及调延迟时核 load ID，增删会复用 onFileLoaded 刷新曲目。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:399-434` 由实际列表的单个 selected 推导轨号。
4. `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:489-505,542-548,831-831` 选择外挂，移除限外轨，字幕/音频延迟分别为 ±600/±30 秒。视频字幕由 mpv 渲染，听视频才投影 sub-text。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:350-387` 待跳转时保持目标并清字幕文字，未把该文字拿去驱动弹幕。
5. `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmaku.kt:27-43,46-84,101-116` 取 XML 和 JSON 的首字段为秒，颜色分别在第 4 和第 3 项，过滤后按行排布。`apps/android/src/main/java/com/kiyori/feature/player/PlayerScreen.kt:251-251,519-519`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:96-96` 复用 `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt:24-55,60-74`。绘制二分查询 `媒体秒 − 弹幕延迟`，年龄达到 lifetime 即退出。设置 6 秒、2× 稳速，跟随打开时窗口 6 媒体秒即 3 实秒，关闭时 12 媒体秒即 6 实秒。正延迟 0.5 让 12.375 的弹幕在 12.875 起可见。换速会按新 duration 重排，连续帧效果待测。

## 3. 制度性与根因诊断

渲染层能跳过中间状态，播放命令却依赖完整事件顺序。加载身份能区分集数，无法区分同集内两次选择。相同 requestId 也可对应两次 mpv load。以下轨迹分别检查事件、选择、加载、持久化和局部写入；每次只变一个条件。

- **F85-01**，从 90 秒回到 10 秒，两个绘制帧之间收到 SEEK 与 RESTART。下一帧仍为运行态，seeking 已回到 false，loadGeneration 不变。按 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuClock.kt:13-38`，16 ms、1× 时从 90 前进到约 90.0152，向后样本不满足向前突变，最多减慢 5%。即使两事件之间画过一帧，普通关键帧 seek 的实际落点如 8 秒仍可能早于预置目标 10 秒。暂停、缓冲时保留旧位置本有必要，不能把所有迟到样本当跳转。
- **F85-02**，同集已有内嵌轨 1，用户先加载较慢的在线 A，再选轨 2 或关闭。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1771-1789,1830-1850` 的在线序号未因手选而变化，A 可继续登记并提交 sub-add select。反例是再次选择在线 B 会取消 A。听视频自动列表入口 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:811-835` 也要在启动子任务前核对手选顺序。
- **F85-03**，先确认字幕 +1.5、音频 −0.25，再同 cid 换画质。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerQualitySwitch.kt:3-13` 保留 requestId 及最新目标。会话增加加载代、保留这两个值，内核新 load 归零，轨表回调不带延迟。此后只把音频调为 0 也会成对发出 (+1.5, 0)，字幕突然恢复旧偏移。普通调节失败同样仅提示错误，先写的值不会撤回。是否听见或看见错位取决于轨道和设备。
- **F85-04**，本地和远端各有 2000、2001 个互异已删词，活动文本均为空。合并 4001 个键仍投影为空串，可被编码，随后 decode 拒绝。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:120-132` 在上传前也会编码合并结果，回读路径 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeBackupSelection.kt:25-30` 重新解码。纯本地 4000 个历史删除项再加一词也能触发。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSettingsStore.kt:300-321,427-430` 初始化读显示设置，后续修改不透明度等才会再解账本，不能据此断言启动崩溃。
- **F85-05**，番剧搜索结果在 IO 构造整份状态后、主线程接收前，用户添加本地弹幕并改延迟。添加不改变 revision，回主线程只补新延迟，刚才输入的条目可消失。`apps/android/src/main/java/com/kiyori/feature/player/PlayerPanels.kt:275-297,612-612` 搜索与本地添加可以交叠。若单纯搜索未重叠、添加早于 IO 快照或发生在提交后则无此差异。显式换来源替换列表另验。


## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F85-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:485-517,535-578,1632-1645`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt:46-54`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuClock.kt:19-34` | 反向 seek 在两次帧采样之间完成时，字幕已回到前段，弹幕可能继续显示后段 | 持续读瞬时布尔值，缺最后确认落点标识 | 中 | 只增主进程内存事实，保留 seek 协议 |
| F85-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1771-1789,1806-1819,1823-1854`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:489-493` | 慢在线字幕在手选内嵌、关闭或本地导入后仍可能被自动选中 | 在线任务序号未涵盖其他字幕操作 | 中 | 保留临时文件、SAF、外轨与确认协议 |
| F85-03 | P2 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:149-164,201-207,1131-1141,1879-1889`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:402-407,502-505` | 同片换画质或延迟命令失败后面板可与实际值分离，调另一轨还会重发旧值 | 意图、已确认值与新加载初值混用 | 中 | 只消费现有回执，不改 AIDL 与内核 |
| F85-04 | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt:8-23`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSettingsStore.kt:300-321` | 有效词很少仍可因删除历史写出不可回读账本，后续设置及同步受阻 | 读端限制键数，写端只限显示文本 | 中 | 需兼容设计，删除标记不得截断 |
| F85-05 | P2 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt:82-86,115-140,155-166`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerPanels.kt:289-297` | 同代搜索提交可能撤回刚添加的本地弹幕，输入框已清空 | 查询结果写回了非查询字段 | 低 | 保持本地不上传、来源加载可替换 |

## 5. 分阶段打磨与重构方案

在 50 的逐文件清单先查归属，再按下表文件名检索已归档 51–83 的第 5 章，未见新持有人。下列编号仅为本篇施工分工。已锁路径仅移交差量与断言；先串行确认 W041 已有命令语义，W042 在既有合并中接入，各调度点不产生第二个 Session。新文件均为拟建。

| 唯一负责人 | 独占写入清单（产品根相对路径） | 交付与验收 |
| --- | --- | --- |
| 85-A 弹幕时钟维护人 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerModels.kt`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt`、`apps/android/src/test/java/com/kiyori/runtime/player/PlayerDanmakuClockTest.kt` | F85-01，公开当前 load 内最后落点序号，帧消费一次，保持原 Clock 算法；V85-01、06 |
| 85-B 轨道策略维护人 | 拟建 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerTimedTextPolicy.kt`、`apps/android/src/test/java/com/kiyori/runtime/player/PlayerTrackIntentTest.kt`、`apps/android/src/androidTest/java/com/kiyori/runtime/player/PlayerTimedTextAndroidTest.kt` | F85-02、03，纯函数裁决任务、回执及延迟，设备夹具兼验 F85-01；V85-02、03、06 |
| W042 播放会话持有人 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` 既有锁，85 不另写 | F85-01、02、03，唯一接入确认、作废、关闭，先落点再选轨再延迟；V85-01 至 03、06 |
| 85-C 屏蔽账本维护人 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSettingsStore.kt`、拟建 `apps/android/src/test/java/com/kiyori/runtime/player/PlayerShieldLedgerTest.kt` | F85-04，编码前集中预检和旧账识别；V85-04、07 |
| W006 设置页持有人 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt` 仅交错误呈现差量 | F85-04，添加、删除及样式失败都保留原值、提示原因；V85-04 |
| W018 番剧同步持有人 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt` 仅交上传前拒写断言 | F85-04，合并超限时阻止 PUT，保留 ETag 合同；V85-04 |
| 85-D 附加资源维护人 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt`、拟建 `apps/android/src/test/java/com/kiyori/runtime/player/PlayerCompanionSearchTest.kt` | F85-05，IO 只回传本操作字段，主线程归并；V85-05、07 |

**第一阶段，先固定可重放的边界。** 85-A/B 用离散帧号、请求、load、命令号与合成轨号描述第 3 章事件，不依靠 sleep 命中竞态。85-C 让读取、合并、编码复用键数、单键合法性与有效词总长校验，保留同时间删除优先。先预检再写入原来的两个偏好键，任何失败均不得先发布新设置。已存在超限原文保持只读，标明同步受阻，不自动压缩、重建或上传；旧格式缺账本仍按现有活动词补时间零。W006 必须在新增拒写生效前接住错误，`apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt:143-147,339-346,384-386` 的入口目前处理不一致。样式未改词时可只更新原样式键，保留异常账本并明确显示同步异常。回撤按消费入口、写端、校验器逆序，冻结已异常副本，禁止旧写者继续扩大账本。

**第二阶段，按已确认状态推进。**

- 85-A 给主进程 PlayerSessionState 增加仅内存的落点序号。W042 在匹配用户 RESTART 且无合并后继时登记等待，首个同 load、无 pending、有限位置快照与序号一起发布。再次 seek、换片、失败或关闭作废等待；内部 Surface seek 不登记。绘制用 `(loadGeneration, 落点序号)` 变化触发一次重定位，等待期间冻结原窗口或按已有明确目标预览，保留正常迟到样本的单调与一秒冻结。撤回时先断开帧消费者，再撤发布和字段。
- 85-B 只提供无存储的判断函数。W042 持有 `(requestId, loadGeneration, subtitleRevision)`；在线、手动选轨、关闭、手动外挂字幕和听视频自动查询共享序号。手动切换受理后作废在途在线工作，下载转入内部提交时复核原票据且不自增。音轨操作不使字幕失效。过期结果仅清自己的临时文件，已交给内核的文件依原生命周期释放。已发命令仍按序收实际轨表，旧回执只结自己的记录，不清较新操作的忙态或错误。
- W042 把延迟命令登记为 `(runtime, load, command, 目标值对)`，分开保存最后确认值与最新编辑目标。一次只发一对，连续调节合并最新意图，成功才提升确认值。失败时显示未确认并停止后续自动提交，尤其不能假定两次属性写入原子成功。同 cid 换画质先作废旧命令，进入新 load 按内核零值记录；若同片已有非零确认值，在首个匹配轨表后仅提交一次以保持同片同步，成功后显示生效。外挂刷新复用 onFileLoaded 不重复发，切集永不沿用。若能力不足以确认，保留可见失败。回滚先排空在途命令，冻结回写，再成对撤会话接线与策略，无外部协议变更。

**第三阶段，收敛并发发布并联验。** 85-D 将查询结果分成搜索集表与来源内容两类。主线程核 revision 和 requestId 后，搜索仅对最新值 `copy(episodes, loading, error)`，来源加载仅更新 source、entries、loading、error，保持 delaySeconds 及当前搜索结果。错误只写当前代，取消继续传播。撤回先作废在途任务，再撤结果映射。按 V85-06、07 联验，同一提交先审写集、再验分支、最后看实际时间点与已选轨，缺任一证据保留待验。

## 6. 兼容性、风险与红线核对表

| 约束 | 判据与停止条件 |
| --- | --- |
| R48-01、04、05 | 固定 0.1.0/1、com.kiyori、Gradle namespace、历史路由、AIDL/JNI、Parcelable 和 mpv 协议。兼容源码只作证据，reader 不反依赖 app，Nightmare 执行器和命名空间、WebToApp 独立壳与上游来源锁不动，terminal 仅父仓引用。发现接口差异停止合并 |
| R48-02、03 | UI 不维护第二时钟事实、不自动换源或重试。选轨及命令只经 PlayerSession，弹幕偏好只经原 Store。拒绝、取消和未知分开；附加失败不得导致主视频失败，不伪造已确认 |
| R48-06、07 | 原键、JSON、墓碑、ObjectBox 版本与 UID 备份、离线播放、本机输入、外轨文件授权和清理边界不变。缺本机输入仅记前提，禁止删词、删库、跨会话保存外挂或扫描历史缓存 |
| R48-08 至 10 | README 双语、许可署名、历史交接物与旧待验状态保留；只用合成素材，不记原始字幕、URL、账号或凭据。不改 CI、无上游或旧卡并写，基线漂移先重查文件锁 |

## 7. 防退化制度与自动化守卫设计

1. 帧测试直接调用生产层使用的重定位判断和原 Clock。固定 0、16、32 ms 帧，交换两个事件与绘制的先后，生成已观察、漏观察、内部 seek、两次合并四组。断言序号消费次数和首个落点，不能只检查排序助手。`apps/android/src/test/java/com/kiyori/runtime/player/PlayerDanmakuClockTest.kt:7-46` 的四例包含显式 seeking=true 与持续暂停，`apps/android/src/test/java/com/kiyori/runtime/player/PlayerCompanionPolicyTest.kt:48-52,80-106` 直接查窗口、速度与偏好；实际 Canvas 另有二分循环。
2. 轨道测试替身分别记录命令受理、轨表刷新与完成，人工控制异步完成次序。每个 load 最多一次延迟恢复，过期票据产生零次新增 sub-add。`apps/android/src/test/java/com/kiyori/runtime/player/PlayerQualitySwitchTest.kt:11-29` 现有三例关心同片、降档与位置，需补延迟。实际设备以已知提示音、画面时间码、字幕出现点和所选轨交叉核对，不能由 selected 一项证明渲染。
3. 存储断言 `decode(encode(valid)) == valid`，超限则比较原两个偏好值和模拟上传次数。`apps/android/src/test/java/com/kiyori/feature/anime/AnimeLibraryParityTest.kt:14-26` 已覆盖删除与旧副本重合并，补交集为空的阈值。搜索测试用可控调度器在 IO 完成与主线程发布之间插入本地写入，比较每个字段。每组记录合成编号、基线、命中例数和首差异；过滤器未命中、仅构建成功、跳过设备均不可放行。

## 8. 后续实测与 `verification_pending` 清单

以下命令供后续获准后在产品根串行执行。各项均需兼容 JDK、Android SDK、Gradle 依赖与既有本地输入，拟建类及补例当前不存在。只允许隔离测试偏好与合成资料，禁止访问真实账号。

| 编号 | 状态 | 关联与额外前提 | 建议命令 | 样本与通过、失败判据 |
| --- | --- | --- | --- | --- |
| V85-01 | verification_pending | F85-01 / 85-A、W042，已有类待补可控帧 | `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerDanmakuClockTest` | 90→10、实落 8、连续 10→4、漏采 true、内部 seek 和暂停/缓冲。末次用户跳转只在匹配落点重定一次，正常迟样不倒退，停更一秒冻结才通过。旧窗继续或内部跳转重置即失败 |
| V85-02 | verification_pending | F85-02 / 85-B、W042，拟建，挂起加载器 | `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerTrackIntentTest --tests com.kiyori.runtime.player.PlayerCompanionPolicyTest` | 延迟 A 后依次分试关闭、内嵌 2、本地字幕、在线 B、只调音频、换集。前四种及换集均不能再提交 A，只调音频不误取消，正常 A 仅一次。旧文件占用或错误覆盖新状态即失败 |
| V85-03 | verification_pending | F85-03 / 85-B、W042，拟建轨道类，已有画质类 | `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerTrackIntentTest --tests com.kiyori.runtime.player.PlayerQualitySwitchTest` | (+1.5, −0.25) 后换画质、刷新轨表两次、调音频、切集、晚到旧成功与新失败。只恢复一次，失败明示，切集全零且旧回执不改新值才通过。重复重发、未知冒充成功即失败 |
| V85-04 | verification_pending | F85-04 / 85-C、W006、W018，拟建，隔离偏好和假上传端 | `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerShieldLedgerTest` | 4000 键、4001 键、有效词长 4000/4001、等时删除、原有超限本地账。合法往返，超限提示且无覆盖、无 PUT、不复活才通过。抛出未处理异常、丢墓碑或写后读不回即失败 |
| V85-05 | verification_pending | F85-05 / 85-D，拟建，调度分离 | `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerCompanionSearchTest` | 搜索完成前后各加一条本地弹幕，插入调延迟、清空、换集或显式换源。查询只动集表及状态，换源可替换，旧代不写才通过。吞本地条目、恢复旧数据或误上传即失败 |
| V85-06 | verification_pending | F85-01 至 03 / 85-A、85-B、W042，拟建设备类，兼容 ABI、固定 mpv、合成双轨及可控同片两档源 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.player.PlayerTimedTextAndroidTest` | 用 12.375 秒字幕/弹幕，0.5 秒延迟，1×/2×、正反 seek、听视频、导入移除、换档与切集。稳态显示点与 12.875 的误差不超过夹具一帧加采样间隔，关闭无复选，切集归零才通过。记录间隔及实际轨号，错集、错轨、主视频因附加失败中止即失败 |
| V85-07 | verification_pending | F85-04、05 / 85-C、85-D，已有回归类 | `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.feature.anime.AnimeLibraryParityTest --tests com.kiyori.runtime.player.PlayerCompanionPolicyTest` | 旧副本、已删规则、合法 XML/JSON、重复条目、偏好往返。旧删除不复活、排序和来源过滤不变且两类均实际命中才通过。任何旧断言失败或零命中均失败 |


### 可核验源码摘录

#### F85-01 · PlayerDanmakuLayer 的逐帧输入

`apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt:50-53`

```kotlin
        while (true) withFrameNanos {
            val current = latestState
            time = clock.frame(current.positionSeconds, SystemClock.elapsedRealtimeNanos(),
                !current.paused && !current.buffering && !current.loading && !current.seeking, current.speed, current.seeking)
```

每帧只读取当前 seeking。验收须把完整跳转放在相邻两帧之间，确认还能识别新的落点。

#### F85-01 · PlayerDanmakuClock.frame 的突变方向

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuClock.kt:17-19`

```kotlin
        val sampleChanged = mediaPosition != samplePosition
        val expectedSample = samplePosition + if (wasRunning) ((nowNanos - sampleAt) / 1e9).coerceAtLeast(0.0) * speed else 0.0
        val discontinuity = !first && sampleChanged && mediaPosition > position && abs(mediaPosition - expectedSample) > speed.coerceAtLeast(1.0)
```

向前突变条件不能承接回退。只有确认的用户跳转才能绕过正常的防倒退规则。

#### F85-02 · PlayerSession.loadOnlineSubtitle 的提交判断

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1844-1849`

```kotlin
                if (revision != subtitleRevision || _state.value.request?.requestId != requestId) {
                    downloaded.delete()
                    return@launch
                }
                importedSubtitleFiles += downloaded
                addExternalTrack(requestId, android.net.Uri.fromFile(downloaded).toString(), subtitle.title, true)
```

下载完成时只查在线序号及请求，同请求手选也必须使旧下载失效。过期文件不得占用已登记名额。

#### F85-02 · MpvPlayerEngine.addExternalTrack

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:490-493`

```kotlin
        val before = readTracks().let { if (subtitle) it.subtitleTracks.size else it.audioTracks.size }
        MPVLib.command(if (subtitle) "sub-add" else "audio-add", target, "select", title)
        val after = readTracks().let { if (subtitle) it.subtitleTracks else it.audioTracks }
        check(after.size > before && after.any { it.external && it.selected }) { "文件未产生可用轨道，请检查格式和内容" }
```

添加会请求选中，旧任务可能真正改变字幕。主进程应在发送前判定，兼容层只读。

#### F85-03 · PlayerSession.switchQuality

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1138-1141`

```kotlin
                _state.value = current.copy(request = resolved, loadGeneration = current.loadGeneration + 1,
                    mediaTransport = transport.transport.persistedId, companionLoading = false, seekPreview = null,
                    pendingSeekTargetSeconds = null, seeking = false, positionSeconds = position)
                try { startPendingMediaLoad() } finally { previous?.close() }
```

新加载复制当前会话，未重置或确认音频和字幕延迟。核验要同步查看新 load 的实际属性。

#### F85-03 · MpvPlayerEngine.load

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:403-407`

```kotlin
        applyExperienceSettings(settings)
        setTrackDelays(0.0, 0.0)
        setAbLoop(null, null)
        MPVLib.setPropertyString("sid", "auto")
        MPVLib.setPropertyString("aid", "auto")
```

内核对新 load 重置两种延迟并自动选轨。首份轨表与外轨刷新需要分辨，不能按相同 requestId 认定旧设置仍生效。

#### F85-04 · decodePlayerShieldEntries

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt:8-11`

```kotlin
internal fun decodePlayerShieldEntries(raw: String): Map<String,PlayerShieldEntry> {
    val json = JSONObject(raw)
    require(json.length() <= 4000) { "弹幕屏蔽同步条目过多" }
    return json.keys().asSequence().associateWith { word ->
```

此处计入所有键，删除项也计数。拒写必须发生在持久化或上传前。

#### F85-04 · mergePlayerShieldEntries 与 projectPlayerShieldWords

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt:19-23`

```kotlin
internal fun mergePlayerShieldEntries(local: Map<String,PlayerShieldEntry>,remote: Map<String,PlayerShieldEntry>): Map<String,PlayerShieldEntry> =
    (local.keys + remote.keys).associateWith { word -> listOfNotNull(local[word],remote[word]).maxWith(compareBy({ it.updated },{ it.deleted })) }

internal fun projectPlayerShieldWords(entries: Map<String,PlayerShieldEntry>): String = entries.filterValues { !it.deleted }.keys.sorted().joinToString("\n")
    .also { require(it.length <= 4000) { "合并后的屏蔽词超过 4000 字符" } }
```

合并取键并集，文本投影先滤掉删除项。须同时测总键数和活动词长度，等时删除优先继续保留。

#### F85-05 · PlayerCompanions.search 组装查询结果

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt:139-139`

```kotlin
            mutable.value.copy(episodes = episodes, loading = false, error = if (episodes.isEmpty()) "没有找到匹配剧集" else null)
```

工作线程复制了包括 entries 在内的整份状态。搜索应只产生与剧集查询有关的字段。

#### F85-05 · PlayerCompanions.launch 发布结果

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt:161-163`

```kotlin
                val result = withContext(Dispatchers.IO) { operation() }
                if (token == revision) mutable.value = result.copy(delaySeconds = mutable.value.delaySeconds)
            } catch (error: CancellationException) { throw error }
```

发布时只重取延迟。验收需在两个线程交接间新增一条本地弹幕，同时确认过期与取消仍不能发布。
