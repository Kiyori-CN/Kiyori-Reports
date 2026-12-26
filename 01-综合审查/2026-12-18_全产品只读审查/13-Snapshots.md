# 13　应用文件快照、数据范围和多库一致性

这里的“快照”指设置页生成的应用文件 ZIP。它与[单库备份](12-Database.md)、聊天导出、题库单独迁移有不同覆盖范围。审阅只检查代码与公共规范，没有打开真实备份、偏好或口令。

## 给使用者和维护者的关键区别

| 问题 | 当前可从代码回答的范围 | 产品建议 |
| --- | --- | --- |
| 能否直接分享 | 导出普遍覆盖多类运行数据，文件级 ZIP 没有统一内容加密 | 作为私密备份保管，分享走按领域裁剪后的专门导出 |
| 是否等于同一时刻的数据 | 分目录依次遍历，数据库文件和偏好可能来自不同写入时点 | 对需要关联的数据建立一致性边界并标出快照时间 |
| 是否会清空全部旧内容 | 恢复按包中存在的路径覆盖，未出现的目标大多原样保留 | 展示覆盖、保留、未包含与冲突，并避免把合并描述为完整回退 |
| 是否能由同一版本恢复 | 导入有容量、文件数和 SQLite 检查，导出未以同一套限制验收 | 发布前验证恢复必要条件，条件不足时明确告知 |

### SNAP-01 · P1 · 条件风险 · 应用快照可能带入模型访问凭据，入口未明确说明敏感范围

**影响** 用户为迁移或请求协助而分享一份看似普通的文件快照，可能同时分享模型配置中的私密信息、聊天及其他运行资料。是否含有已填写的值取决于本地使用情况，不能推断任何人的真实备份内容。

**证据** 设置页调用默认快照导出，使用普通 ZIP 依次收集应用文件和偏好。源代码已准确排除特定独立凭据存储及若干资源目录，但模型配置的序列化对象自身包括访问密钥和密钥池字段。配置管理器归一化后写入 Preferences DataStore。AndroidX 的默认文件布局位于应用 files 子目录。单独导出配置时已有事后警告，快照页面仅笼统说明加密数据迁移限制。当前资料能够证明覆盖交集，尚未用安装版本做合成数据导出核对。

**建议** 按数据所有者声明哪些字段可迁移、哪些仅保留当前设备、哪些必须用户明确选择。普通快照默认剔除访问凭据并在恢复后提示重新配置。若产品决定支持完整私密迁移，提供隔离的明示选择与受保护的保存流程。写出前展示范围和实际保存位置，写出后仍强调不要把原件用作一般反馈附件。不得将值写入测试报告、日志或界面摘要。

