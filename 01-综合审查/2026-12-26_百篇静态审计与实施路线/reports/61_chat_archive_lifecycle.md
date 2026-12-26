---
id: "61"
wave: 12
title: "对话归档、回收站与历史还原"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/data/repository/", "apps/android/src/main/java/com/kiyori/data/audit/", "apps/android/src/main/java/com/kiyori/data/agent/", "apps/android/src/main/java/com/kiyori/platform/services/core/", "apps/android/src/main/java/com/kiyori/feature/chat/", "apps/android/src/main/java/com/kiyori/feature/settings/", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/", "apps/android/src/test/java/com/kiyori/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261218-full", "20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 2
verification_pending_items: 8
---

# 61 对话归档、回收站与历史还原

抽屉“还原”只翻转原对话的归档位。永久删除会移除 Room 中的对话及其受管后代。本题未找到可用于撤销永久删除的聊天回收站。普通 JSON 是可移植主对话快照，保不住原抽屉位置、项目关系或完整编队。优先阻止同 ID 覆写、半条历史落库和对已经还原的条目继续执行批量删除。

## 1. 审计目标、范围、前置基线与扫描方法

只读检查两个 main 的上述 HEAD。以 `git ls-files` 限定 `apps/android/src/` 下 3,891 个受跟踪 Kotlin 文件，再用 `git grep -l -E` 并集查找 `importChatHistoriesFromUri(`、`deleteChatsByCharacterCardBinding(`、`clearArchivedChatsAwait`、`archiveChatAwait`、`ChatMessageTimestampAllocator`、`selectChatHistoriesForExport`、`CurrentChatSelectionObserver`、`completeChatDeletion(` 八个字面锚点，左括号转义。命中 16 文件（main 10、compatibility 2、test 4），余 3,875 个未命中该式。再按 DAO、归档映射、调用方、确认和清理符号双向追读。未把未命中等同于无调用，也未对所有文件逐行审阅。全文数值不代表运行次数。

核对双方 `AGENTS.md`、产品 `CONTEXT.md`、报告库入口与目录、总索引及 46/48/50。依据 `docs/doc-src/contracts/ai_interaction.md:11-14` 的分组、部分完成、DataStore 比较和失效绑定规则，`docs/doc-src/contracts/ai_execution.md:582-585,603,626` 的主子隔离、归档和树删除，以及 `docs/doc-src/dev-core/AI_CONVERSATION_AUDIT.md:314-348` 的 v1–v4、历史重建、清理边界。只核对聊天操作及其引用，不覆盖 21 的数据库迁移、23 的全量恢复静默、29 的人工分支事件选集或文件管理器回收站。

- `20261218-full/CHAT-10` 指向创建时旧写法。当前 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1043-1067,1170-1198` 已读持久原选择、关闭提前写并使用比较交换。保留这条反证，另查角色清理写端。`SUB-05` 关注 Fork 读取，未借此推断归档内容缺失。
- `20261226-wave0-deadcode-arch-docs/SIZE-01` 及 `work/20261226-wave0-arch-deadcode-docs/plan.md:1738-1788` 已覆盖长文件拆分；`work/20261226-blueprint-b-arch-deadcode/blueprint.md:1478-1484` 管设置页导入符号迁移。此处按现有连接、锁和门面施工。旧 A、C、D、E 未提供本题持久化修复许可。
- 12 的 F12-02 → G090/W039 管跨成员读取失败，F12-01 → G089/W039 管扩展包反馈。19 的 F19-08/G150 管筛选位置，21 的 F21-06/G166 管取数成本，29 的 F29-03/G221/W030 管事件边界，15 的 F15-02/G114/W052 管可见期。下文只计导入提交、删除资格、持久选择和导出文件，成员视角只补验。遵守 `reports/50` 第 887、1037 行文件归属，具体见第 5 章。

## 2. 现状量化画像与热点分布

`rg -c '^'` 对五个指定生产文件逐个计行，共 5,168 行。下表亦定义下文短称，行号均锚定本次 HEAD。

| 短称与产品根相对路径 | 行数 | 核对热点 |
| --- | ---: | --- |
| H · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` | 4,827 | 386–743 流式导入，935–1036 写入，1292–1367 分组，2727–2797 树删除，3712–4082 文件进出，4629–4698 残留角色 |
| A · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatArchive.kt` | 232 | 8–17 类型与版本，21–134 双向元数据，137–232 变体 |
| T · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatMessageTimestampAllocator.kt` | 35 | 11–34 本进程新值及观察上界 |
| D · `apps/android/src/main/java/com/kiyori/data/repository/ChatDeletionCompletion.kt` | 23 | 9–22 拒绝、提交、清理异常、取消 |
| S · `apps/android/src/main/java/com/kiyori/data/repository/CurrentChatSelectionObserver.kt` | 51 | 23–48 初始值、有效空值、失败身份及重订阅 |

