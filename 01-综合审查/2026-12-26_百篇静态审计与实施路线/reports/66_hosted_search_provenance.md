---
id: "66"
wave: 12
title: "托管搜索引用、来源与证据卡片"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/", "apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/", "apps/android/src/main/java/com/kiyori/runtime/tools/", "apps/android/src/main/java/com/kiyori/runtime/chat/", "apps/android/src/main/java/com/kiyori/feature/chat/components/part/", "apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt", "apps/android/src/test/java/com/kiyori/", "extensions/deepseek_web_search/", "extensions/openai_web_search/", "docs/doc-src/contracts/extensions_workspace.md", "docs/doc-src/architecture/openai_hosted_web_search.md", "docs/doc-src/architecture/deepseek_web_search.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20260813-web-search", "20261217-search-tools", "20261226-wave0-deadcode-arch-docs"]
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

# 66 托管搜索引用、来源与证据卡片

先把成功结果写成 ToolResult，再让卡片和模型各读一遍，就能区分三类问题。OpenAI 的写端与读端对搜索动作和来源的计数不一致。DeepSeek 的结果数可以越过请求上限。两者还共用一条交付链，长结果会在专用解析前变成文本预览，短结果在代理调用或下一轮历史中又可能带回本应排除的字段。优先让同一次搜索的来源、诊断和投影在所有入口一致。

