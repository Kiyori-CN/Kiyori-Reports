---
id: "14"
wave: 3
title: "Compose 重组热点、状态稳定性与列表虚拟化深度审计（增量深挖）"
category: "UI 性能与 Compose"
scope: ["apps/android/src/main/java/com/kiyori", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/model", "libraries/reader/app/src/main/java/io/legado/app"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-e-perf-apk-security", "20261226-wave0-perf-startup-apk"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 4
verification_pending_items: 9
---

# 14 Compose 重组热点、状态稳定性与列表虚拟化深度审计（增量深挖）

**先复核书架快照和 Markdown 布局失效，再处理剪辑吸附与题号网格。** 四者分别涉及旧状态、旧绘制指令、随播放位置重建排序表、单个可见项展开全部题号。优先级按触发链和后果给出，未测量掉帧、内存或用户触发率。第 2 章末附逐文件清单，可直接搜索文件名或跳至[发现清单](#findings14)、[实施计划](#plan14)、[实测清单](#verify14)。

## 1. 审计目标、范围、前置基线与扫描方法

只读 F 盘双仓库。按总索引的 main 双 SHA 取证。报告库路径以 Kiyori-Reports 为根，其余代码、构建与产品文档路径以 Kiyori 为根。完成表示静态清点和方案交付。未执行构建、项目脚本、测试、Lint、设备或联网操作。没有产品改动。没有设备证据时不将风险写成故障。

### 前置工单边界

已读报告库 `10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:10`、`work/20261226-blueprint-e-perf-apk/blueprint.md:16–21`（E1）与 `work/20261226-wave0-perf-apk/plan.md:235–304`（3.1A–C）。施工图观察点为 68fc7760，以下数字全部来自当前源码。

| 已覆盖 | 保留原工单 | 本轮增量 |
| --- | --- | --- |
| B06 / B07 / B08 | 壳层位移和透明度、负一屏计数、省电广播合并 | 不改壳、玻璃、全局采集或动效策略。检查时间轴自身吸附算法和手势的捕获范围。 |
| B09 | AIChatScreen 输入栏、建议层的重复订阅与隐藏期 | 不改订阅。跟到主消息投影、悬浮全屏、定位结果身份、Markdown 绘制缓存。 |
| B10 | 页签按 profile 过滤及列表发布契约 | 核对网格、卡片缩略图、sessionId 与捕获对象。过滤留在 3.1C。 |
| B11 | FileManagerActionsUi 与 FileManagerHistoryDrawer 结果身份 | 旧两处只入清点。另追 FileManagerCopyUi 传输队列与双窗格行。保留 UNKNOWN。 |

核对双方 `AGENTS.md`、`CONTEXT.md`，尤其产品 `CONTEXT.md:39–78`、`CONTEXT.md:137–153`、`docs/doc-src/contracts/browser.md:5–13`、`docs/doc-src/contracts/legado_md3_reading.md:56–64`、`docs/doc-src/contracts/toolbox_workbench.md:70–94`。本报告处理渲染投影、失效和复用。生命周期收集交给 15，数据库、协议、启动时序及业务改造不在工单内。

### 范围与复算规则

全库 `rg --files -g '*.kt'` 共 8,324 个路径。限定下列生产源码得到 623 个文件。以 `@Composable` 或 LazyColumn、LazyRow、LazyVerticalGrid、LazyListScope、LazyGridScope 标识符筛出 401 个候选文件。测试、模板、第三方上游与手写 Lazy 内核均不作为页面 DSL。兼容模型只作反证，不混进分母。取证使用 PowerShell 只读展开和 rg 多行检索，按文件及起始行合并，另用单行调用点核对转发、别名及位置参数。

| 范围 | 目录或单文件，子目录递归 |
| --- | --- |
| 聊天 | `apps/android/src/main/java/com/kiyori/feature/chat/`，加 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt` |
| Markdown | `apps/android/src/main/java/com/kiyori/ui/common/markdown/` 与 `apps/android/src/main/java/com/kiyori/ui/common/displays/Markdown*.kt` |
| 文件 / 浏览器 | `apps/android/src/main/java/com/kiyori/feature/files/` 与 `apps/android/src/main/java/com/kiyori/feature/browser/` |
| 书架 / 正文 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/` 与 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/`，正文另含 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt` |
| 剪辑 / 题库 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/` 与 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/` |
| 设置 | `apps/android/src/main/java/com/kiyori/feature/settings/`、`apps/android/src/main/java/com/kiyori/ui/components/settings/` 与 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettings*.kt` |

## 2. 现状量化画像与热点分布

### 参数与分配候选

| 页面 | kt | 候选文件 | 函数 | 涉集函数 | 集合参数 | 函数参数 | 造 | 变 | 正 | 派 | 新 | 委 | 赋 | 字面量 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 聊天 | 241 | 141 | 505 | 72 | 118 | 656 | 207 | 303 | 45 | 7 | 65 | 651 | 204 | 1508 |
| Markdown | 20 | 13 | 38 | 4 | 5 | 12 | 53 | 15 | 8 | 2 | 6 | 32 | 91 | 30 |
| 文件 | 67 | 34 | 106 | 17 | 22 | 225 | 61 | 51 | 4 | 0 | 11 | 188 | 12 | 666 |
| 浏览器 | 54 | 45 | 255 | 33 | 40 | 779 | 67 | 97 | 0 | 1 | 5 | 264 | 25 | 770 |
| 书架 | 12 | 5 | 32 | 10 | 11 | 66 | 4 | 8 | 0 | 9 | 2 | 22 | 0 | 219 |
| 正文 | 118 | 63 | 240 | 25 | 35 | 534 | 59 | 112 | 1 | 3 | 30 | 338 | 28 | 1020 |
| 剪辑 | 6 | 6 | 38 | 3 | 3 | 124 | 29 | 21 | 0 | 0 | 33 | 69 | 9 | 412 |
| 题库 | 8 | 8 | 62 | 11 | 14 | 101 | 38 | 58 | 0 | 0 | 1 | 114 | 5 | 438 |
| 设置 | 97 | 86 | 330 | 44 | 56 | 657 | 168 | 177 | 7 | 4 | 15 | 774 | 66 | 1803 |
| 总计 | 623 | 401 | 1606 | 219 | 304 | 3154 | 686 | 842 | 65 | 26 | 168 | 2452 | 440 | 6866 |

- 函数取 `@Composable` 后常规命名函数声明，平衡形参括号，记录注解行。涉集函数直接接收 `参数名: List<…>`、`Map<…>` 或 `Set<…>`（L/M/S 分别为 253/34/17 处），同形 Mutable 前缀直参为 0。函数参数列单独数 `名称: (参数) ->` 型简单回调，允许单注解、suspend，嵌套括号和别名会漏。Map 作为返回值、容器内部的集合和跨模块模型不冒充直参。类属性另追下游。
- 造为 listOf/mapOf/setOf 及对应 mutable 工厂、buildList/buildMap、HashMap/ArrayList/HashSet/LinkedHashMap/LinkedHashSet。变为点调用 map/filter/mapIndexed/sorted/sortedBy/groupBy/chunked/toList/toSet/toMap/distinct/associateBy。正为 Regex 与 .toRegex。派、新为 derivedStateOf、rememberUpdatedState。委、赋为有初始化的 var 名称后接 by 或等号。按词后紧邻空白可选再接调用、泛型或尾随块的口径，逐处计数。
- 字面量取 `on[A-Z]开头的名称 = {` 及 itemContent/content/key/contentType/modifier/label/actions/title/trailingIcon/leadingIcon/icon/text/confirmButton/dismissButton/navigationIcon 同形赋值。按源码行计每次命中，同行两次保留两次。回调声明与字面量可重叠。组合内、remember 内、绘制、Effect、事件、文件级辅助函数以及注释均可能命中。仅下文核过作用域的点作为发现。正则无法解析所有 Kotlin 注解、接收者、类型别名、间接槽位或动态调用。
- 造、变、正合计 1,593 处文本候选。较密集者有 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1786`（文件合计 43）、`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:643`（37）、`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt:99`（34）。排序只用于筛选。正文一次最多排列前中后三页，不能仅凭次数认定为大列表。

### Lazy 声明分母与缺口

| 页面 | 文件 | 列 | 行 | 网 | 批双 | 批键 | 批型 | 批空 | 单双 | 单键 | 单型 | 单空 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 聊天 | 32 | 36 | 6 | 0 | 5 | 27 | 0 | 8 | 7 | 63 | 0 | 19 |
| Markdown | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 文件 | 8 | 8 | 0 | 1 | 3 | 7 | 0 | 3 | 1 | 9 | 0 | 9 |
| 浏览器 | 11 | 12 | 1 | 1 | 1 | 12 | 0 | 1 | 0 | 10 | 0 | 4 |
| 书架 | 3 | 1 | 0 | 1 | 2 | 2 | 0 | 0 | 0 | 1 | 0 | 0 |
| 正文 | 15 | 14 | 6 | 1 | 3 | 15 | 0 | 3 | 0 | 7 | 0 | 7 |
| 剪辑 | 1 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 5 |
| 题库 | 5 | 18 | 1 | 1 | 0 | 13 | 0 | 0 | 0 | 53 | 0 | 0 |
| 设置 | 27 | 30 | 1 | 1 | 1 | 17 | 0 | 5 | 0 | 71 | 0 | 48 |
| 总计 | 102 | 120 | 15 | 6 | 15 | 94 | 0 | 20 | 8 | 214 | 0 | 92 |

列、行、网指直接 LazyColumn、LazyRow、LazyVerticalGrid 调用，包含将 content 作为参数转发的 `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsTabs.kt:93`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsTabs.kt:106`。批为 items/itemsIndexed，单为 item 和两处 stickyHeader。双表示同时显式给出 key 和 contentType，键、型表示只给这一项，空表示都省略。item 的首个位置键按有键算，只有 span 不算。未计入 `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/` 下同名声明、内核转发和说明注释。

141 个直接容器、129 个批次、314 个单项共 584 处。批次中 20 处省略 key，114 处省略 contentType。单项中分别为 92 和 306 处。二者重叠，不能相加当缺陷数。直接容器与 DSL 分开清点，包含封装调用方，不能按容器数推批次数。`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:1004`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:1806` 经 FastScrollLazyVerticalGrid，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderBookSheet.kt:810` 经 FastScrollLazyColumn，设置 `apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriCollapsingSettingsPage.kt:178` 的 LazyListScope 转给 263 行容器，137 行还有 ColumnScope 重载。只计各自 DSL 一次。

### 对 20 个批空位逐一分流

| 类型 | 位置与符号 | 判断 |
| --- | --- | --- |
| 重排、插删或替换，优先核对 | `apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentPreview.kt:61` attachments、`apps/android/src/main/java/com/kiyori/feature/chat/components/ReferencesDisplay.kt:51` references、`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/completion/CompletionPopup.kt:88` completionItems、`apps/android/src/main/java/com/kiyori/feature/settings/screens/PersonaCardGenerationScreen.kt:645` chatMessages | 删除附件、替换候选、消息刷新时追随原业务身份。先确认调用点是否在用、是否存在重复 URI 或标签。 |
| 可搜索选择 | `apps/android/src/main/java/com/kiyori/feature/settings/components/UpstreamModelPickerSheet.kt:344` filteredModels、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsUi.kt:426` visibleOptions、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ChangeChapterSourceSheet.kt:198` tocItems、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/GlobalThemePage.kt:370` configList、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/HighlightRuleEditSheet.kt:763` allConfigNames | 检查筛选、换源、重命名后目标是否仍一致。无唯一 ID 时不造键。 |
| 需证明集合是否可重排 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt:506` options、`apps/android/src/main/java/com/kiyori/feature/settings/sections/ModelApiSettingsSection.kt:2001` options 和 `apps/android/src/main/java/com/kiyori/feature/settings/sections/ModelApiSettingsSection.kt:2136` providerRows、`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CodeEditor.kt:290` symbols | 动作菜单、协议、提供方、符号排布若为固定无状态槽，可保留位置。动态分组须验证行成员变化。 |
| 文档或结果快照 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceReadOnlyDocumentPreview.kt:236` pageIndexes、`apps/android/src/main/java/com/kiyori/feature/chat/components/part/DialogComponents.kt:181` diffLines、`apps/android/src/main/java/com/kiyori/feature/chat/components/part/ParamVisualizer.kt:63` params、`apps/android/src/main/java/com/kiyori/feature/chat/components/part/PhoneAutomationResultCard.kt:857` traceSegments、`apps/android/src/main/java/com/kiyori/feature/files/components/SearchDialogs.kt:197` limitations | 页码、重复文本、参数、轨迹与提示可同名。固定快照可按位置，切换文档或结果代际时审查局部状态清空。 |
| 旧 B11 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt:279` state.results、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt:129` record.results | 归 3.1C。 |

单项的 92 处双空另见清单“单空”。例如 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderBookSheet.kt:526`、527 的作者与书源为固定信息，534、537 是可选的说明，均为短文本。混排的 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:258` 区分 dir/col 身份，但默认同类复用。只有测出不同模板反复拆装才考虑低基数类型，绝不把 id、正文、时间戳当类型。

### 显式键仍需核对来源

即使提供了 key，仍有以下位置相关写法。用原始顺序与操作后顺序逐一比对，不能按变量名直接定性。

| 行为 | 源码 | 例外与要求 |
| --- | --- | --- |
| 倒序或筛选使旧项平移 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt:139`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:968` | index 取自展示结果。优先见 F14-05。 |
| 静态块或固定坐标 | `apps/android/src/main/java/com/kiyori/feature/browser/BrowserReaderScreen.kt:640`、`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1931`、`apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolDisplayComponents.kt:183` | 文章块、差异行、代码行若以固定快照为作用域可按坐标；内容替换但保留位置时检查选区与滚动状态。 |
| 批次、参数与分块 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt:265`、`apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolExecutionInspectorDrawer.kt:440`、561、616 | 仅追加的进度序号可保持，filterRevision 可能有意隔开新旧结果；变长参数表单独验证。 |
| 业务字段或缺省值 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/TagMarketScreen.kt:121`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ThemeListContent.kt:474`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1216`、1594 | it.index、pair.index 缺省键或题位 position 未必是展示序号。确认同一市场、主题配置或试卷内唯一性和跨代重置。 |

### 页面证据与排除项

| 页面 | 已核对的保护及仍需追踪的传播 |
| --- | --- |
| 主聊天 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:211` 接收 List，317 起是按会话记忆的 Snapshot 状态，574–593 复用 ChatRowsCache 和前缀代次，856–857 逐行 key。仅组合现有展示窗，不能凭 forEach 推算全历史。兼容 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatMessage.kt:12` 的 content 和 43 的 contentStream 可变，严禁整类加 Immutable。 |
| Markdown | `apps/android/src/main/java/com/kiyori/ui/common/markdown/StreamMarkdownRenderer.kt:356` 的 Stable 状态以 364 的 derivedStateOf 发布节点快照。374、379、482 为普通字段，382 的 renderVersion 才是可观察版本之一。1462、1478 记忆最后一项和分组，1481 后在 Column 遍历，节点独立键。245 还比对 freshStableNode，不能把转换缓存误报成只看长度。 |
| 文件 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:159` 已按选择投影名称集合，254 用环境、路径、名称及 file 类型。保留窗格隔离。另核 `apps/android/src/main/java/com/kiyori/feature/files/components/SearchDialogs.kt:218` fullPath 缺失时同名冲突条件，不认定已冲突。 |
| 浏览器 | `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserTabOverview.kt:94` 接收 tabs。115–117 两次 count、一次 filter 属 B10。237–243 网格用 sessionId，卡片同构可保留默认类型。479 按 thumbnail 与 updatedAt 记忆图像，599 按标题和 URL 记忆展示身份。不要缓存 WebView 或把隐私页签合并。 |
| 阅读 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:1023`、1832 已按 groupId/bookUrl 和布局模式给键及类型。正文 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:629` 只在跨章短暂空窗保留上一窗，640 仍检查排版错误。707 调 ReaderCanvasSurface，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1786` 检测同页重复才加 role，1821 起自动翻页使用快照。不要套整书 LazyColumn。 |
| 剪辑 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:234` 已计算可见区。467、578、662、732、782 仍先 filter 后遍历，各轨生成临时集合。1252 的关键帧 map/distinct 应单独归在其绘制上下文，先查采样。 |
| 题库 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:121` 已分目录与分类滚动状态，2016 记忆会话统计。大纲内部批量展开与 269 的分类导航单项、1157 起的递归树各自有独立规模上限，先验证题号。 |
| 设置 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsUi.kt:90` 选项含 onSelect，97 起 selection 内含 List，直接集合统计看不到该间接输入。355–364 过滤依赖可搜索开关、名称、说明和查询。仅按标题缓存筛选结果会留下旧回调。 |

### 逐文件可复核清单

沿用上两表缩写。每行完整路径配右侧的行号。集合签名以注解行定位，括号内为参数名与类型首字母。末列斜线前为简单回调参数个数，后为具名 Lambda 候选所在行。重复行号表示同一行有多个命中。仅列至少一项命中的 377 个文件，另外 24 个只在第一轮候选筛选命中。下列为范围内词法清单，不能替代编译器稳定性报告。

#### 聊天（126 个有记录文件）

| 源码相对路径 | Lazy 行号 | 集合签名 | 构造、转换与派生 | 可变声明 | 函数参数数 / 字面量行号 |
| --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/AiMessageActionBar.kt` | — | — | 造419 | 委100 | 6 / 153,158,190,204,227 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentChip.kt` | — | — | — | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentPreview.kt` | 行60 · 批空61 | 41 AttachmentPreview(attachments.L) | — | — | 4 / 64,65 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentSelector.kt` | 列755 · 批键761 | — | 造204,259,420 · 变259,496,674,865 · 新587,588 | 委126,387,666,667 | 22 / 208,218,226,231,239,247,255,346,347,424,434,442,447,455,463,471,553,554,718,721,728,730,761,766 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/CharacterSelectorPanel.kt` | 列276 · 批键289,309 · 单空281,299,301 | — | 变79,450 | 委97,98,108 | 5 / 198,210,222,228,234,240,246,252,261,289,293,309,313 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt` | — | 209 ChatArea(chatHistory.L,aiReferences.L,selectedMessageIndices.S) | 造344,345,545,2373,2400 · 变547,551 · 正190,1679 · 新290,349,350,351,352,373,596,597,598,599,600,601,602,603,604,605,606,607,608,609,610,611,769 | 委304,315,316,317,318,319,320,346,347,374,1394,1395,1396,1397,1398,1399,1400,1422,1934,1935,1946 · 赋356,498,499 | 14 / 513,845,1002,1012,1038,1061,1086,1093,1101,1104,1123,1130,1157,1451,1460,1495,1496,1528,1560,1577,1585,1603,1608,1630,1691,1692,1729,1760,1761,1762,1771,1772,1782,1792,1793,1794,1808,1814,1822,1833,1843,1844,1855,1862,1989,2023,2028,2098,2540,2556 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatAutoFollowController.kt` | — | — | — | 赋121,125 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHeader.kt` | — | — | — | — | 3 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryPresentation.kt` | — | — | 造79,91 · 变35,36,37,38,64,66,78,84,92,128,142 | 赋127 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt` | 列1118,2712 · 批键1124,2718 | 756 ChatHistoryProjectsPane(historiesById.M,activeStreamingChatIds.S,planBadgesByChatId.M,projectOrder.L,pinnedProjectIds.S,siblings.L) · 1736 DrawerProjectHeaderCard(folders.L) · 1970 ProjectEditorSheet(paths.L) · 2550 ChatHistoryArchivedPane(archivedHistories.L,activeStreamingChatIds.S,projectLinksByChatId.M,planBadgesByChatId.M) | 造171,442,443,955 · 变735,735,744,744,939,941,988,988,998,1021,1025,1067,1089,1150,1342,1353,2023,2028,2586,2600,2600,2616,2618 | 委789,790,791,792,793,794,795,796,797,798,925,926,927,930,931,932,1664,1992,1993,1995,1996,1997,2000,2291,2292,2293,2573,2574,2593,2594,2595 | 33 / 246,255,264,418,430,861,887,912,1124,1147,1153,1157,1165,1176,1177,1272,1277,1282,1287,1294,1298,1302,1332,1333,1363,1364,1402,1454,1457,1460,1471,1489,1503,1522,1544,1564,1583,1599,1619,1636,1650,1684,1699,1700,1724,1725,1896,2034,2041,2056,2057,2078,2095,2106,2163,2183,2184,2201,2231,2256,2264,2268,2301,2305,2319,2324,2437,2459,2460,2671,2718,2763,2768,2773,2774,2775,2776,2777,2780,2813,2814 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt` | 列2441 · 批双2449 · 单键2826 | 171 ChatHistorySelector(chatHistories.L,activeStreamingChatIds.S) | 造553,578,616,715,1589,1794 · 变294,574,575,589,601,609,612,699,765,766,767,786,836,983,983,989,1017,1994,1994,2478,2637,2638 · 新295 | 委206,214,215,231,232,233,234,235,236,237,238,239,240,242,243,244,247,248,249,250,252,281,291,292,293,330,331,372,373,374,375,376,377,571,744,745,746,749,750,905,906,907,908,1246,1360,1361,1362,1363,1439,1440,1441,1561,1562,1565,1568,1569,1570,1571,1621,1885,1886,1887,1888,1996,2059 · 赋805,806,807,2293 | 14 / 431,432,439,440,459,461,473,475,912,1042,1083,1084,1085,1095,1105,1112,1119,1124,1139,1151,1169,1181,1198,1217,1237,1269,1317,1318,1319,1329,1340,1369,1370,1371,1378,1381,1394,1397,1422,1423,1428,1429,1430,1431,1431,1432,1432,1466,1543,1552,1625,1626,1627,1634,1637,1643,1646,1647,1670,1675,1676,1700,1703,1735,1736,1743,1744,1745,1746,1747,1751,1752,1763,1819,1895,1896,1897,1904,1907,1920,1923,1955,1957,1963,1964,1965,1966,1966,1967,1967,1981,1982,1985,1998,2019,2037,2117,2173,2187,2191,2211,2233,2234,2238,2239,2240,2245,2247,2270,2271,2283,2284,2285,2286,2315,2343,2379,2386,2393,2420,2451,2458,2634,2645,2660,2704,2794,2800,2805,2806,2811,2812,2813,2840,2852 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelectorComponents.kt` | — | 805 HistoryRuntimeFilterStrip(profiles.L,countsByEngine.M) | 变158 · 新210,211,212,213,214,215 | 委184,185 · 赋307 | 14 / 282,367,713,827,836 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt` | — | — | 正164,165 | 赋158 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageHeightMemory.kt` | — | 29 rememberChatMessageHeightMemory(messages.L) | 变35,36,37 | — | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageTextSelection.kt` | — | — | 造163,183,252,313 | 委422,440,452,453,454,455,456,457 | 8 / 324,645,663 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatPlanProgressCapsule.kt` | — | — | — | 委92,98 | 7 / 176,177,181,187,197,403 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt` | — | 92 ChatScreenContent(chatHistory.L,chatHistories.L) · 1204 ChatHistorySelectorPanel(chatHistories.L) | 造153,177,402 · 变158,162,170,648,649,650,651,655,656,688,688,718,718 · 派463 | 委149,152,153,173,174,175,176,177,178,179,180,181,182,187,188,189,190,191,192,193,194,195,196,197,198,200,201,202,203,204,205,206,207,208,209,210,442,759,760 | 10 / 328,329,332,333,334,335,338,339,340,345,352,353,354,355,370,373,376,382,396,405,426,490,500,502,523,533,535,553,590,625,660,686,716,796,821,839,863,864,865,866,868,875,876,918,922,940,941,942,943,944,948,967,987,988,989,998,999,1016,1020,1038,1039,1053,1057,1076,1090,1091,1123,1168,1175,1187,1195,1237,1242,1247,1248,1253,1256,1260,1263,1270,1279,1285,1289 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenHeader.kt` | — | — | 变106,172,172,172 | — | 1 / 267,270 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt` | 列963 · 批键968 | 109 ChatScrollNavigator(chatHistory.L) · 350 ChatScrollNavigator(chatHistory.L,messageAnchors.M) · 687 ChatMessageLocatorDialog(locatorEntries.L) | 变189,489,728,735,1225 · 派433 · 新127,373,381,382,383,384,441 | 委128,129,130,131,173,174,175,375,376,377,378,473,474,475,706,707,708,709,710,711 · 赋444,1361 | 7 / 335,337,672,674,857,885,970,980,990 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsLedgerComponents.kt` | — | 106 TurnStepLedgerSection(turnGroups.L,expandedTurns.S,expandedStepIds.S) · 233 TurnLedgerCard(expandedStepIds.S) · 606 TurnLedgerSummaryRow(turnGroups.L) | 造522 | — | 11 / 194,217,386 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsSheet.kt` | 列1014,1974 · 单键1021,1137,1158,1178,1224,1262,1981,2194,2356 | 2391 StackedContextProgressBar(groups.L) · 2590 StatsSegmentedSwitch(options.L) | 造302,314,324,418,517,533,534,599,1765,1845,1851,1857,2078,2202 · 变276,278,299,322,349,405,493,497,501,572,1447,1812,1813,2313,2377,2377 · 正142,143,144 | 委690,886,887,938,945,946,1739,1740,1741,1742,1743,1744,1754,1755,1756,1757,1761,1762,1769,1893 · 赋180,181,182,183,184,185,186,211,227,256,535,536 | 5 / 730,796,812,816,960,982,1143,1914,2059,2065,2071,2082,2092,2181,2207,2365,2368,2371,2372,2373,2374,2375,2610 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatToastHost.kt` | — | — | — | — | 1 / 142 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ConversationDragToReference.kt` | — | — | 新159,189 | 委83,86,89,92,187,369,370 · 赋212 | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ExportDialogs.kt` | — | — | — | 委173,174,175,176,177,362,363,489,490 · 赋685,729 | 10 / 96,105,238,242,258,259,308,311,327,328,346,421,422,476,499,500,501,576,627,633,648,650,655 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/FullscreenInputDialog.kt` | — | — | — | 委38 | 3 / 53,74,96,117 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/LinkPreviewDialog.kt` | — | — | 变57 | 委162,163 | 1 / 277,305 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/MemoryFolderSelectionDialog.kt` | 列153 · 单键220 | — | 造44,65,342,343 · 变192,346,350,386,387 | 委65,68,75,78,80,81 · 赋351 | 4 / 104,107,163,174,189,191,200,226,227,296 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/MessageActionBottomDrawer.kt` | — | 276 MessageActionBottomDrawer(pluginMenuItems.L) | 造137,146,173,190,214,250 · 变378 | — | 7 / 393,415,439,455,470 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/MessageEditor.kt` | — | — | 造72,88 · 正90 | 委138,139,140,141,143,144,145,529,676,677,678,679 · 赋91 | 8 / 180,213,221,247,251,291,299,315,330,331,351,374,415,430,469,489,493,506,507,508,509,512,513,548,742,743,745,747,757,771,788,810,811,826,827,866 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/MessageInfoDialog.kt` | — | — | — | 委78 | 1 / 126 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/PhoneAutomationChatCards.kt` | 列856,880 · 批键863 · 单键887,893,928 | — | 造770 · 变123,127 | 委131,132,719,1191 | 6 / 154,182,240,243,256,387,546,547,548,549,550,553,554,801,865,945,946,947,948,949,952,953,1269,1284,1314,1347,1348,1349,1350,1351,1354,1355,1360 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ReferencesDisplay.kt` | 行47 · 批空51 | 24 ReferencesDisplay(references.L) | — | — | 1 / 54,70,77 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/RevisableTextStreamRemember.kt` | — | — | — | 委31 · 赋47,48,49 | 0 / 62 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt` | — | — | — | 委55,108,170 · 赋59,113,114,174,175 | 4 / 87,149,217 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ShareImagePreviewDialog.kt` | — | — | — | 委115,116,117 | 7 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/SharedFileTargetDialog.kt` | — | 39 SharedFileTargetDialog(recentChats.L) · 189 SharedIncomingContentHandler(sharedFiles.L,chatHistories.L) | — | 委201,202,203 | 7 / 140,255,256,257,271,272,273 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/SimpleLinearProgressIndicator.kt` | — | — | — | 赋51,52 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentSettingsSheet.kt` | 列241 · 单键247,304,481,617,705,720 | 835 SegmentedIntSelector(options.L) | 造278,292,396,581,593,605,878,1022 · 变171,171,190,193,1021,1024,1024,1026,1047 | 委174,175,176,201,848,849 | 2 / 282,296,349,408,451,515,550,585,597,609,660,889,946,947,975,978 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt` | 列429 · 批键436 · 单键459,534 | 309 SubagentLineageDrawer(pendingApprovals.L,livePhases.M) | 造172,350,364,536,857,1203,1389 · 变148,172,1166,1320,1444 | 委154,155,332,333,337,362,678,679,1065,1095,1136,1137,1138,1139 | 13 / 182,206,258,259,263,272,395,436,439,453,514,556,573,574,597,598,599,600,602,610,611,619,620,621,624,626,644,646,648,713,721,749,756,768,1028,1069,1107,1108,1143,1144,1145,1172,1212,1256,1259,1276 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/VirtualDisplayHeaderControl.kt` | 列889,1696 · 批键915,1188,1990 · 单键897,907,931,986,1033,1113,1126,1134,1154,1166,1703,1761,1868,1945,1972 | 848 WindowsAndLauncherTabContent(displays.L,sessions.M,installedApps.L,allRecentApps.L) · 1665 SettingsAndHistoryTabContent(recentRecords.L) · 2078 InlineOptionStrip(options.L) | 造1506 · 变431,432,433,548,879,879,888,1896,1917 | 委161,401,402,403,404,407,408,409,410,411,412,413,1369,1693 | 41 / 184,230,276,303,459,491,555,556,557,564,568,577,580,581,586,593,602,643,647,651,664,683,691,698,708,711,714,717,720,724,729,742,743,744,748,750,767,768,798,915,921,922,923,924,925,1092,1145,1181,1190,1202,1290,1299,1309,1372,1373,1374,1375,1376,1380,1381,1514,1525,1551,1990,1995,1998,1999,2099 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/WorkspaceChangeConfirmDialog.kt` | — | 37 WorkspaceChangeConfirmDialog(changes.L) | — | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt` | — | — | — | 委94 | 1 / 338,383 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/config/TokenInfoDialog.kt` | — | — | — | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/engine/EngineActivityPanel.kt` | — | — | — | 委61 | 1 / 137,189 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/engine/EngineApprovalSheet.kt` | — | — | 造351 · 变280,453,460 | 委82,83 | 4 / 189,190,224,225,261,279,280,339,341,363,364,391,421,433,441,443,459,460,486,487,494 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/IntervalList.kt` | — | — | — | 赋96,103,139,140,179,180 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayout.kt` | — | — | 新113 | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutItemContentFactory.kt` | — | — | — | 赋77,80,88 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPinnableItem.kt` | — | — | — | 委120 · 赋103,109,112,114 | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutSemantics.kt` | — | — | — | 赋103,134,144 | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyList.kt` | — | — | — | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListIntervalContent.kt` | — | — | — | 赋31 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListItemProvider.kt` | — | — | 派47,51 · 新43 | — | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListPrefetchStrategy.kt` | — | — | — | 赋143,146,152,154,155 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListState.kt` | — | — | 造708,723,739 | 委472,475 · 赋190,193,197,270,284,289,295,340,511 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazySaveableStateHolder.kt` | — | — | — | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/PrefetchScheduler.android.kt` | — | — | — | 赋108,113,115,154,175,242,244,260,266 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/RecyclerLazyColumn.kt` | — | — | — | — | 0 / 174,210,246,282 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/AcademicSearchToolResultDisplay.kt` | — | — | 造69,100,141,149,193 · 变152 | 委237,343 | 1 / 301,312 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ChatTraceDrawerHost.kt` | — | — | — | 委29,31,33,35 | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt` | — | — | 造78,157,343,1218 · 正238,796,1112,1113,1114,1141,1310,1311,1312,1385,1435,1471 | 委379,434,464,465,467,468,470,471,472,1282 · 赋275,293,294,741,742,743,877,878,905,906,1348,1369 | 0 / 396,595,1093,1203,1289 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/DeepSeekWebSearchToolResultDisplay.kt` | — | — | — | 委73,201 | 4 / 87,138,151,158,172,220 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/DetailsTagRenderer.kt` | — | — | 造102,107 · 正97,102,107,112 | 委41 | 0 / 56 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/DeviceActionToolResultDisplay.kt` | — | — | 造112,144,241 · 变241 | — | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/DialogComponents.kt` | 列176 · 批空181 | 170 DiffContentLazyColumn(diffLines.L) | — | 委51 | 1 / 97 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ExecutionTracePanel.kt` | — | — | 造191 | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/FileDiffDisplay.kt` | — | — | — | 委38 | 0 / 45 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/FontTagRenderer.kt` | — | — | 造122 · 正64 | — | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/GenericWebSearchToolResultDisplay.kt` | — | — | 造81,140,186,259,312,337,379,415,452,457,458 | 委537,540,543 · 赋141,142,459,460 | 0 / 566,689,756,785 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/OpenAIWebSearchToolResultDisplay.kt` | — | 554 OpenAIWebSearchSources(sources.L) | — | 委73,81,306,313,368,377 | 2 / 123,189,206,222,243,271,288,330,350,396,407 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/PairedToolStepCard.kt` | — | — | 造59 | 委92 | 0 / 306 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ParamVisualizer.kt` | 列59 · 批空63 | — | 变53,55 · 正52 | 赋28 | 0 / 85 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/PhoneAutomationResultCard.kt` | 列831,850,890 · 批键838 · 批空857 · 单键898,906,913,920,951 | — | 造156,157,293,317 · 变282,291,317,423,423,683,683 · 正138,247,250,272 | 委366,367,679 | 2 / 623,628,657,787,840 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ThinkToolsXmlNodeGrouper.kt` | — | 167 RenderGroup(nodes.L) | 造66,69,70,97,112,189,355 · 新321 | 委260,322 · 赋113,128,129,130,131 | 1 / 277,307 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolDisplayComponents.kt` | 列182 · 批键183 | 175 CodeContentWithLineNumbers(lines.L) | 造441,452,523,552 · 变567 · 正401,402,522,557 | 委75,132,248 · 赋265,266,339,363,364,365,524,525 | 0 / 94,153,183 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolExecutionInspectorDrawer.kt` | 列430 · 批双440,561,616 · 单双499,514,527,543,552,607,636 | 89 ToolExecutionInspectorDrawer(parsedParams.L) | 变160,160,178,178,201,202,202 · 正729 | 委107,116,117,118,142,143,144,187,188,189 · 赋739 | 1 / 227,353,358,364,373,384,392,404,442,443,472,563,564,618,619 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolResultDisplay.kt` | — | — | — | 委59 | 3 / 72,98 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/TraceTimelineDrawer.kt` | 列326 · 批双331 | — | 派124,125 | 委70,129,130 · 赋68 | 2 / 205,211,216,233,309,333,334,345 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/WeatherToolResultDisplay.kt` | — | — | 造66,161,405 | — | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/XmlCanvasBlockComponents.kt` | — | — | 造182 | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt` | — | — | 造75 · 正223 · 派231 | 委157,158 | 1 / 269,270,435,436,597 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleImageBackgroundSurface.kt` | — | — | — | 委124 · 赋111,240,241,242,243,718,762,808,821 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleStyleChatMessage.kt` | — | — | — | — | 0 / 89,95 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt` | — | — | 造802,818,857,874,875,906,926 · 变898,899,902,902,903 | 赋792,907,943 | 1 / 340,696,702,734,1082 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/AiMessageComposable.kt` | — | — | — | 委84,85 | 0 / 250 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/CursorStyleChatMessage.kt` | — | — | — | — | 0 / 68,74 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/SummaryMessageComposable.kt` | — | — | — | 委45,46 | 1 / 101,151,160,168,179,180,181,182,184,193,194 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt` | — | — | 造533,549,588,605,606,637,657 · 变629,630,633,633,634 | 委374,377 · 赋523,638,677 | 1 / 255,273,390,424,430,462,818 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt` | 行1846 · 批键1850 | 211 AgentChatInputSection(attachments.L,featureStates.M,toolPromptVisibility.M,toolOrder.L,pendingQueueMessages.L) · 1126 AgentModelSelectorDrawer(configSummaries.L,featureStates.M) · 1596 AgentControlCenterDrawer(preferenceProfiles.L,featureStates.M,toolPromptVisibility.M,toolOrder.L) | 造1663,1736 · 变462,1160,1214,1310,1312,1662 | 委292,293,294,295,296,305,436,1199,1200,1206,1221,1629,1630 | 53 / 329,332,333,334,336,342,344,356,382,390,415,635,765,766,927,941,963,1000,1006,1008,1016,1020,1021,1043,1047,1054,1065,1091,1097,1098,1107,1114,1115,1245,1266,1269,1270,1272,1416,1512,1543,1686,1744,1831,1850,1853,1893,1900,1957,1964,1977,1978,2125 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatInputSection.kt` | — | 81 ClassicChatInputSection(attachments.L,pendingQueueMessages.L) | — | 委130,141 | 17 / 159,160,161,162,164,170,172,390,402,403,419,439,476,481,483,491,495,496,504,505,515,522,523 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt` | — | 97 ClassicChatSettingsBar(featureStates.M,toolPromptVisibility.M,toolOrder.L) · 1221 ThinkingSettingsItem(thinkingSlotToggles.L) · 1446 MemorySelectorItem(preferenceProfiles.L) · 1583 ModelSelectorItem(configSummaries.L) | 造1149 · 变201,218 | 委139,144,145,146,147,148,149,150,151,152,153,154,155,156,157,191,567,893,895,1595,1601 | 46 / 305,331,339,365,383,425,432,467,479,480,485,493,512,525,529,545,559,575,576,580,589,600,610,611,616,621,626,640,647,655,668,678,699,712,717,726,745,746,756,832,948,971,998,1002,1031,1258,1407 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/CharacterCardMemoryBindingSwitchConfirmDialog.kt` | — | — | — | — | 2 / 20,21,22,27 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/CharacterCardModelBindingSwitchConfirmDialog.kt` | — | — | — | — | 2 / 20,21,22,27 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt` | 行384 · 批键391 | 376 KiyoriComposerAttachmentStrip(attachments.L) | — | — | 15 / 363,391,394,395,530,698,777,897,898,905,911,912,919,925,926,933,940,941,949 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/PendingMessageQueuePanel.kt` | 列114 · 批键121 | 63 PendingMessageQueuePanel(queuedMessages.L) | 造218 | 委78,79 | 5 / 123,143,144,156,162,187,257,264 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ToolPromptManagerDialog.kt` | 列202 · 批键208 | 61 ToolPromptManagerDialog(toolPromptVisibility.M,toolOrder.L) | 变91,106 | 委81,84,85 | 4 / 120,156,186,189,190,192,210,284 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt` | — | — | 变417,661 | 委350,605 | 0 / 218,219,258,380,678,818,853,876 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt` | — | 99 ChartLegendRow(names.L,palette.L,hiddenSeries.S) | 造366,378,384,846,1054,1115,1492,1653 · 变173,266,291,293,361,619,875,876,1051,1054,1060,1060,1061,1073,1114,1123,1126,1252,1256,1259,1564,1687,1711,1760,1859,1862 | 委152,262,454,612,685,686,867,869,1048,1166,1278,1279,1280,1281,1632,1633,1634,1635,1830,1840,1841 · 赋366,396,484,486,500,1994,2080,2081,2082 | 0 / 294,1010,1361,1371,1386,1396,1416,1570,1574,1610,1617,1660,1807,1815,1877,1885,1895,1935,1940 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerChrome.kt` | — | — | 造113,120 · 变112 | 委41 | 5 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualEditorialDesign.kt` | — | 127 EditorialSegmentedPills(options.L) | 造105,106 · 变107 · 新284 | 委278 · 赋331 | 3 / 356,357 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualGestures.kt` | — | — | 新25,26,27 | 赋32,33 | 3 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualSandboxWebViewCard.kt` | — | — | 造172 · 正364,365,368 · 新110,112 | 委133,136,137 · 赋140,141,142,143 | 0 / 282,283,315,330 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/AuditPagedText.kt` | — | — | 造82 · 变85,86,87 · 正82 | 委92,101 · 赋48,49 | 0 / 131,137,146,160 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/CodexWorkbenchRuntimeCard.kt` | — | — | 造210 · 变210 | 委115 | 0 / 234,270 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationAuditSearchState.kt` | — | — | 新35 | 委20,21,22,23,24,25 · 赋26 | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | 列265,1607,1926 · 行852 · 批键512,1613,1931 · 单键272,277,310,362,405,454,498 · 单空857,870,879,888,897 | 137 ConversationChangesTab(auditEvents.L,diffRowsEncoded.L) · 697 EnvironmentAndGitCard(projectFolders.L) · 1254 FileDiffAndEditDialog(allFiles.L,diffRowsEncoded.L) · 1747 UnifiedDiffViewer(rows.L) · 2079 CommitChangesSheet(files.L,relativePaths.L) | 造1033,1773 · 变162,243,244,248,365,1024,1566,2092,2092 | 委178,179,180,181,182,183,185,186,187,188,189,190,191,192,193,1272,1273,1274,1275,1276,1277,1278,1279,1280,1281,1769,1770,1789,2002,2086,2187,2188 · 赋315,316 | 29 / 299,313,340,343,367,385,386,387,388,392,396,418,503,505,507,509,514,519,520,521,548,551,552,556,576,577,598,599,613,614,629,630,644,660,661,662,688,689,745,1045,1078,1109,1110,1112,1309,1337,1342,1388,1404,1430,1493,1501,1537,1543,1555,1597,1613,1616,1695,1696,1803,1810,1824,1835,1855,1871,1931,2027,2029,2036,2045,2105,2124,2126,2143,2214,2222,2230,2283 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt` | 列1250,1716 · 批键1321,1739 · 单键1256,1298,1340,1722,1793 · 单空1303,1727 | 196 ConversationDetailsScreen(events.L,messages.L,diffRowsEncoded.L) · 1056 AuditTimeline(events.L) · 1409 AuditEventRow(payloads.L) · 1630 AuditRaw(events.L) · 1889 ExportMessagesDialog(messages.L) | 造187,188,190,193,290,296,433,536,1091,1115,1708,1918 · 变291,473,474,477,624,685,1074,1078,1079,1080,1098,1105,1243,1244,1244,1655,1903 | 委240,262,263,264,265,266,267,268,269,270,271,272,273,308,310,442,447,448,461,462,1069,1070,1071,1116,1117,1118,1597,1642,1643,1644,1899,1900,1901,2034,2035,2039,2040 | 29 / 319,331,343,358,373,387,402,505,543,626,632,655,657,687,706,747,748,749,759,768,779,799,1213,1220,1228,1243,1244,1284,1321,1330,1331,1332,1356,1703,1708,1709,1739,1940,1941,1948,1949,1960,1968,1976,1984,1992,2020,2056,2057,2064,2065,2081,2089,2124,2127,2239 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationMessages.kt` | 列283 · 批键288 | 65 AuditConversation(messages.L) | 造115,167,486 · 变102,128,131,142,254,255,255,486 | 委79,80,81,83,84,85,86,87,97 · 赋377,379 | 4 / 198,208,254,255,257,298,303,338 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt` | 列339 · 单键346,362,462,571,589 | 1240 SquadSwimlaneCard(members.L,events.L) · 1458 SquadEventRowCard(memberById.M) · 1531 SquadEventDetailDrawer(memberById.M) | 造151,192,255,296,464,945,1111 · 变169,175,175,237,255,287,319,323,1253,1253 · 正175 | 委241,242,243,244,245,246,247,248,249,250,251,258,259,260,264,688,1255,1541,1542,1543,1544 | 20 / 353,357,409,417,490,495,510,511,540,541,544,545,548,578,579,580,583,618,645,668,684,702,703,718,722,726,732,733,734,735,737,745,746,753,754,755,756,758,771,773,775,1217,1222,1227,1422,1594,1597,1671,1678 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt` | — | 149 ConversationWorkbench(messages.L) | 造579,980,1167 · 变1119,1171,1647,2212,2215 | 委175,176,177,179,180,181,182,183,184,185,186,395,1128,1129,1644,1829,1830,1831,1934,1935,1936,2042,2043,2044,2186,2187,2193,2194,2195 | 26 / 258,273,274,283,312,323,335,352,353,359,360,368,369,380,381,385,397,398,399,402,405,409,412,423,425,441,450,451,471,472,494,495,506,523,524,538,539,553,554,819,824,953,992,1245,1254,1274,1275,1279,1288,1472,1666,1684,1685,1834,1841,1856,1857,1868,1869,1892,1913,1939,1946,1956,1957,1965,1966,1982,2015,2053,2057,2071,2171,2219,2223,2238,2239,2254,2267,2278,2305,2313,2314,2327,2335,2373,2379,2383 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/EnginePatchReview.kt` | — | 56 EnginePatchReviewSection(proposals.L) | 变70,70,72,81 | 委67 · 赋268,269 | 3 / 127,178,187,203,234 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceComponents.kt` | — | 457 WorkspaceTabs(options.L) · 559 WorkspaceFilters(options.L) · 583 WorkspaceHorizontalFilters(options.L) | 造102 · 变467,477 | 委362 | 13 / 370,442,444,494,575,603 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceTextEditor.kt` | — | — | — | — | 4 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | — | 1998 ChatInputBottomBar(featureStates.M,toolPromptVisibility.M,toolPromptOrder.L) | 造1907,2103 · 变646,652,2107,2468,2510 · 新482,861,862,863,864,983,1105,2100,2101,2456 | 委493,526,529,621,625,629,858,936,977,1080,1081,1082,1083,1084,1085,1086,1087,1088,1089,1090,1091,1093,1095,2102,2885,2886,2896 · 赋870,871,888 | 23 / 541,542,543,544,546,560,561,923,1061,1063,1070,1349,1378,1388,1390,1399,1403,1407,1415,1417,1419,1423,1427,1432,1435,1510,1520,1534,1552,1574,1576,1578,1613,1622,1623,1661,1686,1690,1694,1697,1700,1701,1720,1794,1795,1799,1811,1812,1829,1833,1851,1852,1866,1870,1889,1903,1904,1931,1932,1933,1934,1935,1956,1957,2265,2663,2666,2741,2746,2749,2754,2766,2769,2813,2818,2821,2826,2892,2911,2927,2966,3023,3027 |
| `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | — | — | 造193,259,261,269,270,2592,2880,3382,3556,3557,3812 · 变505,509,524,1012,1094,1116,1257,1265,1309,1599,1663,3531,3744,3775,3851,3854,4134 | 赋168,169,170,171,206,213,214,215,224,225,268,271,273,502,560,1014,1178,1547,1567,1602,1666,2538,2572,2596,2597,2743,2825,3329,4158,4159 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt` | — | — | 造342 · 正643,678 | 赋67,77,80,83,95,96,97,98,99,265,455,554,722,725 | 0 / 88 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceFileSelector.kt` | 列195 · 批键223,255,320 · 单键236,242,251 · 单空202,209,212,273,280,288,295,304,309 | — | 造613,648 · 变533,602 | — | 4 / 223,229,255,262,320,336 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/computer/ComputerScreen.kt` | — | — | — | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceImagePreview.kt` | — | — | — | 委66,67,68 | 0 / 125 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceReadOnlyDocumentPreview.kt` | 列231 · 批空236 | — | 造377 · 正394 | 委290 · 赋138,424 | 0 / 316 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceScreen.kt` | — | — | 变56,60,67 | — | 2 / 77 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceSetup.kt` | — | 167 WorkspaceSetup(recentWorkspaces.L) | 造145,841 · 变236,237,238,336,878 · 正252 | 委202,203,204,205,206,207,208,209,210,213,214,215,216,221 · 赋426 | 7 / 351,352,361,382,437,459,470,484,500,511,522,534,543,552,590,607,640,654,673,679,680,684,688,695,698,730,733,749,750,751,755,756,774,777,785,786,796,832,835,859,867,889,915,950 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CodeEditor.kt` | 行284 · 批空290 | 60 CodeEditor(diffLineMetadata.L,searchMatches.L,customSymbols.L,diffRowsEncoded.L) | 造55 · 变90 · 新122,123,124,125 | 委133,134,135,136,137,139 · 赋328 | 2 / 240,253,263,267 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/KiyoriCodeEditorStudio.kt` | — | 171 KiyoriCodeEditorStudio(diffLineMetadata.L) | 造145,868 | 委186,194,195,199,200,202,203,204,205,206,207,208,210,211,212,213,214,215,216,247,743 | 5 / 304,320,335,342,354,372,380,456,463,593,598,614,628,642,669,676,684,711,734,746,747,748,757,759,764,766,777,778,786,832,855,905,906,920,921,922,972 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/completion/CompletionPopup.kt` | 列83 · 批空88 | 41 CompletionPopup(completionItems.L) | — | — | 3 / — |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt` | 列104 · 批键139 · 单键135 | 46 MessageDisplay(messages.L) | 变70 | — | 0 / 141 |

#### Markdown（11 个有记录文件）

| 源码相对路径 | Lazy 行号 | 集合签名 | 构造、转换与派生 | 可变声明 | 函数参数数 / 字面量行号 |
| --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt` | — | — | 造138,1177 · 变165 · 正1263,1352 · 新457,458 | 委86 · 赋120,121,139,140,964,1137,1178,1179 | 2 / 1648 |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMonospaceCodeBlockBody.kt` | — | 175 CanvasMonospaceCodeBlockBody(codeLines.L,highlightedLines.L) | 造115,742,775,801,819,828,831 · 变798 · 新380,381,382,383 | 委240,241,244,245,246 · 赋92,93,94,95,96,97,118,141,310,539,540,541,542,543,544,833,834,835,858,859,872,873,874,892,893,894,919,920,921,922,923,924,925,1013 | 0 / — |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/DisplayMathBlock.kt` | — | — | — | 委73,74 | 0 / 117,167,168,169,202,204,217,218 |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/EnhancedCodeBlock.kt` | — | — | 造75,111,157,169,171,187,193,204,225,230,241,247,249,380,1181,1225,1289,1323 · 正1325,1349,1402,1409 | 委282,283,294,295,303,305,306,347 · 赋156,157,158,160,1056,1057,1058,1346,1390,1391,1392 | 1 / 476,495,576,599 |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/EnhancedTableBlock.kt` | — | — | 造164,165,245,280,401,402,699,890,896,990,1006,1037 · 变222,828,837,839,1031,1047 · 正95,96 · 派687 | 委485,486 · 赋162,163,166,167,169,257,265,297,358,616,632,852,853,897,965,981,1038 | 0 / 518,539,710,740 |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownAudioRenderer.kt` | — | — | 造31 | — | 0 / — |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownImageRenderer.kt` | — | — | 造113 | 委174,277,278,288,289 | 3 / 210,261,418,469 |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownNodeGrouper.kt` | — | 23 RenderGroup(nodes.L) · 45 RenderGroup(nodes.L) | 变42 | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownVideoRenderer.kt` | — | — | 造37 | — | 0 / — |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/StreamMarkdownRenderer.kt` | — | 1446 UnifiedMarkdownCanvas(xmlStreamsByIndex.M) | 造214,370,601,616,626,1061,1605 · 变345,365,656,1309,1635 · 派364 | 委382 · 赋150,209,374,379,386,482,604,628,699,823,843,853,878,1034,1042,1062,1144,1166,1175,1197,1551 | 4 / 680 |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/XmlRenderPluginRegistry.kt` | — | — | 造341,351,471,546 · 变370 | 委161,164,167,281,284,287,290,307 | 0 / 429,436,443,444,477,478,479,488 |

#### 文件（32 个有记录文件）

| 源码相对路径 | Lazy 行号 | 集合签名 | 构造、转换与派生 | 可变声明 | 函数参数数 / 字面量行号 |
| --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt` | 列696 · 网275 · 批双284,301 · 批键699 · 单双313 | — | 造239,366 · 变239,632,634 | 委137,138,139,140,141,142,143,144,145,146,147,622,623,624,625 · 赋545 | 8 / 207,209,209,210,210,286,288,290,291,303,304,307,308,311,359,378,378,379,380,380,382,382,388,388,392,392,393,394,394,397,400,412,418,419,419,420,420,421,422,423,424,430,431,431,431,432,433,433,433,436,437,438,442,443,447,447,466,467,699,701,715 |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerContentHost.kt` | — | 37 FileManagerContentHost(imageFiles.L) · 83 FileContentHost(imageFiles.L) | 造47,64,95,130,140 · 变51,62,171 | 委88,89,113,114,115 | 1 / 78,78,79,112,112,191 |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerImageViewer.kt` | — | 68 FileManagerImageViewer(queue.L) | 造71,71,123,234 | 委71,72,74,76,77,78,79,80 · 赋120,121 | 1 / 173,174,175,176,207,245,249,250,250,251,251,252,253,254,255,256,258,258,259,260,260,260,260,260,262,262,266,271,273,282,283 |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt` | — | — | 造211,382,759,832,1264,1357 · 变358,362,395,403,406,409,697,864,1264,1301,1357,1377,1398,1448 · 正319 · 新1579 | 委175,176,177,178,179,180,181,189,190,191,192,193,194,207,237,269,270,271,272,273,274,275,276,277,278,281,282,283,284,285,286,287,288,289,290,291,292,293,294,295,309,310,311,312,313,314 · 赋215,1629,1630 | 6 / 165,426,435,438,442,443,444,445,446,450,455,473,477,515,516,517,522,523,525,526,527,564,565,566,569,574,578,586,590,618,619,629,644,708,708,709,710,710,730,730,742,742,743,743,743,745,745,746,749,751,751,767,767,771,775,816,819,824,857,917,918,919,920,920,921,921,933,946,952,953,958,963,970,973,999,1000,1011,1012,1013,1016,1018,1021,1023,1030,1033,1044,1053,1055,1057,1059,1060,1078,1079,1080,1088,1090,1090,1091,1091,1092,1092,1097,1097,1099,1099,1106,1107,1109,1111,1112,1124,1124,1124,1130,1136,1139,1144,1147,1148,1149,1153,1154,1155,1156,1157,1158,1164,1168,1169,1176,1184,1185,1197,1198,1226,1256,1327,1328,1354,1355,1375,1396,1423,1424,1425,1428,1432,1435,1438,1462,1463,1470,1471,1472,1479,1505,1506,1506,1512,1513,1514,1515,1519,1536,1537 |
| `apps/android/src/main/java/com/kiyori/feature/files/FileOpenWithDialog.kt` | — | — | 变43,44 · 正105 | 委41,42,99,100 | 3 / 46,47,76,79,84,86,86,92,101,101,104,105,110,114,118,118 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileActionButton.kt` | — | — | — | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileContextMenu.kt` | — | — | 造120 · 变244 · 新108 | 委104,105 | 21 / 140,159,249 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileListItem.kt` | — | — | 造333 · 新233,234,235,240 | 委119,242,243 | 4 / 344,348,354,365,373,380 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt` | 列129 · 批键215 · 批空279 · 单空130,214,244,277,301 | — | 造89,102,118,277 | — | 11 / 61,62,74,75,120,128,129,206,215,234,237,247,302,310,327 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt` | 列277 · 批键445 · 单键287,300,307,317,407 | 1358 ArchivePasswordMatchTestDialog(records.L) | 变120,209,209 | 委94,95,96,97,98,100,101,102,103,104,105,107,108,109,110,111,842,1115,1116,1117,1118,1119,1120,1304,1363 | 16 / 165,195,204,208,217,228,237,254,309,313,321,324,333,363,370,371,378,382,388,389,394,433,445,460,468,471,474,478,494,498,513,514,544,545,576,577,605,606,634,887,980,987,993,994,995,999,1000,1001,1004,1005,1006,1009,1010,1016,1020,1021,1028,1126,1127,1128,1135,1137,1146,1194,1217,1223,1229,1231,1243,1245,1255,1263,1271,1291,1308,1309,1310,1322,1326,1343,1345,1352,1368,1369,1383,1385,1447 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt` | — | — | — | 委29,48,110 | 2 / 30,33,33,67,68,86,101,112,114,115,128,134,140,144 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerBrowseDrawers.kt` | — | 81 FileManagerFilterFormDrawer(categoryFormats.L) | 造119,154,195 · 变195 | 委88,89,208,209,210,211,212 | 12 / 96,102,111,113,124,131,136,144,147,149,155,161,163,191,217,223 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCategoryChrome.kt` | — | 164 FileManagerCategorySelectionBar(actions.L) | 造110,203 · 变126,169 | 委178,179,212,213,214 | 16 / 70,115,180,182,183,191,193,215,217 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt` | — | 620 FileManagerStorageDrawer(entries.L,networkGroups.L,aiProjects.L) | 造101,104,108,173,667,845,977 · 变136,159,667,677,809,845,847 · 正112 | 委191,641,670,731,846 · 赋137,156,160,1005,1005 | 30 / 209,229,233,238,239,240,243,244,245,248,249,250,325,333,653,656,660,660,661,661,662,662,724,725,766,767,798,799,838,863,863 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt` | 列264 · 批键265 | — | 造233 · 变265 | 委133,134 | 9 / 78,79,119,120,145,146,147,171,176,178,181,191,265 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDirectoryError.kt` | — | — | — | 委88,89 | 1 / 122,127,128,129,140,140,141,142 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt` | 列247 · 批双254 | 56 FileManagerDualPane(leftSelectedFiles.L,rightSelectedFiles.L) · 135 FileManagerPaneColumn(selectedFiles.L) | 造182,215,217,219,221 · 变159,159 · 新157,158 | — | 18 / 243,254,254,266,267,268,269 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHiddenDrawer.kt` | — | — | — | 委33,34,35,36 | 2 / 56,93,93,95,96,99,103 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt` | 列128 · 批空129 | 31 FileManagerSearchHistoryDrawer(records.L) · 69 FileManagerTaskDrawer(records.L) | 造83 · 变111 | 委35,36,75,76,77,78,79 | 7 / 63,63,64,65,66,88,153,153,154,155,156,158,159,160,161,162 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerNetworkDialog.kt` | — | 31 FileManagerNetworkDialog(groups.L) | 造60,60,60,61,114 · 正65 | 委35,36,37,38,39,40,41,42,43,44,45,46,47 | 1 / 88,90,90,98,102,103,104,105,107,108,110,111,114,120,122,122,123 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerPullRefresh.kt` | — | — | 新32,33,34 | 委30,31 | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerRenameDialog.kt` | — | — | — | — | 3 / 26,28,29,33,38,45,50 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerScrollIndicator.kt` | — | — | — | 委39,40 | 2 / 77 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerSmartSelectionDrawer.kt` | — | 48 FileManagerSmartSelectionDrawer(files.L,currentSelection.L) | 造168 · 变153 | 委56,57 | 2 / 91,133,139,157,179,190,205,213,215,221,223,237,247,254,256,262,264,275,277,293,304,318,331 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerStorageManagement.kt` | — | 140 FileManagerStorageSortDialog(entries.L) · 299 FileManagerProjectSortDialog(projects.L) | 造98,98,99,169,239 · 变90,91,92,142,158,349 | 委121,122,142,305 | 20 / 100,102,115,115,126,126,128,129,131,136,136,137,143,143,149,152,158,158,159,179,189,224,225,248,260,293,294,308,309,335,341,349,349,350,368,369,370,402,407,427 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerThumbnail.kt` | — | — | 造47 | 委57,58 · 赋89 | 0 / 64,73,74,75 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerToolboxDrawer.kt` | — | — | 造30,94 · 变101,104 | — | 4 / 45,68,76,83,90 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerVisuals.kt` | — | — | — | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/KiyoriFileManagerMinimizedIndicator.kt` | — | — | — | 委36,37,38,40 | 2 / 60,61,65,66,67,67 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/NewFolderDialog.kt` | — | — | — | 委44 | 4 / 47,49,50,54,55,62,67,74,77,80 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/RuntimeSandboxStorageSheet.kt` | 列355 · 批键410,450 · 单键363,402,415,435 | — | 造196,344,346 · 变349 | 委96,97,98,99,100,101,102,103,104 | 3 / 293,372,387,410,450,455,476,489,490,491,492,495,528,529,536,537,538,544,547,574,575 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/SearchDialogs.kt` | 列195 · 批键218 · 批空197 · 单空196,199,207,209 | 141 SearchChoice(values.L) · 162 SearchResultsDialog(searchResults.L,limitations.L) | 造108,109 · 变98 | 委55,56,59,60,61,143 | 11 / 63,70,71,83,85,91,103,105,112,113,116,128,145,150,154,154,179,194,218,257,261 |

#### 浏览器（44 个有记录文件）

| 源码相对路径 | Lazy 行号 | 集合签名 | 构造、转换与派生 | 可变声明 | 函数参数数 / 字面量行号 |
| --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/browser/AddBrowserDownloadDialog.kt` | — | — | — | 委90,91,92,93,94,95,96,97,98,99 · 赋124 | 3 / 144,169,207,215,240,290,293,301,305,308,314,328,335 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt` | — | — | 新69,70 | 委71,72,74 | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserConsoleSheet.kt` | 列256,572 · 批键278,594 · 单空262,578 | 76 BrowserConsoleSheet(consoleEntries.L) · 89 BrowserConsoleContent(consoleEntries.L) | 造116,116,130,199,244,415,544 · 变114,115,120,120,130,172,173,223,223,419,420,422 | 委97,98,99,100,101,102,103,104,105,106,107,108,109,110,111 · 赋132,681 | 2 / 212,223,249,278,318,325,393,405,409,425,427,439,443,451,461,469,497,505,553,560,594,639 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserExtensionCards.kt` | — | 64 BrowserExtensionCards(items.L) | 变94,160,162,336 | 委71,72,73,74,75,76 | 0 / 92,149,165,166,188,274,289,309,331,338,346,385,388,396,397,398,399,404,413,416,423,424,425,426 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserImageModeSheet.kt` | — | — | — | — | 1 / 71 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserPageTools.kt` | — | 92 BrowserPageToolsUi(consoleEntries.L) | 造161 · 新215 | 委72,73,74,75,97,98,211,212,213,214 · 赋109 | 2 / 184,187,196,285,288,289,292,301,344,350 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserPluginAddMenu.kt` | — | — | — | 委45 | 4 / 49,72,80,87,94,114 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserReaderScreen.kt` | 列588 · 批键640 · 单键594,652 | — | 变194,771 · 派254 | 委135,136,137,138,139,140,141,142 · 赋149,164,193 | 6 / 281,285,286,313,318,332,341,450,472,492,642 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserSelectedTextTranslationDialog.kt` | — | — | 造86 | 委27,28,29,30,31,32,54 | 1 / 42,47,51,57,58,68,70,78,80,97 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTextSelectionToolbar.kt` | — | — | 造49 | — | 6 / 44 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserToolboxDrawer.kt` | — | — | 造117 · 变158,180 | 委106 | 5 / 119,120,123,124,125,126,127,128,129,130,131,132,137,189 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationSettingsSheet.kt` | — | 422 TranslationChoice(choices.M) | 造222,243,403 · 变79,267 | 委66,67,68,69,70,71,72,73,74,75,426 | 4 / 93,135,181,190,199,203,205,217,227,233,261,309,329,337,357,358,359,360,362,374,376,382,383,384,396,398,413,415,447,479,488,507 |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationUi.kt` | — | — | — | 委55,58,59,60,61,62,63,64,65,66,67,68,69,70,71,238,239,240 · 赋87,111 | 11 / 192,199,204,212,214,215,215,216,217,218,218 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt` | 列319,501 · 批键331 · 批空506 · 单键323 | 77 WebSessionBookmarkEditorDialog(folderOptions.L) · 305 WebSessionBookmarkFolderPickerDialog(options.L) · 486 WebSessionBookmarkOptionsDialog(options.L) | — | 委87,88,89,90,91,97,98,100,101,403,404,405,558,559 | 11 / 105,126,128,134,136,154,156,163,173,178,192,193,247,294,295,331,406,421,460,524,560,630 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt` | 列612 · 行1374 · 批键623,1379 | 1166 BookmarkEditorStep(folderOptions.L) · 1365 BookmarkBreadcrumbRow(breadcrumbs.L) | 造257,307,745,749,830,1533,1651,1742,1817,1830,1836 · 变247,258,270,272,279,327,332,422,427,1727,1728,1734,1735,1825,1844 | 委174,175,176,177,178,179,180,181,182,183,184,185,186,314,1176,1177,1178,1179,1180,1181 · 赋518,519 | 29 / 335,393,402,407,421,435,442,547,548,623,645,650,654,655,663,664,665,666,679,688,702,703,779,780,781,782,786,799,805,811,821,825,826,844,845,864,879,880,913,914,970,971,1009,1014,1194,1196,1220,1224,1230,1234,1246,1247,1262,1269,1315,1379,1397,1534,1653 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserCookieSheet.kt` | — | — | — | — | 2 / 103,118,272,317 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserDiagnosticSheet.kt` | 列436 · 批键441 | 98 WebSessionBrowserDiagnosticSheet(entries.L) | 变145 | 委113,114,115,116,117,152,153,500 | 5 / 197,203,229,257,317,318,336,371,377,384,390,396,403,409,443,447,589 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserImageViewer.kt` | — | — | 变178 | 委86,87,88,89 · 赋158,159,160,161,162,163,164,165 | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserPluginSheet.kt` | — | 87 WebSessionBrowserPluginSheet(currentPageMenuCommands.L) · 194 BrowserPluginCenterOverview(currentPageMenuCommands.L) · 575 BrowserPluginPageEntryList(entries.L) | 造321,541,852,888 · 变226,230,251 | 委218,222,223,224,602 | 36 / 286,289,302,303,392,433,440,472,473,474 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserPopup.kt` | — | — | — | — | 3 / 145 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt` | — | 169 WebSessionBrowserScreen(globalHistory.L,searchHistory.L) · 1595 WebSessionBrowserDrawerContent(globalHistory.L) | 造445,1007 · 变394,436,913,940,1354,1361,1865,1866 · 新408 | 委328,332,333,409,410,439,440,501,502,503,542 | 197 / 330,337,588,601,611,622,634,663,721,732,735,740,741,777,787,801,835,838,845,848,861,871,881,886,900,905,909,926,930,953,968,970,983,999,1000,1001,1002,1012,1017,1018,1019,1020,1021,1026,1029,1033,1037,1047,1051,1060,1064,1113,1189,1236,1241,1244,1247,1249,1264,1267,1288,1304,1305,1313,1314,1317,1329,1333,1337,1352,1353,1370,1371,1409,1677,1704,1709,1718,1729,1733,1749,1769,1780,1815,1835,1840,1845,1850 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserSiteSettingsSheet.kt` | 列329 · 批键435 · 单键339,460,472,520,609 | 230 WebSessionBrowserSiteSettingsSheet(resourceUrls.L) · 303 WebSessionSiteSettingsContent(resourceUrls.L) | 造89,94,107,126,157,182 · 变519,519 | — | 10 / 264,477,597,645,734 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt` | — | 624 WebSessionBrowserSearchScreen(searchHistory.L) | 变710,746,953,1095 | 委656,657,660,661,662,663,670 | 27 / 454,832,875,886,915,959,965,966,967,968,994,1025,1040,1041,1114 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserUserAgentDialog.kt` | — | — | 造227,235,496,599 | 委111,112,115,118 | 18 / 141,173,187,188,190,198,199,200,201,203,344,377,561,576,682,691,708 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionDownloadDrawer.kt` | 列914 · 批键929 · 单键921 · 单空918,967 | 864 DownloadRecordsPage(sections.L,selectedTaskIds.S) | 造266,510,549,557,670,690,803,1126 · 变157,203,394,432 | 委160,161,163,164,165,166,167,168,169,170,171,172,173,174,175 | 48 / 314,315,319,323,327,331,335,339,352,357,366,387,441,454,457,494,498,502,507,524,525,526,527,528,529,530,531,535,539,540,541,542,543,544,545,546,554,576,583,584,594,595,641,643,652,653,778,786,787,834,855,929,940,949,956,957,958,959,960,961,962,963,1031 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionDownloadDrawerDialogs.kt` | — | 786 DownloadActionDialog(actions.L) | 造217,999 · 变805 | 委864 | 28 / 150,880,908 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionFloatingTheme.kt` | — | — | — | 委35 | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionHistoryDialogs.kt` | — | — | — | — | 11 / 278 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionHistorySheet.kt` | 列623 · 批键672 · 单键639 | 311 WebSessionHistorySheet(entries.L,bookmarkFolders.L,filters.L,filterLabels.M,entryDescriptions.M) · 1461 HistoryDeleteRangeSheet(choices.M) | 造375,376,384,388,428,810,890 · 变367,390,411,548 | 委341,342,345,346,347,348,349,350,351,352 | 23 / 243,493,505,519,533,544,573,574,593,674,683,696,731,739,763,764,769,791,795,799,802,806,834,835,856,857,862,866,876,881,886,895,906,907,921,925,990,1272,1273 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionMediaCandidateSheet.kt` | 列225 · 批键236 | 110 WebSessionMediaCandidateSheet(candidates.L) · 323 BrowserMediaFormatFilters(candidates.L,orderedFormats.L) | 造459 · 变133,134,135,141,157,159,168 | 委123,124,125,128,129 | 21 / 194,195,206,239,240,247,248,264,265,269,273,277,281,285,295,296,312,342,350,358 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionMinimizedIndicator.kt` | — | — | 造258 | 赋91 | 7 / 93,100,104,161,164 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionNetworkLogSheet.kt` | 列271 · 批双281 | 127 WebSessionBrowserNetworkLog(entries.L) | — | 委143,144,145,146,147,148 · 赋1253 | 29 / 206,218,219,237,283,286,298,299,303,304,305,306,335,336,341,345,349,357,361,370,375,385,386,396,397,415,416 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionPageSourceEditor.kt` | — | — | 变529 | 委126,127,128,129,130,131,132,133,134,135,136,137,138,139,140,145,147 · 赋1358,1359,1369,1370 | 40 / 190,191,193,197,205,218,229,230,231,232,239,262,267,268,269,274,280,292,304,323,391,407,422,423,460,466,467,468,469,471,480,482,493,494,495,496,498,507,509,522,523,524,528,532,547,549,561,563,575,576,577,585,722,726,734,742,750,759,900,1200,1201,1277 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionSheetDecor.kt` | — | — | — | — | 14 / 288,296 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptDetail.kt` | — | 338 UserscriptDetailContent(logs.L) · 677 DetailListCard(values.L) | 造662 · 变255,549,553,665 | 委120,121,122 | 10 / 143,151,153,163,188,258,259,262,309,310,316,317,320,323,327 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt` | — | — | 造871 · 变872,873,874,875,876,877,878 | 委98,99,100,101,102,103,104,105,637,638,639,640,641,642,643,644,647,648,649,650,651,652 | 28 / 134,135,136,137,139,140,141,151,155,156,160,169,188,229,242,243,247,264,265,269,274,285,376,387,400,407,414,683,684,685,686,690,696,702,708,714,720,731,738,744,752 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptSheet.kt` | — | 121 WebSessionUserscriptSheet(currentPageMenuCommands.L) | 造159,671,871,1067,1133 · 变177,183,412,494,674,875,1136 | 委154,155,156,157,158,159,160,161,162,163,814,1390,1391 | 43 / 243,251,254,259,267,280,297,298,302,306,312,313,342,374,421,452,460,464,467,468,469,519,529,544,575,610,611,612,622,623,629,638,641,644,648,662,663,669,677,680,683,687,755,763,906,914,922,934,943,1375,1423,1465,1509,1636 |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionWebElementOverlays.kt` | — | 295 WebElementActionSection(actions.L) | 变141,165,189,320 | 委679 | 37 / 562,583,632,637,709,715,727,733,739,745,846,1048,1064,1081,1123,1126,1173,1200,1217,1248,1251 |
| `apps/android/src/main/java/com/kiyori/feature/browser/appshell/KiyoriBrowserHome.kt` | — | — | — | 委85,86,87,90 | 7 / 190,193,199,206,217,218,219,220,221,225,226 |
| `apps/android/src/main/java/com/kiyori/feature/browser/chrome/KiyoriToolboxDrawer.kt` | — | 71 KiyoriGroupedToolboxDrawer(sections.L) · 210 KiyoriToolboxDrawer(actions.L) | 变122 · 新217 | 委77,214,215 | 2 / 80,141,229,353 |
| `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserBottomBar.kt` | — | — | — | — | 11 / — |
| `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserBottomDrawer.kt` | — | — | — | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserMenuDrawer.kt` | — | — | — | — | 19 / 423,441,488 |
| `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserTabOverview.kt` | 网219 · 批键237 | 91 WebSessionBrowserTabOverview(tabs.L) | 变117 | — | 11 / 142,167,176,239,244,245 |

#### 书架（5 个有记录文件）

| 源码相对路径 | Lazy 行号 | 集合签名 | 构造、转换与派生 | 可变声明 | 函数参数数 / 字面量行号 |
| --- | --- | --- | --- | --- | --- |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookItem.kt` | — | 339 BookGroupCover(books.L) · 464 BookGroupItemGrid(previewBooks.L) · 503 BookGroupItemList(previewBooks.L) · 569 BookGroupItemHorizontalCovers(previewBooks.L) | 造129,314,1097 · 变1103 | — | 10 / 650 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfConfigSheet.kt` | — | 51 BookshelfConfigSheet(customTagColors.L) | — | 委67,68,69,70,745,746,747 | 4 / 91,100,112,126,151,174,196,212,230,240,261,283,295,314,331,349,359,368,385,393,414,436,448,458,473,487,495,504,513,527,536,559,571,588,597,608,617,626,635,644,653,665,674,683,694,707,716,722,723,731,732,753,758,763,768,773 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt` | 批双1023,1832 | 232 BookshelfScreen(allGroups.L) · 1431 BookshelfOverlays(allGroups.L,selectedBookUrls.S) | 造417 · 变408,653,801,871,1500 · 派450,455,458,467,487,514,546,549,933 · 新423,424 | 委202,564,1466,1572 | 34 / 276,279,282,378,388,573,580,605,606,611,613,616,623,630,641,657,680,693,699,703,704,708,709,713,717,721,725,729,733,737,741,745,749,753,760,764,768,772,776,780,784,807,818,831,836,847,888,892,907,911,946,1025,1026,1053,1057,1060,1073,1077,1102,1105,1106,1107,1108,1129,1162,1173,1180,1191,1194,1278,1290,1295,1313,1376,1393,1414,1445,1449,1452,1455,1460,1469,1471,1474,1481,1485,1495,1505,1506,1516,1517,1525,1527,1531,1539,1541,1545,1553,1558,1562,1567,1578,1581,1586,1596,1601,1608,1674,1834,1835,1871,1877,1905 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/GroupManageSheet.kt` | 网224 · 批键231 | — | 变122,240 | 委89,90,91,93,94,95,96,98,106,150 | 4 / 139,152,156,159,160,169,170,178,179,187,188,198,214,219,231,238,248,251,265,269,277,280,286,323,326 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/autoGroup/AiAutoGroupSheet.kt` | 列424 · 批键430 · 单键439 | 492 AutoGroupCard(allGroups.L) · 547 AutoGroupBookItem(allGroups.L) · 600 IgnoredBooksCard(books.L) | — | 委366 | 14 / 102,125,126,129,132,135,144,150,163,169,177,190,192,378,386,392,408,415,430,509,519,577,580,589 |

#### 正文（61 个有记录文件）

| 源码相对路径 | Lazy 行号 | 集合签名 | 构造、转换与派生 | 可变声明 | 函数参数数 / 字面量行号 |
| --- | --- | --- | --- | --- | --- |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt` | — | — | 造1005,1771,1811,2517,2662,2665,2703,2706,2798,2798,2808,2808,3661 · 变448,449,470,500,1089,1184,1570,1571,1894,2077,2088,2088,2091,2096,2134,2138,2186,2187,2837,2837,2848,2886,2890,2895,2896,2900,2900,2910,3044,3054 · 新259,264,269,310,311,312,313,314,330,331,332,333,334,335,336,337,338,339,340,342,347,348,349,391 | 委257,258,275,279,280,284,285,287,303,306,307,308,309,343,344,345,346,375,376,377,390,406,407,408,414,415,418,421,422,424,425,2063,2339,2343,2849,2906 · 赋615,759,927,1064,1065,1066,1067,1068,1069,1070,1071,1072,1073,1074,1075,1076,1077,1078,1079,1080,1081,1082,1177,1508,3095,3112,3113,3680 | 32 / 1674 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/EyeProtection.kt` | — | — | — | 委133 | 0 / — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/MarkingSelectionMenu.kt` | 行308,322,398 · 批键309,327,412 · 单键403,435 | — | 新143 | 委134,171,176,179,182,183,188,192,193,194,196,199,200 | 10 / 240,290,291,297,301,309,313,327,331,343,373,374,412,420,421 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudCapsule.kt` | — | — | 派130,164 · 新126,181 | 委123,124,125,152,155,167,168,169 | 7 / 247,255,256,288,309,311 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookColorTheme.kt` | — | — | — | 委80 | 1 / — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookFloatingActionBar.kt` | — | — | — | — | 4 / 87,93,107,113,138,147 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBar.kt` | — | — | — | 委93,100 | 12 / 107,153,155,156,166,175,185,186,187,188,189,236,239,242,245,248,251,254,257,280,285,288,291,294,297,301,314,319,320,321,322,323,325,338,343,344,345,346,347,359,363,364,381,386,387,391,394,397,411,414,416,420,421 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarBottom.kt` | — | — | 变266 | 委72,77,78,333,336 | 7 / 142,146,149,172,184,201,398,402,442,446 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarFloating.kt` | — | — | 变167,169,170,181 | 委89 | 1 / 131 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarSearch.kt` | — | — | — | — | 2 / 119,127,137 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarTitle.kt` | — | 831 MenuTitleBarMergedGlassButton(actions.L) | — | 委295,604,938 | 22 / 191,217,218,250,251,279,280,309,312,313,314,315,555,556,584,585,614,626,629,630,631,632,662,664,672,674,681,683,689,691,774,778,790,794,817,818,823,824,974 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarTool.kt` | — | — | 变555,557,558,570 | 委354 | 3 / 192,193,197,237,328,431,462 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt` | — | — | 变433,1175 · 新346,347 | 委224,295,306,317,551,629,642,948,1026,1168 | 15 / 735,736,743,833,844,847,848,887,896,905,912,919,922,928,933,934,938,939,940,941,965,972,981,988,991,992,1005,1074,1077,1090 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt` | — | 1096 ScopedHighlightRuleConfigSheet(allConfigNames.L) | 造391 · 变100,101,102,390,406,883 | 委224,387,388,961 | 38 / 228,234,236,237,244,247,259,263,268,272,276,281,285,289,291,295,299,301,305,309,314,318,325,327,331,335,343,347,351,356,363,379,381,603,604,605,616,617,618,636,652,653,654,655,656,657,695,698,743,751,754,770,784,799,814,829,830,833,834,872,873,874,912,919,923,943,988,989,994,1044,1046,1047,1048,1052,1055,1258 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookSearchBar.kt` | — | — | — | — | 1 / 52,77 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/TextActionSelectionMenu.kt` | 行372 · 批键376 | 314 MultiLineMenuView(items.L) · 358 QuickMenuView(items.L) · 472 MoreMenuView(items.L) | 变122,123,124 | 委96,109,110 | 15 / 149,187,233,234,235,263,300,301,332,378,383,516 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/AiCastDialogSheet.kt` | 列866 · 单键869 | — | 造508,808,1007,1075,1089 · 变158,162,163,171 | 委118,119,120,121,123,124,125,127,129,130,131,132,133,209,210,228,235,236,238,1024,1025,1026,1027,1028,1222 | 4 / 298,306,334,340,359,462,480,567,576,607,630,646,659,679,690,726,739,758,779,796,802,815,823,852,863,880,1052,1085,1095,1104,1111,1129,1130,1170,1170,1184,1191,1197,1206 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/AiRewritePresetConfigSheet.kt` | 列90 · 批键96 | — | — | — | 5 / 64,96,99,100,111,117,119,140,147,154,155 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/AiTextCleanSheet.kt` | — | — | 造161 | — | 2 / 44,52,91,147 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/AiTextRewriteSheet.kt` | — | — | 造108,358 | 委104,105 | 5 / 65,71,84,114,123,140,145,165,177,204,283 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/AutoReadSheet.kt` | — | — | — | 委76 | 11 / 110,127,135,143 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BgTextConfigSheet.kt` | — | — | — | 委85,86,87,88 | 7 / 92,114,121,127,148,157,167,170,186,200,201,220,221,231,233,240 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BgmSceneSheet.kt` | — | — | 造183 · 变188,202 | 委97,98,99,100,108 | 2 / 136,162,190,191,196,204,205,206,224,245,300,317 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BgmSceneTableSheet.kt` | — | — | 造297 · 变302,316 | 委71,86,160,286,287,288,289 | 8 / 126,131,135,199,224,225,251,304,305,310,318,319,320,331,351 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BubbleStyleSheet.kt` | 列107 · 批键113 | — | 造216 | 委66,67,68 | 3 / 84,98,113,118 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/CastSheetCard.kt` | — | — | — | 委124,196,211,219 | 1 / — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ChangeChapterSourceSheet.kt` | 列193,253 · 批键257 · 批空198 | — | — | 委62,63 | 11 / 73,79,84,92,100,108,121,128,155,157,160,163,165,204,226,257,267,293,299,306,313,320,328 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ChapterSummarySheet.kt` | — | — | 造119 | — | 2 / 50,68 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/CharsetConfigSheet.kt` | — | — | — | 委28,30 | 1 / 37,41,45,47,56,62,72 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ClickActionConfigSheet.kt` | — | 126 ClickAreaCell(actionKeys.L,actionValues.L) | 造70 · 变66,67,96 | 委135 | 2 / 108,139,156,162 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ContentEditSheet.kt` | — | — | — | 委53,54,55 | 2 / 109,115,119,120,128,138,160,180,195 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ContentProcessesSheet.kt` | 列93 · 批键99 | — | — | 委91 | 5 / 99,102,103,108,119,121,151,161,165,167,208 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/DownloadSheet.kt` | — | — | — | 委63,66 | 3 / 111,133,142,151,161,171,217 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/EffectiveReplacesSheet.kt` | 列83 · 批键86 | 38 EffectiveReplacesSheet(effectiveRules.L) | 造57 | 委64,65 | 8 / 69,86,89,147 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/EyeProtectionConfigSheet.kt` | — | — | — | 委45,46 | 7 / 84,97,102,115,116,126,127 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/FloatingBarIconConfigSheet.kt` | — | 24 FloatingBarIconConfigSheet(items.L,customIcons.M) · 46 TitleBarActionConfigSheet(items.L,customIcons.M) · 68 BottomBarIconSheet(items.L,customIcons.M) · 90 ButtonIconConfigSheet(items.L,customIcons.M) | 变121,139 | — | 10 / 38,39,40,60,61,62,82,83,84,120 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/GlobalThemePage.kt` | 行363 · 批空370 · 单空390 | — | 造427,442 · 变439,449 | 委355,438,448 | 11 / 155,156,163,207,216,220,258,324,379,383,392,497,503,561,566 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/HighlightRuleConfigSheet.kt` | 列187 · 批键192 | 51 HighlightRuleConfigSheet(allConfigNames.L) | — | 委60,61,64,139 | 5 / 81,82,89,91,95,110,111,114,117,120,133,142,148,152,159,166,173,192,196,199,202,230,231,241,242,251,255,257 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/HighlightRuleEditSheet.kt` | 行739 · 批空763 · 单空744 | 124 HighlightRuleEditSheet(allConfigNames.L) | 造1013,1111,1153,1284,1363 · 变219,309,1029,1030,1151 · 正337 · 派358 | 委143,144,145,146,147,150,155,156,157,158,159,163,168,169,170,171,175,176,177,178,181,182,185,186,189,190,191,194,195,196,197,198,199,202,205,206,207,210,213,218,223,224,227,228,229,230,231,234,353,1074,1228,1229,1230,1231,1232 | 5 / 335,375,385,417,425,436,442,453,460,474,481,500,506,512,521,529,535,547,553,561,567,586,604,619,630,638,646,657,664,671,678,700,711,722,733,751,770,793,799,808,847,848,856,857,865,866,874,875,891,892,933,934,935,936,1249,1279,1297,1298,1393,1398,1409,1414,1437 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/MarkingSheet.kt` | — | — | 造451 | 委98,99,101,104,108,111,114,117,119 | 8 / 139,185,238,239,243,250,271,272,302,303 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/MoreConfigSheet.kt` | — | — | 造82 | 委78 | 51 / 84,98,101,104,107,110,113,116,119,122,132,135,138,141,144,147,150,155,165,168,171,174,177,180,183,186,189,192,195,198,201,207,210,213,368,420 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/PageAnimConfigSheet.kt` | — | — | 造18 · 变41,42 | — | 2 / 37,43 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/PageKeyConfigSheet.kt` | — | — | — | 委45,46 | 1 / 56,57,64,65,89,90,120,123,132,135 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/PhotoSheet.kt` | — | — | 新43 | 委45 | 1 / — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadAloudCastSheet.kt` | — | — | 造179 · 变121,122,184,210,244 | 委100,101,102,103,104,105,112 | 2 / 149,188,193,204,212,213,224,233,234,238,248,249,250,274,288,304 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadAloudConfigContent.kt` | — | — | 造93 · 变398,417,452,455 | 委581 | 7 / 99,128,145,151,161,169,180,189,197,205,214,222,230,238,245,258,270,284,288,293,306,317,330,341,346,350,356,360,365,383,403,432,456,481,489,496,501,513,520,532,540,567,587,593,644 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadAloudScreen.kt` | — | — | — | 委97,98,102,103 | 8 / 159,166,186,209,241,246,263,271,282,287,307,308,316,328,329,363 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt` | — | 33 ReadStyleContent(readMenuCustomIcons.M,bottomBarButtons.L) | 造60 | 委59 | 12 / 73,102,105,128,129,130,131,140,143 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderAudioDownloadSheet.kt` | — | — | 造147 | 委81,82,83,87,88 | 3 / 152,160,166,215,229,269,304 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderBookSheet.kt` | 列521,1208,1322 · 批双816,1214,1327 · 单空526,527,534,537 | 1180 ReaderSheetBookmarkList(bookmarks.L) · 1304 ReaderBookMarkingsPage(markings.L) | 造278,663 | 委154,243,384,639,640,1124 | 49 / 178,184,189,205,285,290,331,351,352,356,427,459,712,726,734,742,751,756,761,789,818,819,825,835,842,843,1082,1087,1091,1096,1102,1111,1136,1146,1151,1155,1162,1216,1217,1221,1222,1329,1330,1337,1338 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderMoreActionsSheet.kt` | — | 142 MoreActionsPager(actions.L) · 276 MoreActionsConfigContent(items.L,specs.L) | 造149,247,312,433,455 · 变93,136,149,169,284,302 | 委85,199 | 14 / 109,110,121,213,218,222,231,235,239,245,254,262,269,301,318,324,329,334,339,344,348,352,356,360,364,367,370,373,376,379,382,385,388,392,396,399,402,405,409,413,416,419,422,442,472 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ShadowSetSheet.kt` | — | — | — | 委35,36,37,38,39,40 | 2 / 56,64,70,79,88,99,100 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/SimulatedReadingSheet.kt` | — | — | — | 委41,42,43,44,45 | 2 / 52,56,68,74,83,93,112,113,115,124 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/SystemMenuPage.kt` | — | 67 SystemMenuPage(customIcons.M,bottomBarButtons.L) · 486 BottomBarTab(customIcons.M) | 造87 | 委76,79,80,81,82 | 7 / 95,112,123,124,140,141,164,220,236,252,264,282,296,310,331,341,352,362,370,377,393,401,413,429,442,456,468,509,519,532,541,554,598,602,609,622,630 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TextProcessingSheet.kt` | 列319,426 · 批键325,431 | 223 ReplaceRulesPage(allRules.L,effectiveRules.L) | 造143 · 变237,398 | 委121,122,123,235,248,249,396 | 12 / 148,190,192,201,213,217,219,285,292,296,302,325,366,381,431,434,445,447,456,493,501 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TextSelectMenuConfigSheet.kt` | 列146 · 批键181,235 · 单键172,224,278 · 单空152 | 66 TextSelectMenuConfigSheet(items.L) · 373 HiddenItemsFlowView(items.L) | 变85,86,87,196,201,250,255,307 | 委77,81,82,83 | 8 / 131,175,181,195,200,228,235,249,254,290,306,389 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ThemeListContent.kt` | 网456 · 批键474 · 单键592 | — | 造116,230,715 · 变163,165,167,697,701,706,713,729,873 | 委143,144,146,151,153,155,158,160,196 | 4 / 235,252,271,286,300,311,336,343,351,361,370,413,438,476,505,510,542,598,645,654,699,703,739,744,750 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ToolButtonConfigSheet.kt` | — | 7 ToolButtonConfigSheet(items.L,customIcons.M) | — | — | 2 / — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TypographyPage.kt` | — | — | 造71,72,73 · 变75 | 委89,92,93,94,95 | 6 / 169,237,245,253,254,255,260,265,274,275,276,281,286,311,320,329,339 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TypographyTabs.kt` | — | 202 TipPositionDropdown(tipNames.L) | 造1254,1260 · 变215,706,721,822,837 | 委124,278,279,280,281,282,283,453,454,455,456,457,458,459,460,461,462,464,465,467,468,939,940,941,942,945,946,947,948,951,952,953,954 | 41 / 150,179,186,189,190,217,301,308,321,332,338,370,382,394,406,418,426,437,484,494,515,525,543,559,571,582,593,603,615,625,637,651,667,669,672,678,684,723,731,739,747,756,767,781,791,839,847,855,863,872,883,892,907,917,966,970,974,978,988,992,996,1000,1010,1014,1018,1022,1076,1110,1115,1132,1137,1158,1214 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/UnderlineConfigSheet.kt` | — | — | — | 委40,41,42,43,44,45,46,47,48 | 2 / 64,76,82,90,101,110,135,144,156,157 |

#### 剪辑（6 个有记录文件）

| 源码相对路径 | Lazy 行号 | 集合签名 | 构造、转换与派生 | 可变声明 | 函数参数数 / 字面量行号 |
| --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt` | — | — | 变262,262,262,263,264 | 委138,139,140,141,142,143,144,145,146,147,148,149,150,151,152,154 | 2 / 282,283,287,291,295,296,297,298,299,300,359,423,475,482,485,486,487,493,494,495,501,502,503,534,541,581,582,584,587,588,589,590,592,593,594,597,598,600,601,610,611,612,613,614,615,616,625,636,641,642,653,656,657,658,659,660,661,662,663,682,683,685,688,689,690,691,693,694,695,698,699,701,702,712,720,731,736,737,742,745,746,747,748,749,750,751,752,763,764,774,775,776,777,778,779,780,782,807,837,838,851,852,874,875,896,897,935,936,950,953,957,971,981,982,996,997,1062,1069,1080,1088,1102,1112,1119 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioExportSheet.kt` | — | — | 造269,312 | 委100 | 6 / 163,216,230,236,242,255,273,301,316,345,352,353,451,460,470,486,528,550,562,579 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioHubView.kt` | 列166 · 批键356 · 单空174,249,281,291,332 | 421 CorruptedDraftsBanner(items.L) | 造533 · 变258 | 委127,128,129,130,131,527,528 | 19 / 148,150,269,306,317,356,362,365,366,367,368,381,382,395,396,409,410,454,460,547,560,642,645,647,648,649,652,653,654,657,658,659 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioInspectorPanels.kt` | — | — | 造461,534,557,988,1154,1155,1156,1157,1158,1159,1160,1161,1162,1163,1164,1165,1373,1552,1585,1682,1795 · 变477 | 委508,904,905,1602,1774,1775,1776,1777,1778,1779,1780,1781,1976 | 16 / 440,444,465,481,497,498,513,538,550,581,595,598,610,613,625,628,644,645,655,656,666,667,684,689,694,699,724,764,765,779,780,790,791,801,802,812,813,822,830,837,849,870,875,880,909,916,929,932,945,951,957,968,1019,1033,1034,1044,1045,1055,1064,1081,1136,1139,1168,1209,1210,1217,1222,1223,1226,1227,1230,1231,1234,1235,1238,1239,1242,1243,1246,1247,1250,1251,1284,1296,1306,1325,1328,1361,1364,1384,1395,1396,1399,1400,1403,1404,1414,1421,1422,1427,1428,1434,1445,1456,1461,1462,1479,1499,1546,1581,1589,1657,1664,1692,1808,1822,1829,1830,1836,1837,1843,1844,1851,1862,1871,1886,1887,1894,1913,2006,2027,2038,2042,2049,2067,2068 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt` | — | — | 造263,1167 · 变420,730 · 新208,209,210,211,212,213,1207,1208,1411,1412,1413,1588,1589,1590 | 委215,216,217,218,219,285,286,287,288,289,290,291,405,1209,1415,1586,1591 · 赋372,464,525,526,527,997 | 37 / 708,710,714,723,724,740,741,743,747,757,758,881,891,1438,1442,1443,1533,1534,1535,1616,1617,1622,1626,1627,1699,1703,1704 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt` | — | 978 VirtualizedTimelineRuler(markers.L) · 1243 KeyframeDiamondsOverlay(keyframes.L) | 造188,965,971 · 变197,197,217,218,467,578,662,732,782,964,1252,1252 · 新164,165,166,167,168,1005,1006,1007,1008,1108,1109,1110,1291,1292,1374,1375,1472,1473,1618 | 委171,172,173,174,1101,1178,1208,1293,1343,1378,1430,1431,1477,1578,1579 · 赋203,204,388 | 44 / 282,307,333,336,339,377,378,439,444,445,481,482,486,490,495,572,573,574,590,591,595,600,622,623,624,656,657,658,674,675,679,686,708,709,710,744,745,749,754,776,777,778,795,796,800,805,1186,1190,1191,1216,1220,1221,1307,1312,1313,1347,1351,1392,1397,1398,1435,1436,1446,1447,1503,1508,1509,1583,1584,1597,1598,1626,1627,1628 |

#### 题库（8 个有记录文件）

| 源码相对路径 | Lazy 行号 | 集合签名 | 构造、转换与派生 | 可变声明 | 函数参数数 / 字面量行号 |
| --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankAiTab.kt` | — | — | — | 委95 | 8 / 112,138 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt` | 列189,1301,1836,1858,1970,2074,2238 · 行2049 · 批键258,1850,1863,1975,2054,2079 · 单键196,205,230,240,248,269,1307,1383,1418,1842,2243,2291,2370,2425 | 1031 EqualWidthTagGroup(items.L) · 1156 RenderTreeNodes(nodes.L,expandedNestedFolders.S) · 1259 CollectionOutlineView(orderedSlots.L) · 1663 OutlineSlotGroupSection(slots.L) | 造1937,2054,2278,2395 · 变290,297,747,921,1088,1521,1521,1685,2218,2218,2218,2222,2223,2223,2223,2226,2232,2389,2412,2432,2437 | 委137,281,282,866,867,1268,1269,1270,1572,1573,1574,1575,1764,1765,2013,2014,2015,2207,2208,2209,2211,2212,2213,2214 · 赋769 | 25 / 132,147,154,159,174,180,200,222,234,235,244,258,261,284,285,286,290,291,297,298,304,304,305,306,551,561,571,581,591,756,775,913,914,930,931,944,1017,1020,1096,1250,1280,1282,1285,1440,1465,1475,1485,1491,1529,1539,1554,1558,1567,1577,1578,1579,1583,1584,1590,1591,1597,1598,1604,1605,1611,1611,1612,1616,1756,1773,1780,1782,1787,1790,1822,1831,1846,1850,1863,1865,1906,1928,1932,1943,1947,1975,1977,2023,2026,2032,2039,2054,2058,2079,2114,2122,2129,2137,2162,2166,2175,2179,2189,2193,2252,2253,2272,2283,2351,2380,2389,2390,2399,2412,2413,2427 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt` | 列105,191,585,772,1290 · 单键111,119,197,321,590,645,693,777,793,837,1295,1366,1384,1503,1518,1556 | 938 SevenDayBarChart(points.L) | 造507,518,574,575,576,976,1025,1033,1196,1218,1376,1393,1418,1477 · 变604,632,659,730,737,1129,1192,1478,1478,1506,1583 | 委182,183,433,434,435,436,437,438,571,572,721,722,764,765,766,767,1005,1006,1007,1008,1009,1010,1011,1012,1252,1253,1254,1255,1257,1258,1259,1261,1262,1263,1265,1266,1267,1270,1272,1273,1274 | 6 / 114,150,255,264,275,285,295,372,381,393,401,409,418,445,446,447,451,452,469,470,476,480,498,512,523,529,530,542,542,552,556,600,608,620,628,636,655,663,677,684,715,716,724,725,726,730,731,737,738,744,745,750,750,805,812,819,826,850,859,868,875,888,892,901,905,914,918,927,931,1041,1055,1056,1062,1063,1071,1072,1096,1107,1129,1168,1178,1186,1224,1228,1236,1311,1320,1341,1342,1348,1349,1356,1357,1397,1405,1406,1413,1414,1424,1430,1440,1441,1449,1450,1456,1457,1463,1464,1469,1505,1528,1538,1575,1576,1583,1584,1590,1591,1597,1630,1634 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt` | 列193,542,711 · 批键580,671,735 · 单键199,210,223,256,297,315,333,548,571,661,693,716,725,777 | 1075 MergeCollectionsDialog(collections.L,sources.L) | 变386,391,432,950,1115,1146 | 委366,367,368,372,373,374,375,376,377,378,379,825,826,827,828,1082,1083 · 赋967 | 20 / 133,134,135,141,147,152,157,203,214,215,216,268,281,291,309,327,345,447,452,456,470,476,551,553,557,574,582,587,628,631,646,653,654,671,678,685,686,696,735,765,780,801,805,816,820,830,831,832,834,834,835,835,836,836,837,837,840,840,841,842,856,860,870,874,885,890,900,905,912,916,958,973,1087,1088,1097,1126,1136,1141,1142,1146 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt` | 列1373,1531 · 网1208 · 批键1216,1396,1594 · 单键1380,1444,1536,1571 | 1165 PracticeJumpSheetContent(drafts.M) | 造564,583,583,584,584,1274,1294,1551 · 变472,576,576,580,580,763,1522,1523 · 新132 | 委164,165,166,167,168,511,589,590,591,1352,1516 | 18 / 145,149,219,321,343,344,362,366,379,384,385,400,404,416,422,434,453,454,458,466,494,498,759,783,785,819,839,928,935,942,951,970,1045,1216,1268,1269,1277,1297,1322,1340,1396,1415,1422,1479,1486,1493,1553,1594,1607 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankScreen.kt` | — | — | 造262 | 委90,92,93,94,96,99,245 | 9 / 340,345,359,360,370,371,408,422,439,444,474,494,502 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSearchTab.kt` | 列104 · 批键404 · 单键110,121,353,374,389 | 474 SearchResultQuestionCard(displayFields.S,highlightTerms.L) | 造272,298,324 · 变96,242,276,302,328,491,491 | 委87,88 | 7 / 113,114,115,136,143,151,157,252,285,311,337,404,411,412,413,422,434,451,527,673 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt` | — | 327 QbMarkdownOrHighlightedText(highlightTerms.L) · 609 QbQuestionImagesRow(imageIds.L) · 739 QbOptionRow(highlightTerms.L) | 造209,216,227,236,907,950,985,1072 · 变906,1073,1073,1084,1098 | 委615,655,656,895,898,901,910,911,912,913,917 · 赋386,398,600 | 8 / 658,659,673,683,723,725,731,732,929,937,943,953,965,966,973,974,980,981,989,990,997,998,1006,1007,1013,1014,1020,1021,1031,1063,1064,1068,1114,1121,1134,1144,1211 |

#### 设置（84 个有记录文件）

| 源码相对路径 | Lazy 行号 | 集合签名 | 构造、转换与派生 | 可变声明 | 函数参数数 / 字面量行号 |
| --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt` | 批双597 · 单键589,684 | 941 KiyoriSettingsHomeGroupCard(entries.L) | 造199,203,232,266,300,336,381,382,387,392,397,444 · 变371,445 | 委544,545 | 77 / 563,564,599,600,626,641,642,646,650,850,858,865,878,888 |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt` | 列196 · 单键199,228,248,256 | — | 变132,209 | 委69,70,71,72,73,74,75,76,77,78 | 3 / 154,173,189,190,191,206,207,208,215,220,221,235,282,340,340 |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSpotAnchor.kt` | — | — | — | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsUi.kt` | 列422 · 批空426 · 单空506 | — | 变361 | 委355 | 8 / 148,404,407,411 |
| `apps/android/src/main/java/com/kiyori/feature/settings/ModelConfigAutoSaveSupport.kt` | — | — | 造38,40,41 · 变64,73 · 新192,193 | 赋39,75 | 4 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/AssistantWorkspace.kt` | — | 84 AssistantSections(titles.L) | 变96,186,200,218 | 委110 · 赋225 | 3 / 99,135,255,256,258,265 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/AvatarPicker.kt` | — | — | — | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/BackupCards.kt` | — | — | — | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/BackupDialogs.kt` | 列206,309,408,486 · 批键211,314 · 单空413,421,431,441,451,491,499,509,519,529,539,549 | 192 ProfileSelectionDialog(profiles.L) · 262 ChatHistoryExportSelectionDialog(chatHistories.L,selectedChatIds.S) | 变297,297 | 委90 | 21 / 71,72,73,79,95,96,113,120,127,132,133,137,203,204,211,218,249,254,273,274,297,303,314,318,332,340,406,407,427,437,447,457,462,467,484,485,505,515,525,535,545,555,560,565,681,689,696,789,791 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/BackupManagementCards.kt` | — | — | — | 委597 | 10 / 604 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/CharacterCardAssignDialog.kt` | — | 50 CharacterCardAssignDialog(characterCards.L) | — | — | 4 / 64,65,66,93,100,115 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/CharacterCardDialog.kt` | — | 80 CharacterCardDialog(allTags.L) · 1106 CharacterCardToolAccessDialog(builtinOptions.L,packageOptions.L,skillOptions.L,mcpOptions.L) · 1362 CharacterCardFixedModelPickerDialog(configSummaries.L) · 1566 CharacterCardFixedMemoryProfilePickerDialog(preferenceProfiles.L) | 造221,576,587,1122 · 变178,217,222,229,238,514,580,590,1074,1075,1076,1077,1081,1151 | 委111,112,115,118,121,124,127,130,131,132,133,134,137,138,142,143,156,157,158,161,164,167,1119,1120,1121 | 15 / 268,322,323,337,350,382,404,449,468,487,512,707,714,715,825,829,929,945,971,1045,1046,1054,1055,1193,1198,1208,1212,1218,1220,1268,1347,1582,1733 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/CharacterGroupAssignDialog.kt` | — | 50 CharacterGroupAssignDialog(characterGroups.L) | — | — | 4 / 64,65,66,93,100,115 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/ChatStyleOption.kt` | — | — | — | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/ColorPickerDialog.kt` | — | 102 ColorPickerDialog(recentColors.L) | 造39,340 | 委165,166,167,168,169,170,171,172 | 1 / 224,247,344,359,360,364,366,378,391,392,400,401,409,410,418,433,434,442,443,451,452,466,492,591,593,617 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/ExpandableStatusText.kt` | — | — | — | 委34,35 | 0 / 48,56 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/KiyoriSettingsSectionPrimitives.kt` | — | 183 KiyoriSettingsChoiceChipsRow(options.L) | — | — | 3 / 228 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/MarkdownSyntaxHighlighting.kt` | — | — | — | 赋85,86,87,88,158,204,295,296,318,327,338,359,405,406,407,438,439,464,465,494,513,531,559,576,582 | 0 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/ModelNameTagEditor.kt` | 列802 · 批键810 | 186 ModelNameTagEditor(models.L) · 519 CompleteModelTagFlow(models.L) · 769 ModelSortSheet(models.L) | 造105,106,110,124,147 · 变136,138,172,174,534,549,570 | 委202,203,204,205,723,775 · 赋588,590 | 16 / 294,306,307,321,332,356,414,439,442,443,447,453,454,457,472,473,476,488,489,502,503,728,729,738,746,748,761,812,918 |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/RoomDbBackupComponents.kt` | — | — | — | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/ThemeSettingsComponents.kt` | — | — | — | — | 4 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/UpstreamModelPickerSheet.kt` | 列331 · 批空344 | 60 UpstreamModelPickerSheet(models.L,existingModels.S) | 造361,540 · 变71,71,86,90,98,98 | 委70,76,79,82 | 3 / 201,208,215,217,239,270,361,518 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt` | 单键89,151,243,259,300 | — | — | 委78,196,197,198 | 0 / 97,106,115,132,136,140,159,272,283,293,324,339 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentPersonalizationScreen.kt` | 单键181,300,370,393 | — | 造334 | 委118,119,120,121,155 | 4 / 195,199,209,213,235,265,275,313,341 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ArtifactStorageSettingsScreen.kt` | — | — | 造156 | 委78,79,80,81,82,83,84,85,90 | 2 / 172,180,217,242,285,311,316,332,332,333,334,334,335,337,338,351,354,355 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt` | — | — | 造244,270,379 | 委105,106,107,212,348 | 6 / 155,165,246,276,381 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt` | — | — | 造197 · 变266,266 | 委133,135,137,138,139,140,141,142,143,145,146,147,148,149,150,152,153,154,155,156,157,158,159,160,161,162,163,165,166,168,169,170,171,172,173,174,175,176,177,178,179,180,181,182,189,190,191,198,199,200,201,202,204,205,206,207,209,210,211 | 1 / 486,492,520,524,543,547,580,592,593,604,608,634,650,667,680,704,714,721,726,745,746,785,789,843,844,845,887,888,892,903,904,908,918,919,923,936,986,987,991,1055,1056,1089,1102,1103,1104,1124,1133,1135,1150,1194,1195,1209,1214,1215,1216,1218,1260,1262,1277,1281,1282,1283,1285,1304,1345,1347,1368,1373,1374,1379,1381,1397,1402,1403,1404,1406,1422,1427,1428,1429,1431 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt` | 列293,1541,2189 · 批键1548,2196 · 单空300,321,332,347,450,471 | 795 ChatHistoryGroupAssignDialog(groups.L) · 939 CharacterCardStatsCard(stats.L,characterCards.L) · 1013 CharacterGroupStatsCard(stats.L,characterGroups.L) · 1326 ChatHistoryBatchSelectorCard(chatHistories.L,characterCards.L,characterGroups.L,selectedChatIds.L) · 2122 UnboundWorkspaceCard(unboundWorkspaces.L) | 造238,362,1980 · 变123,456,1024,1525,1813,1823,1887,1907,2003,2006,2174,2174 | 委164,165,166,167,190,191,192,193,205,239,255,256,257,258,259,260,261,262,263,264,266,267,268,269,270,271,278,805,806,807,1347,1348,1349,1350,1351,1352,1353,1354,1355,1356,1357,1358,1359,1360,1361,1364,1945,1958,2128,2129,2130,2131 · 赋2350,2351 | 11 / 134,290,326,337,356,453,505,509,512,530,532,545,547,573,579,582,601,603,614,616,648,654,657,663,665,706,708,727,728,735,783,784,785,812,816,1441,1443,1456,1461,1466,1471,1484,1524,1533,1548,1554,1639,1649,1673,1682,1684,1686,1694,1697,1698,1708,1710,1715,1716,1730,1740,1742,1744,1752,1755,1756,1766,1768,1773,1774,1788,1792,1794,1807,1856,1871,1876,1877,1883,1885,1933,1935,1947,1948,1949,1961,1968,1970,1971,1978,1982,1990,2000,2002,2013,2014,2040,2174,2180,2196,2200,2218,2250,2252,2298 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ContextSummarySettingsScreen.kt` | — | — | 造259,315 · 变1223 · 新479,639,695 | 委118,124,125,158,161,164,166,169,172,175,178,181,182,192,246,247,977,1038 · 赋1258 | 25 / 277,278,291,346,354,359,365,367,369,371,376,378,383,396,398,399,413,414,415,416,418,453,454,1072,1221,1239,1304 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/CustomEmojiManagementScreen.kt` | 列476 · 网166 · 批键252,484 · 单空173,482 | 390 CategorySelector(categories.L) | 变455 · 正613 | 委95,96,97,98,99,100,101,102,103,399,453,598,599 | 7 / 144,147,149,150,153,155,158,160,204,212,228,252,255,256,257,268,269,287,293,304,308,319,323,329,355,457,469,482,484,603,604,610,615,627,629,635 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt` | 单键342,377,417,426,441,466,593,609 | — | 变144,146,153,196 | 委125,126,127,128,129,130,131,132,133,135,136,137,138,252,270 | 1 / 336,350,360,366,396,436,452,472,490,541,559,603,642,646 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ExternalHttpChatSettingsScreen.kt` | — | — | 造354 · 变188,523 | 委127,132,133,134,135,144,145,146,147,155 | 2 / 286,287,288,289,290,294,295,331,368,388,446,492,515,522,526,540,560,567,569,577,578,609,631,645,661,681,692,721,750,766,772,791,797,816,822,841,855,874,875,876,882,885,917,918 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/FunctionalConfigScreen.kt` | 列198 · 批键229 · 单键204,272 · 单空227 | 331 FunctionConfigCard(availableConfigs.L) | 造484,514,560,598,636,658,675,705,721,737 · 变176,178 | 委82,83,97,100,101,102,103,342,343,353,354,356 | 4 / 161,229,247,275,299,300,301,302,304,322,323,479,885 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/GitHubAccountScreen.kt` | — | — | — | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/LanguageSettingsScreen.kt` | — | — | — | 委72,73,85 | 2 / 113,197,214 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/LayoutAdjustmentSettingsScreen.kt` | — | — | 造254 | 委67,68,69,81,82,83,84,85,169 | 4 / 153,238,239,261,305,306,307,382 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemoryRebuildDateSelector.kt` | — | — | — | 委18,19 | 1 / 22,25,30,31,33,42,42,45 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt` | 单键120,267,304,313,324,373,488,585 | — | 造306,339,349,411 · 变387 | 委109,139,142,155,156,157,158,159,160,161,162,164,167,170,173,177,178,181,182,183,248 | 1 / 285,332,333,334,344,356,362,363,396,417,426,427,436,437,446,447,456,457,466,467,476,477,483,500,510,511,522,523,526,527,539,540,574,592,621,625 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/MnnModelDownloadScreen.kt` | 列184 · 批键213 · 单键190 · 单空211 | — | 造196 · 变70,76 | 委60,61,62,63,64,66,334,335 | 2 / 88,89,107,149,170,213,217,231,232,233,234,236,248,249,342,347,383,402,490,535,557,593 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelConfigScreen.kt` | 列337,1875 · 批键1881 · 单键349,421,795,810,829,839,848,857 · 单空1880 | 1847 ModelConfigurationPicker(summaries.L) | 造116,120,128,135,139,143,148,162,526,797,1551 · 变1278,1840 · 新1104,1136,1360 | 委208,209,211,220,221,222,223,224,225,226,227,230,231,232,233,234,265,1105,1108,1109,1362,1363,1364,1366,1367,1368,1369,1370,1371,1378,1380,1381,1855 · 赋523 | 5 / 389,435,444,506,542,645,662,718,875,876,904,910,917,927,929,945,949,962,965,990,996,1003,1013,1015,1025,1029,1042,1045,1056,1057,1058,1066,1068,1084,1085,1159,1236,1247,1265,1269,1270,1294,1303,1308,1317,1321,1617,1632,1699,1706,1713,1721,1736,1744,1870,1880,1881 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt` | 列1956,2463 · 批键2088,2467 · 单空1962,2078,2086 | 1916 CharacterCardTab(characterCards.L,allTags.L) · 2143 CharacterCardItem(allTags.L) · 2405 GroupCardTab(groups.L,characterCards.L) · 2486 GroupCardItem(memberNames.L) · 2675 GroupCardDialog(allCharacterCards.L) | 造440,440,894,1781 · 变594,632,992,992,1411,1411,1946,1951,2420,2690,2697,2697,2698,2838,2895,2934 · 派631 | 委135,162,163,167,168,169,170,173,174,175,178,179,180,181,182,185,188,190,191,192,193,194,195,196,197,198,199,200,201,202,516,529,530,531,532,635,636,637,640,641,642,651,660,661,1941,1943,1976,2218,2416,2561,2689,2693,2694 · 赋437,3025 | 34 / 882,913,928,933,934,935,936,943,946,949,954,972,982,986,987,988,1004,1012,1016,1021,1024,1056,1060,1064,1067,1095,1100,1104,1107,1130,1134,1153,1157,1171,1175,1179,1182,1201,1205,1209,1212,1226,1232,1233,1244,1245,1249,1252,1266,1273,1274,1280,1283,1287,1290,1305,1306,1307,1308,1310,1318,1319,1329,1330,1331,1337,1340,1348,1349,1359,1366,1367,1373,1376,1380,1383,1397,1398,1399,1410,1419,1449,1475,1477,1487,1489,1500,1501,1502,1519,1568,1649,1671,1672,1681,1682,1683,1694,1696,1705,1706,1755,1765,1766,1784,1833,1835,1854,1855,1985,1997,2000,2001,2005,2010,2011,2015,2020,2021,2025,2035,2047,2052,2053,2059,2060,2066,2067,2088,2093,2094,2095,2097,2098,2221,2233,2239,2240,2244,2255,2256,2260,2270,2271,2275,2285,2286,2290,2301,2302,2306,2318,2319,2323,2467,2475,2476,2477,2478,2564,2576,2584,2585,2589,2599,2600,2604,2613,2614,2618,2627,2628,2632,2709,2794,2796,2797,2815,2819,2820,2833,2893,2930 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsTagComponents.kt` | 列88 · 批键174 · 单空92,162,165 | 65 TagTab(tags.L) | 变82,86,377 | 委79 · 赋383,384,385 | 10 / 174,177,178,258,259,266,280,290,300,310,314,328 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/PersonaCardGenerationScreen.kt` | 列638 · 批空645 · 单空678 | — | 造72,77,177,178,364,392,483,487 · 变242,447,462 · 正481,485,489 | 委161,167,168,169,170,177,178,179,180,181,182,183,184,185,186,187,188,218,219,220,221,222,223,224,225 · 赋235,320,467 | 5 / 606,626,692,704,721,744,772,776,779,783,786,790,793,797,803,806,808,809,817,821,822,832,833,848,864,868,879,883,894,898,909,913,924,928,939,943,954,958,969,973,985,986,987,992,995,1001,1002,1034,1035,1043,1044,1045,1049,1050,1070,1071,1079,1080,1081,1084,1085,1090,1091,1099,1100,1101,1102,1103,1128,1129 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt` | 单键245,280,327,424,492,515 | 555 ScreenControlLogsDrawer(records.L) | 造348,361,383,400,433 | 委154,155,156,157,184,195,196,200,201,202,203 | 3 / 291,339,354,367,376,391,405,417,438,450,451,456,469,470,475,487,502,526,543,550 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/SpeechServicesSettingsScreen.kt` | — | — | — | — | 2 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/SpeechToTextSettingsScreen.kt` | — | — | 变172,630 | 委99,100,106,107,108,109,110,112,113,114 | 3 / 144,178,179,180,201,273,293,303,312,323,334,343,354,363,375,424,469,478,486,497,508,527,550,551,552,556,570,573,583,584,598,604,631 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/SubagentSettingsScreen.kt` | — | — | — | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TagMarketScreen.kt` | 列93 · 批键121 · 单键100,118 · 单空110 | — | 造104 · 变71,73,79 | 委61,62,63,64,65,67,68,245 | 2 / 121,125,139,140,141,148,150,157,160,190,191,274,286 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsComponents.kt` | — | 88 UsageSegmentedBar(options.L) · 404 UsageDailyTrendChartCard(points.L) · 617 UsageShareBreakdownCard(items.L) | 造517 | 委419 · 赋545 | 5 / 112,460,649 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt` | 列643 · 批键780 · 单键649,659,677,698,708,717,756,800 · 单空778 | — | 造106,203,204,205,206,250,651 · 变188,200,201,255,339,345,346,348,349,350,375,422,422,431,432,433,434,445,448,494,496,511,512,515,518,533,555,1340,1341,1352 | 委129,130,131,132,133,135,136,137,138,139,152,153,154,155,156,157,159,160,549,550,551,876,877,878,879,880 · 赋451,452,453,454,455,1290,1291,1292,1293 | 4 / 575,580,588,591,601,607,614,620,628,671,693,702,711,742,780,787,791,814,815,816,825,826,834,838,849,850,893,894,895,912,918,926,927,938,939,950,951,963,964,976,979,1013,1014,1023,1024,1025,1026,1028,1040,1041,1050,1051,1052,1053,1055,1067,1068 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ToolPermissionSettingsScreen.kt` | 列205 · 批键254 · 单键211,230,345 · 单空252 | — | 造243,377 · 变188,246 | 委102,103,104,114,115,116,117,118,119,120 | 3 / 169,252,254,327,383,393,394,406,409,451,455 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TtsEditorPanels.kt` | — | 142 TtsVoicePanel(voices.L) | 造99,192,234,262 · 变62,160,243,288 | 委47,48,156,229,296,297,298 | 4 / 60,76,95,97,100,102,105,108,111,114,116,157,174,176,212,213,214,235,236,273,286,312,320 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TtsSettingsScreen.kt` | — | — | 变114,181,193,360 · 正87 | 委80,81,95,96,98,99,101,102,105,352,353 | 2 / 187,188,197,208,251,277,326,337,355,356,357,359,365,367,371,371,376,377,378,379,380,387,388 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/UserPreferencesSettingsScreen.kt` | — | — | 造268 | 委110,111,112,113,114,115,116,117,118,119,120 | 1 / 206,214,217,218,220,231,232,233,240,241,242,315,378,461,462,463,464,466,474,475,484,485,486,487,489,500,501,509,517 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/WaifuModeSettingsScreen.kt` | — | — | 造264 | 委121,122,125,126,153,154,155,156 | 2 / 234,257,296,297,301,314,330,331,335,353,381,434,448,454,476,482 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriAppearanceCenterPage.kt` | 单键453,465,487,510,532,551,608,645 | 1046 KiyoriEmbeddedLanguageSection(supportedLanguages.L) | 造517,870 · 变686,686 · 正1273,1279 | 委261,264,279,280,282,283,284,285,286,287,288 | 13 / 431,438,479,503,524,542,545,546,562,574,575,581,582,583,595,601,621,624,627,632,658,690,699,703,715,722,731,742,765,783,806,815,1140,1159 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriInterfaceCustomizationSection.kt` | — | — | 造319,343,346,347,418,423,477,567 · 变437 | — | 12 / 145,162,179,198,235,244,267,288,364,457,535 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt` | — | — | 造454 | 委109,451 | 6 / 121,159,169,188,207,226,248,262,310,367,374,648 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt` | — | 939 AccentSwatchItem(wheelColors.L) | 造134,658,663,668,673,694,705,1587 · 变1329 | 委174,401,1136,1137 · 赋722,724,733,738,745,752,760,762 | 15 / 196,227,239,262,283,305,330,353,364,393,415,419,431,487,892,922,1090,1115,1172,1178,1181,1188,1523 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemePacksSection.kt` | — | 113 KiyoriThemePacksSection(userPacks.L) | 造508,771,772,774,779 | 委133,134,503 · 赋873 | 17 / 234,247,248,250,251,252,313,314,316,317,318,319,333,359,377,612,625,628,629,632,638,639,642,648,649,652,659,660,668 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeStudioSheet.kt` | — | 154 KiyoriThemeStudioSheet(existingPublicIds.S) · 180 KiyoriThemeStudioSheetContent(existingPublicIds.S) | 造255,281,739,992,1015,1016,1018,1023,1032,1113,1149 · 变282,283 | 委225,226,227,228,234,235,236,237,239,240,241,242,245,247,248,249,250,252,253,254,257,258 · 赋215,216 | 10 / 446,453,467,468,487,493,499,506,511,528,529,542,557,573,583,584,595,596,606,623,642,655,656,674,693,705,715,716,733,753,772,784,799,858,867,883,901,906,985 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsTabs.kt` | 列131,275,367 · 单空136,146,158,208,238,241,280,295,305,316,326,372,617,698 | 331 BackupSystemTab(recentRoomDbBackups.L) | 变107 | — | 19 / 111,517 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSchemesTab.kt` | — | — | 造186,450,578 · 变498 | 委101,106,107,108,109,110,111,112,113,114,115,656 | 4 / 226,240,262,276,315,316,317,318,351,352,353,354,355,359,368,369,372,379,382,391,394,406,407,408,421,422,435,438,465,466,478,479,480,483,484,490,493,515,516,528,529,530,543,547,565,568,598,599,617,618,753,760,762,763,764,767,768,769,772,773,774,778,779,780,785,793,794 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsBackgroundTab.kt` | — | — | — | 委56,57,58,59,60,61,62,63 | 6 / 92,93,95,118,120,122,130,132,134,136,138 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsBasicTab.kt` | — | — | — | 委63,64,65,135,136,137,138,139 | 3 / 78,80,94,160,162,164,166,168,173 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt` | — | — | 造172,173 | 委226,410,645,646,647,649,650,651,652,653,654,655,656,657,658,659,660,661,662,667,672,673,674,675,676,677,678,679,680,681,682,683,684,685,686,687,688,689,690,691,692,693,694,695,696,697,698,699,700,701,702,703,704,705,706,707,708,709,710,711,712,713,714,715,716,717,718,719,720,721,722,723,724,725,726,727,728,729,1699 | 3 / 492,496,500,510,521,888,892,905,906,907,908,909,910,911,912,913,914,915,916,917,918,919,920,921,922,923,924,925,926,927,928,929,930,931,932,933,934,1115,1175,1182,1189,1200,1207,1208,1214,1221,1234,1250,1259,1263,1278,1282,1294,1301,1308,1316,1323,1334,1335,1341,1342,1348,1349,1355,1356,1362,1363,1369,1370,1376,1377,1383,1384,1390,1391,1397,1398,1404,1405,1415,1422,1423,1429,1445,1453,1457,1465,1469,1481,1488,1495,1503,1510,1521,1522,1528,1529,1535,1536,1542,1543,1549,1550,1556,1557,1563,1564,1570,1571,1577,1578,1584,1585,1591,1592,1605,1607,1610,1612,1614,1622,1624,1626,1628,1630,1632,1634,1636,1638,1640,1642,1666,1682,1737,1741 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsContentEditor.kt` | — | — | — | 委127,132,133,134 | 2 / 186,203,215,226 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsInputTab.kt` | — | — | 造88,139 | 委44,45,46,47,48 | 0 / 93,112,124,145 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsInterfaceTab.kt` | — | — | — | 委52,53,54,56,57,58 | 0 / 90,105,129,133,145,149,175,195 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsPreviewComponents.kt` | — | — | 造680,808 | — | 1 / — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsTabs.kt` | 列93 · 行106 · 批键87 | — | — | — | 12 / 87 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSnapshotPreview.kt` | — | — | — | 委23 | 0 / 49 |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt` | — | 786 KeyPoolBrowser(pool.L) · 955 ApiKeyEditDialog(pool.L) | 造115,116,794 · 变274,301,310,311,328,426,440,582,615,724,749,805,811 · 新83 | 委85,86,87,88,89,98,109,110,111,112,113,114,115,116,118,800,801,963,964 | 7 / 425,439,479,507,508,537,546,569,581,597,614,632,653,684,689,700,705,711,712,713,720,722,731,732,744,745,870,880,929,941,982,983,986,990,1000,1002,1013,1015,1034 |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ModelApiSettingsSection.kt` | 列1997,2133 · 批空2001,2136 | 1974 ApiProtocolSelectionSheet(options.L) | 造391,395,541,1016,1826,2243 · 变156,739,1288,1532,1543,1855,1891,1904,1917,2078 | 委134,165,166,167,168,169,172,175,178,179,180,181,182,188,189,192,193,194,197,199,201,204,207,212,216,219,513,514,515,516,517,940,941,1160,1815,2074 | 13 / 362,956,973,983,984,1029,1030,1062,1064,1074,1080,1086,1099,1110,1132,1137,1179,1191,1211,1223,1230,1236,1246,1257,1268,1279,1292,1295,1302,1303,1304,1316,1318,1331,1332,1342,1343,1344,1356,1358,1371,1372,1381,1386,1397,1430,1436,1451,1457,1459,1821,1838,1842,2105,2107,2114,2117 |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ModelParametersSection.kt` | — | — | 造470,471 · 变167,267,281,297,314,315,316,317,335,478 · 新76,77 | 委72,73,74,75,80,81,82,320,397,724,725,726,727,733,734,735,736,743,744,745,746,749,750,1178,1179,1309,1365,1419,1459 · 赋982 | 8 / 325,329,388,392,507,510,513,519,531,554,562,778,779,789,796,812,816,818,819,826,830,831,857,867,884,885,893,894,903,907,915,919,950,954,956,957,964,968,969,979,981,1112,1233,1246,1259,1282,1283,1284,1285,1286,1293,1294,1321,1341,1377,1397,1430,1434,1453,1469,1481 |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsBackgroundSection.kt` | — | — | 造126 | — | 10 / 111,131,174,242,275,341,378,384,398,413,419 |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsBubbleStyleSection.kt` | — | — | 造77,217,255,469,616,727 | 委719 | 113 / 204,456,605,610,626,783,806,809,822,835,845,853,861,869,877,888,899,910 |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsCoreSections.kt` | — | — | 造176 | 委502 | 13 / 182,254,266,278,290,309,321,333,345,357,369,381 |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsFontAvatarSections.kt` | — | — | 造175,403 | — | 13 / 112,118,132,150,162,186,226,305,309,320,324,347,348,352,356,372,408,435,460 |
| `apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriCollapsingSettingsPage.kt` | 列263 · 单键272,281 | — | 派223,237 | — | 5 / 385 |
| `apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt` | — | — | 新665,666,667 | — | 6 / 389,720,737 |
| `apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsSpotAnchor.kt` | — | — | 造110,120 · 新168 | 委59 · 赋62,63 | 1 / — |
| `apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsWorkspacePage.kt` | — | — | 派125 | 委86 | 2 / — |
| `apps/android/src/main/java/com/kiyori/ui/components/settings/SettingsTextField.kt` | — | — | — | — | 1 / 88 |

## 3. 制度性与根因诊断

1. **读到新值和跳过重组是两个问题。** `gradle/libs.versions.toml:6`、316 和 `apps/android/build.gradle.kts:29` 指向 Kotlin 2.4.21 的 Compose 插件。阅读见 `libraries/reader/gradle/libs.versions.toml:21`、`libraries/reader/app/build.gradle.kts:6`。按本代默认 Strong Skipping 推演，未见构建文本显式关闭。可重启函数的非稳定参数通常比引用，稳定参数比较值。相同引用原地改变普通 var 可能漏刷新，等值但每次新建的集合可能失去跳过机会。普通 remember 键依等值判断，不能套用编译器缓存 Lambda 时按捕获稳定性选择的比较策略。Snapshot 读失效可独立重启读取作用域。实际 skippable、内联与豁免以 V14-01 为准。
2. **缓存缺少输入清单。** 书架空键闭包、Markdown 近似内容键、吸附点过宽的高频键分别会少失效或多失效。应以“输出改变时哪些输入必变”设计键。明确 owner 发布的快照、版本、配置、列表作用域、回调时效。不能靠强加 Stable 或全局集合白名单修复。
3. **行身份、类型和窗口是独立契约。** key 决定重排后的状态归属，contentType 决定复用兼容性，默认 null 对同构项合理。单个 item 内组合多少内容由内部实现决定。主消息窗允许有界 Column，剪辑按可见区裁剪，题号卡片却在单一槽位中遍历全量。单纯增加 key 无法限制这部分工作。
4. **缺少跨层反例。** 现有实现分别有局部保护，如书架 933 行已解释普通快照被缓存的问题，其他派生量仍重复同一模式。还需要从 owner 输入到展示投影的等长替换、同数换组、插入重排和播放头单独变化夹具。自动检查只报告候选，不能以命中总量给开发团队设清零目标。

<a id="findings14"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F14-01 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:449` BookshelfScreen、548 editStickySummary | 无键派生闭包捕获首次普通 uiState 和旧 Pager，可能取错搜索分组、编辑摘要和回顶目标 | 快照与可观察状态混用 | 中 | 否 |
| F14-02 | P1 | `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:825` UnifiedCanvasRenderer | 布局按内容长度等输入复用，等长变化或样式变化可能沿用旧布局与语义文本 | 布局缓存输入不完整 | 中 | 否 |
| F14-03 | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:187` StudioTimelineView | 播放头变化触发全轨吸附点去重排序，拖动回调还需核对新旧输入 | 动态标量与工程几何耦合 | 中 | 否 |
| F14-04 | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:1418` CollectionOutlineView、1685 OutlineSlotGroupSection | 单卡展开全量题号，长题集进入视口时产生与总题量相关的组合和测量 | 虚拟化粒度过粗 | 高 | 否 |
| F14-05 | P2 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt:68` MessageDisplay、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:968` ChatMessageLocatorDialog | 倒序头插或筛选后序号变更会重置旧行身份，同时有全量中间集合 | 以展示位置代替来源身份 | 中 | 需兼容设计 |
| F14-06 | P2 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt:265` FileManagerTransferDetails | 按进度物化索引表，结束后多次扫描并在 any 内建集合 | 投影重复分配 | 低 | 否 |
| F14-07 | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/components/UpstreamModelPickerSheet.kt:84` UpstreamModelPickerSheet、344 filteredModels | 未启用只看选中时，勾选仍可使非空查询重算，行按位置 | 筛选依赖过宽 | 低 | 否 |
| F14-08 | P2 | `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:1263`、1352 calculateLayout | 列表节点布局缓存未命中时重复构造固定 Regex | 模式生命周期短 | 低 | 否 |

### 关键路径复核

- **F14-01**　`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfUiState.kt:119` 是 data class，122 的 isSearch、126–127 的 groups/allGroups、133 的 selectedGroupId 为普通值。Stable 与持久集合不会使旧对象跟随 copy 改变。409 按 groupOrderKey 重建 Pager，423–424 已用最新状态服务 collector，但 449、454、457、466、487、514、545、548 八处无键 remember 仍捕获初值或旧派生量。若先非编辑再进入编辑，首次计算可能永远取旧 false，1214 的摘要仍为空。另看 478 的回顶和 1087 的独立搜索网格。933–940 已局部修复同类问题，是直接反证及改造样例。需用保留同一组合实例的交互验证。
- **F14-02**　`apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:828` 的键包括长度、文字色、宽、类型、字型、末节点、children 及行字距。840–853 还传正文、primaryColor、多个字号和 localDensity。1176、1212、1232 实际使用内容、字号及强调色。907 从指令派生无障碍文本。若父级重建节点键或 children 同时变化，旧布局可能自然失效。应固定这些变量再换等长文字、改变字号或主色。上游 `apps/android/src/main/java/com/kiyori/ui/common/markdown/StreamMarkdownRenderer.kt:635` 判断 stableId，640 后更新节点，节点复用和绘制缓存要分别测。
- **F14-03**　`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:157` 的 spans 依赖视频与 fps，158 获取总时长，187 的键含 playheadMs 却未直接列出 fps、spans 和实际总长。每次该键改变且函数执行，188–197 枚举所有边、加入播放头、去重再排序，即使 201 关闭吸附也已构表。总边数 N、唯一时间 U 时建表约 O(N + U log U)，205 还线性选最近候选。1305 按 overlay.id 保活手势，1310 附近通过 latestOverlay 取数据，却直接回调 595 创建的 onLiveUpdate。需区分按手势冻结的起点与必须实时读的缩放及播放头；不宣称已发生错位。
- **F14-04**　`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:1264` 传入全部 orderedSlots。1301 外层 LazyColumn，1418 的 toolbar-card 一直包到题号区。1521 题型分组，1523 遍历，非题型分支也传整表。1685–1703 每六题分行，每题构造颜色组合、边框及 Surface。即使只显示第一屏，首次组合该槽时构造规模仍随 N 增长。编辑时能否跳过各子组取决于输入和编译器。
- **F14-05**　`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt:70` 先过滤 think 再 asReversed，141 的 index 跟随新消息整体平移。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:699` 查当前消息，728、735 构建索引与收藏筛选，970 把筛选后 index 拼入键。已有 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatRowsCache.kt:481` 区分相同时间戳的 occurrence。定位结果缺少原始序号时不能直接对当前过滤结果重新编号。保留 `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolExecutionInspectorDrawer.kt:561`、616 的 filterRevision，核对是否刻意重置分块。
- **F14-06 至 08**　`apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerTransferState.kt:8` 没有独立持久条目 ID，20 为结果 List。只追加期间 index 可保持，勿改协议。233 的 any 在结束分支，258–260 三次计数也仅结束时发生。模型页 97 已缓存 ID 集合，103–104 两次集合差只为计数。正则位于 calculateLayout 的有序和无序列表分支，未经布局重算不会重复创建。相同文件内修正布局键后再评估模式复用，以免把错误缓存命中当提速。

<a id="plan14"></a>

## 5. 分阶段打磨与重构方案

以下路径为各工单独占写域。测试同工单同包放到对应模块 `src/test/java` 下，列出拟新增类名，文件名与类名相同并加 .kt。微基准放入对应测试文件的独立方法。共同文件只由一个工单处理，其他专题若已占用，串行合并同一写域。每项可独立回退，均无持久数据回滚。

### Phase 1（低风险快赢）

| 工单与独占文件 | 实施与预期收益 | 所有者、回滚条件 |
| --- | --- | --- |
| A · F14-06 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt`，TransferProjectionTest | items(count = results.size)，按同一局部 results 快照取行，原键暂留。完成时一次 fold 产出统计和能否打开目录，any 内改直接比较。目标为零索引 List。 | FileManagerViewModel 及原传输任务保留事实。若 UNKNOWN、暂存残留、停止提示或可打开状态有差异，整项回退。 |
| B · F14-07 `apps/android/src/main/java/com/kiyori/feature/settings/components/UpstreamModelPickerSheet.kt`，ModelPickerProjectionTest | 以 models、query 和仅 selectedOnly 为真时传入的选集为过滤输入。差集数量用 count。确认 model.id 在单一来源唯一后才指定键，保留元数据记忆。 | 原模型配置及抽屉本地选择。重复 ID 未证实可区分时保留位置。跨来源勾选或提交结果变动即回退。 |

### Phase 2（核心治本）

| 工单与独占文件 | 实施顺序与接口草案 | 所有者、收益与回滚 |
| --- | --- | --- |
| C · F14-01 `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt`，ShelfProjectionTest | 对普通字段直接读新值。仅为 settledPage 保留以当前 Pager 为键的派生状态。抽纯函数 shelfProjection(uiState, settledPage)，返回分组 ID、是否独立搜索及编辑摘要。保留按 groupId 的网格状态和最新值 collector。 | BookshelfViewModel 继续处理 Intent。不在 UI 复制选中集合。分组、私密门禁、回顶、拖动或返回异常则回退该投影。 |
| D · F14-02、08 `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt`，MarkdownLayoutInputTest | 将布局依赖归并为正文或可靠修订、子节点、字号集合、密度及 fontScale、强调色、宽度、字型、行字距、末节点和类型等输入。优先按正确性逐项入键，避免仅用哈希。再将两枚固定 Regex 提为 private val。 | 仍由 StreamMarkdownRendererState 发布节点，布局仅缓存可销毁结果。文本、朗读或选区异常先撤缓存优化，保留完整失效判据。 |
| E · F14-03 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt`，TimelineSnapProjectionTest | staticTargets(spans, overlays, audio, texts, markers, totalMs) 排除播放头，包含 0 与总长。nearestSnap(targets, playheadMs, raw, excluded, zoom) 以二分向两侧找有效邻点，再比播放头。距离相同取较小时间，排除距 excluded 小于 5 ms 的所有点，保留阈值 55–220 ms。以 rememberUpdatedState 转发必须实时变化的回调。可见轨先改为单遍条件遍历。 | MediaStudioWorkspace 持有工程及 seekGeneration。只移动播放头时静态表重建目标为 0。吸附偏移、手势中断或提交次数改变则回退搜索和回调改动。 |
| F · F14-04 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt`，OutlineProjectionTest | outlineRows(orderedSlots, orderMode) 按现有顺序生成标题与六列行的投影。外层同一 LazyColumn 内拆 toolbar、header、row、empty 等低基数类型。行键用稳定题集范围、分组、行内原题 occurrenceId 序列，采用可保存且无歧义编码。各格仍按 occurrenceId 跳转，以真实题号重定锚点。 | QuestionBankWorkspace 保持顺序与进度。首屏仅组合可见行和预取邻域。保留整卡绘制、标题语义、六列间距；错题移除、重排或题组跳转异常回退整块。 |

### Phase 3（长尾清债）

G 对应 F14-05，独占 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt` 和拟新增同包 FloatingMessageKeyTest、LocatorEntryProjectionTest。先由现有聊天投影确认原序稳定性。在倒序与过滤之前按原序分配 timestamp 与 occurrence 组合，序列化为 Lazy 可保存键。定位搜索只使用可信来源索引或 owner 稳定 ID，缺失时不臆造。完整快照契约成立后才缓存筛选，分离 activeLocatorEntries 与 favoritesOnly、favoriteOverrides。保留当前会话窗口、自动跟随、队列和收藏回执。验证后旧项键变化目标为 0。若旧历史补页改变同戳序号、跨会话串行或滚动跳动，撤销该写域。

H 仅为未来守卫设计，独占拟新增 `ci/script/check_compose_render_contracts.py` 与 `ci/script/test_compose_render_contracts.py`，先只读生成变更提示，不碰构建配置和现有 CI。误报可撤回该检查。B09–B11 的写域不并入 A–H。清单内其余行只作基线，需证明动态重排或模板切换成本后再开单。

## 6. 兼容性、风险与红线核对表

| 边界 | 不变量与白名单 | 检查和撤销 |
| --- | --- | --- |
| 产品与工程 | 原生 Kotlin/Compose 与现有 Rust/JNI，版本 0.1.0 / 1，应用 com.kiyori，namespace com.ai.assistance.operit 和 com.ai.assistance.operit.terminal | 本方案无版本、平台、业务或依赖变更。越界差异直接退回。 |
| 状态和错误 | 共享 Browser Runtime、FileManagerSessionStore、文件偏好、聊天账本与发布代际、阅读、剪辑、题库及各设置 owner 不变 | 投影仅存派生结果，离场丢弃。UNKNOWN、权限、隐私范围及错误保留。不得补造 ID、重试或隐式降级。 |
| 隔离 | :reader 不反依赖 :app；:nightmare MainActivity、HarnessViewModel、执行器和命名空间不变；:webtoapp:shell 不注入宿主；libraries/terminal 只核父仓引用 | 新测试留在各自模块。发现跨进程引用即撤回。 |
| 协议与持久化 | `apps/android/src/compatibility/`、AIDL/JNI、native 协议、历史路由、.operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION、数据库格式、ObjectBox 版本与 UID 备份 | 兼容模型仅读。键只在组合使用，不迁移数据库、备份或工程 schema。 |
| 离线与证据 | Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、local.properties、AAR、work/ | 不改为联网，不删固定输入或恢复证据。新克隆缺失忽略项只能记验证前置条件。 |
| 文档 | 根 README.md、README.en.md、docs/TODO/history/、许可证原文 | 本轮不动。未来如需改 README，先列读者、理由、来源、排版验证、双语核对。 |

## 7. 防退化制度与自动化守卫设计

- 增量检查以文件、包含函数、接收者、归一化调用及同级序号定位。跳过注释、字符串、同名声明、转发内核，跟随导入别名和 LazyListScope/LazyGridScope 包装。解析位置参数、具名参数和尾随 Lambda。对动态 filter/sort/insert 数据流中无键、直接 index 或带 index 的键发审阅提示。限定静态槽、同构默认 null、显式版本重置和未具稳定源 ID 的白名单，各自记录依据及移除条件。
- 区分单个 item 内的无界 forEach/chunked 和固定菜单。异构混排缺类型只提示，禁止要求每项独占 contentType。编译报告按模块核对 restartable、skippable、参数稳定性和 memoized lambdas。禁止通过声明所有 List 稳定或包装可变载荷骗过检查。
- 对无键 remember 包裹 derivedStateOf 并引用普通函数参数、长度单独代理正文、指针协程只按 id 保活却捕获可替换回调，建立正反例对。rememberUpdatedState、明确手势冻结值、Snapshot 委托和事件内计算允许豁免。静态规则先提示，真正阻断依赖下列确定性契约失败。
- JVM 微基准与单测分开记录。用固定种子与同批输入对照旧实现和新实现，先比输出、锚点和调用次数。每组建议 3 个独立 JVM，各预热 10 轮、采样 30 轮，交错顺序，消费结果校验和，报告中位数、P95、每操作分配字节及环境。可用支持线程分配统计的 JVM 读取计数，不支持时留空。避免用单次耗时卡 CI。JVM 只能验证算法和对象构造成本，Android 排版、实际跳过和可见项数量须单独取证。

<a id="verify14"></a>

## 8. 后续实测与 `verification_pending` 清单

以下均为未来开发环境建议，未执行。A–H 对应的拟新增测试需先落地。命令从产品仓库根执行。阅读任务接线见 `libraries/reader/app/build.gradle.kts:145`。先在相同提交、设备、字体、页面数据和热状态留基线。真机采集使用脱敏夹具，不记录正文、凭据或路径。

| 编号 | 状态 | 建议命令与靶点 | 验收判据 |
| --- | --- | --- | --- |
| V14-01 | verification_pending | 在临时验证分支按模块配置 Compose Compiler 的 reportsDestination 与 metricsDestination，再运行 `.\gradlew.bat :app:compileDebugKotlin :reader:compileDebugKotlin --rerun-tasks` | 归档 ChatArea、UnifiedMarkdownCanvas、BookshelfScreen、StudioTimelineView 的参数与跳过报告。核实 Strong Skipping、Lambda 缓存和豁免，不能用静态计数替代。 |
| V14-02 | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests "io.legado.app.ui.main.bookshelf.ShelfProjectionTest"`，同一组合中空组到加载、等数换序、搜索切换、编辑勾选 | 当前组、菜单、计数、独立网格回顶与 owner 同步。私密组、拖动和退出不回退。 |
| V14-03 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.ui.common.markdown.MarkdownLayoutInputTest"`，1/100/1000 个列表节点，固定正则与逐次构造对照 | 有序及无序前缀、空白和非匹配输出完全相同。同 stableId、等长替换、同宽字体缩放或主题变更时实际布局和语义同步。 |
| V14-04 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.toolbox.screens.ffmpegtoolbox.studio.ui.TimelineSnapProjectionTest"`，10/1000/10000 边，连续 600 个播放头位置 | 线性参考与新搜索逐点相等，覆盖平距、4/5 ms 排除边界、关闭、变速、总长、fps。预热建表后仅移动播放头新增静态排序 0 次。 |
| V14-05 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.toolbox.screens.questionbank.ui.OutlineProjectionTest"`，0/1/6/7/6000 题，混合题型 | 展平后顺序与 occurrenceId 一致，无丢题重题。设备首屏仅挂载视口和预取所需行，错题删除与跳题正确。 |
| V14-06 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.floating.ui.fullscreen.components.FloatingMessageKeyTest" --tests "com.kiyori.feature.chat.components.LocatorEntryProjectionTest"`，100/10000 消息 | 同戳、隐藏、倒序头插、收藏切换、搜索结果换代和补页时唯一且可保存。无法保证来源身份的集合保持待审。 |
| V14-07 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.files.components.TransferProjectionTest" --tests "com.kiyori.feature.settings.components.ModelPickerProjectionTest"`，100/10000 传输项和模型 | 结束统计、暂存残留、UNKNOWN、停止提示一致，索引列表分配为 0。未开启仅选中时单次勾选不应重筛全部模型。 |
| V14-08 | verification_pending | H 完成后 `.venv\Scripts\python.exe -B ci/script/test_compose_render_contracts.py` | 对动态序号、静态槽、位置键、网格 span、同名函数、包装、含注释的多行调用与空键捕获逐例比较预期，复核误报再接 CI。 |
| V14-09 | verification_pending | 真机每组动作建议 10 次。主进程 `adb shell dumpsys gfxinfo com.kiyori reset`，回放后 `adb shell dumpsys gfxinfo com.kiyori framestats`。另用 `adb shell perfetto -o /data/misc/perfetto-traces/compose14.pftrace -t 20s sched freq gfx view wm am` 分进程对照，配合 Layout Inspector 和分配采样 | 分开记录主进程、:reader。复测流式 Markdown、悬浮消息、文件、页签隐私切换、书架、翻页、时间轴、题号和设置。对照 P50/P95 帧时、慢帧、重组/跳过与分配。无旧内容、无重复键、无误触、无额外提交，关键路径无可重复退化，收益超出同版噪声后才报告。 |

### 可核验源码摘录

#### F14-01 · BookshelfScreen 的 currentTabGroupId

`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:449-452`

```kotlin
    val currentTabGroupId by remember {
        derivedStateOf {
            uiState.groups.getOrNull(pagerState.settledPage)?.groupId ?: BookGroup.IdAll
        }
```

闭包同时使用分组快照和 Pager。保持同一组合，先加载空组再以相同数量重排，检查当前组是否取自最新顺序和当前页。

#### F14-01 · editStickySummary

`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:548-552`

```kotlin
    val editStickySummary by remember {
        derivedStateOf {
            if (uiState.isEditMode) {
                BookshelfEditStickySummary(
                    selectedCount = uiState.selectedBookUrls.size,
```

编辑开关和勾选数都来自闭包中的普通对象。V14-02 应保留组合实例跨越非编辑到编辑的切换，重建页面会掩盖旧引用。

#### F14-02 · UnifiedCanvasRenderer 的 contentKey

`apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:825-830`

```kotlin
        val contentKey = node.content.length

        // 计算布局和绘制指令（用于稳定高度/宽度）
        val layoutResult = remember(
            contentKey,
            textColor,
```

等长替换保留此键。V14-03 需同时固定节点身份、子项和其余键，核对重绘内容与无障碍文本，单看长度不能推断所有替换都会误命中。

#### F14-02 · calculateLayout 的样式入参

`apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:840-845`

```kotlin
            calculateLayout(
                node = node,
                textColor = textColor,
                primaryColor = primaryColor,
                bodyMediumSize = bodyMediumSize,
                headlineLargeSize = headlineLargeSize,
```

调用还消费强调色和字号。保持正文色和宽度不动，分别改变强调色及标题字号，确认对应绘制指令更新。

#### F14-03 · StudioTimelineView 的 snapTargetsMs

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:187-191`

```kotlin
    val snapTargetsMs = remember(project.videoClips, project.overlayClips, project.audioClips, project.textOverlays, project.markers, playheadMs) {
        buildList {
            add(0L)
            add(playheadMs)
            add(actualTotalMs)
```

播放头是缓存键也是候选点。V14-04 需要验证播放头移动时仍可吸附到新位置，同时工程静态边界无需重新排序。

#### F14-03 · snapTargetsMs 去重与排序

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:194-197`

```kotlin
            project.audioClips.forEach { add(it.timelineStartMs); add(it.timelineEndMs) }
            project.textOverlays.forEach { add(it.timelineStartMs); add(it.timelineEndMs) }
            project.markers.forEach { add(it.positionMs) }
        }.distinct().sorted()
```

多轨候选共同参与去重与排序。仅在这段组合实际执行且键失效时发生，不能据此报告每帧耗时。

#### F14-04 · OutlineSlotGroupSection

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:1684-1687`

```kotlin
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            slots.chunked(6).forEach { rowSlots ->
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    rowSlots.forEach { slot ->
```

外层卡片进入组合后，组内普通 Column 逐行逐题展开。V14-05 用六题、七题和长题组核对行顺序、末行补位及实际挂载数。

#### F14-05 · MessageDisplay 的 displayMessages

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt:139-142`

```kotlin
            itemsIndexed(
                items = displayMessages,
                key = { index, message -> "${index}_${message.timestamp}" }
            ) { _, message ->
```

倒序头部新增一条可见消息会平移其余展示位置。V14-06 同时验证旧行身份保持和同时间戳消息可区分。

#### F14-05 · ChatMessageLocatorDialog 的 filteredEntries

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:968-971`

```kotlin
                        itemsIndexed(
                            items = filteredEntries,
                            key = { index, entry -> "${index}_${entry.preview.timestamp}_${entry.index}" },
                        ) { _, entry ->
```

即使来源序号未变，过滤位置仍参与键。切换收藏筛选时检查同一来源的保留项，并独立验证补页后来源序号是否稳定。

#### F14-06 · FileManagerTransferDetails 的结果索引

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt:264-266`

```kotlin
                LazyColumn(Modifier.fillMaxWidth().weight(1f, fill = false), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    items(state.results.indices.toList(), key = { index -> "$index:${state.results[index].name}" }) { index ->
                        val item = state.results[index]
```

列表内容重建时先物化完整索引集合。V14-07 按追加过程核对分配和行身份，结束统计应另测。

#### F14-06 · FileManagerTransferDetails 的结束统计

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt:258-261`

```kotlin
                    val completed = state.results.count { it.outcome == FileManagerTransferOutcome.COMPLETED && it.stagingPath == null }
                    val skipped = state.results.count { it.outcome == FileManagerTransferOutcome.SKIPPED && it.stagingPath == null }
                    val notStarted = state.results.count { it.outcome == FileManagerTransferOutcome.NOT_STARTED }
                    val attention = state.results.size - completed - skipped - notStarted
```

三个计数在结束分支分别扫描。合并统计时必须保留暂存路径对完成和跳过的限制，未知结果仍需检查。

#### F14-07 · UpstreamModelPickerSheet 的 filteredModels

`apps/android/src/main/java/com/kiyori/feature/settings/components/UpstreamModelPickerSheet.kt:83-86`

```kotlin
    val filteredModels =
        remember(searchQuery, models, selectedOnly, selectedModels) {
            val normalizedQuery = searchQuery.trim()
            val candidates = if (selectedOnly) models.filter { it.id in selectedModels } else models
```

关闭仅选中时，候选集合不依赖勾选结果，但勾选集合仍是键。V14-07 保持非空查询并改变选择，核对重筛次数和当前行勾选状态。

#### F14-08 · calculateLayout 的 ORDERED_LIST

`apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:1261-1264`

```kotlin
        MarkdownProcessorType.ORDERED_LIST -> {
            val itemContent = content.trimAll()
            val numberMatch = Regex("""^(\d+)\.\s*""").find(itemContent)
            val numberStr = numberMatch?.groupValues?.getOrNull(1) ?: ""
```

有序列表在执行布局时创建固定模式。V14-03 需保持数字捕获组、点号和后续可选空白的匹配语义。

#### F14-08 · calculateLayout 的 UNORDERED_LIST

`apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:1350-1352`

```kotlin
        MarkdownProcessorType.UNORDERED_LIST -> {
            val itemContent = content.trimAll()
            val markerMatch = Regex("""^[-*+]\s+""").find(itemContent)
```

无序标记后要求至少一个空白。复用模式时同时覆盖三个标记和无空白的反例，命中已有布局缓存时不计构造成本。
