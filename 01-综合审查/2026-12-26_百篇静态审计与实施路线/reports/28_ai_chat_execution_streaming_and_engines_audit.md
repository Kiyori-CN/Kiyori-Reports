---
id: "28"
wave: 6
title: "AI 对话执行链路、流提交、中断恢复与多引擎融合审计"
category: "核心业务域深度打磨"
scope: ["apps/android/src/main/java/com/kiyori", "apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao", "apps/android/src/test", "crates/kiyori_core/src/assistant", "crates/kiyori_runtime_jni/src"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: []
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 3
verification_pending_items: 7
---

# 28 AI 对话执行链路、流提交、中断恢复与多引擎融合审计

## 1. 审计目标、范围、前置基线与扫描方法

先解决三个问题。普通消息最终写入失败时，回执能否仍然报告完成。外部回合重启后，能否找到发送之初绑定的目标及可信正文。旧回合取消超时后，还能否改动下一轮。另核实三条路由的用量来源与引擎选择，限定为现有行为的可靠性整改。

按两个 main 基线、双方 AGENTS、CONTEXT 及 `docs/doc-src/architecture/model_capability_and_resumable_execution.md:9–20`、`docs/doc-src/contracts/ai_execution.md:40–55、391–428、559–572`、`docs/doc-src/contracts/android_rust_runtime_boundary.md:29–78`、`docs/doc-src/contracts/unified_accounts_and_engines.md:41–53、95–112` 交叉核对。第 28 题无指定历史批次。相邻报告 `work/full-audit-2026-12-26/reports/16_structured_concurrency_and_cancellation.md:114–116` 已审 Antigravity 冷通道交接，`work/full-audit-2026-12-26/reports/23_backup_restore_recovery_and_cred_isolation.md:100` 已审恢复轮换失败。本篇只审接管后收尾和现有 restoreGeneration 的消费，不重计以上两项。

用 rg 按目录检索 Kotlin/Rust 声明、构造、生产调用和测试，逐条反查 DAO、JNI、最终回执及 UI。兼容树也有真实执行代码。仅静态读盘，无构建、运行、联网或产品改动。下文路径默认相对源码仓。 [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [待验](#8-后续实测与-verification_pending-清单)

## 2. 现状量化画像与热点分布

分母为各目录 `rg --files` 递归匹配的 .kt 或 .rs 文件。分子为下列对应表达式区分大小写匹配的文件及行，同一行只算一次，含声明、注释及 import。该表衡量显式引用，另追踪了未命中名称的调用端、DAO 与 UI。目录互斥，测试单列。

```text
K = ModelCapabilityResolver|ModelRequestCompiler|AssistantReplayHistoryProjector|ConversationTurnBudget|ChatTurnAdmissionCoordinator|OpenAIResponsesExecutionState|ExternalEngineTurnRunner|RunDeliveryCoordinator|EngineUsageReport
R = CommittedResponsesStream|EventCommitIdentity|background_sequence_resume|compile_model_request|resolve_model_profile
```

| 目录 | 指标 | 文件分母 | 命中文件 | 命中行 |
| --- | --- | ---: | ---: | ---: |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat` | K | 5 | 4 | 19 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat` | K | 130 | 4 | 15 |
| `apps/android/src/main/java/com/kiyori/runtime/chat` | K | 10 | 2 | 5 |
| `apps/android/src/main/java/com/kiyori/platform/services/core` | K | 17 | 4 | 28 |
| `apps/android/src/main/java/com/kiyori/capability/engines` | K | 19 | 2 | 4 |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines` | K | 13 | 1 | 5 |
| `apps/android/src/main/java/com/kiyori/data/engines` | K | 19 | 2 | 2 |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex` | K | 11 | 2 | 8 |
| `apps/android/src/main/java/com/kiyori/runtime/engines/acp` | K | 5 | 1 | 3 |
| `apps/android/src/main/java/com/kiyori/ui/engines` | K | 11 | 0 | 0 |
| `apps/android/src/test` | K | 1183 | 34 | 203 |
| `crates/kiyori_core/src/assistant` | R | 19 | 5 | 53 |
| `crates/kiyori_runtime_jni/src` | R | 3 | 1 | 9 |

生产 K 共 240 文件，22 文件 89 行命中。前四处分别为 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1238` 的 tryAdmit 所在文件 19 行，`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3022` 的 persistResponsesEventBeforeEmission 所在文件 12 行，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesStreamState.kt:59` 的 commitRawEvent 所在文件 8 行，`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:559` 的 execute 所在文件 7 行。UI 通过字段间接消费，不能用零命中判定无接线。Rust 两目录合计 22 文件，6 文件 62 行命中，含同文件测试。

### 2.1 从模型选择到准入

- `apps/android/src/main/java/com/kiyori/ui/engines/ConversationExecution.kt:215–236、458–495` 的 restoreConversationChoice 比较引擎、资金与账号代际，不匹配隔离。native 和 commitModelSelection 在空会话原地改选，已有绑定或历史且跨身份时进入分支。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1178–1257` 对需解析的请求限制前台或用户确认队列、持久化、历史、绑定修订及工作区授权，路由失败返回拒绝。`apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationRouteResolver.kt:27–108` 实有四个注册项，含 DSH。本文只核其共享边界。Operit 对应 KIYORI 的 Existing 或受限 BuiltInPlan，后者仍经 EnhancedAIService。Codex 与 Antigravity 进入 Hosted。`apps/android/src/main/java/com/kiyori/capability/engines/ResolveTurnPlan.kt:52–82、123` 的 evaluate 检查已有绑定及提供的 choice 修订，拒绝生产未注册组合。
- `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1238、1312、3066–3079` 三处 tryAdmit 分别绑定普通发送、外部发送、单条重生成。`apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:84–113、117–168` 在槽锁下分配递增 turnId 和独立 submissionId，绑定失败只撤本回执。RUNNING 可发布，CANCELLING 接管，RELEASING 清理期间仍 Busy，清槽后在锁外结算 Deferred。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2208–2224、3137–3144` 普通持久轮为新时间戳及变体 0 创建上下文，非持久轮可空，重生成传目标时间戳及变体。

### 2.2 Operit 请求、提交和工具闭合

1. `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:230–232、600–609` 给出 32、64、128、256，默认 64。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:1441–1455、1637–1651、1861、2897–2900、2977–3012、3057–3070` 普通 CHAT 创建执行上下文时读一次，成员可取更小限额，子任务另算。首请求和后续步共用 hop 总账。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/ConversationTurnBudget.kt:14–22、35–73、80–105` 的 runConversationSteps 每步查活性，连续恢复限 3，真实工具进展仅清连续计数。剩 8 步提示、2 步提示最后工具机会、1 步或同批连续失败 4 次转只回答。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2354–2369、2393、2484–2516` 拦空输出、末轮纯思考和新增或截断调用。语义续答另占 hop，与 HTTP attempt 分开。
2. `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelCapabilityProfile.kt:182–223、242–263、365–412` 的 ModelCapabilityResolver 将两个 Responses 和三个 Chat 类型交给 Rust 取能力，其他走声明的 baseline。ModelRequestCompiler 编译意图、思考开关及能力派生项，调用见 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:834–840`。Responses 实际请求另由 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesProvider.kt:110–148、184–228` 的 createRequestJson 冻结历史并经 OpenAIResponsesModelCompiler 调 JNI。`crates/kiyori_runtime_jni/src/lib.rs:115、158` 对应 compileModelRequest 和 resolveModelProfile。`crates/kiyori_core/src/assistant/request_compiler.rs:122–156` 调模型编译，`crates/kiyori_core/src/assistant/model_profile.rs:154、234–240、325–331` 将 background 限定于官方端点且匹配目标家族，兼容端可能仍有加密推理能力。`crates/kiyori_core/src/assistant/chatgpt_plan.rs:75` 禁用套餐续接。
3. `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesProvider.kt:56–60` 与 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:4107–4125` 要求流式、Responses、支持续接且上下文非空才进 executeResumableResponsesStream。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3245–3269、3313–3345、3625` 实际读取由 Kotlin ServerSentEventReader 负责。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ServerSentEventReader.kt:28–73、97–117` 按 data 行拼 LF，正常 EOF 可交缓冲尾行，半个 UTF-8 码点中断或损坏不能交前缀。持久路径严格解码且限每事件 4 MiB。不得用其他 Rust 分帧器的 EOF 规则推断此路由。
4. `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesStreamState.kt:59–106` 在 commitMutex 内 prepare 原文。`apps/android/src/main/java/com/kiyori/platform/ai/KiyoriCommittedResponsesStream.kt:13–37` 的 0/1/2 对应 prepare/confirm/finish。`crates/kiyori_runtime_jni/src/committed.rs:120–179` 与 `crates/kiyori_core/src/assistant/committed_responses.rs:74、226–276、308` 分离待写快照与已确认投影。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3022–3048` 将候选经 `apps/android/src/main/java/com/kiyori/data/repository/ProviderExecutionRepository.kt:86–147` 的 appendEvent 交给 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:239–249` 的 mutateAndAppendEvent。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ProviderExecutionDao.kt:182–275` 核对执行、远端、消息、原文、摘要、序号，旧帧返 Duplicate，新帧插入并推进快照及游标。宿主比对 writer 返回六项身份后才 confirm，异常关闭句柄。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:2626–2687` 仅从确认投影发布用量、文本和终态工具候选。非 background Responses 及 Chat 走各自 Kotlin 分支，不承诺逐帧 Room 确认。
5. `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3055–3072、3260–3281、3363–3391` 使 Chat 缺成功 finish_reason 和 [DONE] 时失败，length 等异常不能放行，尾部核对后才交工具。Responses 单有 [DONE] 或 EOF 不成功，有序失败先落账，缺 completed 走中断或未知。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3511–3539、3758–3788、3819–3872、3936–3993` 已知 ID 只按已认游标 startingAfter GET 同一响应，未知不重发，既有明确拒绝策略另见 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesHttpFailurePolicy.kt:25–34`。取消本地与远端回执分开，见 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3997–4047`。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesStreamState.kt:122–140` 的 restore 逐帧核对账本及最终游标。直接搜 `OpenAIResponsesExecutionState.restore` 只见测试两文件五处，不能从进程内 GET 推断冷启动自动复跑。
6. `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1024、1056–1059、1343–1384、1488、1597–1608` 分开账本注册、领取、复用、禁止执行及完成，再由 ToolResultPublication 发布。`apps/android/src/main/java/com/kiyori/runtime/chat/AssistantReplayHistoryProjection.kt:158–165、283–331、375–414、447–471、698–759` 的 AssistantReplayHistoryProjector 排除隐藏示例、校验名称及可用调用 ID、闭合后按调用顺序排结果，未闭合截安全前缀，成功边界 requireClosed 拒绝截断。历史相邻消息保留原闭合判定。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:726–735、2371–2374、2637–2648、2701–2734、3206–3252` 分开共享流重放与 revision、流中安全快照、普通发送成功校验及变体提交。原始审计不能由安全投影覆盖。

### 2.3 外部会话的提交与回收

`apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt:563–625、856–953、1462–1470` 检查 Antigravity 注册及授权代次、Codex 分区或套餐身份，装配共享 runner。`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:565–595、620–743、755–778、1227–1235、1296–1305` 以 submissionId 生成 runId，核准 bindingId 和 revision，写用户消息、分配助手对象、建 PREPARED。Codex 使用 gate，Antigravity 向 sessionArbiter 申租。open 后记录 hostEpoch、sessionInstanceId 与 policyRevision，start intent 冲突阻止派发。sinkMutex 串行处理事件与检查点。`apps/android/src/main/java/com/kiyori/platform/services/core/RunSettlementCoordinator.kt:49–106` 的 settle 通过 journal CAS 裁定终态，冲突先读持久事实。

| 路径 | 提交、终态与中断 | 统计和关闭 |
| --- | --- | --- |
| Codex | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:182–209、1612–1645、1670–1680、1766–1778、1833–1850` 分离官方分区与套餐租约，关联 turn/start 应答和 started 通知，按原 turn 中断，reconcile 只读核对。`apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt:820–824` 将已核实正文交给原 deliveryCoordinator | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt:288–317` 区分 total、last 和 modelContextWindow。`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1866–1886` 关闭 peer、作用域和带 hostEpoch 的会话 |
| Antigravity | `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpEngineAdapter.kt:356–434、440–496` 绑定线程只 resume 或 load，LOAD_REPLAY 隔离历史，配置确认后才 prompt。已发断连为 UNCERTAIN。max_tokens 和 max_turn_requests 映射 COMPLETED 并附专码，`apps/android/src/main/java/com/kiyori/ui/engines/ConversationStatusProjection.kt:307–308` 仍提示未完成、手动继续 | `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpUsage.kt:13–39` 合并稀疏快照，used/size 独立于本轮消耗。`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt:129–178` 暖连接核对线程、绑定、资金、工具、权限、工作区和策略，空闲 180 秒且引用仍相同才回收。`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpEngineAdapter.kt:827–856、891–904` 撤权、取消、核对审批身份，只有符合条件的连接归还 |

## 3. 制度性与根因诊断

Provider 语义完成、Room 事件确认、聊天消息最终写入和 UI 收到终态是四个不同事实。Rust 与 Room 对单帧有精确回执，但普通消息收尾只返回是否推迟通知，外部消息交付又预设目标已存在。将它们串接时，类型没有要求调用方出示最终写入证据。`CONTEXT.md:30–34、141–143` 要求失败可见、工具闭合、发布核代。防线应落在最后一次实际写入及观察者能读到的回执上。

第二处断点是作用域。chatId 标识会话，turnId 和 runId 标识一次运行，bindingId 及授权代次决定复用范围。上下文显示可使用上轮快照，结算和审批清理需要本轮证据。现有单元测试常先创建完整归属行、直接传入最终正文或绕过实际选择入口，因此覆盖了单个组件的规则，无法证明生产连接次序。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F28-01` | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2821–2853、3365–3393` | 普通最终消息写失败后仍可发完成通知且最终消息回执为空 | 完成先于写入确认 | 中 | 需兼容设计 |
| `F28-02` | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:639–669`、`apps/android/src/main/java/com/kiyori/data/engines/EngineEntities.kt:68–69` | 外部回合的目标登记时机与终态待交付队列均未闭合，冲突保护和重启恢复受限 | 持久状态前提缺失 | 高 | 需兼容设计 |
| `F28-03` | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:924–962、1395–1412`、`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1337–1375、1470–1474` | 取消超时放行后旧执行器仍可能改新轮状态、清审批，未知取消可显示空闲 | 清理及发布未统一按代际仲裁 | 高 | 需兼容设计 |
| `F28-04` | P2 | `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:580–595、1308–1314、1397–1443` | 新轮无用量事件时可将前轮计数写给新消息并刷新旧样本时间 | 展示数据充当本轮观测 | 中 | 否 |
| `F28-05` | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:1742–1753、2647、3314–3322` | 重复工具参数帧被投影丢弃后仍推进估算及回调 | 重复确认仅覆盖投影内部 | 低 | 需兼容设计 |
| `F28-06` | P2 | `apps/android/src/main/java/com/kiyori/ui/engines/ConversationExecution.kt:483–495、623–665`、`apps/android/src/main/java/com/kiyori/data/engines/ConversationChoiceWriter.kt:165–206` | 契约中的一次性确认测试覆盖另一条写入路径，不能为实际点选和分支背书 | 声明、测试与入口分离 | 中 | 需兼容设计 |

### F28-01 普通回合的成功信号

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1533–1540、2769–2785、2821–2853` 先更新用户消息统计，再记录 ASSISTANT_PROJECTION_UPDATED、seal TURN_COMPLETED 并置完成意图。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1701–1735、1756–1778、3358–3393` 随后才调用普通最终 addMessageToChat。若该步抛普通存储异常，catch 只记日志，返回 false 表示不延迟，外层仍使 finalized 为真。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:356–378` 可在释放成功后通知续聊，`apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:38–50` 将未赋值最终消息补为 null。故障可出现 Completed 与空最终回执并存。

反证与边界。`apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:229–231` 委托 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1872–1899`，当前会话先更新内存再写管理器，`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:1223–1231、1784–1787` 传播写失败。流中可能已有安全快照，不能据此断言整个回答丢失。排除主动非持久发送和分段模式。`apps/android/src/test/java/com/kiyori/platform/services/core/MessageProcessingDelegateTest.kt:344–406` 测统计异常和释放次序，统计失败可继续的规则不可套到正文写失败上。

### F28-02 外部目标与恢复两处前提

1. `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1376–1393` 的 allocateAssistantMessage 只返回空对象，用当前毫秒加一，首次写入在 updateAssistantMessage。`apps/android/src/main/java/com/kiyori/data/engines/EngineRunRepository.kt:40–62` 仅插 run。`apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt:57–72` 在首次检查点前按时间戳查库，正常新时间戳尚无对应行，空、歧义和异常都可返回 null。runner 未检查返回值。`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:755–769、1445–1455` 随后走普通消息口，`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:1691–1699、1738–1745、1761–1769` 按时间戳更新或插入。没有看到随后补登当前 run 的生产调用。
2. `apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt:231–242、255–273、286–320、440–488` 有目标时可检查原消息、变体修订并 CAS。无目标时仍拒绝同时间戳多行、非助手及部分修改，但相同前缀可被接受，CAS 使用恢复时读到的修订，无法识别此前同前缀手改。是否真的覆盖取决于手改、核对及调用顺序。
3. `apps/android/src/main/java/com/kiyori/data/engines/RunJournal.kt:288–317` 经 `apps/android/src/main/java/com/kiyori/data/engines/EngineRunRepository.kt:154–169` 到 `apps/android/src/main/java/com/kiyori/data/engines/EngineDao.kt:75–93`，更新 phase 等列而未更改默认 LEGACY_UNKNOWN。生产 main、compatibility 的 Kotlin 中未见新回合写 PENDING 的调用。`apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt:1571–1574` 启动调用没有传本地正文查询。`apps/android/src/main/java/com/kiyori/data/engines/DeliveryRecovery.kt:47–82` 默认扫描至多 32 条 PENDING，默认查询返回 null。即便手工构造 PENDING，也不能凭空补全正文。`apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt:275–283、409` 保留部分且标未核实有其必要性。
4. `apps/android/src/test/java/com/kiyori/data/engines/MessageTargetOwnershipTest.kt:198–234、241–268` 先插入消息与 PENDING，显式 registerTurnTarget，恢复用例另注入最终正文。它证明已有锚点可保护编辑和本地交付，不覆盖以上真实创建顺序。风险窗口在远端终态后、本地最后一笔写入前，禁止通过重开付费轮消除缺口。

### F28-03 有界等待与迟到清理

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:244、907–962` 先取得取消权，外部 interrupt 和等待共 4 秒，再取消并等待最多 5 秒。超时后仍进入释放流程。若 A 卡在 NonCancellable 收尾，B 在槽清空后获准，A 的 `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1340–1347、1373–1383、1457–1474` 虽按 runId 移除活跃实例，却按 chatId 清 pending、更新活动和输入状态。`apps/android/src/main/java/com/kiyori/platform/services/core/PendingInteractionStore.kt:117–132` 的 clearChat 删除整组，未用已有完整身份匹配。A 的 releaseIfMatches 会被拒，但不能撤销前面的写入。同引擎串行门可缩小审批重叠，释放 gate 后的收尾及 B 的排队状态仍需保护。具体交错待测。

`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:614、1317–1325、1348–1367` 捕获任意 CancellationException 都设 USER_STOP 并重抛，派发后无终态可结算 UNCERTAIN，输入回执却可能沿用 Idle。普通路径 `apps/android/src/main/java/com/kiyori/runtime/chat/AssistantTurnCancellation.kt:30–45` 区分明确停止与未知取消。ACP 自身有 `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpEngineAdapter.kt:224、254、836` 的 8 秒通知宽限，外层 4 秒即取消 Job，两者不能简单相加。`apps/android/src/main/java/com/kiyori/ui/engines/ExecutionBranches.kt:107` 另有按 runId 直接 interrupt 入口，须区分验证。`apps/android/src/test/java/com/kiyori/runtime/engines/acp/AntigravityProtocolTest.kt:266–289` 注入 150 毫秒测试，`apps/android/src/test/java/com/kiyori/platform/services/core/ExternalEngineTurnRunnerTest.kt:197、318` 覆盖排队取消与尾部落地，均需补跨轮超时交错。

### F28-04 至 F28-06 的影响限定

- F28-04。`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:632–651、1172–1196` 用旧快照避免上下文环闪空，ACP 按轮前基线累计。若 B 有正文却完全没有 UsageObserved，latestUsage 仍可含 A 的 lastInputTokens 等，hasReportedUsage 因而为真。`apps/android/src/main/java/com/kiyori/ui/engines/ConversationStatusProjection.kt:227–228` 已区分两个观测标志，结算没有照用。`apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt:1479–1488` 调 `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:226–254` 的 saveUsage 时虽核对 revision 与恢复代际，仍可刷新旧样本时间、清除压缩前标记。`apps/android/src/main/java/com/kiyori/capability/engines/EngineEvents.kt:144–164` 的累计与上下文分离、`apps/android/src/test/java/com/kiyori/runtime/engines/acp/AntigravityProtocolTest.kt:26、60` 的稀疏合并属已有保护。限宿主报告偏差，不能推断供应商多收费。
- F28-05。`crates/kiyori_runtime_jni/src/committed.rs:143–156` 对重复回执不下发 usage，`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3046–3048` 仅返回 projection。processCommittedResponsesStreamingEvent 内部见空 update 返回，外层仍按原始 type 调 recordToolArgumentProgress。非空 delta 且未报输出时每次至少估 1，已报输出时仍回调。`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesCommitBoundaryTest.kt:34–51` 断言投影无 usage，未覆盖外层估算。无重复工具执行证据。
- F28-06。`docs/doc-src/contracts/unified_accounts_and_engines.md:45` 描述 ChoiceConsentToken 与 VersionStamp。生产点选见 `apps/android/src/main/java/com/kiyori/ui/engines/EngineModelPanel.kt:537、1051、1281`，commitModelSelection 将 firstChatGptPlanConfirmed 设真并决定分支或 applyChoice。实际在位写入经 `apps/android/src/main/java/com/kiyori/data/engines/EngineBindingRepository.kt:76–83` 到 `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:370–377`，有身份检查、expectedRevision 和原子加密写。按精确类名检索 apps/android/src 的 Kotlin，ConversationChoiceWriter 仅声明、测试 import 和一次测试构造，`apps/android/src/test/java/com/kiyori/integration/ai/engines/ModelDirectoryIdentityTest.kt:127–183` 使用测试存储。不能由此宣称用户未经同意即被收费，也不能据此删除旧绑定兼容或另设选择存储。

## 5. 分阶段打磨与重构方案

以下均为后续开发工单。按文件划分写权限，同一工单可内部分提交。B、C 先约定接口，再按依赖顺序联调。共同发布前必须通过相应验证，不能让新旧写端同时生效。

### Phase 1（低风险快赢）

- **28-A / F28-05** 仅改 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt` 和 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RustResponsesRoomToolIntegrationTest.kt`。将参数进度放到非空 update、工具开关及类型校验后，移除持久分支外层重复入口。保留非持久路径；整体回退该局部提交即可，不改 JNI 或协议。预期每个已确认的新参数片段只估一次。
- **28-B / F28-04、F28-03 外部执行、F28-02 调用端** 独占 `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt`、`apps/android/src/main/java/com/kiyori/platform/services/core/PendingInteractionStore.kt`、`apps/android/src/test/java/com/kiyori/platform/services/core/ExternalEngineTurnRunnerTest.kt`。先以本轮真实观测字段生成消息指标，显示沿用 priorUsage，零与缺失分开。保存仍按原 binding、revision、restoreGeneration 验证。无新样本不调用 saveUsage，只有实际压缩后上下文才能刷新压缩标志。先交付可独立验证的计数改动，其余按 Phase 2 接线。

### Phase 2（核心治本）

- **28-C / F28-02 持久端** 独占 `apps/android/src/main/java/com/kiyori/data/engines/EngineDao.kt`、`apps/android/src/main/java/com/kiyori/data/engines/EngineRunRepository.kt`、`apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt`、`apps/android/src/main/java/com/kiyori/data/engines/RunJournal.kt`、`apps/android/src/main/java/com/kiyori/data/engines/DeliveryRecovery.kt`、`apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt`、`apps/android/src/test/java/com/kiyori/data/engines/MessageTargetOwnershipTest.kt`。原 Room writer 内提供 `prepareHostedTarget(runId, binding, assistant): MessageTarget`，在同一事务创建唯一助手行、PREPARED 和原始主键目标，校验发送者、chat、变体和 revision，失败禁止派发。检查点按 generation 和 revision CAS 推进预期值。仅已登记的新 run 在终态 CAS 同时置 PENDING，最后一次交付原子标 DELIVERED。启动按原目标读取已有可信终稿，取不到则明确部分未核实，绝不把任意流中前缀提为终稿。不得批量改旧 LEGACY_UNKNOWN。保留用户手改冲突、删除及变体切换语义，避免空壳误显示。C 同时把压缩后样本的判据传给现有统计回调，不另存计数。
- **28-D / F28-01、F28-03 准入、F28-02 发布口** 独占 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt`、`apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt`、`apps/android/src/main/java/com/kiyori/platform/services/core/TurnPublicationPort.kt`、`apps/android/src/test/java/com/kiyori/platform/services/core/MessageProcessingDelegateTest.kt`。普通模式分离 Provider 完成与最终正文确认，按 `persistFinal(...): ChatMessage` 返回写入快照。只有成功后才写投影完成审计、seal、绑定回执、允许完成通知。存储失败显式 Error，已有安全前缀保留，审计或朗读失败单独处理，避免再次写消息。非持久、分段、摘要与重生成保留各自语义。绑定外部发布口到原 receipt，给 B 可核对的取消来源和当前代际，禁止持槽锁做 IO。等待超时显式保留待核对状态，先隔离旧发布权再放行新轮。
- **28-B 第二阶段** 用 C 的登记结果替换时间戳猜测。sink 检查 event.runId，活动变换按 `updateActivity(chatId, expectedRun, transform)` 原子比较，按实际 session、请求身份清理审批，避免把 Codex 远端 turnId 当作本地 runId。释放资源只认原实例，异步返回再验代际。依 D 传入的取消来源区分预期停止、未知中断和终态已确定后的附属取消，协调 ACP 宽限，不把未确认结果改成已撤销。

B 的用量提交可单独撤回。C、D 与 B 的生命周期接线合并验收，若发现重复助手行、审批被清或旧代污染，整体撤回相关接线，保留原账本与已确认状态。旧版本若不能安全识别新目标则停止回写并显式报冲突，不切回猜测写入。D 的普通收尾单独回退时保留失败阻断，统计或通知异常不触发推理。

### Phase 3（长尾清债）

- **28-E / F28-06** 独占 `apps/android/src/main/java/com/kiyori/ui/engines/ConversationExecution.kt`、`apps/android/src/main/java/com/kiyori/ui/engines/EngineModelPanel.kt`、`apps/android/src/main/java/com/kiyori/data/engines/ConversationChoiceWriter.kt`、`apps/android/src/test/java/com/kiyori/integration/ai/engines/ModelDirectoryIdentityTest.kt`、`docs/doc-src/contracts/unified_accounts_and_engines.md`。用现有 bindingRepository 适配生产与测试共用的选择校验，原本需要确认的资金切换才消费匹配身份、修订和有效期的确认。分支检查同套输入。保持原点选策略、历史身份隔离及唯一加密写入端。对齐契约与真实入口，不引入第二份选择。若空会话或旧绑定行为改变，回退整组选择接线，保留现有存储与明确拒绝。

## 6. 兼容性、风险与红线核对表

| 边界 | 白名单及约束 | 放行与回滚条件 |
| --- | --- | --- |
| 身份与进程 | 自有 0.1.0 / 1、com.kiyori、com.ai.assistance.operit 和 com.ai.assistance.operit.terminal 固定。Kotlin/Compose 与既有 Rust/JNI。:reader 不反依赖 :app，:nightmare 原 MainActivity、HarnessViewModel、执行器和命名空间，:webtoapp:shell、libraries/terminal 隔离 | 组件或模块差异超范围即撤回 |
| 兼容与协议 | `apps/android/src/compatibility/` Java、AIDL 与 JNI 名称、原生协议、旧路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` 受保护。A 仅调整既有 Kotlin 内部回调次序 | 不迁移协议、不改 native operation 编号，不静默更换模型、端点或引擎 |
| 数据及授权 | Room 执行、消息、工具账本、绑定、变体各归原 owner。保留历史 0/1 序号、旧无目标行、加密映射和 restoreGeneration。不改 schema、ObjectBox 版本及 UID 备份，配套凭据不入宿主 | 身份有冲突立即阻止，恢复只读核对。未知请求不自动 POST，不重演副作用，不伪造结果 |
| 离线和资料 | 保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、AAR、`local.properties` 和 `work/` 证据。克隆缺输入非缺陷 | 不强制联网，不改根 README、历史 TODO 及许可证原文，不把测试载荷和账户信息写入报告 |

## 7. 防退化制度与自动化守卫设计

1. A 以同一原文、序号及重复回执喂入生产 reader 与 writer，分别记录回调、估算、工具候选和真实领取次数。摘要冲突、写回滚、非法 UTF-8 必须在发布之前失败。已有 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RustResponsesRoomToolIntegrationTest.kt:174–261、301–351、423–452` 覆盖真实提交、权限、拒绝重领和结果失败，扩展至外层观察者。
2. C 从真实 allocate 开始，禁止测试预先插入目标和 PENDING。记录首次 RPC 前 Room 目标、每个检查点修订、终态事务和启动恢复后的行数。对同前缀编辑、变体切换和删除做断言。D 强制最后一次写失败但先前快照成功，断言 Error、完成通知为零、无二次提交。另测仅朗读失败不影响已确认正文。
3. B、D 使用可控时钟和屏障暂停 A 的 close、finally、审批回包及统计，让 B 排队或已获准，再释放 A。断言旧清理只能减少旧实例资源，不改变 B 的回执、活动、输入、审批及计数。用量矩阵含上轮有值、本轮缺失、本轮明确零、仅上下文、压缩后仅账单。E 从真实点选进校验，使用过期授权、旧版本和二次确认断言无写入。
4. 将下节定向用例加入现有变更验证范围。命中执行、选择、Room 或 JNI 目录时必须有对应测试实际运行记录，过滤到零项不放行。行为断言优先于符号统计，不以生产出现某个类名代替端到端检查。

## 8. 后续实测与 `verification_pending` 清单

均为后续在具备 Android、Rust、JNI 及测试输入的开发机串行执行的建议。现有测试须先加入所述场景，模拟协议端仅用脱敏夹具。下列结果本轮均未执行。

| 编号 | 状态 | 建议命令及场景 | 验收判据 |
| --- | --- | --- | --- |
| V28-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MessageProcessingDelegateTest"`，普通最终写失败、朗读失败和重生成争槽 | F28-01，失败无完成通知、无成功空回执，已确认正文不被朗读异常抹去，同 chat 只受理一轮 |
| V28-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MessageTargetOwnershipTest" --tests "*RunJournalCrashAndMigrationTest"`，终态后关闭重开同一测试库 | F28-02，首次派发前已绑定唯一主键，核对编辑冲突，PENDING 能进入扫描，可信终稿只交付一次，无证据保留部分，零新增推理 |
| V28-03 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ExternalEngineTurnRunnerTest" --tests "*AntigravityProtocolTest" --tests "*TurnStartCorrelatorAndStagedLinkTest"`，两种停止入口，跨 4/5/8 秒边界 | F28-03，旧代不改新轮，未知中断显式待核对，旧 session 关闭一次，不重发 start 或 prompt |
| V28-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ExternalEngineTurnRunnerTest" --tests "*AntigravityProtocolTest"`，同绑定连续两轮及冷启动 | F28-04，旧用量可标上次，缺报不写本轮指标、不刷新旧时间，明确零有效，累计、上下文和账号额度分离 |
| V28-05 | verification_pending | `cargo test -p kiyori_core committed_responses` 后执行 `./gradlew.bat :app:testDebugUnitTest --tests "*OpenAIResponsesCommitBoundaryTest" --tests "*RustResponsesRoomToolIntegrationTest" --tests "*ServerSentEventReaderTest"` | F28-05，重复参数估算与回调增量均为零，错误候选不可见，0/1 起点、4 MiB 边界及坏码点符合原合同 |
| V28-06 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ConversationChoiceRestoreTest" --tests "*ModelDirectoryIdentityTest" --tests "*AcpTranscriptTest"`，再在隔离测试设备以 `adb shell am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori` 检查空白与历史会话切换 | F28-06，浏览零写入，旧修订和账号失效被拒，跨引擎保留原历史，套餐不走 Hosted，ACP load 不泄入旧事件 |
| V28-07 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ModelRequestCompilerTest" --tests "*ResponsesRequestSharedParityTest" --tests "*OpenAIProviderAttemptBoundaryTest" --tests "*OpenAIResponsesSubmissionFaultInjectionTest" --tests "*OpenAIResponsesExternalCancellationTest" --tests "*AssistantReplayHistoryProjectionTest" --tests "*EnhancedAIServicePureLogicTest"` | 官方与兼容能力隔离，未知提交仅原 POST，已知 ID 仅同响应续接，EOF 不造成功，末轮无新工具，旧历史闭合与原始审计同时保全 |

### 可核验源码摘录

#### F28-01 · completeAssistantResponse 的完成意图

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2852-2853`

```kotlin
        state.shouldNotifyTurnComplete = true
        state.finalInputStateAfterSend = EnhancedInputProcessingState.Completed
```

这里已置完成和通知标志。普通持久发送还要经过下方最终写入，验收要把这两项与同一回合的最终消息回执合看。

#### F28-01 · finalizeMessageAndNotify 的普通异常分支

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:3389-3393`

```kotlin
        } catch (e: Exception) {
            // 收尾失败时不能再次保存未经投影的正文，否则下一轮会重新暴露未闭合工具事务。
            AppLogger.e(TAG, "消息收尾失败，未写入不安全的部分消息", e)
        }
        return false
```

同函数 3365–3370 行先持久化再发最终消息。若写入抛一般异常，这里记日志后仍返回“不延迟”，该布尔值不能证明落库成功，也不能据此推断此前的流快照已丢失。

#### F28-02 · execute 登记回合目标

`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:664-669`

```kotlin
            deliveryCoordinator?.registerTurnTargetByTimestamp(
                chatId = plan.chatId,
                messageTimestamp = assistantMessage.timestamp,
                variantIndexAtStart = assistantMessage.selectedVariantIndex,
                hostedRunId = runId.value,
            )
```

已分配时间戳即尝试登记，调用点没有接收登记结果。应以尚未插入助手行的真实顺序验证首次检查点。

#### F28-02 · registerTurnTargetByTimestamp 的唯一行条件

`apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt:62-65`

```kotlin
    ): MessageTarget? = runCatching {
        val matches = database.messageDao().getMessagesByTimestamp(chatId, messageTimestamp)
        val exact = matches.singleOrNull() ?: return null
        registerTurnTarget(
```

零条或多条都无法在此绑定目标。已有唯一行时仍能进入正式登记，预插行的测试只能证明该分支。

#### F28-02 · recoverPendingTerminalDeliveries 的投递条件

`apps/android/src/main/java/com/kiyori/data/engines/DeliveryRecovery.kt:68-71`

```kotlin
                val fresh = engineDao.getRun(run.runId) ?: return@withLock
                if (fresh.deliveryState != RunDeliveryState.PENDING.name) return@withLock
                val phase = runCatching { EngineRunPhase.valueOf(fresh.phase) }.getOrNull() ?: return@withLock
                if (!phase.isTerminal || phase == EngineRunPhase.UNCERTAIN) return@withLock
```

恢复者复读后只接收 PENDING 且终态确定的记录。对照 EngineEntities.kt 第 68–69 行的 LEGACY_UNKNOWN 默认值，不能把缺少证据的旧记录批量转成待投递。

#### F28-03 · execute 收尾中的 clearChat

`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1340-1344`

```kotlin
                    activeSessions.computeIfPresent(plan.chatId) { _, existing ->
                        if (existing.runId == runId) null else existing
                    }
                    pendingInteractions.clearChat(plan.chatId)
                    waiting.remove(plan.chatId, slot)
```

同一清理段对活动实例核对 runId，对等待槽指定 slot，清交互只传 chatId。需让旧轮迟到并观察新轮待审批是否保留，单看活动实例无法验收。

#### F28-04 · execute 读取 priorUsage

`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:580-582`

```kotlin
        val priorUsage = _activityByChat.value[plan.chatId]?.takeIf {
            it.engineId == plan.engine.value && it.usageBindingId == plan.bindingId.value
        }?.usage
```

这里要求引擎及绑定相同，随后第 594 行将历史用量交给新活动展示。验证样本应固定绑定，让下一轮有正文且无用量事件。

#### F28-04 · execute 判定 hasReportedUsage

`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1416-1419`

```kotlin
                                val turnCacheWrite = latestUsage?.lastCacheWriteTokens
                                val turnReasoning = latestUsage?.lastReasoningOutputTokens
                                val hasReportedUsage = turnIn != null || turnOut != null || latestUsage?.lastTokens != null
                                val hasReportedCache = turnCacheRead != null || turnCacheWrite != null
```

第 1397 行按本轮活动取出的快照仍可带有前轮值，非空字段即可触发报告标志。应分别核对消息统计与展示上下文，不推断实际计费。

#### F28-05 · processCommittedResponsesStreamingEvent 的 update 判定

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:2647-2649`

```kotlin
        val update = projection.optJSONObject("update") ?: return // writer 确认的重复事件不重发。
        val eventType = event.getString("type")
        state.lastResponsesEventType = eventType
```

缺少 update 时只退出当前投影处理。重复帧的用量验收还需观察外层进度回调。

#### F28-05 · processStreamingResponse 的工具参数进度

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3319-3322`

```kotlin
                            processCommittedResponsesStreamingEvent(context, jsonResponse, projection, state, emitter, onTokensUpdated)
                            if (jsonResponse.optString("type", "") == "response.function_call_arguments.delta") {
                                emitter.recordToolArgumentProgress(jsonResponse.safeStringOrEmpty("delta"))
                            }
```

调用者仍按原始事件类型记进度。重放同一非空参数帧时，应同时断言估算和回调均不再增加，此处没有重复执行工具的证据。

#### F28-06 · commitModelSelection 的选择分流

`apps/android/src/main/java/com/kiyori/ui/engines/ConversationExecution.kt:488-493`

```kotlin
        val normalized = candidate.copy(firstChatGptPlanConfirmed = true)
        val requiresNewConversation = !sameRuntimeIdentity && (bound || history)
        if (requiresNewConversation && branch != null) {
            branch.invoke(normalized, "")
            close()
        } else {
```

实际点选先复制确认标志，再按当前会话条件决定是否开分支。第 494 行在另一支交给 applyChoice，测试须从这两个入口验证身份和修订。

#### F28-06 · ConversationChoiceWriter.commit 的一次性确认

`apps/android/src/main/java/com/kiyori/data/engines/ConversationChoiceWriter.kt:196-201`

```kotlin
                if (storedToken == null || !storedToken.isValidFor(cmd.chatId, cmd.key, live.currentRevision, now)) {
                    ChoiceCommitResult.NeedsConsent(impact)
                } else {
                    // Single-use token: consume before CAS write
                    pendingTokens.remove(storedToken.tokenId)
                    executeCasWrite(cmd, live, row, fundingConfirmed = true)
```

这一分支会检查并消费确认令牌。它可独立成立，不能证明前述点选已经过该函数，也不能由路径不同推断已发生未经确认的消费。
