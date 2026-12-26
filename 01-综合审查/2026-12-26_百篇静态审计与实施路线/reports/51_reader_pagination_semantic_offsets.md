---
id: "51"
wave: 11
title: "阅读分页、字符边界与语义位置回读"
category: "内置阅读正文排版与位置一致性"
scope: ["libraries/reader/app/src/main/java/io/legado/app/feature/reader/", "libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt", "libraries/reader/app/src/main/java/io/legado/app/help/book/", "libraries/reader/app/src/main/java/io/legado/app/data/repository/", "libraries/reader/app/src/main/java/io/legado/app/domain/usecase/", "libraries/reader/app/src/main/java/io/legado/app/ui/book/", "libraries/reader/app/src/test/java/io/legado/app/", "docs/doc-src/contracts/legado_md3_reading.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-d-dsh-ui-gaps", "20261226-wave0-deadcode-arch-docs"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 3
verification_pending_items: 8
---

# 51 阅读分页、字符边界与语义位置回读

[边界](#scope) · [逐层索引](#trace) · [根因](#causes) · [发现](#findings) · [工单](#orders) · [红线](#rules) · [守卫](#guards) · [待验](#pending) · [摘录](#evidence)

同一章内，搜索结果中的第几个词、画布上第几个字形、书签里的第几个 UTF-16 单元，有时会指向三个不同的位置。优先处理净化改变命中次序、标题切段、跨章选区写入和重定位漏掉重叠候选。普通换栏保留字符位置已有明确实现与测试，本篇不建议更换分页器。

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

只读核对两个 main 的上述 HEAD。产品根为 `F:\Project\Kiyori`，报告根为 `F:\Project\Kiyori-Reports`。截至本次静态阅读，没有编译、运行测试或连接设备。产品 `AGENTS.md:9-13`、`CONTEXT.md:69` 与 `docs/doc-src/contracts/legado_md3_reading.md:14-21,72-82` 规定，MD3 拥有阅读进度、排版与书签，文档工作台通过只读输入交接，双方位置独立。所有例子均为合成输入。

**复核方法。** 由 `settings.gradle.kts:35,52-54` 追到 `:reader`。在产品根对 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/` 与对应 `src/test/java` 树用 `git ls-files` 取跟踪 Kotlin 文件，以目录紧邻 `core/` 的 layout、navigation、selection、semantic、source 为本次子集，排除 transition 下同名 layout。用 `rg -c "^"` 计含空行的物理行，用 `rg -n` 查定义、构造、引用、测试，再逆查 UI 入口、清洗与落库。六个指定文件均核对，按调用链抽看其余文件，未逐行审计全树。排除动画与翻页提交仲裁（第 52 篇）、语音播放时序、书源网络与文档排版性能。没有把测试定义或注释当成生产调用。

| 先前证据 | 已覆盖范围和本次增量 |
| --- | --- |
| 报告库 `03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:647-662`，`10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:133-150`，`work/20261226-blueprint-d-ui-gaps/blueprint.md:78-82` | R02-02 等与 RA3 检查样式菜单、大字及控件。按 48 的 R48-10 并入原归属。本次检查选择设置之后的正文、标题投影与回读。 |
| 第 46 篇 F11-03/G083、F11-05/G085、F14-01/G105、F32-04/G245 | 播放滑杆、消息复制按钮、书架 Pager 与文档工作台的重复测量分别已有结论。W074 持有滑杆与书架。这里核对同 APK 阅读模块的内容偏移，不重计上述条目。 |
| 报告库 `04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md:270-272`，`work/20261226-wave0-arch-deadcode-docs/plan.md:1832-1833,1841-1842` | SIZE-01 与第 39 篇 M26/M29 已提出按职责拆分。第 34 篇登记数值操作。未把体量或 Int 运算本身计为发现。第 08 篇 F08-05/G060 和第 13 篇 F13-05/G101 涉及同一控制器，系统栏及反馈另验。 |
| 第 50 篇 W025、W072、W073、W074，F21-04/G164 | W025 的目录事务保持独立，W072 唯一集成控制器，W073 持有路由屏幕。本篇只给分页与位置契约，接线不另起控制器写者。第 48 篇 R48-01 至 R48-10 继续生效。 |

<a id="trace"></a>

## 2. 现状量化画像与热点分布

生产 core 共 **78** 个 Kotlin 文件，五目录共 **22** 个。测试 core 共 **70** 个 Kotlin 文件，同口径 **32** 个。余下 56 个生产、38 个测试文件不纳入分母内的五目录分析。对五目录内 15 个测试文件抽查断言或用例名，`rg -c "@Test"` 合计 200 个匹配行，另 17 个未纳入该计数。仓外输入、字体、设备渲染、执行结果和覆盖率均未知。

| 子目录 | 生产 / 测试文件 | 六个重点文件行数 | 现场职责与反证 |
| --- | ---: | --- | --- |
| layout | 6 / 16 | ReaderPaginator.kt 1,075，ChineseLineBreaker.kt 283 | 生产走逐块 session。批量入口还用于 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/HighlightRuleEditSheet.kt:1158` 的预览。 |
| navigation | 3 / 3 | ReaderChapterPaginationSnapshot.kt 22 | 快照为整章页首表。流出期间另有就绪判据。 |
| selection | 7 / 8 | ReaderSearchMatcher.kt 113，ReaderSelectionCoordinates.kt 28 | Matcher 在主控制器被调用。全库 Kotlin 查 ReaderSelectionCoordinateMapper.find，仅测例直接调用，不能将其改动当作画布修复。 |
| semantic | 2 / 2 | ReaderSemanticLocation.kt 41 | 偏移合法性与文本身份分别检查。代理对检查不覆盖所有显示簇。 |
| source | 4 / 3 | 无指定计行文件 | 重建标题块，生成正文与投影。以上六文件共 1,562 行。 |

15 个测试以类名去掉 Test 后缀列出，便于重算。layout 为 ReaderPaginator、ChineseLineBreaker、ReaderLayoutMath、ReaderDoublePage、ReaderSingleImage（42、29、2、5、11）。navigation 为 ReaderPageNavigator、ReaderChapterPaginationSnapshot、ReaderPartialPagePolicy（32、2、18）。selection 为 ReaderSelection、ReaderSelectionCoordinates、ReaderSelectionLifecyclePolicy、ReaderSearchMatcher（28、2、3、14）。semantic 为 ReaderSemanticContract、ReaderSemanticConsumers（7、1）。source 为 ReaderTitleSegmentation（4）。另查数据层与域层测试，不混入 200。

### 从输入到可交互页面

1. **读取与清洗。** `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:1489-1518,1720-1738,1753-1789` 取得本地或缓存正文，缺失走原装载路径，当前章错误可见。普通正文以 includeTitle=false 处理。`libraries/reader/app/src/main/java/io/legado/app/help/book/ContentProcessor.kt:164-176,192-215,226-287,325-380` 依设置去重标题、重分段、简繁转换、净化并执行已有文本处理。可选呈现映射与文本本身分离。`libraries/reader/app/src/main/java/io/legado/app/help/book/MixedContentSegments.kt:98-112` 的 plain 按 LF 分段，修剪两端，丢弃空段，给保留段加配置缩进。不能将空白处的原始文件下标直接写成阅读位置。
2. **正文和标题。** `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderChapterSource.kt:92-105,150-185,190-234` 让标题独立，普通段末加 LF，图片占 U+FFFC 一个单元，启用适配的独立 [newpage] 不占字符，显式 HTML 用平台解析结果。多角色分配可注入有长度的文本，BGM 仅挂视觉元素。`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/semantic/ReaderSemanticContract.kt:9-21,56-59` 跳过标题验证，无法替标题切段担保。
3. **测量、断行和分页。** `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1662-1698` 启动章节作业。`libraries/reader/app/src/main/java/io/legado/app/feature/reader/legacy/LegacyReaderChapterPaginator.kt:160-169,262-297,312-352,398` 使用本次样式重新分标题、构造 session、accept 后 finish。`libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/AndroidReaderTextShaper.kt:83-86,99-104` 清测量字距，再按 TextPaint 宽度成簇。`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ReaderChapterBlockMeasurer.kt:348-363,404-415` 以簇的 UTF-16 长度前移。空白零宽与 ZWJ 等按 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ReaderLayoutMath.kt:6-21` 分组，宽度推得的簇未承诺等同全部 Unicode 字素。
4. **字宽与栏位。** `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ChineseLineBreaker.kt:71-99,173-195,206-211` 分记字符起点与簇起点，词首和标点可回退。`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ReaderPaginator.kt:75-81,492-501,601-651,716-724,818-832` 取 lineClusterStarts 细化断行，按字宽、命中字距和簇间距算自然宽，行放不下才换栏，保留 item.chapterPosition。每栏扣左右 padding。`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ReaderColumnMode.kt:6-13` 允许显式双栏滚动，按横屏自动选择时排除滚动。
5. **选择和发布。** `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:707-710,753,776` 把窗口和外部选区交给 Canvas。真实长按与拖动走 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1166,1248-1294,1472`。独立的 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelectionCoordinates.kt:13-27` 按非空列长度累进，`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSelectionCoordinatesTest.kt:9-23` 有双单元映射与行间空隙测试。未发现该 mapper 接管画布。

### 逐层索引样本

固定普通纯文本、无缩进、无替换与简繁转换、不重分段、标题另显为“题”。下列区间均为左闭右开 UTF-16，写作转义的 CR、LF 和组合音标各占一单元。宽度为注入夹具值，用于手工推导。

| 层 | 输入或结果 | 逐项位置及判据 |
| --- | --- | --- |
| BookHelp 返回值 | `甲😀e\u0301\r\n\r\n乙` | 甲 [0,1)，😀 [1,3)，e [3,4)，音标 [4,5)，CRLF [5,7)，空段 CRLF [7,9)，乙 [9,10)。 |
| plain 清洗 | 二段 `甲😀e\u0301`、`乙` | 先去行尾 CR，中间空段不入列表。输入 parser 时两段局部起点均为 0。单独向 parser 传空串仍会在 229–230 行加 LF，不能据此推断普通空段必保留。 |
| 正文语义串 | `甲😀e\u0301\n乙\n` | 长度 8。两段 [0,6)、[6,8)，乙到 6，段末分别 5、7。偏移 2 落在代理对内，clampOffset 得 1。偏移 4 是合法 UTF-16 边界。 |
| 搜索文档 | `题\n甲😀e\u0301\n乙` | 搜索源去末尾 LF，乙到 8。回读重扫时末尾另有 LF。普通查“乙”扣前缀 2 得正文 6，查“题”保留标题域 0。跨标题与正文分隔符的整段匹配被拒绝。 |
| 第一段测量 | 宽数组 [10,20,0,10,0] | 得“甲”“😀”“é”三簇，起点 0、1、3。无字距且行宽 30 时，字符行界 [0,3,5] 对应簇界 [0,2,3]。查音标 [4,5) 只交叠第三簇，见 F51-03。 |
| 单栏与双栏 | 每栏可放一行，栏宽 30，零 padding 与段距 | 30 宽单栏页首 [0,3,6]。60 宽双栏首屏容纳前两行，页首 [0,6]。正文 3 从单栏第 2 页移至双栏第 1 页右侧，乙仍在 6。按此几何末页的可见尾界是 7，正文长度为 8，末尾 LF 没有字形。 |
| 选区与书签 | 选 😀 到乙 | 首簇起点 1，末簇起点 6，selectedText 按段补一个 LF。纯正文得到 `😀e\u0301\n乙`，与正文 [1,7) 相等。视觉换行不增加字符。正文前若各加一个全角缩进，乙变为 8，不能沿用无缩进的旧 6。 |

反例取 `甲<img src="x">乙`。按上述解析普通段为 `甲\uFFFC乙\n`，乙为 2。若中间有图且两文字仍属同一排版段，纯 Text 拼接会得到“甲乙”。因此复制所得文本未必可作严格正文证据，此差异纳入 F51-04 的写入守卫。样本未声称图片装载成功。

<a id="causes"></a>

## 3. 制度性与根因诊断

**命中身份有两个阶段。** `libraries/reader/app/src/main/java/io/legado/app/ui/book/searchContent/SearchContentScreen.kt:206-207,347` 有净化切换及点选。`libraries/reader/app/src/main/java/io/legado/app/ui/book/searchContent/SearchContentViewModel.kt:89-90,230-235,279-293` 默认未恢复时关闭搜索替换，传原查询与结果序号。`libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt:135-147,216-237,254-310,313-354` 遇修订变化可取消，普通匹配区分大小写，正则忽略零宽，摘要避切代理对。它通过 `libraries/reader/app/src/main/java/io/legado/app/help/book/SemanticChapterBridge.kt:25-43` 生成搜索正文。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:529-541` 和 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:883-893,2407-2413` 送回选中项。缓存检验的是检索时的设置，无法证明点击时画布的第 N 项还是原目标。

**选区的精度高于单章书签。** `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelection.kt:25-66,114-140,202-249` 能记两章、两域、正反方向，以可用文字元素重建显示文本。书签实体却只有一个定位点。普通页书签另走 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookmarkDelegate.kt:98-129,141-169`，查询页区间，保存 durChapterPos。控制器 466–475 行按来源哈希检查页上下文，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:211-264` 可直接从 canonicalBody 取片段，已比逐字拼装稳健。菜单选段未获得同等校验。

**回读与重排。** 书内目录经 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:905-917`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:267-278,978-980,1558-1562,2240-2241` 委托核验与开章。校验见 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookmarkNavigateDelegate.kt:56-81,144-198`，只读本地已有内容，优先匹配、再定位，未决才确认。进度由 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:320-322,341,797-803,1253-1274,1899-1919` 载入、按正文校限、在 saveRead 路径落库。updateReadingPosition 单独调用只改变内存与发布快照。不能由错选一帧推定数据库已永久写错。

**分页保护覆盖不均。** `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1060-1086,1104-1115,1425-1455,1728-1747,1764-1788,1828-1847` 用代际、作业身份与排版环境隔离旧页，环境变化清页表，流出章和全占位章不进整章快照，完整提交再按阅读位置定位。快照由 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:628-641,681-697` 合并，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderChapterPaginationSnapshot.kt:9-21` 以最后一个不大于位置的页首查页。此规则适合已完成的正文页表，不能表达标题页身份或证明仍在生成的尾页已覆盖目标。

<a id="findings"></a>

## 4. 发现清单（Findings）

按本篇根因计 P0 为 0、P1 为 4、P2 为 3。P1 涉及内容标识、字符完整性或持久化意图。P2 受字体或就绪时序影响，或仅表现为定位到错误的可见页。没有直接阻断证据。

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F51-01` | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt:263-278,292-307` searchChapter，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcher.kt:30-43,72-96` find，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1256-1279` resolveSearchNavigation | 净化新增或删除同词，点击可跳到另一处原有同词，更新内存进度并形成真选区 | 把检索串的命中序号当成另一份文本的稳定身份 | 高 | 涉及原有搜索开关及历史位置语义 |
| `F51-02` | P1 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentation.kt:10-36` blocks 与 split，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1253-1276` searchTitle | 固定距离可断在代理对中间。分段后标题搜索可高亮或复制相邻字 | 切段未保留原字符串合法边界与来源区间 | 中 | 保护样式偏好及标题、正文双坐标 |
| `F51-03` | P2 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:3153-3158` isSearchResult，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelection.kt:59-66,114-138` contains | 命中从组合簇内部起时，颜色指示与手柄、菜单取词可能不同 | 一个按区间相交，一个只查元素起点 | 中 | 保留搜索精确范围及复制合同 |
| `F51-04` | P1 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1270-1291` 选区拖动，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:619-635,2103-2110,2135-2146` composeSelectionBookmark | 滚动跨章选择后保存，可能把跨章文段与另一章的位置配成单条书签。反向拖动还会混合两章的章号与位置 | 可显示的选区被当成能由单一正文锚点表示的选区 | 高 | 单章历史书签与笔记格式冻结 |
| `F51-05` | P1 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCase.kt:12-30` locate，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookmarkNavigateDelegate.kt:71-80,100-108` | 旧偏移失效后，重叠候选漏计，可能绕过原有歧义确认 | 重定位的唯一性使用非重叠枚举 | 低 | 复用确认，禁止静默替代 |
| `F51-06` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1277-1286` bodyPosition，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:136-144,275-289` pageStart | 标题独页且正文起点也为 0 时，查标题选中正文页。改变栏数后可再次错页 | 标题定位被压成正文位置 0 | 中 | 不改进度格式或快照约定 |
| `F51-07` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1277-1290,1838-1847` resolveSearchNavigation 与 applyDirectReaderPaginationBatch，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:147-160,182-188` | 目标未排到时搜索或邻章完成可发布当前章的临时尾页，菜单也可能只对空窗口投递一次 | 将同章存在页等同于目标就绪 | 中 | 保留作业代际及唯一窗口发布者 |

### F51-01　同词的次序何时失效

取无标题、无缩进、无其他处理的章“甲猫乙猫丙猫”。搜索替换关，普通搜索“猫”的零基序号 1 指向 3。阅读替换开且书上规则把“甲猫”换为“甲犬”，得到“甲犬乙猫丙猫\n”。检索时的第二处仍在 3，重扫却先得到 5，直达位置的核验根本不会执行。根因可由 `libraries/reader/app/src/main/java/io/legado/app/help/book/ContentProcessor.kt:164-176,278-310` 与阅读默认参数复核。反例是只在正文开头添加非匹配文本时，序号优先确能避开旧下标，`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcherTest.kt:65-79` 正在保护这种情形。不得改成一律优先旧下标。

正则也要对齐完整输入。例如未净化的“猫”查 `^猫$`，阅读规则在后面补“尾”，重扫当前全文失配后若给首字符子串单独做 matches，锚定条件又能成立。此时直接下标路径也无法证明当前全文仍有该命中。保留原正则预算、零宽排除和大小写语义，不能在 Main 重复整章匹配。

### F51-02　标题的文字和显示段是两套下标

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TypographyTabs.kt:548-574` 可选模式 1，滑杆允许 1 至 20。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadConfigUpdateDelegate.kt:798-800` 传入设置，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/legacy/LegacyReaderPaginationStyleFactory.kt:103-107` 捕获进排版样式。固定 2 对“甲😀乙”切点落在 [1,3) 内，第一段末尾仅高代理，第二段仅低代理开头。下游按块分别整形，无法在分段之后重组。此结论由字符串运算即可推得，设备是否显示缺字未测。固定 2 对“甲e\u0301乙”同样会分离基字与音标。

若标题改为“甲乙丙丁”，相同设置得到“甲乙”和“丙丁”。`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentationTest.kt:32-40,49-58` 明确第二段从 3 开始、正文不变。检索“丁”在未分段标题为 3，在显示标题为 4，传入 3 恰好选中“丙”。即使标题与正文同页、全文完全没有净化，也会错位。分隔符模式还会 trim，不能只按段数加一。

### F51-03　元素着色与真实选区的判据不同

复用第 2 章的第三簇 [3,5)，搜索单个 U+0301，所求区间 [4,5)。`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/semantic/ReaderSemanticLocation.kt:11-16` 允许 4。Canvas 查范围相交会命中，ReaderSelection.contains 因 3 小于 4 而忽略该元素。若没有其他元素，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:499-505` 无可用文字或锚点时返回 false。若查“e”，现有元素起点恰好命中，提取又会包含音标。真实宽度取决于字体和整形，不能声称所有组合字符都合成一簇。完整 😀 区间含簇起点，半代理请求已有 `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/semantic/ReaderSemanticContractTest.kt:12-33` 约束，照常拒绝。

### F51-04　正向取词与反向拖动

取滚动窗口内相邻两章，关闭标题。A 章末“尾”位置 90，B 章首“首”位置 0，两个端点分别落在这些字形上。正向保存构造 (A,90,“尾\n首”)，A 正文没有后一章字符。反向从 B 拖回 A，startChapterIndex=A、start=90，但 selection.chapterIndex=B，构造的是 (B,90,“尾\n首”)。章名又独立取自当前窗口。即使两章标题相同也无法证明该锚点。正常路径中，`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSelectionTest.kt:324-355` 支持滚动跨章、分页限制单章。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2268-2270,2310-2315` 在菜单配置为空时可达书签。ViewModel 1524 行只开编辑器，1009 行保存。用户在编辑器确认保存后才会有持久化影响。单独复制不落库。只含下一章正文时也应使用目标章节的名称，不能拿当前章标题替代。

### F51-05　两个重叠候选被压成一个

历史书签位置 8、片段“哈哈哈”、无上下文，同章改成“哈哈哈哈\n”。原位置越界，精确及包含校验均失败。重定位只查到 0，再从 3 查，漏掉 1。两候选本应都得 0 分，现在唯一最高分为 0 处，委托直接跳转。反证见 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/semantic/ReaderSemanticLocation.kt:27-34`，包含校验已从 start+1 查第二次，问题在下一级枚举。`libraries/reader/app/src/test/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCaseTest.kt:11-32` 目前覆盖有上下文的唯一候选和互不重叠的同分候选。此处应保留前后文择优，不能把全文检索列表的非重叠规则一并改掉。

### F51-06　独立标题页与正文首页同号

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/legacy/LegacyReaderChapterPaginator.kt:147-163,319-324` 选择 SINGLE_PAGE 且正文不空，在 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ReaderChapterBlockMeasurer.kt:540-553` 于末标题后生成 PageBreak。单栏下先放可见标题“卷一”，再放无缩进正文“甲”。第一页只有标题，pageStart 忽略标题返回 0，第二页“甲”本来就是 0。整章页首 [0,0]，locateOrNull 和快照 pageIndex(0) 都选末个 0。标题命中即使分段关闭也会定位到“甲”页。标题同页、正文从非零开始或不显示标题均不满足这个例子。

`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderSingleImageTest.kt:103-132` 验证独页，但手工给正文起点 3。`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigatorTest.kt:349-359` 验证标题页起点 0。需要以生产 parser 连接两者。不得一律把页首查找改成 first，否则正文 0 会落到标题页。

### F51-07　先发布、后排到目标

取同章搜索结果位置 120，当前已流出两页 [0,40)、[40,80)，后续页尚未发布。普通 `locateReadyPage` 返回 null。搜索分支检查到同章存在页就用 locate，得到第二页，尽管该页没有位置 120。另一条路径是邻章先完成，批次更新后调用 locateAfterPagination，同样未验证当前章仍在流出。两章作业可同时由 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1494-1512,1613-1639` 调度。实际错误显示时长取决于调度。当前章完成后能再定位，不能认定永久跳错。

选区流在控制器 408–409、1290 行无重放，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:841-851,881-897` 收到时尝试一次，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelectionLifecyclePolicy.kt:12-17` 重新锚定要求菜单已可见。尚未显示的菜单不能靠这条路径补发。控制器 939–974 行还会给后续窗口带上搜索着色，因此不能笼统断言高亮也永远丢失。

<a id="orders"></a>

## 5. 分阶段打磨与重构方案

以下是后续实施清单，本次没有写入产品。文件各归一单。先保留现有测试的正例，再补表中反例。涉及来源衍生代码先由阅读维护者核实本地接入范围、署名和同步方式，禁止改受锁上游。A 至 F 是本篇局部编号。

### Phase 1（低风险快赢）

| 单号与唯一负责人 | 唯一写集（产品根相对路径） | 契约和回滚 |
| --- | --- | --- |
| 51-A 阅读重定位维护者，F51-05 → V51-05 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCase.kt`、`libraries/reader/app/src/test/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCaseTest.kt` | 保留空白拒绝。枚举从上次命中起点后一个合法 UTF-16 边界继续，逐项验两端。用 regionMatches 核验前后文，避免重复复制前缀。在线保留最高分、目标及并列标志，遇更高分清并列。最终并列返回 null，走原确认。若旧正例失配，撤评分优化，保留歧义拒绝。 |
| 51-B 阅读标题排版维护者，F51-02 → V51-02、V51-06 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentation.kt`、`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentationTest.kt` | 在现有 blocks 内部先建带原始 [start,end) 和显示起点的段表。固定距离仍按原 UTF-16 计，遇簇内切点向后取本簇末端，若已到尾则不产生空段。使用当前平台字符边界并额外拒切代理对。分隔符按匹配位置切，trim 只移动保留区间，保留非法表达式现有行为。保留 blocks 签名和旧缩放，新增内部纯映射供 51-F 使用。撤消费者后撤映射，不写回用户参数。 |

### Phase 2（核心治本）

| 单号与唯一负责人 | 唯一写集（产品根相对路径） | 契约和回滚 |
| --- | --- | --- |
| 51-C 阅读全文检索维护者，F51-01 → V51-01 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcher.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/SearchContentRepositoryTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcherTest.kt` | 检索端与回读端共用构造检索串及标题范围的纯函数，保留去末 LF、空正文不附加 LF。利用现有 resultText、queryIndexInResult、matchLength 拆出命中及前后证据，在完整当前串中检查，含正则断言。序号只提名候选。文本处理不同且上下文无法确认时拒绝，不把下一处当成本次命中。保留搜索开关、快照失效和正则截止时间。若误拒正常位移，先撤新快路径，保留身份不明时拒绝。 |
| 51-D 阅读选区维护者，F51-03、F51-04 → V51-03、V51-04 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelection.kt`、`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSelectionTest.kt` | 以原查询区间和本次元素范围相交，投影出完整首末簇的交互选区，保留原查询精确范围用于命中身份。手动拖动仍以元素起点为单位。另给纯判据 singleBodyTarget(selection,source,visibleText)，只接受同章正文、完整端点、可核实的正文切片。反向按规范化起点取章，末端按最后元素起点加其长度，不能给代理对只加 1。复制接口不依赖持久化判据。撤调用后撤辅助函数，不重写现有记录。 |
| 51-E 阅读页定位维护者，F51-06、F51-07 → V51-06、V51-07 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt`、`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigatorTest.kt` | 增内部查找 readyTarget(pages,chapter,domain,range,streaming)。标题找同章 emphasized 元素覆盖映射起点的真实页，正文先走 locateReadyPage，交互选区还要求两端的实际文字可用。忽略占位，流出未达返回等待。全量结束仍无证据返回未命中。保持原 pageStart、快照、翻页索引合同。若误拒混排页，先撤 51-F 调用再撤此函数。 |

### Phase 3（接线与长尾回归）

| 单号与唯一负责人 | 唯一写集（产品根相对路径） | 契约和回滚 |
| --- | --- | --- |
| 51-F 由第 50 篇 W072 的控制器负责人合入，F51-01 至 04、06、07 → 各同号 V 及 V51-08 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt`、拟增 `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReaderSearchWindowTest.kt` | 一次集成 resolveSearchNavigation、发布和 composeSelectionBookmark。先验书章及当前输入，再映射标题、检查就绪、发布窗口与交互选区。菜单写入和快捷标注共用同一个单章校验。撤销时取消该次请求与送达等待，再按 E、D、C、B 逆序撤依赖，A 独立回退。旧进度和原有用户确认始终保留。 |

**接线细节。** 复用控制器的 pendingSearchNavigation 与 searchSelection，按同一请求从“等输入”转到“已确认目标、等本代窗口”，保留一个请求身份，不能让 openChapter 成功回调提前清掉第二阶段。身份含当前书、章、输入引用或版本、查询项和当前布局代际。昂贵匹配放到已有可取消工作范围，Main 提交前再核身份。旧输入、退出搜索、手动离开目标和下一次点选使旧请求失效。重排只重算同一合法目标的投影。发布判据如下。

1. 同源且语义字符串一致时维持原次序定位。处理链有异时先用已选结果的局部证据核准唯一候选。不得以截断摘要的两端推断全文边界。无法确认时清本次陈旧选区，复用 `libraries/reader/app/src/main/res/values/strings.xml:3990` 的 search_content_changed，不自行换词换源。跨章 openChapter 可能已将位置设为章首，保留原恢复阅读进度入口，不能声称已成功定位。
2. 标题先用 51-B 的同一份样式和段表映射，仍按 domain=Title 找页。正文标题开关和页面装饰不得重写正文偏移。目标范围跨过被删分隔符且无法完整映射时不拼成虚假的连续选段。标题页与正文页同为 0 时，只在搜索活动期间保留标题目标，退出后回归既有正文进度。
3. 搜索直接发布、输入合并刷新、同章或邻章提交后都执行同一就绪判断。若未就绪，保留现有可用窗口或原加载状态，不提交尾页和半段菜单。无活动搜索时仍准许一般阅读位置落在段间 LF。需要投递的交互选区在目标窗口可见且已有订阅后只交付一次，旧任务的回执不能消费新请求。动态着色继续复用现有规则。
4. 书签与标注写入前依规范化起点查该章 readerChapterInputFor 和标题。不可表示的跨章、跨标题或图片占位混合选段，保持复制能力，阻止错误单章草稿并复用控制器 2114–2117、2135–2145 行已有失败提示。不生成第二条书签，不截半段冒充成功。普通页面书签和历史空文本校限单独保留。

W072 同一人合并原 G101、同文件 G060 及第 52 篇的翻页接口变动，先按最新行号重定位再验各自条件。51-E 如与第 52 篇同用 ReaderPageNavigator.kt，由页定位负责人一次合并，52 提交边界样例，51 不改手势或翻页仲裁。ReaderCanvasSurface.kt 在本文只读。W025 持有 ReadBook.kt，W073 持有 ReadBookRouteScreen.kt，W074 的样式控件、W047 的分享容量均无本篇写权。若共享写集另有排期，排队合单，不以新类复制同一状态。

<a id="rules"></a>

## 6. 兼容性、风险与红线核对表

| 约束 | 实施前后必须相同的事实 | 止损 |
| --- | --- | --- |
| R48-01、04、05 | 自有 APK 0.1.0/1、自有库 0.1.0，com.kiyori、Gradle namespace、阅读包与进程身份、历史路由、兼容入口、AIDL/JNI、协议和原作者信息不变。reader 不依赖 app。Nightmare 保留原执行器和命名空间，webtoapp:shell 独立，WebToApp 上游与来源锁只读，terminal 只核父仓引用。 | 未核清来源就不改该文件。出现反向依赖或身份差异，撤接线与对应适配。 |
| R48-02、03 | 阅读唯一持有正文和进度，控制器唯一发布窗口。无新功能、备用引擎、隐式重试、静默改目标或第二个持久缓存。确认弹窗仍由原 Host 管理。 | 未知候选保留未决，旧作业仅释放自己的资源，取消照常传播。 |
| R48-06 | 现存书签、笔记、章号、chapterPos、偏好、旧库、路径、恢复记录、ObjectBox 版本与 UID 备份全保留。测试用合成历史副本。偏移仍为 UTF-16，无新哨兵、页码替代或写回式迁移。 | 验证错位即停写新派生结果，保留待确认原记录，不清库降级。 |
| R48-07、08 | 本地章节回读无需联网。保留离线能力、许可证、模型及依赖、README 双语、历史证据。忽略的本机输入缺失只记录为验证环境条件。 | 不补下载、不删输入、不更新历史结论。 |
| R48-09、10 | 仅授权环境使用可信基线验证，记录样本代号、章序、区间、状态与计数，禁记录真实正文、路径身份、查询或密钥。按规范文件路径合单。 | 证据不足维持待验，写集冲突先停该单。 |

<a id="guards"></a>

## 7. 防退化制度与自动化守卫设计

| 守卫归属 | 可自动执行的判别式 | 必须能识别的反例 |
| --- | --- | --- |
| 51-A / V51-05 | 用合成短串逐合法起点暴力求候选作为测试基准。按上下文独立评分，唯一最高才准定位。与生产枚举逐项对照。 | “哈哈哈哈”中三字有两个重叠位置。只从上次终点找的版本须失败。 |
| 51-B、C / V51-01、02 | 原输入先附按序标明的片段身份，分别做插入、删除、等长替换与标题 trim。每个可逆命中回投后取出的文字必须与原结果相符，重复同词还需核对片段身份。 | 原“丁”移至 4 却取到 3，或正则只在孤立子串成立，都要失败。 |
| 51-D / V51-03、04 | 以给定宽度数组和独立的 [start,end) 相交结果核验高亮、手柄、显示复制。持久化只接受同章且正文切片一致的结果。正反拖动结果一致。 | 组合音标有着色无手柄、反向章号混用、用半个代理作末端、跨图丢占位后仍落库均失败。 |
| 51-E、F / V51-06 至 08 | 在可控调度器依次放行当前页、邻章批次、旧任务、本代末页，记录每次窗口与菜单，不能只看最终状态。重排前后对正文逐合法可见起点比对字符身份。对标题只比标题域，整章快照只认完成章。 | 页首 [0,0] 永远取末个 0、流出尾页替代未到位置、提前投递或重复菜单、上一代恢复选区都失败。 |

`libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReadBookDomainSplitBoundaryTest.kt:25-61,91-97` 仍约束单个 Compose 正文引擎及书签保存字符偏移。文字扫描只能防止退回旧路径，不能替代上述行为断言。`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderDoublePageTest.kt:90-99` 的单栏、双栏页号不同而字符相同是应保留的正例。基线与候选用同一字体、内容、缩进和处理快照，按变更路径选择第 8 章对应 V，控制器汇合后全跑本篇八项。核对实际报告中的类名和执行数，零匹配、跳过、缺样本均不能算通过。

<a id="pending"></a>

## 8. 后续实测与 `verification_pending` 清单

以下命令全部未执行。每项均以获准的隔离开发副本、固定 JDK/SDK/Gradle、gitlink 和必要本机输入可用为前提，产品根下运行。除已列在源码中的原有断言外，各行新增边界样例均为拟建、当前不存在。V51-04 与 V51-07 引用的 ReaderSearchWindowTest 整类待建。只使用合成材料，先复核基线失败再看候选，不能将已有套件通过等同新增样例通过。

| 编号与状态 | 关联与执行前提 | 建议命令 | 样本、通过和失败判据 |
| --- | --- | --- | --- |
| `V51-01` verification_pending | F51-01，51-C/F，补齐检索与点击共用夹具 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*SearchContentRepositoryTest" --tests "*ReaderSearchMatcherTest"` | 同词三处、前项被改、非同词前缀插入、末 LF、正则全文与孤立片段。通过为确认原目标或明确拒绝歧义，纯平移仍成功。错选 5、跨域着色、正则假命中即失败。 |
| `V51-02` verification_pending | F51-02，51-B/F，补原串到显示段映射断言 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTitleSegmentationTest" --tests "*ReaderSemanticContractTest"` | 距离 2，甲😀乙、甲e 加 U+0301 再加乙、甲乙丙丁，分隔符夹空格与多行标题。无孤立代理，丁到 4，已有合法分段和正文位置不变方通过。断簇或漂移即失败。 |
| `V51-03` verification_pending | F51-03，51-D/F，补可控宽度及选区夹具 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderLayoutMathTest" --tests "*ReaderSelectionTest" --tests "*ReaderSearchMatcherTest"` | 第 2 章宽数组、音标独占宽度与零宽两组、完整及半个 😀。精确检索范围不变，交互选区按实际元素完整映射、无半代理方通过。颜色与手柄指向不同元素即失败。 |
| `V51-04` verification_pending | F51-04，51-D/F，补书签草稿及保存调用计数 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderSelectionTest" --tests "*ReadBookDomainSplitBoundaryTest" --tests "*ReaderSearchWindowTest"` | 滚动 A90 ↔ B0，下一章单独选择、同章跨栏、标题混选、图文混选。不可表示时保存零次且可复制，合法单章已确认后只保存一次、重排可回读方通过。错章或无提示截短即失败。 |
| `V51-05` verification_pending | F51-05，51-A，补重叠与同分确认样本 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*RelocateMarkingTargetUseCaseTest" --tests "*ReaderSemanticContractTest"` | 旧 8、三字片段与四个重复字，再加前后文能区分的对照。并列返回 null，唯一上下文胜者正确才通过。自动选 0 或漏唯一项均失败。 |
| `V51-06` verification_pending | F51-06，51-B/E/F，必须由真实 parser 生成起点 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderSingleImageTest" --tests "*ReaderPageNavigatorTest" --tests "*ReaderChapterPaginationSnapshotTest"` | 单图样式、显示标题、首字 0，单栏切双栏再切回。标题落标题页，正文 0 落正文页，原快照仍按正文查询才通过。任何一侧串页即失败。 |
| `V51-07` verification_pending | F51-07，51-E/F，拟建可控批次测试类与窗口观察者 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderSearchWindowTest" --tests "*ReaderPartialPagePolicyTest" --tests "*ReaderSelectionLifecyclePolicyTest"` | 目标 120，已到 80，邻章先完，后送旧任务与有效页。先不发布错误目标及半章快照，到齐只投递一次，主动退出后零补发才通过。只在最后纠正也算失败。 |
| `V51-08` verification_pending | F51-01 至 07 联验，51-F 汇合后，需另获设备许可与预置离线测试书 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderPaginatorTest" --tests "*ChineseLineBreakerTest" --tests "*ReaderDoublePageTest" --tests "*ContentProcessorSemanticIntegrationTest"`，再 `.\gradlew.bat :app:assembleDebug` | 隔离设备用已核准候选打开第 2 章样本，切字号、单/双栏和旋转，保存后退出重开，线下核对搜索、选区、书签与章内字符。普通内容各次身份相同，异常保持未决，无额外网络或数据转换才通过。误跳、空进度覆盖、旧任务抢回均失败。单纯构建不构成现场通过。 |

<a id="evidence"></a>

### 可核验源码摘录

#### F51-01 · searchChapter 的 useReplace

`libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt:267-270`

```kotlin
            includeTitle = false,
            useReplace = replaceEnabled,
            paragraphIndent = paragraphIndent,
            settings = settings,
```

检索显式使用自己的开关。阅读的 getContent 默认允许净化，书级规则生效时两份正文可能有不同数量的命中。

#### F51-01 · ReaderSearchMatcher.find 的 byOccurrence

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcher.kt:36-40`

```kotlin
        val byOccurrence = resolveByOccurrence(searchContent, query, request.isRegex, occurrence)
        if (byOccurrence != null) {
            if (!ReaderSemanticLocation.isValidOffset(searchContent, byOccurrence.first) ||
                !ReaderSemanticLocation.isValidOffset(searchContent, byOccurrence.first + byOccurrence.second)) return null
            return matchAt(byOccurrence.first, byOccurrence.second, titlePrefix.length)
```

序号存在且端点合法就返回。等长替换使原下标仍然正确时也可能在此先选错，所以要核验命中身份。

#### F51-02 · ReaderTitleSegmentation.split 的固定距离

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentation.kt:25-28`

```kotlin
    private fun split(title: String): List<String> = when (type) {
        1 -> if (distance in 1 until title.length) {
            listOf(title.take(distance), title.substring(distance))
        } else listOf(title)
```

长度条件允许切入代理对。应在原串边界上完成判定，分别整形后已经无法通过拼接显示行恢复原字符。

#### F51-02 · ReaderTitleSegmentation.blocks 的 position

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentation.kt:16-20`

```kotlin
                    chapterPosition = position,
                    isTitle = true,
                    fontSizeScale = if (index == 0) 1f else subtitleScale,
                    isSubtitle = index > 0,
                ).also { position += text.length + 1 }
```

每段在显示空间增加一个分隔单元。搜索原题的下标需经过段表转换，原始正文起点保持不动。

#### F51-03 · ReaderPage.isSearchResult

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:3156-3158`

```kotlin
    if (text.emphasized != searchIsTitle) return false
    val textEnd = text.chapterPosition + text.value.length - 1
    return text.chapterPosition <= maxOf(start, end) && textEnd >= minOf(start, end)
```

搜索着色按整个元素范围相交计算。只有字形簇的后半段命中时，这里仍能成立。

#### F51-03 · ReaderSelection.contains 的起点比较

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelection.kt:59-63`

```kotlin
    fun contains(element: ReaderElement.Text, pageChapterIndex: Int): Boolean =
        comparePosition(
            pageChapterIndex, element.emphasized, element.chapterPosition,
            startChapterIndex, startIsTitle, start,
        ) >= 0 && comparePosition(
```

若元素起点早于选区起点，第一个比较即为假。同域的完整元素投影需要在外部搜索范围转交真实选区时统一。

#### F51-04 · ReaderCanvasSurface 的 canCrossChapter

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1272-1275`

```kotlin
                                val canCrossChapter =
                                    transitionMode == ReaderTransitionMode.SCROLL
                                if (hit != null && (canCrossChapter ||
                                            hit.chapterIndex == selection.chapterIndex)
```

滚动模式放行跨章端点。应保留原拖动与复制能力，在构建单章持久记录前验证可表示性。

#### F51-04 · composeSelectionBookmark 的章号与选段

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2105-2109`

```kotlin
            ReadBook.book?.createBookMark()?.apply {
                chapterIndex = selection.chapterIndex
                chapterPos = selection.bodyStart ?: 0
                chapterName = ReadBook.readerChapterInputWindow.current?.displayTitle.orEmpty()
                bookText = selectedText
```

章号、起点、章名与文本来自不同投影。按反向跨章样本核对，不能将当前章名与另一章的规范化位置组装在一起。

#### F51-05 · RelocateMarkingTargetUseCase.occurrences

`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCase.kt:25-29`

```kotlin
        var position = content.indexOf(text)
        while (position >= 0) {
            result += position
            position = content.indexOf(text, position + text.length)
        }
```

下一次查找跳过命中长度，重叠项无机会参加唯一性评分。查找位置需严格前进，仍要覆盖合法重叠起点。

#### F51-06 · resolveSearchNavigation 的 bodyPosition

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1277-1279`

```kotlin
        searchSelection = selection
        val bodyPosition = if (match.isTitle) 0 else match.start
        ReadBook.updateReadingPosition(bodyPosition)
```

保存兼容的正文 0 可以继续沿用。选择实际可见页时仍需使用标题域及映射后的命中位置。

#### F51-06 · ReaderPageNavigator.locateOrNull

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:137-140`

```kotlin
        val chapterPages = pages.withIndex().filter { it.value.id.chapterIndex == chapterIndex }
        if (chapterPages.isEmpty()) return null
        return chapterPages.lastOrNull { pageStart(it.value) <= chapterPosition }?.index
            ?: chapterPages.first().index
```

当页首表为 [0,0] 时，第二页胜出。正文查询保留这一选择，标题查询另按已有标题元素判定。

#### F51-07 · resolveSearchNavigation 的页存在条件

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1280-1285`

```kotlin
        directReaderPages.takeIf { pages ->
            pages.any { it.id.chapterIndex == result.chapterIndex }
        }?.let { pages ->
            publishDirectReaderWindow(
                ReaderPageNavigator.locate(pages, result.chapterIndex, bodyPosition)
            )
```

这里只检查同章页存在。静态推导显示，目标超出本章已流出部分时，普通定位仍会交回临时尾页。

#### F51-07 · ReaderPageNavigator.locateReadyPage 的现有保护

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:154-159`

```kotlin
        val hasFollowingPage = pages.getOrNull(index + 1)?.id?.chapterIndex == chapterIndex
        return index.takeIf {
            !chapterStreaming || hasFollowingPage || containsChapterPosition(
                pages[index],
                chapterPosition
            )
```

本章流出尾页没有后继时需要核实正文范围。用该判据守住临时页后，仍须独立检查交互选区端点与标题域。
