---
id: "15"
wave: 3
title: "Compose 后台 Flow 采集泄漏（collectAsState → collectAsStateWithLifecycle）审计"
category: "无障碍、体验一致性、Compose 性能与生命周期采集"
scope: ["apps/android/src/main", "apps/android/src/compatibility", "libraries/reader", "libraries/nightmare", "libraries/webtoapp", "apps", "libraries", "buildSrc", "tools", "ci"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 2
  p2: 4
verification_pending_items: 8
---

# 15 Compose 后台 Flow 采集泄漏（collectAsState → collectAsStateWithLifecycle）审计

## 1. 审计目标、范围、前置基线与扫描方法

**优先修主聊天的隐藏提示确认和审计读取。** 只把收集器换成带生命周期的版本，无法取消已经排定的提示计时器，也无法停止 ViewModel 中独立的数据库观察。本篇把“泄漏”限定为超出显示需要的订阅或副作用。没有证据断言对象永久泄漏、设备耗电幅度或用户已漏读消息。

源码根为 `F:/Project/Kiyori`，相对定位默认指源码库。只读比对双方 `AGENTS.md`、产品 `CONTEXT.md`、`settings.gradle.kts:26–60` 的模块与目录，以及应用壳、记录租约、授权等契约。`libraries/terminal` 只见父仓 gitlink，内部未覆盖。报告库的 `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:1492`、`work/20261226-wave0-perf-apk/plan.md:237–272`、`10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:41–54` 和 `work/20261226-blueprint-e-perf-apk/blueprint.md:17–19` 已处理 B07–B09 的数量投影、省电广播共享、聊天绑定与建议面板。本轮不重报这些项目，不改产品功能，增量是追踪路由隐藏、宿主停止、最后订阅退出和确认事件四个不同时间点。

以 `rg --files -g '*.kt'` 建立分母，按物理路径第一层源码集分类。用 `rg -n -o` 对两种采集名、`stateIn`、`shareIn`、`WhileSubscribed` 查词边界、可选显式泛型与开括号，另查 `SharingStarted.Eagerly` 和 `SharingStarted.Lazily`。用 `git grep -n -o -E '(collectAsStateWithLifecycle|collectAsState|stateIn|shareIn|WhileSubscribed)\(' HEAD -- '*.kt'` 交叉复算紧邻括号的五项。检查别名导入、非 Kotlin 命中、测试字符串和覆盖源。该方法计词法位置，可能遗漏别名封装、多行拆分、生成代码或自定义观察器。`collect`、`LaunchedEffect` 和 `repeatOnLifecycle` 仅沿热点追踪，不混入分母。未执行构建、测试、Lint、仓内脚本或设备命令。

## 2. 现状量化画像与热点分布

全仓 **8,324** 个 Kotlin 文件。严格字面量 `collectAsState(` 为 **1,030**，`collectAsStateWithLifecycle(` 为 **354**，另有显式泛型 **14** 处。因此下表生命周期列计 **368**。例见 `apps/android/src/main/java/com/kiyori/app/ai/shell/AgentSettingsPage.kt:91–111` 的 11 处，以及 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt:139` 的映射流。表内采集、共享列均为“命中文件数 / 词次”，末列按 WhileSubscribed、Eagerly、Lazily 顺序列词次。不同列文件可重叠。

| 物理目录或源码集 | 文件数 | 普通 | 生命周期 | stateIn | shareIn | W / E / L |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android/src/main | 2433 | 174/993 | 28/84 | 8/27 | 0/0 | 6 / 20 / 1 |
| apps/android/src/compatibility | 215 | 4/5 | 0/0 | 1/1 | 0/0 | 0 / 1 / 0 |
| libraries/reader/app 主集和 comic | 1973 | 5/5 | 101/172 | 27/58 | 1/3 | 48 / 13 / 0 |
| libraries/reader/modules | 35 | 0/0 | 0/0 | 0/0 | 0/0 | 0 / 0 / 0 |
| libraries/nightmare 自有、upstream、foxlet 主集 | 251 | 1/1 | 0/0 | 0/0 | 0/0 | 0 / 0 / 0 |
| libraries/webtoapp/src/main | 32 | 3/4 | 4/21 | 0/0 | 0/0 | 0 / 0 / 0 |
| libraries/webtoapp/upstream/app 主集和变体 | 860 | 13/19 | 26/91 | 3/17 | 0/0 | 5 / 12 / 0 |
| libraries/webtoapp/upstream/shell 自有主集 | 5 | 0/0 | 0/0 | 0/0 | 0/0 | 0 / 0 / 0 |
| 其余 apps、libraries 主集 | 64 | 0/0 | 0/0 | 0/0 | 0/0 | 0 / 0 / 0 |
| 上述物理源码小计 | 5868 | 200/1027 | 159/368 | 39/103 | 1/3 | 59 / 46 / 1 |
| apps、libraries 测试集 | 2406 | 3/3 | 0/0 | 0/0 | 0/0 | 0 / 0 / 0 |
| buildSrc 与 tools | 50 | 0/0 | 0/0 | 0/0 | 0/0 | 0 / 0 / 0 |
| 全部 | 8324 | 203/1030 | 159/368 | 39/103 | 1/3 | 59 / 46 / 1 |

主集保留 assets 模板，嵌套模板的两份测试不重计。`apps/android/src/test/java/com/kiyori/platform/services/ChatServiceErrorProjectionTest.kt:48` 和 `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserAdBlockStartupContractTest.kt:98` 是字符串断言，`apps/android/src/test/java/com/kiyori/feature/anime/AnimeScreenTest.kt:918` 是测试中的收集。另有 `ci/test/test_shell_presentation_contracts.py:97–99` 等文本夹具。不得据此批改测试或算成常驻订阅。

`libraries/webtoapp/build.gradle.kts:11–18` 的 prepare 任务向 `libraries/webtoapp/build.gradle.kts:34–39` 的生成源供料。按 `tools/webtoapp/integration.py:22–42` 的 `REPLACED_UPSTREAM_SOURCES` 和 `tools/webtoapp/integration.py:264` 的过滤，19 个上游 Kotlin 文件包含普通 5 文件 6 处、生命周期 7 文件 32 处，已计入物理盘点。只扣这批重复输入，工坊主集与上游合计从 23 / 112 变为 17 / 80，仍未按变体、补丁或可达性收窄。`libraries/webtoapp/shell/build.gradle.kts:198–209` 还筛选共享来源，壳自有目录零命中不代表壳产物没有收集器。

**主模块分域。** 以下路径相对 `apps/android/src/main/java/com/kiyori/`，最后一行纳入该包外 14 个文件。生命周期列中的显式泛型分布为 app 13、settings 1。

| 域 | 文件数 | 普通文件/词次 | 生命周期文件/词次 | 首要判断 |
| --- | ---: | ---: | ---: | --- |
| feature/chat | 240 | 28/347 | 0/0 | 驻留、事件确认、审计 |
| feature/settings | 86 | 30/227 | 1/2 | 偏好与表情写入前校验 |
| app | 96 | 28/107 | 12/40 | 壳级投影与路由副作用分开 |
| feature/extensions | 73 | 9/83 | 2/5 | Pager 邻页与安装任务分开 |
| feature/toolbox | 146 | 17/37 | 5/15 | 普通页面与监控窗口分开 |
| feature/floating | 33 | 5/31 | 0/0 | 非 Activity，逐窗核查 |
| 其余 feature | 384 | 40/90 | 0/0 | 含 anime、bilibili、files 各 13 次 |
| runtime | 677 | 7/43 | 0/0 | 先追调用宿主 |
| integration | 82 | 4/18 | 1/1 | 宿主及适配器 |
| ui | 136 | 5/9 | 7/21 | 复用组件不能假定都在 Activity |
| design | 33 | 1/1 | 0/0 | 主题层单独复核 |
| capability、data、platform 和包外 | 447 | 0/0 | 0/0 | 无直接两类 Compose 采集 |

普通词次前四为 `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:256` 的 `observedCurrentChatIdForTrace` 所在文件 152、`apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:541` 的 `chatStyle` 所在文件 80、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:407` 的 `entries` 所在文件 21、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenHeader.kt:82` 的 `activePrompt` 所在文件 21。计数包括同文件其他函数和条件分支。

以大小写敏感 `*ViewModel.kt` 作可复算子集，148 文件中 31 文件包含 75 个 stateIn，1 文件含全部 3 个 shareIn。主应用 34 文件有 14 / 0，W / E 为 6 / 8。阅读 109 文件有 56 / 3，W / E 为 47 / 12。工坊 4 文件有 5 / 0，W / E 为 5 / 0。图片生成 1 文件均为零。全库 59 个 W 有 44 个写作 `5000`、15 个写作 `5_000`，均为五秒停止宽限。其余非此命名的 28 个 stateIn 中包含 `apps/android/src/main/java/com/kiyori/platform/services/core/ApiConfigDelegate.kt:105–107` 所在文件的 11 个 Eagerly，不能归入 UI ViewModel。仅见一处 Lazily，`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:853`，首订阅延迟启动也不意味着末订阅离开即停。

## 3. 制度性与根因诊断

1. **宿主、页面、窗口各有自己的可见条件。** `docs/doc-src/contracts/product_shell.md:52` 和 `docs/doc-src/contracts/product_shell.md:198` 已约束后台 Back。`apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:474–487` 明确保留 `Screen.AiChat`，`apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:624–638` 把非当前 keepAlive 页纳入 renderKeys，`apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:754` 提供 `LocalIsCurrentScreen`。外层 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:726–728` 把 `aiHostRenderVisible` 交给 placed，`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1448–1466` 仍组合和测量子项。路由键可能仍为当前，而外层不放置 AI 页面。未见该路径逐页覆盖 LifecycleOwner。Activity 保持 STARTED 时单用生命周期 API 仍可收集，Back 开关也不能当作所有页面的显示条件。已有正例 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/RuntimePerformanceScreen.kt:78–94` 先检查 active 和 paused，再 repeatOnLifecycle(STARTED)。
2. **收集、共享和独立任务没有共同的停机条件。** 普通 collectAsState 随组合取消，带生命周期版本默认在低于 STARTED 时停止收集，仍会保留最后显示值。stateIn 的上游取决于 scope 和 SharingStarted。五秒只从最后一个订阅退出时起算，嵌套共享层可能依次计时。来自 init、另一个页面、服务或 Eagerly 派生流的订阅均能维持上游。默认重放缓存不会仅因五秒到期自动清空。对跨账号、跨对话的值需额外验证身份。
3. **状态与动作共用 StateFlow 类型。** 最新列表可以重新获取，提示确认、导入写入、下载控制等有独立语义。只改 collect 无法停止已经启动的 LaunchedEffect。`apps/android/src/test/java/com/kiyori/platform/services/ChatServiceErrorProjectionTest.kt:48` 固定了调用拼写，并未证明隐藏时不消费。本轮在 ci/script 未检出针对 collectAsStateWithLifecycle 或 WhileSubscribed 的直接检查，不能据此断言没有其他动态测试。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F15-01` | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:926`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatToastHost.kt:56–60` | 主页面隐藏后计时器仍可确认提示，队首有提前出队风险 | 确认事件缺少可见条件 | 中 | 需兼容设计 |
| `F15-02` | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:527–536`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:3685–3692` | 审计标题观察常驻，详情增量任务只看面板和对话，隐藏期间仍可能读库、聚合 | UI 投影上游与宿主脱节 | 高 | 需兼容设计 |
| `F15-03` | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/viewmodels/CustomEmojiViewModel.kt:83–93`、`apps/android/src/main/java/com/kiyori/feature/settings/viewmodels/CustomEmojiViewModel.kt:115–124` | 分类流被自身长期订阅，切换目标可在设置不可见时触发初始化 | 选择校正与初始化耦合 | 中 | 需兼容设计 |
| `F15-04` | P2 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:276–285`、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:407–419` | 邻页列表和安装进度观察在非活动页仍可能存活 | Pager 预组合与展示未分开 | 中 | 否 |
| `F15-05` | P2 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt:356–370` | STATS 页三条观察采用两种停止策略，宿主停止后统计和健康查询仍可被失效通知唤起 | 同一路由消费策略分散 | 低 | 否 |
| `F15-06` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderAudioDownloadSheet.kt:74–94` | 下载面板仍打开时，进度变化可能带动后台列表重查 | UI 查询未绑定生命周期 | 中 | 需兼容设计 |

**F15-01 的确认路径。** `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:602–603` 选 MAIN 的 UiStateDelegate，`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:653` 把附件提示交给它。`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:250–258` 已读当前页标志，`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1914–1916` 却直接把事件和 clearToastEvent 交给主 ChatToastHost。计时仅以 event.id 为键，`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatToastHost.kt:158–163` 为 3.5–12 秒。`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/UiStateDelegate.kt:59–76` 在锁内校验队首 ID 后推进队列，能拒绝迟到的旧 ID，无法知道同 ID 是否真的展示过。最直接的反例是在计时中切到同一 Activity 的其他根页面，宿主仍 STARTED。无需假设系统停止后帧时钟仍有动画。若组合已退出，计时按结构化取消，不计为问题。悬浮窗走 `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:238` 的 FLOATING 槽，不能推断两个槽争抢同一队列。

**F15-02 的两条读取链。** `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:947–971` 无条件读取 currentConversationAudit，首次访问后 lazy 内部的 Eagerly 在 ViewModel 范围共享。`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:791` 委托 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt:30–31` 的按 chatId 观察。`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1070` 用告警标记，故不能只在详情打开时订阅标题。另一路从 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:565` 启动，DETAILS 打开时 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:3755–3794` 对新增序号拉取增量、去重排序、按事件类型读取消息并统计字节。已有面板关闭过滤、切会话检查、增量分页和取消传播，无证据表明空闲时持续轮询。隐藏且有新记录才是优先验证窗口。仅收紧标题 stateIn 仍会留下第二条独立任务。

**其余触发条件与反证。**

- F15-03 的 `apps/android/src/main/java/com/kiyori/feature/settings/screens/CustomEmojiManagementScreen.kt:82–93` 订阅分类、目标、表情等。`apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:56–64` 会先处理旧存储并检查初始化标记，已初始化会提前返回，不能把每次重订阅都算作复制。`apps/android/src/main/java/com/kiyori/feature/settings/viewmodels/CustomEmojiViewModel.kt:138–141` 以 activePrompt.value 写入，`apps/android/src/main/java/com/kiyori/feature/settings/screens/CustomEmojiManagementScreen.kt:114–120` 有导入目标核对。简单移除内部订阅会引入过期目标风险。
- F15-04 的 beyondViewportPageCount 为 1。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt:141–167` 对搜索、精选和兼容性过滤后共享五秒。只要邻页仍订阅，超时就不能启动。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:427–429` 独立执行 loadEntriesIfNeeded，改收集器不会自动减少加载请求。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:715–716` 已为通知打开动作单独取消，不能把它当成列表停订证据。
- F15-05 的 webApps 已带生命周期。另两条经 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppStatsRepository.kt:12`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppHealthMonitor.kt:44` 和 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppStatsRepository.kt:95` 到 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppUsageStatsDao.kt:15–16` 的按时间排序与 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppUsageStatsDao.kt:82–89` 的每应用最新记录查询。只有数据变化才可能重查。健康检查由 `libraries/webtoapp/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt:378–385` 的操作回调启动，观察本身不能据此判为联网。
- F15-06 中 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt:547–550` 只在 activeSheet 为 AudioDownload 时挂载。`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:57–80` 发布进度，面板的 show、running、chapterDone 变化在 show 时推进 listVersion，随后 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:114–115` 查本书 DAO。关闭面板已能释放组合，需验证的是面板保留且 Activity 停止的情况。

## 5. 分阶段打磨与重构方案

### 安全替换矩阵

| 宿主及流语义 | 风险级别 | 允许的改法 | 不可跨越的边界 |
| --- | --- | --- | --- |
| Activity 或导航条目自有 Lifecycle，最新展示值 | 低 | StateFlow 用 `collectAsStateWithLifecycle()`，冷 Flow 用 `collectAsStateWithLifecycle(initialValue = 原初值)`，保留加载、错误、空值区别 | 不对 StateFlow 重新指定假初值，不将重订阅等同于刷新命令 |
| 同一 STARTED 下的隐藏根页、Pager 邻页、弹层 | 中到高 | 外层渲染资格与当前路由、实际可见页取交集，再以 STARTED 约束展示收集；只在展示分支挂载观察，保留输入和滚动状态 | 不改全树 Lifecycle，不因隐藏销毁会话，不以 RESUMED 一刀切破坏分屏 |
| 可重建的纯 UI 合并、数据库投影 | 中 | 确认无其他消费者或直接读取后，`stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), initialValue)`；多观察者需要最近值才保留 `shareIn(..., replay = 1)` | 缓存跨身份时按身份过滤或失效，避免旧数据闪现，不叠加多个宽限层 |
| 提示队列、非重放事件、确认、写入 | 高 | 以 owner 的既有事件 ID、队首和可见资格决定确认，隐藏取消展示任务 | 不把无重放事件改作普通状态，不新增第二队列或重放写入 |
| Service、自建 ComposeView、无可靠 ViewTreeLifecycleOwner 的复用内容 | 高 | 已核实窗口 owner 时用窗口显示与销毁条件；无可靠 owner 时保留组合采集并核 detach 和 dispose，明确传入真实 owner 后再评估 | 不套 Activity 或进程生命周期，不虚构永远 STARTED 的 owner |
| 播放、授权、安装、下载、采样、AI 执行及审计写入 | 高 | 仅停展示订阅，继续由原任务 owner 和租约管理 | 不把任务生命周期交给订阅数，不自动重试或隐去失败 |

### Phase 1（低风险快赢）

**15A，F15-05。** 唯一写文件 `libraries/webtoapp/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt`。在 STATS 将 allStats 和 healthRecords 两处改为带生命周期的冷流收集，沿用 emptyList 和已有导航条目 Lifecycle。保留 getOverallStats 的触发点与用户发起的检查。目标是 STOP 释放两条观察。若恢复后新记录不可见，回退这两处，核对 Room 首发和条目 owner。

### Phase 2（核心治本）

**15B，F15-01、F15-02 共用同一界面，合并为一份工单。** 唯一写文件为 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt`。先由壳向 AI 子树提供只读显示资格，复用 aiHostRenderVisible 和当前路由，独立宿主沿自身可见条件。提示须在真正可交互页面，滑动预览不确认。只在合格时组合主 ChatToastHost，配合 `repeatOnLifecycle(STARTED)` 管理展示期或以生命周期状态控制该分支。隐藏即取消计时，重显从 owner 重新读当前队首，回调前再次核对资格，保留按 ID 清除。ChatToastHost 和浮窗调用端均不改。

同工单第二提交仅针对展示读取。把 currentConversationAudit 改为有订阅时活跃的共享流，复用原来的 null 初值，首帧先核对 chatId 再决定告警与详情。建议 `fun acquireAuditPresentation(hostToken: Any): AutoCloseable` 只管理观察租约，按宿主实例去重，退出或 STOP 释放该实例。详情任务依据有效租约、当前对话和 DETAILS 共同启停。保留分页游标、已载页、请求代际和失败显示，恢复从末序号补齐；隐藏不复用切换对话时的清空分支。对话改变才使旧页失效。写入、续发、导出和流式任务完全独立。若出现旧标记或漏页，按提交逆序撤销展示读取和提示改动。与旧 E1 及 14 篇涉及同文件的工作串行合并。

**15C，F15-03。** 唯一写文件为 `apps/android/src/main/java/com/kiyori/feature/settings/viewmodels/CustomEmojiViewModel.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/CustomEmojiManagementScreen.kt`。先把用户操作的目标校验固定在现有 ActivePromptManager 及请求身份上，目标不一致走现有错误呈现。把分类选择校正转为可见期间的派生结果，保留现有选择规则。将首次初始化从可反复启动的纯投影中分开，按目标串行调用原 repository，保留标记与失败。此后撤销 init 对 categories 的永久订阅，对列表和目标显示做生命周期收集。若选择或导入校验失效，整单回退，不清除原偏好和文件。

### Phase 3（长尾清债）

**15D，F15-04。** 仅 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt`。给列表展示层传入 `visible: Boolean`，用当前路由、外层展示资格和 Pager 实际可见页计算，滑动两页可同时绘制，完全离屏后撤收。保留 ViewModel 键、安装任务、滚动恢复、搜索输入和 loadEntriesIfNeeded 的原语义。目标是移除邻页长期订阅，若切页出现空列表或重复请求，回退展示分支。

**15E，F15-06。** 仅 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderAudioDownloadSheet.kt`。把进度展示改成带生命周期收集。列表效果以 show、bookUrl 和有效 STARTED 为条件，保留完成章、运行状态与删除后刷新触发，首次进入和恢复合并同一请求，旧书结果不得回写。保留原 ReadAloudAudioStore 与下载服务。若当前章、删除反馈或完成列表变旧，撤销查询门控和采集改动。

**15F，制度守卫。** 仅新增 `ci/test/test_compose_flow_lifecycle.py`、`apps/android/src/test/java/com/kiyori/feature/chat/AuditPresentationLeaseTest.kt`、`apps/android/src/test/java/com/kiyori/feature/settings/EmojiPresentationTest.kt`。先随对应工单补行为夹具，CI 规则先报告存量，校准后只拦增量。误判时回退该条规则到报告模式，不放宽其他契约。15A–15F 之间不共享可写文件，15D 如使用 15B 的壳展示资格须等其合入。以上路径均为后续建议，本轮无源码改动。

## 6. 兼容性、风险与红线核对表

| 白名单或边界 | 证据和保留理由 | 回滚与禁改项 |
| --- | --- | --- |
| 悬浮聊天与窗口 | `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:394–395` 启动自建 owner，`apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:173` 安装 owner，`apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:337–344` 能只切 GONE，`apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:202` 有 dispose。`apps/android/src/main/java/com/kiyori/feature/floating/FloatingChatWindow.kt:211–215` 走本槽确认 | 自建 owner 不等于缺失 owner。单换 API 不能感知 GONE。保留窗口语义，另测隐藏与永久拆除 |
| 播放和性能监控 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:242–249` 窗口 owner 消费 player.state，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:335–351` 释放。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:319–325` 安装独立 owner，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:432–436` 拆除 | 按 `docs/doc-src/contracts/performance_monitor.md:20–24` 保留记录和浮窗租约。不得停止 PlayerSession、改 :player 或让 Activity 接管采样 |
| 授权、错误和聊天任务 | `apps/android/src/main/java/com/kiyori/feature/github/GitHubDeviceLoginDialog.kt:34` 展示等待态。`docs/doc-src/contracts/github_account.md:30` 要求后台失败返回可见。`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:455` 独立错误态 | 保留 GitHubAuthPreferences 的授权代际、显式取消和错误展示。ChatViewModel 的其他六条 Eagerly 及 ApiConfigDelegate 逐一查同步消费者后再评估 |
| 阅读 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:191–192` 已带生命周期，`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt:719–726` 明确常驻为保持返回首帧排序。该文件 174、274、356 行三处 shareIn 均 replay 1，768 行仍有预览订阅，460–480 行只有样式 2 或 3 且有组才建立逐组预览 | 禁止整体换 W，保留私密访问校验、拖拽、返回首帧和阅读独立进程。`libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaZoomableImageSource.kt:29` 与 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/HtmlContent.kt:187` 属绘制资源状态，先核组合租期。:reader 不依赖 :app |
| 图片生成与工坊 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:92` 仅收 failure，`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:179–183` 日志观察已有 STARTED。`libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:169–176` 已带生命周期 | 保留 :nightmare 原 MainActivity、HarnessViewModel、执行器、命名空间和来源锁。工坊只动宿主覆盖文件，禁止向 :webtoapp:shell 引入 Kiyori |
| 身份、持久化和供应链 | 固定 `0.1.0 / 1`、`com.kiyori`、`com.ai.assistance.operit`、`com.ai.assistance.operit.terminal`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`、`.operit/config.json` | 不改 compatibility、AIDL、JNI、native 协议、历史路由、数据库格式、ObjectBox 版本与 UID 备份。无迁移，回退只撤对应工单 |
| 工程边界 | 原生 Kotlin/Compose 及现有 Rust/JNI，独立 terminal 子模块 | 保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、office-runtime-arm64、local.properties、work、许可证、历史记录及双语 README。缺失本机输入不记缺陷，不新增联网替代 |

## 7. 防退化制度与自动化守卫设计

- **增量静态规则。** 15F 按相对路径、宿主函数和接收者表达式匹配新增位置。分离模板、测试、注释、字符串和覆盖源，包含泛型及 import 别名。已知标准宿主新增普通收集要求记录可重建性与停止条件，悬浮窗仅接受关联 owner、隐藏语义、释放点的逐符号例外。对共享组件和无法解析的接收者提示人工复核。不得按目录整包豁免或自动改源码。夹具覆盖字符串、泛型、同一行多次调用、独立窗口和嵌套模板。
- **订阅图审查。** 标出新增 Eagerly、Lazily、init 内 collect、stateIn 对另一共享流的引用及写入前的 .value。检测到 W 与常驻订阅相连时要求标注真实消费者、停止条件和首帧理由，书架常驻排序作为应通过用例。五秒不是节电承诺。
- **行为契约。** 用可控时钟、假的订阅计数器和取消回调，依次覆盖两个宿主、重复释放、最后一位离开、4,999 毫秒内返回、5,001 毫秒后返回、身份改变。原 ID 迟到不能清掉下一条，隐藏确认次数为零，详情补页按序号去重。虚拟时钟仅验证状态机，Compose 是否拆除、Room 实际重查与耗电用设备证据闭环。记录计数和匿名场景编号，不落正文、凭据和路径。

## 8. 后续实测与 `verification_pending` 清单

以下命令均未执行。使用具备既有本地输入的开发机，新增测试按 15F 落地后运行。设备只用隔离测试数据，串行采集同一版本、同一场景的前后数据。

| 验证单元 | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| V15-01 | verification_pending | `.venv/Scripts/python.exe -B -m unittest ci.test.test_compose_flow_lifecycle`，回放静态规则夹具 | 泛型和增量命中正确，字符串、生成重复输入不报警，窗口无释放证据须复核 |
| V15-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*AuditPresentationLeaseTest" --tests "*ChatServiceErrorProjectionTest" --tests "*ConversationAuditRepositorySearchTest"` | F15-01、02 双宿主租约和队列时序通过，错误可见，停订后恢复无漏页、重复页和旧会话告警 |
| V15-03 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*EmojiPresentationTest"`，切换角色、关闭设置、返回选择器 | F15-03 不向旧目标写入，隐藏后纯展示订阅最终归零，失败显式呈现 |
| V15-04 | verification_pending | `./gradlew.bat :app:dependencyInsight --configuration debugCompileClasspath --dependency lifecycle-runtime-compose`，再串行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 核实解析版本、各宿主编译及 Debug 产物。`apps/android/build.gradle.kts:1589` 仅直接说明 runtime-ktx，不臆测完整依赖图 |
| V15-05 | verification_pending | `adb shell input keyevent KEYCODE_HOME` 与 `adb shell dumpsys activity activities`，分别测试主聊天提示中途切根页、详情后台新增记录、市场相邻页及分屏 | 区分同 STARTED、低于 STARTED 和返回。隐藏不确认提示，重新可见仅推进一次。停止后详情不重查，恢复补齐。F15-04 完全离屏收集退出，安装继续且切回不重复加载 |
| V15-06 | verification_pending | `adb shell dumpsys activity services com.kiyori`，测试悬浮聊天 GONE、显示、销毁，播放小窗、监控记录与设备授权等待 | 活动窗口独立运行，销毁后其组合与订阅释放，录制和授权按各自租约结束，MAIN 与 FLOATING 互不确认 |
| V15-07 | verification_pending | `adb shell input keyevent KEYCODE_HOME`，工坊 STATS、阅读音频下载面板分别保留后退出前台，再从最近任务恢复 | F15-05 两条统计观察停止，恢复为最新值且不新增健康请求。F15-06 下载继续，停止期不因完成章重查展示列表，恢复一次对齐，书架首帧排序不跳 |
| V15-08 | verification_pending | `adb shell perfetto -o /data/misc/perfetto-traces/kiyori15.pftrace -t 30s sched freq idle am wm gfx view`，搭配测试版匿名订阅与 DAO 计数，对照同输入前台、隐藏、恢复各至少三轮 | 分别报告订阅峰值、末退出时刻、查询次数、CPU 调度与恢复首帧。仅调度轨迹不能推出耗电量，节电结论需相同设备和亮度下独立功耗采样 |

### 可核验源码摘录

#### F15-01 · ChatToastHost 的确认计时

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatToastHost.kt:56-60`

```kotlin
    LaunchedEffect(event?.id) {
        val activeEvent = event ?: return@LaunchedEffect
        scrollState.scrollTo(0)
        kotlinx.coroutines.delay(estimateToastDurationMs(activeEvent.message))
        onDismiss(activeEvent.id)
```

计时器以事件 ID 为键，到期直接确认。应在主页面仍在组合、已切走且队首未变的条件下验证没有提前出队，组合已销毁时不作同样推断。

#### F15-02 · currentConversationAudit 的共享范围

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:532-536`

```kotlin
                } else {
                    conversationAuditRepository.observeAudit(chatId)
                }
            }
            .stateIn(viewModelScope, SharingStarted.Eagerly, null)
```

首次访问后，非空对话观察在 ViewModel 内主动共享。验证时应保留可见标题的告警更新，单独核对隐藏期上游是否释放。

#### F15-02 · startConversationAuditPaging 的独立任务

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:3688-3691`

```kotlin
        conversationAuditPagingJob = viewModelScope.launch {
            combine(chatHistoryDelegate.currentChatId, _panelMode) { chatId, panel ->
                chatId.takeIf { panel == ChatPanelMode.DETAILS }
            }.distinctUntilChanged().collectLatest { chatId ->
```

详情任务仅组合对话与面板条件。隐藏且仍处于详情时注入新增记录才能检验增量读取，不能从标题订阅停止推定分页也已停止。

#### F15-03 · categories 的内部订阅

`apps/android/src/main/java/com/kiyori/feature/settings/viewmodels/CustomEmojiViewModel.kt:115-120`

```kotlin
    init {
        viewModelScope.launch {
            categories.collect { currentCategories ->
                val fallbackCategory = currentCategories.firstOrNull()
                if (!fallbackCategory.isNullOrBlank() && _selectedCategory.value !in currentCategories) {
                    _selectedCategory.value = fallbackCategory
```

界面离开后分类校正任务仍可保有订阅。需在切换目标时核对初始化次数及首次可见的选择，不能把初始化入口的调用次数等同于实际复制次数。

#### F15-04 · HorizontalPager 的邻页范围

`apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:281-285`

```kotlin
                beyondViewportPageCount = 1,
                key = { idx -> MarketHomeTab.entries[idx].name },
            ) { pageIdx ->
                when (MarketHomeTab.entries[pageIdx]) {
                    MarketHomeTab.ALL -> MarketTypedListPane(
```

邻页也可进入组合。应以页签实际活动状态核对观察者数量，不能以 Activity 处于前台替代。

#### F15-04 · MarketTypedListPane 的安装状态

`apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:415-417`

```kotlin
    val errorMessage by viewModel.errorMessage.collectAsState()
    val installStates by viewModel.installStates.collectAsState()
    val localInstallStates by viewModel.localInstallStates.collectAsState()
```

两条安装状态流均随组合收集。检查隐藏页停止展示订阅时，还应确认实际安装任务继续并可在返回时读到进度。

#### F15-05 · Routes.STATS 的三条观察

`libraries/webtoapp/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt:363-365`

```kotlin
                val apps by viewModel.webApps.collectAsStateWithLifecycle()
                val allStats by statsRepository.allStats.collectAsState(initial = emptyList())
                val healthRecords by healthMonitor.allHealthRecords.collectAsState(initial = emptyList())
```

同一条目只有应用列表显式感知生命周期。以宿主停止后两条数据流的订阅释放为判据，观察记录本身不能证明执行了网络健康检查。

#### F15-06 · ReaderAudioDownloadSheet 的列表刷新

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderAudioDownloadSheet.kt:89-94`

```kotlin
    LaunchedEffect(show, running, progress.chapterDone) {
        if (show) listVersion++
    }
    LaunchedEffect(bookUrl, listVersion) {
        val url = bookUrl ?: return@LaunchedEffect
        rows = withContext(Dispatchers.IO) { ReadAloudAudioStore.list(url) }
```

面板保持打开且书籍 URL 有效时，完成章节可推动版本变化并重查列表。分开验证停止期间的查询与恢复后的首批数据，下载任务仍归原存储所有者。
