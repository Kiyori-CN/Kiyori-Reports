---
id: "70"
wave: 12
title: "长对话摘要、裁剪与上下文重放"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/runtime/chat/", "apps/android/src/main/java/com/kiyori/runtime/api/chat/", "apps/android/src/main/java/com/kiyori/platform/services/core/", "apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt", "apps/android/src/main/java/com/kiyori/runtime/engines/codex/", "apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt", "apps/android/src/compatibility/java/com/ai/assistance/operit/", "apps/android/src/test/java/com/kiyori/", "docs/doc-src/contracts/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261218-full", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 3
verification_pending_items: 10
---

# 70 长对话摘要、裁剪与上下文重放

[热点](#2-现状量化画像与热点分布) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [原码](#可核验源码摘录)

**新摘要需要承接旧摘要。** 手动插入时排除了上次摘要，下一轮却从最新摘要开始读。即使提交时逐条比对通过，早期约束也可能从请求中消失。原始消息仍保留。

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 与 YAML 一致。按两库 AGENTS、产品 CONTEXT 及 `docs/doc-src/contracts/ai_execution.md:429-445,472-501,650-666` 核单一写者、闭合重放、失败可见和阈值。Codex 按 `docs/doc-src/contracts/unified_accounts_and_engines.md:54-59` 单列。静态核对，无构建、测试、联网或真实对话取样。时序和阈值例子均为合成判据。

- `git ls-files 'apps/android/src/**/*.kt'` 共 3,891 文件。`git grep -c -E 'ConversationCompactionContract|ConversationSummaryTranscriptFormatter|ConversationToolResultPruner|ConversationInputProjection|SummaryHookRegistry|CodexCompactionCoordinator' HEAD -- 'apps/android/src/**/*.kt'` 得 24 文件、124 行，含导入和声明，main 13、compatibility 1、test 10。六个核心文件全读，按 DAO、变体、分支、消息协调、ToolPkg、RPC 反查调用。其余 3,867 无这组字面命中，未逐文件全读。未推断模型质量、容量或故障频次。
- `20261218-full/CHAT-03` 原文 `01-综合审查/2026-12-18_全产品只读审查/03-Chat.md:40` 关注切聊天取错历史，跟踪为已修复待验证。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1538-1557` 已按明确 chatId 读取，不重复报错配。A–E 施工图按六个核心类名无命中，B 图 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:1004,2520` 涉及适配器结算与依赖，沿用 F39-02/G303/W088。
- 对照[总索引](../00_MASTER_INDEX.md)、[46](46_synthesis_dedup_and_conflict_resolution.md)、[48](48_synthesis_redlines_and_compatibility_audit.md)、[50](50_synthesis_execution_work_orders.md)。F19-04/G146、F28-01/G213、F28-03/G215 归 W020，F28-02/G214、F28-04/G216 外部交付与旧用量归 W029，F29-03/G221 分支审计截取归 W030。排除普通终稿确认、执行登记、工具授权和审计截取。F12-02/G090 的严格读取沿 W030/61A，W039、67-D 和本题分别消费，只计压缩重算误放行。
- [61](61_chat_archive_lifecycle.md) F61-03 的导入同时间戳、[62](62_multimodal_attachment_binding.md) 附件、[63](63_persona_prompt_activation.md) F63-06 绑定、[64](64_provider_quota_scheduling.md) 请求调度、[65](65_usage_cost_reconciliation.md) 计量、[66](66_hosted_search_provenance.md) F66-06 至 08 搜索格式、[67](67_memory_rebuild_autosave.md) F67-07 重建和[68](68_memory_retrieval_ranking.md) 评分不重复。这里的失败重试仅指下一次手动提交的摘要豁免。

## 2. 现状量化画像与热点分布

| 热点与数量 | 路径 | 保护与边界 |
| --- | --- | --- |
| 本地生成 3 处 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:2572-2652,2795-2973,3052-3197` | 切片、发送前、通用共用 compactionMutex 和计划器，显式传 ProviderRequestContext 为 2/3。第 1580 行发送前保留最新完整问答 |
| 计划 1 处 | `apps/android/src/main/java/com/kiyori/runtime/chat/ConversationCompactionContract.kt:161-245,247-307,350-366,378-497` | 先验整窗再验前缀。只把 AI 协议视图有效终态当结果，按名、ID、顺序闭合。summary 仅允许首行，提交再查右邻。指纹每行 10 项，含顺序、正文、所选变体和变体数 |
| 提交 1 处 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:268-276,2041-2115,2123-2164,2262-2277,2382-2416` | 水合所选正文，按聊天加锁重读闭区间和第一条后继，核路由，分配锚点间时间，正文与提交事件共用 mutateAndAppendEvent。无空位拒绝 |
| 工具正文 2 级字符预算 | `apps/android/src/main/java/com/kiyori/runtime/chat/ConversationToolResultPruner.kt:59-65,105-148,189-217,222-242` → `apps/android/src/main/java/com/kiyori/runtime/chat/ConversationSummaryTranscriptFormatter.kt:45-96,144-162,165-195` | 单项 16,384，总计 120,000 个 UTF-16 单元。短项先占，余量分配含标记，首尾保护代理对。每调用最多展示 12 个参数。只改副本，不覆盖普通正文、上次摘要、系统规则或最终请求 Token |
| Hook 3 阶段 | `apps/android/src/main/java/com/kiyori/runtime/chat/hooks/SummaryHookRegistry.kt:51-98` → `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:215-293,360-375,392-414,439-465` | 准备、发送、生成后分别派发。发送前再转纯文本，生成后再净化。是否采用改写另验 |
| 工具重放 2 种 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:804-832,841-869` → `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt:15-70` | 原生保留 typed 节点，XML 模式剥重放元数据并按原序改角色。动态计划与名册对 USER 末轮去重。历史附件失效只改副本 |
| Codex 2 路 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexCompactionCoordinator.kt:71-107,126-154,157-191`、`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:276-278,319-375,400-426` | 手动按 binding 互斥并取单会话许可，恢复线程核提供方。启动 RPC 限时 20 秒，随后等完成 90 秒。自动观察另建记录，不生成本地 summary |

定向数 `@Test` 行，`apps/android/src/test/java/com/kiyori/runtime/chat/ConversationCompactionContractTest.kt:12-488` 21、`apps/android/src/test/java/com/kiyori/runtime/chat/ConversationSummaryTranscriptFormatterTest.kt:18-206` 6、`apps/android/src/test/java/com/kiyori/runtime/chat/ConversationToolResultPrunerTest.kt:10-122` 6、`apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjectionTest.kt:11-111` 11、`apps/android/src/test/java/com/kiyori/runtime/chat/AutoCompactionThresholdTest.kt:10-20` 1，合计 45。另核 `apps/android/src/test/java/com/kiyori/data/repository/ChatHistoryManagerHardeningTest.kt:58-105` 落库和 `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexRpcTranscriptTest.kt:259-347` 自动去重、手动未确认。以上均未执行。

## 3. 制度性与根因诊断

### 三个区间

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1162-1198` 固定目标后调用切片。点击 user 时排除该行，点击 ai 时含该行。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:115-130` 找到最近摘要，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatContentDao.kt:189-201,372-385` 使用严格大于。设 S0、U1、A1、U2 依次为 100、200、300、400，点击 U2 只得 U1、A1。`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:812-819,1146-1152,1263-1268` 因此得到空 previousSummary。S1 落到 A1 和 U2 之间，下一轮从 S1 开始。历史可有多行摘要，运行态应从一个承接前文的检查点开始。

切换 A1 变体或修订正文会改变指纹，修改被排除的 S0 则不在比较域。无后锚时正常追加允许，紧邻 summary 已拒绝。`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3402-3457,4280-4299` 创建分支按上界复制消息和变体，读端按目标找最近摘要。分支截在 A1 与截在 S1 应分别得到旧、新检查点，不改变审计继承策略。

### 预算和失败重试

`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:400-408` 有普通与严格读路。`apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:227` 已给处理器严格读。重算另走普通读，`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:576-611` 仍能用空列表组估算。若只在重算时读取失败，后续严格读恢复，门禁可能按小窗口放行，实际请求使用长历史。严格小于阈值本身正确。

两轮 U1/A1、U2/A2 保留第二轮时，失败标记只有首轮指纹与 U2 时间等计划信息。仅改 A2、改发另一条草稿或改变附件，候选计划仍可能相等。即使新值在 70% 到 92% 之间，也未证明它是原重试。已有测试明确接受同请求 919/1000 一次，拒绝 920/1000、未知窗口和路由变化。保留此行为，不引入自动重提。

切片的生成身份缺口可沿参数追到审计。参见 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:791-801,1147-1152` 中参数缺省为 null，`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:3383-3395` 直接透传，`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:204-210,439-454` 只在上下文存在时写失败事件。范围限生成服务内非取消异常，不能推断所有审计均缺失。

### 文本、调用和回执

`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:1110-1142,1161-1175` 将裁剪副本投影为纯文本，附回顾后再校验。真实调用 A、B 和结果 A、B 可跨 AI 行，结果 B、A 或夹入 user 不能当作合法闭合。裁剪至零也不能创建结果、删除原调用或改审计。`docs/doc-src/package-dev/toolpkg.md:186-190,810-829` 示例改 summaryPrompt 可工作，差异在直接交 preparedHistory，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgSummaryHookBridge.kt:118-129,206-214` 确实可传此列表。

Codex 手动监听先于 resume 属必要保护，空 RPC 应答本身不会成功。现有完成对象也接受旧通知，恢复期旧通知可先占结果。自动路径按 itemId 去重，旧通知先到时缺稳定 ID。`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1074-1092` 每次事件都追加提示、做检查点并尝试记账，不能指望下游自动合并。

## 4. 发现清单（Findings）

仅计本题 P0 0、P1 5、P2 3。条件风险须按第 8 章复核，未见直接紧急阻断。

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F70-01 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4229-4242,4251-4273`、`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:812-819` | 已有摘要后再插入，旧任务事实既未传入也未纳入提交比对，重放可能丢早期约束 | 切片左界开区间与累计摘要语义冲突 | 中 | R48-06 历史只增 |
| F70-02 | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:565-569,716-744,2904-2913`、`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4220-4225` | 提交后读错返回空集，低估值可被保存、发布并放行冻结输入 | 门禁使用容错展示读端 | 中 | R48-03 失败须可见 |
| F70-03 | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:68-86,1572-1599,2868-2873`、`apps/android/src/main/java/com/kiyori/runtime/chat/ConversationCompactionContract.kt:217-242` | 同前缀下换草稿、改保留轮或更改规则后手动发送，仍可能用旧失败标记跳过一次压缩 | 区间快照不代表完整重试输入，未触发计划时也未消费 | 中 | R48-02/03 禁新增绕过 |
| F70-04 | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:2611-2620,2864-2866,3127-3129`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:362-369,439-454` | 切片生成失败时缺本地请求关联，跳过 COMPACTION_FAILED，可能只见已请求。界面报错不能补齐审计 | 三个调用点之一省略可空上下文 | 低 | R48-03 不补发 |
| F70-05 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:253-261,279-293,554-565`、`apps/android/src/main/java/com/kiyori/runtime/chat/hooks/SummaryHookRegistry.kt:91-98` | 首阶段自定义 preparedHistory，发送前无修改时重新拼默认列表，原先删除或重排的段落可能重新出现 | 用第二阶段的变化判断两阶段最终来源 | 中 | R48-05 保留 Hook 字段 |
| F70-06 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt:15-33`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:846-869` | 新用户正文讨论计划或名册标签，仅含一个开标签，已有动态上下文就可能漏附 | 文本包含判断充当本轮已注入标记 | 低 | R48-02 不改持久正文 |
| F70-07 | P1 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:325-359,400-412`、`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexCompactionCoordinator.kt:126-145` | 同线程旧通知或缺线程旧通知可以先完成等待，真正 v2 终态未至也可显示成功并标记旧用量 | 监听有效期宽于操作，旧事件可直接确认 | 高 | R48-03/05 不改 RPC |
| F70-08 | P2 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt:188-213,265-274`、`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1074-1092` | 同一次自动压缩若先旧后新，或新旧之间夹两次完成通知，可能产生两次提示和审计 | 旧事件无 ID，仅向后按两步距离抑制 | 中 | R48-02 保留原始通知 |

## 5. 分阶段打磨与重构方案

完整路径先对 50 的 W 表，再核 51–69 第 5 章。以下为拟议施工分工，未取得旧单文件的第二份写权。各新测试均尚不存在，原用例仅读。按[69](69_tool_invocation_ledger.md) F69-01/02 的发布边界只验调用闭合，不改执行登记。`apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt` 由 66-C 独占。

### 阶段一　先修累计输入与提交后的门禁

- **70-A 历史投影维护者，F70-01 → V70-01、02、10。** 独占拟增 `apps/android/src/test/java/com/kiyori/data/repository/CompactionSliceChainTest.kt`。生产差量只交 W030/61A 的 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt`。在相同读事务内取最近摘要，已有时用现成含首行读取并套用右界，或把精确那一行和开区间正文按序水合，验证首行、唯一性与 chatId。无摘要保留原路径。禁止减一猜时间。沿原 plan 将 S0 纳入指纹，旧摘要不单独拼第二遍。无新问答仍拒绝。回滚只撤读端接线，不删除已提交摘要或补造旧摘要。
- **70-B 发送验证维护者，F70-02/03/04 → V70-03/04/05。** 独占拟增 `apps/android/src/test/java/com/kiyori/platform/services/core/CompactionSendBoundaryTest.kt`。全部生产差量串交 63-C 的 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt`。压缩后先以明确目标调用 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:404-408` 已有严格读，把结果直接交重算；失败不发布估值、不调用 onCompacted、不清冻结草稿，已提交 S1 保留。成功仍按 `window + pending < max × threshold` 判定。严格读设施归原单，不再建仓储。
- 63-C 对 FailedCompactionRetry 只保存进程内原标记和本轮比较值，纳入全窗指纹、冻结草稿版本、回复与有序附件身份、规则和预算版本。任何下一次目标提交先取走再决定是否适用，未触发也作废，缺版本禁止豁免，旧路由与 92% 边界不变。不落盘明文。三处复用 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderRequestContext.kt:37-51` 的 create，切片沿用 chatId、范围末时间、摘要独立索引 0，不冒充普通 AI 变体。让现有服务写一次失败，取消透传。按身份、重试、重算三小步反序撤销，失效标记丢弃，绝不清历史重发。

### 阶段二　固定摘要组装和重放投影

- **70-C 摘要格式维护者，F70-05 → V70-06、10。** 独占拟增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/SummaryPromptPipelineTest.kt`。生产差量仅交 63-D 的 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt`。优先采用第二阶段明确改变的 preparedHistory，若只改变 prompt 或 chatHistory 则按原规则重建，两者均未改变直接保留第一阶段结果。任一路径最后都执行 sanitizeSummaryPromptTurns。`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt` 仍归 63-D，只收承接与回顾断言。失败仅撤选择分支，保留发送前净化。
- **70-D 输入投影维护者，F70-06 → V70-07、10。** 独占 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt` 和 `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjectionTest.kt`。把 contains 改为当前投影末尾完整块比较，计划后可跟本次名册，合并处理一次，拒绝按正文中任意开标签判重。与本次两个完整块完全同尾时保持幂等，保留原文，不删除用户写的相似内容。63-D 只传同次两份已读值。XML 与原生转换均保序，搜索只接 66-C 投影副本。回滚先撤组合调用再撤局部比较，不碰历史附件或授权。

### 阶段三　区分引擎完成与兼容提示

- **70-E 压缩协调维护者，F70-07/08 → V70-08/09。** 独占 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexCompactionCoordinator.kt`、`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt`、拟增 `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexCompactionReceiptTest.kt`。手动操作只允许本次在途 operationId 推进和确认，未证实不调用 onCompleted。自动流以已有 reducer 的本轮 v2 itemId 集合去重，旧通知先暂存为兼容提示，见匹配 v2 后只发布一次；该轮无 v2 时在回合结束按已有旧协议语义结算，无法可靠关联的多条只保留诊断，不猜对应关系或吞不同 v2 ID。断线不伪造成功。
- W088 的 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt` 只收手动接线。保留先监听，resume 期间不满足本次等待，当前 start 请求边界内缓冲早到终态，核线程和可用 item 身份，受理后方消费。只有匹配的 v2 正常终态确认；缺关联、仅旧通知、超时或断线归 UNVERIFIED，明确拒绝或已知失败仍区分。W029 的 `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt:521-538,1491-1499` 和 ExternalEngineTurnRunner 只交单次回调断言。W022 的 `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:245-256` 保持原代际。先撤手动消费、再撤事件归并，保留未知与历史记录，不重复 compact。

## 6. 兼容性、风险与红线核对表

| 约束 | 实施边界和停线条件 |
| --- | --- |
| R48-01/04/05 | 自有版本 0.1.0/1、库 0.1.0、身份与 namespace、历史路由、AIDL/JNI、兼容目录、ToolPkg、原生和 XML 协议不变。reader 不依赖 app，Nightmare 原执行器与命名空间、独立 webtoapp:shell、上游及来源锁只读，terminal 仅父仓引用。需要修改协议即停 |
| R48-02/03 | Room 仍是历史写者，协调层只持本次任务，UI 不生成摘要。未知提交不重 POST、不换模型、不生成虚假结果，原响应只续同一 ID。保留失败、取消与拒绝差异 |
| R48-06/07 | 不重写旧摘要、变体、审计、分支、偏好或备份，不动 ObjectBox 版本、UID 及备份。保留离线输入与本机依赖，不读真实凭据。差异无法解释时停止发布，保留原数据 |
| R48-08/09/10 | 双语 README、许可、署名及历史验收证据冻结。新夹具只用合成数据，禁止以日志正文做快照。旧锁一处合并，验证不通过按依赖倒序撤回 |

## 7. 防退化制度与自动化守卫设计

1. 在 Room 夹具记录有序的时间、角色、所选索引与合成内容指纹。对同一前缀分别走切片、通用和自动路径，按各自右界比对传入的上次摘要次数与新消息集合。写前屏障分别切变体、改首行、追加尾行。逐项断言 Allow 或具体拒绝及持久行数，拒绝不能出现 COMPACTION_COMMITTED。
2. 假时钟与可控读取器把失败注入严格读、生成、提交、重算四处。记录摘要请求数、主请求数、失败事件、输入是否消费和锁释放。真实空集与读取异常分别断言。对冻结输入做单字段变化，未超阈值不得沿用豁免。断言不采集用户文本。
3. 比较原始历史、摘要副本、原生及 XML 出站四份结构。逐次检查 FIFO、调用名和 ID、终态数、总字符数与标记、代理对边界。将 Hook 前后值分开保存为测试内合成哨兵，确保末次净化后无原生工具调用。搜索投影只引用 V66-08、10 的结果。
4. 用本地通知序列按手动与自动分组，记录同一操作的完成次数和 usage 标记次数，单独计数两个不同 v2 项。任一未确认转成功、取消后回写、重复结算或零用例匹配都阻断该组；选测映射交 W003，CI 接线交 W014，不增第二套门禁。

## 8. 后续实测与 `verification_pending` 清单

每项均须另获验证授权，在产品根具备既有 Android 工具链、项目要求的本机输入及对应工单接线后串行执行。拟增类或扩展场景尚不存在，须先实现。Room 使用隔离测试库，模型和 RPC 用受控替身，不接生产。命令失败、无匹配或任一反例成立均不通过。

| 编号 | 状态 | 对应、前提和建议命令 | 样本、通过与失败判据 |
| --- | --- | --- | --- |
| V70-01 | verification_pending | F70-01，70-A 拟建 Room 夹具，`.\gradlew.bat :app:testDebugUnitTest --tests "*CompactionSliceChainTest"` | S0/U1/A1/U2，点 U2 与点 A1，另测无 S0。前两者只带一次 S0，运行态 S1/U2，原行不变；缺旧摘要、用户越界或双摘要同窗失败 |
| V70-02 | verification_pending | F70-01，70-A 拟建屏障及已有合同，`.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationCompactionContractTest" --tests "*CompactionSliceChainTest"` | 改 S0、切 A1 变体或改路由拒绝，原尾无锚追加允许，邻接摘要与无时间空隙拒绝。分支截在 A1 或 S1 分别保留正确摘要与所选正文；父子串写失败 |
| V70-03 | verification_pending | F70-02，70-B 拟建读取故障与现有绝对阈值，`.\gradlew.bat :app:testDebugUnitTest --tests "*CompactionSendBoundaryTest" --tests "*AutoCompactionThresholdTest"` | 只在提交后读取抛错，零主请求、无低估值发布、保留草稿和 S1。重算含输入在 240×1024 下差一才放行，相等或多一必须停；误放行失败 |
| V70-04 | verification_pending | F70-03，70-B 拟建双轮冻结夹具，`.\gradlew.bat :app:testDebugUnitTest --tests "*CompactionSendBoundaryTest" --tests "*ConversationSummaryTranscriptFormatterTest"` | 原请求 919/1000 只免一次，920、零、后台、换回复或附件、改 A2、改规则、夹入一次未触发发送均不免。任何旧标记复活或自动重发失败 |
| V70-05 | verification_pending | F70-04，70-B 拟建三个入口替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*CompactionSendBoundaryTest"` | 生成阶段非取消异常，三路各有独立执行身份及本聊天一条失败，零提交；取消透传、无失败伪报。漏记、重复或向另一会话写入失败 |
| V70-06 | verification_pending | F70-05，70-C 拟建 Hook 夹具，`.\gradlew.bat :app:testDebugUnitTest --tests "*SummaryPromptPipelineTest"` | 首段删合成哨兵，次段空操作不得恢复；次段显式列表优先，单改 prompt 可见。任一重现被删段或出站 typed 工具失败 |
| V70-07 | verification_pending | F70-06，70-D 已有类拟扩展，`.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationInputProjectionTest"` | 正文提及单个开标签、完整引文在中间、计划和名册连续两次注入、非 USER 结尾。保留引文、末尾各一份、非用户不变；覆盖或累积失败 |
| V70-08 | verification_pending | F70-07，70-E 拟建手动通知替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodexCompactionReceiptTest"` | 恢复期旧事件、缺线程、空应答、超时与断线不得成功。仅正确 v2 早到且受理后或正常到达完成一次，失败终态明确失败；多次确认或再提交失败 |
| V70-09 | verification_pending | F70-08，70-E 拟建自动序列和原测试，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodexRpcTranscriptTest" --tests "*CodexCompactionReceiptTest"` | 先旧后新、反序、间隔两个普通完成、重复同 ID、两不同 ID、只有旧通知。前四组各一条，双 ID 两条，单旧兼容保留；吞项或重复记账失败 |
| V70-10 | verification_pending | F70-01/05/06，70-A/C/D 共享验收，已有类与拟增组合断言，`.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationToolResultPrunerTest" --tests "*ConversationSummaryTranscriptFormatterTest" --tests "*ConversationCompactionContractTest" --tests "*ConversationInputProjectionTest" --tests "*SummaryPromptPipelineTest"` | 44 轮、总额 0/1/120000、单项 16384±1、代理对、跨行并行 A/B 和倒序。正常限内保序、原文不改、摘要无工具节点，未闭合拒绝；任一伪结果、断字符、重裁搜索或串错 ID 失败 |

### 可核验源码摘录

#### F70-01 · ChatHistoryManager.loadMessagesForCompactionInsertion

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4267-4272`

```kotlin
                chatContentDao.getMessagesForChatInRangeAsc(
                    chatId = chatId,
                    afterTimestampExclusive = latestSummaryTimestamp,
                    beforeTimestampExclusive = beforeTimestampExclusive,
                    upToTimestampInclusive = upToTimestampInclusive,
                ),
```

旧摘要构成排除边界。切片应带上该行验证和承接，右界按原点击保留。

#### F70-01 · AIMessageManager 的 previousSummary

`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:812-813`

```kotlin
        val lastSummaryIndex = messages.indexOfLast { it.sender == "summary" }
        val previousSummary = if (lastSummaryIndex != -1) messages[lastSummaryIndex].content.trim() else null
```

只查传入集合，排除左锚后没有单独补读。生成请求应仅携带一次旧检查点。

#### F70-02 · MessageCoordinationDelegate.recalculateStableWindowSize

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:565-569`

```kotlin
        return AIMessageManager.calculateStableContextWindow(
            enhancedAiService = service,
            chatId = chatId,
            chatHistory = chatId?.let { chatHistoryDelegate.getRuntimeChatHistory(it) }.orEmpty(),
            workspacePath = currentChat?.workspace,
```

即使有明确目标，这里也走普通读。压缩后续发须取得严格读成功的同一份历史。

#### F70-02 · ChatHistoryManager.loadRuntimeChatMessages

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4221-4225`

```kotlin
            } catch (e: Exception) {
                if (e is CancellationException) throw e
                AppLogger.e(TAG, "加载运行态聊天消息失败", e)
                emptyList()
            }
