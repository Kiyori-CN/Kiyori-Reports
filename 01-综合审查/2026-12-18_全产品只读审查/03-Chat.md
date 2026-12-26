# 03　对话草稿、发送队列和历史

> 基线 `4ea5240df`。研究范围是主聊天两种输入风格、草稿到发送、历史读回、引用、摘要与队列。路径中的挂起点来自源码，未对真实聊天执行任何消息操作。文中所有例子均为合成用例。

## 最值得复现的一条路径

1. 在 A 选一条消息作为「回复」，再选文件 a.txt，输入「只看附件第 4 段」，不要发送。
2. 切到 B 输入「继续」。分别核对输入框、附件条、回复条和最终准备好的请求内容。再切回 A 核对草稿。
3. 给 A 的历史修复加一个可控挂起点，按发送，挂起后切 B，给 B 选 b.txt，再放行。让 B 的历史恰好达到摘要条件。
4. 断言 A 的内容不会包含 b.txt 或 B 的摘要材料，B 的新输入不被 A 的后续清理消费。对已受理和未受理分别检查，**不能只看聊天气泡**。

步骤 1–2 检验持有方式，步骤 3–4 检验一次发送内部的时序。两类问题需要各自解决。

## 草稿的归属与冻结

### CHAT-01 · P1 · 静态确认 · 只有正文草稿按对话切换，附件和回复仍由同一窗口共享

**影响** 在 A 选好材料后切 B，B 的下一次手动发送可能包含 A 的材料或引用。用户可能在给另一位角色、另一个模型或工作区发消息时才发现。实际发送仍取决于用户操作和输入路径。

**证据** Core 在选择变更时调用 `setActiveDraftChat`，以 chatId 存取 `TextFieldValue`。同一个 Core 只创建一份 `AttachmentDelegate`，列表没有 chatId。回复目标是 ViewModel 的单个 StateFlow。手动发送读取共享列表与 UI bridge。`resetAttachmentPanelState` 只折叠面板。现有「读取引用时仍在当前聊天」检查只能防止一部分迟到追加，无法隔离已在列表中的附件。

**建议** 沿用当前草稿持有者，以「窗口＋chatId」管理正文、选区、回复来源和附件描述的一份快照。附件委托负责复制及引用计数，显示当前草稿的投影。切换时整份切换，无对话时的初始草稿只交给其创建结果。不可用「切换即清空」处理，用户应能回来继续写。

