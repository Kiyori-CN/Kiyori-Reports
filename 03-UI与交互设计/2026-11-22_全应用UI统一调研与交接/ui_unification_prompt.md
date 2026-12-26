# 下轮任务提示词：Kiyori 全应用 UI 与功能统一完善

> 使用方法：把本文件从“任务”一节开始的全部内容作为新对话的第一条消息发送。
> 调研基线：`main@3b86387c9`（2026-11-22）。下文数字是当时的静态统计，开工时先复核。

---

## 任务

你接手 Kiyori（原生 Android，Kotlin + Jetpack Compose）的全应用 UI 与功能完善轮次。目标：

1. 统一规范整个软件的 UI 风格，做到美观、现代、一致：所有页面和子页面，包括弹窗、底部抽屉、侧抽屉、菜单、搜索框、输入框、图标、按钮、复选框、单选、开关、滑块、标签、列表行、卡片、空态、加载态、错误态和顶底栏。
2. 覆盖全部模块：软件首页、负一屏、AI 首页与对话页、浏览器、工具箱（目录和每个工具）、文件管理、设置（Kiyori 设置和沿用的 Operit 设置页）、扩展/市场、悬浮窗、引导页、工作流、记忆库、文档、音乐、播放器、番剧、哔哩哔哩、相机、扫码等。
3. 工具箱里很多工具页的 UI 和功能都不够好，要逐个把 UI 和功能完善到可用、好用，并修复发现的 bug。
4. 主动找 bug 和优化点，先规划再实施；全部完成后提交并推送到 `main`。

用中文汇报。

---

## 一、工作合同与环境（必须先读）

1. 先读仓库根 `AGENTS.md`、`CONTEXT.md`，再读：
   - `docs/doc-src/architecture/material_design_system.md`（现行设计系统合同，本轮的规范基线）
   - `docs/doc-src/architecture/kiyori_material_surfaces.md`（表面、遮罩、窗口 dim）
   - `docs/doc-src/architecture/kiyori_iconography.md`（图标与功能色）
   - `docs/doc-src/decisions/0003_ui_design_source_hierarchy.md`（设计来源层级）
   - `docs/TODO/ui_style_unification/index.md` 及其 `01_full_inventory.md`、`02_module_coverage.md`、`entry_inventory.csv`（248 个入口）、`page_inventory.csv`（865 个 Compose 声明候选）
   - `docs/TODO/toolbox_refinement/index.md`（工具箱前六轮记录）
2. 构建环境：Claude 运行在 Windows 上的 Debian VM 中。仓库 `/d/10_Project/Kiyori` 就是 Windows 的 `D:\10_Project\Kiyori`。
   - VM 里没有 JDK 和 Android SDK。Gradle、git 提交推送、文档检查都用 `mcp__computer__run_command`（PowerShell 5，默认 cwd 是仓库）执行。
   - 在 VM 中递归 grep 整个源码树会超过 2 分钟。全局搜索一律在 Windows 侧用 `rg`（`D:\01_Environment\Tools\ripgrep\current\rg.exe`，已在 PATH）。
   - 长任务：`run_command(background=true)` + `command_job(wait_seconds=50)` 轮询。Gradle 输出写到日志再过滤：
     `cmd /c "gradlew.bat :app:assembleDebug --no-daemon --console=plain > %TEMP%\kiyori_build.log 2>&1"`，
     过滤 `Select-String -CaseSensitive -Pattern "^e: |^BUILD |What went wrong"`。
   - 定向单测：`gradlew.bat :app:testDebugUnitTest --tests <FQCN>`，结果看
     `build\android\app\test-results\testDebugUnitTest\TEST-<FQCN>.xml` 的 `tests/failures/errors`。
   - 编译约 3 分钟。先批量完成一个模块的改动再编译，编译期间并行写测试和文档。
   - 中文输出前执行 `[Console]::OutputEncoding=[Text.Encoding]::UTF8`，命令用 `;` 连接。
   - VM 侧 git 会把 `libraries/terminal` 显示为假改动，以 Windows 侧 git 为准。
