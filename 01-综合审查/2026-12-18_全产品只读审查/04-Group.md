# 04　群聊编排、跨窗口并发与工具进度

基线 `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`。本章为静态审阅。所有时序均为可构造的验证方案，没有在设备发消息、调用模型或启动悬浮服务。文中“已写入”指代码越过消息写入调用，具体持久化时点由历史层决定。`FunctionalPrompts.kt` 同时承载其他功能，本章定位固定提交的群聊段落。

## 一个值得优先自动化的场景

小林发出一份报告，希望两名角色依次审阅。第一名刚开始说话，小林点停止，随后改问一个新问题。对小林而言，停止的对象是这轮讨论。现有成员等待逻辑关注这条会话下一次成功完成的计数，因而有机会把新问题的完成当作继续旧讨论的信号。新旧两轮还可共用一个正在编辑的附件面板。建议用可控的假服务、两个不同的回复标志和虚拟时间复现，不需要真实模型。

| 用户看到的阶段 | 可承诺的状态 | 应允许的操作 |
| --- | --- | --- |
| 准备消息 | 尚未写入，草稿保留 | 取消、继续编辑下一稿 |
| 已记录，正在安排发言 | 这条输入有自己的身份 | 停止整轮、查看附件 |
| 第 1 轮，林在回答 | 已收到林的受理回执 | 停止整轮。若设计支持，另提供跳过此人 |
| 林未能回答 | 已知失败或结果未确认，分别展示 | 仅在结果已知时提供明确的重试范围 |
| 本轮无人发言 | 输入已保存，本轮结束 | 查看成员、重新安排，无需重发用户输入 |

## 群组请求和编辑器

### GROUP-01 · P1 · 条件风险 · 原对话 ID 可以配上后来选择的群组、正文和回复

**影响** 在检查历史、选择群组或绑定角色期间切换会话，A 的群聊可能读取 B 的文字，甚至在 A 上更新另一个群组绑定。即使没切会话，用户刚补写的下一句也可能被上一轮取走。

**证据** `sendMessageInternal` 已取得目标 ID 和正文。群聊分支只把 ID、功能、选项和等待对象交给新协程。是否群聊、采用哪一个群组分别读取当前提示。更新绑定后才重新读输入，清空正文，再读附件和回复。空输入的提前返回也发生在可能的绑定写入之后。要触发错配，需要切换或编辑落在这些步骤之间。

**建议** 点击发送时同时固定会话、群组、输入版本、附件身份、回复、模型和选项。让绑定决定与输入验证共享这次快照。首次写入前验证仍可提交。允许用户继续编辑，确认写入时仅消费已提交版本。

**验收** 给查群组和更新绑定分别挂门闩。A 发送后切到 B、修改 B 输入和引用，再释放。A 使用首次选择或明确中止，B 的正文、引用、附件和群组不变。空输入不改变持久绑定。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:762-771,811-834,1122-1197,1584-1604` · `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:166-181` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:859-924`

### GROUP-02 · P1 · 静态确认 · 规划失败、无人回应和正常收尾都会清空当前编辑器的附件与引用

**影响** 一轮长讨论中，用户已经准备好下一张图片或引用了另一条消息，旧讨论收尾时这些选择会消失。跨会话和同一会话的下一稿都要保护。

**证据** 普通发送收到 `Accepted` 后还会比对当前会话、附件和回复。群聊的三个收尾分支直接执行 `clearAttachments`、重置面板、`clearReplyToMessage`。三者均无草稿版本或当前会话检查。

**建议** 将“消费已写入的草稿”收敛到用户输入首次确认写入的地方。结束成员发言时只处理群聊状态，避免再操作编辑器。按版本校验可覆盖删除后重新添加同一文件的情形。

