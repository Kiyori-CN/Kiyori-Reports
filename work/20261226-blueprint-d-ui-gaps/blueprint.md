# 施工图 D · dsh-Go UI 遗漏全量逐文件改造蓝图（与施工图 A 去重）

- 基线提交：`Kiyori@main`（`68fc7760d3534b1aef3dce568ac951cba609ddd8`）
- 上游依据：`20261226-wave0-dsh-ui-gaps`（92 条发现 / 162 文件）与 `20261226-blueprint-a-subprocesses-fusion`
- **清晰去重边界**：已排除由施工图 A 独占负责的 **15** 项子进程启动/跨进程核心桥接缺口（`G07-01, N01-01, N01-02, N01-03, N01-04, R01-01, R01-02, R01-03, R02-01, W01-01, W01-02, W01-04, W03-02, W04-01, W06-01`）；本施工图独占承接其余 **77** 项（高优/P1 `0`、中优/P2 `69`、低优/P3 `8`），确保后续编码零冲突。
- 红线约束：7 语种全量资源化（禁止新增硬编码中文）；`Box` 替 `Surface` 必须补 `LocalContentColor`；48dp 最小触控热区；280dp 窄屏与 2.0× 大字号不截断；严格守住 `KiyoriDshControlsTest` 20 域门禁与 `package-ownership.toml`；真机视觉手感统一标 `verification_pending`。

## Wave D1 · 设计系统与主壳底座（共 14 项）

| 编号 | 级别 | 核心缺口 | 涉及主文件 | 改造要点与目标组件 |
| --- | --- | --- | --- | --- |
| `G01-01` | moderate | 20 域守卫已命中玻璃设置滑杆，整文件豁免仍会漏检 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt, apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogAndFieldContractTest.kt` | 保留零回退断言，按符号和调用用途缩小白名单，增补壳层、兼容及独立库分层检查，区分导入别名与领域 Card 类型。 |
| `G02-01` | moderate | 玻璃滑杆沿用原生控件，透明度读数越高底色越浓 | `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt, apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt` | 改 KiyoriSlider 并标不透明度或底色强度，保留范围和既有存储值。 |
| `G02-02` | moderate | 预览底栏的标称横向占位超过窄屏 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt` | 依实际宽度分配等权槽，按 KiyoriFloatingCapsuleBottomBar 的测量原则保留独立加号。 |
| `G02-03` | moderate | 预览采样与减少透明效果分支不一致 | `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt, apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt` | 用 rememberShouldRenderRealtimeLiquidGlass 控制采样，分开处理预览强制展示与实际顶栏的实体背景。 |
| `G02-04` | moderate | 玻璃预设与双开关缺少明确选择语义 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt, apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt` | 复用 KiyoriCapsuleChip 的 selectable 与 48dp 外槽，窄屏改全宽 KiyoriSettingsSwitchRow，预设按 ID 取资源。 |
| `G03-01` | moderate | 五槽主底栏的读屏名走资源，短标题固定中文 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriPrimaryNavigation.kt, apps/android/src/main/java/com/kiyori/design/theme/KiyoriChromeGeometry.kt` | 以资源区分短名与全名，紧凑时缩减外边距和间距，按实际测量分配高度并同步 clearance。 |
| `G03-02` | moderate | 首页模式切换与两枚浮钮将视觉高度作为交互布局 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt, apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt` | 按 KiyoriSegmentedPill 与 KiyoriGlassIconButton 分离视觉和 48dp 触区，用主题中性色保留不透明卡底。 |
| `G04-01` | moderate | 快捷项管理器仍用原生开关和普通点击行 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt, apps/android/src/main/java/com/kiyori/app/shell/KiyoriMinusOneQuickToolsPage.kt` | 用 kiyoriTactileClickable、KiyoriSwitch、KiyoriListDivider，保留打开、固定、更多三个目标。 |
| `G04-02` | moderate | 文件首页分组的显示开关绕开共享控件 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomeManager.kt` | 用 KiyoriSwitch 和 KiyoriListDivider，保留拖拽门控、原偏好更新与独立菜单。 |
| `G05-01` | moderate | 两个共享行只有普通点击反馈 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt, apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt` | 按行轮廓使用 kiyoriTactileClickable 或同源按压实现，非交互行不加语义，尾控件独立。 |
| `G05-02` | moderate | 共享弹层关闭槽仍按 44dp 排版 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt, apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt` | 保持圆形视觉，将外槽对齐 48dp，校准标题末端留白。 |
| `G06-01` | moderate | 17 个共享组件文案键在五个目标语种未见专属翻译 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt, apps/android/src/main/res/values-en/strings_dsh_components.xml` | 沿现有资源补齐五语种，保持名称与格式参数，优先覆盖读屏状态和短标签。 |
| `G05-03` | moderate | 抽屉动作行的选中状态只影响装饰与字重 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt, apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt` | 区分命令和有状态选项，只为后者加本地化状态或选中语义，复用同源按压与焦点环。保留现有动作名、禁用门控与尾控件。 |
| `G05-04` | moderate | 概览卡页脚有独立点击源但没有对应缩放反馈 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriMotion.kt, apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt` | 对头部和页脚分别绑定各自的交互源及轮廓，使用 kiyoriTactileClickable 或同源焦点与缩放，去掉重复整卡缩放。 |