3. 修改代码用 Read/Edit/Write 或 python 精确替换，严禁用 PowerShell 编辑代码文件。
4. 规则：不新增回退、降级或静默兜底；复用唯一状态 owner；不改包名、持久化格式、偏好键、路由 ID；不升级依赖；不改版本号；`libraries/terminal` 子模块独立交付，本轮不改；阅读模块 `libraries/reader` 通过 `ReaderDesign` 注入宿主主题，只改注入侧和宿主组件。
5. 模拟器：AGENTS 规定非必要不用 MuMu。本轮是视觉统一任务，像素级验收属于必要场景。开工时用一次 AskUserQuestion 问用户是否允许用 MuMu/真机 adb 截图做逐页验收；未获允许时，所有视觉结果标 `verification_pending`，不得声称“已像素对齐”。
6. 规模管理：任务极大，上下文会被压缩。开工后立刻在 `docs/TODO/ui_style_unification/index.md` 顶部新建 `## 2026-11-xx 全应用 UI 统一第二轮` 一节，写清目标、范围、模块顺序和逐模块状态表。每完成一个模块就回填，保证中断后可续做。
7. 不要每改一页就编译。建议按模块批次实施：每批改完 → 编译 + 定向单测 → 本地提交（不推送）→ 下一批；最后统一跑完整验证并推送。用户要求“最后全部提交推送”，中间可以分模块本地提交，便于回滚。

---

## 二、已完成的代码调研（基线 `3b86387c9`）

### 2.1 源码规模（`apps/android/src/main/java/com/kiyori`）

| 目录 | 文件 | 行数 | 说明 |
| --- | --- | --- | --- |
| `app/` | 69 | 25k | Shell、导航、Kiyori 设置页（`app/ai/shell`）、首页（`app/shell`） |
| `feature/` | 776 | 221k | 各功能 UI |
| `runtime/` | 543 | 180k | 运行时（一般不动 UI） |
| `ui/` | 97 | 27k | 共享组件 `ui/components`、markdown、DSL 渲染 |
| `design/theme` | 24 | 1.5k | 主题与令牌 |
| `integration/` | 47 | 9.6k | 引导页、图片生成 chrome、阅读 chrome |

`feature/` 子模块行数：chat 56k、settings 37k、extensions 23k、browser 22k、toolbox 14k、documents 12k、files 9k、floating 7.8k、workflows 6.6k、knowledge 5.4k、anime 5.2k、demo 4.3k、player 3.6k、assistant 2.3k、camera 2.3k、bilibili 2k。

### 2.2 现有设计系统（复用，不另建平行主题库）

- 令牌：`design/theme/KiyoriUiTokens.kt`
  - `KiyoriUiShapes`：card 16、control 12、field 12、dialog 28、sheet 顶部 28。
  - `KiyoriLayoutTokens`：页边距 16、分组 12/24、表单最大宽 840、触控 48。
  - `KiyoriMaterialShapes`：4/8/12/16/28 的形状阶梯。
  - `rememberKiyoriUiTokens()`：语义色。
