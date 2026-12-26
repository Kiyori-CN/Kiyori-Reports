# 08　子智能体的结果归属、历史与预算

固定提交 `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`。研究的是 Kiyori 的子智能体实现。未实际创建子智能体，没有请求模型、支出费用或在用户工作区生成任务产物。上层协议见 `docs/doc-src/contracts/ai_execution.md:571-595`。

## 按父 Agent 的实际问题检查返回值

| 父 Agent 要做的决定 | 当前可取的依据 | 仍需保障 |
| --- | --- | --- |
| 能否继续用这份长报告 | `artifact_path`、近期轮次和状态摘要 | 文件身份跨进程不冲突，内容完整性明确 |
| 上一轮失败，能否引用之前结论 | `partial_output`、`last_substantive_summary` | 明确区分最后成功产物和最近一次尝试 |
| 续聊费用是否受旧限制 | `inherit_budget`、当前全局预算、会话元数据 | 受限预算可恢复，写入故障可见 |
| 任务是否已经停止 | 持久状态、实时阶段、`interrupted` | 请求受理与最终停止分开记录 |
| 需要我批准什么 | 待审批列表、工具和操作描述 | 可读全目标、已过期能识别、操作生效可证 |

应保留已有的专属回执、短暂忙重试条件、取消接管与计时分离测试。以下都是延伸到重启、后台查询、多批工具或跨阶段失败的检查。

## 长输出与可恢复性

### SUB-01 · P1 · 条件风险 · 重启后同一子会话的长报告可能覆盖上一次同号文件

**影响** 用户昨天拿到完整分析，重启应用后继续问同一个子智能体。若新回答也很长，昨天记录里原本指向第一份报告的路径可能现在打开第二份。工作区里若已有用户修改过的同名文件也有风险。

**证据** `ChatTurnAdmissionCoordinator` 的序号位于进程内新建的 Slot，从零递增。回执另有 UUID，但落盘只取 `childChatId + turnId`。输出达到 4000 时，在相同目录使用同一个目标名和临时名，未检测既有文件归属。重命名不成功还直接写目标。子会话可以跨进程续聊。触发需原子会话和目录仍有效、两次轮号相同、两次都达到阈值。

**建议** 产物用持久唯一身份，与 `submissionId` 或持久分配的序号绑定。文件首次创建必须拒绝覆盖，写完校验再发布引用。兼容已存路径，旧报告保持只读。若命名是外部合同，优先用持久递增轮次并保留查找旧路径的规则。

**验收** 在隔离测试目录建立同一子会话，分别用两个新建的准入协调器产生轮次 1，写入不同的 4000 字符报告。两个路径均可单独读取，第一份摘要与校验值不变。再预置同名用户文档、临时文件、只读目录和写入失败。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:72-99` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:365` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:428-467,1541-1556,1731-1737,2438-2443` · `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:887-907` · `docs/doc-src/contracts/ai_execution.md:589`

### SUB-02 · P1 · 静态确认 · 成功回答超过 18000 字符后静默截断，产物未写成也没有独立信号

**影响** 父 Agent 可能把报告开头当成完整交付，漏掉结尾结论、限制或不能执行的条件。若完整文件写入失败，父 Agent 很难从本次结果看出遗漏。

**证据** 同步返回与详细单查均 `take(MAX_RETURN_OUTPUT_CHARS)`。`truncated` 描述失败或中止的部分正文，成功但显示截短时不置位。`summary_truncated` 只描述 280 字摘要，不能代替正文长度。落盘路径全部不可写时返回 null，审计中的报告也截到 18000。持久聊天可能仍含全文，不能推论全文被数据库删除。

**建议** 保持旧 `truncated` 的含义，单独提供 `output_truncated`、原长度、已返回长度和产物保存状态。文件写入失败要可诊断，成功但正文被裁切时给出按本轮读取全文的可靠入口。剪裁边界不要切断代理对或关键结构。

**验收** 长度 3999、4000、17999、18000、18001 和边界 emoji，分别覆盖正常目录、空间不足、用户取消、部分失败。同步返回、单查和历史投影对正文完整性的说明一致。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:428-467,748-755,1715-1719,1835-1841,2315-2323,2397-2418,2442-2443,2488-2493` · `docs/doc-src/contracts/ai_execution.md:589-591`

### SUB-03 · P1 · 条件风险 · 后台详细查询重新找最新 AI 消息，可能与已结算的回合不一致

**影响** A 完成后发起查询，B 随即开始并写入新回答。父 Agent 有机会收到 A 的摘要和状态、另一个回合的正文。手工编辑、切换变体或删除最后一条 AI 消息也会改变查询结果。

