# 02　计划、澄清与开始实施

> 以 `4ea5240df` 的主聊天、原生计划插件及 Room 实现为准。以下是静态路径和拟验收用例。用户是否在特定设备触发、模型最终采取什么操作，仍须实测。

## 先理清用户授权了什么

假设我叫 AI「帮我整理三份文档，只给方案」。看到「采纳并开始实施」，我关心的顺序是，采纳的是哪份方案，归属哪个对话，AI 收到了哪些限制，接下来有没有真正开始。Agent 则需要知道任务清单是新是旧、每一步的标识、授权范围及失败是否已经产生副作用。现有代码在几处用一次点击代表了这几件不同的事。

| 应呈现的节点 | 给用户看的短文案 | 唯一有效证据 | 用户可做的事 |
| --- | --- | --- | --- |
| 方案已生成 | 「整理文档 · 3 步」 | 完整且可解析的方案版本 | 查看步骤、修改要求 |
| 冲突 | 「工作台已有 2 个步骤，1 个已完成」 | 现有版本与准备替换的差异 | 查看变化、保留原计划、替换 |
| 已入库 | 「计划已保存」 | 本对话事务返回的快照 | 查看工作台 |
| 未受理 | 「上一轮仍在进行，尚未启动」 | 明确的 Busy 或拒绝 | 等待或手动开始，不重复入库 |
| 已受理 | 「实施请求已提交」 | 绑定本对话的回执 | 查看执行、停止该轮 |
| 进行中 | 「正在核对第 1 份文档」 | 本回合第一条有效进展 | 查看步骤 |
| 结果不明 | 「尚未确认是否开始」 | 已越过提交边界，缺少结果 | 查看记录，避免重复执行 |

## 需要修复的行为

### PLAN-01 · P1 · 条件风险 · 计划写入与启动消息两次选择当前对话

**影响** A 的方案可能写进 A，而「开始实施」发给 B。若用户在独立聊天表面看到另一份卡片，连最初选择的对象也可能与卡片不同。Agent 收到的是一句没有方案标识的通用指令，只能按目标会话已有上下文解释。

**证据** 点击采纳先调用 `resolveActiveChatId`，再切 IO 写 Room，随后 `dispatchMessageToActiveChat` 重新取 ID。两处都先查 MAIN，再查 FLOATING。运行时同时持有两个 Core，主界面选择会同步到浮窗，浮窗仍是本地选择模式。XML 宿主传入 `renderInstanceKey`，供 Compose 缓存使用，原生插件 `resolve` 及卡片却拿不到结构化来源。切走会导致某些组合被取消，这会缩小触发窗口，不能证明这条路径永远不会执行。

**建议** 从消息宿主传递聊天槽、chatId、稳定消息标识、消息修订和卡片序号。原生卡片回调只接受这份来源。没有可操作来源的预览只读展示。点击、事务提交与请求受理校验同一身份，禁止第二次找「当前聊天」。若页面已切走，显示原会话的已保存状态，不自动改投其他会话。

**验收** 在写入与发送之间放一个可控挂起点，切换 A→B，断言 B 无新增指令和计划。再试悬浮窗 B、主会话 A、取消组合、删除原会话、同一消息两个卡片及只读预览。任何启动回执必须属于卡片源。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:248-270,307-334,953-992` · `apps/android/src/main/java/com/kiyori/runtime/api/chat/ChatRuntimeHolder.kt:36-55,156-169,225-237` · `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt:168-177` · `apps/android/src/main/java/com/kiyori/ui/common/markdown/XmlRenderPluginRegistry.kt:46-74,154-166,180-183`

### PLAN-02 · P1 · 静态确认 · 已保存计划和已开始实施共用一个布尔值

**影响** 上一轮仍在执行、当前在做摘要、前置检查失败时，用户看见「已开始实施」并失去再次提交机会。澄清卡也可显示「已提交确认结果」，而模型没有收到回答。

**证据** `sendUserMessage` 没有返回受理结果，插件只要找到非空 chatId 就返回该 ID。澄清通过非空判断，采纳在发消息前写 approved，甚至不判断发送函数的空返回。协调层 Busy 和 Rejected 都可提前返回，直接发送未带 deferred。另有 `submitUserMessage` 及精确回执可复用。

**建议** 采纳与回答均用受理接口。计划事务成功后单独投影「已保存」，只在 `Accepted` 后显示「请求已提交」。明确拒绝要保留可编辑的回答；已存计划允许只发启动请求。未知结果进入核对记录状态，禁止自动重投。UI 离开时业务进度由回合所有者持有。

**验收** 测试 Busy(有活跃轮次)、Busy(0)、Rejected、取消、受理后失败和受理后成功。每次断言按钮是否可点、历史行数、目标 ID、任务 ID 及回执数量，尤其是二次点击不能再次覆盖已编辑的步骤。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:307-327,591-610,979-993,1019-1024` · `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:324-375` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:777-806,991-1023,1097-1115` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:18-57`

