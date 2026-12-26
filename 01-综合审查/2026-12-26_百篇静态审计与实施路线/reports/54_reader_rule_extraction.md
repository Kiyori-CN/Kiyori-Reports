---
id: "54"
wave: 11
title: "书源解析、链式规则与分页去重"
category: "阅读器内容与会话一致性"
scope: ["libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/", "libraries/reader/app/src/main/java/io/legado/app/model/webBook/", "libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt", "libraries/reader/app/src/test/java/io/legado/app/model/analyzeRule/", "libraries/reader/app/src/test/java/io/legado/app/model/webBook/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 2
verification_pending_items: 9
---

# 54 书源解析、链式规则与分页去重

一章正文能完整返回，仍可能夹进下一章。当前实现只在逐页追踪时比对下一章地址，一次拿到多条地址时会把它们全部交给并发分支。另一个优先修复点在校验路径，关闭正文保存仍可能提前更新同键章节的标题。两处都需要核对最终内容和写入次数，单看请求成功或解析非空会漏判。

[范围](#scope) · [量化](#map) · [根因](#cause) · [发现](#findings) · [实施](#work) · [兼容](#limits) · [守卫](#guards) · [待验](#pending) · [摘录](#extracts)

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

以页首两库 main 为准。产品路径相对 Kiyori，报告及旧施工图路径相对 Kiyori-Reports。已对照双方 AGENTS、`CONTEXT.md:69,136-144`、`docs/doc-src/contracts/legado_md3_reading.md:14-21,49-54,70-75,108-124` 与 `docs/TODO/legado_md3_reading/index.md:76-79`。阅读进程持有规则、书架和目录，保留重定位 Jsoup 和既有 Rhino 绑定。旧登录实测、导入限额和首页书源标签分页无法证明在线目录续页正确。completed 仅指静态审计完成，未运行项目、脚本、测试、构建或外网请求。

以 `git ls-files` 限定 scope 前三项的生产文件，`rg -n` 追踪 getElements、getStringList、setRuleData、setChapter、putVariable、getStrResponseAwait、mapAsync、ensureActive、update 和 checkBook，沿 WebBook 正向走到合并与写入，再从管理校验、刷新目录、调试和缓存读取调用点回查。按文件实体计数，`rg --count '^'` 含空行，`rg --count 'ensureActive\('` 仅计命中行。测试另查 reader/app 的 test 和 androidTest 两树。只使用合成标题、相对页名、虚拟响应和测试库副本设计后续验证，不读取真实书源或用户数据。

| 已核基线 | 既有归属与本次增量 |
| --- | --- |
| `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:1401-1409` 的 B04，`work/20261226-wave0-perf-apk/plan.md:364-370`，`10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:64` 与 `work/20261226-blueprint-e-perf-apk/blueprint.md:14` | 已覆盖导入读流和二维码。A 的 `work/20261226-blueprint-a-subprocesses/blueprint.md:147,700` 与 D 的 `work/20261226-blueprint-d-ui-gaps/blueprint.md:79` 为详情交互与表现。B、C 未命中本题核心路径。仅查载入书源之后的行为 |
| [16](16_structured_concurrency_and_cancellation.md) 第 83 行、[17](17_main_thread_io_runblocking_and_anr.md) 第 140 行、[20](20_battery_wakelock_fgs_and_broadcast_compliance.md) F20-08/G159 | 16 已肯定 checkOne 对父任务取消和超时的区分，17 已列工作线程桥，20 处理通知清理。G159 为 P2，50 无对应 P1 工单。这里检查结果分类和提交边界 |
| [25](25_okhttp_pooling_and_proxy_consistency.md) F25-02/G193/W007、F25-05/G196/W012，[35](35_security_components_crypto_and_log_redaction.md) F35-01/G271/W007 | 网络路由、响应交付和平台信任留原单。仅从收到响应后的基址、下页资格和状态投影取证 |
| [34](34_null_safety_exceptions_and_date_locale_audit.md) 第 3156、3493-3503、3532-3535 行及 F34-05/G266/W025，[53](53_reader_local_import_formats.md) F53-06 | 旧转换、词法命中和本地书末节已有记录。这里追到在线目录、章节实体和空样本分支。共用 RuleDataInterface 只读 |
| [46](46_synthesis_dedup_and_conflict_resolution.md) G 表、[48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 R48-10、[50](50_synthesis_execution_work_orders.md) 文件表 | 50 未列本篇四个生产写入文件。F02-06/G015 与 F02-09/G018 的分池约束接 W090 验证，测试基础设施不另立单 |

<a id="map"></a>

## 2. 现状量化画像与热点分布

| 主范围 | 文件 / 物理行 | ensureActive 命中行 | 阅读深度与热点 |
| --- | ---: | ---: | --- |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/` | 11 / 4513 | 1 | 10 个 Kotlin 文件及 1 个 Java 文件。AnalyzeUrl 1073 行，AnalyzeRule 982 行，四个 AnalyzeBy 实现合计 908 行。定位检查 CustomUrl 及 QueryTTF，未审字体解码算法 |
| `libraries/reader/app/src/main/java/io/legado/app/model/webBook/` | 6 / 1656 | 42 | WebBook 509 行。BookList、BookInfo、BookChapterList、BookContent 分别 308、184、304、265 行，RelatedBooks 86 行作取消对照 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt` | 1 / 249 | 3 | 启动、并发校验、结果回写和终态归并 |
| 合计 | 18 / 6418 | 46 | 17 个 Kotlin、1 个 Java 全部检索。16 个文件追踪相关方法，2 个仅辨识职责。显式检查次数无法换算取消延迟 |

两棵测试树合计 485 个受跟踪 Kotlin 文件，两个同名模型子目录 3 文件、10 个 `@Test`。`libraries/reader/app/src/test/java/io/legado/app/model/analyzeRule/AnalyzeRuleFastPathReproTest.kt:49-78` 的 3 例覆盖单段对象字段，`libraries/reader/app/src/test/java/io/legado/app/model/analyzeRule/AnalyzeUrlPagingTest.kt:23-47` 的 3 例覆盖页码表达式识别，`libraries/reader/app/src/test/java/io/legado/app/model/webBook/RelatedBooksTest.kt:13-65` 的 4 例覆盖关联模块。跨树直搜四个 `Book*.analyze*` 的具体入口名、`nextTocUrl`、`nextContentUrl` 与 `BookSourceCheckRepository(` 未见直接调用。边界测试中的字符串和测试说明里的类名不算调用。未统计间接执行、反射、非 Kotlin 测试与运行覆盖率。

### 四个阶段的真实调用链

| 阶段 | 输入、变量与输出 | 空值、已有保护及故障出口 |
| --- | --- | --- |
| 搜索、发现 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/WebBook.kt:50-89,107-144,158-193` 用 RuleData 传请求变量，发现传入 Book 时另建列表 RuleData。`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookList.kt:84-149,211-225` 每项从起始变量建 SearchBook，切换 ruleData 和内容，复用字段规则 | 同文件 46-79、98-109、227-288 行，缺响应抛错。搜索命中详情模式或空列表且未配模式时已有详情路径，书名空丢项，可选字段异常先检查取消。详情地址空沿用基址。`libraries/reader/app/src/main/java/io/legado/app/data/entities/SearchBook.kt:71-73,130-141` 以 bookUrl 判等并传递变量，故集合先保留首条，再按需反向 |
| 详情 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/WebBook.kt:242-285` 可用 infoHtml，否则以请求地址和响应地址分传。`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookInfo.kt:36-80,145-167` init 先取对象再换内容，只有非空且允许时覆盖已有书名作者，目录同地址才保存 tocHtml | `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:98-109` 明拒 null，故 init 的空对象与空集合不同。BookInfo 第 84-144、169-180 行区分可选字段与文件下载链接，后者缺失抛错 |
| 目录 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/WebBook.kt:303-364` 可执行更新前规则或复用 tocHtml。`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:196-237,245-270` 先以书解析下一页，再逐项绑定新章。卷头缺链接用标题加序号，普通空链接沿用 baseUrl，无标题不加入 | 同文件 123-181 行，空列表抛 TocEmptyException。未带负号先反转，再按 url 去重，按书的逆序配置决定最终反转，随后编号、格式化和回填。`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:90-97,147-157` 判等使用原始 url，下游寻址才拼基址。不能贸然更换数据库主键 |
| 正文 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/WebBook.kt:393-448` 空正文规则直接返回章节链接，合成卷头返回 tag，可复用目录 HTML。`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:62-89,214-263` 每页建解析器，绑定同一章。音视频避开 HTML 整理，子内容按类型追加文本或歌词 | 同文件 144-210 行，标题在全章替换前处理，非卷章最终空白才抛 ContentEmptyException。`libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadRepository.kt:97-106` 走默认保存。`libraries/reader/app/src/main/java/io/legado/app/model/Debug.kt:385-392` 与校验显式关闭保存。四种成功出口含义不同 |

<a id="cause"></a>

## 3. 制度性与根因诊断

### 规则类别和空值不能合并判断

`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:194-209,267-284,291-314,360-374,380-411,419-450` 有文本、文本列表、对象、对象列表四个入口。空规则直接调用字符串重载时分别可得空串、null、null、空列表。非空规则算出空白且要求单地址时会取 baseUrl，地址列表则逐项拼接、排空和去重。`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/RuleAnalyzer.kt:165-217,240-299` 按平衡区间和首个匹配的运算符切分。连接、首个非空和 `%%` 交错应分别保留原语义。

| 类别与定位 | 元素、文本、空值 | 四阶段判据 |
| --- | --- | --- |
| HTML / CSS，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeByJSoup.kt:48-76,87-125,131-194` | 空普通文本可得 null，单地址取第一项，普通文本按换行拼接。元素交错以第一组长度为界，文本交错先过滤空组 | 列表或目录空元素与详情 init 空集合分验。多链接正文必须保留规则顺序，不能从文本成功推断元素也成功 |
| JSONPath，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeByJSonPath.kt:31-68,71-122,125-169` | 字符串与列表读取捕获部分异常并调试输出，getObject 直接读。列表逐项转字符串，JSON null、缺字段和字面量 null 需分测 | 搜索书名与详情 init 缺路径的故障出口不同。目录列表和正文续页列表分别经 getList 与 getStringList，不能统一吞成无下一页 |
| XPath，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeByXPath.kt:17-61,92-130,133-153` | JXNode 与文档分路。空元素规则返回 null，文本按换行拼接，文本列表按 asString 映射。选择器调用没有 JSON 读值的同类捕获 | 列表和目录取节点，详情可接节点集合，正文按文本取值。无匹配与选择器失败应保留区分 |
| 正则，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeByRegex.kt:8-25,29-54`，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:491-524,539-551,690-736` | 冒号全取模式分段匹配，单对象未命中为 null，列表未命中为空，末段保留捕获组。字段替换与提取是不同操作 | 列表、目录按组取字段。详情 init 未命中可触发 setContent 拒绝，正文替换后还要验空。保留组号、替换首项与既有转义 |
| Rhino 与 WebJS，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:173-187,210-264,314-358,398-407,435-448,832-862` | JS 绑定 result、src、book、chapter 及 nextChapterUrl。WebJS 字符串、对象和列表的解码不同。getElements 的非空结果直接按列表接收，非列表不具备成功保证 | JS 条目进入字段快捷路径，详情初始化走对象分支，目录绑定章节，正文绑定当前章及下章地址。空返回、对象和数组分测，不新增脚本权限 |

### 变量可见性、续页与取消

- `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:455-458,720-780,801-826,960-977` 先处理 putMap，再按具体入口展开参数。写入优先章节、书、规则数据、来源，读取 bookName 和 title 有专门分支，其他键按非空值向外查。空串不会屏蔽父值。`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeUrl.kt:409-428` 的地址变量仅看章节和 ruleData。不要把两者合为全局字典。
- `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/RuleDataInterface.kt:7-34` 用长度 10000 区分存储。`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/RuleData.kt:7-27` 仍放在内存，`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:67-88` 通过惰性表和序列化字段读取小值，大值另由 `libraries/reader/app/src/main/java/io/legado/app/help/RuleBigDataHelp.kt:86-109` 按书、章和键寻址。下文的标题更新与小值回填结论不扩大到所有脚本副作用。
- `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:56-120,206-222` 与 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:77-143` 均由首页候选数决定停止、逐页或并发。逐页记录初始响应和已选请求地址，后续仅追首项，重复即停。并发子页关闭继续追页。精确字符串判重不能证明不同别名响应代表不同页。`libraries/reader/app/src/main/java/io/legado/app/help/http/StrResponse.kt:19-27,56-63` 的 body 可空，逐页遇 null 会跳过解析，原候选已入集合，随后退出；并发分支用非空断言。普通请求异常在 `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeUrl.kt:529-535` 重抛，不能据可空类型推断线上必然截断。
- `libraries/reader/app/src/main/java/io/legado/app/service/BookSourceCheckService.kt:123-141` → `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/BookSourceCheckUseCases.kt:5-7` → `libraries/reader/app/src/main/java/io/legado/app/di/appModule.kt:411-412` 的同一仓库。`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:40-95,115-157,184-243` 在各来源独立限时，父任务取消时检查活性，finally 关闭调度器并保留已有终态。失败分支先于保存失败。如果两者皆败，只能从终态直接看到检查失败。`libraries/reader/app/src/main/java/io/legado/app/model/webBook/RelatedBooks.kt:42-65` 显式重抛取消。脚本、同步替换与 DAO 执行中的中断时点仍须单测，不能承诺已经开始的写入可撤回。

<a id="findings"></a>

## 4. 发现清单（Findings）

| 编号 | 等级 | 产品源码与符号 | 触发与影响 | 根因及已有保护的缺口 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F54-01 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:210-238,314-335,553-562` getStringList、getString | JS 对象条目用多段字段规则，后续转换和变量写入被跳过，书名、目录或地址可能只留下首段值 | NativeObject 已按模式分发单段，LinkedTreeMap 也有直接读键入口，但两者只取 first。普通路径才逐段执行 | 中 | 保留原单段对象键和 Json、Js 模式 |
| F54-02 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:74-92,113-117,196-212,232-238` analyzeChapterList | 单链后续页跳转目录后返回相对章节或相对下一页，章节基址及后续寻址可能落到旧目录 | 请求地址被同时当成响应地址。首页和并发分支已分别传参，逐页去重无法纠正错误基址 | 低 | 保留原始章节 url 与请求参数 |
| F54-03 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:77-98,119-142,252-263` analyzeContent | 多候选含本页或下一章时，可能重复首段或拼入下一章并保存 | 页内地址去重没有预置首页，下一章比较只在单链，限制并发数不限制页的归属 | 中 | 不按正文相同去重，不跨章补读 |
| F54-04 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:165-195,204-209` 标题提交，`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:222-231` checkBook | 关闭保存的检查或调试命中已有章节，非空标题仍触发实体更新。普通解析最终为空也可能已改名 | needSave 只控制后段正文保存，标题持久化早于全文替换和验空，写前无紧邻的取消检查 | 中 | 只约束该解析器的章节更新，保留检查结果保存 |
| F54-05 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:287-300` preserveChapterMetadata，`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:30-34,67-79,168-171` getFileName | 更新目录后同序同名换链接，旧变量、字数或段评图可附到新章节。同键重新提取的变量也可能被旧串覆盖 | 回填只认文件名，未核书章键。直接替换 variable 不刷新已初始化的 variableMap | 高 | 保留原键、文件名和历史元数据，禁止重排旧缓存 |
| F54-06 | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:121-145,226-234` 并发解析，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:801-806` put | 两个并发正文页都写同一章变量时，最终值与后续子内容可能受完成先后影响 | 每页解析器不同，指向同一章节。按序 await 只保证输出次序，不能倒转已发生的写入 | 中 | 维持单章变量所有权与结果顺序 |
| F54-07 | P2 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:122-129,216-242` checkBook | 非空目录全是合成卷头，取样过滤后 first 抛错。即使关闭正文检查也可归为网站失效 | 目录为空保护发生在过滤前，抽样在正文开关前，空样本未进入目录错误分类 | 低 | 不读卷头正文，不误报网络故障 |
| F54-08 | P2 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:133-156,184-214` checkSource，`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookSource.kt:240-244` getInvalidGroupNames | 仅勾选搜索但链接为空，且无其他失效分组、保存成功，可得到检查成功。发现配置无可用地址有相同判据缺口 | 分组文字兼任控制流，两个“为空”标签均不属于失效筛选。是否必须具备搜索能力还需按原配置区分 | 低 | 不扩大历史失效分组，不禁用仅发现类来源 |

### 可复核触发条件与反证

**F54-01。** `libraries/reader/app/src/main/java/io/legado/app/constant/AppPattern.kt:5-8` 和 `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:539-582` 允许普通字段接 JS 段。先确认拆分数为二，再让首段取得合成名称“甲”，尾段仅追加“乙”。普通路径循环，NativeObject 路径在首段替换后直接进入通用收尾。若首段恰好已是目标值，单段回归全部通过也暴露不了差异。`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookList.kt:110-124,216-225,280-286` 提供实际字段入口。LinkedTreeMap 只记作类型分支证据，不假定每个 JSONPath 结果都是这种类型。

**F54-02。** 令第二页请求的目录为 old，响应目录为 new，下一页和章节地址均为相对项。`libraries/reader/app/src/main/java/io/legado/app/model/webBook/WebBook.kt:354-360` 首页传 res.url，而逐页第二次解析将 nextUrl 传两遍。`libraries/reader/app/src/main/java/io/legado/app/utils/NetworkUtils.kt:166-190` 以传入基址解析，`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:147-157` 再读取章节 baseUrl。仅改页面请求变量仍会遗留章节错误。绝对地址或未改变目录的跳转是负对照。

**F54-03。** `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:271-281` 已按解析后的绝对字符串去重。若首页 A 的规则依次给 A、B、B、下一章 C，输出仍有 A、B、C，进入多项分支。A 在外层已经追加一次。逐页分支对 C 有比较，多项分支直接 emit，且每个返回片段都 append。反证是仅有 B、B 时同一列表内已经合并。这里不声明无限循环，也不把同文异址、不同查询或带不同选项的地址自动视作同页。

**F54-04。** `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookChapterDao.kt:48-49` 是整实体 @Update，键在 `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:30-34`。只有数据库已有相同 url 与 bookUrl 才可能更新旧行，空库不能验证该风险。`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/GetChapterContentUseCase.kt:32-39` 与调试也传 false，不能擅自改变调用者依赖的内存标题。`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:229-242,262-273` 的正文保存另有文件写和字数回填，局部调整无法保证文件与 Room 原子提交。离线队列及写盘回执归 55，本文止于本次解析器提交准入。

**F54-05。** `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RefreshTocUseCase.kt:36-55` 取得列表后会更新书籍并替换章节。序号与标题相同就能生成相同文件名，无须假定摘要碰撞。目录新行若已用 put 写小变量，回填重新赋 variable，并不会重建 by lazy 已取出的表。于是同一对象当下可读新值，重载后却读旧串。旧行变量为 null 时不会执行该赋值。唯一判据是同键、同一既有文件约束、变量来源明确，不能按标题猜身份。

**F54-06。** `libraries/reader/app/src/main/java/io/legado/app/utils/FlowExtensions.kt:112-127` 在并发度为 1 时直接 map，其余情况发送异步任务后顺序 await。设 B 先发后完成，C 后发先完成，两页仅在正文规则中写同一短键。章节的 HashMap 和序列化字段在异步转换内部就已更新，随后按 B、C 顺序追加文本不会重放写入。单页、纯读取或并发度为 1 是反证。目录并发也共用 Book，但逐项绑定的是新章，不能把同章写入的结论套到全部目录。URL 脚本和来源共享作用域需另验，本文只收敛正文提取阶段。

**F54-07。** `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:123-125,245-269` 允许有标题且无地址的卷头进入非空列表。checkBook 过滤全部此类项后，`toc.getOrNull(1)` 为空，另一侧调用 `toc.first()`。普通 NoSuchElementException 不属于 `libraries/reader/app/src/main/java/io/legado/app/exception/TocEmptyException.kt:6-6`，穿过原分类。只有一章可读时取首章做边界是原语义，应保留。

**F54-08。** `libraries/reader/app/src/main/java/io/legado/app/domain/gateway/CheckSourceSettingsGateway.kt:5-12` 将搜索、发现、详情、目录与正文分设开关。搜索空链接只加标签，发现仅在 exploreUrl 非空白时继续取首个地址。`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceRepository.kt:139-141` 保存成功后，`libraries/reader/app/src/main/java/io/legado/app/domain/gateway/BookSourceCheckGateway.kt:26-40` 的成功计数与 `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceViewModel.kt:734-753` 的成功文案均没有再核执行阶段。若发现确实执行成功且搜索能力本来缺省，应按原能力约定验收。只将明确发起却没有任何可执行样本的成功回执列为质量缺口。

<a id="work"></a>

## 5. 分阶段打磨与重构方案

先由各卡在自己的测试文件固定旧行为与反例，确认断言能区分原分支，再改同卡生产文件。每卡仅有一名负责角色。下表为拟议完整写集，均未落地。先完成 A，再分别实施 B 和 C，两项验收后接 D，B、C 各自复用 A 的既有公开调用，互不改对方文件。与 W007、W012、W025、W090 对接只取验证结果，若后续总表出现同路径，归先登记者合并当前断言并重新定位，停止第二份写集。

| 阶段、工单与唯一负责人 | 发现 → 验证 | 互斥写集，测试均拟建 |
| --- | --- | --- |
| 一，54-A，规则解释器维护人 | F54-01 → V54-01、V54-02 | `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt`，`libraries/reader/app/src/test/java/io/legado/app/model/analyzeRule/RuleChainParityTest.kt` |
| 二，54-B，在线目录维护人 | F54-02、F54-05 → V54-03、V54-04 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt`，`libraries/reader/app/src/test/java/io/legado/app/model/webBook/TocPageIdentityTest.kt` |
| 二，54-C，正文提取维护人 | F54-03、F54-04、F54-06 → V54-05、V54-06、V54-07 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt`，`libraries/reader/app/src/test/java/io/legado/app/model/webBook/ContentPageCommitTest.kt` |
| 三，54-D，书源检查仓库维护人 | F54-07、F54-08 → V54-08、V54-09 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt`，`libraries/reader/app/src/test/java/io/legado/app/data/repository/SourceCheckSampleTest.kt` |

### 第一阶段，统一字段链的执行位置

54-A 在 getString、getStringList 内复用同一段遍历结构，保留两个入口的最终值类型。拟议内部接口 `applyStep(input, index, sourceRule, resultKind)`。只在首段输入为对应对象时使用原对象读键和模式规则，以首段原始结果继续跑剩余段。put、参数展开、替换各执行一次，禁止为补尾段再次执行首段。按原入口保持 null 处理、列表逐项替换、末尾反转义和 URL 归一的时点。不得将 getElements 强转行为混入本提交。先核单段与共用调用点，若出现对象键解释或长度变化，撤 A 的分发改动及依赖它的后续卡，不修改原规则文本。

### 第二阶段，先判页归属，再发布抽取结果

1. 54-B 将逐页解析显式传作 `baseUrl = nextUrl`、`redirectUrl = res.url`。保留请求串供原绑定使用，章节及后继相对项按响应地址定位。单链维护本次已访问请求与响应，初始加入首页。重复候选在请求前停止，已知不同请求落到相同普通响应页时禁止再追加该页，含不同请求参数或选项的语义不能只按响应串推断。保留原负号、反转和卷头规则。
2. 54-B 在 preserveChapterMetadata 先以旧文件匹配约束筛选，再核同书、同原始章节键，必要时核对解析后的章节位置。存在歧义则保持新行本身并向既有诊断出口说明冲突，不清理旧文件。新提取值优先，旧变量仅补无冲突的缺项。构造最终章节时令序列化字段与惰性读取表来自同一份已核数据，保留 titleMD5 等非构造字段的原语义。遇无法无损解释的旧数据，显式中止刷新，避免进入删除旧目录的路径。回滚时撤回填、再撤基址，使用同一测试副本复核旧目录，禁止批量改 URL。
3. 54-C 从原始候选数先确定是单链还是枚举，再在两者共享的局部 `acceptPage(candidate, seen, nextChapter)` 中排除首页、重复项与下章。枚举过滤后仅剩一项也保持枚举，不递归抓取。使用现有绝对地址语义，保留查询和选项。单链仍遇重复即停，枚举逐项跳过不合格候选；异址同文保留。响应缺体时记录阶段与页序并显式失败，禁止以半章成功替代。
4. 54-C 将并发转换限制在取回本页响应，按原有有界顺序收取后由唯一消费者调用页解析，再追加内容。保留 1 至 4 的请求并发上限。不得让多个页解析器同时写同一章。若 URL 脚本本身依赖前页变量，先用单链和既有枚举语义分验，不能假定所有脚本纯读或复制一份全局变量。收取、执行下一页规则和发布前检查活动状态。协程取消原样传播，普通标题规则失败保留原可选处理和脱敏定位。
5. 54-C 把标题、段评图及摘要失效标记先保留在本次解析上下文。保证后续替换仍能看到既有内存标题，最终成功且允许保存时再由原写入者更新章节。失败或取消前不发布暂存字段。关闭保存时保留既有返回和内存投影，解析器对章节表写入为零。正文与字数写入仍委托原 BookHelp，不新增重试或第二个缓存。回滚依次撤提交准入、按序解析、候选过滤，仅使用隔离副本，不对已提交历史执行反向批改。

### 第三阶段，用当前检查的实际样本决定回执

54-D 保留 checkOne 的来源级超时、父取消、保存与 finally，内部以本次配置快照和局部状态记录实际尝试的搜索或发现、目录样本数及失败阶段。目录过滤后先检查正文开关，关时不取样，开时首项缺失走现有目录失败分支，有一项时保持原边界。仅勾选不可执行的阶段时使用现有 CheckFailed 和可识别的阶段说明，不借用“网站失效”。有可用发现能力时维持能力差异，不修改用户已有分组筛选或为缺省规则创建新持久化状态。外层取消重抛，父任务仍活跃的本次限时才沿用超时路径。分组更新与状态发布只经仓库，保存失败单独复核。回滚先撤 D，恢复原终态映射，不回放检查、不批量改组。

<a id="limits"></a>

## 6. 兼容性、风险与红线核对表

| 必守范围 | 保留项和停线条件 |
| --- | --- |
| R48-01、04、05 | 冻结自有 0.1.0/1、com.kiyori、com.ai.assistance.operit、原命名空间、历史路由、AIDL/JNI、协议和桥入口。reader 不反依赖 app，不切换 Jsoup、Rhino 或 WebJS 策略。Nightmare 原命名空间与执行器、webtoapp:shell 独立性、WebToApp 上游和来源锁只读。terminal 仅核父仓引用 |
| R48-02、03 | 阅读 owner 唯一，解释器只持本次输入，仓库独占检查结果。禁止自动换源、重复发送、猜测页身份或新增静默兜底。保留显式卷头、同页详情、文件类、音视频、既有配置缺省和来源共享上下文。改变合法规则结果即停止推广 |
| R48-06、07 | 不改 Room 键、ObjectBox 版本、模型与 UID 备份、偏好、书源格式、变量大值路径、章节缓存命名及历史数据。回读仅用隔离合成副本。保留离线能力、本机输入和许可，缺少忽略输入只记前提不足 |
| R48-08 至 10 | 冻结双语 README、历史证据、上游署名及工作目录旧记录。无新增产品功能、外部提交或实网样本。验证接原任务，不新设 CI 权限，不改旧批次和旧施工图。诊断仅保留阶段、规则类型、段序、页序和错误类别，无正文、地址、变量值或脚本原文 |

<a id="guards"></a>

## 7. 防退化制度与自动化守卫设计

| 守卫与负责卡 | 可执行断言与可检出的反例 |
| --- | --- |
| A，按规则段计数 | 用同一对象、同一首段原值，分别经过单段与双段。对照首段运行一次、尾段运行一次、当前项的变量只写一次。将结果退回首段或复跑首段都应触发失败 |
| B，页与键的双重核对 | 夹具注入内存响应队列，最多 4 页，未声明请求立即失败。断言请求顺序、实际响应基址、标题顺序、索引、章节键、内存变量与重载值。只看总章数会漏掉旧元数据误配 |
| C，调度和提交分开计数 | 用两个完成屏障交换 B、C 返回顺序。分别观察取回、解析、追加、标题更新和正文保存次数。失败、关闭保存或提交前取消时检查既有行。断言标题阶段 DAO 调用与 BookHelp 内字数更新分开，避免把正常二次字数写当重复标题写 |
| D，按来源验终态 | 使用同一现有状态流，核对每个 ID 最多一次由非终态进入终态，最终 completed 等于终态数。无样本、目录不可读、脚本失败、保存异常、父取消和本地超时分别断言。对错误详情只查脱敏分类，不依赖自然语言匹配 |

测试仅在上述四个写集内布置局部可替换响应函数或同包纯函数，原公开签名、正式装配和单一 owner 不变。沿用 `libraries/reader/app/src/test/java/io/legado/app/model/analyzeRule/AnalyzeRuleFastPathReproTest.kt:34-47` 的专用 runner 和 Context 初始化，独立释放依赖容器、调度器与测试库。`libraries/reader/app/build.gradle.kts:130-145,171-175` 将显式过滤与常规分池区分。定向通过后仍须在能隔绝外网、缓存已齐的环境按原分池复核套件身份。无执行记录、零匹配或跳过不得记通过。

<a id="pending"></a>

## 8. 后续实测与 `verification_pending` 清单

以下命令均为后续建议，本次没有执行。共同前提为另行获准的 Kiyori 根目录、匹配工具链、离线 Gradle 和 Android 测试依赖已缓存、阻止实际网络、无真实用户数据。A 至 D 的四个测试类目前均不存在，需先按第 5 章补建。每项只用内存及隔离副本，每例至多 4 个声明页、2 个正文并发工作项、3 个来源，脚本只做本地短字符串转换。越界访问直接使夹具失败。

| 编号 | 状态 | 前提、关联与建议命令 | 样本、通过及失败判据 |
| --- | --- | --- | --- |
| V54-01 | verification_pending | A / F54-01，拟建类就绪。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*RuleChainParityTest" --no-daemon` | NativeObject 及手工构造的 LinkedTreeMap，单键、两段文本、两段列表和空字段。首段保持旧值，双段按序各一次且尾段可见为通过。跳段、重复执行或行间带入旧键为失败 |
| V54-02 | verification_pending | A / F54-01，原三类加拟建类。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*AnalyzeRuleFastPathReproTest" --tests "*AnalyzeUrlPagingTest" --tests "*RelatedBooksTest" --tests "*RuleChainParityTest" --no-daemon` | 同一组两项书名，以 HTML、JSONPath、XPath、捕获组和本地 JS 输入列表、详情、目录和正文。分别断言空串、空集合、空 init、无正文、章节空值读父键、换项后读本项。旧 10 例及新矩阵全过才通过，任一空值分类变化或脚本多执行均失败 |
| V54-03 | verification_pending | B / F54-02，拟建类和页队列。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*TocPageIdentityTest.redirect*" --no-daemon` | A 指向 B，B 的响应基址改变，下一项为相对 C，C 回到 A。三次取回后停止，原始 url 保留，章和 C 落在新基址为通过。再请求 A、沿旧目录寻址或改动未跳转对照为失败 |
| V54-04 | verification_pending | B / F54-05，拟建类和临时 Room。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*TocPageIdentityTest.metadata*" --no-daemon` | 同序同名换链接、同键新提取优先、原键缺项和无旧行。新章不接旧图或变量，合格旧值可读，内存与重载相符为通过。换章继承、旧串覆盖新键、旧数据无法解释仍替换目录为失败 |
| V54-05 | verification_pending | C / F54-03，拟建类与声明页表。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*ContentPageCommitTest.pages*" --no-daemon` | A 给 A、B、B、下章 C，另测仅 B 再回 A、异址相同文本、缺体与空白。合法 A、B 各一次，枚举不递归，异址同文保留，缺体明确失败为通过。混章、重页、半章误存或新增请求均失败 |
| V54-06 | verification_pending | C / F54-04，拟建类与同键旧章。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*ContentPageCommitTest.title*" --no-daemon` | 合成标题非空，分别关闭保存、最终替换为空、标题后取消、成功保存。前三项不改旧行，成功项按原流程保存且标题阶段一次为通过。标题抢先落表、失败后改旧值或吞取消为失败 |
| V54-07 | verification_pending | C / F54-06，拟建类及完成屏障。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*ContentPageCommitTest.variables*" --no-daemon` | B、C 写同一短键，交换响应完成次序并与并发度 1 比较。按页序输出、最终键与子内容一致且取消后无迟到发布为通过。只保证正文顺序或分支间键值漂移为失败 |
| V54-08 | verification_pending | D / F54-07，拟建类及校验依赖替身。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*SourceCheckSampleTest.volume*" --no-daemon` | 仅卷头、一章、两章，分别开关正文。关时不取样，开时无可读项明确目录失败，一章保留自身边界，两章取次章为通过。空集合抛错、错标网站或访问卷头为失败 |
| V54-09 | verification_pending | D / F54-08、F54-07，拟建类及可控时钟。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*SourceCheckSampleTest" --no-daemon` | 仅搜索且链接空、只有有效发现、发现未产出地址、保存异常、父取消与本次限时分批测。零可执行样本不计成功，有效发现可成功，保存失败与超时、取消分开，每项终态唯一为通过。错分组、重复计数、取消后补成功或详情含原始值为失败 |

<a id="extracts"></a>

### 可核验源码摘录

#### F54-01 · AnalyzeRule.getString 的 NativeObject 路径

`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:314-317`

```kotlin
            if (result is NativeObject) {
                val sourceRule = ruleList.first()
                putRule(sourceRule.putMap)
                sourceRule.makeUpRule(result)
```

对象分支只取得第一段。用两段结果不同的字段检查尾段，单段对象取值维持原样。

#### F54-01 · AnalyzeRule.getStringList 的 NativeObject 路径

`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:210-213`

```kotlin
            if (result is NativeObject) {
                val sourceRule = ruleList.first()
                putRule(sourceRule.putMap)
                sourceRule.makeUpRule(result)
```

列表字段也从首段直接分发。应单独断言后续转换次数和最终列表形状。

#### F54-02 · BookChapterList.analyzeChapterList 逐页取回

`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:84-89`

```kotlin
                    val res = analyzeUrl.getStrResponseAwait() //控制并发访问
                    res.body?.let { nextBody ->
                        chapterData = analyzeChapterList(
                            book, nextUrl, nextUrl,
                            nextBody, tocRule, listRule, bookSource
                        )
```

第二、第三个实参均为请求地址。发生跳转时应分开核对原始请求标识与相对地址解析基址。

#### F54-02 · BookChapterList.analyzeChapterList 并发取回

`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:113-117`

```kotlin
                    val res = analyzeUrl.getStrResponseAwait() //控制并发访问
                    analyzeChapterList(
                        book, urlStr, res.url,
                        res.body!!, tocRule, listRule, bookSource, false
                    ).first
```

并发分支已有响应地址，构成同一函数的直接对照。子页不继续扩展下一页。

#### F54-03 · BookContent.analyzeContent 的单链边界

`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:92-96`

```kotlin
            while (nextUrl.isNotEmpty() && !nextUrlList.contains(nextUrl)) {
                if (!mNextChapterUrl.isNullOrEmpty()
                    && NetworkUtils.getAbsoluteURL(redirectUrl, nextUrl)
                    == NetworkUtils.getAbsoluteURL(redirectUrl, mNextChapterUrl)
                ) break
```

单链先排除已访问项并比对下一章，验收须保留这两个条件。

#### F54-03 · BookContent.analyzeContent 的多候选分支

`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:121-125`

```kotlin
            flow {
                for (urlStr in contentData.second) {
                    emit(urlStr)
                }
            }.mapAsync(cacheSettingsGateway.currentSettings.threadCount.coerceIn(1, maxNextPageConcurrency)) { urlStr ->
```

枚举逐项投递，限流发生在投递之后。测试同时计数本页和下一章进入取回函数的次数。

#### F54-04 · BookContent.analyzeContent 的标题更新

`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:184-186`

```kotlin
                bookChapter.title = title
                bookChapter.titleMD5 = null
                appDb.bookChapterDao.update(bookChapter)
```

标题有效就更新实体，位置早于最终内容验空。只有同键旧行存在时才能检验实际覆盖。

#### F54-04 · BookContent.analyzeContent 的正文保存

`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:204-209`

```kotlin
        if (!bookChapter.isVolume && contentStr.isBlank()) {
            throw ContentEmptyException("内容为空")
        }
        if (needSave) {
            BookHelp.saveContent(bookSource, book, bookChapter, contentStr)
        }
```

此处先拒绝非卷空白正文，再检查保存开关。此条件没有覆盖前面的章节更新。

#### F54-05 · BookChapterList.preserveChapterMetadata

`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:295-298`

```kotlin
                map[bookChapter.getFileName()]?.let { (wordCount, variable, reviewImg) ->
                    wordCount?.let { bookChapter.wordCount = it }
                    variable?.let { bookChapter.variable = it }
                    reviewImg?.let { bookChapter.reviewImg = it }
```

三项元数据通过文件名命中后赋值。应在同序同名但章节键改变时验证旧值没有转移。

#### F54-05 · BookChapter.getFileName

`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:168-171`

```kotlin
    fun getFileName(suffix: String = "nb"): String {
        ensureTitleMD5Init()
        return String.format("%05d-%s.%s", index, titleMD5, suffix)
    }
```

文件名取序号与标题摘要，未编码章节地址。这能解释键不同的记录为何仍会匹配。

#### F54-06 · BookContent.analyzeContent 的异步页解析

`libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:133-138`

```kotlin
                analyzeContent(
                    book, urlStr, res.url, res.body!!, contentRule,
                    bookChapter, bookSource, mNextChapterUrl,
                    getNextPageUrl = false,
                    printLog = false
                ).first
```

不同页在异步转换内部把同一 bookChapter 传给页解析器。收集时排序无法恢复先前变量写入的顺序。

#### F54-06 · AnalyzeRule.put

`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:801-805`

```kotlin
    fun put(key: String, value: String): String {
        chapter?.putVariable(key, value)
            ?: book?.putVariable(key, value)
            ?: ruleData?.putVariable(key, value)
            ?: source?.put(key, value)
```

有章节时写入优先交给该章。只有多个页实际写入时才需要观察变量冲突。

#### F54-07 · BookSourceCheckRepository.checkBook 的目录抽样

`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:222-225`

```kotlin
            val toc = WebBook.getChapterListAwait(source, book).getOrThrow().asSequence()
                .filter { !(it.isVolume && it.url.startsWith(it.title)) }.take(2).toList()
            val nextUrl = toc.getOrNull(1)?.url ?: toc.first().url
            if (settings.checkContent) WebBook.getContentAwait(
```

过滤可能清空目录，首项访问先于正文开关。仅有卷头和仅有一个可读章节应分开验收。

#### F54-08 · BookSourceCheckRepository.checkSource 的空链接标签

`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:188-191`

```kotlin
        if (settings.checkSearch) {
            val word = source.getCheckKeyword(keyword)
            if (source.searchUrl.isNullOrBlank()) source.addGroup("搜索链接规则为空")
            else {
```

空链接只设置分组。若本次无其他检查实际执行，须核对最终成功计数。

#### F54-08 · BookSource.getInvalidGroupNames

`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookSource.kt:240-243`

```kotlin
    fun getInvalidGroupNames(): String {
        return bookSourceGroup?.splitNotBlank(AppPattern.splitGroupRegex)?.toHashSet()?.filter {
            "失效" in it || it == "校验超时"
        }?.joinToString() ?: ""
```

这两个筛选条件没有覆盖规则为空的标签。保留历史分组含义，另核本次检查是否取得可用样本。