**证据** 同步结算使用 `receipt.finalAssistantMessageDeferred`。详细单查先读取会话记录和内存中的近期轮次，然后另查完整聊天，按 `sender == ai` 取末条，未校验对应消息身份。只在已完成且摘要非空时读输出，降低了部分空结果误用，但没固定读取对象。单查等待期间若记录已删除还会复用早先的 `existing` 对象。

**建议** 结算时持久关联回合身份和不可变结果引用，明确是结算快照还是可编辑历史视图。详细查询按引用加载指定结果，缺失返回“已删除”或“结果不可用”。不再为取单条结果还原整段会话。

**验收** 在状态读取和正文读取之间暂停，完成 B、切换 A 变体、删除 A 消息或删除整个子会话。只返回同一轮一致的快照或明确的缺失状态。应用重启后重复。检查查询记录数不随历史条数增长。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1541-1555,1706-1739,1844-1849,1958-1968,2280-2323` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3150-3161` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:14-36` · `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt:427-459`

### SUB-04 · P2 · 静态确认 · 后续失败产物会替换最近文件路径，摘要却可能仍指向上一份成功报告

**影响** 第一次成功写出完整报告，续聊中止后留下另一份长的部分答案。父 Agent 查到“上次主要结论”和“最新文件”时容易把二者当成同一份。一次走了两个模型步骤的短确认也会被当成实质产出。

**证据** `persistLongSubagentArtifact` 在判断 `substantive` 前执行，阈值只看长度。更新 `latestArtifactPath` 时只看有没有新文件。`lastSubstantiveSummary` 有另一套判断，`stepsExecuted >= 2` 可使很短的成功消息也满足条件。现有单测明确把两步的 `done` 当实质产出，所以这里包含产品语义的取舍。

**建议** 保留“最近一次产物”，加上对应状态和轮次。若要展示“上次完整报告”，单独保留上次成功且确有内容的报告引用与摘要。先与工具契约统一“实质产出”的定义，再改现有测试。

**验收** 长成功 A、长失败 B、单步确认 C、两步确认 D 依次执行。检查 A 可恢复，B 标明部分结果，界面不把 A 摘要当作 B 的文件描述。重启后关键引用仍可解析。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1731-1748,2234-2247,2445-2458` · `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoreTest.kt:923-927` · `docs/doc-src/contracts/ai_execution.md:589`

## 上下文、预算与模型

### SUB-05 · P1 · 静态确认 · Fork 遇到历史读取错误会按空上下文继续派发

**影响** 父 Agent 要求继承全文或已有摘要，子任务却可能在没有任何参考内容时开始并消耗费用。行为类似用户明明描述过目标，助手又从头提问。

**证据** 除 `history_mode=none` 外，创建前调用 `loadChatMessages`。仓储把普通异常记录后返回空列表，投影器以合法空历史处理。摘要模式还会先还原所有正文才选择最后一个摘要。无摘要时按合同不复制原文是正确行为，需要保留。

**建议** 继承上下文需要严格读取，出错时先返回可区分原因，不派发。摘要模式只查有效摘要，完整模式按已有摘要边界取可重放的窗口。继续过滤未闭合工具轮和规范化变体。`none` 不访问历史。