**验收** A/B 各有正文、不同文件、相同文件名但来源不同、不同回复对象。A→B→A、两个窗口、删 A、重进 B，逐一核对显示与假发送端收到的内容。保存未发送草稿时不复制大文件或过期 URI。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:112-116,166-182,296-308` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:859-905` · `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:253-254,291-316,874-886` · `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:191-192,583-610,2419-2423,3958-3966` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:762-771,903-905`

### CHAT-02 · P1 · 条件风险 · 手动发送把一次草稿拆成不同时间读取

**影响** 在点击发送和真正受理之间更改附件，可能形成旧正文配新文件。若切换对话，还会把原会话 ID 与另一个会话的材料组合在一起。附件准备越慢、历史越长，越值得优先复现。

**证据** UI 会在输入插件返回后检查 chatId、正文、附件和回复是否仍匹配，这是有效保护。但之后调用无参数的 `sendUserMessage`。协调层先取正文和回复，再挂起修复历史，之后才读附件。`shouldReadComposerState` 由挂起前计算，之后不重新校验。受理后的比较只决定清除哪份内容，不能纠正已经取错的内容。

**建议** 在提交插件确认后构造不可变的候选输入，包含目标、草稿版本、正文、附件 ID 和引用版本。冻结输入与「是否为手动发送」分开传递，不能简单改用 override 导致群聊、回复与清理全部改义。受理成功只消费该版本，后续新增部分保留。

**验收** 在 `repairAssistantReplayHistory` 前后插入屏障，分别替换、删除、追加材料、切换聊天、输入相同文本但不同附件。请求只能等于点击版本，或明确终止并保留新草稿。上游插件处理期间的现有保护也须继续通过。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2323-2363,2378-2414` · `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1660-1667` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:762-805,887-905,991-1036` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:419-429` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:1801-1816`

### CHAT-03 · P1 · 条件风险 · 自动摘要可把 A 的身份与 B 的历史配成一个请求

**影响** 即使最终数据库拒绝过期摘要，生成阶段仍有机会拿到错误会话的材料。若使用远程摘要服务，此问题须在发出请求之前阻止。此处未观察真实外发。

**证据** 目标 chatId 在发送准备开头取得，后续 `getCurrentRuntimeChatHistorySnapshot` 重新读当前窗口的 `_currentChatId`。两次读取之间有多次挂起。生成计划时传 `chatId=A` 与刚读取的 messages，通用 `ChatMessage` 无来源 chatId。计划器验证顺序、边界和重放，但不具备逐条验证来源的信息。`summarizeMemoryWithUsage` 使用 sourceMessages 和 originalChatId，内容摘要及身份的提交检查发生在生成之后。

**建议** 统一走 `getRuntimeChatHistoryForCompaction(chatId)` 等显式目标且异常可见的入口，让仓储返回「chatId＋版本＋消息」整体。建计划、选路由和开始模型调用均核对同一来源；保留现有提交时的范围摘要校验。对话切换是否允许原会话继续由既有规则决定，数据不能换源。

**验收** A/B 各放唯一标记和不同模型，A 准备期间切 B，强制消息数或令牌触发摘要。用假摘要服务截获第一次输入，严禁出现 B 标记。提交阶段另测编辑、路由改变和过期版本。只断言最终 Room 未写入不足以通过。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:762-790,1039-1066,2258-2296,2303-2331,2410-2436` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:413-417,441-444` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatMessage.kt:10-45` · `apps/android/src/main/java/com/kiyori/runtime/chat/ConversationCompactionContract.kt:161-186,201-242,248-271`

### CHAT-04 · P1 · 条件风险 · 普通文件的异步完成没有草稿归属检查

**影响** 在 A 选较大的文件，复制过程中换到 B，完成通知和文件条可能出现在 B。两个文件并行导入时，先完成的一项还可提前结束准备提示。

**证据** 普通路径开始时记下 chatId 用于处理状态，复制在 IO 执行，完成直接 `appendAttachment`。外层异常分支又读取当时的当前 ID。对比历史引用路径在格式化完成后有 `stillValid` 判断。状态设置器对正在生成的聊天有终态保护，因此不能断言所有新回合都会被覆盖；附件之间没有同类操作身份。

**建议** 在选择文件时生成草稿所属 ID 和导入任务 ID。复制只产出候选，提交由草稿持有者验证并追加，取消、删除、失效时按所有权清理本次临时文件。处理进度按任务计数。异常分支单独传播 CancellationException，失败显示文件名和可恢复原因。

**验收** 以受控输入流先后阻塞两次复制，先完成第二次，切走、删除原对话、取消选择、存储空间不足。核对附件清单、临时副本数量、提示归属以及最后一个任务结束前的忙碌状态。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1942-1971,1990-2006` · `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:398-405,448-478,702-726` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:509-528`

## 队列与合并发送

### CHAT-05 · P1 · 静态确认 · 加入队列只带走文字，插件却读取此刻的附件数量

**影响** 一边等回复一边给下一问附图并写「图中哪一项错了」，排队后 AI 只收到文字。附件留在输入区，有被后续请求带走的可能。引用回复也未进入队列项。

**证据** Agent 与 Classic 在处理中只看是否有正文决定显示入队按钮。入队只写 id 与 trim 后的 text，随后清文字。队列 Hook 用当前输入区的附件数构造上下文，最后走 `sendTextMessage` 的显式正文路径，`hasExplicitSubmission` 使协调器不读回复或共享附件。当前文案只说「已加入发送队列」，未说明限制。

**建议** 把排队项绑定到 CHAT-02 的冻结输入，让列表显示「1 个附件 · 回复某消息」，Hook、待发预览和真正发送使用同一快照。若第一轮只支持排队文本，入口遇附件或回复先明确告知并保留原草稿，不能默默拆开。文件失效时显示「请重新选择文件」。