- 表面：`KiyoriSurfaceTokens.kt`（groupedPage/card/popup/sheet/outline/modalScrim、遮罩透明度）。
- 主题投影：`KiyoriSettingsTheme`（`LocalKiyoriSettingsColors`）、`KiyoriToolboxTheme`、`KiyoriBrowserTheme`、`KiyoriSemanticColors`（`KiyoriSemanticTone`）。
- 功能色：`KiyoriIconColors.kt` 的 `KiyoriIconRole`（约 36 个角色，含浅深两套）和 `kiyoriIconRole(name)` 图形→角色映射；图形入口 `ui/common/icons/KiyoriActionIcons.kt`。
- 共享组件（`ui/components`）：
  - 抽屉：`KiyoriModalBottomDrawer`（模态底抽屉宿主）、`KiyoriDrawerScaffold`（抽屉标题/尾部骨架，19 处使用）、`KiyoriDraggableBottomDrawer`、`KiyoriModalSideDrawer`、`KiyoriModalNavigationDrawer`、`KiyoriDrawerTitle`、`KiyoriDrawerFooter`。
  - 弹窗：`KiyoriModalDialog`（仅 3 处使用）、`KiyoriDialogOwnsScrim`、`ErrorDialog`。
  - 搜索与输入：`KiyoriSearchField`、`KiyoriSearchHistory`、`KiyoriCompactTextField`、`ToolboxAwareTextField`、`settings/SettingsTextField`。
  - 页面：`settings/KiyoriCollapsingSettingsPage`（28 处）、`settings/KiyoriSettingsWorkspacePage`、`CustomScaffold`（旧，18 处，13 个文件）。
  - 工具：`ToolboxForm` / `ToolboxSection` / `ToolboxTextOutput`（`ToolboxWorkbench.kt`），只有 3 个工具在用。
  - 状态与徽标：`KiyoriStateMessage`（只有 5 处）、`KiyoriLoadingIndication`、`KiyoriStatusBadge`、`KiyoriSemanticIconBadge`、`KiyoriSettingsIconBadge`。
  - 其他：`KiyoriToolbarAction`、`KiyoriTopBarActions`、`KiyoriBottomBar`、`KiyoriScrollHandle`、`KiyoriFilterExpansion`。
- 设置行组件（在 `app/ai/shell/KiyoriSettingsUi.kt`，非 `ui/components`）：`KiyoriSettingsGroupSection`、`KiyoriSettingsRow`（NAVIGATION/TOGGLE）、`KiyoriSettingsDivider`、`KiyoriSettingsSelectionSheet`、`kiyoriSettingsOutlinedTextFieldColors()`。
- 浏览器菜单徽章：`feature/browser/WebSessionBrowserMenuColors.kt` 的 `WebSessionBrowserMenuIconBadge(role=…)`。
- 静态盘点脚本：`tools/design/page_inventory.py`、`color_inventory.py`、`icon_inventory.py`。

### 2.3 不一致热点（全仓静态命中，`*.kt`）

| 模式 | 命中 | 文件 | 含义 |
| --- | --- | --- | --- |
| `AlertDialog(` | 350 | 171 | 原生弹窗。没有统一的确认/危险/输入弹窗组件，按钮顺序、危险色和文案各不相同 |
| `OutlinedTextField(` | 312 | 94 | 原生输入框，颜色、圆角、密度不一致 |
| `RoundedCornerShape(` | 674 | 183 | 手写圆角，绕过 `KiyoriUiShapes` |
| `Color(0x` | 393 | 36 | 硬编码色值；媒体覆盖层、相机、图谱属于合理例外 |
| `fontSize =` / `N.sp` | 348 / 353 | 92 / 79 | 绝对字号，违反“不能覆盖用户字号”合同；终端、代码、阅读正文除外 |
| `Toast.makeText` | 276 | 79 | 反馈方式不统一，合同要求简短反馈用 Snackbar |
| `CustomScaffold(` | 18 | 13 | 旧骨架 |

按区域分布（AlertDialog / OutlinedTextField / Switch / RoundedCornerShape / Toast）：
- `feature/settings`：68 / 62 / 47 / 160 / 42，最严重。
- `feature/chat`：27 / 16 / 9 / 138 / 21。
- `feature/extensions`：39 / 47 / 9 / 49 / 29。
- `feature/workflows`：13 / 39 / 6 / 7 / 0。
- `feature/browser`：15 / 33 / 7 / 47 / 43。
- `app`：36 / 25 / 5 / 27 / 43。
- `feature/toolbox`：33 / 0 / 7 / 14 / 4。
- `feature/files`：30 / 32 / 2 / 5 / 3。
- `feature/documents`：31 / 10 / 5 / 4 / 0。

