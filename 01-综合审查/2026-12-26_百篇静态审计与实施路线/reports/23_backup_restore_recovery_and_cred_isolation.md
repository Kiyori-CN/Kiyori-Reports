---
id: "23"
wave: 5
title: "备份/恢复协议、崩溃自愈与敏感凭据隔离复审"
category: "数据库、备份容灾、缓存治理与网络底座"
scope: ["apps/android/src/main/java/com/kiyori/data/backup", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup", "apps/android/src/main/java/com/kiyori/data/preferences", "apps/android/src/main/java/com/kiyori/platform/accounts", "apps/android/src/main/java/com/kiyori/feature/anime", "apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank", "apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio", "apps/android/src/main/res/xml"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261218-full"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 2
verification_pending_items: 7
---

# 23 备份/恢复协议、崩溃自愈与敏感凭据隔离复审

**先收紧自动迁移与默认快照的敏感文件范围，再把恢复成功的判据扩展到设备映射和各写入者。** 当前主库有迁移副本预检，恢复事务有预写记录。主要余险来自同一份数据在系统、应用快照和领域导出三条路径上执行不同规则，以及主库换代后仍有本地事实未同步失效。下文的“可入包”只指按当前代码或声明具备纳入条件，未观察真实上传、跨机解密或数据损失。

## 1. 审计目标、范围、前置基线与扫描方法

- 2026-12-26 在 `F:\Project` 核对两仓 main 和上述 HEAD。遵循双方 `AGENTS.md`、`CONTEXT.md`，只读检索受审仓库源代码、资源、契约与测试定义。报告库按本轮授权只交工作草稿，不入库。未打开设备文件、真实日志、账号或备份，未运行脚本、构建、Lint 或测试。completed 仅指本次静态复核。
- 本题无指定的 12 月 26 日前置施工图。回查报告库 `01-综合审查/2026-12-18_全产品只读审查/12-Database.md:16–51` 和 `01-综合审查/2026-12-18_全产品只读审查/13-Snapshots.md:14–160`。旧 DB-01 至 03 的提交失败、关库失败和启动回滚留证已有对应分支。旧 SNAP-01 至 06、08 至 12 已有显式选择、主库暂存、题库关闭、限额、进度和回读等不同程度的处理，以下追问剩余文件是否迁移、真正可应用的内容是否存在、写入者和恢复代际能否同步确认。旧保留策略、界面文案与清理问题不重新计分。
- 同包 `05_multiprocess_ipc_storage_and_leases.md` 的 F05-01、05-D 负责跨进程准入，`19_process_death_and_state_restoration.md` 的 F19-01 负责界面秘密输入的保存态。本文只计同进程文件写入、归档协议、设备绑定与自愈决策。21 的 Room 迁移链、22 的题库内部事务及 ObjectBox 性能、24 的 GC、25 的网络授权不在本篇重复计分。
- 按“写入 owner → 实际文件域 → 三套系统 XML → 五个原始快照根 → 预检及写入计划 → 崩溃后首读”追踪。用 `rg --files -g '*.kt'` 取分母，在同目录以 `DataMaintenanceCoordinator\.` 统计命中行，逐一拆分写租约、开库检查、维护控制与界面观察。用 PowerShell XML 节点逐组比较 domain 与 path，另检索直接调用、测试符号和 manifest。静态零命中只能提示复查调用链。

## 2. 现状量化画像与热点分布

### 2.1 准入分布

以下将 `apps/android/src/main/java/com/kiyori` 记为主源码，`apps/android/src/compatibility/java/com/ai/assistance/operit` 记为兼容源码。分项为相互独立的子目录，合计行另含未列子目录。测试行单列。

| 模块与目录 | Kotlin 文件数 | 命中文件 | 直接引用行 | 解释 |
| --- | ---: | ---: | ---: | --- |
| 主源码 data/backup | 8 | 3 | 6 | 含协调器自身的恢复状态变更 |
| 兼容源码 data/backup | 2 | 1 | 2 | 原始恢复进入排他、标记替换 |
| 兼容源码 data/db | 2 | 2 | 6 | 主库及 ObjectBox 开库、删除 |
| 主源码 data/preferences | 43 | 1 | 1 | ModelConfigManager 的挂起写租约 |
| 兼容源码 data/preferences | 11 | 0 | 0 | 单独核对旧凭据迁移 |
| 主源码 feature/anime | 39 | 0 | 0 | 资料与同步凭据分别落盘 |
| 主源码 feature/toolbox/screens/ffmpegtoolbox/studio | 16 | 0 | 0 | 工程保存自有锁 |
| 主源码 feature/toolbox/screens/questionbank | 18 | 1 | 2 | 两个开库断言 |
| 主源码 platform/accounts | 18 | 0 | 0 | 先看文件是否参与替换，不能据此认定漏接 |
| 两生产根总计 | 2634 | 10 | 27 | 含另外两处 HTTP 作业和设置页 |
| apps/android/src/test/java/com/kiyori/data/backup | 2 | 0 | 0 | 5 个测试注解，另有跨域回归套件 |

27 行分为普通写租约 9、挂起写租约 1、开库断言 7、独占 3、标记替换 2、要求恢复 3、界面读取 2。热点 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:153–379` 占 8 个普通写租约。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:15–47` 和 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1500–1512` 各 3 行。`apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:149–154` 的 editConfigs 仅一行即可统一多处写入，引用次数不等同于覆盖率。

### 2.2 按渠道与数据域核查

`apps/android/src/main/AndroidManifest.xml:106–108` 明确启用备份。`apps/android/src/main/res/xml/backup_rules.xml:10–59`、`apps/android/src/main/res/xml/data_extraction_rules.xml:7–62` 和 `apps/android/src/main/res/xml/data_extraction_rules.xml:63–114` 三组各 46 条 exclude，逐对比对无差异。每组 file 18、root 13、sharedpref 14、external 1、database 0。GitHub 旧档、model_configs、api_settings、external_http_api_preferences 各覆盖两根与主文件、.tmp、.bak，共 24 条。另有 WebView、Nightmare、下载任务、诊断、损坏副本及恢复目录排除。三组一致仍可共同遗漏新文件。

“候选”指该域没有对应显式排除，实际受系统平台、配额、传输实现和文件是否存在影响。“免”指 noBackupFilesDir。“原始”仅讨论应用快照，默认模式包括修复入口。Room 两种模式均只存主数据库，矩阵只判断 owner 的原始存储，无法据此排除用户自己输入到聊天正文的内容。

| 数据域 | Room 定时 / 手动 | 原始默认 / 显式含模型 | 原始恢复 | 旧系统规则 | 云 | 设备转移 | 领域路径与证据 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 主库及谱系 | 单库 / 单库 | 存在则暂存 / 同左 | 隔离迁移验证后替换 | 候选 | 候选 | 候选 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:51–98` 的 backupIfNeeded 区分日期和手动唯一名，`docs/doc-src/contracts/ai_execution.md:603` 规定普通文本归档只导主对话 |
| 题库双库、ObjectBox | 无 / 无 | 文件遍历 / 同左 | 题库另验，ObjectBox 文件覆盖 | 候选 | 候选 | 候选 | `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:39`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:25–33`。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:953–955` 跳过特定 lock.mdb |
| GitHub 新档及旧档 | 无 / 无 | 免及排除 / 同左 | 旧档按规范路径跳过 | 免及排除 | 同左 | 同左 | `apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubAccountStore.kt:18`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/GitHubAuthPreferences.kt:59–70` 和 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:62–64`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:765–776` |
| Bilibili、Kiyori、压缩密码库 | 无 / 无 | 免 / 免 | 五根之外 | 免 | 免 | 免 | `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountStore.kt:56`、`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountSecurity.kt:64`、`apps/android/src/main/java/com/kiyori/data/preferences/ArchivePasswordVault.kt:49` |
| Bangumi 与 WebDAV 同步凭据 | 无 / 无 | 密文候选 / 同左 | 可覆盖本机密文 | 候选 | 候选 | 候选 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeBangumiAccount.kt:108` 委托 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:48–80`。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt:172–179` 的番剧专用导出只编码资料状态 |
| 模型配置与密钥池 | 无 / 无 | 排除 / 纳入 | 未核对模型标志 | 排除 | 排除 | 排除 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ModelConfigData.kt:106–120` 和 `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:93`。独立 JSON 导出另有明确确认 |
| 环境变量含天气 Key | 无 / 无 | 候选 / 候选 | 随共享偏好覆盖 | 候选 | 候选 | 候选 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherConfigStore.kt:83–86`、`apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt:51–60` |
| 外部 HTTP 令牌新档及迁移前旧档 | 无 / 无 | 免及旧档候选 / 同左 | 旧偏好可能回填 | 免及排除 | 同左 | 同左 | `apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt:32–48`、`apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt:185–219`。旧字段仅在迁移窗口存在时成立 |
| 设备注册与引擎映射 | 无 / 无 | 免 / 免 | 必须另做映射失效 | 免 | 免 | 免 | `apps/android/src/main/java/com/kiyori/platform/accounts/secure/DeviceRegistrationStore.kt:138` 和 `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:176–204` |
| 番剧资料、剪辑工程 | 无 / 无 | 候选 / 同左 | 同名文件覆盖 | 候选 | 候选 | 候选 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt:45`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:35–36` |
| Room 暂存及回滚证据 | 非正式条目 | 数据库根遍历时可能遇到 / 同左 | 不应参与业务恢复 | 候选 | 候选 | 候选 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:62–67`、`apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:362–365` 为动态子目录。原始恢复证据 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:515–517` 优先免备份，异常时使用 files 下已有系统排除的目录 |

`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:1052–1062` 在调用 `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsHelpers.kt:40–46` 前显示警告，后者将 `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:996–1008` 的完整快照写为 JSON。`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:1108–1128` 明示原始快照的公开下载位置和未加密性质，第 170、723、1144–1148 行默认关闭、重置并传递模型选项。`apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt:103` 使用默认选项。上述主动导出和默认入包风险应分开验收。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RoomDatabaseBackupWorker.kt:20–25` 将调度任务交给同一 backupIfNeeded。`apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt:44–45` 规定每日备份缺省行为。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:34` 的 api_settings 单凭名称不能推断存有 API 密钥。`apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:359–378` 的损坏副本优先放免备份区，只有落到 files 的异常分支需要额外防护。

### 2.3 校验、故障阶段与自愈矩阵

| 时间点 | Room 路径 | 原始快照路径 | 失败后的现行处置与待核验边界 |
| --- | --- | --- | --- |
| 采集、发布 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:137–166` 验 SQLite、压缩包大小及主条目，再原子发布。`apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:177–264` 优先 VACUUM INTO，旧引擎独占、核检查点及前后 WAL | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:195–242` 五根，主库复用一致性副本。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:371–398` 跳过已暂存主库的在线文件组，结束后同步 | 主库只代表采集时点。原始遍历以 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:902–911` 的读前长度记预算，源文件变化和压缩比仍需回读核对 |
| 隔离解包 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:371–436` 限 32 项，输入、单项、展开合计各 2 GiB。识别主库和可选 WAL，忽略项也计预算 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:74–78` 和 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:696–835` 限 10 万项、输入 4 GiB、单项 2 GiB、总量 8 GiB、清单 512 KiB，检查重复名、路径、版本、包标识和非空计数 | `apps/android/src/main/java/com/kiyori/platform/storage/ArchiveExtractionBudget.kt:89–135` 检查声明、实际字节与压缩比。失败应留在线代不变。非零解包量未必等价于可恢复计划 |
| 候选预检 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:475–565` 检查物理结构、版本、核心表、Room 身份、33/34 新列和外键，再调用 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1448–1494` 迁移副本及校验新表，版本 37 见第 1402 行 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:463–489` 对主库复用同一入口，对题库逐库检查。`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:805–905` 校验 SQLite 和 WAL 帧对齐，普通库目录仅枚举直属文件 | 不把纯 JVM 的 SQLite 桩分支视作引擎通过。逐库完整性无法证明目录内所有文件属于同一代 |
| 排空、预写 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:439–458` 排他并关闭主库，关库失败即停。第 70–119 行先列出主库、WAL、SHM 和原摘要，再写 preparing | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:538–563` 关闭 Room、ObjectBox、题库，先写 preparing。第 1054–1083、1126–1168 行复制、同步、复核旧文件摘要并先记 swapping 再改动 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:251–292` 先拒绝新写再拿写锁，挂起租约排空限 5 秒，非全程超时。`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:425–451` 同步临时文件后移动，断电持久性需实测 |
| 替换或异常 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:121–151` 移走旧代，记录 swapping 后放新库、可选 WAL，SHM 交 SQLite 重建。第 152–242 行回滚并比对原摘要 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:565–622` 依次处理五根，按已存在来源覆盖，未列出的目标通常保留，另有旧 sidecar 清理。第 634–674 行对已记账项逆序回滚 | 确认回滚才按失败退出。回滚不全、终态写失败或 Error 见 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:304–333`，保持 RECOVERY_REQUIRED。仅对已接入的 writer 有效 |
| 终态与重启 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:245–257` 写 committed 才清理，随后第 459–463 行另行轮换映射 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:623–633` 成功写 committed，或第 638–652 行已回滚且确认后也写 committed | committed 表示文件处理终结，不能据此区分换入与完整回滚。成功后 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:293–301` 保持 RESTART_REQUIRED。清理失败有返回值，不能推断每次都能重试 |
| 冷启再判 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:315–325` 主进程先调用，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1500–1512` 开库再核 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:497–512` 先 Room 后原始，前者拒绝即停止。第 534–655 行区分损坏、已提交、逆序恢复、终态持久化失败 | 损坏记录保留并关闸。committed 只清理，否则缺副本要有原摘要匹配。第 664–673 行分别尝试删回滚目录和记录，目录失败但记录已删时可能留下未索引副本。主进程记录拒绝后仍继续部分初始化，不能假设全局停机 |

## 3. 制度性与根因诊断

1. **同一 owner 存在多种迁移边界。** `CONTEXT.md` 的唯一事实和敏感信息约束、`docs/doc-src/contracts/github_account.md:61–68`、`docs/doc-src/contracts/bilibili_account.md:17`、`docs/doc-src/contracts/kiyori_account.md:7` 与 `docs/doc-src/architecture/kiyori_file_manager.md:699` 已有正向实现。`docs/doc-src/contracts/kazumi_anime.md:284` 保护番剧专用路径。新增 owner 选择存储时缺少同时声明系统迁移、普通快照和历史回灌策略的门禁。用密码学保护本机数据不能代替备份范围决策。
2. **主库的文件终态和业务终态分离。** `docs/doc-src/contracts/unified_accounts_and_engines.md:47` 规定恢复后立即使本机映射失效。当前两个入口只共享候选验证。`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:355–382` 的交易事实没有区分成功替换和完整回滚的后置义务。单看 committed 无法可靠补偿。
3. **维护协调器按调用者自愿接入。** `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:191–233` 的同步与挂起租约覆盖临界区。领域锁只对参与该锁的读写有效，目录遍历、恢复和领域后台写各走自己的临界区。`docs/doc-src/contracts/ai_execution.md:633–636` 规定的迁移预检已有实现，但无法为其他数据根提供一致性。
4. **“可解包、可应用、可自愈”需要三种判据。** 现有预算保护解包资源，SQLite 检查个别候选，事务记录处理覆盖和回滚。缺少应用前的受理计划、分组副本验证和按交易确认后置动作。建议保留原 owner，使用不可变计划传递范围与结果，不另建业务状态。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F23-01` | P1 | `apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt:51–60`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:347–355` | 已保存的天气 Key 具备进入系统迁移和默认公开快照的条件，旧 HTTP 令牌另有迁移前窗口 | 敏感文件策略分裂 | 中 | 需兼容设计 |
| `F23-02` | P1 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:459–463`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:616–633` | 主库换入后映射失效无共同成功条件，旧本机绑定可能仍通过代际检查 | 提交边界 | 高 | 需兼容设计 |
| `F23-03` | P1 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:563–578`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:1180–1193` | 自愈先用副本覆盖再验摘要，坏副本可能破坏仍完好的原代 | 回滚证据使用顺序 | 中 | 需兼容设计 |
| `F23-04` | P1 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt:75–90`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioPersistence.kt:116–169` | 资料与工程写入只有域内锁，同进程恢复后旧内存仍可能覆盖新文件 | 维护准入 | 中 | 需兼容设计 |
| `F23-05` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:214–235`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:54–63` | 题库双库采集、关闭缺少成功确认，单文件体检难以识别混代 | 采集和关闭协议 | 高 | 需兼容设计 |
| `F23-06` | P2 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:48–80` | 本机加密凭据可进入三个系统规则覆盖范围和原始快照，换机可用性及本机覆盖待验 | 密文存放边界 | 中 | 需兼容设计 |
| `F23-07` | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:808–836`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:1098–1123` | 解包计数并非可应用条目数，模型开关和控制文件未纳入统一受理计划 | 清单语义 | 中 | 需兼容设计 |

**F23-01**　`apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt:15–16`、第 107 行将应用环境变量写在普通 env_preferences。天气 owner 把用户配置的 Key 传给 updateEnvs，经 putString 与 apply 写入，未见字段脱敏投影。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:944–994` 的路径过滤有 GitHub 和模型分支，未覆盖该共享偏好，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:589–604` 也会覆盖偏好根。仅来自 System.getenv 且未持久化的值不能据此认定入包。外部 HTTP 当前令牌在免备份区，风险限旧字段仍在且尚未成功清除。禁止把“旧字段可能存在”扩大为当前所有令牌都有明文备份。

**F23-02**　`apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:183–204` 的当前代存在时沿用，readBindingLink 在第 215–222 行比较代际。Room 事务的终态已写且证据已清后，调用者使用未消费结果的 runCatching 轮换。原始恢复写入 databases 后直接确认。若恢复发生在同一设备，历史记录与尚存的本机映射身份相符，不能仅凭当前代比较断言已失效。其他注册、修订和授权检查仍有效，未认定实际误连或执行。避免对无主库的恢复、回滚成功或只有普通偏好的恢复无条件轮换。

**F23-03**　预写后并非每个目标都已发生变化。原始路径先存全部回滚副本，某个未覆盖目标仍可能与记录摘要一致。启动恢复有副本时先调用 restoreAction，再检查目标。`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:697–704` 的 copyWithSync 直接打开目标输出流。若副本在初验后发生存储损伤，可能在发现不一致前已丢失完整原件。无副本分支反而会先认可同摘要原件。检查顺序应同时覆盖即时和启动回滚。不得把“目标摘要不符”自动解释为可以无条件覆盖或删除。

**F23-04**　番剧仓库 update 经 Mutex、NonCancellable 和 AtomicFile 完成保存及内存发布。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2599–2615` 的 persistNowSafe 调用 saveProject，第 2653 行确认目录来源。工程有防倒退修订与原子移动，但它们未读协调器的 RESTART_REQUIRED。既有 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:185–186` 只是设置页观察者。两组路径均在原始 files 覆盖范围内，必须在真实保存生命周期获取租约，不能只锁 UI。`apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt:94–118` 的成功、失败、保留数量写同属需要核对的 DataStore 写端。

**F23-05**　`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:28–29` 分别定位 catalog.sqlite3 和 study_state.sqlite3。原始导出只对题库检查点游标执行 moveToFirst，未消费 busy、总页和完成页，异常记录后继续。稍后才遍历文件，空闲检查点也无法冻结后续写入。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2291–2299` 已请求停止索引、取消三个作业并关库，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:65–70`、第 116–121 行在取得缓存连接前也检查了准入。但 close 捕获两个关闭结果后即清引用，不能证明关闭成功。对象库已有 closeAll 和锁文件过滤，普通文件遍历未证明得到事务快照，作为相同采集契约的验证项，不另计发现。

**F23-06 与 F23-07**　独立番剧备份不携带账号，设备密文被普通 files 收集是另一条路径。原始清单 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:97–109` 有兼容默认值，实际导出默认关闭模型。解包在 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:765–780` 先处理 GitHub，随后以解出的 payload 文件数判断非空。恢复计划还会排除保留的终端目录，只消费五个根。当前未见按 includes 与 includeModelCredentials 对最终可应用集合做一致性确认。混入未支持的旧域、仅保留项或控制目录时可能无有效替换却要求重启。历史快照缺字段不能直接视为用户同意迁移设备凭据。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:371–388` 对 databases 的跳过集合只列在线主库组，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:878–898` 递归遍历。若上轮清理未尽，Room 暂存目录与内部恢复材料均需从可应用计划独立剔除。

## 5. 分阶段打磨与重构方案

下表为后续工单，所有目标均为源码仓相对路径，新增项明确标注。本篇不改变应用。每个文件只有一个工单可写，后续批次调用已发布的接口。涉及协调器和 Raw 的改动排在 05-D 合并后，重读其租约合同。22 若已调整题库生命周期，由 23-E 在其合并后接续，禁止并行改同一文件。

### Phase 1（低风险快赢）

| 工单与发现 | 唯一写入清单 | 接口、收益与回退 |
| --- | --- | --- |
| 23-A / 01、06、07 | `apps/android/src/main/res/xml/backup_rules.xml`、`apps/android/src/main/res/xml/data_extraction_rules.xml`、`apps/android/src/main/java/com/kiyori/data/backup/BackupEntryPolicy.kt`（拟新增）、`apps/android/src/test/java/com/kiyori/data/backup/BackupEntryPolicyTest.kt`（拟新增） | 将三组系统排除同步扩至 env_preferences 及伴随文件、番剧密文主件和原子伴随件。建立纯函数 classify(root, relativePath, purpose, explicitModelChoice) 返回允许、保留本机或拒绝。覆盖两种 DataStore 根、旧 HTTP、诊断与本机控制文件，保留普通配置和明确选择的模型语义。系统 XML 增补固定的 Room 记录名及 23-D 规划的固定私有事务子目录排除，不能以字符串通配符替代路径匹配。先做比较测试，23-F 接线之前不宣称应用快照已修正。回退保留敏感排除，撤销有争议的非敏感分类 |
| 23-B / 06 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt`、`apps/android/src/test/java/com/kiyori/feature/anime/AnimeSyncCredentialsTest.kt` | 在原类和同一锁内迁移至 noBackupFilesDir。优先已确认新档，新档缺失且无已迁移标记时才读取旧 AtomicFile，写入、回读并确认后再标记，退出也保留空态事实。旧密文无法读则保留、显式失败。回退使用能识别新位置的兼容读版本，不把密文移回可备份根 |

### Phase 2（核心治本）

| 工单与发现 | 唯一写入清单 | 接口、收益与回退 |
| --- | --- | --- |
| 23-C / 02、03 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt`、`apps/android/src/main/java/com/kiyori/data/backup/RestoreCommitProtocol.kt`（拟新增）、`apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt`、`apps/android/src/test/java/com/kiyori/data/backup/RestoreCommitProtocolTest.kt`（拟新增） | 定义 prepareRollback(entries) 对全部原件和副本先分类，再在同卷临时文件校验后替换。原件匹配即保留，无可证副本即锁定，旧记录缺摘要走显式兼容核验。用 ensureRestoreGeneration(txId) 幂等确认设备映射换代。增加可区分前向提交与已回滚的持久标志及待办，先部署读取支持，再允许写新字段。未确认阶段重启先完成义务或锁定，绝不因清理失败重复轮换。回退先清空未决事务，再回退写端，保留兼容读端 |
| 23-D / 02、03 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt`、`apps/android/src/test/java/com/kiyori/data/backup/BackupCompatibilityAndAtomicityTest.kt` | 在数据库同一文件系统内为新增暂存和回滚目录设置固定排除父目录，旧记录及未决文件仍按旧路径读取。将现有文件交换的成功确认委托给 23-C，在可恢复的提交决定落盘后、清理前确认换代。回滚成功单独记终态。任何事后动作失败不放行开库，不用裸异常退出独占区。回退在维护窗口内依据原记录先完成恢复，禁止清记录强开 |
| 23-E / 05 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt`、`apps/android/src/test/java/com/kiyori/data/backup/DomainCaptureTest.kt`（拟新增） | 由原 owner 提供 captureForBackup(stageDir) 和 closeForRestoreOrThrow()，共享域内写序，题库两库在同一静默时段确认检查点和封存，核对现有 schema_meta 及关键表。异步作业先在可挂起阶段确认停止，再进同步替换，避免持维护锁等待依赖该锁的任务。ObjectBox 按 profile 使用当前依赖已验证的备份能力或经验证的静默副本。无法确认时显式中止整包，保留上一可用备份。回退禁发布未验证新包，原库原位不变 |
| 23-F / 01、02、03、05、06、07 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt`、`apps/android/src/test/java/com/kiyori/data/backup/RawRestorePlanTest.kt`（拟新增） | 唯一原始入口接线工单。先接 23-A 的双向分类，再接 23-C、E。导出只用已确认副本，按实际读量复核预算。planRestore(manifest, stagedEntries) 先规范化、检查冲突、排除在用暂存及控制文件、逐库绑定 sidecar，再得到非空可执行清单。清单外文件不应用。无主库不换代。失败回退到保留排除与预检的读端，停止未确认的写入，不静默遗漏数据或误报成功 |
| 23-G / 04 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioPersistence.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt`、`apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt`、`apps/android/src/test/java/com/kiyori/data/backup/OwnerMaintenanceTest.kt`（拟新增） | 复用 withSuspendWriteAccess 覆盖资料提交到 owner 发布、偏好 edit 完成，withWriteAccess 覆盖工程保存、删除、还原和移动。统一先取租约再取领域锁，禁止跨挂起持线程锁。拒绝写入须向现有状态报告，Boolean false 不得标 SAVED。回退时未证明静默则拒绝原位恢复，保留本机数据 |

### Phase 3（长尾清债）

| 工单与发现 | 唯一写入清单 | 接口、收益与回退 |
| --- | --- | --- |
| 23-H / 01、07 及全链验收 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt`、`apps/android/src/androidTest/java/com/kiyori/data/backup/BackupRestoreContractTest.kt`（拟新增）、`docs/doc-src/contracts/unified_accounts_and_engines.md` | 主库发布前复用已有预算核验展开大小和压缩比，失败不更新成功时间、不清旧包。补全设备验收、两种主库恢复及回滚对引擎代际的约束。回退仅撤新发布逻辑，保留兼容读取和历史样本。汇总测试先按阶段落地，生产切换须等关联验证通过 |

## 6. 兼容性、风险与红线核对表

| 边界 | 保留项和约束 | 回滚前提 |
| --- | --- | --- |
| 所有权与秘密 | GitHubAuthPreferences、BilibiliAccountRepository、AnimeSyncCredentials、EncryptedKiyoriAccount、EnvPreferences、ModelConfigManager、ArchivePasswordVault、LocalEngineLinkStore 各自持有事实。分类器只看元数据。敏感字段不能写入诊断、测试快照或报告 | 先保留可信本机记录，旧包不覆盖设备身份。凭据迁移失败不清旧档、不假装空态 |
| 备份协议 | 保留 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:53–59` 历史包标识、v1 清单、旧数据库名与 WAL 兼容、原有按路径覆盖和终端显式选择。不自动扫描、合并或清除 Download/Operit。子会话谱系仍随原始主库 | 先验证历史副本。旧 journal 未决时不切读端，不用新库降级覆盖上一兼容备份，不删恢复凭据 |
| 多进程 | 排他基础归 05-D。本篇要求 owner 确认。:reader 不反向依赖 :app，:nightmare 保留原版 MainActivity、HarnessViewModel、执行器、命名空间及 XML 排除，:webtoapp:shell 不带宿主，libraries/terminal 只核父仓引用 | 未取得静默确认拒绝交换。不同数据根不得私设第二套排他机制 |
| 持久身份与离线能力 | 保留 com.kiyori、com.ai.assistance.operit 及其 .terminal、src/compatibility 的 Java/AIDL 和 Kotlin 稳定入口、JNI、native 协议、.operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION。原生 Kotlin/Compose 与现有 Rust/JNI 不变，自有 APK 固定 0.1.0 / 1 | 不升级 ObjectBox，不改 UID 及备份。Office、Ubuntu、FFmpeg、ONNX、Mihomo 保留。快照排除不代表删除离线能力 |
| 资料、工程输入与验证 | 不改两份根 README。若另案修改须五项说明并双语核对。不改 docs/TODO/history、许可证、work 恢复证据。新克隆缺 local.properties、AAR、apps/android/libs/office-runtime-arm64 不算缺陷 | 按原工程合同补足受保护输入后再做设备验证。未给出实测证据的项维持待验 |

## 7. 防退化制度与自动化守卫设计

- **现有守卫先保留。** `apps/android/src/test/java/com/kiyori/data/backup/BackupCompatibilityAndAtomicityTest.kt:20–60` 保护 GitHub、包名与原子替换，`apps/android/src/test/java/com/kiyori/data/backup/RoomDatabaseBackupPreferencesTest.kt:11` 保护未设置时默认关闭和历史选择。`apps/android/src/test/java/com/kiyori/integration/http/Round2AuditVerificationTest.kt:84–232` 已覆盖流同步、回滚留档、旧引擎检查点与错误候选，`apps/android/src/test/java/com/kiyori/integration/http/Round3AuditVerificationTest.kt:112–270` 已有重启屏障、竞争维护、首移前记录、损坏及缺副本、SQLite 结构检测。这是测试定义的核对，未执行。
- **准入表驱动。** 23-A 在 JVM 读取合并前 XML，将每条规则展开为渠道、domain、path 三元组，逐项比对 owner 清单要求和三组对称性。不把 46 当永久阈值。合成普通值与敏感标记各一组，默认包、显式包、旧文件、临时副本、恢复计划逐项验收。新增资料目录或账号持久化路径必须给出正反例。仅用变量名或关键词不得自动判定为秘密。
- **恢复状态机。** 23-C 与 23-D 对文件读取、复制、同步、移动、终态持久化、轮换和清理注入可控失败。逐点重入两次，比较原代、新代、设备映射代际、可写状态和剩余证据。断言仅允许已验证原代、后置动作已确认的新代，或持证锁定。坏副本遇完好原件时目标写次数为零。事务终态与后置动作不得依赖 UI 回调。
- **领域守卫。** 23-E、F、G 以闩锁冻结受控写入，依次观察 ENTERING_MAINTENANCE、QUIESCENT、REPLACING、RESTART_REQUIRED、RECOVERY_REQUIRED。完成前不能换入，禁写时不得更新成功修订。归档类测试比对实际读量、受理条目、被保留条目和已写目标，只有明确可应用内容才允许关库。不把调用点数量当作通过门槛。

## 8. 后续实测与 `verification_pending` 清单

以下全为后续建议。在授权开发环境、受保护输入齐全、仅含合成资料的隔离测试设备上串行执行。新增测试名以第 5 节工单实现为前提。设备项共用 23-H 的 BackupRestoreContractTest，采用 AndroidJUnitRunner 的方法筛选。仅保留类别、计数、状态和通过与否，不记录值、文件正文、账号或用户日志。

| 验证单元 | 状态 | 建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V23-01 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*BackupEntryPolicyTest" --tests "*BackupCompatibilityAndAtomicityTest" --tests "*RoomDatabaseBackupPreferencesTest"` | 三组系统规则同步，旧 GitHub、旧 HTTP、天气偏好、同步密文、恢复目录在默认包和模型包均不迁移。显式模型选择只改变约定的模型配置，普通资料与历史合法包名保留 |
| V23-02 | verification_pending | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.backup.BackupRestoreContractTest#systemTransfer"` | API 30 与 31 以上隔离设备，在批准的测试传输环境分别核对旧版、云及设备迁移。测试前后由 owner 返回合成标记是否存在。普通对照能恢复，设备档、环境变量及原子伴随件不迁移。缺实际传输环境时只记声明核验，继续待验 |
| V23-03 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*RestoreCommitProtocolTest" --tests "*Round2AuditVerificationTest" --tests "*Round3AuditVerificationTest"` | 覆盖 preparing 到 committed 及 needs_recovery，原件完好副本损坏时零覆盖，证据不足保持锁定。清理失败后二次启动不反向恢复已提交代 |
| V23-04 | verification_pending | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.backup.BackupRestoreContractTest#restoreGeneration"` | Room 旧版升级至 37 及同版、含主库的原始快照均在正常访问前换代一次。提交后中止、设备存储不可写、再启动不得暴露旧映射。纯资料包及完整回滚不误换代 |
| V23-05 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*OwnerMaintenanceTest" --tests "*AnimeSyncCredentialsTest"` | 番剧、工程、偏好写端纳入排空，租约超时不进入替换，成功后旧驻留任务不能覆盖新代。凭据迁移中止、已退出、旧档残留时不复活旧账号 |
| V23-06 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*DomainCaptureTest" --tests "*RawRestorePlanTest"` | 题库忙、关库失败或任一配对成员未确认时不发成功包。空有效计划、未声明域、模型选项冲突、恢复控制文件不会形成写入。兼容旧档和非敏感正常条目有正例 |
| V23-07 | verification_pending | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.backup.BackupRestoreContractTest#roundTrip"` | 以真实 Android SQLite 与现有 ObjectBox 做并发写下定时、手动和原始导出再导入，按 profile、题库目录和练习状态核对合成代次。覆盖空间不足、预算边界、WAL、进程中断和冷启。只允许可重开的一致副本或明确失败且上一代可读。设备断电和厂商传输没有独立现场证据前不关闭对应验收 |

### 可核验源码摘录

#### F23-01 · EnvPreferences.updateEnvs

`apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt:54-57`

```kotlin
        variables.forEach { (key, value) ->
            val name = key.trim()
            if (name.isNotEmpty()) {
                if (value.isBlank()) editor.remove(name) else editor.putString(name, value)
```

该分支把非空配置交给共享偏好写入。仅从环境读取且未保存的值不在这条证据内。

#### F23-01 · RawSnapshotBackupManager.exportToBackupDir

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:349-354`

```kotlin
                            addDirToZip(
                                zos = zos,
                                dir = sharedPrefsDir,
                                entryPrefix = ENTRY_SHARED_PREFS,
                                includeModelCredentials = options.includeModelCredentials,
                                exportBudget = exportBudget
```

导出枚举共享偏好目录。需联查逐项过滤和系统迁移规则，单凭模型凭据开关不能证明天气配置已排除。

#### F23-02 · restoreFromBackupFileInternal 与 rotateRestoreGeneration

`apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:460-463`

```kotlin
                runCatching {
                    com.kiyori.platform.engines.LocalEngineLinkStore(context.applicationContext)
                        .rotateRestoreGeneration()
                }
```

主库换入后未消费轮换结果。验收应让轮换失败可见，并证明旧绑定在重新核对前不能复用。

#### F23-03 · recoverPendingJournalStrict

`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:570-575`

```kotlin
                        restoreAction(backup, target)
                        if (!target.isFile) {
                            allRestored = false
                            lastErr = IOException("Restored target missing after copy: ${target.absolutePath}")
                        } else if (entry.originalSha256 != null && sha256Hex(target) != entry.originalSha256) {
                            allRestored = false
```

有副本分支先恢复后校验目标。应覆盖原件完好而副本已损的情形，并保留可核对的原件和日记。

#### F23-04 · AnimeRepository.update

`apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt:82-85`

```kotlin
            currentCoroutineContext().ensureActive()
            withContext(NonCancellable + ioDispatcher) {
                persist(next)
                val collectionChanged = mutable.value.library != next.library
```

这里保护一次提交免受中途取消。恢复互斥应覆盖从准入到内存发布的整个保存周期。

#### F23-04 · MediaStudioPersistence.saveProject

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioPersistence.kt:120-123`

```kotlin
        val prevRev = lastSavedRevisions[project.id]
        if (!force && prevRev != null && project.revision < prevRev) {
            return false
        }
```

域内修订可拒绝倒退。还需证明恢复换代后，先前进程内持有的工程不能凭较大修订继续覆盖磁盘。

#### F23-05 · exportToBackupDir 的 wal_checkpoint

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:226-228`

```kotlin
                                    db.rawQuery("PRAGMA wal_checkpoint(TRUNCATE)", null).use { cursor ->
                                        cursor.moveToFirst()
                                    }
```

只移动游标，未读取忙状态和页数。两库要有同次冻结、检查点及采集证据。

#### F23-05 · QuestionBankDatabase.close

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:54-58`

```kotlin
    fun close() = lock.withLock {
        runCatching { catalogConn?.close() }
        runCatching { stateConn?.close() }
        catalogConn = null
        stateConn = null
```

任一关闭抛错，仍会清空两个引用。需独立确认两端关闭均成功才能放行替换。

#### F23-06 · AnimeSyncCredentials.file

`apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:48-49`

```kotlin
internal class AnimeSyncCredentials(context: Context, private val keyProvider: () -> SecretKey = ::key) {
    private val file = AtomicFile(File(context.filesDir,"anime/sync-secrets.bin"))
```

本机密文位于 files 域。应核对整机迁移和原始快照的排除规则，不能据此推断专用番剧备份含凭据或密文可在另一台设备解开。

#### F23-07 · extractZipToWorkDir

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:829-831`

```kotlin
        if (extractedPayloadFiles <= 0) {
            throw IllegalArgumentException("Invalid backup zip: archive contains no restorable payload files")
        }
```

这里拒绝未解出载荷的归档。还需核对后续实际可替换的条目数。

#### F23-07 · replaceDirContentsWithRollback

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:1112-1116`

```kotlin
                val relNormalized = rel.replace(File.separatorChar, '/')
                val top = relNormalized.substringBefore('/', missingDelimiterValue = relNormalized)
                if (preservedTopLevelDirNames.contains(top)) {
                    return@forEach
                }
```

保留目录在替换计划阶段跳过。仅含保留项的载荷应在关闭数据库和进入重启流程前识别。