### PLAN-03 · P1 · 静态确认 · 内容完全相同的卡片跨对话共享选项和采纳状态

**影响** 在 A 勾了第一题，B 新生成同样的卡片会带入答案。在 A 提交后打开 B，同文卡可能已经显示提交或不可点击。只要文本相同即可触发，无需构造散列碰撞。

**证据** `approvedPlans`、`submittedAsks` 与 `askDraftSelections` 是进程内全局映射，分别由 `parsed.body.trim().hashCode()` 或 `parsed.raw.trim().hashCode()` 生成字符串键。未纳入聊天、消息、修订。自定义回答又只用 `remember`，滚动回收和进程终止的恢复能力不一致。`clearCachedState` 只移除开关状态。上述集合也无按聊天释放或有界淘汰路径。

**建议** 用 PLAN-01 的来源标识作为主键，正文版本只用于使旧答案失效。草稿与提交结果分开，成功事实绑定回执，已删除消息释放草稿。让同一条消息的流式转静态延续同一实例，进程重建从已有审计或消息事实恢复，未见证据时禁止自动再执行。

**验收** 两个聊天相同 XML、同聊天重复提问、原文被编辑、同一消息从流式切静态、列表回收、进程重建。只允许原实例的选择恢复；删除千条历史后集合大小随活跃会话回落。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:112-118,144-154,336-353,575-586,684-691,819-828` · `apps/android/src/test/java/com/kiyori/feature/chat/details/NativePlanModeAndChangesTest.kt:121-159`

### PLAN-04 · P1 · 静态确认 · 用户填写的限制被「由 AI 决策继续」丢弃

**影响** 用户回答一题「保留原件」，补充「先别覆盖」，其余交由 AI。当前左按钮把已选内容和补充全部省略，短消息直接要求立即执行。实际工具仍受权限检查，不能把这个问题描述成已经绕过权限。

**证据** 跳过路径只构造中英两种固定字符串。另一按钮才枚举已选选项并附加 `customAnswer`。多题时只要有一段补充，提交按钮也能用，此时未答问题完全缺席。无效或少于两个选项的问题被解析器忽略，闭合 XML 即可能出现没有题目的可操作卡。

**建议** 用同一回复构造器保存所有已填内容和明确的未答项。左按钮按状态显示「其余由 AI 建议」或「请 AI 给出建议」。是否实施沿用用户原请求，澄清回答不应额外添加更强的执行授权。无有效问题时禁用自动决策并提示「没能读出确认项，请让 AI 重新列出问题」。

**验收** 3 题选 1 题、填补充、按左按钮，核对发出的正文保留选项和补充，另两题只标记待建议。再测全空、重复 ID、无合法选项、仅补充文字、中英文与其他语言。发送前预览与真实 payload 相符。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:432-470,657-675,746-797` · `apps/android/src/test/java/com/kiyori/feature/chat/details/NativePlanModeAndChangesTest.kt:51-69,121-159`

### PLAN-05 · P1 · 静态确认 · 新方案零步骤时会沿用旧计划的全部任务

**影响** A 原有「导出账单」两步。新卡片只有「# 核对余额」和一段说明，点击采纳后目标已换，旧导出步骤仍在。Agent 下一次从系统提示读取的是混合计划。

**证据** 采纳按钮只校验正文非空。解析器可以返回空列表，仓库在 `if (cleanDrafts.isNotEmpty())` 条件内才清空旧任务。目标则不加区分先写 ACTIVE。成功后仍发送通用启动指令，项目、目标和任务均会进入下一次上下文。

**建议** 产品上明确区分更新目标与替换整份方案。没有解析出步骤时先显示「只读到目标，未找到执行步骤」，保留旧计划，提供「只更新目标」或「重新列出步骤」。若用户明确选择清空，使用显式清空意图，不静默猜测。提交前显示旧新步骤量。

