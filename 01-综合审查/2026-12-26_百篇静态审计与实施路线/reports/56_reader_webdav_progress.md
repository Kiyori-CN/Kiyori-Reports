---
id: "56"
wave: 11
title: "WebDAV 阅读进度、多端冲突与同步回执"
category: "阅读器内容与会话一致性"
scope: ["libraries/reader/app/src/main/java/io/legado/app/", "libraries/reader/app/src/main/res/values-zh-rCN/strings.xml", "libraries/reader/app/src/test/", "libraries/reader/app/src/androidTest/", "libraries/reader/app/build.gradle.kts", "docs/doc-src/contracts/legado_md3_reading.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 7
  p2: 3
verification_pending_items: 11
---

# 56 WebDAV 阅读进度、多端冲突与同步回执

“拉取云端进度”沿确认链拿到本地书籍。增强同步确实读取远端，但读失败也可能触发上传。优先把这两条路径校正，再用同一份请求快照约束本地落库和远端覆盖。下列 7 项 P1、3 项 P2 均为静态判定，无真实数据损失或服务可用性实测结论。

[发现](#findings56) · [实施](#plan56) · [验收](#verify56) · [摘录](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

目标是核实每次操作选中了哪本书、哪个账户下的哪份文件、哪个位置版本，完成后又凭什么更新书库或通知读者。两仓 main 与页首提交一致。只读查看 AGENTS、`CONTEXT.md:69,136-146`、`docs/doc-src/contracts/legado_md3_reading.md:14-21,70-83,99-110` 和 `docs/TODO/legado_md3_reading/index.md:15,35,50-51`。MD3 持有章节位置，文档交接、主题和宿主备份各守原边界。既往 UI 验收不证明本题通过。未读取用户配置、访问服务、运行脚本、测试、构建或设备。

**检索分母。** 用 `git ls-files "libraries/reader/app/src/main/java/io/legado/app/*.kt"` 取递归路径，1,961 个生产 Kotlin 文件。`rg -l` 限同目录 Kotlin，检索 AppWebDav 后接点号、ReadingProgressGateway、ReadingProgressSyncDelegate、WebDavReadingProgressRepository、WebDavBackupRepository、RemoteBookWebDav 六类文本，取并集 20 个文件，含定义、注释和导入。逐个分流，另追调用者、DAO、资源和底层 DAV。未把其余 1,941 个文件视为逐行覆盖。用完全限定接收者 AppWebDav 加 getBookProgress、uploadBookProgress、downloadAllBookProgress 及左括号检得 5 个文件 9 处直接调用，逐处核实，排除对象内未限定调用。`libraries/reader/app/src/test/` 和 `libraries/reader/app/src/androidTest/` 分别有 470 和 15 个跟踪 Kotlin 文件，同六类检索仅 1 个 JVM 文件命中，扩查 BookProgress 另见回执测试。未穷举动态调用、第三方 DAV 实现、服务端保留策略、独立客户端和历史数据库实物。

**去重与依赖。** 对照总索引、46 的 G 表、48 的 R48-01 至 10、50 的路径表以及报告库正式目录和 work 施工图 A–E。`10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:1-3` 与 `work/20261226-blueprint-a-subprocesses/blueprint.md:79,85` 管启动和首读，B 的 996 行限制阅读外观依赖，C 的 24 行校对模块映射，D 的 6 行管资源和显示，E 的 14 行是书源导入，均未检得本题对象同步决议。检索 01–50 的五个目标类型名，17 的 RemoteBookWebDav 构造阻塞清单及 34 的按文件语法清单只作定位。F17-04、06 / G128、130 / W055 管导入和配置持久化，F21-03、04 / G163、164 / W025 管迁移和目录事务，F34-04、05 / G265、266 / W025 管书架及书源转换。F08-05 / G060、F13-05 / G101 归 W072。F23-01 至 07 / G178–184 管宿主快照、恢复及关联数据，含 W018、W022、W027，不改变其判定。51 的查找与重排、52 的翻页、53 的导入、54 的规则抽取、55 的离线章节队列及 58 的漫画页刻度保持独立。本篇仅计同步决策与交付边界。

## 2. 现状量化画像与热点分布

| 位置与直接调用数 | 输入与实际处理 | 已有保护及剩余问题 |
| --- | --- | --- |
| `libraries/reader/app/src/main/java/io/legado/app/App.kt:198-204,262-265`，1 | 设置流取四项去重，另在启动任务按同步开关调用全库下载 | 先初始化，批量读取未随设置代际隔离 |
| `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:844-902`，3 | 上传、增强 GET、落后或空时 PUT | 仅 URL 相同才推进活动书的同步时间，空结果未区分失败 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/WebDavReadingProgressRepository.kt:19-58`，2 | 读写前确保配置，复制六字段，成功返回请求前本机时间 | 时间只用于本地记账，不能证明远端修订 |
| `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt:270-275,284-291,299-328`，2 | 保存书与进度走不同上传重载。进度先查 URL 或书名作者，再核名、作者与可见性 | 本地保存成功可以返回成功，不能把这个返回值当云端确认 |
| `libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt:213-230`，1 | 朗读位置窄写，上传成功委托 onProgressUploaded | 复用回执保护，但发送时仍读 Book |
| 非直接调用，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:116-122,176-189,195-255` | 开书、恢复网络及暂停按开关走用例，位置是页索引。远端更前时返回候选，其余分支上传 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:190-191,359-366,416-420` 有确认事件和章号限制，不能把正文字符当漫画页 |
| 非直接调用，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:202-210,301-332` | 手选章节、当前朗读及非书架书有开书同步限制。普通分支落后时回调可空，持平或领先且小于模拟章数时应用 | 与增强同步自动上传、主动菜单拉取分开验收 |

`libraries/reader/app/src/main/java/io/legado/app/di/appModule.kt:491-495,506,541-542` 将备份与进度分别绑定。`libraries/reader/app/src/main/java/io/legado/app/domain/gateway/ReadingProgressGateway.kt:6-21`、`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/GetReadingProgressUseCase.kt:11-24`、`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/UploadReadingProgressUseCase.kt:10-11` 暴露可空结果。`libraries/reader/app/src/main/java/io/legado/app/help/WebDavManager.kt:71,212-284` 虽有相似函数，按类名扫描 src 下 Kotlin 只命中该声明，不据此推定第二个运行中同步器，也不删除它。

**三类远端对象。** `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:70-73,198-225,238-251,290-295,410-416` 把备份、书文件和进度分开。`libraries/reader/app/src/main/java/io/legado/app/data/repository/WebDavBackupRepository.kt:16-54` 的测试、备份、最新备份与恢复分别走配置、Backup、lastBackUp 和恢复入口，`libraries/reader/app/src/main/java/io/legado/app/help/storage/Backup.kt:131,349,365` 处理压缩包及背景，恢复锁仅保护恢复链。`libraries/reader/app/src/main/java/io/legado/app/data/repository/RemoteBookRepository.kt:33-51,93-103` 可选独立服务或默认书库。`libraries/reader/app/src/main/java/io/legado/app/model/remote/RemoteBookWebDav.kt:29-32,62-90` 下载原书、上传后更新 origin、删除指定书文件，未见同步删除 bookProgress JSON。原书 serverID 不参与进度寻址，备份成功、原书删除均不给进度发回执。

## 3. 制度性与根因诊断

**位置与身份分离。** `libraries/reader/app/src/main/java/io/legado/app/data/entities/Book.kt:43-60,101-114,133-135` 用 bookUrl 做本地主键，章号、首行偏移、标题、阅读时刻、同步时间独立。`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookProgress.kt:3-19` 只传书名、作者、章号、偏移、阅读时刻、标题。`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:293-309,320-322,743-756,797-803,1899-1925` 允许换实例、替换会话、更新位置、异步保存和随后按正文校限。setProgress 先看章号上限和位置差异再保存，后到的正文校限不能替代写前身份核验。saveRead 捕获书对象后在执行器中读取当前位置，暂停后立刻发上传不能证明保存已完成。

**各入口的冲突裁决。** `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1005-1006,1127-1135,1162-1166,1669-1675,1682-1732,1778-1781` 和 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:724-736,1216,2441,2664-2668,2987,3073,3093` 可区分以下路径。默认开关见 `libraries/reader/app/src/main/java/io/legado/app/domain/model/settings/BackupSettings.kt:9-10`，关闭同步时设置页同时关闭增强，见 `libraries/reader/app/src/main/java/io/legado/app/ui/config/backupConfig/BackupConfigViewModel.kt:114-121`。

| 入口 | 远端较前 | 相同或本地较前 | 无记录与异常 |
| --- | --- | --- | --- |
| 普通正文开书 | 合范围直接 setProgress | 相等仍可走成功日志，落后时该调用未传 alertSync | 空值返回，无 PUT |
| 增强正文开书、网络恢复、点按同步 | 开书及恢复提示，点按同步直接交 SureNewProgress | 相等只调可选回调，本地较前上传 | 空值进入上传分支，授权、开关、网络仍可拦下 |
| 正文暂停与五分钟任务 | 非 Debug 暂停增强分支未给新进度回调，普通分支直接上传 | 页面事件重排延时任务，实际运行时取当前书上传 | 任务收到空上传时间仍可发 BackupNow，后者是备份请求 |
| 漫画进入及增强恢复 | 返回候选，确认后转页号 | 相等也可发上传 | 获取为空时同样进入上传判定 |
| 启动批量 | 先按文件名、时间筛选，再按章号和偏移前进 | 不回退，无写远端 | 未命中跳过 |
| 菜单拉取与覆盖 | 拉取未取远端，覆盖等待初始化后发起 PUT | 不能从拉取弹框推断两端次序 | 覆盖前置条件失败可无反馈 |

**版本证据的上限。** 批量列表有服务器修改时间，进度内有读者设备时间，上传成功后又记本机时间。三者既不共享时钟，也没有编码同一写操作。位置较前能说明排序，却不能说明另一端是否刚主动回读。单机同 URL 的 SQL 最大值保护不能阻止后到的旧 PUT。远端删除与从未存在同样可能表现为 404，历史格式缺乏墓碑，不能声称知道删除意图。

<a id="findings56"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F56-01` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1162-1166,1005-1006` MenuGetProgress，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2664-2668` SyncBookProgress | 主动拉取提示本地较前，确认却回送本地位置，无法取得另一端新进度 | 以本地 Book 代替远端查询结果 | 中 | 既有菜单、文案语义与决议方向 |
| `F56-02` | P1 | `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:428-446` getBookProgress，`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:878-893` syncProgress，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:228-245` syncOrUpload | 已存在的文件短暂读失败或不能解码，下一次写成功时可被本地旧位置覆盖 | 空值同时代表无记录、故障和无较新候选 | 高 | 未知结果不得自动改写 |
| `F56-03` | P1 | `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:111-163,173-180,394-400,428-432` upConfig 与 ensureConfigured | 换账户或目录期间旧授权可与当前根目录拼接，失败后切回原设置也可能一直无法重建 | 配置锁未覆盖消费，成功缓存与现行授权分离 | 高 | 账户隔离、撤销、脱敏 |
| `F56-04` | P1 | `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:410-416,457-475` getProgressFileName 与 downloadAllBookProgress，`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookProgress.kt:3-19` | 不同书可共用同名远端对象，批量入口甚至可把不属于该书或越界的章节写进库 | 文件名充当实体身份，正文缺少落地校验 | 高 | 旧键、旧 JSON、不同位置单位 |
| `F56-05` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:305-320` syncBookProgress，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1127-1134,1778-1781`，`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:743-756,844-852` | 等待初始化时换书可覆盖后来书籍，旧下载或迟到确认可导航新会话 | 点击、异步结果和提交未共用一次书籍身份 | 高 | 活动书唯一所有权与用户确认 |
| `F56-06` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:328-332` uploadBookProgress，`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:457-475`，`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:857-858,914-915` | 旧上传回执或批量下载全行覆盖较新书库，删除后同键重建也可能继承上一代回执 | 不同入口未统一窄写和条件更新 | 高 | 禁止清库、复活旧代或改 UID |
| `F56-07` | P1 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:410-427` upload，`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:369-407` 两个重载 | 校验后另一端已前进、回读或删除，迟到 PUT 仍可覆盖或重建文件 | 没有将读取的远端版本带到写入条件 | 高 | DAV 协议兼容、不得盲重试 |
| `F56-08` | P2 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:267-273` parseBody，`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:461-475`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/WebDavReadingProgressRepository.kt:43-57` | 本机偏快、同秒修改或日期缺失时启动漏读较前记录，单本路径仍可能取回 | 跨时钟用本机记账值过滤服务器时间 | 中 | 保留旧 syncTime 含义和格式 |
| `F56-09` | P2 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:316-348` check 与 makeAsDir，`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:143-159,256-276,374-387` | 非 401 或传输失败可显示可用，手动覆盖却无明确失败反馈，菜单还可能反复显隐 | 未配置、初始化、写入和确认共用不一致的布尔判断 | 中 | 不伪报成功，不改同步偏好 |
| `F56-10` | P2 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:245-256` parseBody，`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:452-460`，`libraries/reader/app/src/main/java/io/legado/app/utils/UrlUtil.kt:26-46` | 名称含空格等保留字符时，批量匹配可能直接漏掉单书可取得的文件 | 已解码显示名与编码后路径段相比较 | 中 | 旧文件不改名，禁止猜测候选 |

### 触发条件与反证

**F56-01。** `libraries/reader/app/src/main/res/values-zh-rCN/strings.xml:1147-1149,1437` 区分拉取和覆盖。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderMoreActionsSheet.kt:407-413` 发两种意图。拉取经本地 Book 构造 SureSyncProgress，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt:270-281` 显示覆盖确认并回传原参数。若本地已由其他路径同步，二者刚好一致会掩盖问题。`ReaderTapAction.SYNC_PROGRESS` 是另一条真实读取路径，不能用它代测菜单。

**F56-02、07。** `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:373-377,452-459,484-509` 对失败抛错，但异常分类还依赖响应文本。上层 catch 会检查取消，普通失败与不合法内容都可变成 null。只要随后的 PUT 满足授权、开关、联网条件，即使本次读取未证明文件不存在也可发出。另一独立反例是两端都成功读取版本 v，一端先写 v2，另一端仍按 v 发送。请求只带正文，看不到前置版本条件。上传调用有 checkResult，不能据此断言所有请求都写成或服务器不支持版本条件。网络超时也不证明未提交。

**F56-03、09。** 配置流的 distinctUntilChanged、configMutex、易变字段和初始化等待可减少重复初始化。它们未冻结一次请求的目标。A 已 Ready，B 正 Preparing 时授权尚可读到 A，根目录却逐次读当前设置。若 B 明确失败，授权清空，appliedConfig 仍可保留 A，切回 A 在相等分支早退。另有独立的就绪问题，check 对普通异常返回 true，建目录的布尔结果未被消费。`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/WebDavBackupUseCase.kt:17-20`、`libraries/reader/app/src/main/java/io/legado/app/ui/config/backupConfig/BackupConfigViewModel.kt:144-167` 依赖测试返回值。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadingProgressSyncDelegate.kt:33-54` 已订阅并提供挂起等待，但 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:646-650,673,800-806,2128,2233-2238` 既写 Ready 投影也写本地是否配置。同步关闭时上传重载直接返回，菜单条件未看同步开关。异常捕获有日志路径，不能据此称所有失败都不可见。

**F56-04、10。** 合成书名与作者分别为“甲_乙、丙”和“甲、乙_丙”，两组都生成同一文件名。`libraries/reader/app/src/main/java/io/legado/app/utils/StringExtensions.kt:169-171` 还会将不适合作文件名的字符替换成下划线。远端名作者不同可直接拒绝，同名同作者不同版本则缺少天然消歧字段，不能单靠 URL 跨设备推断。批量读取 `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:821-822` 取全表，未按书架筛选，也不检验章数上限。另取单一无歧义书名“甲 乙”，`libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:126-172` 解码为含空格的显示名，查找键仍含 %20，显示名还可能由服务端单独指定。以上只断言对应返回格式下分支失配。

**F56-05、06。** 初始化前仅判书非空，等待后 ReadBook.uploadProgress 再取一次书。普通拉取用原对象比较后调用全局 setProgress，增强确认持有的 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookContract.kt:689-690,1249,1401` 载荷也缺少会话代际。B 章数足够且位置不同即可通过章号上限，A→B→A 仅比较 URL 也不足。scope 取消可以缩小窗口，不能替代交付检查。`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt:173-176` 委托全字段更新。以库中 5 章发起、等待期间换实例前进到 8 章为例，旧实例的延时上传完成或批量下载得到 6 章，均有机会通过旧值比较。`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:857-864` 与 DAO.upSyncTime 已经只增同步时间，`libraries/reader/app/src/test/java/io/legado/app/model/ReadBookProgressUploadTest.kt:75-116` 覆盖迟到、逆序及上一书，但未经过上述两个全写入口。`libraries/reader/app/src/main/java/io/legado/app/data/entities/Book.kt:458-464` 删除活动书先清引用再删目录和行，`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:869-878` 全删与替换同样要考虑。纯 UPDATE 对缺失行不会插入，只有同键复建才可能命中新行。已有 UI 成功回调未按受影响行数判断本地是否仍属本代。

**F56-08。** 服务器 t 时刻确认，设备快十分钟，本地记作 t+10 分钟。另一端 t+1 分钟前进，批量遇小于等于条件跳过。相同秒的两次写、无效日期解析为零也能进入该分支。既有单本 GET 不受此筛选限制，所以只计启动可见性风险，不能推定永久丢失。

<a id="plan56"></a>

## 5. 分阶段打磨与重构方案

### 第一阶段 · 拆清事实，先阻止未确认写入

56-A 在现有 DAV 层给进度调用保留真实状态码、强 ETag（如有）、请求发送阶段及取消语义。具体映射由 56-B 的 AppWebDav 唯一执行。拟定内部结果 `Read = Found(payload, validator) / Absent / Failed(stage) / Invalid / Obsolete`，`Write = Confirmed / Skipped(reason) / Rejected / Conflict / Unknown`，取消继续抛出。只有同一已授权有效目录下明确的对象不存在才可判 Absent。解析失败、401、整目录缺失、初始化未完或不确定均不进入上传。对旧数据保留六个字段，不将新结果写入文件。撤回须先停止新消费者，未能证明旧代安全前不发布候选。

从同一次 BackupSettings 快照生成不可变请求上下文，根、目录、授权及世代一起发布。热路径先核配置仍相同且 Ready，配置变化先撤销旧引用，再检查新配置。初始化完成前复核设置，旧任务不得清理新 Ready。A→B 失败→A 必须能按现有显式路径重建，不能用旧 appliedConfig 早退。保留原根目录尚未创建时的既有建目录流程，区分明确缺目录、拒绝和传输未知，检查实际操作结果。登录配置存在只决定可见性，初始化态、同步开关和本次终态分别决定可执行性及既有反馈。同步测试用同一结果，不借“测试成功”证明 PUT 成功。

### 第二阶段 · 把读取、确认和落库绑定同一本书

冻结 `(配置代、bookUrl、书籍存续代、当前会话代、位置修订、操作序号、六字段快照)`。开书和点击在取当前书时同时取章号和偏移，延时任务在安排时锁定书籍代，在实际发起时再由同一 owner 取已确认的位置。等待、弹框确认、写库、回调前均复核，旧回执只释放本次资源。菜单拉取取远端后才能按次序显示既有确认；较前按原拉取约定应用，较后只在确认后回读，持平不写，取消不改任一端。已有明确覆盖意图与自动比较分开，禁止由空下载推断覆盖授权。

远端先核名、作者与唯一对象，遇本地同键多候选或已知目录不匹配停自动应用。书名相同无法证明目录或版本相同，核当前目录、章号非负且小于实际可用范围，已取得正文才校验语义偏移；漫画委托原页坐标 owner。无内容可校验时保持原位置和离线流程，不能把范围外索引写入后再钳制。保留实际存在的换源共享约定，禁止按 URL 重命名云端对象。

本地提交由阅读库原写者在同一短事务重读，比较书籍存续代和预期位置、目录，再按列修改，返回影响行数。回执只允许同代单调推进 syncTime，不能把旧位置视为本次已上传。活动会话和数据库分别确认。删除、替换及全库恢复先撤销匹配在途操作并与短提交互斥，覆盖所有删除入口才可启用。快照逐字段相同也可能是删后重建，不能只比时间。进程结束后不恢复未决任务。禁止跨网络持有 Room 事务。外部保存的本地受理语义保留，失败不虚构云端确认。

### 第三阶段 · 按对象版本处理并发，先验兼容再接入

同账户代、同路径的在途写交 AppWebDav 排序，确认前先检查仍是有效操作。以远端读到的强验证器附带原 DAV 条件更新，明确可创建时只允许不存在条件。版本冲突或未能确认发送结果时停止，重新决议须来自原有显式动作，禁止补发裸 PUT。已观察存在后消失的对象当冲突处理。无历史证据的首次缺失无法区分跨进程删除，保留既有首次同步规则并在验收记录这一限制，不发明墓碑、同步日志或新协议。无强验证器、弱标签或服务不兑现条件时不能承诺并发安全；兼容性未证前不切换该服务实现，保留旧件及本地阅读，不静默更换服务或自行覆盖。单机排序无法约束其他客户端。

批量入口按现有路径规则构造对象身份，以匹配根内 href 的同一编码层级比较，展示名只供显示。`libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:274-287`、`libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDavFile.kt:7-16` 证明当前还保留 urlName、lastModify，未暴露强版本。避免二次解码、重名覆盖与猜测第二个文件。失去可信版本证据时对已匹配的对象走现有单书读取和位置比较；不可仅以两端墙钟判未变化。核对批量请求数及取消，在无变化场景避免重复下载同一对象。不得自动拓宽同步范围或强制离线启动等待网络。

### 文件互斥与回滚

| 主单及唯一负责人 | 精确写集，未列路径只读 | 任务、验证与撤回 |
| --- | --- | --- |
| 56-A DAV 传输维护者 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt`、`libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDavFile.kt`，拟增 `libraries/reader/app/src/test/java/io/legado/app/lib/webdav/ProgressDavResponseTest.kt` | F56-02、07、09、10 → V56-02、07、09、10。只补原网络层状态和验证器传递，不改原书与 ZIP 上传契约。保留旧调用签名，最后撤传输适配 |
| 56-B 阅读同步维护者 | `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/WebDavReadingProgressRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/gateway/ReadingProgressGateway.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/GetReadingProgressUseCase.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/UploadReadingProgressUseCase.kt`，拟增 `libraries/reader/app/src/test/java/io/legado/app/help/ProgressDavDecisionTest.kt` | F56-02 至 04、06 至 10 → 同尾号 V。持有配置代、对象比较、批量筛选和终态映射。测试备份入口沿用原委托。先停在途写并核未决，不补发，再与用例成组撤回 |
| 56-C 正文同步交互维护者 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadingProgressSyncDelegate.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookContract.kt`，拟增 `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReaderDavMenuTest.kt` | F56-01、05、09 → V56-01、05、09。使用原菜单与弹框，绑定点击和确认，单一可见性投影。最先撤消费者，失效旧意图，保留已确认本地位置 |
| 56-D 阅读持久化维护者 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt`，拟增 `libraries/reader/app/src/test/java/io/legado/app/data/dao/ProgressDavCommitTest.kt` | F56-04、05、06 → V56-04、05、06、11。复用 Room 窄写，补读前提和影响行数，删除与替换统一撤销。不得更改表结构。回撤先排空调用再撤 DAO，禁止回写旧 Book 快照 |

**跨单仅委托。** W025 单写 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt`，承接 F56-02、05、06、07 的会话、窄写和来源校验。53-F 单写 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt`，合入普通开书和延时回执改造。`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt` 完全留给 53。W072 单写 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt`，接真实候选与点按身份。W073 单写 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt`，只传既有确认。W055 持有 `libraries/reader/app/src/main/java/io/legado/app/App.kt`，如需接收启动失败由其原任务消费。漫画 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt` 的空值决议交 58 原主单，朗读 `libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt` 的回执交 60 原主单，若无现存写权则仅提供接口样本，未合并不能交付。各项用对应 V 联验。出现新路径冲突时按 50 原主单并入，不能分支复制状态。依赖先传输与本地条件，再用例，再各消费者，签名变化与消费者同批切换。逆序整组撤候选，已发送请求不得用反向写入回滚。

## 6. 兼容性、风险与红线核对表

| 约束 | 拒收条件 |
| --- | --- |
| R48-01、04、05 | 自有版本 0.1.0/1，库 0.1.0，身份、命名空间、历史路由、兼容入口、AIDL/JNI 与协议冻结。reader 禁止依赖 app；Nightmare 原执行器与命名空间、webtoapp:shell 独立性、WebToApp 上游、来源锁与阅读许可不得动。terminal 只看父仓引用 |
| R48-02、03 | 继续由阅读会话、原 DAO、AppWebDav 与原配置入口分持各自事实。拒绝额外同步器、未决重试、静默改源、取消转成功或失败中输出原始路径、书名、正文、账户及认证数据 |
| R48-06、07 | 旧 JSON、bookProgress 路径、数据库、偏好、ObjectBox 版本及 UID 备份原封保留。只在合成副本验收，禁止迁键、清库、降级与自动删云端。保留离线阅读和本地资产，缺失的忽略输入不计问题 |
| R48-08 至 10 | README 双语、许可、历史报告与恢复证据只读。测试与服务分别授权，不碰真实凭据。未接齐上列主单、发现第二写者或依赖未合并即停候选，不改锁定摘要换取通过 |

## 7. 防退化制度与自动化守卫设计

- 在 56-A 测试用内存响应替身记录对象代号、方法、条件类型和完成阶段。模拟成功、明确缺失、读取中断、超时、取消、拒绝与版本冲突。断言读失败后写次数为零，未知写后的自动重试为零。普通文件和 ZIP 的原客户端签名同时编译。
- 56-B 使用可控时钟和暂停点，分别停在配置读取、远端返回、写发出、确认发布前。按 A→B→A、删除→重建和读写倒序运行。检查非法对象零写、相同版本不重复应用；只记录合成编号和计数。
- 56-C 对照菜单拉取与点按同步分别断言 GET 次数、弹框来源、取消效果、单次成功回执和旧会话零提示。`libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReadBookDomainSplitBoundaryTest.kt:521-528` 仅保护同步域结构，不能承担真实行为断言。56-D 用原内存库夹具逐列比较章、偏移、标题、时间、同步标记及无关元数据，验证命中数为 0 和 1 的分支。
- 复用 `libraries/reader/app/build.gradle.kts:144-176` 的原生筛选入口。检查每类 XML 有执行且无失败、无跳过的目标样本；缺测试、空过滤和只跑静态结构均保持待验。原测试不得改断言来消除语义冲突。

<a id="verify56"></a>

## 8. 后续实测与 `verification_pending` 清单

均未执行。以下在另获验证授权、具备项目 Android 工具链及离线依赖的 Windows 产品根进行。新建类均为第 5 章拟增且当前不存在，只使用内存替身、无敏感信息的本地 Room 副本和可控调度器。真实 DAV、设备和旧客户端互操作不由这些用例背书。

| 编号 | 状态 | 前提与建议命令 | 样本、通过与失败标准 |
| --- | --- | --- | --- |
| V56-01 | verification_pending | F56-01，56-C 与 W072 接齐，补拟建菜单类后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderDavMenuTest"` | 本地 3 章、远端 5 章，再反向及相等。拉取恰一次 GET、确认载荷来自远端，取消不变。未读就提示或误发 PUT 失败 |
| V56-02 | verification_pending | F56-02，56-A/B 与 58 接齐，拟建替身后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavResponseTest" --tests "*ProgressDavDecisionTest"` | 目录有效且首次确缺、读中断、无效 JSON、拒绝、取消，对照正文与漫画。只有准许的确缺可条件创建；失败写入或取消被吞即失败 |
| V56-03 | verification_pending | F56-03，56-B 拟建配置夹具后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavDecisionTest"` | A 就绪、B 准备或失败、清空、切回 A，延迟目录列表。目标与授权代始终相同，晚到批量零提交，A 可重新初始化。混代或卡死失败 |
| V56-04 | verification_pending | F56-04，56-B/D 拟建目录副本后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavDecisionTest" --tests "*ProgressDavCommitTest"` | 两组下划线碰撞、同名异版、负位置、过末章、合法正文与漫画。仅唯一且坐标有效者更新原单位，错书写入或擅自改键失败 |
| V56-05 | verification_pending | F56-05，56-C、53-F、W025、W072 具备暂停点后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderDavMenuTest"` | 点击后切书、弹框后重进同书、网络恢复同时翻页、连续确认。旧任务不导航、不向后来书发 PUT，当前操作只应用一次。串书或重复提示失败 |
| V56-06 | verification_pending | F56-06，56-D、53-F、W025 与拟建内存库接齐后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavCommitTest"` | 初始第 5 章，延迟上传和批量第 6 章，期间本地前进第 8 章，再做删除与同键重建。旧任务不降位置、不改新行，合法仅动获准列；全行覆盖或误报本代成功失败 |
| V56-07 | verification_pending | F56-07，56-A/B 拟建双端替身后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavResponseTest" --tests "*ProgressDavDecisionTest"` | 双端读同版，一端前进、回读或删，另一端迟到，另测弱标签、412、提交后断流。旧版不覆盖、不复建、不补发，缺证据明确未决。无条件写或承诺成功失败 |
| V56-08 | verification_pending | F56-08，56-B 拟建时钟夹具后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavDecisionTest"` | 设备快慢各十分钟、同秒、日期缺失、无变化。较前合法记录都进入同一决议，不因墙钟漏读；重复应用或时间单独否决失败 |
| V56-09 | verification_pending | F56-09，56-A/B/C 拟建响应及菜单夹具后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavResponseTest" --tests "*ReaderDavMenuTest"` | 未配置、同步关闭、离线、401、503、目录创建拒绝和正常成功。可见性一致，主动操作终态唯一，成功仅给已确认者。伪 Ready、无反馈或敏感输出失败 |
| V56-10 | verification_pending | F56-10，56-A/B 拟建目录响应后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavResponseTest" --tests "*ProgressDavDecisionTest"` | 空格、百分号、加号、非拉丁字符、不同显示名及重复候选。唯一 href 与单书请求同一对象，歧义停写。漏配、二次解码或猜选失败 |
| V56-11 | verification_pending | F56-06 反证，保留现有两类与原 JVM 环境后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadBookProgressUploadTest" --tests "*ReadBookDomainSplitBoundaryTest"` | 同书换实例、逆序及上一书上传，另查委托结构。原有单调回执与隔离继续成立。未执行、旧章回写或第二状态源失败，不能替代 V56-06 |

### 可核验源码摘录

#### F56-01 · ReadBookIntent.MenuGetProgress

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1162-1165`

```kotlin
            is ReadBookIntent.MenuGetProgress -> {
                ReadBook.book?.let { book ->
                    _effects.tryEmit(ReadBookEffect.SyncBookProgress(book))
                }
```

入口把当前本地书交给效果。验收须观察这个菜单动作实际请求了对应远端文件。

#### F56-01 · ReadBookEffect.SyncBookProgress

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2664-2667`

```kotlin
            is ReadBookEffect.SyncBookProgress -> {
                viewModel.onIntent(ReadBookIntent.ShowDialog(
                    ReadBookDialog.SureSyncProgress(BookProgress(effect.book))
                ))
```

确认对象来自效果里的本地书。W072 需核对确认对象与真实读取结果相同。

#### F56-02 · getBookProgress 解码

`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:432-435`

```kotlin
            WebDav(url, authorization).download().let { byteArray ->
                val json = String(byteArray)
                if (json.isJson()) {
                    return GSON.fromJsonObject<BookProgress>(json).getOrNull()
```

解码不成可返回空。无效载荷不得当作明确无对象。

#### F56-02 · ReadBook.syncProgress 的上传分支

`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:883-888`

```kotlin
            if (progress == null || progress.durChapterIndex < book.durChapterIndex ||
                (progress.durChapterIndex == book.durChapterIndex
                        && progress.durChapterPos < book.durChapterPos)
            ) {
                // 服务器没有进度或者进度比服务器快，上传现有进度
                Coroutine.async {
```

空值和远端确实落后共用分支。读取结果未定时应阻止后续上传，不能只依赖上传时的网络检查。

#### F56-03 · AppWebDav.upConfig 的 appliedConfig

`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:132-135`

```kotlin
            // 配置没变时状态只会是 Ready 或 Unconfigured，两者都无需重新网络初始化。
            if (appliedConfig == config) return

            if (config.account.isEmpty() || config.password.isEmpty()) {
```

上次成功的 A 仍可能保留，而 B 失败时实际授权已被清空。必须核验当前代与已发布状态。

#### F56-03 · AppWebDav.ensureConfigured

`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:173-176`

```kotlin
    suspend fun ensureConfigured() {
        if (isOk) return
        if (!isConfigured) {
            _configState.value = WebDavConfigState.Unconfigured
```

旧授权非空时可提前结束。重配期间要让旧请求只能使用原上下文，且不得向新代交付结果。

#### F56-04 · getProgressFileName

`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:414-416`

```kotlin
    private fun getProgressFileName(name: String, author: String): String {
        return UrlUtil.replaceReservedChar("${name}_${author}".normalizeFileName()) + ".json"
    }
```

拼接键无法区分分隔符归属。保留原键，自动提交前验证载荷和本地唯一候选。

#### F56-05 · MenuCoverProgress 的等待边界

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1127-1130`

```kotlin
            is ReadBookIntent.MenuCoverProgress -> if (ReadBook.book != null) viewModelScope.launch {
                // 覆盖云端进度直接走 AppWebDav，必须先等云端初始化结束，否则上传被静默丢弃
                readingProgressSyncDelegate.ensureConfiguredNow()
                ReadBook.uploadProgress(true) {
```

等待初始化是已有保护，等待前却未绑定发起时的书。换书后原动作不应覆盖新书。

#### F56-05 · ReadBook.setProgress

`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:743-748`

```kotlin
    fun setProgress(progress: BookProgress) {
        prepareManualNavigation()
        if (progress.durChapterIndex < chapterSize &&
            (durChapterIndex != progress.durChapterIndex
                    || durChapterPos != progress.durChapterPos)
        ) {
```

这里只比较范围和坐标差异。旧会话交付必须在触发导航前拦截。

#### F56-06 · ReadBookLoadDelegate.uploadBookProgress

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:328-332`

```kotlin
    suspend fun uploadBookProgress(book: Book) {
        uploadReadingProgressUseCase.execute(book.toReadingProgress())?.let { uploadTime ->
            book.syncTime = uploadTime
            bookRepository.update(book)
        }
```

回执只有同步时间，实际递交整本书。用替换实例的测试核验新位置与无关列均不受影响。

#### F56-06 · BookDao.upSyncTime

`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:914-915`

```kotlin
    @Query("UPDATE books SET syncTime = :syncTime WHERE bookUrl = :bookUrl AND syncTime < :syncTime")
    fun upSyncTime(bookUrl: String, syncTime: Long)
```

已有按 URL 单调更新的反证。继续检查同键重建与更新零行，防止把前一代确认给新行。

#### F56-07 · WebDav.upload 的字节请求

`libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:416-421`

```kotlin
                webDavClient.newCallResponse {
                    url(url)
                    put(fileBody)
                }.use {
                    checkResult(it)
                }
```

返回结果有检查，构造请求时没有带上先前读到的版本。应在替身核实冲突不会转成无条件重写。

#### F56-08 · downloadAllBookProgress 的 lastModify

`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:461-464`

```kotlin
            if (webDavFile.lastModify <= book.syncTime) {
                //本地同步时间大于上传时间不用同步
                return@forEach
            }
```

相同或较小的服务器时间会阻断后续比较。设备时钟偏快及同秒变更必须独立覆盖。

#### F56-08 · AppWebDav.uploadBookProgress 的本机时间

`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:380-383`

```kotlin
            val url = getProgressUrl(book.name, book.author)
            WebDav(url, authorization).upload(json.toByteArray(), "application/json")
            book.syncTime = System.currentTimeMillis()
            onSuccess?.invoke()
```

此路径在上传返回后读取设备时间。它可作为本机记账，不能证明服务器其他版本都已读取。

#### F56-09 · WebDav.check

`libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:323-326`

```kotlin
            }.use { it.code != 401 }
        }.onFailure {
            currentCoroutineContext().ensureActive()
        }.getOrDefault(true)
```

非 401 和普通传输异常均可得到 true。保留取消传播，区分缺目录和明确服务失败。

#### F56-09 · AppWebDav.uploadBookProgress 前置判断

`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:374-376`

```kotlin
        val authorization = authorization ?: return
        if (!backupGateway.currentSettings.syncBookProgress) return
        if (!NetworkUtils.isAvailable()) return
```

三个分支均在上传前返回。主动覆盖应收到可辨认且脱敏的终态，不能以无提示代替处理。

#### F56-10 · WebDav.parseBody 的 displayName

`libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:253-256`

```kotlin
                val displayName = element
                    .findNS("displayname", ns)
                    .firstOrNull()?.text()?.takeIf { it.isNotEmpty() }
                    ?.let { decodeForPath(it) } ?: fileName
```

显示名经过解码，缺省时使用从已解码 href 得出的文件名。比较时需限定为同一个路径段。

#### F56-10 · downloadAllBookProgress 的查找键

`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:455-460`

```kotlin
            map[it.displayName] = it
        }
        appDb.bookDao.all.forEach { book ->
            val progressFileName = getProgressFileName(book.name, book.author)
            val webDavFile = map[progressFileName]
            webDavFile ?: return@forEach
```

索引使用显示名，查找使用编码后文件名。需验证空格等保留字符、重复项和旧文件都按唯一对象判定。