## Wave D2 · 播放器、悬浮窗与外部/诊断入口（共 14 项）

| 编号 | 级别 | 核心缺口 | 涉及主文件 | 改造要点与目标组件 |
| --- | --- | --- | --- | --- |
| `P01-01` | moderate | 独立播放器根只继承环境主题 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt, apps/android/src/main/AndroidManifest.xml` | 在 Activity 根应用现有 KiyoriTheme，保留继承型浏览器主题，改 KiyoriAlertDialog，保持 requestId 校验和暗色视频层。 |
| `P01-02` | moderate | 小窗按窗口比例主动缩小触摸目标 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerChrome.kt, apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt` | 按宽高分档保留关闭、还原、暂停的独立 48dp 槽，次操作进可访问菜单并资源化。 |
| `P02-01` | moderate | 悬浮根缺少明确的默认前景色 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriTheme.kt, apps/android/src/main/java/com/kiyori/feature/floating/FloatingWindowTheme.kt` | 在服务主题投影 onBackground，卡面局部指定 onSurface 或对应容器色，沿用回调快照。 |
| `P02-02` | moderate | 全屏语音的容器与消息色绕开主题包 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/GlassyChip.kt, apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt` | 用 resolveKiyoriIsDarkSurface、晨雾层及语义色投影，保留波形、粒子和相位动画。 |
| `P03-01` | moderate | 崩溃窗口只跟随深浅两档 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt, apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportScreen.kt` | 沿用轻量依赖，静态令牌配 KiyoriPrimaryButton 和可增高标题，避免为崩溃路径加载完整主题包。 |
| `P03-02` | minor | 救援页保留实色默认顶栏与独立卡片 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt` | 采用轻量 KiyoriFloatingTopBar 布局与 KiyoriGlassCard 静态层，保持表格双向滚动。 |
| `P03-03` | moderate | 桌面组件选择缺少共享列表按压与横向安全区声明 | `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt` | 采用 safeDrawing 顶部及横向边和 KiyoriListRow，保留取消与选择结果回传。 |
| `X01-01` | moderate | 记忆目录内层对话框仍是原生表单 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/memory/screens/FolderNavigator.kt, apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt` | KiyoriAlertDialog 与 KiyoriOutlinedTextField，保留默认空间约束、路径错误和一次性确认。 |
| `X01-02` | moderate | 图谱与列表浮动操作均绕开玻璃组件 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryLibraryContent.kt, apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt` | 列表用 KiyoriLiquidGlassExtendedFab，图谱选中后用动作条分组保留红色危险语义，采样不含控件。 |
| `X02-01` | moderate | 发布按钮未跟随市场浮层样式 | `apps/android/src/main/java/com/kiyori/feature/extensions/components/MarketManageComponents.kt, apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketManageScreen.kt` | 用 KiyoriLiquidGlassFab 和页面兄弟采样，外层已消费时不重复加安全区。 |
| `X02-02` | minor | 脚本编辑器外壳留有旧圆角和固定高度 | `apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/ScriptExecutionDialog.kt` | 按 KiyoriUiShapes.card 和行数约束调整，保留等宽编辑、执行只读及参数多行。 |
| `F01-01` | moderate | 画布节点未给触控回调提供等价语义动作 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/DraggableNodeCard.kt, apps/android/src/main/java/com/kiyori/feature/workflows/components/GridWorkflowCanvas.kt` | 保留自定义拖动和几何例外，补充命名的语义操作、键盘激活、明确取消路径和同源反馈。 |
| `F01-02` | moderate | 列表与详情使用两套展开按钮 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt, apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt` | 统一 KiyoriLiquidGlassFab 的图标动画及展开状态，内容采样和 FAB 分层。 |
| `P03-04` | minor | 两个 Tasker 配置入口和语音引擎的系统标签写死 | `apps/android/src/main/AndroidManifest.xml` | 仅将三处 label 指向字符串资源，保留产品名、组件、导出标志、过滤器和服务元数据。 |

