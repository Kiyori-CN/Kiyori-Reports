---
id: "65"
wave: 12
title: "令牌计量、费用与统计对账"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/", "apps/android/src/compatibility/java/com/ai/assistance/operit/", "apps/android/src/test/java/com/kiyori/", "extensions/custom_ai_provider/", "crates/kiyori_core/src/assistant/usage.rs", "docs/doc-src/contracts/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20260919-operit-compare", "20261217-subagents", "20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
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

# 65 令牌计量、费用与统计对账

按三桶互斥约定，一笔合成的 ToolPkg 用量可以在消息中留下 90 个输入，在全量模型统计只留下 30 个输入。按相同价格重算，放大到一万次时两处估值相差 6.60 元。先修供应商适配器和读侧口径，再核定价保存。下述差额均为代码推导，无法据此认定供应商实际扣款。

[范围](#s1) · [热点](#s2) · [账单](#s3) · [发现](#s4) · [实施](#s5) · [限制](#s6) · [守卫](#s7) · [验证](#s8) · [摘录](#可核验源码摘录)

<a id="s1"></a>

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 以页首提交为准。核双方 AGENTS、产品 CONTEXT、报告库入口与目录、[总索引](../00_MASTER_INDEX.md)、[46 主库](46_synthesis_dedup_and_conflict_resolution.md)、[48 红线](48_synthesis_redlines_and_compatibility_audit.md)、[50 写集](50_synthesis_execution_work_orders.md)。依据 `docs/doc-src/contracts/ai_execution.md:189-207,616-617,668-671` 区分请求、回合、累计、估算和覆盖，`docs/doc-src/contracts/android_rust_runtime_boundary.md:32-34,48-53` 核确认后更新，`docs/doc-src/contracts/unified_accounts_and_engines.md:45,54,107-108` 核额度窗口，`docs/doc-src/dev-core/AI_CONVERSATION_AUDIT.md:314-348` 核归档。仅静态读取，未执行代码、测试、安装、联网或接触用户历史。

在产品根以 `git ls-files 'apps/android/src/**/*.kt'` 分源集，`git grep -l -E` 对 HEAD 同路径做一次文件去重，表达式如下。以 `rg -n` 追加追踪方法声明、所有生产调用、字段赋值和测试断言。分母不含其他模块、Rust、资源及文档，补查不并入命中。匹配包含注释、测试字符串和类型引用，不代表调用数。

```text
ProviderUsageNumbers|ProviderUsageAggregate|MessageTokenStatistics|TokenStatisticsDelegate|UsagePresentation|BillingMode|toProviderUsageAggregate|withProviderUsageAggregate|messageTokenStatistics|getAiUsageRecordsSince|TokenUsageStatisticsScreen
```

- `20260919-operit-compare` 的 `02_plus6_delivery.md:26`、`03_v1_12_2_integration.md:80` 已保留原统计所有者。`20261217-subagents` 的 `Kiyori-Subagent-R1-R3-Gemini-20261217.md:231,421-425` 覆盖预算与后台保存。沿用其边界，不重做预算或调度。旧 B 图 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:1605,2614` 及前置 `work/20261226-wave0-arch-deadcode-docs/plan.md:189,1296-1299` 涉及 UI 依赖和 V034 保留裁决。下文只核算术与消费语义，绝不删该符号。按相关文件名对 A、C、D、E 施工图交叉检索，未取得替代本题对账的依据。
- F21-08/G168 只取查询计划，21-H 测试与本题历史字段取值分开。F28-04/G216/W029 已处理外部引擎跨轮沿用，F40-06、F45-13/G315/W064 已处理 Rust 字段白名单与限制归属。均不再计。F61-01/02/08 与 W030 负责导入冲突、原子性和进度，65 只核成功前后两类统计。62、63、64 的附件、提示、并发换代不承接。每条下文工单仅限本篇写集。

<a id="s2"></a>

## 2. 现状量化画像与热点分布

| 源集 | 跟踪 Kotlin 文件 | 命中 | 未命中 | 重点 |
| --- | ---: | ---: | ---: | --- |
| main | 2433 | 20 | 2413 | 运行时、服务与设置，另追踪 ToolPkg 和缓存计数器 |
| compatibility | 215 | 9 | 206 | 消息、快照映射、偏好与 DAO 均只读 |
| test | 1183 | 12 | 1171 | 另按测试名追踪解析、价格、同 hop 替换 |
| androidTest | 60 | 0 | 60 | 不能由字面零命中断言完全没有设备测试 |
| 总计 | 3891 | 41 | 3850 | 生产命中 29，测试 12 |

### 2.1 逐来源核对

| 来源 | 行段与实际分支 | 可入账范围及反证 |
| --- | --- | --- |
| Chat / Responses | `crates/kiyori_core/src/assistant/usage.rs:232-263,310-362`，`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:295-302,351-393` | Rust 按输入字段选 details，推理限定在输出内。Kotlin 只留一次消费的快照，未报输出不会写成已报零。已确认重复事件不另加，失败也可能带已知数 |
| Claude | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderUsageNumbers.kt:7-29`、`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/ClaudeProvider.kt:93-147,150-201` | present 区分缺失/null 与 0，精确非负整数才有效，解析异常 -1 不入账。直接 input 是普通桶，prompt 路径扣读写。写总值优先，缺时仅合计 5m、1h 两桶。缓存矛盾标 INVALID，推理超已知输出剔除 |
| Gemini | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:64-116,1666-1711` | prompt 含读取，候选加 thoughts 得输出，thoughts 同时保留为细分。缓存超 prompt 不计命中，缺缓存不冒充显式零 |
| ToolPkg | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt:465-476` 按注册选服务，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:43-108,166-181,237-261,625-686` | 中间及终态共用稀疏合并。普通、读、写三桶互斥。快照本身保全三桶，旧计数和无效字段的覆盖见 F65-01/02 |
| 本地估计、未报、部分报告 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderUsageSnapshot.kt:15-42,69-84,139-177` | 每个闭合 hop 请求数 +1。仅 PROVIDER 且输入输出双报才累加供应商用量。仅报一端保留最近已知端。有效只写有独立覆盖，读缺失不进命中分母。无效缓存保留总输入在未分类桶。LOCAL_ESTIMATE 和 UNAVAILABLE 均不增报告数 |
| 外部引擎与账号 | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/UsagePresentation.kt:61-90,96-140,143-181` | 额度不是 Token。四项证据同组取最新，缺百分比保留 null。Codex 线程累计、ACP 上下文与本轮量独立，不相加或换算费用。缺窗口仍有百分比的纯函数例外见 F65-08 |

### 2.2 写入与读出

1. `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:854-870,1648-1668,1760-1808,3067-3087,3173-3217` 对初始和工具后续分别开 hop，在 finally 闭合，缺报告造 UNAVAILABLE。子任务不并入主回合。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderUsageSnapshot.kt:95-125` 按 localExecutionId 同值不加，变化重折，缺上下文时由服务生成独立号。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3508,3841-3850,4091,4144,4702-4712` 有请求内部重试分支。一轮初始请求即便发生两次 HTTP 尝试，外层只闭合一次，工具续问再闭合一次才是 2。不能由 2 推出真实发包数或扣款次数。内存替换不等同于 DataStore 跨调用幂等。
2. `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:835-855,857-881,887-947` 分三路。功能调用可同写旧计数和请求数。主链 finally 把请求数与报告覆盖在同次 edit 写入，后续正常执行才另写旧三元组，异常跳出时后者可缺。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:419,527-534` 和 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:278,779` 也写旧计数，模型累计范围不能约化为主消息总和。
3. `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2738-2780,3214-3246` 同时携带旧计数和本轮 aggregate。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ProviderUsagePersistence.kt:5-69` 四个方向各映射 12 字段。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ProviderUsageAggregate.kt:30-109,112-169` 约束覆盖、三桶与饱和相加，总量只取输入加输出。命中率取有效读量除有效缓存报告请求的输入，缺覆盖或分子越界为 null，明确零且分母零为 0.0。构造器未替所有来源检查推理小于等于输出。
4. `apps/android/src/main/java/com/kiyori/platform/services/core/TokenStatisticsDelegate.kt:87-122,230-260,276-310,343-357` 以 chatKey 隔离，按服务身份拒迟到，后台首次补基数，旧输入输出与供应商累计分别保存。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:728-744,1375` 使用目标 chatId。`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:829,1174-1181` 恢复与保存。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsSheet.kt:1655-1670` 按覆盖展示。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageTokenStatistics.kt:15-30` 有请求无覆盖即未知，无请求但有旧量才标估算，旧缓存不作命中。实际消费见 `apps/android/src/main/java/com/kiyori/feature/chat/components/AiMessageActionBar.kt:421`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:2164`、`apps/android/src/main/java/com/kiyori/feature/chat/components/MessageInfoDialog.kt:76`。
5. `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:2358` 进入设置页。`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:162-195,238-243,269-285,331-405,425-473` 中全部累计来自偏好，今日/7 日/30 日来自按本地日界查询的 AI 消息，全部页趋势仍限近 30 日，Top 8 来自会话。模型明细搜索不能改变总计。`apps/android/src/main/java/com/kiyori/data/collects/ScrapedModelPricingRowsCollect.kt:8,38` 为两种定价实例，按竖线包围的模式字面量逐行计 TOKEN 453、COUNT 95，共 548 行，不推定唯一模型或线上现价。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/BillingMode.kt:9-33` 未识别值按 TOKEN 解释。

<a id="s3"></a>

## 3. 制度性与根因诊断

### 3.1 同一个 input 有两种契约

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIService.kt:31-38` 明写输入仅新增。ToolPkg 回调据此可给出「普通+写」与「读」。但 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:337-342,373-384` 取 `apps/android/src/main/java/com/kiyori/platform/util/TokenCacheManager.kt:38-41,81-84` 的总输入。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:1795-1808,3205-3217` 将 getter 原样写旧键。`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:294-322,353-371,457-463` 假定第一列已含缓存读，再按 min(读,输入) 拆价。故问题成立在生产者与消费者的组合处，不能统一更改接口或给每个输入再加缓存。

合成价格统一为每百万普通输入 20 元、缓存读 2 元、输出 40 元。沿用当前公式将写按普通输入估算，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/ToolPkgApiV2DomainTools.kt:99-109` 也没有独立写价。令金额分子为普通×20+读×2+输出×40，除以一百万得元。不考虑浮点末位和 UI 两位小数舍入。每个样本独立，模型键相同、无别的功能调用、单一已关闭成功请求，窗口内保留一条消息。

| 样本与读面 | 输入 / 缓存读 / 输出 | 计价分拆及分子 | 一万次估值 |
| --- | --- | --- | ---: |
| A 三桶契约，普通20、读60、写10、输出9其中推理4 | 90 / 60 / 9 | 30×20+60×2+9×40=1080 | ¥10.80 |
| A 的旧键及全部页 | 30 / 60 / 9 | 读被裁到30，普通0，0+30×2+360=420 | ¥4.20 |
| B 示例若上游 prompt_tokens=90 已含顶层 cached_tokens=60，输出9，未另报写，按原意 | 90 / 60 / 9 | 30×20+60×2+360=1080 | ¥10.80 |
| B 的实际示例三元组进入 Kotlin，快照和窗口 | 150 / 60 / 9 | 90×20+60×2+360=2280 | ¥22.80 |
| B 的旧键及全部页 | 90 / 60 / 9 | 30×20+60×2+360=1080 | ¥10.80 |

A 源于 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgUsagePayloadAdapterTest.kt:10-31`。供应商总量 99，命中率 60/90，推理 4 不再加。旧模型行的比率 60/30 经 `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:86-88,1147` 限到 100%，少估 6.60 元。B 的快照命中率 60/150=40%，旧键为 60/90，窗口多估 12 元。若 A 的输入单价改为 30，其余价格不变，历史窗口同一万次重估为 (900+120+360)×0.01=13.80 元，比原价多 3 元。没有证据说明服务商补扣。若另假设写价 50，只为展示估值边界，则 A 应再差 10×(50−20)×0.01=3 元，不能把此假设写入产品。

B 只在启用示例且上游满足条件时成立。[42 的清单](42_extensions_js_ts_ecosystem_audit.md) 第 112 行将它列在正式 14 项之外。`extensions/custom_ai_provider/README.md:1-18`、`extensions/custom_ai_provider/manifest.json:5` 指向可选示例和 dist。`extensions/custom_ai_provider/src/main.ts:222-228` 的 extractUsage 没有调用点。真正路径为同文件 368-408 的流式 sendMessage → 307-318 的 SSE 处理 → 267-289 的初始零与 mergeUsage → 中间结果和最终 usage，`extensions/custom_ai_provider/dist/main.js:188-215,294` 对应。只读顶层别名，嵌套读量不一定被取到，缺字段可能被初始化为零，后帧零还可能因逻辑或保留旧正值。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:236-262,613-686` 在中间和最终都更新同一快照，服务闭合时只消费最后一份。不能凭 B 断言全部插件有此行为，或把 A 的差额外推到内建模型。

### 3.2 稀疏报告、重试和历史

- 账例 C 依次为 A、有效输入 110 输出 11 未报缓存的请求、仅输入 7、无报告失败、各项均明确为 0 的完整报告。分母 5，完整 3，有效读覆盖 2，读分母 90，输入 200=130+60+10，输出 20，总量 220。推理和写均假设仅 A 与全零项上报，则覆盖各 2，值 4 和 10。有效读率 66.67%，误除所有输入会得到 30%。若 A 收到相同终帧重放仍为 5。每 hop 假设 ¥0.25，按记录数估 ¥1.25，不能把完整报告数 3 当成次数，也不能从失败或内部重试反推实付。
- 账例 D 将一条完整 AI 消息的供应商输入、读、输出设为 100、0、0，覆盖各 1，旧列为 100、70、5。消息详情保留零，窗口按独立正值选列得到 100、70、5，分子从 2000 变成 940，每万条少 10.60 元。全零且无旧量的行直接被过滤。仅旧量且请求数为 0 的行反被算一次。若合成两行的输入/读分别为 30/60 与 90/0，则逐行裁读共 30，按模型先汇总再裁读为 60，同一窗口日趋势与模型额相差 30×18/百万。上述均为合法结构的合成读入，不断言每个提供商会产生这样的旧值。
- `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatArchive.kt:8-17,32-43,66-77,106-120,212-224` 的 v4 保存会话、变体的用量和覆盖。`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:394-437,448-465,1030-1036` 对带审计的同 ID 拒绝覆盖，无审计按已有或新增处理，旧历史重建审计。成功导入走历史保存，未见重放模型偏好写入。导入空设备的近期消息可使窗口出现 D，全部模型累计仍空。导回同 ID 不应直接再加一笔本机请求。早期格式缺覆盖保持未知，超 30 日记录不会进入近期趋势。不得以导入、删除、复制、切变体或重置为由追补服务商账。`apps/android/src/test/java/com/kiyori/data/model/ProviderUsagePersistenceTest.kt:22-58,165-205,231-294` 是映射反证，不能证明跨进程恢复和 UI 金额已一致。

<a id="s4"></a>

## 4. 发现清单（Findings）

| 编号 | 优先级 | 位置与符号 | 触发及影响 | 根因与现有保护边界 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F65-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:658-685` applyUsage，`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:311-317,353-361` computeCostAndSavingsCny，`extensions/custom_ai_provider/src/main.ts:267-289` mergeUsage | 读量为正时 A、B 分别产生少计和重复计入，命中率与费用错位 | 兼容 getter、新三桶与示例总数混用。上限裁剪不能恢复来源 | 高 | R48-03/05，冻结协议与旧值 |
| F65-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:60-74,91-107,639-655,679-685` readCount/applyUsage，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderUsageSnapshot.kt:139-145,174-177` | 输入 -5、输出 9 被当完整 0/9，或输入 20 输出 9 推理 12 被累计为有覆盖的 12 | 非法字段被裁整并只标缓存 INVALID，覆盖按非空判断。推理未核输出上界，合并后也未复核 | 中 | R48-03/05，不丢正文、不改公开 DTO |
| F65-03 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:353-384` getAiUsageRecordsSince，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatDao.kt:385-405` getTopChatsByTokenUsage，`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:364-372,457-463,1341-1352` | D 的零被估算顶替，旧消息推断一次，全零真请求漏列，明细和趋势裁读次序不同 | 两条查询按正数替代覆盖。DTO 已失去来源，后端合法的 0 无法靠 UI 猜回 | 高 | R48-05/06，只读既有表，不写历史 |
| F65-04 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1046-1066,1229-1246`，`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:163-168,188-196,239-243,319-322,353-361` | COUNT 模型只有请求无正数 token 时整行遗漏。页面打开后同模型从 2 到 3 次，单价 0.25 时可能保持 0.50 而非 0.75 | 仅用有量键驱动已知模型和行，请求数只读取一次。事务内已写请求不能使页面自动同步 | 中 | R48-02/03，不把 HTTP 重试另计 |
| F65-05 | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:110-111,917-920,950-966,1084-1108,1135` resetAllProviderModelTokenCounts | 全清前有缓存分母 90，清后总输入 0、分母仍 90，构造聚合违反 require。再录 20 有效输入后为 110/20 仍非法 | 清理前缀漏 provider_cache_metric_prompt_，单模型清理正确。未见生产调用此聚合 getter，不能报当前页面必崩 | 中 | R48-05/06，禁止越权修键或清库 |
| F65-06 | P1 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:788-789,858-880,979-1007` 定价保存，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1181-1197,1277-1302` | A 保存挂起期间打开 B，后续写价可能落到 B。中途失败或取消会留下部分更新，页面先关 | 协程重复读可变 selectedModel，模式和三价分次挂起，内存先发。数字校验不保护目标身份 | 中 | R48-02/03/05，拒绝跨目标与伪成功 |
| F65-07 | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:147-150,210-235,343-351,425-435,1328-1330`，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/BillingMode.kt:28-33` | 明设零价离页再开可恢复非零默认价。无模式键的内置 COUNT 可被 TOKEN 覆盖。改价、改汇率后历史随当前值重估 | 读取把缺值与零合并，remember 只保护当前组合，模型和趋势没有历史价格输入。重估是现状，不能标作历史实付 | 中 | R48-05/06，保留价格键，不追写快照 |
| F65-08 | P2 | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/UsagePresentation.kt:65-69,96-105,148-170` UsagePresentationBuilder.build | 缺窗口却有 35 时，未合并组仍给出 35% 和剩余 65% | 窗口只参与合并资格，未参与数值资格。生产仅检到定义，直接调用见测试，限契约风险 | 低 | R48-02/03，保留 V034，不扩接线 |

<a id="s5"></a>

## 5. 分阶段打磨与重构方案

以下均是后续建议。新增名称仅用于内部投影和测试，全部尚未创建。先锁样本，再接线，按 65D → 65C → 65B → 65A 逆序可独立撤回。65D 可并行。没有本地账单服务、迁移或新设置项。

### 阶段一　固定协议输入与判别证据

**65A，ToolPkg 适配维护者，F65-01/02 → V65-01/02。** 独占 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgUsageFold65Test.kt`（拟增）。保留现有 readCount 的兼容解析值与 INVALID 标志，另在本次内存观察中区分分字段的 Absent、Invalid、Reported(n)。缺字段保留前帧，非法字段撤该字段的报告资格，显式零覆盖前帧。合并后仅当有合法输出且推理在 0 到输出间才给推理覆盖，迟到输出可再核。非法输入/输出不得使整笔获得双报资格。维持原消息、回调、同 hop 关闭与错误处理。不要在 getter 无条件加读或更改接口语义。以 A、B 固定两端数值，A 的读侧修正归 65B。B 应由示例来源维护者按明确的上游总数语义在入桥前扣除已含读取、保留缺失和零；当前只交跨端断言，不修改示例、生成件或推测第三方的字段约定。未明确上游时不签发精确金额。若合法稀疏上报丢失，撤适配改动，保留样本。

### 阶段二　形成同源读数，保护旧存储

**65B，统计数据维护者，F65-01/03/04/05 → V65-01/03/04/05/09/10。** 独占拟增 `apps/android/src/main/java/com/kiyori/data/repository/UsageReadProjection65.kt`、`apps/android/src/test/java/com/kiyori/data/repository/UsageReadProjection65Test.kt`、`apps/android/src/androidTest/java/com/kiyori/data/repository/UsageStorage65Test.kt`。只从现有 AppDatabase 与 ApiPreferences 读取，不持久化另一份账。

- Room 侧在原实例、原读事务内做仅含数值、时间、会话及模型键的参数化窄列投影，取 `sender='ai'` 和日期下界，不先以 token 正数过滤。与已有表和访问边界复核后才接入，禁止新开库、读取正文、按时间戳逐行反查或改兼容 DAO。以 `requestCount>0 → 使用覆盖与互斥桶，否则保留本地估算标识` 归一化；未上报请求不借旧量，兼容消息无确证次数不补 1。Top 会话消费同一覆盖规则，先判每笔再分组，趋势、总计、Top 共用有效读和写。按日期对照重导入后的窗口，禁反向修复模型累计。
- 偏好侧以现有 allProviderModelTokensFlow 每次发射作为失效信号，取消过时代，重新取 getAllProviderModelRequestCounts，键取并集。对可比模型只读 getProviderUsageAggregateForModel，用同代完整覆盖的供应商三桶核 A；有缺口则按有证据部分标估，旧三元组与完整量不得相加，不以覆盖数相等断言没有功能调用。COUNT 直接按已记录次数估，含只有请求键的模型。getter 为多次读取，前后请求数与覆盖冲突、并发重置、畸形聚合均返回不可核对，不把新量配旧价，不将独立 first() 声称为原子快照。重读须由现有数据变化触发，禁止忙等或新消费者写回。
- F65-05 先将全清与单清两条路径做成兼容性门禁。完整通过要求旧分母归零且新写后分母只含新样本。当前全清不能由外部跨事务补写保证原子性，不遍历模型逐一补删，不另建 DataStore，禁止按前缀越权修复。无法证明全清结果时 65C 走既有错误通道，保留重置后不一致证据。清理键集合与读写键一致性列为原所有者后续兼容审议条件，本题不发放受保护实现写权。若审议未决，该项不验收。若投影出现多读、范围扩大、同 ID 合并或主线程回归，先撤接线再撤读类，旧数据原样保留。

### 阶段三　绑定选择与发布时点

**65C，设置页维护者，F65-01/03/04/05/06/07 → V65-01/03/04/05/06/07/09。** 唯一既有写文件 `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt`，另独占拟增 `apps/android/src/test/java/com/kiyori/feature/settings/screens/UsagePricing65Test.kt`。65B 提供只读数据。所有行、汇总、趋势与 Top 使用同一代输入；用已有估算、未知及错误展示方式明确范围。重置完成后重新核对，不能只清内存请求数。

1. 在点击返回前捕获不可变 `modelKey, mode, currency, exchangeRate, validatedPrices, generation`，所有挂起点只用该快照。一次只允许一个提交，先完成目标价、后提交模式，核读同一目标后再发布并关闭；取消传播，部分保存失败时保留已证实状态并明确失败，禁止自动重写。旧加载结果不得覆盖后续用户保存。原 setter 多次 edit，顺序调整不能保证断电原子性。
2. `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:33-34,1163-1177,1266-1269,1290-1292` 的私有存储和非空 getter 无法证明零价是否设置过。`apps/android/src/main/java/com/kiyori/data/collects/ModelPricingDefaultsCollect.kt:41-56,118-130,204-232` 的内置价及币种可作当前参考。例如 `apps/android/src/main/java/com/kiyori/data/collects/ScrapedModelPricingRowsCollect.kt:38` 的 COUNT 每次 USD 0.18，未保存模式经 getter 得 TOKEN，3 次从参考 USD 0.54 变为零。与明确自定义 TOKEN 不能仅靠同值判别。保留当前明确设置，重入时歧义展示为当前参考估算或未确认，不宣称恢复了自定义价。只有原所有者能提供存在性证据后才能验收完整跨进程恢复。禁止用第二份标记、改默认值或写历史账解决。
3. `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:385-402,425-435,681,1164,1314-1326` 已用现价和现汇，继续同一模型同一时间窗重估且仅在最后舍入。原值输入 0.25、价格变更、汇率变更分别验收，不能用新价解释服务商旧扣款。若切换模型时旧代覆盖、双写或误标历史费用，撤当前页改动，保留已写价格供核对，禁止批量改回。

**65D，账号展示维护者，F65-08 → V65-08。** 独占 `apps/android/src/main/java/com/kiyori/integration/ai/accounts/UsagePresentation.kt` 和拟增 `apps/android/src/test/java/com/kiyori/integration/ai/accounts/QuotaWindow65Test.kt`。未合并分支先核非空白窗口，再允许已知百分比对外投影。缺窗口时已用、剩余都置未知，复用已有未知文案；有窗口且报告 0 保留。若影响同池取最新或不同工作区隔离，只撤资格判断，不移除 Builder。

按完整文件核 50、61–63，未见上述写集重复。W020 的 MessageProcessingDelegate、W029 的 ExternalEngineTurnRunner、W030/61A 的 ChatHistoryManager、W052 的 ChatViewModel、W064 的 usage.rs、63-C/D 的 MessageCoordinationDelegate 与 AIMessageManager 只提供断言协作。64 保持调度写权，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt:18-27` 只核快照转发。旧 B 的同文件 UI 依赖整理交 65C 串行合入，先保留 V034。若后续另有正式文件锁，测试断言交原持有人合并，禁止平行改同一文件。

<a id="s6"></a>

## 6. 兼容性、风险与红线核对表

| 约束 | 核对与停止条件 |
| --- | --- |
| R48-01/04 | 自有 APK 0.1.0/1、库 0.1.0，冻结身份、namespace、旧路由。reader 不依赖 app，Nightmare 原执行器和包、独立 webtoapp:shell、上游与来源锁不动。terminal 只核父仓 |
| R48-02/03 | Rust 原解析与流确认、Kotlin 快照、Room 历史、原偏好、账号额度各自唯一。拒绝静默补量、盲重试、切模型、重投递。未决不变成功，无真实凭据或正文日志 |
| R48-05/06 | 整个 compatibility 只读，保留 ProviderUsageAggregate、ProviderUsagePersistence 的公开符号和存储，保留 Java、AIDL/JNI、Parcelable、ToolPkg/MCP、旧分桶、归档 v1–v4、Room 37、ObjectBox 5.4.2 及模型与备份 UID。缺失的覆盖与价格不回填。若兼容读者不能判别则阻断精确结论 |
| R48-07 至 10 | 不改离线能力、许可、署名、双语 README、历史证据、品牌和生成路径。不把本机缺输入计问题，不动上游、dist、CI 或重置真实账本。样本仅在隔离环境 |

<a id="s7"></a>

## 7. 防退化制度与自动化守卫设计

- 对 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ProviderUsageSnapshotTest.kt:31-83` 同 hop、估算和零，`apps/android/src/test/java/com/kiyori/data/model/ProviderUsagePersistenceTest.kt:59-164` 饱和及有效分母，`apps/android/src/test/java/com/kiyori/data/model/MessageTokenStatisticsTest.kt:10-31` 来源与零，增加跨层等值断言。固定 A、B、C、D，按输入顺序和稀疏帧分片回放。同一替换前后核 12 字段，禁止只比总数。正例 0、缺失、只报写；反例负数、非整数、越界、推理超输出、显式零覆盖前值。
- 让读侧按记录、模型、日期独立求和，先比较未舍入分子，再核展示精度。相同可比集合要求守恒；合入功能调用、导入旧聊天、重置、不同时间窗时明确列差，不要求强平。价格保存用可暂停假偏好在每次写后切换目标并注入失败。断言传入参数、目标、回读、最终发布代和无隐式重放。
- 以空隔离偏好对同一模型写满 12 字段，逐一比全清与单清后重读，保留无关模型、偏好和定价的对照。单模型重置只动目标，全清应覆盖全部模型统计。任何非法快照、未识别来源静默变零或异常吞掉均停。未通过 V65-05/07 不允许以 UI 防护替代存储验收。

<a id="s8"></a>

## 8. 后续实测与 `verification_pending` 清单

下列均未执行。U 前提为后续授权、产品根 Windows Gradle/JDK/SDK 及项目既有离线输入齐备。D 另需空白隔离 Debug 设备、专用假数据与可重开库，绝不指向日用安装。带 65 的测试及分支均拟建、尚不存在；测试类归属见第 5 章。没有样本或测试未选中按待核，不能报通过。

| 编号 | 状态 | 关联、前提及建议命令 | 样本与通过标准 | 失败判据 |
| --- | --- | --- | --- | --- |
| V65-01 | verification_pending | F65-01 → 65A/B/C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgUsageFold65Test*bucket*" --tests "*ToolPkgUsagePayloadAdapterTest" --tests "*UsageReadProjection65Test*cost*"` | A 分子 1080、总量 99。B 用实际流式字段对照先记录上游 90，再判 150 不可当作精确数。已证实并规范到互斥桶后应为 90 | A 仍计 420，B 被无条件加读，示例源端未证实却宣布闭合 |
| V65-02 | verification_pending | F65-02 → 65A，U，`./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgUsageFold65Test*valid*" --tests "*ProviderUsageSnapshotTest"` | -5/9、0/9、20/9/12、缺输出后补 9、推理 0、缓存只写。首组无完整覆盖，第二组有，超额推理无覆盖，合法稀疏值保留 | 错报零、超输出入账、漏合法更新或丢正文 |
| V65-03 | verification_pending | F65-03 → 65B/C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsageReadProjection65Test*window*" --tests "*MessageTokenStatisticsTest"` | D 两种旧值、全零、仅本地值、跨本地午夜、超出 30 日及逐行裁剪反例。D 分子 2000，旧请求未知，日期和模型按相同输入守恒 | 出现 940、旧缓存命中、漏零次数或跨窗混算 |
| V65-04 | verification_pending | F65-04 → 65B/C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsageReadProjection65Test*count*"` | 仅次数模型 2→3、无 token、同 token 不同次数、旧代迟到。0.25 元时结果 0.50→0.75，失败闭合计入已记录分母 | 行消失、次数停旧值、网络尝试另加 |
| V65-05 | verification_pending | F65-05 → 65B/C，D，`./gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.UsageStorage65Test#reset` | 两模型先分别写分母 90 和 40，单清只清目标，全清重开两者均为零，再写 20 得 20，定价未动 | 构造失败、残留 90/110、删定价、用另一次补删掩盖错误 |
| V65-06 | verification_pending | F65-06 → 65C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsagePricing65Test*save*"` | 假写者每次挂起时改选 B、返回、取消或抛错，只有 A 可能更新。完成且回读一致才发布，残留部分更新可见 | B 键变化、旧读取覆盖新价、失败提前关闭并表示成功 |
| V65-07 | verification_pending | F65-07 → 65C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsagePricing65Test*price*" --tests "*SettingsScreenLogicTest"` | 自定义三零、每次零、无模式的 COUNT、有意 TOKEN、改价与改汇率。区分已知零与无法判别，A 重估 13.80 原量不动。完整恢复需另有原持有人存在性证据 | 缺键直接号称免费，默认价冒充已保存，旧量被改，或把现价当历史扣款 |
| V65-08 | verification_pending | F65-08 → 65D，U，`./gradlew.bat :app:testDebugUnitTest --tests "*QuotaWindow65Test" --tests "*ModelDirectoryIdentityTest"` | 窗口缺失、空白各配 35%，返回两项 null。5h 配 0 须保留；同池 30→35 取 35，异工作区独立 | 无窗口仍显示 35/65、有效零消失或同池相加 |
| V65-09 | verification_pending | F65-03/04/07 → 65B/C，D，`./gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.UsageStorage65Test#archive` | 旧无覆盖与 v4 双零、变体、同 ID 审计冲突、空设备导入再重开。窗口按时间和内容变化，全部模型键和历史用量不因导入或改价重写 | 覆盖丢失、重报请求、冲突后出现额外行、越界时间计入 |
| V65-10 | verification_pending | F65-01/02/04 → 65A/B，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsageReadProjection65Test*hop*" --tests "*ProviderUsagePersistenceTest" --tests "*TokenStatisticsDelegateTest"` | C、同 hop 替换、内部两次尝试、另起工具 hop、切会话与后台二次补基数。C 得 5/3/2，总 220，命中 60/90 | 重加终帧、分母变 200、已确认零遗失或后台覆盖前台 |

### 可核验源码摘录

#### F65-01 · applyUsage 的旧输入

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:658-662`

```kotlin
        val reportedCacheRead = if (cacheMetricState == ProviderCacheMetricState.REPORTED) cachedInputTokens else 0L
        currentInputTokenCount =
            (uncachedInputTokens + cacheWriteTokens + cachedInputTokens - reportedCacheRead)
                .coerceAtMost(Int.MAX_VALUE.toLong())
                .toInt()
```

有效读量从旧输入剔除，缓存读另列。对三桶 A 可得到 30 和 60，不能把第一列直接当含读总数。

#### F65-01 · computeCostAndSavingsCny 的 TOKEN 分拆

`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:311-315`

```kotlin
                val clampedCached = cached.coerceIn(0L, input)
                val nonCached = (input - clampedCached).coerceAtLeast(0L)
                val costNative = (nonCached / 1_000_000.0 * pricing.first) +
                    (output / 1_000_000.0 * pricing.second) +
                    (clampedCached / 1_000_000.0 * pricing.third)
```

这里把缓存限定在输入以内再扣读。两列各自合法，组合后 A 的普通桶降到 0。

#### F65-01 · 示例 mergeUsage 的流式字段

`extensions/custom_ai_provider/src/main.ts:285-289`

```typescript
  return {
    input: Number(nextUsage.prompt_tokens || nextUsage.input_tokens || nextUsage.input || current.input || 0),
    cachedInput: Number(nextUsage.cached_tokens || nextUsage.cached_input_tokens || nextUsage.cachedInput || current.cachedInput || 0),
    output: Number(nextUsage.completion_tokens || nextUsage.output_tokens || nextUsage.output || current.output || 0)
  };
```

仅限可选示例。若 prompt_tokens 已含顶层命中，Kotlin 按互斥桶相加会把读量再计一次；不能用这个示例定义所有插件。

#### F65-02 · readCount 的非法值

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:91-97`

```kotlin
            if (decimal == null) {
                return ParsedCount(value = 0, invalid = true)
            }
            val invalid =
                decimal.signum() < 0 ||
                    decimal.stripTrailingZeros().scale() > 0 ||
                    decimal > java.math.BigDecimal.valueOf(Int.MAX_VALUE.toLong())
```

无法转为十进制数时仍有非空的 0；负数和非整数另有 invalid 标记。需要保留解析证据并独立判断每项覆盖。

#### F65-02 · applyUsage 的报告标志

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:681-685`

```kotlin
                source = ProviderUsageSource.PROVIDER,
                inputTokensReported = usage.input != null || previous?.inputTokensReported == true,
                outputTokensReported = usage.output != null || previous?.outputTokensReported == true,
                reasoningTokensReported = usage.reasoning != null || previous?.reasoningTokensReported == true,
                cacheWriteTokensReported = usage.cacheWrite != null || previous?.cacheWriteTokensReported == true,
```

非空决定本帧上报，先前覆盖又可沿用。需在稀疏合并后检查本次值是否有效以及推理是否超过输出。

#### F65-03 · MessageDao.getAiUsageRecordsSince

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:361-364`

```sql
            CASE WHEN providerTotalInputTokens > 0 THEN providerTotalInputTokens ELSE CAST(inputTokens AS INTEGER) END AS inputTokens,
            CASE WHEN providerOutputTokens > 0 THEN providerOutputTokens ELSE CAST(outputTokens AS INTEGER) END AS outputTokens,
            CASE WHEN providerCacheReadTokens > 0 THEN providerCacheReadTokens ELSE CAST(cachedInputTokens AS INTEGER) END AS cachedInputTokens,
            CASE WHEN providerRequestCount > 0 THEN providerRequestCount ELSE 1 END AS requestCount
```

四列分别以正值决定来源。显式零、未知和旧估算在返回 DTO 前已混合；金额投影不能事后还原。

#### F65-04 · allProviderModelTokensFlow 的入表条件

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1058-1062`

```kotlin
                    val cachedInputTokens =
                            readTokenCount(preferences, getTokenCachedInputKey(providerModel).name)
                    if (inputTokens > 0L || outputTokens > 0L || cachedInputTokens > 0L) {
                        result[providerModel] = Triple(inputTokens, outputTokens, cachedInputTokens)
                    }
```

三项都不为正的模型不会进入这个映射。即使偏好里单独有正的请求次数也不会产生行。

#### F65-04 · TokenUsageStatisticsScreen 的请求数快照

`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:239-243`

```kotlin
    LaunchedEffect(Unit) {
        val requestCounts = withContext(Dispatchers.IO) { apiPreferences.getAllProviderModelRequestCounts() }
        providerModelRequestCounts.clear()
        providerModelRequestCounts.putAll(requestCounts)
    }
```

Unit 为键只触发一次读取。在此组合持续存活时，另一次写入没有让这个 effect 重新执行的键。

#### F65-05 · getProviderCacheMetricPromptTokensKey

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:110-111`

```kotlin
        fun getProviderCacheMetricPromptTokensKey(providerModel: String) =
                longPreferencesKey("provider_cache_metric_prompt_${providerModel.replace(":", "_")}")
```

缓存有效输入分母有独立键。核全清名单时，应与缓存指标请求数和缓存读写量分别比对。

#### F65-05 · resetAllProviderModelTokenCounts 的匹配条件

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1094-1099`

```kotlin
                    keyName.startsWith("provider_usage_request_count_") ||
                    keyName.startsWith("provider_cache_metric_request_count_") ||
                    keyName.startsWith("provider_total_input_") ||
                    keyName.startsWith("provider_uncached_input_") ||
                    keyName.startsWith("provider_cache_read_") ||
                    keyName.startsWith("provider_cache_write_") ||
```

这里匹配缓存请求数、总输入和缓存读写，完整条件 1089–1102 中找不到分母前缀。单模型路径 1135 显式清零，是反证。

#### F65-06 · 定价保存协程的首次挂起

`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:979-983`

```kotlin
                    onClick = {
                        scope.launch {
                            modelBillingMode[selectedModel] = billingMode
                            apiPreferences.setBillingModeForProviderModel(selectedModel, billingMode)
                            if (billingMode == BillingMode.TOKEN) {
```

协程启动后直接读取外层选择，先更新内存模式并调用挂起写入。应在启动前冻结目标和换算输入。

#### F65-06 · 定价保存协程的后续三次写入

`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:991-995`

```kotlin
                                    explicitTokenPricing[selectedModel] = true
                                    modelPricing[selectedModel] = Triple(inVal, outVal, cacheVal)
                                    apiPreferences.setModelInputPrice(selectedModel, inVal)
                                    apiPreferences.setModelOutputPrice(selectedModel, outVal)
                                    apiPreferences.setModelCachedInputPrice(selectedModel, cacheVal)
```

后续每次仍从 selectedModel 取键。用假写者停在第一次挂起处切换选择，断言 B 的全部键没有被 A 更新。

#### F65-07 · 加载按次单价

`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:224-228`

```kotlin
                modes[providerModel] = apiPreferences.getBillingModeForProviderModel(providerModel)
                if (explicitCountsSnapshot[providerModel] != true) {
                    val savedPricePerRequest = apiPreferences.getPricePerRequestForProviderModel(providerModel)
                    perReq[providerModel] = if (savedPricePerRequest > 0.0) savedPricePerRequest else defaults.pricePerRequest
                }
```

读到零价时若已失去本次显式标记，会取默认按次价。区分离开组合与同一页面内重算。

#### F65-07 · getPricePerRequestForProviderModel

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1290-1293`

```kotlin
    suspend fun getPricePerRequestForProviderModel(providerModel: String): Double {
        val preferences = context.apiDataStore.data.first()
        return preferences[getPricePerRequestKey(providerModel)]?.toDouble() ?: 0.0
    }
```

缺键与显式保存的 0.0 返回相同值。只有原存储所有者能证明存在性，外层不应推定。

#### F65-08 · UsagePresentationBuilder.build 未合并分支

`apps/android/src/main/java/com/kiyori/integration/ai/accounts/UsagePresentation.kt:148-150`

```kotlin
        for (rec in unmerged) {
            val pct = rec.usedPercent?.coerceIn(0, 100)
            val wsText = rec.workspaceLabel?.takeIf { it.isNotBlank() }?.let { " · $it" }.orEmpty()
```

未合并记录对百分比仅作范围限制。必须单测窗口缺失且百分比有效的组合，测试调用不能证明当前生产 UI 已接线。