**验收** 两个输入风格各试纯文本、文本＋图片、文本＋回复、纯附件、插件修改和附件失效。排队 A 后在输入框选 B，排队项的 Hook 看到 A，实际只发 A，B 保留。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:456-460,1203-1204` · `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:205-214,740-741` · `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2084-2107,2233-2244,2272-2288,2309-2321` · `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/PendingMessageQueueStore.kt:24-34` · `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1681-1694` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:762-769,903-905` · `apps/android/src/main/res/values/strings.xml:1850-1851`

### CHAT-06 · P1 · 静态确认 · 队列在知道是否受理前已经不可恢复

**影响** 某条消息从列表消失，插件得到 SUBMITTED，但协调层可能因为其他回合或压缩已占用而根本未提交。用户没有一条可以继续处理的记录。

**证据** 手动和自动发送都先 remove。`launchPendingQueueSubmission` 能在插件阻断和取消时还原，设计合理。但在 fire-and-forget 的 ViewModel 调用之前就 `markDispatched`，即使后续得到明确 Busy 也传不回 UI。普通发送同样在无受理结果时通知 SUBMITTED。现有交互契约明确要求未知结果不能恢复成未发状态，不能笼统地把任何异常都放回队列。

**建议** 在 ViewModel 内持有待提交、已受理、确认未发、结果待核对四种状态。用 `submitUserMessage` 返回的回执决定变更。只对能证明未执行的拒绝保留原 ID 和内容供用户处理；未知结果保持单独记录，不自动发送。插件若已消费则维持现有语义，调整通知时先核对第三方 Hook 协议兼容。

**验收** 输入插件挂起、消费、异常、返回空内容、另一入口抢先受理、Busy(0)、Rejected、拿到回执后 UI 消失。验证顺序、去重、通知次数和请求计数。任何未知提交不得自动重放。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/PendingQueueSubmission.kt:9-31` · `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2217-2231,2247-2292,2295-2305,2522-2527` · `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1681-1693` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:420-434,777-806` · `apps/android/src/test/java/com/kiyori/feature/chat/components/style/input/common/PendingQueueSubmissionTest.kt:14-75` · `docs/doc-src/contracts/ai_interaction.md:7-9`

### CHAT-07 · P2 · 条件风险 · 自动出队先消耗一次性信号，再等待 250 毫秒

**影响** 上一轮刚结束时用户切页、编辑队列或删除首项，剩下的项目可能停在空闲状态，需要再次手动点击。

**证据** `consumeAutoDequeueSignal` 根据 wasBlocked 从真到假决定是否出队，并同步更新为 false。`LaunchedEffect` 之后 delay 250 ms，键包括当前会话和队列长度。若此时键变，旧协程被取消；新协程在仍空闲时没有新的真到假边沿。已有跨聊天测试覆盖了消费前切换，未覆盖消费与真正移出之间的间隔。

**建议** 将去抖和原子领取放回同一队列所有者。等待期间保留资格，真正领取时重新核对队头、chatId、当前是否阻塞和手动压制标志。取消只交还未越过发送边界的资格，不因插件拒绝形成自动重试循环。

