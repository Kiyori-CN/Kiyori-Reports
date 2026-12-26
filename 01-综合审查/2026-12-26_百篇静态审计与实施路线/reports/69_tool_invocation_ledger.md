---
id: "69"
wave: 12
title: "工具调用登记、同意与结果投递"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/data/", "apps/android/src/main/java/com/kiyori/runtime/", "apps/android/src/main/java/com/kiyori/feature/permissions/", "apps/android/src/compatibility/java/com/ai/assistance/operit/", "apps/android/src/test/java/com/kiyori/", "crates/kiyori_core/src/assistant/tool_invocation.rs", "crates/kiyori_runtime_jni/src/lib.rs", "docs/doc-src/contracts/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261217-subagents", "20261218-full", "20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 2
  p2: 3
verification_pending_items: 8
---

# 69 工具调用登记、同意与结果投递

最先核对同一次调用的两份记录。Room 仍说“结果未知”时，聊天端能拿到带终态标记的失败信封。已有测试验证执行器只调用一次，但尚未证明历史会等待真实回执。建议先分清执行事实与投递状态，再核对尝试、实际进入执行器与发布三种计数。

[范围](#1-审计目标范围前置基线与扫描方法) · [画像](#2-现状量化画像与热点分布) · [诊断](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [分工](#5-分阶段打磨与重构方案) · [兼容](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [待验](#8-后续实测与-verification_pending-清单) · [摘录](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

沿普通聊天的已解析调用，查明谁可批准、谁只可观察、谁实际执行、谁可以结束一个历史工具事务。仅对同一合法请求、重复回执、并行排队、审批后取消及本地存储中断做静态推演。两库 main 已核对，产品工作树干净，报告目录为本地交接。未运行工程、脚本、构建、测试，未联网或读取用户数据。completed 只表示静态审计完成。

依据两库 AGENTS、CONTEXT、`docs/doc-src/contracts/android_rust_runtime_boundary.md:99-105` 与 `docs/doc-src/contracts/ai_execution.md:3-8,43-55,57-66,225-231,434-459,613`。产品路径以 Kiyori 根目录为准，既有资料路径以 Kiyori-Reports 根目录为准。

| 基线 | 核对与本篇增量 |
| --- | --- |
| 正式批次 | `06-AI与Agent能力/2026-12-17_子智能体R1至R3复盘/Kiyori-Subagent-R1-R3-Gemini-20261217.md:303,418` 要求核对真实执行器、权限与次数。`01-综合审查/2026-12-18_全产品只读审查/08-Subagents.md:93-115` 的 SUB-07 指整批超额，现有同步预占是反证。下文核查反方向的虚耗和计数，排除 SUB-08 部分答案重复 |
| 施工图 | `work/20261226-wave0-arch-deadcode-docs/plan.md:1830,1947` 是服务与执行器体量清单。`work/20261226-blueprint-b-arch-deadcode/blueprint.md:2634` 是显示层核对。另在 A、C、D、E 的 blueprint.md 检索 ToolInvocation、tool_invocation，未见这条状态机施工单。无旧删除许可转用 |
| 01–50 | [28](28_ai_chat_execution_streaming_and_engines_audit.md) 第 70 行已有领取及重放框架。F28-01/G213、F28-03/G215 归 W020，外部引擎归 W029。F28-05/G217 留 28-A 的参数帧估算及原测试。仅看工具逐项终态。[29](29_subagent_workspace_plan_and_audit_trail.md) F29-01/G219、F29-02/G220 归 W030，不复算冻结的步数、审批或编排审计。[46](46_synthesis_dedup_and_conflict_resolution.md) 核 G，[48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 10 约束 [50](50_synthesis_execution_work_orders.md) 的执行 |
| 新篇 | 62 的媒体校验、[66](66_hosted_search_provenance.md) F66-06 至 08 的来源与裁剪只交断言，69 接 F66-07 发布差量。70 持 ConversationInputProjection。24 的产物位置、34 的词法清单与 45 的文案不作新发现 |

以 `git ls-files 'apps/android/src/**/*.kt'` 和 `git grep -l -E 'KiyoriToolInvocationCoordinator|ToolInvocationLedger(Entity|Dao)|ToolExecutionLifecycle|ToolResultPublication|ToolExecutionManager|ToolResponseBudget' HEAD -- 'apps/android/src/**/*.kt'` 按路径去重，再追调用、事务、异常分支、测试断言和消费者。扫描只定位符号，表中热点抽读具体路径，未逐行审完所有命中。别名、间接调用、生成代码及平台真实回执不由此证明。无 response 身份的普通 XML、人工与 Chat 入口仅查共用分支，不给它们套用持久去重承诺。未追每个插件、后台批准实现、真实网络或用户库。

## 2. 现状量化画像与热点分布

| 范围 | 分母与命中 | 重点 |
| --- | ---: | --- |
| app main | 2,433 / 26 | 登记、执行、发布、工具上下文与预算 |
| compatibility | 215 / 4 | 唯一生产 executeInvocations 调用端、实体、DAO、迁移，全部只读 |
| test | 1,183 / 21 | JVM、Robolectric 与跨层测试入口，命中文件数不代表已验证场景数 |
| androidTest | 60 / 1 | 仅定位设备测试，未检查设备行为 |
| 合计 | 3,891 / 52 | 其余 3,839 不含七组字面符号，沿链另查权限、历史等文件 |
| Rust 与 JNI，另计 | 定向追踪 2 文件 | `crates/kiyori_core/src/assistant/tool_invocation.rs:24-35,86-112` 有 9 个持久状态、11 个命令、10 个决定。`crates/kiyori_runtime_jni/src/lib.rs:87-94` 桥接单一规则入口 |

### 从候选到 Room

1. `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2731-2734` 与 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:595-643,662-696,962-975,1753-1758` 先经顶层协议视图提取，再按 provider、response、call 去重，保留原位置顺序。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderToolCallIdentityContract.kt:31-61` 以名称和规范参数查冲突。此处参数已是 ToolParameter 字符串，不能从这里反推原始网络 JSON 一定保留所有类型。相同参数不同 call 应当分别执行。
2. `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1570-1587,1597-1608` 只有非空 response 才登记。按 provider 和 response 找本地 execution。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ToolInvocationLedgerEntity.kt:8-43` 三列主键、父 execution 级联和两个索引固定。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ToolInvocationLedgerDao.kt:10-28,40-42` 的更新按实体键，插入忽略冲突。并发约束来自 `apps/android/src/main/java/com/kiyori/data/repository/ProviderExecutionRepository.kt:335-398` 两个 withTransaction 内的读、规则、写及行数检查，禁止把 `@Update` 独立当作按旧状态比较的 SQL。
3. 父记录须匹配 provider 和 response，resource 取 chat 与 execution，代际取进程标识及新 UUID。旧表在 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:734-743` 把旧 RUNNING 置未知。登记时才补空 operation 的旧行，先核原摘要，带回原状态和结果，按 startedAt 推断旧 attempt。跨进程再次登记才 RECOVER，旧 APPROVED 回 PENDING 后更换代际，RUNNING/CANCELLING 转 UNKNOWN。未见在启动时遍历整个工具表的保证。
4. `apps/android/src/main/java/com/kiyori/data/repository/KiyoriToolInvocationCoordinator.kt:24-56,71-85` 在回调进入 Rust 前比较七项不可变信息，时间取已提交值与当前时间的较大值。`crates/kiyori_core/src/assistant/tool_invocation.rs:160-181,230-268,306-335,340-371,385-401,483-491` 比较规范参数、资源、授权及尝试。operation 本身只绑定四项身份。同代旧 CLAIM 只能得到当前决定，普通过期回调拒绝。仅 APPROVED 首领增加 attempt 并给 EXECUTE。同一完成回执逐字复用，内容变化报冲突。attempt 为零不能把取消中的调用变成执行结果。

### 从批准到下一次请求

| 阶段 | 事实与反证 |
| --- | --- |
| 请求与同意 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1011-1020,1055-1072,1104-1219` 先逐项登记、INSPECT，再按暴露、角色、Hook、权限及上下文筛选，已完成仍要重新检查。普通路径 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:804-843,888-905` 委托 `apps/android/src/main/java/com/kiyori/feature/permissions/ToolPermissionSystem.kt:255-300`，ALLOW、ASK、FORBID 按既有规则处理。CLI 公共策略单列，`apps/android/src/main/java/com/kiyori/runtime/tools/ProxyToolExecutor.kt:39-59` 有目标复核。请求文本不充当许可 |
| 领取与取消 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:77-89,1223-1313,1335-1356` 普通读波最多 4 路，写串行，编排独立。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycle.kt:10-44` 领取前及接回身份后检查取消，领取区和账本、审计两项收尾各有 10 秒协作超时，收尾保留原异常。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:777-782,1619-1631` 不把取消吞成普通失败，已领未证实取消写 UNKNOWN |
| 结果与预算 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1431-1451,1482-1513,1761-1788` 收集时原条进审计，聚合使用媒体处理后的内容，业务 success 取最后一条。编码后才 COMPLETE。Rust 的参数 1 MiB、结果 8 MiB、输入 16 MiB 见 `crates/kiyori_core/src/assistant/tool_invocation.rs:7-8,355-360,476-479`。后置展示预算无法替代持久层的字节限制 |
| 发布与历史 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublication.kt:17-55` 按位置收集，互斥发布完成前缀，中间与终态共锁，发布失败锁存，重复完成与未齐 results 均拒绝。prepare 在 publish 的 try 外，不能声称所有准备失败都被同一字段锁存。`apps/android/src/main/java/com/kiyori/runtime/tools/ToolExecutionLimits.kt:5-11`、`apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt:29-53`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:252-303` 分别约束 24,000 UTF-16 单元、280 摘要及 64,000 整批，先留足完整信封。文件保存失败标识矛盾已交 66-C，不再计入 |

## 3. 制度性与根因诊断

### 同一调用的四种判断

| Room 决定 | 是否进入执行器 | 当前给用户和历史的结果 | 防退化判据 |
| --- | --- | --- | --- |
| AWAIT_AUTHORIZATION、AUTHORIZED | 还需通过本次检查和 CLAIM | 用户拒绝、策略拒绝、上下文无效有真实错误信封。批准后在下一项 ASK 等待时取消，前项可能仍为 APPROVED | 先记录中断边界，未领不算执行，不伪造 DENIED |
| EXECUTE | 仅此决定准许原生账本调用进入激活、校验和执行分支 | 参数无效、无执行器和空流也可有已完成的失败结果 | 拆开领取、实际开始、业务结果与发布状态 |
| REUSE | 否。重查权限后才可解码 | 首发失败有业务失败标志，复用可在审计上被汇入 COMPLETED | 保留失败事实、权限复核与本次复用依据 |
| DENIED、CANCELLED、FAILED | 否 | 重见已定行直接生成错误，不再执行。首次真实拒绝会审计，直接观察路径缺本次对照 | 只说明本次读取到的既有事实，不把复见拒绝写成再次执行 |
| ALREADY_RUNNING、CANCELLING、UNKNOWN | 否 | 也会生成错误并走终态发布，后续真实回执仍可能合法落库 | 认领冲突和未决只作诊断，未取得结论前停止该批反馈 |

### 证据边界

- `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RustResponsesRoomToolIntegrationTest.kt:248-271,301-347,351-379` 已有拒绝、复用后权限撤回、并发领取、换代及取消回执用例。第 423–459 行模拟结果提交中断，首次断言输出空、行 UNKNOWN，第二次仅断言失败和执行一次。不能只加“仍为 false”的断言。要收集第二次的流、后续请求、重放结果与完整 ledger 行。
- `crates/kiyori_core/src/assistant/tool_invocation.rs:336-363,372-390` 允许特定在途或未知状态凭同次真实回执完成。生产主源检索 `Action.REQUEST_CANCEL`、`Action.CONFIRM_CANCELLED` 未见工具调用点。状态机能处理它们，不能推定每次用户取消都收到外部取消确认。已领取消与批准未领取消应分测。
- `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:195-201,211-231,1808-1815` 的审计追加有独立锁、payload 保存和事务。失败可传播，也已有标记记录中断的接口。执行账本的写成功不能证明对话审计也成功，反方向同理。

## 4. 发现清单（Findings）

| 编号 | 等级 | 证据与符号 | 触发及影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F69-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1061-1065,1373-1387,1589-1608,1634-1656` resultForLedger、prepareToolLedgerClaim，`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2907-2923,2955-2966` | 同一身份在运行、取消中或未知时被再观察，或并发领取只获观察权。失败信封可被当成能闭合调用的终态反馈 | INSPECT 白名单之外与 CLAIM 余项统一降成 success=false，丢失未决类别 | 高 | 不补结果、不重领、不改重放协议 |
| F69-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1433-1450,1487-1499,1514-1538,1619-1631` executeTool、failToolLedger，`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1808-1815` | 执行器已发出语义结果，此时审计或中间发布抛普通异常，未确认的执行可能落 FAILED。反过来，已提交完成后审计异常又可记 UNKNOWN | 只看聚合是否结束和异常类型，未逐段使用已进入执行器、已提交的证据 | 高 | 区分真实失败、执行未决、审计断点。不得重做副作用 |
| F69-03 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:908-926,1040-1052,1223-1248`、`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2780-2806`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:557-599` recordToolOutcome | 有活跃护栏且记录步骤时，复用或普通拒绝也可能增长 toolCallsExecuted。已运行但未发布则缺回调 | 发布结果数与执行器实际进入次数混用，只有超额拒绝专门排除 | 中 | 尝试上限、预占、熔断、审批不变。统计语义先核准 |
| F69-04 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:966-975,1058-1066,1356-1370,1494-1511,1732-1745` appendToolResultAudit | 对已拒绝行重复观察会新增请求但缺本次结果审计。已完成的业务失败复用后终态字段与首次不同 | 提前完成分支跳过审计，复用事件不读取结果 success | 中 | 不改旧审计、不重写账本、不回显旧载荷 |
| F69-05 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1067-1072,1153-1167,1206-1224,1270-1277` recordAuthorization，`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycle.kt:13-24` acquire | 同批 A 已批准，B 等待确认时调用者取消。A 的登记行可留在 APPROVED，审计缺少本批未领取的解释 | 领取的异常收尾只在单项 executeTool 内，批次登记到领取之间无对应收尾 | 中 | 不把未领当已取消，不撤销并发持有人，不沿用批准跳过复核 |

### 触发条件、已有保护及验收方向

**F69-01。** 只讨论带持久 response 的实际调用。登记观察后直接 complete，或两个持同一批准回执的调用中后到者被判 ALREADY_RUNNING。两条路径均不重复执行。前者在权限循环前，后者还会按 TOOL_CALL_FAILED 记录。错误命名可提示未知，但 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:35-41,208-231` 对非空列表构造 TOOL_RESULT，终态标志来自调用者。`apps/android/src/main/java/com/kiyori/runtime/chat/AssistantReplayHistoryProjection.kt:349-375` 只移除非终态，已匹配终态会填入槽。请求仍活跃、非覆盖、未提前中止且同批其余项齐备才可能反馈或持久闭合。未观察到实际重发。V69-02 要在 INSPECT、CLAIM 两处都验证没有错误闭合，并保留真实拒绝的闭合。

**F69-02。** `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:749-795,1431-1451` 区分上游显式失败结果和下游收集异常。即使只产生一项合法结果，collect 内写 TOOL_RESULT_EMITTED 失败时，ownerResultReady 仍是假。多项时第二项到达还要发布前一项，collector 的普通异常也落到同一 catch。Action.FAIL 进入 `crates/kiyori_core/src/assistant/tool_invocation.rs:345-371` 的 Failed 后无法再走普通 COMPLETE。另一端在 ledgerSettled 为真时不再写账本，但仍可尝试追加 UNKNOWN。若介质持续失败，连该审计也未必成功。V69-03 要对比中断前后两种行，原始异常和已有成功行都须保留。

**F69-03。** [29](29_subagent_workspace_plan_and_audit_trail.md) 第 65–69、84 行说明权限交集、审批扣时、预占及本轮策略。此处固定策略不变。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:804-816,2009-2014,2123,2213` 把护栏计数带到 tool_calls_executed。普通权限通过后先预占，随后才 CLAIM，复用仍可能占一次尝试。普通拒绝可以没有预占却发布失败，发布回调同样递增计数。若无 guard 或 recordSteps 关闭，不能推出同样影响。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolSchemas.kt:93,118` 限制总调用次数，未足以裁定重见身份是否扣尝试。现状只确认发布、尝试和真实进入可相异，不推断计费、超上限或应归还配额。V69-05 先验证三列样本及既有字段消费者。

**F69-04。** 首次拒绝经 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1164-1178` 记录失败，重复登记同一 DENIED 在 settledIndices 分支直接发布。对已执行且返回 success=false 的调用，COMPLETE 表示结果持久化，首次审计写 FAILED，复用解码仍为 false，审计却按事件类型写 COMPLETED。载荷仍保存 success，不能据此声称界面改报成功。仅在本次 callerChatId 非空并具备审计写入条件时讨论。V69-04 分别核对事件、载荷和历史。

**F69-05。** A 已获准但尚未调用 acquire 时，B 在询问期间退出会使后续执行波次未启动。已有 `apps/android/src/main/java/com/kiyori/data/repository/ProviderExecutionRepository.kt:366-381` 跨进程重新登记保护，当前进程重见 APPROVED 亦需重新过权限循环。没有无条件执行的证据。差量是停止后区分“本批未交接”和“已交接未有结论”的可诊断性。V69-06 禁止凭本地取消覆盖其他调用者刚刚领取的行。

## 5. 分阶段打磨与重构方案

按 [50](50_synthesis_execution_work_orders.md) 文件清单和已归档 51–68各篇第 5 章逐名查重。下列每行独占写集，跨行仅提交断言及接口需求。阶段说明不重复授权。实施前须重新核对后续归档。

| 工单与唯一负责人 | 互斥文件 | 追踪及回滚 |
| --- | --- | --- |
| 69-A 工具批次维护者 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt` | F69-01 至 05、F66-07 差量 → V69-01 至 08。按阶段分提交，同路径统一合并。异常即暂停有关批次交付，逆序撤接线，保留已提交行 |
| 69-B 领取生命周期维护者 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycle.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycleTest.kt` | F69-02、05 → V69-03、06。撤阶段判据时联撤 A 调用，不改既有有界收尾与 suppressed |
| 69-C 发布队列维护者 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublication.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublicationTest.kt` | F69-01、04 及 F66-07 差量 → V69-02、04、07、08。与 A、66-C 同步切换，回撤时禁止重放已发前缀 |
| 69-D 工具统计维护者 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt`、拟增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolDeliveryBudgetTest.kt` | F69-03 → V69-05。仅做计数一致性核对，先交样本，字段含义未定时不变更生产统计，绝不回退尝试上限 |
| 69-E Room 联验维护者 | 拟增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolLedgerDeliveryTest.kt` | F69-01、02、04、05 → V69-01 至 04、06、08。单独回撤新夹具时冻结相应整合，保留原用例 |

### 第一阶段 · 用合法回执固定边界

69-E 用临时合成 Room、原 JNI 和可计次只读计算器，分开记录登记键、授权代际、attempt、决策、结果提交、可见信封、下一请求与可重放副本。仅比较合成标识或枚举，不记录参数和正文。登记两次用独立调用批，不依赖模型重复生成。69-B 定义当前调用的瞬时阶段 `未领 → 已领 → 已进入执行器 → 已收到结果 → 完成已确认`，只表达代码已经走到哪一步。任何持久结论仍来自 Room。69-D 先对照原预算，不改累计路径。

### 第二阶段 · 在生产端分清未决、执行失败与投递失败

1. **69-A、B。** 在 INSPECT 和 CLAIM 共享穷尽判断。对 ALREADY_RUNNING、CANCELLING、UNKNOWN 记录本次未能取得结果的脱敏诊断，沿现有异常通道停止整批，不交给 complete、onPublished 或 results。不能只删一个槽后继续发送。其余真实拒绝和已确认失败保留原调用身份。已发中间流交原重放器取安全前缀，遇到真正的执行回执仍按原 CAS 收口。
2. **69-A、B。** 将 `admitExecution` 通过与 `invokeAndStream` 入口相邻处记录实际交接。聚合前的下游故障若已交接且没有确证终局，沿原 UNKNOWN 及 TOOL_EXECUTION_RESULT_UNKNOWN 处理。已拿到最终结果但提交未确认用 TOOL_RESULT_COMMIT_UNKNOWN。已确认完成后只处理投递异常，审计缺口复用 markRecordingInterrupted，检查其布尔返回，保留诊断失败，禁止再发执行 UNKNOWN。真实业务失败仍 COMPLETE 对应的失败载荷。外层取消按本批索引和登记回执检查尚未交接项，若已被其他 owner 领取只记录本批中断。禁止扫描整表或凭旧批准发 DENY、CONFIRM_CANCELLED。
3. **69-A。** 已定拒绝的重复观察按现有失败事件注明本次只读到已定状态，不复写旧行。复用保留 TOOL_CALL_REUSED，依据已解码 success 决定本次业务结果，先核对旧导出消费者。不得变更历史字符串协议，若终态字段约定仅指投递完成，则保留字段，仅在既有摘要明确业务失败。无权复用不得解码并发布旧结果。
4. **69-D → W030。** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt` 归 W030。只给其同轮原护栏接收“已进入执行器”的断言。69-D 在原 guard 内区分尝试上限所用旧计数与诊断用进入次数。69-A 只在真实交接处通知同代 guard 一次，复用、未领、拒绝均不增加进入次数。保留原同步预占、max 取值、软收尾、失败熔断和审批等待。若旧导出明确承诺实际进入次数，W030 才在原结算处读已核准口径。未确认前只保留夹具差量，不改字段、不返还次数、不另建预算。

### 第三阶段 · 同一位置分别投递

69-C 把现有准备回调收窄为批内 `prepare(index, result) → (visible, model)`，用同一位置数组和已发游标。prepare 或 publish 抛出均锁存并终止，后续不重试。中间项仍为非终态。普通项两侧复用同一有界对象，保留原测试的相等性。69-A 在 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:148-151,190-215,1024-1053,1634-1657` 以已批准的解析目标选择 66-C 投影，保持 index、原 invocation.tool.name、providerName、callId、terminal 不变。可见副本按目标显示，模型副本用原名；返回的 List 仍按调用位置排列。进入历史的 provider_tool_name 仍由 protocolToolName 计算，保留原直接包映射。

`apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt` 和 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt` 只交 66-C，`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt` 只交 70。特别核对 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/AITool.kt:30-37` 的 ToolResult 仅四个字段，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:16-19` 为 sealed 类型。批内配对不得靠扩写兼容 DTO、正文暗记或全局映射。代理模型副本在准备阶段由 66-C 完成目标投影及匹配的转义，外层原名不再触发专用解析；直接调用只走一次既有专用路径。若下游媒体复查与整批限额无法保持结构原子性，停止这组交付，交 66-C 协同验证。28-A 所有的 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RustResponsesRoomToolIntegrationTest.kt` 只交 V69-02 断言，W020 只收安全历史与最终提交断言。

## 6. 兼容性、风险与红线核对表

| 边界 | 核对和止损 |
| --- | --- |
| R48-01、05、06 | 固定 0.1.0/1、com.kiyori、库 0.1.0、com.ai.assistance.operit 命名空间。兼容源码、路由、AIDL/JNI、协议名、授权及尝试字段、Room 主键索引迁移、ObjectBox 版本与 UID 备份只读。发现差异撤当前变更，不清库、不降版、不回写旧审计 |
| R48-02、03 | Room 持有执行事实，权限系统持同意，handler 执行，发布队列持顺序，重放器持安全历史。拒绝有真实结果，未知不重试，不换模型、端点、response 或重 POST。取消传播，禁止吞错和静默兜底 |
| R48-04、07、08 | reader 不依赖 app，Nightmare 原命名空间和执行器不动，webtoapp:shell 独立，上游和来源锁只读，terminal 仅父仓。保留离线资源、许可、双语 README、历史资料和本机输入。不将忽略项缺失列为缺陷 |
| R48-09、10 | 仅合成夹具，日志不写真实标识、参数、凭据或附件。测试、构建和设备另需授权，未执行不得标通过。先停相关发布，倒序回撤 C 与 A、D 的消费端、B 和夹具，不借回滚重做已提交操作 |

## 7. 防退化制度与自动化守卫设计

- **决定矩阵给 69-E。** 同键同参重复注册、相同完成回执是正例；同键异参、旧 attempt 完成和冲突结果应拒绝。表驱动枚举所有决定，在 INSPECT 和 CLAIM 都检查 handler 次数、是否允许终态和历史槽。合法拒绝应闭合，未知闭合或未齐批次发请求即阻断。
- **异常时点给 69-B。** 在批准后、接回身份后、语义结果入审计前、聚合提交后、可见前缀发布后逐处挂起。区分父取消、普通存储异常和业务失败。校验特定行、原异常、suppressed、审计完整性及对照调用不变。禁止测试仅比较异常文本。
- **发布与次数给 69-C、D。** 同名同参不同 ID 混合乱序、拒绝、复用、超额。按位置比较两份结果、终态数和已发布前缀。尝试上限和熔断行为逐例与基线对齐，真实进入数独立比对执行器探针。允许未授权项的诊断，禁止读出历史成功正文。显示结果不能替代协议身份。
- **入门条件。** 把以下 JVM 与 Rust 用例交现有选测维护者接入，受保护目录差异、无匹配用例、原 JNI 未载入、跳过 Room 或新负例未拦截均停止交付。不得通过扩大预算、修改旧证据、替换成内存模拟 DAO 通过门禁。

## 8. 后续实测与 `verification_pending` 清单

均在未来获准的独立产品工作树执行。Gradle 需匹配 JDK、Android SDK、缓存及宿主 JNI，Room 用例另需 Robolectric 原生 SQLite 和合成隔离库。Cargo 需锁定工具链及离线依赖。拟建两类与原测试新增场景当前均未实现。命令仅列入口，未运行。

| 编号 | 状态 | 对应与前提、建议命令 | 样本、通过与失败标准 |
| --- | --- | --- | --- |
| V69-01 | verification_pending | 69-A/E，全篇基线，具备 Rust 与 JVM 环境，`cargo test --offline -p kiyori_core tool_invocation` 及 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*KiyoriToolInvocationCoordinatorTest" --tests "*RustResponsesRoomToolIntegrationTest"` | 同键换序、改参、改工具、换代、旧 attempt、两并发领取、重复同结果与不同结果、旧行补齐。通过为唯一 EXECUTE、合法复用、冲突无写、旧完成时间保留。多执行或状态倒退即失败 |
| V69-02 | verification_pending | F69-01，69-A/C/E，拟建 Room 夹具及原重放测试，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.unsettled*" --tests "*AssistantReplayHistoryProjectionTest"` | 重复观察 RUNNING、CANCELLING、UNKNOWN 与两领取者竞合。通过为第二次不执行、无终态、无后续请求、历史只留安全前缀。同次合法迟到完成可读。未决生成错误终态或再执行即失败 |
| V69-03 | verification_pending | F69-02，69-A/B/E，拟建可控审计与发布中断，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.deliveryFault*" --tests "*ToolExecutionLifecycleTest"` | 单条返回后审计失败、双条流中间发布失败、提交失败、完成已确认后审计失败。通过为未确认保留 UNKNOWN、已确认保持原行、审计中断可辨、原异常不被覆盖。普通业务失败仍保存。错记 FAILED、改写已定行或假称审计完整即失败 |
| V69-04 | verification_pending | F69-04，69-A/C/E，拟建审计对照，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.observed*" --tests "*ToolInvocationPermissionTest"` | 首拒后再见、业务失败后复用、成功后撤回同意。通过为本次请求有相应观察依据，业务状态与首发一致，撤回不交旧载荷。新增执行、拒绝失配或误报业务成功即失败 |
| V69-05 | verification_pending | F69-03，69-D/A 与 W030，拟建护栏计数对照，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolDeliveryBudgetTest" --tests "*Wave6SubagentHardeningTest"` | 固定上限 2，四项并发、复用、权限拒绝、校验失败、执行后取消分组。通过为原尝试拦截不变、实际进入与计次执行器一致、暂停和熔断不变。放宽配额或按发布数冒充进入数即失败。导出口径不明则冻结生产变更 |
| V69-06 | verification_pending | F69-05、02，69-A/B/E，拟建审批屏障，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.cancel*" --tests "*ToolExecutionLifecycleTest" --tests "*ToolExecutionCancellationTest"` | A 获准后 B 等待、A 领取后父取消、另一个 owner 已领取、旧代再登记。通过为未交接有中断依据、无伪造终态、已领取消未确认保留未知、旧批准失效。误撤他人领取或跳过再核即失败 |
| V69-07 | verification_pending | F69-01 与 F66-07 联验，69-A/C 及 66-C，拟扩展发布测试并待搜索夹具落地，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolResultPublicationTest" --tests "*ToolExecutionManagerTest" --tests "*HostedSearchDeliveryTest"` | 直接与批准代理混合、同参不同 ID、倒序完成。通过为显示用目标名，模型只收目标专用投影，协议原名、调用 ID、终态顺序与历史一致。泄入完整来源、重复转义、错位或覆盖原结果即失败 |
| V69-08 | verification_pending | F69-01、02，69-A/C/E，拟建批次与尺寸场景，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.batch*" --tests "*ToolResponseBudgetTest" --tests "*ToolResultPublicationTest"` | 24,000 与 24,001 UTF-16 单元，整批逼近 64,000，编码结果跨 8 MiB，准备取消、半发中断、重复完成。通过为提交先于终态、超限未确认不重做、只发连续前缀、失败不续写。错把字符等同字节、发布后重试或半批结果进入历史即失败 |

### 可核验源码摘录

#### F69-01 · ToolExecutionManager.executeInvocations · INSPECT

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1061-1065`

```kotlin
            val observed = requireNotNull(providerExecutionRepository).coordinateToolInvocation(receipt, Action.INSPECT)
            if (observed.decision !in setOf(Decision.AWAIT_AUTHORIZATION, Decision.AUTHORIZED, Decision.REUSE)) {
                publication.complete(index, providerResultForInvocation(resultForLedger(observed), invocation))
                settledIndices.add(index)
            }
```

观察到未决和已定拒绝都能到达此分支。复核时要同时断言不可重领与不可发布未决终态。

#### F69-01 · ToolExecutionManager.resultForLedger

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1589-1594`

```kotlin
    private fun resultForLedger(receipt: KiyoriToolInvocationCoordinator.Receipt): ToolResult {
        if (receipt.decision == Decision.REUSE) return decodeToolResult(requireNotNull(receipt.invocation.resultJson))
        return ToolResult(
            toolName = receipt.invocation.toolName, success = false, result = StringResultData(""),
            error = receipt.invocation.errorMessage ?: "TOOL_INVOCATION_${receipt.decision.wire.uppercase(java.util.Locale.ROOT)}",
        )
```

除复用外统一生成失败对象，错误字符串保留原因，但对象没有独立的未决状态。

#### F69-01 · EnhancedAIService.processToolResults · replayIdentities

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2912-2916`

```kotlin
                ConversationMarkupManager.ToolResultReplayIdentity(
                    providerToolName = ChatMarkupRegex.protocolToolName(invocation.tool.name, invocation.providerName),
                    providerCallId = invocation.providerCallId,
                    providerResultTerminal = true,
                )
```

正常工具反馈统一创建终态身份。未决不得进入这个列表，兼容入口只作核查。

#### F69-01 · RustResponsesRoomToolIntegrationTest.handlerResultCommitFailureRemainsUnknownWithoutPublishingSuccessOrExecutingAgain

`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RustResponsesRoomToolIntegrationTest.kt:456-458`

```kotlin
        val repeated = ToolExecutionManager.executeInvocations(listOf(invocation), context, handler, packages, collector, callerChatId = "chat")
        assertFalse(repeated.single().success)
        assertEquals(1, calls.get())
```

原用例检查第二次返回及执行次数。还需断言第二次输出、重放事务和下一请求。

#### F69-02 · ToolExecutionManager.executeTool · collect

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1433-1437`

```kotlin
                executeToolSafely(invocation, executor, toolHandler, admitExecution).collect { rawResult ->
                    // 扩展也可能产出媒体链接。交付前标明不可用内容，不能污染后续请求和持久历史。
                    val result = projectMediaResult(rawResult, runtimeContext.mediaInputs)
                    collectedResults.add(result)
                    appendToolResultAudit(
```

执行器已经产出条目时仍有独立的审计追加。普通下游错误可以发生在聚合完成之前。

#### F69-02 · ToolExecutionManager.executeTool · ownerResultReady

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1487-1492`

```kotlin
                ownerResultReady = true
                completeToolLedger(
                    repository = providerExecutionRepository,
                    identity = ledgerIdentity,
                    result = finalResult,
                )
```

先标记拿到聚合结果，再请求账本完成。收到条目、聚合完成与已确认写入应分开验证。

#### F69-02 · ToolExecutionManager.failToolLedger

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1625-1629`

```kotlin
        repository.coordinateToolInvocation(identity.receipt,
            if (error is CancellationException || resultCommitUnknown) Action.UNKNOWN else Action.FAIL,
            when {
                resultCommitUnknown -> "TOOL_RESULT_COMMIT_UNKNOWN"
                error is CancellationException -> "TOOL_CANCEL_UNCONFIRMED"
```

普通异常且结果提交标记为假时选 FAIL。要根据真实交接和故障发生阶段核对这一判断。

#### F69-02 · ToolInvocationReceipt.transition · Complete

`crates/kiyori_core/src/assistant/tool_invocation.rs:355-358`

```rust
            (C::Complete, S::Running | S::Cancelling | S::Unknown) => {
                let result = payload
                    .filter(|p| !p.trim().is_empty() && p.len() <= MAX_RESULT)
                    .ok_or(ToolInvocationError::InvalidRequest)?;
```

真实迟到完成可从运行中、取消中或未知转换。上一分支还要求已领取，错误地写入 Failed 会失去此转换。

#### F69-03 · ToolExecutionManager.checkInvocationPermission · tryReserveSubagentToolCallBudget

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:909-914`

```kotlin
        if (!callerChatId.isNullOrBlank() && policyContext != null) {
            val budgetDenial = runCatching {
                com.kiyori.runtime.extensions.plugins.subagent.SubagentRuntimeCoordinator
                    .getInstance(policyContext)
                    .tryReserveSubagentToolCallBudget(callerChatId)
            }.getOrNull()
```

预占发生在权限检查期间，不能据此认证后续进入了执行器。原有尝试上限须保留。

#### F69-03 · EnhancedAIService.handleToolInvocation · onPublished

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2802-2805`

```kotlin
                        val trip = com.kiyori.runtime.extensions.plugins.subagent.SubagentRuntimeCoordinator
                            .getInstance(this@EnhancedAIService.context)
                            .recordSubagentToolOutcome(chatId, tool, result.success, result.error)
                        if (trip != null) throw CancellationException(trip.stopReason)
```

记录步骤开启时把发布结果交给护栏。回调只传工具和结果字段，没有传入是否真实执行。

#### F69-03 · SubagentTurnGuardrailState.recordToolOutcome

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:590-595`

```kotlin
                return null
            }
            val calls = toolCallsExecuted.incrementAndGet()
            if (calls > toolCallsReserved.get()) {
                toolCallsReserved.set(calls)
            }
```

超额拦截的提前返回之后，普通结果都会进入计数。统计核对应与审批、预占及熔断分开。

#### F69-04 · ToolExecutionManager.appendToolResultAudit · terminalState

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1732-1737`

```kotlin
                terminalState =
                    when (eventType) {
                        "TOOL_CALL_COMPLETED", "TOOL_CALL_REUSED" -> "COMPLETED"
                        "TOOL_CALL_FAILED" -> "FAILED"
                        else -> null
                    },
```

复用事件按类型映射完成。复用已存失败结果时还应核对业务标志和摘要。

#### F69-04 · ToolExecutionManager.executeTool · TOOL_CALL_FAILED

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1499-1504`

```kotlin
                    eventType =
                        if (finalResult.success) {
                            "TOOL_CALL_COMPLETED"
                        } else {
                            "TOOL_CALL_FAILED"
                        },
```

首次完成按业务结果选事件，与复用路径形成对照。此处保留原始失败结果。

#### F69-05 · ToolExecutionManager.executeInvocations · recordAuthorization

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1164-1167`

```kotlin
                    recordAuthorization(index, hasPermission)
                    if (hasPermission) {
                        permittedInvocations.add(IndexedValue(index, invocation))
                    } else {
```

批准后先收集允许项，尚未开始实际领取。应验证等待同批后项期间取消的情形。

#### F69-05 · ToolExecutionLifecycle.acquire

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycle.kt:18-23`

```kotlin
        currentCoroutineContext().ensureActive()
        val value = withContext(NonCancellable) {
            withTimeout(timeoutMs) { claim().also(received) }
        }
        // 收到 identity 后才把父取消向外传播，使 catch 可收尾精确已领取调用。
        currentCoroutineContext().ensureActive()
```

领取前先检查活动状态，领取期间接回身份后才传播取消。它能保护已进入领取区的调用，尚未进入该区的中断需由批次核对。