各模块最大的 UI 文件（优先审阅）：
- 设置（Operit 沿用）：`ModelPromptsSettingsScreen` 3468 行、`ThemeSettingsCoreSections` 2798、`ChatHistorySettingsScreen` 2129、`ModelApiSettingsSection` 2043、`CharacterCardDialog` 1801、`ChatBackupSettingsScreen` 1656、`ModelConfigScreen` 1613、`ModelParametersSection` 1354、`FunctionalConfigScreen` 1066、`ContextSummarySettingsScreen` 1027、`GlobalDisplaySettingsScreen` 965。
- Kiyori 设置：`KiyoriNetworkProxySettingsPage` 2340、`KiyoriAdBlockSettingsPage` 1831、`KiyoriBrowserSettingsPage` 1224、`KiyoriAssistantExperienceSettingsPages` 892、`KiyoriPlayerSettingsPage` 788、`KiyoriBrowserPasswordManagerPage` 661、`KiyoriDownloadSettingsPage` 577、`KiyoriSettingsHomePage` 559。
- AI 对话：`AgentChatInputSection` 3246、`ChatHistorySelector` 2897、`AIChatScreen` 2207、`ClassicChatSettingsBar` 1842、`ChatArea` 1568、`ConversationDetailsScreen` 1545、`ChatScrollNavigator` 1233、`BubbleUserMessageComposable` 1024、`ExportDialogs` 897。
- 浏览器：`WebSessionBrowserScreen` 1748、`WebSessionUserscriptSheet` 1589、`WebSessionDownloadDrawer` 1292、`WebSessionPageSourceEditor` 1194、`WebSessionBrowserTopBar` 1007、`WebSessionBookmarkSheet` 974、`WebSessionNetworkLogSheet` 932、`WebSessionHistorySheet` 762、`BrowserReaderScreen` 714。
- 扩展/市场：`MCPConfigScreen` 1863、`ArtifactPublishScreen` 1326、`UnifiedMarketDetailScreen` 1295、`PackageManagerScreen` 1192、`UnifiedMarketScreen` 1110、`SkillConfigScreen` 1050、`PackageDetailsDialog` 1046、`PackageEnvironmentVariablesSheet` 1043。
- 文件管理：`FileManagerScreen` 925、`FileManagerCategoryScreen` 456、`components/*`。
- 首页与 Shell：`KiyoriAppShell` 1236、`KiyoriSoftwareHome` 754、`KiyoriPrimaryNavigation` 373、`KiyoriAiDrawer` 252、`KiyoriMinusOnePage`、`KiyoriDataCleanupPage`（上一轮新增）。
- 悬浮窗：`FloatingChatWindowScreen` 1348、`BottomControlBar` 957、`FloatingScreenOcrScreen` 815、`FloatingFullscreenScreen` 616。
- 引导：`integration/ai/onboarding/KiyoriOnboardingScreen` 1947。
- 工作流：`WorkflowDetailScreen` 2323（29 个 OutlinedTextField）、`WorkflowListScreen` 992、`ScheduleConfigDialog` 466。
- 记忆库：`GraphVisualizer` 1184、`MemoryLibrarySettingsSheet` 541、`MemoryScreen` 452、`dialogs/*`（5 个原生 AlertDialog 文件）。

### 2.4 工具箱目录与工具页现状

目录来源：`feature/toolbox/ToolboxCatalog.kt`（`buildToolboxCatalog` 与 `presentations` 映射），路由注册在 `app/ai/screens/ScreenRouteRegistry.kt`，目录页 `feature/toolbox/ToolboxPage.kt` 和 `ToolboxToolList.kt`，分组编辑在 `ToolboxGroupEditor/Manager/MoveToolsDrawer/ColorPicker`。分类：CONTENT 内容、TEXT 文本、IMAGE 图片、AI、DEVELOPMENT 开发、DEVICE 设备、EXTENSION 扩展。

