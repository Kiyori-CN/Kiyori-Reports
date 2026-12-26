---
id: "86"
wave: 14
title: "哔哩哔哩列表、分集与收藏对账"
category: "离线媒体、模型与跨设备数据"
scope: ["apps/android/src/main/java/com/kiyori/platform/bilibili/", "apps/android/src/main/java/com/kiyori/feature/bilibili/", "apps/android/src/test/java/com/kiyori/platform/bilibili/", "apps/android/src/test/java/com/kiyori/feature/bilibili/", "docs/doc-src/contracts/bilibili_library.md", "docs/doc-src/contracts/bilibili_bangumi.md", "docs/doc-src/contracts/bilibili_account.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20260905-bili", "20261018-player", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-d-dsh-ui-gaps"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 5
verification_pending_items: 10
---

# 86 哔哩哔哩列表、分集与收藏对账

最先修正两个会改变播放目标的选择步骤。合集内每个视频都能有 P2，恢复时同一位置也可能已换成另一集。另一个应优先修正的入口是“我的”从详情进入搜索后换号，返回目标仍能指回前一账号的选择。收藏页只有读操作，本篇不设计收藏写入或乐观回滚。

导航　[范围](#1-审计目标范围前置基线与扫描方法) · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [实测](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

对账单位是一次已获准读取在当前页面应呈现的条目、下一页和选集。核对从五栏到个人内容、视频搜索、共享详情、主评论与楼中楼，再到播放器队列入口。依据 `CONTEXT.md` 的唯一所有权与旧代拒绝发布原则，`docs/doc-src/contracts/bilibili_library.md:16-45,52-75,93-106,159` 的会话、翻页、选集、自动播放和评论规则，`docs/doc-src/contracts/bilibili_bangumi.md` 的 50 集分组规则及 `docs/doc-src/contracts/bilibili_account.md` 中只读列表的边界。两仓 main 与页首提交一致。只读 Git、rg 与 UTF-8 文本，未接触账户资料、实际网络、设备、构建或运行结果。

在产品根用 `git ls-files apps/android/src/main/java/com/kiyori/platform/bilibili apps/android/src/main/java/com/kiyori/feature/bilibili` 枚举生产代码，改为同包 `src/test` 枚举夹具。用 `rg -n 'generation|activate\(|reset\(|LaunchedEffect|rememberSaveable|distinctBy|has_more|\.next|folderId|selectedPart|/fav/'` 在这两个生产目录追调用和分支，再查 `@Test` 与反例。检查命中点上下文及反向消费者，未按命中行认定缺陷。

- 既有 `20260905-bili` 的 `08-测试与验收/2026-09-05_B站工具包测试/pasted-text.txt` 第 5 项是工具包季信息样例。`20261018-player` 的 `02-产品与功能设计/2026-10-18_播放器对照与小窗验收/22_video_player_experience.md:134,152` 记录过 cid 来源与当时夹具。两者都不能证明本基线的原生合集回选。旧图 B 第 327 行对照共享搜索栏依赖，D 第 92 行 V01-02 处理详情按钮布局，均不重复派工。A 的进程、C 的文档和 E 的性能结论不转作本题证据。
- [33](33_accounts_entitlements_screen_control_anime_audit.md) F33-02/G254、F33-08/G260、F33-09/G261 分别保留登录轮询、限流与权益票据，F33-01/G253/W004 的 Kiyori 注销也不变。[45](45_markdown_docs_drift_and_todo_governance.md) D32–34、D56 对应 F45-04/G358/W019、F45-10/G364 的入口和说明核对，文档只反馈 W019。[46](46_synthesis_dedup_and_conflict_resolution.md) 取 G 对照，[48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 10 和 [50](50_synthesis_execution_work_orders.md) 路径锁优先。02 的 T21、T28 属现场夹具，34 的空值索引、36 的字面量索引及 04 的启动入口均不等于本次状态问题。轨道、字幕、弹幕与播放器执行归 85。

## 2. 现状量化画像与热点分布

生产两包 12 + 12 = 24 个 Kotlin 文件，含番剧子包。24/24 纳入文件和符号检索，指定的 7 个核心文件逐段核读，其余 17 个按实际入口、映射、消费者及反证追读。测试同包 9 + 1 = 10 个文件，排除 3 个 LiveTest，余 7 个文件共 68 个 `@Test` 标记，分别为 Bangumi 12、Browse 10、Library 22、VideoSearch 6、Comments 14、EpisodeRange 3、MediaCardPresentation 1。此为声明数，无通过率。未核实际服务字段出现频率、远端排序稳定性、Compose 逐帧表现、真实切号或播放器行为。

| 热点 | 分母与状态 | 正常链和反证 | 仍需核对 |
| --- | --- | --- | --- |
| 五栏与分类 | 5 栏，推荐/热门 2 种源，影视 4 类，浏览控制器每实例上限 600 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliHubScreen.kt:148-169` 用栏目名作 key，活动条件合并当前页、宿主和下载覆盖。`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliBrowseApi.kt:14-30,46-53,64-68` 分别推进双 fresh_idx、pn、page。推荐原数组空结束，热门另读 no_more，影视索引读 has_next，影视搜索按总页或总数 | 上限不等于整个模块的内存上限。页离开组合及筛选条件是否另有寿命见 F86-06、08 |
| 翻页控制 | 4 个 Bili 控制器各有 generation 和成败两端守卫，番剧另有 1 个 BangumiPager | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliBrowseController.kt:29-55,58-83` 换源清空，隐藏取消并记未完成，刷新替换首批，追加保留先见项，去重无增长且有后续则暂停。`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliFeedScreen.kt:61-72,101-109,130-140` 有继续按钮。`apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiPager.kt:27-39,46-75` 独立重试，结果空时结束 | 只有已有实例能兑现暂停与恢复，控制器令牌不校验外层返回目标 |
| 个人资料与收藏 | 8 类个人列表，加收藏夹内容分支。3 类单次读取为点赞、投币、稍后再看，夹目录另为一次 list-all，追番/剧和投稿按总数，历史按游标 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:32-88` 目录 up_mid 与内容 media_id 分离，后者按 has_more 推进。`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliVideoCard.kt:127` 打开收藏夹。两生产包 `/fav/` 仅 2 行 GET，详情 favorite 是统计。未见增删收藏、乐观覆盖、写失败回滚或后台同步 | 本地 filter 只读当前页集。服务重排时重叠项保留旧位置和旧元数据，刷新从第一页重建，不能宣称与后台实时一致 |
| 选集与队列 | UGC 当前视频及合集，PGC 正片及附加章节，共用 1 种分集键 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:16-20,109-123` 使用 aid、cid、epId，Referer 另含页号。`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryActions.kt:78-85,102-114` 完整队列以 key 找起点，切集重新取流 | 上游传错 part 时，队列会忠实使用错误的一集 |
| 评论 | 2 个控制器，2 种主排序，主区不透明 offset，回复 pn/ps | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCommentsScreen.kt:44-76,107-125` 切根与排序重开对应会话，返回保留主滚动；`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliComments.kt:37-60` 回复按原批非空、页大小和总数推进，主区置顶优先、缺游标显错 | 已关闭提示与旧计数可能同时存在。楼中楼无总数或原始空页即停，未取得相反协议保证，不推定仍有回复 |

## 3. 制度性与根因诊断

**入口身份在扁平化时丢失。** `apps/android/src/main/java/com/kiyori/feature/bilibili/bangumi/BangumiScreen.kt:105-108` 有 episodeId 时传 ep，否则传 ss。`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:91-116` 先展开链接，再将正片和附加章节合并，或把 UGC 当前视频和合集并入同一列表。若 A 只有 P1，B 有 P1、P2，A 的 `?p=2` 在全表找到 B 的 P2。已有 `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliLibraryTest.kt:140-149,159-163` 分别测选页、越界回零及合集去重，未组合上述条件。显式 EP 被过滤后回零也要核对，但保留 P999 返回索引 0 的既有单视频约定，不能借此改全部无效输入策略。

**抽屉的键没有贯穿恢复。** `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliEpisodeRange.kt:5-11` 生成半开区间。`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliPartSheet.kt:38-58,78-90,102-109` 先分组再组内倒序，检索跨组，反选只对可见集合做对称差。`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt:314-320` 单选确认后只记位置，批量沿完整原序过滤。旧序 [甲,乙] 的乙在新序 [乙,甲] 中会恢复成甲，列表缩短还会走 200 行无可用分集分支。另一路，同 UID 验证刷新改了状态容器键，`automaticallyPlayedPart` 可能重置。与 `docs/user-guide/bilibili_library.md:47-49` 的一次进入仅触发一次相冲突。

**取消不覆盖所有本地引用。** `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryController.kt:24-40,44-67` 的换号清表、捕获 owner 和 generation 能拒绝旧页，`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliVideoSearchController.kt:19-44` 也拒绝旧词。可是“我的”从详情进搜索会另存返回目标，切号处理漏清该值，退出搜索仍能按旧目标发起新请求。只证实路由复用，不能据此断言旧账号权限或响应穿透。影视条件也在浏览控制器以外写入，换号时要另检查。

**空、无新增、无更多是三种结果。** 视频搜索先过滤再决定 next，原批确实为空的停止行为有 `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliVideoSearchTest.kt:24-28` 固定，但含不支持条目的非空批次也可能被截断。即使 next 保留，个人页和“我的”搜索均要求实际滚动后才能自动翻页。在足够高的视口中，只有一项或收藏夹首批为空且 has_more 时，滚动量恒零。反过来，已滚到底时若连续只有重复项，next 和 loading 变化可反复触发，直到终页、错误或用户离开。风险取决于返回序列，未测连发次数。

**每次刷新应替换同代事实。** `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliCommentsController.kt:31-54,58-78` 保留分页失败快照并原游标重试，成功刷新重置去重基线，却允许总数沿用上次结果。相同热门 offset 有新增时仍前进，重复无增长时明确停止，不能把全部重复 offset 当成错误。关区、计数缺失、总数为 0 需分开。历史页还把三元游标缩成两个分量判断进展，不能从本地页码加一推导服务已推进。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F86-01 | P1 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:109-123,146-150` biliUgcParts、biliSelectedPart；`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:109-116` detail | 当前视频缺指定页而合集其他视频有同页号时，会把其他投稿作为当前分集交给自动播放。即使当前视频所有页均被过滤，合集仍可能非空 | UGC 展平后只比 page，丢失投稿边界 | 中 | 需兼容设计 |
| F86-02 | P1 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt:55-67,87-106,314-316` partIndex、automaticallyPlayedPart；`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliResourceScreen.kt:36-42,64-68` stateKey；`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:111-113,172-176` detailStateKey | 同目标重取后顺序变更，旧下标可能启动另一集或报空。同 UID 的 verifiedAt 改变又会移除原状态，已消费的自动播放可能再次触发 | 位置当身份，详情访问与数据更新共享一个重置条件 | 高 | 需兼容设计 |
| F86-03 | P1 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:53-57,67,121-141,148-152,166-176` searchReturnTarget、back | 甲从详情打开搜索，切到乙或退出账号，旧返回目标仍在，返回会重新打开甲选过的资源。旧 detail 也未按目标同步隔离，存在新目标短暂消费旧模型的条件 | 列表换代没有一并撤销导航快照 | 中 | 是，账号隔离 |
| F86-04 | P2 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:101-106` parseBiliVideoSearch；`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:101-109,182-200,264-270` nearEnd；`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:35-38` page | 非空搜索批次全被过滤会丢后页。个人列表、收藏内容或搜索不足一屏时可能有 next 却没有继续入口；重排后整页重复也无自动暂停 | 把过滤结果视作终页，续页完全依赖滚动 | 中 | 否 |
| F86-05 | P2 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:7-18` comments；`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliCommentsController.kt:64-73` load；`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCommentsScreen.kt:91-105` 标题与 notice | 已有总数后刷新，关区响应或新首屏缺计数仍可显示旧的“评论 N”或“全部回复 N”。翻页中关区还会合入原正文 | 成功刷新与后续页共享缺值合并策略，关区只用提示字符串表达 | 低 | 否 |
| F86-06 | P2 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt:86-90,121-143` BiliCinemaCategory | 当前分类正在读取条件时换号，旧请求可以在新列表重置后更新 filters、selected 或错误，再以旧参数 reset。已缓存条件也会跳过新请求 | 条件任务只跟随 active、version，账号键仅控制结果列表 | 中 | 是，代际 |
| F86-07 | P2 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:53-70` HISTORY；`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryController.kt:57-61` distinctBy | 若 max、view_at 不变仅 business 切换，会提前判末。若同业务、同 oid、同时间戳返回两个不同 EP，第二个目标会被合并。未证实服务会产生上述组合 | 请求、前进比较和记录键使用的服务标识不一致 | 中 | 需核协议 |
| F86-08 | P2 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliHubScreen.kt:121-126,148-169` HorizontalPager；`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliFeedScreen.kt:37-52,61-73` home、search；`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt:117-126` filters | 推荐翻数页再跨到“我的”并返回，若远页组合被回收，已加载页和影视筛选随普通 remember 丢失，重建从首批开始。相邻页留存不能证明跨栏会话保留 | 列表所有者的生命期短于五栏模块；Pager 额外布局一页不保证保活全部访问页 | 中 | 是，会话存储边界 |

## 5. 分阶段打磨与重构方案

按第 50 篇逐路径查 16 个候选，再以文件名查已归档 51–85 各篇第 5 章，均未命中旧写手。下表实际派 15 件既有文件和 1 件拟增。85 只引用队列和字幕输入。旧图 D 的 V01-02 如同批触及详情，由 86-C 一次合入选集断言，布局需求单独复核；36 的字面量索引不产生第二写手。后续归档若先锁同文件，以下只交该文件的差量和验证条件，由其持有人合入。所有路径按产品根解析。

| 阶段、唯一写手 | 独占文件 | 差量和交接 | 追踪及回滚 |
| --- | --- | --- | --- |
| 1 · 86-A 列表协议维护人 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt`、`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt`、`apps/android/src/test/java/com/kiyori/platform/bilibili/BiliLibraryTest.kt` | 在详情构造前绑定原投稿。搜索保留原批与可见数的区别。历史按三元组比较。关区从现有异常码交给 86-B 的显式状态 | F86-01、04、05、07 → V86-01、04、05、06、08。撤回前先撤消费新字段的调用，保留既有夹具 |
| 1 · 86-B 分页状态维护人 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryController.kt`、`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliVideoSearchController.kt`、`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliCommentsController.kt`、`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliComments.kt`、`apps/android/src/test/java/com/kiyori/platform/bilibili/BiliCommentsTest.kt`、`apps/android/src/test/java/com/kiyori/platform/bilibili/BiliVideoSearchTest.kt` | 两个读页状态增加无增长暂停，历史会话维护已见游标。评论页区分关闭、成功无数、真实零、失败，和 86-A 同批接线 | F86-04、05、07 → V86-04、05、06、08。撤消费者后按完整接口版本回滚，丢弃本次临时游标集合 |
| 2 · 86-C 详情及个人页维护人 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt`、`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliResourceScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt` | 两条详情入口消费相同选集逻辑，只在已确认当前目标时交队列。个人页撤销失效返回目标并接入续页按钮 | F86-01–04 → V86-01–05、10。先停新交接、取消本页任务，成组撤两入口和选集逻辑，不回滚已交下载 |
| 3 · 86-D 五栏宿主维护人 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliHubScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt`、`apps/android/src/test/java/com/kiyori/platform/bilibili/BiliBrowseTest.kt`、`apps/android/src/test/java/com/kiyori/feature/bilibili/BiliCatalogSessionTest.kt`（拟增） | 条件与账号同代，模块内保留访问过的栏目。统一维护跨单 UI 断言，86-C 只交样本 | F86-02–04、06、08 → V86-02–05、07、09、10。隐藏页误发请求或越界保留即撤宿主与条件接线，销毁当前模块会话 |

### 阶段一　从原始响应保留判别信息

1. 对 UGC 从已解析详情的 aid 与 bvid 确定原投稿，再在当前投稿的实际页集合匹配 `page`，以选中键回查完整队列位置。键相同仍按当前页优先。无指定页或越界但当前投稿有页时保持该投稿的原首项约定；若当前投稿无有效页，明确不可解析，禁止自动播合集邻项。指定 EP 仅匹配 epId，若目标未返回，交既有错误态并禁止自动播，普通 ss 仍按原首项。失配分支与旧数据夹具一起复核，不按标题猜集。
2. 对搜索令 `next = hasNext && rawCount > 0`，仅对有效原数组计数。首批无可见项而仍有 next 时返回空集合和下一页，由原 owner 置 `autoPaused = next != null && addedKeys == 0`。刷新以空集合为基准，下一页沿旧顺序去重；刷新失败、续页失败都不消费游标。手动继续一次只发一页，错误只走原 retry。目录 list-all 不虚造页号。
3. 评论只在普通追加且未关闭、计数缺失时沿用当前会话 total。关区用 `BiliCommentPage.closed` 内部布尔量表达，沿用 notice，清 items、total 和 next；网络失败保留旧内容，主评论和楼中楼分开清算。历史只比较 `(max, viewAt, business)`，保留正 max 和原批非空前提，同代重复或成环不主动续取。键在原记录三项后附有效目标 EP 或已有可证的分集标识；不要以字段猜测 UGC 历史播放进度。先离线核对服务定义，缺依据时保留现行协议，测试标为待核。

### 阶段二　让选集与返回目标跟随一次访问

详情只持有 `selectedKey`，通过 `parts.indexOfFirst { it.key == selectedKey }` 派生位置，只有首次进入才消费 selectedPart。恢复无匹配时明确提示失效，保留现有选集入口供重选，禁止自动播放、评论或下载错误分集。单选确认校验唯一键仍在集合中，批量仍按原序。不要将旧版保存的整数当作新字符串读取，改用可识别的版本化保存值，旧位置仅在可核对同一身份时采用，不能证明时不自动播。无需迁移媒体或历史列表。

将访问身份与详情请求身份分开。同次访问的可保存状态只含选集标识及已消费的播放标识，容器绑定来源、目标、当前用户及访问轮次，不随同一账号验证时间变化而重复消费。内容、流和评论仍按当前有效性及验证版本失效后重读。不要将签名地址、列表或会话凭据写入恢复状态。真正离开再进入、用户改选另一集才产生新的播放意图。

“我的”以 `(ownerUid, valid, verifiedAt, target, detailVersion)` 隔离加载和结果，渲染前核当前身份。切号或退出时同步清空旧 searchReturnTarget、target、详情/错误、评论、个人页选择及本地筛选；旧返回值在读取时还要验证所属用户，不能只依赖稍后运行的 Effect。已提交公共关键词按原规则在新身份下重查。列表页脚在有 next、无错误、不忙且未本地筛选时接入现有加载动作，优先级先于“暂无”。不改筛选期自动暂停。

### 阶段三　按真实会话寿命治理缓存

影视每类以 `(category, accountKey, version)` 标记条件读取，账号变更先让旧列表不可见并停用读取，再清旧条件和错误。仅在可见且条件与当前键一致时提交一次 reset，旧 finally 不得覆盖新 loading。原筛选仅在新条件仍允许时沿用，失效项明确提示重新选择。切分类、隐藏和同账号重入仍复用同代条件。

五栏先用 V86-09 证实远页释放。若可复现，在现有五栏固定边界内由宿主持有访问集合，Pager 保留访问过的组合，未访问页只放空容器，按当前页与滑动目标激活必要呈现。可先对照 `beyondViewportPageCount = BiliTab.entries.size - 1` 配合访问门控，隐藏内容复用 BiliRetainedPage 停测量和语义，继续由 LocalIsCurrentScreen 控制读请求。检查跨页拖动、隐藏焦点与内存，不能用直接预载五栏替代。若没有释放证据，不调整布局窗口。栏目仍只有原控制器，离开模块立即释放。`apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiApi.kt:124-140` 的签名材料缓存不持列表，本单不清理或另建其缓存。

## 6. 兼容性、风险与红线核对表

| 红线 | 保持项与停止条件 |
| --- | --- |
| R48-01、05 | 自有 0.1.0/1、com.kiyori、Gradle 命名空间 com.ai.assistance.operit、旧 BilibiliBangumi 与 BilibiliLibrary 路由、toolbox.bilibili 及历史偏好、AIDL/JNI、Parcelable、ToolPkg/MCP 与 API 协议冻结。发现接口或安装身份变化撤整单 |
| R48-02、03 | BilibiliAccountRepository 唯一持账号，列表由各控制器发布，PlayerSession 和 BrowserDownloadManager 各管实际动作。只读官方展示，禁加收藏写入、自动重试、换线、游客替代或推测已播放。取消传播，提示脱敏，旧回调无发布权 |
| R48-04、06 | reader 不依赖 app，Nightmare 原命名空间与执行器、webtoapp:shell 独立壳、WebToApp 上游和来源锁只读，terminal 只核父仓引用。ObjectBox 版本、UID 与备份、数据库和历史恢复入口全保留，不把会话快照落盘补救 |
| R48-07、08 | 不删本地输入和离线资源，不将忽略的缺失组件记为产品问题；许可证、双语 README、历史记录与旧验收原义冻结。只交既有行为纠偏，不新增栏目或功能 |
| R48-09、10 | 仅在后续另获验证授权的离线环境使用合成数据。无联网、无真实账号、无设备旁证、无夸大通过。先核全路径写锁再按依赖倒序撤销，停用新提交分支后再撤状态和解析 |

## 7. 防退化制度与自动化守卫设计

- 在 86-A 的本地拦截器中只按路径及合成参数返回内存 JSON，未知路径、非读取方法或真实网络出口立即失败。目录请求校 up_mid，明细校 media_id、pn，记录投影只保留匿名键和页序。BiliLibraryTest 已有拦截器位置为 `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliLibraryTest.kt:52-63`，不要启动 LiveTest。
- 86-B 用协程虚拟时钟和可控挂起的假 fetch，按“提交、隐藏、换代、反序释放、显式重试”逐步断言 items、next、loading、error、自动暂停与调用次数。正例同 offset 带新评论，反例同 offset 且仅重复；刷新失败再重试必须从首页读取。`apps/android/src/test/java/com/kiyori/platform/bilibili/BiliCommentsTest.kt:105-133,148-165` 及 `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliBrowseTest.kt:41-93` 可保留为对照。
- 86-D 参照 `apps/android/src/test/java/com/kiyori/feature/bilibili/MediaCardPresentationTest.kt:31-40` 的 Robolectric 与 Compose 规则。由 86-C 给现有内部内容函数提取只接收投影和事件回调的测试入口，注入合成账号代、假详情和只记录键的队列接收端。用状态恢复测试器重建、控制窗口高度并记录每次可见模型的归属；不能只断言最终一帧。禁止实例化真实账号仓库或播放器服务。
- 变更解析、分页、详情或栏目保留范围时，按下表运行对应类的离线集合，漏发现方法、夹具触网、回退到真实服务或未执行均不得记为通过。模块切栏保留和进程重建重新请求分别断言，避免用永久缓存掩盖重建问题。

## 8. 后续实测与 `verification_pending` 清单

均未执行。以下命令仅供后续已获授权、具备本机 Android 输入、已缓存 Gradle 和必要 Robolectric SDK 的离线环境使用。产品根执行，隔离外网，假 API 和假接收端必须先就位。注明“增例”表示类已存在、指定新分支尚无完整用例；“拟建”表示整类当前不存在。

| 编号 | 状态 | 前提与追踪 | 建议命令 | 样本、通过及失败标准 |
| --- | --- | --- | --- | --- |
| V86-01 | verification_pending | F86-01 / 86-A、C，增例，合成详情 | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliLibraryTest"` | A 仅 P1，B 有 P2，A 请求 P2、P999；再测 A 合法 P2、空 A、缺 EP、指定 EP。通过需合法选择与 Referer 一致，越界保留 A 首项，空 A 或指定 EP 缺失不启动。跨投稿或错误 EP 入队失败 |
| V86-02 | verification_pending | F86-02 / 86-C、D，拟建，恢复与假队列 | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCatalogSessionTest.restoreSelection*"` | 选乙后交换甲乙，删除乙，评论返回与同 UID 验证更新，最后手选甲。通过为重排仍乙，删除明确要求重选，已播不重放，手选有效目标一次。旧下标错选、无入口或重复启动失败 |
| V86-03 | verification_pending | F86-03 / 86-C、D，拟建，双身份假状态流 | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCatalogSessionTest.accountReturn*"` | 甲详情→搜索→乙或退出→返回，延后甲的成功和失败；同账号不切换作对照。通过为前者不展示或请求甲目标，后者回原来源，公共词重查。任一帧跨代详情或旧错误覆盖失败 |
| V86-04 | verification_pending | F86-04 / 86-A、B、C、D，增例及拟建，高视口 | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliLibraryTest" --tests "*BiliCatalogSessionTest.folderPaging*"` | 收藏目录 9、内容首批空且有后页、次页单条、后页失败再重试；本地筛选。通过需手动可续、过滤不自动读、重试同页且不发写请求。判全空、跨夹或自动连读失败 |
| V86-05 | verification_pending | F86-04 / 86-A、B、C、D，增例及拟建，假搜索 | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliVideoSearchTest" --tests "*BiliCatalogSessionTest.searchPaging*"` | 区分原数组空、原批仅非视频、仅一条、次页全重复、新词先到。通过需原空终止，其余有后页时可显式继续，重复页自动暂停，旧词不发布。伪造结果、漏页或连发失败 |
| V86-06 | verification_pending | F86-05 / 86-A、B，增例，主区与回复分别执行 | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCommentsTest" --tests "*BiliLibraryTest"` | 已知 12 后刷新缺数、零、关区、普通追加缺数与网络失败。通过依次未知、0、只显关闭、沿用 12、保留快照可重试。回复串根、错误吞没或关区仍报 12 失败 |
| V86-07 | verification_pending | F86-06 / 86-D，拟建，条件读取可挂起 | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCatalogSessionTest.cinemaAccount*"` | 甲条件读取中换乙，分别迟到成功和失败，隐藏一类后再打开。通过为乙只消费合法新条件，隐藏不加载，旧任务不改 loading。旧条件重置新列表或双发首页失败 |
| V86-08 | verification_pending | F86-07 / 86-A、B，增例，先核三元字段契约 | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliLibraryTest.history*"` | 正 max 同时间、仅业务变化，重复三元组、回环、同时间不同 EP。通过为合法变化只前进一步，重复或环停止，异 EP 分离，同记录去重。漏页、重复消费或误合并失败，未核协议不得放行 |
| V86-09 | verification_pending | F86-08 / 86-D，拟建并对照既有控制器，用假读取计数 | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCatalogSessionTest.tabRetention*" --tests "*BiliBrowseTest"` | 推荐第 3 页→我的→影视选条件→推荐→影视，另做相邻页、下载覆盖、模块退出。通过为同会话位置和条件保持，无重复首页，后台无新增，退出释放。跨栏丢页、隐藏抢操作或跨模块残留失败 |
| V86-10 | verification_pending | F86-01、02 / 86-C、D，已有分组类加拟建 UI | `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliEpisodeRangeTest" --tests "*BiliCatalogSessionTest.partSheet*"` | 0、1、49、50、51、101 集，跨组搜索、组内反选、倒序、取消和确认。通过为各键恰属一组，取消不改当前集，确认后队列仍按原序且 cid 正确。越组改选、重复键或按显示序入队失败 |

### 可核验源码摘录

#### F86-01 · biliUgcParts 合并当前视频与合集

`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:122-124`

```kotlin
    }
    return (current + collection).filter { it.cid > 0 && it.aid > 0 && it.bvid.isNotBlank() }.distinctBy { it.key }
}
```

完整队列允许不同投稿的相同页号共存。校验选择时先限定当前投稿，不能把合集从播放队列删掉。

#### F86-01 · biliSelectedPart 的查找范围

`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:147-150`

```kotlin
    val episode = parseBangumiReference(input)?.takeIf { it.episode }?.id
    if (episode != null) return parts.indexOfFirst { it.epId == episode }.coerceAtLeast(0)
    val page = Regex("[?&]p=([1-9][0-9]*)(?:[&#]|$)").find(input)?.groupValues?.get(1)?.toIntOrNull() ?: 1
    return parts.indexOfFirst { it.page == page }.coerceAtLeast(0)
```

分 P 查找只比较 page，找不到才会回到零。A 缺 P2、B 有 P2 时能命中 B，单视频越界测试不能防止这种错选。

#### F86-02 · BiliDetailContent 的 partIndex

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt:55-56`

```kotlin
    var partIndex by rememberSaveable { mutableIntStateOf(detail.selectedPart) }
    val part = detail.parts.getOrNull(partIndex)
```

保存的整数直接下标取值。以重排后仍解析至同一键为判据，越界时不能宣告整季没有分集。

#### F86-02 · BiliResourceScreen 的 stateKey

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliResourceScreen.kt:40-42`

```kotlin
    val saved = rememberSaveableStateHolder()
    val stateKey = "$currentTarget:${account?.uid}:${account?.verifiedAt}"
    DisposableEffect(stateKey) { onDispose { saved.removeState(stateKey) } }
```

验证版本变化会移除原详情容器。数据必须重取，但同次访问已消费的播放意图不能因此复活。

#### F86-02 · BiliDetailContent 的 automaticallyPlayedPart

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt:99-102`

```kotlin
            if (automaticallyPlayedPart != part.key) {
                val video = result.video.firstOrNull { it.key == videoKey }
                if (video != null) {
                    automaticallyPlayedPart = part.key
```

已有按键避免重放的检查。验收需跨容器变更观察触发次数，并保留主动改选的触发。

#### F86-03 · BiliLibraryScreen 的 ownerUid 切换

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:124-127`

```kotlin
        val uid = account?.takeIf { it.valid }?.uid ?: 0
        if (ownerUid != -1L && uid != ownerUid) { target = ""; savedShelf = ""; savedFolder = 0 }
        ownerUid = uid
        controller.account(uid, account?.verifiedAt ?: 0)
```

显式清空了目标和个人列表入口，未同时清除搜索的返回目标。验证换号和退出两条分支。

#### F86-03 · BiliLibraryScreen.back 的 searchReturnTarget

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:150-153`

```kotlin
            commentsPart != null -> commentsPart = null
            target.isNotBlank() -> { target = ""; detail = null }
            searching -> { searching = false; target = searchReturnTarget; searchReturnTarget = ""; focus.clearFocus() }
            state.folder != null -> openShelf(BiliShelf.FOLDERS)
```

搜索返回会把先前保存的字符串重新赋给 target。旧用户选过的目标不能在新身份下自动恢复。

#### F86-04 · BiliLibraryApi.page 收藏夹明细

`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:35-38`

```kotlin
        if (folderId > 0) {
            val data = api.get("/x/v3/fav/resource/list", paging + mapOf("media_id" to "$folderId", "platform" to "web")).getJSONObject("data")
            return BiliPage(data.optJSONArray("medias").objects().map(::biliArchive),
                if (data.optBoolean("has_more")) cursor.copy(page = cursor.page + 1) else null)
```

只读明细按 has_more 产生后页，medias 无可见项时仍可能存在 next。验收入口的可达性和原游标重试。

#### F86-04 · BiliLibraryScreen 的 libraryNearEnd

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:101-105`

```kotlin
    val libraryNearEnd by remember { derivedStateOf {
        val layout = libraryGridState.layoutInfo
        (libraryGridState.firstVisibleItemIndex > 0 || libraryGridState.firstVisibleItemScrollOffset > 0) &&
            layout.totalItemsCount > 0 && (layout.visibleItemsInfo.lastOrNull()?.index ?: -1) >= layout.totalItemsCount - 6
    } }
```

第一项和偏移都为零就不会触发近底条件。首批不足一屏时必须验证既有继续加载动作是否可达。

#### F86-04 · parseBiliVideoSearch 的 hasNext

`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:102-106`

```kotlin
    val items = data.optJSONArray("result").objects().filter { it.text("type").let { type -> type.isBlank() || type == "video" } }
        .map(::biliArchive).filter { it.target.isNotBlank() }.distinctBy { it.key }
    val pages = data.optInt("numPages")
    val hasNext = if (pages > 0) page < pages else page * data.optInt("pagesize", 20).coerceAtLeast(1) < data.optInt("numResults")
    return BiliPage(items, if (hasNext && items.isNotEmpty()) BiliCursor(page + 1) else null)
```

这里以过滤后的集合决定是否保留下一页。原始空数组与原始非空但无支持类型应分别构造样本。

#### F86-05 · BiliLibraryApi.comments 的关闭提示

`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:14-17`

```kotlin
        } catch (error: BangumiException) {
            if (error.apiCode == 12002) return BiliCommentPage(emptyList(), notice = "该视频的评论区已关闭")
            throw error
        }
```

关区被转为带提示的普通空页，没有新总数。测试需区别普通失败、真实零和关闭。

#### F86-05 · BiliCommentsController.load 的 total 合并

`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliCommentsController.kt:70-73`

```kotlin
                mutable.value = BiliCommentsState(merged, page.total ?: previous.total,
                    if (paginationError != null) null else page.next, page.notice, loaded = true,
                    paginationError = paginationError, autoPaused = page.next != null && merged.size == base.size,
                    firstPageRevision = if (refresh || !previous.loaded) ++revision else previous.firstPageRevision)
```

这里对刷新和追加均可能保留旧 total。新首屏缺计数时不应沿用旧标题。

#### F86-06 · BiliCinemaCategory 的条件请求

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt:131-136`

```kotlin
    LaunchedEffect(active, version) {
        if (!active || filters.isNotEmpty()) return@LaunchedEffect
        loading = true; filterError = null
        try {
            filters = api.conditions(category)
            selected = filters.associate { it.field to it.values.first().first }
```

条件读取只以活跃状态和重试版本为键，已有条件还会阻止再取。要覆盖账号切换时未结束的旧请求。

#### F86-06 · BiliCinemaCategory 的 accountKey

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt:126-130`

```kotlin
    LaunchedEffect(accountKey) {
        // 即使后台账号变化也清掉旧内容，但将新请求延迟到该分类再次可见。
        val params = selected
        controller.reset { api.cinema(category, it, params) }
    }
```

账号切换对卡片控制器有重置保护，但读入的仍是当时 selected。只断言旧卡片没有回写会漏掉旧条件。

#### F86-07 · BiliLibraryApi.page 的历史游标

`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:68-70`

```kotlin
                val c = data.optJSONObject("cursor")
                val next = c?.let { BiliCursor(cursor.page + 1, it.optLong("max"), it.optLong("view_at"), it.text("business")) }
                BiliPage(items, next?.takeIf { raw.isNotEmpty() && (it.max != cursor.max || it.viewAt != cursor.viewAt) && it.max > 0 })
```

游标承载 business，判断前进时只比较另外两项。仅业务变化是否有效要先由协议确认。

#### F86-07 · BiliLibraryApi.page 的历史条目键

`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:60-64`

```kotlin
                        "archive" -> h.text("bvid").ifBlank { "av${h.optLong("oid")}" }
                        "pgc" -> "ep${h.optLong("epid")}"
                        else -> ""
                    }
                    BiliItem("${h.text("business")}:${h.optLong("oid")}:${item.optLong("view_at")}", item.text("title"),
```

番剧目标使用 epid，条目键未包含它。同一时间、同一 oid 对应不同 EP 的样本可检验误合并，不能据此断言线上已有碰撞。

#### F86-08 · BiliHubScreen 的 beyondViewportPageCount

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliHubScreen.kt:153-158`

```kotlin
                            userScrollEnabled = showBar,
                            beyondViewportPageCount = 1,
                            key = { index -> BiliTab.entries[index].name },
                        ) { pageIndex ->
                            val tab = BiliTab.entries[pageIndex]
                            val isCurrentTab = pagerState.currentPage == pageIndex
```

相邻额外布局一页且有稳定栏目键。这两项不保证最远页的普通组合状态常驻，需用远距离跳转对照。

#### F86-08 · BiliFeedScreen 的 home 和 search

`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliFeedScreen.kt:43-45`

```kotlin
    val home = remember { BiliBrowseController<BiliItem>(scope, { it.key }) }
    val search = remember { BiliBrowseController<BiliItem>(scope, { it.key }) }
    var loaded by remember { mutableStateOf(false) }
```

两个列表控制器随内容组合创建。仅在组合被释放时才会失去该实例，判据是返回前后是否发生无意的首页请求。
