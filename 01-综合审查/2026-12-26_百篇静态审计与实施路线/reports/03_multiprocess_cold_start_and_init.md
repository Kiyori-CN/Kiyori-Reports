---
id: "03"
wave: 1
title: "全进程冷启提速与 ContentProvider/Startup 深扫（增量深挖）"
category: "构建提速、测试深度加速、多进程启动与 IPC 底座"
scope: ["apps/android", "libraries/reader", "libraries/nightmare", "libraries/webtoapp", "tools/webtoapp", "buildSrc", "gradle", "settings.gradle.kts", "父仓其他 AndroidManifest.xml 与模块接线"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-wave0-perf-startup-apk"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 4
verification_pending_items: 10
---

# 03 全进程冷启提速与 ContentProvider/Startup 深扫（增量深挖）

## 1. 审计目标、范围、前置基线与扫描方法

要解决三个问题。进程因谁而起，谁在首个请求前做了工作，哪些工作放错了时点。优先解决恢复前接触宿主数据、救援依赖故障源、播放器失败释放和 FFmpeg 扫盘。没有实测依据的毫秒数、ANR、实际合并总数和第三方联网行为不作定论。本文完成度仅指只读源码审计。

导航　[量化与矩阵](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [待验](#8-后续实测与-verification_pending-清单)

**已有基线覆盖范围**　报告库 `10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:50` RA1、169 NA1、283 WA1、320 WA2、354 WA3、508 XA1 及 `work/20261226-blueprint-a-subprocesses/blueprint.md:43`、208、343、566、751 已在 68fc7760 上展开阅读配置首读与构造期准入、生成退出取证、工坊语言与首批列表、日志和 Node、跨进程外观及现场分桶。这些保留原单。另核对 `work/20261226-wave0-perf-apk/plan.md:312` 的 A07/A09，进程名分派已有工单。增量在于两阶段身份解析的旧平台上下文、异常处理器的额外查询、完整 Provider 进程归属、第三方合并证据缺口和四条此前未展开的首次消费链，不计旧方案为收益。

**方法**　在 `F:\Project\Kiyori` 以 `rg --files -g AndroidManifest.xml -g '!libraries/terminal/**'` 枚举，PowerShell 只读移除 XML 注释，按 `<(activity|service|receiver|provider)\s[^>]*>` 取起始标签，按属性和类名分组。单列 alias、调试覆盖和生成规则。复核 `settings.gradle.kts:26`、43 与 `apps/android/build.gradle.kts:615`、1487、1629 的模块及兼容源集。对 apps、libraries 下除 terminal 与 assets 的 Java/Kotlin 检索 `androidx\.startup|:\s*Initializer\s*<|implements\s+Initializer\b|AppInitializer\b|initializeComponent\(`，再按实现、入口、配置、依赖、手工初始化、异常和关闭路径逆查。该词法扫描不能证明不存在反射、别名或第三方字节码实现。

只读边界见两仓 AGENTS.md 和源码 CONTEXT.md。未运行生成器、构建、检查器或设备命令。未进入 `libraries/terminal`，父边界为 `settings.gradle.kts:45` 与 `apps/android/build.gradle.kts:1488`。未取得可归属于本 HEAD 的 merged manifest、merger blame、已解析依赖图、APK 和 trace。缺少受忽略的本地输入不算缺陷。下文源码路径相对 Kiyori，报告路径相对 Kiyori-Reports。

## 2. 现状量化画像与热点分布

### 2.1 清单与来源

| 模块或目录 | 文件数 | 四类组件起始标签 | provider | 显式 process | 宿主口径 |
| --- | --- | --- | --- | --- | --- |
| apps/android/src/main/AndroidManifest.xml | 1 | 71 | 10 | 6 | 基础，含一个 Startup 合并节点 |
| apps/android/src/debug/AndroidManifest.xml | 1 | 4 | 0 | 0 | 4 个 receiver，逐变体验证 |
| libraries/reader 的 app、book、rhino | 3 | 29 | 2 | 29 | 全在 app 清单 |
| libraries/nightmare/src/main | 1 | 5 | 1 | 5 | 另有 1 个指向 MainActivity 的 alias |
| libraries/webtoapp/upstream/app/src/main | 1 | 31 | 2 | 7 | 变换后 33 个，全部指定进程 |
| dragonbones、fbx、llama、mmd、mnn、quickjs、shower | 7 | 0 | 0 | 0 | 本地清单无四类组件 |
| webtoapp 上游 app 的 standard、gplay、fdroid | 3 | 1 | 0 | 0 | 生成输入仅取 main 清单 |
| nightmare/upstream/app 与 webtoapp/upstream/shell | 3 | 22 | 2 | 1 | 原应用 5，独立壳 16+1，均排除 |
| apps 下两个配套 runtime 与 tools/shower/app | 3 | 6 | 0 | 0 | 独立 APK |
| apps/android/src/main/assets/templates | 4 | 2 | 0 | 0 | 模板，排除 |
| 原始总计 | 27 | 171 | 17 | 48 | 未变换、未合并，不含 alias |

宿主基础四类标签按生成规则推算为 71+29+5+33＝138，加 debug 覆盖为 142。原始 17 个 Provider 去掉 `libraries/nightmare/upstream/app/src/main/AndroidManifest.xml:116` 和 `libraries/webtoapp/upstream/shell/src/main/AndroidManifest.xml:349`，留下 **15 个候选声明，分布为主 9、阅读 2、生成 1、工坊 2、救援 1**。无直接声明的进程仍须查传递依赖。主清单上的 `android:multiprocess="false"` 仅 1 处，所选输入无显式 initOrder。不得按 XML 行序推断所有 Provider 的相对次序。

`libraries/webtoapp/build.gradle.kts:35` 接生成清单。`tools/webtoapp/integration.py:297` 取 main，清 application 属性并过滤部分元数据，307 换 FileProvider，311 为无进程组件指定 `:webtoapp`、为已有后缀加前缀，324 改 authority，325–328 加两个私有服务。150–157 同步替换 Node、三个预览名并注入委托入口。这个规则只覆盖被重写的上游节点，不能把 Maven AAR 的 Provider 一并归入工坊。

### 2.2 进程、入口与阶段

Android 通常先构造 Application、调用 attachBaseContext，再在所属进程安装启用的 Provider，随后调用 Application.onCreate 和其他组件生命周期。Provider 发布后可能早到请求，不能靠后置的 onCreate 或 Activity 首帧保护所有访问。远程访问可拉起另一进程，不会把其 Provider 安装到调用者。这里的“0”仅表示选定宿主源码和生成输入没有本地声明。

`apps/android/src/main/AndroidManifest.xml:104` 选择 KiyoriApplication。下表的公共路径来自 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:115` 的作用域、121/126 的惰性图片和数据库、786–826 的 attach、141–159 的 onCreate 前置分派及 311–384 的后段。两个 UID 判定分别在 789、144，先于包名和进程名；对象字段构造仍早于它们。普通路径在 attach 做 OpenMP 配置、宿主语言和资源覆盖，后段记时、装上下文、绑定日志、再次调用幂等 OpenMP、按身份装异常处理器和 Json。仅主分支做启动恢复、投递代理任务、注册 Activity 生命周期。特殊路径提前返回，不穿过普通后段。

| 进程或判定条件 | 基础组件数 / Provider 数 | 首个入口举例及清单位置 | attach → onCreate → 首次消费 |
| --- | --- | --- | --- |
| 默认包名 | 65 / 9 | `apps/android/src/main/AndroidManifest.xml:375` MainActivity 或任一主 Provider | 普通路径加主分支，首屏前置和完整初始化另触发 |
| `:reader` | 29 / 2 | `libraries/reader/app/src/main/AndroidManifest.xml:91`、114、126、129 | 原 base → 安装设计、网关、WebView、阅读 Context、显式 Splitties、App，保护非 Activity 入口 |
| `:nightmare` | 5 / 1 | `libraries/nightmare/src/main/AndroidManifest.xml:15`、24、30 | wrap → 代理桥和设计，MainActivity / 服务另行消费；alias 不另计 |
| `:webtoapp` | 26 / 2 | `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:199`、379、505；另加构建和 Agent 服务 | wrap → 代理、API 28+ 专用 WebView 后缀、委托；工作台有语言、Koin、AppStartupManager |
| `:webtoapp_previewSystemCa` | 2 / 0 | `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:260`、270 | wrap → 委托预览信任分支，语言和 Koin 早于预览返回 |
| `:webtoapp_previewSystemAndUserCa` | 2 / 0 | `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:282`、292 | 同一委托，保留系统与用户证书边界 |
| `:webtoapp_previewUserCa` | 2 / 0 | `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:304`、314 | 同一委托，保留仅用户证书边界 |
| `:webtoapp_nodejs` | 1 / 0 | `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:421` NodeService | wrap → 委托 Strings → 识别成功时日志后早退；旧系统识别失败需单测 |
| `:player` | 1 / 0 | `apps/android/src/main/AndroidManifest.xml:514` PlayerRuntimeService，非导出 | 普通路径，异常类型 PLAYER_RUNTIME_FATAL → bind → initialize → ready |
| `:ffmpeg` | 1 / 0 | `apps/android/src/main/AndroidManifest.xml:520` FFmpegRuntimeService，非导出 | 普通路径 → 清理、回调配置 → bind → 请求登记 → worker |
| `:crash` | 1 / 0 | `apps/android/src/main/AndroidManifest.xml:468` CrashReportActivity，非导出 | 普通路径跳过全局异常处理器 → 工具主题、报告读取 |
| `:repair` | 2 / 1 | `apps/android/src/main/AndroidManifest.xml:336`、526 | 普通 attach → 数据根校验 → 普通后段 → SAF 或导出救援 Activity，不运行主恢复 |
| `:music_script` | 1 / 0 | `apps/android/src/main/AndroidManifest.xml:508` MusicSourceService，非导出且 isolatedProcess | 非应用 UID 只附加 base，onCreate 在 super 后返回；不读包、语言或代理，不假定设备 PID 名与声明完全相同 |
| 条件项 Gecko 子进程 | 未定 / 未定 | `libraries/webtoapp/build.gradle.kts:140` Gecko AAR | 非应用 UID 优先返回；普通 UID 的 tab 前缀及 gpu、socket、media、gmplugin、utility、ipdlunittest、rdd、crashhelper 可命中工坊，不能从匹配列表推出实际服务数 |
| 其他新增普通 UID 后缀 | 未定 / 未定 | 仅为分派反例 | 未命中特殊判断则进普通后段，不能视为主进程或断言无开销 |

上表前 13 行总数为 138。生成支持位由 `libraries/nightmare/src/main/res/values/nightmare_embedded.xml:4` 和 `libraries/nightmare/src/main/res/values-v31/nightmare_embedded.xml:3` 切换。阅读显式安装见 `libraries/reader/app/src/main/java/io/legado/app/embedded/LegadoReaderRuntime.kt:15`。工坊委托见 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:13`、17 和 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/WebToAppApplication.kt:61`、75、96、106、113、223。其自有 AppStartupManager 不计为 AndroidX Initializer。

### 2.3 Provider 逐项取证

authority 列省略前缀 `${applicationId}.`。主表示默认进程。导出与授权列描述源声明，不替代最终安装状态。

| 进程 / authority | 声明锚点与类 | 导出与授权 | 安装期与首次请求的区别 |
| --- | --- | --- | --- |
| 主 / shizuku | `apps/android/src/main/AndroidManifest.xml:268` ShizukuProvider | 导出，INTERACT_ACROSS_USERS_FULL，multiprocess=false | SDK 入口，绑定和回调代价须查库及设备 |
| 主 / fileprovider | `apps/android/src/main/AndroidManifest.xml:277` FileProvider | 私有，授 URI | 保留 file_paths，不能据此推断首次安装即有磁盘分享 |
| 主 / documents.workspace | `apps/android/src/main/AndroidManifest.xml:288` WorkspaceDocumentsProvider | 导出，MANAGE_DOCUMENTS，授 URI | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt:54` 先检查并可能建目录，72 起 queryRoots 才消费根 |
| 主 / reader.documents | `apps/android/src/main/AndroidManifest.xml:299` ReaderDocumentProvider | 私有，不授 URI | `apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt:173` 创建返回 true，176 起查询。名字带 reader 仍在主进程 |
| 主 / documents.memory | `apps/android/src/main/AndroidManifest.xml:325` MemoryDocumentsProvider | 导出，MANAGE_DOCUMENTS，授 URI | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:62` 空缓存和执行器，69 attachInfo，77 绑定日志，220 查询。无据认定此时已打开 ObjectBox |
| :repair / documents.data | `apps/android/src/main/AndroidManifest.xml:336` OperitDataDocumentsProvider | 导出，MANAGE_DOCUMENTS，授 URI | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/DataDocumentsProvider.kt:47` canonicalFile、isDirectory，65 查根。即使只打开救援页也有根检查 |
| 主 / androidx-startup | `apps/android/src/main/AndroidManifest.xml:349` InitializationProvider | 私有，merge | 355 仅删除 WorkManagerInitializer 元数据，其余根、递归依赖与顺序待核 |
| 主 / account.entitlement | `apps/android/src/main/AndroidManifest.xml:498` KiyoriEntitlementProvider | 私有，同 UID | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriEntitlementProvider.kt:23` 创建返回 true，25 起核 UID 后取账号仓库 |
| 主 / network.proxy.bridge | `apps/android/src/main/AndroidManifest.xml:752` KiyoriNetworkProxyBridgeProvider | 私有，同 UID | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyBridgeProvider.kt:19` 创建返回 true，21 起才取代理 owner |
| 主 / tts.bridge | `apps/android/src/main/AndroidManifest.xml:757` KiyoriTtsBridgeProvider | 私有，同 UID | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:32` 创建返回 true，37 在按方法分派前完整初始化 |
| :reader / readerProvider | `libraries/reader/app/src/main/AndroidManifest.xml:129` ReaderProvider | 导出，11 声明 dangerous 的 READER_DATA，不授 URI | `libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt:38` matcher 惰性，61 创建返回 true，126 查询。保留原访问契约 |
| :reader / legado.fileProvider | `libraries/reader/app/src/main/AndroidManifest.xml:133` ReaderShareProvider | 私有，授 URI | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderShareProvider.kt:8` 沿用 FileProvider，打开限读，拒绝删除 |
| :nightmare / nightmare.share | `libraries/nightmare/src/main/AndroidManifest.xml:24` NightmareFileProvider | 私有，授 URI，支持位控制 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareFileProvider.kt:5` attachInfo 包装独立目录 |
| :webtoapp / webtoapp.library.documents | `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:379` FileLibraryDocumentsProvider | 导出，MANAGE_DOCUMENTS，授 URI | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/files/FileLibraryDocumentsProvider.kt:28` 惰性库、33 创建返回 true。变换父类在 `tools/webtoapp/integration.py:133` |
| :webtoapp / webtoapp.fileprovider | `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:390` → WebToAppFileProvider | 私有，授 URI | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:47`、53 两种 Provider 各自包装上下文，不能与宿主合并 |

### 2.4 Startup 与 SDK 证据分级

词法命中自有 AndroidX Initializer 实现和 AppInitializer 调用均为 0，所选清单正向自有根 0、移除请求 1。下表列出需要从解析图和最终 APK 核对的入口，**候选不纳入 15 项计数**。若库无进程覆盖且默认 Provider 可用，按主进程归属验证；若有 process、特殊 UID、directBootAware 或 multiprocess 例外须逐项回填矩阵。

| 链路和入口 | 源锚点 | 有限结论与反证 |
| --- | --- | --- |
| WorkManager | `apps/android/build.gradle.kts:1677`，`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:507`、667、675 | Configuration.Provider 及 getInstance，异常时尝试 initialize。不能断言只有一次入口或没有提前取实例，另见 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:48` 与 `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupScheduler.kt:34` |
| Startup、ProfileInstaller、Splitties | `libraries/reader/app/build.gradle.kts:188`、223、282，`libraries/reader/gradle/libs.versions.toml:76`、82、106 | 声明版本 1.4.1、3.0.0、1.2.0 分属 ProfileInstaller、Splitties、Startup。查 ProfileInstallerInitializer、Splitties appctx 注册方式及 dependencies，不能删阅读的显式注入 |
| Lifecycle、Emoji、相机 | `apps/android/build.gradle.kts:1529`、1589，`libraries/webtoapp/build.gradle.kts:91` | 查 ProcessLifecycleInitializer、EmojiCompatInitializer 及 CameraX 的服务元数据，先证明被引入，Service 或被动配置不直接算 Provider |
| ML Kit、GMS | `apps/android/build.gradle.kts:1513`、1521–1524，`libraries/reader/app/build.gradle.kts:309`–312 | 两处各声明 4 个 OCR 依赖，不等于 8 次加载。查 MlKitInitProvider、组件发现和注册表，区分安装、SDK 初始化和实际模型首用 |
| Firebase、消息 | `libraries/webtoapp/build.gradle.kts:10`、119，`apps/android/build.gradle.kts:1496`，`tools/webtoapp/integration.py:293` | isFdroidBuild 固定 false，BoM 33.7.0 和 messaging 在候选图。注释称宿主不初始化不足以排除 FirebaseInitProvider；还要核默认资源、元数据与运行状态。不得由依赖推出已取令牌 |
| 工坊显式 FCM | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationFcmManager.kt:135`，`libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/notification/FcmRuntime.kt:16`、42 | 配置门控后显式初始化并请求 token，NotificationFcmService 的清单经生成重写。须分别核对默认 Provider 与工坊手动流程 |
| Shizuku、Gecko、原生及本地依赖 | `apps/android/build.gradle.kts:1509`、1670，`libraries/webtoapp/build.gradle.kts:140`，`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/WebToAppGeckoTransform.kt:17` | Shizuku 已有源声明，合并按实际类与 authority 去重。Gecko 变换和 mpv/FFmpeg 两个 AAR、其余传递依赖、terminal 父边界均纳入最终差异；不假设无 Provider |

四种 build type 见 `apps/android/build.gradle.kts:559`–600。debug、release、nightly 和 clone 独立出表，clone 的 applicationId 为 com.kiyori.clone。匹配库变体的 matchingFallbacks 不证明源覆盖相同。无须为性能试验更改版本、签名或产品身份。

## 3. 制度性与根因诊断

1. **最早消费者不受恢复契约统一约束。** `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:490` 写明恢复应早于 DataStore owner，但语言发生在 attach，SAF 日志和目录发生在 Provider 安装，独立工具主题在异常现场再访问用户偏好。Activity 延后完整初始化只覆盖一个入口。
2. **进程判别没有贯穿启动全过程。** 位置分散在宿主两道门、工坊判别、崩溃分类和处理器构造。分派、异常类型和首项消费各自取名，进程计时在 311 行才开始，既漏 attach 和安装，也漏提前返回的分支。
3. **绑定、受理、就绪缺少分别验收。** FFmpeg 既有单执行线程约束覆盖 native 会话，却没有排除绑定与同步 Binder 端的目录遍历。播放器把网络诊断加入 ready 前置，且在注册和首次采集均成功后才发布释放句柄。只测 bind 成功会漏掉两类问题。
4. **清单生成与 SDK 传播有两条路径。** `apps/android/build.gradle.kts:1371` 接入 debug 合并产物，`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifySingleDebugLauncherTask.kt:81` 核 launcher，`tools/webtoapp/audit_apk.py:49` 查模块组件，`tools/webtoapp/test_integration.py:110` 测生成清单。现有这些检查不能给出四变体全包 Provider 与递归初始化差异。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F03-01` | P1 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811`；`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:362` | 语言读取早于主恢复并覆盖两个无窗口服务，镜像未命中可同步等首条并写回 | 恢复次序与进程准入 | 高 | 需兼容设计 |
| `F03-02` | P1 | `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:18`；`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:570` | 崩溃与救援窗口重新订阅同一宿主数据文件，异常偏好可能影响故障处置 | 故障隔离 | 高 | 需兼容设计 |
| `F03-03` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:88`；`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:799` | 服务绑定和首提交两次执行保留算法，Binder 还同步建文件及写入器 | 首次受理与维护耦合 | 高 | 需兼容设计 |
| `F03-04` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:335`；`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt:179` | 首次采样阻塞 ready 且采样抛错时已注册回调可能失去可释放引用 | 注册与释放次序 | 中 | 需兼容设计 |
| `F03-05` | P2 | `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashProcessIdentity.kt:21`；`apps/android/src/main/java/com/kiyori/platform/util/GlobalExceptionHandler.kt:12` | 低 API 在 attach 依赖尚未就绪的 applicationContext，普通路径重复身份解析 | 上下文时点与重复探测 | 中 | 需兼容设计 |
| `F03-06` | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt:59`；`apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:80` | 无 SAF 访问也可能建目录和提前加载诊断开关，创建结果未核实 | 组件安装副作用 | 中 | 需兼容设计 |
| `F03-07` | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:37`；`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:393` | TTS 首次 call 在方法分派前进入完整初始化，与首屏共用锁 | 非 Activity 首次请求放大 | 中 | 需兼容设计 |
| `F03-08` | P2 | `apps/android/build.gradle.kts:1371`；`libraries/webtoapp/build.gradle.kts:119`；`apps/android/src/main/AndroidManifest.xml:349` | 仅去 Work 根，缺逐变体追溯所有 SDK 自动入口的守卫 | 合并证据不足 | 中 | 否 |

### 4.1 F03-01 至 F03-02：语言命中和主题订阅必须分开

`apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt:131` → 116 的 getPreferredLanguageCode → `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:66` 创建本进程实例。29 为普通 preferencesDataStore，343 构造偏好流。362 先查内存和确认镜像，命中可避开 runBlocking，但不能据此认定没有对象初始化或 SharedPreferences 读取。未命中在 371 同步等 first，345–347 与 375 各有一次镜像 apply 调用点，不能等同两次物理落盘。主进程恢复要到 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:319`。原始恢复目标含 files 和 shared_prefs，见 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:568`、592。存在跨代读取与镜像写回窗口，未证实已发生损坏。不要用后台并发启动恢复换取首帧。

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:49` 与 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:80` 都进入 KiyoriUtilityTheme。即使语言镜像命中，两次 collectAsState 仍映射 user_preferences，初值为 false 与浅色；同一文件两个收集者不代表两次物理 IO。若故障源就是偏好损坏，异常可能进入组合协程。尤其 `:crash` 不装全局处理器，`:repair` 仍按 APP_FATAL 处理。反证是 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportViewModel.kt:71` 已在 IO 调 markDisplayed，116–123 在交接后才确认解决；`apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt:38`、45、54 先建状态，用户触发 SQL 后才走 IO。不能将两页都归因为首帧读报告或自动开库。另有 `apps/android/src/main/java/com/kiyori/platform/services/floating/ToolPkgFloatingWindowHost.kt:100` 共用主题，不得全局撤掉主题订阅。

### 4.2 F03-03：把首绑、首提交与真实执行分开计量

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:86` 在服务主线程先清日志再清探测文件，100 直接引用 FFmpegKitConfig 注册回调，114 才有 onBind。能确认同步触达类，不能据此宣称已装载全部 so。客户端 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:43`、296 为连接等待设 10 秒；194、207 已在 IO 发起远程提交，不能写成主进程 UI 直接遍历。

服务端 53 → 300 保留请求 ID → 305 createLogFile → 792–809 保护活动与保留路径并再次 prune，325、897 打开日志流，348 才投递单 worker。在 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt:90` 的算法里，112、128 各 listFiles 一次，133 排序，144、147 反复删列表头和成员，极端积压可出现二次复杂度。目录持续存在且无异常时从冷建服务到首提交可有 **4 次日志 listFiles**，另有 50、60 的探测目录 listFiles 与 list。空目录或不存在应分桶。182–184 的 32 个、32 MiB、48 小时是清理约束，不能当作扫描前必然上限。客户端 244–260 还在进程死亡后保护诊断路径，不得绕开。禁止把探测清理随手改成与正在写入的 probe 并行。

### 4.3 F03-04：播放器就绪前已有失败窗口

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:365` 发起 bind，116 接 ready。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:842` 启 HandlerThread 和缩略图执行器，304–333 经 handler、代际校验后才初始化 mpv，不能归为 Application 预加载。335–345 将构造与 start 放在赋值右侧的 also 内。若 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt:181` 注册成功，183 的 publishSnapshot 在返回前抛 Exception，服务字段尚未赋值。906 的异常清理经 317 到 1026 无从 stop 新实例。该路径需注入复现，不能报成已发生泄漏。

另有可单独消除的重复调用。采集函数 58–65 无进程绑定且存在默认网络时，active 和 effective 指向同一网络，两次 getNetworkCapabilities 可复用一次结果。不同绑定仍须分别采集。179–183 初次同步发布，195–199 的 250 ms 合并仅用于后续通知，不可算作固定冷启等待。保留 346 的进程摘要和 352 的 ready 顺序。

### 4.4 F03-05 至 F03-08：反证和边界

- `apps/android/build.gradle.kts:500` 最低 API 26。26–27 上 `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashProcessIdentity.kt:21` 经 context.applicationContext 取服务，若 attach 期间尚为空会在到达 29 的既有 proc 分支前失败。28+ 走 14 的平台 API。普通非 crash 成功路径有 attach、onCreate、isCrashProcess、处理器构造 4 次取名调用，crash 3 次；此外工坊判断两次短路未命中时，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/GeckoRuntimeProvisioner.kt:116` 各读一次 cmdline，不含旧 API 的条件读取。未把重复 API 调用都算作磁盘 IO。
- Workspace 的 mkdirs 返回未核对，Memory 通过 `apps/android/src/main/java/com/kiyori/platform/util/AppLogger.kt:29` → `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:112` 触达 filesDir 和诊断 SP。122 有空值门，后续 bind 不等于再次冷读。救援 Provider 的 canonical 校验承担路径安全职责，保留。
- `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:153`、192–200 的正常完整初始化排在帧回调后，TTS bridge 没有这个前提。锁内 398–399 先跑前置再走完整初始化，含 445 的 AI 初始化和 511 的 WorkManager 路径。这里只证明同步调用链和潜在竞争，不能认定发生 ANR。其余桥有各自 owner，不能仿照 TTS 无差别加载。
- Startup 根、SDK 独立 Provider、Service 元数据和类首次触达是四种证据。缺少合并记录时不得删除 InitializationProvider、禁用可疑 SDK 或宣称所有子进程均安装同一列表。

## 5. 分阶段打磨与重构方案

以下按文件独占拆单。每单先提交失败用例，后改对应内部实现。新路径均标“新增”，原始上游和生成目录不直接修改。若其他专项也涉及列出的文件，合并到同一所有者串行实施。撤回指逆序撤销对应代码和接线，不动数据、进程名、身份和用户资料。

### Phase 1（低风险快赢）

- **03-A，F03-04**。独占 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt`、`apps/android/src/androidTest/java/com/kiyori/runtime/player/runtime/PlayerRuntimeServiceAndroidTest.kt`。在 start 内注册成功后保护首次 publish，失败即撤销回调、清待发布任务并向原调用方抛出；清理异常保留为 suppressed。仅在同网络时复用 activeCapabilities。目标为同网能力查询 2→1、失败后有效回调 0，ready 与失败事件互斥。若网络事实、命令序列或关停失真，分别撤回查询复用和注册改动，保留失败用例。
- **03-B，F03-08**。独占 `apps/android/build.gradle.kts`、新增 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifyProcessStartupTask.kt`、新增 `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/VerifyProcessStartupTaskTest.kt`、新增 `ci/android/process-startup-allowlist.json`。沿用公开 Variant API 为四种合并产物各注册校验，不复写 launcher 检查。先出逐项来源差异，人审确定基线后阻断未知项。撤回仅解除新任务接线，不回写清单。
- **03-C，F03-06**。独占 `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt`、新增 `apps/android/src/androidTest/java/com/kiyori/provider/ProviderColdEntryTest.kt`。只改内部实现。把根的构建和校验集中于所有文件访问必经的 requireWorkspaceRoot，锁内首次检查，目录冲突明确失败。Memory 安装期仅留框架注册，只有证明日志首条可保留且主绑定不晚于首次业务日志时才移走 bind。目标无 SAF 时不因本组 Provider 建目录或读诊断偏好。首次请求、授权和标识不变，出错逐类撤回。

### Phase 2（核心治本）

- **03-D，F03-01、05**。独占 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt`、`apps/android/src/main/java/com/kiyori/platform/util/crash/CrashProcessIdentity.kt`、`apps/android/src/main/java/com/kiyori/platform/util/GlobalExceptionHandler.kt`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt`、新增 `apps/android/src/test/java/com/kiyori/app/ProcessStartupPolicyTest.kt`。与 Wave 0 A07 合单。仅普通 UID 从已附着能力足够的 base 直接取系统服务；生成不可变 `ProcessIdentity(name, role, reportType)`，两道门各自保留 UID 判断，后段复用已验证结果，未知身份不得推定主进程。保留 Gecko 已有全部条件，固定上游另有委托内部判定，不宣称消灭所有 proc 读。对主进程用原恢复 owner 在首个持久读取前完成一次 runStartupRecoveryIfNeeded，先证明 base 可取得原路径、恢复日志不反入偏好，后段复用同一结果。恢复被锁时禁止镜像写入和正常 owner 进入，保留已授权救援路径。语言镜像只由既有 owner 发布，去掉重复 apply。两个无窗口服务先审计本地化、原生和异常文本，确认与语言无关才跳过语言读取；保留 OpenMP、日志、上下文、异常和序列化契约。以 4→1 次常规身份解析、恢复前宿主偏好读取 0、已证明无消费者的服务触达偏好 0 为目标。按语言、恢复、身份的逆序分补丁撤回，恢复失败不得解锁。
- **03-E，F03-02**。独占 `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt`、新增 `apps/android/src/androidTest/java/com/kiyori/feature/recovery/RecoveryPresentationTest.kt`。依赖 D 由原偏好 owner 提供 `readConfirmedUtilityAppearance()` 只读投影，含同一修订的语言、跟随系统与主题模式；救援及崩溃 attach 也只能消费同一投影。先证明冷进程可读、覆盖升级、独立启动、切换和故障语义。缺失、损坏或过期不得静默补默认值或唤醒故障主进程，无法保证原显示契约则不切换。两页通过显式参数渲染，普通浮窗仍订阅原 owner。目标为两页启动直连宿主 DataStore 0。先撤消费再撤 D 中的投影，不改数据库与偏好格式。
- **03-F，F03-03**。独占 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt`、`apps/android/src/test/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeProtocolTest.kt`、`apps/android/src/androidTest/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeServiceAndroidTest.kt`。先单次枚举保留文件属性，以稳定时间与文件名排序，删除失败仍计容量，保持保护集。再由现有串行执行器排首项 `prepareRuntime(generation)`，先清旧探测、注册日志，首批日志维护与首请求合并。服务仅绑定无请求时仍须兑现原维护期限。同步受理保留代际、ID 预留和原子文件冲突拒绝，禁止把当前 false 改成先成功再异步失败。保留必要的排他建档，目标是移除 Binder 全目录扫描。并发登记与清理必须共享受保护路径快照及删除前再核验，探测未完成不得派发；旧实例销毁不得撤新回调。连接、提交、首终态分别验收，不能靠拉长超时。若不能证明日志留存、取消、重绑和进程死亡等价，只交算法改造，逆序撤回调度与算法。

### Phase 3（长尾清债）

- **03-G，F03-07**。独占 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt`、新增 `apps/android/src/androidTest/java/com/kiyori/runtime/api/voice/relay/TtsFirstCallTest.kt`。保持同 UID 校验第一位。先按 list、select、synthesize 和未知方法核实依赖及原错误语义，只有证明等价才把完整初始化下沉到实际需要的分支。依赖未闭合时仅保留计时测试，不在 Provider 创建时预热，不增加第二个引擎。目标为无关调用触发完整初始化 0。失败撤回分派改动。
- **03-H，贯穿验证**。独占新增 `docs/TODO/multiprocess_cold_start/index.md`、`docs/TODO/README.md`、`docs/CATALOG.md`、`docs/TODO/catalog.md`。正式开发开始时先登记计划，最后归纳实测和守卫接线，按仓库文档流程更新目录。只记录可分享的汇总，不把原日志、APK 或测试私有数据入库。撤回仅移除失效引用，保留带日期的证据。

## 6. 兼容性、风险与红线核对表

| 保护面 | 白名单与不可改变的语义 | 切换失败处理 |
| --- | --- | --- |
| 产品与工具链 | 自有 APK 0.1.0 / 1，自有库 0.1.0；原生 Kotlin/Compose、既有 Rust/JNI。com.kiyori、com.kiyori.clone、com.ai.assistance.operit 和 com.ai.assistance.operit.terminal 各保持身份 | 不改版本、签名或部署方式 |
| 状态所有者 | 主 PlayerSession、:player 的 mpv 与 Surface lease、FFmpegRuntimeClient、主进程唯一代理、账号、语音、偏好、恢复协调器及日志 owner | 不新建并行状态，不静默重试、降级或另起引擎 |
| 兼容与授权 | `apps/android/src/compatibility/java`、`apps/android/src/compatibility/aidl`、JNI 签名、native 协议、组件名、进程、authority 大小写、MIME、URI grant、权限、导出、历史路由、`.operit/config.json` 与 BuildConfig.OPERIT_MARKET_COMPAT_VERSION | 只审有明确证明的内部实现改动，契约不等价即撤 |
| 存储与诊断 | Room、DataStore、原始快照、恢复日记、ObjectBox 版本及 UID 备份、崩溃记录读写和 FFmpeg 私有日志界限不可改 | 不清库、不删凭据、不解锁 RECOVERY_REQUIRED；无迁移方案不改持久格式 |
| 隔离 | :reader 不反依赖 :app；:nightmare 原 MainActivity、HarnessViewModel、执行器和命名空间；:webtoapp:shell 仅模板；:music_script 保留隔离 UID；terminal 仅父边界 | 不向 shell 注入宿主，不把远端 Provider 改到主进程 |
| 依赖与资料 | 保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、local.properties 和 work/ 证据 | 不强制联网，不凭未解析图移除 SDK。不动根双语 README、历史和许可证；若未来改 README 另立五项说明与双语核对 |

## 7. 防退化制度与自动化守卫设计

1. **双层清单核对。** B 从 SingleArtifact.MERGED_MANIFEST 解析每个变体的真实包名、Application 默认进程、组件 FQCN、authority 多值、enabled 资源条件、exported、permission、grant、multiprocess、directBootAware、initOrder 与 meta-data。用 merger blame 追根到模块或 AAR 坐标，再对比最终 APK。任何新进程、越权、跨进程移动、authority 冲突或 Startup 根变化都要求明确评审。未知来源不得自动更新白名单。构造 clone、同名 FileProvider 覆盖、库引入独立 Provider、只移 Work 根、额外 initOrder 和无匹配资源六类反例。
2. **根与递归边分开检查。** 解析保留的 androidx.startup 标记，按当前解析版本核查对应 Initializer.dependencies，记录父路径与所属进程。反射或动态依赖保留未决，配套运行期诊断只记录类、阶段、PID 和单调时钟。WorkManagerInitializer 既核根也核间接边，手工 getInstance 与实际创建次数独立计数。保留 `apps/android/src/test/java/com/kiyori/app/KiyoriApplicationWorkManagerConfigurationTest.kt:9` 的 JobScheduler 区间断言。
3. **身份与恢复时序。** D 的纯 JVM 测试用事件列表注入 API 26/27、28+、隔离 UID、clone、13 个名称、Gecko 全部条件、未知名、空名和重复进入。模拟服务不可用、未附着应用、镜像缺失、损坏日记、正常恢复；断言隔离 UID 无包名查询、无正常数据早读、失败不解锁、异常类型不变。C/E/G 用真实入口补足安装和 Binder 生命周期，测试不能以直接调用 onCreate 替代冷进程创建。
4. **资源与事件序。** A 注入注册前、注册后首次采样、回调发射及 stop 异常，计注册释放相抵和无陈旧回调。F 扩充 `apps/android/src/test/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeProtocolTest.kt:223`、268，覆盖空目录、超过 32 个、超 32 MiB、过期、非匹配文件、删除失败、撞 ID、死亡重绑和取消，断言未碰活跃文件、失败终态单次、同步拒绝不变。性能指标与契约测试分报。

## 8. 后续实测与 `verification_pending` 清单

以下均为后续有完整输入、构建环境和获准测试设备时的建议，**本轮全部未执行**。命令在产品仓根串行运行。拟新增测试须在相应工单落地后执行，测试过滤为空不作通过。仅使用脱敏、可丢弃的测试资料，不操作用户库，不向非导出组件放宽授权。

| 编号 | 状态 | 后续命令与操作 | 验收条件 |
| --- | --- | --- | --- |
| V03-01 | verification_pending | 对 debug、clone、nightly、release 分别以实际名替换 v，运行 `.\gradlew.bat :app:dependencies --configuration vRuntimeClasspath --console=plain` 与 `.\gradlew.bat :app:dependencyInsight --dependency startup-runtime --configuration vRuntimeClasspath`，再查 firebase、mlkit、profileinstaller、splitties、geckoview | 归档选择版本和来源，补齐本地 AAR 与获准的 terminal 合并边界。未解析项不得填零 |
| V03-02 | verification_pending | `.\gradlew.bat :app:tasks --all` 确认各变体任务，再逐个执行 `.\gradlew.bat :app:processDebugMainManifest --no-daemon --console=plain` 及 Clone、Nightly、Release 对应任务，留存 merged XML 与 blame | 每个变体给出最终候选、移除、重写、来源与进程，15 项逐项销账，所有新增项有归属 |
| V03-03 | verification_pending | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，对 `build/android/app/outputs/apk/debug/app-debug.apk` 运行 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk`，其他获准变体逐包复核，测试机 `adb shell dumpsys package com.kiyori`，clone 改包名 | 对齐 APK 与安装态，记录 SHA-256、API、enabled、UID、Gecko、生成 authority、Startup 根和递归边。仅有源码计数不得过关 |
| V03-04 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*ProcessStartupPolicyTest" --tests "*KiyoriApplicationWorkManagerConfigurationTest"`，再在 API 26、27、28、31+ 测试机分次冷启并 `adb shell ps -A` | 隔离服务无宿主访问，旧 API attach 不依赖未就绪 Application，异常分类稳定；主恢复一次且无越序写，损坏日记仍锁定 |
| V03-05 | verification_pending | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.provider.ProviderColdEntryTest,com.kiyori.runtime.api.voice.relay.TtsFirstCallTest"`，补测系统 SAF、授权阅读、分享、账号、代理、TTS 和工坊首次入口 | 安装与业务请求分段，权限拒绝一致；无 SAF 不建目录，工作区冲突可诊断，数据根不越界，TTS 同时首屏时无死锁，主体不重复 |
| V03-06 | verification_pending | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.player.runtime.PlayerRuntimeServiceAndroidTest"`，分别注入采样异常、默认网络、绑定网络与重绑 | 不同进程、代际正确，同网一次能力读取，失败后注册余额 0，ready 与失败互斥；记录 bind 到 ready 和首帧 |
| V03-07 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*FFmpegRuntimeProtocolTest"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.ffmpeg.runtime.FFmpegRuntimeServiceAndroidTest"` | 首绑、首提交、首回调、首终态分别计时。复测积压、空目录、probe、死亡、重绑和会话 0，主线程及 Binder 不全扫，旧探测不删新任务，保护与拒绝语义不变 |
| V03-08 | verification_pending | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.util.crash.CrashReportStoreAndroidTest,com.kiyori.feature.recovery.RecoveryPresentationTest"`，隔离样本另用 `adb shell am start -W -n com.kiyori/com.ai.assistance.operit.ui.recovery.DataRecoveryActivity`，崩溃页走应用内受控入口 | 测偏好损坏、镜像缺失、冷主进程、升级、旋转和交接失败，报告可读且不误标解决，救援不自动运行 SQL，语言主题不串代，浮窗行为不变 |
| V03-09 | verification_pending | 在受控诊断构建对照 `adb shell dumpsys activity providers` 和 `adb shell ps -A`，从 Android Studio 记录各进程冷启动方法跟踪，覆盖主、工具、预览、Node、音乐、真实 Gecko 及 SDK 首用 | 补齐每 PID 的安装、Initializer.create、SDK 实例化与首次使用时点，验证 FCM 未配置/已配置及 OCR。实例化不等于联网，未授权实网保持未决。无敏感参数落盘 |
| V03-10 | verification_pending | `adb shell perfetto -o /data/misc/perfetto-traces/kiyori03.pftrace -t 20s sched freq am wm gfx view binder_driver dalvik`，另终端触发合法入口；`adb pull /data/misc/perfetto-traces/kiyori03.pftrace` 至授权诊断目录。StrictMode 另轮执行 | 同机、同温、同数据、同编译状态按全冷、主热子冷、热重入各至少 20 对交替样本，计 attach、Provider、onCreate、bind、ready、首请求与可操作帧。报 p50/p95、失败和慢帧，主指标与慢帧率相对恶化不超 5%，原零保持零。未达样本或只前移绑定无端到端收益，不宣称提速 |

静态结果截至上述双 HEAD。没有现场证据支持 P0、真实耗时排名或已完成修复的判断。

### 可核验源码摘录

#### F03-01 · KiyoriApplication.attachBaseContext

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811-813`

```kotlin
            val code = LocaleUtils.getCurrentLanguage(base)
            val locale = LocaleUtils.getLocaleForLanguageCode(code, base)
            val config = LocaleUtils.createLocaleOverrideConfiguration(locale)
```

经过前面的进程分流后，这条路径在附加配置时就请求语言。核对时要区分已提前返回的阅读进程和仍进入该段的服务进程。

#### F03-01 · UserPreferencesManager.getCurrentLanguage

`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:371-375`

```kotlin
        val resolved = runBlocking {
            appLanguage.first()
        }
        cachedLanguageCode = resolved
        runCatching { languageMirrorPrefs.edit().putString("app_language", resolved).apply() }
```

上方内存与镜像都未返回时才同步等待首值。应将命中、未命中与恢复中三组分别观测，apply 调用无法证明落盘次数。

#### F03-02 · KiyoriUtilityTheme

`apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:18-21`

```kotlin
    val preferencesManager = remember(context) { UserPreferencesManager.getInstance(context) }
    val useSystemTheme by preferencesManager.useSystemTheme.collectAsState(initial = false)
    val themeMode by
        preferencesManager.themeMode.collectAsState(initial = UserPreferencesManager.THEME_MODE_LIGHT)
```

两个主题选择值在组合中各自订阅。即使语言已命中，仍需单独验崩溃及修复窗口的订阅边界，保留普通浮窗的主题更新。

#### F03-03 · FFmpegRuntimeService.onCreate

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:86-88`

```kotlin
    override fun onCreate() {
        super.onCreate()
        val retention = pruneFfmpegRuntimeLogs(cacheDir)
```

仅创建服务就触发一次日志保留检查。单独绑定的基线应计入这次维护。

#### F03-03 · FFmpegRuntimeService.createLogFile

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:799-802`

```kotlin
        pruneFfmpegRuntimeLogs(
            cacheDir = cacheDir,
            protectedLogPaths = protectedLogPaths,
        )
```

首请求走到日志建档时再次执行，传入保留路径。合并维护须覆盖受理中的请求，不能只统计已开始执行的任务。

#### F03-04 · PlayerNetworkSnapshotObserver.start

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt:181-183`

```kotlin
        connectivityManager.registerDefaultNetworkCallback(callback, handler)
        registered = true
        publishSnapshot("initial")
```

初次发布时注册标志已经置位。只有在注册成功后发布抛错，才会进入这里关心的失败窗口。

#### F03-04 · PlayerRuntimeService 内的 also 调用

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:345-348`

```kotlin
                                }.also(PlayerNetworkSnapshotObserver::start)
                            PlayerRuntimeProcessState.update(
                                applicationContext,
                                phase = "READY",
```

start 在赋值表达式内执行，成功后才继续发布 READY。应注入初次采样异常，核对旧回调释放与下一代重新注册。

#### F03-05 · CrashProcessIdentity.currentProcessName

`apps/android/src/main/java/com/kiyori/platform/util/crash/CrashProcessIdentity.kt:19-22`

```kotlin
        val pid = Process.myPid()
        val activityManager =
            context.applicationContext.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
        activityManager.runningAppProcesses
```

API 28 及以上已提前返回。低版本若在 attach 时取不到应用上下文，后面的进程名读取路径也无法补救，应在 26 和 27 分别核验。

#### F03-06 · WorkspaceDocumentsProvider.onCreate

`apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt:59-60`

```kotlin
            if (!workspaceRoot.exists()) {
                workspaceRoot.mkdirs()
```

安装组件就可能创建工作目录，未分支处理创建结果。验收应区分已有目录、可创建与创建失败，不能依赖调试记录判断成功。

#### F03-07 · KiyoriTtsBridgeProvider.call

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:35-38`

```kotlin
        enforceSameUid()
        val appContext = context?.applicationContext ?: return null
        (appContext as? MainApplicationInitialization)?.initializeMainApplication()
        return when (method) {
```

同 UID 校验先行，且需存在实现初始化接口的应用上下文。满足条件后才会在分派前触发初始化，应单独观测首次调用与已就绪调用。

#### F03-08 · androidx.work.WorkManagerInitializer

`apps/android/src/main/AndroidManifest.xml:354-357`

```xml
            <meta-data
                android:name="androidx.work.WorkManagerInitializer"
                android:value="androidx.startup"
                tools:node="remove" />
```

移除目标是这一项元数据。核对各变体合并清单仍需保留同一 Provider 下其他初始化器及独立组件的证据。