**验收** 只有历史不存在、明确选 none、摘要模式确实无摘要时才允许相应的空结果。模拟 DAO 或正文恢复出错，无创建、无调用。长历史只有一个摘要时验证读取量。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1181-1195,1209-1228` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3150-3161` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentForkProjector.kt:19-41,43-89` · `docs/doc-src/contracts/ai_execution.md:594`

### SUB-06 · P1 · 条件风险 · 会话预算元数据读写失败被当成默认值，重启后显式继承可能失效

**影响** 用户创建时明确限制模型只能走一轮，续聊使用 `inherit_budget=true`。若元数据写入失败，当前进程的缓存看似有效，重启后就可能采用更宽的全局预算。文件损坏和从未设置无法区分。

**证据** `updateRuntimeMeta` 在确认写入前更新缓存，落盘包在无人检查结果的 `runCatching`。读取异常用空对象并缓存。续聊显式要求继承时，对空字段采用默认的全局配置。元数据记录创建时传入的原始数字，真正执行时才按当前全局值裁剪，升高全局上限后再继承的语义也需写明。当前测试是在同一协调器中执行。

**建议** 用可靠的持久记录绑定创建参数、实际生效上限和版本。写入完成后发布缓存，读取失败可重试并向调用方报告无法确认原预算。需要继承而无法读取时明确阻止或要求显式指定，避免静默扩大。若移动到 Room，单独设计已有元数据的迁移、备份和失败恢复。

**验收** 新建后销毁协调器再读取，覆盖只读目录、磁盘满、截断 JSON、无自定义限制、全局上调与下调。验证明确继承、明确覆盖和默认续聊三者互不污染。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:352-425,1177,1230-1238,1331-1337,1370-1385` · `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt:546-605` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolSchemas.kt:191-195` · `docs/doc-src/contracts/ai_execution.md:585`

### SUB-07 · P2 · 静态确认 · 工具调用总次数上限实际是在一批结束后才触发收尾

**影响** 实际工具次数可能超过父 Agent 写入的 `max_tool_calls`。例如预算剩一，模型一次返回三项独立工作，整批结果发布后才切换到无工具回答。对耗时调用和会写入的任务，预算语义应当可预期。

**证据** 入口接收正整数，策略检查下一步时只检查模型轮次和时间。宿主把整批 `uniqueToolInvocations` 交给工具执行器，结果发布回调才累计次数，触达后仅置柔性收尾原因。当前单测验证恰好达到预算时温和收尾。文档同时写到“总次数上限”和“完成当前批次”，二者在批量情形存在区别。

**建议** 选择并公开一种一致语义。若要严格上限，在执行副作用前按稳定顺序预留可执行数量，给未执行项返回符合已有工具协议的明确原因，已经完成的结果一律保留。若保留整批，改称“达到后本批结束即收尾”，报告实际执行数及超出数，避免调用者误当硬限制。

**验收** 剩一项但请求三项，串行、并行、重复工具去重、失败项、用户中止、压到最后模型轮均覆盖。工具配对闭合，下一轮无工具，实际执行次数与所声明语义一致。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolSchemas.kt:92-95,117-120,169-172,207-209` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentTools.kt:46-53,100-108` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:476-487,529-555` · `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2710-2728,2748-2770,2936-2959` · `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:989-1018,1216-1258` · `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoreTest.kt:903-912`

### SUB-08 · P1 · 静态确认 · 部分答案在两个字段重复，超过工具内联阈值后结构化结果会丢失

**影响** 一轮失败但留下大量有效分析时，父 Agent 最需要知道是否可续聊、停止原因和已完成范围。此时返回体反而可能变成一段文字预览，必须额外读取文件或审计记录才能恢复关键字段。

**证据** 同步结果对被中断的可见正文同时写 `output` 与 `partial_output`，各最多 18000 个 UTF-16 单元。两份各 13000 个普通字符就超过 24000 的通用工具返回阈值。通用投影会把整个 JSON 改成带路径或保存失败说明、前 280 字符和媒体的文本。原始结果的审计留存与当前对话可直接解析的字段是两种不同保证。

**建议** 给编排结果保留有界的结构化外层。优先保留身份、状态、原因、续聊能力、用量、文件位置和完整度，剩余预算仅放一段正文。旧调用者依赖两个字段时先做兼容设计。通用投影照样限制最终大小，不增加全局阈值来掩盖重复。

**验收** 构造 13000 字符部分答案、18000 字成功答案、带大量转义字符的 JSON、超长错误与文件写入失败。通过真实的工具发布投影而不只测协调器。最终结果仍可机器读取状态，正文可恢复范围与声明一致。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1717-1719,2405-2434` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentTools.kt:84-89,121-126` · `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:989-1018` · `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt:12-44` · `apps/android/src/main/java/com/kiyori/runtime/tools/ToolExecutionLimits.kt:6-7`

### SUB-09 · P2 · 条件风险 · 历史指定的模型名会继续展示，即使本轮已不使用该路由

**影响** 用户移除某模型、关闭选模或调整同一配置内的顺序后，回执仍可能显示原先指定的模型。排查质量、耗时或费用时容易归错对象。

**证据** 选择时允许按路由键或名称首次匹配。每次派发会复核当前允许列表，失效时返回空覆盖参数。查询和结算写 `model` 却直接取会话的 `assignedModelLabel`。可用性复核依据配置 ID 和模型下标，同一下标的名称可随配置调整。本条不假设空覆盖必然路由到哪个供应商。

**建议** 区分“原指定”和“实际使用”。回执按本次执行快照记录已解析的模型和路由，显示历史配置不可用的原因。重名选项优先使用稳定路由键，无法唯一匹配时提示选择。对下标重排设置显式核对，不静默改用其他模型。