**验收** 使用完全虚构的配置和占位值验证普通快照、显式完整迁移及旧版导入。普通快照不携带敏感值，旧版恢复不会把当前设备的授权设置悄悄替换，现有专用排除回归保持通过。静态布局参考 2026-12-18 核对的 [AndroidX Preferences 文件实现](https://raw.githubusercontent.com/androidx/androidx/androidx-main/datastore/datastore-preferences/src/androidMain/kotlin/androidx/datastore/preferences/PreferenceDataStoreFile.android.kt) 和 [DataStore 目录实现](https://raw.githubusercontent.com/androidx/androidx/androidx-main/datastore/datastore/src/androidMain/kotlin/androidx/datastore/DataStoreFile.android.kt)。这两处指向公开主线，产品依赖仍应以锁定版本实测。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:54-57,133-165,180-190,214-220,654-700,733-778` · `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:65-93,417-423,459-461` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ModelConfigData.kt:105-121` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:581-589,701-711,1076-1084` · `apps/android/src/main/res/values/strings.xml:3730-3733` · `apps/android/src/test/java/com/kiyori/data/backup/BackupCompatibilityAndAtomicityTest.kt:19-29`

### SNAP-02 · P1 · 条件风险 · 导出直接遍历运行中的数据库和附属文件，无法保证同一代次

**影响** 在长时间导出期间继续聊天、写学习记录或更新设置，可能导致恢复时数据库与附件、主文件与 WAL 或配置之间不一致。出现缺失或不完整数据的概率需要并发压力测试。

**证据** 快照只用自身互斥锁。对主数据库发起一次 `PRAGMA wal_checkpoint(FULL)` 后直接关闭游标，没有验证返回的忙碌状态和页数，异常也只记警告。随后按应用文件、外部文件、偏好和数据库依次读取，期间没有共同的写入暂停点或稳定输入副本。单独 Room 备份已有一致性快照方案。SQLite 对 WAL 属于持久状态的说明见 2026-12-18 核对的 [WAL 第 4 节](https://www.sqlite.org/wal.html) 及 [在线备份与快照说明](https://www.sqlite.org/backup.html)。

**建议** 让每个数据库所有者产出独立验证过的一致副本，尽量复用 Room 现有机制。对互相引用的数据库、附件和偏好定义共同的逻辑代次，只在建立快照时短暂阻止相关写入，压缩阶段读取冻结副本。无法形成可靠快照则清楚报告，不把原始热拷贝作为已验证完整备份。

**验收** 在虚构账号中持续生成带递增 ID 的对话和附件、笔记与配置，分别在打包各目录时提交写入。恢复到干净环境后核验数据库完整性、引用可达性以及每一组关联记录的代次。覆盖 checkpoint 忙碌、长读取和异常。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:133-164,213-273,671-700` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:95-117,121-162` · `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:242-304` · `docs/doc-src/contracts/platform_storage.md:17-23`

### SNAP-03 · P1 · 条件风险 · 文件快照恢复没有显式排空长期存活的题库连接

**影响** 恢复时若题库正保存笔记、更新练习状态或导入，打开着的连接与被覆盖的文件可能来自不同代次。风险涉及用户个人学习记录，不能用“主数据库恢复成功”代替题库验收。

**证据** 题库工作区以单例持有 `QuestionBankDatabase`，缓存题库和学习库连接，打开前检查维护状态。`saveNote` 等方法在自身锁里取得连接后继续写事务。快照替换明确关闭 Room 和 ObjectBox，未在此处调用题库的 `close` 或取得题库操作锁。单次开库检查无法证明先前开始的事务已退出。实际影响还取决于用户是否进入过题库及当时活动。

**建议** 为运行期持有数据文件的所有者建立可核验的维护参与清单。题库在进入恢复前拒绝新操作、排空正在写的事务并关闭连接，确认后才继续。关闭失败要可诊断。恢复后重新打开和索引应以新代次为准。

**验收** 在题库已打开、从未打开、笔记写到一半、批量导入中、数据库关闭失败五种状态发起恢复。观察任务排空、关闭与正式写入的顺序。失败时原代次仍可核对，成功后题库与个人学习记录可同时读取。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2199-2217` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:24-36,48-76,116-125,2180-2196` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:342-351,394-418` · `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:191-233,267-292`

### SNAP-04 · P1 · 静态确认 · 数据库侧文件清理只针对一个目录，失败返回值也未检查

**影响** 恢复包给出新的主数据库而现场留有旧 WAL、SHM 或回滚日志时，需要确认它们是否属于同一代。题库文件实际位于另一个目录，旧侧文件可能残留。即使是标准数据库目录，删除被拒绝也可能继续换入主文件。

**证据** `cleanupStaleDatabaseSidecarsWithRollback` 只接受 `payload/databases` 与应用 databases 目录，尝试备份后删除缺失的侧文件，未检查 `delete()` 返回。题库位于 `files/Kiyori/question-bank`，有独立主文件和 WAL 设置。上游在暂存时检查题库库文件，正式覆盖时仍走通用文件复制，不经同一组侧文件处理。

**建议** 由各数据库所有者生成已确认的主库与侧文件处置计划。先静默关闭连接并验证可独立恢复的候选，不要仅根据文件扩展名删除。需要迁移或移走的旧内容都进入同一恢复日志，结果无法验证时不覆盖主库。

**验收** 分别为主库与题库准备不同代次的旧侧文件，测试备份有和没有匹配侧文件、移走操作失败、重启中断。恢复后检查真实业务行和 SQLite 完整性，原始测试数据能够按日志回滚。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:342-351,411-418,449-464,819-861` · `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:39-40` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:28-35,65-76,116-125` · `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:866-877`

### SNAP-05 · P1 · 条件风险 · 使用固定解压工作目录，旧临时文件清理失败时可能混入另一份快照

**影响** 恢复 A 中断后若暂存中有未清理的文件，下一次选择 B 可能在 B 没有包含相关路径的情况下仍读到旧内容。这影响用户对覆盖范围的判断。

**证据** URI 缓存文件是唯一文件，展开目录却使用固定 `raw_snapshot_restore_work`。开始时递归删除旧目录和创建目录都不核对结果。结束时的清理也不确认成功。文件展开只写当前包有的条目，后续按整个工作目录遍历候选。互斥只保证进程内串行，无法消除先前残留。

**建议** 每次恢复创建唯一、已确认空白且归本次所有的临时目录。实际写入计划来自本次已验证清单。旧临时位置作为独立清理问题处理，不能成为新恢复的数据来源。不要修改未能证明归属的目录。

**验收** 模拟一次中断，并让旧暂存清理失败。随后导入不含先前文件的第二份快照。只允许第二份声明的路径进入候选，未清理位置有独立提示，失败不能修改正式文件。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:291-305,321-333,503-519,599-630,865-902`

## 实际导入范围与进度

### SNAP-06 · P1 · 静态确认 · 清单基本信息通过后，缺少实际可恢复内容也可进入替换阶段

**影响** 缺少部分内容的文件可能被当作恢复成功。用户尤其难区分“这个范围原本为空”“没有打包”“提取时缺失”。极端情况下应用还会要求重启，但用户预期的数据并没有出现。

**证据** 清单记录 `includes`，恢复检查格式、包名及存在的候选数据库。提取文件计数仅打印日志，所见路径没有按声明范围对账，也没有核对至少一个可执行的恢复动作。目录不存在时 `replaceDirContentsWithRollback` 直接返回。数据库校验器对缺失目录也返回。可见最终提交和重启提示并不要求实际替换数量大于零。

**建议** 生成时记录每类数据的“已排除、空、有内容、读取失败”和必要的数量、版本、摘要。恢复前只读展示将执行的操作及缺失范围。空计划不应触发关库或重启。已有 v1 文件按能够证实的范围明确展示，无法判断时不要承诺完整恢复。

**验收** 使用空数据集、只含偏好、数据库缺失、声明内容多于实际内容、所有项目均被排除等正常故障夹具。检查维护是否真的需要启动，最终文字与实际恢复范围一致。保留旧版兼容与必要的格式校验。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:84-95,165-177,324-343,411-465,528-545,627-651,873-881` · `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:866-877` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:1216-1219`

### SNAP-07 · P1 · 静态确认 · “覆盖当前数据”实际为按路径覆盖，目标独有的旧文件会保留

**影响** 在已有数据的设备上恢复旧快照后，新旧内容可能共存。仅存在于设备的旧附件、配置片段或已删除项目的独立文件可能依旧出现在后续扫描。哪些会被业务重新发现取决于各自的索引规则。

**证据** 恢复仅遍历 `fromDir` 生成目标清单，随后创建目录、覆盖同名文件，常规分支未枚举并处置目标独有项。空目录也没有通过普通文件打包路径被保留。现有界面使用“整体”“覆盖当前应用数据”，不足以说明保留行为。少数数据库附属文件有专门处理，应单独考虑。

**建议** 保留现有兼容行为时，明确命名为“按备份内容覆盖同名数据”。在确认页列出将覆盖、仅在本机保留、快照未包含和无法恢复的类别。若需要完整回退到某一时刻，应先明确每个领域的所有权、数据代次与可撤销设计，不能用目录差集直接删除旧文件。

**验收** 用两组虚构文件构造同名不同内容、仅本机、仅备份、空目录及排除项。先检查预览，再核对恢复后清单与业务入口。用户取消前无正式写入。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:411-464,662-678,865-902,931-942` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:1162-1177` · `apps/android/src/main/res/values/strings.xml:3730-3733,3752-3754`

### SNAP-08 · P1 · 条件风险 · 导出上限未与恢复限制对齐，大量小文件或大型内容可能生成当前版本无法读取的快照

**影响** 大题库、离线内容和用户文件较多时，用户等待很久才生成文件，换机时才得知无法使用。导出过程还需要留出临时空间和设备上现有文件的回滚空间。

**证据** 导入端限定压缩输入 4 GiB、10 万条、单文件 2 GiB、展开 8 GiB，通用预算还有压缩比限制。导出扫描统计数量以便显示，不按同一规则判断规模。普通 `ZipOutputStream` 关闭后直接发布，未经过恢复入口的对称验收。恢复期间另有缓存 ZIP、展开工作目录、旧文件副本与数据库迁移验证副本。

**建议** 预扫描列出预计文件数、未压缩体积、最大条目和主要占用类别。准备阶段检查可用空间，输出完成后按真实清单、压缩大小及类别规则核对。对不兼容的结果不标“已成功备份”。允许用户主动选择要迁移的类别，显示相互依赖，不静默丢弃超限内容。

**验收** 用虚拟流或稀疏测试数据验证边界前后各一项，注意清单自身也计入条目数。检查源数据在扫描后增长、压缩后才超限、回滚空间不足。每次失败均不影响既有可用快照。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:61-67,180-215,233-286,297-325,520-540,692-700,782-811,904-931` · `apps/android/src/main/java/com/kiyori/platform/storage/ArchiveExtractionBudget.kt:70-76,149-175`

### SNAP-09 · P1 · 条件风险 · 文件快照重名时先删旧目标，改名失败后直接覆盖复制

**影响** 同一秒重复导出或时钟回拨导致文件名重合时，旧快照可能先被移除。普通复制若中途空间不足，正式名称可能指向未完成文件。导出中断后也可能遗留临时文件。

**证据** 输出名称精确到秒，暂存名称由它固定派生。发布前对已存在的正式名调用 `delete`，然后 `renameTo`，失败后 `copyTo(overwrite=true)`。当前导出路径没有与恢复端类似的全程 finally 清理。中途取消还可能在进入主线程报告进度时传播。

**建议** 使用任务唯一暂存名及独立的手动快照身份。关闭、验证、刷盘后执行同目录不覆盖发布。现有正式文件在全过程中保持可用。发布失败明确保留位置或清理本任务的可确认临时文件。与数据库单库备份共用经过测试的发布契约。

**验收** 固定时钟重复导出、重名旧包、写入中途空间不足、发布被拒绝、取消压缩。原快照内容不变，正式名下没有不完整文件，临时项不会继续被当作已完成备份。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:133-149,180-190,269-288` · `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:101-117,268-282`

### SNAP-10 · P2 · 静态确认 · 恢复流程声明了五个写入阶段，耗时最长的替换过程却仍停留在“正在解压”

**影响** 替换数万个文件时，页面可能长时间没有变化。用户无法分辨应用还在读取 ZIP、已经在覆盖数据，还是进入了失败回滚。

**证据** 枚举及 UI 分支都包含写入 files、外部文件、偏好、DataStore、数据库五个阶段。实际恢复只依次发送准备、读取、解压和最终收尾。替换和回滚函数没有发布相应阶段。导出方向已有扫描与打包回调。

**建议** 使用应用级维护状态流投影实际进度和可操作性。替换时按数据类别显示确认过的文件数、总数、正在保留旧版或正在回滚，不显示原始私密路径。不可中断区间说明退出影响。避免在持有维护写锁时同步等待主线程。

**验收** 用各阶段可控停顿的测试所有者记录进度时间线。覆盖小包、慢磁盘、缺少某一类别、回滚、旋转和重连。界面读到的最后阶段与日志阶段一致，无倒序或永久停留在“正在解压”。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:114-124,304-325,394-499` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:1189-1218` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsTabs.kt:613-639` · `apps/android/src/main/res/values/strings.xml:3744-3751`

### SNAP-11 · P2 · 条件风险 · 回滚副本标为已验证时只完成复制，实际摘要核对延后到了回滚阶段

**影响** 若没有完全排空的写入者在建立副本期间修改文件，或某次复制得到与原始摘要不同的结果，恢复可能已经开始覆盖正式数据，到回滚时才发现历史副本不可用。

**证据** 原文件先计算 SHA-256，再 `copyWithSync`，构造日志时直接设 `backupVerified=true`。复制函数负责刷盘，没有回读比对。回滚逻辑才核对已恢复目标的摘要。旧数据库侧文件也走类似的两步。风险需要在并发更改或复制异常下验证。

**建议** 先建立冻结输入，按实际复制的字节生成摘要，必要时对副本回读并核对。只在验证完成后设置已验证标志。对发生变化的来源在正式写入前中止。按大文件成本选择合适的流式校验和 IO 调度。

**验收** 在摘要完成后与复制中途改变合成源，模拟短复制、回读不一致及正常复制。确认未获验证的副本不会使系统开始覆盖原文件，失败不进入假成功状态。

**位置** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:838-861,904-941,945-970` · `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:355-364,672-679`

### SNAP-12 · P2 · 设计建议 · 单独导出模型配置的详细警告在写出后出现，用户无法在该步骤缩小范围

**影响** 设置页副标题已写明包含密钥和参数，详细敏感信息说明与输出位置则要等文件落盘后才能看到。用户若仅希望迁移模型名、参数和路由，现有一键导出带来的数据范围过大。

**证据** `exportAllConfigs` 从一致的 DataStore 快照取完整对象并编码，导出助手在指定公共目录写入 JSON。写入返回以后界面才设 `showModelConfigExportWarning`，弹窗是“我知道了”。该页面和应用文件快照的导出目的不同，敏感范围提示应统一。

**建议** 保留明确的完整备份能力，增加“仅迁移设置”与“包含私密配置”的范围选择，在写入前给出可读摘要及位置，允许取消。生成成功后继续提供保管提醒。对导入缺少凭据的配置要有明确的重新配置状态。

**验收** 用占位模型验证取消不写文件、不同范围得到不同字段集合、导入可说明缺项。恢复旧格式保持兼容。所有输出检查只使用合成占位值。

**位置** `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:581-595,1076-1089` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsHelpers.kt:40-47` · `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:992-1009` · `apps/android/src/main/java/com/kiyori/feature/settings/components/BackupDialogs.kt:673-689,704-726,752-795` · `apps/android/src/main/res/values/strings.xml:3773,4033-4042`

## 设计交接

建议将备份页的一级决策改成“我要迁移什么”。对话、模型设置、学习记录、应用文件分别给出范围与最近校验时间。以“恢复前检查”承载覆盖清单、完整性、空间、兼容性和需要重启说明。主动作写出实际后果，例如“覆盖所列数据并重启”。如仍由用户手动触发重启，文案应改成“覆盖所列数据”，完成页再给“立即重启”，避免承诺未实现的自动操作。

上述条目以应用内一致性、用户选择和恢复能力为目标。没有对任何真实数据执行导出、替换、删除、上传或设备操作。
