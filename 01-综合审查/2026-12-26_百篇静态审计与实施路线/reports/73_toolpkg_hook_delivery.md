---
id: "73"
wave: 13
title: "扩展钩子次序、预算与界面回执"
category: "扩展生态和工作台协作"
scope: ["apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/", "apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/", "apps/android/src/main/java/com/kiyori/runtime/chat/", "apps/android/src/main/java/com/kiyori/runtime/api/chat/", "apps/android/src/main/java/com/kiyori/runtime/tools/javascript/", "apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt", "apps/android/src/main/java/com/kiyori/feature/chat/", "apps/android/src/main/java/com/kiyori/feature/floating/", "apps/android/src/main/java/com/kiyori/ui/common/composedsl/", "apps/android/src/main/java/com/kiyori/platform/services/core/", "apps/android/src/compatibility/java/com/ai/assistance/operit/", "apps/android/src/test/java/com/kiyori/", "extensions/", "docs/doc-src/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20260919-operit-compare", "20261226-wave0-deadcode-arch-docs"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 2
verification_pending_items: 10
---

# 73 扩展钩子次序、预算与界面回执

先验普通发送和排队发送的最终正文。ToolPkg 内层已经改写文本，交给外层时却返回 ALLOW，外层只在 REPLACE 分支采纳新文本。其次检查提交异常、接管回复的片段交付和弹窗保存。三处都有现成守卫，缺口分别在进入守卫前、跨线程排队时和完成回调的含义上。

[热点](#2-现状量化画像与热点分布) · [证据链](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [分工](#5-分阶段打磨与重构方案) · [源码摘录](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

基于两库 main 与页首 HEAD。产品工作树干净，报告库可见未跟踪的本次交接目录。只读静态核查，未执行构建、脚本、测试、安装或联网。起点是宿主已有的钩子快照，终点是调用者接受的文本、通知、流片段、动作或失败。第 72 题负责注册集合、启停和监听者初始快照，本文只追注册后的排队、执行及返回。

- 以 `git ls-files 'apps/android/src/main/**/*.kt'` 和 `git grep -c 'runToolPkgMainHook(' HEAD -- 'apps/android/src/main/**/*.kt'` 定位显式命中。逐处区分声明、转发与业务调用，再从事件源检查调用上下文、异常、超时、归还。对 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/` 全目录比对预算创建、剩余量、派发及解码。对 test、androidTest 以具体桥名、注册表名、协议函数和票据类反查直接测试，再查文本队列、快照与真实扩展示例。未覆盖反射、运行时生成脚本、所有第三方包、真实调度分布及机型差异。
- 核对两库 AGENTS、产品 CONTEXT、`docs/doc-src/contracts/extensions_workspace.md:145-154`、`docs/doc-src/contracts/ai_execution.md:182-184`、`docs/doc-src/package-dev/toolpkg.md:343-360,402-419` 与 `extensions/types/toolpkg.d.ts:339-359,569-598`。`docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:52` 仍列真实插件待验，既有假 Hook 结果不能替代实际桥。报告库 `09-技术调研与竞品分析/2026-09-19_上游版本适配对照/02_plus6_delivery.md:17-18` 已记录旧回调隔离目标，`work/20261226-wave0-arch-deadcode-docs/plan.md:2165,2727` 与 [34](34_null_safety_exceptions_and_date_locale_audit.md) 的 4262-4265、4447-4450 是规模与异常候选。旧图 A–E 查同名，D 的桌面组件配置和 A 的合并入口均与本题派发无共用改动。
- 以 [46](46_synthesis_dedup_and_conflict_resolution.md) 主组、[48](48_synthesis_redlines_and_compatibility_audit.md) 红线、[50](50_synthesis_execution_work_orders.md) 逐文件表和 51–70 各第 5 章复核。F12-01/G089/W039 仍管 PackageManager，F17-02/G126/W054 仍管网页桥，F18-03/G137/W059 仍管 JsEngine。按 [41](41_cpp_native_libs_jni_and_16kb_audit.md) 实际编号，QuickJS 异常及销毁为 F41-03/G320/W067，DragonBones 销毁为 F41-05/G322/W069，两者均排除。[42](42_extensions_js_ts_ecosystem_audit.md) F42-06/G332 管深搜扩展类型和异常，P2 未进入 50 的高优卡。本题只把其双路输出作为宿主样本。
- [63-D](63_persona_prompt_activation.md) 保留请求组装，[65A](65_usage_cost_reconciliation.md) 保留服务用量，[69](69_tool_invocation_ledger.md) 保留调用账本，[70](70_conversation_compaction.md) 保留摘要历史投影。没有发现实际攻击、不可恢复损坏或可直接定级为 P0 的阻断。

## 2. 现状量化画像与热点分布

main 下 2,433 个 Kotlin 文件中，13 个文件共 20 处字面命中，另 2,420 个无此字面。扣除两处声明、PackageManager 到 facade 的一次转发，剩 17 个业务点。下表定位到 17/17，深入核对 14 处钩子路径（含应用生命周期），导航、供应商和通用桥内 XML 渲染各 1 处只核边界。通用桥的两处开关只查调用及缓存，不评价各插件开关实现。计数按调用点，无频率含义。

| 热点 | 业务点 | 处理方式与边界 |
| --- | ---: | --- |
| 输入、Prompt、摘要 | 3 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:57-108`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgPromptHookBridge.kt:159-230`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgSummaryHookBridge.kt:51-119`。仅这三处显式传递预算余量 |
| 持久化、菜单、运行状态 | 3 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageHookBridge.kt:48-75`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt:95-142`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatRuntimeHookBridge.kt:40-71`。前后两者只观察，中间一项消费界面结果 |
| 视图、工具生命周期 | 4 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatViewHookBridge.kt:43-75,111-143` 常规与重放，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt:67-107,168-188` 决策与通知 |
| 消息处理、XML、开关 | 4 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:213-235,477-508,698-742,757-803`。探测与执行复用同一个调用点，开关点击与定义刷新分开 |
| 应用生命周期、导航、服务 | 3 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolbox/ToolboxPlugin.kt:99-132`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt:1037-1055`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:339-366`。服务显式关闭主线程中转，有独立上下文 |

插件 toolpkg 目录 12 件，9 件含 14 个调用点，另 3 件为共享支持、预算和 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgAiProviderRegistry.kt:18-31` 的供应商目录。目录外补查应用生命周期。9 个调用文件中 3 个创建同步链预算，另外 6 个职责不同，不能以未使用该类直接计缺陷。

## 3. 制度性与根因诊断

### 一次提交跨越两个结果归并点

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookBridgeSupport.kt:162-175` 按启用容器位置、规范化包名和注册 ID 排序。同包 ID 排序不保证等于源码声明顺序。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:30-46,163-178` 只向外注册一个 Bridge。内层快照依次见到当前文本，替换把光标移到末尾，BLOCK、CONSUME 立即返回。非提交通知忽略返回值，`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookRegistry.kt:75-93` 分别启动通知任务，不能据单次循环顺序承诺跨事件 FIFO。

F73-01 的最小推演是外层输入甲，内层 a 改乙，b 见乙后允许，外层 c 又见甲。`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2308-2337,2363-2373,2530-2576,2600-2628` 两个来源都取外层 text。队列有目标聊天和附件冻结，直接发送有 stillCurrent 与取消复查，均无法恢复桥已丢失的决定。`apps/android/src/test/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookSubmissionTest.kt:21-72` 覆盖抛错、取消和直接 REPLACE，未经过 ToolPkg 的最终 ALLOW。

F73-02 有两种失败。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1713-1740` 转发的 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt:914-923,982-1020` 用 runCatching 包裹执行，异常可进 Result.failure，执行引擎也可正常返回失败字符串。`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExecutionResultProtocol.kt:17-43` 能识别 success=false，取消息时空串转 null。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookBridgeSupport.kt:123-140` 仅凭非空错误消息抛错。输入桥再把抛错和 Result.failure 转 null，注册表的准备失败分支因而未被触发。真正的空返回、合法字符串替换、通知型返回和明确的超时继续发送必须分开处理。

### 单轮内有多次独立派发

`apps/android/src/main/java/com/kiyori/data/preferences/DisplayPreferencesManager.kt:203-206,341,394-398` 与 `apps/android/src/main/res/values/strings.xml:5075-5075` 给出默认 10 秒、写入 1–60 秒、消息接管除外。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookExecutionBudget.kt:21-42` 先同步读取再用单调时钟起算，小于 1ms 的正余量按 1ms。例示 10 秒预算，第一项用去 6 秒，第二项约剩 4 秒。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/InputProcessor.kt:26-46` 前后各派发一次，`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:237-277,393-405` 摘要准备、发前和生成后另派发。若均有订阅，两个输入处理阶段可各取 10 秒，三个摘要阶段可各取 10 秒。两组不能直接相加当成每次发送上限。没有全轮共用截止点的证据，也没有依据把消息接管强制裁到 10 秒。

同链仍有缺口。余量在构造 payload 和获取脚本、引擎前计算，`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:1016-1043,1052-1079,1094-1138` 在派发后才以相对毫秒等待。若剩 40ms，准备耗 30ms，脚本耗 25ms，等待可正常返回，当前项在第 55ms 仍能被应用。反向情形是失败消息含 timed out 时提前中断尚有余量的链。这里的数值只演示分支，F73-02 不把正常的阶段重开定为错误。

F73-03 是另一条时钟。`apps/android/src/main/java/com/kiyori/runtime/api/chat/ChatRuntimeHolder.kt:98-145` 各 slot 独立 collect，忽略默认键及重复 state，先记 previousStates，再串行通知。`apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt:53-70` 给每个注册对象 10 秒，ToolPkg 的全部处理器共一个对象。切 IO 可以隔离聊天主流程，但循环中的非挂起 future.get 不因协程超时自动返回。`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:938-948,1070-1080` 和 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsTimeoutConfig.kt:6-8` 的默认值是 1,800 秒。外层取消在 IO 返回边界生效前仍可能启动下一项。不能据此断言主线程卡死、每次等满或所有中间状态必达。

### 持久化通知与接管回复各自收尾

`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1589-1603,1875-1898` 的变体路径取持久化结果，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageHookBridge.kt:23-28,48-75,78-94` 冻结载荷后另起 IO，在一次派发内按序通知。测试回调在检查空列表前发生，`apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgVariantSnapshotTest.kt:8-18` 验证载荷，不能证明 JS 已执行。两次通知之间没有全局完成序保证，契约只要求变体提交后派发和忽略返回，保留该边界。

`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:471-510,728-742` 在探测命中后共享插件流，取消既通知控制器又按聊天请求取消 JS。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:121-178,284-303,362-434,921-935` 依次探测，第一个匹配者持有新 executionId。`extensions/deepsearching/src/plugin/deep-search-plugin.ts:148-162,178-214` 先发 chunk 再返回 text，并自行 finally 注销。`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:2898-2909,3137-3162,3217-3223` 按 callId 检索在途会话，终值完成前移除会话可拒绝随后新查找，已经投递到主线程的闭包仍捕获 session。

F73-04 有两个可区分的调度。中间甲已入队、转发器未运行，终值甲又被补入。或者甲已转发、乙滞留主线程，终值甲乙因已有输出被抑制，随后关闭通道，乙迟到。`apps/android/src/compatibility/java/com/ai/assistance/operit/plugins/toolpkg/ToolPkgMessageProcessingCancellationRegistry.kt:14-41,45-62` 兼容早取消和显式注销。宿主在可取消的 join 后注销，若 join 抛取消且插件没有独立清理，可能遗留记录。深搜自身 finally 是反证，不能直接报告实际残留。

### 事件排队和界面回执

F73-05 的两个源头是 `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:482-518` 和 `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:131-167`。首次打开、更新、释放时关闭都另起任务，若更新晚于关闭进入锁，旧视图可重回重放表。即使锁内顺序正确，取快照后再关闭、异步重放仍能发出旧 opened。`apps/android/src/main/java/com/kiyori/runtime/application/ActivityLifecycleIntegration.kt:131-139,192-200` 前后台同样异步，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/lifecycle/AppLifecycleHookPluginRegistry.kt:76-118,122-140` 只重放创建及仍在前台的状态，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolbox/ToolboxPlugin.kt:70-99,156-171` 再启动重放。只治理运行期事件与重放的次序，不重算第 72 题的订阅列表。

F73-06 的 `apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:379-389,421-430` 先通知 requested 再同步拦截，被拦时发 result 和 finished，无 started。实际聊天还经 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1155-1199,1424-1428,1512-1557`。拦截异常或无效 block 理由可明确拒绝。单消费者保证通知入队序，不约束同步决策与通知的到达先后。积压时旧事件出队才读当前 hooks，可能投给后来加入者。不能把异步通知改成授权前置或补发执行。

F73-07 从 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsComposeDslBridge.kt:251-255,1060-1078` 动作表查处理器、解开文本参数到 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:1317-1339`，错误后照常通知完成。`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:1815-1826,1850-1883,1891-1919,2398-2418` 弹窗按钮自身失败可令等待异常并保持弹窗，文本动作却只传 onSettled。若文本 JS 写入失败，等待中的保存可能在旧值上继续。`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslDispatchGuard.kt:11-24` 和 `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSync.kt:90-104,125-140` 已防旧票、错队首和清空后恢复，无法将同一有效票的失败与成功分开。普通页面也在 `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:1217-1259,1266-1298` 按完成恢复。页面与弹窗使用不同关闭处理，不能推断所有页面都会自动关闭。

F73-08 的 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:1400-1402,1729-1753,1859-1863` 在点击时取参并防忙时重复，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt:95-142,185-203` 明确带上原消息。随后插件的开放 state、moduleSpec 可覆盖同名键。`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:1635-1671,1684-1719,1933-1939,1991-1999` 仍以请求的真实包、注册 screen 和新 routeInstanceId 获取脚本和释放引擎，故仅判定传给界面的上下文可能自相矛盾。`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolPkgExecutionContext.kt:18-23,52-81,83-93` 持有日志快照和临时解析器，finally 复原解析器，不能代替动作票。`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsComposeDslBridge.kt:588-606,904-924` 收到响应先删除回调名，约束该次 Promise，不能证明输入成功或身份一致。

## 4. 发现清单（Findings）

| 编号 | 等级 | 路径、行段与符号 | 触发及影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F73-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:136-156` dispatchChatInputHooks，`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookRegistry.kt:116-134` dispatchSubmitRequested | 插件改写且未阻断或消费，后续外层钩子和发送端仍可能收到原草稿 | 内层最终 ALLOW 携带 text，外层只认 REPLACE | 低 | R48-02/05，保留两层短路 |
| F73-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:80-134`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookExecutionBudget.kt:56-73` logTimeoutIfPresent，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgPromptHookBridge.kt:176-208,229-230` | 明确提交失败被折成无决定，或普通错误误触超时继续发送。余量过期仍可能采纳末项改写 | 错误文案代替超时来源，执行返回缺截止复核 | 中 | R48-03/05，保留真实超时告知与跳过 |
| F73-03 | P1 | `apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt:53-70` dispatch，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatRuntimeHookBridge.kt:49-70` onEvent，`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:943-946,1072-1079` | 慢处理器超过 10 秒后，同 slot 的下一状态仍可能等待，取消后还可能启动后续订阅者 | 外层协程计时未下传到同步等待，内循环无取消检查 | 中 | R48-02/03，不销毁共享引擎 |
| F73-04 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:225-235,300-348` createStreamingExecution，`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:2899-2909` | 片段和终值交错时可能重复或缺尾。取消时可能跳过宿主注销 | 用消费进度决定补发，用主线程转交中间值，清理排在可取消等待之后 | 中 | R48-02/03/05，不再请求模型 |
| F73-05 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt:54-100` dispatchAsync，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatViewHookBridge.kt:96-133` replayOpenViews，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/lifecycle/AppLifecycleHookPluginRegistry.kt:76-96,126-138` | 更新晚于关闭写入，或前台快照在转后台后送达，后加入者可能见到已关闭界面或过期前台事件 | 加锁在异步任务内，重放与实时事件没有共同的序号检查 | 中 | R48-02，保留应用和各视图独立状态 |
| F73-06 | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt:31-46,127-137,156-181` enqueue、deliver | 消费慢时未设容量的队列积压结果载荷。新订阅者可能收到订阅前的结果 | 只存事件和载荷，出队才取订阅者 | 中 | R48-03/05，不改变同步拦截和权限 |
| F73-07 | P1 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:1815-1826,1861-1876,1896-1919` dispatchTextInputAction，`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSync.kt:125-139` | 输入写入失败，等待中的保存仍可能按旧值执行，保存成功时弹窗随之关闭 | 文本队列只听 settled，编辑失败也完成 Unit | 中 | R48-02/03，失败不得冒充确认 |
| F73-08 | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt:151-182` buildDialogRequest，`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:1652-1669,1684-1718` | 插件附加字段与原消息键重名，界面读取的来源可能偏离本次点击 | 用户态映射最后写入宿主身份键，实际容器和脚本路径仍单独绑定 | 中 | R48-02/05，需旧插件碰撞兼容样本 |

## 5. 分阶段打磨与重构方案

各卡仅拥有本段明确列出的文件，新测试均拟增。执行前以规范化全路径复核 50 和全部已归档第 5 章。上游合单未交付则保持对应验收待定，不开第二写者。

### 第一阶段，先收敛提交与超时

**73-A 输入与同步预算维护者，F73-01/02 → V73-01/02/03。** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookExecutionBudget.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgPromptHookBridge.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgSummaryHookBridge.kt`、`apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookInput73Test.kt`。保留内层顺序，记录是否实际执行了合法替换，若有则交 REPLACE 和最终文本，保留 notice，只有外层输出最终 ALLOW。显式拒绝或消费原样短路。提交时先判取消，再识别宿主超时、执行失败和正常空返回。复用 extractJsExecutionFailure 检查失败对象，不以 message 非空作条件。普通提交失败向注册表抛脱敏准备异常，通知型事件仍按原约定隔离。Prompt、摘要保留原普通失败策略，不把所有错误提升为中止。

把同一阶段的单调截止读数传给 73-B。打包前、引擎调用前、变更合并前核余量，真正截止才走各桥原有提示或跳过分支，既有改写不撤回。宿主明确超时可提前终止该链，普通业务错误含英文短语不触发特殊放行。回撤按三桥和预算一组，若提交错误仍会误发，阻断该候选交付，不能改成无条件允许。

**73-B 运行时通知维护者，F73-03 及 F73-02 的共用计时 → V73-03/04。** 独占 `apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatRuntimeHookBridge.kt`、`apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookClock73Test.kt`。在注册表原有每次 10 秒作用域附上同一单调截止，使用只捕获本层超时的机制，父取消原样传播。桥内每项前后 ensureActive，Result.failure 中的取消同样传播。内部等价接口为 `dispatchWithin(deadline, activeCall) → Completed(value) / Expired / Failed`，不加 JS 参数或持久键。若未提供截止，保留现有独立策略。先交付 W039、72-C、W059 接线，再接两处消费者。撤回先撤本卡及 73-A 消费者，再撤共用接线，保留原超时配置。

### 第二阶段，分离流交付和事件重放

**73-C 消息接管维护者，F73-04 → V73-05/06。** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt` 与 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookReply73Test.kt`。仅消息执行段使用现成 dispatchIntermediateOnMain=false，回调只送入同一个执行级队列。把接受片段、终值、取消的仲裁放在单一串行消费者，先接收非空片段即标记，终值只在此前没有片段时输出一次。终值和取消使该 executionId 停收，处理 trySend 失败，迟到帧不转正文，保留合法相同片段。将 unregister 放入外层 finally，内层关闭队列并等待转发器，不用不可取消区域无限等待。明确失败经已有流异常通路返回，不回退普通模型。回撤先停止接新流、按原调用排空或取消，禁止回放已输出文本。

**73-D 事件顺序维护者，F73-05 → V73-07。** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatViewHookBridge.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/lifecycle/AppLifecycleHookPluginRegistry.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolbox/ToolboxPlugin.kt` 和 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookReplay73Test.kt`。在 dispatch 与 dispatchAsync 的共同入口同步分配顺序并更新原重放状态，按 viewId 或应用生命周期分别排队。锁内只登记，锁外送达。为重放保留原事件序号，在同一队列内以订阅代、打开代和最后交付序号复核，实时已交付的不重复，关闭后不重放，重新打开同 ID 另起代。取消先释放当前任务再传播。关闭且排空后回收对应队列。撤回先停重放并排空旧任务，不重放已关闭视图。

**73-E 工具通知维护者，F73-06 → V73-08。** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt` 和 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookLifecycle73Test.kt`。入队时绑定既有订阅快照标识，空接收者不建任务。出队按仍有效的原订阅交集交付，避免同名重装复用旧事件。以实际载荷字节及条目数设上限，容量先按 V73-08 测量再定。沿用非阻塞通知及显式失败通路，超限记脱敏的事件类别、计数、原因，不静默覆盖或伪造完成。若某类通知不能允许缺失，未明确既有交付约束前不启用丢弃策略。同步拦截不进队。撤回先停新队列，旧通知只在原订阅有效时排空，不重调工具。

### 第三阶段，核准界面动作

**73-F 编辑回执维护者，F73-07 → V73-09。** 独占 `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSync.kt`、`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt` 及 `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeEdit73Test.kt`。页面和弹窗同用 `finish(entry, outcome)`，仅当前票和队首可结算一次。先锁定失败，再在完成时只做释放，完成回调不得将失败覆盖为 Unit。待提交编辑失败要留在本代，依赖动作不启动，后续点击也不能因队列空而自动保存旧值。只由该字段后续明确同步成功或原会话销毁解除。等待分支向原按钮等待者传播异常或取消，避免子协程退出而外层仍等。保留焦点、输入法组合、旧回声过滤和页面/弹窗各自的关闭语义。撤回前废止票据与等待者，保留当前草稿，不自动重交。

**73-G 菜单绑定维护者，F73-08 → V73-10。** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt` 和 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookDialog73Test.kt`。按已存在的点击身份和注册模块字段核对附加键。等值接受，不冲突的自定义状态及标题保留。若源身份不同则走已有点击失败通路，不静默改值、不开第二个容器。先核历史包对同名字段的合法依赖，有冲突先保留旧行为并阻断该变更。撤回仅撤映射检查，旧载荷不迁移。

**共享文件只给原单差量。** W039 的 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` 仅透传内部截止及明确失败来源，沿用旧入口。72-C 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt`，由其在 895-1006 的脚本与引擎解析前后核截止和已获准的快照，保留非计时调用原约定。W059 的 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt` 在排队和 future 等待前重算余量，宿主超时由实际异常标记，按原 callId 收尾，保留 JS 字符串协议。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt:1057-1068` 默认上下文按包共享，不能因一个观察超时而批量取消同包。若现有中断无法区分并发调用，先保留未验状态并交 W059 核实，不能宣称硬中断。W052 的 `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` 只收两种来源断言，63-D 的 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt` 只收旧流结束不清新控制器的断言，需要时由其按具体 controller 比较移除。W054 的 `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt` 仅收迟到反向通知不重放断言。65A 的 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt` 只收流隔离断言，不改 usage、缓存桶或计价。第 72 题继续持有注册变更，73-D/E 消费其已发布快照。回滚按第三、第二、第一阶段倒序，各卡只撤自身增量。

## 6. 兼容性、风险与红线核对表

| 约束 | 落实与止损 |
| --- | --- |
| R48-01/05 | 固定 0.1.0/1、自有库 0.1.0、com.kiyori 和原 namespace。保留历史路由、Java、AIDL/JNI、Parcelable、ToolPkg/MCP、API 版本集、市场版本与 .operit/config.json。compatibility 与原生文件只读，禁止改名或重新注册旧入口 |
| R48-02/03 | 原注册表、聊天、引擎和会话各持本域状态。超时、取消、拒绝、空值和未知提交分别核对。禁止静默兜底、代发、重试、另建引擎和补造工具结果。日志不带正文、异常原文、身份值及凭据 |
| R48-04/06 | reader 不依赖 app，Nightmare 原命名空间与执行器、webtoapp:shell 独立性、上游和来源锁冻结。terminal 仅父仓 gitlink。历史存储、恢复日记、Room、ObjectBox 版本和模型 UID 正本与备份均不改 |
| R48-07/08 | 保留离线能力、许可、署名、双语 README、历史证据、冻结依赖及本机输入，缺失只记验证前提。无新增功能，不改受保护生成件 |
| R48-09/10 | 只用合成数据和授权现场。未验证不记通过，文件归属变动先合单。回退不得重播已被接管的操作 |

## 7. 防退化制度与自动化守卫设计

1. 让真实桥与外层注册表串接，仅替换脚本执行端和单调时钟。断言每一项入参、动作、剩余预算、最后接受文本和发送次数。变异为总返回 ALLOW、仅凭错误文案识别超时或每项重置余量时，测试必须变红。
2. 用可暂停的主线程队列、转发器与执行器分别排列中间帧、终帧、取消和关闭。按虚拟实例计数，要求每个执行只有一个终态、注销后零在途，重复内容只按帧处理。另用真实阻塞替身检验等待上限，不能只靠虚拟 delay。
3. 以两视图、一应用、两个订阅代校验重放，加入关闭后重开、重复回调和取消。工具通知采用小容量替身与大载荷，核总持有量、接收者和明确超限。不得以删事件或跳过断言让案例转绿。
4. 用可控动作引擎分别触发 error→complete、正常完成、旧票迟到、未派发。核 UI 有效票、编辑回执、保存和关闭次数。自动验收只接受测试报告包含全部预期类和方法、无遗漏与跳过的结果。已有 `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeDslDispatchGuardTest.kt:7-31`、`apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSyncTest.kt:28-79` 保留作正向对照。

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。U 表示未来获准后在产品根使用仓库规定的 JDK、Android SDK、完整本机输入和离线 Gradle 缓存。第 5 章名字含 73 的 7 个测试类及下列方法目前均不存在，先由各卡补齐。D 另需获准的隔离调试机、已装匹配 Debug 包、本地合成插件与无真实账号的测试会话。D 命令只启动应用，随后执行样本所述操作。未满足前提、无匹配测试或漏收证据均保持待验。

| 编号 | 状态 | 归属、前提与建议命令 | 样本与通过条件 | 失败判据 |
| --- | --- | --- | --- | --- |
| V73-01 | verification_pending | F73-01 → 73-A，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookInput73Test.replace*" --tests "*ChatInputHookSubmissionTest"` | 同包逆序声明 b、a，a 返回替换乙，b 允许，外层再见乙。跨包按加载序，普通及队列各只提交乙一次。另测 block、consume 均零发送 | 恢复甲、顺序错或消费后发送 |
| V73-02 | verification_pending | F73-02 → 73-A，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookInput73Test.failure*" --tests "*PendingQueueSubmissionTest"` | Result.failure、空消息失败对象和业务错误含 timed out 均停止提交，取消原样传播。真超时保留已接受修改及一次告知，合法 null 允许 | 普通失败放行、取消变提示或队列已受理后重发 |
| V73-03 | verification_pending | F73-02/03 → 73-A/B、W039、72-C、W059，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookClock73Test.deadline*"` | 输入、Prompt、摘要各跑 10 秒预算和 6 秒首项，下一项约 4 秒。另测 40ms 余量、准备 30ms、执行 25ms。拒绝晚变更，新阶段单独计算 | 晚变更进入文本、每项重获全额或截断消息接管 |
| V73-04 | verification_pending | F73-03 → 73-B，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookClock73Test.slot*"` | 同一 slot 两订阅者，首项阻塞 12 秒，另 slot 正常。10 秒截止后不启第二项，同 slot 下一观察可继续，父取消立即停止准入。记录等待与清理分段耗时 | 等到 12 秒才放行、误取消同包其他调用、父超时被吞 |
| V73-05 | verification_pending | F73-04 → 73-C，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookReply73Test.order*" --tests "*ToolPkgVariantSnapshotTest"` | 暂停转发时投甲、乙和终值甲乙，恢复后只得甲乙。另测无中间帧、两次相同帧、迟到帧及持久化变体。接管只一次 | 缺尾、重复整段、误删相同帧或再请求模型 |
| V73-06 | verification_pending | F73-04 → 73-C、63-D，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookReply73Test.cancel*"` | 注册前、转发中、join 时取消。旧流收尾与同聊天新流重叠。宿主执行清理，迟到数据不发布，新控制器可取消 | 旧回调清新实例、取消被正常结束掩盖或遗留待取消记录 |
| V73-07 | verification_pending | F73-05 → 73-D，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookReplay73Test"` | 主视图更新后关闭，浮窗仍开。暂停重放后切后台，再开同 ID。只重放当前打开代和仍有效应用状态，实时已送达不重复 | 关闭后旧 opened、后台收到过期前台或跨窗吞事件 |
| V73-08 | verification_pending | F73-06 → 73-E，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookLifecycle73Test"` | 固定测试容量 2，暂停消费者投 3 件，再替换订阅。单独覆盖大载荷和同步拒绝。记录拒收原因，原订阅内有序，新订阅不收旧件，拒绝无 started | 无界增长、静默覆盖、跨代投递或改变拦截结果 |
| V73-09 | verification_pending | F73-07 → 73-F，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ComposeEdit73Test" --tests "*ComposeDslDispatchGuardTest" --tests "*ComposeDslTextInputSyncTest"` | 输入甲失败后收到 complete，再点保存及迟到旧票。保存与关闭均 0。新输入乙同步成功后显式保存一次，按钮失败保持弹窗，取消释放等待者 | 失败变成功、等待悬挂或旧票释放新队首 |
| V73-10 | verification_pending | F73-08/07 → 73-G/F，U+D，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookDialog73Test"`，`adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1` | 点击两聊天各一消息，使用无冲突、自定义标题、同值及不同值身份键四种结果。核原包、消息、模块和界面状态一致。模拟编辑失败、关闭重开及旧回调 | 键不一致仍显示、合法字段丢失、误关或重开后旧动作生效 |

### 可核验源码摘录

#### F73-01 · dispatchChatInputHooks 的末尾结果

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:151-156`

```kotlin
            if (current.eventName == ChatInputEvents.SUBMIT_REQUESTED) {
                ChatInputHookResult(
                    action = ChatInputSubmitActions.ALLOW,
                    text = current.text,
                    noticeMessage = timeoutNoticeMessage
                )
```

内层已更新 current.text，常规出口仍给 ALLOW。应把确实发生的替换作为 REPLACE 交给外层。

#### F73-01 · dispatchSubmitRequested 的文本更新条件

`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookRegistry.kt:119-123`

```kotlin
                ChatInputSubmitActions.REPLACE -> {
                    val replacement = result.text ?: current.text
                    current =
                        current.copy(
                            text = replacement,
```

外层从自己的 current 累积替换。两层接通后，紧随桥的另一钩子应看见改写后的文本。

#### F73-02 · logTimeoutIfPresent

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookExecutionBudget.kt:63-68`

```kotlin
        val failureMessage =
            result.getOrNull()?.let(::extractJsExecutionErrorMessage)
                ?: result.exceptionOrNull()?.message
        if (failureMessage?.contains("timed out", ignoreCase = true) != true) {
            return false
        }
```

业务失败文案也能命中过期分支。需以实际计时与宿主失败来源判断，并保留真正的超时提示。

#### F73-02 · dispatchChatInputHooks 的解析出口

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:129-134`

```kotlin
                val parsed = parseChatInputHookResult(decoded)
                if (parsed == null) {
                    continue
                }
                if (current.eventName != ChatInputEvents.SUBMIT_REQUESTED) {
                    continue
```

普通执行和解码失败在上游被折成 null 后，这里继续处理。提交阶段须让明确失败到达原注册表。

#### F73-03 · ChatRuntimeHookRegistry.dispatch

`apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt:59-63`

```kotlin
                withTimeout(10_000L) { hook.onEvent(event, context) }
            } catch (error: TimeoutCancellationException) {
                AppLogger.w(TAG, "Chat runtime hook timed out: ${hook.id}")
            } catch (error: CancellationException) {
                throw error
```

10 秒作用于一个注册对象。普通取消有重抛分支，还要区分父超时和本层到期。

#### F73-03 · executeScriptFunction 的等待分支

`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:1073-1078`

```kotlin
                if (safeTimeoutMillis != null) {
                    session.future.get(safeTimeoutMillis, TimeUnit.MILLISECONDS)
                } else if (safeTimeoutSec == null) {
                    session.future.get()
                } else {
                    session.future.get(safeTimeoutSec, TimeUnit.SECONDS)
```

显式毫秒数优先，未传时可能按默认秒数阻塞。核验要观察同一 slot 下一次派发何时能进入。

#### F73-04 · createStreamingExecution 的 forwarder

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:305-310`

```kotlin
                    val forwarder =
                        launch {
                            for (chunk in chunkQueue) {
                                emittedAny = true
                                emit(chunk)
                            }
```

标记在消费时更新。帧已入队但转发器尚未取得执行机会时，终值分支仍可能判断无输出。

#### F73-04 · createStreamingExecution 的终值判定

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:330-333`

```kotlin
                        val parsed = parseMessageProcessingResult(finalDecoded)
                        if (parsed != null && parsed.matched && !emittedAny) {
                            AppLogger.i(
                                TOOLPKG_LOG_TAG,
```

同一执行要按已接受的片段决定是否采用最终正文，不能依赖转发器调度。

#### F73-04 · createStreamingExecution 的清理顺序

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:344-348`

```kotlin
                    } finally {
                        chunkQueue.close()
                        forwarder.join()
                        ToolPkgMessageProcessingCancellationRegistry.unregister(executionId)
                    }
```

join 是可取消的挂起点。宿主注销必须在等待被取消时也能执行。

#### F73-05 · ChatViewHookPluginRegistry.dispatchAsync

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt:76-79`

```kotlin
        dispatchScope.launch {
            dispatch(event = event, params = params)
        }
    }
```

每个事件独立调度。在进入异步执行前需由原持有人登记次序。

#### F73-05 · recordReplayableState

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt:93-98`

```kotlin
                ChatViewEvent.VIEW_OPENED, ChatViewEvent.VIEW_UPDATED -> {
                    openViewsById[params.viewId] = params
                }

                ChatViewEvent.VIEW_CLOSED -> {
                    openViewsById.remove(params.viewId)
```

更新与打开都可写入映射。关闭后才执行的旧更新不能重新获得重放资格。

#### F73-06 · ToolPkgToolLifecycleBridge.dispatchChannel

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt:33-36`

```kotlin
    private val dispatchScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val dispatchChannel = Channel<ToolLifecycleDispatch>(Channel.UNLIMITED)
    @Volatile
    private var hooks: List<ToolPkgToolLifecycleHookRegistration> = emptyList()
```

通知通道未设容量。订阅集合为另一个可变化的引用，容量和订阅时点分别验收。

#### F73-06 · deliver

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt:168-172`

```kotlin
    private fun deliver(dispatch: ToolLifecycleDispatch) {
        val manager = toolPkgPackageManager()
        hooks.forEach { hook ->
            val result =
                manager.runToolPkgMainHook(
```

投递时才遍历订阅。事件入队后新增的订阅不应因排队时间而收到旧载荷。

#### F73-07 · dispatchComposeDslActionAsync 的异常分支

`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:1320-1324`

```kotlin
                    ContextCompat.getMainExecutor(context).execute {
                        onError?.invoke(errorText)
                        onComplete?.invoke()
                    }
                    return@Thread
```

错误之后仍会正常通知完成。调用者应只用完成回调释放资源，失败信息不能被覆盖。

#### F73-07 · dispatchTextInputAction 的队列回调

`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:1903-1907`

```kotlin
                        "value" to entry.text
                    ),
                onSettled = onSettled,
                flushPendingTextInputs = false
            )
```

弹窗文本同步只接收结算通知，未向队列传入 onFailed。应把写入失败传给依赖这次编辑的保存动作。

#### F73-07 · ComposeDslTextInputDispatchQueue.onEntrySettled

`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSync.kt:133-137`

```kotlin
        if (!entry.completion.isCompleted) {
            entry.completion.complete(Unit)
        }
        if (entries.isEmpty()) {
            onAllSettled()
```

当前队首只要尚未结算就正常完成。需保持旧票隔离，并让真实失败以异常结束等待。

#### F73-08 · buildDialogRequest 的 state 合并

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt:156-161`

```kotlin
                "chatId" to eventPayload["chatId"],
                "messageIndex" to eventPayload["messageIndex"],
                "message" to eventPayload["message"],
                "menuItemId" to item.itemId
            )
        state.putAll(dialogMap["state"].asPlainMap())
```

自定义状态后写，可能替换宿主的原消息键。应保持自定义字段可用并核对重名身份键。
