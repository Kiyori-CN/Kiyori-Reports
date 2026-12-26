# Wave 0 · 三个独立工作区冷启动、Android 运行性能与 Debug APK 字节审计

三条独立进程路径均在宿主重型初始化前返回。优先处理阅读配置同步首读、图片生成 ViewModel 内退出诊断、工坊语言首读与初始搜索防抖、前台服务同步等待。现包 587,469,119 B，23 段 ZIP 填充共 27,500,562 B。外层 90 个 native 库通过静态 16 KB 段检查，私有 gzip 另含符号。Release 未启用 R8。工单与验收见工作交接包 plan.md。

## 观察范围与基线

- 性能与包体分析 · 20261226-wave0-perf-startup-apk
- 2026-12-26T14:15:00\+08:00
- Codex · local
- 68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净
- Android 源码与现有生成输入、合并清单和 Debug APK 二进制清单
- 三个子进程、八个主壳场景、进程间外观与后台负载
- ZIP 成员、DEX 定义、重复摘要、嵌套 APK、ELF、资源和 R8 规则

## 未检查的范围

- 不构建、不运行应用或设备、不调用远端、不投稿。未取得 Release 实包、编译器稳定性报告、运行栈、堆或帧轨迹。

## 用户与 Agent 场景

- 工具箱、AI 快捷入口与负一屏进入三工具，返回、重入及切换外观
- 长会话、跨页滑动、后台下载、导入与服务唤醒
- 同变体全量打包和增量包复测

## 推荐处理顺序

- A01
- A02
- A04
- A03
- A05
- B01
- C01
- C03
- A06
- B08
- A07
- A08
- A09
- A10
- B02
- B03
- B04
- B05
- B06
- B07
- B09
- B10
- B11
- B12
- C02
- C04
- C05
- C06
- C07

## 证据口径与复测边界

观察日 2026-12-26。git status --short --branch 仅有 main...origin/main。初稿以 rg 追踪源码并读取 build/android/app/outputs/apk/debug/app-debug.apk，SHA-256 2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75。二进制 AXML 行 2、287 标识 com.kiyori 0.1.0 / 1，debuggable、extractNativeLibs、largeHeap 均为真。按 AXML 字符串池、起始标签与属性解析组件，和 build/android/app/intermediates/merged\_manifests/debug/processDebugManifest/AndroidManifest.xml 对照。生成树行号仅作本次快照，修改点回到源码与生成脚本。confirmed 表示可复核的静态行为或制品数据。风险发生率与收益均需复测。  
　以点击为 T0，分别记首个实际呈现帧、可点主操作以及完成首项真实响应。冷子进程与同进程热重入分桶，主壳冷启另测。空列表、loading 与报告已绘制信号不能替代交互成功。  
　续核使用系统 Python -B，按 baseline.commit 逐一比对 locations 与正文显式路径区间，核实合并清单中 21 个 Provider、6 个 Startup 名称与行号。复用初稿扫描，不重新统计全仓。复核 APK 摘要、各榜单成员大小与方法、间隙、跨目录分组路径与摘要、两份 POI XML 及模板 aapt2。报告库预检只验证报告准入。

## A0 · APK 全部 Provider 与显式 Startup 元数据

以下数字为 AXML 行。主进程指无进程覆写且 Application 未改默认进程。共 21 个 Provider，含 5 个目标进程组件。AndroidX Startup 的 6 个显式入口均挂于默认进程的 InitializationProvider。宿主 apps/android/src/main/AndroidManifest.xml:350-357 移除 WorkManagerInitializer。不能凭依赖存在推定 Firebase、ML Kit、ONNX Telemetry、Emoji、ProfileInstaller 或自动 WorkManager 在三个子进程初始化。未穷举依赖库内部运行时反射调用。  
　484 主进程 Provider rikka.shizuku.ShizukuProvider  
　491 主进程 Provider androidx.core.content.FileProvider  
　500 主进程 Provider com.ai.assistance.operit.provider.WorkspaceDocumentsProvider  
　510 主进程 Provider com.kiyori.feature.documents.ReaderDocumentProvider  
　533 主进程 Provider com.ai.assistance.operit.provider.MemoryDocumentsProvider  
　543 :repair Provider com.ai.assistance.operit.provider.OperitDataDocumentsProvider  
　554 主进程 Provider androidx.startup.InitializationProvider  
　559 主进程 Startup androidx.emoji2.text.EmojiCompatInitializer  
　562 主进程 Startup androidx.lifecycle.ProcessLifecycleInitializer  
　565 主进程 Startup com.king.logx.initialize.LogXInitializer  
　568 主进程 Startup androidx.profileinstaller.ProfileInstallerInitializer  
　571 主进程 Startup okhttp3.internal.platform.PlatformInitializer  
　574 主进程 Startup splitties.init.AppCtxInitializer  
　733 主进程 Provider com.kiyori.platform.accounts.kiyori.KiyoriEntitlementProvider  
　961 主进程 Provider com.kiyori.platform.network.KiyoriNetworkProxyBridgeProvider  
　965 主进程 Provider com.kiyori.runtime.api.voice.relay.KiyoriTtsBridgeProvider  
　1040 :nightmare Provider com.abrah.nightmare.embedded.NightmareFileProvider  
　1083 主进程 Provider com.ai.assistance.operit.terminal.provider.UbuntuDocumentsProvider  
　1256 :webtoapp Provider com.webtoapp.core.host.files.FileLibraryDocumentsProvider  
　1267 :webtoapp Provider com.webtoapp.embedded.WebToAppFileProvider  
　1701 :reader Provider io.legado.app.api.ReaderProvider  
　1715 :reader Provider io.legado.app.embedded.ReaderShareProvider  
　1725 主进程 Provider com.canhub.cropper.CropFileProvider  
　1787 主进程 Provider com.google.mlkit.common.internal.MlKitInitProvider 顺序 99  
　2198 主进程 Provider com.google.firebase.provider.FirebaseInitProvider 顺序 100  
　2331 主进程 Provider ru.noties.jlatexmath.JLatexMathInitProvider  
　2357 主进程 Provider ai.onnxruntime.TelemetryInitializer 顺序 100  
　Provider 在 attach 之后、Application.onCreate 之前。libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt:37-64 的 matcher 是 lazy，创建只返回 true。libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderShareProvider.kt:8-15 只覆写只读打开与删除。libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareFileProvider.kt:4-9 在 attachInfo 包裹 Context。libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/files/FileLibraryDocumentsProvider.kt:17-33 延迟 documents，onCreate 返回 true。libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:47-56 包装两个 Provider 的 Context，生成改写见 tools/webtoapp/integration.py:300-324。FileProvider 继承路径不推定为零成本。主进程 apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:32-37 的 onCreate 与后续调用也须分开计。

## A1 · 同一入口的分流与宿主反证

apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt:215-237 清焦点、协程记录最近、同步分发 → apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:447-465。apps/android/src/main/java/com/kiyori/feature/toolbox/AiDrawerToolShortcuts.kt:55 调同一分发。apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:285-315 为负一屏直接分发。主壳 apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:150-156 准备前置项，190-210 在 Choreographer 回调后 post，再从 Default 走完整初始化。  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:104-128 每进程创建 IO scope、锁、布尔位，ImageLoader 和 AppDatabase 均 lazy。786-807 先验 UID 与进程，工坊与生成 wrap，阅读直接附着，均跳过 808-827 宿主 LocaleUtils。apps/android/src/main/java/com/kiyori/platform/util/crash/CrashProcessIdentity.kt:12-36 区分平台进程名与旧平台查询。libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:13-18 非 webtoapp 前缀还调用 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/GeckoRuntimeProvisioner.kt:116-130 读 proc。apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:141-149 工坊安装设计与 runtime 后 return，152-156 生成安装代理和设计后 return，158-309 阅读注入设计与 runtime 后 return。  
　因此 311-325 主进程恢复、326-356 SSH 与代理配置、366-384 公用 JSON 等、404-470 日志/偏好/语言/AIMessageManager/插件、507-610 PDFBox、LanguageFactory、Room 预热、池与调度器不能列为这三个分支的同步负担。未见子进程启动宿主 ObjectBox、第二个 Mihomo 或直接初始化宿主 AI 扩展。658-661 工坊按需返回委托 ImageLoader。885-906 宿主 trim 有 mainApplicationInitialized 守卫。跨进程回到宿主的 AI/TTS 等入口须另记进程。

## A2 · 外观发布和跨进程资源

apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:204-226 SideEffect 安装 Intent 委托，外观就绪后更新兼容 Bundle。229-285 构建完整快照，包括主题、字体、语言、指纹和 9 个 LiquidGlass 字段，在 IO 发布。apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationAppearance.kt:11-51 优先用委托。apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:144-188 写 Bundle，230-254 解包，318-386 锁内读持久修订和指纹、去重、更新内存与写文件，锁外包内广播，启动时只复制 latestSnapshot。广播并非订阅前的持久重放，早点击、进程重建、同修订不同内容应分别测。  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:219-305 应用级非导出接收、语言变更后更新资源、拒绝旧修订、接受相同修订并解析 9 个玻璃字段。apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:171-222 归一化、最多 4 项缓存。apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:28-56 提供解析结果和 backdrop。apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:83-152、apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:78-151 都先读 Intent，DisposableEffect 注册并释放接收器，内存命中先用，用户包在 IO 取。两处调用 shouldAcceptRevision，未走 apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:389-411 的 shouldAcceptSnapshot。生成 Chrome 155-224 应用排版、状态栏、触感和导航，工坊 Chrome 152-176 和 286、370 接入排版、玻璃与 FAB。apps/android/src/main/java/com/kiyori/design/theme/Type.kt:32-76、82-103 文件字体检查仍在调用线程。  
　同修订不可一律拒绝。shouldAcceptRevision 允许相等，shouldAcceptSnapshot 在正修订相等时要求内容改变且新主题包指纹非空并发生变化，双零另行放行。以实际分支为准。覆盖同 ID 包、只换字体、乱序广播、重建时 Intent 早于发布，逐项记录接收端修订及资源命中。

## A3 · 阅读冷启到可交互

apps/android/src/main/java/com/kiyori/integration/reading/ReaderLauncher.kt:15-20、36-58 → libraries/reader/app/src/main/java/io/legado/app/ui/main/MainIntent.kt:50-60 显式 ROUTE\_MAIN、NO\_ANIMATION，非 Activity 加 NEW\_TASK，旧系统从宿主覆盖转场。libraries/reader/app/src/main/AndroidManifest.xml:91、114-134 与 AXML 1532-1540，非导出、默认 standard、alwaysRetainTaskState、adjustResize、PiP，关闭 OnBackInvoked，未独立指定 affinity。libraries/reader/app/src/main/res/values/themes.xml:3-8 的 Base.AppTheme 禁用动画，不能把其他 splash 样式算在入口上。apps/android/src/main/res/values/kiyori\_reader\_theme.xml:4-37 是后置的阅读主题。  
　libraries/reader/app/src/main/java/io/legado/app/embedded/LegadoReaderRuntime.kt:15-26 → libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderProxyBridge.kt:44-49 保留应用上下文和默认 selector，装设计/收广播 → libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderWebView.kt:25-38 设数据目录 → libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderContext.kt:14-27、79-94 存储隔离，手工注入 Splitties → libraries/reader/app/src/main/java/io/legado/app/App.kt:101-145 同步设置快照、迁移判断、Koin 注册、Coil3 工厂、11 个配置网关、ReadBookConfig 非 eager、语言与日夜设置。libraries/reader/app/src/main/java/io/legado/app/help/config/LocalConfig.kt:21、80-83 是本地 SP。App 146-177 的取色解码有 design == null 门槛，内嵌常规路径不满足。178-197 注册崩溃处理、生命周期、Rhino 和四个通知渠道，libraries/reader/app/src/main/java/io/legado/app/help/DefaultData.kt:22-50 有待迁移才异步导入。198-226 订阅 WebDAV、夜间和日志等，228-265 延迟 1200 ms 后预热排版，再延迟 1300 ms 后清 DAO 等，均是代码延时。libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:129-135 lazy Room 允许主线程查询，非已证实主线程开库。libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:1495-1498、1515-1518 两次查询有 IO。  
　libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:416-452、534-570 → libraries/reader/app/src/main/java/io/legado/app/base/BaseComposeActivity.kt:58-130 接受快照、设置主题、setContent 和新 Intent。libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderLocale.kt:31-58 取宿主或阅读语言。libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt:76-109、148-169 与 libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeComponents.kt:284-285 接颜色与字体。API 34 起打开和关闭覆盖，旧系统 finish 清转场，代理与快捷方式在 IO。默认阅读、恢复正文和 Web 服务权限分支另测。libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:253、982-993 以 initialLoading 结束报告绘制，空组加载中不绘 EmptyMessage，1025-1026、1834-1835 已有组和书的 key/type。libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:972 → libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavigator.kt:443-464 先退栈再 finish。按首本可打开或真实空架可操作计时。

## A4 · 图片生成冷启到可交互

apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt:10-33 API 31 门槛、显式 Intent、NO\_ANIMATION、外观和可选 initial\_view，没有非 Activity NEW\_TASK 分支。libraries/nightmare/src/main/AndroidManifest.xml:15-28 与 AXML 1023-1045，MainActivity 非导出 singleTop，别名独立，adjustResize。libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt:17-59 目录与 SP 独立，getResources 同步读取语言 tags 后检查缓存。libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareProxyBridge.kt:39-45 设 selector，117 请求时才查询。libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareEntitlements.kt:24-30 为操作准入，build/android/nightmare/generated/main/java/com/abrah/nightmare/HarnessOps.kt:152-154 和 build/android/nightmare/generated/main/java/com/abrah/nightmare/api/ApiCore.kt:186，不能挪为整页预检。  
　关键改写 tools/nightmare\_mobile/ui\_adaptation.py:112-142。实际生成 build/android/nightmare/generated/main/java/com/abrah/nightmare/MainActivity.kt:161-221 先 setContent、chrome.Theme、libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt:16-64，连续两个 withFrameNanos 后进入 226-266 的 IO 准备。安装崩溃 handler，SelectedModel、HMX、API、放大器、模型、分割/解析/姿态/细节/深度、遮罩、DiT、视频判定与 Prefs 顺序准备，另开线程加载 PromptTokens。成功才构建 HarnessViewModel 和 HarnessScreen，失败显示截取至 180 字符的信息与重试。build/android/nightmare/generated/main/java/com/abrah/nightmare/HarnessViewModel.kt:9957-9974 仍同步调用退出诊断，见 build/android/nightmare/generated/main/java/com/abrah/nightmare/CrashReport.kt:277-318，之后 refreshModels、resumeMove 和更新。277-296（生成 MainActivity）新 Intent 刷新 hostIntent 并处理受限 op，历史标志不重放。  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:337、421-436、516 抽屉退出、弹层与分类 Back。生成 MainActivity 105-158 在 trim、start、stop、finishing 分流 PictureModels 和 BackendIdle，旋转例外。回桌面不能等同进程结束。libraries/nightmare/upstream/app/src/main/res/values/themes.xml:6-9 与 libraries/nightmare/upstream/app/src/main/res/values/colors.xml:5 经 tools/nightmare\_mobile/ui\_adaptation.py:38-42 变成 Light 和白色，已核生成 res/values/themes.xml 6-9、colors.xml 5。深色进入的颜色跳变待测。以模型/画布可操作计时。

## A5 · 应用工坊冷启到可交互

apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppLauncher.kt:11-31 NO\_ANIMATION，外观、实际语言、可选路由，非 Activity 加 NEW\_TASK。apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt:116-137 → apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:331-375 内存、SP 镜像、未命中才 runBlocking。tools/webtoapp/integration.py:153-163、300-325 适配 delegate、导出模板与清单，AXML 1103-1111 非导出 singleTop、adjustResize、禁预测返回，libraries/webtoapp/upstream/app/src/main/res/values/themes.xml:3-26 继承 DayNight，透明款 60-67 不属于此入口。  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:9-27、libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppProxyBridge.kt:13-21 安装代理、API 28\+ 主工作区设置 WebView 后缀，new 委托并 initializeEmbedded。libraries/webtoapp/build.gradle.kts:26-30 两标志均 false。build/android/webtoapp/generated/main/java/com/webtoapp/WebToAppApplication.kt:42-83、85-116、118-145 IO 作用域、previewTrust、Gecko 查库 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/GeckoRuntimeProvisioner.kt:40-52、Strings，85-116 Node/独立 shell/预览分流，普通工坊与预览在预览分支前的 101 先读本地语言、103-109 Koin，118-140 求值仓库、健康监控、截图、Room 等注入，142-145 IO 恢复 MCP。libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/di/AppModule.kt:23、libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/database/AppDatabase.kt:38-40、1345-1396 构造库不能推定立即执行 SQL。libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/AppStartupManager.kt:22-43 同步 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/LoggingStartup.kt:8-13 和 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/ShellRuntimeStartup.kt:17-33，libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/shell/ShellRuntimeServices.kt:14-24 留四项引用。libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/shell/ShellModeManager.kt:37-75 首次检查 app\_config.json 并缓存，实包缺 assets/app\_config.json，不能算一次成功的 JSON 解析。安全初始化 Default，libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/LegacyHttpUrlMigrationStartup.kt:14-16 空实现，libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/RuntimeWarmupStartup.kt:11-28 后台系统优化、文件预读、镜像探测调用及版本预热，libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/BackgroundServicesStartup.kt:15-26 启动监控，未实测网络。  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt:53-126 在 super 前接语言，检查重复启动、shell 与 URL，组合里再次应用语言并写偏好，更新 bar/decor 背景。128-190 内嵌跳过引导，收集 MCP 事件。196-226 新 Intent 先接外观、嵌入时应用语言，仅非空路由更新 requestedInitialRoute，另有 setIntent。libraries/webtoapp/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt:239-279 创建 VM、路由防重、HOME 和页内动画，根回调 finish。libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:169-189、230-235、480-482、1134-1168 生命周期订阅、错误 Snackbar、空态或按 id 列表。首个可打开项目或经确认的空项目创建入口才计就绪。

## A6 · 返回、恢复与进程驻留的验证矩阵

三个 MainActivity 均无显式独立 taskAffinity、excludeFromRecents 或 documentLaunchMode。标准壳点击没有要求另建任务。singleTop 只涉及栈顶复用，阅读还需覆盖连续点击的标准实例行为。宿主 AXML 592 为 singleTask。不能由进程名推定最近任务数量。逐一检查工具箱搜索、AI 来源、负一屏、非 Activity 工坊、横竖屏、分屏、Home/Recents、进程回收后恢复。录屏检查系统起始窗口、第一张应用帧及内容就绪三点，分别记录浅深色、跟随系统、用户包同 ID 替换、大字体、减少动态/透明、省电与 TalkBack。不能用强杀或另起任务实现退出。  
　阅读 AppConfigStore 和设计接收器、工坊委托和后台 scope、生成模型和图像缓存各有进程生命周期。逐进程记 Java/native/graphics PSS、WebView 和后台线程，退出即刻、30 s、120 s 及压力回调复测。以未播放/未构建/未生成与有任务两组分开，保留每次原值。  
　转场判据按窗口拆分。合并清单 L1532–1540、L1023–1030、L1103–1111 分别为 Base.AppTheme、nightmare\_Theme.Nightmare、wta\_Theme.WebToApp。三条入口的 NO\_ANIMATION 只说明请求抑制转场，不能证明系统起始窗口与应用首帧同色，两个帧回调也不能证明两帧已经上屏。用录屏与帧时间线对齐点击、起始窗、首帧、主题稳定和首个可操作事件。打开与关闭分开计，保留源页搜索、抽屉和滚动位置。

## B0 · 全仓扫描分母和候选矩阵

rg --files 的 Java/Kotlin 中取 src/main、compatibility、androidMain、commonMain、nativeMain、debug、release，去掉 assets。按路径首两段分组，含 buildSrc、上游、工具和终端，不解析变体可达性。文件取 UTF-8，按字面匹配统计，含注释及测试夹具可能性。itemsDsl 在包含 Lazy 和 @Composable 的文件里匹配 items 或 itemsIndexed 后跟左括号，数到配对右括号，查具名 key 与 contentType。位置参数、封装 DSL、同质行和预览会造成误差。其余命中也不推定线程、实际注册数或编译器稳定性。  
　列顺序为 files / composeFiles / @Composable / itemsDsl / noKey / noType / runBlocking / .commit\(\) / .rawQuery\( / .execSQL\( / BitmapFactory.decodeFile / .readText\( / JSONObject\( / CoroutineScope\( / registerReceiver\( / unregisterReceiver\( / ConcurrentHashMap / Regex\( / .layerBackdrop / .firstVisibleItemScrollOffset / .collectAsState\( / .collectAsStateWithLifecycle\(  
　ALL 6084 1548 6953 607 135 550 257 57 90 545 68 479 2229 220 31 17 594 1649 73 69 1057 354  
　tools/ffmpegkit\_native\_build 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0  
　buildSrc/src 23 0 0 0 0 0 0 0 0 0 0 3 0 0 0 0 0 7 0 0 0 0  
　libraries/webtoapp 880 199 1137 99 29 98 14 2 2 43 7 186 152 34 7 3 75 314 0 0 23 112  
　apps/codex-runtime 8 0 0 0 0 0 0 0 0 0 0 2 1 3 0 0 2 3 0 0 0 0  
　apps/antigravity-runtime 10 0 0 0 0 0 2 0 0 0 0 2 2 2 0 0 0 6 0 0 0 0  
　extensions/apktool 8 0 0 0 0 0 0 0 0 0 0 0 25 0 0 0 0 0 0 0 0 0  
　tools/shower 27 2 4 0 0 0 0 0 0 0 0 0 13 0 0 0 7 0 0 0 0 0  
　libraries/mnn 10 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0  
　libraries/fbx 4 0 0 0 0 0 0 0 0 0 1 0 2 0 0 0 0 0 0 0 0 0  
　libraries/mmd 4 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0  
　libraries/dragonbones 3 2 2 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0  
　libraries/shower 14 0 0 0 0 0 0 0 0 0 0 0 9 6 0 0 0 1 0 0 0 0  
　libraries/scene 4 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0  
　libraries/llama 3 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0  
　libraries/terminal 77 15 62 4 1 4 4 19 0 0 0 4 8 4 0 0 13 30 0 0 30 0  
　libraries/agent-runtime-contract 7 0 0 0 0 0 0 0 0 0 0 0 19 0 0 0 0 6 0 0 0 0  
　apps/android 2662 820 3771 326 84 295 190 24 88 349 24 152 1761 134 14 8 393 981 51 58 998 70  
　libraries/nightmare 251 61 382 14 2 13 5 7 0 0 19 48 196 6 2 0 13 116 0 0 1 0  
　libraries/quickjs 4 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 4 0 0 0 0 0  
　libraries/reader 2084 449 1595 164 19 140 42 5 0 153 17 82 39 31 8 6 87 185 22 11 5 172  
　另有 257 处 graphicsLayer，84 处全局定位，6 处 composed，236 处 sortedWith，3401 处 filter，278 处 readBytes，368 处 listFiles，234 处 writeText，261 处 decodeFromString，44 处 decodeStream，48 处 decodeByteArray，1 处 GlobalScope。

## B1 · 逐页反证与优化边界

软件首页 apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:351-396 按 STARTED 刷新天气，除 homeSummary 还收整个 workspaceState 仅触碰温度单位。apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:429-445、567-574 有壳采样层和邻页预组，需区分生命周期 STARTED 和实际可见。apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt:249-253 有折叠比例派生，但 279-283 历史计数在谓词内构造集合。  
　AI 首页 apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:792-799、831-858 中空会话建议和带 stableKey 的非 Lazy 窗口共用滚动列。540-554 清理锚点，586-622 缓存投影、稳定回调，1412-1420 正文清理限菜单打开，1676-1682 摘要正则在 remember 内。apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:221-233 仅非流式识图正则，派生是否展开。apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1104-1110、1266、1374、1472、1592-1595 IME 已用 provider 和 graphicsLayer。1159-1167、1268-1269 按方案采样。不能据此宣称每 token 重绘全屏。  
　浏览器 apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt:392-404、432-436、1359-1363 已缓存媒体、书签与文件夹投影。apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBrowserHostState.kt:385-420 的 data class 同时携带进度和多个 List。apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserTabOverview.kt:237-241 已有 sessionId，单一类型省略 contentType 不能证明无法复用。  
　文件双栏 apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:257-268 记忆项目排序，1581-1589 用 snapshotFlow 保存位置，1600-1605 IO 查本地容量。apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:238-255 有路径/环境作用域、key 与类型。兼容工作区 apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt:919-965 和 1012-1017、1393-1411 的过滤、排序及日期解析不可直接归到主双栏。  
　工具箱 apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt:269-309 分组、常用和最近有 remember，查询变化对 groups.values 做 flatten 再过滤，319-360 和 448-472 已分类键控。设置 apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:488-515 收代理、主题与语言，597-601 分组有稳定 key/type。数据类含 List 只作为换引用和比较成本候选，需编译器报告和采样，不批量标 Stable。

## B2 · 阻塞与泄漏排除项

主线程阻塞风险最高为高，尚未复现 ANR。libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppContainerBackground.kt:65、94 的九宫格解码有 IO。apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:414-419、1585-1592 的两处图像解码也有 IO。libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt:32-35 的 commit 属 Fragment 事务。libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:28-43 的 commit 在签名迁移函数，不能归进 initialize。apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:550-555 的宿主 Room 预热用 applicationScope。数据库允许主线程查询与已发生慢 SQL 分开。未取得附着 View 的跨线程修改和同步屏障泄漏证据。  
　libraries/reader/app/src/main/java/io/legado/app/model/AudioPlay.kt:61-64、450-470 强引用具有身份判断与注销，libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:2108-2110 配对。libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:759-762 是 null receiver 查电池，libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:219-242 是进程常驻接收器。apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:62-84 有 onDispose。apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt:31-51、113-114 的分支缓存跟随 singleton，按仓库键增长，未见容量限制，值为短文本，需先量基数。没有用注册减注销作为泄漏数量。  
　复核方法。用相同输入重放左右滑动、长会话流式更新与慢 URI，在主线程轨迹区分锁等待、Binder、读流、解码与布局。按页面记录实际组合次数、跳过次数、慢帧分布。对 B12 重复打开、关闭和快速重开预览，区分服务仍在工作、清理中与已停止。清理结束后再检查旧 Activity 的强引用链，记录任务代际、观察窗口及堆快照差异，不能用 PSS 增长单独判定泄漏。

## C0 · 按 ZIP 中央目录计费

Python zipfile 以 metadata\_encoding=utf8 兼容未标 UTF-8 的路径。逐项解压校验 CRC 并散列，按顶级路径和 classes 数字可选 .dex 归组，互斥。总大小 587469119 B，约 560.254 MiB。下表依次为条目、原始 B、包内载荷 B、STORE 数、包内载荷占整包百分比。  
　lib 90 486915416 196873153 0 33.512%  
　assets 1460 230793707 180254845 398 30.683%  
　res 2553 8747510 5762820 2493 0.981%  
　dex 50 439816340 160901604 0 27.389%  
　META-INF 176 48381 20226 2 0.003%  
　other 9914 20177292 12858336 5 2.189%  
　全部 14243 1186498646 556670984 2898 94.757%  
　绝对路径未写入。成员压缩后载荷 556670984 \+ 本地头和名称 1530729 \+ 本地 extra 4109 \+ 描述符 0 \+ 填充 27500562 \+ APK 签名块 4096 \+ 中央目录至末尾 1758639 = 587469119 B。中央目录偏移 585710480。签名块按 APK Sig Block 42 与两侧长度校验边界，未做签名信任验证。成员原始和不等于安装空间。以下榜单按 compress\_size 降序，同值沿用本地头顺序。每行依次为排名、原始字节、压缩后字节、方法 0 存储或 8 DEFLATE、成员路径。

## C · 总榜 Top 50

1 195620848 76533288 8 lib/arm64-v8a/liblo-native-code.so  
　2 53788140 53801858 8 assets/ubuntu-resolute-arm64-kiyori-v1.tar.xz  
　3 26948387 26955935 8 assets/packages/apktool.toolpkg  
　4 46335272 18591302 8 lib/arm64-v8a/libkiyori\_mihomo.so  
　5 36307776 14826800 8 lib/arm64-v8a/libonnxruntime.so  
　6 46063112 12200617 8 classes34.dex  
　7 11412717 11412717 0 assets/subpack/windows.zip  
　8 18963000 9943655 8 lib/arm64-v8a/libavcodec.so  
　9 8929471 8362433 8 assets/template/webview\_shell.apk  
　10 14700060 8130755 8 assets/subfont.ttf  
　11 11120765 7634056 8 assets/manga-vision/detector-v4-s\_int8.onnx  
　12 6984708 6984708 0 resources.arsc  
　13 18122772 6946874 8 classes4.dex  
　14 12341224 6467202 8 lib/arm64-v8a/libmpcodec.so  
　15 6733062 6346817 8 assets/desktop.apk  
　16 15274352 5854448 8 classes.dex  
　17 15284372 5844974 8 classes23.dex  
　18 17947504 5593587 8 lib/arm64-v8a/libMNN.so  
　19 14439268 5300870 8 classes31.dex  
　20 13604552 5203556 8 classes32.dex  
　21 12642560 5197425 8 lib/arm64-v8a/libmpv.so  
　22 13308656 5084599 8 classes40.dex  
　23 12113616 4908708 8 classes35.dex  
　24 11665696 4902595 8 classes36.dex  
　25 11064544 4689888 8 lib/arm64-v8a/libmlkit\_google\_ocr\_pipeline.so  
　26 11444072 4619841 8 lib/arm64-v8a/libnightmare\_diffusion\_core.so  
　27 11796172 4611556 8 classes37.dex  
　28 10517828 4487128 8 classes41.dex  
　29 10563300 4222000 8 classes43.dex  
　30 16583067 4196123 8 assets/network/geodata/geoip.dat  
　31 9768896 4031784 8 classes38.dex  
　32 9984560 3921137 8 classes29.dex  
　33 10036184 3880372 8 classes8.dex  
　34 9961388 3877275 8 classes27.dex  
　35 9024812 3798676 8 classes42.dex  
　36 10354548 3787553 8 classes30.dex  
　37 9439164 3744732 8 classes15.dex  
　38 9797188 3688490 8 classes46.dex  
　39 9820856 3679614 8 classes22.dex  
　40 3656008 3656008 0 assets/image\_processing/runtime/libncnn.so.gzip  
　41 12978728 3625779 8 classes47.dex  
　42 9094912 3410733 8 classes21.dex  
　43 8916392 3392901 8 classes24.dex  
　44 8820248 3389751 8 classes6.dex  
　45 8530948 3305701 8 classes14.dex  
　46 7772928 3251134 8 lib/arm64-v8a/libkiyori\_mnnsr.so  
　47 8213876 3083815 8 classes19.dex  
　48 7645588 3020135 8 classes20.dex  
　49 10795096 2984609 8 lib/arm64-v8a/libllama-common.so  
　50 2956026 2956026 0 assets/share/config/images\_colibre.zip

## C · lib Top 50

1 195620848 76533288 8 lib/arm64-v8a/liblo-native-code.so  
　2 46335272 18591302 8 lib/arm64-v8a/libkiyori\_mihomo.so  
　3 36307776 14826800 8 lib/arm64-v8a/libonnxruntime.so  
　4 18963000 9943655 8 lib/arm64-v8a/libavcodec.so  
　5 12341224 6467202 8 lib/arm64-v8a/libmpcodec.so  
　6 17947504 5593587 8 lib/arm64-v8a/libMNN.so  
　7 12642560 5197425 8 lib/arm64-v8a/libmpv.so  
　8 11064544 4689888 8 lib/arm64-v8a/libmlkit\_google\_ocr\_pipeline.so  
　9 11444072 4619841 8 lib/arm64-v8a/libnightmare\_diffusion\_core.so  
　10 7772928 3251134 8 lib/arm64-v8a/libkiyori\_mnnsr.so  
　11 10795096 2984609 8 lib/arm64-v8a/libllama-common.so  
　12 6487704 2719827 8 lib/arm64-v8a/libkiyori\_realcugan.so  
　13 6340080 2655918 8 lib/arm64-v8a/libkiyori\_realsr.so  
　14 5385960 2408541 8 lib/arm64-v8a/libavfilter.so  
　15 4892504 2374635 8 lib/arm64-v8a/libsherpa-ncnn-jni.so  
　16 6565264 2147561 8 lib/arm64-v8a/libllama.so  
　17 5022600 2121420 8 lib/arm64-v8a/libfoxlet.so  
　18 3556552 2015031 8 lib/arm64-v8a/libavformat.so  
　19 4283608 1900542 8 lib/arm64-v8a/libmpfilter.so  
　20 3755168 1575151 8 lib/arm64-v8a/libsherpa-mnn-jni.so  
　21 2970632 1492176 8 lib/arm64-v8a/libmpformat.so  
　22 4529896 1450544 8 lib/arm64-v8a/libMmdWrapper.so  
　23 2913904 1433695 8 lib/arm64-v8a/libgltfio-jni.so  
　24 4368792 1403032 8 lib/arm64-v8a/libMNNWrapper.so  
　25 2940872 1379707 8 lib/arm64-v8a/libkiyori\_runtime\_jni.so  
　26 2866928 1291274 8 lib/arm64-v8a/libfilament-jni.so  
　27 2406200 1175236 8 lib/arm64-v8a/libarchive-jni.so  
　28 2576608 946632 8 lib/arm64-v8a/libobjectbox-jni.so  
　29 1498688 942087 8 lib/arm64-v8a/libbusybox.so  
　30 1696448 856670 8 lib/arm64-v8a/libbash.so  
　31 1517992 726934 8 lib/arm64-v8a/libkiyori\_search\_jni.so  
　32 2277600 695030 8 lib/arm64-v8a/libdragonbones\_native.so  
　33 1362656 642470 8 lib/arm64-v8a/libquickjsjni.so  
　34 1649504 584306 8 lib/arm64-v8a/libnss3.so  
　35 1273840 558517 8 lib/arm64-v8a/libsqlite3.so  
　36 1084776 557108 8 lib/arm64-v8a/libnmjs.so  
　37 1236160 549763 8 lib/arm64-v8a/libmpscale.so  
　38 1399680 522754 8 lib/arm64-v8a/libFbxWrapper.so  
　39 1374336 501772 8 lib/arm64-v8a/libc\+\+\_shared.so  
　40 1409000 483487 8 lib/arm64-v8a/libggml-base.so  
　41 1339720 474503 8 lib/arm64-v8a/libfreebl3.so  
　42 680928 436133 8 lib/arm64-v8a/libmusl-linker.so  
　43 1139352 398709 8 lib/arm64-v8a/libtoolpkgwasm.so  
　44 1468864 385019 8 lib/arm64-v8a/libggml-cpu.so  
　45 982136 374449 8 lib/arm64-v8a/libomp.so  
　46 742952 344001 8 lib/arm64-v8a/libmputil.so  
　47 698224 279985 8 lib/arm64-v8a/libssl3.so  
　48 638312 276985 8 lib/arm64-v8a/libswscale.so  
　49 563416 262507 8 lib/arm64-v8a/libfilament-utils-jni.so  
　50 548840 256062 8 lib/arm64-v8a/libffmpegkit.so

## C · assets Top 50

1 53788140 53801858 8 assets/ubuntu-resolute-arm64-kiyori-v1.tar.xz  
　2 26948387 26955935 8 assets/packages/apktool.toolpkg  
　3 11412717 11412717 0 assets/subpack/windows.zip  
　4 8929471 8362433 8 assets/template/webview\_shell.apk  
　5 14700060 8130755 8 assets/subfont.ttf  
　6 11120765 7634056 8 assets/manga-vision/detector-v4-s\_int8.onnx  
　7 6733062 6346817 8 assets/desktop.apk  
　8 16583067 4196123 8 assets/network/geodata/geoip.dat  
　9 3656008 3656008 0 assets/image\_processing/runtime/libncnn.so.gzip  
　10 2956026 2956026 0 assets/share/config/images\_colibre.zip  
　11 2378590 2378590 0 assets/image\_processing/runtime/libc\+\+\_shared.so.gzip  
　12 4706040 2163104 8 assets/templates/shared/android-tools/aapt2-arm64-v8a  
　13 2062034 2062034 0 assets/anima/harem1mp/tokenizers\_\_qwen.json.gzip  
　14 2571773 1789214 8 assets/shizuku.apk  
　15 1696554 1696554 0 assets/share/filter/oox-drawingml-cs-presets  
　16 4290986 1505651 8 assets/network/geodata/geosite.dat  
　17 1252771 1252771 0 assets/share/registry/main.xcd  
　18 1168964 1168964 0 assets/image\_processing/runtime/libMNN.so.gzip  
　19 1164019 1164019 0 assets/emoji/surprised/surprised\_5.gif  
　20 1289603 1094386 8 assets/models/silero\_vad.onnx  
　21 1306208 896828 8 assets/shower-server.jar  
　22 684009 684009 0 assets/unpack/program/offapi.rdb  
　23 891872 617111 8 assets/mlkit-google-ocr-models/gocr/gocr\_models/line\_recognition\_legacy\_mobile/Hani\_ctc/optical/lstm\_model.fb  
　24 611805 611805 0 assets/anima/harem1mp/tokenizers\_\_t5.json.gzip  
　25 606121 606121 0 assets/image\_processing/runtime/libMNN\_CL.so.gzip  
　26 886720 569436 8 assets/mlkit-google-ocr-models/gocr/gocr\_models/line\_recognition\_legacy\_mobile/Jpan\_ctc/optical/lstm\_model.fb  
　27 535343 535343 0 assets/emoji/surprised/surprised\_3.gif  
　28 1030472 531273 8 assets/material\_symbols/rounded.ttf  
　29 934888 524950 8 assets/ditlibs/libggml-htp-v85.so  
　30 930728 522374 8 assets/ditlibs/libggml-htp-v79.so  
　31 926664 519324 8 assets/ditlibs/libggml-htp-v81.so  
　32 910152 514629 8 assets/ditlibs/libggml-htp-v75.so  
　33 795904 499672 8 assets/mlkit-google-ocr-models/gocr/gocr\_models/line\_recognition\_legacy\_mobile/Kore\_ctc/optical/lstm\_model.fb  
　34 878760 491622 8 assets/ditlibs/libggml-htp-v69.so  
　35 850088 467843 8 assets/ditlibs/libggml-htp-v73.so  
　36 394856 394856 0 assets/image\_processing/runtime/libomp.so.gzip  
　37 355439 355439 0 assets/unpack/program/oovbaapi.rdb  
　38 816716 352753 8 assets/unpack/profile/user/fonts/Carlito-BoldItalic.ttf  
　39 348008 348008 0 assets/share/registry/writer.xcd  
　40 340760 340760 0 assets/mlkit-google-ocr-models/taser/detector/rpn\_text\_detector\_mobile\_space\_to\_depth\_quantized\_mbv2\_v1.tflite  
　41 319831 319831 0 assets/bg/羊皮纸2.jpg  
　42 315520 315520 0 assets/mlkit-google-ocr-models/gocr/gocr\_models/line\_recognition\_legacy\_mobile/tflite\_langid.tflite  
　43 623416 307219 8 assets/unpack/profile/user/fonts/Carlito-Italic.ttf  
　44 690516 306986 8 assets/unpack/profile/user/fonts/Carlito-Bold.ttf  
　45 635996 293389 8 assets/unpack/profile/user/fonts/Carlito-Regular.ttf  
　46 282114 271793 8 assets/packages/office\_suite.toolpkg  
　47 1116796 268664 8 assets/js/terser.bundle.min.js  
　48 265568 265568 0 assets/emoji/angry/angry\_4.gif  
　49 265547 265547 0 assets/image\_processing/runtime/libMNN\_Express.so.gzip  
　50 253001 253001 0 assets/emoji/confused/confused\_6.jpg

## C · res Top 50

1 2203372 1203938 8 res/font/jetbrains\_mono\_nerd\_font\_regular.ttf  
　2 388804 230863 8 res/font/balsamiqsans\_regular.ttf  
　3 353184 208269 8 res/font/balsamiqsans\_bold.ttf  
　4 420428 201657 8 res/font/nightmare\_inter\_bold.ttf  
　5 419744 201310 8 res/font/nightmare\_inter\_semibold.ttf  
　6 417300 200452 8 res/font/nightmare\_inter\_medium.ttf  
　7 411640 196951 8 res/font/nightmare\_inter\_regular.ttf  
　8 150448 150448 0 res/drawable-nodpi-v4/wta\_about\_avatar.png  
　9 81688 81688 0 res/drawable-nodpi-v4/ic\_kiyori\_app\_icon.png  
　10 129768 69286 8 res/font/roboto\_medium\_font.ttf  
　11 128676 69087 8 res/font/roboto\_bold\_font.ttf  
　12 129584 68784 8 res/font/roboto\_regular.ttf  
　13 128256 68564 8 res/font/roboto\_light.ttf  
　14 129724 67364 8 res/font/roboto\_thin.ttf  
　15 246240 37835 8 res/raw/aboutlibraries.json  
　16 55376 33256 8 res/font/gilroy\_bold.otf  
　17 33071 33071 0 res/mipmap-xxxhdpi-v4/wta\_ic\_launcher\_round.png  
　18 54972 32989 8 res/font/gilroy\_medium.otf  
　19 55212 32823 8 res/font/gilroy\_semi\_bold.otf  
　20 53840 31395 8 res/font/gilroy\_regular.otf  
　21 29319 29319 0 res/mipmap-xxxhdpi-v4/wta\_ic\_launcher.png  
　22 21901 21901 0 res/drawable-nodpi-v4/ic\_kiyori\_launcher\_foreground.png  
　23 19605 19605 0 res/mipmap-xxhdpi-v4/wta\_ic\_launcher\_round.png  
　24 17516 17516 0 res/drawable/ic\_launcher3.xml  
　25 17121 17121 0 res/mipmap-xxhdpi-v4/wta\_ic\_launcher.png  
　26 14151 14151 0 res/drawable/image\_cover\_default.png  
　27 13793 13793 0 res/drawable/image\_rss\_article.jpg  
　28 13049 13049 0 res/drawable/wta\_ic\_launcher\_foreground.png  
　29 35156 12112 8 res/raw/license\_gplv3.txt  
　30 35147 12112 8 res/raw/license\_libiconv.txt  
　31 10872 10872 0 res/xml/data\_extraction\_rules.xml  
　32 9860 9860 0 res/mipmap-xhdpi-v4/wta\_ic\_launcher\_round.png  
　33 26440 9353 8 res/raw/license\_fribidi.txt  
　34 26432 9349 8 res/raw/license\_soxr.txt  
　35 26428 9345 8 res/raw/license\_twolame.txt  
　36 26518 9329 8 res/raw/license\_libsndfile.txt  
　37 25767 9153 8 res/raw/license\_shine.txt  
　38 9140 9140 0 res/drawable-nodpi-v4/ic\_kiyori\_search\_engine\_duckduckgo.png  
　39 25284 9022 8 res/raw/license\_lame.txt  
　40 8728 8728 0 res/drawable/ic\_launcher2.xml  
　41 8595 8595 0 res/drawable/image\_rss.jpg  
　42 8344 8344 0 res/mipmap-xhdpi-v4/wta\_ic\_launcher.png  
　43 8073 8073 0 res/drawable-nodpi-v4/ic\_kiyori\_search\_engine\_sogou.png  
　44 7778 7778 0 res/mipmap-xxxhdpi-v4/ic\_launcher\_round.webp  
　45 7656 7656 0 res/drawable/image\_legado.png  
　46 7244 7244 0 res/xml/pref\_config\_other.xml  
　47 7200 7200 0 res/xml/pref\_config\_read.xml  
　48 7192 7192 0 res/xml/pref\_config\_theme.xml  
　49 6933 6933 0 res/drawable/image\_loading\_error.png  
　50 6877 6877 0 res/drawable-nodpi-v4/ic\_kiyori\_search\_engine\_yandex.png

## C · dex Top 50

1 46063112 12200617 8 classes34.dex  
　2 18122772 6946874 8 classes4.dex  
　3 15274352 5854448 8 classes.dex  
　4 15284372 5844974 8 classes23.dex  
　5 14439268 5300870 8 classes31.dex  
　6 13604552 5203556 8 classes32.dex  
　7 13308656 5084599 8 classes40.dex  
　8 12113616 4908708 8 classes35.dex  
　9 11665696 4902595 8 classes36.dex  
　10 11796172 4611556 8 classes37.dex  
　11 10517828 4487128 8 classes41.dex  
　12 10563300 4222000 8 classes43.dex  
　13 9768896 4031784 8 classes38.dex  
　14 9984560 3921137 8 classes29.dex  
　15 10036184 3880372 8 classes8.dex  
　16 9961388 3877275 8 classes27.dex  
　17 9024812 3798676 8 classes42.dex  
　18 10354548 3787553 8 classes30.dex  
　19 9439164 3744732 8 classes15.dex  
　20 9797188 3688490 8 classes46.dex  
　21 9820856 3679614 8 classes22.dex  
　22 12978728 3625779 8 classes47.dex  
　23 9094912 3410733 8 classes21.dex  
　24 8916392 3392901 8 classes24.dex  
　25 8820248 3389751 8 classes6.dex  
　26 8530948 3305701 8 classes14.dex  
　27 8213876 3083815 8 classes19.dex  
　28 7645588 3020135 8 classes20.dex  
　29 8688764 2901763 8 classes39.dex  
　30 6563424 2630677 8 classes26.dex  
　31 6476196 2559552 8 classes25.dex  
　32 6008572 2341990 8 classes12.dex  
　33 5476876 2126999 8 classes5.dex  
　34 5152600 2086296 8 classes7.dex  
　35 6900220 1858210 8 classes49.dex  
　36 4592788 1829382 8 classes2.dex  
　37 4666816 1768700 8 classes3.dex  
　38 5093364 1686944 8 classes13.dex  
　39 4555076 1672249 8 classes16.dex  
　40 5321924 1610792 8 classes45.dex  
　41 3638804 1526524 8 classes18.dex  
　42 3898596 1522777 8 classes9.dex  
　43 3528972 1392472 8 classes28.dex  
　44 5131784 1386123 8 classes44.dex  
　45 2195124 868471 8 classes11.dex  
　46 3175072 717837 8 classes48.dex  
　47 1560180 639423 8 classes10.dex  
　48 1807024 478866 8 classes17.dex  
　49 122576 58385 8 classes50.dex  
　50 119604 30799 8 classes33.dex

## C · META-INF Top 50

1 11358 3949 8 META-INF/LICENSE-1DS  
　2 10175 3563 8 META-INF/org/jetbrains/androidx/lifecycle/lifecycle-common/LICENSE.txt  
　3 3191 1515 8 META-INF/legado-md3/README.md  
　4 1102 1102 0 META-INF/jsoup/LICENSE  
　5 1102 1102 0 META-INF/legado-md3/LICENSE  
　6 1171 689 8 META-INF/LICENSE.md  
　7 2978 546 8 META-INF/services/org.apache.poi.sl.draw.ImageRenderer  
　8 2968 545 8 META-INF/services/org.apache.poi.extractor.ExtractorProvider  
　9 1732 527 8 META-INF/services/java.nio.file.spi.FileSystemProvider  
　10 1973 521 8 META-INF/services/org.apache.poi.sl.usermodel.SlideShowProvider  
　11 1971 520 8 META-INF/services/org.apache.poi.ss.usermodel.WorkbookProvider  
　12 1074 512 8 META-INF/NOTICE.md  
　13 895 509 8 META-INF/spring.handlers  
　14 892 497 8 META-INF/spring.schemas  
　15 980 493 8 META-INF/services/org.apache.poi.sl.usermodel.MetroShapeProvider  
　16 855 486 8 META-INF/services/org.apache.sshd.server.subsystem.SubsystemFactory  
　17 667 314 8 META-INF/nanohttpd/default-mimetypes.properties  
　18 256 197 8 META-INF/services/org.apache.commons.logging.LogFactory  
　19 466 157 8 META-INF/native-image/io.ktor/ktor-network/reflect-config.json  
　20 141 135 8 META-INF/com/mikepenz/aboutlibraries-core/verification.properties  
　21 143 112 8 META-INF/native-image/org.apache.logging.log4j/log4j-api/resource-config.json  
　22 235 99 8 META-INF/services/kotlin.reflect.jvm.internal.impl.resolve.ExternalOverridabilityCondition  
　23 135 89 8 META-INF/services/org.apache.logging.log4j.util.PropertySource  
　24 90 72 8 META-INF/services/kotlin.reflect.jvm.internal.impl.builtins.BuiltInsLoader  
　25 70 66 8 META-INF/services/coil3.util.FetcherServiceLoaderTarget  
　26 74 63 8 META-INF/nanohttpd/mimetypes.properties  
　27 98 63 8 META-INF/services/coil3.util.DecoderServiceLoaderTarget  
　28 67 61 8 META-INF/androidx.arch.core\_core-runtime.version  
　29 70 60 8 META-INF/services/kotlin.reflect.jvm.internal.impl.km.internal.extensions.MetadataExtensions  
　30 112 57 8 META-INF/services/java.security.Provider  
　31 56 51 8 META-INF/com/android/build/gradle/app-metadata.properties  
　32 54 50 8 META-INF/services/kotlinx.coroutines.CoroutineExceptionHandler  
　33 52 49 8 META-INF/services/kotlinx.coroutines.internal.MainDispatcherFactory  
　34 47 49 8 META-INF/services/org.mozilla.javascript.RegExpLoader  
　35 40 37 8 META-INF/services/io.ktor.server.config.ConfigLoader  
　36 38 36 8 META-INF/services/org.slf4j.spi.SLF4JServiceProvider  
　37 14 16 8 META-INF/androidx.compose.animation\_animation-core.version  
　38 14 16 8 META-INF/androidx.compose.animation\_animation.version  
　39 14 16 8 META-INF/androidx.compose.foundation\_foundation-layout.version  
　40 14 16 8 META-INF/androidx.compose.foundation\_foundation.version  
　41 14 16 8 META-INF/androidx.compose.material\_material-ripple.version  
　42 14 16 8 META-INF/androidx.compose.material\_material.version  
　43 14 16 8 META-INF/androidx.compose.runtime\_runtime-annotation.version  
　44 14 16 8 META-INF/androidx.compose.runtime\_runtime-retain.version  
　45 14 16 8 META-INF/androidx.compose.runtime\_runtime-saveable.version  
　46 14 16 8 META-INF/androidx.compose.runtime\_runtime.version  
　47 14 16 8 META-INF/androidx.compose.ui\_ui-geometry.version  
　48 14 16 8 META-INF/androidx.compose.ui\_ui-graphics.version  
　49 14 16 8 META-INF/androidx.compose.ui\_ui-test-manifest.version  
　50 14 16 8 META-INF/androidx.compose.ui\_ui-text.version

## C · other Top 50

1 6984708 6984708 0 resources.arsc  
　2 5071839 1905480 8 dict.txt  
　3 538970 538970 0 org/apache/poi/sl/draw/geom/presetShapeDefinitions.xml  
　4 519379 519379 0 org/apache/poi/xssf/usermodel/presetTableStyles.xml  
　5 1034690 421778 8 tc/s2t.txt  
　6 665440 258058 8 prob\_emit.txt  
　7 131460 131460 0 AndroidManifest.xml  
　8 358132 97731 8 org/apache/poi/schemas/ooxml/system/ooxml/index.xsb  
　9 133033 67649 8 tc/t2s.txt  
　10 80069 26474 8 io/github/yinvoker/foxlet/models.tsv  
　11 24151 18112 8 org/apache/poi/xslf/usermodel/empty.pptx  
　12 146498 11924 8 font\_metrics.properties  
　13 24470 10865 8 io/legado/embedded/commonmark/internal/util/entities.properties  
　14 24470 10865 8 org/commonmark/internal/util/entities.txt  
　15 308661 10820 8 org/apache/sshd/moduli  
　16 31101 9849 8 r\_values.ini  
　17 19717 9485 8 tc/t2twp.txt  
　18 48113 8353 8 dtd/openebook.org/dtds/oeb-1.2/oeb12.ent  
　19 32260 8108 8 dtd/www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd  
　20 57183 8071 8 org/bouncycastle/pkix/CertPathReviewerMessages\_de.properties  
　21 57183 8071 8 org/bouncycastle/x509/CertPathReviewerMessages\_de.properties  
　22 26965 7992 8 org/mozilla/javascript/resources/Messages.properties  
　23 7627 7627 0 org/apache/poi/xslf/usermodel/notesMaster.xml  
　24 22287 7540 8 org/mozilla/javascript/resources/Messages\_zh\_CN.properties  
　25 50898 7363 8 org/bouncycastle/pkix/CertPathReviewerMessages.properties  
　26 50898 7363 8 org/bouncycastle/x509/CertPathReviewerMessages.properties  
　27 26038 7114 8 org/mozilla/javascript/resources/Messages\_fr.properties  
　28 25671 6730 8 dtd/www.w3.org/TR/xhtml1/DTD/xhtml1-strict.dtd  
　29 26560 6526 8 org/apache/xmlbeans/message.properties  
　30 31531 5578 8 kotlin/kotlin.kotlin\_builtins  
　31 9736 5060 8 tc/t2tw.txt  
　32 32286 4870 8 r\_styles.ini  
　33 13376 4694 8 org/apache/poi/hdgf/chunks\_parse\_cmds.tbl  
　34 15204 4472 8 org/apache/xmlbeans/metadata/system/sXMLSCHEMA/index.xsb  
　35 7785 4190 8 org/apache/poi/schemas/ooxml/system/ooxml/stborderd7ectype.xsb  
　36 13396 3935 8 org/apache/poi/schemas/ooxml/system/ooxml/ctsettingsd6a5type.xsb  
　37 13060 3900 8 org/apache/commons/codec/language/bm/gen\_rules\_any.txt  
　38 8294 3868 8 org/apache/poi/schemas/ooxml/system/ooxml/stshapetype069ctype.xsb  
　39 10796 3812 8 org/apache/poi/ss/formula/function/functionMetadataCetab.txt  
　40 6968 3529 8 org/apache/poi/schemas/ooxml/system/ooxml/stpresetcolorval55e8type.xsb  
　41 14536 3507 8 dtd/www.w3.org/TR/xhtml-modularization/DTD/xhtml-symbol.ent  
　42 14536 3507 8 dtd/www.w3.org/TR/xhtml1/DTD/xhtml-symbol.ent  
　43 13848 3490 8 dtd/www.w3.org/TR/xhtml-modularization/DTD/xhtml-symbol.ent.1  
　44 10988 3334 8 dtd/www.daisy.org/z3986/2005/ncx-2005-1.dtd  
　45 10888 3241 8 org/apache/ftpserver/message/FtpStatus.properties  
　46 10240 3070 8 org/apache/poi/hslf/data/empty.ppt  
　47 7917 3008 8 org/apache/poi/ss/formula/function/functionMetadata.txt  
　48 9452 2832 8 org/apache/commons/codec/language/bm/ash\_rules\_any.txt  
　49 11677 2819 8 dtd/www.w3.org/TR/xhtml-modularization/DTD/xhtml-qname-1.mod  
　50 7232 2707 8 org/apache/poi/ss/formula/function/functionMetadata-asGenerated.txt

## C1 · 全部 ZIP 空洞与归因限制

将中央目录引用的条目按 header\_offset 排序。用本地头 name/extra 实长、压缩长度与描述符算结束点，至下一头之间的差额为间隙。23 段全部从 PK 03 04 开始，可顺序解析为共 436 个文件名长度为零、未列入中央目录的本地记录，并恰好走到区间终点，符合增量写包留白特征。未取得构建日志，不断言唯一来源。不可直接删字节或修改已签包。  
　偏移 B \| 长度 B \| 下一成员  
　556851485 \| 13507651 \| resources.arsc  
　468480891 \| 4482079 \| assets/templates/android/README.md  
　73604326 \| 1706028 \| classes33.dex  
　114199390 \| 1642042 \| classes40.dex  
　16373732 \| 1492070 \| classes28.dex  
　56072794 \| 1419716 \| classes27.dex  
　19258317 \| 802592 \| classes17.dex  
　158615267 \| 752864 \| lib/arm64-v8a/libFbxWrapper.so  
　24284593 \| 661352 \| classes2.dex  
　61369828 \| 629939 \| classes3.dex  
　11231207 \| 141255 \| res/drawable/ic\_kiyori\_nav\_apps\_selected\_fill.xml  
　552601836 \| 126544 \| org/apache/poi/schemas/ooxml/system/ooxml/additionalcharacteristicsea21doctype.xsb  
　549688184 \| 38194 \| META-INF/com.google.android.material\_material.version  
　549630876 \| 37860 \| DebugProbesKt.bin  
　148407834 \| 32794 \| classes50.dex  
　555879951 \| 17985 \| org/apache/xmlbeans/metadata/system/sXMLCONFIG/anon0798type.xsb  
　11378608 \| 2393 \| classes14.dex  
　29859227 \| 2388 \| classes16.dex  
　537883592 \| 1360 \| res/drawable/ic\_kiyori\_tool\_toolbox.xml  
　537868944 \| 1300 \| res/drawable/ic\_kiyori\_nav\_folder.xml  
　537871100 \| 756 \| res/drawable/ic\_kiyori\_nav\_globe.xml  
　537874740 \| 716 \| res/drawable/ic\_kiyori\_notification.xml  
　537873228 \| 684 \| res/drawable/ic\_kiyori\_nav\_home.xml

## C2 · DEX 与依赖交叉核对

对 50 个 DEX 的 class\_defs 逐条从 type\_ids 和 string\_ids 取描述符。总计 246414 个，跨 DEX 重复定义 0。以下为前缀计数，包括生成类，前缀有包含关系，不能相加作为可删类。  
　androidx/compose/material/icons/filled/ 2132  
　androidx/compose/material/icons/outlined/ 2132  
　io/legado/app/data/entities/ 180  
　okio/ 128  
　cn/hutool/ 1347  
　rikka/shizuku/ 34  
　com/kiyori/ 57019  
　com/ai/assistance/operit/ 6347  
　com/webtoapp/ 14452  
　io/legado/ 29155  
　com/abrah/nightmare/ 4972  
　androidx/ 40813  
　okhttp3/ 461  
　retrofit2/ 0  
　org/apache/poi/ 6758  
　com/google/gson/ 232  
　kotlinx/coroutines/ 933  
　com/squareup/ 0  
　org/mozilla/ 3662  
　com/bumptech/glide/ 674  
　coil/ 386  
　coil3/ 560  
　io/ktor/ 3535  
　org/apache/xmlbeans/ 1939  
　apps/android/build.gradle.kts:1575-1578、libraries/webtoapp/build.gradle.kts:111-112 使用 Coil，libraries/reader/app/build.gradle.kts:244-249、270、301-305 和 libraries/reader/gradle/libs.versions.toml:16、41、164-167、224-227 有 Glide、Coil3、Markwon 与 Telephoto 等消费者。重复声明不等于重复入包。此处未运行 dependencyInsight。外层 prof/profm 后缀计数 0/0，不能据此推断 Release 或系统已编译情况。  
　单 DEX class\_defs  
　classes.dex 8913  
　classes10.dex 870  
　classes11.dex 1025  
　classes12.dex 2982  
　classes13.dex 3153  
　classes14.dex 4189  
　classes15.dex 4688  
　classes16.dex 2979  
　classes17.dex 827  
　classes18.dex 1222  
　classes19.dex 3635  
　classes2.dex 2417  
　classes20.dex 3361  
　classes21.dex 4764  
　classes22.dex 4847  
　classes23.dex 7395  
　classes24.dex 3961  
　classes25.dex 2700  
　classes26.dex 2773  
　classes27.dex 4040  
　classes28.dex 1546  
　classes29.dex 4416  
　classes3.dex 2789  
　classes30.dex 5262  
　classes31.dex 6137  
　classes32.dex 5907  
　classes33.dex 761  
　classes34.dex 17953  
　classes35.dex 6862  
　classes36.dex 7897  
　classes37.dex 10666  
　classes38.dex 7328  
　classes39.dex 6963  
　classes4.dex 9850  
　classes40.dex 8796  
　classes41.dex 7922  
　classes42.dex 7552  
　classes43.dex 9872  
　classes44.dex 4959  
　classes45.dex 2275  
　classes46.dex 6255  
　classes47.dex 7751  
　classes48.dex 2257  
　classes49.dex 7881  
　classes5.dex 2954  
　classes50.dex 124  
　classes6.dex 4606  
　classes7.dex 2518  
　classes8.dex 3557  
　classes9.dex 2057  
　依赖归因先从 apps/android/build.gradle.kts:1495-1496、1629 的直接模块进入。对 debugRuntimeClasspath、nightlyRuntimeClasspath 分别用 :app:dependencyInsight 追踪 coil、glide、poi、xmlbeans、material-icons-extended 的请求与最终选择，匹配 DEX、资源和 consumer 规则后才可估算。旧批次 20261218-full/APK-04 讨论五组图标字形且已暂缓。C04 覆盖当前构建开关和跨模块保留规则，沿用旧项的同源 Nightly 复评门槛，未沿用旧包数字。  
　具体依赖差异。gradle/libs.versions.toml:41、184-187 指向 Coil 2.7.0，工坊显式请求 2.5.0，二者同属 Coil 2，禁止按请求版本数计算包内份数。阅读另有 Coil 3 与 Glide。apps/android/build.gradle.kts:1637、1725-1732 接入扩展图标、处理过的本地 POI JAR、完整 OOXML schema 与 XMLBeans。完整 schema 有 D8 兼容约束，依赖图还需对照本地文件输入，不能由类数倒推可裁字节。

## C3 · lib/ 全量 ELF 与打包

解压 ELF64 little-endian 后逐程序头取 PT\_LOAD，核 min\(p\_align\) ≥ 16384 与每段 \(p\_vaddr − p\_offset\) mod 16384 = 0。90 个 e\_machine=183，89 个最小 16384、1 个 65536。均 DEFLATE，extractNativeLibs=true，不能把压缩载荷的 ZIP offset 当 mmap 对齐结论。切换存储方式须再查 ZIP 16 KB。按节名未见 .symtab、.strtab、.debug\*、.zdebug\* 或 .gnu\_debugdata。libkiyori\_mihomo.so 有 17892264 B 的 .gopclntab，不能按调试垃圾剥掉。apps/android/build.gradle.kts:518、637-654 的 keepDebugSymbols 覆盖固定输入和 PIE，保留规则不代表实包含 DWARF。  
　路径 \| LOAD 数 \| 最小对齐 B \| 不同余数  
　lib/arm64-v8a/libFbxWrapper.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libLlamaWrapper.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libMNN.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libMNNWrapper.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libMmdWrapper.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libandroidx.graphics.path.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libarchive-jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libavcodec.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libavdevice.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libavfilter.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libavformat.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libavutil.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libbash.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libbrowser\_kernel.so \| 2 \| 16384 \| 0  
　lib/arm64-v8a/libbusybox.so \| 2 \| 65536 \| 0  
　lib/arm64-v8a/libc\+\+\_shared.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libdatastore\_shared\_counter.so \| 4 \| 16384 \| 0  
　lib/arm64-v8a/libdragonbones\_native.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libffmpegkit.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libffmpegkit\_abidetect.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libfilament-jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libfilament-utils-jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libfoxlet.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libfreebl3.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libggml-base.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libggml-cpu.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libggml.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libgltfio-jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libgo\_exec\_loader.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libimage\_processing\_util\_jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_fileops.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_mihomo.so \| 4 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_mihomo\_launcher.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_mnnsr.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_office\_bridge.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_realcugan.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_realsr.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_runtime\_jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_search\_jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_shmem.so \| 4 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_talloc.so \| 4 \| 16384 \| 0  
　lib/arm64-v8a/libkiyori\_vfi.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libllama-common.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libllama.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/liblo-native-code.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libmlkit\_google\_ocr\_pipeline.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libmpcodec.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libmpdevice.so \| 2 \| 16384 \| 0  
　lib/arm64-v8a/libmpfilter.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libmpformat.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libmpresample.so \| 2 \| 16384 \| 0  
　lib/arm64-v8a/libmpscale.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libmputil.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libmpv.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libmusl-linker.so \| 4 \| 16384 \| 0  
　lib/arm64-v8a/libnightmare\_diffusion\_core.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libnmjs.so \| 4 \| 16384 \| 0  
　lib/arm64-v8a/libnmqnn.so \| 4 \| 16384 \| 0  
　lib/arm64-v8a/libnode\_bridge.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libnode\_launcher.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libnspr4.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libnss3.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libnssckbi.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libnssdbm3.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libnssutil3.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libobjectbox-jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libomp.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libonnxruntime.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libonnxruntime4j\_jni.so \| 2 \| 16384 \| 0  
　lib/arm64-v8a/liboperit\_loader.so \| 2 \| 16384 \| 0  
　lib/arm64-v8a/liboperit\_proot.so \| 4 \| 16384 \| 0  
　lib/arm64-v8a/libperf\_engine.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libplayer.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libplc4.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libplds4.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libpty.so \| 2 \| 16384 \| 0  
　lib/arm64-v8a/libquickjsjni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libsherpa-mnn-jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libsherpa-ncnn-jni.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libsmime3.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libsoftokn3.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libsqlite3.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libssl3.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libstatic\_exec.so \| 2 \| 16384 \| 0  
　lib/arm64-v8a/libstreamnative.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libsurface\_util\_jni.so \| 2 \| 16384 \| 0  
　lib/arm64-v8a/libswresample.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libswscale.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libsys\_optimizer.so \| 3 \| 16384 \| 0  
　lib/arm64-v8a/libtoolpkgwasm.so \| 3 \| 16384 \| 0

## C4 · 独立运行时和嵌套 APK

额外 ELF 中 assets/operit\_shell\_exec 为 AArch64，3 个 LOAD 最小 16384 且同余，assets/ditlibs/libggml-htp-v\{69,73,75,79,81,85\}.so 为 ELF32 e\_machine 164，不计为 Android CPU ABI 残留。assets/templates/shared/android-tools/aapt2-arm64-v8a 单列发现。以下 gzip 解开后与外层 lib/ 均无同摘要。列为路径、解压 B、机器、LOAD 数、最小 p\_align、不同余数、选定节字节。  
　assets/image\_processing/runtime/libMNN.so.gzip 2799120 \[183, 3, 16384, 0, \{\}\]  
　assets/image\_processing/runtime/libMNNOpenCV.so.gzip 259760 \[183, 3, 16384, 0, \{\}\]  
　assets/image\_processing/runtime/libMNN\_CL.so.gzip 2153200 \[183, 3, 16384, 0, \{\}\]  
　assets/image\_processing/runtime/libMNN\_Express.so.gzip 735968 \[183, 3, 16384, 0, \{\}\]  
　assets/image\_processing/runtime/libMNN\_Vulkan.so.gzip 736704 \[183, 3, 16384, 0, \{\}\]  
　assets/image\_processing/runtime/libc\+\+\_shared.so.gzip 9290184 \[183, 3, 16384, 0, \{'.debug\_abbrev': 103105, '.debug\_info': 2698906, '.debug\_ranges': 637488, '.debug\_str': 1031803, '.debug\_line': 691733, '.debug\_loc': 2279999, '.symtab': 223392, '.strtab': 248801\}\]  
　assets/image\_processing/runtime/libdiffusion.so.gzip 118712 \[183, 3, 16384, 0, \{\}\]  
　assets/image\_processing/runtime/libmnncore.so.gzip 58904 \[183, 2, 16384, 0, \{\}\]  
　assets/image\_processing/runtime/libncnn.so.gzip 9968704 \[183, 3, 16384, 0, \{\}\]  
　assets/image\_processing/runtime/libomp.so.gzip 1234864 \[183, 3, 16384, 0, \{'.symtab': 142560, '.strtab': 118207\}\]  
　直接嵌入的三个 APK 按自身 ZIP 解剖，独立分发和导出 ABI 保留。64 位条目校核 LOAD，32 位仅标机器号。下列内部字节不再加回外包。  
　内部路径 原始 B 内包载荷 B e\_machine LOAD数 最小对齐 不同余数  
　assets/desktop.apk  
　lib/arm64-v8a/libandroidx.graphics.path.so 10096 10096 183 3 16384 0  
　lib/armeabi-v7a/libandroidx.graphics.path.so 7252 7252 ELF32 40  
　lib/x86/libandroidx.graphics.path.so 9284 9284 ELF32 3  
　lib/x86\_64/libandroidx.graphics.path.so 10760 10760 62 3 16384 0  
　assets/shizuku.apk  
　lib/arm64-v8a/libadb.so 90792 44000 183 3 16384 0  
　lib/arm64-v8a/librish.so 21512 8654 183 3 16384 0  
　lib/arm64-v8a/libshizuku.so 16680 6759 183 3 16384 0  
　lib/armeabi-v7a/libadb.so 62624 37008 ELF32 40  
　lib/armeabi-v7a/librish.so 12980 6535 ELF32 40  
　lib/armeabi-v7a/libshizuku.so 11716 5924 ELF32 40  
　lib/x86/libadb.so 109948 48088 ELF32 3  
　lib/x86/librish.so 16328 7298 ELF32 3  
　lib/x86/libshizuku.so 13876 6622 ELF32 3  
　lib/x86\_64/libadb.so 138088 54053 62 3 16384 0  
　lib/x86\_64/librish.so 18840 7627 62 3 16384 0  
　lib/x86\_64/libshizuku.so 16384 6925 62 3 16384 0  
　assets/template/webview\_shell.apk  
　lib/arm64-v8a/libandroidx.graphics.path.so 10096 4386 183 3 16384 0  
　lib/arm64-v8a/libbrowser\_kernel.so 15544 5995 183 2 16384 0  
　lib/arm64-v8a/libgo\_exec\_loader.so 6856 2696 183 3 16384 0  
　lib/arm64-v8a/libnode\_bridge.so 11392 4834 183 3 16384 0  
　lib/arm64-v8a/libnode\_launcher.so 5776 2221 183 3 16384 0  
　lib/arm64-v8a/libperf\_engine.so 16576 6563 183 3 16384 0  
　lib/arm64-v8a/libsys\_optimizer.so 12568 5698 183 3 16384 0  
　lib/armeabi-v7a/libandroidx.graphics.path.so 7252 4064 ELF32 40  
　lib/armeabi-v7a/libbrowser\_kernel.so 13748 5539 ELF32 40  
　lib/armeabi-v7a/libgo\_exec\_loader.so 5012 2446 ELF32 40  
　lib/armeabi-v7a/libnode\_bridge.so 8380 4336 ELF32 40  
　lib/armeabi-v7a/libnode\_launcher.so 4216 2011 ELF32 40  
　lib/armeabi-v7a/libperf\_engine.so 11948 5842 ELF32 40  
　lib/armeabi-v7a/libsys\_optimizer.so 9008 4867 ELF32 40  
　lib/x86/libandroidx.graphics.path.so 9284 4782 ELF32 3  
　lib/x86/libbrowser\_kernel.so 14272 5764 ELF32 3  
　lib/x86/libgo\_exec\_loader.so 5280 2520 ELF32 3  
　lib/x86/libnode\_bridge.so 9496 4564 ELF32 3  
　lib/x86/libnode\_launcher.so 4324 2029 ELF32 3  
　lib/x86/libperf\_engine.so 13628 6386 ELF32 3  
　lib/x86/libsys\_optimizer.so 11184 5466 ELF32 3  
　lib/x86\_64/libandroidx.graphics.path.so 10760 4614 62 3 16384 0  
　lib/x86\_64/libbrowser\_kernel.so 15384 5838 62 2 16384 0  
　lib/x86\_64/libgo\_exec\_loader.so 6792 2733 62 3 16384 0  
　lib/x86\_64/libnode\_bridge.so 11376 4870 62 3 16384 0  
　lib/x86\_64/libnode\_launcher.so 5672 2153 62 3 16384 0  
　lib/x86\_64/libperf\_engine.so 16424 6479 62 3 16384 0  
　lib/x86\_64/libsys\_optimizer.so 12888 5821 62 3 16384 0  
　模板工具的两份校验入口为 apps/android/src/main/assets/templates/android/setup\_android\_env.sh:540-551 和 apps/android/src/main/assets/templates/flutter/android/setup\_android\_env.sh:1216-1227。后者属于导出模板。

## C5 · 字体、图片、语言与资源

扩展名视角为交叉切片，列依次为个数、原始 B、载荷 B、STORE 数。  
　ttf 98 32748280 17546414 0  
　otf 4 219400 130463 0  
　ttc 0 0 0 0  
　woff 23 377656 377225 0  
　woff2 0 0 0 0  
　png 296 1120153 1120153 296  
　jpg 49 1732462 1732462 49  
　jpeg 0 0 0 0  
　webp 35 425350 425350 35  
　assets/subfont.ttf 单项 8130755 B，保留离线字幕覆盖。Office 字库与 PDFBox 同内容仍需各自路径。apps/android/build.gradle.kts:624-629 禁语言拆分，apps/android/src/main/AndroidManifest.xml:114 → apps/android/src/main/res/xml/locales\_config.xml:2-10 共 7 个语言。未证实可删语种。对 apps/android/src/main/res/drawable\* 内 png/webp/jpg/xml 以文件主名去重共 40 名，用 rg 在 app main、compatibility 的 kt/java/xml 搜 R.drawable. 和 @drawable/ 字面引用，2 名未命中且实包存在。res/drawable-nodpi-v4/ic\_kiyori\_settings\_header\_top\_refresh.png 6598 B，ic\_kiyori\_settings\_header\_top\_search.png 6331 B。生成代码、库、动态查找均需再排查。两项最多 12929 B 载荷，保留至确认。  
　按压缩后排序，每类前 8 条，路径 原始 B 包内 B  
　assets/subfont.ttf 14700060 8130755  
　res/font/jetbrains\_mono\_nerd\_font\_regular.ttf 2203372 1203938  
　assets/material\_symbols/rounded.ttf 1030472 531273  
　assets/unpack/profile/user/fonts/Carlito-BoldItalic.ttf 816716 352753  
　assets/unpack/profile/user/fonts/Carlito-Italic.ttf 623416 307219  
　assets/unpack/profile/user/fonts/Carlito-Bold.ttf 690516 306986  
　assets/unpack/profile/user/fonts/Carlito-Regular.ttf 635996 293389  
　assets/unpack/profile/user/fonts/LiberationSans-Italic.ttf 415816 231605  
　res/font/gilroy\_bold.otf 55376 33256  
　res/font/gilroy\_medium.otf 54972 32989  
　res/font/gilroy\_semi\_bold.otf 55212 32823  
　res/font/gilroy\_regular.otf 53840 31395  
　assets/emoji/crying/crying\_6.png 199965 199965  
　assets/emoji/confused/confused\_5.png 166476 166476  
　res/drawable-nodpi-v4/wta\_about\_avatar.png 150448 150448  
　res/drawable-nodpi-v4/ic\_kiyori\_app\_icon.png 81688 81688  
　res/mipmap-xxxhdpi-v4/wta\_ic\_launcher\_round.png 33071 33071  
　res/mipmap-xxxhdpi-v4/wta\_ic\_launcher.png 29319 29319  
　assets/epub/logo.png 24175 24175  
　res/drawable-nodpi-v4/ic\_kiyori\_launcher\_foreground.png 21901 21901  
　assets/bg/羊皮纸2.jpg 319831 319831  
　assets/emoji/confused/confused\_6.jpg 253001 253001  
　assets/bg/羊皮纸1.jpg 202199 202199  
　assets/bg/羊皮纸3.jpg 123242 123242  
　assets/bg/羊皮纸4.jpg 110907 110907  
　assets/bg/护眼漫绿.jpg 92965 92965  
　assets/bg/边彩画布.jpg 76772 76772  
　assets/emoji/miss\_you/miss\_you\_4.jpg 67633 67633  
　assets/emoji/crying/crying\_4.webp 35822 35822  
　assets/emoji/confused/confused\_4.webp 32818 32818  
　assets/emoji/angry/angry\_5.webp 32044 32044  
　assets/emoji/surprised/surprised\_1.webp 29328 29328  
　assets/emoji/miss\_you/miss\_you\_2.webp 28986 28986  
　assets/emoji/sad/sad\_4.webp 28370 28370  
　assets/emoji/speechless/speechless\_4.webp 28254 28254  
　assets/emoji/happy/happy\_5.webp 25922 25922

## C6 · 压缩和构建规则实验

gradle/libs.versions.toml:5 AGP 9.5.1。根 settings.gradle.kts、build.gradle.kts、gradle.properties 未检出显式 R8 覆写或 fullMode=false。apps/android/build.gradle.kts:562-599 release 关闭代码及资源收缩，nightly 仅按 buildSrc/src/main/kotlin/com/kiyori/buildlogic/NightlyOptimization.kt:4-15 的 kiyori.nightly.r8=true 开代码收缩，均引用优化规则。未产生 R8 分析评分。apps/android/build.gradle.kts:1207-1209 全局 noCompress 含 xml、xcd、rdb。以下是原本 STORE、超过 10000 B 且位于 org、assets 或 res/raw 的筛选样本，排除常见图片和 zip 等，在内存用 zlib level 9 raw DEFLATE，按差额取前 16。不能由比值推导可改存储方式。保留要求随机访问或映射、校验固定、许可和离线直读的输入。  
　路径 当前 B 模拟 B  
　assets/share/filter/oox-drawingml-cs-presets 1696554 50134  
　assets/share/registry/main.xcd 1252771 137130  
　org/apache/poi/xssf/usermodel/presetTableStyles.xml 519379 11502  
　org/apache/poi/sl/draw/geom/presetShapeDefinitions.xml 538970 39939  
　assets/unpack/program/offapi.rdb 684009 222325  
　assets/share/registry/writer.xcd 348008 18857  
　assets/unpack/program/oovbaapi.rdb 355439 123921  
　assets/share/config/soffice.cfg/simpress/effects.xml 238550 17518  
　assets/program/services/services.rdb 238733 20005  
　assets/share/registry/impress.xcd 209107 18317  
　assets/office/licenses/LICENSE 233988 48826  
　assets/share/registry/calc.xcd 171727 12073  
　assets/mlkit-google-ocr-models/taser/detector/rpn\_text\_detector\_mobile\_space\_to\_depth\_quantized\_mbv2\_v1.tflite 340760 227052  
　assets/share/filter/vml-shape-types 126322 16262  
　assets/org/scilab/forge/jlatexmath/fonts/jlm\_fcmripg.xml 82444 3763  
　assets/org/scilab/forge/jlatexmath/fonts/jlm\_fcmbipg.xml 82061 3834

## C7 · 跨目录重复完整清单的 SHA-256 索引

各组所有路径在 C05 的 evidence 中。每行共用一组、原始长度、包内载荷长度与父目录，竖线分隔的每个文件名单独拼接父目录，点代表根目录。父目录取最后一个斜杠前缀，任一组至少两种父目录。仅外层 ZIP，含空文件。共 74 组、6288 条。  
　D01 b2d8bff9cd91f826cfc376cfb22a5467e47018db61e7cc449d3ed615535de293  
　D02 b82b4ed1edf351f626d6903a13899698c155728426eb1f83a5c47d0116c5c340  
　D03 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  
　D04 d72d0a9f8903b31d192813a15b2b539db9e5ea0fb7a5bc6005f9e56c8f373f8e  
　D05 f11f074f9ab3eeabcfcf5ca0beecf9471bab591e72c816d0d4acbef5782f7844  
　D06 63d8bdb0dcb4ceeb571327688e7a4355f17d68467bc0aeae83daf99f4a7b1737  
　D07 b03c8464c66f7359f303a0d3f00e7d5570159fb3b8fe3c712095e59ef75ff4a0  
　D08 6d70ca6ff044a1257e91bfc0082163d0b98328e6081c329549e18908ed0b6ce8  
　D09 cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30  
　D10 d557c2c32fc6258ec28981fa45dc847b76c9968beb90a2e26d13ef9c4ea45c30  
　D11 c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4  
　D12 3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986  
　D13 98a98aa2e5612dcfe224fa96cf47ca44801bddf2baaf4a29f4dd2667ecdbe03b  
　D14 ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356  
　D15 184d40005d7a936886e576973b6ad21c4cbc8c1e15948b85d852b1a9440b921c  
　D16 f27d945c2713a5e3211797570a298a50f657d711587eb176e70cdc9c9f2d42e4  
　D17 b22af6bf007de7b08a48759493455fbee1f48d907adab68d6b7e6f88c4743f82  
　D18 8a16f5ae3b669127df93b80e75bf552d035b91c935338550d69d1f9bf4d1da53  
　D19 6f3aa973e8270c4776d0ee9f579146f256cf763b18e30c1d32101fcd313e1a3c  
　D20 8a9824cb61ee9366a400f844c0bb7f3b1d6191b4170cd6d9f81dea3fd77f44da  
　D21 f162172aae51b943ad147cad025f3ed979acedf6de9747bb9e24da5f09e41fac  
　D22 b7606075a2cad255f747b8aeb1b40661ee1907636f5c49be888d9045f6dda197  
　D23 2e3721b182b537e2d30cd8e6799ddbdf00e4ef8c33ee55f332ad871518ef16b7  
　D24 5c448cd3181eabf4df811de085a81644f6ea375ce78f3348bbf20ecf8652dcaf  
　D25 923c9ceddc39662fac5fbc3e23bb8c111f721aeaa8299dfbeffaa77a0795efd4  
　D26 0e1bf304b1c04a50a451df70372b0f52c1a88a043fb42c7dc48c3ea51c1ab85a  
　D27 3ef1a7a2b619ee044241ff0b90ce02837eef3d3aa9ac1cf666b5118fd90ef641  
　D28 1cb81fbae2e82849e1ea42695e66dc6f58e5b8de10250c82f2d1e7099784e3f1  
　D29 43ba2beb0c1ed943de944bca9f6b8be12e0d6fbcba9fc9ba14595510eaadef27  
　D30 11187ae07febb517a22ba4fb90ea391ddcdd4e0c7cc789c6f001ce2f6ef1df28  
　D31 dce281ff8f384f86fea81f12e33c283d203029ef7986ea7c6d75c75024f01b34  
　D32 4ac1d9acbc235cb9736b59e4ad96b54fdc8a570e92a450a6423e4841796abb87  
　D33 07396e1ca38f324892a35cdc0bd21c24b5a73e16b4f030333edb776ceef1a6fb  
　D34 7f88e28c3abd76bd34ed0d8c7cc1466620905b6c877a8c16e312a4bf866fd351  
　D35 b42eabc6752265552523b8eae228a2cb9b4cfca10f4b779685996dfee0ee61cf  
　D36 378694706fb7256dd2248e2af854efd71ec7e8885f61da2e16a2bd32fcf3d0a9  
　D37 5e2da47c174dbbd0befb547346bdbeed36fa5daa74898ad261bd6720dce31302  
　D38 af1246cd9cf57d833f0eccc1fadbe7c7f88baddf3173bc103d373c2e3e82aed1  
　D39 4268976ada66f2a7c3b5fd84c29d1183fd6069c2fdf2ce5c424f815a2680f25c  
　D40 3e30ab164bc574241f2ac6c12172b6c75799afe5a03d4eb5cdb43c223f23de6e  
　D41 ef1b687f0e5bbc6cd32909f8ebf890fd72cb1b704ebdf366fb7a4e3f8b1fae08  
　D42 a8811f63ecd91f8ff5cc7347011b2cc74c9ff028b1b08bd6438dab03ae9bf8f8  
　D43 76d04c18ea243f426b7de1f3ad208e927008f961dc5945e5aad352d0dfde8ee8  
　D44 3fb4a6863fcd4300ac2d5dc00b530ac445191fbf22ca55068c580e64b65193a0  
　D45 d973e6005181176ce34693eca20d737fe938de596ae38ed1bbcac0e47f81d8ac  
　D46 6b0382b16279f26ff69014300541967a356a666eb0b91b422f6862f6b7dad17e  
　D47 1f256ecad192880510e84ad60474eab7589218784b9a50bc7ceee34c2b91f1d5  
　D48 8ceb4b9ee5adedde47b31e975c1d90c73ad27b6b165a1dcd80c7c545eb65b903  
　D49 172505a0ac865fe0a791c1d5f7d4d687633ed12b2922b70c7ca4c608dea653f6  
　D50 0294c367244218316d1306f1fedfe9f0677819eebac3e5e0f050301f9e3c109b  
　D51 7c31b4a259e254d6391984dc7ed6d68276783bdeab73d952a8925bc543d7a52d  
　D52 dd00996198640ed28fbc09cdcd7a3807cf8707f3eb255b659634da3ca6a6ff01  
　D53 1ed73f5341a69d3b41c7e02e126803f50cc8c3284adf4bbb737f0c93577aef07  
　D54 846219e6f72fe9a6c104ca8919cbee36a101e7d2ff8da9da67b689a5888f060d  
　D55 4e2c58b91de01130e6479e00cbbaaf6e77cd961dd2c8e303cf13cd077fa92632  
　D56 398340dad816fc9a6338cb151a8cf1e45b926f9bfb70628b24c4bd2523cc94d4  
　D57 91b490aef86574901137f0a252272e1f1add99c1ad709e0696ed68929b88d261  
　D58 58ae87fa0c5b5d1562d27fd648d2c061553fe20e3ed570bde588162d01ea7a27  
　D59 3009fad079f5772f30ecd767f98924367fbe0f81c30048d672d4fda2d5ca7d12  
　D60 f98fef5bc3bfe5b65692c40ad1cbae2bec4faf9f1b249c397626740db71b62d8  
　D61 5faf033745c8c882c43bb1b372d4e4a5890caec63d9892a2e756c954108b85dc  
　D62 b01a4541a8144c15bc617bab7eb267c99fa1476368fbbda5a12cdbf4e316a34c  
　D63 dd64c0308ab2971c456871b990b24a008bdc3ece09833e8dbe9675e33a496e74  
　D64 706a4c812f2a1e220e6785c27580020d58048e2ae4d30d1280f3c43344ce6b38  
　D65 5f10684aa80410d422416e062a4bc05fb068f33154a153c4e571257d64baecec  
　D66 7df1b30613f30e64ce47fbe89ece110d20830b6f0fa8320d82e30e46469b6332  
　D67 5c4046ca717bff82a55d3d4d3e5ee8635fbadfe64ac358aa396fd4664085ea60  
　D68 940fa98d3b37415e0e0e3f8714ae9955c39a43e2c43382c4c72d99ff4f51f17f  
　D69 7a35ea4d6bd956b8d240a6d9764528f8d5e67f339d73f729ed3949c050e02f62  
　D70 14d0e0abe5a0e2bd2ab4f4dcf3b9bdf9dd76a2fb737ae8f1f7aa7077cede44bb  
　D71 414670aa6c9112b9dd8bcddc67366b90c00d3e8f4cf67b1c4fb005f9bf59932e  
　D72 fea6cf4d3bd2aa7ffd421116551654e2a22e40a17e4cd087c8725138113bad69  
　D73 9b25b70413de5dfb638e40852933d930d0d847432a5ab978c5d22ec9bf2f71a4  
　D74 91080ffd9887e266ac2034a331c2a1e9906eb8b1af37c7c87104350c0c9121da

## 审查记录

### A01 · P1 · Application 阻塞等待首份配置和可能的迁移

阅读设置 · 风险 · 重大 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　首次或升级后从工具箱进入书架

**操作步骤**　1. 首次或升级后从工具箱进入书架  
　2. 沿定位中的调用链复核，并采集新装、迁移、大配置、服务首启各自的首读与首个可操作帧

**当前行为**　App.initialize 第一项调用 AppConfigStore.init，Main 用 runBlocking 等 dataStore.data.first，随后才装 pending overlay 和常驻收集。再次 init 有 core 防重。首读和持续收集的 IOException 均已有 emptyPreferences 分支。requireCore 在未发布时直接失败。App.kt L109–111 读取旧语言前先写迁移标记，不能提前发布临时空值。BaseComposeActivity.attachBaseContext 已用 ReaderLocale。清单有 10 个同进程服务和受权限保护的 ReaderProvider，insert 另有 runBlocking，不能把该方法直接算作 Application 的主线程负载。

**预期行为**　目标 UI 冷启减少一次 Main 等待，迁移一次、首值正确、失败可见，未完成前不得开放写入。

**影响**　大配置或迁移会推迟首个 Activity，后台唤醒同样经过此处。

**证据**　源码 · App.initialize 第一项调用 AppConfigStore.init，Main 用 runBlocking 等 dataStore.data.first，随后才装 pending overlay 和常驻收集。再次 init 有 core 防重。首读和持续收集的 IOException 均已有 emptyPreferences 分支。requireCore 在未发布时直接失败。App.kt L109–111 读取旧语言前先写迁移标记，不能提前发布临时空值。BaseComposeActivity.attachBaseContext 已用 ReaderLocale。清单有 10 个同进程服务和受权限保护的 ReaderProvider，insert 另有 runBlocking，不能把该方法直接算作 Application 的主线程负载。 · main · 68fc7760 · 静态检查 · AppConfigStore.kt L51–74

**位置**　libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:51-74 · cause  
　libraries/reader/app/src/main/java/io/legado/app/App.kt:101-145 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/App.kt:178-197 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/embedded/LegadoReaderRuntime.kt:15-26 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:234-309 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt:61-68 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:77-81 · related\_logic  
　libraries/reader/app/src/main/AndroidManifest.xml:114-134 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/base/BaseComposeActivity.kt:58-90 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt:84-115 · related\_logic

**修改建议**　先拆出单次异步读取与有序发布，逐个接通 Activity、服务及 Provider 的真实消费者。保持 Rhino、通道和配置就绪前置条件。先区分未就绪、真实空值和读取异常，验证异常下迁移标记及待写覆盖层不丢失。

**验收标准**　目标 UI 冷启减少一次 Main 等待，迁移一次、首值正确、失败可见，未完成前不得开放写入。

**未验证**　verification\_pending · 新装、迁移、大配置、服务首启各自的首读与首个可操作帧

### A02 · P1 · 加载页之后 ViewModel 构造仍执行退出诊断

图片生成 · 风险 · 重大 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　生成进程冷启，特别是上次异常退出

**操作步骤**　1. 生成进程冷启，特别是上次异常退出  
　2. 沿定位中的调用链复核，并采集正常、异常退出、长 trace 与旋转的 VM 构造时长和首个操作

**当前行为**　生成 MainActivity 166-178 在 ready 后调用 viewModel，生成 HarnessViewModel 9969 直接调用 pending。上游查 8 条，适配改为参数 0 再按进程筛。pending 查文件、读 SP、Binder 查历史，命中时可能 readText 并清理。

**预期行为**　主线程 pending 调用为零，异常证据只消费一次，旋转、重试、正常启动均不重放任务。

**影响**　正在准备结束与可操作之间仍有同步工作。直接并发 refreshModels 会提前清除崩溃线索。

**证据**　源码 · 生成 MainActivity 166-178 在 ready 后调用 viewModel，生成 HarnessViewModel 9969 直接调用 pending。上游查 8 条，适配改为参数 0 再按进程筛。pending 查文件、读 SP、Binder 查历史，命中时可能 readText 并清理。 · main · 68fc7760 · 静态检查 · CrashReport.kt L277–318

**位置**　libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CrashReport.kt:277-318 · cause  
　libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:9865-9869 · related\_logic  
　tools/nightmare\_mobile/ui\_adaptation.py:274-282 · related\_logic  
　tools/nightmare\_mobile/ui\_adaptation.py:112-137 · related\_logic  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt:16-36 · related\_logic

**修改建议**　在适配层把 pending 纳入已有 IO 准备并一次性交给 VM，保持先读取再清理，禁止保存 Activity 和跨进程退出记录。

**验收标准**　主线程 pending 调用为零，异常证据只消费一次，旋转、重试、正常启动均不重放任务。

**未验证**　verification\_pending · 正常、异常退出、长 trace 与旋转的 VM 构造时长和首个操作

### A03 · P1 · 工坊 Application 委托在 Activity 接收 Intent 前同步等语言首值

工坊语言 · 风险 · 重大 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　工坊进程首次由工具箱启动

**操作步骤**　1. 工坊进程首次由工具箱启动  
　2. 沿定位中的调用链复核，并采集语言切换、新旧偏好不一致、无快照与 Node 首启时序

**当前行为**　HostLanguage.applyBlocking 用 runBlocking\(IO\) 等 languageDataStore 首值。delegate 主线程先取，MainActivity 在 super 前和 LaunchedEffect 又按宿主语言 apply，并发起语言和引导写入。进程委托早于首个 Activity，不能在此假定已有 Intent。生成 WebToAppApplication.kt L101 的同步点也在预览分支之前。

**预期行为**　有快照的工坊首页同步 DataStore 等待为零，首次可见语言正确，无快照和预览路径原样。

**影响**　IO 调度仍会阻塞调用线程，直接启动、桌面快捷方式与预览所需语言来源不同。

**证据**　源码 · HostLanguage.applyBlocking 用 runBlocking\(IO\) 等 languageDataStore 首值。delegate 主线程先取，MainActivity 在 super 前和 LaunchedEffect 又按宿主语言 apply，并发起语言和引导写入。进程委托早于首个 Activity，不能在此假定已有 Intent。生成 WebToAppApplication.kt L101 的同步点也在预览分支之前。 · main · 68fc7760 · 静态检查 · HostLanguage.kt L20–38

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/HostLanguage.kt:20-38 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/LanguageManager.kt:61-96 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/WebToAppApplication.kt:90-106 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt:53-59 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt:94-105 · related\_logic  
　tools/webtoapp/integration.py:153-157 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppLauncher.kt:11-18 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt:196-205 · entry

**修改建议**　将嵌入入口与无快照入口分开，在适配中为文字消费者提供已就绪语言事件，保留快捷方式原语义，去掉重复写。

**验收标准**　有快照的工坊首页同步 DataStore 等待为零，首次可见语言正确，无快照和预览路径原样。

**未验证**　verification\_pending · 语言切换、新旧偏好不一致、无快照与 Node 首启时序

### A04 · P1 · 首次空查询受 300 ms 防抖，加载与空项目使用同一空列表

工坊首页 · 风险 · 重大 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　已有项目，进程冷启动并停留在项目页

**操作步骤**　1. 已有项目，进程冷启动并停留在项目页  
　2. 沿定位中的调用链复核，并采集真实首批到达时间、项目页空态帧数和清空查询延迟

**当前行为**　searchQuery 初始空串，filteredSummaries.combine 等 debounce\(300\) 的首值，stateIn 初始 emptyList。HomeScreen 同时收全部和过滤列表，apps.isEmpty 即显示空态。filteredApps 另有同参数防抖。首页以 filteredSummaries 为准，不能把两次 300 ms 串加。两层 stateIn 都用 emptyList，单改计时无法识别数据库尚未首发。

**预期行为**　首个空查询的虚拟时间等待为 0 ms，连续非空查询仅发最后一份，首批前不显示空项目。

**影响**　首份过滤结果可能迟于原始列表，可能短暂显示无项目或无匹配。300 是代码参数，不能直接当作节省毫秒。

**证据**　源码 · searchQuery 初始空串，filteredSummaries.combine 等 debounce\(300\) 的首值，stateIn 初始 emptyList。HomeScreen 同时收全部和过滤列表，apps.isEmpty 即显示空态。filteredApps 另有同参数防抖。首页以 filteredSummaries 为准，不能把两次 300 ms 串加。两层 stateIn 都用 emptyList，单改计时无法识别数据库尚未首发。 · main · 68fc7760 · 静态检查 · MainViewModel.kt L161–183

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:161-183 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:48-55 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:87-93 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:169-176 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:480-482 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1134-1168 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:137-159 · related\_logic

**修改建议**　只给非空输入防抖，区分尚未返回、确认空、过滤空和失败。筛选排序在后台完成，保留手动顺序。

**验收标准**　首个空查询的虚拟时间等待为 0 ms，连续非空查询仅发最后一份，首批前不显示空项目。

**未验证**　verification\_pending · 真实首批到达时间、项目页空态帧数和清空查询延迟

### A05 · P1 · 工坊与生成的用户主题包目录落在模块私有子树

跨进程外观 · 风险 · 重大 · 条件成立 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　宿主安装自定义主题包后冷开三个工具

**操作步骤**　1. 宿主安装自定义主题包后冷开三个工具  
　2. 沿定位中的调用链复核，并采集三进程规范化根目录、资源命中、覆盖和广播顺序

**当前行为**　主题库以 applicationContext.filesDir 为根。工坊和生成在 Application attach 包装 filesDir 为 webtoapp 和 nightmare 子目录，两个 Chrome 再用该应用上下文取单例。阅读在原 Application 上创建。快照传 ID 和指纹，未见在此链传递包文件。

**预期行为**　三进程同 ID 同指纹取得同一包资产，覆盖与删除后不复活旧包，不向模块开放其他宿主数据。

**影响**　同 ID 可能查不到主进程已安装文件，内置包不受此路径差异影响。

**证据**　源码 · 主题库以 applicationContext.filesDir 为根。工坊和生成在 Application attach 包装 filesDir 为 webtoapp 和 nightmare 子目录，两个 Chrome 再用该应用上下文取单例。阅读在原 Application 上创建。快照传 ID 和指纹，未见在此链传递包文件。 · main · 68fc7760 · 静态检查 · KiyoriThemePackValidator.kt L929–934

**位置**　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:929-934 · cause  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:794-806 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppContext.kt:23-36 · related\_logic  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt:28-44 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:122-152 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:119-151 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:158-166 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:541-554 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:881-896 · related\_logic

**修改建议**　仅由宿主设计层提供受限、只读的已验证主题资源入口，使用已知宿主目录或受控描述符，保留模块私有目录隔离和写入唯一所有者。目录缺失时现有解析可进入 recoverTransientState，锁文件存在 rw 打开路径。跨进程读取不可直接复用带恢复写入的入口。

**验收标准**　三进程同 ID 同指纹取得同一包资产，覆盖与删除后不复活旧包，不向模块开放其他宿主数据。

**未验证**　verification\_pending · 三进程规范化根目录、资源命中、覆盖和广播顺序

### A06 · P1 · 组合解析用户包会触达锁、文件和 JSON 校验

阅读外观 · 风险 · 重大 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　阅读冷启动首次解析用户包或指纹变化

**操作步骤**　1. 阅读冷启动首次解析用户包或指纹变化  
　2. 沿定位中的调用链复核，并采集缓存冷暖、同 ID 覆盖、主题删除时的读盘轨迹

**当前行为**　颜色/Chrome 回调同步调用 resolveReaderAppearance。4 项缓存未命中且为用户包时检查目录和资产，失配执行 validateFolder，读有界 JSON 并解析。内置包提前返回。

**预期行为**　组合栈内用户包读文件及解析为零，切换时颜色、形状、玻璃同代更新。

**影响**　主题包复杂或正在替换时可能拖慢第一帧。

**证据**　源码 · 颜色/Chrome 回调同步调用 resolveReaderAppearance。4 项缓存未命中且为用户包时检查目录和资产，失配执行 validateFolder，读有界 JSON 并解析。内置包提前返回。 · main · 68fc7760 · 静态检查 · KiyoriApplication.kt L171–222

**位置**　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:171-222 · cause  
　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:28-46 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt:70-109 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:537-558 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:740-766 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:226-242 · related\_logic

**修改建议**　在宿主注入的解析层按修订和指纹异步预解析，组合只消费已验证结果，明确加载阶段，拒绝旧结果。

**验收标准**　组合栈内用户包读文件及解析为零，切换时颜色、形状、玻璃同代更新。

**未验证**　verification\_pending · 缓存冷暖、同 ID 覆盖、主题删除时的读盘轨迹

### A07 · P2 · 阅读和生成在明确进程名后重复读 proc

进程识别 · 风险 · 一般 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　任一常规 reader 或 nightmare 冷启动

**操作步骤**　1. 任一常规 reader 或 nightmare 冷启动  
　2. 沿定位中的调用链复核，并采集旧 API、Gecko 子类型、普通进程冷启动调用次数

**当前行为**　attachBaseContext 和 onCreate 都先问 WebToAppRuntime.ownsProcess。非 webtoapp 前缀时右侧调用 isGeckoChildProcess，读取 /proc/self/cmdline。

**预期行为**　两处判定新增 proc 读取合计 2→0，既有 Gecko 及预览分流完全相同。

**影响**　每条路径增加两次无关的同步虚拟文件读取，主进程也经过，不推定高耗时。

**证据**　源码 · attachBaseContext 和 onCreate 都先问 WebToAppRuntime.ownsProcess。非 webtoapp 前缀时右侧调用 isGeckoChildProcess，读取 /proc/self/cmdline。 · main · 68fc7760 · 静态检查 · WebToAppRuntime.kt L13–18

**位置**　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:13-18 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/GeckoRuntimeProvisioner.kt:116-130 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:141-158 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:786-807 · related\_logic  
　apps/android/src/main/java/com/kiyori/platform/util/crash/CrashProcessIdentity.kt:12-36 · related\_logic

**修改建议**　以已取得的 process 判定前缀和 Gecko 后缀，保留所有子类型和 isolated UID 短路，独立 shell 不接入宿主。

**验收标准**　两处判定新增 proc 读取合计 2→0，既有 Gecko 及预览分流完全相同。

**未验证**　verification\_pending · 旧 API、Gecko 子类型、普通进程冷启动调用次数

### A08 · P2 · 初始化同步枚举并清理日志目录

工坊日志 · 风险 · 一般 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　工坊有大量历史日志后冷启

**操作步骤**　1. 工坊有大量历史日志后冷启  
　2. 沿定位中的调用链复核，并采集新目录和大量旧日志下的 StrictMode、启动时间与轮换

**当前行为**　AppStartupManager 先调 LoggingStartup，AppLogger.init 默认开启文件日志，创建目录、cleanOldLogs 的 listFiles、按 mtime 排序和超量删除均在同步段。已有 writer 线程不覆盖这一段。

**预期行为**　Main 不再列目录和删除旧文件，保留条数、启动首条和关闭时序不变。

**影响**　目录增长会增加首屏前磁盘操作。

**证据**　源码 · AppStartupManager 先调 LoggingStartup，AppLogger.init 默认开启文件日志，创建目录、cleanOldLogs 的 listFiles、按 mtime 排序和超量删除均在同步段。已有 writer 线程不覆盖这一段。 · main · 68fc7760 · 静态检查 · AppLogger.kt L87–120

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/logging/AppLogger.kt:87-120 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/logging/AppLogger.kt:525-537 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/LoggingStartup.kt:8-13 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/AppStartupManager.kt:22-32 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/WebToAppApplication.kt:113-135 · related\_logic

**修改建议**　在模块既有串行日志执行器排队清理，排除活跃文件，保留当前启动记录与原容量。

**验收标准**　Main 不再列目录和删除旧文件，保留条数、启动首条和关闭时序不变。

**未验证**　verification\_pending · 新目录和大量旧日志下的 StrictMode、启动时间与轮换

### A09 · P2 · 手建 Application 委托的内存回调未见转发

应用工坊生命周期 · 风险 · 一般 · 条件成立 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　工坊使用编辑器后切后台并收到压力回调

**操作步骤**　1. 工坊使用编辑器后切后台并收到压力回调  
　2. 沿定位中的调用链复核，并采集压力事件计数、清理前后 PSS、正常任务完整性

**当前行为**　WebToAppRuntime 手工 new 委托并调 initializeEmbedded。实际宿主 low/trim 在 mainApplicationInitialized 为假时返回。委托自身有 clearAppCaches，初始化路径未见将委托注册为系统 Application。

**预期行为**　压力事件到达时只清理一次，活动构建、预览和主进程缓存不受影响。

**影响**　预期的编码与加密缓存清理可能未触发，不能据此认定持续泄漏。

**证据**　源码 · WebToAppRuntime 手工 new 委托并调 initializeEmbedded。实际宿主 low/trim 在 mainApplicationInitialized 为假时返回。委托自身有 clearAppCaches，初始化路径未见将委托注册为系统 Application。 · main · 68fc7760 · 静态检查 · WebToAppRuntime.kt L17–27

**位置**　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:17-27 · cause  
　tools/webtoapp/integration.py:153-157 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:885-906 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/WebToAppApplication.kt:153-190 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/AppStartupManager.kt:35-42 · related\_logic

**修改建议**　为已安装委托接通单一内存通知路径，限制到对应进程，核实不会重复回调或关闭正在构建的库。

**验收标准**　压力事件到达时只清理一次，活动构建、预览和主进程缓存不受影响。

**未验证**　verification\_pending · 压力事件计数、清理前后 PSS、正常任务完整性

### A10 · P2 · 生成窗口固定白底，失败页和工坊语言映射存在差异

启动视觉与语言 · 体验 · 一般 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　宿主深色、马来语或印尼语进入工具

**操作步骤**　1. 宿主深色、马来语或印尼语进入工具  
　2. 沿定位中的调用链复核，并采集录屏、读屏、字体倍率和语言对照表

**当前行为**　图片生成适配把 surface 写成白色并使用 Light 父主题，准备、错误与重试是硬编码中文。工坊 resolveHostAppLanguage 对宿主 ms 和 id 未单列，进入通用英文分支。阅读有自己的初载门槛。

**预期行为**　深浅首窗逐帧验色，7 个声明语言逐一核对首屏、错误和空态，返回来源一致。

**影响**　首窗与实际主题可能不一致，语言覆盖有缺口，未观测到设备闪屏。

**证据**　源码 · 图片生成适配把 surface 写成白色并使用 Light 父主题，准备、错误与重试是硬编码中文。工坊 resolveHostAppLanguage 对宿主 ms 和 id 未单列，进入通用英文分支。阅读有自己的初载门槛。 · main · 68fc7760 · 静态检查 · ui\_adaptation.py L38–42

**位置**　tools/nightmare\_mobile/ui\_adaptation.py:38-42 · cause  
　libraries/nightmare/upstream/app/src/main/res/values/themes.xml:6-9 · related\_logic  
　libraries/nightmare/upstream/app/src/main/res/values/colors.xml:5-5 · related\_logic  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt:30-61 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:219-238 · related\_logic  
　apps/android/src/main/res/xml/locales\_config.xml:2-10 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:982-993 · related\_logic

**修改建议**　用模块自有昼夜起始资源并接入已有语言系统，错误保留重试与脱敏诊断，工坊核对词条覆盖，保留原语言选择权。

**验收标准**　深浅首窗逐帧验色，7 个声明语言逐一核对首屏、错误和空态，返回来源一致。

**未验证**　verification\_pending · 录屏、读屏、字体倍率和语言对照表

### B01 · P1 · 服务提升前与状态回调同步等待偏好

AI 前台服务 · 风险 · 重大 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　冷进程收到服务启动或状态 Intent

**操作步骤**　1. 冷进程收到服务启动或状态 Intent  
　2. 沿定位中的调用链复核，并采集冷启、并行进主界面、唤醒和 HTTP 组合、提升时长及 stopSelf 竞争

**当前行为**　onCreate 先同步 initializeMainApplication，再在 startForeground 实参求值 getEnabled，内部 runBlocking 读 DataStore。onStartCommand 有状态分支同步读唤醒和 HTTP，空闲时 stopSelfIfIdle 可能再次读取。主 Activity 完整初始化则在 Default。启动监控时也检查 HTTP，关闭分支另取 getPort。走到 onStartCommand 尾部时还按 HTTP 决定 START\_STICKY。getConfigSync 经 getConfig 读取配置及令牌，不宜只为判启用状态取完整配置。

**预期行为**　提升、监控、状态与空闲判断、粘性返回的主线程同步偏好读取为零。前台类型、超时退出和重启语义不变，旧回调不能停止新任务。

**影响**　服务主线程可能竞争初始化锁并延后前台提升。

**证据**　源码 · onCreate 先同步 initializeMainApplication，再在 startForeground 实参求值 getEnabled，内部 runBlocking 读 DataStore。onStartCommand 有状态分支同步读唤醒和 HTTP，空闲时 stopSelfIfIdle 可能再次读取。主 Activity 完整初始化则在 Default。启动监控时也检查 HTTP，关闭分支另取 getPort。走到 onStartCommand 尾部时还按 HTTP 决定 START\_STICKY。getConfigSync 经 getConfig 读取配置及令牌，不宜只为判启用状态取完整配置。 · main · 68fc7760 · 静态检查 · AIForegroundService.kt L981–1004

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:981-1004 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1106-1112 · related\_logic  
　apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1316-1331 · related\_logic  
　apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:951-969 · related\_logic  
　apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt:147-153 · related\_logic  
　apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt:54-57 · related\_logic  
　apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/WakeWordPreferences.kt:161-164 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:393-402 · related\_logic  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:190-203 · related\_logic  
　apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1336-1353 · related\_logic  
　apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1404-1416 · related\_logic  
　apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt:132-145 · related\_logic  
　apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt:155-157 · related\_logic

**修改建议**　先复核当前任务要求的前台类型，使用已确认配置或有序的异步准入，复用现有职责观察，空闲判断绑定 startId 和责任代际，保留恢复门禁。

**验收标准**　提升、监控、状态与空闲判断、粘性返回的主线程同步偏好读取为零。前台类型、超时退出和重启语义不变，旧回调不能停止新任务。

**未验证**　verification\_pending · 冷启、并行进主界面、唤醒和 HTTP 组合、提升时长及 stopSelf 竞争

### B02 · P1 · 设置点击同步等待持久化，失败仍走重载

宿主语言 · 风险 · 重大 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　在语言页或界面定制页换语言

**操作步骤**　1. 在语言页或界面定制页换语言  
　2. 沿定位中的调用链复核，并采集慢写、写失败、快速切换、API 33 前后与旧栈重建

**当前行为**　两处点击回调直接调用 setAppLanguage，runBlocking\(IO\) 等 saveAppLanguage，异常被记录后继续应用，调用方再延时 450 ms 以 CLEAR\_TASK 重载。

**预期行为**　两个入口都不阻塞且一次选择最多一次成功重载，失败不清栈。

**影响**　慢写阻断输入，失败时界面语言可能与持久值不一致。

**证据**　源码 · 两处点击回调直接调用 setAppLanguage，runBlocking\(IO\) 等 saveAppLanguage，异常被记录后继续应用，调用方再延时 450 ms 以 CLEAR\_TASK 重载。 · main · 68fc7760 · 静态检查 · LocaleUtils.kt L153–173

**位置**　apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt:153-173 · cause  
　apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:352-359 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/LanguageSettingsScreen.kt:93-105 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriAppearanceCenterPage.kt:658-670 · related\_logic

**修改建议**　交给现有偏好 owner 异步提交，主线程仅处理确认结果、系统资源和有效代际重载，失败可见并释放 busy。

**验收标准**　两个入口都不阻塞且一次选择最多一次成功重载，失败不清栈。

**未验证**　verification\_pending · 慢写、写失败、快速切换、API 33 前后与旧栈重建

### B03 · P2 · 文件选择回调在 UI 协程全读 JSON

角色卡设置 · 风险 · 一般 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　从系统文档提供者导入角色卡

**操作步骤**　1. 从系统文档提供者导入角色卡  
　2. 沿定位中的调用链复核，并采集慢 URI、长 JSON、离页和重选期间主线程及峰值堆

**当前行为**　rememberCoroutineScope 的 launch 中查询类型、打开流并 readText，JSON 和未知类型两条分支均在切换 dispatcher 前读取。彩色二维码分支已用 IO。

**预期行为**　主线程流读取为零，正确、损坏、取消与提供者异常均返回明确结果。

**影响**　远端文档或长文本可能阻塞 UI 并增加瞬时堆。

**证据**　源码 · rememberCoroutineScope 的 launch 中查询类型、打开流并 readText，JSON 和未知类型两条分支均在切换 dispatcher 前读取。彩色二维码分支已用 IO。 · main · 68fc7760 · 静态检查 · ModelPromptsSettingsScreen.kt L355–409

**位置**　apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:355-409 · cause  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:123-123 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:412-419 · related\_logic

**修改建议**　按现有格式契约把类型查询、读取和解析调度到后台，传播取消，确认后才刷新一次。

**验收标准**　主线程流读取为零，正确、损坏、取消与提供者异常均返回明确结果。

**未验证**　verification\_pending · 慢 URI、长 JSON、离页和重选期间主线程及峰值堆

### B04 · P1 · 书源文本和二维码图片在结果回调同步处理

阅读导入 · 风险 · 重大 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　选择大型书源或高分辨率二维码

**操作步骤**　1. 选择大型书源或高分辨率二维码  
　2. 沿定位中的调用链复核，并采集慢流、超大图与旋转的帧耗时、峰值和识别率

**当前行为**　OpenDocument 回调直接 readText。二维码结果直接读 bytes、decodeByteArray 和识别。content URI 实现以 available 分配并只读一次，未按实际返回长度循环。

**预期行为**　两路径 UI 线程读流与解码为零，短读、无长度、损坏图、取消均可复核且不重复导入。

**影响**　有主线程 I/O、解码峰值和短读风险，二维码页 commit 为 Fragment 操作。

**证据**　源码 · OpenDocument 回调直接 readText。二维码结果直接读 bytes、decodeByteArray 和识别。content URI 实现以 available 分配并只读一次，未按实际返回长度循环。 · main · 68fc7760 · 静态检查 · QrCodeActivity.kt L22–35

**位置**　libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt:22-35 · cause  
　libraries/reader/app/src/main/java/io/legado/app/utils/UriExtensions.kt:151-163 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt:224-234 · related\_logic

**修改建议**　在阅读侧按生命周期取消读取，正确处理短读，图像按识别需要采样并核对 EXIF，结果回主线程后才投递。

**验收标准**　两路径 UI 线程读流与解码为零，短读、无长度、损坏图、取消均可复核且不重复导入。

**未验证**　verification\_pending · 慢流、超大图与旋转的帧耗时、峰值和识别率

### B05 · P2 · 语言选择用主线程 commit 后重建 Activity

图片生成语言 · 风险 · 一般 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　在生成模块设置修改语言

**操作步骤**　1. 在生成模块设置修改语言  
　2. 沿定位中的调用链复核，并采集并发修改、失败和旋转的重建次数及偏好一致性

**当前行为**　上游选择事件经适配使用 NightmareLocales，build/android/nightmare/generated/main/java/com/abrah/nightmare/ui/SettingsScreen.kt:985 写 applicationLocales，setter 直接 commit 后寻找 Activity.recreate。getResources 每次进同步块取 SP 标签。

**预期行为**　UI 线程 commit 为零，写失败不重建，宿主语言不被改动。

**影响**　慢盘可能使控件无响应，首次读或频繁资源访问有额外开销。

**证据**　源码 · 上游选择事件经适配使用 NightmareLocales，build/android/nightmare/generated/main/java/com/abrah/nightmare/ui/SettingsScreen.kt:985 写 applicationLocales，setter 直接 commit 后寻找 Activity.recreate。getResources 每次进同步块取 SP 标签。 · main · 68fc7760 · 静态检查 · NightmareLocales.kt L14–25

**位置**　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareLocales.kt:14-25 · cause  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt:43-59 · related\_logic  
　tools/nightmare\_mobile/integration.py:198-202 · related\_logic  
　libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/SettingsScreen.kt:1096-1104 · related\_logic

**修改建议**　模块内异步串行提交，成功更新语言后由有效 Activity 重建，保留 nightmare 命名空间和原版语言选择。

**验收标准**　UI 线程 commit 为零，写失败不重建，宿主语言不被改动。

**未验证**　verification\_pending · 并发修改、失败和旋转的重建次数及偏好一致性

### B06 · P2 · 分页连续浮点偏移在壳组合阶段被读取

软件首页与 AI 页 · 风险 · 一般 · 条件成立 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　左右拖动切换负一屏和 AI 页

**操作步骤**　1. 左右拖动切换负一屏和 AI 页  
　2. 沿定位中的调用链复核，并采集同轨滑动下壳组合次数、帧分布与离屏 Back

**当前行为**　两个 derivedStateOf 返回连续 offset。可见性、交互和位移在壳内解引用，传到 translationX lambda 的值已预计算，底栏 alpha 也在组合阶段计算。

**预期行为**　同一次拖动不因每个像素重算壳级位移，边界可见性、手势归属、RTL 和底栏触控不变。

**影响**　拖动期间可能频繁使较宽组合范围失效，未证明全部子树重组。

**证据**　源码 · 两个 derivedStateOf 返回连续 offset。可见性、交互和位移在壳内解引用，传到 translationX lambda 的值已预计算，底栏 alpha 也在组合阶段计算。 · main · 68fc7760 · 静态检查 · KiyoriAppShell.kt L703–728

**位置**　apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:703-728 · cause  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:412-431 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1237-1242 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1724-1751 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1450-1462 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1253-1273 · related\_logic

**修改建议**　将位置和 alpha 读取推迟到布局或绘制，仅派生挂载、命中和可访问性阈值。

**验收标准**　同一次拖动不因每个像素重算壳级位移，边界可见性、手势归属、RTL 和底栏触控不变。

**未验证**　verification\_pending · 同轨滑动下壳组合次数、帧分布与离屏 Back

### B07 · P2 · 仅展示数量却订阅整份下载与历史列表

负一屏 · 风险 · 一般 · 已确认依据 · 成本低 · 回归风险低

**影响对象**　开发者、用户

**场景**　下载持续更新时滑到负一屏

**操作步骤**　1. 下载持续更新时滑到负一屏  
　2. 沿定位中的调用链复核，并采集千条历史与持续下载下遍历次数、分配和帧时间

**当前行为**　收 taskSnapshots、bookmarksFlow、historyFlow，读取下载 size，书签与历史 count，历史谓词每项构造两类 setOf。快捷投影在组合体中计算。

**预期行为**　只变进度时计数区新增发布为零，每次历史变化最多一遍遍历，隐私书签与本地历史口径不变。

**影响**　下载进度变更时可能重复扫描不变的历史并生成临时集合。

**证据**　源码 · 收 taskSnapshots、bookmarksFlow、historyFlow，读取下载 size，书签与历史 count，历史谓词每项构造两类 setOf。快捷投影在组合体中计算。 · main · 68fc7760 · 静态检查 · KiyoriMinusOnePage.kt L278–294

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt:278-294 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt:233-242 · related\_logic

**修改建议**　对三个来源分别投影 count 并 distinctUntilChanged，历史直接比较两枚举，按目录和顺序记忆快捷项。

**验收标准**　只变进度时计数区新增发布为零，每次历史变化最多一遍遍历，隐私书签与本地历史口径不变。

**未验证**　verification\_pending · 千条历史与持续下载下遍历次数、分配和帧时间

### B08 · P2 · 悬浮控件各自监听省电模式

液态玻璃 · 风险 · 一般 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　一页多个玻璃按钮与背景同时组合

**操作步骤**　1. 一页多个玻璃按钮与背景同时组合  
　2. 沿定位中的调用链复核，并采集不同 API、开关和省电组合下注册数、GPU 帧时间及显存

**当前行为**　每个 rememberIsPowerSaveMode 有独立 DisposableEffect。背景和控件均可调用，控件在判断 API 和省电策略前即注册。有对应注销。全幅 layerBackdrop 后 blur 和 lens 有条件启用。

**预期行为**　相同进程 N 个消费者最多一个活跃监听，最后退出归零，禁用时不捕获，触感和折射行为一致。

**影响**　活跃控件数放大接收器和回调成本，实际 GPU 成本需单独量。

**证据**　源码 · 每个 rememberIsPowerSaveMode 有独立 DisposableEffect。背景和控件均可调用，控件在判断 API 和省电策略前即注册。有对应注销。全幅 layerBackdrop 后 blur 和 lens 有条件启用。 · main · 68fc7760 · 静态检查 · LiquidGlass.kt L54–99

**位置**　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:54-99 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:129-146 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:167-183 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:214-231 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:429-431 · related\_logic

**修改建议**　每进程共享有订阅时才工作的省电观察，保留开关、减少透明、API 和省电约束，测量后才调整采样层。

**验收标准**　相同进程 N 个消费者最多一个活跃监听，最后退出归零，禁用时不捕获，触感和折射行为一致。

**未验证**　verification\_pending · 不同 API、开关和省电组合下注册数、GPU 帧时间及显存

### B09 · P2 · 输入栏与建议面板重复观察整份聊天状态

AI 对话流 · 风险 · 一般 · 条件成立 · 成本中 · 回归风险中

**影响对象**　开发者、用户

**场景**　长会话输入、流式输出并开关建议

**操作步骤**　1. 长会话输入、流式输出并开关建议  
　2. 沿定位中的调用链复核，并采集逐块发布、长历史、IME、定位和建议切换的订阅数、CPU 与帧

**当前行为**　AIChatScreen 303-444 有 65 处 collectAsState 调用。452、2436、2852 分别观察 chatHistory。输入区多次扫描 histories，建议层在 visible 判定前已订阅引擎绑定。ChatArea 对当前投影窗口逐行组合且有 key。

**预期行为**　同会话重复绑定查询订阅减少至少一处，隐藏建议不增加全表扫描，流式正文、选区与工具提交不变。

**影响**　列表实例更换可能放大历史扫描、绑定订阅和非可见行布局，不能按调用点推导活跃数。

**证据**　源码 · AIChatScreen 303-444 有 65 处 collectAsState 调用。452、2436、2852 分别观察 chatHistory。输入区多次扫描 histories，建议层在 visible 判定前已订阅引擎绑定。ChatArea 对当前投影窗口逐行组合且有 key。 · main · 68fc7760 · 静态检查 · AIChatScreen.kt L2433–2449

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2433-2449 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2840-2870 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2980-2988 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:303-455 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:792-800 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:856-862 · related\_logic

**修改建议**　仅共享同会话、同生命周期的绑定和当前记录投影，保留队列与工具状态，先确认隐藏期消费者，再拆分建议内容。

**验收标准**　同会话重复绑定查询订阅减少至少一处，隐藏建议不增加全表扫描，流式正文、选区与工具提交不变。

**未验证**　verification\_pending · 逐块发布、长历史、IME、定位和建议切换的订阅数、CPU 与帧

### B10 · P3 · 页签概览重新过滤整个 tabs

浏览器窗口 · 风险 · 轻微 · 条件成立 · 成本低 · 回归风险低

**影响对象**　开发者、用户

**场景**　页签概览打开并发生加载进度更新

**操作步骤**　1. 页签概览打开并发生加载进度更新  
　2. 沿定位中的调用链复核，并采集多标签下过滤执行数、组合稳定性和普通隐私切换

**当前行为**　上游数据类含进度及 tabs 等集合，已挂载概览接收 tabs，函数体直接按 profile 过滤，网格已有 sessionId 键。

**预期行为**　进度单独改变时同引用列表不再重新过滤，切换模式或新增关闭即时更新。

**影响**　仅在概览实际重组且输入未变时有额外线性成本。

**证据**　源码 · 上游数据类含进度及 tabs 等集合，已挂载概览接收 tabs，函数体直接按 profile 过滤，网格已有 sessionId 键。 · main · 68fc7760 · 静态检查 · WebSessionBrowserTabOverview.kt L92–117

**位置**　apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserTabOverview.kt:92-117 · cause  
　apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserTabOverview.kt:219-241 · related\_logic  
　apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBrowserHostState.kt:385-420 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt:892-899 · related\_logic

**修改建议**　确认列表不会原地突变后按 tabs 与 profile 缓存投影，保持共享 WebView 和隐私范围。

**验收标准**　进度单独改变时同引用列表不再重新过滤，切换模式或新增关闭即时更新。

**未验证**　verification\_pending · 多标签下过滤执行数、组合稳定性和普通隐私切换

### B11 · P3 · 混合动作结果和历史行使用位置身份

文件管理 · 风险 · 轻微 · 条件成立 · 成本低 · 回归风险低

**影响对象**　开发者、用户

**场景**　批量传输后查看当前与历史结果

**操作步骤**　1. 批量传输后查看当前与历史结果  
　2. 沿定位中的调用链复核，并采集重复名、部分失败和历史恢复的状态复用与列表耗时

**当前行为**　操作弹层 items\(state.results\) 与历史 items\(record.results\) 没有 key 和 contentType，主双栏文件行已有两者。

**预期行为**　两组结果在重复名及插入时 key 唯一且原项身份不变，双栏租约和滚动不变。

**影响**　在插入、重排或重复文件名条件下可能重建选择和行状态。

**证据**　源码 · 操作弹层 items\(state.results\) 与历史 items\(record.results\) 没有 key 和 contentType，主双栏文件行已有两者。 · main · 68fc7760 · 静态检查 · FileManagerActionsUi.kt L277–293

**位置**　apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt:277-293 · cause  
　apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt:128-135 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:238-255 · related\_logic

**修改建议**　使用原任务稳定身份加原条目标识区分同名，定义结果类型，先证明身份可用，保持 UNKNOWN。

**验收标准**　两组结果在重复名及插入时 key 唯一且原项身份不变，双栏租约和滚动不变。

**未验证**　verification\_pending · 重复名、部分失败和历史恢复的状态复用与列表耗时

### B12 · P2 · 停止路径有无结构的全局 IO 任务

工坊 Node · 风险 · 一般 · 条件成立 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　Node 预览启动中退出后立即重开

**操作步骤**　1. Node 预览启动中退出后立即重开  
　2. 沿定位中的调用链复核，并采集慢启动退出重开、服务死亡与堆根引用

**当前行为**　NodeRuntime 持有 Context，preview 从 LocalContext 创建。stopServer 在 port 不大于零时 GlobalScope.launch 停服，finally 先移除监听、重置状态，并不等待任务完成。正端口分支调用 PortManager.release，另有注册的 stop handler 在专用线程 runBlocking。NodeServiceClient.stopServer 发 Messenger 请求或在未绑定时返回，单凭其返回不能证明远端已停止。

**预期行为**　零 GlobalScope 停服，过期回调不能停止新实例，退出后旧 Activity 可回收。

**影响**　旧停服可能碰到后续代际，任务返回前可能强持有页面，尚无堆证据。

**证据**　源码 · NodeRuntime 持有 Context，preview 从 LocalContext 创建。stopServer 在 port 不大于零时 GlobalScope.launch 停服，finally 先移除监听、重置状态，并不等待任务完成。正端口分支调用 PortManager.release，另有注册的 stop handler 在专用线程 runBlocking。NodeServiceClient.stopServer 发 Messenger 请求或在未绑定时返回，单凭其返回不能证明远端已停止。 · main · 68fc7760 · 静态检查 · NodeRuntime.kt L172–191

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:172-191 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:19-19 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:1705-1705 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:1842-1842 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:124-135 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:177-189 · related\_logic

**修改建议**　将停服序列化在原服务所有者内，按会话确认停止，使用保持模块隔离的应用上下文并保留死亡通知清理。

**验收标准**　零 GlobalScope 停服，过期回调不能停止新实例，退出后旧 Activity 可回收。

**未验证**　verification\_pending · 慢启动退出重开、服务死亡与堆根引用

### C01 · P1 · 23 段未索引填充占用 27,500,562 B

Debug 打包 · 优化 · 重大 · 已确认依据 · 成本低 · 回归风险低

**影响对象**　开发者、用户

**场景**　比较同一变体全量和迭代构建产物

**操作步骤**　1. 比较同一变体全量和迭代构建产物  
　2. 沿定位中的调用链复核，并采集同源构建两轮的签名前后体积、成员和证书

**当前行为**　14,243 个成员，载荷 556,670,984 B，签名块 4096 B，23 个间隙含 436 个额外本地记录，占整包约 4.68%。详见 C0、C1。

**预期行为**　对照包签名和成员一致性达标，单列空洞与头部，目标将间隙降至整包 0.1% 以下。

**影响**　增量包可能高估发布基准，最大一处在 resources.arsc 之前。

**证据**　构建 · 14,243 个成员，载荷 556,670,984 B，签名块 4096 B，23 个间隙含 436 个额外本地记录，占整包约 4.68%。详见 C0、C1。 · 本轮现有 Debug APK 与基线构建规则 · C0、C1 · APK 本地头与中央目录，最大间隙始于 556851485 B

**位置**　apps/android/build.gradle.kts:559-577 · related\_logic  
　tools/android/audit\_android.py:409-424 · related\_logic

**修改建议**　建立只读布局检查，在独立干净输出目录构建对照，使用原打包及签名链生产交付物。

**验收标准**　对照包签名和成员一致性达标，单列空洞与头部，目标将间隙降至整包 0.1% 以下。

**未验证**　verification\_pending · 同源构建两轮的签名前后体积、成员和证书

**指标与样本**　实包总字节 · 实测 5.87469e\+08 B · zipfile 及本地记录边界，见 C0 与 C1 · 现有 APK 单样本 · Windows 本地只读 · debug · arm64-v8a · 2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75 · debuggable=true，extractNativeLibs=true，未执行重构建  
　ZIP 间隙 · 实测 2.75006e\+07 B · zipfile 及本地记录边界，见 C0 与 C1 · 现有 APK 单样本 · Windows 本地只读 · debug · arm64-v8a · 2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75 · debuggable=true，extractNativeLibs=true，未执行重构建

### C02 · P2 · 两个 gzip 中仍存非装载符号与调试节

RealSR 私有依赖 · 优化 · 一般 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　解开 image\_processing/runtime 目录的十个 gzip

**操作步骤**　1. 解开 image\_processing/runtime 目录的十个 gzip  
　2. 沿定位中的调用链复核，并采集真实 strip 净差、设备推理与回滚重解压

**当前行为**　libc\+\+\_shared.so 和 libomp.so 各有 7915227、260767 B 非 ALLOC 调试或符号节。gzip 包内 2378590、394856 B。内存中仅将指定节范围置零后 gzip level 6 得 477679、353136 B，差 1942631 B。

**预期行为**　10 个依赖与 3 个程序校验通过，动态导出不变、16 KB 同余、离线全链验证后才合入。

**影响**　存在压缩空间。置零样本不可执行，不能当作 strip 实测或保证收益。

**证据**　构建 · libc\+\+\_shared.so 和 libomp.so 各有 7915227、260767 B 非 ALLOC 调试或符号节。gzip 包内 2378590、394856 B。内存中仅将指定节范围置零后 gzip level 6 得 477679、353136 B，差 1942631 B。 · 本轮现有 Debug APK 与基线构建规则 · C4 · assets/image\_processing/runtime/ 内两份 gzip 与 ELF 节表

**位置**　buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareRealSrRuntimeTask.kt:53-73 · entry  
　apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:189-208 · related\_logic  
　tools/realsr\_runtime/audit\_apk.py:34-59 · related\_logic  
　apps/android/build.gradle.kts:1354-1357 · related\_logic

**修改建议**　仅在原任务内对受控派生副本试验工具链 strip，生成新输出摘要，核对动态符号、依赖、对齐及授权，保留源锁和符号旁证。

**验收标准**　10 个依赖与 3 个程序校验通过，动态导出不变、16 KB 同余、离线全链验证后才合入。

**未验证**　verification\_pending · 真实 strip 净差、设备推理与回滚重解压

**指标与样本**　两个 gzip 载荷 · 实测 2.77345e\+06 B · zipfile 汇总 libc\+\+\_shared.so.gzip、libomp.so.gzip 的 compress\_size · 现有 APK 单样本 · Windows 本地只读 · debug · arm64-v8a · 2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75 · debuggable=true，extractNativeLibs=true，未执行重构建

### C03 · P1 · arm64 aapt2 的两段 LOAD 不满足 16 KB 同余

工作区模板 · 风险 · 重大 · 条件成立 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　在 16 KB 设备使用 Android 模板内置工具

**操作步骤**　1. 在 16 KB 设备使用 Android 模板内置工具  
　2. 沿定位中的调用链复核，并采集两种页大小的导出、编译、链接和升级覆盖

**当前行为**　assets/templates/shared/android-tools/aapt2-arm64-v8a 原始 4706040 B、载荷 2163104 B，4 个 LOAD 最小对齐 4096，2 段不同余。外层 lib/ 90 个全部符合静态检查。按程序头顺序，四段 \(vaddr−offset\) mod 16384 为 0、4096、8192、0。包内工具与源码资产 SHA-256 均为 e5b5ff7f0d4f6ecd7fa5d05d77fed3f09f6f1bf80f078b8aada82bc578848561，两份模板脚本均校验该摘要。

**预期行为**　模板两处导出均校验四段且在 4 KB 与 16 KB 现场运行最小资源编译。

**影响**　独立执行路径有兼容风险，不能由主 APK 安装成功推导工具可执行。

**证据**　构建 · assets/templates/shared/android-tools/aapt2-arm64-v8a 原始 4706040 B、载荷 2163104 B，4 个 LOAD 最小对齐 4096，2 段不同余。外层 lib/ 90 个全部符合静态检查。按程序头顺序，四段 \(vaddr−offset\) mod 16384 为 0、4096、8192、0。包内工具与源码资产 SHA-256 均为 e5b5ff7f0d4f6ecd7fa5d05d77fed3f09f6f1bf80f078b8aada82bc578848561，两份模板脚本均校验该摘要。 · 本轮现有 Debug APK 与基线构建规则 · C4 · assets/templates/shared/android-tools/aapt2-arm64-v8a 的 ELF 程序头

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceUtils.kt:158-174 · entry  
　apps/android/build.gradle.kts:637-654 · related\_logic  
　apps/android/src/main/assets/templates/android/setup\_android\_env.sh:540-551 · contract  
　apps/android/src/main/assets/templates/flutter/android/setup\_android\_env.sh:1216-1227 · contract

**修改建议**　在模板输入端使用同功能、同接口、来源可审计的对齐产物，补充独立工具检查，保留离线模板。两份脚本的固定摘要及 Android 模板来源记录须与工具一起核准，禁止跳过校验。

**验收标准**　模板两处导出均校验四段且在 4 KB 与 16 KB 现场运行最小资源编译。

**未验证**　verification\_pending · 两种页大小的导出、编译、链接和升级覆盖

**指标与样本**　aapt2 最小 LOAD 对齐 · 实测 4096 B · 解析 ELF64 程序头 PT\_LOAD 的 p\_align 取最小值 · 现有 APK 单样本 · Windows 本地只读 · debug · arm64-v8a · 2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75 · debuggable=true，extractNativeLibs=true，未执行重构建

### C04 · P2 · Release 关闭代码与资源收缩，宽泛 keep 规则需在 Nightly 对照评估

Release 和 Nightly · 优化 · 一般 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　按构建脚本评估 R8 的可见收益

**操作步骤**　1. 按构建脚本评估 R8 的可见收益  
　2. 沿定位中的调用链复核，并采集压缩变体覆盖类与字节、反射清单和 R8 配置报告

**当前行为**　Release minify 与 shrinkResources 均 false。nightly 只有指定开关启用 R8。filled 和 outlined 各 2132 个 Debug 类，名称反射真实存在。reader 对 entities 和 translation 全包保留，另有 hutool 子树和 okhttp3、okio 直接包。

**预期行为**　同一工具链对照有可归因净差且动态图标、阅读规则、翻译、桥接与离线回归全通过，未过门槛保留现状。

**影响**　修改 keep 不会直接缩小现有 Debug 或 Release，误裁反射、序列化、Binder 或 JNI 会影响运行。

**证据**　构建 · Release minify 与 shrinkResources 均 false。nightly 只有指定开关启用 R8。filled 和 outlined 各 2132 个 Debug 类，名称反射真实存在。reader 对 entities 和 translation 全包保留，另有 hutool 子树和 okhttp3、okio 直接包。 · 本轮现有 Debug APK 与基线构建规则 · build.gradle.kts L562–599

**位置**　apps/android/build.gradle.kts:562-599 · cause  
　buildSrc/src/main/kotlin/com/kiyori/buildlogic/NightlyOptimization.kt:4-15 · related\_logic  
　apps/android/proguard-rules.pro:24-47 · related\_logic  
　apps/android/proguard-rules.pro:110-128 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/common/icons/MaterialIconNameResolver.kt:18-40 · related\_logic  
　libraries/reader/app/proguard-rules.pro:50-84 · related\_logic  
　libraries/nightmare/consumer-rules.pro:2-9 · related\_logic  
　libraries/reader/app/build.gradle.kts:51-51 · related\_logic

**修改建议**　以 Nightly 双构建导出 usage、mapping、seeds 和 whyareyoukeeping，对动态图标 getter 及外部类型契约做逐项白名单验证，先查 consumer 合并结果。

**验收标准**　同一工具链对照有可归因净差且动态图标、阅读规则、翻译、桥接与离线回归全通过，未过门槛保留现状。

**未验证**　verification\_pending · 压缩变体覆盖类与字节、反射清单和 R8 配置报告

**指标与样本**　DEX 载荷 · 实测 1.60902e\+08 B · zipfile 累加 50 个 classes\*.dex 的 compress\_size · 现有 APK 单样本 · Windows 本地只读 · debug · arm64-v8a · 2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75 · debuggable=true，extractNativeLibs=true，未执行重构建

### C05 · P3 · 跨目录同摘要载荷的理论上限不足 1 MB

资源重复 · 优化 · 轻微 · 已确认依据 · 成本低 · 回归风险低

**影响对象**　开发者、用户

**场景**　对外层 APK 全部成员按解压后 SHA-256 分组

**操作步骤**　1. 对外层 APK 全部成员按解压后 SHA-256 分组  
　2. 沿定位中的调用链复核，并采集图标、PDF、文档、表情及样板导出回归与净差

**当前行为**　155 组有重复，74 组跨父目录共 6288 个成员，保留每组最小载荷一份的理论上限 883515 B。其中 5768 个同内容 OOXML 索引按路径有独立语义。LiberationSans-Regular 两份各 225487 B。

**预期行为**　全量清单可复算，重复图标和表情的调用者逐项确认，无功能或路径丢失。

**影响**　许可、样板、XMLBeans 与 PDFBox/Office 资源不宜按哈希直接删除。

**证据**　构建 · 155 组有重复，74 组跨父目录共 6288 个成员，保留每组最小载荷一份的理论上限 883515 B。其中 5768 个同内容 OOXML 索引按路径有独立语义。LiberationSans-Regular 两份各 225487 B。 · 本轮现有 Debug APK 与基线构建规则 · C7 · D01–D74 与本项分片清单  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/attribute/URI\_SHA\_1\_840C460503941F8CFB82BEE2733EDA000FE70AD8/ \| anchorId.xsb \| noSpellErr.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attribute/URI\_SHA\_1\_97EF7426BBB0353101D193BE057C38033EAF2D7A/ \| blip.xsb \| bottomLeft.xsb \| bottomRight.xsb \| cs.xsb \| dm.xsb \| embed.xsb \| href.xsb \| id.xsb \| link.xsb \| lo.xsb \| pict.xsb \| qs.xsb \| topLeft.xsb \| topRight.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attribute/URI\_SHA\_1\_A65E132ACCC7510C15EA9D978615CA3EC85609F6/ \| Ignorable.xsb \| MustUnderstand.xsb \| ProcessContent.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attribute/URI\_SHA\_1\_ABE917AAF495EB4A550C77CE1A1142372F5CAF0B/ \| restartNumberingAfterBreak.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attribute/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aoffice/ \| allowincell.xsb \| allowoverlap.xsb \| althref.xsb \| borderbottomcolor.xsb \| borderleftcolor.xsb \| borderrightcolor.xsb \| bordertopcolor.xsb \| bullet.xsb \| button.xsb \| bwmode.xsb \| bwnormal.xsb \| bwpure.xsb \| clip.xsb \| cliptowrap.xsb \| connectangles.xsb \| connectlocs.xsb \| connectortype.xsb \| connecttype.xsb \| detectmouseclick.xsb \| dgmlayout.xsb \| dgmlayoutmru.xsb \| dgmnodekind.xsb \| doubleclicknotify.xsb \| extrusionok.xsb \| forcedash.xsb \| gfxdata.xsb \| hr.xsb \| hralign.xsb \| href.xsb \| hrnoshade.xsb \| hrpct.xsb \| hrstd.xsb \| insetmode.xsb \| master.xsb \| movie.xsb \| ole.xsb \| oleicon.xsb \| oleid.xsb \| oned.xsb \| opacity2.xsb \| preferrelative.xsb \| regroupid.xsb \| relid.xsb \| singleclick.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attribute/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aoffice/ \| spid.xsb \| spt.xsb \| tablelimits.xsb \| tableproperties.xsb \| targetscreensize.xsb \| title.xsb \| userdrawn.xsb \| userhidden.xsb \| wrapcoords.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attributegroup/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| AG\_5FPassword.xsb \| AG\_5FSectPrAttributes.xsb \| AG\_5FTransitionalPassword.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attributegroup/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| AG\_5FAutoFormat.xsb \| AG\_5FRevData.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attributegroup/URI\_SHA\_1\_840C460503941F8CFB82BEE2733EDA000FE70AD8/ \| AG\_5FParids.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attributegroup/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| AG\_5FBlob.xsb \| AG\_5FLocking.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attributegroup/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| AG\_5FChildSlide.xsb \| AG\_5FOle.xsb \| AG\_5FTLBuild.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attributegroup/URI\_SHA\_1\_F21916F780C9134594597370F6699CF6386D205F/ \| AG\_5FConstraintAttributes.xsb \| AG\_5FConstraintRefAttributes.xsb \| AG\_5FIteratorAttributes.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/attributegroup/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Avml/ \| AG\_5FAdj.xsb \| AG\_5FAllCoreAttributes.xsb \| AG\_5FAllShapeAttributes.xsb \| AG\_5FChromakey.xsb \| AG\_5FCoreAttributes.xsb \| AG\_5FExt.xsb \| AG\_5FFill.xsb \| AG\_5FId.xsb \| AG\_5FImageAttributes.xsb \| AG\_5FOfficeCoreAttributes.xsb \| AG\_5FOfficeShapeAttributes.xsb \| AG\_5FPath.xsb \| AG\_5FShapeAttributes.xsb \| AG\_5FStrokeAttributes.xsb \| AG\_5FStyle.xsb \| AG\_5FType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_1229D05FFE69BE6EDF447C33B5BEA84F9337F8E8/ \| chart.xsb \| chartSpace.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| comments.xsb \| document.xsb \| endnotes.xsb \| fonts.xsb \| footnotes.xsb \| ftr.xsb \| glossaryDocument.xsb \| hdr.xsb \| numbering.xsb \| recipients.xsb \| settings.xsb \| styles.xsb \| txbxContent.xsb \| webSettings.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_21AE78311217243493C959E7BC6804B99F72443F/ \| Relationship.xsb \| Relationships.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_21E55976FC744A04B45A6F07A2B808D12BB559D1/ \| RelationshipReference.xsb \| RelationshipsGroupReference.xsb \| SignatureTime.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_3F1B39D59FC2E95968148B4F8EDE62CCC507A6FC/ \| Comments.xsb \| DataConnections.xsb \| DataRecordSets.xsb \| Extensions.xsb \| MasterContents.xsb \| Masters.xsb \| PageContents.xsb \| Pages.xsb \| VisioDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_49495484AA854302D08892401F85FCED20A7BD90/ \| from.xsb \| to.xsb \| wsDr.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_525852A6309B3D2A27787B1A7C2D04619A20B7F1/ \| array.xsb \| blob.xsb \| bool.xsb \| bstr.xsb \| clsid.xsb \| cy.xsb \| date.xsb \| decimal.xsb \| empty.xsb \| error.xsb \| filetime.xsb \| i1.xsb \| i2.xsb \| i4.xsb \| i8.xsb \| int.xsb \| lpstr.xsb \| lpwstr.xsb \| null.xsb \| oblob.xsb \| ostorage.xsb \| ostream.xsb \| r4.xsb \| r8.xsb \| storage.xsb \| stream.xsb \| ui1.xsb \| ui2.xsb \| ui4.xsb \| ui8.xsb \| uint.xsb \| variant.xsb \| vector.xsb \| vstream.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_557A6E26821E70DDDD5059B7A94657AA9AA6F8ED/ \| Properties.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_58B179B77080FCA9ECD7715B929FA131600E2D0E/ \| datastoreItem.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_5A02501B3DC2518DED64C496E0EBBD7AF1D280E1/ \| ThreadedComments.xsb \| personList.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_5EFC25B18958CA665491F7BD74832D9A9691CCBF/ \| mathPr.xsb \| oMath.xsb \| oMathPara.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| chart.xsb \| chartSpace.xsb \| userShapes.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| MapInfo.xsb \| calcChain.xsb \| chartsheet.xsb \| comments.xsb \| connections.xsb \| dialogsheet.xsb \| externalLink.xsb \| headers.xsb \| metadata.xsb \| pivotCacheDefinition.xsb \| pivotCacheRecords.xsb \| pivotTableDefinition.xsb \| queryTable.xsb \| revisions.xsb \| singleXmlCells.xsb \| sst.xsb \| styleSheet.xsb \| table.xsb \| users.xsb \| volTypes.xsb \| workbook.xsb \| worksheet.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_684A05BC682D945E123E8592D8AFCAE5025794C2/ \| additionalCharacteristics.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_840C460503941F8CFB82BEE2733EDA000FE70AD8/ \| checkbox.xsb \| conflictMode.xsb \| customXmlConflictDelRangeEnd.xsb \| customXmlConflictDelRangeStart.xsb \| customXmlConflictInsRangeEnd.xsb \| customXmlConflictInsRangeStart.xsb \| defaultImageDpi.xsb \| discardImageEditingData.xsb \| docId.xsb \| entityPicker.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_A456335FE27DE6D6629CAA77489C5BB9DB732798/ \| autoCat.xsb \| categoryFilterExceptions.xsb \| datalabelsRange.xsb \| dlblFieldTable.xsb \| filteredAreaSeries.xsb \| filteredBarSeries.xsb \| filteredBubbleSeries.xsb \| filteredCategoryTitle.xsb \| filteredLineSeries.xsb \| filteredPieSeries.xsb \| filteredRadarSeries.xsb \| filteredScatterSeries.xsb \| filteredSeriesTitle.xsb \| filteredSurfaceSeries.xsb \| formulaRef.xsb \| fullRef.xsb \| layout.xsb \| leaderLines.xsb \| levelRef.xsb \| numFmt.xsb \| pivotSource.xsb \| showDataLabelsRange.xsb \| showLeaderLines.xsb \| spPr.xsb \| tx.xsb \| xForSave.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_A65E132ACCC7510C15EA9D978615CA3EC85609F6/ \| AlternateContent.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_A7F231EDC4AB602A5564B2DCCDEB3A9DBF76840A/ \| lockedCanvas.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_ABE917AAF495EB4A550C77CE1A1142372F5CAF0B/ \| appearance.xsb \| chartTrackingRefBased.xsb \| collapsed.xsb \| color.xsb \| commentsEx.xsb \| dataBinding.xsb \| docId.xsb \| footnoteColumns.xsb \| people.xsb \| repeatingSection.xsb \| repeatingSectionItem.xsb \| webExtensionCreated.xsb \| webExtensionLinked.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| blip.xsb \| graphic.xsb \| tbl.xsb \| tblStyleLst.xsb \| theme.xsb \| themeManager.xsb \| themeOverride.xsb \| videoFile.xsb · C7 跨目录清单 1/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| cmAuthorLst.xsb \| cmLst.xsb \| handoutMaster.xsb \| notes.xsb \| notesMaster.xsb \| oleObj.xsb \| presentation.xsb \| presentationPr.xsb \| sld.xsb \| sldLayout.xsb \| sldMaster.xsb \| sldSyncPr.xsb \| tagLst.xsb \| viewPr.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_C9C005F673B171B8BFB7F8303112C92FC2C8B7AA/ \| Sources.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_D0E3914A078773AB474224AE0AE04D6EEAC77A8F/ \| schemaLibrary.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_D349EE8F7DFB66A21C8C9F3F84142538B310F828/ \| dataModelExt.xsb \| drawing.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_E70A070947C9F7A694110D1EC51C3EDAD95AEC59/ \| anchor.xsb \| inline.xsb \| wgp.xsb \| wpc.xsb \| wsp.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_E87E5132FB5D3870B01207FBD5255E29C6C66759/ \| pic.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_F21916F780C9134594597370F6699CF6386D205F/ \| colorsDef.xsb \| colorsDefHdr.xsb \| colorsDefHdrLst.xsb \| dataModel.xsb \| layoutDef.xsb \| layoutDefHdr.xsb \| layoutDefHdrLst.xsb \| relIds.xsb \| styleDef.xsb \| styleDefHdr.xsb \| styleDefHdrLst.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/URI\_SHA\_1\_F68026A8DDD62B229CC03D90FA6AE0A61C96D7BE/ \| Properties.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/http\_3A\_2F\_2Fschemas\_2Emicrosoft\_2Ecom\_2Foffice\_2F2006\_2Fdigsig/ \| SignatureInfoV1.xsb \| SignatureInfoV2.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/http\_3A\_2F\_2Furi\_2Eetsi\_2Eorg\_2F01903\_2Fv1\_2E3\_2E2\_23/ \| AllDataObjectsTimeStamp.xsb \| Any.xsb \| ArchiveTimeStamp.xsb \| AttrAuthoritiesCertValues.xsb \| AttributeCertificateRefs.xsb \| AttributeRevocationRefs.xsb \| AttributeRevocationValues.xsb \| CertificateValues.xsb \| CommitmentTypeIndication.xsb \| CompleteCertificateRefs.xsb \| CompleteRevocationRefs.xsb \| CounterSignature.xsb \| DataObjectFormat.xsb \| EncapsulatedPKIData.xsb \| Include.xsb \| IndividualDataObjectsTimeStamp.xsb \| ObjectIdentifier.xsb \| OtherTimeStamp.xsb \| QualifyingProperties.xsb \| QualifyingPropertiesReference.xsb \| ReferenceInfo.xsb \| RefsOnlyTimeStamp.xsb \| RevocationValues.xsb \| SPURI.xsb \| SPUserNotice.xsb \| SigAndRefsTimeStamp.xsb \| SignaturePolicyIdentifier.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/http\_3A\_2F\_2Furi\_2Eetsi\_2Eorg\_2F01903\_2Fv1\_2E3\_2E2\_23/ \| SignatureProductionPlace.xsb \| SignatureTimeStamp.xsb \| SignedDataObjectProperties.xsb \| SignedProperties.xsb \| SignedSignatureProperties.xsb \| SignerRole.xsb \| SigningCertificate.xsb \| SigningTime.xsb \| UnsignedDataObjectProperties.xsb \| UnsignedProperties.xsb \| UnsignedSignatureProperties.xsb \| XAdESTimeStamp.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/http\_3A\_2F\_2Furi\_2Eetsi\_2Eorg\_2F01903\_2Fv1\_2E4\_2E1\_23/ \| ArchiveTimeStamp.xsb \| TimeStampValidationData.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2000\_2F09\_2Fxmldsig\_23/ \| CanonicalizationMethod.xsb \| DSAKeyValue.xsb \| DigestMethod.xsb \| DigestValue.xsb \| KeyInfo.xsb \| KeyName.xsb \| KeyValue.xsb \| Manifest.xsb \| MgmtData.xsb \| Object.xsb \| PGPData.xsb \| RSAKeyValue.xsb \| Reference.xsb \| RetrievalMethod.xsb \| SPKIData.xsb \| Signature.xsb \| SignatureMethod.xsb \| SignatureProperties.xsb \| SignatureProperty.xsb \| SignatureValue.xsb \| SignedInfo.xsb \| Transform.xsb \| Transforms.xsb \| X509Data.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aexcel/ \| ClientData.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aoffice/ \| OLEObject.xsb \| bottom.xsb \| callout.xsb \| clippath.xsb \| column.xsb \| complex.xsb \| diagram.xsb \| equationxml.xsb \| extrusion.xsb \| fill.xsb \| ink.xsb \| left.xsb \| lock.xsb \| right.xsb \| shapedefaults.xsb \| shapelayout.xsb \| signatureline.xsb \| skew.xsb \| top.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Apowerpoint/ \| iscomment.xsb \| textdata.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aword/ \| anchorlock.xsb \| borderbottom.xsb \| borderleft.xsb \| borderright.xsb \| bordertop.xsb \| wrap.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Avml/ \| arc.xsb \| background.xsb \| curve.xsb \| fill.xsb \| formulas.xsb \| group.xsb \| handles.xsb \| image.xsb \| imagedata.xsb \| line.xsb \| oval.xsb \| path.xsb \| polyline.xsb \| rect.xsb \| roundrect.xsb \| shadow.xsb \| shape.xsb \| shapetype.xsb \| stroke.xsb \| textbox.xsb \| textpath.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/element/urn\_3Aschemas\_2Dpoi\_2Dapache\_2Dorg\_3Avmldrawing/ \| xml.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/compatibility/ \| AlternateContentDocument.xsb \| IgnorableAttribute.xsb \| MustUnderstandAttribute.xsb \| ProcessContentAttribute.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/compatibility/AlternateContentDocument/ \| AlternateContent.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/compatibility/AlternateContentDocument/AlternateContent/ \| Choice.xsb \| Fallback.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2008/diagram/ \| CTDataModelExtBlock.xsb \| CTDrawing.xsb \| CTGroupShape.xsb \| CTGroupShapeNonVisual.xsb \| CTShape.xsb \| CTShapeNonVisual.xsb \| DataModelExtDocument.xsb \| DrawingDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2012/chart/ \| AutoCatDocument.xsb \| CTCategoryFilterException.xsb \| CTCategoryFilterExceptions.xsb \| CTDataLabelFieldTable.xsb \| CTDataLabelFieldTableEntry.xsb \| CTFilteredAreaSer.xsb \| CTFilteredBarSer.xsb \| CTFilteredBubbleSer.xsb \| CTFilteredCategoryTitle.xsb \| CTFilteredLineSer.xsb \| CTFilteredPieSer.xsb \| CTFilteredRadarSer.xsb \| CTFilteredScatterSer.xsb \| CTFilteredSeriesTitle.xsb \| CTFilteredSurfaceSer.xsb \| CTFormulaRef.xsb \| CTFullRef.xsb \| CTLevelRef.xsb \| CTSeriesDataLabelsRange.xsb \| CategoryFilterExceptionsDocument.xsb \| DatalabelsRangeDocument.xsb \| DlblFieldTableDocument.xsb \| FilteredAreaSeriesDocument.xsb \| FilteredBarSeriesDocument.xsb \| FilteredBubbleSeriesDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2012/chart/ \| FilteredCategoryTitleDocument.xsb \| FilteredLineSeriesDocument.xsb \| FilteredPieSeriesDocument.xsb \| FilteredRadarSeriesDocument.xsb \| FilteredScatterSeriesDocument.xsb \| FilteredSeriesTitleDocument.xsb \| FilteredSurfaceSeriesDocument.xsb \| FormulaRefDocument.xsb \| FullRefDocument.xsb \| LayoutDocument.xsb \| LeaderLinesDocument.xsb \| LevelRefDocument.xsb \| NumFmtDocument.xsb \| PivotSourceDocument.xsb \| ShowDataLabelsRangeDocument.xsb \| ShowLeaderLinesDocument.xsb \| SpPrDocument.xsb \| TxDocument.xsb \| XForSaveDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2014/chartex/ \| CTAddress.xsb \| CTAggregation.xsb \| CTAxis.xsb \| CTAxisTitle.xsb \| CTAxisUnits.xsb \| CTAxisUnitsLabel.xsb \| CTBinning.xsb \| CTCategoryAxisScaling.xsb \| CTChart.xsb \| CTChartData.xsb \| CTChartSpace.xsb \| CTChartTitle.xsb \| CTClear.xsb \| CTCopyrights.xsb \| CTData.xsb \| CTDataId.xsb \| CTDataLabel.xsb \| CTDataLabelHidden.xsb \| CTDataLabelVisibilities.xsb \| CTDataLabels.xsb \| CTDataPoint.xsb \| CTExtension.xsb \| CTExtensionList.xsb \| CTExternalData.xsb \| CTExtremeValueColorPosition.xsb \| CTFormatOverride.xsb \| CTFormatOverrides.xsb \| CTFormula.xsb \| CTGeoCache.xsb \| CTGeoChildEntities.xsb \| CTGeoChildEntitiesQuery.xsb \| CTGeoChildEntitiesQueryResult.xsb \| CTGeoChildEntitiesQueryResults.xsb · C7 跨目录清单 2/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2014/chartex/ \| CTGeoChildTypes.xsb \| CTGeoData.xsb \| CTGeoDataEntityQuery.xsb \| CTGeoDataEntityQueryResult.xsb \| CTGeoDataEntityQueryResults.xsb \| CTGeoDataPointQuery.xsb \| CTGeoDataPointToEntityQuery.xsb \| CTGeoDataPointToEntityQueryResult.xsb \| CTGeoDataPointToEntityQueryResults.xsb \| CTGeoEntity.xsb \| CTGeoHierarchyEntity.xsb \| CTGeoLocation.xsb \| CTGeoLocationQuery.xsb \| CTGeoLocationQueryResult.xsb \| CTGeoLocationQueryResults.xsb \| CTGeoLocations.xsb \| CTGeoParentEntitiesQuery.xsb \| CTGeoParentEntitiesQueryResult.xsb \| CTGeoParentEntitiesQueryResults.xsb \| CTGeoParentEntity.xsb \| CTGeoPolygon.xsb \| CTGeoPolygons.xsb \| CTGeography.xsb \| CTGridlines.xsb \| CTHeaderFooter.xsb \| CTLegend.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2014/chartex/ \| CTNumberColorPosition.xsb \| CTNumberFormat.xsb \| CTNumericDimension.xsb \| CTNumericLevel.xsb \| CTNumericValue.xsb \| CTPageMargins.xsb \| CTPageSetup.xsb \| CTParentLabelLayout.xsb \| CTPercentageColorPosition.xsb \| CTPlotArea.xsb \| CTPlotAreaRegion.xsb \| CTPlotSurface.xsb \| CTPrintSettings.xsb \| CTRegionLabelLayout.xsb \| CTRelId.xsb \| CTSeries.xsb \| CTSeriesElementVisibilities.xsb \| CTSeriesLayoutProperties.xsb \| CTStatistics.xsb \| CTStringDimension.xsb \| CTStringLevel.xsb \| CTStringValue.xsb \| CTSubtotalIndex.xsb \| CTSubtotals.xsb \| CTText.xsb \| CTTextData.xsb \| CTTickLabels.xsb \| CTTickMarks.xsb \| CTValueAxisScaling.xsb \| CTValueColorEndPosition.xsb \| CTValueColorMiddlePosition.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2014/chartex/ \| CTValueColorPositions.xsb \| CTValueColors.xsb \| ChartDocument.xsb \| ChartSpaceDocument.xsb \| STAxisId.xsb \| STAxisUnit.xsb \| STDataId.xsb \| STDataLabelPos.xsb \| STDoubleOrAutomatic.xsb \| STEntityType.xsb \| STFormulaDirection.xsb \| STGapWidthRatio.xsb \| STGeoMappingLevel.xsb \| STGeoProjectionType.xsb \| STIntervalClosedSide.xsb \| STNumericDimensionType.xsb \| STPageOrientation.xsb \| STParentLabelLayout.xsb \| STPosAlign.xsb \| STQuartileMethod.xsb \| STRegionLabelLayout.xsb \| STSeriesLayout.xsb \| STSidePos.xsb \| STStringDimensionType.xsb \| STTickMarksType.xsb \| STValueAxisUnit.xsb \| STValueColorPositionCount.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2014/chartex/STDoubleOrAutomatic/ \| Member.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2014/chartex/STGapWidthRatio/ \| Member.xsb \| Member2.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/drawing/x2014/chartex/STValueAxisUnit/ \| Member.xsb \| Member2.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/excel/ \| CTClientData.xsb \| ClientDataDocument.xsb \| STCF.xsb \| STObjectType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/office/ \| AllowincellAttribute.xsb \| AllowoverlapAttribute.xsb \| AlthrefAttribute.xsb \| BorderbottomcolorAttribute.xsb \| BorderleftcolorAttribute.xsb \| BorderrightcolorAttribute.xsb \| BordertopcolorAttribute.xsb \| BottomDocument.xsb \| BulletAttribute.xsb \| ButtonAttribute.xsb \| BwmodeAttribute.xsb \| BwnormalAttribute.xsb \| BwpureAttribute.xsb \| CTCallout.xsb \| CTClipPath.xsb \| CTColorMenu.xsb \| CTColorMru.xsb \| CTComplex.xsb \| CTDiagram.xsb \| CTEntry.xsb \| CTEquationXml.xsb \| CTExtrusion.xsb \| CTFill.xsb \| CTIdMap.xsb \| CTInk.xsb \| CTLock.xsb \| CTOLEObject.xsb \| CTProxy.xsb \| CTR.xsb \| CTRegroupTable.xsb \| CTRelation.xsb \| CTRelationTable.xsb \| CTRules.xsb \| CTShapeDefaults.xsb \| CTShapeLayout.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/office/ \| CTSignatureLine.xsb \| CTSkew.xsb \| CTStrokeChild.xsb \| CalloutDocument.xsb \| ClipAttribute.xsb \| ClippathDocument.xsb \| CliptowrapAttribute.xsb \| ColumnDocument.xsb \| ComplexDocument.xsb \| ConnectanglesAttribute.xsb \| ConnectlocsAttribute.xsb \| ConnectortypeAttribute.xsb \| ConnecttypeAttribute.xsb \| DetectmouseclickAttribute.xsb \| DgmlayoutAttribute.xsb \| DgmlayoutmruAttribute.xsb \| DgmnodekindAttribute.xsb \| DiagramDocument.xsb \| DoubleclicknotifyAttribute.xsb \| EquationxmlDocument.xsb \| ExtrusionDocument.xsb \| ExtrusionokAttribute.xsb \| FillDocument.xsb \| ForcedashAttribute.xsb \| GfxdataAttribute.xsb \| HrAttribute.xsb \| HralignAttribute.xsb \| HrefAttribute.xsb \| HrnoshadeAttribute.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/office/ \| HrpctAttribute.xsb \| HrstdAttribute.xsb \| InkDocument.xsb \| InsetmodeAttribute.xsb \| LeftDocument.xsb \| LockDocument.xsb \| MasterAttribute.xsb \| MovieAttribute.xsb \| OLEObjectDocument.xsb \| OleAttribute.xsb \| OleiconAttribute.xsb \| OleidAttribute.xsb \| OnedAttribute.xsb \| Opacity2Attribute.xsb \| PreferrelativeAttribute.xsb \| RegroupidAttribute.xsb \| RelidAttribute.xsb \| RightDocument.xsb \| STAlternateMathContentType.xsb \| STAngle.xsb \| STBWMode.xsb \| STCalloutDrop.xsb \| STCalloutPlacement.xsb \| STColorMode.xsb \| STConnectType.xsb \| STConnectorType.xsb \| STContentType.xsb \| STDiagramLayout.xsb \| STExtrusionPlane.xsb \| STExtrusionRender.xsb \| STExtrusionType.xsb \| STFillType.xsb \| STHow.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/office/ \| STHrAlign.xsb \| STInsetMode.xsb \| STOLEDrawAspect.xsb \| STOLELinkType.xsb \| STOLEType.xsb \| STOLEUpdateMode.xsb \| STRType.xsb \| STScreenSize.xsb \| ShapedefaultsDocument.xsb \| ShapelayoutDocument.xsb \| SignaturelineDocument.xsb \| SingleclickAttribute.xsb \| SkewDocument.xsb \| SpidAttribute.xsb \| SptAttribute.xsb \| TablelimitsAttribute.xsb \| TablepropertiesAttribute.xsb \| TargetscreensizeAttribute.xsb \| TitleAttribute.xsb \| TopDocument.xsb \| UserdrawnAttribute.xsb \| UserhiddenAttribute.xsb \| WrapcoordsAttribute.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/powerpoint/ \| CTEmpty.xsb \| CTRel.xsb \| IscommentDocument.xsb \| TextdataDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/spreadsheetml/x2018/threadedcomments/ \| CTMention.xsb \| CTPerson.xsb \| CTPersonList.xsb \| CTThreadedComment.xsb \| CTThreadedCommentMentions.xsb \| CTThreadedComments.xsb \| PersonListDocument.xsb \| ThreadedCommentsDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/spreadsheetml/x2020/threadedcomments2/ \| CTCommentHyperlink.xsb \| CTThreadedComments2Ext.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/visio/x2012/main/ \| AttachedToolbarsType.xsb \| AuthorEntryType.xsb \| AuthorListType.xsb \| AutoLinkComparisonType.xsb \| CellDefType.xsb \| CellType.xsb \| ColorEntryType.xsb \| ColorsType.xsb \| CommentEntryType.xsb \| CommentListType.xsb \| CommentsDocument.xsb \| CommentsType.xsb \| ConnectType.xsb \| ConnectsType.xsb \| CpType.xsb \| CustomMenusFileType.xsb \| CustomToolbarsFileType.xsb \| DataColumnType.xsb \| DataColumnsType.xsb \| DataConnectionType.xsb \| DataConnectionsDocument.xsb \| DataConnectionsType.xsb \| DataRecordSetType.xsb \| DataRecordSetsDocument.xsb \| DataRecordSetsType.xsb \| DataType.xsb \| DocumentSettingsType.xsb \| DocumentSheetType.xsb \| DynamicGridEnabledType.xsb \| EventItemType.xsb \| EventListType.xsb · C7 跨目录清单 3/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/visio/x2012/main/ \| ExtensionsDocument.xsb \| ExtensionsType.xsb \| FaceNameType.xsb \| FaceNamesType.xsb \| FldType.xsb \| FooterCenterType.xsb \| FooterLeftType.xsb \| FooterMarginType.xsb \| FooterRightType.xsb \| ForeignDataType.xsb \| FunctionDefType.xsb \| GlueSettingsType.xsb \| HeaderCenterType.xsb \| HeaderFooterFontType.xsb \| HeaderFooterType.xsb \| HeaderLeftType.xsb \| HeaderMarginType.xsb \| HeaderRightType.xsb \| IconType.xsb \| MasterContentsDocument.xsb \| MasterShortcutType.xsb \| MasterType.xsb \| MastersDocument.xsb \| MastersType.xsb \| PageContentsDocument.xsb \| PageContentsType.xsb \| PageSheetType.xsb \| PageType.xsb \| PagesDocument.xsb \| PagesType.xsb \| PpType.xsb \| PrimaryKeyType.xsb \| ProtectBkgndsType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/visio/x2012/main/ \| ProtectMastersType.xsb \| ProtectShapesType.xsb \| ProtectStylesType.xsb \| PublishSettingsType.xsb \| PublishedPageType.xsb \| RefByType.xsb \| RefreshConflictType.xsb \| RefreshableDataType.xsb \| RelType.xsb \| RowDefType.xsb \| RowKeyValueType.xsb \| RowMapType.xsb \| RowType.xsb \| SectionDefType.xsb \| SectionType.xsb \| ShapeSheetType.xsb \| ShapesType.xsb \| SheetType.xsb \| SnapAngleType.xsb \| SnapAnglesType.xsb \| SnapExtensionsType.xsb \| SnapSettingsType.xsb \| StyleSheetType.xsb \| StyleSheetsType.xsb \| TextType.xsb \| TpType.xsb \| TriggerType.xsb \| VisioDocumentDocument1.xsb \| VisioDocumentType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/word/ \| AnchorlockDocument.xsb \| BorderbottomDocument.xsb \| BorderleftDocument.xsb \| BorderrightDocument.xsb \| BordertopDocument.xsb \| CTAnchorLock.xsb \| CTBorder.xsb \| CTWrap.xsb \| STBorderShadow.xsb \| STBorderType.xsb \| STHorizontalAnchor.xsb \| STVerticalAnchor.xsb \| STWrapSide.xsb \| STWrapType.xsb \| WrapDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/word/x2010/wordml/ \| AnchorIdAttribute.xsb \| CTBevel.xsb \| CTCamera.xsb \| CTColor.xsb \| CTDefaultImageDpi.xsb \| CTFillTextEffect.xsb \| CTGlow.xsb \| CTGradientFillProperties.xsb \| CTGradientStop.xsb \| CTGradientStopList.xsb \| CTLigatures.xsb \| CTLightRig.xsb \| CTLineJoinMiterProperties.xsb \| CTLinearShadeProperties.xsb \| CTLongHexNumber.xsb \| CTNumForm.xsb \| CTNumSpacing.xsb \| CTOnOff.xsb \| CTPathShadeProperties.xsb \| CTPercentage.xsb \| CTPositiveFixedPercentage.xsb \| CTPositivePercentage.xsb \| CTPresetLineDashProperties.xsb \| CTProps3D.xsb \| CTReflection.xsb \| CTRelativeRect.xsb \| CTSRgbColor.xsb \| CTScene3D.xsb \| CTSchemeColor.xsb \| CTSdtCheckbox.xsb \| CTSdtCheckboxSymbol.xsb \| CTShadow.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/word/x2010/wordml/ \| CTSolidColorFillProperties.xsb \| CTSphereCoords.xsb \| CTStyleSet.xsb \| CTStylisticSets.xsb \| CTTextOutlineEffect.xsb \| CheckboxDocument.xsb \| ConflictModeDocument.xsb \| CustomXmlConflictDelRangeEndDocument.xsb \| CustomXmlConflictDelRangeStartDocument.xsb \| CustomXmlConflictInsRangeEndDocument.xsb \| CustomXmlConflictInsRangeStartDocument.xsb \| DefaultImageDpiDocument.xsb \| DiscardImageEditingDataDocument.xsb \| DocIdDocument.xsb \| EntityPickerDocument.xsb \| NoSpellErrAttribute.xsb \| STBevelPresetType.xsb \| STCompoundLine.xsb \| STLigatures.xsb \| STLightRigDirection.xsb \| STLightRigType.xsb \| STLineCap.xsb \| STNumForm.xsb \| STNumSpacing.xsb \| STOnOff.xsb \| STPathShadeType.xsb \| STPenAlignment.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/word/x2010/wordml/ \| STPresetCameraType.xsb \| STPresetLineDashVal.xsb \| STPresetMaterialType.xsb \| STRectAlignment.xsb \| STSchemeColorVal.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/word/x2012/wordml/ \| AppearanceDocument.xsb \| CTCommentEx.xsb \| CTCommentsEx.xsb \| CTGuid.xsb \| CTPeople.xsb \| CTPerson.xsb \| CTPresenceInfo.xsb \| CTSdtAppearance.xsb \| CTSdtRepeatedSection.xsb \| ChartTrackingRefBasedDocument.xsb \| CollapsedDocument.xsb \| ColorDocument.xsb \| CommentsExDocument.xsb \| DataBindingDocument.xsb \| DocIdDocument.xsb \| FootnoteColumnsDocument.xsb \| PeopleDocument.xsb \| RepeatingSectionDocument.xsb \| RepeatingSectionItemDocument.xsb \| RestartNumberingAfterBreakAttribute.xsb \| STSdtAppearance.xsb \| WebExtensionCreatedDocument.xsb \| WebExtensionLinkedDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/office/x2006/digsig/ \| CTSignatureInfoV1.xsb \| CTSignatureInfoV2.xsb \| STPositiveInteger.xsb \| STSignatureComments.xsb \| STSignatureProviderUrl.xsb \| STSignatureText.xsb \| STSignatureType.xsb \| STUniqueIdentifierWithBraces.xsb \| STVersion.xsb \| SignatureInfoV1Document.xsb \| SignatureInfoV2Document.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/vml/ \| ArcDocument.xsb \| BackgroundDocument.xsb \| CTArc.xsb \| CTBackground.xsb \| CTCurve.xsb \| CTF.xsb \| CTFill.xsb \| CTFormulas.xsb \| CTGroup.xsb \| CTH.xsb \| CTHandles.xsb \| CTImage.xsb \| CTImageData.xsb \| CTLine.xsb \| CTOval.xsb \| CTPath.xsb \| CTPolyLine.xsb \| CTRect.xsb \| CTRoundRect.xsb \| CTShadow.xsb \| CTShape.xsb \| CTShapetype.xsb \| CTStroke.xsb \| CTTextPath.xsb \| CTTextbox.xsb \| CurveDocument.xsb \| FillDocument.xsb \| FormulasDocument.xsb \| GroupDocument.xsb \| HandlesDocument.xsb \| ImageDocument.xsb \| ImagedataDocument.xsb \| LineDocument.xsb \| OvalDocument.xsb \| PathDocument.xsb \| PolylineDocument.xsb \| RectDocument.xsb \| RoundrectDocument.xsb \| STEditAs.xsb \| STExt.xsb \| STFillMethod.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/com/microsoft/schemas/vml/ \| STFillType.xsb \| STImageAspect.xsb \| STShadowType.xsb \| STStrokeArrowLength.xsb \| STStrokeArrowType.xsb \| STStrokeArrowWidth.xsb \| STStrokeEndCap.xsb \| STStrokeJoinStyle.xsb \| STStrokeLineStyle.xsb \| ShadowDocument.xsb \| ShapeDocument.xsb \| ShapetypeDocument.xsb \| StrokeDocument.xsb \| TextboxDocument.xsb \| TextpathDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/apache/poi/schemas/vmldrawing/ \| CTXML.xsb \| XmlDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/etsi/uri/x01903/v13/ \| AllDataObjectsTimeStampDocument.xsb \| AnyDocument.xsb \| AnyType.xsb \| ArchiveTimeStampDocument.xsb \| AttrAuthoritiesCertValuesDocument.xsb \| AttributeCertificateRefsDocument.xsb \| AttributeRevocationRefsDocument.xsb \| AttributeRevocationValuesDocument.xsb \| CRLIdentifierType.xsb \| CRLRefType.xsb \| CRLRefsType.xsb \| CRLValuesType.xsb \| CertIDListType.xsb \| CertIDType.xsb \| CertificateValuesDocument.xsb \| CertificateValuesType.xsb \| CertifiedRolesListType.xsb \| ClaimedRolesListType.xsb \| CommitmentTypeIndicationDocument.xsb \| CommitmentTypeIndicationType.xsb \| CommitmentTypeQualifiersListType.xsb \| CompleteCertificateRefsDocument.xsb \| CompleteCertificateRefsType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/etsi/uri/x01903/v13/ \| CompleteRevocationRefsDocument.xsb \| CompleteRevocationRefsType.xsb \| CounterSignatureDocument.xsb \| CounterSignatureType.xsb \| DataObjectFormatDocument.xsb \| DataObjectFormatType.xsb \| DigestAlgAndValueType.xsb \| DocumentationReferencesType.xsb \| EncapsulatedPKIDataDocument.xsb \| EncapsulatedPKIDataType.xsb \| GenericTimeStampType.xsb \| IdentifierType.xsb \| IncludeDocument.xsb \| IncludeType.xsb \| IndividualDataObjectsTimeStampDocument.xsb \| IntegerListType.xsb \| NoticeReferenceType.xsb \| OCSPIdentifierType.xsb \| OCSPRefType.xsb \| OCSPRefsType.xsb \| OCSPValuesType.xsb \| ObjectIdentifierDocument.xsb \| ObjectIdentifierType.xsb \| OtherCertStatusRefsType.xsb \| OtherCertStatusValuesType.xsb · C7 跨目录清单 4/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/etsi/uri/x01903/v13/ \| OtherTimeStampDocument.xsb \| OtherTimeStampType.xsb \| QualifierType.xsb \| QualifyingPropertiesDocument.xsb \| QualifyingPropertiesReferenceDocument.xsb \| QualifyingPropertiesReferenceType.xsb \| QualifyingPropertiesType.xsb \| ReferenceInfoDocument.xsb \| ReferenceInfoType.xsb \| RefsOnlyTimeStampDocument.xsb \| ResponderIDType.xsb \| RevocationValuesDocument.xsb \| RevocationValuesType.xsb \| SPURIDocument.xsb \| SPUserNoticeDocument.xsb \| SPUserNoticeType.xsb \| SigAndRefsTimeStampDocument.xsb \| SigPolicyQualifiersListType.xsb \| SignaturePolicyIdType.xsb \| SignaturePolicyIdentifierDocument.xsb \| SignaturePolicyIdentifierType.xsb \| SignatureProductionPlaceDocument.xsb \| SignatureProductionPlaceType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/etsi/uri/x01903/v13/ \| SignatureTimeStampDocument.xsb \| SignedDataObjectPropertiesDocument.xsb \| SignedDataObjectPropertiesType.xsb \| SignedPropertiesDocument.xsb \| SignedPropertiesType.xsb \| SignedSignaturePropertiesDocument.xsb \| SignedSignaturePropertiesType.xsb \| SignerRoleDocument.xsb \| SignerRoleType.xsb \| SigningCertificateDocument.xsb \| SigningTimeDocument.xsb \| UnsignedDataObjectPropertiesDocument.xsb \| UnsignedDataObjectPropertiesType.xsb \| UnsignedPropertiesDocument.xsb \| UnsignedPropertiesType.xsb \| UnsignedSignaturePropertiesDocument.xsb \| UnsignedSignaturePropertiesType.xsb \| XAdESTimeStampDocument.xsb \| XAdESTimeStampType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/etsi/uri/x01903/v14/ \| ArchiveTimeStampDocument.xsb \| TimeStampValidationDataDocument.xsb \| ValidationDataType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/chart/ \| CTArea3DChart.xsb \| CTAreaChart.xsb \| CTAreaSer.xsb \| CTAxDataSource.xsb \| CTAxPos.xsb \| CTAxisUnit.xsb \| CTBandFmt.xsb \| CTBandFmts.xsb \| CTBar3DChart.xsb \| CTBarChart.xsb \| CTBarDir.xsb \| CTBarGrouping.xsb \| CTBarSer.xsb \| CTBoolean.xsb \| CTBubbleChart.xsb \| CTBubbleScale.xsb \| CTBubbleSer.xsb \| CTBuiltInUnit.xsb \| CTCatAx.xsb \| CTChart.xsb \| CTChartLines.xsb \| CTChartSpace.xsb \| CTCrossBetween.xsb \| CTCrosses.xsb \| CTCustSplit.xsb \| CTDLbl.xsb \| CTDLblPos.xsb \| CTDLbls.xsb \| CTDPt.xsb \| CTDTable.xsb \| CTDateAx.xsb \| CTDepthPercent.xsb \| CTDispBlanksAs.xsb \| CTDispUnits.xsb \| CTDispUnitsLbl.xsb \| CTDouble.xsb \| CTDoughnutChart.xsb \| CTErrBarType.xsb \| CTErrBars.xsb \| CTErrDir.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/chart/ \| CTErrValType.xsb \| CTExtension.xsb \| CTExtensionList.xsb \| CTExternalData.xsb \| CTFirstSliceAng.xsb \| CTGapAmount.xsb \| CTGrouping.xsb \| CTHPercent.xsb \| CTHeaderFooter.xsb \| CTHoleSize.xsb \| CTLayout.xsb \| CTLayoutMode.xsb \| CTLayoutTarget.xsb \| CTLblAlgn.xsb \| CTLblOffset.xsb \| CTLegend.xsb \| CTLegendEntry.xsb \| CTLegendPos.xsb \| CTLine3DChart.xsb \| CTLineChart.xsb \| CTLineSer.xsb \| CTLogBase.xsb \| CTLvl.xsb \| CTManualLayout.xsb \| CTMarker.xsb \| CTMarkerSize.xsb \| CTMarkerStyle.xsb \| CTMultiLvlStrData.xsb \| CTMultiLvlStrRef.xsb \| CTNumData.xsb \| CTNumDataSource.xsb \| CTNumFmt.xsb \| CTNumRef.xsb \| CTNumVal.xsb \| CTOfPieChart.xsb \| CTOfPieType.xsb \| CTOrder.xsb \| CTOrientation.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/chart/ \| CTOverlap.xsb \| CTPageMargins.xsb \| CTPageSetup.xsb \| CTPeriod.xsb \| CTPerspective.xsb \| CTPictureFormat.xsb \| CTPictureOptions.xsb \| CTPictureStackUnit.xsb \| CTPie3DChart.xsb \| CTPieChart.xsb \| CTPieSer.xsb \| CTPivotFmt.xsb \| CTPivotFmts.xsb \| CTPivotSource.xsb \| CTPlotArea.xsb \| CTPrintSettings.xsb \| CTProtection.xsb \| CTRadarChart.xsb \| CTRadarSer.xsb \| CTRadarStyle.xsb \| CTRelId.xsb \| CTRotX.xsb \| CTRotY.xsb \| CTScaling.xsb \| CTScatterChart.xsb \| CTScatterSer.xsb \| CTScatterStyle.xsb \| CTSecondPieSize.xsb \| CTSerAx.xsb \| CTSerTx.xsb \| CTShape.xsb \| CTSizeRepresents.xsb \| CTSkip.xsb \| CTSplitType.xsb \| CTStockChart.xsb \| CTStrData.xsb \| CTStrRef.xsb \| CTStrVal.xsb \| CTStyle.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/chart/ \| CTSurface.xsb \| CTSurface3DChart.xsb \| CTSurfaceChart.xsb \| CTSurfaceSer.xsb \| CTTextLanguageID.xsb \| CTThickness.xsb \| CTTickLblPos.xsb \| CTTickMark.xsb \| CTTimeUnit.xsb \| CTTitle.xsb \| CTTrendline.xsb \| CTTrendlineLbl.xsb \| CTTrendlineType.xsb \| CTTx.xsb \| CTUnsignedInt.xsb \| CTUpDownBar.xsb \| CTUpDownBars.xsb \| CTValAx.xsb \| CTView3D.xsb \| ChartDocument.xsb \| ChartSpaceDocument.xsb \| STAxPos.xsb \| STAxisUnit.xsb \| STBarDir.xsb \| STBarGrouping.xsb \| STBubbleScale.xsb \| STBubbleScalePercent.xsb \| STBubbleScaleUInt.xsb \| STBuiltInUnit.xsb \| STCrossBetween.xsb \| STCrosses.xsb \| STDLblPos.xsb \| STDepthPercent.xsb \| STDepthPercentUShort.xsb \| STDepthPercentWithSymbol.xsb \| STDispBlanksAs.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/chart/ \| STErrBarType.xsb \| STErrDir.xsb \| STErrValType.xsb \| STFirstSliceAng.xsb \| STGapAmount.xsb \| STGapAmountPercent.xsb \| STGapAmountUShort.xsb \| STGrouping.xsb \| STHPercent.xsb \| STHPercentUShort.xsb \| STHPercentWithSymbol.xsb \| STHoleSize.xsb \| STHoleSizePercent.xsb \| STHoleSizeUByte.xsb \| STLayoutMode.xsb \| STLayoutTarget.xsb \| STLblAlgn.xsb \| STLblOffset.xsb \| STLblOffsetPercent.xsb \| STLblOffsetUShort.xsb \| STLegendPos.xsb \| STLogBase.xsb \| STMarkerSize.xsb \| STMarkerStyle.xsb \| STOfPieType.xsb \| STOrder.xsb \| STOrientation.xsb \| STOverlap.xsb \| STOverlapByte.xsb \| STOverlapPercent.xsb \| STPageSetupOrientation.xsb \| STPeriod.xsb \| STPerspective.xsb \| STPictureFormat.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/chart/ \| STPictureStackUnit.xsb \| STRadarStyle.xsb \| STRotX.xsb \| STRotY.xsb \| STScatterStyle.xsb \| STSecondPieSize.xsb \| STSecondPieSizePercent.xsb \| STSecondPieSizeUShort.xsb \| STShape.xsb \| STSizeRepresents.xsb \| STSkip.xsb \| STSplitType.xsb \| STStyle.xsb \| STThickness.xsb \| STThicknessPercent.xsb \| STTickLblPos.xsb \| STTickMark.xsb \| STTimeUnit.xsb \| STTrendlineType.xsb \| UserShapesDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/chartDrawing/ \| CTAbsSizeAnchor.xsb \| CTConnector.xsb \| CTConnectorNonVisual.xsb \| CTDrawing.xsb \| CTGraphicFrame.xsb \| CTGraphicFrameNonVisual.xsb \| CTGroupShape.xsb \| CTGroupShapeNonVisual.xsb \| CTMarker.xsb \| CTPicture.xsb \| CTPictureNonVisual.xsb \| CTRelSizeAnchor.xsb \| CTShape.xsb \| CTShapeNonVisual.xsb \| STMarkerCoordinate.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/diagram/ \| CTAdj.xsb \| CTAdjLst.xsb \| CTAlgorithm.xsb \| CTAnimLvl.xsb \| CTAnimOne.xsb \| CTBulletEnabled.xsb \| CTCTCategories.xsb \| CTCTCategory.xsb \| CTCTDescription.xsb \| CTCTName.xsb \| CTCTStyleLabel.xsb \| CTCategories.xsb \| CTCategory.xsb \| CTChildMax.xsb \| CTChildPref.xsb \| CTChoose.xsb \| CTColorTransform.xsb \| CTColorTransformHeader.xsb \| CTColorTransformHeaderLst.xsb \| CTColors.xsb \| CTConstraint.xsb \| CTConstraints.xsb \| CTCxn.xsb \| CTCxnList.xsb \| CTDataModel.xsb \| CTDescription.xsb \| CTDiagramDefinition.xsb \| CTDiagramDefinitionHeader.xsb \| CTDiagramDefinitionHeaderLst.xsb \| CTDirection.xsb \| CTElemPropSet.xsb \| CTForEach.xsb \| CTHierBranchStyle.xsb \| CTLayoutNode.xsb · C7 跨目录清单 5/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/diagram/ \| CTLayoutVariablePropertySet.xsb \| CTName.xsb \| CTNumericRule.xsb \| CTOrgChart.xsb \| CTOtherwise.xsb \| CTParameter.xsb \| CTPresentationOf.xsb \| CTPt.xsb \| CTPtList.xsb \| CTRelIds.xsb \| CTResizeHandles.xsb \| CTRules.xsb \| CTSDCategories.xsb \| CTSDCategory.xsb \| CTSDDescription.xsb \| CTSDName.xsb \| CTSampleData.xsb \| CTShape.xsb \| CTStyleDefinition.xsb \| CTStyleDefinitionHeader.xsb \| CTStyleDefinitionHeaderLst.xsb \| CTStyleLabel.xsb \| CTTextProps.xsb \| CTWhen.xsb \| ColorsDefDocument.xsb \| ColorsDefHdrDocument.xsb \| ColorsDefHdrLstDocument.xsb \| DataModelDocument.xsb \| LayoutDefDocument.xsb \| LayoutDefHdrDocument.xsb \| LayoutDefHdrLstDocument.xsb \| RelIdsDocument.xsb \| STAlgorithmType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/diagram/ \| STAnimLvlStr.xsb \| STAnimOneStr.xsb \| STArrowheadStyle.xsb \| STAutoTextRotation.xsb \| STAxisType.xsb \| STAxisTypes.xsb \| STBendPoint.xsb \| STBoolOperator.xsb \| STBooleans.xsb \| STBreakpoint.xsb \| STCenterShapeMapping.xsb \| STChildAlignment.xsb \| STChildDirection.xsb \| STChildOrderType.xsb \| STClrAppMethod.xsb \| STConnectorDimension.xsb \| STConnectorPoint.xsb \| STConnectorRouting.xsb \| STConstraintRelationship.xsb \| STConstraintType.xsb \| STContinueDirection.xsb \| STCxnType.xsb \| STDiagramHorizontalAlignment.xsb \| STDiagramTextAlignment.xsb \| STDirection.xsb \| STElementType.xsb \| STElementTypes.xsb \| STFallbackDimension.xsb \| STFlowDirection.xsb \| STFunctionArgument.xsb \| STFunctionOperator.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/diagram/ \| STFunctionType.xsb \| STFunctionValue.xsb \| STGrowDirection.xsb \| STHierBranchStyle.xsb \| STHierarchyAlignment.xsb \| STHueDir.xsb \| STIndex1.xsb \| STInts.xsb \| STLayoutShapeType.xsb \| STLinearDirection.xsb \| STModelId.xsb \| STNodeCount.xsb \| STNodeHorizontalAlignment.xsb \| STNodeVerticalAlignment.xsb \| STOffset.xsb \| STOutputShapeType.xsb \| STParameterId.xsb \| STParameterVal.xsb \| STPrSetCustVal.xsb \| STPtType.xsb \| STPyramidAccentPosition.xsb \| STPyramidAccentTextMargin.xsb \| STResizeHandlesStr.xsb \| STRotationPath.xsb \| STSecondaryChildAlignment.xsb \| STSecondaryLinearDirection.xsb \| STStartingElement.xsb \| STTextAnchorHorizontal.xsb \| STTextAnchorVertical.xsb \| STTextBlockDirection.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/diagram/ \| STTextDirection.xsb \| STUnsignedInts.xsb \| STVariableType.xsb \| STVerticalAlignment.xsb \| StyleDefDocument.xsb \| StyleDefHdrDocument.xsb \| StyleDefHdrLstDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/lockedCanvas/ \| LockedCanvasDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| BlipDocument.xsb \| CTAdjPoint2D.xsb \| CTAdjustHandleList.xsb \| CTAlphaBiLevelEffect.xsb \| CTAlphaCeilingEffect.xsb \| CTAlphaFloorEffect.xsb \| CTAlphaInverseEffect.xsb \| CTAlphaModulateEffect.xsb \| CTAlphaModulateFixedEffect.xsb \| CTAlphaOutsetEffect.xsb \| CTAlphaReplaceEffect.xsb \| CTAngle.xsb \| CTAnimationChartBuildProperties.xsb \| CTAnimationChartElement.xsb \| CTAnimationDgmBuildProperties.xsb \| CTAnimationDgmElement.xsb \| CTAnimationElementChoice.xsb \| CTAnimationGraphicalObjectBuildProperties.xsb \| CTAudioCD.xsb \| CTAudioCDTime.xsb \| CTAudioFile.xsb \| CTBackdrop.xsb \| CTBackgroundFillStyleList.xsb \| CTBackgroundFormatting.xsb \| CTBaseStyles.xsb \| CTBaseStylesOverride.xsb \| CTBevel.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| CTBiLevelEffect.xsb \| CTBlendEffect.xsb \| CTBlip.xsb \| CTBlipFillProperties.xsb \| CTBlurEffect.xsb \| CTBoolean.xsb \| CTCamera.xsb \| CTCell3D.xsb \| CTClipboardStyleSheet.xsb \| CTColor.xsb \| CTColorChangeEffect.xsb \| CTColorMRU.xsb \| CTColorMapping.xsb \| CTColorMappingOverride.xsb \| CTColorReplaceEffect.xsb \| CTColorScheme.xsb \| CTColorSchemeAndMapping.xsb \| CTColorSchemeList.xsb \| CTComplementTransform.xsb \| CTConnection.xsb \| CTConnectionSite.xsb \| CTConnectionSiteList.xsb \| CTConnectorLocking.xsb \| CTContentPartLocking.xsb \| CTCustomColor.xsb \| CTCustomColorList.xsb \| CTCustomGeometry2D.xsb \| CTDashStop.xsb \| CTDashStopList.xsb \| CTDefaultShapeDefinition.xsb \| CTDuotoneEffect.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| CTEffectContainer.xsb \| CTEffectList.xsb \| CTEffectProperties.xsb \| CTEffectReference.xsb \| CTEffectStyleItem.xsb \| CTEffectStyleList.xsb \| CTEmbeddedWAVAudioFile.xsb \| CTEmptyElement.xsb \| CTFillEffect.xsb \| CTFillOverlayEffect.xsb \| CTFillProperties.xsb \| CTFillStyleList.xsb \| CTFixedPercentage.xsb \| CTFlatText.xsb \| CTFontCollection.xsb \| CTFontReference.xsb \| CTFontScheme.xsb \| CTGammaTransform.xsb \| CTGeomGuide.xsb \| CTGeomGuideList.xsb \| CTGeomRect.xsb \| CTGlowEffect.xsb \| CTGradientFillProperties.xsb \| CTGradientStop.xsb \| CTGradientStopList.xsb \| CTGraphicalObject.xsb \| CTGraphicalObjectData.xsb \| CTGraphicalObjectFrameLocking.xsb \| CTGrayscaleEffect.xsb \| CTGrayscaleTransform.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| CTGroupFillProperties.xsb \| CTGroupLocking.xsb \| CTGroupShapeProperties.xsb \| CTGroupTransform2D.xsb \| CTGvmlConnector.xsb \| CTGvmlConnectorNonVisual.xsb \| CTGvmlGraphicFrameNonVisual.xsb \| CTGvmlGraphicalObjectFrame.xsb \| CTGvmlGroupShape.xsb \| CTGvmlGroupShapeNonVisual.xsb \| CTGvmlPicture.xsb \| CTGvmlPictureNonVisual.xsb \| CTGvmlShape.xsb \| CTGvmlShapeNonVisual.xsb \| CTGvmlTextShape.xsb \| CTGvmlUseShapeRectangle.xsb \| CTHSLEffect.xsb \| CTHeaders.xsb \| CTHslColor.xsb \| CTHyperlink.xsb \| CTInnerShadowEffect.xsb \| CTInverseGammaTransform.xsb \| CTInverseTransform.xsb \| CTLightRig.xsb \| CTLineEndProperties.xsb \| CTLineJoinBevel.xsb \| CTLineJoinMiterProperties.xsb \| CTLineJoinRound.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| CTLineProperties.xsb \| CTLineStyleList.xsb \| CTLinearShadeProperties.xsb \| CTLuminanceEffect.xsb \| CTNoFillProperties.xsb \| CTNonVisualConnectorProperties.xsb \| CTNonVisualContentPartProperties.xsb \| CTNonVisualDrawingProps.xsb \| CTNonVisualDrawingShapeProps.xsb \| CTNonVisualGraphicFrameProperties.xsb \| CTNonVisualGroupDrawingShapeProps.xsb \| CTNonVisualPictureProperties.xsb \| CTObjectStyleDefaults.xsb \| CTOfficeArtExtension.xsb \| CTOfficeArtExtensionList.xsb \| CTOfficeStyleSheet.xsb \| CTOuterShadowEffect.xsb \| CTPath2D.xsb \| CTPath2DArcTo.xsb \| CTPath2DClose.xsb \| CTPath2DCubicBezierTo.xsb \| CTPath2DLineTo.xsb \| CTPath2DList.xsb \| CTPath2DMoveTo.xsb \| CTPath2DQuadBezierTo.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| CTPathShadeProperties.xsb \| CTPatternFillProperties.xsb \| CTPercentage.xsb \| CTPictureLocking.xsb \| CTPoint2D.xsb \| CTPoint3D.xsb \| CTPolarAdjustHandle.xsb \| CTPositiveFixedAngle.xsb \| CTPositiveFixedPercentage.xsb \| CTPositivePercentage.xsb \| CTPositiveSize2D.xsb \| CTPresetColor.xsb \| CTPresetGeometry2D.xsb \| CTPresetLineDashProperties.xsb \| CTPresetShadowEffect.xsb \| CTPresetTextShape.xsb \| CTQuickTimeFile.xsb \| CTRatio.xsb \| CTReflectionEffect.xsb \| CTRegularTextRun.xsb \| CTRelativeOffsetEffect.xsb \| CTRelativeRect.xsb \| CTSRgbColor.xsb \| CTScRgbColor.xsb \| CTScale2D.xsb \| CTScene3D.xsb \| CTSchemeColor.xsb \| CTShape3D.xsb \| CTShapeLocking.xsb \| CTShapeProperties.xsb \| CTShapeStyle.xsb · C7 跨目录清单 6/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| CTSoftEdgesEffect.xsb \| CTSolidColorFillProperties.xsb \| CTSphereCoords.xsb \| CTStretchInfoProperties.xsb \| CTStyleMatrix.xsb \| CTStyleMatrixReference.xsb \| CTSupplementalFont.xsb \| CTSystemColor.xsb \| CTTable.xsb \| CTTableBackgroundStyle.xsb \| CTTableCell.xsb \| CTTableCellBorderStyle.xsb \| CTTableCellProperties.xsb \| CTTableCol.xsb \| CTTableGrid.xsb \| CTTablePartStyle.xsb \| CTTableProperties.xsb \| CTTableRow.xsb \| CTTableStyle.xsb \| CTTableStyleCellStyle.xsb \| CTTableStyleList.xsb \| CTTableStyleTextStyle.xsb \| CTTextAutonumberBullet.xsb \| CTTextBlipBullet.xsb \| CTTextBody.xsb \| CTTextBodyProperties.xsb \| CTTextBulletColorFollowText.xsb \| CTTextBulletSizeFollowText.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| CTTextBulletSizePercent.xsb \| CTTextBulletSizePoint.xsb \| CTTextBulletTypefaceFollowText.xsb \| CTTextCharBullet.xsb \| CTTextCharacterProperties.xsb \| CTTextField.xsb \| CTTextFont.xsb \| CTTextLineBreak.xsb \| CTTextListStyle.xsb \| CTTextNoAutofit.xsb \| CTTextNoBullet.xsb \| CTTextNormalAutofit.xsb \| CTTextParagraph.xsb \| CTTextParagraphProperties.xsb \| CTTextShapeAutofit.xsb \| CTTextSpacing.xsb \| CTTextSpacingPercent.xsb \| CTTextSpacingPoint.xsb \| CTTextTabStop.xsb \| CTTextTabStopList.xsb \| CTTextUnderlineFillFollowText.xsb \| CTTextUnderlineFillGroupWrapper.xsb \| CTTextUnderlineLineFollowText.xsb \| CTThemeableLineStyle.xsb \| CTTileInfoProperties.xsb \| CTTintEffect.xsb \| CTTransform2D.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| CTTransformEffect.xsb \| CTVector3D.xsb \| CTVideoFile.xsb \| CTWholeE2OFormatting.xsb \| CTXYAdjustHandle.xsb \| GraphicDocument.xsb \| STAdjAngle.xsb \| STAdjCoordinate.xsb \| STAngle.xsb \| STAnimationBuildType.xsb \| STAnimationChartBuildType.xsb \| STAnimationChartOnlyBuildType.xsb \| STAnimationDgmBuildType.xsb \| STAnimationDgmOnlyBuildType.xsb \| STBevelPresetType.xsb \| STBlackWhiteMode.xsb \| STBlendMode.xsb \| STBlipCompression.xsb \| STChartBuildStep.xsb \| STColorSchemeIndex.xsb \| STCompoundLine.xsb \| STCoordinate.xsb \| STCoordinate32.xsb \| STCoordinate32Unqualified.xsb \| STCoordinateUnqualified.xsb \| STDgmBuildStep.xsb \| STDrawingElementId.xsb \| STEffectContainerType.xsb \| STFOVAngle.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| STFixedAngle.xsb \| STFixedPercentage.xsb \| STFixedPercentageDecimal.xsb \| STFontCollectionIndex.xsb \| STGeomGuideFormula.xsb \| STGeomGuideName.xsb \| STLightRigDirection.xsb \| STLightRigType.xsb \| STLineCap.xsb \| STLineEndLength.xsb \| STLineEndType.xsb \| STLineEndWidth.xsb \| STLineWidth.xsb \| STOnOffStyleType.xsb \| STPathFillMode.xsb \| STPathShadeType.xsb \| STPenAlignment.xsb \| STPercentage.xsb \| STPercentageDecimal.xsb \| STPitchFamily.xsb \| STPositiveCoordinate.xsb \| STPositiveCoordinate32.xsb \| STPositiveFixedAngle.xsb \| STPositiveFixedPercentage.xsb \| STPositiveFixedPercentageDecimal.xsb \| STPositivePercentage.xsb \| STPositivePercentageDecimal.xsb \| STPresetCameraType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| STPresetColorVal.xsb \| STPresetLineDashVal.xsb \| STPresetMaterialType.xsb \| STPresetPatternVal.xsb \| STPresetShadowVal.xsb \| STRectAlignment.xsb \| STSchemeColorVal.xsb \| STShapeID.xsb \| STShapeType.xsb \| STStyleMatrixColumnIndex.xsb \| STSystemColorVal.xsb \| STTextAlignType.xsb \| STTextAnchoringType.xsb \| STTextAutonumberScheme.xsb \| STTextBulletSize.xsb \| STTextBulletSizeDecimal.xsb \| STTextBulletSizePercent.xsb \| STTextBulletStartAtNum.xsb \| STTextCapsType.xsb \| STTextColumnCount.xsb \| STTextFontAlignType.xsb \| STTextFontScalePercent.xsb \| STTextFontScalePercentOrPercentString.xsb \| STTextFontSize.xsb \| STTextHorzOverflowType.xsb \| STTextIndent.xsb \| STTextIndentLevelType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/main/ \| STTextMargin.xsb \| STTextNonNegativePoint.xsb \| STTextPoint.xsb \| STTextPointUnqualified.xsb \| STTextShapeType.xsb \| STTextSpacingPercent.xsb \| STTextSpacingPercentOrPercentString.xsb \| STTextSpacingPoint.xsb \| STTextStrikeType.xsb \| STTextTabAlignType.xsb \| STTextTypeface.xsb \| STTextUnderlineType.xsb \| STTextVertOverflowType.xsb \| STTextVerticalType.xsb \| STTextWrappingType.xsb \| STTileFlipMode.xsb \| TblDocument.xsb \| TblStyleLstDocument.xsb \| ThemeDocument.xsb \| ThemeManagerDocument.xsb \| ThemeOverrideDocument.xsb \| VideoFileDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/picture/ \| CTPicture.xsb \| CTPictureNonVisual.xsb \| PicDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/spreadsheetDrawing/ \| CTAbsoluteAnchor.xsb \| CTAnchorClientData.xsb \| CTConnector.xsb \| CTConnectorNonVisual.xsb \| CTDrawing.xsb \| CTGraphicalObjectFrame.xsb \| CTGraphicalObjectFrameNonVisual.xsb \| CTGroupShape.xsb \| CTGroupShapeNonVisual.xsb \| CTMarker.xsb \| CTOneCellAnchor.xsb \| CTPicture.xsb \| CTPictureNonVisual.xsb \| CTRel.xsb \| CTShape.xsb \| CTShapeNonVisual.xsb \| CTTwoCellAnchor.xsb \| FromDocument.xsb \| STColID.xsb \| STEditAs.xsb \| STRowID.xsb \| ToDocument.xsb \| WsDrDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/drawingml/x2006/wordprocessingDrawing/ \| AnchorDocument.xsb \| CTAnchor.xsb \| CTEffectExtent.xsb \| CTGraphicFrame.xsb \| CTInline.xsb \| CTLinkedTextboxInformation.xsb \| CTPosH.xsb \| CTPosV.xsb \| CTTextboxInfo.xsb \| CTTxbxContent.xsb \| CTWordprocessingCanvas.xsb \| CTWordprocessingContentPart.xsb \| CTWordprocessingContentPartNonVisual.xsb \| CTWordprocessingGroup.xsb \| CTWordprocessingShape.xsb \| CTWrapNone.xsb \| CTWrapPath.xsb \| CTWrapSquare.xsb \| CTWrapThrough.xsb \| CTWrapTight.xsb \| CTWrapTopBottom.xsb \| InlineDocument.xsb \| STAlignH.xsb \| STAlignV.xsb \| STPositionOffset.xsb \| STRelFromH.xsb \| STRelFromV.xsb \| STWrapDistance.xsb \| STWrapText.xsb \| WgpDocument.xsb \| WpcDocument.xsb \| WspDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/bibliography/ \| CTAuthorType.xsb \| CTNameListType.xsb \| CTNameOrCorporateType.xsb \| CTNameType.xsb \| CTPersonType.xsb \| CTSourceType.xsb \| CTSources.xsb \| STSourceType.xsb \| SourcesDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/characteristics/ \| AdditionalCharacteristicsDocument.xsb \| CTAdditionalCharacteristics.xsb \| CTCharacteristic.xsb \| STRelation.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/customProperties/ \| CTProperties.xsb \| CTProperty.xsb \| PropertiesDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/customXml/ \| CTDatastoreItem.xsb \| CTDatastoreSchemaRef.xsb \| CTDatastoreSchemaRefs.xsb \| DatastoreItemDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/docPropsVTypes/ \| ArrayDocument.xsb \| BlobDocument.xsb \| BoolDocument.xsb \| BstrDocument.xsb \| CTArray.xsb \| CTEmpty.xsb \| CTNull.xsb \| CTVariant.xsb \| CTVector.xsb \| CTVstream.xsb \| ClsidDocument.xsb \| CyDocument.xsb \| DateDocument.xsb \| DecimalDocument.xsb \| EmptyDocument.xsb \| ErrorDocument.xsb \| FiletimeDocument.xsb \| I1Document.xsb \| I2Document.xsb \| I4Document.xsb \| I8Document.xsb \| IntDocument.xsb \| LpstrDocument.xsb \| LpwstrDocument.xsb \| NullDocument.xsb \| OblobDocument.xsb \| OstorageDocument.xsb \| OstreamDocument.xsb \| R4Document.xsb \| R8Document.xsb \| STArrayBaseType.xsb \| STCy.xsb \| STError.xsb \| STVectorBaseType.xsb \| StorageDocument.xsb \| StreamDocument.xsb \| Ui1Document.xsb \| Ui2Document.xsb · C7 跨目录清单 7/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/docPropsVTypes/ \| Ui4Document.xsb \| Ui8Document.xsb \| UintDocument.xsb \| VariantDocument.xsb \| VectorDocument.xsb \| VstreamDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/extendedProperties/ \| CTDigSigBlob.xsb \| CTProperties.xsb \| CTVectorLpstr.xsb \| CTVectorVariant.xsb \| PropertiesDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/math/ \| CTAcc.xsb \| CTAccPr.xsb \| CTBar.xsb \| CTBarPr.xsb \| CTBorderBox.xsb \| CTBorderBoxPr.xsb \| CTBox.xsb \| CTBoxPr.xsb \| CTBreakBin.xsb \| CTBreakBinSub.xsb \| CTChar.xsb \| CTCtrlPr.xsb \| CTD.xsb \| CTDPr.xsb \| CTEqArr.xsb \| CTEqArrPr.xsb \| CTF.xsb \| CTFPr.xsb \| CTFType.xsb \| CTFunc.xsb \| CTFuncPr.xsb \| CTGroupChr.xsb \| CTGroupChrPr.xsb \| CTInteger2.xsb \| CTInteger255.xsb \| CTLimLoc.xsb \| CTLimLow.xsb \| CTLimLowPr.xsb \| CTLimUpp.xsb \| CTLimUppPr.xsb \| CTM.xsb \| CTMC.xsb \| CTMCPr.xsb \| CTMCS.xsb \| CTMPr.xsb \| CTMR.xsb \| CTManualBreak.xsb \| CTMathPr.xsb \| CTNary.xsb \| CTNaryPr.xsb \| CTOMath.xsb \| CTOMathArg.xsb \| CTOMathArgPr.xsb \| CTOMathJc.xsb \| CTOMathPara.xsb \| CTOMathParaPr.xsb \| CTOnOff.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/math/ \| CTPhant.xsb \| CTPhantPr.xsb \| CTR.xsb \| CTRPR.xsb \| CTRad.xsb \| CTRadPr.xsb \| CTSPre.xsb \| CTSPrePr.xsb \| CTSSub.xsb \| CTSSubPr.xsb \| CTSSubSup.xsb \| CTSSubSupPr.xsb \| CTSSup.xsb \| CTSSupPr.xsb \| CTScript.xsb \| CTShp.xsb \| CTSpacingRule.xsb \| CTString.xsb \| CTStyle.xsb \| CTText.xsb \| CTTopBot.xsb \| CTTwipsMeasure.xsb \| CTUnSignedInteger.xsb \| CTXAlign.xsb \| CTYAlign.xsb \| MathPrDocument.xsb \| OMathDocument.xsb \| OMathParaDocument.xsb \| STBreakBin.xsb \| STBreakBinSub.xsb \| STChar.xsb \| STFType.xsb \| STInteger2.xsb \| STInteger255.xsb \| STJc.xsb \| STLimLoc.xsb \| STScript.xsb \| STShp.xsb \| STSpacingRule.xsb \| STStyle.xsb \| STTopBot.xsb \| STUnSignedInteger.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/relationships/ \| BlipAttribute.xsb \| BottomLeftAttribute.xsb \| BottomRightAttribute.xsb \| CsAttribute.xsb \| DmAttribute.xsb \| EmbedAttribute.xsb \| HrefAttribute.xsb \| IdAttribute.xsb \| LinkAttribute.xsb \| LoAttribute.xsb \| PictAttribute.xsb \| QsAttribute.xsb \| STRelationshipId.xsb \| TopLeftAttribute.xsb \| TopRightAttribute.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/officeDocument/x2006/sharedTypes/ \| STAlgClass.xsb \| STAlgType.xsb \| STCalendarType.xsb \| STColorType.xsb \| STConformanceClass.xsb \| STCryptProv.xsb \| STFixedPercentage.xsb \| STGuid.xsb \| STHexColorRGB.xsb \| STLang.xsb \| STOnOff.xsb \| STOnOff1.xsb \| STPanose.xsb \| STPercentage.xsb \| STPositiveFixedPercentage.xsb \| STPositivePercentage.xsb \| STPositiveUniversalMeasure.xsb \| STString.xsb \| STTrueFalse.xsb \| STTrueFalseBlank.xsb \| STTwipsMeasure.xsb \| STUniversalMeasure.xsb \| STUnsignedDecimalNumber.xsb \| STVerticalAlignRun.xsb \| STXAlign.xsb \| STXmlName.xsb \| STXstring.xsb \| STYAlign.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/presentationml/x2006/main/ \| CTApplicationNonVisualDrawingProps.xsb \| CTBackground.xsb \| CTBackgroundProperties.xsb \| CTBuildList.xsb \| CTComment.xsb \| CTCommentAuthor.xsb \| CTCommentAuthorList.xsb \| CTCommentList.xsb \| CTCommonSlideData.xsb \| CTCommonSlideViewProperties.xsb \| CTCommonViewProperties.xsb \| CTConnector.xsb \| CTConnectorNonVisual.xsb \| CTControl.xsb \| CTControlList.xsb \| CTCornerDirectionTransition.xsb \| CTCustomShow.xsb \| CTCustomShowId.xsb \| CTCustomShowList.xsb \| CTCustomerData.xsb \| CTCustomerDataList.xsb \| CTEightDirectionTransition.xsb \| CTEmbeddedFontDataId.xsb \| CTEmbeddedFontList.xsb \| CTEmbeddedFontListEntry.xsb \| CTEmpty.xsb \| CTExtension.xsb \| CTExtensionList.xsb \| CTExtensionListModify.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/presentationml/x2006/main/ \| CTGraphicalObjectFrame.xsb \| CTGraphicalObjectFrameNonVisual.xsb \| CTGroupShape.xsb \| CTGroupShapeNonVisual.xsb \| CTGuide.xsb \| CTGuideList.xsb \| CTHandoutMaster.xsb \| CTHandoutMasterIdList.xsb \| CTHandoutMasterIdListEntry.xsb \| CTHeaderFooter.xsb \| CTHtmlPublishProperties.xsb \| CTInOutTransition.xsb \| CTIndexRange.xsb \| CTKinsoku.xsb \| CTModifyVerifier.xsb \| CTNormalViewPortion.xsb \| CTNormalViewProperties.xsb \| CTNotesMaster.xsb \| CTNotesMasterIdList.xsb \| CTNotesMasterIdListEntry.xsb \| CTNotesSlide.xsb \| CTNotesTextViewProperties.xsb \| CTNotesViewProperties.xsb \| CTOleObject.xsb \| CTOleObjectEmbed.xsb \| CTOleObjectLink.xsb \| CTOptionalBlackTransition.xsb \| CTOrientationTransition.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/presentationml/x2006/main/ \| CTOutlineViewProperties.xsb \| CTOutlineViewSlideEntry.xsb \| CTOutlineViewSlideList.xsb \| CTPhotoAlbum.xsb \| CTPicture.xsb \| CTPictureNonVisual.xsb \| CTPlaceholder.xsb \| CTPresentation.xsb \| CTPresentationProperties.xsb \| CTPrintProperties.xsb \| CTRel.xsb \| CTShape.xsb \| CTShapeNonVisual.xsb \| CTShowInfoBrowse.xsb \| CTShowInfoKiosk.xsb \| CTShowProperties.xsb \| CTSideDirectionTransition.xsb \| CTSlide.xsb \| CTSlideIdList.xsb \| CTSlideIdListEntry.xsb \| CTSlideLayout.xsb \| CTSlideLayoutIdList.xsb \| CTSlideLayoutIdListEntry.xsb \| CTSlideMaster.xsb \| CTSlideMasterIdList.xsb \| CTSlideMasterIdListEntry.xsb \| CTSlideMasterTextStyles.xsb \| CTSlideRelationshipList.xsb \| CTSlideRelationshipListEntry.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/presentationml/x2006/main/ \| CTSlideSize.xsb \| CTSlideSorterViewProperties.xsb \| CTSlideSyncProperties.xsb \| CTSlideTiming.xsb \| CTSlideTransition.xsb \| CTSlideViewProperties.xsb \| CTSmartTags.xsb \| CTSplitTransition.xsb \| CTStringTag.xsb \| CTTLAnimVariant.xsb \| CTTLAnimVariantBooleanVal.xsb \| CTTLAnimVariantFloatVal.xsb \| CTTLAnimVariantIntegerVal.xsb \| CTTLAnimVariantStringVal.xsb \| CTTLAnimateBehavior.xsb \| CTTLAnimateColorBehavior.xsb \| CTTLAnimateEffectBehavior.xsb \| CTTLAnimateMotionBehavior.xsb \| CTTLAnimateRotationBehavior.xsb \| CTTLAnimateScaleBehavior.xsb \| CTTLBehaviorAttributeNameList.xsb \| CTTLBuildDiagram.xsb \| CTTLBuildParagraph.xsb \| CTTLByAnimateColorTransform.xsb \| CTTLByHslColorTransform.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/presentationml/x2006/main/ \| CTTLByRgbColorTransform.xsb \| CTTLCommandBehavior.xsb \| CTTLCommonBehaviorData.xsb \| CTTLCommonMediaNodeData.xsb \| CTTLCommonTimeNodeData.xsb \| CTTLGraphicalObjectBuild.xsb \| CTTLIterateData.xsb \| CTTLIterateIntervalPercentage.xsb \| CTTLIterateIntervalTime.xsb \| CTTLMediaNodeAudio.xsb \| CTTLMediaNodeVideo.xsb \| CTTLOleBuildChart.xsb \| CTTLOleChartTargetElement.xsb \| CTTLPoint.xsb \| CTTLSetBehavior.xsb \| CTTLShapeTargetElement.xsb \| CTTLSubShapeId.xsb \| CTTLTemplate.xsb \| CTTLTemplateList.xsb \| CTTLTextTargetElement.xsb \| CTTLTimeAnimateValue.xsb \| CTTLTimeAnimateValueList.xsb \| CTTLTimeCondition.xsb \| CTTLTimeConditionList.xsb \| CTTLTimeNodeExclusive.xsb \| CTTLTimeNodeParallel.xsb · C7 跨目录清单 8/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/presentationml/x2006/main/ \| CTTLTimeNodeSequence.xsb \| CTTLTimeTargetElement.xsb \| CTTLTriggerRuntimeNode.xsb \| CTTLTriggerTimeNodeID.xsb \| CTTagList.xsb \| CTTagsData.xsb \| CTTimeNodeList.xsb \| CTTransitionSoundAction.xsb \| CTTransitionStartSoundAction.xsb \| CTViewProperties.xsb \| CTWebProperties.xsb \| CTWheelTransition.xsb \| CmAuthorLstDocument.xsb \| CmLstDocument.xsb \| HandoutMasterDocument.xsb \| NotesDocument.xsb \| NotesMasterDocument.xsb \| OleObjDocument.xsb \| PresentationDocument.xsb \| PresentationPrDocument.xsb \| STBookmarkIdSeed.xsb \| STDirection.xsb \| STIndex.xsb \| STIterateType.xsb \| STName.xsb \| STOleObjectFollowColorScheme.xsb \| STPhotoAlbumFrameShape.xsb \| STPhotoAlbumLayout.xsb \| STPlaceholderSize.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/presentationml/x2006/main/ \| STPlaceholderType.xsb \| STPrintColorMode.xsb \| STPrintWhat.xsb \| STSlideId.xsb \| STSlideLayoutId.xsb \| STSlideLayoutType.xsb \| STSlideMasterId.xsb \| STSlideSizeCoordinate.xsb \| STSlideSizeType.xsb \| STSplitterBarState.xsb \| STTLAnimateBehaviorCalcMode.xsb \| STTLAnimateBehaviorValueType.xsb \| STTLAnimateColorDirection.xsb \| STTLAnimateColorSpace.xsb \| STTLAnimateEffectTransition.xsb \| STTLAnimateMotionBehaviorOrigin.xsb \| STTLAnimateMotionPathEditMode.xsb \| STTLBehaviorAccumulateType.xsb \| STTLBehaviorAdditiveType.xsb \| STTLBehaviorOverrideType.xsb \| STTLBehaviorTransformType.xsb \| STTLChartSubelementType.xsb \| STTLCommandType.xsb \| STTLDiagramBuildType.xsb \| STTLNextActionType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/presentationml/x2006/main/ \| STTLOleChartBuildType.xsb \| STTLParaBuildType.xsb \| STTLPreviousActionType.xsb \| STTLTime.xsb \| STTLTimeAnimateValueTime.xsb \| STTLTimeIndefinite.xsb \| STTLTimeNodeFillType.xsb \| STTLTimeNodeID.xsb \| STTLTimeNodeMasterRelation.xsb \| STTLTimeNodePresetClassType.xsb \| STTLTimeNodeRestartType.xsb \| STTLTimeNodeSyncType.xsb \| STTLTimeNodeType.xsb \| STTLTriggerEvent.xsb \| STTLTriggerRuntimeNode.xsb \| STTransitionCornerDirectionType.xsb \| STTransitionEightDirectionType.xsb \| STTransitionInOutDirectionType.xsb \| STTransitionSideDirectionType.xsb \| STTransitionSpeed.xsb \| STViewType.xsb \| STWebColorType.xsb \| STWebEncoding.xsb \| STWebScreenSize.xsb \| SldDocument.xsb \| SldLayoutDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/presentationml/x2006/main/ \| SldMasterDocument.xsb \| SldSyncPrDocument.xsb \| TagLstDocument.xsb \| ViewPrDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/schemaLibrary/x2006/main/ \| CTSchema.xsb \| CTSchemaLibrary.xsb \| SchemaLibraryDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTAuthors.xsb \| CTAutoFilter.xsb \| CTAutoSortScope.xsb \| CTBookView.xsb \| CTBookViews.xsb \| CTBoolean.xsb \| CTBooleanProperty.xsb \| CTBorder.xsb \| CTBorderPr.xsb \| CTBorders.xsb \| CTBreak.xsb \| CTCacheField.xsb \| CTCacheFields.xsb \| CTCacheHierarchies.xsb \| CTCacheHierarchy.xsb \| CTCacheSource.xsb \| CTCalcCell.xsb \| CTCalcChain.xsb \| CTCalcPr.xsb \| CTCalculatedItem.xsb \| CTCalculatedItems.xsb \| CTCalculatedMember.xsb \| CTCalculatedMembers.xsb \| CTCell.xsb \| CTCellAlignment.xsb \| CTCellFormula.xsb \| CTCellProtection.xsb \| CTCellSmartTag.xsb \| CTCellSmartTagPr.xsb \| CTCellSmartTags.xsb \| CTCellStyle.xsb \| CTCellStyleXfs.xsb \| CTCellStyles.xsb \| CTCellWatch.xsb \| CTCellWatches.xsb \| CTCellXfs.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTCfRule.xsb \| CTCfvo.xsb \| CTChartFormat.xsb \| CTChartFormats.xsb \| CTChartsheet.xsb \| CTChartsheetPr.xsb \| CTChartsheetProtection.xsb \| CTChartsheetView.xsb \| CTChartsheetViews.xsb \| CTCol.xsb \| CTColFields.xsb \| CTColHierarchiesUsage.xsb \| CTColItems.xsb \| CTColor.xsb \| CTColorFilter.xsb \| CTColorScale.xsb \| CTColors.xsb \| CTCols.xsb \| CTComment.xsb \| CTCommentList.xsb \| CTCommentPr.xsb \| CTComments.xsb \| CTConditionalFormat.xsb \| CTConditionalFormats.xsb \| CTConditionalFormatting.xsb \| CTConnection.xsb \| CTConnections.xsb \| CTConsolidation.xsb \| CTControl.xsb \| CTControlPr.xsb \| CTControls.xsb \| CTCsPageSetup.xsb \| CTCustomChartsheetView.xsb \| CTCustomChartsheetViews.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTCustomFilter.xsb \| CTCustomFilters.xsb \| CTCustomProperties.xsb \| CTCustomProperty.xsb \| CTCustomSheetView.xsb \| CTCustomSheetViews.xsb \| CTCustomWorkbookView.xsb \| CTCustomWorkbookViews.xsb \| CTDataBar.xsb \| CTDataBinding.xsb \| CTDataConsolidate.xsb \| CTDataField.xsb \| CTDataFields.xsb \| CTDataRef.xsb \| CTDataRefs.xsb \| CTDataValidation.xsb \| CTDataValidations.xsb \| CTDateGroupItem.xsb \| CTDateTime.xsb \| CTDbPr.xsb \| CTDdeItem.xsb \| CTDdeItems.xsb \| CTDdeLink.xsb \| CTDdeValue.xsb \| CTDdeValues.xsb \| CTDefinedName.xsb \| CTDefinedNames.xsb \| CTDeletedField.xsb \| CTDialogsheet.xsb \| CTDimensions.xsb \| CTDiscretePr.xsb \| CTDrawing.xsb \| CTDrawingHF.xsb \| CTDxf.xsb \| CTDxfs.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTDynamicFilter.xsb \| CTError.xsb \| CTExtension.xsb \| CTExtensionList.xsb \| CTExternalBook.xsb \| CTExternalCell.xsb \| CTExternalDefinedName.xsb \| CTExternalDefinedNames.xsb \| CTExternalLink.xsb \| CTExternalReference.xsb \| CTExternalReferences.xsb \| CTExternalRow.xsb \| CTExternalSheetData.xsb \| CTExternalSheetDataSet.xsb \| CTExternalSheetName.xsb \| CTExternalSheetNames.xsb \| CTField.xsb \| CTFieldGroup.xsb \| CTFieldUsage.xsb \| CTFieldsUsage.xsb \| CTFileRecoveryPr.xsb \| CTFileSharing.xsb \| CTFileVersion.xsb \| CTFill.xsb \| CTFills.xsb \| CTFilter.xsb \| CTFilterColumn.xsb \| CTFilters.xsb \| CTFont.xsb \| CTFontFamily.xsb \| CTFontName.xsb \| CTFontScheme.xsb \| CTFontSize.xsb \| CTFonts.xsb \| CTFormat.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTFormats.xsb \| CTFunctionGroup.xsb \| CTFunctionGroups.xsb \| CTFutureMetadata.xsb \| CTFutureMetadataBlock.xsb \| CTGradientFill.xsb \| CTGradientStop.xsb \| CTGroupItems.xsb \| CTGroupLevel.xsb \| CTGroupLevels.xsb \| CTGroupMember.xsb \| CTGroupMembers.xsb \| CTGroups.xsb \| CTHeaderFooter.xsb \| CTHierarchyUsage.xsb \| CTHyperlink.xsb \| CTHyperlinks.xsb \| CTI.xsb \| CTIconFilter.xsb \| CTIconSet.xsb \| CTIgnoredError.xsb \| CTIgnoredErrors.xsb \| CTIndex.xsb \| CTIndexedColors.xsb \| CTInputCells.xsb \| CTIntProperty.xsb \| CTItem.xsb \| CTItems.xsb \| CTLegacyDrawing.xsb \| CTLevelGroup.xsb \| CTLocation.xsb \| CTMRUColors.xsb \| CTMacrosheet.xsb \| CTMap.xsb \| CTMapInfo.xsb \| CTMdx.xsb \| CTMdxKPI.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTMdxMemeberProp.xsb \| CTMdxMetadata.xsb \| CTMdxSet.xsb \| CTMdxTuple.xsb \| CTMeasureDimensionMap.xsb \| CTMeasureDimensionMaps.xsb \| CTMeasureGroup.xsb \| CTMeasureGroups.xsb \| CTMember.xsb \| CTMemberProperties.xsb \| CTMemberProperty.xsb \| CTMembers.xsb \| CTMergeCell.xsb \| CTMergeCells.xsb \| CTMetadata.xsb \| CTMetadataBlock.xsb \| CTMetadataBlocks.xsb \| CTMetadataRecord.xsb \| CTMetadataStringIndex.xsb \| CTMetadataStrings.xsb \| CTMetadataType.xsb \| CTMetadataTypes.xsb \| CTMissing.xsb \| CTNumFmt.xsb \| CTNumFmts.xsb \| CTNumber.xsb \| CTObjectAnchor.xsb \| CTObjectPr.xsb \| CTOlapPr.xsb \| CTOleItem.xsb \| CTOleItems.xsb \| CTOleLink.xsb \| CTOleObject.xsb \| CTOleObjects.xsb \| CTOleSize.xsb \| CTOutlinePr.xsb · C7 跨目录清单 9/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTPCDKPI.xsb \| CTPCDKPIs.xsb \| CTPCDSCPage.xsb \| CTPCDSDTCEntries.xsb \| CTPageBreak.xsb \| CTPageField.xsb \| CTPageFields.xsb \| CTPageItem.xsb \| CTPageMargins.xsb \| CTPageSetUpPr.xsb \| CTPageSetup.xsb \| CTPages.xsb \| CTPane.xsb \| CTParameter.xsb \| CTParameters.xsb \| CTPatternFill.xsb \| CTPhoneticPr.xsb \| CTPhoneticRun.xsb \| CTPivotArea.xsb \| CTPivotAreaReference.xsb \| CTPivotAreaReferences.xsb \| CTPivotAreas.xsb \| CTPivotCache.xsb \| CTPivotCacheDefinition.xsb \| CTPivotCacheRecords.xsb \| CTPivotCaches.xsb \| CTPivotDimension.xsb \| CTPivotField.xsb \| CTPivotFields.xsb \| CTPivotFilter.xsb \| CTPivotFilters.xsb \| CTPivotHierarchies.xsb \| CTPivotHierarchy.xsb \| CTPivotSelection.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTPivotTableDefinition.xsb \| CTPivotTableStyle.xsb \| CTPrintOptions.xsb \| CTProtectedRange.xsb \| CTProtectedRanges.xsb \| CTQuery.xsb \| CTQueryCache.xsb \| CTQueryTable.xsb \| CTQueryTableDeletedFields.xsb \| CTQueryTableField.xsb \| CTQueryTableFields.xsb \| CTQueryTableRefresh.xsb \| CTRElt.xsb \| CTRPrElt.xsb \| CTRangePr.xsb \| CTRangeSet.xsb \| CTRangeSets.xsb \| CTRecord.xsb \| CTReviewed.xsb \| CTReviewedRevisions.xsb \| CTRevisionAutoFormatting.xsb \| CTRevisionCellChange.xsb \| CTRevisionComment.xsb \| CTRevisionConflict.xsb \| CTRevisionCustomView.xsb \| CTRevisionDefinedName.xsb \| CTRevisionFormatting.xsb \| CTRevisionHeader.xsb \| CTRevisionHeaders.xsb \| CTRevisionInsertSheet.xsb \| CTRevisionMove.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTRevisionQueryTableField.xsb \| CTRevisionRowColumn.xsb \| CTRevisionSheetRename.xsb \| CTRevisions.xsb \| CTRgbColor.xsb \| CTRow.xsb \| CTRowFields.xsb \| CTRowHierarchiesUsage.xsb \| CTRowItems.xsb \| CTRst.xsb \| CTScenario.xsb \| CTScenarios.xsb \| CTSchema.xsb \| CTSelection.xsb \| CTServerFormat.xsb \| CTServerFormats.xsb \| CTSet.xsb \| CTSets.xsb \| CTSharedItems.xsb \| CTSharedUser.xsb \| CTSheet.xsb \| CTSheetBackgroundPicture.xsb \| CTSheetCalcPr.xsb \| CTSheetData.xsb \| CTSheetDimension.xsb \| CTSheetFormatPr.xsb \| CTSheetId.xsb \| CTSheetIdMap.xsb \| CTSheetPr.xsb \| CTSheetProtection.xsb \| CTSheetView.xsb \| CTSheetViews.xsb \| CTSheets.xsb \| CTSingleXmlCell.xsb \| CTSingleXmlCells.xsb \| CTSmartTagPr.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTSmartTagType.xsb \| CTSmartTagTypes.xsb \| CTSmartTags.xsb \| CTSortCondition.xsb \| CTSortState.xsb \| CTSst.xsb \| CTString.xsb \| CTStylesheet.xsb \| CTTable.xsb \| CTTableColumn.xsb \| CTTableColumns.xsb \| CTTableFormula.xsb \| CTTableMissing.xsb \| CTTablePart.xsb \| CTTableParts.xsb \| CTTableStyle.xsb \| CTTableStyleElement.xsb \| CTTableStyleInfo.xsb \| CTTableStyles.xsb \| CTTables.xsb \| CTTextField.xsb \| CTTextFields.xsb \| CTTextPr.xsb \| CTTop10.xsb \| CTTuple.xsb \| CTTupleCache.xsb \| CTTuples.xsb \| CTUnderlineProperty.xsb \| CTUndoInfo.xsb \| CTUsers.xsb \| CTVerticalAlignFontProperty.xsb \| CTVolMain.xsb \| CTVolTopic.xsb \| CTVolTopicRef.xsb \| CTVolType.xsb \| CTVolTypes.xsb \| CTWebPr.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| CTWebPublishItem.xsb \| CTWebPublishItems.xsb \| CTWebPublishObject.xsb \| CTWebPublishObjects.xsb \| CTWebPublishing.xsb \| CTWorkbook.xsb \| CTWorkbookPr.xsb \| CTWorkbookProtection.xsb \| CTWorksheet.xsb \| CTWorksheetSource.xsb \| CTX.xsb \| CTXStringElement.xsb \| CTXf.xsb \| CTXmlCellPr.xsb \| CTXmlColumnPr.xsb \| CTXmlPr.xsb \| CalcChainDocument.xsb \| ChartsheetDocument.xsb \| CommentsDocument.xsb \| ConnectionsDocument.xsb \| DialogsheetDocument.xsb \| ExternalLinkDocument.xsb \| HeadersDocument.xsb \| MapInfoDocument.xsb \| MetadataDocument.xsb \| PivotCacheDefinitionDocument.xsb \| PivotCacheRecordsDocument.xsb \| PivotTableDefinitionDocument.xsb \| QueryTableDocument.xsb \| RevisionsDocument.xsb \| STAxis.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| STBorderId.xsb \| STBorderStyle.xsb \| STCalcMode.xsb \| STCellComments.xsb \| STCellFormulaType.xsb \| STCellRef.xsb \| STCellSpan.xsb \| STCellSpans.xsb \| STCellStyleXfId.xsb \| STCellType.xsb \| STCfType.xsb \| STCfvoType.xsb \| STComments.xsb \| STConditionalFormattingOperator.xsb \| STCredMethod.xsb \| STDataConsolidateFunction.xsb \| STDataValidationErrorStyle.xsb \| STDataValidationImeMode.xsb \| STDataValidationOperator.xsb \| STDataValidationType.xsb \| STDateTimeGrouping.xsb \| STDdeValueType.xsb \| STDvAspect.xsb \| STDxfId.xsb \| STDynamicFilterType.xsb \| STExternalConnectionType.xsb \| STFieldSortType.xsb \| STFileType.xsb \| STFillId.xsb \| STFilterOperator.xsb \| STFontFamily.xsb \| STFontId.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| STFontScheme.xsb \| STFormatAction.xsb \| STFormula.xsb \| STFormulaExpression.xsb \| STGradientType.xsb \| STGroupBy.xsb \| STGrowShrinkType.xsb \| STHorizontalAlignment.xsb \| STHtmlFmt.xsb \| STIconSetType.xsb \| STItemType.xsb \| STMdxFunctionType.xsb \| STMdxKPIProperty.xsb \| STMdxSetOrder.xsb \| STNumFmtId.xsb \| STObjects.xsb \| STOleUpdate.xsb \| STOrientation.xsb \| STPageOrder.xsb \| STPane.xsb \| STPaneState.xsb \| STParameterType.xsb \| STPatternType.xsb \| STPhoneticAlignment.xsb \| STPhoneticType.xsb \| STPivotAreaType.xsb \| STPivotFilterType.xsb \| STPrintError.xsb \| STQualifier.xsb \| STRef.xsb \| STRefA.xsb \| STRefMode.xsb \| STRevisionAction.xsb \| STRwColActionType.xsb \| STScope.xsb \| STSheetState.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| STSheetViewType.xsb \| STShowDataAs.xsb \| STSmartTagShow.xsb \| STSortBy.xsb \| STSortMethod.xsb \| STSortType.xsb \| STSourceType.xsb \| STSqref.xsb \| STTableStyleType.xsb \| STTableType.xsb \| STTargetScreenSize.xsb \| STTextHAlign.xsb \| STTextRotation.xsb \| STTextVAlign.xsb \| STTimePeriod.xsb \| STTotalsRowFunction.xsb \| STType.xsb \| STUnderlineValues.xsb \| STUnsignedIntHex.xsb \| STUnsignedShortHex.xsb \| STUpdateLinks.xsb \| STVerticalAlignment.xsb \| STVisibility.xsb \| STVolDepType.xsb \| STVolValueType.xsb \| STWebSourceType.xsb \| STXmlDataType.xsb \| SingleXmlCellsDocument.xsb \| SstDocument.xsb \| StyleSheetDocument.xsb \| TableDocument.xsb \| UsersDocument.xsb \| VolTypesDocument.xsb \| WorkbookDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/ \| WorksheetDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/spreadsheetml/x2006/main/STTextRotation/ \| Member.xsb \| Member2.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| CTAbstractNum.xsb \| CTAltChunk.xsb \| CTAltChunkPr.xsb \| CTAttr.xsb \| CTAutoCaption.xsb \| CTAutoCaptions.xsb \| CTBackground.xsb \| CTBase64Binary.xsb \| CTBdoContentRun.xsb \| CTBody.xsb \| CTBookmark.xsb \| CTBookmarkRange.xsb \| CTBorder.xsb \| CTBottomPageBorder.xsb \| CTBr.xsb \| CTCalendarType.xsb \| CTCaption.xsb \| CTCaptions.xsb \| CTCellMergeTrackChange.xsb \| CTCharacterSpacing.xsb \| CTCharset.xsb \| CTCnf.xsb \| CTColor.xsb \| CTColorSchemeMapping.xsb \| CTColumn.xsb \| CTColumns.xsb \| CTComment.xsb \| CTComments.xsb \| CTCompat.xsb \| CTCompatSetting.xsb \| CTControl.xsb \| CTCustomXmlBlock.xsb \| CTCustomXmlCell.xsb \| CTCustomXmlPr.xsb \| CTCustomXmlRow.xsb \| CTCustomXmlRun.xsb \| CTDataBinding.xsb · C7 跨目录清单 10/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| CTDecimalNumber.xsb \| CTDecimalNumberOrPrecent.xsb \| CTDirContentRun.xsb \| CTDiv.xsb \| CTDivBdr.xsb \| CTDivs.xsb \| CTDocDefaults.xsb \| CTDocGrid.xsb \| CTDocPart.xsb \| CTDocPartBehavior.xsb \| CTDocPartBehaviors.xsb \| CTDocPartCategory.xsb \| CTDocPartGallery.xsb \| CTDocPartName.xsb \| CTDocPartPr.xsb \| CTDocPartType.xsb \| CTDocPartTypes.xsb \| CTDocParts.xsb \| CTDocProtect.xsb \| CTDocRsids.xsb \| CTDocType.xsb \| CTDocVar.xsb \| CTDocVars.xsb \| CTDocument1.xsb \| CTDocumentBase.xsb \| CTDrawing.xsb \| CTEastAsianLayout.xsb \| CTEdnDocProps.xsb \| CTEdnPos.xsb \| CTEdnProps.xsb \| CTEm.xsb \| CTEmpty.xsb \| CTEndnotes.xsb \| CTFFCheckBox.xsb \| CTFFDDList.xsb \| CTFFData.xsb \| CTFFHelpText.xsb \| CTFFName.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| CTFFStatusText.xsb \| CTFFTextInput.xsb \| CTFFTextType.xsb \| CTFitText.xsb \| CTFldChar.xsb \| CTFont.xsb \| CTFontFamily.xsb \| CTFontRel.xsb \| CTFontSig.xsb \| CTFonts.xsb \| CTFontsList.xsb \| CTFootnotes.xsb \| CTFrame.xsb \| CTFrameLayout.xsb \| CTFramePr.xsb \| CTFrameScrollbar.xsb \| CTFrameset.xsb \| CTFramesetSplitbar.xsb \| CTFtnDocProps.xsb \| CTFtnEdn.xsb \| CTFtnEdnRef.xsb \| CTFtnEdnSepRef.xsb \| CTFtnPos.xsb \| CTFtnProps.xsb \| CTGlossaryDocument1.xsb \| CTGuid.xsb \| CTHMerge.xsb \| CTHdrFtr.xsb \| CTHdrFtrRef.xsb \| CTHeaders.xsb \| CTHeight.xsb \| CTHighlight.xsb \| CTHpsMeasure.xsb \| CTHyperlink.xsb \| CTInd.xsb \| CTJc.xsb \| CTJcTable.xsb \| CTKinsoku.xsb \| CTLang.xsb \| CTLanguage.xsb \| CTLatentStyles.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| CTLevelSuffix.xsb \| CTLevelText.xsb \| CTLineNumber.xsb \| CTLock.xsb \| CTLongHexNumber.xsb \| CTLsdException.xsb \| CTLvl.xsb \| CTLvlLegacy.xsb \| CTMacroName.xsb \| CTMailMerge.xsb \| CTMailMergeDataType.xsb \| CTMailMergeDest.xsb \| CTMailMergeDocType.xsb \| CTMailMergeOdsoFMDFieldType.xsb \| CTMailMergeSourceType.xsb \| CTMarkup.xsb \| CTMarkupRange.xsb \| CTMathCtrlDel.xsb \| CTMathCtrlIns.xsb \| CTMoveBookmark.xsb \| CTMultiLevelType.xsb \| CTNum.xsb \| CTNumFmt.xsb \| CTNumLvl.xsb \| CTNumPicBullet.xsb \| CTNumPr.xsb \| CTNumRestart.xsb \| CTNumbering.xsb \| CTObject.xsb \| CTObjectEmbed.xsb \| CTObjectLink.xsb \| CTOdso.xsb \| CTOdsoFieldMapData.xsb \| CTOnOff.xsb \| CTOptimizeForBrowser.xsb \| CTP.xsb \| CTPBdr.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| CTPPr.xsb \| CTPPrBase.xsb \| CTPPrChange.xsb \| CTPPrDefault.xsb \| CTPPrGeneral.xsb \| CTPTab.xsb \| CTPageBorder.xsb \| CTPageBorders.xsb \| CTPageMar.xsb \| CTPageNumber.xsb \| CTPageSz.xsb \| CTPanose.xsb \| CTPaperSource.xsb \| CTParaRPr.xsb \| CTParaRPrChange.xsb \| CTParaRPrOriginal.xsb \| CTPerm.xsb \| CTPermStart.xsb \| CTPicture.xsb \| CTPitch.xsb \| CTPixelsMeasure.xsb \| CTPlaceholder.xsb \| CTProof.xsb \| CTProofErr.xsb \| CTR.xsb \| CTRPr.xsb \| CTRPrChange.xsb \| CTRPrDefault.xsb \| CTRPrOriginal.xsb \| CTReadingModeInkLockDown.xsb \| CTRecipientData.xsb \| CTRecipients.xsb \| CTRel.xsb \| CTRow.xsb \| CTRuby.xsb \| CTRubyAlign.xsb \| CTRubyContent.xsb \| CTRubyPr.xsb \| CTRunTrackChange.xsb \| CTSaveThroughXslt.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| CTSdtBlock.xsb \| CTSdtCell.xsb \| CTSdtComboBox.xsb \| CTSdtContentBlock.xsb \| CTSdtContentCell.xsb \| CTSdtContentRow.xsb \| CTSdtContentRun.xsb \| CTSdtDate.xsb \| CTSdtDateMappingType.xsb \| CTSdtDocPart.xsb \| CTSdtDropDownList.xsb \| CTSdtEndPr.xsb \| CTSdtListItem.xsb \| CTSdtPr.xsb \| CTSdtRow.xsb \| CTSdtRun.xsb \| CTSdtText.xsb \| CTSectPr.xsb \| CTSectPrBase.xsb \| CTSectPrChange.xsb \| CTSectType.xsb \| CTSettings.xsb \| CTShapeDefaults.xsb \| CTShd.xsb \| CTSignedHpsMeasure.xsb \| CTSignedTwipsMeasure.xsb \| CTSimpleField.xsb \| CTSmartTagPr.xsb \| CTSmartTagRun.xsb \| CTSmartTagType.xsb \| CTSpacing.xsb \| CTString.xsb \| CTStyle.xsb \| CTStylePaneFilter.xsb \| CTStyleSort.xsb \| CTStyles.xsb \| CTSym.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| CTTabStop.xsb \| CTTabs.xsb \| CTTargetScreenSz.xsb \| CTTbl.xsb \| CTTblBorders.xsb \| CTTblCellMar.xsb \| CTTblGrid.xsb \| CTTblGridBase.xsb \| CTTblGridChange.xsb \| CTTblGridCol.xsb \| CTTblLayoutType.xsb \| CTTblLook.xsb \| CTTblOverlap.xsb \| CTTblPPr.xsb \| CTTblPr.xsb \| CTTblPrBase.xsb \| CTTblPrChange.xsb \| CTTblPrEx.xsb \| CTTblPrExBase.xsb \| CTTblPrExChange.xsb \| CTTblStylePr.xsb \| CTTblWidth.xsb \| CTTc.xsb \| CTTcBorders.xsb \| CTTcMar.xsb \| CTTcPr.xsb \| CTTcPrBase.xsb \| CTTcPrChange.xsb \| CTTcPrInner.xsb \| CTText.xsb \| CTTextAlignment.xsb \| CTTextDirection.xsb \| CTTextEffect.xsb \| CTTextScale.xsb \| CTTextboxTightWrap.xsb \| CTTopPageBorder.xsb \| CTTrPr.xsb \| CTTrPrBase.xsb \| CTTrPrChange.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| CTTrackChange.xsb \| CTTrackChangeNumbering.xsb \| CTTrackChangeRange.xsb \| CTTrackChangesView.xsb \| CTTwipsMeasure.xsb \| CTTxbxContent.xsb \| CTUnderline.xsb \| CTUnsignedDecimalNumber.xsb \| CTVMerge.xsb \| CTVerticalAlignRun.xsb \| CTVerticalJc.xsb \| CTView.xsb \| CTWebSettings.xsb \| CTWriteProtection.xsb \| CTWritingStyle.xsb \| CTZoom.xsb \| CommentsDocument.xsb \| DocumentDocument.xsb \| EndnotesDocument.xsb \| FontsDocument.xsb \| FootnotesDocument.xsb \| FtrDocument.xsb \| GlossaryDocumentDocument1.xsb \| HdrDocument.xsb \| NumberingDocument.xsb \| RecipientsDocument.xsb \| STAnnotationVMerge.xsb \| STBorder.xsb \| STBrClear.xsb \| STBrType.xsb \| STCaptionPos.xsb \| STChapterSep.xsb \| STCharacterSpacing.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| STCnf.xsb \| STCombineBrackets.xsb \| STDateTime.xsb \| STDecimalNumber.xsb \| STDecimalNumberOrPercent.xsb \| STDirection.xsb \| STDisplacedByCustomXml.xsb \| STDocGrid.xsb \| STDocPartBehavior.xsb \| STDocPartGallery.xsb \| STDocPartType.xsb \| STDocProtect.xsb \| STDocType.xsb \| STDropCap.xsb \| STEdGrp.xsb \| STEdnPos.xsb \| STEighthPointMeasure.xsb \| STEm.xsb \| STFFHelpTextVal.xsb \| STFFName.xsb \| STFFStatusTextVal.xsb \| STFFTextType.xsb \| STFldCharType.xsb \| STFontFamily.xsb \| STFrameLayout.xsb \| STFrameScrollbar.xsb \| STFtnEdn.xsb \| STFtnPos.xsb \| STHAnchor.xsb \| STHdrFtr.xsb \| STHeightRule.xsb \| STHexColor.xsb \| STHexColorAuto.xsb \| STHighlightColor.xsb \| STHint.xsb \| STHpsMeasure.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| STInfoTextType.xsb \| STJc.xsb \| STJcTable.xsb \| STLevelSuffix.xsb \| STLineNumberRestart.xsb \| STLineSpacingRule.xsb \| STLock.xsb \| STLongHexNumber.xsb \| STMacroName.xsb \| STMailMergeDataType.xsb \| STMailMergeDest.xsb \| STMailMergeDocType.xsb \| STMailMergeOdsoFMDFieldType.xsb \| STMailMergeSourceType.xsb \| STMeasurementOrPercent.xsb \| STMerge.xsb \| STMultiLevelType.xsb \| STNumberFormat.xsb \| STObjectDrawAspect.xsb \| STObjectUpdateMode.xsb \| STPTabAlignment.xsb \| STPTabLeader.xsb \| STPTabRelativeTo.xsb \| STPageBorderDisplay.xsb \| STPageBorderOffset.xsb \| STPageBorderZOrder.xsb \| STPageOrientation.xsb \| STPitch.xsb \| STPixelsMeasure.xsb \| STPointMeasure.xsb \| STProof.xsb \| STProofErr.xsb · C7 跨目录清单 11/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| STRestartNumber.xsb \| STRubyAlign.xsb \| STSdtDateMappingType.xsb \| STSectionMark.xsb \| STShd.xsb \| STShortHexNumber.xsb \| STSignedHpsMeasure.xsb \| STSignedTwipsMeasure.xsb \| STStyleSort.xsb \| STStyleType.xsb \| STTabJc.xsb \| STTabTlc.xsb \| STTargetScreenSz.xsb \| STTblLayoutType.xsb \| STTblOverlap.xsb \| STTblStyleOverrideType.xsb \| STTblWidth.xsb \| STTextAlignment.xsb \| STTextDirection.xsb \| STTextEffect.xsb \| STTextScale.xsb \| STTextScaleDecimal.xsb \| STTextScalePercent.xsb \| STTextboxTightWrap.xsb \| STTheme.xsb \| STThemeColor.xsb \| STUcharHexNumber.xsb \| STUnderline.xsb \| STUnqualifiedPercentage.xsb \| STVAnchor.xsb \| STVerticalJc.xsb \| STView.xsb \| STWmlColorSchemeIndex.xsb \| STWrap.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/wordprocessingml/x2006/main/ \| STZoom.xsb \| SettingsDocument.xsb \| StylesDocument.xsb \| TxbxContentDocument.xsb \| WebSettingsDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/xpackage/x2006/digitalSignature/ \| CTRelationshipReference.xsb \| CTRelationshipsGroupReference.xsb \| CTSignatureTime.xsb \| RelationshipReferenceDocument.xsb \| RelationshipsGroupReferenceDocument.xsb \| STFormat.xsb \| STValue.xsb \| SignatureTimeDocument.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/openxmlformats/schemas/xpackage/x2006/relationships/ \| CTRelationship.xsb \| CTRelationships.xsb \| RelationshipDocument.xsb \| RelationshipsDocument.xsb \| STTargetMode.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/w3/x2000/x09/xmldsig/ \| CanonicalizationMethodDocument.xsb \| CanonicalizationMethodType.xsb \| CryptoBinary.xsb \| DSAKeyValueDocument.xsb \| DSAKeyValueType.xsb \| DigestMethodDocument.xsb \| DigestMethodType.xsb \| DigestValueDocument.xsb \| DigestValueType.xsb \| HMACOutputLengthType.xsb \| KeyInfoDocument.xsb \| KeyInfoType.xsb \| KeyNameDocument.xsb \| KeyValueDocument.xsb \| KeyValueType.xsb \| ManifestDocument.xsb \| ManifestType.xsb \| MgmtDataDocument.xsb \| ObjectDocument.xsb \| ObjectType.xsb \| PGPDataDocument.xsb \| PGPDataType.xsb \| RSAKeyValueDocument.xsb \| RSAKeyValueType.xsb \| ReferenceDocument.xsb \| ReferenceType.xsb \| RetrievalMethodDocument.xsb \| RetrievalMethodType.xsb \| SPKIDataDocument.xsb \| SPKIDataType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/javaname/org/w3/x2000/x09/xmldsig/ \| SignatureDocument.xsb \| SignatureMethodDocument.xsb \| SignatureMethodType.xsb \| SignaturePropertiesDocument.xsb \| SignaturePropertiesType.xsb \| SignaturePropertyDocument.xsb \| SignaturePropertyType.xsb \| SignatureType.xsb \| SignatureValueDocument.xsb \| SignatureValueType.xsb \| SignedInfoDocument.xsb \| SignedInfoType.xsb \| TransformDocument.xsb \| TransformType.xsb \| TransformsDocument.xsb \| TransformsType.xsb \| X509DataDocument.xsb \| X509DataType.xsb \| X509IssuerSerialType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| EG\_5FBlockLevelChunkElts.xsb \| EG\_5FBlockLevelElts.xsb \| EG\_5FCellMarkupElements.xsb \| EG\_5FContentBlockContent.xsb \| EG\_5FContentCellContent.xsb \| EG\_5FContentRowContent.xsb \| EG\_5FContentRunContent.xsb \| EG\_5FContentRunContentBase.xsb \| EG\_5FFtnEdnNumProps.xsb \| EG\_5FHdrFtrReferences.xsb \| EG\_5FMathContent.xsb \| EG\_5FPContent.xsb \| EG\_5FPContentBase.xsb \| EG\_5FPContentMath.xsb \| EG\_5FParaRPrTrackChanges.xsb \| EG\_5FRPr.xsb \| EG\_5FRPrBase.xsb \| EG\_5FRPrContent.xsb \| EG\_5FRPrMath.xsb \| EG\_5FRangeMarkupElements.xsb \| EG\_5FRubyContent.xsb \| EG\_5FRunInnerContent.xsb \| EG\_5FRunLevelElts.xsb \| EG\_5FSectPrContents.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_49495484AA854302D08892401F85FCED20A7BD90/ \| EG\_5FAnchor.xsb \| EG\_5FObjectChoices.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_5EFC25B18958CA665491F7BD74832D9A9691CCBF/ \| EG\_5FOMathElements.xsb \| EG\_5FOMathMathElements.xsb \| EG\_5FScriptStyle.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| EG\_5FAreaChartShared.xsb \| EG\_5FAxShared.xsb \| EG\_5FBarChartShared.xsb \| EG\_5FDLblShared.xsb \| EG\_5FLegendEntryData.xsb \| EG\_5FLineChartShared.xsb \| EG\_5FPieChartShared.xsb \| EG\_5FSerShared.xsb \| EG\_5FSurfaceChartShared.xsb \| Group\_5FDLbl.xsb \| Group\_5FDLbls.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| EG\_5FExtensionList.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_840C460503941F8CFB82BEE2733EDA000FE70AD8/ \| EG\_5FColorChoice.xsb \| EG\_5FColorTransform.xsb \| EG\_5FConflicts.xsb \| EG\_5FFillProperties.xsb \| EG\_5FLineDashProperties.xsb \| EG\_5FLineJoinProperties.xsb \| EG\_5FRPrOpenType.xsb \| EG\_5FRPrTextEffects.xsb \| EG\_5FRunLevelConflicts.xsb \| EG\_5FShadeProperties.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_9FB7786FA089A8A11964DB761E62C6C348F9F59C/ \| EG\_5FAnchor.xsb \| EG\_5FObjectChoices.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| EG\_5FColorChoice.xsb \| EG\_5FColorTransform.xsb \| EG\_5FEffect.xsb \| EG\_5FEffectProperties.xsb \| EG\_5FFillModeProperties.xsb \| EG\_5FFillProperties.xsb \| EG\_5FGeometry.xsb \| EG\_5FLineDashProperties.xsb \| EG\_5FLineFillProperties.xsb \| EG\_5FLineJoinProperties.xsb \| EG\_5FMedia.xsb \| EG\_5FOfficeArtExtensionList.xsb \| EG\_5FShadeProperties.xsb \| EG\_5FText3D.xsb \| EG\_5FTextAutofit.xsb \| EG\_5FTextBullet.xsb \| EG\_5FTextBulletColor.xsb \| EG\_5FTextBulletSize.xsb \| EG\_5FTextBulletTypeface.xsb \| EG\_5FTextGeometry.xsb \| EG\_5FTextRun.xsb \| EG\_5FTextUnderlineFill.xsb \| EG\_5FTextUnderlineLine.xsb \| EG\_5FThemeableEffectStyle.xsb \| EG\_5FThemeableFillStyle.xsb \| EG\_5FThemeableFontStyles.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| EG\_5FBackground.xsb \| EG\_5FChildSlide.xsb \| EG\_5FExtensionList.xsb \| EG\_5FShowType.xsb \| EG\_5FSlideListChoice.xsb \| EG\_5FTopLevelSlide.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/URI\_SHA\_1\_E70A070947C9F7A694110D1EC51C3EDAD95AEC59/ \| EG\_5FWrapType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/http\_3A\_2F\_2Fschemas\_2Emicrosoft\_2Ecom\_2Foffice\_2F2006\_2Fdigsig/ \| EG\_5FOptionalChildren.xsb \| EG\_5FOptionalChildrenV2.xsb \| EG\_5FRequiredChildren.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/modelgroup/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Avml/ \| EG\_5FShapeElements.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_1229D05FFE69BE6EDF447C33B5BEA84F9337F8E8/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_21AE78311217243493C959E7BC6804B99F72443F/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_21E55976FC744A04B45A6F07A2B808D12BB559D1/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_3F1B39D59FC2E95968148B4F8EDE62CCC507A6FC/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_49495484AA854302D08892401F85FCED20A7BD90/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_525852A6309B3D2A27787B1A7C2D04619A20B7F1/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_557A6E26821E70DDDD5059B7A94657AA9AA6F8ED/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_58B179B77080FCA9ECD7715B929FA131600E2D0E/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_5A02501B3DC2518DED64C496E0EBBD7AF1D280E1/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_5EFC25B18958CA665491F7BD74832D9A9691CCBF/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_61BF325A639B4B55F004401A9008F7F874C77855/ \| xmlns.xsb · C7 跨目录清单 12/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_684A05BC682D945E123E8592D8AFCAE5025794C2/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_840C460503941F8CFB82BEE2733EDA000FE70AD8/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_97EF7426BBB0353101D193BE057C38033EAF2D7A/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_9FB7786FA089A8A11964DB761E62C6C348F9F59C/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_A456335FE27DE6D6629CAA77489C5BB9DB732798/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_A65E132ACCC7510C15EA9D978615CA3EC85609F6/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_A7F231EDC4AB602A5564B2DCCDEB3A9DBF76840A/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_ABE917AAF495EB4A550C77CE1A1142372F5CAF0B/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_C2F374D0720B4F63719641F764D57FCF07A43A75/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_C9C005F673B171B8BFB7F8303112C92FC2C8B7AA/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_D0E3914A078773AB474224AE0AE04D6EEAC77A8F/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_D349EE8F7DFB66A21C8C9F3F84142538B310F828/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_E70A070947C9F7A694110D1EC51C3EDAD95AEC59/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_E87E5132FB5D3870B01207FBD5255E29C6C66759/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_F21916F780C9134594597370F6699CF6386D205F/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/URI\_SHA\_1\_F68026A8DDD62B229CC03D90FA6AE0A61C96D7BE/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/http\_3A\_2F\_2Fschemas\_2Emicrosoft\_2Ecom\_2Foffice\_2F2006\_2Fdigsig/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/http\_3A\_2F\_2Furi\_2Eetsi\_2Eorg\_2F01903\_2Fv1\_2E3\_2E2\_23/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/http\_3A\_2F\_2Furi\_2Eetsi\_2Eorg\_2F01903\_2Fv1\_2E4\_2E1\_23/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2000\_2F09\_2Fxmldsig\_23/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aexcel/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aoffice/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Apowerpoint/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aword/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Avml/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/namespace/urn\_3Aschemas\_2Dpoi\_2Dapache\_2Dorg\_3Avmldrawing/ \| xmlns.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_1229D05FFE69BE6EDF447C33B5BEA84F9337F8E8/ \| CT\_5FAddress.xsb \| CT\_5FAggregation.xsb \| CT\_5FAxis.xsb \| CT\_5FAxisTitle.xsb \| CT\_5FAxisUnits.xsb \| CT\_5FAxisUnitsLabel.xsb \| CT\_5FBinning.xsb \| CT\_5FCategoryAxisScaling.xsb \| CT\_5FChart.xsb \| CT\_5FChartData.xsb \| CT\_5FChartSpace.xsb \| CT\_5FChartTitle.xsb \| CT\_5FClear.xsb \| CT\_5FCopyrights.xsb \| CT\_5FData.xsb \| CT\_5FDataId.xsb \| CT\_5FDataLabel.xsb \| CT\_5FDataLabelHidden.xsb \| CT\_5FDataLabelVisibilities.xsb \| CT\_5FDataLabels.xsb \| CT\_5FDataPoint.xsb \| CT\_5FExtension.xsb \| CT\_5FExtensionList.xsb \| CT\_5FExternalData.xsb \| CT\_5FExtremeValueColorPosition.xsb \| CT\_5FFormatOverride.xsb \| CT\_5FFormatOverrides.xsb \| CT\_5FFormula.xsb \| CT\_5FGeoCache.xsb \| CT\_5FGeoChildEntities.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_1229D05FFE69BE6EDF447C33B5BEA84F9337F8E8/ \| CT\_5FGeoChildEntitiesQuery.xsb \| CT\_5FGeoChildEntitiesQueryResult.xsb \| CT\_5FGeoChildEntitiesQueryResults.xsb \| CT\_5FGeoChildTypes.xsb \| CT\_5FGeoData.xsb \| CT\_5FGeoDataEntityQuery.xsb \| CT\_5FGeoDataEntityQueryResult.xsb \| CT\_5FGeoDataEntityQueryResults.xsb \| CT\_5FGeoDataPointQuery.xsb \| CT\_5FGeoDataPointToEntityQuery.xsb \| CT\_5FGeoDataPointToEntityQueryResult.xsb \| CT\_5FGeoDataPointToEntityQueryResults.xsb \| CT\_5FGeoEntity.xsb \| CT\_5FGeoHierarchyEntity.xsb \| CT\_5FGeoLocation.xsb \| CT\_5FGeoLocationQuery.xsb \| CT\_5FGeoLocationQueryResult.xsb \| CT\_5FGeoLocationQueryResults.xsb \| CT\_5FGeoLocations.xsb \| CT\_5FGeoParentEntitiesQuery.xsb \| CT\_5FGeoParentEntitiesQueryResult.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_1229D05FFE69BE6EDF447C33B5BEA84F9337F8E8/ \| CT\_5FGeoParentEntitiesQueryResults.xsb \| CT\_5FGeoParentEntity.xsb \| CT\_5FGeoPolygon.xsb \| CT\_5FGeoPolygons.xsb \| CT\_5FGeography.xsb \| CT\_5FGridlines.xsb \| CT\_5FHeaderFooter.xsb \| CT\_5FLegend.xsb \| CT\_5FNumberColorPosition.xsb \| CT\_5FNumberFormat.xsb \| CT\_5FNumericDimension.xsb \| CT\_5FNumericLevel.xsb \| CT\_5FNumericValue.xsb \| CT\_5FPageMargins.xsb \| CT\_5FPageSetup.xsb \| CT\_5FParentLabelLayout.xsb \| CT\_5FPercentageColorPosition.xsb \| CT\_5FPlotArea.xsb \| CT\_5FPlotAreaRegion.xsb \| CT\_5FPlotSurface.xsb \| CT\_5FPrintSettings.xsb \| CT\_5FRegionLabelLayout.xsb \| CT\_5FRelId.xsb \| CT\_5FSeries.xsb \| CT\_5FSeriesElementVisibilities.xsb \| CT\_5FSeriesLayoutProperties.xsb \| CT\_5FStatistics.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_1229D05FFE69BE6EDF447C33B5BEA84F9337F8E8/ \| CT\_5FStringDimension.xsb \| CT\_5FStringLevel.xsb \| CT\_5FStringValue.xsb \| CT\_5FSubtotalIndex.xsb \| CT\_5FSubtotals.xsb \| CT\_5FText.xsb \| CT\_5FTextData.xsb \| CT\_5FTickLabels.xsb \| CT\_5FTickMarks.xsb \| CT\_5FValueAxisScaling.xsb \| CT\_5FValueColorEndPosition.xsb \| CT\_5FValueColorMiddlePosition.xsb \| CT\_5FValueColorPositions.xsb \| CT\_5FValueColors.xsb \| ST\_5FAxisId.xsb \| ST\_5FAxisUnit.xsb \| ST\_5FDataId.xsb \| ST\_5FDataLabelPos.xsb \| ST\_5FDoubleOrAutomatic.xsb \| ST\_5FEntityType.xsb \| ST\_5FFormulaDirection.xsb \| ST\_5FGapWidthRatio.xsb \| ST\_5FGeoMappingLevel.xsb \| ST\_5FGeoProjectionType.xsb \| ST\_5FIntervalClosedSide.xsb \| ST\_5FNumericDimensionType.xsb \| ST\_5FPageOrientation.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_1229D05FFE69BE6EDF447C33B5BEA84F9337F8E8/ \| ST\_5FParentLabelLayout.xsb \| ST\_5FPosAlign.xsb \| ST\_5FQuartileMethod.xsb \| ST\_5FRegionLabelLayout.xsb \| ST\_5FSeriesLayout.xsb \| ST\_5FSidePos.xsb \| ST\_5FStringDimensionType.xsb \| ST\_5FTickMarksType.xsb \| ST\_5FValueAxisUnit.xsb \| ST\_5FValueColorPositionCount.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| CT\_5FAbstractNum.xsb \| CT\_5FAltChunk.xsb \| CT\_5FAltChunkPr.xsb \| CT\_5FAttr.xsb \| CT\_5FAutoCaption.xsb \| CT\_5FAutoCaptions.xsb \| CT\_5FBackground.xsb \| CT\_5FBase64Binary.xsb \| CT\_5FBdoContentRun.xsb \| CT\_5FBody.xsb \| CT\_5FBookmark.xsb \| CT\_5FBookmarkRange.xsb \| CT\_5FBorder.xsb \| CT\_5FBottomPageBorder.xsb \| CT\_5FBr.xsb \| CT\_5FCalendarType.xsb \| CT\_5FCaption.xsb \| CT\_5FCaptions.xsb \| CT\_5FCellMergeTrackChange.xsb \| CT\_5FCharacterSpacing.xsb \| CT\_5FCharset.xsb \| CT\_5FCnf.xsb \| CT\_5FColor.xsb \| CT\_5FColorSchemeMapping.xsb \| CT\_5FColumn.xsb \| CT\_5FColumns.xsb \| CT\_5FComment.xsb \| CT\_5FComments.xsb \| CT\_5FCompat.xsb \| CT\_5FCompatSetting.xsb \| CT\_5FControl.xsb \| CT\_5FCustomXmlBlock.xsb · C7 跨目录清单 13/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| CT\_5FCustomXmlCell.xsb \| CT\_5FCustomXmlPr.xsb \| CT\_5FCustomXmlRow.xsb \| CT\_5FCustomXmlRun.xsb \| CT\_5FDataBinding.xsb \| CT\_5FDecimalNumber.xsb \| CT\_5FDecimalNumberOrPrecent.xsb \| CT\_5FDirContentRun.xsb \| CT\_5FDiv.xsb \| CT\_5FDivBdr.xsb \| CT\_5FDivs.xsb \| CT\_5FDocDefaults.xsb \| CT\_5FDocGrid.xsb \| CT\_5FDocPart.xsb \| CT\_5FDocPartBehavior.xsb \| CT\_5FDocPartBehaviors.xsb \| CT\_5FDocPartCategory.xsb \| CT\_5FDocPartGallery.xsb \| CT\_5FDocPartName.xsb \| CT\_5FDocPartPr.xsb \| CT\_5FDocPartType.xsb \| CT\_5FDocPartTypes.xsb \| CT\_5FDocParts.xsb \| CT\_5FDocProtect.xsb \| CT\_5FDocRsids.xsb \| CT\_5FDocType.xsb \| CT\_5FDocVar.xsb \| CT\_5FDocVars.xsb \| CT\_5FDocument.xsb \| CT\_5FDocumentBase.xsb \| CT\_5FDrawing.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| CT\_5FEastAsianLayout.xsb \| CT\_5FEdnDocProps.xsb \| CT\_5FEdnPos.xsb \| CT\_5FEdnProps.xsb \| CT\_5FEm.xsb \| CT\_5FEmpty.xsb \| CT\_5FEndnotes.xsb \| CT\_5FFFCheckBox.xsb \| CT\_5FFFDDList.xsb \| CT\_5FFFData.xsb \| CT\_5FFFHelpText.xsb \| CT\_5FFFName.xsb \| CT\_5FFFStatusText.xsb \| CT\_5FFFTextInput.xsb \| CT\_5FFFTextType.xsb \| CT\_5FFitText.xsb \| CT\_5FFldChar.xsb \| CT\_5FFont.xsb \| CT\_5FFontFamily.xsb \| CT\_5FFontRel.xsb \| CT\_5FFontSig.xsb \| CT\_5FFonts.xsb \| CT\_5FFontsList.xsb \| CT\_5FFootnotes.xsb \| CT\_5FFrame.xsb \| CT\_5FFrameLayout.xsb \| CT\_5FFramePr.xsb \| CT\_5FFrameScrollbar.xsb \| CT\_5FFrameset.xsb \| CT\_5FFramesetSplitbar.xsb \| CT\_5FFtnDocProps.xsb \| CT\_5FFtnEdn.xsb \| CT\_5FFtnEdnRef.xsb \| CT\_5FFtnEdnSepRef.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| CT\_5FFtnPos.xsb \| CT\_5FFtnProps.xsb \| CT\_5FGlossaryDocument.xsb \| CT\_5FGuid.xsb \| CT\_5FHMerge.xsb \| CT\_5FHdrFtr.xsb \| CT\_5FHdrFtrRef.xsb \| CT\_5FHeaders.xsb \| CT\_5FHeight.xsb \| CT\_5FHighlight.xsb \| CT\_5FHpsMeasure.xsb \| CT\_5FHyperlink.xsb \| CT\_5FInd.xsb \| CT\_5FJc.xsb \| CT\_5FJcTable.xsb \| CT\_5FKinsoku.xsb \| CT\_5FLang.xsb \| CT\_5FLanguage.xsb \| CT\_5FLatentStyles.xsb \| CT\_5FLevelSuffix.xsb \| CT\_5FLevelText.xsb \| CT\_5FLineNumber.xsb \| CT\_5FLock.xsb \| CT\_5FLongHexNumber.xsb \| CT\_5FLsdException.xsb \| CT\_5FLvl.xsb \| CT\_5FLvlLegacy.xsb \| CT\_5FMacroName.xsb \| CT\_5FMailMerge.xsb \| CT\_5FMailMergeDataType.xsb \| CT\_5FMailMergeDest.xsb \| CT\_5FMailMergeDocType.xsb \| CT\_5FMailMergeOdsoFMDFieldType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| CT\_5FMailMergeSourceType.xsb \| CT\_5FMarkup.xsb \| CT\_5FMarkupRange.xsb \| CT\_5FMathCtrlDel.xsb \| CT\_5FMathCtrlIns.xsb \| CT\_5FMoveBookmark.xsb \| CT\_5FMultiLevelType.xsb \| CT\_5FNum.xsb \| CT\_5FNumFmt.xsb \| CT\_5FNumLvl.xsb \| CT\_5FNumPicBullet.xsb \| CT\_5FNumPr.xsb \| CT\_5FNumRestart.xsb \| CT\_5FNumbering.xsb \| CT\_5FObject.xsb \| CT\_5FObjectEmbed.xsb \| CT\_5FObjectLink.xsb \| CT\_5FOdso.xsb \| CT\_5FOdsoFieldMapData.xsb \| CT\_5FOnOff.xsb \| CT\_5FOptimizeForBrowser.xsb \| CT\_5FP.xsb \| CT\_5FPBdr.xsb \| CT\_5FPPr.xsb \| CT\_5FPPrBase.xsb \| CT\_5FPPrChange.xsb \| CT\_5FPPrDefault.xsb \| CT\_5FPPrGeneral.xsb \| CT\_5FPTab.xsb \| CT\_5FPageBorder.xsb \| CT\_5FPageBorders.xsb \| CT\_5FPageMar.xsb \| CT\_5FPageNumber.xsb \| CT\_5FPageSz.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| CT\_5FPanose.xsb \| CT\_5FPaperSource.xsb \| CT\_5FParaRPr.xsb \| CT\_5FParaRPrChange.xsb \| CT\_5FParaRPrOriginal.xsb \| CT\_5FPerm.xsb \| CT\_5FPermStart.xsb \| CT\_5FPicture.xsb \| CT\_5FPitch.xsb \| CT\_5FPixelsMeasure.xsb \| CT\_5FPlaceholder.xsb \| CT\_5FProof.xsb \| CT\_5FProofErr.xsb \| CT\_5FR.xsb \| CT\_5FRPr.xsb \| CT\_5FRPrChange.xsb \| CT\_5FRPrDefault.xsb \| CT\_5FRPrOriginal.xsb \| CT\_5FReadingModeInkLockDown.xsb \| CT\_5FRecipientData.xsb \| CT\_5FRecipients.xsb \| CT\_5FRel.xsb \| CT\_5FRow.xsb \| CT\_5FRuby.xsb \| CT\_5FRubyAlign.xsb \| CT\_5FRubyContent.xsb \| CT\_5FRubyPr.xsb \| CT\_5FRunTrackChange.xsb \| CT\_5FSaveThroughXslt.xsb \| CT\_5FSdtBlock.xsb \| CT\_5FSdtCell.xsb \| CT\_5FSdtComboBox.xsb \| CT\_5FSdtContentBlock.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| CT\_5FSdtContentCell.xsb \| CT\_5FSdtContentRow.xsb \| CT\_5FSdtContentRun.xsb \| CT\_5FSdtDate.xsb \| CT\_5FSdtDateMappingType.xsb \| CT\_5FSdtDocPart.xsb \| CT\_5FSdtDropDownList.xsb \| CT\_5FSdtEndPr.xsb \| CT\_5FSdtListItem.xsb \| CT\_5FSdtPr.xsb \| CT\_5FSdtRow.xsb \| CT\_5FSdtRun.xsb \| CT\_5FSdtText.xsb \| CT\_5FSectPr.xsb \| CT\_5FSectPrBase.xsb \| CT\_5FSectPrChange.xsb \| CT\_5FSectType.xsb \| CT\_5FSettings.xsb \| CT\_5FShapeDefaults.xsb \| CT\_5FShd.xsb \| CT\_5FSignedHpsMeasure.xsb \| CT\_5FSignedTwipsMeasure.xsb \| CT\_5FSimpleField.xsb \| CT\_5FSmartTagPr.xsb \| CT\_5FSmartTagRun.xsb \| CT\_5FSmartTagType.xsb \| CT\_5FSpacing.xsb \| CT\_5FString.xsb \| CT\_5FStyle.xsb \| CT\_5FStylePaneFilter.xsb \| CT\_5FStyleSort.xsb \| CT\_5FStyles.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| CT\_5FSym.xsb \| CT\_5FTabStop.xsb \| CT\_5FTabs.xsb \| CT\_5FTargetScreenSz.xsb \| CT\_5FTbl.xsb \| CT\_5FTblBorders.xsb \| CT\_5FTblCellMar.xsb \| CT\_5FTblGrid.xsb \| CT\_5FTblGridBase.xsb \| CT\_5FTblGridChange.xsb \| CT\_5FTblGridCol.xsb \| CT\_5FTblLayoutType.xsb \| CT\_5FTblLook.xsb \| CT\_5FTblOverlap.xsb \| CT\_5FTblPPr.xsb \| CT\_5FTblPr.xsb \| CT\_5FTblPrBase.xsb \| CT\_5FTblPrChange.xsb \| CT\_5FTblPrEx.xsb \| CT\_5FTblPrExBase.xsb \| CT\_5FTblPrExChange.xsb \| CT\_5FTblStylePr.xsb \| CT\_5FTblWidth.xsb \| CT\_5FTc.xsb \| CT\_5FTcBorders.xsb \| CT\_5FTcMar.xsb \| CT\_5FTcPr.xsb \| CT\_5FTcPrBase.xsb \| CT\_5FTcPrChange.xsb \| CT\_5FTcPrInner.xsb \| CT\_5FText.xsb \| CT\_5FTextAlignment.xsb \| CT\_5FTextDirection.xsb \| CT\_5FTextEffect.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| CT\_5FTextScale.xsb \| CT\_5FTextboxTightWrap.xsb \| CT\_5FTopPageBorder.xsb \| CT\_5FTrPr.xsb \| CT\_5FTrPrBase.xsb \| CT\_5FTrPrChange.xsb \| CT\_5FTrackChange.xsb \| CT\_5FTrackChangeNumbering.xsb \| CT\_5FTrackChangeRange.xsb \| CT\_5FTrackChangesView.xsb \| CT\_5FTwipsMeasure.xsb \| CT\_5FTxbxContent.xsb \| CT\_5FUnderline.xsb \| CT\_5FUnsignedDecimalNumber.xsb \| CT\_5FVMerge.xsb \| CT\_5FVerticalAlignRun.xsb \| CT\_5FVerticalJc.xsb \| CT\_5FView.xsb \| CT\_5FWebSettings.xsb \| CT\_5FWriteProtection.xsb \| CT\_5FWritingStyle.xsb \| CT\_5FZoom.xsb \| ST\_5FAnnotationVMerge.xsb \| ST\_5FBorder.xsb \| ST\_5FBrClear.xsb \| ST\_5FBrType.xsb \| ST\_5FCaptionPos.xsb \| ST\_5FChapterSep.xsb \| ST\_5FCharacterSpacing.xsb \| ST\_5FCnf.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| ST\_5FCombineBrackets.xsb \| ST\_5FDateTime.xsb \| ST\_5FDecimalNumber.xsb \| ST\_5FDecimalNumberOrPercent.xsb \| ST\_5FDirection.xsb \| ST\_5FDisplacedByCustomXml.xsb \| ST\_5FDocGrid.xsb \| ST\_5FDocPartBehavior.xsb \| ST\_5FDocPartGallery.xsb \| ST\_5FDocPartType.xsb \| ST\_5FDocProtect.xsb \| ST\_5FDocType.xsb \| ST\_5FDropCap.xsb \| ST\_5FEdGrp.xsb \| ST\_5FEdnPos.xsb \| ST\_5FEighthPointMeasure.xsb \| ST\_5FEm.xsb \| ST\_5FFFHelpTextVal.xsb \| ST\_5FFFName.xsb \| ST\_5FFFStatusTextVal.xsb \| ST\_5FFFTextType.xsb \| ST\_5FFldCharType.xsb \| ST\_5FFontFamily.xsb \| ST\_5FFrameLayout.xsb \| ST\_5FFrameScrollbar.xsb \| ST\_5FFtnEdn.xsb \| ST\_5FFtnPos.xsb \| ST\_5FHAnchor.xsb \| ST\_5FHdrFtr.xsb \| ST\_5FHeightRule.xsb \| ST\_5FHexColor.xsb · C7 跨目录清单 14/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| ST\_5FHexColorAuto.xsb \| ST\_5FHighlightColor.xsb \| ST\_5FHint.xsb \| ST\_5FHpsMeasure.xsb \| ST\_5FInfoTextType.xsb \| ST\_5FJc.xsb \| ST\_5FJcTable.xsb \| ST\_5FLevelSuffix.xsb \| ST\_5FLineNumberRestart.xsb \| ST\_5FLineSpacingRule.xsb \| ST\_5FLock.xsb \| ST\_5FLongHexNumber.xsb \| ST\_5FMacroName.xsb \| ST\_5FMailMergeDataType.xsb \| ST\_5FMailMergeDest.xsb \| ST\_5FMailMergeDocType.xsb \| ST\_5FMailMergeOdsoFMDFieldType.xsb \| ST\_5FMailMergeSourceType.xsb \| ST\_5FMeasurementOrPercent.xsb \| ST\_5FMerge.xsb \| ST\_5FMultiLevelType.xsb \| ST\_5FNumberFormat.xsb \| ST\_5FObjectDrawAspect.xsb \| ST\_5FObjectUpdateMode.xsb \| ST\_5FPTabAlignment.xsb \| ST\_5FPTabLeader.xsb \| ST\_5FPTabRelativeTo.xsb \| ST\_5FPageBorderDisplay.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| ST\_5FPageBorderOffset.xsb \| ST\_5FPageBorderZOrder.xsb \| ST\_5FPageOrientation.xsb \| ST\_5FPitch.xsb \| ST\_5FPixelsMeasure.xsb \| ST\_5FPointMeasure.xsb \| ST\_5FProof.xsb \| ST\_5FProofErr.xsb \| ST\_5FRestartNumber.xsb \| ST\_5FRubyAlign.xsb \| ST\_5FSdtDateMappingType.xsb \| ST\_5FSectionMark.xsb \| ST\_5FShd.xsb \| ST\_5FShortHexNumber.xsb \| ST\_5FSignedHpsMeasure.xsb \| ST\_5FSignedTwipsMeasure.xsb \| ST\_5FStyleSort.xsb \| ST\_5FStyleType.xsb \| ST\_5FTabJc.xsb \| ST\_5FTabTlc.xsb \| ST\_5FTargetScreenSz.xsb \| ST\_5FTblLayoutType.xsb \| ST\_5FTblOverlap.xsb \| ST\_5FTblStyleOverrideType.xsb \| ST\_5FTblWidth.xsb \| ST\_5FTextAlignment.xsb \| ST\_5FTextDirection.xsb \| ST\_5FTextEffect.xsb \| ST\_5FTextScale.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_19646AEC388215C989FB75EDE3F402FF063BA490/ \| ST\_5FTextScaleDecimal.xsb \| ST\_5FTextScalePercent.xsb \| ST\_5FTextboxTightWrap.xsb \| ST\_5FTheme.xsb \| ST\_5FThemeColor.xsb \| ST\_5FUcharHexNumber.xsb \| ST\_5FUnderline.xsb \| ST\_5FUnqualifiedPercentage.xsb \| ST\_5FVAnchor.xsb \| ST\_5FVerticalJc.xsb \| ST\_5FView.xsb \| ST\_5FWmlColorSchemeIndex.xsb \| ST\_5FWrap.xsb \| ST\_5FZoom.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_21AE78311217243493C959E7BC6804B99F72443F/ \| CT\_5FRelationship.xsb \| CT\_5FRelationships.xsb \| ST\_5FTargetMode.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_21E55976FC744A04B45A6F07A2B808D12BB559D1/ \| CT\_5FRelationshipReference.xsb \| CT\_5FRelationshipsGroupReference.xsb \| CT\_5FSignatureTime.xsb \| ST\_5FFormat.xsb \| ST\_5FValue.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_3F1B39D59FC2E95968148B4F8EDE62CCC507A6FC/ \| AttachedToolbars\_5FType.xsb \| AuthorEntry\_5FType.xsb \| AuthorList\_5FType.xsb \| AutoLinkComparison\_5FType.xsb \| CellDef\_5FType.xsb \| Cell\_5FType.xsb \| ColorEntry\_5FType.xsb \| Colors\_5FType.xsb \| CommentEntry\_5FType.xsb \| CommentList\_5FType.xsb \| Comments\_5FType.xsb \| Connect\_5FType.xsb \| Connects\_5FType.xsb \| CustomMenusFile\_5FType.xsb \| CustomToolbarsFile\_5FType.xsb \| DataColumn\_5FType.xsb \| DataColumns\_5FType.xsb \| DataConnection\_5FType.xsb \| DataConnections\_5FType.xsb \| DataRecordSet\_5FType.xsb \| DataRecordSets\_5FType.xsb \| Data\_5FType.xsb \| DocumentSettings\_5FType.xsb \| DocumentSheet\_5FType.xsb \| DynamicGridEnabled\_5FType.xsb \| EventItem\_5FType.xsb \| EventList\_5FType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_3F1B39D59FC2E95968148B4F8EDE62CCC507A6FC/ \| Extensions\_5FType.xsb \| FaceName\_5FType.xsb \| FaceNames\_5FType.xsb \| FooterCenter\_5FType.xsb \| FooterLeft\_5FType.xsb \| FooterMargin\_5FType.xsb \| FooterRight\_5FType.xsb \| ForeignData\_5FType.xsb \| FunctionDef\_5FType.xsb \| GlueSettings\_5FType.xsb \| HeaderCenter\_5FType.xsb \| HeaderFooterFont\_5FType.xsb \| HeaderFooter\_5FType.xsb \| HeaderLeft\_5FType.xsb \| HeaderMargin\_5FType.xsb \| HeaderRight\_5FType.xsb \| Icon\_5FType.xsb \| MasterShortcut\_5FType.xsb \| Master\_5FType.xsb \| Masters\_5FType.xsb \| PageContents\_5FType.xsb \| PageSheet\_5FType.xsb \| Page\_5FType.xsb \| Pages\_5FType.xsb \| PrimaryKey\_5FType.xsb \| ProtectBkgnds\_5FType.xsb \| ProtectMasters\_5FType.xsb \| ProtectShapes\_5FType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_3F1B39D59FC2E95968148B4F8EDE62CCC507A6FC/ \| ProtectStyles\_5FType.xsb \| PublishSettings\_5FType.xsb \| PublishedPage\_5FType.xsb \| RefBy\_5FType.xsb \| RefreshConflict\_5FType.xsb \| RefreshableData\_5FType.xsb \| Rel\_5FType.xsb \| RowDef\_5FType.xsb \| RowKeyValue\_5FType.xsb \| RowMap\_5FType.xsb \| Row\_5FType.xsb \| SectionDef\_5FType.xsb \| Section\_5FType.xsb \| ShapeSheet\_5FType.xsb \| Shapes\_5FType.xsb \| Sheet\_5FType.xsb \| SnapAngle\_5FType.xsb \| SnapAngles\_5FType.xsb \| SnapExtensions\_5FType.xsb \| SnapSettings\_5FType.xsb \| StyleSheet\_5FType.xsb \| StyleSheets\_5FType.xsb \| Text\_5FType.xsb \| Trigger\_5FType.xsb \| VisioDocument\_5FType.xsb \| cp\_5FType.xsb \| fld\_5FType.xsb \| pp\_5FType.xsb \| tp\_5FType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_49495484AA854302D08892401F85FCED20A7BD90/ \| CT\_5FAbsoluteAnchor.xsb \| CT\_5FAnchorClientData.xsb \| CT\_5FConnector.xsb \| CT\_5FConnectorNonVisual.xsb \| CT\_5FDrawing.xsb \| CT\_5FGraphicalObjectFrame.xsb \| CT\_5FGraphicalObjectFrameNonVisual.xsb \| CT\_5FGroupShape.xsb \| CT\_5FGroupShapeNonVisual.xsb \| CT\_5FMarker.xsb \| CT\_5FOneCellAnchor.xsb \| CT\_5FPicture.xsb \| CT\_5FPictureNonVisual.xsb \| CT\_5FRel.xsb \| CT\_5FShape.xsb \| CT\_5FShapeNonVisual.xsb \| CT\_5FTwoCellAnchor.xsb \| ST\_5FColID.xsb \| ST\_5FEditAs.xsb \| ST\_5FRowID.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_525852A6309B3D2A27787B1A7C2D04619A20B7F1/ \| CT\_5FArray.xsb \| CT\_5FEmpty.xsb \| CT\_5FNull.xsb \| CT\_5FVariant.xsb \| CT\_5FVector.xsb \| CT\_5FVstream.xsb \| ST\_5FArrayBaseType.xsb \| ST\_5FCy.xsb \| ST\_5FError.xsb \| ST\_5FVectorBaseType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_557A6E26821E70DDDD5059B7A94657AA9AA6F8ED/ \| CT\_5FProperties.xsb \| CT\_5FProperty.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_58B179B77080FCA9ECD7715B929FA131600E2D0E/ \| CT\_5FDatastoreItem.xsb \| CT\_5FDatastoreSchemaRef.xsb \| CT\_5FDatastoreSchemaRefs.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_5A02501B3DC2518DED64C496E0EBBD7AF1D280E1/ \| CT\_5FMention.xsb \| CT\_5FPerson.xsb \| CT\_5FPersonList.xsb \| CT\_5FThreadedComment.xsb \| CT\_5FThreadedCommentMentions.xsb \| CT\_5FThreadedComments.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_5EFC25B18958CA665491F7BD74832D9A9691CCBF/ \| CT\_5FAcc.xsb \| CT\_5FAccPr.xsb \| CT\_5FBar.xsb \| CT\_5FBarPr.xsb \| CT\_5FBorderBox.xsb \| CT\_5FBorderBoxPr.xsb \| CT\_5FBox.xsb \| CT\_5FBoxPr.xsb \| CT\_5FBreakBin.xsb \| CT\_5FBreakBinSub.xsb \| CT\_5FChar.xsb \| CT\_5FCtrlPr.xsb \| CT\_5FD.xsb \| CT\_5FDPr.xsb \| CT\_5FEqArr.xsb \| CT\_5FEqArrPr.xsb \| CT\_5FF.xsb \| CT\_5FFPr.xsb \| CT\_5FFType.xsb \| CT\_5FFunc.xsb \| CT\_5FFuncPr.xsb \| CT\_5FGroupChr.xsb \| CT\_5FGroupChrPr.xsb \| CT\_5FInteger2.xsb \| CT\_5FInteger255.xsb \| CT\_5FLimLoc.xsb \| CT\_5FLimLow.xsb \| CT\_5FLimLowPr.xsb \| CT\_5FLimUpp.xsb \| CT\_5FLimUppPr.xsb \| CT\_5FM.xsb \| CT\_5FMC.xsb \| CT\_5FMCPr.xsb \| CT\_5FMCS.xsb \| CT\_5FMPr.xsb \| CT\_5FMR.xsb \| CT\_5FManualBreak.xsb \| CT\_5FMathPr.xsb \| CT\_5FNary.xsb \| CT\_5FNaryPr.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_5EFC25B18958CA665491F7BD74832D9A9691CCBF/ \| CT\_5FOMath.xsb \| CT\_5FOMathArg.xsb \| CT\_5FOMathArgPr.xsb \| CT\_5FOMathJc.xsb \| CT\_5FOMathPara.xsb \| CT\_5FOMathParaPr.xsb \| CT\_5FOnOff.xsb \| CT\_5FPhant.xsb \| CT\_5FPhantPr.xsb \| CT\_5FR.xsb \| CT\_5FRPR.xsb \| CT\_5FRad.xsb \| CT\_5FRadPr.xsb \| CT\_5FSPre.xsb \| CT\_5FSPrePr.xsb \| CT\_5FSSub.xsb \| CT\_5FSSubPr.xsb \| CT\_5FSSubSup.xsb \| CT\_5FSSubSupPr.xsb \| CT\_5FSSup.xsb \| CT\_5FSSupPr.xsb \| CT\_5FScript.xsb \| CT\_5FShp.xsb \| CT\_5FSpacingRule.xsb \| CT\_5FString.xsb \| CT\_5FStyle.xsb \| CT\_5FText.xsb \| CT\_5FTopBot.xsb \| CT\_5FTwipsMeasure.xsb \| CT\_5FUnSignedInteger.xsb \| CT\_5FXAlign.xsb \| CT\_5FYAlign.xsb \| ST\_5FBreakBin.xsb \| ST\_5FBreakBinSub.xsb \| ST\_5FChar.xsb \| ST\_5FFType.xsb \| ST\_5FInteger2.xsb · C7 跨目录清单 15/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_5EFC25B18958CA665491F7BD74832D9A9691CCBF/ \| ST\_5FInteger255.xsb \| ST\_5FJc.xsb \| ST\_5FLimLoc.xsb \| ST\_5FScript.xsb \| ST\_5FShp.xsb \| ST\_5FSpacingRule.xsb \| ST\_5FStyle.xsb \| ST\_5FTopBot.xsb \| ST\_5FUnSignedInteger.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| CT\_5FArea3DChart.xsb \| CT\_5FAreaChart.xsb \| CT\_5FAreaSer.xsb \| CT\_5FAxDataSource.xsb \| CT\_5FAxPos.xsb \| CT\_5FAxisUnit.xsb \| CT\_5FBandFmt.xsb \| CT\_5FBandFmts.xsb \| CT\_5FBar3DChart.xsb \| CT\_5FBarChart.xsb \| CT\_5FBarDir.xsb \| CT\_5FBarGrouping.xsb \| CT\_5FBarSer.xsb \| CT\_5FBoolean.xsb \| CT\_5FBubbleChart.xsb \| CT\_5FBubbleScale.xsb \| CT\_5FBubbleSer.xsb \| CT\_5FBuiltInUnit.xsb \| CT\_5FCatAx.xsb \| CT\_5FChart.xsb \| CT\_5FChartLines.xsb \| CT\_5FChartSpace.xsb \| CT\_5FCrossBetween.xsb \| CT\_5FCrosses.xsb \| CT\_5FCustSplit.xsb \| CT\_5FDLbl.xsb \| CT\_5FDLblPos.xsb \| CT\_5FDLbls.xsb \| CT\_5FDPt.xsb \| CT\_5FDTable.xsb \| CT\_5FDateAx.xsb \| CT\_5FDepthPercent.xsb \| CT\_5FDispBlanksAs.xsb \| CT\_5FDispUnits.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| CT\_5FDispUnitsLbl.xsb \| CT\_5FDouble.xsb \| CT\_5FDoughnutChart.xsb \| CT\_5FErrBarType.xsb \| CT\_5FErrBars.xsb \| CT\_5FErrDir.xsb \| CT\_5FErrValType.xsb \| CT\_5FExtension.xsb \| CT\_5FExtensionList.xsb \| CT\_5FExternalData.xsb \| CT\_5FFirstSliceAng.xsb \| CT\_5FGapAmount.xsb \| CT\_5FGrouping.xsb \| CT\_5FHPercent.xsb \| CT\_5FHeaderFooter.xsb \| CT\_5FHoleSize.xsb \| CT\_5FLayout.xsb \| CT\_5FLayoutMode.xsb \| CT\_5FLayoutTarget.xsb \| CT\_5FLblAlgn.xsb \| CT\_5FLblOffset.xsb \| CT\_5FLegend.xsb \| CT\_5FLegendEntry.xsb \| CT\_5FLegendPos.xsb \| CT\_5FLine3DChart.xsb \| CT\_5FLineChart.xsb \| CT\_5FLineSer.xsb \| CT\_5FLogBase.xsb \| CT\_5FLvl.xsb \| CT\_5FManualLayout.xsb \| CT\_5FMarker.xsb \| CT\_5FMarkerSize.xsb \| CT\_5FMarkerStyle.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| CT\_5FMultiLvlStrData.xsb \| CT\_5FMultiLvlStrRef.xsb \| CT\_5FNumData.xsb \| CT\_5FNumDataSource.xsb \| CT\_5FNumFmt.xsb \| CT\_5FNumRef.xsb \| CT\_5FNumVal.xsb \| CT\_5FOfPieChart.xsb \| CT\_5FOfPieType.xsb \| CT\_5FOrder.xsb \| CT\_5FOrientation.xsb \| CT\_5FOverlap.xsb \| CT\_5FPageMargins.xsb \| CT\_5FPageSetup.xsb \| CT\_5FPeriod.xsb \| CT\_5FPerspective.xsb \| CT\_5FPictureFormat.xsb \| CT\_5FPictureOptions.xsb \| CT\_5FPictureStackUnit.xsb \| CT\_5FPie3DChart.xsb \| CT\_5FPieChart.xsb \| CT\_5FPieSer.xsb \| CT\_5FPivotFmt.xsb \| CT\_5FPivotFmts.xsb \| CT\_5FPivotSource.xsb \| CT\_5FPlotArea.xsb \| CT\_5FPrintSettings.xsb \| CT\_5FProtection.xsb \| CT\_5FRadarChart.xsb \| CT\_5FRadarSer.xsb \| CT\_5FRadarStyle.xsb \| CT\_5FRelId.xsb \| CT\_5FRotX.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| CT\_5FRotY.xsb \| CT\_5FScaling.xsb \| CT\_5FScatterChart.xsb \| CT\_5FScatterSer.xsb \| CT\_5FScatterStyle.xsb \| CT\_5FSecondPieSize.xsb \| CT\_5FSerAx.xsb \| CT\_5FSerTx.xsb \| CT\_5FShape.xsb \| CT\_5FSizeRepresents.xsb \| CT\_5FSkip.xsb \| CT\_5FSplitType.xsb \| CT\_5FStockChart.xsb \| CT\_5FStrData.xsb \| CT\_5FStrRef.xsb \| CT\_5FStrVal.xsb \| CT\_5FStyle.xsb \| CT\_5FSurface.xsb \| CT\_5FSurface3DChart.xsb \| CT\_5FSurfaceChart.xsb \| CT\_5FSurfaceSer.xsb \| CT\_5FTextLanguageID.xsb \| CT\_5FThickness.xsb \| CT\_5FTickLblPos.xsb \| CT\_5FTickMark.xsb \| CT\_5FTimeUnit.xsb \| CT\_5FTitle.xsb \| CT\_5FTrendline.xsb \| CT\_5FTrendlineLbl.xsb \| CT\_5FTrendlineType.xsb \| CT\_5FTx.xsb \| CT\_5FUnsignedInt.xsb \| CT\_5FUpDownBar.xsb \| CT\_5FUpDownBars.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| CT\_5FValAx.xsb \| CT\_5FView3D.xsb \| ST\_5FAxPos.xsb \| ST\_5FAxisUnit.xsb \| ST\_5FBarDir.xsb \| ST\_5FBarGrouping.xsb \| ST\_5FBubbleScale.xsb \| ST\_5FBubbleScalePercent.xsb \| ST\_5FBubbleScaleUInt.xsb \| ST\_5FBuiltInUnit.xsb \| ST\_5FCrossBetween.xsb \| ST\_5FCrosses.xsb \| ST\_5FDLblPos.xsb \| ST\_5FDepthPercent.xsb \| ST\_5FDepthPercentUShort.xsb \| ST\_5FDepthPercentWithSymbol.xsb \| ST\_5FDispBlanksAs.xsb \| ST\_5FErrBarType.xsb \| ST\_5FErrDir.xsb \| ST\_5FErrValType.xsb \| ST\_5FFirstSliceAng.xsb \| ST\_5FGapAmount.xsb \| ST\_5FGapAmountPercent.xsb \| ST\_5FGapAmountUShort.xsb \| ST\_5FGrouping.xsb \| ST\_5FHPercent.xsb \| ST\_5FHPercentUShort.xsb \| ST\_5FHPercentWithSymbol.xsb \| ST\_5FHoleSize.xsb \| ST\_5FHoleSizePercent.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| ST\_5FHoleSizeUByte.xsb \| ST\_5FLayoutMode.xsb \| ST\_5FLayoutTarget.xsb \| ST\_5FLblAlgn.xsb \| ST\_5FLblOffset.xsb \| ST\_5FLblOffsetPercent.xsb \| ST\_5FLblOffsetUShort.xsb \| ST\_5FLegendPos.xsb \| ST\_5FLogBase.xsb \| ST\_5FMarkerSize.xsb \| ST\_5FMarkerStyle.xsb \| ST\_5FOfPieType.xsb \| ST\_5FOrder.xsb \| ST\_5FOrientation.xsb \| ST\_5FOverlap.xsb \| ST\_5FOverlapByte.xsb \| ST\_5FOverlapPercent.xsb \| ST\_5FPageSetupOrientation.xsb \| ST\_5FPeriod.xsb \| ST\_5FPerspective.xsb \| ST\_5FPictureFormat.xsb \| ST\_5FPictureStackUnit.xsb \| ST\_5FRadarStyle.xsb \| ST\_5FRotX.xsb \| ST\_5FRotY.xsb \| ST\_5FScatterStyle.xsb \| ST\_5FSecondPieSize.xsb \| ST\_5FSecondPieSizePercent.xsb \| ST\_5FSecondPieSizeUShort.xsb \| ST\_5FShape.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_6081D3567B633D0102A6082D6958CC7332114C3B/ \| ST\_5FSizeRepresents.xsb \| ST\_5FSkip.xsb \| ST\_5FSplitType.xsb \| ST\_5FStyle.xsb \| ST\_5FThickness.xsb \| ST\_5FThicknessPercent.xsb \| ST\_5FTickLblPos.xsb \| ST\_5FTickMark.xsb \| ST\_5FTimeUnit.xsb \| ST\_5FTrendlineType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_61BF325A639B4B55F004401A9008F7F874C77855/ \| ST\_5FAlgClass.xsb \| ST\_5FAlgType.xsb \| ST\_5FCalendarType.xsb \| ST\_5FColorType.xsb \| ST\_5FConformanceClass.xsb \| ST\_5FCryptProv.xsb \| ST\_5FFixedPercentage.xsb \| ST\_5FGuid.xsb \| ST\_5FHexColorRGB.xsb \| ST\_5FLang.xsb \| ST\_5FOnOff.xsb \| ST\_5FOnOff1.xsb \| ST\_5FPanose.xsb \| ST\_5FPercentage.xsb \| ST\_5FPositiveFixedPercentage.xsb \| ST\_5FPositivePercentage.xsb \| ST\_5FPositiveUniversalMeasure.xsb \| ST\_5FString.xsb \| ST\_5FTrueFalse.xsb \| ST\_5FTrueFalseBlank.xsb \| ST\_5FTwipsMeasure.xsb \| ST\_5FUniversalMeasure.xsb \| ST\_5FUnsignedDecimalNumber.xsb \| ST\_5FVerticalAlignRun.xsb \| ST\_5FXAlign.xsb \| ST\_5FXmlName.xsb \| ST\_5FXstring.xsb \| ST\_5FYAlign.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FAuthors.xsb \| CT\_5FAutoFilter.xsb \| CT\_5FAutoSortScope.xsb \| CT\_5FBookView.xsb \| CT\_5FBookViews.xsb \| CT\_5FBoolean.xsb \| CT\_5FBooleanProperty.xsb \| CT\_5FBorder.xsb \| CT\_5FBorderPr.xsb \| CT\_5FBorders.xsb \| CT\_5FBreak.xsb \| CT\_5FCacheField.xsb \| CT\_5FCacheFields.xsb \| CT\_5FCacheHierarchies.xsb \| CT\_5FCacheHierarchy.xsb \| CT\_5FCacheSource.xsb \| CT\_5FCalcCell.xsb \| CT\_5FCalcChain.xsb \| CT\_5FCalcPr.xsb \| CT\_5FCalculatedItem.xsb \| CT\_5FCalculatedItems.xsb \| CT\_5FCalculatedMember.xsb \| CT\_5FCalculatedMembers.xsb \| CT\_5FCell.xsb \| CT\_5FCellAlignment.xsb \| CT\_5FCellFormula.xsb \| CT\_5FCellProtection.xsb \| CT\_5FCellSmartTag.xsb \| CT\_5FCellSmartTagPr.xsb \| CT\_5FCellSmartTags.xsb \| CT\_5FCellStyle.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FCellStyleXfs.xsb \| CT\_5FCellStyles.xsb \| CT\_5FCellWatch.xsb \| CT\_5FCellWatches.xsb \| CT\_5FCellXfs.xsb \| CT\_5FCfRule.xsb \| CT\_5FCfvo.xsb \| CT\_5FChartFormat.xsb \| CT\_5FChartFormats.xsb \| CT\_5FChartsheet.xsb \| CT\_5FChartsheetPr.xsb \| CT\_5FChartsheetProtection.xsb \| CT\_5FChartsheetView.xsb \| CT\_5FChartsheetViews.xsb \| CT\_5FCol.xsb \| CT\_5FColFields.xsb \| CT\_5FColHierarchiesUsage.xsb \| CT\_5FColor.xsb \| CT\_5FColorFilter.xsb \| CT\_5FColorScale.xsb \| CT\_5FColors.xsb \| CT\_5FCols.xsb \| CT\_5FComment.xsb \| CT\_5FCommentList.xsb \| CT\_5FCommentPr.xsb \| CT\_5FComments.xsb \| CT\_5FConditionalFormat.xsb \| CT\_5FConditionalFormats.xsb \| CT\_5FConditionalFormatting.xsb \| CT\_5FConnection.xsb \| CT\_5FConnections.xsb · C7 跨目录清单 16/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FConsolidation.xsb \| CT\_5FControl.xsb \| CT\_5FControlPr.xsb \| CT\_5FControls.xsb \| CT\_5FCsPageSetup.xsb \| CT\_5FCustomChartsheetView.xsb \| CT\_5FCustomChartsheetViews.xsb \| CT\_5FCustomFilter.xsb \| CT\_5FCustomFilters.xsb \| CT\_5FCustomProperties.xsb \| CT\_5FCustomProperty.xsb \| CT\_5FCustomSheetView.xsb \| CT\_5FCustomSheetViews.xsb \| CT\_5FCustomWorkbookView.xsb \| CT\_5FCustomWorkbookViews.xsb \| CT\_5FDataBar.xsb \| CT\_5FDataBinding.xsb \| CT\_5FDataConsolidate.xsb \| CT\_5FDataField.xsb \| CT\_5FDataFields.xsb \| CT\_5FDataRef.xsb \| CT\_5FDataRefs.xsb \| CT\_5FDataValidation.xsb \| CT\_5FDataValidations.xsb \| CT\_5FDateGroupItem.xsb \| CT\_5FDateTime.xsb \| CT\_5FDbPr.xsb \| CT\_5FDdeItem.xsb \| CT\_5FDdeItems.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FDdeLink.xsb \| CT\_5FDdeValue.xsb \| CT\_5FDdeValues.xsb \| CT\_5FDefinedName.xsb \| CT\_5FDefinedNames.xsb \| CT\_5FDeletedField.xsb \| CT\_5FDialogsheet.xsb \| CT\_5FDimensions.xsb \| CT\_5FDiscretePr.xsb \| CT\_5FDrawing.xsb \| CT\_5FDrawingHF.xsb \| CT\_5FDxf.xsb \| CT\_5FDxfs.xsb \| CT\_5FDynamicFilter.xsb \| CT\_5FError.xsb \| CT\_5FExtension.xsb \| CT\_5FExtensionList.xsb \| CT\_5FExternalBook.xsb \| CT\_5FExternalCell.xsb \| CT\_5FExternalDefinedName.xsb \| CT\_5FExternalDefinedNames.xsb \| CT\_5FExternalLink.xsb \| CT\_5FExternalReference.xsb \| CT\_5FExternalReferences.xsb \| CT\_5FExternalRow.xsb \| CT\_5FExternalSheetData.xsb \| CT\_5FExternalSheetDataSet.xsb \| CT\_5FExternalSheetName.xsb \| CT\_5FExternalSheetNames.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FField.xsb \| CT\_5FFieldGroup.xsb \| CT\_5FFieldUsage.xsb \| CT\_5FFieldsUsage.xsb \| CT\_5FFileRecoveryPr.xsb \| CT\_5FFileSharing.xsb \| CT\_5FFileVersion.xsb \| CT\_5FFill.xsb \| CT\_5FFills.xsb \| CT\_5FFilter.xsb \| CT\_5FFilterColumn.xsb \| CT\_5FFilters.xsb \| CT\_5FFont.xsb \| CT\_5FFontFamily.xsb \| CT\_5FFontName.xsb \| CT\_5FFontScheme.xsb \| CT\_5FFontSize.xsb \| CT\_5FFonts.xsb \| CT\_5FFormat.xsb \| CT\_5FFormats.xsb \| CT\_5FFunctionGroup.xsb \| CT\_5FFunctionGroups.xsb \| CT\_5FFutureMetadata.xsb \| CT\_5FFutureMetadataBlock.xsb \| CT\_5FGradientFill.xsb \| CT\_5FGradientStop.xsb \| CT\_5FGroupItems.xsb \| CT\_5FGroupLevel.xsb \| CT\_5FGroupLevels.xsb \| CT\_5FGroupMember.xsb \| CT\_5FGroupMembers.xsb \| CT\_5FGroups.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FHeaderFooter.xsb \| CT\_5FHierarchyUsage.xsb \| CT\_5FHyperlink.xsb \| CT\_5FHyperlinks.xsb \| CT\_5FI.xsb \| CT\_5FIconFilter.xsb \| CT\_5FIconSet.xsb \| CT\_5FIgnoredError.xsb \| CT\_5FIgnoredErrors.xsb \| CT\_5FIndex.xsb \| CT\_5FIndexedColors.xsb \| CT\_5FInputCells.xsb \| CT\_5FIntProperty.xsb \| CT\_5FItem.xsb \| CT\_5FItems.xsb \| CT\_5FLegacyDrawing.xsb \| CT\_5FLevelGroup.xsb \| CT\_5FLocation.xsb \| CT\_5FMRUColors.xsb \| CT\_5FMacrosheet.xsb \| CT\_5FMap.xsb \| CT\_5FMapInfo.xsb \| CT\_5FMdx.xsb \| CT\_5FMdxKPI.xsb \| CT\_5FMdxMemeberProp.xsb \| CT\_5FMdxMetadata.xsb \| CT\_5FMdxSet.xsb \| CT\_5FMdxTuple.xsb \| CT\_5FMeasureDimensionMap.xsb \| CT\_5FMeasureDimensionMaps.xsb \| CT\_5FMeasureGroup.xsb \| CT\_5FMeasureGroups.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FMember.xsb \| CT\_5FMemberProperties.xsb \| CT\_5FMemberProperty.xsb \| CT\_5FMembers.xsb \| CT\_5FMergeCell.xsb \| CT\_5FMergeCells.xsb \| CT\_5FMetadata.xsb \| CT\_5FMetadataBlock.xsb \| CT\_5FMetadataBlocks.xsb \| CT\_5FMetadataRecord.xsb \| CT\_5FMetadataStringIndex.xsb \| CT\_5FMetadataStrings.xsb \| CT\_5FMetadataType.xsb \| CT\_5FMetadataTypes.xsb \| CT\_5FMissing.xsb \| CT\_5FNumFmt.xsb \| CT\_5FNumFmts.xsb \| CT\_5FNumber.xsb \| CT\_5FObjectAnchor.xsb \| CT\_5FObjectPr.xsb \| CT\_5FOlapPr.xsb \| CT\_5FOleItem.xsb \| CT\_5FOleItems.xsb \| CT\_5FOleLink.xsb \| CT\_5FOleObject.xsb \| CT\_5FOleObjects.xsb \| CT\_5FOleSize.xsb \| CT\_5FOutlinePr.xsb \| CT\_5FPCDKPI.xsb \| CT\_5FPCDKPIs.xsb \| CT\_5FPCDSCPage.xsb \| CT\_5FPCDSDTCEntries.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FPageBreak.xsb \| CT\_5FPageField.xsb \| CT\_5FPageFields.xsb \| CT\_5FPageItem.xsb \| CT\_5FPageMargins.xsb \| CT\_5FPageSetUpPr.xsb \| CT\_5FPageSetup.xsb \| CT\_5FPages.xsb \| CT\_5FPane.xsb \| CT\_5FParameter.xsb \| CT\_5FParameters.xsb \| CT\_5FPatternFill.xsb \| CT\_5FPhoneticPr.xsb \| CT\_5FPhoneticRun.xsb \| CT\_5FPivotArea.xsb \| CT\_5FPivotAreaReference.xsb \| CT\_5FPivotAreaReferences.xsb \| CT\_5FPivotAreas.xsb \| CT\_5FPivotCache.xsb \| CT\_5FPivotCacheDefinition.xsb \| CT\_5FPivotCacheRecords.xsb \| CT\_5FPivotCaches.xsb \| CT\_5FPivotDimension.xsb \| CT\_5FPivotField.xsb \| CT\_5FPivotFields.xsb \| CT\_5FPivotFilter.xsb \| CT\_5FPivotFilters.xsb \| CT\_5FPivotHierarchies.xsb \| CT\_5FPivotHierarchy.xsb \| CT\_5FPivotSelection.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FPivotTableStyle.xsb \| CT\_5FPrintOptions.xsb \| CT\_5FProtectedRange.xsb \| CT\_5FProtectedRanges.xsb \| CT\_5FQuery.xsb \| CT\_5FQueryCache.xsb \| CT\_5FQueryTable.xsb \| CT\_5FQueryTableDeletedFields.xsb \| CT\_5FQueryTableField.xsb \| CT\_5FQueryTableFields.xsb \| CT\_5FQueryTableRefresh.xsb \| CT\_5FRElt.xsb \| CT\_5FRPrElt.xsb \| CT\_5FRangePr.xsb \| CT\_5FRangeSet.xsb \| CT\_5FRangeSets.xsb \| CT\_5FRecord.xsb \| CT\_5FReviewed.xsb \| CT\_5FReviewedRevisions.xsb \| CT\_5FRevisionAutoFormatting.xsb \| CT\_5FRevisionCellChange.xsb \| CT\_5FRevisionComment.xsb \| CT\_5FRevisionConflict.xsb \| CT\_5FRevisionCustomView.xsb \| CT\_5FRevisionDefinedName.xsb \| CT\_5FRevisionFormatting.xsb \| CT\_5FRevisionHeader.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FRevisionHeaders.xsb \| CT\_5FRevisionInsertSheet.xsb \| CT\_5FRevisionMove.xsb \| CT\_5FRevisionQueryTableField.xsb \| CT\_5FRevisionRowColumn.xsb \| CT\_5FRevisionSheetRename.xsb \| CT\_5FRevisions.xsb \| CT\_5FRgbColor.xsb \| CT\_5FRow.xsb \| CT\_5FRowFields.xsb \| CT\_5FRowHierarchiesUsage.xsb \| CT\_5FRst.xsb \| CT\_5FScenario.xsb \| CT\_5FScenarios.xsb \| CT\_5FSchema.xsb \| CT\_5FSelection.xsb \| CT\_5FServerFormat.xsb \| CT\_5FServerFormats.xsb \| CT\_5FSet.xsb \| CT\_5FSets.xsb \| CT\_5FSharedItems.xsb \| CT\_5FSharedUser.xsb \| CT\_5FSheet.xsb \| CT\_5FSheetBackgroundPicture.xsb \| CT\_5FSheetCalcPr.xsb \| CT\_5FSheetData.xsb \| CT\_5FSheetDimension.xsb \| CT\_5FSheetFormatPr.xsb \| CT\_5FSheetId.xsb \| CT\_5FSheetIdMap.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FSheetPr.xsb \| CT\_5FSheetProtection.xsb \| CT\_5FSheetView.xsb \| CT\_5FSheetViews.xsb \| CT\_5FSheets.xsb \| CT\_5FSingleXmlCell.xsb \| CT\_5FSingleXmlCells.xsb \| CT\_5FSmartTagPr.xsb \| CT\_5FSmartTagType.xsb \| CT\_5FSmartTagTypes.xsb \| CT\_5FSmartTags.xsb \| CT\_5FSortCondition.xsb \| CT\_5FSortState.xsb \| CT\_5FSst.xsb \| CT\_5FString.xsb \| CT\_5FStylesheet.xsb \| CT\_5FTable.xsb \| CT\_5FTableColumn.xsb \| CT\_5FTableColumns.xsb \| CT\_5FTableFormula.xsb \| CT\_5FTableMissing.xsb \| CT\_5FTablePart.xsb \| CT\_5FTableParts.xsb \| CT\_5FTableStyle.xsb \| CT\_5FTableStyleElement.xsb \| CT\_5FTableStyleInfo.xsb \| CT\_5FTableStyles.xsb \| CT\_5FTables.xsb \| CT\_5FTextField.xsb \| CT\_5FTextFields.xsb \| CT\_5FTextPr.xsb \| CT\_5FTop10.xsb · C7 跨目录清单 17/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FTuple.xsb \| CT\_5FTupleCache.xsb \| CT\_5FTuples.xsb \| CT\_5FUnderlineProperty.xsb \| CT\_5FUndoInfo.xsb \| CT\_5FUsers.xsb \| CT\_5FVerticalAlignFontProperty.xsb \| CT\_5FVolMain.xsb \| CT\_5FVolTopic.xsb \| CT\_5FVolTopicRef.xsb \| CT\_5FVolType.xsb \| CT\_5FVolTypes.xsb \| CT\_5FWebPr.xsb \| CT\_5FWebPublishItem.xsb \| CT\_5FWebPublishItems.xsb \| CT\_5FWebPublishObject.xsb \| CT\_5FWebPublishObjects.xsb \| CT\_5FWebPublishing.xsb \| CT\_5FWorkbook.xsb \| CT\_5FWorkbookPr.xsb \| CT\_5FWorkbookProtection.xsb \| CT\_5FWorksheet.xsb \| CT\_5FWorksheetSource.xsb \| CT\_5FX.xsb \| CT\_5FXStringElement.xsb \| CT\_5FXf.xsb \| CT\_5FXmlCellPr.xsb \| CT\_5FXmlColumnPr.xsb \| CT\_5FXmlPr.xsb \| CT\_5FcolItems.xsb \| CT\_5FpivotTableDefinition.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| CT\_5FrowItems.xsb \| ST\_5FAxis.xsb \| ST\_5FBorderId.xsb \| ST\_5FBorderStyle.xsb \| ST\_5FCalcMode.xsb \| ST\_5FCellComments.xsb \| ST\_5FCellFormulaType.xsb \| ST\_5FCellRef.xsb \| ST\_5FCellSpan.xsb \| ST\_5FCellSpans.xsb \| ST\_5FCellStyleXfId.xsb \| ST\_5FCellType.xsb \| ST\_5FCfType.xsb \| ST\_5FCfvoType.xsb \| ST\_5FComments.xsb \| ST\_5FConditionalFormattingOperator.xsb \| ST\_5FCredMethod.xsb \| ST\_5FDataConsolidateFunction.xsb \| ST\_5FDataValidationErrorStyle.xsb \| ST\_5FDataValidationImeMode.xsb \| ST\_5FDataValidationOperator.xsb \| ST\_5FDataValidationType.xsb \| ST\_5FDateTimeGrouping.xsb \| ST\_5FDdeValueType.xsb \| ST\_5FDvAspect.xsb \| ST\_5FDxfId.xsb \| ST\_5FDynamicFilterType.xsb \| ST\_5FExternalConnectionType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| ST\_5FFieldSortType.xsb \| ST\_5FFileType.xsb \| ST\_5FFillId.xsb \| ST\_5FFilterOperator.xsb \| ST\_5FFontFamily.xsb \| ST\_5FFontId.xsb \| ST\_5FFontScheme.xsb \| ST\_5FFormatAction.xsb \| ST\_5FFormula.xsb \| ST\_5FFormulaExpression.xsb \| ST\_5FGradientType.xsb \| ST\_5FGroupBy.xsb \| ST\_5FGrowShrinkType.xsb \| ST\_5FHorizontalAlignment.xsb \| ST\_5FHtmlFmt.xsb \| ST\_5FIconSetType.xsb \| ST\_5FItemType.xsb \| ST\_5FMdxFunctionType.xsb \| ST\_5FMdxKPIProperty.xsb \| ST\_5FMdxSetOrder.xsb \| ST\_5FNumFmtId.xsb \| ST\_5FObjects.xsb \| ST\_5FOleUpdate.xsb \| ST\_5FOrientation.xsb \| ST\_5FPageOrder.xsb \| ST\_5FPane.xsb \| ST\_5FPaneState.xsb \| ST\_5FParameterType.xsb \| ST\_5FPatternType.xsb \| ST\_5FPhoneticAlignment.xsb \| ST\_5FPhoneticType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| ST\_5FPivotAreaType.xsb \| ST\_5FPivotFilterType.xsb \| ST\_5FPrintError.xsb \| ST\_5FQualifier.xsb \| ST\_5FRef.xsb \| ST\_5FRefA.xsb \| ST\_5FRefMode.xsb \| ST\_5FRevisionAction.xsb \| ST\_5FScope.xsb \| ST\_5FSheetState.xsb \| ST\_5FSheetViewType.xsb \| ST\_5FShowDataAs.xsb \| ST\_5FSmartTagShow.xsb \| ST\_5FSortBy.xsb \| ST\_5FSortMethod.xsb \| ST\_5FSortType.xsb \| ST\_5FSourceType.xsb \| ST\_5FSqref.xsb \| ST\_5FTableStyleType.xsb \| ST\_5FTableType.xsb \| ST\_5FTargetScreenSize.xsb \| ST\_5FTextHAlign.xsb \| ST\_5FTextRotation.xsb \| ST\_5FTextVAlign.xsb \| ST\_5FTimePeriod.xsb \| ST\_5FTotalsRowFunction.xsb \| ST\_5FType.xsb \| ST\_5FUnderlineValues.xsb \| ST\_5FUnsignedIntHex.xsb \| ST\_5FUnsignedShortHex.xsb \| ST\_5FUpdateLinks.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_640FACC0F3ED2458258952465E2A4DCFAE01C1D6/ \| ST\_5FVerticalAlignment.xsb \| ST\_5FVisibility.xsb \| ST\_5FVolDepType.xsb \| ST\_5FVolValueType.xsb \| ST\_5FWebSourceType.xsb \| ST\_5FXmlDataType.xsb \| ST\_5FrwColActionType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_684A05BC682D945E123E8592D8AFCAE5025794C2/ \| CT\_5FAdditionalCharacteristics.xsb \| CT\_5FCharacteristic.xsb \| ST\_5FRelation.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_840C460503941F8CFB82BEE2733EDA000FE70AD8/ \| CT\_5FBevel.xsb \| CT\_5FCamera.xsb \| CT\_5FColor.xsb \| CT\_5FDefaultImageDpi.xsb \| CT\_5FFillTextEffect.xsb \| CT\_5FGlow.xsb \| CT\_5FGradientFillProperties.xsb \| CT\_5FGradientStop.xsb \| CT\_5FGradientStopList.xsb \| CT\_5FLigatures.xsb \| CT\_5FLightRig.xsb \| CT\_5FLineJoinMiterProperties.xsb \| CT\_5FLinearShadeProperties.xsb \| CT\_5FLongHexNumber.xsb \| CT\_5FNumForm.xsb \| CT\_5FNumSpacing.xsb \| CT\_5FOnOff.xsb \| CT\_5FPathShadeProperties.xsb \| CT\_5FPercentage.xsb \| CT\_5FPositiveFixedPercentage.xsb \| CT\_5FPositivePercentage.xsb \| CT\_5FPresetLineDashProperties.xsb \| CT\_5FProps3D.xsb \| CT\_5FReflection.xsb \| CT\_5FRelativeRect.xsb \| CT\_5FSRgbColor.xsb \| CT\_5FScene3D.xsb \| CT\_5FSchemeColor.xsb \| CT\_5FSdtCheckbox.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_840C460503941F8CFB82BEE2733EDA000FE70AD8/ \| CT\_5FSdtCheckboxSymbol.xsb \| CT\_5FShadow.xsb \| CT\_5FSolidColorFillProperties.xsb \| CT\_5FSphereCoords.xsb \| CT\_5FStyleSet.xsb \| CT\_5FStylisticSets.xsb \| CT\_5FTextOutlineEffect.xsb \| ST\_5FBevelPresetType.xsb \| ST\_5FCompoundLine.xsb \| ST\_5FLigatures.xsb \| ST\_5FLightRigDirection.xsb \| ST\_5FLightRigType.xsb \| ST\_5FLineCap.xsb \| ST\_5FNumForm.xsb \| ST\_5FNumSpacing.xsb \| ST\_5FOnOff.xsb \| ST\_5FPathShadeType.xsb \| ST\_5FPenAlignment.xsb \| ST\_5FPresetCameraType.xsb \| ST\_5FPresetLineDashVal.xsb \| ST\_5FPresetMaterialType.xsb \| ST\_5FRectAlignment.xsb \| ST\_5FSchemeColorVal.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_97EF7426BBB0353101D193BE057C38033EAF2D7A/ \| ST\_5FRelationshipId.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_9FB7786FA089A8A11964DB761E62C6C348F9F59C/ \| CT\_5FAbsSizeAnchor.xsb \| CT\_5FConnector.xsb \| CT\_5FConnectorNonVisual.xsb \| CT\_5FDrawing.xsb \| CT\_5FGraphicFrame.xsb \| CT\_5FGraphicFrameNonVisual.xsb \| CT\_5FGroupShape.xsb \| CT\_5FGroupShapeNonVisual.xsb \| CT\_5FMarker.xsb \| CT\_5FPicture.xsb \| CT\_5FPictureNonVisual.xsb \| CT\_5FRelSizeAnchor.xsb \| CT\_5FShape.xsb \| CT\_5FShapeNonVisual.xsb \| ST\_5FMarkerCoordinate.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_A456335FE27DE6D6629CAA77489C5BB9DB732798/ \| CT\_5FCategoryFilterException.xsb \| CT\_5FCategoryFilterExceptions.xsb \| CT\_5FDataLabelFieldTable.xsb \| CT\_5FDataLabelFieldTableEntry.xsb \| CT\_5FFilteredAreaSer.xsb \| CT\_5FFilteredBarSer.xsb \| CT\_5FFilteredBubbleSer.xsb \| CT\_5FFilteredCategoryTitle.xsb \| CT\_5FFilteredLineSer.xsb \| CT\_5FFilteredPieSer.xsb \| CT\_5FFilteredRadarSer.xsb \| CT\_5FFilteredScatterSer.xsb \| CT\_5FFilteredSeriesTitle.xsb \| CT\_5FFilteredSurfaceSer.xsb \| CT\_5FFormulaRef.xsb \| CT\_5FFullRef.xsb \| CT\_5FLevelRef.xsb \| CT\_5FSeriesDataLabelsRange.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_ABE917AAF495EB4A550C77CE1A1142372F5CAF0B/ \| CT\_5FCommentEx.xsb \| CT\_5FCommentsEx.xsb \| CT\_5FGuid.xsb \| CT\_5FPeople.xsb \| CT\_5FPerson.xsb \| CT\_5FPresenceInfo.xsb \| CT\_5FSdtAppearance.xsb \| CT\_5FSdtRepeatedSection.xsb \| ST\_5FSdtAppearance.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FAdjPoint2D.xsb \| CT\_5FAdjustHandleList.xsb \| CT\_5FAlphaBiLevelEffect.xsb \| CT\_5FAlphaCeilingEffect.xsb \| CT\_5FAlphaFloorEffect.xsb \| CT\_5FAlphaInverseEffect.xsb \| CT\_5FAlphaModulateEffect.xsb \| CT\_5FAlphaModulateFixedEffect.xsb \| CT\_5FAlphaOutsetEffect.xsb \| CT\_5FAlphaReplaceEffect.xsb \| CT\_5FAngle.xsb \| CT\_5FAnimationChartBuildProperties.xsb \| CT\_5FAnimationChartElement.xsb \| CT\_5FAnimationDgmBuildProperties.xsb \| CT\_5FAnimationDgmElement.xsb \| CT\_5FAnimationElementChoice.xsb \| CT\_5FAnimationGraphicalObjectBuildProperties.xsb \| CT\_5FAudioCD.xsb \| CT\_5FAudioCDTime.xsb \| CT\_5FAudioFile.xsb \| CT\_5FBackdrop.xsb \| CT\_5FBackgroundFillStyleList.xsb \| CT\_5FBackgroundFormatting.xsb · C7 跨目录清单 18/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FBaseStyles.xsb \| CT\_5FBaseStylesOverride.xsb \| CT\_5FBevel.xsb \| CT\_5FBiLevelEffect.xsb \| CT\_5FBlendEffect.xsb \| CT\_5FBlip.xsb \| CT\_5FBlipFillProperties.xsb \| CT\_5FBlurEffect.xsb \| CT\_5FBoolean.xsb \| CT\_5FCamera.xsb \| CT\_5FCell3D.xsb \| CT\_5FClipboardStyleSheet.xsb \| CT\_5FColor.xsb \| CT\_5FColorChangeEffect.xsb \| CT\_5FColorMRU.xsb \| CT\_5FColorMapping.xsb \| CT\_5FColorMappingOverride.xsb \| CT\_5FColorReplaceEffect.xsb \| CT\_5FColorScheme.xsb \| CT\_5FColorSchemeAndMapping.xsb \| CT\_5FColorSchemeList.xsb \| CT\_5FComplementTransform.xsb \| CT\_5FConnection.xsb \| CT\_5FConnectionSite.xsb \| CT\_5FConnectionSiteList.xsb \| CT\_5FConnectorLocking.xsb \| CT\_5FContentPartLocking.xsb \| CT\_5FCustomColor.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FCustomColorList.xsb \| CT\_5FCustomGeometry2D.xsb \| CT\_5FDashStop.xsb \| CT\_5FDashStopList.xsb \| CT\_5FDefaultShapeDefinition.xsb \| CT\_5FDuotoneEffect.xsb \| CT\_5FEffectContainer.xsb \| CT\_5FEffectList.xsb \| CT\_5FEffectProperties.xsb \| CT\_5FEffectReference.xsb \| CT\_5FEffectStyleItem.xsb \| CT\_5FEffectStyleList.xsb \| CT\_5FEmbeddedWAVAudioFile.xsb \| CT\_5FEmptyElement.xsb \| CT\_5FFillEffect.xsb \| CT\_5FFillOverlayEffect.xsb \| CT\_5FFillProperties.xsb \| CT\_5FFillStyleList.xsb \| CT\_5FFixedPercentage.xsb \| CT\_5FFlatText.xsb \| CT\_5FFontCollection.xsb \| CT\_5FFontReference.xsb \| CT\_5FFontScheme.xsb \| CT\_5FGammaTransform.xsb \| CT\_5FGeomGuide.xsb \| CT\_5FGeomGuideList.xsb \| CT\_5FGeomRect.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FGlowEffect.xsb \| CT\_5FGradientFillProperties.xsb \| CT\_5FGradientStop.xsb \| CT\_5FGradientStopList.xsb \| CT\_5FGraphicalObject.xsb \| CT\_5FGraphicalObjectData.xsb \| CT\_5FGraphicalObjectFrameLocking.xsb \| CT\_5FGrayscaleEffect.xsb \| CT\_5FGrayscaleTransform.xsb \| CT\_5FGroupFillProperties.xsb \| CT\_5FGroupLocking.xsb \| CT\_5FGroupShapeProperties.xsb \| CT\_5FGroupTransform2D.xsb \| CT\_5FGvmlConnector.xsb \| CT\_5FGvmlConnectorNonVisual.xsb \| CT\_5FGvmlGraphicFrameNonVisual.xsb \| CT\_5FGvmlGraphicalObjectFrame.xsb \| CT\_5FGvmlGroupShape.xsb \| CT\_5FGvmlGroupShapeNonVisual.xsb \| CT\_5FGvmlPicture.xsb \| CT\_5FGvmlPictureNonVisual.xsb \| CT\_5FGvmlShape.xsb \| CT\_5FGvmlShapeNonVisual.xsb \| CT\_5FGvmlTextShape.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FGvmlUseShapeRectangle.xsb \| CT\_5FHSLEffect.xsb \| CT\_5FHeaders.xsb \| CT\_5FHslColor.xsb \| CT\_5FHyperlink.xsb \| CT\_5FInnerShadowEffect.xsb \| CT\_5FInverseGammaTransform.xsb \| CT\_5FInverseTransform.xsb \| CT\_5FLightRig.xsb \| CT\_5FLineEndProperties.xsb \| CT\_5FLineJoinBevel.xsb \| CT\_5FLineJoinMiterProperties.xsb \| CT\_5FLineJoinRound.xsb \| CT\_5FLineProperties.xsb \| CT\_5FLineStyleList.xsb \| CT\_5FLinearShadeProperties.xsb \| CT\_5FLuminanceEffect.xsb \| CT\_5FNoFillProperties.xsb \| CT\_5FNonVisualConnectorProperties.xsb \| CT\_5FNonVisualContentPartProperties.xsb \| CT\_5FNonVisualDrawingProps.xsb \| CT\_5FNonVisualDrawingShapeProps.xsb \| CT\_5FNonVisualGraphicFrameProperties.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FNonVisualGroupDrawingShapeProps.xsb \| CT\_5FNonVisualPictureProperties.xsb \| CT\_5FObjectStyleDefaults.xsb \| CT\_5FOfficeArtExtension.xsb \| CT\_5FOfficeArtExtensionList.xsb \| CT\_5FOfficeStyleSheet.xsb \| CT\_5FOuterShadowEffect.xsb \| CT\_5FPath2D.xsb \| CT\_5FPath2DArcTo.xsb \| CT\_5FPath2DClose.xsb \| CT\_5FPath2DCubicBezierTo.xsb \| CT\_5FPath2DLineTo.xsb \| CT\_5FPath2DList.xsb \| CT\_5FPath2DMoveTo.xsb \| CT\_5FPath2DQuadBezierTo.xsb \| CT\_5FPathShadeProperties.xsb \| CT\_5FPatternFillProperties.xsb \| CT\_5FPercentage.xsb \| CT\_5FPictureLocking.xsb \| CT\_5FPoint2D.xsb \| CT\_5FPoint3D.xsb \| CT\_5FPolarAdjustHandle.xsb \| CT\_5FPositiveFixedAngle.xsb \| CT\_5FPositiveFixedPercentage.xsb \| CT\_5FPositivePercentage.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FPositiveSize2D.xsb \| CT\_5FPresetColor.xsb \| CT\_5FPresetGeometry2D.xsb \| CT\_5FPresetLineDashProperties.xsb \| CT\_5FPresetShadowEffect.xsb \| CT\_5FPresetTextShape.xsb \| CT\_5FQuickTimeFile.xsb \| CT\_5FRatio.xsb \| CT\_5FReflectionEffect.xsb \| CT\_5FRegularTextRun.xsb \| CT\_5FRelativeOffsetEffect.xsb \| CT\_5FRelativeRect.xsb \| CT\_5FSRgbColor.xsb \| CT\_5FScRgbColor.xsb \| CT\_5FScale2D.xsb \| CT\_5FScene3D.xsb \| CT\_5FSchemeColor.xsb \| CT\_5FShape3D.xsb \| CT\_5FShapeLocking.xsb \| CT\_5FShapeProperties.xsb \| CT\_5FShapeStyle.xsb \| CT\_5FSoftEdgesEffect.xsb \| CT\_5FSolidColorFillProperties.xsb \| CT\_5FSphereCoords.xsb \| CT\_5FStretchInfoProperties.xsb \| CT\_5FStyleMatrix.xsb \| CT\_5FStyleMatrixReference.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FSupplementalFont.xsb \| CT\_5FSystemColor.xsb \| CT\_5FTable.xsb \| CT\_5FTableBackgroundStyle.xsb \| CT\_5FTableCell.xsb \| CT\_5FTableCellBorderStyle.xsb \| CT\_5FTableCellProperties.xsb \| CT\_5FTableCol.xsb \| CT\_5FTableGrid.xsb \| CT\_5FTablePartStyle.xsb \| CT\_5FTableProperties.xsb \| CT\_5FTableRow.xsb \| CT\_5FTableStyle.xsb \| CT\_5FTableStyleCellStyle.xsb \| CT\_5FTableStyleList.xsb \| CT\_5FTableStyleTextStyle.xsb \| CT\_5FTextAutonumberBullet.xsb \| CT\_5FTextBlipBullet.xsb \| CT\_5FTextBody.xsb \| CT\_5FTextBodyProperties.xsb \| CT\_5FTextBulletColorFollowText.xsb \| CT\_5FTextBulletSizeFollowText.xsb \| CT\_5FTextBulletSizePercent.xsb \| CT\_5FTextBulletSizePoint.xsb \| CT\_5FTextBulletTypefaceFollowText.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FTextCharBullet.xsb \| CT\_5FTextCharacterProperties.xsb \| CT\_5FTextField.xsb \| CT\_5FTextFont.xsb \| CT\_5FTextLineBreak.xsb \| CT\_5FTextListStyle.xsb \| CT\_5FTextNoAutofit.xsb \| CT\_5FTextNoBullet.xsb \| CT\_5FTextNormalAutofit.xsb \| CT\_5FTextParagraph.xsb \| CT\_5FTextParagraphProperties.xsb \| CT\_5FTextShapeAutofit.xsb \| CT\_5FTextSpacing.xsb \| CT\_5FTextSpacingPercent.xsb \| CT\_5FTextSpacingPoint.xsb \| CT\_5FTextTabStop.xsb \| CT\_5FTextTabStopList.xsb \| CT\_5FTextUnderlineFillFollowText.xsb \| CT\_5FTextUnderlineFillGroupWrapper.xsb \| CT\_5FTextUnderlineLineFollowText.xsb \| CT\_5FThemeableLineStyle.xsb \| CT\_5FTileInfoProperties.xsb \| CT\_5FTintEffect.xsb \| CT\_5FTransform2D.xsb \| CT\_5FTransformEffect.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| CT\_5FVector3D.xsb \| CT\_5FVideoFile.xsb \| CT\_5FWholeE2oFormatting.xsb \| CT\_5FXYAdjustHandle.xsb \| ST\_5FAdjAngle.xsb \| ST\_5FAdjCoordinate.xsb \| ST\_5FAngle.xsb \| ST\_5FAnimationBuildType.xsb \| ST\_5FAnimationChartBuildType.xsb \| ST\_5FAnimationChartOnlyBuildType.xsb \| ST\_5FAnimationDgmBuildType.xsb \| ST\_5FAnimationDgmOnlyBuildType.xsb \| ST\_5FBevelPresetType.xsb \| ST\_5FBlackWhiteMode.xsb \| ST\_5FBlendMode.xsb \| ST\_5FBlipCompression.xsb \| ST\_5FChartBuildStep.xsb \| ST\_5FColorSchemeIndex.xsb \| ST\_5FCompoundLine.xsb \| ST\_5FCoordinate.xsb \| ST\_5FCoordinate32.xsb \| ST\_5FCoordinate32Unqualified.xsb \| ST\_5FCoordinateUnqualified.xsb \| ST\_5FDgmBuildStep.xsb \| ST\_5FDrawingElementId.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| ST\_5FEffectContainerType.xsb \| ST\_5FFOVAngle.xsb \| ST\_5FFixedAngle.xsb \| ST\_5FFixedPercentage.xsb \| ST\_5FFixedPercentageDecimal.xsb \| ST\_5FFontCollectionIndex.xsb \| ST\_5FGeomGuideFormula.xsb \| ST\_5FGeomGuideName.xsb \| ST\_5FLightRigDirection.xsb \| ST\_5FLightRigType.xsb \| ST\_5FLineCap.xsb \| ST\_5FLineEndLength.xsb \| ST\_5FLineEndType.xsb \| ST\_5FLineEndWidth.xsb \| ST\_5FLineWidth.xsb \| ST\_5FOnOffStyleType.xsb \| ST\_5FPathFillMode.xsb \| ST\_5FPathShadeType.xsb \| ST\_5FPenAlignment.xsb \| ST\_5FPercentage.xsb \| ST\_5FPercentageDecimal.xsb \| ST\_5FPitchFamily.xsb \| ST\_5FPositiveCoordinate.xsb \| ST\_5FPositiveCoordinate32.xsb \| ST\_5FPositiveFixedAngle.xsb \| ST\_5FPositiveFixedPercentage.xsb · C7 跨目录清单 19/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| ST\_5FPositiveFixedPercentageDecimal.xsb \| ST\_5FPositivePercentage.xsb \| ST\_5FPositivePercentageDecimal.xsb \| ST\_5FPresetCameraType.xsb \| ST\_5FPresetColorVal.xsb \| ST\_5FPresetLineDashVal.xsb \| ST\_5FPresetMaterialType.xsb \| ST\_5FPresetPatternVal.xsb \| ST\_5FPresetShadowVal.xsb \| ST\_5FRectAlignment.xsb \| ST\_5FSchemeColorVal.xsb \| ST\_5FShapeID.xsb \| ST\_5FShapeType.xsb \| ST\_5FStyleMatrixColumnIndex.xsb \| ST\_5FSystemColorVal.xsb \| ST\_5FTextAlignType.xsb \| ST\_5FTextAnchoringType.xsb \| ST\_5FTextAutonumberScheme.xsb \| ST\_5FTextBulletSize.xsb \| ST\_5FTextBulletSizeDecimal.xsb \| ST\_5FTextBulletSizePercent.xsb \| ST\_5FTextBulletStartAtNum.xsb \| ST\_5FTextCapsType.xsb \| ST\_5FTextColumnCount.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_B1DE9718F9D20DF6F07682D1D4E3EDC19321D557/ \| ST\_5FTextFontAlignType.xsb \| ST\_5FTextFontScalePercent.xsb \| ST\_5FTextFontScalePercentOrPercentString.xsb \| ST\_5FTextFontSize.xsb \| ST\_5FTextHorzOverflowType.xsb \| ST\_5FTextIndent.xsb \| ST\_5FTextIndentLevelType.xsb \| ST\_5FTextMargin.xsb \| ST\_5FTextNonNegativePoint.xsb \| ST\_5FTextPoint.xsb \| ST\_5FTextPointUnqualified.xsb \| ST\_5FTextShapeType.xsb \| ST\_5FTextSpacingPercent.xsb \| ST\_5FTextSpacingPercentOrPercentString.xsb \| ST\_5FTextSpacingPoint.xsb \| ST\_5FTextStrikeType.xsb \| ST\_5FTextTabAlignType.xsb \| ST\_5FTextTypeface.xsb \| ST\_5FTextUnderlineType.xsb \| ST\_5FTextVertOverflowType.xsb \| ST\_5FTextVerticalType.xsb \| ST\_5FTextWrappingType.xsb \| ST\_5FTileFlipMode.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| CT\_5FApplicationNonVisualDrawingProps.xsb \| CT\_5FBackground.xsb \| CT\_5FBackgroundProperties.xsb \| CT\_5FBuildList.xsb \| CT\_5FComment.xsb \| CT\_5FCommentAuthor.xsb \| CT\_5FCommentAuthorList.xsb \| CT\_5FCommentList.xsb \| CT\_5FCommonSlideData.xsb \| CT\_5FCommonSlideViewProperties.xsb \| CT\_5FCommonViewProperties.xsb \| CT\_5FConnector.xsb \| CT\_5FConnectorNonVisual.xsb \| CT\_5FControl.xsb \| CT\_5FControlList.xsb \| CT\_5FCornerDirectionTransition.xsb \| CT\_5FCustomShow.xsb \| CT\_5FCustomShowId.xsb \| CT\_5FCustomShowList.xsb \| CT\_5FCustomerData.xsb \| CT\_5FCustomerDataList.xsb \| CT\_5FEightDirectionTransition.xsb \| CT\_5FEmbeddedFontDataId.xsb \| CT\_5FEmbeddedFontList.xsb \| CT\_5FEmbeddedFontListEntry.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| CT\_5FEmpty.xsb \| CT\_5FExtension.xsb \| CT\_5FExtensionList.xsb \| CT\_5FExtensionListModify.xsb \| CT\_5FGraphicalObjectFrame.xsb \| CT\_5FGraphicalObjectFrameNonVisual.xsb \| CT\_5FGroupShape.xsb \| CT\_5FGroupShapeNonVisual.xsb \| CT\_5FGuide.xsb \| CT\_5FGuideList.xsb \| CT\_5FHandoutMaster.xsb \| CT\_5FHandoutMasterIdList.xsb \| CT\_5FHandoutMasterIdListEntry.xsb \| CT\_5FHeaderFooter.xsb \| CT\_5FHtmlPublishProperties.xsb \| CT\_5FInOutTransition.xsb \| CT\_5FIndexRange.xsb \| CT\_5FKinsoku.xsb \| CT\_5FModifyVerifier.xsb \| CT\_5FNormalViewPortion.xsb \| CT\_5FNormalViewProperties.xsb \| CT\_5FNotesMaster.xsb \| CT\_5FNotesMasterIdList.xsb \| CT\_5FNotesMasterIdListEntry.xsb \| CT\_5FNotesSlide.xsb \| CT\_5FNotesTextViewProperties.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| CT\_5FNotesViewProperties.xsb \| CT\_5FOleObject.xsb \| CT\_5FOleObjectEmbed.xsb \| CT\_5FOleObjectLink.xsb \| CT\_5FOptionalBlackTransition.xsb \| CT\_5FOrientationTransition.xsb \| CT\_5FOutlineViewProperties.xsb \| CT\_5FOutlineViewSlideEntry.xsb \| CT\_5FOutlineViewSlideList.xsb \| CT\_5FPhotoAlbum.xsb \| CT\_5FPicture.xsb \| CT\_5FPictureNonVisual.xsb \| CT\_5FPlaceholder.xsb \| CT\_5FPresentation.xsb \| CT\_5FPresentationProperties.xsb \| CT\_5FPrintProperties.xsb \| CT\_5FRel.xsb \| CT\_5FShape.xsb \| CT\_5FShapeNonVisual.xsb \| CT\_5FShowInfoBrowse.xsb \| CT\_5FShowInfoKiosk.xsb \| CT\_5FShowProperties.xsb \| CT\_5FSideDirectionTransition.xsb \| CT\_5FSlide.xsb \| CT\_5FSlideIdList.xsb \| CT\_5FSlideIdListEntry.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| CT\_5FSlideLayout.xsb \| CT\_5FSlideLayoutIdList.xsb \| CT\_5FSlideLayoutIdListEntry.xsb \| CT\_5FSlideMaster.xsb \| CT\_5FSlideMasterIdList.xsb \| CT\_5FSlideMasterIdListEntry.xsb \| CT\_5FSlideMasterTextStyles.xsb \| CT\_5FSlideRelationshipList.xsb \| CT\_5FSlideRelationshipListEntry.xsb \| CT\_5FSlideSize.xsb \| CT\_5FSlideSorterViewProperties.xsb \| CT\_5FSlideSyncProperties.xsb \| CT\_5FSlideTiming.xsb \| CT\_5FSlideTransition.xsb \| CT\_5FSlideViewProperties.xsb \| CT\_5FSmartTags.xsb \| CT\_5FSplitTransition.xsb \| CT\_5FStringTag.xsb \| CT\_5FTLAnimVariant.xsb \| CT\_5FTLAnimVariantBooleanVal.xsb \| CT\_5FTLAnimVariantFloatVal.xsb \| CT\_5FTLAnimVariantIntegerVal.xsb \| CT\_5FTLAnimVariantStringVal.xsb \| CT\_5FTLAnimateBehavior.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| CT\_5FTLAnimateColorBehavior.xsb \| CT\_5FTLAnimateEffectBehavior.xsb \| CT\_5FTLAnimateMotionBehavior.xsb \| CT\_5FTLAnimateRotationBehavior.xsb \| CT\_5FTLAnimateScaleBehavior.xsb \| CT\_5FTLBehaviorAttributeNameList.xsb \| CT\_5FTLBuildDiagram.xsb \| CT\_5FTLBuildParagraph.xsb \| CT\_5FTLByAnimateColorTransform.xsb \| CT\_5FTLByHslColorTransform.xsb \| CT\_5FTLByRgbColorTransform.xsb \| CT\_5FTLCommandBehavior.xsb \| CT\_5FTLCommonBehaviorData.xsb \| CT\_5FTLCommonMediaNodeData.xsb \| CT\_5FTLCommonTimeNodeData.xsb \| CT\_5FTLGraphicalObjectBuild.xsb \| CT\_5FTLIterateData.xsb \| CT\_5FTLIterateIntervalPercentage.xsb \| CT\_5FTLIterateIntervalTime.xsb \| CT\_5FTLMediaNodeAudio.xsb \| CT\_5FTLMediaNodeVideo.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| CT\_5FTLOleBuildChart.xsb \| CT\_5FTLOleChartTargetElement.xsb \| CT\_5FTLPoint.xsb \| CT\_5FTLSetBehavior.xsb \| CT\_5FTLShapeTargetElement.xsb \| CT\_5FTLSubShapeId.xsb \| CT\_5FTLTemplate.xsb \| CT\_5FTLTemplateList.xsb \| CT\_5FTLTextTargetElement.xsb \| CT\_5FTLTimeAnimateValue.xsb \| CT\_5FTLTimeAnimateValueList.xsb \| CT\_5FTLTimeCondition.xsb \| CT\_5FTLTimeConditionList.xsb \| CT\_5FTLTimeNodeExclusive.xsb \| CT\_5FTLTimeNodeParallel.xsb \| CT\_5FTLTimeNodeSequence.xsb \| CT\_5FTLTimeTargetElement.xsb \| CT\_5FTLTriggerRuntimeNode.xsb \| CT\_5FTLTriggerTimeNodeID.xsb \| CT\_5FTagList.xsb \| CT\_5FTagsData.xsb \| CT\_5FTimeNodeList.xsb \| CT\_5FTransitionSoundAction.xsb \| CT\_5FTransitionStartSoundAction.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| CT\_5FViewProperties.xsb \| CT\_5FWebProperties.xsb \| CT\_5FWheelTransition.xsb \| ST\_5FBookmarkIdSeed.xsb \| ST\_5FDirection.xsb \| ST\_5FIndex.xsb \| ST\_5FIterateType.xsb \| ST\_5FName.xsb \| ST\_5FOleObjectFollowColorScheme.xsb \| ST\_5FPhotoAlbumFrameShape.xsb \| ST\_5FPhotoAlbumLayout.xsb \| ST\_5FPlaceholderSize.xsb \| ST\_5FPlaceholderType.xsb \| ST\_5FPrintColorMode.xsb \| ST\_5FPrintWhat.xsb \| ST\_5FSlideId.xsb \| ST\_5FSlideLayoutId.xsb \| ST\_5FSlideLayoutType.xsb \| ST\_5FSlideMasterId.xsb \| ST\_5FSlideSizeCoordinate.xsb \| ST\_5FSlideSizeType.xsb \| ST\_5FSplitterBarState.xsb \| ST\_5FTLAnimateBehaviorCalcMode.xsb \| ST\_5FTLAnimateBehaviorValueType.xsb \| ST\_5FTLAnimateColorDirection.xsb \| ST\_5FTLAnimateColorSpace.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| ST\_5FTLAnimateEffectTransition.xsb \| ST\_5FTLAnimateMotionBehaviorOrigin.xsb \| ST\_5FTLAnimateMotionPathEditMode.xsb \| ST\_5FTLBehaviorAccumulateType.xsb \| ST\_5FTLBehaviorAdditiveType.xsb \| ST\_5FTLBehaviorOverrideType.xsb \| ST\_5FTLBehaviorTransformType.xsb \| ST\_5FTLChartSubelementType.xsb \| ST\_5FTLCommandType.xsb \| ST\_5FTLDiagramBuildType.xsb \| ST\_5FTLNextActionType.xsb \| ST\_5FTLOleChartBuildType.xsb \| ST\_5FTLParaBuildType.xsb \| ST\_5FTLPreviousActionType.xsb \| ST\_5FTLTime.xsb \| ST\_5FTLTimeAnimateValueTime.xsb \| ST\_5FTLTimeIndefinite.xsb \| ST\_5FTLTimeNodeFillType.xsb \| ST\_5FTLTimeNodeID.xsb \| ST\_5FTLTimeNodeMasterRelation.xsb \| ST\_5FTLTimeNodePresetClassType.xsb \| ST\_5FTLTimeNodeRestartType.xsb · C7 跨目录清单 20/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_BFB0A44ADD30508EE7AAA5C69B773ABF89BE5D2D/ \| ST\_5FTLTimeNodeSyncType.xsb \| ST\_5FTLTimeNodeType.xsb \| ST\_5FTLTriggerEvent.xsb \| ST\_5FTLTriggerRuntimeNode.xsb \| ST\_5FTransitionCornerDirectionType.xsb \| ST\_5FTransitionEightDirectionType.xsb \| ST\_5FTransitionInOutDirectionType.xsb \| ST\_5FTransitionSideDirectionType.xsb \| ST\_5FTransitionSpeed.xsb \| ST\_5FViewType.xsb \| ST\_5FWebColorType.xsb \| ST\_5FWebEncoding.xsb \| ST\_5FWebScreenSize.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_C2F374D0720B4F63719641F764D57FCF07A43A75/ \| CT\_5FCommentHyperlink.xsb \| CT\_5FThreadedComments2Ext.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_C9C005F673B171B8BFB7F8303112C92FC2C8B7AA/ \| CT\_5FAuthorType.xsb \| CT\_5FNameListType.xsb \| CT\_5FNameOrCorporateType.xsb \| CT\_5FNameType.xsb \| CT\_5FPersonType.xsb \| CT\_5FSourceType.xsb \| CT\_5FSources.xsb \| ST\_5FSourceType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_D0E3914A078773AB474224AE0AE04D6EEAC77A8F/ \| CT\_5FSchema.xsb \| CT\_5FSchemaLibrary.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_D349EE8F7DFB66A21C8C9F3F84142538B310F828/ \| CT\_5FDataModelExtBlock.xsb \| CT\_5FDrawing.xsb \| CT\_5FGroupShape.xsb \| CT\_5FGroupShapeNonVisual.xsb \| CT\_5FShape.xsb \| CT\_5FShapeNonVisual.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_E70A070947C9F7A694110D1EC51C3EDAD95AEC59/ \| CT\_5FAnchor.xsb \| CT\_5FEffectExtent.xsb \| CT\_5FGraphicFrame.xsb \| CT\_5FInline.xsb \| CT\_5FLinkedTextboxInformation.xsb \| CT\_5FPosH.xsb \| CT\_5FPosV.xsb \| CT\_5FTextboxInfo.xsb \| CT\_5FTxbxContent.xsb \| CT\_5FWordprocessingCanvas.xsb \| CT\_5FWordprocessingContentPart.xsb \| CT\_5FWordprocessingContentPartNonVisual.xsb \| CT\_5FWordprocessingGroup.xsb \| CT\_5FWordprocessingShape.xsb \| CT\_5FWrapNone.xsb \| CT\_5FWrapPath.xsb \| CT\_5FWrapSquare.xsb \| CT\_5FWrapThrough.xsb \| CT\_5FWrapTight.xsb \| CT\_5FWrapTopBottom.xsb \| ST\_5FAlignH.xsb \| ST\_5FAlignV.xsb \| ST\_5FPositionOffset.xsb \| ST\_5FRelFromH.xsb \| ST\_5FRelFromV.xsb \| ST\_5FWrapDistance.xsb \| ST\_5FWrapText.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_E87E5132FB5D3870B01207FBD5255E29C6C66759/ \| CT\_5FPicture.xsb \| CT\_5FPictureNonVisual.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_F21916F780C9134594597370F6699CF6386D205F/ \| CT\_5FAdj.xsb \| CT\_5FAdjLst.xsb \| CT\_5FAlgorithm.xsb \| CT\_5FAnimLvl.xsb \| CT\_5FAnimOne.xsb \| CT\_5FBulletEnabled.xsb \| CT\_5FCTCategories.xsb \| CT\_5FCTCategory.xsb \| CT\_5FCTDescription.xsb \| CT\_5FCTName.xsb \| CT\_5FCTStyleLabel.xsb \| CT\_5FCategories.xsb \| CT\_5FCategory.xsb \| CT\_5FChildMax.xsb \| CT\_5FChildPref.xsb \| CT\_5FChoose.xsb \| CT\_5FColorTransform.xsb \| CT\_5FColorTransformHeader.xsb \| CT\_5FColorTransformHeaderLst.xsb \| CT\_5FColors.xsb \| CT\_5FConstraint.xsb \| CT\_5FConstraints.xsb \| CT\_5FCxn.xsb \| CT\_5FCxnList.xsb \| CT\_5FDataModel.xsb \| CT\_5FDescription.xsb \| CT\_5FDiagramDefinition.xsb \| CT\_5FDiagramDefinitionHeader.xsb \| CT\_5FDiagramDefinitionHeaderLst.xsb \| CT\_5FDirection.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_F21916F780C9134594597370F6699CF6386D205F/ \| CT\_5FElemPropSet.xsb \| CT\_5FForEach.xsb \| CT\_5FHierBranchStyle.xsb \| CT\_5FLayoutNode.xsb \| CT\_5FLayoutVariablePropertySet.xsb \| CT\_5FName.xsb \| CT\_5FNumericRule.xsb \| CT\_5FOrgChart.xsb \| CT\_5FOtherwise.xsb \| CT\_5FParameter.xsb \| CT\_5FPresentationOf.xsb \| CT\_5FPt.xsb \| CT\_5FPtList.xsb \| CT\_5FRelIds.xsb \| CT\_5FResizeHandles.xsb \| CT\_5FRules.xsb \| CT\_5FSDCategories.xsb \| CT\_5FSDCategory.xsb \| CT\_5FSDDescription.xsb \| CT\_5FSDName.xsb \| CT\_5FSampleData.xsb \| CT\_5FShape.xsb \| CT\_5FStyleDefinition.xsb \| CT\_5FStyleDefinitionHeader.xsb \| CT\_5FStyleDefinitionHeaderLst.xsb \| CT\_5FStyleLabel.xsb \| CT\_5FTextProps.xsb \| CT\_5FWhen.xsb \| ST\_5FAlgorithmType.xsb \| ST\_5FAnimLvlStr.xsb \| ST\_5FAnimOneStr.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_F21916F780C9134594597370F6699CF6386D205F/ \| ST\_5FArrowheadStyle.xsb \| ST\_5FAutoTextRotation.xsb \| ST\_5FAxisType.xsb \| ST\_5FAxisTypes.xsb \| ST\_5FBendPoint.xsb \| ST\_5FBoolOperator.xsb \| ST\_5FBooleans.xsb \| ST\_5FBreakpoint.xsb \| ST\_5FCenterShapeMapping.xsb \| ST\_5FChildAlignment.xsb \| ST\_5FChildDirection.xsb \| ST\_5FChildOrderType.xsb \| ST\_5FClrAppMethod.xsb \| ST\_5FConnectorDimension.xsb \| ST\_5FConnectorPoint.xsb \| ST\_5FConnectorRouting.xsb \| ST\_5FConstraintRelationship.xsb \| ST\_5FConstraintType.xsb \| ST\_5FContinueDirection.xsb \| ST\_5FCxnType.xsb \| ST\_5FDiagramHorizontalAlignment.xsb \| ST\_5FDiagramTextAlignment.xsb \| ST\_5FDirection.xsb \| ST\_5FElementType.xsb \| ST\_5FElementTypes.xsb \| ST\_5FFallbackDimension.xsb \| ST\_5FFlowDirection.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_F21916F780C9134594597370F6699CF6386D205F/ \| ST\_5FFunctionArgument.xsb \| ST\_5FFunctionOperator.xsb \| ST\_5FFunctionType.xsb \| ST\_5FFunctionValue.xsb \| ST\_5FGrowDirection.xsb \| ST\_5FHierBranchStyle.xsb \| ST\_5FHierarchyAlignment.xsb \| ST\_5FHueDir.xsb \| ST\_5FIndex1.xsb \| ST\_5FInts.xsb \| ST\_5FLayoutShapeType.xsb \| ST\_5FLinearDirection.xsb \| ST\_5FModelId.xsb \| ST\_5FNodeCount.xsb \| ST\_5FNodeHorizontalAlignment.xsb \| ST\_5FNodeVerticalAlignment.xsb \| ST\_5FOffset.xsb \| ST\_5FOutputShapeType.xsb \| ST\_5FParameterId.xsb \| ST\_5FParameterVal.xsb \| ST\_5FPrSetCustVal.xsb \| ST\_5FPtType.xsb \| ST\_5FPyramidAccentPosition.xsb \| ST\_5FPyramidAccentTextMargin.xsb \| ST\_5FResizeHandlesStr.xsb \| ST\_5FRotationPath.xsb \| ST\_5FSecondaryChildAlignment.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_F21916F780C9134594597370F6699CF6386D205F/ \| ST\_5FSecondaryLinearDirection.xsb \| ST\_5FStartingElement.xsb \| ST\_5FTextAnchorHorizontal.xsb \| ST\_5FTextAnchorVertical.xsb \| ST\_5FTextBlockDirection.xsb \| ST\_5FTextDirection.xsb \| ST\_5FUnsignedInts.xsb \| ST\_5FVariableType.xsb \| ST\_5FVerticalAlignment.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/URI\_SHA\_1\_F68026A8DDD62B229CC03D90FA6AE0A61C96D7BE/ \| CT\_5FDigSigBlob.xsb \| CT\_5FProperties.xsb \| CT\_5FVectorLpstr.xsb \| CT\_5FVectorVariant.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/http\_3A\_2F\_2Fschemas\_2Emicrosoft\_2Ecom\_2Foffice\_2F2006\_2Fdigsig/ \| CT\_5FSignatureInfoV1.xsb \| CT\_5FSignatureInfoV2.xsb \| ST\_5FPositiveInteger.xsb \| ST\_5FSignatureComments.xsb \| ST\_5FSignatureProviderUrl.xsb \| ST\_5FSignatureText.xsb \| ST\_5FSignatureType.xsb \| ST\_5FUniqueIdentifierWithBraces.xsb \| ST\_5FVersion.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/http\_3A\_2F\_2Furi\_2Eetsi\_2Eorg\_2F01903\_2Fv1\_2E3\_2E2\_23/ \| AnyType.xsb \| CRLIdentifierType.xsb \| CRLRefType.xsb \| CRLRefsType.xsb \| CRLValuesType.xsb \| CertIDListType.xsb \| CertIDType.xsb \| CertificateValuesType.xsb \| CertifiedRolesListType.xsb \| ClaimedRolesListType.xsb \| CommitmentTypeIndicationType.xsb \| CommitmentTypeQualifiersListType.xsb \| CompleteCertificateRefsType.xsb \| CompleteRevocationRefsType.xsb \| CounterSignatureType.xsb \| DataObjectFormatType.xsb \| DigestAlgAndValueType.xsb \| DocumentationReferencesType.xsb \| EncapsulatedPKIDataType.xsb \| GenericTimeStampType.xsb \| IdentifierType.xsb \| IncludeType.xsb \| IntegerListType.xsb \| NoticeReferenceType.xsb \| OCSPIdentifierType.xsb \| OCSPRefType.xsb \| OCSPRefsType.xsb \| OCSPValuesType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/http\_3A\_2F\_2Furi\_2Eetsi\_2Eorg\_2F01903\_2Fv1\_2E3\_2E2\_23/ \| ObjectIdentifierType.xsb \| OtherCertStatusRefsType.xsb \| OtherCertStatusValuesType.xsb \| OtherTimeStampType.xsb \| QualifierType.xsb \| QualifyingPropertiesReferenceType.xsb \| QualifyingPropertiesType.xsb \| ReferenceInfoType.xsb \| ResponderIDType.xsb \| RevocationValuesType.xsb \| SPUserNoticeType.xsb \| SigPolicyQualifiersListType.xsb \| SignaturePolicyIdType.xsb \| SignaturePolicyIdentifierType.xsb \| SignatureProductionPlaceType.xsb \| SignedDataObjectPropertiesType.xsb \| SignedPropertiesType.xsb \| SignedSignaturePropertiesType.xsb \| SignerRoleType.xsb \| UnsignedDataObjectPropertiesType.xsb \| UnsignedPropertiesType.xsb \| UnsignedSignaturePropertiesType.xsb \| XAdESTimeStampType.xsb · C7 跨目录清单 21/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D01 59 54 org/apache/poi/schemas/ooxml/type/http\_3A\_2F\_2Furi\_2Eetsi\_2Eorg\_2F01903\_2Fv1\_2E4\_2E1\_23/ \| ValidationDataType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2000\_2F09\_2Fxmldsig\_23/ \| CanonicalizationMethodType.xsb \| CryptoBinary.xsb \| DSAKeyValueType.xsb \| DigestMethodType.xsb \| DigestValueType.xsb \| HMACOutputLengthType.xsb \| KeyInfoType.xsb \| KeyValueType.xsb \| ManifestType.xsb \| ObjectType.xsb \| PGPDataType.xsb \| RSAKeyValueType.xsb \| ReferenceType.xsb \| RetrievalMethodType.xsb \| SPKIDataType.xsb \| SignatureMethodType.xsb \| SignaturePropertiesType.xsb \| SignaturePropertyType.xsb \| SignatureType.xsb \| SignatureValueType.xsb \| SignedInfoType.xsb \| TransformType.xsb \| TransformsType.xsb \| X509DataType.xsb \| X509IssuerSerialType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aexcel/ \| CT\_5FClientData.xsb \| ST\_5FCF.xsb \| ST\_5FObjectType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aoffice/ \| CT\_5FCallout.xsb \| CT\_5FClipPath.xsb \| CT\_5FColorMenu.xsb \| CT\_5FColorMru.xsb \| CT\_5FComplex.xsb \| CT\_5FDiagram.xsb \| CT\_5FEntry.xsb \| CT\_5FEquationXml.xsb \| CT\_5FExtrusion.xsb \| CT\_5FFill.xsb \| CT\_5FIdMap.xsb \| CT\_5FInk.xsb \| CT\_5FLock.xsb \| CT\_5FOLEObject.xsb \| CT\_5FProxy.xsb \| CT\_5FR.xsb \| CT\_5FRegroupTable.xsb \| CT\_5FRelation.xsb \| CT\_5FRelationTable.xsb \| CT\_5FRules.xsb \| CT\_5FShapeDefaults.xsb \| CT\_5FShapeLayout.xsb \| CT\_5FSignatureLine.xsb \| CT\_5FSkew.xsb \| CT\_5FStrokeChild.xsb \| ST\_5FAlternateMathContentType.xsb \| ST\_5FAngle.xsb \| ST\_5FBWMode.xsb \| ST\_5FCalloutDrop.xsb \| ST\_5FCalloutPlacement.xsb \| ST\_5FColorMode.xsb \| ST\_5FConnectType.xsb \| ST\_5FConnectorType.xsb \| ST\_5FContentType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aoffice/ \| ST\_5FDiagramLayout.xsb \| ST\_5FExtrusionPlane.xsb \| ST\_5FExtrusionRender.xsb \| ST\_5FExtrusionType.xsb \| ST\_5FFillType.xsb \| ST\_5FHow.xsb \| ST\_5FHrAlign.xsb \| ST\_5FInsetMode.xsb \| ST\_5FOLEDrawAspect.xsb \| ST\_5FOLELinkType.xsb \| ST\_5FOLEType.xsb \| ST\_5FOLEUpdateMode.xsb \| ST\_5FRType.xsb \| ST\_5FScreenSize.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Apowerpoint/ \| CT\_5FEmpty.xsb \| CT\_5FRel.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Aoffice\_3Aword/ \| CT\_5FAnchorLock.xsb \| CT\_5FBorder.xsb \| CT\_5FWrap.xsb \| ST\_5FBorderShadow.xsb \| ST\_5FBorderType.xsb \| ST\_5FHorizontalAnchor.xsb \| ST\_5FVerticalAnchor.xsb \| ST\_5FWrapSide.xsb \| ST\_5FWrapType.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/urn\_3Aschemas\_2Dmicrosoft\_2Dcom\_3Avml/ \| CT\_5FArc.xsb \| CT\_5FBackground.xsb \| CT\_5FCurve.xsb \| CT\_5FF.xsb \| CT\_5FFill.xsb \| CT\_5FFormulas.xsb \| CT\_5FGroup.xsb \| CT\_5FH.xsb \| CT\_5FHandles.xsb \| CT\_5FImage.xsb \| CT\_5FImageData.xsb \| CT\_5FLine.xsb \| CT\_5FOval.xsb \| CT\_5FPath.xsb \| CT\_5FPolyLine.xsb \| CT\_5FRect.xsb \| CT\_5FRoundRect.xsb \| CT\_5FShadow.xsb \| CT\_5FShape.xsb \| CT\_5FShapetype.xsb \| CT\_5FStroke.xsb \| CT\_5FTextPath.xsb \| CT\_5FTextbox.xsb \| ST\_5FEditAs.xsb \| ST\_5FExt.xsb \| ST\_5FFillMethod.xsb \| ST\_5FFillType.xsb \| ST\_5FImageAspect.xsb \| ST\_5FShadowType.xsb \| ST\_5FStrokeArrowLength.xsb \| ST\_5FStrokeArrowType.xsb \| ST\_5FStrokeArrowWidth.xsb \| ST\_5FStrokeEndCap.xsb \| ST\_5FStrokeJoinStyle.xsb \| ST\_5FStrokeLineStyle.xsb  
　D01 59 54 org/apache/poi/schemas/ooxml/type/urn\_3Aschemas\_2Dpoi\_2Dapache\_2Dorg\_3Avmldrawing/ \| CT\_5FXML.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/attributegroup/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2001\_2FXMLSchema/ \| defRef.xsb \| occurs.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/element/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2001\_2FXMLSchema/ \| all.xsb \| annotation.xsb \| any.xsb \| anyAttribute.xsb \| appinfo.xsb \| attribute.xsb \| attributeGroup.xsb \| choice.xsb \| complexContent.xsb \| complexType.xsb \| documentation.xsb \| element.xsb \| enumeration.xsb \| field.xsb \| fractionDigits.xsb \| group.xsb \| import.xsb \| include.xsb \| key.xsb \| keyref.xsb \| length.xsb \| list.xsb \| maxExclusive.xsb \| maxInclusive.xsb \| maxLength.xsb \| minExclusive.xsb \| minInclusive.xsb \| minLength.xsb \| notation.xsb \| pattern.xsb \| redefine.xsb \| restriction.xsb \| schema.xsb \| selector.xsb \| sequence.xsb \| simpleContent.xsb \| simpleType.xsb \| totalDigits.xsb \| union.xsb \| unique.xsb \| whiteSpace.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/identityconstraint/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2001\_2FXMLSchema/ \| attribute.xsb \| attributeGroup.xsb \| element.xsb \| group.xsb \| identityConstraint.xsb \| notation.xsb \| type.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/ \| All.xsb \| AllDocument.xsb \| AllNNI.xsb \| Annotated.xsb \| AnnotationDocument.xsb \| AnyAttributeDocument.xsb \| AnyDocument.xsb \| AppinfoDocument.xsb \| Attribute.xsb \| AttributeDocument.xsb \| AttributeGroup.xsb \| AttributeGroupDocument.xsb \| AttributeGroupRef.xsb \| BlockSet.xsb \| ChoiceDocument.xsb \| ComplexContentDocument.xsb \| ComplexRestrictionType.xsb \| ComplexType.xsb \| ComplexTypeDocument.xsb \| DerivationControl.xsb \| DerivationSet.xsb \| DocumentationDocument.xsb \| Element.xsb \| ElementDocument.xsb \| EnumerationDocument.xsb \| ExplicitGroup.xsb \| ExtensionType.xsb \| Facet.xsb \| FieldDocument.xsb \| FormChoice.xsb \| FractionDigitsDocument.xsb \| FullDerivationSet.xsb \| Group.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/ \| GroupDocument.xsb \| GroupRef.xsb \| ImportDocument.xsb \| IncludeDocument.xsb \| KeyDocument.xsb \| Keybase.xsb \| KeyrefDocument.xsb \| LengthDocument.xsb \| ListDocument.xsb \| LocalComplexType.xsb \| LocalElement.xsb \| LocalSimpleType.xsb \| MaxExclusiveDocument.xsb \| MaxInclusiveDocument.xsb \| MaxLengthDocument.xsb \| MinExclusiveDocument.xsb \| MinInclusiveDocument.xsb \| MinLengthDocument.xsb \| NamedAttributeGroup.xsb \| NamedGroup.xsb \| NamespaceList.xsb \| NarrowMaxMin.xsb \| NoFixedFacet.xsb \| NotationDocument.xsb \| NumFacet.xsb \| OpenAttrs.xsb \| PatternDocument.xsb \| Public.xsb \| RealGroup.xsb \| RedefineDocument.xsb \| ReducedDerivationControl.xsb \| RestrictionDocument.xsb \| RestrictionType.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/ \| SchemaDocument.xsb \| SelectorDocument.xsb \| SequenceDocument.xsb \| SimpleContentDocument.xsb \| SimpleDerivationSet.xsb \| SimpleExplicitGroup.xsb \| SimpleExtensionType.xsb \| SimpleRestrictionType.xsb \| SimpleType.xsb \| SimpleTypeDocument.xsb \| TopLevelAttribute.xsb \| TopLevelComplexType.xsb \| TopLevelElement.xsb \| TopLevelSimpleType.xsb \| TotalDigitsDocument.xsb \| TypeDerivationControl.xsb \| UnionDocument.xsb \| UniqueDocument.xsb \| WhiteSpaceDocument.xsb \| Wildcard.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/All/ \| MaxOccurs.xsb \| MinOccurs.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/AllNNI/ \| Member.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/AnnotationDocument/ \| Annotation.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/AnyDocument/ \| Any.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/AppinfoDocument/ \| Appinfo.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/Attribute/ \| Use.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/BlockSet/ \| Member.xsb \| Member2.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/BlockSet/Member2/ \| Item.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/ComplexContentDocument/ \| ComplexContent.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/DerivationSet/ \| Member.xsb \| Member2.xsb · C7 跨目录清单 22/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/DocumentationDocument/ \| Documentation.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/FieldDocument/ \| Field.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/FieldDocument/Field/ \| Xpath.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/FullDerivationSet/ \| Member.xsb \| Member2.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/ImportDocument/ \| Import.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/IncludeDocument/ \| Include.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/KeyrefDocument/ \| Keyref.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/ListDocument/ \| List.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/NamedGroup/ \| All.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/NamespaceList/ \| Member.xsb \| Member2.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/NamespaceList/Member2/ \| Item.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/NamespaceList/Member2/Item/ \| Member.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/NarrowMaxMin/ \| MaxOccurs.xsb \| MinOccurs.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/NotationDocument/ \| Notation.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/PatternDocument/ \| Pattern.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/RedefineDocument/ \| Redefine.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/RestrictionDocument/ \| Restriction.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/SchemaDocument/ \| Schema.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/SelectorDocument/ \| Selector.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/SelectorDocument/Selector/ \| Xpath.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/SimpleContentDocument/ \| SimpleContent.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/SimpleDerivationSet/ \| Member.xsb \| Member2.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/SimpleDerivationSet/Member2/ \| Item.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/TotalDigitsDocument/ \| TotalDigits.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/UnionDocument/ \| Union.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/UnionDocument/Union/ \| MemberTypes.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/WhiteSpaceDocument/ \| WhiteSpace.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/WhiteSpaceDocument/WhiteSpace/ \| Value.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdschema/Wildcard/ \| ProcessContents.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/modelgroup/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2001\_2FXMLSchema/ \| allModel.xsb \| attrDecls.xsb \| complexTypeModel.xsb \| facets.xsb \| identityConstraint.xsb \| nestedParticle.xsb \| particle.xsb \| redefinable.xsb \| schemaTop.xsb \| simpleDerivation.xsb \| simpleRestrictionModel.xsb \| typeDefParticle.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/namespace/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2001\_2FXMLSchema/ \| xmlns.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/type/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2001\_2FXMLSchema/ \| all.xsb \| allNNI.xsb \| annotated.xsb \| attribute.xsb \| attributeGroup.xsb \| attributeGroupRef.xsb \| blockSet.xsb \| complexRestrictionType.xsb \| complexType.xsb \| derivationControl.xsb \| derivationSet.xsb \| element.xsb \| explicitGroup.xsb \| extensionType.xsb \| facet.xsb \| formChoice.xsb \| fullDerivationSet.xsb \| group.xsb \| groupRef.xsb \| keybase.xsb \| localComplexType.xsb \| localElement.xsb \| localSimpleType.xsb \| namedAttributeGroup.xsb \| namedGroup.xsb \| namespaceList.xsb \| narrowMaxMin.xsb \| noFixedFacet.xsb \| numFacet.xsb \| openAttrs.xsb \| public.xsb \| realGroup.xsb \| reducedDerivationControl.xsb \| restrictionType.xsb \| simpleDerivationSet.xsb \| simpleExplicitGroup.xsb  
　D02 64 65 org/apache/xmlbeans/metadata/type/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2F2001\_2FXMLSchema/ \| simpleExtensionType.xsb \| simpleRestrictionType.xsb \| simpleType.xsb \| topLevelAttribute.xsb \| topLevelComplexType.xsb \| topLevelElement.xsb \| topLevelSimpleType.xsb \| typeDerivationControl.xsb \| wildcard.xsb  
　D03 0 2 assets/dragonbones/models/ \| .keep  
　D03 0 2 assets/sample\_projects/python-django-ar/mysite/ \| \_\_init\_\_.py  
　D03 0 2 assets/sample\_projects/python-django-en/mysite/ \| \_\_init\_\_.py  
　D03 0 2 assets/sample\_projects/python-django/mysite/ \| \_\_init\_\_.py  
　D03 0 0 assets/share/config/soffice.cfg/ \| empty  
　D03 0 0 assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/ \| Icon-App-1024x1024@1x.png \| Icon-App-20x20@1x.png \| Icon-App-20x20@2x.png \| Icon-App-20x20@3x.png \| Icon-App-29x29@1x.png \| Icon-App-29x29@2x.png \| Icon-App-29x29@3x.png \| Icon-App-40x40@1x.png \| Icon-App-40x40@2x.png \| Icon-App-40x40@3x.png \| Icon-App-60x60@2x.png \| Icon-App-60x60@3x.png \| Icon-App-76x76@1x.png \| Icon-App-76x76@2x.png \| Icon-App-83.5x83.5@2x.png  
　D03 0 0 assets/templates/flutter/ios/Runner/Assets.xcassets/LaunchImage.imageset/ \| LaunchImage.png \| LaunchImage@2x.png \| LaunchImage@3x.png  
　D03 0 0 assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/ \| app\_icon\_1024.png \| app\_icon\_128.png \| app\_icon\_16.png \| app\_icon\_256.png \| app\_icon\_32.png \| app\_icon\_512.png \| app\_icon\_64.png  
　D03 0 0 assets/templates/flutter/web/icons/ \| Icon-maskable-192.png \| Icon-maskable-512.png  
　D03 0 2 assets/templates/flutter/windows/runner/resources/ \| app\_icon.ico  
　D04 64 65 org/apache/xmlbeans/metadata/element/URI\_SHA\_1\_0072531D5C2BA64B5A3672B694CDAA153CD30788/ \| config.xsb  
　D04 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlconfig/ \| ConfigDocument.xsb \| Extensionconfig.xsb \| JavaName.xsb \| JavaNameList.xsb \| NamespaceList.xsb \| NamespacePrefixList.xsb \| Nsconfig.xsb \| Qnameconfig.xsb \| Qnametargetenum.xsb \| Qnametargetlist.xsb \| Usertypeconfig.xsb  
　D04 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlconfig/ConfigDocument/ \| Config.xsb  
　D04 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlconfig/Extensionconfig/ \| Interface.xsb \| PrePostSet.xsb  
　D04 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlconfig/JavaNameList/ \| Member.xsb \| Member2.xsb  
　D04 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlconfig/NamespaceList/ \| Member.xsb \| Member2.xsb  
　D04 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlconfig/NamespaceList/Member2/ \| Item.xsb  
　D04 64 65 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlconfig/NamespaceList/Member2/Item/ \| Member.xsb  
　D04 64 65 org/apache/xmlbeans/metadata/namespace/URI\_SHA\_1\_0072531D5C2BA64B5A3672B694CDAA153CD30788/ \| xmlns.xsb · C7 跨目录清单 23/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D04 64 65 org/apache/xmlbeans/metadata/type/URI\_SHA\_1\_0072531D5C2BA64B5A3672B694CDAA153CD30788/ \| extensionconfig.xsb \| javaName.xsb \| javaNameList.xsb \| namespaceList.xsb \| namespacePrefixList.xsb \| nsconfig.xsb \| qnameconfig.xsb \| qnametargetenum.xsb \| qnametargetlist.xsb \| usertypeconfig.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/element/URI\_SHA\_1\_5AAF5BEFD4F30D215E94ED53118FE32C537C3B26/ \| definitions.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/element/http\_3A\_2F\_2Fwww\_2Ebea\_2Ecom\_2F2003\_2F01\_2Fxmlbean\_2Fxsdownload/ \| downloaded\_2Dschemas.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/element/http\_3A\_2F\_2Fwww\_2Ebea\_2Ecom\_2F2003\_2F05\_2Fxmlbean\_2Fltgfmt/ \| tests.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/ltgfmt/ \| Code.xsb \| FileDesc.xsb \| TestCase.xsb \| TestsDocument.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/ltgfmt/FileDesc/ \| Role.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/ltgfmt/TestCase/ \| Files.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/ltgfmt/TestsDocument/ \| Tests.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/substwsdl/ \| DefinitionsDocument.xsb \| TImport.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/substwsdl/DefinitionsDocument/ \| Definitions.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdownload/ \| DownloadedSchemaEntry.xsb \| DownloadedSchemasDocument.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xsdownload/DownloadedSchemasDocument/ \| DownloadedSchemas.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/namespace/URI\_SHA\_1\_5AAF5BEFD4F30D215E94ED53118FE32C537C3B26/ \| xmlns.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/namespace/http\_3A\_2F\_2Fwww\_2Ebea\_2Ecom\_2F2003\_2F01\_2Fxmlbean\_2Fxsdownload/ \| xmlns.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/namespace/http\_3A\_2F\_2Fwww\_2Ebea\_2Ecom\_2F2003\_2F05\_2Fxmlbean\_2Fltgfmt/ \| xmlns.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/type/URI\_SHA\_1\_5AAF5BEFD4F30D215E94ED53118FE32C537C3B26/ \| TImport.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/type/http\_3A\_2F\_2Fwww\_2Ebea\_2Ecom\_2F2003\_2F01\_2Fxmlbean\_2Fxsdownload/ \| downloaded\_2Dschema\_2Dentry.xsb  
　D05 63 64 org/apache/xmlbeans/metadata/type/http\_3A\_2F\_2Fwww\_2Ebea\_2Ecom\_2F2003\_2F05\_2Fxmlbean\_2Fltgfmt/ \| code.xsb \| file\_2Ddesc.xsb \| test\_2Dcase.xsb  
　D06 62 63 org/apache/xmlbeans/metadata/attribute/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2FXML\_2F1998\_2Fnamespace/ \| base.xsb \| id.xsb \| lang.xsb \| space.xsb  
　D06 62 63 org/apache/xmlbeans/metadata/attributegroup/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2FXML\_2F1998\_2Fnamespace/ \| specialAttrs.xsb  
　D06 62 63 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlschema/ \| BaseAttribute.xsb \| IdAttribute.xsb \| LangAttribute.xsb \| SpaceAttribute.xsb  
　D06 62 63 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlschema/LangAttribute/ \| Lang.xsb  
　D06 62 63 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlschema/LangAttribute/Lang/ \| Member.xsb  
　D06 62 63 org/apache/xmlbeans/metadata/javaname/org/apache/xmlbeans/impl/xb/xmlschema/SpaceAttribute/ \| Space.xsb  
　D06 62 63 org/apache/xmlbeans/metadata/namespace/http\_3A\_2F\_2Fwww\_2Ew3\_2Eorg\_2FXML\_2F1998\_2Fnamespace/ \| xmlns.xsb  
　D07 3126 62 assets/Saba/Viewer/resource/mmd/ \| toon07.bmp \| toon08.bmp \| toon09.bmp \| toon10.bmp  
　D07 3126 62 assets/mmd\_common\_toon/ \| toon07.bmp \| toon08.bmp \| toon09.bmp \| toon10.bmp  
　D08 958 476 assets/sample\_projects/docs-hexo-ar/ \| style.css  
　D08 958 476 assets/sample\_projects/docs-hexo-en/ \| style.css  
　D08 958 476 assets/sample\_projects/docs-mkdocs-ar/ \| style.css  
　D08 958 476 assets/sample\_projects/docs-mkdocs-en/ \| style.css  
　D08 958 476 assets/sample\_projects/docs-mkdocs/ \| style.css  
　D08 958 476 assets/sample\_projects/docs-vitepress-ar/ \| style.css  
　D08 958 476 assets/sample\_projects/docs-vitepress-en/ \| style.css  
　D08 958 476 assets/sample\_projects/docs-vitepress/ \| style.css  
　D09 11358 11358 assets/MathJax/ \| LICENSE  
　D09 11358 4430 assets/image\_processing/licenses/ \| OpenCV.txt  
　D09 11358 4430 assets/legal/licenses/ \| apache-2.0.txt  
　D09 11358 3949 META-INF/ \| LICENSE-1DS  
　D10 246 195 assets/templates/flutter/ios/Runner.xcodeproj/project.xcworkspace/xcshareddata/ \| IDEWorkspaceChecks.plist  
　D10 246 195 assets/templates/flutter/ios/Runner.xcworkspace/xcshareddata/ \| IDEWorkspaceChecks.plist  
　D10 246 195 assets/templates/flutter/macos/Runner.xcodeproj/project.xcworkspace/xcshareddata/ \| IDEWorkspaceChecks.plist  
　D10 246 195 assets/templates/flutter/macos/Runner.xcworkspace/xcshareddata/ \| IDEWorkspaceChecks.plist  
　D11 11357 4429 assets/licenses/ \| bilibilias.LICENSE.txt  
　D11 11357 4429 assets/manga-vision/ \| LICENSE-Apache-2.0.txt  
　D11 11357 4429 assets/music/ \| LX-APACHE-2.0.txt  
　D12 35149 14203 assets/licenses/ \| scene-GPL-3.0.txt  
　D12 35149 14203 assets/local\_image/licenses/ \| Solium-GPL-3.0.txt  
　D12 35149 14203 assets/network/geodata/ \| LICENSE.txt  
　D13 23 25 assets/models/ \| .keep  
　D13 23 25 assets/pets/ \| .keep  
　D13 23 25 assets/subpack/ \| .keep  
　D14 3 5 assets/sample\_projects/docs-hexo-ar/archives/ \| index.html  
　D14 3 5 assets/sample\_projects/docs-hexo-en/archives/ \| index.html  
　D14 3 5 assets/sample\_projects/docs-hexo/archives/ \| index.html  
　D15 39 39 assets/sample\_projects/docs-mkdocs-ar/ \| mkdocs.yml  
　D15 39 39 assets/sample\_projects/docs-mkdocs-en/ \| mkdocs.yml  
　D15 39 39 assets/sample\_projects/docs-mkdocs/ \| mkdocs.yml  
　D16 552 225 assets/sample\_projects/go-echo-ar/ \| go.mod  
　D16 552 225 assets/sample\_projects/go-echo-en/ \| go.mod  
　D16 552 225 assets/sample\_projects/go-echo/ \| go.mod  
　D17 2513 1395 assets/sample\_projects/go-echo-ar/ \| go.sum  
　D17 2513 1395 assets/sample\_projects/go-echo-en/ \| go.sum  
　D17 2513 1395 assets/sample\_projects/go-echo/ \| go.sum  
　D18 582 248 assets/sample\_projects/go-fiber-ar/ \| go.mod  
　D18 582 248 assets/sample\_projects/go-fiber-en/ \| go.mod  
　D18 582 248 assets/sample\_projects/go-fiber/ \| go.mod  
　D19 2360 1259 assets/sample\_projects/go-fiber-ar/ \| go.sum  
　D19 2360 1259 assets/sample\_projects/go-fiber-en/ \| go.sum  
　D19 2360 1259 assets/sample\_projects/go-fiber/ \| go.sum  
　D20 81 68 assets/sample\_projects/go-gin-ar/ \| go.mod  
　D20 81 68 assets/sample\_projects/go-gin-en/ \| go.mod  
　D20 81 68 assets/sample\_projects/go-gin/ \| go.mod  
　D21 179 104 assets/sample\_projects/nodejs-express-ar/ \| package-lock.json  
　D21 179 104 assets/sample\_projects/nodejs-express-en/ \| package-lock.json  
　D21 179 104 assets/sample\_projects/nodejs-express/ \| package-lock.json  
　D22 195 112 assets/sample\_projects/nodejs-fastify-ar/ \| package-lock.json  
　D22 195 112 assets/sample\_projects/nodejs-fastify-en/ \| package-lock.json  
　D22 195 112 assets/sample\_projects/nodejs-fastify/ \| package-lock.json  
　D23 181 104 assets/sample\_projects/nodejs-koa-ar/ \| package-lock.json  
　D23 181 104 assets/sample\_projects/nodejs-koa-en/ \| package-lock.json  
　D23 181 104 assets/sample\_projects/nodejs-koa/ \| package-lock.json  
　D24 292121 41030 assets/sample\_projects/php-laravel-ar/ \| composer.lock  
　D24 292121 41030 assets/sample\_projects/php-laravel-en/ \| composer.lock  
　D24 292121 41030 assets/sample\_projects/php-laravel/ \| composer.lock  
　D25 410 272 assets/sample\_projects/php-laravel-ar/routes/ \| web.php  
　D25 410 272 assets/sample\_projects/php-laravel-en/routes/ \| web.php  
　D25 410 272 assets/sample\_projects/php-laravel/routes/ \| web.php  
　D26 243 173 assets/sample\_projects/python-django-ar/ \| manage.py  
　D26 243 173 assets/sample\_projects/python-django-en/ \| manage.py  
　D26 243 173 assets/sample\_projects/python-django/ \| manage.py  
　D27 339 249 assets/sample\_projects/python-django-ar/mysite/ \| settings.py  
　D27 339 249 assets/sample\_projects/python-django-en/mysite/ \| settings.py  
　D27 339 249 assets/sample\_projects/python-django/mysite/ \| settings.py  
　D28 144 105 assets/sample\_projects/python-django-ar/mysite/ \| urls.py · C7 跨目录清单 24/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名  
　构建 · D28 144 105 assets/sample\_projects/python-django-en/mysite/ \| urls.py  
　D28 144 105 assets/sample\_projects/python-django/mysite/ \| urls.py  
　D29 164 130 assets/sample\_projects/python-django-ar/mysite/ \| wsgi.py  
　D29 164 130 assets/sample\_projects/python-django-en/mysite/ \| wsgi.py  
　D29 164 130 assets/sample\_projects/python-django/mysite/ \| wsgi.py  
　D30 32 34 assets/sample\_projects/python-django-ar/ \| requirements.txt  
　D30 32 34 assets/sample\_projects/python-django-en/ \| requirements.txt  
　D30 32 34 assets/sample\_projects/python-django/ \| requirements.txt  
　D31 50 49 assets/sample\_projects/python-fastapi-ar/ \| requirements.txt  
　D31 50 49 assets/sample\_projects/python-fastapi-en/ \| requirements.txt  
　D31 50 49 assets/sample\_projects/python-fastapi/ \| requirements.txt  
　D32 30 28 assets/sample\_projects/python-flask-ar/ \| requirements.txt  
　D32 30 28 assets/sample\_projects/python-flask-en/ \| requirements.txt  
　D32 30 28 assets/sample\_projects/python-flask/ \| requirements.txt  
　D33 2368 932 assets/sample\_projects/react-demo-ar/dist/ \| style.css  
　D33 2368 932 assets/sample\_projects/react-demo-en/dist/ \| style.css  
　D33 2368 932 assets/sample\_projects/react-demo/dist/ \| style.css  
　D34 3063 1052 assets/sample\_projects/vite-vanilla-ar/dist/ \| style.css  
　D34 3063 1052 assets/sample\_projects/vite-vanilla-en/dist/ \| style.css  
　D34 3063 1052 assets/sample\_projects/vite-vanilla/dist/ \| style.css  
　D35 1611 685 assets/sample\_projects/vue-demo-ar/dist/ \| style.css  
　D35 1611 685 assets/sample\_projects/vue-demo-en/dist/ \| style.css  
　D35 1611 685 assets/sample\_projects/vue-demo/dist/ \| style.css  
　D36 167 167 res/drawable-hdpi-v4/ \| abc\_list\_divider\_mtrl\_alpha.9.png  
　D36 167 167 res/drawable-mdpi-v4/ \| abc\_list\_divider\_mtrl\_alpha.9.png  
　D36 167 167 res/drawable-xhdpi-v4/ \| abc\_list\_divider\_mtrl\_alpha.9.png  
　D37 3128 63 assets/Saba/Viewer/resource/mmd/ \| toon01.bmp  
　D37 3128 63 assets/mmd\_common\_toon/ \| toon01.bmp  
　D38 3128 65 assets/Saba/Viewer/resource/mmd/ \| toon02.bmp  
　D38 3128 65 assets/mmd\_common\_toon/ \| toon02.bmp  
　D39 3128 63 assets/Saba/Viewer/resource/mmd/ \| toon03.bmp  
　D39 3128 63 assets/mmd\_common\_toon/ \| toon03.bmp  
　D40 3128 65 assets/Saba/Viewer/resource/mmd/ \| toon04.bmp  
　D40 3128 65 assets/mmd\_common\_toon/ \| toon04.bmp  
　D41 3126 343 assets/Saba/Viewer/resource/mmd/ \| toon05.bmp  
　D41 3126 343 assets/mmd\_common\_toon/ \| toon05.bmp  
　D42 3126 629 assets/Saba/Viewer/resource/mmd/ \| toon06.bmp  
　D42 3126 629 assets/mmd\_common\_toon/ \| toon06.bmp  
　D43 410712 225487 assets/com/tom\_roush/pdfbox/resources/ttf/ \| LiberationSans-Regular.ttf  
　D43 410712 225487 assets/unpack/profile/user/fonts/ \| LiberationSans-Regular.ttf  
　D44 17121 17121 assets/contact\_icons/ \| docs.png  
　D44 17121 17121 res/mipmap-xxhdpi-v4/ \| wta\_ic\_launcher.png  
　D45 17438 17438 assets/emoji/happy/ \| happy\_4.webp  
　D45 17438 17438 assets/emoji/miss\_you/ \| miss\_you\_1.webp  
　D46 1211 704 assets/legal/licenses/ \| unlicense.txt  
　D46 1211 704 assets/licenses/ \| webtoapp.LICENSE.txt  
　D47 16725 6122 assets/licenses/ \| libreofficekit.MPL-2.0.txt  
　D47 16725 16725 assets/office/licenses/ \| COPYING.MPL  
　D48 35147 35147 assets/office/licenses/ \| COPYING  
　D48 35147 12112 res/raw/ \| license\_libiconv.txt  
　D49 11157 3200 assets/sample\_projects/react-demo/dist/ \| index.html  
　D49 11157 3200 assets/sample\_projects/react-demo/ \| index.html  
　D50 11487 3222 assets/sample\_projects/vite-vanilla/dist/ \| index.html  
　D50 11487 3222 assets/sample\_projects/vite-vanilla/ \| index.html  
　D51 10239 3269 assets/sample\_projects/vue-demo/dist/ \| index.html  
　D51 10239 3269 assets/sample\_projects/vue-demo/ \| index.html  
　D52 1404 1404 assets/templates/android/app/src/main/res/mipmap-hdpi/ \| ic\_launcher.webp  
　D52 1404 1404 res/mipmap-hdpi-v4/ \| ic\_launcher.webp  
　D53 2898 2898 assets/templates/android/app/src/main/res/mipmap-hdpi/ \| ic\_launcher\_round.webp  
　D53 2898 2898 res/mipmap-hdpi-v4/ \| ic\_launcher\_round.webp  
　D54 982 982 assets/templates/android/app/src/main/res/mipmap-mdpi/ \| ic\_launcher.webp  
　D54 982 982 res/mipmap-mdpi-v4/ \| ic\_launcher.webp  
　D55 1772 1772 assets/templates/android/app/src/main/res/mipmap-mdpi/ \| ic\_launcher\_round.webp  
　D55 1772 1772 res/mipmap-mdpi-v4/ \| ic\_launcher\_round.webp  
　D56 1900 1900 assets/templates/android/app/src/main/res/mipmap-xhdpi/ \| ic\_launcher.webp  
　D56 1900 1900 res/mipmap-xhdpi-v4/ \| ic\_launcher.webp  
　D57 3918 3918 assets/templates/android/app/src/main/res/mipmap-xhdpi/ \| ic\_launcher\_round.webp  
　D57 3918 3918 res/mipmap-xhdpi-v4/ \| ic\_launcher\_round.webp  
　D58 2884 2884 assets/templates/android/app/src/main/res/mipmap-xxhdpi/ \| ic\_launcher.webp  
　D58 2884 2884 res/mipmap-xxhdpi-v4/ \| ic\_launcher.webp  
　D59 5914 5914 assets/templates/android/app/src/main/res/mipmap-xxhdpi/ \| ic\_launcher\_round.webp  
　D59 5914 5914 res/mipmap-xxhdpi-v4/ \| ic\_launcher\_round.webp  
　D60 3844 3844 assets/templates/android/app/src/main/res/mipmap-xxxhdpi/ \| ic\_launcher.webp  
　D60 3844 3844 res/mipmap-xxxhdpi-v4/ \| ic\_launcher.webp  
　D61 7778 7778 assets/templates/android/app/src/main/res/mipmap-xxxhdpi/ \| ic\_launcher\_round.webp  
　D61 7778 7778 res/mipmap-xxxhdpi-v4/ \| ic\_launcher\_round.webp  
　D62 385 385 assets/templates/flutter/android/app/src/debug/ \| AndroidManifest.xml  
　D62 385 385 assets/templates/flutter/android/app/src/profile/ \| AndroidManifest.xml  
　D63 234 182 assets/templates/flutter/ios/Runner.xcodeproj/project.xcworkspace/xcshareddata/ \| WorkspaceSettings.xcsettings  
　D63 234 182 assets/templates/flutter/ios/Runner.xcworkspace/xcshareddata/ \| WorkspaceSettings.xcsettings  
　D64 159 121 assets/templates/flutter/ios/Runner.xcworkspace/ \| contents.xcworkspacedata  
　D64 159 121 assets/templates/flutter/macos/Runner.xcworkspace/ \| contents.xcworkspacedata  
　D65 4286 1731 assets/web/ \| favicon.ico  
　D65 4286 1731 assets/web/vue/ \| favicon.ico  
　D66 376 376 res/color-night-v8/ \| material\_timepicker\_clockface.xml  
　D66 376 376 res/color/ \| material\_divider\_color.xml  
　D67 264 264 res/drawable-v21/ \| abc\_action\_bar\_item\_background\_material.xml  
　D67 264 264 res/drawable/ \| m3\_default\_item\_background\_borderless.xml  
　D68 304 304 res/drawable-v23/ \| abc\_control\_background\_material.xml  
　D68 304 304 res/drawable/ \| m3\_default\_control\_background.xml  
　D69 12183 2140 dtd/www.w3.org/TR/xhtml-modularization/DTD/ \| xhtml-lat1.ent  
　D69 12183 2140 dtd/www.w3.org/TR/xhtml1/DTD/ \| xhtml-lat1.ent  
　D70 4369 1352 dtd/www.w3.org/TR/xhtml-modularization/DTD/ \| xhtml-special.ent  
　D70 4369 1352 dtd/www.w3.org/TR/xhtml1/DTD/ \| xhtml-special.ent  
　D71 14536 3507 dtd/www.w3.org/TR/xhtml-modularization/DTD/ \| xhtml-symbol.ent  
　D71 14536 3507 dtd/www.w3.org/TR/xhtml1/DTD/ \| xhtml-symbol.ent  
　D72 24470 10865 io/legado/embedded/commonmark/internal/util/ \| entities.properties  
　D72 24470 10865 org/commonmark/internal/util/ \| entities.txt  
　D73 50898 7363 org/bouncycastle/pkix/ \| CertPathReviewerMessages.properties  
　D73 50898 7363 org/bouncycastle/x509/ \| CertPathReviewerMessages.properties  
　D74 57183 8071 org/bouncycastle/pkix/ \| CertPathReviewerMessages\_de.properties  
　D74 57183 8071 org/bouncycastle/x509/ \| CertPathReviewerMessages\_de.properties · C7 跨目录清单 25/25 · 组号 原始B 包内B 父目录 \| 文件名 \| 文件名

**位置**　apps/android/build.gradle.kts:637-657 · related\_logic  
　apps/android/build.gradle.kts:1207-1210 · related\_logic

**修改建议**　仅选择已核准路径别名的图像做无损实验，维持授权、字体字形与各消费者的路径。

**验收标准**　全量清单可复算，重复图标和表情的调用者逐项确认，无功能或路径丢失。

**未验证**　verification\_pending · 图标、PDF、文档、表情及样板导出回归与净差

**指标与样本**　跨目录最小保留理论差额 · 实测 883515 B · 按解压 SHA-256 分组，跨目录组总 compress\_size 减各组最小值再求和，非实际节省 · 现有 APK 单样本 · Windows 本地只读 · debug · arm64-v8a · 2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75 · debuggable=true，extractNativeLibs=true，未执行重构建

### C06 · P2 · 两份 POI XML 以 STORE 入包，全局 noCompress 含 xml

资源存储方式 · 研究结论 · 一般 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、用户

**场景**　在保留办公离线读取契约下筛查两项通用 XML

**操作步骤**　1. 在保留办公离线读取契约下筛查两项通用 XML  
　2. 沿定位中的调用链复核，并采集实际 AGP 可控性、打开耗时、内存与压缩后体积

**当前行为**　presetTableStyles.xml 与 presetShapeDefinitions.xml 合计 1058349 B，内存 raw DEFLATE 9 合计 51441 B，模拟差额 1006908 B。未改变固定办公资源。

**预期行为**　除白名单之外所有存储方式不变，内容摘要相同，离线表格和演示文稿打开与导出无差异。

**影响**　全局调整可能破坏随机访问、Office 启动和内存映射。尚未隔离 Java 资源打包规则，不能认定该开关是两项 STORE 的唯一原因。

**证据**　构建 · presetTableStyles.xml 与 presetShapeDefinitions.xml 合计 1058349 B，内存 raw DEFLATE 9 合计 51441 B，模拟差额 1006908 B。未改变固定办公资源。 · 本轮现有 Debug APK 与基线构建规则 · C6 · POI 两项的 ZIP 存储方式与 raw DEFLATE 对照

**位置**　apps/android/build.gradle.kts:1207-1209 · related\_logic

**修改建议**　仅在能精确选中两项且确认读取接口支持时做隔离对照，不能按后缀批量修改，不能篡改签后 APK。

**验收标准**　除白名单之外所有存储方式不变，内容摘要相同，离线表格和演示文稿打开与导出无差异。

**未验证**　verification\_pending · 实际 AGP 可控性、打开耗时、内存与压缩后体积

**指标与样本**　两份 STORE XML · 实测 1.05835e\+06 B · zipfile 累加两份 POI XML 的 compress\_size · 现有 APK 单样本 · Windows 本地只读 · debug · arm64-v8a · 2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75 · debuggable=true，extractNativeLibs=true，未执行重构建

### C07 · P3 · PNG 与 JPG 载荷有限，先验证最大候选

静态图片 · 研究结论 · 轻微 · 已确认依据 · 成本低 · 回归风险低

**影响对象**　开发者、用户

**场景**　评估表情、阅读背景和工坊资源

**操作步骤**　1. 评估表情、阅读背景和工坊资源  
　2. 沿定位中的调用链复核，并采集无损转码、低内存设备解码和历史背景恢复

**当前行为**　296 PNG 合计 1120153 B，49 JPG 合计 1732462 B。最大 JPG 为羊皮纸2，319831 B。前两项表情 PNG 共 366441 B。未命中直接引用的两个宿主图标仅 12929 B。

**预期行为**　示例资产解码像素与旧数据可读性达标，按实际 ZIP 差额决定是否采用。

**影响**　改变扩展名会影响按名称查找、模板、背景保存与旧缓存。

**证据**　构建 · 296 PNG 合计 1120153 B，49 JPG 合计 1732462 B。最大 JPG 为羊皮纸2，319831 B。前两项表情 PNG 共 366441 B。未命中直接引用的两个宿主图标仅 12929 B。 · 本轮现有 Debug APK 与基线构建规则 · C5 · APK 图片扩展名统计与候选路径

**位置**　apps/android/build.gradle.kts:1207-1209 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:114-114 · related\_logic  
　apps/android/src/main/res/xml/locales\_config.xml:2-10 · related\_logic

**修改建议**　优先无损 WebP 对照，已有 JPEG 禁止二次有损。逐项检查透明、色域、动画、资源 ID 与旧路径，无确定增益保持原件。

**验收标准**　示例资产解码像素与旧数据可读性达标，按实际 ZIP 差额决定是否采用。

**未验证**　verification\_pending · 无损转码、低内存设备解码和历史背景恢复

**指标与样本**　PNG 和 JPG 载荷 · 实测 2.85262e\+06 B · 按扩展名汇总外层 PNG 和 JPG 的 compress\_size · 现有 APK 单样本 · Windows 本地只读 · debug · arm64-v8a · 2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75 · debuggable=true，extractNativeLibs=true，未执行重构建

## 验证边界与剩余风险

- verification\_pending · 真实 TTID、TTFD、可交互耗时、闪屏、Recents、低内存、掉帧、ANR、泄漏、安装占用及优化后体积均未实测。
- 源码、现有生成树与 APK 分开记录。APK 仅按 SHA-256 识别，未证实由该提交构建。保留初稿批次与创建时间，原模型标签不可独立核实，省略型号。
- 扫描含独立模块、上游和兼容源码，命中不等于进入最终变体。手工按可达性分级，未证明全仓无其他风险。旧批次 20261211-perf 仅用于主题查重。
