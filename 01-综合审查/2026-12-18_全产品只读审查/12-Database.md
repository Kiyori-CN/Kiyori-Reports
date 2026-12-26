# 12　数据库备份的可恢复性与维护状态

## 对用户的承诺应分成三步

生成文件、通过恢复前校验、已可从该文件恢复，是不同证据。维护者应分别核对。当前 Room 路径已有独立暂存、SQLite 完整性检查、Room 迁移探针、替换前日志和不完整回滚保护。下文集中检查这些机制之间仍可能分歧的边界。应用文件快照另见下一份专项。

| 阶段 | 应提供的事实 | 不应提前展示 |
| --- | --- | --- |
| 备份 | 文件仍存在、实际位置、大小、校验范围、保留策略 | 只完成压缩就承诺未来一定可还原 |
| 恢复前 | 来源、代次、覆盖内容、当前数据是否有独立恢复点 | 把“已开始校验”写成“已恢复” |
| 替换中 | 旧数据已经保护、当前阶段、禁止重复提交 | 仅因页面退出就解开维护状态 |
| 结束 | 明确已回滚、待核对、需重启或已恢复可用 | 将不确定的结果归为普通失败再试 |

## 替换、回滚和启动

### DB-01 · P1 · 条件风险 · 主库已换入后若最终提交日志写失败，维护状态可能先于恢复结论解除

**影响** 磁盘空间耗尽等原因导致写入最后一笔日志失败时，用户可能收到普通“恢复失败”，但磁盘上已放入新库，日志还描述未完成替换。此时若恢复正常业务或再次尝试恢复，结果取决于何时重新开库或重启，无法仅凭弹窗判断数据代次。

**证据** `RoomDatabaseFileSwapTransaction` 在替换前持久化 PREPARING，原件移走后持久化 SWAPPING，再放入新库。最终 `persistJournal(PHASE_COMMITTED)` 位于文件交换的 try/catch 之后，IO 异常不经该回滚分支。维护协调器仅对 `RestoreRollbackIncompleteException`、`Error` 和已显式标记恢复的状态维持锁定，普通异常在 finally 恢复原状态。重新获取 Room 的路径会再次检查遗留日志，这能降低部分风险，但不能替代当前维护状态的一致性。

**建议** 把“已开始替换且还没有耐久终态”作为独立事实。进入该区间后，任何普通异常都必须先证明已完整回滚，或进入恢复待处理并保留原件和日志。提交日志发生异常时核对实际已持久阶段，不能盲目删除回滚目录。将故障状态反馈到应用级界面。

**验收** 注入只在最后一次日志写入时报错的存储层，以及日志临时文件刷盘前、替换日志前、替换日志后故障。校验现场是否允许打开业务库、是否允许第二次替换、重启后的日志判定及全部文件摘要。正常失败只在已验证回滚后出现。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:100-152,186-237,414-435` · `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:236-250,290-333,425-455,534-586` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1200-1225` · `docs/doc-src/contracts/platform_storage.md:17-23`

### DB-02 · P1 · 条件风险 · 关闭旧数据库异常只记日志，后面仍开始移动正式文件

**影响** 尚不能确认旧数据库连接已经释放时，继续操作正式 DB 和 WAL 会使恢复结果及旧对象的生命周期难以推断。能否触发实际数据损坏取决于连接和写入者状态，本次没有进行设备故障注入。

**证据** 恢复管理器对 `AppDatabase.closeDatabase()` 捕获普通异常并打印警告，随后仍调用 `commitWithRollback`。应用数据库的 `closeDatabase` 用 finally 将单例引用置空，因此引用已清除不能证明关闭已成功。应用文件快照恢复对关闭异常的处理又不同。

**建议** 关库失败应中止正式文件替换，提示“未能关闭当前数据库，未开始替换”。若连接状态不确定，保留必要的阻塞与重启提示。统一两套恢复的前置条件，覆盖持有旧 DAO 的对象。

