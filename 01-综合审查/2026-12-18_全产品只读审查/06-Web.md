# 06　网页聊天的输入、排队和历史阅读

基线 `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`，审阅 `apps/web-chat` 源码与 Android 桥。没有加载手机聊天、使用令牌或发送测试信息。[独立推演脚本](evidence/web_cases.py) 与 [合成样例](evidence/web_cases.json) 用于解释边界，不是浏览器交互实测。

## 最短复现和处理顺序

1. 让 A 的回答保持流式输出，输入“下一步看预算”，按主操作加入队列。随后直接点队列项的纸飞机。现有实现会删项且不启动新请求。
2. 在 A 选择一张图片，再选 B 并输入普通文字。检查图片区是否仍存在及下一次请求包含哪些附件。
3. 在一条从未发过消息的会话中制造明确拒绝。检查第一条本地气泡、输入框和错误分别是什么状态。
4. 从长聊天定位到很早的消息，再跳到最新，向上翻页。检查是否有一段消息被直接跨过。

## 写入、发送与恢复

### WEB-01 · P1 · 静态确认 · 流式回答期间点队列的发送按钮，会删掉尚未发送的消息

**影响** 用户点击一次，条目消失，对话没有新增请求。这里不依赖慢网、重复点击或模型异常。

**证据** 两种输入样式都把队列回调直接传到面板。面板的单项发送按钮未接收忙碌状态。`sendPendingQueueMessage` 先过滤掉该项，再调用 `sendPreparedMessage`。后者在 `isStreaming` 为真时立即返回，调用方不恢复条目。

**建议** 队列项采用待发、提交中、已受理、失败、结果待确认等明确状态。流式进行中保留条目，按钮给出“上一条回答结束后可发送”的原因。状态层仍须防重入，只有本条受理成功后才移除。

**验收** 分别在 Agent 和 Classic 样式下，生成中点击按钮、键盘激活、双击，原内容始终保留且无新请求。生成结束后仅有一次受理。拒绝和断线不误删。

**位置** `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1109-1118,1543-1557,1574-1585` · `apps/web-chat/src/ui/features/chat/components/style/input/common/PendingMessageQueuePanel.tsx:23-48` · `apps/web-chat/src/ui/features/chat/components/style/input/agent/AgentChatInputSection.tsx:810-819` · `apps/web-chat/src/ui/features/chat/components/style/input/classic/ClassicChatInputSection.tsx:104-113`

### WEB-02 · P1 · 静态确认 · 草稿按聊天保存文字，附件和队列却跨聊天共享

**影响** 用户从 A 切到 B，可能在 B 看到 A 的附件和队列。点队列发送时，目标由当前聊天决定。A 和 B 分属不同工作时，误发的后果尤其明显。

**证据** `activateChat` 只按 ID 保存和恢复字符串，附件和队列各是一个列表。队列项只有 `id/text`，加入时保留附件在面板，发送时传 `[]`。选择已有聊天的行仍接收 `onSelect`，禁用新建按钮没有限制这条选择路径。

**建议** 将正文、已选附件、上传中项目和队列归入同一聊天的草稿。项目需绑定原会话，跨会话移动要显式选择。排队应有附件快照或在不支持时明确阻止。聊天删除、切换账号和上传过期要有各自清理规则。

**验收** A 带图排队，切 B、选择另一份文件并返回 A。逐个检查草稿、队列、附件预览、实际请求 ID。编辑 A 的队列不能覆盖 B 内容。纯附件是否能排队须在两种样式一致表达。

**位置** `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:612-614,652-701,1120-1175,1388-1408,1543-1585` · `apps/web-chat/src/ui/features/chat/util/chatTypes.ts:226-231,315-318` · `apps/web-chat/src/ui/features/chat/components/ChatHistorySelector.tsx:1037-1054,1134-1153` · `apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx:197-220`

### WEB-03 · P1 · 静态确认 · 明确拒绝前已清空草稿，刷新成功又会清掉发送错误

**影响** 上传过期、会话繁忙、服务拒绝或连接中断后，用户可能只见空输入框。空会话里还可能残留用户乐观气泡，让人以为已发出。重发前难以知道服务是否接收。

**证据** `sendMessage` 先清正文和上传列表。发送会先插两条本地消息，错误事件只收尾助手占位、设置错误。随后 `finally` 拉取最新页，成功时 `setError(null)`，而最新页为空会原样返回旧消息。断流检测已会抛出“切勿盲目重复发送”，但它也走同一刷新路径。只有符合当前会话、令牌、请求代际等条件才会触发该刷新。