**验收** 使用虚拟时钟在 0、100、249、251 ms 删除首项或切换聊天后回来。两条、三条、同内容不同 ID，其他项只能在满足条件时出队一次。手动停止压制下一次自动发送的行为仍保留。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2295-2307` · `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/PendingMessageQueueStore.kt:71-93` · `apps/android/src/test/java/com/kiyori/feature/chat/viewmodel/PendingMessageQueueStoreTest.kt:32-54`

### CHAT-08 · P1 · 静态确认 · 点击编辑待发消息直接覆盖正在编写的草稿

**影响** 用户排好第一条后正在写第二条，点第一条的铅笔图标，第二条文字被替换。队列中的第一条也已被移除。原草稿的附件和回复可能与替换来的文字错配。

**证据** 两种布局各自实现了相同的 `removePendingQueueMessageById → updateUserMessage`，没有读取旧草稿、取消编辑或撤销步骤。更新会立即保存到当前聊天草稿。列表动作的实际触控槽有 48dp，这里的主要问题是动作语义与数据保持。

**建议** 在队列行原位编辑，保存时以同一 ID 更新、取消保留原文。若沿用主输入框，先显示「保留当前草稿并编辑待发消息」的明确操作，提供可恢复的返回路径。将 Agent/Classic 共享动作移到同一处，分别只展示。

**验收** D 是非空带附件的当前草稿，Q 是待发项。编辑 Q 后取消、保存、切换对话、系统返回、横竖屏变化。D 内容和附件始终可回到原处，Q 在保存前内容不变且位置稳定。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2508-2528,2586-2606` · `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/PendingMessageQueuePanel.kt:97-145,156-173` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:899-913`

### CHAT-09 · P1 · 条件风险 · 合并发送先删除最后一条可见消息，再尝试发送

**影响** 等待合并期间切走，历史可能留下没有启动回复的用户气泡；已删除触发消息后遇到 Busy 或离开页面，最后一句又可能丢失。文字相同无法证明是相同一条消息。

**证据** 合并缓冲由 `remember(currentChatId)` 持有，消息先写历史并清输入。延时结束后按最后一条的发送方与正文匹配，按时间戳走破坏性删除，再清本地列表，最后才调用没有回执的 `sendTextMessage`。关闭设置也会直接清缓冲。删除和重新发送之间没有原子性。

**建议** 合并批次移交给已有聊天服务，保存有序消息标识、目标和截止时间。最后一条作为已持久化输入交给本轮，参考群组已有输入的处理思路，避免先删后补。用户关闭合并功能时明示待处理项目，允许手动选择是否提交，未知结果不重发。

**验收** 输入「好」「好」，在等待中切走、旋转、取消、撤销最后一条、从其他入口提交、摘要冲突。历史中的两个标识各保留一次，批次最多得到一次真实受理；拒绝时最后一句仍可找到。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2071-2082,2154-2204,2389-2404` · `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1722-1758` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:370-379,1418-1433`

## 历史、来源和失败语义

### CHAT-10 · P1 · 条件风险 · 创建新对话时有两处无条件写当前选择

**影响** 用户刚建 A 又点 B，A 稍迟的准备工作完成后界面可能跳回 A。新建对话上下文、统计和实际选择也可能不一致。

**证据** 全局模式且 `setAsCurrentChat=true` 时，delegate 向仓储传 true，仓储创建后立即 `setCurrentChatId`。delegate 再做开场白、最多 500 ms 的列表观察，随后又无条件写入新 ID。普通切换已有 selectionMutex 与 `compareAndSetCurrentChatId`，新建流程未使用同一保护。500 ms 是等待上限，不是每次必定等待。

**建议** 仅保留一个选择提交点。创建负责返回稳定 ID，选择负责比较起点或关联请求版本。创建成功、选择被更新和加载失败分别报告。用户后来的明确选择优先；不要通过删除已创建对话来回滚选择失败。

**验收** 在开场白保存、列表观察两个位置挂起，期间通过另一入口选中 B。分别验证 A 创建一次、B 保持选中、A 的统计不会覆盖 B。检查本地浮窗模式不写全局选择。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1005-1025,1051-1104,1121-1167` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2667-2684,2981-3008`

### CHAT-11 · P1 · 条件风险 · 题库和插件创建草稿只等到任意新 ID，交接过早确认

**影响** 从题库问 AI 或用自然语言创建插件，等待期间如果用户点另一条历史记录，提示词可能写到那条记录。创建失败后待交接文本已被清空，等待也可能持续到下一次选择。

**证据** 两个入口写同一 `PendingChatDraftHandler` 的单个字符串。AI 页面调用异步 void 风格的 `createNewChatWithDraft` 后立即 clear。该函数触发异步新建，再等 `id != previousChatId` 的第一项。聊天历史委托已有直接返回新 ID 的函数。普通无当前对话的发送入口也在最多十次 100 ms 轮询后使用当时选择。

**建议** 交接对象包含 requestId、来源和文本，处理方拿到实际创建 ID 后定向写入它的草稿。成功后 compare-and-clear 原请求。若用户改选，提供「已为该问题创建对话 · 打开」。失败时保留入口重试，不能用任意下一条选择满足旧请求。

**验收** 创建失败、空聊天列表、迟到选择、两次同文本、题库和扩展快速连续交接。检查无错投、无旧请求清空新请求、无重复新建。无当前聊天时的手动发送同样基于真实创建结果。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankScreen.kt:346-359` · `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:242-245` · `apps/android/src/main/java/com/kiyori/app/ai/PendingChatDraftHandler.kt:6-16` · `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:564-572` · `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:783-800` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:984-1014,1103` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:434-449,529-568`

