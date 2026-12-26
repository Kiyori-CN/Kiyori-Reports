---
id: "81"
wave: 14
title: "本地生图模型、断点传输与安装确认"
category: "离线媒体、模型与跨设备数据"
scope: ["libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/", "libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/", "tools/nightmare_mobile/", "apps/android/src/main/java/com/kiyori/data/anima/", "apps/android/src/main/java/com/kiyori/data/imagegeneration/", "apps/android/src/main/java/com/kiyori/runtime/anima/", "apps/android/src/main/java/com/kiyori/runtime/imagegeneration/", "apps/android/src/main/assets/anima/", "apps/android/src/main/assets/local_image_catalog.json", "apps/android/src/test/java/com/kiyori/", "libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261027-anima", "20261112-nightmare", "20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 5
verification_pending_items: 11
---

# 81 本地生图模型、断点传输与安装确认

优先保护手填同名导入前的模型，再让“已安装”与本次目录扫描和必需文件检查一致。当前工作台走 Nightmare。两个宿主历史库仍有独立清单、租约和测试，不能用它们较严格的摘要校验替当前下载器背书。10 条均为静态条件判断，发生概率、网络行为、空间峰值及掉电恢复待证。

导航　[范围](#1-审计目标范围前置基线与扫描方法) · [热点](#2-现状量化画像与热点分布) · [链路](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [实测](#8-后续实测与-verification_pending-清单) · [源码](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

- 两库 main 与页首一致。按双方 `AGENTS.md`、产品 `CONTEXT.md`，以 `docs/doc-src/architecture/nightmare_mobile.md:5-22,36-49,151-158`、`docs/doc-src/contracts/image_processing.md:9-13`、`docs/doc-src/contracts/kiyori_account.md:22-23` 为边界。模型管理不附加新推理准入。旧格式与目录对照 `docs/doc-src/architecture/anima_local_generation.md:3-5,35-44,51-54`，不处理静态包体、推理、画布、柔性清单实现和引擎性能。
- `git ls-files` 确定下表文件，`rg -n` 追踪 `importAny`、`importInbox`、`installModel`、`missing`、`registered`、`installedIds`、`resumeMove`、`pendingBytes`、`foregroundTransfer`、`installedModelId` 的生产和测试引用。对含 NUL 字符的原 MainActivity 只按 `rg -a -n` 定点读文本。以 PowerShell UTF-8 行数、JSON 数组长度和 `@Test` 字面出现次数统计。对照生成变换及源集，未执行生成器、构建、测试、安装、设备、网络或下载，未读取用户模型或下载凭据。
- 入口反查覆盖 `apps/android/src` 的非 test Kotlin、Java 与主清单。`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:314,1129` 和 `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:460` 直接开 Nightmare，`apps/android/src/main/java/com/kiyori/integration/anima/AnimaGenerationRoute.kt:30,41,60-71` 的兼容路由也由 `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt:18-21` 交给同一 Activity。`libraries/nightmare/src/main/AndroidManifest.xml:15-22` 保持隔离。`apps/android/src/main/AndroidManifest.xml:743-750` 仍声明两项数据同步服务。跨文件直搜 AnimaModelRepository 与 LocalImageLibrary 的业务类引用分别只见对应服务，LocalImageImportService 未见外部显式类名启动。未证明反射、动态命令、外部分支绝无调用。旧库发现均列 P2。
- 正式批次 `20261027-anima` 的 `reference_research.md:29,88-92` 标明两类旧制品分存与显式操作，`20261112-nightmare` 的 `01_source_and_architecture.md:14-19,43` 确定原版所有者和历史保留。旧施工图 A 第 259–272 行与 E 第 15 行聚焦外观、语言。B 第 2456、2590–2593 行保留入口和旧符号。C 第 24 行属模块清单，D 无本题写集命中。核对正式问题表及本地报告，未把旧选测、主线程、前台服务盘点或临时目录枚举重报为发现。
- 前置 `02` 的 T07、`17` 第 181 行、`20` 第 72–73、114 行、`24` 第 98、177–178、197–199、689、707–708 行与 `45` 的 D02/D23 是反证和定位。按 [46](46_synthesis_dedup_and_conflict_resolution.md) 与 [50](50_synthesis_execution_work_orders.md)，F02-04/G013/W003 仅管选测，F24-03/G187、F30-02/G226 归浏览器 W032，F26-01/G199/W028 是工坊共享包。F45-05/G359、F45-11/G365 的权威文档由 W019 合并。模型目录与会话不共用上述下载器的任务终态。遵守 [48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 10，W023/W070 归属见第 5 章。

## 2. 现状量化画像与热点分布

| 子集 | 文件与分母 | 分类与热点 | 未覆盖 |
| --- | --- | --- | --- |
| 当前工作台 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/` 下 CustomModels、ModelCatalog、ModelInstaller、ModelStorage、HarnessOps、HarnessViewModel、MainActivity、Prefs 及 ui/ImportDialog、ui/ModelsScreen 共 10 个 kt，25,451 行 | 10/10 定向追踪，前四项依次 1,948、3,355、710、254 行，区分权重、归档、导入、搬移四条写路径 | 大文件仅核上述符号。辅助工具、LoRA、视频专用安装器及第三方站点不在分母 |
| Anima 兼容 | `apps/android/src/main/java/com/kiyori/data/anima/` 的 AnimaDownloadSource、AnimaHaremManifest、AnimaModelManifest、AnimaModelRepository、AnimaModelStore、AnimaModelTransferSession 与 runtime 下同域传输服务，7/7 个 kt，1,349 行 | `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelManifest.kt:17-28,36-73` 有 1 个目录与 4 个 ZIP，含两个 r1 历史包。r1 能识别，generationSupported 只放行目录与 r2 | 不验证设备执行档，不把同名归档当成可互换版本 |
| LocalImage 兼容 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/` 的 LocalImageLibrary、LocalImageModel、LocalImageModelDefaults、LocalImageModelDownload、LocalImageModelStore、LocalImageModelTransfer 与 runtime 导入服务，7/7 个 kt，996 行 | `apps/android/src/main/assets/local_image_catalog.json:1-3` 起 36 项，其中 5 项有共 23 个远端资源。`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelDownload.kt:52-76` 另加 1 项，合为 32 个 ZIP 与 5 个分件包 | 仅核元数据，未核远端文件、许可变更或解包实耗 |
| 清单、测试 | 两份 Harem JSON 和 LocalImage 目录 3/3。四份 Nightmare 上游测试 58 个标记，十份宿主测试 59 个标记 | 仅统计指定文件，未跑测试。生产 kt 分母 24 个、27,796 行，不含测试、构建、适配器与路由旁证 | 不推断语句覆盖率、用例通过率或真实文件大小 |

测试样本可按目录复算。`libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/` 下 CustomModelsTest、ParallelFetchTest、DownloadMirrorTest、ModelStorageTest 各 46、3、5、4 项。`apps/android/src/test/java/com/kiyori/data/anima/` 下 AnimaDownloadSourceTest、AnimaHaremDirectoryTest、AnimaExtraStepsTest、AnimaModelManifestTest、AnimaModelRepositoryTest、AnimaModelStoreTest 各 3、4、4、5、12、4 项，`apps/android/src/test/java/com/kiyori/runtime/anima/AnimaModelTransferServiceTest.kt:47-130` 有 6 项。`apps/android/src/test/java/com/kiyori/data/imagegeneration/` 下 LocalImageCatalogTest、LocalImageModelTransferTest、LocalImageModelDownloadTest 各 3、6、12 项。分母含带前置条件的测试，不运行依赖实包或公网的分支。

## 3. 制度性与根因诊断

### 3.1 当前安装和重新发现

`libraries/nightmare/build.gradle.kts:9-21,55-65` 消费生成源，`tools/nightmare_mobile/ui_adaptation.py:57-61,333,542-548` 为两个连接点接代理并适配镜像与导入控件。`tools/nightmare_mobile/test_integration.py:25-28,51-65` 保护原储存和视图模型边界。下述行号均定位到可核源，生成差异待核，不把上游文本等同实包。

1. `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ModelsScreen.kt:793` → `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ImportDialog.kt:61-65,97` → `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:784-789,824-825` → `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:1662-1671,1746-1764`。空名取文件名并按占用集合编号，手填名通过格式和内置名检查后直传。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:731-773,823-849,1663-1682` 显式允许替换，单文件先检查头，ZIP 和单文件都在新集合完成前清原目录。ZIP 复制取消会删当前目录，单文件引擎或部件准备失败也不能还原旧件。现有 `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/CustomModelsTest.kt:409-431` 要求不完整首装可诊断、重装替换且不混合，未保证失败后的旧件。
2. `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:296-317,352-398` 从目录识别类型，跳过内置冲突，合入符合规则的 Local Dream。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelCatalog.kt:818-830,833-890,936` 区分自有、外部、捐赠、共享部件，直下文件查长度并允许明确自带权重或完整 GGUF，归档所需文件主要查存在。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:907-935` 单文件先转正权重再写家族标记及自带标记，重扫未命中抛错。ZIP 第 1733–1757 行可返回扫描前对象。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:1696-1708,1816-1828,4970-4974` 检查缺件后先报成功再切换。若重扫暂时无结果但单个目录仍可读，异 ID 可在 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelCatalog.kt:3309-3313` 被拒，同 ID 则直接返回。此时文件可能完好。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:220,2147-2152` 另有收件箱导入，`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:1813-1822` 在判断缺件前即删收件箱输入，仅限该分支，不能外推到选择器的源文件。
3. `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:1561-1584,1591-1625,1632-1639` 重扫后按 rowsGen 发布列表、installedIds 和可见过滤，防旧异步行覆盖。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelCatalog.kt:3300-3306` 冷启先扫再按存储 ID 查找。恢复要同时满足活动根可读、类型可识别、扫描已登记且必需文件齐备，原 ID 尚可解析才沿用原选择。既有同名外部目录的解析规则须保留，不接管宿主旧库。模型清单通过不证明运行时就绪，`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:2252-2273` 对 DiT 另查引擎。

### 3.2 下载与搬移的中断点

- `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:808,1085` → `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:315-320,1869-1880,1906-1955`。现有许可、队列、取消和最终刷新均保留。`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ModelDownloadSourceSettings.kt:26-35,47-52,61-68` 由用户显式提交，`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Prefs.kt:268-286` 仅改匹配前缀。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:74-79,121-153,204-241` 同 ID 排重，运行时与引擎可能先准备，直下按缺件估算，归档按压缩量两倍预检。该估算不能证明所有包的峰值。
- 同文件 340–381、415–441、448–458、507–528、547–580、600–637 行。默认 64 MiB 起且无非空单流断点时尝试四段。并行断点有分段上限、同步后偏移和最终合计检查，200 或已知错起点可退出并行；单流 200 从头写，206 可追加。两路均无完整内容证明时，同长异源、缺失区间与过早 EOF 须分别处理。并行取消会断活动连接并保留已同步偏移，单流在读前查标志，阻塞期间不保证立即退出。末段已落盘与正式改名间仍可中断。`libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ParallelFetchTest.kt:80-114` 和 `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/DownloadMirrorTest.kt:34-71` 分别覆盖正常续传与地址变换，未覆盖两者组合。
- `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelStorage.kt:62-107,176-204,214-249` 同名目标保留，跨卷先写 .moving 再验长度改名。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:3970-4042,9868` 先记来源和切目的根，再逐项检查空间并移动。普通取消和异常清 pending；进程中断只有已持久化来源、仍有访问权、源有可枚举项且能获得工作权才自动续。无权限清标志，需用户恢复权限后由设置重新选择搬移。目标同名留下的源文件须单独核实。分散两端时不能把未列出说成文件已丢失。

### 3.3 历史传输的独立保护

- `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:160-170` 分设模型、传输、作品与 local-image 路径。`apps/android/src/main/java/com/kiyori/data/anima/AnimaDownloadSource.kt:9-31` 和 `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt:137-159,194-233` 冻结选择来源，目录续传按真实偏移并走 DOWNLOADS。`apps/android/src/main/assets/anima/harem1mp/manifest.json:50-55`、`apps/android/src/main/assets/anima/harem-steps/manifest.json:52-57,232-238` 的 files 分别 34、36 项，各含 8 个包内项。`apps/android/src/main/java/com/kiyori/data/anima/AnimaHaremManifest.kt:22-38,70-88` 校验整份清单及总量。`apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt:165-193,202-233` 保留同清单 .download，复核旧件，错摘要仅移除对应坏 part，原子发布基础目录。第 248–299 行加独占锁续补两个配方，文件已进入正式目录时仍只按旧清单提供 8/12 步，清单原子替换后才有 6/10 步。第 347–375 行首次租约逐文件验摘要，inspect 只读清单，不代表权重重验。
- `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt:66-73,251-300,331-346` 与 `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt:61-80,137-146` 的 ZIP 为临时传输，完整校验后整目录发布，启动清理已识别事务与传输包，不能像目录那样接旧 ZIP 字节。`apps/android/src/main/java/com/kiyori/data/anima/AnimaModelTransferSession.kt:10-26`、`apps/android/src/main/java/com/kiyori/runtime/anima/AnimaModelTransferService.kt:34-67,88-97,109-132` 以会话 ID、就绪回执、首个错误及最近 startId 保护交接，10 秒前台等待在仓库 IO。失败后需显式重试。
- `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelTransfer.kt:16-40,43-73` 严核 HTTPS、区间、编码与长度，仅分件中不超过 16 MiB 的整包 200 可逐字比前缀。`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelDownload.kt:97-120,129-154,160-198` 按摘要分缓存、按剩余传输加展开量和 512 MiB 预检，重验归档或各分件。换源不能跳过摘要。`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:37-55,68-95,105-125,130-142,160-190` 另查单件 32 GiB、合计 64 GiB 和余量 128 MiB，识别合法空标记，锁下写 .kiyori-model.json、检查取消、原子移动。已存在目录不覆盖，acquire 复核字节和摘要。`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModel.kt:98-115` 保留 schema 1，柔性参数仅给 82 交输入断言。

## 4. 发现清单（Findings）

| 编号 | 等级 | 产品路径和定位 | 触发与影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F81-01 | P1 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:830-849,916-919,1673-1682,1718-1721` | 手填已存在的自有模型名，ZIP 打开失败、解包取消或 DiT 后续部件失败，可失去原可用目录。自动命名避让只覆盖空名 | 重试清空和替换旧代共用正式路径，单文件 part 无法保护旧集合 | 高 | 需兼容设计，保护旧件 |
| F81-02 | P1 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:1745-1757,1813-1822`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:1696-1708,4970-4974` | ZIP 重扫漏项但文件仍齐时，可先报成功再遇未知 ID，或同 ID 跳过登记复核。独立 inbox 路径缺件也先删输入 | 返回临时对象、删除输入和发布成功都缺少相同的登记确认 | 高 | 原目录和选择权归原所有者 |
| F81-03 | P1 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:348-381,415-416,507-528,547-551,600-602,629-636` | 断点后显式换镜像，若两端同长异内容，旧前缀或并行区段仍可复用；206 缺区间时亦可能接纳。直下定长文件可通过长度检查 | 偏移只绑定目标路径与长度，未绑定内容版本。可解析错起点虽被挡，未知起点不拒绝 | 高 | 不新增换源或代发 |
| F81-04 | P1 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:535-550,557-565,574-586,604-612` | 并行某段持续收到合法状态但读流直接正常 EOF，每轮零进展可反复请求，队列保持安装中。若底层抛 IO 异常则已有次数限制 | 正常 EOF 仅跳出内层循环，未扣重试额度；速度监视只在写入后运行 | 中 | 不扩大重试或自动降级 |
| F81-05 | P1 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelStorage.kt:79-82,98-100,187-201`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:4004-4015,4020-4041` | 首项空间不足时已切新根，源模型仍在却可能不再列出。偏好提交返回 false 仍更新缓存，重启可与当次目录不同 | 生效根先于首项预检，两个同步提交均未消费布尔值；普通失败清恢复标志 | 高 | 禁跨根覆盖或猜测合并 |
| F81-06 | P2 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:142-153,348-373,415-417` | 单流刚写满即中断或改名失败，重试若通过空间门槛会对 EOF 请求 Range，服务器回 416 后保留同一满片。直下预检仅扣正式文件，低余量也可能先挡住续传 | 缺少满片待确认分支，预检与实际可续字节采用不同状态 | 中 | 满片不能仅凭长度放行 |
| F81-07 | P2 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:27-34,184-190`、`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt:58-66,97-103` | 旧库移动成功后另一条记录损坏或缓存读失败，已安装 ID 无法发布；再次手动导入同包会生成另一 ID | 完成回执依赖全表和所有缓存重读，刷新失败落在导入异常分支 | 中 | 保留已发布目录与 schema |
| F81-08 | P2 | `apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt:35-39,57-67,80-84`、`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt:70-83` | 旧取消意图迟到时可取消后继；活动中重复启动或取消会产生更新 startId，原启动号停止请求可能失效 | 观察回调虽有 revision，通知取消无会话身份，退出只用初始 startId | 中 | 保持服务身份与及时退出 |
| F81-09 | P2 | `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt:164-179`、`apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt:270-287,292-298` | 6 步文件转正而 10 步中断，旧清单仍有效。再走 downloadSelected 时可能因已落盘的 6,242,324 字节被重复预算而拒绝 | 仓库按清单全有或全无预检，存储层按文件摘要复用。独立 installExtraSteps 不经过这一总量门槛 | 低 | 不提前开通步骤 |
| F81-10 | P2 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:27-28,58-60,145-155,188-190`、`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt:34-43` | 进程在手动导入暂存期死亡，下一次新 UUID 无法命中旧 .import，列表也跳过，可持续占空间 | 正常 finally 与固定 ID 重试保护均在，缺少重启后随机事务的归属核对 | 中 | 无主文件保留，不按时间清库 |

## 5. 分阶段打磨与重构方案

先按第 50 篇整路径核 W，再查 51–80 第 5 章的候选文件名。W023 独占 `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt`。W070 独占 `tools/nightmare_mobile/integration.py`、`tools/nightmare_mobile/ui_adaptation.py`、`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt` 与架构合同。仅交“原入口、原命名空间、两下载点仍走代理、原存储和执行器无生成差异”的断言。下列自有文件未命中第二写手，按单独占，均为拟议，无产品改动。82 仅消费确认过的模型 ID 与缺件状态，`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt` 和其测试留给 82。

### 阶段一 · 先固定现行交付的失败边界

**81-A，Nightmare 导入测试负责人，F81-01、02 → V81-01、02。** 只拟增 `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ModelDeliveryReceiptTest.kt`。在隔离测试根记录原件内容、扫描对象、必需件、已选 ID 与终态顺序。现有导入逻辑内的问题交原维护方对照下列判据，须等有独立审查的兼容修订后才能判通过，禁止以生成改写绕过来源锁。

- 同名替换须在原持有人下准备隔离候选，避免扫描中被识别。完整读取、格式与必需件检查、取消仲裁之后才可替换。保留可回读上一代直到确认，异常时仅清本次候选，切换中断以可靠事务证据决定恢复，证据不全则停写保留两代。首装缺件仍允许诊断；替换失败不可混入原目录。
- 验收接口按 `confirm(id, root, scanRevision) → RegisteredComplete / Incomplete / Unconfirmed` 理解。按活动根和本次扫描命中同一实体，再查缺件。ZIP 与 DiT 均需登记证据，未知时不自动选择、不发成功、不删 inbox 源。仅重读同一根纠正确认，不复制新包。选择失败单独报告。若正常同名替换、合法空标记或缺件诊断退化，拒收候选，保留基准和原件。

**81-B，Nightmare 下载测试负责人，F81-03、04、06 → V81-03、04、06。** 只拟增 `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ModelTransferBoundaryTest.kt`。以本地伪响应和可计数流观察现行接口，不触碰外部站点。原维护方确认标准为分片绑定固定内容身份及总长，无独立摘要时至少同源同强验证标识，跨镜像仅在固定全量摘要可核时允许合并。无身份旧片保持未确认，显式重新获取与原件分离。206 验起止、总长、实际长度，缺证据拒接。每轮比较读前后位置，零字节 EOF 消耗原有限预算，耗尽结束且不能绕回新源。满片先验同一身份与完成证据，可信才重试本地提交，未知明确失败。预检按可证实复用字节和阶段峰值计算，稀疏 mt 不能按文件长度抵扣。若可信断点误拒或额外联网，停止合入，撤测试接线并保留失败样本。

**81-C，Nightmare 搬移测试负责人，F81-05 → V81-05。** 只拟增 `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ModelMoveReceiptTest.kt`。交原维护方的顺序为先核目标可写、首项及后续空间预算，再确认来源标志和目标根持久化。提交失败即停止实际搬移，不凭进程内偏好判断持久成功。首项未动保留旧根；已搬部分遵守原“已搬使用、余项显式续移”语义，先重扫核对两侧，不盲目倒搬。只有持久标志、访问权、来源和排他条件都成立才允许沿原流程续移。目标重名仍保留源。遇重启根不一致即拒收候选，不清现场。

A/B/C 的生产定位在第 4 章，均为只读交接项。上游、来源锁、生成目录、原执行器与存储不在写集；本轮可实施的是自有验证和独立报告差异。基线失败保持可见，不能通过放宽既有断言结案。

### 阶段二 · 分清旧库的提交与回读

**81-D，LocalImage 存储负责人，F81-10，支撑 F81-07 → V81-10、07。** 独占 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt`、拟增 `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageImportRecoveryTest.kt`。在已有 importWithId 锁内用本次事务身份和现有随机 ID 关联未发布暂存，提供 `recoverImports()` 与已有 read(id) 给唯一库调用。仅对证据完整、同根、无符号链接、无正式目录、取得对应独占锁且内容属于该次事务的可再生副本允许回收；无可靠归属或源不可恢复只记录待核，不自动清。固定目录、历史无证据项与缓存按原逻辑隔离。回滚停新回收入口，保存暂存与记录，不以升级为由删目录。

**81-E，LocalImageLibrary 负责人，F81-07，承接 F81-08、10 的库端接口 → V81-07、08、10。** 独占 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt` 和拟增 `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageLibraryReceiptTest.kt`。依赖 D。启动在同一串行所有者下先核旧事务再刷新；持有本次 revision，先接收移动后的稳定 ID，核同 ID 清单与本代记录，按 `Committed / CommittedRefreshFailed / Unconfirmed` 发布。列表、缓存、清理错误独立记录，不能抹掉已证 ID，也不能将无法确认的对象选中。重读只刷新，无自动再传。导入与下载共用身份，提供 `cancelIfCurrent(revision)`，不改变持久模型格式。遇旧回调覆盖则停并发交付、撤 E 及下游 F，保留已提交目录。

### 阶段三 · 取消、空间与跨代回归

**81-F，旧传输服务负责人，F81-08 → V81-08。** 依赖 E。独占 `apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt` 和拟增 `apps/android/src/test/java/com/kiyori/runtime/imagegeneration/LocalImageTransferLifecycleTest.kt`。取消通知按本次会话分离 PendingIntent 身份，不能只换 extras；每次 start 先记最近 startId，再按库令牌接收取消。旧通知无有效身份时不能取消新代，终态仅在当前租约、无后继且 stopSelfResult 接受时撤相应前台资源。超时及时停服，锁按自身释放。拒绝延误系统退出或取消串代的候选。

**81-G，Anima 存储与仓库负责人，F81-09 → V81-09。** 独占 `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt`、`apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt` 和拟增 `apps/android/src/test/java/com/kiyori/data/anima/AnimaExtraResumeTest.kt`。新装保留基础与完整补充量预检。已有基础仅在相同目录和清单身份下按 `sum(missingVerifiedAdditions) + 512 MiB` 估算，或由现有独占锁内的逐项检查最终裁决。未经摘要验证或路径异常不抵扣，校验有取消点；最后仍由原清单原子替换确认。若基础可用性、预留量或租约回归，撤估算调整，已落盘文件按旧清单继续识别。

**联合验收 V81-11。** 81-A 收集两侧断言，W023/W070 仅复核已有入口与生成约束，无新增共享写集。生产接收顺序为 D → E → F，G 独立，A/B/C 单独评审。回滚先停止新任务、排空传输和引用，再逆序撤消费者及写入变化。已有正式模型、恢复标志、待确认数据和用户源按原持有人留存，禁止整根回退。

## 6. 兼容性、风险与红线核对表

| 条款 | 保留项 | 拒收条件 |
| --- | --- | --- |
| R48-01、04、05 | 自有 0.1.0/1、库 0.1.0、com.kiyori、原 Gradle namespace、历史路由、AIDL/JNI、组件和协议。Nightmare 保持 com.abrah.nightmare、MainActivity、HarnessViewModel、存储、执行器和 Foxlet | 改写上游、来源锁、生成树，复制状态或把旧引擎接回。reader 不依赖 app，webtoapp:shell 独立，工坊上游只读，terminal 只查父仓 |
| R48-02、03 | 用户选源、原代理、原许可、单一任务归属；提交结果、选中和可运行分别确认 | 取消后静默改源、重传、改模型，日志保留地址细节或从缺件伪造成功 |
| R48-06、07 | 原模型清单和 ID、偏好、作品与工作流、ObjectBox 版本及 UID 备份、离线输入、历史恢复记录 | 扫描接管旧 Operit、按年龄清理、跨根覆盖、删除未知副本。忽略的本机输入缺失只记前置条件 |
| R48-08 至 10 | 双语 README、上游许可和历史证据原样保留，测试与构建授权分别核验 | 修改旧结果、自建第二套生成器或跨单改共享源。版本不变，按提交与摘要区分 |

## 7. 防退化制度与自动化守卫设计

1. 按模型 ID 与事务代际记录合成事件序列。断言 `旧集合可读 → 候选校验完成 → 目录提交 → 同根重扫命中 → 缺件为空 → 发布一次`。首装缺件只允许诊断，重装失败旧摘要不变，选择和引擎可用性另验。用目录列举失败但已知路径可读的替身区分未确认与缺失，禁止只断言文件存在。
2. 每次读取记录请求区间、实际增量、持久偏移、剩余预算和活动连接数，均使用合成编号。已同步偏移不得大于真实进度；首次成功与重试成功输出字节相等。无进展重复请求、错代合并、取消后旧任务仍发布或残留活动连接均失败。并行与单流分开检查，受控时钟和栅栏代替固定睡眠。
3. 在锁、清单写、目录移动、发布、回读、停止前后逐点注入失败。以新实例重新打开同一测试根验证，另比较新旧两根和其他模型的摘要。迁移重名不覆盖、旧标志不能被新任务清除。`apps/android/src/test/java/com/kiyori/data/anima/AnimaModelRepositoryTest.kt:139-194`、`apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageModelDownloadTest.kt:94-143` 已覆盖部分缓存与固定 ID 重启，不能替代随机事务、提交后刷新或换源反例。
4. 构建源映射依 `tools/nightmare_mobile/integration.py:309-315,397` 与原 Gradle 任务，W003 接收期望选测列表。报告须含匹配的测试名、执行数、合成期望与实际差异，零命中、前置缺失或跳过保持待验。既有用例不得为迁就失败改写。

## 8. 后续实测与 `verification_pending` 清单

以下命令均未执行。共同前提为另获验证授权、产品仓根、满足工具链合同与本机固定输入，Gradle 缓存齐备。V81-01 至 10 为拟建测试，当前不存在。使用独立临时根、合成小文件、伪连接与可替换文件系统，不接公网、不读用户模型、不调用推理。原版受保护路径只作黑盒对照，若无法注入须保留待验。

| 编号 | 状态 | 关联与前提 | 建议命令 | 合成样本与通过、失败标准 |
| --- | --- | --- | --- | --- |
| V81-01 | verification_pending | F81-01，81-A，已有可用目录 | `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelDeliveryReceiptTest.replacement"` | 同名 ZIP 读错、DiT 准备失败、复制中取消原件均不变；正常替换新件齐全且无旧残留才通过，混代或损失失败 |
| V81-02 | verification_pending | F81-02，81-A，可控目录枚举 | `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelDeliveryReceiptTest.registration"` | 同 ID、异 ID、缺件 inbox、单次枚举空。未登记无成功且源仍在，再扫成功仅确认一次通过；先删或先报成功失败 |
| V81-03 | verification_pending | F81-03，81-B，两组合成镜像 | `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelTransferBoundaryTest.switchSource"` | 单流与四段各测同长异内容、206 缺区间及总量错。拒绝混入，固定内容可证且区间匹配才续传通过；错拼发布失败 |
| V81-04 | verification_pending | F81-04，81-B，可计数流 | `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelTransferBoundaryTest.emptyRange"` | 一段连续空 EOF、一次短读后恢复、取消读等待。有限退出、保留已同步段、成功样本字节一致通过；无限开连接或泄漏失败 |
| V81-05 | verification_pending | F81-05，81-C，双测试根与偏好写故障 | `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelMoveReceiptTest.restart"` | 首项少 1 字节、两次提交各失败、半途停机与权限撤回。未动保原根，已动可对账，重名不覆盖通过；静默空库或误续失败 |
| V81-06 | verification_pending | F81-06，81-B，改名失败与空间边界 | `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelTransferBoundaryTest.fullPart"` | 满片重开、模拟 416、可信前缀余量正好或少 1 字节。不得反复请求 EOF，证据不足不发布，正确预算才通过；盲改名失败 |
| V81-07 | verification_pending | F81-07，81-D/E，移动后阻断扫描 | `.\gradlew.bat :app:testDebugUnitTest --offline --tests "com.kiyori.data.imagegeneration.LocalImageLibraryReceiptTest.afterMove"` | 另一个清单坏、缓存不可读、本条回读失败。区分已提交刷新错和未确认，恢复同 ID 不再复制通过；丢 ID 或虚报失败 |
| V81-08 | verification_pending | F81-08，81-E/F，Robolectric 服务 | `.\gradlew.bat :app:testDebugUnitTest --offline --tests "com.kiyori.runtime.imagegeneration.LocalImageTransferLifecycleTest.cancelLease" --tests "com.kiyori.runtime.anima.AnimaModelTransferServiceTest"` | 旧取消晚于新启动、重复 start、旧完成与超时。只取消本代、正确停止、锁释放通过；误停、误留或残留锁失败 |
| V81-09 | verification_pending | F81-09，81-G，注入空间和合成摘要 | `.\gradlew.bat :app:testDebugUnitTest --offline --tests "com.kiyori.data.anima.AnimaExtraResumeTest.space" --tests "com.kiyori.data.anima.AnimaExtraStepsTest.cancelDigestFailureAndForgedDtoPreserveOriginalManifest"` | 6 步已验证，余量 512 MiB 加 10,403,860 字节及少 1 字节。前者仅补第二件，后者拒绝；换清单前始终仅可用 8/12 步才通过。错件抵扣或提前生效失败 |
| V81-10 | verification_pending | F81-10，81-D/E，模拟新实例 | `.\gradlew.bat :app:testDebugUnitTest --offline --tests "com.kiyori.data.imagegeneration.LocalImageImportRecoveryTest.randomId"` | 未完成 UUID、其他活跃锁、未知文件、已发布目录并置。仅可证明的无租副本进入回收，其他保留且有未决记录通过；误删或漏报失败 |
| V81-11 | verification_pending | 81-A 汇总，W023/W070 交叉，原生输入与既有用例可用 | `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.CustomModelsTest" --tests "com.abrah.nightmare.ModelStorageTest" --tests "com.abrah.nightmare.DownloadMirrorTest"` | 对照原重装、空标记、缺件、目标已存在、镜像设置。原用例命中且通过，并独立核生成入口和存储差异才通过；改写上游、旧库被接管或零命中失败。真机进程死亡、存储卷与系统回调另待授权验收 |

### 可核验源码摘录

#### F81-01 · CustomModels.import

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:1677-1681`

```kotlin
        dir.deleteRecursively()
        dir.mkdirs()

        try {
            open().use { raw ->
```

正式目录先清后开流，开流失败时旧内容无法从本分支还原。只核用户明确指定的同名目录。

#### F81-01 · CustomModels.importDit

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:834-837`

```kotlin
        val dir = File(ModelCatalog.root(context), name)
        // ⚠ A retry after a failure starts clean, exactly as [import] does.
        dir.deleteRecursively()
        dir.mkdirs()
```

虽先读检查点头，旧目录仍在引擎、部件与权重就绪前清空。要验证合法头之后的失败。

#### F81-02 · CustomModels.import

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:1745-1749`

```kotlin
        scan(context)
        // ⚠ Re-read from the scan so the returned spec is the one the catalogue
        // now holds, rather than an equal-looking copy.
        val installed = registered.firstOrNull { it.id == name } ?: spec
        val missing = installed.missing(context)
```

扫描未命中时仍能使用本地对象查缺件。应以相同根、同次登记作为确认条件。

#### F81-02 · HarnessViewModel.importModel

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:1700-1704`

```kotlin
                    if (missing.isEmpty()) {
                        // ⚠⚠ The shade, not just the screen — see [DownloadNotice.live].
                        downloadSucceeded(spec.label)
                        selectModel(spec)
                    } else {
```

缺件为空就先触发成功，再选择模型。需要单独检查后续查表失败。

#### F81-02 · CustomModels.importInbox

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:1813-1817`

```kotlin
                    import(context, name, { file.inputStream() }, onProgress)
                }
                file.delete()
                val missing = spec.missing(context)
                if (missing.isEmpty()) {
```

仅收件箱分支主动删除输入，删除发生在判断是否完整之前。选择器不使用此删除语句。

#### F81-03 · ModelInstaller.fetchParallel

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:511-516`

```kotlin
        val resumed = runCatching {
            side.readText().trim().split(' ').map { it.toLong() }
        }.getOrNull()?.takeIf { d ->
            mt.isFile && mt.length() == bytes && d.size == PARALLEL &&
                d.indices.all { d[it] in 0..(ends[it] - starts[it]) }
        }
```

恢复条件核对四段长度范围，不含来源或内容版本。需对照切换镜像前后的同长异内容。

#### F81-03 · ModelInstaller.fetchOnce

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:374-378`

```kotlin
            val append = from > 0 && code == HttpURLConnection.HTTP_PARTIAL
            // ⚠⚠ A 206 from the WRONG offset (a mirror that rounds ranges, or ignores the start) appended at ours
            // gives the right length of the wrong bytes, and the size is the only integrity check there is.
            if (append && rangeStart(conn).let { it >= 0 && it != from }) {
                part.delete()
```

单流只拦截已解析且不符的起点。第 440–441 行无法解析时返回负值，应与已确认区间区分。

#### F81-04 · fetchParallel.range

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:558-562`

```kotlin
                                val left = ends[i] - starts[i] - done.get(i)
                                if (left <= 0) break
                                val n = input.read(buf, 0, minOf(buf.size.toLong(), left).toInt())
                                if (n < 0) break
                                raf.write(buf, 0, n)
```

早到的 EOF 只退出读取循环，零字节响应未增加本段进度。

#### F81-04 · RANGE_TRIES

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:577-581`

```kotlin
                } catch (e: RangesRefused) {
                    throw e
                } catch (e: IOException) {
                    if (stop.get() || ++tries >= RANGE_TRIES) throw e
                    Log.w(TAG, "range $i of ${dest.name}: ${e.message}; retry $tries")
```

只有进入 IOException 分支才递增失败次数。正常 EOF 的覆盖必须独立计数。

#### F81-05 · HarnessViewModel.startMove

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:4004-4008`

```kotlin
                ModelStorage.setPendingMove(ctx, from)
                ModelStorage.setPlace(ctx, plan.to)
                modelsPlace = plan.to
                val kept = withContext(Dispatchers.IO) {
                    ModelStorage.move(
```

先改活动根再进入搬移。测试第一项空间不足时，要从新实例核对原模型能否被列出。

#### F81-05 · ModelStorage.setPlace

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelStorage.kt:98-101`

```kotlin
    fun setPlace(context: Context, value: Place) {
        context.getSharedPreferences(FILE, Context.MODE_PRIVATE).edit().putString(KEY, value.name).commit()
        cached = value
    }
```

同步提交的布尔结果没有阻止进程内缓存变化。重启验证须区分内存与持久偏好。

#### F81-06 · ModelInstaller.fetchOnce

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:355-359`

```kotlin
        var from = if (part.exists()) part.length() else 0L
        // A partial LONGER than the target is not a partial; it is junk.
        if (from > bytes) {
            part.delete()
            from = 0L
```

只有超长片段归零，正好写满的 part 仍带着末端偏移。不能把长度等于总量当作已确认。

#### F81-06 · ModelInstaller.fetchOnce 的 Range

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:369-373`

```kotlin
            if (from > 0) setRequestProperty("Range", "bytes=$from-")
        }
        try {
            val code = conn.responseCode
            if (code !in 200..299) throw IOException("HTTP $code for $url")
```

正偏移一律发区间请求，416 走错误分支。应证明满片重试能退出该循环且不会误发布。

#### F81-07 · LocalImageModelStore.importStaged

`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:184-187`

```kotlin
            File(staging, ".kiyori-model.json").writeText(model.json().put("hashes", hashes).toString(), Charsets.UTF_8)
            checkCancelled(cancelled)
            Files.move(staging.toPath(), directory(id).toPath(), StandardCopyOption.ATOMIC_MOVE)
            return model
```

清单写好后最后查取消，目录移动成功即返回模型。后续列表错误不能逆推移动失败。

#### F81-07 · LocalImageLibrary.import

`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt:64-66`

```kotlin
                mutableState.value = LocalImageLibraryState(store(app).list(), message = "已导入 ${model.name}", installedModelId = model.id,
                    pendingDownloadBytes = downloader().pendingBytes(), pendingDownloads = pendingDownloads())
            } catch (failure: Exception) { fail(failure); mutableState.value = mutableState.value.copy(busy = false) }
```

列表与待下载统计全部算完才能发布 ID。应区分提交结果和读取其他记录的失败。

#### F81-08 · LocalImageImportService.onStartCommand

`apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt:35-39`

```kotlin
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == "cancel") { LocalImageLibrary.get(this).cancel(); if (!ownsTransfer) stopSelf(); return START_NOT_STICKY }
        val library = LocalImageLibrary.get(this)
        if (ownsTransfer && library.state.value.busy) return START_NOT_STICKY
        val revision = ++transferRevision
```

取消直接命中库当前任务，忙时重复启动也在递增 revision 前返回。旧取消应无法改变新会话。

#### F81-08 · LocalImageImportService.transferRevision

`apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt:65-67`

```kotlin
                finally {
                    // 已完成传输的旧回调不能停止随后用户显式发起的新传输。
                    if (revision == transferRevision) { ownsTransfer = false; releaseWakeLock(); stopForeground(STOP_FOREGROUND_REMOVE); stopSelf(startId) }
```

观察回调能按修订过滤，停止请求仍用该次启动号。额外取消启动须验证实际停止。

#### F81-09 · AnimaModelRepository.downloadDirectory

`apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt:164-168`

```kotlin
        val pending = if (installed == null) store.pendingBytes(catalog.id) else 0L
        val baseBytes = if (installed == null) manifest.totalBytes - pending else 0L
        val extraBytes = if (installed?.manifest?.supportedSteps?.containsAll(complete.supportedSteps) == true) 0L else AnimaHaremManifest.EXTRA_BYTES
        if (installed != null && extraBytes == 0L) return@operate
        require(transferRoot.usableSpace >= baseBytes + extraBytes + 512L * 1024 * 1024) { "ANIMA_INSTALL_SPACE_REQUIRED" }
```

基础清单尚未升级时两份补件均计入要求，无法反映其中一件已通过校验的情形。

#### F81-09 · AnimaModelStore.installExtraSteps

`apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt:270-275`

```kotlin
                        if (target.exists()) {
                            require(target.isFile && target.length() == record.bytes && hash(target, cancelled) == record.sha256) {
                                "ANIMA_INSTALLED_FILE_CHANGED"
                            }
                        } else {
                            require(root.usableSpace >= record.bytes + 512L * 1024 * 1024) { "ANIMA_INSTALL_SPACE_REQUIRED" }
```

已存在补件经摘要验证即可复用，只有缺件走空间检查。仍要等待第 296–298 行的清单替换。

#### F81-10 · LocalImageModelStore.importZip

`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:58-60`

```kotlin
    fun importZip(input: InputStream, name: String, format: LocalImageFormat, targetSoc: String,
        cancelled: () -> Boolean = { false }, progress: (Long, String) -> Unit = { _, _ -> }): LocalImageModel =
        importZipWithId(input, name, format, targetSoc, "localdream-${UUID.randomUUID()}", cancelled, progress)
```

手动导入每次生成新 ID，进程死亡后再次调用不会自然指回旧暂存。

#### F81-10 · LocalImageModelStore.importStaged

`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:147-151`

```kotlin
        val staging = File(root, ".import-$id")
        // 固定目录模型可在进程死亡后重试；仅在持有同一模型锁时回收本 owner 的平铺导入副本。
        if (staging.exists()) {
            require(staging.canonicalFile.parentFile == root.canonicalFile && !Files.isSymbolicLink(staging.toPath()) &&
                staging.isDirectory && staging.listFiles()?.all { part -> part.isFile && !Files.isSymbolicLink(part.toPath()) &&
```

同 ID 暂存有明确的路径和内容限制。随机旧事务也须核实所有权，不能扩大为通配清理。