**验收** 在旧连接关闭前、释放部分资源后分别抛异常。断言尚未移动 DB、WAL、SHM，旧摘要保持一致。后续操作要么有已确认可用的原库，要么给出明确的恢复入口。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:414-433` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1229-1235` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:394-409` · `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:156-188`

### DB-03 · P1 · 条件风险 · 启动回滚后，写终态和清理失败仍可能返回允许正常访问

**影响** 旧数据已经回写后，若最终阶段没有持久化且旧日志未能删除，进程可能允许继续工作。下一次启动再次看到未完成日志，可能尝试重复恢复或发现摘要已不匹配。另一种情况是回滚目录还在、日志已删，残留内容难以再发现。

**证据** `cleanupRollbackArtifacts` 使用 `runCatching` 忽略写 COMMITTED 的失败，随后直接清理。`cleanupCommittedArtifacts` 分别尝试删目录和日志，不要求前者成功才处理后者。`Recovered(cleanupComplete=false)` 依然满足 `allowsNormalAccess`。已有 COMMITTED 的普通清理失败和没有耐久终态的失败，后果不同。同步回滚也有类似的忽略终态写入分支。

**建议** 将“回滚内容已核对”“不再重复回滚的终态已耐久确认”“物理清理完成”拆开。只有前两者确认后才恢复正常访问。已确认终态但清理失败可继续使用，保留可重试的清理凭据及可见提示。

**验收** 对终态日志写入、回滚目录删除、日志删除做组合故障注入，随后在两次模拟启动间写入新测试数据。不能再次回滚已确认终态，也不能在未获确认时接受新写入。未清理物可定位。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:72-93,552-558,600-606,639-670` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:186-224`

### DB-04 · P1 · 条件风险 · 需重启提示只保存在设置页，页面重建可能让用户停在已锁定状态

**影响** 旋转屏幕、系统重建页面或宿主被替换时，用户可能丢失正在恢复或必须重启的提示。维护协调器仍可拒绝写入，用户看到的却可能是普通界面或若干互不相关的错误。

**证据** 操作使用 `rememberCoroutineScope`，状态与两个重启对话框由页面 `remember` 管理。返回手势在运行中已被拦截，但不覆盖所有重建。数据库操作在 IO 线程完成后才设页面成功和弹窗，取消异常直接抛出。协调器本身已持有 `RESTART_REQUIRED` 和 `RECOVERY_REQUIRED`。主进程启动恢复无法正常访问时，所见分支主要记录日志，随后仍有其他初始化。

**建议** 文件替换由应用级维护所有者持有，设置页只订阅进度与结果。根界面始终投影“恢复中”“已恢复，需重启”“恢复未完成，已暂停写入”。不要通过恢复一个本地弹窗布尔值来猜测数据是否已经提交。启动遇到恢复异常时先显示可操作的恢复说明，避免引导用户清数据。

**验收** 在解压、换库、提交成功到页面收到结果之间分别重建 Activity，测试退后台、切深色模式、宿主移除及返回。始终只有一个替换执行者，当前维护结果可见，未经重启不恢复普通写入。对坏日志只用测试夹具。

**位置** `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:108-120,147-176,195-202,1104-1140,1246-1296` · `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:117-153,293-330` · `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:174-185,201-206` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:290-322,414-433`

## 保留策略和文件身份

以下三组用例用[内存模型](evidence/backup_policy_cases.py)和[虚构清单](evidence/backup_policy_cases.json)验证规则的差异。没有列出、读取或改动用户真实备份。模型把待删除集合视为候选，实际删除是否成功取决于存储提供者。

### DB-05 · P1 · 静态确认 · 新旧目录同名备份的展示和保留规则不同，内容不同也会按同名清除

**影响** 新目录 A 和旧目录 B 各有 `room_db_backup_2026-11-28.zip`，B 修改时间更新。界面平时显示 A，只要触发清理就可能删除 A 并保留 B，即使总数量远低于保留上限。相同文件名无法证明两个数据库快照相同。

