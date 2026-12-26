---
id: "27"
wave: 6
title: "全仓 R8/ProGuard Keep 精简与死依赖/传递依赖审计（增量深挖）"
category: "包体瘦身、R8 收缩与三大核心业务域深度打磨"
scope: ["settings.gradle.kts", "build.gradle.kts", "gradle/libs.versions.toml", "buildSrc/", "apps/android/", "apps/codex-runtime/", "apps/antigravity-runtime/", "libraries/", "tools/webtoapp/", "ci/script/check_android_r8.py", "ci/test/test_android_r8.py"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 4
verification_pending_items: 8
---

# 27 全仓 R8/ProGuard Keep 精简与死依赖/传递依赖审计（增量深挖）

先证明收缩后仍能从原生代码回调、读回原有项目，再精简规则。现有检查器只列 5 个原生入口类和 1 个回调接口，无法回答 QuickJS 等调用是否保留。没有证据表明普通 Release 已因此损坏。本轮可直接批准删除的第三方库和新增传递排除均为零。

导航　[范围](#1-审计目标范围前置基线与扫描方法) · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [实测](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

- 遵循两库 `AGENTS.md`、产品 `CONTEXT.md`、`docs/doc-src/dev-core/android_validation.md:51`、`docs/doc-src/contracts/webtoapp_packaging.md:55`。双方 main 基线见页首。产品路径相对 `F:\Project\Kiyori`，报告路径相对 `F:\Project\Kiyori-Reports`。只做静态审计，不增功能，未执行脚本、构建、测试、Lint、联网或设备操作。
- 已有基线覆盖范围。报告库 `10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:12` 和 `work/20261226-blueprint-e-perf-apk/blueprint.md:31`、同文件第 37 行已覆盖 C04 和宿主第 119–120 行。两条图标规则只计入文件总数，不重复开单。`work/full-audit-2026-12-26/reports/01_gradle_build_kapt_dependency.md:37` 已覆盖坐标异版、生成任务和处理器迁移。这里重新按使用者、变体、反射及传递路径分类，明确哪些暂不能动。
- 从 `settings.gradle.kts:26–60` 展开 18 个 ID。用 PowerShell 逐目录读取 17 个脚本，用 `rg --files -g '*.pro'` 和 `rg -n 'consumerProguardFiles|proguardFiles|isMinifyEnabled|isShrinkResources'` 核对接线，再查两套 TOML、源码、XML、原生查找字符串和生成输入。独立模板、上游快照与根构建分开。terminal 仅查父边。缺失的忽略输入、AAR 内嵌规则、第三方 POM、AGP 默认与最终合并结果不作缺陷或已验证事实。
- 依赖表按脚本调用点计，计入两个内联 Gecko 分支，剔除注释和 constraints，含条件声明及 BOM。reader 的 Markwon 循环算一个点，bundle 算一个点。测试列合计 debugImplementation、testImplementation、androidTestImplementation。专用列计处理器、脱糖、compileOnly、净化、重定位及 protoc 的输入。排除列只数 `exclude(group`，不含资源过滤。源码分母为各模块 src/main 下 KT、Java 文件，app 加 compatibility，nightmare 加 upstream/app 与 foxlet/foxlet 的 src/main，工坊加 upstream/app/src/main，独立壳只计 upstream/shell/src/main 自有源，借入子集另查。数字不等于编译清单、唯一制品、实包节省或运行覆盖。

## 2. 现状量化画像与热点分布

### 生效范围和所有规则来源

宿主 `apps/android/build.gradle.kts:562–599` 的 Release 显式关闭两种收缩，Debug 未开、Clone 继承 Debug。Nightly 仅代码可选，最终指定 debug 签名，库匹配 release。开关由 `apps/android/build.gradle.kts:455–456` 和 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/NightlyOptimization.kt:4–15` 决定，缺省或 false 为普通包，true 为 app-nightly-r8.apk，其他值拒绝。独立壳 `libraries/webtoapp/shell/build.gradle.kts:85–91` 的 Release 两者皆开，`libraries/webtoapp/build.gradle.kts:69–76` 经 preBuild 同步 APK 为资产，宿主普通构建也可能触发此链。Codex Release 关闭两者，见 `apps/codex-runtime/build.gradle.kts:68`。Antigravity 在 `apps/antigravity-runtime/build.gradle.kts:104` 禁用 Release 变体。

按行首 `^-`、`^-keep`、`^-dontwarn` 计指令、保留族和警告抑制，保留族含属性与名字。8 个同名 consumer 文件中 7 个由根构建直接接线，另有 reader 的 3 个异名文件。10 个消费者文件合计 133 条指令，82 条保留族、37 条 dontwarn。实际生效受合并与匹配影响。

| 文件与入口 | 指令／保留族／dontwarn | 审校结论 |
| --- | --- | --- |
| `apps/android/proguard-rules.pro:24–128` | 52／25／27 | 去掉已覆盖两项剩 50 条。27 项抑制内有 18 个包级双星 |
| `libraries/mnn/consumer-rules.pro:4–11`，`libraries/mnn/build.gradle.kts:18` | 2／2／0 | native 保名允许裁掉不可达成员，另保留 MNN public API。第 69 行的模块自用规则未随 consumer 导出 |
| `libraries/llama/consumer-rules.pro`、`libraries/mmd/consumer-rules.pro`、`libraries/fbx/consumer-rules.pro`、`libraries/reader/modules/book/consumer-rules.pro` | 共 0／0／0 | 前两项及 book 零字节，fbx 仅空行。接线分别在 `libraries/llama/build.gradle.kts:16`、`libraries/mmd/build.gradle.kts:16`、`libraries/fbx/build.gradle.kts:16`、`libraries/reader/modules/book/build.gradle.kts:19` |
| `libraries/nightmare/consumer-rules.pro:2–9`，`libraries/nightmare/build.gradle.kts:40` | 8／8／0 | JsRuntime、内部类、JsException、QnnRunner、NPU、NativeBridge 和全局 native 描述符保护。保留原协议 |
| `libraries/nightmare/foxlet/foxlet/consumer-rules.pro:2` | 1／1／0，另计 | `libraries/nightmare/build.gradle.kts:57–58` 借入源码资源，未把 Foxlet 作为独立 Gradle 工程引入。外层第 8 行保护 NativeBridge，有用的重复 |
| `libraries/reader/modules/rhino/consumer-rules.pro:24–54`，`libraries/reader/modules/rhino/build.gradle.kts:18` | 22／1／21 | 一个复合保留式排除 ast、xml、commonjs、optimizer、serialize，余下 Rhino 全成员。排除只影响该表达式。engine、beans、script 和 18 个 dynalink 类的抑制须按实际 Rhino 版复核 |
| `libraries/reader/app/proguard-rules.pro:28–137` | 45／40／5 | 由 `libraries/reader/app/build.gradle.kts:51` 与以下两项共同向宿主导出 |
| `libraries/reader/app/cronet-proguard-rules.pro:14–231` | 55／30／11 | 含超出 Chromium 包的全局假定及匹配，见下文 |
| `libraries/reader/app/proguard-manga-engine.pro:1–3` | 1／1／0 | 注释称仅 full，当前实际是 defaultConfig 无条件挂载，ONNX 由 `libraries/reader/app/build.gradle.kts:308` 直引。保持 JNI 元数据 |
| `libraries/webtoapp/upstream/shell/proguard-rules.pro:21–272`、`libraries/webtoapp/upstream/app/src/godot/godot-proguard.pro:1` | 111／84／24 加 1／1／0，另计 | 独立壳专用。组件、属性、枚举、Parcelable、JS、Kotlin、协程、模型、Room、Gson、网络、Coil、Gecko、凭据、压缩、Node、FCM、Cronet、ServiceLoader 与 Godot 须留在模板边界 |

**宿主逐段结论。**

- `apps/android/proguard-rules.pro:1–22` 纯注释。第 24–39 行保留 Shizuku 与 Shower。Manifest 的 `apps/android/src/main/AndroidManifest.xml:269` 仍引用 ShizukuProvider，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/agent/ShowerBinderReceiver.kt:39` 使用 IShowerService.Stub。第 32–39 行 8 项指向 5 个旧名称，3 对 class/interface。查 apps、libraries、tools 的 KT、Java、AIDL 未见这些声明，当前 `apps/android/src/main/java/com/kiyori/runtime/tools/system/shell/DebuggerShellExecutor.kt:236` 使用另一接口 IShizukuService。先对生成物、外部 jar 和旧协议，禁止凭此删兼容入口。第 42 行 CREATOR 只保成员，第 47 行针对 JS 反射目标，均保留。
- `apps/android/proguard-rules.pro:49–86` 有 SVG、AWT、ImageIO、XML、Saxon、Batik、OSGi、XZ、POI、PDFBox、FontBox 与 SevenZ。AWT 的 3 个子包被第 55 行覆盖。对照 `apps/android/src/main/java/com/kiyori/ui/common/icons/LogoLoader.kt:75` 的 SVG.getFromInputStream、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedArchive.kt:151` 的 SevenZFile.builder 及 `apps/android/build.gradle.kts:1572` 的显式 XZ，不能把这些整包都认作可选。第 88–97 行 5 个特定类已有能力探测或平台分支说明，沿用 `docs/doc-src/dev-core/android_validation.md:78–82` 的复核约束。第 99–107 行 XMLBeans、GIF、BlockHound 分开查，XMLBeans 在 `apps/android/build.gradle.kts:1732` 显式存在。dontwarn 不会提供缺失实现。
- `apps/android/proguard-rules.pro:108–116` 保留 MPVLib、MPVNode 及内部类、NativeNoReplaceCommit，参见 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/standard/NativeNoReplaceCommit.kt:13` 的 renameNoReplace。第 122–128 行保留 Sherpa、两处 runtime 路径 Native 模式和全局含 native 方法的类。实际 `apps/android/src/main/java/com/kiyori/platform/search/KiyoriNativeSearch.kt:6` 与 `apps/android/src/main/java/com/kiyori/platform/ai/KiyoriResponsesCore.kt:13` 位于 platform，两条 runtime 模式不能证明保护了它们。全局规则易遮住旧路径漂移，先列入精确校验再讨论收窄。

**阅读侧逐段结论。** `libraries/reader/app/proguard-rules.pro:28–71` 包括 Signature、注解、JsExtensions、实体、翻译和 JS 返回类型。第 61–66 行的旧 repository 名单应对照现有包。`libraries/reader/app/src/main/java/io/legado/app/data/repository/translation/GoogleTranslateClient.kt:32` 读取 GoogleTranslateResponse，实际包多一层 translation，第 42–46 行两类均已有 @Keep。此处是旧规则漂移，不能断言反序列化已损坏。第 74–84 行涉及 CommonMark、Hutool、OkHttp、Okio、JSONPath，单星只覆盖当前包。第 87–105 行 LiveData、SafeIterableMap、Toolbar 私有成员要复核调用点，TreeDocumentFile 在 `libraries/reader/app/src/main/java/io/legado/app/utils/FileDocExtensions.kt:65` 确有 Class.forName。第 107–128 行 XPath 实现、重定位 jsoup、JSpecify、Media3、ReturnData、Cronet 不宜整体删除。`libraries/reader/app/src/main/java/io/legado/app/help/exoplayer/ExoPlayerHelper.kt:139` 的字段反射已注释，`libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetHelper.kt:112` 仍按名取字段。第 132–137 行 Throwable 全局保名与成员允许改名、management 抑制和 Ktor debug 应以异常名消费和服务启停为准。

`libraries/reader/app/cronet-proguard-rules.pro:14–76` 覆盖 Parcelable、枚举、线程检查、反射及内联；第 81–110 行有日志、标识字符串和非空/无副作用假定；第 117–163 行保留版本、Provider、注解和兼容分支；第 167 行设置 protobuf Android 假定；第 174–198 行涉及 JNI、lite 字段和 Stats；第 204–231 行面向 AndroidX Keep、jni_zero 和任意 native 方法。与宿主、MNN、nightmare 有交集，但保名、保活、参数类型三种语义不可互换。

### 逐模块依赖和使用面

列“主／工程／文件／平台”中后三项是主声明的子集。每行一个脚本。按主声明数前三位为 reader、app、webtoapp，共 294 个点。两条内联 Gecko 分别见 `libraries/webtoapp/build.gradle.kts:140`、`libraries/webtoapp/shell/build.gradle.kts:466`。表内“候选”仅指可进入对照实验。

| 模块与文件 | KT/Java | 主／工程／文件／平台 | 测试／专用／排除 | 使用、未引用候选与传递边界 |
| --- | ---: | --- | --- | --- |
| :app · `apps/android/build.gradle.kts:1483` | 2672 | 121／12／6／1 | 26／6／25 | 直接用 OkHttp、Coil 2、Gson 等。第 1691 行 okhttp-sse、第 1607 行 hnswlib-utils 先查二进制、插件和扩展。`apps/android/src/main/java/com/kiyori/platform/util/vector/VectorIndexManager.kt:3–5` 使用 core |
| :dragonbones · `libraries/dragonbones/build.gradle.kts:59` | 3 | 9／0／0／1 | 1／0／0 | Compose 有消费，AppCompat 无显式匹配。反向风险是 `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesController.kt:13` 使用协程，仅靠间接来源时不可盲减 |
| :terminal · `settings.gradle.kts:45` | 未读 | 未读 | 未读 | `apps/android/build.gradle.kts:1488` 仅父工程引用，内部规则、直接与传递图未知，不判零 |
| :mnn · `libraries/mnn/build.gradle.kts:95` | 10 | 2／0／0／0 | 3／0／0 | core-ktx、AppCompat 候选，必须保留回调及 kotlin.Pair |
| :llama · `libraries/llama/build.gradle.kts:61` | 3 | 2／0／0／0 | 3／0／0 | 同两项候选，onToken 独立守卫 |
| :mmd · `libraries/mmd/build.gradle.kts:60` | 4 | 2／0／0／0 | 3／0／0 | 同两项候选，`libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdNative.kt:11` 原生入口保留 |
| :fbx · `libraries/fbx/build.gradle.kts:60` | 4 | 2／0／0／0 | 3／0／0 | 同两项候选，`libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxNative.kt:11` 原生入口保留 |
| :showerclient · `libraries/shower/build.gradle.kts:33` | 14 | 3／0／0／0 | 0／0／0 | `libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerVideoRenderer.kt:11` 用 core.graphics，另有 35 行协程导入，保留 Android 调度与 IPC |
| :quickjs · `libraries/quickjs/build.gradle.kts:55` | 4 | 1／0／0／0 | 0／0／0 | serialization-json 为候选。`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/KiyoriQuickJsEngine.kt:11–13` 等共 5 行 org.json 导入，JNI 回调不可删 |
| :reader · `libraries/reader/app/build.gradle.kts:188` | 1971 | 129／2／2／2 | 8／5／1 | 脚本、图像、Cronet 与渲染重定位均有外部入口。第 199、305 行重复请求协程 Android |
| :reader:book · `libraries/reader/modules/book/build.gradle.kts:36` | 78 | 1／0／0／0 | 0／0／0 | 8 行 annotation，例 `libraries/reader/modules/book/src/main/java/me/ag2s/base/ThrowableUtils.java:3`，无明确删项 |
| :reader:rhino · `libraries/reader/modules/rhino/build.gradle.kts:38` | 35 | 4／0／0／0 | 0／0／0 | Rhino 以 api 暴露。collection、协程有导入，OkHttp 是脚本允许类型，不能因缺导入删 |
| :nightmare · `libraries/nightmare/build.gradle.kts:108` | 251 | 12／0／0／1 | 8／0／0 | ONNX 与宿主同坐标，不能据此删库自身依赖。保留原版与 Foxlet 资源、JNI、测试隔离 |
| :webtoapp · `libraries/webtoapp/build.gradle.kts:78` | 875 | 44／0／0／3 | 9／4／0 | 第 10 行 isFdroidBuild 固定 false。Cronet 为 compileOnly，运行期依赖宿主图。protoDefinitions 非运行库 |
| :webtoapp:shell · `libraries/webtoapp/shell/build.gradle.kts:414` | 5 自有 | 36／0／0／2 | 0／0／3 | 另取第 100、209、267、478 行共享源子集。普通分支与 fdroid 条件分开查，含独立 Cronet、Godot，禁止用宿主替代 |
| :agent-runtime-contract · `libraries/agent-runtime-contract/build.gradle.kts:35` | 7 | 1／0／0／0 | 0／0／0 | core-ktx 候选。Parcel、AIDL、org.json 属平台边界，三端同验 |
| :codex-runtime · `apps/codex-runtime/build.gradle.kts:119` | 8 | 4／1／0／0 | 1／0／0 | core-ktx 候选。保留 contract 和协程，另有第 92 行本地二进制输入 |
| :antigravity-runtime · `apps/antigravity-runtime/build.gradle.kts:121` | 10 | 2／1／0／0 | 2／0／0 | 23 行协程导入，org.json 测试依赖不算生产副本。核对 coroutines-android 到 core 的传递边 |
| 17 个可读脚本 | 分域计数 | 375／16／8／10 | 67／15／29 | 无解析图，不把调用点当作运行包数量 |

**多套库。** 下表按上述源根的 KT、Java 中行首 import 前缀计行，含别名和通配，不计全限定调用、服务注册、反射与生成物。工坊、壳和 nightmare 是源输入观察值。未列的模块在所查 Gson、kotlinx.serialization、OkHttp、Cronet、Ktor、Coil、Glide、Timber、SLF4J 前缀均为 0。Android 平台 JSON 与日志另列，不折算依赖体积。

| 范围 | org.json／Gson／kotlinx.serialization | okhttp3／org.chromium.net／io.ktor | coil／coil3／com.bumptech.glide | timber／org.slf4j／android.util.Log 前缀 |
| --- | --- | --- | --- | --- |
| app | 525／78／454 | 369／0／0 | 88／0／0 | 0／0／13 |
| reader | 18／94／38 | 167／18／23 | 0／127／80 | 3／0／8 |
| webtoapp | 59／192／0 | 133／6／0 | 49／0／0 | 0／0／6 |
| shell 自有源 | 0／0／0 | 0／0／0 | 2／0／0 | 0／0／0 |
| nightmare | 43／0／0 | 0／0／0 | 0／0／0 | 0／0／34 |

- JSON。另有 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:70` 使用 Hjson，`apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt:8` 使用 Gson，`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:87` 使用 kotlinx。协议、偏好、Room 和插件格式分别做往返验证，不统一更换。
- HTTP。`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:99` 的 NanoHTTPD 与 `libraries/reader/app/src/main/java/io/legado/app/web/KtorServer.kt:8` 的 CIO 属服务端。工坊 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/CronetForwarder.kt:9` 使用 Cronet，对照 `libraries/webtoapp/build.gradle.kts:142`、`libraries/reader/app/build.gradle.kts:240` 和 `libraries/webtoapp/shell/build.gradle.kts:188`、同脚本第 468 行。壳有 Java 依赖但排除相应 so，导出另有 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt:2676` 的运行库选择。不可跨 APK 判断重复。
- 图片。宿主和工坊请求 Coil 2，后者 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:54` 有 VideoFrameDecoder。阅读 `libraries/reader/app/src/main/java/io/legado/app/App.kt:13` 使用 Coil 3，`libraries/reader/app/src/main/java/io/legado/app/help/glide/LegadoGlideModule.kt:19–39` 用 Glide KSP、replace 与 prepend。核对 Glide okhttp3-integration 的自动注册与自有加载器顺序后再判断是否冗余。
- 日志。宿主 `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:27` 保持唯一日志所有者，阅读 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/components/ioscurl/IosCurlPageStack.kt:41` 有 Timber。`apps/android/build.gradle.kts:1736–1737` 的 SLF4J API、simple 和 `libraries/reader/app/build.gradle.kts:235` 的 API 须看 ServiceLoader、三方字节码与版本选择。零导入不能证明无提供者需求。

### 传递排除决策与检查器边界

1. 现有 29 个 group 排除点中，宿主的 21 个是三条 UI 边各排 7 组，见 `apps/android/build.gradle.kts:1741–1757`、第 1789–1796 行。工坊入口第 1496–1498 行排除原始 bcpkix，另有第 1808–1817 行 PDFBox 旧 BC 三件套与净化来源。保持现状，核查绕行路径。壳的 3 项仅限 `libraries/webtoapp/shell/build.gradle.kts:24–28` 的条件。资源排除不代表从解析图移除类。
2. 阅读在 `libraries/reader/app/build.gradle.kts:261–273` 对 tables 关闭传递，对四个 Markwon 节点应用同一处排除，保留 `build.gradle.kts:41–58` 变换。另有非传递 readerParserInputs、第 232 行重定位结果。禁止为合并 jsoup 或 CommonMark 而去除隔离。第 276–277 行 Hutool 为书源动态访问，`libraries/reader/modules/rhino/src/main/java/com/script/rhino/ReaderScriptClassPolicy.kt:27–48` 明列允许名。规则不可放宽此授权。
3. 新增排除预审仅限实际解析出的冗余边。优先检查 Glide 集成到 OkHttp、工坊 DNS-over-HTTPS 到 OkHttp 的次级请求。若与 reader 第 239 行、工坊第 116 行的直接提供者在所有目标图均为同一变体且约束等价，通常只减少请求，**不做排除**。若发现另一条 Markwon 路径引回未隔离 commonmark，或工坊其他边带回原始 bcpkix，才在该具体父边按 group 和 module 排除，重验转换与净化结果。无该路径则关单。宿主第 1473–1480 行的 JVM OkHttp 替换、Guava 双约束和壳独立 BC 保留。
4. `ci/script/check_android_r8.py:24–64` 列出 14+2+5+1+6 个静态 native 和 2 个 Observer 方法。第 72–152 行校验 L8、Compose 追加段、原始 ID 与完整正文摘要，第 155–179 行拒绝重复条目、主 DEX 缺失，遇匹配 release 标记即返回，只证明存在匹配。第 182–212 行用未反混淆 smali 核对类、唯一描述符与 flags。第 215–225 行接收三项参数。已有 `ci/test/test_android_r8.py:73–116` 跨块、多 DEX、歧义与回调负例。未在工作流中检出直接调用此脚本的文字。独立入口不是签名、全部分片、JS 名称、Gson 或真机的验收。

## 3. 制度性与根因诊断

稳定契约跨越了脚本和模块。原生代码持有字符串，库配置多以 native 声明为中心，CI 只检查一组已知符号。导入上游源码没有同步继承应用规则，而宿主可能误把独立壳的保护算给自己。相反，阅读库导出的规则会影响宿主共用类型。缺少以“最终 APK、调用者、符号或字段、保留依据、反例测试”为单位的复核，导致放宽一个包与遗漏一个回调可同时发生。

依赖维护亦然。可见的版本目录记录请求，源代码导入看不见 ServiceLoader、JNI、资产、约束和处理器。直接边重复、选中同一制品、真正打入两套类是三种不同事实。按调用点削减只能证明声明更少，最终效果要看解析图、合并资源与配对制品。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F27-01` | P1 | `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:299`、`libraries/llama/src/main/cpp/llama_jni_stub.cpp:1156`、`libraries/mnn/src/main/cpp/mnnllmnative.cpp:183` | 按名回调和 Pair 访问器不在现有 DEX 清单内。优化后若丢失，可能阻断脚本创建、流式生成或历史处理 | 只从声明侧审查 JNI | 中 | 需兼容设计 |
| `F27-02` | P1 | `libraries/webtoapp/upstream/app/src/main/cpp/node_bridge.cpp:125`、`libraries/webtoapp/build.gradle.kts:34` | 工坊源码进入宿主，独立壳回调规则不随之传递，存在 Node 输出中断风险 | 上游应用规则与嵌入边界脱节 | 中 | 需兼容设计 |
| `F27-03` | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/converter/Converters.kt:201`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/WebApp.kt:265` | 持久化字段依赖 Gson 反射，宿主缺少对应显式字段规则。跨收缩构建可能将旧值视作缺省 | 存储键稳定性未随构建验收 | 高 | 需兼容设计 |
| `F27-04` | P2 | `apps/android/proguard-rules.pro:55`、`apps/android/proguard-rules.pro:74`、`apps/android/proguard-rules.pro:86` | 双星抑制覆盖直接用到的库，影响缺类诊断。未证实缺失 | 可选分支缺少按类依据 | 中 | 需兼容设计 |
| `F27-05` | P2 | `apps/android/proguard-rules.pro:32`、`libraries/reader/app/proguard-rules.pro:61`、`libraries/reader/app/cronet-proguard-rules.pro:230` | 旧名称、局部反射与跨库规则混合，难判断真实保留原因 | 规则未随包迁移和 consumer 合并复核 | 中 | 需兼容设计 |
| `F27-06` | P2 | `libraries/reader/gradle/libs.versions.toml:284`、`libraries/reader/app/build.gradle.kts:199`、`libraries/reader/app/build.gradle.kts:305` | 同一 implementation 内 bundle 已含 coroutines-android 又单列一次，增加维护成本 | bundle 展开缺重复检测 | 低 | 否 |
| `F27-07` | P2 | `libraries/quickjs/build.gradle.kts:56`、`libraries/agent-runtime-contract/build.gradle.kts:35`、`apps/android/build.gradle.kts:1691` | 小库与宿主有缺少直接消费证据的声明，另有代码靠传递图获得类型。只看导入会误删或掩盖隐式依赖 | 缺少逐变体消费证明 | 中 | 需兼容设计 |

### F27-01 反向调用是另一组契约

`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/KiyoriQuickJsEngine.kt:24` 创建 dispatcher，第 137–141 行才是按名字和参数数目反射 JS 目标。`apps/android/proguard-rules.pro:47` 覆盖的是后者。更早的 JNI 查找在 `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:298–312` 从实际对象取 onCall，找不到便中止创建。实现位于 `libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeHostDispatcher.kt:21`，接口在 `libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt:42`。保留 native 方法和其参数类型不等于保留回调成员。

`libraries/llama/src/main/java/com/ai/assistance/llama/LlamaNative.kt:80–81` 与 `libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt:78–79` 构成接口及匿名实现，C++ 查找失败返回 JNI_FALSE。MNN 已有 public 保护，`libraries/mnn/src/main/cpp/mnnllmnative.cpp:611`、同文件第 846、1351 行仍应校验 onToken、onAudioData。第 183–185 行另按名找 kotlin.Pair、getFirst、getSecond，泛型被擦除后不能只查 List。对照 `apps/android/src/main/java/com/kiyori/platform/anima/AnimaGenerationBridge.kt:9–11` 已有注解与配对测试。第三方规则可能补足保护，未读取优化 DEX 前不判实崩。

### F27-02 独立壳的规则不能保护宿主

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeBridge.kt:8–12` 定义普通 onOutput，第 99 行包装对象，第 112 行把它以 Any? 交给 nativeStartNode。C++ 第 124–134 行查找失败时清除异常，只有 mid 有值才投递。上游应用 `libraries/webtoapp/upstream/app/proguard-rules.pro:267` 和独立壳 `libraries/webtoapp/upstream/shell/proguard-rules.pro:250` 都有明确保护。实际工坊 `libraries/webtoapp/build.gradle.kts:24–41` 通过 generated/main 接入且无 consumer 声明，`tools/webtoapp/integration.py:271` 适配源码，校验上游文件不等同于导入其规则。须在宿主和独立模板分别验证。

### F27-03 配置可被成功读取却出现不同值

WebViewConfig 的 javaScriptEnabled、domStorageEnabled、allowFileAccess 等字段使用默认命名。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/converter/Converters.kt:120–155` 将默认对象转树，按键合并，再反序列化。旧键与优化后键不同可能触发默认补齐，即使没有解析异常也不能证明一致。`libraries/webtoapp/upstream/shell/proguard-rules.pro:129–135` 在壳内固定字段及构造器，不能推断宿主同样固定。应比较旧项目副本的非默认值、嵌套结构和导出内容，禁止改变已有缺省语义或回写原库。

## 5. 分阶段打磨与重构方案

以下都是后续工单。每行独占所列路径，跨项复用检查结果，其他工单不得再编辑该行文件。与 01 的同文件任务串行交接，只保留一个合并负责人。新路径为拟建，原始上游、生成目录与锁文件只读。

### Phase 1（低风险快赢）

| 工单及归属 | 独占文件 | 实施、收益与回滚 |
| --- | --- | --- |
| A · 验证维护者，F27-01 至 03 | `ci/script/check_android_r8.py`、`ci/test/test_android_r8.py` | 扩展 check_class，增加具体实例方法与接口实现校验，配对流程不变。先用基线收集缺失，再阻断未解释差异。回退新增校验时暂停收窄，保留原 30 个方法门禁 |
| B · 阅读构建维护者，F27-06 | `libraries/reader/app/build.gradle.kts` | 在相同配置展开 bundle，确认无专属属性后仅撤第 305 行重复请求。保留 bundle 和 Android Dispatcher，依赖选择或测试改变即恢复该行 |
| C · 依赖治理维护者，F27-04 至 07 | 新增 `ci/script/check_android_dependency_usage.py`、`ci/test/test_android_dependency_usage.py` | 校验声明、证据与例外，初期只报已有项，拒绝新增无依据的例外。误报回退新增规则，保留人工审查 |

### Phase 2（核心治本）

| 工单及归属 | 独占文件 | 实施、收益与回滚 |
| --- | --- | --- |
| D · 原生库维护者，F27-01、07 | `libraries/quickjs/build.gradle.kts`、新增 `libraries/quickjs/consumer-rules.pro`、`libraries/llama/consumer-rules.pro`、`libraries/mnn/consumer-rules.pro` | QuickJS 接 consumer，按实际缺口固定 dispatcher、接口和 onCall。llama 精确保留 GenerationCallback 与实现的 onToken，MNN 单独核验 Pair 的类名与两个 getter。先补规则再独立试撤 serialization 声明。失败逐步还原该库规则与依赖 |
| E · 工坊构建维护者，F27-02、03 | `tools/webtoapp/configure_build.py`、`libraries/webtoapp/build.gradle.kts`、新增 `libraries/webtoapp/consumer-rules.pro`、`ci/test/test_webtoapp_build_adapter.py` | 生成源与生成结果同步加 consumer。只保留 NodeJniOutputBridge.onOutput(String,boolean) 及实际需要的构造入口。以 WebViewConfig 为首项固定反射字段、构造器、枚举和闭包中的持久化类型。失败整体撤接线并停止发放候选，不向壳引入宿主 |
| F · 兼容规则维护者，F27-04、05 | `apps/android/proguard-rules.pro`、`libraries/reader/app/proguard-rules.pro`、`libraries/reader/app/proguard-manga-engine.pro` | 一次处理一个规则簇，先重叠 AWT，再无匹配旧名，最后按字节码审查警告。修正 ONNX 注释保留规则。共享包和全局 native 最后评估，保留 Cronet、脚本边界。出现新诊断或行为变化即恢复该簇 |

### Phase 3（长尾清债）

| 工单及归属 | 独占文件 | 实施、收益与回滚 |
| --- | --- | --- |
| G · 平台库维护者，F27-07 | `libraries/agent-runtime-contract/build.gradle.kts`、`apps/codex-runtime/build.gradle.kts`、`libraries/dragonbones/build.gradle.kts`、`libraries/mnn/build.gradle.kts`、`libraries/llama/build.gradle.kts`、`libraries/mmd/build.gradle.kts`、`libraries/fbx/build.gradle.kts` | 按模块、每次一条候选边试减。先验 XML、Manifest、资源、KTX、测试及生成 AIDL。若消费者实际需要间接类型，明确依赖归属后再试；否则恢复原声明 |
| H · 宿主构建维护者，F27-07 | `apps/android/build.gradle.kts` | 分别追 okhttp-sse、hnswlib-utils 的字节码、插件、服务发现、传递方与实包。仅证据充分时移除一条。无独立收益或存在契约疑点则留原状，禁止改版本和 blanket exclude |

## 6. 兼容性、风险与红线核对表

| 保护域 | 白名单与失败处置 |
| --- | --- |
| 身份和平台 | 自有版本 0.1.0 / 1、com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、Clone 后缀、签名和 BuildConfig.OPERIT_MARKET_COMPAT_VERSION 不变。保留原生 Kotlin/Compose 和现有 Rust/JNI，身份不符即停止 |
| 状态与进程 | UI、AI、适配器只委托原 owner。保留 KiyoriLogger、原网络代理、项目存储与生成会话。reader 不反依赖 app，nightmare 原版 MainActivity、HarnessViewModel、执行器和命名空间不变，shell 独立，terminal 仅父 gitlink。禁止额外回退掩盖失败 |
| 兼容和数据 | 不改 `apps/android/src/compatibility/java/`、`apps/android/src/compatibility/aidl/`、JNI、原生协议、历史路由、`.operit/config.json`、备份键及数据库格式。ObjectBox 5.4.2、`apps/android/objectbox-models/default.json` 及 `apps/android/objectbox-models/default.json.bak` 保留。仅隔离副本回读，不清库不改 UID |
| 运行输入与文档 | 保留 `apps/android/libs/office-runtime-arm64`、本地 AAR、Office、Ubuntu、FFmpeg、ONNX、Mihomo、mpv、模型、16 KB 对齐、`local.properties`、`work/`。不切强联网。不改 README.md、README.en.md、`docs/TODO/history/` 和许可；若另有根文档任务先履行五项说明与双语核对 |

## 7. 防退化制度与自动化守卫设计

1. A 在现有 audit 内追加 `check_instance(owner, name, descriptor, flags)`。固定类名才直接按原名查。允许改名的匿名实现通过同一份已验证 mapping 定位候选，再读原始 DEX，核实实现的方法名与描述符，不能用反混淆视图掩盖重命名。接口存在但实现被裁、回调变静态、参数顺序变化、Pair getter 消失均为负例。JS 按公开名和参数数目单独校验，允许合法不同参数数目。
2. E 用隔离的旧版 JSON 与 Room 副本建测试，故意选择与默认值相反的布尔值、非空嵌套项和非首个枚举。对照普通、优化与独立模板的字段和值，预期相等才通过。注入键名变化须失败，禁止以成功构造对象代替校验。生成脚本再生后要求 consumer 接线仍在，模板独立且不包含宿主类。
3. C 从 settings 映射和根、阅读目录展开别名、bundle 及条件。按模块、配置、GA、属性、变体、约束和排除集比较，无法解析的 DSL 标人工复核。对新增 dontwarn 双星、全包 keep、全图排除要求责任人、调用点、证据、复核触发条件。将 Hutool 动态调用、Glide KSP、Guava 约束、SLF4J 服务、壳独立副本作正例，将重复 Android 协程请求和未解释的跨包抑制作负例。只生成候选，不自动删库。
4. 将静态检查接入既有 Android 检查范围，依赖或规则变动触发独立 Nightly 配对任务。保留现有映射校验、生成来源和签名检查。只归档摘要、计数与脱敏差异，不上传 mapping 正文、日志、真实项目和凭据。

## 8. 后续实测与 `verification_pending` 清单

以下八项均未执行。后续仅在获授权且 gitlink、项目 .venv、固定输入和工具链齐备的隔离检出中串行执行。新增测试须先落地。比较同一基线、同一开关、同一 ABI 的前后候选，普通与优化包分开记录。每步检查退出码，不取历史产物补缺。

| 编号 | 状态 | 建议命令与操作 | 通过条件 |
| --- | --- | --- | --- |
| `V27-01` | verification_pending | `.\gradlew.bat :buildSrc:test --tests "*NightlyOptimizationTest" --no-daemon`，`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_r8 ci.test.test_android_dependency_usage ci.test.test_webtoapp_build_adapter` | 缺省、真、假、非法开关符合合同；映射、回调、重复请求、再生成各正反例通过 |
| `V27-02` | verification_pending | `.\gradlew.bat :app:assembleNightly "-Pkiyori.nightly.r8=true" --no-daemon --console=plain`，随后 `.\.venv\Scripts\python.exe -B ci/script/check_android_r8.py --apk build/android/app/outputs/apk/nightly/app-nightly-r8.apk --mapping build/android/app/outputs/mapping/nightly/mapping.txt --apkanalyzer (Get-Command apkanalyzer.bat).Source` | 原有 28+2 项与新增调用契约齐全。记录 APK 摘要、映射 ID、缺类和 Compose 诊断；另按安装合同核签名 |
| `V27-03` | verification_pending | `apkanalyzer.bat dex code --class com.ai.assistance.operit.core.tools.javascript.QuickJsNativeHostDispatcher build/android/app/outputs/apk/nightly/app-nightly-r8.apk`，对 NodeJniOutputBridge、Pair 和实际回调实现按相应类名复核。授权设备先 `adb devices -l`，再用隔离包和本地样本走脚本、llama、MNN、Node | onCall、onToken、onAudioData、onOutput、Pair 两个 getter 的描述符准确；收到约定输出，停止、取消、重启无异常。仅列设备不算通过 |
| `V27-04` | verification_pending | `.\gradlew.bat :webtoapp:testDebugUnitTest :webtoapp:shell:assembleRelease :webtoapp:syncShellTemplate`，再对同签名隔离样本进行普通写入、优化读取、优化写入、普通读取及导出安装 | 第 7 节字段逐项一致，含缺省、嵌套和枚举。模板哈希与生成资产相符、无宿主类型，API23 壳和宿主分开验收 |
| `V27-05` | verification_pending | `.\gradlew.bat :app:dependencies --configuration nightlyRuntimeClasspath`，再用 `.\gradlew.bat :app:dependencyInsight --configuration nightlyRuntimeClasspath --dependency okhttp`，依次替换为 hnswlib、slf4j、glide、commonmark、bcprov、bcpkix、cronet、coil。各可读模块先用 `.\gradlew.bat :reader:resolvableConfigurations` 的对应模块入口确认配置，再查编译、运行、测试和壳 release 图 | 逐边记录请求、选中原因、变体、引入者和资源。无原件重入、无服务丢失、无跨壳排除或测试变体污染。terminal 只核父图 |
| `V27-06` | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest :nightmare:testDebugUnitTest :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest`，`.\gradlew.bat :quickjs:assembleDebug :agent-runtime-contract:assembleDebug :dragonbones:assembleDebug :mnn:assembleDebug :llama:assembleDebug :mmd:assembleDebug :fbx:assembleDebug` | 每次只改一边，区分 NO-SOURCE 与通过。比较合并 Manifest、资源、AIDL、服务文件、处理器结果及下游消费，协程 Main 调度和 IPC 另在设备验证 |
| `V27-07` | verification_pending | `javap -p -c -classpath <已解析的对应制品> org.apache.commons.compress.compressors.CompressorStreamFactory`，同法查可选分支。每次只移开一个抑制簇或添加单符号 `-whyareyoukeeping` 诊断，重跑 V27-02 | 对照合并 configuration、seeds、usage、mapping 与诊断，记录每个缺类调用方、探测和实际路径。SVG、SevenZ、办公、阅读 JS、翻译、Cronet、图像和 Binder 配对样例无回退才可合并 |
| `V27-08` | verification_pending | 存好当次摘要后 `.\gradlew.bat :app:assembleNightly --no-daemon --console=plain`，最后 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，`Get-FileHash build/android/app/outputs/apk/debug/app-debug.apk` | 普通 Nightly 名称和任务图恢复；分别对比相同模式 APK 的 DEX、资源、签名、离线载荷和对齐。无可重复收益只记录声明清理，不报告减包值 |

### 可核验源码摘录

#### F27-01 · QuickJS 的 onCall 方法查找

`libraries/quickjs/src/main/cpp/quickjs_jni.cpp:298-303`

```cpp
        jclass host_bridge_class = env->GetObjectClass(host_bridge);
        on_call_method_ = env->GetMethodID(
            host_bridge_class,
            "onCall",
            "(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;"
        );
```

创建引擎时从实际对象查找回调。优化后要在实现类上核对名称与两个字符串参数、字符串返回值，仅检查 native 声明无法覆盖这条路径。

#### F27-02 · Node 的 onOutput 查找

`libraries/webtoapp/upstream/app/src/main/cpp/node_bridge.cpp:124-126`

```cpp
                        jclass cls = env->GetObjectClass(g_callback_ref);
                        jmethodID mid = env->GetMethodID(cls, "onOutput", "(Ljava/lang/String;Z)V");
                        if (env->ExceptionCheck()) {
```

输出路径依赖实际对象的字符串、布尔双参回调。上游只作证据，须分别在宿主及独立壳的优化产物中核验签名和回调到达。

#### F27-02 · 工坊 main 源集

`libraries/webtoapp/build.gradle.kts:34-36`

```kotlin
    sourceSets.getByName("main") {
        manifest.srcFile(layout.buildDirectory.file("generated/main/AndroidManifest.xml").get().asFile)
        kotlin.directories += layout.buildDirectory.dir("generated/main/java").get().asFile.absolutePath
```

此处接入生成的 Manifest 和 Kotlin 源。宿主合并规则是否含回调保护须另核，不能从上游应用或独立壳的配置直接推断。

#### F27-03 · Converters.toWebViewConfig

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/converter/Converters.kt:204-205`

```kotlin
    fun toWebViewConfig(value: String): WebViewConfig {
        val config = fromJsonOrDefault(value, WebViewConfig())
```

旧项目中的配置走带缺省对象的读端，验收需选有非默认值的只读副本。

#### F27-03 · fromJsonOrDefault 的 mergeMissingDefaults

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/converter/Converters.kt:124-128`

```kotlin
                val defaultJson = defaultJsonCache.getOrPut(clazz) {
                    gson.toJsonTree(default)
                }
                val merged = mergeMissingDefaults(defaultJson, parsed)
                gson.fromJson(merged, clazz) ?: default
```

默认键来自序列化后的对象树。读取未抛异常仍需逐字段比较旧键、嵌套值及导出结果，当前片段无法证明已发生键名漂移。

#### F27-04 · java.awt 的 dontwarn 覆盖范围

`apps/android/proguard-rules.pro:55-58`

```proguard
-dontwarn java.awt.**
-dontwarn java.awt.color.**
-dontwarn java.awt.geom.**
-dontwarn java.awt.image.**
```

父包的递归抑制已覆盖下方三个子包，单撤子项无法恢复诊断。按实际调用和可选分支逐类核对，不能据此认定缺类。

#### F27-05 · 翻译响应的 keep 名单

`libraries/reader/app/proguard-rules.pro:61-63`

```proguard
-keep class io.legado.app.data.repository.GoogleTranslateResponse{*;}
-keep class io.legado.app.data.repository.GoogleSentence{*;}
-keep class io.legado.app.data.repository.GoogleSpell{*;}
```

规则按完整类名列举。与 `libraries/reader/app/src/main/java/io/legado/app/data/repository/translation/GoogleTranslateClient.kt:1-1` 的 translation 包对照，先核实际匹配，再审查保留原因。

#### F27-05 · GoogleTranslateResponse 与 GoogleSentence 的 Keep 注解

`libraries/reader/app/src/main/java/io/legado/app/data/repository/translation/GoogleTranslateClient.kt:42-46`

```kotlin
@Keep
private data class GoogleTranslateResponse(val sentences: List<GoogleSentence>?)

@Keep
private data class GoogleSentence(val trans: String?)
```

两种类型有独立的注解保护，旧名单与当前包名不一致不能单独证明解析失败。以合并规则、压缩产物和翻译样本交叉核实。

#### F27-06 · bundles.coroutines

`libraries/reader/gradle/libs.versions.toml:283-284`

```toml
[bundles]
coroutines = ["kotlinx-coroutines-core", "kotlinx-coroutines-android"]
```

协程组合已含 Android 别名。对照下面两次同配置声明判断重复请求，产物体积仍须另测。

#### F27-06 · readerLibs.bundles.coroutines

`libraries/reader/app/build.gradle.kts:199-199`

```kotlin
    implementation(readerLibs.bundles.coroutines)
```

阅读模块通过组合引入 core 和 Android，调整时保留组合及主线程调度能力。

#### F27-06 · readerLibs.kotlinx.coroutines.android

`libraries/reader/app/build.gradle.kts:305-305`

```kotlin
    implementation(readerLibs.kotlinx.coroutines.android)
```

同一 implementation 又单列 Android。核对配置、变体和依赖解析结果一致后才可判定能否撤单列项。

#### F27-07 · QuickJS 的 libs.kotlinx.serialization

`libraries/quickjs/build.gradle.kts:55-57`

```kotlin
dependencies {
    implementation(libs.kotlinx.serialization)
}
```

该声明提供逐变体消费核查的起点。还要检查生成代码、二进制依赖及传递消费者，保留 JNI 回调验证，不能凭导入数认定可删。

#### F27-07 · 宿主的 libs.okhttp.sse

`apps/android/build.gradle.kts:1690-1692`

```kotlin
    implementation(libs.okhttp)
    implementation(libs.okhttp.sse)
    implementation(libs.jsoup)
```

宿主分别声明基础库与 SSE 模块。检查扩展、服务发现和实际打包依赖后再评价单条边，基础库的使用不能直接证明 SSE 的消费情况。