**验收** 有旧任务＋纯标题、纯正文、空白列表项、非标准编号、无旧任务的纯目标、有效清单六组。禁止在新目标下无提示启动旧步骤，失败时断言数据库完全不变。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:490-561,953-977` · `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:602-653,692-714`

### PLAN-06 · P1 · 静态确认 · 用户看到的 Markdown 与实际写入的步骤可以不同

**影响** 长方案的第 41 步「检查备份」会无提示丢失，一条超过 200 个码元的步骤末尾可能恰好是限制条件。示例代码块内的行也可能进入执行清单。

**证据** 解析循环只跳过以三个反引号开头的行，不记录是否在围栏内；有序和复选项按 trim 后的文本判断，普通无序项另有缩进条件。遇到第 40 项后忽略多出的项。保存阶段还截目标 240、说明 2,000、步骤 200、备注 600。展开的正文使用原始 `parsed.body`，用户看到的全文不是提交差异预览。

**建议** 解析返回结构化步骤、无法识别的行、超限原因和可显示差异。对围栏、嵌套、标题优先级使用同一 Markdown 语义。提交前展示最终有序任务，超限明确指出第几步和上限，给「精简计划」路径，不在执行语句或代理对中间截断。尽量复用已有解析器，避免引入第二套富文本引擎。

**验收** 短样例包含「标题＋普通步骤＋代码围栏中的 - 示例」，只入库普通步骤。再试 40/41 项、199/200/201 码元、emoji 跨界、2,001 码元说明、子列表、开头说明后接标题。比较预览、Room 存储和 Agent 读回三份数据。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:490-559,915-935` · `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:27-31,609-621` · `apps/android/src/test/java/com/kiyori/feature/chat/details/NativePlanModeAndChangesTest.kt:71-112`

### PLAN-07 · P2 · 静态确认 · 卡片采纳与工具更新走两套计划规则

**影响** 重复采纳同名步骤会换 ID，已有步骤的创建时间、作者、备注会消失。若所有步骤已勾选，进度达到 100%，目标仍可显示进行中。用户后续在工作台的修改也可能被重新采纳的旧卡覆盖。

**证据** 工具路径 `applyPlanUpdate` 在单个事务内按标题逐个复用 ID 并联动状态。卡片路径 `approvePlanToConversation` 每项生成新 UUID、作者 AI，目标无条件 ACTIVE，事务结束后再 `getPlan`。这条路径写入本身在事务内，但没有共用原有替换规则和事务内返回快照。全勾选场景不经过完成判定。

**建议** 保留一个写入实现，显式区分完整替换、增量编辑、重新开始。把作者、是否保留旧备注、重用 ID、目标状态及预期修订作为事务输入。在语义不同的两份方案间不要只凭同名强行继承旧完成状态。旧卡覆盖用户修改前显示差异并要求明确选择。

**验收** 对同一方案从卡片和工具两路施加，比较 ID、时间、作者、备注、排序及完成判定；重复标题一对一，全勾选、暂停、显式重开各有断言。让另一写者插在提交与返回之间，返回结果仍对应各自事务。

**位置** `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:154-170,351-360,410-418,435-487,623-653` · `docs/doc-src/contracts/ai_execution.md:559-567` · `apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt:381-389`

### PLAN-08 · P1 · 条件风险 · 互斥的计划工具参数会发生静默覆盖

**影响** Agent 同时给出「清空任务」与「更新某一步」时，清空优先，即使指定了不存在的索引。另一个常见歧义是只想改目标，却附上一个空数组，默认替换会清掉全部步骤。

**证据** `clear_tasks` 在 `when` 第一分支；命中时不解析 index、status、tasks。`clear_goal` 先于新目标分支。JSON 数组分支允许零元素，纯文本分支要求非空。`mode=replace` 定义为整体替换，故合法空数组是否应清空属于契约选择，不能当作已证实的误删。已验证的是这些输入有不同且未充分说明的结果。已有测试只覆盖无效 mode 加空数组。

**建议** 先在工具 schema、参数校验和测试里写清互斥条件。对矛盾意图明确拒绝；仅更新目标建议展示省略 tasks 的样例。若保留空数组清空语义，显式说明并在结果中返回实际更改数量。需要改变已有协议时先设计兼容方案。

