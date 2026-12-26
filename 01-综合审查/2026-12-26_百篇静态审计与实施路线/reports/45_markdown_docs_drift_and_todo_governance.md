---
id: "45"
wave: 9
title: "领域契约与用户指南深度内容漂移核查（增量深挖）"
category: "C++ JNI、JS/TS 扩展、配套运行时、CI 制度与文档深查"
scope: ["docs/doc-src/contracts/", "docs/doc-src/architecture/", "docs/user-guide/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-c-docs-standard"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 8
  p2: 10
verification_pending_items: 12
---

# 45 领域契约与用户指南深度内容漂移核查（增量深挖）

## 1. 审计目标、范围、前置基线与扫描方法

读者最容易因三处误导作出有后果的决定。设置默认工作区会同步另一处偏好，开启父对话的计划模式不能保证子智能体只读，选中扩展来源后确认清理会删除扩展日志。应先修这些操作说明，避免用户对文件位置、写权限和诊断记录形成错误预期。没有静态证据证明已发生数据损失或权限绕过。

已核对报告库的 `20261226-blueprint-c-docs-standard` 正式稿及 `work/20261226-blueprint-c-docs/blueprint.md`。施工图 C 以较早的 `68fc7760` 为基线，已有模块数、Room 版本、旧脚本示例、TODO 冲突、目录命名、Markdown 规范及文档检查器增强方案。本篇不重复计数。新增核对的是正文声称的行为能否从当前调用链、策略分支、首选项、资源、扩展注册和限制条件中得到证明。没有修改产品、历史、README、检查器或既有报告，也不建议为兑现旧文字恢复已撤功能。

- 在 `F:\Project\Kiyori` 枚举三个目录的 HEAD 跟踪文件，以 `git grep -l -e '.*' HEAD -- docs/doc-src/architecture docs/doc-src/contracts docs/user-guide` 对照非空文件。逐份读取正文，按段落标题区分现行承诺、旧实测、规范和规划，抓取包、类、文件、入口、数字与条件，再按符号及相关调用方回查源码。第 2 节列每份文档的复核点，第 4 节列命中段、反例和建议措辞。行号含空行，范围端点均计入。
- 对路由沿“可见菜单或工具注册 → 投影过滤 → 资源名称 → 点击目标”反查。对行为沿“UI 保存 → 唯一所有者 → 结果或失败分支”反查。对数字保留比较运算符、单位、适用对象和顺序。类名搜索无结果时另查文件级函数、别名、兼容源集与历史限定，不能单靠零命中判定退役。
- 盘点覆盖 75 份全文。逐份索引只列代表锚点，不代表每条能力都做过动态证明。无从静态裁决的真机、账号、服务端、打包资产及跨进程结果留到第 8 节。未执行应用、构建、脚本、测试、Lint 或联网请求。未跟踪的二进制与本地配置不参与缺失判定。

## 2. 现状量化画像与热点分布

| 目录 | 文件 | 行 | 字节 | 命中文件 | 文件与发现关联 | 未证漂移 | 历史限定 | 设计规范 | 待实测为主 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `docs/doc-src/architecture/` | 26 | 10,134 | 758,832 | 10 | 18 | 7 | 5 | 4 | 0 |
| `docs/doc-src/contracts/` | 27 | 4,855 | 612,079 | 17 | 31 | 8 | 1 | 0 | 1 |
| `docs/user-guide/` | 22 | 2,932 | 267,700 | 13 | 29 | 7 | 1 | 0 | 1 |
| 合计 | 75 | 17,921 | 1,638,611 | 40 | 78 | 22 | 7 | 4 | 2 |

“命中文件”按文件去重，后一列按（路径，发现编号）去重，同一段可能涉及标签和行为两件事。40 份共关联 18 条发现。每篇有命中即优先归入命中文件，其余四类按本次主要裁决互斥计入。设置导航涉及 25 份，工具箱名称或展示条件涉及 12 份。优先联审 `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:61` 与 `docs/user-guide/toolbox.md:79`（各 6 条），再审 `docs/user-guide/extensions.md:27`（5 条），一次处理文件内所有冲突。

### 逐份实证索引

首列的 D00–D74 仅供本报告精确引用，指向同一行的完整路径。后文 D 编号后接冒号表示该文行号。数字对应 F45 的末两位，`=` 表示该复核点未证漂移，`史` 表示有历史限定，`规` 表示设计要求，`待` 表示仍需实测。锚点相对产品库根。

| 文档与抽核行 | 裁决 | 实现或直接反证 | 对照结果与保留项 |
| --- | --- | --- | --- |
| D00 `docs/doc-src/architecture/DEFAULT_TOOLS_ARCH.md:43` | = | `apps/android/src/main/java/com/kiyori/runtime/tools/ToolRegistration.kt:6` | registerAllTools 协调注册。JsTools 是脚本封装所在文件，不能按无同名 class 判缺失。 |
| D01 `docs/doc-src/architecture/RENDERER_ARCH.md:21` | = | `apps/android/src/main/java/com/kiyori/ui/common/markdown/StreamMarkdownRenderer.kt:531` | 拦截流进入 nativeMarkdownSplitByBlock，557 行另一支同走 native，旧 KMP 工具不能反推当前主路径。 |
| D02 `docs/doc-src/architecture/anima_local_generation.md:3` | 史 | `apps/android/src/main/java/com/kiyori/integration/anima/AnimaGenerationRoute.kt:28` | 旧路由进 NightmareRoute，历史 LocalImageTab、模型包与转换证据保留。 |
| D03 `docs/doc-src/architecture/anima_qnn_flexible_canvas.md:3` | 史 | `apps/android/src/main/java/com/kiyori/data/anima/AnimaGenerationRequest.kt:19` | 画布按 modelId 白名单校验，25 行另验 generationSupported。172 图与秒数是旧设备记录，不套给新入口。 |
| D04 `docs/doc-src/architecture/browser_extension_development.md:62` | = | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/extension/BrowserExtensionPackage.kt:119` | 1 MiB、64 文件，70 行另限 16 个 content entry。仓储单独限制安装数，未证页面子集超出约定。 |
| D05 `docs/doc-src/architecture/browser_plugin_platform.md:21` | 15 | `gradle/libs.versions.toml:36` | WebKit 依赖已变，日期内的原检验和长期 worker 方案另存。 |
| D06 `docs/doc-src/architecture/chat_runtime_foreground_service_plan.md:3` | 史 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/ChatRuntimeHolder.kt:54` | MAIN 跟随全局，FLOATING 本地选择。160 行仍有跨会话同步接线，旧勾选表不证明完全没有同步。 |
| D07 `docs/doc-src/architecture/deepseek_web_search.md:31` | 06,08 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchPolicy.kt:29` | 空值才用官方地址，另有用户配置的 HTTPS 端点，工具包无独立页。 |
| D08 `docs/doc-src/architecture/document_engine_integration.md:204` | = | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeTransfer.kt:12` | transferDocumentOfficeOutput 委托流式传递，24 行 consumeOfficeTransfer。DocumentOfficeTransfer 指文件。 |
| D09 `docs/doc-src/architecture/document_workbench.md:90` | 09 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeTableDialog.kt:43` | 表格限 50 行、20 列可证。仅将“分类胶囊”收窄为可选布局，文档内部设置保留。 |
| D10 `docs/doc-src/architecture/kiyori_cross_platform_architecture.md:3` | 史 | `settings.gradle.kts:10` | Flutter foundation 已退役，禁止按旧跨平台设计推导需补齐的产品。 |
| D11 `docs/doc-src/architecture/kiyori_file_manager.md:314` | 01,04,10 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagementPage.kt:81` | 五项候选与 154–158 行一致。设置路径、顶栏旧尺寸需纠偏。 |
| D12 `docs/doc-src/architecture/kiyori_iconography.md:28` | 10 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriChromeGeometry.kt:42` | 普通动作 48，图形 22。搜索字段 48。 |
| D13 `docs/doc-src/architecture/kiyori_material_surfaces.md:11` | 规 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriSurfaceTokens.kt:393` | groupedPage 按深浅用 background 或 surfaceContainer，不能由令牌推断所有页面达标。 |
| D14 `docs/doc-src/architecture/kiyori_motion_system.md:23` | 规 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriMotion.kt:50` | 90/160/240/280/300/340 ms 与 380/260 ms 弹层规格在 50–69 行。减弱动效和设备流畅度另验。 |
| D15 `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:61` | 01,02,04,09,11,16 | `apps/android/src/main/java/com/kiyori/integration/ai/navigation/AppRouteCatalog.kt:91` | 宿主 route specs 与 ToolPkg 合流，95 行含工具箱投影。壳的权限、天气、快捷、文件和设置段混有旧版本现状。 |
| D16 `docs/doc-src/architecture/material_design_system.md:34` | 规 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriSurfaceTokens.kt:393` | 浅色分组画布投影吻合。11 行最小触控为应达到的要求，实际命中范围另验。 |
| D17 `docs/doc-src/architecture/memory_candidate_scoring_formula.md:25` | 12 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2064` | 关键词贡献还乘 BM25 与标题因子，重要性有下限。 |
| D18 `docs/doc-src/architecture/memory_knowledge.md:30` | = | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/memory/MemoryLibraryPlugin.kt:25` | 内置插件提供工具箱项，41 行启动自动保存调度。工具输入和索引并非页面独立持有。 |
| D19 `docs/doc-src/architecture/model_capability_and_resumable_execution.md:44` | = | `crates/kiyori_core/src/assistant/model_request.rs:126` | store 受 background_sequence_resume 门控，凭据套餐还走独立编译路径。图中层次名不必等于类名。 |
| D20 `docs/doc-src/architecture/music_player.md:86` | 14 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicDetailPolicyTest.kt:1` | 测试包迁移，旧 renderer 与上游音乐设计记录不批量改名。 |
| D21 `docs/doc-src/architecture/nightmare_mobile.md:6` | = | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt:18` | 显式 MainActivity，20 行禁动画，21 行传外观。设备首帧未验。 |
| D22 `docs/doc-src/architecture/openai_hosted_web_search.md:439` | 06 | `extensions/openai_web_search/src/main.ts:2` | 仅注册 AI 工具，无搜索工作台。保留结果卡、请求证据与 19 项包变量。 |
| D23 `docs/doc-src/architecture/repository_architecture.md:59` | 11 | `apps/android/src/main/java/com/kiyori/integration/anima/AnimaGenerationRoute.kt:21` | 旧路由转 NightmareLauncher，未发现所述 integration/ai/anima 现行工作台。 |
| D24 `docs/doc-src/architecture/runtime_performance.md:21` | 规 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileSearch.kt:58` | 目录检索有界，59 行默认 10 万项目、2 千结果、4 MiB 内容。性能目标需要设备样本。 |
| D25 `docs/doc-src/architecture/tool_stream_reconcile_plan.md:3` | 史 | `apps/android/src/main/java/com/kiyori/platform/util/stream/RevisableTextStream.kt:40` | TextStreamEventType 仍有回滚事件，174 行说明异步修订时序，旧方案勾选不算新验收。 |
| D26 `docs/doc-src/contracts/README.md:18` | = | `apps/android/src/main/java/com/kiyori/integration/reading/ReaderLauncher.kt:15` | 索引目标确有书架和文档分流，32 行为 openDocument。索引有选择性，未把缺少快捷链接计为错误。 |
| D27 `docs/doc-src/contracts/accessibility_automation.md:87` | 04 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:72` | toolboxEntries 为空，原生工具仍注册，功能模型路径需改。 |
| D28 `docs/doc-src/contracts/ai_execution.md:585` | = | `apps/android/src/main/java/com/kiyori/data/agent/AgentProjects.kt:339` | 须有有效目录，26 行上限 24，绑定不同于对话工作区。194 行累计计数不承诺保留未知扩展。 |
| D29 `docs/doc-src/contracts/ai_interaction.md:66` | = | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:615` | 首页拍照直接 launchPhotoWorkbench，反证旧壳文。PhotoCameraChrome、PhotoConversationGroups 是文件名。 |
| D30 `docs/doc-src/contracts/android_rust_runtime_boundary.md:49` | 13 | `crates/kiyori_core/src/assistant/usage.rs:88` | merge_fields 投影限定字段，未知扩展不按最新整份保留。与 40 共用一次修订。 |
| D31 `docs/doc-src/contracts/artifact_storage.md:14` | 01,04 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ArtifactStorageSettingsScreen.kt:110` | 保存产物根后同步双默认工作区，不能承诺互不影响。 |
| D32 `docs/doc-src/contracts/bilibili_account.md:5` | 04 | `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountRepository.kt:93` | importBrowser 与 116 行 credentialForNativeRequest 留在产品账号 owner，修设置首跳。 |
| D33 `docs/doc-src/contracts/bilibili_bangumi.md:21` | 04,10 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliSharedUi.kt:238` | BiliSearchTopBar 委托中性媒体搜索栏。19 行账号用词随设置更新。 |
| D34 `docs/doc-src/contracts/bilibili_library.md:54` | 10 | `apps/android/src/main/java/com/kiyori/integration/ai/BiliFeatureHost.kt:13` | 五栏同宿主并注入全屏下载。搜索栏直接依赖描述已变。 |
| D35 `docs/doc-src/contracts/browser.md:3` | = | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:221` | getSharedInstance 保持共享入口。267 行独立页面扩展与 AI 包分开。 |
| D36 `docs/doc-src/contracts/cross_platform_runtime_boundary.md:3` | 史 | `settings.gradle.kts:26` | 原生模块仍装配，10 行拒绝旧 Flutter 入口。历史 MethodChannel、桌面端口不计缺失。 |
| D37 `docs/doc-src/contracts/extensions_workspace.md:178` | 03,06,08,09 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:1388` | 批准基于对话仓储，非脚本协调器。另核搜索、Shell 与环境变量。 |
| D38 `docs/doc-src/contracts/github_account.md:3` | 04 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/GitHubAuthPreferences.kt:72` | 同一进程内 deviceLogin，关闭弹窗不等于撤权。修设置首跳。 |
| D39 `docs/doc-src/contracts/image_processing.md:26–29` | 18 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorNavigationAndLayoutRules.kt:47` | 宽高和 IME 决定四种预算，须补两栏并重写临界值。旧工具 ID 迁移保持。 |
| D40 `docs/doc-src/contracts/kazumi_anime.md:21` | 04,10 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:511` | 番剧已直接用共享媒体顶栏，非 Bili 包装函数。账号入口随设置更新。 |
| D41 `docs/doc-src/contracts/kiyori_account.md:22` | = | `apps/android/src/main/java/com/kiyori/capability/entitlement/KiyoriEntitlementContract.kt:52` | 本地强制关闭，23 行以后按启用时理解。只修与此相反的指南。 |
| D42 `docs/doc-src/contracts/legado_md3_reading.md:60` | = | `apps/android/src/main/java/com/kiyori/integration/reading/ReaderLauncher.kt:32` | 书架与文档按 URI/MIME 分流，未反向依赖 app。跨进程返回待验。 |
| D43 `docs/doc-src/contracts/media_downloads.md:30` | 待 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:490` | 内部 BrowserDownloadManager 私有构造可证。实际线程与并发钳制、媒体源交接另验。 |
| D44 `docs/doc-src/contracts/network_proxy.md:7` | = | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyModels.kt:232` | 当前 schema 6。管理器及系统 VPN 路由分开，实网行为未验。 |
| D45 `docs/doc-src/contracts/performance_monitor.md:14` | = | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:283` | runtime_performance 中文为性能监控、默认 DEVICE，旧名为关键词。 |
| D46 `docs/doc-src/contracts/platform_storage.md:150` | 01,04 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriStoragePathsPage.kt:169` | 目录已合并设置，聚合页仍区分日志和备份所有者。 |
| D47 `docs/doc-src/contracts/product_shell.md:113` | 02,04,09,11 | `apps/android/src/main/java/com/kiyori/data/preferences/ToolboxPreferences.kt:26` | 抽屉默认仅记忆库。页面布局、首启包、账号及工具入口另见勘误。 |
| D48 `docs/doc-src/contracts/speech_synthesis.md:5` | 09 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/SpeechServiceProfilesPreferences.kt:114` | 新 TTS 是 SIMPLE_TTS，同名说法需区分目录文字和语音中心。 |
| D49 `docs/doc-src/contracts/speech_transcription.md:5,34` | 04,09 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/SpeechServicesPreferences.kt:91` | 默认 SHERPA_NCNN，5 行表述保留配置职责，修账号路径并区分工作台和设置名称。 |
| D50 `docs/doc-src/contracts/toolbox_workbench.md:20` | 04,06,07,09 | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxToolList.kt:123` | 网格、列表、胶囊三分支可证。搜索、日志和工具名称需改。 |
| D51 `docs/doc-src/contracts/unified_accounts_and_engines.md:76` | 04 | `apps/antigravity-runtime/build.gradle.kts:64` | 主包 applicationId 与 83 行 clone 后缀吻合。管理入口须按可见标签更新。 |
| D52 `docs/doc-src/contracts/webtoapp_packaging.md:50` | 17 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:102` | 传输按字符串长度判定。另区分英文标题。 |
| D53 `docs/user-guide/README.md:3` | = | `apps/android/build.gradle.kts:500` | minSdk 26，518 行仅 arm64-v8a。总指南不意味着每个工具均支持 26。 |
| D54 `docs/user-guide/anima_local_generation.md:8` | = | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt:11` | SDK 31 门槛及显式启动吻合，旧 Android 15 描述已在 128 行隔离。 |
| D55 `docs/user-guide/bilibili_bangumi.md:15` | 04 | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:2703` | 旧入口定位 BANGUMI，仍用模块账号。修设置首跳。 |
| D56 `docs/user-guide/bilibili_library.md:20` | 04 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliHubScreen.kt:245` | MINE 与 221–244 行四个栏目并存，16 行偏好合并有实现。修账号入口。 |
| D57 `docs/user-guide/browser_page_tools.md:19` | = | `apps/android/src/main/java/com/kiyori/feature/browser/BrowserConsoleSheet.kt:130` | 去重历史 20，153 行结果尾部 100。输入限制另有 32,000 字符保护。 |
| D58 `docs/user-guide/document_workbench.md:21` | = | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:233` | 载入最近列表取至多 20。14 行文档内部设置不与工具箱设置冲突。 |
| D59 `docs/user-guide/extensions.md:27` | 04,06,07,08,09 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatViewModel.kt:218` | 能清理扩展日志。另修搜索端点、脚本入口、账号。 |
| D60 `docs/user-guide/files_and_workspaces.md:138` | 01,04 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagementPage.kt:116` | 两工作区并列，140 行单选与本文 13 行冲突。默认目录保存还会同步。 |
| D61 `docs/user-guide/getting_started.md:175` | 02,03,04,07 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:153` | 五页签中没有任务页。新手导航、旧操作说明和日志入口需同步。 |
| D62 `docs/user-guide/interface_gallery.md:86` | 史 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:598` | 截图有明确观察日期。只按新设置入口引导阅读，不据历史截屏推断今日 UI。 |
| D63 `docs/user-guide/kazumi_anime.md:96` | 04 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:188` | MIRROR 走镜像周历，193 行另一支用原站。仅修账号导航。 |
| D64 `docs/user-guide/kiyori_account.md:21` | 05,04 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:470` | 不强制时直接返回 true。设备授权管理仍有效。 |
| D65 `docs/user-guide/memory_knowledge.md:40` | = | `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:320` | 图谱取前 200，348 行刷新同限。不要把图谱上限当工具分页。 |
| D66 `docs/user-guide/music_player.md:9` | 待 | `extensions/music.ts:33` | 现有搜索返回 track_ref、catalog_ref，默认音源可选。旧安装激活偏好和设备发声另验。 |
| D67 `docs/user-guide/network_and_media.md:61` | 04 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:345` | 网络代理已是首页直达，播放器名改为视频。 |
| D68 `docs/user-guide/performance_monitor.md:3` | = | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorActivity.kt:21` | 前后台向同一 PerformanceMonitor attach、detach。设备指标非静态保证。 |
| D69 `docs/user-guide/privacy_and_data.md:65` | 04,09 | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:2715` | 哔哩视频旧路由定位 MINE，账号、日志、协议路径需改。 |
| D70 `docs/user-guide/project_overview.md:9` | = | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:221` | 共享浏览入口可复核，用户模型与权限前提未被写成无条件能力。 |
| D71 `docs/user-guide/text_to_speech.md:5` | 04,09 | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:186` | 中文入口为文本转语音，账号不应沿用旧根标签。 |
| D72 `docs/user-guide/toolbox.md:79` | 02,04,06,07,08,09 | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt:526` | 三态轮转。项目、搜索、日志、默认组与设置多处用旧版。 |
| D73 `docs/user-guide/video_player.md:4` | 04 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerFrameInterpolationPanel.kt:86` | 入口短名为视频，面板按刷新率建议上限。28–29 行锁帧效果作为目标待验。 |
| D74 `docs/user-guide/webpage_packaging.md:3` | 09 | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:220` | 应用工坊是可见名称，网页打包为检索词，旧名称仍可搜。 |

## 3. 制度性与根因诊断

1. **同名对象承担的角色不同。** `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:377–380` 仍定义兼容分组，598 行消费新分区。`apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:367–381` 先按 surface 过滤，再查展示元数据。仅验证常量存在会放过不可见的按钮、旧名称、仅限跳转的兼容路由。
2. **把所有者、保存入口、投影和最终生效条件合成一句话。** `CONTEXT.md:62,67,83–89` 拆开对话工作区、项目归属、产物偏好和计划模式。两个设置页可以同步写两个已有偏好，授权策略亦有构建开关。照搬领域名或旧需求会漏掉这些前置条件。按 `AGENTS.md` 的唯一所有者约束，文档跟随现有 owner，不另造开关或状态。
3. **替换实现时只改了局部章节。** D28 已说明取消硬只读，D61 还用它举例。D60 同时保留并列与单选。D07 错误码总表和响应段不一致。格式或链接检查都无法发现这些反例。应在变更原注册、目录、策略或阈值时同时复查使用指南与领域契约，历史证据只补适用基线。
4. **分级按读者后果。** P1 涉及写权限、目录或日志、授权、网络目的地与费用，或大段核心任务无可执行入口。P2 影响检索、实现定位、复算、局部导航和边界测试。这里计文档缺陷，不将过时的安全承诺直接升级为产品 P0。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F45-01` | P1 | `docs/doc-src/contracts/artifact_storage.md:14` | 默认工作区与产物根被写成互不影响，可能误判后续文件位置 | 跨偏好写入遗漏 | 中 | 需兼容设计 |
| `F45-02` | P1 | `docs/doc-src/contracts/product_shell.md:113` | 旧项目快捷入口、空项目与迁移条件仍被当作默认值 | 历史投影 | 中 | 需兼容设计 |
| `F45-03` | P1 | `docs/user-guide/getting_started.md:228` | 子智能体只读承诺失效，旧审批与资料流程仍在指导执行 | 执行模型更替 | 中 | 需兼容设计 |
| `F45-04` | P1 | `docs/doc-src/contracts/product_shell.md:142` | 按十二入口查权限、账号、配置与存储会走错层级 | 兼容表误用 | 中 | 否 |
| `F45-05` | P1 | `docs/user-guide/kiyori_account.md:21` | 错误地把有效票据列为当前本地图片运算前提 | 忽略开关 | 低 | 否 |
| `F45-06` | P1 | `docs/user-guide/toolbox.md:270` | 两个 AI 检索包被描述成可点击且付费前提示的独立页面 | 注册与界面混淆 | 中 | 否 |
| `F45-07` | P1 | `docs/user-guide/extensions.md:27` | 误称清理只影响应用日志，可能损失所选来源的诊断证据 | 清理作用域过期 | 低 | 否 |
| `F45-08` | P1 | `docs/doc-src/architecture/deepseek_web_search.md:31` | 误称 DeepSeek 只能发往官方，漏写端点配置及失败语义 | 信任边界缺项 | 中 | 需兼容设计 |
| `F45-09` | P2 | `docs/user-guide/toolbox.md:4` | 工具布局、默认分组、显示名和兼容路由混用 | 目录投影分层不清 | 中 | 否 |
| `F45-10` | P2 | `docs/doc-src/architecture/kiyori_iconography.md:28` | 搜索及动作尺寸、图标角色数和媒体组件调用链过期 | 共享组件演进 | 低 | 否 |
| `F45-11` | P2 | `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:62` | 把旧包和已迁移的 Anima 工作台列作现行实现位置 | 包名迁移 | 低 | 需兼容设计 |
| `F45-12` | P2 | `docs/doc-src/architecture/memory_candidate_scoring_formula.md:25` | 公式无法重算检索关键词贡献 | 遗漏排序因子 | 低 | 否 |
| `F45-13` | P2 | `docs/doc-src/contracts/android_rust_runtime_boundary.md:49` | 未知扩展保留及 4 MiB 限制被错误归到 usage 合并 | 协议阶段混淆 | 中 | 需兼容设计 |
| `F45-14` | P2 | `docs/doc-src/architecture/music_player.md:86` | 旧播放器测试包无法命中当前用例 | 测试限定名迁移 | 低 | 否 |
| `F45-15` | P2 | `docs/doc-src/architecture/browser_plugin_platform.md:991` | 浏览器插件现行编译依赖版本写旧 | 版本记录未分期 | 低 | 否 |
| `F45-16` | P2 | `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:112` | 天气出口、数据来源和相机动作仍按旧壳说明 | 首页接线变化 | 低 | 否 |
| `F45-17` | P2 | `docs/doc-src/contracts/webtoapp_packaging.md:50` | 打包桥阈值单位、英文工具名有误 | 字符串和字节混淆 | 低 | 需兼容设计 |
| `F45-18` | P2 | `docs/doc-src/contracts/image_processing.md:26` | 图像编辑布局缺失两栏和输入法条件 | 分支覆盖不足 | 低 | 否 |

### F45-01　修改默认目录时另一处也会变

| 文档行与原说法 | 实现证据 | 建议替换或限定 |
| --- | --- | --- |
| D31:14 “修改它们不改写此偏好”，D60:269、290、294、296–297 将工作区入口和 AI 默认产物分两处说明 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ArtifactStorageSettingsScreen.kt:110–124` 先 `setRoots` 再更新文件管理两字段。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:255–280` 反向同步。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriStoragePathsPage.kt:169–190` 两行都转 `ARTIFACT_STORAGE` | 改成“设置 → 存储路径 → Android 工作区或 Linux 工作区。保存会同步该环境的文件管理默认入口与 AI 默认产物根。已有文件不会随之迁移，已有对话绑定、显式目标和权限仍按各自规则处理。”保留对第三方和远端文件系统的限制。 |
| D46:148–151 “首页二选一”，D60:138–140 “四个内置位置”“单选”，与 D60:13–14、D11:154–158 相抵 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagementPage.kt:66–81,116–120,148–151`，旧选择仅供迁移 | 写明内部存储、Linux、Android 工作区、Linux 工作区、回收站是五个可管理的位置。区分可选集和当前显示列表，保留隐藏、排序、两内置工作区不可改名删除。 |
| D15:127、474 “其余空动作”“八个文件分类、七个快捷访问和四个存储位置”“固定为 0项” | 同页分类计数来自实际映射，`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomePage.kt:102–106,146,195–205` 有快捷集合和回收汇总 | 改为六类计数、四项默认快捷及自定义项、按偏好展示位置。去掉“最近删除”恒为空动作的承诺，未加载与真实零值分开。 |
| D11:314、D46:153、D60:286 仍写“更多功能 → 存储与路径” | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriStoragePathsPage.kt:157,169–190` | 改为设置首页“存储路径”，按用途委托，详见 F45-04。 |

不能写成跨存储原子提交。设置页失败路径有条件补偿，`apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:670–688` 另有先改文件偏好再用 `runCatching` 调用 `setRoots` 的路径，局部未见消费该结果。侧栏可达性、两次写之间中断和恢复后的状态需 V45-01。此处不改变保存顺序，也不增设同步服务。

### F45-02　“项目”是历史选择维度，旧独立入口已退出主目录

- D47:113–119、202–206 仍描述概览、对话、任务与资料四分区，写“项目”“记忆库”默认双快捷、`main.projects` 和 `native.projects`，宣称旧空清单补入项目并写 `ai_drawer_projects_managed_v1`。D15:291–292 和 D72:79–80 延伸为长按添加、按“项目与任务”搜索。`apps/android/src/main/java/com/kiyori/data/preferences/ToolboxPreferences.kt:26,97–99,211–216` 的默认值仅 `toolbox.memory_library`，已有清单去空白和重复，显式空清单保留。`apps/android/src/main/java/com/kiyori/app/ai/screens/ScreenRouteRegistry.kt:442–445` 按目录投影，没有上述独立项目注册。改为“未配置时仅默认提供记忆库。已有快捷顺序由用户配置决定。项目请从对话历史中的项目分区进入。”去掉已无当前接线的四分区和迁移写入说明，旧 ID 不做清理。
- D61:287–292 “工具箱 → AI 助手 → 项目”“新建空项目”“关联已有对话”，305–311 “任务 → 协作项目”“设为项目工作区来源”。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:158–165,251,1335` 组织最近、项目和归档，`apps/android/src/main/java/com/kiyori/data/agent/AgentProjects.kt:26,332–341,418` 校验绝对目录，至少一条有效路径，最多 24 条。改为“从对话历史选择项目，在当前对话工作台查看项目和工作区。项目需要 1 至 24 条有效绝对目录路径。”按 D28:582–587 区分项目目录、对话归属、单个对话的工作区，不承诺不绑定目录的空项目或用某个对话当全项目来源。

### F45-03　旧任务验收链与当前执行权限冲突

**优先纠正 D61:228–230。** “主对话处于规划模式时，子智能体最多只能读取”与 D28:608 相反。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1365` 确实传入父计划模式，但 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:187–224` 中该布尔量只保留兼容形参，实际求交的是请求或默认档、旧只读标记、父会话上限、全局开关和工具集合。应写“计划模式本身不限制为只读。需要只读时选择只读档并核对实际权限和工具范围。写入仍受权限、审批和工作区约束。必需能力不足时不会创建子对话。”保留 D61:243、246 正确的派生上限和新装默认。

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:153,239–241,555–663,2269–2273` 默认工作台，另有变更、编队、消息、审计。`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:150,739,864` 接入当前对话。结合 `CONTEXT.md:84–89` 明确移除的旧流程，按下表改写，不能凭“任务”字符串存在就恢复旧教程。

| 原文段与可识别字句 | 当前可写入的操作或处理 |
| --- | --- |
| D61:172–182 “对话详情 → 任务 → 创建任务”、逐步验收 | “在当前对话详情打开工作台，查看目标和任务。AI 通过 `manage_conversation_plan` 更新清单。”保留用户核对输出的提醒。 |
| D61:184–206 “有界自主执行”、`6*7=42`、等式自动验收 | 撤出当前步骤。工具回执不构成通用验收，执行限制也不等于旧算式策略。 |
| D61:208–220 “委派只读审查”、90 秒、验收并采纳、修改后重新核验 | 删除这组按钮及超时承诺。成员协作和审批指向编队或谱系，历史核对指向消息和审计。 |
| D61:294–303 “项目中心的任务”“概览”“任务” | 用上述五页签和默认工作台替换。不要把其他对话的任务聚合、待验收筛选写为当前入口。 |
| D61:305–311 项目来源工作区与协作任务 | 依 F45-02 重写项目关联段，不能从项目目录推导所有对话自动共享设置。 |
| D61:313–315 “资料 → 关联资料”、40 项，317–320 “对照资料”、256 KiB、40 行、12,000 码点 | 从现行教程去掉整个专用资料流程。文件权限及泄密提醒可保留，不将旧阈值移植给通用文件读取。 |
| D61:322–328 核对版本、三步、每次 5 分钟共 9 次，330–333 引文和重做 | 去掉该专用请求模板与次数承诺。当前工具能力、调用次数和内容核查分别以实际执行限制和审计为准。 |
| D61:335–339 “另存为 Markdown”、8 条保存记录，345–350 最近 40 项、未验收前禁归档或解绑 | 不再承诺该报告导出、记录数和项目门槛。D61:341–343 的 `digest_only` 独立保留，只去掉旧任务验收暗示。352–354 工作区规则另有 `apps/android/src/main/java/com/kiyori/runtime/workspace/WorkspaceRuleFileReader.kt:21–22,64` 支持。 |
| D37:178–182 `PlanSubmissionCoordinator` “先保存计划，再关闭该聊天的计划模式” | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:124,413–428,1386–1408` 调 `approvePlanToConversation`，仅 `requestExecution` 为真再请求执行。按 D28:595 写成“批准将目标与任务提交到当前对话，是否请求执行另行判断。”去除文件串行、自动关闭偏好和旧重启回执保证，保留不盲重发原则。 |

### F45-04　设置首页逐段纠偏

**用可见目录作对照。** `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:198–365,598,1110` 依次声明、遍历 `kiyoriSettingsHomeSections` 并优先读 `titleRes`。当前中文五组共 19 行如下。`apps/android/src/main/res/values/strings.xml:6360,6797–6798,6816` 和 `apps/android/src/main/res/values/strings_agent_settings.xml:3,15,17,50,54` 给出资源文本。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDownloadSettingsPage.kt:85`、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAdBlockSettingsPage.kt:82`、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriVoiceCenterSettingsPage.kt:42` 给出短标题。

| 分组顺序 | 从上到下的中文标签 |
| --- | --- |
| 1 | 账号、智能体、工具箱 |
| 2 | 浏览器、下载器、文件管理、广告拦截 |
| 3 | 阅读、音乐、视频、语音 |
| 4 | 界面、权限、存储路径、数据管理 |
| 5 | 日志、网络代理、使用引导、关于Kiyori |

| 文档定位与原表述 | 直接证据与建议措辞 |
| --- | --- |
| D15:46、128、131、476、480、516 “AI 助手”“四张…每张固定三行”“第九项”“数据备份”，D47:136、142–143、216–223 “界面定制”“十二入口”“固定为 54dp”“第三组” | 用上表替换整组及顺序，广告拦截为第 7 行。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:153,377–404,1100` 的 4×3 表仅供兼容，现行行高下限 52dp，可随文字增高。D15:516 的账号不能仅归 GitHub 偏好，按 D51:7 的平台分工说明。保留来源会话和已有存储 owner。 |
| D47:230–231 与 D61:47、51、57 “第一个搜索”“第二个扫码”“第三个更新” | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:551–559,589–594` 只给两个顶栏动作留位。改为“点设置页搜索框搜索，右上角可扫一扫或切换主题”。删除空更新按钮及四图标色序。 |
| D15:49、301、305–309、404、480 的 21 项、三组、更多功能，D61:29、D72:109 旧“权限管理”首跳 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingContract.kt:93–117`、`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionPresentation.kt:34–40`。改“设置 → 权限”。保留 D15:307 的 23 项，用 D61:28 的五个用途组替换三组，区分可请求和已授权。 |
| D15:480、667 “窄屏和大字体单列”，D47:252、D61:31 “更多功能”底部重看 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:1110–1115` 固定双列，长文增高滚动。改“设置 → 使用引导”，首启状态与重看分离。真机裁切仍需验。 |
| D15:480、D69:72 “更多功能”内协议并统一先返回该页 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:637–654,781–806`。改“设置 → 关于Kiyori → 开源协议、用户协议或隐私政策”，按实际来源返回，正文、版本与同意记录不改。 |
| D15:480、D61:37 “网页浏览器”，声称已移除重复过滤区 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBrowserSettingsPage.kt:132,182,267,668`。改“设置 → 浏览器 → 网页主页”。广告拦截仍有浏览器内接线，保留同一存储，勿把首页直达解释成唯一入口。 |
| D11:73、263、321，D60:37、143、152 “设置 → 文件管理器” | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:64`。首跳改“设置 → 文件管理”，保留“过滤与隐藏”等具体条目和应用内文件管理器称呼。 |
| D11:314、D46:153、173、D60:286、D69:46 “更多功能 → 存储与路径”，D31:14、D60:269 “AI 助手 → AI 产物保存位置” | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriStoragePathsPage.kt:157,169,248` 与 `apps/android/src/main/java/com/kiyori/app/ai/shell/AgentSettingsCatalog.kt:243–249`。改“设置 → 存储路径 → 日志与自动备份”或“设置 → 智能体 → 产物存储”。产物也可点两工作区行，参见 F45-01。 |
| D67:53、61、D73:4 “视频播放器”“更多功能 → 网络代理” | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriPlayerSettingsPage.kt:129`、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:345`。写“设置 → 视频 → 在线播放缓存”“设置 → 网络代理”，保留工具箱代理入口与播放器内快捷面板。 |
| D51:7、49、76 “AI 助手 → 引擎管理”，D61:91 “模型与 API”调整上下文 | `apps/android/src/main/java/com/kiyori/app/ai/shell/AgentSettingsCatalog.kt:69–82` 区分“模型与服务商”和“智能体管理”。运行时从“设置 → 智能体 → 智能体管理”选择，Kiyori 的上下文进“上下文窗口与自动总结”，见 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriRuntimePage.kt:170–178`。不改引擎连接、会话和实际服务商标识。 |
| D27:87、D50:25、117、D72:184、220 “设置 → 功能模型”，D60:241 “上下文与总结”调整每轮上限 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriRuntimePage.kt:162–165,190–194,231`。自上述管理页进入 Kiyori，分别选“功能模型分配 → UI控制器”和“执行限制”中的请求上限。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchCatalog.kt:137–160` 另有“控屏模型”搜索直达，功能项标题见 `apps/android/src/main/res/values/strings.xml:1679`，不据此压短逐级路径。 |
| D47:223、D72:119 “个性化与交互”“上下文与工具”，D15:480 “只保留语音唤醒” | `apps/android/src/main/java/com/kiyori/app/ai/shell/AgentSettingsCatalog.kt:228–249`。改“设置 → 智能体 → 语音与唤醒”或“产物存储”，配置与工作台的异名见 F45-09。 |

**账号首跳单列。** `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:205–206` 和 `apps/android/src/main/res/values/strings.xml:6797` 给出“账号”。以下路径只在指向设置首页时将“我的账号”改为“账号”，例如“设置 → 账号 → GitHub”。D47:167 的“前往我的账号”、D59:50 的等待中返回原页等须核对具体按钮或详情标题，不全局替换。账号根仍汇总各服务，授权不集中迁移。

| 影响段 | 具体文档行 |
| --- | --- |
| 平台与账号契约 | D32:5、D33:19、D38:3、13、D40:266、D47:7、167、D49:34、D51:7、39、130、149、156 |
| 登录、媒体、语音与隐私指南 | D55:15、D56:20、D59:48、50、67、D63:96、D64:3、11、D69:14、D71:27、35、D72:135、168 |

### F45-05　当前未把本地激活当成图片计算门槛

D64:21 “图片生成的模型运算需要本机有效授权”把启用后的行为提前写成无条件限制。D41:22–23 已分阶段。`apps/android/src/main/java/com/kiyori/capability/entitlement/KiyoriEntitlementContract.kt:52,60` 的 `enforcedLocally = false` 进入 `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:470` 和 `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriEntitlementProvider.kt:33` 的放行分支。建议写“当前版本不要求先激活本机票据才能执行本地图片生成。设备和票据仍可管理。若以后开启本地授权限制，再按授权状态处理。”保留 `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt:11` 的 SDK 31 门槛，不推断服务端、硬件、模型文件或未来发行政策。

### F45-06　搜索包只注册 AI 工具

`extensions/openai_web_search/src/main.ts:2` 和 `extensions/deepseek_web_search/src/main.ts:2` 均注明 `AI tool only`。两份 `extensions/openai_web_search/manifest.json:16`、`extensions/deepseek_web_search/manifest.json:16` 默认关闭。`extensions/openai_web_search/src/packages/openai_web_search.ts:96–115` 与 `extensions/deepseek_web_search/src/packages/deepseek_web_search.ts:83–101` 为 AI 工具声明。不能从宿主桥、结果卡或权限参数推导独立页面。

| 文档段落与原说法 | 应改成的边界 |
| --- | --- |
| D22:439–442 “工具箱入口”“查询页”“服务配置”，551 “探测按钮”，D37:329 “设置页的明确动作” | 先在扩展包管理中配置并启用，供 AI 调用。保留绑定、主聊天证据、取消和显式探测约束。独立查询与配置子页退出当前操作说明，探测按钮是否由其他宿主页面展示待验。 |
| D50:51、172–185 OpenAI 控件圆角、最近八次、筛选、互斥和配置子页 | 从当前工具箱契约移出专属页面规则，已退役部分可注历史。参数校验、凭据只由宿主持有、证据与调用约束仍按桥和包定义，不连带撤销。 |
| D72:191、270–274、276–279、281–285 两包列为目录项、8,000 字表单、回答与来源分区、历史恢复、折叠诊断 | 从扩展页面清单移出两包。改为“配置对应包后，可在允许使用该工具的聊天中发起检索。查看聊天工具结果及来源，调用可能产生费用。”不把旧表单长度泛化为所有模型的输入限制。 |
| D07:42、52、73、77 工作台、发前提示、真机验收，D59:121、D72:289–295 打开服务配置、手输再点搜索、结果展开 | 写“配置包环境变量，启用后按工具调用发起。设置前核实目标服务和费用。”保留空结果、请求参数、限流与失败说明，去掉每次弹窗和独立按钮保证。将真机验收对象改为包配置、工具调用与聊天结果卡，原待验状态保留。 |

### F45-07　清理按所选来源执行

D59:25–27 “只清当前应用日志”“独立插件日志保留”会误导清理操作。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleRecords.kt:10–16` 有五源，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatViewModel.kt:208–249` 先取所选 source，再分别清应用、调用 `AppLogger.clearExtensionLogs()`、清阅读目录、清阅读崩溃目录或清图片生成归档，后者可按任务且保护活跃任务。建议写“先核对所选来源或目标任务，必要时先导出再确认清理。扩展日志也可被清理，图片生成运行中任务受保护。”不暗示一键同时清五源。

D50:129–139 和 D72:234–240 只列“应用模块 / 扩展脚本”，把预览筛选和实时刷新泛化。改列“应用、扩展、阅读、阅读崩溃、图片生成”。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleScreen.kt:97–100,231–237` 只允许前三者在页面活跃、生命周期至少 STARTED 且开启实时刷新时每两秒轮询。文件预览与崩溃或任务列表分别说明。保留导出前人工核对与脱敏边界。D61:371 “应用运行日志”入口改“工具箱 → 日志”或“设置 → 日志”，与对话审计分开。

### F45-08　DeepSeek 收件端可配置

- D07:10、31、35–38 “不提供用户可改的 endpoint”，D37:338 “固定调用”“只开放”四项，D59:119 及 D72:289、293、295 仅指官方。`extensions/deepseek_web_search/manifest.json:19–67` 第五类配置是 `DEEPSEEK_WEB_SEARCH_ENDPOINT`。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchBindingResolver.kt:9,34` 读取，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchPolicy.kt:29–90` 空值用官方，否则要求 HTTPS、有效主机，禁止用户信息、查询和片段，按既有路径规则补齐或替换后缀，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchGateway.kt:241–247` 使用解析后的地址。
- 建议改为“默认使用官方 Search API。填写自定义端点后，请先核实服务方和密钥适用范围，查询及鉴权将发往解析后的服务地址。包级 Key、默认数量、正文选项、超时和端点独立配置。”D07:52、D72:291、293 的官方计费口径只适用于相应服务，不能据此推断第三方价格或已完成费用确认。不展示真实凭据。
- D07:50 已列 `RESPONSE_SCHEMA_INVALID`，59 行又写 `INVALID_RESPONSE`。按 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt:113` 统一为前者，端点校验补 `ENDPOINT_INVALID` 与 `ENDPOINT_NOT_HTTPS`。保持无效结构、无结果及网络错误分开，勿改 wire code。

### F45-09　工具箱先确定可见性，再取展示文字

| 需要纠偏的段落 | 对照与可落地文案 |
| --- | --- |
| D09:90、D15:478 只述分类胶囊，D47:196、D72:4–5 “两种布局” | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt:526–528` 依次列表 → 胶囊 → 网格 → 列表。`apps/android/src/main/java/com/kiyori/data/preferences/ToolboxPreferences.kt:25,30,100–103,177` 优先判 `gridKey`，再读原模式，缺省列表。改为“三种布局沿用同一工具目录和用户设置”。保留初始常用文档和音乐，不能据此重写历史偏好。 |
| D15:402–403 “直接统计…TOOLBOX”，478 分类漏图片处理 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAiDrawer.kt:273` 调 `buildToolboxCatalog(...).size`。`apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:26–34,359–381` 合入文档、音乐、阅读、天气，再过滤去重。按构造后的目录计数，分组补图片处理。 |
| D47:216–223、D72:4、118–119 “页面布局”管理常用与分组 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriToolboxSettingsPage.kt:96–105,359,493–504`，`apps/android/src/main/res/values/strings.xml:6372,6374,6668`。改“设置 → 工具箱 → 工具布局”。常用、分组、快捷与工具管理分别有入口。语音配置条目不要与独立语音中心混排。 |
| D48:5 “文字转语音”，D49:5 “设置中的语音转文字”，D71:5、13 “文字转语音” | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:185–195`。工具箱为“文本转语音”“语音转文字”，工具箱设置为“文本转语音”“语音转文本”。只改按钮引用，不改正文自然用语和配置存储。 |
| D47:175、D50:20–21、143、D72:109、175、179–183、D74:3 “网页打包”“日志控制台”“性能诊断” | `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:219–224,235–245,275–286,359–364`。当前列表写“应用工坊”“日志”“性能监控”，保留旧词供搜索。默认设备管理列入网络代理、性能监控，开发调试保留日志、应用工坊，影音阅读补天气。模型服务商仍为网页导航。用户已改分组优先。 |
| D59:19–23 “工具箱中的 Shell”，D37:308–309 的执行器页，D69:65 “工具箱 → 哔哩视频” | `apps/android/src/main/java/com/kiyori/app/ai/screens/ScreenRouteRegistry.kt:242–260,315–325,442–445,642` 中旧路由 surface 缺省为空，只有统一哔哩哔哩条目投影。`apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:2715` 定位 MINE。改“工具箱 → 哔哩哔哩 → 我的”。按 D47:176 将 Shell 说明限定在兼容入口，不能将命令终端当成同一页。 |
| D47:175 “手机自动化合并任务/配置”若作当前目录项，D72:184 已给出反例 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:72` 不提供工具箱条目。标明经 AI 对话使用。保留调试器、旧路由、权限和迁移语义。 |

### F45-10　共享顶栏与实际调用方

- D12:27–28、35、39–40 “40dp”“42dp”“左槽位 40dp”，D11:332 与 D40:36 同沿用 40dp。`apps/android/src/main/java/com/kiyori/design/theme/KiyoriChromeGeometry.kt:29–46` 规定普通动作 48dp、图形 22dp、末端 8dp，搜索左右槽与字段均 48dp，图形 21dp，间隔 6dp，栏高 64dp。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriTopBarActions.kt:330` 是消费端。按此写共享几何，不以旧设置四图标定义。D12:49 “35 组”按 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriIconColors.kt:14–58` 的 40 个枚举成员纠正，优先写按角色取明暗配色，避免固定总数。不把成员数量等同不同色值数量。
- D11:60、332、334、355 的“搜索、筛选、排序、刷新”及五个常驻按钮均不完整。`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:199–251` 宽度足够时显示搜索、筛选、排序、上一级，紧凑时显示搜索、上一级、更多视图操作，更多中有筛选、排序、刷新当前列。删去把刷新固定在顶栏的承诺及旧色序，保留双栏下拉刷新。D11:339 的日期记录不覆盖，分类检索页有独立刷新入口。
- D33:21、D34:54 “直接使用…`KiyoriFileSearchTopBar`”，按 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliSharedUi.kt:238` 改为 `BiliSearchTopBar` 委托 `KiyoriMediaSearchTopBar`。D40:21–22 的 `BiliTopBar`、`BiliSearchTopBar` 和底栏依赖，按 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:504,511–517,828` 改为直接使用 `KiyoriMediaSearchTopBar`、`KiyoriMediaTopBar`、`KiyoriMediaBottomBar`。搜索、历史、下载、刷新次序可保留。

### F45-11　包名要跟随实现源集

| 旧声明 | 对应实现及纠偏 |
| --- | --- |
| D15:61–62 注册和路由都归 `com.ai.assistance.operit`、`com.kiyori.integration.operit.navigation` | `apps/android/src/main/java/com/kiyori/app/ai/screens/ScreenRouteRegistry.kt:1` 在 `com.kiyori.app.ai.screens`。`apps/android/src/main/java/com/kiyori/integration/ai/navigation/AppRouteCatalog.kt:1,6–18,91–95` 在 `com.kiyori.integration.ai.navigation`，汇集宿主、`com.kiyori.app.ai.navigation` 与 ToolPkg 投影。不能据 Gradle namespace 判断 Kotlin 包。 |
| D15:316、654，D47:250 `integration.operit.onboarding` | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingPermissions.kt:1,113`。改为 `com.kiyori.integration.ai.onboarding`，保留首启和权限共享职责。 |
| D23:59–60 `integration/ai/anima` “任务协调和局域网工作台接线” | `apps/android/src/main/java/com/kiyori/integration/anima/AnimaGenerationRoute.kt:21,28` 和 `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt:18–21`。当前旧入口经路由转 Nightmare 原生启动器，原工作台归历史说明，不增加适配层。 |

### F45-12　关键词分数要能重算

D17:24–25 只列 `importance * keywordWeight * coverage / (60 + rank)`。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:101–102,350–369,2053–2068` 按 1 起始排名对单候选累加。建议把关键词分路改写为下式，标签、语义、关系分路不变。

~~~text
coverage = 1                         当匹配数或总数非正
         = 1 + 0.6 * matched / total  其他情况
n = clamp(bm25 / max(1, maxCandidateBm25), 0.15, 1.5)
bonus = 1.25（标题精确命中）或 1
keywordScore += max(importance, 0.1) * effectiveKeywordWeight
                * coverage * (0.65 + 0.35 * n) * bonus / (60 + rank)
~~~

这里的权重已按模式处理。其余条件相同且归一值为 1 时，标题精确命中分量是普通命中的 1.25 倍。该比值只描述此分量，不承诺最终排序。

### F45-13　usage 的字段与大小限制分开写

D30:49–50 写“未知扩展仅保留最近一份”“合并结果…4 MiB”。`crates/kiyori_core/src/assistant/usage.rs:77–117,407–411,537–551` 从空对象开始，只投影 `COUNTS`、`DETAILS` 及列举的明细指标。已有测试文本对 `attribution` 等断言缺失。改“计数取最近非空值，保留显式零及已知嵌套计数对象。未知顶层或明细扩展不保证保留。”不能将明细对象的保留推广到整份供应商元数据。

`crates/kiyori_core/src/assistant/responses.rs:12,140–144` 的流端合并后序列化超 4 MiB 拒绝替换。`crates/kiyori_runtime_jni/src/lib.rs:26–38` 的 `observeUsage` 分别限制 previous、update 为 16 MiB，不推导输出上限。与报告 40 的 F40-06 同一问题，跨报告汇总只计一次，D30 修订交 PR40-B。

### F45-14　播放器定向测试限定名

D20:86 使用 `com.ai.assistance.operit.core.player.Music*Test`。`apps/android/src/test/java/com/kiyori/runtime/player/MusicDetailPolicyTest.kt:1` 属 `com.kiyori.runtime.player`。当前验证块改用 V45-10 的完整命令，保留历史测试记录原样，后续以实际命中的测试类和非零执行数确认。

### F45-15　区分浏览器依赖与日期记录

D05:17–22、991、2001 把 `androidx.webkit:webkit:1.17.0` 标成当前值。`gradle/libs.versions.toml:36,175` 与 `apps/android/build.gradle.kts:1565` 的 `libs.androidx.webkit` 指向 1.18.0。给 2026-08-27 段加历史适用范围，现状段写“当前仓库声明 1.18.0，实际 feature 仍取决于系统 WebView provider 与能力查询”。不覆写旧元数据日期，不宣称打包了 Chromium 或长期 worker 计划已落地。

### F45-16　软件首页天气与相机分流

- D15:112、227 “当前城市天气网页”“天气提交…新 WebSession”。`apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:382–385` 点击和长按传不同布尔值，`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1300–1304` 组合 `WeatherAppScreen`。改“点天气打开应用内天气页，长按打开城市管理”。网页搜索的新窗口规则只保留在实际网页搜索分支。
- D15:117、212 “附件/语音/相机 → AI 首页”“120×32dp”。同一首页文件 299–300、605–615 行给出 120×40dp，语音走 AI 快捷动作，相机直接 `launchPhotoWorkbench(context)`。按 D29:66 拆分相机动作，不改附件与语音权限语义。
- D15:263 “NETWORK_PROVIDER”“locality 是唯一城市字段”及单一 Open-Meteo 表述。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherLocationResolver.kt:129–136,218` 有条件加入融合定位，另考虑网络和 GPS，城市候选还含 subAdminArea、adminArea。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:323–378,816` 依模式和配置选和风或免费源，免费源先 Open-Meteo，既有失败分支尝试 MET Norway。和风已配置时失败应显式报告。保留 30 分钟首页间隔，按实际服务商说明坐标传输，不把一家条款套到其他来源。

### F45-17　应用工坊与跨进程交接

D52:13 “App Studio”按 `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:219–224` 改为 “App Workshop”，`toolbox.html_packager` 及检索词不动。D52:50 “超过 48 KB”按 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:81,102,428` 改为“请求 JSON 与成功回复分别按 Kotlin 字符串长度判断。至多 48,000 个 UTF-16 码元走内联，超过时文件交接。”恰好 48,000 仍内联。24,000 个非 BMP 单码点字符就可能达到这个长度，不能换算为 UTF-8 字节或 Binder 总配额。

### F45-18　图片编辑器必须按顺序判布局

D39:26–29 将窄窗及 600–839dp 一概写成单画布，横向从 600dp 起，三栏需高 480dp。按 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorNavigationAndLayoutRules.kt:36–47,62–65,79–83,100` 的 `resolveEditorLayoutBudget` 改为下表。使用可用宽高，先分别钳至最少 240dp、200dp，再自上而下取首个命中项。

| 条件 | 结果 | 边界反例 |
| --- | --- | --- |
| 宽 ≥ 840 且高 ≥ 440 | `EXPANDED_THREE_PANE` | 840×440 已三栏，首分支未另排除 IME |
| 宽 ≥ 560、高 < 440、无 IME，扣除导轨和当前面板后仍有 ≥ 280 | `COMPACT_LANDSCAPE` | 560×400 且无活动工具可命中 |
| 宽 ≥ 720、高 ≥ 440、无 IME | `MEDIUM_SPLIT` | 720×440 有独立两栏分支 |
| 其余 | `COMPACT_PORTRAIT` | 720×440 且 IME 可见回到紧凑布局 |

这里复核预算决策，旋转后的实际焦点、画布和缩放保留另验，不能直接从返回枚举推断。

## 5. 分阶段打磨与重构方案

以第 2 节的 D 号为文件唯一键，一个工单负责同一文件的全部段落。40 个命中文件中，45 承担 39 个，另 1 个由既有 PR40-B 独占。各工单只改文本，在待修版本重新定位锚点，保持能复用的章节锚和跨文链接。若其他领域报告也要修同一段，合入该文件的唯一工单，不以功能域拆开并发改同一文档。

| 阶段 | 独占工单 | 精确文件键 | 交付与验收 |
| --- | --- | --- | --- |
| 1 | PR45-A | D31、D46、D60、D64 | 文件与账号。先改双向同步、并列目录与授权前提，保留历史迁移说明。 |
| 1 | PR45-B | D37、D59、D61、D72 | 执行与操作指南。五页签、子智能体权限、旧项目、搜索、日志和同页路径一起改。 |
| 1 | PR45-C | D07、D22、D50 | 检索架构与工具契约。同步两包入口、端点与日志来源，原协议证据保持。 |
| 2 | PR45-D | D11、D15、D27、D47、D51 | 壳、文件与模型契约。依首选项、设置目录和投影修正，含首页天气、相机、权限及包名。 |
| 2 | PR45-E | D09、D32、D33、D34、D38、D40、D48、D49、D55、D56、D63、D67、D69、D71、D73、D74 | 按上述入口表逐文档改显示文字与调用关系，保留各平台详情页原名和既有配置职责。 |
| 3 | PR45-F | D05、D12、D17、D20、D23、D39、D52 | 回填公式、阈值、当前编译依赖、测试包、角色数和路由位置，日期记录分栏保留。 |
| 3 | PR40-B | D30 | 外部依赖。只向报告 40 传本篇段落核查结论，45 不重复提改。 |

**Phase 1（低风险快赢）。** 先纠正可能导致误写、误删、误判权限和计费的段落，PR45-B 与 C 在同一轮对照阅读。替代路径先给可执行入口，再说明限制，删除操作步骤时保持链接仍指向有效解释。

**Phase 2（核心治本）。** PR45-D 明确现状目录、稳定标识、兼容作用域三者区别，PR45-E 仅在操作指令引用中文可见标签。接口草案只用于检查器输入，`reviewClaim(doc, heading, claimKind, ownerSymbol, conditions, expected, scope) -> matched / drift / review`。从已有目录和策略产生比对值，不将报告的行号或名称表复制成运行时事实源。

**Phase 3（长尾清债）。** PR45-F 把历史测试和现行复核命令分开，边界示例至少覆盖等值与刚越界。PR40-B 的协议测试与文字同时核对。守卫设计交报告 44、49 与施工图 C 的检查器维护者合并，本篇不分配第二个 `ci/script/check_documentation.py` 写工单。

## 6. 兼容性、风险与红线核对表

| 核对项 | 不可误改的文件、符号或边界 | 风险控制与回滚 |
| --- | --- | --- |
| 唯一状态所有权 | `KiyoriArtifactStoragePolicy`、`FileManagerPreferences`、`ChatEntity`、`ConversationWorkspaceRepository`、`SubagentRepository`、`KiyoriSettingsNavigationState` | 只解释同步与投影，不增加事实源。若保存实测与文字不同，退回相关说明为待验，不回写用户偏好。 |
| 产品和进程 | `0.1.0/1`、应用 ID `com.kiyori`，原生 Kotlin、Compose 和现有 Rust/JNI。`:reader` 不反向依赖 `:app`，`:nightmare` 的原版 `MainActivity`、`HarnessViewModel`、执行器、命名空间，`:webtoapp:shell` 独立模板，`libraries/terminal` 子模块 | 不动 Manifest、打包、路由或进程。只回退相应工单的文字，不为对齐旧文恢复旧入口、旧执行器或跨平台分支。 |
| 兼容与协议 | `com.ai.assistance.operit`、`com.ai.assistance.operit.terminal`、`apps/android/src/compatibility/` 下 Java/AIDL、JNI 签名、native 协议、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`、`.operit/config.json`、历史路由和工具稳定 ID | 只校正源集引用与用户可见名。协议有分歧暂停相应文字合入，保留契约、原夹具与历史重放材料。 |
| 持久格式 | 数据库版本、Room 迁移、ObjectBox 版本与 UID 备份，`ai_drawer_shortcuts_v1`、`view_mode_v1`、双工作区键、聊天和日志存储 | 不清空、重建、补键、降级或迁移。用隔离样本验收，若失败撤销文案且保留现场。 |
| 资源、离线与第三方 | `apps/android/libs/office-runtime-arm64`、Ubuntu、FFmpeg、ONNX、Mihomo、`local.properties`、`work/`、许可原文与 source lock | 不删除或转在线下载，不把新克隆缺本地资产记为漂移。试验只用模拟服务和无敏感信息样本。 |
| 文档历史 | 根 `README.md`、`README.en.md`、`docs/TODO/history/`、许可、历史截图、旧实测、原 `verification_pending` 与协议夹具 | 均不在本轮写集内。根说明如另有需求须先履行五项说明与双语核对。按独占工单反向恢复文本差异，并复核段落锚点，禁止覆盖历史。 |

## 7. 防退化制度与自动化守卫设计

下列为待建设的语义规则，不重复 C 的格式、目录或增量 Markdown 检查。先用当前勘误作失败样例，完成纠偏后只阻断新增且证据确定的漂移。每条输出文档行、判定条件、预期行为和 owner 符号。资源动态拼接、插件可选项和未识别的自然语言交人工核阅，不能从查无同名类直接报错。

| 守卫 | 检测逻辑与样例 | 防误报 |
| --- | --- | --- |
| 导航与语言 | JVM 从 `kiyoriSettingsHomeSections`、`AgentSettingsCatalog` 对应条目与 `buildToolboxCatalog` 输出具备显示条件的路径，检查指南里的逐级路径及目的地。D61 的“更多功能 → 权限管理”应失败，首页“权限”应通过。 | 资源按语言解析，保留旧详情标题、搜索关键词、兼容路由和历史样本，不把搜索直达要求成完整栈。 |
| 扩展表面与端点 | 比较 manifest 的默认开关、变量名、工具声明、注册的可见 surface。若仅注册工具却写独立查询页，或允许配置地址却承诺固定发官方，输出对应段落。 | 结果卡、桥、测试夹具和标题别名不算页面。只比字段和假值，不采集账号或密钥。 |
| 权限与副作用 | JVM 参数化对照父计划布尔值、权限档、父上限、工具开关及工作区。日志遍历 `LogConsoleSource` 对照可实时和清理范围。工作区双向保存加入第二次写失败样例。 | 新装默认与明确选择分开，不能凭假仓储测试推断跨进程原子性。 |
| 边界和公式 | 对 47,999、48,000、48,001 码元及非 BMP 输入，559/560、719/720、839/840 宽与 439/440 高、IME、活动工具组合做表驱动断言。检索检查标题奖励、下限、归一和空分母。 | 从既有纯函数或测试样本读实际结果，文档表给出期望。禁止将实现复制到检查器自证。 |
| 包与命令 | 提取完整限定名和 `--tests` 过滤器，按源码 package 声明及测试类建立候选集。版本声明追踪 Gradle alias 到 TOML。变更触及既有锚点但未同步文档时输出复核单。 | 区分文件级函数、typealias、包迁移、命名空间和历史日期块。仅在现行块且可证明无候选时阻断。 |

## 8. 后续实测与 `verification_pending` 清单

下列 12 项均未执行，命令仅供配置齐备的开发环境在产品根使用。JVM 过滤器是现有入口，缺失场景按第 7 节另补，再记录命中数量、变体、设备、关键状态和失败证据。真机步骤在隔离测试资料上操作，启动命令只打开应用，不能代替手动验收。

| ID | 状态 | 推荐命令 | 验收条件 |
| --- | --- | --- | --- |
| V45-01 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*KiyoriArtifactStoragePolicyTest'` | 从两个设置页和可达侧栏分别保存两个环境，刷新、重启后比对偏好与既有会话。模拟第二次失败和中断，记录补偿范围。 |
| V45-02 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*AgentProjectTest' --tests '*ToolboxPreferencesTest'` | 新装、显式空快捷、旧快捷、0/1/24/25 条路径样本，核实无补回、有效目录边界与项目入口。 |
| V45-03 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*NativePlanModeAndChangesTest' --tests '*SubagentCoreTest'` | 比较保存与请求执行、父计划开关、只读继承、全局禁用和必需能力被拒绝。真机复核五页签及编队审批。 |
| V45-04 | verification_pending | `adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1` | 中文与英文、窄屏大字、三种设置来源逐条对 19 行、搜索、五组权限、引导、协议返回。旧截图只标观察版本。 |
| V45-05 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*KiyoriEntitlementCatalogTest'` | 核对当前开关与无票据状态，SDK 31 前后检查启动门槛，区分停用本地强制与服务端校验。 |
| V45-06 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*DeepSeekWebSearch*Test' --tests '*OpenAIHostedWebSearch*Test'` | 用假 Key、模拟传输验证两包默认关闭、启用后的工具与页面投影、探测可达性、空值和非 HTTPS、解析错误、结果卡。不得用真实付费请求代测。 |
| V45-07 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*LogConsoleRecordsTest'` | 五个来源均用隔离假日志。核对仅前三项实时、取消不清理、确认只影响目标、活跃图片任务跳过、导出仍需核对。 |
| V45-08 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*ToolboxCatalogTest' --tests '*KiyoriIconColorsTest' --tests '*ImageEditorLayoutTest'` | 核对三态轮转、旧 ID 与可见项、主题与图形角色。真机测搜索栏、文件管理溢出菜单和四种图像布局，保留缩放证据。 |
| V45-09 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests '*MemoryRetrievalScorerTest'` 与 `cargo test -p kiyori_core usage` | 对照同一候选集的逐项贡献。复用 PR40-B 对未知字段、非空计数、4 MiB 流边界与 JNI 入参的验证，另核 JNI 真实调用。 |
| V45-10 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.player.Music*Test' --no-daemon --console=plain` | 记录非零音乐类命中与结果。另用 `.\gradlew.bat :app:dependencyInsight --dependency androidx.webkit:webkit --configuration debugRuntimeClasspath` 查实际解析版本及系统能力差异。 |
| V45-11 | verification_pending | `adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1` | 真机用模拟定位及服务检查天气、城市管理和相机来源。独立校验音乐既有安装激活、媒体任务并发、阅读进程返回、打包桥两方向阈值与独立壳隔离。 |
| V45-12 | verification_pending | `.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --base dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac` | 修文后执行既有检查，再按第 7 节做语义复核。核对 40 个文件的工单归属、链接与历史原文，根 README 双份零差异。脚本通过不能替代前 11 项。 |

完成标准是正文、现有实现和可复查证据一致。任一动态结果冲突均保留待验记录，先回到对应条件和所有者重新裁决。

### 可核验源码摘录

#### F45-01 · KiyoriFileManagerSettingsPage 的 policy.setRoots

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:270-275`

```kotlin
                            val normalized = policy.normalizeRoots(nextAndroid, nextLinux)
                            policy.setRoots(context, normalized.android, normalized.linux)
                            try {
                                preferences.update { it.copy(
                                    defaultWorkspacePath = if (current == FileSettingsPanel.ANDROID_WORKSPACE) path else it.defaultWorkspacePath,
                                    linuxWorkspacePath = if (current == FileSettingsPanel.LINUX_WORKSPACE) path.ifBlank { "/workspace" } else it.linuxWorkspacePath,
```

对照 `docs/doc-src/contracts/artifact_storage.md:14`，保存工作区会先写产物根，再改文件偏好。277–280 行的补偿逻辑不能证明跨存储原子性，对话绑定仍须单独判定。

#### F45-02 · defaultAiDrawerShortcuts

`apps/android/src/main/java/com/kiyori/data/preferences/ToolboxPreferences.kt:25-26`

```kotlin
internal val defaultToolboxFavorites = listOf("kiyori.document_workbench", "kiyori.music")
internal val defaultAiDrawerShortcuts = listOf("toolbox.memory_library")
```

对照 `docs/doc-src/contracts/product_shell.md:113-119`，抽屉缺省快捷仅记忆库，上一行是工具箱常用项。同文件 97–99 行仅对缺值取默认，空数组不能补项目。

#### F45-03 · SubagentToolPolicy 的 parentPlanModeEnabled

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:201-205`

```kotlin
        @Suppress("UNUSED_EXPRESSION")
        parentPlanModeEnabled
        if (parentSessionProfile != null) {
            val next = effective.intersect(parentSessionProfile)
            if (next != effective || requested.rank > parentSessionProfile.rank) {
```

对照 `docs/user-guide/getting_started.md:228-230`，父计划模式仅作兼容表达式，真正求交的是父会话档。192–198、210–224 行仍收紧旧只读、总开关和工具集合，不能据此承诺写入。

#### F45-04 · kiyoriSettingsHomeSections

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:597-600`

```kotlin
            items(
                items = kiyoriSettingsHomeSections,
                key = { section -> "settings_home_section_${section.id}" },
                contentType = { "settings_group_card" },
```

对照 `docs/doc-src/contracts/product_shell.md:142-143`，用 198–365 行现行五组 19 行复核首页，不能拿 377–404 行兼容表计数。1100 行指定高度下限，文案不应承诺固定行高。

#### F45-05 · KiyoriEntitlementCatalog 的 enforcedLocally

`apps/android/src/main/java/com/kiyori/capability/entitlement/KiyoriEntitlementContract.kt:47-52`

```kotlin
                key = KiyoriModuleId.TOOLBOX_MODEL,
                defaultDisplayName = "图片生成与模型工具",
                defaultSummary = "本地图片与视频创作工作台、工作流节点推理与模型工具权限",
                category = KiyoriEntitlementCategory.MODEL_TOOLS,
                // 当前不对未绑定激活码的账户限制任何模块与功能，保留契约供后续版本启用。
                enforcedLocally = false,
```

对照 `docs/user-guide/kiyori_account.md:21`，当前内置模型工具关闭本地强制，`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriEntitlementProvider.kt:31-38` 按该开关短路。设备管理与平台要求独立保留。

#### F45-06 · openai_web_search 的 registerToolPkg

`extensions/openai_web_search/src/main.ts:1-4`

```typescript
export function registerToolPkg(): boolean {
  console.log("[openai_web_search] plugin registered (AI tool only; no toolbox page)");
  return true;
}
```

对照 `docs/user-guide/toolbox.md:270-279`，此入口只声明 AI 工具注册，调用函数见 `extensions/openai_web_search/src/packages/openai_web_search.ts:96-115`。不能从结果卡推导独立查询表单或发前弹窗。

#### F45-06 · deepseek_web_search 的 registerToolPkg

`extensions/deepseek_web_search/src/main.ts:1-4`

```typescript
export function registerToolPkg(): boolean {
  console.log("[deepseek_web_search] plugin registered (AI tool only; no toolbox page)");
  return true;
}
```

对照 `docs/user-guide/toolbox.md:281-285,289-295`，同样应按启用包、调用工具、查看结果核对。实际入口为 `extensions/deepseek_web_search/src/packages/deepseek_web_search.ts:83-101`，配置和费用提醒仍需保留。

#### F45-07 · LogcatViewModel.clearLogs

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatViewModel.kt:218-221`

```kotlin
                    LogConsoleSource.EXTENSIONS -> {
                        AppLogger.clearExtensionLogs()
                        _preview.value = emptyList()
                        _saveResult.value = context.getString(R.string.logcat_cleared)
```

对照 `docs/user-guide/extensions.md:27`，208、212 行按已选来源分派，选扩展会清扩展日志。验收应确认非目标来源保持原样，不把清当前来源写成清所有来源。

#### F45-08 · DeepSeekWebSearchPolicy.normalizeEndpoint

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchPolicy.kt:67-71`

```kotlin
        for (suffix in versionedApiSuffixes) {
            if (lowerPath.endsWith(suffix)) {
                val prefix = withoutTrailingSlash.dropLast(suffix.length)
                return "$prefix/v1/tools/search"
            }
```

对照 `docs/doc-src/architecture/deepseek_web_search.md:31,35-38`，26–55 行空值走官方，否则校验地址，命中此分支时保留前缀并规范路径。接受兼容站点不代表它与官方共享费用或信任边界。

#### F45-09 · ToolboxViewMode 轮换

`apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt:525-529`

```kotlin
                                val targetMode = when (display.viewMode) {
                                    ToolboxViewMode.LIST -> ToolboxViewMode.CAPSULES
                                    ToolboxViewMode.CAPSULES -> ToolboxViewMode.GRID
                                    ToolboxViewMode.GRID -> ToolboxViewMode.LIST
                                }
```

对照 `docs/user-guide/toolbox.md:4-5`，按钮依次轮换列表、胶囊、网格。显示模式不能决定用户已保存的工具顺序。

#### F45-10 · KiyoriTopBarGeometry.action

`apps/android/src/main/java/com/kiyori/design/theme/KiyoriChromeGeometry.kt:41-44`

```kotlin
object KiyoriTopBarGeometry {
    const val action = 48
    const val icon = 22
    const val endPadding = 8
```

对照 `docs/doc-src/architecture/kiyori_iconography.md:27-28`，普通动作槽应按 48dp，图形仍为 22dp。29–37 行搜索栏有自己的槽位和图形尺寸。

#### F45-11 · AppRouteCatalog 路由聚合

`apps/android/src/main/java/com/kiyori/integration/ai/navigation/AppRouteCatalog.kt:90-95`

```kotlin
        return AppNavigationModel(
            routes = ScreenRouteRegistry.hostRouteSpecs(context) + toolPkgRoutes,
            navigationEntries =
                (
                    ScreenRouteRegistry.mainSidebarEntries(context) +
                        ScreenRouteRegistry.toolboxEntries(context) +
```

对照 `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:61-62`，本文件第 1 行为 `com.kiyori.integration.ai.navigation`，消费 `apps/android/src/main/java/com/kiyori/app/ai/screens/ScreenRouteRegistry.kt:1` 所在包的路由。文档定位随源集修正，稳定命名空间保留。

#### F45-12 · MemoryRepository 的 weightedScore

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2062-2066`

```kotlin
                val bm25Normalized = (candidate.bm25Score / maxBm25).coerceIn(0.15, 1.5)
                val exactBonus = if (candidate.exactTitleMatch) 1.25 else 1.0
                val weightedScore = baseScore * memory.importance.coerceAtLeast(0.1f) *
                    effectiveKeywordWeight * coverageMultiplier * (0.65 + 0.35 * bm25Normalized) * exactBonus
                scores[memory.id] = scores.getOrDefault(memory.id, 0.0) + weightedScore
```

对照 `docs/doc-src/architecture/memory_candidate_scoring_formula.md:24-25`，关键词分路要计入重要性下限、归一 BM25 和标题奖励。1.25 是同条件单分量倍率，不能套到总分。

#### F45-13 · merge_fields 的字段投影

`crates/kiyori_core/src/assistant/usage.rs:88-93`

```rust
fn merge_fields(previous: &Value, update: &Value) -> Value {
    let mut merged = serde_json::Map::new();
    for &key in COUNTS {
        if let Some(value) = latest(previous, update, key) {
            merged.insert(key.into(), value.clone());
        }
```

对照 `docs/doc-src/contracts/android_rust_runtime_boundary.md:49-50`，由空映射重建，95–117 行另投影明细，549–551 行断言未知顶层字段被剔除。与 F40-06 同属 G315，由 PR40-B 统一订正说明，保持协议和显式零。

#### F45-13 · MAX_EVENT_BYTES 流端检查

`crates/kiyori_core/src/assistant/responses.rs:140-144`

```rust
            let merged = merge_response_usage(self.usage.as_deref().unwrap_or(&Value::Null), usage);
            if serialized_json_len(&merged)? > MAX_EVENT_BYTES {
                return Err(ResponseProtocolError::Limit);
            }
            self.usage = Some(Arc::new(merged));
```

对照 `docs/doc-src/contracts/android_rust_runtime_boundary.md:49-50`，同文件第 12 行定义的 4 MiB 约束在流端替换状态之前检查，不能推广到所有 usage 合并。此项仍归 G315。

#### F45-13 · observeUsage 的 previous 与 update

`crates/kiyori_runtime_jni/src/lib.rs:33-37`

```rust
        let previous = read_string(env, &previous, 16 * 1024 * 1024)?;
        let update = read_string(env, &update, 16 * 1024 * 1024)?;
        if previous.len() > 16 * 1024 * 1024 || update.len() > 16 * 1024 * 1024 {
            return Err("RESPONSES_REQUEST_LIMIT".into());
        }
```

对照 `docs/doc-src/contracts/android_rust_runtime_boundary.md:49-50`，JNI 逐个限制两个入参为 16 MiB，不从这里推断合并输出上限。归 G315，仅核对现有协议。

#### F45-14 · MusicDetailPolicyTest 的 Kotlin 包

`apps/android/src/test/java/com/kiyori/runtime/player/MusicDetailPolicyTest.kt:1-8`

```kotlin
package com.kiyori.runtime.player

import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class MusicDetailPolicyTest {
    @Test fun `desktop lyric settings preserve legacy switches and validate imported style`() {
```

对照 `docs/doc-src/architecture/music_player.md:86`，结合本文件 7–8 行，现行类限定名应以 `com.kiyori.runtime.player` 起始。按实际非零命中验收，历史命令留存。

#### F45-15 · webkit 版本目录

`gradle/libs.versions.toml:36-36`

```toml
webkit = "1.18.0"
```

对照 `docs/doc-src/architecture/browser_plugin_platform.md:991`，本文件 175 行别名与 `apps/android/build.gradle.kts:1565` 声明消费此版本。设备 WebView 能力另验，不改写带日期的旧记录。

#### F45-16 · KiyoriAppShell 的 WeatherAppScreen

`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1300-1304`

```kotlin
        if (state.weatherVisible && !documentWorkspace.visible) {
            WeatherAppScreen(
                onBack = { latestOnStateChange(latestState.closeWeather()) },
                initialOpenCityManager = state.weatherOpenCityManager,
            )
```

对照 `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:112,227`，`apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:382-386` 用点击和长按区分天气页和城市管理，壳层消费布尔值。网页搜索开窗另计。

#### F45-16 · launchPhotoWorkbench

`apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:612-615`

```kotlin
                    KiyoriHomeToolButton(
                        icon = Icons.Outlined.PhotoCamera,
                        contentDescription = stringResource(R.string.attachment_camera),
                        onClick = { launchPhotoWorkbench(context) },
```

对照 `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:117,212`，相机按钮直接打开拍照工作台。附件、语音的导航不能由该动作类推。

#### F45-17 · WebToAppAgentClient.execute

`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:102-104`

```kotlin
            if (requestJson.length > INLINE_PAYLOAD_LIMIT_CHARS) {
                val staged = withContext(Dispatchers.IO) {
                    val dir = effectiveHandoffRoot
```

对照 `docs/doc-src/contracts/webtoapp_packaging.md:50`，81 行常量为 48,000，按 Kotlin 字符串 UTF-16 码元计，恰等阈值仍内联。427–429 行成功回复独立判断，不能换算为 Binder 字节限额。

#### F45-18 · resolveEditorLayoutBudget 的 MEDIUM_SPLIT

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorNavigationAndLayoutRules.kt:79-83`

```kotlin
    if (safeW >= 720f && safeH >= 440f && !imeVisible) {
        val inspectorW = if (hasActiveTool) (safeW * 0.36f).coerceIn(250f, 300f) else 0f
        val bottomBarH = 60f
        return EditorLayoutBudget(
            mode = EditorLayoutMode.MEDIUM_SPLIT,
```

对照 `docs/doc-src/contracts/image_processing.md:26-29`，先排除 47、62–65 行已命中的三栏与低高度分支。720×440dp 且无输入法可进两栏，输入法可见时不满足本分支。
