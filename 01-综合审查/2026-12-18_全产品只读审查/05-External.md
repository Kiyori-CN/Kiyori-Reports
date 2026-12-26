# 05　聊天工具、外部调用和 Agent 收到的结果

固定提交 `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`。本章覆盖 JS 工具、原生聊天管理工具、外部聊天 HTTP 与 Intent 共用执行器。网页聊天的上传与 SSE 在第 06 章另列。未连接外部服务，没有发送任何内容。

## 为什么这几条路径要分开看

| 入口 | 发送方式 | 与本次发送绑定的依据 |
| --- | --- | --- |
| 聊天管理工具，含 JS 调用 | `sendUserMessage` 后轮询 | 当前流对象变了，再读取当前轮次 |
| 外部聊天同步、异步回调、SSE | 经 `ExternalChatRequestExecutor` 进入上述工具 | 继承上述判断。请求 ID 只用于外部关联 |
| 网页聊天 | `submitUserMessage` | 已有独立受理回执及最终消息 |
| 子智能体 | `submitUserMessage` | 已有独立受理回执，仍需单独检查超时和生命周期 |

入口对照见 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsTools.kt:1736-1756` · `apps/android/src/main/java/com/kiyori/runtime/tools/SettingsAndAiToolRegistrations.kt:630-655` · `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:315,348,397-413` · `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:46-59,73-99` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1225-1265` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1448-1465`。

## 回执与结果正确性

### EXT-01 · P1 · 条件风险 · 聊天管理工具把“出现了新流”当成“我的请求被受理”

**影响** 并发调用时，同一会话的两名调用者可能读到同一个回答。等待超时时，甚至可能停止恰好处于活动状态的另一轮。无人并发时，一条足够短的回复也可能在两次轮询之间创建并清空。

**证据** 先取当前流和轮次，等待无活动流，再调用无返回结果的 `sendUserMessage`。每 50 ms 找与旧对象不同的流，成功后才读活动轮次作为关闭标识。默认取流等待为 15 秒，传自定义超时时用剩余时间。超时分支取消任何与预检 ID 不同的新活动轮次。核心已有 `Accepted / Busy / Rejected`，这里没有拿到。处理器既把流绑定到回执，也会在收尾将共享引用设回空。

**建议** 取代预检与轮询的组合作法，使用 `submitUserMessage`。等待自己的受理结果，保存 `submissionId` 和对应回执。只订阅自己的流，轮次取消只使用自己的身份。旧快速通道不再保留。结合第 04 章 GROUP-09 收敛跨窗口所有权。

**验收** 用屏障让两个调用同时通过旧预检，一个被受理，一个忙。分别测试另一轮抢先发布、快速发布后立即收尾、被拒绝、受理后迟到超时。失败方从未收到成功方的内容，也不会停止成功方。对同步、流式和外部执行器重复用例。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:75-106,1585-1706` · `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:324-376` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:459-477,571-585,993-1020` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:595-596,1971-1973,3091-3109` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:18-58`

### EXT-02 · P1 · 条件风险 · 没指定会话时，检查、发送、等待结果可指向三次不同的选择

**影响** 自动化本意是把摘要写入用户当前聊天。等待旧回答期间切换窗口，可能发到另一会话，或原会话在生成而调用方等的是新会话。明确禁止自动创建的请求也有机会进入自动建聊路径。

**证据** `create_if_none=false` 检查的是 `listChats` 返回的全局当前 ID，检查通过后没有把它固定在调用参数中。实际工具默认取 `FLOATING` 核心，它保存本地选择。未指定目标时发送不给预检 ID，随后再次读取核心当前 ID。若此时为空，无回执发送入口会自动创建会话。显式新建成功分支已固定新 ID，应保留。

**建议** 定义“当前”的来源，按同一运行槽一次性解析目标。没有目标且禁止创建时拒绝，允许创建时直接使用返回 ID。同一次操作的检查、受理和结果均携带这个 ID。显式绑定聊天不应顺便改变原有角色选择和摘要策略，迁移时单测这些选项。

**验收** 全局 A、悬浮窗 B，预检后切 C 或清空选择。检查请求身份、落库目标、返回 ID 一致。不许创建时新增会话数为零。明确指定的 ID 始终优先，用户正在编辑的另一会话不被切换。

**位置** `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:165-179,205-219` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:165-171,1190-1196,1447,1585-1646` · `apps/android/src/main/java/com/kiyori/runtime/api/chat/ChatRuntimeHolder.kt:45-55,208-237` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:528-585` · `docs/doc-src/feature-protocol/external_intent_chat.md:74-82`

### EXT-03 · P1 · 条件风险 · 流结束时检查聊天当前状态，可能把中断或后续轮次状态当成本次结果

**影响** Agent 拿到一段局部答案就继续下一步，或者完整回答因下一次发送失败而被误标失败。对自动生成的待办、总结和文件内容，误判会继续传播。

**证据** 消费者已正确处理模型重试后的文本修订，但 `session.currentState()` 查询的是实时的会话状态。三个消费者都只把 `Error` 视为失败。流关闭、最终消息写入、回执终态是不同步骤，取消清理还可以发布 `Idle`。并非所有取消都会进入成功分支，需满足流正常结束且读取到非错误状态。

**建议** 以本轮回执提供的最终消息和终态为准。给调用层明确表达“完成、已取消、失败、只保留部分内容、终态未知”的能力。区分已完成回答后的异步摘要与真正失败。对外保持既有字段兼容，新增状态要有明确协议设计。

**验收** 发完最后一块后暂缓落库，再让它失败。另测已入库后下一轮报错、用户取消有部分内容、重试修订和延后摘要。任何一种都不能凭另一轮的 `Idle/Error` 决定成功。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1691-1705,1737-1780,1867-1903,1921-1940` · `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:443-481` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:801-815,2541-2549,3056-3058,3076-3109` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:30-51`