**验收** `update_status + clear_tasks + index=99`、`append + clear_tasks`、`clear_goal + goal`、`replace + []`、仅更新目标、纯清空分别验证。所有拒绝都必须保持旧目标和任务逐字段相同。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ConversationPlanTools.kt:47-84,133-164` · `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:363-386,392-414,443-449` · `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt:90-105` · `apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt:357-379`

### PLAN-09 · P2 · 条件风险 · 计划与子智能体开关的显示、入库和下一轮提示可能不同步

**影响** 用户开关快点两次或持久化失败后，输入菜单、工作台、下一对话的继承值可能相互矛盾。首次读取无缓存时调用线程同步等待 Room。

**证据** 菜单从插件同步取值。两插件缓存缺失均通过 `runBlocking(Dispatchers.IO)` 读取，IO 线程执行数据库操作仍会阻塞调用者。计划开关先乐观改全局 map，再独立 launch 落库；更新 0 行返回 false 时没有恢复。若保存最后偏好失败，计划已入库仍会把缓存退回旧值。工作台则观察 Room。子智能体路径也未根据 DAO 受影响行数决定插件的 true。没有测量主线程阻塞时长。

**建议** 以现有 Room 投影作为菜单与工作台共同来源。分离当前对话开关持久化和新对话默认偏好的结果，按 chatId 与修订串行化开关请求。不能用较早失败的回调回滚较新选择。缺少状态时展示加载或不可用，不把读取错误解释为关闭。同步提示词入口使用本轮已获取的会话快照。

**验收** 反序完成两次点击、删除对话后写入 0 行、偏好保存失败但数据库成功、进程重建、新建会话继承、快速切换。对照 UI、Room、提交时的提示词和新对话设置。用主线程跟踪补首次打开菜单的耗时。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/InputMenuTogglePluginRegistry.kt:82-90,119-126,152-181` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:156-209,227-236` · `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:585-596` · `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:188-197,305-327` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:121-163` · `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:782-783` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2938-2953`

### PLAN-10 · P1 · 静态确认 · 计划模式的只读承诺与现行执行契约相反

**影响** 读项目上下文的维护者或 Agent 可能以为开启计划就禁止写操作。用户界面和现行任务实现强调自主推进。对于明确要求「只看」的任务，这个差别会影响操作预期。

**证据** 根上下文仍写「原生只读计划模式」和硬门禁。运行时提示明确要求在意图清晰时立即实施，标准工具权限仍有效。子智能体策略显式不以父计划开关降级；现有测试验证普通权限检查器接手。工作台中文资源也已描述按步推进。没有证据说明这里应擅自恢复旧行为。

**建议** 首先更正过期的上下文与注释。按钮可改为「先规划再执行」，说明写「AI 会列出步骤并按权限执行。需要先看方案，请在消息中说明。」若产品将来需要有强约束的只读模式，应单独定义能力边界，并让声明、执行与 UI 共同遵守。它是一项新决策，不能靠改提示词实现保证。

**验收** 用普通任务、明确要求先审阅、用户明确只读、工具权限拒绝四类对话核对文案、提示词及工具权限。把已验证的 permission 规则与仅靠模型遵循的自然语言要求分别标记。

**位置** `CONTEXT.md:83` · `docs/doc-src/contracts/ai_execution.md:567,580` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:93-102,277-304` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:196-205` · `apps/android/src/test/java/com/kiyori/feature/chat/details/NativePlanModeAndChangesTest.kt:194-210` · `apps/android/src/main/res/values/strings_agent.xml:469`

## 交互交付建议

- 在聊天卡片顶部显示方案名、版本状态和步骤数。正文优先给真正会执行的短列表。「查看原文」是次操作。当前标题区域与底部「展开计划」都可以展开，保留一个清晰的展开控件即可。
- 小屏或大字号下，按钮改为分行，主操作「保存并请求实施」，次操作「仅保存」。后者属于产品建议，需要在保存时明确不会发送消息。失败原因留在卡片，不让 Toast 垄断重要状态。保存、提交、运行三种状态共用一个原地状态区。
- 澄清选项使用整行单选语义及组标题。补充输入、焦点和滚动位置跟随卡片身份，未答与已答数量可读。英文以外直接显示中文的分支应纳入现有八套资源，保留 XML 名称和工具参数。
- 推荐排期为 PLAN-01/02/03 一组，PLAN-04/05/06 一组，PLAN-07/08 一组，PLAN-09 与对话状态订阅一起做。PLAN-10 可先独立纠正事实。不要以等候一次全局重构为理由推迟明确的约束丢失修复。