**验收** 分别让规划报错、全部静默、正常完成，等待中添加下一稿附件和引用。每种情况都检查 A 内新稿和 B 内新稿。原输入只写一条，已消耗内容不常驻下一稿。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1022-1036,1196-1228,1254-1281,1380-1391` · `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:253-254,875-884` · `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:583-610`

### GROUP-03 · P1 · 条件风险 · 已产生副作用的群聊异常可能重新走普通发送

**影响** 当用户输入已清空、用户消息已插入，甚至已有成员回答时，后续异常仍可触发另一条发送路径。可能表现为没有正文、重复发消息，或无意发送下一稿。

**证据** 外层把编排抛出的一般异常转换为 `false`，与根本不适用群聊的返回值合并处理。递归调用保留原来的可空覆盖参数，进入本分支的条件恰好要求消息与会话覆盖值均为空白。规划器正常返回 `null` 另有显式失败处理，不能把每次规划失败都归为重发。外层也已单独处理传播出来的取消。

**建议** 在任何写入之前决定发送模式。区分“不适用、已接管、部分完成、失败、取消”。编排接管后保留原消息标识和已完成的成员，异常只终止当前编排并给出可理解的操作，移除异常触发的普通重发。

**验收** 在写入后、成员一完成后、结束摘要前分别注入异常，期间换会话并编辑。普通发送调用次数为零，消息不重复，界面说明已完成的范围。未选择群组的普通聊天不受影响。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:825-885,1132-1140,1162-1181,1228-1256,1380-1391`

## 停止、失败和成本

### GROUP-04 · P1 · 静态确认 · 成员等待只认成功计数，拒绝、失败或停止后可能继续下一名

**影响** 第一名失败或被停止，旧讨论可以等待到 180 秒超时后继续，也可以提前被同一会话的另一次成功唤醒。用户可能再次看到回复和请求消耗。超时长度是上限，非每次必等。

**证据** 调用前读 `counter + 1`。只给第一名传外部等待对象，调用返回即令 `groupInputPending=false`，随后等待每个聊天的累计完成计数。失败、缺终态、取消不会发出该成功信号。超时的 `return@forEachIndexed` 位于成员循环，未中止整轮。成功后又按时间戳取最新回复。该 `timeline` 后续只用于记录长度，目前没有证据表明错取内容通过此列表发给下一名。

**建议** 每名成员单独调用受理接口。只有拿到 `Accepted` 才消费首条记录，依据它的 `terminalStateDeferred` 和 `finalAssistantMessageDeferred` 处理结果。忙、拒绝、用户取消、超时和流中断各自终止或进入明确可选的恢复动作。不要把失败也递增成功计数作为修复。

**验收** 注入 Busy、Rejected、失败、无终态、取消、超时及新请求成功。旧编排不能消费新结果，用户停止后剩余成员提交数为零。正常成功两轮时成员顺序和单条用户输入保持。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1286-1387,1617-1635` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:187-201,1236-1257,1451-1474,2541,2614-2618,2709-2717` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:14-58`

### GROUP-05 · P1 · 条件风险 · 规划和成员间隙缺少整轮可取消的所有者

**影响** 用户在“正在安排发言”阶段点停止，或者此时清空、删除、回退历史，现有停止路径可能找不到活跃成员。规划结束后仍可能执行成员发送，给人已停止又恢复的感受。是否能在各界面点到按钮需要现场核验。

**证据** 编排在较长寿命的 `coroutineScope.launch` 中运行，启动处没有保存整轮 Job。规划设置 `Processing`，实际消息槽在稍后 `tryAdmit` 才建立。入口取消的是摘要和消息，成员取消无有效 ID 时返回。历史修改钩子也只等待摘要和当前消息。规划请求在 `runCatching` 内收集，失败分支没有将取消与模型失败分开。

**建议** 由会话服务持有一个整轮任务，身份覆盖准备、规划、执行、收尾。停止或历史修改先使其失效，再取消规划请求和已受理的成员并等待清理。每次写入、进入下一名和收尾前校验本轮身份。取消单独传播，文案区分“已停止”和“安排发言失败”。

**验收** 在规划流挂起、成员交接、最后一名结束且摘要未开始时停止。用迟到回调和模拟历史删除验证不会再写入、再次发送或重开摘要。再次发起新轮可正常进行。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:310-316,379-411` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:825-843,1183-1186,1292-1316,1408-1444` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:826-853,935-937,1085-1096`

### GROUP-06 · P2 · 静态确认 · 提示词最多五轮，解析器和执行循环都没有对应上限

**影响** 模型给出第六轮及以后时，仍会逐轮尝试发言。每名成员又拥有自身的请求预算。长等待、消息数量和费用可能超出用户对一轮讨论的预期。

