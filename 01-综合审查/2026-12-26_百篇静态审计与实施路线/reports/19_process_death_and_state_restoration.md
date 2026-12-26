---
id: "19"
wave: 4
title: "配置变更、深浅色切换与后台杀进程状态恢复审计"
category: "协程、ANR、内存、状态恢复与后台功耗"
scope: ["apps/android/src", "apps/codex-runtime", "apps/antigravity-runtime", "libraries", "buildSrc", "tools"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-d-dsh-ui-gaps"]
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

# 19 配置变更、深浅色切换与后台杀进程状态恢复审计

优先修正两处可能改变保存结果的边界。弹幕服务的密钥输入在提交前就参与状态保存，主题编辑页在选择器返回时按可能已经重置的目标写入偏好。接下来要一起验证路由、编辑会话与滚动锚点。恢复了外框并不保证它仍指向同一条内容。

[扫描](#1-审计目标范围前置基线与扫描方法) · [统计](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [兼容](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [验证](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

- 仅审原有界面状态的归属、失效和恢复。按“入口及宿主 → 保存字段 → 重建时谁读取 → 身份失效时谁拒绝 → 用户确认后何时清除”追查。未构建、测试、执行仓库脚本或操作设备。completed 仅指静态审计完成。
- 已核对两仓 AGENTS、CONTEXT，与 `docs/doc-src/contracts/product_shell.md:24`、`docs/doc-src/contracts/product_shell.md:53`、`docs/doc-src/contracts/ai_execution.md:665`、`docs/doc-src/contracts/github_account.md:17`、`docs/doc-src/architecture/kiyori_file_manager.md:208`、`docs/doc-src/architecture/document_workbench.md:234` 等约束。原始工程路径相对 Kiyori，既有报告路径相对 Kiyori-Reports。
- 第 19 项无指定增量批次。以 `work/20261226-blueprint-a-subprocesses/blueprint.md:12` 的生成进程重建与操作不重放、`work/20261226-blueprint-d-ui-gaps/blueprint.md:98` 的拍题 UI 施工范围为边界。`work/full-audit-2026-12-26/reports/04_cross_process_fusion_and_chrome_sync.md:86` 至第 92 行已处理图片 EDIT 回传、播放器窗口租约、外观发布时序、隔离进程与启动任务等七项。本篇不重计这些问题，聚焦消费者的输入、当前操作对象、导航身份和位置。历史批次数字未参与统计。
- `settings.gradle.kts:26` 至第 60 行用于映射 18 个模块。以根目录 `rg --files -g '*.kt'` 为分母，用 `rg --path-separator / --count-matches -g '*.kt'` 加各表达式，按目录汇总文件数和匹配数。对照 `rg -o -F 'remember(' -g '*.kt'` 和 `rg -o -F 'rememberSaveable(' -g '*.kt'`。目录切片单独重算。覆盖可见 Kotlin 文件，含测试、上游、模板及工具。终端只见 gitlink。另读入口 Manifest、生成接线、持久层和相关测试。
- 同行词法命中保留注释、字符串和未编入变体的文件，不解析别名、跨行、特殊泛型或运行分支。次数不等于可达调用数、错误数、可保存字段数或实包体积。未把未检出的框架默认 Saver 判为缺失。

## 2. 现状量化画像与热点分布

### 全仓 Kotlin

每格为“命中文件数 / 匹配数”。R、S 分别代表 `remember`、`rememberSaveable`。圆括号列紧邻函数名，花括号列为一个普通空格接 `{`，M 是字面前缀 `remember { mutableStateOf`，包含带泛型的写法，也是 R 花括号列的子集。

| 目录与模块 | 文件分母 | R( | S( | R { | S { | M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `apps/android` 主应用 | 3891 | 495 / 2755 | 90 / 218 | 501 / 3328 | 171 / 576 | 407 / 2364 |
| `libraries/reader/app` 阅读 | 2471 | 193 / 798 | 11 / 24 | 218 / 776 | 45 / 89 | 179 / 558 |
| `libraries/reader/modules` book、rhino | 0、35 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `libraries/nightmare` | 457 | 29 / 110 | 5 / 9 | 36 / 228 | 8 / 19 | 34 / 176 |
| `libraries/webtoapp` 含 upstream | 1351 | 100 / 366 | 9 / 11 | 129 / 1270 | 28 / 86 | 112 / 943 |
| `libraries/dragonbones` | 3 | 0 / 0 | 0 / 0 | 2 / 3 | 0 / 0 | 1 / 1 |
| 其余可见目录 | 116 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 合计 | 8324 | 817 / 4029 | 115 / 262 | 886 / 5605 | 252 / 770 | 733 / 4042 |

其余 116 份分别是 `apps/antigravity-runtime` 13、`apps/codex-runtime` 10、`libraries/agent-runtime-contract` 7、fbx 4、llama 3、mmd 4、mnn 10、quickjs 4、shower 10、scene 1、buildSrc 35、tools 15。另有无空格 `remember{` 在 reader 命中 1 文件 2 次、webtoapp 1 文件 1 次。两种常用形式再含这 3 次，R 合计 9637，S 合计 1032。同一文件可命中多列，不跨列相加文件数。

工坊分母含本地 src 37、upstream/app 1309、upstream/shell 5，最后一组上述模式均为零。`libraries/webtoapp/build.gradle.kts:13`、`libraries/webtoapp/build.gradle.kts:35` 从上游、补丁及生成目录组装，原始命中不能直接归属独立 `:webtoapp:shell` 或断定宿主使用某一上游 Activity。`libraries/terminal` 未展开，不记作零。

### 保存后端与位置

剔除 `**/test/**` 和 `**/androidTest/**` 后剩 5914 份，仍含上游及工具。按同一“文件 / 次数”格式列出 `rememberSaveableStateHolder(`、整词 `SavedStateHandle`、`createSavedStateHandle(`、`override fun onSaveInstanceState(`、`rememberLazyListState(` 和 `rememberScrollState(`。

| 范围 | 文件分母 | Holder | Handle 词 | 创建 Handle | 显式保存重写 | LazyList | Scroll |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| app | 2646 | 12 / 14 | 5 / 11 | 4 / 4 | 2 / 2 | 81 / 114 | 246 / 442 |
| reader 含子模块 | 2021 | 0 / 0 | 2 / 4 | 0 / 0 | 1 / 1 | 49 / 60 | 83 / 112 |
| nightmare | 251 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 5 / 5 | 23 / 42 |
| webtoapp 全目录 | 897 | 2 / 2 | 0 / 0 | 0 / 0 | 4 / 4 | 21 / 24 | 54 / 91 |
| 其余 | 99 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Handle 词包含导入和注释。主应用五文件中 `apps/android/src/main/java/com/kiyori/app/startup/KiyoriExternalIntentActivity.kt:14` 是注释，第 16 行实际将 DEFAULT_ARGS_KEY 设为空 Bundle。阅读没有直接 Holder 命中，`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:632` 的 `rememberNavBackStack` 与第 870 行的导航装饰器已经负责条目保存。`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:72` 区分重新加载的 sessions 与保存的 selected、tab、query。示例说明应按入口读后端。

### feature 热点

任意 `**/feature/**/*.kt` 共 1525 份，M 在 app 的 1288 份中命中 322 文件 1973 次，在 reader 的 237 份中命中 5 文件 27 次。收窄到 `apps/android/src/main/java/com/kiyori/feature` 的 962 份仍为 322 文件 1973 次。

| app 主 feature 子目录 | settings | toolbox | chat | files | extensions | browser | anime | documents | workflows | 其余 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M 文件 | 47 | 55 | 51 | 21 | 20 | 29 | 18 | 22 | 6 | 53 |
| M 次数 | 433 | 309 | 282 | 153 | 151 | 149 | 124 | 90 | 72 | 210 |

- M 第一为 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:133`，50 次。memoryRepo、chatHistories 是可重新读取的 owner 和数据投影，禁止整批放入 Bundle。
- 各 48 次的 `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:124` 和 `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:226` 分别含编辑状态和异步回调的目标，比单纯菜单开关更值得优先追踪。
- S 两种形式合计最高的 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:107` 有 37 次，tab、indexTags、indexYear 等已有保存。另一端 `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt:91` 的 15 次中包括全文，保存次数高同样需要复核。

## 3. 制度性与根因诊断

### 先定位失效事件

| 事件 | 实际入口和保留边界 | 首要验证 |
| --- | --- | --- |
| 主窗旋转、分屏、折叠展开 | `apps/android/src/main/AndroidManifest.xml:375` 至第 378 行声明 orientation、keyboardHidden、screenSize、screenLayout、smallestScreenSize。仅这些项变化可由原 Activity 接收。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:568` 转交方向判定 | `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainOrientationCoordinator.kt:19` 同方向保留原状态，改变方向提示确认。即使 Activity 未变，条件布局移出组合仍可能丢本地值。折叠若伴随 density 等未接管变化要另测 |
| 用户确认重载 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:622` 调用 recreate，取消路径只关闭提示 | 进程可相同，Activity 和组合换代。正常 Activity 范围 VM 可存活，自建 Store 和 remember 需另核对 |
| 应用内切色、系统切色 | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:194` 消费系统深色并解析有效颜色，第 289 行下发主题。仅切应用偏好可重组。主窗声明未含 uiMode，系统切换可能重建，即使最终配色保持固定 | 分别测跟随系统、固定色与应用内深浅切换。用 Activity 身份和回调判断走了哪条路径 |
| 其他宿主 | `libraries/reader/app/src/main/AndroidManifest.xml:91` 阅读主入口接管 uiMode、locale、布局和方向。`libraries/nightmare/src/main/AndroidManifest.xml:15` 的 MainActivity 未显式接管。`libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:203` 是上游配置，最终值须查生成及合并结果 | 独立记录每个进程与窗口。`apps/android/src/main/AndroidManifest.xml:785` 的宿主 AI 窗与工坊自身进程不可合并判断 |
| 后台系统回收，保留任务 | 原进程的内存映射、自建 Store、Activity VM 全部消失。系统提供保存状态且重新命中同一宿主及注册身份时才可能恢复 Saver、Handle 和 Activity 结果 | 分开验证“已保存再回收”和“最后一次编辑尚未提交”。无回调、强停、划走任务、全新冷启均不能假定有 Bundle，持久证据以 owner 已确认修订为准 |

### 保存策略

1. 焦点、动画、菜单、忙碌中标志和删除确认只跟随存活操作。密码、令牌、未提交凭据同样短命，不能因需要跨旋转的体验就放入保存层。`docs/doc-src/contracts/github_account.md:25` 与 `docs/doc-src/contracts/github_account.md:51` 区分验证码与设备加密的外部授权会话。
2. 单界面、有界、非敏感的页签和排序可由 `rememberSaveable` 保存。跨子页或业务判断需要的最小 ID、修订和消费身份交给对应 VM 的 `SavedStateHandle`。两者共享宿主保存预算。`rememberSaveable(inputs)` 的输入用于在运行中重置，不能替代对恢复载荷内所有者及修订的校验。
3. 长文本需要恢复时，先核对原 owner 的保留和隐私契约。仅在原域内增加可清除、受保护的私有检查点，保存层只带引用。恢复草稿不能重放发送、工具、导出、授权或写回。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:240` 已探测私有草稿，第 288 行明确区分原生内容，第 301 行调用 flushDraft。后台窗口快照不能据此宣称跨进程可恢复。
4. 现有防线按局部组件或类验证。`apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshLayoutKitTest.kt:177` 验证日志折叠恢复，`apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriShellStateTest.kt:139` 验证最小化标志，`apps/android/src/test/java/com/kiyori/feature/files/FileManagerSessionStoreTest.kt:7` 验证最后一次释放。三者均不能证明从重建的路由进入正确内容。共同缺口是没有在上述样本中同时断言页面身份、领域修订、隐私边界与最终副作用。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F19-01 | P1 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt:238` | 未提交 AppSecret 可能进入恢复状态 | 敏感输入与展示开关共用保存方式 | 低 | 需兼容设计，保留加密 owner |
| F19-02 | P1 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:226` | 系统选择器返回时可能丢失 AI 气泡、全局头像或字体的真实目标，回调若复投可写错偏好 | 回调与发起目标寿命不同 | 中 | 需兼容设计，原偏好与角色 |
| F19-03 | P1 | `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:305` | Shell 已恢复，但 AI 深层条目及工具来源可能断开，Back 或子页恢复缺少依据 | 路由身份与外壳分开保存 | 高 | 需兼容设计，历史路由与来源 |
| F19-04 | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:111` | 未发送的多对话输入只保留在内存，进程回收后无法从该映射找回 | 未提交草稿与已提交执行记录寿命不同 | 高 | 需兼容设计，隐私与提交语义 |
| F19-05 | P1 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:785` | 节点参数与编辑入口随组合销毁，重载已保存节点无法还原未提交修改 | 多字段编辑缺少会话所有者 | 中 | 需兼容设计，工具参数保密 |
| F19-06 | P1 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt:93`、`apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt:57` | 正文、提问和追问按长度占用保存预算，恢复时编辑入口还可能缺席 | 载荷无界，外层身份与内层文本分离 | 高 | 需兼容设计，私有内容 |
| F19-07 | P2 | `apps/android/src/main/java/com/kiyori/feature/files/FileManagerSessionStore.kt:21` | 最后一个租用者离开到新宿主接入之间存在会话中断窗口，双栏位置与过滤可能回到默认 | 租约生命周期跟随组合 | 中 | 需兼容设计，唯一共享会话 |
| F19-08 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt:571` | 最近对话引擎筛选重置，原列表位置可能投向其他记录 | 列表、条件、查询存活范围不同 | 中 | 否 |
| F19-09 | P2 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:213` | 工坊搜索框可能恢复为展开，但查询已重置 | 视图保存与 VM 初始状态错位 | 低 | 需兼容设计，保留补丁边界 |

### 凭据与结果投递

**F19-01**　`apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt:83` 保存 configure，第 98 行挂载 DanmakuServiceSettings。第 237、238 行将 appId 和 secret 作为可保存字符串。第 257 行使用 PasswordVisualTransformation，仅影响显示。第 263 至 265 行提交成功后才清空。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSettingsStore.kt:43` 校验并加密正式凭据，覆盖不到提交前的系统快照。反例为 `apps/android/src/main/java/com/kiyori/feature/player/PlayerPanels.kt:605` 同类字段使用 remember。风险限于存在有效保存注册表且保存时尚有输入的窗口，未证实任何外泄。

**F19-02**　`apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:497` 先选 AI 再启动 GetContent。普通图经第 308 行转向裁剪，裁剪回调第 234、241 行分别用当前目标决定文件名和偏好，九宫图分支第 314、336 行同样取当前值。该值第 226 行默认为 USER。第 410、420、423 行的头像逻辑相同，`apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsFontAvatarSections.kt:321` 实际可选 global_user。字体另见 `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:1699`，AI 启动前第 1742 行改目标，回调内第 1705 行按目标复制。重建后若注册身份不匹配，结果可能未交付；若匹配而普通 remember 已重置，才存在按 USER 写入的风险。即使未重建，也要防异步复制期间二次发起改写目标。未观察到实际覆盖。

### 路由、草稿与预算

**F19-03**　`apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:285` 通过 KiyoriShellStateSaver 恢复主目的地、文件会话标志及设置栈，字段见 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriShellState.kt:578`。Router 在 `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:305` 至第 315 行用 remember 从 initialNavItem 初始化，一级栈缓存同样依赖内存。`apps/android/src/main/java/com/kiyori/app/ai/navigation/AppNavigationModels.kt:112` 以一个 initialEntry 建栈。第 315 行的缓存能覆盖同一组合内的切换，无法单独重建 `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:1452` 的 workflowId。工具返回另依赖 `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:360`、第 670 和 1059 行的 route.instanceId 与 shellState 配对。`apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:245` 在部分页面有稳定键，第 752 行的 SaveableStateProvider 只在对应 screenKey 再次被渲染时有用。再投递入口 Intent 也不能证明用户后续走过的子栈已还原。

**F19-04**　`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1711` 规范化输入后交给 delegate。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:124` 的 select 取当前对话，edit、put 和 consume 分别见第 134、145、205 行。第 426 行创建 ChatComposerDrafts，当前对话切换有映射保护，第 206 行消费还比对 expectedText。`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:492` 与第 3972 行读写的是面板模式。新进程创建新映射，这条链上未见草稿读盘。不能由此推断历史消息、已提交请求或附件全部丢失。`apps/android/src/test/java/com/kiyori/feature/chat/ChatDraftProtectionTest.kt:70` 已保护换会话后迟到的填入。新增恢复必须保留这一点，同时覆盖相同文本重新编辑但版本不同的场景。

**F19-05**　`apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:127`、第 131 行的新增和编辑入口均为 remember。NodeDialog 第 721 行开始，名称及描述、第 785 行的 actionConfigPairs、第 993 行的 extractExpression 都从传入节点或初值构造。第 2230 行确认后才经第 455 或 537 行进入 VM。`apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt:1020` 的 loadWorkflow 读取已保存对象，写入见第 1280、1376 行。因此即使修好 F19-03、仍能返回正确工作流，未确认参数仍有单独的丢失点。禁止为“恢复”提前提交节点、执行工作流或保存原始凭据。

**F19-06**　`apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt:93` 直接用现有 memory.content 初始化，第 100 行另存标签，第 211 行接受新全文。`apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt:588` 只有 isEditing 成立才挂载，`apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:106` 初始为 false。若父 VM 已重建，保存大字段仍未必能回到原编辑器。另一条路径是 `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchScreen.kt:361`、第 557 行的输入直接交给 `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt:53`、第 57 行写 Handle。maxLines 只限显示。两处按各自 Activity 独立测量，不将不同窗口字节直接相加。示意假设 20 万个 BMP 码元，单份 UTF-16 内容约 400000 字节，尚未算容器、其他窗口内条目和框架状态。只说明增长量级，不能据此断言 TransactionTooLargeException 已发生。

### 位置和筛选

**F19-07**　`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:326` 根据文件、文档、音乐等会话持有共享 VM，`apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostFilesActivity.kt:43` 可同时租用。`apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:1555` 通过 remember 获取，至第 1566 行 onDispose 释放。`apps/android/src/main/java/com/kiyori/feature/files/FileManagerSessionStore.kt:21` 租约归零时清 Store。若尚有另一窗口租用则保留；若旧组合先释放最后一份，`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:304` 会用启动目录和默认排序新建窗格，第 854 行的位置表也重新创建。即便 `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:208` 的 LazyListState 有恢复值，第 1584、1585 行仍会从 VM 取值滚动。未命中时 `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:1165` 返回默认对象，`apps/android/src/main/java/com/kiyori/feature/files/models/FileModels.kt:55` 为 0、0。全屏搜索另见 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileSearchPage.kt:113` 至第 120 行，已单独保存查询、筛选和排序，不能扩大为全部文件页丢失。

**F19-08**　`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:601` 保存列表状态，第 1568 行传入抽屉。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt:1269` 将其交给 selector。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt:571` 默认 all，第 586 行按引擎、查询重建集合，第 2211 行选择引擎，第 2442 行复用列表。查询本身来自 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:438` 的空初值流。条件比列表先失效时，相同索引已无原先含义。主动清除和用户正常关闭抽屉不能算异常恢复，需单测区分。

**F19-09**　`libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:171` 获取 MainViewModel 查询，第 191、213 行保存页签和展开标志。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:90` 初始查询为空，第 542 行 search 仅写流。第 56 至 73 行及 1482 行已有 CategoryFilterStore，开关启用时还核对分类存在性。仅当 UI 状态获恢复且 VM 全新时有空查询与展开态错位的可能。关闭时主动清空查询见 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:402`，不可借修复改变分类记忆开关或把用户搜索词写入长期偏好。最终生成源需复核。

## 5. 分阶段打磨与重构方案

以下为未来工单，各自仅写列出的文件，标“新增”者为建议路径。测试与对应工单同交付。F19-03 先约定路由恢复键，再联调 F19-02、05、06 和 08。身份恢复不成功时必须明确指出失败，不能猜测目标或自动重做。

### Phase 1（低风险快赢）

- **19-A → F19-01**　仅改 `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt`，新增 `apps/android/src/test/java/com/kiyori/feature/player/DanmakuInputRestorationTest.kt`。appId 与 secret 改成会话内普通状态，显式清除、提交成功及退出输入时清空。服务配置开关可保存。已加密凭据不回填。若 UI 回归，单独撤回展示改动，保留禁存密钥和测试。
- **19-B → F19-02**　仅改 `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt`，新增 `apps/android/src/test/java/com/kiyori/feature/settings/ThemePickerRequestTest.kt`。将三种默认目标改为可空请求，使用 `PendingPick(requestId, ownerId, target, phase)` 与 `consumeResult(key, phase)`，按目标分注册或强制单个未完成请求。为系统返回保留稳定注册身份，选择和裁剪之间只推进一次阶段。校验当前角色、来源与阶段后冻结目标，复制后提交前再检查，重复、未知、取消均不得写入。失配时沿已有反馈通道报错。回滚保留拒绝无身份写入的检查，独立撤销自动续接。
- **19-C → F19-09**　仅改 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt`，新增 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/WorkbenchSearchRestoreTest.kt`。在本地组合层将搜索展开态绑定存活的 VM 与当前页签，只在同会话恢复，有效查询仍从 VM 读取。新 VM 无查询证据时按既有初始状态关闭，禁止调用 search 覆盖加载结果。回滚仅撤此展开态策略，不写分类存储。

### Phase 2（核心治本）

- **19-D → F19-03**　仅改 `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt`、`apps/android/src/main/java/com/kiyori/app/ai/navigation/AppNavigationModels.kt`，新增 `apps/android/src/test/java/com/kiyori/app/ai/navigation/RouteRestoreContractTest.kt`。由 Router 实施 `snapshotAllowedEntries()` 和 `restoreValidated(snapshot, catalog, sessionId)`。只投影当前可恢复原生链所需的路由 ID、实例键、来源、父会话与经白名单验证的短业务 ID，工具返回沿用既有 Shell 快照编码。加载注册目录后一次验证、去重再挂载，显式新 Intent 优先。超预算或失效条目报告原因，不能自动执行历史动作。回滚撤掉新增可选快照读写，保留 Shell 原编码。
- **19-E → F19-04**　仅改 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/ChatDraftProtectionTest.kt`，新增 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatDraftCheckpoint.kt`。ChatComposerDrafts 唯一写入，经 `checkpoint(scope, chatId, revision)` 串行合并已绑定、允许保留的输入，在现有私有存储及设备加密边界下原子替换，不入备份。暂不保留无主输入、密钥和附件原件。`restoreIfUnchanged` 拒绝跨身份、对话已删、恢复期间新编辑和过期修订。发送确认、主动清空、删除或退出身份按修订失效，旧写不能越过清除标记。未知提交态核对原账本，绝不自动发送。若原域无法明确允许保留，先交付内存与失效守卫，跨进程恢复仍待验。回滚停读写，保留清除标志和加密边界，不转为明文。
- **19-F → F19-05**　仅改 `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt`，新增 `apps/android/src/test/java/com/kiyori/feature/workflows/NodeEditRestorationTest.kt`。VM 以工作流 ID、节点 ID 或新增实例 ID、基础修订管理单个 `NodeEditSession`。组合只读写草稿，确认后调原 addNode 或 updateNode。恢复只保存可验证的编辑身份及有界非敏感枚举，任意参数与脚本不进 Bundle。若要跨进程保留长字段，只对经分类允许的字段使用原域私有加密检查点，无法恢复的敏感字段明确要求重填。既有节点变化时阻止无提示覆盖。回滚撤掉编辑会话恢复，保留原提交格式和确认路径。
- **19-G → F19-06 记忆**　仅改 `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt`、`apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt`，新增 `apps/android/src/test/java/com/kiyori/feature/knowledge/MemoryEditRestoreTest.kt`。VM 持有未提交字段，按空间、记录 ID 或新建实例、updatedAt 和修订绑定编辑入口。已提交正文从原仓库读取，私有草稿获准后按受保护引用恢复，校验完成才展示。取消即清除，禁止把未提交正文提前写成正式记忆。回滚可撤去持久检查点，保留 VM 及正文禁入 Bundle 的约束。
- **19-H → F19-06 拍题**　仅改 `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt`，新增 `apps/android/src/test/java/com/kiyori/feature/camera/PhotoDraftBudgetTest.kt`。Handle 限工具类型、原会话绑定和短引用，草稿走 VM 同一份状态。旧 prompt、followUp 仅导入一次，安全接管后移除旧键，未确认写入前不得清空唯一副本。对话切换、原图片不可用或待发送结果未知须显式处理，不能自动追问。回滚保留旧键只读兼容和限制写入，不截断用户文本。

### Phase 3（长尾清债）

- **19-I → F19-07**　仅改 `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/files/FileManagerSessionStore.kt`、`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt`、`apps/android/src/test/java/com/kiyori/feature/files/FileManagerSessionStoreTest.kt`。把原租约与可跨重建的宿主级令牌绑定，区分显式结束与配置交接，最后一个真实租用者退出仍立即清理。进程重建只从经校验的会话引用找回允许保留的位置，按窗格、位置身份、排序及过滤修订重投影后，再按稳定条目与偏移定位。未获准保留的位置明确结束，绝不借机恢复写操作、选中集或失效授权。回滚先停读取新引用，按令牌释放剩余租约，保留原最后释放断言。
- **19-J → F19-08**　仅改 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt`，新增 `apps/android/src/test/java/com/kiyori/feature/chat/HistoryFilterRestoreTest.kt`。查询仍归现有 VM。与引擎枚举、抽屉模式、有效对话锚点组成 `HistoryViewKey`，不将全文检索词、结果集写入保存层。先等引擎映射与筛选结果就绪，键一致才定位。条件已清除时禁止套用旧偏移。回滚撤销锚点恢复，不改变搜索与删除行为。

## 6. 兼容性、风险与红线核对表

| 边界 | 保留项与回滚要求 |
| --- | --- |
| 单一所有者 | KiyoriShellState 管主壳，AppRouterState 管路由，ChatComposerDrafts 管输入，工作流 VM 只暂存未提交编辑，FileManagerSessionStore 在主进程共享。UI、AI 工具和适配器不得创建第二套仓库。恢复失败可见，不静默降级或补发 |
| 进程与模板 | `:reader` 不反向依赖 `:app`。`:nightmare` 的 MainActivity、HarnessViewModel、执行器和命名空间保留。`:webtoapp:shell` 不引入宿主。工坊 upstream、来源锁和生成目录只读。`libraries/terminal` 独立 |
| 受保护接口 | 保留 `com.kiyori`、`com.ai.assistance.operit`、`com.ai.assistance.operit.terminal`、`apps/android/src/compatibility/`、AIDL/JNI、原生协议、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`。保持外部 Intent 默认空参数，不把 extras、ClipData 或历史授权位恢复为新的写权限 |
| 存储和撤回 | 原 DB、偏好、文档草稿、ObjectBox 版本与 UID 备份不动。禁止覆盖历史格式。新检查点采用独立可选版本、原域加密与不备份目录，按会话隔离并限制生命周期。先读旧格式，原子写入成功再切引用，失败保留旧证据。未知版本不得覆盖。回滚只停用对应新增读写，不能恢复已删除或已消费内容 |
| 产品与工程 | 保持原生 Kotlin/Compose 与 Android Rust/JNI，自有应用及辅助 APK 固定 0.1.0 / 1。Office、Ubuntu、FFmpeg、ONNX、Mihomo 离线能力和 `apps/android/libs/office-runtime-arm64`、`local.properties`、`work/` 不清理。新克隆缺失本地输入不作为缺陷。不改根双语 README、`docs/TODO/history/` 与许可证 |

## 7. 防退化制度与自动化守卫设计

- **差异扫描**　对新增或修改的 saveable、Saver、Handle 写操作追踪值来源。密码输入、密钥、Cookie、原始 Intent、完整实体、可无限增长集合或未限定文本进入时阻止合入，要求原 owner 和测试说明。检查实际值类型与输入回调，不按变量名一刀切，showPasswordDialog 之类布尔值允许保存。Launcher 读可变目标时检查请求阶段、身份、取消清理和迟到回调。
- **状态机契约**　纯 JVM 表驱动覆盖缺失、旧版、未知版、同 ID 新修订、同文本新编辑、目标被删、跨账号、先取消再到达、先清除再迟到落盘。断言恢复最多一次，业务提交计数在用户确认前为零。两窗租用分别模拟新窗先到、旧窗先退和显式结束。用既有 `apps/android/src/test/java/com/kiyori/app/startup/KiyoriExternalIntentActivityTest.kt:76` 的 Handle 构造边界作回归对照。
- **组合与整窗分层**　StateRestorationTester 检查 Saver 轮转，ActivityScenario.recreate 检查注册和宿主恢复，真实后台回收另测 PID。用合成文本和不可识别的占位串，在测试内对保存后的 Bundle 做 Parcel 往返，仅上报分项字节、总量和真假断言，禁止记录正文。关闭页面、移除 Holder 键后重复采样，检查长时间导航是否残留。
- **建议内部预算**　初始以每个新增业务快照 8 KiB、每个 Activity 完整保存包 128 KiB 为评审线。先记录无业务、单页和多页基准，超线须定位贡献者并阻止新增无界增长。该值为建议，非平台上限或当前实测。Binder 缓冲由并行事务共享，低于评审线也需验证实际保存与读取。超限不能截断原文或丢弃未提交修改。

## 8. 后续实测与 `verification_pending` 清单

以下命令均未运行。测试类注明“新增”者需对应工单先落地。后续在补齐本地输入的授权环境串行执行，使用无个人信息的测试数据。设备探针仅限可回收测试任务，切换主题、旋转与折叠后还原环境。后台回收需先让 Activity 停止并完成保存，从最近任务返回，核对原 PID 消失与新 PID 出现。若前台服务使进程仍存活，该次无效，不能用 force-stop 或“不保留活动”冒充系统回收。

| 编号 | 状态 | 关联与建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V19-01 | verification_pending | 事件基线。`.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后核对 `build/android/app/outputs/apk/debug/app-debug.apk`，`adb shell dumpsys activity activities` 配合测试生命周期计数 | 核对合并 Manifest 与 app、reader、nightmare、webtoapp 各宿主。区分旋转取消与确认、同方向折叠、分屏、应用切色及系统切色。记录进程、窗口是否重建和所在页，四类宿主分别验收 |
| V19-02 | verification_pending | F19-01。`.\gradlew.bat :app:testDebugUnitTest --tests "*DanmakuInputRestorationTest"`（新增） | 两入口输入合成标记，保存后检查可恢复字段中不存在密钥，未提交输入重建后为空，已提交凭据仍由原存储管理 |
| V19-03 | verification_pending | F19-02。`.\gradlew.bat :app:testDebugUnitTest --tests "*ThemePickerRequestTest"`（新增），选图及裁剪期间各做一次宿主重建 | AI 普通图与九宫图、全局头像、AI 字体只写原目标一次。取消、重复回调、角色切换和身份缺失均零写入，失败明确 |
| V19-04 | verification_pending | F19-03。`.\gradlew.bat :app:testDebugUnitTest --tests "*RouteRestoreContractTest" --tests "*KiyoriShellStateTest" --tests "*KiyoriExternalIntentActivityTest"`（首项新增） | 工作流详情、工具来源、嵌套设置在重建和任务恢复后逐层 Back 正确。新 Intent 不被旧跳转覆盖，过期动态路由不执行，不恢复完整外部参数 |
| V19-05 | verification_pending | F19-04。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatDraftProtectionTest"` 扩展后，`adb shell pidof com.kiyori`、`adb shell input keyevent KEYCODE_HOME`，待停止后 `adb shell am kill com.kiyori`，任务返回再查 PID | 两对话分别输入并切换，已确认检查点仅恢复至原对话，明确记录未落盘窗口。迟到保存、已发送、主动删除及跨身份不复活，未知提交无重发 |
| V19-06 | verification_pending | F19-05。`.\gradlew.bat :app:testDebugUnitTest --tests "*NodeEditRestorationTest"`（新增），按 V19-05 回收 | 新增和编辑分别在未确认、已取消、底层节点已变更时恢复。允许保留的值与正确节点匹配，敏感参数要求重填，未确认零提交零执行 |
| V19-07 | verification_pending | F19-06。`.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryEditRestoreTest" --tests "*PhotoDraftBudgetTest"`（均新增），设备按 V19-01、05 复测 | 分别输入 0、4 千、5 万、20 万码元与多标签、连续多页，记录各 Activity 的 Parcel 增量、总量、恢复耗时与异常。保存包不随正文线性增长，原文无截断，失效引用不串记录，超评审线有分解 |
| V19-08 | verification_pending | F19-07。`.\gradlew.bat :app:testDebugUnitTest --tests "*FileManagerSessionStoreTest"` 扩展后，在 Shell 单窗及阅读文件窗并存时重建 | 双栏使用不同目录、排序与过滤，检查锚点和活动窗格。仅配置交接不清 Store，真实退出最后一窗只清一次。回收后不套用其他目录的位置，不恢复过期授权 |
| V19-09 | verification_pending | F19-08。`.\gradlew.bat :app:testDebugUnitTest --tests "*HistoryFilterRestoreTest"`（新增） | 选择非默认引擎并深滚，交叉测试慢查询、删除锚点、重建及进程回收。仅条件和记录均匹配时定位，不误复用索引或保存原始词 |
| V19-10 | verification_pending | F19-09。`.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*WorkbenchSearchRestoreTest"`（新增），`adb shell pidof com.kiyori:webtoapp` 对照任务恢复 | 复核生成的 MainViewModel、Manifest 和本地页面。新旧 VM 分别验搜索开合与查询一致性，分类记忆开关各测一次，并覆盖已删除分类。独立模板无宿主改动 |

### 可核验源码摘录

#### F19-01 · DanmakuServiceSettings · secret

`apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt:237-238`

```kotlin
    var appId by rememberSaveable { mutableStateOf("") }
    var secret by rememberSaveable { mutableStateOf("") }
```

两项输入都以空串初始化并注册可保存状态。核对提交前有输入的重建窗口，遮罩和提交后的加密不能证明此时未保存。

#### F19-02 · rememberThemeSettingsChatRuntime · bubbleImagePickerTarget

`apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:226-228`

```kotlin
    var bubbleImagePickerTarget by remember { mutableStateOf(ThemeSettingsBubbleTarget.USER) }
    val bubbleImageCropLauncher =
        rememberLauncherForActivityResult(CropImageContract()) { result ->
```

回调注册在这里，普通组合状态重新创建后目标回到 USER。需分别验证回调没有送达与送达后目标已变两种情形。

#### F19-02 · onPickBubbleAiImage

`apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:496-499`

```kotlin
        onPickBubbleAiImage = {
            bubbleImagePickerTarget = ThemeSettingsBubbleTarget.AI
            bubbleImagePickerLauncher.launch("image/*")
        },
```

发起方在启动选择器之前明确选择 AI。回调写入前必须仍能证明是这次操作、这个目标。

#### F19-02 · onBubbleAiImageUriInputChange

`apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:241-244`

```kotlin
                            when (bubbleImagePickerTarget) {
                                ThemeSettingsBubbleTarget.AI -> {
                                    state.onBubbleAiImageUriInputChange(internalUri.toString())
                                    state.onBubbleAiUseImageInputChange(true)
```

裁剪完成后的提交根据当时的目标分支。没有同一次操作的目标证据时，不应向任一偏好写入。

#### F19-03 · KiyoriShellStateSaver

`apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:285-287`

```kotlin
    var shellState by rememberSaveable(stateSaver = KiyoriShellStateSaver) {
        mutableStateOf(KiyoriShellState())
    }
```

外壳可以从注册表取回自身状态。仍需单独核对恢复出的页面来源和子路由。

#### F19-03 · routerState

`apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:304-307`

```kotlin
    val routerState =
        remember {
            val initialEntry = operitNavigation.initialEntry(initialNavItem)
            AppRouterState(
```

路由从初始入口创建，普通 remember 只覆盖组合存续期。重建后应核对深层 ID 和返回路径。

#### F19-04 · ChatComposerDrafts

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:110-114`

```kotlin
internal class ChatComposerDrafts {
    private val drafts = mutableMapOf<String, TextFieldValue>()
    private var activeId: String? = null
    private var version: Long = 0L
    private val visible = MutableStateFlow(TextFieldValue(""))
```

对话映射和编辑版本属于此实例。新实例不继承旧内存，验证时需保留同文重编与迟到消费的版本检查。

#### F19-05 · NodeDialog · actionConfigPairs

`apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:785-785`

```kotlin
    var actionConfigPairs by remember { mutableStateOf(initialActionConfigPairs) }
```

参数对初值来自已加载状态。核对编辑未确认便重建的情形，恢复不得触发节点执行。

#### F19-06 · EditMemoryDialog · content

`apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt:92-94`

```kotlin
    var title by rememberSaveable(memory?.id) { mutableStateOf(memory?.title ?: "") }
    var content by rememberSaveable(memory?.id) { mutableStateOf(memory?.content ?: "") }
    var contentType by rememberSaveable(memory?.id) { mutableStateOf(memory?.contentType ?: "text/plain") }
```

以记忆 ID 区分输入仍会保存正文。需联测父层编辑入口和同宿主保存量。

#### F19-06 · PhotoWorkbenchViewModel.followUpDraft

`apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt:54-57`

```kotlin
    private var followUpState by mutableStateOf(saved.get<String>("followUp") ?: "")
    var followUpDraft: String
        get() = followUpState
        set(value) { followUpState = value; saved["followUp"] = value }
```

追问赋值同时写进保存句柄。独立测量该宿主的状态体积，不能据此认定已发生超限异常。

#### F19-07 · FileManagerSessionStore.release

`apps/android/src/main/java/com/kiyori/feature/files/FileManagerSessionStore.kt:19-23`

```kotlin
    fun release(current: ViewModelStore) {
        check(store === current && leases > 0)
        if (--leases == 0) {
            store = null
            current.clear()
```

仅最后一份租约释放时清空共享存储。保留另一文件窗口作为反例，并核对同一会话两侧窗格的锚点。

#### F19-08 · historyListState

`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:600-601`

```kotlin
    val scrollState = rememberScrollState()
    val historyListState = rememberLazyListState()
```

历史列表有自己的位置状态。恢复时还需验证它对应同一个筛选集合。

#### F19-08 · engineFilter

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt:571-571`

```kotlin
    var engineFilter by remember { mutableStateOf("all") }
```

重建组合后引擎筛选以全部为初值。核对列表定位到的会话 ID，排除用户主动清空。

#### F19-09 · HomeScreen · isSearchActive

`libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:212-214`

```kotlin
    val activeTab = WorkbenchTab.entries.getOrElse(tabPagerState.targetPage) { currentTab }
    var isSearchActive by rememberSaveable { mutableStateOf(false) }
    var showCreateDrawer by remember { mutableStateOf(false) }
```

展开标志可单独保存。需用新旧 ViewModel 分别验证查询与页签的一致性。

#### F19-09 · MainViewModel.searchQuery

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:90-91`

```kotlin
    private val _searchQuery = MutableStateFlow("")
    val searchQuery: StateFlow<String> = _searchQuery.asStateFlow()
```

上游新实例以空查询起步。这里仅核对来源，最终生成源待验证，不改上游及分类记忆。