| 工具 | entryId / 入口 | 主要源码 | 现状与问题线索 |
| --- | --- | --- | --- |
| 文档 | `kiyori.document_workbench` | `feature/documents/*`（78 文件） | 31 处 AlertDialog；`DocumentViewerScreen` 735、`DocumentWindowsScreen` 5 个弹窗 |
| 音乐 | `kiyori.music` | `feature/toolbox/music/*` | 页面拆分细，需统一抽屉与设置样式 |
| 阅读 | `kiyori.reading` | `libraries/reader` + `integration/reading` | 通过 `ReaderDesign` 注入，只改注入侧 |
| 番剧 | `toolbox.anime` | `feature/anime/*`（38 文件） | 19 处 AlertDialog、18 处 OutlinedTextField；`AnimeScreen` 667、`AnimeSync` 389 |
| 哔哩哔哩 | `toolbox.bilibili`（及 `_library`/`_bangumi`） | `feature/bilibili/*` | 卡片较规范；需与番剧统一媒体卡片与详情页 |
| 音视频处理 | `toolbox.ffmpeg_toolbox` | `screens/ffmpegtoolbox` | 已用 ToolboxForm，功能单薄（仅命令构建），需补常用预设、进度、结果操作 |
| 网页打包 | `toolbox.html_packager` | `screens/htmlpackager` 396 | 需检查流程引导与导出结果呈现 |
| 图片生成 | `toolbox.anima_local_generation` | `NightmareLauncher` + `integration/imagegeneration` | 外部工作台，只统一 chrome |
| 图片拼接/缩小/放大 | `toolbox.image_stitch/compress/upscale` | `screens/imageprocessing` 435 | 用了 ToolboxSection，2 个弹窗 |
| 记忆库 | `toolbox.memory_library` | `feature/knowledge/*` | 弹窗多；图谱有硬编码色值（属可视化，可保留但需适配深色） |
| 文本转语音 | `toolbox.text_to_speech` | `screens/texttospeech/TtsWorkbenchScreen` 145 | 2 个原生弹窗 |
| 语音转文字 | `toolbox.speech_to_text` | `screens/speechtotext` 255 | 2 个弹窗，用 Toast |
| 默认助手 | `toolbox.default_assistant_guide` | `DefaultAssistantGuideScreen` 427 | 3 个手写 Card，引导页样式旧 |
| 模型服务商 | `toolbox.token_config` | `feature/token/*` | WebView 页加 UrlConfigDialog |
| AutoGLM 配置 / 手机自动化 | `toolbox.auto_glm_one_click` / `auto_glm_tool` | `screens/autoglm` | OneClick 495 行，手写卡片 |
| 命令终端 | `toolbox.terminal` | 子模块 `libraries/terminal` | 本轮不改子模块 |
| 命令执行器 | `toolbox.shell_executor` | `ShellExecutorScreen` 693 | 手写 16/8dp 圆角卡片、`.sp`、2 个弹窗；需要历史、收藏命令、输出复制与清空等体验 |
| 界面调试 | `toolbox.ui_debugger` | `uidebugger/*`（1100+ 行） | 多个手写 Card，`.sp` |
| 日志控制台 | `toolbox.logcat` | `screens/logcat/*` | 需筛选、级别色、搜索、导出体验统一 |
| 性能诊断 | `toolbox.runtime_performance` | `RuntimePerformanceScreen` 174 | 已用 ToolboxForm |
| 数据库工具 | `toolbox.sql_viewer` | `sqlviewer/*`（1200 行） | 表格、查询计划与结果需重新设计 |
| 工具测试 | `toolbox.tool_tester` | `ToolTesterScreen` 353 | 用旧 `CustomScaffold` |
| 应用权限管理 | `toolbox.app_permissions` | `AppPermissionsScreen` 1545 | 最大的单文件工具；旧 `CustomScaffold`、手写圆角、`.sp` |
| 幻象进程限制 | `toolbox.process_limit_remover` | `processlimit/*` | 2 个弹窗 |
| 插件工具 | SSH 连接、连接电脑、连接 Kiyori、对话上下文、QQ 机器人、世界书、OpenAI 搜索 | ToolPkg Compose DSL（`ui/common/composedsl/*`） | 只统一 DSL 渲染器映射到宿主组件，插件内容由插件持有 |