**证据** 列表先新后旧合并并 `distinctBy(name)`，随后排序。清理先按名称分组，保留修改时间最大者并删除其余项，再按全局数量处理。旧布局也参与。没有比较文件内容、可恢复性或历史来源，`delete()` 返回值没有检查。

**建议** 用一份候选清单服务于展示、恢复、保留与清理。用位置和快照身份区分项目。同名不同内容保留独立条目，标注“旧目录”。只有能证明为相同内容，且符合明确保留策略时才去重。清理失败要保留条目和原因。

**验收** 两目录同名同内容、同名不同内容、旧文件时间更晚、相同修改时间、删除被拒绝。展示对象与实际选中的恢复文件一致，数量低于上限时不因同名直接删除独立快照。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:251-287` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:285-315` · `apps/android/src/main/java/com/kiyori/data/backup/BackupDirectoryStats.kt:41-64` · `apps/android/src/main/java/com/kiyori/feature/settings/components/RoomDbBackupComponents.kt:41-67,87-107`

### DB-06 · P1 · 条件风险 · 刚生成的备份可能被本轮保留策略删除，调用方仍返回成功路径

**影响** 设备时间回拨、从电脑复制了一份修改时间更晚的历史记录、保留数为 1 等情形下，新备份可能不是排序首位。用户在恢复前刚点过“立即备份”，界面给出路径却可能已找不到文件。

**证据** 强制备份创建文件后调用 `enforceMaxBackupCount`，按最后修改时间降序清理，未保护刚创建的路径，随后直接返回原 `File`。自动备份甚至先写入今日成功状态再清理。自动与手动共享额度，备份入口的标题已体现两种类型，风险在于这一次承诺给用户的恢复点不一定仍然存在。

**建议** 当前已校验的新产物在本轮清理中必须受到保护。清理完成后复核返回对象，区分“已生成但清理失败”和“未保留”。决定保留次序时优先使用确认过的备份代次。若允许固定某份手动恢复点，明确与容量规则的关系。

**验收** 使用带未来修改时间的旧包、时钟回拨、保留数 1、自动与手动交替、删除失败。每个成功回执都能重新定位到同一内容，不能仅凭路径变量存在就标为成功。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:49-74,77-87,301-315` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:660-680` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt:85-94`

### DB-07 · P1 · 条件风险 · 保留数量使用可点击的默认值，首次读取前点减号可能误清多份历史备份

**影响** 若真实上限为 40，页面首次取值前先显示默认 10，用户此时点一次减号会写入 9 并触发立即清理。实际能否点进该时间窗取决于页面加载、切页速度和状态恢复。正常加载后快速连点也可能多次基于同一个旧值计算。

**证据** 自动备份开关初始为 null，数据未到时已有禁用。保留数使用 `DEFAULT_MAX_BACKUP_COUNT=10`，两个按钮的启用只看值与关键操作状态。减号使用当前组合捕获值减一，另起协程保存及清理。没有待提交状态、旧值复核或具体待删数量预览。页面有一般性的自动删除说明。

**建议** 保留数也以“未取得实际值”进入，加载完成再允许修改。连续增减先合并为草案，确认时列“将从 40 调到 39，预计移除 1 份”，显示待删类型和时间。对最新值做条件更新，重新核对清单后清理。错误留在面板可重试。

**验收** 人为延迟读取并从保存的备份页签重建，实际值置 40。读取前禁用，点一次减号只调整到 39，快速操作数值可信。取消或更新失败不清理，所删文件与确认前列出的集合相同。

**位置** `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:124,170-177,644-658` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsTabs.kt:378-386,396-445` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt:35-42,60-61,97-102` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:41-46,285-311`

### DB-08 · P1 · 静态确认 · 生成备份与恢复前的容量、压缩比及兼容性校验不对称

**影响** 存储量很大的历史库可能顺利生成 ZIP 并被计为成功，却在本版本恢复入口被拒绝。保留上限较小还可能使旧的可恢复副本提前离开清单。这是规则差异，未发现用户真实备份超限的证据。

