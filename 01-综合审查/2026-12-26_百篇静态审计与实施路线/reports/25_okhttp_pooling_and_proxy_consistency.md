---
id: "25"
wave: 5
title: "OkHttpClient 泛滥收口、连接泄漏与网络代理一致性审计"
category: "数据库、备份容灾、缓存治理与网络底座"
scope: ["**/src/main/**", "apps/android", "libraries/reader/app", "libraries/webtoapp", "tools/webtoapp/integration.py"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: []
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 2
verification_pending_items: 7
---

# 25 OkHttpClient 泛滥收口、连接泄漏与网络代理一致性审计

## 1. 审计目标、范围、前置基线与扫描方法

优先修正生产链上的路由选择、响应所有权和取消传播，再考虑减少短命池。未新增能力，未读取私有配置或运行任何项目代码。completed 仅表示完成静态审查。第 25 项未指定前置批次，核对报告库 `INDEX.md:28–64` 后，未将包体、UI 和架构历史抽样视作本题分母。依据 `CONTEXT.md:53,144` 的网络、下载、账号唯一所有权及 `docs/doc-src/contracts/network_proxy.md:7–16,45–66`、`docs/doc-src/contracts/media_downloads.md:35`、`docs/doc-src/contracts/unified_accounts_and_engines.md:60`、`docs/doc-src/contracts/webtoapp_packaging.md:7–9,43–44`。

在上述基线的 F 盘源码树用 `rg --files -g '**/src/main/**/*.{kt,java}'` 确定分母，再以 `rg -n -U` 全文查找词边界 OkHttpClient 后接可选 .Builder 与左括号，含空白换行。另查别名、嵌套类导入、构造引用和非 JVM 文本，人工复核声明、工厂、调用方与交接代码。排除 `libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt:109` 文档示例及 `apps/android/src/main/assets/js/OkHttp3.js:68` 同名 JS 配置包装。保留可编译 main 示例。派生调用按接收者核实，排除 Request、Response、URL 和 protobuf。未扫描外部库内部建池、动态反射、生成输出、未展开的终端 gitlink 或真实网络。全文标为“未见”的判断限所列路径。

## 2. 现状量化画像与热点分布

下表前两个数字组分别为文件数/词面命中数、文件数/已核实构造数。后两组为文件数/点调用词面次数，包含包装方法调用等候选，不能推算请求量。呼叫出口按风险复核，未宣称全部路径已做控制流证明。

| 目录 | JVM 文件 | OkHttpClient | 独立构造 | .newCall( | .newWebSocket( | 共/域/短/例 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| apps/android | 2457 | 76/215 | 47/53 | 42/62 | 5/5 | 15/30/8/0 |
| libraries/reader/app | 1971 | 10/40 | 4/4 | 12/17 | 0/0 | 1/2/0/1 |
| libraries/webtoapp/upstream/app | 843 | 18/58 | 16/20 | 38/63 | 1/1 | 7/9/4/0 |
| 其余 22 个目录，含宿主桥、独立壳、nightmare 与 buildSrc | 531 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0/0/0 |
| 合计 | 5802 | 104/313 | 67/77 | 92/142 | 6/6 | 23/41/12/1 |

`ResponseBody` 显式词面为宿主 4 文件 7 处、阅读 7 文件 22 处、WebToApp 上游 2 文件 3 处，类型推断使只搜这个词会漏掉提前返回。77 处中 75 个 Builder、2 个无参构造。Top 为 DnsManager 的 5 个点（4 个互斥分支），其次为 AnimeNetwork、ChatGptCatalogClient、ChatGptLoginTransport、OidcSignatures、KiyoriMihomoRuntime、KiyoriNetworkProxyManager 各 2 处。单点 SharedHttpClient.build 反而有四个 lazy 使用方。

### 独立构造全表

共表示共享字段、单例工厂或有明确缓存；域表示随仓库、服务、传输或提供方实例持有，外层可能另有复用；短表示按任务、操作、会话或工厂调用创建的候选，包含未证实热度的互斥路径；例表示示例。分类按直接持有关系，不能把 77 当作同时存在的连接池或线程数。WebToApp 行统一结合后文宿主适配与壳边界阅读。

| 序 | 构造位置 | 类 | 所有者与路由证据 |
| --- | --- | --- | --- |
| 1 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:618` | 共 | createImageLoader / APP_SERVICES，进程 Coil |
| 2 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeCasting.kt:65` | 域 | AnimeCast.client / 局域网 SOAP，NO_PROXY |
| 3 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:349` | 共 | defaultServiceClient / APP_SERVICES |
| 4 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:356` | 共 | defaultSourceClient / BROWSER |
| 5 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:90` | 域 | AnimeWebDav.client / APP_SERVICES，禁跳 |
| 6 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:79` | 域 | httpClient / 自有 Dispatcher 与池，未装模块路由 |
| 7 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherHttpClient.kt:44` | 共 | WeatherHttpClient.client / APP_SERVICES，零空闲 |
| 8 | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/DeepSeekApiProjection.kt:24` | 域 | DeepSeekApiProjection.httpClient / 默认构造禁跳，无模块接线，调用待核 |
| 9 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:59` | 域 | callbackClient / AI_SERVICES，禁跳 |
| 10 | `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApi.kt:29` | 域 | BilibiliAccountApi.client / APP_SERVICES，禁跳 |
| 11 | `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptCatalogClient.kt:74` | 域 | defaultCatalogHttpClient / 默认参数禁跳，非生产注入证据 |
| 12 | `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptCatalogClient.kt:80` | 域 | createWithProxy / AI_SERVICES，异常退回 builder |
| 13 | `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptLoginTransport.kt:152` | 域 | defaultOAuthOkHttpClient / 默认参数禁跳，非生产注入证据 |
| 14 | `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptLoginTransport.kt:159` | 域 | createWithProxy / AI_SERVICES，异常退回 builder |
| 15 | `apps/android/src/main/java/com/kiyori/platform/accounts/deepseek/LocalDshClient.kt:42` | 域 | LocalDshClient.http / 本地会话绑定 socket，NO_PROXY |
| 16 | `apps/android/src/main/java/com/kiyori/platform/accounts/doubao/DoubaoAccountRepository.kt:39` | 域 | DoubaoAccountRepository.client / AI_SERVICES |
| 17 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:191` | 域 | transport / APP_SERVICES，直接 applyDynamicRoute |
| 18 | `apps/android/src/main/java/com/kiyori/platform/accounts/secure/OidcSignatures.kt:18` | 共 | directClient / 默认选择器，禁跳 |
| 19 | `apps/android/src/main/java/com/kiyori/platform/accounts/secure/OidcSignatures.kt:41` | 共 | httpClient / APP_SERVICES，异常缓存默认客户端 |
| 20 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiApi.kt:25` | 域 | BangumiApi.client / APP_SERVICES，禁跳 |
| 21 | `apps/android/src/main/java/com/kiyori/platform/engines/CodexImageGeneration.kt:28` | 域 | client / AI_SERVICES，异常退回 builder |
| 22 | `apps/android/src/main/java/com/kiyori/platform/engines/market/ExternalEcosystemMarkets.kt:343` | 短 | defaultPublicHttpClient / fetchPublicCatalog 默认参数，禁跳，调用待核 |
| 23 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:342` | 域 | controllerClient / 控制面 NO_PROXY |
| 24 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:352` | 域 | controllerHealthClient / 短超时健康检查 NO_PROXY |
| 25 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:1193` | 短 | testActiveProxyConnection / 系统选择器分支 |
| 26 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:1221` | 短 | testActiveProxyConnection / 指定端点分支 |
| 27 | `apps/android/src/main/java/com/kiyori/platform/network/MihomoSubscriptionClient.kt:143` | 短 | createClient / 订阅专用，端点或系统等分支 |
| 28 | `apps/android/src/main/java/com/kiyori/platform/services/CloudEmbeddingService.kt:32` | 域 | httpClient / AI_SERVICES，禁跳 |
| 29 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt:303` | 共 | SharedHttpClient.build / AI_SERVICES，四份 lazy 策略 |
| 30 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt:54` | 短 | buildRestrictedClient / 计划会话，白名单禁跳，缺模块路由 |
| 31 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:109` | 共 | ModelListFetcher.client / AI_SERVICES |
| 32 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:51` | 域 | httpClient / AI_SERVICES，禁跳 |
| 33 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoSpeechProvider.kt:17` | 域 | DoubaoAsrClient 输入 / AI_SERVICES，禁跳 |
| 34 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/OfficialSpeechProvider.kt:17` | 域 | client / AI_SERVICES，禁跳 |
| 35 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:52` | 域 | httpClient / AI_SERVICES，禁跳 |
| 36 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/DoubaoWebVoiceProvider.kt:29` | 域 | client / AI_SERVICES，禁跳 |
| 37 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/HttpVoiceProvider.kt:89` | 域 | httpClient / AI_SERVICES |
| 38 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialVoiceProvider.kt:47` | 域 | client / AI_SERVICES，禁跳 |
| 39 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:65` | 域 | webSocketClient / AI_SERVICES，握手单验 |
| 40 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceListFetcher.kt:19` | 共 | VoiceListFetcher.client / AI_SERVICES |
| 41 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserAdBlockStore.kt:2325` | 共 | httpClient / BROWSER，单例 store |
| 42 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadTransport.kt:150` | 域 | clientBuilder / DOWNLOADS，任务快照与独占池 |
| 43 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserTranslationClient.kt:188` | 共 | defaultClient / BROWSER，禁跳 |
| 44 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:153` | 域 | requestClient / BROWSER，逐跳脚本权限检查 |
| 45 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:89` | 共 | httpClient / BROWSER |
| 46 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicHttp.kt:14` | 共 | MusicHttp.client / PLAYER，禁自动跳转 |
| 47 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt:36` | 域 | client / APP_SERVICES，禁跳 |
| 48 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NetworkDirectoryClient.kt:35` | 共 | http / AI_TOOLS，禁跳 |
| 49 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3903` | 短 | downloadScriptNetworkFile / SCRIPTS |
| 50 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:91` | 短 | buildConfigurableClient / SCRIPTS、显式代理或 AI_TOOLS |
| 51 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt:516` | 短 | visitScriptWebPage / SCRIPTS |
| 52 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/ToolPkgBilibiliBridge.kt:358` | 域 | BilibiliToolPkgGateway.httpClient / AI_TOOLS，禁跳 |
| 53 | `apps/android/src/main/java/com/kiyori/ui/common/icons/LogoLoader.kt:144` | 共 | RemoteLogoLoader.client / APP_SERVICES |
| 54 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiImageRepository.kt:25` | 域 | AiImageRepository.client / AI_SERVICES 桥，注入优先 |
| 55 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt:39` | 域 | suppliedClient / AI_SERVICES 桥，派生区分公开流量 |
| 56 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:83` | 共 | okHttpClient / APP_SERVICES 桥，书源基础 |
| 57 | `libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt:1186` | 例 | main / 独立示例，不计作已执行 Android 流量 |
| 58 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/imagery/GeminiImageGenerator.kt:24` | 域 | GeminiImageGenerator.client / 宿主默认选择器 |
| 59 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/imagery/OpenAiImageGenerator.kt:22` | 域 | OpenAiImageGenerator.client / 宿主默认选择器 |
| 60 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/dns/DnsManager.kt:33` | 域 | DnsManager.client / DoH 引导 |
| 61 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/dns/DnsManager.kt:136` | 短 | createDohOkHttpClient / 配置空分支 |
| 62 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/dns/DnsManager.kt:140` | 短 | createDohOkHttpClient / 系统或空地址分支 |
| 63 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/dns/DnsManager.kt:145` | 短 | createDohOkHttpClient / 地址无效分支 |
| 64 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/dns/DnsManager.kt:149` | 短 | createDohOkHttpClient / 自定义 DNS 分支 |
| 65 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/image/OptimizedImageLoader.kt:31` | 共 | OptimizedImageLoader / Coil 工厂 |
| 66 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/market/ChromeWebStoreSearch.kt:60` | 共 | ChromeWebStoreSearch.client / 商店 |
| 67 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/market/GreasyForkSearch.kt:80` | 共 | GreasyForkSearch.client / 脚本检索 |
| 68 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/network/NetworkModule.kt:23` | 共 | NetworkModule.defaultClient / 显式共享池 |
| 69 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationFcmManager.kt:29` | 共 | NotificationFcmManager.httpClient / 通知 |
| 70 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt:313` | 域 | onCreate / WebSocket 服务 |
| 71 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/scraper/StaticAssetScraper.kt:118` | 域 | StaticAssetScraper.httpClient / 独立并发限额 |
| 72 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/scraper/WebsiteScraper.kt:119` | 域 | WebsiteScraper.httpClient / 独立并发限额 |
| 73 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppHealthMonitor.kt:37` | 域 | AppHealthMonitor.httpClient / HEAD 检查 |
| 74 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LegacyProxyFetchBridge.kt:265` | 共 | clientFor / 独立显式代理缓存 |
| 75 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/NativeBridge.kt:578` | 域 | privateNetworkHttpClient / 专用 TLS 配置 |
| 76 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PacProxyManager.kt:30` | 域 | PacProxyManager.httpClient / PAC |
| 77 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/WebDownloadTransfer.kt:417` | 共 | defaultClient / 下载传输，禁跳 |

### 派生与隔离反证

已识别 40 个客户端派生表达式，宿主 8、阅读 18、WebToApp 上游 14。下表与独立构造分计。同一方法可以先建根客户端再派生；派生不保证池或认证上下文相同。

| 客户端 newBuilder 所在文件及行 | 派生数 |
| --- | ---: |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:60,63` | 2 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceServerSecurity.kt:237` | 1 |
| `apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubAuthenticationApi.kt:28` | 1 |
| `apps/android/src/main/java/com/kiyori/platform/engines/CodexImageGeneration.kt:157` | 1 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchGateway.kt:72` | 1 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchGateway.kt:103` | 1 |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicHttp.kt:16` | 1 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiHttpClient.kt:15,23` | 2 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiImageRepository.kt:27` | 1 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt:47,50` | 2 |
| `libraries/reader/app/src/main/java/io/legado/app/help/exoplayer/ExoPlayerHelper.kt:110` | 1 |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:151,220` | 2 |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt:96,293,299,313,375,975,989` | 7 |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/CloudTtsProvider.kt:39` | 1 |
| `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:110` | 1 |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeUrl.kt:630` | 1 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/activation/RemoteActivationVerifier.kt:245` | 1 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/AiApiClient.kt:919` | 1 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/OpenCodeGo.kt:24` | 1 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/download/DependencyDownloadEngine.kt:119` | 1 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/GreasemonkeyBridge.kt:341` | 1 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/network/NetworkModule.kt:38,47,55` | 3 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/pwa/PwaAnalyzer.kt:50` | 1 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/update/ApkUpdateInstaller.kt:178` | 1 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/NativeBridge.kt:595,1486` | 2 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/WebDownloadTransfer.kt:125,273` | 2 |

- `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt:303` 的 `SharedHttpClient.build` 用 `LlmHttpClientTransportPolicy.applyTo`（同文件 287–297）显式选池，314–342 的四份 lazy 区分普通、隔离 Responses、DeepSeek Chat 和普通 OpenAI Responses。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherHttpClient.kt:44` 选择零空闲及 HTTP/1.1。保留不同协议、超时与禁重发语义。
- `apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:60` 的服务派生与同文件 63 的来源派生禁跳。`apps/android/src/main/java/com/kiyori/platform/engines/CodexImageGeneration.kt:157` 仅给本次请求加网络拦截器。`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceServerSecurity.kt:211–241` 的 buildPinnedHopClient 另做逐跳 DNS 绑定。`apps/android/src/main/java/com/kiyori/runtime/player/MusicHttp.kt:16` 的 sourceClient 保留直连地址检查。不能用全仓 257 次 `.newBuilder(` 词面作为独立客户端数。
- `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:150–151` 漫画派生，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeUrl.kt:622–640` 的 getClient 从 getProxyClient 派生书源选项。`libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiHttpClient.kt:14–25` 的 aiOkHttpClient 继承阅读基础 APP_SERVICES，再派生请求超时；图片和 OCR 则显式选 AI_SERVICES。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt:47–50` 区分禁跳与公开请求。模块差异需以业务归属核实，不按“AI”字样一律改写。
- `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/network/NetworkModule.kt:23–55` 的 defaultClient 和派生链共享显式池。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/WebDownloadTransfer.kt:125–126` 的 freshClient 及同文件 273–276 的分段 transport 明确覆写池，不能仅凭派生断言复用。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadTransport.kt:121–185` 的 BrowserDownloadTransport 独占 Dispatcher、连接池、取消监视器和 DOWNLOADS 快照，541–546 关闭本任务资源。合并此池将扩大 cancelAll 的影响范围。

## 3. 制度性与根因诊断

### 代理配置由 manager 统一，创建和交接仍分散

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:313` 安装进程上下文，`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:2623–2633` 的 applyKiyoriNetworkProxy 在已安装时委托 applyDynamicRoute。JVM 或无 Android 生命周期的宿主可能保留原 builder，不把测试默认值算作生产漏接。`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:1460–1489` 的 applyRoute 固化一次路由，1491–1505 的动态入口另装选择器、网络拦截器和诊断。`apps/android/src/main/java/com/kiyori/platform/network/NetworkRouteGuard.kt:9–15` 核对当前候选及实际连接并退役过期连接。未装该守卫、显式固定选择器、动态选择器三者的复用语义不同。客户端装配时若只判断“有没有 proxySelector”，很难发现调用链默认参数、异常分支、旧池复用的差别。

`apps/android/src/main/java/com/kiyori/platform/network/OutboundCredentialPolicy.kt:44–115` 的 parseOrigin、isSensitiveCredentialHeader 和 filterHeadersForTarget 将协议、主机及有效端口纳入判断。全树 src/main JVM 对该符号的直接引用只有声明文件和 BrowserDownloadTransport 两个文件。另有业务自行禁跳、逐跳重建、仅做目标许可或由库跟随的情况，不能以直接引用数推导缺陷率。分离“谁有权访问目标”和“哪些原站字段能随行”，才能同时覆盖脚本与账号场景。

### 模块与六处 WebSocket 的交叉核验

| 调用类别 | 路由、关闭、取消及凭据核对 |
| --- | --- |
| 常规 HTTP 与 AI 工具 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:104–125` 按传统脚本包、显式代理和 AI_TOOLS 分支，脚本拒绝自定义代理。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:317`、350、784 走 useCancellableResponse。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/OkHttpCancellableCall.kt:18–56` 已处理取消、未接收响应与正文 use。`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/ToolPkgBilibiliBridge.kt:430`、476 接管 executeCall 的返回并 use，不能把 548 的裸返回单列泄漏。工作区 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceServerSecurity.kt:224–240` 有前置选择及绑定 DNS 的专用 NO_PROXY，保留独立目标校验。 |
| 浏览器与下载 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserTranslationClient.kt:155–162` 翻译请求有 cancel 和 use。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:160–175` 的 @connect 核对每跳访问权限，2482 取消、2612 关闭。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:168–189` 预览在若干分支关闭响应。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadTransport.kt:194–209`、264、285、299–315 维护活动 Call、先关重定向响应再按当前 origin 过滤、最终 use，并独立处理子资源。系统下载仍归 Android。 |
| 番剧与播放 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:67–77`、110–127 在来源、元数据和带凭据禁跳客户端间选择，取消传给 Call，回调用 use。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:93–97` WebDAV 同样处理。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeCasting.kt:65` 的局域网投屏不继承互联网凭据。`apps/android/src/main/java/com/kiyori/runtime/player/MusicHttp.kt:34–46` 对音源跳转另做 HTTPS 及移除头检查，90–96 取消和未交付关闭。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerMediaTransportResolver.kt:40–58` 主进程解析 PLAYER，无需在 :player 建第二个 manager。 |
| 账号与模型 | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/DefaultConnectionDirectory.kt:73–85` 配置 OIDC 并注入两个 createWithProxy。`apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptLoginTransport.kt:111–122`、`apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptCatalogClient.kt:53` 有同步 use。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchGateway.kt:101–103` 从 baseHttpClient 派生，186、205 有取消与关闭。`apps/android/src/main/java/com/kiyori/integration/ai/accounts/DeepSeekApiProjection.kt:67`、95 与 `apps/android/src/main/java/com/kiyori/platform/engines/market/ExternalEcosystemMarkets.kt:335` 有 execute().use，检索只见 queryOfficialBalance、verifyOfficialModels、fetchPublicCatalog 声明，未证明有生产调用，不据默认参数给它们定级。 |
| 语音 WebSocket 5 处 | 上表 33、34、36、38、39 为 AI_SERVICES。`apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt:135`、259–260 完成后 close，未完成 cancel；`apps/android/src/main/java/com/kiyori/runtime/api/speech/OfficialStreamingSttClient.kt:47`、150–151 取消 socket 及通道。`apps/android/src/main/java/com/kiyori/runtime/api/voice/DoubaoWebVoiceProvider.kt:106`、140 和 `apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialVoiceProvider.kt:224`、255 在 finally 取消。`apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:319–332` 超时等待结束后取消并核对当前实例。前四类客户端禁跳，Realtime 构造处未显式禁跳。仅凭 HTTP 网络拦截器注册不能证明 WebSocket 握手也会执行该守卫，握手、重连和已建立长连接分开验。 |
| 阅读与书源 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:84` 的 ReaderProxyBridge 委托 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyBridgeProvider.kt:41–50`。`libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetInterceptor.kt:28` 和 `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetCoroutineInterceptor.kt:31` 在内嵌代理活跃时让路。`libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiImageRepository.kt:50–58`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt:163–173` 有取消和 use，`libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiSseUtils.kt:33–56` 会关闭 SSE 响应。普通书源允许跟随，显式书源代理另行覆盖选择器，需保留既有配置语义。共享等待交接另见 F25-05。 |
| WebToApp 与通知 WebSocket 1 处 | `tools/webtoapp/integration.py:128–137` 的 adapt_source 会对匹配的 Builder 注入 WebToAppProxyBridge.selector。`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:20` 安装桥，`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppProxyBridge.kt:13–16` 还设进程默认选择器，34–58 请求 APP_SERVICES 并区分异常。裸构造依赖安装顺序，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LegacyProxyFetchBridge.kt:265` 另设显式代理。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt:474` 创建通知 socket，542–548 关闭或取消。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/WebDownloadTransfer.kt:57–58` 取消 Call，106、311 有 attempt.use。生成独立壳不装宿主桥，真实适配结果和握手待核。 |

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F25-01` | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt:54`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:79` | 计划推理与题库向量请求在构造链上缺模块路由，内嵌规则可能未落实 | 特化客户端未继承路由 | 中 | 否 |
| `F25-02` | P1 | `apps/android/src/main/java/com/kiyori/platform/accounts/secure/OidcSignatures.kt:45`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderProxyBridge.kt:204–207` | 初始化失败或桥查询无结果可能变为默认网络决策 | 错误与显式策略混合 | 高 | 需兼容设计 |
| `F25-03` | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:95–101`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:405`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:112` | 自定义凭据与跳转策略分散，缺统一逐跳约束 | 认证字段分类不一致 | 高 | 需兼容设计 |
| `F25-04` | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt:89–92` | 上游 5 文件 7 处非成功响应未明确释放，可能占用连接 | 成功路径才消费正文 | 中 | 需兼容设计 |
| `F25-05` | P1 | `libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt:65–77`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3922` | 回调交付竞态或阻塞读缺取消衔接，可能延迟回收、继续传输 | 缺少贯穿正文的生命周期约束 | 中 | 否 |
| `F25-06` | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:91`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt:516`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3903` | 三个操作级 Builder 重建默认池与调度器，实际成本待测 | 传输资源与请求配置耦合 | 中 | 否 |
| `F25-07` | P2 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:29`、`libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:235` | 代理派生客户端按输入驻留，无显式容量上限 | 缓存与凭据生命周期脱节 | 中 | 需兼容设计 |

### P1 的证据、限制与判级

1. **F25-01**　`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:141–146` 的 acquireServiceForPlan 未传 client，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt:434–445` 将默认 buildRestrictedClient 注入 OpenAIResponsesProvider。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt:132–158` 有官方目标约束、头白名单、拒绝并关闭跳转，未接动态路由。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:843–869` 的 requestEmbeddingsCancellable 确实调用该独立字段，取消和 response.use 已落实。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2309` 实例化向量索引，索引文件 807 调用该请求方法。src/main 中 acquireServiceForPlan 仅见声明，未证实计划工厂当前可达，P1 依据为题库调用链。两条构造链均存在模块路由空白；系统 VPN/HTTP 仍可能生效，不能声称实测直连。
2. **F25-02**　`apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptCatalogClient.kt:80–86`、`apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptLoginTransport.kt:159–166`、`apps/android/src/main/java/com/kiyori/platform/engines/CodexImageGeneration.kt:28–37` 的装配异常回到原 builder。`apps/android/src/main/java/com/kiyori/platform/accounts/secure/OidcSignatures.kt:34–45` 的 httpClient 还会把异常分支的 directClient 缓存为 routedClient，且 getOrDefault 的参数会在调用前求值。`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderProxyBridge.kt:83–89`、163、204–207 将状态错误折成 false、查询失败交系统或无效端点交 NO_PROXY。显式 SYSTEM、DIRECT 和 loopback 合法，不能与无法解析合并。发生频率及进程初始化时序待验。
3. **F25-03**　`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:57–73`、251–259 以 host 装载 Cookie 并接收自定义头，没有在 loadForRequest 显式筛选 Cookie.matches 和过期时间。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3906–3919`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt:516–531` 启用跟随并附加头。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:109–115`、405–424 的模型列表允许自定义认证头；`apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:70`、112 的两处检测只覆盖三个名称。标准库自身可能清理部分字段，来源也可能预先限头。这里确认的是规则覆盖差异，未证明实际发送了跨源凭据。反证为下载逐跳过滤、计划客户端拒跳，以及番剧对已识别认证的禁跳。
4. **F25-04**　`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt:89–92` 的 tryParseHtmlForIcons 与 138–141 的 downloadAndSaveIcon 先在失败分支返回。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/UrlMetadataFetcher.kt:76–88` 的 fetch、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/OnlineMusicApi.kt:89–90` 的 executeRequest、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/OnlineMusicDownloader.kt:99–109` 的 downloadFile 类似。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ExtensionFileManager.kt:477–488`、510–513 的 preloadRequires 和 preloadResources 仅成功时读完。成功时 string、bytes 或 stream.use 可结束消费，同文件 181、247 还有完整 use。七处的非成功响应如带未消费正文，缺少显式关闭；不推断每次都有正文、全部进入宿主或必然发生永久泄漏。
5. **F25-05**　`libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt:36–46` 关闭上一次重试响应，最终返回由调用方负责。65–77 的 Call.await 已绑定 cancel，但 resume(response) 缺交付取消关闭钩子。若恢复到调度执行之间取消，调用方未必拿到对象。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3922–3940` 有嵌套 use，读阻塞期间没有本地取消 Call 的监听；`apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceListFetcher.kt:67–96` 候选循环同步 execute 且 finally 关闭，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:424–447` 读 string 后关闭。后两者是取消响应性问题，不能按未关闭重复计数。

## 5. 分阶段打磨与重构方案

文件按行独占，序号指第 2 节完整路径，同行内所有动作合成一个工单。不同阶段的后续项也由该行提交，避免多人重写同一处。带“拟建”的路径仅为建议，当前未创建。

### Phase 1（低风险快赢）

| 单号及发现 | 独占文件 | 实施与收益 |
| --- | --- | --- |
| T25-A / F25-04 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/UrlMetadataFetcher.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/OnlineMusicApi.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/OnlineMusicDownloader.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ExtensionFileManager.kt`、`libraries/webtoapp/source-patches.json` | 按 `docs/doc-src/contracts/webtoapp_packaging.md:7–9` 的审阅补丁流程逐文件更新登记，禁止改上游锁来掩盖差异。七处改为 execute().use，分支返回和流读取均在块内，保留大小限制与错误语义。先核对生成清单再交付。 |
| T25-B / F25-05 | `libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt`，拟建 `libraries/reader/app/src/test/java/io/legado/app/help/http/ResponseHandoffTest.kt` | Call.await 绑定当前协程版本的 resume(value, onCancellation) 关闭未交付对象；保留 invokeOnCancellation 和最终成功对象的使用方所有权。 |
| T25-C / F25-01 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt:54`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:79`，拟建 `apps/android/src/test/java/com/kiyori/platform/network/ServiceRouteAssemblyTest.kt` | 在两条现有 builder 上应用 AI_SERVICES，先与题库配置归属核对。保留认证白名单、禁重发、独立限流和既有构造注入。生产已安装上下文为前置条件。 |

### Phase 2（核心治本）

| 单号及发现 | 独占文件 | 实施与收益 |
| --- | --- | --- |
| T25-D / F25-02 | 序 12、14、19、21，拟建 `apps/android/src/main/java/com/kiyori/platform/network/RequiredNetworkRoute.kt` | `requiredRoutedBuilder(context, module, builder): OkHttpClient.Builder` 仅委托 manager.applyDynamicRoute，初始化失败交既有错误通道，取消原样传播。仅缓存成功装配；JVM 显式注入与生产路径分开。 |
| T25-E / F25-02 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderProxyBridge.kt`、`libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetInterceptor.kt`、`libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetCoroutineInterceptor.kt` | 内部区分 Resolved、Unavailable，桥未决时不得把失败当成 SYSTEM、DIRECT 或“内嵌未启用”。将失败在发起请求前映射到现有可诊断错误，不能依赖平台对 ProxySelector 异常的处理。保留合法系统候选顺序和显式本地规则。 |
| T25-F / F25-03、05 | 序 4、31、40、44，`apps/android/src/main/java/com/kiyori/platform/network/OutboundCredentialPolicy.kt`，拟建 `apps/android/src/test/java/com/kiyori/platform/network/RedirectCredentialScopeTest.kt` | 复用 isSensitiveCredentialHeader 与 filterHeadersForTarget。番剧统一判断，模型与音色对敏感请求沿用目标限制并禁止不受控跳转，脚本权限和逐跳头过滤均通过后才发出。两个列表查询加取消监听、候选间检查与响应 use，先抛取消再处理业务异常。 |
| T25-G / F25-03、05、06 | 序 49、50、51，拟建 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ToolHttpTransport.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ToolHttpTransportTest.kt` | 依赖 F 的策略语义。先用现有 useCancellableResponse 统一脚本下载，在原有 Files.move（序 49 同文件 3965–3969）提交文件前检查取消。每跳重算头与 Cookie 的域、路径、Secure、有效期及所属会话，保留显式不跟随、请求体不可重发和脚本包约束。再测 `suspend fun clientFor(spec: RequestSpec): OkHttpClient`，仅在同策略范围复用基础资源，每次派生后应用原路由与超时；若快照身份无法安全共享，仅共享 Dispatcher。 |

### Phase 3（长尾清债）

| 单号及发现 | 独占文件 | 实施与收益 |
| --- | --- | --- |
| T25-H / F25-07 | 序 56，拟建 `libraries/reader/app/src/test/java/io/legado/app/help/http/ProxyClientLifetimeTest.kt` | getProxyClient 在 204 读缓存，在 220–235 派生、装配代理认证并以原输入为键写回。基础池仍共享，增长对象主要是客户端、键和认证闭包。优先评估仅临时派生；若保留缓存，按配置生命周期设置容量、同步创建与失效，不复制凭据或输出键，不关闭共享池。 |
| T25-I / 全部 | 拟建 `ci/script/check_okhttp_ownership.py`、`ci/tests/test_okhttp_ownership.py` | 建立第 7 节差量守卫。未证实热度的 DoH 分支、调试默认客户端和隔离示例先标用途，再决定是否合并。禁止据本表批量删除。 |

## 6. 兼容性、风险与红线核对表

| 边界 | 保留与回滚 |
| --- | --- |
| 状态与失败 | 主进程 KiyoriNetworkProxyManager 独占加密配置与单 Mihomo。账号、BrowserDownloadManager、PlayerSession、脚本授权、配置修订仍各归原 owner。路由不确定、凭据判据失败或取消转成功均阻断合入，撤销对应工单，不接入静默直连、自动重发或新代理状态。 |
| 连接与协议 | 白名单为序 2、7、15、23、24、25、26、27、29、42 的专用策略及 `apps/android/src/main/java/com/kiyori/platform/network/OkHttpConnectionRetirement.java:9–19`。不得强关共享 HTTP/2 socket。发生跨任务取消、并发流中断或连接选择退化，先撤 T25-G 的池共享部分，保留凭据和关闭修复，独占传输按原方式收尾。 |
| 跨进程与模板 | :reader 不反依赖 :app，桥只查路由；:nightmare 保留 MainActivity、HarnessViewModel、执行器及命名空间。:webtoapp:shell 独立，禁止引入宿主桥，T25-A 代码与补丁登记整组回滚。libraries/terminal 只核父仓边界，不改子模块。 |
| 兼容与数据 | 原生 Kotlin/Compose 和现有 Rust/JNI，版本 0.1.0 / 1。保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/`、AIDL/JNI、native 协议、历史路由、`.operit/config.json`、BuildConfig.OPERIT_MARKET_COMPAT_VERSION。无数据库、偏好或凭据格式迁移，不升级 ObjectBox、不删 UID 备份。T25-H 仅撤进程内缓存实现，不改用户配置。 |
| 输入与资料 | Office、Ubuntu、FFmpeg、ONNX、Mihomo 及离线数据全保留。新克隆缺 `apps/android/libs/office-runtime-arm64`、本地 AAR、`local.properties` 等不计产品缺陷。保护 work 恢复证据、README 双语、历史 TODO 和许可证。无提交、无正式入库。 |

## 7. 防退化制度与自动化守卫设计

1. T25-I 扫 Kotlin/Java 词法标记并解析别名、限定 Builder、无参构造、客户端派生后替换池和显式 proxy。按路径、外层符号、用途及策略差异核准新增点。样例、注释和 JS 包装分别设反例。宿主源码与 WebToApp 生成清单单独比较。变更若缺 owner、模块、清理责任、例外理由则阻断，计数仅作趋势。
2. 对 execute、enqueue 的 onResponse、协程 resume 建立“谁接收、谁关闭”规则。允许 use、覆盖全部退出的 finally、完整消费和明确转交 Closeable。提前 return、取消失去交接、只消费成功正文时要求新增契约用例。以可计数的假响应体核对关闭和交付，不依赖 GC 警告。
3. 在 `apps/android/src/test/java/com/kiyori/platform/network/NetworkRouteGuardTest.kt:21,69` 既有 HTTP/2 并发流和 PAC 候选用例之外，T25-C/F/G 分别覆盖装配、逐跳过滤、调用取消。仅使用虚拟 origin、合成标记和本机替身，断言允许的字段集合与调用次数；日志仅保留模块、结果、布尔值和数量。
4. 资源验收按任务统计 distinct pool、dispatcher、建立连接数、空闲数和任务结束后仍活动的调用。同步 execute 与异步 enqueue 分开看，不能从 Dispatcher.maxRequests 推算同步并发或真实线程数。对照组保持相同协议、路由和取消时序，跨身份复用或重复提交即拒收。

## 8. 后续实测与 `verification_pending` 清单

以下均为具备构建输入且另行获准后的建议，当前未执行。拟建测试须先落地并确认实际运行数大于零，命令在源码根按行串行执行，不使用真实账户、订阅或公网服务。

| 编号 | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| V25-01 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*ServiceRouteAssemblyTest" --tests "*NetworkRouteGuardTest"`，注入路由成功、失败、切代及 PAC 候选 | 计划与题库选择正确模块，账号装配失败无默认客户端发布；旧连接拒绝新请求且既有流不中断。 |
| V25-02 | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ResponseHandoffTest" --tests "*ProxyClientLifetimeTest"`，模拟桥未决、取消、配置轮换 | 未决不发请求，已交付对象归消费者，取消丢失的对象被关闭，缓存受界且普通阅读不被取消。 |
| V25-03 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*RedirectCredentialScopeTest" --tests "*BrowserDownloadTransportTest"`，同源、变端口、跨源、降级及多跳回原站 | 非授权原站字段不继承或复活，目标 Cookie 只取获准身份，HEAD、Range、重试和分片保持任务快照。 |
| V25-04 | verification_pending | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest`，补齐七处失败响应替身测试并核对生成源 | 上游补丁摘要匹配，七处带正文失败、提前返回和读取异常均释放，宿主接桥，独立壳无宿主依赖。 |
| V25-05 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*ToolHttpTransportTest"`，分别在响应头前、阻塞读、交付及文件提交前取消 | 活动 Call 清零，取消后不继续候选、不发布半成品；同配置重复请求减少资源创建，不串代理、Cookie 或取消。 |
| V25-06 | verification_pending | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，随后在授权隔离设备用本机替身核对六类 WebSocket、阅读桥和下载，`adb shell dumpsys meminfo com.kiyori` 辅助观察 | 握手和重连使用当时预期候选，旧实例不能覆盖新实例，关闭后无残留会话；记录进程、线程及连接计数，内存快照不单独证明回收。 |
| V25-07 | verification_pending | `python -B -m unittest discover -s ci/tests -p test_okhttp_ownership.py`，对照本表与新增构造、丢失关闭的夹具 | 同一基线还原 77 处，派生、合法例外和注释分类正确；违规差量阻断，输出不含请求内容或认证信息。 |

### 可核验源码摘录

#### F25-01 · QuestionBankVectorIndex.httpClient

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:79-82`

```kotlin
        OkHttpClient.Builder()
            .dispatcher(dispatcher)
            .connectionPool(ConnectionPool(8, 2, TimeUnit.MINUTES))
            .connectTimeout(20, TimeUnit.SECONDS)
```

题库请求使用独立限流和连接池，同文件 83–85 行继续配置超时并 build，未装配模块动态路由。按实际服务归属验路由，保留调度与超时，不能由此断言设备流量一定直连。

#### F25-02 · OidcSignatures.httpClient

`apps/android/src/main/java/com/kiyori/platform/accounts/secure/OidcSignatures.kt:42-45`

```kotlin
                        KiyoriNetworkModule.APP_SERVICES,
                    )
                    .build()
            }.getOrDefault(directClient).also { routedClient = it }
```

装配失败也会把替代对象写进路由缓存。应只缓存成功决策，保留显式直连与系统模式，解析失败不得被当成其中之一。

#### F25-03 · StandardHttpTools.cookieJar.loadForRequest

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:71-73`

```kotlin
                override fun loadForRequest(url: HttpUrl): List<Cookie> {
                    return cookieStore[url.host] ?: emptyList()
                }
```

这里按主机取整组记录，未在此处按目标路径、有效期和安全属性逐项筛选。按每跳目标及会话验证实际出站集合，不推断已发生凭据外发。

#### F25-04 · FaviconFetcher.tryParseHtmlForIcons

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt:89-92`

```kotlin
            val response = client.newCall(request).execute()
            if (!response.isSuccessful) return emptyList()

            val html = response.body?.string() ?: return emptyList()
```

提前返回在正文消费之前，需覆盖带正文的失败响应和正常交接。**T25-A 原直接写集已撤销**，按 48-C、G195/W028，五个上游文件七处仅作证据，上游原件、来源锁与补丁清单保持只读；只在许可范围内由 W028 修改 `tools/webtoapp/integration.py` 并在 `tools/webtoapp/test_integration.py` 验证唯一锚点、宿主消费与独立壳，超界只交负例并暂停。

#### F25-05 · Call.await 的 onResponse

`libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt:76-78`

```kotlin
        override fun onResponse(call: Call, response: Response) {
            block.resume(response)
        }
```

同文件 67–69 行已取消 Call，仍须覆盖恢复后、调用方接收前的取消窗口。未交接响应由恢复侧关闭，已交付对象仍归消费方。

#### F25-06 · StandardHttpTools.buildConfigurableClient

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:90-94`

```kotlin
        val builder =
                OkHttpClient.Builder()
                        .connectTimeout(connectTimeout, TimeUnit.SECONDS)
                        .readTimeout(readTimeout, TimeUnit.SECONDS)
                        .writeTimeout(writeTimeout, TimeUnit.SECONDS)
```

每次建可配置客户端从新 Builder 开始。复用范围须同时满足路由、身份与请求策略约束，单独测量连接和调度器成本。

#### F25-07 · getProxyClient 的 proxyClientCache

`libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:234-236`

```kotlin
        val proxyClient = builder.build()
        proxyClientCache[proxy] = proxyClient
        return proxyClient
```

同文件 29–31 行定义并发映射，204–206 行按原输入命中，220 行从基础客户端派生。验收关注不同输入下的驻留数量与失效，保留共享池，不输出缓存键。
