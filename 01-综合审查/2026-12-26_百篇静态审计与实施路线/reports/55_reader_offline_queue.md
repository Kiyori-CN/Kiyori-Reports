---
id: "55"
wave: 11
title: "离线章节队列、公平调度与缓存对账"
category: "阅读器内容与会话一致性"
scope: ["libraries/reader/app/src/main/AndroidManifest.xml", "libraries/reader/app/src/main/java/io/legado/app/model/cache/", "libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt", "libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt", "libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt", "libraries/reader/app/src/main/java/io/legado/app/data/repository/", "libraries/reader/app/src/main/java/io/legado/app/domain/", "libraries/reader/app/src/main/java/io/legado/app/help/book/", "libraries/reader/app/src/main/java/io/legado/app/ui/book/", "libraries/reader/app/src/test/java/io/legado/app/model/", "libraries/reader/app/src/test/java/io/legado/app/ui/book/cache/manage/", "docs/doc-src/contracts/legado_md3_reading.md"]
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

# 55 离线章节队列、公平调度与缓存对账

先修复暂停被预读解除、退避章失去调度资格和迟到回调误撤新任务，再核对用户看到的离线结果。最容易独立复核的是一章空文件和一章只有在线图片的书。两者都可能被“下载缺章”提前过滤，前者离线重开没有正文，后者没有本章的离线保留引用。

