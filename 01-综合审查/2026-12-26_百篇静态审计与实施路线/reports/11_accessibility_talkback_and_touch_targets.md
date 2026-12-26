---
id: "11"
wave: 3
title: "无障碍（TalkBack / 语义树 / 48dp 触控热区）全仓审计"
category: "无障碍、体验一致性、Compose 性能与生命周期采集"
scope: ["apps/android/src", "libraries/reader", "libraries/nightmare", "libraries/webtoapp", "tools/compose_dsl"]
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

# 11 无障碍（TalkBack / 语义树 / 48dp 触控热区）全仓审计

[范围](#1-审计目标范围前置基线与扫描方法) · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [实施](#5-分阶段打磨与重构方案) · [边界](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [实测](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

**优先恢复动作可辨性。** 本地 Kotlin 中 7 个具名空描述落在所查标准图标按钮内，其中 3 个由父按钮提供名称，另 4 个缺少动作名。还有 1 个阅读复制图标自行响应点击。更容易漏检的是没有 Icon 的可点击色板、笔宽以及纯手势播放器进度条。以下按可操作节点分级，completed 仅指静态审计交付。无设备阻断证据，不列 P0，不增加业务功能。

核对两仓 AGENTS、产品 CONTEXT 不变量 1、4、6、8–10。判据见 `docs/doc-src/decisions/0003_ui_design_source_hierarchy.md:16`、`docs/doc-src/decisions/0010_dsh_go_visual_and_interaction_standard.md:20`、`docs/doc-src/architecture/material_design_system.md:11`、`docs/doc-src/architecture/material_design_system.md:63` 和 `docs/doc-src/contracts/product_shell.md:141`。48dp 约束落到各个可独立调用的目标，单行与双行标准列表仍遵循 52/64dp。阅读隔离依 `docs/doc-src/contracts/legado_md3_reading.md:19`。

**增量边界。** 报告库 `03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:218`、`work/20261226-wave0-ui-audit/plan.md:74` 已要求 TalkBack 验收和 48dp。`10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md:193` 保留真机待验。`work/20261226-blueprint-d-ui-gaps/blueprint.md:53`、56、82、89、93 行的未绑定空态、重命名、阅读回底、批注撤销组、题图移除仍归 D。对照本轮 06–10 的范围、发现与实施表，文件管理取消槽归 06，色彩、系统栏、Back 归 07–09，Office 段落命令和错题底栏宽度归 10。本文追踪控件向辅助服务提供的名字、角色、状态、可执行操作以及相邻命中，不重复分派这些项目。

**方法。** 在产品根用 PowerShell 与 rg 做只读检索。全仓默认可见文本 `rg -U -o --stats '\bcontentDescription\s*=\s*null\b'`，再用 `rg --files -g '*.kt'` 及 XML 清单分目录，针对 Kotlin 以文件就地读取配对圆括号与花括号，追到父容器、同级独立操作、修饰符先后顺序及回调。另查位置实参、Canvas、选择器、滑条、最小布局覆盖和已有测试。计数按物理源文件及匹配次数，不展开循环和运行时生成物。未构建、运行测试或 Lint，未安装、联网或连接设备。无 gitlink 内部、外部依赖实现、最终产物或 WebView 页面 DOM 的可达性结论。

## 2. 现状量化画像与热点分布

共查 13,350 个文本文件，具名空值 1,787 处 / 521 文件。8,324 个 Kotlin 文件中 1,785 处 / 520 文件。另 2 处来自 `tools/compose_dsl/generate_compose_dsl_artifacts.py:1431`、1781 行的生成模板。`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslGeneratedRenderers.kt:811` 等 6 处已计入主源码。两层按物理文本列示，不按 8 个产品缺陷处理。

表中每格为命中文件数 / 次数。H 为 `heading()`，S 为 `stateDescription =`，M 为 `mergeDescendants = true`，C 为 `.clearAndSetSemantics {`，T 为 `.toggleable(`，P 为 `setProgress {`。B 为五类标准图标按钮参数中含 1–47dp 单整数字面量的 size、requiredSize、width、height 的调用，同一按钮计一次；不扫描按钮内容块里的图标尺寸。0 表示该词法口径未命中。

| 目录 | kt 文件 | 具名空值 | H | S | M | C | T | P | B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android/src/main | 2433 | 304/1128 | 81/128 | 31/40 | 22/33 | 16/48 | 35/44 | 5/5 | 50/120 |
| apps/android/src/compatibility | 215 | 5/23 | 1/2 | 1/1 | 0 | 0 | 0 | 0 | 2/16 |
| libraries/reader/app/src/main | 1961 | 93/208 | 6/9 | 10/10 | 14/24 | 16/19 | 1/1 | 1/1 | 2/2 |
| libraries/nightmare/src/main | 16 | 3/3 | 0 | 1/2 | 0 | 0 | 0 | 0 | 0 |
| libraries/webtoapp/src/main | 32 | 4/37 | 3/6 | 0 | 0 | 0 | 0 | 0 | 3/6 |
| libraries/nightmare/upstream | 395 | 17/48 | 0 | 1/1 | 0 | 1/1 | 0 | 0 | 12/36 |
| libraries/webtoapp/upstream | 1314 | 94/338 | 1/1 | 1/1 | 0 | 0 | 0 | 0 | 25/60 |
| 其余目录合并，含测试、工具、其余模块 | 1958 | 0 | 2/2 | 0 | 1/1 | 0 | 0 | 0 | 0 |

按 `settings.gradle.kts` 模块映射交叉核对。其余目录包括 reader:book、reader:rhino、两个引擎、契约和原生桥接目录等，terminal 只有引用。`libraries/nightmare/build.gradle.kts:13` 与 `libraries/webtoapp/build.gradle.kts:15` 使用上游输入，`libraries/webtoapp/shell/build.gradle.kts:202` 起还有选择性复制。386 处上游命中单列，不假设全被打包或全无效，先按变体、覆盖文件和生成映射核准。另以 Icon/Image 单行首参无逗号、长 1–100 字符、第二参 null 粗筛得 699 处，主 460、兼容 15、阅读 23、工坊本地 10、两上游 3 与 180、其他 8。位置参数需解析重载，不并入具名统计。

**全量具名空值分流。** 按下列列序从左至右首次命中归类，B 内指 `IconButton`、`FilledIconButton`、`OutlinedIconButton`、`IconToggleButton`、`FilledTonalIconButton` 的参数或尾随块内；直接交互指 Icon、Image、AppIcon、AsyncImage、KiyoriSemanticIconBadge 的参数含 clickable、combinedClickable、toggleable、pointerInput、selectable 或 kiyoriPressable。余下以该行上下各 8 行查 semantics、clearAndSetSemantics 或 onClickLabel，再查 Text/AppText/BasicText 调用，再查 onClick 赋值或 clickable/toggleable/selectable。邻近只定复核顺序，不能据此授予装饰豁免，分支、字符串、注释和跨函数封装均可能偏移判断。

| 来源 | B 内 | 直接交互 | 近语义 | 近文字 | 近动作 | 其余 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 主 | 7 | 0 | 36 | 740 | 54 | 291 |
| 兼容 | 0 | 0 | 2 | 20 | 0 | 1 |
| 阅读 | 0 | 1 | 4 | 73 | 29 | 101 |
| 工坊本地 | 0 | 0 | 1 | 2 | 0 | 0 |
| WebToApp 本地 | 0 | 0 | 0 | 28 | 3 | 6 |
| 工坊上游 | 0 | 0 | 3 | 39 | 0 | 6 |
| WebToApp 上游 | 8 | 0 | 4 | 223 | 18 | 85 |
| 合计 | 15 | 1 | 50 | 1125 | 104 | 490 |

**热点及反证。** 文件命中按文件总数排序，行号定位代表函数。

- `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:220` HistoryDrawerModeSwitcher 所在文件 22 处。第 283–304 行 ModeSegment 有 Role.Tab、选中和标签，图形留空合理。第 485–491 行手柄已有 dragDescription。第 526–533 行行级合并名称、selected 和角色，第 553、565、575、583 行清掉重复子语义，仍须检验 effectiveRowDescription 是否包含每个应保留状态。下文第 1737 行的项目卡是另一分支。
- 各 21 处的 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:150` ConversationWorkbench、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:115` ModelPromptsSettingsScreen、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:178` FileManagerTopBar 所在文件，菜单前导图和独立动作须分开。`apps/android/src/main/java/com/kiyori/feature/chat/components/VirtualDisplayHeaderControl.kt:153` 文件 19 处，第 187、233、279 行由胶囊持名。
- `apps/android/src/main/java/com/kiyori/ui/components/KiyoriMediaHubChrome.kt:190` 的清除按钮在第 197–203 行合并且给名，18dp 图标居中，外槽见 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriChromeGeometry.kt:34` 的 48。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsSheet.kt:732` 按钮声明 description，第 776 行仅是百分比缺席时的图。连同上述手柄，这三个父标签反证仅豁免重复命名，不豁免热区或状态检查。
- `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:129` 文件 18 处，第 672 行有 heading。`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationPickers.kt:41`、93 行在父层同时表达动作与当前值。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportScreen.kt:182` RecoveryCard 已标标题，410 行表达状态。保留以上实现边界。
- 646 个 XML 中未命中精确 `android:contentDescription="@null"`。`libraries/reader/app/src/main/res/layout/view_simple_counter.xml:62`、87 行为 40dp 高，65、90 行已有减加标签，`libraries/reader/app/src/main/java/io/legado/app/ui/widget/SimpleCounterView.kt:94`、102 行有监听。未定位当前实例化页面，实际可达和父级命中委托待核，不列新缺陷或建议删除。

## 3. 制度性与根因诊断

1. **名称、角色、状态和动作应在同一逻辑目标汇合。** clickable、toggleable 和标准 Button 通常已合并普通后代，但不会因为布局在同一行便把相邻 Text 交给独立按钮。独立可点击子节点也不会可靠地被父级 mergeDescendants 吞并。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt:541` KiyoriHeroStat 可清掉只读碎片后重建完整名称。把同样做法套到含次按钮、文本输入或滑块的卡片上会丢动作。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalNavigationDrawer.kt:28` 只在抽屉打开时隐藏背景，是隔离模态的合法用法。
2. **视觉状态缺少等价投影。** 图形、颜色和文案分别来自同一 checked、selected、expanded 值，局部实现却把图形当成了唯一状态提示。原生选中、开关与范围已有标准属性时优先复用它们。展开、置顶、忙碌、单位等超出基础角色的事实才补充本地化状态说明。`heading()` 服务分区跳转，不从字号自动推断，也不应标给每条数据。
3. **布局预留与指针分发缺少配套证据。** 五个本地源码区共 144 个 B 候选。Material 的最小交互布局、Compose 指针命中外扩与实际无遮挡槽位是三个层次。外层强制尺寸、相邻按钮距离、父裁剪、滚动容器和变换都可能影响结果。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriFilterExpansion.kt:15` 使用 0dp 覆盖，仅为需复查信号。不能据此推断点击区必然小于 48dp，也不能依赖系统外扩取得互不重叠的区域。
4. **已有守卫可复用。** `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt:59` 有目录检查，`apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshLayoutKitTest.kt:299` 已断言整段名称与无重复文字，`apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicThinSliderTest.kt:44` 可验证范围、动作及提交次数。缺口在自绘控件及调用方的业务分支与语义树、触控坐标间缺少联动验收。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F11-01` | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:1377` WorkbenchProjectFolderRow、2305 行 WorkbenchProjectPickerSheet | 目录操作与移除路径没有独立名称，选择项目时勾号只传达视觉状态 | 业务分支与名称分离 | 中 | 需兼容设计 |
| `F11-02` | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1802` UnifiedDiffViewer | 两个缩放按钮缺名，复位只显示百分比，变更跳转按钮彼此过近 | 紧凑工具栏未分离视觉与操作 | 中 | 否 |
| `F11-03` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/PlayerProgressSlider.kt:59` PlayerProgressSlider | 三处播放页共用绘图及拖动，没有可调节范围与动作 | 纯指针输入 | 中 | 需兼容设计 |
| `F11-04` | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1166` DocumentOfficeToolsDrawer | 六种颜色和四档笔宽仅靠图形区分，色块缺名、笔宽预设状态可能重叠 | 自绘选择器缺少选项契约 | 中 | 否 |
| `F11-05` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/MarkdownBlock.kt:640` MarkdownCodeBlock | 复制图标自身可点且空名，布局约 24dp，入口可达性待验 | 把装饰图标直接用作动作 | 低 | 否 |
| `F11-06` | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt:1157` KiyoriOklchHueSlider | 有色相与度数，浅色和深色同名，缺少可调节动作 | 描述替代了可执行性 | 中 | 否 |
| `F11-07` | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/VirtualDisplayHeaderControl.kt:2134` PreferenceSwitchRow、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1333` OfficeToolSwitch | 行点击与子开关各持操作，可能分成无开关状态的文字和无名开关 | 重复可交互节点 | 低 | 否 |
| `F11-08` | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:1778` DrawerProjectHeaderCard、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1244` OfficeSectionLabel | 项目展开、置顶与当前项提示只在图形层，分区标题缺跳转标记 | 组合状态和导航结构缺失 | 中 | 否 |

**F11-01。** `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:1312` 外层 Surface 选择焦点，1377–1386 行内层 30dp IconButton 另行触发 onOpenExternal，旁边路径无法替它命名。824 行传入该行路径，274–281 行依赖 openDirectory 是否存在及本地目录实际状态决定打开或复制。1304 行图形判断只记住路径对应的目录检查，遗漏回调是否存在。命名应服从真实可执行操作，勿直接照图标取名。第 2188、2288–2307 行移除仅更新创建中 paths 列表，28dp 按钮应读“移除第 n 个目录”，不能误报删除磁盘内容。第 2097–2104、2158–2164 行当前项目只以禁用、勾号和色彩呈现，忙碌也会禁用，需另投影 selected。保留仓储指派、异常和取消语义。

**F11-02。** `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1807`、1828 行 ZoomOut/ZoomIn 内图 17dp，父按钮 32dp，操作分别减加 1.5sp，边界 8–22sp。1810 行点击百分比恢复 12sp，需有明确操作提示。第 1833–1866 行仅在变更锚点非空时出现两枚已有名称的 32dp 跳转按钮，1800 行间距 4dp。在足宽且未压缩时中心距 36dp，若各外扩到 48dp，横向有 12dp 共同覆盖，无法给两者各保留独占的居中 48dp 槽。此推导不证明已误触。不要把分隔着复位控件的缩放双键当作这一邻接对。

**F11-03。** `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/PlayerProgressSlider.kt:62` 高 18dp，88 行轨迹仅 2dp，55 行 1.35 倍动画不改变布局预留。65–83 行横拖预览，结束时一次提交，取消只撤掉拖动态。`libraries/reader/app/src/main/java/io/legado/app/ui/book/audio/AudioPlayScreen.kt:324` 发 AudioPlayIntent.SeekTo；`libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/player/ReadAloudPlayerScreen.kt:259` 发 ReadAloudPlayerIntent.SeekTo；`libraries/reader/app/src/main/java/io/legado/app/ui/book/video/VideoPlayerScreen.kt:1184` 则以 0–1 比例乘 durationMs。三者的 modifier 只给布局。前两者以至少 1 作为范围上界，不能用这个哨兵推断可执行。对照 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarTool.kt:153` 的 ReadMenuLiquidSlider 已提供名称、值、范围与第 164 行 setProgress。结论限定于该轨道，不推断整页无其他跳转途径。

**F11-04。** `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1162` 行内左右各 14dp，六枚 34dp 彩色 Box 走 SpaceBetween。仅 active 分支出现“已选颜色”，无色名。在不计更外层边距时单行完整容纳目标已需 316dp。1185–1203 行四个高 38dp 的笔宽 Box 内只画笔迹。第 1187 行以与预设之差小于 0.0018 判 active。若连续滑条给 0.0040，距前两档 0.0025 与 0.0055 均为 0.0015，将同时命中。第 1212 行细调范围包含此值，设备可否精确停在该点待验。选中语义不可照搬多重命中。1208–1210 行撤销组已具名且归旧 D。

**其余四项的边界。**

- F11-05 在 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/MarkdownBlock.kt:632` 的语言名只是可选兄弟文字。645 行直接 clickable 写剪贴板，649–650 行先包每边 4dp 内距再设 16dp 图形。可点击布局按通常约束为 24dp，实际外扩待测。名称不含代码内容。
- F11-06 在 `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeStudioSheet.kt:554`、570 行并列调用同一滑轨，均更新本地草稿。`apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt:1087` 则转发 isFinal 给原 onPickArgb。第 1139、1156–1163、1181–1195 行显示值按 360 取模，44dp 容器用手势预览及终态提交。只补状态词不能执行调节，边界角度要与原显示约定一致。
- F11-07 在 `apps/android/src/main/java/com/kiyori/feature/chat/components/VirtualDisplayHeaderControl.kt:1716`、1752 行插件开关也有同样结构，1925 和 1934 行复用 PreferenceSwitchRow，2151 行仍传非空回调。Office 同一助手五个调用点在 1025、1035、1040、1122、1127 行。静态可见两个动作入口，不能断言一次点按会执行两次。正例 `apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt:611` 行级 toggleable 设 Role.Switch，第 638 行子 Switch 回调为空，`apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:209` 的 14dp 对钩因此无需名称。
- F11-08 在 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:1136` 传 expanded、containsCurrent、pinned 和拖动手柄，1755、1783、1805、1860 行分别用边框、文件夹、别针与箭头表现。父行 1778 行只有展开点击，1797、1815 行提供标题和数量。新建和更多已有独立资源名，两个 28dp 槽加 6dp 间隔仅 34dp 中心距。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsSheet.kt:2505` 同类折叠行需区别空组禁用与可展开组。OfficeSectionLabel 在 710、736、790、902、929、975、1014、1071 行八次使用普通 Text，1245 行无 heading，跨页分布，不要求八项同时出现。

## 5. 分阶段打磨与重构方案

下表文件由对应工单独占。第 1 阶段先合入资源，再按文件独立落地。第 2 阶段复用原回调，最后以第 3 阶段补齐守卫。旧 D 的 A02-01、04、D01-02 和本轮 F10-03 若排期同时修改相同文件，按文件串行交接，先合旧变更再复核行号。拟增测试与资源属后续实施，未创建。

| 阶段 / 工单 | 独占文件 | 接口、所有者与退出条件 |
| --- | --- | --- |
| Phase 1 低风险快赢 R | 新增 `apps/android/src/main/res/{values,values-en,values-es,values-id,values-ko,values-ms,values-pt,values-pt-rBR}/strings_accessibility.xml`、`libraries/reader/app/src/main/res/{values,values-zh-rCN,values-zh-rHK,values-zh-rTW}/strings_accessibility.xml`，花括号为各自展开目录 | 先复用已有资源，缺项才补。每个模块自有名称、序号、状态和单位，格式参数按语言校验。回滚时最后撤无消费者键 |
| Phase 1 A · 01 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt` | 在 ConversationWorkbench 同源给出 folderAction 与标签，持有回调和可用性判定的分支同时决定画面及动作名，不在语义回调内新增 I/O。点击时保留原实际目录检查，反馈与结果相符。草稿删除按序号，当前项目赋 selected，保留 busy 判断与原 repository，独立按钮外槽 48dp |
| Phase 1 B · 02 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | 图标提供缩小、放大名称，复位用百分比文本加动作提示。外层保留 48dp，每组按测量宽度分行，图形仍 17/19dp。沿用 fontSizeSp、activeHunkCursor 与换行状态，不重置列表 |
| Phase 1 C · 05 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/MarkdownBlock.kt` | 阅读本地具名按钮包裹原图，预留 48dp，点击仅写原代码一次。与语言、正文及折叠动作相互独立 |
| Phase 1 D · 07 | `apps/android/src/main/java/com/kiyori/feature/chat/components/VirtualDisplayHeaderControl.kt` | SettingsAndHistoryTabContent 与 PreferenceSwitchRow 均由行承载 toggleable(value = checked, role = Role.Switch, onValueChange = 原回调)，子 KiyoriSwitch 仅显示且 onCheckedChange 为空。保留原插件与偏好 owner、禁用和忙态 |
| Phase 2 核心治本 E · 03 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/PlayerProgressSlider.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/audio/AudioPlayScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/video/VideoPlayerScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/player/ReadAloudPlayerScreen.kt` | 组件显式接收 label、valueText、canSeek。48dp 外层承载手势和范围，内轨仅绘制。setProgress 校验有限数、可调、非拖动和目标变化，按调用方真实范围夹取后仅调用一次 onValueChange，拒绝时返回 false。拖动取消复原外部值，不新建播放器或进度存储 |
| Phase 2 F · 04、07、08 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` | 色块及笔宽分组，具名 selectable 和 Role.RadioButton。`selectedWidthIndex(width: Float): Int?` 在原容差内取最近档，同距按固定顺序，无匹配为空；绘制与读屏共享，精确值仍取 prefs.width。按实际宽度分行，保持每槽 48dp。OfficeToolSwitch 改行级单一开关，OfficeSectionLabel 标 heading。仅经 DocumentWorkspace、navigation 原回调执行 |
| Phase 2 G · 06 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeStudioSheet.kt` | hue 滑轨用 isDark 区分名称，保证 48dp 外槽，状态带度。ProgressBarRangeInfo 和 setProgress 统一原 0–360 范围与环形端点，拒绝无效或等价值。非手势调整只调一次 onHueChange(next, true)，不触发额外保存 |
| Phase 2 H · 08 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsSheet.kt` | 以 entry 与 group 为唯一展示输入，把展开、置顶、含当前会话投影到主行 stateDescription。可合并静态摘要，保留手柄与独立按钮，首选分隔主行点击与尾部目标，尾部各留 48dp。统计空组不提供虚假展开，保留已有 paneTitle |
| Phase 3 长尾清债 I | 新增 `apps/android/src/test/java/com/kiyori/ui/components/InteractionAccessibilityTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/ui/widget/ReaderInteractionAccessibilityTest.kt`、`ci/script/check_compose_accessibility.py`、`ci/test/test_compose_accessibility.py` | 从可访问的内部页面入口和测试替身走真实组件，不为测试公开私有符号。按第 7 节筛差异，所有新路径须先完成构建与 CI 范围登记。手工复查上游 8 个按钮和位置参数，再依实际装配决定后续所属模块 |

## 6. 兼容性、风险与红线核对表

| 边界 | 白名单、风险与回滚 |
| --- | --- |
| 版本与身份 | Kotlin/Compose 原生，版本 0.1.0 / 1 不变。保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/` 及 Java/AIDL、JNI、native 协议和稳定路由。未列兼容层改动 |
| 事实、隐私和持久化 | UI 只投影原 owner。保持 Back、权限、取消、失败可见、代际校验，不新增静默回退或重复提交。名称和测试日志不拼接完整路径、凭据、代码或私人对话。保留 `.operit/config.json`、BuildConfig.OPERIT_MARKET_COMPAT_VERSION、数据库格式、ObjectBox 版本与 UID 备份，无迁移 |
| 模块、上游与运行时 | :reader 不引入 :app。:nightmare 原版 MainActivity、HarnessViewModel、执行器和命名空间，:webtoapp:shell 独立模板，libraries/terminal gitlink 均不动。不直接编辑生成物或上游快照，不删 Office、Ubuntu、FFmpeg、ONNX、Mihomo，保留 `apps/android/libs/office-runtime-arm64`、local.properties、AAR 与 work 恢复资料，缺失输入不判死代码 |
| 文档与授权 | 不改根 README 双语文件。若另有授权，先记录目标读者、变更理由、权威来源、排版验证及双语核对。不动 docs/TODO/history 与许可证，不将待验改成完成 |
| 回滚条件 | 任一入口失焦、禁用可执行、跨目标误触、重复写入或预览变保存即停止合入。按 A/B/C/D/H 单文件或组件组回退，E 与 G 将签名及调用方一起退，F 只退本工单局部，保留 D 和 10 已交内容。I 若误报仅撤对应规则，资源 R 最后按引用清理。无需重置偏好、会话或用户数据 |

## 7. 防退化制度与自动化守卫设计

- **静态增量。** 先做不依赖构建的候选清单。按文件、函数、调用、分支、标签来源与原因做基线，忽略注释和字符串，识别别名、位置参数与具名参数。对仅有无名图标的操作块追到最近可操作祖先及同一节点的 Modifier，识别父级内容描述、有效合并文字和动态分支。独立同级文字、仅 tooltip 或 onClickLabel 均不能自动豁免。不确定的自定义封装、DSL 和上游只提示复核。新增可证明无名的动作在正反样例通过后才阻断。
- **布局与自绘。** 量尺寸只看交互节点及父约束。精确小尺寸、LocalMinimumInteractiveComponentSize 覆盖、变换、行内间隔与可用宽度列风险。禁止按图标尺寸拦截。对纯手势滑轨和状态选择器查范围、动作、选中与禁用投影。对双层点击开关查子回调是否为空。不能只搜 `heading()`、`mergeDescendants` 或 `stateDescription` 个数。标准组件自带语义及纯装饰子图允许留空。
- **行为门禁。** 合并树检查每个动作唯一且标签正确，未合并树定位多余子点击、错误清除和状态来源。依据动作签名调用 OnClick、SetProgress，断言目标、次数和禁用拒绝。独立用坐标输入验证热区，记录窗口密度、布局界限、可命中边缘、相邻控件分界和父裁剪。语义动作调用通过不能代替指针实测。
- **例外与退出。** 正例纳入媒体清除、统计入口、手柄、KiyoriHeroStat、行级 Switch 和抽屉背景。负例覆盖移除目录、无名色块、勾号仅藏于 active 分支、拖动仅有描述。豁免键带理由、owner、复核条件；父级改变、clearAndSetSemantics 移动或二次点击加入即过期。优先复核 490 个“其余”及 104 个“近动作”，再核近文字和近语义的错误邻接。保留未决队列，不用零空标签作为验收标准。

## 8. 后续实测与 `verification_pending` 清单

以下全部未执行。拟新增文件及测试方法须先按工单落地，使用准备齐全的开发环境。阅读按 `libraries/reader/app/build.gradle.kts:146` 的显式过滤分支选测。每次核对实际执行数大于零和测试报告。设备步骤使用脱敏夹具，分别记录 TalkBack 逐项焦点与触屏结果。

| 编号 | 状态 | 建议命令与操作 | 验收判据 |
| --- | --- | --- | --- |
| V11-01 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.project*"`，F11-01、08。目录存在或消失、有无打开回调、忙碌和项目展开 | 打开与复制名称和结果一致，移除只改选定草稿序号，当前与禁用可区分，置顶及展开随 owner 变化，新建与更多仍可单独调用 |
| V11-02 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.diff*"`，F11-02。无变更及两段变更，字号上下界 | 加减、复位、前后跳转可区别，12sp 复位准确，禁用方向无变化，无锚点无跳转动作，重排不改滚动目标 |
| V11-03 | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderInteractionAccessibilityTest*"`，F11-03、05。三种时长、零长度、取消、无效数和代码片段 | 音频与朗读提交各自整数单位，视频 0.25 只乘时长一次。禁用、无效、取消均零提交，状态回归外部值。复制按钮有名且只写一次，入口未能导航时单列阻塞 |
| V11-04 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.office*"`，F11-04、07、08。六色、四档、0.0040 和非预设细调，切换抽屉页 | 每色有独立名称，笔宽最多一个选中且不改真实值。仅当前可见分区贡献标题，开关一行一个可操作节点，批注命令未变 |
| V11-05 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.hue*" --tests "*MusicThinSliderTest"`，F11-06。浅深并列、0/360、拖动中、非有限值 | 名称可区分、度数与画面相同，等价端点不重复提交，合法调节一次终态，工作室草稿不提前持久化，已有音乐用例保持通过 |
| V11-06 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.switch*" --tests "*InteractionAccessibilityTest.group*" --tests "*KiyoriDshLayoutKitTest"`，F11-07、08。模拟主行、拇指位置与统计空组 | 一个 Switch 角色配一份状态，每次用户动作仅一个原回调，折叠状态可辨，空组禁用，清除与合并后没有重读、丢失次操作或背景穿透 |
| V11-07 | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_compose_accessibility.py`，再运行拟增 `.\.venv\Scripts\python.exe -B ci/script/check_compose_accessibility.py --base HEAD~1`，正式评审改用该分支基线 | 夹具命中负例、正例零误拦，别名与位置参数不漏，未解析调用单列，撤掉父标签后豁免自动失效；核对上游和生成来源未重复派单 |
| V11-08 | verification_pending | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，按标准安装流程部署测试机，`adb shell wm density` 读取密度。280/360/600dp、1×/2×、LTR/RTL，在 TalkBack 开启和关闭时分别走 F11-01–08 | 用标题导航、逐项滑动、双击、可调节动作和键盘确认名称状态及焦点。另对每目标从中心到四边及四角逐点触测，检查距中心 ±23dp 和邻项中线两侧，结合实际边界核验独占可达区域至少 48×48dp，零相邻误触。核对折叠后焦点归属、滚动取消与二次打开，未进入的分支保持待验 |

### 可核验源码摘录

#### F11-01 · WorkbenchProjectFolderRow 的目录动作

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:1378-1383`

```kotlin
                onClick = onOpenExternal,
                modifier = Modifier.size(30.dp),
            ) {
                Icon(
                    imageVector = if (isLocalDir) Icons.AutoMirrored.Outlined.OpenInNew else Icons.Outlined.ContentCopy,
                    contentDescription = null,
```

独立按钮按目录条件换图标，未给图标提供操作名称。核验时以回调最终执行的打开或复制为准，不能只用目录名代指该操作。

#### F11-02 · UnifiedDiffViewer 的缩小按钮

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1803-1807`

```kotlin
                    onClick = { fontSizeSp = (fontSizeSp - 1.5f).coerceIn(8f, 22f) },
                    enabled = fontSizeSp > 8.1f,
                    modifier = Modifier.size(32.dp),
                ) {
                    Icon(Icons.Outlined.ZoomOut, contentDescription = null, modifier = Modifier.size(17.dp))
```

这里能核实字号变化、禁用条件与空描述。另行量测变更跳转双键的实际命中区，不能据此断言已发生误触。

#### F11-03 · PlayerProgressSlider 的拖动提交

`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/PlayerProgressSlider.kt:74-78`

```kotlin
                    onDragEnd = {
                        isDragging = false
                        onValueChange(valueRange.start + previewFraction * rangeLength)
                    },
                    onDragCancel = { isDragging = false },
```

只有结束分支将预览比例映射到调用方的值域。无障碍调节应复用同一值域及回调，取消拖动仍不能提交。

#### F11-04 · DocumentOfficeToolsDrawer 的笔宽选中判定

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1186-1187`

```kotlin
                                    listOf(0.0025f to 1.5.dp, 0.0055f to 3.dp, 0.010f to 5.dp, 0.016f to 7.dp).forEach { (preset, heightDp) ->
                                        val active = abs(prefs.width - preset) < 0.0018f
```

逐项独立判断会让 0.0040 同时落入前两档。该算例只证明阈值重叠，设备滑轨能否停在这一值仍待验。

#### F11-05 · MarkdownCodeBlock 的复制图标

`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/MarkdownBlock.kt:640-645`

```kotlin
            Icon(
                painter = painterResource(R.drawable.ic_copy),
                contentDescription = null,
                modifier = Modifier
                    .clip(RoundedCornerShape(4.dp))
                    .clickable {
```

复制图标本身挂有点击处理，描述为空。须从实际阅读入口检查焦点、名称与命中边界，不能从组件定义推定页面可达。

#### F11-06 · KiyoriOklchHueSlider 的语义与手势

`apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt:1157-1161`

```kotlin
            .semantics {
                contentDescription = "OKLCH 色相滑轨"
                stateDescription = "${displayHue.roundToInt()}度"
            }
            .pointerInput(isDark) {
```

手势以深浅模式为键，语义块提供固定名称与度数。验收时分别定位两条滑轨，验证无需触摸拖动即可改变对应值。

#### F11-07 · OfficeToolSwitch 的两处操作绑定

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1333-1337`

```kotlin
        Modifier.fillMaxWidth().heightIn(min = 50.dp).clickable { onChecked(!checked) }.padding(horizontal = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(label, Modifier.weight(1f), color = palette.ink, style = MaterialTheme.typography.bodyMedium)
        com.kiyori.ui.components.KiyoriSwitch(checked = checked, onCheckedChange = onChecked)
```

整行与开关分别绑定操作。按语义树中具名且有开关状态的节点数和单次激活回调次数验收，不能推定一次点击必然触发两次。

#### F11-08 · DrawerProjectHeaderCard 的展开图形

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:1782-1785`

```kotlin
                KiyoriSemanticIconBadge(
                    imageVector = if (expanded) Icons.Outlined.FolderOpen else Icons.Outlined.Folder,
                    tone = tone,
                    contentDescription = null,
```

展开状态改变文件夹图形。应核对整行展开与收起的读出，装饰图形无需另设焦点。
