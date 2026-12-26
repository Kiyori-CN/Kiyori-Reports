---
id: "17"
wave: 4
title: "主线程 I/O、runBlocking、锁竞争与 ANR 风险全仓审计（增量深挖）"
category: "协程、ANR、内存、状态恢复与后台功耗"
scope: ["apps", "libraries", "extensions", "tools", "ci", "buildSrc", "docs/doc-src"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-e-perf-apk-security", "20261226-wave0-perf-startup-apk"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 4
verification_pending_items: 10
---

# 17 主线程 I/O、runBlocking、锁竞争与 ANR 风险全仓审计（增量深挖）

**先处理打印和 WebView 导航。** 打印逐页等待 Office 的串行执行，导航可同步等待单线程队列 5 秒。两条路径都让界面响应依赖另一个执行者。其次处理聊天附件预览，以及阅读进程的数据库、文档导入和重启。尚无设备堆栈或阻塞时长，不能据此认定发生过 ANR 或必现死锁。

[扫描](#1-审计目标范围前置基线与扫描方法) · [分桶](#2-现状量化画像与热点分布) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [守卫](#7-防退化制度与自动化守卫设计) · [验收](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

在 F 盘双仓上述基线上只读检索。两库 AGENTS、产品 CONTEXT 与报告库入口已核对。限原生 Android 既有行为，排查谁阻塞、等谁、何时释放。未构建、未测时、未运行仓库脚本。未取子模块、未展开 AAR、生成源码或 native 内部等待。除注明报告库的证据，其余路径相对产品仓。

- 报告库 `10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:35,50,64,70` 指向 `work/20261226-blueprint-e-perf-apk/blueprint.md:11–15`。旧基线为 68fc7760。B01 已覆盖 AI 前台服务偏好与提升，B02 覆盖切换语言，B03 覆盖模型提示词 JSON 导入，B04 覆盖阅读书源与扫码，B05 覆盖 Nightmare 语言提交。保留旧单，不把同一处重新计分。本文增量是跨线程队列、打印、其他阅读回调、组件配置、锁内冷读和显示投影等。
- 报告库 `10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:50–84,283–314` 和 `work/20261226-blueprint-a-subprocesses/blueprint.md:43–100,111,173–185,345–391,522,527,691` 已覆盖 RA1 阅读首读、构造期与外部准入、WA1 工坊语言仲裁。现基线 `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:51–74` 的 init 和 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/HostLanguage.kt:29–34` 的 applyBlocking 仅归原单，保留清点，不计分、不开写集、不另列首读验收。RA1 已指出迁移不能从 pendingCount 推断成功，F17-06 只处理清理后重启这一独立消费者。A 的 NA2、WA3、XA1 分别管生成语言、Node 停止和主题包读取，均不在本篇重新整改。
- 报告库 `work/full-audit-2026-12-26/reports/03_multiprocess_cold_start_and_init.md:66,81,132–139,143` 已查进程分流、宿主语言、Provider 安装和服务初始化。`work/full-audit-2026-12-26/reports/05_multiprocess_ipc_storage_and_leases.md:106–116` 已查恢复互斥、连接租约、IPC 负载、镜像与重连。本篇追踪已启动后的具体操作，不重开宿主语言镜像、FFmpeg、播放器或 IPC 交付问题。
- 从仓根用 `rg --files -g '*.{kt,java}'` 和 `rg -n -w runBlocking -g '*.{kt,java}'` 取默认可见文件并按路径排序。全样本 8,504 文件，447 文件 2,301 行。剥离 buildSrc 与 src/test*、src/androidTest* 后少 2,464 文件、342 命中文件、1,925 行。保留 6,040 文件，涵盖兼容层、reader comic、工坊变体、独立壳、辅助 APK 和工具快照。表内 T 包括 src 之外的工具测试样本和模板，目录计数不代表变体实际装入。另用 `rg -w runBlocking -g '!*.kt' -g '!*.java'` 核对生成器与文档。
- 按生命周期、Compose/Activity 结果、Android 打印/WebView 回调、Binder、工作队列、Looper 分支反向追踪。高优先级以主线程可达、等待外部输入或工作量随数据增长为据。条件有限、有确认上限或仅可能与预热竞争者降级。没有跨进程真实阻塞栈，P0 为零。P1 清零指下列主线程等待移除并通过对应验证，不要求清空所有同步接口。

## 2. 现状量化画像与热点分布

### 2.1 按目录计数

每格为命中文件数/命中行数，横向可重叠。RB 为剔除非调用后的协程调用。其余均用同一范围 `rg -c` 独立检索原始行，保留注释、同名方法及声明，不将其解释为真实操作次数。

| 范围 | 文件 | RB | P 偏好 | C 提交 | F 文件流 | D SQL | J JSON 等 | S 监视器 | M 锁 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android/src/main | 2454 | 46/135 | 36/84 | 17/29 | 250/806 | 7/278 | 382/2551 | 263/1315 | 126/648 |
| apps/android/src/compatibility | 215 | 11/51 | 4/11 | 2/2 | 29/70 | 2/171 | 47/366 | 29/97 | 9/63 |
| libraries/reader/app | 1983 | 20/41 | 15/55 | 5/5 | 135/454 | 4/158 | 152/376 | 66/369 | 36/122 |
| libraries/reader/modules | 113 | 1/1 | 0 | 0 | 14/64 | 0 | 0 | 7/28 | 0 |
| libraries/webtoapp 不含 upstream/shell | 892 | 8/14 | 32/64 | 2/2 | 193/688 | 3/52 | 128/461 | 83/227 | 21/61 |
| libraries/webtoapp/upstream/shell | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| libraries/nightmare | 251 | 3/4 | 17/63 | 4/7 | 69/250 | 0 | 37/253 | 40/142 | 5/16 |
| apps 其余运行时 | 18 | 1/2 | 0 | 0 | 4/9 | 0 | 3/6 | 7/44 | 0 |
| libraries 其余 | 53 | 0 | 0 | 0 | 2/3 | 0 | 10/55 | 11/30 | 3/10 |
| extensions | 12 | 0 | 0 | 0 | 2/2 | 0 | 6/42 | 0 | 0 |
| T，tools 与 ci | 44 | 0 | 1/3 | 0 | 2/6 | 1/4 | 3/19 | 9/52 | 0 |
| 合计 | 6040 | 90/248 | 105/280 | 30/45 | 700/2352 | 17/663 | 768/4129 | 515/2304 | 200/920 |

同序复核表达式如下。C 含 FragmentTransaction，J 含 Base64，D 漏掉 Room 注解与 DAO 间接读，M 包含 ReentrantLock。不能仅以 `apply()` 判断已落盘，也不能将挂起的 Mutex 排队等同阻塞 Looper。

```regex
\b(getSharedPreferences|getDefaultSharedPreferences|SharedPreferences)\b
\.commit\s*\(
\b(readText|writeText|readBytes|writeBytes|readLines|inputStream|outputStream|openInputStream|openOutputStream|FileInputStream|FileOutputStream|readFully)\s*\(
\b(rawQuery|execSQL|openOrCreateDatabase|openDatabase|allowMainThreadQueries)\s*\(
\b(toJson|fromJson|encodeToString|decodeFromString|JSONObject|JSONArray|parseToJsonElement)\s*[(<]
\bsynchronized\s*\(|@Synchronized\b|\bsynchronized\s+[a-zA-Z]
\b(Mutex|withLock)\s*[(\{]
```

### 2.2 全量协程调用清单

105 文件 376 行中扣 92 行 import、24 行返回标签、8 行注释、1 行自定义声明和 3 行自定义调用，余 248 处，均为 Kotlin。无别名导入。另有 `tools/webtoapp/integration.py:201–213` 为 ApkExportPreflight 注入 `repository.allWebApps.first()` 的一处模板，本体第 89 行单计，注入项交生成源码验证。下表每行列一个文件内同桶的全部行号，共 90 个不同文件，分桶互斥，复核符号为 `runBlocking`。

- **旧 11** 为 B01 所在服务七点、B02 的 LocaleUtils、03/05 的宿主语言镜像和 A 的 RA1、WA1 各一处。按归属分派，不代表旧稿已逐点验证。
- **主 9** 为优先提取的主回调或其条件链，并非所有可达点，详见 F17-01、03、07 及下列反证。**内 2** 是主线程 Main.immediate 的非挂起块，排查块中工作，不能直接判自锁。
- **守 12** 见显式线程检查、工作队列或主线程分支绕开。**桥 34** 指 Provider、Binder、TTS 合成入口，含其内部帮助函数。进程间通常走 Binder 池或框架工作线程，本地直接调用继承调用者，主线程远端同步等待另查客户端。
- **网 43** 属 HTTP、拦截器、WebView 资源请求链。**工 51** 属脚本、工具、分析规则同步适配。**偏 39** 属偏好或配置桥（含 F17-06 重启屏障）。**混 47** 属其余含混合入口的任务、引擎、文件和回调。后三类按用途分派，逐点调用方线程、反射使用及是否实际触发尚待确认，不能建立整类豁免。

| 桶 | 处 | 仓内位置与行号 |
| --- | ---: | --- |
| 旧 | 7 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:338,352,355,488,541,546,1108` |
| 旧 | 1 | `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:371` |
| 旧 | 1 | `apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt:157` |
| 混 | 2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:3819,3822` |
| 混 | 1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/tasker/WorkflowTaskerActivity.kt:85` |
| 混 | 3 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:153,181,222` |
| 混 | 2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/util/WaifuMessageProcessor.kt:952,1088` |
| 混 | 1 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditPromptHookBridge.kt:37` |
| 混 | 1 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:538` |
| 混 | 1 | `apps/android/src/main/java/com/kiyori/integration/externalchat/ExternalChatRequestExecutor.kt:166` |
| 混 | 2 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:1431,1480` |
| 混 | 8 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:295,357,1398,1415,1513,1529,1538,2641` |
| 混 | 2 | `apps/android/src/main/java/com/kiyori/platform/util/DocumentConversionUtil.kt:98,105` |
| 混 | 2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/LlamaProvider.kt:286,290` |
| 混 | 2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:718,724` |
| 混 | 1 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordedSpeechProvider.kt:119` |
| 混 | 1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:2101` |
| 混 | 3 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:254,320,324` |
| 混 | 1 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/CanvasHost.kt:79` |
| 混 | 1 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/api/ApiCore.kt:197` |
| 混 | 1 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:83` |
| 混 | 1 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:656` |
| 混 | 1 | `libraries/reader/app/src/main/java/io/legado/app/model/remote/RemoteBookWebDav.kt:30` |
| 混 | 1 | `libraries/reader/app/src/main/java/io/legado/app/model/SharedJsScope.kt:54` |
| 混 | 1 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1505` |
| 混 | 5 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt:2902,2995,4982,5069,5426` |
| 混 | 1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkExportPreflight.kt:89` |
| 混 | 1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/network/CnMirrorProbe.kt:85` |
| 混 | 1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:130` |
| 守 | 4 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:174,179,184,191` |
| 守 | 1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:766` |
| 守 | 1 | `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt:288` |
| 守 | 1 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/CanvasHost.kt:54` |
| 守 | 3 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/HostRuntimePrefs.kt:97,129,153` |
| 守 | 1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeService.kt:63` |
| 守 | 1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/theme/ThemeManager.kt:39` |
| 工 | 2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/mcp/MCPPackage.kt:48,62` |
| 工 | 1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolPackage.kt:645` |
| 工 | 1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt:1136` |
| 工 | 2 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt:426,562` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/browser/extension/BrowserDevelopmentTools.kt:46` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpHostTools.kt:139` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:271` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:214` |
| 工 | 5 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:181,287,318,321,363` |
| 工 | 2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:90,98` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt:465` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:308` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/tools/ArtifactStorageAccess.kt:37` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:111` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardShellToolExecutor.kt:29` |
| 工 | 6 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardTerminalCommandExecutor.kt:50,119,355,473,558,605` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt:149` |
| 工 | 2 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolManager.kt:60,153` |
| 工 | 2 | `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:253,549` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/tools/ProxyToolExecutor.kt:70` |
| 工 | 1 | `apps/android/src/main/java/com/kiyori/runtime/tools/SuspendToolExecutor.kt:23` |
| 工 | 2 | `libraries/reader/app/src/main/java/io/legado/app/data/entities/BaseSource.kt:303,317` |
| 工 | 5 | `libraries/reader/app/src/main/java/io/legado/app/help/JsExtensions.kt:139,162,234,273,319` |
| 工 | 3 | `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:175,921,947` |
| 工 | 4 | `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeUrl.kt:562,654,683,699` |
| 工 | 1 | `libraries/reader/app/src/main/java/io/legado/app/utils/RegexExtensions.kt:51` |
| 工 | 1 | `libraries/reader/modules/rhino/src/main/java/com/script/rhino/RhinoExtensions.kt:62` |
| 偏 | 2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:60,75` |
| 偏 | 4 | `apps/android/src/main/java/com/kiyori/data/preferences/AndroidPermissionPreferences.kt:105,116,127,142` |
| 偏 | 14 | `apps/android/src/main/java/com/kiyori/data/preferences/DisplayPreferencesManager.kt:365,371,377,383,389,395,401,407,413,419,425,431,437,443` |
| 偏 | 6 | `apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt:147,151,155,159,163,181` |
| 偏 | 2 | `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:392,398` |
| 偏 | 1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestThinkingQualityOverride.kt:33` |
| 偏 | 4 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechServiceFactory.kt:38,45,56,195` |
| 偏 | 1 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt:125` |
| 偏 | 1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/CoverAlbumRepository.kt:55` |
| 偏 | 3 | `libraries/reader/app/src/main/java/io/legado/app/help/config/LocalConfig.kt:51,55,61` |
| 偏 | 1 | `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:262` |
| 桥 | 25 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:140,150,206,263,265,347,364,436,459,474,476,486,513,514,533,542,547,613,641,676,933,936,1044,1051,1061` |
| 桥 | 1 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriEntitlementProvider.kt:34` |
| 桥 | 3 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:69,95,118` |
| 桥 | 2 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:74,138` |
| 桥 | 2 | `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:155,262` |
| 桥 | 1 | `libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt:86` |
| 主 | 1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:190` |
| 主 | 1 | `apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:120` |
| 主 | 2 | `libraries/reader/app/src/main/java/io/legado/app/base/BaseService.kt:54,60` |
| 旧 | 1 | `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:54` |
| 主 | 3 | `libraries/reader/app/src/main/java/io/legado/app/help/config/LocalConfig.kt:38,43,66` |
| 主 | 2 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:143,185` |
| 旧 | 1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/HostLanguage.kt:31` |
| 网 | 1 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:347` |
| 网 | 34 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:339,363,383,427,444,463,538,566,571,581,596,610,635,662,703,734,764,785,793,807,823,839,846,865,890,966,974,985,1003,1058,1081,1091,1098,1249` |
| 网 | 5 | `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt:144,173,221,234,259` |
| 网 | 1 | `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetCoroutineInterceptor.kt:52` |
| 网 | 1 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadWebController.kt:182` |
| 网 | 1 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/BottomWebViewDialog.kt:847` |
| 内 | 1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:2333` |
| 内 | 1 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:676` |

### 2.3 热点与反证

- RB 首位为 `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:160,175,337–339`，34 处，handleApi 接 NanoHTTPD 会话。次位 `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:343–354,376–383,765–769` 有 26 处。onClose 的 Handler 在主线程，但写回 766 实由 writeBackExecutor 执行。反过来只读关闭的临时文件删除在 357–360 仍经主 Handler。第三位 `apps/android/src/main/java/com/kiyori/data/preferences/DisplayPreferencesManager.kt:364–389` 等共 14 处，含 getScreenshotFormat。同步门面不能证明某一页面会调用。
- P、F 居首分别为 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Prefs.kt:14,50`（24，含注释）、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:513`（45，含 writeBytes）。C 为 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageWorkspaceStore.kt:10–11,33–35`（6，savePreset 等）；J 为 `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:237`（127，JSONObject）。S 为 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:472,498,560`（63，含 schedulerLock）。D 与 M 同为 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:31,48,100,428`（248、78），这里是 ReentrantLock。不能以锁语法或目录名替代线程证据。
- `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:173–191,532–533` 先 requireBackgroundThread。`apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt:57,262,288,304–315` 的 10 秒等待沿 operate 进入 IO。工坊 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeService.kt:53–65` 先 workerHandler.post，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/HostRuntimePrefs.kt:91–103,123–137,147–158` 和 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/theme/ThemeManager.kt:29–40` 在主线程走缓存或 flow.value。Nightmare `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/CanvasHost.kt:53–54,74–79` 的 onMain 有主线程直行，run 的 join 单独追踪。
- `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:85,155,262` 是 Stub 请求，`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:71–74,126–138` 为语音回调，均不能按 Service.onCreate 判定。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:2330–2340` 主分支内联，异线程才投递。与 F17-02 的导航 Future 分开。
- 阅读 `libraries/reader/app/src/main/java/io/legado/app/base/BaseService.kt:48–65,117–124` 在前台通知后读写 PERMISSION_CHECKED，`libraries/reader/app/src/main/java/io/legado/app/feature/onboarding/OnboardingScreen.kt:272` → `libraries/reader/app/src/main/java/io/legado/app/feature/onboarding/OnboardingViewModel.kt:44,75–76,128` → `libraries/reader/app/src/main/java/io/legado/app/help/config/LocalConfig.kt:38–46,66–69` 也可达主线程。关键反证在 `libraries/reader/app/src/main/java/io/legado/app/data/repository/SettingsRepository.kt:107–121` 和 `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:83,93–99,165–174`，读的是已就绪 StateFlow，写走 overlay 和 launchWrite。不能报成每次按键同步落盘。保留现有权限 owner 和立即可见语义。

## 3. 制度性与根因诊断

1. **契约只约束实现线程，缺调用者等待约束。** JNI 在专属线程、DAO 为 suspend、任务排入单线程 executor 都可能让调用方同步停住。打印可延后回调，导航必须当场返回 Boolean，整改方式完全不同。看等待方向比看 IO 关键字更有用。
2. **“初始化可用”“写入排队”“持久确认”缺少分离。** 阅读冷启需要已迁移配置，服务只需有效快照，重启却需要写入完成。三个时点共用同步外观，易把排队清空当成功。`docs/doc-src/contracts/legado_md3_reading.md:16–19` 限定阅读进程独立，不能借宿主偏好来绕开。
3. **按 owner 保序有必要，线程隔离应在调用侧完成。** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerHistoryStore.kt:24–25,34–48,57–58,72–75` 先切换默认 IO，再在 Mutex 下读、比较、写、发布，保护中断恢复，尚无主线程阻塞证据。`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:246–256,265–276,294–306` 则持 quickJsInitLock 同步等目标线程，已有同线程直行和关闭前中断。只有再找到反向等待者才可判断锁环。优先量化锁外排队与锁内耗时，禁止机械拆锁。
4. **静态门禁缺口。** 当前 Kotlin/Java 搜索 StrictMode 只见 `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/nodejs/NodeServiceLanguageInitTest.kt:10` 注释。单查 runBlocking 漏掉打印的文件复制和导航的 Future，单查磁盘策略漏掉 await、锁和 JSON 计算。应组合使用线程边界检查、Debug 捕获和独立性能追踪。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F17-01` | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:53,90,190,213,257,309` | 打印入口与系统回调同步读写、分页、逐页等引擎 | 异步回调同步化 | 高 | 需兼容设计 |
| `F17-02` | P1 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:152,690,1698` | 导航等单线程任务，反向调用主线程时可能互等至超时 | 双向同步桥 | 高 | 需兼容设计 |
| `F17-03` | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:91,111,143,185` | 重选朗读管线可能等 Binder 或多轮 Room 查询 | 决策与读取混合 | 高 | 需兼容设计 |
| `F17-04` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleScreen.kt:152–156` | 七个界面接收文件后同步读至 EOF | 导入回调边界 | 中 | 否 |
| `F17-05` | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt:105–115`、`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:465–488,520–521` | 打开音视频附件在主线程取池锁，热命中触碰文件时间，冷命中全读后才限流 | 预览只把末端写盘切到 IO | 中 | 否 |
| `F17-06` | P1 | `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:254–268` | 重启前主线程轮询等待，超时与写入失败无法辨识 | 无提交回执 | 高 | 需兼容设计 |
| `F17-07` | P2 | `apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:61–80,119–122` | 配置点击同步 commit，结束后有条件同步刷新 | 持久化和刷新时序 | 中 | 需兼容设计 |
| `F17-08` | P2 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:121–132` | 预热未完成时页面可能抢占构造或等锁 | 单例冷初始化 | 中 | 需兼容设计 |
| `F17-09` | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:1741–1742` | 可见事件组装 JSON，展开重新解析美化 | 同步显示投影 | 低 | 否 |
| `F17-10` | P2 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateHtmlAppScreen.kt:721–728,779–820,1534–1544` | 编辑点击同步探测、取样与读取文本，失败可打开空编辑内容 | 编辑输入调度 | 中 | 需兼容设计 |

### F17-01 至 F17-02 · 首批消除长等待

**打印。** `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt:414–420` 的 startPrint 在版式可用时调用 launchDocumentPrint。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:32–58,83–108,145–158,190–219,237–257,279–310` 对无编辑缓冲的正文先 join 全部分节，再由系统主线程 onLayout/onWrite 处理。PDF 以 64 KiB 块复制，已有取消检查。Office 每个选中页 runBlocking 等 renderTile，再转位图并写 PDF。引擎 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeEngine.kt:111–127,487–493` 在 operationLane.withLock 内切到 officeDispatcher + NonCancellable。代际和修订校验齐备，旧 JNI 未返回前不应释放锁。问题是主线程同步承担排队、渲染及目的端背压，未证实引擎反等主线程。

**导航。** `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:79–81,139–153,176–195,1501–1509,1665–1709` 中未销毁且绑定回调、非空请求、不是待处理重写的 shouldOverrideUrlLoading 才走 actionLane。主线程等 Future.get，预算 5,000 ms 含排队。资源拦截 1769–1788 和 JS 桥 1370 共用队列，各自 3,000 与 20,000 ms，不能累加成主线程时长。若脚本同时要求 controller.loadUrl，523–533、671–693 可见工作线程 post 后等主线程。可构成有界相互等待，未证明实际插件必走该路径。Future 超时没有取消已提交任务，主线程投递也未自动撤销，迟到副作用需验证。676 自身为非挂起内联块。1725–1748 的 allow、cancel、external、rewrite 语义必须保留。

### F17-03 至 F17-06 · 阅读操作与聊天附件

**朗读。** `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:540–542,1418` 传 viewModelScope，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudDelegate.kt:633–666` 在当前书朗读、存在输入窗口且服务已进入 Idle 后刷新。2 秒超时仅覆盖挂起等 Idle。`libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:67–124,134–159,169–199,208–209` 显式云端配置会提前返回。空配置可走 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderTtsBridge.kt:54–58` 的同步 ContentResolver.call，宿主 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:34,69` 在另一端处理。数字配置查 httpTTSDao。系统配置且启用多角色、有书时，getBindings/getVoices 等挂起查询被 runBlocking 包住，见 `libraries/reader/app/src/main/java/io/legado/app/data/dao/ReadAloudVoiceDao.kt:31,81`。另有 `libraries/reader/app/src/main/AndroidManifest.xml:126` → `libraries/reader/app/src/main/java/io/legado/app/receiver/MediaButtonReceiver.kt:30–32,69,96–108`，按键未由活动路由接管且允许退出后播放时可重选，缺书时同步查 lastReadBook，见 `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:827–828`。建库 `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:133` 允许主线程查询。相反 `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectViewModel.kt:106–109` 的同类检查由 launchIo 发起。

**七个导入页面。** 除 E/B04 的书源，五个 ActivityResult 回调直接 openInputStream 后 reader().readText()，包括上表 ReplaceRuleScreen 和 `libraries/reader/app/src/main/java/io/legado/app/ui/dict/rule/DictRuleScreen.kt:148–152`、`libraries/reader/app/src/main/java/io/legado/app/ui/highlightTagRule/HighlightTagRuleScreen.kt:147–151`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/rule/TxtRuleScreen.kt:158–162`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/manage/RssSourceScreen.kt:135–139`。另两页 `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoicePoolScreen.kt:120,125,456–458` 和 `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectScreen.kt:108–110,449–451` 经 helper 同步全读。use 能关闭流，无法限制远端 Provider 首字节、尾部阻塞和未知长度。后续解析即使在后台也保护不了首次读取。

**聊天音视频附件。** `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt:138–144,334–350,692–697,818–830,1006,1071–1082` 将音视频标签转换为 media_pool 附件，启用对话框时点击可打开内容预览。`apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt:83–88,101–139` 的 produceState 在 Compose 主上下文先 getMedia，再估算和 Base64.decode，后面才切 IO 建目录、写预览文件。`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:563` 初始化池，`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:257–269,382–408,465–495,507–525` 在 @Synchronized getMedia 内，缓存命中也会经 touchDiskEntry 尝试 setLastModified，未命中且有磁盘项则 readText 读取 .meta 和整个 .b64，还可能排在同步添加与清理之后。20 MiB 解码前后检查有效，但第一次检查发生在文件全读之后，`apps/android/src/main/java/com/kiyori/platform/util/MediaBase64Limiter.kt:13–18` 还扫描字符。无有效池 ID 时不进入此链。普通路径的 exists、length 仍在界面上下文，见 `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt:145–147,181–189`，文本 readText 已切 IO。这里只改预览调用点，18H 的缓存回收和池所有者不改。

**重启。** `libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/OtherConfigViewModel.kt:246–258` 清 WebView 数据成功发 RestartApp，`libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/OtherConfigRouteScreen.kt:59–72` 的 LaunchedEffect 延迟后仍在主线程调用 restart。存在启动 Intent 时，`libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:254–268` 包住 awaitPendingWrites 后启动并结束本进程。`libraries/reader/app/src/main/java/io/legado/app/help/config/SettingsWriter.kt:36–49,57–63` 每 50 ms 检查计数，默认 3,000 ms 后忽略超时结果，失败也会递减。无排队时可立即返回，计数归零无法证明目标写成功。另一个调用方 `libraries/reader/app/src/main/java/io/legado/app/utils/RegexExtensions.kt:94–106` 属规则超时看门狗，需保持独立故障处置，不把挂起等待转嫁给失控任务。

### F17-07 至 F17-10 · 有限或条件性成本

- **组件。** `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:71–88,94–105,117–121,188` 的选择回调同步 saveSelection，按 commit 布尔结果才确认。列表已切 IO。onStop 在 finishing 且已保存时以 lifecycleScope 延迟 300 ms 调 refreshAll，若已销毁会取消，若仍存活则主线程等 Glance。另有 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:450` 调用，不可直接改掉同步入口后漏接消费者。
- **代理。** `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:343–346` 已在 IO 预热。若未就绪，`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt:277` 在 remember 中取单例，将与构造锁竞争。配置 owner `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyConfigStore.kt:83,96–100,115–120,134–151,181–210,214–234,245–257` 冷启加载解密与 JSON，currentConfig 锁内探测文件并读最多 21 字节前缀，更新持锁编码、加密及原子写。`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:707–724,2249–2252` 的 mutationMutex 跨保存和 reconcile，持久化切 IO。页面 369–388、418–422 也切 IO。这里只认定冷构造竞争窗口，不认定保存按钮主线程写盘。
- **审计显示。** `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:1631,1648–1663,1741–1742,2320–2344` 的 AuditRaw 已把全文检索移至 Default 并检查取消。可见项 remember(event) 序列化摘要及元数据，展开后再解析缩进。未见这里解密全部 payload。仅在长摘要或快速展开时测算投影代价。
- **工坊编辑。** `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt:403,699` 所接 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateHtmlAppScreen.kt:440–448,721–728,784,802,820,1534–1544`，保存已切 IO，点击编辑仍经长度检查、4 KiB 样本及文本读取，异常可被呈现为空。存在编辑上限，不能报成无界导入。实际生成路由与设备触发待核。

## 5. 分阶段打磨与重构方案

下表每个字母为一组互斥写集。跨篇共用文件只向原持有人提交接线要求，不另开同文件写锁。报告库 `work/full-audit-2026-12-26/reports/03_multiprocess_cold_start_and_init.md:178`、`work/full-audit-2026-12-26/reports/05_multiprocess_ipc_storage_and_leases.md:158`、`work/full-audit-2026-12-26/reports/16_structured_concurrency_and_cancellation.md:130,137`、`work/full-audit-2026-12-26/reports/18_memory_leaks_bitmaps_and_trim_memory.md:241` 与上述 A 的文件清单共同确定先后。收益以移除同步等待为目标，不预估节省毫秒。

### Phase 1（低风险快赢）

| 工单 | 唯一写集 | 实施、所有者与回滚 |
| --- | --- | --- |
| A / F17-04 | `libraries/reader/app/src/main/java/io/legado/app/ui/dict/rule/DictRuleScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/highlightTagRule/HighlightTagRuleScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/rule/TxtRuleScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/manage/RssSourceScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoicePoolScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectScreen.kt`、拟增 `libraries/reader/app/src/main/java/io/legado/app/utils/ReaderImportText.kt` | 阅读内部 suspend readImportText(uri, policy) 在 IO 分块读取，按现有格式核定字节预算，不自行截断，未知长度亦累计，关闭流并传播取消。页面只派发当前选择的完整内容，原 ViewModel 解析和提交。遇格式回归整组撤回，保留源文件。 |
| B / F17-07 | `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt`、`apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` | Host 按组件 ID 串行保存和清除，在 IO 检查 commit。忙时拒重复，回主线程核对 ID、生命周期后返回。Glance 刷新改挂起，绑定现有组件更新责任，避免依赖已结束 Activity。保留已有键、失败回执和调用兼容，回滚代码不重写偏好。 |
| C / 全部 | 拟增 `apps/android/src/debug/java/com/kiyori/app/ThreadIoProbe.kt`、`apps/android/src/release/java/com/kiyori/app/ThreadIoProbe.kt`、`apps/android/src/clone/java/com/kiyori/app/ThreadIoProbe.kt`、`apps/android/src/nightly/java/com/kiyori/app/ThreadIoProbe.kt` | 依 `apps/android/build.gradle.kts:559–600` 覆盖四变体，第 7 节仅 Debug 启用，其余同签名空实现。由 03-D 在与 A/XA1、18H 的宿主合单中接纳挂点，C 不独改应用入口，同一集成提交接通四实现，不改变恢复或进程分流。若影响启动撤挂点及四个实现。 |

### Phase 2（核心治本）

| 工单 | 唯一写集 | 实施、所有者与回滚 |
| --- | --- | --- |
| D / F17-01 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt` | Workspace 冻结文档 ID、修订、分页属性及输入，后台准备分节，主线程 launch print。每个 adapter 持有作业，onLayout/onWrite 立即返回，页间检查取消，挂起调用原 renderTile，页绘制与文件输出放串行工作线程，finally 关闭 FD 和 PDF，终态互斥回主，onFinish 取消。不可释放未返回的 JNI 或复制引擎。修订不符显式失败。回滚前排空作业。 |
| E / F17-02 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt` | 先记录入队、取任务、反调、过期、完成；按 webViewScopeKey 和导航代际废弃未开始任务，过期后禁止新投递及迟到 UI 发布。定义纯同步 decide(request, snapshot) 与异步 action 分界。动态插件返回值若无法预计算，先做契约迁移与等价测试，未经批准不改同步语义、不以默认放行或取消后重发替代。主线程仍需等插件时不得关闭该单。导航语义变化即整单回退。 |
| F / F17-03 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudDelegate.kt` | ReadAloud 将现有判定拆成 suspend resolveEngine(frozen) 与按书、角色、设置修订校验后单次发布。IO 读取 Binder、DAO，副作用留在原 owner。`libraries/reader/app/src/main/java/io/legado/app/receiver/MediaButtonReceiver.kt` 只交 A/RA1 的 R2 入口持有人在就绪检查后接入，先确认 F 的异步接口，再于同一变更同步保持有序广播裁决，必要时 goAsync 并确保 finish，长工作由原服务接手。R2 未开放时该支继续待验。保留停机确认、位置和暂停态，回滚先取消过时代际。 |
| G / F17-05 | `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt`、拟增 `apps/android/src/test/java/com/kiyori/feature/chat/components/attachments/AttachmentPreviewDispatchTest.kt` | 拆 suspend preparePreview(id, mime)，原 MediaPoolManager 仍为唯一池，整次 getMedia、metadata 及写入在 IO，估算与解码在 Default，保留双重限额。以 ID、类型、加载代际校验结果，取消不得发布旧文件，禁止删除仍租用的文件。18H 释放池接口后再核对，G 不改池锁或淘汰。回退仅撤预览调度和测试。 |
| H / F17-06 | `libraries/reader/app/src/main/java/io/legado/app/help/config/SettingsWriter.kt`、`libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/OtherConfigViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/OtherConfigRouteScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/utils/RegexExtensions.kt` | SettingsWriter 跟踪入队序号，suspend awaitThrough(ticket) 返回已确认、失败、超时。依赖 RA1 完成或冻结原 overlay 合同，16-A 不改变写入通路。现有 overlay 内部处理异常，由 RA1 持有人先在其原写集内评审写入结果透传，只有能提供本次确认时才标成功，否则记录结果未知并阻止常规自动重启，不替迁移逻辑补写或另建队列。正常重启异步等屏障，失败留页释放 busy。看门狗独立有界且沿用原故障策略。单独回退重启消费者与屏障，不重复启动。 |

### Phase 3（长尾清债）

| 工单 | 唯一写集 | 实施、所有者与回滚 |
| --- | --- | --- |
| I / F17-08 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt`、`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt` | 页面异步获取原单例，manager 提供 suspend awaitInstance(context)，在 IO 复用 getInstance，准备前禁提交并显示原错误。保留配置锁、唯一 Mihomo、重载检测及原子提交。撤回入口改动即可。 |
| J / F17-09 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt` | 测到显著开销后再把可见行投影切 Default，以事件身份、修订和展开状态取消旧任务。保持原元数据、顺序与搜索，不新增持久缓存。撤回投影不动事件。 |
| K / F17-10 | 拟增 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/StudioEditorInput.kt`、`libraries/webtoapp/src/test/java/com/webtoapp/embedded/StudioEditorInputTest.kt` | 在工坊 owner 内将长度、样本、文本合并为挂起读取，限制实际读取量，按当前文件与请求代际发布。失败不打开空草稿。先由 A 的工坊生成层持有人确认 WA1–WA5 基线，再串接 05-G、16-E、K。仅该持有人在 `tools/webtoapp/integration.py` 和 `tools/webtoapp/test_integration.py` 用 replace_once 接四个编辑分支，K 不单开生成器写锁，不触语言、预检或独立壳。生成校验失败先撤该接线再撤 helper。 |

## 6. 兼容性、风险与红线核对表

| 核对项 | 白名单与不变量 | 失败处理 |
| --- | --- | --- |
| 身份和技术栈 | 保持 Android Kotlin/Compose、原 Rust/JNI，0.1.0 / 1，应用 ID com.kiyori，namespace com.ai.assistance.operit、com.ai.assistance.operit.terminal。保护 `apps/android/src/compatibility/` 组件名、Java/AIDL、JNI、原协议、市场版本、历史路由、.operit/config.json | 不移动组件或修改 ABI，兼容工单仅改实现，签名差异阻断 |
| 状态和存储 | `docs/doc-src/architecture/document_workbench.md:219–231` 的 DocumentWorkspace、唯一活动 Office 引擎，阅读 AppConfigStore、原 Room、ObjectBox 与 UID 备份，偏好名、schema、恢复顺序不变 | 不删库、不升 ObjectBox、不回放未知提交，不以 apply 替代确认 |
| 进程和依赖 | `docs/doc-src/contracts/network_proxy.md:7,14` 主进程唯一代理。:reader 不反依赖 :app，:nightmare 原 MainActivity、HarnessViewModel、执行器和命名空间不动。:webtoapp:shell 独立，遵守 `docs/doc-src/contracts/webtoapp_packaging.md:6–9,30` 来源锁和语言合同。libraries/terminal 仅 gitlink | 未核实生成结果或跨进程顺序时不合并 |
| 离线及证据 | 保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo 和 `apps/android/libs/office-runtime-arm64`，缺失 AAR、local.properties 等按新机输入处理。保留 work、历史、README 双语原件、许可证 | 不强制联网，不把环境缺项报作缺陷，不复用历史验收 |

## 7. 防退化制度与自动化守卫设计

1. **Debug StrictMode。** 03-D 按 C 的接线要求在 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:786` 的 attachBaseContext 首段、locale 和进程包装之前在当前主 Looper 安装。先用 UID 和 Debug 门禁，避免为识别进程额外打开文件。主进程、:reader、:webtoapp 分次冷启动，用 141–149 的进程识别补标。隔离 UID 不初始化宿主，救援及崩溃进程默认不加高成本采样，独立 APK、模板分开验证。在 onCreate 复核框架是否覆写策略，不重复叠加。
2. 用 ThreadPolicy.Builder(旧策略) 增加 detectDiskReads、detectDiskWrites、detectNetwork、detectCustomSlowCalls。API 28+ penaltyListener 走有界后台执行器，仅聚合进程角色、操作类别、代码位置指纹和频次。低版本限隔离调试夹具使用 penaltyLog，禁止转存原始日志。不得记录 URI、正文、凭据、配置或异常消息，不在回调内同步落盘。禁全局 permitAll、长期 allowThreadDiskReads 和默认 penaltyDeath。测试结束恢复原策略，Release 检查空实现。
3. **边界检查。** 对全表按路径、函数、调用指纹、线程凭据和责任工单建增量基线。拟用 UAST 从 Compose、ActivityResult、Receiver、Provider.onCreate、PrintDocumentAdapter 和 WebView 导航跟随局部同步调用，覆盖别名、完全限定名、Future.get、latch.await、监视器内跨线程调度、commit、流、缓存命中的 setLastModified 和 DAO。识别实际 withContext、Looper 守卫、suspend Mutex 与阻塞 ReentrantLock，runBlocking(IO) 不免检。固定 RA1 与 WA1 的既有首读指纹并只接受原单收敛，新增确定主线程阻塞拒绝合并，未知线程要求补证。额外扫生成前后差异，防止仅改关键字绕过。
4. **补足无磁盘信号的等待。** 在 owner 入口、锁申请/获取/释放、派发、提交确认分段 Trace，标记匿名代际。跨挂起点用异步区段或独立时间戳，不跨线程配对同步切片。JVM 假慢流、假 DAO、可控 executor、写入失败、过代和取消应验证响应与 exactly-once 回调。既有测试扩展路径为 `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeEngineTest.kt` 归 D。G 对同一入口注入慢冷读、热命中和过期回调，分别断言池访问线程和 UI 发布代际。StrictMode 无告警不能证明无 CPU 峰值、JNI 等待或 Binder 互等。

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。建议在输入齐备、获准的开发机和隔离设备上串行进行。设备项用相同系统、编译状态、温度和脱敏夹具，基线与候选冷、热分组交替各至少 20 次，报中位、p95、最大值、超时及失败数。策略采集与 Perfetto 分轮，不能将预算数字当成现场 ANR 阈值。Perfetto 在另一个终端触发对应操作，迹线仅留授权目录。

| 编号 | 状态 | 建议命令及场景 | 验收判据 |
| --- | --- | --- | --- |
| V17-01 | verification_pending | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，随后 `adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori`，分别拉起目标进程 | APK 身份正确，各目标进程测试夹具能捕获已知主线程读写，后台对照无错报，受保护入口不变 |
| V17-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*DocumentOfficeEngineTest"`，再用 `adb shell perfetto -o /data/misc/perfetto-traces/print17 -t 30s sched gfx view binder_driver` 覆盖长文本、大 PDF、Office、慢目的端和中途切文档 | 主线程无同步渲染或复制，修订变化失败可见，每轮回调一次，FD 释放且 JNI 结束后才关闭引擎 |
| V17-03 | verification_pending | `adb shell perfetto -o /data/misc/perfetto-traces/nav17 -t 30s sched view binder_driver`，本地插件夹具覆盖队列积压、反向控制、四种决策和销毁 | 导航无同步等队列，合同结果一致，过期回调零发布、零重复导航，未迁移插件单列阻断 |
| V17-04 | verification_pending | `adb shell perfetto -o /data/misc/perfetto-traces/voice17 -t 30s sched am binder_driver`，切换多角色、无书媒体键、慢 DAO、服务未 Idle | 主线程无同步 DAO、Binder 配置等待；书与角色代际正确，位置、暂停、广播完成和单路播放保持 |
| V17-05 | verification_pending | `adb shell perfetto -o /data/misc/perfetto-traces/import17 -t 30s sched view binder_driver`，七页各测短读、未知长度、空流、慢流、取消、连续选择 | 全读不在主线程，部分输入不提交，失败可见，旧选择零覆盖，正常格式逐项一致 |
| V17-06 | verification_pending | G 落地后 `./gradlew.bat :app:testDebugUnitTest --tests "*AttachmentPreviewDispatchTest"`，`adb shell perfetto -o /data/misc/perfetto-traces/pool17 -t 30s sched gfx view dalvik`。分别打开音视频附件，覆盖热命中、移除内存保留磁盘、慢盘、超预算和快速切换 | 主线程不等池锁、不读 .b64、不更新时间戳或执行 Base64 解码，预算与错误语义保留，旧请求不覆盖下一附件 |
| V17-07 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest`，另用 `adb shell perfetto -o /data/misc/perfetto-traces/restart17 -t 20s sched am view`，隔离夹具模拟排队、写失败、超时和看门狗 | 主线程不轮询，常规重启仅确认后一次，失败可重试且不误报，原异常处置守卫仍有效 |
| V17-08 | verification_pending | `adb shell perfetto -o /data/misc/perfetto-traces/widget17 -t 20s sched am binder_driver`，配置双击、提交失败、快速销毁与删除 | 成功确认只在 commit 后，失效 ID 不复活，主线程无同步提交或 updateAll 等待 |
| V17-09 | verification_pending | `adb shell perfetto -o /data/misc/perfetto-traces/ui17 -t 30s sched gfx view dalvik binder_driver`，分轮测代理预热竞争与审计列表展开 | 无主线程等构造锁或解密，代理事实一致。单独报告行投影 p95，若无实际收益保留原实现，搜索与展开结果一致 |
| V17-10 | verification_pending | K 接线后 `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*StudioEditorInputTest"`，再 `./gradlew.bat :app:assembleRelease --no-daemon`。检查生成 CreateHtmlAppScreen 的四个编辑分支，测试慢读、二进制样本、超限、文件消失及连续点击 | 元数据、采样与正文读取不在主线程，读取失败不打开可覆盖原文的空编辑器，旧选择不覆盖新输入。独立壳无 helper 依赖，Release 无采样行为。缺签名或固定输入保持待验 |

### 可核验源码摘录

#### F17-01 · OfficeEnginePrintAdapter.onWrite

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:190-193`

```kotlin
                val tile = runBlocking { engine.renderTile(request) }
                    ?: error("文档视图已更新，请重新发起打印")
                val bitmap = tile.toAndroidBitmap()
                val page: PdfDocument.Page = pdf.startPage(index)
```

每个选中页都要同步等图块结果才能继续绘制。失效分支明确报错，移动等待时仍须保留此校验。

#### F17-01 · OfficeEnginePrintAdapter.onWrite 写回

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:213-216`

```kotlin
            FileOutputStream(destination.fileDescriptor).use { pdf.writeTo(it) }
            callback.onWriteFinished(if (written.isEmpty()) arrayOf(PageRange.ALL_PAGES) else written.toTypedArray())
        } catch (failure: Exception) {
            callback.onWriteFailed(failure.message ?: "办公文档打印失败")
```

输出流写完才回调成功。即便引擎可迅速返回，慢目的端仍须单独验证取消与单次终态。

#### F17-02 · shouldOverrideUrlLoading 的 actionLane

`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:1696-1701`

```kotlin
                        val result =
                            try {
                                actionLane.runBlocking(WEBVIEW_NAVIGATION_TIMEOUT_MS) {
                                    currentHostContext.executeActionBlocking(
                                        actionId = actionId,
                                        payload = buildComposeDslWebViewRequestPayload(actualRequest)
```

已绑定导航回调走同步等待。空回调提前返回，不能按每次导航都会阻塞估算。

#### F17-02 · runBlocking 的 Future.get

`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:151-152`

```kotlin
        val future = executor.submit<T> { block() }
        return future.get(timeoutMs, TimeUnit.MILLISECONDS)
```

队列等待计入同一超时预算。Future 超时本身没有取消已提交的操作。

#### F17-02 · runOnMainBlocking 的 latch

`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:690-693`

```kotlin
    if (!latch.await(timeoutMs, TimeUnit.MILLISECONDS)) {
        throw TimeoutException("timed out waiting for main-thread webview operation")
    }
    errorRef.get()?.let { throw it }
```

非主线程投递后会等主线程。只有任务反向请求主线程且主线程正在等该任务时，才形成有界互等。

#### F17-03 · getReadAloudClass

`libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:89-92`

```kotlin
        if (ttsEngine.isNullOrBlank()) {
            if (io.legado.app.embedded.ReaderDesignOwner.design != null) {
                val catalog = io.legado.app.embedded.ReaderTtsBridge.listProfiles(appCtx)
                if (catalog != null && catalog.profiles.isNotEmpty()) {
```

空引擎配置且嵌入设计已绑定时同步取档案。已有明确引擎的分支需单独验证。

#### F17-03 · findCoordinatorHttpSeed

`libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:140-145`

```kotlin
        if (!settings.useMultiSpeaker) return null
        return runCatching {
            val bookUrl = (bookSession.book ?: ReadBook.book)?.bookUrl ?: return@runCatching null
            val (httpVoices, systemRoutes) = runBlocking {
                val voiceIds = appDb.readAloudVoiceDao.getBindings(bookUrl)
                    .mapTo(hashSetOf()) { it.voiceId }
```

开启多人朗读且有书时，同步块包裹绑定查询。等服务进入空闲的预算无法限制这里的查询。

#### F17-04 · importDoc 的 onResult

`libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleScreen.kt:152-156`

```kotlin
        onResult = { uri ->
            uri?.let {
                context.contentResolver.openInputStream(it)?.use { stream ->
                    val text = stream.reader().readText()
                    onIntent(ReplaceRuleIntent.ImportSource(text))
```

替换规则导入在派发意图前读取至末尾。这里是七处中的一例，流能关闭仍需验证慢提供方与取消。

#### F17-05 · mediaPoolFileState

`apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt:105-110`

```kotlin
    val mediaPoolFileState = produceState<File?>(initialValue = null, key1 = mediaPoolId, key2 = attachment.mimeType) {
        if (mediaPoolId.isNullOrBlank()) return@produceState

        val mediaData = MediaPoolManager.getMedia(mediaPoolId) ?: return@produceState
        val estimatedBytes = MediaBase64Limiter.estimateDecodedSizeBytes(mediaData.base64)
        if (estimatedBytes == null || estimatedBytes > 20 * 1024 * 1024) {
```

估算解码大小发生在取池数据之后。20 MiB 的检查无法约束入池前的这次磁盘读取。

#### F17-05 · MediaPoolManager.getMedia

`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:465-470`

```kotlin
    @Synchronized
    fun getMedia(id: String): MediaData? {
        val cached = mediaPool[id]
        if (cached != null) {
            touchDiskEntry(id)
            return cached
```

热命中也在同步方法中触碰磁盘项。锁等待与读盘应分开计量。

#### F17-05 · MediaPoolManager.loadOneFromDisk

`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:487-489`

```kotlin
            val mimeType = runCatching { metaFile.readText().trim() }.getOrNull() ?: return null
            val base64 = runCatching { b64File.readText().trim() }.getOrNull() ?: return null
            if (mimeType.isBlank() || base64.isBlank()) {
```

冷命中先读元数据和整段编码文本。须用超限合成文件检查首次读取的上界。

#### F17-06 · Context.restart

`libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:262-265`

```kotlin
        runBlocking {
            SettingsWriter.awaitPendingWrites()
        }
        startActivity(intent)
```

存在启动意图时，等待返回后即启动。这里没有判断具体偏好提交是否成功。

#### F17-06 · SettingsWriter.awaitPendingWrites

`libraries/reader/app/src/main/java/io/legado/app/help/config/SettingsWriter.kt:57-62`

```kotlin
    suspend fun awaitPendingWrites(timeoutMs: Long = 3000) {
        withTimeoutOrNull(timeoutMs) {
            while (pendingCount.get() > 0) {
                delay(50)
            }
        }
```

超时返回值未传给调用方。空队列可立即通过，超时与写失败需要分开验证。

#### F17-07 · ToolPkgDesktopWidgetHost.saveSelection

`apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:77-80`

```kotlin
            .putString(descriptionPrefKey(appWidgetId), widget.description)
            .putString(iconPrefKey(appWidgetId), widget.icon)
            .putInt(orderPrefKey(appWidgetId), widget.order)
            .commit()
```

同步提交结果用于配置确认。把工作移出点击回调时仍应保留失败反馈。

#### F17-07 · ToolPkgDesktopWidgetHost.refreshAll

`apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:119-122`

```kotlin
    fun refreshAll(context: Context) {
        runBlocking {
            ToolPkgDesktopGlanceWidget().updateAll(context)
        }
```

刷新会等待 Glance 返回。延迟任务在宿主销毁前是否实际进入此处需单验。

#### F17-08 · KiyoriNetworkProxyManager.getInstance

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:121-126`

```kotlin
        fun getInstance(context: Context): KiyoriNetworkProxyManager =
            instance
                ?: synchronized(this) {
                    instance
                        ?: KiyoriNetworkProxyManager(context.applicationContext).also {
                            instance = it
```

预热完成可直接命中。仅在构造尚未完成时，竞争调用才可能等锁或承担初始化。

#### F17-09 · expandedEventIds 与 eventToJson

`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:1739-1742`

```kotlin
                items(filtered, key = { it.eventId }) { event ->
                    val expanded = event.eventId in expandedEventIds
                    val json = remember(event) { eventToJson(event) }
                    val formatted = remember(json, expanded) { if (expanded) prettyJson(json) else null }
```

进入组合的事件即使折叠也会生成 JSON，只有美化受展开控制。remember 能复用相同键的上次结果。

#### F17-10 · onEdit 与 isFileEditableInCodeEditor

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateHtmlAppScreen.kt:721-725`

```kotlin
                                onEdit = {
                                    val editFile = File(file.path)
                                    if (!isFileEditableInCodeEditor(context, editFile)) return@HtmlFileSlot
                                    codeEditorType = file.type.takeIf { it == HtmlFileType.HTML || it == HtmlFileType.CSS || it == HtmlFileType.JS } ?: HtmlFileType.OTHER
                                    codeEditorContent = try { editFile.readText() } catch (e: Exception) { "" }
```

可编辑性检查通过后再次读文件，异常转为空文本。按 R48-04 只核实上游现状，原件与来源锁保持只读。

#### F17-10 · isFileEditableInCodeEditor 的取样

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateHtmlAppScreen.kt:1540-1544`

```kotlin
    val sample = try {
        file.inputStream().use { input ->
            val buffer = ByteArray(4096)
            val read = input.read(buffer)
            if (read > 0) buffer.copyOf(read) else ByteArray(0)
```

长度检查后还有一次最多 4096 字节的取样。上界限制字节数，不能限制首次打开的等待时间。
