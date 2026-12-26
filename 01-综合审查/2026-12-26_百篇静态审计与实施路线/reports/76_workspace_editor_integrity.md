---
id: "76"
wave: 13
title: "工作区文本编辑、差异复核与撤销"
category: "扩展生态和工作台协作"
scope: ["apps/android/src/main/java/com/kiyori/feature/chat/details/", "apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/", "apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/", "apps/android/src/main/java/com/kiyori/data/engines/WorkspaceMutationCoordinator.kt", "apps/android/src/main/java/com/kiyori/runtime/workspace/WorkspaceChangeTracker.kt", "apps/android/src/test/java/com/kiyori/feature/chat/", "apps/android/src/androidTest/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-d-dsh-ui-gaps", "20261226-wave0-deadcode-arch-docs"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 3
verification_pending_items: 10
---

# 76 工作区文本编辑、差异复核与撤销

[热点](#2-现状量化画像与热点分布) · [发现](#4-发现清单findings) · [实施](#5-分阶段打磨与重构方案) · [原码](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 与 YAML 一致。按两库 AGENTS、产品 `CONTEXT.md` 的唯一所有者、异步代际和失败可见约束，核对 `docs/doc-src/contracts/extensions_workspace.md:375-392,403-408`。追问三件事。按键后哪份正文会保存，保存和外部改动交叠时哪份可关闭，撤销前后看到的版本能否在磁盘和清单中复核。

- 正式批次 `20261226-wave0-dsh-ui-gaps` A02-01、A03-02 原文 1857、2049 行与 `work/20261226-blueprint-d-ui-gaps/blueprint.md:53,58` 管未绑定布局、管理弹窗和空态。`work/20261226-wave0-arch-deadcode-docs/plan.md:1870,1903,1942,2068,2129` 列长文件，仅供选取追踪点。对 A–E 以本题文件名和符号复查，D 直接命中。旧批次不作动态证据。
- 经 [46](46_synthesis_dedup_and_conflict_resolution.md)、[48](48_synthesis_redlines_and_compatibility_audit.md)、[50](50_synthesis_execution_work_orders.md) 核对。[29](29_subagent_workspace_plan_and_audit_trail.md) F29-06/G224 是跨绑定确认身份，本文所有反例固定同一会话、目录、环境和文件，排除该旧项。F11-02/G082/W084 管热区语义，F30-03/G227/W060 管预览生命周期。14、24、34、36 的列表与 39 的 B611 分别登记重组、缓存、异常、文案和架构引用，不重报。91 的通用文件工具、授权和后端实现不在写集。
- 从 `git ls-files apps/android/src/main/java apps/android/src/compatibility/java` 按下表 13 个精确 Kotlin 文件名取样，`Get-Content -Encoding UTF8` 数逻辑行，`rg -n` 追踪调用、所有返回分支、测试与反例。主样本 13/13 定点读，表外接线另列。没有运行脚本、构建、测试、联网、设备操作或 Git 写操作。completed 仅表明静态交付。

## 2. 现状量化画像与热点分布

| 热点 | 文件名与逻辑行 | 小计 | 观察边界 |
| --- | --- | ---: | --- |
| 标签 | WorkspaceEditorState 81，WorkspaceManager 1908 | 1989 | 保存、外部刷新、关页 |
| 编辑内核 | EditorDocument 886，CanvasCodeEditorView 2806，CodeEditor 567，EditorDiffDecorations 412 | 4671 | 输入连接、命令前后像、行操作 |
| 变更页 | ConversationChangesTab 2297，WorkspaceTextEditor 125，WorkspaceChangesEngine 1189，EnginePatchReview 281 | 3892 | 草稿、回执、行差异与预览 |
| 存储与观察 | WorkspaceMutationCoordinator 311，WorkspaceBackupManager 1312，WorkspaceChangeTracker 275 | 1898 | 本地校验、清单和通知 |
| 合计 | 13 个文件 | 12450 | 不代表执行时间或逐行覆盖率 |

`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/` 下 28 个跟踪文件中 4 个计入主样本，另追 Studio 接线，其余 23 个不展开语言、补全、主题或布局算法。`apps/android/src/test/java/com/kiyori/feature/chat/` 内检索 `WorkspaceMutationCoordinator`、`canEditFileRead`、`WorkspaceEditorState`、`readSessionBaselineText`、`revertFileToSessionBaseline`、`buildUnifiedDiffRows`、独立词 `EditorDocument`、`buildBoundedUnifiedDiffRows`、`saveEditedFileVerified`，命中 4 文件。`apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorStateTest.kt:17-94` 有 7 项，`apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceChangesParserTest.kt:23-96` 有 4 项，后者 59 行已验收设计覆盖本地 BOM、CRLF 和过期基线。`apps/android/src/test/java/com/kiyori/feature/chat/details/NativePlanModeAndChangesTest.kt:363-408` 有普通差异，`apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/editor/EditorIncrementalLayoutTest.kt:39-57` 有随机编辑与撤销布局对照。上述命中不能证明真实 IME、交叠 IO 或远端读回通过。

## 3. 制度性与根因诊断

**输入与版本。** `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt:101-107,449-462` 交付路径、正文与时间，`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:587-596,1126-1144` 按路径选标签、回调 edit。`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CodeEditor.kt:89-118,199-203,236-238` 解析差异行并桥接 Studio，`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/KiyoriCodeEditorStudio.kt:335,428-432,708-722` 委托原生撤销、缩进与输入。原生变化经 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt:1351-1363` 回调。若控件文字和外部值不同，更新可重设文字并清历史（同文件 476-479）。因此组合输入的暂态必须能收束到一次确定提交，不能靠重组修正。

**状态与回执。** `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorState.kt:22-43,59-80` 保护回滚、在途编辑、关闭与单项刷新，编辑一律加脏，撤回到原文也不自动清脏。保守阻止关闭有保护价值，未单列缺陷。`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1728-1736` 传入内联编辑和差异槽，`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:184-220` 区分可写和只读。变更详情取 `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:96-116` 的 afterRead 作为写入基线，与对比用的 beforeRead 不同。`apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceTextEditor.kt:44-82,110-123` 有冲突横幅与可选副本回调，实际 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1534-1558` 未传副本回调，不能把另存当作恢复保证，不新增入口。

**三种比较。** `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:156-197,308-355,499-531` 选择 Git 或快照。Git 对比取 HEAD，工作树恢复保留暂存态，未跟踪删除默认拒绝，不能把对比左栏当作实际恢复目标。快照取最早清单，`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:1052-1074,1210-1229` 的当前侧优先用状态清单，其次最近备份，详情则重读工作文件，二者并非同一时点。`apps/android/src/main/java/com/kiyori/runtime/workspace/WorkspaceChangeTracker.kt:87-111,115-129` 仅对本地队列消费并清空，有 AI 路径过滤，无法证明远端或当前字节。`apps/android/src/main/java/com/kiyori/feature/chat/details/EnginePatchReview.kt:154-171,261-280` 预览限 24 行和 4096 字符，单独标注计算截断，不能作为完整还原凭证。`apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:126-129,361-377,1075-1089` 有 4000 行、8192 单行门槛，名义 256 KiB 比较的是字符串长度，未实测性能。

## 4. 发现清单（Findings）

| 编号 | 等级 | 位置与符号 | 条件及影响 | 根因与现有保护缺口 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F76-01 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:479-497,544-562` saveFile，`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorState.kt:60-79` save | 打开 A，改 B，外部写 C 后保存。后端若接受无条件写，可覆盖 C 并关闭 | 刷新跳过脏标签，本地还跳过非递增时间。传给工具的只有路径、正文与环境，内存相等不能验证磁盘 A | 高 | 冻结兼容入口和工具权限 |
| F76-02 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt:410-439,714-755` setComposingText，`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt:2614-2644` commitText | 选中 x，预编辑 ni，再提交你。撤销可能恢复 ni 而非 x。只 finish 时控件保留新字而外部正文可能仍旧 | 预编辑无历史，提交才从已变的 buffer 取前像。finish 只清区、通知选区与重绘，未走正文发布 | 中 | 保留输入法、原历史栈 |
| F76-03 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1289-1296,1427-1464,1534-1540` FileDiffAndEditDialog | 保存 B 等待中继续写 C，B 成功即清脏，若随后不再输入，返回可直接丢 C | 按钮防重入不冻结编辑，Applied 未比当前草稿，后续重读只替换 loaded | 中 | 不改变写入授权 |
| F76-04 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:533-560,1289-1296,1420-1421` onRequestRevert | 同一文件未保存，点撤销再取消，磁盘未动但对话框局部草稿已随组合退出 | 返回和切文件有保护，撤销只看 saving，先清 inspectingFile 再询问 | 中 | 只管草稿存续，排除 G224 |
| F76-05 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:433-456,694-707` saveEditedFileVerified | Linux 写成功后若读到旧值或第三方版本，只要是 Text 就回 Applied，详情可清脏 | 前置摘要有用，后置未比较目标。摘要来自返回字符串重编码，BOM 标志固定 false，不能证明原字节 | 高 | 不增 provider，不开放 SAF 编辑 |
| F76-06 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:707-715,1076-1084,1256-1259,1275-1310` revertFileToSessionBaseline | 已存在对象若内容损坏但仍可读，预览可展示替代字符，单文件还原可写入损坏内容并记录原哈希、发刷新 | 路径检查哈希形状，写工具检查 success，未比对象及写后字节。整批 980-988 已验对象，单文件未复用 | 高 | 旧分片与旧平铺目录、清单只按原协议 |
| F76-07 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDiffDecorations.kt:286-314` adjustIndent，`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt:795-806,841-853` applyTextTransform，`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt:342-350,788-794` applyCommand | 给首行加缩进且后面还有行，撤销再重做文字正确，选区落到文尾 | 全量替换先记录末尾偏移，再单独应用实际选区，命令后像未同步 | 低 | 保留 UTF-16 偏移和方向 |
| F76-08 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:168-186` loadSnapshot，`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:1227-1234` previewSessionChanges | 快照清单读取抛错可呈现空工作区，单对象读错可显示增删皆零 | 失败与合法空值合并，外层错误横幅收不到异常，日志无助于本次复核 | 中 | 不换引擎重试 |
| F76-09 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:323-333,1091-1099` buildUnifiedDiffRows，`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1560-1587,1752-1759` UnifiedDiffViewer | 已列出的文件仅 BOM 或 CRLF/LF 不同，详情可能提示整个工作区无更改 | Git 及本地读端剥 BOM，比较折叠 CRLF，空行数组丢弃字节差异；末尾换行仍可能产生空尾行 | 低 | 不改用户字节、不扩展差异协议 |

**判别边界。** F76-05 的本地反证是 `apps/android/src/main/java/com/kiyori/data/engines/WorkspaceMutationCoordinator.kt:71-83,109-131,144-162`，严格 UTF-8、保留 BOM、按 CRLF 或 LF 写出、移动前复核及目标摘要比对均已存在。含任一 CRLF 会选择 CRLF，混合换行不能声称逐行原样。`apps/android/src/main/java/com/kiyori/capability/engines/WorkspaceArtifact.kt:65-66` 与 `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:380-390` 阻止 SAF、删除或不完整正文进入正常可编辑判断。F76-06 仅计已存在对象，`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:788-812` 已检查工具失败，缺失对象不会沿该路径写入。F76-08/09 分别对应 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:195-211,1121-1129,1752-1759` 的列表和详情，实际文案见 `apps/android/src/main/res/values/strings_agent.xml:376`。以上均未认定发生真实数据损失。

## 5. 分阶段打磨与重构方案

先查 50 逐路径表，再按精确文件名查 51–74 全文含第 5 章与在场 75 草稿。下列新写集未命中已认领路径，共享文件只交差量。全部为实施建议，拟增测试和内部类型目前不存在。

### 第一阶段　先隔离内存编辑与底层回执

- **76-A 标签状态维护者，F76-01 → V76-01。** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorState.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorStateTest.kt`。在同一状态对象按打开代次和路径保存已核正文基线，打开、接受刷新时连同正文替换，关闭或 rewind 清除。开始保存冻结原基线、待写正文和代次。由 76-C 返回结果，确认成功先推进该代基线，当前正文等于已写快照才清脏，若期间又改则保留新稿。失败或无法证明一致保持未保存，禁止自动重写。回退与 W060 调用点成对撤，不动文件。
- **76-B 编辑内核维护者，F76-02、07 → V76-02、07。** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/editor/EditorIncrementalLayoutTest.kt`、拟增 `apps/android/src/androidTest/java/com/kiyori/feature/chat/webview/workspace/editor/WorkspaceEditorInputAndroidTest.kt`。首次组合保存原范围、原文和有向选区，后续预编辑只更新暂态。commit 或 finish 以原范围生成一次命令并调用一次正文通知，结束后重复 finish 无操作。无净修改不清重做，换文档丢弃旧暂态，选区移动或撤销前先终结当前组合。遵循 InputConnection 光标参数，按 UTF-16 钳制并复用 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt:184-195,572-576` 代理对保护。全量变换把结果选区一起传给 replaceRangeInternal，普通替换仍默认文尾。回退分别撤组合和变换，保留原生历史所有权。

### 第二阶段　统一可证明的读取与写回

- **76-C 变更引擎维护者，F76-01、05、08、09 → V76-01、05、08、09。** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceChangesParserTest.kt`、拟增 `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceTextProjectionTest.kt`。复用现有本地协调器，不改其公共语义。为标签提供同一内部校验入口，打开时先核同环境、同路径、同内容的完整原始读，未核不得拿临保存的当前值冒充打开基线。非本地沿既有授权 provider 的完整读取能力，冻结目标编码、行尾与 BOM，先比较基线再写，回读与目标在同一表示域逐字节比，无法证明原字节时明确未确认，不能以字符串摘要宣称字节一致。维持标签与详情原有可写环境差异，未授权不写，外部并发仍无跨进程原子保证。加载异常保持取消传播，非取消失败交既有横幅；无行差异时仅当可比的原始摘要相同才报相同，字节不同或无法比较交现有提示路径，不改 diff 行编码。回退先撤消费者再撤内部入口，禁止自动补写。
- **76-D 备份维护者，F76-06、08 → V76-06、08。** 独占 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt` 内部、拟增 `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceSnapshotProofTest.kt`。共用内部对象读取步骤 `resolve → decode → compare(manifestHash)`，文本预览再做严格 UTF-8 与二进制分类，二进制不冒充文本。单文件还原在触碰目标前复验对象，写后比对实际目标，再按顺序更新当前清单、发事件；删除分支仅在既有合法新增文件还原语义内确认实际缺失。已写但回读失败明确未确认，不发布成功、不重复写，保留原备份。区分无快照、确无变化和清单或对象不可读，失败传播至 76-C，不用 0/0 替代。回退只撤内部实现，保留两种目录和所有旧对象。

### 第三阶段　接入界面并验证关闭边界

- **76-E 详情编辑维护者，F76-03、04 → V76-03、04、10。** 仅持拟增 `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceEditSession.kt` 与 `apps/android/src/androidTest/java/com/kiyori/feature/chat/details/WorkspaceEditorSessionAndroidTest.kt`。把详情原有 loaded、draftText、dirty 和 saving 移入同一内部会话，移除原并行字段。`beginSave → (revision, text, baseDigest)`，Applied 与刷新结果需同版本、同目标摘要，刷新后若用户已输入则保留草稿并按新基线重算脏态；刷新不符保持冲突，不能借新摘要覆盖他人正文。撤销请求保留原编辑器直到结果，取消或失败不退出；成功后重新读取，清理仅限此前获准丢弃的修订。回退与 W084 接线同撤，无持久化迁移。
- **仅交原持有人。** 50 第 1098 行 W060 独占 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt`，接 76-A/C，沿环境与原有授权执行，保留新输入、阻止冲突关闭，交 V76-01。第 1273 行 W084 独占 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt`，接 76-E，处理脏稿后才允许原撤销确认，取消返回同稿，读失败不清稿，展示 76-C 的差异判据，交 V76-03/04/08/09/10。沿用 G224 的身份检查及原热区，不另领旧测试。第 741 行 W019 独占 `docs/doc-src/contracts/extensions_workspace.md`，只收保存与还原验收差量。不改保护层签名，兼容内部变更先复核 48，回退顺序为消费者、内部实现、测试夹具。

## 6. 兼容性、风险与红线核对表

| 边界 | 允许范围与拒收条件 |
| --- | --- |
| 身份与数据 | 冻结 0.1.0/1、application ID、命名空间、历史路由、配置键、存储、AIDL/JNI、ObjectBox 模型与 UID 备份。禁止新增持久草稿库、修改备份格式或用当前文件重建损坏基线 |
| 路径与权限 | 标签仍归 WorkspaceEditorState，详情只管当前局部草稿，备份管理器独占清单。Android、Linux、SAF 沿原环境和权限，禁止新建写工具、从预览触发执行、静默切换后端或绕过授权。无真实 Git 副作用 |
| 隔离 | reader 不依赖 app，Nightmare 原入口、执行器及命名空间不动，WebToApp 上游、来源锁只读，shell 独立，terminal 仅父仓引用。保留离线能力、双语 README、许可和历史证据，不以本机忽略输入缺失判故障 |
| 残余风险 | 文件与清单无共同事务，回读后的外部再写仍可能发生。未确认时明确提示，保留既有证据，不把恢复失败解释成磁盘未动，不重跑写操作 |

## 7. 防退化制度与自动化守卫设计

1. 由 76-A/E 在单元或受控界面夹具中用两个可暂停的读写回执分别卡在写入和刷新之前，比较提交文本、当前文本、关闭次数与基线版本。成功并同稿才可关；任何旧回执清新稿都失败。既有 `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorStateTest.kt:26-43` 是标签正反对照，不代替详情夹具。
2. 76-B 记录每步正文、选区两端、组合区、撤销与重做能力和回调次数，以编辑前与首次提交后作为双向参照。对照全量布局，断言代理对无分裂。原文相同和连续 finish 不生成额外命令。不要以文字相同代替选区相同。
3. 76-C/D 使用内存 provider、合成字节和只记录调用的撤销器；注入对象缺失、损坏、回执错误、读后异值。断言顺序为对象核验、写、回读、清单、通知。对象错误应零写，回读异常应零成功事件。区分未绑定、无快照、空差异、格式差异和读取失败，不输出真实路径或内容。沿原定向测试入口运行，无需新增 CI 文件。

## 8. 后续实测与 `verification_pending` 清单

各项均未执行。U 需后续另获测试授权、产品根目录、既有 Gradle/JDK/Android SDK 与本机依赖齐全，补齐第 5 章拟增类或既有类中的新增用例。A 另需授权隔离 Android 设备及对应 instrumentation 夹具。只用合成数据、假 provider 和假撤销器，禁止真实 Git 写、真实用户文件和网络。未发现用例或未满足前提保持待验。

| 编号 | 状态 | 关联与建议命令 | 样本及判据 |
| --- | --- | --- | --- |
| V76-01 | verification_pending | U，F76-01，76-A/C、W060，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceEditorStateTest"` | 补同时间戳 A→外部 C、编辑 B，要求零写不关；磁盘 A 写 B 期间输入 D 则基线 B、草稿 D 未保存。清 D 或错误关闭失败 |
| V76-02 | verification_pending | A，F76-02，76-B，`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.webview.workspace.editor.WorkspaceEditorInputAndroidTest"` | 拟增。反向选中 x，邻接表情，组合 n、ni、提交你，以及仅 finish 两次。一次撤销得原选区与 x，重做得最终稿，重复通知、残留 ni 或控件与外部不符失败 |
| V76-03 | verification_pending | A，F76-03，76-E、W084，`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.details.WorkspaceEditorSessionAndroidTest"` | 拟增。提交 B 后分别在回执前和刷新中输入 C，均需保留 C 及离开保护。同稿 B 正常清脏；刷新到外部 D 后可无提示覆盖即失败 |
| V76-04 | verification_pending | A，F76-04，76-E、W084，`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.details.WorkspaceEditorSessionAndroidTest"` | 拟增。固定目录及文件，脏稿点撤销后取消，原稿可继续编辑、撤销器零调用。确认后假执行失败也保稿，成功仅调用一次。任一反向失败 |
| V76-05 | verification_pending | U，F76-05，76-C，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceChangesParserTest" --tests "*WorkspaceTextProjectionTest"` | 后者拟增。Linux 回读旧值、异值、失败均不得 Applied，正确 UTF-8、BOM、CRLF 样本逐字节相同才成功。原本地四例保持，开通 SAF 编辑或假成功失败 |
| V76-06 | verification_pending | U，F76-06，76-D，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceSnapshotProofTest"` | 拟增。分片和平铺对象各测正确、缺失、同长损坏、非 UTF-8。损坏零写，非文本不误显，正确回读后更新一次；写后异值仍更新清单或报成功失败 |
| V76-07 | verification_pending | U，F76-07，76-B，`.\gradlew.bat :app:testDebugUnitTest --tests "*EditorIncrementalLayoutTest"` | 补三行文本首行缩进及注释，含反向选区和表情。撤销等于操作前，重做等于首次操作后，比较文字、选区、行索引。光标跑到末行失败 |
| V76-08 | verification_pending | U，F76-08，76-C/D、W084，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceSnapshotProofTest" --tests "*WorkspaceTextProjectionTest"` | 两类拟增。空清单、损坏清单、对象不可读、取消四路，只有合法空集可报无变化。故障得空或 0/0、转换取消均失败 |
| V76-09 | verification_pending | U，F76-09，76-C、W084，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceTextProjectionTest" --tests "*NativePlanModeAndChangesTest.gitPorcelainNumstatWorktreesAndUnifiedDiffParsersWorkAccurately"` | 首类拟增。仅 BOM、仅 CRLF、混合、末尾换行、完全相同、普通增删。异字节不报无更改，保留旧行号，纯展示零写；误判或重写失败 |
| V76-10 | verification_pending | A，F76-03/04，76-E、W084，`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.details.WorkspaceEditorSessionAndroidTest"` | 拟增。写入冲突后选择重载，注入读失败与成功，前者仍可取回原稿并可见错误，后者以新内容为准。尝试切文件、返回，失败稿无提示丢失即失败 |

### 可核验源码摘录

#### F76-01 · saveFile 的工具请求

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:548-553`

```kotlin
                val saved = editorState.save(fileInfo.path) { snapshot ->
                    val tool = AITool("write_file", withWorkspaceEnvParams(listOf(
                        ToolParameter("path", snapshot.path), ToolParameter("content", snapshot.content),
                    )))
                    val result = withContext(Dispatchers.IO) { toolHandler.executeTool(tool) }
                    check(result.success) { result.error ?: observableResources.getString(R.string.file_manager_operation_failed) }
```

正文与路径按点击时快照交付。缺少原始版本比对，工具成功只证明该调用报告成功。

#### F76-01 · WorkspaceEditorState.save 的清脏判据

`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorState.kt:65-68`

```kotlin
            if (!write(snapshot)) return false
            if (openFiles.find { it.path == path }?.content != snapshot.content) return false
            unsavedFiles = unsavedFiles - path
            return true
```

保留当前正文复核，还需让写入回执证明基线与目标均匹配。

#### F76-02 · setComposingText 的预编辑

`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt:430-435`

```kotlin
            afterSelectionStart = end,
            afterSelectionEnd = end,
            recordHistory = false
        )
        composingStart = range.first
        composingEnd = end
```

预编辑替换暂不记历史。第一次组合前的文字与选区须保留到一次性结算。

#### F76-02 · InputConnection.finishComposingText

`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt:2639-2643`

```kotlin
        override fun finishComposingText(): Boolean {
            document.finishComposingText()
            notifySelectionChanged()
            requestRender()
            return true
```

此处未走 2621 行的 onDocumentMutated。仅结束组合时也应让外部正文与可撤销状态一致。

#### F76-03 · FileDiffAndEditDialog 的 Applied

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1446-1450`

```kotlin
                                                    is com.kiyori.capability.engines.WorkspaceMutationOutcome.Applied -> {
                                                        dirty = false
                                                        val refreshed = engine.loadFileDiff(mode, chatId, workspacePath, workspaceEnv, file)
                                                        loaded = refreshed
                                                        onSaved()
```

先清脏再读取，不比较仍在编辑的正文。以挂起期间输入能否保留为准。

#### F76-04 · FileDiffAndEditDialog 的撤销按钮

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1420-1421`

```kotlin
                            IconButton(onClick = onRequestRevert, enabled = !saving, modifier = Modifier.size(36.dp)) {
                                Icon(
```

按钮绕开 requestProtectedAction。测试同一绑定即可，不需要制造工作区切换。

#### F76-04 · ConversationChangesTab 的 onRequestRevert

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:556-559`

```kotlin
                onRequestRevert = {
                    inspectingFile = null
                    revertTargetFile = file
                },
```

先退出编辑器再设置确认目标，取消无法依赖已经移除的局部状态。

#### F76-05 · saveEditedFileVerified 的回读

`apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:449-454`

```kotlin
        val verifyRead = readWorkspaceTyped(file.absolutePath, normalizedEnv, WorkspaceGrantStore.MAX_FILE_BYTES, false)
        val verified = verifyRead as? FileRead.Text
            ?: return@withContext WorkspaceMutationOutcome.Uncertain("POST_WRITE_READBACK_UNAVAILABLE")
        WorkspaceMutationOutcome.Applied(
            verifiedDigest = verified.digest,
            sizeBytes = verified.byteLength,
```

返回 Text 即进入成功路径，只有拿回预期目标才可确认本次写入。

#### F76-05 · writeVerifiedManualEdit 的目标比对

`apps/android/src/main/java/com/kiyori/data/engines/WorkspaceMutationCoordinator.kt:157-162`

```kotlin
            val readbackBytes = runCatching { Files.readAllBytes(targetPath) }.getOrNull()
                ?: return@withLock WorkspaceMutationOutcome.Uncertain("POST_WRITE_READBACK_UNAVAILABLE")
            val readbackDigest = WorkspaceGrantStore.sha256Hex(readbackBytes)
            if (readbackDigest != targetDigest) {
                return@withLock WorkspaceMutationOutcome.Conflict("POST_WRITE_DIGEST_MISMATCH")
            }
```

本地路径已对照目标摘要。不可把非本地缺口泛化到此分支。

#### F76-06 · revertFileToSessionBaseline 的对象写回

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:1279-1283`

```kotlin
            val objectPath = resolveObjectPathForRead(objectsDir, hash, workspaceEnv) ?: return@withContext false
            val base64 = readBinaryBase64(objectPath, workspaceEnv) ?: return@withContext false
            val parent = targetPath.substringBeforeLast('/', "")
            if (parent.isNotBlank()) ensureDirectory(parent, workspaceEnv)
            writeBinaryBase64(targetPath, base64, workspaceEnv)
```

能定位、能读取的对象仍须对照清单核验，写后再确认目标。

#### F76-06 · restoreFromManifestsProvider 的整批反证

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:981-984`

```kotlin
                val content = checkNotNull(readBinaryBase64(objectPath, workspaceEnv)) { "Workspace backup object is unreadable" }
                val bytes = Base64.decode(content, Base64.DEFAULT)
                val actualHash = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
                check(actualHash.equals(hash, ignoreCase = true)) { "Workspace backup object checksum mismatch" }
```

整批恢复已有字节摘要保护。单文件分支可复用此判据。

#### F76-07 · applyTextTransform 的选区设置

`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt:848-852`

```kotlin
        document.replaceAllText(result.text)
        document.setSelection(
            result.selectionStart.coerceIn(0, document.length()),
            result.selectionEnd.coerceIn(0, document.length()),
        )
```

文本命令入栈后才设实际选区。重做必须复原首次变换后的两个偏移。

#### F76-07 · replaceAllText 的命令后像

`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt:346-349`

```kotlin
            replacement = newText,
            afterSelectionStart = newText.length,
            afterSelectionEnd = newText.length,
            recordHistory = true
```

这里固定记录文尾，实际变换结果应在建立命令时传入。

#### F76-08 · loadSnapshot 的失败投影

`apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:169-173`

```kotlin
        val sessionChanges = runCatching {
            backupManager.previewSessionChanges(workspacePath, normalizedEnv, chatId)
        }.onFailure { err ->
            KiyoriLogger.e(TAG, "Failed to load session snapshot changes", err)
        }.getOrDefault(emptyList())
```

读取失败被转换成空列表。应区分合法空结果和无法核对，取消继续传播。

#### F76-09 · buildUnifiedDiffRows 的归一化

`apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:1096-1099`

```kotlin
    val oldLines = if (beforeText.isEmpty()) emptyList() else beforeText.replace("\r\n", "\n").split('\n')
    val newLines = if (afterText.isEmpty()) emptyList() else afterText.replace("\r\n", "\n").split('\n')
    val patch = DiffUtils.diff(oldLines, newLines)
    if (patch.deltas.isEmpty()) return emptyList()
```

展示可以对齐换行，空行差异不能证明源字节相同。

#### F76-09 · UnifiedDiffViewer 的空态

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1752-1756`

```kotlin
    if (rows.isEmpty()) {
        Box(modifier = modifier.padding(24.dp), contentAlignment = Alignment.Center) {
            KiyoriStateMessage(
                title = stringResource(R.string.changes_empty_title),
                icon = Icons.Outlined.History,
```

这里复用了工作区整体空态，须在上游按字节证据区分纯格式变化。