**入口与计数。** `apps/android/src/main/java/com/kiyori/feature/settings/components/BackupDialogs.kt:423-457,501-558` 实际列 4 个导出（JSON、Markdown、HTML、TXT）和 6 个导入（审计包、Operit、ChatGPT、ChatBox、Markdown、通用 JSON）。H:3847–3851 的 CSV 分支写 JSON，H:4129–4133 的 Claude 分支走通用转换器，均不能据此声称该对话框有对应独立选项。H:4024–4032 的 Operit 实际走流式解析，不经过 H:4084–4107 的旧字符串分支。H:1080–1081 有未锁定归档 ID 查询，主清空路径没有调用它。

**用例基线。** 在 `apps/android/src/test/java/com/kiyori/data/repository/` 下，`ChatHistoryManagerHardeningTest.kt:58-296`、`ChatDeletionCompletionTest.kt:14-59`、`CurrentChatSelectionObserverTest.kt:15-84`、`ChatHistoryExportContractTest.kt:9-38` 分别有 10、6、6、2 个 `@Test`，共 24 个声明。已有真实句柄失败、空会话流、取消、选择重试、源顺序与进度测试。另有 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoreTest.kt:356-361` 验证只选子项导出为空。所读用例未把下表跨进程次序和冲突组合跑通，本轮也没有执行任何用例。

| 操作及持久事实 | 重开后再次选择时的判据 | 受保护边界 |
| --- | --- | --- |
| 主抽屉归档、还原。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt:574-575,1047,1222,2277` 与 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt:1287-1288`，主接线走 VM | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:994-1009` 归档当前项选另一非归档主项或创建。还原不主动抢焦点。H:829–830 和 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatDao.kt:159-161` 只回读和改两列，再选原 ID 仍有原组及项目 | 允许手动打开归档。VM 先读 wasCurrent，切换期间改选及无候选时异步创建需实测，不能把返回 true 当成加载完成 |
| 单删或组删。H:1320–1367、2727–2797 | 子树预检锁定后才调用取消钩子，事务重查锁和后代，逆序删再清候选 payload 及所删 ID。`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:728-768,791-805` 观察列表和已读选择，缺项再查 Room 后才条件清空 | H:2688–2693 读取失败不当不存在。S 失败保留最后有效值。D 只在删除已提交、清理普通失败时抛专用异常。清理时被杀仍须检查残留，不能承诺自动补齐 |
| 新库导入普通主对话。H:126–136,307–314,3719–3728 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditArchiveMapper.kt:164-212` → A:56–90 保留原 ID、名称、组、父 ID、角色名和角色群 ID。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatHistory.kt:41-45` 缺省未归档、非子项。重开去最近找，不要求切入旧当前项 | 不携带原项目关系或整树。单选普通分支可能没有父项，`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt:2751-2755` 以 ID 查找可空父项。不得按同名猜父、补造委派或清掉缺失引用 |
| 角色失效后重新指派。`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt:754-765,784` → H:4167–4182,4549–4563 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatDao.kt:280-307` 卡按旧名、群按旧 ID，未绑定要求两列均空。重开核验新绑定，消息历史署名与审计不随之改写 | SQL 未按 isSubagent 隔离。H:2850–2864 创建成员继承绑定，`apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:338-359` 按 childChatId 另存父与根。核对受影响成员集合及同名卡，不把角色重指派当作重建谱系 |

## 3. 制度性与根因诊断

### 还原的冲突判定与真正的写入相隔过远

