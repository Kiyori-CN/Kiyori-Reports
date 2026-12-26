---
id: "29"
wave: 6
title: "子智能体编队、对话项目/计划模式与完整审计链路体检"
category: "包体瘦身、R8 收缩与三大核心业务域深度打磨"
scope: ["apps/android/src/main/java/com/kiyori/runtime/extensions/plugins", "apps/android/src/main/java/com/kiyori/data/agent", "apps/android/src/main/java/com/kiyori/data/audit", "apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt", "apps/android/src/main/java/com/kiyori/feature/chat/details", "apps/android/src/compatibility", "apps/android/src/test/java/com/kiyori"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 3
verification_pending_items: 6
---

# 29 子智能体编队、对话项目/计划模式与完整审计链路体检

## 1. 审计目标、范围、前置基线与扫描方法

本篇追踪四件事：谁能派发、哪一轮消费预算、什么事实持久化、用户此刻操作的是哪一份计划或工作区。建议先修直接续聊沿用旧预算、编排审计写入失败未标记、人工分支继承范围错位。仅完成静态审计。没有读取用户对话、密钥或真实归档，没有运行脚本、构建、测试、Lint 或设备操作。

依据两个仓库的 `AGENTS.md`、产品 `CONTEXT.md:61–63` 与 `CONTEXT.md:83–91`、`docs/doc-src/contracts/ai_execution.md:578–628`、`docs/doc-src/dev-core/AI_CONVERSATION_AUDIT.md:130–148`，从声明、受理、Room 状态、事件写入到详情投影逆向核对。物理根为 `F:\Project`，下文源码锚点相对 Kiyori，前置资料相对 Kiyori-Reports。双 HEAD 取自本轮总索引。

- 第 29 题未指定前置施工图。`work/20261226-wave0-arch-deadcode-docs/plan.md:1859、1908、1953` 已列协调器、审计仓库、计划插件体量。本篇不以文件大小定级。
- `work/full-audit-2026-12-26/reports/12_error_empty_loading_and_permission_ux.md:101–102` 已覆盖跨成员读取失败判空、摘要误作正文复制。`work/full-audit-2026-12-26/reports/15_compose_lifecycle_flow_collection.md:87` 已覆盖隐藏期间审计订阅。本篇核对事件生成与计划提交状态。
- `work/full-audit-2026-12-26/reports/21_room_schema_indices_and_migrations.md:144、146、158` 已覆盖分支复制读放大、索引与批量读取。本篇检查应选哪些事件，性能改造须先保留选集语义。

## 2. 现状量化画像与热点分布

对下列目录递归 `rg --files -g '*.kt'`，以 `rg -c` 加总匹配行数。主源码匹配 `\bfun\s+`，含局部函数、接口声明及可能的注释。测试源码匹配 `^\s*@Test\b`，仅统计注解行。表外追踪的兼容层、偏好、消息仓库、权限系统及其他 UI 不计入分母。主目录前缀为 `apps/android/src/main/java/com/kiyori/`，测试前缀为 `apps/android/src/test/java/com/kiyori/`。

| 目录 | 指标 | KT 文件 | 命中文件 | 匹配行 |
| --- | --- | ---: | ---: | ---: |
| 主 runtime/extensions/plugins/subagent | fun | 7 | 6 | 151 |
| 主 runtime/extensions/plugins/planmode | fun | 1 | 1 | 57 |
| 主 data/agent | fun | 4 | 4 | 161 |
| 主 data/audit | fun | 18 | 18 | 140 |
| 主 feature/chat/details | fun | 12 | 12 | 148 |
| 主合计 | fun | 42 | 41 | 657 |
| 测试 runtime/extensions/plugins/subagent | @Test | 3 | 3 | 56 |
| 测试 data/agent | @Test | 1 | 1 | 14 |
| 测试 data/audit | @Test | 15 | 15 | 57 |
| 测试 feature/chat/details | @Test | 4 | 4 | 29 |
| 测试合计 | @Test | 23 | 23 | 156 |

主源码前五个热点依次为 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:278` SubagentRuntimeCoordinator（84 行）、`apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:771` SubagentRepository 所在文件（63）、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:124` NativePlanModePlugin（57）、`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:155` ConversationAuditRepository（49）、`apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:275` ConversationWorkspaceRepository（45）。这些数字描述检索面，不代表运行耗时、测试覆盖率或故障率。

**五页签逐项对照。** `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:152–153、539–553` 统一枚举和 Pager，成员预览另用作用域键。

| 页签 | 数据身份及已核保护 | 本篇边界 |
| --- | --- | --- |
| 工作台 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:555–575` 传 resolvedChatId。`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:190–195` 的 ConversationWorkbench 再按 chatId 筛快照 | 目标暂停状态由计划仓库裁定，见 F29-04 |
| 变更 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:161–180` 的 ConversationChangesTab 按对话筛提案，变更列表按对话、路径、环境重置 | 撤销确认与列表的键不同，见 F29-06 |
| 编队 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:227–237、548–552` 按根过滤待审批，按 requestId 交协调器，永久许可另行确认 | 决策完成和写入审计分离，见 F29-02 |
| 消息 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:430–449、615–651` 的 ConversationDetailsScreen 以谱系生成可选项，预览外部消息时向 AuditConversation 传入编辑禁用条件 | 查看成员与真正进入会话分开，人工分支的消息选集见 F29-03 |
| 审计 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:309–311、463–479、698–717` 的 auditWritable 要求当前范围且已加载。全编队最近 250 条、单成员 160 条，外部范围关闭向前翻页 | 预览窗口不证明事件完整。永久证据核对父链、根链及各成员链 |

## 3. 制度性与根因诊断

**权限与谱系已有收紧机制。** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:152、170–209、249–279` 的 SubagentDispatchPolicyResolver.resolve 把旧只读约束、上级上限和目录交集纳入派发，父对话计划模式不强制只读。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1325–1345、1361–1404` 在创建前处理拒绝并报告零步数。`apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:795–826` 的 getEffectiveSession 向上查父策略，取较严档位和审批、禁止集合并集及非空许可集合交集，空交集明确转 NO_TOOLS，缺失、环或异根有检查。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:289、367` 读取有效会话。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:667–682、693–731` 执行侧另取全局开关、当前工作区，并调用工具目录与路径校验。派发回执只说明当时的决策，不给后续调用永久授权。

**耗时与用量分列。** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1715–1732` 先标记本轮，再排队，取得许可后才读累计基数并启动单调时钟。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:104–124` 连接前后台审批。`apps/android/src/main/java/com/kiyori/feature/permissions/ToolPermissionSystem.kt:270–299` 后台按决策返回，前台 finally 恢复计时。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1100–1137、1141–1167` 后台按起点更新成功后发布，超时拒绝，退出在 NonCancellable 内恢复，只有一次完成胜出。`apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:500–535` 的更新和清理都校验 activeTurnStartedAt。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:451–479` 用计数合并重叠等待，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:831–845` 的 watchTurn 在暂停时等待恢复。总耗时包含等待，活跃时长扣除审批，二者起点不同，不应要求总耗时恒等于活跃加审批。

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:645–652` 向 recordSubagentModelStep 交付输入、输出、缓存明细。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:487–532、539–557` 区分下一步检查、实际步数累加、无工具收尾及并发预占，`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:913` 调用预占。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:2009–2014、2077–2114、2184–2232` 比较累计差量与本轮计数，按字段优先正差量，独列缓存与成本告警，内存保留最近 8 轮。零增量与未报告需用合成回执分开验收，静态不能推断供应商账单。

**关键差异在状态交接。** 直接续聊在新预算读出之前就绑定计数器。编排事件的调用方允许空结果，审计仓库无法从已存事件反推出未送达的事实。人工分支把消息时间与审计序号当成同一顺序。计划采纳、卡片离场和撤销确认则分别跨越事务、组合生命周期和工作区切换。现有测试已覆盖若干单点，需要把状态变化放在两个步骤之间检验。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F29-01` | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:967、1003、1038–1043` onExternalTurnAdmitted、monitorExternalTurn、launchExternalTurnLifecycle | 用户直接续聊在预算变更后可能整轮沿用旧步数、Token、超时与循环限制 | 准入快照时序 | 高 | 需兼容设计 |
| `F29-02` | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:878–924、2193–2206` appendOrchestrationAudit、settleTurnOutcome | 编排事件写失败被折为空值，父链可能未呈现记录中断 | 审计异常未交回 owner | 中 | 需兼容设计 |
| `F29-03` | P1 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1438–1456` inheritAuditForBranch、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt:150–157` getLastSequenceAtMessageTimestamp | 晚修订旧消息可能把分支点之后其他消息的事件与正文带进分支 | 消息时序与事件序号混用 | 高 | 需兼容设计 |
| `F29-04` | P2 | `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:650–668` approvePlanToConversation、`apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:431–432` applyPlanUpdate | 同一暂停目标采纳全完成清单时，推断的完成状态覆盖暂停 | 推断值冒充显式状态 | 中 | 否 |
| `F29-05` | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:1338–1345、1379–1410` NativePlanTodoCard | 离开组合取消保存或启动等待，重入同一卡片可能一直显示忙碌 | 暂态缓存寿命超过操作 | 中 | 否 |
| `F29-06` | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:178–189、565–586` ConversationChangesTab、`apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:519–531` revertFile | 工作区切换后若确认框仍在组合，旧文件选择可能与新工作区配对 | 待确认对象缺绑定身份 | 中 | 需兼容设计 |

**F29-01　新预算更新的是缓存。** `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1248–1255、1417–1419` 的两个执行协程都在开跑前调用桥，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:98–103` 转发回执。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:300、632–642` 初始化默认预算后只连续观察并发数。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1430、1450、1465、1483` 另有四项预算偏好流。两个外部入口各以 cachedDefaultBudget 预挂护栏，后续 freshBudget 更新缓存，但 `turn.guardrail ?: ...` 对已有护栏不重新取值。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:411–416` 的 policy 是 val，watchTurn 也从该实例读取时限。若初始化后用户修改偏好且没有中间刷新，本次外部回合可能过早结束或执行超过新设上限。普通主对话在 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1018–1027` 判明身份后移除预挂护栏。工具续发在 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1601–1605、1655–1670` 重新取值，不能把本条外推至全部派发。是否在具体设备发生及频率待测。

**F29-02　事件缺失不能靠后续封印发现。** 在 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:861、1030、1150、1380、1447、1526、1609、2193、2506` 共 9 个调用点，包含根会话审批、上级派发拒绝、成功派发与结算。共同入口将整个追加包进 `runCatching` 后 `getOrNull()`，连协程取消也未单独传播。`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:195–201、1808–1814` 的 appendEvent 持生命周期读锁、聊天锁，存入正文后进事务，异常交调用方。`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:211–225` 有仅标记既存根的 markRecordingInterrupted，`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditProviderAttemptRecorder.kt:164` 已有对照。编排入口未调用它。若结算已写入 Room 而审计追加失败，8 轮内存历史无法在重启后补出原始现场。没有证据证明实际发生过缺失。

现有保护包括 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1778–1804` 的 storePayloads 文本脱敏和 IO 调度，`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditPayloadStore.kt:32–76、97–112` 的 write 加密落盘与 readVerified 读取校验，`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:693–734、836–846、874–889` 的 verifyChain、createExportSnapshot 检查封印及游标，捕获截止位置后验证正文，包括诊断省略内容。上述保护覆盖已提交的内容。此项只治理事件交付状态，保持原载荷、算法和密钥边界。

**F29-03　晚发生的修订仍携带旧时间戳。** `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2262–2276` reviseMessage 和 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:305–330` 使用原消息 timestamp 创建新事件和前后正文。人工分支 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3435–3457` 将同一时间点交给三个查询。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:195–200` 与 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageVariantDao.kt:52–57` 对每条消息或版本按时间过滤。审计侧先求符合时间条件的最大序号，再由 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt:143` getEventsThroughSequence 取整个前缀。合成顺序为 A、B、修订 A，消息时间 A 早于 B。在 A 分支时，消息只含 A，事件前缀可包含 B。`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1453–1490` 对每个入选事件复制正文并映射父 ID，后续再分支须同样检查。该推导针对非空截止点且时序交错的人工分支，不主张已经出现真实用户数据误传。

反证包括完整分支无时间剪裁、`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3458–3461、3495–3515` 的目标 seal 与异常清理、父链已记录时追加中止事件。`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3421` 对托管成员来源不挂普通父分支列。委派 FORK 在 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1417` 使用 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentForkProjector.kt:19–40` 的 projectSafeForkSnapshot，区分 none、summary 和 full，二者不能共享未经核实的选集规则。

**F29-04　计划写入原子，决定状态的读取却在外层。** `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:374–400、424–432、484–503` 对普通更新在事务中保留已有状态，暂停时不做自动完成。采纳入口在进入此事务之前读取 existingGoal 并判定是否复用任务 ID，全部 DONE 或 SKIPPED 时先生成 COMPLETED，再当作 explicitGoalStatus 传入。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:1386–1395` 并未显式要求改状态。对同标题暂停目标，这与 `docs/doc-src/contracts/ai_execution.md:594` 的暂停约定有差异。`apps/android/src/test/java/com/kiyori/feature/chat/details/NativePlanModeAndChangesTest.kt:260` 已覆盖完成和空清单，`apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt:431` 已覆盖目标优先显示，须补两者交叉条件。不同目标替换策略不在此自行改写。

**F29-05　保存成功和发起实施是两个事实。** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:413–450` 按绑定对话和运行槽提交，预览拒绝写入。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:464–472、1303–1325、1338–1345` 用组合协程执行，却将 Saving、Dispatching 存在跨组合的卡片桶。保存外层取消直接重抛，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:1668–1676` 的仅重试派发路径也依赖组合协程。只要相同身份和版本的桶未被清除，恢复时可能仍为忙碌，首次读取工作台快照没有修正该暂态。对照 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:1031–1033` 的 planask 已区分取消后结果未知。不能一律改成失败并自动重发。

**F29-06　撤销确认需与当前绑定一起失效。** `apps/android/src/main/java/com/kiyori/data/agent/AgentProjects.kt:466–493` 的 assignChatToProject 已按原工作区和环境条件更新 ChatEntity，项目内原目录可保持。`apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:289–309` 将聊天头、项目和计划组合为观察快照。变更页撤销目标只记住 ChangedFileItem，`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:519–521、565–586` 从当前快照另取模式、路径、环境。`apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:499–531` 已拦截未确认的未跟踪文件删除，受跟踪文件及快照撤销使用工作区与相对路径。唯有对话或绑定改变、组合存续且确认仍待处理时才有配对风险。未证明交互现场可达或发生文件损失，按条件性质量项处理。

## 5. 分阶段打磨与重构方案

以下每单独占列出的文件。新增测试均为建议名。29C 的两个发现共享一个协调器，必须同单按顺序实施，不可拆给两组同时编辑。涉及 12、15、21 或同波其他工单共用的文件，先在总排期锁定文件、逐单重放差异，不并发落笔。

**Phase 1（低风险快赢）**

- **29A · F29-04** 独占 `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt`、`apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt`。在同一个 withTransaction 内读取目标和任务，把目标身份判定、复用决策、自动状态推导移入共用事务内函数。保留调用方真正传入的 explicitGoalStatus 对所有推导的优先级。同一目标无显式值时先保护 PAUSED，再沿用现有全完成、零步骤、重开和同名任务一对一复用规则。收益为两种写入口对同一暂停目标得出一致结果。
- **29B · F29-06** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt`、拟新增 `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceRevertSelectionTest.kt`。以不可变的对话 ID、工作区、环境、引擎模式和现有文件身份绑定待确认动作。过滤异 chatId 快照，绑定改变即清空待确认对象，点击时复核当前选中项仍在相同快照且文件状态一致，否则终止并说明需重新选择。复用现有工作区观察与工具，避免形成第二份工作区事实。已有操作的完成提示也按所属绑定投影。

**Phase 2（核心治本）**

- **29C · F29-01、02** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentPermissionBridge.kt`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt`、`apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt`、拟新增 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentAuditDeliveryTest.kt`。先在现有协调器内把编排写入改为显式区分写入成功、已有根标记中断、标记失败。取消单独处理并传播，已提交业务事实与未完成审计明确分开。追加异常调用原 markRecordingInterrupted，返回 false 或二次失败时交现有错误通道并脱敏，不重放派发、审批或工具，不用虚构成功事件填洞。保留真实准入后才记发送、实际终态才记中断的时序。
- 同一 29C 的第二步把内部桥改为可挂起准入准备 `suspend fun prepareExternalTurn(chatId, receipt)`。由回执身份共享一次准备结果，监听器与发送协程合流。在 IO 协程、准入锁和 ownershipLock 外判定托管身份、读取现有偏好和累计基数，在首个模型请求前对仍属于本轮的回执发布一次不可变护栏。托管预算读取失败通过现有受理失败与终态清理路径显式结束，不代入旧缓存。普通聊天及已有调度槽不重复计数。保留现有任务取消、审批计数、统计基数和模型路由。收益为新偏好覆盖首步，错误归属可见，旧轮不会重置新轮计数。
- **29D · F29-03** 独占 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt`、`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt`、拟新增 `apps/android/src/test/java/com/kiyori/data/audit/ConversationBranchSelectionTest.kt`。先确定同一冻结点的目标消息、版本和事件关系，约定内部 `selectBranchEvents(cutoff, messageKeys, sourceEvents)`。以截止点内消息及其修订、版本和明确关联的回合为依据，按源序号输出。无消息时间的事件须区分会话级事实与回合附属项，交叉父引用或无法证明归属时明确拒绝或中止创建，禁止简单过滤空时间、无声丢父引用或直接整段复制。核对原始来源 ID、父映射和正文引用闭合后再按原 writer 重建并封印。保留原清理与父链中止语义。完整分支及已有链不重写。与 21F 先定选集再优化取数。

**Phase 3（长尾清债）**

- **29E · F29-05** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/details/NativePlanModeAndChangesTest.kt`。区分保存前取消、提交结果未知、已保存但派发未确认。只缓存可恢复结果，组合内忙碌标志随对应任务退出释放。再进入时按卡片身份与版本校验仓库快照和真实回执，无法证实时明确展示不确定状态，不根据标题相同推断已执行，也不触发重新保存或重发。更新前核对操作身份，迟到取消不能盖掉新卡片。沿用现有只读预览和槽位绑定。

## 6. 兼容性、风险与红线核对表

| 检查项 | 保留项与准入边界 | 回滚 |
| --- | --- | --- |
| 状态所有权 | SubagentRepository 独占谱系，协调器管执行，ChatEntity 管工作区，ConversationWorkspaceRepository 管项目与计划，ConversationAuditRepository 管事件、修订、正文和封印。UI 只持选择及任务瞬态 | 29A、B、E 分别撤回本单代码，重读现有 owner，不回写旧快照，不撤销已经完成的文件操作 |
| 回执与审批 | 全局 FORBID、ASK、能力交集、路径约束、审批超时拒绝和原权限保存逻辑不改。`apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:939–948` 的结算起点与状态机校验保留 | 29C 若出现错账、重复运行或等待不释放，停止合入，整单撤回桥与调用端，保留既存中断标记 |
| 持久化与分支 | 不改 Room schema、原始数据库备份、历史版本、现存事件与 UID。完整谱系随原库，文本归档不补造成员。禁止重签既有记录、删除共享正文或把历史未报告用量当实测零值 | 29D 选集不闭合即停止发布，使用原失败清理。回退代码不删除成功分支，历史疑点单独复核 |
| 标识、兼容与模块 | 自有版本 0.1.0/1。保护 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/`、JNI/AIDL、native 协议、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`。原生 Kotlin/Compose 与既有 Rust/JNI 不变 | 本批这些路径只读。发现标识或协议差异即退单，不跨模块回退 |
| 跨进程与第三方 | :reader 不反依赖 :app，:nightmare 保留原 MainActivity、HarnessViewModel、执行器和命名空间，:webtoapp:shell 独立，`libraries/terminal` 仅父仓引用。ObjectBox 版本与 UID 备份、Office/Ubuntu/FFmpeg/ONNX/Mihomo 离线能力不动 | 无需子模块、依赖或进程回滚。新克隆缺 `apps/android/libs/office-runtime-arm64`、本地 AAR 或 `local.properties` 需恢复受控输入，不报源码缺陷 |
| 文档与证据 | 不动根 README.md、README.en.md、`docs/TODO/history/`、许可证与 `work/` 恢复证据。若后续需改 README，先按五项说明并做双语核对 | 本文仅 work 草稿，不投稿、不改历史批次，不把静态完成算成验收通过 |

## 7. 防退化制度与自动化守卫设计

1. **回合守卫**　在 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoreTest.kt:397、512` 的策略收紧和重叠审批测试基础上，将权限档位、全局开关、父策略、空交集、必需能力、工作区是否存在组成表驱动用例。要求子能力始终为上界的子集，拒绝不创建子会话、不消费步骤。注入单调时钟与受控调度器，交错两次审批、排队、取消和同成员新回执。对照 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt:382、405`，检查暂停并集只扣一次、旧回调不清新轮、失败步骤与已消耗用量不丢失。
2. **证据守卫**　用测试替身分别模拟追加成功、仓库追加异常、根缺失、标记失败及协程取消，断言业务只执行一次，失败与取消不折为空成功。对照事件、会话行、最近结算的 turn_id、步骤、耗时、累计和本轮用量，允许未报告字段缺席。对出口复用已有 verify 与 createExportSnapshot，验证原有成功、失败分支的控制流，不处理真实用户归档。
3. **分支守卫**　固定合成 A、B、修订 A、不同版本、无消息时间的附属事件，分别做完整、截断、兄弟与二次分支。比较允许集合及父关系，禁止用总行数相等代替身份比对。源记录不可变、目标可独立读取，失败时无半成品。若归属不可判断必须得到明确失败。
4. **计划与界面守卫**　对同一目标排列 ACTIVE、PAUSED、COMPLETED，分别喂入显式状态、无显式值、空列表、全部完成、重复标题和阻塞项，断言同一事务快照及任务 ID。控制卡片离场时点与工作区切换，用只计次数的模拟提交器和撤销器，要求旧作用域调用次数为零，未知回执不得自动重发。

## 8. 后续实测与 `verification_pending` 清单

以下命令仅供获得执行授权、恢复开发输入且完成相应工单后，在源码根目录串行使用。新增测试名见第 5 节。仅运行现有用例不能代替新增断言。设备部分限隔离合成数据，无须实网或真实用户文件。

| 验证单元 | 状态 | 建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V29-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*SubagentCoordinatorTest" --tests "*SubagentCoreTest" --tests "*Wave6SubagentHardeningTest"` | F29-01。变更四项偏好后首个直接续聊即采用新值，双入口只准备一次。覆盖两代回执、前后台重叠等待、工具预占与软收尾、权限矩阵、缓存明细和零用量，超过 8 轮仅保留最近 8 次 |
| V29-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*SubagentAuditDeliveryTest" --tests "*ConversationAuditCompletenessPolicyTest" --tests "*ConversationAuditPayloadStreamingTest"` | F29-02。9 个路径覆盖事件类型和归属。追加失败可见，中断状态后续不丢，取消传播，无额外执行。另以隔离设备合成聊天导出并重开，成功样本正文可读且封印游标等于截止头，校验失败不得发布 |
| V29-03 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ConversationBranchSelectionTest" --tests "*ConversationAuditPayloadLifecycleContractTest"` | F29-03。晚修订条件下 A 分支无 B 专属正文，合法修订和父关系闭合，完整分支无遗漏。兄弟链互不影响，异常清理保留源记录和仍被引用的载荷 |
| V29-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*AgentProjectTest" --tests "*NativePlanModeAndChangesTest"` | F29-04。同目标暂停且无显式状态时全完成仍暂停，显式状态胜出，活动目标自动完成，空清单保留与清除分明，失败时目标和任务一起回滚 |
| V29-05 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*NativePlanModeAndChangesTest" --tests "*ConversationDetailsTest"` | F29-05。分别在保存中、提交后、等待启动回执时移除并重建卡片。无永久忙碌、无自动重发、无跨会话写入。设备补看主界面和悬浮窗、五页签及成员只读预览 |
| V29-06 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceRevertSelectionTest" --tests "*WorkspaceChangesParserTest"` | F29-06。两组合成工作区含相同相对路径。确认前切换绑定、环境或模式，旧选择失效，模拟撤销器零调用，同绑定正常确认一次。设备复核切换是否保留组合，禁止对实际文件执行撤销 |

### 可核验源码摘录

#### F29-01 · onExternalTurnAdmitted 预挂护栏

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:966-968`

```kotlin
            ExternalTurn(receipt).apply {
                guardrail = SubagentTurnGuardrailState(cachedDefaultBudget, clock = monotonicClock)
            }.also { externalTurns[chatId] = it }
```

直接受理先把缓存预算绑定到 ExternalTurn。另一入口在同文件 1002–1004 行也预挂，普通主对话后续会撤销。

#### F29-01 · launchExternalTurnLifecycle 启动监视

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1038-1043`

```kotlin
                val freshBudget = runCatching { turnBudget() }.getOrDefault(cachedDefaultBudget)
                cachedDefaultBudget = freshBudget
                val guard = turn.guardrail ?: SubagentTurnGuardrailState(freshBudget, clock = monotonicClock).also {
                    turn.guardrail = it
                }
                val watchdog = watchTurn(chatId, guard)
```

刷新缓存后仍优先采用已绑定的护栏。变更偏好后直接续聊，须核对本轮监视和计数使用的同一份策略。

#### F29-02 · appendOrchestrationAudit 的事件回执

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:920-924`

```kotlin
                terminalState = terminalState,
                payloads = payloads,
            )
        ).eventId
    }.getOrNull()
