---
id: "58"
wave: 11
title: "漫画跨章加载、双页布局与阅读位置"
category: "阅读器内容与会话一致性"
scope: ["libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/", "libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaReaderSessionModels.kt", "libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/", "libraries/reader/app/src/main/java/io/legado/app/help/coil/", "libraries/reader/app/src/main/java/io/legado/app/model/localBook/", "libraries/reader/app/src/main/java/io/legado/app/help/book/", "libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/", "libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/", "docs/doc-src/contracts/legado_md3_reading.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-d-dsh-ui-gaps"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 8
  p2: 2
verification_pending_items: 11
---

# 58 漫画跨章加载、双页布局与阅读位置

[范围](#scope) · [链路](#trace) · [诊断](#cause) · [发现](#findings) · [工单](#orders) · [红线](#limits) · [守卫](#guards) · [待验](#pending) · [摘录](#evidence)

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

目标是从指定书籍到重新打开，核对读者看到的原图与记录的章页是否一致。首要问题是尚未取得真实页数就写入末页占位数，以及刷新已就绪章节时先撤页面、随后没有加载任务。均可由现行分支推导，设备上的发生频率、停留时长和实际历史记录受损情况未知。只读审计完成，未执行任何构建或验证命令。

两库 main 对应页首 HEAD。按 `CONTEXT.md:69,136-144`、`docs/doc-src/contracts/legado_md3_reading.md:14-21,72-83,175`、`docs/TODO/legado_md3_reading/index.md:155-167,276`，阅读进程持有书籍位置，漫画沿用 main + comic。以产品根 `rg -n 'MangaReaderSession|MangaChapterPageLoader|LocalMangaLoader|buildMangaSpreads|MangaWebtoonRow|VisiblePageChanged|PromoteVisibleChapter|durChapterPos' libraries/reader/app/src` 反向核对调用者和测试，再按下表固定清单用 PowerShell UTF-8 读取各文件、计物理行与行首忽略缩进后的 `@Test`。分母按职责选定，13 份生产文件均追相关分支，6 份测试核对名称与关键断言。未逐行审无关页面绘制、翻译结果、解码器、所有书源规则、系统文档提供方和其他测试，计数不代表执行覆盖率。

**去重。** 对照总索引、46 的 G 表、48 的 R48-01 至 10、50 高优组和路径表，检索六个指定符号及漫画关键词。旧 A 的 `10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:46,90`、`work/20261226-blueprint-a-subprocesses/blueprint.md:142-149,803-805` 覆盖阅读隔离、交互和卡片清单，D 的 `work/20261226-blueprint-d-ui-gaps/blueprint.md:78-82` 是样式、详情和筛选，按 RA3 交 W074。B、C、E 与 Wave 0 未定位相同章页判据。02 的 R27 是导航测试隔离，F02-06、09 / G015、018 补充 W090 验收，P2 不强配高优 W。24 的 751-754 行与 34 的 3164-3169 行是文件索引。F21-04 / G164 / W025 的目录事务追加漫画仓库 95-97、105-113 两处样本，F24-04 / G188 / W031 管 ACache，F35-01 / G271 / W007 管共享客户端。上述问题不另计。

51、52 的正文字符和翻页不适用原图索引。53 第 65 行已区分归档导入和目录可达性，本篇核从已有 Book 重开与释放。54 管规则，55 第 63 行已列离线网关，56 的 F56-02、04 负责同步决议，本篇接收既有候选并核本地页号。59 管翻译和缓存，本文仅追阅读页面、原图动作和 VM 交接。

<a id="trace"></a>

## 2. 现状量化画像与热点分布

| 分层 | 文件与物理行 | 关键检查 |
| --- | --- | --- |
| 会话与两类源 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt` 447、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt` 129、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt` 86 | 有序命令、章令牌、本地和在线页序 |
| 阅读投影 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt` 1515、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt` 98、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaWebtoonRow.kt` 143 | 以上六个指定文件共 2418 行，查真实页、双页和分段 |
| 持久化与动作 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt` 269、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderActionRepository.kt` 260、`libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaReaderSessionModels.kt` 154 | 开书、进度、刷新、状态类型 |
| 入口与交互 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderRouteScreen.kt` 350、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt` 2493、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderInteraction.kt` 376、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderContract.kt` 420 | 总计 6740 行。其中 Screen 与 VM 合计 4008 行，重点核对各端接受的是何种索引 |
| 会话、本地与导航测试 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/DefaultMangaReaderSessionTest.kt` 389 行 12 例、`libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/LocalMangaLoaderTest.kt` 43 行 1 例、`libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderViewModelNavigationTest.kt` 405 行 10 例 | 前者 26-110、185-299 验旧书拒收、重试、双向提升与越界。目录测试 13 起直接调用加载器，导航 260-275 预置 300 页 |
| 视口测试 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderScreenLayoutTest.kt` 541 行 12 例、`libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderInteractionTest.kt` 819 行 50 例、`libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaWebtoonRowTest.kt` 156 行 8 例 | 6 文件共 2353 行、93 个注解。覆盖 300 页前插、拆图、配对与手势，未见从未就绪末页写库到重开的联验 |

### 2.1 书籍、章节与原图

`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:1200-1229` 按书键获取 VM，外部目录返回传 index、position。`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderRouteScreen.kt:114-118,208-241,329-339` 转初始化、暂停和目录选择。`libraries/reader/app/src/main/java/io/legado/app/di/appModule.kt:461-472` 为每次创建提供独立仓库与会话，状态调度器为 Default，加载为 IO。VM 的 369-384 对相同 Initialize 去重。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:62-152` 补详情、建目录，按模拟或实际章数限制初始章号，原进度只先限非负。

- 本地。`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:293,384-407,444-466` 既有目录和含图片归档均可形成图片书。`libraries/reader/app/src/main/java/io/legado/app/constant/AppPattern.kt:48` 包括 ZIP、CBZ、RAR、7z，专用加载器只明确接 ZIP、CBZ、目录。其他普通文件走通用分派，`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:134-156` 未命中专用格式时进入 TextFile。未推定 RAR、7z 图片书已可读，也不新增格式。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt:24-63,87-109` 自然排序，以父路径分组，根用书名，若每组均一图则合一章，读时重新按章下标取组。空图抛错。分组来源改变时需防旧目录下标指向不同组。
- 在线。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt:24-48,72-84` 先按书键和章号取驻留结果，再走 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:883-903` 缓存，缺失才凭来源与下一章地址取内容。`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:352-359` 将图转绝对地址，连续相同地址才合并，A、A、B、A 得 A、B、A 三个零基索引。非卷空图报错，空卷合法。命中缓存不证明成功解码，也不能据此改变旧书图序。
- 会话。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:57-80,148-201,278-328` 单个命令循环处理，换书取消加载；同书外部已改章时不抢写旧页。`libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaReaderSessionModels.kt:42-84` 校验会话、修订和书键，章结果按距当前 -1、0、1 入槽。当前章 Ready 后再裁页。`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:613-725` 异步查源后重核整个快照，滑动中推迟结构替换，按章页找锚点；`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderInteraction.kt:53-81` 先按键、再按章页重定位未完请求。旧回调另受 navigationId 检查。

### 2.2 三类预取与跨章

| 分支 | 边界与反证 |
| --- | --- |
| 相邻元数据 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:106-116,232-255,342-356` 前五页触发上一章，末五页触发下一章，方向计数大于零才提前加载。数量为零仍可由 WAITING 卡或隐藏提示下的边界手势按需取邻章。提升保留刚离开的内容，清另一端。`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:248-263,920-927,1255-1260,1559-1565` 分别有入口 |
| 自动整章离线 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:118-127,1449-1452` 方向数量来自共享阅读设置。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:258-276` 先向后再向前，过滤越界并核令牌。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:155-165` 本地退出，在线 ReadPreload 交旧队列。关闭自动离线不等于关掉邻章元数据 |
| 原图数据 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:473-516` 漫画 preDownloadCount 非正时清队列，正值按 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderInteraction.kt:228-232,271-299` 优先最近 12 页，然后相邻两端各最多 8 页，再排当前章其余页。`libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaPrefetchRequests.kt:27-69` 两个后台任务、失败记本轮已处理，显式重试修订重新准备。条漫可跟页脚预取，不据此提交阅读位置 |

### 2.3 布局和保存的坐标

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:329-343,1160-1177,1281-1287,1339-1345,2491-2493` 仅左右翻用 spread。横屏自动模式要求宽大于高，反向排列由右翻与 doublePageInvert 异或决定，滑动反向只看右翻。`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt:43-92` 两张同章窄图才配对。五页从零起普通为 [0,1] [2,3] [4]，封面单显或错位为 [0] [1,2] [3,4]，两开关同时开也只留一次首图。四页留封面后 3 落单。宽图比例大于 1，拆分优先于封面，两个半幅共享同一原图下标。新尺寸到达等停滑，优先保留左右半幅键。垂直分页 1500-1584 直接按 item 和实测键定位。

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaWebtoonRow.kt:43-58,92-143` 长条按可表示高度和三倍缩放预留分段，所有段映射回同一 item，偏移按段起点转换。`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:843-904,944-988` 匹配实测行键、等滚动终止或确认程序目标。`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderInteraction.kt:145-171` 当前章仍在屏取本章最后可见页，离屏后向后取首张、向前取末张，过渡卡仍可见则推迟提升。画面重排不会单独被记为滚动。原图页内像素、双页槽和半幅键均未进入历史格式。

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1257-1316` 按顺序送提升、可见页，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:135-142,371-397,436-445` 普通可见页首写后按 3000 毫秒节流，暂停和关闭主动写。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:176-189,195-214,257-264` 写 durChapterIndex、durChapterPos、时间和可查标题，暂停按开关同步。重新打开读取 120-141 行，约定是章内原图索引，不是展示页数、列表下标或正文字符。

<a id="cause"></a>

## 3. 制度性与根因诊断

**书键与资源寿命。** F58-01 的 lastReadBook 查询要求文本位，`libraries/reader/app/src/main/java/io/legado/app/constant/BookType.kt:21,36` 将其与图片位分开。给定失效的显式书键 A、最近读过正文 B，查询可拿到 B，若 B 无图则加载失败；即使失败，状态已绑定 B，暂停路径仍可能改动 B 的阅读时间或位置。没有最近书则明确失败。F58-02 的文件存在探测会返回真实流，`libraries/reader/app/src/main/java/io/legado/app/help/book/BookExtensions.kt:187-197` 只关闭内部快速探测流，后续另开的流无人接收。普通文件目录不能按文件流打开，树 URI 支持还取决于提供方，目录单元测试绕过了开书探测。F58-03 的每会话提取映射只隔离内存，同一书键与归档名在磁盘仍指向同一路径。旧会话异步关闭与新会话重开重叠时，旧清理可能删除新图。未证实该时间窗口的实际频率。

**加载和提交。** F58-04 上一章未 Ready 时取末页的请求值为 2147483647。会话先写再加载，失败、暂停或受阻时无有效末页代替。成功后只改内存，真实页回调或下一次保存才纠正；已知 300 页的导航测试仅断言命令传 299。56 的同步候选还需在同一门内验章页。VM 147 行先记原始章，session 359-368 行先应用后裁章，超范围候选会令 450-454 行拒收修正后的章，此项补给 F56-04，不另计。F58-05 在线章节为 Ready、菜单刷新、删除内容成功，RetryChapter 仍被 Ready 短路。无后续状态变化时加载遮罩持续存在；即使强行重走 load，内存命中仍早于内容读取。另有开书本身失败时 Retry 调用 requireNotNull，须回原 Open；普通 Failed 到重试有正向路径。F58-10 的 shutdown 复用普通命令异常处理，一旦 persist 或 pause 抛非取消异常，循环捕获后继续等，关闭命令的后续资源释放不再执行。正常关闭亦先释放才取消加载，需处理晚到任务。

**展示和导航。** F58-06 对 [2,3] 请求 3，首个有效回调选 3，VM 清请求后观察结果退到 2。若再次从停稳布局发出回调，2 会替代 3 并参与节流写。左右互换不改变逻辑首项，切至单页才容易看到差异。F58-07 在宽图第一半按音量下一页，PageStep 按原图查找下一项，会越过第二半；逆行进入拆图也总取第一个包含项。手势可逐半滑动，重排保键无法补回按键目标。F58-08 长按单独封面、落单尾页、横屏选项下的竖屏或条漫，未传同屏伙伴时仍可按同章邻页补一张，只有再点整幅动作才影响输出，单图操作不受影响。F58-09 显式目录跳到无图卷名，Ready 变 ChapterEdge。Pager 跳过非图，条漫强制上报也拒绝非图；显式门闩仍在等待本章 Page。向邻章滑动时又被门闩拒绝。再次显式选择其他章可绕开，不能推论所有导航失效。

<a id="findings"></a>

## 4. 发现清单（Findings）

| 编号 | 等级 | 位置与符号 | 触发与影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F58-01` | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:62-72,120-141` openBook，`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:827-828` lastReadBook | 显式键找不到时可能绑定另一本文本书并参与暂停写入 | 无键和指定键未命中共用 Elvis 分支 | 低 | 显式失败，保留无键历史入口 |
| `F58-02` | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:70-72,266-269` localBookExists，`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:93-116` getBookInputStream，`libraries/reader/app/src/main/java/io/legado/app/utils/UriExtensions.kt:223-237` inputStream | 目录可能在专用加载前被拒，成功开文件则探测流未确定关闭 | 文件探测套用目录，丢弃流只取成功位 | 中 | 保持现有授权和历史 URI，不扫其他目录 |
| `F58-03` | P2 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt:58-72,118-122` extract 与 close，`libraries/reader/app/src/main/java/io/legado/app/utils/ArchiveUtils.kt:103-109` getCacheFolderFileDoc | 同书两个会话交叠时旧 close 可能删掉新会话图；异常退出后同址余件也需核对 | 磁盘根按书键，删除责任按实例 | 中 | 只清本次拥有且不再使用的派生文件 |
| `F58-04` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1215-1224` openRelativeChapter，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:204-219,309-317` moveTo、chapterLoaded，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:176-185` persistProgress | 上章未就绪时末页占位数先入库，失败、退出或暂停可保留非页值 | 请求目标兼作可提交值 | 高 | 原进度单位、旧库和既有显式确认不变 |
| `F58-05` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:264-272,730-739` RefreshChapter，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderActionRepository.kt:129-134` invalidateChapter，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:278-289,330-340` retryChapter，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt:29-32` load | 已就绪章刷新先清显示并尝试删缓存，随后无新任务，可能长期停在加载层 | 刷新误用失败重试，驻留与内容失效脱节 | 高 | 离线旧件保留，不重复支付或发送 |
| `F58-06` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:1218-1254` HorizontalMangaPager，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1299-1315` updateVisibleItem | 滑杆、重开或跳页落在第二张时，清请求后的同屏回调可把进度改到第一张 | 无请求时首槽覆盖已确认焦点 | 中 | 不写展示组号，保留右翻与反转 |
| `F58-07` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt:53-66` buildMangaSpreads，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1226-1242` requestPageStep，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:1272-1279` HorizontalMangaPager | 宽图拆分后点击、音量或自动步进可能漏半幅，章尾可提前换章 | 两个展示目标共用同一 item，定位总取首个 | 中 | 半幅仅属本次视口，历史仍按原图 |
| `F58-08` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:343-353,1109-1118,1165-1175` findSpreadCompanion，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderSheets.kt:236-255` hasSpread | 无同屏搭档时仍可能提供双图保存、分享、复制并夹入邻图 | 用设置值和列表邻接猜测实测槽位 | 中 | 不默补邻图，不改变单图动作或外发授权 |
| `F58-09` | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt:36-46` load，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:489-497,1264-1285,1313-1315` updateVisibleItem，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:855-863,1262-1264,1566-1568` | 目录进入空卷后没有 Page 完成显式定位，后续滑入相邻页仍被拒 | 卷名有合法终态，导航只承认可见原图 | 中 | 保留卷名，不伪造图片、页数和进度 |
| `F58-10` | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:57-74,405-414,432-446` shutdown，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:784-786` onCleared | 关闭保存或暂停抛错时释放与取消可被跳过，旧加载或资源滞留 | 清理排在可失败操作之后，未先排空加载 | 中 | 单一会话释放，保留失败证据，不重发未知提交 |

<a id="orders"></a>

## 5. 分阶段打磨与重构方案

以下均为拟议，零新增入口。每行唯一写手，阶段按 A/B → C/D → E 顺序集成，跨阶段接口用同一候选提交联验，未接齐不发布。各阶段只在下列文件落地，测试名带“拟建”的文件尚不存在。

| 阶段与主单 | 唯一负责人及独占文件 | 落地与回滚 | 映射 |
| --- | --- | --- | --- |
| 一 · 58-A | 漫画数据仓库维护者。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/gateway/MangaReaderDataGateway.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/MangaReaderOpenTest.kt` | 分开显式与无键查询，按 B 的分类检查可读性，文件流 use 关闭。接纳 56 的明确结果，持久化只消费 C 已验证位置。撤仓库接线时停止未确认写，保留原书 | F58-01、02、04、05 → V58-01、02、04、05、11 |
| 一 · 58-B | 漫画源维护者。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderActionRepository.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/LocalMangaLoaderTest.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/MangaChapterRefreshTest.kt` | 统一文件、单文档与树目录分类，树只从已有目录授权识别。每次提取分配实例私有临时子目录，按书串行，完成后发布目录快照；close 只移除自身已排空子目录。在线刷新按旧章令牌跳过驻留，取回有效页再更替，失败保留旧件并显错。回退取消候选，不清共享根 | F58-02、03、05、10 → V58-02、03、05、10 |
| 二 · 58-C | 漫画会话维护者。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaReaderSessionModels.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/DefaultMangaReaderSessionTest.kt` | 章目标与可写位置分离，串行受理刷新和关闭，资源先排空再释放。回退撤未决目标和调度变化，旧进度只读核验 | F58-04、05、09、10 → V58-04、05、09、10、11 |
| 二 · 58-D | 阅读 VM 维护者。`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderContract.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaPositionCommitTest.kt` | 唯一翻页与动作入口。按书、导航代次和实测身份验收定位，刷新、开书重试、失败章重试分流。撤意图时同步撤 E 消费端，拒过期动作 | F58-04 至 09 → V58-04 至 09、11 |
| 三 · 58-E | 阅读视口维护者。`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderInteraction.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt`、`libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderInteractionTest.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaViewportCommitTest.kt` | 提交实测焦点、拆分页与卷名回执。保留原 Webtoon 行键和 resize 算法。回退按 E、D、C、B/A 倒序，未消费回执作废 | F58-06 至 09 → V58-06 至 09、11 |

**一，确认书和来源。** 指定非空键只查该书，缺失返回原 no_book；仅原有无键调用可用原查询。目录按原 URI 或 File 形态检查可列举性，普通 content 文档不得直接当树解析。B 记录提取完成前后的本地来源版本，目录重扫章组不匹配走既有重建或明确失败，不冒用旧标题。W025 负责目录事务设计，A 在本文件内接同一事务边界。B 将显式刷新与普通缓存读取分开，不能仅移除 Ready 条件。`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:957-964` 当前会尝试删除新旧章文件；不在成功取得替换前调用破坏性失效，不改 53 持有的文件。若既有在线取得路径不能保证失败保留旧件，先由原缓存维护者验证替换边界，未证实前不放行该分支。

**二，提交条件。** C 接收 `目标(书, 修订, 章, 指定原图或末页)`。同书同代 Ready 且非空才把末页解析为 lastIndex，历史越界按原逻辑仅作内存定位，实际显示后再提交。保存函数只读上次确认值，加载中或失败时不得把占位目标作为新位置提交。远端候选先验来源、实际章界和页界，超界不安装门闩，不用裁剪值覆盖旧记录。空卷用已测卷名完成导航，不写假页。保留同书外部目录已提交的权威选择。刷新需冻结调用时的书、章与修订，尚未打开时重试原初始化请求，明确刷新进入新修订而普通恢复不重复请求。关闭先停止入队、取消并等待本会话加载和预取、排空展示观察，再尝试保存、结束记录、释放各资源，任一步失败都走独立 finally 并报告脱敏类别；未确认保存不能触发新上传，传播取消。不得同步阻塞主线程。

**三，交互判据。** D 把现有 PageStep 委托 E 按已测 spread 顺序找上一个或下一个真实槽组，跳过卡片，窗口无目标才请求跨章。目标带原图键、可选半幅和导航代次。焦点优先级为本次请求、同组仍在的已确认项、首次进入新组的逻辑首项。翻向反转重新排序，尺寸晚到沿用可匹配半幅，切到单页或条漫仍以原图定位。卷名回执只接同代同章实测 ChapterEdge，排除 loading、failed、过渡卡。单双页长按只取已测同组的真实伙伴，执行时重验两键，伙伴失效则拒绝整幅动作，不能缩成单图执行。

**写锁。** 50 未给上述漫画生产文件分配同名高优主单。W003 独占选测器，W090 保留分池，02/R27 既有测试只读，W074 保留旧交互范围。56 的同步空值决议只交 A，D 接本地确认。59 的 VM、Screen 集成分别汇入 D、E，不另改翻译仓库和路由。若后继出现同文件分配，以旧写手合并差异并保留双验收。回滚不写反向远端记录，不覆盖既有历史和同名本地书。

<a id="limits"></a>

## 6. 兼容性、风险与红线核对表

| 约束 | 本题执行和停止条件 |
| --- | --- |
| R48-01、04、05 | 固定自有 0.1.0/1、库 0.1.0、com.kiyori、com.ai.assistance.operit 与 io.legado.app 身份、历史路由、AIDL/JNI 和协议。reader 不依赖 app。Nightmare 原命名空间与执行器、独立 webtoapp:shell、WebToApp 上游及来源锁只读，终端只核父仓引用。有差异整批退回 |
| R48-02、03、06 | 单会话持状态，原书库持事实。不建第二套进度、不改数据库、偏好和备份格式，保留 ObjectBox 版本、模型 UID 和备份。旧数据范围异常要核原图，拒绝猜测、静默换书、自动重发及清库 |
| R48-07、08 | 离线章节与本地归档不因刷新或失败被清空。保留受保护输入、许可、双语 README、上游归属及历史证据，本机忽略输入缺失不记问题。诊断不输出真实地址、图像、内容和凭据 |
| R48-09、10 | 不改 CI、来源锁或冻结批次。生成物、真机、远端结论须分别核验。原始测试未命中、样本不完整或写权重叠则停止放行 |

<a id="guards"></a>

## 7. 防退化制度与自动化守卫设计

1. 58-A/B/C 的替身网关只记录合成书标识、修订、章、原图数、写入值、资源领取释放次序。用可控挂起点排列 A 晚于 B、上一章晚于暂停、释放晚于重开、存储抛错。断言每笔新写都有同书同代有效页且无末页占位数，旧令牌不得发布或清新实例目录。取消、失败和明确空卷分别建样。
2. 58-D/E 将 1、2、4、5 页与首图单显、错位、左右翻、反转、横竖屏交叉。先独立列出期望展示顺序，再比手势、音量、点击和自动前进的实际槽键序列；每个原图一次，拆图恰两半，空卷零张。加入已确认第二槽清请求、前插 300 页、比例晚到、旧 navigationId 和仅页脚改变的负例。每一步同时核命令、实测键、数据库重开，不能只截最终画面。
3. 真实入口为 `:reader:testDebugUnitTest`。独立核对测试 XML 中类名、方法和失败数，空集、全部跳过、重复套件或不一致视为缺证。定向通过不能替代无过滤运行。未来由原测试维护者接入既有门禁，不新增脚本或并行分池规则。

<a id="pending"></a>

## 8. 后续实测与 `verification_pending` 清单

均未执行。前提是后续获准使用匹配 HEAD 的 Android 开发环境、Gradle Wrapper、JDK、SDK 和 reader 依赖，在产品根串行执行。下列拟建类和新增场景当前不存在。只用合成图片、隔离数据库与本地替身，不访问真实书源、账号或系统分享目标。

| 编号 | 状态 | 前提、对应与建议命令 | 样本和通过、失败标准 |
| --- | --- | --- | --- |
| V58-01 | verification_pending | F58-01，A 拟建开书替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaReaderOpenTest"` | 显式 A 存在、A 缺而文本 B 存在、无键。命中 A 或按原无键契约处理，显式缺失只报错。触碰 B 的进度失败 |
| V58-02 | verification_pending | F58-02，A/B 拟建可计数流及目录替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalMangaLoaderTest" --tests "*MangaReaderOpenTest"` | 文件、树、单文档、无权目录、2 与 10 自然顺序。有效来源页序正确，拒权显错，每次开流均关闭，混用目录与文件失败 |
| V58-03 | verification_pending | F58-03，B 扩展现有目录套件，拟建解压替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalMangaLoaderTest"` | 同书双实例、新实例读图时旧实例退出、同址减页和提取中断。新图完整且无旧尾页，跨根删除或残件入页失败 |
| V58-04 | verification_pending | F58-04，A/C/D 拟建写入轨迹。`.\gradlew.bat :reader:testDebugUnitTest --tests "*DefaultMangaReaderSessionTest" --tests "*MangaPositionCommitTest"` | 上一章 300 页已知、未知、失败、暂停后晚到。成功重开 299，失败保留上一有效值。任何中间写入最大整数、错章或过界失败 |
| V58-05 | verification_pending | F58-05，A/B/C/D 拟建两层缓存替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaChapterRefreshTest" --tests "*DefaultMangaReaderSessionTest"` | Ready 刷新换图、Failed 重试、开书失败重试、刷新期间切书。每次有效刷新仅一轮，新图或明确错误结束遮罩。旧章回填、离线件丢失或无任务却等待失败 |
| V58-06 | verification_pending | F58-06，D/E 拟建 Compose 和 VM 联验。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaViewportCommitTest" --tests "*MangaPositionCommitTest"` | [2,3] 请求 3，停稳清请求，反转、切单页并重开。仍是 3，通过实际翻动才改变，自动写 2 失败 |
| V58-07 | verification_pending | F58-07，D/E 拟建步进样本。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaReaderInteractionTest" --tests "*MangaViewportCommitTest"` | 宽封面、章中和章末宽图、奇数尾图，左右翻加反转。正反步进与滑动顺序相同，跨章前两半均可达。漏半、重复、按半幅写进度失败 |
| V58-08 | verification_pending | F58-08，D/E 拟建动作替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaPositionCommitTest"` | 普通双图、单封面、尾图、竖屏横屏限定、条漫、动作前重排。仅真实两槽可按显示顺序交付两图，未显示邻图或失效后仍交付失败 |
| V58-09 | verification_pending | F58-09，C/D/E 拟建卷名实测键。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaViewportCommitTest" --tests "*MangaReaderScreenLayoutTest"` | 目录选空卷，邻章迟到，横翻、竖翻、长条有无间隔。卷名可退出且邻页能提升。占位被当真页、空卷卡住或过渡卡误提升失败 |
| V58-10 | verification_pending | F58-10，B/C 扩展关闭故障替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*DefaultMangaReaderSessionTest"` | 延迟加载后关闭，分别让保存、暂停、释放出错并重复 close。各资源恰好结算、失败可追踪，残活任务、晚写和自动补传失败 |
| V58-11 | verification_pending | F58-04、06、09，A/C/D/E 接齐及 56 补证后。`.\gradlew.bat :reader:testDebugUnitTest --no-daemon` | 无过滤复核 XML。线上替身和本地章各做前插 300 页、长条分段转双页、清请求重开；过界同步候选不得装门闩。匹配原图且无误写通过，零命中、跨章错位或旧回调覆盖失败。真实设备旋转、SAF 及离线重启仍须另取现场证据 |

<a id="evidence"></a>


### 可核验源码摘录

#### F58-01 · openBook 的显式书键

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:67-69`

```kotlin
        val book = bookUrl?.takeIf(String::isNotEmpty)?.let(database.bookDao::getBook)
            ?: database.bookDao.lastReadBook
            ?: throw NoStackTraceException(application.getString(R.string.no_book))
```

指定键查询返回空也会走第二行。需与原先未传书键的入口分开判定。

#### F58-01 · BookDao.lastReadBook

`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:827-828`

```kotlin
    @get:Query("SELECT * FROM books where type & ${BookType.text} > 0 ORDER BY durChapterTime DESC limit 1")
    val lastReadBook: Book?
```

最近记录只要求文本位，不能证明就是传入的漫画。用既有正文记录作负例。

#### F58-02 · localBookExists

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:266-268`

```kotlin
    private fun localBookExists(book: Book): Boolean = runCatching {
        LocalBook.getBookInputStream(book)
    }.isSuccess
```

此处只保留成功位，未关闭成功返回的流。目录和文件的可用性应分别验证。

#### F58-03 · LocalMangaLoader.extract

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt:66-69`

```kotlin
    private fun extract(book: Book): File {
        val base = File(cacheRoot, MD5Utils.md5Encode16(book.bookUrl)).apply { mkdirs() }
        extractedRoots += base
        val files = ArchiveUtils.deCompress(book.bookUrl, base.path) { path ->
```

缓存基目录由书键派生。两个加载器同时打开同一归档时，它们各自登记同一基目录。

#### F58-03 · LocalMangaLoader.close

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt:118-121`

```kotlin
    override fun close() {
        extractedRoots.forEach { it.deleteRecursively() }
        extractedRoots.clear()
        extractedBooks.clear()
```

关闭遍历实例记录的整个目录集合。应能证明每个删除目标只归当前已结束的使用者。

#### F58-04 · openRelativeChapter

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1215-1220`

```kotlin
    private fun openRelativeChapter(direction: Int) {
        val targetChapter = readerSession.state.value.chapterIndex + direction
        val targetPage = if (direction < 0) {
            (readerSession.state.value.previousChapter as? MangaChapterState.Ready)?.chapter?.pages?.lastIndex
                ?: Int.MAX_VALUE
        } else {
```

上一章未就绪才产生特殊值。已知 300 页时直接取 299，两条路径都要验。

#### F58-04 · moveTo

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:215-218`

```kotlin
            nextChapter = MangaChapterState.Empty,
        )
        if (persist) persistProgress()
        loadWindow(chapterIndex)
```

持久化排在发起加载之前。下界限制无法消除正的末页占位值，验收要核中间写入。

#### F58-05 · RefreshChapter

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:266-271`

```kotlin
                launchAction {
                    showLoading()
                    invalidateCurrentChapter()
                    readerSession.execute(
                        MangaSessionCommand.RetryChapter(readerSession.state.value.chapterIndex)
                    )
```

刷新先撤画面并失效缓存，再走重试。此处要验证的是原本已就绪的章节。

#### F58-05 · loadChapter 的 Ready 分支

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:281-286`

```kotlin
        when (state.chapterStateAt(chapterIndex)) {
            is MangaChapterState.Loading,
            is MangaChapterState.Ready -> return
            MangaChapterState.Empty,
            is MangaChapterState.Failed -> Unit
            null -> return
```

已就绪与加载中均提前返回。普通失败章可重试，不能用该正例替刷新背书。

#### F58-05 · MangaChapterPageLoader.load

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt:29-32`

```kotlin
        val key = ChapterKey(book.bookUrl, chapter.index)
        retainedChapters[key]?.let { return it.content }
        val content = BookHelp.getContent(book, chapter)
            ?: RemoteChapterContentLoader(application, database).load(book, chapter)
```

驻留项判断先于磁盘读取，刷新需同时校验内存版本。

#### F58-06 · HorizontalMangaPager 的 itemIndex

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:1224-1226`

```kotlin
            val indices = spread?.itemIndices.orEmpty()
            val itemIndex = reader.scrollRequest?.itemIndex?.takeIf { it in indices }
                ?: indices.firstOrNull()
```

请求清除后未再读取本组中已确认的第二项。测试应等待快照再次收集，再切回单页核对。

#### F58-06 · updateVisibleItem 的 scrollRequest

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1305-1309`

```kotlin
                currentPage = item.pageIndex,
                pageCount = item.pageCount,
                scrollRequest = it.scrollRequest?.takeUnless { request ->
                    request.itemIndex == itemIndex
                },
```

写入当前页和清请求发生在同一次更新。收到下一次同组停稳回调时不能退回组首。

#### F58-07 · buildMangaSpreads 的 slice

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt:59-63`

```kotlin
            slices.forEach { slice ->
                result += MangaPageSpread(
                    key = "spread:${first.key}:$slice",
                    slots = listOf(MangaPageSlot(index, slice)).toImmutableList(),
                )
```

不同半幅有独立键，但原图下标相同。方向变化只改变展示次序。

#### F58-07 · HorizontalMangaPager 的 spreadIndex

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:1272-1277`

```kotlin
    LaunchedEffect(state.scrollRequest?.id, spreads) {
        state.scrollRequest?.let {
            val spreadIndex = spreads.indexOfFirst { spread -> it.itemIndex in spread }
            if (spreadIndex >= 0) {
                if (it.animated) pagerState.animateScrollToPage(spreadIndex)
                else pagerState.scrollToPage(spreadIndex)
```

仅按原图定位时，两个半幅中总是首先匹配前一项。逐步导航需要在当前布局中区别两者。

#### F58-08 · findSpreadCompanion

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1167-1172`

```kotlin
        if (state.settings.doublePageMode == 0) return null
        val pages = state.pages.filterIsInstance<MangaReaderItemUi.Page>()
        val index = pages.indexOfFirst { it.key == key }
        val selected = pages.getOrNull(index) ?: return null
        pages.getOrNull(index + 1)?.takeIf { it.chapterIndex == selected.chapterIndex }
            ?.let { return it.key to false }
```

配置非零后按过滤列表推断下一页，并未证明它属于屏上同组。核对单封面和横屏限定下的竖屏。

#### F58-09 · chapterItems 的空卷分支

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:489-494`

```kotlin
        fun chapterItems(chapter: io.legado.app.domain.model.manga.MangaChapterContent) =
            if (chapter.isVolume && chapter.pages.isEmpty()) {
                listOf(
                    MangaReaderItemUi.ChapterEdge(
                        key = "volume:${chapter.chapterIndex}",
                        message = chapter.chapterTitle,
```

合法无图卷名投影为边缘项，无法产生本章原图回执。占位、过渡卡与真实卷名须分开。

#### F58-09 · updateVisibleItem 的显式章条件

`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1282-1285`

```kotlin
        if (!acceptsMangaVisibleItem(requestedItemIndex, itemIndex)) return
        if (pendingExplicitChapterIndex != null &&
            item.chapterIndex != readerSession.state.value.chapterIndex
        ) return
```

显式目标仍在等待时会拒绝异章可见页。确认卷名后才允许后续正常跨章。

#### F58-10 · shutdown

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:439-444`

```kotlin
        persistProgress()
        _state.value.book?.let {
            withContext(ioDispatcher) { dataGateway.pause(it.bookUrl, it.inBookshelf) }
        }
        withContext(ioDispatcher) { dataGateway.releaseAllChapterResources() }
        commands.close()
```

保存和暂停都在资源释放之前。逐步注入异常，确认清理不会被提前退出截断。