### EXT-04 · P2 · 静态确认 · 不等回答的 JS 调用仍要等响应流出现

**影响** 调用者传 `wait_for_response=false` 希望尽快继续。模型准备缓慢时它仍会等待流，甚至收到取流超时。工具注释把成功条件定义为“已有新响应流”，这一细节在调用层容易误解。

**证据** JS 入口允许传布尔值，工具解析后先完整执行 `startMessageToAIStream`，直到开始结果为 Started 才检查该标记。它确实不等待整段回答，不能直接宣称选项无效。

**建议** 确认对外承诺是“已受理”还是“流已建立”。建议按受理成功返回，文档明确尚未生成结果，提供可用于关联后续状态的标识。若有调用者依赖已建流，先制定兼容方案。

**验收** 模拟 20 秒后才建立流。收到受理后无需等待整个准备期，忙和拒绝照常返回。后续执行由核心持有，调用者退出不造成无定义的重发。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsTools.kt:1736-1752` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:103-106,1658-1696,1723-1736`

## 请求生命周期与浮窗

### EXT-05 · P1 · 静态确认 · 未打开浮窗时，显式新建外部聊天存在额外服务前置条件

**影响** 外部用户希望在后台新建独立聊天，选择 `create_new_chat=true` 且保留默认 `show_floating=false`。如果浮窗服务未运行，建聊工具直接返回服务未连接。普通指定聊天发送却能从运行时持有者获取核心。

**证据** 外部协议把显示浮窗和新建聊天列为两个独立开关。执行器只在要求显示时启动服务。显式新建调用 `createNewChat`，先 `ensureServiceConnected()`，无启动 Intent 且无服务实例即返回假。建聊实际需要的是 `ChatServiceCore`，发送工具本身已有不绑定服务的获取方式。

**建议** 会话创建与显示服务解耦，复用运行槽的会话核心，明确是否选择新聊天。只有显式请求显示浮窗才申请服务。继续使用创建返回的 ID，防止以切换选中项作为唯一成功凭据。

**验收** 浮窗服务从未启动时，HTTP 同步、SSE、Intent 均能在不显示浮窗的前提下新建并发到返回 ID。服务已启动、显式显示、指定分组、指定旧会话组合均测试。创建已成功而切换超时时仍能识别已建 ID。