**证据** 中英文提示均写明最多 5 轮，代码遍历所有 `rounds`。`seen` 每轮新建，能阻止同一轮同 ID 重复，不能限制总轮数。单次模型输出长度、单名成员的工具预算是不同约束。

**建议** 把最大轮数作为共享常量在提示和宿主同时使用。发言前验证整份计划。超过上限时明确报告并停止，避免静默裁剪。另评估按可见总发言次数、时间或预算限制，并向用户说明，具体值需产品决定。

**验收** 用 0、1、5、6 轮及每轮重复成员的固定样本检查。超限时未开始任何成员，用户看到限制和可重新安排的入口。合法五轮内允许同一人跨轮发言。

**位置** `apps/android/src/main/java/com/kiyori/runtime/config/FunctionalPrompts.kt:988-1016` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1284-1304,1499-1546` · `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:1401-1410`

### GROUP-07 · P2 · 静态确认 · 有意静默、成员无法解析和无人可用混为相似结果

**影响** 有意静默时界面显示完成而调用方得到拒绝。成员 ID 全不合法也可能静默结束。若角色卡读取失败但模型仍指定该 ID，所有人被跳过时还可能停留在“安排发言”。

**证据** 空轮数组是提示词定义的静默格式。解析器跳过未知 ID 和错误结构，又忽略空轮。于是格式损坏与所有人不发言都可进入 `Completed` 加 `Rejected` 分支。存在有效计划但找不到角色时，末尾只完成拒绝对象，再尝试可直接返回的摘要，没有对应终态设置。名字兼容映射用 `associate`，同名只保留一个。

**建议** 明确五种结果，即已记录但无需发言、计划无效、角色不可用、执行失败、已完成。旧格式按既有约定解析。仅在名称唯一时允许兼容映射。对静默可显示小字“消息已保存，本轮无人发言”，不弹高强度错误。

**验收** 测试 `[[]]`、全 `speak=false`、未知成员、同名、全部成员在执行前失效、合法旧格式。界面与等待方语义一致，每条路径离开忙碌状态且只完成一次。

**位置** `apps/android/src/main/java/com/kiyori/runtime/config/FunctionalPrompts.kt:1007-1015` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1238-1244,1269-1282,1292-1302,1380-1391,1446-1451,1471-1524,1751-1758`

### GROUP-08 · P2 · 设计建议 · 纯附件与引用请求缺少供规划器判断的线索

**影响** 用户只上传一张流程图，希望群组里的设计师先看。规划器看到的是“用户发送了附件或空文本”，无法区分图片、表格或已有回复引用。成员实际消费的消息另有完整构建路径。

**证据** 允许有附件无文字。已构建的用户消息包含附件和回复，规划调用只传原始文字与成员信息，固定 `useEnglish=false`。成员名文本以语言选择分隔符，用户标签仍为中文。模型是否会选错角色需实际样本验证。

**建议** 仅给规划器必要的结构化线索，如“图片 1 张，引用了设计师的回复”。避免把完整文件、路径或引用原文重复发送给另一个模型。统一提示语言策略，支持用户直接指定先发言者并显示当前顺序。

**验收** 用相同群组输入纯图、纯文档、引用加文字和英文界面，检查请求只含允许的元数据。用固定规划结果验证界面，不把真实模型偏好当确定性单测。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1169-1178,1196-1228,1250-1254,1417-1426,1553-1564` · `apps/android/src/main/java/com/kiyori/runtime/config/FunctionalPrompts.kt:1018-1045`

## 窗口、服务和工具

### GROUP-09 · P1 · 条件风险 · 主界面和悬浮窗各自受理，同一对话取消却会触及共享服务

**影响** 主界面和悬浮窗口打开同一聊天时，两个入口都可能认为可以发送。两个独立的轮次编号还可能相同。若执行重叠，停止其中一个有机会影响另一个的服务、工具或取消归因。此处未实测重复网络请求。

**证据** 两个 `ChatServiceCore` 会同步选择和完成后刷新，各自创建 `MessageProcessingDelegate`，后者各自创建按聊天编号的受理协调器。悬浮服务和外部工具可独立调用。下游 `getChatInstance` 以 `chatId` 共享服务，`AIMessageManager` 以聊天键写当前操作，取消时先移除此键，再用传入编号登记来源。`cancelConversation` 失效该服务所有上下文。一个协调器内部的互斥无法覆盖另一个。

**建议** 对共享历史的聊天，让两个入口引用同一受理和取消所有者。保留各自窗口的选择和草稿。提交身份全局唯一，取消先核对拥有者，再原子移除对应操作。若产品允许同聊天并行，必须同时隔离历史、工具、计量和流，不能只换一个唯一 ID。

**验收** 两个真实核心在同一屏障同时提交同一聊天，只有一个受理或得到明示的排队结果。不同聊天仍可并行。延迟取消旧请求不影响新回合。覆盖悬浮窗、主界面、工具入口及无持久化模式。

**位置** `apps/android/src/main/java/com/kiyori/runtime/api/chat/ChatRuntimeHolder.kt:36-56,156-186,208-238` · `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:218-224` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:365,778-800,1085-1096,1685-1691` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:69-107` · `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:231,680-703` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1447,1613-1632` · `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:405-417,684-718` · `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:223-229,727-749,3531-3549`