```

取消会继续传播，其他异常变为空集。不能用这种结果证明已降至阈值下。

#### F70-03 · FailedCompactionRetry.consume

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:83-86`

```kotlin
        val failed = failures.remove(snapshot.chatId) ?: return false
        return manualSend && failed == snapshot && maxTokens > 0 &&
            currentTokens > 0 && currentTokens * 100 < maxTokens * 92L
    }
```

取走后只比较计划、手动标志与窗口。保留单次限制，并确认整窗及冻结输入仍一致。

#### F70-03 · ConversationCompactionContract.plan

`apps/android/src/main/java/com/kiyori/runtime/chat/ConversationCompactionContract.kt:237-242`

```kotlin
                        rangeDigest = digest(sourceMessages),
                        routeIdentity = routeIdentity,
                        sourceMessageCount = sourceMessages.size,
                    ),
                sourceMessages = sourceMessages,
                tailMessages = tailMessages,
```

提交指纹只针对摘要覆盖范围，尾轮在快照之外。扩大重试比较域不能误伤正常追加的提交语义。

#### F70-04 · MessageCoordinationDelegate.summarizeConversationSlice

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:2613-2619`

```kotlin
                AIMessageManager.summarizeMemoryWithUsage(
                    enhancedAiService = service,
                    messages = compactionPlan.sourceMessages,
                    autoContinue = false,
                    isGroupChat = isGroupChat,
                    summaryCustomRules = readSummaryCustomRules(compactionPlan.snapshot.routeIdentity.configId),
                ) ?: return false