`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:262-266,991-1039` 已订阅列表，通常可减少空首帧。它无法将导入期间列表冻结成数据库约束。H:4012–4032 先取一次 `StateFlow.first()`，H:850–855 初始化为空。若同 ID 在取样后被别的提交写入，H:403–408 仍会放行。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatDao.kt:38-42` 实际是 Upsert 与按 ID 删除。`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:902-908,957-964,987-1009` 校验包和现有审计，拒绝发生在聊天保存后。H:414–425 随后可能删掉冲突行。若这行已有受管子项，普通按 ID 删除缺少 H:2761–2777 的后代处理，子表仅对 childChatId 有外键，需查根已失而子项仍隐藏的孤儿风险。这是条件路径，未观察到真实用户丢失。

H:501–542 按字段顺序要求先有类型与 1–4 的版本，版本 3、4 还要求非空审计。H:341–347 自产文件符合顺序，未承诺任意重排都兼容。ZIP 经 H:690–708,734–743 验身份并共用导入器。空消息在 H:396–400,449–453 跳过，`ChatImportResult.total` 在 H:4820–4826 只含新增及更新。v1/v2 无审计和旧数组支持更新，旧数组 H:559–569 直接读 ChatHistory。H:935–963 有变体约束，但 H:975–1001 先清旧行再校验。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:288-294` 同时清理步骤和执行。已有审计的旧 ID 经 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1524-1539` 快速返回，不能依赖重建纠正覆盖。保留无冲突的合法历史更新，禁止静默替换已具独立历史事实的对象。

### 同一时间、同一标题、同一选择是三种不同的身份问题

- `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatMessage.kt:13,46-47` 默认向 T 取新值，显式时间只推进上界。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/converter/GenericJsonConverter.kt:149-155,175-190` 保留输入 ID 和已有时间。H:4124–4127,4058–4073 有真实入口。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:19-26` 主键自增，联合索引未声明唯一。H:1030–1035 按时间折成变体表，导出映射第 152–155 行又按时间分组。重开后从窗口点删一条，`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1452-1463` 只传时间，H:1492–1537 写入消息删除事件并执行按时间删除，可能删除多行。不同会话同毫秒不构成本条冲突。
- H:3770–3788 对 Markdown 包内净化后同名的条目加序号。外层文件另按秒命名，H:3754–3765,3798–3843 的各格式都缺少排他占位。两个导出入口为上文备份页 933–951 行和 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:1890-1918`。同秒复用同一路径时，失败清理也会碰到上一次成功文件。
- 删除当前项由 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1320-1354,1383-1399,1431-1449` 先按角色或群筛选、排除子项和被删集合，取最近更新者，未显式排归档或对同一时间再排序。H:840–847 来自 ChatDao:18–20 按置顶和 displayOrder 排序的流。不能推定时间相同必然固定选中某个 ID，也不能断言归档不可看。当前项是将删根的后代时不会命中根 ID 等值分支，要分别核对 DataStore 清空、成员视角退出以及下次手选仍存主项。G090 已管读取失败，本题不新增成员读取结论。

### 批量入口丢失了单条操作保留的信息

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:2576-2591,2804-2828` 显示全部未锁归档数，搜索只过滤展示。清空经 VM 快照逐项执行。H:2755–2767 复核锁，不知道调用目的为“仍属归档”。若后项先被还原，队列仍持有旧 ID。VM:983–991 能识别已删但清理失败并移除待发项，1017–1021 外层却未消费结果。另一入口 H:4632,4681–4685 在删除前读投影、删除后无条件清键，既会错过新选入的后代，也可能擦掉已选的幸存对话。对照 H:1355–1359,2788–2792 已在 edit 内比较，具备原地收敛依据。

## 4. 发现清单（Findings）

