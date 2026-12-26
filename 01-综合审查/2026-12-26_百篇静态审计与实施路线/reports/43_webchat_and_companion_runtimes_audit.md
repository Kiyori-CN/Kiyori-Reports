---
id: "43"
wave: 9
title: "WebChat 前端与 Codex/Antigravity 配套运行时审计"
category: "配套运行时与前端工程"
scope: ["apps/web-chat", "apps/codex-runtime", "apps/antigravity-runtime", "libraries/agent-runtime-contract", "apps/android/src/main/java/com/kiyori/integration/http", "apps/android/src/main/java/com/kiyori/platform/engines", "apps/android/src/main/java/com/kiyori/runtime/engines", "apps/android/src/main/java/com/kiyori/integration/ai/accounts", "config/agent-runtimes", "tools/android", "buildSrc", ".github/workflows"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-c-docs-standard"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 7
  p2: 5
verification_pending_items: 12
---

# 43 WebChat 前端与 Codex/Antigravity 配套运行时审计

优先确认消息是否已受理、配套进程是否已退出、授权代际是否仍可用。静态发现 12 项，均未据此推断线上事故或实际攻击可达性。`completed` 仅指本次静态审计。下文路径从产品仓根起算，报告库路径单独说明。

## 1. 审计目标、范围、前置基线与扫描方法

在 F 盘两仓指定 main 基线上读双方 `AGENTS.md`、产品 `CONTEXT.md` 与领域契约。WebChat 从类型、流解析、上传草稿、两种消息外观追至 Android HTTP 回执和资源交付。配套端从宿主登录、绑定、打开、取消到管道回收及构建校验。仅 PowerShell 读文本与 rg 检索，未执行项目、脚本、构建、测试、Lint、联网或设备操作。仅作防御性工程核对，未读取用户凭据、验证攻击或分析密码算法。整改不增加产品能力。

**前置资料及去重。** 报告库 `work/20261226-wave0-arch-deadcode-docs/plan.md:1536–1537,1856` 标记 IPC 依赖和长文件，`work/20261226-blueprint-b-arch-deadcode/blueprint.md:979,994,2646` 明确保留账号 owner 的 Binder 依赖、动态资源入口，`work/20261226-blueprint-c-docs/blueprint.md:24` 已排模块清单修订。本篇不重复计架构导入、目录或文档债，补入受理顺序、租约、终止条件和产物证据。

| 同轮报告 | 已有范围 | 本篇边界 |
| --- | --- | --- |
| 04、23 | 跨进程外观、任务栈，备份恢复和凭据隔离 | 仅核配套 UID 内授权与进程代际，不变更 Activity、恢复格式或备份排除表 |
| 24、25 | F24-01/02 的缓存清理、上传租约及旁车，网络客户端和代理一致性 | 仅看前端附件状态和配套 relay 随通道释放，不改上传文件、TTL 或代理路由 |
| 28、29 | 报告库 `work/full-audit-2026-12-26/reports/28_ai_chat_execution_streaming_and_engines_audit.md:78–79,91–96` 已审执行端结算、响应恢复、用量。29 审编队、计划和审计 | 从 receipt 到浏览器状态，从宿主调用到配套进程退出，不另建执行账本或重计 F28-01 |
| 30、35 | 共享 WebView、下载器，组件、签名和日志 | WebChat React 展示与配套 stderr 临时缓冲，APK 内条目完整性。无共享浏览器、设备凭据或签名策略变更 |

## 2. 现状量化画像与热点分布

`rg --files` 枚举四目录可见文件 132 个。Web 统计 `src` 下 ts/tsx（含声明），其余取 `src/main` 的 kt/aidl。用 `Get-Content -Encoding UTF8` 计物理行，`rg -c` 按字面调用拼写计匹配行，表内“文件/行”不计执行次数。另读样式、清单、包配置、锁、构建及宿主，不混入代码分母。

| 目录 | 可见文件 | 代码分母 / 物理行 | 指标及命中文件/行 |
| --- | ---: | ---: | --- |
| `apps/web-chat` | 73 | 57 / 14,590 | `fetch(` 1/3，`JSON.parse(` 2/3，`AbortController(` 1/3，独立词 `any` 0/0，`dangerouslySetInnerHTML` 1/1。另 8 CSS |
| `apps/codex-runtime` | 15 | 8 / 1,444 | `.createReliablePipe(` 1/2，`.waitFor(` 3/5，`.destroyForcibly(` 3/5，`.linkToDeath(` 0/0。另 2 测试 kt |
| `apps/antigravity-runtime` | 16 | 10 / 1,813 | 同序 1/2、3/11、3/7、2/2。另 3 测试 kt、1 个 Java 假 CLI |
| `libraries/agent-runtime-contract` | 28 | 20 / 2,129 | 7 kt、13 aidl，`[Mm]axFrameBytes` 2/10，4 个 I 前缀接口含账号事件，另 9 个 Parcel 声明 |

**热点。** `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:631` 的 `useChatViewModel` 所在文件 2,627 行，接下来是 `apps/web-chat/src/ui/features/chat/components/ChatHistorySelector.tsx:799` 的 `ChatHistorySelector` 1,733 行和 `apps/web-chat/src/ui/features/chat/components/style/input/agent/AgentChatInputSection.tsx:661` 的 `AgentChatInputSection` 1,176 行。`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:16` 与 `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexRuntimeService.kt:21` 各 271 行。`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:33` 650 行，`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/NativeCli.kt:66` 322 行。契约长文件 `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt:19,257` 574 行、`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:22,172` 554 行含实际操作引擎，不能依文件名判断可删。体积另以 V43-06 的成品为准。

**静态防线。** `apps/web-chat/tsconfig.json:6–19` 启用 strict、isolatedModules、noEmit，skipLibCheck 开启且 include 仅 src。`apps/web-chat/package.json:6–19` 把 typecheck 和 Vite build 分开，有 5 个生产直接依赖。`.github/workflows/pr-check.yml:290–296` 与 `.github/workflows/android-build.yml:248–249` 有独立类型检查和构建步骤。严格编译不能替 HTTP 返回值提供运行时证明。

## 3. 制度性与根因诊断

`CONTEXT.md:61` 及 `docs/doc-src/contracts/ai_execution.md:219–224` 要求由本次受理回执确认结果，异步成功与失败均绑定代际。`docs/doc-src/contracts/unified_accounts_and_engines.md:73–75,84,89–91,98–108,112–115` 划清宿主历史、账号、配套会话和 IPC 兼容。主要偏差是若干相邻阶段复用了一个判定条件，例如把“当前可见”用于决定是否结算，把“已发出销毁”用于决定能否继续准入。

| 路径 | 谁持有事实 | 重试、断开与取消的现行规则 |
| --- | --- | --- |
| WebChat | ChatTurnAdmissionCoordinator 的 receipt 持有回合，WebChatHttpBridge 绑定 turnId，ChatViewModel 持有草稿及显示状态 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1320–1354,1375–1389,1467–1479,1574–1586` 先受理再 start，终态读本轮回执，断流只取消未传终态且有绑定 ID 的回合。`apps/web-chat/src/ui/features/chat/util/chatApi.ts:452–469,587–631` 是单次 POST 的 fetch 流，无 EventSource 自动重连。`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1492–1509,1921–1930` 仅在满足条件时读历史合并，停止递增代际并 abort。读历史不能证明某条提交被拒或可重发 |
| Codex | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/CodexManagedConnectionOwner.kt:257–272` 管登录取消，`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:205–251` 持单会话门、relay 与额度租约，ProcessSupervisor 持配套进程 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1669–1695,1760–1786,1866–1894` 同 turn 只读核对、审批或宿主工具在途暂停，按 turnId 中断或延后发中断，用户停止和撤权走 stop，其他 close。无自动重发 turn/start。`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexRuntimeService.kt:40–46` 在解绑和销毁按 epoch 清理 |
| Antigravity | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/AntigravityAccountOwner.kt:164–189,519–523` 管账号与额度请求，`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityCoordinator.kt:22–43` 持排他租约，仅额度可与会话并存 | `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt:129–181` 校验绑定、资金、线程、权限、工具及工作区，暖连接空闲 180 秒按对象回收。`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpEngineAdapter.kt:254,383–395,477–483,827–840,889` 恢复沿原线程，已派发断连保留不确定，取消宽限 8 秒，不能自动重发。`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityService.kt:85–101,116–131` 账户操作按回调 Binder 取消并随完成清租约 |

**身份与版本分层。** 两个主契约均为 1.2，见 `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/RuntimeParcels.kt:8–17`、`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravitySessionParcels.kt:12–16`。`libraries/agent-runtime-contract/src/main/aidl/com/kiyori/engine/ipc/IAgentRuntime.aidl:10–25` 与 `libraries/agent-runtime-contract/src/main/aidl/com/kiyori/engine/ipc/IAntigravitySession.aidl:11–30` 保留原方法顺序，后接沙箱存储和文件方法。不能用 APK 的 0.1.0 推导协议。Codex 的 `ClientHello.requestNonce` 在 `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/RuntimeParcels.kt:24–45,61–72` 只属请求，返回布局无回显，不臆加字段。`apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:124–130,293–298` 核签名、主版、runtimeId、CLI 和 schema，`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexRuntimeService.kt:51–64,231–247` 复核调用身份。Antigravity 账号与会话服务分立，`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:70–120` 核签名并回显 nonce，`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:116–126,197–203,352–358,456` 分别核主版、按能力使用额度、沙箱和图片接口。保留旧版仅账号可用语义。实际新旧双向互通待 V43-07。

**凭据边界。** `apps/codex-runtime/src/main/AndroidManifest.xml:7–9,17,34`、`apps/antigravity-runtime/src/main/AndroidManifest.xml:4–5,10,17–23` 均以签名权限和禁备份控制。`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/RuntimePolicy.kt:189–196,243–251` 分开 managed 与历史套餐目录，前者要求令牌为空，后者经一次性管道进入指定子进程环境。`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:98–103,205–219` 清空继承环境并限制认证数据 16 KiB。`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/NativeCli.kt:90–118` 保留 7 项 Android 系统环境，配置私有 HOME、代理和经校验的 Bash 路径，`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:351–360` 指向免备份官方目录。现有隔离应原样保留。F43-12 关注身份元数据的读写一致性，不推断已有凭据外泄。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F43-01 | P1 | `apps/web-chat/src/ui/features/chat/util/chatApi.ts:452–465,589`、`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1449–1479` | POST 已发、首帧前普通网络异常可显示“未发送”，用户可能误重发 | 传输异常代替受理回执 | 中 | 需兼容设计 |
| F43-02 | P1 | `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1352–1364,1398–1436,2078–2117` | 切走后原会话拒绝帧可能丢失，队列停在 submitting | 显示筛选早于业务结算 | 中 | 否 |
| F43-03 | P1 | `apps/web-chat/src/ui/features/chat/util/chatApi.ts:61–85,427–438`、`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1671–1696,1854–1866,1901–1917` | 缺 ID 的上传回包可能进入 ready，随正文受理被清掉 | 类型断言取代有效性证明 | 中 | 否 |
| F43-04 | P1 | `apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx:354–361,387–388` | HTML 卡片直接交给原生 HTML 解析，脱离其他消息的文本编码约束 | 展示上下文缺少独立净化 | 中 | 需兼容设计 |
| F43-05 | P2 | `apps/web-chat/index.html:5`、`apps/web-chat/src/ui/features/chat/util/styles/chat-foundation.css:125–135` | 键盘仅收缩可见视口时，底栏和弹层存在遮挡风险 | 布局高度与可见范围分离 | 中 | 否 |
| F43-06 | P2 | `apps/web-chat/vite.config.ts:5–19`、`apps/web-chat/scripts/sync-to-android-assets.mjs:7–19` | 产物分组后全量同步，现行步骤缺首屏及 APK 增量预算 | 构建成功与交付体积混用 | 低 | 否 |
| F43-07 | P2 | `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:227–235`、`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:418–456` | 通道回包未完整比对申请 ID、epoch 后再交付 | 握手与通道关联缺少共用断言 | 中 | 需兼容设计 |
| F43-08 | P1 | `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:153–203`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:596–615` | 进程退出未确认时可能已经释放准入或启动 GC | 撤销请求与资源终态混用 | 高 | 需兼容设计 |
| F43-09 | P1 | `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:209–248`、`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:380–462,502–506` | 同步打开不受前段绑定时限约束，取消后迟到资源归属不完整 | 缺少分阶段截止与移交仲裁 | 高 | 需兼容设计 |
| F43-10 | P2 | `apps/codex-runtime/build.gradle.kts:52–57,108–116`、`apps/antigravity-runtime/build.gradle.kts:22–28,111–119` | 协议常量重复，成品校验对 CLI、辅助程序与 Bash 覆盖不齐 | 锁、接线、APK 缺少统一对账 | 中 | 需兼容设计 |
| F43-11 | P2 | `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/StdioPump.kt:63–69,94–103`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityStdioPump.kt:62–71,90–99` | stderr 整行读取后才截断，空行也不消耗环形字节预算 | 限额施加过晚且缺条数维度 | 低 | 否 |
| F43-12 | P1 | `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt:28–56,96–111`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:304–325` | 身份读错被视作首次初始化，多实例锁与租约外读取不能保证同一代际 | 凭据元数据缺进程内串行边界 | 高 | 需兼容设计 |

### 4.1 前端回执、上传和渲染

**F43-01。** `apps/web-chat/src/ui/features/chat/util/chatApi.ts:42,106–127,500–515,580–596,612–631` 已有单帧 8 Mi 字符上限、严格 UTF-8、首个终态停读、释放 reader 与无终态 EOF 报错。但 fetch、reader.read、解析 JSON 抛出的普通异常并不都包装为 StreamInterruptedError。`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1437–1479` 仅对已见受理或该特定错误走 unknown，其余可落入 onRejected。`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1320–1328,1357–1381,1545–1564` 受理发生在 start 写出之前，通用 error 也可能晚于受理。客户端看不到 start 不能证明未受理。取消同理，`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:2108–2117` 将未结算 submitting 改回 queued 只适合确定未派发时。保留明确拒绝和附件过期响应。断开只允许查历史，不自动提交、不按最新气泡推定结果。

**F43-02。** `apps/web-chat/src/ui/features/chat/components/ChatHistorySelector.tsx:688–695,1052` 的行点击经 `apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx:216,224` 进入 `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1647–1661`。切换推进分页代际，原发送可继续。start 先调 onAccepted，错误却在 selectedChatId 不同的提前返回之后处理。若原会话收到受理前 error，解析器已置终态，外层 explicitServerError 仍为空，返回 accepted，原队列漏掉 onRejected 或 onUnknown。反方向，`apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx:346–348` 展示全局通知未核 chatId。`apps/web-chat/src/ui/features/chat/util/chatTypes.ts:336–342` 声明的 chat_id 未在回调比对，`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:391–405,438–459` 丢失占位时还会追加。应把发送结算与当前窗口投影分离，覆盖 A→B→A、同会话换历史窗口、旧令牌和迟到错误。

**F43-03。** `apps/web-chat/src/ui/features/chat/util/chatTypes.ts:226–236` 的 attachment_id 在 TS 中必填。`parseJsonResponse<T>` 对空或非 JSON 成功体可返回断言后的空对象。上传路径未逐字段证明有效。若成功对象的文件名等字段正常但缺 ID，现有 map 仍可置 ready。发送校验只收集有 ID 的项，随后按原草稿全量 localId 删除。若另有正文便有受理后漏附件的可能。服务端已有 `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1272–1276` 的失效 ID 回报，不能检查根本未提交的 ID。

`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1663–1718,1756–1803` 的原桶归属、逐件成功、手动重试值得保留。`apps/web-chat/src/ui/features/chat/components/style/input/classic/ClassicChatInputSection.tsx:164–191` 与 `apps/web-chat/src/ui/features/chat/components/style/input/agent/AgentChatInputSection.tsx:869–896` 在上传中可移除。移除只过滤条目，批循环仍按旧数组发请求，重试也未共用批末忙碌结算。`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:685,1005` 的 uploadGenRef 仅声明与递增。`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1294–1301,1915–1917` 新建聊天已搬迁桶，过期标记仍写 originChatId。需要按搬迁后的真实桶和本次已提交集合收尾。

**F43-04。** `apps/android/src/main/java/com/kiyori/platform/util/StructuredAssistantContentParser.kt:22–38,56–66` 委托原生拆分，`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2020–2024,2260–2308` 将结构化内容投影为块。`apps/web-chat/src/ui/features/chat/components/style/cursor/AiMessageComposable.tsx:28–29` 与 `apps/web-chat/src/ui/features/chat/components/style/bubble/BubbleAiMessageComposable.tsx:97–98,149–150` 共用 CustomXmlRenderer。对已闭合且识别为 html 的块，代码直接交给 dangerouslySetInnerHTML。`apps/web-chat/src/ui/features/chat/components/part/MarkdownRenderer.tsx:112,147–149` 的 ReactMarkdown、GFM 和外链 noreferrer 属于另一条路径。`apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatResponseSanitizer.kt:20–35,41–50` 处理工具状态过滤，`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2830–2844` 约束独立资源响应。两者都无法证明消息 DOM 已获安全净化。仅记录 XSS 防护工程缺口，未判定原生分类实际覆盖或执行结果。

**F43-05、06。** `apps/web-chat/src/ui/features/chat/util/styles/chat-foundation.css:69,233` 与 `apps/web-chat/src/ui/features/chat/util/styles/chat-composer.css:13,501,611,656` 已有上下安全区、固定弹层和动态高度，未见 src 消费 visualViewport 或左右安全区量值。100dvh 不能保证随所有 IME 模式变化。`apps/web-chat/src/main.tsx:1–3` 静态加载首屏与样式，`apps/web-chat/src/ui/features/chat/components/part/GlassSurface.tsx:3`、`apps/web-chat/src/ui/features/chat/components/part/MarkdownRenderer.tsx:2` 静态引入两个供应商模块，src 未见动态 import 调用。Vite 的三组 chunk 不能证明延迟加载或缩小首屏。`package.json:20` 将 build 和同步串联，`.gitignore:41–42` 及 `docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:135–137` 明确两目录是生成物。本基线不报成品字节、压缩率或可节省量。

### 4.2 配套进程、协议与完整性

**F43-07。** `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:205,300,466,579,825,926` 与 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/ManagedCodexLogin.kt:339` 共七处 openChannel 调用，主回合 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:222–235` 检查 accepted 和 FD，继续沿用本地 sessionId 与 hello.hostEpoch。Antigravity 在 `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:399–425,432–456` 校验 nonce、账号和授权，随后把本地 channelId 与返回 epoch 组合。服务当前正常按请求构造回包（`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:140–149`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:405–413`），故归为兼容性防退化。必须先区分 rejected，保留 HOST_EPOCH_MISMATCH 等真实拒绝原因。

**F43-08。** Codex 在 closeSession、closeAllForEpoch 和 clearIfMatches 下先清 activeSession，后关 relay、泵、进程。普通关闭等待 3 秒后强制销毁，强制分支无最终 wait。`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:33–39,87–97` 依赖同一活动字段做分区保护和新准入。`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/StdioPump.kt:75–88` 已做单次信号和 2 秒加 1 秒等待，但与外层 terminate 仍可能重复处理。另 `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:105–120` 首对管道在第二对创建失败时不在启动异常的关闭范围内。对照 `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:337–365` 已处理第二对失败。Antigravity 有死亡监听、解绑和租约，`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:48–50,391–399,546–554,596–615` 最后 1,500 ms 等待的布尔结果未使用，异常也可继续 release 与 GC。`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/NativeCli.kt:143–153` 的短命命令已检查最终退出，可复用判断。仅证明可能存在清理空窗，未观察到存活孤儿，也不能以直接子进程退出证明伴随进程均退出。

**F43-09。** Codex `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:459,478–505,604–606` 的两次默认 20 秒覆盖绑定和 hello，`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexStartup.kt:18–21,52–58` 的 5 秒和 8 秒覆盖自检。openChannel 先同步 binder.open，返回后才等写线程 1,500 ms。认证 input.read 有字节上限但没有同等时间上限。Antigravity `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:466–506` 的 15 秒仅包围连接等待，后续同步 hello/openTurn 在 IO 上执行。`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:477–487` 连接已完成后失联不再通过此 deferred 发布。运行态另有管道 EOF。`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt:129–149` 在 runtimeLock 内等打开。超时协程不能让已执行的同步 Binder 调用自动停止。需明确 Open 返回通道和调用方取消谁赢得所有权，迟到 FD 与 relay 必须有清理者，超时不得重开或推断远端未执行。

**F43-10。** `config/agent-runtimes/codex.lock.json:10–13,55–68`、`tools/android/prepare_codex_runtime.py:47–57,79–82` 校验归档、上游及 Android 目标。`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifyCodexRuntimeInputsTask.kt:39–57,61–80` 对 CLI 与 code host 文件名集合及 SHA-256 强校验并写 stamp，协议摘要只查格式。当前 0.178.0 与 v2 摘要在锁、构建和宿主相符，未来需防漂移。`config/agent-runtimes/antigravity.lock.json:2–5` 锁 1.6.3 与归档、二进制摘要，`tools/android/prepare_antigravity_runtime.py:19–21,37–51,64–74` 支持核成品内唯一 CLI。`apps/antigravity-runtime/build.gradle.kts:22–28,91–99,111–119` 的 Bash 来源为固定终端引用，merge 依赖 CLI 输入校验及 Bash 同步。`.github/workflows/pr-check.yml:539–549` 有意不下载或分发 Google 程序。保留此限制，仅在授权私有打包环境补成品对账。无结论称输入缺失或现有包已异常。

**F43-11。** 两泵均先 readLine 再脱敏、截 512 字符和核算 UTF-8 字节。64 KiB 上限仅作用于保存后的内容，长行在入环前已物化，空串计费为零。需要在读取时限制保留长度并持续排空，不能把截断前后原文写日志。未确认有日志泄露或内存峰值。

**F43-12。** `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityService.kt:45–50` 和 `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:53–54,93` 指向同一文件且分别构造 store，锁是实例字段。read 将文件不存在、读取异常和结构不合规统一转成空结果，随即持久化新 ID 和 epoch 0。即便 `persistLocked` 已 fsync 和原子移动，也无法恢复被误替换的有效旧身份。`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/Probe.kt:41–53` 有显式退出路径，`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt:59–85` 按授权变化推进代际。`openTurn` 却在取得租约之前读身份，而 `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:253–261` 的额度路径先取租约再复核。若任务切换期间账号操作已完成，旧读取无法代表新准入时刻。`apps/android/src/main/java/com/kiyori/integration/ai/accounts/AntigravityAccountOwner.kt:279–296` 锁定释放暖连接后另行绑定，不能替代配套端自己的不变量。仅判为代际一致性风险，无跨账号使用实测。

## 5. 分阶段打磨与重构方案

以下是后续 PR 文件白名单，未实施。标“拟建”的路径当前不作为源码证据。跨 PR 仅消费接口，公用文件集中在一单内。与同轮其他专题涉及同路径时排队串行，先复核已合入差异。

### 5.1 Phase 1（低风险快赢）

- **43-A，F43-04。** 独占 `apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx`、拟建 `apps/web-chat/src/ui/features/chat/components/part/SafeHtmlCard.tsx`。实现 `renderSafeCard(content: string)`，仅把核准的被动排版元素转 React 节点，文本走 React 编码，独立校验链接与资源来源，拒绝未授权属性、活动内容和不明协议并明确标识原因。保留原消息、纯文本和 Markdown 语义，不修改原生解析。收益是两种样式共用同一展示约束。
- **43-B，F43-11。** 独占 `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/StdioPump.kt`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityStdioPump.kt`，拟建 `apps/codex-runtime/src/test/java/com/kiyori/codexruntime/StdioPumpBudgetTest.kt`、`apps/antigravity-runtime/src/test/java/com/kiyori/antigravityruntime/AntigravityStdioPumpBudgetTest.kt`。两泵保持原 onStopped 入口，固定块读取、边界内脱敏，超长行排空后仅记截断类别，限制条数与总字节，不导出原始行。同步将泵的等待结果交给现有回调，明确由 43-E/F 决定销毁和释放。先保留原有销毁保护，等 E/F 接管后在本单最终合并时统一移交。
- **43-C，F43-06。** 独占 `apps/web-chat/vite.config.ts`、`apps/web-chat/scripts/sync-to-android-assets.mjs`、拟建 `apps/web-chat/scripts/check-delivery.mjs`。构建时在 dist 外记录入口静态依赖闭包，按路径、哈希核对同步清单，报告首屏、完整 dist 和 APK 条目三个口径。先采同工具链基线再审预算，避免无证据拆包。

### 5.2 Phase 2（核心治本）

- **43-D，F43-01/02/03。** 独占 `apps/web-chat/src/ui/features/chat/util/chatApi.ts`、`apps/web-chat/src/ui/features/chat/util/chatTypes.ts`、`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts`、`apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx`，拟建 `apps/web-chat/scripts/check-turn.mjs` 和 `apps/web-chat/src/ui/features/chat/util/turnState.ts`。入口 `decodeEvent(raw, expectedChatId)` 校验五类帧及必填字段，`decodeUpload(raw)` 校验非空 ID、名称、MIME、有限非负大小与可选到期时间。边界外沿用确定类型。`settleSend(context, event)` 按令牌代际、sendGen、创建后真实 chatId、queueId 先结算，窗口代际与可见会话只控制绘制。将受理证据与生成终态分离，未证实拒绝的已派发请求进入 unknown。错误横幅按会话筛选。`finishUpload(localId, attempt, result)` 按原桶当前映射确认，重试与首传共用 finally，移除时取消在途且跳过待发。提交集合按有效 ID 冻结，原子核对件数，拒绝、过期和未知均保留可核对信息，不自动重传。
- **43-E，F43-08 的 Codex 半边。** 独占 `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt`、`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexRuntimeService.kt`、拟建 `apps/codex-runtime/src/test/java/com/kiyori/codexruntime/ProcessSupervisorTest.kt`。第一对管道创建即注册逆序关闭，`finishSession(session, cause)` 在锁内标 Closing，锁外关流、等待、升级销毁并确认退出，按对象和 epoch 比对后清槽。未确认时阻止同分区新会话与 GC，向原诊断层返回可识别失败，跟踪原进程退出后再释放，严禁按名称清杀。
- **43-F，F43-08 的 Antigravity 半边及 F43-12。** 独占 `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityService.kt`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityCoordinator.kt`、拟建 `apps/antigravity-runtime/src/test/java/com/kiyori/antigravityruntime/LeaseIdentityTest.kt`。协调器复用唯一 store，`readExistingOrInitialize()` 只对确认首次不存在的文件初始化，读取失败保留原件并显式失败。`acquireVerifiedTurn(spec)` 先持租约后查身份，失败释放原租约。`finishTurn(turn, cause)` 验证进程退出再 release 和 GC，含启动阶段死亡、异常、重复回调。额度并行策略不变。
- **43-G，F43-07/09。** 独占 `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt`、`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt`、拟建 `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeOpenGuard.kt`、`apps/android/src/test/java/com/kiyori/platform/engines/RuntimeOpenGuardTest.kt`。`validateAcceptedChannel(expectedId, expectedEpoch, reply)` 在移交前验证 ID、epoch 和双 FD，失败关回包并仅用本次请求身份结束租约。同步 Binder 放有限工作线程，`awaitOpen(deadline, onLateResult)` 在取消、失联、到期和交付间单次仲裁。取消先关本地认证写端，停止等待并保留迟到清理者，工作线程仍占用时限制后继开通，拒绝排队膨胀。不得声称协程截止可终止远端事务。沿用已有服务拒绝码、解绑和手动核对路径。

### 5.3 Phase 3（长尾清债）

- **43-H，F43-05。** 独占 `apps/web-chat/index.html`、`apps/web-chat/src/ui/features/chat/screens/AIChatScreen.tsx`、`apps/web-chat/src/ui/features/chat/util/styles/chat-foundation.css`、`apps/web-chat/src/ui/features/chat/util/styles/chat-composer.css`、`apps/web-chat/src/ui/features/chat/util/styles/chat-history.css`。统一根节点可见高度、顶部偏移和左右 inset，由挂载生命周期监听与释放 visualViewport，处理旋转、分屏、缩放和 IME 收起。限制弹层高度，避免安全区重复抵扣。不支持该接口的浏览器保持现有 CSS 契约并单验。
- **43-I，F43-10。** 独占 `apps/codex-runtime/build.gradle.kts`、`apps/antigravity-runtime/build.gradle.kts`、`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifyCodexRuntimeInputsTask.kt`、拟建 `tools/android/check_companion_delivery.py`。构建从锁取版本与摘要、比对宿主握手预期。成品按 ABI 和唯一条目重算两 Codex 程序、Antigravity CLI 与 Bash 摘要，Bash 基准来自受审 gitlink 对应输入的授权清单。缺证明时报告未验证，不修改子模块。保留 Google 程序仅授权本地校验。

## 6. 兼容性、风险与红线核对表

| 核对项 | 受保护白名单与回滚条件 |
| --- | --- |
| 产品和进程 | 原生 Kotlin/Compose 与现有 Rust/JNI，版本 0.1.0 / 1，自有库 0.1.0。保留 com.kiyori、两配套 UID 与 clone 配对、com.ai.assistance.operit、com.ai.assistance.operit.terminal。`:reader` 不反依赖 `:app`，`:nightmare` 原 MainActivity、HarnessViewModel、执行器、命名空间不动，`:webtoapp:shell` 独立。任一身份偏差停止发包，回退同签名同渠道已核包 |
| 协议和事实 owner | `apps/android/src/compatibility/`、JNI、AIDL 顺序、Parcelable 布局、native 名称、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` 不动。保留宿主历史、授权、Room 和配套私有会话分工。互通失败撤回对应 PR，不放宽签名检查或静默重投 |
| 数据与凭据 | 数据库、持久化格式、ObjectBox 版本及 UID 备份不变。不迁移官方 HOME、身份文件、分区、旧登录或授权代际。身份读取、回收异常时保持失败可见，先确认旧进程已退出再撤实现，不删除或覆盖用户原件 |
| 离线与第三方 | 保留 `libraries/terminal` 父仓 gitlink、`apps/android/libs/office-runtime-arm64`、`local.properties`、`work/`、Office、Ubuntu、FFmpeg、ONNX、Mihomo 和两配套程序。不因构建输入未入库提清理，不联网替换。完整性失败隔离候选产物，恢复整套已核锁、工具与同源输入 |
| Web 与文档 | 原消息、附件、队列和历史外观兼容。产物清单或布局回归则整套回退同一批 Web 资产，编码边界未过验收不发布。保留 `docs/TODO/history/`、许可证和根 README 双语原件，若另案改 README 先补目标读者、变更理由、权威来源、排版验证、双语核对 |

## 7. 防退化制度与自动化守卫设计

1. **前端契约。** 43-D 用离线假 fetch 和内存草稿按每个 UTF-8/CRLF 分界切块，排列 start 前后异常、错误帧、终态后多帧、切换窗口、取消后迟到及附件重试。断言每个发送至多一次受理、一次终结、一个 POST，未知不变拒绝，旧窗口零写入。43-A 对 JSX 属性及原生 HTML 写入做 AST 检查，新增未审原生内容入口阻断，渲染样本只使用普通排版和无行为文本。
2. **进程契约。** E/F 在假 Process、假管道和受控调度器上计数，第二对管道失败、EOF、死亡回调、显式停止、退出确认超时交错，每个描述符有唯一关闭责任，退出前不得 GC，重复回调不能释放新租约。身份文件用合成数据，损坏、读错均不得改写原字节。账号切换后旧代际不能进入会话。
3. **互通守卫。** G 对已有 AIDL 方法顺序和 Parcel 读写顺序维护只读基准，旧端缺能力不得调用对应方法。用假 Binder 验证迟到打开未进入正常读写、解绑一次、未重复发起。各主次版本用实际签名配对另验。静态布局比对不能代替设备互通。
4. **成品守卫。** C/I 分别写机器可读清单，区分首屏资源、完整资源、压缩条目和运行时二进制，不把三种体积相加。锁、ABI、条目个数和成品摘要不符阻断交付。Web 超已审预算需说明并复测。公共 CI 保持仅许可范围，禁止附带 Google 二进制、用户目录、认证材料和原始 stderr。

## 8. 后续实测与 `verification_pending` 清单

以下 12 项均未执行。命令供授权开发环境串行使用。拟建脚本及测试须先随相应 PR 落地，依赖、许可输入与合成样本预置。设备仅用隔离测试环境与假服务。不操作真实账号或重放生产请求。`$apk`、`$codexApk`、`$agyApk` 为同批本地成品路径。

| 编号 | 状态 | 对应 | 建议命令与验证方式 | 验收判据 |
| --- | --- | --- | --- | --- |
| V43-01 | verification_pending | F43-01 | `node apps/web-chat/scripts/check-turn.mjs --case interruption` | 首帧前断连、截断、取消、首帧后错误分型正确，未知不宣称未发，单次 POST，读历史不触发重提 |
| V43-02 | verification_pending | F43-02 | `node apps/web-chat/scripts/check-turn.mjs --case ownership` | 换会话、窗口、令牌后，旧事件不改新视图，原队列无卡住项，错 chat_id 拒收 |
| V43-03 | verification_pending | F43-03 | `npm --prefix apps/web-chat run typecheck`，`node apps/web-chat/scripts/check-turn.mjs --case upload` | 缺 ID 不进 ready，混合批、重试、移除、迁移和过期逐件闭合，受理清理数等于实交数 |
| V43-04 | verification_pending | F43-04 | `npm --prefix apps/web-chat run build` 后 `npm --prefix apps/web-chat run preview -- --host 127.0.0.1`，离线夹具对比两种外观 | 普通文本及 Markdown 保真，结构块仅生成准许节点和属性，拒绝有提示，原文未改 |
| V43-05 | verification_pending | F43-05 | `npm --prefix apps/web-chat run preview -- --host 127.0.0.1`，经本机测试映射验证 Android Chrome、WebView 及受支持移动浏览器 | 窄屏、横竖屏、分屏、缩放、两种输入栏、全屏输入和弹层均可操作，键盘收起不留空隙，监听随卸载清零 |
| V43-06 | verification_pending | F43-06 | `npm run build:webchat`，`./gradlew.bat :app:assembleDebug`，`node apps/web-chat/scripts/check-delivery.mjs --apk "$apk"` | 同工具链基线与候选逐路径对账，列出首屏 JS/CSS 原值和 gzip、完整 dist、APK web-chat 条目压缩前后字节，无遗漏和未审增量 |
| V43-07 | verification_pending | F43-07 | `./gradlew.bat :app:testDebugUnitTest --tests "*RuntimeOpenGuardTest"`，另在隔离设备验证已授权新旧配对 | 主版不合拒绝，旧次版按能力工作，错 ID 或 epoch 不交付，原拒绝码保留 |
| V43-08 | verification_pending | F43-08 | `./gradlew.bat :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest`，隔离设备重复开启、停止、解绑后以 `adb shell ps -A -o PID,PPID,NAME` 核对测试进程 | 第二管道失败不留 FD，正常退出与强制退出有确认，无遗留子进程及伴随进程，无法确认时不释放保护 |
| V43-09 | verification_pending | F43-09 | `./gradlew.bat :app:testDebugUnitTest --tests "*RuntimeOpenGuardTest*late*"`，拟建 late 系列假 Binder 用例 | 阶段超时、迟到成功、取消、已连接后失联均一次清理，工作队列有界且不重发 |
| V43-10 | verification_pending | F43-10 | `./gradlew.bat :codex-runtime:verifyCodexRuntimeInputs :antigravity-runtime:verifyAntigravityInput`，私有环境 `.venv/Scripts/python.exe -B tools/android/check_companion_delivery.py --codex "$codexApk" --antigravity "$agyApk"` | Debug 与 clone 分别记录四个程序的唯一 ABI 条目及摘要，锁与握手常量一致，未授权二进制不进入公共 CI |
| V43-11 | verification_pending | F43-11 | `./gradlew.bat :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest`，两模块补入泵的合成长行、空行和多字节跨块样本 | 读取缓存有界、条数受限、入环总量不超 64 KiB，持续排空且不留原文 |
| V43-12 | verification_pending | F43-12 | `./gradlew.bat :antigravity-runtime:testDebugUnitTest --tests "*LeaseIdentityTest"` | 首建一次，非首次读错原件不变，登录或退出跨代旧回合拒绝，额度并行不回收会话，凭据不进入宿主或测试记录 |

### 可核验源码摘录

#### F43-01 · WebChatHttpBridge 的 ChatTurnSubmissionResult.Accepted

`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1320-1323`

```kotlin
                    is com.kiyori.platform.services.core.ChatTurnSubmissionResult.Accepted -> {
                        turnAccepted.set(true)
                        boundTurnId.set(submission.receipt.turnId)
                        if (clientDisconnected.get() || !currentCoroutineContext().isActive) {
```

服务端在第 1375–1381 行发送起始帧之前已能取得受理回执。客户端尚未收到首帧时仍需区分明确拒绝与结果未知。

#### F43-01 · useChatViewModel 的 onUnknown

`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1451-1453`

```typescript
        if (sendError instanceof StreamInterruptedError || serverAccepted) {
          unknownOutcomeError = messageText;
          options?.onUnknown?.(messageText);
```

这条待确认分支依赖异常类型或本地受理标志。核对第 1472–1476 行的拒绝提示时，应覆盖已派发但没有回执的普通传输异常，禁止自动重提。

#### F43-02 · onEvent 的 selectedChatIdRef

`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1362-1364`

```typescript
            if (selectedChatIdRef.current !== boundTargetChatId) {
              return;
            }
```

窗口切换会在第 1398 行处理错误前返回。让原会话先结算，当前窗口仍只接收属于自己的投影。

#### F43-03 · useChatViewModel 的 uploads

`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1688-1692`

```typescript
                  status: 'ready',
                  fileName: dedupedName,
                  mimeType: result.mime_type,
                  fileSize: result.file_size,
                  attachmentId: result.attachment_id,
```

此处将上传响应映射为就绪项。应在该转换前证明附件标识有效，服务端只能核查实际交付的标识。

#### F43-03 · checkedUploads 的 ready 过滤

`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1855-1858`

```typescript
    for (const item of checkedUploads) {
      if (item.status === 'ready' && item.attachmentId) {
        ready.push({
          attachment_id: item.attachmentId,
```

发送时另要求标识存在。混合草稿中仅允许清理本轮确已提交且已受理的项目。

#### F43-04 · WebChatHttpBridge 的 buildContentBlocks

`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2020-2025`

```kotlin
            contentBlocks =
                if (normalizedSender == "user") {
                    null
                } else {
                    buildContentBlocks(content, structuredRenderPreferences)
                },
```

服务端区分发送方并构造结构块。这段投影不能替代消费端对展示内容的限制。

#### F43-04 · renderXmlBlock 的 html 分支

`apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx:387-389`

```tsx
  if (tagName === 'html') {
    return <div className="structured-html-card" dangerouslySetInnerHTML={{ __html: block.content ?? '' }} />;
  }
```

该分支独立于 Markdown 展示。验收时只允许经审定的节点和属性进入卡片，保留原消息，不据此推断实际执行结果。

#### F43-05 · .ai-chat-screen 的 min-height

`apps/web-chat/src/ui/features/chat/util/styles/chat-foundation.css:128-131`

```css
  height: 100dvh;
  min-height: 100vh;
  min-height: 100dvh;
  overflow: hidden;
```

根层使用动态视口单位并裁剪溢出。键盘和分屏下需按实际可见区域检查输入与关闭动作，静态样式不能证明遮挡。

#### F43-06 · distDir 到 assetDir 的同步

`apps/web-chat/scripts/sync-to-android-assets.mjs:18-20`

```javascript
for (const entry of readdirSync(distDir)) {
  cpSync(resolve(distDir, entry), resolve(assetDir, entry), { recursive: true, force: true });
}
```

同步遍历输出目录的全部条目。首屏依赖、完整目录与 APK 条目应分别核量，分组数量不能代替字节差。

#### F43-07 · ProcessSupervisor 的 RuntimeChannel

`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:140-143`

```kotlin
            return RuntimeChannel(
                sessionId = spec.sessionId,
                hostEpoch = hostEpoch,
                accepted = true,
```

正常服务端成功回包包含申请会话与宿主代际。此处是正常路径的反证，宿主仍需在交付前比对同一次请求。

#### F43-07 · CodexEngineAdapter 的 channel.accepted

`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:222-223`

```kotlin
            if (!channel.accepted || channel.protocolReadFd == null || channel.protocolWriteFd == null) {
                channel.close()
```

主回合检查受理和两端资源。验收时保留原拒绝原因，仅对成功回包补齐关联断言。

#### F43-07 · RuntimeConnector 的 openChannel 返回

`apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:231-235`

```kotlin
                if (pipeWriteFailed.get()) {
                    runCatching { opened.close() }
                    throw IllegalStateException("AUTH_PIPE_WRITE_FAILED")
                }
                return opened
```

第 229 行取得通道，写入失败时关闭并报错，其余路径直接交还回包。应保留服务端明确拒绝的原始原因，仅对受理回包在交付前核对本次会话 ID 与宿主代际。

#### F43-07 · AntigravityRuntimeConnector 的 LiveAntigravityChannel

`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:446-449`

```kotlin
            kotlin.Result.success(
                LiveAntigravityChannel(
                    channelId = channelId,
                    hostEpoch = channel.hostEpoch,
```

第 432–438 行已分流拒绝和资源不全的回包。成功分支将本地通道 ID 与返回代际组装在一起，交付前应确认两者均与同一次申请一致，原拒绝和清理路径保持不变。

#### F43-08 · ProcessSupervisor.closeAllForEpoch

`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:169-172`

```kotlin
            activeSession = null
            current
        }
        terminate(target, force = true)
```

活动槽先清空，随后才进入终止逻辑。释放准入须有退出确认，不能仅据槽为空认定清理完成。

#### F43-08 · terminateTurn 的等待与 release

`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:606-611`

```kotlin
                    turn.process.destroyForcibly()
                    turn.process.waitFor(1500, TimeUnit.MILLISECONDS)
                }
            }
        }
        AntigravityCoordinator.release(turn.lease)
```

这里未按最后一次等待的布尔值区分租约释放。需分别核对已退出与暂未确认，两种状态不应共用清理完成信号。

#### F43-09 · openChannel 的 writer.join

`apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:227-230`

```kotlin
            var opened: RuntimeChannel? = null
            try {
                opened = binder.open(spec, readEnd)
                writer.join(1500L)
```

等写线程的时限在同步打开返回之后才生效。独立核对打开阶段的截止、取消和迟到资源归属。

#### F43-09 · AntigravityRuntimeConnector 的 deferred.await

`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:502-505`

```kotlin
        val service = runCatching { withTimeout(15_000L) { deferred.await() } }.getOrNull()
        if (service == null) {
            binding.releaseSession()
        }
```

此时限约束等待连接。后续同步打开需独立验收，取消后不得重发或遗留无人接管的成功结果。

#### F43-10 · verifyCodexRuntimeInputs 的输入范围

`apps/codex-runtime/build.gradle.kts:108-111`

```kotlin
val verifyCodexRuntimeInputs = tasks.register<VerifyCodexRuntimeInputsTask>("verifyCodexRuntimeInputs") {
    lockFile.set(rootProject.layout.projectDirectory.file("config/agent-runtimes/codex.lock.json"))
    requireBundledBinary.set(true)
    bundledBinaryFiles.from(fileTree(rootProject.file("build/agent-runtimes/codex/arm64-v8a")) { include("**/*.so") })
```

锁与构建输入已有检查。仍需在授权环境对照最终成品条目，不能从输入任务推断成品完整性。

#### F43-10 · verifyBinary 与 stageShell

`apps/antigravity-runtime/build.gradle.kts:117-119`

```kotlin
tasks.matching { it.name in setOf("mergeDebugJniLibFolders", "mergeCloneJniLibFolders") }.configureEach {
    dependsOn(verifyBinary, stageShell)
}
```

两个变体把验证和暂存接到合并步骤。仅核父仓接线，保留终端固定引用和现有分发限制。

#### F43-11 · StdioPump 的 recordRedactedStderr 调用

`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/StdioPump.kt:64-67`

```kotlin
                process.errorStream.bufferedReader(Charsets.UTF_8).use { reader ->
                    while (true) {
                        val line = reader.readLine() ?: break
                        recordRedactedStderr(line)
```

整行读完才进入脱敏和限长。验收应同时约束读取阶段的保留量和环形缓冲的条数，继续排空且不记录原文。

#### F43-11 · AntigravityStdioPump 的 stderrBytes

`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityStdioPump.kt:93-98`

```kotlin
        val delta = redacted.toByteArray(Charsets.UTF_8).size
        while (stderrBytes + delta > AgentRuntimeContractVersion.MAX_STDERR_RING_BYTES && stderrRing.isNotEmpty()) {
            stderrBytes -= stderrRing.removeFirst().toByteArray(Charsets.UTF_8).size
        }
        stderrRing.addLast(redacted)
        stderrBytes += delta
```

空串增加条目但不会增加内容字节。保留现有字节上限，另核零长度记录的数量约束。

#### F43-12 · AntigravityIdentityStore.read

`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt:46-48`

```kotlin
        }.getOrNull()
        if (loaded != null) return@synchronized loaded
        val fresh = AntigravityIdentityState(
```

非空读值才直接返回，读取异常和首次缺失都可进入第 55 行的初始化写入。仅在确认首次创建时写入，读错保留原件，在同一租约内核对代际。
