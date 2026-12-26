---
id: "06"
wave: 2
title: "dsh-Go UI 规范长尾盲区复核（增量深挖）"
category: "UI 规范盲区、Design Token、现代 Android 交互体验"
scope: ["apps/android/src/main", "apps/android/src/compatibility/java", "apps/android/src/test", "libraries/reader/app/src/main", "libraries/webtoapp"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-a-subprocesses-fusion"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 2
  p2: 5
verification_pending_items: 7
---

# 06 dsh-Go UI 规范长尾盲区复核（增量深挖）

## 1. 审计目标、范围、前置基线与扫描方法

优先修复两条可能影响下一步判断的反馈。救援页可能把旧查询表格摆在新错误下方，压缩包密码箱可能在单条删除已经写完后声称原记录仍在。其余五项涉及授权计数、小组件空态、深层模态、骨架与双栏。completed 仅表示完成静态核查。

**判据。** 核对两仓 AGENTS、产品 CONTEXT 的权限、Back、失败可见、文件会话等约束。`docs/doc-src/decisions/0003_ui_design_source_hierarchy.md:15` 指向更新后的优先顺序，依据 `docs/doc-src/decisions/0010_dsh_go_visual_and_interaction_standard.md:20`、`docs/doc-src/architecture/material_design_system.md:79`、`docs/doc-src/architecture/material_design_system.md:97`、`docs/doc-src/architecture/material_design_system.md:163` 至 177 行核对触控、弹窗、状态、动效。按 `docs/doc-src/contracts/product_shell.md:250` 至 259 行保留首次阅读与设置重看的差异。仅用 PowerShell 与 rg 读盘，未运行仓库工具、构建、测试、Lint、设备或网络操作。

**去重。** 报告库 `03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:138` 起按三级标题取旧 ID，92 行、92 个不同值。`10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md:34` 载明分界。按 `work/20261226-blueprint-d-ui-gaps/blueprint.md:8`、27、46、74 行下逐表取首列，14 + 14 + 23 + 26 = 77 个不同值，均在旧集。差集 G07-01、N01-01 至 04、R01-01 至 03、R02-01、W01-01、W01-02、W01-04、W03-02、W04-01、W06-01 与归档所列 A 独占 15 项相符。此处只核 A 分界，未把历史数量当成现存缺陷数。以下缩写旧 ID 均属 `20261226-wave0-dsh-ui-gaps`。

| 旧 ID / 邻接审计 | 已排除的范围 | 本文仅计 |
| --- | --- | --- |
| S04-01、S02-01、S02-02 | 重看顶栏、筛选胶囊、AI 工具权限展开行 | 首启与系统权限筛选的计数集合 |
| P03-01 至 03、F04-05、F04-07 | 轻量主题、救援顶栏与卡片、组件列表反馈和安全区、跨进程外观、任务交接 | 救援结果归属、选择器首次加载和失败，崩溃只列反证 |
| B02-01、B02-02、B03-01、B03-02、X01-01 | 文件投影、重命名、大小过滤、路径设置、记忆目录表单 | 压缩包三级决策、刷新与选择态 |
| D02-01、R01、R02 系列 | 音乐搜索与榜单小动作、阅读玻璃参数和既列局部控件 | 歌单首载、阅读模块骨架 |

04 的依据为本轮 `04_cross_process_fusion_and_chrome_sync.md` 中的诊断进程与入口表。07–11 分别处理全局 token、Insets、Back、窗口适配与无障碍。此处只核同一操作在不同分支传递给用户的事实、可用动作和模态层次，不再按每个尺寸、字符串或读屏点另立工单。

## 2. 现状量化画像与热点分布

**复算口径。** 在产品根对各路径执行 `rg --files <目录> -g '*.kt'` 计分母。再对每个表达式执行 `rg -c '<表达式>' <目录> -g '*.kt'`，非空输出行数为文件数，行末计数求和为命中行数。D 匹配 `\bKiyori(Alert|Confirm)Dialog\(`，S 匹配 `\b(KiyoriStateMessage|KiyoriEmptyState|rememberDelayedLoading)\(`，K 匹配大小写敏感的 `Skeleton`。表内为文件数 / 命中行，含声明、注释，排除未命中别名和跨行写法。目录有父子重叠，不能纵向相加。D 不能证明深度，S 不能证明状态齐全，K 要排除书籍结构与二维码等同名符号。

| 目录 | Kotlin 文件 | D | S | K |
| --- | ---: | ---: | ---: | ---: |
| `apps/android/src/main/java/com/kiyori` | 2419 | 224 / 501 | 67 / 104 | 2 / 6 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit` | 215 | 2 / 6 | 2 / 2 | 0 / 0 |
| `apps/android/src/main/java/com/kiyori/integration/ai/onboarding` | 8 | 1 / 1 | 1 / 1 | 0 / 0 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error` | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery` | 1 | 1 / 1 | 0 / 0 | 0 / 0 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/widget` | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| `apps/android/src/main/java/com/kiyori/feature` | 962 | 187 / 423 | 58 / 91 | 1 / 4 |
| `apps/android/src/main/java/com/kiyori/feature/settings` | 86 | 35 / 87 | 8 / 9 | 0 / 0 |
| `apps/android/src/main/java/com/kiyori/feature/chat` | 240 | 22 / 44 | 5 / 12 | 0 / 0 |
| `apps/android/src/main/java/com/kiyori/feature/files` | 67 | 17 / 43 | 1 / 5 | 0 / 0 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music` | 23 | 7 / 15 | 3 / 3 | 1 / 4 |
| `libraries/reader/app/src/main` | 1961 | 0 / 0 | 0 / 0 | 5 / 46 |
| `libraries/webtoapp` 全树，仅候选 | 1351 | 0 / 0 | 0 / 0 | 2 / 5 |

**入口与热点复读。** 以文件 UI 的 D 命中数降序，`apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:708`（存储移除等 10 行）、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerStorageManagement.kt:126`（FileManagerStorageEditDialog 等 7 行）、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:538`（单删等 5 行）、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt:63`（清空等 3 行）合计 25/43。后两个文件追读确认、退场及状态 owner。仅做词法覆盖的其余页面不能宣称通过。

| 路径与分母 | 静态分支和新增证据 | 已有保护或排除依据 |
| --- | --- | --- |
| 宿主入口 | `apps/android/src/main/AndroidManifest.xml:137` 至 792 行按行首 activity 元素取 29 行，聚焦 `apps/android/src/main/AndroidManifest.xml:468`、526、670 三个独立入口及主入口内首启。未合并库 manifest | `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainStartupGateCoordinator.kt:118` 和 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1139` 都调用 KiyoriOnboardingScreen，未发现独立首启权限 Activity 的必要性 |
| 首启与重看 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:556` 至 742 共 6 个页面分支，`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionPresentation.kt:51` 至 92 的 5 组分别 7、3、5、3、5 项，共 23。首启全目录，设置有 4 个筛选分支 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:1938` 校验数量与集合，1968、1975 行限制全选与清空，2015、2068 行区分等待和继续。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionDisclosure.kt:146` 窄屏或大字转纵排，252 行整行 toggleable，346 行子复选框无独立回调 |
| 崩溃与救援 | 2 个隔离进程。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportScreen.kt:104` 至 122 行区分 4 种操作、4 个报告读取状态，Failed 可重试。救援 1 个导入确认、1 个 SQL 结果槽 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportScreen.kt:389` 至 417 有减弱动效与展开语义。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:264` 为危险确认，353–354 行有双向滚动，均不重复立项 |
| 桌面配置 | `apps/android/src/main/res/xml/voice_assistant_widget_info.xml:2` 与 `apps/android/src/main/res/xml/toolpkg_desktop_widget_info.xml:2` 共 2 个 appwidget-provider 根，仅后者第 14 行有 android:configure。配置页 1 次异步枚举、空与非空 2 个正文出口 | `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:60` 默认取消且拒绝无效 ID，83 行仅保存成功回传 OK，不能把语音组件算作第二个配置页 |
| 二三级确认 | `apps/android/src/main/java/com/kiyori/feature/files/FileManagerContentHost.kt:41` → FileManagerArchivePrompts → 密码箱 → 编辑、单删、批删、批量导入、匹配测试 5 个子出口，含 2 个危险确认。另查搜索与任务历史 3 个确认 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt:63`、153、157 三支仍保留父抽屉，144–145 行的打开位置已有 afterClose 范例。`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerBrowseDrawers.kt:47` 确认父层是模态抽屉 |
| 列表空态与加载 | `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:316` 至 338 行按错误、加载、无匹配、无内容分 4 支。`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:277` 仅加载完成且无错误才区分无匹配、回收站空、目录空 3 支 | 有筛选时可调整、清除。导航时刻意抑制短暂空态，不能由缺少共享组件推断漏处理。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:429` 有无匹配提示 |
| 骨架 | 歌单首载 3 行 × 2 卡。阅读 `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/modules/SkeletonPlaceholders.kt:355` 至 404 行 9 种派发，7 种绘制，ButtonGroup 和 Unknown 不绘制。SkeletonBox 文本 21 行含 1 声明，不能换算成每帧实例 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/entities/Skeleton.kt:3` 是格式结构。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AboutScreen.kt:2012` 为上游候选，未证实宿主可达，不计新增 |
| 平板固定双栏 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:200` 以标题实测宽度加 4 × 48dp + 56dp 和 320dp 中较大者分档，宽档 4 个直接动作，紧凑档 3 个顶层动作含更多。底栏 3 支依次为 4、5、5 格 | `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:614` 未传三项直接传输回调，双栏实际使用后两支。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:315`、332 行取悬浮胶囊默认高、最大宽 520dp。`apps/android/src/main/java/com/kiyori/design/theme/KiyoriChromeGeometry.kt:21` 为 60dp，与第 11 行固定栏 50dp 分属两种布局 |

## 3. 制度性与根因诊断

1. **有分支，缺结果归属。** `docs/doc-src/architecture/material_design_system.md:157` 至 159 行要求保留任务上下文。救援状态能保存一张表，但无法说明对应哪次提交。密码箱把写入和事后重读包在同一个失败提示中。小组件默认空列表也承载尚未加载。三者都需要原 owner 的明确结果，不能由当前输入、catch 位置或列表长度推断。
2. **单个组件合规，仍可能叠放。** `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogAndFieldContractTest.kt:17` 约束直接 Material 弹窗，`apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogInteractionTest.kt:26` 检查忙态拦截。多个合规弹窗分别受不同布尔值控制，仍可能同时组合。`docs/doc-src/architecture/material_design_system.md:173` 要求模态不叠放，守卫需检查同一来源的激活层数。
3. **权限、刷新缺少统一的展示输入。** 授权快照和文件会话都已有唯一所有者，标题、筛选结果、菜单与手势却分别选择分母或使能条件。`apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingPermissionsTest.kt:63` 检查请求集合，`apps/android/src/test/java/com/kiyori/feature/files/FileManagerChromeAndListRefactorTest.kt:83` 检查面包屑，两者不能替代状态投影与交互矩阵。
4. **动画与任务说明需分别验收。** `docs/doc-src/architecture/kiyori_motion_system.md:37` 要求显式使用减弱动效状态；即使系统停止动画，纯色块也不能说明正在等待什么。跨模块应统一判据，各模块使用自身可见的设计层。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F06-01` | P1 | `apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt:48`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:253` | 新查询为空、失败或正在运行时可保留上次结果，表头未标来源，可能误导救援判断 | 结果与提交缺少关联 | 中 | 需兼容设计，保留 :repair 与数据边界 |
| `F06-02` | P1 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:520`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:550` | 保存或单删成功后若重读异常，界面分别宣称未覆盖、原记录保留 | 写入终态和展示刷新混用 | 中 | 需兼容设计，保留本机加密与写入语义 |
| `F06-03` | P2 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:111`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:164`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt:153` | 解锁、密码箱、子确认可同时存在，历史清空也在模态抽屉外另挂确认。背景焦点与退场待验 | 多个独立显示条件 | 高 | 需兼容设计，保留安全窗口与会话 |
| `F06-04` | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:117`、`apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:77` | 枚举前已满足无组件提示条件，保存失败直接结束为取消，缺少失败说明 | 空、等待、失败混淆 | 中 | 需兼容设计，保留桌面返回协议 |
| `F06-05` | P2 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionDisclosure.kt:438`、`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:414` | 首启组头按适用项、行按全目录，设置筛选后组头仍朗读整组统计，没有标明统计范围 | 展示集合不同 | 低 | 否 |
| `F06-06` | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:463`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/modules/SkeletonPlaceholders.kt:39` | 两处首载主要用色块表达，阅读占位未见显式减弱动效分支 | 加载状态缺少独立说明 | 中 | 需兼容设计，阅读保持独立 |
| `F06-07` | P2 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:248`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerToolboxDrawer.kt:74`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerPullRefresh.kt:33` | 三个刷新入口对忙态的表达不同，选择条另有仅 40dp 最低布局的取消入口 | 动作可用性与布局分散 | 中 | 否 |

**F06-01。** `apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt:22` 的 QueryResult 只有列和行。setSqlText 在第 42 行只换输入，runSql 第 46 行冻结文本，第 48、53、86–91 行均未改 queryResult。先成功查询 A，再清空输入并执行即可从源码推得错误状态与表 A 共存，不需要假设数据库报错。第 63 行成功替换，第 75 行非查询成功清空，说明问题只针对部分路径。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:231` 输入仍可编辑，第 243 行执行按钮有忙态锁，第 301 行显示错误，第 345 行只写行数。未认定误执行或破坏数据。保留旧结果有价值，必须能辨认其归属。

**F06-02。** `apps/android/src/main/java/com/kiyori/data/preferences/ArchivePasswordVault.kt:84` 的 save 与第 91 行 delete 各自完成写入，第 166 行在写方法内结束原子文件操作。UI 在下一次 IO 重新 read，`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:526` 至 528 行提示“原记录未覆盖”，558 至 560 行提示“原记录已保留”。写已返回、第二次读取失败是条件性反例，不能据此宣称实际丢失数据。单删可直接沿用 `apps/android/src/main/java/com/kiyori/data/preferences/ArchivePasswordVault.kt:93` 的 deleteMany 返回值，第 583 行批删已有先例。保留 CancellationException 重抛和 busy 拦截。失败时不得显示密码、匹配内容或异常原文。

**F06-03。** `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:129` 选择密码只设置回填与可见位，未结束 111 行的解锁条件，第 142 行另起分支。`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:107` 至 111 行有 5 个子状态，228、237 行即使在选取模式也可按各自条件打开测试或导入。第 498、538、570 行分别接单删和两种确认。父层第 171 行有安全窗口处理、543 和 575 行有 busy，故不能推论触摸穿透或重复删除。历史抽屉的 3 个并列确认另属同一治理规则，保留 `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:1114` 至 1121 行的回调归属。

**F06-04。** `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:138` 在 IO 返回前即可走空态，`apps/android/src/main/res/values/strings.xml:3178` 两条资源引导先启用 ToolPkg。真实闪现时长未知。`apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:38` 委托包管理器，第 61 至 80 行保存返回 commit 布尔值。只报告 false 分支没有说明，不能把 false 解释成全部数据已回滚，也不改变取消回传。

**F06-05。** `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingPermissions.kt:197` 至 212 行在 API 33 及以上把 LEGACY_STORAGE 标为 NOT_APPLICABLE。首启 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:1997` 仍逐项绘制日常组 7 行，组头 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionDisclosure.kt:468` 至 473 行的“项”却只计适用项。设置页 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:386` 至 397 行再按筛选减少行数，但第 409 行继续传完整组。组级授权总览可以保留，需明确“全组适用”和“当前显示”，不删系统无需授权说明，不改变可选集合。

**F06-06。** `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:535` 首载重置 hasMore，因此 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:502` 的分页进度不能替代首载说明。450、483、513 行已有错误重试、无内容刷新和静态减弱分支。阅读 `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/HomepageModuleFeed.kt:180` 到 187 行分别进入骨架和错误；`libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/modules/SkeletonPlaceholders.kt:75` 每个 SkeletonBox 调用笔刷，第 45 行为 1200ms 无限动画内的单程时长。只据此要求任务说明与减弱分支，不据源码推断系统动画关闭后仍运行或出现掉帧。

**F06-07。** `docs/doc-src/architecture/kiyori_file_manager.md:355` 描述顶栏刷新；`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:199` 说明已转入工具箱，212–217 行宽档确实没有刷新，紧凑档第 228 行更多按钮有 loading，`apps/android/src/main/java/com/kiyori/ui/components/KiyoriToolbarAction.kt:77` 会禁用整个更多入口，因此刷新时还可能连带阻止筛选、排序。菜单项第 250 行无独立 enabled，不能据此断定刷新中可反复点击。工具箱按写入与回调判断，下拉还看加载、刷新和滚动条件。`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:1439` 至 1443 行遇 closed、加载或刷新直接返回，已有防重，问题是可见动作与实际接受条件不总一致。`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:240` 明传所在窗格，`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerPullRefresh.kt:29` 至 56 行限制 64dp、用户纵向输入和松手，符合 `docs/doc-src/architecture/kiyori_file_manager.md:431` 的主要约束。`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:482` 有整格取消，1061–1069 行的第二处取消仅明示 40dp 最低布局，外围上下 4dp 留白，已有缩放与 ripple。Compose 可能扩展实际命中，待测。50dp 与 60dp 仅为固定栏和悬浮栏文档差异，不建议强制压回固定栏。

## 5. 分阶段打磨与重构方案

以下文件均为未来改动清单。每行独占所列文件，测试文件同理。A 至 G 可按文件拆 PR，C 内两步由同一负责人串行完成。D 施工图若先改同名文件，本轮在其合入后重新定位，只改下列状态分支。F04-05 的主题入口与本轮 A 共文件，禁止并写。

| 阶段 / 工单 | 独占目标文件 | 接口、顺序与收益 | 回滚 |
| --- | --- | --- | --- |
| Phase 1 低风险快赢 A · F06-01 | `apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt` | State 内以单调提交序号和输入修订号标记 QueryResult，空提交也更新尝试状态。QueryResultPanel 只消费 `isPreviousResult: Boolean`，编辑、执行中或失败时标明上次成功，恢复快照后撤下旧库结果。禁止派生第二个 SQL owner 或记录正文 | 视图和瞬时字段同退，保留原数据库及备份 |
| Phase 1 B · F06-05 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionDisclosure.kt`、`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt` | Disclosure 加 `shownIds: List<KiyoriPermissionId> = group.permissionIds`，设置传 visibleIds。由一个纯函数给可视徽标和 stateDescription 提供适用、展示与已选计数；相等时省略冗余项 | 撤销参数与标签，快照、协议、队列不变 |
| Phase 2 核心治本 C · F06-02、03 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt` | 先用 `deleteMany(setOf(record.id))` 返回值更新列表，保存分开处理写与读，写成功而读失败明确提示刷新失败并禁用陈旧列表操作。再让 FileManagerArchivePrompts 以现有 visible 优先于解锁条件，密码箱单一安全 Dialog 内互斥渲染列表、编辑、确认、导入或测试正文。原会话保留输入，返回按子态逐层恢复，busy 时不退 | 可单退第二步。第一步回滚只退 UI 回调，绝不补写记录或重试删除 |
| Phase 2 D · F06-03 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt` | 把两个抽屉内 3 个确认意图投影为单一局部枚举，抽屉内切换确认正文并复用共享按钮。取消回原页签，归档前重核 writing 与原回调，不复制历史 | 单退展示，禁止重放清空或归档 |
| Phase 2 E · F06-04 | `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt` | 以 appWidgetId 为键，`Loading / Ready(items) / LoadFailed` 互斥，只有 Ready 的空集使用原提示。加载异常重抛取消，其余给脱敏说明。save 返回 false 时原地明确失败并保持默认取消，用户关闭再结束，不自动重存。只在成功时回传原 ID | 单退配置正文与回调，不改 WidgetHost 的存储、刷新和键 |
| Phase 3 长尾清债 F · F06-06 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/HomepageModuleFeed.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/modules/SkeletonPlaceholders.kt` | 歌单首屏在列表级提供一次任务说明，延迟显示可复用 `apps/android/src/main/java/com/kiyori/ui/components/KiyoriLoadingIndication.kt:19`。阅读按模块输出一次等待说明，由模块内动效偏好或平台动画状态传 `reducedMotion: Boolean`，减弱时静态色块，避免逐块朗读。保持原分页、错误重试和状态派发 | 两模块可独立回退，不改 MusicWorkspace 或阅读加载器 |
| Phase 3 G · F06-07 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerToolboxDrawer.kt`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt`、`apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt`、`docs/doc-src/architecture/kiyori_file_manager.md` | 纯函数投影 `canRequestRefresh(isLoading, refreshing)`，按活动栏传给顶栏与工具箱，按各自栏传给下拉。把刷新忙态明确放在该菜单项，保留筛选排序可用性、工具箱写入期禁用与下拉滚动门槛，不放宽 VM 防重。取消外槽最低 48dp，保留图形与五格。核准后同步文档的宽窄入口及 60dp 悬浮规格 | 展示与文档成对退，不触碰代际、目录、偏好与选择状态 |

## 6. 兼容性、风险与红线核对表

| 核对项 | 保护清单与停线条件 |
| --- | --- |
| 产品及稳定标识 | Kotlin / Compose 与既有 Android Rust/JNI 不变，版本 0.1.0 / 1，应用 ID com.kiyori，命名空间 com.ai.assistance.operit、com.ai.assistance.operit.terminal 均冻结。`apps/android/src/compatibility/java` 仅限 A、E 两文件表现层，保留包、类、组件名、action、flags、返回码，无 AIDL/JNI、native 协议、历史路由、`.operit/config.json` 或 `BuildConfig.OPERIT_MARKET_COMPAT_VERSION` 变更 |
| 唯一 owner | 首启由 KiyoriMainStartupGateCoordinator 和现有权限快照、授权队列裁决，通知仍集中请求。CrashReportStore、DataRecoveryViewModel、ToolPkgDesktopWidgetHost、FileManagerSessionStore、FileManagerViewModel、ArchivePasswordVault、MusicWorkspace 各管原事实。未授权、旧代际、忙态、未知写结果不得触发自动重试或成功提示 |
| 隔离 | :crash、:repair 不接重型主壳或新偏好源。:reader 不反向依赖 :app，:nightmare 的原 MainActivity、HarnessViewModel、执行器和命名空间保留，:webtoapp:shell 不引宿主。`libraries/terminal` 仅父仓引用 |
| 数据与材料 | 不动 Room、ObjectBox 版本、UID 备份、持久键、密码库格式和备份范围。保留安全窗口，秘密不入 SavedState、报告或录屏。仅合成夹具验收，无真实数据写入。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo 及 `apps/android/libs/office-runtime-arm64`、本地 AAR、`local.properties`、`work/`。新克隆缺输入不能作缺陷或清理依据 |
| 文档与回退 | 默认不改根 README.md / README.en.md，如未来确需调整，先列目标读者、变更理由、权威来源、排版验证、双语核对。保护 docs/TODO/history、许可证和已有待验状态。任一工单出现结果误报、取消失效、跨进程依赖或安全窗口退化即撤回该单展示改动，不触发业务补偿 |

## 7. 防退化制度与自动化守卫设计

建议新增下列纯 JVM 或现有 Compose 测试，每个新文件只归一单。守卫按行为断言，禁止整文件豁免。命名均为拟建，并非已存在的测试。

| 工单 | 拟建文件 | 失败条件 |
| --- | --- | --- |
| A | `apps/android/src/test/java/com/kiyori/feature/recovery/RecoveryResultProjectionTest.kt` | 成功 A 后编辑、空提交、失败 B、执行期间改稿、恢复后旧结果未标记或误绑定。只用虚构行和序号 |
| B | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/PermissionGroupPresentationTest.kt` | 5 组 × 4 筛选 × 适用及不适用快照，语义计数与标签不等、误把勾选视为授予、仅切筛选触发请求 |
| C | `apps/android/src/test/java/com/kiyori/feature/files/ArchiveVaultPresentationTest.kt` | 假写入成功后读取抛错仍称原值保留，或单删额外 read。穷举 5 个子态，活动模态根多于 1、忙态可退出、返回触发二次提交即失败 |
| D | `apps/android/src/test/java/com/kiyori/feature/files/HistoryConfirmationTest.kt` | 三个确认分支分别走取消、返回、确认。取消调用数必须 0，确认仅 1，不能执行文件操作或丢页签 |
| E | `apps/android/src/test/java/com/kiyori/feature/widgets/WidgetPickerPresentationTest.kt` | 可控延迟、空、非空、异常、保存 false 与成功。加载中出现启用提示、失败交 OK、无效 ID 访问枚举、成功 ID 改变均失败 |
| F | `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicDiscoveryLoadingTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/ui/main/homepage/ModuleSkeletonPolicyTest.kt` | 每个正在加载列表或有骨架的模块仅一份状态说明，终态撤下；减弱动效时不创建循环刷子。阅读单独断言不引用宿主 UI |
| G | `apps/android/src/test/java/com/kiyori/feature/files/FileRefreshPresentationTest.kt` | 两窗格 × 宽窄档 × 加载、刷新、空闲 × 写入开关。不可接受的刷新不能暗示可点，显式点击与下拉命中正确窗格，取消入口不裁掉实际热区 |

## 8. 后续实测与 `verification_pending` 清单

全部待授权开发环境执行。下列拟建测试须先按第 7 节落地，用原模块测试入口串行执行；真机使用同一提交的 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 产物和隔离样本。设备观察不以构建成功代替，不清应用数据、不访问私人记录。

| 编号 | 状态 | 建议命令及场景 | 通过判据 |
| --- | --- | --- | --- |
| V06-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*RecoveryResultProjectionTest" --tests "*CrashReportScreenTest" --no-daemon`，短窗和宽窗模拟查询变更、报告缺失、读取失败 | 旧表可辨且不误作当前结果，恢复后不显示旧库结果。崩溃页四态可分，失败可重试，忙时无双执行 |
| V06-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ArchiveVaultPresentationTest" --tests "*ArchivePasswordVaultTest" --no-daemon`，假 owner 注入读写分别失败 | 单删只有一次原子写，写成功后读失败不宣称保留或回滚，取消不重提，敏感文本无外泄 |
| V06-03 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*HistoryConfirmationTest" --tests "*KiyoriDialogInteractionTest" --tests "*ArchiveVaultPresentationTest" --no-daemon`，合成记录逐层返回 | 解锁、选择、确认任一时刻只有一个可交互模态层，安全窗口持续，忙时锁定；三种历史确认取消零副作用，确认各一次 |
| V06-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*WidgetPickerPresentationTest" --no-daemon`，桌面进入配置，慢枚举、无项、失败、成功、取消各一次 | 慢枚举不误报空，失败有说明，不自动重存。仅成功回传原 ID 与 OK，取消不触发成功刷新 |
| V06-05 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*PermissionGroupPresentationTest" --tests "*KiyoriOnboardingPermissionsTest" --tests "*KiyoriOnboardingContractTest" --no-daemon`，API 32 / 33+ 首启、重看、权限设置，2.0× 字号与 TalkBack | 适用与展示分母清楚，首启每项一次，四筛选对应实际行数，未授权不称授权，重看不改首启标志 |
| V06-06 | verification_pending | 依次 `./gradlew.bat :app:testDebugUnitTest --tests "*MusicDiscoveryLoadingTest" --no-daemon` 和 `./gradlew.bat :reader:testDebugUnitTest --tests "*ModuleSkeletonPolicyTest" --no-daemon`，离线夹具控制慢、空、失败、分页，系统动画关闭和正常各一次 | 骨架不抢焦点，加载说明仅一次，结束后不滞留；错误与空态互斥，已有内容分页不重置。阅读减弱时无循环 |
| V06-07 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*FileRefreshPresentationTest" --tests "*FileManagerChromeAndListRefactorTest" --no-daemon`，280 / 600 / 840dp、1.0× 与 2.0×，逐栏横滑、惯性、阈值上下松手、选择再取消 | 宽窄入口与文档一致，空闲时各栏达到 64dp 后松手仅刷新该栏一次，横滑与惯性零次。五格、选择条、滚动末项和取消热区互不遮挡，实测命中至少 48dp |

### 可核验源码摘录

#### F06-01 · DataRecoveryViewModel.runSql

`apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt:46-49`

```kotlin
        val sql = sanitizeSql(_state.value.sqlText)
        if (sql.isBlank()) {
            _state.value = _state.value.copy(error = "SQL 为空", status = null, affectedRows = null)
            return
```

空提交保留旧 queryResult。上一条查询已成功时，应能区分旧结果和本次错误。

#### F06-01 · state.queryResult 与 QueryResultPanel

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:253-256`

```kotlin
            state.queryResult?.let { result ->
                item {
                    QueryResultPanel(result)
                }
```

此处只看结果非空。核查错误、等待两态下表格的来源标识，兼容入口及救援进程保持原身份。

#### F06-02 · ArchivePasswordVaultDialog 的 vault.save

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:519-522`

```kotlin
                        try {
                            withContext(Dispatchers.IO) { vault.save(updated) }
                            records = withContext(Dispatchers.IO) { vault.read() }
                            editing = null
```

写入与重读共用异常分支。第 527–528 行只有在异常消息为空或空白时才使用“原记录未覆盖”的提示，重读失败不能据此断言保存未发生。

#### F06-02 · ArchivePasswordVaultDialog 的 vault.delete

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:549-552`

```kotlin
                        try {
                            withContext(Dispatchers.IO) { vault.delete(record.id) }
                            records = withContext(Dispatchers.IO) { vault.read() }
                            revealedIds = revealedIds - record.id
```

单删完成后仍需重读。分别令两步失败，检查反馈和列表状态能否对应实际完成的那一步。

#### F06-02 · deleting 异常反馈

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:556-560`

```kotlin
                        } catch (cancelled: CancellationException) {
                            throw cancelled
                        } catch (_: Exception) {
                            deleting = null
                            feedback.show("删除密码失败，原记录已保留")
```

取消会继续传播。其余异常共用“原记录已保留”，第二步失败时缺少这一结论的依据。

#### F06-03 · FileManagerArchivePrompts 的解锁条件

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:111-113`

```kotlin
    if (manager.isBrowsingArchive && state?.needsPassword == true && !state.loading && !dismissed) {
        KiyoriAlertDialog(onDismissRequest = { dismissed = true; session.clearPendingEntry() },
            properties = DialogProperties(securePolicy = androidx.compose.ui.window.SecureFlagPolicy.SecureOn),
```

父提示以解锁条件为准，已设置安全窗口。验收应保留安全属性并核查焦点归属。

#### F06-03 · archiveVaultVisible 的切换

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:127-131`

```kotlin
                TextButton(
                    onClick = {
                        manager.archiveVaultOnUsePassword = { selected -> session.password(selected) }
                        manager.archiveVaultVisible = true
                    },
```

打开密码箱的回调不改变 dismissed。与第 142 行独立条件组合时检查前层退出及返回次序，实际遮挡与触摸行为待验。

#### F06-04 · ToolPkgDesktopWidgetConfigScreen 的 widgets

`apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:117-121`

```kotlin
    val widgets by produceState<List<PackageManager.ToolPkgDesktopWidget>>(initialValue = emptyList(), appWidgetId) {
        value =
            withContext(Dispatchers.IO) {
                ToolPkgDesktopWidgetHost.listAvailableWidgets(context)
            }
```

异步枚举前的初值满足第 138 行空列表判断。只有枚举完成且条目数为零才能确认空态，闪现时长待验。

#### F06-04 · saveSelection 的 saved 分支

`apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:77-81`

```kotlin
                        if (!saved) {
                            setResult(RESULT_CANCELED)
                            finish()
                            return@ToolPkgDesktopWidgetConfigScreen
                        }
```

保存返回 false 即结束。需区分失败说明与系统取消回传，不能把该布尔值解释成所有存储已回滚。

#### F06-05 · KiyoriPermissionDisclosure 的 applicableIds

`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionDisclosure.kt:438-442`

```kotlin
    val applicableIds = snapshot?.let { snap ->
        group.permissionIds.filter { snap.status(it) != KiyoriPermissionStatus.NOT_APPLICABLE }
    } ?: group.permissionIds
    val grantedInGroup = snapshot?.let { snap ->
        applicableIds.count { snap.status(it) == KiyoriPermissionStatus.GRANTED }
```

有快照时组头排除不适用项，首启列表在 KiyoriOnboardingScreen.kt 第 1997 行仍遍历整组。保留无需授权说明并标清统计范围。

#### F06-05 · visibleIds.forEachIndexed

`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:409-414`

```kotlin
                            group = group,
                            modifier = Modifier.padding(horizontal = 16.dp),
                            snapshot = snapshot,
                            defaultExpanded = defaultExpanded,
                        ) {
                            visibleIds.forEachIndexed { idx, permissionId ->
```

设置页给组头传完整组，行取筛选结果。两者数量不同时要能听出分别代表什么，授权集合维持不变。

#### F06-06 · MusicDiscoverView 的 discoverLoading

`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:463-467`

```kotlin
            if (rows.isEmpty() && workspace.discoverLoading) {
                items(3) {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        MusicDiscoverSkeletonCard(Modifier.weight(1f))
                        MusicDiscoverSkeletonCard(Modifier.weight(1f))
```

首载无数据时绘制三排双卡。单独核查首载任务的可读说明，后续分页进度不能覆盖这一分支。

#### F06-06 · rememberShimmerBrush

`libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/modules/SkeletonPlaceholders.kt:39-44`

```kotlin
private fun rememberShimmerBrush(): Brush {
    val infiniteTransition = rememberInfiniteTransition(label = "shimmer")
    val offset by infiniteTransition.animateFloat(
        initialValue = -1f,
        targetValue = 2f,
        animationSpec = infiniteRepeatable(
```

阅读笔刷直接创建循环过渡。减弱动效下的实际呈现需单验，保留阅读模块独立性。

#### F06-07 · DropdownMenuItem 的 refreshing

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:247-251`

```kotlin
                                    DropdownMenuItem(
                                        text = { Text(if (refreshing) "正在刷新…" else "刷新当前列") },
                                        leadingIcon = { Icon(Icons.Outlined.Refresh, contentDescription = null, modifier = Modifier.size(18.dp)) },
                                        onClick = { overflowMenuExpanded = false; onRefresh() },
                                    )
```

这里切换文字，更多入口另有加载限制。需要核验刷新、筛选、排序的实际可用性，单看回调不能推断可重复触发。

#### F06-07 · FileManagerToolboxDrawer 的 onRefresh

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerToolboxDrawer.kt:71-74`

```kotlin
            label = "刷新列表",
            icon = Icons.Rounded.Refresh,
            role = KiyoriIconRole.SUCCESS,
            enabled = !manager.isWriting && onRefresh != null,
```

工具箱以写入状态和回调是否存在决定使能，需对照当前窗格实际受理条件。

#### F06-07 · FileManagerPullRefresh 的 latestEnabled

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerPullRefresh.kt:32-34`

```kotlin
    val latestRefresh by rememberUpdatedState(onRefresh)
    val latestEnabled by rememberUpdatedState(enabled && !refreshing)
    val latestReducedMotion by rememberUpdatedState(rememberKiyoriReducedMotion())
```

下拉额外排除刷新中状态，保留原手势方向和滚动判定。

#### F06-07 · FileManagerViewModel.refreshPane

`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:1439-1441`

```kotlin
    fun refreshPane(pane: FileManagerPane = activePane) {
        val state = paneState(pane)
        if (closed || state.isLoading || state.refreshing) return
```

窗格已有防重。对照同一窗格的三处入口和拒绝条件，另测选择条实际点击范围，布局下限不能直接代表命中范围。
