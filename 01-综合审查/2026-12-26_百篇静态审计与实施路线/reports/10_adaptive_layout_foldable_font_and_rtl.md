---
id: "10"
wave: 2
title: "大屏/平板/折叠屏/横屏、280dp 窄屏、2.0× 大字号与 RTL 布局审计"
category: "UI 规范盲区、Design Token、现代 Android 交互体验"
scope: ["apps/android/src/main", "apps/android/src/compatibility", "apps/android/src/test", "libraries/reader/app/src/main", "libraries/nightmare", "libraries/webtoapp"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-d-dsh-ui-gaps"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 8
  p2: 2
verification_pending_items: 10
---

# 10 大屏/平板/折叠屏/横屏、280dp 窄屏、2.0× 大字号与 RTL 布局审计

## 1. 审计目标、范围、前置基线与扫描方法

优先验证四个问题。动作能否完整分配空间，最末内容能否滚达，物理左右与业务身份是否一致，折痕能否切断关键命中区。只重排已有控件，保持已有操作、参数、数据与系统返回顺序。本次 completed 仅代表静态报告交付。目录为 F 盘双仓，产品 main 工作树干净，报告库同名分支另有本轮交接目录。除标明“报告库”的路径，其余相对产品仓。只用 PowerShell、Git 只读状态及 rg，未构建、运行测试、Lint、脚本、设备或网络操作。

- 先读双方 `AGENTS.md` 和产品 `CONTEXT.md`，按 `docs/doc-src/decisions/0003_ui_design_source_hierarchy.md:15` 追至 `docs/doc-src/decisions/0010_dsh_go_visual_and_interaction_standard.md:20` 的 48dp、IME、大字和窄屏要求。依 `docs/doc-src/architecture/material_design_system.md:68` 保留用户与系统字号，按同文件第 92、111、154 行核查宽度、滚动与分列。另核对文件、文档、浏览器、工具工作台契约。
- 报告库 `03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:3`、`10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md:3` 基于旧提交 `68fc7760`。结合 `work/20261226-wave0-ui-audit/plan.md:175`、`work/20261226-blueprint-d-ui-gaps/blueprint.md:50`、同图第 89、95、102、108 行，排除主底栏、玻璃预览、输入采样、文件菜单样式、翻译条、附件、批注按钮、Office 导航箭头及剪辑导出双列。下文看队列态、物理窗格、段落命令、练习状态、引擎浮层与时间轴本体。旧批次数量不进入本轮分母。
- `apps/android/src/main/AndroidManifest.xml:111` 的 resizeableActivity 和第 113 行 supportsRtl 均为 true。`apps/android/src/main/res/xml/locales_config.xml:3` 起列 zh、en、ko、es、ms、id、pt-BR。RTL 为注入方向及系统强制镜像检验，不推断已有 RTL 译本。
- 逐目录以 `rg --files -g '*.kt'` 计文件，`rg --count-matches -g '*.kt'` 计非零文件及匹配次数。按调用处、父级槽位、权重、余量、滚动容器、回调沿链复核。数值以各容器可用 dp 为条件，忽略正负一个物理像素左右的取整差异。sp 只作排查入口，2.0× 作为系统配置输入。具体字宽、行高由平台字体缩放曲线、字形、应用字号和密度共同决定。

## 2. 现状量化画像与热点分布

表格数对均为“文件数/匹配次数”。D 为单实参数字 dp 的 `.width/height/size/requiredWidth/requiredHeight/requiredSize`，L 为 `maxLines = 1`，S 为数字字面量 `.sp`，A 为 `KiyoriAlertDialog(`、`AlertDialog(`、`Dialog(` 三种独立名称。B 为 `horizontalScroll/verticalScroll/LazyColumn/LazyRow/FlowRow/BoxWithConstraints` 后直接接左括号，R 为 `LocalLayoutDirection`、`LayoutDirection.Rtl/Ltr`、`absolutePadding/absoluteOffset`。均区分大小写，D 允许括号内两端空白，L 允许赋值号两端空白，数字允许小数。包含注释、声明或导入，漏掉别名、符号尺寸、其他包装和跨行写法。B 与 R 不代表保护率。

| 模块及实际目录 | kt | D | L | S | A | B | R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| :app 主源 apps/android/src/main | 2433 | 487/4471 | 308/1081 | 39/138 | 229/471 | 429/1121 | 15/38 |
| :app apps/android/src/compatibility | 215 | 5/100 | 4/9 | 0/0 | 4/14 | 6/18 | 0/0 |
| :reader libraries/reader/app/src/main | 1961 | 185/759 | 93/191 | 14/45 | 5/5 | 178/278 | 10/23 |
| :nightmare libraries/nightmare/src/main | 16 | 3/33 | 2/7 | 0/0 | 1/4 | 2/4 | 0/0 |
| :nightmare libraries/nightmare/upstream/app/src/main | 216 | 28/218 | 11/32 | 11/46 | 25/43 | 29/76 | 1/3 |
| :nightmare libraries/nightmare/foxlet/foxlet/src/main/kotlin | 19 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| :webtoapp libraries/webtoapp/src/main | 32 | 4/110 | 4/29 | 0/0 | 2/5 | 3/10 | 0/0 |
| :webtoapp libraries/webtoapp/upstream/app/src/main | 843 | 118/1894 | 72/206 | 20/111 | 18/23 | 99/255 | 5/20 |
| 壳输入 libraries/webtoapp/upstream/shell/src/main/java-overrides | 5 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| 壳输入 libraries/webtoapp/upstream/app/src/godot/java | 1 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |

上游为候选输入，不能推导打入 APK 的控件数。`libraries/nightmare/build.gradle.kts:54`、`libraries/webtoapp/build.gradle.kts:34` 有生成目录，`libraries/webtoapp/shell/build.gradle.kts:98` 和第 478–484 行另有模板、生成源和共享 kernel。上表只列实际静态目录，未复刻生成过程。非 Compose 的 Java/View/XML 布局、未展开 terminal、其他库不在指标内。

下表为主源 apps/android/src/main/java/com/kiyori/feature 根下六个互斥目录，不与上表相加。

| 业务目录 | kt | D | L | S | A | B | R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| chat | 240 | 85/951 | 62/263 | 10/26 | 35/60 | 70/163 | 2/6 |
| files | 67 | 16/88 | 14/41 | 1/1 | 19/45 | 25/57 | 2/3 |
| documents | 97 | 25/192 | 14/41 | 2/3 | 18/43 | 25/70 | 4/7 |
| toolbox/screens/ffmpegtoolbox/studio | 16 | 6/174 | 4/26 | 0/0 | 0/0 | 6/43 | 0/0 |
| toolbox/screens/questionbank | 18 | 6/141 | 7/46 | 0/0 | 5/10 | 6/38 | 0/0 |
| browser | 54 | 36/245 | 29/94 | 2/3 | 12/23 | 32/78 | 0/0 |
| 合计 | 492 | 174/1791 | 130/511 | 15/33 | 89/181 | 164/449 | 8/16 |

1. D 排名前四的文件分别有 55、54、48、47 处。定位入口依次为 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:556` 的 DocumentOfficeToolsDrawer、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioInspectorPanels.kt:172` 的 StudioBottomDock、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:113` 的 QuestionBankLibraryTab、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:220` 的 HistoryDrawerModeSwitcher。计数按文件，非单函数。L 最多的是 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:125` 所在文件，15 处。S 最多的是 `apps/android/src/main/java/com/kiyori/feature/chat/components/part/FontTagRenderer.kt:78` 的 parseFontSize 所在文件，7 处属于字号映射，不能直接记为截字。
2. A 命中且同文件不见 `verticalScroll(`、`LazyColumn(`、`LazyVerticalGrid(` 的候选为 22/89 个文件，依表顺序 13、3、3、0、0、3。反例一，`apps/android/src/main/java/com/kiyori/feature/chat/components/config/TokenInfoDialog.kt:24` 是无滚动的长正文，但主源 kt 仅搜到定义，暂不定级。反例二，题库该筛查为零，练习正文的滚动却无法帮助另一窗口的设置弹窗。反例三，`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerStorageManagement.kt:143` 的 FileManagerStorageSortDialog 已在正文做有界滚动。
3. 跨上表目录追加 `rg -U` 查 `padding`、`absolutePadding`、`PaddingValues` 左括号后不跨嵌套括号的 150 字符内具名 left/right 赋值。共 2 文件 3 处，全为 absolutePadding，普通 padding 与 PaddingValues 均 0。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextCanvas.kt:480` 的 DocumentReadingCanvas 从 novelStyle.left/right 派生第 482 行物理页边。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/PullDownSheet.kt:253`、同文件第 293 行由第 319、344 行 sheetInsets 取窗口两侧 inset。保留两类物理边，不做机械替换。方向问题还会出现在默认 Row 顺序、offset 与 Canvas 的混用中。

## 3. 制度性与根因诊断

- **只测了单件或单行。** `apps/android/src/test/java/com/kiyori/feature/chat/AiHeaderAndComposerRefactorTest.kt:175` 的阈值测试与第 207 行的主按钮状态覆盖了局部行为，仍需把完整操作组、模型前后缀和窗口一起测。文件、题库、文档的触区下限也必须在父级分配后成立。子项 heightIn 无法保证横向空间。
- **滚动归属与实际视口分离。** `apps/android/src/main/java/com/kiyori/ui/components/KiyoriAlertDialog.kt:83` 的 KiyoriAlertDialog 直接透传 text，第 161、210、261 行有界滚动只属于相应封装。浮层、Pager 页内行、时间轴工具条也各有自己的父约束。统一给外层加滚动可能破坏内部惰性列表或手势。
- **逻辑布局与物理坐标缺少共同约束。** `apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt:412` 的 rememberSeparatingVerticalFoldBoundsPx 从 WindowInfoTracker 获取分离型竖折痕，第 238 行结合 RTL 限宽。产品 apps/android/src 的 kt 中直接命中 FoldingFeature 或 WindowInfoTracker 的仅此文件。这里已有抽屉级保护，不能外推到全部内容，也不能直接把窗口坐标套进子容器。分屏、横向折痕、相对位移及左栏身份要独立验证。
- **验收粒度不同。** `docs/TODO/media_studio_refinement/index.md:76` 的 F29 记录源码实现，第 116 行仍留 360dp 等设备验收。下面补 280dp、局部短高、非居中折痕和非中心刻度，保留历史原义。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F10-01` | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:803` AgentChatInputSection | 280dp 排队态的模型胶囊无法同时容下固定装饰与名称 | 先分配操作组 | 中 | 否 |
| `F10-02` | P1 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:80` FileManagerDualPane | RTL 时首项在右，语义仍称左栏，同步提示与视觉位置可能相反 | 物理身份混用逻辑顺序 | 中 | 需兼容设计 |
| `F10-03` | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:739` DocumentOfficeToolsDrawer | 段落六命令在窄屏分配不足，尾端增加缩进最易受压 | 纵向滚动不解决横向排布 | 低 | 否 |
| `F10-04` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1016` PracticeBottomActionBar | 错题非提交态五项缺少独立 48dp 宽度，已藏、翻题单行承压 | 分支插槽未参与预算 | 中 | 否 |
| `F10-05` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1266` PracticeComfortDialog | 横屏大字号下，滑动设置与勘误入口可能落在正文可见区外 | 独立弹窗无滚动正文 | 低 | 否 |
| `F10-06` | P1 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt:1095` SearchEnginePanel | 搜索引擎三列单行，短高或软键盘下末排缺少滚达路径 | 覆盖层不继承历史区避让 | 中 | 否 |
| `F10-07` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:480` StudioTimelineView | RTL 条件下片段、针与刻度、拖动的方向可能不一致 | 相对偏移与物理 x 混用 | 高 | 需兼容设计 |
| `F10-08` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:564` MediaStudioScreen | 横屏宽分支剩余高度小，工具条可能挤尽轨道视口 | 等比切高缺少内容下限 | 中 | 否 |
| `F10-09` | P2 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerFittedText.kt:22` FileManagerFittedText | 窄栏长时间、大小、只读元数据的实际字宽与缩后可读性未闭环 | 单次比例推算 | 中 | 需兼容设计 |
| `F10-10` | P2 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:103` FileManagerDualPane、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:569` MediaStudioScreen | 展开窗口按整块区域平分或按比例分配，未显式排除中间分离带 | 缺少局部可用区域输入 | 高 | 需兼容设计 |

无直接紧急阻断证据。P1 指可具体复核并应优先治理的交互风险，P2 含依赖材料、姿态或设备的质量项。下述均未宣称设备已裁切、误操作或数据受损。

### 4.1 先算可用空间

- **F10-01**　`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:493` 有草稿或附件且处理中会进入 showQueueAction，第 734 行接 KiyoriComposerSurface。`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:242` 两分支外边距每侧 12，第 295 行再取第 137 行的内边距 12。父宽 280 时内容至多 232。Agent 第 920–956 行右组为 44 + 44 + 48 + 48 + 3×2 = 190，停止默认值见 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:592`、第 695 行，主按钮见第 769 行。扣组间距 4 后只剩 38。第 837–912 行模型内边距 20、图标 14、间距 6 与 3、箭头 16，合计 59，即使圆点分支也要 51。名称已有省略，但无正的首选余量，实际将由 Compose 压缩子项。共享组件文件第 166 行 resolveKiyoriComposerMaxLines 在 2× 有键盘时降到 2、无键盘时 3，仅保护编辑区。`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:409` 以 Spacer 起行，不套用 Agent 结论。
- **F10-03**　`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:598` 仅就绪且不忙的 DOCX 编辑态允许执行。第 674–683 行 HorizontalPager 内部纵滚并留两侧各 14，START 页第 726、740、744–755 行段落行再各 8。280 下剩 236，六个 44 最少 264，原规格缺 28，按六个 48 缺 52。若前五个均拿足 44，末项至多 16。SpaceEvenly 只分剩余空间。第 168 行的编辑条横滚不属于该行。第 763–784 行同卡的行距文字与三个选项也应参加实测。
- **F10-04**　`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:401` 错题来源或当前题标错提供 onRemoveWrong，第 999–1008 行按模式、作答与草稿决定 showSubmit。第 1083 行只在非提交时增加 48dp 删除槽。280 减两侧 24、四个间隔 32、删除 48，剩 176 分给四个权重 1、1、1、1.05 的按钮，约 43.46、43.46、43.46、45.63。满足五个 48 的父宽至少 296。第 1065–1077 行已藏图标与空隙占 18，再扣内边距 12，仅余约 13.46 给单行文本。提交态没有删除，不能叠加两个互斥条件。

### 4.2 核对滚动所有者与横屏高度

- **F10-05**　`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:321` 的 Tune 打开第 450 行弹窗，正文第 1270 行普通 Column，四档字号、三档延时、开关和条件勘误按钮顺排，第 1340 行另设确认。可编辑分支五组之间四个 14dp 空隙，若仅两组选项、开关行和编辑各保留 48，已需 248dp，尚未计标题、说明、分隔线和确认。这是目标尺寸下的压力样例。第 598 行 verticalScroll 只作用于 PracticeQuestionPage。
- **F10-06**　`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt:828` 的 WebSessionBrowserScreen 传 hostState 面板状态。`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt:740` 申请焦点并请求 IME，第 764 行只处理上方与水平安全区，第 832 行切面板。第 937–940 行带滚动和 IME 避让的历史列表与第 999–1029 行的面板是分离层。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionSearchEngine.kt:13` 至第 61 行有九个枚举项。宽 280 时扣浮层和内容各 20、两道间隔 14，每卡约 75.33。第 1137–1163 行再扣 16、6、19，只余约 34.33 给名称。三排加标题的三个间隔与竖边距、最小卡高合计 18 + 21 + 144 = 183dp，另需标题实际行高。header 下若只剩 160dp，则不可能同时保留全部标称高度。第 446 行结果页快捷条已有横滚，不解决选引擎浮层。实际 IME 遮挡依赖宿主窗口与键盘。
- **F10-08**　`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:563` 的 H 指顶部、底部界面分配后 BoxWithConstraints 的高度。非全屏、宽至少 680 且宽大于高时，上部 0.56，传输条第 622、1023 行固定 48 且可横滚，时间轴第 635 行权重 0.44。故轨道可滚区至多为 max(0, 0.44×(H−48)−48)。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:244` 的工具行至少 48，第 348–355 行权重区才有纵滚。H=150 时标称轴高 44.88，连工具行都不足。H=240 时可滚区至多 36.48，标尺 26 和间隔 6 后几乎看不到 64 高的 V1，第 360、430 行可查。后者能否滚到操作位需实测。窄分支第 730 行权重 0.54，不能共用相同阈值。宽屏第 604 行检查器独自 imePadding，不能替时间轴保留高度。

### 4.3 区分逻辑方向、几何方向与折痕

- **F10-02**　`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:85` 首个子项绑定 LEFT，第 103–104 行与第 129–130 行为等权 Start/End 安全区，RTL 时 Row 首项在物理右侧。第 181 行 FileManagerPaneColumn 仍以枚举定“左栏”。`apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:1142` 的 FileManagerContent 将 contextMenuPane 转为 sourceIsLeft，`apps/android/src/main/java/com/kiyori/feature/files/components/FileContextMenu.kt:229` 的 FileContextMenu 显示来源，`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:407` 的 FileManagerBottomBar 还生成左右同步描述并于第 553 行使用。风险是提示与位置相反，未发现据此改写了传输目标。保持物理窗格 identity 可一并修正各投影。
- **F10-07**　`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:237` 的 timeToScreenXPx 随时间向右增大。第 447–480 行 Box 中片段通过逻辑 offset 放置，第 818–825 行播放头同样相对偏移。第 1019–1043 行 VirtualizedTimelineRuler 以物理 offset.x 反算点击，以 Canvas 的 x 绘制刻度，第 1195 行把物理拖动增量转成源时间。以轨道局部宽 400px、片段宽 60px、起点 x=80px 为例，默认 Start 锚点在 RTL 时片段物理左边约 400−60−80=260px，标尺仍在 80px。居中的播放头可能掩盖差异。需用偏离中心的标记、左右把手和不同速度验证。
- **F10-09**　`apps/android/src/main/java/com/kiyori/feature/files/components/FileListItem.kt:213` 的 FileListItem 使用 0.8–1.3 的倍率。双栏宽 280，每栏最多 140，扣第 392、431、461 行两层横边共 24、间隔 6、图标 30×倍率，标准档最多约 80，1.3 档约 71，未扣分隔或切口。第 492 行合并时间、大小和只读。`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerFittedText.kt:19` 先实测自然宽度，继而按可用像素减一与自然宽的比值夹到 0.01–1 再乘字号，没有二次测量。小数取整和非线性换算下仍需检查最终字形。`docs/doc-src/architecture/kiyori_file_manager.md:346` 明确单行完整与属性详情，不能擅自隐藏字段或改为双行。
- **F10-10**　`docs/doc-src/architecture/kiyori_file_manager.md:549` 要求始终并排，不能按窗口撤掉一栏。若整宽 840、分离带 x=300–312，几何中线约 420，不穿过该带，左栏内部会横跨带。宽屏剪辑开检查器时预览边界约 840×0.56=470.4，也不重合。水平铰链则可能穿过传输条。只有发生窗口横跨且系统未预分区时才成立。侧抽屉已有方向测试 `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDrawerUnificationTest.kt:178` 的 foldLimitAndVelocityDismissSupportBothLtrAndRtl，不能据此断言业务区已覆盖。

## 5. 分阶段打磨与重构方案

以下均为将来独立 PR。每个生产文件只属于一单。每单独占同编号测试，目录 `apps/android/src/test/java/com/kiyori/ui/components/` 下新增 `Adaptive10A[n]Test.kt`，将 [n] 替换为下表个位数字。共用测试宿主、回调接口和未列出的源码只读。涉及施工图 D 的文件按图先行再基于其结果改同一文件，尤其 D01-02 与 T02-02，跨专题也按路径串行。现有用例变更只允许补强。

| 阶段及单号 | 唯一生产写集 | 接口、动作与收益 | 状态归属与独立撤回 |
| --- | --- | --- | --- |
| Phase 1 低风险快赢 A1，03 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` | 在 START 页按实际宽度为六个命令计算 `columns(widthPx, minSlotPx)`，不够则顺序分行，命令外槽至少 48，同行行距控件按标签测量换行，沿用页内纵滚，避免与 Pager 抢横滑 | DocumentWorkspace 与原 editable 条件不动，回退局部排版，保留原 .uno 命令与焦点 |
| Phase 1 A2，04、05 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt` | `practiceRows(visibleIds, measuredWidths, widthPx)` 先按真实分支取动作，再按顺序分行。高不足时让次操作组独立横滚并保留主操作，避免正文归零。设置正文用有界滚动 Column，选项不足换行，完成独立固定 | QuestionBankWorkspace 持作答和偏好，原草稿与计时不重建。按单撤回，不改模式、测试保密、提交与移错题互斥 |
| Phase 1 A3，06 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt` | 只给 SearchEnginePanel 增加有界视口与单一滚动正文，扣已测 header 和未消费的底部遮挡。按图标加实测文字计算 1–3 列，宽屏按内容上限居中，九项顺序不变 | hostState 及原 WebSession 持有草稿、当前引擎与选择回调。退回面板布局，不触及搜索历史或 URL |
| Phase 2 核心治本 A4，01 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt` | `composerRows(remainingPx, actionWidths, modelMinPx)` 在队列态预留四个独立 48 槽、前后缀和可识别名称，不足时模型独占一行，有限短高让次组滚动，停止、发送始终保留。保留原输入行数策略 | 用原 ViewModel 的消息、附件、会话 ID 和停止、续发回调，退回行分配，无第二发送状态 |
| Phase 2 A5，10 基础 | 新增 `apps/android/src/main/java/com/kiyori/ui/components/KiyoriWindowRegions.kt`，迁接 `apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt` | 提取原窗口观测到同一 Activity 生命周期，保留原折痕查询接口和测试。纯函数 `localRegions(boundsInWindowPx, separatingRectsPx, consumedInsetsPx)` 做相交、平移、扣除未消费遮挡，输出物理可用矩形与分离线，支持零宽分离线，不能把分离线当空矩形滤掉 | 只投影临时几何，同一窗口共享一份流，不缓存业务。A6、A7 撤回后再撤 A5，恢复现有抽屉观测 |
| Phase 2 A6，02、10 文件 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt` | 消费 A5，用物理 x 放置两个等宽子项，物理外边只扣一次，内部继续用原方向。竖分离带两侧等取较小可用宽，左右内容不越带。横带取可容纳两栏的共同连续高度，保留两个列表及其滚动键。系统已分区时仅处理交集 | FileManagerSessionStore、FileManagerViewModel 保留 LEFT/RIGHT、历史和选择。撤回布局函数，禁止交换数据纠正视觉 |
| Phase 2 A7，07、08、10 剪辑 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt` | 消费 A5。按工具条实高和最小可操作轨道高度先分配，再按权重分余量。宽度以连续区域为准，无法并排时沿已有检查器抽屉路径，短高先压预览，仍不足给预览与控制区有界外层滚动，内轨保留有限高度。时间轴可交互区约定物理向右增时，统一 `timeToX / xToTime / dxToDelta`，轨头与片段用绝对放置，文字保留系统方向 | MediaStudioWorkspace 独占选择、修剪、撤销、播放头和导出，保留现有全屏和手势事务。撤回视口与映射适配，渲染计划不变 |
| Phase 3 长尾清债 A8，09 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileListItem.kt`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerFittedText.kt` | 在 A6 稳定后压缩非必要留白，用最终 TextStyle 复测字号，按宽度、文本、字体与密度缓存有界搜索的最大可容纳值。先校验常规档与极端档的最终可读性，保留完整单行和属性入口，若仍不可兼得记录样本提请契约裁决 | FileManagerPreferences 与窗格状态保持原值，退回原测量函数，无持久化变化 |

## 6. 兼容性、风险与红线核对表

| 边界 | 冻结项与检查 |
| --- | --- |
| 身份与技术栈 | 原生 Android Kotlin/Compose 与现有 Rust/JNI，自有应用与辅助 APK 维持 0.1.0 / 1。保护 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/`、Java/AIDL、JNI、native 协议、历史路由、`.operit/config.json` 与 `BuildConfig.OPERIT_MARKET_COMPAT_VERSION`。 |
| 状态与交互 | 按 `CONTEXT.md:61`、第 68、73、74、146–147 行核对。Shell 保留来源与 Back，StandardBrowserSessionTools.getSharedInstance 复用真实 WebView。不复制会话、引擎、剪辑、文档、题库或文件偏好。失效、忙态、未知结果均显式保留，重排不触发业务动作。 |
| 隔离与持久性 | :reader 不依赖 :app，:nightmare 保留 MainActivity、HarnessViewModel、原执行器与命名空间，:webtoapp:shell 独立。libraries/terminal 只看父仓引用。无数据库、偏好、备份、工作区格式迁移，无 ObjectBox 升级或 UID 备份清理。 |
| 受保护输入和文档 | Office、Ubuntu、FFmpeg、ONNX、Mihomo 离线能力及第三方许可保持。保留 `apps/android/libs/office-runtime-arm64`、AAR、`local.properties`、`work/` 恢复证据与 `docs/TODO/history/`。忽略输入在新克隆缺失不报缺陷。根双语 README 不动，如另议须先列目标读者、变更理由、权威来源、排版验证、双语核对。 |
| 放行与回滚 | 配置切换丢草稿、滚动身份漂移、命令参数变化、重复触发或已有设备项失败即阻止合并。按第 5 章单独撤回该 UI 差异，依赖逆序，不回滚用户数据，不加静默替代。 |

## 7. 防退化制度与自动化守卫设计

1. A1–A4 用纯函数表驱动验证可见 ID 恰好一次、首末槽宽度守恒、组间无交叠、余量非负。宽度取 279/280/281、295/296/297、331/332/333 和内容实际临界点 ±1px，含非整数密度和单侧安全区。A5–A7 额外测父区域非零原点、竖横分离线、完全不相交、已消费 inset、连续旋转与 679/680/681、839/840/841。时间与坐标往返的允许差按一物理像素对应毫秒加整数舍入，排除吸附和边界钳制后再测其独立规则。
2. 复用 `apps/android/src/test/java/com/kiyori/ui/components/KiyoriLayoutTestHost.kt:28` 的 renderKiyoriLayout 与 `apps/android/src/test/java/com/kiyori/ui/components/KiyoriSearchFieldLayoutTest.kt:124` 的方向注入。前者第 40、50 行使用 mdpi、Density(1f, font)，仅作离线对照。生产组合树同时采集可见边界、语义矩形、行末是否省略和最终文字布局，滚动至末项后执行一次点击并检查对应 ID，不以节点存在判通过。私有组件通过同文件 internal 无状态内容槽接入实际调用，测试不复制 UI。真实 Dialog 单独检查窗口根。
3. 后续在既有审查流程为变更行设置 Kotlin PSI 规则。遇到多动作 Row 加固定尺寸与单行文字、滚动容器下另起 Dialog 或遮罩、同域内 offset 与物理指针/Canvas 并用时，要求指向对应配置用例。按最近正文 lambda 检查有界滚动，跨函数委托追到实现，未知先人工审查。物理 inset、用户页边及内容坐标保留理由和对应测试，导入、注释、装饰图标与纯字号映射不阻断。禁用全局固定 fontScale 或 LayoutDirection 规避失败。

## 8. 后续实测与 `verification_pending` 清单

以下命令均供补齐合法构建输入且获得运行授权后使用，本轮未执行。J(n) 为在产品根运行 `.\gradlew.bat :app:testDebugUnitTest --tests "*Adaptive10A[n]Test" --console=plain`，替换 [n] 为工单数字，须先落地第 5 章测试类。D 为授权设备执行 `adb shell dumpsys window displays`、`adb shell settings get system font_scale`，配合系统设置或模拟器姿态控制、实机交互及脱敏测量记录，命令本身不验证 UI。需装包时另行串行运行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`。设备对比 API 33 与 34 及以上可用环境，按系统允许档位记录实际字号，2.0× 至少在支持设备验证。覆盖应用默认与最大字号、七语种、LTR/强制 RTL、280×480、横向 680×280、600/840/1200 宽及分屏，记录真实根视口、密度、IME 与应用版本对应 SHA。仅用合成内容，设备改动后还原。

| 编号 | 状态 | 对应项、建议命令 | 样本与通过判据 |
| --- | --- | --- | --- |
| `V10-01` | verification_pending | F10-01，J(4) + D | Agent 处理中追加草稿或附件，对照 Classic，收放键盘。模型仍可辨识，停止与续发各触发原回调一次，草稿和焦点不丢。 |
| `V10-02` | verification_pending | F10-02，J(6) + D | 两栏不同路径，切 RTL、横屏和切口，核左右语义、菜单来源、同步说明与模拟目标一致。交换前后状态跟随原内容，不执行真实传输。 |
| `V10-03` | verification_pending | F10-03，J(1) + D | DOCX 编辑与只读，六个动作及行距均能定位，触区独立，末项只派发 IncrementIndent 的原命令，禁用态零调用。 |
| `V10-04` | verification_pending | F10-04，J(2) + D | 错题、已藏、提交、测试保存与忙态，宽度过 296 前后无重叠、误移除或双提交，题面仍留可滚区域。 |
| `V10-05` | verification_pending | F10-05，J(2) + D | 短高可编辑和不可编辑分别验证。四档、三延时、开关及允许时勘误均滚达，完成与 Back 保持原行为。 |
| `V10-06` | verification_pending | F10-06，J(3) + D | 搜索面板下方仅 160dp、键盘开关和宽屏分屏。九项可辨认、末项滚达，选择只调用一次，关闭不丢草稿、不发起额外导航。 |
| `V10-07` | verification_pending | F10-07，J(7) + D | 非居中播放头、双标记、多速片段。LTR/RTL 的绘制和命中差不超过约定取整误差，拖动方向一致，撤销一次恢复原项目。 |
| `V10-08` | verification_pending | F10-08，J(7) + D | H=150/240、检查器开关、全屏往返及 680 边界两侧。工具和 V1 先后可完整操作，视口正高，原项目、选区与播放头不跳变。 |
| `V10-09` | verification_pending | F10-09，J(8) + D | 两栏显示到秒、长容量、只读及 0.8/1/1.3 倍率，复核最终一行完整、末字可见、属性可达。真机人工确认可读，无法兼顾时不放行。 |
| `V10-10` | verification_pending | F10-10，J(5)、J(6)、J(7) 串行 + D | 注入 840 宽、300–312 分离带及偏移父框，再测真实书本、桌面、展开、预分区。两栏等宽，轨道与关键命中区不跨遮挡，折返后状态不变，原抽屉两方向限宽仍成立。 |

### 可核验源码摘录

#### F10-01 · AgentChatInputSection 的 showQueueAction

`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:951-956`

```kotlin
                        if (showQueueAction) {
                            KiyoriComposerStopButton(onStop = onCancelMessage)
                        }

                        Box {
                            KiyoriComposerPrimarySendButton(
```

排队时停止键和主键同时占位。按 280dp 父宽扣除两侧边距和操作组后，应实测模型名是否还有可见空间，普通发送态单独取样。

#### F10-02 · FileManagerDualPane 的首列

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:80-85`

```kotlin
    Row(
        modifier = Modifier.fillMaxSize(),
        horizontalArrangement = Arrangement.spacedBy(0.dp),
    ) {
        FileManagerPaneColumn(
            pane = FileManagerPane.LEFT,
```

Row 的第一个子项绑定 LEFT。强制 RTL 时要把实测列位置和下方语义一并核对。

#### F10-02 · FileManagerPaneColumn 的 baseLabel

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:180-182`

```kotlin
            .semantics {
                val baseLabel = if (pane == FileManagerPane.LEFT) "左栏" else "右栏"
                val suffix = buildList {
```

文字直接取物理方向名。验收覆盖菜单来源与同步提示，仅凭此处无法判定传输目标出错。

#### F10-03 · DocumentOfficeToolsDrawer 的段落命令

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:748-753`

```kotlin
                                    Triple("减少缩进", Icons.AutoMirrored.Outlined.FormatIndentDecrease, ".uno:DecrementIndent"),
                                    Triple("增加缩进", Icons.AutoMirrored.Outlined.FormatIndentIncrease, ".uno:IncrementIndent"),
                                ).forEach { (label, icon, command) ->
                                    Box(
                                        Modifier
                                            .size(44.dp)
```

缩进命令排在四个对齐命令之后，共用 44dp 首选尺寸。窄屏下要量末项实际边界，并确认命令仍指向对应操作。

#### F10-04 · PracticeBottomActionBar 的 onRemoveWrong

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1083-1085`

```kotlin
                if (onRemoveWrong != null && !showSubmit) {
                    IconButton(onClick = onRemoveWrong, modifier = Modifier.size(48.dp)) {
                        Icon(Icons.Outlined.DeleteOutline, contentDescription = "移出错题", tint = QbSemanticPalette.wrongRed, modifier = Modifier.size(20.dp))
```

只在可移出错题且不显示提交时扣除这 48dp。比较该分支和提交态的四个权重按钮宽度，核实触控区有无交叠。

#### F10-05 · PracticeComfortDialog 的字号区

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1270-1274`

```kotlin
            Column(verticalArrangement = Arrangement.spacedBy(14.dp)) {
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("刷题字号", style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.SemiBold)
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        listOf(0 to "小", 1 to "标准", 2 to "大", 3 to "特大").forEach { (lvl, label) ->
```

弹窗正文按组纵排，字号选项占一行。应在短高且允许勘误的弹窗内核对最后一项和确认键可达性，题面滚动不能证明弹窗通过。

#### F10-06 · SearchEnginePanel 的 entries

`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt:1095-1099`

```kotlin
            WebSessionSearchEngine.entries.chunked(3).forEach { row ->
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(7.dp),
                ) {
```

每组三项，间隔 7dp。键盘显示时逐排检查九项能否触达，另测名称实际可用宽度。

#### F10-07 · StudioTimelineView 的片段位置

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:479-481`

```kotlin
                                                locked = v1State.locked,
                                                modifier = Modifier.offset { IntOffset(xPx, 0) },
                                                onSelect = { onSelect(SelectionKind.VIDEO_CLIP, span.clip.id) },
```

片段位置使用随布局方向变化的 offset。以非居中片段核对与标尺的同一时间点。

#### F10-07 · VirtualizedTimelineRuler 的 tappedMs

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:1020-1024`

```kotlin
                    val tappedMs = (((offset.x - latestCenter + latestScroll) / latestPxPerSec) * 1000f).toLong().coerceAtLeast(0L)
                    // Check if tap landed on a marker first
                    val hitMarker = latestMarkers.firstOrNull { m ->
                        val mx = latestCenter + (m.positionMs / 1000f) * latestPxPerSec - latestScroll
                        abs(mx - offset.x) <= 14.dp.toPx()
```

标尺命中用局部物理 x。检查时间与坐标往返时须区分标记吸附、边界钳制和 RTL 造成的偏差。

#### F10-08 · MediaStudioScreen 的 StudioTimelineView 权重

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:633-635`

```kotlin
                                zoomDpPerSec = state.timelineZoomDpPerSec,
                                snapEnabled = state.snapEnabled,
                                modifier = Modifier.weight(0.44f),
```

宽屏时间轴按剩余高度分配。按正文的局部高度样例扣除工具行，再核可滚区是否足以操作轨道。

#### F10-09 · FileManagerFittedText 的 ratio

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerFittedText.kt:20-25`

```kotlin
        val natural = measurer.measure(text, style, softWrap = false, maxLines = 1).size.width
        // 留一个像素给缩放后的字形取整，避免最后一位落到测量边界外。
        val ratio = if (natural > 0) ((width - 1f).coerceAtLeast(0f) / natural).coerceIn(0.01f, 1f) else 1f
        Text(text, style = style.copy(fontSize = style.fontSize * ratio,
            lineHeight = if (style.lineHeight.isSp) style.lineHeight else 14.sp),
            color = MaterialTheme.colorScheme.onSurfaceVariant, softWrap = false, maxLines = 1)
```

此处已测原样式并预留一像素。需要按最终字号复测长时间和容量字符串的末位可见性与可读性。

#### F10-10 · FileManagerDualPane 的窗格边界

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:102-104`

```kotlin
            modifier = Modifier
                .weight(1f)
                .windowInsetsPadding(WindowInsets.safeDrawing.only(WindowInsetsSides.Start)),
```

首栏等权且取 Start 安全区。以偏心分离带测试两栏分界是否避开遮挡，外缘安全区与内部折痕分开记录。

#### F10-10 · MediaStudioScreen 的 isWideLandscape

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:563-566`

```kotlin
                BoxWithConstraints(modifier = Modifier.weight(1f).fillMaxWidth()) {
                    val isWideLandscape = !isFullscreenPreview && maxWidth >= 680.dp && maxWidth > maxHeight

                    if (isWideLandscape) {
```

该分支按局部总宽高和全屏开关选定。对比相同总宽下有无分离带的预览与检查器边界，实际遮挡取决于窗口和折叠姿态。
