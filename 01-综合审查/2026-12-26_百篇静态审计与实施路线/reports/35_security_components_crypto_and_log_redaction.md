---
id: "35"
wave: 7
title: "Android 安全边界、组件暴露、TLS/PendingIntent 与裸日志审计（增量深挖）"
category: "剩余产品业务域深度体检与健壮性/安全审计"
scope: ["apps/android", "apps/codex-runtime", "apps/antigravity-runtime", "libraries", "tools/shower", "tools/webtoapp/integration.py", "buildSrc", "ci"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 5
verification_pending_items: 8
---

# 35 Android 安全边界、组件暴露、TLS/PendingIntent 与裸日志审计（增量深挖）

[统计](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [守卫](#7-防退化制度与自动化守卫设计)

优先收紧阅读网络客户端的默认校验，并在文档提供方、电子书解析与本地模型的日志源头去掉自由文本。系统 TTS 设置页存在明确的 Android 元数据引用，当前证据不足以直接取消导出。以下均为工程配置与隐私最小化审查。没有取用设备数据、实网连接、密钥内容或真实日志，没有认定已发生泄漏。

## 1. 审计目标、范围、前置基线与扫描方法

- 已有基线覆盖范围。报告库 `10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:2857` 的 P0-LOG 及 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:9–21` 核对旧树 52 行与关联调用，主路径 17 点分为网页 4、模型目录 10、传输 2、MCP 1。本篇不重计、不重排其优先级，新增观察点是系统日志、标准流、双通道重复输出和库内数据最小化。
- 报告库 `10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:105–133` 的 E3-ROB-SEC 及 `work/20261226-blueprint-e-perf-apk/blueprint.md:50–52` 初筛了 TTS 设置、恢复页和两个接收器。增量为元数据反证、权限与回传方式、全部可见清单来源、跨构建签名、分模块输入校验及生成清单。B/E 旧快照 `68fc7760d3534b1aef3dce568ac951cba609ddd8` 仅作范围参考。与本轮 25 分工以传输校验为界，连接池、代理实例合并不在此重开。
- 在 `F:\Project\Kiyori` 对当前快照用 `rg --files -g AndroidManifest.xml` 枚举并以 PowerShell 只读解析 XML，取 application 直接子级 activity、activity-alias、service、receiver、provider，统计属性字面值，手核权限、移除指令、资源、变体及生成规则。用 `rg --count-matches` 在下表列出的 Kotlin/Java 目录计同一行多个表达式，按文件复核输入、输出和例外。只读源码和配置文本，不执行任何项目脚本或构建。不改产品、不增加功能。
- `settings.gradle.kts:26–60` 映射项目，`apps/android/build.gradle.kts:1487–1496,1629–1630` 接宿主库，`libraries/reader/app/build.gradle.kts:237–238` 接 book 和 rhino。终端只有父仓 gitlink。终端实际组件、外部 AAR、生成后源集、最终 APK 的权限合并和运行时行为均为 `verification_pending`。本篇不将新克隆中缺失的依赖、私有配置或构建输出判为缺陷。

## 2. 现状量化画像与热点分布

### 2.1 清单全集与导出职责

27 份可见 XML 有 174 个组件节点，61 个显式 true、109 个显式 false、4 个未写。后者含 3 条 remove 和 1 条 CropImageActivity 声明。按输入文件分组，true 的来源完全列于下表。数字是节点起始行，简称对应所在清单的类名。未写与无组件级 permission 均不能直接推出最终可访问性。

| 来源 | XML 数 | 节点 | true / false / 未写 | 导出职责、边界与定位 |
| --- | ---: | ---: | --- | --- |
| 主应用 main | 1 | 71 | 28 / 41 / 2 | `apps/android/src/main/AndroidManifest.xml:123–772`，分组见下。196 CropImageActivity 待合并，225–228 LatexView 为移除指令 |
| 主应用 debug | 1 | 4 | 4 / 0 / 0 | `apps/android/src/debug/AndroidManifest.xml:5,14,23,32`，ScriptExecutionReceiver、ToolPkgDebugInstallReceiver、PackageDebugRefreshReceiver、ToolPkgComposeDslDebugDumpReceiver 均要求 DUMP。不可由 matchingFallbacks 推断 clone 带入 debug 清单 |
| 阅读三库 | 3 | 29 | 5 / 24 / 0 | `libraries/reader/app/src/main/AndroidManifest.xml:11,18,27,29,118,129–131`，ReaderProcessTextActivity、ReaderShortcutActivity、ReaderImportActivity、受系统绑定权限保护的 WebTileService、受 dangerous 级 READER_DATA 保护的 ReaderProvider。book、rhino 各零节点 |
| 图片生成嵌入层 | 1 | 6 | 2 / 4 / 0 | `libraries/nightmare/src/main/AndroidManifest.xml:20–32`，HarnessEntry 别名和 OpService 受 DUMP、设备支持布尔资源约束 |
| 其他宿主库 | 7 | 0 | 0 / 0 / 0 | dragonbones、fbx、llama、mmd、mnn、quickjs、shower 各一份。agent-runtime-contract 无对应可见清单 |
| WebToApp 上游 app | 4 | 32 | 6 / 25 / 1 | `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:199,368,379,427,446,455`，MainActivity、SplashLauncherActivity、FileLibraryDocumentsProvider、BootReceiver、PortQueryReceiver、PortReleaseReceiver。fdroid 为 remove，gplay 和 standard 无组件，宿主另有生成步骤 |
| WebToApp 独立 shell | 2 | 18 | 5 / 12 / 1 | `libraries/webtoapp/upstream/shell/src/main/AndroidManifest.xml:190,204,296,321,330`，ShellActivity、TvLauncher 别名、BootReceiver 及两个端口接收器。fdroid 为 remove，具体接线见 `libraries/webtoapp/shell/build.gradle.kts:98–114`，不能据上游覆盖文件推定当前变体采用 |
| 独立配套 APK | 2 | 5 | 5 / 0 / 0 | `apps/codex-runtime/src/main/AndroidManifest.xml:9,23,30` 的 RuntimeCheckActivity、CodexRuntimeService 和 `apps/antigravity-runtime/src/main/AndroidManifest.xml:5,12,16,22` 的 RuntimeCheckActivity、AntigravityService、AntigravitySessionService，分别要求 signature 权限 |
| 图片生成上游样本 | 1 | 6 | 3 / 3 / 0 | `libraries/nightmare/upstream/app/src/main/AndroidManifest.xml:142,160,180`，原版 MainActivity、HarnessEntry、OpService。不能与嵌入层相加 |
| 资产模板 | 4 | 2 | 2 / 0 / 0 | `apps/android/src/main/assets/templates/android/app/src/main/AndroidManifest.xml:15` 与 `apps/android/src/main/assets/templates/flutter/android/app/src/main/AndroidManifest.xml:6` 各 MainActivity 一处。后者 debug、profile 各零，不接回宿主 |
| 独立工具 | 1 | 1 | 1 / 0 / 0 | `tools/shower/app/src/main/AndroidManifest.xml:16` MainActivity，区别于宿主 showerclient 库 |

主清单的 28 项中，12 项有组件级 permission，另 16 项需逐项结合系统契约、业务校验和真实调用方判断。

- `apps/android/src/main/AndroidManifest.xml:123,268,288,325,336,477,488,567,605,682,724,738` 含 KiyoriAccessibilityService、ShizukuProvider、WorkspaceDocumentsProvider、MemoryDocumentsProvider、OperitDataDocumentsProvider、KiyoriSystemVpnService、KiyoriSystemVpnTile、BrowserDownloadJobService、OperitNotificationListenerService、ShowerBinderReceiver、OperitVoiceInteractionService、OperitVoiceInteractionSessionService。对应系统绑定、跨用户、文档管理或 DUMP 权限。
- `apps/android/src/main/AndroidManifest.xml:137,320,360,374,450,526,538,670,692` 的 ImageEditorActivity、ReaderHostTtsSettingsActivity、PlayerActivity、MainActivity、OperitAssistActivity、DataRecoveryActivity、ActivityConfigAIAgentAction、ToolPkgDesktopWidgetConfigActivity、WorkflowTaskerActivityConfig 承担编辑、播放、系统设置、启动、恢复和第三方配置。
- `apps/android/src/main/AndroidManifest.xml:579,626,645,657,703,714,762` 的 BrowserDownloadBootReceiver、ExternalChatReceiver、VoiceAssistantWidgetReceiver、ToolPkgDesktopWidgetReceiver、WorkflowTaskerReceiver、WorkflowBootReceiver、KiyoriTtsRelayService 承担系统事件、集成与语音入口。

`libraries/webtoapp/build.gradle.kts:11–18,35,49` 把 prepareWebToApp 输出接入 main。静读 `tools/webtoapp/integration.py:297–329`，清空 application 属性、保留非 Activity 的既有导出声明，只允许 SplashLauncherActivity 导出并去掉 Activity 过滤器，另补两个私有服务。故该输入按规则为 33 节点、5 个 true。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/splash/SplashLauncherActivity.kt:52–61` 已先验签快捷方式载荷。合并前已知主来源候选 true 为 28 + 5 + 2 + 5 = 40，debug 另有 4。不能把候选数作为终端、依赖、覆盖与占位符合并后的门禁常数。

### 2.2 代码检索分母与命中

下表各指标为文件数/命中次数，0 代表 0/0。共 5,952 个 .kt、.java 输入，排除 test、androidTest、assets 目录。主应用取 src/main/java、src/compatibility；两个配套取 src/main；阅读取 app/src/main/java 和 modules；图片生成取 src/main 和 upstream/app/src/main/java；WebToApp 取 src/main、upstream/app/src/main/java、upstream/shell/src/main。其余取列出库根及 tools/shower/app/src/main。未计入 foxlet、发行渠道代码、其他工具链或生成后的重写副本。上游命中只定位文件，不能外推为安装包执行点。

| 目录或库 | 文件 | Parcelable | PI | TLS | HTTP | Log | println |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| apps/android 主 | 2447 | 4/14 | 8/12 | 0 | 111/178 | 8/24 | 8/11 |
| apps/android 兼容 | 215 | 3/7 | 5/14 | 0 | 7/7 | 9/42 | 1/1 |
| apps/codex-runtime | 8 | 0 | 0 | 1/5 | 1/1 | 0 | 0 |
| apps/antigravity-runtime | 10 | 0 | 0 | 0 | 1/1 | 0 | 0 |
| libraries/reader 主体 | 1971 | 2/3 | 1/1 | 3/29 | 25/28 | 9/26 | 5/7 |
| libraries/reader 子库 | 113 | 0 | 0 | 0 | 19/32 | 11/61 | 4/35 |
| libraries/nightmare 嵌入 | 16 | 0 | 0 | 0 | 0 | 2/2 | 0 |
| libraries/nightmare 上游 | 216 | 1/1 | 2/2 | 0 | 4/5 | 47/154 | 0 |
| libraries/webtoapp 嵌入 | 32 | 0 | 0 | 0 | 5/7 | 0 | 0 |
| libraries/webtoapp 上游 app | 843 | 1/4 | 18/41 | 5/32 | 70/169 | 17/81 | 0 |
| libraries/webtoapp 上游 shell | 5 | 0 | 0 | 0 | 0 | 1/2 | 0 |
| libraries/mnn | 10 | 0 | 0 | 0 | 0 | 4/30 | 0 |
| libraries/shower | 14 | 0 | 0 | 0 | 0 | 1/13 | 0 |
| libraries/dragonbones、fbx、mmd | 11 | 0 | 0 | 0 | 0 | 4/33 | 0 |
| libraries/quickjs、llama、agent-runtime-contract | 14 | 0 | 0 | 0 | 0 | 0 | 1/1 |
| tools/shower | 27 | 0 | 0 | 0 | 0 | 2/10 | 0 |
| 合计 | 5952 | 11/29 | 34/70 | 9/66 | 243/428 | 115/478 | 19/55 |

- Parcelable 按完整词 getParcelableExtra、getParcelableArrayListExtra、getParcelableArrayExtra；PI 按限定名 PendingIntent.getActivity、getActivities、getService、getForegroundService、getBroadcast 后接左括号。独立复核静态导入，阅读 `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:8–12,121–180` 另有 4 个工厂调用，FLAG_MUTABLE 的 5 处含 1 处 import，其余为 4 个 S+ 分支。在阅读主体按三个扩展函数名及可选泛型补查，去掉 4 个声明后 10 个服务文件有 27 个文本调用。未见 FLAG_ALLOW_UNSAFE_IMPLICIT_INTENT 字面命中。
- TLS 按完整词 X509TrustManager、TrustManagerFactory、HostnameVerifier、hostnameVerifier、setHostnameVerifier、setSSLSocketFactory；HTTP 计 `http://` 字符串，含环回代理、命名空间、示例和业务端点，不代表发包。Log 限 `Log.` 加 v、d、i、w、e、wtf、println 调用形态；println 为非点号限定的裸名称及 System.out、System.err 的 println。保留注释和函数声明，未合并 import 别名。`apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:148–247,539` 的 16 处是 owner 输出，`libraries/reader/app/src/main/java/io/legado/app/help/book/ContentHelp.kt:130,351,355` 三处为注释。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:1620–1623` 已消费 sanitized。不得从 478 或 55 直接得到裸日志缺陷数。
- 热点按需要削减的数据排序。`libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java:121–134` 的 readSection 所在文件有 25 次 println 词法命中，含标题、作者；`libraries/reader/modules/book/src/main/java/me/ag2s/epublib/epub/NCXDocumentV3.java:115–133` 所在文件有 21 次 Log，含目录、资源引用；`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt:322–352` 所在文件有 16 次 Log；`apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:242,334–335,495` 所在文件有 10 次 Log，部分内容还提交 AppLogger。

## 3. 制度性与根因诊断

**合并结果缺少同一份职责对照。** `apps/android/build.gradle.kts:1086–1089,1372–1376` 已给 verifySingleDebugLauncher 接入 MERGED_MANIFEST，能检查启动图标。它不能代替各变体组件名、权限保护级别、用途和 enabled 条件比对。E 中的 TTS 入口已有系统证据，`apps/android/src/main/AndroidManifest.xml:762–772` 的 KiyoriTtsRelayService 指向 `apps/android/src/main/res/xml/kiyori_tts_engine.xml:3` 的 settingsActivity。恢复页 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:76–84` 在 onCreate 设置屏幕，没有在该段转发传入 Intent。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/agent/ShowerBinderReceiver.kt:14–19` 检查 action 并使用 IntentCompat，外层还有 DUMP。三者不可套用同一收紧动作。

**输入承担的职责各异。** `apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubAccountSession.kt:53–57` 的 GitHubOAuthPolicy.isRedirect 限定 scheme、authority、路径和片段，授权状态仍归原账号 owner。`apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainIntentDecoder.kt:207–245,264–278` 优先识别回调，区分 VIEW 和 SEND，33 起显式指定 Uri 类型，旧分支依靠泛型。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:331–369` 仅在具备两个授权标记且为 content 时请求持续读取，分享交给 pendingRequests。不同版本、单项和多项的元素级验证还需一致。图片编辑另有 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:178–245` 的 decodeImageEditorIntent，限制外部 content 来源与不同目标，不应把编辑输出写权限推广到普通分享。

- 阅读已有可复用的设计原则。`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderImportActivity.kt:31–80` 的 readerImportIntent 按 action 重建显式目标，区分 legado、yuedu 和文件，限制授权及同 UID 来源。`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderShortcutActivity.kt:28` 按 action 分派。`libraries/reader/app/src/main/AndroidManifest.xml:98` 的 WelcomeActivity 私有，`libraries/reader/app/src/main/java/io/legado/app/ui/welcome/WelcomeActivity.kt:25,35–37` 写入 NEXT 时限定目标并清 flags，消费时校验类名。出现嵌套 Intent 不等于任意转发。
- `apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/intent/ExternalChatReceiver.kt:52–96,145–150,177–197` 先做 action、内部或外部授权分流，再提取回传 PendingIntent，回复优先委托它，广播路径要求包名。该回调的填充需求和阅读通知发起方不同。`libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:87–89` 与 `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainIntent.kt:52` 示范显式目标；接受 Intent 入参的扩展仍要在配置完成后确认目标。没有将所有可变项认定为隐式。

**传输和日志的约束分散在不同层级。** `CONTEXT.md:66,144`、`docs/doc-src/contracts/platform_storage.md:173–188` 将日志队列、文件和脱敏归于 KiyoriLogger。`ci/script/check_architecture_boundaries.py:9120–9149` 已核对 AppLogger 委托，但库内标准流及直接系统输出没有经过该委托。网络同理，代理路由、平台明文策略、客户端证书校验各负责一层。`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexNetwork.kt:41–43` 提取平台默认信任根，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/TlsUpstreamConnector.kt:77–83,155–160` 有主机匹配及委托校验；`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/ActivationCertificateFetcher.kt:27–39` 的证书采集需保持限定用途，不能当作认证成功或复用于通用业务请求。上述均与阅读共享客户端分开判断。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F35-01` | P1 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:73–96` | 阅读共享客户端没有保留平台证书及主机名校验默认值，TLS 一致性需优先修复 | 兼容配置进入通用构造 | 高 | 需兼容设计 |
| `F35-02` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:334–335,495` | 文档标识重复进入系统日志和应用日志，重命名带显示名 | 兼容层按对象记录上下文 | 中 | 需兼容设计 |
| `F35-03` | P1 | `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java:130,134`、`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt:326–328` | 书籍元数据、模型配置可在解析或配置时原样输出 | 独立库没有输入字段白名单 | 中 | 否 |
| `F35-04` | P2 | `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:121–180` | 四个通知帮助函数按版本统一决定可变性，缺少调用用途区分 | 工厂策略粒度 | 中 | 需兼容设计 |
| `F35-05` | P2 | `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainIntentDecoder.kt:216–245,264–278` | 分享单项、列表和旧系统读取缺少统一的类型及 URI 适用性契约，单项另记录完整 URI | 解码与消费分散 | 中 | 需兼容设计 |
| `F35-06` | P2 | `apps/android/build.gradle.kts:1372–1376`、`tools/webtoapp/integration.py:309–328` | 启动图标检查不足以解释各来源导出变化，容易误删系统设置入口或漏审合并差异 | 守卫维度不足 | 中 | 需兼容设计 |
| `F35-07` | P2 | `apps/android/src/main/res/xml/network_security_config.xml:4–7` | 基础策略允许明文；仅靠 XML 不能区别环回、用户来源与受控服务 | 网络例外范围未按职责核对 | 高 | 需兼容设计 |
| `F35-08` | P2 | `apps/android/build.gradle.kts:560–599`、`libraries/webtoapp/shell/build.gradle.kts:77–87` | 变体名称不足以判断签名身份，可能混淆配套权限、模板与导出签名 | 构建身份缺少成对断言 | 中 | 需兼容设计 |

**F35-01。** `libraries/reader/app/src/main/java/io/legado/app/help/http/SSLHelper.kt:27–43,70` 的自定义链校验与主机名校验不具备默认拒绝语义。共享 okHttpClient 在构造时直接选用该配置，同时保持 ReaderProxyBridge 路由。`libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt:974–990` 的适配器和 `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetHelper.kt:27–31,110–119` 的初始化也需同批收敛。只改 Manifest 无法覆盖独立客户端。默认恢复平台校验，明确报错并保持取消与代理行为。具体阅读源、Cronet 实际启用和设备兼容程度待测。

**F35-02。** `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:1113–1123` 的 buildProfileDocumentId、buildDirectoryDocumentId、buildMemoryDocumentId 涉及 profile、目录或 UUID。openDocument 同时调用 Log.d 和 AppLogger.d，只替换其中一处仍保留另一份。queryDocument、isChildDocument 和 renameDocument 要一起收敛，只记录操作类别、数量与结果。原文档 ID 与真实显示名仍按 SAF 协议返回，禁止改编码或路径语义。

**F35-03。** UmdReader.readSection 直接打印标题及作者，NCXDocumentV3 还输出目录结构。MNNLlmSession.setConfig 的成功与失败分支都包含整段配置，`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt:344–352` 的 setSystemPrompt、setAssistantPromptTemplate 会构造同类输入。不能据此确认当前宿主调用了每个 setter。治理以库接口允许接收的内容为准，保留布尔结果、异常传播与 native 参数，不应通过截短字符串代替字段选择。

**F35-07、08 的反证与边界。** `apps/android/src/main/AndroidManifest.xml:117–118` 同时声明网络配置与明文属性，Android 以适用的 Network Security Config 为准。`libraries/reader/app/src/main/res/xml/legado_md3_network_security_config.xml:4–12` 和 `libraries/webtoapp/upstream/app/src/debug/res/xml/network_security_config.xml:3–14` 存在调试信任声明，不能据资源存在认定宿主采用。独立 shell 指向 `libraries/webtoapp/upstream/shell/src/main/AndroidManifest.xml:162–166` 的资源，`libraries/webtoapp/shell/build.gradle.kts:106` 引入上游 app 的 main 资源；生成应用另看 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/NetworkSecurityConfigBuilder.kt:16–23,50–51`。`apps/antigravity-runtime/src/main/AndroidManifest.xml:11` 显式禁明文。不能为压低字符串计数关闭用户自有来源或本地代理。

- 宿主 release 有 release 配置时使用它，debug、clone 同样可显式选用；nightly 后一赋值指向 debug 配置。`apps/codex-runtime/build.gradle.kts:61–71` 与 `apps/antigravity-runtime/build.gradle.kts:79` 需分包核验身份。shell 非 fdroid 的 release 模板使用 debug 配置，不代表最终用户导出身份；也不能从配置名推断证书相同或不同。
- 只按文件名及文本引用核对 `apps/android/src/main/assets/jks.jks`、`apps/android/src/main/assets/pkcs12.keystore`。`docs/TODO/kiyori_architecture_refactor/05_data_backup_and_rollback.md:120–121` 将其定义为跟踪资产，`docs/TODO/kiyori_shizuku_privileged_execution_and_log_migration/index.md:139–140` 是历史描述。当前 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:31–42` 从宿主私有 files 目录核对同名旧导出文件，失败明确中止。不能用同名推断 assets 在当前用于发行、测试或实际迁移。测试用途仅认 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/WebToAppSigningMigrationTest.kt:15–27` 的迁移契约及隔离夹具。不读取、复制、删改资产，保留 `docs/doc-src/contracts/webtoapp_packaging.md:80–84` 的旧身份恢复合同。

## 5. 分阶段打磨与重构方案

以下为拟议 PR，路径均相对源码库。每行独占写入文件，其他引用只读。若同文件已被其他专题认领，合并到该文件现有工单并串行复核。工单分别对应同序号 F、V，互不要求共改构建入口。新增测试或规则已明确标记。

| 阶段与工单 | 独占文件 | 所有者、实施与收益 | 回滚条件及动作 |
| --- | --- | --- | --- |
| Phase 1 · 02 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt`、拟增 `apps/android/src/test/java/com/kiyori/platform/logging/DocumentLogContractTest.kt` | SAF owner 不变。将诊断收口到私有 recordOperation(operation, result)，经 AppLogger 只发固定事件与计数，消除双写 | 如缺必要诊断只恢复固定错误码，不恢复标识或显示名 |
| Phase 1 · 03 | `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java`、`libraries/reader/modules/book/src/main/java/me/ag2s/epublib/epub/NCXDocumentV3.java`、`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt`、拟增 `ci/test/test_android_log_payload_policy.py` | 各库原 owner 独立去掉多余输出，必需错误限常量、错误类别，库不依赖宿主日志实现。对两库可按文件拆提交 | 若解析结果变化则撤回业务差异，保留删除原文的最小补丁 |
| Phase 2 · 01 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/http/SSLHelper.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt`、`libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetHelper.kt`、拟增 `libraries/reader/app/src/test/java/io/legado/app/help/http/ReaderTransportPolicyTest.kt` | 阅读 owner 统一到平台证书与主机校验，适配器仅接受来源明确且配对的配置，Cronet 保留默认验证。保留原代理、缓存、超时与失败传播 | 有旧源不兼容则暂缓交付、记录受影响类别，保留严格策略，禁止静默切回宽松校验 |
| Phase 2 · 04 | `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt`、拟增 `libraries/reader/app/src/test/java/io/legado/app/utils/ReaderPendingIntentTest.kt` | 阅读通知 owner 保持 requestCode、action 和更新语义，普通通知在支持版本使用不可变标志；配置完成后校验 component。仅经测试证明需要系统填充的动作独立列例外 | 交互回归则单独修正该动作，禁止全局恢复可变标志 |
| Phase 2 · 05 | `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainIntentDecoder.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt`、`apps/android/src/test/java/com/kiyori/app/startup/KiyoriMainIntentDecoderTest.kt` | 纯解码函数按 action 和既有媒体、文件、文字合同验证每项类型与 URI，非法输入沿现有失败渠道明确返回，不启动新目标。保留 pendingRequests 唯一性，单项日志改为数量 | 若合法历史分享回归，按已举证的类型修正规则，保留日志最小化 |
| Phase 3 · 06 | 拟增 `ci/script/check_android_component_contract.py`、`ci/test/test_android_component_contract.py`、`ci/android_component_contract.json` | 构建维护者只消费合并 XML 及来源报告，按变体比较职责清单，避免误收紧；不改生成器与受保护组件 | 来源归属误判时该规则先转人工复核，保留差异记录 |
| Phase 3 · 07 | `apps/android/src/main/res/xml/network_security_config.xml`、拟增 `ci/test/test_android_network_policy.py` | 网络 owner 先按环回、用户来源、固定服务分类，验证后仅收紧可证明不依赖明文的范围。动态来源不能由静态域名表达时保持 XML，固定服务另由其既有请求契约约束 | 不兼容时只撤回对应域规则，停止该批推广并报告例外，禁止自动降级 |
| Phase 3 · 08 | 拟增 `ci/script/check_android_signing_roles.py`、`ci/test/test_android_signing_roles.py` | 构建与 WebToApp owner 按产物关系比较公开签名身份，仅报告相同、不同或缺证。名单明确配套、模板、测试、导出四种用途 | 配套关系错误时暂停该组合分发，纠正名单，绝不重签既有用户数据或改动迁移状态 |

## 6. 兼容性、风险与红线核对表

| 核对项 | 保留白名单和验收边界 |
| --- | --- |
| 版本及技术栈 | 保持 0.1.0 / 1、com.kiyori、既有 clone 后缀、com.ai.assistance.operit 与 com.ai.assistance.operit.terminal 命名空间。仅原生 Android Kotlin/Compose 与现有 Rust/JNI |
| 唯一事实 | KiyoriLogger、CrashReportStore、KiyoriNetworkProxyManager、GitHubAuthPreferences 和 WebToApp 签名 owner 独立，UI 不持第二状态，失败显式返回。避免从子进程新开公共日志写入器 |
| 进程及导出 | `apps/android/src/compatibility/`、Java/AIDL、JNI、native 协议、Tasker、系统 TTS 与历史路由保留。阅读不反依赖 app，Nightmare 原版 MainActivity、HarnessViewModel、执行器和命名空间保留，独立 shell 与终端不混改 |
| 数据与离线能力 | 不改持久化格式、ObjectBox 版本及 UID 备份、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`、`apps/android/libs/office-runtime-arm64`、`local.properties`、历史 work 恢复证据。Office、Ubuntu、FFmpeg、ONNX、Mihomo 与本地模型不删减 |
| 交付 | 无根 README 变更。未来若需修改先给出目标读者、变更理由、权威来源、排版验证、双语核对并同步双语。保留 `docs/TODO/history/` 原义及许可证。按工单提交独立回撤，不覆盖历史用户文件，不把静态完成写成实测通过 |

## 7. 防退化制度与自动化守卫设计

1. **清单和签名。** 06 的键取 APK 角色、variant、规范化类名及节点类型，值含 alias 目标、进程、enabled 条件、过滤器、provider authority、读写权限与保护级别。先解析占位符和资源，再对合并源归因。新增 true、权限弱化或私有服务改变需给出合同和测试。缺合并输入记缺证。08 独立比较配套包与宿主的签名关系、同一测试导出项目升级前后证书一致性，禁止输出签名材料。名单不记录任何私有参数。
2. **输入与延迟操作。** 以 JVM 合成输入覆盖 VIEW、SEND、SEND_MULTIPLE、回调优先级、空值、类型不匹配、授权组合及只读 URI。校验拒绝时 owner 未变，合法时只派发一次。对创建方追踪静态导入、扩展函数及最终 Intent，检测调用后 component 和 flags；接收方回调按原协议另验，不共用白名单。
3. **传输。** 对 HTTP 客户端构造点核对系统默认链校验、主机校验、重定向策略及代理不变。网络规则按最终资源 ID 解析明文与信任锚。证书展示的临时配置不可进入普通客户端。禁止用关键字零命中代替行为断言。
4. **日志。** 差异检查先识别 import、注释、字符串、声明与真实调用，跟踪 android.util.Log、标准流、AppLogger 到消息及异常参数。允许 owner 已处理的输出和明确的固定事件。新自由文本、路径、完整配置、Throwable 原文需阻断。仅用合成标记比对系统输出替身、应用队列替身及标准流，注入对照组必须能令断言失败。基线例外需路径、符号、归属和复核日期，不给整个兼容目录豁免。

## 8. 后续实测与 `verification_pending` 清单

以下命令均未执行。仅供获授权开发环境在相应工单与测试落地、构建输入就绪后串行运行。所有样本为隔离合成夹具，禁读个人日志和签名私料，禁止访问外部服务。以提交、产物摘要、变体与脱敏结果关联证据。

| 编号 | 状态 | 建议命令 | 验收判据 |
| --- | --- | --- | --- |
| `V35-01` | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTransportPolicyTest" --no-daemon` | 本地隔离传输夹具中受信且匹配的连接成功，链或主机不匹配明确失败，三个客户端策略一致，原代理路由不变。Cronet 设备分支另在受控设备核验 |
| `V35-02` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentLogContractTest" --no-daemon` | 合成 SAF 查询、打开、重命名保留原结果；两路捕获不含标识、显示名与异常标记 |
| `V35-03` | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_log_payload_policy` | 规则正负例通过；隔离环境另用合成书籍、模型配置核对返回值与解析结果一致，系统输出替身与标准流无标记，不能只凭规则通过结项 |
| `V35-04` | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderPendingIntentTest" --no-daemon` | API 26、31、34 以上覆盖普通、更新与必要填充动作，通知内容和控制目标正确，普通操作不可变；受控设备核对朗读、缓存、音视频通知返回 |
| `V35-05` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriMainIntentDecoderTest" --no-daemon` | 旧版与 33+ 单项、列表、文字、OAuth 和本地 HTML 合同保持，类型错误无副作用，分享日志无 URI。阅读私有转交与图片输出按原授权另验 |
| `V35-06` | verification_pending | `.\gradlew.bat :app:verifySingleDebugLauncher --no-daemon`，逐包 `apkanalyzer manifest print <apk>`，另跑 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_component_contract` | debug、clone、nightly、release、辅助 APK、shell 与样例生成包分别对账。终端及 AAR 增量逐项可解释；TTS 设置可打开、阅读权限保持、非预期调试入口为零 |
| `V35-07` | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_network_policy`，逐包 `apkanalyzer manifest print <apk>` | 回查最终 XML 和资源引用，在离线夹具对比固定服务、环回、用户来源。无未备案明文例外或调试锚混入，已有兼容场景可用 |
| `V35-08` | verification_pending | `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*WebToAppSigningMigrationTest" --no-daemon`，隔离产物逐包 `apksigner verify --verbose <apk>`，另跑 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_signing_roles` | 逐包签名有效且配对关系另获证明，模板和用户导出分账。合成旧身份可连续升级，迁移失败明确终止。缺真实对应变体则保留待验 |

### 可核验源码摘录

#### F35-01 · okHttpClient 的 TLS 配置

`libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:91-93`

```kotlin
        .sslSocketFactory(SSLHelper.unsafeSSLSocketFactory, SSLHelper.unsafeTrustManager)
        .retryOnConnectionFailure(true)
        .hostnameVerifier(SSLHelper.unsafeHostnameVerifier)
```

共享构造同时指定证书与主机名校验，修改网络 XML 无法证明两者已恢复平台策略。验收需分开确认两项校验以及原代理路由，具体来源可用性待测。

#### F35-02 · MemoryDocumentsProvider.openDocument

`apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:334-336`

```kotlin
        Log.d(TAG, "openDocument documentId=$documentId mode=$mode")
        AppLogger.d(TAG, "openDocument documentId=$documentId mode=$mode")
        val ref = parseDocumentId(documentId)
```

文档解析前两个日志入口都接收原始标识。用合成标识核对两个输出面，打开、重命名的 SAF 身份与返回值须保持兼容。

#### F35-03 · UmdReader.readSection

`libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java:129-134`

```java
                header.setTitle(UmdUtils.unicodeBytesToString(reader.readBytes(length)));
                System.out.println("文件标题:" + header.getTitle());
                break;
            case 3://作者
                header.setAuthor(UmdUtils.unicodeBytesToString(reader.readBytes(length)));
                System.out.println("作者:" + header.getAuthor());
```

标题和作者写入书头后进入标准输出。验收需同时确认解析结果不变和两类合成元数据不再输出。

#### F35-03 · MNNLlmSession.setConfig

`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt:324-328`

```kotlin
            val success = MNNLlmNative.nativeSetConfig(ptr, configJson)
            if (success) {
                Log.d(TAG, "Config set successfully: $configJson")
            } else {
                Log.e(TAG, "Failed to set config: $configJson")
```

成功和失败日志都接收整个参数。应保留 native 输入与返回语义，独立检查两条分支，不能由这段代码推断所有宿主调用均已发生。

#### F35-04 · Context.servicePendingIntent

`libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:129-134`

```kotlin
    val flags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
        FLAG_UPDATE_CURRENT or FLAG_MUTABLE
    } else {
        FLAG_UPDATE_CURRENT
    }
    return getService(this, requestCode, intent, flags)
```

服务工厂按平台版本决定可变性。验收还需逐一核对两个 Activity 重载和广播工厂的通知用途，保留必要填充行为与原 requestCode。

#### F35-05 · Intent.readSingleSharedUri

`apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainIntentDecoder.kt:266-270`

```kotlin
    return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
        getParcelableExtra(Intent.EXTRA_STREAM, Uri::class.java)
    } else {
        getParcelableExtra(Intent.EXTRA_STREAM)
    }
```

新系统读取单项时传入 URI 类型，旧分支走旧接口。应覆盖两代系统的单项、列表及文本分享，另核对消费端适用性和日志脱敏。

#### F35-06 · verifySingleDebugLauncher

`apps/android/build.gradle.kts:1371-1376`

```kotlin
        if (variant.name == "debug") {
            tasks.named<VerifySingleDebugLauncherTask>(
                "verifySingleDebugLauncher"
            ).configure {
                mergedManifest.set(
                    variant.artifacts.get(SingleArtifact.MERGED_MANIFEST)
```

这里为 debug 的启动入口检查绑定合并清单。各变体仍需按组件来源、权限和系统入口合同核对导出差异，不能据启动图标数删减入口。

#### F35-07 · base-config 的 cleartextTrafficPermitted

`apps/android/src/main/res/xml/network_security_config.xml:4-7`

```xml
    <base-config cleartextTrafficPermitted="true">
        <trust-anchors>
            <!-- 信任系统证书 -->
            <certificates src="system" />
```

宿主基础配置允许明文并声明系统证书。实际请求协议需按受控服务、用户来源与本机代理分别核验，独立壳和导出应用另外取证。

#### F35-08 · nightly 的 signingConfig

`apps/android/build.gradle.kts:595-599`

```kotlin
            if (releaseSigningConfig != null) {
                signingConfig = releaseSigningConfig
            }
            matchingFallbacks += listOf("release")
            signingConfig = signingConfigs.getByName("debug")
```

nightly 后一次赋值决定所选配置。验收应核对配套产物的公开签名身份与权限，不能从配置名称推断证书关系。

#### F35-08 · shell 的 release 签名分支

`libraries/webtoapp/shell/build.gradle.kts:84-87`

```kotlin
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            signingConfig = if (isFdroidBuild) null else signingConfigs.getByName("debug")
```

独立壳按构建条件选择签名配置。模板和用户最终导出身份分别验收，保留历史恢复合同。