### GROUP-10 · P2 · 静态确认 · 工具进度按进程共享，其他会话能覆盖或清掉当前进度

**影响** A、B 同时搜索时，两个输入区可能显示同一条文案或数值。另一个会话转入普通连接、结束或摘要时，也可能让当前工具的进度突然消失。工具返回结果本身是否正确是另一条链。

**证据** 单例只有一个 `StateFlow`，事件缺少会话、回合和调用标识。同名直接覆盖，别名用优先级竞争。发布是读值、判断、再写，不是同一次原子更新。两个界面通过工具名包含关系匹配，摘要使用同一常量。不同生产者和状态重置均有无参 `clear()`。

**建议** 在已有执行上下文中传递 `chatId / submissionId / toolCallId`，并区分重试。只允许拥有者结束自己的事件。优先级用于同一轮多个工具的视觉选择。界面按稳定身份订阅，结束及时回收，保留现有对控屏重复状态的抑制。

**验收** 两聊天同名工具、同聊天两次调用、摘要与搜索并行、旧任务清理晚到，断言彼此不覆盖、不早退。并发更新后事件数量随任务完成回落。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/ToolProgressBus.kt:7-59` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:509-528` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3092,3183-3214,3609,3703` · `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:394,644-699` · `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:189,443-476`

### GROUP-11 · P2 · 静态确认 · 未知进度会显示为空圈、固定三成或满格

**影响** 用户在等首字、工具无进度或正在接收长回答时，可能看到已满的进度环。相同的“准备解压”事件在两种输入样式下表现不同，容易让人把正常等待当作卡死。

**证据** 两处均把处理中、连接中、摘要分别赋为 0.3、0.6、0.05，其余分支默认 1。Agent 将 `-1` 压到 0 并使用确定进度圆环，Classic 自定义条把越界值绘制成静止 30%。工具解压准备阶段确实发 `-1f`。

**建议** 共用状态投影，区分未知、可计算比例、已结束。未知提供阶段文字和低干扰忙碌指示，减少动画模式下保留文字。显示有依据的“已读取 3/10 个文件”等信息。不要把未知阶段编码成百分数。

**验收** 为两款输入样式回放相同序列，覆盖 `-1`、0、0.5、1、未知工具、接收长文本和错误。只有真实比例才向辅助服务报告进度值，停止按钮全程可识别，终态不残留进度。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:644-701,1232-1239` · `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:443-476` · `apps/android/src/main/java/com/kiyori/feature/chat/components/SimpleLinearProgressIndicator.kt:20-60` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3092,3183-3188`

## 推荐变更顺序

1. 先为单成员接入现成回执，在单核心内证明停止和迟到回调正确。为本章 GROUP-04、05 补充不同停止时机下的失败用例。
2. 给整轮增加明确的身份和可等待的取消，复用第 03 章的草稿快照与条件消费。共享受理所有者前验证主窗和悬浮窗各自的选择行为。
3. 将规划解析与校验变成纯函数，以中英文模板样本和旧格式做契约测试。修复静默与异常分流。
4. 最后统一工具事件的归属与视觉表达。避免只修改进度动画而保留跨会话事件混用。

**回退边界** 每步均可用独立补丁恢复既有接口。先保持历史消息及持久化协议不变，不新增第二套消息存储或自动重发路径。现场验证仍为 `verification_pending`。