| 编号 | 等级 | 路径、行段和符号 | 触发条件与影响 | 根因及现有保护缺口 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F61-01 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:402-425,850-855,4012-4032` consumeImportedChat；`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:957-964` importPortableAudit | 完整审计 JSON 或 ZIP 的同 ID 行在快照漏报或取样后出现，可能先覆写，随后因本地已有审计而连原行一起补偿删除 | 批内集合只能挡住已知 ID，保存和失败删除都未证明本次新建所有权 | 高 | R48-02/03/06，原审计、子树、锁定行均不可覆盖 |
| F61-02 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:429-437,965-1023,1030-1036` saveChatHistoryInternal；`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:288-294` deleteAllMessagesForChat | 无审计旧包同 ID 更新，遇重复变体索引、写入异常或中途退出，原正文、步骤、执行已清，新内容未完整入库。完整包保存阶段失败也早于补偿块 | 每 ID 互斥锁不提供回滚。局部清空有事务，整体替换无同一事务 | 高 | R48-03/05/06，保留合法旧格式更新与现有锁序 |
| F61-03 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:1030-1035,1492-1537,4058-4073` saveArchivedChat、deleteMessage；`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:317-325` deleteMessageByTimestamp | 一条导入历史有两条显式同时间消息，可能共享变体或重开后点删一条却删多条 | 进程内分配器只观察显式值，非唯一时间键被当成单条身份 | 中 | R48-05/06，禁改写历史时间、重排审计或加唯一索引清旧库 |
| F61-04 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1011-1023` clearArchivedChatsAwait；`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2737-2749,2755-2777` deleteChatHistory | 清空多条时后项已被其他操作还原，仍可能作为旧归档被永久删除，连同未锁后代消失 | 快照逐项传裸 ID，标准树删除复核锁及存在性，未带归档前提 | 高 | R48-02/06，不改变显式单删非归档项的能力 |
| F61-05 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:983-991,1011-1023` deleteChatHistoryAwait；`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:2816-2828` onClearArchived | 后代锁定返回 false、异常或已删后清理失败均可能只收到普通数量提示，已删未计数，未清理 payload 难以辨识。取消也被该层捕获 | runCatching 结果未消费，数量对只表达成功与根锁定，丢掉 D 的阶段信息。未认定父任务取消一定失效 | 中 | R48-03/06，取消传播，已提交项不可重删 |
| F61-06 | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt:664-689` 残留角色清理；`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4629-4635,4675-4685` deleteChatsByCharacterCardBinding | 读旧选择 A 后清理期间改选幸存 B，完成时可能抹掉 B。反向切到将删成员可能留下过期键，重开需纠正 | edit 外以投影预判。启动存在性检查能清无效 ID，不能找回被误清的 B，原正文仍在 | 低 | R48-02/03，只操作同一个当前选择键 |
| F61-07 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:317-329,3754-3765,3798-3843,3860-3869` writeExportFile、exportChatHistoriesToDownloadsInternal | 同秒同格式或时钟回拨重名时，新导出可截断旧备份，取消后可能删除最后一个成功副本 | 最终文件名只精确到秒，失败按路径删除，ZIP 内去重不保护外层 | 中 | R48-06/07，不覆盖、猜删、迁移旧备份 |
| F61-08 | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:997-1040` 导入确认；`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:523-544,4058-4081` 流式提交 | 前条成功后后条失败，或全部成功后存储统计刷新失败，页面仍可能报告导入失败。再次导入可能冲突或生成新 ID 重复项 | 已提交计数只在正常返回可见，统计刷新和提交共用 catch。全跳过原本单独按 total=0 判断 | 中 | R48-03/06，禁止自动重放或把未知标为成功 |

## 5. 分阶段打磨与重构方案

以下为候选工单，不是新增产品入口。按文件给唯一写者。表中协作由同一持有人合并调用点、夹具和依赖，其他工单只交约束。原有写锁先完成并重定位。以下测试文件均拟增，当前尚不存在。

| 工单与唯一持有人 | 互斥文件清单 | 交付与验收映射 |
| --- | --- | --- |
| 61A · W030 聊天仓储持有人 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt`、`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt`、`apps/android/src/test/java/com/kiyori/data/repository/ChatArchiveCommit61Test.kt`、`apps/android/src/test/java/com/kiyori/data/repository/ChatArchiveDeletion61Test.kt`、`apps/android/src/test/java/com/kiyori/data/repository/ChatExportCollision61Test.kt` | F61-01/02/03 → V61-01/02/03，F61-04/05/06 → V61-04/05/06，F61-07 → V61-07，F61-08 → V61-08 的仓储计数 |
| 61B · W052 聊天 VM 持有人 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/ArchivedBatchResult61Test.kt` | F61-04/05 → V61-04/05，串接 61A 和 61C，保留可见期接线 |
| 61C · 抽屉持有人，合并 F11-08、F19-08 的同文件后继 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt` | F61-04/05 → V61-04/05，沿用现有确认与反馈，不改筛选或辅助语义 |
| 61D · 备份及历史设置持有人，串行接 B 图迁移 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt`、`apps/android/src/test/java/com/kiyori/feature/settings/screens/ChatImportOutcome61Test.kt` | F61-05/06 → V61-05/06，F61-08 → V61-08。只消费状态，不直写 Room 或 DataStore |