[队列与恢复](#queue55) · [发现](#find55) · [施工分工](#work55) · [验收](#verify55) · [逐条源码](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

以页首两个 main 为界。产品工作区干净，报告库已有本地交接目录。按两库 AGENTS、CONTEXT 及 `docs/doc-src/contracts/legado_md3_reading.md:14-21,70-85,99-113` 审读。全程静态对照，completed 限于书面审计。未使用真实书库或书源，未执行仓库脚本、构建、测试、安装或联网。

以 `libraries/reader/app/src/main/java/io/legado/app/model/cache/` 全部 Kotlin 文件加两个模型、一个服务和两个指定仓库作分母。用 PowerShell 按 UTF-8 计物理行，用 rg 在 `libraries/reader/app/src/` 反查 CacheBook 调用、ReadPreload、admissionQueue.add、removeAwait、saveContent、changeTo、deleteIfIdle 及同名测试，再逐段追到网关、Room、协程封装、章文件、图片、书架与管理页。外围文件按调用点抽读，不以关键字命中代替全量覆盖。未穷举脚本书源回调、系统重投顺序、文件系统故障、设备权限与漫画渲染。

| 已有归属 | 增量边界 |
| --- | --- |
| `10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:50-80` RA1 与 `work/20261226-blueprint-a-subprocesses/blueprint.md` 1.1–1.2 | A 已要求服务构造前网关就绪。对照 [第 46 篇](46_synthesis_dedup_and_conflict_resolution.md) G 表与 [第 50 篇](50_synthesis_execution_work_orders.md) W055，保留 F17-06/G130 的持久化确认及 RA1 的准入先后。本篇从接收离线请求开始，不重复首读。检索其他旧图未见同一队列结算主单。 |
| [第 20 篇](20_battery_wakelock_fgs_and_broadcast_compliance.md) 清单 114、F21-03/G163、F21-04/G164、F24-04/G188 | dataSync 声明及前台提升沿用旧证，不计独立唤醒锁。W025 持有 Room 迁移、目录事务及 ReadBook、BookshelfViewModel，W031 持有 ACache 驱逐。本文只追离线请求跨这些边界时的状态和回执。 |
| 第 51–53 篇、[第 48 篇](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 R48-10 | 第 51–52 篇的正文位置和画布只作为消费者。F53-01、F53-08 管本地原件与 EPUB 异常，BookHelp.kt 仍归第 53 篇。本文只检查网络非卷章的可读性、占用与引用。未把任何本地篇号写入正式批次。 |

## 2. 现状量化画像与热点分布

| 分组与完整定位 | 文件 / 物理行 | 静态结论 |
| --- | --- | --- |
| `libraries/reader/app/src/main/java/io/legado/app/model/cache/` | 6 / 816 | AdmissionQueue 59、Models 77、Queue 348、Repository 108、StateStore 162、ExplicitCacheBookFifo 62。三类选择、三类来源，书级顺序、章区间与状态投影分离。 |
| `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:48-150,275-364,621-717`、`libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:31-79,290-418,508-976` | 2 / 1,831 | 一个进程内协调器、按 bookUrl 持有模型，单书任务按 index 标记。并发配置裁至 1–8，显式只挑一书，正文任务超时参数 120 秒。 |
| `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:62-76,124-207,237-515,527-590` | 1 / 636 | 六种动作。配置 maxActiveBookCount 为 1，但生产提交直接进分书缓冲，未找到 admissionQueue.add 调用。等待旧队列的计数不能当分书缓冲数量。 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/CacheBookDownloadRepository.kt:11-42`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt:27-248` | 2 / 290 | 前者委托启动，后者执行孤章与字数维护。字数补齐跳过卷，遇未解析章不写整书合计。 |
| 总计 | 11 / 3,573 | 主分母 11/11 已读，未读 0。统计不表示运行成本或现场发生率。 |

测试另算。`libraries/reader/app/src/test/java/io/legado/app/model/cache/` 的准入、区间、区间对照、状态、退避、FIFO 六类各有 5、9、4、6、3、11 个 `libraries/reader/app/src/test/java/io/legado/app/est`，加 `libraries/reader/app/src/test/java/io/legado/app/model/CacheBookModelResumeTest.kt:19-201` 的 7 个及 `libraries/reader/app/src/test/java/io/legado/app/model/CacheBookPendingReadRequestTest.kt:8-57` 的 4 个，共 8 文件 49 个标记。另核 `libraries/reader/app/src/test/java/io/legado/app/ui/book/cache/manage/CacheMaintenanceRulesTest.kt:32-69` 的孤章规则，不并入。test 和 androidTest 对 CacheBookService 字面检索均为零，不能排除间接覆盖。

<a id="queue55"></a>

### 队列状态与事件

表中状态描述可观察的归属，并非建议再设一份队列。A、B 是两本不同的书，i、j 是同书不同章。

| 事件 | 当前转移与证据 | 需要保持的判据 |
| --- | --- | --- |
| 单选、整段、批量 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/CacheBookChaptersUseCase.kt:12-35` 去重或按闭区间计数，`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/BatchCacheDownloadUseCase.kt:15-44` 跳过本地、视频及指定音频，按书返回数。`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:326-391` 发逐书 Intent。 | 区分用户选择、服务受理、实际待执行和现存可读四个数。Single 经 `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:209-230` 还原为同端点 Range，不可假定走模型的 Single 提前分支。 |
| 准入、建目录 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:268-336,338-402` 同书串行出缓冲，异书可并发。缺书或源记书级失败，空目录取详情及目录，成功再放章节。 | 首次接收次序贯穿查询。加载失败释放下一书，不允许旧请求在暂停或移除后直接转运行。 |
| 合并、升级 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadQueue.kt:118-169,208-215,309-347` 将显式用途与待发区间分开，重叠按并集计数，运行中同章重请保留待复核。模型 321–331 行优先少量离散章，上限 16。 | 已在下的预读不应重开第二条正文请求。显式升级只补缺图与离线引用，复核项与实际网络启动次数分开。 |
| 队首与抢占 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:77-149,539-618` 优先派显式队首，再给不在显式表的书机会。恢复时其他显式书已在途则移尾，仅等待则可移头。 | 显式优先针对可用槽，不强杀在途预读。新显式加入不会自动撤销既有工作。既定整书独占不承诺轮转或无限输入下的等待上界。 |
| 两条预读及正文抢读 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:155-165` 走网关。另一条由 `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt:1295-1322` 直接 addDownload 与 startProcessJob，同用 processMutex。正文另走 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:1530-1551,1598-1629` 的 download 或 downloadAwait。 | 预读尊重暂停。用户直接点读可取得内容，不能解冻整书或抹掉离线任务。相同请求保留原 resetPageOffset 取或、preserveReadAloudPosition 取且的合并规则。 |
| 暂停、继续、取消 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:210-266,420-495` 整书暂停转移等待和在途索引，单章恢复只释放所选，stop 清任务。`libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:148-183` 全局恢复与继续调度使用不同动作。 | 暂停可逆，取消不得自行复活。只排空对应尝试，旧取消不能消费后来的读请求。 |
| 失败、退避、重试 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadModels.kt:3-15` 与 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:356-392,645-654`。普通队列失败计到 3 停，正常路径依次等 1、2 秒，第三次不等。即时阅读 onError 路径不经这段 delay。 | 最多共三次普通尝试。4 秒是函数的其他输入值。ConcurrentException 分支不累计，但 `libraries/reader/app/src/main/java/io/legado/app/help/ConcurrentRateLimiter.kt:110-127` 自有等待，未证明会无限直达队列。 |
| 写完、读回、计数 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:508-561,631-670,831-852` 区分缺章、卷、命中、补图、取文再补图。直接阅读可先显示正文。`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:189-207,669-676` 区分完成单元与唯一章。 | 文件命中跳过不增加成功，卷可发章节事件，不能把事件数当新增可读章。正文可显示与显式图引用齐备分别确认。 |
| 移除、清缓存、换源 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:444-505` 先取消准入再等退出。`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/DeleteBooksUseCase.kt:13-25` 在线书先回调后删目录和书。`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ChangeBookSourceUseCase.kt:96-122` 清或移目录，再事务换书并迁移会话。 | 移出书架不等于用户要求删除原件。按旧书及目录代次停写，提交后只接纳新目录工作。 |

### 停服和进程重建的恢复判据

- `libraries/reader/app/src/main/AndroidManifest.xml:114` 仅在非导出 :reader 服务承接。正常停止命令返回 START_NOT_STICKY，其余默认 START_REDELIVER_INTENT，见 `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:124-150,186-206`。同进程销毁调用 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:638-659`，暂停模型可保留。状态投影在 `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadStateStore.kt:103-120` 清运行与成功、筛留暂停和失败。另有 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:2133-2147` 在服务未运行时异步 close，`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:621-636` 会清模型。故同进程也要核对模型仍在，不能只看暂停徽标。
- 进程丢失后，单例表、FIFO、暂停集合、尝试次数与请求等待者都不能作为已恢复证据。系统若重投，先验证动作、原书、来源、当前章节及有效选择，拒绝已不存在的目标，已满足显式条件的章只对账。旧 Intent 仅有 URL 与索引，无法证明旧目录同一性时停止未确认派发，由原有用户动作重新选择。不能用默认第 0 章、最近一本或另一个来源推断原意。
- 没有重投时，从当前目录及已有文件重算可读项，旧平铺和新分章布局都保留。无持久证据的任务不宣称自动恢复，不新建后台扫描、常驻服务或持久下载功能。进程内用户单独暂停及撤销的验收，和进程死亡后只能证实磁盘内容的验收分开记录。

## 3. 制度性与根因诊断

### 两个不同的“先来”

服务在 `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:284-312` 按书建缓冲，getOrCreate 在 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:275-291` 先查书与源。A 先收、B 后收，令 A 的查询晚返回，B 可先 ensure。即使 A 已 ensure，在章节数返回前还没有 loading 或 waiting，`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:89-113` 仍能选 B。已有两次快照和先登记再暴露的保护只约束可见模型。`libraries/reader/app/src/test/java/io/legado/app/model/cache/ExplicitCacheBookFifoTest.kt:71-132` 可证明筛选和重新取快照的预期，不能证明跨 IO 的顺序。应把公平性明确为服务接收显式请求的次序，保留用户主动恢复的既有例外，不对 Set 的枚举顺序或跨次批量选择先后作额外承诺。

准入还有一段不属于任何可暂停集合的时间。首次 A 已从缓冲弹出，但尚未查到书，暂停只枚举已有代次键，且会清 admitting 标志并释放等候者。此时 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:693-703` 可见的模型和 pending 都为空。另一种时序是已有 loading，暂停清掉 loading，旧显式 addRequest 再解冻。移除另有 cancelAdmission 递增代次，不能据此推断暂停同样安全。尤其 `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:365-395` 在网络等待返回后先写章节、更新书，随后才看代次，故仅在 addRequest 前检查仍不够。

### 被提前撤掉的章

- 在 i 暂停但整书仍运行时，给同一 i 发 ReadPreload。三个选择分支都移除 pausedChapterSet，调度可再次看见 i。`libraries/reader/app/src/test/java/io/legado/app/model/CacheBookModelResumeTest.kt:98-118` 已验设计是整书暂停 0–5 后预读 6，与本例不同。整书暂停标志仍为真时不会立即下发，这也是反证。
- 令 i、j 为队首最后两章，i 第一次失败，j 在 1 秒内完成。onPreError 已撤 i 的运行项和任务，j 收尾看不到它。随后 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:797-804` 按 URL 移除模型及 FIFO。旧 i 在 finally 重新排进旧对象，却未重新注册。若用户在此期间停书，hasQueuedDownloads 也不包含纯退避。多个并发失败共用一个 waitingRetry，先醒的章会清掉整书标志。失败在 `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadStateStore.kt:48-56,137-160` 已可见，直到候选再次领取才清，进度可能先显示已结束。
- `libraries/reader/app/src/main/java/io/legado/app/help/coroutine/Coroutine.kt:131-159` 主动取消后另起回调，`libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:655-664` 只有 finally 比较任务身份。i 在旧取消抵达前恢复并开新任务时，旧 onCancel 可移掉新任务。另一路候选已登记而仍在查库时，`libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:785-821,879-892` 把无句柄的运行索引当残留，且先启动后记句柄；等待式调用也未检查 add 的结果。仅用章号无法区分预约、实际执行与重开。

### 磁盘和 UI 对同一章给出的不同答案

`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:204-210` 拒绝非卷空正文，随后调用 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:229-264` 写入，异常在保存层记录。完全缺文件时 `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadRepository.kt:45-57` 会因缺正文报错，不能笼统说写失败总报成功。真正的缺口是已有空文件符合 isFile，扫描没有图片时默认通过，读端却删除空件。管理页另按 `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:670-714` 在入队前排除“完整章”。`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:760-792` 只看图文件存在，而 371–379 行要求按章保留并验证图片。有效在线图因缺保留仍可能被 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookImageFileStore.kt:115-141` 清理。显式下载若真的到达模型，有用途复核和补图保护，问题集中在早筛与空正文。

`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:409-447` 移除等待 30 秒后返回 false，无任务也可为 false。模型 stop 使用 `libraries/reader/app/src/main/java/io/legado/app/help/coroutine/CompositeCoroutine.kt:73-82` 发取消，未确认写者离开。管理页即使继续清理，`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheCleanupRepository.kt:15-19` 查到书就返回 true，而 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:123-156` 对忙目录可以跳过删除或排队移动。批量删书从 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt:726-751` 进入，在线删除回调仅见 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCallbackRepository.kt:12-16`，实际 DAO 删除见 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookDomainRepositoryImpl.kt:63-72`。若旧正文保存跨过删书或换源，可在原目录留下迟到文件，未证明每次都会复现。

孤章维护已有两个良好限制。`libraries/reader/app/src/main/java/io/legado/app/domain/model/CacheMaintenanceRules.kt:23-34` 在空目录时不产出候选，排除 images；执行前再扫描并取用户选择的交集。但 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt:193-228` 的忙书快照不能替代图片占用，未知目录也参与比对。与 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookImageFileStore.kt:146-159` 原子拒绝在用文件相比，`libraries/reader/app/src/main/java/io/legado/app/utils/FileUtils.kt:337-369` 是普通递归删除。过时目录、未知文件和锁定图片必须逐项区分。

<a id="find55"></a>

## 4. 发现清单（Findings）

| 编号 | 等级 | 代码位置与符号 | 影响与触发 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F55-01 | P2 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:326-338,384-392,489-500` start、resume；`libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:811-824` downloadChapter | 启动拒绝、缺书早退仍可能提示已加入，恢复失败也返回 true | 网关不传回受理结果，选中数被当受理数 | 中 | 不隐式重启或报成功 |
| F55-02 | P2 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:268-336` submitDownloadRequest；`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:89-126` selectExclusiveFifoHead | A 先到、查询慢，B 可先拿槽，恢复与插队难以区分 | 按准入进展登记，未在接收点冻结位置 | 中 | 保留显式独占、预读并行 |
| F55-03 | P1 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:237-261,285-312,365-411` flushPendingAdmissionsIntoModels、isCurrent；`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:503-512` pauseAllFromService | 已出缓冲的首个请求可越过全局暂停，移除后还可能有旧目录写入 | 默认代次未登记，暂停清除在途标志，写后才判代 | 高 | 暂停不可自行解除，W025 事务 |
| F55-04 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:290-321,445-462` addRequest、pauseDownload | 单章暂停后同章预读把该章重新投入下载 | 仅整书解冻区分来源，章暂停无条件清除 | 中 | 尊重暂停和用户指定范围 |
| F55-05 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:356-417,565-597,645-654` onPreError、onFinally | 并发尾章收尾可摘掉仍在退避的书，使既定重试失去调度资格 | 书级布尔值无法表达多个退避章，摘书条件不完整 | 高 | 不放宽重试上限，不吞取消 |
| F55-06 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:394-403,655-664,758-767,792-821` onCancel、downloadAwait | 快速恢复会被迟到取消清掉，正文抢读与候选预约相撞可能双取同章 | 章号代替本次执行身份，预占到挂任务之间存在窗口 | 高 | 同一章同代只提交一次 |
| F55-07 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:670-714` isChapterFullyCached；`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:371-379,768-792,883-903` hasContent、getContent | 空文件或仅有在线图时显式下载可跳章，离线重开缺文或缺图 | 可见、可读与已保留使用不同判据，弱检查提前短路 | 中 | 历史平铺、空卷及本地编辑不动 |
| F55-08 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:798-808` deleteBookCache；`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ChangeBookSourceUseCase.kt:102-119` changeTo；`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/DeleteBooksUseCase.kt:13-25` execute | 清理跳过仍提示成功，旧章保存可能跨过删书或换源 | 解除排队与实际写者退出缺共同确认 | 高 | 保留用户原件、进度及迁移选项 |
| F55-09 | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt:62-90,193-228` deleteOrphanedChapters | 非空章节表下，未知子目录若被选中或检查后又占用，仍可能递归删除 | 名称差集过宽，删除未经过既有文件占用关口 | 中 | 未知、在用或路径存疑即跳过 |
| F55-10 | P2 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:188-191,565-575` hasLaunchableChapters；`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:258-267,684-691` isRun；`libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:527-545` runDownloadLoop | 等目录时反复派空模型，末次摘要被节流时可能反复进入空循环 | 加载被当可发章，显示快照参与存活判断 | 中 | 不改前台服务类型和唤醒策略 |

第 10 项有两条独立触发路径。loading 为真时空候选保留模型，发射过就不会走 800 ms 的无工作等待。`libraries/reader/app/src/main/java/io/legado/app/utils/FlowExtensions.kt:28-36` 有并发限制但未等待目录事件。另一条是摘要在 100 ms 内拒绝刷新，taskMap 已空而 lastQueueStats 仍大于零，外层 continue 绕过 60 秒空闲分支。若上次快照已经为零或及时刷新则不成立。这里没有耗电或持续时间实测。

<a id="work55"></a>

## 5. 分阶段打磨与重构方案

以下是拟议内部变更，不改现有产品入口。表中每行只有一位写入负责人，跨卡按接口交样例。后续阶段需要前一阶段文件时回原卡合并，按完整路径重定位后再审。

| 阶段、工单与唯一负责人 | 互斥写集 | 实施与回滚 | 追踪 |
| --- | --- | --- | --- |
| 一、55-A 章节模型负责人 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadQueue.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadStateStore.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/CacheBookModelResumeTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/CacheChapterAttemptTest.kt`（拟建） | 将单章预约、正文、补图、退避和终结的判断集中到模型。预读对暂停索引做排除，保留现有区间孔。回退前停止领取并等待本代回调退出，清内存投影后按实件复核。 | F55-04、05、06 → V55-04、05、06 |
| 一、55-B 协调器负责人 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/cache/ExplicitCacheBookFifo.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/CacheCoordinatorOrderTest.kt`（拟建） | 服务接收时向现有 FIFO 预约，加载不派章。只有当前模型、同代且空闲才能摘书，调度直接读取模型。回退时撤新派发器与预约入口，保留原队列和用户暂停。 | F55-02、03、05、06、10 → V55-02、03、05、06、10 |
| 二、55-C 由 W055 服务负责人合并 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt`、`libraries/reader/app/src/test/java/io/legado/app/service/CacheBookCommandTest.kt`（拟建） | 先通过 RA1，序列化命令接收，IO 在临界区外；首条即登记代次，将在途请求保留至确认退出。取消及暂停先关准入，写前在 W025 事务边界复验。失败撤服务适配并联撤 55-B 对应入口，保留保护性拒绝。 | F55-02、03、08、10 → V55-02、03、08、10、11 |
| 二、55-D 下载网关负责人 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/CacheBookDownloadRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/CacheBookChaptersUseCase.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/BatchCacheDownloadUseCase.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/CacheDispatchReceiptTest.kt`（拟建） | 保留既有网关签名，启动拒绝由 55-B 提供内部失败结果，仓库走既有异常通道；批量区分已交付与未交付，不重发已交部分。UI 在 IO 取显式复核结果，清理据实提示。先撤消费者，再撤结果适配。 | F55-01、07、08 → V55-01、07、08 |
| 三、55-E 离线文件核对负责人 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/model/CacheMaintenanceRules.kt`、`libraries/reader/app/src/test/java/io/legado/app/ui/book/cache/manage/CacheMaintenanceRulesTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/CacheOfflineReadbackTest.kt`（拟建） | 使用既有正文检查和图片引用，统一显式早筛及完成校验。只接纳能证明属于章缓存的孤项。回滚先暂停清理，复用原读路径，遇不明件保持原位。 | F55-07、09 → V55-07、09、11 |
| 三、55-F 书架变更负责人 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/DeleteBooksUseCase.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ChangeBookSourceUseCase.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheCleanupRepository.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/CacheBookMutationTest.kt`（拟建） | 领取原书和必要目标书的独占维护权，经 55-C 确认退出再变更，单书清理返回实际结果。逆序撤调用，已改目录只按同批已核副本与 Room 对应关系恢复，禁止清库。 | F55-08 → V55-08、11 |

### 合并时需要落实的接口

1. **按章结束。** 在模型锁内执行 `claim(bookGeneration, chapterUrl, index, attempt)`，先占位再查询，查询确认 URL 后挂任务再启动。正在预约也算活跃。相同身份的正文请求订阅现有结果，用户点读先回正文，图片继续由原模型结算。每次回调，包括进度、失败、取消、finally 和读请求消费，先比较模型对象、尝试号与阶段。退避表按章存届时可执行的尝试，先登记再释放运行项，暂停转移、取消移除，只有终次失败计入完成。释放任务时无条件从所属 CompositeCoroutine 注销自身，禁止误删后继任务。
2. **按书调度。** `reserve → loading → runnable → drained` 中 loading 和退避占顺序但不派空任务。抢占只发生在下个可用槽，预读转显式时复验当时队首。暂停命令先冻结派发，再把缓冲和已领取的请求纳入同一代判断，旧任务退出后再通知等待者。模型变化以可重查的状态唤醒调度器，避免依赖可丢的通知事件；界面摘要只作投影。启动拒绝时不提前解冻，受理后再切换暂停状态。旧服务仅能结束自己的 startId。
3. **按文件提交。** `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:610-624,916-946` 已有当前优先、历史原位及只读非空检查。对网络非卷章先确认可读取，再验显式引用和图有效性。新写须在发布前与本次正文逐字核对，不能只比长度。无本次参照的历史非空文只能确认可读取，不声称完整。已读正文不因图失败被错误页替换。第 53 篇负责人独占 BookHelp.kt 的返回值、同卷写完再发布以及已有 imageFiles.deleteIfIdle 的委托，55-E 只消费。引用仍用既有章键，不改旧目录和索引格式。
4. **维护与旧锁。** 55-B 的维护入口按固定顺序冻结涉及的 URL，不持模型锁等待 IO。区分无任务且静默、已排空、超时与失败。后两者拒绝清理，不将 false 当成功。先确认写者和图片租约，再复查书源、目录和目标。换源按原选项准备可撤销变更，Room 提交失败保留原书原目录，提交成功才确认清理。W025 单一负责人合并 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt` 的目录事务以及 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt` 的调用适配，旧事务单不在本篇重计。第 51–52 篇不写调度器。若维护前提无法证明，保留原件并通过既有失败路径返回。

## 6. 兼容性、风险与红线核对表

| 边界 | 不变量与停线条件 |
| --- | --- |
| R48-01、04、05 | 自有 APK 0.1.0/1、库 0.1.0、身份及命名空间不变。reader 不依赖 app，保留进程、服务动作、历史路由、存储键、兼容入口、AIDL/JNI 和协议。Nightmare 原执行器与命名空间、独立 webtoapp:shell、WebToApp 上游及来源锁不动。terminal 仅父仓引用。 |
| R48-02、03 | CacheBook 持调度，模型持单章尝试，服务仅持准入和生命周期，UI 与通知消费快照。无来源授权不替换目标，无确认不重发，取消清理后传播。不得记录书名、正文、URL、凭据或用户路径。 |
| R48-06、07 | Room 和 ObjectBox 版本、UID 与备份原样保留。保留原离线资源、旧平铺文件、分章目录、图片索引、用户编辑、本地空章及卷。未知目录、跳转、在用、缺少匹配副本或新旧库不符时不得继续删除。 |
| R48-08、09、10 | 双语 README、许可、署名、上游来源、历史验收证据与忽略的本机输入不动，缺本机材料不判缺陷。保留 W025、W055 和第 53 篇的原文件锁，验证证据不足即保持待验，撤回按消费者到提供者逆序。 |

## 7. 防退化制度与自动化守卫设计

- 55-A 用可暂停的假时钟和受控任务完成器枚举“领取、挂接、取消、恢复、旧回调”排列，每步断言同一尝试至多一次完成，退避仍有归属，暂停章不被预读唤醒。允许重复显式请求留下待复核索引，禁止由此多开一个正文写者。区间仍与现有随机对照测试比较，不把整个大区间为每次调度展开。
- 55-B/C 在服务接收、目录查询返回、模型可见和写入提交四处设置测试屏障。记录合成书序、章序、尝试号、领取与释放次数。等待目录或退避时，静止时钟下不得反复产生空候选；每次释放由原对象确认。让 B 的查询先结束作为反例，同时要求 A 失败后 B 能启动。
- 55-D/E/F 用隔离临时目录、内存数据库和假仓库做前后对照。成功须有当前章可离线重读的证据；清理前后核对允许变化集合和实际减少字节。保留一套旧布局、空章节表、未知目录、同名不同来源和图片持有样本。任何非目标内容变化、假成功、未运行用例或未释放占用均阻止该卡交接。

<a id="verify55"></a>

## 8. 后续实测与 `verification_pending` 清单

均未执行。以下命令以产品根为工作目录，前提是后续明确允许测试、Windows 的 Android 工具链及依赖已齐备。第 5 章标为拟建的类在当前基线不存在，须先落地。既有类中的新增场景也未实现。每条须核实测试结果包含指定用例，零用例或环境不齐保持待验。

| 编号 | 状态 | 关联与额外前提 | 建议命令 | 样本、通过和失败判据 |
| --- | --- | --- | --- | --- |
| V55-01 | verification_pending | F55-01，55-D 拟建启动替身 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheDispatchReceiptTest"` | 缺书、正常、拒绝启动及第二本拒绝。仅真实接受项进计数，失败可见；误报整批、自动重放或恢复失败解冻即失败。 |
| V55-02 | verification_pending | F55-02，55-B 拟建查询屏障 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheCoordinatorOrderTest" --tests "*ExplicitCacheBookFifoTest"` | 并发 1、8，A 先收晚查，B 先就绪，C 预读。A 有资格时先派，主动暂停后 B 前进，有在途时恢复 A 移尾。越序、饥饿或误杀 C 即失败。 |
| V55-03 | verification_pending | F55-03，55-C 拟建服务夹具 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheBookCommandTest"` | 首个请求出缓冲后暂停、取目录中移除、暂停后明确恢复。冻结期间零新运行，取消后零旧代写入，恢复一次；提前完成等待者或静默解冻即失败。 |
| V55-04 | verification_pending | F55-04，55-A 扩既有暂停类 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheBookModelResumeTest" --tests "*CacheDownloadQueueParityTest"` | i 暂停，分别发 Single、Indices、Range 覆盖 i 和 j。仅 j 可调度，手动恢复 i 一次。误启动、重复计数或漏 j 即失败。 |
| V55-05 | verification_pending | F55-05，55-A 拟建假时钟 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheChapterAttemptTest" --tests "*CacheRetryBackoffTest"` | i 失败后 500 ms 完成 j，再试双章错峰失败。普通失败首次 1 秒、下次 2 秒退避分别结束后可领，第三次失败终结。提前摘书、取消后复活或多记终态即失败。 |
| V55-06 | verification_pending | F55-06，55-A 拟建旧回调屏障 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheChapterAttemptTest" --tests "*CacheBookPendingReadRequestTest"` | 查询中抢读、同章等待式读取、先恢复再交旧取消、预读升级。每代一个正文写者，旧取消不改新代，读请求标志合并一致；任一错配即失败。 |
| V55-07 | verification_pending | F55-07，55-D/E 拟建隔离目录 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheOfflineReadbackTest" --tests "*BookImageFileStoreTest"` | 新旧布局、零字节、截短写、在线无引用图和已保留图。合格件断网重读一致，缺引用补齐后才完成。跳过空件、误删旧件或损图通过即失败。 |
| V55-08 | verification_pending | F55-08，55-C/F 拟建写者与事务屏障 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheBookMutationTest"` | 30 秒超时、无任务、图片占用、删书、换源同索引异 URL、事务失败。只在静默时提交，失败保留原书，旧代无迟写。假删除成功或错误复用即失败。 |
| V55-09 | verification_pending | F55-09，55-E 扩既有规则并拟建文件夹具 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheMaintenanceRulesTest" --tests "*CacheOfflineReadbackTest"` | 扫描后合法化、重新占用、未知目录、images、空目录表和已确认孤章。仅最后一项可删，按实件核减。误删或错误计数即失败。 |
| V55-10 | verification_pending | F55-10，55-B/C 拟建调度计数 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheCoordinatorOrderTest" --tests "*CacheBookCommandTest"` | 固定时钟等待目录，另使最后一章在摘要节流窗口结束。无空派发，结束时调度退出，新请求照常启动。重复空转或旧 stop 结束新命令即失败。 |
| V55-11 | verification_pending | F55-03、07、08，55-C/E/F 拟建重建用例，另需获准的隔离设备与合成数据 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheBookCommandTest" --tests "*CacheOfflineReadbackTest" --tests "*CacheBookMutationTest"` | 先重建服务和内存 owner，分别给空 Intent、旧索引与有效重投。再在设备记录实际投递与离线重开，区分停服、系统回收和用户停止。只认现有文件及可证实的同代请求；无证据续发、默认第零章、错误宣称恢复或丢已存正文均失败。仅 JVM 通过不结设备项。 |

### 可核验源码摘录

#### F55-01 · CacheBook.startCacheBookService

`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:389-391`

```kotlin
        } catch (e: Exception) {
            LogUtils.e("CacheBook", "启动下载服务失败: ${e.localizedMessage}")
            false
```

服务启动异常被折为 false。请求路径必须把这个拒绝交回调用者，不能从选中数推导已入队数。

#### F55-01 · BookCacheManageViewModel.downloadChapter

`libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:816-820`

```kotlin
            cacheBookChaptersUseCase.execute(bookUrl, listOf(chapterIndex))
            true
        }.onSuccess { enqueued ->
            if (!enqueued) return@onSuccess
            _effects.tryEmit(BookCacheManageEffect.ShowMessage("章节已加入缓存队列"))
```

调用正常返回就取 true 并提示已加入。缺书早退和启动被拒应能与已交服务区分。

#### F55-02 · CacheBookService.submitDownloadRequest

`libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:285-288`

```kotlin
            val generation = admissionGenerations[request.bookUrl] ?: 0L
            admissionBuffers.getOrPut(request.bookUrl) { ArrayDeque() }
                .addLast(AdmissionRequest(request, fromAdmissionQueue, generation))
            admittingBookUrls.add(request.bookUrl)
```

此时只在按书划分的缓冲中登记，缺少跨书接收序。首次请求的等待位置应在异步查询前确定。

#### F55-02 · CacheBookService.processAdmissionRequest

`libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:331-336`

```kotlin
        if (request.source != CacheDownloadSource.ReadPreload) {
            CacheBook.ensureExplicitFifo(request.bookUrl)
        }

        val book = cacheBook.book
        val chapterCount = appDb.bookChapterDao.getChapterCount(request.bookUrl)
```

查到模型后才登记显式书，此后还要查章节数。前一本已登记但尚无可运行章时，仍可能被后一本越过。

#### F55-03 · CacheBookService.flushPendingAdmissionsIntoModels

`libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:238-241`

```kotlin
        val bufferedRequests = synchronized(admissionLock) {
            admissionGenerations.keys.toList().forEach { bookUrl ->
                admissionGenerations[bookUrl] = admissionGenerations[bookUrl].orZero() + 1L
            }
```

只更新已有代次键。此前仅按默认 0 提交的首个请求未必在这些键里，已出缓冲的请求也不在随后搬移的集合中。

#### F55-03 · CacheBook.pauseAllFromService

`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:503-506`

```kotlin
    internal fun pauseAllFromService(): Boolean {
        val hadTasks = hasQueuedDownloads
        if (!hadTasks) return false
        isPaused = true
```

尚无模型或可见待准入数时在写暂停标志前返回。应在接收暂停命令时先阻止旧申请变成可运行任务。

#### F55-04 · CacheBookModel.addRequest

`libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:316-321`

```kotlin
                is ChapterSelection.Single -> {
                    canceledDownloadSet.remove(selection.index)
                    pausedChapterSet.remove(selection.index)
                }
            }
            queue.enqueue(request)
```

Single 分支直接清除单章暂停，Range 与 Indices 也无来源判断。预读不应移除用户对同章的暂停。

#### F55-05 · CacheBookModel.onPreError

`libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:361-365`

```kotlin
                host.stateStore.markFailed(book.bookUrl, chapter.index)
            }
            onDownloadSet.remove(chapter.index)
            chapterTasks.remove(chapter.index)
        }
```

普通失败先记失败再移走运行索引和任务。实际重试发生在退避之后，期间必须有可暂停、可撤销的章级占位。

#### F55-05 · CacheBookModel.onFinally

`libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:409-413`

```kotlin
        synchronized(this) {
            shouldRemove = queue.waitingCount() == 0 && onDownloadSet.isEmpty() && pausedChapterSet.isEmpty()
        }
        if (shouldRemove) {
            host.onTaskRemoved(bookUrl)
```

兄弟章节收尾会根据三个集合摘书，未包含退避中的章节。验收应在另一章完成后仍能找到原章。

#### F55-06 · CacheBookModel.onCancel

`libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:394-398`

```kotlin
    private fun onCancel(index: Int, requeue: Boolean = true) {
        synchronized(this) {
            onDownloadSet.remove(index)
            chapterTasks.remove(index)
            val wasCanceled = canceledDownloadSet.remove(index)
```

回调按章号撤销任务，未验证当前任务是否仍为原对象。旧回调只能终结对应尝试。

#### F55-06 · CacheBookModel.downloadAwait

`libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:758-762`

```kotlin
    suspend fun downloadAwait(chapter: BookChapter): String {
        synchronized(this) {
            onDownloadSet.add(chapter.index)
            queue.removeChapter(chapter.index)
            notifyDownloadSetChanged()
```

等待式正文读取直接加入运行集，未按 add 的结果区分新旧请求。与离线任务重叠时应复用同代正文结果。

#### F55-07 · BookHelp.hasContent

`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:772-775`

```kotlin
            true
        } else {
            cachedChapterContentFile(book, bookChapter).isFile
        }
```

普通在线章只看文件身份，零字节文件也能命中。需要对照实际读取判据。

#### F55-07 · BookHelp.getContent

`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:884-889`

```kotlin
        val file = cachedChapterContentFile(book, bookChapter)
        if (file.exists()) {
            val string = file.readText()
            if (string.isNotEmpty()) {
                return string
            }
```

读取只返回非空字符串，空的在线缓存随后删除并落到 null。离线验收不能把这种文件当成可读章。

#### F55-07 · BookCacheManageViewModel.downloadableChapterIndexBatches

`libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:680-683`

```kotlin
                if (
                    chapter.isVolume ||
                        isChapterFullyCached(book, chapter) ||
                        model?.isPaused(chapter.index) == true ||
```

显式批量选章先过滤已缓存章。只有在线图而没有离线保留引用时，弱判断会阻断后续升级。

#### F55-08 · BookCacheManageViewModel.deleteBookCache

`libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:800-803`

```kotlin
            CacheBook.removeAwait(context, bookUrl)
            clearBookCacheUseCase.execute(bookUrl)
        }.onSuccess {
            _effects.tryEmit(BookCacheManageEffect.ShowMessage("缓存已删除"))
```

移除回执和清理结果都未被消费。超时、忙或未找到时不能向用户确认删完。

#### F55-08 · ChangeBookSourceUseCase.changeTo

`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ChangeBookSourceUseCase.kt:104-109`

```kotlin
        if (options.deleteDownloadedChapters) {
            BookHelp.clearCache(oldBook)
        } else if (oldBook.bookUrl != newBook.bookUrl) {
            BookHelp.updateCacheFolder(oldBook, newBook)
        }
        database.withTransaction {
```

旧目录处理在 Room 事务之前。需要在此之前排空旧代写入，事务失败后保留与原书匹配的可读缓存。

#### F55-09 · BookCacheMaintenanceRepository.collectOrphanEntries

`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt:201-204`

```kotlin
        val bookDir = bookDir(book)
        val entries = bookDir.listFiles() ?: return null
        val candidates = entries.filter { it.isDirectory || it.name.endsWith(CHAPTER_CONTENT_SUFFIX) }
        val orphanNames = CacheMaintenanceRules.findOrphanSubjects(
```

候选包含所有子目录。未识别的目录必须保留，不能仅因不在章节表就被递归删除。

#### F55-09 · BookCacheMaintenanceRepository.deleteOrphanedChapters

`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt:82-87`

```kotlin
            val entry = File(bookDir, name)
            if (!entry.exists()) return@forEach
            val size = lengthOf(entry)
            if (FileUtils.delete(entry, true)) {
                deleted++
                freed += size
```

确定候选后按路径直接删除并累计容量。执行时仍要验证目录身份、当前章节和图片占用。

#### F55-10 · CacheBookModel.hasLaunchableChapters

`libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:188-191`

```kotlin
    @Synchronized
    fun hasLaunchableChapters(): Boolean {
        return !isPaused && (queue.hasLaunchableChapter(onDownloadSet) || isLoading)
    }
```

正在加载目录本身也可导致发射，尚无章节时没有实际下载候选。加载应保留次序并等待完成信号。

#### F55-10 · CacheBookService.runDownloadLoop

`libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:535-539`

```kotlin
                if (CacheBook.isRun) {
                    idleSince = -1L
                    CacheBook.startProcessJob(cachePool)
                    continue
                }
```

只要 isRun 为真就立即重入，下面的空闲超时覆盖不到此分支。应以实时存在的工作决定是否再调度。
