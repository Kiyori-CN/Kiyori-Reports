---
id: "22"
wave: 5
title: "ObjectBox（记忆/向量）与题库双 SQLite 引擎性能与并发审计"
category: "数据库、备份容灾、缓存治理与网络底座"
scope: ["apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt", "apps/android/src/main/java/com/kiyori/platform/util/vector/VectorIndexManager.kt", "apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank", "apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-b-arch-deadcode-log", "20261218-full"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 3
verification_pending_items: 9
---

# 22 ObjectBox（记忆/向量）与题库双 SQLite 引擎性能与并发审计

## 1. 审计目标、范围、前置基线与扫描方法

优先堵住三个写入窗口。文档检索重建索引时能写回读出的整条旧实体。题库替换在两次改名之间没有进程恢复判据。两种路径改名分别先提交不同的库。以下均为可从控制流推出的条件风险，未观察到用户数据事故。`completed` 仅指静态报告。实施见第 5 节，验收见第 8 节。

- 按两仓 `AGENTS.md`、产品 `CONTEXT.md:70`、`CONTEXT.md:74`、`CONTEXT.md:143` 确认状态所有者。`docs/doc-src/architecture/memory_knowledge.md:191–206` 要求保留旧身份、区分同维模型、先失效再提交。`docs/doc-src/contracts/toolbox_workbench.md:81–84` 规定双库分工和向量读写隔离。`docs/doc-src/contracts/android_rust_runtime_boundary.md:146` 限定 Rust 只处理冻结输入。
- 第 22 项无指定同日引擎前置。报告库 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:2452` 处理题库 UI 依赖，`work/20261226-blueprint-b-arch-deadcode/blueprint.md:2566` 保护 ObjectBox 和 UID。`01-综合审查/2026-12-18_全产品只读审查/14-Bank.md:18–40` 的 BANK-01、02 关注预检和改名失败。当前 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4131–4165` 已有同步、隔离初始化、旧库留存，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4233–4238` 已考虑历史序列。此次查无异常栈展开的进程退出、连接复用和跨文件提交，不沿用旧结论。
- 以 `apps/android/src/main/java/com/kiyori` 及 `apps/android/src/compatibility/java` 为生产检索入口。用 `rg --files`、`rg -n` 与 PowerShell 按行读取、按正则计数，追踪工具、ViewModel、维护调用和测试反例。第 2 节分母为 7 个指定生产文件，其中题库目录 18 个 Kotlin 文件取 4 个存储及调度核心文件计量。另查规范化器和测试，不把 UI、解析器、Room、阅读模块或快照协议本身算入分母。只读源码，不运行项目、设备、测试或网络请求，不增加产品能力。

## 2. 现状量化画像与热点分布

按源文本出现次数计，同一调用被循环执行仍只计一次。事务按显式调用点计，嵌套不等于独立提交。表中组合数按指标顺序对应。

| 模块及文件 | 文件数 | 行数 | 指标 | 命中数 |
| --- | ---: | ---: | --- | --- |
| 兼容入口 ObjectBox.kt | 1 | 65 | `synchronized(storeLock)` | 4 |
| 记忆 MemoryRepository.kt | 1 | 4367 | `synchronized(indexLock)`、`store.runInTx`、`store.callInTx` | 20、9、16 |
| 同一记忆文件 | 1 | 4367 | `*Box.query(`、`.build().use`、`*Box.all`（内含 memoryBox） | 22、22、24（20） |
| 记忆 VectorIndexManager.kt | 1 | 97 | 对象输入、输出流 `.use` | 2 |
| 题库 QuestionBankDatabase.kt | 1 | 5097 | `lock.withLock`、`.inTransaction`、`.compileStatement` | 78、53、20 |
| 同一题库文件 | 1 | 5097 | `.rawQuery(`、`.queryLong(`、`.queryString(` | 73、89、15 |
| 题库 QuestionBankSqlite.kt | 1 | 132 | 标量查询封装中的 `rawQuery(...).use` | 2 |
| 题库 QuestionBankVectorIndex.kt | 1 | 965 | `ioLock.read`、`ioLock.write`、`synchronized(writeLock)` | 4、6、5 |
| 题库 QuestionBankWorkspace.kt | 1 | 2321 | 维护入口发出取消、该入口等待作业结束 | 3、0 |

**资源反证。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:478–479` 的题图、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4588–4603` 的批读均在游标作用域内取值。73 个直接查询逐处对应 `use`（72 个 `c ->`，1 个隐式参数），另 2 个语句和 2 个文件流使该文件 `.use` 总数为 77。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt:104–113` 将关闭委托给 Android Cursor，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt:125–129` 两个标量封装也有 `use`。20 个编译点中 2 个直接 `use`，18 个按 12、2、2、2 分组在后置 finally 关闭。这里的异常缺口发生在进入保护区之前。记忆 22 个显式查询均有 `use`，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:176–181` 的订阅有 `awaitClose`。不能据此推断所有原生资源均已实测释放。

**三个成本热点。**

1. `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1841–1849` 的 `runSearchMemoriesWithDebug` 读取整空间，指定文件夹还会走 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2936–2941` 的全量过滤。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:722–747` 和 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:751–779` 持空间锁，以 `manager.size()` 作为 k，再批取实体并算余弦。`apps/android/src/main/java/com/kiyori/platform/util/vector/VectorIndexManager.kt:41–48` 反序列化整张图，`apps/android/src/main/java/com/kiyori/platform/util/vector/VectorIndexManager.kt:64–65` 直接传 k。若有 N 个 D 维 Float 向量，单份原始载荷为 4ND 字节，10 万 × 1536 约 586 MiB，未含图边、正文或候选映射，不能视作实测堆峰值。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2684–2688` 重建还聚合全部文档块。反例是 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2633–2656` 统计已经按 128 分页，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2359–2361` 单块有条件查询。
2. `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:31–43` 的一把实例锁覆盖两连接。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4091–4097` 的 `importExternalMedicalCatalogSqlite` 从检查、256 KiB 复制、候选初始化到改名或合并全程持锁，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1851–1868` 的 `submitSessionAnswer` 也需该锁。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:69–73` 和 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:120–123` 仅尝试设置 WAL/NORMAL，未回读生效模式。即便 WAL 生效也不能越过同一把 Kotlin 锁。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4576–4602` 的 FTS4 批次限制为 100–2000 行，工作区每批 400，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4644` 每 25 条检查停止。批次限制未限制单行正文、聚合选项和题图 BLOB 字节。
3. `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:205–215` 和 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:302–316` 的向量请求批量 8–256、并发 1–8、窗口至多 512 条，默认 64 × 4（`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:920–921`）。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:445–467` 的 `searchSemantic` 扫描期间持读锁，k 为 1–200。设每行 4D 字节，R 为 `floor(1048576/(4D))` 限在 1–1024，双缓冲载荷为 8RD 字节，另计堆、查询向量、ID 和解析对象。普通维度约 2 MiB 仅指双缓冲。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:926–928` 每新增 512 条或达 12 秒触发检查点，锁内刷新完整清单的成本另计。

## 3. 制度性与根因诊断

**事实写入和派生发布混在一起。** 空间锁能串行索引操作，却不能让网络之前读到的实体自动变成最新版本。模型身份、空间、实体修订、存储代次需要在同一次发布时共同成立。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:930–944` 的建文档路径已把嵌入等待置于事务外，可沿用此边界。

**连接互斥、事务提交、文件可恢复是三件事。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt:76–85` 每次只对一个 SQLiteDatabase 开启并结束事务。进程退出不会执行 Kotlin catch，读写锁也不记录上次提交阶段。维护时发出取消后仍可能执行清单写入。需要让持有文件的 owner 确认排空，让启动入口能判断哪一代已提交。

**计数未覆盖身份，窗口未覆盖整条链。** FTS 行数、最大 rowid 和向量清单长度可作进度，不能单独证明逐题一致。固定题干窗口与流式矩阵只限制了部分分配。现有 `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:431`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:575`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:1172` 覆盖常规大库、暂停取消和并发向量流程。需要另测错误次序、同数量错位与中途退出。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F22-01` | P1 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:668–670` `rebuildDocumentChunkIndex` | 只为更新索引路径写回整条旧文档，可能撤销后来的归档 | 派生写越过事实版本校验 | 中 | 需兼容设计 |
| `F22-02` | P1 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2135–2143` `runSearchMemoriesWithDebug` | 等待期间换同维模型，查询向量和索引可能来自不同模型 | 查询与发布未冻结同一身份 | 中 | 需兼容设计 |
| `F22-03` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:59–63` `closeAll`，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:138–145` `store` | 已构造的仓库保留关闭前的五个 Box，正常回滚后仍可能调用旧句柄 | 缺少存储代次与租约 | 高 | 需兼容设计 |
| `F22-04` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4161–4172` `importExternalMedicalCatalogSqlite` | 改名间进程退出后可能新建空库，后续替换还会删掉旧备份 | 文件切换缺启动判据 | 高 | 需兼容设计 |
| `F22-05` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3381–3421` `renameFolder`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3654–3677` `renameOrMoveCollection` | 两种改名在相反方向留下跨库半提交窗口 | 多连接缺共同提交协议 | 高 | 需兼容设计 |
| `F22-06` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2291–2300` `closeActiveInstanceForMaintenance`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:376–395` `buildIndex` | 维护返回后取消清理仍可能同步矩阵、覆盖指针和清理旧代 | 维护屏障未等待向量写者 | 高 | 需兼容设计 |
| `F22-07` | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:96–106` `probeFts5SupportLocked`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4470–4479` `getSearchIndexStatus` | 同数量错位或游标前缺洞会被判为就绪或反复待建 | 完成判据缺逐题覆盖证明 | 中 | 需兼容设计 |
| `F22-08` | P2 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:730–744` `getSemanticMemoryCandidatesFromIndex`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:708–718` `publishGenerationAtomicLocked` | 全候选、全清单与锁内长操作推高堆和等待成本 | 局部分窗缺全链预算 | 高 | 需兼容设计 |
| `F22-09` | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:68–76` `ensureCatalogOpen`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4428–4429` `DETACH`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:400–404` `buildIndex` | 获取中途失败、脱附失败或终态同步失败时资源所有权不清 | 异常路径未成对释放 | 中 | 否 |

**F22-01 · 可构造的归档覆盖。** `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2393–2414` 的 `searchChunksInDocument` 读取文档 A，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2483–2492` 等待嵌入后仍传原对象。期间 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1045–1057` 的 `setArchived` 可以在另一实体上提交归档与新时间戳。若 A 有兼容块且路径尚空，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:707–712` 会重建，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:668–670` 对旧 A 执行 `memoryBox.put`。清空路径的 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:625–628` 和 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:642–645` 也写整对象。路径相同且文件存在时不会走此分支。应在短事务中按 ID 重读、核对 UUID 和版本，只让最新实体持有路径。不能通过重试整条旧对象修复。

**F22-02 · 同一空间内的模型切换。** `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2128–2141` 用配置 A 生成查询，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:406–411` 选文件时重新读配置，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:200–204` 的默认参数也读取实时配置。`apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:1108` 可保存新配置。若 B 已有同维有效索引，候选的 B 身份可以通过，而查询仍为 A。文档检索同理。反例为 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2795`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2825` 在重建写前显式比较模型键，题库 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:426–454` 在网络前后复检空间。按同一配置快照完成文件选择、候选过滤和发布检查，变化即报失效，禁止混算。

**F22-03 · 关闭与重开。** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:14–33` 两次检查维护准入，按原 profileId 缓存，默认沿用 `objectbox`，其他为 `objectbox_<profileId>`。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:88–89`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:132–140` 以原 ID 共用锁，派生文件采用裁剪后空间摘要前 24 字符和模型键前 16 字符。`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:438–446` 常规创建路径使用默认 ID 或时间戳，`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:467–489` 删除时先解绑角色。空格别名只列历史输入边界，未证明正常空间串读。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:82–104` 按角色绑定解析并在执行器内缓存，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/ToolGetter.kt:293–294` 可新建执行器，不能假定全进程常驻。更长寿命的是 `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:158–159` 的仓库字段和 `apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt:15` 的 store。

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:538–545` 在独占恢复中关闭全部库。`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:297–307` 成功后必须重启，不完整回滚锁住。`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:318–333` 普通失败且已正常回滚可恢复之前状态。此时新仓库可重新取得 store，旧仓库的字段不会换代。另一窗口是空间删除前已启动的网络请求返回。只在仍有效且准入开放的空间重新取租约，已删除空间拒绝重开。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:49–54` 删除目录返回值也应核实，避免把部分删除报成完成。

**F22-04 · 两次改名间的冷启动。** A 已移至 `catalog.sqlite3.prev.bak`，B 仍为 `.importing.*.tmp`，此时退出不会走 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4208–4221` 的异常恢复。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:48–51` 初始化直接开库，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt:50–53` 调用 `openOrCreateDatabase`，全 `apps/android/src` 检索两种残留名只见 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4117–4118`。下一次导入 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4162` 又先删上次备份。即使有异常栈，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4212–4213` 恢复时也未校验删除与改名结果。已有复制同步和候选初始化能挡住部分错误。它们不能证明断电时目录项与 WAL 均持久；`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4144–4149` 也未核实 checkpoint 结果。仅有旧备份时不得自动新建，存在多份不明证据时阻断并报告。

**F22-05 · 两种顺序。** 文件夹改名在 catalog 事务中套 state 事务，后者先提交；若外层失败，`study_items.relative_path`、`practice_sessions.display_path` 已新，目录仍旧。单题集路径先提交 catalog 再写 state，失败方向相反，且 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3678–3680` 的缓存刷新可能未执行。影响为现有路径投影不一致，未证明笔记正文丢失。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4242–4252` 的 ATTACH 附加外部输入 ext，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4272–4301` 用源映射和冲突跳过集，目的写入走同一 catalog 事务，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4411–4426` 同事务标脏和维护进度。它没有附加学习状态，不能用作双库原子性的证据。

**F22-06 · 取消之后的磁盘副作用。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:581–595` 的普通清空和 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2085–2091` 的换建先取消并等待前任务。维护入口只取消并关闭 db，实例仍可由 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2302–2305` 返回。若已有未发布行，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:290–300` 的 `flushCheckpointLocked` 写头、同步并发布，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:728–741` 更新缓存后清理旧代。它不经过 db 锁。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:554–573` 随后开始文件替换。只有取消处理晚于关闭且仍有可写行才形成交错，实际概率待测。须在进入替换前确认所有写者已退出或已撤销发布权，不能只挡 UI 进度。跨恢复总流程由 23 专项统筹，本篇只改题库边界。

**F22-07 至 F22-09 · 边界与反证。**

- 设 questions 为 A、B，外部 FTS4 为 A、C，计数同为 2。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4179–4185` 可把游标推进到最大值，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:267–269` 只自动续建 pending，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4563–4573` 的旧表对齐只在步进时执行。另一例为已标对齐但游标之前缺 B，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4615–4629` 空批直接报告全量 ready，下次读实际计数又可能 pending。正常 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4642–4668` 将写行和游标同事务提交，未证明正常崩溃必造洞。FTS5 探针含 dirty、MATCH 和数量，但等量错 ID 仍可通过。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1270–1277` 在部分情形补 LIKE，故不能断言必然漏搜。
- `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1388–1397` 先物化全部 ID，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:248–264` 再建集合、待写列表和已写列表。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:578–597` 冷启解析完整 JSON，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:708–730` 检查点再构造数组、字符串、字节及缓存。向量行分窗并未消除 O(N) 元数据。若连续每 512 条刷新且 N 为其整数倍，累计编码 ID 条次约为 `512 × m × (m+1)/2`，m=N/512，未计定时和最终刷新。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:583–594` 允许多余尾部并校验最短长度和头，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:226–232` 续写前按已发布前缀截尾，是有效保护。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:744–762` 不支持原子移动时走普通替换，断电结果需要另验。
- `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:116–125` 与 catalog 都先开连接再初始化，失败时局部连接尚未交给字段。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:2874–2917` 一次编译 12 条后才进 try，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4632–4641` 编译后还在 try 前查询进度。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4429` 吞掉 DETACH 失败，若 ext 仍附着，下次可能别名冲突。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:398–405` 的最终刷新抛错可跳过关闭。它们是条件性资源风险，未测到句柄泄漏。

## 5. 分阶段打磨与重构方案

同一生产文件只归一个工单。按 A → B → C 与 D → E 推进，F 在两线完成后验收。接口名为设计草案。跨篇遇同文件由总排期合并，尤其将 23 的题库关闭调用作为 E 的集成验收，不分派第二个编辑者。

### Phase 1（低风险快赢）

- **A，故障夹具，覆盖全部发现。** 独占 `apps/android/src/test/java/com/kiyori/data/model/MemoryRepositoryCompatibilityTest.kt`、`apps/android/src/test/java/com/kiyori/data/repository/MemoryRepositoryHardeningTest.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt`。扩展现有 stale save、取消、JdbcQbSqliteDriver 和模拟嵌入服务测试，在读取后、第二次编译、内层提交后、换名后和最后同步前设置可控暂停点。用屏障与注入错误控制次序，避免依赖 sleep。先记录旧实现失败，随相应生产单合入用例，不留常态红灯。回滚仅撤夹具接线。
- **B，存储租约，F22-03。** 独占 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt`。兼容对象名和原公开入口不变，内部补 `withStoreLease(profileId, expectedEpoch, block)`。先取得维护准入再进入空间登记，关闭时拒绝新租用、排空已有短操作、递增代次、关闭并清理已关闭实例。等待不占用释放所需的锁。核查删除结果。此阶段只铺设内部能力，不改变模型。撤回需先撤依赖它的 C。

### Phase 2（核心治本）

- **C，记忆发布，F22-01、02、03、08。** 独占 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt`、`apps/android/src/main/java/com/kiyori/platform/util/vector/VectorIndexManager.kt`、`apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt`。每轮构造 `IndexSnapshot(profileId, storeEpoch, modelKey, revision)`，额外绑定文档 UUID 和内容摘要，不保存凭据。网络在租约外。索引锁内复核代次和身份，`publishChunkPathIfCurrent` 遵循 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:999–1008` 乐观校验，事务内重读现值，只改路径，冲突丢弃自己尚未发布的临时文件。重绑订阅和缓存前重验原空间，失败可见。用稳定 ID 分批取内容和评分，先过滤允许集合再分批回表，保留全局融合排序与同分规则。HNSW 图本体仍计入预算，不可直接把 k 降到 UI 页长。回退以保留身份校验为前提，单独撤回分页策略。
- **D，双库提交与 FTS，F22-04、05、07、08、09。** 独占 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt`。先为连接和语句实现 `acquireOrClose` 及逆序关闭，DETACH 失败隔离连接并报告“目的事务已提交/未提交/未知”，禁止盲重试。候选复制与隔离校验在独占候选租约内移出 db 锁，回锁后重核目录代次与替换条件。按下文恢复协议统一两类改名。`verifySearchCoverage` 只在外部导入、旧格式、异常终止或完工边界校验身份与缺洞，避免每次浏览全表比对。保留用户暂停、取消、FTS5 优先和 FTS4 分批。回滚先排空恢复记录，再切回兼容读者。
- **E，题库写者与矩阵，F22-06、08、09。** 独占 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt`。保持原同步维护入口签名，在后台建立 `quiesceForMaintenance`，先禁止新任务并撤销发布代次，再取消并限时等待 import、FTS、vector 及磁盘写者，最后严格关闭。不得在数据库锁、矩阵锁或主线程内等待，超时或关闭失败向恢复方显式中止。清理分支、最终刷新、指针交换、旧代回收均核对写者代次，文件在 finally 中关闭。ID 遍历用键集分页接口（D 提供），清单保持旧 JSON 格式，流式编码到已同步临时文件，冻结快照后在写锁内复核并切换，缓存计入预算。回退时保留已验证前缀和维护屏障，撤回流式优化即可。

**D 的恢复协议。** 新增内部恢复记录须先评审兼容性。替换时以同目录唯一操作号记录旧代、候选、长度与摘要，校验 checkpoint 返回及连接关闭，持久化准备记录后才移动文件。验证候选可重开和元数据提交后写提交标记，最后回收旧代。同步文件和目录项的能力要按 Android 文件系统实测。启动在任何 openOrCreate 前检查记录与遗留备份，未提交恢复已验证的旧代，已提交验证新代，旧式单独残留或多义组合保留原件并显式阻断。旁文件按代处理，不跨代复用。

两类改名统一先在 catalog 同事务保存新路径和待应用清单，再按旧值、题集身份、原路径及库代次条件幂等更新 state，验证后标记完成。只写路径投影，不改试题快照。未完成时阻止对外发布混合结果及新一轮换库。若 state 已新则只补确认，第三种值报冲突，不猜测覆盖。回滚前完成或条件逆转该操作，两库用匹配快照恢复，不能单独回退一边。

### Phase 3（长尾清债）

- **F，防退化，F22-01 至 F22-09。** 独占拟新增 `apps/android/src/test/java/com/kiyori/data/repository/PersistenceBoundaryContractTest.kt` 与既有 `docs/doc-src/contracts/toolbox_workbench.md`。把第 7 节结构检查、计量口径和兼容验收固化，明确双缓冲与清单分别计费。规则误报仅收窄匹配范围并补正反样例，不移除数据保护条件。

## 6. 兼容性、风险与红线核对表

| 边界 | 保留清单及验收 | 回滚约束 |
| --- | --- | --- |
| ObjectBox | `gradle/libs.versions.toml:86` 固定 5.4.2，`apps/android/build.gradle.kts:38–42` 继续指向 `apps/android/objectbox-models/default.json`，同时保护 `apps/android/objectbox-models/default.json.bak`、旧实体 ID/UID、关系和 nullable 元数据 | 不升级、不再生成身份、不删备份。保持默认目录、旧 profile 路径、JSON v1 输入与 v2 语义。任何迁移前先验证副本 |
| 状态与持久化 | MemoryRepository 持有事实及派生向量，QuestionBankWorkspace 统一 UI、工具和工作区，Database 持两库，VectorIndex 持矩阵。保留 `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:39`、已有 FTS 表、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:621–631` 历史代及 v2 清单读取 | 先停止写者，保留故障代及原始旁文件。不得清空学习库、默换模型、自动重发或靠空库掩盖失败 |
| 标识与进程 | 保持 `0.1.0 / 1`、`com.kiyori`、`com.ai.assistance.operit`、`com.ai.assistance.operit.terminal`、`apps/android/src/compatibility/` Java/AIDL、JNI、native 协议、历史路由、`.operit/config.json` 与 `BuildConfig.OPERIT_MARKET_COMPAT_VERSION` | Kotlin/Compose 及原 Rust 分工不动。`:reader` 不反依赖 `:app`，`:nightmare` 原 MainActivity、HarnessViewModel、执行器与命名空间不动，`:webtoapp:shell` 独立，`libraries/terminal` 仅父仓引用 |
| 输入、文档与数据 | 保护 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、`local.properties`、`work/` 历史证据、许可证及 `docs/TODO/history/` | 不把新克隆缺失输入报为删除候选，不改根双语 README。只用合成库，不记录密钥、正文、答题内容或真实恢复日志 |

## 7. 防退化制度与自动化守卫设计

1. 以 `apps/android/src/test/java/com/kiyori/data/model/ObjectBoxModelIdentityTest.kt:23`、`apps/android/src/test/java/com/kiyori/data/model/ObjectBoxModelIdentityTest.kt:53` 的模型身份和历史关系测试为门禁。补旧实体重开、默认空间与普通空间同数值 ID、旧代关闭后迟到写入。对 `apps/android/src/test/java/com/kiyori/data/model/MemoryRepositoryCompatibilityTest.kt:58` 的旧快照保存测试增加索引回写分支。每次断言归档、时间戳、正文与可见范围均未倒退。
2. 为 QbSqliteDriver 套计数代理。每次 open、compile、rawQuery、attach 成功登记，注入第 n 步失败后核对关闭次数、连接是否仍可租用。故意保留第 1 条语句并在第 2 条抛错作为负例。守卫同时核对目的事务结果，防止把“提交后脱附失败”写成可安全重试。
3. 双库用独立临时目录回放每个切换断点。每个中间状态重新构造两次工作区，要求相同结果。FTS 用相同总数不同 ID、游标前缺失、旧 docid、已暂停和完整表夹具。验证 FTS4 逐题 `docid=rowid` 且 question_id 一致，FTS5 可读且按导入格式覆盖所有应索引 ID，抽核词项，不能以 COUNT 单独放行。
4. 新 JVM 结构测试只针对指定 owner 方法，屏蔽注释及字符串。标记索引重建直接 put 入参、向量终态分支绕过发布准入、裸 openOrCreate 先于恢复检查、rawQuery 离开作用域且无关闭责任转移等变化。静态匹配作复核触发器，行为断言决定验收。测试统计取数批量、最大同时在途请求、锁等待和清单写入字节，不以源码行数推断延迟。

## 8. 后续实测与 `verification_pending` 清单

以下命令仅建议在具备依赖的授权开发环境从产品根目录串行执行。测试名称采用既有类，需先加入相应夹具。设备操作限隔离测试用户和合成数据，进程退出与断电分开验证，任何一项都未在本轮执行。

| 编号 | 状态 | 关联与建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V22-01 | verification_pending | F22-01，`./gradlew.bat :app:testDebugUnitTest --tests "*MemoryRepositoryCompatibilityTest"` | 暂停检索、归档或编辑、释放嵌入响应，覆盖建路径及清路径。重开后新事实与时间戳保留，删除后不复活 |
| V22-02 | verification_pending | F22-02，`./gradlew.bat :app:testDebugUnitTest --tests "*MemoryRepositoryHardeningTest"` | 同维 A→B、不同空间同 ID、配置未改三组。跨模型不参与余弦，原配置排序不变，冲突可见 |
| V22-03 | verification_pending | F22-03，`./gradlew.bat :app:testDebugUnitTest --tests "*ObjectBoxModelIdentityTest" --tests "*MemoryObjectBoxCompatibilityTest" --tests "*MemoryRepositoryCompatibilityTest"` | 历史 UID 和关系保留。成功恢复须重启，回滚完整后可重新取同空间新句柄，旧订阅失效，已删除空间无重开 |
| V22-04 | verification_pending | F22-04，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"`；隔离设备在预置断点 `adb shell am force-stop com.kiyori` 后手动冷启 | 两次改名、重开、落标记前后分别退出，另在可还原的测试环境模拟断电。连续两次启动只能得到完整旧代、已提交新代或保留原件的明确阻断，禁止误开空库 |
| V22-05 | verification_pending | F22-05，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 两种改名在每个提交边界注入故障，两次恢复后路径匹配且不重复改写，第三值冲突被阻断，历史题面和笔记未变 |
| V22-06 | verification_pending | F22-06，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 延迟取消清理和最后 sync，屏障返回后旧写者发布、删除次数均为 0，超时不进入替换，回滚后新代可读 |
| V22-07 | verification_pending | F22-07，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 两种 FTS 能力设备及 JDBC 分开验。等量错位、游标前缺洞均不得 ready，暂停重开不自启，续建和 ATTACH 后逐题核对通过 |
| V22-08 | verification_pending | F22-08，`./gradlew.bat :app:testDebugUnitTest --tests "*MemoryRepositoryHardeningTest" --tests "*QuestionBankCoreAndToolsTest"`；设备采集 `adb shell dumpsys meminfo com.kiyori` | 固定设备和模型，1 万、5 万、10 万条，冷暖各 5 轮，每轮至少 30 次查询并发写入。对照结果 ID 与顺序、暂停响应、P95 锁等待、堆峰值和清单累计字节。无 OOM、结果一致、峰值及 P95 不高于同机基线，超预算显式拒绝。瞬时峰值另用分配跟踪核对 |
| V22-09 | verification_pending | F22-09，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 逐点注入打开后初始化、语句编译、取行、DETACH 和最后刷盘异常。未移交资源余额为 0，失败连接隔离，下一次可正常附加，已提交写入不重复 |

### 可核验源码摘录

#### F22-01 · rebuildDocumentChunkIndex

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:668-670`

```kotlin
            if (memory.chunkIndexFilePath != targetFile.absolutePath) {
                memory.chunkIndexFilePath = targetFile.absolutePath
                memoryBox.put(memory)
```

分支只比较路径，put 接收整个实体。若检索等待期间另一实体已归档，验收要同时核对新路径、归档标记与更新时间。

#### F22-02 · runSearchMemoriesWithDebug

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2134-2136`

```kotlin
            listOf(query.trim()).forEach { keyword ->
                val queryEmbedding = generateEmbedding(keyword, cloudConfig)
                if (queryEmbedding == null) {
```

生成查询向量沿用本次捕获的配置。检索入口在第 2141 行只把向量传向候选阶段。

#### F22-02 · memoryIndexFileForDimension

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:406-408`

```kotlin
    private fun memoryIndexFileForDimension(dimension: Int): File {
        return File(vectorIndexDir(), "memory_hnsw_${sanitizedProfileKey}_${MemoryLibraryPolicy.modelKey(loadCloudEmbeddingConfig()).take(16)}_${dimension}.idx")
    }
```

索引文件名含模型键，但选文件时重新读配置。切到同维模型且已有对应索引时，仍须核对查询与候选来自同一模型。

#### F22-03 · ObjectBoxManager.closeAll

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:59-62`

```kotlin
    fun closeAll() {
        synchronized(storeLock) {
            stores.values.forEach { it.close() }
            stores.clear()
```

管理器在锁内关闭并清空已登记的 store。这里没有重绑既有仓库持有的对象。

#### F22-03 · MemoryRepository.store

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:140-145`

```kotlin
    private val store = ObjectBoxManager.get(context, profileId)
    private val memoryBox: Box<Memory> = store.boxFor()
    private val tagBox = store.boxFor<MemoryTag>()
    private val linkBox = store.boxFor<MemoryLink>()
    private val chunkBox = store.boxFor<DocumentChunk>()
    private val propertyBox = store.boxFor<MemoryProperty>()
```

五个 Box 绑定构造时的 store。重点复核正常回滚后继续存活的仓库，成功恢复仍须重启，兼容类型及模型身份保持原样。

#### F22-04 · importExternalMedicalCatalogSqlite

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4161-4165`

```kotlin
                val hadPrevious = catalogFile.exists()
                if (prevBackupFile.exists()) check(prevBackupFile.delete()) { "无法清理上次题库切换残留备份" }
                if (hadPrevious) {
                    check(catalogFile.renameTo(prevBackupFile)) { "无法保护旧题库文件，已中止替换" }
                }
```

旧库先移到备份名，新库到第 4171 行才改到正式名。其间进程退出时，下一次导入前必须先判定旧备份归属。

#### F22-04 · AndroidQbSqliteDriver.openReadWrite

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt:50-53`

```kotlin
    override fun openReadWrite(file: File): QbConnection {
        file.parentFile?.mkdirs()
        val db = SQLiteDatabase.openOrCreateDatabase(file, null)
        return AndroidQbConnection(db)
```

正式路径缺失时，打开入口有建库能力。应在开库前识别未完成的切换，不能以新建成功证明已恢复。

#### F22-05 · renameFolder

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3381-3384`

```kotlin
        conn.inTransaction {
            state.inTransaction {
                for (col in targets) {
                    val dp = col.displayPath.trim('/')
```

学习状态事务在目录事务内层，可能先提交。外层失败后要比对两库同一集合的路径。

#### F22-05 · renameOrMoveCollection

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3665-3670`

```kotlin
                arrayOf(newRelPath, resolvedExam, resolvedKind, resolvedSubject, resolvedTitle, collectionId),
            )
        }
        state.inTransaction {
            state.execSQL(
                "UPDATE study_items SET relative_path = ? WHERE profile_id = ? AND collection_id = ?",
```

单题集先结束目录事务，再更新学习状态。对这条路径应反向注入第二次提交失败，核对恢复的幂等性。

#### F22-06 · closeActiveInstanceForMaintenance

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2295-2299`

```kotlin
            active.importGen.incrementAndGet()
            runCatching { active.importJob?.cancel() }
            runCatching { active.ftsIndexJob?.cancel() }
            runCatching { active.vectorBuildJob?.cancel() }
            active.db.close()
```

发出取消后立即关库。维护准入还须证明原向量写者已退出或失去发布权。

#### F22-06 · buildIndex

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:378-382`

```kotlin
            ioLock.write {
                synchronized(writeLock) {
                    runCatching { flushCheckpointLocked(forceSync = true) }
                    runCatching { raf?.close() }
                    raf = null
```

这是取消处理中的检查点写入。仅当有待提交内容且处理晚于维护切换时，才会形成旧写者与恢复重叠的窗口。

#### F22-07 · getSearchIndexStatus

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4470-4474`

```kotlin
        val cursorRowId = conn.queryString("SELECT value FROM schema_meta WHERE key = 'fts4_indexed_rowid'")?.toLongOrNull() ?: 0L
        val userPaused = conn.queryString("SELECT value FROM schema_meta WHERE key = 'fts4_user_paused'") == "1"
        val fts4Count = conn.queryLong("SELECT COUNT(*) FROM question_fts4").toInt()
        val ready = fts4Count >= totalQ && (cursorRowId >= maxRowId || cursorRowId == 0L)
        if (ready && cursorRowId < maxRowId) {
```

FTS4 计数达标并满足游标条件即可判 ready。用题目数量相同、身份集合不同的样本复核，保留已有暂停语义。

#### F22-08 · getSemanticMemoryCandidatesFromIndex

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:730-734`

```kotlin
            val nearest = manager.findNearest(
                queryEmbedding.vector,
                availableCount
            )
            manager.close()
```

这里把索引大小作为近邻请求量，第 737–738 行再按去重后的 ID 批量回表。需实测候选峰值和锁等待。

#### F22-08 · publishGenerationAtomicLocked

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:715-718`

```kotlin
            .put("count", ids.size)
            .put("question_ids", JSONArray(ids))

        writeFileSyncAndMoveAtomically(tmpManifest, targetManifest, manifest.toString().toByteArray(Charsets.UTF_8))
```

写清单时构造全部 ID 的数组、字符串和字节序列。矩阵分窗的预算之外还需计入清单体量。

#### F22-09 · importExternalMedicalCatalogSqlite 的 DETACH

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4428-4430`

```kotlin
        } finally {
            runCatching { dst.execSQL("DETACH DATABASE ext") }
        }
```

finally 会尝试脱附，失败结果没有交给调用方。验收要区分目的库提交与连接是否还能复用。

#### F22-09 · buildIndex

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:400-404`

```kotlin
        ioLock.write {
            synchronized(writeLock) {
                flushCheckpointLocked(forceSync = true)
                runCatching { raf?.close() }
                raf = null
```

正常收尾先强制同步再关闭。同步抛出时仍须释放本次文件句柄，并保留可诊断的失败状态。