```

第 888 行开始的 runCatching 将追加失败折为 null。既有事件的封印仅能验证已入链事实，应分验取消传播和写入中断标识。

#### F29-03 · getLastSequenceAtMessageTimestamp 选截止序号

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt:150-154`

```kotlin
        SELECT MAX(sequenceNumber)
        FROM conversation_audit_events
        WHERE chatId = :chatId
            AND messageTimestamp IS NOT NULL
            AND messageTimestamp <= :messageTimestampInclusive
```

条件约束的是候选事件的消息时间。若先有 A、B，再修订 A，满足条件的最大序号可以晚于 B。兼容 DAO 只读。

#### F29-03 · inheritAuditForBranch 取事件前缀

`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1447-1451`

```kotlin
                if (cutoff == 0L) {
                    emptyList()
                } else {
                    dao.getEventsThroughSequence(sourceChatId, cutoff)
                }
```

非零截止序号走整段前缀查询。应对照分支消息选集核对每个事件及正文，完整复制和成员安全投影另验。

#### F29-04 · approvePlanToConversation 推断状态

`apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:652-657`

```kotlin
        val resolvedExplicitStatus = explicitGoalStatus ?: when {
            cleanDrafts.isNotEmpty() && cleanDrafts.all {
                it.status == ChatTaskStatus.DONE || it.status == ChatTaskStatus.SKIPPED
            } -> GoalStatus.COMPLETED
            existingGoal?.goalStatus == GoalStatus.PAUSED && cleanDrafts.isEmpty() -> GoalStatus.PAUSED
            else -> null
```

