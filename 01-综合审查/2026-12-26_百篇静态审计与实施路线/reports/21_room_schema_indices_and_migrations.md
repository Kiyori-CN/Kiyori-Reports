---
id: "21"
wave: 5
title: "Room 数据库（`:app`/`:reader`/`:webtoapp`）索引、查询与全链迁移审计"
category: "数据库、备份容灾、缓存治理与网络底座"
scope: ["apps/android/src/main", "apps/android/src/compatibility", "libraries/reader/app", "libraries/webtoapp", "tools/webtoapp/integration.py"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-blueprint-c-docs-standard"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 3
verification_pending_items: 8
---

# 21 Room 数据库（`:app`/`:reader`/`:webtoapp`）索引、查询与全链迁移审计

优先保住升级前后的行和关系，再处理批量读放大，最后以真实查询计划决定是否增加索引。主库 36 条升级边齐全，阅读库有一处历史起点缺口。阅读目录替换和网页打包分类删除都有能在中途分开提交的调用链。

导航　[范围](#s1) · [清单及迁移矩阵](#s2) · [根因](#s3) · [发现](#s4) · [工单](#s5) · [兼容](#s6) · [守卫](#s7) · [验收](#s8)

<a id="s1"></a>

## 1. 审计目标、范围、前置基线与扫描方法

- 仅以 `F:\Project\Kiyori` 为产品路径基准，前置报告路径相对 `F:\Project\Kiyori-Reports`。核对双方 AGENTS、产品 `CONTEXT.md:32–36、69`、`docs/doc-src/contracts/ai_execution.md:549、593、626–636`、`docs/doc-src/contracts/legado_md3_reading.md:106–108`、`docs/doc-src/contracts/webtoapp_packaging.md:6–8、15–21`。本轮仅交接静态审计稿，不改产品、不提交、不执行项目脚本或任何测试。
- 表 21 无指定前置。交叉核过 `04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md:3`、`work/20261226-wave0-arch-deadcode-docs/plan.md:114`、`10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.md:66`、`work/20261226-blueprint-c-docs/blueprint.md:25`。契约“当前为 33”纠偏已归 C1-02。本篇只新增注册图、字段与数据断言、实际调用边界和索引决策。ObjectBox、题库双 SQLite 和整包恢复日志分属其他专题。
- `settings.gradle.kts:52–57` 对照 `apps/android/build.gradle.kts:615–622`、`libraries/reader/app/build.gradle.kts:66–73`、`libraries/webtoapp/build.gradle.kts:11–18、34–39`。生产源码按 app 的 main + compatibility、阅读 main + comic、网页打包 upstream/app/src/main + src/main 取 Kotlin/Java 并集。网页打包按生成输入计数，另静态核对集成替换，不把上游测试、独立 shell、未生成输出混入分母。
- 用 rg 枚举 `^import androidx\.room\.`、`^\s*@Dao\b`，只在 DAO 文件统计 `@(get:)?Query\s*\(`，包括阅读的 67 个 getter 和 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppUsageStatsDao.kt:81` 同行注解，排除ChatHistoryManager 的注释。再看 WHERE、排序、LIMIT、事务和调用方。索引、外键按 Room 导入文件中的 `Index(`、`ForeignKey(` 计，实体按数据库注册清单，快照按文件名核版本区间并抽查 JSON 内版本及结构。静态语句数不等于执行次数。未跑 SQLite、Room 编译器或采样设备，无法凭源码判定实际索引选择、调用频率和耗时。

<a id="s2"></a>

## 2. 现状量化画像与热点分布

### 2.1 三库分母

按下表口径共 161 个 Room 导入文件、100 个注册实体、65 个 DAO 文件、931 条查询注解。

| 模块及 schema | Room 导入文件 | 注册实体 / DAO 文件 | Query / RawQuery | DAO Transaction 命中 / 文件 | Index / ForeignKey | withTransaction / runInTransaction 块 | 版本快照 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| app 37 | 33 | 31 / 14 | 280 / 0 | 24 / 4 | 66 / 32 | 45 / 0 | 0，关闭导出 |
| reader 133 | 117 | 65 / 48 | 606 / 0 | 27 / 11 | 75 / 3 | 28 / 12 | 1–133 共 133，另注册一视图 |
| webtoapp 47 | 11 | 4 / 3 | 45 / 0 | 2 / 1 | 10 / 2 | 2 / 0 | 上游 36–47 共 12，宿主生成另存 |

事务块按方法名后接空白和左花括号匹配。app 的 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/CharacterCard.kt:41`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/PromptTag.kt:9` 也标注 Entity，却未列入 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:56–89`，不计入 31 表，也不据此认定无用。阅读与打包的末版快照实体索引/外键合计分别为 75/3、10/2，与源码数量相符。app 的 72 处建索引 SQL 含历史退役表和重建前旧索引，不能当作 37 版二级索引数。

| 模块 | DAO 内 ORDER BY / LIKE / JOIN 词次 | 调用样本命中 / 文件 | 查询声明热点与调用锚点 |
| --- | --- | --- | --- |
| app | 87 / 1 / 19 | 320 / 9 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatDao.kt:19` 59 条，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:61`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt:94` 各 35 条。样本含 chatDao.getChatById 41、sessionDao.getByRootChatId 11 |
| reader | 227 / 147 / 10 | 900 / 119 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:135` 94 条，`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookSourceDao.kt:23` 53 条、`libraries/reader/app/src/main/java/io/legado/app/data/dao/ReadRecordDao.kt:18` 49 条。bookDao.getBook 68、bookChapterDao.getChapter 33，含重载 |
| webtoapp | 16 / 5 / 1 | 40 / 2 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppUsageStatsDao.kt:15` 21 条，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/dao/WebAppDao.kt:33` 20 条，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/dao/AppCategoryDao.kt:10` 4 条。webAppDao.getWebAppById 3 |

样本按生产 Kotlin `\b\w+Dao\.\w+\s*\(` 文本统计，可含注释，遗漏 dao 别名、链式调用等。补查取 DAO 的 `\.\w+Dao\(\)`，主库 91 处 / 21 文件、打包 11 / 3，阅读属性 `appDb` 的 DAO 属性 按 `\bappDb\.\w+Dao\b` 有 660 / 90。各口径有重叠，不能相加。以下按具体路径判断。

### 2.2 查询与复合索引核对

| 入口及消费者 | 谓词和索引前缀 | 判断与反证 |
| --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:838–851、1097–1098、1763` 的聊天流、追加 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatDao.kt:19–28、240–252` 全表或父对话筛选后 pinned 降、displayOrder 升，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatEntity.kt:10–18` 只有 id 主键。消息 MAX(orderIndex) 见 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:260–261` | 现有 messages(chatId,timestamp) 仅覆盖 MAX 的 chatId。先对照 (chatId,orderIndex) 及 chats(pinned DESC,displayOrder ASC)；后者不能同时优先过滤 parentChatId。全实体 Flow 仍会物化所有行 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatContentDao.kt:122–180、318–350、420` 正文窗口 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:9–19` 的 (chatId,timestamp) 对齐时间窗和正反排序。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageVariantEntity.kt:18–20` 有 (chatId,messageTimestamp,variantIndex) 唯一键 | 深 OFFSET 和 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:346` 包含匹配要单测，普通前缀索引无法解决前置通配。保留同时间戳多消息、正文分片和 998 个时间戳一批的上限，`apps/android/src/test/java/com/kiyori/data/dao/ChatContentDaoBatchTest.kt:15–34` 覆盖边界。删除、截断、清空已在 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:289–325` 同步清步骤及执行记录 |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:788、1704` 事件页与近期事件 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt:75–121` 对照 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ConversationAuditEntities.kt:66–72`。单会话按序号倒排有 (chatId,sequenceNumber) 唯一键。可空游标 OR、终态 variantIndex 或 NULL、跨会话 IN 后按 occurredAt 和 sequenceNumber 倒排各有额外条件 | 单会话不重复建索引。测试分开首屏和续页。即使新增 (chatId,occurredAt,sequenceNumber)，多 chatId 全局归并仍要验证。现有 limit 限在 1–500 |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:2340、2349` 取直接成员 | `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:349–352、447–454、832–837` 根查询有 (rootChatId,createdAt)，父查询只有 parentChatId，无法同时提供时间顺序。步骤 `apps/android/src/main/java/com/kiyori/data/agent/ConversationTurnStepStore.kt:38–39、88–102` 命中 (chatId,triggerMessageTimestamp,stepIndex)，尾部 startedAt 未同列 | 先看同父宽度、步骤并列数。权限继承逐层读取第 796–811 行，不能用旧快照跳过校验。用量已在第 856–861 行按 500 分块 |
| `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:135、334、747–755、801` 书架 | `libraries/reader/app/src/main/java/io/legado/app/data/entities/Book.kt:34–45` 的 bookUrl 主键、(name,author)、durChapterTime 各对应精确、书名作者及时间。group 按位与不具普通等值前缀 | `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:30–40` 主键 (url,bookUrl)，另有 bookUrl 和唯一 (bookUrl,index)，删除书籍级联章节。可支持 `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookChapterDao.kt:14–43` 范围及排序，标题包含匹配、卷计数仍有剩余条件 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:48–51` 两种列表，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt:22–31` 启动候选 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/WebApp.kt:46–53` 有 updatedAt、categoryId、isActivated、(appType,url)、(appType,iconPath,url)。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/dao/WebAppDao.kt:36–72、128、149–152` 摘要排序对齐 updatedAt，启动候选可先约束类型和空图标，URL 前缀依赖 LIKE 与排序规则，末尾 updatedAt 不能由该复合键保证 | 摘要已有轻投影，不能把两个 Flow 声明当成同时订阅。激活过滤 + 时间排序只见两个单列。名称和 URL 子串搜索不承诺 B 树加速。第 88–100、167–171 行已用 DAO 事务保发布身份及批量排序，排序仍逐行 UPDATE |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppUsageStatsDao.kt:15–24、67–80` | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppUsageStats.kt:12–21、56–64` 使用统计有 appId 唯一、lastUsedAt、launchCount，健康记录只有独立 appId、checkedAt | totalUsageMs 排名和单应用最近健康记录纳入计划对照，后者候选 (appId,checkedAt)。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/dao/AppCategoryDao.kt:10` 分类排序无对应组合，先核小表规模 |
### 2.3 主库逐边台账与回归断言

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91、1402–1441` 中 CURRENT_SCHEMA_VERSION 为 37，ALL_MIGRATIONS 按 1→2 至 36→37 注册，每条构造参数、符号与注册项一一对应。以下每行均给出定义起点，注册行号为 1404 加起始版本。所有行的断言均待执行，涉及退役表的断言仅在相应中间版本检查。

| 边及符号 | 定义 | 迁移动作与逐边验收重点 |
| --- | --- | --- |
| 1→2 `MIGRATION_1_2` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:125` | 建 chats 与 messages，输入输出默认 0，消息 chatId 索引及删对话级联，核已有同名表结构 |
| 2→3 `MIGRATION_2_3` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1315` | chats.group 可空，旧行保 NULL |
| 3→4 `MIGRATION_3_4` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1324` | displayOrder 非空默认 0，旧行回填 updatedAt |
| 4→5 `MIGRATION_4_5` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1336` | workspace 可空，不合成路径 |
| 5→6 `MIGRATION_5_6` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1345` | currentWindowSize 默认 0，复核预存同名列 |
| 6→7 `MIGRATION_6_7` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1358` | messages.roleName 默认空串 |
| 7→8 `MIGRATION_7_8` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1367` | parentChatId 与 characterCardName 可空，不设谱系外键 |
| 8→9 `MIGRATION_8_9` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1378` | messages.provider、modelName 默认空串 |
| 9→10 `MIGRATION_9_10` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1389` | locked 默认 0，检查异常传播 |
| 10→11 `MIGRATION_10_11` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:165` | workspaceEnv 可空，检查部分升级 |
| 11→12 `MIGRATION_11_12` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:178` | characterGroupId 可空，保原角色 |
| 12→13 `MIGRATION_12_13` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:190` | messages 三个 token 字段和 sentAt、outputDurationMs、waitDurationMs 均默认 0 |
| 13→14 `MIGRATION_13_14` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:220` | 退役 problem_records，验证聊天不变 |
| 14→15 `MIGRATION_14_15` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:227` | selectedVariantIndex 默认 0，建 message_variants，文本空串、计量 0、chatId 级联，三列唯一，旧消息不凭空生成变体 |
| 15→16 `MIGRATION_15_16` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:263` | displayMode 默认 NORMAL |
| 16→17 `MIGRATION_16_17` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:272` | 非唯一 (chatId,timestamp)，保留重复时间戳 |
| 17→18 `MIGRATION_17_18` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:281` | isFavorite 默认 0 |
| 18→19 `MIGRATION_18_19` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:290` | messages 和 message_variants 的 completedAt 默认 0 |
| 19→20 `MIGRATION_19_20` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:302` | pinned 默认 0 |
| 20→21 `MIGRATION_20_21` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:309` | 新增执行、事件、消息状态、工具账本四表，核聊天及 execution 级联、远端与本地序号唯一约束 |
| 21→22 `MIGRATION_21_22` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:442` | 新增审计头、事件、载荷、关联、修订、投影、封印七表，按有无执行回填 PARTIAL/BASIC，序号计数 0，校验 payload RESTRICT 与事件级联 |
| 22→23 `MIGRATION_22_23` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:679` | chats、messages、message_variants 各加 9 个 provider 计量列，全部默认 0 |
| 23→24 `MIGRATION_23_24` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:705` | 三表追加缓存分母默认 0，旧 providerCacheMetricRequestCount 归零，不伪造命中率 |
| 24→25 `MIGRATION_24_25` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:722` | 三表各加推理与缓存写入覆盖计数，默认 0 表示未知，不反推 |
| 25→26 `MIGRATION_25_26` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:734` | 账本三项身份空串、attempt 0，旧 RUNNING 转 UNKNOWN 与 TOOL_OWNER_RESTARTED、attempt 1，禁止重发 |
| 26→27 `MIGRATION_26_27` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1301` | agent_tasks 引用 chats 级联，查 (chatId,updatedAt) |
| 27→28 `MIGRATION_27_28` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1279` | 建项目与聊天关联，项目删除 NO ACTION、聊天删除级联，旧任务 projectId 可空 |
| 28→29 `MIGRATION_28_29` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1260` | 加 workspaceSource、资料表和时间索引，资料依附关联级联，项目端 NO ACTION |
| 29→30 `MIGRATION_29_30` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1235` | searchGoal 可空，按 rowid 32 行一批，超过 1 MiB 或异常 checkpoint 不造值 |
| 30→31 `MIGRATION_30_31` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:746` | 退役旧任务及资料，instructions 转 description，createdAt 取 updatedAt，重建项目与关联，归一去重路径，新增 folders、goals、tasks。核关联双端级联和无路径、超 24 路径样本 |
| 31→32 `MIGRATION_31_32` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:872` | archived、planModeEnabled 默认 0，archivedAt 默认 NULL |
| 32→33 `MIGRATION_32_33` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:880` | 两个子智能体标记默认 0，sessions 只对 childChatId 级联，父、根、根时间、状态四索引 |
| 33→34 `MIGRATION_33_34` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:920` | 权限默认 workspace_write，旧只读转 read_only，审批 inherit，两清单可空，建 turn_steps 并核计数 0、聊天级联 |
| 34→35 `MIGRATION_34_35` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:976` | bindings、runs、items、actions 逐层级联，bindingId 及 runId+ordinal 唯一，nextOrdinal、attempt 为 0 |
| 35→36 `MIGRATION_35_36` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1053` | runs 的 localCommitId 可空、projectionRevision 为 0、deliveryState 为 LEGACY_UNKNOWN。artifacts 按 runId 级联，三列唯一 |
| 36→37 `MIGRATION_36_37` | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1093` | 消息及变体 contentRevision 为 0，新建 roots、targets、objects、links、operations，revision/generation 初始 1，状态分别核 ACTIVE、ACTIVE、STAGING、PUBLISHED，target/object 随聊天、link 随 object 级联，roots/operations 不臆造外键 |
迁移有两处重要反证。

1. `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1448–1457、1487–1493、1498–1521` 的 validateStagedRoomMigrationCopy 和 getDatabase 共用迁移数组，正式库有维护锁、恢复检查和同步内二次判空。探针逐表查部分外键，`apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:470–539、562` 还校验完整性、user_version、身份与必需表，33 及以上有全库外键检查。第 554–562 行仅在 context 非空时复制库与可用 WAL 并调用 Room 探针。不能把 1→2 建表当作恢复器接受缺 chats/messages 的 v1 输入。升级前外键检查也无法证明升级后每条旧关联仍在。
2. 测试目录按直接调用 `AppDatabase.MIGRATION_*.migrate` 加 `ALL_MIGRATIONS.single` 反查到 **11/36** 条边。20→24 分别见 `apps/android/src/androidTest/java/com/kiyori/data/db/AppDatabaseProviderExecutionMigrationAndroidTest.kt:78`、`apps/android/src/androidTest/java/com/kiyori/data/db/AppDatabaseMigration21To22AndroidTest.kt:95`、`apps/android/src/androidTest/java/com/kiyori/data/db/AppDatabaseMigration22To23AndroidTest.kt:88`、`apps/android/src/androidTest/java/com/kiyori/data/db/AppDatabaseMigration23To24AndroidTest.kt:99`。24→25 的 `apps/android/src/test/java/com/kiyori/data/db/AppDatabaseUsageCoverageMigrationTest.kt:15–24` 检查 SQL 字符串，25→26 见 `apps/android/src/test/java/com/kiyori/data/db/AppDatabaseToolCoordinatorMigrationTest.kt:26`。30→31、32→33、33→34 见 `apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt:461、471、579`，35→36、36→37 见 `apps/android/src/test/java/com/kiyori/data/engines/RunJournalCrashAndMigrationTest.kt:111` 和 `apps/android/src/test/java/com/kiyori/data/engines/MessageTargetOwnershipTest.kt:81`。剩余 25 条未命中该口径，不能据此排除其他间接覆盖。未找到以所有起点打开正式配置至 37 的测试。

### 2.4 另两库注册和导出

- 阅读 `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:129–141、164–283` 加 `libraries/reader/app/src/main/java/io/legado/app/data/DatabaseMigrations.kt:13–25` 有 39 条手工、84 条自动，82→83 重叠，去重后 122 条。手工为 10→15 连续、15→17、17→43 连续、82→83、98→99、99→100、102→103、123→124、124→125、127→128。自动为 43→98、100→102、103→123、125→127、128→133 各段连续。1–9 进入既有破坏式回退许可清单，参数 false 不能理解为禁用回退。10–132 中仅 16 无出边。快照 `libraries/reader/app/schemas/io.legado.app.data.AppDatabase/16.json:4–5` 和 `libraries/reader/app/schemas/io.legado.app.data.AppDatabase/17.json:4–5` 身份相同，仍需按版本找路径。未证明历史上有安装实际从 16 升级。
- 阅读手工边中的重点见 `libraries/reader/app/src/main/java/io/legado/app/data/DatabaseMigrations.kt:36、124、378、566、599、611、730、820`。按顺序核正则分组树、readRecord 建表、阅读记录重建、目录规则默认空卷规则、字号偏移 0、设备分区归并、123 两种列集补齐、偏移拆列。82→83 应用有数据的样本验证手工转换确被选中。导出目录见 `libraries/reader/app/build.gradle.kts:180`。
- 打包 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/database/AppDatabase.kt:20–29、83–90、130–159、1352–1396` 共 41 项，8/9/10/11 各到 12，10/11 另直达 13，12→47 的 35 条相邻边连续。旧起点跳边与分步边均要核列。45→46 用 addHomeSortIndex 按 updatedAt、id 双降序编号，第 1070–1073、1402–1409 行。46→47 第 1095–1156 行重建并保留 homeSortIndex 默认 0、重建五索引，核对 `libraries/webtoapp/upstream/app/schemas/com.webtoapp.data.database.AppDatabase/47.json:257–305、447、539`。第 51–62 行替表还须核对级联统计子表，第 64–81 行通用加列捕获 Exception 后仅告警，需区分重复列和真实失败。
- `tools/webtoapp/integration.py:229–238` 通过 replace_once 删除上游两条 destructive 配置，宿主静态设计为不兼容时显式失败。上游原文件存在这两行不能证明宿主会删库。`libraries/webtoapp/build.gradle.kts:48` 生成到构建目录，未证明与上游快照完全一致。`libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/data/dao/WebAppDaoTest.kt:77、127、155` 覆盖摘要、排序和回填片段，不能算宿主测试任务已执行。

<a id="s3"></a>

## 3. 制度性与根因诊断

- 版本号、注册连通性、完整建表结果和旧数据守恒分别需要证据。主库复用迁移列表解决第一层漂移，但关闭导出，无法直接用历史快照证明默认值、索引方向和关联行等价。阅读库虽有快照，却在测试中另造了一份空数组。打包库有源文件锁，宿主实际编译输入还受集成替换影响。
- 事务随实际生成的 DAO 或同一数据库的事务块生效。阅读已封装整本替换，仍有旧入口绕过。打包层把注解放在普通 Repository，新旧调用方都缺跨 DAO 的提交边界。对照主库 `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:374` 的 withTransaction，原 owner 可以直接持有一次完整写操作。
- 查询基线缺少对每次业务操作的 SQL 次数、快照一致性和写放大的联合预算。单行查询都有索引也可能被循环放大。相反，带排序的简单小表不应按缺失组合数批量建索引。

<a id="s4"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F21-01` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:770–810` MIGRATION_30_31 | 新关联表先指向旧项目表再删除旧父表，外键启用时存在级联清空关联的条件风险 | 重建顺序与数据断言 | 高 | 需兼容设计 |
| `F21-02` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91、165–219、1345–1356、1389–1399` exportSchema、旧 ALTER | 主库无导出快照，5 条边共 10 处空捕获，难以区分重复列和真实失败，旧列 SQL 默认值缺对照 | 迁移可验证性 | 高 | 需兼容设计 |
| `F21-03` | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:130–133` appDb、`libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt:19–43` migrateAll | 早期回退授权、16 缺边，现有测试从 50 开始且漏生产手工边 | 支持矩阵与测试接线 | 高 | 需兼容设计 |
| `F21-04` | P1 | `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt:154–185` refreshToc、`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:1838–1855` upToc、`libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt:275–286` refreshChapterList | 删除旧目录、插入新目录分开提交，写入失败可留下空目录或错配的书籍元数据 | 多入口绕过事务 | 中 | 需兼容设计 |
| `F21-05` | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:1532–1546` deleteCategory、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt:157–161` deleteCategoryWithCleanup | 分类解绑后删分类失败可丢失原归属，普通类注解未提供原子性 | 事务所有权 | 中 | 需兼容设计 |
| `F21-06` | P2 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:742–753、1427–1456` inheritAuditForBranch、`apps/android/src/main/java/com/kiyori/data/agent/AgentProjects.kt:418–453` deleteProject | 分支逐事件再逐引用读元数据，项目级联逐成员和后代复查 | 读放大 | 中 | 需兼容设计 |
| `F21-07` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt:595–609、631–666` flushDownloadStatusRefresh | 可见书逐本读取再分两次做章节计数 | 聚合粒度 | 中 | 否 |
| `F21-08` | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:260` getMaxOrderIndex、`apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:447` getByParentChatId、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/dao/WebAppDao.kt:47–72` getStartupCandidatesWithoutIcons / getHttpWebApps | 部分聚合排序只对齐前缀，缺目标数据分布和执行计划证据 | 索引准入 | 中 | 需兼容设计 |

### 关键 P1 的触发条件与反证

- **F21-01**　新建 agent_project_chats_v31 外键指向 agent_projects，拷贝时却 JOIN agent_projects_v31。若执行 DROP 时外键已启用，SQLite 对旧父表隐式删除可触发 CASCADE。随后重命名仍可能得到完整结构及空外键违规集。路径回填已在 DROP 前收集，故 `apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt:567、585–595` 插入 c1/p1 后只查项目、路径和退役表，可能看不见关联丢失。未确认 Room 正常升级连接在该点开启外键，不能宣称现网已丢行。
- **F21-02**　空捕获位于 5→6、9→10、10→11、11→12 各 1 处和 12→13 的 6 处。最终 Room 仍可能拒绝结构错误，空捕获会掩盖首个出错点。例 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:28、45–53` 的 roleName、displayMode 仅有 Kotlin 初值，而 contentRevision 明示 SQL 默认。旧 ALTER 赋空串或 NORMAL 无法直接推导新建库 DDL。此处需比对 PRAGMA，不推断必然启动失败。
- **F21-03**　生产显式注册 DatabaseMigrations.migrations。测试只用空数组与自动迁移，50 起点走到 98 后缺手工 98→99，后续也缺多条。不能据此把生产误标断链。123 曾有两套列定义，单个 JSON 无法代表两者，见 `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:261–263`。
- **F21-04**　`libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt:153`、`libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt:234`、`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:1568` 均有调用。BookController 在本地和网络分支分别三步写。upToc 的 saveRead 在 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:1899–1921` 进入 executor，不能仅在外面包事务就宣称进度同笔提交。反例 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt:260–275` 已有 replaceChaptersAndUpdateBook。
- **F21-05**　VM 先清 categoryId 再委托 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/AppCategoryRepository.kt:21–23` 删除。即使将 VM 改调现有 deleteCategoryWithCleanup，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt:17、157` 也非 Room 生成 DAO。分类列在 47 快照中可空且未定义分类外键，外键检查无法发现已解绑的合法 NULL。Koin 的 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/di/AppModule.kt:22–32` 已提供同库实例，可沿用。

### 批量成本边界

- **F21-06**　`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3452、3495–3500` 发起审计继承并在异常时尝试清理。N 个源事件、R 个引用的载荷读取包含 N 次 getEventPayloads、R 次 getPayload 和 R 次文件读取，另算源事件查询、目标追加。对照 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:526–532` 已有整段元数据读取。项目级联另有锁内预检和事务内复核两轮，复核有必要，减少每轮内部点查即可。
- **F21-07**　初次遍历跳过本地与已缓存书籍；下载变更路径有可见性过滤。对 N 个可见待刷新 URL，若 K 本存在且章节文件集合非空，当前主要查询为 N 次 getBook 加 2K 次计数。无文件已短路。文件枚举成本需另计。
- **F21-08**　候选列顺序见 2.2，只有前缀覆盖不足的静态证据。保留重复前缀的历史索引，待对比写入开销后再定。没有收益估值。

<a id="s5"></a>

## 5. 分阶段打磨与重构方案

以下为独立工单的独占写集，拟新增文件均明确标注。跨单复用接口只读，依赖按顺序合并。主库历史边与导出共用一个文件，仅 B 单能改。所有测试均使用合成数据。

### Phase 1（低风险快赢）

- **A，F21-01/02，主库测试**　只改 `apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt` 与新增 `apps/android/src/androidTest/java/com/kiyori/data/db/AppRoomChainTest.kt`。扩充 c1/p1、多个聊天、重复规范路径和孤儿旧关联。定义 runFrom(startVersion, fixture, expectedLinks)，比较合法关联集合及项目描述、路径。先接现有可构造起点，B 提供快照后跑完整链。回滚只撤测试，失败基线保留。
- **C，F21-03，阅读迁移**　仅 `libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/DatabaseMigrations.kt`、`libraries/reader/app/build.gradle.kts`。先让测试复用生产 migrations 和 builder 注册逻辑，核 runner 与 assets，消除空数组。第二阶段在同单内取消早期删库许可并明确拒绝无法迁移的旧库，可信旧格式核清后补无损路径。16→17 仅在实库结构、列、索引、视图与身份都等价时登记校验型边，差异按实际格式转写。保留 82 的手工处理和 123 双样本。失败留原库，禁止恢复静默清库路径。
- **H，F21-08，计划基线**　只新增 `apps/android/src/androidTest/java/com/kiyori/data/db/AppRoomQueryPlanTest.kt`、`libraries/reader/app/src/androidTest/java/io/legado/app/ReaderRoomQueryPlanTest.kt`、`libraries/webtoapp/src/test/java/com/webtoapp/embedded/WebRoomQueryPlanTest.kt`。在隔离测试库追加候选索引做 A/B，采集后丢弃测试副本。若收益成立再单独评审未来数据 schema 边、实体声明、恢复兼容和导出，不借本单改生产 DDL。

### Phase 2（核心治本）

- **B，F21-01/02，主库兼容维护者**　独占 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt`、`apps/android/build.gradle.kts` 及拟新增 `apps/android/schemas/com.ai.assistance.operit.data.db.AppDatabase/37.json`。按既有 kapt 配置 room.schemaLocation，启用导出并接入测试资产，依当前 Room 版本补齐匹配的 room-testing。先固定未改逻辑的 37 基线，再改 30→31。用无外键暂存关系保存合法键对，父表稳定后按最终名称创建关联表、回填并双向 EXCEPT 比对，差异抛错回滚。对旧 ALTER 用 requireOrAddColumn(table, expected) 核列名、亲和性、可空性、默认值，确实缺失才追加，其余失败传播。历史已完成升级的库不重放旧边、不猜测丢失关系。任何已发布格式差异须单独向前迁移，不能改写旧快照。回滚见第 6 节。
- **D，F21-04，阅读持久层**　只改 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt`、`libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt`，新增 `libraries/reader/app/src/test/java/io/legado/app/data/repository/ChapterReplaceTransactionTest.kt`。把现有替换逻辑收敛为同步数据库核心 replaceTocInTransaction(oldUrl, book, chapters)，挂起入口在 IO 委托，同步入口沿原工作线程调用。取目录与文件解析在事务外，核当前书籍代际与旧 URL，再同笔替换目录和对应书籍元数据，核实际更新行数。提交后才更新 chapterSize、通知与排队保存进度，进度写继续归 ReadBook。异常撤事务，禁发布半成品。
- **E，F21-05，打包 owner**　只改 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/dao/WebAppDao.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt`、`libraries/webtoapp/source-patches.json`，新增 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/CategoryTransactionTest.kt`。让实际 DAO 的 @Transaction suspend fun deleteCategoryAndClearLinks(id: Long) 先解绑再以受影响行数校验分类删除，失败抛错。Repository 委托 DAO，VM 仅在提交后改选择，收掉未调用的普通类注解入口。保持原 revision 和 upstream.json，登记三个受控补丁的路径、校验值和理由。回滚按同一补丁单元撤回，禁止重新导入原库覆盖新项目。

### Phase 3（长尾清债）

- **F，F21-06，审计与项目协同**　独占 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt`、`apps/android/src/main/java/com/kiyori/data/agent/AgentProjects.kt`、`apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt`，新增 `apps/android/src/test/java/com/kiyori/data/audit/BranchReadBudgetTest.kt`。按固定截止序号分窗，增加 getRefsAndMetadata(eventIds)，按事件及 ordinal 复原，保留空引用、缺载荷失败、取消、父 ID 映射、原 writer 和封印。文件流与等待不进长事务。项目分块取各 root 的谱系并用 ChatDao 现有 IN 批量取锁态，每个阶段独立重新读取。保留谱系锁、取消回调时序及后代优先顺序。若比对不一致，整单退回原顺序，不加运行时双写。
- **G，F21-07，书架**　只改 `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookChapterDao.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt`，新增 `libraries/reader/app/src/main/java/io/legado/app/data/repository/ShelfChapterCounts.kt` 与 `libraries/reader/app/src/test/java/io/legado/app/data/repository/ShelfChapterCountsTest.kt`。复用 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt:101–108` 的 getBooksByUrls 分批能力。为有文件的书执行按 bookUrl 分组的 COUNT 与 SUM(CASE WHEN isVolume=1 THEN 1 ELSE 0 END)，无行回零。保留 min 截断、空文件短路、取消与可见性。新类只执行查询，无第二套缓存。结果不一致即撤本单。

<a id="s6"></a>

## 6. 兼容性、风险与红线核对表

| 核对面 | 白名单与执行边界 | 回滚与停止条件 |
| --- | --- | --- |
| 状态与隔离 | 原主库单例、维护锁、审计 writer、工具 CAS、原谱系锁；ReaderContext 与阅读 appDb 独立，禁止 reader 反依赖 app；WebToApp 独立库与 shell，禁止混宿主 | 只在 owner 内收敛操作，跨进程发现第二 writer 即停止，撤本单 |
| 持久化 | app_database、legado.db、webtoapp.db；保留历史表意、列名、缺失与零值区分、索引及旧身份。应用固定 0.1.0 / 1，数据版本独立 | 先验证一致性副本及兼容备份，失败留原件并显式报错。上线前撤补丁；升级后停止写入，保留故障库和日志，只走验证过的同版本修复或升级前兼容备份恢复。旧备份后新增数据要先核对，禁止直接降版、清库或改 user_version |
| 兼容标识 | `apps/android/src/compatibility/` 下 Room 类身份、Java、AIDL、JNI、native 协议、com.ai.assistance.operit 及其 terminal 命名空间、com.kiyori、历史路由、.operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION | 只允许上述限定逻辑与契约测试，身份漂移即退回；不动 nightmare 原 MainActivity、HarnessViewModel 或执行器，不混改 libraries/terminal |
| 依赖及文档 | ObjectBox 版本、模型与 UID 备份、Office/Ubuntu/FFmpeg/ONNX/Mihomo 离线能力、apps/android/libs/office-runtime-arm64、local.properties、work/ 恢复证据保留 | 不删固定输入、不引入联网替代，保留 Kotlin/Compose 和现有 Rust/JNI；不动历史、许可或根双语 README，若另立 README 工单履行五项说明与双语核对 |

<a id="s7"></a>

## 7. 防退化制度与自动化守卫设计

1. CI 解析数据库限定类名和版本、实际注册数组、自动边与工厂参数，分库校验支持起点到当前版本的可达性。主库要求每个相邻对恰一次且探针同源。阅读将 82→83 重叠列成有数据断言的特例，打包保留跳边，对生成后的输入禁 destructive。旧缺口建显式清单，新增缺边、未声明回退或测试空数组阻断。
2. 仅用对应历史提交导出物或经核验的脱敏结构夹具，登记来源、版本、identityHash 与完整性摘要。不能拿 37 倒推快照冒充旧库。每个起点同时比 PRAGMA table_info、foreign_key_list、index_list、index_xinfo、sqlite_master、Room 重开与全库 foreign_key_check。按列维护已解释的默认值差异清单，不直接忽略全部默认值。升级前后按稳定键比对集合、计量与级联行为，FK 无异常仍须验证行数。
3. 静态规则限定实际 DAO 与数据库接收者，提示普通类 @Transaction、同一调用链 delByBook 后 insert 却没有同库事务、循环内点查。显式识别委托的事务 helper、审计大正文分片与权限逐级读取，先报告后由故障注入测试判定。测试日志只留 SQL 模板类别、计数与耗时，不留绑定内容、正文、文件路径或凭据。
4. 计划测试固定 SQLite 版本、样本规模、统计信息、冷热条件及相同参数，比较行集、稳定键、临时排序、查询次数、尾延迟、写入和 WAL 增量。不能用某个 SQLite 版本的 EXPLAIN 文本逐字作为跨设备硬门禁。

<a id="s8"></a>

## 8. 后续实测与 `verification_pending` 清单

仅供后续具备合同工具链和本地固定输入的开发机串行执行。新测试名对应第 5 节，尚未创建。先核资产、runner 和任务可用性，设备测试使用隔离测试库。命令从产品根目录运行。

| 验证单元 | 状态 | 建议命令 | 验收判据 |
| --- | --- | --- | --- |
| `V21-01` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*AgentProjectTest*'` | v30 多项目、多聊天、无路径和重复路径，FK ON/OFF 在事务前设置并回读，30→31 合法关联键对双向差集均空，删项目不删聊天。记录正式升级连接实际开关另由 V21-02 取证 |
| `V21-02` | verification_pending | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest` | 36 单边、36 个历史起点直达 37、新建与同版重开、逐起点副本探针，按 2.3 比结构和数据；恢复器额外验证未来版、坏元数据、孤儿拒绝。缺可信旧样本的格子单列待补，禁止记通过 |
| `V21-03` | verification_pending | `.\gradlew.bat :reader:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=io.legado.app.MigrationTest` | 10–132 各起点、133 重开，重点 15/16/17、50、82、98、99、102、123 两套、124、127。1–9 与未知高版本在副本证明不丢数据，不支持时显式失败、原文件未替换 |
| `V21-04` | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests '*ChapterReplaceTransactionTest*'` | 本地、远端、导出及阅读刷新，在删除后、插入中、更新前注入异常，重开仍读旧全集。成功后仅新目录、进度代际正确，无提前通知 |
| `V21-05` | verification_pending | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest --tests '*CategoryTransactionTest*'` | 检查生成 builder 及源锁。解绑后故障两表同退，成功只删分类、项目仍在，发布身份、排序、统计不变。测试库内覆盖 8–46 可取样本与 10/11 跳边，45→47 保留项目和统计子行，1–7、降级只拒绝；缺早期夹具单列 |
| `V21-06` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*BranchReadBudgetTest*' --tests '*ChatContentDaoBatchTest*'` | 0/1/1000 事件、共享与缺失载荷、截断、取消和锁定后代。读取元数据次数随窗口数增长，事件顺序、父链、审计校验和锁定拒绝行为一致 |
| `V21-07` | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests '*ShelfChapterCountsTest*'` | 0/1/999/1000 本、无缓存、全卷和并发取消。逐书值相同，每批至多一次取书和一次聚合，过期结果不发布 |
| `V21-08` | verification_pending | `.\gradlew.bat :app:connectedDebugAndroidTest :reader:connectedDebugAndroidTest :webtoapp:testDebugUnitTest --tests '*WebRoomQueryPlanTest*'` | 计划套件分别以 1 千、10 万行及倾斜会话执行 EXPLAIN QUERY PLAN，比较原始与候选、首屏/续页和高频写。宿主 JVM 结果另用设备复核，记录 p50/p95、库及 WAL 增量。行集或约定顺序改变、读收益不稳定或写回归未经评审则不新增索引 |

### 可核验源码摘录

#### F21-01 · MIGRATION_30_31 的关联表外键

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:770-775`

```kotlin
                    """CREATE TABLE `agent_project_chats_v31` (
                        `chatId` TEXT NOT NULL,
                        `projectId` TEXT NOT NULL,
                        PRIMARY KEY(`chatId`),
                        FOREIGN KEY(`projectId`) REFERENCES `agent_projects`(`projectId`) ON UPDATE NO ACTION ON DELETE CASCADE,
                        FOREIGN KEY(`chatId`) REFERENCES `chats`(`id`) ON UPDATE NO ACTION ON DELETE CASCADE
```

新关联表将 projectId 绑定到原名父表，779–783 行却从带 v31 后缀的父表筛出合法键对。迁移前要保留可比的键对集合。

#### F21-01 · MIGRATION_30_31 的 DROP 与重命名

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:807-810`

```kotlin
                db.execSQL("DROP TABLE `agent_project_chats`")
                db.execSQL("DROP TABLE `agent_projects`")
                db.execSQL("ALTER TABLE `agent_projects_v31` RENAME TO `agent_projects`")
                db.execSQL("ALTER TABLE `agent_project_chats_v31` RENAME TO `agent_project_chats`")
```

此次 DROP 早于改名。仅当连接在该处实施外键级联时才可能丢失已复制关系，需分别核对外键状态和双向键差集，不能只验结构。

#### F21-02 · AppDatabase 的 exportSchema

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90-91`

```kotlin
    version = AppDatabase.CURRENT_SCHEMA_VERSION,
    exportSchema = false
```

同文件 1402 行把 CURRENT_SCHEMA_VERSION 定为 37。按 F48-04、W024，先只接原 kapt 导出，冻结未改逻辑的 schema 37、新建库、逐边升级与同版重开对照，之后才试迁移修复。

#### F21-02 · MIGRATION_10_11 的 workspaceEnv

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:169-173`

```kotlin
                    try {
                        db.execSQL("ALTER TABLE chats ADD COLUMN `workspaceEnv` TEXT")
                    } catch (_: Exception) {

                    }
```

空捕获无法表明列已存在。逐边比对列的亲和性、空值约束和 SQL 默认值，非等价错误应传播并保留原库。

#### F21-02 · Room 与 ObjectBox 的 kapt 接线

`apps/android/build.gradle.kts:1618-1622`

```kotlin
    kapt(libs.room.compiler) // 使用kapt代替ksp

    // ObjectBox
    implementation(libs.objectbox.kotlin)
    kapt(libs.objectbox.processor)
```

W090 的 Room 处理器对照在上述门槛通过后单独进行。保持 ObjectBox 的 kapt、版本和 UID 备份，候选输出不得反写基线。

#### F21-03 · appDb 的生产迁移注册

`libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:130-132`

```kotlin
    Room.databaseBuilder(appCtx, AppDatabase::class.java, AppDatabase.DATABASE_NAME)
        .fallbackToDestructiveMigrationFrom(false, 1, 2, 3, 4, 5, 6, 7, 8, 9)
        .addMigrations(*DatabaseMigrations.migrations)
```

生产显式注册手工迁移并允许特定早期版本破坏性回退。应在副本逐起点核查保留数据的升级路径，不扩大回退范围。

#### F21-03 · MigrationTest.ALL_MIGRATIONS

`libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt:19-21`

```kotlin
    private val ALL_MIGRATIONS = arrayOf<Migration>(

    )
```

migrateAll 的 33、43 行从 50 创建并传入此空数组。缺少生产的手工边，不能用该测试推断生产链整体不可用。

#### F21-04 · BookController.refreshToc 本地分支

`libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt:165-168`

```kotlin
                val toc = LocalBook.getChapterList(book)
                appDb.bookChapterDao.delByBook(book.bookUrl)
                appDb.bookChapterDao.insert(*toc.toTypedArray())
                appDb.bookDao.update(book)
```

同方法 179–181 行的网络分支也先删再写。分别注入插入和更新失败，原书目与章节须同代保留，异步进度另验。

#### F21-05 · MainViewModel.deleteCategory

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:1536-1538`

```kotlin
                repository.clearCategoryId(category.id)

                categoryRepository.deleteCategory(category)
```

清除归属发生在删除前。按 48-C、W028，21-E 原列 DAO、Repository、VM 三处上游仅取证，原直接写集撤销，来源锁与补丁登记不动。

#### F21-05 · WebAppRepository.deleteCategoryWithCleanup

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt:157-161`

```kotlin
    @Transaction
    suspend fun deleteCategoryWithCleanup(categoryId: Long, categoryDao: AppCategoryDao) {
        webAppDao.clearCategoryId(categoryId)
        categoryDao.deleteById(categoryId)
    }
```

普通仓储上的注解不能证明跨 DAO 事务成立。三层整体复核，仅合同内有界适配可交 W028，缺合法入口就停切换并交失败回滚反例，正式补丁须另案获准。

#### F21-06 · inheritAuditForBranch 的事件循环

`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1453-1456`

```kotlin
        val inheritedEventIds = mutableMapOf<String, String>()
        sourceEvents.forEach { sourceEvent ->
            val payloads =
                loadEventPayloads(sourceEvent.eventId).map { payload ->
```

每个源事件调用一次载荷读取。分段批取仍要维持事件次序、截断边界和继承关系。

#### F21-06 · loadEventPayloads 的逐引用读取

`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:742-745`

```kotlin
    suspend fun loadEventPayloads(eventId: String): List<ConversationAuditLoadedPayload> =
        withContext(Dispatchers.IO) { dao.getEventPayloads(eventId).map { ref ->
            currentCoroutineContext().ensureActive()
            val payload = requireNotNull(dao.getPayload(ref.payloadSha256))
```

逐事件取引用后又逐引用查元数据，752 行的文件读取另计。保留取消检查和缺载荷时的显式失败。

#### F21-06 · deleteProject 的事务内复核

`apps/android/src/main/java/com/kiyori/data/agent/AgentProjects.kt:438-442`

```kotlin
                    for (member in dao.getProjectChats(projectId)) {
                        val chat = database.chatDao().getChatById(member.id) ?: continue
                        if (chat.locked || chat.isSubagent) continue
                        val descendants = collectDescendantSubagentIds(
                            chat.id,
```

事务前已有成员预检，事务内要重新确认锁与后代。缩减单轮查询时不能移除复核，也不能越过子智能体删除约束。

#### F21-07 · flushDownloadStatusRefresh 的可见性过滤

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt:641-645`

```kotlin
        val visibleBookUrls = uiState.value.books.mapTo(hashSetOf()) { it.bookUrl }
        cacheRefreshBookUrls.forEach { bookUrl ->
            if (visibleBookUrls.contains(bookUrl)) {
                bookRepository.getBook(bookUrl)?.let { book ->
                    cacheCounts[bookUrl] = calculateCacheCount(book)
```

只在待刷新且可见时逐本取书，不能按整个书架计算查询次数。批取结果也应排除已离开视图的书。

#### F21-07 · calculateCacheCount 的空集合短路

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt:662-666`

```kotlin
        val cacheNames = BookHelp.getChapterFiles(book)
        if (cacheNames.isEmpty()) return 0
        val totalCount = bookRepository.getChapterCount(book.bookUrl)
        val cachedFileCount = cacheNames.count { it.endsWith(".nb") }
        return min(cachedFileCount + bookRepository.getVolumeCount(book.bookUrl), totalCount)
```

无文件直接返回零，非空才读取章节和卷数。聚合后须保持 .nb 过滤、卷数与总数上界。

#### F21-08 · MessageDao.getMaxOrderIndex

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:260-261`

```kotlin
    @Query("SELECT MAX(orderIndex) FROM messages WHERE chatId = :chatId")
    suspend fun getMaxOrderIndex(chatId: String): Int?
```

查询按 chatId 过滤后取 orderIndex 最大值。先用代表性分布核对查询计划与写放大。

#### F21-08 · MessageEntity.indices

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:19-21`

```kotlin
        indices = [Index("chatId"), Index(value = ["chatId", "timestamp"])]
)
data class MessageEntity(
```

声明覆盖 chatId 与时间序列，未列 orderIndex。该差异只决定待测候选，不能据此直接增加索引或改写历史迁移。
