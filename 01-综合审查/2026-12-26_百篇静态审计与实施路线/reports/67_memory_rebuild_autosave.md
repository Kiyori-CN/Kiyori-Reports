---
id: "67"
wave: 12
title: "长期记忆自动保存、重建与增量确认"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/runtime/api/chat/library/", "apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/memory/", "apps/android/src/main/java/com/kiyori/data/repository/", "apps/android/src/main/java/com/kiyori/data/preferences/", "apps/android/src/main/java/com/kiyori/feature/knowledge/", "apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt", "apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt", "apps/android/src/compatibility/java/com/ai/assistance/operit/", "apps/android/src/test/java/com/kiyori/", "docs/doc-src/architecture/memory_knowledge.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261010-onboarding", "20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 9
  p2: 2
verification_pending_items: 12
---

# 67 长期记忆自动保存、重建与增量确认

[分布](#2-现状量化画像与热点分布) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [原码](#可核验源码摘录)

优先修正清队条件。自动批次用最早取到的时间认定覆盖，分析正文默认却只携带末十条历史。还存在提案只到内存、候选已删除的路径。先证明每个候选对应哪些有效输入，再证明该输入对应的处理结果已持久化。**已送分析、已进审阅队列和用户已批准是三个不同结论。**

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 与 YAML 一致。按双方 AGENTS、产品 CONTEXT 的单一所有者和失败可见要求，核 `docs/doc-src/contracts/extensions_workspace.md:8-9`、`docs/doc-src/contracts/platform_storage.md:274-280`、`docs/doc-src/contracts/android_rust_runtime_boundary.md:140-146`、`docs/doc-src/architecture/memory_knowledge.md:101-103,147-149,225-234`。仅静态读 HEAD 和相应交接材料，无构建、测试、联网、设备状态或真实用户数据。下列时间线是按源码推演的合成输入。

- `git ls-files 'apps/android/src/**/*.kt'` 共 3,891 文件。对同一集合做 `git grep -c -E 'MemoryAutoSave|ChatMemoryRebuild|MemoryGovernance|ChatMemoryWindow' HEAD -- 'apps/android/src/**/*.kt'` 命中 19 文件、113 行，含声明、导入、注释。按文件核 13 main、2 compatibility、4 test 全部命中。其余 3,872 文件没有这组字面命中，按保存调用、DAO、设置、审阅、删除和日期继续反查，未逐一审阅无关文件。源码扫描不计外部模块或模型行为。
- 旧批次 `02-产品与功能设计/2026-10-10_首次引导与协议风险核查/05_legal_documents_review.md:30` 已说明独立记忆与聊天删除分离。`work/20261226-wave0-arch-deadcode-docs/plan.md:1728,2185`、`work/20261226-blueprint-b-arch-deadcode/blueprint.md:1113`、正式 B 图 `10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:1162` 涉及日志及大文件清单。A–E 施工图按五个目标类名检索，未见对应清队协议。24 第 221 行、34 第 1789–1790、3991–3992 行、39 第 312 行是路径盘点或 B721，均未把确认边界作为整改。
- 按[总索引](../00_MASTER_INDEX.md)、[46](46_synthesis_dedup_and_conflict_resolution.md) 的 G 表、[48](48_synthesis_redlines_and_compatibility_audit.md) 的 R48-01 至 10 以及[50](50_synthesis_execution_work_orders.md) 分工。F01-06/G006 处理生成器。F03-01/G019/W023、F05-01/G033/W022、F19-06/G148/W026 管偏好发布、维护准入和编辑恢复。F22-01 至 03/G169–171/W026 管索引、模型和句柄，F22-08/G176 与 68 管查询成本及评分。[12](12_error_empty_loading_and_permission_ux.md) 第 111、136 行 F12-02/G090 的 12-D 已规划 `loadChatMessagesOrThrow(chatId)`。按 50 第 189、326、887、945 行，W030/61A 唯一提供严格读，W039 消费详情，67-D 消费重建。96 只计一次严格读，F67-07 仅计重建分母与结果核算。F29-03/G221/W030 与 61A 管聊天仓储，F63-06 管发言人设。这里只补记忆提取和确认的独立断点，不重计上述问题，也不改 65 的用量口径。

## 2. 现状量化画像与热点分布

| 热点与规模 | 核对路径与实际入口 | 正常保护和剩余边界 |
| --- | --- | --- |
| 自动触发 1 路，手选入队 1 路 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2675-2700` 在开关开启、非子任务、非空回复且有聊天时取显式空间或当前空间，以当前时钟入队。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt:662` → `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4335-4339` → `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:2381-2430` | 手选冻结聊天及非空、非流、非隐藏 user，再在协程内解析角色覆盖或活动空间。手选以消息时间入队。两种时间语义不可互换 |
| 唯一轮询实例，60 秒检查一次 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:115,520` → `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/PluginRegistry.kt:44,93-94` → `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/memory/MemoryLibraryPlugin.kt:37-42` → `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:32-58,72-110,134-173` | 每空间到期才恢复过期 processing。自动开关关闭仍允许手选。无手选时至少 5 条，按聊天时间先取 20 条再分两组。AtomicBoolean 隔离同实例重入 |
| 两类候选，三个在库状态 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MemoryAutoSaveCandidate.kt:8-29`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt:18-68,74-95,110-150` | pending、failed 可扫描，processing 更新时间距今至少 15 分钟才回收。成功逐 ID 移除。无每窗已分析位置或批准游标。候选只有聊天、触发时间、类型和处理字段 |
| 两种查询，一个自动确认点 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatContentDao.kt:205-211,226-232,387-407`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:215-262,264-332` | 手选按聊天和时间等值查一条，自动以最大触发时间为闭上界倒取最多 48 条再反转。清队含无消息、缺用户、空内容及保存正常返回四个分支，取消退待处理，一般异常转失败 |
| 两个同步保存入口，另有手动旁路 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:121-198,337-409,759-797,906-929`、`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:3970-4002` | 手动即时调用不消费候选。自动和重建均请求传播分析错误，互斥锁串行；合法空分析可以无写成功。默认历史 10，重建显式给出窗口实际长度。解题正文取 3000 字符，历史每条取 4000 |
| 重建 8–48 条源消息，默认 32 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt:150-151,1572-1630,2000-2008` → `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:64-112,127-212` → `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryWindowPlanner.kt:8-72` | 单任务串行，按消息时间过滤后排序。首个用户之前的孤立答复跳过，跨长回合只重复用户上下文，进度按源数算。完成态仍显示失败窗数 |
| 四类提案、四种状态 | `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:18-62,153-220,317-330`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:4151-4288` | 按空间锁住单次操作，提案/活动/拒绝指纹上限 200/300/500。CREATE、UPDATE、SUPERSEDE、MERGE 的确认与拒绝分开。提案不是已生效事实 |

## 3. 制度性与根因诊断

### 窗口与增量

用同一空间 P 的单一聊天 H，消息短且内容互异，库初始为空。以下只讨论输入是否进入分析与本地确认，不推断模型必然抽取事实。

| 合成顺序 | 代码推演 | 可证伪点 |
| --- | --- | --- |
| t=1 至 16 交替 U1、A1…U8、A8，触发点在各 A 之后、下一 U 之前 | 8 条过门槛，抓到 16 行。8 个触发时间全在最早行之后。问题与解答另取 U8、A8，分析历史只有 U4 至 A8。正常返回清 8 条 | A1–A3 没有出现在本次直接历史。检索粗筛还取末 12 条（`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:801-817`），不代表将原对话交给分析 |
| 新一轮仅有 5 个自动触发点，最早一个和其他四个相距超过 48 行 | 最早一个未覆盖会被退回；其余四个完成后仅剩 1 条，后续无新消息或手选则每次不足 5 条 | 没丢行，仍可能一直等待。这是既有累计规则，不能靠关闭阈值或复制候选推进 |
| t=20 手选 [U1,U1]，t=21 再选 U1，另一个选择项 U2 已删除 | 单次 distinct 留一条，两次操作仍会形成两个 ID。查询按候选 ID 聚合，U1 可出现两遍，U2 查不到也在清理集合 | 查无此项不应提取其他消息替代。记录为来源失效，与已分析分开。不能把相同正文但不同时间的两项合为一个 |
| 日期选一天，跨日问题在开始前。另有区间内 U 和 10 个答复，窗宽 8 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryDateRange.kt:8-20` 以选择时区午夜建左闭右开区间，UTC 只解日期。跨日孤答不会回拉前一天。后者两窗源数 8+3，实际投影 8+4，第二窗重复 U | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryWindowPlanner.kt:34-41,60-66` 有意重叠上下文。不能按消息列表总长 12 推进 11 条源，也不能为消重删除第二窗上下文 |

### 中断、撤回与权限归属

1. `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:182-198,215-218,310-332` 的持久化时间只控制何时运行。设最后一次处理标记为 t0，提案于 t1 落盘，t2 清队前进程被收回。重开后 t0+14 分钟仍在 processing，t0+15 分钟且已到期才可退回，仍受开关和门槛控制。若已删部分 ID，余下集合变化。反向次序中治理落盘失败被吞而候选已删，超时恢复无行可救。取消只对仍存 ID 退回，不能撤销已经发生的写入。
2. `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:72-106,127-188` 只在内存累加。W1 成功、W2 抛普通异常、W3 前取消会保留 W1 写入，不会把 W2 变成候选。再次显式启动会从所选聊天重新规划。若走完，completedWindows 包含 W2，failedWindows 另记，不能将进度 100% 解释成确认全部。现有接口没有跨进程断点续跑承诺，不建议引入后台续传。
3. `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:1492-1536,1691-1745,2431-2481` 允许删除、编辑和截断。排队后、抓取前删除与计划后删除分开核。手选在执行时重查，自动只有上界，最新答复删除后可退到较早非空 AI。重建一次性计划 A、B，执行 A 时 B 被撤回，之后仍会用 B 的旧对象。仅阻止尚未发出的旧输入和失效后的新写入，不把撤回解释成远程撤销或级联抹去独立记忆。
4. `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:403-413,453-489` 切换活动空间只改当前选择。正常情况下已按 P 入队的工作不应漂到新空间 Q，重建也显式传已规划空间。无覆盖时自动在收尾取活动空间，手选在异步解析时取，重建在准备时取；固定卡按历史卡名匹配。取值前切换的意图需单验，不能反推所有入口都以按钮点击时刻为准。删除 P 与切到 Q 不同，P 已失去写资格。既有默认空间删除保护保留。
5. `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:406-432,439-464,513-567,599-647` 有同正文复用、仅活跃普通记忆唯一命中、合并须审阅等保护。`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:153-172,212-220` 对拒绝指纹、待定项和活动各有判别，但返回旧提案仍可再记一次创建活动。自动来源带聊天，重建用默认 memory_analysis。两条不同来源或不同合并 UUID 集即使指纹不同，也可能由于动作、空目标、标题、正文相同复用旧提案。必须区分同一证据重放和另一批来源，不能仅靠显示文字判定。

## 4. 发现清单（Findings）

| 编号 | 等级 | 证据与触发 | 影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F67-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:249-261,298-319`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:43-46,153-173,922-927`，自动批次有超过 10 条有效历史 | 前部候选可被清掉而相应问答不在分析正文 | Room 查询下界代替提示词实际覆盖，最新触发还是墙钟时间 | 高 | 守住现有输入预算，不能扩大请求或以时间猜消息 ID |
| F67-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:650-668,683-689`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:3110-3117,3150-3162`，直接新增模式下独立实体创建抛错 | 唯一实体未落库也可正常返回，自动清队或重建记成功。外层取消传播收不到该处已捕获异常 | 局部 runCatching 转 null，缺少写入结果 | 中 | 不把合法空分析和业务失败合并，不重放已提交操作 |
| F67-03 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:169-172,207-220,275-314`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:310-319`，持续写失败或已损坏文件后再写 | 流可见而重开无提案，候选已清；读坏继续按空快照写可覆盖旧证据 | 发布在写前，失败只记日志，替换失败直接写原件 | 高 | 原路径、格式、未知旧件保留，拒绝静默成功 |
| F67-04 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:153-172,319-321`，已有 200 条待定再入不同第 201 条 | 最老的未决提案被截掉，关联候选此前已清 | 同一截断规则用于待办和历史 | 中 | 不扩无界队列，不清未决换容量 |
| F67-05 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:4159-4160,4190-4228,4247-4252,4270-4276`、`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:181-209`，批准读取后另一调用拒绝或删除使提案过期 | 迟到解决可改写终态；事实已提交而解决失败时仍可能显示待定 | 查 PENDING、写事实与标记分离，按 ID 无条件转态且未验返回 | 高 | 保留审批、拒绝与删除的单一终态，不把多存储宣称为一个事务 |
| F67-06 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:93-107,127-161`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:348-350,388-408`，后窗在前窗等待期间被删除、修改或空间失效 | 旧内容仍可进入后窗分析或落旧空间 | 冻结了对象和空间却只检查协程存活，未核来源仍有效 | 高 | 不转写新空间，不抹已确认独立事实 |
| F67-07 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3164-3175`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:91-112,120-125,171-185`，A 正常，B 读取抛错或勾选项不在缓存 | B 可能计为零窗完成或直接不在分母，失败窗为零 | 先由缓存过滤勾选项，再用计划数覆盖勾选数。即使已有严格读，未进入计划的 ID 也不会调用它 | 中 | 不伪造成功，不变更通用旧读端语义 |
| F67-08 | P1 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt:328-333`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:467-490`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:46-56`、`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:323-335`，删除有提案的非默认空间 | 治理快照与进程缓存未随空间退出，可能保留提案正文和活动摘要 | 删除只处理绑定、偏好和对象库，治理文件位于独立目录 | 高 | 限本人明确删除且确认归属的空间，历史孤件不自动扫删 |
| F67-09 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:50-60,72-102,215-218`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/memory/MemoryLibraryPlugin.kt:37-42`，取得服务、仓库或标处理抛异常 | 可能终止轮询或上抛至应用异常处理，后续空间及滞留恢复失去本次运行机会 | 分组保护从标处理之后才开始，外层 finally 只复位标记 | 中 | 不吞取消，不自动重发提交未知请求 |
| F67-10 | P2 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt:36-52`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:224-239`、`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:157-168,212-218`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:418-432,443-459`，重复手选或中断后再次处理 | 同一输入可重复拼接或重复记创建活动；相同显示文本的不同合并来源可只剩第一组 | 仅单批去重，候选、提案和事件键不一致 | 中 | 不凭标题合并或重放，维持拒绝约束 |
| F67-11 | P2 | `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:1099-1107`、`apps/android/src/main/java/com/kiyori/data/preferences/MemorySearchSettingsPreferences.kt:93-102`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:182-198`，首次取到期时间后调整间隔 | 同进程继续按旧目标执行或显示，新进程可按新目标 | 内存优先于已改偏好，轮末还能覆盖新设置 | 低 | 使用既有空间偏好键，仍按分钟节拍执行 |

F67-05 的范围尤其要收窄。`apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:504-527,531-568` 有本实例 isSaving，故不能从仓储竞争直接推断单页面双击必现。普通原地更新传 expectedRevision。保留历史的替代分支先核修订却在创建时只传 UUID；`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:3109-3110,3186-3215` 默认 aiOnly 为 false，嵌入后事务的修订复核仅在 aiOnly 时执行。故即便没有两次审批，只要期间另一写者成功修订，也应拦截旧版批准。不能通过强开 aiOnly 改变人工权限。

## 5. 分阶段打磨与重构方案

### 阶段一，冻结断言和现有接口

对第 50 篇文件表逐路径查 W，再检索已归档 51–66 各篇第五章的源文件名及拟建用例名。65 第 68 行引用 MemoryLibrary 的用量写入，未在第五章占有它。以下每个文件只有一位集成人。先以合成时钟、受控模型回包、临时目录和数据库副本记录从取样到确认的顺序。原端口和旧实体保持兼容，代码变动须另案批准，本篇仅给方案。

| 工单与唯一持有人 | 独占写集，测试文件均拟建 | 追踪、交付及撤回 |
| --- | --- | --- |
| 67-A 调度维护者 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryQueue67Test.kt` | F67-01/09/10/11 → V67-01/09/10/11/12。接 B/C 的确认结果后才切清队，异常隔离和时钟分别提交。回滚先停调度并保留未决行 |
| 67-B 提取维护者 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryExtraction67Test.kt` | F67-01/02/03/06/10 → V67-01/02/03/06/10/12。只改内部结果、来源核验及提案调用，原手动和用量入口保持。撤回先断 A/D 新调用，不回放请求 |
| 67-C 治理维护者 | `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt`、`apps/android/src/test/java/com/kiyori/data/repository/MemoryGovernance67Test.kt` | F67-03/04/05/08/10 → V67-03/04/05/08/10/12。原格式下提供确认与失效接口，日志迁移按 B721 先重定位。回滚前封写、核对旧快照及原子替换结果 |
| 67-D 重建维护者 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryRebuild67Test.kt` | F67-06/07 → V67-06/07/12。保留原规划器、日期和 UI 的公开状态。撤回先取消并等在途写者退出，再撤内部调用 |

### 阶段二，按依赖接入唯一写者

1. 67-C 先在原空间锁内生成候选快照，成功写同目录临时件、同步并完成可验证原子替换后才发布 Flow。损坏、空损文件和无法保证替换时保持原件、上报明确不可写，不能直接覆写。提案与创建活动在同一次快照提交，返回 新增、已存在、已拒绝、容量不足、失败。保留全部未决，先用已解决历史名额，全部未决时拒收并保留上游工作。新提案判断同一动作、目标及源 UUID 集、来源、目标版本、目录和有效载荷，指纹只作候选索引。重复命中不再创建活动。历史拒绝指纹继续按旧规则生效。
2. 67-B 在既有互斥段内给出内部结果 `Analyzed(sourceIds, dispositions)`。先从合规非空消息构建有界批次，保存实际进入分析的源集合和仅作上下文的集合。对自动触发只承认有确定关联的有效用户与答复；墙钟不足以确定身份时明确悬置。手选只在同聊天、空间、来源、实际消息一致时共用一次分析并映射全部候选 ID。未找到、已撤回和清理后无效分别判定，不借邻近回答补齐。按原长度限制生成投影，不将额外检索命中视作源。显式合法空结果、已有同证据、已拒绝或写入确认分别记结果；局部写失败和取消向上传递。已产生部分效果的批次先核对原回执，不再整批调用模型。
3. 67-A 分清两种边界。先按原 48 行读取上限和 20 候选上限规划，按实际分析预算选择可完整表达的子集，其余留队，保持每组调用次数和门槛。只让已确认子集退出，取消前未提交者退回，未知提交不得排回普通自动发送。对旧 processing 尤其要区分可确认未发、已有本地效果和无法证明的间隙。现有三态和 15 分钟租约不足以证明是否已发。复用仓储既有失败分类与治理回执，无法兼容表达时暂停相关项并维持待验，禁止以超时推断远端结果，也不许承诺精确一次。只在轮询和空间边界处理可诊断的普通错误，取消继续抛，避免一处错误阻断无关空间。到期值以现有偏好为准，提交下一时刻前比较本次所读间隔和目标值，发现设置变化则放弃旧推进。
4. 67-D 以去重勾选 ID 为固定分母，逐项核持久元数据并复用 12-D 严格读。有效、合法空、缺失、读取失败四类互斥，合计等于勾选数。后两类进入已有失败态，不计成功；缓存缺项但持久记录仍在时不得漏读。复用原规划器。先冻结聊天、源时间序列、有效内容版本和目标空间，排队后、进入 B 互斥段发送前、模型返回写前复核来源与空间资格。查看页面或切到 Q 不应重定向 P；确已删除 P、绑定失效、源变动或取消则止步，已发部分区分未知和本地已提交。对运行中失败保留既有失败计数及取消传播，全部失败或有未决时不发布全成功。无新后台作业，无新进度数据库。

### 阶段三，共用文件只交差量与断言

| 既有主单，67 不另写 | 串行并入的差量 | 验证及回滚边界 |
| --- | --- | --- |
| W026，50 第 842–845 行，`apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt`、`apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt` | F67-01/02/03/04/05/09/10。按空间、候选 ID 及所领版本在原对象库事务复核并批量结算，未决阻止再次发送。批准和拒绝用同一空间的提案 ID 互斥，提交前重新判 PENDING、目标和修订，人工替代显式传原修订。解决仅允许 PENDING 转一次，必须核返回。跨库中断先比对原事实与活动，无唯一证明就报未决。批量确认逐项保留失败且传播取消，拒绝 false 不提示成功 | V67-01 至 05、09、10、12。不得在网络等待期间持数据库事务或 JVM 文件锁。停新确认、排空在途再撤差量，保留已提交事实及旧凭证 |
| W023，50 第 807 行，`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt` | F67-06/08。原删除入口先核默认空间保护与唯一归属，协调 W022/W026 停新写、排空后通知 67-C 失效实例，按同一删除意图处理已确认属于该空间的治理快照。旧路径映射碰撞、无主文件或部分失败明确阻断，保留恢复证据，不扫描其他目录 | V67-06/08。先在隔离副本演练，未决不宣称成功。回滚不复活用户已确认删除的数据 |
| W030 → 61A，`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt`；61D，`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt`；63-C，`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt` | F67-06/07/10。复用 W030/61A 的 12-D 计划，只交来源复核断言，W039 的详情读取不另派。61D 只消费失败与分母，63-C 只交既有触发时点的绑定及去重断言，不接管记忆状态 | V67-06/07/10/12。消费者先撤，旧读端不动。兼容服务、DAO、实体、规划器及间隔偏好只作证据 |

合入顺序为断言 → 67-C 和既有仓储边界 → 67-B → 67-A/D。撤回按依赖逆序，禁止通过降级、清理队列或恢复旧用户状态掩盖差异。

## 6. 兼容性、风险与红线核对表

| 基线 | 本题强制约束与否决项 |
| --- | --- |
| R48-01、05 | 自有版本 0.1.0/1、库 0.1.0、com.kiyori、com.ai.assistance.operit 命名空间、历史组件路由、AIDL/JNI、协议与兼容入口冻结。不修改兼容服务、DAO 或实体 |
| R48-02、03 | 角色和偏好仍由原持有人决定。候选、事实、提案、进度分别由原仓储、治理文件和管理器负责。禁止将未知当未发，禁止重新 POST、换模型或静默换空间。外层吞取消或手动成功回调失真即阻断 |
| R48-04、07 | reader 不依赖 app，Nightmare 命名空间和原执行器、webtoapp:shell 独立性、上游及来源锁只读，terminal 只核父仓引用。不新增联网、权限或依赖；离线输入和许可保留，本机忽略项缺失不计问题 |
| R48-06 | Room 37、ObjectBox 5.4.2、`apps/android/objectbox-models/default.json` 和 `apps/android/objectbox-models/default.json.bak` 的身份与 UID 冻结。保留旧候选类型、历史空间、偏好键与治理 schema 1，不建设第二份事实库。旧证据不足时保留未决 |
| R48-08 至 10 | 双语 README、署名、历史证据与门禁只读。拒绝真实用户样本、日志原文和外发请求。复核旧单归属后串行合并，未运行的守卫不得记成已通过 |

## 7. 防退化制度与自动化守卫设计

- **现有对照。** `apps/android/src/test/java/com/kiyori/runtime/api/chat/library/ChatMemoryWindowPlannerTest.kt:11-136` 7 例含 2000 回合与长答复，`apps/android/src/test/java/com/kiyori/runtime/api/chat/library/ChatMemoryDateRangeTest.kt:11-37` 3 例含夏令时，`apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryAnalysisProtocolTest.kt:8-111` 8 例核协议。另有 `apps/android/src/test/java/com/kiyori/data/repository/MemoryWriteAtomicityAndGovernanceTest.kt:311-425` 的提案、拒绝与超时恢复测试。它们不能证明调度到磁盘再到清队的端到端次序。
- **守卫一。** 用唯一合成编号作为源，假模型只记录编号集合与调用计数。每轮核对领到的 ID 恰好分成已确认、来源已失效、待处理、失败或未决，互斥且总数相等。直接进入分析的历史、上下文和检索词分别断言。故意把 takeLast 前所有行视为提交，应触发失败。
- **守卫二。** 在模型返回、事实提交、写临时件、替换、活动发布、候选清理前后设置可控暂停点。分别模拟取消、读错和重开，从新实例读取，禁止用旧 StateFlow 自证。对同一审批只允许一条终态，测试中强制交换解决与落库次序必须失败。
- **守卫三。** 以两个空间、两个对话和交错时钟验证互不串写；变更活动选择、删除来源和删除空间为三种不同事件。测试只输出计数及状态码。保留同一调用链手动保存和自动保存的不同回调语义。

## 8. 后续实测与 `verification_pending` 清单

全部未执行。共用前提为获准的隔离 Android 开发环境、原工具链和已有本机依赖可用，产品根运行。67-A 至 D 四个测试类及下列方法均尚不存在，需先实现，采用本地假服务、可控时钟、合成消息、独立临时空间及原测试所需 ObjectBox 宿主依赖。禁用真实网络，缺环境或无用例命中继续待验。

| 编号 | 状态 | 追踪与建议命令 | 样本、通过和失败标准 |
| --- | --- | --- | --- |
| V67-01 | verification_pending | F67-01 · 67-A/B `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.coverage"` | 5、8、20、21 轮和 49 行间隙。每个确认为已分析的 ID 都有实际输入，末十条外无依据清队或突破原预算即失败 |
| V67-02 | verification_pending | F67-02 · 67-B `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryExtraction67Test.directCreate"` | 直接新增第二实体报错、取消、合法空分析。前两者不发全成功，已落第一条不重复；空分析可正常结束，混淆即失败 |
| V67-03 | verification_pending | F67-03 · 67-C/B `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryGovernance67Test.diskFailure"` | 写失败、替换失败、损坏和正常冷重开。失败保留原件与待核行，正常重开提案与活动相符；仅内存成功或覆盖坏件即失败 |
| V67-04 | verification_pending | F67-04 · 67-C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryGovernance67Test.capacity"` | 199、200、201 条及含一条已解决。不得挤掉任何待定，全满拒收且未清上游，有可回收名额则成功。任一不符即失败 |
| V67-05 | verification_pending | F67-05 · W026/67-C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryGovernance67Test.resolutionRace"` | 批准与拒绝、批准与删除、嵌入等待期间修订。仅一个合法终态，旧批准不能归档新修订。终态逆转或未决报成功即失败 |
| V67-06 | verification_pending | F67-06 · 67-D/B `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryRebuild67Test.sourceChanged"` | A 运行时改删 B，另试在发送后删除 P、单纯切到 Q、固定卡 P。无效来源不得新发或写，单纯切换不改原目标。漂移或旧快照生效即失败 |
| V67-07 | verification_pending | F67-07 · 67-D/61A `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryRebuild67Test.readFailure"` | A 有效，B 分别为仅缓存缺项、合法空、持久缺失、严格读报错。四轮分母均为 2，首轮读到 B，末两轮可见失败。缩分母或混报空白即失败 |
| V67-08 | verification_pending | F67-08 · W023/67-C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryGovernance67Test.retireSpace"` | P、Q、默认空间及归属不明旧件。只处理获准删除 P 的确定归属快照，旧实例禁止写回，其他原样。残留误报成功或误删即失败 |
| V67-09 | verification_pending | F67-09 · 67-A `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.scanFailure"` | 服务解析、首空间标处理分别抛错，随后恢复。普通失败可见，健康空间有后续机会；取消终止。轮询消失或未知请求重发即失败 |
| V67-10 | verification_pending | F67-10 · 67-A/C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.replay"` | 双选同项、同文异时、重放待定、同文异合并源。重复只一份输入及创建活动，不同源分别核定，重复或串并即失败 |
| V67-11 | verification_pending | F67-11 · 67-A `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.deadline"` | 缓存 30 分钟目标后改 1 分钟，反向再试及轮中改值。重开前后以同一偏好目标为准，旧轮覆盖或不同步即失败 |
| V67-12 | verification_pending | 全链 · 67-A 至 D `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.restart" --tests "*ChatMemoryWindowPlannerTest" --tests "*ChatMemoryDateRangeTest" --tests "*MemoryAnalysisProtocolTest" --tests "*MemoryWriteAtomicityAndGovernanceTest"` | 重建第一窗后取消，提案已存清队前重开，租约 14/15 分钟及门槛 4/5，另测 23 小时日和 11 条长回合。已确认无重复效果、未决不猜测、合法上下文不推进，旧用例及新断言任何不符即失败。此处模拟重开，真机进程回收仍待独立现场核实 |

### 可核验源码摘录

#### F67-01 · processChatCandidateGroup 的覆盖下界

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:254-257`

```kotlin
                        coveredCandidateIds = candidates
                            .filter { it.triggerMessageTimestamp >= earliestCoveredTs }
                            .map { it.id }
                            .ifEmpty { listOf(candidates.maxBy { it.triggerMessageTimestamp }.id) }
```

判据只比较触发时间与取回下界，尚未检查最终分析历史。

#### F67-01 · DEFAULT_ANALYSIS_HISTORY_MESSAGE_COUNT

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:41-44`

```kotlin
object MemoryLibrary {
    private const val TAG = "MemoryLibrary"
    private const val DEFAULT_ANALYSIS_HISTORY_MESSAGE_COUNT = 10
    private val coroutineScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
```

自动调用没有显式扩展默认 10 条历史。重建显式传窗口长度，不能混算。

#### F67-01 · buildAnalysisMessage

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:922-926`

```kotlin
        val recentHistory = conversationHistory.takeLast(historyLimit)
        if (recentHistory.isNotEmpty()) {
            messageBuilder.appendLine(if (useEnglish) "History:" else context.getString(R.string.memory_analysis_history))
            recentHistory.forEachIndexed { index, (role, content) ->
                messageBuilder.appendLine("#${index + 1} $role: ${content.take(4000)}")
```

只有末尾历史进入该段提示词。问题和解答单列，验证时须一并扣除已表达的源。

#### F67-01 · saveMemoryNow 返回后的清队

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:316-321`

```kotlin
                profileIdOverride = profileId,
                sourceReference = "chat:$chatId"
            )
            repository.deleteCandidates(coveredCandidateIds)
            if (uncoveredCandidateIds.isNotEmpty()) {
                repository.markPending(uncoveredCandidateIds)
```

实际删除的是此前由时间窗判出的集合。未覆盖部分已有退回保护。

#### F67-02 · extractedEntities 中的 createMemory

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:650-654`

```kotlin
                        } else {
                            memory = runCatching {
                                memoryRepository.createMemory(
                                    title = safeTitle,
                                    content = safeContent,
```

实体走直接新增时另包了一层异常处理。审阅分支不经过此处。

#### F67-02 · saveMemory 的 getOrNull

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:658-662`

```kotlin
                                    origin = MemoryCognitivePolicy.ORIGIN_CHAT_EXTRACTED,
                                    evidenceRef = sourceReference,
                                )
                            }.getOrNull()
                        }
```

该处把创建异常折成空引用，外层重新抛错的逻辑因而可能根本没有接到异常。

#### F67-03 · enqueueProposal 的发布次序

`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:169-172`

```kotlin
        val updated = (listOf(proposal) + current).take(MAX_PROPOSALS)
        _proposals.value = updated
        persistLocked()
        proposal
```

先更新流，持久化没有返回可验证的提交结果。成功须以重开后的状态核实。

#### F67-03 · persistLocked 的替换失败分支

`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:308-313`

```kotlin
            if (!tmp.renameTo(storageFile)) {
                storageFile.writeText(payload, Charsets.UTF_8)
                tmp.delete()
            }
        }.onFailure { error ->
            AppLogger.w(TAG, "Failed to persist memory governance store: ${error.javaClass.simpleName}")
```

替换失败会直接写原文件，后续失败只记日志。旧件与候选的保全须同时核验。

#### F67-04 · enqueueProposal 的 take

`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:166-170`

```kotlin
        if (existingDuplicate != null) {
            return existingDuplicate
        }
        val updated = (listOf(proposal) + current).take(MAX_PROPOSALS)
        _proposals.value = updated
```

未命中重复时新项放在首位，截断前没有按解决状态选择可移除的项。

#### F67-04 · MAX_PROPOSALS

`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:319-321`

```kotlin
        private const val MAX_PROPOSALS = 200
        private const val MAX_ACTIVITIES = 300
        private const val MAX_REJECTED_FINGERPRINTS = 500
```

三个上限适用于不同集合。活动和拒绝指纹上限不能证明未决提案仍存在。

#### F67-05 · approveProposal 的前置判定

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:4159-4162`

```kotlin
        val proposal = requireNotNull(governanceStore.findProposal(proposalId)) { "待确认建议不存在" }
        require(proposal.status == MemoryProposalStatus.PENDING) { "该建议已被处理，请刷新" }

        val finalTitle = (overrideTitle ?: proposal.proposedTitle).trim()
```

批准前核过一次待定状态。后续写入和解决之间仍有等待区间。

#### F67-05 · markProposalResolved

`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:183-188`

```kotlin
        val updated = _proposals.value.map { item ->
            if (item.proposalId == proposalId) {
                val next = item.copy(
                    status = status,
                    resolvedAtMs = now,
                    committedMemoryUuid = committedMemoryUuid ?: item.committedMemoryUuid,
```

匹配 ID 后直接更新状态，需防止已过期或已拒绝的提案被旧批准覆盖。

#### F67-05 · createMemory 的事务内修订检查

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:3203-3208`

```kotlin
                if (aiOnly && oldTarget != null) {
                    requireAiAccess(oldTarget)
                    check(MemoryCognitivePolicy.revision(oldTarget) == preflightRevision) {
                        "REVISION_CONFLICT: re-read superseded entry."
                    }
                    check(oldTarget.updatedAt == preflightSupersededTarget?.updatedAt) { "REVISION_CONFLICT: re-read superseded entry." }
```

此处的版本保护带 aiOnly 条件。人工保留历史的替代不能直接借用该保护作证明。

#### F67-06 · rebuild 的 plannedChats

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:97-102`

```kotlin
            val plannedChats = selectedHistories.map { history ->
                PlannedChat(
                    history = history,
                    windows = ChatMemoryWindowPlanner.plan(
                        historyManager.loadChatMessages(history.id),
                        windowMessageCount,
```

所有选中聊天先取消息规划。前一个聊天执行时，后一个的来源仍可能变化。

#### F67-06 · saveMemoryWindowNow 的参数

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:156-161`

```kotlin
                            conversationHistory = conversationHistory,
                            content = content,
                            aiService = memoryService,
                            profileIdOverride = planned.memoryProfileId,
                            analysisHistoryLimit = window.messages.size,
                        )
```

目标空间与窗口长度来自旧计划，普通活动空间切换不会直接改写此参数。删除或撤回需另验。

#### F67-07 · rebuild 的 selectedHistories

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:91-95`

```kotlin
            _progress.value = Progress(status = Status.PREPARING, totalChats = chatIds.size)
            val historyManager = ChatHistoryManager.getInstance(application)
            val selectedHistories = historyManager.chatHistoriesFlow.first()
                .filter { it.id in chatIds }
            require(selectedHistories.isNotEmpty()) { "No selected chat history found" }
```

准备按勾选数起算，随后只对缓存交集建计划。严格读不会收到交集外的勾选项，必须独立核对分母。

#### F67-07 · rebuild 的完成计数

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:171-175`

```kotlin
                    completedWindows++
                    processedSourceMessages += window.sourceMessageCount
                }
                completedChats++
            }
```

聊天计数在窗口循环之后推进，空窗口集合也能推进。须核另一个聊天有窗时的混合结果。

#### F67-08 · deleteMemorySpace

`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:485-490`

```kotlin
            if (preferences[ACTIVE_MEMORY_SPACE_ID] == memorySpaceId) {
                preferences[ACTIVE_MEMORY_SPACE_ID] = DEFAULT_PROFILE_ID
            }
        }
        ObjectBoxManager.delete(context, memorySpaceId)
    }
```

移除偏好后交给对象库删除。该调用没有携带治理实例或独立目录。

#### F67-08 · ObjectBoxManager.delete

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:49-53`

```kotlin
                stores.remove(profileId)?.close() // 先关闭
                val dbName = if (profileId == "default") "objectbox" else "objectbox_$profileId"
                val dbDir = File(context.filesDir, dbName)
                if (dbDir.exists()) {
                    dbDir.deleteRecursively()
```

删除目标是对象库目录。此处仅用于核实边界，不要求改动兼容层。

#### F67-08 · MemoryGovernanceStore.forProfile

`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:326-330`

```kotlin
            val safeId = profileId.replace(Regex("[^a-zA-Z0-9._-]"), "_").ifBlank { "default" }
            val root = File(context.applicationContext.filesDir, "memory_governance/$safeId")
            val file = File(root, "governance.json")
            val cacheKey = file.absolutePath
            return instances.computeIfAbsent(cacheKey) { MemoryGovernanceStore(file) }
```

治理文件用另一目录并按绝对路径缓存。清掉对象库不能证明缓存和快照已退出。

#### F67-09 · MemoryAutoSaveScheduler.start

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:56-59`

```kotlin
                while (isActive) {
                    delay(LOOP_TICK_MS)
                    runOnce()
                }
```

循环直接调用 runOnce。若异常越过该层，本 Job 无法进入下一次 delay。

#### F67-09 · processChatCandidateGroup 的 markProcessing

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:215-218`

```kotlin
        val candidateIds = candidates.map { it.id }
        repository.markProcessing(candidateIds)

        try {
```

标处理在组内 try 之前，故只在组内处理异常不足以覆盖这一段。

#### F67-10 · enqueueSelectedUserMessages

`apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt:40-44`

```kotlin
        val normalizedTimestamps =
            triggerMessageTimestamps
                .filter { it > 0L }
                .distinct()
                .sorted()
```

distinct 只覆盖本次传入集合。另一批相同选择不会自动复用前一行。

#### F67-10 · enqueueProposal 的 existingDuplicate

`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:159-164`

```kotlin
            it.status == MemoryProposalStatus.PENDING &&
                ((proposal.evidenceFingerprint.isNotBlank() && it.evidenceFingerprint == proposal.evidenceFingerprint) ||
                    (it.action == proposal.action &&
                        it.targetUuid == proposal.targetUuid &&
                        it.proposedTitle.trim() == proposal.proposedTitle.trim() &&
                        it.proposedContent.trim() == proposal.proposedContent.trim()))
```

指纹不同仍有第二条等价路径，未比较合并源列表。相同标题与正文不足以确定这两组来源一致。

#### F67-10 · enqueueProposalSafely

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:418-423`

```kotlin
            fun enqueueProposalSafely(proposal: MemoryProposal): Boolean {
                val enqueued = governance.enqueueProposal(proposal) ?: return false
                governance.recordActivity(
                    MemoryActivityEvent(
                        type = MemoryActivityType.PROPOSAL_CREATED,
                        targetUuid = enqueued.targetUuid,
```

返回既有待定项也会进入记录活动的路径。不能只断言队列条数未增加。

#### F67-11 · saveAutoSaveIntervalMinutes

`apps/android/src/main/java/com/kiyori/data/preferences/MemorySearchSettingsPreferences.kt:96-101`

```kotlin
        searchPrefs.edit()
            .putInt(KEY_AUTO_SAVE_INTERVAL_MINUTES, normalized)
            .putLong(
                KEY_NEXT_AUTO_SAVE_RUN_AT_MS,
                System.currentTimeMillis() + normalized * 60_000L
            )
```

调整间隔会同时写新目标时间，调度和展示都应读取同一版本。

#### F67-11 · getOrInitNextRunAtMs

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:186-190`

```kotlin
        nextRunAtMsByProfileId[profileId]?.takeIf { it > 0L }?.let { return it }
        val preferences = MemorySearchSettingsPreferences(context, profileId)
        val persisted = preferences.loadNextAutoSaveRunAtMs().takeIf { it > 0L }
        val target = persisted ?: (nowMs + intervalMsForProfile(profileId))
        scheduleNextRun(profileId, target)
```

正值缓存直接返回，偏好新目标只有缓存未命中才会被读取。
