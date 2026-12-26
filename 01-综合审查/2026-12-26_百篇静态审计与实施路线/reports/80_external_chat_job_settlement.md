---
id: "80"
wave: 13
title: "外部对话任务、排队与流式回执"
category: "扩展生态和工作台协作"
scope: ["apps/android/src/main/java/com/kiyori/integration/http/", "apps/android/src/main/java/com/kiyori/integration/externalchat/", "apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt", "apps/android/src/main/java/com/kiyori/platform/services/", "apps/android/src/main/java/com/kiyori/runtime/application/ActivityLifecycleIntegration.kt", "apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt", "apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/externalchat/ExternalChatModels.kt", "apps/android/src/test/java/com/kiyori/integration/http/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261211-enterprise", "20261218-full", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 2
verification_pending_items: 8
---

# 80 外部对话任务、排队与流式回执

[调用链](#2-现状量化画像与热点分布) · [发现](#4-发现清单findings) · [实施](#5-分阶段打磨与重构方案) · [源码](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

最值得先复核的是一次普通的状态查询。假如结果第一次落盘失败，查询恰在存储恢复后、后台补写前抵达，查询本身就会保存原答案。此后状态可以显示完成，后台却可能拿不到需投递的编号。只检查 JSON 和查询响应会把这条路径判为成功。

两库 main 以页首提交为准。已核两库 AGENTS、CONTEXT、总索引、46 的 G 表、48 的 R48-01 至 R48-10、50 文件表及 51–79 的第 5 章相关命中。依据 `CONTEXT.md:136-144`、`docs/doc-src/contracts/ai_execution.md:219-224`、`docs/doc-src/feature-protocol/external_http_chat.md:54-83,118-120,165-173,190-198,215-226`，仅追踪已授权请求在宿主内的登记、执行、投递、停止和关闭。只读静态检索，未接触用户记录、真实凭据或服务，未运行程序、脚本、测试、构建，未作网络和鉴权验证。

### 已有结论与本次增量

- `20261211-enterprise` 的 R2-06 至 R2-09、R3-05/06/08 记录了受理、历史淘汰、共享实例、补写和预算问题。当前已有先写再收、待提交内存和回调单飞。这里检查**已有补写的不同调用方、服务作用域退出和已失败回调重新入队**，不重复旧版没有保护的判断。
- `20261218-full` 的 EXT-01/02/03/06/07/08、BRIDGE-08/09 分别核对旧轮询、目标漂移、解绑、剩余时间和网页迟到回执。当下外部工具已取专属回执，网页已有断连标记。本篇 F80-04 沿独立的工具调用链追查等待者提前退出，F80-05 只核外部流已建立后的本地超时。施工图 B 的 ARCH005、V061 涉及请求体与动态资源，E 的外部接收器清单属于另一入口。A、C、D 无本题任务记录写点。
- F28-01/G213、F28-03/G215 归 W020，最终消息写入和核心按轮停止仍由其裁决。F28-02/G214/W029 处理引擎运行账本。F43-01/02、G334/335/W021 处理前端提交未知和切窗排队。下文均不重算。第 17 篇阻塞入口计数、第 23 篇维护租约计数及第 02 篇 T27 也不能替代这次跨协程核验。
- 已先核 F24-02/G186/W031。`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt` 仍归 W031，F62-06 的用户消息文件标签、F63-04 的角色激活继续并回原持有人。本文只给流式回执对照断言，不改此文件，不计附件、临时项、人设和前端缺陷。

## 2. 现状量化画像与热点分布

以 `git ls-files` 查指定 5 个生产文件，按 UTF-8 物理行合计 4,937 行，逐一检查相关声明和调用分支，不把无关行算作逐行覆盖。另用 `git grep -l -E 'ExternalChatAsyncJobStore|ExternalChatHttpServer|ExternalChatHttpAutoStarter|closeSseWriter|WebChatHttpBridge' HEAD` 的五个备选符号在 Android 四个源码集的 Kotlin 文件取并集。main 命中 6 文件，compatibility 1，test 4，androidTest 0。11/11 定位到定义、调用或测试引用，按方法另追执行器、工具和协调器。词面零命中不能排除间接覆盖。

| 生产文件与热点 | 行数 | 本题核对点 |
| --- | ---: | --- |
| `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:41-95,152-399,426-557,598-639` | 641 | 6 种任务状态、5 种回调状态。flushPendingCommitsLocked 有 5 个调用点，另有 3 处普通提交成功后清空全部待写记录 |
| `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:54-100,191-382,384-554,591-739,830-841` | 893 | 5 个 serviceScope.launch，分别启动扫描、执行、SSE、投递和补写。4 处调用 scheduleOutboxDelivery |
| `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpAutoStarter.kt:17-52` | 55 | 前台触发单次检查，已运行且同端口时跳过，不做任务轮询 |
| `apps/android/src/main/java/com/kiyori/integration/http/SseWriter.kt:16-22` | 22 | 共用关闭函数的两个生产调用方都在 finally 调用，吸收关闭期间的 IOException |
| `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1295-1355,1391-1421,1467-1588,3269-3273` | 3,326 | 对照受理、等流、终态、关闭。管理、上传、资源与展示逻辑排除 |

### 从任务编号到本轮终态

1. `apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/externalchat/ExternalChatModels.kt:88-123` 解析模式、冻结 requestId 并传给执行请求。服务端 213–225 行拒绝把 stream 与 async_callback 组合。两条路径可共用回合执行器，SSE 无 202 任务记录。
2. 存储的 160–218 行先尝试补写，再按 requestId 查重，检查活动数和回调预算，写入 accepted 和独立 deliveryId 后才更新内存。560–594 行写同目录临时文件并同步，原子移动不受支持时走现有替换分支。服务端 292–343 行重复请求不重跑，新增请求在 IO 协程中尝试 markRunning 再执行。标记失败仅记录警告，不能用 accepted 推断没有执行。202 说明任务登记，未承诺已取得聊天槽。
3. `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:47-74,77-139,156-177,186-204,233-288` 负责准备和幂等清理，显式聊天或新建返回 ID 进入参数。禁止自动创建且未指定目标时先冻结已查到的当前 ID。stopAfter 只参与所启动浮窗的清理。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1472-1488,1591-1602,1613-1696,1726-1749,1787-1839` 默认经 FLOATING 槽，检查目标并提交。缺省受理和等流各用 15 秒，响应默认 180 秒，显式预算按单调截止时间扣减。该预算从工具阶段起算。
4. `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:331-348,420-425` 委托提交，精确停止先核对非零 turnId。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:770-779,805-838,1480-1510` 在自己的作用域准备，独立 Deferred 交付结果。`apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:18-57,84-114,117-152` 在同一聊天槽仲裁 Accepted、Busy 和 Rejected，释放前后使用原回执。竞争失败方收到失败结果，不进入同聊天 FIFO。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1022-1033` 异步发起停止，调用返回不足以证明已停。
5. 执行结果与回调分别结算。服务端 604–664、708–738 行按下一时间等待，沿用原 deliveryId 和递增次数。成功、可重试、永久失败分开，408、429 和 5xx 进入重试判定。默认最多 6 次，前五次退避分别为 1、2、4、8、16 秒。交付状态写回仍可能失败，不承诺接收方恰好处理一次。状态查询读 365–381 行原记录，不重查当前聊天正文。
6. 外部 SSE 经专属 session 收集修订文本、终态和本轮快照，Completed 才写 done，Error 和其他状态写 error。写事件 830–841 行将缓冲送入管道。`apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:21-35,106-125` 的 cleanup 有一次性保护。Web 流另在 1311–1327 行等待迟到回执，1391–1421 行等流超时且无早期终态才请求停止，1468–1506 行区分终态等待 30 秒无果、Error 和 Idle。两端都不能靠本地 flush 或 EOF 证明客户端收到终态。

### 重启边界与现有测试

`apps/android/src/main/java/com/kiyori/runtime/application/ActivityLifecycleIntegration.kt:126-130` 触发 AutoStarter。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:760,850-894,912-924,1355-1379,1506-1524` 表明换监听时复用服务作用域，销毁服务才经 stopWakeMonitoring 取消该作用域。同进程新服务仍可拿到旧 store。只有新建且未加载的 store 从磁盘恢复时才将 accepted/running 转 interrupted，保留结果未知，排入回调。受保护记录不参加 24 小时、128 条的历史裁剪。进程终止前只在内存的待写结果不能推定可恢复。

| 命中的现有测试 | 正面证据与未证明项 |
| --- | --- |
| `apps/android/src/test/java/com/kiyori/integration/http/EnterpriseSecurityHardeningTest.kt:198-223` | 重新构造 store 可核重复和中断，未模拟进程不变、服务重建 |
| `apps/android/src/test/java/com/kiyori/integration/http/Round2AuditVerificationTest.kt:276-379,499-533` | 损坏、活动保护、单例、重投与回合竞争，未夹住取得租约到首次调度的间隔 |
| `apps/android/src/test/java/com/kiyori/integration/http/Round3AuditVerificationTest.kt:294-384,421-440` | 主动 flush 后核列表及重载，已有大结果后拒绝下一单，慢消费者取自己的快照。未观测查询先补写时是否真的调用投递 |
| `apps/android/src/test/java/com/kiyori/integration/http/SseWriterTest.kt:56-122,157-218` | 管道关闭、取消与正常刷新。模拟 writer 不能代替生产回执的超时分类 |

## 3. 制度性与根因诊断

**提交结果和唤醒投递分开。** F80-01 的最小顺序为 A 原结果写失败，补写协程开始退避，存储恢复，一次 getJob 执行 flushPendingCommitsLocked，A 已提交，定时补写拿到空列表。若查询在补写之后到达，正常路径会调度 A。B 的 recordResult、recordCallbackOutcome 或 markRunning 也能连带提交 A，仅通知本次操作或不通知。后续监听重建、同号重复请求可能再唤醒，不能推断原答案永久丢失。首次载入若连恢复 interrupted 的写入也失败，启动扫描 84–86 行把异常记日志后当空表处理，后续亦需区分扫描失败与真正无任务。

**锁住记录不等于有人运行。** F80-02 在 202 后、首次调度前取消，或执行中收到父作用域取消。前者可能留在 accepted，后者可能留在 running。它们同时占用默认 32 个活动位置和 64 个回调预约位置。已加载实例不重新执行磁盘恢复，重复提交又缺 result，无法靠再次登记解决。F80-03 则发生在已有结果后。先领租约再 launch，协程体未进入时 finally 无机会释放。另一顺序是新服务扫描命中旧租约后返回，旧协程才从退避中取消并释放。此时租约虽空，等待者也已走掉。两者分别需要执行完成通知和可交接的投递租约。

**等待者与回合有不同寿命。** F80-04 的独立准备协程可以在工具等待超时之后才交回 Accepted。外部流在 startStreaming 返回前没有设置 session 引用，关闭无法凭空得到 turnId。已取回执、尚在等流时，工具只在自身 TimeoutCancellationException 分支请求精确停止，父取消仍直接上抛。网页有独立的迟到受理处理，不能替外部入口收尾。F80-05 发生在 session 已移交后，外部 SSE 的 withTimeout 到期也走父取消分支，可写连接看见流关闭却缺错误终帧。此处排除慢读导致同步写阻塞的时长推断，也排除对已断开连接补写的要求。

**重新投递也会新增排队项。** F80-06 限于已处于 CALLBACK_FAILED 且有结果的旧记录。这类记录原来不计入待投递集合，在预算已满时重复请求可把它重新变成 retry_wait。以预算为 1 的合成存储为例，A 已耗尽次数，B 有待发结果，重新激活 A 后两项都受保护。既有 delivered 和 permanent_failed 不走该分支。当前 16 MiB 检查只量化已有待发记录，未知未来回复大小不在本条计数。旧 R3-06 的整体字节承诺需要另核，禁止为满足预算截断已受理答案。

## 4. 发现清单（Findings）

| 编号 | 等级 | 产品路径和定位 | 触发与影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F80-01 | P1 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:352-366,426-450,458-466`、`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:325-337,671-699` | 查询或另一任务先补写成功，A 已可查却可能一直没有回调，直到另一次外部唤醒 | 唤醒只消费特定补写返回的编号，其他提交也会清空待写表 | 高 | 只投原结果，禁重跑 |
| F80-02 | P1 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:309-342`、`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:56-73,474-479,498-532,617-626` | 服务父任务取消，已登记执行未开始或中途退出。同进程重开仍能查到活动状态且占额 | 仅正常返回才 recordResult，服务生命周期短于进程内记录 | 高 | 不冒充未执行，不改兼容服务 |
| F80-03 | P1 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:80-89,591-615`、`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:393-399` | 回调取得租约后首次调度前被取消，后继扫描可持续领不到租约。退避中换代也可错过唤醒 | 释放仅在协程体内部，竞争失败方直接退出 | 中 | 同一投递不能并发，旧代不撤新租约 |
| F80-04 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1637-1662,1694-1724,1752-1755`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:770-775,832-840,1480-1510`、`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:398-414,506-511,534-545` | 外部请求等待超时或断流后才受理，或已受理等流时父任务取消，原回合仍可能进行 | 工具未保留迟到受理观察者，session 在取流后才移交 | 高 | 仅停止所持回执，不猜当前轮 |
| F80-05 | P2 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:428-454,506-530` | 本地剩余预算到期且管道仍可写，客户端可能只有 EOF，无法区分等待超时和断连 | 自身超时进入统一取消分支 | 中 | 沿用 error，不把超时写成已停或 done |
| F80-06 | P2 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:179-197,327-349,453-456`、`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:292-307` | 原失败回调在满队时重排可突破条目或已知字节预算，写入失败仍可返回 202 | 手动入队未校验候选集合，适配器未消费重排失败 | 中 | 不驱逐既有承诺，不重置投递身份 |

## 5. 分阶段打磨与重构方案

按 50 逐路径查原持有人，再对 51–79 的第 5 章按下表全部文件名检索。表内 3 个现有生产文件与 3 个拟建测试文件均未命中已有写单。任何跨阶段的同文件改动都留在该行，按阶段串行，不拆成竞争补丁。以下函数名是施工建议，当前没有这些新接口。

| 工单与唯一负责人 | 互斥写集 | 交付和验收 | 独立回退边界 |
| --- | --- | --- | --- |
| 80-A 原异步任务存储负责人 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt` | F80-01/02/03/06，V80-01/02/03/06/07。持有提交、活动身份、投递租约和预算。保留原文件协议 | 先撤 B 的消费，再撤内存协调。待写未排空不降级，不用空文件覆盖 |
| 80-B 外部 HTTP 适配负责人 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt`、`apps/android/src/test/java/com/kiyori/integration/http/ExternalSettlementTest.kt`（拟建）、`apps/android/src/test/java/com/kiyori/integration/http/ExternalSseLifecycleTest.kt`（拟建） | F80-01/02/03/05/06，V80-01/02/03/05/06/07/08。接任务完成、调度、原响应分类及模拟适配环境。F80-04 只验调用方 | 撤服务接线前停止新受理，等待已持有写入及投递退出。不可证明交付时保留原身份与记录 |
| 80-C 原聊天工具负责人 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ExternalTurnReceiptTest.kt`（拟建） | F80-04，V80-04/08。只负责从提交到 session 移交的观察和精确停止，B 提供断连时序 | 等待已登记观察者消费完毕再退调用差量，保留原回执，不回退到轮询 |

### 第一阶段，封住执行和投递的无人持有窗口

80-A 在现有锁内为新受理记录绑定一次性执行身份，至少校验 requestId、deliveryId 及原执行实例。80-B 对启动所得 Job 注册 invokeOnCompletion，包含从未进协程体的情况。完成路径只通知存储，避免在服务销毁线程直接执行文件 IO。让原存储在锁内完成 `finishIfActive(identity, outcome)` 的条件转换，先看待写再看已提交，明确结果优先，取消且缺结果时沿用 interrupted 和结果未知。写失败沿用原待提交机制，取消继续传播。监听替换不批量中断，进程重启仍按旧文件加载，绝不补发生成请求。

80-A 把裸 requestId 租约收紧为可比较的领取实例。80-B 将释放放在 Job 完成观察上，启动失败也归还，不同时保留无条件 finally 删除。新服务扫描遇忙时只登记一次待复核意图。释放后由仍存活的现有服务调度器复查到期任务，已无服务则留给下次原启动入口。退避醒来要重读已提交记录、deliveryId、次数与租约，确认本次仍有资格。不得在锁内发回调或让已退出服务继续启动协程。

### 第二阶段，让原存储每次提交都能推动投递

80-A 在所有候选状态写盘成功、替换内存时统一标记需要复查的投递记录，沿用原 jobs 和 pendingDurableCommits。只保留变更序号与一次唤醒信号，不复制第二份持久队列。80-B 在现有服务作用域合并信号，先处理原补写，再从已提交视图查可投递项。调度退出时比较变更序号，有新增变化则继续一次。启动扫描遇存储故障时显式区分损坏、可恢复失败与正常空集。可恢复失败复用现有退避，损坏保留原件并显式拒绝，不自动重置。首读从 accepted/running 转 interrupted 的写入也须遵守原维护门，不能靠读入口绕过。

手动重排在同锁中重查身份和 CALLBACK_FAILED，先生成新候选，核 `active + pendingAfter`、候选待投递集合实际 UTF-8 字节，再写后唤醒，保留累计次数。占额超限或写失败沿现有容量、存储错误通道返回，保留原失败记录可查。已受理请求查询和无需重排的重复确认仍按原协议。若对重复请求返回码的兼容性未获确认，暂停该接线，不能把未入队描述为已重投。

### 第三阶段，移交回执与准确报告超时

80-C 在发起一次 submitUserMessage 后保留该 Deferred，在可取消等待前建立一次性观察。以互斥状态区分等待、已放弃、已绑定和已移交。若等待方先退出，完成观察者仍消费迟到结果，只对自己的 Accepted 调用原 `cancelMessage(receipt.chatId, receipt.turnId)`。若先绑定后退出，移交前由工具负责，移交后沿原 session 负责。Busy、Rejected、明确仅受理无需等流、自然完成都不得取消其他轮。不可无限阻塞请求线程等迟到结果。异步任务仍经原记录返回失败或中断，保留未知语义。

80-B 只在自身 withTimeout 边界区分本地到期，先确认父任务仍活动，已关闭或父取消则照常传播。对本地到期先发一次精确停止请求，仍可写时通过既有 error 帧说明等待超时、结果未确认，正常走原清理。关闭和写失败以同一停止标记去重，不凭本地写成功声称对端已读。保持既有事件名和字段，不增加重连、后台轮询或新协议。

## 6. 兼容性、风险与红线核对表

| 约束 | 本次落实与停线条件 |
| --- | --- |
| R48-01/05 身份与兼容 | 自有 0.1.0/1、com.kiyori、com.ai.assistance.operit、历史路由、协议、AIDL/JNI、兼容目录及字段冻结。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt` 归 W051，只读观察，不更改生命周期 |
| R48-02/03 所有权 | 原 store 管任务与交付，聊天核心管本轮终态，服务只调度。无推测重发、换模型、换端点、直连或失败转成功。F28-01/G213/W020 的最终快照确认和 F28-03/G215/W020 的精确取消为依赖断言，未确认时不宣称已持久化或已停止 |
| R48-06/07 数据 | 保留 external_chat_async_jobs.v1.json、旧 deliveryId 默认值、历史、偏好、恢复日记、ObjectBox 版本、UID 和备份。F23-04/G181/W022 只接收首读写入的维护期断言。`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:174-206` 沿用原写租约，不改协调器。不读取真实库，不删除损坏件及忽略输入 |
| R48-04/07/08 隔离与来源 | reader 不依赖 app，Nightmare 命名空间与原执行器、webtoapp:shell 独立性和上游来源锁保持。terminal 只认父仓引用。保留离线能力、许可、双语 README、既有材料和本机构建输入 |
| R48-09/10 写锁与交付 | 既有 W031、W020、W021、W029、W051、W022 只接收断言。旧图不授权删除或改写。设备、线上回调、CI 和提交均未执行，不因局部通过放行 |

## 7. 防退化制度与自动化守卫设计

拟由 80-B 在单元测试内注入可暂停的调度器、合成时钟、内存回调接收器和唯一临时目录，直接调用从生产代码提取的内部调度逻辑。80-C 用受控 Deferred 与原回执类型提交。禁止复制一套总会成功的任务状态机。采样只用合成序号、状态、次数和关闭计数，不记录正文、地址或凭据。

- 对每个合成 requestId 同时断言执行次数、持久记录、实际调用投递次数、活跃租约数。固定在暂停调度、写盘、退避、换代、释放五处交换先后次序。删除一次唤醒、将完成监听退回体内 finally 或取消身份比较，分别应使 V80-01、03、04 失败。
- 在预算用例中比较变更前后受保护集合和序列化字节。仅检验新任务被拒会漏掉失败回调重新入队。明确观察重新开放后原 deliveryId 与累计次数。
- 流端记录本地事件次序、停止请求次数和清理次数，终帧成功写出与接收器实际读到分别计数。用正常 Completed、Idle、连接先断、预算先到四组对照。不得因 writer 安全关闭而把无终帧判为业务成功。
- 文件差异命中 80-A/B/C 时联合选择下列用例。零匹配、跳过、夹具未建、超时、额外真实 IO 均不可判绿。仅交给已有选测负责人接收映射，不改其文件。

## 8. 后续实测与 `verification_pending` 清单

以下命令仅供后续获准的开发者在产品根、Android/JDK 与本地依赖齐备、测试隔离且禁止实网时使用。`docs/doc-src/dev-core/QUALITY_VALIDATION.md:82` 列出单测入口。第 5 章三个拟建测试类当前均不存在，V80-01 至 07 须先按表实现对应方法。V80-08 只选已存在的离线测试方法。均未执行。

| 编号 | 状态 | 关联与前提 | 建议命令 | 合成样本与通过、失败标准 |
| --- | --- | --- | --- | --- |
| V80-01 | verification_pending | F80-01，80-A/B，拟建 readFlushWake | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.readFlushWake"` | A 落盘失败后暂停恢复，分别让查询、B 提交、恢复协程先补写。不重启、不再提交 A，三序均投原结果且执行一次通过。只见可查、未投或重跑失败 |
| V80-02 | verification_pending | F80-02，80-A/B，拟建 serviceCancellation | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.serviceCancellation"` | 登记后未进体、执行中、结果已待写三个时点取消父作用域，同实例重开。三者依次为中断未知、中断未知、保留原结果且释放活动额通过。残留活动、覆盖答案或新执行失败 |
| V80-03 | verification_pending | F80-03，80-A/B，拟建 deliveryHandoff | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.deliveryHandoff"` | 领租后首调度前取消，再交换旧退避退出和新扫描顺序。新代可接管、无并行投递、迟到释放不删新租约通过。悬空、漏唤醒或双发失败 |
| V80-04 | verification_pending | F80-04，80-C，拟建 lateReceipt | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.tools.builtin.standard.ExternalTurnReceiptTest.lateReceipt"` | 外部异步执行与建流分别在受理前超时、等待中取消、取流前断开。迟到 Accepted 仅请求停止原轮，Busy/Rejected 零停止，下一轮无影响通过。误停、遗留未观察或补发失败 |
| V80-05 | verification_pending | F80-05，80-B，拟建 localDeadline | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSseLifecycleTest.localDeadline"` | 读端畅通时分别卡正文和终态，再切父取消、管道先关。自身超时一次 error、无 done，父取消传播，关闭不逸出 IO 异常，清理一次通过。错误伪装成功或迟到写失败 |
| V80-06 | verification_pending | F80-06，80-A/B，拟建 failedRequeue | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.failedRequeue"` | A 失败耗尽，B 占满，分别卡条目、字节和提交失败。原记录保留且不新投，容量释放后原身份累计重排通过。超额、假确认、重算回答或驱逐 B 失败 |
| V80-07 | verification_pending | F80-01/02/03，80-A/B，拟建 restartMatrix | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.restartMatrix"` | 换监听保留在途，换服务复用已加载实例，换进程从合成 v1 文件重建。模拟首次恢复写入受阻再解除，旧任务中断只报未知、无重跑、维护期无越界写通过。误中断、无恢复或丢历史失败 |
| V80-08 | verification_pending | F80-01 至 F80-06，80-A/B/C，现有离线对照，核实选中项 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.Round2AuditVerificationTest.R2-08*" --tests "com.kiyori.integration.http.Round2AuditVerificationTest.R2-15*" --tests "com.kiyori.integration.http.Round3AuditVerificationTest.R3-05*" --tests "com.kiyori.integration.http.Round3AuditVerificationTest.R3-06*" --tests "com.kiyori.integration.http.Round3AuditVerificationTest.R3-08*" --tests "com.kiyori.integration.http.SseWriterTest"` | 共享实例、受理互斥、补写、容量、慢消费者和管道关闭全部实际命中并通过才保留旧保证。任一漏选或回归失败。通过也不能替代前七项 |

### 可核验源码摘录

#### F80-01 · getJob 的读时补写

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:356-359`

```kotlin
            runCatching {
                DataMaintenanceCoordinator.withWriteAccess("async_job_read_flush") {
                    flushPendingCommitsLocked()
                }
```

查询可直接完成补写，返回的编号没有交给服务端。让它抢在定时补写前成功，必须还能观察到原结果的投递。

#### F80-01 · schedulePendingCommitFlush 消费补写结果

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:690-692`

```kotlin
                    if (flushed != null) {
                        flushed.forEach { id -> scheduleOutboxDelivery(id) }
                    }
```

此处只唤醒本次返回的编号。其他提交先清空待写表时，验收不能止于存储恢复。

#### F80-02 · NewlyAccepted 的执行取消分支

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:314-318`

```kotlin
                        val result = try {
                            executor.execute(executionRequest)
                        } catch (cancelled: CancellationException) {
                            throw cancelled
                        } catch (e: Exception) {
```

取消直接上抛，绕过后方第 325 行的结果登记。保留取消传播，同时在执行身份退出时检查原任务是否仍活动。

#### F80-02 · ensureLoadedLocked 跳过已加载实例

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:474-476`

```kotlin
    private fun ensureLoadedLocked() {
        corruptedError?.let { throw it }
        if (loaded) return
```

同进程复用已加载实例不会再走磁盘中断恢复。禁止用强制重载把只换监听的健康在途任务也改成 interrupted。

#### F80-03 · scheduleOutboxDelivery 先领租后调度

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:592-595`

```kotlin
        if (!asyncJobStore.tryAcquireDeliveryLease(requestId)) {
            return
        }
        serviceScope.launch(Dispatchers.IO) {
```

租约已占用时直接返回。应同时核对新服务先扫描、旧租约后归还的次序。

#### F80-03 · deliverOutboxJob 所在协程的 finally

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:596-600`

```kotlin
            try {
                deliverOutboxJob(requestId)
            } finally {
                asyncJobStore.releaseDeliveryLease(requestId)
            }
```

已进入协程体后有释放保护。首次调度前被取消时需另外确认完成观察能按原身份归还租约。

#### F80-04 · startMessageToAIStream 等待受理

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1645-1650`

```kotlin
                            turnOptions = turnOptions,
                        ).await()
                    }
                } catch (_: TimeoutCancellationException) {
                    currentCoroutineContext().ensureActive()
                    return MessageSendStreamStartResult.Failed(
```

调用链直接等待提交结果，超时而父任务仍活动时返回失败。验收让该 Deferred 随后完成，检查原回执是否有人消费。

#### F80-04 · startMessageToAIStream 等流超时

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1712-1715`

```kotlin
                } catch (_: TimeoutCancellationException) {
                    currentCoroutineContext().ensureActive()
                    runCatching { core.cancelMessage(receipt.chatId, receipt.turnId) }
                        .onFailure { if (it is CancellationException) throw it }
```

已取得回执且本地等流超时会按轮请求停止。父任务取消以及受理尚未返回要分别覆盖，不能推断此处都会执行。

#### F80-05 · sseResponse 的剩余预算

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:429-432`

```kotlin
                            val (authoritativeResponse, finalState) = kotlinx.coroutines.withTimeout(
                                streamSession.responseStreamSession.remainingTimeoutMs()
                            ) {
                                filteredResponseStream.collect { chunk ->
```

已有限时收集。问题限定在此处本地预算到期之后的错误表达，未对阻塞 IO 的实际时限作保证。

#### F80-05 · sseResponse 的 CancellationException

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:506-508`

```kotlin
                } catch (e: CancellationException) {
                    streamingSessionRef.get()?.responseStreamSession?.cancel()
                    throw e
```

超时异常也属于协程取消异常，这里取消回合后上抛。保持父取消传播，同时单独验证管道仍可写时客户端能收到本地超时的错误终帧。

#### F80-06 · scheduleManualRedelivery 重排候选

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:343-348`

```kotlin
                    callbackStatus = ExternalChatAsyncJobRecord.CALLBACK_RETRY_WAIT,
                    callbackMaxAttempts = maxOf(current.callbackMaxAttempts, current.callbackAttempts + 3),
                    callbackNextAttemptAtMs = now,
                    updatedAtMs = now
                )
                commitUpdateLocked(requestId, updated)
```

重排提升尝试上限并直接提交更新。验收应在提交前计算变更后的待投递集合，保留已有占额和累计次数。

#### F80-06 · Duplicate 对 CALLBACK_FAILED 的处理

`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:299-302`

```kotlin
                        if (existing.callbackStatus == ExternalChatAsyncJobRecord.CALLBACK_FAILED) {
                            runCatching { asyncJobStore.scheduleManualRedelivery(existing.requestId) }
                        }
                        scheduleOutboxDelivery(existing.requestId)
```

重排结果未被消费，随后仍发起调度。要区分原任务早已受理和本次重新入队成功，失败不能触发新一轮生成。
