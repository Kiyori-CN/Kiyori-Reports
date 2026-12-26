---
id: "04"
wave: 1
title: "跨进程视觉/转场/任务栈融合补盲（增量深挖）"
category: "构建提速、测试深度加速、多进程启动与 IPC 底座"
scope: ["apps/android/src/main/AndroidManifest.xml", "apps/android/src/main/res", "apps/android/src/main/java/com/kiyori", "apps/android/src/compatibility/java/com/ai/assistance/operit", "apps/android/src/test/java/com/kiyori"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 3
verification_pending_items: 8
---

# 04 跨进程视觉/转场/任务栈融合补盲（增量深挖）

[范围](#scope) · [量化](#map) · [根因](#cause) · [发现](#findings) · [工单](#work) · [边界](#limits) · [守卫](#guards) · [现场](#pending)

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

最先需要保护的是三种交接凭据。编辑页要知道当前文档能向哪次调用返回，全屏播放器要知道哪一窗仍有权结束会话，外观发布者要知道一组输入是否来自同一次已提交设置。三者都可能跨过 Activity 重建。单看进程名、窗口颜色或最后一次广播无法判断交接是否成立。

按双方 AGENTS、产品 `CONTEXT.md:43` 起的所有权表及领域合同静态复核。前置报告库 `10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:5` 采用 68fc7760，记录 RA1–3、NA1–3、WA1–5、XA1–2 共 13 组提案。核对 `work/20261226-blueprint-a-subprocesses/blueprint.md:43`、`work/20261226-blueprint-a-subprocesses/blueprint.md:208`、`work/20261226-blueprint-a-subprocesses/blueprint.md:343`、`work/20261226-blueprint-a-subprocesses/blueprint.md:566` 四阶段及 `work/20261226-blueprint-a-subprocesses/blueprint.md:751` 的真机矩阵。沿用三工具首读、生成独立语言及首窗、工坊入口、资源解析与接收仲裁、玻璃和弹层边界。本篇增量只查主进程发布前、另外两类独立窗口、隔离诊断与救援、外部调用结果和 Android 任务分配，不再立上述工单。原提案不作当前已修复的证明。

从宿主 manifest 逐节点区分导出、进程、主题、任务属性和移除选择器。在下表两棵生产 Kotlin 目录按 `rg --files -g '*.kt'` 取分母，再按模式计非空命中文件和匹配行，人工追到 Intent 工厂、生命周期、组合根、状态投影与单测。资源仅统计宿主 res，不含 assets 模板。证据默认相对 Kiyori，资料库路径另标。没有执行合并、构建、测试、脚本或设备操作。未合并清单不能覆盖依赖和生成源，场景可达性、窗口像素、任务数量和时间均待验。

<a id="map"></a>

## 2. 现状量化画像与热点分布

| 模块或目录 | 分母 | 指标 | 命中文件数 | 命中数 |
| --- | ---: | --- | ---: | ---: |
| `apps/android/src/main/AndroidManifest.xml` | 29 个 activity 节点 | 排除 `live.pw.renderX.LatexView` 的 remove 选择器后 | 1 | 28 个声明 |
| 同一清单 | 28 个声明 | exported 真 / 假 / 未显式写 | 1 | 9 / 18 / 1 |
| 同一清单 | 28 个声明 | singleTop / singleTask / 未写 launchMode | 1 | 5 / 2 / 21 |
| 同一清单 | 28 个声明 | 显式 taskAffinity / excludeFromRecents=true / documentLaunchMode | 1 | 2 / 8 / 0 |
| 同一清单 | 28 个声明 | 显式 Theme.Kiyori / 未写主题 / 透明 / 裁剪专用 | 1 | 13 / 8 / 6 / 1 |
| 同一清单 | 23 个 service 节点 | 显式进程 | 1 | 3 个，分别为 :player、:music_script、:ffmpeg |
| `apps/android/src/main/java/com/kiyori` | 2,419 个 kt | 精确导入 app.theme.KiyoriTheme / 转场模式 / 调用 createReuseSessionIntent | 12 / 4 / 6 | 12 / 6 / 8 行 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit` | 215 个 kt | 同上 | 2 / 1 / 1 | 2 / 1 / 1 行 |
| `apps/android/src/main/java/com/kiyori/feature/player` | 24 个 kt | 调用 rememberKiyoriReducedMotion() 或 performHapticFeedback( | 7 | 14 行 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing` | 7 个 kt | 同上 | 1 | 2 行 |
| `apps/android/src/main/res` | 6 份 themes.xml | windowBackground / windowSplashScreenBackground | 2 / 2 | 2 / 2 行 |

转场模式为 overridePendingTransition、overrideActivityTransition、FLAG_ACTIVITY_NO_ANIMATION 或 ActivityOptions 后接 Animation 的行。7 行分属阅读、工坊、生成和目录选择器，例见 `apps/android/src/main/java/com/kiyori/integration/reading/ReaderLauncher.kt:49`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionDirectoryPickerActivity.kt:28`。本轮核心窗口没有这些显式覆盖，平台仍可能执行开关窗、跨任务或预测返回动画。重用播放器工厂按带点号调用计，排除声明。14 个主题 import 是可触发相同组合逻辑的源码位置，未推定同时存活数。子目录为交叉统计，不能再加到总数。

**入口与任务归属。** 宿主的 9 个显式导出 Activity 全列于下，另列内部对照。清单 `apps/android/src/main/AndroidManifest.xml:115` 给应用默认主题，`apps/android/src/main/AndroidManifest.xml:225` 是上表排除项。只有拍照悬窗与权限页显式使用独立 affinity，见 `apps/android/src/main/AndroidManifest.xml:183` 和 `apps/android/src/main/AndroidManifest.xml:187`。核心四条路径均未指定独立 affinity 或文档模式。

| 入口和清单位置 | 启动、窗口与返回 | 任务判断边界 |
| --- | --- | --- |
| Main，`apps/android/src/main/AndroidManifest.xml:374` | singleTask，MAIN、四组 VIEW（文件、MIME、网页、OAuth）、两组 SEND 和 SEND_MULTIPLE。热入 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:215` 的 onNewIntent | 既有主栈顶层可能被移除。图片分享还可选择 AI 路径，不能把所有 SEND 接到编辑器 |
| ImageEditor，`apps/android/src/main/AndroidManifest.xml:137` | singleTop，image/* EDIT、SEND、SEND_MULTIPLE。内部图库独立非导出声明 `apps/android/src/main/AndroidManifest.xml:161`，工厂 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:163` | 栈顶复用和跨任务新建均需测。按调用方 task 和 result 链验收，不强设 NEW_TASK |
| Player，`apps/android/src/main/AndroidManifest.xml:360` | singleTop、无过滤器。显式旧 VIEW 在 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:173` 转 Main 后退出，复用会话走另一分支 | `apps/android/src/main/AndroidManifest.xml:369` 小窗服务在默认进程，`apps/android/src/main/AndroidManifest.xml:515` 仅非导出运行时服务在 :player。overlay 不自建 Activity 卡片 |
| DataRecovery，`apps/android/src/main/AndroidManifest.xml:526` | :repair，保留 com.ai.assistance.operit.action.OPEN_DATA_RECOVERY。相同进程可由 `apps/android/src/main/AndroidManifest.xml:337` 的 DocumentsProvider 先起 | 默认启动模式，外部调用者的 flags 决定入栈。Provider 本身没有界面 |
| ReaderHostTtsSettings，`apps/android/src/main/AndroidManifest.xml:320` | 无过滤器，显式入口。宿主 `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostTtsSettingsActivity.kt:42` 区分设置和中继，内部 Back 后 finish | 主进程宿主窗，不改阅读库 |
| Assist，`apps/android/src/main/AndroidManifest.xml:450` | 透明、noHistory、排除最近任务。 `apps/android/src/compatibility/java/com/ai/assistance/operit/services/assistant/AssistantEntryActivity.kt:20` 与 onNewIntent 转 FloatingChatService 并 finish | 验证跳板退出，不能将此透明主题套给故障页 |
| Widget，`apps/android/src/main/AndroidManifest.xml:670` | 排除最近任务。 `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:60` 先设取消，成功时交回结果并结束 | 保持桌面配置的结果链 |
| 两个 Tasker 配置，`apps/android/src/main/AndroidManifest.xml:538`、`apps/android/src/main/AndroidManifest.xml:692` | `apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/tasker/AIAgentTasker.kt:105` 直接 finishForTasker，`apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/tasker/WorkflowTaskerActivity.kt:35` 委托 helper | 继承应用主题，保留外部配置回程，不改第三方 helper |
| 对照 CrashReport，`apps/android/src/main/AndroidManifest.xml:468` | 非导出 :crash，报告类型决定启动 flags 与回程 | 不因独立进程推断独立卡片 |

**三个集中点。** 9 个播放器工厂调用中，7 个附近显式 NEW_TASK，分布在 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryActions.kt:116`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerListeningNavigation.kt:26`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:693`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPlayerSupport.kt:157`、同文件 197、243 和 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:1065`。另两个为 `apps/android/src/main/java/com/kiyori/feature/files/FileManagerContentHost.kt:160` 与 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:252` 直接启动。其次是 `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:61` 的一项全局配置与六项独立状态栏、字体流。第三处是 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:160` 的两类故障共用 NEW_TASK，但只对 APP_FATAL 加 CLEAR_TASK。

<a id="cause"></a>

## 3. 制度性与根因诊断

1. **入口去重和结果续接分属两段。** `docs/doc-src/contracts/image_processing.md:21` 同时要求一次性消费和重建恢复。已消费只说明不能再导入。当前文档属于哪一次调用、冲突是否已经取消、是否还允许交回结果，都需要当前 VM 给出独立依据。
2. **会话有租约，窗口回调缺少对称的身份校验。** `docs/doc-src/dev-core/PLAYER_ARCHITECTURE.md:30`、`docs/doc-src/dev-core/PLAYER_ARCHITECTURE.md:92` 把内核和窗口分开。原生解绑、挂载已有身份；发出 Intent、窗口承接及 onDestroy 还没有同等强度的闭环。任务复用、后台启动和内容出帧分别由不同层决定。
3. **配置 owner 唯一，发送时机却随视图实例变化。** 宿主设置先提交，随后每个组合根按自己看到的输入调度 IO。锁保证写入互斥，但无法把过期输入变成新鲜事实。独立 ComposeView 也不会自动获取 Main 的 CompositionLocal。只验消费者 revision 递增会漏掉上游把旧值重新编号的情况。
4. **系统窗口与应用窗口没有同一时钟。** 资源限定符先于 DataStore、Intent 内容和 Surface。需分别记录系统启动窗、首个应用帧、可交互帧、视频首帧与回程任务。仅检查最终截图会漏掉中间状态，仅检查 XML 也无法断定闪烁。

<a id="findings"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F04-01 | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:42`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:388`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:842` | 进程重建时已消费的 EDIT 可恢复文档却失去向调用方返回的入口 | 请求去重与活动文档关联脱节 | 中 | 需兼容设计，授权与结果 |
| F04-02 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:156`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:3260` | 旧全屏窗 finishing 后可按当前展示态关闭后继全屏会话 | 窗口生命周期无代际 | 高 | 需兼容设计，稳定 Activity 与租约 |
| F04-03 | P1 | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:64`、`apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:278`、`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:351` | 多窗口热切或编辑页冷入时，尚未齐备或过时的设置可能获得更高发布序号 | 发布前缺少统一输入与新鲜度校验 | 高 | 需兼容设计，外观协议 |
| F04-04 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:86`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:248`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerControls.kt:662` | 独立全屏根缺少宿主禁用触感和减弱动效投影，两个播放根也无宿主字体来源 | 误将组合继承视为进程共享 | 中 | 需兼容设计，保留暗色和沉浸 |
| F04-05 | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:49`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:80`、`apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:19` | 两个隔离进程先以浅色组合，随后独立读宿主偏好。已有进程的语言与外观更新缺少一致性证明 | 救援窗口取值边界不清 | 中 | 需兼容设计，诊断可独立工作 |
| F04-06 | P2 | `apps/android/src/main/AndroidManifest.xml:365`、`apps/android/src/main/res/values/themes.xml:12`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerScreen.kt:192` | 日间启动窗为白而全屏画布黑。小窗恢复与旧 VIEW 转发共用同一 Activity，改变启动色影响两者 | 启动主题复用与转场验收缺口 | 低 | 否，保持原任务行为 |
| F04-07 | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:86`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportViewModel.kt:118`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:249` | 报告交接完成和播放器真正恢复是两个结果，跨任务返回若只看报告已解决会误判 | 缺少任务与业务双重验收 | 中 | 需兼容设计，恢复语义与报告历史 |

**F04-01 · 从最近任务重建编辑页。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:74` 保存请求，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:124` 恢复 requestId、模式、URI 和当时可写性。 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:185` 以 ID 触发 handleExternalRequest。新 VM 在 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:231` 恢复 consumedRequestIds，在 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:309` 异步加载草稿，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:331` 保存的键没有活动外部请求关联。已消费 ID 在 388 行直接返回，初始 externalRequest 为 null（160 行），没有走到 446 行赋值。 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:152` 的外部返回判定、841–857 行的交回副本和写回入口都依赖该字段。反例是仅旋转而 VM 存活，此时原关联仍可能在。取消冲突也在 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:429` 写入已消费集合，不能无条件把最后一个 Bundle 当作活动请求。重建不能二次导入，更不能按历史布尔值自动写回。

**F04-02 · 浮窗恢复和旧窗销毁交错。** `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:251` 调 requestFullscreenFromFloating，`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1311` 核对当前 presentation 和租约。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt:223` 去重并等待 nativeDetachCompleted，`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt:325` 在完成解绑后申请拉起。 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:693` 以应用上下文 NEW_TASK 启动，返回即确认 launchId，异常则关闭并提示。此确认只覆盖派发。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:244` 的 Intent 只传两个布尔值，`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:168` 按当下 hasMedia 和 presentation 设 hostsFullscreen。若 A 窗进入 finish 后，B 已通过其他入口接管全屏，A 的 onDestroy 仍可结束倍速并通知无身份参数的 onFullscreenActivityDestroyed。后者排除旋转、未结束、向浮窗交接及 CLOSING 后，在全屏状态执行 close。相似的 onStop 只看当前 FULLSCREEN_ACTIVE。现有保护包括 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:57` 的授权 requestId 和 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:153` 的进入代际，不能证明旧窗拥有新会话。需要调度交错验证，尚不能断言设备上已丢播放或出现重复卡片。

**F04-03 · 旧输入可被重新盖上新序号。** `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:67` 至 79 行分别赋状态栏、字体启用、类型、名称、路径、缩放初值，`apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:206` 按 context、configuration 记住语言。仅 appliedConfig 非空即允许构造 pendingSnapshot。包和字体指纹分两次异步计算（121、142 行），自定义字体文件的 key 只含激活状态和路径，不能据此证明同路径换内容会立即刷新。 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:60` 与 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:586` 分别挂 app 主题。设窗口甲已产生旧输入 A 但 IO 尚未入锁，乙先发布 B，甲随后执行 publish(A)。`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:341` 只用内容相等去重，差异时取 maxOf(传入修订, sequence+1)，因此旧 A 也可获高序号。不同组合的 effect 不互相取消。同一组合有取消机制，调度交错待测。

反证与恢复边界在 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:323`、`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:362`、`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:385`。磁盘保存序号与哈希，不能恢复完整字段。内容相同不广播，applyTo 直接读取内存。 `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationAppearance.kt:44` 装入代理后优先走代理，未安装时才使用原 Bundle。直接消费者有 `apps/android/src/main/java/com/kiyori/integration/reading/ReaderLauncher.kt:44`、`apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt:21` 和 `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppLauncher.kt:14`。冷进程若先 applyTo、后完成与磁盘同哈希的首次发布，可能先带默认值且收不到纠正广播。已有包内广播、已应用配置与预览分离，不应取消去重或把预览写入协议。此处只处理宿主发出之前的时序，接收端同修订准入仍归施工图 A。

**F04-04 · 全屏和小窗都是独立组合。** `apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:11` 取当前 Local 和 MaterialTheme。 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt:481` 的 Local 缺省 null。实际调用 `apps/android/src/main/java/com/kiyori/feature/player/PlayerChrome.kt:230` → LegacySeekBar，命中里程碑时 `apps/android/src/main/java/com/kiyori/feature/player/PlayerControls.kt:719` 将缺失配置按允许处理，调用系统反馈。 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriMotion.kt:189` 仍有系统减弱判断，但不能代替应用内选项。独立窗没有经过 `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:288` 的反馈和动效提供者。小窗 `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:82` 与 `apps/android/src/main/java/com/kiyori/feature/player/PlayerOverlayTheme.kt:17` 特意保留暗色，不能据此认定配色错误，也未推定小窗触发同一震动。小窗语言另有直接反例，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:299` 配置变化更新密度和位置，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:311` 通知正文与动作固定中文，不会随语言资源变化。系统关闭震动仍可能阻止物理震动，验收应检查反馈调用。

**F04-05 至 F04-07 的判定边界。** `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:29` 采用 preferencesDataStore，UtilityTheme 分收两条流，仅以基础颜色、固定字号体系和形状绘制。 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811` 在 attach 时读取语言，`apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt:121` 读取异常已有 AUTO 路径，`apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt:171` 区分 Android 13+ 与旧版。不能从单进程缓存推出 :repair 已热起后即时更新，也无证据说明发生数据损坏。Crash 在 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:50`按亮度处理系统栏，Repair 在 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:76`未见同一逻辑。启动资源 `apps/android/src/main/res/values/colors.xml:3` 是 #FFFFFFFF，`apps/android/src/main/res/values-night/colors.xml:3` 是 #FF121212；`apps/android/src/main/res/values-night/themes.xml:16` 与日间均设置系统 splash，持续时间 0 针对图标动画。视频黑底和 `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:84` 是设计要求，闪白持续时间未知。

崩溃分支另有明确保护。 `apps/android/src/main/java/com/kiyori/platform/util/GlobalExceptionHandler.kt:22` 只为 APP_FATAL 直接启动，主应用重启用 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:92` 的 makeRestartActivityTask。 `apps/android/src/main/java/com/kiyori/platform/util/crash/PlayerCrashCoordinator.kt:124` 检查当前 Activity 和重复 reportId 后才开播放故障页，返回用 finish，重启用 CLEAR_TOP 加 SINGLE_TOP 携 generation 回 Main。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportViewModel.kt:116` 先 handoff，后不可取消地 markResolved，抛异常会跳过后者。Main 的 restartAfterCrash 返回 null 时已有明确提示（254–256 行）。因此“已交接、未恢复”可能合法，不能更改历史报告含义，也不能仅凭 NEW_TASK 推断清空所有栈。

<a id="work"></a>

## 5. 分阶段打磨与重构方案

以下均为后续建议。工单按**写文件**互斥，引用其他文件仅作依赖。标注新建的路径尚未存在。稳定组件保留包、类、签名和 Intent 兼容入口，只接线至原 owner。先完成证据用例，再决定需要改动的最小范围。

### Phase 1（低风险快赢）

- **04-A，F04-07，先冻结回程语义。** 仅新建 `apps/android/src/test/java/com/kiyori/app/CrashTaskContractTest.kt`。按类型列 createIntent 的 flags 和重启 action，用测试替身记录 handoff 抛出、正常返回和 Main 拒绝过时代际三种结果。后两种分别检查交接和恢复，禁止将重启成功作为报告已解决的唯一解释。交接主栈的设备检查见 V04-06。
- **04-B，F04-01，恢复文档和结果关联。** 仅写 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt` 及 `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorDeepRegressionTest.kt`。VM 增加内部 `restoreExternalBinding(request, documentId)`，SavedStateHandle 保存活动请求与已确认文档的轻量关联。Activity 仅传恢复信封，保留当前已接受请求和待仲裁请求的区别。VM 在草稿成功且两端身份匹配时只重绑，不触发导入。取消、加图层、导入未完成、历史键缺失均不能冒充已确认来源。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:184` 可沿用输入的 ID，匹配还须绑定本地会话、已接受模式和对应文档，单凭输入 ID 不能授权；无法确认时明确说明状态。用户选择写回时重新核对当前授权。预期恢复副本回传并保持导入次数不增。

### Phase 2（核心治本）

- **04-C，F04-02，给真实全屏宿主发租约。** 仅写 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt`、`apps/android/src/test/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicyTest.kt`。PlayerSession 增加内部 `claimFullscreenHost(requestId, launchId?): HostLease?`，携本地唯一窗口代际。保留直接启动与旧 VIEW 路由，原厂函数从当前会话取可用身份。区分派发、onCreate/onNewIntent 认领、Surface ACK，复用顶窗时刷新认领。onStop、结束倍速、finish 回执和 onDestroy 都核对当前租约，旧窗只能释放自己资源。维持旋转和原生解绑顺序，失败沿用明确错误，禁止自动再拉起。为 04-D 在 PlayerActivity 预留唯一包裹调用，先合并 D 的提供者再合并 C 接线。
- **04-D，F04-03、F04-04，拆开发送职责和展示职责。** 仅写 `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt`、`apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt`、`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt`、`apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationAppearance.kt`、`apps/android/src/main/java/com/kiyori/integration/reading/ReaderLauncher.kt`、`apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt`、`apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppLauncher.kt`、`apps/android/src/test/java/com/kiyori/design/theme/KiyoriGlobalAppearanceEngineTest.kt`。从一份 DataStore Preferences 发射投影 `appliedAppearanceInputs`，复用现有全局配置映射，纳入已提交语言、栏状态和五项字体字段。由现有发布者按主进程共享单个订阅，首个所需宿主接入即启用，最后一个解绑后停止，保持可重读；独立窗口不再各自发布。IO 开始前分配输入代际，包或字体结果按相同代际归并，入锁复核，旧成功和旧失败都不得发布。保留现有修订、字段、预览隔离和去重。初次尚未就绪时把启动交接与就绪状态配对，在实际启动调用处挂起等待且不阻塞主线程，重新核对目标生命周期和已捕获的启动参数，保留同步 Intent 工厂的现有契约，失败可见且不伪造默认快照。另提供无发送、无系统栏写入的 `ProvidePlayerAppearance(content)`，只消费已确认的外观、Typography、反馈与动效，未确认触感不主动发出。预期同一提交最多一次有效发布。与 A 的 XA1 按发送端和接收端串行评审共享协议文件。
- **04-E，F04-04，小窗接入。** 仅写 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt`、新建 `apps/android/src/main/res/values/player_overlay_status.xml` 和 `apps/android/src/main/res/values-en/player_overlay_status.xml`。复用 D 的只读提供者，保留 PlayerCompactTheme 黑底、缩放、lease 和原通知 ID。通知及动作改用已有语言体系的资源，按已确认语言变化更新正在展示的通知。退出按窗口生命周期注销。其他受支持语言的译文随既有语言专项评审，不能宣称全语种完成。无需重建服务或重开视频。

### Phase 3（长尾清债）

- **04-F，F04-05，隔离诊断首帧。** 仅写 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt` 及新建 `apps/android/src/main/java/com/kiyori/ui/common/RecoveryWindowAppearance.kt`。先核对两进程可合法获取的现有已确认配置；在进程独立可用的约束下定义只读 `RecoveryWindowAppearance`，由同一取值控制首帧背景和系统栏，明确处理中、配置有效与读取失败三种状态。首窗沿用已选资源极性，禁止把临时浅色标为正式结果。不在故障路径打开自定义字体包，不写宿主偏好，不引入依赖主进程存活的同步 IPC。若无可靠跨进程热更凭据，只验收已确认的生命周期刷新，保留实时更新待验。原 UtilityTheme 还有其他调用者，避免全局修改。
- **04-G，F04-06，设备证实后再收窄资源。** 仅写 `apps/android/src/main/AndroidManifest.xml` 和新建 `apps/android/src/main/res/values/player_window.xml`、`apps/android/src/main/res/values-v31/player_window.xml`。若 V04-05 证明系统白底帧对播放产生可见影响，给 PlayerActivity 派生 Theme.Kiyori 的暗画布启动主题，分别核对 windowBackground、系统栏图标与 API 31+ splash 背景。旧 VIEW 跳板、手势返回或强制浅色出现新增暗闪则撤回。保持平台转场，避免全局设空动画、修改 affinity 或隐藏最近任务来掩盖问题。

<a id="limits"></a>

## 6. 兼容性、风险与红线核对表

| 核对项 | 白名单及约束 | 回滚与异常处理 |
| --- | --- | --- |
| 版本、原生栈与身份 | 保持 0.1.0 / 1、com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、Kotlin/Compose 与现有 Rust/JNI | 不改应用 ID、签名、版本或工具链 |
| 唯一 owner | PlayerSession 与 Surface lease、PlayerFloatingService、CrashReportStore、ImageEditorViewModel / ImageDraftStore、UserPreferencesManager 分别保持事实所有权 | B 异常撤回关联读取和保存，旧键可忽略，禁止删除草稿、清库或重新发送结果 |
| 稳定入口与协议 | 保护 `apps/android/src/compatibility/java`、`apps/android/src/compatibility/aidl`、JNI、原生协议、历史路由、.operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION。保留导出边界、旧 VIEW、EDIT、Tasker、AI 分享与 OPEN_DATA_RECOVERY | C 须整体撤回认领和回调检查，保留旧 extras。A 不改 markResolved 或异常处理 |
| 跨进程与持久化 | :player 不持窗，:crash 和 :repair 需独立可用。:reader 不反依赖 :app，:nightmare 保留 MainActivity、HarnessViewModel、执行器与命名空间，:webtoapp:shell 完全独立。序号文件、偏好、数据库格式不迁移 | 先撤 E 和 C 接线，再撤 D。F 遇诊断不可见、恢复重入或写偏好则整单撤回。G 单独恢复 manifest 主题 |
| 受保护资料与依赖 | 不动 ObjectBox 版本和 UID 备份、Office / Ubuntu / FFmpeg / ONNX / Mihomo、本地 office-runtime-arm64、local.properties、work 恢复证据、libraries/terminal gitlink | 缺少忽略输入或子模块内容不记缺陷，不安装、不联网、不清理 |
| 文档、隐私与授权 | 不改根双语 README，未来若需变更须履行五项说明和双语核对。保留 TODO/history、许可、既有待验项。仅测试素材，设备证据只保留匿名代际和任务关系 | 不保存原 URI、报告正文、媒体名或完整 dumpsys。无权限或恢复失败时保留显式失败，不静默直连或降级 |

<a id="guards"></a>

## 7. 防退化制度与自动化守卫设计

- **外观发送守卫（D、E）。** 复用 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:311` 的 broadcastSinkForTest 和 415 行的持久状态夹具，在 `apps/android/src/test/java/com/kiyori/design/theme/KiyoriGlobalAppearanceEngineTest.kt:214` 的接收修订断言之外，加双窗口乱序、A→B→A、同路径字体变更、语言切换与旧 IO 异常。分别检查发送次数、字段来自同一输入、首个 Intent 与已确认内容一致。哈希相同时允许零广播，要求实际启动交接正确。独立播放根断言设置禁用后跨越章节里程碑时反馈调用为零。
- **任务与窗口守卫（A、C、F、G）。** 复用 `apps/android/src/test/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicyTest.kt:102` 和 124 行的旧请求、重复请求夹具，新增 A 退场、B 认领、A 销毁以及同媒体重新认领。对每一步断言当前唯一 owner、解绑完成后才能拉起、旧窗不得暂停或关闭 B。后续 CI 解析合并清单，按规范化组件名匹配进程、导出、主题父链、launchMode、affinity 和 Recents 属性；工具删除选择器不进入期望集。差异需附返回路径矩阵，禁止用固定 APK Activity 总数阻断依赖更新。
- **结果链守卫（B）。** 用同一个保存状态构造全新 VM，覆盖完成导入、取消冲突、作为图层、草稿未落盘、撤销写权限、旧 Bundle 和第二个 onNewIntent。分别计导入、文档匹配、可返回模式、结果交付和写打开次数。取消、未确认与失权场景写打开必须为零。不要用同一实例旋转代替进程重建。
- **设备门禁。** 同 API、系统明暗、导航模式、语言和授权条件下对照。分别标记启动窗、首个应用帧、首个可交互帧、Surface 呈现和返回后 resumed 目标。记录来源、taskId 关系、根组件、栈顶和 Recents 可见性。若系统允许来源新建任务，按该来源的预期比较，不能要求全场景只有一张卡。未知结果继续待验。

<a id="pending"></a>

## 8. 后续实测与 `verification_pending` 清单

以下 8 项均未执行。命令供以后获准且输入完整的开发和测试环境使用。使用隔离测试机、可弃样本与脱敏记录，主包冷启后按真实 UI 进入非导出页，禁止用 shell 直接启动内部组件。抓取任务和窗口信息时仅在本机核对必要字段。

| 验证单元 | 状态 | 建议命令与步骤 | 验收判据 |
| --- | --- | --- | --- |
| V04-01 | verification_pending | `./gradlew.bat :app:processDebugMainManifest --no-daemon --console=plain`，再串行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，用 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk` 对照合并结果 | 9 个已列导出入口逐一核对，依赖新增项另列。播放器两个窗口均留主进程，服务进程、导出与 affinity 无意外变化 |
| V04-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageEditorDeepRegressionTest" --no-daemon`，外部测试调用方发起 EDIT 后退后台，`adb shell am kill com.kiyori`，确认进程已更替再经 Recents 恢复 | 仅当进程真的更替才计样。副本返回一次，取消与失权写入零，冲突和内部图库不覆写原调用者；SEND、多图分享列表与 Main 附件路径分别核对 |
| V04-03 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*PlayerSurfaceLeasePolicyTest" --no-daemon`，桌面小窗恢复、快速换片、旋转、权限往返后用 `adb shell dumpsys activity activities` 核对 | 新宿主只认领一次，旧回调不影响新会话，派发与窗口承接可区分。Surface 同时有效 owner 不超过一个，窗口移除后没有孤立播放 |
| V04-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriGlobalAppearanceEngineTest" --no-daemon`，以发送夹具冻结甲窗口 IO，先提交乙，再释放甲。另模拟哈希相同的冷启先交接 | 旧输入不得获更高序号，未完成输入不外发。包、字体、语言、触感同源；同哈希时首个目标也收到完整内容，预览外发零 |
| V04-05 | verification_pending | `adb shell dumpsys window windows` 结合测试机系统录屏，API 30、31、34+ 下冷开、热开、旧 VIEW、桌面小窗恢复，交叉系统明暗和应用强制极性、三键和手势 | 单列系统帧与应用帧。确认白底来源后才实施 G，变更后不新增反色跳帧、双重开闭动画或系统栏残留。取消预测返回保持原窗 |
| V04-06 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*CrashTaskContractTest" --no-daemon`（A 实施后）。授权测试夹具分别触发两类报告，用 `adb shell dumpsys activity recents` 和 `adb shell dumpsys activity activities` 对照 | APP_FATAL 保留既定重启语义。播放器故障 Back、恢复成功、过时代际、派发异常分列；派发异常未解决，主进程拒绝有可见反馈，外部来源任务无误清 |
| V04-07 | verification_pending | `adb shell am start -W -a com.ai.assistance.operit.action.OPEN_DATA_RECOVERY -p com.kiyori`；另经系统文件选择器预热 Provider 后由实际外部 Activity 打开。API 32 与 33+ 切语言和主题，只查看，不执行恢复 | 分列冷、热进程。诊断和救援界面可操作，栏图标可辨；配置缺失不阻断报告，不写主偏好。按发起方式验证返回及卡片归属 |
| V04-08 | verification_pending | `adb shell dumpsys activity services com.kiyori` 和 `adb shell dumpsys activity recents`，对照播放中换字体、禁触感、减弱动效、语言切换，再走 TTS、Assist、Widget 和两项 Tasker 配置 | 暗色画布保留，已确认字体生效，禁触感后反馈调用零，服务通知与已支持语言一致；辅助跳板无残卡，配置返回调用者，服务未因换肤重复创建 |

### 可核验源码摘录

#### F04-01 · ImageEditorViewModel.handleExternalRequest

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:387-389`

```kotlin
    fun handleExternalRequest(request: ExternalEditorRequest) {
        if (request.requestId in consumedRequestIds) return
        val st = state.value
```

已消费请求先返回。重建时要分开验收去重与活动文档关联，不能把冲突取消过的请求恢复为可写。

#### F04-01 · ImageEditorScreen 的 allowReturnCopy 与 allowCallerOutput

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:841-843`

```kotlin
        val extReq = state.externalRequest
        val allowReturnCopy = extReq?.mode == ExternalEntryMode.ACTION_EDIT && onDeliverExternalResult != null
        val allowCallerOutput = extReq?.mode == ExternalEntryMode.ACTION_EDIT && extReq.callerOutputUri != null && extReq.callerOutputWritable && onDeliverExternalResult != null
```

两种交回入口都读取当前 externalRequest。仅有草稿内容和消费记录不足以满足这两个条件。

#### F04-02 · PlayerActivity.onDestroy

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:157-162`

```kotlin
        if (hostsFullscreen) {
        playerSession.endLongPressSpeedBoost()
        playerSession.onFullscreenActivityDestroyed(
            changingConfigurations = isChangingConfigurations,
            finishing = isFinishing,
        )
```

窗口以本地 hostsFullscreen 判定是否通知会话。这里传入的是两个生命周期标志，需核实旧窗回调到达时哪一窗仍拥有全屏。

#### F04-02 · PlayerSession.onFullscreenActivityDestroyed

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:3272-3275`

```kotlin
                snapshot.surfaceLease.phase == PlayerSurfaceTransferPhase.CLOSING
        if (!expectedTransfer && snapshot.presentation == PlayerPresentation.FULLSCREEN_PLAYER) {
            close()
        }
```

关闭取决于调用时的展示态和交接阶段。前面已排除配置变更及非 finishing，本项只验后继窗口已接管时的旧回调。

#### F04-03 · KiyoriTheme 的 pendingSnapshot

`apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:278-283`

```kotlin
    LaunchedEffect(context, pendingSnapshot) {
        val snapshot = pendingSnapshot ?: return@LaunchedEffect
        withContext(Dispatchers.IO) {
            KiyoriCrossProcessAppearance.publish(
                context = context,
                snapshot = snapshot,
```

各组合根单独捕获快照后切换到 IO。需在两个窗口分别持有不同时点的输入时核对发布顺序。

#### F04-03 · KiyoriCrossProcessAppearance.publish

`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:351-355`

```kotlin
            val nextRevision = maxOf(snapshot.revision, sequence.get() + 1L)
            sequence.set(nextRevision)
            lastContentFingerprint = incomingFingerprint
            val stamped = snapshot.copy(revision = nextRevision)
            latestSnapshot = stamped
```

同指纹分支已在上方返回。这里保证不同内容按入锁顺序编号，仅核序号递增无法证明输入更新。

#### F04-04 · PlayerActivity 的 KiyoriBrowserTheme

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:85-88`

```kotlin
        setContent {
            KiyoriBrowserTheme {
                PlayerScreen(
                    session = playerSession,
```

独立全屏组合从浏览器主题进入。需在该窗口核对宿主反馈、字体与动效投影，保留播放暗色策略。

#### F04-04 · LegacySeekBar 的 hapticsEnabled

`apps/android/src/main/java/com/kiyori/feature/player/PlayerControls.kt:661-663`

```kotlin
    val haptic = LocalHapticFeedback.current
    val hapticsEnabled by rememberUpdatedState(LocalKiyoriResolvedAppearance.current?.config?.hapticsEnabled != false)
    val latestChapters by rememberUpdatedState(chapters)
```

缺失外观时此条件仍为真。拖过里程碑应记录是否调用反馈，实际振动还受系统设置影响。

#### F04-05 · KiyoriUtilityTheme 的初始模式

`apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:18-21`

```kotlin
    val preferencesManager = remember(context) { UserPreferencesManager.getInstance(context) }
    val useSystemTheme by preferencesManager.useSystemTheme.collectAsState(initial = false)
    val themeMode by
        preferencesManager.themeMode.collectAsState(initial = UserPreferencesManager.THEME_MODE_LIGHT)
```

崩溃和恢复窗口复用的两个流各有初值。需分别观察首次组合和偏好到达后的状态，不能从初值推定用户已看到浅色帧。

#### F04-06 · KiyoriThemeBase 的 android:windowBackground

`apps/android/src/main/res/values/themes.xml:11-13`

```xml
        <item name="android:colorBackground">@color/kiyori_background</item>
        <item name="android:windowBackground">@color/kiyori_background</item>
        <item name="android:statusBarColor">@color/kiyori_background</item>
```

窗口背景引用日间资源，颜色值见 `apps/android/src/main/res/values/colors.xml:3-3`。系统是否显示此窗取决于启动路径。

#### F04-06 · PlayerScreen 的全屏画布

`apps/android/src/main/java/com/kiyori/feature/player/PlayerScreen.kt:192-195`

```kotlin
    Box(modifier = Modifier.fillMaxSize().background(Color.Black)) {
        AndroidView(
            factory = { viewContext ->
                createPlayerSurfaceView(
```

应用开始绘制时画布为黑色。需分开观察浮窗恢复与旧 VIEW 转发，不从色差推算闪白持续时间。

#### F04-07 · CrashReportViewModel.recover

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportViewModel.kt:118-123`

```kotlin
            handoff()
            // CLEAR_TASK or finish() can destroy the report Activity after a successful handoff.
            // A rejected launch must leave the report unresolved so the user can retry.
            withContext(NonCancellable + Dispatchers.IO) {
                try {
                    reportId?.let { CrashReportStore.markResolved(context, it) }
```

交接正常返回后才进入不可取消的已解决记录步骤。验收需保留交接抛错时可重试的既有语义。

#### F04-07 · MainActivity 的 RestartPlayer 分支

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:254-257`

```kotlin
                    if (presentation == null) {
                        Toast.makeText(this, R.string.crash_report_player_unavailable, Toast.LENGTH_LONG).show()
                    }
                    presentation != null
```

播放恢复没有返回展示态时主窗口会提示并返回失败。报告交接结果与播放恢复结果须分别核对。