未明确指定状态时，非空且全部完成或跳过先命中 COMPLETED。第 664 行将推断当作显式状态传下去，需覆盖同标题已暂停的目标。

#### F29-05 · NativePlanTodoCard 缓存派发态

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:1338-1340`

```kotlin
    fun updateCardState(next: PlanTodoCardState) {
        cardState = next
        cardIdentity?.let { NativePlanModePlugin.putPlanCardState(it, contentVersion, next) }
```

第 1344 行传入 Dispatching，第 1379 行传入 Saving。有卡片身份时二者都按内容版本写入插件缓存。离场重入时需区分已保存事实与仍有效的派发任务。

#### F29-05 · NativePlanTodoCard 取消分支

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:1409-1414`

```kotlin
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                KiyoriLogger.e("NativePlanMode", "Failed to save plan", e)
                updateCardState(
                    PlanTodoCardState.SaveFailed(
```

取消直接传播，后续普通异常才写 SaveFailed。验收应保留取消语义，确认重入同卡不再显示失效忙态，也不重发已受理操作。

#### F29-06 · ConversationChangesTab 暂存撤销对象

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:188-189`

```kotlin
    var inspectingFile by remember { mutableStateOf<Pair<ChangedFileItem, Boolean>?>(null) } // file to openInEditMode
    var revertTargetFile by remember { mutableStateOf<ChangedFileItem?>(null) }
```

撤销选择未按工作区设键。第 178–180 行列表会随上下文重新加载，确认对象可能跨过同一组合内的切换。

#### F29-06 · ConversationChangesTab 调用 revertFile

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:580-585`

```kotlin
                        engine.revertFile(
                            mode = current.mode,
                            chatId = chatId,
                            workspacePath = ws,
                            workspaceEnv = current.workspaceEnv,
                            file = file,
```

此处传入当前工作区与弹窗闭包中的文件。仅在旧选择仍在且当前工作区已变时有错配风险，应用不同根目录下的同名合成文件验证。