**位置** `docs/doc-src/feature-protocol/external_http_chat.md:215-224` · `apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/externalchat/ExternalChatModels.kt:16-25,63-72` · `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:139-162,179-206` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:798-820,1069-1085,1125-1166,1447`

### EXT-06 · P2 · 条件风险 · 外部请求重复绑定浮窗，结束后没有对称释放每次绑定

**影响** 长期开着浮窗并反复发起外部请求时，已结束请求持有的工具对象和关闭回调有机会持续积累。关闭浮窗时还要逐个处理旧回调。

**证据** 每次准备创建新的 `StandardChatManagerTool`，请求显示或显式建聊会绑定。连接后往 `LocalBinder` 的列表加回调，回调捕获工具实例。正常清理仅在 `stopAfter=true` 时尝试停服务，未见独立的请求解绑。服务统一关闭有清理逻辑，因此这里是运行期间的保留风险，没有测得堆泄漏字节数。

**建议** 让每次成功建立的绑定都有可重复调用的释放句柄，释放时注销自身回调。独立处理“解除我的绑定”和“用户要求停止整个服务”。也可由单一长期宿主负责绑定，普通后台聊天不触及它。

**验收** 同一服务存活期顺序模拟 100 次显示与新建请求，可以用假的绑定端统计注册、解绑、保留回调数。请求结束后回到稳定基线，关闭服务只通知仍在使用的对象一次。现场再采堆验证。

**位置** `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:132-152,179-191,221-239` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:752-773,849-906,1036-1052` · `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:171-190,623,673-676`

### EXT-07 · P2 · 静态确认 · 准备阶段失败会绕过请求结束清理

**影响** 请求启动了浮窗，又要求结束后停止。若后续发现没有当前聊天、创建失败或启动流中途抛异常，调用者已收到失败，浮窗却可能仍在。准备阶段的协程取消也可能转换为普通错误。

**证据** 清理闭包到 `PreparationResult.Ready` 才建立。启动服务后仍有多个直接返回 `Failed` 的分支。同步执行只对 Ready 分支使用 `finally`，流式成功才把清理所有权移给会话。外层 `catch (Exception)` 未先分离取消。停止服务的结果也未被上层检查。

**建议** 在获取资源前建立请求级清理作用域，先做不需要启动服务的参数检查。每次成功获取资源即登记释放动作。移交给流式会话时只转移一次。取消传播，普通失败记录主因和清理结果，保持 `stop_after` 既有语义并说明影响共享服务的范围。

**验收** 启动成功后分别触发禁止创建、创建超时、发送异常、客户端取消。校验每种结果清理一次，不吞协程取消。未要求停止时不关闭其他请求仍在使用的服务。

**位置** `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:27-32,46-70,73-115,139-177,185-206,221-239` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1036-1062` · `docs/doc-src/feature-protocol/external_http_chat.md:217-224`

### EXT-08 · P2 · 静态确认 · 外部 SSE 建流后未使用传入的剩余超时

**影响** 客户端给出了等待时长，在收到首个事件后若长时间没有新内容，流式请求和同步请求的等待行为不同。客户端很难判断还能否继续等或能否重试。

**证据** HTTP 请求模型接受并向执行器传递 `timeout_ms`，工具会计算剩余时间，普通同步消费者对收集有超时。外部 SSE 直接收集过滤后的流，再读取修订后的终稿，没有使用会话的 `responseTimeoutMs`。工具自己的流式分支仅约束等待原始流，打字队列 join 在超时区外。下层服务可能自有超时，因此不能据此断言无限等待。正式 HTTP 参数列表暂未包含该字段。

**建议** 先明确预算覆盖的阶段，以及总时限和空闲超时的区别。用单调时钟和同一个截止时间贯穿受理、取流、正文与终态。超时只影响已绑定的轮次，返回明确状态，并在协议里区分 `auto_exit_after_ms`。

**验收** 传入短预算，分别让首块、第二块、终态和打字队列停住。比较同步、SSE 与直接工具的时序及清理调用。系统时间调整不改变已分配时长。默认值与显式值各有用例。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/externalchat/ExternalChatModels.kt:75-80,100-114` · `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:217-219` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1539-1556,1691-1697,1737-1749,1898-1906` · `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:397-456,485-509` · `docs/doc-src/feature-protocol/external_http_chat.md:54-83`

## 输出保真与历史查询

### EXT-09 · P1 · 静态确认 · 过滤工具标签时会破坏代码缩进、列表结构和 Markdown 换行

**影响** 关闭工具状态后，Python 函数体、YAML 层级和缩进列表可能变成无效或不同语义的内容。外部界面逐块显示时还能保留缩进，收到最终消息再替换时结构却变了。

**证据** `returnToolStatus=false` 的最终文本一律经过 `sanitizeResidualWhitespace`，全局删除每次换行后的空格和制表符，也删除行末空白、折叠多个空行并对全文 trim。即使没有工具标签也执行。流式路径仅做分组和发块。协议描述的是去除工具状态。

**建议** 保留普通文本片段原有字符。只在确知删去单独占行的状态节点时处理该节点自己的分隔符，避免对整段回答作空白归一化。把流式和终态投影建在同一套范围判断上。修订事件另做明确定义。

**验收** 无标签输入应逐字符保真。覆盖代码围栏、多层缩进、行尾两空格、制表符、空行、CRLF、跨块标签和代码示例中的字面标签。无重试情况下比较拼接后的流与最终答案。另加一条 `return_tool_status=true` 对照。

**位置** `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatResponseSanitizer.kt:16-38,88-104` · `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:243-254` · `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:423-455` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1915-1948` · `docs/doc-src/feature-protocol/external_http_chat.md:78-79,224`