导航　[范围](#1-审计目标范围前置基线与扫描方法) · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [验证](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

双 main 与上列 HEAD 一致。依据两库 AGENTS、`CONTEXT.md:107-110,141-144`、`docs/doc-src/contracts/extensions_workspace.md:324-342`、`docs/doc-src/contracts/ai_execution.md:429-440`，沿 Android 普通聊天工具路径核对独立包级绑定、请求、响应、序列化、结果发布、模型请求和历史复用。只读 Git、rg、PowerShell UTF-8 文本。未运行脚本、构建、测试、联网、设备或付费探测，未读真实账户、会话和密钥。P1 表示给定输入分支可造成证据失效或输出范围变化，无实际服务发生率或 P0 依据。

- 报告库 `07-专项问题调查/2026-08-13_托管搜索日志分析与复核/10_20260813_field_matrix_deep_analysis_and_revision_7_plan.md:516-568` 讨论零证据保留，现有 NONE 与警告是反证。`09-技术调研与竞品分析/2026-12-17_联网搜索工具质量评估/OpenAI搜索测试报告_2026-12-17.md:10,44` 区分来源数与行内引用数，同目录 `搜索工具质量评估_2026-12-17.md:4,69` 记录固定条数和摘要体验。两者均未证明当前 Android 交付及重载完整。
- 报告库 `work/20261226-wave0-arch-deadcode-docs/plan.md:864-865,2113` 仅定位两个独立编译入口及大测试文件。查 A–E 施工图两包名和专题类名，B 的 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:1039` 为视觉与工具能力字段，不覆盖来源判据。按 `_catalog/` 的正式批次记录关联。
- [45](45_markdown_docs_drift_and_todo_governance.md) 的 F45-06/G360、F45-08/G362 同归 [50](50_synthesis_execution_work_orders.md) W019，已覆盖独立页面和端点文档偏差。另交 W019 核 `docs/doc-src/architecture/deepseek_web_search.md:40,59` 查询长度、可选参数与结构错误，以及 `docs/doc-src/contracts/extensions_workspace.md:330` 漏列 NONE。仅补事实，不计文档发现。[46](46_synthesis_dedup_and_conflict_resolution.md) 中 F25-05/G196/W012 是传输取消，F28-01/G213/W020 是消息提交，均不复报。34 的宽捕获表和 14 的列表命中不等同于证据错误。64 审普通模型准入，65 的费用口径不在此处计算。

## 2. 现状量化画像与热点分布

`git ls-files 'apps/android/src/*.kt'` 得 3,891。`git grep -l -e DeepSeekWebSearch -e OpenAIHostedWebSearch -e OpenAIWebSearch HEAD -- 'apps/android/src/*.kt'` 去重得 74，main 43、test 31，compatibility 与 androidTest 各 0。3,817 个未命中字串的文件不能算已审，按实际调用另追通用发布与兼容层。74 份做路径分层，核心段落逐分支核，未通读全部测试。文件名含 WebSearch 的 67 份中排除通用结果卡及其测试、全屏搜索设备测试共 3 份，余 64 份均在 74 中。

| 热点 | main / test 文件 | 重点分母与反证 |
| --- | ---: | --- |
| OpenAI 运行时及包桥 | 18 / 18 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:74-405` 产出，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:177-665` 还原。`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParserTest.kt:506-552,588-653,815-870,946-1094` 分别检验部分缺失、打开页与引用重合、无证、重叠与越界，分支测试需再串联写回 |
| DeepSeek 运行时及包桥 | 12 / 9 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt:11-61` 只产出列表。`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchGatewayTest.kt:39-71,76-103` 已有请求五条返回一条与重试后空数组，`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidenceParserTest.kt:111-113` 校验自报总数 |
| 结果卡 | OpenAI 3 / 1，DeepSeek 2 / 1 | 两个 Presentation 文件分别管理来源/轨迹和列表/正文，OpenAI 另有解析日志。分批展示都为 8，不等同于请求条数 |
| 文件名未含 WebSearch 的命中 | 8 / 2 | 包配置、注册、脚本、分组、配对、XML 路由与投影。主模型和历史仍要追到词法分母外 |

### 请求与终态

精确身份见 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchModels.kt:12-13` 的 `deepseek_web_search:deepseek_search` 与 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchModels.kt:13-14` 的 `openai_web_search:openai_search`。前者接受条数和正文选项，后者在 `extensions/openai_web_search/src/packages/openai_web_search.ts:18-37,96-100` 声明查询与上下文并组装请求，不应从显示名、协议代理名或 JSON 形状推断工具。

1. DeepSeek。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchBindingResolver.kt:165-184` 只取本包环境。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchToolPkgBridge.kt:29-50,80-183,392-405` 验调用者和参数后编译并执行。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchPolicy.kt:26-90,140-210,240-255` 与 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchModels.kt:16-30` 规定查询 10,000 个码点、原问题 128、可选 localization 长度 64、count 1–50 默认 10、超时 1–300 秒默认 60。`extensions/deepseek_web_search/src/packages/deepseek_web_search.ts:25-38,87-100` 与 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchRequestCompiler.kt:10-19` 确认 query、count、need_content 以及按需带原问题与位置。未据字段存在推断自动采集。
2. `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchGateway.kt:72-89,146-201,433-451,510-517` 限正文 4 MiB，关闭客户端重试和重定向，仅已收到 408、429、5xx 时至多三次尝试，单次退避上限 10 秒。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchRequestLifecycle.kt:113-149` 处理取消与终态。该既有策略不适用于未知提交、解析错误或 OpenAI。
3. OpenAI。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchBindingResolver.kt:37-44,134-205,263-303` 与 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgOpenAIWebSearchBridge.kt:425-435,505-517` 分开普通调用和明确探测，后者有 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchCompatibilityProbe.kt:131-144` 的 URL 引用条件。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchModels.kt:14-23`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchPolicy.kt:151-213,259-266` 限 query 8,000 个 UTF-16 单元、可选 max_output_tokens 1–64,000。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchRequestCompiler.kt:33-57,72-104` 将 return_token_budget 放在 web_search 工具内，外层 required、include sources、store/stream 关闭。两种预算都不约束本地 XML 长度。
4. `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchAdmissionController.kt:65-105,141-165`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchGateway.kt:45-69,99-117,143-167,329-350` 默认排队 60 秒、请求 300 秒、并发 1、RPM 0 不限，取得许可后一次请求，正文上限 4 MiB。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchRequestLifecycle.kt:242-285` 结算只领取一次。未把兼容探测、片段流或重复请求算作恢复路径。

## 3. 制度性与根因诊断

### 两种成功载荷的证据含义

- OpenAI revision 7 要求 completed、调用与非空输出，见 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:79-161`。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchUrlIdentity.kt:45-88,95-114` 保留展示地址，身份以协议、主机、非默认端口、编码路径和保序查询构成，忽略片段及 utm_、gclid、fbclid，保留有业务含义的区分。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:162-221,251-315,628-733` 先算通道差集，合并 URL 后在本次调用内从 S1 顺排，feed 接续编号，无 URL。重复引用可共享同一来源，同一末端对同号只插一次。动作来源缺项或有坏条目保留其余有效来源并记录覆盖与告警，非法行内区间则失败。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchAnswerNormalizer.kt:23-64` 删除非代码的空链接并平移区间，覆盖删除段会拒绝。标记只对应本次搜索回答。
- `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:223-232,316-354` 有双通道、仅引用、仅动作 URL、结构化 feed、NONE 五类。仅有打开记录不等于检索证据。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:265-340,391-399,622-645` 检查来源 ID 唯一、引用和已引来源一致、URL 身份与区间、计数和 NONE 警告。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchModels.kt:649-688` 持久化形态同时含原回答、标记版和来源表。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchMainModelProjection.kt:49-95,97-111` 优先标记版，仅带已引来源、总数与必要诊断，Invalid 变为错误摘要。
- DeepSeek revision 1 的 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt:16-60,78-85` 要求整个数组逐项有效，authority 为 -1 到 4，rerank_score 有限且为 0 到 3。空数组成功，缺数组、坏项、坏 URL 不接受部分成功。重复 URL 仍保留各自位置和 rank，不能移植 S 编号。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchModels.kt:181-209` 由数组生成 result_count，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidence.kt:98-179` 还原并核 rank 从 1 递增。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchMainModelProjection.kt:35-68,70-84` 留检索字段，去正文、站点图标，不产生回答或引用。

### 从发布到读回

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1024-1053,1276-1313,1634-1657` 把预算处理注册为 prepare。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublication.kt:35-55` 在同一数组保存处理后的结果，按序发给界面并返回整批。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2782-2796,2827-2847,2905-2958` 正常非覆盖分支再构建工具反馈。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:78-103,132-207,252-299` 区分 UI 和后续模型，在两种专用 JSON 上做 XML 安全转义，依调用预留信封。两层限额分别约束单条内联与整批消息。

`apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt:983-1004,1054-1067,1145-1205` 在成功且工具名精确匹配时才解析，Invalid 提示后保留普通结果。`apps/android/src/main/java/com/kiyori/feature/chat/components/part/DeepSeekWebSearchResultPresentation.kt:7-36,45-74,87-96` 配合 `apps/android/src/main/java/com/kiyori/feature/chat/components/part/DeepSeekWebSearchToolResultDisplay.kt:63-78,123-138,169-176,381-382` 按请求和渲染实例管理列表与两类逐项展开，校验可点地址，空态独立。`apps/android/src/main/java/com/kiyori/feature/chat/components/part/OpenAIWebSearchResultPresentation.kt:5-17,30-72,84-101` 配合 `apps/android/src/main/java/com/kiyori/feature/chat/components/part/OpenAIWebSearchToolResultDisplay.kt:63-92,147-176,197-238,846-849` 默认摘要收起，有已引项时先过滤，展示标记版、NONE 提醒、轨迹及警告。视觉过滤不重新编号。

历史由 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:3347-3393` 的持久化路径与 `apps/android/src/main/java/com/kiyori/runtime/chat/AssistantReplayHistoryProjection.kt:337-375` 维持工具闭合。`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:1325-1355` 可将同角色完整消息作为 ASSISTANT 送入下一轮。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:800-820,894-909,971-978` 分解为 TOOL_RESULT 后只为 apply_file 特判。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:471-489,906-925` 的原生路径把 content 值写入 functionResponse。`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:1110-1134` 的摘要剪裁是另一条路径，不能据此认定普通历史也已裁剪。结论限实际保留的完整标准工具块，不推及已摘要历史、第三方 hook 或所有后端。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F66-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:178-194,430-438,456-483`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:576-606` | 一次 search 给两个不同 query、无 sources、有合法引用。写端按一个 output 记 MISSING，读端按两个展开动作算 PARTIAL，合法引用随整卡被拒，模型得到 Invalid | 覆盖率分母丢失原动作粒度，missing 索引指向原 output | 中 | 保留 revision 7 与原索引 |
| F66-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:159-175,223-253,448-453`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:375-389` | 只有 open_page URL 和文字、没有引用或 action.sources 中的 URL 时选 NONE，却把打开页加入 all_sources，读端要求空集。仅有 feed 加打开页同样会被拒。已有其他来源时还会抬高总数 | 诊断 URL 越过证据模式边界，去重只保护已重合的 URL | 中 | 不改历史编号 |
| F66-03 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:177-178,325-339,647-659`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchMainModelProjection.kt:53-57`、`apps/android/src/main/java/com/kiyori/feature/chat/components/part/OpenAIWebSearchToolResultDisplay.kt:175-177` | 历史合法引用仍为 S1，单独保留过期的标记串时，卡片与模型会照用错号。标记串为空时 UI 与模型还可能分读两个值 | 校验引用表但只要求派生答案为字符串，未按真实区间比对。标准写端有生成逻辑，未证实常态损坏 | 中 | 只读原件，拒绝猜号 |
| F66-04 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:576-612,779-787`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:302-332,762-767` | 普通负值、倒序和越界已拒。兼容返回小数偏移可经 optInt 收窄，合法数值范围内仍可能切开补充字符，插标破坏文本 | 转换早于类型核验，范围检查未核 UTF-16 边界。发生率未知 | 中 | 保持现行坐标和错误码 |
| F66-05 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt:11-28`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidence.kt:123-133,152-157,173-178`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchGateway.kt:146-180` | count 为 1 却回两条时，按数组顺序生成 rank 和 result_count，三者各自有效，模型仍获两条。若超过 50，批次展开也只延后展示 | 接入端收到 request 却未传上限，还原仅核自洽，未核请求约束 | 低 | 不按 URL 去重或静默截断 |
| F66-06 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/ToolExecutionLimits.kt:6-11`、`apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt:29-53,67-68`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:260-299,410-415,433-446` | 成功搜索 JSON 超过 24,000 单元会被路径或失败说明和预览替换，卡片与模型都不能按原 schema 解析。多条各自合格也可能按 64,000 总预算切断模型 JSON | 先统一保存预览再识别证据，末级仅保 XML 闭合，未保证内部 JSON 原子性 | 高 | 保留预算、原始审计与已执行事实 |
| F66-07 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:148-151,190-215,1046-1052,1483-1513`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:144-170` | 已批准 package_proxy 调用精确搜索工具且结果在限内时，UI 按目标名呈现，模型侧却按外层名投影。两专用解析均 NotApplicable 后可能提交整页正文或未引来源 | 协议工具名与目标工具名用于同一字段，精确匹配在外层名上失效 | 高 | 交 69 保持调用配对、权限、代理协议 |
| F66-08 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:800-820,894-909,971-978`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:471-489,906-925` | 直接调用成功且短结果写入可重放历史。下一轮同角色重载时完整标签被当工具反馈，可再次携带 DeepSeek content 或 OpenAI 未引 URL。即时请求已投影仍挡不住此路径 | 历史做调用闭合和文件工具特判，缺少同一搜索投影 | 高 | 交 63-D，仅改请求副本 |

## 5. 分阶段打磨与重构方案

按最终文件名先查 50 的逐路径表，再检索 51–65 各篇第 5 章。以下为未来变更清单，未建测试全部标拟增。共享路径只由原主单合入，本篇交差量及断言。正文对证据和依赖的引用均不授予写权。

### 阶段一　固定两份结果契约

- **66-A，OpenAI 证据维护者，F66-01 至 04 → V66-01 至 04、09。** 独占 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt`，拟增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchIntegrityTest.kt`。先加当前写入再读取的失败样本，随后分三次提交。其一，保留原 output 索引和展开查询。写端仍据原动作分类。读端用已有事实验证可成立性，不再认定查询行数即动作数。无 search 要求 NOT_APPLICABLE，有损坏项的 search 走 PARTIAL。无坏项、有缺失且另有真实 search 来源时核 PARTIAL，仅有缺失时核 MISSING。混合 feed 或非 search 来源无法由旧格式唯一逆推时以原 coverage 为候选，核缺项非负、唯一、数量不超过可能的搜索动作数与 web_search_calls，拒绝确定矛盾，绝不反写旧索引。不可把原 output 索引拿去下标展开数组。
- 其二，新结果只从真正的 action sources、citation、feed 建表，open_page 仍保留在动作、诊断、域名核对及已有跨通道匹配中。保留真实来源的首见顺序、同号多区间及 feed 排序。旧有混合记录保留原 S 号、原表和原回答，独立打开页若要排除只过滤展示副本并重算对应计数，不能把后继来源前移补号。旧 NONE/feed 自相矛盾记录若不能逐项证明独立打开页身份，仍走显式 Invalid 和原文入口。
- 其三，共用 `checkedSpan(rawStart, rawEnd, text)` 与 `marked(answer, orderedSpans)` 纯函数。先确认整数类型、无溢出、正长度和两端均不分割代理对，按段偏移合并，再核正规化后位置。按结束位置分组、同端同号去重、倒序插入。读端只对比生成值与保存值，不扫描回答猜 URL，原文自带括号保留。矛盾走已有 CITATION_INVALID 或 EVIDENCE_INCONSISTENT。回滚按标记、来源、覆盖逆序逐对撤写读实现，保留历史与失败夹具，停止发布无法自读的候选。
- **66-B，DeepSeek 响应维护者，F66-05 → V66-05、09。** 独占 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidence.kt`，拟增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchCardinalityTest.kt`。对既有 parseResults 复用一处数组长度判定，请求端传 request.count，还原端传已验 count，保留无参上限调用兼容并限至 MAX_COUNT。数组存在且类型正确后、分配列表前验 `0 <= size <= count`。越限明确报 results 结构错误，保留 rank、空数组及少于请求数的成功语义，不额外联网。若历史超额记录误伤，保留原件及无效说明，撤本单判定，不改原始数据。

### 阶段二　把证据识别移到有界交付之前

- **66-C，聊天结果格式维护者，F66-06 至 08 → V66-06 至 08、10。** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt`，拟增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/HostedSearchDeliveryTest.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/HostedSearchReplayTest.kt`。先在内存建立一次性的交付结果 `prepare(targetName, original, remaining) → (visible, model)`。保留 24,000 单条预算、原始审计和既有大结果文件，完整 JSON 尚在时按精确目标生成模型投影。能内联的 UI 仍用原载荷。超限时沿用明确的保存结果与可复制入口，界面说明超限，不能把路径预览当 JSON 错误。写文件失败只报保存失败，不能同时宣称 raw_saved 成功，取消继续抛出。禁止重新读取任意路径、自动拉取或截断后重造来源。
- 末级先对 XML 转义后的模型投影计量。每个搜索结果只允许完整投影或可解析的现有失败摘要。预算不足时明确报告投影不能交付，保留执行终态与调用 ID。先为全部调用预留必要信封和最小诊断再分配剩余，若最小集合也超限则在提交前显式停止，不发残片、不触发工具重跑。普通工具仍沿原预算。以同一纯函数支持历史读端，已经投影的受信请求内对象按类型复用，历史不能靠一个 projection 字段免验。
- **69 工具执行主单接入差量。** `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt` 只归 69。请其在权限与账本之后、预览替换前按调用位置捕获已解析真实目标，分别保有 `targetName、invocation.tool.name、providerName、providerCallId、terminal、index`。发布回调用 visible，返回批次用同位置 model，保留协议名和匹配标识。避免模型结果又进完整证据解析器，可用仅本轮持有的内部类型标记，由 66-C 消费。不得以显示名替换协议名或根据 JSON 内容推断目标。若接口无法在现有只读兼容层传递，冻结该组合交付并复核，禁止用全局映射或改受保护入口。
- **W015 界面差量。** `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt` 按已确认预算状态区分保存预览与真正 Invalid，仍走现有通用复制入口。兼容旧预览不伪造卡片。W015 合入前先验标记来源，不能按文本前缀自由认定。回滚先撤 69、W015 的消费变更，再撤 66-C。保留账本、原存储与请求对应关系。

### 阶段三　统一重载与跨轮验收

[63-D](63_persona_prompt_activation.md) 独占 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt`、`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt`。F66-08 的唯一接入差量为在 normalizeToolResultMarkupForModel 中，对已闭合、精确名称、成功的历史搜索块调用 66-C，保留标签、调用标识和顺序，只替换 content 副本。已投影历史要按提供方最小字段白名单及类型核验，无法证明完整性时用已有错误摘要，不能恢复不存在的引用。apply_file 和其他工具不变。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt` 归 [62-F](62_multimodal_attachment_binding.md)，只交原生出站断言。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt` 留给 70，只交 XML 模式与长对话裁剪后的闭合断言。V66-08、10 校验过才接通，回滚先撤历史接线，切勿改写旧消息、清除历史或复制存储。

## 6. 兼容性、风险与红线核对表

| [48](48_synthesis_redlines_and_compatibility_audit.md) 条款 | 准入与停线条件 |
| --- | --- |
| R48-01、04、05 | 固定自有 0.1.0/1、自有库 0.1.0、com.kiyori、原 namespace、兼容层、历史路由、AIDL/JNI、ToolPkg、两套 schema 和协议。reader 不依赖 app，Nightmare 原执行器与命名空间保留，WebToApp 上游及来源锁只读、shell 独立，terminal 仅父仓。意外改动即撤候选 |
| R48-02、03 | 环境仓库持配置、各 lifecycle 持终态、原审计持事实、卡片只持展开。未知提交、取消或证据丢失不得换站、换模型、自动补搜、静默兜底或补引用。不得复制凭据、正文或 URL 到日志 |
| R48-06 至 08 | 不变更存储、键、数据库、ObjectBox 版本及 UID 备份。保留历史、离线能力、许可、署名、双语 README、恢复资料和本机忽略输入。原文缺项不猜补 |
| R48-09、10 | 不执行真实服务或远端操作。新锁与旧单按完整路径串行复核，历史报告保留。旧凭证、设备或构建数字不抵扣待验 |

## 7. 防退化制度与自动化守卫设计

- 在 66-A/B 的拟建测试中用固定虚构域名 `docs.example`、`atlas.example`，按请求编译、假响应、结果 toJson、证据解析、模型投影、卡片策略依次断言。OpenAI 校验每个引用恰有一个 URL 身份、所有标记由区间生成，允许多区间共用一号。DeepSeek 校验顺序、rank、数量和重复地址，禁止生成 answer。坏项与空态必须分别断言，不能只看 success。
- 66-C 测试从实际发布入口注入内存保存器、失败保存器和取消，收集界面文本、同轮反馈、历史重载后的原生与 XML 请求。逐调用核对外层名、目标名、调用 ID、顺序、终态和内部 JSON。判定模型副本剔除字段时用唯一虚构哨兵，避免标题与正文偶然相同。测试失败仅记录向量编号、错误枚举与长度。
- 后续授权开发时按第 8 章跑定向离线套件，断言未执行、过滤无匹配、出现意外出站、读端拒绝正常写端或旧件字节变化均阻断相应候选。无需改共享 CI 文件。UI 单测不替代实际设备展开和复制验证。

## 8. 后续实测与 `verification_pending` 清单

统一前提为后续另获验证授权，在产品根已有 JDK、SDK、Gradle 与离线缓存，禁实网、真实凭据与付费探测。V66-01 至 08 的类均拟增且当前不存在。命令只列建议，本篇未执行。

| 编号 | 状态 | 前提、工单与建议命令 | 样本及通过和失败标准 |
| --- | --- | --- | --- |
| V66-01 | verification_pending | F66-01，66-A 落地后 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*OpenAIHostedWebSearchIntegrityTest.coverage*"` | 一个 search 设两查询且无来源、有引用，另测两个 search 仅一个缺项、全部缺项、一个坏来源。应依次 MISSING、PARTIAL、MISSING、PARTIAL。写入后自拒或坏项静默消失即失败 |
| V66-02 | verification_pending | F66-02，66-A `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*OpenAIHostedWebSearchIntegrityTest.openPage*"` | 打开页单独、加 feed、同 URL 引用、独立 URL 加正常来源。分别 NONE 且有警告、仅 feed、一项真实引用、总数不增。打开页未入轨迹、误造 S 号或旧号改变即失败 |
| V66-03 | verification_pending | F66-03，66-A `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*OpenAIHostedWebSearchIntegrityTest.markers*"` | 同末端重复引用及异号、空链接前移、原文自带方括号、过期标记和空派生串。正常重建字面一致，矛盾保留原文并显式 Invalid。错号送模型或误删原文即失败 |
| V66-04 | verification_pending | F66-04，66-A `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*OpenAIHostedWebSearchIntegrityTest.span*"` | 多段、补充字符前后、正好到末尾、小数、负数、零宽、跨段、越界及切开代理对。合法定位与正文一致，其余明确失败。收窄成合法数字、拆字或猜测偏移即失败 |
| V66-05 | verification_pending | F66-05，66-B `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*DeepSeekWebSearchCardinalityTest"` | 请求 1 回 0/1/2，50 回 49/50/51，重复 URL、错 rank、缺字段。正常空少足量保序，其余越限或坏项整组拒绝。部分冒充完整、去重重排或重复请求即失败 |
| V66-06 | verification_pending | F66-06，66-C 与 69、W015 接好 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HostedSearchDeliveryTest.budget*"` | 两包序列化 23,999/24,000/24,001 单元，长正文短摘要、保存失败、取消及三份各 22,000 单元模型载荷。内联边界正确，完整模型 JSON 或明确无法交付，整批不超 64,000。预览误作证据、错误保存标志、残片或重跑即失败 |
| V66-07 | verification_pending | F66-07，66-C 联 69 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HostedSearchDeliveryTest.proxy*"` | 直接与获准代理各一次，同名逆序完成和普通相似名称。UI 仍按目标，反馈保留外层调用 ID，搜索均去专属冗余字段，普通工具不变。串单、改协议名或多带正文即失败 |
| V66-08 | verification_pending | F66-08，66-C 联 63-D、62-F、70 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HostedSearchReplayTest"` | 短结果先显示再模拟同角色重载，含已投影、普通工具及不闭合对照。原生与 XML 均无整页正文或未引来源，历史原文不变，未闭合不补结果。二次错误投影、原文入模或改库即失败 |
| V66-09 | verification_pending | 66-A/B 现有包策略与网关，限本地模拟传输 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*DeepSeekWebSearch*Test" --tests "*OpenAIHostedWebSearch*Test" --tests "*ToolPkg*WebSearchBridgePolicyTest"` | 两套字符上限及上限加一、无绑定、取消、超出 4 MiB、限流、域名策略、跟踪参数与业务参数。应仅 DeepSeek 指定状态退避，OpenAI 单次，身份按约合并。换端点、坏身份合并或多终态即失败 |
| V66-10 | verification_pending | 66-C 及读端联验，现有策略类 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*WebSearchResultPresentationPolicyTest" --tests "*ThinkToolsXmlNodeGrouperTest"`。另需获准的离线测试设备与预装含虚构会话的候选，`adb shell am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori` | 从对话打开 0/8/9 项、同名不同请求、无证、损坏旧件与超限说明，重开会话。确认增量展开、已引筛选、正文独立、普通复制与无外访。错位、跨请求状态串用、错误项丢失或只跑策略未看设备均不销账 |

### 可核验源码摘录

#### F66-01 · OpenAIHostedWebSearchResponseParser.parseSearchAction

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:478-483`

```kotlin
        if (type == "search") {
            searchActionIndexes += outputIndex
        }
        if (type == "search" && (sourceArray == null || sourceArray.length() == 0)) {
            missingSourceActionIndexes += outputIndex
        }
```

缺项集合记录原 output 索引。两条查询共用一个 search 时，集合中只有一个索引。

#### F66-01 · OpenAIHostedWebSearchEvidenceParser 的 expectedCoverage

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:587-592`

```kotlin
                        sourceDiagnostics.missingSourceActionIndexes.isNotEmpty() &&
                            sourceDiagnostics.missingSourceActionIndexes.size <
                                actions.count { action ->
                                    action.type ==
                                        OpenAIHostedWebSearchEvidenceActionType.SEARCH
                                }
```

还原时以展开后的 SEARCH 行数比较。一个缺项与两行查询就会落入部分缺失条件。

#### F66-02 · OpenAIHostedWebSearchResponseParser.parseWithDiagnostics

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:237-242`

```kotlin
        openPageUrlsByIdentity.forEach { (identityKey, _) ->
            val identity = reportedUrlsByIdentity.getValue(identityKey)
            mergeSource(
                sourcesByIdentity = allSourcesByIdentity,
                source = RawSource(identity = identity, title = null),
            )
```

在模式已选定后，独立打开页也合入总表。核查既要保留轨迹，又要区分独立打开和同址真实引用。

#### F66-02 · OpenAIHostedWebSearchEvidenceMode.NONE 的读端

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:384-389`

```kotlin
            OpenAIHostedWebSearchEvidenceMode.NONE ->
                validate(
                    condition = allSources.isEmpty() && citedSources.isEmpty(),
                    code = OpenAIHostedWebSearchEvidenceInvalidCode.SOURCE_INVALID,
                    fieldName = "all_sources",
                )
```

NONE 明确要求两张表为空。这里不能用生成虚构证据的方式消除冲突。

#### F66-03 · OpenAIHostedWebSearchEvidenceParser.parseEvidence

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:653-657`

```kotlin
            evidenceMode = evidenceMode,
            answer = answer,
            answerWithSourceMarkers = root.requireString("answer_with_source_markers"),
            searchActions = actions,
            citations = citations,
```

还原对象中标记回答直接取自字符串。须用前面已经核过的区间与来源逐字比对，保留正文自身的方括号。

#### F66-03 · OpenAIHostedWebSearchMainModelProjection.buildParsedProjection

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchMainModelProjection.kt:53-57`

```kotlin
                if (evidence.answerWithSourceMarkers.isNotBlank()) {
                    put("answer_with_source_markers", evidence.answerWithSourceMarkers)
                } else {
                    put("answer", evidence.answer)
                }
```

非空标记串优先进入模型。既要验证错号被识别，也要验证正常答案只发一份。

#### F66-04 · OpenAIHostedWebSearchResponseParser.parseAnnotations

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:588-593`

```kotlin
            val startIndex = annotation.optInt("start_index", -1)
            val endIndex = annotation.optInt("end_index", -1)
            if (startIndex < 0 || endIndex <= startIndex || endIndex > partText.length) {
                throw OpenAIHostedWebSearchException(
                    code = OpenAIHostedWebSearchErrorCode.CITATION_INVALID,
                    message = "OpenAI Web Search citation span is outside the answer text.",
```

比较发生在 optInt 之后。除了超界，需验证转换前的整数条件与字符边界。

#### F66-05 · DeepSeekWebSearchResponseParser.parse

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt:11-14`

```kotlin
    fun parse(
        responseJson: JSONObject,
        request: DeepSeekWebSearchEffectiveRequest,
    ): List<DeepSeekWebSearchResultItem> = parseResults(responseJson)
```

编译后的请求到达此处，但数组解析只接收响应。少于 count 可以成功，多于上限需显式处理。

#### F66-05 · DeepSeekWebSearchEvidenceParser.parseEvidence

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidence.kt:173-178`

```kotlin
        val resultCount = root.requireIntegralInt("result_count")
        validate(
            condition = resultCount == results.size,
            code = DeepSeekWebSearchEvidenceInvalidCode.EVIDENCE_INCONSISTENT,
            fieldName = "result_count",
        )
```

自报总数与数组长度相等并不能证明满足请求约束。用合法连续排名和过量条数单独隔离该条件。

#### F66-06 · ToolResponseBudget.bound

`apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt:31-35`

```kotlin
        val error = result.error.orEmpty()
        val budget = ToolExecutionLimits.MAX_INLINE_TOOL_RESPONSE_CHARS
        if (text.length <= budget - error.length) return result
        val full = if (error.isBlank()) text else "Error: $error\n\n$text"
        val media = MediaLinkParser.extractAttachmentTags(text)
```

单条预算先合并正文与错误长度，超额才进入保存与预览逻辑。测试以处理后的字符串单元计量。

#### F66-06 · ToolResultPublication.complete

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublication.kt:38-42`

```kotlin
        completed[index] = prepare(result)
        while (publishedCount < completed.size) {
            val next = completed[publishedCount] ?: break
            try {
                publish(publishedCount, next)
```

发布者取得 prepare 的返回值，results 还会取同一数组。需要同时断言可见内容和模型输入。

#### F66-06 · ConversationMarkupManager.truncatePayload

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:443-445`

```kotlin
            return payload
                .take(maxChars - TOOL_RESULT_TRUNCATION_SUFFIX.length)
                .trimEnd() + TOOL_RESULT_TRUNCATION_SUFFIX
```

字符截取并追加后缀可以保住外层信封，但没有检查内部 JSON。应用多条等额分配的样本复核。

#### F66-07 · ToolExecutionManager.providerResultForInvocation

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:148-151`

```kotlin
    internal fun providerResultForInvocation(
        result: ToolResult,
        invocation: ToolInvocation,
    ): ToolResult = result.copy(toolName = invocation.tool.name)
```

用于调用配对的名称取自外层 invocation。需保留该名称，同时将已解析目标交给搜索投影。

#### F66-07 · ConversationMarkupManager.formatToolResult

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:149-154`

```kotlin
                            toolName = result.toolName,
                            serializedResult = rawResult,
                        ) ?: DeepSeekWebSearchMainModelProjection.project(
                            toolName = result.toolName,
                            serializedResult = rawResult,
                        ) ?: rawResult
```

两次分派都使用同一个结果名。外层代理名不命中时可返回原载荷，不能放宽到按 JSON 猜工具。

#### F66-08 · ConversationService.normalizeToolResultMarkupForModel

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:899-904`

```kotlin
            val toolName =
                ChatMarkupRegex.nameAttr.find(attrs)?.groupValues?.getOrNull(1).orEmpty()

            if (!toolName.equals(APPLY_FILE_TOOL_NAME, ignoreCase = true)) {
                return@replace matchResult.value
            }
```

现行过滤仅针对文件工具。对已经闭合的搜索历史，应在请求副本上复用模型投影。

#### F66-08 · GeminiProvider.parseXmlToolResults

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:484-488`

```kotlin
            val functionResponse = JSONObject().apply {
                put("name", toolName)
                put("response", JSONObject().apply {
                    put("result", resultContent)
                })
```

原生响应对象接收上游交来的结果正文。历史专用字段是否已去除应在这一消费边界核验。
