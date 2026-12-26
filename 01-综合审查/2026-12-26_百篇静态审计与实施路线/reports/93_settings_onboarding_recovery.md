---
id: "93"
wave: 15
title: "引导权限、设置检索与来源恢复"
category: "跨域可靠性与百篇总验收"
scope: ["apps/android/src/main/java/com/kiyori/integration/ai/onboarding/", "apps/android/src/main/java/com/kiyori/app/startup/", "apps/android/src/main/java/com/kiyori/app/shell/", "apps/android/src/main/java/com/kiyori/app/ai/shell/", "apps/android/src/main/java/com/kiyori/app/ai/screens/", "apps/android/src/main/java/com/kiyori/data/preferences/SettingsSearchHistoryStore.kt", "apps/android/src/main/java/com/kiyori/feature/settings/screens/", "apps/android/src/test/java/com/kiyori/", "docs/doc-src/contracts/product_shell.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261010-onboarding", "20261226-wave0-dsh-ui-gaps", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 1
  p2: 5
verification_pending_items: 6
---

# 93 引导权限、设置检索与来源恢复

**优先核对从系统设置返回后的最后一次读数。** 权限页有两条协程能发布同一组数据，只有一条维护错误提示。较早的读取若较晚完成，用户看到的权限行可能与刚做出的选择不符。另一个容易混淆的场景是从详情回搜索应保留原词，退到设置首页后重新打开普通搜索应得到空输入。两者现在使用同一个保存键。

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 和提交见页首。已读双方 `AGENTS.md`、产品 `CONTEXT.md:136-149,151-166`、资料库入口和总索引。对照 `docs/doc-src/contracts/product_shell.md:52-56,125-137,228-238,247-259` 与 `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:648-662,669-687`。文档中的旧包称谓按当前 `integration/ai/onboarding` 源码定位。只用 Git 只读查询、PowerShell 文本读取和 rg。completed 仅指静态审计，未执行构建、测试、项目脚本、网络或设备操作。

- 以 `git ls-files` 对应的 Android 主源集为界，`rg --files` 枚举引导目录，加搜索目录、页面、路由注册与历史存储四个文件。用 `rg -c '^'` 计含注释空行的物理行，按 `readKiyoriPermissionSnapshot`、`completeOnboarding`、`settingsSearchUiState`、`SettingsSearchHistoryStore` 和 `KiyoriSettingsAnchor` 反向追主壳、宿主、具体页面及测试。下表分母不含这些追踪文件。未枚举系统厂商设置页、反射运行结果、各语言所有命中词和全部外部工具的现场行为。
- 旧批 `20261010-onboarding` 的 `05_legal_documents_review.md` 只作协议历史。Wave 0 界面报告 S04-01 与 `work/20261226-blueprint-d-ui-gaps/blueprint.md:68` 关注重看标题和大字，`work/20261226-blueprint-b-arch-deadcode/blueprint.md:1450-1454,2032-2038` 关注智能体设置导入。核对 A–E 交接图的同名路径及首启、搜索关键词，未将独立进程启动、旧导入替换、资料生成或性能推算转为本题缺陷。
- 第 46 篇 G047 / F06-05 统计可见项与组头。第 12 篇第 92 行及 F12-06 已区分集中授权与语音场景。G144 / F19-02 / W086 的外观选择器、G145 / F19-03 / W078 的深层路由、G279 / F36-01 / W087 的多语键均排除。第 48 篇 R48-01 至 R48-10 优先，第 50 篇按文件分单。本文只统计 6 项新判断。

## 2. 现状量化画像与热点分布

| 范围 | 可复核分母 | 核查结果及边界 |
| --- | --- | --- |
| 首启与权限 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/` 下 8 个 Kotlin 文件，4,930 行 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingContract.kt:5-12,93-126,128-175` 有 6 步、23 项、6 种状态。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionPresentation.kt:51-103,128-143` 的 5 组依次 7、3、5、3、5 项，8 个动作种类含 NONE。逐组核 23 项分区，未逐项触发系统界面 |
| 设置搜索 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchCatalog.kt:9-16,33-55,413-427,1068-1084` 与 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:59-84,271-290`，1,084 + 345 行 | 3 类目标均追到派发点。目录按 `KiyoriSettingsAnchor.` 计 39 个显式引用行，提取成员名去重 29 个。详细追 5 个不同锚点，即通知 3 个、执行模式 1 个、语言 1 个。另 24 个未逐项证明可见。`apps/android/src/main/java/com/kiyori/app/ai/shell/AgentSettingsCatalog.kt:62-275` 定义 4 组 21 行，循环展开与别名不计作独立锚点 |
| 路由与历史 | `apps/android/src/main/java/com/kiyori/app/ai/screens/ScreenRouteRegistry.kt:155-161,394-398,463-499,544-558` 计 694 行，`apps/android/src/main/java/com/kiyori/data/preferences/SettingsSearchHistoryStore.kt:13-41` 所在文件 41 行 | 注册器优先复用原 Screen，必要时按参数构造，枚举支持名字与数值。历史有一个独立 DataStore、一个键、50 条上限，2 个消费页面。核心共 12 文件、7,094 行，未将路由条目数当可见行数 |
| 测试原文 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/` 5 个文件 50 处 `@Test`，另选启动门、目录、导航、历史各 1 文件，分别 5、10、3、4 处 | 共 9 文件 72 处注解。`apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingContractTest.kt:117-142,239-271,289-316,415-458` 和 `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingPermissionsTest.kt:11-63` 保护默认与选择。`apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchTest.kt:15-69,121-196,232-244` 核映射与排序，`apps/android/src/test/java/com/kiyori/app/shell/KiyoriSettingsSearchNavigationTest.kt:8-34` 核栈与存取。注解数不代表通过数 |

### 2.1 首次进入、中断与重看

1. `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainStartupGateCoordinator.kt:19-27,36-46,116-131` 先判未完成，再判协议过期，最后才展示内容。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingContract.kt:28-52` 新会话从 WELCOME 开始，跳过介绍最多到协议。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:707-740,800-811` 阅读正文不等于同意，拒绝先确认退出或关闭重看。
2. `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingPreferences.kt:12-39,48-53` 用键存在性区分未选过与明确清空。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingContract.kt:192-220` 先取可处理交集，首次按媒体是否适用选择旧存储。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingPermissions.kt:27-79,113-140,197-214,315-327` 保留 SDK 差异及使用时确认。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionDisclosure.kt:240-272` 已区分已选待授权与部分授权。
3. `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:214-226,276-283,317-348,366-389,401-464,467-485,743-787,2015-2083` 只持久化首启选择。运行时合批后等回调，外部设置等返回，停止推进代际。拒绝后未授予项仍可见，最后一轮的继续按钮走停止再完成，用户也可在未启动队列时明确跳过权限。未见授权返回自动完成或重发。重建丢弃队列、重读事实、重回第一页符合契约。
4. `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1133-1145` 设置重看传入已同意与 `startFromBeginning = true`，两个关闭回调均交原 Shell。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:819-839` 以独立窗口隔离输入。重看勾选从空开始，不应写初次选择或完成键。

### 2.2 搜索目标及来源

- `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:310-315,351-357,1086-1089` 的权限和使用引导由 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchCatalog.kt:533-540,557-564,875-892` 投影，旧更多功能循环跳过重复项。`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:975-989,1133-1145` 的 Page 分派确有两个页面。Tool 由 `apps/android/src/main/java/com/kiyori/app/ai/shell/ToolSettingsDestination.kt:11-41` 的 7 个目标交原启动器，保留外部返回路径。
- Detail 经 `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:1138-1143,1314` 到 `apps/android/src/main/java/com/kiyori/app/ai/screens/KiyoriSettingsDetailResolver.kt:24-27,53-54,83`，再到 `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:1257-1276,1510-1532,1831-1850`。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchCatalog.kt:246-251,374-402,750-757` 的执行模式命中 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ToolPermissionSettingsScreen.kt:198-203,372-375,426-438`，不满足条件有说明分支，不能据隐藏控件判空页。通知三项见 F93-04。
- 语言命中 `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriAppearanceCenterPage.kt:166,644-669` 的语言标签与控件。只有显式选中不同语言才调用切换并请求重开任务。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:65-79,116-126` 按 Context 与 Configuration 重建目录，初始词单独消费。手动切语触发新任务与同会话详情返回分开验，历史仍保留原词，不自动翻译、不伪造跨任务返回。
- `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSettingsNavigationState.kt:6-23,71-96,108-136` 列 8 来源、5 呈现方式。`apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:1262-1291` 对智能体详情临时转到权限或搜索记录返回深度。`apps/android/src/main/java/com/kiyori/app/shell/KiyoriShellState.kt:318-335,407-444` 弹栈按来源处理，负一屏直达可直接返回。这里只核查询与提示，不改栈。

## 3. 制度性与根因诊断

- **同一次首启有两处写入决策。** 在内存里过滤旧选择后，后续比较失去原始偏好这个基准。完成时 UI 和启动门又各调用一次写入。首启所选、系统实际授予、首启是否完成应分别以原偏好、系统读数和启动门提交为准。
- **回调的代际只覆盖部分刷新。** 授权结束由操作代际把关，后台读取与提示本身还需一致的时序。系统通知是否可用、运行时权限是否适用、应用内回复通知偏好是不同事实。把其中任何一项当作另一项，会让设置命中的行看起来可用却无法解释系统拦截。
- **搜索页有三个生命周期。** 设置会话包含一次或多次搜索，单次搜索可暂时被详情覆盖，历史订阅又可在页面仍显示时终止。恢复键只有设置会话维度，读取成功布尔值也未刻画活跃订阅与失败终止的区别。

## 4. 发现清单（Findings）

| 编号 | 等级 | 证据 | 影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F93-01 | P2 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:195-213,253-264,467-481` | 中断重建后，曾被过滤的勾选可能在下次撤销权限后再出现 | 首次清洗未比较落盘原值 | 中 | 保留缺键和显式空的差别 |
| F93-02 | P2 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:267-273`、`apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainStartupGateCoordinator.kt:40-45,101-104` | 一个首启完成事件两次调用同一偏好写方法 | 两处均承担提交 | 低 | 兼容入口只读，重看零写入 |
| F93-03 | P1 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:145-202,206-218,223-231,331-338` | 返回后旧快照可能覆盖新读数，错误提示可能与行状态分离 | 两个不同键的协程独立发布 | 中 | 保留授权锁与集中请求 |
| F93-04 | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt:193-213,242-259,277-282,300-338` | 通知系统拦截提示可能过期，三个搜索锚点的分组偏移沿用旧判断 | 按 Context 缓存且读错按开启处理 | 中 | 只复查，禁止代改通知偏好 |
| F93-05 | P2 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:95-105,127-145,213-220,282-288` | 曾成功后读流失败，重试入口消失，旧标签仍可操作 | 失败只赋错误文字，未撤销就绪状态 | 中 | 不覆盖历史、不自动清空 |
| F93-06 | P2 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:268-272,975-987`、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:74-80,87-94,116-126` | 普通搜索退出再开可能恢复上次未提交词与首次进入标志 | 搜索状态保存键比一次搜索活得久 | 中 | W052 单写，保留详情返回与显式初始词 |

**F93-01。** 假设用户曾明确勾选相机，系统确认期间页面重建。新实例初读已授予，选集为空。再次读数仍相同时，`sanitizedSelection != selectedPermissionIds` 为假，旧偏好未被同步。若还没完成就离开，随后系统撤销该权限，再建实例会重新读到旧勾选。相同授权变化发生在存活实例时，第 261-263 行却会写空集。差异在提示与选择，后续仍需显式点击，没有证据表明自动申请。

**F93-02。** `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:588-601` 将完成回调交给启动门。启动门第 45 行绑定同类偏好的 `complete`，该方法在 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingPreferences.kt:15-20` 写完成版本并移除选择。页面已有防双击开关，挡不住一次回调内部两次调用。当前两次目标值相同，不推断两次物理写盘或数据损失。`apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriStartupExperienceSurfaceTest.kt:260-270` 还锁定页面直接写入的源码形状，调整时须同步改为行为断言。

**F93-03。** 假设无障碍连接更新触发读取 A，系统返回触发读取 B。A 的键不含 `refreshRequestId`，B 的键不含连接状态。若 A 先取到旧状态而较迟恢复，B 先发布，A 仍能改写两份投影。A 没有 B 的失败与取消分支，B 的错误也不会随 A 成功同步清除。`operationGeneration` 守住回调结束，无法裁定两份读取结果。第 211-212、242-275 行正确区分 Activity 返回与等待结果，必须保留。风险涉及用户根据旧读数作下一次明确选择，未声称会扩大授权或已观察到崩溃。

**F93-04。** 系统拦截横幅由 `areNotificationsEnabled()` 决定，提示音开关则随应用内回复偏好启用。用户在同一组合留存期间切出修改系统通知后，Context 不变就没有新读数。若页面已销毁再建则会重查，故不推断每次返回都错误。读数异常时直接采用 true 还会省略横幅。`apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsSpotAnchor.kt:158-179` 可把已组合目标带入视口，无法纠正上游的过期分组判断。现有滚动在动画完成前写已消费，动态分组下需实测命中。

**F93-05。** 初读异常时第 215 行确有重试。若 `history` 已发过一组值再抛错，收集结束，`historyReady` 仍为真。下一次成功写入在第 99 行清除提示，也不会自行重建订阅。重进页面可重新收集。`apps/android/src/main/java/com/kiyori/data/preferences/SettingsSearchHistoryStore.kt:22-40` 的事务内解码会阻止坏记录被普通保存覆盖。`apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:125-132,154-155,189-191,311-315` 另有明确清理入口，不能据此认定搜索页可恢复订阅。

**F93-06。** 底栏 HOME → SEARCH → PERMISSIONS → SEARCH 应保留输入和滚动。随后退回 HOME 再开 SEARCH，`apps/android/src/main/java/com/kiyori/app/shell/KiyoriSettingsNavigationState.kt:71-96` 的 push 与 pop 通过 copy 沿用 sessionId。搜索保存容器仅见声明和按该键使用，未见弹出搜索时移除。第 271 行仅清理文件管理状态。故同一壳实例内，两条路径可能取到同一份 `query`、`entered` 与列表位置。新设置会话使用独立键，不认定跨来源串词；详情临时覆盖也不能无条件清空。

## 5. 分阶段打磨与重构方案

### 5.1 第一阶段，统一返回后的读数

以第 50 篇逐路径查主写者，再查已归档 51–90 各篇的文件名和第 5 章。`KiyoriAppShell.kt` 由 W052 持有，第 78、81、82 篇仅引用其接线。以下其余拟改文件未命中第 50 篇逐文件 W 表或 51–90 新主单。第 06 篇 B 与旧图 B、D 的同路径约束仍需合并。表内为唯一修改清单，测试名称后标拟建表示本基线不存在。

| 工单与对应项 | 唯一持有人及文件 | 实施与回滚 |
| --- | --- | --- |
| 93-A · F93-03 → V93-03 | 第 06 篇 B 的权限设置页负责人合入，`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt`、`apps/android/src/test/java/com/kiyori/integration/ai/onboarding/PermissionSnapshotRefreshTest.kt`（拟建） | 连接变化、主动刷新和返回都提交到现有 refreshRequestId。一个读取者产出同代 snapshot 与 capabilities，仅当当前代仍匹配才一起发布并收尾。初读无有效对时显示未确认，后续失败保留上次值与旧值提示，取消继续抛出。保持有操作时禁止二次启动，撤回时只撤读取调度和新增断言，不覆盖 G047 的组头改动 |
| 93-B · F93-04 → V93-04 | 现有智能体通知页负责人，`apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt`、`apps/android/src/test/java/com/kiyori/feature/settings/screens/AgentNotificationVisibilityTest.kt`（拟建） | 使用原系统查询，在初显及前台恢复刷新。将已启用、已拦截、读取失败映射到可见提示，按实际渲染组键计算位置。目标组就位后再消费首次定位，完成后普通刷新不抢用户滚动。旧图 B 仅交导入差量，同一持有人重定位。撤回提示投影与定位，不写 DisplayPreferences |

93-A 的提交条件为 `request == currentRequest && ownerActive`，失败及 finally 同样校验。授权动作仍由 `finishOperation(generation)` 判定，观察到状态变化只发刷新信号，不能解除待回调状态。93-B 不用 SDK 低于 33 时的通知权限“不适用”推算系统通知总开关。

### 5.2 第二阶段，校正首启选择与完成提交

| 工单与对应项 | 唯一持有人及文件 | 实施与回滚 |
| --- | --- | --- |
| 93-C · F93-01、F93-02 → V93-01、V93-02 | 首启页负责人统一合入旧图 D 的 S04-01 文件差量。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt`、`apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriStartupExperienceSurfaceTest.kt`、`apps/android/src/test/java/com/kiyori/integration/ai/onboarding/OnboardingChoiceRecoveryTest.kt`（拟建） | 先做选择，再做完成，分别验收。保留原偏好类与启动门。回滚先撤单次完成转交与配套测试，再撤初读比较，禁止重建已清除选择或改完成版本 |

1. 初读保留 `hadChoice`、原选集及当次过滤结果。只有未完成的首启、有显式选择、读数有效且过滤结果改变时，才在现有状态更新路径用 `saveSelectedPermissions` 写回。提交前复核当前选择尚未被用户改写，完成后禁止迟到写。空结果写显式空值；未选过保持缺键，重看不读取或写回首启选择。不能在 Composable 求值时直接写偏好。
2. 保留当前步骤、协议、授权、导航及防重复检查。首启点击只调用 `onComplete`，沿原回调交 `KiyoriMainStartupGateCoordinator.completeOnboarding` 一次，重看仍只退设置。替换原源码测试第 270 行对页面写入字符串的正断言，保留队列不自动完成及代际检查。以注入计数核整条转交，禁止通过删测消除失败。

### 5.3 第三阶段，拆开订阅终止与搜索退出

| 工单与对应项 | 唯一持有人及文件 | 实施与回滚 |
| --- | --- | --- |
| 93-D · F93-05 → V93-05 | 搜索页负责人，`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt`、`apps/android/src/test/java/com/kiyori/app/ai/shell/SettingsHistoryReadStateTest.kt`（拟建） | 收集失败先撤就绪，再保留可见读错与重试，旧标签只读，编辑草稿不得擅自提交。独立区分写错，写成功不能清除已终止订阅的读错。重试重建原收集并按最新值重核待删词，普通检索与原未就绪导航路径仍可用。撤回页面状态与断言，保留存储 |
| W052 追加 · F93-06 → V93-06 | 仅 W052 接收差量和断言，`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt`、`apps/android/src/test/java/com/kiyori/app/shell/SettingsSearchEntryStateTest.kt`（拟建随 W052） | 沿原 sessionId 保存，以一次 SEARCH 是否仍在有效设置会话中区分详情覆盖与退出。稳定状态确认已弹出 SEARCH 或会话已结束才对原键 removeState，保留挂起父会话、详情、转场中和暂时失焦的键。撤回按键释放及测试，保留 W052 原可见期工作 |

W078 只提供现有来源、挂起及恢复样本，W086 选择器与 W087 的 `strings_onboarding_redesign.xml` 各语言及 `OnboardingLocaleContractTest.kt` 均不领写权。各单完成先复定位，再按 93-A、93-B、93-C、93-D、W052 的顺序验收差量。遇冲突保留上游已验修改，按依赖顺序反向撤本次增量，禁止用清偏好、清库或重新申请权限代替回滚。

## 6. 兼容性、风险与红线核对表

| 约束 | 本题边界与停止条件 |
| --- | --- |
| R48-01、05 | 固定自有版本 0.1.0 / 1、自有库 0.1.0、com.kiyori 与 Gradle namespace com.ai.assistance.operit。历史路由、组件、枚举、Java 兼容入口、AIDL/JNI、协议不改。MainActivity 只读 |
| R48-02、03 | 原门持有完成提交，系统持有授权，Shell 持有来源。只改读取与展示，不新增权限、后台申请、自动重试、自动跳转或隐式替代。读错不当开启，拒绝不当成功，取消向上传播 |
| R48-04、07 | reader 不依赖 app；Nightmare 的命名空间、原执行器与存储不动，webtoapp:shell 独立，上游和来源锁只读，terminal 仅父仓引用。保留离线输入与许可，缺少忽略的本机文件不计缺陷 |
| R48-06 | 保留 `kiyori_onboarding_preferences_r9`、`completed_version`、`selected_permissions_r2`、`settings_search_history`、`queries_v1`、协议版本、ObjectBox 版本及 UID 备份。损坏历史仅由现有明确清理操作处理 |
| R48-08 至 10 | 不改双语 README、历史资料、翻译资源、签名分发、CI 与生成物。旧图仅合入同路径的相关差量，禁止并行提交同文件。设备核验只用隔离样本与合成词，记录状态、次序与次数，不记录私人搜索词或授权细节 |

## 7. 防退化制度与自动化守卫设计

- **选择与完成。** 用相同的相机选择和三帧模拟状态分别走活实例与重建，比较最终已选集、键存在性、启动门调用次数。把初读写回去掉、把空值改为缺键、把页面直接完成放回去，三种负例都须失败。`apps/android/src/test/java/com/kiyori/app/startup/KiyoriMainStartupGateCoordinatorTest.kt:9-84` 的目的地断言继续保留。
- **读数与命中。** 两个可控挂起点按 A 先读、B 先交、A 后到的顺序驱动，不依赖睡眠。断言旧代不能改任一字段、错误或刷新标志，回调型操作仍锁住。对通知的开、关、读错三种状态与三个锚点交叉核实际可见组键，禁止把条目存在或 `Screen` 非空等同于可见。
- **订阅与来源。** 模拟流首次报错、先有值再失败、失败时既有写入结束、重新订阅成功四段。观测重试可用性、写入次数、活动订阅数。搜索键守卫只允许退栈后释放，详情、浏览器暂挂与语言重开分别判定。`apps/android/src/test/java/com/kiyori/data/preferences/SettingsSearchHistoryStoreTest.kt:23-78` 继续核 50 条、事务、重开和损坏原件保护。

## 8. 后续实测与 `verification_pending` 清单

各行均未执行。前提为获准开发后在产品根使用匹配的 Android 工具链、JDK、SDK 与本机必需输入，先实现第 5 章对应拟建用例。命令仅作后续建议。现场部分另需已获授权的隔离测试设备与同一候选包，单测通过不替代实际返回、滚动和键盘观察。

| 编号 | 状态 | 关联与前提、建议命令 | 样本与通过标准 | 失败标准 |
| --- | --- | --- | --- | --- |
| V93-01 | verification_pending | F93-01 / 93-C，拟建选择夹具。`./gradlew.bat :app:testDebugUnitTest --tests "*OnboardingChoiceRecoveryTest" --tests "*KiyoriOnboardingContractTest" --tests "*KiyoriOnboardingPermissionsTest"` | API 32、33、34，缺键、空键、相机选中。授权后重建，再撤销重建与存活刷新结果相同。拒绝保留明确选择，空键不回填，未点击不请求 | 过滤项复现、重看改键、自动续队列或首步非欢迎 |
| V93-02 | verification_pending | F93-02 / 93-C，补齐现有测试的计数夹具后。`./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriStartupExperienceSurfaceTest" --tests "*KiyoriMainStartupGateCoordinatorTest"` | 未同意跳至协议、拒绝退出、清空跳过、末轮拒绝后显式完成、重复点按、重看关闭。首启有效完成写一次，拒绝协议、未点击和重看写零次 | 提前进内容、双写、重看改变完成值或协议过期未重确认 |
| V93-03 | verification_pending | F93-03 / 93-A，拟建可控读取器。`./gradlew.bat :app:testDebugUnitTest --tests "*PermissionSnapshotRefreshTest" --tests "*KiyoriOnboardingContractTest"` | 两次读取逆序返回，旧代异常、新代失败与取消，系统设置原路返回。仅最新一对可见，失败标旧、取消传播。回调型动作只用假结果，恢复前台不提前解锁 | 混代、旧操作清除新请求的刷新标志、失败显示新鲜或新增申请 |
| V93-04 | verification_pending | F93-04 / 93-B，拟建通知投影用例及窄屏现场。`./gradlew.bat :app:testDebugUnitTest --tests "*AgentNotificationVisibilityTest" --tests "*KiyoriSettingsSearchTest"` | 3 锚点 × 3 读数，模拟同 Context 恢复与重建。横幅和分组匹配，目标可见，显式返回原详情。应用回复开关关闭时声音行仍按原规则禁用 | 读错等同开启、返回仍显示旧提示、错组、自动更改偏好 |
| V93-05 | verification_pending | F93-05 / 93-D，拟建异常流夹具。`./gradlew.bat :app:testDebugUnitTest --tests "*SettingsHistoryReadStateTest" --tests "*SettingsSearchHistoryStoreTest"` | 四段流及 51 个合成词。读错可重试，无旧标签写入；重订阅仅一份，新鲜值可见。编辑返回不提交，显式提交去重保留 50 条 | 写完成抹掉读错、失去重试、静默覆盖损坏值或查询触发网页记录 |
| V93-06 | verification_pending | F93-06 / W052，拟建保存键判断用例及实体页面核验。`./gradlew.bat :app:testDebugUnitTest --tests "*SettingsSearchEntryStateTest" --tests "*KiyoriSettingsSearchNavigationTest" --tests "*KiyoriSettingsSearchTest"` | 底栏、负一屏、智能体详情。输入未提交词，打开权限或重看再回，保留词、位置且不自动起键盘；真正退出后普通重开为空。显式初始词只消费一次。搜语言并切语重开，新目录按当前配置解析，既有历史原词不改 | 暂挂丢词、退出复现旧词、手动切语后继续显示旧资源映射、返回错来源或结果点击直接改值 |

### 可核验源码摘录

#### F93-01 · selectedPermissionIds 的首次选择来源

`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:206-210`

```kotlin
                        when {
                            startFromBeginning -> emptySet()
                            preferences.hasSelectedPermissionChoice() -> preferences.readSelectedPermissions()
                            else -> kiyoriNotificationAndMediaSelection(initialPermissionSnapshot)
                        },
```

外层第 203 行在构造初值时立即过滤。保留重看、已选择、未选择三种输入的差别，显式空值仍走第二支。

#### F93-01 · refreshPermissions 的 persistSelection

`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:260-264`

```kotlin
        permissionSnapshot = updatedSnapshot
        if (sanitizedSelection != selectedPermissionIds) {
            selectedPermissionIds = sanitizedSelection
            persistSelection(sanitizedSelection)
        }
```

刷新只比较当前内存选集。重建初值已经过滤时，应额外核对本次恢复所读到的显式原值。

#### F93-02 · KiyoriOnboardingScreen 的 completeOnboarding

`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:270-273`

```kotlin
        completionDispatched = true
        // 重看是一段独立阅读会话，不改写初次安装的完成步骤与待授权选择。
        if (!startFromBeginning) preferences.complete()
        onComplete()
```

防双击标志与重看隔离均有效。初次完成会先调用偏好方法再进入宿主回调。

#### F93-02 · KiyoriMainStartupGateCoordinator.completeOnboarding

`apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainStartupGateCoordinator.kt:101-104`

```kotlin
    fun completeOnboarding() {
        dependencies.completeOnboarding()
        onboardingCompleted = true
    }
```

宿主回调在此再次委托原偏好方法，随后更新内存投影。保留这一次调用与既有顺序。

#### F93-03 · accessibilityConnection 触发的快照发布

`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:176-180`

```kotlin
        val (nextSnapshot, nextCapabilities) = withContext(Dispatchers.IO) {
            readKiyoriPermissionSnapshot(appContext) to readActiveCapabilitiesState(appContext)
        }
        snapshot = nextSnapshot
        capabilities = nextCapabilities
```

连接或相关状态变化触发的读取在恢复后直接发布。它与刷新请求的结果应由同一个读取者排序。

#### F93-03 · refreshRequestId 触发的成功发布

`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:193-197`

```kotlin
            snapshot = nextSnapshot
            capabilities = nextCapabilities
            refreshFailed = false
        } catch (cancelled: CancellationException) {
            throw cancelled
```

另一条发布路径还更新错误标志并传播取消。把两份值与提示放在同代提交条件内，保留取消语义。

#### F93-04 · AgentNotificationSettingsScreen 的 systemNotificationsEnabled

`apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt:193-195`

```kotlin
    val systemNotificationsEnabled = remember(context) {
        runCatching { NotificationManagerCompat.from(context).areNotificationsEnabled() }.getOrDefault(true)
    }
```

同一个 Context 在组合留存时继续使用旧值，异常也会得到 true。恢复时重读并区分读取失败，不能据此推进授权操作。

#### F93-04 · NOTIFY_SOUND 与后台分组位置

`apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt:201-205`

```kotlin
            val offset = if (!systemNotificationsEnabled) 1 else 0
            val idx = when (initialAnchor) {
                KiyoriSettingsAnchor.NOTIFY_SOUND -> offset
                KiyoriSettingsAnchor.NOTIFY_KEEP_ALIVE,
                KiyoriSettingsAnchor.NOTIFY_HIDE_RECENT -> offset + 1
```

三个锚点共享横幅偏移。验收需同时比较实际横幅与目标是否在视口内，不能只核对枚举。

#### F93-05 · historyReload 收集结束的异常分支

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:141-145`

```kotlin
        catch (cancelled: CancellationException) { throw cancelled }
        catch (failure: Exception) {
            KiyoriLogger.e("SettingsSearch", "历史读取失败：${failure.javaClass.simpleName}")
            historyError = "搜索历史读取失败，请重试"
        }
```

第 137 行已将就绪标志置真时，后来的读错只修改错误文字。重试入口和读写资格都应反映当前收集已终止。

#### F93-05 · historyError 的重试条件

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:213-216`

```kotlin
                            historyError?.let {
                                Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall)
                                if (!historyReady) TextButton(onClick = { historyReload++ }) { Text("重试") }
                            }
```

同样的读错在第一次读到历史前后会得到不同的重试资格。恢复订阅后才允许继续管理历史。

#### F93-06 · settingsSearchUiState 的 SaveableStateProvider

`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:975-978`

```kotlin
                        KiyoriSettingsRoute.SEARCH ->
                            settingsSearchUiState.SaveableStateProvider(checkNotNull(state.settingsNavigation).sessionId) {
                                KiyoriSettingsSearchPage(
                                    onBack = { onStateChange(state.closeSettingsRoute()) },
```

保存键沿用整段设置会话。只有确认该次搜索结束才释放它，不能因详情短暂覆盖就释放。

#### F93-06 · query 与 entered 的保存

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:77-80`

```kotlin
    var query by rememberSaveable { mutableStateOf("") }
    var entered by rememberSaveable { mutableStateOf(false) }
    val results = remember(entries, query) { searchKiyoriSettings(entries, query) }
    val listState = rememberLazyListState()
```

历史未落盘也能保存本次输入和首次进入标志。分别核对详情返回与退出后重开，显式来源词沿用原消费规则。