### 阶段一 · 固定原始成员与身份

61A 先用合成 v1–v4、旧数组及 ZIP 确认字段缺省和原 ID。按单条历史构造 `prepare(history, variants)`，在构造时间映射之前校验消息时间唯一、变体正索引唯一、当前选择存在、角色允许。拒绝歧义并保留原文件，不擅自发新 ID。对已有重复时间的历史仍能读取；拟删除单条时在原变更事务内用现有 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:213-217` 同键查询验证恰好一行，否则阻断该项写入并走已有错误渠道。显式无变体旧消息保持既有基准版本规则。

61B/61C 固定确认所见全部归档主项的 `id + archivedAt`，含旧记录可空时间，搜索不缩小确认范围。将归档前提随操作传入，普通单删保持无前提。`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt` 的现有删除链必须继续负责停止与迁移选择。若需透传参数，仅由第 63 篇共用文件的唯一持有人串行合并兼容重载，本题不另写该路径，不改 1715 行群编排。避免用全局临时标记标识某次删除。

### 阶段二 · 让写入资格与数据一起提交

61A 对完整包在现有 audit owner 内复用 `importPortableAudit` 的验证、payload 回滚和锁序，通过内部回调在其唯一 Room 事务内做 `require(getChatById(id) == null) → writePrepared → verifyProjections → append`。旧签名保留。原 H:2802–2804 的锁序警告同样适用，禁止先开外层事务再回调审计。校验失败回滚自身，不再按 ID 盲删，payload 仍由既有引用检查处理。旧格式允许的更新在同一事务重读目标并验证身份与锁定、谱系、审计和在途状态。普通旧对话无冲突时保留更新语义；无从证明可覆盖则明确冲突。将元数据、删除旧投影、消息及变体写成同次提交。重建仍交原审计持有人，提交后重建失败单列部分完成，不以再次导入代替重建。

61A 在树锁内预检、停止任务前及事务最终删除前核对归档条件与后代锁，目标改变则停止该项。保留相同锁序，不把网络、服务等待或 DataStore 写放进 Room 事务。后代锁变化和已经还原都不算成功。H:4681 改为只按本次已删集合非空进入原 `edit`，事务内重新比较当前 ID 是否属于已删集合。沿用 H:2788–2792，不能从旧投影恢复 B 或新增第二份偏好。残留角色清理的钩子、载荷、偏好失败保留真实已提交阶段，分别尝试仍安全的独立清理，取消继续传播。

61A 在原目录按现有前缀、时间与后缀排他创建目标，重名仅为本次新文件依次加序号，独立持有本次文件句柄。写短文本和流式格式都用这一分配点，只有已取得所有权的候选才进入失败清理。无法证明所有权则停止并提示。不得先检查存在再按原名截断，也不得把历史文件纳入清理。与 `apps/android/src/main/java/com/kiyori/data/backup/BackupDirectoryStats.kt:64` 核对命名识别。

### 阶段三 · 接回反馈并核对重开

61B 按条映射 `Deleted / Rejected / CommittedCleanupFailed / FailedBeforeCommit`。取消先抛出，已提交部分移除相应待发项，未执行部分不续跑。61C 复用已有反馈展示已提交与未完成的差异，禁止将后代锁定都写成根锁定。不删除已还原项，不对清理错误展示重复删除确认。61D 对残留角色清理同样分离部分完成，导入按每条确认提交后再累计。当前条失败保留已完成数量，成功后的统计读取失败只报告刷新异常，取消继续抛，重进页面从 Room 复核。无全包驻内存要求。

**回滚。** 先停新增调用并排空本次写入，按 61D、61C、61B、61A 顺序撤消费者及内部实现。冲突和未知提交继续拒绝覆盖，禁止回到按裸 ID 补偿删除。只回退代码，不反向删除已成功导入项、清空选择或清理候选目录。发生持久差异保留证据，在已静默且经核验的匹配副本上复核，由原恢复负责人处理，不直接改用户库。

## 6. 兼容性、风险与红线核对表

| 约束 | 本题实施界线及停止条件 |
| --- | --- |
| R48-01/04/05 | 自有应用及辅助 APK 0.1.0/1、自有库 0.1.0，保留 com.kiyori 与 com.ai.assistance.operit、历史入口、偏好名和路径。compatibility 下模型、转换器与 DAO 只读。禁止改变 Parcelable、AIDL/JNI、协议、路由或安装身份 |
| R48-02/03 | Room 是持久事实，DataStore 持有全局选择，S 只投影，局部窗口不写全局。保护取消与未知提交，不能靠重发工具、重试删除、自动换 ID 或把异常折为空修复。共享载荷只在原引用核对后清理 |
| R48-06 | 保留旧格式、用户文件、旧库、恢复日志、ObjectBox 版本及 UID 备份。空项目、缺父、空归档或同名卡均不得推断身份。v1–v3 缺失用量为历史未记录，v4 保留覆盖语义；未证实可无损时停写，不改 schema 或制造回收站 |
| R48-04/07/08 | reader 不依赖 app，Nightmare 命名空间和原执行器不动，webtoapp:shell 独立，上游与来源锁只读，terminal 仅核父仓。保留离线能力、许可、双语 README 和历史证据，忽略的本机输入缺失不计问题 |
| R48-09/10 | 所有命令只供另行授权后执行。W030 与 W052 分别单写，63 只接共享委托路径。合并前核准行号、现有签名、旧图和受保护文件差异。新增持久状态、改历史协议或绕过树锁即停并撤该批 |

## 7. 防退化制度与自动化守卫设计

1. **按实际提交点断言。** 在现有 Room 测试环境用隔离文件库和合成内容，记录提交前后每个 ID 的消息键多重集、变体、步骤、执行、审计头与引用计数。设事务前和最终提交前两个可控挂起点，不靠固定等待。先跑非冲突导入保真，再注入同 ID 插入、非法变体、写失败及取消。任何旧行减少、非本次所有的 ID 被删、无根子项或孤立投影都阻断合并。
2. **强制第二次读取。** 一次操作后释放持有人并重开隔离副本，用新观察者先读 DataStore，再按 ID 选择，核对最近、归档、角色、项目和父子集合。UI 同名或旧 StateFlow 首值不是成功依据。持久化合成场景另在隔离设备完成真实进程重建，单元层关闭重开库不能替代进程死亡。成员视角沿 G090 的失败、空、切换三态，不给外部只读成员增加写权限。
3. **校验批量守恒。** 对确认时根集合，逐项区分已删且清理成功、已删清理未完、锁定或资格变化、提交前失败、未处理。五组互斥并覆盖原集合，后代计入单独删除集合。核对 UI 不对前两种已确认删除结果开放重删。两个根共享 payload 时先删其一保留正文，末次引用清理失败保留可核状态。只记录合成标号、阶段与计数，禁日志输出用户正文、路径、角色或凭据。
4. **文件与契约双检。** 临时隔离目录预置同名已完成导出，冻结时钟并交错两个调用，核原字节、可解析性和失败残留归属。快照比对格式版本、导入对话框选项和受保护路径；禁用仅按文本出现 `CSV`、`CLAUDE` 或“还原”就判入口可达的检查。失配退回对应工单，不以修改旧证据消警。

## 8. 后续实测与 `verification_pending` 清单

共 8 项，均未执行。共同前提为产品根 `settings.gradle.kts:26,43` 指向 `:app`，在另获授权的 Windows 环境备齐锁定 JDK、SDK、Gradle 输入与离线依赖，先实现第 5 章同名拟增测试，按行串行执行。`*61Test` 均尚不存在。涉及重建的行另需隔离设备、同一构建及合成库，完成操作后退出并终止测试进程，从原入口重开，再手选目标和幸存项；不得操作真实用户安装。设备不可用、筛选零用例、无可核输出均维持待验。

| 编号 | 状态 | 前提、映射和建议命令 | 样本与通过标准 | 失败标准 |
| --- | --- | --- | --- | --- |
| V61-01 | verification_pending | F61-01 → 61A，双提交屏障。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveCommit61Test*collision*"` | v3、v4、ZIP 分别在取样前、后出现同 ID 已审计根和锁定子项，另有同名异 ID 对照。冲突不改原树，独立项成功，重开能选原根及原编队 | 旧行被改删、后代无根、复用现有审计或手选空壳 |
| V61-02 | verification_pending | F61-02 → 61A，开启分步写入故障。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveCommit61Test*atomic*" --tests "*ChatHistoryManagerHardeningTest"` | 旧数组、v1/v2 合法更新，重复变体、缺所选变体、清行后取消和写失败。重开仅见完整新集或未变旧集，旧用量未知，历史重建不重复。空条按跳过计 | 剩下空头、半套消息、旧步骤消失、失败被计为成功 |
| V61-03 | verification_pending | F61-03 → 61A，准备既存重复键副本。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveCommit61Test*timestamp*"` | 一会话两条同毫秒、两会话同毫秒、显式时间与后续新值、变体不同。歧义写前拒绝，旧重复行可读且单删受阻，不同会话可独立删。重开再选对照项核原文 | 点删一条影响其他行、时间被静默重写、变体串用 |
| V61-04 | verification_pending | F61-04 → 61A/B/C，在首项挂起。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveDeletion61Test*eligibility*" --tests "*SubagentCoreTest"` | 两归档主项，第二项先还原、再次归档或新增锁定后代。按确认时身份复核，普通还原后重开在原组和项目可选，锁定树不删。另验手动单删活动项、同名同更新时间及当前在子项情况下的重选 | 把已还原项或新一代归档删掉、自动替代选中子项、已删项仍被加载 |
| V61-05 | verification_pending | F61-05 → 61A/B/C/D，注入清理失败。`./gradlew.bat :app:testDebugUnitTest --tests "*ArchivedBatchResult61Test" --tests "*ChatDeletionCompletionTest"` | 后代锁定、回调异常、共享 payload、偏好清理异常、取消各一次。按第 7 章计数，已删撤待发，清理错误可辨，重开没有重复删除或重建已删对话 | 锁定或部分完成变普通成功、取消被吞、重删或误清共享内容 |
| V61-06 | verification_pending | F61-06 → 61A/D，独立偏好与受控观察流。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveDeletion61Test*selection*" --tests "*CurrentChatSelectionObserverTest"` | 清残留卡 A 时切 B、反向切入将删子项、初读失败后显式重试。重开保留 B，删除集合内才清；另将缺失角色群重指派后核原 ID、同名异群、子项及署名 | 新选择丢失、误写全局、不相关成员被重定位或失败被判不存在 |
| V61-07 | verification_pending | F61-07 → 61A，隔离目录与固定秒值。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatExportCollision61Test" --tests "*ChatHistoryExportContractTest"` | JSON、Markdown ZIP、HTML、TXT 双入口同秒，标题净化后同名，中途失败与取消。旧文件逐字节不变，成功导出独立可读，JSON 在新库重开可选主项，ZIP 内无重复名 | 原备份被截断、清理误删、两个成功结果指向同一文件或子项被平铺 |
| V61-08 | verification_pending | F61-08 → 61A/D，可控统计读取。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatImportOutcome61Test"` | 两条中第二条失败、全部成功后刷新抛错、全跳过、取消。区分已提交、未提交、刷新失败，重进设置按实际 ID 对数，再选已提交项，未自动重导 | 完整成功报导入失败、已提交项被重放、空包报新增或取消被吞 |

