---
id: "12"
wave: 3
title: "全应用空态、加载态、错误态、离线态与权限拒绝 UX 统一"
category: "无障碍、体验一致性、Compose 性能与生命周期采集"
scope: ["apps/android/src/main", "apps/android/src/compatibility", "apps/antigravity-runtime", "apps/codex-runtime", "libraries/reader", "libraries/webtoapp", "libraries/nightmare", "libraries"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-d-dsh-ui-gaps"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 4
verification_pending_items: 8
---

# 12 全应用空态、加载态、错误态、离线态与权限拒绝 UX 统一

## 1. 审计目标、范围、前置基线与扫描方法

优先让用户判断操作是否执行、看到的是哪一份数据、还有哪些安全动作。首批处理扩展导入后的状态不确定、跨成员历史读取失败和编队正文误复制、天气搜索把失败说成无结果。全文只设计已有操作的反馈及验证，不新增产品能力。

导航 · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [分期](#5-分阶段打磨与重构方案) · [兼容](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计)

已核两仓 `AGENTS.md`。产品 `CONTEXT.md:140–141` 的 #5 要求通知权限共用集中流程，#6 要求失败可见，未知提交不得重发。`docs/doc-src/contracts/product_shell.md:250–258` 规定显式授权、手动管理和回调代际。`docs/doc-src/contracts/ai_interaction.md:9` 与 `docs/doc-src/contracts/ai_execution.md:339–351` 区分准备失败、已交接、已知 response 续接。`docs/doc-src/architecture/material_design_system.md:41`、106、163–170 允许专门的详情承载诊断，要求任务级提示可理解、可恢复。

**前置范围。** 报告库 `03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:1345–1365` 与 `work/20261226-wave0-ui-audit/plan.md:69–77` 处理组件、视觉及文案，`work/20261226-blueprint-d-ui-gaps/blueprint.md:3–6` 分出 A 的 15 项与 D 的 77 项，`work/20261226-blueprint-d-ui-gaps/blueprint.md:53`、66、103 已覆盖变更空态布局、工具权限行、文档交接提示。`work/full-audit-2026-12-26/reports/06_dsh_go_ui_coverage_gaps.md:84–90` 已计救援旧数据、密码箱反馈、授权计数和骨架等。本文排除上述问题，只追踪操作结果在调用链中是否丢失。历史数字不进入本次计数。

**范围。** 在源码根用 `rg --files apps libraries -g '*.kt'` 取路径含 `src/main/` 或 `src/compatibility/` 的文件，用 `rg -c` 按相同文件清单交集统计，PowerShell 归组。再人工追查触发、仓库返回、协程、状态消费及动作。XML、文档、测试仅作佐证。分母含上游与辅助模块，不等同于 APK 编入清单。Java、其他 source set、Web 资源、独立 terminal 内部不在量化内。未运行脚本、构建、测试、Lint 或网络，completed 仅指静态审计。

## 2. 现状量化画像与热点分布

表格每格为“命中文件数/命中行数”，同一行同一列只计一次，列可交叉。空列匹配 `EmptyState|isEmpty\(`，载列 `isLoading|ProgressIndicator\(`，错列 `\.message\b|\.localizedMessage\b|stackTraceToString\(`，离列 `(?i)offline|UnknownHostException|NETWORK_UNAVAILABLE|离线`，权列 `Request(MultiplePermissions|Permission)\(|(PERMISSION_DENIED|shouldShowRequestPermissionRationale|ACTION_APPLICATION_DETAILS_SETTINGS)`。入口按 `com/kiyori/feature/` 下一级目录优先归类。空态候选含数据库条件，错误候选含消息正文，离线候选含本地下载，权限列未穷举兼容调用。零值不能证明没有反馈，命中不能证明缺陷。

| 域 | 文件 | 空 | 载 | 错 | 离 | 权 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| about | 3 | 1/1 | 0/0 | 1/1 | 2/6 | 0/0 |
| agreement | 1 | 0/0 | 0/0 | 0/0 | 1/1 | 0/0 |
| anime | 39 | 21/64 | 12/22 | 15/32 | 8/26 | 0/0 |
| assistant | 6 | 2/3 | 1/13 | 1/3 | 0/0 | 0/0 |
| bilibili | 12 | 6/10 | 8/12 | 1/2 | 0/0 | 0/0 |
| browser | 54 | 21/96 | 18/36 | 15/33 | 0/0 | 0/0 |
| camera | 9 | 2/9 | 4/12 | 2/3 | 0/0 | 1/2 |
| chat | 240 | 80/218 | 40/209 | 25/106 | 3/7 | 4/4 |
| demo | 10 | 0/0 | 6/10 | 4/5 | 0/0 | 1/3 |
| documents | 97 | 44/95 | 14/26 | 16/71 | 1/1 | 1/1 |
| extensions | 73 | 27/75 | 31/234 | 21/75 | 0/0 | 0/0 |
| files | 67 | 24/67 | 18/58 | 17/44 | 0/0 | 1/3 |
| floating | 33 | 6/13 | 3/14 | 3/9 | 0/0 | 0/0 |
| github | 3 | 0/0 | 2/3 | 0/0 | 0/0 | 0/0 |
| help | 1 | 0/0 | 1/8 | 0/0 | 0/0 | 0/0 |
| knowledge | 22 | 13/36 | 8/27 | 2/50 | 0/0 | 0/0 |
| permissions | 3 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| player | 24 | 4/8 | 4/8 | 4/6 | 1/1 | 0/0 |
| reading | 4 | 0/0 | 1/1 | 0/0 | 0/0 | 0/0 |
| recovery | 1 | 0/0 | 0/0 | 1/3 | 0/0 | 0/0 |
| scanner | 5 | 0/0 | 1/1 | 0/0 | 0/0 | 1/3 |
| settings | 86 | 35/94 | 29/98 | 17/50 | 1/1 | 0/0 |
| startup | 3 | 1/1 | 2/5 | 1/5 | 0/0 | 0/0 |
| token | 7 | 1/1 | 2/14 | 2/9 | 0/0 | 0/0 |
| toolbox | 146 | 78/288 | 40/74 | 39/116 | 14/39 | 6/9 |
| widgets | 4 | 1/2 | 0/0 | 1/1 | 0/0 | 0/0 |
| workflows | 9 | 5/12 | 5/10 | 2/37 | 0/0 | 0/0 |
| apps/android 其余 main | 1471 | 437/1321 | 67/178 | 252/1285 | 36/129 | 13/21 |
| apps/android 其余 compatibility | 215 | 58/161 | 7/45 | 36/185 | 2/4 | 1/1 |
| libraries/reader | 1996 | 396/897 | 136/392 | 246/580 | 32/66 | 7/12 |
| libraries/webtoapp | 880 | 268/709 | 41/148 | 229/807 | 53/396 | 10/22 |
| libraries/nightmare | 251 | 88/205 | 13/23 | 40/119 | 3/3 | 2/2 |
| 其他库及两引擎辅助应用 | 64 | 8/28 | 0/0 | 8/14 | 0/0 | 1/2 |
| 合计 | 5839 | 1627/4414 | 514/1681 | 1001/3651 | 157/680 | 49/85 |

**主应用 feature 各列最高行数及辨别。** 空 33 行，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:596` 的 `browseSavedLibrary` 是查询条件。载 30 行，`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:603` 的 `ConversationDetailsScreen` 展示进度。错 44 行，`apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:359` 的 `refreshCurrentSearch` 包装异常消息。离 11 行，`apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:90` 的 `offlinePreview` 含预览用途。权 4 行，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherAppScreen.kt:133` 是定位 launcher。进一步窄搜 feature，`getOrDefault(emptyList())` 命中 17 行，本文核实其中 3 行跨成员读取。`stackTraceToString()` 命中 1 行，见 F12-01。直接构造单项或多项运行时权限合约共 10 行，聊天 4、工具箱 2、拍题/扫码/文档/demo 各 1。

## 3. 制度性与根因诊断

多个路径都在数据到达组件前丢失结果类型。列表无法同时表示“成功且为空”和“读取失败”，异常字符串不能表示写入是否完成，权限回调的布尔值无法单独判断下次能否弹窗。统一文案或把所有错误都接到同一个重试按钮会延续这些问题。建议以下约束由各域已有 owner 实现，界面只消费展示字段和允许的动作，不引入全局状态仓库。

| 场景 | 所有者给出的事实 | 界面与动作约束 |
| --- | --- | --- |
| 首读、换对象、刷新 | 对象键、请求代际、是否有同键可信快照 | 首读显示任务及进度，换键清旧投影，同键刷新保留已知内容并标明刷新中。旧回调和取消不能覆盖新请求。 |
| 成功为空 | 已完成、无错误，另带配置和筛选条件 | 未配置引向现有配置，真空说明当前范围，无匹配提供调整筛选。失败或加载中不报零。 |
| 只读失败、离线 | 失败类型、是否部分可用、来源与已有时间戳 | 无数据给内联原因及原对象重读，有缓存标来源和已知新鲜度，未证实断网不笼统归为离线。只允许具名只读操作。 |
| 写入、费用、外发 | 未交接、明确拒绝、已应用待刷新、提交未知 | 准备失败保留输入，已应用只刷新，未知提示核对状态。已知 Responses ID 仅同一 response 续接，禁止重新 POST、换模型、端点或静默直连。 |
| 授权被拒 | 系统当前授权、已请求证据、说明可用性、回调代际 | 明确拒绝的是哪项和未启动的动作。可说明时由用户决定再申请，不再弹窗时可手动管理，回到前台只核对状态，仍需用户启动原操作。 |

**反证及边界。**

- `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingPermissions.kt:27–34` 的 `kiyoriRuntimePermissionsForSdk`、399–412 的系统管理和通知权限列表，以及 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:157–170` 的 `finishOperation` 与 launcher，均应继续复用。`apps/android/src/main/java/com/kiyori/feature/scanner/KiyoriCodeScannerPage.kt:118–119`、151、250–260 结合拒绝记录与 rationale，`apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchScreen.kt:114–127`、143、215 由 `PhotoWorkbenchScreen` 记录申请并在恢复时复查。没有证据认定这里存在自动无限弹窗。
- `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeImageDrawer.kt:50–51` 明说相机拒绝后仍可手动选图。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherAppScreen.kt:132–145`、905–915 接受粗略或精确定位并允许添加城市。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:146–174` 的 `recordPermissionResult` 保留拒绝原因，302–320 的 `handleSlotFailure` 保留已有天气，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherAppScreen.kt:441–471`、497–505、680–700 区分首次等待和有内容的刷新错误。F12-04 限于城市搜索。
- `apps/android/src/main/java/com/kiyori/feature/bilibili/bangumi/BangumiScreen.kt:245–254` 的 `BangumiStatus` 有显式读取重试。`apps/android/src/main/java/com/kiyori/feature/browser/BrowserSelectedTextTranslationDialog.kt:62`、79–96 的 `BrowserSelectedTextTranslationDialog` 明示费用，由用户点击才调用翻译，`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserTranslationClient.kt:152–159`、189 关闭连接重试，参见 `docs/doc-src/contracts/browser.md:128–130`。不能把这类外发接入离线恢复后自动重跑的队列。`apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:247–255`、309–329 保留内容时和空内容时分别显示错误，F12-07 只指目的地选择器。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F12-01` | P1 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:512`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2593` | 导入与导入后重读共用失败弹窗，可能将已写入说成失败，英文异常和堆栈可直接进入可复制详情 | 用字符串表达多阶段提交结果 | 高 | 需兼容设计 |
| `F12-02` | P1 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3174`、`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:458` | 切成员读消息或审计失败被当成空列表，当前会话已有的重试提示在外部视角失效 | 仓库与 UI 先后抹去失败 | 中 | 需兼容设计 |
| `F12-03` | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1548` | 编队事件正文读取失败或仍在等待时可将摘要按“复制正文”复制 | 忽略载荷可用性与来源 | 中 | 否 |
| `F12-04` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:135`、`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:405` | 在线异常随本地命中不同变成无匹配或无标识的部分结果，影响同名城市选择 | 来源状态在解析与合并时丢失 | 中 | 需兼容设计 |
| `F12-05` | P2 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:610` | 首次目录快照失败静默结束等待，脚本列表可能引导用户修改筛选或认为没有包 | 首次读取屏蔽失败，快照未就绪等同于空 | 中 | 否 |
| `F12-06` | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:205` | 麦克风被拒后只给关闭，若系统不再弹窗，继续点录音仍走同一请求 | 缺少拒绝原因对应的管理动作 | 中 | 需兼容设计 |
| `F12-07` | P2 | `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:684` | 复制或移动选目录失败仍报零个文件夹，同路径不能就地重读 | 键只有路径，数量未受成功条件保护 | 低 | 否 |
| `F12-08` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigViewModel.kt:54`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BubbleStyleSheet.kt:72` | 两处气泡目录加载异常均清空样式，管理页甚至显示没有样式 | 读取契约未区分错误与内置项 | 中 | 否 |

**F12-01 · 按实际提交阶段判断结果。** `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:475–501` 在导入前已有类型检查。504–523 读取所选文件、调用 `addPackageFileFromExternalStorage`，再刷新可执行包、插件及错误快照。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2577–2594` 的 `importPackageFileFromExternalStorage` 将非取消异常转成英文前缀加原消息，2617–2619 可产生英文元数据错误，2662、2695–2701 说明发布和最后清理属于不同阶段。即便安装已返回，只要后续刷新抛异常，外层 591–599 仍用导入失败模板拼接完整栈。另一分支 552–579 按英文成功前缀判定，失败透传原消息与新错误。1520–1524 进入 `apps/android/src/main/java/com/kiyori/ui/components/ErrorDialog.kt:13–24` 的 `ErrorDialog`，等宽显示并支持复制。诊断详情是现有合法能力，风险来自普通操作首先展示未筛选诊断和错误提交结论。无法静态证明特定敏感值曾被展示或用户重复导入。应区分输入拒绝、发布后重读失败和未知执行结果，后两者只核对目录，绝不自动再次安装。

**F12-02 · 先修消息仓库再修读视图。** `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3164–3175` 的 `loadChatMessages(chatId)` 传播取消，但 DAO 或 hydrate 失败只记日志并返回空。3181–3188 的分页引用另有传播异常约定。`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:449–480` 的两个 `LaunchedEffect` 再用 `runCatching` 归为空，连协程取消也可能被捕获。`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:780–789`、1698–1705 的 `getEventPage` 和 `getRecentEventsForChats` 直接委托 DAO，后者仅在清洗后 ID 列表为空时明确早退。UI 532–533、598–613、664–679 在外部范围将两个错误均设为 null，结束等待后不能显示 `WorkspaceProblem`。保留 311 行的只读限制，成员、全编队、当前会话分别校验。不能让外部重试走当前会话的加载回调。

**F12-03 · 摘要与正文的复制语义。** `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1689` 接 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:3884–3894` 的 `loadConversationAuditPayloads`，后者重抛取消与异常。`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:742–754` 的 `loadEventPayloads` 读取引用与字节，引用缺失时可抛。`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1532–1549`、1564–1576、1596–1606、1690–1713 的 `SquadEventDetailDrawer` 以 report、事件元数据、摘要依次取值，等待分支只控制内容，标题栏复制不检查 loading。失败与合法无附件走同一展示路径。`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:1131–1149` 的 `AuditTimeline` 已按事件区分加载和错误并保护 Job 身份，可沿用模式。仅当确有正文才称复制正文。

**F12-04 · 同一次查询的两个失败出口。** `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherHttpClient.kt:91–97` 将 HTTP 状态连同正文返回，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:115–136` 的 `searchCities` 将非成功或空体转成空列表，469–489 的 `parseGeocodingResults` 也会把解析异常变成空。另一方面，若在线调用抛错，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:395–408` 只在合并后仍空时才 `getOrThrow`。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/domain/WeatherCityPolicy.kt:51–68` 的 `searchMatches` 负责排序、过滤与去重，无来源失败字段。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:97–103`、118–131、221–248、256 先显示离线匹配，仅捕获异常才显示在线错误与重试。因此 HTTP 失败且无本地命中会提示缩短关键词，有本地命中的在线异常会缺少部分可用提示。成功返回的合法零结果仍需保留。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWeatherTools.kt:95–100` 及 `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:624–629` 同样消费列表。`docs/doc-src/contracts/extensions_workspace.md:39–45` 规定共用 owner 和城市消歧，不可另发查询或修改工具字段。

**F12-05 至 F12-08 的触发与保护。**

- F12-05 · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:119–136` 的 `loadPackageManagerSnapshot` 读取多个集合，167–174 初始为空且 loading 为真。292–325 的 `refreshPackageManagerSnapshot` 失败时返回 false，606–613 首读不提示，1177–1193 传给 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageTabContent.kt:88`、111–123 的 `PackageTabContent`。有搜索时显示未匹配，否则没有脚本。738–744 已有手动刷新并开启失败提示，故不认定永久卡死。单包加载错误列表与整次快照抛异常须分开。
- F12-06 · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:201–206` 拒绝后调用 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:72` 的 `reportError`，`apps/android/src/main/res/values/strings_speech_workbench.xml:39` 已明确文件转写可用。屏幕 537–569 只有关闭，791–797 再按仍在未获权时 launch。没有代码证据表明自动循环，风险是用户重复点击却不能改变结果。保留原 profile、页面、busy 校验和文件模式。
- F12-07 · `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:619–641` 的 `CategoryDestinationPicker` 在 `LaunchedEffect(path)` 读取失败清空目录并保留异常消息，683–695 显示数量及错误，没有同键刷新，根目录返回直接退出。715 行保护确认按钮有效，不得放开。保留 631–634 的目录边界、排除回收站与符号链接约束。
- F12-08 · `libraries/reader/app/src/main/java/io/legado/app/help/config/BubblePackageManager.kt:129–135` 的 `loadEntries` 成功一定含 `builtinEntry()`。`libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigContract.kt:7–13` 缺读取错误字段，27 行已提供 `Refresh`。`libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigViewModel.kt:51–63` 的 `refresh` 将异常映成空并结束 loading，`libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigScreen.kt:119–136` 显示 `libraries/reader/app/src/main/res/values/strings.xml:3968` 的 `bubble_empty`。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BubbleStyleSheet.kt:66–75`、113 的快捷列表也丢失原因。证据只指整次加载抛错，不假定某个坏包一定引发整次异常。

## 5. 分阶段打磨与重构方案

下列每个工单独占列出的文件。新增测试名均为提案。主应用资源各单独占 `apps/android/src/main/res/{values,values-en,values-es,values-id,values-ko,values-ms,values-pt-rBR}/strings_ux12_<单号>.xml`，单号为小写 a 至 f，花括号表示逐目录展开，同语言既有等义资源优先复用。阅读只用自己的资源。先合入保护用例，验收未通过时整单撤回，不按页面拆开回退数据层。

### Phase 1（低风险快赢）

- **A / F12-03** · `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt`、拟新增 `apps/android/src/test/java/com/kiyori/feature/chat/details/SquadPayloadStateTest.kt`。在抽屉内按 eventId 和本次读取序号投影 `Loading / Failed / Ready(kind,text)`，kind 区分报告、元数据、摘要。等待或失败不允许复制正文，失败显示原因并可重读该事件，合法仅摘要时标明“复制摘要”。取消重抛，切事件清除已复制提示。继续由原 ViewModel 调仓库。
- **B / F12-07** · `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt`、`apps/android/src/test/java/com/kiyori/feature/files/FileManagerCategoryActionsTest.kt`。将目录读取键扩为 `root,path,attempt`，按钮只递增 attempt，不调用 `onChoose`。路径变化和等待时不沿用旧计数，失败显示“目录未读取”及本地化原因，只有同键成功才可确认。保留上退与关闭，文件移动或复制仍归原 manager。

### Phase 2（核心治本）

- **C / F12-01、F12-05** · `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt`、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt`、拟新增 `apps/android/src/test/java/com/kiyori/feature/extensions/screens/PackageImportFeedbackTest.kt`。同一页面的两个缺口合单。由原 PackageManager 增加内部 `importWithOutcome(path): ImportOutcome`，在实际提交点记录未开始、明确拒绝、已发布或结果待核对。公共字符串接口保留，仅作既有消费者适配，UI 不解析英文。文件流无法打开时停止，未发起写入。写入与快照刷新分开捕获，取消继续传播，已发布或不确定时给核对说明，只委托原目录刷新。快照区分未取得、读取中、有效、失败，保留同目录旧数据并标明过期，首读失败截住空态。导入与刷新同一时间只接受一次操作，锁外展示提示，避免 Snackbar 长时间占锁。普通弹窗只显示本地化阶段、分类和动作，诊断保留经白名单筛选的阶段与错误码，不传栈、文件路径、配置、用户正文。不要改公共 `ErrorDialog` 全局行为。
- **D / F12-02** · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/details/ConversationDetailsTest.kt`。在原 owner 抽出 `loadChatMessagesOrThrow(chatId)`，共用 DAO/hydrate，旧入口保持原契约。只读预览使用严格入口，审计沿用原 API。`scopeKey + tab + attempt` 确定展示代际，读取异常转成本地化 `WorkspaceProblem`，仅重读对应范围。空 ID、切页、取消、旧结果晚到分别处理。不得恢复编辑、跨角色发送、切换主聊天或重新触发执行。
- **E / F12-04** · `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCityManageScreen.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherCityPolicyTest.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherUiRobolectricTest.kt`。解析层区分合法无结果、非成功 HTTP、空体、破损响应。由原仓库一次查询产生 `CitySearchResult(matches, onlineFailure)`，沿用原地区过滤、去重与限量。UI 标识仅本地候选，保留现有明确重试并防并发旧结果。工具仍经原列表接口及现有失败通道，不能把远端失败投影为成功零条或悄然选首个本地同名项。工具字段、已保存城市、凭据与数据源选择保持不变。产品域联审后再合入，禁止额外联网回查。

### Phase 3（长尾清债）

- **F / F12-06** · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModelTest.kt`。让既有状态区分麦克风拒绝与服务异常，不比较翻译字符串。待回调禁止再次 launch，首次 rationale 为 false 不能认定永久拒绝。明确拒绝后给手动系统管理入口，沿用 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingPermissions.kt:399` 的 `launchKiyoriApplicationPermissionSettings` 或现有授权页，启动失败可见。设置返回仅验当前权限，不自动录音，不请求通知权限。文件转写继续由用户自行选择。
- **G / F12-08** · `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigContract.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BubbleStyleSheet.kt`、拟新增 `libraries/reader/app/src/test/java/io/legado/app/ui/config/bubble/BubbleReadStateTest.kt`、`libraries/reader/app/src/main/res/{values,values-zh,values-zh-rCN,values-zh-rHK,values-zh-rTW}/strings_bubble_read.xml`。读取仍归 BubblePackageManager，两个入口共用模块内读取结果映射。管理页接 `BubbleConfigIntent.Refresh`，快捷页同键显式重读。取消原样传播，失败不清可信同键结果，不将旧目录当作可写依据。保留编辑草稿和当前样式，不触发应用、删除、导入或切换渲染方式。

## 6. 兼容性、风险与红线核对表

| 边界 | 保留项与验收红线 | 回滚 |
| --- | --- | --- |
| 所有权与提交 | A、D 只读历史，B 只读目录，C 写入与刷新可分辨，E 不改变配置，F 以系统权限为准，G 不改样式事实。未知结果不得重发、重写或伪称未执行。 | 失去对象隔离或错误触发副作用立即停合对应单。已发生的外部提交只查状态，不逆向补写。 |
| Android 兼容 | 固定 `0.1.0/1`、`com.ai.assistance.operit`、`com.ai.assistance.operit.terminal`、`com.kiyori`。不变更 `apps/android/src/compatibility/`、Java/AIDL、JNI、原生协议、历史路由、`.operit/config.json` 与 `BuildConfig.OPERIT_MARKET_COMPAT_VERSION`。 | C、D 保留原签名，整单撤回，无接口迁移。 |
| 存储与安装 | 不改 Room、ObjectBox 版本及 UID 备份、持久格式、市场校验、安装顺序与原回滚约束。用户文件、凭据、历史均非测试夹具。 | C 仅核对已安装清单，B、G 不删文件，不从旧快照回灌。 |
| 进程与离线 | Kotlin/Compose 与既有 Rust/JNI 保持。`:reader` 无反向 app 依赖。保留 `:nightmare` 的原 `MainActivity`、`HarnessViewModel`、执行器和命名空间，`:webtoapp:shell` 独立，`libraries/terminal` 仅父仓边界。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo 等离线能力。 | E、G 按模块撤回，不换源、不要求联网。 |
| 交付 | `apps/android/libs/office-runtime-arm64`、`local.properties`、忽略的 AAR 缺失不记缺陷。保护 `work/`、`docs/TODO/history/`、许可证。根 README 两语版均不改，未来涉及须五项说明和双语核对。 | 只撤相关工单，保留历史和验证记录。 |

## 7. 防退化制度与自动化守卫设计

- 建议在改动差异上用 Kotlin PSI 或 Lint 检测 owner 的读取结果经 `getOrDefault(emptyList())`、`getOrNull().orEmpty()` 或 catch 返回空后直接进入空态条件的路径。追踪取消分支是否重抛，允许纯集合变换、明确合法零结果、另有可达的错误标志。先报告候选，仅对上述确认的具体消费点设阻断。
- 在导入流追踪 `Throwable.message`、`stackTraceToString` 和原始服务文本向 Snackbar、可复制正文及 `ErrorDialog` 参数的传播。用户提示应来自资源和安全类别，专门诊断界面单独审核。测试放入无敏感信息的哨兵字符串，断言普通反馈、剪贴板不含哨兵。禁止仅删日志使操作不可诊断。
- 用可控假仓库记录调用类型、次数与对象键。依次注入成功零条、异常、取消、A 慢 B 快、重复点击、回到前台。断言每个失败态只有合规动作，读取重试不触发写入或网络 POST。已知 ID 只准原响应续接。天气只对明确的只读 GET 计入原网络重试策略，不能把传输层重试次数与 UI 意图次数混算。
- 权限以系统快照和受控 ActivityResult 为准。测试首次未询问、可再次说明、不再弹窗、切换 profile、设置返回和旧回调。对新增通知 launcher 阻断集中流程之外的请求，排除纯权限检查。阅读模块依赖检查不得引用宿主符号，资源校验同时比对同名占位符和动作语义。

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。建议在具备正式输入的环境按工单实现后串行运行，Windows 源码根执行。拟新增类须先随对应工单落地。涉及设备的操作仅在隔离测试账号、合成数据和可控服务中验证，Gradle 通过不代替现场。

| 单元 | 状态 | 建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V12-01 | verification_pending | C 导入 · `.\gradlew.bat :app:testDebugUnitTest --tests "*PackageImportFeedbackTest" --no-daemon` | 注入无流、元数据错误、发布后重读失败、提交未知、取消与连点。未启动写入为零次，已交接最多一次，点核对只重读。正文、复制无哨兵与堆栈。 |
| V12-02 | verification_pending | D 成员 · `.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationDetailsTest" --no-daemon` | 消息 DAO、hydrate、成员审计、全员审计分别抛错，可见对应错误。成功空才展示空，切成员后旧结果不回写，无发送、编辑或续跑。 |
| V12-03 | verification_pending | A 事件 · `.\gradlew.bat :app:testDebugUnitTest --tests "*SquadPayloadStateTest" --no-daemon` | 延迟、引用缺失、读取失败均不可复制正文，合法无附件明确摘要，成功后文本与标签对应。切事件不复用旧结果。 |
| V12-04 | verification_pending | E 天气 · `.\gradlew.bat :app:testDebugUnitTest --tests "*WeatherCityPolicyTest" --tests "*WeatherUiRobolectricTest" --tests "*WeatherToolRegressionTest" --no-daemon` | 假服务分别返回合法无结果、503、空体、坏 JSON、传输中断，各配本地有无候选。仅成功空提示无匹配，部分可用有标记，重试不换源、不额外提交，工具无伪成功。 |
| V12-05 | verification_pending | C 快照 · `.\gradlew.bat :app:testDebugUnitTest --tests "*PackageImportFeedbackTest" --no-daemon` | 独立测试首次失败、旧快照刷新失败、合法空、筛选空和单包解析失败。成功后消除旧错误，刷新不会触发导入，等待与空态互斥。 |
| V12-06 | verification_pending | F 录音 · `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechToTextViewModelTest" --no-daemon`，设备 `adb shell am start -a android.settings.APPLICATION_DETAILS_SETTINGS -d package:com.kiyori` | 分别实测 Android 12 与 13+ 拒绝、重复点按和手动管理返回。未额外请求通知、未自动录音、旧 profile 不启动，文件模式仍可选。另从应用内点管理入口验证跳转。 |
| V12-07 | verification_pending | B 目录 · `.\gradlew.bat :app:testDebugUnitTest --tests "*FileManagerCategoryActionsTest" --no-daemon` | 注入根目录、子目录不可读和恢复。失败无虚假数量，不可确认。同路径重读不调用复制或移动，越界目录始终拒绝。 |
| V12-08 | verification_pending | G 气泡 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*BubbleReadStateTest" --no-daemon` | 首读异常、已有样式刷新失败、取消后重进均不报无样式，两个入口能重读。成功至少有内置项，操作次数中应用、删除和导入均为零。 |

对上述界面另用同一提交的测试构建（建议命令 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`）在窄屏、大字号、横竖切换和离开后返回复核。记录构建 SHA、系统版本、失败注入点、屏幕语义及脱敏调用计数，无证据继续保持待验。

### 可核验源码摘录

#### F12-01 · PackageManagerScreen 导入与强制刷新

`apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:511-515`

```kotlin
                                            val errorsBeforeImport = packageManager.getPackageLoadErrors()
                                            val importMessage = packageManager.addPackageFileFromExternalStorage(tempFile.absolutePath)

                                            val available = packageManager.getExecutableAvailablePackages(forceRefresh = true)
                                            val allAvailable = packageManager.getAvailablePackages()
```

导入调用先返回，目录仍需重读。强制刷新异常时须核对已发布状态，不能据此重新安装。

#### F12-01 · PackageManagerScreen 的 importErrorMessage

`apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:594-598`

```kotlin
                        importErrorMessage =
                            resources.getString(
                                R.string.import_failed,
                                e.message ?: resources.getString(R.string.unknown_error)
                            ) + "\n\n" + e.stackTraceToString()
```

该捕获分支把消息和异常栈接入同一失败说明。验收应区分提交阶段与脱敏诊断，不据此推断曾暴露特定内容。

#### F12-02 · ChatHistoryManager.loadChatMessages

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3170-3174`

```kotlin
                hydrateMessages(chatId, messageEntities)
            } catch (e: Exception) {
                if (e is CancellationException) throw e
                AppLogger.e(TAG, "加载聊天消息失败", e)
                emptyList()
```

仓库传播取消，但读取或组装的其他异常在此返回空。另一路历史引用分页有独立的异常约定。

#### F12-02 · ConversationDetailsScreen 的 scopedExternalMessages

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:455-459`

```kotlin
        scopedExternalMessagesLoading = true
        scopedExternalMessages = runCatching {
            withContext(Dispatchers.IO) { ChatHistoryManager.getInstance(appContext).loadChatMessages(messageScopeChatId) }
        }.getOrDefault(emptyList())
        scopedExternalMessagesLoading = false
```

即使下层传播失败，上层仍会把失败替换成空列表。跨成员读应绑定原范围重试，并让取消继续传播。

#### F12-03 · SquadEventDetailDrawer 的 payloads

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1546-1549`

```kotlin
    LaunchedEffect(event.eventId) {
        loading = true
        payloads = runCatching { withContext(Dispatchers.IO) { onLoadPayloads(event.eventId) } }.getOrDefault(emptyList())
        loading = false
```

读取失败也结束等待并提供空集合。核验时应区分尚未返回、确实没有载荷以及读取失败。

#### F12-03 · SquadEventDetailDrawer 的 fullDisplayText

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1574-1576`

```kotlin
            ?.let { raw -> runCatching { JSONObject(raw).toString(2) }.getOrDefault(raw) }
    }
    val fullDisplayText = reportBody ?: metaBody ?: event.summary
```

报告与事件元数据都缺席时该值取事件摘要。展示摘要合理，复制动作仍需以实际来源命名。

#### F12-03 · SquadEventDetailDrawer 的复制回调

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1596-1600`

```kotlin
                    IconButton(
                        onClick = {
                            context.copyPlainTextToClipboard("编队事件", fullDisplayText)
                            copied = true
                        },
```

回调直接复制展示值。测试须在载荷返回前触发，核实摘要不会以正文身份复制。

#### F12-04 · OpenMeteoProvider.searchCities

`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:134-136`

```kotlin
        val resp = WeatherHttpClient.executeGet(req, httpClient)
        if (!resp.isSuccessful || resp.body.isBlank()) return emptyList()
        val all = parseGeocodingResults(resp.body)
```

非成功响应与空体都在解析前返回空。验收应与查询成功但无匹配分别断言。

#### F12-04 · WeatherRepository.searchCities

`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:405-407`

```kotlin
            val matches = WeatherCityPolicy.searchMatches(online.getOrNull().orEmpty(), offline, preferOnline, adminFilter)
            if (matches.isEmpty()) online.getOrThrow()
            matches
```

仅当合并结果为空才传播在线异常。离线有匹配时仍需保留在线来源的失败状态。

#### F12-05 · PackageManagerScreen 首次调用 refreshPackageManagerSnapshot

`apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:606-611`

```kotlin
    LaunchedEffect(Unit) {
        if (
            refreshPackageManagerSnapshot(
                showSuccessMessage = false,
                showFailureMessage = false,
            )
```

首次加载显式关闭失败提示。应验证首次快照失败不会进入无包或无搜索结果的展示，保留手动刷新。

#### F12-06 · SpeechToTextScreen 的 permission 回调

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:201-205`

```kotlin
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val requestedProfile = pendingPermissionProfile
        pendingPermissionProfile = null
        if (granted && currentScreen && profile?.id == requestedProfile && !state.busy) profile?.let { model.start(it, language) }
        else if (!granted) model.reportError(localizedResources.getString(R.string.speech_stt_mic_denied))
```

授权成功检查页面、配置与忙碌状态，拒绝只报告错误。核对系统不再弹窗时的管理动作，仍保留文件转写。

#### F12-07 · CategoryDestinationPicker 的 directories

`apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:636-638`

```kotlin
        } catch (cancelled: CancellationException) { throw cancelled
        } catch (failure: Exception) { directories = emptyList(); error = failure.message ?: "无法读取目录"
        } finally { loading = false }
