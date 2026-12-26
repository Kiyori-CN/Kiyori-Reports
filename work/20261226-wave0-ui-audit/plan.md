# Route 3 · Wave 2 UI 改造派工单

2026-12-26 · 供总控和三路 Codex 使用。真机渲染、交互、读屏与帧耗均为 `verification_pending`。

[分派](#分派) · [模块统计](#模块统计) · [观感优先级](#观感优先级) · [共享契约](#共享契约) · [工单与测试](#工单与测试) · [逐文件索引](#逐文件索引) · [合流验收](#合流验收)

- 本轮仅在工作区交付 [report.json](report.json) 和本计划。未修改产品、参考仓或目录清单。未投稿、构建或操作设备。以下工作留给取得实施授权的 Wave 2。
- 批次 `20261226-wave0-dsh-ui-gaps`，编号按 `批次/局部 ID` 还原。Kiyori `main` 基线 `68fc7760d3534b1aef3dce568ac951cba609ddd8`，参考 dsh-Go `da15c4d81b3c56b58c070838898fcb7a3df33d73`。
- 沿用 80 条初稿，补 12 条。92 条中 63 条确认静态事实，29 条为条件性风险。已按 Git 对象核对 162 个文件和 380 个闭区间，未重跑全仓扫描。标称尺寸与代码分支不能单独证明实机表现。
- 规范化摘要 `ff7a52ca68def4e6b7e7dd633c76513f8b081cff46740e2d72a7d139174ba351`。文件编号只在此版计划内有效。

## 分派

三路各取一行，每路串行，同一列跨路并行。先交付共享签名，第二段接入，第三段收口。G01 可先写正负夹具，最后在集成树收紧断言。W06 全程由同一位 B 路负责人持有，分两次交付。

| 路 | 第 1 段 | 第 2 段 | 第 3 段 | 工单 | 记录 | P1 | 既有可写文件 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | G05 G02 G07 G06 | G03 G04 A01 A02 A03 | S03 S01 S02 S04 S05 G01 | 15 | 31 | 10 | 38 |
| B | W06 R01 N01 | W01 W02 W04 P01 | W03 W05 R02 P02 | 11 | 29 | 10 | 37 |
| C | T01 T02 T03 B01 P03 | B03 B02 D01 D02 V01 | F01 T04 X01 X02 | 14 | 32 | 5 | 43 |

可复制下段给每路 Codex，替换路号和工单号。

> 执行 Wave 2 [路号] 的 [工单号]。先读工程 AGENTS.md、CONTEXT.md、ADR 0010 和本票正式合同，核对 HEAD、工作区和每个 UID。按 F 编号反查唯一写入集，只处理本票列出的行为。内容漂移时按声明和调用链重新定位，跨票改动交唯一写者。逐条复核条件性风险与既有例外。先写契约用例，再实施，再交付精确差异、命令结果、未验现场和回滚点。遵守实际授权，禁止自行提交、推送或操作设备。

专项 `docs/TODO/ui_style_unification/index.md` 与受影响的正式合同由总控在实施阶段串行维护。三路不改共享文档、版本文件或构建脚本。未分配路径先交总控重新划界。回滚只撤本票差异，先撤调用再撤接口，保留已有工作。

## 模块统计

按报告 module 计数。跨模块引用不重复计入文件总数。

| 模块 | 记录 | P1 | P2 | P3 | 工单 |
| --- | --- | --- | --- | --- | --- |
| 设计系统 | 11 | 5 | 6 | 0 | G05 G02 G07 G06 G01 |
| 主壳 | 4 | 2 | 2 | 0 | G03 G04 |
| 阅读 | 10 | 2 | 6 | 2 | R01 R02 |
| 应用工坊 | 10 | 5 | 5 | 0 | W06 W01 W02 W04 W03 |
| 跨入口 | 1 | 0 | 1 | 0 | W05 |
| 图片生成 | 4 | 1 | 3 | 0 | N01 |
| 播放与悬浮 | 4 | 2 | 2 | 0 | P01 P02 |
| 诊断与外部 | 4 | 0 | 2 | 2 | P03 |
| AI 对话 | 9 | 2 | 5 | 2 | A01 A02 A03 |
| 浏览与文件 | 7 | 1 | 6 | 0 | B01 B03 B02 |
| 文档与音乐 | 4 | 0 | 4 | 0 | D01 D02 |
| 影音 | 2 | 0 | 2 | 0 | V01 |
| 深层设置 | 7 | 1 | 6 | 0 | S03 S01 S02 S04 S05 |
| 工具子页 | 9 | 3 | 5 | 1 | T01 T02 T03 T04 |
| 记忆与扩展 | 4 | 0 | 3 | 1 | X01 X02 |
| 工作流 | 2 | 1 | 1 | 0 | F01 |
| 合计 | 92 | 25 | 59 | 8 | 40 |

## 观感优先级

沿用报告 order 前十项，按入口频度、跨页复用和可见差异排序，与实施优先级分开。下列判断均来自源码。

| 顺序 | 记录 | 派给 | 优先核对 |
| --- | --- | --- | --- |
| 1 | G03-01 | A2 / G03 | 五个常驻短名固定中文，280dp 标称每槽 46.8dp。 |
| 2 | G02-02 | A1 / G02 | 预览标称 328dp，在 280dp 少 48dp，优先看末槽和加号。 |
| 3 | R01-01 | B1 / R01 | 宿主 61–70 在阅读均成 60，先对拍参数再看色差。 |
| 4 | W01-01 | B2 / W01 | 新建 FAB 位于采样提供者的兄弟槽，核对与底栏的来源身份。 |
| 5 | P01-01 | B2 / P01 | 冷启授权弹窗未在本根注入全局外观，保留暗色视频画布。 |
| 6 | N01-01 | B1 / N01 | 仅切换生成模块语言时，抽屉与设备面板存在中文常量。 |
| 7 | G05-01 | A1 / G05 | 列表与设置行绕过统一滚动取消和焦点轮廓，影响复用页面。 |
| 8 | A02-01 | A2 / A02 | 两个目录动作在窄窗同排省略，未绑定时需辨别主次。 |
| 9 | S03-01 | A3 / S03 | 预览、应用与取消需扣除前导缩进，切换主题时最易观察。 |
| 10 | P02-02 | B3 / P02 | 全屏语音手写消息与背景色，反向极性主题包是关键样本。 |

## 共享契约

### 视觉与交互

- 以 `docs/doc-src/decisions/0010_dsh_go_visual_and_interaction_standard.md`、`docs/doc-src/architecture/material_design_system.md`、`docs/doc-src/architecture/kiyori_motion_system.md` 为准。形状取 KiyoriUiShapes 的 6、10、14、20、28dp 与 pill。普通卡 14、分组 20、对话框与抽屉 28。分隔用 KiyoriSurfaceTokens.outlineWidth。按 resolveKiyoriIsDarkSurface 判断极性，检查前景与容器配对。
- KiyoriDshLayoutKit.kt 与 KiyoriPressable.kt 是文件。实际接入 KiyoriListRow、KiyoriListDivider、KiyoriFilterStrip、KiyoriActionIconStrip、KiyoriCompactMetricBar 和 Modifier.kiyoriTactileClickable。标准行最低 52dp，双行 64dp，独立目标至少 48dp。交互行同源 ripple、焦点与缩放，滚动传 inScrollable，保留取消和减少动效。已有 kiyoriPressScale 的胶囊和卡片不叠第二次缩放。selectable、toggleable 与拖动保留原语义。
- Dialog 沿用 KiyoriAlertDialog、KiyoriDialogConfirmButton、KiyoriDialogDismissButton 与 KiyoriOutlinedTextField。BottomSheet 查外壳、内部行、嵌套表单、错误、空态、锁定和 IME。沿用 KiyoriModalBottomDrawer 与 KiyoriDrawerScaffold，保留三态拖动、遮罩、返回与确认顺序。需要确认的筛选禁止改成点选即生效。
- 音乐进度、文档 Initial-pass 滑条、工作流手势节点按用途保留。拍题 24dp 追问、TextFieldState 编辑器和插件字段按字段合同保留。专业画布、视频底色、等宽代码、阅读固定菜单、私密遮罩不可统一涂玻璃。不新增回退路径、持久化状态或依赖。

### LiquidGlass 跨页核对

`LiquidGlass.kt` L92–100、121–148、167–175 为普通浮层基准。按页面有效开关、减少透明、API 33 门槛和节能策略判定，取样与绘制同步。实时关闭时检查既有实体或微霜路径。背景或正文给兄弟浮层提供采样，禁止在包含消费者的祖先上采样自身。

| 路径 | 已核对的分支 | 工单与测试 |
| --- | --- | --- |
| 主壳、文件、文档、工具箱 | KiyoriAppShell.kt L429、FileManagerScreen.kt L483、DocumentViewerShell.kt L89、ToolboxPage.kt L252 已使用实时判定 | 正例。G03 核对切页后的底栏取样，B02 核对反色投影 |
| 预览、底栏、聊天 | 预览 copy(enabled = true)，主底栏按全局，聊天单独启用并叠加后限幅 | G02、G07、A01 分测意图。未决定聊天高段曲线前保留数值，WaterGlass 单独测 |
| 阅读 | ReaderDesign 解码与宿主范围和缺省值不同，顶栏与 FAB 自绘 | R01、R02 验启动及广播、旧修订、固定菜单与投屏 |
| 工坊、图片生成 | KiyoriWebToAppChrome.kt L83–120、188 与 KiyoriImageGenerationChrome.kt L83–124、192 已接快照 | W01、W06 核对兄弟层和 inset。N01 先测语言与设置层 |
| 番剧、题库、市场、音乐 | AnimeScreen.kt L481、QuestionBankScreen.kt L298、UnifiedMarketScreen.kt L253、MusicPlaybackUi.kt L794 已有门控 | V01、T01、X02、D02 区分外层正例和详情、编辑或浮钮局部缺口 |
| 悬浮、崩溃与外部 | 独立窗口不能假定继承主树 CompositionLocal | P01–P03 分测轻量根、服务主题和入口 Activity，无跨窗口取样 |

### 进程与文件边界

- `:reader`、`:webtoapp`、`:nightmare` 是独立 Gradle 模块，也有同名进程。库只经 ReaderChrome、WebToAppDesign 和 ImageGenerationDesign 等既有边界消费宿主能力，不反向 import app。阅读 Intent 键、revision、旧默认迁移与只读 URI 保持。图片生成保留语言 Context、稳定分类键和原版执行器。
- `:crash`、`:repair` 和 `:player` 是进程。主清单 L361–371、469–473、515–518、527–530 分别核对播放器界面和浮窗、崩溃诊断、播放服务、救援。PlayerActivity 未指定 :player，隔离的是 PlayerRuntimeService。不得改 mpv、Surface 租约、服务生命周期、权限、导出范围或请求身份。诊断不引入完整主题包加载。分享、图片编辑、组件选择、Tasker 与 TTS 仅改显示层。
- 工坊固定 upstream、upstream.json、source-patches.json、独立导出壳及生成目录只读。W06 独占 WebToAppDesign.kt、KiyoriWebToAppChrome.kt 与 tools/webtoapp/integration.py。先约定开关、导航行、关闭门控槽。W02、W03、W04 各做下表本地组件，交出上游相对文件、唯一锚点及参数。W06 在对应组件可编译后串行接入 adapt_source，按路径和原片段精确匹配，漂移显式失败。不得误改 REPLACED_UPSTREAM_SOURCES 跳过的副本。独立壳维持原实现，核对暂存后实际调用。
- 保持包名、0.1.0 / 1、路由 ID、偏好键、数据 schema、AIDL/JNI、签名和回传协议。模拟数据覆盖导出、恢复、日志、密码和权限。

## 工单与测试

工单用前缀检索，例如搜索 `/ W01 ·` 可到达工坊首页工单。表中「条件」必须先复现，否则只交反证或表征测试。「静态」表示已确认源码结构，视觉与交互仍待验证。

### 增量文件归属

每票的可写集合等于 F 编号所指路径，加下表本票附加文件、守卫项给出的唯一路径与必要资源。不得从同一 UID 的其他证据推导写权限。以下为拟增或扩测，尚未实施。

| 工单 | 用途 | 唯一附加路径 |
| --- | --- | --- |
| G05 | 扩展现有测试 | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshLayoutKitTest.kt` |
| G03 | 扩展现有测试 | `apps/android/src/test/java/com/kiyori/app/shell/KiyoriShellLayerAndPressableTest.kt` |
| A01 | 扩展现有测试 | `apps/android/src/test/java/com/kiyori/feature/chat/screens/ChatGlassSamplingPlanTest.kt` |
| W02 | 新增工坊本地适配组件 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaSigningControls.kt` |
| W03 | 新增工坊本地适配组件 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaWizardChrome.kt` |
| W04 | 新增工坊本地适配组件 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaPanelDrawer.kt` |

业务资源先复用现有同义键。确需新增时，按工单表的文件名写入对应模块的 `src/main/res/{目录}/`，目录集合为 `values`、`values-en`、`values-es`、`values-id`、`values-ko`、`values-ms`、`values-pt-rBR`。默认中文，键名按模块惯例加入工单短码以避免合并冲突。不创建空文件。R 票根为 `libraries/reader/app`，N 票为 `libraries/nightmare`，W 票为 `libraries/webtoapp`，其余及 W05 为 `apps/android`。跨库文案经已有设计桥和目标语言 Context 传递。G06 只补 es、id、ko、ms、pt-rBR 的 17 个同名键，默认与英语作对照。目录只用于解析上述文件路径。

三个阶段的 F 文件清单先合并去重，再由总控按票分发。测试文件名和新增资源名为建议，基线若变化须重新核对唯一性。每个 Wave2 测试文件按所属模块源码可见性组织夹具。库内测试只碰本库公开或可见边界。不能从库测试反向引用宿主。宿主侧跨模块 Intent 对拍和桥实现检查由 G01 的 app 守卫集成，传入相同的假数据。现有测试扩展与新增用例分工，已有覆盖不复制。

### A 路 · 设计系统、主壳、聊天与设置

#### A1 / G05 · 共享列表、设置与弹层

- 基线写入集为 F005、F079、F080、F160。文案资源使用 `strings_wave2_g05.xml`。
- 先冻结签名，工具箱仅改状态传参。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2G05ContractTest.kt`。渲染 KiyoriListRow、KiyoriSettingsNavRow、KiyoriSettingsExpandableRow、KiyoriDshOverviewCard、KiyoriSheetActionRow 和关闭槽。断言一套交互源、焦点轮廓、滚动取消与减少动效，普通行无伪选中，双目标各一次。展开文案参数保留兼容并改资源默认值。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `G05-01` P1 静态 | 两个共享行只有普通点击反馈。按行轮廓使用 kiyoriTactileClickable 或同源按压实现，非交互行不加语义，尾控件独立。 | 按下、滚动接管、键盘聚焦、禁用和减少动效分别断言，尾部开关不触发行导航 |
| `G05-02` P2 静态 | 共享弹层关闭槽仍按 44dp 排版。保持圆形视觉，将外槽对齐 48dp，校准标题末端留白。 | 带多动作标题测关闭槽四角、相邻点击、RTL 和长标题，关闭只触发一次 |
| `G05-03` P2 静态 | 抽屉动作行的选中状态只影响装饰与字重。区分命令和有状态选项，只为后者加本地化状态或选中语义，复用同源按压与焦点环。保留现有动作名、禁用门控与尾控件。 | 以普通命令、已固定、未固定、带尾槽及保存中为夹具，检查状态仅播一次、取消不触发及双行至少 64dp。 |
| `G05-04` P2 条件 | 概览卡页脚有独立点击源但没有对应缩放反馈。对头部和页脚分别绑定各自的交互源及轮廓，使用 kiyoriTactileClickable 或同源焦点与缩放，去掉重复整卡缩放。 | 四种回调组合分别验证有无点击语义、焦点环、滚动取消、减弱动效和回调互斥。 |

#### A1 / G02 · 玻璃设置与预览

- 基线写入集为 F002。文案资源使用 `strings_wave2_g02.xml`。
- G05 保持共享签名。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2G02ContractTest.kt`。对每个光学参数回放边界和拖动结束，检查公开进度范围与实际提交次数。控件关闭、主动预览、节能和减少透明分组计数，断言预览槽不越界且主标题有底色。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `G02-01` P1 静态 | 玻璃滑杆沿用原生控件，透明度读数越高底色越浓。改 KiyoriSlider 并标不透明度或底色强度，保留范围和既有存储值。 | 0、42、70 三档断言文案语义及 tint 单调性，四滑杆全部走共享实现 |
| `G02-02` P1 条件 | 预览底栏的标称横向占位超过窄屏。依实际宽度分配等权槽，按 KiyoriFloatingCapsuleBottomBar 的测量原则保留独立加号。 | 280、320、360dp 测三槽中心距和图标完整性，拖动不改变槽位 |
| `G02-03` P2 静态 | 预览采样与减少透明效果分支不一致。用 rememberShouldRenderRealtimeLiquidGlass 控制采样，分开处理预览强制展示与实际顶栏的实体背景。 | 组合 API 32/33、省电策略开关及减少透明，检查层创建次数与顶栏背景，禁用实时效果仍能辨认 |
| `G02-04` P2 条件 | 玻璃预设与双开关缺少明确选择语义。复用 KiyoriCapsuleChip 的 selectable 与 48dp 外槽，窄屏改全宽 KiyoriSettingsSwitchRow，预设按 ID 取资源。 | 切预设只有一个语义选中项，自定义值不误选。280dp 双开关各有可见名称和独立状态 |

#### A1 / G07 · 聊天光学参数

- 基线写入集为 F004。无新增业务文案。
- A01 保持独立启用语义。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2G07ContractTest.kt`。纯函数在浮动与嵌入两档增量下检查拐点、上下限和单调性。先锁定当前值，未确认曲线意图前只加表征测试。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `G07-01` P2 条件 | 聊天玻璃的二次限幅会压平高段设置。把叠加和截断抽为纯函数。先确认聊天对比度意图，再按全局上限归一或明确保留专用曲线，不改独立开关和存储值。 | 对拍 0、42、50、54、60、61、70 及两种增量，固定选定曲线端点与单调性，分别验证浅深背景的文字对比。 |

#### A1 / G06 · 共享资源

- 基线写入集为 无，新增五套翻译。补五套 strings_dsh_components.xml。
- 共享键独占，其他票自管新增业务键。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2G06ContractTest.kt`。对拍默认和六套翻译，17 个键按区域读取且参数序号、类型、转义一致。明确阻止误读默认资源通过。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `G06-01` P1 静态 | 17 个共享组件文案键在五个目标语种未见专属翻译。沿现有资源补齐五语种，保持名称与格式参数，优先覆盖读屏状态和短标签。 | 逐个 locale 对拍 17 个键和参数，强制切换后检查搜索、复制、展开与安装状态语义。 |

#### A2 / G03 · 主导航与首页

- 基线写入集为 F007、F008、F009、F011。文案资源使用 `strings_wave2_g03.xml`。
- G05、G06。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2G03ContractTest.kt`。注入 280dp 与侧边 inset，比较五个语义矩形、图文测量及底部 clearance。覆盖七语种短名、横滑取消和首页子动作。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `G03-01` P1 条件 | 五槽主底栏的读屏名走资源，短标题固定中文。以资源区分短名与全名，紧凑时缩减外边距和间距，按实际测量分配高度并同步 clearance。 | 五项在七语种同义，280dp 下槽位互斥且至少 48dp，2× 下逐项可定位并切换 |
| `G03-02` P1 条件 | 首页模式切换与两枚浮钮将视觉高度作为交互布局。按 KiyoriSegmentedPill 与 KiyoriGlassIconButton 分离视觉和 48dp 触区，用主题中性色保留不透明卡底。 | 测选项上下缘、天气长按及窗口计数，回归首页横滑、隐藏 AI 层与焦点，浅深主题均检查 |

#### A2 / G04 · 快捷项与文件首页

- 基线写入集为 F013、F014、F015。文案资源使用 `strings_wave2_g04.xml`。
- G05。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2G04ContractTest.kt`。用假偏好计数打开、固定、拖动、保存、隐藏，逐一验证点击不冒泡。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `G04-01` P2 静态 | 快捷项管理器仍用原生开关和普通点击行。用 kiyoriTactileClickable、KiyoriSwitch、KiyoriListDivider，保留打开、固定、更多三个目标。 | 点击开关不打开工具，拖动取消不闪，保存中不重复提交，颜色选中只播一次 |
| `G04-02` P2 静态 | 文件首页分组的显示开关绕开共享控件。用 KiyoriSwitch 和 KiyoriListDivider，保留拖拽门控、原偏好更新与独立菜单。 | 拖动禁用切换，操作一次只更新对应分组，长路径不挤掉菜单 |

#### A2 / A01 · 对话采样与输入

- 基线写入集为 F082、F083、F084、F086。文案资源使用 `strings_wave2_a01.xml`。
- G07 的曲线不作为采样开关。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2A01ContractTest.kt`。扩展采样真值表，覆盖独立液态、水波纹、两种样式、遮挡与节能热切。外分享队列用假回调验取消、消费和全屏编辑选区。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `A01-01` P1 静态 | 输入与消息采样计划未排除省电和减少透明。在 remember 外按聊天独立启用语义计算实时资格，纳入采样记忆键与纯函数。Modifier.liquidGlass 会强制 enabled，不能直接套用主壳总开关。分开核对 WaterGlass 门控与遮挡。 | 两聊天样式逐项切换省电、减少透明、遮挡和水波纹，检查两层创建与释放，无自采样 |
| `A01-02` P2 条件 | 外部分享选择器叠加两层大边距。用 KiyoriModalBottomDrawer 配 KiyoriListRow 或等宽受控弹窗，保留取消与消费队列。 | 分别分享文字、单文件、多文件，取消不发送，选目标只消费一次，长名称可辨 |
| `A01-03` P3 静态 | 全屏输入仍自组标题和默认分隔。用 KiyoriCompactTopBar 与共享发丝线，保留透明编辑器、选区和提及变换。 | 输入法开合、提及选区、保存和关闭各回写一次，底边无额外空带 |

#### A2 / A02 · 会话详情与工作台

- 基线写入集为 F087、F088、F089、F090、F091、F092。文案资源使用 `strings_wave2_a02.xml`。
- G05。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2A02ContractTest.kt`。长标题与大指标做边界断言，测试目录动作可选性、筛选计数和忙态重命名。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `A02-01` P2 条件 | 变更页未绑定时两个操作都固定单行。空态按 KiyoriEmptyState 突出主操作，次操作窄屏下移，保留失败提示。 | 两个回调齐全和各缺一个都可用，默认路径失败后可再次选择 |
| `A02-02` P2 条件 | 活跃编队摘要把三个指标挤在单行。用 KiyoriCompactMetricBar 或换行 HeroStat 把指标移出标题行，保留二次确认。 | 0 与多成员、长数字、最大字号下指标分别可读，打开设置不触发中止 |
| `A02-03` P2 静态 | 消息和审计工具条线宽及筛选资源未收口。保留现有横向筛选、搜索和成员作用域，按 KiyoriListDivider 统一线宽，资源化所有类别。 | 带所有事件类别切七语种，筛选计数和成员切换正确，五页签大字仍能滚动 |
| `A02-04` P3 静态 | 工作台重命名只有字段已统一。接 KiyoriDialogConfirmButton 与 KiyoriDialogDismissButton，保留去空格和 busy。 | 空白不可保存，相同标题不写入，忙态不能重复确认 |

#### A2 / A03 · 兼容工作区

- 基线写入集为 F094、F095。文案资源使用 `strings_wave2_a03.xml`。
- G01 只查结果。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2A03ContractTest.kt`。语义树查唯一 SAF 添加目标，模拟取消及恢复锁。原生 AlertDialog、OutlinedTextField 调用归零。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `A03-01` P1 静态 | 快捷路径加号没有可读操作名称。加号独立用 KiyoriGlassIconButton 和资源名，路径用 KiyoriCapsuleChip，保留书签长按。 | 语义树含唯一添加目录动作，取消选择不新增，书签长按与选中互斥 |
| `A03-02` P2 静态 | 工作区管理仍有四类原生弹窗及命令空卡。用 KiyoriAlertDialog、KiyoriOutlinedTextField、KiyoriEmptyState 与 KiyoriGlassCard，保留恢复锁。 | 四弹窗分别检查取消、确认、恢复中返回和错误，空命令仅一处提示 |

#### A3 / S03 · 主题包动作

- 基线写入集为 F122。文案资源使用 `strings_wave2_s03.xml`。
- 沿用现有主题 owner。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2S03ContractTest.kt`。假主题包验证预览、取消、应用、出错和锁定，长名称不挤掉下一步。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `S03-01` P1 条件 | 主题包应用与取消挤在缩进后的 34dp 行。按 KiyoriPrimaryButton 和次操作分级，窄屏撤掉前导缩进并换行，触区至少 48dp。 | 280dp、2×、长译名下预览和提交均可达，取消恢复原包，忙态禁用 |

#### A3 / S01 · 账户和网络代理

- 基线写入集为 F114、F115、F116、F117。文案资源使用 `strings_wave2_s01.xml`。
- G05。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2S01ContractTest.kt`。每个重置入口分别断言关闭清空、禁用和一次切换。来源重复选择可取消，假回调不改网络。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `S01-01` P2 静态 | 账号找回两处各自实现重置密码开关。改用 KiyoriSettingsSwitchRow，保留各自的字段清空和 busy 禁用。 | 点击标签或开关都只翻转一次，关闭清空两字段，忙态不变 |
| `S01-02` P2 静态 | 网络代理筛选条与规则开关未接入共享控件。KiyoriSwitch 与 KiyoriFilterStrip 分组，允许取消的来源显式处理重复选择，动作短名资源化。 | 验证来源全选及二次取消、计数、已选规则与禁用态，仅测试界面回调 |

#### A3 / S02 · 预设、权限与展开

- 基线写入集为 F118、F119、F120、F121。文案资源使用 `strings_wave2_s02.xml`。
- G05 先交展开行。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2S02ContractTest.kt`。检验 0 秒含义、动态计数和二次激活。展开行只播报一次状态，写入锁阻止触发。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `S02-01` P2 静态 | 三组预设与筛选绕过胶囊选择语义。超时保留换行并使用 KiyoriCapsuleChip，其他两处按 KiyoriFilterStrip 处理。 | 0 秒语义保持为从不，权限计数变化不清除选择，预设切换保留窄屏单列 |
| `S02-02` P2 静态 | 工具权限展开行缺少状态与按压联动。参考 KiyoriSettingsExpandableRow 的结构，显式传本地化说明。该组件本身仍为普通点击，需由 G05 统一按压与展开状态，工具权限页避免重复朗读。 | 关闭与展开可听辨，写入锁定不响应，滚动取消无残留高亮 |

#### A3 / S04 · 首启与重看

- 基线写入集为 F123。文案资源使用 `strings_wave2_s04.xml`。
- 引导路由保持。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2S04ContractTest.kt`。参数化六页进度、跳过与返回位置，检测重复手势和首启同意状态变化。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `S04-01` P2 条件 | 引导重看标题和进度缺少大字空间。按 KiyoriCompactTopBar 的最小高度思路给进度第二行，保留唯一触摸手势入口。 | 六页逐屏测试首启和重看、返回占位、横滑取消及读屏焦点，不改变同意流程 |

#### A3 / S05 · Codex 表单

- 基线写入集为 F156。文案资源使用 `strings_wave2_s05.xml`。
- G05。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2S05ContractTest.kt`。验证字数上限、目录规则与打开 IME 后的可达性，模拟剪贴板一次复制，无真实配置。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `S05-01` P2 静态 | Codex 两个编辑抽屉和配置预览的动作规格分散。复用 KiyoriSheetActionRow 的排版与 KiyoriPrimaryButton，按可用宽度换行。保留 KiyoriOutlinedTextField、等宽预览和复制状态，操作文案资源化。 | 280dp、2.0× 加 IME 验证清空、跟随默认和保存。保持 2000 与 512 限制、路径判断、去空格与禁用规则，复制只用模拟数据。 |

#### A3 / G01 · 源集守卫

- 基线写入集为 F001、F003。无新增业务文案。
- 全部收口后定版，先准备夹具。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2G01ContractTest.kt`。以 20 根为基准，壳层、兼容目录及各库桥分组收紧。正夹具含换行、别名、限定名，负夹具含声明、注释、字符串、领域 Card 和三处手势例外。限定到函数用途。单列 Dialog、Sheet 和字段，核对替换后的有效输入，禁止扩大豁免。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `G01-01` P1 静态 | 20 域守卫已命中玻璃设置滑杆，整文件豁免仍会漏检。保留零回退断言，按符号和调用用途缩小白名单，增补壳层、兼容及独立库分层检查，区分导入别名与领域 Card 类型。 | 用 Slider、限定名、换行、别名和 ChatGroupScope.Card 正负夹具验证，玻璃页改后原范围为零，三处仅放行原用途 |

### B 路 · 跨进程、工坊与悬浮窗口

#### B1 / W06 · 工坊桥与暂存接线

- 基线写入集为 F041、F054、F055。无新增业务文案。
- 先定接口，再由本票独占接入 W02–W04。
- 新增守卫 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/Wave2W06ContractTest.kt`。核对固定输入、替换集合和适配命中次数，漂移必须显式失败。桥检验开关单次触感、导航行状态、弹层锁及独立壳隔离。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `W06-01` P1 静态 | 签名开关走工坊独立配色，未使用宿主对比策略。由工坊设计桥为宿主路径提供统一 Switch 插槽，保留原 thumbContent、禁用与单次触感。集中处理其他工坊改造的生成接线。 | 用明亮与暗色强调色、禁用和自带图标逐项检查，点行与开关均只变更一次，不修改签名状态所有者。 |

#### B1 / R01 · 阅读解码与玻璃

- 基线写入集为 F016、F020、F021、F022、F023、F024、F025、F026、F038。无新增业务文案。
- 桥的签名先于 R02。
- 新增守卫 `libraries/reader/app/src/test/java/io/legado/app/embedded/Wave2R01ContractTest.kt`。用同一套 Intent 输入对照宿主和接收端，测试缺字段、旧修订、运行中节能切换和反向明暗。监听注册数与释放数相等。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `R01-01` P1 静态 | 阅读端把宿主 61–70 截为 60。保持 Intent 键和 revision 规则，按 ReaderHostAppearance 统一默认值和范围，不反依赖 app。 | 用 0/42/60/61/70、缺字段与乱序修订做跨库对拍，启动和广播得到相同结果 |
| `R01-02` P1 静态 | 阅读顶栏与悬浮按钮没有使用省电标志。经 ReaderChrome 提供统一实时判定，生产者和消费者同门控，沿用现有微霜或普通按钮样式。 | 模拟 API 32/33、运行中省电切换、策略关闭、减少透明，检查采样与绘制计数，退出后无监听残留 |
| `R01-03` P2 条件 | 旧书源弹层用系统夜间标志选择玻璃色。从同一 appearanceResolver 取实际极性与 sheet 角色，保留 BottomSheetBehavior 和脚本接口。 | 亮系统深应用和反向各开一次旧窗口，检查背景、拉柄触区与返回 |

#### B1 / N01 · 图片生成

- 基线写入集为 F058、F061、F062。文案资源使用 `strings_wave2_n01.xml`。
- 不改生成内核。
- 新增守卫 `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/Wave2N01ContractTest.kt`。宿主与模块使用相反语言，核对四或五类重排与可选页消失、RTL、保存键和四种日志动作。禁止实发日志。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `N01-01` P1 静态 | 图片生成独立语言没有覆盖抽屉和设备面板。从 Nightmare 当前语言 Context 解析资源，经现有 Chrome 接口传递，保留快捷入口计数和导航互斥。 | 仅切换图片生成语言，确认导航、清除、状态与关闭说明同步，宿主语言不变 |
| `N01-02` P2 静态 | 设置目录绕过共享行反馈和发丝线。使用 KiyoriSettingsNavRow 及 KiyoriSettingsRowDivider，键和 SaveableStateProvider 保持原样。 | 四类及五类配置分别验证标签、按压取消、减弱动效、返回分类后状态保持 |
| `N01-03` P2 静态 | 日志导出说明未跟随模块语言。保留日志数据、脱敏与分享流程，沿用原弹窗桥，给不同动作提供本地化标题和范围说明。 | 空、错误筛选、加载和导出对话框的语义快照含四个不同名称，不实际外发 |
| `N01-04` P2 静态 | 设置分类的进入与局部返回未采用镜像导航图标。分类接带 AutoMirrored 箭头的 KiyoriSettingsNavRow，局部返回用 AutoMirrored.ArrowBack，资源化带分类名的标签，保留原返回分派。 | 注入有、无 page 两个环境，LTR 和 RTL 下进入与返回方向互反。动态移除性能分类不串页，返回仅触发一次。 |

#### B2 / W01 · 工坊首页

- 基线写入集为 F039、F040。文案资源使用 `strings_wave2_w01.xml`。
- W06 提供导航行。
- 新增守卫 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/Wave2W01ContractTest.kt`。假 backdrop 记录底栏和 FAB 的身份及取样层级，注入 0、24、48dp 安全区检查消费一次，验证 RTL 和项目切换。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `W01-01` P1 静态 | 新建项目按钮不在首页的正文采样范围内。把按钮与底栏并置到 WebToAppDesign.FloatingBackdropBox 的 overlay，按实测底栏高度留位，不把消费者录入自身。 | 滚动项目页时两者取得同一非空采样源，省电均停止采样，非项目页不显示新建 |
| `W01-02` P1 条件 | 工坊首页底部安全区可能消费两次。明确 Scaffold 与 overlay 的唯一 inset 所有者，在实加 padding 处消费，区分带 bottomBar 的子页。 | 注入 0/24/48dp 底栏，量胶囊离安全区底边差值恒定，横屏侧栏和 IME 不重复留白 |
| `W01-03` P2 条件 | 工坊项目操作抽屉四项等宽且单行。用 KiyoriActionIconStrip 的分组原则，窄屏两列或列表，标签和搜索说明走模块资源。 | 七语种验证四项全名与顺序，点击预览、编辑分别保持对应项目，搜索清空后焦点可用 |
| `W01-04` P2 静态 | 工坊工具行保留普通点击与固定右箭头。由 W06 单独维护 WebToAppChrome 行插槽，宿主委托 KiyoriSettingsNavRow 或 KiyoriListRow。W01 只接入调用、镜像前进箭头并资源化标签。 | 对 17 个调用点核对原回调，长译文和 RTL 检查双行至少 64dp、滚动取消、键盘聚焦及一次激活。 |

#### B2 / W02 · 打包与签名

- 基线写入集为 F042。文案资源使用 `strings_wave2_w02.xml`。
- W06 负责接入适配。
- 新增守卫 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/Wave2W02ContractTest.kt`。用虚拟字段切换显隐，断言相邻字段不变、重开遮蔽、语义无明文。状态表验证构建与安装互斥。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `W02-01` P1 条件 | 构建主操作只获得其他按钮排完后的剩余宽度。用 KiyoriPrimaryButton 同规格主行，窄屏将 AAB 和打开移入次行或操作抽屉，签名状态独立资源化。 | 已安装与未安装、构建失败、取消中、可安装逐态测量，主操作完整且不可双击 |
| `W02-02` P1 静态 | 三组签名显隐按钮没有名称且导入两字段联动。采用本地化显示或隐藏动作与明确作用域，字段独立显隐，沿用 WtaAlertDialog 和原校验。 | 仅用虚拟输入验证三个入口均能按名称定位，切换一栏不改变另一栏，关闭重开回到遮蔽，语义不包含输入值 |

#### B2 / W04 · 工坊子面板

- 基线写入集为 无，见增量文件归属。文案资源使用 `strings_wave2_w04.xml`。
- W06 先提供关闭契约。
- 新增守卫 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/Wave2W04ContractTest.kt`。六个实例按 1、1、2、2 核对，关闭锁分别覆盖 Back、外点、拖动。导出壳与独立上下文不得依赖宿主。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `W04-01` P2 静态 | 六处子面板仍直接构造 Material 底部弹层。工作台内接 WebToAppDesign.ModalBottomDrawer。先补齐关闭门控契约，隔离或独立导出壳保留自有实现。 | 逐个实例验证标题、可用高度、锁定时 Back/外点/拖动均不关闭，独立壳不依赖宿主 |

#### B2 / P01 · 播放器与小窗

- 基线写入集为 F063、F066、F067。文案资源使用 `strings_wave2_p01.xml`。
- P03 独占宿主清单。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2P01ContractTest.kt`。给定窗口约束断言关闭、还原与暂停目标不重叠。模拟权限往返和过期 requestId，视频层不变。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `P01-01` P1 条件 | 独立播放器根只继承环境主题。在 Activity 根应用现有 KiyoriTheme，保留继承型浏览器主题，改 KiyoriAlertDialog，保持 requestId 校验和暗色视频层。 | 冷启播放与应用内播放分别检查强制深浅、权限返回和更换请求，旧请求不继续 |
| `P01-02` P1 静态 | 小窗按窗口比例主动缩小触摸目标。按宽高分档保留关闭、还原、暂停的独立 48dp 槽，次操作进可访问菜单并资源化。 | 给定尺寸验证目标互不覆盖，拖动、快进、下一集和恢复可达，核实实际允许的最小窗口 |

#### B3 / W03 · 创建向导与预览

- 基线写入集为 无，见增量文件归属。文案资源使用 `strings_wave2_w03.xml`。
- W06 接线，W01 独占 WtaScaffold。
- 新增守卫 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/Wave2W03ContractTest.kt`。模拟网页历史、保存中与短窗 IME，验证 Back 优先级、标题与动作的测宽分支。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `W03-01` P2 条件 | 网页向导保存条仍用高投影双按钮。按 KiyoriSurfaceTokens 的零色调与发丝线实现 Wta 底栏，按宽度换行，沿用现有忙碌状态。 | 预览保存中、可保存、键盘打开时主次动作可见，返回先收键盘，内容底部只补一次 |
| `W03-02` P2 静态 | 两种预览绕过工坊已安装的紧凑顶栏。复用 WtaTopBar 到 CompactTopBar 的桥。保留离线 WebView 优先返回与保存，HTML 次操作可折叠。 | 验证两层网页返回、缺件提示、刷新及窄屏工具菜单，不改预览进程和地址 |

#### B3 / W05 · 跨入口会话

- 基线写入集为 F056、F057。文案资源使用 `strings_wave2_w05.xml`。
- 仅两处宿主 Activity。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2W05ContractTest.kt`。同主题启动两个假入口，对拍顶栏背景和 inset，验证返回原来源与抽屉焦点。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `W05-01` P2 静态 | 工坊与阅读带回的 AI 顶栏使用不同底色。统一调用 KiyoriCompactTopBar 的导航及标题槽，保留各自抽屉、系统栏与 IME 所有者。 | 两入口分别测试长标题、抽屉、键盘与返回来源，顶栏不重复占用状态栏 |

#### B3 / R02 · 阅读正文与书源

- 基线写入集为 F027、F030、F031、F032、F034、F035、F036、F037、F157。文案资源使用 `strings_wave2_r02.xml`。
- R01。
- 新增守卫 `libraries/reader/app/src/test/java/io/legado/app/embedded/Wave2R02ContractTest.kt`。固定菜单与投屏分别计采样，验证四标签滚动、长按不串触、私密遮罩、书源形状、搜索输入与失败取消。内部聊天先核对嵌入路由。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `R02-01` P2 条件 | 正文固定菜单仍挂载通用采样层。保留实色主菜单，以投屏等实际消费者与效果策略共同决定挂载。 | 普通翻页和菜单不采样，投屏面板按需接入，关闭后释放且旧阅读偏好保持 |
| `R02-02` P2 条件 | 正文样式四选项未启用已有滚动能力。按实际文字宽度启用 CardTabRow 已有滚动分支，参照 KiyoriFilterStrip 保留 48dp 交互槽。 | 大字与长译文下选中项自动可见，信息与更多子路由返回恢复原页 |
| `R02-03` P3 静态 | 书源分组仍裁为旧 12dp。沿用 ReaderMistDimensions.controlCardRadius 和阅读缩放函数，保持现有单选语义。 | 比较不同角倍率下分组和发现行的轮廓，复测选中与清除 |
| `R02-04` P2 条件 | 书籍详情的作者与来源紧邻且没有统一热区。保留动态色和私密遮罩，按 KiyoriListRow 的目标间距为两行独立留位，补长按说明。 | 分别点两行交界与长按作者，回调互斥，锁定态不泄露被遮信息 |
| `R02-05` P2 静态 | 内容质量筛选仍用三块原生填充输入框。用阅读本地字段封装对齐 KiyoriOutlinedTextField 的形状、颜色与辅助文本，保留 SearchIntent。 | 逐项输入后滚动、切换键盘和启动任务，说明与禁用状态完整可达 |
| `R02-06` P2 条件 | 内部聊天回到底部按钮关闭了最小尺寸约束。按 KiyoriGlassIconButton 保留 36dp 视觉与 48dp 外槽，先确认嵌入路由可达性。 | 分别验证内部与宿主入口，滚动后单击只触发一次追尾，流式更新不抢焦点 |
| `R02-07` P3 静态 | 文档交接失败提示未使用阅读资源。在阅读模块增加独立错误资源，沿用 Toast 与 finish，保留取消传播、只读授权、任务栈及脱敏日志。 | 模拟普通失败、取消与成功。仅普通失败显示一次对应语言提示，不泄露 URI 或正文，外部导入提示不变。 |

#### B3 / P02 · 悬浮主题

- 基线写入集为 F068、F069、F071、F072、F073。文案资源使用 `strings_wave2_p02.xml`。
- 无服务控制。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2P02ContractTest.kt`。在两棵 ComposeView 读 LocalContentColor，区分容器前景和显式媒体色，反向极性主题覆盖语音状态。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `P02-01` P2 条件 | 悬浮根缺少明确的默认前景色。在服务主题投影 onBackground，卡面局部指定 onSurface 或对应容器色，沿用回调快照。 | 用深色快照在两个根挂无显色文本及图标探针，检查继承值和实际对比，显式媒体色不变 |
| `P02-02` P2 静态 | 全屏语音的容器与消息色绕开主题包。用 resolveKiyoriIsDarkSurface、晨雾层及语义色投影，保留波形、粒子和相位动画。 | 对浅、深、反色背景包检查消息、芯片和底栏成对前景，录音相位仍可辨 |

### C 路 · 工具、内容、工作流与外部入口

#### C1 / T01 · 题库附件

- 基线写入集为 F125。文案资源使用 `strings_wave2_t01.xml`。
- 不动题库数据。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2T01ContractTest.kt`。三图夹具按序号和边缘点击删除中图，校验剩余次序、焦点与 48dp 互斥槽。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `T01-01` P1 静态 | 题图移除操作直接绑定在 14dp 图标。保留图形大小，加 48dp 外部按钮和带序号的资源名，FlowRow 按实宽换行。 | 添加三图，按语义和边缘点击中图，仅删除第二项，重排后序号与焦点一致 |

#### C1 / T02 · 图片与剪辑导出

- 基线写入集为 F126、F129、F130。文案资源使用 `strings_wave2_t02.xml`。
- 不得实发文件。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2T02ContractTest.kt`。假回传目标覆盖 API 29 分界、指定输出与普通导出，状态机每次只能派发一条命令。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `T02-01` P1 条件 | 外部编辑导出最多三个次动作挤在一行。保留首要返回动作，次操作按 KiyoriListRow 分行或自适应换行，保持 DeferredExportAction 互斥。 | 回传、内部保存及指定输出三分支下 2× 字号和 IME 可滚达全部操作，点击只派发一次 |
| `T02-02` P2 条件 | 剪辑导出页各阶段固定双列并重复默认线。KiyoriPrimaryButton 配状态说明和独立取消，窄屏纵排，使用 outlineWidth。 | 空闲、进行中、取消中与失败的可点击集合正确，2× 下取消入口完整 |

#### C1 / T03 · 天气与监控

- 基线写入集为 F131、F132、F133。文案资源使用 `strings_wave2_t03.xml`。
- 不给监控服务发命令。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2T03ContractTest.kt`。横屏侧切口和 2.0× 下核对顶栏位置，验证四项滚达、唯一单选和锁定不写。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `T03-01` P2 条件 | 天气城市和设置各自固定顶栏高度。改 KiyoriCompactTopBar，保留安全区唯一消费和天空页独立配色，抽取标题资源。 | 侧切口、三键与键盘切换时标题不裁切，顶边仅消费一次，返回恢复天空页 |
| `T03-02` P1 条件 | 采样间隔弹窗用非滚动列承载四条长说明。改为有界可滚列表与 selectableGroup，按 KiyoriChoiceDialog 模式保留说明和记录锁。 | 短屏 2× 能滚到末项并关闭，读屏恰有一个选中项，记录中选择无效 |

#### C1 / B01 · 浏览器与媒体抽屉

- 基线写入集为 F097、F098、F099、F161。文案资源使用 `strings_wave2_b01.xml`。
- 只用稳定共享接口。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2B01ContractTest.kt`。语言互换与刷新禁用走状态表，字号只结束提交一次。媒体能力排列组合核对入口、可用性与回调。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `B01-01` P1 条件 | 翻译条在语言选择之间只给互换 28dp。按 KiyoriGlassIconButton 外槽重排，次操作移到第二行或更多，保留进度与还原状态。 | 自动识别禁用互换，手动语言可互换，280dp 与 2× 还原、收起和设置不误触 |
| `B01-02` P2 静态 | 网页字号与拦截开关留在壳层原生控件。使用 KiyoriSlider 和 KiyoriSwitch，透传步数、完成回调和刷新禁用。 | 滑动与加减边界一致，结束提交一次，刷新中禁止二次切换 |
| `B01-03` P2 静态 | 浏览器媒体候选动作抽屉仍指定两处 16dp 卡片。摘要卡采用 KiyoriUiShapes.card，动作组采用 groupCard，动作文本按资源解析，保留现有抽屉、动作行与发丝线。 | 核对音频和视频、可播与仅可下载、支持与不支持小窗的动作集合，280dp 大字能到达末项且只触发一次。 |

#### C1 / P03 · 诊断、组件与系统入口

- 基线写入集为 F065、F074、F075、F077、F078。文案资源使用 `strings_wave2_p03.xml`。
- 清单只改三项标签。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2P03ContractTest.kt`。用假数据测试异常和重试、表格双向滚动、侧边切口和组件单次结果。解析清单，除三处 label 外组件属性及过滤器保持。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `P03-01` P2 条件 | 崩溃窗口只跟随深浅两档。沿用轻量依赖，静态令牌配 KiyoriPrimaryButton 和可增高标题，避免为崩溃路径加载完整主题包。 | 模拟加载、缺失、失败、就绪及播放器来源，2× 可重试、返回，恢复中不重复触发 |
| `P03-02` P3 静态 | 救援页保留实色默认顶栏与独立卡片。采用轻量 KiyoriFloatingTopBar 布局与 KiyoriGlassCard 静态层，保持表格双向滚动。 | 空数据和长结果下标题、操作与表格可达，不执行真实数据恢复 |
| `P03-03` P2 静态 | 桌面组件选择缺少共享列表按压与横向安全区声明。采用 safeDrawing 顶部及横向边和 KiyoriListRow，保留取消与选择结果回传。 | 侧切口下取消完整，空列表可退出，键盘选择一次只回传一个组件 |
| `P03-04` P3 静态 | 两个 Tasker 配置入口和语音引擎的系统标签写死。仅将三处 label 指向字符串资源，保留产品名、组件、导出标志、过滤器和服务元数据。 | 校验合并清单只改变标签引用，按 locale 读取三项资源，外部宿主显示与重载另验。 |

#### C2 / B03 · 文件设置与过滤

- 基线写入集为 F153、F154、F155。文案资源使用 `strings_wave2_b03.xml`。
- 两条记录共用设置页。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2B03ContractTest.kt`。扩展过滤测试为多语言错误、边界、取消和两类目标。四类路径检查错误保留、滚动取消与保存一次。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `B03-01` P2 静态 | 大小过滤抽屉的操作和字段提示未随语言切换。保留 KiyoriModalBottomDrawer、KiyoriDrawerScaffold 与单选组，接 KiyoriPrimaryButton 和取消槽，入口与选项共用带参数的资源，测试按当前语言取值。 | 分别验证图片和文档偏好。0、负数、溢出禁用提交，取消零写入，合法 KB 仅换算并提交一次，280dp 加 IME 仍可确认。 |
| `B03-02` P2 静态 | 四个路径设置行和编辑弹窗保留局部按压与动作样式。保留路径占满正文的布局，采用 KiyoriListRow 的标题结构或同轮廓 kiyoriTactileClickable，接 KiyoriDialogConfirmButton 与 KiyoriDialogDismissButton，文案走资源。 | 四种入口用长路径和 RTL 验证单次打开、滚动取消、保存错误不关闭及空值规则，沿用 Linux 工作区独立校验。 |

#### C2 / B02 · 文件菜单与重命名

- 基线写入集为 F100、F102。文案资源使用 `strings_wave2_b02.xml`。
- 不改存储。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2B02ContractTest.kt`。把 background 和 surface 极性设反，断言菜单按 surface 取色，Done 和确认共用未知结果锁。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `B02-01` P2 静态 | 文件上下文面板按背景决定投影极性。复用 resolveKiyoriIsDarkSurface 和 bottomSheetShadowElevation，对齐 KiyoriDraggableBottomDrawer，保留遮罩与滚动。 | 用相反极性的 background 和 surface 验证拉柄、投影、圆角，返回只关菜单 |
| `B02-02` P2 静态 | 重命名确认没有复用忙态按钮且状态文案固定中文。接 KiyoriDialogConfirmButton，资源化动作，保持未知状态禁止重提。 | 空值、重复名、运行中、未知结果和正常提交，Done 与按钮行为一致 |

#### C2 / D01 · 文档与 Office

- 基线写入集为 F103、F104、F106、F107。文案资源使用 `strings_wave2_d01.xml`。
- 不改文档命令。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2D01ContractTest.kt`。把斜拖、返回、撤销、重做和清除分开注入，检查 Initial-pass 独占。强制 RTL 仅改变逻辑方向。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `D01-01` P2 静态 | 小说样式主动降低交互布局下限。按 KiyoriSettingsSwitchRow 恢复 48dp 外槽，滑条保留触摸独占，不批量替换。 | 相邻按钮边缘无串触，斜向拖动不带动面板，预览取消后恢复原值 |
| `D01-02` P2 条件 | 批注清除与撤销重做紧邻 34dp。参照 KiyoriActionIconStrip 留足独立目标，分离清除与撤销组，长说明可换行。 | 三按钮与书签删除的语义边界互斥，左右边缘点击只调用预期动作 |
| `D01-03` P2 静态 | Office 子栏返回与阅读设置前进箭头固定物理方向。逻辑导航采用 AutoMirrored，按 KiyoriGlassIconButton 外槽与 KiyoriListRow 处理。分离分组显示名与原回调值，勿反转文档坐标与翻页偏好。 | 在 LTR、RTL 逐项进入并返回原分组，断言图标方向、语义顺序、独立 48dp 槽和原命令参数。 |

#### C2 / D02 · 音乐

- 基线写入集为 F108、F109。文案资源使用 `strings_wave2_d02.xml`。
- 不得改进度条例外。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2D02ContractTest.kt`。单曲与多曲检查随机动作和选中播报，专用轨道触摸保持。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `D02-01` P2 静态 | 搜索类型与榜单动作仍按紧凑视觉尺寸布局。用 KiyoriFilterStrip 的外槽与选择语义，榜单动作按玻璃图标外槽处理，保留进度条例外。 | 切类型只更新一次，单曲不露随机，多曲播放准确，长名称下两按钮不互盖 |

#### C2 / V01 · 番剧与视频

- 基线写入集为 F111、F112、F113。文案资源使用 `strings_wave2_v01.xml`。
- 不改播放会话。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2V01ContractTest.kt`。按详情、选源、选集、试看和无字幕组合断言主次动作。验证 FAB 与采样层无循环。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `V01-01` P2 静态 | 番剧详情观看入口未采用悬浮材质。用 KiyoriLiquidGlassExtendedFab，在详情实际层级确认兄弟采样，保留选源与返回。 | 开关、省电、选源和选集分别核查，返回先退路线再退抽屉 |
| `V01-02` P2 静态 | 视频详情播放下载与字幕层级各自排版。KiyoriPrimaryButton 承担播放，保留可流动次操作，使用 0.5dp 分隔与资源化状态。 | 单集、多集、试看、无字幕和重试状态逐项检查，禁用规则不改变 |

#### C3 / F01 · 工作流节点与展开菜单

- 基线写入集为 F145、F147、F148。文案资源使用 `strings_wave2_f01.xml`。
- 保留画布手势例外。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2F01ContractTest.kt`。语义、键盘、短按、长按各执行一次。拖动取消零点击，缩放后节点命中不变，菜单只旋转图标。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `F01-01` P1 静态 | 画布节点未给触控回调提供等价语义动作。保留自定义拖动和几何例外，补充命名的语义操作、键盘激活、明确取消路径和同源反馈。 | 语义点击与长按各触发一次，拖动或取消不触发点击，缩放后对应正确节点 |
| `F01-02` P2 静态 | 列表与详情使用两套展开按钮。统一 KiyoriLiquidGlassFab 的图标动画及展开状态，内容采样和 FAB 分层。 | 展开、收起、返回、禁用动效和省电组合下，图标状态与菜单一致且只触发一次 |

#### C3 / T04 · 拍题、SQL、日志与调试

- 基线写入集为 F134、F135、F136、F137。文案资源使用 `strings_wave2_t04.xml`。
- G01 管例外。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2T04ContractTest.kt`。锁定拍题 24dp 例外，验证空草稿禁发、SQL 值定位、日志追尾门槛、调试动作独立。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `T04-01` P2 静态 | 拍题追问提示与操作名称固定中文，24dp 为已登记例外。保留已登记的 24dp 胶囊与三行限制，将操作说明、占位与复制反馈改为资源，保持草稿所有权。 | 空草稿与缺少会话禁发，三行输入、键盘关闭和取消不丢草稿 切换语言验证发送名称与复制反馈，例外只覆盖既有追问字段。 |
| `T04-02` P2 静态 | SQL 可访问列表的单元格点击行没有最低高度。使用 KiyoriListRow 或等价 48dp 交互行，保留完整值弹窗及表格模式。 | 单行、空值和长值分别按键盘及点击选取，打开正确列，分页后仍可读 |
| `T04-03` P2 静态 | 日志回到底部按钮缩到 44dp 且缺本地列表采样。恢复完整外槽，列表与按钮拆为 KiyoriLiquidGlassBackdropBox 两层。 | 超过 12 条且离开末尾才出现，点击追尾，省电释放层，Snackbar 不遮挡 |
| `T04-04` P3 静态 | 调试工具在玻璃卡上叠放多个独立 FAB。按 KiyoriActionIconStrip 分配统一 48dp 槽，保留监听状态色，卡面归一到形状令牌。 | 最小化回调存在和缺席都检查，监听和分析状态可独立辨别 |

#### C3 / X01 · 记忆目录与图谱

- 基线写入集为 F138、F139、F140。文案资源使用 `strings_wave2_x01.xml`。
- 不改图模型。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2X01ContractTest.kt`。路径验证、默认空间和取消分别计数。图谱空选不触发删除，连线手势与浮层互斥。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `X01-01` P2 静态 | 记忆目录内层对话框仍是原生表单。KiyoriAlertDialog 与 KiyoriOutlinedTextField，保留默认空间约束、路径错误和一次性确认。 | 新增、改名、删除与路径错误各走原回调，Back 只关顶层 |
| `X01-02` P2 静态 | 图谱与列表浮动操作均绕开玻璃组件。列表用 KiyoriLiquidGlassExtendedFab，图谱选中后用动作条分组保留红色危险语义，采样不含控件。 | 列表、框选、空选和连线各态验证，操作不误触节点，删除仍需确认 |

#### C3 / X02 · 市场与脚本

- 基线写入集为 F141、F142、F144。文案资源使用 `strings_wave2_x02.xml`。
- CustomScaffold 只读。
- 新增守卫 `apps/android/src/test/java/com/kiyori/ui/components/Wave2X02ContractTest.kt`。登录前后验证发布动作，脚本区长行与键盘覆盖，执行中只读。

| UID 末段 | 遗漏与目标组件 | 最低验收条件 |
| --- | --- | --- |
| `X02-01` P2 静态 | 发布按钮未跟随市场浮层样式。用 KiyoriLiquidGlassFab 和页面兄弟采样，外层已消费时不重复加安全区。 | 未登录不显示，登录发布一次，三键和横屏下检查底距及省电状态 |
| `X02-02` P3 静态 | 脚本编辑器外壳留有旧圆角和固定高度。按 KiyoriUiShapes.card 和行数约束调整，保留等宽编辑、执行只读及参数多行。 | 2× 和 IME 下光标可见，执行中不可写，长 prompt 不退化成单行 |

## 逐文件索引

下表覆盖报告内全部 162 个不同路径，逐文件只列一次。可写项按唯一写者归组，只读项按首条引用或适配票归组，跨模块引用列出全部 ID 与行段。编号按报告首次出现分配，不随表格排序变化。共 118 个既有候选写入路径、9 个上游改造定位路径、35 个其他只读依据。工单表另列的新增路径和扩测入口不在此数内。

角色中「因」指源码定位，「关」指相关逻辑，「入」指入口，「测」指测试，「约」指合同，「资」指资源。所有行号均从 1 起且两端包含。角色与写权限独立。标为只读的上游输入须按对应工单走 W06 接线。

[设计系统](#设计系统) · [主壳](#主壳) · [阅读](#阅读) · [应用工坊](#应用工坊) · [跨入口](#跨入口) · [图片生成](#图片生成) · [播放与悬浮](#播放与悬浮) · [诊断与外部](#诊断与外部) · [AI 对话](#ai-对话) · [浏览与文件](#浏览与文件) · [文档与音乐](#文档与音乐) · [影音](#影音) · [深层设置](#深层设置) · [工具子页](#工具子页) · [记忆与扩展](#记忆与扩展) · [工作流](#工作流)

### 设计系统

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F003 | A3 / G01 | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogAndFieldContractTest.kt` | G01-01 测13–24,测37–53,测65–81 / T04-01 测70–81 |
| F001 | A3 / G01 | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt` | G01-01 测22–54,测56–79,测82–89 |
| F002 | A1 / G02 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt` | G01-01 关49–50,关724–734 / G02-01 因164–238,因683–735 / G02-02 因123–138,因518–580 / G02-03 因135–152,因339–353,因393–430,因465–485,因526–538 / G02-04 因240–273,因613–676,因747–780 / R01-01 关164–178 / G07-01 关164–177 |
| F006 | 只读 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt` | G02-03 关359–392 |
| F160 | A1 / G05 | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt` | G05-03 入687–727 |
| F005 | A1 / G05 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt` | G02-01 关243–266 / G02-04 关876–902 / G05-02 因1020–1062,因1108–1115 / B01-02 关187–207,关243–266 / W06-01 关187–231 / S05-01 关1124–1143 / G05-03 因1124–1157,因1185–1224 / B01-03 关120–126 |
| F079 | A1 / G05 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt` | G05-01 因580–627,因662–718 / G06-01 关755–774,关988–1012,关1128–1155 / D01-03 关719–725 / G05-04 因275–300,因360–383 |
| F080 | A1 / G05 | `apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt` | G05-01 因233–275 / S02-02 关503–559 / W01-04 关217–233 / N01-04 关319–329 |
| F162 | 只读 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriMotion.kt` | G05-04 关204–229 |
| F081 | 只读 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt` | G05-01 关109–121,关215–249 / B03-02 关215–240 / G05-03 关215–260 / G05-04 关215–260 |
| F150 | 只读 | `apps/android/src/main/res/values-en/strings_dsh_components.xml` | G06-01 关3–19 |
| F149 | 只读 | `apps/android/src/main/res/values/strings_dsh_components.xml` | G06-01 关3–19 |
| F151 | 只读 | `apps/android/src/main/res/xml/locales_config.xml` | G06-01 关2–10 |
| F004 | A1 / G07 | `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt` | G02-01 关175–185,关206–210 / G02-03 关92–99,关167–175 / R01-02 关92–99,关167–185 / W01-01 关172–185 / A01-01 关167–185,关273–295,关270–295 / G07-01 因273–292 |

### 主壳

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F007 | A2 / G03 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriPrimaryNavigation.kt` | G03-01 因57–99,因274–294 |
| F011 | A2 / G03 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt` | G03-02 因467–472,因636–651,因700–739,因901–939,因973–1016 |
| F009 | A2 / G03 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriChromeGeometry.kt` | G03-01 关21–25 |
| F008 | A2 / G03 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt` | G03-01 因309–338,因442–452,因612–620,因660–670,因693–718,因736–778 / W01-02 关309–329 / G07-01 关465–478 |
| F012 | 只读 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt` | G03-02 关325–342 / W01-01 关501–518 / G05-02 关326–342 / T04-03 关425–454 |
| F010 | 只读 | `apps/android/src/main/res/values-en/strings.xml` | G03-01 关5970–5974 |
| F015 | A2 / G04 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomeManager.kt` | G04-02 因128–148,因160–167 |
| F014 | A2 / G04 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt` | G04-01 因479–495,因581–605 |
| F013 | A2 / G04 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriMinusOneQuickToolsPage.kt` | G04-01 因226–249 |

### 阅读

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F020 | B1 / R01 | `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt` | R01-02 因30–57,因114–134 / R01-03 因30–45,因62–85,因88–110 |
| F038 | B1 / R01 | `libraries/reader/app/src/main/java/io/legado/app/base/BaseBottomSheetDialogFragment.kt` | R01-03 关31–36 |
| F016 | B1 / R01 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt` | R01-01 因115–123,因252–264,因288–301 / R01-02 因179–190,关115–123,关288–296 |
| F026 | B1 / R01 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainScreen.kt` | R01-02 因286–293,因546–554,因697–702 |
| F021 | B1 / R01 | `libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt` | R01-02 因31–45 / R01-03 关131–136,关232–234 |
| F024 | B1 / R01 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppFloatingActionButton.kt` | R01-02 因100–113 |
| F022 | B1 / R01 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppScaffold.kt` | R01-02 因71–110 |
| F025 | B1 / R01 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/ReaderSettingsPage.kt` | R01-02 因235–248,因343–356 |
| F023 | B1 / R01 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/topbar/TopBarLiquidGlass.kt` | R01-02 因28–56,因115–116 |
| F019 | 只读 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt` | R01-01 关194–205 |
| F018 | 只读 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt` | R01-01 关170–178,关271–280 |
| F017 | 只读 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt` | R01-01 关120–153 / B02-01 关745–754 / G07-01 关121–136 |
| F157 | B3 / R02 | `libraries/reader/app/src/main/java/io/legado/app/embedded/DocumentReadActivity.kt` | R02-07 因38–64 |
| F036 | B3 / R02 | `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt` | R02-06 因449–478 |
| F034 | B3 / R02 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoHeaderComponents.kt` | R02-04 因694–715 |
| F027 | B3 / R02 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt` | R02-01 因214–221,因727–735,因829–844,因867–875 |
| F030 | B3 / R02 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt` | R02-02 因57–86 |
| F035 | B3 / R02 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt` | R02-05 因33,因868–903 |
| F032 | B3 / R02 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt` | R02-03 因975–986,因1006–1028 |
| F037 | B3 / R02 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/SmallPlainButton.kt` | R02-06 因17–37 |
| F031 | B3 / R02 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt` | R02-02 因52–76,因143–176 |
| F029 | 只读 | `docs/doc-src/contracts/legado_md3_reading.md` | R02-01 约89–96 |
| F159 | 只读 | `libraries/reader/app/src/main/AndroidManifest.xml` | R02-07 入29–35,入132 |
| F158 | 只读 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderImportActivity.kt` | R02-07 关16–28 |
| F028 | 只读 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBar.kt` | R02-01 关91–92,关194–205 |
| F033 | 只读 | `libraries/reader/app/src/main/java/io/legado/app/ui/theme/ReaderMistChrome.kt` | R02-03 关24–26 |

### 应用工坊

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F040 | B2 / W01 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt` | W01-01 因68–113 / W01-02 因71–114 / W03-02 关174–187 |
| F039 | B2 / W01 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt` | W01-01 因441–474,因580–590 / W01-02 因369–389,因579–589 / W01-03 因1991–2006,因2025–2047,因2059–2078 / W01-04 入1570–1593,因1817–1842,因2135–2170,入1594–1687,入1763–1788 |
| F042 | B2 / W02 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt` | W02-01 因428–435,因468–545,因623–631,因750–761 / W06-01 关751–760 |
| F043 | 只读 | `docs/doc-src/contracts/webtoapp_packaging.md` | W02-01 关13–21 |
| F044 | 只读输入 W02 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt` | W02-02 因374–376,因633–651,因804–844,因939–955,因1247–1265 |
| F048 | 只读输入 W03 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/codepreview/HtmlPreviewActivity.kt` | W03-02 因109–144 |
| F045 | 只读输入 W03 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppScreen.kt` | W03-01 因252–285,因854–901 |
| F049 | 只读 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateOfflinePackScreen.kt` | W03-02 关55–60 |
| F047 | 只读输入 W03 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/OfflinePackPreviewScreen.kt` | W03-02 因54–85 |
| F046 | 只读 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/WtaCreateFlowScaffold.kt` | W03-01 关39–58 |
| F050 | 只读输入 W04 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/AgentPanel.kt` | W04-01 因60–90 |
| F053 | 只读输入 W04 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/LongPressMenu.kt` | W04-01 因44–61,因417–432 |
| F052 | 只读输入 W04 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/plugin/PluginSurface.kt` | W04-01 因347–365,因694–703 |
| F051 | 只读输入 W04 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateGalleryAppScreen.kt` | W04-01 因424–440 |
| F041 | B1 / W06 | `apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt` | W01-01 关281–302,关364–376 / W01-02 关294–302 / W01-03 关253–276 / W04-01 关239–250 / W06-01 因239–277 / W01-04 关379–389 |
| F054 | B1 / W06 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt` | W04-01 关65–69,关299–310 / W06-01 因53–78 / W01-04 关138–150 |
| F055 | B1 / W06 | `tools/webtoapp/integration.py` | W04-01 关22–42,关258–274 / W06-01 因22–42,因258–274 |
| F152 | 只读输入 W06 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaControls.kt` | W06-01 因112–144 |

### 跨入口

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F057 | B3 / W05 | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt` | W05-01 因261–320 |
| F056 | B3 / W05 | `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostAiChatActivity.kt` | W05-01 因240–241,因259–326 |

### 图片生成

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F058 | B1 / N01 | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt` | N01-01 因248–268,因347–372,因592–612,因638–652 / N01-02 因527–574,因579–588,因674–679 / N01-04 关501–517,因550–559,因579–589 |
| F061 | B1 / N01 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt` | N01-03 因221–254,因389–401 |
| F062 | B1 / N01 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationDesign.kt` | N01-03 关69–88 |
| F059 | 只读 | `docs/doc-src/architecture/nightmare_mobile.md` | N01-01 约73–74,约93–94 |
| F060 | 只读 | `tools/nightmare_mobile/ui_adaptation.py` | N01-01 关210–219,关639–649 |

### 播放与悬浮

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F063 | B2 / P01 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt` | P01-01 因85–111 |
| F067 | B2 / P01 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerChrome.kt` | P01-02 关278–286 |
| F066 | B2 / P01 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt` | P01-02 因82–94,因103–105,因116–141,因177–199 |
| F064 | 只读 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt` | P01-01 关10–19 |
| F068 | B3 / P02 | `apps/android/src/main/java/com/kiyori/feature/floating/FloatingWindowTheme.kt` | P02-01 因16–31 |
| F072 | B3 / P02 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/GlassyChip.kt` | P02-02 因40–49,因68–74 |
| F073 | B3 / P02 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt` | P02-02 因81–90 |
| F071 | B3 / P02 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt` | P02-02 因369–373,因397–414 |
| F069 | B3 / P02 | `apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt` | P02-01 因171–183,因367–395,因402–418 |
| F070 | 只读 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriTheme.kt` | P02-01 关36–48 |

### 诊断与外部

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F074 | C1 / P03 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportScreen.kt` | P03-01 因126–145,因178–213 |
| F077 | C1 / P03 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt` | P03-02 因103–120,因322–346 |
| F078 | C1 / P03 | `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt` | P03-03 因125–141,因176–202 |
| F065 | C1 / P03 | `apps/android/src/main/AndroidManifest.xml` | P01-01 关359–375,关514–518 / P03-01 关467–474 / T02-01 关136–162 / D01-03 关110–115 / N01-04 关110–115 / P03-04 因538–546,因692–700,因762–773 |
| F075 | C1 / P03 | `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt` | P03-01 因16–35 |
| F076 | 只读 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt` | P03-01 关45–73 |

### AI 对话

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F086 | A2 / A01 | `apps/android/src/main/java/com/kiyori/feature/chat/components/FullscreenInputDialog.kt` | A01-03 因51–94,因110–134 |
| F084 | A2 / A01 | `apps/android/src/main/java/com/kiyori/feature/chat/components/SharedFileTargetDialog.kt` | A01-02 因55–90,因97–124,因249–276 |
| F083 | A2 / A01 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt` | A01-01 关217–235,关248–268 / G07-01 关260–268 |
| F082 | A2 / A01 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | A01-01 因1132–1168,因1207–1209,因1267–1271,因3088–3139 / A01-02 关565–572 |
| F085 | 只读 | `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainIntentDecoder.kt` | A01-02 关125–132 |
| F087 | A2 / A02 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | A02-01 因408–447 |
| F089 | A2 / A02 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt` | A02-03 因170–180,因1085–1104,因1238–1248 |
| F090 | A2 / A02 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationMessages.kt` | A02-03 因245–273 |
| F088 | A2 / A02 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt` | A02-02 因371–426 |
| F092 | A2 / A02 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt` | A02-04 因396–431 |
| F091 | A2 / A02 | `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceComponents.kt` | A02-03 因526–554,关582–604 |
| F093 | 只读 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriAlertDialog.kt` | A02-04 关103–133 / T03-02 关68–100 / B03-02 关103–133 |
| F094 | A2 / A03 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt` | A03-01 因992–1001,因1171–1207 |
| F095 | A2 / A03 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt` | A03-02 因1243–1254,因1279–1302,因1366–1376,因1421–1432,因1843–1858,因1887–1899 |
| F096 | 只读 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceScreen.kt` | A03-02 关37–48 |

### 浏览与文件

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F099 | C1 / B01 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAdBlockSettingsPage.kt` | B01-02 因1232–1245,因1526–1540 |
| F098 | C1 / B01 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBrowserTextSizePage.kt` | B01-02 因164–204 |
| F097 | C1 / B01 | `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationUi.kt` | B01-01 因255–294 |
| F161 | C1 / B01 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionMediaCandidateSheet.kt` | B01-03 因634–663,因701–773 |
| F100 | C2 / B02 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileContextMenu.kt` | B02-01 因163–210 |
| F102 | C2 / B02 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerRenameDialog.kt` | B02-02 因32–54 |
| F101 | 只读 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriSurfaceTokens.kt` | B02-01 关47–50,关370–376 |
| F153 | C2 / B03 | `apps/android/src/main/java/com/kiyori/app/ai/shell/FileSizeFilterSheet.kt` | B03-01 因19–65 |
| F154 | C2 / B03 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt` | B03-01 因156–161,入241–250 / B03-02 入190–196,因341–397,因441–463 |
| F155 | C2 / B03 | `apps/android/src/test/java/com/kiyori/app/ai/shell/FileSizeFilterSheetTest.kt` | B03-01 测22–52 |

### 文档与音乐

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F104 | C2 / D01 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelControls.kt` | D01-01 因318–330,因414–429 / D01-03 因329–342 |
| F103 | C2 / D01 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStyleDrawer.kt` | D01-01 因61–83 |
| F106 | C2 / D01 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` | D01-02 因1206–1216 / D01-03 因228–231,因249–252,因284–287,因421–430,因1318–1329 |
| F107 | C2 / D01 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerDrawers.kt` | D01-02 因799–809 |
| F105 | 只读 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentReaderSlider.kt` | D01-01 关45–76 |
| F109 | C2 / D02 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt` | D02-01 因746–766 |
| F108 | C2 / D02 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicSearchUi.kt` | D02-01 因43–83 |
| F110 | 只读 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerSettingsDrawer.kt` | D02-01 关253–277 |

### 影音

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F111 | C2 / V01 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeDetail.kt` | V01-01 因187–208 |
| F112 | C2 / V01 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt` | V01-01 关482–498,关750–759 |
| F113 | C2 / V01 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt` | V01-02 因234–274 |

### 深层设置

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F114 | A3 / S01 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSection.kt` | S01-01 因1341–1359 |
| F115 | A3 / S01 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSheets.kt` | S01-01 因768–795 |
| F116 | A3 / S01 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxyComponents.kt` | S01-02 因411–431,因510–535 |
| F117 | A3 / S01 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt` | S01-02 因1032–1069,因1789–1809 |
| F118 | A3 / S02 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt` | S02-01 因832–853 |
| F119 | A3 / S02 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriPlayerSettingsPage.kt` | S02-01 因813–843 |
| F121 | A3 / S02 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ToolPermissionSettingsScreen.kt` | S02-02 因277–311 |
| F120 | A3 / S02 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt` | S02-01 因354–383 |
| F122 | A3 / S03 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemePacksSection.kt` | S03-01 因677–734 |
| F123 | A3 / S04 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt` | S04-01 因868–946 |
| F124 | 只读 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingDesign.kt` | S04-01 关26–33 |
| F156 | A3 / S05 | `apps/android/src/main/java/com/kiyori/app/ai/shell/CodexSettingsPage.kt` | S05-01 因1012–1057,因1062–1109,因1114–1162,关1164–1170 |

### 工具子页

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F125 | C1 / T01 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt` | T01-01 因1025–1058 |
| F130 | C1 / T02 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt` | T02-02 因539–556 |
| F129 | C1 / T02 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioExportSheet.kt` | T02-02 因159–179,因515–559 |
| F126 | C1 / T02 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorExportSheet.kt` | T02-01 因352–433 |
| F127 | 只读 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt` | T02-01 关59–71 |
| F128 | 只读 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt` | T02-01 关844–858 |
| F133 | C1 / T03 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorScreen.kt` | T03-02 因806–861 |
| F131 | C1 / T03 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCityManageScreen.kt` | T03-01 因143–177 |
| F132 | C1 / T03 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherSettingsScreen.kt` | T03-01 因111–154 |
| F134 | C3 / T04 | `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchScreen.kt` | T04-01 因545–559 |
| F136 | C3 / T04 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleScreen.kt` | T04-03 因757–788 |
| F135 | C3 / T04 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/sqlviewer/SqlViewerScreen.kt` | T04-02 因302–315,因337–362 |
| F137 | C3 / T04 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt` | T04-04 因232–249,因266–286,因296–335,因352–362 |

### 记忆与扩展

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F138 | C3 / X01 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/memory/screens/FolderNavigator.kt` | X01-01 因107–126,因149–166,因607–617 |
| F140 | C3 / X01 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryLibraryContent.kt` | X01-02 因665–686 |
| F139 | C3 / X01 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt` | X01-01 关295–305 / X01-02 因236–282 |
| F141 | C3 / X02 | `apps/android/src/main/java/com/kiyori/feature/extensions/components/MarketManageComponents.kt` | X02-01 因62–97 |
| F144 | C3 / X02 | `apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/ScriptExecutionDialog.kt` | X02-02 因117–151,因167–188 |
| F142 | C3 / X02 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketManageScreen.kt` | X02-01 关128–139 |
| F143 | 只读 | `apps/android/src/main/java/com/kiyori/ui/components/CustomScaffold.kt` | X02-01 关15–38 / F01-02 关15–38 |

### 工作流

| 文件 | 唯一可写票 | 仓库相对路径 | 记录与行段 |
| --- | --- | --- | --- |
| F145 | C3 / F01 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/DraggableNodeCard.kt` | F01-01 因108–160,因221–233,因306–316 |
| F148 | C3 / F01 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt` | F01-02 因146–155,因236–253 |
| F147 | C3 / F01 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt` | F01-02 因95–103,因170–185 |
| F146 | 只读 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/GridWorkflowCanvas.kt` | F01-01 关687–741 |

## 合流验收

### 最小测试矩阵

| 维度 | 自动化断言 | 现场待验 |
| --- | --- | --- |
| 280、320、360、600dp 与短横窗，字号 1.0、1.3、2.0× | 280dp 与 2.0× 必须同时出现。量约束、目标中心与相邻边界。按钮、关闭、末项能滚达，缩进不足时换行 | 实际字形裁切、三键与手势、横屏切口、键盘开合、系统返回 |
| 浅色、深色、系统与应用相反、背景与表面极性相反 | 容器与内容色、分隔宽度、关闭透明效果后的可辨底色。区分显式媒体色与默认内容色 | 对比度、滚动衔接、深色光晕、黑屏与闪动 |
| API 32 / 33+、省电中切换、节能策略开关、减少透明、减少动效 | 分别统计采样源创建、实际使用、释放与监听注销。无循环采样。强度 0、42、60、61、70 及缺字段、乱序快照 | 进程重入、掉帧、能耗与动画观感 |
| 七语种与强制 RTL | 对显示名、读屏名、状态、错误及参数做资源对拍。注入 LocalLayoutDirection.Rtl，镜像返回与前进，保护帧序、手势、路径及命令标识 | 双向文本、实际朗读顺序、外部标签重载。强制 RTL 独立于七语种 |
| 无障碍与触控 | 合并和未合并语义树检查名称、角色、选中、展开、禁用。键盘 Enter、焦点环、滚动接管、长按与拖动取消，断言回调次数 | TalkBack、键盘、实际边缘热区、长按与拖动手感 |

### 建议执行顺序

1. 每票先在原基线保留失败证据。候选改造用本票 Wave2 测试类筛选运行，另跑对应现有测试。只对相关模块执行，下面示例留给获准实施阶段。
2. 每段合流前复查 Git 路径交集与资源键重名。W06 核查上游哈希和生成后的调用点，G01 核查原 20 根、兼容层、例外与本轮改造点。禁止通过删除断言、全文件忽略或放宽阈值取得绿色。
3. 总控在集成树串行执行相关测试、文档检查与最终 Debug 构建。核验 `build/android/app/outputs/apk/debug/app-debug.apk`、提交和 SHA-256。构建结果不能替代设备证据。

```powershell
./gradlew.bat :app:testDebugUnitTest --tests "*Wave2G05ContractTest" --tests "*KiyoriDshLayoutKitTest" --no-daemon --console=plain
./gradlew.bat :reader:testDebugUnitTest --tests "*Wave2R*ContractTest" --no-daemon --console=plain
./gradlew.bat :webtoapp:testDebugUnitTest --tests "*Wave2W*ContractTest" --no-daemon --console=plain
./gradlew.bat :nightmare:testDebugUnitTest --tests "*Wave2N01ContractTest" --no-daemon --console=plain
./gradlew.bat :app:testDebugUnitTest --tests "*Wave2*ContractTest" --tests "*KiyoriDsh*Test" --tests "*KiyoriDialogAndFieldContractTest" --tests "*KiyoriShellLayerAndPressableTest" --tests "*ChatGlassSamplingPlanTest" --tests "*FileSizeFilterSheetTest" --no-daemon --console=plain
./gradlew.bat :app:assembleDebug --no-daemon --console=plain
```

没有获准现场时保留 `verification_pending`。获准后按 UID 记录设备、系统、尺寸、字号、主题、方向、入口、前后截图与交互结果。密码、日志、文档内容和用户配置仅用脱敏夹具。条件性记录不能复现时提交反证，保持原行为。

本版 report.json 文件 SHA-256 为 `1be4f7096a24e288894ccad24d4aa22111b3fac7db7d6a30cd3c2af5873cd23f`。
