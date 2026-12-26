---
id: "88"
wave: 14
title: "悬浮对话模式切换与语音转写交接"
category: "离线媒体、模型与跨设备数据"
scope: ["apps/android/src/main/java/com/kiyori/feature/floating/", "apps/android/src/main/java/com/kiyori/platform/services/floating/", "apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt", "apps/android/src/main/java/com/kiyori/runtime/api/speech/", "apps/android/src/main/java/com/kiyori/runtime/api/chat/ChatRuntimeHolder.kt", "apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt", "apps/android/src/main/java/com/kiyori/platform/services/core/", "apps/android/src/test/java/com/kiyori/feature/floating/"]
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
  p2: 2
verification_pending_items: 8
---

# 88 悬浮对话模式切换与语音转写交接

一句话从开始录音到被对话受理，至少要核对采集轮次、悬浮窗口和本地会话。当前检查最密集的阶段在准备附件时。它挡不住识别完成前切到新会话，也无法得知消息核心后来拒绝了发送。优先把两端接到已有的会话选择和受理回执。

[范围](#scope) · [链路](#map) · [诊断](#cause) · [发现](#findings) · [施工](#orders) · [红线](#limits) · [守卫](#guards) · [验证](#pending) · [摘录](#可核验源码摘录)

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

双库 main 如页首，源码工作树无改动，报告目录为本地交接。只用 Git 只读查询、PowerShell 和 rg 静态查证。命令均为后续授权验收建议。本篇无运行、设备、识别质量、音频路由或真实投递证据。

- 以 `git ls-files apps/android/src/main/java/com/kiyori/feature/floating` 得 33 个 Kotlin 文件。全目录检索 `SpeechInteractionManager(`、`startListening(`、`handleRecognitionResult(`、`onModeChange`、`onSendMessage`、`onCancelMessage` 和 `cleanup(`，剔除声明及注释后顺两处实例化追到一条实际启动路径。六种模式逐一查分派，深读语音目录 4/4，窗口及球核入口和交接，未逐行审美术、几何与 OCR 算法。扩展到浮窗服务、识别提供方样本和聊天委托的文件不计入 33。
- `git ls-files apps/android/src/test/java/com/kiyori/feature/floating` 得 5 文件，语音子目录 4 文件，按 `rg -c '@Test'` 得 17 项声明。另 1 文件测尺寸。已跟踪的 Android 设备测试按路径过滤 floating 或 speech 无命中，不推论异名测试不存在。下文分母均为路径、调用点或声明数。
- 依两库 AGENTS、产品 `CONTEXT.md:136-144`、`docs/doc-src/contracts/ai_execution.md:434-440,496` 查唯一所有者、提交与代际。按 `docs/doc-src/contracts/product_shell.md:217-223`、`docs/doc-src/contracts/speech_transcription.md:5-30` 区分工具箱配置、工作台任务和悬浮消息。工作台成功追加正文的规则不能直接套给对话发送，唤醒仍限本地，保留离线识别。
- [总索引](../00_MASTER_INDEX.md) 与 [46 主组](46_synthesis_dedup_and_conflict_resolution.md)、[48 红线](48_synthesis_redlines_and_compatibility_audit.md)、[50 工单](50_synthesis_execution_work_orders.md) 逐项核对。查正式记录、工作底稿 A–E 和相关原文，Wave 0 P02-01/02 与 D2 处理主题和消息色，E 的 B08 是省电监听，均未给出语音受理判据。其余图不重开。按路径查 50 后核 51–87 已归档第 5 章，87 按同波联单。

| 已有归属 | 本篇只补的边界 |
| --- | --- |
| F15-01 / G113 / W052，第 13 篇 V13-05 | 已知隐藏不等于卸载，语音焦点有手工验证。补模式变化当刻与动画离场之间的发送资格，不改提示、焦点或手势样式 |
| F16-01 / G119、F20-03 / G154 均归 W051 | 底层录音关闭与麦克风前台准入沿原单。第 16 篇也已指出停止布尔值丢失，本篇不重复列项 |
| F19-04 / G146、F28-01 / G213、F28-03 / G215 归 W020 | 存储恢复、最终落库、旧执行器清理另验。本篇查 UI 在受理前清字与插话时错选取消目标 |
| F32-08 / G249、F32-09 / G250 的工作台文件归 W047 | 仅看悬浮识别。工具箱权限、配置修订、取消展示不重复计 |
| [62](62_multimodal_attachment_binding.md) F62-01、[63](63_persona_prompt_activation.md) F63-01、[83](83_avatar_renderer_lifecycle.md) F83-06/08 | 附件发布、群聊身份、形象动作及正文日志沿原单。此次只加采集开始、终帧、受理和离场判据 |
| [60](60_reader_cast_speech_segments.md) 与 [87](87_speech_queue_and_relay.md) F87-03 / V87-03 | 阅读朗读、合成排队及共享播放归原篇。此处只消费播放状态判定能否接受转写帧，播放代码按文件串交 |

<a id="map"></a>

## 2. 现状量化画像与热点分布

| 33 文件内区域 | 数量 | 实际入口及反证 |
| --- | ---: | --- |
| 根目录 | 4 | `apps/android/src/main/java/com/kiyori/feature/floating/FloatingMode.kt:5-12` 六种枚举，`apps/android/src/main/java/com/kiyori/feature/floating/FloatingChatWindow.kt:147-208` 以当前模式切换，BALL 还根据前一模式选球 |
| ui/ball | 5 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/ball/FloatingChatBallMode.kt:15-30` 点回窗口，`apps/android/src/main/java/com/kiyori/feature/floating/ui/ball/FloatingVoiceBallMode.kt:15-30` 点进全屏。两者有结果切换回调 |
| ui/window | 8 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/viewmodel/FloatingChatWindowViewModel.kt:18-35,97-111,159-181` 管尺寸与面板。`apps/android/src/main/java/com/kiyori/feature/floating/ui/window/components/FloatingChatWindowInputControls.kt:241-249` 走 CHAT，非语音回执 |
| ui/fullscreen | 9 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/FloatingFullscreenMode.kt:19-22` 委托屏幕。按住、通话和唤醒自动进入最终汇至同一个 startListening 调用点 |
| voice | 4 | 操作串行、识别管理、分句累积、文本回声判定各一文件。17 项测试按此顺序为 6、6、2、3 |
| ui/screenocr 与 ui/pet | 2 + 1 | SCREEN_OCR 和 RESULT_DISPLAY 各有独立呈现分支。没有新增语音管理器或有效启录点，形象算法不展开 |

**窗口和服务。** `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:238,288-295,816` 使用 FLOATING 核心，`apps/android/src/main/java/com/kiyori/runtime/api/chat/ChatRuntimeHolder.kt:48-59` 将其设为 LOCAL_ONLY，与 MAIN 共享准入协调器。切主应用的全局选择本身不足以证明悬浮会话变化。窗口管理器在 `apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:293-309` 传入模式、发送、取消、服务和窗口状态。`apps/android/src/main/java/com/kiyori/feature/floating/FloatContext.kt:57-82,99-125,148-149` 以服务、窗口、密度、作用域记忆对象，SideEffect 更新回调和模式。临时隐藏见 `apps/android/src/main/java/com/kiyori/runtime/tools/ToolRegistrationSupport.kt:20-33` 和 `apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:337-349`，永久拆除在同文件 196-209 显式销毁组合。不能把工具临时隐藏当挂断。

**两个管理器实例化位置，只有一个启录点。** `apps/android/src/main/java/com/kiyori/feature/floating/ui/ball/SiriBall.kt:69-114,290-320` 有结果收集和发送闭包，但长按启录、松手结束及 StateLoading 赋值均已注释。有效点击只转给外层。未见独立球 ViewModel 负责录音，不能凭两处 collector 推出双发。`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:131-135,262-276,753-771` 分别处理自动进入、识别流和按住/通话。`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:492-515,518-543,684-701` 汇入同一个管理器。

**分句与整句。** `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechService.kt:32-36,50-54` 暴露文字、final、置信度与状态流。抽查三种发布次序。① `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSpeechProvider.kt:361-371,406-416` 模型端点可在连续录音中产生分句 final，停止排空再给最终值。② `apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordedSpeechProvider.kt:48-54,65-83` 重置结果，可发布局部文字，确认文字后才 IDLE。③ `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:361-371` 成功写 final 再 IDLE，异常走 ERROR。未逐服务验证协议或可达率。

**已有防重复措施。** `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechTranscriptAccumulator.kt:5-20` 修订替换 partial，非空 final 追加，空 final 清局部而保留已确认句。`apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:333-375,398-415,453-494` 静默只请求停止，等待 stop 后才取 finalText。取消先撤资格，完成前清两个活动标志，重复停止和完成后迟到帧通常无效。lastHandledResult 只避免再次取相同尾值，无法充当分句身份。不能全局按文字判重，连续两次说相同的话仍可合法。现有 `apps/android/src/test/java/com/kiyori/feature/floating/voice/SpeechInteractionManagerTest.kt:54-104,135-164` 覆盖修订、停止中分句、取消后迟到、自动结束和空结果，未验证会话、动画及核心受理。

<a id="cause"></a>

## 3. 制度性与根因诊断

1. **会话选择发生在三个时刻。** 录音时没有随话语冻结本地选择。结果进入提交函数才取第一次 chatId，附件挂起后再比对。兼容服务随后排入主线程，协调器开始接单才读取 requestedChatId。若到第三个时刻后才换本地会话，协调器会拒绝隐式后台发送。这条反证把误投风险限定在前两段间隙。
2. **三层的“完成”不同。** 模型确认分句、管理器结束本次录音、消息核心受理一个回合互不等价。UI 的 Unit 回调抹掉 Busy 和 Rejected，随后观察当前聊天是否变忙，用 4.5 秒未见忙态推定可恢复采集。短回合、别的回合和准备阶段都能使这种推断失准。
3. **资源释放和业务资格并非同时发生。** 操作队列按管理器对象排他。新宿主交接有保护，同一管理器两次录音仍共用身份。页面退出的清理晚于模式切换，手动暂停也可能早于问候等待或插话协程结束。每次异步返回都应重查当次意图。
4. **同一结果有三条输入路径。** 屏幕 collector 经全屏外放检查，服务 IDLE 观察和手动停止取值直接进管理器。三秒超时还会根据当前快照决定是否结束。文本指纹只覆盖一定时间和相似度，无法表达外放期间整帧拒绝的策略。

<a id="findings"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（path:line） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F88-01 | P1 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:451-466`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:125-142,255-266,861-887`、`apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:687-703` | A 录音中或等 final 时建 B，旧语音可能按 B 的会话准备和提交。UI 复核后服务再排队还有一次错选机会 | 选择绑定过晚且未传至受理入口。62-C、83-C、88-B → V88-01/02 | 高 | R48-02/03/05 |
| F88-02 | P1 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:818-849,860-865,884-899`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:867-890,1128-1139` | 消息核心返回 Busy 时，本轮文字已清或编辑框已退出，界面还会进入思考与恢复等待。准备期间再到的确认文字直接返回 | 调用返回代替受理结果。62-C、88-B → V88-02/03 | 高 | R48-02/03 |
| F88-03 | P1 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:211-252,492-504,524-538,585-596`、`apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:706-711` | 问候或插话等待后即使已暂停仍可能重新请求录音。插话先取消一次，重启时若又见流中消息还会按届时当前会话取消 | 挂起续体无用户意图修订，取消无目标轮次。62-C、88-B → V88-04/08 | 高 | R48-02/03 |
| F88-04 | P1 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:128-141,620-641`、`apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:245-260,358-374,453-464` | 外放或尾音窗拒收的 final 若仍是服务快照，自动结束或停止确认可重新读入，不相似的文字可继续触发发送 | 服务快照绕过全屏帧准入。88-A、62-C → V88-05/08 | 中 | R48-02/03 |
| F88-05 | P2 | `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:63-77,176-200,348-362`、`apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechCaptureOperations.kt:28-41` | 按住松手后首句仍在处理，再次按住可重置文字并取消首个停止任务。前次等待者只比同一个对象和处理标志 | 窗口身份不能区别同实例两次录音。88-A、62-C → V88-06 | 中 | R48-02 |
| F88-06 | P2 | `apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:681-697,738-745`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:353-356,493-519`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:704-715,875-886,1046-1054` | 模式切离后若旧组合仍在退场，已返回的终帧或附件准备可能继续提交。相同 context 下换宿主引用也未纳入 VM 键 | 以组合释放代替模式失效。83-C、62-C、88-C → V88-07/08 | 中 | R48-02/05 |

**F88-01 的两处间隙。** `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:976-994,1098-1110,1131-1144` 异步创建，锁内比对原选择后才在本地选择新聊天。点击回调随即调用 onNewChatStarted，清的是播报与恢复任务，录音中和处理中不停止。若 B 先选中，随后 A 的确认文字进入 submitVoiceMessage，默认 isDraftCurrent 为真，采集前后两次读到的都是 B。反向次序若准备中 A 变 B，879 行能阻断发送，但 onFailure 还可能把 A 的文字带到当前编辑框。再往后，`apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:97,691-697` 由 Main 协程仅传类型和正文。若复核后、该协程调用核心前才换 B，`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:770-776,805-813,1097-1110` 取 B 为 requestedChatId。若核心已取 A 再换 B，则会拒绝。选中未变的正常路径不受此判断影响。

**F88-02 的负例。** 先让已有回合或压缩占用，局部提交函数在第 886 行返回后执行 onSubmitted。编辑发送清 editableText，键盘发送清正文与选择，语音自动发送的管理器还在 `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:482-493` 清转写。后到的 Busy 不能进入异常捕获。实际可用的三态见 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:18-25,54-58`。这不证明底层接受了两次请求，风险在界面丢失一次输入和恢复时机失准。

**F88-03 的交错。** 唤醒已显示波形，问候播放结束、尾音等待尚未返回且 AI 空闲时，`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:684-691,1145-1146` 可走 toggleMicPause。此时无录音可停，暂停只写标志，醒来任务 538 行仍启录。界面相位在 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:166-179` 优先显示 PAUSED。插话的 join 后也只检查波形与录音状态；若期间换轮，startVoiceCapture 根据消息末项再触发无参取消。`apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:395-405,410-425` 已提供按 ID 与预期轮次取消，两个入口对群编排的行为不同，不可机械替换。另有 269-278 行无声恢复已经重查暂停，可作正例。

**F88-04 的可区分输入。** 让同一录音在外放尾音窗内得到不匹配指纹的非空 final，先跑屏幕收集者再跑 IDLE 观察者。第一处会 return，第二处却因 lastHandledResult 未记该值而直接接纳。即便先到的是 IDLE，仍未走屏幕检查。`apps/android/src/main/java/com/kiyori/feature/floating/voice/VoiceEchoTextGuard.kt:12-16,48-73` 的 6 秒历史、1.8 秒尾窗和相似度只对命中内容生效。完全相同的问候可被最后一道检查挡住，不能据此断言现场发生回声循环。三秒超时 457-458 行直接终结已确认文本，并不自动把 partial 转正，亦需核当前快照是否获准。

**F88-05 的连续按住。** `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/BottomControlBar.kt:358-370,417-454` 空输入长按启录，松手根据取消区域停止，指针异常退出有 finally。传入 userMessage 的是键盘 inputText，转写处理中仍可为空。首句普通停止把 isRecording 置假，第二次 start 只查该标志，清处理状态和累积并取消 previous。首句被中断有明确控制流，旧 join 恰逢新处理阶段才会误用新状态，发生频率待测。异实例旧清理在 `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechCaptureOperations.kt:50-60` 有所有者检查。

**F88-06 的边界。** 关闭按钮显式 cleanup，按下窗口或语音球按钮只请求换模式。AnimatedContent 允许旧全屏继续存在至退出完成，若已切模式却尚未 dispose，准备完成条件未看窗口当前模式。减弱动画的 snap 缩短间隙。另有 `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:763-765` 直接设置模式，不能只包两个点击回调。宿主切换能否复用相同组合需设备验证，未把每次旋转都算成复用。

<a id="orders"></a>

## 5. 分阶段打磨与重构方案

以 [50](50_synthesis_execution_work_orders.md) 第 5、6 章逐路径查 W 与保护面，再检已归档后续各篇第 5 章。88-A/B/C 以下四个路径无既有写锁，两份新测试尚不存在。阶段是合入顺序，同一持有人在后段复用其文件。所有代码仅为后续建议。

| 唯一工单与负责人 | 互斥写集或交接对象 | 对应发现和验收 |
| --- | --- | --- |
| 88-A 语音交互维护人 | 独占 `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt`、`apps/android/src/test/java/com/kiyori/feature/floating/voice/SpeechInteractionManagerTest.kt`。含 87 到该文件的播放接线 | F88-04/05 → V88-05/06/08 |
| 88-B 语音交接单测维护人 | 仅拟增 `apps/android/src/test/java/com/kiyori/feature/floating/FloatingVoiceHandoffTest.kt`，复用假引擎与可控回执，不复制业务决策 | F88-01/02/03 → V88-01/02/03/04 |
| 88-C 宿主验证维护人 | 仅拟增 `apps/android/src/androidTest/java/com/kiyori/feature/floating/FloatingVoiceHostTest.kt`，仅测试宿主、可控动画时钟与替身 | F88-06 及联验 → V88-07/08 |
| 原 62-C 悬浮窗口维护人 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt` 仍由 62-C 独写。交下面的语音差量和断言，不改附件归属、形象序号或日志方案 | F88-01 至 06 → V88-01 至 08 |
| 原 83-C 形象宿主维护人 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt` 只交新会话前置失效、宿主换代和离场断言。该文件全部接线由 83-C 决定并合并 | F88-01/06 → V88-01/07/08 |

### 阶段一　先区分每次录音和每一个结束信号

88-A 先以现有测试的 Engine、finish 和可挂起等待固定反例。保留 SpeechCaptureOperations 对共享设备的串行权。另在管理器内部为一次已接受的启动分配递增序号，沿用原 isRecording / isProcessingSpeech 表示阶段。开始前若上一轮仍在处理，明确返回忙态且不清空，不依赖第二次按压隐式取消首句。62-C 在尝试打断 AI 前先查能否接纳该手势，只有成功开始的按压能在释放时停止本轮。显式取消、清理同步使序号失效，随后才等待设备释放。

所有状态观察、停止等待、静默延时、超时都捕获本次序号。核心判据为 `owns(owner) && epoch == current && phaseAllows(event)`。录音启动前停止旧收集，新一轮服务重置结果后再接纳，禁止在准备阶段把前次 StateFlow 的值当新帧。若输入未能与本轮关联，报告未确认，不能给旧值套上读取时的新序号。62-C 提供现行耳机、外放、尾音和指纹判定，88-A 使屏幕、IDLE、主动 stop 与超时复读共用同一入口。对本轮被拒的终帧保留拒绝结论，尾窗过后不可因重读而放行。确认分句与结束录音分别处理，消费末值一次，先封闭本轮再回调。维持合法重复分句，不给连续流增加全局文字去重。失败回撤此阶段的收集与准入调整，保持取消优先，未核实的结果不提交。

### 阶段二　由原持有人把会话与受理连起来

- 62-C 按开始录音时的服务引用、窗口引用、模式有效期、本地 chatId 和本次序号绑定输入。新聊天请求先撤旧话语、待发送准备及插话恢复，再沿 `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:461-475` 已有创建入口等稳定 ID，确认仍为本地当前选择后才按原通话意图恢复。若已被其他选择替代，不强切回来。普通切换也撤旧代，A→B→A 不能靠 ID 相等复活。无会话且未发生切换的原首次发送继续走核心已有新建分支，禁止把空 ID 当任意目标。
- 同一绑定在确认文字到达、触发关键词采集前、各挂起点之后、发送及写回编辑框前比对。复用 62-C 已有附件暂存与草稿修订，失败只更新仍属原会话的输入。83-C 的验收条件为服务或窗口变化时旧语音效果停止，实际模式离开 FULLSCREEN 时立即失去提交权，旧 dispose 只退自己的资源。直接读窗口当前模式，不能只等 SideEffect 或退出动画。换宿主后收集、初始化和清理要指向同一个 VM，不以形象模型变化作为重建依据。临时隐藏照旧。
- 62-C 在同一主线程无挂起区间完成最后复核与现有 `service.getChatCore().submitUserMessage(promptFunctionType = VOICE, messageTextOverride = text)` 的调用，保持当前前台隐式选择语义，保留 62-C 冻结的本轮附件。该路径替换原全屏 VOICE 的 Unit 转发，严禁再并发调用原 send。接口见 `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:331-364`。不靠强塞 chatIdOverride 将已切走会话转换成可后台发送。兼容回调、窗口 CHAT 和球点击均原样保留。向 63-C 的 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt` 与 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt` 只交隐式选择和群聊断言。
- 持有准备资格至本次 deferred 结算。仅 Accepted 且回执目标正确才消费匹配的旧稿，按 receipt 的终态恢复采集，仍等现有播放结束与尾窗。Busy 或明确拒绝使用原失败提示和编辑态，保留新编辑，禁止改变新聊天。失联或取消等待只撤本地展示，不能把已进入核心的提交假设为未发，不能自动重投。新输入在准备期间必须得到明确忙态。失败回滚先撤消费者与替身接线，再撤生产差量，已交核心的请求只查原回执。

### 阶段三　关闭旧插话与播放交接窗口

62-C 为唤醒进入、手动打断和自动恢复共用本次通话的意图修订。暂停、切键盘、离场、换会话均同步作废旧恢复。问候返回、stop 完成和尾窗结束后复核当前绑定、未暂停、未准备、无更新回合及录音空闲。把自动恢复和用户主动插话分开，自动恢复不能取消消息。主动插话一次固定本地 chatId 与可见回合，普通回合复用 `cancelMessage(chatId, expectedTurnId)`，不能在后续 start 中再次取消。群编排和总结停止保留原核心语义，交 63-C、W020 验明所指轮次才允许取消。目标已换或无法证明时显示现有忙态，不取消新轮。保留正常通话手动打断。

87-B 独持 `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt` 与 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt`，W052 持 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt`。仅 88-A 合入 87 提供的管理器 506-556 行差量，按同一批服务实例与播放代在同一裁决区内判断排队和停止，等待句子播放在区外。旧浮窗撤销只能释放自己，禁止动态重取新实例去停文档或聊天的新播放。该联验不计新的合成发现。联动回滚先撤各消费端接线，排空旧播放与采集，再由 87-B 退服务差量。禁止旧请求重播、复录或清库。

<a id="limits"></a>

## 6. 兼容性、风险与红线核对表

| 条款 | 必须保持 | 终止条件 |
| --- | --- | --- |
| R48-01/04/05 | 自有 0.1.0/1、com.kiyori、既有 namespace、组件、历史路由、偏好、AIDL/JNI、协议与兼容入口冻结。FloatingChatService 只读 | 不改注册和服务签名，不动 reader 对 app 隔离、Nightmare 原执行器和命名空间、WebToApp 上游、来源锁或独立 shell。terminal 只核父仓引用 |
| R48-02/03 | 窗口管模式，采集操作管设备，管理器管本轮分句，原核心管聊天与受理。无声、取消、拒绝、未知各走原可见状态或撤销 | 多写者、暗换服务、重发、自动替用户确认、插话取消新轮或延时默认成功均阻断 |
| R48-06/07 | 不增加录音、草稿、识别正文的持久副本或日志。历史库、ObjectBox 版本与 UID 备份、旧选择与离线导入不动 | 本机忽略输入缺失仅为前提未满足，不据此删除、联网补齐、改模型或迁移数据 |
| R48-08/09/10 | 双语 README、许可、历史证据、测试夹具和工具链原样保留。仅本地合成文本与假服务，设备另授权 | 无法隔离真实数据、重复写锁、已受理状态不明时停止有副作用的步骤，保留待验项 |

<a id="guards"></a>

## 7. 防退化制度与自动化守卫设计

- 88-A 在假时钟上分别推进服务状态、结果、停止返回和超时。每轮计接受分句、终结、提交调用三种次数。合法两句同文要保留两句，终帧重读不得产生第二次发送。空 final 与仅 partial、已确认首句加空尾句、ERROR 与主动取消必须分别断言。
- 88-B 用可挂起的创建、附件和受理替身在相邻两步间换 A/B，按真实核心接收目标断言。不得只断言 UI 回调发生。断言旧稿清除次数不超过其匹配受理数，未知结局的自动重投为零。插话对原轮最多取消一次，对非目标轮为零。
- 88-C 在测试宿主冻结动画，分开观察目标模式、旧组合生命周期和管理器调用数。只记录合成事件编号、相位、归属是否匹配与次数。用预先被拒的帧、迟到的旧 stop 和新文档播放作为反例，避免同时改两端后相互遮蔽失败。门禁接受现有 Gradle 对应测试报告的实际用例计数，过滤器未命中、跳过、缺设备或无断言均不能销项。

<a id="pending"></a>

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。命令从产品仓根发起，前提为获授权、本地 Android 工具链和依赖完整。88-B、88-C 的两个测试类及 88-A 的新增方法尚不存在，须由对应持有人先建。设备项仅限获许可的隔离测试机、测试宿主与假采集、假播放，不接真实服务。

| 编号 | 状态 | 前提与建议命令 | 样本、通过与失败判据 |
| --- | --- | --- | --- |
| V88-01 | verification_pending | F88-01，88-B 与 62-C、83-C 接好选择屏障后 `.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingVoiceHandoffTest.selection*"` | A 录音中、等 final、准备中各建 B，另做 A→B→A 和首次无会话。通过为旧结果零发送、不进 B 编辑框，稳定 A 或正常首发仅一次。错投、抢回或重复创建失败 |
| V88-02 | verification_pending | F88-01/02，88-B 等 63-C 协调替身就绪后 `.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingVoiceHandoffTest.admission*"` | 最后复核前及 requestedChatId 冻结后切 B、受理后再切 B。前两种不得投 B，后一种只留原 A 回执。显式后台改投、迟到清 B 或双通道发送均失败 |
| V88-03 | verification_pending | F88-02，88-B 注入受理四种结局后 `.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingVoiceHandoffTest.receipt*"` | 自动终帧、编辑稿、键盘稿遇 Accepted、Busy、Rejected、等待取消，另在准备中输入。只清匹配已受理稿，忙和拒绝明确可见，未知不重投。提前清空、误显已受理或抹新稿失败 |
| V88-04 | verification_pending | F88-03，88-B 假播放与轮次屏障可用后 `.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingVoiceHandoffTest.interrupt*"` | 问候尾窗暂停、插话等待时换轮或切键盘、正常主动打断、群聊替身。暂停后零启录，旧意图零取消新轮，正常一次恢复，原目标至多取消一次。任一越界失败 |
| V88-05 | verification_pending | F88-04，88-A 扩展既有假引擎后 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechInteractionManagerTest" --tests "*VoiceEchoTextGuardTest"` | 外放与耳机、尾窗内外、相似和不同文字，交换 collector、IDLE、stop 顺序，再推进三秒。被拒帧始终零提交，窗外正常 final 一次。快照复活或误吞合法输入失败 |
| V88-06 | verification_pending | F88-05，88-A 加连续按压场景后 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechInteractionManagerTest" --tests "*SpeechCaptureOperationsTest" --tests "*SpeechTranscriptAccumulatorTest"` | 首停挂起再按、显式取消后重开、异实例交接、修订及同文两句、空尾与错误。通过为忙时保首句，旧等待不碰新轮，合法两句各保留且整轮只投一次。partial 提升、重复或污染失败 |
| V88-07 | verification_pending | F88-06，88-C 拟建测试宿主就绪后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.floating.FloatingVoiceHostTest#modeExit"` | 全屏到 WINDOW、VOICE_BALL、OCR，普通与减弱动画，直接换模式、临时隐藏、换宿主和关闭。通过为切离后旧终帧零投递，临时隐藏不等于拆除，球点击只转模式。旧组合继续发或重建双收失败 |
| V88-08 | verification_pending | F88-03/04/06 与 87-B、W052，88-C 接好同批播放替身后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.floating.FloatingVoiceHostTest#playbackHandoff"` | 浮窗排队后文档或聊天取得新播放，迟到旧停止、插话和终帧交错。通过为只停止原代，未授权帧零提交，正常复听一次。停新播放、跨代入队或旧轮复录失败 |

### 可核验源码摘录

#### F88-01 · onNewChatStarted 的录音分支

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:261-266`

```kotlin
        stopCurrentTtsPlayback()
        voiceErrorMessage = null
        cancelPendingVoiceCaptureResume()
        if (isWaveActive && !isMicPaused && !speechManager.isRecording && !speechManager.isProcessingSpeech) {
            startVoiceCapture(autoEndOnSilence = true)
        }
```

此处只在没有录音与处理时重新启动。需单独验证换会话时仍在途的语音。

#### F88-01 · submitVoiceMessage 的第一次会话取样

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:868-871`

```kotlin
        isPreparingMessage = true
        val chatId = service.getChatCore().currentChatId.value
        aiMessage = context.getString(R.string.floating_message_preparing)
        prepareMessageJob = coroutineScope.launch {
```

到达这里时语音已识别完成。即使此后准备期内选择不变，也无法独立证明录音始于该聊天。

#### F88-01 · FloatingChatService.onSendMessage 的委托参数

`apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:694-697`

```kotlin
                chatCore.sendUserMessage(
                    promptFunctionType = promptType,
                    messageTextOverride = message
                )
```

服务协程仅转发类型和正文。保持该兼容入口不变，在全屏既有调用者中缩短最终校验至核心接收的间隔。

#### F88-02 · submitVoiceMessage 消费输入的次序

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:885-889`

```kotlin
                prepareVoiceCaptureForAiTurn()
                send(text, PromptFunctionType.VOICE)
                onSubmitted()
                aiMessage = context.getString(R.string.floating_thinking)
                awaitAiTurnAndResumeVoiceCapture()
```

回调返回即执行消费，并进入等待。通过条件为收到匹配的 Accepted 才允许清原稿。

#### F88-02 · sendMessageInternal 的 Busy 结果

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1135-1138`

```kotlin
            submissionDeferred?.complete(
                ChatTurnSubmissionResult.Busy(chatId, messageProcessingDelegate.getActiveTurnId(chatId))
            )
            return
```

这里正常返回忙态，不触发调用者的异常分支。必须观察本次受理结果。

#### F88-03 · interruptAiAndListen 等待后的启录条件

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:246-251`

```kotlin
        coroutineScope.launch {
            stopCurrentTtsPlayback()
            speechManager.stopSpeaking().join()
            if (isWaveActive && !speechManager.isRecording && !speechManager.isProcessingSpeech) {
                startVoiceCapture(autoEndOnSilence = true)
            }
```

等待返回后只看波形与采集状态。应使随后到达的暂停、换轮或离场优先。

#### F88-03 · enterWaveMode 的问候续体

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:536-539`

```kotlin
            playWakeGreetingIfNeeded(wakeLaunched)

            startVoiceCapture(autoEndOnSilence = true)
            if (waveModeAutoTimeoutEnabled) {
```

问候可挂起，返回后直接开始采集。检查尾窗内点暂停后是否仍有启动请求。

#### F88-04 · handleRecognitionResult 的外放门控

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:626-631`

```kotlin
            if (!headsetConnected && (ttsActive || now < suppressRecognitionUntilMs)) {
                return
            }
            if (headsetConnected && now < suppressRecognitionUntilMs) {
                return
            }
```

外放与耳机有不同首要条件。在屏幕入口被拒的帧不能在别处直接交给累积器。

#### F88-04 · stopListening 复读服务快照

`apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:370-374`

```kotlin
                        val final = speechService.recognitionResultFlow.value
                        if (speechService.currentState == SpeechService.RecognitionState.IDLE && final.isFinal) {
                            if (lastHandledResult != (final.text to true)) handleRecognitionResult(final.text, true)
                            else finalizeSpeechInput()
                        } else startFallbackTimeout()
```

管理器直接处理未记入 lastHandledResult 的尾值。应与 IDLE 观察、屏幕收集共用帧准入判据。

#### F88-05 · startListening 的入口保护

`apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:176-180`

```kotlin
    fun startListening(
        onStartFailure: ((String) -> Unit)? = null,
        autoEndOnSilence: Boolean = false,
    ) {
        if (isRecording) return
```

上一句松手进入处理后 isRecording 为假。第二次按压需在重置文字之前区分处理中与空闲。

#### F88-05 · SpeechCaptureOperations.start 判断交接

`apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechCaptureOperations.kt:28-32`

```kotlin
        val needsHandoff = activeOwner != null && activeOwner !== owner
        activeOwner = owner
        val previous = operation
        previous?.cancel()
        return scope.launch(start = CoroutineStart.UNDISPATCHED) {
```

同一 owner 再次启动也取消前一操作。窗口间的顺序保护不负责标识同窗口的录音轮次。

#### F88-06 · FloatingFullscreenMode 的退场清理

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:353-357`

```kotlin
    DisposableEffect(Unit) {
        onDispose {
            viewModel.cleanup()
        }
    }
```

现有释放覆盖真正离开组合的路径。验收要在目标模式已改变且旧组合尚未离开的时段送达终帧。

#### F88-06 · submitVoiceMessage 复核准备结果

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:879-883`

```kotlin
                if (floatContext.chatService !== service || service.getChatCore().currentChatId.value != chatId || !isDraftCurrent()) {
                    onFailure()
                    aiMessage = context.getString(R.string.floating_message_draft_changed)
                    return@launch
                }
```

服务、会话和草稿有复核，当前模式没有参与。原 VM 的服务引用未变也可能已经退场。