```

取消会向外传播，其他异常清空目录并结束等待。错误状态应支持原路径重读，保留确认按钮的现有限制。

#### F12-07 · CategoryDestinationPicker 的 FileManagerCategoryPathBar

`apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:683-687`

```kotlin
                        FileManagerCategoryPathBar(path.removePrefix(root).trim('/'),
                            if (loading) "读取中" else "${directories.size} 个文件夹", rootLabel = if (root == "/") "设备目录" else "内部存储") { target ->
                            path = if (target.isEmpty()) root else File(root, target).path
                        }
                        error?.let {
```

路径栏以等待状态决定是否报数，错误另行展示。读取失败时不能把清空后的长度当作真实目录数。

#### F12-08 · BubblePackageManager.loadEntries

`libraries/reader/app/src/main/java/io/legado/app/help/config/BubblePackageManager.kt:129-132`

```kotlin
    suspend fun loadEntries(): List<Entry> = withContext(IO) {
        listOf(builtinEntry()) + loadLocal().sortedWith(
            compareByDescending<Entry> { it.config.updatedAt }
                .thenBy { it.config.name }
```

正常返回至少包含内置项。即使没有本地安装包，成功也不会产生零项列表。

#### F12-08 · BubbleConfigViewModel.refresh

`libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigViewModel.kt:53-57`

```kotlin
            _uiState.update { it.copy(loading = true) }
            val entries = runCatching { BubblePackageManager.loadEntries() }.getOrDefault(emptyList())
            _uiState.update {
                it.copy(
                    entries = entries,
```

整次加载抛错时空集合进入管理页状态。应用读取失败分支保留可用快照，不能推断某个坏包必然触发整次失败。

#### F12-08 · BubbleStyleSheet 的 entries

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BubbleStyleSheet.kt:70-74`

```kotlin
    LaunchedEffect(show) {
        if (show) {
            entries = runCatching { BubblePackageManager.loadEntries() }.getOrDefault(emptyList())
            activeDirName = BubblePackageManager.activeDirName()
            forceSoftware = BubbleSettings.forceSoftwareParagraphBubble
```

快捷面板也把失败变成空集合。两处应在阅读器内部共用一致的错误语义，保持模块独立。