**建议** 为每次发送保存冻结的待确认消息。明确未受理给出“未发送，内容已保留”和编辑入口。结果未知显示“连接已断开，正在核对发送状态”，核对前不自动重发。刷新状态和发送状态独立。已受理用户消息用稳定标识对齐，避免靠本机时间删除临时气泡。

**验收** 首条消息与长会话分别覆盖 HTTP 拒绝、SSE Busy、未收到终态、刷新失败、刷新成功但空页、等待中用户另写下一稿。每种路径的通知、气泡、原始内容和重试条件可独立断言。

**位置** `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:323-336,437-467,865-872,1143-1165,1186-1249,1460-1469` · `apps/web-chat/src/ui/features/chat/util/chatApi.ts:30-34,537-541` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1236-1260` · `apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx:312`

### WEB-04 · P1 · 条件风险 · 停止键没有会话归属，创建首个聊天阶段还可能停不住

**影响** A 正在生成时切去 B，B 的输入区仍可能显示停止。点击会中止 A 的连接。没有当前聊天时首次发消息，若在创建过程中点击停止，后续仍可能启动消息请求。

**证据** 界面把全局 `isStreaming || isConnecting` 传成加载中，停止只调用 `streamAbortRef.current?.abort()` 并复位展示。发送先置流式状态，等待创建聊天之后才把控制器写入引用。停止不使 `sendGen` 失效。回调对当前聊天有检查，阻止了部分错写，但没有解开停止键与旧请求的绑定。普通加载会话时也可能根本没有流控制器。

**建议** 把“载入对话、正在创建、上传、等待受理、正在生成”拆开。以请求身份持有控制器和停止意图，早于第一个异步动作登记。切换后显示原聊天的任务标记，只在有对应动作时展示停止。已创建成功的空聊天保留真实结果，不擅自回删。

**验收** 初次建聊时在网络返回前停止，随后释放响应，消息请求数仍为零。A 生成时进入 B，按钮体现 B 的状态，明确停止 A 才中止 A。普通载入历史不显示不可用的停止动作。

**位置** `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:640-655,682-701,1109-1141,1165-1185,1229-1245,1471-1475` · `apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx:123-150,157-176` · `apps/web-chat/src/ui/features/chat/components/style/input/agent/AgentChatInputSection.tsx:741-744,794-805` · `apps/web-chat/src/ui/features/chat/components/style/input/classic/ClassicChatInputSection.tsx:72-75,88-99`

### WEB-05 · P1 · 条件风险 · 文件还在上传就能发正文，后到的附件会留给下一次发送

**影响** 用户刚选报告就输入“总结这一份”，模型可能只收到文字。稍后文件出现在下一稿，切换聊天还会改变它出现的位置。多选文件中最后一个失败，之前成功的几个也没有展示出来。

**证据** 上传标记 `isBusy` 和阶段，输入区的 `isLoading` 只取流式与连接状态。文件逐个上传到本地数组，等整批成功才合入共享列表。完成只比对令牌和上传代际，切换会话没有改变上传代际。另一批上传还会使前一批结果失效。发送只取当时的 `pendingUploads`。

**建议** 选中文件立即在原草稿展示带稳定 ID 的上传项，逐文件呈现完成、失败和重选。发送时检查所选文件全都可用，允许显式移除失败文件。并行度可保持现状，先修正归属和反馈。服务器临时文件过期要在界面可恢复。

**验收** A 多选三份，第一份成功、第二份失败、第三份尚未开始。在不同节点发送、切 B 和另选一批。已成功项不丢，失败项可恢复，未完成项不会默默缺席请求，也不会附在 B 的下一稿。

**位置** `apps/web-chat/src/ui/features/chat/components/AttachmentSelector.tsx:61-68,85-101` · `apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx:123-150,157-176,198` · `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:682-700,1411-1468` · `apps/web-chat/src/ui/features/chat/util/chatApi.ts:376-387`

### WEB-06 · P2 · 静态确认 · 编辑队列项会覆盖当前草稿，长消息又只显示一行

**影响** 用户刚写好一段补充说明，点铅笔想检查排队的内容，补充说明被替换，原队列条目也被删掉。单行省略使用户更容易为了读全文而误触编辑。

**证据** `editPendingQueueMessage` 在队列状态更新回调里直接写输入框，再过滤原项。更新函数同时产生第二份状态写入。样式强制单行且溢出省略，面板没有独立的展开全文操作。

**建议** 直接在原条目内展开编辑，保留“保存修改、取消”。点击正文即可展开全文。若要移回输入框，草稿非空时提供明确的替换或合并选择。保持列表更新函数无其他写入。

**验收** 有无正在编辑的草稿分别测试查看、修改、取消和切换对话。取消后两份内容及顺序都不变，确认修改仅更新目标队列项。

**位置** `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:673-679,1564-1571` · `apps/web-chat/src/ui/features/chat/components/style/input/common/PendingMessageQueuePanel.tsx:35-48` · `apps/web-chat/src/ui/features/chat/util/styles/chat-composer.css:159-184`

## 翻页、断流和渲染

### WEB-07 · P1 · 静态确认 · 分页请求被切换或定位作废后，加载标志可能永久为真

**影响** 在 A 点“加载更早的历史记录”后立即切换至 B，B 的同一按钮可能一直没有反应。旧请求没有污染新内容，但新请求也无法开始。这里的“永久”限当前挂载期间，显式清空令牌或重新挂载可重设。

**证据** 发起分页置加载标志为真，`finally` 只有代际仍匹配才置假。`activateChat` 会推进两边代际但没有重置两边加载标志。反向翻页、定位窗口也推进代际。下一次加载又会因 `isLoadingHistoryBefore/After` 提前返回。按钮看似可点，处理函数只做条件判断。

**建议** 加载状态绑定到当前会话、窗口、方向和请求标识，使用是否存在有效请求来派生。换窗口时一次性撤销旧请求并解除其加载显示。不要让迟到的旧 finally 抹掉新请求。

**验收** 分页未返回时切会话、定位、反向翻页，依次让旧请求先到或后到。B 能继续分页且同方向最多一个有效请求，旧请求无权改变 B 状态。按钮明确显示正在加载与不可操作。

**位置** `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:624-625,682-700,913-916,955-1029,1840-1865` · `apps/web-chat/src/ui/features/chat/components/ChatArea.tsx:229-242,277-289`

### WEB-08 · P1 · 静态确认 · 跳到最新会把不相邻的两段历史直接拼接

**影响** 用户在早期消息上定位，再回到最新，可能看到两段之间没有提示，且从两端翻页都无法补齐中间。造成阅读顺序误解，数据库本身未证明有丢失。

**证据** 最新页默认 24 条。合并保留所有早于新页首条且 ID 不重复的消息，不验证两个窗口是否衔接。随后把新页的前后标识套在整段合并结果上。旧页用整个数组第一条向前取，较新页用末条向后取。例中 `1–24` 和 `77–100` 合并后只有 48 条，中间 52 条不在这两个游标的外侧。数字为合成序号，实际定位窗口大小由服务端决定。

**建议** “跳到最新”使用独立的最新连续窗口，保留返回原定位的锚点。确需合并时仅合并有重叠或已被游标证明相邻的区间，否则显式放置可补齐的缺口。前后是否还有消息由合并后外缘决定。

**验收** 用 100 条与 1000 条的标号历史，覆盖无重叠、有一条重叠、完全文本重复但 ID 不同、跳转期间新增消息。逐项断言屏幕序列连续或存在可操作的缺口，翻页最终能到达所有消息。

**位置** `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:64,323-336,845-872,955-1039,1840-1865` · `apps/web-chat/src/ui/features/chat/components/ChatArea.tsx:104-116,301-340` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:825-894,938-975`