额外：`feature/demo`（4.3k 行，`ShizukuDemoScreen` 等）先确认是否仍可达再决定是否纳入；`StreamMarkdownDemo` 属于调试页。

---

## 三、统一规范（先定规范与组件，再迁移页面）

在 `material_design_system.md` 的基础上，把下面内容写成可执行规范，并补齐共享组件。新组件放在 `ui/components`（设置专用的放在 `app/ai/shell/KiyoriSettingsUi.kt` 或迁到 `ui/components/settings`），不建第二套主题。

1. 页面骨架
   - 一级根页：白色 `surface` 顶栏 + `groupedPage` 画布；顶部安全区由 `KiyoriStatusBarSurface` 或宿主绘制一次。
   - 设置类子页：统一 `KiyoriCollapsingSettingsPage`。
   - 工具页：新增或扩展统一工具页骨架，包含标题、返回、顶栏动作槽 48dp，正文为 `ToolboxForm` 或列表，结果区明确，替换 `CustomScaffold`。
2. 弹窗：在 `ui/components` 新建统一 `KiyoriAlertDialog` 一族：
   - 普通确认、危险确认（确认按钮 error 色，文案写清后果）、单行/多行输入、单选列表、信息/错误详情（可复制）。
   - 统一 28dp 圆角、标题与正文 Typography、按钮顺序（取消在左、确认在右）、加载中禁用按钮与防重复提交。
   - 逐步替换 350 处 `AlertDialog(`。复杂业务弹窗保留结构，只换骨架。
3. 底部抽屉：统一走 `KiyoriModalBottomDrawer` + `KiyoriDrawerScaffold`（标题、关闭、固定尾部操作区）。禁止直接使用 `ModalBottomSheet`。
4. 输入框：统一 `KiyoriCompactTextField` 或统一的 OutlinedTextField 颜色、圆角 12、标签、错误与辅助文本。搜索统一 `KiyoriSearchField` + `KiyoriSearchHistory`。
5. 选择控件：Checkbox / RadioButton / Switch / Slider 统一颜色（accent）、整行可点（`toggleable`/`selectable` + Role），最小 48dp 命中区。参考 `KiyoriSettingsRow` 与 `KiyoriDataCleanupPage` 里的 `KiyoriCleanupRow`。
6. 按钮层级：首要 Filled、次级 Tonal、次要 Outlined/Text、危险 error 色；圆角统一 `KiyoriUiShapes.control`；加载态内嵌进度。
7. 列表与卡片：相关内容优先用分组 + 间距，不为每行加卡片；卡片 16dp、`surfaceContainerLow`；行高至少 48dp，图标 20–24dp，用 `KiyoriIconRole` 徽章。
8. 状态：空态、加载、错误统一用 `KiyoriStateMessage` / `KiyoriLoadingIndication`，区分“未配置 / 无内容 / 无匹配”并给出动作。简短反馈用 Snackbar（宿主提供 `SnackbarHostState`），只在没有宿主（悬浮窗、Service）时保留 Toast。
9. 文字：移除业务页的绝对 `fontSize`/`.sp`，改用 Typography 角色。终端、代码、阅读正文、播放器字幕、图谱标签为例外，需写明原因。
10. 颜色：业务页禁止新增 `Color(0x…)`，使用主题与 `KiyoriIconRole`/`KiyoriSemanticTone`。媒体覆盖层、相机、播放器、图谱为例外，但必须适配深色。
11. 图标：功能入口用 `KiyoriActionIcons` 和功能色；同一功能全应用同一图形与颜色。
12. 无障碍与适配：对比度 4.5:1；`contentDescription`；大字体不裁切；IME 不遮挡；横屏和宽屏限制表单宽度 840dp。

每新增一个共享组件，都配一个 JVM 单测或 Compose 布局测试（参考现有 `KiyoriSettingsPagesTest`），并更新 `material_design_system.md`。

---

## 四、执行顺序