**证据** 生成端重点验证 SQLite 文件头、完整性和正版本，再压缩发布。恢复端限制压缩输入、单项、展开总量均为 2 GiB，另保留默认压缩比和应用表、迁移校验。写 ZIP 对缺失文件使用 `return@forEach` 跳过，发布前未从 ZIP 回读检查必需条目。故障或极端数据更容易暴露差异。

**建议** 把可还原性要求抽成共同规则。生成前预检源规模，发布前验证必需条目及来源摘要、压缩表现和核心兼容条件。耗时较高的完整演练可作为显式操作，标明最近一次校验的范围。若当前版本无法恢复，应在覆盖旧备份或触发清理前报告。

**验收** 用边界夹具覆盖容量上下界、压缩比限制、压缩前源消失、同版本丢表和旧版本可迁移。只要显示“本版本可恢复”，同一份 ZIP 就应通过同版本的隔离验证入口。不要为通过测试放宽解压保护。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:95-117,238-266,318-343` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:244-246,347-375,404-412,439-533` · `apps/android/src/main/java/com/kiyori/platform/storage/ArchiveExtractionBudget.kt:70-76,149-175` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1162-1195`

### DB-09 · P2 · 条件风险 · 手动备份文件名只有秒级精度，重名时替换已存在文件

**影响** 两次很快的手动备份、系统时钟回拨或重新放回同名历史文件时，两个独立恢复点可能共用一个路径。手动操作可能覆盖已存在的内容。

**证据** 手动命名使用本地时间到秒，互斥锁串行执行并不保证跨越自然秒。手动与按天更新的自动备份都调用 `publishFileAtomically`，带 `REPLACE_EXISTING`。不支持原子移动时还存在第二条普通替换路径。页面按固定格式解析文件名。

**建议** 自动与手动发布语义分开。手动备份增加无冲突标识并采用不覆盖提交，清单兼容现存文件名。若底层不具备要求的提交能力，明确报告并保留旧文件。不要将生成时间作为唯一恢复点身份。

**验收** 固定同一秒连续创建两份不同内容的手动备份，提前准备同名文件，模拟不支持原子移动。两个手动成果都可恢复，旧文件保留。自动备份继续遵循同日策略。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:49-61,77-87,105-114,268-282` · `apps/android/src/main/java/com/kiyori/feature/settings/components/RoomDbBackupComponents.kt:41-63` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:267-287`

## 设置状态、文案与可见性

### DB-10 · P2 · 静态确认 · 手动成功不更新“上次成功备份”，旧错误也可能继续并列显示

**影响** 用户刚生成手动文件，成功卡片给出路径，下面的上次成功时间仍是横线或几天前，甚至同时显示更早的失败原因。恢复前不知道哪一个时间可信。

**证据** `force=true` 分支生成手动文件后直接返回。仅自动分支调用 `markSuccess`，该函数同时记录每日去重日期、时间并清空错误。手动异常会调用 `markFailure`。界面读取同一组成功与失败字段，标题同时涵盖自动和手动。

**建议** 把“上次自动备份日期”与“最近一次操作结果”分开存储。最近成功显示手动或自动、时间、文件是否仍可用。保留历史错误时标注时间和对应操作类型。不能直接在手动成功时写入每日去重键，否则可能改变自动调度。

**验收** 首次只做手动备份、手动失败后成功、自动完成后手动成功、手动成功再执行当天自动检查。成功时间、最近错误和每日去重独立且一致。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:49-73` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt:51-58,85-94` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:660-680` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsTabs.kt:361-366,516-532,558-568` · `apps/android/src/main/res/values/strings.xml:3699-3704,3725-3726`

### DB-11 · P2 · 条件风险 · 每日备份先写偏好再安排调度，失败后开关和实际调度可能不同

**影响** 调度服务返回错误时，用户会看到保存失败，但开关可能已切换。启用后若任务未安排，用户以为每天有备份。关闭时已有执行前读取偏好的保护，不能直接断言会继续备份。

**证据** 共用互斥锁内先写 DataStore，再调用调度器并等待操作结果。失败从调用方显示，已写偏好未区分“期望值”和“已安排”。启动时会再次同步，失败主要记录日志。实际 worker 会再检查偏好。

**建议** 将偏好意图与调度确认状态区分显示。上次注册失败展示“已开启，尚未成功安排”，提供显式重试，启动同步结果也投影到设置中。保留关闭与正在写入使用同一锁的约束。

**验收** 分别模拟保存偏好失败、注册失败、取消失败和下次启动同步成功。开关、状态说明、后台实际任务和最新备份时间相互可解释。故障不额外触发一次立即备份。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt:65-83` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupScheduler.kt:22-45` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:49-56` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:628-642` · `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:451-457`

### DB-12 · P2 · 静态确认 · 扫描统计可能创建公开目录，目录不可读又可能显示为零份

**影响** 用户只是查看备份设置，可能生成一组空目录。权限或存储异常时，“未发现备份”和“无法枚举”难以分辨，容易误判历史记录已经丢失。

**证据** Room 新位置使用纯路径 `roomDbPath`，旧位置仍调用会 `ensureDir` 的 `kiyoriRootDir`。统计页初始化会扫描聊天、角色、记忆和模型配置，各使用会建目录的接口。枚举返回 null 时按空集合处理。抛出的异常主要写日志，刷新完成时间也没有与请求代次绑定。

**建议** 为所有只读扫描复用不创建目录的位置解析器，区分目录未创建、存在且为空、不可访问、读取失败。保留上一次可用统计并注明更新时间与异常。只在实际导出时创建目录，明确显示创建失败。

**验收** 在没有备份目录的测试环境打开设置，文件树完全不变。模拟不可枚举、权限变化和两个扫描逆序完成，不把读失败当 0，旧结果不覆盖更新的成功结果。

**位置** `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:204-216,285-287` · `apps/android/src/main/java/com/kiyori/data/backup/BackupDirectoryStats.kt:26-42` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:251-277` · `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriBackupPaths.kt:10-28` · `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:117-123,534-557,569-605` · `docs/doc-src/contracts/platform_storage.md:179-183`

