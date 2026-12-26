---
id: "57"
wave: 11
title: "订阅源更新、文章去重与已读收藏一致性"
category: "阅读器内容与会话一致性"
scope: ["libraries/reader/app/src/main/java/io/legado/app/model/rss/", "libraries/reader/app/src/main/java/io/legado/app/data/dao/", "libraries/reader/app/src/main/java/io/legado/app/data/entities/", "libraries/reader/app/src/main/java/io/legado/app/data/repository/", "libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/", "libraries/reader/app/src/main/java/io/legado/app/ui/main/rss/", "libraries/reader/app/src/main/java/io/legado/app/ui/rss/", "libraries/reader/app/src/main/java/io/legado/app/help/source/", "libraries/reader/app/src/main/java/io/legado/app/api/controller/RssSourceController.kt", "libraries/reader/app/src/main/java/io/legado/app/web/socket/RssSourceDebugWebSocket.kt", "libraries/reader/app/src/test/", "libraries/reader/app/src/androidTest/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 9
  p2: 2
verification_pending_items: 12
---

# 57 订阅源更新、文章去重与已读收藏一致性

同一个链接在分类页、收藏夹和阅读记录里分别对应三种主键。首页重刷、续页判重和正文回写又各自选择了不同的键。优先保护用户已改过的来源和收藏，再修复漏页、跨搜索串页和旧正文覆盖新列表。所有方案沿用现有阅读库和协议。

[范围](#scope) · [画像](#map) · [诊断](#cause) · [发现](#findings) · [施工](#work) · [红线](#limits) · [守卫](#guards) · [待验](#pending) · [摘录](#evidence)

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

核对双方 main 与页首提交、双方 AGENTS、产品 `CONTEXT.md:69`、`docs/doc-src/contracts/legado_md3_reading.md:14-23,47-54,70-75,100-112`、`docs/TODO/legado_md3_reading/index.md:63-65,169`。阅读进程拥有来源、数据与阅读会话。正文样式、嵌入顶部栏和历史页面入口保留。completed 仅指静态审计完成，无构建、联网、脚本、测试或设备观测。路径默认从产品仓根起，另标报告库的路径除外。

生产分母取 `git ls-files` 对 `libraries/reader/app/src/main/java/io/legado/app/*Rss*.kt`、`libraries/reader/app/src/main/java/io/legado/app/*RuleSub*.kt` 和 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/*.kt` 的并集，按 UTF-8 文本行含空行统计。对全部 56 文件定位符号与引用，以 `rg -n` 正查 OpenRule、saveEdit、getArticlesAwait、ruleNextPage、loadMoreSuccess、read、addFavorite，反查 insertRecord、updateOrigin、clearOld、flowByOriginSort、rssStarDao、deleteRssSources。按命中分支复读实体、DAO、仓库、路由和回调。分母外补看 DI、导航、备份、进度写者与 HTTP 地址工具，不评价整个 WebView、媒体播放、调试会话和脚本引擎。

| 前置 | 已覆盖及边界 |
| --- | --- |
| 报告库 `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:1401-1409`、`work/20261226-wave0-perf-apk/plan.md:364-370`、`10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:64`、`work/20261226-blueprint-e-perf-apk/blueprint.md:14` | B04 涉及书源导入读流和二维码。A 的 `work/20261226-blueprint-a-subprocesses/blueprint.md:43,77-85` 涉及进程准备，B–D 未命中本题核心解析和数据符号。旧批次不为 RSS 状态正确性背书 |
| [17](17_main_thread_io_runblocking_and_anr.md) F17-04/G128/W055，[21](21_room_schema_indices_and_migrations.md) F21-03、04/G163、164/W025 | 管理页文件读取、阅读库升级和书籍目录事务沿原单。此处从预览编辑到订阅表行为取证。旧迁移覆盖缺口不能用新 DAO 测试抵销 |
| [07](07_design_tokens_liquidglass_and_contrast.md) F07-03/G052，[30](30_browser_webview_downloader_and_adblock_audit.md) F30-01/G225/W060、正文第 46 行，[35](35_security_components_crypto_and_log_redaction.md) F35-01/G271/W007 | 正文禁采样、共享浏览器生命周期及阅读网络信任另案。57 只处理阅读订阅入口到本地写入的地址和结果，绝不改变跳转授权 |
| [34](34_null_safety_exceptions_and_date_locale_audit.md) 第 3213、3338、3527-3528、3768-3774 行，[54](54_reader_rule_extraction.md) F54-01 至 03 | 词法命中、通用多段规则和书籍目录/正文分页已覆盖。AnalyzeRule、AnalyzeUrl 与书籍链由 54 持有，57 只改 RSS 具体调用和落库 |
| [46](46_synthesis_dedup_and_conflict_resolution.md) G 表、[48](48_synthesis_redlines_and_compatibility_audit.md) 第 6 章、[50](50_synthesis_execution_work_orders.md) 第 827、1050、1178、1198 行 | 不增算旧单，按完整路径单写。F14-01/G105/W074 的书架与导航文件保持原归属。[02](02_unit_test_parallelism_and_mapping.md) F02-09/G018 限定选测证据，P2 不另造旧 W |

<a id="map"></a>

## 2. 现状量化画像与热点分布

| 模块 | 文件 / 行 | 复核重点 |
| --- | ---: | --- |
| data/dao、data/entities、data/repository | 5 / 303、6 / 468、7 / 360 | 5 张表、7 个数据入口含导入器。快照、重复策略和事务 |
| model/rss、help/source | 3 / 442、1 / 57 | 两个解析器、请求和分类缓存 |
| feature/rss/source、ui/rss/subscription | 2 / 498、2 / 454 | 规则地址、选中项、导入确认 |
| ui/main/rss、ui/rss/article | 3 / 687、6 / 1484 | 普通入口与分类、刷新、搜索、续页 |
| ui/rss/read、ui/rss/favorites | 7 / 2041、2 / 437 | 正文、跳转、收藏、分组。WebView 渲染仅回查交接处 |
| ui/rss/source 下 debug、edit、manage | 4 / 363、4 / 377、2 / 840 | 保存、删源、导入分支。调试只定位入口 |
| api/controller 与 web/socket | 1 / 77、1 / 58 | 查旁路写者和调试边界 |
| 合计 | 56 / 8946 | ui/rss 占 27 文件。数量不代表调用频次或全行覆盖 |

测试分母为 `libraries/reader/app/src/test/` 和 `libraries/reader/app/src/androidTest/` 下跟踪的 485 个 Kotlin 文件，区分大小写查 RssArticle、RssStar、RssReadRecord、RssSource、RuleSub、RssSort、ReadRss、RssParser、RssFavorite 子串，命中 2 文件。`libraries/reader/app/src/test/java/io/legado/app/help/config/DefaultDataMigrationMarkTest.kt:37-63` 校验默认数据标记，`libraries/reader/app/src/test/java/io/legado/app/ui/book/video/VideoPlaySessionTest.kt:297-343,439-452` 触及视频进度和菜单。未命中两个解析器名或读记录类名。间接覆盖、其他语言和黑盒操作未计。

`libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:129-146,312-320` 注册阅读库 v133。`libraries/reader/app/src/main/java/io/legado/app/di/appDatabaseModule.kt:52,73-83` 与 `libraries/reader/app/src/main/java/io/legado/app/di/appModule.kt:555-561,610,626-632` 连接同库 DAO、单例仓库与各界面 ViewModel。阅读库各表的判别条件如下。

| 状态 | 键、写入与正常保护 |
| --- | --- |
| 规则地址及来源 | `libraries/reader/app/src/main/java/io/legado/app/data/entities/RuleSub.kt:9-26` 的 id 与 url 分开。`libraries/reader/app/src/main/java/io/legado/app/data/dao/RuleSubDao.kt:19-29` 按 URL 查、按实体保存。`libraries/reader/app/src/main/java/io/legado/app/data/entities/RssSource.kt:14-27,124-138` 按 sourceUrl 定位，equals 只比地址 |
| 文章 | `libraries/reader/app/src/main/java/io/legado/app/data/entities/RssArticle.kt:10-40` 是 origin、link、sort 三元键。`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt:14-36` 有精确读，首页 REPLACE，续页 IGNORE，清旧限来源及分类 |
| 收藏 | `libraries/reader/app/src/main/java/io/legado/app/data/entities/RssStar.kt:11-33,43-56` 是 origin、link 二元键，保存分类、描述、用户分组与进度。转回文章未赋 order。`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:19-38` 精确读删，不同来源同链接可共存 |
| 已读 | `libraries/reader/app/src/main/java/io/legado/app/data/entities/RssReadRecord.kt:8-26` 的唯一主键是 record，origin 为非唯一索引。`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssReadRecordDao.kt:9-19` 冲突忽略，按 readTime 倒序取全库，可显式全清。全局已读属于现有行为，不能静默改为按源隔离 |

<a id="cause"></a>

## 3. 制度性与根因诊断

**规则更新与文章刷新是两条链。** `libraries/reader/app/src/main/java/io/legado/app/data/repository/RuleSubscriptionRepository.kt:7-14` 管理规则清单。`libraries/reader/app/src/main/java/io/legado/app/ui/rss/subscription/RuleSubViewModel.kt:82-113` 的删项只删 RuleSub，保存会检查 URL，但检查和写入分开，不能据此断言数据库强制 URL 唯一。`libraries/reader/app/src/main/java/io/legado/app/ui/rss/subscription/RuleSubScreen.kt:75-94,103-105` 分四类，RSS_SOURCE 打开预览。`libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportDialog.kt:41-63,101-104,124-130,146-160` 接入加载、编辑和确认。没有凭 autoUpdate 字段推断后台定时刷新，也不新增调度。`libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/manage/RssSourceViewModel.kt:251-269` 另走管理页导入，`libraries/reader/app/src/main/java/io/legado/app/api/controller/RssSourceController.kt:27-52,70-74` 另有外部保存和批删，不能把预览保护外推到全入口。

**列表、正文与跳转使用不同地址。** `libraries/reader/app/src/main/java/io/legado/app/ui/main/rss/RssViewModel.kt:155-191` 分普通分类、起始 HTML、单地址。`libraries/reader/app/src/main/java/io/legado/app/help/source/RssSourceExtensions.kt:12-54` 用源和分类表达式生成缓存键，脚本结果可缓存，未解析出分类时正常分支可取源地址。`libraries/reader/app/src/main/java/io/legado/app/model/rss/Rss.kt:35-84,137-159` 把搜索变量、页号交给 AnalyzeUrl，经登录检查，列表传请求和响应地址，正文另设跳转地址。checkRedirect 只记录跳转。`libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadWebController.kt:144-158,299-342` 才是网页导航判定，不能修正已经入库的文章键。

**任务隔离未延伸至最终写入。** `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:1396-1444` 为搜索新开分类路由，含特殊脚本标记的链接走分类，其余传 title、origin、link、openUrl。`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortRouteScreen.kt:60-80,172-189` 按搜索词区分页面模型，但读取和清理仍共用同一分类。`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt:107-125,138-151,187-189,227-229,267-280` 初载、下拉与三种滚动检测均可进入同一加载类。单次 IO 调度无法替代跨页面提交互斥。

**删除需要区分对象。** `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/manage/RssSourceViewModel.kt:326-336` → `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssRepository.kt:74-83` → `libraries/reader/app/src/main/java/io/legado/app/help/source/SourceHelp.kt:89-107`。批删用事务移除源、文章及源变量，单删直接调内部方法，二者均未删收藏和阅读记录。清文章看 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt:106-114`，范围是整个来源。清记录看同文件 123-135 行，范围是全库。保留无源收藏有离线价值，不将其定为孤儿清理对象。

<a id="findings"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F57-01 | P1 | `libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt:146-154,175-203,237-253` saveEdit、confirm | 预览把 A 地址改到已有 B，保留选项可把 A 的分组或启用状态写到 B | 编辑只换 sources 槽位，originals 仍按旧下标。状态和勾选未按新目标核准 | 中 | 保留显式确认及原导入限制 |
| F57-02 | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceEditRepository.kt:22-33` save，`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:31-32`、`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt:41-42` updateOrigin | 改源地址时目标已有同键行，可能旧源已删、星标已迁而文章失败。目标无行冲突时也可替换另一来源 | 多表写入无外层事务，未先判目标占用 | 高 | 不覆盖历史来源或用户收藏 |
| F57-03 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt:39-48,57-66,124-130` parseXML、getItem，`libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserDefault.kt:41-46,89-97` | 跳转后相对链接或下页指向旧目录，缺链接的多条默认条目还可能合为一个空键 | 来源身份、请求页与响应页混用，默认解析只取原文，条目缺有效键检查 | 中 | 冻结历史链接与特殊规则 |
| F57-04 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt:62-73,90-97,118-149` loadMoreSuccess，`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssArticleRepository.kt:12-23` | 续页首尾旧、中部新时整页丢弃，其他分类的首尾也能触发。首页无下页仍可报告有更多 | 双端命中替代全页三元键判断，首屏看规则配置，续页看结果 | 中 | 保留 PAGE、逆序与同链多分类 |
| F57-05 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt:54-59` loadSorts，`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt:111-124`，`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt:20-36` | 同源连续搜索两个不同词，无分页时可混入前词文章，分页时可清掉另一页结果 | 页面实例含词，库中的分类固定为“搜索”，订阅与清旧均未区分词 | 高 | 不落盘新搜索词或改变表键 |
| F57-06 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt:53-87,99-115,140-149` loadArticles、loadMore，`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssArticleRepository.kt:17-32` | 先发后到的结果可夺回下一页、覆盖新标题或在清理后回填。首页写成而清旧失败时两代并存 | 页号、order 和游标是共享可变字段，无批次核验，写入和清旧分开 | 高 | 不以清库处理失败 |
| F57-07 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt:95-103` read，`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortRouteScreen.kt:139-163` onOpenReadRecord | A 的文章从 B 的历史打开时，可误用 B 的来源上下文。重读也不会修正首次空来源 | 普通点击只填三字段，冲突 IGNORE，未记录来源时按查看页借用 | 中 | 保留链接级已读和旧空来源记录 |
| F57-08 | P2 | `libraries/reader/app/src/main/java/io/legado/app/data/entities/RssArticle.kt:36-41` equals，`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt:111-121,322-332` RssArticleItem | 键序不变时已读色、同键标题可能不随库更新 | 实体相等仅比主键，整个列表直接交给 Compose 状态，展示值变化可被结构相等过滤 | 低 | 不改公用 equals 与主键 |
| F57-09 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt:117-135,188-199` initData、loadContent，`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt:14-18,29-30` | 同源同链两个分类存在时可能读错条目，已有收藏时旧描述抢先。收藏取正文还能把列表排序写为零 | 路由缺 sort，优先用星标重建整行，没有按字段限定回写 | 高 | 历史路由参数、收藏离线正文保留 |
| F57-10 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt:188-199,228-261`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssFavoriteRepository.kt:13-20`，`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:25-38` | 加载正文期间另一窗口删星或改组，旧星标可能被重新插入或覆盖。删除后编辑可显示并未写成的收藏 | 单次查找的可变快照长期驻留，内容写用整行 REPLACE，编辑不核影响行数 | 高 | 只有明确添加能创建收藏，保留进度 |
| F57-11 | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesViewModel.kt:44-65,91-112`，`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:13-17,40-44` | 收藏追加乙组后，原甲组查询不再包含它，分组菜单可能出现“甲,乙”组合项 | 写入按逗号拆分，菜单与筛选按整串比较 | 中 | 不能把整组删除扩展为所有包含该组的行 |

### 触发条件和反证

1. **F57-01、02。** `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceImporter.kt:27-54,57-73` 的本地数组只看首项是否空地址，网络条目逐个检查键存在。`libraries/reader/app/src/main/java/io/legado/app/help/source/SourceHelp.kt:116-125` 有原导入筛选，放行项到 `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssSourceDao.kt:104-111` 采用 REPLACE。选择“保留名称”时，改址前本地 A 名称可进入 B，即使已展示 B 的新地址。取消预览会撤加载，不能覆盖已确认后的目标变化。独立编辑器 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/edit/RssSourceEditViewModel.kt:85-111` 有非空检查和错误回报，但无事务撤销。构造两源、互异收藏和同链同分类文章，收藏迁移可先成功，随后文章主键相撞。即使同址保存，旧行删除和插入也分开。
2. **F57-03。** 合成源在目录 /a/，请求分类在 /b/，最终列表在 /c/。规则字段返回相对 x、next，getItem 用来源，下一页用 sortUrl，均未用 /c/。`libraries/reader/app/src/main/java/io/legado/app/utils/NetworkUtils.kt:166-194` 已保留绝对地址，空相对串交给 URL 拼接时还可能还原为基址。默认 XML 条目 link 缺失时沿用实体空串，同分类两个空键在首页 REPLACE 下只剩最后一项，点击又走 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt:117-154` 的非文章分支。有效绝对链接和 PAGE 模板不属于这一反例。
3. **F57-04 至 06。** 页二为甲、乙、丙，仅乙新，两个端点都命中即在 append 前返回。只查首尾不足以证明下一页也无新增。首页同键重复时最后一条替换，续页冲突时第一条保留。默认 XML 在 `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserDefault.kt:101-113` 返回 null 游标，若来源仍配有下一页规则，hasMore 可真而 loadMore 立即返回。搜索甲先完成、搜索乙后完成，即使无并发也可串页。另看普通分类页，在续页飞行时下拉刷新，旧成功可接管新游标，旧错误可递减新页号。loadMore 的忙标志保护同类重入，loadArticles 没有对称检查。首页若成功返回空集合且配置翻页，仍执行 clearOld。网络抛错走 onError，不等价于空集合。
4. **F57-07、08。** `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt:20-27` 按 link 连接 record，跨源同链同时变已读符合现有全局键。问题在跳转所需来源未填。`libraries/reader/app/src/main/java/io/legado/app/data/entities/RssArticle.kt:66-76` 已有完整 toRecord，`libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssJsExtensions.kt:149-172` 在有星、仅文章和二者皆无时都能给出来源。普通点击若先占位，后者的完整记录也会被忽略。`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssReadRecordRepository.kt:12-22` 未再合并。即使 DAO 重发列表，旧新列表等长、同序、同键时仍可相等，删除或插入导致键序变化是反证。实际重组仍待观测。
5. **F57-09、10。** `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/MainRouteRssRead.kt:6-13` 没有分类。`libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesScreen.kt:216-245` 和分类页传相同四参数。若有星且描述非空则直接显示，若为空且有正文规则则下载，星转文章默认 order 为 0。来源仍在但文章已清时 REPLACE 会新建文章。`libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadRouteScreen.kt:371-376,556-569` 打开编辑面板即调用添加，提交和删除另行执行。另一窗口操作见 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesViewModel.kt:106-115`。读页没有持续观察该行，删后原对象仍可非空。列表读 Flow 可见删除，不能约束迟到的写入。未声称一次打开必然触发网络或恢复已删收藏。
6. **F57-11。** `libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesScreen.kt:77-110,146-179` 把 groups 同时用作添加、移除建议和筛选。追加乙后，整串建议也无法匹配单个待移除标签。单组行及分别精准删除星标是正常路径。当前 deleteByGroup 是整行删除，修复筛选时禁止直接放宽删除条件。

<a id="work"></a>

## 5. 分阶段打磨与重构方案

### 独占写集与依赖

各行指定唯一写手，测试文件均为拟增。跨行接口先约定返回值再由所在行实现，调用者只改自己的文件。同路径不派第二人。

| 阶段、工单和负责人 | 追溯 | 互斥文件清单 |
| --- | --- | --- |
| 一，57-A，订阅导入维护人 | F57-01 → V57-01 | `libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceImporter.kt`、`libraries/reader/app/src/test/java/io/legado/app/feature/rss/source/RssImportTargetTest.kt` |
| 一，57-B，订阅来源维护人 | F57-02 → V57-02，提供 F57-06 的来源变更通知 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceEditRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssSourceDao.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/edit/RssSourceEditViewModel.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/RssOriginTransactionTest.kt` |
| 一，57-C，订阅解析维护人 | F57-03 → V57-03、04 | `libraries/reader/app/src/main/java/io/legado/app/model/rss/Rss.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserDefault.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/rss/RssAddressTest.kt` |
| 二，57-D，文章仓库维护人 | F57-04、05、06 → V57-05、06、07，供 F57-08、09 使用 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssArticleRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/RssPageCommitTest.kt` |
| 二，57-E，分类与已读维护人 | F57-07、08 → V57-08、09，接入 F57-05、09 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortRouteScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssReadRecordRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssReadRecordDao.kt`、`libraries/reader/app/src/test/java/io/legado/app/ui/rss/article/RssReadProjectionTest.kt` |
| 三，57-F，订阅正文维护人 | F57-09 → V57-10，消费 F57-10 的提交结果 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadRouteScreen.kt`、`libraries/reader/app/src/test/java/io/legado/app/ui/rss/read/RssDetailIdentityTest.kt` |
| 三，57-G，收藏维护人 | F57-10、11 → V57-11、12 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssFavoriteRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesScreen.kt`、`libraries/reader/app/src/test/java/io/legado/app/ui/rss/favorites/RssFavoriteCommitTest.kt` |

### 阶段一，冻结目标与响应身份

- **57-A。** saveEdit 按新 sourceUrl 重新查原件，绑定当前输入代、槽位和目标。过期查询不发布。目标变化后重算状态、取消旧勾选并要求按原界面重新选择。confirm 对所有选中行检查空白与重复地址，事务内复读目标的保留字段和规则快照，变化则退回预览并明确报错。不能用 RssSource.equals 证明版本一致。原 SourceHelp 导入筛选继续生效，写后逐目标核对结果，缺项不得发 Complete。不可扩大事务至网络或界面提示。
- **57-B。** 通过已有 Koin singleOf 构造注入同一 AppDatabase，沿用原 DAO 和 IO。save 在同库事务中复查原件及新键，同址按原键更新。异址先查目标来源及既有收藏、文章、关联变量冲突，无法无损归属则整笔拒绝。无冲突再插目标、迁收藏及文章、按原约定处理源变量、移除旧源。只更新明确指向旧源的非空历史 origin，空来源不猜测，SQL 由 57-E 提供。现有分类缓存与脚本作用域失效移到成功提交后。来源更新或删除时，B 在 DAO 的实际写入口通知 D 作废相关在途请求，包括同址替换。事务失败可多作废一次请求，不能假报成功。
- **57-C。** 既有公开解析签名保留，内部增加带响应地址的 XML 解析路径。Rss.kt 的内部请求结果把本次实际请求标识、最终响应地址和下一页候选交给 D，原 Pair 调用者保持兼容。原始 sourceUrl 只作来源键，普通相对路径用最终响应目录解析，已绝对、带请求选项、脚本或 PAGE 模板保持原语义。拼接前检查原始空白，拼接后再验结果。无键或无法确定身份时报告错误并保留上批，不能发成功空页。历史相对键采用同源同分类下可证明唯一的原值关联，遇歧义停止覆盖，不批改旧收藏和历史，不剥查询项。先用旧夹具冻结有意依赖源根的既有规则，不能区分时阻止该变更进入发布。
- **回滚。** A、B、C 各自撤调用与实现，若 B 已接 D/E 则先撤消费者。已成功迁移的数据按现有格式保留，出现冲突时停止该批并保全前后副本，禁止用反向改址覆盖后续用户编辑。

### 阶段二，按请求提交页面并投影状态

- **57-D。** 文章仓库持有每个来源、分类的写入代和请求序号。启动时冻结来源规则、分类、请求地址或 PAGE 参数、词所在的临时会话及预期页。返回后先按完整三元键归并全页并固定首见位置，明确重复字段策略，保留首页末值和续页既有项。只要中间有新键就要提交。普通页按已访问的具体请求与响应判环，PAGE 以页号和输出键序列判停，不按相同模板串停。无游标终止。仅首尾相等或某一整页重叠但仍有新游标时不可直接吞后页。重复无进展链应有限停止并暴露原因。
- **57-D 的提交边界。** 简化顺序为 `begin → fetch → checkActive → lock(key) → transaction(recheckSource, checkTicket, mergeRows, clearEligibleOld) → publishIfCurrent`。锁只跨本地结算，登记、清缓存和提交共用同一顺序，旧错误也要校验序号。用提交前的候选键集定位旧项，避免时钟回拨或同毫秒刷新误删。非翻页源保留原累积语义。另测本机时钟回拨、同毫秒两次重刷和配置不变但分类缓存失效的情况。成功空页、解析失败和被取消分别结算，不能仅因解析器返回空集合清掉原页。失败保留旧页号和游标供原重试。正文更新只发精确键及预期字段的条件 UPDATE，返回实际影响数。
- **57-D/E 的搜索边界。** 保留现有搜索分类和存储格式。每次搜索只持有该会话已确认的有序键及对应展示快照，页面存在期间由原模型管理，销毁释放。不按整份“搜索”分类显示，不跨会话执行大范围清旧。只把当前有效请求交给原缓存写者，失效页不可夺回新页。同链多词快照的正文打开必须带请求归属，无法证明时明确提示重载。不从历史无词行推断归属，也不新存检索词。普通同名分类按现有来源和分类读取，须与搜索会话分支隔开。
- **57-E。** 普通点击传现有 toRecord，插入仍按链接首次命中。旧空来源仅在用户重新明确点击且可唯一归属时补足，不改已有非空来源、全局已读标记和首次时间。历史打开不能借当前源，旧来源缺失时保留记录并明确说明。先把 DAO 行转换成不可变显示值，至少包含三元键、标题、日期、图、已读、布局所需字段及本次点击身份，再交给状态收集。不得把原可变实体嵌入后仍按它的 equals 判断。清记录后按数据库完成结果更新弹层。
- **回滚。** 先停止该来源新请求，废弃在途回调，按 E、D 顺序撤消费者及写入封装。B 的通知与 D 一起撤。旧分页缓存不重排，不回放旧请求。降级导致搜索串页或旧回调仍可写时停止候选交付。

### 阶段三，正文和收藏只改各自拥有的字段

- **57-F。** 分类点击由 E 输出精确键，收藏点击由 G 输出星标键。历史路由原样保留。若需跨页交接，`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt` 只由原 W074 写手合并订阅回调，使用既有导航条目作用域传递临时点击身份，限定本次来源、链接及条目生命周期，消费一次，不用全局“最后点击”。不得改 MainRouteRssRead 序列化字段和外部 Intent。无该信息的旧入口沿用星标读取和唯一候选，多个候选不能任选一行写回。收藏入口保留离线描述，分类入口用对应分类行与星标元数据分开投影。正文到达只更新仍命中的描述字段，不用转出的星标整行 REPLACE。按当前来源代和页面代确认显示，已删列表不补插。
- **57-G。** 按 origin、link 观察收藏事实，界面不再把本地快照当写入确认。添加、更新、删除在同一单例仓库按键结算，保留现有点击时点。只有显式添加可插入，已有星不可被重复添加重置。标题、组、正文分别按键、原星标时间及预期值做条件更新。删除、重建或分组批操作作废旧请求，不能单靠毫秒值。零行重读并显式报告冲突。正文和文章若要一并更新，由 D 的同库事务调用 G 的字段方法，两者各判存在性，禁止在事务内等待另一把锁。
- **与媒体写者的边界。** `libraries/reader/app/src/main/java/io/legado/app/model/VideoPlay.kt:269-285,516-527` 读取精确文章、二元星标，进度整行调用 update。保留该调用和签名。G 先把本域用户编辑迁至具名字段更新，复核剩余 update 消费者，仅在唯一余者确为 RSS 进度时把 DAO 该入口限制为进度字段写。否则交原媒体负责人另审，不修改播放器或宣称并发已闭合。
- **分组与回滚。** 观察和增删成员共用现有逗号规则和精确标签集合，不把甲乙当甲。保留原串、空分组及全选语义，删组仍只按已确认的原精确目标，涉及混合归属时停止并解释，禁止把筛选成员集直接当删除集。撤销时先断临时交接与观察，再撤字段写。保留现有星标和进度，不从缓存重造已删行。

<a id="limits"></a>

## 6. 兼容性、风险与红线核对表

| 红线 | 落实与停止条件 |
| --- | --- |
| R48-01、02、04、05 | 自有应用 0.1.0/1、库 0.1.0、com.kiyori、io.legado.app、历史包名、路由、兼容入口、AIDL/JNI 与协议冻结。reader 不依赖 app。Nightmare 原命名空间、执行器和存储保留。webtoapp:shell 独立，上游与来源锁只读。terminal 只认父仓引用 |
| R48-03、06 | 不改表、索引、主键或数据库版本，禁止重建、降级、静默代用来源。ObjectBox 5.4.2、模型及 UID 备份保持。取消向上传播，失败不得推进游标、假报完成或复制新写者 |
| R48-07、08 | `libraries/reader/app/src/main/java/io/legado/app/help/storage/Backup.kt:173-177,190-191` 与 `libraries/reader/app/src/main/java/io/legado/app/help/storage/Restore.kt:192-203,224-227` 按配置保存和恢复 rssSources.json、rssStar.json、sourceSub.json。此路径未证明文章和已读也能恢复，禁止以备份存在为由清表。保留离线输入、许可、README 双语、历史证据和本机忽略项 |
| R48-09、10 | 只取合成数据，无真实账号、链接、正文或凭据。通用解释器归 54，W025 的 AppDatabase、W055 的 RssSourceScreen、W073 的 AppScaffold、W060 的共享浏览器均不改，W074 的回调按原单合并，未经兼容验证不得放行 |

<a id="guards"></a>

## 7. 防退化制度与自动化守卫设计

1. 每个写手将下章用例放进自己的测试文件。以 `libraries/reader/app/src/test/java/io/legado/app/data/dao/BookPrivateAccessQueryTest.kt:26-52` 的阅读专用 Robolectric runner 和独立 Room 内存库为参照。每个测试关闭库、恢复调度器、释放订阅，测试输入不得引用用户配置。先对照现行行为留下失败断言，再核修正。历史夹具重开另用隔离的同版文件库副本。
2. 在测试替身给“请求已发、清理完成、提交前”设置可控暂停点，主动调换完成顺序。每次断言来源、文章、收藏、历史的键和值，加上排序、页号、错误状态和实际写入行数。正常刷新且旧回调未到达为正例，删除后同键迟到和失败中断为反例。无需依赖睡眠或真实网络。
3. 把同一键序列仅改一个展示字段的输入分别送给投影和 Compose 测试。DAO 已发但画面未更新仍失败。合入前对照历史 JSON 键、库结构和路由序列化样本，任一变化阻断。禁止将“编译成功”登记为数据验收。每个 V 同时要求非零执行数、无跳过和断言结果，未满足保持待验。

<a id="pending"></a>

## 8. 后续实测与 `verification_pending` 清单

以下 12 项均未执行，7 个拟增测试类及所列方法当前均不存在。逐行共同前提为先实现对应工单、夹具和测试方法，在产品根具备 Android SDK、JDK、Gradle 及离线依赖后运行。U 为隔离阅读 runner 和合成响应，D 为 U 加独立 Room，C 为 D 加 Compose 测试时钟。`libraries/reader/app/build.gradle.kts:130-145,171-175,190-194` 区分定向过滤与常规分池。每项定向通过后还需无过滤执行 `./gradlew.bat :reader:testDebugUnitTest --offline`，比对冷、热池用例身份和结果，不以定向运行替代分池验收。

| 单元 | 状态 | 追溯与前提 | 建议命令 | 样本、通过及失败判据 |
| --- | --- | --- | --- | --- |
| V57-01 | verification_pending | F57-01 → 57-A，D | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssImportTargetTest.retarget"` | 本地 A 与 B 保留字段相反，预览 A 改 B，再测未改址、重复 B、尾项空键。通过须重算且重新选择后只保留 B 字段，原址正常，冲突批无写。继承 A 或假完成失败 |
| V57-02 | verification_pending | F57-02 → 57-B，D | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssOriginTransactionTest.rename"` | 同址、空目标、目标星标重合、文章迁移前注入失败。通过须成功时源和关联键同代，失败时逐表与操作前一致，旧空来源不变。任一半迁或覆盖目标失败 |
| V57-03 | verification_pending | F57-03 → 57-C，U | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssAddressTest.redirect"` | 源、请求、响应三个目录，分别测普通相对、绝对、带选项链接和 PAGE。通过须普通相对项及下页在响应目录，来源键和模板保留。回旧目录、改写协议字段失败 |
| V57-04 | verification_pending | F57-03 → 57-C，D | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssAddressTest.xmlIdentity"` | 默认 XML 两条缺链、规则条目有标题但无链、合法相对项及畸形 XML。通过须缺键可诊断、旧页未清、有效独立样本按序入库。合并空键、借源作文章或静默空页失败 |
| V57-05 | verification_pending | F57-04 → 57-D，D | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssPageCommitTest.overlap"` | 页二甲乙丙，首尾仅另一分类或本分类已有，补同页重复、逆序、空游标和 PAGE 重页。通过须乙一次、各分类独立，真终页停止。误停、漏页、无进展反复提交失败 |
| V57-06 | verification_pending | F57-05 → 57-D、57-E，C | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssPageCommitTest.search"` | 同源先搜甲再搜乙，交换完成顺序，覆盖有无翻页及同名普通分类。通过须两会话各见本次键序，空乙不借甲，普通分类不删。串页或持久化新词失败 |
| V57-07 | verification_pending | F57-06 → 57-D，D | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssPageCommitTest.late"` | 迟到续页成功与错误分别跨下拉、清缓存、删源再导入，另在插入后清旧前抛错。通过须新代独占游标与写权，旧错误不扰页，异常整批撤销。旧行复现或混代失败 |
| V57-08 | verification_pending | F57-07 → 57-E，D | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssReadProjectionTest.history"` | A、B 同链，普通点击和脚本入口互换先后，再查旧空源、失效源和清记录失败。通过须全局只一条，首次有效来源保留，不借查看源，清理失败可见。错源或假空失败 |
| V57-09 | verification_pending | F57-08 → 57-E，C | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssReadProjectionTest.sameKeys"` | 同键同序依次只改已读、标题、图片，再插新键作对照。通过须持续收集时逐次投影及可见行同步更新。需退出页面才变或点击旧行失败 |
| V57-10 | verification_pending | F57-09 → 57-F，D | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssDetailIdentityTest.sort"` | 两分类同链不同描述与顺序，另有自定义星标，覆盖列表、收藏、旧路由及无源离线打开。通过须命中所点分类、星标仍可读、order 不变。歧义写回或清后重插失败 |
| V57-11 | verification_pending | F57-10 → 57-G、57-F，D | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssFavoriteCommitTest.lateBody"` | 正文暂停，另一窗口依次试删星、改组、更新进度、删后同键重加，另测无并发添加。通过须仅当前行的允许字段变，零行不能显示已写。复活、覆盖用户字段或重复重置失败 |
| V57-12 | verification_pending | F57-11 → 57-G，C | `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssFavoriteCommitTest.groups"` | 甲追加乙、另有甲乙、空组、仅甲及旧混合串。通过须甲乙两个标签分别可筛、移除乙保留甲，原整组删除不扩大。组合项代替成员、子串误选或混合收藏丢失失败 |

<a id="evidence"></a>


### 可核验源码摘录

#### F57-01 · RssSourceImportViewModel.saveEdit

`libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt:183-187`

```kotlin
        sources[editor.index] = updated
        _state.value = state.copy(
            editor = null,
            items = state.items.mapIndexed { index, item ->
                if (index == editor.index) updated.toUi(updated.importStatus(originals[index]), item.selected)
```

编辑后仍用同一下标的旧快照。地址变化时应按新目标核对。

#### F57-01 · RssSourceImportViewModel.confirm

`libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt:195-198`

```kotlin
        if (state.phase != ImportPhase.Ready || state.items.none { it.selected }) return
        val selected = sources.mapIndexedNotNull { index, source ->
            source.takeIf { state.items[index].selected }?.withImportOptions(originals[index], state)
        }
```

确认仍按原下标施加保留选项，需验证勾选时的目标与实际落点一致。

#### F57-02 · RssSourceEditRepository.save

`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceEditRepository.kt:24-29`

```kotlin
            val originChanged = oldSource != null && oldSource.sourceUrl != source.sourceUrl
            oldSource?.let { sourceDao.delete(it) }
            if (originChanged) {
                starDao.updateOrigin(source.sourceUrl, oldSource.sourceUrl)
                articleDao.updateOrigin(source.sourceUrl, oldSource.sourceUrl)
                cacheDao.deleteSourceVariables(oldSource.sourceUrl)
```

先删旧源再逐表更新。以文章迁移中断后能否读回旧源和原收藏作为事务判据。

#### F57-03 · RssParserByRule.parseXML

`libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt:62-65`

```kotlin
                    nextUrl = analyzeRule.getString(rssSource.ruleNextPage)
                    if (nextUrl.isNotEmpty()) {
                        nextUrl = NetworkUtils.getAbsoluteURL(sortUrl, nextUrl)
                    }
```

普通下页拼接使用 sortUrl。响应目录变化时要与 PAGE 模板分开验。

#### F57-03 · RssParserByRule.getItem

`libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt:125-128`

```kotlin
        rssArticle.link = NetworkUtils.getAbsoluteURL(sourceUrl, analyzeRule.getString(ruleLink))
        Debug.log(sourceUrl, "└${rssArticle.link}", log)
        if (rssArticle.title.isBlank()) {
            return null
```

文章链接按来源拼接，此处排除空标题，需另验原始链接。

#### F57-03 · RssParserDefault.parseXML

`libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserDefault.kt:93-97`

```kotlin
                insideItem = false
                currentArticle.origin = sourceUrl
                currentArticle.sort = sortName
                articleList.add(currentArticle)
                currentArticle = RssArticle()
```

默认解析在 item 结束时直接追加。缺失 link 时要在写入前判别。

#### F57-04 · RssArticlesViewModel.loadMoreSuccess

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt:126-131`

```kotlin
        val firstArticle = articles.first()
        val dbFirstArticle = repository.findByLink(firstArticle.origin, firstArticle.link)
        val lastArticle = articles.last()
        val dbLastArticle = repository.findByLink(lastArticle.origin, lastArticle.link)

        val shouldStop = dbFirstArticle != null && dbLastArticle != null
```

首尾查询都没有分类，也没有检查中间键。两个端点均已存在仍需验证乙能否入库。

#### F57-05 · RssSortViewModel.loadSorts

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt:55-58`

```kotlin
        if (searchKey != null) {
            return rssSource?.searchUrl?.takeIf { it.isNotBlank() }?.let {
                listOf("搜索" to it)
            }.orEmpty()
```

搜索词有值时分类名固定，同源异词不能靠分类名隔离。

#### F57-05 · RssArticlesPage 的 articleFlow

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt:113-117`

```kotlin
        if (origin.isBlank()) {
            flowOf(emptyList())
        } else {
            appDb.rssArticleDao.flowByOriginSort(origin, sortName)
        }.catch {
```

来源为空时已有空列表保护。有效来源只按分类名订阅，看不到具体检索词。

#### F57-06 · RssArticlesViewModel.loadArticles

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt:65-70`

```kotlin
            articles.forEach { rssArticle ->
                rssArticle.order = order--
            }
            repository.insert(*articles.toTypedArray())
            if (!rssSource.ruleNextPage.isNullOrEmpty()) {
                repository.clearOld(rssSource.sourceUrl, sortName, order)
```

回调递减共享 order，插入和清旧分为两次仓库调用。故障样本必须检查共同结果。

#### F57-07 · RssSortViewModel.read

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt:97-102`

```kotlin
            val rssReadRecord = RssReadRecord(
                record = rssArticle.link,
                title = rssArticle.title,
                readTime = System.currentTimeMillis()
            )
            readRecordRepository.insert(rssReadRecord)
```

普通点击未传 origin，历史记录不能可靠识别原来源。

#### F57-07 · RssSortRouteScreen 的 onOpenReadRecord

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortRouteScreen.kt:153-157`

```kotlin
        onOpenReadRecord = { record ->
            showReadRecordSheet = false
            val openOrigin = record.origin.ifBlank {
                viewModel.rssSource?.sourceUrl ?: sourceUrl.orEmpty()
            }
```

空来源会借用查看页，应用跨源同链接和不同链接分别验证，保留旧空行。

#### F57-08 · RssArticle.equals

`libraries/reader/app/src/main/java/io/legado/app/data/entities/RssArticle.kt:38-41`

```kotlin
    override fun equals(other: Any?): Boolean {
        other ?: return false
        return if (other is RssArticle) origin == other.origin && link == other.link && sort == other.sort else false
    }
```

实体相等排除了 read 与 title。测试须固定键序，只改展示值。

#### F57-09 · ReadRssViewModel.initData

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt:119-124`

```kotlin
                _rssStarState.value = favoriteRepository.find(args.origin, link)
                rssArticle = _rssStarState.value?.toRssArticle()
                    ?: articleRepository.findByLink(args.origin, link)
                val article = rssArticle ?: return@execute
                if (!article.description.isNullOrBlank()) {
                    _contentState.value = article.description!!
```

有星时先用收藏投影，无星仅用来源和链接。分类与收藏入口要各读自己的内容。

#### F57-10 · ReadRssViewModel.loadContent

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt:192-197`

```kotlin
                rssArticle.description = body
                articleRepository.insert(rssArticle)
                _rssStarState.value?.let {
                    it.description = body
                    favoriteRepository.insert(it)
                }
```

异步回调按内存对象写两张表。即使另一窗口已删星，旧快照仍可能非空。

#### F57-10 · RssStarDao.insert

`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:25-26`

```kotlin
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    fun insert(vararg rssStar: RssStar)
```

该入口能重建行，不能承担仅更新现存收藏正文的职责。

#### F57-11 · RssFavoritesIntent.AddSelectedToGroup

`libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesViewModel.kt:92-95`

```kotlin
            is RssFavoritesIntent.AddSelectedToGroup -> mutateSelected { star ->
                val groups = (star.group.split(',').filter(String::isNotBlank) + intent.group)
                    .distinct().joinToString(",")
                repository.update(star.copy(group = groups))
```

选中项可组成多标签串。添加后需逐标签验证原组和新组成员。

#### F57-11 · RssStarDao.flowByGroup

`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:16-17`

```kotlin
    @Query("select * from rssStars where `group` = :group order by starTime desc")
    fun flowByGroup(group: String): Flow<List<RssStar>>
```

读取要求整串相等。修订筛选时仍须单独核对整组删除的原始范围。