阶段 0：基线
- 在 Windows 侧执行 `git status`、`git log -3`，确认从干净的 `main` 开始。
- 重跑 `tools/design/page_inventory.py`、`color_inventory.py`、`icon_inventory.py`（用项目 `.venv`），刷新清单与本提示中的统计。
- 在 UI 专项 index 建立本轮状态表。
- 视觉验收方式问用户一次（见第一节第 5 条）。

阶段 1：规范与共享组件
- 完成第三节的组件补齐与文档，先在 2–3 个页面试点：负一屏清理页、一个工具页、一个设置页。

阶段 2：按模块迁移与完善。每个模块都做“UI 统一 + 功能走查 + bug 修复”，顺序如下：
1. Shell 与首页：软件首页、负一屏、底栏、AI 左抽屉、全屏搜索、历史/书签/下载抽屉。
2. 设置：Kiyori 设置首页与全部子页（网络代理、广告拦截、浏览器、播放器、下载、密码、存储路径等），再到沿用的 Operit 设置页（模型配置/API/参数、提示词、主题、聊天历史、备份、功能配置、上下文摘要、全局显示、角色卡等）。这是最大批次，按文件分子批。
3. 工具箱：目录页（网格/列表、分组编辑、搜索、长按菜单）和第 2.4 节的每个工具。每个工具先走一遍真实使用流程，列出功能缺口（参数校验、进度与取消、结果复制/分享/保存、历史记录、空态与错误恢复），再改 UI。
4. 文件管理：首页、浏览、双栏、分类、搜索、压缩包、复制移动、图片查看、右键菜单。
5. 浏览器：顶栏、菜单、书签/历史/下载/脚本/网络日志/插件各抽屉、阅读模式、页面源码编辑器、网页元素覆盖层。浏览器允许中性 chrome，但控件规范一致。
6. AI 对话：对话页、输入区（Agent/Classic 两种）、历史选择器、消息气泡、工具结果卡片、导出弹窗、会话详情、滚动导航。
7. 扩展与市场、MCP、Skill、包管理与环境变量。
8. 其他：悬浮窗、引导页、工作流、记忆库、文档、音乐、播放器面板、番剧、哔哩哔哩、相机、扫码、权限页。

阶段 3：全局复查
- 重跑静态统计，对比第 2.3 节，给出前后对照。
- 剩余的硬编码项逐项写明保留理由。

---

## 五、验证与交付

1. 每个批次：编译通过 + 受影响定向单测通过。修改行为时补单测（导航状态、纯函数、组件参数）。
2. 文档：修改的合同同步到权威文档（设计系统、表面、图标、各模块契约、user-guide 中逐控件说明）；README 默认不改。
   运行 `.\.venv\Scripts\python.exe -B ci\script\check_documentation.py --base <本轮起点SHA>` 到 0 个问题；新增或移动文档时加 `--write-catalogs`。
3. 收尾：串行执行 `gradlew.bat :app:assembleDebug --no-daemon --console=plain`，记录用时、APK 字节数和 SHA-256（`certutil -hashfile … SHA256`），回填到 TODO。
4. 提交：`git add` 精确路径（排除 `work/`、`build/`、凭据和子模块）。中文提交说明写在被忽略的 `build\commit_msg.txt`，内容包括改动、权威文档、验证命令、未验证边界和 Co-Authored-By 行，用 `git commit -F` 提交。推送 `main` 后核对 `git rev-parse HEAD origin/main` 与 `git ls-remote origin refs/heads/main` 一致。
5. 没有设备证据的视觉、手势、TalkBack、IME、OEM 系统栏项目，一律标 `verification_pending`，不得用构建成功代替 UI 验收。

## 六、最终汇报（中文）

- 每个模块：改了哪些页面和组件、修了哪些 bug、补了哪些功能。
- 静态统计前后对照表。
- 新增或调整的共享组件及其规范位置。
- 验证证据：单测数量、文档检查、APK 大小与哈希、提交 SHA 与远端核对。
- 剩余问题与 `verification_pending` 清单。