### DB-13 · P3 · 静态确认 · “最近三次备份”实际展示五份，强制重启却写“建议”

**影响** 数量与动作的文字不能准确传达限制，用户会尝试寻找不存在的稍后重启选项。

**证据** 统计取 `take(5)`，页签直接遍历传入列表，默认资源写“最近三次备份”“仅展示 3 份”。恢复成功的对话框不能通过返回或外部点击关闭，唯一动作“立即重启”，正文却只说建议重启。协调器已经限制正常访问。

**建议** 标题改成“最近备份”，确需数字时从真实展示上限派生，附“共 N 份”。重启说明可用“数据库已恢复。为使用恢复后的数据，需重启应用。”按所有支持语言同步，避免把物理存储数量和当前卡片展示数混用。

**验收** 给出 0、1、3、4、5、6 份可用备份，核对展示数量、总数与恢复对象。所有语言下能明确知道重启是必需动作，读屏顺序先说明已经完成的步骤再读重启操作。

**位置** `apps/android/src/main/java/com/kiyori/data/backup/BackupDirectoryStats.kt:62-64` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:620-625,1246-1270` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsTabs.kt:498-511` · `apps/android/src/main/res/values/strings.xml:3706,3721-3724` · `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:167-173`

## 下一轮最小验收集

先用可注入的内存文件操作和固定时钟把 DB-01 到 DB-09 的每个转折点做成单元用例。后续用隔离测试数据验证正常小库、迁移旧库、近容量上限大库、权限变化及页面重建。每次演练都记录开始前、替换中、重启后的文件摘要和应用内可读状态。生产数据不应参与故障注入。