```

完整调用未传 providerRequestContext。对照第 2864 和 3127 行，切片也应独立关联原聊天。

#### F70-04 · ConversationService 的 COMPACTION_FAILED

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:442-448`

```kotlin
            providerRequestContext?.let { request ->
                try {
                    ConversationAuditRepository.from(context).appendEvent(
                        ConversationAuditEventRequest(
                            chatId = request.chatId,
                            category = "COMPACTION",
                            eventType = "COMPACTION_FAILED",
```

空上下文无法进入本分支。补齐上游身份即可复用已有记录点，禁止第二次登记。

#### F70-05 · ConversationService 的 beforeSendBasePreparedHistory

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:282-287`

```kotlin
            preparedHistory =
                ConversationSummaryTranscriptFormatter.sanitizeSummaryPromptTurns(
                    if (beforeSendContext.preparedHistory != beforeSendBasePreparedHistory) {
                        beforeSendContext.preparedHistory
                    } else {
                        buildSummaryPreparedHistory(
```

第二阶段未改列表会走重建，基准本身可能已由首阶段定制。无变化时应保留基准再统一净化。

#### F70-06 · ConversationInputProjection.withPlan

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt:17-20`

```kotlin
        if (current.kind != PromptTurnKind.USER || plan.isBlank()) return history
        // 单次追加：估算/发送或调用方重试都不能重复堆叠同一计划块。
        if (current.content.contains(PLAN_STATE_OPEN)) return history
        // 仅在当前轮去重与插件改写结束后追加，历史和持久化消息保持原样。
```

只要开标签存在即跳过，第 29 行名册同理。应识别完整尾部投影，不能清掉用户示例。

#### F70-07 · CodexEngineAdapter.executeThreadCompaction

`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:352-357`

```kotlin
                        "thread/compacted" -> {
                            completion.complete(
                                CompactionTransportOutcome.Completed(
                                    itemId = null,
                                    summary = p.optString("summary").takeIf { it.isNotBlank() } ?: "手动上下文压缩已完成",
                                ),
```

旧通知不带 itemId 也能先完成等待。只有本次手动请求的匹配 v2 终态可确认。

#### F70-07 · CodexCompactionCoordinator.requestManualCompaction

`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexCompactionCoordinator.kt:132-136`

```kotlin
                is CompactionTransportOutcome.Completed -> {
                    val doneAt = clockMillis()
                    runCatching { onCompleted(EngineCompactionOrigin.MANUAL, doneAt) }
                    publish(
                        CompactionPhase.COMPLETED,
```

完成回执会触发标记和发布，只有互斥锁不能保证终态属于该次操作。未核实不得进入此支。

#### F70-08 · CodexEventReducer 的 emittedCompactionItemIds

`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt:205-206`

```kotlin
                if (kind == EngineItemKind.CONTEXT_COMPACTION && completedState == "COMPLETED" && emittedCompactionItemIds.add(itemId)) {
                    lastCompactionAtSequence = eventSequence
```

规范终态按 ID 去重。旧通知先到时没有对应 ID 可供此集合命中。

#### F70-08 · CodexEventReducer.reduceNotification

`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt:268-273`

```kotlin
                if (lastCompactionAtSequence >= 0 && eventSequence - lastCompactionAtSequence <= 2) {
                    emptyList()
                } else {
                    val summary = params.optString("summary").ifBlank { "上下文压缩已完成" }.take(240)
                    val origin = if (activeTurnId != null) EngineCompactionOrigin.AUTO else EngineCompactionOrigin.UNKNOWN
                    listOf(EngineEvent.ContextCompacted(runId = runId, summary = summary, origin = origin))
```

只抑制紧随规范事件的旧通知。需分验反序、延迟与不同 ID 的独立事件。
