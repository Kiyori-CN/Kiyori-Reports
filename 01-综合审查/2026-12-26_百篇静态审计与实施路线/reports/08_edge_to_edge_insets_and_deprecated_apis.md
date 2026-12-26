---
id: "08"
wave: 2
title: "Android 15/16 Edge-to-Edge、窗口 Insets 与废弃系统 API 清查"
category: "UI 规范盲区、Design Token、现代 Android 交互体验"
scope: ["apps/android", "apps/codex-runtime", "apps/antigravity-runtime", "libraries/reader", "libraries/webtoapp", "libraries/nightmare", "libraries", "tools", "extensions", "ci", "buildSrc"]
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

# 08 Android 15/16 Edge-to-Edge、窗口 Insets 与废弃系统 API 清查

## 1. 审计目标、范围、前置基线与扫描方法

优先解决同一输入栏在不同窗口中离键盘太远、紧贴导航区或失去外层避让的问题。其次处理横屏挖孔、独立弹窗、阅读沉浸状态和平台 API。下文[量化画像](#2-现状量化画像与热点分布)区分实际窗口调用与同名字段，[发现清单](#4-发现清单findings)按可见性与触达风险定级，[工单](#5-分阶段打磨与重构方案)按文件划界。未见足以判为 P0 的运行阻断证据。

- 物理根为 `F:\Project`。两仓按本轮总索引双 HEAD 取证，仅写本稿。已读双方 `AGENTS.md`、产品 `CONTEXT.md` 和报告库入口。`docs/doc-src/decisions/0003_ui_design_source_hierarchy.md:15` 指向 `docs/doc-src/decisions/0010_dsh_go_visual_and_interaction_standard.md:20` 的交互底线。`docs/doc-src/architecture/material_design_system.md:175` 要求宿主只消费一次，`docs/doc-src/contracts/product_shell.md:151`、`docs/doc-src/contracts/product_shell.md:238`、`docs/doc-src/contracts/product_shell.md:302` 分别约束设置、全屏覆盖层与抽屉。
- 基线 `03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:934` 已指出 WtaScreen 与胶囊可能重复留白，`03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:1097` 已覆盖新建页按钮。核读 `10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md` 和 `work/20261226-blueprint-d-ui-gaps/blueprint.md:87` 的 W05-01。旧批次按 68fc7760d 编排视觉改造。此次复查同一 AI 内容在不同窗口的几何、键盘策略、独立 Dialog、View 边界与平台分支，不重开既有视觉工单。返回仲裁和迁移路线归 09。
- `apps/android/build.gradle.kts:460`、`apps/android/build.gradle.kts:500` 为 compile 37.2、min 26、target 36。Android 15 对 target ≥35 的普通非浮动窗口强制铺边，Android 16 上 target 36 不再有临时退出路径。非浮动窗口不能依赖 SHORT_EDGES 隔开挖孔。状态栏色值写入在强制铺边时不保证画出色带，手势导航与三键导航的背景、保护层和对比度行为也不同。浮窗、Dialog 与系统 overlay 按各自窗口取值。全量 XML 未命中 `windowOptOutEdgeToEdgeEnforcement`。
- `settings.gradle.kts:43` 至 60 给出真实模块映射。`libraries/webtoapp/build.gradle.kts:11`、`libraries/webtoapp/build.gradle.kts:34` 使用锁定源生成宿主输入。`libraries/webtoapp/shell/build.gradle.kts:46`、`libraries/webtoapp/shell/build.gradle.kts:213` 是独立 min 23 / target 35 壳及其选源，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/GeneratedSdkLevels.kt:13`、同文件 21 允许导出时另选目标。`libraries/nightmare/build.gradle.kts:10` 另有适配步骤。物理源码仅计一次，无法据上游目录推定装包情况。终端仅核 `settings.gradle.kts:45` 的子模块边界。
- 从产品根用 `rg --files --path-separator / -g '*.kt' -g '*.java' -g '*.xml'` 和同范围 `rg -o`、`rg -n`。按路径段 `test*`、`androidTest` 和 `lint-baseline.xml` 先隔离，再分兼容、资产模板、主应用、各库、其余；按文件去重，词次计同一行每次出现，保留注释与导入，随后人工核接收者、分支及调用链。另查 KTS、JSON、Python 文本、清单与契约，未运行脚本或展开生成物。未编译、执行测试、Lint、设备或网络操作。缺失的本地输入不判缺陷。

## 2. 现状量化画像与热点分布

A 组为 `systemUiVisibility`、`statusBarColor`、`navigationBarColor` 及其 Java get/set 形式，加 `InternalInsetResource`、`status_bar_height`、`navigation_bar_height`、`navigation_bar_width`、`onBackPressed`、`startActivityForResult`、空参 `Handler()` 和 `AsyncTask`。B 组为 `WindowInsets`、`WindowInsetsCompat`、`windowInsetsPadding`、`navigationBarsPadding`、`statusBarsPadding`、`systemBarsPadding`、`safeDrawingPadding`、`safeContentPadding`、`displayCutoutPadding`、`imePadding`、`consumeWindowInsets`、`setDecorFitsSystemWindows`、`enableEdgeToEdge`。使用区分大小写的完整单词。页面候选为名称以 Screen、BottomBar、Dialog、Sheet、Drawer、Scaffold、InputSection、InputBar 结尾或等于 TextField、BasicTextField、OutlinedTextField 后接左括号的文件，含声明与调用。

| 路径组 | 文件总数 | A 文件 / 词次 | B 文件 / 词次 | 页面候选 / 同文件见 B | B 中 imePadding / consumeWindowInsets |
| --- | --- | --- | --- | --- | --- |
| apps/android 其余 | 2643 | 36 / 112 | 184 / 659 | 486 / 160 | 118 / 9 |
| apps/android/src/compatibility | 215 | 1 / 1 | 7 / 17 | 10 / 5 | 1 / 0 |
| apps/android/src/main/assets | 24 | 0 / 0 | 1 / 2 | 1 / 1 | 0 / 0 |
| libraries/reader | 2452 | 8 / 26 | 67 / 287 | 329 / 49 | 36 / 23 |
| libraries/webtoapp/upstream | 887 | 21 / 56 | 35 / 140 | 125 / 27 | 3 / 7 |
| libraries/webtoapp 其余 | 32 | 0 / 0 | 2 / 5 | 11 / 2 | 0 / 0 |
| libraries/nightmare | 284 | 2 / 4 | 18 / 76 | 39 / 14 | 3 / 2 |
| 其余库、辅助 APK、工具、构建及扩展 | 169 | 0 / 0 | 1 / 2 | 2 / 1 | 0 / 0 |
| 测试路径和 Lint 基线 | 2444 | 20 / 62 | 16 / 75 | 不纳入 | 4 / 2 |
| 总计 | 9150 | 88 / 261 | 331 / 1263 | 1003 / 259 | 165 / 43 |

候选中的 744 个文件没有同文件 B 词，可能委托父布局、共用组件或仅定义路由。不能据此宣判遗漏。逐文件筛查后按下列入口追到子控件，未逐个还原所有嵌套动态路由。B 组行数热点为 `libraries/reader/app/src/main/java/io/legado/app/ui/book/video/VideoPlayerScreen.kt:649` 联合挖孔与系统栏、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/WindowHelper.kt:484` 动画监听各 19 行，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerShell.kt:93` 分边布局 16 行，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/MultiWebShellMode.kt:662` 排除已由宿主处理的 IME、`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/ReaderSettingsPage.kt:227` 顶部测量各 15 行。行数包括导入，不能直接排序故障概率。

### 平台 API 分流清单

以下排除测试与 Lint 快照。窗口颜色按 `window`、`window?` 或局部窗口变量 `it` 后的赋值核实，独立算读操作。空参调用再用跨行正则核对。

| 项 | 数量与真实路径 | 处理判断 |
| --- | --- | --- |
| systemUiVisibility | 阅读 8 词含 2 个局部引用，共 5 写 1 读；工坊上游 5 词共 3 写 2 读。`libraries/reader/app/src/main/java/io/legado/app/utils/ActivityExtensions.kt:80`、同文件 131–137 与 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1988` 仍覆盖高版本 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/NativeBridge.kt:2217`、2248、2269 分别在 enterFullscreen、exitFullscreen、isFullscreen 的低于 R 分支。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/WindowHelper.kt:339`、380、384、397 限旧版 classic resize 路径，保留 |
| statusBarColor | 主应用 13、阅读 5、工坊上游 41、Nightmare 1，共 60 词。实际窗口写 4 / 3 / 15 / 0，XML 4 / 2 / 3 / 1，另有 1 次窗口读取，其余 27 个为局部值、配置或序列化等 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/WindowHelper.kt:102` 至 313 有 13 写，336 是旧版读；`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/StatusBarAppearance.kt:22` 与 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/media/MediaAppActivity.kt:145` 各 1 写。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/WebApp.kt:314`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ExportDialogs.kt:517` 不计作 Window |
| navigationBarColor | 主应用 12、阅读 2、工坊上游 8、Nightmare 3，共 25 词。窗口写 4 / 0 / 5 / 1，XML 4 / 2 / 3 / 1，其余 4 个参数或引用与 1 条注释 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/WindowHelper.kt:209`、289、336，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/PageEdgeChrome.kt:87`，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/media/MediaAppActivity.kt:146`，`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/PullDownSheet.kt:196`。`apps/android/src/main/java/com/kiyori/platform/window/KiyoriApplicationSystemBars.kt:36` 是 AndroidX 样式参数 |
| 两种颜色的宿主写点 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt:119` DocumentWindowStyle，`apps/android/src/main/java/com/kiyori/feature/files/FileManagerImageViewer.kt:156` FileManagerImageViewer，`apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:397` Preview 与同文件 451 Page，4 对均写透明 | 接收者为各自窗口，未按 35 隔离。对比 `apps/android/src/main/java/com/kiyori/platform/window/KiyoriApplicationSystemBars.kt:44` 的 enableEdgeToEdge，不能把独立弹窗并入 Activity。`apps/android/src/main/res/values/themes.xml:13` 与 `apps/android/src/main/res/values-night/themes.xml:13` 仍受主题契约保护 |
| InternalInsetResource | 主应用实际 3 次 status_bar_height，阅读 1 次 status、2 次 navigation，另有 3 个抑制注解。navigation_bar_width 为 0。`apps/android/lint-baseline.xml:5` 至 56 有 5 条旧记录，其中 UIOperationOverlay、VirtualDisplayOverlay 不再命中 | `libraries/reader/app/src/main/java/io/legado/app/utils/ActivityExtensions.kt:197` 的 Activity.navigationBarHeight、`libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:290` 和 297 的 Context 扩展未见库内活跃消费，`libraries/reader/app/src/main/java/io/legado/app/ui/widget/TitleBar.kt:148` 为注释。若 id=0 会直接取尺寸，不能把潜在问题写成现网崩溃 |
| onBackPressed() | 同名词主应用 84、阅读 5、工坊上游 2。精确括号 10 / 1 / 2；主应用 9 个函数参数调用及 `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:435` 的 dispatcher，阅读 `libraries/reader/app/src/main/java/io/legado/app/base/BaseActivity.kt:121` 也是 dispatcher | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/export/AppSourcePackager.kt:190` 的 override 与 191 的 super 位于导出源码字符串；宿主无此 Activity override。导出 target 可变，交 09 检查返回合同 |
| startActivityForResult | 1 处。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:39` 调用，42–43 override 与 super。同名兼容组件由 `apps/android/src/main/AndroidManifest.xml:549` 注册 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardUITools.kt:857` 通过 cleanStart 触发。平台 Activity 旧回调是存量授权通道，不能仅删调用 |
| Handler() / AsyncTask | 跨行空参 0，AsyncTask 0。带参 Handler 主应用 39、兼容 15、阅读 15、Nightmare 2、工坊宿主 6、工坊上游 47、其他 4，共 128；测试另 4 | 126 处同一行见 Looper，另 2 处 `libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/engine/GeckoViewEngine.kt:321`、355 用 main 局部值，317、351 取主 Looper。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:54` 为显式 Looper |
| 显示与布局补查 | defaultDisplay 9、getRealMetrics 5、getRealSize 1，调用有重合。setDecorFitsSystemWindows 16 词含 1 条日志，实际 14 次 WindowCompat 和 1 次平台调用 `libraries/reader/app/src/main/java/io/legado/app/utils/ActivityExtensions.kt:78` | `apps/android/src/main/java/com/kiyori/runtime/tools/system/MediaProjectionCaptureManager.kt:56` 先取旧指标后在 58 选最大窗口，97 路径排除 34+。`apps/android/src/main/java/com/kiyori/platform/accessibility/KiyoriAccessibilityService.kt:77`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:220`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudCapsule.kt:119` 属旧系统分支。`apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainDisplayCoordinator.kt:126`、`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceProbe.kt:606`、`libraries/reader/app/src/main/java/io/legado/app/utils/ActivityExtensions.kt:70` 同属旧版分支。虚拟屏见 F08-06 |

### 从窗口到控件的复核表

同一 Compose 树内 `windowInsetsPadding` 系列会向下消费，同侧连续使用通常只补剩余量。`padding(PaddingValues)`、`asPaddingValues`、`getBottom` 和 `graphicsLayer` 不自动形成同一消费链。兄弟层、另开的 Dialog、View 手动 resize 单独核算。以下为静态推断和待测场景，未观测到实际遮挡像素。

| 页面或窗口 | 父级 → 子级证据 | 状态与横竖屏检查 |
| --- | --- | --- |
| 软件首页、负一屏与五项主导航 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:150` 状态及导航，`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt:246` 顶值、274 底部。`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1270` → `apps/android/src/main/java/com/kiyori/app/shell/KiyoriPrimaryNavigation.kt:275` → `apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:311` | 导航是独立兄弟层，页面消费不能保护底栏。默认只含 navigationBars 横向与底部；横屏反转时查首尾按钮与挖孔侧相交 |
| 工具箱、文件首页、双栏及选择器 | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt:267` 横底安全区；`apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:530` 内容 imePadding，540 读胶囊留位；`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:104`、130 分 Start/End | `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:666` 声明 safeDrawing，但 677 只用顶部，705 胶囊走默认。查目录行和确认键两侧，不能见 Scaffold 就判已处理 |
| 设置、搜索与扫码 | `apps/android/src/main/java/com/kiyori/app/ai/components/KiyoriSettingsTransitionPolicy.kt:9` 选模式，`apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsWorkspacePage.kt:144` 与 `apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriCollapsingSettingsPage.kt:268` 用导航加 IME | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:158` 和 `apps/android/src/main/java/com/kiyori/feature/scanner/KiyoriCodeScannerPage.kt:185` 覆盖层自行避让。搜框、扫码返回、横屏固定动作是正向对照 |
| 引导、协议和长文弹窗 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:517`、`apps/android/src/main/java/com/kiyori/feature/agreement/screens/KiyoriAgreementScreen.kt:140` 自消费 safeDrawing，`apps/android/src/main/java/com/kiyori/feature/chat/components/part/DialogComponents.kt:59` ContentDetailDialog 独立处理 | 查三键下末条按钮及反向横屏关闭键。普通对话框不能套用整窗抽屉的缺口 |
| 主 AI、题库 AI、终端 | `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:428` 先 pad 与 consume、再 nav；`apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:176` 和 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankAiTab.kt:148` 复用 AIChatScreen | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:972` 仅 Agent 且无遮挡层时局部平移，1985 定策略。终端固定窗口且不使用全局 IME，经典样式需要外层响应。题库另验退出 AI 后重显 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankScreen.kt:491` 分体栏 |
| 阅读、工坊回跳到主进程 AI | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:94`、109、274、412–420 对照 `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostAiChatActivity.kt:105`、319–350 | 阅读顶部安全仅约束 TopAppBar，输入子树没有相同底部合同。工坊会接收键盘策略并消费导航栏。区分键盘关闭、经典输入、Agent 输入、模型设置返回 |
| 悬浮全屏聊天 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/BottomControlBar.kt:140`、166、171 与 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/EditPanel.kt:60`、69、74 | 同层导航 padding 加非负 IME 差量，提供底部反例。侧挖孔仍需按该浮窗检查，不能照搬主屏尺寸 |
| 浏览器与两个编辑器 | `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserBottomBar.kt:117` 主栏联合挖孔。`apps/android/src/main/AndroidManifest.xml:379` 主窗口默认 adjustPan，须核实际路由覆盖。`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt:1204`、1220 分别开网页源码和用户脚本 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionPageSourceEditor.kt:177` 顶、导航与 IME，`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt:125` 只顶。查横屏脚本符号栏、最后一行与切换成底栏的交接 |
| 共享抽屉、浏览器专用抽屉 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalBottomDrawer.kt:57`、69、84 新窗口 → `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawer.kt:127`、383。应用主包 90 文件有 127 行 `KiyoriModalBottomDrawer(`，含 1 行定义 | `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserBottomDrawer.kt:50` 额外横向挖孔保护。共享层按状态栏算最大高度，末端仅导航和 IME；键盘弹出并全展、状态栏隐藏、侧孔贴边需查 |
| 文档与 Office | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt:107` 独立窗口，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerShell.kt:93` 横向安全、118 顶部、127–135 按可见性与 Office 模式分底边，350–351 内胶囊零 inset | 属有意分层。核对沉浸退出、工具栏显隐和 SurfaceView 尺寸，不能对全文与内胶囊一起再加安全区 |
| 音乐、播放器、剪辑 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:268` 切模式并还原，299 横向挖孔、333 消费实测底栏。`apps/android/src/main/java/com/kiyori/feature/player/PlayerChrome.kt:49`、266 按边处理 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:604`、760–767、802 分面板、抽屉、消息。横屏转场查选区、播放控制与 IME，保留媒体画布铺边 |
| 阅读进程本地页面 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppScaffold.kt:181` 与 232 正常分支 pad 后 consume，186、237 绘到栏下时转交。`libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt:241` 零 inset，435–436 输入处消费 | 与主进程回跳 Activity 不同。`libraries/reader/app/src/main/java/io/legado/app/ui/book/video/VideoPlayerScreen.kt:649` 已处理侧孔。翻页菜单、分屏与人工恢复系统栏聚焦旧 flags 写入 |
| 工坊、独立网页壳 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt:96` pad 后未见配套 consume，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppScreen.kt:868` 仅导航。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/WindowHelper.kt:431`、500、520 手动 resize 分支给 View 写 IME 并继续分发 | 已有 D 施工范围沿用。单独核 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/MultiWebShellMode.kt:662`、674、1358 的 exclude 与 consume，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellScaffoldLayout.kt:120` 的 panel 策略。不能全局再加 imePadding |
| 图片生成、预览与抽屉 | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:474` 先导航和 IME，479、491 横向保护，641 Sheet 走共享宿主 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/PullDownSheet.kt:328` 监听 decor，332–345 取底部手势、键盘和侧孔，294 消费已加值。该原版路径不代表适配后一定使用，不再叠加全局 padding |

## 3. 制度性与根因诊断

1. **只有键盘模式开关，缺少已占空间的合同。** `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:106` 中两个 CompositionLocal 缺省为空操作。只测 Agent、终端与普通三种布尔组合无法证明父级实现了请求。`apps/android/src/test/java/com/kiyori/feature/chat/screens/AiChatImePolicyTest.kt:12`、23、34 正好覆盖策略，但还需把每个调用入口和根窗口绑定起来。
2. **默认安全边混同导航边。** 顶部或侧边的 displayCutout 可与导航在相反方向，也可在系统栏隐藏时继续存在。抽屉适配已有高度与手势策略，`apps/android/src/test/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawerPolicyTest.kt:15`、52 没有模拟左右系统边。只对内容层加保护，遮罩、壁纸、视频和阅读纸张仍需铺满。
3. **页面 owner、窗口 owner 和设备几何是三件事。** `ci/script/check_architecture_boundaries.py:1611` 和同文件 8399–8404 已保护应用窗口与状态栏图标；阅读的 controller 和旧 flags 却可在同一次更新并存。调试高亮需要实际视图原点，拖拽需要可用矩形，虚拟屏需要明确的屏幕尺寸策略。三者不能共用静态资源高度。
4. **构建边界不同于物理源码边界。** `libraries/webtoapp/source-patches.json:280`、325 锁定 NativeBridge 与 WindowHelper，`tools/webtoapp/integration.py:23` 排除上游 MainActivity。`libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shared/WindowHelperKeyboardModeTest.kt:37`、182 是 29/30 的上游测试材料，不能当成当前宿主已执行的覆盖。Lint 旧行号和命中抑制也不能代表真实调用数量。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F08-01` | P1 | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:412` ReaderHostAiChatContent | 回跳聊天固定窗口，经典输入缺外层 IME，收键盘时底部也可能与系统导航重合 | 复用页面遗漏宿主策略 | 中 | 需兼容设计 |
| `F08-02` | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1110` imeTranslationYPxProvider | 已留导航高度后 Agent 再平移完整 IME，三键下可能空出一个导航高度 | 绝对量混用剩余量 | 中 | 否 |
| `F08-03` | P1 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt:226` WebSessionUserscriptEditorPage | IME 出现后符号行变成底部操作，当前容器只避顶部 | 覆盖页与正文边界不同 | 低 | 否 |
| `F08-04` | P1 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawer.kt:383`、`apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:311` | 独立抽屉、主胶囊和分体栏的默认横向几何未并入挖孔，可能影响两端操作 | 共享组件默认边不完整 | 中 | 否 |
| `F08-05` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1988` upSystemUiVisibility | R 及以上仍在 controller 后重写旧位掩码，菜单切换时可能重置图标或可见性 | 兼容分支非互斥 | 中 | 需兼容设计 |
| `F08-06` | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:272` createUiElement | 内部尺寸代替实际原点，旋转、分屏、隐藏栏时可能高亮错位，另有悬浮拖拽和虚拟屏同源假设 | 坐标系混用 | 中 | 需兼容设计 |
| `F08-07` | P2 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt:119`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/PageEdgeChrome.kt:87` | 窗口颜色写入缺少按系统和窗口类型分层的验收，无法由赋值推断最终背景 | 平台契约变化 | 中 | 需兼容设计 |
| `F08-08` | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:39` | 旧结果通道 onCreate 无重建区分；回调内延迟工作与旧 Activity 生命周期脱节，需防重复请求和陈旧回执 | 授权生命周期 | 高 | 需兼容设计 |

### 关键证据与反例

- **F08-01。** `apps/android/src/main/AndroidManifest.xml:317` 的 adjustNothing 被阅读回跳窗口 109–113 再次选中，只有模型配置切 resize。`apps/android/src/main/java/com/kiyori/ui/components/CustomScaffold.kt:35` 将内容 inset 设为零。`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1995` 的经典模式要求宿主处理，`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:137` 只是读取可见性。阅读入口 413–417 并未提供两个模式回调。相比之下，工坊回跳注册了两者。不能靠统一改 manifest 为 resize 解决，终端要求固定窗口。
- **F08-02。** 设该输入区祖先实际已让出底部 C 像素，根 IME 遮挡 I 像素。若本来已避开导航且 I 包含导航，目标总避让为 `max(C,I)`。现 `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:430` 先占导航，`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1266`、1374、1472 和 1595 共同用完整 I，局部模式合计可达 `C+I`。例如 C=96、I=720 的合成输入多移 96 像素。仅在同窗、同坐标原点且父级确实占过这部分时成立。C=0、浮动键盘 I=0、经典输入和终端不能直接套减导航高度。
- **F08-03。** `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt:1230` 只传 fillMaxSize，`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt:233`、239 根据可见性切换 38dp 符号栏与页脚。`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CodeEditor.kt:128` 取 24dp 光标余量，151 用零 inset 的 CustomScaffold，276–278 才绘制符号栏。光标能被系统 pan 到屏幕内，并不证明整行操作可见。应在调用端保护，避免所有复用编辑器被迫重复避让。
- **F08-04。** `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawer.kt:262`、272–277 有 600dp 限宽，但在贴边或偏置挖孔下不等价于安全区。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:354`、557 也沿用 navigationBars，`apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserBottomBar.kt:118` 已显式 union。风险限于安全边超过已有边距并触及交互区时，不能把 126 行调用直接计为故障。
- **F08-05 至 08 的限制。** 阅读 `libraries/reader/app/src/main/java/io/legado/app/utils/ActivityExtensions.kt:113` 与 129 是两个独立 if，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1957` 后没有排他分支。应用 `apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt:660`、682 用资源限制拖动，`apps/android/src/main/java/com/kiyori/runtime/tools/agent/VirtualDisplayManager.kt:130`、167 以物理高减资源高建屏，未证实该旧管理器当前活跃。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/StatusBarAppearance.kt:68` 已区分 bandColor 和 windowColor，颜色赋值本身不能证明视觉失效。授权页第 49–51 行交原 holder 和服务，第 64 行附近在 ready 或超时后尝试取得投影，已有异常清理；本次没有复现重复弹窗或授权失败。

## 5. 分阶段打磨与重构方案

以下为未来 PR 的排他写锁，引用、调用与验证文件不自动获得写权。测试新路径标为拟新增。所有工单不改变产品功能。先同 06、07、09、10 及历史施工图 D 核对共享文件，冲突时同文件串行，由一个维护者合并并重新跑对应验收。对 F08-01、02 采用同一交付单，避免只改一端。

### Phase 1（低风险快赢）

| 工单与关联 | 唯一写入文件 | 改动与放行条件 |
| --- | --- | --- |
| A · F08-03 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt` | WebSessionUserscriptEditorPage 只对操作 Column 消费 safeDrawing，保留背景全宽，保留 imeVisible 切换和原生编辑器拥有的光标逻辑。不动 CodeEditor、脚本状态及保存时机。V08-03 通过后合入 |
| B · F08-04 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt`、`apps/android/src/main/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawer.kt`、`apps/android/src/test/java/com/kiyori/ui/components/KiyoriBottomBarLayoutTest.kt`、`apps/android/src/test/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawerPolicyTest.kt` | 胶囊和分体栏默认改为 `navigationBars.union(displayCutout).only(Horizontal + Bottom)`，显式零值保持。抽屉正文用同样侧底边再叠剩余 imePadding，最大展开高度用实际未消费的顶部安全量。宽度上限在安全区域内居中，背景与拖动遮罩继续铺满。V08-04 比较新旧边距 |

### Phase 2（核心治本）

| 工单与关联 | 唯一写入文件 | 改动与放行条件 |
| --- | --- | --- |
| C · F08-01、02 | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/screens/AiChatImePolicyTest.kt`、拟新增 `apps/android/src/test/java/com/kiyori/feature/chat/screens/ChatWindowInsetsContractTest.kt` | 阅读聊天 Box 接入现有两种 Local，请求交 Activity 原有单一模式效果，保留设置页优先；导航与横向安全在内容处消费，按请求仅普通模式加 IME。聊天局部模式在布局边界读取祖先已消费量，按下文差量策略处理主壳、题库与两种回跳。V08-01、02 一起放行 |
| D · F08-05 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt`、`libraries/reader/app/src/main/java/io/legado/app/utils/ActivityExtensions.kt`、拟新增 `libraries/reader/app/src/test/java/io/legado/app/utils/ReaderWindowPolicyTest.kt` | 以阅读原配置、菜单与分屏为输入，抽 `applyReaderBars(window, policy)`。R+ 用 controller 控制显隐与外观，旧位运算只在低版本执行；保留手势临时显示、非全屏及图标明暗，先确认顶色带由页面绘制再隔离 setStatusBarColorAuto。V08-05 比较旧系统 |
| E · F08-06 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt`、`apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt`、拟新增 `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/uidebugger/OverlayGeometryTest.kt` | 节点保留屏幕坐标，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt:433` 起绘制与命中统一按附着视图的屏幕原点换算。拖拽用所在窗口 bounds 与 bars、cutout、IME 实际交集。旋转或挂载变更由窗口 owner 刷新。V08-06 验证零偏移 |

C 单的接口建议为 `remainingImePx(imeBottomPx: Int, coveredBottomPx: Int): Int`。同窗同边输入先钳至非负，再返回 `(imeBottomPx - coveredBottomPx).coerceAtLeast(0)`。可在局部模式输入区外用 `onConsumedWindowInsetsChanged` 取得祖先实际已占量，只把同一底边、已落实到布局的部分传给纯函数。切换窗口或进入终端时解绑，不能缓存上一个窗口值。保留 graphicsLayer 延迟读取，消息、操作、输入与投放目标共用同一提供者。不从每帧布局回写 ViewModel，不新增全局键盘状态。若外层是 View 手动 resize，先确认物理窗口缩减量，禁止再从已缩小的视口扣同一段。

### Phase 3（长尾清债）

| 工单与关联 | 唯一写入文件 | 改动与放行条件 |
| --- | --- | --- |
| F · F08-06 余项 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/VirtualDisplayManager.kt`、`apps/android/src/main/java/com/kiyori/runtime/tools/system/MediaProjectionCaptureManager.kt`、`libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt` | 分模块串行。确认实际消费者和授权屏幕后按虚拟屏目标或捕获回调尺寸取值，禁止直接用 Activity 导航高度裁图；旧系统保留正确 Display 分支。阅读两个扩展先证明调用和对外合同，再决定迁移，Activity 同名扩展随 D 评审。无可达证明则只保留审阅记录，不删符号 |
| G · F08-07 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt`、`apps/android/src/main/java/com/kiyori/feature/files/FileManagerImageViewer.kt`、`apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt` | 各自窗口继续持有色板、图标和恢复动作。按是否浮动、是否实际强制透明分支，旧系统保留必要透明写入，现代路径验证背景与图标后再收窄。上游只验收，不改锁或原件；若壳独立复现，交其 owner 单独设计补丁与双产物验证 |
| H · F08-08 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt`、拟新增 `apps/android/src/test/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureResultContractTest.kt` | 先证明身份、主题和结果恢复兼容，再评估同名 ComponentActivity 固定注册 ActivityResultContracts.StartActivityForResult。每次显式请求只启动一次，重建只接回该次结果；延迟任务解绑且校验代际，取消、服务未就绪或超时明确失败并交原 owner 清理，禁止重用授权结果 |
| I · 全部 | `ci/script/check_architecture_boundaries.py`、`ci/test/test_architecture_boundaries.py` | 经 CI 维护者统一排期，按第 7 节增量守卫，不重写已有主题和窗口断言，不批量重刷 Lint 基线 |

## 6. 兼容性、风险与红线核对表

| 边界 | 白名单与约束 | 回滚和停止条件 |
| --- | --- | --- |
| 产品与模块 | 自有 0.1.0 / 1 冻结。Kotlin/Compose 和现有 Android Rust/JNI，应用 ID `com.kiyori`，namespace `com.ai.assistance.operit`、`com.ai.assistance.operit.terminal` 原样 | ABI、安装身份、路由或依赖方向变化立即停止，撤对应提交，不回退用户数据 |
| 单 owner | KiyoriShellState 持有壳，ChatViewModel 持有草稿，浏览器共享 WebSession，阅读配置、文档工作区、题库和 PlayerSession 不复制。窗口只派生几何，原有返回逻辑交 09 | A 若影响编辑或滚动回退 A。B 若挤掉按钮、出现双空白回退 B。C 任一入口改变草稿、拖放或终端尺寸则成组回退 |
| 进程与兼容 | :reader 无反向 :app 依赖。:nightmare 保护 MainActivity、HarnessViewModel、执行器、命名空间。:webtoapp:shell 不引入宿主。libraries/terminal 只看 gitlink。`apps/android/src/compatibility/` 的 Java/AIDL 稳定标识受保护 | D 保留恢复原菜单与低版本路径的完整变更单；G 按窗口单独回退。不得混改生成目录、上游锁、独立壳与子模块 |
| 授权与显示 | `apps/android/src/main/java/com/kiyori/runtime/tools/system/MediaProjectionHolder.kt:12` 仍是投影事实 owner；不记录或持久化授权 Intent，不绕过同意或前台服务。保留原虚拟屏租约、显示 ID 和跨进程协议 | E、F 出现位置偏移、截帧尺寸改变或无真实消费者证明则停止对应变更。H 若重复授权、旧回执生效或取消后仍创建投影则撤回整单，清理交原 owner，禁止静默重试 |
| 数据、离线与文档 | JNI、native 协议、Room/ObjectBox 格式与 UID 备份、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` 不动。不升级 ObjectBox，不改 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、`local.properties` 或 `work/` 恢复记录 | 无迁移。I 的误报只修检测与用例，不放宽白名单。默认不改根双语 README；如另立任务须五项说明和双语核对。历史 TODO 与许可原文保持 |

## 7. 防退化制度与自动化守卫设计

- **几何单测。** C 对 `(I,C)=(0,0),(0,96),(720,96),(720,0),(60,96)` 期望位移分别为 0、0、624、720、0。定义操作区物理底边相对无遮挡基线的增量，扣除有意设计间距后等于同侧遮挡并集。B 复用 `apps/android/src/test/java/com/kiyori/ui/components/KiyoriBottomBarLayoutTest.kt:133` 的注入方式，加左右不同安全边、零边与父已消费场景。显式零 inset 且父已保护的文档栏必须通过。
- **模式与可达性。** 每个聊天入口对照普通、Agent、终端、详情和配置页，断言当前页面独占模式变化；记录输入栏和消息的位移一致、拖放坐标更新、页面离开后恢复。A 对比两种编辑器切换 IME 后符号栏实际可点击区域。D 补 API 29 与 30+ 互斥路径断言，并保留 `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/AppScaffoldInsetsTest.kt:62` 的父子所有权组合。
- **增量检测。** I 按模块、源集、文件、接收者、符号和版本谓词归档，禁止主路径新增内部资源查高、空参 Handler、AsyncTask、直接平台 onBackPressed、非隔离旧 flags 与新 startActivityForResult。先去注释与字符串，再将生成模板单独扫描；dispatcher、lambda、XML 样式、配置 DTO 分桶。对不能确定接收者或控制流的条目提示人工审查，不作自动删除。反例夹具必须覆盖 R 分支后继续写 flags、旧版 else 内写标志、同名变量、注解抑制和导出字符串。
- **证据分离。** 只对新出现或改变的 Window 写点要求解释系统范围、窗口类型、图标和关闭恢复。不得要求现有 32 个窗口颜色写点一次归零。E 对实际原点而非硬编码顶部做坐标往返单测；H 对重复创建、取消、过期回执、未就绪与成功各断言一次终态。Lint 清单只与当次输出按路径和符号对比，历史残留 2 条不得直接删。上游生成源和独立壳分别记录打包来源。

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。未来在获准开发环境、依赖与签名输入齐备后，自产品根串行验证。整包建议 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，核 `build/android/app/outputs/apk/debug/app-debug.apk` 后再用授权测试设备。设备基线取 API 35、36，各跑三键和手势，竖屏、横屏左孔与反向右孔，IME 关、开、收起动画与硬键盘。记录屏幕、窗口、可见系统栏、IME 和操作区同坐标像素、导航模式、输入法与主题；另用 29/30 验证兼容分界。只用合成数据，窗口诊断仅保留脱敏几何。新增测试须先实现，命令不代表目标已存在或通过。

| 单元 | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| V08-01 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*AiChatImePolicyTest"`；阅读回跳、工坊回跳，经典、Agent、配置页、内嵌终端来回切换 | 键盘关闭时发送键在安全区，开启时可见可点，模式恢复，草稿不变，终端不被外层再次压缩 |
| V08-02 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*ChatWindowInsetsContractTest"`；主聊天、题库 AI、悬浮对照，逐帧测键盘与投放框 | 第 7 节向量全通过。稳定态相对基线的额外位移符合差量，取整误差至多 1px，无残留导航高度空带 |
| V08-03 | verification_pending | `adb shell dumpsys window displays`；合成脚本与网页源码，末行编辑、符号插入、查找、软硬键盘切换 | 最后一行与符号键可达，光标和补全锚点未越边；关闭后底栏完整且无双留白 |
| V08-04 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriBottomBarLayoutTest" --tests "*KiyoriDraggableBottomDrawerPolicyTest"`；主导航、文件选择、抽屉嵌套、剪辑、文档、音乐、设置、引导 | 注入导航 0/24/48dp 与不对称挖孔，首尾动作及关闭键不被覆盖。反方向、分屏和 2 倍字号可滚达；背景铺满且已有消费不重复 |
| V08-05 | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests "*AppScaffoldInsetsTest" --tests "*ReaderWindowPolicyTest"`；阅读翻页、菜单、视频、分屏与浅深主题 | 29 保留可用行为，30+ 每种状态只有一条显隐路径，退出后图标极性和可见性恢复，页面几何不抖动 |
| V08-06 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*OverlayGeometryTest"`；再单独 `.\gradlew.bat :app:lintDebug`，对照新报告与基线；测试自有空白界面在折叠、分屏与旋转下的坐标 | 高亮与目标边界误差至多 1px，拖动可达，显示 ID 与投影比例正确；核实剩余内部资源读点及抑制，旧快照无新增豁免 |
| V08-07 | verification_pending | `.\gradlew.bat :webtoapp:assembleDebug` 和 `.\gradlew.bat :webtoapp:shell:assembleDebug` 分开执行，另验主包文档、相册、图片生成、网页预览和独立壳 | 核对各产物实际 target 与源码来源。切主题、沉浸、三键和 RESIZE/覆盖模式，图标可辨、无黑带和双重 IME，独立壳无宿主类 |
| V08-08 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*ScreenCaptureResultContractTest"`；API 34–36 自有测试页显式授权、取消、旋转重建、服务超时 | 每次意图最多一次授权呈现和一次结果消费；服务确认就绪才取投影，拒绝或超时无残留，旧回执不改新会话，无敏感值留存 |

### 可核验源码摘录

#### F08-01 · ReaderHostAiChatActivity 的 showModelConfig 分支

`apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:109-114`

```kotlin
                    window.setSoftInputMode(
                        if (showModelConfig) {
                            WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE
                        } else {
                            WindowManager.LayoutParams.SOFT_INPUT_ADJUST_NOTHING
                        }
```

模型表单和会话用不同窗口策略。回跳聊天验收要进 else 分支，分别检查经典输入、局部避让和终端模式。

#### F08-01 · ReaderHostAiChatContent 的 CompositionLocalProvider

`apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:412-417`

```kotlin
                Box(Modifier.weight(1f).fillMaxSize()) {
                    CompositionLocalProvider(
                        LocalIsCurrentScreen provides true,
                        LocalKiyoriAiHostSystemBackEnabled provides !isAiDrawerOpen,
                        LocalTopBarActions provides { actions -> topBarActions = actions },
                    ) {
```

此处提供前台、返回和顶栏上下文，没有在该容器上承担底部避让。还需对照内层聊天选择的全局 IME 策略，单凭窗口模式不能判定遮挡。

#### F08-02 · AppContent 的 navigationBarsPadding

`apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:427-432`

```kotlin
                modifier = Modifier
                    .padding(innerPadding)
                    .consumeWindowInsets(innerPadding)
                    .navigationBarsPadding()
                    .then(
                        if (applyOuterImePadding) {
```

导航避让在外层 IME 条件之前。验收须量出父层实际消费量，已被 innerPadding 消费的部分只算一次。

#### F08-02 · imeTranslationYPxProvider

`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1109-1113`

```kotlin
                if (latestShouldUseChatLocalImeHandling) {
                    imeInsets.getBottom(density).coerceAtLeast(0).toFloat()
                } else {
                    0f
                }
```

局部模式读取 IME 底边，关闭该模式时返回零。同一窗口且底部已占位时核对总位移与两者较大值，浮动键盘需分测。

#### F08-03 · WebSessionUserscriptEditorPage 的 CodeEditor

`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt:232-237`

```kotlin
                        readOnly = editor.isFormatting || editor.isApplying,
                        showSymbolBar = imeVisible,
                        symbolBarHeight = 38.dp,
                        showScrollHandle = true,
                        editorRef = { value -> nativeEditor = value },
                        modifier = Modifier.weight(1f),
```

键盘可见时才显示 38dp 符号栏。需在此覆盖页核对整条操作区和末行光标的可见范围，不能只验收无键盘页脚。

#### F08-04 · KiyoriDraggableBottomDrawer 的 contentViewportHeight

`apps/android/src/main/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawer.kt:382-385`

```kotlin
                                .height(contentViewportHeight)
                                .navigationBarsPadding()
                                .imePadding(),
                        content = content,
```

抽屉内容已处理导航和键盘。横向挖孔超出导航边及容器留白时，另核最外侧按钮命中区域。

#### F08-04 · KiyoriFloatingCapsuleBottomBar 的 windowInsets

`apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:309-312`

```kotlin
internal fun KiyoriFloatingCapsuleBottomBar(
    modifier: Modifier = Modifier,
    windowInsets: WindowInsets = WindowInsets.navigationBars.only(WindowInsetsSides.Horizontal + WindowInsetsSides.Bottom),
    horizontalMargin: Dp = KiyoriBottomBarGeometry.floatingHorizontalMargin.dp,
```

默认横边取自导航栏。显式传入联合安全区或已有充分外边距的调用须分开判定。

#### F08-05 · upSystemUiVisibility 的 WindowInsetsController

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1957-1960`

```kotlin
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            window.insetsController?.run {
                if (toolBarHide && ReadBookConfig.hideNavigationBar) {
                    hide(WindowInsets.Type.navigationBars())
```

R 起可进入控制器分支。核验时需覆盖菜单显隐与隐藏导航偏好组合。

#### F08-05 · upSystemUiVisibility 的 systemUiVisibility

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1985-1988`

```kotlin
        if (ReadBookConfig.hideStatusBar && toolBarHide) {
            flag = flag or View.SYSTEM_UI_FLAG_FULLSCREEN
        }
        window.decorView.systemUiVisibility = flag
```

旧掩码赋值位于条件之外，前面的 R 分支也会继续到达。静态证据支持同次调用存在两条写路径，图标是否闪变待设备验证。

#### F08-06 · createUiElement 的 bounds 转换

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:269-272`

```kotlin
                val matchResult = coordsPattern.find(it)
                if (matchResult != null) {
                    val (left, top, right, bottom) = matchResult.destructured
                    Rect(left.toInt(), top.toInt() - statusBarHeight, right.toInt(), bottom.toInt() - statusBarHeight)
```

上下边共减一个栏高，左右边直接取节点值。比对源屏幕和目标窗口实测原点后再判错位，不能由此断定虚拟屏路径活跃。

#### F08-07 · DocumentWindowStyle 的系统栏颜色

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt:117-122`

```kotlin
            it.setBackgroundDrawable(background.toDrawable())
            @Suppress("DEPRECATION")
            it.statusBarColor = android.graphics.Color.TRANSPARENT
            @Suppress("DEPRECATION")
            it.navigationBarColor = android.graphics.Color.TRANSPARENT
            WindowCompat.getInsetsController(it, it.decorView).apply {
```

窗口背景与透明栏色分别设置，随后调控制器。按系统版本、窗口类型和实际底色核对图标对比度，保留上游只读边界。

#### F08-08 · ScreenCaptureActivity.onCreate

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:37-39`

```kotlin
        // Check if we already have permission (optional, but good practice if we stored it)
        // For now, simple flow: always request.
        startActivityForResult(mediaProjectionManager.createScreenCaptureIntent(), REQUEST_CODE_CAPTURE)
```

创建路径直接申请，未按重建分支区分。检查旋转时同次请求只启动一次，保留既有组件身份。

#### F08-08 · ScreenCaptureActivity.onActivityResult 中的 isReady

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:64-67`

```kotlin
                        if (isReady || elapsed >= timeoutMs) {
                            try {
                                MediaProjectionHolder.mediaProjection =
                                    mediaProjectionManager.getMediaProjection(resultCode, data)
```

延迟回调在服务就绪或超时后尝试取投影。后续有异常清理，仍需确认旧实例回调不会提交到新一轮授权。
