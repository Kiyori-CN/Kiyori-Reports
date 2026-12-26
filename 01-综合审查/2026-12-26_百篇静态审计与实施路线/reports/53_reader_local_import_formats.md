---
id: "53"
wave: 11
title: "本地书籍多格式导入、章节寻址与重开"
category: "阅读运行时与本地书籍"
scope: ["libraries/reader/app/src/main/java/io/legado/app/", "libraries/reader/modules/book/src/main/java/me/ag2s/", "libraries/reader/app/src/test/", "libraries/reader/app/src/androidTest/", "libraries/reader/app/build.gradle.kts", "apps/android/src/main/java/com/kiyori/feature/documents/", "docs/doc-src/contracts/legado_md3_reading.md", "docs/TODO/legado_md3_reading/index.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 9
  p2: 2
verification_pending_items: 11
---

# 53 本地书籍多格式导入、章节寻址与重开

优先保护两类真实文件。显式缩短 TXT 章节时，现有搬移顺序可能破坏未编辑的后文。归档解出同名书籍时，直接写入保存目录可能截断已有文件。普通书架重绑另有身份错配风险，旧文件即使仍可读，也可能从原记录脱离。以下为静态判读，尚未观察用户数据受损，未做设备复现。

导航　[范围](#1-审计目标范围前置基线与扫描方法) · [路径](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [实测](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

从已有的选文件、点目录项、文档交接和正文保存动作出发，检查书架主键、原件、目录、正文缓存、进度和打开的文件是否始终对应同一份书。基线为两库 main 的上述 HEAD。只读检索及文本复核，未运行工程、脚本、编译、检查器、测试或设备。completed 只表示本文完成。

- 按 `AGENTS.md:9-13,24-26`、`CONTEXT.md:69,136-146`、`docs/doc-src/contracts/legado_md3_reading.md:13-21,63-89`、`docs/TODO/legado_md3_reading/index.md:165,191-192,332` 约束归属。目录和进度归阅读，文档草稿归工作台。报告库 `AGENTS.md:9-13` 的历史条目原样保留。
- 用 `git ls-files` 按第 2 章路径限定扩展名计文件，`rg -n` 追踪 `importFiles`、`findAndRebind`、`getBookInputStream`、`nextUrl`、`saveToSource`、`getChapterList`、`getContent`、`close`、`clear`、`finalize` 的声明、调用和返回值。对每一条 F 反查上游动作、已有保护、失败分支与下一次打开。文件数是检索分母，行号按产品根目录原文。
- 核对[总索引](../00_MASTER_INDEX.md)所列旧三批及 A–E 的归档和工作稿，按本地书类名、文件名、KF8 与写回函数名检索旧件。A 的 `work/20261226-blueprint-a-subprocesses/blueprint.md:11,22,29` 提供阅读首读和独立进程基线。B 的日志与依赖、C 的模块文档、D 的样式控件、E 的书源及二维码均不分配本篇写权。
- 依[主组](46_synthesis_dedup_and_conflict_resolution.md)、[强制条款](48_synthesis_redlines_and_compatibility_audit.md)及[工单](50_synthesis_execution_work_orders.md)分界。F21-04/G164/W025 已处理删除与重插分离，F34-04、05/G265、G266/W025 管书架 JSON 和旧书源，F35-03/G273/W010 管 UMD 等日志。本文只判断进入事务前选中哪一本、文件写入是否可恢复、解析结果是否可信。F02-06/G015 的夹具隔离与 W090 的测试任务实验保留。第 17、18、24、34、36、38 篇对调用点、封面、缓存、断言、文案、夹具的清点不重复计数。

## 2. 现状量化画像与热点分布

| 直接检索范围 | HEAD 分母 | 深读与未覆盖 |
| --- | ---: | --- |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/` | 11 个 kt | 覆盖 5 个格式实现、接口、总入口、规则、导入计划、分块与语义裁剪。另有 README，不计入源码 |
| `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/` | 34 个 kt | 顺查 PDBFile、MobiReader、MobiBook、KF6Book、KF8Book，检索实体、字节工具、解压分派。未逐位复核压缩算法 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/LocalBookRepository.kt` | 2 个 kt | 两个类全部方法。前者查询、重绑，后者仅删除。直接核心合计 47 个 kt |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/`、`libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/` | 67 + 9 个 java | 追 EPUB 懒载、文件关闭与 UMD 输入、目录偏移、解码。未验证写书器及所有 XML 兼容分支 |
| `libraries/reader/app/src/test/java/io/legado/app/model/localBook/` | 6 个 kt，43 个 `libraries/reader/app/src/test/java/io/legado/app/est` 词法命中 | 8 个导入判据、3 个分块、17 个语义、5 个 MOBI 样式、1 个 EPUB 合同、9 个 TXT 规则。另查跨目录文档与缓存测试，不合并计算。未统计为通过 |

### 可达入口与重开顺序

1. `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:548,879-883` 进入导入页。`libraries/reader/app/src/main/java/io/legado/app/ui/book/import/local/ImportBookScreen.kt:235,263-266,285-286,332-340,433` 分开处理点击、系统多选和打开结果。`libraries/reader/app/src/main/java/io/legado/app/ui/book/import/local/ImportBookViewModel.kt:163,177,565-625,767,840` 目录扫描按后缀，多选则直接交 URI。MIME 列表含通用二进制，不能把选择器可见范围当成解码能力。`libraries/reader/app/src/main/java/io/legado/app/utils/UriExtensions.kt:36-73` 尝试持久化两类权限，单项成功也可能返回真。重启后能否读写须分别核验。
2. `libraries/reader/app/src/main/java/io/legado/app/di/appModule.kt:376,539` 绑定两仓库。`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt:26-52` 订阅书表、查名、迁键。`libraries/reader/app/src/main/java/io/legado/app/data/repository/LocalBookRepository.kt:7-13` 只在按 URL 找到原书后委托删除。`libraries/reader/app/src/main/java/io/legado/app/utils/FileDocExtensions.kt:22-32` 用内容 URI 或文件路径作键。`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:291-332,479-494` 对空文件报错，普通新书先写元数据，已有记录刷新，批量以 200 项为块。`libraries/reader/app/src/main/java/io/legado/app/model/localBook/ImportChunks.kt:19-27` 块失败后逐项重放，全部失败才在总入口抛总错误。部分失败仍可能进入页面成功分支，不能从提示推断每本落库。
3. `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt:108` → `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:498` → `libraries/reader/app/src/main/java/io/legado/app/embedded/DocumentReadActivity.kt:27-61` → `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:258-285`。仅 TXT/EPUB，校验可读非空，按完整键复用，新记录带 local 和 notShelf。这里不调用普通重导，也不授权写回源文档。
4. `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:72-109` 按类型路由。文字页经 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:114-141,154-201,217-227,251-275` 查书，先装入阅读状态及目录计数，再探测文件。计数为零或 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookExtensions.kt:619-621` 的修改时间严格大于解析时间才触发重拉。修改时间未知按零处理，故清时间本身无法保证重拉。`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:327-341,361-371,1421-1432,1478-1519` 取计数和章内位置、按章加载；同书还可复用已渲染窗口（1442-1459）。`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt:260-275` 已在事务中替换目录和书籍，不能由此证明解析输入有效。
5. `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:134-182,185-231` 对空列表抛 TocEmptyException，按 URL 去重重编号，空题名补标题，保存总数和解析时刻。`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:90-96,168-171` 的相等依据为 URL，缓存文件名按章序及标题摘要生成。合法空正文、资源不存在、目录为空、解析抛错必须分别验收。

### 格式与读写路径

`libraries/reader/app/src/main/java/io/legado/app/constant/AppPattern.kt:45-48` 列 7 种书籍后缀和 4 种归档。`libraries/reader/app/src/main/java/io/legado/app/help/book/BookExtensions.kt:74-89` 按本地类型与 originName 分类。`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:410-416` 为四种非 TXT 类型更新元数据。除下列显式 TXT 编辑和复制导入外，阅读解析的产物是目录、缓存或封面。`libraries/reader/app/src/main/java/io/legado/app/model/ImageProvider.kt:133-158` 负责关闭取得的三类图片流。

| 格式 | 导入与编码 | 章节寻址和读取 | 写入、空值与重开 |
| --- | --- | --- | --- |
| TXT | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:82-108` 首块探测，`libraries/reader/app/src/main/java/io/legado/app/utils/EncodingDetect.kt:55-57` 未匹配取 UTF-8。`libraries/reader/app/src/main/java/io/legado/app/model/localBook/TxtTocRuleSelector.kt:13-45` 默认最低两次命中 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:118-154,160-206,358-471` 正则在字符串匹配，回编码计字节，空规则按估算字节切分，正文按起止字节读 | `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:245-264,287-349` 默认写 nb，仅显式保存到源才改 TXT。重新读前先查缓存，详见 F53-01、04、05 |
| EPUB | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:82-118,196-208` 懒载传 utf-8，正文用默认 Charset，样式 UTF-8。`libraries/reader/modules/book/src/main/java/me/ag2s/epublib/epub/EpubReader.java:106-109` 交资源加载器 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:127-180,294-339,393-425` 无导航取 spine，有目录按 href 和片段切，目录容器有合成 URL，资源未匹配返回 null | `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:883-903` 可写首次抽取缓存。空标题页不应变为错误，导航和 spine 都空则交总入口拒绝 |
| MOBI、AZW、AZW3 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/MobiReader.kt:27-48,133-138` 按头和混合边界选 KF6/KF8。`libraries/reader/app/src/main/java/io/legado/app/lib/mobi/MobiBook.kt:44-54` 只接受 UTF-8、Windows-1252 及三类已实现压缩 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF6Book.kt:34-44,62-85` 以单字节投影找分页再按声明解码。`libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF8Book.kt:63-68,119-165,200-228` 以 32 进制 fid 和 off 定位片段及字节 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:113-200,211-288` 写章序、地址和前章 nextUrl。重复卷头 skip 返回空串，正文与可选呈现共享取段。后缀不能保证任意文件均可读 |
| UMD | `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java:29-65,86-99` 读表并解压。`libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/tool/UmdUtils.java:43-48` 解 UTF-16LE | `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/domain/UmdChapters.java:50-69` 以解压字节表和末端总长取段，转换段落分隔符 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt:66-116` 写题名与封面，按标题数组建目录，用 index 读。无标题列表不能视为已有正文 |
| PDF | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt:87-100,121-134` 只读 PFD 和 PdfRenderer，页对象 use，无字符编码 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt:31,136-190` 每 10 页一章，按页号生成图片引用。11 页对应 0 至 9、10 两段 | 第 193-228 行写封面，零页时目录为空，读取图片失败可返回 null。页面关闭与渲染器关闭分开验 |
| ZIP、CBZ、RAR、7z 与目录 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:384-407,420-466` 有任一识别图片时按漫画处理，否则按书籍正则解出文件。`libraries/reader/app/src/main/java/io/legado/app/utils/ArchiveUtils.kt:53-66,75-96` 使用 PFD 并关闭 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt:21-55,66-84` 直接支持 ZIP、CBZ 与本地目录，按图片分组，空图拒绝。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:86-98` 其余会走通用目录 | 归档书籍会复制到默认保存目录并记来源。RAR、7z 可进入解压器，图片标识不保证可由漫画加载器读取。目录在本地导入页点击为导航，未把内部目录 API 算作该页可选书籍 |

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:93-117` 有历史归档重解和远端重取分支。本篇只审本地文件及本地重开，未尝试远端下载。文档、普通导入与归档三者没有相同的授权范围。

## 3. 制度性与根因诊断

### 文件、目录与书架的提交时点不同

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBookImportPlanner.kt:24-42` 已证明旧文件可读时应保留两书。普通导入在 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:339-380` 直接探测旧键，避开有迁移副作用的搜索，但临时失权也会被当作不可读。重绑前的 deleteBook(false) 会清缓存和封面，`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:540-554` 只有 deleteOriginal 为真才进入删除源文件的分支。故普通重绑失败不能直接推断原件被删。归档目标的截断与 TXT 位置写则确实发生在文件层，Room 回滚不能将其复原。

### 三类坐标各有单位

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/semantic/ReaderSemanticLocation.kt:3-16,36-40` 的正文位置按 UTF-16 码元计，禁切代理对。`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:802,1907` 夹取并保存阅读位置。举例，“甲😀乙”的 UTF-8 字节边界是 0、3、7、10，UTF-16 边界是 0、1、3、4。文件位置 7 与正文位置 3 表示同一字符前沿，排版前还会删除标题。书架进度不能充当文件偏移，分页夹取也不能证明换书后指向原文。PDF 页号、UMD 解压偏移、KF8 片段与 EPUB 锚点均需先还原为该章的权威正文，再由现有阅读引擎定位。

### 重新取目录并不必然重新打开原件

`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:603-624,883-903` 新缓存优先，找不到才取旧布局，非空命中提前返回。缓存未命中还可能命中按 bookUrl 复用的解析器。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1114-1123` 手动刷新明确清 EPUB 缓存及解析器、清 MOBI 解析器。这项保护不能外推到自动重开或 UMD/PDF。验证须强制区分留在同页、切书后返回、原进程重开、冷进程重开四种情形。

## 4. 发现清单（Findings）

| 编号 | 等级 | 产品仓证据与符号 | 影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F53-01` | P1 | `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:254-264,287-345` saveToLocalTxt | 明确写回较短章节时可能覆盖后文，失败后缓存仍可显示新文 | 负差值仍逆序搬移，未核实际读写量，写失败后继续发布 | 高 | 原件、书签、只读授权 |
| `F53-02` | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:420-439,586-621` importArchiveFile、saveBookFile | 同名归档项或原有保存文件可被覆盖，导入失败也可能留下残件 | 完整条目名被压平，目标直接打开，复制先于入库 | 高 | 原件、用户选定的目录 |
| `F53-03` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/import/local/ImportBookViewModel.kt:193-204,613-626` uiState、`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt:36-51` findAndRebind | 轻点另一份同名书可迁走可读旧书的记录和阅读位置 | 以文件名代替主键，目标可用即允许迁移 | 高 | 主键、分组、进度 |
| `F53-04` | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:376-399,403-453` analyze | 无规则 TXT 的末章可越过文件尾，影响读章和可选写回 | 恰好耗尽时仍保留旧缓冲余量 | 中 | 原始字节区间 |
| `F53-05` | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:118-152` getContent | 缓存边界起读可能越界，短读或短跳过可造成错误字节 | 窗口交点当成覆盖，available 当总长，单次读取当完成 | 中 | 章节字节与正文位置 |
| `F53-06` | P1 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF8Book.kt:119-135` getTextByHref、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:250-273` getContentKF8 | 最后一个有效目录项缺首段，末节内可能整章空白 | 强制要求下一位置，未区分末章 | 中 | KF8 地址与旧位置 |
| `F53-07` | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:127-161,411-417` getContent、parseMenu | 相邻资源复用片段名时，首文件后半章可能丢失 | 用下一文件的片段 ID 裁剪当前资源 | 中 | EPUB 导航、语义文本 |
| `F53-08` | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:185-217` getContent、`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:883-901` getContent | 暂时读取异常可固化为 EPUB 正文并在重开时继续展示 | 异常被转成可保存的正文字符串 | 中 | 用户编辑缓存、异常语义 |
| `F53-09` | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt:17-24,53-59` getUFile、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt:33-40,68-76` getPFile、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:36-45,87-100` getEFile、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:40-47,88-94` getMFile | 同址换文件后仍可用旧对象回填新目录，冷开时目录与正文错配 | 解析对象只按 URL 复用，没有随明确重导失效 | 高 | 同主键复用与修订 |
| `F53-10` | P2 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF6Book.kt:77-86,109-138` processSections、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:121-159` getChapterListKF6 | 非空且无分页标记的 KF6 输入可能无节可读 | 建末节以此前匹配到分页为前提 | 中 | 限既有 KF6 支持面 |
| `F53-11` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:217-227` checkLocalBookFileExist、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt:66-69` readUmd | 重开和坏头重试时流归还不确定，切书后句柄可能滞留 | 探测和解析未限定使用期，长寿命对象缺确定释放点 | 中 | 在读资源、关闭次序 |

### 原件与书籍身份

**F53-01**　`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderMoreActionsSheet.kt:369-370`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ContentEditSheet.kt:139-146,190-201` → `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1097-1107` → `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadContentEditDelegate.kt:122-160`。仅本地 TXT 展示复选框，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadContentEditContract.kt:21` 默认关闭。设原段尾为 E，后文恰有 1,048,577 字节，计入章名和换行后新段缩短 1 字节。第一轮读 [E+1,E+1,048,577)，写 [E,E+1,048,576)。第二轮读 E 时原字节已被 E+1 覆盖，连续两个不同字节即可判别。即使每次系统调用都足额成功仍成立。增长时向后搬移应保持逆序。另有短读写和空描述符分支，`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookChapterDao.kt:57-58` 只移动后续章节，不能修补实际丢失的字节。保存前就可能更新标题，写失败仍可写 nb 并重载。默认缓存编辑和文档打开均不触发以上写回。

**F53-02**　`libraries/reader/app/src/main/java/io/legado/app/utils/compress/LibArchiveUtils.kt:236-275` 及 `libraries/reader/app/src/main/java/io/legado/app/help/ReaderScriptFile.kt:38-42` 保留解包子目录并收回归档。以纯文字归档内甲、乙两个目录各一份同名 TXT 为例，两个文件到保存步骤均取 it.name。`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderExternalBooks.kt:26-29` 校验短名，不检查业务归属。默认目录已有第三份同名原件时，普通文件分支的 FileOutputStream 在首字节复制前即可截断。SAF 分支查找既有文档再开输出流，具体截断语义取决于提供方。旧书架目录能回滚，旧字节不能靠分块重放恢复。原压缩包和被覆盖的保存目标应分别比对。

**F53-03**　`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:213-215,744-745,854-855,875-879` 订阅本地集合，但取单书只按 originName，未限定 URL，也没有消歧。现有可读 A，另一个目录下有同名 B，B 未占键。页面先把 B 标成已入架，点击触发重绑。`libraries/reader/app/src/main/java/io/legado/app/help/book/BookExtensions.kt:155-172` 对空目标直接放行，随后删除 A 的目录并以 B 插入副本。若 B 为空或损坏，点击路径没有普通导入的 size 检查，失败后 A 原文件仍在而旧键已丢失。冲突时仓库还可能返回原书，搜索重开在同文件 210-233、246-268 行拒绝迁键却返回候选 URI。需同时检查读到的字节和库中的键。`libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalBookImportPlannerTest.kt:12-103` 覆盖判据，`libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderDocumentReadTest.kt:95-155` 覆盖文档同名与空输入，都未走此普通点击链。

### 字节、片段与最后一章

**F53-04**　设已选 UTF-8、规则为空、无 BOM、9,001 个单字节字符、无换行，按 `libraries/reader/app/src/main/java/io/legado/app/domain/model/settings/ReadSettings.kt:38` 默认 3,000 与每字估算 3 得 9,000。一次读满时，先保留 3，再读 8,998。本轮取完 9,001，strLength 为零，未进设置 bufferStart 的分支。EOF 后仍将 3 加到末章，end 变成 9,004。小于阈值时余量分支会执行。另需验证非 UTF-8 宽字符换行和 512,000 字节边界，单字节 0x0A 不能证明 UTF-16 分段对齐。

**F53-05**　取完整 8,388,608 字节窗口 [0,N)。下一章 [N,N+4) 既不满足 start 大于 bufferEnd，也不满足跨界分支的 start 小于 bufferEnd，copyInto 尝试从 N 读到 N+4。反向翻页时 end 等于 bufferStart 同理。即使改正等号，流可用估值为零、只跳过部分、只读一段时仍会出现零填充或错位。此处假设目录合法，独立于 F53-04。

**F53-06**　`libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:180-198` 在添加新章时才给上一章填 nextUrl，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/RuleDataInterface.kt:32-34` 缺项返回空串。末章有合法当前位置而无后继，第一次取文即返回空串，其后只追加后继节。若当前恰为最后一节，则没有后继可补。现有 skip 卷头本来就可空。`libraries/reader/app/src/test/java/io/legado/app/model/localBook/MobiFileCssTest.kt:10-63` 只校样式和投影，不能证明原始节取得完整。

**F53-07**　导航依次指向 A.xhtml 的 start 和 B.xhtml 的 end，A 里另有正常节点也叫 end。`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBookSemanticHtml.kt:53-69,96-110` 只在传入文档中找节点。A 的同名节点会提前截断本章，即使 B 前缀随后被正确补入，A 的尾部仍缺失。两个锚均在 A 时原逻辑有用，需保留。`libraries/reader/app/src/test/java/io/legado/app/model/localBook/ReaderEpubFileContractTest.kt:20-24` 的 EPUB 2/3 夹具与同资源分章应作为正例保留。

### 重开时如何辨认旧内容

**F53-08**　首次缓存未命中，已建目录的 EPUB 读取资源抛异常时，返回的诊断文字被当作正文，写进 nb。下次同键同章先返回非空文件，即使提供方已恢复也不会触发这次正文重读。`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:221-231` 可选呈现已有单独取消处理。修复不得按中文错误前缀批删旧缓存，该前缀可能就是用户文本。

**F53-09**　保持 UMD 解析对象未被同类书挤出，将同一 URL 的两章版本换成三章版本，再由系统选择器重导。普通导入调用 upBookInfo，伴生对象仅换 Book，旧 UmdBook 继续提供两章。目录即使已经清零并重建，仍可能再次写成两章并更新时间，冷开后若时间不再大于它就会跳过重建。PDF 原子替换后原描述符仍可能指旧文件，EPUB/MOBI 懒读结果还受提供方行为影响，分别待验。仅手动清理某两种格式不足以覆盖此路径。

**F53-10**　KF6 无 pagebreak 且无 NCX 时，nextStart 保持 0，sections 没有元素，卷首 firstOrNull 无结果，总入口将空目录明确拒绝。有 NCX 也须检查 filepos 能否映射到节。是否有这类应支持的有效历史样本仍待核，所以按 P2 处理，不能以合成标题页掩盖无效正文。

**F53-11**　探测返回的流没有移交，UMD 的 `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java:29-65` 同步解析也未关闭输入。对照 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:266,356-359` 的 use。长寿命资源另看 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:77-79,429-431`、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt:107-110,226-228`、`libraries/reader/app/src/main/java/io/legado/app/lib/mobi/MobiBook.kt:434-440`、`libraries/reader/app/src/main/java/io/legado/app/lib/mobi/PDBFile.kt:44-47`、`libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/zip/AndroidZipFile.java:271-290`。存在 close 或终结方法，不能假定切书就调用。EPUB 返回的图片流在退出同步方法后仍要消费，不能在返回之前直接关底层 ZIP。尚无常驻句柄数或耗尽证据。

## 5. 分阶段打磨与重构方案

以下为静态建议，未授予实施权限。文件按单一写者划分，同一工单可分多个提交。前两项先防止不可恢复的写入，再切换读取端。所有新增测试文件均为拟建。工单中的 F 与 V 同尾号。

### 第一阶段　先保护原件和身份

| 责任单与唯一负责人 | 独占文件 | 实施、验收与回滚 |
| --- | --- | --- |
| 53-A 阅读正文保存维护者，F53-01、08 → V53-01、08 | `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadContentEditDelegate.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ContentEditSheet.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/model/localBook/TxtSourceCommitTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/localBook/EpubCacheFailureTest.kt` | 保存前冻结已加载书键、章 URL、旧区间和来源版本，写前复查。只改缓存沿原入口，源写入须完成下文的整件校验，成功后再确认标题、偏移及 nb。失败保留编辑内容并沿已有通道报错。接入 53-B 的读取结果后仅正文成功分支可写缓存。撤消费端时保留拒绝不安全写入与异常隔离 |
| 53-B 阅读导入维护者，F53-02、03 → V53-02、03，同时提供 F53-08、09 的总入口 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBookImportPlanner.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/book/BookExtensions.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/import/local/ImportBookViewModel.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/model/localBook/ArchiveImportCommitTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalRebindIdentityTest.kt` | 以完整键查目标，按名仅找候选。可读异址文件保持独立，缺失且唯一、同源、通过原规则才迁移，失权或冲突不得返回其他书。事务内复查占位，提交后再处理缓存。归档先核全体目标，处理策略见下。撤迁移前排空任务，保留旧键和未决副本 |

**53-A 的发布顺序。** 先在可丢弃副本验证 `prefix + encodedChapter + suffix`。区间须满足 `0 ≤ start ≤ end ≤ size`，编码不可无声替换。若沿用分块搬移，缩短从前向后，增长从后向前，只在副本上处理，逐次核实 pread 和 pwrite 实际返回数。核对未编辑首尾逐字节相等、总长差值、章标题换行及所有后续偏移。只在能保持来源身份、同卷原子发布且有可验证回退副本时替换。SAF 不具备这些保证、无写权、版本变动或原件不可读时，在触碰源前明确拒绝，不转成缓存成功。用阅读原有写者排空读写，原件和库存在两个提交点，旧副本保留至两边及缓存核准。数据库提交失败时核对版本再恢复，进程中断或恢复证据不足时停写保留现场，未证明可恢复前不启用替换。

**53-B 的发布顺序。** 对归档完整条目按规范路径核对，保留原短名政策，展平后同名、已有不同来源目标或归属不明一律在写前报冲突。重解仅在目标和来源唯一对应时沿用原入口，拒绝子串选中多项。先暂存本次唯一副本，读回校验后才发布，分块重放复用已确认结果，不把别的文件当本次产物。不改变脚本和 Web 共享保存 API 的参数、路径或授权。迁移只传已验证的候选给原事务，普通读探测不触发错误主键下读取。53-B 将真实异常与取消向上抛出，保留 null 缺失与空串合法页，53-A 同批验证消费者和错误呈现。

### 第二阶段　按格式修正取段

| 责任单与唯一负责人 | 独占文件 | 实施、验收与回滚 |
| --- | --- | --- |
| 53-C TXT 解析维护者，F53-04、05 → V53-04、05 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/model/localBook/TxtSplitBoundsTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/localBook/TxtWindowReadTest.kt` | 把本轮已消费与下一轮保留量分开，全部分配后保留量置零。按编码完整字符或换行边界结算原始字节，预读、跨窗、受限段均核实实际量。只有 start ≥ 缓存起点且 end ≤ 已读末端才复用，跳过和读取须完整，早 EOF 报错且不发布窗口。撤窗口优化与切分分别进行，拒绝越界旧段 |
| 53-D Kindle 格式维护者，F53-06、10 → V53-06、10 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF8Book.kt`、`libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF6Book.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/model/localBook/Kf8LastSectionTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/localBook/Kf6SectionMapTest.kt` | KF8 仅在 nextHref 为空时取当前 fid/off 到节末，保留后继节遍历，非空非法地址明确失败。KF6 先用有效历史样本核定无分页文本的原支持合同，仅在原有可证边界内按实际文本长度结算末段，无法确认则保留显式拒绝。按变体撤回，不改 NCX、压缩器及存储的 href |
| 53-E EPUB 资源维护者，F53-07 → V53-07，承接 F53-09、11 的 EPUB 端 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/model/localBook/EpubCrossResourceTest.kt` | 仅当起止资源相同时将 endFragmentId 传给首资源；跨资源仍由末资源裁剪，容器不参与。正文及可选呈现复用此判断。统一关闭封面输出并按 53-F 协议退还 ZIP。裁剪与关闭分开撤，不覆盖用户编辑缓存 |

### 第三阶段　重开和资源释放

| 责任单与唯一负责人 | 独占文件 | 实施、验收与回滚 |
| --- | --- | --- |
| 53-F 本地解析生命周期维护者，F53-09、11 → V53-09、11 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt`、拟建 `libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalFormatRevisionTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalInputLifetimeTest.kt` | 短流由取得者 use，解析器在明确重导或检测修改时以原阅读会话的版本失效，重开前释放不再被引用的旧代。构造失败直接归还未移交的句柄。回滚先停新建、等在途读完、逐实例释放，短流关闭独立保留 |

53-F 定义内部 `invalidate(bookUrl)` 的调用约定，53-B 仅在总入口集成，53-E、53-F 各自实现对应格式。不能以新 Book 对象引用替代文件修订。新目录与实际正文同代才发布。EPUB 图片流交给原消费者时保留使用计数，外层 close 再释放，PDF 先关页再由渲染器释放已接管的描述符，MOBI 走现有 MobiBook.close。禁止关闭时再访问会触发懒加载的 getter。UMD 数据已读入内存，输入不跨会话保留。

**并单。** W025 独占 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt` 及 `libraries/reader/app/build.gradle.kts`。确需事务、状态刷新、错误回调或测试接线时，接口要求交 W025 合并后再接入。W010 独占 `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java`，本篇只收回调用方流。53-A 统一处理 BookHelp.kt，后续下载对账只交断言，53-B 统一处理 LocalBook.kt。第 51 篇的排版、检索与书签定位不进入本篇写集。

## 6. 兼容性、风险与红线核对表

| 条款 | 保持不变 | 停止及回退条件 |
| --- | --- | --- |
| R48-01、03、04 | 自有 APK 0.1.0/1、自有库 0.1.0，包、命名空间、历史路由、AIDL/JNI、协议及许可不变。reader 不依赖 app | 不触碰 Nightmare 执行器和命名空间、WebToApp 独立壳与上游来源锁，terminal 仅父仓。发现越界即撤接线 |
| R48-02、06 | 阅读独占书架、章表、进度。保留 bookUrl、变量、缓存新旧布局、存储目录和只读交接。ObjectBox 5.4.2、UID 和备份均冻结 | 不升级 schema，不清库。旧目录须先证明失配再沿既有刷新流程重取。无法区分旧编辑与自动缓存时保留原件并明确报告 |
| R48-07、08 | 离线输入和固定资源保留，本机缺失输入不立项。保留历史夹具、工作记录、README 双语及署名 | 禁止以重下载、批删缓存、改语言或扩大授权解决问题。仅清本次可识别且无使用者的临时副本 |
| R48-05、09、10 | 受信工具链、基线和写锁按原工单，只有独立批准后才实施验证 | 无完整输入、混用真实书库、无法回滚时停止。记录匿名类别与计数，禁止记录正文、真实 URI 或密钥 |

## 7. 防退化制度与自动化守卫设计

1. 53-A、53-B 先建立失败前后对照。只用生成的书和可丢弃目录，将原件长度与字节、书键、章表、分组、章序、进度、nb 分别断言。对首次写、跨块、提交前、提交后注入失败。正例是成功后一次发布且能离线重开，反例是库回滚但文件已截断，或只读到新缓存就宣布成功。
2. 53-C、53-D、53-E 对段首、段中和段尾放不同合成标志，顺读、逆读、直跳末章分别对照。TXT 使用输入原始字节作真值，测试不复用生产切分逻辑计算期望。EPUB 以资源和片段二元组为边界，KF8 逐节核标志出现一次。合法空白、卷头 skip、空目录、坏引用分别断言，不能用统一的非空判据。
3. 53-F 用可计数的假提供方区分打开、移交、归还、借用期间提前关闭。每次测试结束在 finally 恢复阅读 Context、DI、数据库、解析器及临时文件。`libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderDocumentReadTest.kt:58-92,205-233` 可参照，测试提供方末尾代关不能计作生产代码已关。
4. 每项在改前应能复现对应反例，在改后保留正常样本。`libraries/reader/app/build.gradle.kts:130-146,154-174` 显式 --tests 时不走无筛选分池。按类名与 XML 核有实际断言运行，缺类、零用例、跳过或只有构建成功均不得签收。现有 `libraries/reader/app/src/test/java/io/legado/app/help/book/BookHelpChapterCacheTest.kt:35-72` 保护历史缓存读取与失效。

## 8. 后续实测与 `verification_pending` 清单

下列 11 个测试类均为拟建，当前不存在。共同前提为另行批准实测、在产品根备好锁定工具链和离线依赖、完成对应夹具并隔离个人书库。命令供实施阶段使用，本次均未执行。Robolectric 只验逻辑。涉及真实 SAF、PFD、页图及进程重启的项目，另需在已授权隔离设备用相同副本走第 2 章入口，关闭页面后重开，再正常退出并重启进程，按同行标准独立判定。无现场证据维持待验。

| 编号 | 状态 | 发现与工单 | 额外前提 | 建议命令 | 样本、通过与失败判据 |
| --- | --- | --- | --- | --- | --- |
| V53-01 | verification_pending | F53-01 · 53-A | 可丢弃的可写 TXT 副本与只读提供方 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*TxtSourceCommitTest" --no-daemon --console=plain` | 后文 1 MiB 前后各差 1 字节，正文增、减、等长，注入短读写和提交失败。通过须未编辑段逐字节相等，冷开偏移正确，拒绝时原件未变且不报成功。任一丢字、标题先提交或只改缓存伪装写回即失败 |
| V53-02 | verification_pending | F53-02 · 53-B | 合成无图归档与独立文件、SAF 目标 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ArchiveImportCommitTest" --no-daemon --console=plain` | 两子目录同名、已有同名原件、唯一短名、复制中断后重放。通过须唯一目标可重开，冲突零写，失败后旧文件和旧条目仍可读。任一已有目标缩短或重复发布即失败 |
| V53-03 | verification_pending | F53-03 · 53-B | 临时 Room、可调授权的双目录和文档入口 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalRebindIdentityTest" --no-daemon --console=plain` | A 可读、A 确认缺失、暂失权、B 损坏及目标已占五组。通过须点击可读同名副本不迁 A，唯一确认失效才迁且重建，失败后恢复权限仍可读 A，文档按键复用。串书、错进度或失败迁键即失败 |
| V53-04 | verification_pending | F53-04 · 53-C | 固定编码、规则与阈值的临时输入 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*TxtSplitBoundsTest" --no-daemon --console=plain` | UTF-8 无 BOM 的 8,999、9,000、9,001 字节，另测 BOM、GB18030、UTF-16LE/BE、跨 512,000 字节和代理对。通过须可读区间单调、末端等于实际 EOF，重开无错字。越界、丢尾、假补零或断码即失败 |
| V53-05 | verification_pending | F53-05 · 53-C | 可控短跳过、短读和 available 的输入流 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*TxtWindowReadTest" --no-daemon --console=plain` | 顺逆读恰邻 8 MiB 窗口、跨窗、估值零、提前 EOF。通过须足量输入与独立原文切片一致，缺字节时明确失败且旧缓冲不发布。不完整缓存、越界或错位即失败 |
| V53-06 | verification_pending | F53-06 · 53-D | 自制可读 KF8 与双格式容器 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*Kf8LastSectionTest" --no-daemon --console=plain` | 同节两锚、末章非零 off、单节无后继、卷头 skip、非法下一地址。通过须末段标志一次，卷头合法为空，非法非空引用明确报错。漏首段、重复或错误被当末章即失败 |
| V53-07 | verification_pending | F53-07 · 53-E | 现有 EPUB 2/3 资源及自制多文件导航 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*EpubCrossResourceTest" --no-daemon --console=plain` | 两文件复用 end、同页起止、无导航有 spine、两者全空。通过须正文和呈现边界一致，跨页尾句保留，空目录明确拒绝。裁掉尾句、吞入下章或空表成功即失败 |
| V53-08 | verification_pending | F53-08 · 53-A | 可人工令资源读取一次失败的临时 EPUB | `.\gradlew.bat :reader:testDebugUnitTest --tests "*EpubCacheFailureTest" --no-daemon --console=plain` | 先断读再恢复，分别留空白卷头、真实同前缀文本和旧编辑 nb。通过须失败时不落诊断正文，恢复重开显示原文并保留真实历史内容。错误固化、误删或把取消记成功即失败 |
| V53-09 | verification_pending | F53-09 · 53-F | 同址可替换的四格式样本及临时 Room | `.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalFormatRevisionTest" --no-daemon --console=plain` | UMD 两章变三章、PDF 10 页变 11 页、EPUB 与 MOBI 同标题换正文，另测同址未变。通过须明确重导后热开冷开目录和正文同代，原键与进度保留。旧页图、过期目录或重复建书即失败 |
| V53-10 | verification_pending | F53-10 · 53-D | 来源清楚且确认在既有支持范围的 KF6 对照样本 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*Kf6SectionMapTest" --no-daemon --console=plain` | 无分页无 NCX、仅 NCX、正常分页、空文本、Windows-1252 和 UTF-8。通过须已支持样本首尾标志完备、空输入明确拒绝。有效书丢节或假造成功即失败，缺符合合同样本保持待验 |
| V53-11 | verification_pending | F53-11 · 53-F | 计数提供方及另行授权的隔离设备 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalInputLifetimeTest" --no-daemon --console=plain` | 百次重开、UMD 坏头、PDF 构造失败、持 EPUB 图片流切书、MOBI 交替。通过须探测流逐次归还，使用中的流可读，退出排空后计数回基线。提前关闭、未归还或依赖强制 GC 即失败 |

基线复查另用现有类 `.\gradlew.bat :reader:testDebugUnitTest --tests "io.legado.app.model.localBook.*" --tests "*ReaderDocumentReadTest" --tests "*BookHelpChapterCacheTest" --no-daemon --console=plain`。对照原 6 个本地解析类、文档及缓存两类的结果，保留原始夹具。新增测试数量另列，不能用拟建类替代历史回归。

### 可核验源码摘录

#### F53-01 · BookHelp.saveToLocalTxt

`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:326-330`

```kotlin
                            val readSize =
                                if (pos - end > buffer.size) buffer.size else (pos - end).toInt()
                            Os.pread(fd, buffer, 0, readSize, pos - readSize)
                            Os.pwrite(fd, buffer, 0, readSize, pos - readSize + diff)
                            pos -= readSize
```

连续两轮都从末端向前取源块，目标偏移带符号。负差值且仍有下一块时，要比对尚未读取的边界字节和整段尾部。

#### F53-01 · BookHelp.saveText

`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:256-260`

```kotlin
                saveToLocalTxt(book, bookChapter, content)
                TextFile.clear()
            } catch (e: Exception) {
                AppLog.put("修改本地TXT失败: ${e.localizedMessage}", e)
            }
```

异常到此只记诊断，后续缓存写入仍可执行。验收须分别核原件、目录、缓存，不能用编辑框回显替代。

#### F53-02 · LocalBook.importArchiveFile

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:430-433`

```kotlin
        return files.map {
            saveBookFile(FileInputStream(it), saveFileName ?: it.name).let { uri ->
                importFile(uri).apply {
                    //附加压缩包名称 以便解压文件被删后再解压
```

不同子目录下的文件在此只剩短名。须在第一次写前证明所有目标唯一且可安全发布。

#### F53-02 · LocalBook.saveBookFile

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:609-613`

```kotlin
                    val treeFile = File(treeUri.path!!)
                    val file = treeFile.getFile(fileName)
                    FileOutputStream(file).use { oStream ->
                        it.copyTo(oStream)
                    }
```

直接文件分支打开目标再复制。目标已存在时先截断，后续读取失败无法由数据库事务恢复原件。

#### F53-03 · ImportBookViewModel.uiState

`libraries/reader/app/src/main/java/io/legado/app/ui/book/import/local/ImportBookViewModel.kt:198-203`

```kotlin
        val localFileNames = localBooks.asSequence().map { it.originName }.toSet()

        val docs = state.sourceDocs.map { fileDoc ->
            ImportBook(
                file = fileDoc,
                isOnBookShelf = !fileDoc.isDir && fileDoc.name in localFileNames
```

书架命中按文件名投影，路径尚未参与判断。异址同名的可读副本同样能走点击打开分支。

#### F53-03 · BookImportRepository.findAndRebind

`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt:45-49`

```kotlin
            val reboundBook = book.copy(bookUrl = filePath, latestChapterTime = 0)
            appDb.runInTransaction {
                appDb.bookChapterDao.delByBook(book.bookUrl)
                appDb.bookDao.replace(book, reboundBook)
                BookHelp.updateCacheFolder(book, reboundBook)
```

目标通过检查后旧目录与主键会一起变更。事务能防止部分数据库写入，无法证明迁移对象选对。

#### F53-04 · TextFile.analyze 的分配循环

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:425-431`

```kotlin
                        strLength -= (end - chapterOffset)
                        //设置偏移的位置
                        chapterOffset = end
                    } else {
                        buffer.copyInto(buffer, 0, length - strLength, length)
                        length -= strLength
                        bufferStart = strLength
```

正好耗尽时剩余量直接为零，跳过保存余量的 else。核对残留计数能否被带到尾部。

#### F53-04 · TextFile.analyze 的尾章合并

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:449-452`

```kotlin
                val wordCount = lastChapterWordCount + content.length
                toc.lastOrNull()?.let {
                    it.end = it.end!! + bufferStart
                    it.wordCount = StringUtils.wordCountFormat(wordCount)
```

小余量并入已有末章。若实际余量是零而计数仍是先前预读数，末端会越过文件末尾。

#### F53-05 · TextFile.getContent

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:122-126`

```kotlin
        if (txtBuffer == null || start > bufferEnd || end < bufferStart) {
            LocalBook.getBookInputStream(book).use { bis ->
                bufferStart = txtBufferSize * (start / txtBufferSize)
                txtBuffer = ByteArray(min(txtBufferSize, bis.available() - bufferStart.toInt()))
                bufferEnd = bufferStart + txtBuffer!!.size
```

等于当前缓存右端的起点也需要换窗。分配依据还须区分可立即读取的估计值与文件总长。

#### F53-06 · KF8Book.getTextByHref

`libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF8Book.kt:119-122`

```kotlin
    fun getTextByHref(href: String, nextHref: String): String {
        val pos = parsePosURI(href) ?: return ""
        val nextPos = parsePosURI(nextHref) ?: return ""
        val index = getIndexByFID(pos.fid)
```

当前锚点有效时，末章仍可能没有下一锚点。应保留当前位置到当前节末的内容，并与非法的非空引用分开处理。

#### F53-06 · MobiFile.getContentKF8

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:256-260`

```kotlin
        val sb = StringBuilder()
        sb.append(kf8Book.getTextByHref(chapter.url, nextSectionHref))
        while (true) {
            if (nextPos != null && section.frags.any { it.index == nextPos.fid }) {
                break
```

首段只从该调用进入，后续循环转向后继节。用最后一节中部起读的单独标记检查漏段。

#### F53-07 · EpubFile.parseMenu

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:414-417`

```kotlin
                chapterList.lastOrNull { !it.url.startsWith("epub-toc://") }?.apply {
                    endFragmentId = chapter.startFragmentId
                    putVariable("nextUrl", chapter.url)
                }
```

上一章保存下一资源的片段 ID 和完整地址。裁剪时两个字段应配合使用，片段 ID 只在所属资源内有效。

#### F53-07 · EpubFile.getContent

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:145-149`

```kotlin
                elements.add(
                    getBody(res, startFragmentId, endFragmentId, presentation)
                )
                // 不是最后章节 且 已经遍历到下一章节的内容时停止
                if (!isLastChapter && res.href == nextChapterFirstResourceHref) break
```

第一个资源收到两个片段，随后才判断是否同一文件。跨文件复用锚名时应保住首文件的同名节点及其后正文。

#### F53-08 · LocalBook.getContent

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:208-212`

```kotlin
        } catch (e: Exception) {
            e.printOnDebug()
            AppLog.put("获取本地书籍内容失败\n${e.localizedMessage}", e)
            "获取本地书籍内容失败\n${e.localizedMessage}"
        }
```

异常分支产出非空字符串。诊断应走独立失败路径，合法空页和真实文字继续保留。

#### F53-08 · BookHelp.getContent

`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:896-900`

```kotlin
        if (book.isLocal) {
            val string = LocalBook.getContent(book, bookChapter)
            if (string != null && book.isEpub) {
                saveText(book, bookChapter, string, notifyContentChange = false)
            }
```

这里的 EPUB 分支只检查非空引用，后续保存还会排除空串。非空错误文案依然满足两个条件。

#### F53-09 · UmdFile.getUFile

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt:19-23`

```kotlin
            if (uFile == null || uFile?.book?.bookUrl != book.bookUrl) {
                uFile = UmdFile(book)
                return uFile!!
            }
            uFile?.book = book
```

同一 URL 只换书籍引用，已解析的章节集合仍可复用。更换同址文件后应以新标题与正文验证刷新。

#### F53-09 · PdfFile.getPFile

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt:35-39`

```kotlin
            if (pFile == null || pFile?.book?.bookUrl != book.bookUrl) {
                pFile = PdfFile(book)
                return pFile!!
            }
            pFile?.book = book
```

同一 URL 没有触发重新开渲染器。替换文件后要分别核页数和实际页图。

#### F53-10 · KF6Book.processSections

`libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF6Book.kt:123-127`

```kotlin
        if (nextStart > 0) {
            val last = sections.lastOrNull()
            val index = sections.size
            val start = nextStart
            val length = available - start
```

尾节依赖之前发现的分页标记。无标记时应核已有目录与节是否可对应，不能把非空书体当成有效空白页。

#### F53-11 · ReadBookLoadDelegate.checkLocalBookFileExist

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:217-220`

```kotlin
    private fun checkLocalBookFileExist(book: Book): Boolean {
        try {
            LocalBook.getBookInputStream(book)
            return true
```

探测成功后直接返回，流未交给后续解析器。正常打开和已有目录重开都应完成一次对应关闭。

#### F53-11 · UmdFile.readUmd

`libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt:66-69`

```kotlin
    private fun readUmd(): UmdBook? {
        val input = LocalBook.getBookInputStream(book)
        return UmdReader().read(input)
    }
```

UMD 同步解析返回的是内存对象。调用方应在成功、坏头与中途失败三条路径收回输入流。