### WEB-09 · P2 · 条件风险 · 结构化消息末尾不是文本块时，后续文字可能暂时看不见

**影响** 工具卡片之后模型仍在输出正文，界面看起来像停住。较长结构化回答可能要等到最后一个完整消息事件才能看见后半段。

**证据** 服务端有结构化内容时按至少 350 ms 的间隔附快照，超过 256×1024 个字符停止附加。客户端始终追加 `content_raw`，有现存块且末块是文本才把增量补入末块。渲染器优先显示已有 `blocks`。所以“末块是工具或思考块”且新块尚未到达时，正文与渲染内容可能不同步。

**建议** 让完整快照携带版本和已覆盖的正文范围。快照之外设置单独的未解析尾部，不能盲目把未闭合协议片段当成普通文本。快照替换与最终消息都要能消除尾部，处理重试修订。

**验收** 回放“工具结束、连续纯文本、没有新结构化快照、终态”的序列，再测试长回答跨过阈值。两种气泡样式均及时显示有效尾文，最终正文没有重复，未闭合标签不作为用户内容闪现。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1330-1367,2120-2154,3133-3134` · `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:375-414` · `apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx:410-445` · `apps/web-chat/src/ui/features/chat/components/style/cursor/AiMessageComposable.tsx:29-33` · `apps/web-chat/src/ui/features/chat/components/style/bubble/BubbleAiMessageComposable.tsx:98-102,150-154`

### WEB-10 · P2 · 优化实验 · 未闭合的大事件每次收块都从头扫描分隔符

**影响** 单个最终消息较大、网络切得很碎时，界面主线程可能在等待最后一个事件时出现明显停顿。帧长度限制已经存在，仍有重复计算。

**证据** 每次 `pendingFrame + piece` 后将扫描点设回 0，缺少分隔符时又保存整个前缀。对一个未闭合的 8 Mi 字符 ASCII 样本按 4096 字符一块，累计扫描长度按等差数列为 8,594,128,896 个字符位置，约为单遍的 1024.5 倍。该数字是循环工作量推演，不能当作内存、耗时或真实生产输入。

**建议** 保存上次扫描边界，最多回看最长分隔符减一的尾缀。分块暂存，闭帧再合并。保留现有单帧上限、UTF-8 错误、缺终态与主动释放 reader 的行为。对照小帧普遍场景验证收益。

**验收** 用 1 KiB、4 KiB、16 KiB 分片回放同一组多行、跨块分隔符、单块多事件以及临界帧。比较事件序列完全相同，记录扫描步数、峰值内存、主线程最长任务。线性增量扫描后再决定是否保留改动。

**位置** `apps/web-chat/src/ui/features/chat/util/chatApi.ts:37-39,422-493,496-541` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:3073-3085`