## Wave D3 · AI 对话、浏览器、文件管理与深层设置（共 23 项）

| 编号 | 级别 | 核心缺口 | 涉及主文件 | 改造要点与目标组件 |
| --- | --- | --- | --- | --- |
| `A01-01` | moderate | 输入与消息采样计划未排除省电和减少透明 | `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt, apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt` | 在 remember 外按聊天独立启用语义计算实时资格，纳入采样记忆键与纯函数。Modifier.liquidGlass 会强制 enabled，不能直接套用主壳总开关。分开核对 WaterGlass 门控与遮挡。 |
| `A01-02` | moderate | 外部分享选择器叠加两层大边距 | `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainIntentDecoder.kt, apps/android/src/main/java/com/kiyori/feature/chat/components/SharedFileTargetDialog.kt` | 用 KiyoriModalBottomDrawer 配 KiyoriListRow 或等宽受控弹窗，保留取消与消费队列。 |
| `A01-03` | minor | 全屏输入仍自组标题和默认分隔 | `apps/android/src/main/java/com/kiyori/feature/chat/components/FullscreenInputDialog.kt` | 用 KiyoriCompactTopBar 与共享发丝线，保留透明编辑器、选区和提及变换。 |
| `A02-01` | moderate | 变更页未绑定时两个操作都固定单行 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | 空态按 KiyoriEmptyState 突出主操作，次操作窄屏下移，保留失败提示。 |
| `A02-02` | moderate | 活跃编队摘要把三个指标挤在单行 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt` | 用 KiyoriCompactMetricBar 或换行 HeroStat 把指标移出标题行，保留二次确认。 |
| `A02-03` | moderate | 消息和审计工具条线宽及筛选资源未收口 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt, apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationMessages.kt` | 保留现有横向筛选、搜索和成员作用域，按 KiyoriListDivider 统一线宽，资源化所有类别。 |
| `A02-04` | minor | 工作台重命名只有字段已统一 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt, apps/android/src/main/java/com/kiyori/ui/components/KiyoriAlertDialog.kt` | 接 KiyoriDialogConfirmButton 与 KiyoriDialogDismissButton，保留去空格和 busy。 |
| `A03-01` | moderate | 快捷路径加号没有可读操作名称 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt` | 加号独立用 KiyoriGlassIconButton 和资源名，路径用 KiyoriCapsuleChip，保留书签长按。 |
| `A03-02` | moderate | 工作区管理仍有四类原生弹窗及命令空卡 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt, apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceScreen.kt` | 用 KiyoriAlertDialog、KiyoriOutlinedTextField、KiyoriEmptyState 与 KiyoriGlassCard，保留恢复锁。 |
| `B01-01` | moderate | 翻译条在语言选择之间只给互换 28dp | `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationUi.kt` | 按 KiyoriGlassIconButton 外槽重排，次操作移到第二行或更多，保留进度与还原状态。 |
| `B01-02` | moderate | 网页字号与拦截开关留在壳层原生控件 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAdBlockSettingsPage.kt, apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBrowserTextSizePage.kt` | 使用 KiyoriSlider 和 KiyoriSwitch，透传步数、完成回调和刷新禁用。 |
| `B02-01` | moderate | 文件上下文面板按背景决定投影极性 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt, apps/android/src/main/java/com/kiyori/design/theme/KiyoriSurfaceTokens.kt` | 复用 resolveKiyoriIsDarkSurface 和 bottomSheetShadowElevation，对齐 KiyoriDraggableBottomDrawer，保留遮罩与滚动。 |
| `B02-02` | moderate | 重命名确认没有复用忙态按钮且状态文案固定中文 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerRenameDialog.kt` | 接 KiyoriDialogConfirmButton，资源化动作，保持未知状态禁止重提。 |
| `S01-01` | moderate | 账号找回两处各自实现重置密码开关 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSection.kt, apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSheets.kt` | 改用 KiyoriSettingsSwitchRow，保留各自的字段清空和 busy 禁用。 |
| `S01-02` | moderate | 网络代理筛选条与规则开关未接入共享控件 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxyComponents.kt, apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt` | KiyoriSwitch 与 KiyoriFilterStrip 分组，允许取消的来源显式处理重复选择，动作短名资源化。 |
| `S02-01` | moderate | 三组预设与筛选绕过胶囊选择语义 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt, apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriPlayerSettingsPage.kt` | 超时保留换行并使用 KiyoriCapsuleChip，其他两处按 KiyoriFilterStrip 处理。 |
| `S02-02` | moderate | 工具权限展开行缺少状态与按压联动 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ToolPermissionSettingsScreen.kt, apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt` | 参考 KiyoriSettingsExpandableRow 的结构，显式传本地化说明。该组件本身仍为普通点击，需由 G05 统一按压与展开状态，工具权限页避免重复朗读。 |
| `S03-01` | moderate | 主题包应用与取消挤在缩进后的 34dp 行 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemePacksSection.kt` | 按 KiyoriPrimaryButton 和次操作分级，窄屏撤掉前导缩进并换行，触区至少 48dp。 |
| `S04-01` | moderate | 引导重看标题和进度缺少大字空间 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingDesign.kt, apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt` | 按 KiyoriCompactTopBar 的最小高度思路给进度第二行，保留唯一触摸手势入口。 |
| `B03-01` | moderate | 大小过滤抽屉的操作和字段提示未随语言切换 | `apps/android/src/main/java/com/kiyori/app/ai/shell/FileSizeFilterSheet.kt, apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt` | 保留 KiyoriModalBottomDrawer、KiyoriDrawerScaffold 与单选组，接 KiyoriPrimaryButton 和取消槽，入口与选项共用带参数的资源，测试按当前语言取值。 |
| `B03-02` | moderate | 四个路径设置行和编辑弹窗保留局部按压与动作样式 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt, apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt` | 保留路径占满正文的布局，采用 KiyoriListRow 的标题结构或同轮廓 kiyoriTactileClickable，接 KiyoriDialogConfirmButton 与 KiyoriDialogDismissButton，文案走资源。 |
| `S05-01` | moderate | Codex 两个编辑抽屉和配置预览的动作规格分散 | `apps/android/src/main/java/com/kiyori/app/ai/shell/CodexSettingsPage.kt, apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt` | 复用 KiyoriSheetActionRow 的排版与 KiyoriPrimaryButton，按可用宽度换行。保留 KiyoriOutlinedTextField、等宽预览和复制状态，操作文案资源化。 |
| `B01-03` | moderate | 浏览器媒体候选动作抽屉仍指定两处 16dp 卡片 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionMediaCandidateSheet.kt, apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt` | 摘要卡采用 KiyoriUiShapes.card，动作组采用 groupCard，动作文本按资源解析，保留现有抽屉、动作行与发丝线。 |