### 可核验源码摘录

#### F61-01 · consumeImportedChat 检查采样集合

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:403-408`

```kotlin
                val existed = existingIds.contains(archivedChat.id)
                if (auditArchive != null) {
                    require(!existed) {
                        "带完整审计的 v3 对话不能覆盖同 ID 现有对话：${archivedChat.id}"
                    }
                    saveArchivedChat(archivedChat)
```

条件取决于是否携带审计，提示里的 v3 也适用于 v4。已有集合不等价于事务内证明该 ID 仍空闲。

#### F61-01 · consumeImportedChat 的失败补偿

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:416-419`

```kotlin
                        withContext(NonCancellable) {
                            try {
                                chatDao.deleteChat(archivedChat.id)
                                conversationAuditRepository.cleanupUnreferencedPayloads()
```

审计写入失败会按 ID 进行补偿。若前面命中已存行，这里未验证该行是否属于这次新建。

#### F61-02 · saveChatHistoryInternal 的替换次序

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:975-979`

```kotlin
                chatDao.insertChat(chatEntity)

                // 先删除该聊天的所有现有消息
                messageDao.deleteAllMessagesForChat(chatEntity.id)
                messageVariantDao.deleteAllVariantsForChat(chatEntity.id)
```

实体及旧行已先处理，变体校验还在后面。验收应在校验和写入两个位置分别失败，再从新连接读回旧集。

#### F61-03 · saveArchivedChat 的变体索引

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:1031-1034`

```kotlin
        val variantsByTimestamp =
            history.messages.associate { archivedMessage ->
                archivedMessage.baseMessage.timestamp to archivedMessage.variants
            }
```

同会话内相同时间的两组变体只会留下一组映射。歧义须在此转换前检出。

#### F61-03 · MessageDao.deleteMessageRowByTimestamp

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:317-318`

```kotlin
    @Query("DELETE FROM messages WHERE chatId = :chatId AND timestamp = :timestamp")
    suspend fun deleteMessageRowByTimestamp(chatId: String, timestamp: Long)
```

谓词没有自增主键条件。历史库有重复键时，调用方要先证明目标唯一，兼容 DAO 保持只读。

#### F61-04 · clearArchivedChatsAwait 的候选快照

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1012-1016`

```kotlin
        val archivedAll = chatHistories.value.filter { it.archived && !it.isSubagent }
        val lockedCount = archivedAll.count { it.locked }
        var deletedCount = 0
        for (chat in archivedAll) {
            if (chat.locked) continue
```

主项和归档过滤发生在循环前。后项在等待期间被还原时，旧列表无法证明它仍符合清空条件。

#### F61-04 · deleteChatHistory 的最终根检查

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2757-2760`

```kotlin
                            val chat = chatDao.getChatById(chatId)
                            if (chat == null || chat.locked) return@withTransaction false
                            val latestSelf = sessionDao.getByChildChatId(chatId)
                            val latestRootId = latestSelf?.rootChatId ?: chatId
```

标准删除会重读根和谱系。仅清空归档操作需要在这里额外比较确认时的归档资格。

#### F61-05 · clearArchivedChatsAwait 的逐条结果

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1017-1022`

```kotlin
            runCatching {
                if (deleteChatHistoryAwait(chat.id)) {
                    deletedCount++
                }
            }
        }
```

此处没有消费失败结果，无法区分事务拒绝与已删后清理异常。验收需核对已删集合及取消传播。

#### F61-05 · completeChatDeletion 的部分完成信号

`apps/android/src/main/java/com/kiyori/data/repository/ChatDeletionCompletion.kt:16-20`

```kotlin
    } catch (cancelled: CancellationException) {
        throw cancelled
    } catch (failure: Exception) {
        // 不附带原始message/cause，避免兼容调用方记录清理异常时泄露存储细节。
        throw ChatDeletionCleanupException(failure.javaClass.simpleName)
```

单项清理已有脱敏异常和独立取消分支。批量路径应将普通清理异常计入已提交并保留差异。

#### F61-06 · deleteChatsByCharacterCardBinding 的选择清理

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4681-4685`

```kotlin
                if (currentChatId != null && currentChatId in deletedIds) {
                    context.currentChatIdDataStore.edit { preferences ->
                        preferences.remove(PreferencesKeys.CURRENT_CHAT_ID)
                    }
                }
```

旧选择在 edit 之前比较。对照单删路径，必须在 edit 内读取并比较最新 ID。

#### F61-07 · exportChatHistoriesToDownloadsInternal 的秒级名称

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3756-3757`

```kotlin
                val dateFormat = SimpleDateFormat("yyyy-MM-dd_HH-mm-ss", Locale.getDefault())
                val timestamp = dateFormat.format(Date())
```

时钟同秒会给出相同时间部分。独立导出须分别取得文件所有权。

#### F61-07 · ExportFormat.JSON 的失败清理目标

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3798-3801`

```kotlin
                    ExportFormat.JSON -> {
                        val file = File(exportDir, "chat_backup_$timestamp.json")
                        pendingExportFile = file
                        exportOperitArchiveJsonStream(file, chatHistoriesBasic)
```

尚未写入就把由名称拼出的路径标成待清理文件。验收需同时保住旧成功副本和新导出的独立结果。

#### F61-08 · ChatBackupSettingsScreen 的统计刷新

`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:1032-1037`

```kotlin
                            conversationAuditStorageSummary = conversationAuditRepository.getStorageSummary()
                        } catch (cancelled: CancellationException) {
                            throw cancelled
                        } catch (e: Exception) {
                            AppLogger.e("ChatBackupSettings", "Chat import failed", e)
                            operationState = ChatHistoryOperation.FAILED
```

统计查询失败也进入导入错误分支。已有导入回执时应保留提交事实，只标明统计未刷新。
