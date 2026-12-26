---
id: "07"
wave: 2
title: "Design Token 收口、LiquidGlass 性能/一致性与对比度审计"
category: "UI 规范盲区、Design Token、现代 Android 交互体验"
scope: ["全仓 HEAD 文本与 *.kt", "apps/android/src/main/java/com/kiyori", "apps/android/src/compatibility", "libraries/reader/app", "libraries/webtoapp", "libraries/nightmare", "tools/shower"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-d-dsh-ui-gaps"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 2
  p2: 4
verification_pending_items: 6
---

# 07 Design Token 收口、LiquidGlass 性能/一致性与对比度审计

优先修复两条可由源码直接推导的呈现路径。减少透明时，聊天仍可能为根本不会绘制的玻璃清空气泡底色。题库错误题号的浅色配对只有 4.04 ∶ 1，暗色答案字母的两组配对更低。前者要同步背景和前景决策，后者要拆分同一种状态在底色、墨色上的职责。

## 1. 审计目标、范围、前置基线与扫描方法

- 根目录为 `F:\Project\Kiyori` 和 `F:\Project\Kiyori-Reports`。以总索引双 HEAD、双方 `AGENTS.md`、产品 `CONTEXT.md` 为准。只读检索父仓跟踪文本，含文档、模板和测试，不展开 terminal 的 gitlink。本文路径默认相对源码库。只交接打磨方案，不改产品，不建立另一套主题或新降级策略。
- 设计裁决依据为 `docs/doc-src/decisions/0003_ui_design_source_hierarchy.md:23`、`docs/doc-src/decisions/0003_ui_design_source_hierarchy.md:54` 与 `docs/doc-src/architecture/material_design_system.md:17`、`docs/doc-src/architecture/material_design_system.md:62`、`docs/doc-src/architecture/material_design_system.md:134`。主题偏好由应用根读取，设计层给语义角色，阅读走注入。普通文字 4.5 ∶ 1，必要图形与状态 3 ∶ 1。媒体、正文和聊天几何按领域契约处理。
- 已读报告库 `_catalog/20261226-wave0-dsh-ui-gaps.json:8` 及对应原件，基线 `68fc7760d` 的 92 项含滑杆、预览、聊天采样、阅读截断和工坊 FAB。D 图 `work/20261226-blueprint-d-ui-gaps/blueprint.md:12`、`work/20261226-blueprint-d-ui-gaps/blueprint.md:50` 已管原生组件与采样计划。A 图 `work/20261226-blueprint-a-subprocesses/blueprint.md:116`、`work/20261226-blueprint-a-subprocesses/blueprint.md:532`、`work/20261226-blueprint-a-subprocesses/blueprint.md:658` 已管解码、工坊采样域、省电监听、阅读生产者与消费者。同期 `work/full-audit-2026-12-26/reports/04_cross_process_fusion_and_chrome_sync.md:88` F04-03 管发布时序。上述问题仅复核，不再计分。本篇沿同一输入继续查最终填色、内容继承、无源图层、局部调色与令牌实际值。
- 可复算口径。用 `git grep -I -n -o -E '\bColor\(0x[0-9a-fA-F_]+|\bRoundedCornerShape\(' HEAD --` 逐次取路径、行、命中，再限 `'*.kt'`，按区分大小写的路径前缀分桶。严格色值另要求数字后立刻闭括号，简单圆角另用 `\bRoundedCornerShape\([0-9]+(\.[0-9]+)?\.dp\)`。分母由 `git grep -I -l -E '^' HEAD -- '*.kt'` 得出。不跨空白、注释或换行拼接，保留字符串与注释中的同形文本，非 AST，未覆盖别名、XML、十进制、动态颜色和隐式 Material 默认值。文件数按各列去重。全程仅 PowerShell、rg、git grep 静态阅读与算术。

## 2. 现状量化画像与热点分布

全仓直接找子串 `Color(0x` 和 `RoundedCornerShape(` 分别为 5,772、949 次。前者去掉方法名前缀（如 setTextColor）并要求十六进制数字后为 5,730 次 / 157 文件，后者为 949 次 / 292 文件。非 Kotlin 分别贡献 2,031 / 7 和 18 / 12，其中 `docs/TODO/icon_color_refinement/color_inventory.csv:78` 起就有 1,991 次颜色命中。仅 Kotlin 的前缀边界匹配为 3,701 次，排除 `apps/android/src/test/java/com/kiyori/feature/files/FileManagerSourceContractTest.kt:85`、`apps/android/src/test/java/com/kiyori/feature/files/FileManagerSourceContractTest.kt:99` 两条无数字的断言后，得到下表。

| HEAD Kotlin 分组 | 色值开头 次/文件 | 严格色值 次/文件 | 圆角构造 次/文件 | 单个数字 dp 次/文件 |
| --- | --- | --- | --- | --- |
| apps/android/src/main/java/com/kiyori/design | 619/8 | 619/8 | 17/5 | 10/4 |
| apps/android/src/main/java 其余 | 891/73 | 885/73 | 141/41 | 108/29 |
| apps/android/src/main/assets/templates | 10/2 | 10/2 | 0/0 | 0/0 |
| apps/android/src/compatibility | 0/0 | 0/0 | 5/1 | 4/1 |
| libraries/reader/app/src/main | 1,258/27 | 1,258/27 | 154/84 | 119/69 |
| libraries/webtoapp/src/main | 0/0 | 0/0 | 55/7 | 0/0 |
| libraries/webtoapp/upstream | 592/13 | 592/13 | 412/97 | 243/62 |
| libraries/nightmare | 185/9 | 184/9 | 136/41 | 124/39 |
| tools/shower | 10/2 | 10/2 | 0/0 | 0/0 |
| apps/android 与 reader 的 src/test | 134/16 | 134/16 | 11/4 | 7/3 |
| 总计 | 3,699/150 | 3,692/150 | 931/280 | 615/207 |

8,328 个非空 Kotlin 文本中，两指标并集 396 文件。严格色值剔除 7 个按位合成表达式，例见 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeCharacterTools.kt:288` 的 swatch。圆角按不重叠顺序分为单值 dp 615（12、10、8dp 依次 128、100、85 次）、同一行 WtaRadius 189、其余同一行至首个右括号 119、无同行右括号 8。此处的 189 含上游。装包数量未知，`libraries/webtoapp/build.gradle.kts:35` 使用 generated/main，独立壳见 `settings.gradle.kts:57`，不把生成输入和覆盖文件相加声称为运行时控件数。

| 热点与角色 | 审计处置 |
| --- | --- |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/theme/AppAccent.kt:16` 311 处，`apps/android/src/main/java/com/kiyori/design/theme/KiyoriColorSchemes.kt:10` 209 处，`apps/android/src/main/java/com/kiyori/design/theme/KiyoriIconColors.kt:14` 156 处 | 上游输入、宿主色板及图标源分开看。阅读 `libraries/reader/app/src/main/java/io/legado/app/ui/theme/colorScheme/AugustColorScheme.kt:11` 所在目录有 12 文件各 94 处，共 1,128。存在定义不证明嵌入模式已选用。 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherTheme.kt:31` skyPalette 所在文件 110，`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/theme/EditorTheme.kt:45` DarkTheme 等 38，`apps/android/src/main/java/com/kiyori/feature/settings/components/ColorPickerDialog.kt:39` materialColors 所在文件 14 | 天气画面、语法关键字与色样按表达用途保留。文件内普通操作按钮仍按宿主规则，不能整文件放行。 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:120` 99，`apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayChrome.kt:114` 95 | 分开查状态配对和浮窗基础主题。色相有业务意义也要验证可读性。独立窗口里的视频遮罩和状态灯不计作普通正文。 |
| `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:456` 圆角 22，`libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:151` 19，`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:165` 13 | 控件角色和值要同时核对。音乐波形两处 1.5dp、气泡非对称与零圆角均有具体语义。 |

## 3. 制度性与根因诊断

**三条外观路径。** 先分清用户配置、是否能采样、最终画什么和子项读哪种前景。一个布尔值无法同时表达这四个问题。

| 位置与链路 | HEAD 的参数与分支 | 判定及反证 |
| --- | --- | --- |
| 主进程 `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:259` 从 appliedConfig 投影，`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:170` 写出，`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:271` 读入 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt:120` KiyoriLiquidGlassConfig 含启用、预设、底色百分比、模糊、折射高度与量、景深、色散、省电九项。默认开启、mist_frost、42/18/16/20、三布尔真。范围 0–70%、0–24、0–32、0–48dp。139 行旧预设精确元组迁移有条件，不能把所有 22% 当旧值。 | `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:92` 的实时条件为启用、未减少透明、API ≥33 且未同时启用省电减效和系统省电。121 行兄弟内容与浮层分开。167–185 行关闭或减透明直接返回修饰符，省电、低版本、无源走微霜。208–234 行实际 tint 最低 4%，配置 70% 的有效上界仍为 70%，折射还受短边 42% / 50% 限制。 |
| `:reader` 的 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:115` 与 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:288`，再到 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:194` | ReaderHostAppearance 构造默认与宿主一致。有效快照缺光学键时分别取 22/14/20/26，显式 61–70 被裁为 60，另三范围一致。宿主桥照抄九项，无法恢复截断。主屏 `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainScreen.kt:289`、同文件 551–552、700 行挂载并交给 `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:49`。 | 嵌入底栏最终委托宿主，消费侧可停实时效果，源仍可能挂载。阅读本地 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/topbar/TopBarLiquidGlass.kt:28` 检查源、API 和开关，35–67 行光学限制接近宿主，但 115 行 enabled 只看源与 API。阅读主源码未见读取省电字段作绘制判定，`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/ReaderSettingsPage.kt:101` 走该本地路径。并非每个阅读顶钮都走透镜，晨雾按钮另有实色分支。解码和省电接线留给 A 图。 |
| `:webtoapp` 由 `tools/webtoapp/integration.py:311` 生成进程标识。宿主 `apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:84` 首入、100 行广播、120 行 toGlobalAppearanceConfig，188 行注入 resolved | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:124` 重建九项并 normalized。工坊 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:468` 在 FloatingBackdropBox 内放 HorizontalPager，582 行 BottomBar。桥 `apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:286` 转共用采样容器，294 行底栏，370 行扩展 FAB。 | 整帧完整时工坊沿用主进程 0–70 和同一绘制策略，未找到独立 60 上限。传参相同不能保证每个 FAB 都有兄弟源。首页按钮所在层级的历史差异由 A 图处理。独立导出壳不参与以上路径。 |

**性能界限。** `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:48` 只以 SDK 判断支持。54–87 行每个在组合中的调用点记忆并按生命周期注册、释放省电监听，注册失败时没有动态通知保证，初读失败按 false。129 行生产者和 172 行消费者分别读取。静态未见这些入口按 RAM 或 GPU 分档，API 33+ 低配机仍可能启用全套效果，不能由此推断卡顿或要求擅增自动降级。已有短边、模糊阈值、无源分支和监听释放要保留。低端设备基准与省电切换须分别验证。

**Box 继承核对。** `apps/android/src/main/java/com/kiyori/design/theme/KiyoriTheme.kt:44` 在根提供 onBackground。深层 Box 默认继承最近的局部值，背景修饰符不改变该值。

- `apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:481` 玻璃 Box 显式提供 onSurface，与 529 行静态 Surface 一致。131 行还单独下发 item 色。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriTopBarActions.kt:108` 为动作行提供 iconInk，130 行是空背景。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt:365` 图标给 tint，543 行扩展按钮文字也给色。不能按缺少 provider 的 Box 数量报错。
- `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppFloatingActionButton.kt:112` 给内容提供 contentColor，等价于 121 行普通按钮。阅读 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/topbar/TopBarButton.kt:211` 合并胶囊仅下发合并状态，但 313、321 行显式给色，且 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/topbar/GlassTopAppBar.kt:95` 指定 actionIconContentColor。没有证据表明此处默认黑字。真正应审查的是背景与正文为兄弟、前景复用祖先的 AiAnswerBubble。

**WCAG 可复算样本。** 对不透明 sRGB，通道值除 255 得 c，c ≤ 0.04045 时取 c/12.92，否则取 ((c+0.055)/1.055)^2.4。亮度为线性通道加权 0.2126R + 0.7152G + 0.0722B。比值为 (较亮 + 0.05)/(较暗 + 0.05)，先判定再保留两位。下表均为静止、不叠加按压效果的代码色值，列顺序为文字 / 底色。不是设备采样。

| 实际文本 | 浅色配对与比值 | 深色配对与比值 |
| --- | --- | --- |
| 正确选项字母 | #FFFFFF / #1E7E5B，5.01 | #FFFFFF / #6FE0AE，1.62 |
| 错误选项字母 | #FFFFFF / #D93829，4.62 | #FFFFFF / #FF8A80，2.28 |
| 非当前正确题号 | #1E7E5B / #EAF7F1，4.55 | #6FE0AE / #153327，8.44 |
| 非当前错误题号 | #D93829 / #FDECEC，4.04 | #FF8A80 / #3D191B，6.80 |

字母使用 labelLarge / labelMedium，题号为可点 labelMedium。答案揭示后可能已不可编辑，字母作为答案索引仍有阅读价值。失活控件例外与真实语义另验，不判整页 WCAG 违规。玻璃还需考虑 `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:185` 微霜 alpha 0.55–0.94、202 行先绘内容再叠高光、214 行实时采样及色彩增强、模糊和折射。未经背景、图层顺序与局部像素验证，不为透明控件给固定比值。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F07-01 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:650`、`apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:169` | 减少透明时背景可能被清空，兄弟正文继续继承祖先色，深浅壁纸下存在可读性风险 | 画面分支晚于容器填色决策 | 中 | 需兼容设计，保留聊天独立开关 |
| F07-02 | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:756`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1222` | 暗色对错字母、浅色错误题号共三组低于 4.5 | 状态色同时充当底和字 | 低 | 否 |
| F07-03 | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppScaffold.kt:103`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadRouteScreen.kt:348` | 内容采样被明确关闭后仍创建内容源并与背景合并，实际成本待测 | 创建条件与挂载条件不同 | 中 | 需兼容设计，禁止重启网页采样 |
| F07-04 | P2 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaTokens.kt:69`、`apps/android/src/main/java/com/kiyori/design/theme/KiyoriUiTokens.kt:53` | 工坊声称严格对齐，卡与控件仍为 16/12dp，宿主两者均 14dp | 名称复用未核值 | 低 | 需兼容设计，壳模板独立 |
| F07-05 | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:578` | 歌单卡剪裁、容器和封面重复写 14dp，圆角维护可分叉 | 内容轮廓与通用卡边界混合 | 低 | 否 |
| F07-06 | P2 | `apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayOverlay.kt:439`、`apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt:228` | 两个独立浮窗取系统深浅，用户强制相反主题时与宿主有分歧条件 | 窗口根自行选主题 | 中 | 需兼容设计，保留独立窗口生命周期 |

**F07-01 的最小条件。** API ≥33，气泡框显示，LiquidGlass 打开，WaterGlass 关闭，无气泡图，开启减少透明。`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:359` 读取独立开关，1343–1346 行下发。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt:909`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:1543` 的 MessageItem、`apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleStyleChatMessage.kt:54` 和 68 行将控制量送到用户与 AI 气泡。

- `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:245` 未含减少透明判定，617 行 AiAnswerBubble 的 Box 以内层空 Surface 绘背景，639 行调用 liquidGlass，650 行选透明底并取消边线。655–656 行确有 provider，但 glass 时取 LocalContentColor.current，空 Surface 的前景不可能传给兄弟正文。`apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:284` 对增量限 4–60 并强制 enabled，随后 167–170 行因减少透明原样返回。即便 D 图完全停止采样，这一填色问题也独立存在。
- `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt:211` 的选择同样只看框、效果互斥与 API，478 和 619 行两套布局都选透明；`apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt:292`、329 行同类。反例是 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:227` 的 KiyoriComposerSurface 先排除减少透明，237 行用 chromeFallbackFill，283 行指定 onSurface。低版本、无框、WaterGlass、图片和单纯省电都不能直接套用上述复现条件。已有祖先底色可能仍然易读。

**F07-02 的可达性与反证。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:561` 解答展示与 571 行可编辑性分离，745–758 行按正确答案和已选错误分配状态。QbOptionRow 在 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:162`、169 行按明暗变换红绿，762、770 行却固定白字，826、834 行实际用到这两色。题号路径从练习页 418 行进入 PracticeJumpSheetContent，1219–1222 行优先当前题，再按对错配色，1237、1242、1249 行分别应用背景、点击和前景。错误浅色题号可交互，不能援用失活例外。仅改变红色会同时影响正确的亮底白字和暗底红字，必须按用途分角色。

**F07-03 至 F07-06 的裁决边界。** 阅读 `libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt:34` 按宿主设置投影 liquid 样式。AppScaffold 94、103、109 行建背景、内容和组合源，131 行仍挂背景，166 与 217 行对内容另判 disableContentSampling。RSS 路由 348 行和 `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/player/ReadAloudPlayerScreen.kt:163` 明确禁采。只证明多建持有者，不能推断网页被录制、出现闪烁或分配了固定显存。工坊 55 处 WtaRadius 中 Control 30、Card 13、IconPlate 6、Badge 4、Pill 和 Dialog 各 1。前两项 43 个引用应先复核语义，零散业务角色不可按数字映射。音乐 MusicDiscoveryPlaylistCard 的 578、579、585 行有三个几何来源。浮窗 `apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayChrome.kt:111` 明确声明独立 Window 色板，两个入口已经共享此函数。与 `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:204` 按 appliedConfig 解深浅不同，只有在实际系统配置与宿主解析相反时才显差异，不能把全部 95 项删掉。

## 5. 分阶段打磨与重构方案

每行列明独占写集，未列文件均只读。A 图 XA2 已含 AppScaffold，C 单作为其同文件增补合并给同一人，取消并发补丁。D 图保留采样端，04 保留发布端。先冻结接口样例再并行。

| 阶段及工单 | 独占写集（含拟新增测试） | 目标接口、验收收益与回滚 |
| --- | --- | --- |
| Phase 1 低风险快赢，A / F07-02 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QbContrastTest.kt` | 在 QbSemanticPalette 内增加纯函数 resolveResultColors(dark, correct)，分别返回 badgeFill、onBadge、tileFill、onTile。暗色取深墨，浅色错误题号取深红墨。复用到 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:1689`，保护当前题和草稿。回滚仅撤配对与引用。 |
| Phase 1，B / F07-05 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt` | 卡和点击裁剪共用 KiyoriUiShapes.card，封面从同一轮廓派生顶部两角，保留波形、渐变、媒体尺寸。回退该卡局部改动。 |
| Phase 2 核心治本，C / F07-03 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppScaffold.kt`、`libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/ReaderLayerPlanTest.kt` | 在 A 图实时资格之后做 planReaderLayers(eligible, disableContentSampling)，仅允许无源、背景单源、背景加内容三态。背景单源直接传背景，绝不挂正文，保留 Haze 限制。回滚仅恢复组合源创建，保留禁采。 |
| Phase 2，D / F07-01 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/style/ChatBubbleMaterial.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/components/style/ChatBubbleMaterialTest.kt` | 纯投影 resolveBubbleMaterial(frame, requestedLiquid, water, supported, reduceTransparency, colors)，一次返回实际材质、fill、ink、边线资格。减透明时沿现有实体角色配对，正文提供真实 ink。独立开关、图片优先级、WaterGlass 及无框语义不变。只省电或缺源仍按原微霜路径。三处消费者一并回滚。 |
| Phase 3 长尾清债，E / F07-04 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaTokens.kt`、`apps/android/src/test/java/com/kiyori/integration/webtoapp/WorkbenchShapeContractTest.kt` | 逐项核对 Card、Control 消费者，等义项改 14dp，修正注释。异义项单列，不把工坊库改成依赖 app。按图形角色撤回对应值。 |
| Phase 3，F / F07-06 | `apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayChrome.kt`、`apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayOverlay.kt`、`apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt` | 确认独立窗口主题契约。若要求跟随宿主，消费既有已提交配置计算极性，由设计层投影普通 surface/onSurface，HUD 专色保留。若明确跟系统，保留路径并锁定例外。回滚到独立色板，不触动会话和窗口释放。 |

## 6. 兼容性、风险与红线核对表

| 核对项 | 保护措施 |
| --- | --- |
| 状态与兼容协议 | 用户偏好仍由宿主持有，各进程消费既有快照。保留字段、键、revision、新旧缺键语义的兼容读取。阅读 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:252` 首先检查入口键与版本，空 Intent 不等价于缺个别光学键。所有建议只改呈现或无状态计算，不写回截断值，不增配表、数据库迁移或隐式降级。 |
| 进程及受保护身份 | 原生 Kotlin/Compose 与 Rust/JNI 边界保持。保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/` 的 Java/AIDL、JNI、native 协议、历史路由、`.operit/config.json`、BuildConfig.OPERIT_MARKET_COMPAT_VERSION。阅读不反依赖 app，nightmare 原 MainActivity、HarnessViewModel、执行器与命名空间不动，webtoapp:shell 独立，terminal 只读父仓引用。 |
| 输入和发布白名单 | 版本固定 0.1.0 / 1。保留 ObjectBox 版本和 UID 备份、Office / Ubuntu / FFmpeg / ONNX / Mihomo 离线能力、`apps/android/libs/office-runtime-arm64`、AAR、local.properties 与 work 历史证据。新克隆缺少本地输入不构成缺陷。不改根双语 README、许可证或 `docs/TODO/history/`。 |
| 回滚门槛 | 出现正文透底、点击裁剪不一致、采样包含自身、网页被采样、窗口退出后监听残留或重进程外观失配，即回滚对应单的呈现改动。保留已有禁采与用户偏好，不通过重置、换主题包或改协议掩盖失败。 |

## 7. 防退化制度与自动化守卫设计

- 既有 `apps/android/src/test/java/com/kiyori/design/theme/KiyoriDesignThemeTest.kt:125` 检查普通卡文和强调色，148 行检查图标。A 单从生产纯函数枚举两种极性 × 两种结果 × 两种载体，八格用未取整比值，失败输出角色、极性和两色。再覆盖 SELECTED、当前题、草稿和禁用分支，不能用设计层默认卡通过替代题库验证。
- D 单以减透明、独立开关、API、是否有框、WaterGlass、图片分别成对翻转。断言无绘制效果却清空应有底色的组合数为零。用故意相反的祖先内容色和无 tint 子图标验证 provider，仅对承载内容的槽位检查，空背景 Box 与明确颜色的子项豁免。C 单用假创建器计数，实时关闭为 0，禁采仅背景为 1，允许内容时两源及一次组合，重复重组不多建。
- E 单在宿主测试侧读取工坊公开角色或静态声明核值，禁止反向依赖。增量审查按路径、符号、用途、值记例外，识别别名与具名参数。对新增普通控件直接数字圆角或 RGB 先要求归口说明，对语法、调色、图表和非对称轮廓保留最小白名单。上游与模板只做差异清单，生成 DSL 回溯生成者。零新增针对确认的语义绕行，不以全文计数归零为目标。

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。命令供后续开发机使用，拟新增类需先落地。设备采样仅限隔离夹具，记录系统、GPU、刷新率、字体、深浅和电源模式，不留真实聊天或用户图片。

| 验证单元 | 状态 | 建议命令与场景 | 通过条件 |
| --- | --- | --- | --- |
| V07-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ChatBubbleMaterialTest"`，API 32/33+ 双色壁纸，用户、AI、Cursor，减透明切换 | 有框且请求液态玻璃时减透明分支底色可见，继承墨色与填色配对。显式无框、图片、WaterGlass、仅省电各走原契约。 |
| V07-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*QbContrastTest" --tests "*KiyoriDesignThemeTest"`，练习与题库索引、两种字号及强制深浅 | 八格普通文字均 ≥4.5，必要图形 ≥3。判题标记与可编辑语义仍可区分。 |
| V07-03 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*ReaderLayerPlanTest" --tests "*ReaderAppearanceAndLocaleSyncTest"`，阅读 RSS、朗读与普通列表交替 | 禁采正文及 Haze 无录制，无空内容源，正常页不丢背景。缺键与合法 0、60、61、70、越界 71 对照宿主，A 图修复后 61–70 不截断。 |
| V07-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkbenchShapeContractTest"`，在 320/600dp 复核工坊首页、构建页及音乐歌单 | 等义卡、控件按角色对齐，歌单点击裁剪、封面顶角与边线重合，波形及导出壳无变化。 |
| V07-05 | verification_pending | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后用隔离设备，`adb exec-out screencap -p > frame.png`（支持二进制重定向的终端）。系统与应用深浅交叉，开关浮窗、底栏、顶栏、扩展 FAB。壁纸极亮、极暗与高频纹理，底色 0/42/70 | 依契约核对窗口极性。以相同帧无字背景与实际前景核验最差配对，避开抗锯齿边沿。普通文 ≥4.5、必要状态 ≥3。单次截屏不覆盖滚动与动态透镜。 |
| V07-06 | verification_pending | API 32、低配及常规 API 33+，`adb shell dumpsys power` 记录状态，`adb shell perfetto -o /data/misc/perfetto-traces/kiyori07.perfetto-trace -t 20s sched freq gfx view am wm`。同页滚动三轮，切省电、减少透明、启用与省电减效。记录主壳、阅读、工坊进程名与同一快照 | 检查生产及消费计数、监听注册与注销、GPU 帧时间分位和丢帧。无资格时实时采样及透镜均为零，省电减效关闭时不误停，离窗无残留，恢复无双挂。同设备同刷新率对比改前改后，若 P95 或丢帧持续恶化须定位后再合入。 |

### 可核验源码摘录

#### F07-01 · AiAnswerBubble 的 Surface

`apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:650-652`

```kotlin
                    color = if (glass) Color.Transparent else backgroundColor,
                    border = if (glass) null else BorderStroke(0.75.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.42f)),
                ) {}
```

glass 分支撤底色和边线，Surface 的内容为空。第 655–656 行另行向兄弟正文提供前景，需连同实际祖先颜色一起核验。

#### F07-01 · Modifier.kiyoriFloatingLiquidGlass

`apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:167-171`

```kotlin
    val reduceTransparency = LocalKiyoriResolvedAppearance.current?.config?.reduceTransparency == true
    val normalized = glassConfig.normalized()
    if (!normalized.enabled || reduceTransparency) {
        return this
    }
```

减少透明时绘制修饰符原样返回。应在决定气泡底色前统一判断该条件，保留聊天独立开关和图片分支。

#### F07-02 · QbOptionVisualState.CORRECT

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:760-763`

```kotlin
            badgeBg = QbSemanticPalette.correctGreen,
            badgeBorder = QbSemanticPalette.correctGreen,
            badgeText = Color.White,
            bodyColor = QbSemanticPalette.answerText,
```

第 162 行的暗色绿底仍配白色字母。验收以选项字母的实际前景和底色成对复算。

#### F07-02 · QbOptionVisualState.WRONG

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:768-771`

```kotlin
            badgeBg = QbSemanticPalette.wrongRed,
            badgeBorder = QbSemanticPalette.wrongRed,
            badgeText = Color.White,
            bodyColor = if (isDark) Color(0xFFFFDAD6) else Color(0xFF4A1313),
```

错误字母同样用白色，正文另有深浅分支。第 169 行暗色红底不能拿正文的颜色代入。

#### F07-02 · PracticeJumpSheetContent 的 isCurrent

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1219-1222`

```kotlin
                val (bg, border, fg) = when {
                    isCurrent -> Triple(MaterialTheme.colorScheme.primary, MaterialTheme.colorScheme.primary, MaterialTheme.colorScheme.onPrimary)
                    slot.isCorrect == 1 -> Triple(QbSemanticPalette.correctGreenBg, QbSemanticPalette.correctGreenBorder, QbSemanticPalette.correctGreen)
                    slot.isCorrect == 0 -> Triple(QbSemanticPalette.wrongRedBg, QbSemanticPalette.wrongRedBorder, QbSemanticPalette.wrongRed)
```

非当前错题以 wrongRed 配 wrongRedBg，浅色值见 QuestionBankSharedUi.kt 第 168–171 行。当前题优先走主题主色。

#### F07-03 · RssReadRouteScreen 调用 AppScaffold

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadRouteScreen.kt:347-350`

```kotlin
        AppScaffold(
            disableContentSampling = true,
            topBar = {
                GlassSmallTopAppBar(
```

RSS 正文页显式禁用内容采样。修正创建条件时必须保留此调用语义。

#### F07-03 · AppScaffold 的 topBarContentBackdrop

`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppScaffold.kt:103-108`

```kotlin
    val topBarContentBackdrop = if (liquidGlassEnabled) {
        rememberLayerBackdrop { drawContent() }
    } else {
        null
    }
    val topBarBackdrop = if (topBarBackgroundBackdrop != null && topBarContentBackdrop != null) {
```

创建内容层只检查液态玻璃开关，两层非空时进入合并路径。第 166、217 行挂载时才排除禁采页，不能据此估算实际显存。

#### F07-04 · WtaRadius

`libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaTokens.kt:69-74`

```kotlin
/** 与 KiyoriUiShapes（4/8/12/16/28dp）严格对齐的圆角阶梯。 */
object WtaRadius {
    val Pill: Dp = 999.dp
    val Card: Dp = 16.dp
    val Button: Dp = 12.dp
    val Control: Dp = 12.dp
```

工坊对齐注释下仍定义卡片 16dp、控件 12dp。核对工坊消费角色，保留独立壳的依赖边界。

#### F07-04 · KiyoriUiShapes.card 与 control

`apps/android/src/main/java/com/kiyori/design/theme/KiyoriUiTokens.kt:62-65`

```kotlin
    /** 14dp：普通卡片、代码井、菜单（对齐 dsh-Go AppShape.md）。 */
    val card = RoundedCornerShape(14.dp)
    /** 14dp：主按钮、普通交互容器（对齐 dsh-Go AppShape.md）。 */
    val control = RoundedCornerShape(14.dp)
```

宿主两个普通角色均取 14dp。第 61 行的大型分组卡另有定义，不应统一替换所有同值圆角。

#### F07-05 · MusicDiscoveryPlaylistCard 的 Surface

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:577-580`

```kotlin
    Surface(
        modifier = modifier.clip(RoundedCornerShape(14.dp)).clickable(onClick = onClick),
        shape = RoundedCornerShape(14.dp),
        color = MaterialTheme.colorScheme.surfaceContainerLow,
```

外层剪裁和 Surface 分别创建 14dp 形状。两者共享几何值时仍需保留原点击顺序。

#### F07-05 · MusicDiscoveryPlaylistCard 的 MusicCover

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:584-585`

```kotlin
            Box(Modifier.fillMaxWidth().aspectRatio(1f)) {
                MusicCover(playlist.cover, Modifier.fillMaxSize().clip(RoundedCornerShape(topStart = 14.dp, topEnd = 14.dp)))
```

封面仅剪上角。核对封面与外框对齐的同时保留下角形状。

#### F07-06 · VirtualDisplayOverlay 的 setContent

`apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayOverlay.kt:438-440`

```kotlin
            setContent {
                val dark = isSystemInDarkTheme()
                MaterialTheme(colorScheme = kiyoriOverlayColorScheme(dark)) {
```

此窗口把系统深浅直接交给浮窗色板。应覆盖系统亮而宿主强制暗的组合，独立窗口照旧销毁。

#### F07-06 · UIAutomationProgressOverlay 的 darkTheme

`apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt:228-231`

```kotlin
                        val darkTheme = isSystemInDarkTheme()
                        MaterialTheme(
                            colorScheme = kiyoriOverlayColorScheme(darkTheme),
                        ) {
```

进度浮窗沿用同一色板入口，也直接采系统值。跟随系统时的相同结果不足以验证强制主题。