## Wave D4 · 工具箱、文档/音乐/影音、工作流扩展与子模块剩余纯 UI（共 26 项）

| 编号 | 级别 | 核心缺口 | 涉及主文件 | 改造要点与目标组件 |
| --- | --- | --- | --- | --- |
| `R02-02` | moderate | 正文样式四选项未启用已有滚动能力 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt, libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt` | 按实际文字宽度启用 CardTabRow 已有滚动分支，参照 KiyoriFilterStrip 保留 48dp 交互槽。 |
| `R02-03` | minor | 书源分组仍裁为旧 12dp | `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt, libraries/reader/app/src/main/java/io/legado/app/ui/theme/ReaderMistChrome.kt` | 沿用 ReaderMistDimensions.controlCardRadius 和阅读缩放函数，保持现有单选语义。 |
| `R02-04` | moderate | 书籍详情的作者与来源紧邻且没有统一热区 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoHeaderComponents.kt` | 保留动态色和私密遮罩，按 KiyoriListRow 的目标间距为两行独立留位，补长按说明。 |
| `R02-05` | moderate | 内容质量筛选仍用三块原生填充输入框 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt` | 用阅读本地字段封装对齐 KiyoriOutlinedTextField 的形状、颜色与辅助文本，保留 SearchIntent。 |
| `R02-06` | moderate | 内部聊天回到底部按钮关闭了最小尺寸约束 | `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt, libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/SmallPlainButton.kt` | 按 KiyoriGlassIconButton 保留 36dp 视觉与 48dp 外槽，先确认嵌入路由可达性。 |
| `W01-03` | moderate | 工坊项目操作抽屉四项等宽且单行 | `apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt, libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt` | 用 KiyoriActionIconStrip 的分组原则，窄屏两列或列表，标签和搜索说明走模块资源。 |
| `W02-01` | moderate | 构建主操作只获得其他按钮排完后的剩余宽度 | `docs/doc-src/contracts/webtoapp_packaging.md, libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt` | 用 KiyoriPrimaryButton 同规格主行，窄屏将 AAB 和打开移入次行或操作抽屉，签名状态独立资源化。 |
| `W02-02` | moderate | 三组签名显隐按钮没有名称且导入两字段联动 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt` | 采用本地化显示或隐藏动作与明确作用域，字段独立显隐，沿用 WtaAlertDialog 和原校验。 |
| `W03-01` | moderate | 网页向导保存条仍用高投影双按钮 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppScreen.kt, libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/WtaCreateFlowScaffold.kt` | 按 KiyoriSurfaceTokens 的零色调与发丝线实现 Wta 底栏，按宽度换行，沿用现有忙碌状态。 |
| `W05-01` | moderate | 工坊与阅读带回的 AI 顶栏使用不同底色 | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt, apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostAiChatActivity.kt` | 统一调用 KiyoriCompactTopBar 的导航及标题槽，保留各自抽屉、系统栏与 IME 所有者。 |
| `D01-01` | moderate | 小说样式主动降低交互布局下限 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelControls.kt, apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStyleDrawer.kt` | 按 KiyoriSettingsSwitchRow 恢复 48dp 外槽，滑条保留触摸独占，不批量替换。 |
| `D01-02` | moderate | 批注清除与撤销重做紧邻 34dp | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt, apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerDrawers.kt` | 参照 KiyoriActionIconStrip 留足独立目标，分离清除与撤销组，长说明可换行。 |
| `D02-01` | moderate | 搜索类型与榜单动作仍按紧凑视觉尺寸布局 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt, apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerSettingsDrawer.kt` | 用 KiyoriFilterStrip 的外槽与选择语义，榜单动作按玻璃图标外槽处理，保留进度条例外。 |
| `V01-01` | moderate | 番剧详情观看入口未采用悬浮材质 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeDetail.kt, apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt` | 用 KiyoriLiquidGlassExtendedFab，在详情实际层级确认兄弟采样，保留选源与返回。 |
| `V01-02` | moderate | 视频详情播放下载与字幕层级各自排版 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt` | KiyoriPrimaryButton 承担播放，保留可流动次操作，使用 0.5dp 分隔与资源化状态。 |
| `T01-01` | moderate | 题图移除操作直接绑定在 14dp 图标 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt` | 保留图形大小，加 48dp 外部按钮和带序号的资源名，FlowRow 按实宽换行。 |
| `T02-01` | moderate | 外部编辑导出最多三个次动作挤在一行 | `apps/android/src/main/AndroidManifest.xml, apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorExportSheet.kt` | 保留首要返回动作，次操作按 KiyoriListRow 分行或自适应换行，保持 DeferredExportAction 互斥。 |
| `T02-02` | moderate | 剪辑导出页各阶段固定双列并重复默认线 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt, apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioExportSheet.kt` | KiyoriPrimaryButton 配状态说明和独立取消，窄屏纵排，使用 outlineWidth。 |
| `T03-01` | moderate | 天气城市和设置各自固定顶栏高度 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCityManageScreen.kt, apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherSettingsScreen.kt` | 改 KiyoriCompactTopBar，保留安全区唯一消费和天空页独立配色，抽取标题资源。 |
| `T03-02` | moderate | 采样间隔弹窗用非滚动列承载四条长说明 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorScreen.kt, apps/android/src/main/java/com/kiyori/ui/components/KiyoriAlertDialog.kt` | 改为有界可滚列表与 selectableGroup，按 KiyoriChoiceDialog 模式保留说明和记录锁。 |
| `T04-01` | moderate | 拍题追问提示与操作名称固定中文，24dp 为已登记例外 | `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchScreen.kt, apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogAndFieldContractTest.kt` | 保留已登记的 24dp 胶囊与三行限制，将操作说明、占位与复制反馈改为资源，保持草稿所有权。 |
| `T04-02` | moderate | SQL 可访问列表的单元格点击行没有最低高度 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/sqlviewer/SqlViewerScreen.kt` | 使用 KiyoriListRow 或等价 48dp 交互行，保留完整值弹窗及表格模式。 |
| `T04-03` | moderate | 日志回到底部按钮缩到 44dp 且缺本地列表采样 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleScreen.kt, apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt` | 恢复完整外槽，列表与按钮拆为 KiyoriLiquidGlassBackdropBox 两层。 |
| `T04-04` | minor | 调试工具在玻璃卡上叠放多个独立 FAB | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt` | 按 KiyoriActionIconStrip 分配统一 48dp 槽，保留监听状态色，卡面归一到形状令牌。 |
| `D01-03` | moderate | Office 子栏返回与阅读设置前进箭头固定物理方向 | `apps/android/src/main/AndroidManifest.xml, apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelControls.kt` | 逻辑导航采用 AutoMirrored，按 KiyoriGlassIconButton 外槽与 KiyoriListRow 处理。分离分组显示名与原回调值，勿反转文档坐标与翻页偏好。 |
| `R02-07` | minor | 文档交接失败提示未使用阅读资源 | `libraries/reader/app/src/main/AndroidManifest.xml, libraries/reader/app/src/main/java/io/legado/app/embedded/DocumentReadActivity.kt` | 在阅读模块增加独立错误资源，沿用 Toast 与 finish，保留取消传播、只读授权、任务栈及脱敏日志。 |

## 自动化契约测试扩充与验证命令

1. 扩充 `KiyoriDshControlsTest` 覆盖剩余弹窗、悬浮窗与外部入口 Activity；
2. 扩充 `KiyoriBottomBarLayoutTest` 与 `KiyoriApplicationSettingsLocalizationTest`，锁死五槽底栏 7 语种资源化与 280dp 窄屏 / 2.0× 大字号可读性；
3. 为 `KiyoriListRow` / `KiyoriSettingsNavRow` 增加 `KiyoriPressable` 焦点与按压语义回归断言；
4. 每波改动完成后使用 `tools/android/select_targeted_tests.py` 跑最小定向单测，波次收口串行执行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`。