### EXT-10 · P1 · 静态确认 · 读取历史失败可被 Agent 当成成功的空结果

**影响** 用户说“按我刚才定的要求继续”，Agent 调用历史工具，在数据库或内容还原失败时得到成功空数组，可能错误判断用户没有提供信息。与第 03 章 CHAT-12 共用问题模式，但入口和修复调用点不同。

**证据** 标题检查成功后，分页和区间方法都捕获非取消异常并返回空列表。工具拿到列表直接构建 `success=true`。外层错误分支无法辨别已经被仓储吞掉的异常。

**建议** 给决策、导出及工具调用提供保留异常的读取契约。严格路径保留原始顺序和分页，失败时返回可区分且脱敏的错误。明确区分不存在、没有消息、没有可展示消息、暂时读取失败。

**验收** 标题有效，分别令 DAO 和 `hydrateMessages` 抛出异常。两种查询都必须报告失败。真实空聊天仍成功返回空列表。取消向上传递，不新增自动重试。

**位置** `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3165-3223` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:273-302,373-410` · `apps/android/src/main/java/com/kiyori/runtime/tools/SettingsAndAiToolRegistrations.kt:668-700`

### EXT-11 · P2 · 静态确认 · 区间查询缺少与普通查询相同的数量边界

**影响** Agent 一次请求很大范围会还原大量记录和正文。摘要消息在分页后被过滤，返回条数可能少于调用者预期，甚至空页后仍有更早的普通消息。

**证据** 普通查询把条数限定在 1 到 200，区间只检查非负和前后顺序，以 Int 计算含尾长度。相同计算在仓储重复，极端输入存在算术溢出。DAO 先按所有消息做偏移和数量限制，返回后才过滤 `summary`。未断言线上出现过内存异常。

**建议** 用较宽整数做边界计算，再检查支持的最大页长，过大时明确拒绝并告诉调用者允许的页长。决定索引指原始序列还是可见消息。保留现有调用者依赖的语义，必要时提供独立游标和 `hasMore`。避免把稀疏页当成结束。

**验收** 普通、摘要混排、纯摘要的一页和下一页有正文的样本逐页比对。覆盖单条、页长上界、超界、逆序和整数边界，验证拒绝发生在加载正文前。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsTools.kt:1698-1706` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:208-231,259-293,352-400` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3202-3219` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatContentDao.kt:143-168,337-357`

## 可直接抄进测试的格式样例

以下为按源码做的纸面推演。输入本身没有工具节点。第二行开头有四个空格。

~~~python
if enabled:
    save_draft()
~~~

按当前最终正文的空白处理规则会得到以下两行。测试应要求保留原始缩进。

~~~text
if enabled:
save_draft()
~~~

同样检查 `"父项\n  - 子项"`、`"第一行  \n第二行"`、`"name:\n  title: 示例"`。这类纯文本测试无需调用模型。建议再把这些样例放到外部聊天返回值和网页聊天最终消息两个边界各测一次。

## 建议先后顺序

先隔离每次请求的受理、结果和取消，再修复后台建聊、清理与超时。格式保真和查询错误分流可独立交付。对用户已有脚本保持工具名、参数名、JSON 字段及默认值兼容。若引入明确终态，不应把既有 `success` 偷换为“已规划”或“已受理”。未运行接口、设备与实际模型，现场仍为 `verification_pending`。