### CHAT-12 · P1 · 条件风险 · 运行态历史查询失败可被当作空历史继续请求

**影响** 已有对话在短暂读取错误时看起来像新对话，Agent 可能失去之前约定。失败发生在发送前修复之后才会落入这个窗口。当前审查未模拟数据库故障。

**证据** 发送前修复使用严格的 `loadRuntimeChatMessagesForCompaction`，这是正确路径。但随后实际构造请求时经另一入口 `loadRuntimeChatMessages`，捕获非取消异常后返回 emptyList，`prepareAssistantRequest` 赋给 state.chatHistory，随后传给 AIMessageManager。严格预检不能替后续读取担保。用于稳定窗口重算的函数也使用该读取。

**建议** 凡会影响模型实际输入的历史读取，使用显式失败的严格接口或带版本的数据结果。展示层可以呈现错误，但不能将失败当成成功读取的空列表。失败留存已保存的用户输入，恢复时根据回执和执行状态判断是否允许再次提交。

**验收** 第一遍修复读成功，第二遍装配请求故意抛错，断言 Provider 调用数为 0、失败可见且历史未清空。真正空会话正常发送，取消仍传播，变体缺失也不得被吞掉。

**位置** `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:1801-1807,4056-4092` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:413-417` · `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:218-224` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1726-1757,1903-1926`

### CHAT-13 · P2 · 静态确认 · 引用长对话时先取全量再截取，读取错误显示成无内容

**影响** 引用最终只有 16,000 个 UTF-16 码元，但准备成本随完整历史和变体增长。失败时用户看见「无内容」会误判来源。

**证据** ViewModel 调用无界的 `loadChatMessages(chatId)`，全量取实体、加载变体、组装消息，再交给引用构造器。后者预算用完后继续执行移除思考和搜索的清洗，以计入被省略的非空消息数。加载函数普通异常返回空列表，后续 formatted 为 null。DAO 已按 998 个时间戳分批查变体，这消除了单条 SQL 参数过多的问题，没有消除整份对象常驻。

**建议** 对选定变体按时间倒序分页，逐页生成、清洗和计数，内存只保留当前页和预算内尾部；若必须准确统计被省略消息，继续轻量分页或维护与可见投影一致的计数，不能直接拿总行数代替。明确区分读取失败、确实无可引用内容与目标已变化。

**验收** 使用 10、1,000、10,000 条合成历史，包含多变体、空白、思考、搜索、emoji 与超长单条。对比旧实现正确输入的逐字结果、被省略计数、峰值内存和取消延迟。故障注入必须显示「暂时无法读取这段对话」。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1990-2015` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:255-286,3150-3162,3165-3199` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatContentDao.kt:412-421` · `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:192-248,702-725` · `docs/doc-src/contracts/ai_execution.md:555`

## 一个可渐进实施的修复顺序

| 次序 | 开发切口 | 先保护哪个不变量 |
| --- | --- | --- |
| 1 | CHAT-01/02/03/04 | 文本、材料和摘要同源，发送前即成立 |
| 2 | CHAT-05/06/07/08/09 | 有明确标识和受理证据才消费输入，未知结果禁止重投 |
| 3 | CHAT-10/11 | 创建返回的 ID 决定草稿去向，新选择优先 |
| 4 | CHAT-12/13 | 数据失败可见，展示成本与请求语义分离 |

改造先围绕已有发送接口、队列存储和历史委托，不换 Provider、Room 标识或插件协议。UI 与回执测试可以先使用假的服务，验证通过后再做低速存储、切换窗口、键盘和真实流式现场。
