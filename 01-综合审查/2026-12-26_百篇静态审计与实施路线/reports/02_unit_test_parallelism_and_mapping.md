---
id: "02"
wave: 1
title: "单测二阶提速与定向选测补盲"
category: "构建与测试治理"
scope: ["libraries/reader/app", "apps/android", "libraries/nightmare", "libraries/webtoapp", "libraries/agent-runtime-contract", "apps/codex-runtime", "apps/antigravity-runtime", "tools/android/select_targeted_tests.py", "ci/test/test_select_targeted_tests.py"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 4
verification_pending_items: 8
---

# 02 单测二阶提速与定向选测补盲

先补定向选测的漏选，再做两项小实验。阅读模块仅让 3 套进入复用试验，主应用先改有明确定时竞态的测试。现有材料无法证明哪 30 个套件实际最慢，也不足以批准任何套件直接转池。

导航：[范围](#scope) · [分池及候选表](#profile) · [根因](#cause) · [发现](#findings) · [工单](#plan) · [兼容](#compat) · [守卫](#guards) · [验证](#verify)

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

- 产品仓相对路径按 YAML 中的 HEAD。历史实测来自 `docs/TODO/android_focus/index.md:5` 至 12 的 2026-12-26 记录。上一轮已完成阅读分池、Locale 恢复、主应用内存夹具和选择器初版。保留已有修复，不重新主张这些收益。报告仓 `work/20261226-blueprint-d-ui-gaps/blueprint.md:110` 和 `work/20261226-blueprint-e-perf-apk/blueprint.md:55` 已把定向入口用于 UI 与性能回归，本篇核验这个入口实际会漏掉哪些消费者。
- 已对照两仓 AGENTS、产品 CONTEXT、`settings.gradle.kts:26` 至 60、各被测模块构建接线、`tools/android/README.md:49` 至 56、选测源码及其 Python 测试。只用文件读取、rg 和 PowerShell 文本统计。无构建、脚本执行、网络、设备或真实账户操作。terminal 仅看父仓注册。未跟踪工具链、二进制和构建输出不作缺陷。
- 复现方法为按阅读构建脚本相同两个根、扩展名、大小写敏感的 @Test 子串和完整标记正则取交集，再核顶层类、导入、字符串及释放路径。App 对测试根的 Kotlin/Java 全文本统计，候选排序另设注解门槛。脚本按单路径输入手工走分支并反查调用方，文中预测命令集合均未执行。无新功能、依赖升级或产品行为调整。

<a id="profile"></a>

## 2. 现状量化画像与热点分布

### 2.1 扫描分母和历史参照

单元格为命中文件数/词法出现数。@Test 含全限定 org.junit.Test，sleep 只计 Thread.sleep，时钟只计 System 对应方法，delay 与 runTest/Blocking 按调用名和后接括号或代码块匹配。只扫 .kt、.java，排除资源、生成文件、上游未直接接线的副本和设备测试。Nightmare 只列手写 test 根，`libraries/nightmare/build.gradle.kts:64` 的生成源另需主机实测。

| 模块及目录 | 文件 | @Test | sleep | currentTimeMillis | nanoTime | delay | runTest | runBlocking |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| :app · apps/android/src/test/java | 1195 | 1186/7538 | 11/20 | 15/28 | 37/75 | 28/61 | 104/756 | 171/728 |
| :reader · libraries/reader/app/src/test/java | 470 | 464/2828 | 8/10 | 3/7 | 4/7 | 7/13 | 26/145 | 74/452 |
| :reader · libraries/reader/app/src/testComic/java | 8 | 8/33 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 3/16 |
| :webtoapp · libraries/webtoapp/src/test | 5 | 5/17 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 2/4 |
| :nightmare · libraries/nightmare/src/test | 16 | 13/43 | 1/1 | 2/3 | 0/0 | 0/0 | 0/0 | 2/10 |
| :codex-runtime · apps/codex-runtime/src/test | 2 | 2/8 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| :antigravity-runtime · apps/antigravity-runtime/src/test | 4 | 3/21 | 0/0 | 0/0 | 0/0 | 1/1 | 0/0 | 2/7 |

- 当前阅读测试 478 个源文件，472 个含注解，2861 次注解。隔离命中 42 个文件、42 个顶层类、273 次注解，全部在 test/java。类与嵌套类各一个模式，共 84 个。其余 430 个带注解文件是热池候选。历史 XML 为 430 套 2613 例与 42 套 285 例，合计 2898 例、跳过 1。历史与静态计数单位不同，差额不得解释成漏跑。
- 主应用 1186 个含注解文件，历史 XML 为 1186 套 7565 例、14 跳过。两仓可见文件按 TEST-*.xml、profile*.html、test timing/duration/results 路径检索未找到可配对的原始套件时间表。`docs/TODO/android_focus/index.md:10` 至 11 仅给两轮 profile 测试任务 228.93/229.11 秒、番剧 64.235/60.699 秒和重试夹具 8.393/9.823 秒等样本。旧 353.0291462/305.4127498 秒是整次调用墙钟。并行 worker 上的套件时间不能相加为墙钟，历史失败轮也不宜作提速对照。
- `apps/android/build.gradle.kts:1292` 至 1304 保留 host JNI、3g 堆、每 250 类回收，默认并行度取逻辑核数四分之一并夹在 1–4，显式属性只限下界。阅读在 `libraries/reader/app/build.gradle.kts:133` 至 175 采用同类并行策略，热池 2g、forkEvery=0，完成后才跑每类回收的隔离池。不要假设两池同时执行或所有机器恒定四路。

### 2.2 阅读隔离逐套核验

`libraries/reader/app/build.gradle.kts:90` 的 readerIsolatedTestMarkers 命中如下。A 为 AppConfigStore.init（25 文件/25 次），K 为 startKoin（25/50，含导入和限定名），M 为 Dispatchers.setMain（12/12），R 为 ReadBook.replaceCurrentBook（3/4），P 为 System.setProperty（1/5），G 为 GlobalContext（1/1），LiveEventBus、TimeZone.setDefault 均为 0。文件可重叠。每行符号用标记列解码，位置为该套的实际调用行，清理行号沿用同文件。

试行为 3 套 41 注解，先做测试侧强制复位。B 为 6 套 36 注解，等待额外资源约束。S 为 1 套 38 注解，只评估拆分。H 为 32 套 158 注解，维持隔离。所有建议均须通过第 8 节的同进程顺序检验，未批准直接热池化。

| 编号 | 测试源与实际调用 | 注解 | 标记 | 处置 | 串扰面、已有清理与转池前提 |
| --- | --- | --- | --- | --- | --- |
| R01 | `libraries/reader/app/src/test/java/io/legado/app/core/ui/player/PlayerMorphHostInteractionTest.kt:63` | 1 | A+K | H | 手势宿主依赖封面仓储，170–171 销毁 Activity 后停 Koin。须覆盖 setup 抛错、动画收尾与 A 所绑定的配置上下文复位。 |
| R02 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/ReadRecordRepositoryTest.kt:36` | 20 | A | H | 合并阅读记录，43 仅关库。证明记录开关路径不读 A 后方可去 init，否则守住冷池。 |
| R03 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/ReadRecordStatisticsConsistencyTest.kt:37` | 4 | A | H | 统计与跨设备去重，47 仅关库。对调两组数据，验证无前例偏好和日期环境依赖。 |
| R04 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/ReadStyleThemeTransferTest.kt:45` | 6 | A+K | H | 主题导入与规则导出，75–76 关库停 Koin。需证保存队列空，第二组主题无旧规则。 |
| R05 | `libraries/reader/app/src/test/java/io/legado/app/domain/usecase/FindBookshelfConflictUseCaseTest.kt:30` | 7 | A | H | 冲突查询，46 关库。以空作者和重复作者逆序验证，先查 DAO 初始化是否依赖 A。 |
| R06 | `libraries/reader/app/src/test/java/io/legado/app/domain/usecase/ResolveBookshelfConflictUseCaseTest.kt:43` | 3 | A | H | 迁移与并存，67 关库且 179、185 有 stub。须验证走桩以外的配置访问，保留缺目录取消分支。 |
| R07 | `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderDocumentReadTest.kt:64` | 5 | A+K | H | 87–92 清 Epub/Text、描述符、DB、Koin 和 Context。须把失败路径分层释放，避免 A 留住旧文档目录。 |
| R08 | `libraries/reader/app/src/test/java/io/legado/app/feature/explore/ExploreKindSelectSheetTest.kt:64` | 4 | A+K | H | 分类弹层，76 停 Koin，119 起自带假仓库。等待弹层与脚本回调销毁，核清 A 消费者后再议。 |
| R09 | `libraries/reader/app/src/test/java/io/legado/app/feature/explore/ExploreMainViewModelTest.kt:47` | 6 | A+M | H | 57–58 清 ViewModel 并重置 Main。203 模拟迟到的规则处理，须等旧分类请求终止且 A 可回收。 |
| R10 | `libraries/reader/app/src/test/java/io/legado/app/feature/manga/translation/MangaTranslationViewModelTest.kt:23` | 35 | M | 试行 | 24 清 store 再 resetMain。用 finally 保证异常复位，共享测试调度器清空翻译、离屏恢复与取消任务。 |
| R11 | `libraries/reader/app/src/test/java/io/legado/app/feature/settings/manga/MangaConfigViewModelTest.kt:59` | 4 | M | 试行 | 60 清 store 再 resetMain。网关桩和配置流逐例建，失败路径也应 reset，验证观察者退出。 |
| R12 | `libraries/reader/app/src/test/java/io/legado/app/help/book/BookHelpImageFileTest.kt:48` | 12 | K | B | 69 停 Koin，211、215 有文件租约关闭。限定测试目录、检查重复关闭与改名后无租约，先证明 DI 无缓存。 |
| R13 | `libraries/reader/app/src/test/java/io/legado/app/help/book/ContentProcessorSemanticIntegrationTest.kt:84` | 20 | A+K | H | 107–111 取消 scope、删内容、还书和关 fixture。取消后 join 并隔离旧解析回调，A 仍是阻塞项。 |
| R14 | `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/HttpTtsAudioSynthesizerTest.kt:60` | 6 | K | B | 82–84 停 HTTP 服务并关库停 Koin，149 等待 owner。确认流关闭、配额回归、server 工作线程退出。 |
| R15 | `libraries/reader/app/src/test/java/io/legado/app/help/source/SourceVerificationHelpTest.kt:35` | 2 | K | B | 43 停 Koin，75 worker 限时 join。补超时后显式终止及存活断言，避免残留浏览器验证请求。 |
| R16 | `libraries/reader/app/src/test/java/io/legado/app/model/ParagraphBubbleForcedSourceTest.kt:94` | 4 | K | B | 92–106 类级 DI。58 缓存随 force 开关变化，先隔离网关和缓存，逆序验证 SVG 计数。 |
| R17 | `libraries/reader/app/src/test/java/io/legado/app/model/ReadAloudStopServiceTest.kt:35` | 2 | K | H | 51–57 还原所选类但把运行标记写为 false。须证明旧值和服务控制队列均恢复，不能只看 stopKoin。 |
| R18 | `libraries/reader/app/src/test/java/io/legado/app/model/ReadBookProgressUploadTest.kt:48` | 4 | R | H | 54–56 清书关库。106 换书，须验证迟到上传不能发布到后例，核章节、位置及当前快照。 |
| R19 | `libraries/reader/app/src/test/java/io/legado/app/ReaderScriptBoundaryTest.kt:149` | 10 | G+P | H | 149 真写宿主属性，159 无条件清键，179 仅是拒绝访问的脚本文本。须恢复原值并隔离脚本属性表。 |
| R20 | `libraries/reader/app/src/test/java/io/legado/app/service/HttpReadAloudParagraphResumeTest.kt:63` | 4 | M+K | H | 132–144 停服务、取消作用域、释放媒体会话、清 TTS 和自动保存。须排空下载、播放回调再重置 Main。 |
| R21 | `libraries/reader/app/src/test/java/io/legado/app/service/readaloud/PlaybackCapsuleGatewayAdapterTest.kt:49` | 6 | A+M | H | 51–55 保存 AudioPlay/ReadBook，64–73 恢复与强置服务标记。需校验双会话、A 与 Main 三方基线。 |
| R22 | `libraries/reader/app/src/test/java/io/legado/app/service/readaloud/ReadAloudBookSessionTest.kt:69` | 7 | A+M+R+K | H | 110–117 清运行态、提交 executor 栅栏、重置快照、清书关库。须核进度写入及后续投递，四种标记叠加。 |
| R23 | `libraries/reader/app/src/test/java/io/legado/app/service/ReadAloudChapterStopProgressTest.kt:49` | 4 | R+K | H | 107–119 停止、等保存并清回调。核定时器、章节索引、进度与 renderCallBack 都恢复后再试。 |
| R24 | `libraries/reader/app/src/test/java/io/legado/app/service/ReadAloudMediaSeekServiceTest.kt:43` | 2 | K | H | 79–85 取消服务、释放媒体、归零分钟并停自动保存。需对照播放和暂停 seek 后两种定时器。 |
| R25 | `libraries/reader/app/src/test/java/io/legado/app/service/TTSReadAloudSpeechWindowServiceTest.kt:52` | 2 | K | H | 91–95 清 TTS、取消作用域并停 DI。断言旧引擎的进度监听器在新窗口不再投递。 |
| R26 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/audio/AudioPlayViewModelInitializationTest.kt:47` | 3 | A+M | H | 57–60 清 ViewModel、还原歌词、关库重置 Main。仍需验证 AudioPlay 其他字段及 A 生命周期。 |
| R27 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderViewModelNavigationTest.kt:63` | 10 | M | B | 73–76 清 store、停图像加载器、关库复位 Main。逐层 finally，确认预取、旧重试回调不穿越。 |
| R28 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReadRecordAliasDelegateTest.kt:36` | 2 | A | H | 47 仅关库。别名冲突依赖 testScope，核对未知作者与空作者两组，保证任务排空且 A 不共享。 |
| R29 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ThemeListSelectionTest.kt:49` | 1 | A+K | H | 60 停 DI。重排后分享目标应保持原选中主题，需排空主题观察及 A，再按身份交叉复测。 |
| R30 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/readaloud/ReadAloudBarCapsuleInteractionTest.kt:61` | 1 | A+K | H | 174–175 销毁控制器停 DI。长按还原胶囊时核回调、封面请求和 A 隔离。 |
| R31 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/source/manage/BookSourceReorderScreenTest.kt:41` | 1 | A | H | 39–41 每例初始化 A。连续移动依赖挂起顺序，证实只用局部列表且无配置读取后再精简夹具。 |
| R32 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/toc/TocCacheRenameTest.kt:45` | 1 | A+M | H | 84–87 清 store、前后两份书缓存再 resetMain。需覆盖改名异常和残存 IO，A 仍常驻。 |
| R33 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/video/VideoPlaySessionTest.kt:104` | 17 | A+M+K | H | 147–151 停播、等写入、释放和清库。需证明播放器、会话回调和 A 归零，保留真实线程约束。 |
| R34 | `libraries/reader/app/src/test/java/io/legado/app/ui/config/ai/AiImageProviderViewModelTest.kt:31` | 2 | M | 试行 | 31 注入应用上下文，32 清 store 和 Main。核 runner 重绑、网关代理无残留，禁止调用收费服务。 |
| R35 | `libraries/reader/app/src/test/java/io/legado/app/ui/main/FloatingNavigationContentTest.kt:70` | 1 | A+K | H | 71 建 Room fixture，83–84 关库停 DI。网格与底栏多组布局需逐例销毁，A 未回收。 |
| R36 | `libraries/reader/app/src/test/java/io/legado/app/ui/main/my/MyWebServiceStateTest.kt:35` | 2 | M | H | 40–44 清 replay 并把 WebService 标志及地址置默认。须验证旧订阅数、初始地址和 Main 恢复。 |
| R37 | `libraries/reader/app/src/test/java/io/legado/app/ui/theme/ReaderPresentationTest.kt:721` | 38 | A+K | S | 719–757 一例装配 A 和 Koin，62 已复位设计。先隔离播放胶囊用例，余 37 个注解仍须验证间接依赖。 |
| R38 | `libraries/reader/app/src/test/java/io/legado/app/ui/theme/ReaderRefinementPresentationTest.kt:59` | 4 | A+K | H | 68–69 复原系统字号并停 DI。核字体与截图环境逐例还原，A 待处理。 |
| R39 | `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/AccessibilityRegressionTest.kt:66` | 5 | A+K | H | 66 全类初始化 A，141–176 局部 DI。先收缩需要封面的用例范围，保留各动画阶段可访问性断言。 |
| R40 | `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/menuItem/RoundDropdownMenuLazyTest.kt:56` | 1 | A+K | H | 58–69 注入封面用例，151–152 销毁控制器停 DI。先验证菜单弹窗、图像任务及 A 均无残留。 |
| R41 | `libraries/reader/app/src/test/java/io/legado/app/ui/widget/dialog/BottomWebViewDialogTest.kt:51` | 2 | A+K | H | 90–91 关库停 DI，139 停执行器，162 销毁控制器。核 WebView 请求和线程实际退出、A 不持旧上下文。 |
| R42 | `libraries/reader/app/src/test/java/io/legado/app/web/LegadoReaderCompatibilityTest.kt:45` | 2 | K | B | 60–61 关库停 DI，122、168 停 server。确认端口、请求和单例路由释放，保留旧书架协议断言。 |

### 2.3 主应用 Top 30 静态排查候选

从 1186 个带注解文件中，128 个至少命中以下前六项之一。计数字段依次为 Thread.sleep、waitUntil 或 waitForIdle、delay、System.nanoTime 或 currentTimeMillis、CountDownLatch 构造、withTimeout 或 withTimeoutOrNull、@Test、runTest。以词边界和调用括号匹配，UI 等待及 runTest 也匹配直接代码块。按 sleep 次数降序、第二至六项合计降序、相对路径升序取 30。锚点取首个 sleep，若无则取前六项最早命中。全根另计 UI 等待 18/114、门闩 29/60、限时 35/116。此口径刻意优先发现阻塞与同步假设，会漏掉无等待标记的 JNI、类加载、反射和渲染热点。T21、T28 也说明词频高未必实际执行。真实耗时榜留 V02-01。

| 编号 | 源文件与行 | 命中符号 | 八项计数 | 要区分的成本和改造边界 |
| --- | --- | --- | --- | --- |
| T01 | `apps/android/src/test/java/com/kiyori/feature/anime/AnimeScreenTest.kt:534` | Thread.sleep | 5/0/0/1/3/0/36/0 | 封面轮询与慢响应乱序。用响应闸门、帧推进及终态确认，保留真实绘制。 |
| T02 | `apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt:190` | Thread.sleep | 3/0/0/0/0/0/10/6 | runTest 内等待独立 IO 倒计时。注入单次 tick 等待，验证触摸后原任务失效。 |
| T03 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorLayoutTest.kt:224` | Thread.sleep | 2/0/0/5/0/0/2/0 | 两处 6 秒上界等待文档或预览。按状态流和主队列推进，渲染独立计量。 |
| T04 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt:147` | Thread.sleep | 2/0/0/0/2/0/2/0 | 阻塞读取和重试取消。将就绪信号移到实际读入或退避处，保留真实回环网络。 |
| T05 | `apps/android/src/test/java/com/kiyori/feature/chat/components/part/XmlImagePreviewTest.kt:62` | Thread.sleep | 2/0/0/1/0/0/5/0 | PAUSED 主线程与 Coil 解码。等待作业完成并泵主队列，不能同步堵住主线程。 |
| T06 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorDeepRegressionTest.kt:48` | Thread.sleep | 1/0/0/3/0/0/20/0 | 图像轮询。用期望状态结束，78 的 nanoTime 仅标识 URI。 |
| T07 | `apps/android/src/test/java/com/kiyori/data/anima/AnimaModelStoreTest.kt:36` | Thread.sleep | 1/0/0/2/0/0/4/0 | 进程锁握手。等子进程 ready 或退出，保留跨进程锁和真实超时，87 大包另受条件限制。 |
| T08 | `apps/android/src/test/java/com/kiyori/feature/files/OriginalImagePagerTest.kt:111` | Thread.sleep | 1/0/0/2/0/0/5/0 | 图片翻页的主 Looper 与解码并行。按加载信号推进，保留失败限时。 |
| T09 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorStateTest.kt:44` | Thread.sleep | 1/0/0/2/0/0/3/0 | 提取与第 6 项相同的状态等待，验证未到态时仍报告当前任务。 |
| T10 | `apps/android/src/test/java/com/kiyori/runtime/tools/javascript/JsBridgeErrorAndCancellationTest.kt:44` | Thread.sleep | 1/0/0/0/2/0/2/0 | 故意阻塞等待中断，73、77 两个门闩已控节奏。保持真线程，勿计为固定十秒。 |
| T11 | `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeDslWebViewControllerThreadTest.kt:62` | Thread.sleep | 1/0/0/2/0/0/5/0 | 等待 Future 需推进 WebView 主队列，以回调完成退出，保留线程身份断言。 |
| T12 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:437` | System.nanoTime | 0/0/10/12/2/8/24/0 | 431 大库基准须用真实时间。把导入、FTS 和合并与协程轮询分账。 |
| T13 | `apps/android/src/test/java/com/kiyori/runtime/tools/Wave2SuspendToolsCancellationTest.kt:108` | CountDownLatch | 0/0/0/4/1/19/23/0 | 取消多处超时为上界。用服务端 entered/reading 定位停顿，保持真实取消预算。 |
| T14 | `apps/android/src/test/java/com/kiyori/integration/imagegeneration/ImageGenerationLogTest.kt:67` | waitUntil | 0/19/0/0/0/0/11/0 | 日志加载依赖语义节点。聚合相同状态的查询，保留剪贴板与分页完成信号。 |
| T15 | `apps/android/src/test/java/com/kiyori/app/shell/KiyoriHomeTouchRegressionTest.kt:212` | waitForIdle | 0/17/0/0/0/0/7/0 | 主屏手势帧。定位重复 idle，不能跨手势删除同步。 |
| T16 | `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawerTest.kt:72` | waitForIdle | 0/14/0/2/0/0/4/0 | 抽屉投影与回调。以固定日期输入和事件断言区分时间展示及分页。 |
| T17 | `apps/android/src/test/java/com/kiyori/platform/util/stream/HotStreamFailurePropagationTest.kt:57` | withTimeout | 0/0/0/0/0/13/15/0 | 订阅数与 replay 的 yield 循环。用显式订阅就绪信号，保留背压竞态。 |
| T18 | `apps/android/src/test/java/com/kiyori/feature/chat/AiHeaderAndComposerRefactorTest.kt:125` | waitForIdle | 0/12/0/0/0/0/6/0 | 标题与输入 UI。量出每次 idle 前后布局变化，再合并同帧只读断言。 |
| T19 | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshLayoutKitTest.kt:218` | waitForIdle | 0/12/0/0/0/0/14/0 | 控件组合布局。按语义状态分组，字体和尺寸变化必须重新稳定。 |
| T20 | `apps/android/src/test/java/com/kiyori/feature/browser/BrowserSheetsAndNavigatorTest.kt:122` | waitForIdle | 0/9/0/1/0/0/7/0 | 浏览器弹层。visitedAt 为样本字段，固定时间不代替加载完成确认。 |
| T21 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliBrowseLiveTest.kt:29` | delay | 0/0/9/0/0/0/1/0 | 16 需授权。默认离线保留跳过，禁止去掉 600 ms 节流或计入离线收益。 |
| T22 | `apps/android/src/test/java/com/kiyori/runtime/tools/agent/PhoneAutomationCoordinatorTest.kt:76` | withTimeout | 0/0/0/5/0/4/9/0 | 控屏并发。保留 enter/proceed 事件及终态竞争，205 时间参与唯一标识。 |
| T23 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/CancellableHttpAndToolsTest.kt:96` | CountDownLatch | 0/0/0/4/1/4/24/6 | 真实 socket 与虚拟单测并存。区分 165–168 的取消时限和纯策略等待。 |
| T24 | `apps/android/src/test/java/com/kiyori/runtime/tools/system/StandardShellExecutionTest.kt:85` | withTimeout | 0/0/2/0/2/5/9/0 | 子进程销毁与慢消费者。95 用就绪事件替代轮询，103 保留慢消费压力。 |
| T25 | `apps/android/src/test/java/com/kiyori/feature/anime/AnimeSyncCredentialsTest.kt:52` | CountDownLatch | 0/0/0/2/5/0/5/0 | 凭据并发写。保持两方栅栏，单测间不共享凭据或工作目录。 |
| T26 | `apps/android/src/test/java/com/kiyori/feature/chat/details/ConversationDetailsTest.kt:130` | waitUntil | 0/7/0/0/0/0/9/0 | 详情分页等语义节点。先记录加载事件到渲染时间，再优化重复检索。 |
| T27 | `apps/android/src/test/java/com/kiyori/integration/http/SseWriterTest.kt:87` | withTimeout | 0/0/2/0/0/5/6/0 | SSE 写入与断连。以对端读到事件为同步点，保留真实取消和关闭观察。 |
| T28 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliLibraryLiveTest.kt:36` | delay | 0/0/6/0/0/0/2/0 | 23、66 需授权。保留条件与请求节奏，单列跳过。 |
| T29 | `apps/android/src/test/java/com/kiyori/runtime/api/speech/DoubaoAsrClientTest.kt:30` | CountDownLatch | 0/0/1/0/1/4/11/0 | 语音请求。145 轮询请求次数可改为本地服务器回调，保留结束握手。 |
| T30 | `apps/android/src/test/java/com/kiyori/data/db/AppDatabaseSingletonTest.kt:44` | CountDownLatch | 0/0/0/2/3/0/1/0 | 77–81 等待第二线程 BLOCKED。保留真锁、超时、单实例与执行器终止断言。 |

补充反证：`apps/android/src/test/resources/anima/ModelLockProbe.java.txt:16` 有第 21 个文本 sleep，因 `apps/android/src/test/java/com/kiyori/data/anima/AnimaModelStoreTest.kt:28` 从资源读出供子进程使用，未混入 20 个源码调用。已有 `apps/android/src/test/java/com/ai/assistance/operit/api/chat/llmprovider/ProviderRetryRollbackTest.kt:45` 和 66 使用 runTest，保留已提交响应不重发、提交前回滚等语义。

<a id="cause"></a>

## 3. 制度性与根因诊断

**进程寿命和单例寿命不同。** `libraries/reader/app/src/test/java/io/legado/app/support/ReaderRobolectricTestRunner.kt:22` 的 ReaderTestLifecycle.beforeTest 每例重绑 Context，`libraries/reader/app/src/test/java/io/legado/app/support/InMemoryAppDatabaseFixture.kt:25` 的 close 还原旧 delegate 并关闭本次数据库。两者都没有接管 AppConfigStore 的生命周期。`libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:44` 创建进程级 IO scope，52 检查 core 已存在即返回，61 交给 SettingsWriter，69–73 另起常驻收集。`libraries/reader/app/src/main/java/io/legado/app/help/config/SettingsWriter.kt:29` 的 pendingWriteCount 只能看待写任务。清空 core、关闭 Room 或队列为零均无法证明旧 collector 已停。同一类内部仍可共享状态，forkEvery=1 也不等于逐方法隔离。

**分池规则表达的是文本，缺少生命周期证明。** `libraries/reader/app/build.gradle.kts:109` 先查简单 @Test 子串，110–116 命中一个标记即分配整文件内的全部顶层类及嵌套类。R19 有脚本字符串命中也有真写，R37 只有一个方法直接命中，却连带 37 个其他注解。未来将 setMain 移入无 @Test 的助手、改别名或全限定注解可能反向漏隔离。现有 `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/dialog/TimePickerDialogTest.kt:14`、20 已保存并恢复 Locale，说明全局写入需要核清恢复路径，无须笼统扩大隔离。保留上下文注入与数据库夹具的已有保护。

**测试时间有三类。** 调度器内的延迟可推进，UI 渲染按帧推进，真实线程、进程锁、socket 中断依赖实际调度。`apps/android/src/test/java/com/kiyori/runtime/tools/javascript/JsBridgeErrorAndCancellationTest.kt:44` 以阻塞触发中断，77 明确等待中断。删除等待会移除断言所需条件。T30 同样需要真实线程。大范围调高并发或把超时一律改成虚拟时钟，都可能在较慢机器掩盖错误。

**选测依赖手工路径且命中即停止扩展。** `tools/android/select_targeted_tests.py:12` 的 MODULES 只有三个入口，26–33 的 RELATED 有六个源文件键。86 用 stem 前缀或白名单，125–128 命中任一测试就不再扩面。文档第 53 行已诚实注明限制，当前脚本是建议器，不是完整 CI。现有 `ci/test/test_select_targeted_tests.py:63` 覆盖全量吸收，72 覆盖原模块边界，90 覆盖重命名与未跟踪项；缺失的是“已命中但仍不全”的消费链断言。

<a id="findings"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F02-01 | P1 | `tools/android/select_targeted_tests.py:86` android_tests | 工具箱前缀命中后漏掉同模块直调及两跳界面测试 | 名称与消费关系不一致 | 中 | 否 |
| F02-02 | P1 | `tools/android/select_targeted_tests.py:32` RELATED | 阅读设计映射不含主应用的版本与外观接收回归 | 目标缺模块维度 | 低 | 需兼容设计 |
| F02-03 | P1 | `tools/android/select_targeted_tests.py:132` select | 共享运行时契约只选宿主，两个配套运行时的直接消费者都缺席 | 未注册共享输入反向边 | 中 | 需兼容设计 |
| F02-04 | P1 | `tools/android/select_targeted_tests.py:121` select | 图片生成上游语言资源只选宿主，模块自己的本地化断言不执行 | 生成资源缺来源映射 | 中 | 需兼容设计 |
| F02-05 | P1 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt:172` retryFuture | 定时取消缺少阶段证明，可能在进入退避前即通过 | 用经过时间代替状态 | 中 | 否 |
| F02-06 | P2 | `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:52` init | 25 套共享同类生命周期障碍，直接解隔离有旧状态风险 | 常驻收集器超出夹具寿命 | 高 | 需兼容设计 |
| F02-07 | P2 | `libraries/reader/app/build.gradle.kts:110` collectReaderIsolatedTestPatterns | 只认文件词法，缺少可审计的例外与助手传递规则 | 粒度与清理证据脱节 | 中 | 否 |
| F02-08 | P2 | `apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt:190` 倒计时用例 | runTest 内仍有真实 IO 和固定等待，UI 另有轮询 | 混用多个时钟 | 中 | 需兼容设计 |
| F02-09 | P2 | `libraries/reader/app/build.gradle.kts:130` readerHasCliTestFilter | 任一任务的 --tests 都关闭阅读分池，用定向命令无法证实热池安全 | 任务过滤与测量口径耦合 | 低 | 否 |

### 4.1 选测反例与对照

本节选测反例均假设只传该路径。多路径中另一个未匹配文件触发同模块全量，可能遮住反例。保留下列单路径断言，再测并集与输入顺序。

- **F02-01**　`apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:328` 的 buildToolboxCatalog 按前缀只能选到 `apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxCatalogTest.kt:15`。直接调用另有 `apps/android/src/test/java/com/kiyori/feature/toolbox/AiDrawerShortcutsTest.kt:37`、`apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxImageMigrationTest.kt:109`、`apps/android/src/test/java/com/kiyori/feature/anime/AnimeScreenTest.kt:94`、`apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/MemoryLibraryPluginTest.kt:27`。更隐蔽的是 `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt:157` 的 rememberToolboxCatalog 调用构建函数，175 被 ToolboxPage 使用，`apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxInitialLayoutTest.kt:23` 挂载页面，26–33 检查文档标题和描述是否正确。复核的 6 套中少 5 套。`apps/android/src/test/java/com/kiyori/feature/chat/components/CharacterSelectorVisualContractTest.kt:94` 是字符串断言，未算作直调。
- **F02-02**　`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:160` 的 shouldAcceptRevision 关联 `libraries/reader/app/src/test/java/io/legado/app/ui/theme/ReaderPresentationTest.kt:68` 及 `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderMistTokensTest.kt:49`。脚本只遍历 reader 的 roots。宿主在 `apps/android/build.gradle.kts:1629` 依赖 reader，`apps/android/src/test/java/com/kiyori/design/theme/KiyoriThemePackSafetyAndConsumersTest.kt:446` 至 451 直接检查旧版本、零版本和单调接受，460–493 还使用 acceptHostAppearance。应额外在 app 生成命令，不能让 reader 反向依赖 app。
- **F02-03**　`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt:19` 是共享存储协议，三个 implementation 分别位于 `apps/android/build.gradle.kts:1630`、`apps/codex-runtime/build.gradle.kts:120`、`apps/antigravity-runtime/build.gradle.kts:122`。当前仅 app 全量。`apps/codex-runtime/src/test/java/com/kiyori/codexruntime/CodexSandboxStorageTest.kt:56` 使用 BUCKET_CODEX_WORK，`apps/antigravity-runtime/src/test/java/com/kiyori/antigravityruntime/AntigravitySandboxStorageTest.kt:64` 至 68 校验会话桶及删除边界。应保留宿主并追加两个运行时。共享 AIDL 和资源同样按消费者扩面，例如 `libraries/agent-runtime-contract/src/main/res/values/codex_diagnostics.xml:2` 的 codex_missing 对应 `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/CodexDiagnostics.kt:35`。单测通过不能证明 IPC 实机互通。
- **F02-04**　`libraries/nightmare/upstream/app/src/main/res/values-ru/strings.xml:1058` 的 language_title 与 `libraries/nightmare/upstream/app/src/main/res/values/strings.xml:1064` 英文不同。`tools/nightmare_mobile/integration.py:139` 的 resource_map 产生 nightmare_ 前缀，`libraries/nightmare/build.gradle.kts:59` 载入生成资源，`libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/NightmareLocaleTest.kt:32` 比较英语宿主和俄语模块的 nightmare_language_title。仅 app 全量无法替代该断言。追加 nightmare 原任务并保留 `libraries/nightmare/build.gradle.kts:92` 至 105 的 testResultsFullscreen 独立终结任务。相反，已登记 app 内的普通 XML 会在选择器第 67–68、128 行回到模块全量，不能笼统归为“所有资源都漏选”。根构建输入的 full.update(MODULES) 同样仅覆盖原三模块，需一起修正。

### 4.2 同步竞态与提速边界

- **F02-05**　T04 同文件 135–148 在 isCancelled 回调发出 beforeRead 后再等待 60 ms，信号含义只到检查取消标志，无法保证已卡在 input.read。172–176 等 80 ms 就取消并只检查 retryHitCount 小于最大重试数，零请求也符合上界。具体发生率未知。需先证明至少一次失败且处于重试等待，再取消。第一个场景必须在 releaseBody 未放行下完成，保留原 1500 ms 上界，记录阶段未达到和取消超时两种失败。
- **F02-06/07**　R37 若把该方法迁到新冷类，原来 1 个冷类可能仍为 1 个，还多一个热类。不能把 37 个注解写成少启动 37 个 JVM。R18/R22/R23 也不能只靠 clearCurrentBook。`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:293` 和 307 分别替换及清空引用，注释明确不重置章节、进度。R19 的宿主键即使在 finally 清除也会丢掉原先存在的值。
- **F02-08**　T02 的 190、208、210 三次分别请求睡眠 160、30、300 ms，正常执行路径累计 490 ms。生产 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:73` 使用独立 IO scope，318 延迟启动 Job、322–326 核对身份、354 实际 delay、359 返回 Job。先使用已有 Job 与显示状态，不能只调用 advanceUntilIdle。T01 的 695–705 将慢响应延时一秒并睡 1100 ms 检查旧结果，1169–1189 另有两组最多 120 次的 15 ms 帧轮询。用服务端闸门控制旧响应释放，验证已取消或已丢弃终态，保留语义及截图检查。
- **F02-09**　`libraries/reader/app/build.gradle.kts:131` 对所有 taskRequests 使用 any，146 决定是否建热池。将 app 的 --tests 和阅读全量写进同一 Gradle 调用也会改变运行形态。选择器当前分行输出是有效保护，不能为省启动时间拼成一条。定向基准也不能把上轮残留的热池 XML 算进本次结果。

T04 的两段请求还共享同一个 HttpServer（98、106、117），未显式设置并行处理器。/stall 在 111 最多等五秒，179 才由外层 finally 释放。若处理器串行，/flaky 可能排在其后。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadTransport.kt:801` 在第一次 action 前便调用 isCancelled，732 才读流；843 在可重试异常后进入 waitBeforeRetry。存在“不读流或不进入退避也能满足断言”的源码路径，不推断本机发生过。构造参数 retryDelay 在 115 已提供，854–860 可作阶段闸门，862–871 是另需保留的真实等待路径。

<a id="plan"></a>

## 5. 分阶段打磨与重构方案

以下为未来工单。R、T 编号逐一引用第 2 节对应的完整文件路径，属于排他写锁。列为“新增”的路径是建议文件，未声称现有实现。跨专题如 01 涉及同一 Gradle 文件或 44 涉及同一脚本，请按文件归并为单一责任单。每项可独立回退自身改动。

### Phase 1（低风险快赢）

- **02-A，F02-01 至 04，V02-02/03/04**。独占 `tools/android/select_targeted_tests.py`、`ci/test/test_select_targeted_tests.py`、`tools/android/README.md`。将 RELATED 的值改为携带模块及 FQCN 的目标集合，定义 `targets_for(path) -> set[Target]`，Target 包含 module、可空 className 与 reason。空类表示该模块全量。保留原前缀、直接测试、Git 删除加新增处理，叠加第 4 节四条已证实的消费关系。共享协议目录和子模块按路径组件最长匹配，资源、Manifest、AIDL 和配置改动取声明的所有消费者全量，Nightmare 保留宿主和自己。历史根配置新增三个模块后目标为六个模块加 Python discovery。显式测试缺失时升级其目标模块全量并在 stderr 说明原因，stdout 仍只列命令。禁止执行测试、拼接 shell 或产生空成功。
- **02-B，F02-05，V02-05**。独占 T04。在第一次断言后立刻解除 /stall 并等待 handler 退出，另为 /flaky 建独立测试服务器。先发一段身体并确认目的临时文件有数据或以客户端读事件为凭，再保持剩余内容悬挂。若传输层缓冲无法稳定观测，则按分块服务端栅栏配合线程读栈诊断复核，未确认阻塞就报阶段失败。第二段用 retryDelay 闸门确认首次退避，取消后释放，断言未新增请求。保留默认等待实现的独立真时钟回归，不能用闸门通过证明真实唤醒。
- **02-C，F02-08/09，V02-01/08**。仅新增建议文件 `tools/android/summarize_unit_test_timings.py` 和 `ci/test/test_summarize_unit_test_timings.py`。离线聚合当前轮的 task、suite、class、case、状态、时间、轮次和配置。缺失输入、旧文件和重复身份显式失败。先提供任务级和套件级可比基线，未取得原始 XML 不报节省秒数。

### Phase 2（核心治本）

- **02-D，F02-06/07/09，V02-06/07**。基线完成后独占 `libraries/reader/app/build.gradle.kts`、R10、R11、R34，以及拟新增的 `libraries/reader/app/src/test/java/io/legado/app/support/ReaderMainDispatcherRule.kt` 与 `libraries/reader/app/src/test/java/io/legado/app/support/ReaderPoolOrderTest.kt`。规则按例创建同一个 TestCoroutineScheduler 和 dispatcher，在 finally 中先清 ViewModel、排空受控任务，最终 resetMain。复位失败令用例失败。分池默认维持原判，只允许显式实验属性 kiyori.reader.test.reuseMain=true 且精确类名和标记集合为 M 的 3 类进试验，发现新增风险或未知助手即取消豁免。试验前提满足时原 42 类可降至 39，新增守卫测试另算。严禁把 setMain 藏进帮助类后因 regex 漏判而自动放行。
- **02-E，F02-08，V02-05**。仅 T02。拿到生产现有 `scheduleAutoFinishCountdown` 返回的 Job，检查非空，先通过 `VirtualDisplayRegistry.displays` 的 sessionHandle 和剩余秒数确认 tick，触摸取消后 join 原 Job，再查未停靠。自动停靠分支直接 join 后断言。用有限真实超时监护独立 IO；若需纯虚拟时间，仅测试可分离的策略，真实 owner 仍保留一例。避免引入全局可写测试调度器。
- **02-F，F02-08，V02-05/08**。仅 T01。服务端接收首请求后挂起，确认新结果已发布再释放旧请求，末端断言旧请求已结束且没有覆盖。封面以结果信号和布局稳定为准，保留有界帧数、失败文本与截图。按 V02-01 排名决定是否投入下一批，不能由静态候选直接推导优先级。

### Phase 3（长尾清债）

- **02-G，F02-06/07，V02-06/07**。只锁 R12、R14、R15、R16、R27、R42 和 R37。按表逐个补充线程、端口、租约、DB、缓存及迟到回调断言。只在 V02-01 确认实际拖尾时为 R37 增设 `libraries/reader/app/src/test/java/io/legado/app/ui/theme/ReaderPlaybackCapsulePresentationTest.kt`，按旧类方法名到新类方法名登记唯一迁移。调整分池仍由 02-D 单独维护，未重新审阅前维持隔离。H 组本轮无改写授权，尤其禁止给 AppConfigStore 增加可被生产调用的清空接口。
- **02-H，F02-08，V02-08**。只锁 T03、T06、T09 及拟新增的同目录 `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorAwait.kt`。若实测进入慢榜，统一 `awaitEditorState(predicate, deadline)`，由状态流唤醒并推进主线程，失败打印脱敏阶段。保留帧时间和真实图像路径。其余候选在真实慢榜出具前不批量动工。

<a id="compat"></a>

## 6. 兼容性、风险与红线核对表

| 领域 | 必须保留的白名单及边界 | 回滚判据及动作 |
| --- | --- | --- |
| 事实状态 | AppConfigStore、SettingsWriter、ReadBook、ReaderDesignOwner、VirtualDisplayRegistry、BrowserDownloadTransport 均由原 owner 持有，测试只观察、替换局部夹具并复位 | 新出现状态漂移、迟到回调、监听泄漏即停实验，恢复原逐类隔离或原等待夹具 |
| 跨模块与进程 | 消费边只在选择器，reader 不反向依赖 app。nightmare 原 MainActivity、HarnessViewModel、执行器和独立全屏测试不动，webtoapp:shell 保持独立，terminal 不改 gitlink | 任务缺失或宿主边界变化即撤选测改动，显式执行涉及模块全量并记录未覆盖部分 |
| 身份、兼容、存储 | 0.1.0/1、com.kiyori、com.ai.assistance.operit 及其 terminal 命名空间、apps/android/src/compatibility、JNI/AIDL、RuntimeParcels、历史路由、.operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION、ObjectBox 版本与 UID 备份及数据库格式不动 | 任一受保护文件进入改动清单即退回拆单，禁止改 schema 配合夹具 |
| 资源与离线 | Office、Ubuntu、FFmpeg、ONNX、Mihomo、已审计模型包、local.properties 与 work 恢复记录保留。授权实网及大包条件跳过不变 | 未经授权的网络、凭据读取或跳过集合改变即停止该轮，保留脱敏结果 |
| 文档与测量 | 仅 02-A 更新工具说明，不改双语根 README、历史 TODO 与许可证。保留原构建入口、host JNI 及 AGP 参数 | 基线不可比则撤销性能结论，保留原并行和回收默认值 |

<a id="guards"></a>

## 7. 防退化制度与自动化守卫设计

1. **路由契约**。分别构造 ToolboxCatalog、ReaderDesign、SandboxStorageContract、俄语 strings 四个输入，对模块及必含 FQCN 做集合断言。删去一个 RELATED 的目标，要求保留其他模块并打印该目标模块全量。检查输入交换、重复、移动、Windows 路径、Unicode、未跟踪、根配置与未知输入。用真实目录对照 settings 的项目路径，要求六个注册模块可定位。对未建模输入保留可见提示，禁止以源码名相似声称全覆盖。
2. **生命周期契约**。Main 规则以 suppress 方式保留原始失败和释放失败，测试注入 setup、body、teardown 三处异常，核对每例最终 reset。依据实际 FQCN、标记集、fixture 调用关系及隔离理由保管白名单。新增无注解助手、全限定 Test、双类文件、内嵌类、仅字符串命中均需分类用例。不把带有 runner 或 Compose 本身视作污染。
3. **结果契约**。每轮只读本轮实际执行任务输出。两池套件与测试身份交集均空，并集按多重集比较，保留参数化后缀、重复展示名、失败和跳过状态。原有重命名仅按明示一对一迁移表核销。验证新守卫单独列账。新 Thread.sleep 要求写明必须真实阻塞的原因、有界退出及资源清理；取消测试必须有进入阶段的正向证据。
4. **成本契约**。记录测试任务时间、套件时间、worker 峰值 RSS、GC、异常退出、超时和末个 worker 空转前的长尾。分设备规格、JDK、缓存、fork 数和回收周期归档。建议用 5 对同机交替复测的中位数判断，任务至少改善 5% 且峰值 RSS 不升逾 10% 才修改默认并行参数。该阈值属实施建议，正确性修复独立验收。

<a id="verify"></a>

## 8. 后续实测与 `verification_pending` 清单

以下均供具备完整环境的主开发机在产品根目录串行执行，Python 使用项目 .venv。此次未执行表内验证命令。新增文件或属性只在对应工单落地后可用。性能测量先固定提交、JDK、输入包及授权开关，保留每轮独立输出。Gradle 使用任务级 --rerun 强制测试重跑，若主机版本不支持，记录采用 --rerun-tasks 的差异并统一重建对照，不混合比较。

| 验证编号 | 状态 | 推荐命令（逐项独立调用） | 验收与失败处理 |
| --- | --- | --- | --- |
| V02-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --rerun -Pkiyori.test.maxParallelForks=4 --profile --no-daemon --console=plain` | 同机预热一次后至少五轮。取 build/android/app/test-results/testDebugUnitTest 下本轮 TEST-*.xml，以 suite name 和 classname 去重诊断、保留原始实例，按各套每轮时间合计的跨轮中位数降序报实际 Top 30、最慢方法、最大值、跳过原因和与 T 表交集。缺轮缺套不补零。profile 独立取任务时长，列出首次加载成本。 |
| V02-02 | verification_pending | `python -B -m unittest ci.test.test_select_targeted_tests`，再 `python -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt` | 原有 Git、去重与边界测试保留，根输入按六模块修订。工具箱命中第 4 节 6 套或显式 app 全量，不把字符串断言当强依赖。 |
| V02-03 | verification_pending | `python -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt`，再 `./gradlew.bat :app:testDebugUnitTest --tests com.kiyori.design.theme.KiyoriThemePackSafetyAndConsumersTest --no-daemon --console=plain` | 打印 reader 两套及 app 消费者，分开执行所列命令，覆盖同版、旧版、零版和新版本接收。 |
| V02-04 | verification_pending | `python -B tools/android/select_targeted_tests.py libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt`，再 `python -B tools/android/select_targeted_tests.py libraries/nightmare/upstream/app/src/main/res/values-ru/strings.xml` | 前者打印 app、codex-runtime、antigravity-runtime，后者打印 app 和 nightmare。分别执行输出，核对 CodexSandboxStorageTest、AntigravitySandboxStorageTest、NightmareLocaleTest 及独立全屏任务报告，不能由 app 编译替代。 |
| V02-05 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --rerun --tests com.kiyori.runtime.browser.browser.Round2DownloadVerificationTest --tests com.kiyori.runtime.tools.agent.VirtualDisplayRegistryAndResolverTest --tests com.kiyori.feature.anime.AnimeScreenTest --no-daemon --console=plain` | 交替 1/4 forks，各重复至少 10 轮。先证读已开始、退避已进入、旧响应已终止，再判取消与晚到不覆盖。保留真实等待分支、触摸取消和旧 session 失效，零新增跳过、无假通过。 |
| V02-06 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --rerun-tasks -Pkiyori.reader.test.maxParallelForks=1 --no-daemon --console=plain` | 无 --tests。对照组先存 build/android/reader/test-results 下两个任务的新 XML。02-D 后加 `-Pkiyori.reader.test.reuseMain=true` 再做 1 和 4 路，五对比较。核交集、并集、状态、跳过及峰值内存，三套之外无意外迁移。 |
| V02-07 | verification_pending | 02-D 后 `./gradlew.bat :reader:testDebugUnitTest --rerun --tests io.legado.app.support.ReaderPoolOrderTest --no-daemon --console=plain` | 外层单一测试在同一 worker 内用 JUnitCore 显式编排 R10、R11、R34 正反序、重复及固定种子乱序共至少 20 轮，核每个子结果且不递归发现自身。记录 worker 身份、调度器、Context、任务与尾部哨兵，注入释放异常须明确失败。该命令不替代 V02-06。 |
| V02-08 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --rerun -Pkiyori.test.maxParallelForks=1 --profile --no-daemon --console=plain`，依次改为 2、4，再按 V02-01 同口径采集。02-C 后另跑 `python -B -m unittest ci.test.test_summarize_unit_test_timings` | 固定 250 类回收，分别比较时间、长尾、真实内存及失败。验证重复 XML、旧结果、参数化身份、缺轮和独立跳过。无稳定改善就维持原默认值。 |

静态审计到此闭合。真实慢榜、测试覆盖等价、复用稳定性和性能收益均以上述主机结果为准。

### 可核验源码摘录

#### F02-01 · android_tests

`tools/android/select_targeted_tests.py:85-87`

```python
        for candidate in sources[module]
        if candidate.stem.startswith(path.stem) or candidate.stem in related
        for name in test_classes(candidate)
```

只要同名前缀产生了非空结果，后面的模块全量分支就不会被触发。用 ToolboxCatalog.kt 单路径检查时，还需核对异名消费者。

#### F02-01 · shortcutsProjectOnlyAvailableToolsInSavedOrderAndRestoreDisabledTools

`apps/android/src/test/java/com/kiyori/feature/toolbox/AiDrawerShortcutsTest.kt:36-39`

```kotlin
    @Test fun shortcutsProjectOnlyAvailableToolsInSavedOrderAndRestoreDisabledTools() {
        val tools = buildToolboxCatalog(emptyList())
        val saved = listOf(MUSIC_TOOL_ID, "disabled", DOCUMENT_TOOL_ID, MUSIC_TOOL_ID)
        assertEquals(listOf(MUSIC_TOOL_ID, DOCUMENT_TOOL_ID), aiDrawerShortcutTools(tools, saved).map { it.id })
```

抽屉排序的断言使用生产目录构建结果。这是一个可直接核对的漏选样本，目录同名套件成功不能替它作证。

#### F02-02 · RELATED

`tools/android/select_targeted_tests.py:30-32`

```python
    "io/legado/app/ui/theme/AppTheme.kt": {"ReaderPresentationTest"},
    "io/legado/app/ui/config/ConfigNavScreen.kt": {"ReaderPresentationTest"},
    "io/legado/app/embedded/ReaderDesign.kt": {"ReaderPresentationTest", "ReaderMistTokensTest"},
```

ReaderDesign 的两个指定套件仍由当前模块的测试根查找。校验新增映射时应分别检查阅读和宿主的任务参数。

#### F02-02 · ReaderDesign.shouldAcceptRevision

`apps/android/src/test/java/com/kiyori/design/theme/KiyoriThemePackSafetyAndConsumersTest.kt:449-451`

```kotlin
        assertTrue(ReaderDesign.shouldAcceptRevision(currentRevision = 5L, incomingRevision = 6L))
        assertFalse(ReaderDesign.shouldAcceptRevision(currentRevision = 5L, incomingRevision = 4L))
        assertFalse(ReaderDesign.shouldAcceptRevision(currentRevision = 5L, incomingRevision = 0L))
```

这里给出宿主侧的单调性反例。选测器需要选到此文件所属套件，保持阅读模块对宿主零反向依赖。

#### F02-03 · MODULES

`tools/android/select_targeted_tests.py:12-16`

```python
MODULES = {
    "app": ("apps/android", "apps/android"),
    "reader": ("libraries/reader", "libraries/reader/app"),
    "webtoapp": ("libraries/webtoapp", "libraries/webtoapp"),
}
```

第 135 行也只遍历此表生成任务。仅增加共享输入路径的匹配条件，仍无法输出两个未登记运行时的命令。

#### F02-03 · SandboxStorageContract.BUCKET_CODEX_WORK

`apps/codex-runtime/src/test/java/com/kiyori/codexruntime/CodexSandboxStorageTest.kt:56-57`

```kotlin
        val delActive = storage.deleteFile(activePartition, SandboxStorageContract.BUCKET_CODEX_WORK, "managed/part_active/scratch.txt")
        assertFalse(delActive.accepted)
```

这组夹具直接引用共享工作区常量来验证活动分区保护。选测应保留宿主覆盖并另查此消费者。

#### F02-03 · SandboxStorageContract.BUCKET_AGY_BRAIN

`apps/antigravity-runtime/src/test/java/com/kiyori/antigravityruntime/AntigravitySandboxStorageTest.kt:63-64`

```kotlin
        assertTrue(snapshot.files.any { it.relativePath == "active01/working.md" && it.inUse })
        assertTrue(snapshot.files.any { it.bucketId == SandboxStorageContract.BUCKET_AGY_BRAIN && it.relativePath == "sess_1/chart.png" })
```

另一个运行时独立断言快照的桶及位置。上述两处引用仅证明模块消费关系，设备间通信仍待验证。

#### F02-04 · select

`tools/android/select_targeted_tests.py:130-132`

```python
            else:
                # Other Android libraries, native sources and unknown inputs reach the host.
                full.add("app")
```

单独传入 Nightmare 上游语言资源且未命中模块表时进入此分支。宿主全量不会生成 Nightmare 自己的测试任务。

#### F02-04 · R.string.nightmare_language_title

`libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/NightmareLocaleTest.kt:30-32`

```kotlin
        assertEquals("ru", own.resources.configuration.locales[0].language)
        assertEquals("en", host.resources.configuration.locales[0].language)
        assertNotEquals(host.getString(R.string.nightmare_language_title), own.getString(R.string.nightmare_language_title))
```

模块断言覆盖两套资源配置的实际取值差异。补足选测边时保持上游资源与独立测试任务不变。

#### F02-05 · retryFuture

`apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt:172-176`

```kotlin
                Thread.sleep(80)
                retryCancelled.set(true)
                client.cancelActiveRequests()
                assertEquals("cancelled", retryFuture.get(1500, TimeUnit.MILLISECONDS))
                assertTrue("Should not exhaust all 5 retries after cancellation", retryHitCount.get() < BROWSER_DOWNLOAD_TRANSPORT_RETRY_COUNT)
```

零次命中也满足最后的上界。须独立证明首轮已失败、已进入重试等待，并保留取消完成时限。

#### F02-06 · AppConfigStore.init

`libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:51-53`

```kotlin
    fun init(context: Context) {
        if (core != null) return
        val dataStore = context.applicationContext.dataStore
```

只要原 core 存活，下一次初始化就不会选取新的 DataStore。是否发生跨套复用取决于实际进程和夹具隔离。

#### F02-06 · PendingOverlayCore.onEmission

`libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:69-73`

```kotlin
        core = newCore
        scope.launch {
            dataStore.data
                .catch { if (it is IOException) emit(emptyPreferences()) else throw it }
                .collect { newCore.onEmission(it) }
```

收集器持有本次 newCore。转池前需证明旧收集和待写任务均结束，单看静态字段值无法判定。

#### F02-07 · collectReaderIsolatedTestPatterns

`libraries/reader/app/build.gradle.kts:108-112`

```kotlin
                val text = src.readText(Charsets.UTF_8)
                if (!text.contains("@Test")) return@forEach
                if (readerIsolatedTestMarkers.containsMatchIn(text)) {
                    val pkgPath = readerPackageRegex.find(text)?.groupValues?.get(1)?.replace('.', '/')
                    val classNames = readerTopLevelClassRegex.findAll(text).map { it.groupValues[1] }.toList()
```

筛选单位是当前文件文本。应分别以助手间接访问和同文件多类作反例，检查最终分池名单和并集。

#### F02-08 · VirtualDisplayRegistry.touchActivity

`apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt:208-211`

```kotlin
        Thread.sleep(30L)
        VirtualDisplayRegistry.touchActivity("touch_keep_case")
        Thread.sleep(300L)
        val kept = VirtualDisplayRegistry.find("touch_keep_case")
```

触摸前后均按墙钟取样。验收需确认触摸发生在倒计时活动期，随后等待原任务结束再观察展开状态。

#### F02-09 · readerHasCliTestFilter

`libraries/reader/app/build.gradle.kts:130-132`

```kotlin
val readerHasCliTestFilter = gradle.startParameter.taskRequests.any { req ->
    req.args.any { it == "--tests" || it.startsWith("--tests=") }
}
```

过滤开关跨全部任务请求求值，未检查选项归属。第 146 行仅在该值为假时进入分池设置，验收须将无过滤全量与其他模块带过滤的同次请求分开观察。