**验收** 建聊时指定 A，续聊前分别移除 A、禁用选模、将模型顺序反转、创建重名配置和模拟配置读取失败。核对实际宿主请求快照、结果、编队界面和历史标签。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:974-1045,1222-1224,1444-1457,2231-2233,2346-2352` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentTools.kt:185-199`

## 状态查询对父 Agent 的影响

### SUB-10 · P2 · 静态确认 · 列表的 running_count 包含排队和审批，而 running 筛选只含执行中

**影响** 父 Agent 按“正在执行的任务数”调配下一批工作时，可能把排队项和等待用户操作的任务都算成正在执行。正在排队的一项甚至可能收到位置 0。

**证据** 筛选 `running` 要求持久状态与实时阶段都是 RUNNING，`running_count` 则统计全部 `isActive`，包含审批及映射为 RUNNING 的排队。初始登记先设 QUEUED 并完成 `registered`，刷新设置及进入并发闸门在后，查队列位置此时可返回 0。UI 已通过位置大于 0 规避部分显示。

**建议** 保持旧计数字段兼容，补充明确的活跃数、执行数、审批数与停止中数量，标清它们统计全部还是筛选后。未真正入队时不报“第 0 位”，分开登记和排队状态。界面和工具都使用同一时点的快照。

**验收** 同时放置一名执行、一名待审批、一名排队及一名已完成，验证 `active`、`running`、`count`、`total_count`、各分项及并发占用。暂停登记到进闸之间，队列位置只允许缺省或从 1 开始。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:141-151,1405-1437,1490-1527,1975-2006,2218-2229` · `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:67-84` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolSchemas.kt:216-233` · `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt:318-340` · `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:891-894`

### SUB-11 · P2 · 静态确认 · 动态成员表按创建时间截取最后十二项，会挤掉仍在等待的早期任务

**影响** 先启动一个慢任务，再完成十二项很短的任务，下一轮父 Agent 的成员提示可能只剩已完成记录。它难以发现第一个正在等待批准的任务，也可能重复委派。

**证据** DAO 按创建时间升序返回，提示直接 `children.takeLast(12)`。没有先挑活跃、需审批或最近更新的记录，也未说明省略数量。既有单查和列表仍可找回这些任务，不是数据被删。

**建议** 以等待用户、运行、排队、可续聊的近期记录为优先序。稳定排序和长度上限保留。超过预算时注明未展示的活跃数并指向 `check_subagent`，动态信息继续只放在用户轮尾部。与编队页保持同一状态词。

**验收** 13 个成员中最早一项待批，十多项旧任务完成，再测全部完成、活跃超过十二、同毫秒创建、旧成员刚被续聊。有限字数内父 Agent 总能知道有待处理任务。

**位置** `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:447-448,830-832` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:2139-2191` · `docs/doc-src/contracts/ai_execution.md:595`

### SUB-12 · P2 · 优化实验 · 只查简表仍会逐会话读取用量和元数据，长会话详细单查还原整段历史

**影响** 任务树不断积累时，父 Agent 一次状态轮询就要做较多数据库与磁盘访问。并发等待结束时多个调用集中查询，可能增加延迟和不必要的上下文开销。

**证据** 列表逐项调用 `buildStatusSnapshotJson`，不论是否详细均读取 `resolveDetailedChatTokenUsage`，它经仓储再按 ID 查聊天。每项还读取元数据，缓存未命中会访问文件。verbose=false 仍复制最近一条 JSON。单查输出复用 SUB-03 所述全历史查询。这里证明的是调用结构，没有性能采样。

**建议** 列表用一次批量查询读取本页所需统计，元数据与最近结果只取所需字段。详情使用结算引用。对大谱系明确分页或继续令牌，保持默认列表和筛选计数兼容。对持续等待尽量利用已有状态变化通知。

**验收** 使用 1、12、100、500 个成员，分别测冷启动、热查询、只查活跃和单条详情。统计 DAO 调用数、文件打开数、返回长度、p95，用量与状态必须与当前逐条版本相同。无收益时不引入额外缓存。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:378-395,1643-1653,1971-2005,2203-2207,2280-2287,2315-2323` · `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:848-868`

## 交付建议

先给重启同名、过长回答和后台详细查询补回归用例，再调整身份和结果投影。紧接着验证预算元数据读写，避免 UI 先承诺了实际无法确认的上限。依赖持久化或插件返回字段的变更分别设计兼容与回退。正在使用的 Web、JS 和原生工具名保持不变。这里没有执行任何工程测试，设备和模型验收为 `verification_pending`。
