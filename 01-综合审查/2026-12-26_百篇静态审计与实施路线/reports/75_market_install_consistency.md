---
id: "75"
wave: 13
title: "扩展市场下载、安装标识与本地状态"
category: "扩展生态和工作台协作"
scope: ["apps/android/src/main/java/com/kiyori/feature/extensions/market/", "apps/android/src/main/java/com/kiyori/feature/extensions/screens/", "apps/android/src/main/java/com/kiyori/data/skill/", "apps/android/src/main/java/com/kiyori/data/mcp/", "apps/android/src/main/java/com/kiyori/platform/util/", "apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/", "apps/android/src/main/java/com/kiyori/runtime/tools/skill/", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/", "apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/packages/market/", "apps/android/src/test/java/com/kiyori/feature/extensions/market/", "docs/doc-src/contracts/extensions_workspace.md", "docs/doc-src/contracts/github_account.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 1
verification_pending_items: 8
---

# 75 扩展市场下载、安装标识与本地状态

[范围](#1-审计目标范围前置基线与扫描方法) · [分品类核对](#2-现状量化画像与热点分布) · [发现](#4-发现清单findings) · [实施](#5-分阶段打磨与重构方案) · [源码](#可核验源码摘录)

**优先防止用户选中的版本、实际替换的内容和市场显示的版本分离。** 例如同一 Skill 在同一分支上发布了第二版，客户端可以从本地池取出第一版 ZIP，再把第二版的标记与这份旧内容一并发布。标记文件即使完整且原子替换，也证明不了目标内容已更新。

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 与页首 HEAD 一致，产品工作区干净，报告库本地交接目录未跟踪。只读 `git ls-files`、`rg -n`、PowerShell UTF-8 文本。核对 `CONTEXT.md` 的唯一所有权、失败可见、代际和兼容号约束，`docs/doc-src/contracts/extensions_workspace.md:143-144,211-212,291-303,425-427` 与 `docs/doc-src/contracts/github_account.md:3-12`。本篇只跟踪从条目进入安装，到本机可验证结果再到两处展示。未访问真实市场、账号、缓存或设备，未运行项目。

- 以产品根 `git ls-files "apps/android/src/main/java/com/kiyori/feature/extensions/market/*.kt" "apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/*.kt" "apps/android/src/test/java/com/kiyori/feature/extensions/market/*.kt"` 为分母。逐个检查五个安装文件与四个 UnifiedMarket VM；对其余文件按 `installEntry`、`resolveMarketLocalInstallStates`、`MarketInstallStateStore`、`artifactCatalogRevision`、`withSelectedVersion`、`trackDownload` 追到实际调用、契约和单测。跨目录查 `getOrDownloadZip`、`installOrUpdate`、`mergeConfigFromJson`，跟至成功、拒绝、取消、已发布后失败。未逐行覆盖无关发布、评论、视觉实现。
- 资料库 `03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:3107-3117` 与 `work/20261226-blueprint-d-ui-gaps/blueprint.md:40` 的 X02-01 是管理页发布按钮。`work/20261226-blueprint-e-perf-apk/blueprint.md:45` 的 6 处 getOrThrow 在 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt:215,243,264,302,338,358` 可定位，已有错误处理，未据数量判缺陷。A–C 未命中核心安装文件。
- [15](15_compose_lifecycle_flow_collection.md) F15-04 / [46](46_synthesis_dedup_and_conflict_resolution.md) G116 管非活动页观察，本文检验前台读到的内容。[24](24_disk_cache_temp_files_and_storage_quota.md) 91、288–290、404 行已盘点池与落盘点，F24-03/G187/W032 管浏览器分片；[25](25_okhttp_pooling_and_proxy_consistency.md) F25-05/G196/W012 管网络响应交接。本文只追市场 ZIP 一致性和已校验临时文件的所有权。
- [12](12_error_empty_loading_and_permission_ux.md) F12-01/G089/W039 和 F12-05/G093 管导入反馈与首读；[34](34_null_safety_exceptions_and_date_locale_audit.md) 2426–2451 行仅提供调用分布。[72](72_toolpkg_registry_reload.md) F72-01、04、05 管注册冲突、删除与快照。本文只给安装操作向这些边界提交的条件及回执，不重判注册或[74](74_mcp_session_state.md) F74-01、06 的部署、运行状态与删除。写集服从 [48](48_synthesis_redlines_and_compatibility_audit.md) 与 [50](50_synthesis_execution_work_orders.md)。

## 2. 现状量化画像与热点分布

| 扫描集合 | 分母和重点 | 观察 |
| --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/` | 16 个 Kotlin 文件，核心 5 个共 788 行 | Controller 245、ArtifactLocalInstallSupport 287、Marker 173、StateStore 61、DownloadFiles 22。4 个 type 值，MCP 再分配置或仓库 |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/` | 5 个文件，4 个 UnifiedMarket VM 共 1074 行 | Browse 483、Detail 212、Author 104、Manage 275。前两处持有安装入口和本地 map，后两处开详情。RepoMarketPublishViewModel 排除 |
| `apps/android/src/test/java/com/kiyori/feature/extensions/market/` | 13 个文件共 39 处 @Test，重点核 5 文件的 15 处 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/ArtifactMarketCompatibilityTest.kt:16-94` 5、`apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketBrowseLoadingTest.kt:32-139` 4、`apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketDownloadFilesTest.kt:13-42` 3、`apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketInstallMarkerTest.kt:13-28` 2、`apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketInstallStateStoreTest.kt:7-16` 1。只计注解，未测覆盖率 |

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt:315-343,375-404,571-590,791-801,1223-1243` 将版本数组、latestVersion 和资产列表分别解码，排名页透传原条目，详情分片按 ID 读取。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketAuthorViewModel.kt:62-82` 与 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketManageViewModel.kt:140-143,172-191` 成功后把完整条目交给导航。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:399-428,469-476` 及 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketDetailEntryScreen.kt:113-142,246-267` 分别绑定两个 VM。详情同一 entryId 复用 VM。

| 品类 | 用户选中后实际消费 | 本机事实和市场记录的差距 |
| --- | --- | --- |
| Skill | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:55-79` 按 source.url 导入，按 entryId 找根，多根拒绝 | `apps/android/src/main/java/com/kiyori/runtime/tools/skill/SkillImportFiles.kt:42-65` 重验目标、在暂存目录写标记、移动失败恢复。可保证同一次移动，仍需验证 ZIP 对应本次选择 |
| MCP 配置 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:81-123,155-176,239-245` 从所选 installConfig 取服务器集合，合并、记资料、逐根写标、刷新 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:557-569,587-589,627-669` 持配置和资料。文件逐一原子替换，服务器集合可能只完成一部分 |
| MCP 仓库 | `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:311-315,344-384,410-433` 由仓库默认分支取 ZIP，文件锁内发布，区分已发布错误 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:125-151` 收到 Success 再在 pluginPath 写标记。已发布文件与标记之间有独立失败窗口 |
| script | `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:181-207` 非 toolpkg 临时文件交普通脚本入口 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2629-2646` 核旧哈希、内置和多重匹配。旧内容未变不能证明它属于本项目 |
| package | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketDownloadFiles.kt:8-21` 仅允许 toolpkg、js、ts、hjson；实际分流取扩展名 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2740-2779,2828-2866` 校验包 ID、新散列、激活后路径与内容，异常恢复。没有与脚本对等的下载前旧值条件 |

账号是另一条边界。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketManageViewModel.kt:72-117,121-134,145-167` 监听登录与用户，切换时清理并增代，读取和撤回前后验证。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:682-715` 通知随账号重置。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt:766-781,1134-1142` 统计 GET 不带市场会话，认证另取当前凭据。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt:101-115,141-166` 发评论要登录，安装入口未按用户分库。换账号不能消除设备已有安装，也不应把旧账号私有列表投给新用户；没有据公开安装跨账号可见新增一条缺陷。

## 3. 制度性与根因诊断

### 版本选择与下载对象

1. **F75-01**。`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketBrowseEntryMappers.kt:42-47,66-77` 与详情都查宿主范围和 API。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/packages/market/ArtifactMarketModels.kt:516-555` 从 latestVersion 取两项。历史版本点击在 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketDetailEntryScreen.kt:517-524,818-823` 同步改变 latestVersion 与 versions 首项，故正常切换制品可对齐。但原始列表可直接安装。若 latestVersion 为 B、数组首项为 A，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt:713-745,759-762` 以 A 作为 default，按版本关联资产；A 的 API 通过但 min/max 不符时，`apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:148-154` 只复查 API，仍可下载 A。随后用原 entry 写 B。散列只会证明文件属于 A。远端此类排序的实际频率未知。
2. **F75-02**。`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:566` 初始化池，`apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt:106-141` 解析显式 ref 或默认分支，键不含市场版本。`apps/android/src/main/java/com/kiyori/platform/util/SkillRepoZipPoolManager.kt:55-64,77-85` 未淘汰的非空 ZIP 可直接返回。相同 ref 上游变化时，更新可能连下载回调都不进。另一端，MCP 仓库取默认分支，详情历史选择仅改版本字段和顺序，未改 source 或 assets。两个仓库类调用 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:212-221` 都只取第一项资产统计，切换版本可能记到另一条资产。显式固定 ref、确实未变的来源、单资产以及按历史 installConfig 导入的纯配置是反例。不能因统计成功认定获取了归档，也不能要求没有内容摘要的仓库协议提供逐字节证明。

### 替换与来源投影

3. **F75-03**。`apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:96-139,154-203` 能分出同项目变体、同名冲突、内置冲突，随后把 NAME_CONFLICT 和未安装放在同一准入分支。若同名外部脚本实际来自别处，且点击至提交间未变化，旧 SHA 条件仍成立。另一交错是两个不同 entryId 指向同一 runtimePackageId，`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallStateStore.kt:33-40` 的防重不能互斥，ToolPkg 接口只接收新 ID 和 SHA。先完成者的内容可能被后完成者替换，先完成者迟到的标记也可能覆盖后者。未证明所有同名都应禁止更新，需保留同源变体、同摘要幂等与既有明确授权路径。独立于注册候选内部的重名判定。
4. **F75-04**。`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt:61-77,121-168` 从仍存在的 Skill 目录、MCP 资料路径及配置键、可发布包来源读根，单个损坏记录隔离。读者再按 entryId 取最后一个，MCP 两个服务中一个丢失或两者版本混杂时，剩下的当前版即可造成“已安装”。Skill 多根的写端会拒绝，读端却可能先让按钮失效。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1438-1456,2562-2570` 用包名定位独立市场资料；如果同名文件经本地替换且标记仍在，读取不比内容散列。反过来，同内容的手动安装即使没有标记也可能在执行阶段命中 EXACT_INSTALLED。不能按名字自动认领来源，更不能为矫正 UI 重写旧标记。

### 提交以后和取消边界

5. **F75-05**。`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:187-199` 对已安装但缺配置的脚本，先记来源、通知目录，再抛出已安装提示，这是已有保护。若标记失败或发布后切回协程时被取消，通知及原提示都可能丢失。MCP 配置合并成功后第 N 个标记失败也会跳过刷新。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt:149-166` 特判脚本已安装异常，但其余错误套用安装失败，finally 的重读错误还可能覆盖原错误。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:277-280,661-666` 消费目录修订，不能凭 finally 中的市场重读替代通知。仅重读失败已有独立文案，沿用 `apps/android/src/main/res/values/strings.xml:6533,6537` 的分层语义。
6. **F75-06**。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt:113-115,128,253-288,372-396,434-438` 保护排序代际，但 StateFlow 等值写入可保留原对象，重新构造的等值非空列表与存储值引用不同，`===` 使局部变化不能发布。详情完成后列表仅看到进度移除，已加载的 loadEntriesIfNeeded 又直接返回。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt:83-95,156-178` 切换版本和安装结束都能启动单条重读，后完成者无条件写 map。若 A 已安装，A 的迟到结果可在选中 B 后仍表示已安装。`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketBrowseEntryMappers.kt:81-87` 还把尚未读到的 null 当可获取。已有 `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketBrowseLoadingTest.kt:32-54` 切换排序时条目 ID 变化，不能覆盖相同内容或同 ID 换版本。
7. **F75-07**。`apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:215-272` 通过 DOWNLOADS 路由，检查 HTTP、分块取消、散列，流和连接有释放。`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketDownloadFiles.kt:13-21` 在回调抛异常或空文件时删除并保留原异常。若校验已完成，IO 返回到原调度器前调用方被取消，withContext 可以丢弃 File 返回值，此时内层已成功退出、外层尚未进入 try。成功交接后还有 delete 返回 false 未检查。仅据此判缓存清理风险，不推定阻塞读取必然可立即取消，不推算残留量。

## 4. 发现清单（Findings）

| 编号 | 等级 | 证据与符号 | 触发及影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F75-01 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt:713-720,759-762` artifactProjectFromEntry、`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:36-46,182-197` installArtifactEntry | 元数据顺序不一致时可能验 B、装 A、记 B，A 的宿主范围漏检 | UI、默认版本和标记没有共用同一选择 | 中 | R48-01、05，保持双代与 API |
| F75-02 | P1 | `apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt:112-122` importSkillFromGitHubRepoDetailed、`apps/android/src/main/java/com/kiyori/platform/util/SkillRepoZipPoolManager.kt:77-85` getOrDownloadZip、`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:212-221` trackEntryAssetDownload | 同 ref 更新可给旧包记新版，历史仓库切换可能错记来源或下载统计 | 缓存键、仓库目标和统计未绑定选中版本 | 中 | R48-02、07，不清旧池、不重发 |
| F75-03 | P1 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:172-203` installArtifactProjectVersion、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2740-2744,2805-2816,2828-2849` installOrUpdateToolPkgArtifact | 同名异源或并发时可替换不属于本次更新的本地内容 | 冲突分类放行，ToolPkg 缺旧内容条件 | 高 | R48-02、05，保留旧声明身份 |
| F75-04 | P1 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt:61-77,121-151` resolveMarketLocalInstallStates、`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:64-75,109-115` | 多根残缺、重复或内容改变时仍能宣称已安装并关闭操作 | 压平来源，未校对目标集合和内容 | 中 | R48-03、06，旧标记只读兼容 |
| F75-05 | P1 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:97-121,140-150,187-199`、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt:149-166` installEntry | 安装已落地后标记失败可阻断目录通知、触发误重装，刷新异常覆盖主因 | 未将领域提交与收尾分开传递 | 高 | R48-02、03，未知提交不重试 |
| F75-06 | P1 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt:269-273,434-438`、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt:83-95,169-178` refreshLocalInstallStates | 另一页安装、等值刷新或切版本逆序返回后按钮与实际结果相反 | 进度共享，结果失效和读取代际不完整 | 中 | R48-02，不加后台远程订阅 |
| F75-07 | P2 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:181-185,208-212`、`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketDownloadFiles.kt:12-20` prepareMarketDownload | 成功返回途中取消或删除失败时缓存文件可遗留 | 资源交接跨越可取消边界 | 低 | R48-07，只清本次文件 |

## 5. 分阶段打磨与重构方案

先按文件名及完整路径查 [50](50_synthesis_execution_work_orders.md) 的 W 清单，再查已归档 51–74 第 5 章，命中共用文件只给原单差量。以下卡号分别对应唯一执行人，所有新增文件均为拟建。阶段内跨卡由原持有人提交，依赖未齐不切生产调用。

### 阶段一，先固定选择与资源生命周期

- **75-A，市场选择规则维护者，F75-01、02 → V75-01、02**。拟建 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketSelectionRules.kt`、`apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketSelectionTest.kt`。纯函数 `select(entry, selectedVersionId)` 在一次点击冻结类型、条目、目标版本、来源及适用资产。制品要求声明版本与唯一候选同 ID 同内容，版本对应唯一可下载制品，按选中 ID 取项目节点，缺失、歧义、宿主范围或 API 不符均在下载前返回已有错误通道。复用兼容函数和 capability 的 runtime ID 匹配，无须改 API 映射。统计只给已确认匹配的资产，无对应项维持无统计，歧义显式诊断。回滚先断开消费者再撤纯函数和夹具。
- **75-B，制品下载维护者，F75-01、03、07 → V75-01、03、07**。独占 `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt`、`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketDownloadFiles.kt`，拟建 `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketArtifactAttemptTest.kt`、`apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketDownloadHandoffTest.kt`。把创建文件、下载校验、调用领域安装和 finally 删除放进同一个 IO 生命周期，跨调度只交值结果。删除异常附在原失败上，提交后清理错误单独返回，不遮蔽取消。使用 75-A 校验结果，NAME_CONFLICT 停止隐式覆盖，已确认同项目更新保留旧内容条件，散列相同仍核当前来源。需与阶段二 W039 同步接线。撤回按调用点、资源封装倒序，保留失败样本，不扫整个缓存。
- **75-C，Skill 下载维护者，F75-02 → V75-02**。独占 `apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt`，拟建 `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketRepoSourceTest.kt`。利用现有内部 publication 区分市场调用，固定可验证的不可变来源才复用匹配归档；可变 ref 的市场更新一次性取本次归档，失败明确返回，禁止下载失败后取旧件或自动重发。普通手动导入和原池不变。回退只撤调用分流，不删历史 ZIP。

### 阶段二，核对提交对象与回执

- **75-D，市场安装编排维护者，F75-01 至 05 → V75-01 至 05**。独占 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt`，拟建 `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketInstallReceiptTest.kt`。只接受 75-A 的同一目标。仓库默认分支不能证明历史版本时，在写入前明确拒绝无法绑定的切换，保留当前仓库导入和可独立验证的历史配置，不虚构服务端能力。冻结预期根集合并核对合并数。区分 `未提交 / 已提交并携带后续问题 / 待核对`，不解析本地化字符串。由领域提交点回传可验证事实，先记已提交，再尝试写标记、通知修订、刷新，统计单独处理。已提交后的异常和取消都触发必要的本地失效；无确定回执时仅标待核并重读，不重装。已有 NonCancellable 仅覆盖短提交或释放，下载与 UI 不延长。若 MCP 当前错误结果无法区分提交，保守报待核，向 74-B 只交“发布后失败不能重放”断言。回退保留原文件、配置与已提交内容，先退提示再退编排。
- **75-E，来源投影维护者，F75-04、05 → V75-04、05**。独占 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt`，拟建 `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketInstallProjectionTest.kt`。按类型及原始身份保留根集合，先按规范路径去重并检查不同原 ID 是否折到同一个目录。Skill 唯一有效根，MCP 仓库核实际资料路径，配置型按标记版本的服务器集合逐个对照，版本混合、映射碰撞、缺成员均待核。制品按同代来源和实际摘要核对市场版本；缺失旧版本资料、读失败、来源冲突不能据此改历史数据。缺少来源的同内容只表明内容相同。复用原子文件发布，读操作无写入。回退只撤投影，标记格式不变。
- **仅并入 W039，F75-03、05 → V75-03、05**。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` 仍由原负责人在 72、73、74 增量后合并。市场 ToolPkg 的内部调用传入明确的“预期不存在”或“先前 ID、来源、散列”与取消检查，在原发布互斥边界复核后才允许隔离旧文件、切换 active，对已提交结果向原调用方交接，再允许退出；旧入口签名不动。75-D 借 75-F 的临时占位串行同目标直至写标，写前再核当前安装，不能把占位当成领域锁。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt` 只交一次目录通知和重读失败不重导的断言。72-C 仅消费已规划的注册视图，72-D 的 ToolPkgManager 及第 74 篇服务文件零写入。回退先停新调用再退 W039 内部条件，已激活文件按原事务恢复条件处理。

### 阶段三，统一刷新和失败呈现

- **75-F，市场页面状态维护者，F75-03 至 06 → V75-03 至 06、08**。独占 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallStateStore.kt`、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt`、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt`、`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketBrowseEntryMappers.kt`、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketDetailEntryScreen.kt`、`apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketBrowseLoadingTest.kt`，拟建 `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketCrossPageTest.kt`。占位同步核条目和规范目标，绑定本次操作，完成只释放本次。复用 StateStore 发送本地变更代，保留制品目录专用修订。各 VM 按当前列表代或选中版本、本地变更代和读请求序号接收结果，去掉对临时 List 引用的依赖；详情安装结束按当前选择重读。活动消费者合并失效，隐藏时只留最新代，恢复只读本地。未决时禁误点，保留已确认提交和原错误，刷新错误单独显示，不替换主因。沿 G116 的可见性边界消费，不改 UnifiedMarketScreen。回退先撤展示、再撤 VM 和占位增量，等在途操作释放。
- **75-G，市场文案维护者，F75-04 至 06 → V75-05、08**。复用已有刷新失败文案，拟建 `apps/android/src/main/res/values/strings_market_install_75.xml`、`apps/android/src/main/res/values-en/strings_market_install_75.xml`、`apps/android/src/main/res/values-es/strings_market_install_75.xml`、`apps/android/src/main/res/values-id/strings_market_install_75.xml`、`apps/android/src/main/res/values-ko/strings_market_install_75.xml`、`apps/android/src/main/res/values-ms/strings_market_install_75.xml`、`apps/android/src/main/res/values-pt/strings_market_install_75.xml`、`apps/android/src/main/res/values-pt-rBR/strings_market_install_75.xml`。只补无法确认来源、冲突、已安装但记录未完成等缺失语义，沿用原反馈位置。撤调用再撤资源。`docs/doc-src/contracts/extensions_workspace.md` 只向 W019 交各类来源证明与部分完成判据，由其同步和回退。

## 6. 兼容性、风险与红线核对表

| 核对 | 不变量与实施限制 |
| --- | --- |
| R48-01、05 | 冻结自有 0.1.0/1、库 0.1.0、com.kiyori、com.ai.assistance.operit、历史路由、稳定 ID、AIDL/JNI、市场兼容值及双代和 API 支持集、ToolPkg/MCP 协议与 compatibility 入口 |
| R48-02、03 | 文件、配置、技能与包注册各归原 owner，进度和修订只供观察。GitHubAuthPreferences 独占凭据，切账号不迁移安装，不缓存授权副本、不重放提交。日志不带正文、账号、凭据或完整路径 |
| R48-04、07 | reader 不反依赖 app；Nightmare 原命名空间与执行器、独立 webtoapp:shell、WebToApp 上游和来源锁不动。terminal 只核父仓。离线能力与本机忽略输入保留，禁止清池、扫旧目录或把缺失的本机输入判为缺陷 |
| R48-06、08 | 保留 .operit/market.json 与原目录、旧数据和偏好、ObjectBox 版本及 UID 备份、恢复记录、许可证、双语 README 与历史证据。无迁移、自动修标或降级清库 |
| R48-09、10 | 仅给可信环境后验方案。改前重定位共享文件，未验不计通过；上游、独立服务与真实账号均无写权 |

## 7. 防退化制度与自动化守卫设计

以第 5 章测试文件为守卫，挂现有 app 定向单测，不另开 CI 写集。固定测试时钟，复用 `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketBrowseLoadingTest.kt:32-54` 的受控调度和延迟完成方式。用本地假接口计数下载、内容提交、标记、目录通知、统计和重读，记录仅含合成 ID。分别在首字节前、散列后、发布前后、第二个标记、回主线程前及重读时注入失败。合法目标提交一次，拒绝目标写入零次，统计永远不能触发安装，取消后无本次占位或无主文件。对每个失败点既核返回值，也从新 VM 和磁盘夹具核实物。

关键负例须能分别拦住把版本选择改回 first、把多根改回 associateBy、把内容相同的新列表改回引用比较、把清理移回可取消交接之后。对照组保留同源更新、旧标记完整读取、一个坏标记不拖累兄弟、切账号清管理列表而保留设备安装。屏幕文本与可点击状态、实际文件、进度释放分别断言，任一缺证保持待验。

## 8. 后续实测与 `verification_pending` 清单

全部待验。前提为后续授权、产品根原工具链和 Android 本机输入齐备、第 5 章相应改动及拟建用例已落地。下表新测试类当前均不存在，既有测试注明需扩展。只用合成条目、隔离临时目录、假网络和受控调度，不访问真实账号。命令从产品根串行执行。

| 编号 | 状态 | 对应与前提 | 建议命令 | 样本与通过、失败标准 |
| --- | --- | --- | --- | --- |
| V75-01 | verification_pending | F75-01，75-A/B/D，拟建选择夹具 | `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketSelectionTest" --tests "*ArtifactMarketCompatibilityTest"` | 顺序颠倒、同 ID 多资产、目标缺失、宿主范围不符和 API 不符均不得错下或写标；合法双代与历史选中项下载、摘要、标记同版才通过，任一错位失败 |
| V75-02 | verification_pending | F75-02，75-A/C/D，拟建仓库夹具 | `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketRepoSourceTest"` | 同分支缓存旧 ZIP 后选择新版、固定来源、MCP 默认分支无历史证明、资产乱序。新内容或明确拒绝且保旧，统计至多一次命中目标才通过；旧件记新、下载失败取池或统计错项失败 |
| V75-03 | verification_pending | F75-03，75-B/D/F、W039，拟建双请求屏障 | `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketArtifactAttemptTest"` | 同源脚本更新、同摘要幂等、内置、异源同名、两个条目同一 ToolPkg、下载中本地替换。只允许确认的目标提交，迟到者不改文件和标记才通过；丢失本地变更或误放行失败 |
| V75-04 | verification_pending | F75-04，75-E/F，拟建多根夹具 | `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketInstallProjectionTest" --tests "*MarketInstallMarkerTest"` | 旧完整标记、Skill 双根、MCP 缺一项和混版、坏文件、同名不同散列。遍历顺序反转结果一致且只有完整匹配确认为已安装才通过；误认、损坏其他项或读时写盘失败 |
| V75-05 | verification_pending | F75-05，75-D/E/F/G、W039，拟建提交与文案夹具 | `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketInstallReceiptTest"` | 单独注入提交前拒绝、第二根失败、脚本缺配置、通知后刷新失败、统计失败。分开核落盘真相和呈现，已提交制品产生一次目录失效，重读不重装且主因保留才通过；任一误报失败 |
| V75-06 | verification_pending | F75-06，75-F，扩展既有排序测试，拟建跨页测试 | `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketBrowseLoadingTest" --tests "*MarketCrossPageTest"` | 两个等值不同引用的排名页中间更改本地状态，详情切 A→B 后逆序完成，再在另一页安装。两页按各自版本收敛且过期读不覆盖才通过；安装中误点或按钮回旧失败 |
| V75-07 | verification_pending | F75-07，75-B，拟建双调度器和删除失败夹具 | `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketDownloadHandoffTest" --tests "*MarketDownloadFilesTest"` | 空文件、校验失败、下载中取消、校验完成调度返回前取消、删除拒绝及并行文件。可删时无本次遗留，拒删时可诊断且保主因，他件不变才通过；误删、吞取消或假报未提交失败 |
| V75-08 | verification_pending | F75-05、06，75-F/G，拟建账号与资源断言，扩展跨页夹具 | `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketCrossPageTest" --tests "*MarketManageOperationTest" --tests "*MarketInstallStateStoreTest"` | 假账号 A→B、退出、旧管理读取迟到、公开安装仍进行、页面重建。管理列表和通知无串号，设备安装保留，八组文案键与占位一致，进度终态释放才通过；重发、抹除本地事实、将重读失败显示成安装失败均失败 |

### 可核验源码摘录

#### F75-01 · MarketStatsApiService.artifactProjectFromEntry

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt:715-717`

```kotlin
        val versions = entry.versions
        val latestVersion = versions.firstOrNull() ?: error("Entry versions is empty: ${entry.id}")
        val assetByVersionId = entry.assets.associateBy { it.versionId }
```

这里的局部 latestVersion 来自首项。对照同文件 759–760 行，应用层必须在写标前保证所选节点和实际制品相同，保留兼容映射入口。

#### F75-01 · MarketEntryInstallController.installArtifactEntry

`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:183-186`

```kotlin
        val project = marketStatsApiService.artifactProjectFromEntry(entry)
        val defaultVersion =
            project.versions.firstOrNull { it.versionId == project.defaultVersionId }
                ?: throw IllegalStateException("Default artifact version not found")
```

安装选取项目默认节点。对照 195 行写标传入原始 entry，需以相同目标复查两项兼容条件。

#### F75-02 · SkillRepository.importSkillFromGitHubRepoDetailed

`apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt:119-122`

```kotlin
            val repoRefKey = "$owner/$repoName@$ref"
            val pooledZip = SkillRepoZipPoolManager.getOrDownloadZip(repoRefKey) { outFile ->
                downloadFromUrl(zipUrl, outFile)
            }
```

相同仓库和 ref 仍引用同一键。对可变来源的市场更新，旧 ZIP 不能证明已获得新版。

#### F75-02 · SkillRepoZipPoolManager.getOrDownloadZip

`apps/android/src/main/java/com/kiyori/platform/util/SkillRepoZipPoolManager.kt:80-84`

```kotlin
            if (zipFile.exists() && zipFile.isFile && zipFile.length() > 0L) {
                AppLogger.d(TAG, "ZIP 命中缓存: key=$key, file=${zipFile.name}, bytes=${zipFile.length()}")
                touch(zipFile)
                return@withLock zipFile
            }
```

命中分支直接返回，后续下载闭包不会执行。保留原池，限制市场调用的复用条件。

#### F75-02 · MarketEntryInstallController.trackEntryAssetDownload

`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:216-219`

```kotlin
        val assetId = entry.assets.firstOrNull()?.id.orEmpty()
        if (assetId.isBlank()) return
        onProgress(MarketInstallStage.RECORDING, null)
        marketStatsApiService.trackDownload(assetId).onFailure { error ->
```

历史选择不排序资产，首项未必属于所选版本。统计只能消费本次可确认的资产，不能反向决定安装结果。

#### F75-03 · installArtifactProjectVersion 的冲突分支

`apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:174-178`

```kotlin
        LocalArtifactInstallStateKind.BUILT_IN_CONFLICT ->
            throw IllegalStateException("本地已安装同名内置插件 `${version.runtimePackageId}`，不能直接覆盖。")
        LocalArtifactInstallStateKind.NAME_CONFLICT,
        LocalArtifactInstallStateKind.NOT_INSTALLED,
        LocalArtifactInstallStateKind.SAME_PROJECT_VARIANT_INSTALLED -> Unit
```

内置阻断与外部同名放行可以直接对照。对异源同名不得套用已确认的同源更新条件。

#### F75-03 · installArtifactProjectVersion 调用 installOrUpdateToolPkgArtifact

`apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:186-190`

```kotlin
                packageManager.installOrUpdateToolPkgArtifact(
                    filePath = tempFile.absolutePath,
                    expectedPackageId = version.runtimePackageId,
                    expectedSha256 = version.sha256,
                )
```

传入的是本次制品散列。对照 195–200 行脚本路径的旧内容条件，向 W039 交下载期间目标改变时拒绝提交的断言。

#### F75-04 · resolveMarketLocalInstallStates

`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt:66-69`

```kotlin
    val markers = readInstalledMarketMarkerRoots(context, packageManager).associateBy { markerRoot -> markerRoot.marker.entryId }
    return entries.associate { entry ->
        val marker = markers[entry.id]?.marker
        val currentVersionId = entry.latestVersion?.id.orEmpty()
```

同条目的多个根只留下最后一项。验收时交换多个服务根的枚举顺序，残缺与混版都不能判完整。

#### F75-04 · installMcpEntry 的逐服务器标记

`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:109-113`

```kotlin
            saveMcpConfigEntryMetadata(entry)
            withContext(Dispatchers.IO) {
                serverIds.forEach { serverId ->
                    writeMarketInstallMarker(mcpConfigMarketMarkerRoot(appContext, serverId), entry)
                }
```

一次配置提交可以对应多份来源记录，单个文件的原子替换无法代表整个集合。

#### F75-05 · installArtifactEntry 的目录通知

`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:194-198`

```kotlin
        withContext(Dispatchers.IO) {
            writeMarketInstallMarker(artifactMarketMarkerRoot(packageManager, defaultVersion.runtimePackageId), entry)
        }
        MarketInstallStateStore.notifyArtifactCatalogChanged()
        installedIssue?.let { throw it }
```

写标失败会跳过后续通知和已安装提醒。已提交时应独立失效并保留配置或清理问题。

#### F75-06 · UnifiedMarketBrowseViewModel.refreshLocalInstallStates

`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt:435-438`

```kotlin
        val generation = ++localProjectionGeneration
        val states = if (entries.isEmpty()) emptyMap() else localStateReader(entries)
        currentCoroutineContext().ensureActive()
        if (generation == localProjectionGeneration && entries === _entries.value) _localInstallStates.value = states
```

取消与代际核验已经存在，最后还要求引用相同。以非空、等值的新列表重复加载并改变本地结果可区分两种判据。

#### F75-06 · UnifiedMarketDetailViewModel.refreshLocalInstallStates

`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt:169-173`

```kotlin
    private suspend fun refreshLocalInstallStates(entry: MarketV2Entry) {
        _localInstallStates.value =
            withContext(Dispatchers.IO) {
                resolveMarketLocalInstallStates(
                    context = context.applicationContext,
```

IO 返回直接赋给页面 map。对同 ID 下选中版本已改变的迟到读取，需在发布前验证选择及读请求代际。

#### F75-07 · installArtifactProjectVersion 的临时文件交接

`apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:181-183`

```kotlin
    val tempFile = withContext(Dispatchers.IO) { downloadArtifactProjectVersionToTempFile(context, version, onProgress) }
    try {
        onProgress(MarketInstallStage.INSTALLING, null)
```

外层清理保护在跨调度返回后才开始，需额外覆盖下载已经成功、调用方尚未取得文件的取消时刻。