## 操作、文案和美学

### WEB-11 · P1 · 条件风险 · 确认输入法候选和提交消息共用未加区分的 Enter

**影响** 中文或日文输入中，按回车本意是选词。若浏览器在合成阶段派发 Enter，逻辑会执行发送、入队，甚至在加载且无文字时执行停止。不同输入法和浏览器的实际顺序需要现场核验。

**证据** 两种输入框都只判断 `Enter && !shiftKey`，立即阻止默认行为并执行多用途主操作。没有区分组合输入状态、重复按键和空输入的取消语义。输入有文字时同一图标切为入队，停止入口也会消失。

**建议** 统一编辑器的键盘处理，合成期间由输入法完成选词，显式区分发送、入队、换行。Enter 不承担停止动作。生成时保留独立停止入口，不要求先清掉下一稿。浏览器事件边界参考 [MDN 的 isComposing 说明](https://developer.mozilla.org/en-US/docs/Web/API/KeyboardEvent/isComposing)，核对日期为 2026-12-18。

**验收** 真实中文拼音和日文输入法分别覆盖候选确认、普通 Enter、Shift+Enter、按住回车、发送中编辑和空白输入。候选确认不触发网络或停止，显式提交仅执行一次。

**位置** `apps/web-chat/src/ui/features/chat/components/style/input/agent/AgentChatInputSection.tsx:741-746,794-805,840-855,917-933` · `apps/web-chat/src/ui/features/chat/components/style/input/classic/ClassicChatInputSection.tsx:72-77,88-99,135-151,166-179` · `apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx:130-149,160-175`

### WEB-12 · P2 · 静态确认 · 队列和主按钮缺少可区分的名称，发送与入队共用同一图标

**影响** 屏幕阅读器很难区分三枚并排的小按钮。快速操作时，发出、加入队列、删除的代价各不相同。发送与入队只有状态色差异，用户不易预测点击结果。

**证据** 队列动作只有 SVG 子元素，图标基类不注入名称。两种主操作在发送与排队时均绘制 `SendIcon`。队列 CSS 为 26×26 px、全屏入口 30×30 px、主操作 36×36 px。这些是样式声明的尺寸，未测实际布局和命中面积。26 px 本身高于 WCAG 2.2 中通常的 24 CSS px 最小目标，不能仅凭这里判定不合规。

**建议** 优先为图标按钮提供与动作一致的名称，队列加序号。把“加入队列”用不同图标和短文字表达，删除移到次级位置，支持撤销。触控场景试验 44–48 CSS px 的可点区，图形可维持小尺寸。核对 [W3C 按钮模式](https://www.w3.org/WAI/ARIA/apg/patterns/button/) 与 [目标尺寸说明](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)，日期为 2026-12-18。

**验收** 只用键盘和辅助服务能依次辨识“编辑第 2 条、发送第 2 条、删除第 2 条”。焦点在删除或发送后转移到合理位置。检查小窗口、放大 200%、触控和无颜色线索下的区分。

**位置** `apps/web-chat/src/ui/features/chat/components/style/input/common/PendingMessageQueuePanel.tsx:23-49` · `apps/web-chat/src/ui/features/chat/util/chatIcons.tsx:7-26` · `apps/web-chat/src/ui/features/chat/util/styles/chat-composer.css:166-184,346-383` · `apps/web-chat/src/ui/features/chat/components/style/input/agent/AgentChatInputSection.tsx:917-933` · `apps/web-chat/src/ui/features/chat/components/style/input/classic/ClassicChatInputSection.tsx:166-179`

### WEB-13 · P2 · 静态确认 · 上下文占用混用字符和模型用量，显示比例最高只到 99%

**影响** 用户接近模型窗口时，页面和发送前提示可能显得相互矛盾。不同语言、表情和附件的输入成本会有不同偏差。未知长度的连接、上传和生成也画出了看似具体的数值。

**证据** 统计把 `messageInput.length` 直接加到 `current_window_tokens`，上限取模型值或 16000，百分比压至 99。确认框另按去空白后的字符数判断，未计算尚未进入上下文的附件。即便已拿到当前用量，函数仍先遍历消息求和。Agent 将连接、上传、生成固定在 40%、56%、82%，Classic 用另一组数值。

**建议** 将“已用上下文”和“本次输入估算”分开，优先用同一模型可用的计量路径。未知时标“约”或“附件用量待计算”。超过上限显示真实超出量，图形可封顶但数字应可达 100%。无确定总量的任务用阶段文字和不定进度。避免每次打字都计算不可见的历史总和。

**验收** 取上限前一单位、恰好满、超额、模型切换、纯附件和中英文混合输入。确认框和占用提示使用相同口径。无用量时不把字符数冒充实测用量。记录千条历史中连续输入时的计算次数。

**位置** `apps/web-chat/src/ui/features/chat/viewmodel/UiStateDelegate.ts:9,31-52` · `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1041-1055,1906-1908` · `apps/web-chat/src/ui/features/chat/components/style/input/agent/AgentChatInputSection.tsx:741-756` · `apps/web-chat/src/ui/features/chat/components/style/input/classic/ClassicChatInputSection.tsx:72-77,115-119`

### WEB-14 · P3 · 设计建议 · 附件面板八项中六项固定不可用，用户需要猜原因

**影响** 用户点加号主要是要提交图片和文件。六个没有操作的入口让网页看起来像权限失效，重复的加号也没有区分拍照、通知、定位和包。

**证据** `selectorItems` 列出八项，照片和文件有实际选择器，其余六项 `disabled: true`。这属于网页入口的现状，不据此推断 Android 缺少对应能力。

**建议** 默认只展示“选择照片”“选择文件”，紧邻显示可选范围和上传状态。若需要告诉用户手机端可用功能，以一行帮助文字说明，避免六个禁用按钮。照片与文件保留一致的焦点和拖放反馈，长文件名保留扩展名和移除动作。

**验收** 用户第一次打开即可找出两个可用入口。窄屏、键盘、触控、多选失败状态均可恢复。未授权的新能力不因界面清理被偷偷启用。

**位置** `apps/web-chat/src/ui/features/chat/components/AttachmentSelector.tsx:29-39,61-102,108-133`

## 建议交互稿的文字规格

| 状态 | 靠近消息的反馈 | 主要操作 | 次要操作 |
| --- | --- | --- | --- |
| 生成中，下一稿为空 | 正在回答 | 停止回答 | 添加附件 |
| 生成中，已有下一稿 | 当前回答结束后可发送 | 加入队列 | 停止回答 |
| 文件上传中 | 已上传 1/3，正在上传第二份 | 等待上传 | 移除该文件 |
| 已知未受理 | 未发送，内容已保留 | 继续编辑 | 再试一次 |
| 终态未知 | 连接已断开，发送结果待确认 | 核对聊天记录 | 复制原文 |
| 队列项目 | 待发送 · 图片 1 张 | 发送 | 编辑、移除 |

最重要的视觉约束是保留当前聊天标题、消息和编辑焦点。把状态贴近所属消息，避免所有错误竞争同一条全局横幅。窄屏优先保留明确的主操作，其他动作收在同一层菜单。宽屏可固定历史栏。观察项仍为 `verification_pending`，未进行真实键盘、浏览器辅助服务或性能实测。
