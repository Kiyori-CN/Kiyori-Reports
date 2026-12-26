---
id: "34"
wave: 7
title: "空安全崩溃隐患、日期 Locale 与单调时钟陷阱全仓审计（增量深挖）"
category: "剩余产品业务域深度体检与健壮性/安全审计"
scope: ["apps/android", "apps/antigravity-runtime", "apps/codex-runtime", "libraries", "extensions", "buildSrc", "tools", "ci", ".agents", "*.gradle.kts"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 4
verification_pending_items: 9
---

# 34 空安全崩溃隐患、日期 Locale 与单调时钟陷阱全仓审计（增量深挖）

[范围](#1-审计目标范围前置基线与扫描方法) · [数量与行号](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [施工](#5-分阶段打磨与重构方案) · [守卫](#7-防退化制度与自动化守卫设计)

## 1. 审计目标、范围、前置基线与扫描方法

优先处理会让维护、排程、导入和代理启动做出错误决定的分支。9 条发现均为静态控制流或有条件的行为风险，没有直接证据支持 P0。completed 仅指本篇只读审计。未改产品、运行脚本、构建、测试、Lint、联网、安装或投稿。

已读两库 `AGENTS.md`、产品 `CONTEXT.md`、报告库入口及下列原件。报告库 `INDEX.md:58–64` 指向 `10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md` 的 E3-ROB-SEC 与 `work/20261226-blueprint-e-perf-apk/blueprint.md` §3.1–3.2。该批观察于 `68fc7760d3534b1aef3dce568ac951cba609ddd8`，覆盖主应用 SandboxFileSystemTools、JsTools、DeepSeekHarnessAdapter、UnifiedMarketBrowseViewModel、ConnectedServicePages，以及 STT 空捕获与组件暴露。上述文件纳入新分母，旧结论不计为新发现。E1 性能与 E2 包体不重评。与本轮 21–25、32 交叉处仅审计计时来源或失败分类，不认领数据库迁移、连接池或语音调度。

在产品根按 `git ls-tree -r --name-only HEAD` 取全部跟踪的 `.kt`、`.java`、`.kts`。按 `git grep -I -n -o -E -e <表达式> HEAD -- '*.kt' '*.java' '*.kts'` 分列取非重叠词法命中。JVM 语言之外另查同名日期与时间桥，JS 布尔双否定、Rust 和 C++ 的索引语义不套用 Kotlin 判据。终端仅见父仓 gitlink。未展开二进制、未跟踪或生成树，不推断缺失本地输入为产品问题。路径均相对产品仓，报告库路径另标。

**读数方法。** N 为双叹号，G 为点调用的无参 getOrThrow，I 为疑似方括号访问或 get、elementAt、charAt，J 为 JSON 构造、解码、取嵌套对象或数组等入口，D 为 SimpleDateFormat 构造，W 为直接墙钟调用，另列 B 方法引用。检查 I 应证明索引属于同一次快照，J 应追到形状校验、异常转译及写入点。词法命中包括注释、嵌入语言、Map、数组声明、原子变量 get、JSON 输出及非 JSON 的同名 API。无接收者调用、别名、跨行、嵌套泛型、其他自定义解析器和间接注入可能漏检。没有运行类型解析或声称逐项证明安全。精确模式按 N、G、I、J、D、W、B 顺序如下。

```text
!!
\.[[:blank:]]*getOrThrow[[:blank:]]*\([[:blank:]]*\)
[][:alnum:]_)!][[:blank:]]*\[|\.(get|elementAt|charAt)[[:blank:]]*\(
\b(JSONObject|JSONArray|JSONTokener|parseToJsonElement|decodeFromString|decodeFromStream|fromJson|fromJsonArray|fromJsonObject|jsonPath\.parse|parseString|readTree|readValue|getJSONObject|getJSONArray)(<[^()]*>)?[[:blank:]]*\(
\bSimpleDateFormat[[:blank:]]*\(
\bSystem\.currentTimeMillis[[:blank:]]*\([[:blank:]]*\)
\bSystem::currentTimeMillis\b
```

## 2. 现状量化画像与热点分布

全仓 8,548 个文件中 4,476 个至少一类命中。先按路径段 test、tests、androidTest、testFixtures 分离测试，再按主应用包、阅读模块、WebToApp 上游目录与仓库二级目录拆域。apps/android 主包以外的残余输入、上游快照、模板、构建和示例均留在分母。非测试路径不等于已打入 APK。每格为文件数/词法出现次数，同一文件可跨列。

| 域 | 文件 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 测试/android | 1262 | 250/1304 | 17/52 | 443/2612 | 209/2707 | 1/1 | 16/35 | 0/0 |
| 测试/antigravity-runtime | 4 | 1/5 | 0/0 | 3/18 | 0/0 | 0/0 | 0/0 | 0/0 |
| 测试/buildSrc | 13 | 2/2 | 0/0 | 11/25 | 0/0 | 0/0 | 0/0 | 0/0 |
| 测试/codex-runtime | 2 | 0/0 | 0/0 | 1/1 | 0/0 | 0/0 | 0/0 | 0/0 |
| 测试/legado_md3 | 3 | 0/0 | 0/0 | 1/3 | 0/0 | 0/0 | 0/0 | 0/0 |
| 测试/nightmare | 206 | 83/511 | 0/0 | 124/1071 | 18/161 | 0/0 | 5/14 | 0/0 |
| 测试/reader | 485 | 91/383 | 3/3 | 161/772 | 28/62 | 0/0 | 3/7 | 0/0 |
| 测试/shower | 6 | 0/0 | 0/0 | 5/24 | 0/0 | 0/0 | 0/0 | 0/0 |
| 测试/webtoapp | 454 | 103/329 | 5/13 | 158/823 | 50/150 | 0/0 | 21/51 | 0/0 |
| 构建与其他 | 33 | 0/0 | 0/0 | 27/226 | 0/0 | 0/0 | 0/0 | 0/0 |
| app/app | 96 | 6/7 | 2/6 | 29/126 | 1/1 | 3/8 | 4/41 | 0/0 |
| app/capability | 28 | 0/0 | 0/0 | 11/41 | 1/4 | 0/0 | 0/0 | 1/1 |
| app/compatibility | 215 | 6/15 | 0/0 | 76/894 | 41/270 | 6/14 | 38/135 | 0/0 |
| app/data | 185 | 6/15 | 1/4 | 108/1820 | 55/269 | 5/5 | 34/141 | 12/12 |
| app/design | 33 | 3/3 | 0/0 | 8/109 | 1/3 | 0/0 | 2/5 | 0/0 |
| app/integration | 82 | 6/12 | 4/7 | 29/227 | 10/152 | 0/0 | 9/35 | 10/11 |
| app/platform | 224 | 9/13 | 4/8 | 113/831 | 43/268 | 3/8 | 26/91 | 9/9 |
| app/ui | 136 | 4/9 | 0/0 | 54/725 | 5/22 | 2/2 | 4/8 | 0/0 |
| apps/android | 23 | 0/0 | 0/0 | 7/57 | 0/0 | 0/0 | 0/0 | 0/0 |
| apps/antigravity-runtime | 11 | 0/0 | 0/0 | 4/27 | 1/2 | 0/0 | 2/4 | 1/1 |
| apps/codex-runtime | 9 | 0/0 | 0/0 | 3/7 | 1/1 | 0/0 | 0/0 | 1/1 |
| extensions/apktool | 14 | 0/0 | 0/0 | 11/122 | 6/48 | 0/0 | 0/0 | 0/0 |
| feature/about | 3 | 0/0 | 0/0 | 1/2 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/agreement | 1 | 0/0 | 0/0 | 1/4 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/anime | 39 | 2/4 | 0/0 | 19/159 | 18/160 | 0/0 | 4/17 | 0/0 |
| feature/assistant | 6 | 0/0 | 0/0 | 3/26 | 0/0 | 0/0 | 1/1 | 0/0 |
| feature/bilibili | 12 | 6/11 | 0/0 | 3/7 | 0/0 | 1/1 | 0/0 | 0/0 |
| feature/browser | 54 | 1/1 | 0/0 | 17/66 | 5/10 | 5/5 | 2/4 | 0/0 |
| feature/camera | 9 | 0/0 | 0/0 | 4/63 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/chat | 240 | 21/55 | 2/2 | 133/1204 | 12/23 | 9/13 | 9/15 | 0/0 |
| feature/demo | 10 | 0/0 | 0/0 | 1/2 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/documents | 104 | 8/20 | 0/0 | 62/481 | 12/66 | 1/1 | 3/4 | 0/0 |
| feature/extensions | 73 | 2/10 | 8/20 | 22/123 | 3/3 | 1/4 | 3/3 | 0/0 |
| feature/files | 67 | 0/0 | 0/0 | 26/144 | 2/2 | 5/6 | 8/14 | 0/0 |
| feature/floating | 33 | 2/2 | 0/0 | 8/34 | 0/0 | 0/0 | 6/24 | 0/0 |
| feature/github | 3 | 0/0 | 1/4 | 0/0 | 0/0 | 0/0 | 1/2 | 0/0 |
| feature/help | 1 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/knowledge | 22 | 3/22 | 0/0 | 14/148 | 0/0 | 4/4 | 0/0 | 0/0 |
| feature/permissions | 3 | 0/0 | 0/0 | 1/13 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/player | 24 | 0/0 | 0/0 | 3/5 | 0/0 | 2/2 | 0/0 | 0/0 |
| feature/reading | 4 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/recovery | 1 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/scanner | 5 | 0/0 | 0/0 | 3/17 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/settings | 86 | 4/10 | 3/8 | 30/214 | 5/10 | 6/11 | 4/5 | 0/0 |
| feature/startup | 3 | 0/0 | 0/0 | 1/9 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/token | 7 | 1/2 | 0/0 | 3/12 | 1/1 | 0/0 | 0/0 | 0/0 |
| feature/toolbox | 146 | 17/33 | 2/2 | 85/792 | 16/75 | 12/20 | 20/64 | 0/0 |
| feature/widgets | 4 | 0/0 | 0/0 | 1/26 | 0/0 | 0/0 | 0/0 | 0/0 |
| feature/workflows | 9 | 0/0 | 0/0 | 4/58 | 1/5 | 4/12 | 2/8 | 0/0 |
| libraries/agent-runtime-contract | 8 | 0/0 | 0/0 | 3/8 | 4/41 | 0/0 | 0/0 | 1/3 |
| libraries/dragonbones | 4 | 1/1 | 0/0 | 3/7 | 0/0 | 0/0 | 1/2 | 0/0 |
| libraries/fbx | 5 | 0/0 | 0/0 | 2/30 | 2/4 | 0/0 | 0/0 | 0/0 |
| libraries/llama | 4 | 0/0 | 0/0 | 1/2 | 0/0 | 0/0 | 0/0 | 0/0 |
| libraries/mmd | 5 | 1/2 | 0/0 | 2/16 | 0/0 | 0/0 | 0/0 | 0/0 |
| libraries/mnn | 11 | 1/3 | 0/0 | 3/4 | 1/2 | 0/0 | 0/0 | 0/0 |
| libraries/nightmare | 255 | 26/69 | 1/1 | 219/5195 | 39/319 | 6/6 | 26/118 | 0/0 |
| libraries/quickjs | 5 | 1/2 | 0/0 | 5/25 | 3/4 | 0/0 | 0/0 | 0/0 |
| libraries/scene | 4 | 0/0 | 0/0 | 3/71 | 0/0 | 0/0 | 2/4 | 0/0 |
| libraries/shower | 15 | 0/0 | 0/0 | 8/41 | 1/13 | 0/0 | 0/0 | 0/0 |
| libraries/webtoapp | 34 | 3/3 | 0/0 | 11/85 | 3/43 | 1/1 | 2/9 | 0/0 |
| reader/app | 1997 | 105/296 | 71/125 | 693/4729 | 179/400 | 16/24 | 174/382 | 0/0 |
| reader/book | 79 | 0/0 | 0/0 | 35/334 | 0/0 | 1/2 | 1/2 | 0/0 |
| reader/rhino | 36 | 2/2 | 0/0 | 15/39 | 0/0 | 0/0 | 0/0 | 0/0 |
| runtime/anima | 1 | 0/0 | 0/0 | 1/1 | 0/0 | 0/0 | 0/0 | 0/0 |
| runtime/api | 185 | 7/8 | 1/1 | 96/697 | 63/463 | 3/3 | 15/32 | 2/2 |
| runtime/application | 2 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 1/1 | 0/0 |
| runtime/avatar | 35 | 0/0 | 0/0 | 15/162 | 1/11 | 0/0 | 0/0 | 0/0 |
| runtime/browser | 99 | 6/39 | 0/0 | 56/553 | 25/224 | 3/5 | 12/73 | 0/0 |
| runtime/chat | 10 | 1/1 | 0/0 | 6/35 | 0/0 | 0/0 | 2/4 | 0/0 |
| runtime/config | 5 | 0/0 | 0/0 | 3/26 | 0/0 | 0/0 | 0/0 | 0/0 |
| runtime/engines | 20 | 2/2 | 4/11 | 17/132 | 11/151 | 0/0 | 2/3 | 5/6 |
| runtime/extensions | 57 | 2/2 | 2/2 | 31/479 | 14/101 | 0/0 | 3/22 | 0/0 |
| runtime/imagegeneration | 1 | 0/0 | 0/0 | 1/6 | 0/0 | 0/0 | 0/0 | 0/0 |
| runtime/imageprocessing | 1 | 0/0 | 0/0 | 1/18 | 0/0 | 0/0 | 0/0 | 0/0 |
| runtime/performance | 6 | 1/1 | 0/0 | 4/123 | 2/18 | 1/1 | 3/3 | 0/0 |
| runtime/player | 52 | 4/5 | 0/0 | 27/133 | 24/224 | 1/1 | 12/18 | 0/0 |
| runtime/subpack | 3 | 1/2 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| runtime/tools | 201 | 23/93 | 3/13 | 120/1202 | 46/453 | 7/13 | 26/63 | 1/1 |
| runtime/workflows | 3 | 0/0 | 0/0 | 2/75 | 1/5 | 1/1 | 2/7 | 0/0 |
| runtime/workspace | 6 | 0/0 | 0/0 | 2/6 | 0/0 | 0/0 | 0/0 | 0/0 |
| tools/ffmpegkit_native_build | 1 | 0/0 | 0/0 | 1/2 | 0/0 | 1/1 | 0/0 | 0/0 |
| tools/legado_md3 | 6 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| tools/local_image_generation | 1 | 0/0 | 0/0 | 0/0 | 1/2 | 0/0 | 0/0 | 0/0 |
| tools/mihomo_parent_launcher | 1 | 0/0 | 0/0 | 1/11 | 0/0 | 0/0 | 0/0 | 0/0 |
| tools/shower | 30 | 0/0 | 0/0 | 13/196 | 2/14 | 1/1 | 2/7 | 0/0 |
| webtoapp/app | 861 | 73/202 | 1/1 | 425/3890 | 122/364 | 28/34 | 111/298 | 3/3 |
| webtoapp/shell | 6 | 0/0 | 0/0 | 2/13 | 0/0 | 0/0 | 0/0 | 0/0 |
| 测试小计 | 2435 | 530/2534 | 25/68 | 907/5349 | 305/3080 | 1/1 | 45/107 | 0/0 |
| 其余路径小计 | 6113 | 367/977 | 110/215 | 2752/27167 | 784/4251 | 139/209 | 579/1669 | 46/50 |
| 总计 | 8548 | 897/3511 | 135/283 | 3659/32516 | 1089/7331 | 140/210 | 624/1776 | 46/50 |

### 热点与反证

- 强解包按数量看，`apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt:56` 起有 221 次，属于测试。非测试中新查到 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:1706` 的 modelError 等共 27 次，`libraries/reader/app/src/main/java/io/legado/app/utils/FileDocExtensions.kt:31` 的 FileDoc 等共 21 次。上游文件为来源定位，不能把计数等同最终变体中的风险。另见 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPageExecutionSupport.kt:362–364` 的 JS 双否定与 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorSyntaxHighlighter.kt:233–234` 的同一正则同一局部输入复查，均不按未保护 NPE 报告。
- G 以外层边界判定。`apps/android/src/main/java/com/kiyori/platform/util/WaifuStreamUpdates.kt:162–175` 是 ChannelResult，检查 isSuccess 才 getOrThrow，关闭时另查 exceptionOrNull。I 的 537 次文件峰值来自 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:45` 起，包含非数组场景。J 在 `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:237` 起命中 129 次，含 JSONObject 构造，按数量直接改为 opt 系列会掩盖必填字段缺失。第 4 节选取有实际失效分支的输入链。
- D 共 210 次。按构造起始行向后最多五行、首个右括号前参数分组，R 为 Locale.ROOT 16，U 为 Locale.US 54，D 为 Locale.getDefault 117，L 为其他显式 Locale 常量 3，V 为变量或配置对象 15，N 为无显式 Locale 5。这 5 个未显式传入 Locale 的位置全部在阅读模块，见 `libraries/reader/app/src/main/java/io/legado/app/help/CrashHandler.kt:152` 的 format、`libraries/reader/app/src/main/java/io/legado/app/utils/LogUtils.kt:28` 的 logTimeFormat 与同文件 110 行 sdf、`libraries/reader/app/src/main/java/io/legado/app/utils/StringUtils.kt:81` 与 94 行 convertFormat。应逐个区分日志文件名、日期转换和本地呈现。次数峰值 `apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt:136` 起 8 次，用于模板时间文本，排程的真正解析点另见 F34-01。
- W 共 1,776 次。同一源码行忽略大小写，按优先级标 T（deadline、timeout、time_out、timedout，72），C（cache、ttl、expir、stale、fresh、validuntil，81），E（调用邻接加减或大小比较，或含 duration、elapsed、latency、耗时、计时，243），O（其他，1,380）。仅作排查索引，O 仍含先赋值再运算，C 含纯元数据，E 含合法绝对目标时间差。B 另有 50 次。峰值 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:630` 起含 leg 等 57 次，`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:311` 起 37 次，后者 430–474 行多处启动耗时仅影响诊断。不能据此推断启动耗时或超时率。
- 非 JVM 桥独立复核。`extensions/message_insert/src/shared.ts:651`、652、668、718 的 4 个构造都在局部使用系统 locale 形成文本，对应 `extensions/message_insert/dist/shared.js:465`、466、480、514。源和分发物不双计。`extensions/java_bridge.ts:144` 与 `extensions/java_bridge.js:100` 为同一取时示例，`apps/android/src/androidTest/js/runtime/javascript/bridge_contract/basic_syntax.js:75` 和 `apps/android/src/androidTest/js/runtime/javascript/bridge_edges/bridge_edges.js:262–263` 是测试与断言文本。其余同名 Python 字符串见 `ci/script/check_architecture_boundaries.py:9042–9057`、`ci/test/test_architecture_boundaries.py:3593–3594` 和 `tools/nightmare_mobile/ui_adaptation.py:911`，不并入运行期。

<details>
<summary>展开 4,476 个文件的全部命中行。列内重复行号代表同一行多次命中，D、W 后缀见上文。</summary>

**测试/android · 660 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/androidTest/java/com/kiyori/app/ai/shell/KiyoriHomePagerGestureAndroidTest.kt` | – | – | 105,110,111 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/crash/CrashReportStoreAndroidTest.kt` | – | – | 93 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/IntRangeSerializerAndroidTest.kt` | – | – | – | 14,19 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/LocalDateTimeSerializerAndroidTest.kt` | – | – | – | 16,23 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/SerializerAndroidTest.kt` | – | – | – | 26,30,40,45,55,62,69 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/SerializerRoundTripAndroidTest.kt` | – | – | – | 16,21,26 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/stream/HotStreamAndroidTest.kt` | – | – | 47,159,178,185,217,251 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/stream/plugins/StreamJsonPluginTest.kt` | – | – | 25,26,28,29,31,32,44,45,46,58,59,70,81,95,96,108,109,129,130,141 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/stream/plugins/StreamMarkdownPluginTest.kt` | – | – | 26,27,30,31,34,35,50,51,54,55,58,59,72,73,75,76,78,79,103,104,107,108,109,110,113,114,233,234,237,238,241,242,245,246,252,261,262,265,266,269,270,276,285,286,289,290,290,293,294,316,317,322,324,351,352,355,356,359,360,386,387,390,391,394,395,410,411,414,415,418,419,441,442,477,478,511,576,577,580,581,584,585,594,596,609,618,626,628,631,636 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/stream/StreamKmpGraphTest.kt` | – | – | 166,488,524,525,549,550,572,585,605,606 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/stream/StreamRealTimeSplitTest.kt` | – | – | – | – | – | 85O,93O,105O,113O,182O,189O,200O | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/stream/StreamSplitByTest.kt` | – | – | 49,50,53,54,57,58,85,86,89,90,93,94,121,122,125,126,153,190,194,221,223,246,247,248,249,250,251 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/streamnative/NativeMarkdownSplitterAndroidTest.kt` | – | – | 90,91,337,338 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/StructuredAssistantContentParserAndroidTest.kt` | – | – | 23,24 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/UriSerializerAndroidTest.kt` | – | – | – | 16,23 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/UriSerializerNullAndroidTest.kt` | – | – | – | 18 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/platform/util/UriSerializerSchemeAndroidTest.kt` | – | – | – | 15,20 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIProviderToolCallIdentityAndroidTest.kt` | – | – | – | 46 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesPayloadAdapterAndroidTest.kt` | – | – | – | 28,36,57,65,70,81,88,90,91,97,98,103,109,110,117,125,127,128,137,138,142,142,149,152,154,158,159,166,178,180,183,190,194,196,202,208,216,217,226,227,232,241,253,258 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesStreamStateAndroidTest.kt` | 83 | – | – | 23,28,35,41,50,55,60,61,70,82,82,83,91,94,101 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesToolProjectionAndroidTest.kt` | – | – | 213,213,251 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesToolSearchCompilerAndroidTest.kt` | – | – | – | 16,30,31,34,40,57,63,65,66 | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeServiceAndroidTest.kt` | – | – | 121,122,123,123,163,173,209,215,222,325,477,488,522,668,671,673,673,674 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/runtime/player/runtime/PlayerRuntimeServiceAndroidTest.kt` | – | – | 230,236,236 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/runtime/workflows/WorkflowExecutorAndroidTest.kt` | – | – | 67,68,125,126,127 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/ui/common/displays/JLatexMathCompatibilityAndroidTest.kt` | – | – | 25,26,57 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/ui/common/markdown/MarkdownNestedBlockAndroidTest.kt` | – | – | 84,85,86 | – | – | – | – |
| `apps/android/src/androidTest/java/com/kiyori/ui/common/markdown/MarkdownPlainTextRendererAndroidTest.kt` | – | – | 27 | – | – | – | – |
| `apps/android/src/main/assets/templates/android/app/src/androidTest/java/com/java/myapplication/ExampleInstrumentedTest.kt` | – | – | 14 | – | – | – | – |
| `apps/android/src/main/assets/templates/android/app/src/test/java/com/java/myapplication/ExampleUnitTest.kt` | – | – | 10 | – | – | – | – |
| `apps/android/src/main/assets/templates/java/src/test/java/com/kiyori/app/CalculatorTest.java` | – | – | 56,59 | – | – | – | – |
| `apps/android/src/test/java/com/ai/assistance/operit/api/chat/EnhancedAIServicePureLogicTest.kt` | 159,163 | – | 150,152,153,154,155,155,163 | – | – | – | – |
| `apps/android/src/test/java/com/ai/assistance/operit/api/chat/llmprovider/ProviderRetryRollbackTest.kt` | – | – | 58,80 | – | – | – | – |
| `apps/android/src/test/java/com/ai/assistance/operit/data/db/JdbcSQLiteDriver.kt` | – | – | 21 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriAccountInputDialogTest.kt` | 98,171,176 | – | 46,98,100,114,125,127,171,171,176 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriApplicationSettingsLocalizationTest.kt` | – | – | 147,163,164,165,166,167,172,173,174,175,203,317,329 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriDataCleanupTest.kt` | 59,62,63 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriFileSearchSelectionTest.kt` | – | – | 25 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriFileStorageTest.kt` | – | – | 104,104 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriSettingsRebuildTest.kt` | 127,127 | – | 309,313,317,321,325 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriShellStateTest.kt` | – | – | 96,642 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriVoiceAndLogCenterTest.kt` | 88,94 | – | 59,63,67,71,75,258 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/ai/shell/MinusOneQuickToolsNavigationTest.kt` | 26,45 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/KiyoriSettingsRouterLifecycleTest.kt` | 40,54,92,93 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/shell/KiyoriAiDrawerHostContractTest.kt` | – | – | 40,40 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/shell/KiyoriMiniAppSettingsNavigationTest.kt` | 37,37,79 | – | 94,95,97,97,97,97,97,97,97,97 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/startup/KiyoriExternalIntentActivityTest.kt` | – | – | 32,46,55,62,78 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/app/startup/KiyoriHomeShortcutNavigationTest.kt` | 25,26,26 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/capability/engines/DelegationBoundaryTest.kt` | – | 72,73 | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/capability/engines/ProductionRegistrationMatrixTest.kt` | – | – | 53 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt` | 151,240 | – | 218,231,240,289,294,340,341,342 | 327,328 | – | 48O | – |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaDiagnosticsTest.kt` | – | – | – | 14,23,24,30,44,58,67,78,87,93,112,122,124,128,133,145 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaExtraStepsTest.kt` | 60,61,92,100,107 | – | 38 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaHaremDirectoryTest.kt` | 93 | – | – | 40 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaModelManifestTest.kt` | 13,21,38 | – | – | 50,60,61,63,64,65,66,69,70,71,72 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaModelRepositoryTest.kt` | 146 | – | 133,134,136,188,208 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaModelStoreTest.kt` | 28,62,81,89,105,115 | – | – | 94 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaOutputSettingsTest.kt` | 58 | – | 64,174,177,179,187,188,193,208 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaResultStoreTest.kt` | 52,74,89,90,163 | – | 63,77,98,132 | 26,35,47,95 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaWorkspacePresetTest.kt` | – | – | – | 36,48 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/api/MarketSessionCacheTest.kt` | – | – | 12,13,15,24,26,30,38,41,46,47,50 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/audit/ConversationAuditArchiveSerializationTest.kt` | – | – | – | 124 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/audit/ConversationAuditExportFileTest.kt` | 21,34,41,51 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/audit/ConversationAuditExternalShareRedactorTest.kt` | – | – | 36,36 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/audit/ConversationAuditMarkdownRendererTest.kt` | – | – | 167,173,174,175,202 | 136,210,216,293 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/audit/ConversationAuditPayloadStreamingTest.kt` | – | – | 36 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/audit/ConversationAuditProviderRequestRecorderTest.kt` | – | – | 79,80,81,83,84,85,87,89,89,91,92,92,95,95,98,99,102,105,106,107 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/audit/ConversationAuditSavedOutputTest.kt` | – | – | – | 12 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/db/AppDatabaseSingletonTest.kt` | – | – | 78,81,83,84,87 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/engines/CodexQuotaRepositoryTest.kt` | 128,128,129,129,138,138,155,158,158,158,164,164,165,165,255,275 | – | 48,48,130,140,145,146,158,167,194,218 | 61,73,152 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/engines/MessageTargetOwnershipTest.kt` | 190 | – | 41,41 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/engines/RunJournalCrashAndMigrationTest.kt` | – | – | 43,43 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/engines/StagedWorkspaceWriteStoreTest.kt` | 81 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/engines/WorkspaceTextLineEndingsAndQaFixesTest.kt` | – | 145,155,178,188,201,214,432,438 | 252,254 | 277,284,291,306,313,320,327,403,414,414,414,418,423,458,557,578,590,601 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageCatalogTest.kt` | – | – | 70 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageFlexibleCanvasTest.kt` | – | – | – | 34 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageLogSummaryTest.kt` | – | – | – | 15,32 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageModelDownloadTest.kt` | – | – | 78,78 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageModelTransferTest.kt` | – | – | 23 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/imageprocessing/ImageRenderEnginePixelTest.kt` | – | – | 210,218,220,221,222 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/imageprocessing/RealSrModelsTest.kt` | – | – | 59,60,63 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/mcp/McpConfigurationFileTest.kt` | 16,26,35 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/mcp/McpPluginConfigParserTest.kt` | – | – | 26 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/mcp/McpPluginFilesTest.kt` | 28,48 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/mcp/McpPluginRuntimeIdentityTest.kt` | 11,38,42 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/mcp/plugins/MCPBridgeClientTest.kt` | 88,109,111,119,130,139,154,173 | – | 113,113,156 | 46,46,48,53,56,67,78,78,83,85,88,97,107,109,111,119,130,139,149,149,150,154,156,167,183,185,185,185,188,196,218,229,243,244,246,247,247,248,249,249,253,254 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/mcp/plugins/MCPBridgeConnectionTest.kt` | – | – | 66,121 | 35,36,40,50,51,56,57,65,66,68,72,74,91,105,120,121,126,140,150,155,179 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/mcp/plugins/MCPBridgeFailureTest.kt` | – | – | – | 10,10,11,15,31 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/model/MemoryCognitivePolicyTest.kt` | 102,102 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/model/MemoryDiaryPolicyTest.kt` | 15 | – | 32,33,34 | – | 15U | – | – |
| `apps/android/src/test/java/com/kiyori/data/model/MemoryExportCompatibilityTest.kt` | – | – | – | 13,22 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/model/MemoryObjectBoxCompatibilityTest.kt` | 60 | – | 41,48 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/model/MemoryRepositoryCompatibilityTest.kt` | – | – | 53,82,83,108,111,113,115,195,196,198,199,200,201 | 124 | – | 206O | – |
| `apps/android/src/test/java/com/kiyori/data/model/ObjectBoxModelIdentityTest.kt` | 20,29,35,43,82 | – | 26,27,28,32,33,34,38,39,40,41,46,47,48,67,71,72,75,76,92,97,97,97,99,106,113,113,113 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/model/ProviderUsagePersistenceTest.kt` | 86,127 | – | – | 33,39,294 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/ArchivePasswordVaultTest.kt` | – | – | 37,37 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/CharacterCardDefaultsMigrationTest.kt` | – | – | 19,20,20,21,23,31,31,36,36 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/EnvPreferencesBatchTest.kt` | – | – | 23,24,25,29,33,40,41,42 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/FileManagerFolderSortTest.kt` | 21 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/FileManagerHomeLayoutTest.kt` | – | – | – | 34,40,41,63,68,71,91 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/FileManagerPreferencesTest.kt` | – | – | 98,99,100,101,102,103 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/MinusOneQuickToolsPreferencesTest.kt` | – | – | 99,109,112,130,131,135,138 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/ModelConfigManagerConsistencyTest.kt` | 64,76,89,103,122,182,184,193,285,286 | – | 190,353 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/ModelConfigSummariesFlowTest.kt` | 44 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/SettingsSearchHistoryStoreTest.kt` | – | – | 72,75 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/SpeechProfilesIntegrationTest.kt` | – | – | – | 112 | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/preferences/ThemeApplicationScopeTest.kt` | – | – | 18,18,19 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/repository/ChatHistoryManagerHardeningTest.kt` | 109,338 | – | 123,328,329,337,338 | 165 | – | 78E | – |
| `apps/android/src/test/java/com/kiyori/data/repository/MemoryRepositoryHardeningTest.kt` | – | – | 87,88 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/repository/MemoryRetrievalScorerTest.kt` | – | – | 25,25 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/data/repository/MemoryWriteAtomicityAndGovernanceTest.kt` | – | – | 393,394,424,425,441,442 | – | – | 122O | – |
| `apps/android/src/test/java/com/kiyori/data/repository/WorkflowRepositoryListTest.kt` | – | 20,30 | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/design/theme/KiyoriGlobalAppearanceEngineTest.kt` | – | – | 98,102 | 88 | – | – | – |
| `apps/android/src/test/java/com/kiyori/design/theme/KiyoriThemePackSafetyAndConsumersTest.kt` | 76,88,95,127,127,141,192,193,233,234,285,288,337,421,462,474,484,494 | – | 640,641,642,643,644,645 | – | – | 344O,348E,357E | – |
| `apps/android/src/test/java/com/kiyori/feature/about/screens/OpenSourceLicensesTest.kt` | – | – | 41 | 35 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/agreement/screens/KiyoriAgreementReadinessTest.kt` | – | – | 39,39,87,88 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeBangumiAccountTest.kt` | 34,36,68,71,81 | – | 24,25 | 33,52,69 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeBundledRulesTest.kt` | – | – | 32,33,40,47,47,50,58 | 12,13,16,35,66 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeDownloadAdPolicyTest.kt` | 13,13 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeEpisodeAndCastTest.kt` | 14 | – | 17 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeHlsBridgeTest.kt` | – | – | 27,30,30 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeLibraryParityTest.kt` | – | – | – | 88,96,97,98,111,125 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeLiveRuleProbeTest.kt` | 55 | – | – | 25,26,27,33,39,44,58,60,62,79 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimePlayerParityTest.kt` | – | – | – | 17,20,31,31 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeRepositoryCommitTest.kt` | 54,68 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeRuleEngineTest.kt` | 358,374 | – | 44,45,47,48,48,91,97,118,118,119,119,120,120,196,201,201,203,203,208,208,208,221,222,228,235,235,258,331,332,412 | 42,47,48,58,60,63,75,80,113,114,123,231,233,250,251,251,267,276,292,293,304,305,313,315,319,344,358,364,366,366,371,374,379,379,380,380 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeScreenTest.kt` | 130,228,284,290,306,349,376,469,487,488,489,489,692,725,734,757,761,761,763,779,780,853,903,931,934,1161,1161,1167,1211 | – | 130,230,252,257,258,260,284,290,306,311,312,314,315,349,376,389,469,620,692,725,757,853,903,931,934,979,979,1017,1018,1137,1144,1144,1144,1144,1145,1145,1145,1145,1146,1146,1146,1146,1161,1167 | 175,194,245,324,387,391,442,476,476,476,586,662,735,736,736,979 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeSourcePlaybackTest.kt` | – | – | – | 14,21,21,28 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeSyncCredentialsTest.kt` | 74 | – | 65,121,122 | 32,40,51,82,94 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/AnimeSyncplayProtocolTest.kt` | 13,21 | – | 35,36,36,36 | 10,11,12,13,15,16,21,23,24,25,29,30,40,40,41 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/anime/BiliAnimeAndQuestionBankRefactorTest.kt` | 127,210 | – | 261,261 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/bilibili/MediaCardPresentationTest.kt` | 59 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/BrowserConsoleLayoutTest.kt` | 119 | – | 50,57,71 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/BrowserConsoleScriptTest.kt` | – | – | – | 33,35 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/BrowserModalUiTest.kt` | 121 | – | 64,67,84,151,156,200,388 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/BrowserSheetsAndNavigatorTest.kt` | – | – | – | – | – | 202O | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/BrowserTextSelectionToolbarLayoutTest.kt` | 82 | – | 38,51 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/BrowserTranslationBatchTest.kt` | 35 | – | 60,73,82 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/BrowserTranslationDocumentTest.kt` | – | – | – | 12 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/BrowserTranslationPageLiveTest.kt` | – | – | 21 | 17,17,36,38 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/PageSourceEditorSearchTest.kt` | 14,15,56 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/SearchHistoryEditingTest.kt` | – | – | 110,115 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/WebSessionBrowserChromeRefactorTest.kt` | 195,205,216,241,301,302,313 | – | 195,205,216,241,301,302,313 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/WebSessionEntryIdentityTest.kt` | – | – | 28 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/browser/WebSessionNetworkLogSnapshotTest.kt` | – | – | 37,38,39,40,41,42,43,50,51 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/camera/PhotoQuestionPresentationTest.kt` | 20,21,39,44 | – | 10,11,91,92,177,178 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatHistoryPresentationTest.kt` | 104,112,113,121,122,141,151,152,162,169 | – | 44,45,46 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawerTest.kt` | – | – | 183,186,187,190 | – | – | 116O,232O | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatOverlayLayoutTest.kt` | 123 | – | 66,66,68,96,103 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatRowsCacheBenchmarkTest.kt` | – | – | 19,22,93,102,102,103,103,104,104,110 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatRowsCacheTest.kt` | – | – | 40,41,42,43,58,58,60,60,61,62,62,63,87,88,89,97,97,98,98,99,100,110,111,116,116,117,129,130,135,135,136,137,138,139,151,160,160,161,171,172,178,194,194,195,234,234,235,235,236,236,237,268,280,281,281,282,282,283,283,285,286,289,294,295,298,304,304,305,308,312,313,322,323,330,331,338,339,360,361,372,385,385,389,393,393,398 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatStatisticsFormatterTest.kt` | 111,118,262,278,283,321,323 | – | – | 295,340 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatTextSelectionInteractionTest.kt` | 138 | – | 119,120,124 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatVariantPromotionAndActionPolicyTest.kt` | 144,184 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/CompactDialogLayoutTest.kt` | – | – | 33,54 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchStateTest.kt` | – | – | 54,71 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/part/ChatToolResultParsersTest.kt` | 41,52,68,77,87,96,109,110,144,154,166 | – | – | 22,25,29,129 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/part/ExecutionTimelineTest.kt` | – | – | 110,110,110,150,150 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/part/PhoneAutomationResultParserTest.kt` | 64,96,105,156,163 | – | 149,158,160,165 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/part/ScreenControlResultLayoutTest.kt` | 174 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/part/ToolCallPairingResolverTest.kt` | – | – | 61,62,88,100,119,262,263 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/part/ToolResultLocaleTest.kt` | – | – | 36,41,42,46,57 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/part/XmlImagePreviewTest.kt` | 75,109,111 | – | 75,109,125,132 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/SubagentUiTest.kt` | – | – | 56,57,58,80,174 | 44,71,74,75,156,164,165,166 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerDataTest.kt` | – | – | 17,54,55 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerInteractionTest.kt` | – | – | 141,188,195,199,200,202,209 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualDataIntegrityTest.kt` | – | 9 | 43,44,65,66,67 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/details/AuditPagedTextTest.kt` | – | – | 14 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/details/ConversationDetailsTest.kt` | 102,139 | – | 139,284,285,367 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/details/NativePlanModeAndChangesTest.kt` | 554,567 | – | 74,75,75,75,75,93,94,291,291,292,324,329,335,368,369,398,399,400,401,432,433,440 | – | – | 101O,266O,318O,417O | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceChangesParserTest.kt` | – | – | 35,36,37,38,39,40,41,53,54,55,79,80,81 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/viewmodel/PendingMessageQueueStoreTest.kt` | – | – | 23,24,25,26,27 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/editor/EditorCodeOperationsTest.kt` | – | – | 10 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/editor/EditorIncrementalLayoutTest.kt` | 53,58,62 | – | 12,49 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/editor/EditorVisualLayoutTest.kt` | – | – | 52,53,54,71,72,115,116 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/WorkspaceCreationTest.kt` | 33,41 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorStateTest.kt` | – | – | 41,47 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentDraftCodecTest.java` | – | – | 22,28,50,66,68,76,78,84,85,93,94,108,109,115,117,130,153,158,158,159,166,167,168,170 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentEditBatchTest.java` | – | – | 123,125,132,135,137,138 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentEditingPolicyTest.kt` | – | – | 8 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentEpubNavigationTest.kt` | 56,64,79,87 | – | 56,64,79,88,132 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentFileActionPolicyTest.kt` | 18,19,52 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentFindPageTest.kt` | 130,131,145,146 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentListPolicyTest.kt` | – | – | 33,33,34,41,50,59 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentLiteralSearchTest.java` | – | – | 115,118,121,148,174 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentMarkdownInlineTest.kt` | – | – | 16,44,44,44,50,50,54,55,109,111 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentMarkdownStructureTest.kt` | 72 | – | 72,82,88,89 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentModelTest.kt` | – | – | 66 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentNovelAppearanceParityTest.kt` | – | – | 24 | 15,18 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentNovelPresetLayoutTest.kt` | – | – | 102,103 | 45,66,82,91,91 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentNovelReaderRefinementTest.kt` | – | – | 17 | 53 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentNovelTest.kt` | 74,75,110,254,258,274 | – | 55,161,258,275,280,280,284 | 25,52,56,68 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeCanvasFrameTest.kt` | – | – | 43,44,45 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeCommandTest.kt` | – | – | – | 12,19,20,21,22,22,25,26,27,28,29,34,36,37,41 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeEngineTest.kt` | 155,300,638,643,852 | – | 617,620,879,1148 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeFilesTest.kt` | – | – | 262,272,272,272,272,273,273 | 41,46,51,58 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeInitializationTest.kt` | 18,19,22,23,52,53,66,67 | – | 32,32 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeInteractionTest.kt` | – | – | 37,41 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeInvocationTest.kt` | – | – | 149,152,153,154 | 45,45,61,62,63,73,124,124,149,149,150,151,175,175,183,184,185 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeMobileLayoutTest.kt` | 32 | – | 32 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeNativeBackendTest.kt` | – | – | 17,19,21,21,23,23,26,80,82,82,96,238,247,372,374,398,398 | 293,379 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeNavigationTest.kt` | – | – | 17,18 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficePackagedRuntimeTest.kt` | 35 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeRuntimeResourcesTest.kt` | 84,121,159 | – | 30,31,51,53,91,108,157 | 32,33,39,40,47,100,144,145,147,150,151 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeTextIndexTest.kt` | – | – | 46,47,48 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeTileGridTest.kt` | – | – | 129,132,133,152,155 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeTransferTest.kt` | – | – | 34,55 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeWordNotesTest.kt` | – | – | 42,61,67,74,111,139,143,152,152 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentReadingCacheTest.kt` | – | – | 15,16,17,18,21,23 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentReadingContinuityTest.kt` | 30,31,48,49 | – | 16,16,41,75,75,84,84 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentReadingPageHistoryTest.kt` | 62,66 | – | 45,45 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentReadingPolicyTest.kt` | 9,10,11,12 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentReadingTextRangeTest.kt` | – | – | 14 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentRefactorTest.kt` | 127,131 | – | 93,96,101,107,110,111,112 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentSectionReaderTest.java` | – | – | 24,33,42,43,44,49,52,54,56,86,98,111,113,117 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentSheetNavigationTest.kt` | – | – | 83 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentTextDraftTest.kt` | – | – | – | 15,24,27 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentViewerChromeTest.kt` | 83,173,174 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkbenchSourceContractTest.kt` | 68 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt` | 56,64,65,68,68,75,81,84,90,103,106,108,108,113,115,118,123,128,128,133,133,147,158,159,167,168,171,176,181,211,223,246,255,261,265,301,309,468,475,476,482,486,492,495,498,509,513,585,590,592,603,605,605,607,609,612,613,613,637,638,642,643,644,647,647,648,648,657,674,685,699,726,751,770,821,829,859,876,880,882,885,887,890,907,909,948,952,954,956,958,1149,1154,1156,1159,1161,1163,1165,1166,1171,1173,1173,1175,1175,1177,1179,1181,1183,1185,1185,1186,1186,1191,1194,1195,1196,1199,1201,1201,1203,1204,1213,1216,1219,1224,1230,1230,1235,1237,1239,1244,1247,1247,1249,1249,1251,1253,1256,1261,1263,1264,1266,1267,1272,1275,1275,1287,1287,1289,1290,1291,1294,1295,1300,1303,1315,1316,1341,1345,1348,1349,1356,1357,1362,1362,1365,1366,1386,1425,1510,1511,1512,1517,1524,1524,1527,1548,1549,1559,1560,1561,1565,1568,1575,1581,1589,1592,1598,1599,1600,1609,1617,1619,1627,1654,1655,1661,1676,1680,1691,1692,1693,1717,1718,1728,1732,1733,1735,1738,1746,1750,1753,1759,1764,1765,1767,1769,1787,1792,1806,1819,1825 | – | 341,345,346,379,1318,1319,1320,1793 | 62,63,70,70,135,136,136,137,137,1807 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/extensions/market/ArtifactPublishRecoveryTest.kt` | – | 27,60 | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketCommentSubmissionTest.kt` | 82 | – | 82 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketDownloadFilesTest.kt` | 32,41 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketV2PublishContractTest.kt` | – | – | – | 77,190 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/extensions/McpRemoteEditInteractionTest.kt` | – | 57 | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/extensions/screens/EnvironmentEditorCommitTest.kt` | – | – | 41,42 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/extensions/screens/PackageCategoryFilterPolicyTest.kt` | – | – | 48,78 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerActionLifecycleTest.kt` | 79,84,85,91,92,93,101,102,133,133,138,142,147,154,155,162,162,163,170,174,175,181,191,196,197,211,229,236,236,237,237,240,243,244,252,253,261,262,262,263,271,279,280,281,306,339,354,355 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerArchivePaneTest.kt` | 96,99,101,167,169,171,172,173,177,178,183,184,217,231,232,236,237,248,252,255,256 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerCategoriesTest.kt` | – | – | – | 91,96 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerCategoryActionsTest.kt` | 94,114,128,129,131,167,179,205,206,252,257,268,269,270,329,330,331,333,344,347,348,372,375,376,395,421,441,442 | – | 166,169,169,178,212,219,219,221,267,330,371 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerContentLifecycleTest.kt` | 75,87,113,114,115,117,118 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerDirectoryLifecycleTest.kt` | – | – | 73,74,102,103,107,108,122,123,127,134,135,149,150,154,161,172,182,183,187,191,196,206,207,213,214,219,230,231,237,239,255,256,258,275,276,279,280,291,292,300,302,316,317,319,332,342,343,355,370,387,388,396,412,413,423,443,444,454,455,465,466,472,473,474,487,488,499,509,511,548 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerDirectoryProjectionTest.kt` | – | – | 55 | 40 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerHistoryStoreTest.kt` | – | – | 36 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerScrollIndicatorTest.kt` | 15,21,25,26,30,35 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerSearchFormTest.kt` | 24,24,37 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerSearchLifecycleTest.kt` | – | – | 72,73,79,82 | 62 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerSelectionLifecycleTest.kt` | 54,55,66,67,74,204,445,446 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerShortcutScopeTest.kt` | – | – | 56,56,56 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerSmallFileFilterTest.kt` | – | – | 42,43,44 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerSourceSelectionTest.kt` | 16,34 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerStorageManagementTest.kt` | – | – | 82,83 | 19,22 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/FileManagerWorkLifecycleTest.kt` | 323,331,442,748 | – | 188,190,246,251,357,358,359,360,361,362,404,405,406,407,408,440,450,451,452,467,471,472,586,587,588,715,716,717 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/ImageViewportTest.kt` | – | – | 40,40,40,40,40,40,42,47,47,47,47 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/files/OriginalImagePagerTest.kt` | – | – | 52,52,52,83,83,83,92,93,93,93,97,107 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/floating/voice/SpeechCaptureOperationsTest.kt` | 25 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/knowledge/screens/graph/model/MemoryGraphPresentationTest.kt` | – | – | 56,56,57,58,59,60,61,62,62,63 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/player/PlayerChromeLayoutTest.kt` | 219,417,446,776,902 | – | 80,87,127,172,182,188,232,233,319,335,340,359,424,425,436,478,735,753,754,765,785,787,794,803,826,826,851,853 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/player/PlayerFloatingTouchViewTest.kt` | – | – | 17,58,59,60 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/scanner/CodeScannerTest.kt` | – | – | 13,16,16 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/settings/KiyoriSettingsDesignContractTest.kt` | – | – | 77 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/settings/screens/appearance/KiyoriAppearanceCenterTest.kt` | – | – | 167,170,172 | 157 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/settings/screens/SettingsScreenLogicTest.kt` | 15,16 | – | 128,129,130 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/settings/sections/ModelApiProviderPresentationPolicyTest.kt` | – | – | 233,235 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/settings/sections/ModelConfigInputPolicyTest.kt` | 26,27 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/settings/SettingsUiComplianceContractTest.kt` | – | – | 58,68 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/AiDrawerShortcutsTest.kt` | 81,85,91 | – | 47,61,77,80,80,81,85 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicOverlaySheetAndPaletteTest.kt` | 40 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicRefactorTest.kt` | – | – | 123,124,125,126 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicThinSliderTest.kt` | 47,65 | – | 44,47,54,59,60,65,72,73,84,103 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaProjectCompilerTest.kt` | – | – | 108,138,171,175,187,232,249,250,251,263,264,410,410,411,411 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspaceAndToolsTest.kt` | 63,78,100,123,146,199 | – | 66,67 | 214,241,259,274,276,282,291,296,305,307,308,308,309,315,321,332,336 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorDeepRegressionTest.kt` | 167,177,237,239,241,259,269,276,303,310,312,324,325,362,363,366,367,370,416,439,439,451,454,475,485,492,493,510,510,511,515,520,524,526,539,580,587,599 | – | 142,541,542 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorLayoutTest.kt` | 386,394,402,436 | – | 207,230,240,241,348,370,422 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorStateTest.kt` | 75,82,86,89,113 | 135 | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleRecordsTest.kt` | – | – | 13,27,30,31,32,33,34 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt` | 150,150,151,152,159,201,533,544,764,765,776,794,796,890,899,915,974,1258,1290 | – | 148,149,150,150,151,152,172,173,186,218,219,220,227,228,253,254,512,703,704,745,874,955,998,1000,1002,1202,1232,1235,1240,1243,1245 | 301,308,312,317,318,321,329,333,339,341,341,344,345,347,353,356,357,359,360,360,363,365,370,378,383,385,387,389,393,401,403,403,407,409,416,418,420,421,424,426,427,1109,1115,1116,1117,1117,1123,1128,1130,1130,1134,1135,1137,1140,1151,1157,1162,1167,1181,1181,1197,1204,1206,1208,1250 | – | 1084T,1085T,1366E,1367E,1372E,1373E | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModelTest.kt` | 69,86,100,116,128,178,184 | – | 178 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/sqlviewer/SqlViewerDatabaseTest.kt` | 45,47,48,51,52 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/sqlviewer/SqlViewerOperationTest.kt` | 49 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ToolboxRound2HelpersTest.kt` | – | – | 18,20,20 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/tooltester/ToolTesterViewModelTest.kt` | – | – | 57,58,72,73,77,92,93,122 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxAutomationMigrationTest.kt` | – | – | 22,24,25,26 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxBilibiliMigrationTest.kt` | – | – | 22,32 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxCatalogTest.kt` | – | – | 84,85,202 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxImageMigrationTest.kt` | – | – | 43,43,77,78,81,82,83,99,100,101 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxPreferencesTest.kt` | 142,157 | – | 52,61,101,103,122,133,139,142,151,152,156,157,164,165,180,181,239,240,242,285,307,308,312,329,331,337,340,347 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxRefactorTest.kt` | – | – | 63,73 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/ToolboxToolListLayoutTest.kt` | 83,84,108,109,162,164,216,262,268,326,376,404,435,459,490,542,596,600,625,655,669,700,721 | – | 82,83,84,87,87,108,109,161,162,215,216,219,262,268,326,376,404,435,459,490,521,521,542,569,596,600,625,655,657,669,672,672,700,721 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherEngineTest.kt` | 130,131,145,215,244,245,273,312,351 | – | – | 240,271,293 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherForecastRegressionTest.kt` | 47,48 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherNetworkRegressionTest.kt` | – | – | 74,78 | 125 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherPrecipitationRegressionTest.kt` | – | – | – | 60 | – | – | – |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherToolRegressionTest.kt` | – | – | – | 43,48,54 | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/accounts/AntigravityIntegrationTest.kt` | 346 | – | 347,358,359 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/engines/ArtifactTransferRecoveryTest.kt` | 202 | 77,78,79,185 | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/engines/EngineToolCatalogTest.kt` | – | – | – | 27,28,29,30,33,34,56 | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/engines/ModelDirectoryIdentityTest.kt` | – | – | 98,98,189,198,205,213 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/engines/RuntimeArchitectureAndWiringTest.kt` | – | 198,204,245 | 122 | 186,188,191,192,213,214,223,223,224 | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/engines/RuntimeSandboxStorageAndWorkspaceContractTest.kt` | – | – | – | 73 | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/engines/TerminalSessionBrokerTest.kt` | – | – | 55,60,83 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/engines/ToolContextIsolationTest.kt` | 84,91 | – | 17 | 97,100,105,123,124,126 | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/github/GitHubAccountSessionTest.kt` | 61,69,72,140,160,184 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/github/GitHubAuthenticationApiTest.kt` | 64,64,121 | 27,44,45,46,89,102,166 | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/github/GitHubDeviceLoginSessionTest.kt` | 70,97,112,126,142,180 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/github/GitHubDeviceLoginTest.kt` | 54,59,60,61,68,78,87,104,113,116,117,118,126,139,146 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/github/GitHubOAuthCoordinatorTest.kt` | – | 38,92 | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/KiyoriEnvironmentCatalogTest.kt` | 19,20 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/navigation/WorkspaceOpenCoordinatorTest.kt` | 30,44,95 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingContractTest.kt` | – | – | 191,192,193,245,247,249,389,390,392,434,435,438,439,447,448,449,450,451,462 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriStartupExperienceSurfaceTest.kt` | – | – | 16,17,18,19,19,20,21,21,35,35 | – | – | 75O | – |
| `apps/android/src/test/java/com/kiyori/integration/externalchat/Wave5GroupAndExternalHardeningTest.kt` | 52 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/http/ExternalChatRequestBodyReaderTest.kt` | – | – | 95 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/http/Round2AuditVerificationTest.kt` | 300,486,487,488,489,579 | – | 430,522,524,525,526,527,566,567 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/http/Round3AuditVerificationTest.kt` | 314,333,485,565,588,609 | – | 149,469,480,488,529,530,590,594 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/http/Wave7WebBridgeHardeningTest.kt` | 88,111,138,150 | – | 77,98,107,109,113 | – | – | 146O,158O | – |
| `apps/android/src/test/java/com/kiyori/integration/imagegeneration/ImageGenerationDrawerSummaryTest.kt` | 45 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/imagegeneration/ImageGenerationLogTest.kt` | 84,95,184,211 | – | 45 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/imagegeneration/ImageGenerationNavigationTest.kt` | 113 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/imagegeneration/ImageGenerationOverlayTest.kt` | 72,76 | – | 201 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/imagegeneration/ImageGenerationRefinementTest.kt` | 40,210 | – | 53,55,58,59,82,83,121,160 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/imagegeneration/ImageGenerationSettingsTest.kt` | – | – | 70,84 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/integration/imagegeneration/ImageGenerationUiTest.kt` | 78,87,253,266 | – | 78,87,200,205,211 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/accessibility/KiyoriAccessibilityServiceTest.kt` | 61,72,87,95,121,141,161,210,211,215,224,230,240,252,287,287,305,305,311,318,338,338,342,367,373,373,380 | – | 37 | – | – | 201O,211O | – |
| `apps/android/src/test/java/com/kiyori/platform/accounts/AccountProtocolTest.kt` | – | 65,116,119 | – | 102,104,105,106,108,111,113 | – | 48C | – |
| `apps/android/src/test/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApiTest.kt` | 45,65 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountTest.kt` | 58,87,90 | – | 46,47,48 | 26,28 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/accounts/chatgpt/ChatGptAuthorizationTest.kt` | – | 79,88,98,103,111,121,127 | 154 | 26 | – | 31O | – |
| `apps/android/src/test/java/com/kiyori/platform/accounts/ConnectionEpochTest.kt` | – | – | 30,31,31,37,39,137 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/accounts/kiyori/AccountCapabilitiesTest.kt` | – | – | – | 12,21,33,41,49 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/accounts/kiyori/AccountDeviceTest.kt` | – | – | – | 10,12,14,18,19,23,38,40,43 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/accounts/kiyori/KiyoriTicketVerifierTest.kt` | – | – | 75,75 | 56,57,59,66 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/ai/KiyoriCommittedResponsesStreamTest.kt` | – | – | 56 | 15,17,26,47,47,47,48,52,68,69,82,83,86,110,117 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/ApplicationPlatformContractTest.kt` | – | – | 23 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/bilibili/BangumiTest.kt` | 139,155 | – | 54,55 | 21,24,25,35,35,36,36,36,45,45,58,60,66,71,76 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliBrowseLiveTest.kt` | – | – | 24,67 | 24 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliBrowseTest.kt` | 114 | – | – | 14,25,26,27,30,34 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliCommentsLiveTest.kt` | – | – | 25 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliCommentsTest.kt` | – | – | – | 14,31,35,35,42,44,49,129 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliEpisodeRangeTest.kt` | – | – | 23 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliLibraryLiveTest.kt` | – | – | 38,81,97 | 24,67,81 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliLibraryTest.kt` | 18,24,45,46,95,102,236 | – | 148 | 18,44,48,124,126,127,152,160,165,169,169,170 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliVideoSearchTest.kt` | – | – | – | 12,25,28,31,36,40,41 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/engines/CodexImageInputTest.kt` | 89 | 83 | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/engines/market/ExternalEcosystemMarketsTest.kt` | 69 | – | 167,168,169,170,171,172,173 | 27,29,47,58,99,102,104,112,119,122,136 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/engines/ProductAccountIsolationTest.kt` | 73,76 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/engines/RuntimeSessionArbiterTest.kt` | – | – | 81,82,83,84 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/logging/KiyoriLogFileOperationsTest.kt` | 74,95 | – | 22,92 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/logging/KiyoriPackageLogFilesTest.kt` | 20 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/logging/KiyoriPackageLoggingSettingTest.kt` | 39,40 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/network/KiyoriNetworkExceptionContractTest.kt` | – | – | 67,68 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/network/KiyoriNetworkProxyLogStoreTest.kt` | – | – | 40,41,42,43,82,100,115 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/network/KiyoriNetworkProxyPolicyTest.kt` | – | – | 136,321,322,323 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/network/MihomoConfigSanitizerTest.kt` | – | – | 30,31,33,34,35,36,38 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/network/MihomoProcessLifetimeTest.kt` | – | – | 27,30,31,33,35,39,41,55,56,82,83,87,99,100 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/network/MihomoRuleCompatibilityTest.kt` | – | – | 12,12,15,16,17,17 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/network/MihomoTemporaryResourceTest.kt` | – | – | 42,57,77 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/network/NetworkResponseFailureObserverTest.kt` | – | – | 34,57 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/network/NetworkRouteGuardTest.kt` | – | – | 34,47,47,48,57,57 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/protocol/HlsManifestTest.java` | – | – | 74,74,95,98 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/services/core/AttachmentMarkupCodecTest.kt` | 80,114 | – | 51,93 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/services/core/CurrentChatWindowPrefixEpochTest.kt` | – | – | 18,50,75,75,76,76,77,77,78,95,103,104,104,109,115,121,121,129,130,169 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/services/core/ExternalEngineTurnRunnerTest.kt` | – | – | 137,191,192,223,229,230,300,309 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/services/core/MessageCoordinationDelegatePureLogicTest.kt` | – | – | 141 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/services/core/MessageProcessingDelegateTest.kt` | 156,189 | – | 286,287,288 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/storage/ArtifactPathRulesTest.kt` | – | – | 44 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/storage/KiyoriArtifactStoragePolicyTest.kt` | – | – | 44 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/storage/KiyoriExportPreferencesTest.kt` | 32,33 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/storage/TemporaryDirectoryCleanerTest.kt` | 21,26,50 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/storage/ToolPkgLegacyMigrationEngineTest.kt` | – | – | 226 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/storage/WorkspaceResolverConformanceTest.kt` | 109,110,124 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/AnrCaptureBudgetTest.kt` | – | – | 10 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/AtomicFileCommitTest.kt` | – | – | 95,96 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/BilibiliMediaLiveTest.kt` | – | – | – | 22,26,31 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ChatMarkupRegexAttachmentTest.kt` | 22 | – | 22 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ChatMarkupRegexPatternTest.kt` | 10,14 | – | 10,15,16 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ChatMarkupRegexStatusTest.kt` | 12,18,24 | – | 12,18,24 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ChatMarkupRegexTest.kt` | 201,212,226,232,242 | – | 62,201,202,212,226,232,233,234,242,243,244 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ChatMarkupRegexToolResultTest.kt` | 21 | – | 21 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ChatUtilsExtractJsonEdgeTest.kt` | – | – | 13,13 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ChatUtilsJsonExtractionTest.kt` | – | – | 17,21 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ChatUtilsStripMetaCollectionsTest.kt` | – | – | 19,20 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ChatUtilsTest.kt` | – | – | 106,110 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/HttpMultiPartDownloaderTest.kt` | 149,183 | – | 73,132,150,168,204,205,222,271,271 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/HttpTransferExceptionTest.kt` | 22,23 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ImagePoolPersistenceTest.kt` | 80,107,124,135 | – | – | – | – | 93E | – |
| `apps/android/src/test/java/com/kiyori/platform/util/SmokeAssessmentTest.kt` | – | – | – | 29 | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/stream/HotStreamFailurePropagationTest.kt` | – | – | 316 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/ToolingRegressionTest.kt` | 15,25,30,34,38,42,46,50,54,58,62,103,110,118 | – | 15,16,25,26,30,34,38,42,46,50,54,58,62,103,104,105,110,111,112,113,118,119,120 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/TtsSegmenterTest.kt` | – | – | 30 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/platform/util/WaifuStreamUpdatesTest.kt` | – | – | 102 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/anima/AnimaModelTransferServiceTest.kt` | 146 | – | 36,50,55,60,63,75,79,87,89,96,101,110,123,149,153,157 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/AssistantResponseCompletionPolicyTest.kt` | 33 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManagerToolHistoryTest.kt` | – | – | – | 60,60 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/StableToolResultLabelTest.kt` | 25 | – | 25,26 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/SubtaskExecutionStateTest.kt` | – | – | 56,264,265,266,286,287,288,334 | 32,35,58,72,79,79,92,93,113,116,118,119,120,136,138,153,157,157,168,172,286,370 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycleTest.kt` | – | – | 58 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManagerMarkupTest.kt` | – | – | 88 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManagerTest.kt` | – | – | 31,54 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolInvocationPermissionTest.kt` | 32 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublicationTest.kt` | – | – | 40 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/GenerationSpeedTrackerTest.kt` | 28,28,29,32,33,36,44,47,54,55,65,67,68,69,71,82,85,86,87,88,89,106,106 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/library/ChatMemoryWindowPlannerTest.kt` | – | – | 71,72,73,74,90,91,92 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/AnthropicContentBlockReplayTest.kt` | – | – | – | 22,29,36,45,52,61,65,70,85,86,87,90,90,97,99,105,110,114,117,158,159,171,172,187,188,219 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/AnthropicUsagePayloadAdapterTest.kt` | – | – | – | 14,36,54 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ClaudeCanonicalRequestTest.kt` | – | – | – | 36,37,73,75,76,78,78,87,89,95,99,102,137,138,138,139,139,145,146,147,148,159,161,167,171,195,196,197,200,229,230,231,232,300,315,410 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ClaudeGeminiProtocolHardeningTest.kt` | – | – | 465 | 85,87,87,88,91,92,97,99,100,102,103,104,170,173,175,175,176,192,193,194,195,199,203,205,206,209,213,239,240,241,245,248,248,249,264,265,266,267,268,269,273,279,279,283,283,419,423,424,425,552,554,554,555,560,564,566,571,603,605,605,606,611,615,617,622,626,631,635,636,638,639,640,697,700,701,703,705,705,711,714,715,719,720,723,724,726,760,763,764,767,769,770,772,774,799,802,803,805,807,807,813,816,817,820,822,822 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ConversationCapabilityRequestTest.kt` | – | – | – | 37,75 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/CrossProtocolReasoningTest.kt` | 18,70,139,145 | – | – | 24,32,33,35,36,37,38,38,38,39,40,41,43,44,48,84,92,93,94,95,96,97,102,102,102,104,111,114,115,123,125,128,130,131,138,144 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepseekCanonicalRequestTest.kt` | 402 | – | – | 41,42,44,45,45,46,47,48,49,49,63,64,64,92,93,94,96,96,96,98,100,102,102,103,103,103,104,104,116,116,118,128,129,131,132,138,148,149,150,185,185,223,225,226,227,231,231,232,232,233,234,262,262,263,264,265,266,302,302,303,303,306,306,310,310,312,313,314,315,386 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekOfficialDefaultsTest.kt` | – | – | – | 31 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekOutputLimitTest.kt` | – | – | – | 13,25,29,36,37,37 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidenceParserTest.kt` | – | – | 108,123 | 105,105,120,126,135 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchGatewayTest.kt` | – | – | – | 40,66,310,313 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchMainModelProjectionTest.kt` | – | – | – | 23,31,31,63,73,74 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchRequestLifecycleTest.kt` | – | – | 112,113,122,126 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParserTest.kt` | – | – | 42,43,44,45,46,47,48,49,50,51,52,73 | 13,14,17,57,57,65,67,80,81,82,82,83,83,84,84,85,85,86,86,87,87,88,88,89,89,90,90,91,91,92,92,93,93,94,94,95,95,96,96,97,97,98,98,99,99,116 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchUiWiringTest.kt` | – | – | – | 42,62,65,65,80,81,94,100,104,148,151,162,165,175 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/GeminiCanonicalRequestTest.kt` | – | – | – | 73,75,76,78,78,110,111,111,112,112,114,114,115,116,116,117,118,118,119,119,128,132,137,138,139,140,141,200,201,202,203,204 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/GeminiContentPartReplayTest.kt` | – | – | – | 16,18,23,25,28,30,51,52,53,64,66,72,75,77,92,93,101,101,110,110,113,114,117,119,133,136,136,138,148,149,152,154,162,163,166,168,184,184,194,194 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/GeminiUsagePayloadAdapterTest.kt` | – | – | – | 13,37,54 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/Gpt61ModelContractTest.kt` | 44,54 | – | – | 30,36,41 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/Gpt61StreamingUsageTest.kt` | 37,41 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/KimiCanonicalRequestTest.kt` | – | – | – | 64,64,65,70,70,73,73,77,77,79,80,88,110,111,116,117,118,119,120 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/LlmLogPrivacyTest.kt` | – | – | 113 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/LlmTransportDiagnosticsTest.kt` | 231 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParserImageOpsTest.kt` | – | – | 38 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParserReplacementTest.kt` | – | – | 10,15 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParserTest.kt` | – | – | 30,66 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ModelMediaInputCapabilitiesTest.kt` | 66 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/NativeProtocolAttemptBoundaryTest.kt` | 50,72,95,109,149,171,172,240,241 | – | – | 209,210,223,224,224 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/NativeProviderAttemptBoundaryTest.kt` | – | – | 97 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIChatReasoningWhitespaceTest.kt` | – | – | – | 13,23,24,25 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchAnswerNormalizerTest.kt` | – | – | 10,31,31,39,44 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchCompatibilityProbePolicyTest.kt` | – | – | 137 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidenceParserTest.kt` | – | – | 112 | 52,54,74,75,75,84,85,85,97,98,100,118,119,121,127,130,134,138,158,160,180,183,184,187,189,196,220,221,222,233,234,235,238,239,250,251,261,262,265,269,271,273,289,290,293,322,342,343,344,382,397,399,408,410,420,422,431,433,442,451,457,480,483,484,487,489,492,495,500,512,520,521,524,530 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchGatewayTest.kt` | – | – | – | 66,307,312,314,318,323,325,334,338,340,345,347,364,370,375,377,381,386,388,396,400,402,405,412 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchMainModelProjectionTest.kt` | – | – | 158 | 25,30,33,37,59,70,73,90,102 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchRequestCompilerTest.kt` | – | – | – | 41,45,49,49,57,58,63,81,82,101,102,103,106,120,121,122,126,151,152,153,154 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParserTest.kt` | – | – | 112,112,115,116,117,118,119,120,295,337,371,1009,1009 | 15,20,22,26,30,36,38,47,55,67,71,95,99,139,140,141,144,145,147,155,195,196,197,198,199,203,240,241,242,243,244,277,278,279,280,281,309,310,311,312,314,315,316,317,318,319,320,321,353,354,355,380,385,387,391,395,401,403,412,424,428,434,438,515,517,521,565,566,567,568,569,570,591,596,598,602,608,612,618,622,685,686,687,689,690,693,694,695,696,697,698,725,726,727,728,729,753,758,760,764,769,771,779,783,785,788,817,822,824,828,834,838,840,843,881,882,883,884,886,888,894,949,953,955,960,981,986,989,990,992,1015,1019,1033,1036,1040,1045,1051,1056,1059,1063,1065,1115,1120,1123,1127,1142,1146,1151,1153,1168,1173,1190 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIProviderAttemptBoundaryTest.kt` | – | – | 225,285,357 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIProviderAuditFixTest.kt` | – | – | – | 91,123,124,127,128,129,130,157 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIProviderLocalFailureRetryTest.kt` | – | – | 56 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIProviderUsageStreamingRegressionTest.kt` | 34,66,104,133,160,182 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIReasoningRequestFeatureCompilerTest.kt` | – | – | – | 14,33,57,72,75,84,99 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesCommitBoundaryTest.kt` | – | – | 153,153 | 23,25,41,45,46,51,55,167,297,306,306,312,312 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesExecutionStateDeltaTest.kt` | – | – | – | 17,36,38,46,47,53,55,63,63 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesExternalCancellationTest.kt` | – | – | 95,96 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesImageHistoryRequestTest.kt` | – | – | 75 | 36,37,38,39,40,41,47,48,49,49,49,50,84,90,99,116,137 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesPayloadAdapterTest.kt` | – | – | – | 13,13,14,15,15,15,26,27,28,30,32,33,34,37,38,39,41,41,43,44,44,44,45,53,53,55,57,58,60,62,64,64,64,66,67,73,74,75,75,77,79,81,82,83,90,91,92,92,96,97,101,104,117,122,138,139,146,151,182,183,184,185,192,197,206,215,232,247,252,272,276,295,306,326,330,348,365,366,372,382,387,396,403 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesPromptCacheKeyTest.kt` | – | – | – | 18,22,23,29,30,35,37 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesReasoningProjectionTest.kt` | – | – | – | 163,171,171,177 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesSubmissionFaultInjectionTest.kt` | – | – | 146,180,203,285,1119,1122,1122,1305,1305,1342 | 65,66,67,68,69,69,84,207,208,233,235,236,241,241,242,242,396,397,398,399,400,635,1153,1163,1170,1172,1176,1177,1181,1182,1248 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIUsageObservationTest.kt` | 29,35,41,53,55,73,89,92 | – | – | 32,40,57,62,71,71,72,72,73,80,82,88,89,92 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/PromptCacheUsageRegressionTest.kt` | 12,15,17,32,34,36,38,41,69,88,92,96,99,104 | – | 121,125 | 12,15,17,32,34,36,38,41,43,44,47,49,49,51,51,87,91,94,95,98,103,111,113,113,113,113,115,117,117,119,121,121,123,123,125,125,130,132,133,135,136 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ProviderAdaptationHardeningTest.kt` | 141,208,209,226,226 | – | – | 108,108,110,112,114,115,116,116,119,119,123,123,129,165,186,232,234,246,257 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ProviderLiveUsageMatrixTest.kt` | 134 | – | 59,199,205 | 36,52,91,97,192,202,210,297,302 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ProviderReasoningMatrixTest.kt` | – | – | 98,106,142 | 53,86,93,113,117,123,123,126,143,145,153 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ProviderToolCallIdentityContractTest.kt` | 20,38 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ProviderUsageSnapshotTest.kt` | 46,98,124 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIServiceDelegationTest.kt` | 35,37,46 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RelayToolCompatibilityTest.kt` | 229 | – | 73,254,254,271,272,273 | 30,31,35,36,48,50,102,125,125,125,126,127,174,196,200,202,203,204,206,206,207,229,230,230,231,232,233,233,248,248,258,259,263,265,266,267,268,271,272,273,279,280,285,287,294,299,301,304,324,326,327,328,328,328,329,345,346,347,351,365,366,371,392,393,394,396,398,398,398,399,399,401,401,401,401,404,405,405,405,426,426,426,427,427,428,432,489 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ResponsesCompilerSharedParityTest.kt` | – | – | – | 24,42,42,47,49,51,53,64,71,73,75,84,86,87,88,98,100,123,130,131,138,140,141,155 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ResponsesProductionRequestTest.kt` | – | – | – | 47,51,51,68,68,69 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ResponsesRequestSharedParityTest.kt` | – | – | – | 21,22,25,26,34,34,35,47,48,50,65,66,68,69,72,72,73,85,86,88,89 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ResponsesToolCallAccumulatorTest.kt` | – | – | 28,29 | 10,13,14,15,39,47,52,52,53,58,72,108 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ResponsesUnsupportedVideoTest.kt` | – | – | – | 11,11,12,12,13 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RustResponsesRoomToolIntegrationTest.kt` | – | – | 185,186,251,261,269,291,449,458,482,483,484,485,498,502,504 | 67,68,68,70,70,71,73,75,75,76,92,92,92,92,135,145,149,149,149,149,166,167,168,168,168,220,416,551,552,552,559,561,562,562,564,564,565,567,567,568,569,569,570,570 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ServerSentEventReaderTest.kt` | – | – | 182 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/SharedUsageProjectionTest.kt` | – | – | 27,41 | 15,19,24,26,34,38,39,41,42,46 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/StructuredToolCallBridgeTest.kt` | 244,253 | – | – | 18,41,42,43,44,45,46,47,48,56,75,82,99,99,251,252,252,283,290,311,325,326,327 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ToolCallCapabilityProbeTest.kt` | 16,19,54 | – | 16,19,54 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ToolMediaInputPipelineTest.kt` | – | – | – | 45,49,51,53,54,54,55,55,88,88,119 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgDeepSeekWebSearchBridgePolicyTest.kt` | – | – | – | 184,216,226,231,252,267 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgOpenAIWebSearchBridgePolicyTest.kt` | – | – | 245,246,270,305 | 105,111,318,330 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgUsagePayloadAdapterTest.kt` | – | – | – | 13,16,38,53,65,65,74 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/speech/DoubaoAsrClientTest.kt` | 128 | – | 111 | 35,74,74,75,207,217,217,218 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/speech/DoubaoAsrProtocolTest.kt` | 60 | – | 40,41 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/speech/OfficialHttpSttClientTest.kt` | 81,118 | – | – | 54,56,56,56,56,57,59,63,64 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/speech/OfficialStreamingSttClientTest.kt` | – | – | 53,53,60,84 | 49,65,70,79,80,81,107,108,125,125,127,128 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/speech/SherpaSpeechProviderFailureTest.kt` | – | – | 29 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/speech/SpeechHttpTranscriptionTest.kt` | 37,53,65 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/speech/SpeechProfileServiceOwnerTest.kt` | – | – | 23,24,26,38,42,47,58,60,75,79,86,94,96,99,112,119,120,137,150,151,153 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/voice/BoundedSpeechPrefetchTest.kt` | – | – | 29,39 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngineTest.kt` | – | – | – | 58,60 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/api/voice/TtsSynthesisContractTest.kt` | – | – | – | 37,56,58,63,65,70,72,75,78,79 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BookmarkArchiveIOTest.java` | – | – | 25,33,42,45,53,53,67,113,114 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BookmarkFolderIndexTest.java` | – | – | 29,30,31,40,41,42,106,116,116,118,119,119,128 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BookmarkMergePlanTest.java` | – | – | 27,28,74,75,76 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserAdBlockCompiledCacheTest.kt` | – | – | 154 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserAdBlockPolicyTest.kt` | – | – | 332,337 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserConsoleProjectionTest.kt` | 15 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserCredentialPolicyTest.kt` | – | – | 104 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserDashDownloadTest.kt` | – | – | 25 | 13,17 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserDisplaySettingsPolicyTest.kt` | – | – | – | 45 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserDownloadM3u8RuntimeTest.kt` | 361 | – | 100,340 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserDownloadTransportTest.kt` | – | – | 51,85,141,162,204,205,358,388,414,530,553,706 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserHlsPlanTest.java` | – | – | 28,29,30,30,41,59,60,89,94 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserInteractionContractTest.kt` | – | – | 179,179,179,296,304,322 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserMediaCandidatePolicyTest.kt` | – | – | 550,551,552,553 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserNetworkLogPolicyTest.kt` | – | – | 418,419 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserProviderLiveVerificationTest.kt` | – | – | – | 15,16,19,25,26,31 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserReaderArticleTest.kt` | – | – | – | 10 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserScreenshotPolicyTest.kt` | – | – | 46,46,82,133 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserSessionRecoveryPolicyTest.kt` | – | – | 176,182 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserTabDiscoveryFormatterTest.kt` | – | – | 37 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserTextSelectionTest.kt` | – | – | – | 19 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserTranslationClientTest.kt` | 48,61,90,109,118 | – | 36,38 | 49,61,63,63,90,91,93,95,95,95,96,96,100,100,100,101 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserWebElementActionPolicyTest.kt` | – | – | 131 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/MusicDownloadTaskPersistenceTest.kt` | 24 | – | – | 20,23,24,24,36 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt` | – | – | 76,77,78,79,85,86,87,137,150,165,175,176 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/browser/WebSessionBookmarkPolicyTest.kt` | – | – | – | 32,160 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/extension/BrowserExtensionPackageTest.kt` | – | – | – | 33 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/extension/BrowserExtensionRepositoryTest.kt` | – | – | 17,39,50 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/navigation/BrowserAddressResolverTest.kt` | – | – | 12 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScriptSecurityTest.kt` | – | – | 39,88 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/chat/ConversationCompactionContractTest.kt` | – | – | 54,54,173,174 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/chat/ConversationSummaryTranscriptFormatterTest.kt` | – | – | 176,177 | 146,149,153 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/chat/ConversationToolResultPrunerTest.kt` | – | – | 109 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/chat/hooks/ActivePromptHookMetadataTest.kt` | – | – | 31 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/acp/AcpTranscriptTest.kt` | 147,170,307,482 | – | – | 69,69,70,73,78,80,81,87,92,96,97,104,105,115,118,118,124,129,133,135,141,145,149,153,159,161,164,165,166,172,172,177,180,276,279,281,282,286,287,287,291,295,297,300,302,303,310,311,385,389,391,393,394,396,407,408,415,417,422,423,424,427,455,457,459,460,467,469,471,473,479,480,480,485,487,489,490,491,491,499,501,503,505,510,511,590,592,594,598,600,602,603,606,607,608,617,619,621,622,623,623 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/acp/AntigravityProtocolTest.kt` | 28,34,53,64,70,78,80,82,94,120,148,149,150,159,163,166,255,257,282,286,289,320,329,360,367,369,424,432,510,518 | – | 95,104,136,136,235,236,239,258,283,321,333,334,373,425,436,436,437,448,485,486,511,521,529,530 | 28,32,33,41,62,63,64,70,76,82,119,145,157,158,165,204,209,210,210,251,256,258,258,283,283,321,321,324,334,335,363,364,366,367,367,368,369,369,370,373,425,425,428,437,438,456,457,457,511,511,514,521,522 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexDynamicToolsTest.kt` | – | – | 151 | 18,20,22,26,27,29,34,41,47,51,58,65,108,117,127,129,158,167,175,177,183,186,186,235,242,250,254,264,271,272,272,272,279 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexInteractionTranscriptTest.kt` | – | – | – | 29,78,78,78,85,116,125,126,127,136,147,157,184,187,223,229,246 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexQuotaReducerTest.kt` | 61,61,62,62,63,63,63,79,79,79,81,81,82,82,85,86,86,94,129,155,155,156,156,156,185 | – | 63,79,86,156 | 42,66,91,99,110,126,135,164,198 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexRpcTranscriptTest.kt` | – | – | 303,382,460,466 | 47,47,48,67,82,82,83,87,108,116,122,128,137,146,157,166,174,208,212,214,216,222,269,276,299,309,379,419,425,430,431,435,437,440,477,481,487,492,497 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/codex/ManagedCodexLoginRaceTest.kt` | – | – | 72 | 21,36,39,49,61,65,66,66,67,67,74 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/codex/ServiceTierForTurnTest.kt` | 47,56 | – | – | 41,45,53,55,55 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/codex/TurnStartCorrelatorAndStagedLinkTest.kt` | 97,107 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/dsh/DshEventReducerTest.kt` | – | – | – | 25,33,36,39,43,50,57,63 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/dsh/DshGatewayTranscriptTest.kt` | – | – | – | 64,75,77,77,86,86,87,87,88,88,90,90,91,91,93,93,113,114,115,130,143,144,146,146,147,152,154,154,155,155,158,162,163,163,165,166,217,217,234,236,240,241,241,253,257,258,258 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/dsh/DshProtocolProfileTest.kt` | – | 24,65 | – | 64 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/engines/tools/EngineWorkspacePatchTest.kt` | 140,154,172 | 120,152,166,194,203 | – | 48,58,70,84,104 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/MemoryLibraryPluginTest.kt` | – | – | 41 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPluginTest.kt` | 84,92,100 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt` | – | – | 322,411 | 140,148,289,331,332,334,334,349,350,353,399,400,441,443,444,456,458,459,477,477,515,606 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoreTest.kt` | 497,505,573,582,676,829 | – | 159,160,161,162,162,163,163,164,164,180,181,211,213,214,215,403,403,403,406,406,406,524,825,921 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/Wave6SubagentHardeningTest.kt` | 82,172,178 | – | 92,238,239,240,306,307,310 | 49,53,55,65 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgVariantSnapshotTest.kt` | – | – | 15,16,17,18,19,20,21,22,23 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerEngineTest.kt` | – | 154 | 116,116,203,203,203 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/AcademicPackageContractTest.kt` | – | – | 198,240,263,263 | 156,157,169,171,179,182,184,187,189,191 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/BuiltInPackageMetadataContractTest.kt` | 288 | – | 87,88,114,124,143,144,158,160,261,279,310,345 | 44,58,107,110,117,119,121,138,147,150,194,235,236,236,239,240,240,250,251,253,253,258,271,274,312 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/DeepSeekWebSearchToolPkgContractTest.kt` | – | – | 94,95,96,200 | 44,46,48,51,202 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/floating/ToolPkgFloatingWindowControllerTest.kt` | – | – | 292,298,309,319,324,325,363 | 69,77,92,142,145,149,151,163,165,167,181,185,197,199,201,202,203,203,212,216,221,236,244,252,255,256,261,262,262,286,290,293,295,297,303,326,337,340,349,352,358,358,359 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/OpenAIWebSearchToolPkgContractTest.kt` | – | – | 204 | 47,49,50,50,54,62,206 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerHardeningTest.kt` | 69 | – | 68,69 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PackageScanPublicationGateTest.kt` | – | – | 29,55,56 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/SearchPackageContractTest.kt` | – | – | 165,198,283,309,309,311,311,312 | 178,182,185,188,192,195,212,213,216,216,221,222,223,225,227,258,259,262 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/StandalonePackageFilesTest.kt` | 39,58,69,86,96 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManifestSelectionTest.kt` | – | – | 16,16 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeMediaInformationParserTest.kt` | – | – | 63,64,65,66,67 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/performance/monitor/PerformanceMonitorLifecycleTest.kt` | – | – | 32 | 41,54 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/performance/monitor/PerformanceRecordsTest.kt` | 101,102,112,113 | – | 110,111 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/performance/monitor/SceneMetricParserTest.kt` | 26,41,43,74,75,76,77,110,111,112,113,115,116,117,133,137,138 | – | 36,37,38,39,98,99,163,164,165,166 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/performance/RuntimePerformanceSampleTest.kt` | 9,10,11 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicDetailPolicyTest.kt` | – | – | 48,49,50,51,64,65,75,76 | 9,48,49,50,51,61,67,72,80,84,85 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicEnhancementsTest.kt` | – | – | 41,42,44,51 | 59,60,61,64 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicImportAndLyricsTest.kt` | – | – | 47,47,48,50,50,50,50,55,55,55,55,58 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicLibraryPolicyTest.kt` | – | – | 20,20,20,20 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicListBackupTest.kt` | – | – | 25,26,27,28,28,79,80,81 | 12,28,39,39,40,40,42,42,42,43,43,43,44,44,45,45,51,53,53,53,54,61,62,62,62,63,63,65,65,88,89,90,90,90,91,94,107,108,108,108,109 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicListPolicyTest.kt` | – | – | 35,35 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicLocalLibraryTest.kt` | 27,42,47,48 | – | 26,32,33,42,43 | 20,53,53,53,66 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicLocalMetadataTest.kt` | – | – | 33,51 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicPlaybackPolicyTest.kt` | 16 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicSearchPolicyTest.kt` | – | – | 29 | 74,78,83,84,85,90,104,106 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicSettingsPolicyTest.kt` | – | – | 79,79,80,80,80 | 12,17,23,23,23,31,32,39,57,57,58,58,63,66,70,106 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicSnapshotEncodingTest.kt` | – | – | – | 18,24,24 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicSourceIpcTest.kt` | – | – | 28,53,55,61,63,67 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicSourceProtocolTest.kt` | – | – | – | 11,11,12,12,17,19,22,38,41,47,56,57 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/MusicToolPolicyTest.kt` | – | – | 23,25,27,62,74,76,77,80 | 41,43,44,49,51 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/PlayerCompanionPolicyTest.kt` | – | – | 28,29,30,31,32,43 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/PlayerHlsResourcesTest.java` | – | – | 17,27,29,35,36,37,38,38,39,39,40,41,42,48,53,54,60,62,63,63,64,66,93,112,114 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/PlayerLocalHlsTest.kt` | 52,64 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/PlayerPolicyTest.kt` | 374,375,376,377 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/runtime/PlayerMediaProxyBridgePolicyTest.kt` | – | – | 315 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/player/runtime/PlayerRuntimeProtocolPolicyTest.kt` | – | – | 207,208,209,210,211,214,340,344 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/BackgroundAppTaskManagerTest.kt` | – | – | 22,88,94,100 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/KeypadEvidenceTest.kt` | 84,108,205 | – | 31,107 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/PhoneAgentActionParserTest.kt` | – | – | 11,15,17 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/PhoneAgentLaunchTest.kt` | – | – | 57 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/PhoneAgentReplayTest.kt` | – | – | 60,76,77,201,203,204,225,229,230 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/PhoneAutomationCoordinatorTest.kt` | 257 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/PhoneAutomationSessionSafetyTest.kt` | 56,64,72,80 | – | 69 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/ScreenChoiceTest.kt` | 78 | – | 24,25,26,27,28,29,51,52,53,54,55,56,57,58,59,98 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/ScreenControlHardeningRegressionTest.kt` | 168,255,258,413,413 | – | 136,137,138,139,140,141,145,145,146,146,149,150,151,152,319,320,355,356,357,482,488,493,518,631,632,690,691,692,693,700,701,770,773,776,833 | 40,834,835 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayPolicyAndDecoderTest.kt` | – | – | 44,45,52,53 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt` | 47,48,49,50,193,213 | – | 230,231,232,233 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerDirectoryListingTest.kt` | – | – | 51,56,60,65,70,75 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ApplyFileOverwriteTest.kt` | 76,77,90 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/CancellableHttpAndToolsTest.kt` | – | – | 131,134,226,276,288,321,331,353 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ChatCallCodecTest.kt` | – | – | 12,26 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/FFmpegConversionContractTest.kt` | – | – | 35 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/FFmpegToolResultContractTest.kt` | – | – | 47,47 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/FileMediaReadPolicyTest.kt` | 19,21,44,45,46,47 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/FileResponseSummaryTest.kt` | 16,25 | – | 27 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindowTest.kt` | – | – | 18 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/FileToolResponsePolicyTest.kt` | 46,50 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalArchiveExtractionTest.kt` | 34,39,45,60,100 | – | 153,153,153,153,154,154,169 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplaceTest.kt` | 28,48 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalDirectoryCopyTest.kt` | 42 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBinTest.kt` | 39,68,72,99,113,179 | – | 99,113 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalFileSearchTest.kt` | – | – | 37,38,39 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActionsTest.kt` | 71,94,97,117,205,221,224,236,237,252,271,287,296,301 | – | 65,72,77,93,103,287 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalNoReplaceCreateTest.kt` | – | – | 45 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWriteTest.kt` | 21,35,59 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalTextDocumentTest.kt` | 22,48,56,64,70 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/MemoryToolContractAndSecurityTest.kt` | – | – | 60,552,627,636,652,661,665,666,680,690,691 | 59 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/MemoryToolSchemaTest.kt` | – | – | – | 21,21,22,36,37 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/NetworkDirectoryClientTest.kt` | 26,67 | – | 57 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/SafDocumentPathsTest.kt` | 21 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchTargetTest.kt` | – | – | 43,43 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchToolsTest.kt` | – | – | 67 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearchTest.kt` | – | – | 15,16 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/StandardWebPackagerToolsTest.kt` | – | – | – | 60,62,64,91,105,113,117,137,140,146,162,173,204,213,220,237,250,254,257,266,276,277,278,301 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/TerminalCommandRunnerTest.kt` | 137 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/UiHierarchyXmlSelectorTest.kt` | 97,103 | – | 20,21,22,23,24,25,37,37,39,51,58,86,87,88,90,95,101 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/condition/ConditionEvaluatorCollectionTest.kt` | – | – | 22 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/condition/ConditionEvaluatorTest.kt` | – | – | 96 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/javascript/ApiKeyRoundRobinTest.kt` | – | – | 47 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/javascript/JsBridgeErrorAndCancellationTest.kt` | – | – | 74,79 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/javascript/JsJavaBridgeSuspendLifecycleTest.kt` | – | – | – | 59,120,140 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/javascript/JsRuntimeConstantsContractTest.kt` | – | – | 16,16 | 16 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/javascript/ToolPkgBilibiliBridgeTest.kt` | – | – | – | 357 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/javascript/ToolPkgInvocationArgumentErrorTest.kt` | – | – | – | 19 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/mcp/MCPManagerTest.kt` | 57 | – | 70,74,75,104,107,111,127,145,146,162,198,213,229,230,244,261,311,328 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/mcp/MCPToolExecutorTest.kt` | – | – | – | 103,103,113,115,115,116,119 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/mcp/MCPToolParameterTest.kt` | – | – | 19,20,21,22,23,24 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/PackageProxyParamsTest.kt` | – | – | – | 14 | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/ProxyToolRegistrationsTest.kt` | – | – | 42 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/skill/SkillImportFilesTest.kt` | 51 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/system/DebuggerShellMonitoringTest.kt` | – | – | 50,55 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/system/ProjectionImageBitmapTest.kt` | – | – | 23,23,24,24 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/system/StandardShellExecutionTest.kt` | – | – | 67,89,95,97,101,132,158,159 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/ToolExecutorTest.kt` | – | – | 123 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/ToolRegistrationTestFixture.kt` | – | – | 21,22,24 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/ToolResponseProjectionTest.kt` | 46 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/runtime/tools/Wave2SuspendToolsCancellationTest.kt` | 234,439,550,551 | – | 134,137,192,347,348,443,552,552,553 | 453,453,454,454,479,480,480,541,541,542,548,548,553,555,556,556,561 | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeDslFailurePanelTest.kt` | 58,149,152 | – | 87,88,101,110,149,152 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeDslFilePickerRequestTest.kt` | – | – | – | 27,29,48,58,59,61,61,65,74,76,81,85,91 | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeDslScrollStateStoreTest.kt` | 88,88 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSyncTest.kt` | – | – | 40,43,46,61,64,66 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeDslWebViewControllerThreadTest.kt` | – | – | 64 | 51,55,64,86,96,104 | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/displays/VirtualDisplayCoordinateMapperTest.kt` | 88 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/markdown/BareUrlLinkifierTest.kt` | – | – | 258 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/markdown/MarkdownIncrementalCacheTest.kt` | 104 | – | 25,25,26,26,32,32,33,33,40,40,88,93,94,95,96,99,115,116,164,164,165,165,166,166 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/markdown/MarkdownSnapshotReuseTest.kt` | – | – | 18 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/markdown/MermaidPreviewHtmlTest.kt` | – | – | 11 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/common/markdown/RenderBatchCoordinatorTest.kt` | – | – | 132,159 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriBottomBarLayoutTest.kt` | 182,236,282,309 | – | 102,108,136,140,165,179,180,182,236,237,237,238,263,271,297,309 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriCompactTextFieldTest.kt` | 74,98,99,124 | – | 73,74,97,98,122,124,141,159,166,181,183 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogAndFieldContractTest.kt` | – | – | 67,68 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDrawerUnificationTest.kt` | 179,180 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt` | – | – | 46 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriLayoutTestHost.kt` | 112 | – | 42,54 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriModalDialogInteractionTest.kt` | 58 | – | 58 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriReaderChromeTest.kt` | – | – | 52,52,87,89 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriReaderThemeCompatibilityTest.kt` | – | – | 63,83 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriScrollHandleTest.kt` | – | – | 34,49,75,77 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriSearchFieldLayoutTest.kt` | 109 | – | 106,109,112,113,171 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriStateMessageLayoutTest.kt` | 43 | – | 41,43 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriTextInputDialogTest.kt` | 51,53,61,75,77,87,174 | – | 51,53,55,59,60,61,75,77,87,114,125,127,174 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/KiyoriTopBarLayoutTest.kt` | 187 | – | 88,111,111,148,148,149,150,151,186,187,215,216,217,218,226,227,242 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/components/NativeDialogHarness.kt` | 68 | – | 24,34,36,68 | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/engines/ConversationStatusProjectionTest.kt` | 114,115,132,165,166,167 | – | – | – | – | – | – |
| `apps/android/src/test/java/com/kiyori/ui/speech/SpeechEditorStateTest.kt` | 18,23,24 | – | – | – | – | – | – |
| `tools/android/test/jni_runtime/com/kiyori/platform/ai/KiyoriResponsesCore.java` | – | – | 51,52,99,104,110,118,139,146,147,164,164,164,166,166,195,208,217,241,246,247,278 | – | – | – | – |
| `tools/android/test/jni_runtime/com/kiyori/platform/anima/AnimaTokenizerBridge.java` | – | – | 16,17,18,25,26 | – | – | – | – |
| `tools/android/test/jni_runtime/com/kiyori/platform/memory/KiyoriMemoryCore.java` | – | – | 8,9 | – | – | – | – |
| `tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java` | – | – | 9,14,22,22,38,38,40,64,65,69,70,70,74,77,77,80,82,84,84,88,90,92,94,98,100,104 | – | – | – | – |

**测试/antigravity-runtime · 3 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/antigravity-runtime/src/test/java/com/kiyori/antigravityruntime/FakeCli.java` | – | – | 9 | – | – | – | – |
| `apps/antigravity-runtime/src/test/java/com/kiyori/antigravityruntime/NativeCliTest.kt` | – | – | 22,23,25,26,26,27,28,31,122 | – | – | – | – |
| `apps/antigravity-runtime/src/test/java/com/kiyori/antigravityruntime/ProbeTest.kt` | 162,163,170,185,189 | – | 61,63,64,72,79,87,94,101 | – | – | – | – |

**测试/buildSrc · 11 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/GitHubOAuthBuildConfigurationTest.kt` | – | – | 78 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/BuildAnimaQnnNativeTaskTest.kt` | – | – | 25,34,37 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/BuildRustJniTaskTest.kt` | – | – | 16 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/GenerateBundledToolPkgAssetsTaskTest.kt` | – | – | 23 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/PrepareLocalDreamRuntimeTaskTest.kt` | – | – | 48 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/PrepareMihomoRuntimeTaskTest.kt` | – | – | 35,46 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/PrepareOfficeRuntimeTaskTest.kt` | – | – | 43,51,52,53,57,59,63,65,69,71,75,78 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/PrepareRealSrRuntimeTaskTest.kt` | 30 | – | 27 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/RelocateReaderJsoupTaskTest.kt` | 25 | – | 15 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/VerifyCodexRuntimeInputsTaskTest.kt` | – | – | 15 | – | – | – | – |
| `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/VerifySingleDebugLauncherTaskTest.kt` | – | – | 33 | – | – | – | – |

**测试/codex-runtime · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/codex-runtime/src/test/java/com/kiyori/codexruntime/RuntimePolicyTest.kt` | – | – | 117 | – | – | – | – |

**测试/legado_md3 · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `tools/legado_md3/tests/ReaderJsoupTest.java` | – | – | 6,13,13 | – | – | – | – |

**测试/nightmare · 142 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/nightmare/foxlet/foxlet/src/androidTest/kotlin/io/github/yinvoker/foxlet/MultilingualDeviceTest.kt` | – | – | – | 25,26,27,31,33,45,46,48 | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/androidTest/kotlin/io/github/yinvoker/foxlet/NativeSmokeTest.kt` | – | – | 246,249,256 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/test/kotlin/io/github/yinvoker/foxlet/ClientLifecycleTest.kt` | – | – | 27,29,65,69,78,86,95,106 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/test/kotlin/io/github/yinvoker/foxlet/IdleSweeperTest.kt` | – | – | 33 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/test/kotlin/io/github/yinvoker/foxlet/ModelDownloaderTest.kt` | 199,486,513 | – | 49,75,84,112,126,133,172,196,197,198,251,252,271,274,354,354,355,373,374,375 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/test/kotlin/io/github/yinvoker/foxlet/ModelFilesTest.kt` | – | – | 74 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/test/kotlin/io/github/yinvoker/foxlet/ModelStoreTest.kt` | 78,145,147,150,260,273,292,385,502 | – | 21,27,90,90,159,159,159,159,526,561,563,564 | – | – | 94E,349E,580E,582E | – |
| `libraries/nightmare/foxlet/foxlet/src/test/kotlin/io/github/yinvoker/foxlet/RemoteIndexTest.kt` | 444,470 | – | 43,43,44,44,123,124,125,126,302 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/test/kotlin/io/github/yinvoker/foxlet/UnifiedApiTest.kt` | 259 | – | 56,84 | 305,307,310,312 | – | – | – |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/Anima2048RequestTest.kt` | – | – | 54 | – | – | – | – |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/AnimaModelPackageTest.kt` | 158,175 | – | 51,58,59,60,61,63,66,67,153,221 | 77,101,106,106,108,133,137,148,150,150,159,160,161,166,213,228,230 | – | – | – |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/GenerationLogStoreTest.kt` | 27,56,57 | – | 47,47,47,55,56,57 | 62,92,106,182 | – | – | – |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ImageGenerationCrashHistoryTest.kt` | – | – | – | – | – | 22O | – |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/InstalledModelSwitchTest.kt` | 69,70,71 | – | 63,65,69,69,70,70,71,71,71,77,81,86,94,95,96,98,98 | – | – | 43T,44T | – |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/NightmareIsolationTest.kt` | 43,58 | – | – | – | – | – | – |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/NightmareLocaleTest.kt` | – | – | 30,31 | – | – | – | – |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ResultViewerPanTest.kt` | – | – | 45,55 | – | – | – | – |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/SafetensorsQuantizationTest.kt` | – | – | 16,16,16 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/AddObjectsTest.kt` | 166,167 | – | 54,55,166,166,167,167 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/agent/AgentCanvasTest.kt` | 80,93,97 | – | 62,80,81,82,90,93,93,96,97,97 | 40,104 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/agent/AgentTest.kt` | – | – | 64,64,74,82,83,83 | 21,24,25,26,29,35,42,46,46,47,64,83,110,121,121,121 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/agent/ChatFitTest.kt` | – | – | – | 34,37,37,38,39 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/api/ApiTest.kt` | 153,201,202,203,204,205,211,219,231,232 | – | 51,54,93,160,161,162,164,165,201,201,202,202,203,203,204,204,205,205,211,211,219,219,231,231,232,232 | 157 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/BackendFailureReasonTest.kt` | 75,164,186,211,227 | – | 42,42,43,43,44,44,45,45,46,46,47,76,95,95,95,111,150,150,154,154,162,162,169,169,170,170,171,171,172,172,199,199,200,200,210,210,218,218,219,219 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/BatchChoicesTest.kt` | – | – | 25 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/BatchParamsTest.kt` | 108,112,171 | – | 53,54,55 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/BatchTest.kt` | – | – | 147 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/BlankDiagnosisTest.kt` | 171,173 | – | 96,98,102 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/BlankPictureTest.kt` | – | – | 24,31 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/CannyTest.kt` | – | – | 19,44,45,46 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/BeforeAfterPortTest.kt` | – | – | 21,32 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/CanvasGeometryTest.kt` | 103,136,144,155,177 | – | 217,219,219 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/CanvasScreenshotTest.kt` | – | – | 525,553,578,614,675,712,749,782,800,835,857,883,940,965,1004,1026,1157,1319,1358,1380,1416,1492,1568,1601 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/CanvasStateTest.kt` | 249,250,264,336,376,391,448,461,496,497,519,520,567,600,747,792,795,796,1022,1027,1126,1169,1183,1186,1197,1201,1212 | – | 194,249,249,250,250,264,264,291,320,335,336,337,376,376,391,391,448,448,461,461,496,496,497,519,519,520,520,567,626,626,747,795,839,923,941,1123,1126,1169,1183,1186,1201,1212,1245,1247,1248,1275,1276,1277,1302,1303,1304,1305 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/CropRectTest.kt` | 185 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/DescribeDialogTest.kt` | 72 | – | 43,56 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/FaceEditSheetTest.kt` | – | – | 45,71 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/H3ReferenceNoteTest.kt` | – | – | 35 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/ModelSwapDialogTest.kt` | 50 | – | 190,272 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/NarrowPhoneTest.kt` | – | – | 112 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/PromptToolbarTest.kt` | – | – | 47 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/ReferencePortsTest.kt` | – | – | 40,51,52,53,54 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/ReferencePreviewTest.kt` | 64 | – | 17 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/ReferencesRowScreenshotTest.kt` | – | – | 30,30 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/RenameNodeTest.kt` | 53,53,56,56,144,167,188,208 | – | 48,49,53,53,56,56,63,64,65,66,67,107,200,241,254,254,258,267,267 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/ResetDefaultsTest.kt` | – | – | 29,30,31,32,33,34,35,36,38,52,54,62,71 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/RunStepLabelTest.kt` | – | – | 21 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/SwapWiringTest.kt` | 40,52,53,63,65,66,68,76,77,104,111,126,129,132,150,151,153,157,169,171,174,188,189,191,194,222 | – | 40,40,53,65,65,66,66,68,68,77,77,104,104,115,129,129,132,132,150,150,153,153,157,157,169,169,171,171,174,174,188,188,189,189,191,191,194,195,196,222,224,225,226 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/VideoGraphTest.kt` | – | – | 43,45,57,68,84,91,204,206,208,209,466 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/WorkflowIoTest.kt` | 72,73,74,100,101,182,320,328,328,336,336,351,351,360,374,382,417,424 | – | 72,72,73,73,74,74,100,100,101,101,124,125,128,134,135,136,137,180,184,185,189,190,191,205,208,229,230,259,260,291,291,292,292,307,307,308,308,320,446,487,489,490,491,496,539,540,545,549,569,613,615,620,645,646 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/WorkflowStoreTest.kt` | 39,42,44,45,103 | – | 42,42,44,45,47 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ChipTempsTest.kt` | 23 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ColorToolsTest.kt` | – | – | 15,15,17,17,17,17,17,17,17,17,17,36,36,37,37,54,54,54,54,55 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ContextKeyRetargetTest.kt` | 72,90,132,158,163,164,165,178,179,186,192,219,221,222,245,248,249,257,262,269,275,287,290,291,310,313,314,317,317,327,330 | – | 52,53,54,88,92,94,135,163,163,164,164,165,165,179,221,221,222,222,248,248,249,249,262,290,290,291,291,313,313,314,314,317,317,330,330 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/CrashReportTest.kt` | – | – | 19,23,62,62,63,63,91 | – | – | 64T,65T,131T,132T,135E | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/CustomModelsTest.kt` | 226,227,294,295,372,372,385,422,426 | – | 44,159 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/DeriveSizesTest.kt` | 92,107,109,110,111,118,119 | – | 32,54,92,92,107,107,109,109,110,110,111,111,118,118,119,119,142,145,172,192,193 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/DetailerTest.kt` | 85,92,122 | – | 19,19,37,39,52,53,87,88,88,89,89,89,89,89,89,93,93,125,126 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/DialogGoldenTest.kt` | – | – | 128,160 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/DitGpuTest.kt` | 22,41,69 | – | 92,94,95,96,99,100,101,105,106,110 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/DitImportTest.kt` | 122,140,318,318,365,369,394,426,510,510 | – | 34,73,172,190,193,287,288,414 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/DitRefLogTest.kt` | 134,166,171 | – | 56,57,81 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/DitSpeedEnvTest.kt` | 11 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ErrorReportTest.kt` | 123,124,125,134 | – | 21,21,21,26,29,31,31,31,35,60,85,85,103,103,145,145,148,148 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/EsrganImportTest.kt` | – | – | 50 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ExecutorTest.kt` | 309,309,358,358,395,395,403,403,411,411,435,435,462,462 | – | 27,27,37,188,499,502,503,504,518,519,528,529,780,780,820,820,875,876,949 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/FastIdle.kt` | – | – | 11,22,67,71 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/Flux1FamilyTest.kt` | 37,55 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/Fp8WidenTest.kt` | – | – | 116,142,143 | 23,23,26,26,27,40,44,44,73,74,76,81,82,82,82,86,86,125,127,129 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/FramingTest.kt` | 93 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/FusedSamplerTest.kt` | 374,399,492,542,578,588 | – | 48,176,419,420,487,530,537,618,642 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/GgufCompleteTest.kt` | 51 | – | 24,24 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/GgufWidenTest.kt` | 76 | – | 30,33,39,39,40,45,45,46,56,56,71,72,73,74,87,88,92,94,94,96,103,140 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/HostSurfaceTest.kt` | 66,66,67,67,79,79,101,101,109,109,116,116,131,132,148,148,163,163,176,189,189 | – | 131,132,176 | 52,54,63,127,130,143,158,172,176,186,201,204 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ImageCaptionTest.kt` | 64 | – | 40,48,48,87,88 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ImageOpsTest.kt` | 44,68,68,125,125,134,134,213,213,229 | – | 44,229 | 44,53 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ImageStoreTest.kt` | – | – | 114,126,127,140,140,143,144 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ImportBudgetTest.kt` | 10,30 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/InpaintCropTest.kt` | 27,40,47 | – | 30,31,33,33,34,34,41,41,48,49,50,89,100,100,102,102,103,103,104,104,104 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/Int8GgufTest.kt` | 48,228,228,236,236 | – | 36,36,36,36,36,38,38,40,40,53,54,64,64,64,64,64,64,74,80,102,102,106,108,108,136,195,195 | 82,86,86,86,174,207 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LoadReadoutTest.kt` | 153 | – | 26,164 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LocalDreamModelsTest.kt` | 49,65,73,78,96,99,100,105,106 | – | 96,96,99,100,101,102,103 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LoraAutocompleteTest.kt` | 24,33 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LoraBrowserScreenshotTest.kt` | 33,33 | – | 67 | 35,35 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LoraCleanTest.kt` | – | – | 21 | 23,24,28,28,29,30,46,60,61,62,63,63,65,65,94,95,95,96,97,97,102,102 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LoraNotesTest.kt` | – | – | 27,28 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LoraParamTest.kt` | 78,78 | – | 42,43,61,62 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LoraSourcesTest.kt` | 27,27,45,46,47,47,50,56,70,73 | – | – | 29,29,62,68 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LoraSpecTest.kt` | 93,94,95,96,97 | – | 12,62,64 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/MaskLayersTest.kt` | 161,251 | – | 112,117,128,130,137,163,164,252,254 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/MaskTest.kt` | – | – | 14,56,57,58,61,64,65,76,77,304,341,342,368,370,373,374,378,379,379,395,396 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ModelCatalogTest.kt` | 70,82,83,93,313,314,343,350,355,381,388,389,403,404,424,425,442,459,468,469,517,518,520,521,522,524,525,526,527,528,529,533,535,535,537,545,550,551,552,562,565,580,585,592,602,605,616,619,625,638,639,640,641,642,652,653,728,770 | – | 94,309,686,708 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ModelFeaturesTest.kt` | 66,78,83,85,86 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ModelLabelTest.kt` | – | – | 54,54 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ModelsScreenshotTest.kt` | 259,286,286 | – | 36,315,342,343,462,472 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ModelStorageTest.kt` | 21 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/Moss4StepCatalogTest.kt` | 19,69 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/MossLayoutTest.kt` | 22,23,54,64,65,76 | – | – | 23,24,24,24,54,55,55,55 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/MxFp8GgufTest.kt` | – | – | 26,33,34,35,36,38,40,84,87 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/NewPictureResetTest.kt` | – | – | 37,44,45,52 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/NodeNameTest.kt` | 64,68,74,83 | – | 59 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/NodeStripOrderTest.kt` | – | – | 13 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/NoHmxChipTest.kt` | 23,31,41,48,59,60,61 | – | 78,79,81,89,89,93,93,95,95,99,99 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/npu/FrameInterpTest.kt` | 72 | – | 37,75 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/npu/H3NodeTest.kt` | 270,271,290,306,315 | – | 128,129,133,133,133,136,236,244 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/npu/MotionTrackTest.kt` | 72,83 | – | 17,34,34,34,75,76,78,78,79,79,80,80,81,81,84,84,84,84,109,109,109,112,112,112,112,112,112 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/npu/VideoPromptsTest.kt` | – | – | 37 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/npu/WanA14Test.kt` | 213,245 | – | 64,65,77,78,79,81,135,136,138,139,151,152,153,223 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/npu/WanPartsTest.kt` | – | – | 40,41,42,56,65,65,66,66,74,74 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/NpuSpaceTest.kt` | 19,33,42,44 | – | 30,31,41 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ParallelFetchTest.kt` | – | – | 20,84,103,107,108,108,114 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/PluginInstallerTest.kt` | 100,100,119,119,126,126 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/PluginTest.kt` | 89,90,125,125,133,133,171,171 | – | 85,86,89,90,93,94,117,162,182 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/PreviewSigTest.kt` | 70,72,80,84,99,101 | – | 148,157,161,169 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/PromptTagsTest.kt` | – | – | 43 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/PromptTokensTest.kt` | – | – | 45 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/PromptTranslateTest.kt` | – | – | 40,42 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/RecipeModelTest.kt` | 79,103,108,165,272,359,390 | – | 71,105,134,143,160,167,206,274,276,357,362,365,378,379,385,394,396,396 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ResolutionTest.kt` | 49,123,207,406,452,473,487,505,561,583,584,585 | – | 10,13,215,216,364,378,384,393,423,456,457,460,469,477,478,490,492,508 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ResultFlowOutputTest.kt` | 48,60 | – | 35,46,49,59,60 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ResultsDeleteTest.kt` | – | – | 64,66,73,75,76,78,114 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ResultsFullscreenTest.kt` | – | – | 76 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ResultsStoreTest.kt` | 50,53,54,94,127,133,259,260 | – | 53,54,76,77,111,156,219 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/SafetensorsGgufTest.kt` | – | – | 20,21,111,118,171,187 | 34,38,38,39,239,241,241,241,253,253,253,254 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/SchedulerTest.kt` | – | – | 26 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/SdxlSwapControlTest.kt` | 23,28,29,30,33,35,45,46,48 | – | – | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/segment/AutoMaskTest.kt` | – | – | 13 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/segment/ParseMaskTest.kt` | 23,24,25,79,92,118,119,132,134 | – | 14,27,30,37,40,43,80,93,94,115,124,125,138,139 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/SparseFile.kt` | – | – | 9 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/SwapFlowTest.kt` | 40,59,79,92,107 | – | 53,54,55,56,62,63,66,85,86,87,88,95,102,104,117,121,125,134,134,136,136 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/SwapPictureFramingTest.kt` | 30,41,51,91,92,93,100,101,108 | – | 90,91,91,92,92,93,93,100,100,101,101,108,108,116 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/TagDictionaryTest.kt` | 59,64,77 | – | 22 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/TemplateLoraTest.kt` | 331,434,453,454 | – | 28,139,148,152,152,153,153,154,196,196,198,198,199,199,200,200,201,201,207,207,208,208,233,233,261,265,265,266,266,301,301,302,302,304,305,306,306,417,418,421,421,422,422,445 | 33,45,47,48,74,76,77,79,81,345,346,346,347,348,348,349 | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ui/AgentChatTest.kt` | – | – | 54,55,56 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ui/SwipeTabsTest.kt` | – | – | 23 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ui/VideoDeleteConfirmTest.kt` | – | – | 101 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/UltraFixTest.kt` | 54,69 | – | 54,69 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/UnknownChipGateTest.kt` | 39,71,74,136,142 | – | 198 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/UpscaleScaleTest.kt` | – | – | 9,37 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/UseUpscalerTest.kt` | 28 | – | 30,31,39 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/VPredictionLaunchTest.kt` | – | – | 32 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/WorkflowRestoreTest.kt` | – | – | 22,43,100,143,248,248,253,253 | – | – | 292T,293T | – |

**测试/reader · 214 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/reader/app/src/androidTest/java/io/legado/app/AndroidJsTest.kt` | – | – | 71,77 | – | – | – | – |
| `libraries/reader/app/src/androidTest/java/io/legado/app/ExampleInstrumentedTest.kt` | 31 | – | 14 | – | – | – | – |
| `libraries/reader/app/src/androidTest/java/io/legado/app/feature/manga/translation/MangaAiGeometryInstrumentedTest.kt` | 41,117 | – | 49 | – | – | – | – |
| `libraries/reader/app/src/androidTest/java/io/legado/app/feature/manga/translation/MangaCloudOcrInstrumentedTest.kt` | 40 | – | 29,30 | – | – | – | – |
| `libraries/reader/app/src/androidTest/java/io/legado/app/feature/manga/translation/MangaLayoutInstrumentedTest.kt` | 59 | – | 40,55,56 | – | – | – | – |
| `libraries/reader/app/src/androidTest/java/io/legado/app/feature/manga/translation/MangaSmartCompositionInstrumentedTest.kt` | 107 | – | 63,63 | – | – | – | – |
| `libraries/reader/app/src/androidTest/java/io/legado/app/feature/reader/platform/googlecurl/GoogleCurlRendererDeviceTest.kt` | – | – | 41,52,56,56,60,64 | – | – | – | – |
| `libraries/reader/app/src/androidTest/java/io/legado/app/help/coil/MangaWebtoonRegionInstrumentedTest.kt` | – | – | 147,148 | – | – | – | – |
| `libraries/reader/app/src/androidTest/java/io/legado/app/UpdateTest.kt` | – | – | – | 25,42 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/core/ui/morph/BookMorphTest.kt` | – | – | 39,49,226,290 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/core/ui/player/PlayerMorphHostInteractionTest.kt` | – | – | 78 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/dao/BookShelfIntroQueryTest.kt` | 84 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/entities/HttpTTSJsonImportTest.kt` | – | 21 | – | 21 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ai/AiHandlerSupportTest.kt` | – | – | 43,44 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ai/AiImageInputTest.kt` | – | – | 15,16,17,21,22,22,23,23,23,24,25,25,26,26,30,31,31,32,33 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ai/AiImageProfileTest.kt` | 30,32,46 | – | 18,18,19,19,20,20 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ai/AiImageRepositoryTest.kt` | 21,25,44,114 | – | 32,33,33,39,42,45,48,102,115 | 31,39,42,45,47,69,71,73,77,79 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ai/AiSseCancellationTest.kt` | – | – | – | – | – | 172T,173T | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ai/DeepSeekReasoningRequestTest.kt` | – | – | 30,41,42,43,46,52,55,69,70,75,78,86 | 24 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ai/OpenAiChatThinkingTest.kt` | – | – | 18,27,61 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/BookshelfSettingsMappingTest.kt` | – | – | 17 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/DictionaryRepositoryImplTest.kt` | – | – | 58 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/HighlightRuleAssetTransferTest.kt` | – | – | 68,69,70,71,93,94,95 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/HighlightRuleSanitizeTest.kt` | – | – | 78 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/HttpTtsCompatibilityRepositoryTest.kt` | – | – | 51,62,74,84 | 122 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/LocalUiStatusMigrationTest.kt` | – | – | 28,48 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaAiAnalysisTest.kt` | 31,32,33,34,37,45,59,60,75,86,97,98,108,115 | – | 111 | 109 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaAiAnchorsTest.kt` | 25,34,50,53,84,103,107,110,118 | – | 181,181 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaAiCropsTest.kt` | 51,71,73 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaAiResponseRecoveryTest.kt` | 24 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaAiTypesetterTest.kt` | 46,90,123,163,180,196,221 | – | 172,172 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaBackgroundGroupsTest.kt` | – | – | 19,19,19,19,22,23,24,24,24,24 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaBubbleOutlineTest.kt` | 32 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrSignatureTest.kt` | 12,18,20,23 | – | 21,22 | 11 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrTest.kt` | 39,70,80 | – | 70,85,138,139,205,206,208,209 | 28 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaContainerGeometryTest.kt` | 93,101,102,107 | – | 63,63 | 95 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaGoogleTranslatorTest.kt` | – | – | 35,44,48 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaImageEditorTest.kt` | 63 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaOcrPreprocessorTest.kt` | 51,88,90 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaPageComposerTest.kt` | 81,111,158,239,263,418,447,459 | – | 66,67,123,123,124,125,473,473 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaShapeTextLayoutTest.kt` | – | – | 21,21,156,299 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaSourceInkCleanupTest.kt` | – | – | 24,25,29,30,31,42,52,53,57,58,102,103 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaSourceQuadTest.kt` | 27,47 | – | 31,31,32,32 | 23,53 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTextTypesetterTest.kt` | 67 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationImagesTest.kt` | 33,33,131,132 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepositoryTest.kt` | 210,377,379,409,411,415,425,521,590,590,812,864,864,876,876,880,880,909,909,973,973,984,1204,1204,1243,1245,1285,1288,1299,1301,1324,1337,1364,1364,1401,1401,1413,1413,1427,1428,1488,1488,1506,1516 | – | 94,94,94,357,358,359,527,528,529,818,822,826,853,854,1272,1273 | 541,911,913,923,975,977,982 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ReadRecordRepositoryTest.kt` | 53,60,204 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ReadSettingsGatewayCoverageTest.kt` | – | – | 73,74 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ReadSettingsMappingTest.kt` | 51 | – | 30,31 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ReadStyleThemeTransferTest.kt` | 83,95,124,131 | 137 | 152,157,158,158,159,159 | 135 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ShowBrightnessViewMigrationTest.kt` | – | – | 25,33 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/ThemePackageSettingsMappingTest.kt` | – | – | 40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,57,59,60,61,62,63 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/manga/MangaAiGeometryTest.kt` | 28 | – | 19 | 15 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/manga/MangaAiTypesettingTest.kt` | 26,27,36,38,42,83,84,103,105,114,120 | – | 80 | 29 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/manga/MangaOcrOptionsTest.kt` | – | – | – | 8,22 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/manga/MangaSettingsRelevanceTest.kt` | – | – | 24,30,37,43,54,63,70,72,81,82,87,92,93,101,102,110,111,124,125,126 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/manga/MangaTranslationPipelineTest.kt` | – | – | – | 72 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/manga/MangaTranslationTest.kt` | – | – | – | 9,13 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/readaloud/CloudTtsVoiceConfigTest.kt` | – | – | – | 10 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueueTest.kt` | – | – | 90 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/settings/ReadStyleStateRevisionTest.kt` | – | – | 11 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/TextProjectionTest.kt` | – | – | 25,59 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/model/TranslationResultPreviewParserTest.kt` | – | – | 13 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/usecase/ApplyBookshelfAutoGroupPlanUseCaseTest.kt` | 40 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/usecase/GenerateBookshelfAutoGroupPlanUseCaseTest.kt` | – | – | 68,69 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/domain/usecase/SaveMarkingUseCaseTest.kt` | 49,52,75,187 | – | 229,229 | 49,52,75,187 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderAppearanceAndLocaleSyncTest.kt` | 158 | – | 134,135,136,138,139,140,142,143,145,148,151 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderDeepLinkAndChromeTest.kt` | 140,154,168,182 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderDocumentReadTest.kt` | – | – | 60,209 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderMarkdownCompatibilityTest.kt` | – | – | 29 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ExampleUnitTest.kt` | – | – | 10 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/explore/ExploreKindSelectSheetTest.kt` | – | – | 112 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/explore/ExploreMainSelectionTest.kt` | – | – | 34,72,73 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/explore/ExploreMainViewModelTest.kt` | – | – | 156 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/manga/translation/MangaTranslationSheetTest.kt` | 322 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/manga/translation/MangaTranslationViewModelTest.kt` | 359,402,412,465,481,495,506,517,557,614,615,616,622,622,623,625,664 | – | 61,66,68,78,88,89,108,123,124,126,259,261,299,316,317,373,418,434,469,496,507,522,528,535,547,581,584,594,598,601,631,634,640,665 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/components/ioscurl/IosCurlTurnTest.kt` | – | – | – | 105 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/accessibility/ReaderAccessibilityPolicyTest.kt` | 21,31,33 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ChineseLineBreakerTest.kt` | – | – | 85,85,182,186,284,285,297,297,297,297,299,299,300,300 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderBottomJustifyTest.kt` | – | – | 106,113 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderChapterBlockMeasurerTest.kt` | 167,168,169,514,552,554,574,604,605 | – | 44,161,238,239,240,264,265,266,313,334,480,550,551,552,553,554,634,635,636,637 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderDoublePageTest.kt` | 96 | – | 38,39,40,41 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderImageOptionsTest.kt` | – | – | 78,79,80,81,98,99 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderIndentTest.kt` | 59,60 | – | 12 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderLineSpacingTest.kt` | – | – | 93,94,95 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderLongImageScrollTest.kt` | – | – | 30 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderPaginatorTest.kt` | – | – | 48,324,337,337,540,661,662,727,727,895,895,1001,1005,1006,1007,1008,1010,1011,1044,1045,1048,1049,1100,1101 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderPunctuationLayoutTest.kt` | – | – | 147,151 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderSingleImageTest.kt` | 42,50,183 | – | 122,126,131 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderVolumeTitlePageTest.kt` | – | – | 44 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/model/ReaderBookmarkBadgeTest.kt` | 31 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/model/ReaderBookmarkPageTest.kt` | 20 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/model/ReaderImageDrawLayoutTest.kt` | 12,22,42,53,67,71 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/model/ReaderNineSliceLayoutTest.kt` | – | – | 76,101,141,143,144,144,145,146,148,149,191,192,243,244,286,299 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/model/ReaderPageColorTransformTest.kt` | – | – | 32,33,56,57,99,100,101 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/model/ReaderPageTest.kt` | – | – | 23,24 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigatorTest.kt` | 98,124 | – | 124,179,196,212,230 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/readaloud/ReaderReadAloudChapterTest.kt` | – | – | 41,42,43 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSelectionTest.kt` | 53,59,63,67,96,115,122,244,250,256,258,271,335,351 | – | 25,310,311 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSelectionViewportLayoutTest.kt` | 59,86 | – | 90 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/semantic/ReaderSemanticConsumersTest.kt` | 50,53,56 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/source/ReaderBodyOnlyFilterTest.kt` | – | – | 21,35,49 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/source/ReaderChapterSourceParserTest.kt` | – | – | 36,38,39,57,58 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/style/ReaderBackgroundBoundsTest.kt` | – | – | 51,52,91,111,112,126,127,128,151,152,178 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/style/ReaderCharacterStyleTest.kt` | – | – | 17 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/transition/googlecurl/GoogleCurlGeometryTest.kt` | – | – | 15,16,20,32,33,49,49,52,53,53,56,57,65,68 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/CurlMeshCompatibilityTest.kt` | – | – | 23,27,44,46,47,49,56,60,64,111,111,112,112,113,113,114,114,115,116,117,118,119,123 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/transition/PageCurlGeometryTest.kt` | 20,29,66,67,77,78,151,152 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/transition/ReaderAdditionalTransitionsTest.kt` | – | – | – | 20 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/transition/ReaderPageTransitionTest.kt` | 24,47,116,128,213 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/legacy/LegacyReaderImageOptionsResolverTest.kt` | 27,29,35,44,47,54,56,64,90,106,117 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/platform/AndroidReaderHtmlSourceResolverTest.kt` | – | – | 160,161,162 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/platform/JsoupReaderPresentationParserTest.kt` | 16,136,141,151,156 | – | 29,30,31,32,92,93,94,117,128,148 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/platform/ReaderAndroidPaintFactoryTest.kt` | 66 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/platform/ReaderBookmarkBadgeRendererTest.kt` | 37,65,79,83 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/platform/ReaderSubtitleMetricsTest.kt` | – | – | 44,45,46,47,48,49,50,60,61,62 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/reader/platform/ReaderTextBackgroundLoaderTest.kt` | 42,60,62 | – | – | – | – | 57E | – |
| `libraries/reader/app/src/test/java/io/legado/app/feature/settings/manga/MangaConfigViewModelTest.kt` | – | – | 51 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/book/BookHelpChapterCacheTest.kt` | 48 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/book/BookHelpImageFileTest.kt` | 299 | – | 97,108 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/book/BookImageFileStoreTest.kt` | 63,251,269,281,298 | – | 108 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/book/ContentProcessorSemanticIntegrationTest.kt` | 361,373,449 | 489 | 128,128,128,129,129,134,151,154,156,158,160,169,172,187,192,210,229,268,282,305,316,317,329,340,356,371,383,399,404,421,454,481,483 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/book/MixedContentSegmentsTest.kt` | 23,24,25,26,27 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/coil/MangaAndroidRegionDecoderTest.kt` | – | – | 94,113,127,130,131 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/coil/MangaFileRequestTest.kt` | 83,201,202,212,221,354 | – | 140,141,195,196,197,287,291,346,347,356,394,402,403,404,405,429 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/coil/MangaImageDimensionsTest.kt` | 40,43,45,47,66 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/coil/MangaPrefetchRequestsTest.kt` | – | – | 54,56,56,56,59,59,59,59,59,59 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/coil/MangaRegionDecoderContractTest.kt` | – | – | 22 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/coil/MangaWebtoonTilesTest.kt` | – | – | 91,92 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/config/BubbleDirectoryTransactionTest.kt` | 39,72,91,147 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/config/ReadBookConfigDependencyDirectionTest.kt` | – | – | 56,77,80,83 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/config/ReadConfigJsonRoundTripTest.kt` | – | – | – | 47,68,82 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/FontLoaderTest.kt` | 45 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/AiCastIdentityTest.kt` | – | – | 13 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/CastQuoteTrackerNestingTest.kt` | 57,58 | – | 73,73,74,74 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/CastSilentUnitDropTest.kt` | – | – | 61,62 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/CastSpeechOverlayPieceSplitTest.kt` | 30,31,32,33,141 | – | 95,107,168,177 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/CastVoicePickerTest.kt` | – | – | 38,38 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/RegexCastRuleStoreCompileTest.kt` | 15,21,27,29,35,37,43 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/RegexCastSplitterTest.kt` | – | – | 33,40,41,61,63,70 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/VoicePoolTransferMultiTtsTest.kt` | 67,72,78,84 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/HttpTtsAudioSynthesizerTest.kt` | 103,110,116 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/HttpTtsEmotionMapperTest.kt` | – | – | 15,19,20,25 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStoreProgressTest.kt` | – | – | 76 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/segment/RuleBasedSpeechSegmenterTest.kt` | – | – | 25,26 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/speech/HttpTtsCatalogParserTest.kt` | – | – | 22,23,24,56,66,88,118,119,120,121,131 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/storage/BookRestorePlannerTest.kt` | – | – | 166 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/storage/NormalizeConfigMapTest.kt` | – | – | 18,19,52,71,81,97,98,99,110,111,120 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/help/webView/WebViewDataCleanerTest.kt` | 43 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/JsTest.kt` | – | – | 32,38,57,87,87,88,92,103,114 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/analyzeRule/AnalyzeRuleFastPathReproTest.kt` | 53 | – | 18,29,76 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/analyzeRule/AnalyzeUrlPagingTest.kt` | – | – | 42 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/CacheBookModelResumeTest.kt` | – | – | 187 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/localBook/ImportChunksTest.kt` | – | – | 69,82 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalBookSemanticHtmlTest.kt` | 91,104,148,165,168,210,227,231,232,233 | – | 87,201,266,273 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/localBook/MobiFileCssTest.kt` | 15,32,57,68 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/localBook/ReaderEpubFileContractTest.kt` | 22,27 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/ReadAloudStopServiceTest.kt` | – | – | 43 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/ReadBookProgressUploadTest.kt` | 96 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/model/webBook/RelatedBooksTest.kt` | – | – | 46,47,48 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ReaderScriptBoundaryTest.kt` | 80 | – | 100,102,108,118,179 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/RhinoContextEntryTest.kt` | – | – | 93 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/service/HttpReadAloudParagraphResumeTest.kt` | 110,212 | – | 104,110,215 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/service/readaloud/ReadAloudBookSessionTest.kt` | 148,150 | – | 100,112,134,152,165 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/service/ReadAloudChapterStopProgressTest.kt` | 161 | – | 72,184 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/service/ReadAloudMediaSeekServiceTest.kt` | – | – | 60,186 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/service/TTSReadAloudProgressTest.kt` | – | – | 90 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/service/TTSReadAloudSpeechWindowServiceTest.kt` | 158 | – | 81,82 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/support/InMemoryAppDatabaseFixture.kt` | – | – | 18,22 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/support/ReaderSemanticFixtures.kt` | – | – | 12 | 11 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/audio/AudioPlayViewModelInitializationTest.kt` | – | – | 79 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/explore/ExploreShowPageParamTest.kt` | – | – | – | 15,24 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaColorFilterTest.kt` | – | – | 11,11,11,12,12,20,20,21,21,22,34,34,35,35,36 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderInteractionTest.kt` | – | – | 134,135,143,144,297 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderScreenLayoutTest.kt` | – | – | 99,101,102,105,112,116,228,229,384,422,433,440,452,474,483 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderViewModelNavigationTest.kt` | – | – | 107,114,162,180 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaWebtoonRowTest.kt` | 134,136,136 | – | 134,149 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/LegacyConfigUpdateActionsTest.kt` | – | – | 8 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/pageestimate/WholeBookPageCoordinatorTest.kt` | – | – | 364 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReadBookCallbackBoundaryTest.kt` | – | – | 53 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReadBookDomainSplitBoundaryTest.kt` | – | – | 15,218,261,264 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReaderConfigSnapshotInvariantTest.kt` | – | – | 13,40,65,81 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/sheet/SheetGlobalConfigReadTest.kt` | – | – | 25,29,63 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ThemeListSelectionTest.kt` | – | – | 85,85 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/readaloud/cache/TtsCacheLogKeyTest.kt` | – | – | 24,25,25 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/readaloud/casting/BookVoiceCastingListTest.kt` | 92 | – | 64 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/readaloud/morph/PlayerMorphFramesTest.kt` | 38,39,72,120,121,135,136,208,209,210,214,221,230,239,252,270,296,309,314,330,348,371,395,396 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/readaloud/ReadAloudBarCapsuleInteractionTest.kt` | – | – | 76 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/searchContent/SearchContentHistoryRecordingTest.kt` | – | – | – | – | – | 100T,101T,111T,113T | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/source/manage/BookSourceReorderScreenTest.kt` | – | – | 88 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/toc/TocCacheRenameTest.kt` | 57,77 | – | 71 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/toc/TocTitleCacheTest.kt` | – | – | 24,26,27,35 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/book/video/VideoPlaySessionTest.kt` | 207,543 | – | 318,543,562 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/config/ai/AiImageProviderViewModelTest.kt` | 51,52,55,55,56,56 | – | 38,39 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/main/bookshelf/BookshelfCoverPreloadTest.kt` | – | – | 41,44,45,46,47 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/main/MainAdaptiveLayoutTest.kt` | – | – | 49,50,51 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/main/MainBookPageOverlayBackTest.kt` | – | – | 33 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/main/MainBookPageRoutesTest.kt` | – | – | 73 | 60 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/main/MainIntentTest.kt` | – | – | – | 24,33 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/main/MainNavRouteRegistryTest.kt` | – | – | 20,36,87,89,92,92,95,97 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/main/MainPlayerRouteRestoreTest.kt` | – | – | – | 14,24 | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/main/ModalOverlayBackInteractionTest.kt` | – | – | 50 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/main/ModalOverlaySceneStrategyTest.kt` | 57 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/theme/LoadCustomFontTest.kt` | 63,95 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/theme/ReaderPresentationTest.kt` | 81 | – | 127,128 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/theme/ReaderRefinementPresentationTest.kt` | 97 | – | – | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/AccessibilityRegressionTest.kt` | – | – | 193,194,199 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/AppScaffoldInsetsTest.kt` | 211 | – | 64 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/FloatingBottomBarInteractionTest.kt` | – | – | 56 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/menuItem/RoundDropdownMenuLazyTest.kt` | – | – | 71 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/text/HtmlParserTest.kt` | – | – | 39,40,48 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/TopBarActionButtonInteractionTest.kt` | – | – | 53 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/ui/widget/dialog/BottomWebViewDialogTest.kt` | – | – | 131,133,134,135,152,153 | – | – | – | – |
| `libraries/reader/app/src/test/java/io/legado/app/web/LegadoReaderCompatibilityTest.kt` | 118,128,156,157,158,166 | – | 98,102,110,117,146,146,155,165 | 98,102,110,117,140,144,155,165 | – | – | – |

**测试/shower · 5 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `tools/shower/app/src/androidTest/java/com/ai/assistance/shower/ExampleInstrumentedTest.kt` | – | – | 12 | – | – | – | – |
| `tools/shower/app/src/test/java/com/ai/assistance/shower/AutomationImePolicyTest.java` | – | – | 35 | – | – | – | – |
| `tools/shower/app/src/test/java/com/ai/assistance/shower/DisplaySemanticEngineTest.java` | – | – | 14,15 | – | – | – | – |
| `tools/shower/app/src/test/java/com/ai/assistance/shower/ExampleUnitTest.kt` | – | – | 9 | – | – | – | – |
| `tools/shower/app/src/test/java/com/ai/assistance/shower/PageDispatchIdentityTest.java` | – | – | 21,165,165,165,165,177,200,202,202,205,205,220,284,294,304,314,339,351,388 | – | – | – | – |

**测试/webtoapp · 238 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/webtoapp/src/test/java/com/webtoapp/embedded/AppStudioPolicyTest.kt` | 80,86,178,191 | – | – | 54,56,174 | – | – | – |
| `libraries/webtoapp/src/test/java/com/webtoapp/embedded/WebToAppSigningMigrationTest.kt` | 19,30 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/androidTest/java/com/webtoapp/core/apkbuilder/AndroidTvExportTest.kt` | 94 | – | 116,117,118 | 54,56,56,57,58,119,120,122,127,128,134 | – | – | – |
| `libraries/webtoapp/upstream/app/src/androidTest/java/com/webtoapp/core/apkbuilder/FdroidCronetExportTest.kt` | – | – | 43 | 46 | – | – | – |
| `libraries/webtoapp/upstream/app/src/androidTest/java/com/webtoapp/core/crypto/LargeAssetStreamingInstrumentedTest.kt` | – | – | 61,62,63,64,175 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/androidTest/java/com/webtoapp/core/webview/BridgedXhrResponseTypeInstrumentedTest.kt` | – | – | 151,156,200 | 138,162 | – | 135T,136T | – |
| `libraries/webtoapp/upstream/app/src/androidTest/java/com/webtoapp/core/webview/LargeGltfLoadInstrumentedTest.kt` | – | – | 116,117,160,165 | 170 | – | 135O,138T,141E,148T | – |
| `libraries/webtoapp/upstream/app/src/androidTest/java/com/webtoapp/core/webview/PageZoomInstrumentedTest.kt` | – | – | – | 37,38,131,143 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/ActivationCodeTest.kt` | 71 | – | – | 19,30,36,60,69 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/ActivationCodeTest2.kt` | 13,22,31,41,69,91 | – | – | 11,20,29,39,48,54,60,67,89 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/ActivationExpiryTest.kt` | 120 | – | 88,103,112 | 117,133 | – | 54C,69C,79C,93C | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/ActivationRelaunchTest.kt` | 237 | – | 68,126,146,179,180 | – | – | 68C,126C,146C | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/ActivationStatusTest.kt` | – | – | – | – | – | 24C,33C,66C,72C,102E,109E | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/RemainingDaysNoticeTest.kt` | 90,94 | – | – | 87,93 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/RemoteActivationPinRoundTripTest.kt` | 46,62,72 | – | – | 46,62 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/RemoteActivationVerifierTest.kt` | 185,194 | – | 64,64,141,141,220,221 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/RemoteDeviceBoundRoundTripTest.kt` | 46,54 | – | – | 46,54 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/activation/RemoteGrantClearsLocalLimitsTest.kt` | – | – | 34,35,36,37,38,54,60 | – | – | 34C | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/adblock/AdBlockerCosmeticPayloadTest.kt` | – | – | 8,77 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/adblock/AdBlockerCustomSourcesTest.kt` | – | – | 17 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/adblock/AdBlockerHostRuntimeTest.kt` | – | 289,291,332,335 | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/adblock/AdBlockerTest.kt` | – | – | 81 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/adblock/AdBlockLazyRegexTest.kt` | – | – | 114 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/adblock/AdBlockSubscriptionRefreshTest.kt` | – | – | – | – | – | 50E,97E,118O | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/engine/AgentEngineRetryBudgetTest.kt` | – | – | 89,90 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/engine/AgentEngineStreamTest.kt` | – | – | 60,151 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/engine/CollectWithIdleTimeoutTest.kt` | – | – | 42,62 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/files/ProjectFileManagerTest.kt` | 39,65,80,91,101,112 | – | 104,105 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/llm/ReasoningContentContractTest.kt` | – | – | 33,46,58 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/llm/ThoughtSignaturesTest.kt` | – | – | 20,21,41 | 12,32 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/MarkdownTableParseTest.kt` | – | – | 22,39,63,64,65 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/mcp/McpDispatcherTest.kt` | – | – | 24,38,40,58,59,60,61,70,73,73,84,91,97,110,121,124,134,140 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/permission/PlanModePermissionTest.kt` | 152 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/prompt/SelectedContextSectionTest.kt` | – | – | 23,25,26,26,27,29 | 22 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/runtime/TurnAccumulatorTest.kt` | 27,40,62,73,84,88 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/session/SessionStoreDraftTest.kt` | 49,63,74,86,97,108,118,134,137,147 | – | 14,49,54,63,66,74,86,89,97,108,118,134,137,139,147 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/session/SessionStoreLegacyJsonTest.kt` | 29,82,86 | – | 82,86 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/SyntaxHighlightTest.kt` | 19,30,55 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/tool/builtin/AgentToolDriftTest.kt` | 175 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/tool/builtin/AgentToolSemanticsTest.kt` | 79 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/agent/tool/builtin/AppChangeToolTest.kt` | 60,83,89,106,108,109 | – | 36 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/ai/AiConfigManagerMigrationTest.kt` | 43,65,85,108,127,143 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/ai/AiConfigManagerTest.kt` | 39,62,66,110,130,131,237,245 | – | 40,41,63,65,66,94,95,111,131,131,233,234,235,235,236,236,237,237,238,251,252,258 | 141,152 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/ai/OpenCodeGoTest.kt` | – | – | 25 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/announcement/AnnouncementManagerNetworkPermissionTest.kt` | – | – | 13 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ApkArtifactVerifierTest.kt` | – | – | 172,564,564,566,648 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ApkBuilderVersionTest.kt` | 90,127 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ApkConfigJsonFactoryTest.kt` | – | – | 93,94,95,96,97,98,100,101,102,103,104,105,106,106,109,110,110,112,113,113,265,266,291,292,316,317,318,319,320,321,322,323,324,361,364,365,366,366,368 | 90,144,169,185,252,289,314,359 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ApkConfigWiringGuardTest.kt` | – | – | 94,98,109,113,132,133,146,147 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/AppTypePreflightSmokeTest.kt` | – | 49 | 49,59 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ArscPackageGrafterTest.kt` | 27 | – | 40,45,45 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ArscRebuilderLauncherBgTest.kt` | 36,51,63 | – | 36,37,52,53,66,70,70,71,71 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/AxmlRebuilderAppLabelTest.kt` | 26,26 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/AxmlRebuilderFragmentTest.kt` | 26,51,72,74,101,103,105,106,109,110,113,131,133,137,167 | – | 12 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/AxmlRebuilderSaepTest.kt` | – | – | 49,49,66,66 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/AxmlRebuilderTargetSdkTest.kt` | 56,81,101,129,153,173 | – | 11 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/BackButtonBehaviorExportWiringTest.kt` | 24 | – | – | 24 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/BuildInputPreflightTest.kt` | – | – | 87,106,143,144,265,266,316,342,416 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/BuildMetadataWriterTest.kt` | 67 | – | – | 72,76,82,87,92,97 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ConfigRoundTripSentinelTest.kt` | – | – | 92,258,259,291,292 | 46,231,500,521,534 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/DemoApkExportTest.kt` | – | – | 164 | 163 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ElfAligner16kTest.kt` | – | – | 48,49,50,51,52,53,54,77 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ExportPermissionCatalogTest.kt` | 145 | – | 145 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ExportSecurityRegressionTest.kt` | 88 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/GalleryLibraryExportTest.kt` | – | – | – | 70,78 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/GodotAndroidExportTest.kt` | – | – | – | 35 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/JarSignerKeystoreImportTest.kt` | – | – | – | – | – | 50O | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/JarSignerRestartTest.kt` | – | – | – | – | – | 65O | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/JarSignerSchemeLadderTest.kt` | 343 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/LauncherIconGenerationTest.kt` | – | – | 365 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/LaunchInstalledPackageTest.kt` | – | – | 18 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/MultiWebAppearanceTest.kt` | – | – | 50,70 | 33,76 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/MultiWebGallerySiteTest.kt` | – | – | 42,43,44,45,47,48,74,75 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/MultiWebSiteMediaEmbedTest.kt` | – | – | 33,67,110 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/MultiWebSiteShellMappingTest.kt` | – | – | 71,96 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/NetworkSecurityConfigBuilderTest.kt` | – | – | 98,99 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/NodeJsBuildModeTargetUrlTest.kt` | 16 | – | – | 16 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/OpenWithIntentFilterTest.kt` | 112,152,166 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/SaepPolicyTest.kt` | – | – | 16,17,18,19,20,21,26 | 14,49 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ShareReceiveExportWiringTest.kt` | 49,117 | – | 19,115 | 49,114 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/ShareReceiveIntentFilterTest.kt` | 109,135,148,161 | – | 23 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/StaticAssetPackExportWiringTest.kt` | 21 | – | – | 21 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/WebViewConfigBooleanCoverageTest.kt` | 268,274,291 | – | 97,202,205,239,254,274,282,291 | 268 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/appmodifier/CloneIdentityRewriteTest.kt` | – | – | 96,97,107 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/appmodifier/PayloadIntegrityTest.kt` | 63,63 | – | 11 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/backup/BackupBackCompatTest.kt` | – | – | 34,38,60,61,81 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/backup/BackupPathSafetyTest.kt` | 87,100,115,128 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/backup/BackupRestoreIntegrityTest.kt` | 41,42 | – | 41,42 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/backup/DataBackupManagerTest.kt` | 125 | 94 | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/backup/LegacySourceBundleImporterTest.kt` | 89,91,91,93 | – | 150,151,152,153,154 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/backup/ShellConfigRestoreTest.kt` | – | – | – | 65 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/backup/SigningMigrationTest.kt` | – | 74,97,106,131,137 | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/common/AppResultTest.kt` | – | 35,63 | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/crypto/AesCryptoEngineStreamingTest.kt` | – | – | 118,118,156,157,158,159,204,205,206,207 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/crypto/EmbeddedKeyTest.kt` | 15,37,38 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/crypto/IndexedVideoAssetTest.kt` | 32,54 | – | 48 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/engine/download/EngineFileManagerTest.kt` | 88 | – | 88 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/engine/GeckoNativeBridgeDispatchTest.kt` | – | – | 23,62,63,102,103 | 75 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/engine/GeckoNativeBridgeScriptTest.kt` | – | – | 41 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/engine/GeckoPromptSupportTest.kt` | – | – | 25,26,27,28,29,50,51,52 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/engine/GeckoRuntimeProvisionerTest.kt` | 64,68,80 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/engine/GeckoUploadMaterializerTest.kt` | 46,86,87 | – | 45,46,85,85,86,87 | – | – | 92O | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/engine/GeckoViewEngineSeedTest.kt` | 29,53 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/errorpage/ErrorPageApkRoundTripTest.kt` | – | – | 37,38,39,60,76,96,97,98 | 41,62,78,84,133 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/errorpage/ErrorPageFileTest.kt` | 31,43 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/errorpage/NetworkErrorDiagnosticsTest.kt` | 18,34,48,62,76,89,102,115,128,165 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/export/AppSourcePackagerTest.kt` | – | – | 167 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/extension/ChromeExtensionParserTest.kt` | – | – | – | 187,204 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/extension/DeclarativeNetRequestEngineTest.kt` | 135 | – | 102,102,104,104,105 | 181,185 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/extension/ExtensionFileManagerTest.kt` | 94 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/extension/ExtensionModuleTest.kt` | – | – | – | 82 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/extension/ExtensionStorageSyncTest.kt` | – | – | 36,37,38,39,40,56,57 | 49 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/golang/GoArchiveTest.kt` | – | – | 33 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/golang/GoDependencyManagerTest.kt` | 105,125 | – | 163,164,165,166,195,196,197,198,199,200,201 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/golang/GoDirectBuilderTest.kt` | 45,74 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/golang/GoMuslBridgeCommandTest.kt` | – | – | 34,36,37 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/host/files/FileLibraryDocumentsProviderTest.kt` | 35 | – | 27 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/host/files/LibraryDocumentsTest.kt` | 19,37,45,62 | – | 34 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/host/files/ManagedFileLibraryTest.kt` | 19,40,40,46,51,51,86,87,100 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/i18n/AppStringsResourceConsistencyTest.kt` | – | – | 21,129 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/i18n/StringsKtTranslationParityTest.kt` | – | – | 42,110,146,182,188,188,189,189,195,197,209,211,213,217,220,220,227,227,230,230,230,241,255,256,265 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/iconeditor/MaterialIconArtworkTest.kt` | – | – | 46 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/kernel/BrowserIdentityTest.kt` | 59,72,73,119,129,144,154,178,199,224,236 | – | 9 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/kernel/KernelFlavorJsTest.kt` | 57,58 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/legal/ThirdPartyLicensesCatalogTest.kt` | – | – | 25,30 | 18 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/linux/HostProcessLauncherTest.kt` | 27,28 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/linux/LocalBuildEnvironmentTest.kt` | – | – | 55 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/linux/LocalDnsBridgeProxyTest.kt` | – | – | 152 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/linux/RuntimeExecPolicyTest.kt` | – | – | 70,74,76 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/market/ChromeWebStoreSearchTest.kt` | 14,25,31,36,66,83 | – | 29,34 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/network/UserAgentVersionsTest.kt` | 19,25,31,37,43,49,55,62,82 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/nodejs/NodeBootstrapExecutionTest.kt` | 32 | – | 78,96,118,119,129,142 | – | – | 44T,46T | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/nodejs/NodeDependencyManagerTest.kt` | – | – | 41 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/nodejs/NodeServiceReuseReadinessTest.kt` | – | – | 63,76,81,92,93 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/nodejs/NodeServiceStartBudgetTest.kt` | – | – | 39,42 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/onboarding/OnboardingPrefsTest.kt` | – | – | 37 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/perf/PerfScriptContainmentTest.kt` | – | – | 8,36,37 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/php/PhpUploadRuntimeIntegrationTest.kt` | 475,555,574 | – | 64,76,77,78,79,80,81,82,83,84,98,99,100,101,102,103,116,117,118,119,131,132,133,134,146,147,148,160,161,162,167,170,170,170,172,173,174,175,176,178,193,194,195,196,197,200,201,211,212,213,235,236,237,252,253,254,280,302,304,306,307,308,308,324,325,326,327,337,338,344,351,352,362,363,364,365,375,386,387,391,490,491,492,720,725,728,729,730,731,731,731,731,732,732,732,732,733,733,737,740,744,744,744,745,745,746,746,747,749,752,752,753,753,754,756,756,757,758,761,769,770,783,785,787,797,797,798,807,807,812,813,814,816,817 | 626 | – | 580T,588T | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/playstore/aab/AabExportCoordinatorTest.kt` | – | – | – | 47,50 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/playstore/aab/ApkToAabAssemblerMissingResTest.kt` | 94 | – | 47 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/playstore/aab/arsc/ArscRealTableTest.kt` | 53 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/playstore/aab/axml/AxmlRealManifestTest.kt` | 35,49,52,60 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/playstore/aab/axml/AxmlToProtoXmlTest.kt` | – | – | 180 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/playstore/PlayPolicyCheckerTest.kt` | 29 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/plugin/BuiltinPluginI18nTest.kt` | – | – | 47,64 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/plugin/ChromePluginRowsTest.kt` | – | – | 48,49,50,76,77,99,100,101,129,130,147,148 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/plugin/ElementBlockerPluginTest.kt` | – | – | 23 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/plugin/GeckoPluginHostTest.kt` | – | – | 18,30 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/plugin/PluginBridgeHostActionsTest.kt` | – | – | 15 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/plugin/PluginImporterZipBombTest.kt` | 56,73 | – | 56,57 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/plugin/PluginManifestTest.kt` | 18,53,75,95 | – | 77,78,79,80 | 15,53,73,85,86,87,93 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/port/PortManagerTest.kt` | – | – | 89,103 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/privacy/FingerprintGeneratorTest.kt` | 50 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/privacy/IsolationConfigTest.kt` | 57 | – | – | 27,34,54 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/python/ElfInterpPatcherTest.kt` | – | – | 126,127,128,129,130,131,164,165 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/python/PythonBootstrapExecutionTest.kt` | 37 | – | 86,114,114,126,127,145,181 | – | – | 59T,60T,122T,123T,158T,159T,194T,195T | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/python/PythonDependencyManagerTest.kt` | – | – | 134,146,239,305,306,307,308,309,310,326,327 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/python/PythonDepsFingerprintTest.kt` | 22 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/python/PythonRuntimeTest.kt` | – | – | 122 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/python/ReadinessBudgetTest.kt` | – | – | 11 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/runtime/RuntimeLifecycleRecoveryTest.kt` | – | – | 105 | – | – | 92O | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/sample/SampleSharedPackManagerTest.kt` | – | – | 22,23,24 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/scraper/OfflinePackPreviewTest.kt` | – | – | 78 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/scraper/StaticAssetScraperTest.kt` | – | – | – | – | – | 47O | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/share/SharedContentInboxTest.kt` | 157,340,401 | – | 24,25 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/share/SharePagePayloadTest.kt` | – | – | – | 27,27,38,38 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/shell/ShellManifestComponentParityTest.kt` | – | – | 157,176,193,195,211,216,251,258,311,316,338,361,371,383,392,397 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/shell/ShellUiParityTest.kt` | – | – | 78,106,106,111,111 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/shell/WebViewShellConfigDefaultsParityTest.kt` | – | – | 18 | 38 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/stats/BatchImportServiceParseTest.kt` | – | – | 56,56,62,86,87,94,95,102,103,110,117,118 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/update/UpdateCheckerAuthorReposTest.kt` | – | – | 27,28,29,30,31,32,33 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/AudioUnlockInjectorTest.kt` | – | – | 7 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/BrowserLinkHandoffTest.kt` | 29 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/CameraCaptureIntentsTest.kt` | 33 | – | 16 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/CertificateHostnameMatcherTest.kt` | – | – | – | – | – | 81O,82E,83E | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/CloudflareTurnstileCompatTest.kt` | 18 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/CustomCaValidatorTest.kt` | – | – | – | – | – | 75O,90E | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/DirectoryFileResponseTest.kt` | – | – | 51 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/DownloadBridgeCustomLocationTest.kt` | 125,138,150,182,234,273,365,369 | – | 194,197,198,245,260,265,267,349,350,366,374,413,447,452,459,465,503,509,528,532,540,544 | – | – | 108T,109T | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/GeolocationBridgeTest.kt` | – | – | 77,94,111,112,113,133,134 | – | – | 48O | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/LegacyProxyFetchBridgeTest.kt` | 54,76,281,309,323,341,360 | – | 115,125,127,140,233,318,324,343,343,353,358,359 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/LocalDirectoryStoreTest.kt` | – | – | – | 44,48,52,57,59,59,61,66,71,75,89,97,100,127 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/LocalHttpServerConnectionTest.kt` | – | – | 100 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/LocalHttpToSocksBridgeTest.kt` | – | – | 187 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/LongPressHapticGateTest.kt` | – | – | 55 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/MediaSessionBridgeScriptTest.kt` | – | – | 7 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/MediaSessionCoreTest.kt` | – | – | 33 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/NativeBridgeDirectoryTest.kt` | – | – | – | 23,24,25,31,32,33,34,40,45,52 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/NativeBridgeWriteReplayTest.kt` | – | – | – | 65,67 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/PageZoomPlanTest.kt` | 54,67,76,83 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/PrivateNetworkBridgeFetchTest.kt` | 37 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/PrivateNetworkBridgeXhrTest.kt` | 32 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/ReloadCircuitBreakerTest.kt` | – | – | 48,49 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/RendererLivenessProbeTest.kt` | – | – | 28,38,49,50,65,66,80,81,95,112,114 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/ShareUploadTest.kt` | 56 | – | 56,57 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/TlsMitmCaManagerTest.kt` | 32,51,51,62,76,77,130,130,139,151,151 | – | 63,65,76,130,130,151,151 | – | – | 100O | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/VideoPosterCompatTest.kt` | – | – | 7 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/WebNotificationBridgeTest.kt` | 28 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/WebViewManagerUserAgentAndPolyfillTest.kt` | – | – | 132,132 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/WebViewMemoryTrimmerTest.kt` | – | – | 8 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/WebViewPaymentNavigationTest.kt` | – | – | 182 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/WebViewProfileWiperTest.kt` | 14,18,22,26,30,35,56 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/wordpress/WordPressPhpRuntimeTest.kt` | – | – | 28 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/data/converter/ConvertersTest.kt` | – | – | 110,111,112,113 | 86,97,232 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/data/dao/WebAppDaoTest.kt` | 134,135,139,140 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/data/home/AppListOrderTest.kt` | 99,103 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/data/model/AiProviderCatalogTest.kt` | – | – | 18,19,20,21,27 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/data/model/AppTypeRequiresProcessExecTest.kt` | – | – | 7 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/data/model/RuntimePermissionSyncTest.kt` | 173,274,293 | – | 16,43,95,114,115,212,213,214,235,236 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/data/model/WebViewConfigDefaultsContractTest.kt` | – | – | 92,94,110,112 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/data/repository/ConfigTemplateStoreTest.kt` | 33,81,84,93 | – | 31,84 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ReleaseVersionParityTest.kt` | – | – | 35,37 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/agent/AgentFileMentionsTest.kt` | 10,21,33 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/agent/AgentMarkerTest.kt` | – | – | 7,7 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/components/CodeEditorSearchTest.kt` | – | – | 12,13,14,21 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/plugin/PluginFanLayoutTest.kt` | – | – | 39,39,40,40 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/screens/BuildApkExportConfigPersistTest.kt` | 69,93,133,133,136,136,139 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/screens/BuildFailureReportTest.kt` | – | – | 42 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/screens/create/runtime/PhpProjectImportAnalyzerTest.kt` | – | – | 55,56 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shared/GalleryWatchHistoryTest.kt` | – | – | 26,27,28 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shared/PageEdgeChromeTest.kt` | – | – | 79,138 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shell/EncryptedHtmlCatalogTest.kt` | – | – | 20,35,47 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shell/MediumImpactFixesTest.kt` | 59,60,61,65 | – | 44,44,44,59,60,61,65 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shell/PackagedNativeVideoCatalogTest.kt` | – | – | – | 44 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shell/PdfThumbnailBatchTest.kt` | – | – | – | 13,27 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shell/ShellBgmPlayerTest.kt` | 77,93 | – | 78,79,80,81,82,94,95 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shell/ShellWebViewConfigMappingTest.kt` | 28,126 | – | – | 28,123,126 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/shell/SiteRuntimeRegistryTest.kt` | – | – | 22,23,24,25,46,47,51,52 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/viewmodel/MainViewModelSplashSaveTest.kt` | 79,103 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/ui/webview/RecentsTaskDescriptionTest.kt` | 25,26,44,45,46,47,48,49,51 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/BgmStorageLibraryTest.kt` | 84 | – | 86,87,88,89 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/GsonProviderTest.kt` | – | – | – | 26 | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/HtmlProjectProcessorTest.kt` | – | – | 174,174,190,190 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/NetworkTrustStorageParseTest.kt` | – | – | 26 | – | – | 128O,143E | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/NoUnboundedBitmapDecodeTest.kt` | – | – | 12 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/ThreadLocalCompatTest.kt` | 13,17,18,22 | – | 13,17,18,22,23 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/WakeLockCompatTest.kt` | 26 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/WebDownloadTransferTest.kt` | – | – | 42,66,67,68,85,135,148,149,150,151,173,189,206,209,209,231,232,245,261,264 | – | – | – | – |

**构建与其他 · 27 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `.agents/skills/glance-appwidget-updates-and-memory/references/FeedCollectionGlanceWidget.kt` | – | – | 30,47 | – | – | – | – |
| `.agents/skills/glance-appwidget-updates-and-memory/references/SampleGlanceWidget.kt` | – | – | 57 | – | – | – | – |
| `.agents/skills/glance-appwidget-updates-and-memory/references/WidgetStateAndActions.kt` | – | – | 21,21,43 | – | – | – | – |
| `build.gradle.kts` | – | – | 69,70,82,83 | – | – | – | – |
| `buildSrc/src/main/java/com/kiyori/buildlogic/reader/RelocateReaderJsoup.java` | – | – | 40,47,59,78,82,83,84,85 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/GitHubOAuthBuildConfiguration.kt` | – | – | 28,29 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/reader/ReaderMarkdownTransform.kt` | – | – | 37,40 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildAnimaQnnNativeTask.kt` | – | – | 39,40,41,42,43,44,45,46,47,48,48,50,53,57,58,59,60,61,62,63,65,68 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildMuslBridgeTask.kt` | – | – | 56,86,109,110,120,121,130 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildRustJniTask.kt` | – | – | 77,78,79,80,93,110,126,129,132,155 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildShellIdentityLauncherTask.kt` | – | – | 66,66,78,88,91,98,105,112,133,134,135,136,140,140,145,146,151,159 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateBundledToolPkgAssetsTask.kt` | – | – | 72,73,83 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateShellStringsTask.kt` | – | – | 37,38,39,40,41 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt` | – | – | 20,22,23,25 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareLocalDreamRuntimeTask.kt` | – | – | 33,35,60,61,76,77,80,95 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareMihomoRuntimeTask.kt` | – | – | 38,52,64,68,108,110,118,144,144,148,148,151,155 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareNightmareTask.kt` | – | – | 39,39,40 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareOfficeRuntimeTask.kt` | – | – | 34,35,38,38,39,39,39,40,40,41,42,42,43,43,43,43,44,44,45,48,48,51,51,59,62,68,69,71,77,78,101,101,102,104,107,114 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareRealSrRuntimeTask.kt` | – | – | 26,29,48,49,72,73 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareWebToAppTask.kt` | – | – | 25,25,25 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/RelocateReaderJsoupTask.kt` | – | – | 32,39,40 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt` | – | – | 33,35,41,47,47,50,56 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifyCodexRuntimeInputsTask.kt` | – | – | 35,40,41,43,44,45,45,46,51,52,52,55,55,56,73,76,77,78 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifyGitHubOAuthConfigurationTask.kt` | – | – | 17 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifySingleDebugLauncherTask.kt` | – | – | 28 | – | – | – | – |
| `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/WebToAppGeckoTransform.kt` | – | – | 16 | – | – | – | – |
| `ci/native/DocumentOfficeNativeBridge.java` | – | – | 7,7,7,7,9,9,10,11,12,12,13,13,14,14,15,15,16,16,17,17,19,19,20,20,21,21,26,34,35,38,53,54,55,55,58 | – | – | – | – |

**app/app · 34 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt` | 323 | – | 485,487,493,494,637,757,763 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/components/KiyoriSettingsTransitionPolicy.kt` | – | – | 85 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/navigation/AccountWeb.kt` | – | – | 57,63,64,66 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/screens/ScreenRouteRegistry.kt` | – | – | 63,425,450,468,474,483,485,488,499,505,508,518,531,538,539,539,590,592,599,604,610,611,617,628 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/AntigravityAccountPage.kt` | – | – | 64,82,93,107,109,110,111,112,306 | – | 99D | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/ConnectedServicePages.kt` | – | 485,556,579,599,624 | – | – | – | 97C,275T | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/DshRuntimePage.kt` | – | – | 38 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/EngineManagementPage.kt` | – | – | 81 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriApplicationSettingsPages.kt` | – | – | – | – | 238D | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBilibiliAccountSection.kt` | 546 | – | 533 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomeManager.kt` | 306 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomePage.kt` | 197 | – | 175,176,213,214,266,276,909 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagementPage.kt` | – | – | 78,143 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileSearchPage.kt` | – | – | 166 | 460 | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt` | – | – | 325,334,503 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMoreFeaturesSettingsPage.kt` | – | – | 161 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt` | 547,548 | – | 1201,1626,1666,2180,2183,2184,2192,2241,2242,2268,2857 | – | 630R,1106R,2450R,2470R,2682R,2798R | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriRuntimePage.kt` | – | – | 97 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt` | – | – | 374,378 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsUi.kt` | – | – | 729 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriToolboxSettingsPage.kt` | – | – | 134 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt` | – | 772 | 191,434,446,454,560,588,597,613,617,1058,1065 | – | – | 1146O | – |
| `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt` | – | – | 173,216,715,842 | – | – | 311O,409O,430E,434E,437E,441E,460E,464E,467E,471E,474E,508O,512E,515E,518E,521E,524O,526E,530O,532E,537E,541E,545O,547E,552O,555E,560E,564E,573O,577E,583O,586E,599O,601E,613E,689O,699E | – |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAiDrawer.kt` | – | – | 266 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | – | – | 278,575,577 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt` | – | – | – | – | – | 169C | – |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriHistoryDrawerHost.kt` | – | – | 77,78,135,136 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriMinusOneQuickToolsPage.kt` | – | – | 150,181,204 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriShellState.kt` | – | – | 618,619,621,624,630,631,632,634,635,636,637,639,643,645,648,650,656 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt` | – | – | 205,209 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/startup/KiyoriExternalIntentActivity.kt` | – | – | 16 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainContentHost.kt` | – | – | 14 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainTaskVisibilityCoordinator.kt` | – | – | 30 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt` | 152 | – | – | – | – | – | – |

**app/capability · 11 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/capability/engines/ArtifactHandle.kt` | – | – | 4 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/capability/engines/CodexSource.kt` | – | – | 265,265 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt` | – | – | 33 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/capability/engines/DelegatedTask.kt` | – | – | 64,105,187,246,265,266,283,283 | – | – | – | 109 |
| `apps/android/src/main/java/com/kiyori/capability/engines/EffectiveFeatures.kt` | – | – | 5,17 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/capability/engines/ModelChoice.kt` | – | – | 8,105,175 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/capability/engines/RuntimeRegistration.kt` | – | – | 25,25,26,49,62 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/capability/engines/ToolFailure.kt` | – | – | 68,79 | 35,42,48,51 | – | – | – |
| `apps/android/src/main/java/com/kiyori/capability/engines/TurnPlan.kt` | – | – | 27 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/capability/engines/WorkspaceLocation.kt` | – | – | 35,161,181,181,190,191,192 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/capability/entitlement/KiyoriEntitlementContract.kt` | – | – | 16,58,67,68,125,126,126,126,126 | – | – | – | – |

**app/compatibility · 101 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt` | – | – | 428,441,459,467,492,499,514,526,945,1090 | – | – | 1265O,1738O,1749O,1785O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/ConversationTurnBudget.kt` | – | – | 31,121,121 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt` | – | – | 148,149,150,154,156,157,166,167,168,171,174,176,177,177,225,227,228,748,769,770,1703,2078,2106,2106,2111,2329,2458,2479,2811,2811,2860,3117,3642,3825,3886,3901 | – | – | 582O,608O,673O,1645O,2687O,2779O,2810E,3064O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/ClaudeProvider.kt` | 1148 | – | 489,558,581,582,589,590,642,645,908,1318,1583,1672,1967,1968,1979,1980,1987 | 576,586,607,765,769,792,796,797,821,832,845,860,868,880,882,918,990,1027,1048,1049,1058,1137,1146,1151,1155,1167,1221,1268,1293,1316,1320,1344,1363,1373,1488,1560,1564,1574,1600,1700,1725,1726,1837,1840,2088,2119,2192 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt` | – | – | 198,573,587,1245,1599,1677,1763,1764,1774,1777,1778,1785,2027,2028,2035,2036,2057,2068,2107,2127,2128,2130,2136,2139,2171,2174,2268,3365 | 428,788,802,866,896,922,923,1063,1108,1111,1116,1126,1134,1158,1174,1193,1206,1231,1264,1275,1299,1356,1366,1384,1434,1448,1450,1494,1498,1499,1515,1517,1524,1528,1565,1578,1962,1980,1981,1986,1996,2020,2032,2078,2081,2350,2351,2539,2657,2669,2671,2685,2777,2977,2980,3170,3292,4344,4386,4398,4401 | – | 561O,2503O,3030O,3285O,3459O,3769O,3779O,3798O,3810O,3920O,4002O,4033O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/voice/HttpTtsResponsePipelineStep.kt` | – | – | – | 44 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/voice/OpenAIVoiceProvider.kt` | – | – | 146,147,149,150 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/chat/hooks/PromptTurn.kt` | – | – | 96 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/config/SystemPromptConfig.kt` | – | – | 245,289,311,312,379,559 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt` | – | – | 69,85,114 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeMediaInformationParser.kt` | – | – | 35,36,55,58,60,65,68,71,116,132,145 | 32 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt` | – | – | 20,186 | – | – | 93O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt` | – | – | 78,105,362,510,521,538,542,594,649,674,700,711,715,862,863,869,870,928 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/MusicSourceService.kt` | 219,274,280 | – | 171,227,238,262,263 | 40,197,207,212,212,264,276,282 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerExperienceSettings.kt` | – | – | – | 82,85,90,91,94,100,108,111,332,340,374,385 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt` | – | – | 75,77,733,734,734,985,997,1335,1351,1352,1353,1357,1358,1557,1558 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerFrameInterpolationPipeline.kt` | – | – | 36,79,80,81,82,83,84,86,102,103,104,222 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerMediaResolver.kt` | – | – | 172,176,185,226,248,248,252,257,287,308,318,342,348,473 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt` | – | – | 585,606,644 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeProtocolPolicy.kt` | – | – | 291 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt` | – | – | 755 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/BrowserCredentialVault.kt` | – | – | 148,201 | 388,508,546 | – | 155O,180O,215O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/BrowserDownloadRuntime.kt` | – | – | 713,715 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt` | – | – | 66,169,394,413,497,498,503,507 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionDirectoryPickerActivity.kt` | – | – | 40 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionHistoryPolicy.kt` | – | – | 135,136,136 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionPermissionRequestActivity.kt` | – | – | 45,98 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/extension/BrowserExtensionPackage.kt` | – | – | 123,123,124,124,153 | 159 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/extension/BrowserExtensionRepository.kt` | – | – | – | 40 | – | 68O,79O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/userscript/storage/UserscriptJsonStore.kt` | – | – | – | 348,359,385,486,509,628,637,669,734,767,809,848,867,901,915,916,917,918,919,920,922,924 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/userscript/UserscriptModels.kt` | – | – | – | – | – | 268O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/javascript/ScriptExecutionReceiver.kt` | – | – | – | 351,357 | – | 310O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/mcp/MCPToolParameter.kt` | – | – | 168,247,264 | 161,241 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgArtifactScanner.kt` | – | – | 529,533,534 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgArtifactStore.kt` | – | – | – | 226 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgManifestRequirement.kt` | – | – | 78,79,80 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgParser.kt` | – | – | 442,634,640,649,663,668,674,679,698,707,711,713,717,733,742,746,748,752,827,836,844,848,881,888,893,901,924,930,934,938,942,964,973,976,994,1002,1018,1027,1030,1047,1055,1071,1079,1095,1103,1119,1127,1143,1151,1162,1171,1175,1203,1211,1227,1235,1251,1259,1275,1283,1299,1307,1323,1331,1347,1355,1371,1379,1395,1403,1419,1427,1443,1456,2094,2097,2103 | 2074 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolPackage.kt` | – | – | 51,87,87,97,119,119,225,225,225,381,384,464,473,506,514,516,621,622,668,669 | 387,432 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt` | – | – | 620,620,626,626,1869,2752,2767 | – | 1355U,2001U,2140U | 187O,434O,939O,2178O,2193O,2294O,2310O,2321O,2369O,2420O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/workspace/WorkspaceConfig.kt` | – | – | – | 120 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/GitHubApiService.kt` | – | – | 249 | 203,248,311,341,384,431,516,550,615,664,790 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt` | – | – | 720,800,911,1062,1111,1134,1356 | 537,550,580,656,687,799,812,828,858,880,895,910,924,964,1000,1030,1162 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt` | – | – | – | 817 | – | 247O,512O,523O,1019O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/converter/ChatBoxConverter.kt` | – | – | 88,89,92,110,111,115,120,127,157,164,165,170,171,175,239,243,245,247,248,268,269,280,283,286,288,295,298,299,302 | 193,198,215 | – | 87O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/converter/ChatFormatDetector.kt` | – | – | 103,142 | 48 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/converter/ChatGPTConverter.kt` | – | – | 89 | 25 | – | 147O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/converter/GenericJsonConverter.kt` | – | – | 89,127,149,150,170,171,177,180,181,184 | 25 | – | 59O,122O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/converter/MarkdownConverter.kt` | – | – | 75,76,79,84,85,93,99,100,122,142,144,229,233 | – | – | 58O,89O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatDao.kt` | – | – | – | – | – | 107O,114O,125O,130O,134O,138O,148O,153O,157O,197O,225O,229O,233O,237O,269O,284O,292O,299O,306O,314O,322O,329O,336O,344O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt` | – | – | 829 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt` | – | – | 18,20 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt` | – | – | 326,380,388,425,519,521,581,599,617,632,632,640,663,688,689,709,711,724,734,760,774,802,803,806,809,935,939,975,983 | 264,282,973,977,986 | 318D | 203O,242C,692C,712C,745C,961O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mnn/MnnModelDownloadManager.kt` | 390 | – | 220,296,296,352,358,501,554,561,565,746 | 153,252,277,327 | – | 493O,513O,741O,759O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/AccessibilityNodeInfo.kt` | – | – | 30,51,51,51,51 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/CharacterCard.kt` | – | – | – | – | – | 61O,62O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/CharacterGroupCard.kt` | – | – | – | – | – | 21O,22O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatArchive.kt` | – | – | – | – | – | 11O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatEntity.kt` | – | – | – | – | – | 14O,15O,97O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatMessageTimestampAllocator.kt` | – | – | 16,26 | – | – | 14O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/CustomEmoji.kt` | – | – | – | – | – | 23O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/EmbeddingConverter.kt` | – | – | 17 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MemoryCognitivePolicy.kt` | – | – | 168,175,176,177,178,179,180,181,182,183,184,185,186,187,188,189 | – | 275U,306U,313U | 96O,109O,119C,122O,125O,128O,211O,214O,228O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MemoryDiaryPolicy.kt` | – | – | 51,51,108,109,110,136,144,187,189,206,214,214 | – | 81U,198U,207U | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt` | – | – | – | – | – | 26O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageVariantEntity.kt` | – | – | 84 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ModelConfigData.kt` | – | – | 63,367,387 | 225,226 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/PromptTag.kt` | – | – | – | – | – | 17O,18O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/Workflow.kt` | – | – | – | – | – | 17O,18O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/WorkflowExecutionLog.kt` | – | – | – | – | – | 15O,28O,29O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt` | – | – | 324,327,332,333,340,341,347,348,353,359,365,373,374,381,388,396,407,411,419,420,428,436,442,450,454,460,472,479,485,490,499,505,511,516,522,531,540,549,558,567,576,585,591,597,602,609,614,619,629,633,640,645,650,662,665,675,680,685,692,695,702,708,717,723,732,738,747,753,761,772,777,784,790,799,809,816,822,850,853,853,878,879,880,894,902,903,955,957,959,986,987,1034,1061,1072,1079,1121,1122,1123,1124,1125,1126,1127,1128,1129,1130,1131,1132,1133,1134,1135,1165,1171,1177,1183,1190,1197,1210,1211,1222,1241,1255,1268,1279,1292,1302,1308,1313,1319,1325,1331,1336,1341,1346,1351,1356,1361,1365,1369,1373,1378,1384,1390,1396,1401,1406,1411,1416,1421,1426,1431,1437,1443,1451,1456,1461,1466,1472,1478,1484,1489,1494,1500,1505,1511,1517,1523,1529,1536,1541,1546,1548,1555,1566,1569,1579,1580,1596,1599,1611,1612,1621,1622 | 324,327,332,340,347,353,359,373,381,388,407,419,429,437,451,462,524,533,542,551,560,569,578,630,693,710,725,740,755,771,798 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/FileManagerHomeLayout.kt` | – | – | 71,78 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/FileManagerPreferences.kt` | – | – | 131,190 | 130,136,155 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/FunctionalConfigManager.kt` | – | – | 54,77,124,131,137,148 | 60,65,82,87 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/GitHubAuthPreferences.kt` | – | – | 60,61,64,65,66,67 | 61 | – | 87C | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/SkillVisibilityPreferences.kt` | – | – | 28,29 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/SpeechServiceProfilesPreferences.kt` | – | – | 126,128,129,130,131,131,133,133,174,176,177,180,182,183,187,188,191,192,196,197,225,227,229,230,248,251,254,256,257,273,275,277,278,290,293,296,298,299,305,306,308,313,314,316,360,361,363,369,370,372 | 162,165 | – | 97O,214O,245O,270O,288O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/SpeechServicesPreferences.kt` | – | – | 135,140,153,162,171,175,196,200,222,225,228,229,233,234,241,251,253 | 143,157,203 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/WakeWordPreferences.kt` | – | – | 163,168,169,180,185,195,206,212,217,222,228,233,238,250,255,260,265,272,277,279,281,283,289,292,294,303,312,316,323,329,330,336,342,353,359,365,371,377,383,389,396,406,407,408,414,420 | 199,243,300 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/security/PluginDenylistRepository.kt` | – | – | – | 69 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/tasker/AIAgentTasker.kt` | – | – | 112,113,114,115,116 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/plugins/toolpkg/ToolPkgMessageProcessingCancellationRegistry.kt` | – | – | 20 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt` | – | – | 884,885,905,906 | 769,842 | – | 353C,370C | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt` | – | – | 265 | 502,533 | – | 203O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/services/notification/NotificationListenerService.kt` | – | – | 41 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportScreen.kt` | – | – | 318 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/LocalWebServer.kt` | – | – | 360,460,473,691,789,792,793,797,798,851,858,903,924,931,1089,1091 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt` | 728 | – | – | – | 1359D,1362D,1408D | 435O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt` | – | – | 145,172,551,552,567,568,1133,1221,1258,1275,1293,1294,1294 | 469,773 | 845D | 202O,1070O,1299O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt` | – | – | 319,558,583,583,603,695,991,992 | – | – | 488O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/memory/screens/FolderNavigator.kt` | 294,301,310,316,326 | – | 74,88 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/packages/market/ArtifactMarketModels.kt` | – | – | 603,604,605,606 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt` | – | – | – | 458 | – | 269O,285O,297O,307O,325O,514O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/crash/CrashReportModels.kt` | – | – | – | 102 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/crash/PlayerCrashJournal.kt` | – | – | – | 90 | – | 59O | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/HtmlParserUtil.kt` | – | – | 188,198 | 221 | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt` | 61,70,79,86 | – | – | – | – | 357C | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/streamnative/NativeMarkdownSplitter.kt` | – | – | 14,15,16,53 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/streamnative/NativeMarkdownStreamOperators.kt` | – | – | 104,105,106,303,304,305 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/streamnative/NativeXmlSplitter.kt` | – | – | 21,22,23,30,30 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/ToolPkgWasmRuntime.kt` | – | – | 62,77,87,87,88,88 | – | – | – | – |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/WaifuMessageProcessor.kt` | – | – | 38,38,38,38,46,118,118,242,247,252,252,388,390,391,415,416,444,452,477,480,498,540,542,546,548,742,761,999,1013,1044,1058 | – | – | – | – |

**app/data · 129 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/data/agent/AgentProjects.kt` | – | – | 277,284,292,297 | – | – | 342O,390O,475O,505O,526O | – |
| `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt` | – | – | 40,439,492,607,619,710 | – | – | 345O,373O,534O,562O,584O,626O | – |
| `apps/android/src/main/java/com/kiyori/data/agent/ConversationTurnStepStore.kt` | 250 | – | 245,245 | 140,143,159 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt` | – | – | 712,717,758,863,1038,1039,1045 | 226,244,252,420,433 | – | 909O,937O,962O,976O,988O,1015O | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaDiagnostics.kt` | – | – | 29,57,65 | 39,56,67,76,99,119,142,144 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaFailure.kt` | – | – | 8,196,200,201,202,203,204,211,212,213,213,214,225,228,233,241,241,251,256,256 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaGenerationRequest.kt` | – | – | 48,49 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaHaremManifest.kt` | – | – | 14,63,64 | 39,45,48,50,53,57,61,65,70 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelManifest.kt` | – | – | 112,112,112,112,117,118 | 96,102,106,108,115,119,123,127 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt` | – | – | 109,172,178,189,231,268,322,323,370 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt` | 117,117,201,201,268 | – | 110,329,353,374 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelTransferSession.kt` | – | – | 15 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaOutputSettingsStore.kt` | – | – | 43,118 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaResultStore.kt` | – | – | 110,117 | 30,84,101,103,162 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaWorkspacePreset.kt` | – | – | – | 15,25 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditArchiveMapper.kt` | – | – | 73,136,155 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditExporter.kt` | – | – | 368 | 142,232,235,243,267,270,281,289,294,376,397 | 82R | – | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditExternalShareRedactor.kt` | – | – | 8,11,14,17,23,47,47,47 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditMarkdownRenderer.kt` | – | – | 76,78,83,85,135,235,271,272,300,319,340,365,431 | 375,378,385 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditPayloadStore.kt` | – | – | 197,250,250 | – | – | 36O | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditProviderAttemptRecorder.kt` | – | – | – | 57,179,185 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditProviderRequestRecorder.kt` | – | – | 18,25,25,26,26,26,26,27 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRedactor.kt` | – | – | 11,12,12,12,12,13,13,13,17,17,18,19,19,19,19,20,20,32,35,35,36,36,36,36,37,37,37,104,104,110,116,128,134 | 51 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt` | – | – | 341,342,580,583,695,856,878,889,971,976,1234,1354,1367,1403,1490 | – | – | 176O,214O,446O,871O,1619O,1771O,1833O,1960O,2035O,2066O | – |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditSavedOutput.kt` | – | – | – | 16,52 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt` | – | – | 59,211,244,245,246,247,249,249,272,280,394,395,397,493,493,494,494,521,521,524,525,528,529,532,719,719,723,724,725,726,759,760,766,767,768,793 | 470 | – | 271T,272T,608O,640O,689O | – |
| `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt` | – | – | 102,281,282 | – | – | 62O,77O | – |
| `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt` | – | – | 45,52,55,58,61,70,75,91,96,97,98,105,106,111,118 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt` | – | – | 48,122,125,125,127,130,130,132,135,135 | – | – | 69O,109O | – |
| `apps/android/src/main/java/com/kiyori/data/collects/ApiProviderConfigCollect.kt` | – | – | 635,652 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/collects/ModelPricingDefaultsCollect.kt` | – | – | 106,107,108,109,110,111,112,206,211,227 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/engines/ArtifactIndex.kt` | – | – | 44,57,58,60,70,71,72,157,158,159,178,179,180,189,193,199,200,242,246,279,327,327,328,328,329,329,330,330,333,334,335,338,338,339,339,340,340,341,341 | – | – | – | 33 |
| `apps/android/src/main/java/com/kiyori/data/engines/ArtifactReceiptRepository.kt` | – | – | – | 220 | – | – | 42 |
| `apps/android/src/main/java/com/kiyori/data/engines/CodexQuotaRepository.kt` | 253 | – | 56,91,91,121,124,174,175,382 | – | – | 137E | 135 |
| `apps/android/src/main/java/com/kiyori/data/engines/ConversationChoiceWriter.kt` | – | – | 42,61,63,64,66,149,166,194,238,254,257,260,268 | – | – | – | 70 |
| `apps/android/src/main/java/com/kiyori/data/engines/DeliveryRecovery.kt` | – | – | – | – | – | – | 35 |
| `apps/android/src/main/java/com/kiyori/data/engines/EngineBindingRepository.kt` | – | – | 88 | – | – | – | 37 |
| `apps/android/src/main/java/com/kiyori/data/engines/EngineRunRepository.kt` | – | – | 90,134 | – | – | – | 27 |
| `apps/android/src/main/java/com/kiyori/data/engines/PatchProposalRepository.kt` | – | – | 89,179,190,194,281,288,292,358,426,445,459,464,476,490,490,490 | – | – | – | 80 |
| `apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt` | – | – | 33,37,39,43,44,54,55,55,75,75,125,127 | – | – | – | 49 |
| `apps/android/src/main/java/com/kiyori/data/engines/RunJournal.kt` | – | – | 24,31,45,128,285,286 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/engines/StagedWorkspaceWriteStore.kt` | – | – | 169,196,258,320,328,333,353,363,381,417,454,501,504,524,530,544,550,560,567,583,597,601,607,616,669,676,701,703,788,790 | 388,400,647,733,743,744 | – | – | 116 |
| `apps/android/src/main/java/com/kiyori/data/engines/WorkspaceGrantStore.kt` | – | – | 123,123,123,153,293,298,304,349,368,368,368 | – | – | 41O | 61 |
| `apps/android/src/main/java/com/kiyori/data/engines/WorkspaceMutationCoordinator.kt` | – | – | 23,38 | – | – | 213O | – |
| `apps/android/src/main/java/com/kiyori/data/engines/WorkspaceRootRepository.kt` | – | – | 54,55,84,87,128,129,142,152,153,182,212 | – | – | – | 24 |
| `apps/android/src/main/java/com/kiyori/data/engines/WorkspaceTextLineEndings.kt` | – | – | 96,110,120,122,144,149,149,150,150,151,185,202,204,222,223,244,249,259,285,285,285,288,290,290,315,315,315,316,321,340,342,389,390,436,438,480,513,515,517,518,523,524,541,548 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/exporter/HtmlExporter.kt` | – | – | 378,380,410,452,479,489 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageEngineDiagnostic.kt` | – | – | 68,70 | 18 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt` | – | – | – | 33,41,44,48,49,50,53,55,58,60,61,65,69,70,73,73,73,76,77,81,81,84,85 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt` | – | – | 43,101,133 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLogSummary.kt` | – | – | – | 9 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModel.kt` | – | – | 38,38,83,83 | 91,92,99,101,106,169,182 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelDefaults.kt` | – | – | – | 10,19 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelDownload.kt` | – | – | 27,78,150,185,185,191,191 | 54,56,57,59 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt` | – | – | 134 | 34,34,44,44,49,94,125,156,167,173,176,180,180 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelTransfer.kt` | – | – | 51,51 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageWorkspaceStore.kt` | 26 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalPromptLibrary.kt` | – | – | 55,56,56,57,57,57,61 | 23,25,26,28,30,36,36,37,38,40 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/PromptTokens.kt` | – | – | 69 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/EditorCoordinateSpace.kt` | – | – | 457,457,493,494,495,504,505,548,557,583 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt` | – | 460,467,539,546 | 115,199,205,231,243,261,595,617 | 457,464,478,519,536,543,557,594,599 | – | 53O,70O | – |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageEditorModels.kt` | – | – | 682 | – | – | 307O,618O | – |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageFiles.kt` | – | – | 219,285,583,583,583,584,584,584,584,586,586,586,586,587,587,587,587,593,593,593,596,596,596,596,600,600,600,600,601,601,601,601,604,604,604,604,605,609,609,609,609,625,625,625,635,635,635,635 | – | – | 505O,663E | – |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageGeometry.kt` | – | – | 73 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderEngine.kt` | – | – | 50,281,364,447,447,448,448,449,449,455,455,455,461,462,463,469,478,478,478,481,482,483,487,488,489,494,495,496,499,500,501,504,505,506,512,513,514,519,520,521,525,525,525,529,530,531,552,552,552,580,580,580,601,602,603,660,663,689,699,702,712,730,733,741,756,759,765,803,804,805,822,832,902,904,905,906,907,920,921,922,923,926,926,926,926,929,930,931,932,935,935,936,936,937,937,938,938,944,945,946,947,950,950,950,950,954,955,956,957,960,960,961,961,962,962,963,963,970,973,976,977,978,979,994,1079,1081,1081,1081,1102,1120,1167,1171,1208,1260,1260,1336,1336,1555,1666,1672,1672,1672,1672,1673,1673,1674,1674,1675,1675,1676,1676,1693,1693,1695,1695,1698,1699,1700,1701 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderPlan.kt` | – | – | 96,289,299,299,300,300,300,302,302,303,303,305,305,305,305,305,309,310,311,313,313,314,314,318,318,319,319,331,332,333,342,342,342,342,345 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/RealSrModels.kt` | – | – | – | 30,34,36,36,37 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/McpPluginConfigParser.kt` | – | – | 32,34,39,42,46,47,48 | 11,26,52,64 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/McpPluginRuntimeIdentity.kt` | – | – | 35,36,51,51,57 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt` | – | – | 225,235,459,534,535,838 | 224,458,912 | – | 552O,574O,643O,669O | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/McpStdioConfigResolver.kt` | – | – | 57 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridge.kt` | – | – | – | 609 | – | 95O,102O,163E,341O,479E,489O | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt` | – | – | 387,496,575 | 31,50,57,84,89,95,104,120,134,140,148,151,156,160,173,181,184,195,203,206,211,216,226,229,234,246,255,263,266,271,441,502,504,521,523,551,553 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeConnection.kt` | – | – | – | 59 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPCommandGenerator.kt` | – | – | 242,277 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPConfigGenerator.kt` | – | – | 311,311 | 44,282,299 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt` | – | – | – | – | 412D | 411O | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/McpDeploymentInput.kt` | – | – | 21 | 20 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPProjectAnalyzer.kt` | – | – | 215,220,224,226,232,236,245,248,252,350,421,432 | 64,181,319,346 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt` | – | – | 337,764,1127,1128,1130 | 742,885,888,1092,1108 | – | 623O,625E,851C,1052O,1054E | – |
| `apps/android/src/main/java/com/kiyori/data/model/ChatHistoryPrefixEpoch.kt` | – | – | 7,7,8,10,10,13,20,21,25,26,39,69,70,75,141,174 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/AndroidPermissionPreferences.kt` | – | – | 60,66,71,81,88,96 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ArchivePasswordVault.kt` | – | – | 77,182,236,237,304,304,307,307,311,312,312,313 | 81 | – | 99O,137O,227O | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardBilingualData.kt` | – | – | 287 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardDefaultsMigration.kt` | – | – | 17,22,23 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt` | – | – | 85,90,100,138,164,165,166,167,168,169,170,171,172,173,174,175,176,177,178,179,180,181,238,241,245,246,247,248,249,250,251,252,253,254,260,262,263,269,272,273,274,277,278,293,294,295,296,297,298,299,300,301,302,308,310,311,317,322,332,334,370,401,469,475,477,537,538,539,540,541,542,543,544,545,546,548,549,552,553,554,669,674,746,749,752,753,754,755,756,757,758,759,760,761,767,769,770,776,779,780,781,783,784,1046,1047,1048,1049,1076,1101,1139,1303,1306,1309,1317,1322,1323,1324,1328 | 120,661,670,675,681,817 | 640D | 180O,181O,322O,501O,553O,554O,572O,595O,596O,887O,888O,1251O,1252O | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardToolAccessResolver.kt` | – | – | 22,26,97,100 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt` | – | – | 65,69,73,75,81,86,87,106,108,109,111,112,130,132,133,148,150,153,167,187,188 | 223 | – | 95O,126O,213O,214O,237O,401O | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ChatLayoutProfile.kt` | – | – | 31,31,31,31,31 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/CustomEmojiPreferences.kt` | – | – | 85,91,97,98,105,107,120,122,124,129,137,149,156,158,166,169,177,186,193 | 76 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/DisplayPreferencesManager.kt` | – | – | 95,104,113,122,131,140,149,157,165,170,175,180,185,190,195,200,205,210,216,222,228,234,240,246,252,261,267,273,310,311,313,316,318,320,323,325,326,328,331,334,336,337,338,339,341,343,344,345,346,347,348,349,351,358,359,360,452,458,467,468,469,470,471,473,476,477,478 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/EnvironmentValueEdit.kt` | – | – | – | 15 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt` | – | – | 56,61,66,71,76,89,96,102,108,135,138,139,141,142,171,190,201,232,234,262 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/FreeUsagePreferences.kt` | – | – | 63,64 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/MemorySearchSettingsPreferences.kt` | – | – | – | – | – | 100E | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/MinusOneQuickToolsPreferences.kt` | – | – | 78,80,86,98,109,118 | 78,80 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt` | – | – | 134,195,197,243,281,318,328,347,353,421,434,460,509,513,531,1031,1041,1050 | 135,903,1021 | – | 370O | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigModelBindingCoordinator.kt` | – | – | 155,253,255 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/PersonaCardChatHistoryManager.kt` | – | – | 58,67,81 | 70,84 | – | 42O | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/PromptActivationCoordinator.kt` | – | – | 20 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt` | – | – | 44,48,70,71,72,74,78,79,94,96,106,107,108,109,110,111,126,127,128,129,132,140,142,190,192,195,202 | – | – | 78O,79O,110O,111O,132O | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/PromptVersionManager.kt` | – | – | 62,63,66,81,83,84 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/SettingsSearchHistoryStore.kt` | – | – | 20,24,24,28,28 | 34 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/SttPostProcessPreferences.kt` | – | – | 33,34,35,36,41,45,49,53 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ThemeSchemeStore.kt` | – | – | – | 384,422 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ToolboxBilibiliMigration.kt` | – | – | 12 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ToolboxGroupMove.kt` | – | – | 8 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ToolboxImageEditorMigration.kt` | – | – | 36,48,53 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ToolboxImageMigration.kt` | – | – | 6,8,11 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/ToolboxPreferences.kt` | – | – | 77,79,89,90,91,92,95,97,100,101,115,121,124,125,126,132,133,134,135,136,149,161,164,171,171,177,180,190,191,216,226,236,248,264,266,266,267,268,269,278,281,282,282,283,287,287,293,294,300,301,313,316,316 | 77,81,89,93,95,98,190,264,278,293,314 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt` | 1812,1820,1828,1836 | – | 344,355,381,387,405,410,419,422,432,442,444,445,446,447,455,457,463,481,483,485,486,494,494,498,504,511,516,517,520,538,540,543,572,577,583,588,593,599,604,609,614,619,624,629,634,639,644,649,654,659,664,670,675,680,685,690,695,700,705,710,715,720,725,730,735,740,745,750,755,760,765,770,775,780,785,790,796,802,807,812,817,822,827,832,837,842,847,852,857,862,863,868,869,874,879,884,889,894,899,904,909,910,915,916,921,926,931,936,941,946,951,956,961,966,971,976,981,986,991,996,1001,1006,1011,1016,1021,1026,1031,1036,1041,1046,1052,1057,1062,1067,1072,1076,1077,1078,1079,1080,1098,1099,1100,1101,1102,1110,1115,1122,1133,1149,1156,1163,1169,1175,1181,1187,1193,1212,1221,1232,1241,1252,1261,1272,1281,1389,1390,1391,1395,1397,1398,1399,1400,1401,1402,1403,1404,1406,1408,1412,1414,1417,1418,1419,1420,1421,1422,1423,1424,1425,1427,1429,1433,1435,1438,1440,1442,1443,1447,1449,1450,1453,1455,1457,1458,1462,1464,1465,1468,1469,1470,1471,1472,1473,1474,1475,1476,1477,1478,1480,1484,1487,1488,1489,1490,1491,1492,1493,1494,1495,1496,1497,1498,1499,1500,1501,1502,1503,1504,1505,1506,1507,1508,1509,1510,1511,1512,1513,1514,1515,1516,1517,1518,1519,1520,1521,1522,1523,1524,1525,1526,1527,1528,1529,1530,1531,1532,1533,1534,1536,1537,1538,1539,1540,1733,1735,1742,1744,1751,1753,1760,1762,1774,1776,1782,1784,1790,1792,1798,1800,1812,1812,1820,1820,1828,1828,1836,1836,1928,1934,1949,1950,1952,1953,1954,1955,1956,1957,1958,1959,1960,1962,1967,1972,1977,1982,1986,1987,1988,1989,1990,1991,1992,1993,1994,1995,1996,1997,1999,2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2046,2055,2064,2073,2079,2080,2131,2132,2133,2134,2151,2153,2155,2157,2159,2161,2162,2163,2165,2167,2168,2169,2170,2172,2175,2178,2181,2182,2184,2185,2186,2187,2188,2189,2190,2193,2196,2198,2199,2208,2209,2210,2211,2212,2213,2214,2216,2221,2225,2226,2227,2228,2229,2230,2231,2232,2234,2235,2236,2237,2238,2239,2240,2241,2242,2243,2244,2245,2246 | 411,425,507,524,559 | – | 439O | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/UserProfileDocumentRepository.kt` | – | – | – | – | 189R | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/VersionedPreferencesDataStore.kt` | – | – | 65,72 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/VisualAnswerDensity.kt` | – | – | 4 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/preferences/WaifuPreferences.kt` | 242,250,258 | – | 58,63,68,73,78,83,88,93,98,104,110,116,122,128,134,140,146,152,191,192,196,197,201,202,212,214,220,222,228,230,242,242,250,250,258,258 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/repository/AvatarConfigPersistence.kt` | – | – | – | 26,38 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt` | – | – | 42,42,51,71,84,88,89,108,128,142,206,371,372,758,802 | 1176,1192 | – | 996C | – |
| `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` | – | – | 266,661,725,919,933,985,1005,1356,1469,2665,2667,2676,2789 | 529,567,679,691,700,1938,2212,2221,2232,2243,2343,3525,4086,4094 | 3756D | 346O,1069O,1111O,1545O,1671O,1726O,1754O,1777O,1905O,2366O,2489O,2559O,2633O,2836O | – |
| `apps/android/src/main/java/com/kiyori/data/repository/KiyoriToolInvocationCoordinator.kt` | – | – | – | 25,40,60,72 | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt` | – | – | – | 281 | – | 59O,100O,182O,247O | – |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt` | – | – | 15,113,125,143 | – | – | 76O | – |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryDocumentReader.kt` | – | – | 86,86,87,87 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryHealthAnalyzer.kt` | – | – | 135,136,139,139,140,140,152,156 | – | – | 62O | – |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryLexicalTerm.kt` | – | – | 9,10,10,22,24,39,40 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt` | – | – | 140,219,220,548,738,740,770,772,860,985,1003,1047,1073,1104,1132,1144,1179,1201,1224,1225,1302,1355,1355,1356,1356,1409,1455,1503,1530,1548,1583,1584,1585,1600,1601,1648,1944,2066,2094,2122,2167,2195,2219,2220,2221,2222,2229,2246,2260,2261,2270,2271,2296,2298,2300,2475,2515,2529,2531,2552,2561,2561,2566,2582,2585,2600,2642,2642,2660,2660,2798,2827,2828,3010,3302,3413,3463,3582,3583,3693,3979,3994,4021,4031,4039,4046,4055,4056 | 3920,3948 | – | 998O,1055O,1082O,1114O,1134O,1165O,1181O,1222O,1487O,1830O,2587O,2967O,3134O,3197O,3392O,3524O | – |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt` | – | – | 72,78,105,108,115,118,121,137 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/data/repository/ProviderExecutionRepository.kt` | – | – | – | 69,304,346 | – | 97O,212O,277O,370O,373O,390O | – |
| `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt` | – | – | 97,108,629,670,672,674,693,706,713,732,777,836,839,842,843,846,857 | 133,225 | – | 265O,437O,454O,459O,811O | – |
| `apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt` | – | – | 113,114,319,320,326,326,327,330,347,348,349,422 | 421 | – | – | – |

**app/design · 8 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt` | – | – | 16,17,330,343,344,351 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriOklch.kt` | – | – | 222,270,484,536 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt` | – | – | 51 | – | – | 148O,161O,170E | – |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriSemanticColors.kt` | – | – | 17 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriSurfaceTokens.kt` | 220 | – | 47 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePack.kt` | 975 | – | 125,127,132,462,920,926,929,931,934,943,944,947,948,951,954,958,959,960,961,962,963,1006,1007,1025,1025,1038,1039,1072,1082,1086,1093,1094,1108,1113,1118,1123,1128,1131,1145,1148,1166,1172,1199,1203,1235,1239,1242,1249,1253,1256,1258,1277,1282,1285,1296,1297,1298,1299,1305 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt` | 160 | – | 171,198,200,270,294,302,306,311,374,374,375,375,385,385,386,386,387,387,388,388,410,410,411,411,421,421,422,509,517,525,527,555,616,635,752,775 | 186,210,240 | – | 577O,664O | – |
| `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt` | – | – | 117 | – | – | – | – |

**app/integration · 33 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/integration/ai/accounts/AntigravityAccountOwner.kt` | – | – | 55,82,372,404,459 | – | – | 187E,230O,246O,360O,456O | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/accounts/CodexManagedConnectionOwner.kt` | – | – | 68,73 | – | – | 104E | 102 |
| `apps/android/src/main/java/com/kiyori/integration/ai/accounts/DeepSeekApiProjection.kt` | – | – | 18,62,90 | 100,177 | – | – | 28 |
| `apps/android/src/main/java/com/kiyori/integration/ai/accounts/DefaultConnectionDirectory.kt` | – | – | 86 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/accounts/UsagePresentation.kt` | – | – | 18,65,152 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/ArtifactTransferService.kt` | 143,152,219 | – | 35,36,52,100,263 | – | – | – | 46 |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationRouteResolver.kt` | 102 | 147 | 106 | – | – | 146C | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt` | – | – | 232,248,427,2019,2021,2026,2059,2061,2105,2164,2187,2285,2414,2425,2442,2577,2673,2744,2768,2795,2798,2825,3256,3270,3272,3297,3453,3453,3472 | 237,274,282,411,423,435,438,447,470,506,539,591,610,617,630,666,673,695,707,710,727,739,745,751,760,782,795,800,827,834,859,876,894,986,1004,1014,1022,1030,1038,1046,1072,1104,1176,1195,1294,1340,1351,1378,1419,1444,1467,1478,1489,1528,1534,1543,1556,1587,1605,1621,1633,1654,1674,1690,1723,1748,1752,1755,1760,1835,1845,1854,1863,1937,1975,1985,2196,2257,2274,2277,2283,2287,2303,2346,2357,2367,2385,2394,2397,2412,2423,2440,2466,2475,2543,2622,2852,2853,2864,2876,2888,2888,2889,2889,2890,2894,2910,2934,2979,2983,2992,3012,3034,3041,3043,3052,3081,3087,3100,3108,3138,3165,3168,3176,3214,3461,3511,3536,3541 | – | 252O,546O,552E,921O,974O,975O,1410O,1827O,1992O,2003E | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt` | – | 985,1391 | 107,147,280,282,517,686,741,755,757,758,804,1220,1220,1584 | 742 | – | 512O,513O,984C | 150 |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineCharacterProjection.kt` | – | – | 14 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/HostToolDispatcher.kt` | – | – | 14,14,99,99,99,100,124,124,316 | 226,310,322,340 | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/ModelDirectory.kt` | 368 | – | 60,125,176,262,473,473,519,521 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/RegisteredRouteHandler.kt` | – | – | 13,21,22,22,38,59,65 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/RuntimeSandboxStorageRepository.kt` | – | – | 372 | – | – | 447O | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/TerminalSessionBroker.kt` | – | – | 134,148,178,187,188,210,221 | – | – | – | 112 |
| `apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubAccountSession.kt` | 170,170,243,251,251 | – | – | – | – | – | 135 |
| `apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubAccountStore.kt` | 43 | – | – | 32 | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubAuthenticationApi.kt` | – | – | 37,66,71,88,91,159 | 37,44,55,65,87,97,123,159 | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubDeviceLogin.kt` | – | 60,75,90 | – | – | – | – | 50 |
| `apps/android/src/main/java/com/kiyori/integration/ai/KiyoriEnvironmentCatalog.kt` | – | – | 29,29,30,30,51,110 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/KiyoriGitHubAccountSection.kt` | 208 | 297 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/navigation/AppRouteCatalog.kt` | – | – | 113 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/navigation/KiyoriAiNavigationIntegration.kt` | – | – | 200,216 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/navigation/WorkspaceOpenCoordinator.kt` | – | – | 34,39 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingContract.kt` | – | – | 138 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt` | – | – | 177,234,553,555,1198,1498 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/http/bridge/WebChatManagementBridge.kt` | – | – | 64 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt` | – | – | 102,105,108,110,149,169,212,225,238,238,262,283,283,312,334,362,366,432,434,444,525,614,615 | 483 | – | 53O,54O | 118 |
| `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt` | – | – | 72,94,507,511,514,529,541,542,544,668 | 180 | – | 611O | – |
| `apps/android/src/main/java/com/kiyori/integration/http/ExternalIntegrationSecurity.kt` | – | – | 121,162,162,178 | – | – | – | 130,157 |
| `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt` | – | – | 436,804,872,877,880,973,1024,1025,1171,1323,1533,1534,1535,1541,1542,1543,1547,1561,1563,1566,1582,1583,1584,1618,1651,1732,1738,1747,1767,1775,1776,2092,2183,2184,2319,2337,2359,2395,2407,2427,2751,2756,2774,2788,2804,2806,2814,2815,2938,2988 | 604,802,3157 | – | 1175O,1179O,1192O,1357O,1428E,1441O,1634O,2808O,2820O,2987O,3074O | – |
| `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt` | – | – | 85,108,119,141,157,162,162,319 | 261,281 | – | – | 66 |
| `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt` | – | – | 263,264,264,265,266,546,550,552,555,586,588 | – | – | – | – |

**app/platform · 128 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/platform/accessibility/KiyoriAccessibilityService.kt` | – | – | 249,269,334,450,453,513 | – | – | 157O | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApi.kt` | – | – | – | 35,52,52,52,59,98 | – | 67O,73O | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountModels.kt` | – | – | 45,46,48,52,53,55 | 62 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountRepository.kt` | – | – | 73,137 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountStore.kt` | 108 | – | 82,86,87,98,99 | 71,74,74,79,94,96,101 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptCatalogClient.kt` | – | – | 18,19,30,48,64 | 109,110 | – | – | 23 |
| `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptConnectionOwner.kt` | 130 | 122,124,126 | 57,88,130 | 57 | – | 50O | 98 |
| `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptLoginTransport.kt` | – | – | 188,230,231,232,233,234,235,236,237,238,240,242 | 125,129 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/LoopbackCallbackReceiver.kt` | – | – | 42,58,78,91,97,97,102,104,105,106,207 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/deepseek/DeepSeekAccountBridge.kt` | – | – | 63,63,108 | – | – | – | 112 |
| `apps/android/src/main/java/com/kiyori/platform/accounts/deepseek/LocalDshClient.kt` | – | – | 79,86,330 | 127,207,209,223,226,228,229,237,241,249,250,257,302,319,369 | – | 251O,326O | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/doubao/DoubaoAccountRepository.kt` | 101 | – | 136,138,138 | 51,61,90 | – | 58O | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt` | – | – | 529,694 | 99,131,152,172,233,233,253,254,260,270,277,281,286,290,298,304,306,312,317,319,324,334,351,352,367,367,371,376,377,377,382,383,388,393,394,394,404,409,410,410,414,416,442,445,461,494,498,522,526,526,528,536,551,553,565,580,593,648,648,678 | – | 549O,588E | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountSecurity.kt` | – | – | 131,132,134,144,146,149,149,150,152,153 | 59,80,144,152,167 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/secure/DeviceRegistrationStore.kt` | – | – | 72,80 | 229 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/accounts/secure/GrantCoordinator.kt` | – | – | 46,46,98,132,168,267 | – | – | – | 51 |
| `apps/android/src/main/java/com/kiyori/platform/ai/KiyoriCommittedResponsesStream.kt` | – | – | – | 25,29,33 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/anima/AnimaTokenizerBridge.kt` | – | – | – | 18,19,20,21 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiApi.kt` | – | – | 47,236 | 87,91,99,104,121,128,128,133,162,180 | – | 126O,140O | – |
| `apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiModels.kt` | – | – | 26,29,30,37 | 46,59,85,86 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliBrowseApi.kt` | – | – | 20,27,34 | 21,28,34,41 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliComments.kt` | – | – | – | 18,19,41 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt` | – | – | 10,27,29,36,42,47,54,80,95 | 12,18,23,27,29,36,47,55,58,73,80,84,95,110,112,121,122,127 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt` | – | – | 48,51,55,57,60,63,136,149,149,219,221 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/acp/AcpConnection.kt` | – | – | 63,88,91,92,96,113,114,126 | 85,97,125,127,135,143,147,157,172,178,184 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/acp/AcpSessionClient.kt` | – | – | 241,241,248 | 11,14,92,97,107,108,109,128,131,146,151,167,172,191,204,205,209,219,232,259,261,267,269,279 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/acp/AcpTransport.kt` | – | – | 47,75,75,93,93,99,113,130,130 | 30,87,101 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt` | – | – | 57,81 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/CodexComponentDiagnostics.kt` | – | – | – | – | – | 152E | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/CodexImageGeneration.kt` | – | – | – | 142,165,165,165 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/CodexImageInput.kt` | – | – | 25,25,55,58,78,78,79,79 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/dsh/DshGatewayTransport.kt` | – | – | 138,174 | 19,25,26,68,79,95,109,128,147,164,165,169,176,189,201,203,204,206,208 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/dsh/DshJournalCodec.kt` | – | – | 48,233,240 | 57,181 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/dsh/DshSessionClient.kt` | – | – | 36,36 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/EncryptedQuotaStore.kt` | – | – | 21,24,104 | 74,115 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/HostCodexProxyRelay.kt` | – | – | 387,387,394 | – | – | 162O,175O | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt` | – | – | 317,558 | 220,298,329,344,366,387,434,448,518,539,540,541,589,605 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/market/ExternalEcosystemMarkets.kt` | – | – | 267,276,287,288,334 | 83,88,88,102,117,258,259,260,280 | – | 242O,256O | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt` | – | – | 210,211,231,238 | 191,197 | – | 601E | – |
| `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeSessionArbiter.kt` | – | – | 46,47,133,145,187,203 | – | – | – | 55 |
| `apps/android/src/main/java/com/kiyori/platform/files/KiyoriFilePickerRequests.kt` | – | – | 15,21 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/lifecycle/KiyoriActivityLifecycle.kt` | – | – | 44,67,82 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogFileMigration.kt` | – | – | 233,233,264,264 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogFileOperations.kt` | – | – | 18 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt` | – | – | 82,281,574 | – | 58U,59U | 388O,416O | – |
| `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogRedactor.kt` | – | – | 23,23,23,23,23,24,24,24,25,25,25,25,25,55,55,55,55,55,55,65,77,77,77,77,77,84,88,88,92,95,95,98,98,101,101,104,107,110,118,138 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogTextFormatter.kt` | – | – | 115 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/memory/KiyoriMemoryCore.kt` | – | – | 20,20,40,40,41 | 19,38 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt` | – | – | 165,483,504,1058,1073,1104,1281,1331 | 509,513,514,1062,1114,1297,1357 | – | 854O,895T,897T,1082O,1099E,1268O,1438E,1643E | – |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyConfigStore.kt` | – | – | 292 | 28 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyLogStore.kt` | – | – | 64,73,89,214,215,223,225,225,243,251,277,285,285,285,287,288 | – | – | – | 36 |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt` | 716 | 493 | 453,455,1199,1227,1831,1969,2111,2141,2168,2703 | – | – | 591O,736O,771O,814O,1200O,1228O,1579O,1621O,1736O,1760O,1853O,1934O,1963O,2057O,2201O,2339O,2419O,2450O,2521O,2620E | – |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyModels.kt` | – | – | 318,565 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriSystemVpnService.kt` | – | – | 40,48,87,93,118,130,166 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/network/MihomoConfigSanitizer.kt` | – | – | 76,77,80,96,104,110,118,121,124,126,127,127,128,141,149,197,198,201,214,222,228,262,265,270,271,272,275,276,293,295,297,329,343,355,415,420,422,442,445,448,449,450,466,469,594,594,594,608,697,698,715,716,717,720,725,775,776,778,779,782,787,790,838,839,840,842,847,851,854,861,862,864,867,873,875,877,998 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/network/MihomoProcessLifetime.kt` | – | – | 46 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/network/MihomoSubscriptionClient.kt` | – | – | 36,187,188,189,190 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/network/MihomoSubscriptionInput.kt` | – | – | 13,43,47,81,105,106,112,113,114,115,117,119,119,122,122,123,124,124,125,125,127,129,130,130,132,132,133,133,135,137,141,144,145,145,146,150,152,154,155,155,156,158,162,163,164,165,166,170,170,171,172,172,174,174,174,176,178 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/network/OutboundCredentialPolicy.kt` | – | – | 93,93,93,98,99,100,117,122 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/protocol/HlsAttributes.java` | – | – | 35,43,47,50,60,61,65,70,78,91,108 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/protocol/HlsByteRange.java` | – | – | 56 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/protocol/HlsManifest.java` | – | – | 33,33,44,57,63,63,64,64,143,148,156,156 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/protocol/KiyoriRequestSequence.kt` | – | – | 9 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt` | – | – | 82 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/CloudEmbeddingService.kt` | – | – | – | 68,99 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/ApiConfigDelegate.kt` | – | – | 71,299,619 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt` | – | – | 60,77,85,137,173,176,271,283,292,305,320,339,345,1273 | – | 1216D | 471O,1070O,1128O,1179O,1214O,1255O | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/ChatDisplayWindowPaging.kt` | – | – | 91,128,129 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt` | – | – | 186,537,538,823,922,929,1460,1555,1826 | 1782 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt` | – | – | 61,64,65,118,137,157,167 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/CurrentChatWindowController.kt` | – | – | 239 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt` | – | 905 | 168,189,241,280,304,305,350,354,363,365,367,390,422,445,454,461,490,509,580,599,702,1025,1045,1083,1308,1320,1397,1472 | 1484 | – | 72O,73O,314E | 312 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt` | 1775 | – | 73,177,179,180,189,255,255,261,269,2007,2057,2121,2137,2141,2187,2709,2748,2830,2921,3200,3270 | 312 | – | 2117O,2125E | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | 2747,2753 | – | 128,129,147,199,206,597,655,663,674,723,1084,1106,1193,1194,1776,2354,2408,2414,2431,2630,2706,3068,3373 | – | – | 595O,605O,802O,885O,1357O,1384E,2197O,2782O,3102O,3237O,3349O | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/PendingInteractionStore.kt` | – | – | 45,76,79,82,91,99,103,103,111,123 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/RunSettlementCoordinator.kt` | – | – | 32,35,47,59,124 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/core/TokenStatisticsDelegate.kt` | – | – | 72,73,74,75,76,83,93,97,111,117,168,170,171,231,239,248,249,250,251,253,255,300,301,302,327,337,339,347,348,356,362 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/floating/ToolPkgFloatingWindowRuntime.kt` | – | – | – | 49,49,93 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/floating/ToolPkgFloatingWindowSession.kt` | – | – | 161,292 | 262,298 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/services/TermuxCommandResultService.kt` | – | – | 33,102 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/storage/ArchiveExtractionBudget.kt` | – | – | 11 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/storage/FileProviderShareGuard.kt` | – | – | 11 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriArtifactStoragePolicy.kt` | – | – | 30,30,58 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/storage/ToolPkgLegacyImportCoordinator.kt` | – | – | 110,432,471 | 680 | – | – | 267 |
| `apps/android/src/main/java/com/kiyori/platform/storage/ToolPkgPrivateDataLayout.kt` | – | – | – | 148 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/storage/WorkspaceAccessResolver.kt` | – | – | – | – | – | – | 54 |
| `apps/android/src/main/java/com/kiyori/platform/util/AnrCaptureBudget.kt` | – | – | 4,24,35,37,37,38,56,78,80,108,118 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/AnrMonitor.kt` | – | – | 104,132,197,209 | – | 197D,337D,434D,444D,468D | 51O,89O,173O,208O,271O,356O | – |
| `apps/android/src/main/java/com/kiyori/platform/util/AtomicFileCommit.kt` | – | – | 23 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/ChatMarkupRegex.kt` | – | – | 16,19,21,28,28,33,38,43,48,58,63,63,68,76,77,85,106,106,113,133,140,147,147,152,157,168,174,201,206,211,216,221,226,231,231,236,259,264,269,281,347,356,506 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/ChatTrace.kt` | – | – | 14,21 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/ChatUtils.kt` | – | – | 13,99,160 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/ColorQrCodeUtil.kt` | – | – | 79,81,84,153,156,217,217,305,306,307,308,371,377,378,379,380,382,383,387,391,393,423,451,462,462,472,473,505,507,540,548,549,569,570,581,582,590,591,592,605,606,608,609,627,639,640,641,642,646,647,648,649,666 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashReportStore.kt` | – | – | – | – | – | 51O | – |
| `apps/android/src/main/java/com/kiyori/platform/util/crash/PlayerCrashCoordinator.kt` | – | – | 38 | – | – | 53E | – |
| `apps/android/src/main/java/com/kiyori/platform/util/DocumentConversionUtil.kt` | – | – | 438 | – | – | 315C,367C,599C,884C,931C | – |
| `apps/android/src/main/java/com/kiyori/platform/util/FileUtils.kt` | – | – | 157,167,176,176,185,185,185 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/HttpMultiPartDownloader.kt` | – | – | 167,167,167,167,170,170,170,230,273,313,322 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/ImagePoolManager.kt` | – | – | 181,344,936,947,951 | 849,873 | – | 920C | – |
| `apps/android/src/main/java/com/kiyori/platform/util/LatexMathMlConverter.kt` | – | – | 95 | 34,35,36 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt` | – | – | 114,220,243 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/LocationUtils.kt` | – | – | 144 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/markdown/SmartString.kt` | 57,63 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/MathMlPlainTextConverter.kt` | – | – | 116,119 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/MediaBase64Limiter.kt` | – | – | 23 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt` | – | – | 216,223,223,286,467 | – | – | 521C | – |
| `apps/android/src/main/java/com/kiyori/platform/util/PortProcessKiller.kt` | – | – | 17,19,23 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/SkillRepoZipPoolManager.kt` | – | – | 40,41 | – | – | 52O | – |
| `apps/android/src/main/java/com/kiyori/platform/util/SmokeAssessment.kt` | – | – | – | 114 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/stream/HotStream.kt` | – | – | 191 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/stream/plugins/StreamMarkdownPlugin.kt` | – | – | 478,521,611,670,1339,1372 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/stream/RevisionAppliedText.kt` | – | – | 9,34 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/stream/RevisionEventRelay.kt` | – | – | 17,18,23,76,104 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/stream/Stream.kt` | – | – | 115,120,120,123,163,163,186 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/stream/StreamGroup.kt` | 172,173 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/stream/StreamKmpGraph.kt` | – | – | 166,313 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/stream/StreamOperators.kt` | 135,135 | – | 409,409 | – | – | 70O,72O,172O,562O,587O,602E | – |
| `apps/android/src/main/java/com/kiyori/platform/util/stream/TextStreamRevisionTracker.kt` | – | – | 66,72,76,78,92,109 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/StructuredAssistantContentParser.kt` | – | – | 111,117,140 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/TextBoundaries.kt` | – | – | 7,7,15,15 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/TextSegmenter.kt` | – | – | 116,141 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/TokenCacheManager.kt` | – | – | 107,108,196,196 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/ToolPkgArtifactMinifier.kt` | – | – | 14 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/ToolPkgJsAstMinifier.kt` | – | – | – | 29 | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/TtsCleaner.kt` | – | – | 56,58,61,64,104 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/TtsSegmenter.kt` | – | – | 41,69,123,137,154 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/util/WaifuStreamUpdates.kt` | – | 164,175,193 | 118,118,149 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/platform/window/KiyoriStatusBarAppearance.kt` | – | – | 28 | – | – | – | – |

**app/ui · 55 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/ui/chat/SubagentPresentation.kt` | – | – | 54,67,110 | 115 | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslScrollStateStore.kt` | – | – | 45,45 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslDebugSnapshotStore.kt` | – | – | 57,60,73,136,335 | 105,132,143,238,242,252,255,258,262,271,279,293,424 | 116R | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslGeneratedRenderers.kt` | – | – | 167,179,245,246,247,298,377,430,484,491,492,658,712,753,789,902,1014,1198,1208,1230,1301,1361,1413,1454,1486,1524,1576,1612,1650,1682,1734,1781,1819,1881,1913,2145,2231,2293,2353,2391,2598,2639,2848,2889,2970,3011,3064,3100,3235,3302 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt` | – | – | 335,339,394,421,795,973,1009,1571,1647,1654,1655,2006,2160,2191,2211,2268,2269,2270,2271,2272,2273,2274,2362,2379,2393,2452,2458,2468,2508,2568,2581,2582,2592,2595,2607,2611,2612,2614,2615,2616,2618,2639,2641,2642,2645,2646,2647,2648,2649,2650,2724,2733,2736,2737,2741,2742,2746,2747,2748,2749,2750,2751,2755,2756,2757,2758,2769,2770,2771,2772,2776,2777,2778,2779,2780,2800,2801,2802,2803,2804,2805,2827,2828,2829,2830,2831,2832,2855,2856,2857,2858,2867,2868,2869,2871,2872,2873,2876,2877,2880,2881,2906,2907,2908,2910,2911,2912,2915,2916,2919,2920,2945,3006,3008,3008,3020,3021,3024,3024,3041,3053,3057,3058,3059,3060,3061,3062,3088,3091,3197,3218,3221,3225,3231,3247,3268,3542,3773,3868,3872,3873,3874,3875,3876,3877,3916,3917,4056,4057,4069,4069,4084,4084,4119,4119,4120,4120,4141,4141,4142,4142,4143,4143,4144,4144,4166,4167,4168,4197,4200,4223,4226,4249,4252,4271,4272,4273,4291,4295,4300,4309,4317,4328,4329,4330,4331,4332,4339,4340,4341,4342,4350,4488,4489,4490,4491,4492,4543,4545,4549,4550,4561,4571,4574,4575,4594,4599,4619,4624,4626,4627,4629 | 410,469,498,508 | – | 548O,1034O,2545O | – |
| `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt` | – | – | 152,255,264,264,266,277,278,300,300,308,308,316,316,339,340,342,343,346,347,348,349,389,390,391,407,408,411,411,414,416,427,427,428,428,447,447,459,461,490,524,528,540,541,545,547,548,595,606,610,612,635,693,722,723,784,839,849,850,853,862,874,876,901,908,982,1007,1008,1012,1018,1019,1075,1085,1092,1099,1110,1120,1127,1133,1134,1135,1136,1147,1148,1149,1150,1151,1446,1447,1448,1449,1450,1451,1452,1453,1454,1455,1456,1457,1458,1528,1544,1555,1556,1565,1572,1576,1595,1638,1639,1669,1677,1680,1681,1691,1693,1749,1773,1779,1782,1851,1872,1884,1899,1913,1925,1941,1952,1968,1972,1988,1992,2039,2041,2055,2058,2066,2154,2156,2188,2209 | 727,733 | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/JLatexMathCompatibility.kt` | – | – | 34,42,68,73,76,192,205,214,215 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/LatexCache.kt` | – | – | 63,97 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/LatexFormulaSupport.kt` | – | – | 41,67,68,79,99,107,108,114,136,139,188,188,339,360,377,393,413,416,421,503,504,509,512,528,541,567,579,588,588,588,607,615,628,663,675,747,752,790,792,813,815,816,817,818,819,820,821,835,837,843,858 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt` | – | – | 206 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/UIOperationOverlay.kt` | – | – | 371,371,372,372 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayOverlay.kt` | – | – | 58,59,60,60,451 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayPreviewHost.kt` | – | – | 347,353,354 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayTouchMapper.kt` | – | – | 146,153,154,159,160 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/gestures/AiContentHorizontalGestureOwnership.kt` | – | – | 38,60 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/icons/LogoLoader.kt` | – | – | 157,167 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/icons/MaterialIconNameResolver.kt` | – | – | 21,41 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/BareUrlLinkifier.kt` | – | – | 6,27,82,107,117,154 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt` | – | – | 123,127,143,149,295,1223,1226,1303,1309,1380,1386,1653,1654 | – | – | 953O,957O | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMonospaceCodeBlockBody.kt` | 114,137,143 | – | 87,88,88,89,121,121,122,129,145,145,146,153,192,304,312,313,667,668,708,709,877,877,897,927,932,958,961 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/DisplayMathBlock.kt` | – | – | 143 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/DisplayMathExpression.kt` | – | – | 88,95,102,115,117,120,206 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/EnhancedCodeBlock.kt` | – | – | 68,88,95,114,114,137,138,149,150,184,194,196,228,243,912,912,913,913,922,922,923,923,1055,1332,1353,1356,1402,1418 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/EnhancedTableBlock.kt` | – | – | 234,235,236,264,303,353,354,378,378,388,388,398,398,634,634,860,860,884,885,900,900,902,914,992,1036 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/FencedCodeBlockContent.kt` | – | – | 26,33,52,56,66,68 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownCodeTypeface.kt` | – | – | 26 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownImageRenderer.kt` | – | – | 79,81,82,89,92 | – | 497D | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownInlineSpannable.kt` | – | – | 106,564,564,617 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownPlainTextRenderer.kt` | – | – | 50,160,163,168 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/StreamMarkdownRenderer.kt` | 909,922 | – | 204,204,242,249,253,345,393,394,398,413,414,415,454,454,455,455,462,618,631,639,641,799,914,927,1026,1057,1229,1238,1307,1498,1521,1610,1618,1620,1624,1645,1652,1665 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/XmlRenderPluginRegistry.kt` | 588 | – | 305,463,575 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/common/RememberLocal.kt` | – | – | 45,46,47,48,49,51,79,80,81,82,83,90 | 55,57 | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriAlertDialog.kt` | – | – | 64 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt` | – | – | 633 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt` | 676,694,704 | – | 137,137,137,140,733,751,903,917 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt` | – | – | 196 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriMediaHubChrome.kt` | – | – | 249 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt` | – | – | 82 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriPageLifecycle.kt` | – | – | 15,18,26 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriRuntimePillStrip.kt` | – | – | 61 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriTopBarActions.kt` | – | – | 93 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/ManagedDragonBonesView.kt` | – | – | 37,41,42 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsSpotAnchor.kt` | – | – | 51,51,54,80,136,137 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/components/ToolboxOutputChunks.kt` | – | – | 11,11,12,12 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/engines/CodexPermissionDrawer.kt` | – | – | 65 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/engines/ConversationStatusProjection.kt` | – | – | 74,74 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt` | – | – | 57,72 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/engines/EngineModelPanel.kt` | – | – | 257 | – | – | 280C,867C | – |
| `apps/android/src/main/java/com/kiyori/ui/engines/ExecutionBranches.kt` | – | – | 104 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/engines/KiyoriEngineBrandIcons.kt` | – | – | 49 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/engines/MessageArtifactDeliveryStrip.kt` | – | – | 48 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/engines/ModelPickerState.kt` | – | – | 20,21,86 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/media/OriginalImagePager.kt` | – | – | 34,58,58 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/media/OriginalImageView.kt` | – | – | 85 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/ui/speech/TtsWorkbenchViewModel.kt` | – | – | – | – | – | 117O | – |

**apps/android · 7 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/build.gradle.kts` | – | – | 84,166,166,170,170,173,177,256,296,297,310,310,340,406,463,493,781,787,794,806,814,820,832,883,889,899,906,913,920,929,945,1100,1117,1145,1164,1165,1166,1230,1281,1295,1297,1376,1446,1463,1478,1663 | – | – | – | – |
| `apps/android/src/main/assets/templates/flutter/android/build.gradle.kts` | – | – | 15 | – | – | – | – |
| `apps/android/src/main/assets/templates/java/build.gradle.kts` | – | – | 40,45 | – | – | – | – |
| `apps/android/src/main/assets/templates/java/src/main/java/com/kiyori/app/Calculator.java` | – | – | 43 | – | – | – | – |
| `apps/android/src/main/assets/templates/java/src/main/java/com/kiyori/app/Main.java` | – | – | 8,24 | – | – | – | – |
| `apps/android/src/main/java/com/k2fsa/sherpa/mnn/OnlineRecognizer.kt` | – | – | 119,120,121 | – | – | – | – |
| `apps/android/src/main/java/com/k2fsa/sherpa/mnn/Vad.kt` | – | – | 55,55 | – | – | – | – |

**apps/antigravity-runtime · 6 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/antigravity-runtime/build.gradle.kts` | – | – | 22,30,70 | – | – | – | – |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt` | – | – | – | 34,98 | – | 59C,79O | – |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySandboxStorage.kt` | – | – | – | – | – | – | 32 |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt` | – | – | 29,30,30,181,182,370,371,411,412 | – | – | 227O,632O | – |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityStdioPump.kt` | – | – | 51,64,65,103,123 | – | – | – | – |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/NativeCli.kt` | – | – | 94,95,99,100,106,113,114,117,118,123 | – | – | – | – |

**apps/codex-runtime · 4 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexSandboxStorage.kt` | – | – | – | – | – | – | 32 |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt` | – | – | 125,126,145,146 | 225 | – | – | – |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/RuntimePolicy.kt` | – | – | 30 | – | – | – | – |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/StdioPump.kt` | – | – | 107,126 | – | – | – | – |

**extensions/apktool · 12 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `extensions/apktool/runtime_helper/build.gradle.kts` | – | – | 63,66 | – | – | – | – |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/ApkArchiveSupport.java` | – | – | 54,62,131,134,134,146,148 | 21,22,23,24,48,56,63,75,84,85,86,87,88,89,90,91,98 | – | – | – |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/ApkReverseHelperFacade.java` | – | – | 168,207,228 | 27,30,184 | – | – | – |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/ApktoolBridgeSupport.java` | – | – | – | 40,75,94,133 | – | – | – |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/ElfSupport.java` | – | – | 11,16,34,39,39,41,46,46,55,55,67,73,82,85,89,94,124,125,125,126,126,129,130,157,170,192,192,195,195,200,202,202,205,207,208,209,210,213,219,226 | – | – | – | – |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/JadxBridgeSupport.java` | – | – | 86 | 43 | – | – | – |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/ManifestSupport.java` | – | – | 17,68,83,86,87,88,89,90,91,92,93,94,95,96,100,171,188 | 49,57,58,59,60,61,62,63 | – | – | – |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/ReflectionSupport.java` | – | – | 44,74,83,107,112,113,115 | – | – | – | – |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/SearchSupport.java` | – | – | 209,266,268,317,375,389,394,431,448,453,468,477,483,491,496,496,527,529,536,607,607,617,643,648,648,649,649,657,657,665,665 | 36,43,52,59,222,251,290,326,353,407,457,498,533,553,562 | – | – | – |
| `extensions/apktool/runtime_patch_src/brut/androlib/res/AaptManager.java` | – | – | 42 | – | – | – | – |
| `extensions/apktool/runtime_patch_src/brut/androlib/res/decoder/ResNinePatchStreamDecoder.java` | – | – | 24,49,49,57,57,93,99 | – | – | – | – |
| `extensions/apktool/runtime_patch_src/jadx/zip/parser/ZipDeflate.java` | – | – | 15,21,21,22,24,24 | – | – | – | – |

**feature/about · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/about/screens/KiyoriOpenSourceLicensesPage.kt` | – | – | 250,265 | – | – | – | – |

**feature/agreement · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/agreement/screens/KiyoriAgreementScreen.kt` | – | – | 547,613,681,681 | – | – | – | – |

**feature/anime · 23 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeBackupSelection.kt` | – | – | – | 7,21,22,27 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeBangumiAccount.kt` | – | – | 54,55,56,56,57,57,57,57,57,58,58,58,160 | 17,81,86,91 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeBundledRules.kt` | – | – | 28 | 11,12,18 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeDetail.kt` | – | – | 59,155,156,171,171,190,252,253,256 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeDownloadGroups.kt` | – | – | 19,21,23 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeImageSearch.kt` | – | – | 61,67 | 32 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeLinkPlayback.kt` | – | – | – | 13 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeModels.kt` | 213 | – | 138,257 | 46,57,58,58,60,60,60,105,121,121,128,133,133,135,144,159,163,172,231,254,256 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt` | – | – | 297 | 144,162,165,167,168,182,185,189,193,195,200,200,201,202,205,213,215,223,232,234,237,242,246,251,260,281 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimePageMedia.kt` | – | – | 18,18,22,25,25,25,34,47,51 | 25,58 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimePlayback.kt` | – | – | 36,39,48,203,206,227,250,260,261,269,283,298 | 135,136,171,182,183 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt` | – | – | 100,233,233,240,240,240,241,241,246,246,250,252,253,256,256 | 186,187,187,188,188,189,189,190,190,191,191,192,195,202,204,207,210,218,224,225 | – | 102O,108O,111O,119O,131O,137O,141O,146O,150O,154O,157O,162O,167O | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEditor.kt` | – | – | – | 31,33,34,50,98,99,100,100,135 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt` | – | – | 36,45,46,47,48,67,73,78,151,153,153,171,171,174,176,180,181,183,184,188,263,321,348,351,392,440,443,450,452,487 | 93,131,132,142,155,183,184,194,194,198,261,263,286,286,317,318 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt` | – | – | 241,244,434,435,435,437,595,634,653,655,706,711,712,715,716,716,847 | 732 | – | 795O | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSearchQuery.kt` | 49,49,55 | – | 13,13,15,16,17,19,23,25,26,31,31,37,37,49,49,49,49,50,50,52,53,55 | 22,22,24,43,52,54 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt` | – | – | 322,338,351 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePresentation.kt` | – | – | 6 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt` | – | – | 161,161,163,188,188,189,189,190,192,216,216 | 65,66,69,73,117,120,123,124,144,145,236,245 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSyncplay.kt` | – | – | – | 72,110,110,110,119,125,125,125,141,143,170 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSyncplayProtocol.kt` | – | – | 75,76 | 21,21,21,22,25,26,29,52,54,54,56,59 | – | 10O | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeUtilityPages.kt` | – | – | 348 | 157,159,190,213,292,353 | – | 210O,341O | – |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeWatchContent.kt` | – | – | 83,161,162,295,310 | – | – | – | – |

**feature/assistant · 4 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/assistant/components/AvatarConfigSection.kt` | – | – | 76,243,245,247,249,275,277,279,281,307,309,311,313,486,495,530,538 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/assistant/components/AvatarPreviewSection.kt` | – | – | 75,75,105 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/assistant/components/VoiceAutoAttachComponents.kt` | – | – | – | – | – | 397O | – |
| `apps/android/src/main/java/com/kiyori/feature/assistant/viewmodel/AssistantConfigViewModel.kt` | – | – | 60,163,178,196,250,258 | – | – | – | – |

**feature/bilibili · 9 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/bangumi/BangumiScreen.kt` | – | – | 193,215 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt` | 148 | – | 154 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCommentsScreen.kt` | – | – | – | – | 142D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt` | 235,238,244,269 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliFeedScreen.kt` | 118 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliHubScreen.kt` | – | – | 113,155,157,162 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt` | 178,197,267 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliResourceScreen.kt` | 69 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliSharedUi.kt` | 122 | – | – | – | – | – | – |

**feature/browser · 24 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt` | – | – | – | 43 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserConsoleScript.kt` | – | – | 57,57,104,112,113 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserConsoleSheet.kt` | – | – | 419,421 | 139 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserExtensionCards.kt` | – | – | 158 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserPageTools.kt` | – | – | – | – | – | 148O | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserReaderScreen.kt` | – | – | 450,464,474,645 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationBatch.kt` | – | – | 11,15,26,51,52,55,62,69 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationDocument.kt` | – | – | 17,17,20,24,31,33,52,72,89,105,121,134,141 | 127,127 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationSettingsSheet.kt` | – | – | 461 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationUi.kt` | – | – | 126,130 | 91,118,120,121 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/UserscriptLogExportHelper.kt` | – | – | – | – | 24U | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/UserscriptSourceExportHelper.kt` | – | – | – | – | 27U | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt` | – | – | 916,929,958,1749,1750 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserDiagnosticSheet.kt` | – | – | 503 | – | 705U | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserImageViewer.kt` | – | – | 80,133,183,184,273 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt` | 392 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionDownloadDrawer.kt` | – | – | 159,464 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionDownloadDrawerDialogs.kt` | – | – | – | – | 1012D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionFloatingTheme.kt` | – | – | – | 71,80 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionHistorySheet.kt` | – | – | 370,379,379,589,590,678,760,826 | – | – | 167O,382O,825O | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionNetworkLogSheet.kt` | – | – | 235,1256,1256,1260,1263 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptDetail.kt` | – | – | 119,249 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt` | – | – | 93 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptSheet.kt` | – | – | 444 | – | 1559D | – | – |

**feature/camera · 4 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoImageEditors.kt` | – | – | 160,262,262,262,262 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionPresentation.kt` | – | – | 20,20,46,53,53,53,53,53,55,55,68,70,77,86,92,93,104,106,109,109,109,110,110,111,111,112,112,112 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchScreen.kt` | – | – | 487,504 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt` | – | – | 53,57,63,83,84,86,87,107,109,110,111,112,113,113,121,122,128,130,144,154,156,159,159,160,175,189,194,197 | – | – | – | – |

**feature/chat · 145 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/AiMessageActionBar.kt` | – | – | 75 | – | 433D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt` | 259 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentSelector.kt` | – | – | 263 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt` | – | – | 459,738,740,2352 | – | 2145D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatAutoFollowController.kt` | – | – | 35,113,115 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryPresentation.kt` | – | – | 88 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt` | 886,2117,2319 | – | 181,516,721,722,958,959,1014,1032,1034,1036,1093,1094,1106,1107,1229,1230,1266,1353,1388,1578,1662,2588,2625,2627,2647,2648,2719,2720 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt` | 428,901,1245,1359,1438,1560,1616,1973,1992 | – | 393,580,581,581,602,612,622,663,756,878,878,889,891,902,932,981,988,993,994,1021,1022,1105,1141,1171,1200,1237,1609,1974,2201,2248,2251,2753,2787,2788 | – | – | 252O,256O | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelectorComponents.kt` | – | – | 833 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt` | – | – | 20,32,32,164,165 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageHeightMemory.kt` | – | – | 16 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatRowsCache.kt` | – | – | 8,28,30,59,70,70,71,83,83,95,210,211,230,239,268,268,278,298,299,300,302,303,319,320,323,334,372,372,378,378,385,385,403,403 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt` | – | – | 688,718 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenHeader.kt` | 156,160,164,164,165,165,188,242,248,327 | – | 177,194 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt` | – | – | 737,793,976,982 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsFormatter.kt` | – | – | – | – | 165V,167V,186V,194V | 153O,181O | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsLedgerComponents.kt` | – | – | – | – | 244D,410D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsSheet.kt` | 920,920,1087 | – | 142,143,144,177,195,195,196,196,202,202,279,280,282,493,502,844,859,1161,1735 | – | – | 886O,892O | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ConversationDragToReference.kt` | – | – | 111,121 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/engine/EngineApprovalSheet.kt` | – | – | 248,253,261,299,311,338,339,352,353,406,421,431,433,440,441,453 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/CacheWindowLogic.kt` | 373,388,402,452,453 | – | 30,52,128,352,353,354,354,373,388,402,406,411,415,422,433,445,452,453,459,510 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/IntervalList.kt` | – | – | 30,32,34,42,48,55,56,60,88,88,90,123,124,128,140,142,159,176 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyItemScope.kt` | – | – | 33,33,34,34,35,35,35,36,37,37,41,42,47,48,48,49,49,53,54,61,62,62,63,63,67,68,78 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayout.kt` | – | – | 35,41,56,74,80,95,97,101,160 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutBeyondBoundsInfo.kt` | – | – | 26,28,28,30,34,37,37,38,44,44,63,96 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutCacheWindow.kt` | – | – | 55,87 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutIntervalContent.kt` | – | – | 24,45,45,52,60 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutItemAnimation.kt` | – | – | 87,87,97,119,260,261,262 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutItemAnimator.kt` | 257,290,315,371,393 | – | 68,117,130,216,232,245,290,315,371,393,410,410,417,418,493,505,506,509,518 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutItemContentFactory.kt` | – | – | 28,32,39,49,65,70 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutItemProvider.kt` | – | – | 25,29,40,40,47,49,66,74,85,117 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutKeyIndexMap.kt` | – | – | 25,26,29,32,37,37,41,49,49,61,62,84,85 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutMeasuredItem.kt` | – | – | 45,56,61,62 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutMeasurePolicy.kt` | – | – | 24,28,29,29,30 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutMeasureScope.kt` | – | – | 35,36,38,46,47,55,56,57,58,60,79,87,95,103,111,112 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutNearestRangeState.kt` | – | – | 49 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPinnableItem.kt` | – | – | 33,41,63,82,106,107,111,117 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchState.kt` | 862 | – | 54,55,59,76,115,116,116,124,150,154,155,155,167,173,230,241,295,309,319,330,333,433,434,851,858,859,862,865,915,915 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutScrollDeltaBetweenPasses.kt` | – | – | 40 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutScrollScope.kt` | – | – | 48,76,76,84,84,86,86,91,102,108 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutSemantics.kt` | – | – | 211 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutStickyItems.kt` | – | – | 29,44,71,134,135,164,166,166 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListCacheWindowStrategy.kt` | – | – | 30,130,133,138 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListItemInfo.kt` | – | – | 22 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListLayoutInfo.kt` | – | – | 25,27,30,39,45,47,51,51 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListMeasure.kt` | – | – | 207,296,303,522,555,579,581 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListMeasuredItem.kt` | – | – | 49,49,74,110,122,132,137,140,141,154,154,166,166,180,197 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListMeasuredItemProvider.kt` | – | – | 45 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListMeasureResult.kt` | – | – | 32,51,53,55,57,59,61,63,65,79,80,85,87 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListPrefetchStrategy.kt` | – | – | 32,33,33,34,41,42,59,66,67,76,91,101,117,145,258 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListScrollPosition.kt` | – | – | 40,83,84 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListScrollScope.kt` | – | – | 24,27,29,30,30,30 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListState.kt` | – | – | 66,71,86,91,94,114,121,144,146,149,165,181,206,236,240,292,298,381,381,396,397,420,451,452,455,697,705,705,711,712,718,718,726,727,734,734,742,743 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazySaveableStateHolder.kt` | – | – | 31,35,35 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/PrefetchScheduler.android.kt` | 180 | – | 64,64,64,65,66,66,66,66,104,237,238 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/PrefetchScheduler.kt` | – | – | 24,28,49,62,65,72,83 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/RecyclerLazyColumn.kt` | – | – | 30,30,61,173,174,176,209,210,212,245,246,248,281,282,284,297,297,304,306,308,309,310,310,310,318,319,322,356,356,363,365,367,368,369,378,379,382 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/LinkPreviewDialog.kt` | – | 128 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/MemoryFolderSelectionDialog.kt` | – | – | 364,372 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/MessageActionBottomDrawer.kt` | – | – | – | – | 295D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/MessageEditor.kt` | 495 | – | 100,101,102,293 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/MessageInfoDialog.kt` | – | – | – | – | 68D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/AcademicSearchToolResultDisplay.kt` | – | – | 233 | 83,89 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ChatTraceDrawerHost.kt` | – | – | 21 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt` | – | – | 156,239,277,349,350,351,362,767,798,882,1116,1117,1118,1138,1216,1310,1311,1312,1387,1388,1439,1473 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/DeepSeekWebSearchToolResultDisplay.kt` | – | – | 58,59 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/DetailsTagRenderer.kt` | – | – | 97,112 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/DeviceActionToolResultDisplay.kt` | – | – | 321 | 133 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ExecutionTimeline.kt` | – | – | 23,23,95,101,120,129 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/GenericWebSearchToolResultDisplay.kt` | – | – | 536 | 111,447,451 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/OpenAIWebSearchEvidenceParseFailureLogger.kt` | – | – | 40,43 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/OpenAIWebSearchResultPresentation.kt` | – | – | 114,115,122 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/OpenAIWebSearchToolResultDisplay.kt` | – | – | 84 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/PairedToolStepCard.kt` | – | – | 65,69 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ParamVisualizer.kt` | – | – | 30,30,38,38,54,54 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/PhoneAutomationResultCard.kt` | – | – | 139,139,139,217,217,222,224,225,226,227,228,229,230,231,232,233,234,235,236,237,250,273,278,291,296,302,303 | 152 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ThinkToolsXmlNodeGrouper.kt` | – | – | 73,76,80,83,100,103,110,110,110,115,133,260 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolCallPairingResolver.kt` | – | – | 92,135,135,141,142,148,162,163,167,173,179,188,248,254,273,289,305,306,321,446,462,464,464,499,500 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolDisplayComponents.kt` | – | – | 269,341,341,349,349,367,522,562,563 | 440,451 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolExecutionInspectorDrawer.kt` | – | – | 729,747,748,749,750,753,754 | 721,722 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolResultDisplay.kt` | – | – | – | 232,233 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/WeatherToolResultDisplay.kt` | – | – | 236 | 79 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/PhoneAutomationChatCards.kt` | – | – | 252 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ShareImagePreviewDialog.kt` | – | – | – | – | – | 219O | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt` | – | – | 224 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleImageBackgroundSurface.kt` | – | – | 35,124,127,133 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt` | – | – | 837,846,847,932,932,949,950,951,952,956,958 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt` | – | – | 568,577,578,664,665,683,684,685,686,690,692 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt` | – | – | 439,1162,1163,1312,1413,1664,1665,1666,1668 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt` | 782,792 | – | 173,219,220,490,586,608,652,1422 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/EngineSlashCommands.kt` | – | – | 136,136,140,142,156,161,164 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/InputMenuTogglePluginRegistry.kt` | – | – | 105,130,156,199 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt` | – | – | 977 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/PendingQueueSubmission.kt` | – | – | 26,30 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ToolPromptManagerDialog.kt` | – | – | 97,222 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt` | – | – | 570,1320 | – | – | 337O,341O | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/VirtualDisplayHeaderControl.kt` | 364 | – | 165,916 | – | 2202D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt` | – | – | 609,667,728,820,833,855,878,992,1008,1018,1102,1113 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt` | – | – | 113,164,203,204,311,343,364,365,395,457,488,506,571,623,642,643,696,696,705,705,721,721,794,794,896,1014,1014,1024,1025,1029,1029,1113,1133,1134,1137,1163,1258,1560,1563,1602,1610,1617,1660,1692,1701,1702,1734,1735 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerChrome.kt` | – | – | 114,123 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerSession.kt` | – | – | 36,42,57,60,63,70,73,76 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualEditorialDesign.kt` | – | – | 259 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualGestures.kt` | – | – | 72,76,85,85 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualSandboxWebViewCard.kt` | – | – | 139,364,365,368,500,501,505,508 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualTimelineModel.kt` | – | – | 14,14,16,17,22,25,26,34 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualWidgetRuntime.kt` | – | – | 80,88,89 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/WorkspaceExportValidation.kt` | – | – | 6,6 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/AuditPagedText.kt` | – | – | 51,51,52,52 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/CodexWorkbenchRuntimeCard.kt` | – | – | 79,80 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | 1511 | – | 1390,1406,1779,1780,1781,1838,1858,2092,2145,2152,2157 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt` | – | – | 543,545,1099,1131,1131,1132,1139,1145,1147,1147,1148,1153,1229,1324,1327,1328,1329 | 2321,2344 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationMessages.kt` | – | – | 378,378,380,381 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt` | – | – | 171,171,177,177,313,369,370,509,526,534,538,610,1441,1442,1452,1474,1475,1558,1559 | 1574 | 1454V | 264O,268O | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt` | 242,2066,2286 | – | 1212 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/EnginePatchReview.kt` | – | – | 46,54,75,82,126,127,258,258,271 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt` | 772 | – | 864,884,908,909,929,931,932,933,938,949,969,970,973,974,987,988,1001,1002,1017,1105,1108,1109,1117,1133,1135,1166,1182 | – | – | 455O | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceComponents.kt` | – | – | 113,509,510 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceTextEditor.kt` | – | – | 26 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | 2455,2868 | – | 2094,2099,2353,2646,2856,2905 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/util/MentionTokenUtils.kt` | – | – | 41,57,68,77 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/util/MessageImageGenerator.kt` | – | – | – | – | – | 401O | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | – | – | 163,290,400,591,1615,1624,1676,1686,1732,1877,2034,2040,2044,2052,2540,2548,2552,2694,3253,3329,3338,3526,3972,4117,4129,4145,4151,4151,4164,4172,4272,4279,4288,4297,4310 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/PendingMessageQueueStore.kt` | – | – | 68,72,81,140,172,195,225,225 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt` | 708,711 | – | 345,472,477,645 | – | 680D | 458O,610O | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt` | – | – | 89,1740,1806,1809,1875,2027,2030,2129 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CodeFormatter.kt` | – | – | 47,91,112,117,118,123,131,136,137,146,163,204,295,302,374,379,379,379,412,416 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/completion/CompletionProvider.kt` | – | – | 62,82,82 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/completion/DartCompletionProvider.kt` | – | – | 78,80,87,89,96,98 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/completion/DefaultCompletionProvider.kt` | – | – | 34,37 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/completion/HtmlCompletionProvider.kt` | – | – | 94,119,135,137,145,147,165,165,165,165,165 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/completion/JavaScriptCompletionProvider.kt` | – | – | 33,121,121,121,141,143,150,152,159,161,164 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/completion/KotlinCompletionProvider.kt` | – | – | 32,101,101,101,121,123,130,132,139,141,148,149,157,159 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDiffDecorations.kt` | – | – | 52,55,59,70,74,158,305 | 374,375,390,391 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt` | – | – | 36,40,66,67,86,155,188,189,201,202,540,549,589,590,595,602,605,634,635,647,653,654,655,816,819,819,833,833,844,846,858,869,871,875,878,878 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorSyntaxHighlighter.kt` | 234 | – | 60,64,95,124,128,140,144,147,147,147,153,164,173,178,178,181,182,205,207,260,260,261,264,265,276,282,293,293,293,293,293,293,303 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorVisualLayout.kt` | – | – | 63,71,91,104,124,130,156,162,196,319,358,379,398 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/KiyoriCodeEditorStudio.kt` | – | – | 232,307,323,602,618,632 | 114,129 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/language/LanguageSupportRegistry.kt` | – | – | 17,21,29,37,38 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/ParentInterceptingWebView.kt` | – | – | 14 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorState.kt` | – | – | 40,41,41,78,79 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceRestorePlan.kt` | – | – | 21 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceScreen.kt` | 62 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceServerSecurity.kt` | – | – | 206,208,255,256,257,280,281,288,289,290 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceSetup.kt` | 345 | 330 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceFileSelector.kt` | 116 | – | – | – | – | – | – |

**feature/demo · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/demo/screens/ShizukuDemoScreen.kt` | – | – | 94,96 | – | – | – | – |

**feature/documents · 63 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentAiPanel.kt` | – | – | 188 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentArchiveReader.kt` | – | – | 80,88,93,95,95,95,99,99,107,121,136 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentChapterProgress.kt` | – | – | 15,15,27,50,53,53 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentCopyTarget.java` | – | – | 22,22,23,75,76,77,77,79 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentDraftCodec.java` | – | – | 22,50,53,74,74,75,80,80,88,97,99,100,126,126,141,141,142,142,150,150,162,162,164,175,175,187,189,193,197,198,198,222 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentEditBatch.java` | – | – | 41,41,45,45 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentFindPage.kt` | – | – | 34,38,49,66,97 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt` | – | – | 56,56 | 27,28,29,30,31,38,40,44,45,50 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt` | – | – | 50 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentListPolicy.kt` | – | – | 57 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentLiteralSearch.java` | – | – | 32,33,42,43,52,54,54,54,55,55,56,88,88,89,89,112,113,123,144,145,150,150,151,154,157,157,159 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentMarkdownInline.kt` | 107,110,114 | – | 10,10,16,44,86,115,158,158,164,165,165,165,165,170,170,173,176,176 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentMarkdownStructure.kt` | – | – | 34,35,40,45,59,59,62,86,87,95,98,106,111,111,115,138,166,172,172,174,176,176,181,181 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentModel.kt` | – | – | 118,134,144 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarration.kt` | – | – | 54,65,79,79,80,80,83,83,84,91,91,93,94,97,102,107,107,113,113,116,116,120,120 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt` | 151 | – | 103,111,225,236 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelChinese.kt` | – | – | 20,21,25,29,29 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelControls.kt` | 92,107,432,435 | – | 266 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelEpub.kt` | – | – | 44,51,52,59,59,60,60,97,112,138,145,151,173,173,179,215,215,221 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelInfo.kt` | – | – | 56,56,56,57,57,57,115,140,141,147,149 | 59,68 | 102D | 88O,92O | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelLayout.kt` | 200 | – | 109,109,112,113,121,160,167,199,211,211,214,214,215,215 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelPresetEditor.kt` | – | – | 121,121 | 43,46,52,57 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelPresetLayout.kt` | – | – | 9,9,10,11,11,12,12,13,13,14,14,15,15,16,16,17,40,46 | 19,24,25 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelReadingBody.kt` | 146,147,159 | – | 48,51,125 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStorage.kt` | – | – | 53,83,83,84,84,117 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStyle.kt` | – | – | 144,144,156,157 | 69,82,83,83,84,85,86,92,122,125,129 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStyleDrawer.kt` | – | – | 66,69 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelTextBlock.kt` | – | – | 16,23,56,76,79,85,85 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelTypesetting.kt` | – | – | 78 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` | – | – | 606,678 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeCommand.kt` | – | – | 84,88,89,95,101,102,103,110,116,122,124,129,132,142,149 | 60,162,171,173 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeFiles.kt` | – | – | 69 | 109,143,183,197,373 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeInput.kt` | – | – | 68,68,69,69 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeInteraction.kt` | – | – | 24,25,26,27,31,38,39,42,44,44 | 27 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeNativeBackend.kt` | – | – | 40,47,47,47,48,48,51,51,55,55,56,59,63,63,64,68,68,68,68,73,73,76,77,77,77,218,219 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeNavigation.kt` | – | – | 9,14,22,24 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficePackage.kt` | – | – | 70,75,75,76,76,77,77,78,78,108 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt` | – | – | 598,781,930,1015,1033,1033,1034,1034,1840,1862,1968 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeRenderPlan.kt` | – | – | 277,298,311,322,323,404 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeRuntimeResources.kt` | – | – | 77,97,215 | 42,43,238,241 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeTextIndex.kt` | – | – | 122,122,132,134,294,295,465,469,469,483,513,616,643 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeTileGrid.kt` | – | – | 33,67,157,166 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeTransfer.kt` | – | – | 15,36 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeViewport.kt` | – | – | 57,58,58,59 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt` | – | – | 140,298 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPreview.kt` | – | – | 51,61,102,139,148,207,223 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt` | – | – | 167,304 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentReadingCache.kt` | – | – | 17,24 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentReadingPageHistory.kt` | – | – | 13,22 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentReadingPolicy.kt` | – | – | 24,34,42,57 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentReadingTextRange.kt` | – | – | 19,23,26 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentSectionMap.java` | – | – | 19,21,22,24,25,25,25,30,40,43,52,53,59,62,65 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentSectionReader.java` | – | – | 16,16,40,40,54,54,56,56,56 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentSettingsScreen.kt` | – | – | 126 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentSheetNavigation.kt` | – | – | 12,14,15,39,40,40,48,49,49,53,65,68,69,71,91,91,96,97,99,109,109,109,110,110,110,111,114,115,116,134,135,135,136 | 136,139 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextCanvas.kt` | 464 | – | 318,702 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextDraft.kt` | – | – | 75,76,84,85,88,90 | 32,64 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextRules.java` | – | – | 10,11,20,25,46,48 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerChrome.kt` | – | – | 7 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerDrawers.kt` | 95,95 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt` | – | – | 92,347 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt` | 591,865,888,904,924 | – | 802,804,898,1347,2010 | 205,214,215,231,232,233,236,237,2069,2070,2071,2073,2074,2084,2084,2310,2310,2313 | – | 452O | – |
| `apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt` | – | – | 214 | – | – | 135O | – |

**feature/extensions · 30 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/MCPPackageDetailsDialog.kt` | – | – | 482,499,511,526,638,654 | 834 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/PackageDetailsDialog.kt` | – | – | 706,709 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/ScriptExecutionDialog.kt` | – | – | 174,261 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/lists/PackageLists.kt` | – | – | 83,86 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt` | – | – | 63,89 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/GitHubForgePublishService.kt` | – | – | 407,408 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketBrowseEntryMappers.kt` | – | – | 42,43 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt` | – | – | – | 242 | – | 172O | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt` | – | – | 68 | 159 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInteractionController.kt` | – | – | 87,88,94,97,103,113,118,143,145,184,186,224,226,248,248,263,277,279,300,303,316,340,356,357,395,395 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketReviewStatus.kt` | – | – | 90,94 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/UnifiedMarketDetailScreen.kt` | – | – | – | – | 1286U,1288D,1297U,1299D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/artifact/viewmodel/ArtifactMarketViewModel.kt` | – | 205,270,428 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/ArtifactPublishScreen.kt` | – | 253 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/RepoMarketPublishViewModel.kt` | – | 84,349 | 383,384,388,388,390,406,407,408 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketAuthorViewModel.kt` | – | 48,70 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt` | – | 215,243,264,302,338,358 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketManageViewModel.kt` | – | 100,141,155,218 | – | – | – | 239E | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/mcp/components/MCPEnvironmentVariablesDialog.kt` | – | – | 79,129 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/MCPConfigScreen.kt` | 503,505,514,521,540,564,570 | 1770 | 346,393,394,425,433,436,1302,1414,1474,1943,1981,1981,1996,1996 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageCategoryUiPolicy.kt` | – | – | 376,384,403,414,481,482,672,673,678 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt` | – | – | 19,30,33,79,281 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesSheet.kt` | – | – | 171,270,362,599,602,735,741,742,750,804 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt` | 1286,1368,1369 | – | 334,348,524,619,884,886,1145,1287,1289,1327,1531,1536,1539 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PluginEngineFilter.kt` | – | – | 15,15,16,17,68 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PluginTabContent.kt` | – | – | 81 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/RepoMarketPublishScreen.kt` | – | 147 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/SkillConfigScreen.kt` | – | – | 314 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketDetailEntryScreen.kt` | – | – | 136,137,138,139 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt` | – | – | 191,282,284,606 | – | – | 875O | – |

**feature/files · 29 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileItemVisualTokens.kt` | – | – | 82,82,96,96,96,108,109,109,110,144,144,144,144,186 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileListItem.kt` | – | – | 158 | – | – | 90O,101O,175O,225O | – |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileListPane.kt` | – | – | 6 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt` | – | – | 224,229 | – | 229V | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt` | – | – | – | – | – | 1272O | – |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt` | – | – | 159,1007 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt` | – | – | 265,266 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerStorageManagement.kt` | – | – | 91,92,334,340 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/components/RuntimeSandboxStorageSheet.kt` | – | – | 453 | – | – | 666O | – |
| `apps/android/src/main/java/com/kiyori/feature/files/components/SearchDialogs.kt` | – | – | 99,110,110,248 | – | 248V | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt` | – | – | 131 | – | 591D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerImageViewer.kt` | – | – | 73,82 | – | 197V | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt` | – | – | 264,265,1562,1638 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/FileOpenWithDialog.kt` | – | – | 40,105 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerBatchRenamePolicy.kt` | – | – | 10 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerBrowserPolicy.kt` | – | – | 10,10,13,14,17,18,22,22,28,28 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerCategoryIndex.kt` | – | – | 27,27,61,62 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerContentState.kt` | – | – | 22,52 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerDirectoryProjection.kt` | – | – | 69 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerFilter.kt` | – | – | – | – | – | 53O | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerSearchForm.kt` | – | – | – | – | – | 22O | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerShortcutScope.kt` | – | – | 17,19,30 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerSmartSelection.kt` | – | – | 179,179,180,180,282,282 | – | – | 122O | – |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerTransferState.kt` | – | – | 85,85 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/utils/FileUtils.kt` | – | – | 77 | 106 | 83L,86D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt` | – | – | 60,89,149,153,237 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerCategoryCatalog.kt` | – | – | 26,44,50,59,153,155,175 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerHistoryStore.kt` | – | – | 125 | 58 | – | 65O,99O | – |
| `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt` | – | – | 114,162,675,678,689,875,884,886,892,895,896,914,920,922,935,1161,1165,1187,1208,1235,1274,1287,1288,1294,1295,1296,1304,1304,1308,1314,1324,1405,1449,1451,1451,1459,1460,1467,1475,1499,1500,1502,1519,1519,1527,1528,1536,1589,1620,1625,1665,1691,1759,1785,1853,1853,1875,1882,2365,2375,2383 | – | – | 1003O,1016O,2003O | – |

**feature/floating · 10 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/ball/BallParticles.kt` | – | – | 185 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/ball/SiriBall.kt` | – | – | – | – | – | 297O,305E | – |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/BottomControlBar.kt` | – | – | 568,568,569,569,605,605,647,658,659,662,662 | – | – | 558O | – |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt` | 586 | – | 197,207,1199 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt` | – | – | – | – | – | 139O,183O,325O,331T,340E,342O,461E,484E,540O,593E,596E,621O,669E,671O,761O,768E | – |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt` | – | – | 45,88,88,98,98 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/screenocr/screen/FloatingScreenOcrScreen.kt` | 710 | – | 602,602 | – | – | 816O | – |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt` | – | – | 265,268,300 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt` | – | – | 502 | – | – | 302O | – |
| `apps/android/src/main/java/com/kiyori/feature/floating/voice/VoiceEchoTextGuard.kt` | – | – | 100,101,103,104,105,106,107,114 | – | – | 26O,37O,51O | – |

**feature/github · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/github/GitHubOAuthCoordinator.kt` | – | 34,55,57,76 | – | – | – | 60E,63E | – |

**feature/knowledge · 14 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/DiaryViewDialog.kt` | – | – | 56,192 | – | 57V | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/DocumentViewDialog.kt` | – | – | 92 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt` | – | – | 83 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/MemoryDialogs.kt` | – | – | 127,172 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/MemoryLibrarySettingsSheet.kt` | 157 | – | 108 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/MemoryReviewSheet.kt` | – | – | 114 | – | 115V | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/GraphVisualizer.kt` | 120,121,533,534,543,544,609,610,643,667,670,681,757 | – | 115,120,121,137,139,145,290,367,369,370,374,377,381,382,383,384,386,403,415,475,481,481,496,500,501,508,509,533,533,534,534,543,543,544,544,555,556,609,609,610,610,618,619,620,620,621,621,625,626,629,630,632,633,642,643,650,651,652,653,666,667,667,669,670,670,678,681,681,689,690,694,699,700,729,745,746,750,757,757,765,765,776,778,779,782,783,804,805,866,899,935,950,951,992,993,998,1008,1095 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryDetailPane.kt` | – | – | 140 | – | 141V | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryDiaryList.kt` | – | – | 84,112,113,120 | – | 86U | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryFolderBrowser.kt` | – | – | 260,266,303,323,347 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryLibraryContent.kt` | – | – | 414,417,642 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt` | 439,470,471,472,473,477,479,491 | – | 143,226,325,372,452,453,462,473,568,569 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryFolderBrowsePolicy.kt` | – | – | 61,61 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt` | – | – | 258,295,296,301,352,358,1044,1045,1051,1061,1320,1333,1385,1399,1415,1453,1456 | – | – | – | – |

**feature/permissions · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/permissions/ToolPermissionSystem.kt` | – | – | 123,133,145,153,163,181,193,201,204,215,223,227,234 | – | – | – | – |

**feature/player · 5 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt` | – | – | 63,66 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingTouchView.kt` | – | – | 19 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerLogExportHelper.kt` | – | – | – | – | 24U | – | – |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerPanels.kt` | – | – | 583,584 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerScreen.kt` | – | – | – | – | 537D | – | – |

**feature/scanner · 3 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/scanner/CodeScannerCamera.kt` | – | – | 56,63,63,65,69,74,75,82,83 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/scanner/CodeScannerDecoder.kt` | – | – | 26,26,36,36 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/scanner/KiyoriCodeScannerPage.kt` | – | – | 81,81,101,303 | – | – | – | – |

**feature/settings · 37 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/ColorPickerDialog.kt` | – | – | 87,88,89,189,190,191 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/MarkdownSyntaxHighlighting.kt` | – | – | 94,130,134,159,163,166,207,222,236,237,237,247,263,263,263,264,283,297,305,305,306,315,320,328,332,336,337,341,342,342,352,354,360,366,368,378,379,380,381,390,394,409,435,441,467,485,486,486,491,499,500,515,519,533,535,546,553,570,570,577,583 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/ModelNameTagEditor.kt` | – | – | 117,121,122,152,155,161,162,572,592,599 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/components/RoomDbBackupComponents.kt` | – | – | – | – | 57D,58D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/ModelConfigAutoSaveSupport.kt` | – | – | 46,80,87,94,117,125,135,136 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriInterfaceCustomizationSection.kt` | – | – | 384,385,386,483,618,618,619,619,625,625,626,626 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt` | – | – | 496 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt` | – | – | – | – | – | 1175O,1192O | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ArtifactStorageSettingsScreen.kt` | – | 106,106,183 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsHelpers.kt` | – | – | – | – | 44R,75R | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsTabs.kt` | – | – | 111 | – | 363D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistoryGovernance.kt` | – | – | 89,97 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt` | 502,563,645,781,1677,1735 | – | 134,1064,1069,1076,1549,1735 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ContextSummarySettingsScreen.kt` | – | – | 146,546,547,548,549,550,551 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt` | – | – | 463,464,499 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/FunctionalConfigScreen.kt` | – | – | 179,180,231,233 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/MnnModelDownloadScreen.kt` | – | – | 275,276 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelConfigScreen.kt` | – | – | 522,1298,1312 | 161,176 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt` | 1822 | 1528,1577 | 456,472,479,2424,2469 | – | 601D,1529D,1610D,1842D | 2943O | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsTagComponents.kt` | – | – | 406,424 | 343,346,355,367 | – | 358O | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/PersonaCardGenerationScreen.kt` | – | – | 81,418,419,489,503,503,508,508,509,509,538 | – | 632D | 145O | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt` | – | – | 140 | – | 561D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/SpeechToTextSettingsScreen.kt` | – | – | 268 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TagMarketBilingualData.kt` | – | – | 60,362,373,377,393,404,408 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TagMarketScreen.kt` | – | – | 69,231 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsBackgroundTab.kt` | 298 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt` | 279,457 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsComponents.kt` | – | – | 600 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt` | – | – | 169,171,178,181,209,210,214,224,225,227,302,303,306,320,359,377,378,383,384,450,504,526,542,860,865,866,867,981,991,992,1001,1002,1344,1344 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ToolPermissionSettingsScreen.kt` | – | – | 190,194,194,246,255,292 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TtsEditorPanels.kt` | – | – | 66 | 238,258 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TtsSettingsScreen.kt` | – | – | 199,212 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt` | – | – | 804,805,815,848,849 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ModelApiSettingsSection.kt` | – | 575,612,652 | 1509,1520,2002,2137,2251 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ModelConfigInputPolicy.kt` | – | – | – | 39 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ModelParametersSection.kt` | – | – | 479,492,530,533 | 217 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsFontAvatarSections.kt` | – | – | 77 | – | – | – | – |

**feature/startup · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/startup/screens/PluginLoadingScreen.kt` | – | – | 633,634,647,648,659,677,683,936,1057 | – | – | – | – |

**feature/token · 3 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/token/components/UrlConfigDialog.kt` | – | – | 125,135,142 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/token/preferences/UrlConfigManager.kt` | – | – | 41,51,66,74 | 42 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt` | 24,25 | – | 233,236,247,250,285 | – | – | – | – |

**feature/toolbox · 95 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicCoverPalette.kt` | – | – | 39,82,83,84,85,89,90,95,97,98,99,137,160 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDownloads.kt` | – | – | 105 | 61 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDrawers.kt` | – | – | 355,356,456,505,507 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt` | – | – | 70,70,122,132 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalMatchControl.kt` | – | – | 29,74,93,94 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLyricsView.kt` | – | – | 52 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt` | – | – | 573 | – | – | 545T | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt` | 203 | – | 164,201,212,212,427,698,843,984 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicSearchUi.kt` | – | – | 101,141 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicSettingsPage.kt` | – | – | 136,198 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicSourceSettings.kt` | – | – | – | 121,143 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/apppermissions/AppPermissionsScreen.kt` | 688,934,935 | – | 617,619,649,934,935,1094,1095,1265 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/FFmpegCommandBuilder.kt` | – | – | 21,21 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt` | – | – | 27,614,637,821 | 149,160,164,184,187,198,201,214,217,257,305,305,396,858 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt` | – | – | 548,549,550 | – | 377R,408R | 45O,74E,153E,213E,223E,233E | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaOverlayRenderer.kt` | – | – | 26,61 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaPreviewEngine.kt` | – | – | 17,17,45,46,60,72,72,100,102,124,138,140,187,187 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaProjectCompiler.kt` | – | – | 33,83,98,107,109,119,132,148,151,157,169,193,194,194,198,199,199,207,208,243,244,244,251,280,280,284,285,285,286,294,338,338,347,347,348,349,349,363,368,409,448,450,450,457,494,498,499,500,501,502,564,565,565,571,577,629,662,666,687,689,742,742,745,755,820,825,830,834,834,835,837,837,838,860,868,870,870,872,872,888,900,904,904,916,921,921,927,927,947 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaRenderPlan.kt` | – | – | 50,50,78,78,177,177,182,202,202,203,203,217,218,221,222,253,254,254,255,256,256,256,307,308,308,309,310,310,310,334,335,370,371,409,410,412,415,425,426,426,428,429,440,446,447 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt` | 105,106 | – | 176,177,180,181,191,191,191,192,220,253,257,332,332,332,343,346,346,346,346,346,346,358,398,546,564 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioModels.kt` | – | – | 732,764,789,1009,1010,1015,1016,1017,1040,1041,1042,1043,1057,1059,1060 | – | – | 707O,716O,717O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioPersistence.kt` | – | – | 85,85,112,120,169,207,232,234 | 206,209 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt` | 339,366,390 | – | 638,767,782,828,839,913,1027,1051,1353,1515,1516,1522,1968,1969 | – | – | 248O,261O,262O,583O,1728O,1758O,1801O,1837O,2282O,2551O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioHubView.kt` | – | – | – | – | 543D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioInspectorPanels.kt` | 575,575 | – | 1270,1280 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt` | 1491 | – | 281,728,1269 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt` | – | – | 504,505 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/htmlpackager/HtmlPackagerScreen.kt` | – | – | 172 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorCanvasStage.kt` | – | – | 568,568,569,569,570,570,571,571,642,642,643,643,644,644,645,645 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorExportSheet.kt` | 294 | – | – | – | – | 399O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorToolPanels.kt` | 470,470,577,577,1638 | – | 710,720,744,745,746,826,1332,1489 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt` | – | – | 58 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt` | 1824,1824 | – | 157,676 | – | 1461D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt` | 2074,2661 | – | 333,334,335,336,337,344,1462,1479,1680,1720,1730,1745,1768,1785,1789,1815,1824,1828,1839,1871,1993,2297,2522,2539,2549,2709,2747 | – | 2259D,2503D | 351O,2386O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatExportHelper.kt` | – | – | 41,41,44,44,44,44,66,69,73,73,77,81 | – | 157D,167D,237D,247D,311D,370D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatManager.kt` | – | – | – | – | 21D | 65O,67O,83O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatViewModel.kt` | – | – | 83 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleRecords.kt` | 165 | – | 308,309,310,310,315,315,315,320,330,332 | 118,210 | 170D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleScreen.kt` | – | – | 190,207,407,1493 | – | 1704D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogModels.kt` | – | – | – | – | – | 13O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/MonitorAppGameTab.kt` | 260,760 | – | 155,156,157,158,159,528 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/MonitorOverviewTab.kt` | – | – | 74,75,76,77,78,84,111,124,153,221,605 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceCharts.kt` | 384 | – | 250,268,443,560 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorActivity.kt` | – | – | 21,22 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorScreen.kt` | – | – | 122 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt` | – | – | 100,349,477,522,523,524,525,526,527,528,623,625,754,756 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorThemeTokens.kt` | – | – | 43 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/processlimit/ProcessLimitRemoverScreen.kt` | – | – | – | – | – | 40O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/processlimit/ProcessLimitViewModel.kt` | – | – | 39,41 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt` | – | – | – | 183,218 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt` | – | – | 444,444,460,514,537,588,604,733,767,793,951,966,982,983,995,1099,1101,1102,1103,1114,1119,1120,1132,1155,1162,1426,1427,1445,1506,1684,1735,1759,1905,1912,1988,1989,1990,1991,1993,1995,2012,2013,2014,2015,2017,2019,2337,2341,2401,2462,2783,2784,2785,2787,2925,2960,2976,2977,3023,3024,3026,3027,3042,3165,3183,3394,3396,3397,3607,3632,3833,3964,3979,3999,4015,4020,4021,4023,4024,4026,4026,4027,4027,4029,4029,4036,4037,4040,4041,4741,4741,4741,4741,4741,4904,4917 | 1501,1507,1548,1802,3005,3036,3144,3910,4989,4998,5001,5015 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankNormalizer.kt` | – | – | 21,76,89,95,104,208,214,215,219,220,221,234,235,237,238,270,274,275,276,292,295,295,323,326,330,334,335,340,340,340,341,346,346,347,347,352,359,362,384,387,398,398,398,399,431,432,443,444 | 150,151,152,169,172,173 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankOrdering.kt` | 374 | – | 127,128,179,206,211,222,229,230,232,296,296,302,302,335,339,347 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankParsers.kt` | – | – | 268,345,367,372,373,443,470,533,662,663,672,681,688,689,718,746,750,776,779,796,934,941,959,965,973,976,977,978,979,996,998,1006,1020,1025,1030,1034,1039,1042,1043,1044,1045,1195 | 830,835,863,1058,1110,1120,1170,1173,1177,1181,1185 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt` | – | – | 10 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt` | 516,518,521,530 | – | 291,314,329,343,345,349,398,433,437,489,500,500,501,501,502,502,503,503,508,508,532,548,548,551,551,884,909 | 578,624,708,716,721,849,851,876,880,882 | – | 185O,189E,261O,262O,348O,352O,358O,780O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorKeyVault.kt` | – | – | 30 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt` | – | – | 176,179,200,201,379,486,759,1067,1080,1101,1602,1627,1640,1644,1688,1692,1705,1713,1725,1729,2091,2106,2119,2130,2147 | – | – | 1608O,1771C | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankAiTab.kt` | – | – | 62,64 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt` | – | – | 948,1049,1527,2282,2302,2308,2319,2324,2409,2411,2412 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt` | – | – | 1105,1146,1222,1225,1440,1490 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt` | – | – | 639 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt` | – | – | 178,191,199,336,375,474,478,496,511,1218 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankScreen.kt` | 179 | – | 408,410 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt` | – | – | 391,400,405,619,623,997 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/shellexecutor/ShellCommandManager.kt` | – | – | – | – | – | 150O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/shellexecutor/ShellExecutorScreen.kt` | – | – | 728,729 | – | 526D | 78O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/sqlviewer/SqlTableView.kt` | – | – | 65 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/StreamMarkdownDemo.kt` | – | – | 193 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/texttospeech/TtsWorkbenchScreen.kt` | – | – | 273 | – | 867D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/tooltester/ToolTesterScreen.kt` | – | – | 159,191 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/tooltester/ToolTesterViewModel.kt` | – | – | 48,74 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/components/ActivityMonitorPanel.kt` | – | – | – | – | 423D | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt` | 115 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt` | – | – | 141,141,369,405,408,425 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxColorPicker.kt` | – | – | 69 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxGroupManager.kt` | – | – | 124,296 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxLibrary.kt` | – | – | 149,150,151,152,264 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxMoveToolsDrawer.kt` | – | – | 113,151 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxOrder.kt` | – | – | 40 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt` | – | – | 156,885,931 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/MetNorwayProvider.kt` | – | – | 60,136,216 | 98 | – | 96O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt` | – | – | 83,85,132,175,211,244 | 242,417,470 | – | 106O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/QWeatherProvider.kt` | – | 169 | 171,172,173,225,434,588,713,724,764,771,773,778 | 466 | – | 207O,353O,360E,367E,378E,384E,400E | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherCachePolicy.kt` | – | – | 120,123 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherCacheStore.kt` | – | – | 112,122,126,143,145,325,336,380,490,494 | 107,138,323 | – | 41O,61O,321O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherConfigStore.kt` | – | – | 81,83,85,127,162,217 | 126,160 | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherLocationResolver.kt` | – | – | 171,183,247,355 | 337,344,354 | – | 82O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt` | – | 406 | 117,188,298,743,744,762,762 | – | – | 99O,109O,117O,192O,206O,256O,312C,554C,640O,806C | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/domain/WeatherPrecipitation.kt` | – | – | 48,51 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/domain/WeatherUnits.kt` | – | – | 82,90,206,206,243,243 | – | 220D,221D | 213O | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherAppScreen.kt` | – | – | 135,136 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCharts.kt` | – | – | 278,279,305 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherDetailCards.kt` | – | – | 285,287,339 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherSettingsScreen.kt` | – | – | 391,397,403 | – | – | – | – |

**feature/widgets · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetDslRenderer.kt` | – | – | 126,207,208,209,239,240,259,306,311,329,334,339,341,345,346,346,346,350,351,367,368,372,373,383,386,397 | – | – | – | – |

**feature/workflows · 5 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/feature/workflows/components/GridWorkflowCanvas.kt` | – | – | 142,173,178,213,382,383,434,435,438,680,699,711,721 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt` | – | – | 43,49,59,71,72,73,74,75,78,82,83,126,181,428,429,430,440,453,457 | – | 61V | – | – |
| `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt` | – | – | 703,818,819,891,1051,1089,1107,1211,1230,1276,1302,1328,1705,1734,1746,1963,2052,2053,2054,2055,2056,2057,2068,2251,2262 | 933,2083,2160,2248,2267 | 617V,618V | – | – |
| `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt` | – | – | – | – | 959D | 965O | – |
| `apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt` | – | – | 1218 | – | 136D,160D,184D,254D,278D,302D,327D,352D | 230O,1290O,1324O,1355O,1415O,1451O,1494O | – |

**libraries/agent-runtime-contract · 5 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravityAccount.kt` | – | – | 48,49 | – | – | – | – |
| `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravityQuota.kt` | – | – | – | 18,20,22,22,25,26,28,44,46,53,55 | – | – | – |
| `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravitySessionParcels.kt` | – | – | – | 382,385,388,393,401,404,418,421,441 | – | – | – |
| `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt` | – | – | 16,170,217 | 39,44,47,61,62,90,103,118,125 | – | – | – |
| `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt` | – | – | 255,354,417 | 59,67,70,81,84,98,101,120,153,158,169,179 | – | – | 261,424,481 |

**libraries/dragonbones · 3 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/dragonbones/build.gradle.kts` | – | – | 11,48 | – | – | – | – |
| `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesController.kt` | – | – | 20,179,181 | – | – | 207O,217O | – |
| `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt` | 355 | – | 45,185 | – | – | – | – |

**libraries/fbx · 3 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/fbx/build.gradle.kts` | – | – | 10,43 | – | – | – | – |
| `libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt` | – | – | 394,493,581,582,585,586,589,590,593,594,605,606,607,624,628,629,632,645,655,656,657,658,659,660,661,662,696,720 | 125,126,439 | – | – | – |
| `libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxInspector.kt` | – | – | – | 28 | – | – | – |

**libraries/llama · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/llama/build.gradle.kts` | – | – | 10,44 | – | – | – | – |

**libraries/mmd · 3 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/mmd/build.gradle.kts` | – | – | 10,43 | – | – | – | – |
| `libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdGlSurfaceView.kt` | 117,118 | – | – | – | – | – | – |
| `libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdInspector.kt` | – | – | 50,61,62,63,64,65,66,67,79,80,81,82,83,84 | – | – | – | – |

**libraries/mnn · 4 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/mnn/build.gradle.kts` | – | – | 12,79 | – | – | – | – |
| `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmContextInfo.kt` | – | – | – | 28,29 | – | – | – |
| `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNModule.kt` | – | – | 192 | – | – | – | – |
| `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNNetInstance.kt` | 134,146,169 | – | 193 | – | – | – | – |

**libraries/nightmare · 221 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/nightmare/build.gradle.kts` | – | – | 28,36,46,56,59,60,61,64,84,85,94,137 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/build.gradle.kts` | – | – | 79,83,147 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ActiveModels.kt` | – | – | 7,7,14,15,30,30,33,33,36,36,40,41 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/Catalog.kt` | – | – | 14,28,30,38,38,38,39,39,39,39,55,62,64,92,112,125,128,129,139,139,144,145,162,167,181,190,191,191,192,199,202,202,211,212,215,216,218,240,241,242,245,245,263,266,288,290,291,291,308,320,321,323,326,329,330,354 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/Foxlet.kt` | – | – | 32,41,89,89 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/FoxletConfig.kt` | – | – | 19,80 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/IdleSweeper.kt` | – | – | 31,31,44,50,50,52,95,96 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ModelDownloader.kt` | – | – | 18,98,98,107,209,222,223,263,263,265,266,267,365,365,366,401 | – | – | 425E | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ModelFiles.kt` | – | – | 29,65 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ModelManager.kt` | 63 | – | 24,29,49,51,74,89,143,144 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ModelManifest.kt` | – | – | 7,10,46,46,46,46,49,49,49 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ModelStore.kt` | – | – | 10,22,29,44,52,53,53,53,58,73,99,99,157,171,320 | – | – | 251O | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/NativeBridge.kt` | – | – | 40,43,60,63,63,63 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/NativeEngine.kt` | – | – | 69,86,86,110,110,111,112,112,144,154,165,188,218 | – | – | – | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/RemoteIndex.kt` | – | – | 22,36,37,38,43,43,60,62,119,121,122,200,222,264,267,285 | 163 | – | 278O | – |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ThreadPlanner.kt` | – | – | 26,38,42,57 | – | – | – | – |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt` | 223,223 | – | 37,37,39,39,39,39,39,40,40,41,43,43,43,43,139 | 83,172,175,192 | 84R | 70O | – |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogSummary.kt` | – | – | 27,29,29,31,39,39,41,41,41,41,44,44,48 | 32 | – | – | – |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationResourceSampler.kt` | – | – | – | 21 | – | – | – |
| `libraries/nightmare/upstream/app/build.gradle.kts` | – | – | 245,263 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/AddObjects.kt` | – | – | 31,37,64,89,92,126,128,137,137,137,137,137,137,137,137,137,140,141,142,143,144,154,156,160,163,165,180,182,189,189,193,198,204,204,234,240,240,245,246,247,252,259,261,262,262,267,277,284,316,316,332,333,342,357,358,359,390,402,402,416,424,429,429,431,432,436,444,444,444,444,445,445,445,445,446,446,446,446,447,447,447,447,459,463,490,491,491,497,497,532,535,538,560,561,575,576,592,592,633,633,636,639,642,642,642,643,649,655,658,659,661,662,663,665,669,670,672,673,674,676,678,688,697,697,697,697,702,709,709,714,719,723,751,759,762,763 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/Agent.kt` | – | – | 46 | 56,56,59,72,78,81,83,85,90,97 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/AgentConfig.kt` | – | – | 16,17,75,75,87,100,116,128 | 98,103,111,113,119,138,139,143,143 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/AgentSession.kt` | – | – | 124,192,195,200,200,201,266,285 | – | – | 158O,173O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/AgentTools.kt` | – | – | 40,232,236,243,255,274,275,276,290,324,334,336,392,406,419,462,481,526 | 51,52,53,54,69,70,71,72,74,75,78,79,87,100,101,156,161,164,166,168,181,183,194,196,197,197,210,215,221,222,264,264,266,300,304,309,311,311,322,323,356,357,359,360,361,364,384,387,391,391,391,392,399,402,412,413,414,415,416,422,426,426,430,431,432,433,506,508,510,510,514,515 | – | 302E | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/CanvasHost.kt` | – | – | 16,17,30,38,47,48,86,102 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/LlmClient.kt` | – | – | 46,153,165,171,180,185 | 68,73,85,109,110,111,112,112,211 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/AnimaGguf.kt` | – | – | 24,28 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/api/A1111.kt` | 175 | – | 11,12,36,37,37,79,135,141,142,146,147,150,155,158,159,171,171,171 | 43,47,51,52,67,68,72,86,87,87,87,96,97,119,121,128,130,131 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/api/ApiCore.kt` | 122,156 | – | 42,49,113,145,166,182,251,252,264,266,266,275,280,285,304,308,310,324,339,340,340 | 58,62,69,72,77,80,85,89,90,111,115,118,119,120,123,126,130,134,137,194,195,204,206,210,212,215,225,237,312,319,327 | – | 161E | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/api/FlowRequest.kt` | – | – | 19,20,23,51,60,69,74,94,94,94,96,96,120,126,127,131,136,148,148,152,153,163,163 | 56 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/api/MiniHttp.kt` | – | – | 27,27,28,28,81,213,216,219,233,252,276,276,278,279,279 | 258 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/api/NightmareApi.kt` | – | – | 11,18,24,25,52,52,52,58,58,75,75,78,79,79,82,113 | 88,102 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Backend.kt` | – | – | 61,72,130,141,273,273,363,517,531,531,544,821,821,845,878,977,980,990,990,990,1004,1004,1009,1009,1193,1256,1257,1280,1333,1334,1335 | 487,494,700,756,886,913,915,923,936,1032,1044,1062,1064,1075,1100,1125,1125,1126,1153,1162,1205,1213,1240 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BackendIdle.kt` | – | – | 9,14,14,22,50,59,59,62,90,94,99,113,146 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BackendKeepAliveService.kt` | – | – | 39,84,93,105,116 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BackendProcess.kt` | – | – | 65,65,66,68,81,88,126,126,136,163,176,193,219,224,225,229,286,305,326,335,353,384,384,391,397,458,482,573,591,607,618,660,660,729,746,757,762,767,787,830,830,840,879,888,897,906,989,1157,1248,1258,1285,1285,1285,1286,1319,1322,1376,1399,1406,1412 | – | – | 238E,239E,1345O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Batch.kt` | – | – | 32,60,87,115,115,164,165,166,224,230 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BatchParams.kt` | – | – | 133,143,143,145,149,167,176 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BatteryHeat.kt` | – | – | 15,16,16,33,33,49,59,60,60,61 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BlankDiagnosis.kt` | 309 | – | 8,8,17,18,50,81,110,124,124,124,130,134,146,154,169,169,169,169,174,176,187,188,197,197,214,215,219,228,232,246,262,278,278,285 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/BatchSheet.kt` | – | – | 75 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/CanvasGestures.kt` | – | – | 17 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/CanvasModel.kt` | – | – | 31,52,82,86,100,103,115,131,153,201,214,220,221,223,232,244,253,253,265,267,289,297,298,309,340,349,364,378,396,411,506,520,520,555,610,622,623,628,629,629,631,648,674,696,696,696,725,730,772,788,825,831,836,836,847,859,919,939,939,945,950,980,982,983,993,1026,1053,1055,1065,1079,1080,1083,1084,1085,1131,1252,1261,1268 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/CanvasScreen.kt` | – | – | 145,228,255,263,408,438,465,466,467,501,502,502,599,600,607,611,612,621,622,628,629,746,774,818,833,848,849,849,876,899,902,956,957,971,986,1299,1332,1345,1445,1506,1607,1660,1893,1935,1965,1967,1996,1998,2000,2006,2007,2045,2085,2086,2133,2309,2322,2347,2352,2363,2471,2501,2599 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/CanvasState.kt` | 328,584 | – | 58,95,129,132,135,137,164,173,207,260,282,283,284,309,346,367,385,407,411,417,442,442,450,476,524,583,586,683,683,701,705,705,710,717,717,718,727,727,727,750,782,793,800,833,834,867,868,885,888,889,903,903,936,939,941,971,978,979,1036,1036,1036,1049,1051,1051,1062,1063,1066,1083,1084,1086,1089,1097,1105,1120,1120,1150,1175,1186,1192,1209,1247 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/ControlNetPanel.kt` | – | – | 53,91,101,120,121,126,178,179,204,223 | – | – | 312E | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/CropEditor.kt` | – | – | 50,66,80,138,180,213,244,302,306,307,420,485,510,558,559,560,561,587,622,623,624,625,635,645,646,647,648,675,685,699,700,703,704,716,719,720 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/DetectSheet.kt` | – | – | 61,61,62,62,95,181,214,214,215,215,219,219,223,223 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/DrawWindow.kt` | – | – | 79,80,98,98,123,123,125,125,128,128,134,134,144,194,197,245,289,290,386,478,479,480 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/DrivingVideo.kt` | – | – | 83,84,115,115,115,115,115,137,137,137,137,210,239,318,318,352,352,352,352 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/EditHistory.kt` | – | – | 33,64,64 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/FaceEditSheet.kt` | – | – | 89,119,131,211,211,213,227,227,241,242 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/GraphCanvas.kt` | – | – | 113,174,198,200,211,215,239,278,311,312,383,447,498,500,501,766,771,817 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/IpAdapterPanel.kt` | 100 | – | 47,48,50,89,90,92,114,127 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/LoraPicker.kt` | – | – | 100,104,147,164,166,201,220,227,342,351,377,417,480,641 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/MaskEditor.kt` | – | – | 110,132,135,142,163,257,258,294,454,543,543,547,547,571,571 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/MaskWindow.kt` | 705,711,941,957 | – | 179,260,267,324,339,374,423,435,450,462,463,482,494,499,722,830,994,998,1159 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/MossLayoutPanel.kt` | – | – | 94,157,161,182,187,190,193,215,268,269,292 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/NodeInspector.kt` | 203,3871,3872 | – | 203,203,203,209,243,252,262,401,403,404,420,442,447,454,456,461,519,540,540,540,555,623,626,626,638,638,639,641,670,675,699,702,711,711,712,713,713,726,726,763,767,767,770,770,771,857,901,904,921,968,980,980,1001,1093,1180,1181,1201,1206,1208,1257,1315,1324,1324,1334,1346,1363,1392,1401,1412,1412,1413,1415,1472,1480,1482,1484,1550,1561,1657,1721,1744,1756,1757,1762,1765,1787,1791,1803,1811,1868,1868,1880,1883,1887,1891,1892,1907,1908,1911,1933,1948,1949,1984,2002,2030,2031,2051,2078,2096,2129,2223,2253,2262,2283,2296,2316,2388,2410,2413,2417,2437,2438,2463,2464,2465,2566,2596,2667,2670,2679,2680,2691,2741,2828,2866,2958,3046,3073,3074,3105,3108,3117,3130,3167,3196,3204,3410,3575,3609,3738,3741,3765,3859,3877,3890,3919,3966,3971,4042,4043,4053,4115,4129,4134,4206,4257,4284,4386,4431,4679,4679,4928,4951,4957,4981,5022,5023,5025,5039,5209,5385,5432,5486,5536,5546,5711,5724,5730,5732,5734,5750,5753,5763,5766,5798,5857,6070,6103 | – | – | 3235O,3259O,3281O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/NodePalette.kt` | – | – | 110,120,126,167,259 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/NodeResultPreview.kt` | – | – | 36,160 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/ObjectUi.kt` | – | – | 83,94,168,351,351,374,374 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/PictureActions.kt` | – | – | 98,286 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/ReferencesRow.kt` | – | – | 42,117,117,131,131,133 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/ResultsStore.kt` | – | – | 23,26,125,132,140,143,173,175,184,191,206,208,239,249,362,398,398,404,422,448,449,452,453,453,455,456,457,458,463,469,470,472 | 162,269,283,334,427 | – | 241E,244E,262O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/RunFrame.kt` | – | – | 60,207,208,209 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/RunLog.kt` | – | – | 110,120,139,143,163,219,413,434 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/SwapWiring.kt` | 83,87,91 | – | 19,37,39,43,46,47,51,60,63,64,80,81,82,96,96,96,104,127,134,134,136,138,144,144,148,148,148,155,156,157,188,191,194,202,209,210,218,224 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/WorkflowIo.kt` | 231 | – | 46,80,94,98,107,147,203,207,207,209,212,280,283,291,304,306,313,318,338,355,361,383,391,412,413,446,491,510,578,580,598,599,605,606,616,617,626,631,649,663,701,702,709,710,734,747,853,867,886,903,905,905,906,918,918,921,921,922,922,924,927,933,933,934,934,935,935,936,936,937,937,941,941,945,945,970,971,971,999,1020 | 78,82,85,88,105,116,119,131,161,183,231 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/Workflows.kt` | – | – | 14,26,111,238,239,242,274,304,320,333,376,421,425,450,656,796,838,857,889,924,1043 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ChipTemps.kt` | – | – | 42 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ClipStore.kt` | – | – | 10,13,47,54,54,63,63,69,69,74,74,91,94,99,108 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ColorTools.kt` | – | – | 16,28,37,37,43,43,43,58,58,59,60,60,60,61,61,66,66,72,73,75,75,75,80,80,80,80,81,81,83,83,83,83,89,89,93,105,105,105,105,105,105,107,108,112,112,112,112,112,112,112,112,112,113,115,115,117,118,118,118,119,119,119,120,120,120,137,158 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ControlNetCatalog.kt` | 173 | – | 48,117,120,140,162 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CrashReport.kt` | – | – | 90,95,129,166,203,313,341 | – | 235U | 299E,336O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt` | – | – | 15,16,54,80,103,103,158,163,204,220,258,261,261,263,263,272,272,288,323,325,334,338,346,395,405,414,431,437,527,534,557,558,589,674,740,741,742,772,783,786,809,835,871,893,899,924,925,952,974,983,986,988,991,1001,1009,1011,1031,1072,1094,1110,1166,1166,1168,1205,1213,1230,1268,1271,1285,1302,1314,1322,1401,1401,1402,1402,1417,1423,1423,1527,1573,1583,1588,1613,1634,1635,1636,1651,1651,1654,1656,1723,1761,1801,1830,1876 | 1902,1902,1913 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/detail/Detailer.kt` | – | – | 15,16,18,19,20,47,49,49,67,84,84,90,94,99,102,106,109,127,127,139,144,144,144,147,147,147,150,153,154,159,164,166,167,168,169,173,186,186,186,186,192,204,204,214,228,228,228,228,246,246,247,247,247,247,263,264,264,264,264,271,271,272,272,278,278,279,279 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/detail/PartDetector.kt` | – | – | 23,29,67,121,129,151,151,162,163,192,222,222,222,234,234,236,236,239,239,239,239,240 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/DeviceProbe.kt` | – | – | 54,63,117,136,167,187,188,200,208,231,235,253,262,269,289,296,323,329,382,385,398,419,425,463,466,469 | 490 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/DitEngine.kt` | – | – | 19,22,30,41,67,116,184,198,206,214,216,240,253,267,346,348 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/DitGpu.kt` | – | – | 32,55,129 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/DownloadNotice.kt` | – | – | 36,37,37 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/EmptyPictures.kt` | – | – | 5,21 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ErrorReport.kt` | – | – | 12,23,26,30,48,48,103,104,111,112,114,114,118,127,138,138,139,233,272,272,272 | – | 169U | 42O,257O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Executor.kt` | 3042 | – | 7,35,111,114,132,174,185,196,207,342,382,425,453,471,583,609,661,689,693,697,745,755,761,762,780,785,787,791,795,799,802,834,839,845,856,859,860,865,901,903,903,904,934,943,943,944,973,1008,1012,1012,1012,1014,1075,1075,1084,1108,1115,1130,1138,1196,1262,1274,1332,1354,1358,1398,1437,1439,1443,1443,1445,1458,1481,1486,1587,1642,1726,1769,1774,1775,1785,1925,1925,1925,1948,1948,1954,1971,1973,2015,2067,2068,2079,2083,2087,2089,2093,2096,2099,2108,2112,2113,2117,2131,2133,2158,2190,2191,2203,2207,2211,2213,2218,2219,2221,2224,2224,2225,2225,2225,2225,2238,2268,2269,2272,2272,2272,2273,2273,2273,2293,2293,2325,2335,2338,2339,2345,2345,2345,2345,2436,2441,2446,2470,2492,2495,2530,2540,2540,2541,2558,2560,2578,2582,2588,2594,2608,2639,2658,2659,2660,2738,2741,2816,2817,2833,2840,2847,2847,2868,2868,2987,2990,2993,2993,3004,3059,3070,3080,3081,3099,3130,3134,3144,3166,3166,3195,3195,3202,3204 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Fp8Widen.kt` | – | – | 43,52,52,52,61,61,61,119,121,143,154,154,154,197,205,217,221,221 | 72,111,112,116,120,122,123,137 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Framing.kt` | – | – | 32,32,126,167,171,175,208,219,246,258,268,268,289,290,293,294,360,384,385,385,433,433,436,440,448,451,452 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Fused.kt` | 1614 | – | 9,75,75,136,182,196,196,196,228,240,240,241,269,269,272,275,284,291,345,355,366,366,367,385,390,396,403,403,404,404,410,419,419,420,420,440,446,451,452,462,464,464,465,465,473,482,514,514,514,521,526,532,534,538,575,612,612,612,618,735,778,790,790,809,913,981,982,1073,1089,1132,1151,1195,1208,1211,1211,1242,1242,1252,1260,1260,1261,1261,1264,1267,1296,1298,1308,1310,1311,1314,1316,1316,1320,1322,1325,1346,1347,1354,1355,1363,1370,1371,1373,1406,1436,1451,1452,1453,1454,1456,1464,1472,1477,1478,1480,1518,1526,1562,1645,1825,1853,1853,1854,1854,1854,1854,1858,1878,1879,1940,1956,1957,1959,1964,1965,1966,1972,1974,1976,2004,2005,2006,2011,2012,2014,2018,2029,2030,2056,2069,2091,2095,2095,2099,2120,2134,2135,2138,2139,2140,2141,2148,2149,2152,2152,2156,2156,2157,2170,2182,2188,2189,2208,2210,2219,2223,2223,2224,2224,2236,2246,2246,2247,2247,2250,2252,2278,2290,2305,2310,2311,2312,2316,2318,2320,2322,2326,2344,2360,2375,2382,2393,2394,2397,2419,2436,2436,2437,2437,2439,2441,2441,2441,2441,2447,2488,2489,2505,2506,2507,2512,2513,2603,2649,2664,2682,2695,2718,2719,2721,2725,2734,2738,2760,2766,2778,2784,2787,2788,2788,2795 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/GgufHeader.kt` | – | – | 13,45,80,80,85,85,92,92,115,148,148,166,189,199,207 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/GgufWiden.kt` | – | – | 25,43,67,67,67,83,83,109,150,198,198,198,214,215,216,231,231,231,233,233,234,243,244,251,252,261,262,271,272,277,277 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Graph.kt` | – | – | 17,27,27,52,54,85,90,102,116,156,177,202,224,329,332,367,367,384,466,471,473,480,487,499,537,541,553,558,560,566,578,579,605,610,625,626,629,632,634,681,688,707,711,713,739,739,739,768,787,787,822,825,837,856,856,873,873,881,892,892,900,905,911,911,993,1016,1021,1023 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/GraphRetarget.kt` | – | – | 4,5,14,15 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt` | 3516,3518,4979 | – | 24,41,75,101,231,409,551,585,605,673,675,675,709,778,778,803,804,828,841,851,857,860,866,889,901,916,917,918,937,983,984,1018,1018,1020,1022,1023,1060,1060,1062,1107,1107,1122,1123,1124,1126,1132,1136,1140,1143,1149,1150,1151,1153,1153,1160,1174,1185,1190,1231,1252,1257,1260,1422,1423,1631,1635,1637,1637,1751,1814,1822,1827,1910,1928,1965,2028,2138,2388,2402,2618,2631,2666,2712,2720,2744,2745,2747,2748,2750,2756,2759,2763,2764,2799,2802,2810,2811,2812,2820,2820,2826,2827,2846,2847,2933,2989,2994,3068,3087,3088,3264,3265,3424,3481,3513,3557,3585,3586,3658,3659,3668,3675,3677,3677,3689,3690,3700,3713,3826,3852,3875,3903,3905,3923,3924,3945,3960,3992,3992,3992,3992,4000,4002,4002,4003,4003,4005,4005,4006,4006,4006,4135,4135,4153,4221,4221,4221,4246,4247,4248,4253,4257,4258,4259,4260,4283,4287,4289,4296,4297,4682,4683,4933,4954,4990,4991,5120,5122,5212,5213,5279,5281,5302,5307,5322,5322,5378,5379,5480,5507 | 1599,1636,1883,1885 | – | 630O,643E,714O,717E,728E,734E,736E,800O,802E,972O,995E,1034O,1043E,1099O,1113E,1251O,1264E,1334O,1347E,1401O,1411E,1494O,1500E,1537O,1544E,1643O,1645E,1650O,1655E,1658O,1660E,1663O,1666E,1728O,1730E,1805O,1820E,1890O,1896E,1899O,1904E,1916E,1925O,1956O,1969E,2023O,2029E,2030O,2187O,2201E,3669O,3691O,3734O,3955O,3963E,4812O,4819E | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt` | 1706,1726,1826,1846,1942,2107,2164,2302,3011,3076,3147,3212,3277,3342,3411,3482,3575,3674,3804,4033,4458,5129,5130,5135,6134,6930,7426 | – | 45,46,83,93,133,138,175,325,350,351,372,421,496,502,565,644,663,697,775,798,833,871,877,884,904,949,960,972,1092,1118,1205,1221,1283,1283,1324,1332,1407,1418,1420,1421,1443,1470,1478,1484,1586,1654,1701,1742,1743,1776,1790,1792,1793,1794,1821,1896,1964,1972,2003,2019,2188,2220,2225,2272,2289,2377,2383,2388,2396,2396,2424,2434,2466,2480,2480,2497,2497,2503,2505,2523,2528,2528,2529,2541,2572,2580,2595,2605,2616,2616,2625,2634,2645,2649,2649,2657,2666,2666,2667,2672,2672,2673,2711,2739,2740,2748,2770,2770,2777,2778,2802,2823,2830,2830,2845,2855,2872,2910,2926,2926,2927,3099,3363,3434,3498,3611,3717,3740,3778,3820,3826,3826,3834,3834,3848,3848,4124,4150,4152,4170,4177,4218,4229,4241,4251,4259,4305,4320,4359,4376,4454,4459,4463,4474,4479,4479,4484,4546,4570,4571,4598,4620,4629,4669,4681,4707,4709,4709,4892,4892,4894,4910,4913,4914,4918,4919,4920,4922,4934,4958,5017,5018,5021,5021,5054,5063,5063,5068,5091,5095,5099,5132,5139,5149,5164,5176,5185,5185,5241,5246,5246,5276,5278,5352,5353,5353,5354,5370,5372,5374,5393,5414,5415,5415,5417,5418,5418,5427,5446,5451,5451,5452,5454,5467,5468,5471,5472,5474,5474,5479,5480,5484,5503,5503,5512,5513,5526,5555,5556,5556,5559,5568,5573,5574,5575,5578,5589,5591,5591,5598,5602,5615,5618,5657,5658,5664,5676,5677,5686,5689,5712,5718,5729,5753,5754,5796,5839,5849,5866,5965,5977,5987,5988,5988,6009,6017,6030,6078,6100,6106,6119,6169,6198,6214,6232,6255,6295,6299,6334,6341,6348,6372,6387,6415,6572,6577,6577,6578,6579,6600,6601,6607,6615,6616,6625,6662,6665,6675,6680,6685,6686,6689,6690,6692,6693,6694,6699,6700,6707,6720,6781,6785,6801,6813,6824,6832,6839,6839,6840,6845,6855,6855,6856,6861,6881,6885,6908,6908,6913,6914,6914,6915,6917,6925,6933,6940,6977,6993,7005,7008,7011,7021,7033,7035,7039,7043,7049,7049,7050,7051,7052,7053,7075,7083,7083,7275,7345,7390,7392,7393,7415,7476,7482,7482,7484,7496,7520,7536,7559,7565,7566,7577,7581,7590,7599,7603,7605,7611,7620,7632,7632,7641,7675,7679,7697,7706,7714,7744,7770,7773,7773,7774,7775,7780,7781,7788,7813,7814,7921,7932,7991,7994,8040,8041,8047,8049,8060,8060,8060,8060,8060,8061,8061,8063,8065,8066,8067,8072,8083,8086,8123,8124,8132,8132,8132,8132,8132,8133,8133,8134,8134,8136,8137,8138,8140,8145,8145,8150,8153,8178,8178,8180,8181,8185,8186,8187,8189,8193,8196,8207,8235,8238,8300,8302,8303,8318,8353,8404,8405,8431,8435,8446,8446,8457,8458,8470,8480,8480,8483,8515,8516,8517,8553,8568,8578,8582,8630,8740,8768,8797,8798,8810,8816,8817,8874,8958,8966,8992,9045,9141,9141,9144,9144,9150,9160,9161,9226,9240,9258,9307,9309,9314,9315,9343,9373,9401,9459,9474,9485,9492,9492,9514,9519,9524,9533,9609,9662,9676,9706,9708,9763,9772,9786,9848,9857,9882,9890 | – | 70U | 674O,4193O,4456E,4548O,4640O,5913O,5928O,6128E,8921E,9350E,9546E | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HexFallback.kt` | – | – | 12,29 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HostSurface.kt` | – | – | 24,73,73,341 | 94,98,119,143,159,191,211,255,288 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ImageCaption.kt` | 256 | – | 19,20,22,41,86,87,117,179,180,190,190,190,190,243,246,247,252,256,256,259,259,259,270,271,273,276,295,295,297,297,297,297,301,301,307,332,332,424,425,453,456,457,475,475,475,476,476,476,477,477,478,495,495,504,506,519,550,562,596,596,605,611,619,621 | 601 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ImageSaver.kt` | – | – | – | – | 79U | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ImageStore.kt` | – | – | 41,55,67 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/InpaintCrop.kt` | – | – | 30,41,67,67,68,68,95,95,96,96,103,106,109,114,114,115,115,116,116,116,117,117,117,135,142,142 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/InpaintPixels.kt` | – | – | 15,34,49,60,60,60,62,62,62,62,68,68,68,187,207,215 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Int8Gguf.kt` | – | – | 12,26,69,69,84,94,99,100,102,111,111,126,147,151,151,152,167,176,176,176,176,177,178,179,180 | 60,62,64,65,66,94 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/IpAdapter.kt` | 291 | – | 127,127,143,147,149,155,162,167,194,229,229,261,262,262,262,263,263,263,264,264,264,272,288,294,295,302,329,361,363,389,396 | – | – | 373O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/IrisGguf.kt` | – | – | 9,29,41,42,42 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/JsRuntime.kt` | – | – | 68,68,155,162 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LocalDreamModels.kt` | – | – | 16,47 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraClean.kt` | – | – | 35,35,62,133,133,146,154,155 | 47,48,53,54,59,65,67,68,84,129 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraInstall.kt` | – | – | 12,21 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraLibrary.kt` | – | – | 42,50,55,59,61,76,124,124,124,132,132,148,148,160,162,165,167,170,170,170,182 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraNotes.kt` | – | – | 31,31,34,38,55,66,73,73,74 | 26,41 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraSources.kt` | – | – | 35,127,295,359,359,362,375 | 177,179,186,191,220,237,256,264,300,309,330,334,442 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraSpec.kt` | – | – | 11,42,42,51,51,61,95 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt` | – | – | 102,131,804,938,1198 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Mask.kt` | – | – | 52,58,69,79,84,110,115,140,140,141,144,160,169,229,229,256,258,259,270,289,328,334,347,358,387,423,429,432,433,433,471,471,471,510,619,619,624,624,632,646,647,673,693,700,710,715,725,737,761,762 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MaskDefaults.kt` | – | – | 33,34 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelCatalog.kt` | 3287 | – | 16,16,19,28,41,56,89,104,123,150,197,202,255,256,265,304,304,312,313,320,324,325,365,381,390,397,404,411,428,439,442,452,480,480,520,536,562,582,587,598,625,635,638,651,664,674,684,691,694,700,724,726,741,742,749,752,765,765,791,803,844,895,896,928,956,957,982,992,1008,1025,1027,1030,1040,1052,1087,1088,1101,1106,1106,1109,1125,1147,1148,1157,1200,1204,1220,1243,1265,1265,1279,1290,1291,1293,1317,1328,1358,1400,1400,1447,1447,1460,1468,1640,1708,1708,1749,1771,1827,1845,1851,1858,1882,1901,1901,1909,1926,2043,2091,2204,2215,2251,2377,2379,2381,2383,2383,2385,2387,2393,2395,2397,2443,2448,2457,2469,2689,2962,2962,2966,3028,3051,3075,3139,3164,3165,3192,3192,3206,3207,3221,3228,3243,3244,3268,3272,3274,3282,3282,3290,3295,3298,3318,3325 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelFeatures.kt` | – | – | 35,37,46,47,61,65,67,69,77,84,84 | 30,30 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt` | – | – | 31,46,51,82,85,116,140,283,283,301,346,350,423,466,466,466,489,489,493,494,515,515,515,525,535,535,535,535,536,536,541,545,549,557,558,558,558,570,575,580,601,611,615,618,642,642,648 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelStorage.kt` | – | – | 21,86,120,120,140,140,175 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MossGguf.kt` | – | – | 7,23,23 | 50,51,53 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MossLayout.kt` | – | – | 43,73,73,73,73,74,80,101,113,113,156,156,156,156,175,223,223,224,224,229,229,229,229 | 46,47,64,65,66,67,69,166,183 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MxFp8Gguf.kt` | – | – | 11,53,53,67,67,95,97,97,97,97,98,98,110,110,110,110,117,118,118,137,142,144 | 82,84,85,86 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/AppAssets.kt` | – | – | 14,18,19,41,59,60,72,74,75,81,81,82,82,88,88 | 32 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/AudioMux.kt` | 152,170 | – | 16,16,24,24,24,28,28,28,113,118,119,119,173,225,225,248,250 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/ClipTokenizer.kt` | 138 | – | 63,76,82,82,82,99,99,103,108,108,116,116,116,123,123,124,128,138,140,148,149,155,156,157 | 34,59,62,64 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/DriverFrames.kt` | – | – | 15,43 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/FilmJoin.kt` | – | – | 76,76,76,160,160,172,185 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/FirstFrame.kt` | – | – | 61,89,97,129,138,138,191,192,193,194,228,240,245,245,245,246 | 166 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/FrameInterp.kt` | – | – | 22,36,68,68,83,92,122,123,140,140,140,145,166,166,167,167,168,168,179,179,179,179,190,190,191,191,192,192,202 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/H3Node.kt` | – | – | 13,14,38,50,51,102,105,106,116,118,118,118,122,133,135,147,153 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/LatentOps.kt` | – | – | 7,19,32,65,66,67,68,69,69,76,77,78,79,80,80,86,87,88,90,91,91,91,91,92,92,92,92,95,111,111,137,156,159,159,159,160,163,163,164,164,165,165,166,166,183,183,183 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/LoadVideoNode.kt` | – | – | 43 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/MotionTrack.kt` | 54 | – | 19,37,43,43,47,54,58,58,64,73,73,75,80,80,83,83,83,83,84,84,84,84,85,85,92,92,92,92,95,95,95,95,98,104,105,106,112,112,119,119,125,125,126,126,128,128,134,138,138,138,138,142,142,143,144,190,190,190,196,196,196,197,197,205,214,214,215 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/NativeQnn.kt` | – | – | 7,20,71,80 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/NpuCanary.kt` | – | – | 90,140,140,141,141 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/NpuFiles.kt` | – | – | 25,37,71 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/QnnRunner.kt` | – | – | 17,76,80,110,110,113,151,151,156,157,219,219 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/RunResume.kt` | – | – | 51 | – | – | 38O,49C | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/Scheduler.kt` | – | – | 13,31,31,32,32,66,70,71,84,91,92,93,104,104,105,105,112 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/T5Tokenizer.kt` | – | – | 16,51,99,109,112,115,116,116,117,117,117,117,122,123,124,124,124,124,131,134,150,156,156,157,158 | 71,76,80 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/TensorStore.kt` | – | – | 50,60 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/Video.kt` | – | – | 63,78,80,119,136,146,169,170,171,175,175,211,226,233,233,233,233,239,239,336,337,338,339,341,342,343,344,345,345,358,358,358,359,359,359,362,371,374,375,375,376,377,378,380,414,414,422,423,436,437,444,461,462,466,468,484,485,494,495,496,497,513,514,515,516,526,557,558,559,560 | 132,200,201,204 | – | 288O,325E | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoInstaller.kt` | – | – | 19,41,50,91,95,129,145,160,160,201 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoNodes.kt` | – | – | 23,90,138,158,176,202,203,208,233,238,245,248,251,331,342,347,347,457,461,465,477 | – | – | 279O,478O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoPrompts.kt` | – | – | 141,148,149,149,157 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt` | – | – | 52,73,132,183,196,217,237,241,245,262,284,288,292,331,335,339,342,345,406,410,428,432,432 | – | – | 246O,293O,346O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoStructure.kt` | – | – | 20,51,52,56,59,65,65,111,111,115,115,131,131,132,136,137,137,142,143,145,145,145,146,168,168 | 70,80,82,86,88,92,94,105,105 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoWriter.kt` | 188,234 | – | 63,83,97,97,97,106,173,199,202,206,286,310,310 | – | – | 76O,196O,202E,233O,277O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/WanA14.kt` | – | – | 12,13,14,71 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/WanFun.kt` | – | – | 24,33,35,60,73,73,73,73,80,82,93,93,94,95,96,113,114,135,145,146,152,170,171,171,187,187,188,198,198,198,198,213,213,213,215,215,219,220,220,221,221,226,248,275,279,283,290,291,292 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/WanNsfw13.kt` | – | – | 12,13,14 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/WanParts.kt` | – | – | 5,26,29,38,51,51,61,72,81,82,82,87,88,88,88,99,99,99,100,100,104,104,104,107,108,108,108,113,114,114,114,115,141,141,141,142,142,142 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/WanVideoNode.kt` | 1272,1394 | – | 27,30,59,71,95,106,141,141,155,159,162,206,207,233,234,240,240,247,247,247,248,270,290,302,304,304,310,311,321,321,340,340,341,341,341,365,365,365,365,375,382,383,386,389,412,412,412,419,421,480,517,560,568,568,586,595,608,608,620,647,686,686,687,687,700,701,703,736,738,743,745,766,767,779,807,812,815,831,1041,1072,1098,1098,1098,1099,1099,1143,1153,1153,1153,1158,1205,1206,1272,1272,1273,1273,1273,1274,1278,1279,1310,1310,1318,1318,1342,1343,1343,1355,1357,1404,1404,1404 | – | – | 704O,1251O,1264E,1327O,1335E,1393O,1395E | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/OpService.kt` | – | – | 58 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/PictureModels.kt` | – | – | 6 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Plugin.kt` | 91,138,144 | – | 51,78,126,152,168,185,190,194,199,254,298,339,365,370,373 | 55,65,67,138,144,167,252,272,275,282 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/PluginInstaller.kt` | – | – | 40,40,171 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/portrait/AnimatePortraitNode.kt` | – | – | 27,27,62,64,70,72,89,113 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/portrait/FaceEditNode.kt` | – | – | 41,43,43,46,55 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/portrait/LivePortrait.kt` | – | – | 19,121,147,151,151,206 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/portrait/NativePortrait.kt` | – | – | 6,14,14,26,26 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/pose/DepthEstimator.kt` | – | – | 22,161,162,162,162,163,163,163,164,164,164,169,173,174,190,201,205,217 | – | – | 154O,194E | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/pose/OpenPoseRender.kt` | – | – | 41,46,54,55,59,88,89,90,107,108,108,167,169,174,177,179,179,179,179,181,181,187,188,190,190,190,190,193,193,197,197,231,238,238,238,239,239,240,241,242,243,256,261,264,265,267,312,327 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/pose/PoseDetector.kt` | – | – | 18,61,147,160 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/pose/PoseModel.kt` | – | – | 23,25,49,57,58,74,75,82,89,90,91,93,94,99,101,102,102,106,106,109,109,110,110,119,121,128,128,135,137,138,139,140,154,154,187,259 | – | – | 294O,303E | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/pose/WholeBodyPose.kt` | – | – | 28,62,139,139,139,153,154,212,212,212,225,227,228,229,230 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Prefs.kt` | – | – | 43,96,117,195,250,281,308,316,333,333,341,341,348,355,377,377,387,394,406,423,423,483,495,499 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/PromptLoras.kt` | – | – | 13,32,32,57,67,67,70,72,89,93,94,108 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/PromptTags.kt` | – | – | 24,26,59,81,82,82,93,141 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/PromptTokens.kt` | – | – | 42,55,161,174,181,205,265,266,266,267,272,272,317 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/PromptTranslate.kt` | – | – | 54,93,153,153,190,190,190 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/QnnPack.kt` | – | – | 65,67,69,69,71,77,78,78,86 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Residency.kt` | – | – | 73,73,106 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/RunAlert.kt` | – | – | 19 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/RunLock.kt` | – | – | 17,25 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/RunWakeLock.kt` | – | – | 12,13 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/SafetensorsGguf.kt` | – | – | 15,32,49,58,61,61,61,61,62,62,62,77,113,115,235,235,235,235,246,249,250,250,273,278 | 83,97,98,100,145 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/segment/ParseMask.kt` | – | – | 13,21,52,52,58,65,65,66,67,69,92,94,96,114,114,115,115,117,126,133,133,138,139,141,146,146,147,148,157,158,158,159 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/segment/ParseModel.kt` | – | – | 38,47,49,51,56,73,73,73,81,82,83,86,89,92,93,96,116,133 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/segment/Parser.kt` | – | – | 19,35,65,113,131,210,213,219,222,229,237,244 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/segment/Segmenter.kt` | – | – | 69,104,207,217,244,259,262 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/segment/SegmentModel.kt` | – | – | 76,104,113,114,115,131,155,165,166,195,205,206,226,236,249,256,273,280,281,283,293,294,295,305,305,306,307,313,321,322,322,323,386,401,401,401 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Share.kt` | – | – | 11,144 | – | 117U | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/SpillFill.kt` | – | – | 53,91,91,95,115,124 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Streams.kt` | – | – | 15,15,15,26,33 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/SwapInputs.kt` | – | – | 50,50,51,75,75,77,93,95,133,134,143,143,144,144,170,194,194,199,199,219,235,253,357,361,366,373,373,374,381,383,384,386,386,387,387,388,388,388,388,389,389,392,397,397,397,399,407,407,407,407 | – | – | 248O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/TagDictionary.kt` | – | – | 92,154,154,157,157,185,187,213,233,241,242,246,248,248,267,269 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/TempCleaner.kt` | – | – | 63 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/TemplateLora.kt` | – | – | 15,21,21,28,66,66,90,90,90,112,114,115,116,116,117,122,132,132,134,134,137,153,173,179,179,179,182,184,184,185,188,189,191,202,203,204,204,204,216,216,218,218,221,228,231,231,239,239,240,249,250,251,254,254,254,254,262,265,265,266,267,267,268,268,269,270,270,272,272,273,273,286,286,286,286,286,287,287,288,288,288,288,288,292,294,294,295,295,295,301,302,302,306,306,307,307,308,312,312,315,315,315,315,315,315,324,324,326,326,327,327,328,328,329,329,334,335,336,336,336,336,336,337,337,337,338,338,450,460,461,462,463 | 55,56,58,427,438,438,443,444 | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/Accents.kt` | – | – | 8 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/AgentScreen.kt` | – | – | 309,309,381,475,555 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/BottomSafe.kt` | – | – | 19 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ClipPlayer.kt` | – | – | 30,36,38,39,48,63,63,79,79,98 | – | – | 72O | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/DiagnoseDialog.kt` | – | – | 19,20 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/EraserIcon.kt` | – | – | 116,253,266 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ErrorNotice.kt` | – | – | 64,129 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/FadingEdges.kt` | – | – | 20 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ImportCallout.kt` | – | – | 38 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/InfoTransfer.kt` | – | – | 45,52,58,90,104,107 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/LibraryScreen.kt` | – | – | 90,164,330,378,415 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/LoraBrowser.kt` | 445 | 448 | 87,88,91,92,151,152,162,166,181,227,270,303,315,348,391,455,547,565,568 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/Markdown.kt` | – | – | 98,109,117,118,152,166,166,172,174,174,175,175,176,176,177,177,178,178,178,179,179,180,180 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ModelBrowser.kt` | – | – | 98,115,134,134,269,301,400,529,538,866 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ModelsScreen.kt` | – | – | 56,120,147,193,257,796,823,838,1022,1022,1023,1132,1137,1198,1275,1301 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/PullDownSheet.kt` | – | – | 134,166,357 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ResultsScreen.kt` | – | – | 144,165,402,405,632,633,663,731,788,794,818,818,854,904,906,907,1212,1241,1508,1539,1554,1725 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ReviewSheet.kt` | – | – | 43 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/SaveIcon.kt` | – | – | 25 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ScreenHeader.kt` | – | – | 41 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/SendToDialog.kt` | – | – | 27 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/SettingsScreen.kt` | – | – | 80,123,135,139,156,156,163,192,218,230,251,326,386,712,754,806,841,885,885,1083 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ShortWindow.kt` | – | – | 22 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/Studio.kt` | – | – | 62,69,70,107 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/StudioControls.kt` | – | – | 87 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/Theme.kt` | – | – | 36,60,103,144,183,185,226,233,343 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/UltraFixDialog.kt` | – | – | 26 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/WorkflowsScreen.kt` | – | – | 75 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/UltraFix.kt` | – | – | 24,24,47 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Upscalers.kt` | – | – | 15,177,182,183,194,195,218,232,234,267,281,282,289,289,312 | – | – | – | – |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/WanGguf.kt` | – | – | 8 | – | – | – | – |

**libraries/quickjs · 5 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/quickjs/build.gradle.kts` | – | – | 10,38 | – | – | – | – |
| `libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/KiyoriQuickJsEngine.kt` | – | – | 36,43,60,72,92,97,112,121,128,132 | 150,161 | – | – | – |
| `libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeCompatScriptBuilder.kt` | 114,122 | – | 35,38,59,64,67,68,103,111,129,134 | – | – | – | – |
| `libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeHostDispatcher.kt` | – | – | 70 | 82 | – | – | – |
| `libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt` | – | – | 117,132 | 137 | – | – | – |

**libraries/scene · 4 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/scene/upstream/app/src/main/java/com/omarea/library/shell/CpuFrequencyUtils.java` | – | – | 25,44,46,48,48,49,59,67,67,80,80,92,92,100,102,104,104,113,113,125,125,148,148,198,198,222,222,234,333,354,374,375,375,379,379,410,420,426,428,428,432 | – | – | – | – |
| `libraries/scene/upstream/app/src/main/java/com/omarea/library/shell/CpuLoadUtils.java` | – | – | 23,25,28,33,36,41,42,60,61,64,65,69,112,123,124,127,128,129 | – | – | 47E,98O,111E | – |
| `libraries/scene/upstream/app/src/main/java/com/omarea/library/shell/FpsUtils.kt` | – | – | – | – | – | 70O | – |
| `libraries/scene/upstream/app/src/main/java/com/omarea/library/shell/GpuUtils.java` | – | – | 90,90,117,124,126,130,137,171,173,243,251,254 | – | – | – | – |

**libraries/shower · 8 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/shower/src/main/java/com/ai/assistance/shower/IShowerService.java` | – | – | 48,199,529 | – | – | – | – |
| `libraries/shower/src/main/java/com/ai/assistance/shower/IShowerVideoSink.java` | – | – | 11,48,71 | – | – | – | – |
| `libraries/shower/src/main/java/com/ai/assistance/shower/ShowerBinderContainer.java` | – | – | 16,17 | – | – | – | – |
| `libraries/shower/src/main/java/com/ai/assistance/showerclient/ShellEnvironment.kt` | – | – | 28 | – | – | – | – |
| `libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerHostIdentity.kt` | – | – | 8,8,14 | – | – | – | – |
| `libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerServerManager.kt` | – | – | 16,17,18,18,19,163 | – | – | – | – |
| `libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerSessionClient.kt` | – | – | 257,601 | 359,409,413,414,416,420,499,545,565,583,652,674,682 | – | – | – |
| `libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerVideoRenderer.kt` | – | – | 38,38,39,39,43,56,57,68,68,69,72,72,79,226,227,228,229,239,240,241,242 | – | – | – | – |

**libraries/webtoapp · 13 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/webtoapp/build.gradle.kts` | – | – | 35,36,37,38,39,48,75,175,175,178,178 | – | – | – | – |
| `libraries/webtoapp/shell/build.gradle.kts` | – | – | 103,104,107,480,481 | – | – | – | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/core/kernel/BrowserIdentity.kt` | – | – | 9,37,37,129,144,145,150,216,219,219,222,222,225,225 | – | – | – | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/AppStudioArtifacts.kt` | – | – | – | 57 | – | – | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/AppStudioInputs.kt` | – | – | 67,67,78,163,163,164,164,165,165,166,166,171,171,171,176,176,177,177,178,178,179,179,270 | – | – | – | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/AppStudioOperations.kt` | – | – | 31,37 | – | – | – | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/AppStudioOptions.kt` | – | – | – | 34 | – | – | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt` | 223 | – | 237,246,311,316,370,391,534 | 351,483,492,494,527,531,535,552,554,575,591,600,617,629,631,648,650,663,665,667,682,694,720,736,755,763,764,807,832,847,868,875,877,966,1040,1062,1108,1157,1227,1234,1303 | – | 1287O,1302E | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppBuildBridge.kt` | 117 | – | 171,171,189,249 | – | – | – | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppBuildSessionManager.kt` | 111 | – | 94,96,109,118,129,320,325,333,344,353,386 | – | – | 62O,178O,208O,252O,284O,295O,313O | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt` | – | – | 358,360 | – | – | – | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt` | – | – | 181 | – | 1292D | – | – |
| `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt` | – | – | 476,478,887,1155,1171 | – | – | – | – |

**reader/app · 857 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/reader/app/build.gradle.kts` | – | – | 96,111,112,309,310,311,312 | – | – | – | – |
| `libraries/reader/app/src/androidTestComic/java/io/legado/app/feature/manga/translation/MangaAiCalibrationInstrumentedTest.kt` | – | – | 69,70,76,134,173,187,188,193,202,204,206,213,258,324,348,361 | 65,68,90,118,197,199,242,324,412 | – | – | – |
| `libraries/reader/app/src/androidTestComic/java/io/legado/app/feature/manga/translation/MangaInpaintInstrumentedTest.kt` | – | – | 64,69,69,69,70,70,70,76,76 | 53 | – | – | – |
| `libraries/reader/app/src/androidTestComic/java/io/legado/app/feature/manga/translation/MangaOcrInstrumentedTest.kt` | 83 | – | 84,84 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/engine/LocalMangaEngine.kt` | – | – | 24,24 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaBubbleDetector.kt` | – | – | 71,72,73,74,86,88,90,115,115,116,117,117,118,118,119 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaInpaintModelRepository.kt` | 83,83 | – | 49,67,69,91 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaLocalInpainter.kt` | – | – | 91,96,96,97,97,100,103 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaLocalTextDetector.kt` | – | – | 57,57 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaOcrCropPlan.kt` | – | – | 11,11,11,11,12,12,12,12,14,14,14,14,15,15,15,15,22,22,22,22,23,23,23,23,29,29,29,29,30,30,30,30,45,46,51 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaOcrCropSampler.kt` | – | – | 24,41,55,55,55,59,59,59,60,60,60,66,67,73,75,75,76,76,82,90,91,92,93,93,93,93,105,105,109,110,111,112,113,114,117,117,118,118,119,119,119,119,122,122,122,122,124,124,124,124,127,127,127,127,130,132,132,132,132,133,133,133,133 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaOcrModelRepository.kt` | – | – | 45 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaPaddleDbPostprocessor.kt` | – | – | 46,46,66,72,72,72,72,77,77,86,86,87,87,88,88,115,136,136,144,145,145,168,169,214,214,214,214,220,221,222,223,224,231,231,243,243,244,244 | – | – | – | – |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaPaddleOcr.kt` | – | – | 57,57,57,59,72,75,75,75,75,78,78,79,79,83,84,84,110,110,123,124,124,124,150,152,153 | 137 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt` | – | 177 | 51,64,93,102,112,126,128,130,157,193,210,211,235,239,242,304,342,344,374 | 272,286,301,304 | – | 320O | – |
| `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookSourceController.kt` | – | 72 | 60 | 27,44,72 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/api/controller/ReplaceRuleController.kt` | – | – | 66,80 | 25,42,62,68,70 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/api/controller/RssSourceController.kt` | – | – | 58 | 27,43,70 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt` | – | – | 72,76,87,119,132,135,141,146,157 | 105 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/App.kt` | – | – | – | – | – | 240T,242E | – |
| `libraries/reader/app/src/main/java/io/legado/app/base/adapter/DiffRecyclerAdapter.kt` | – | – | 70,79 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/base/adapter/ItemAnimation.kt` | – | – | 58,63,68,73,78 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/base/adapter/RecyclerAdapter.kt` | – | – | 202,296,381,385 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/base/AppContextWrapper.kt` | – | – | 16 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/base/BaseDialogFragment.kt` | 35 | – | 28 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/base/BasePrefDialogFragment.kt` | – | – | 12 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/base/BaseRuleViewModel.kt` | – | – | 293,294,308,308 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/constant/AppConst.kt` | 64,85 | – | 85 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/constant/AppLog.kt` | – | – | 13,41,57 | – | – | 18O,38O,54O | – |
| `libraries/reader/app/src/main/java/io/legado/app/constant/AppPattern.kt` | – | – | 12,18,25,25 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/core/ui/morph/BookCoverMorphAnchors.kt` | – | – | 101,122 | – | – | 25O | – |
| `libraries/reader/app/src/main/java/io/legado/app/core/ui/morph/BookMorphState.kt` | – | – | 154,316 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/core/ui/player/PlayerMorphHost.kt` | – | – | 567 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/dao/BgmPoolDao.kt` | – | – | 151,164 | – | – | 42O,48O,51O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/dao/BgmSceneDao.kt` | – | – | – | – | – | 49O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookContentProcessDao.kt` | – | – | – | – | – | 56O,59O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookMarkingDao.kt` | – | – | – | – | – | 82O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/dao/VoicePoolDao.kt` | – | – | 121 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/AiArtifact.kt` | – | – | – | – | – | 27O,28O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/AiChatConversation.kt` | – | – | – | – | – | 13O,14O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/AiChatMessage.kt` | – | – | – | – | – | 18O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/AiMemory.kt` | – | – | – | – | – | 20O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/AiModelProfile.kt` | – | – | – | – | – | 23O,24O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/AiPromptPreset.kt` | – | – | – | – | – | 22O,23O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/AiProviderProfile.kt` | – | – | – | – | – | 24O,25O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/AiTaskPreset.kt` | – | – | – | – | – | 23O,24O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/BaseSource.kt` | 92 | – | 138,151,151,171,269,293,335,336,337,338,339 | 113,115,143,150,204,212 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/BgmPoolEntities.kt` | – | – | 11,63 | – | – | 34O,35O,58O,59O,114O,115O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/BgmSceneMark.kt` | – | – | 10,33 | – | – | 42O,43O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/Book.kt` | 203,382 | – | 416,417 | 156,513 | – | 94O,97O,114O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookCastMemory.kt` | – | – | – | – | – | 18O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt` | – | – | – | 68 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookContentProcess.kt` | – | – | – | – | – | 33O,34O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookKnowledge.kt` | – | – | – | – | – | 34O,35O,94O,95O,121O,122O,147O,148O,183O,184O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/Bookmark.kt` | – | – | – | – | – | 17O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookMarking.kt` | – | – | – | – | – | 44O,45O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookSource.kt` | – | – | – | 293,301,309,317,325 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/CastCharacter.kt` | – | – | – | 62 | – | 56O,57O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/ChapterRoleAssignment.kt` | – | – | 37 | – | – | 44O,45O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/CloudTtsEngineEntity.kt` | – | – | – | – | – | 24O,25O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/DictRule.kt` | 44 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/HighlightTagRule.kt` | – | – | – | – | – | 10O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/HttpTTS.kt` | 69,70 | 97 | – | 87,88,91,94,96 | – | 20O,47O,68O,82O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/ReadAloudSpeech.kt` | – | – | 36 | – | – | 43O,44O,66O,67O,93O,94O,127O,128O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/readRecord/ReadRecord.kt` | – | – | – | – | – | 15O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/readRecord/ReadRecordSession.kt` | – | – | 22 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/RegexCastGroup.kt` | – | – | 12,12,12 | – | – | 38O,39O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/RegexCastRule.kt` | – | – | 11,29,67 | – | – | 89O,90O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/ReplaceRule.kt` | – | – | – | – | – | 25O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/RssArticle.kt` | – | – | – | 47 | – | 54O,70O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/RssStar.kt` | – | – | – | 40 | – | 62O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/rule/BookInfoRule.kt` | – | – | – | 32,33 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/rule/ContentRule.kt` | – | – | – | 32,33 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/rule/ExploreRule.kt` | – | – | – | 31,32 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/rule/ReviewRule.kt` | – | – | – | 28,29 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/rule/SearchRule.kt` | – | – | – | 31,32 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/rule/TocRule.kt` | – | – | – | 26,27 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/RuleSub.kt` | – | – | – | – | – | 19O,25O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/SearchBook.kt` | – | – | – | 83 | – | 47O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/SearchContentHistory.kt` | – | – | – | – | – | 20O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/SearchKeyword.kt` | – | – | – | – | – | 19O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/Server.kt` | – | – | – | 43,47 | – | 18O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/TagGroupRule.kt` | – | – | – | – | – | 10O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/TxtTocRule.kt` | – | – | – | – | – | 11O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/VoiceEffectPreset.kt` | – | – | – | – | – | 47O,48O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/VoicePoolEntities.kt` | – | – | – | – | – | 37O,38O,73O,74O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiHandlerSupport.kt` | – | – | 25 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiImageRepository.kt` | – | – | 162 | 34 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiProviderRegistry.kt` | – | – | 4,12 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiReasoningRequest.kt` | – | – | 41,49,59,64,68,70 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiRetryUtils.kt` | – | – | 22,38,39 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AiSseUtils.kt` | – | – | – | 97 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/AnthropicHandler.kt` | – | – | 65,66,68,121,122,124,163,189,208 | 88,151,257 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/OpenAiChatHandler.kt` | – | – | 56,57,58,59,108,109,110,111,216 | 79,140,194 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ai/OpenAiResponsesHandler.kt` | – | – | 57,58,59,60,105,106,107,108,149,298,304,315 | 80,245 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/AiChatRepository.kt` | – | – | – | – | – | 31O,47O,72O,117O,125O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/AiMemoryRepository.kt` | – | – | – | – | – | 37O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/AiProfileRepository.kt` | – | – | 215 | 439,446,454 | – | 72O,90O,125O,157O,225O,269O,325O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/AiTextRepositoryImpl.kt` | – | 36,47 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/AiToolRepository.kt` | – | – | 173,199,238 | 904 | – | 492O,525O,565O,607O,643O,679O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/AppLocaleRepository.kt` | – | – | 101 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt` | – | – | 155,164,175,211 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookDomainRepositoryImpl.kt` | – | – | 50 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookshelfAutoGroupRepository.kt` | – | – | 109,134,142 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt` | – | 222 | 168 | – | – | 109O,121E,131T | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/CloudTtsEngineRepository.kt` | – | – | 29 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/CoverAlbumRepository.kt` | – | 130 | – | 386 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/DictionaryRepositoryImpl.kt` | – | – | – | 42 | – | 58O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/HighlightRulePresets.kt` | – | – | 16,28,28,28,36,52,61,69,69,69,69,69,69,78,78,86,102,110,118,118,118,118,118,118,118 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/HighlightRuleRepository.kt` | 302 | – | 237,237,237,246,269,281,293,293,293,302,302,343,352 | 384,425 | – | 151O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/HomepageModulesRepository.kt` | – | – | – | – | – | 65O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/HttpTtsRepository.kt` | – | – | 22,44 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt` | – | – | – | – | – | 377O,383O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/MangaLocalEngine.kt` | – | – | 14,55 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/UnavailableMangaModelGateways.kt` | – | – | 36 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt` | – | – | 30,48 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderActionRepository.kt` | – | 252 | 147,148,149,199,200,201,215 | – | – | 170O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt` | – | 104 | – | – | – | 180O,192O,198O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/BinarySquareDilation.kt` | – | – | 23,26,28,30,38,41,43,45 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiAnchors.kt` | – | – | 94,115,168,174,174,177,177,180,196,197,201,203,206,233,233,244 | 166 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiCrops.kt` | – | – | 102 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiFrames.kt` | – | – | 14 | 14 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiLayoutPrompt.kt` | – | – | 22 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiResponseRecovery.kt` | – | – | 17,17,18,19,25,25,35 | 15 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaBackgroundGroups.kt` | – | – | 13,13,15,16,18,18,39,54,56,56,56,56,56,57,57,62,63,64,64,64,64,64,70,72,72,72,73,73,73,76,78,79,79,82,82,82,82 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaBubbleBackgroundStatistics.kt` | – | – | 43,43,47,48,52,54,54,63,64,65,66,79 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaBubbleGeometry.kt` | – | – | 68,68,95,95,97,101,101,101,101,110,111,111,111,111,123,123,131,131,134,134,135,135,141,142,175,175,179,179,181,181,181,181,184,189,189,189,189,202,202,203,203,204,204,217,217 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaBubbleMaskAnalyzer.kt` | – | – | 110,231,232,233,235,336,336,337,337,337,374,375,500,500,570,571,572,573,575,575,586,586,630,630,649,656,657,683,684,713,736,736,737,738,742,767,767,768,769,786,786,787,788,800,814,814,828,828,829,830,836,836,839,839 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt` | – | – | 56,59,102,105,122,126,129,130,132 | 138,152 | – | 77O,99C,105C | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrConfigRepository.kt` | – | – | 43,49 | 36 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrProtocol.kt` | – | – | 24,32,67,68,69,70,76,79,80,81,81,82,82,90,93,94,95,95,96,96,102,106,110,117,117 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaContainerGeometry.kt` | – | – | 20,20,48,52,53,113,113,115,125,125,155,164,164,164,164,165,165,165,173,181,188,197,207,207,207,214 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaGeometryDiagnostic.kt` | – | – | 23,23,23,43,45,45,45,45,46 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaGoogleTranslator.kt` | – | – | 11 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaInpaintPixels.kt` | – | – | 9,31,38,39,43,50,50,50,50 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaLetteringGeometry.kt` | – | – | 50,50,52,52,55,63,63,63,63 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaOcrPreprocessor.kt` | – | – | 59,66,67,80,84,85 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaOverlayFontPolicy.kt` | – | – | 30,30,31 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPageComposer.kt` | – | – | 63,116,122,137,138,143,156,158,172,172,173,173,174,174,176,176,176,176,177,177,177,177,183,183,184,184,188,188,189,189,191,191,192,192,194,194,195,195,198,198,199,199,201,201,202,202,206,207,207,267,271,274,278,278,286,289,289,289,294,294,298,301,301,301,301,301,326,326,350,354,369,385,396,418,418,420,420,423,430,430,430,430,457,457 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPngWriter.kt` | – | – | 39,40,41,42 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaSeedSearchOrder.kt` | – | – | 38,43,44,67 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaShapeGeometry.kt` | – | – | 14 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaShapeTextLayout.kt` | – | – | 14,59,271,271,271,293,293,293,307,403,404,415 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaSourceColumns.kt` | – | – | 21,21,21,37,41 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaSourceGeometry.kt` | – | – | 8,8,14,15,21,21,21,21 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaSourceInkCleanup.kt` | – | – | 12,20,21,22,22,49,49,50,50,52,54,59,60,66,66,66,66,92,94,94,101,107,107,112,112,112,112,125,126,126,130,132,132,136,145,145,145,154,155,159,159,159,159,163,170,170,173,177,179,179 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTextLineGrouping.kt` | – | – | 25,25,25,25,32,32,33,33,43,43,47,47,47,47,48,48,48,48,49,49,49,49,50,50,50,50,51,51,51,51,51,51,51,51,55,55,55,55,56,56,56,56,60,60,60,60,60,63,70,71,72,91,100,100,101,101,102,102,103,103,105,113 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTextTypesetter.kt` | – | – | 145,145 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt` | – | – | 102,158,159,162,162,178,178,178 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt` | – | – | 69,651,651,669,672,672,686,746,852,952,1008 | 143,420,450,553,578,581,879,889,1092 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaVerticalGlyphs.kt` | – | – | 23,25,25 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/OtherConfigAuxiliaryRepositories.kt` | – | – | 73,74,75,76,77,87,88,89,97,98 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ReadBookStyleConfigRepository.kt` | – | 533 | 155,272 | 94 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ReadRecordRepository.kt` | – | – | 54,54,183,218,233,519,589,590,596,618,619,620,621,622,770,771,773,773,776,776,778,805,814,836,837,838,841,842,973,974 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ReadSettingsRepository.kt` | – | – | 631 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ReadStyleConfigStore.kt` | – | – | 92,105,106,118,128,128,170,170,189,189,219,227 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ReadStyleRepository.kt` | – | 42,54,229 | 208 | 42,54,229 | – | 115O,346O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/RemoteBookRepository.kt` | 65 | – | 38,46,94,146 | – | – | 90O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ReplaceRuleRepository.kt` | – | – | 209,217 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssFavoriteRepository.kt` | – | – | 14 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssRepository.kt` | – | – | 56,65 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceImporter.kt` | – | 36,39,71 | 32 | 31,36,39,66,71,71 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt` | – | – | 48,126,162,350,351 | – | – | 50O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchRepository.kt` | – | – | 80 | – | – | 82O | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/SettingsRepository.kt` | – | – | 49,70,92 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/translation/GoogleTranslateClient.kt` | – | – | – | 32 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/TranslationCacheRepositoryImpl.kt` | – | – | 113,140 | 112 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/TxtTocRuleRepository.kt` | – | – | 30 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/VideoContentRepository.kt` | – | 43 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/WebDavBackupRepository.kt` | – | 42 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/WebDavReadingProgressRepository.kt` | – | – | – | – | – | 46O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/gateway/PrivateAccessGateway.kt` | – | – | 31 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/gateway/ReadSettingsGateway.kt` | – | – | 14 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/AiMessageParts.kt` | – | – | 24,25 | 115 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/BookContentProcessEngine.kt` | – | – | 169,170,173,177 | 42,50,53 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/BookSearchScope.kt` | – | – | 109,111,118,164,169 | 107 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/CacheMaintenanceRules.kt` | – | – | 48,52 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaAiTypesetting.kt` | 160 | – | 46,48,58,101,103,103,105,105,125,141,145 | 98 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaSettingsRelevance.kt` | – | – | 61,71,75,94,183,185,187 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaTranslation.kt` | – | – | 21,22,42,112,152,152,152,152,153,153,167,167,167 | 266,275 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaTranslationPipeline.kt` | – | – | 21,36,53 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaVisionModelState.kt` | – | – | 5 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/PartialTranslationAssembler.kt` | – | – | 30 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/PrivateAccess.kt` | – | – | 56 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/CloudTtsModels.kt` | – | – | – | – | – | 15O,16O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudContentSplit.kt` | – | – | 152,222,228 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt` | – | – | 82 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudSpeechModels.kt` | – | – | 31,157 | – | – | 17O,18O,64O,65O,93O,94O,121O,122O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/TtsCatalogModels.kt` | – | – | 20 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/VoicePool.kt` | – | – | 9 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/settings/ReadAloudSettings.kt` | – | – | 77,95 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/TextProjection.kt` | – | – | 18,18,18,18,28,71,74,75,79,79,81,82,83,107,107,126,127,133,133,136,136,136,153,155,155,156,156,157,157,158,170,173,173,174 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/TranslationDictionaryPolicy.kt` | – | – | 24,115,115 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/TranslationModels.kt` | – | – | – | – | – | 22O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/model/TranslationResultPreviewParser.kt` | – | – | 44,48 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/reader/MangaRegionDecoder.kt` | – | – | 12 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/AddBookUseCase.kt` | – | 61 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/AiChatGenerationUseCase.kt` | – | – | 26,266,280,283,285,298,425,429 | 337 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/AiTaskManager.kt` | – | – | 37,46,63,66,117,126,133,140 | – | – | 70O,79O,89O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/AiTextFactoryUseCase.kt` | – | – | – | – | – | 65O,150O,253O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/AnalyzeChapterSpeechUseCase.kt` | – | – | – | – | – | 24O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ApplyBookshelfAutoGroupPlanUseCase.kt` | – | – | 33,34 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/BookMigration.kt` | – | – | 31,32,41 | – | – | 46O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/BookshelfAutoGroupPlanParser.kt` | – | – | 37,64,92,97,142,143 | 113 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ChangeSourceSearchUseCase.kt` | – | 291 | 62,127,330 | – | – | 335O,341O,349O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/CheckBookContentQualityUseCase.kt` | – | – | 95 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/CleanSelectedTextUseCase.kt` | – | – | 336 | 333 | – | 70O,163O,265O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ExploreKindUiUseCase.kt` | – | – | 94,98 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ExportBookshelfUseCase.kt` | – | – | 29,30,32,52,53,55,70,71,73 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/GenerateBookshelfAutoGroupPlanUseCase.kt` | – | 184 | 404,411,438,439 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/GenerateChapterSummaryUseCase.kt` | – | – | – | – | – | 59O,136O,224O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/GetChapterContentUseCase.kt` | – | 25 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/IdentifyBookCharactersUseCase.kt` | – | – | 160,162,163,164,165,166,167,168 | 108,156,202 | – | 80O,172O,216O,217O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt` | – | 44,63,74 | 78,79 | 74 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/readRecord/GetReadRecordOverviewUseCase.kt` | – | – | 61,100,111 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RefineSpeechWithAiUseCase.kt` | – | 263 | 170,420 | 324 | – | 68O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RefreshTocUseCase.kt` | – | 42 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ResolveBookshelfConflictUseCase.kt` | – | 127 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ResolveLocalSpeakersUseCase.kt` | – | – | – | 38 | – | 28O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/SaveBookContentProcessUseCase.kt` | – | – | – | – | – | 50O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/SaveMarkingUseCase.kt` | – | – | – | 146 | – | 81O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/SearchBooksUseCase.kt` | – | – | 254,270,272,273,334,397,397 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/SyncReadAloudVoicesUseCase.kt` | – | – | 40 | – | – | 28O | – |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/TranslateChapterUseCase.kt` | – | 184,238 | 98,100,118,184,193,468,469,497,497,536 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderTtsBridge.kt` | – | – | 33 | 67 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/explore/ExploreMainViewModel.kt` | – | – | 104,127 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaGlossarySheet.kt` | – | – | 107 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaInpaintModelControls.kt` | – | – | 26 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaOptionItems.kt` | – | – | 106 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationContract.kt` | – | – | 63 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationSheet.kt` | – | – | 251 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt` | – | – | 243,249,250,311,316,322,379 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/components/googlecurl/GoogleCurlPageStack.kt` | – | – | 68,69 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/components/ioscurl/IosCurlPageStack.kt` | – | – | 72,73 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/cast/CastMarkers.kt` | – | – | 14,50,50,76,157,224,225,225,258 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/cast/CastSyntax.kt` | – | – | 69 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/gesture/ReaderGestureSettingsPolicy.kt` | – | – | 12 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/gesture/ReaderTapAction.kt` | – | – | 53 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ChineseLineBreaker.kt` | – | – | 44,48,54,60,60,63,63,67,67,68,68,68,69,76,92,93,104,130,131,136,215,221,222,226 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ReaderChapterBlockMeasurer.kt` | 434 | – | 201 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ReaderLayoutMath.kt` | – | – | 15,15,16,17 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ReaderPaginator.kt` | – | – | 121,122,261,345,346,456,456,586,598,602,602,637,637,647,654,655,671,673,700,733,734,743,746,746,878,1025,1031,1041,1051,1058,1064 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/model/ReaderImageDrawLayout.kt` | – | – | 50 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/model/ReaderNineSliceLayout.kt` | – | – | 50,50,50,51,51,51,58,85,85,85,85,86,86,86,86,92,92,92,92,93,93,93,93,96,96,96,96,99,99,99,99,100,100,100,100,101,101,101,102,103,103,103,104 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/model/ReaderPage.kt` | – | – | 150,403,403,404,404 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/model/ReaderTextBackgroundRun.kt` | – | – | 44 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/model/ReaderUnderlineRun.kt` | – | – | 30 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt` | 235 | – | 69,133,157,208 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelection.kt` | – | – | 172,178,182,265 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelectionBounds.kt` | – | – | 20 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/semantic/ReaderSemanticLocation.kt` | – | – | 3,13,13 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderBodyOnlyFilter.kt` | – | – | 10,18,23,32,91,106 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderChapterSource.kt` | – | – | 116,161,211 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderLocalPresentation.kt` | – | – | 58,90,101,103,117,119 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/style/ReaderBackgroundBounds.kt` | – | – | 64 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/style/ReaderCharacterStyle.kt` | – | – | 55,58,95,95,96,96,103,104,107,107 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/googlecurl/GoogleCurlGeometry.kt` | – | – | 65,66 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/control/CurlTiming.kt` | – | – | 18,37,43,44,44,44,46,47,47,47,54,54,54,92,92,94,97,97,97 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/layout/CurlLayout.kt` | – | – | 164 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/CurlProjectionBuilder.kt` | – | – | 181,182,298,301,303 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/CurveSampling.kt` | – | – | 21,27,42,147,170,170,172,175,214,216,217,217,220 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/DrawBatchAssembler.kt` | – | – | 69,75 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/LinearTransform.kt` | – | – | 14,14 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/MeshGenerator.kt` | – | – | 9,13 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/PackedHalfColor.kt` | – | – | 73,73 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/PageSurfaceBuilder.kt` | – | – | 69,221 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/PenumbraBuilder.kt` | – | – | 24,28,29,44,54,60,90,123,133,182,182,190,190,192,195,226,227,229,234,241,248,272,274,274,282,286,287,299,311,332,335,336,336 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/ShadowBuilder.kt` | – | – | 200,201,204,204,224 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/mesh/generation/VertexBuffer.kt` | – | – | 24,29,34,39,44,50,77,78,79,80,81,118,119,129 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/model/CurlModel.kt` | – | – | 77,78 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderPageTransition.kt` | – | – | 73 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderPageTurnSpeed.kt` | – | – | 37 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/legacy/LegacyReaderChapterPaginator.kt` | – | – | 97,108 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/legacy/LegacyReaderImageOptionsResolver.kt` | – | – | – | 86 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/legacy/LegacyReaderPageDecorationFactory.kt` | – | – | 244 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/legacy/LegacyReaderStyleRangeMapper.kt` | – | – | 92,111,120,137,138,171 | 67,69 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/AndroidReaderHtmlSourceResolver.kt` | – | – | 124,159,159 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/AndroidReaderTextShaper.kt` | – | – | 50,77 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/googlecurl/GoogleCurlRenderer.kt` | – | – | 51,52,56 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ioscurl/IosCurlRenderer.kt` | – | – | 50,52,69,77,95,96,97,123,184,184,185,185,185,185,228,228,228,228,274,275,280,283,331 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/JsoupReaderPresentationParser.kt` | – | – | 87,267,274,281,295 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ReaderLocalPresentationResolver.kt` | – | – | 19 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ReaderPageDecorationDrawCache.kt` | – | – | 159 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ReaderTextBackgroundLoader.kt` | – | – | 33 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt` | 3927 | – | 1156,1563,2103,2111,2150,2342,2345,2519,2523,2543,2606,2781,2782,2783,2784,2785,2786,2857,2977,3200,3677,3683,3927 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ScrollPageDrawCache.kt` | – | – | 57,61 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt` | – | – | 153,183,187,197,197 | 178 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/AppFreezeMonitor.kt` | – | – | 19 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt` | – | 318,335 | 48,68,97,455,459 | 435 | – | 225O,382O,474O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/BookChapterExtensions.kt` | – | – | 11 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/BookExtensions.kt` | 551 | – | 52,53,54,55,183,194,232,267,272,288,345,420,478,488,533,541,556,651,698,699,700,740,741,742 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt` | 297,726 | – | 75,76,154,277,355,365,630,823,850,971,1036,1046,1075,1095,1096,1110,1115 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/BookImageFileStore.kt` | – | – | – | – | – | 104O,111O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/ContentHelp.kt` | – | – | 25,26,34,37,44,50,54,55,65,68,88,89,90,90,109,109,113,117,117,120,120,120,127,128,138,140,143,146,178,178,182,198,198,198,206,212,216,220,227,228,238,244,248,250,263,265,267,287,289,292,297,297,302,303,303,304,306,307,313,317,323,324,326,341,356,375,380,396,411,426,426,430,431,433,435,447,447,454,456,463,476,477,492,562,562,565,592,619,619,657 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/ContentProcessor.kt` | – | – | 50,52,55,56,76,77,80,88,99,100 | 392 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/VideoBookPreloader.kt` | – | – | 29,30 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/CacheManager.kt` | – | – | 32,62,78,89,102,138,142,146,152,172,182,187 | – | – | 60E,90T,103T | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/CoverFetcher.kt` | – | – | 36,45,54,67,68,69,91,95,97,99,257,258 | – | – | 46C,54C | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/CoverFileCache.kt` | – | – | – | – | – | 118O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/CoverInterceptor.kt` | – | – | 30,33,36,37,38,68,69,76,99,116,119,119,171,172,173,193,202,209,216,217,219 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaAndroidRegionDecoder.kt` | – | – | 33 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaImageDimensions.kt` | 35 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaPrefetchRequests.kt` | – | – | 45,50,52,57,75,84 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaWebtoonTiles.kt` | – | – | 135,145 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/RecoveringRegionImageSource.kt` | – | – | 40 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/ConcurrentRateLimiter.kt` | – | – | – | – | – | 27O,36O,70O,73O,84O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt` | – | 197,231 | 143,168,176,241,272 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/BubblePackageManager.kt` | – | 166,301,310,364 | – | 166,364 | – | 68O,149O,158O,333O,418O,487O,493O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/BubbleSettings.kt` | – | – | 20 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/BubbleSvgPolicy.kt` | – | – | 9,27,30,37,40 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/CustomTipPlaceholder.kt` | – | – | 14 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/PackageResource.kt` | – | – | 25,165,165 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/PackageSvgResourceResolver.kt` | – | – | 32 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/PreferencesDsCompat.kt` | – | – | 28,99,100,101,102,103,105 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/ReadBookConfig.kt` | – | – | 681,979 | 153 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/ReadStyleResolver.kt` | – | – | 24,25 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/SettingsWriter.kt` | – | – | 29,44,59 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/TagColorGenerator.kt` | – | – | 13,23,23,23,26,26,26 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/ThemeConfigStore.kt` | 108 | 168 | 42,42,45,45,143 | 127,168 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/ThemeImportExport.kt` | – | – | 59,89,119,120,122,125,127,129,131,132,134,135,136,137,139,141,143,145,147,222,231,232,349 | 252,255,350 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/ThemePackageManager.kt` | – | – | 147,148,150,152,153,154,155,156,157,158,159,160,162,164,166,167,168,323,324,325,326,327,328,329,330,331,332,333,334,336,337,338,339,340,436,437,439,441,442,443,444,445,446,447,448,449,451,452,453,454,455,525,526,600,609,624,694,710,806,961 | 121,125,317 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/coroutine/CompositeCoroutine.kt` | 34,46 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/CrashHandler.kt` | – | – | 115,116,127,128,129,130,131,132,137,138,141,142 | – | 152N | 175O,189E,223O,225O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/crypto/CryptoUtils.kt` | – | – | 15,16 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/DefaultData.kt` | – | 108,116,124 | – | 65,75,84,92,100,108,116,124 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/DirectLinkUpload.kt` | – | 78 | 82,86,91,95 | 78,87 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/DispatchersMonitor.kt` | – | – | 26 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/exoplayer/ExoPlayerHelper.kt` | – | – | 75,78,141 | 78 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/exoplayer/InputStreamDataSource.kt` | 28,55 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/FontLoader.kt` | – | – | 94 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/glide/LegadoDataUrlLoader.kt` | – | – | 28,35,36 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/glide/LegadoGlideModule.kt` | – | – | 22 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/glide/OkHttpStreamFetcher.kt` | 170,178,185,203 | – | 47,65,71,74 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/glide/progress/ProgressManager.kt` | – | – | 40,85,94 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/glide/progress/ProgressResponseBody.kt` | 28 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/BackstageWebView.kt` | 126,128,212,213,327,343 | – | 61,143,246,383 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/CookieManager.kt` | – | – | 138 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/CookieStore.kt` | – | – | 76,98,99,101,114 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt` | – | – | 33,204,212,213,214,215,216,216,217,217,235 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/LocalNetworkBlockedNotifier.kt` | – | – | 57 | – | – | 56O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt` | 180,273,281,357,421,550,551,566,665,1051,1094,1155 | – | 84,105,109,220,289,335,340,347,474,480,1051,1082,1137,1142,1146 | – | 1024U | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt` | 46 | – | 123,135,168,169,170 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/IntentData.kt` | – | – | 10,19,28 | – | – | 17O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/JsExtensions.kt` | – | – | 96,98,409,1047,1053,1054,1082,1083,1083 | 200 | 667D | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/LifecycleHelp.kt` | – | – | 39,53,60,87,87,122,122 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/LocalNetworkAccess.kt` | – | – | 77,78,78,79,79,80,80,81,81,97 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/AiCastAssignUseCase.kt` | – | – | 108,163,169,221,237,237,361,380,452,498,510,523,525,525,533,545,546,559,584,585,586,589,605,633 | 580,667 | – | 370O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/AiCastDialogStats.kt` | – | – | 27 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/AiCastPresetStore.kt` | – | – | 32,120,129,132,148,149,170,183,189,217,261,479,523,524,535,536,566,593,624,629 | 514 | – | 342O,567O,604O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/AiSceneAssignUseCase.kt` | – | – | 71,89,91,211,212,214,231,232 | 227 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/BgmPoolStore.kt` | – | – | 20,42,94,127,194,196,221,224,226,227 | – | – | 141O,310O,327O,358O,367O,385O,403O,412O,420O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/BgmPoolTransfer.kt` | – | – | 29,34,39,47,47,48,60,69,69,114,126,164,165,197,208,258,308,331,333,335,343,344,364,384 | 297,300 | – | 173O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/BgmSceneStore.kt` | – | – | 79,104,211 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/BookCastStore.kt` | – | – | 52,58,69,107,336,349 | – | – | 147O,194O,316O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAssignmentStore.kt` | – | – | 159,182,191,204,271,296,388 | – | – | 124O,241O,348O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAvatarCache.kt` | – | – | 32,58 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt` | – | – | 46,55,65,69,132 | 57 | – | 97O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastMemoryMirror.kt` | – | – | 77,77,86,91,103,106,109,110,115,117,137,139,140,140,144,147,148,168,188,210,211,225,317,405,434,458,487 | – | – | 171O,222O,354O,374O,413O,504O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastPoolModels.kt` | – | – | 15,41 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastProfileMirror.kt` | – | – | – | – | – | 39O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastRenderOptions.kt` | – | – | 17 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastSpeechOverlay.kt` | – | – | 35,79,117,156,225,225,226,276,276,277,309,310,316,317,317,317,328,367,386,386,387,387,396,423,423,424,424,425,425,426,429,433,439,441,441,444 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastSyntaxStore.kt` | – | – | 13,41 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastVoicePicker.kt` | – | – | 40,41,54 | – | – | 32O,68O,113O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastRuleStore.kt` | – | – | 18,72,74,79,93,96,132,144,150,174 | – | – | 119O,176O,190O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastSplitter.kt` | – | – | 11,38,129,129,130 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastTransfer.kt` | – | – | 20,23,32,32,87,135,136,170,172,191,192,197,199,220,263,265,267,282,283,313 | 154,157 | – | 113O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoiceAudition.kt` | – | – | 30,76 | 48 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoicePoolStore.kt` | – | – | 43,78,86,88,88,89,98,99,121,123,152,155,157,158,178,211,212,213,251,284,304,438,440,507,508,509 | – | – | 306O,310O,333O,365O,378O,409O,418O,430O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoicePoolTransfer.kt` | 451,453 | – | 147,150,154,164,165,177,209,212,214,228,229,280,321,434,434,531,554 | 136,254 | – | 104O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/effect/VoiceEffectAudio.kt` | – | – | 22,104,105 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/effect/VoiceEffectStore.kt` | – | – | 15,48,147,187,199,216,218 | 160 | – | 111O,116O,125O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/AlibabaCloudTtsProvider.kt` | – | – | 78 | 27,29,39,61 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/AwsPollyCloudTtsProvider.kt` | – | – | 37 | 39,41,43,67 | 142U,145U | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/AzureSpeechCloudTtsProvider.kt` | – | – | 21 | 24,27 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/CloudTtsAudioSynthesizer.kt` | – | – | 23,25,30,38,52,78 | 55,58 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/CloudTtsProvider.kt` | – | – | 35 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/GeminiCloudTtsProvider.kt` | – | – | – | 40,41,41,43,43,45,46,47,49,51,64 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/HttpTtsAudioSynthesizer.kt` | – | – | 33,69,107 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/HttpTtsEmotionMapper.kt` | – | – | – | 11 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/MimoCloudTtsProvider.kt` | – | – | – | 29,31,33,37,40,60 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/OpenAiCloudTtsProvider.kt` | – | – | – | 35,39 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt` | – | – | – | – | – | 131O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudBgmPlayer.kt` | – | – | 37,144,144 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudEffectPlayer.kt` | – | – | 14,19,30,40,73,94 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/VolcengineCloudTtsProvider.kt` | – | – | – | 37,37,38,39,43,44,51,64 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/resolve/LocalCharacterSpeakerResolver.kt` | – | – | 30,83,86,89,95 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/segment/AiSpeechAtomizer.kt` | – | – | 21,36,37,38 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/segment/RuleBasedSpeechSegmenter.kt` | – | – | 30,86,133,133,172,180,215 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/speech/HttpTtsCatalogExporter.kt` | – | – | 19 | 26 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/speech/HttpTtsCatalogParser.kt` | – | – | 71,92,137,146,159 | 27,42,127 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/ReplaceAnalyzer.kt` | – | 15 | – | 12,14,28,30 | – | 32O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/rhino/NativeBaseSource.kt` | – | – | 28 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/RuleComplete.kt` | – | – | 16,61,64 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/security/BiometricUnlockLauncher.kt` | – | – | 65 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/source/BookSourceExtensions.kt` | 45,49 | 86 | 29,34,54,59,59,61,100 | 86 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/source/RssSourceExtensions.kt` | 27,28,30,30 | – | 10 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/source/SourceHelp.kt` | – | – | 120,123,132,135,151 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/source/SourceVerificationHelp.kt` | – | – | 28 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/storage/Backup.kt` | 335,411 | – | 56,56,59,59,197,269,270,274,275,276,280,281,282 | – | 110D | 111O,122E,134O,154O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/storage/BackupConfig.kt` | – | – | 131,444,446,448,450,452,454,456,458,460,463,465,467,469,471,473,475,477,479 | 45,52,59,66 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/storage/BookRestorePlanner.kt` | – | – | 61,67,68,138 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt` | – | – | 276,277,279,329,332,334,334,334,353,355,356,356 | 123,126,164,166 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/storage/Restore.kt` | 100,100,104 | 656,667 | 325,365,621,622,623,624,625 | 311,656,667 | – | 112O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/storage/RestoreConfigNormalizer.kt` | – | – | 26,30,31,40,41,42,46,53 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/update/AppUpdateGitHub.kt` | 288,289 | 138 | 25,334,338,339,349 | 117,136,155,165,207,347 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/WebDavManager.kt` | – | – | 75,265,269 | 251 | – | 160O,225O,282O | – |
| `libraries/reader/app/src/main/java/io/legado/app/help/webView/WebJsExtensions.kt` | – | – | 49,54,59,91,94,95,96,97,98,99,204,207,248,256,283,322,322,323,323,324,324,325,325,326,326,327,327,348,355,362,369,376,383,390,397,404,411,418,425,432,439,446,453,458,466,482,487,495 | 228,282,289,296 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/AbsCallBack.kt` | 204,207,465,466,496 | – | 156,156,184,214,318,320,350,352,447,454,461 | – | – | 230O,335O | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetHelper.kt` | – | – | – | 52,56,61,67 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetInterceptor.kt` | 58 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetLoader.kt` | 135,223,292 | – | 181,186 | 111 | – | 120O,167E | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/NewCallBack.kt` | – | – | 29,31 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/dialogs/AndroidAlertBuilder.kt` | – | – | 110,119,120 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/icu4j/CharsetDetector.java` | – | – | 95,103,133,177,183,200,208,209,219,219,277,310,311,311,313,313,366,376,401,401,412,413,418,430,431,435,436,445,460,528,531,532,537,559,573,577,577,582 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/icu4j/CharsetMatch.java` | – | – | 91,91,230 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/icu4j/CharsetRecog_2022.java` | – | – | 33,33,33,42,45,45,52,52,65,65,98,98,126,126,143,143 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/icu4j/CharsetRecog_mbcs.java` | – | – | 49,162,186,246,384,421,518 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/icu4j/CharsetRecog_sbcs.java` | – | – | 32,33,40,40,52,55,59,63,67,71,75,79,83,109,117,163,184,184,207,212,216,216,229,240,257,257,261,261,267,267,273,276,283,319,319,322,330,338,347,356,365,374,383,392,402,436,471,471,474,482,490,498,530,572,592,634,654,696,717,759,785,807,849,870,877,930,937,990,997,1050,1082,1102,1119,1148,1169 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/icu4j/CharsetRecog_Unicode.java` | – | – | 62,67,67,95,100,100,121,128,174,175,175,176,176,188,189,189,190,190 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/icu4j/CharsetRecog_UTF8.java` | – | – | 29,35,35,35,41,64 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/decompress/HuffcdicDecompressor.kt` | – | – | 41,42,64,90,95,98,109 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/decompress/Lz77Decompressor.kt` | – | – | 15,19,19,24,26,27,30,37,37 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF6Book.kt` | 59,70 | – | 137 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF8Book.kt` | 32,60,203,268,269 | – | 65,66,72,73,74,95,96,126,239,239,239,240,240,241,241,242,242,253,253,254,254,255,255,268,269 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/MobiBook.kt` | 334 | – | 61,62,63,64,65,66,67,68,173,182,202,203,204,204,204,205,206,207,208,209,223,231,232,261,297,325,337,348,384,392 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/MobiReader.kt` | 79 | – | 32,79,88,91,94,140 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/PDBFile.kt` | – | – | 38,40 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/permission/Request.kt` | – | – | – | – | – | 17O | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/permission/RequestManager.kt` | – | – | – | – | – | 19E | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/prefs/ColorPreference.kt` | 80,86 | – | 173,182,191,192,202,323,323,356,367,411,411,420,422 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/prefs/EditTextPreferenceDialog.kt` | – | – | 16 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/prefs/IconListPreference.kt` | – | – | 69,168,202 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/prefs/ListPreferenceDialog.kt` | – | – | 16 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/prefs/MultiSelectListPreferenceDialog.kt` | – | – | 16 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/prefs/ThemeCardPreference.kt` | – | – | 33,75,76,77,78,79,80,81,83,83,84,142 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/theme/Selector.kt` | – | – | 442,443,444,445,446,447 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/theme/ThemeStore.kt` | – | – | – | – | – | 114O | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/theme/TintHelper.kt` | 450,460 | – | 473,478,479,479,480,481,481 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/Authorization.kt` | – | – | 26 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt` | – | – | 132,153,156,158,245 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeByJSonPath.kt` | – | – | 108,111,137,155,158 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeByJSoup.kt` | – | – | 67,111,114,181,184,218,223,290,291,314,316,317,318,319,331,333,339,340,374,388,396,424,464,484 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeByRegex.kt` | – | – | 10,17,31,44 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeByXPath.kt` | – | – | 61,75,78,116,119 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt` | 139,141,153,155,167,169 | 924 | 82,224,236,327,332,468,560,560,571,694,699,725,731,735,739,740,745,760,763,770,772,775,825,834,835,836,837,838,839,840,841,842,843,844,845,846,848 | 246,398,435,469,475 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeUrl.kt` | 524,628,639 | – | 138,153,188,188,222,223,224,262,294,381,382,383,384,385,386,387,388,389,390,391,392,393,394,395,396,499,581,628,665,714,742,747,783,807,807,816,845,852,859,860 | 246,248,708,979,986,994,995 | – | 458O,529E | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/CustomUrl.kt` | – | – | 29 | 16 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/QueryTTF.java` | – | – | 293,297,299,302,302,304,330,334,342,346,348,352,354,358,373,374,375,378,420,422,428,430,432,442,444,445,447,449,450,452,512,547,551,554,556,556,557,561,563,564,564,568,570,571,575,577,578,582,584,585,596,596,596,596,598,599,617,618,646,648,649,655,661,662,691,692,713,714,715,716,723,741,753,754,777,779,780,783,787,787,788,808,810,813,816,821,823,825,828,831,834,839,841,843,846,849,852,903,914,920,920,922,922,922,949,1004,1016,1026 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/RuleAnalyzer.kt` | – | – | 16,16,18,18,79,103,140,168,226,228,283,285 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/RuleData.kt` | – | – | 15 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/RuleDataInterface.kt` | – | – | 18,33 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/AudioPlay.kt` | – | – | 39,40,413 | – | – | 406O | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/BookCover.kt` | 76,106 | – | 74,87,247 | 247 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadQueue.kt` | – | – | 22,51,237,238,240 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadStateStore.kt` | – | – | 124,132 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt` | – | – | 71,92,105,283,289,415,462,530,540,556,566,592,672,676,717,735,746,783 | – | – | 259O | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt` | – | – | 84,182,332,360,360,370,383,617,660,706,777,778,849,850,855,856,874,881,901,902 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/Debug.kt` | – | – | 125,209,291,309 | – | 38D | 39O,65O,66E,71E,89O | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/ImageProvider.kt` | – | – | 35,36,93,106 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/LatestChapterTaskScheduler.kt` | – | – | 67,94 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt` | 42,45,248,254,272,370 | 124 | 171,227,280,284,286,304,312,335,355,373,374 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt` | 123,125,544,598,603,609 | 266,516 | 81,82,83,166,353,512,517,518,526,527,528 | 515 | – | 181O | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBookSemanticHtml.kt` | 66 | – | 32,33,50,87,101,154,155,200,216,273,274,275,285,288,331,436 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt` | 44,47,313,318,337 | 110 | 125,166,223,233,239,269,280 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt` | 37,40,95,162,199,202 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt` | 37,40,120,121,126,144,269,293,334,334,336,337,421,445,451 | – | 25,188,410 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TxtTocRuleSelector.kt` | – | – | 18 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt` | 21,24,77,80,93,107 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/ParagraphBubbleSource.kt` | – | – | 37,77,81,107,107,108,109,109 | 223 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt` | – | – | 42,111 | 68,129 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt` | 920,954,964,1479,1532,1535,1626 | – | 245,289,339,407,508,579,585,682,1643,1667,1672,1730,1913,2000,2009 | – | – | 191O,907O,951O,1842E,1843O,1904O | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/ReaderBookmarkState.kt` | – | – | 10,45 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/ReaderSession.kt` | – | – | 50,58,78 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/remote/RemoteBookWebDav.kt` | 80 | – | 27 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt` | 59 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserDefault.kt` | – | – | 125,132 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/SharedJsScope.kt` | – | – | 26,35,35 | 41,87 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/translation/TranslationManager.kt` | – | – | 39,76,96,112 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/VideoPlay.kt` | – | – | 58,84,85,272,283,401,411,596,602,609 | – | – | 402C,411C,532O,597C,603C,609C | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt` | 116 | – | 38,39,40,75,145,147,148,149,160,277,278,279,280,281,295 | – | – | 169O,171O | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt` | 134 | – | 41,42,91,113,175,240 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookInfo.kt` | 178 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookList.kt` | – | – | – | 299,303 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/webBook/RelatedBooks.kt` | – | – | 45 | 38 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/model/webBook/WebBook.kt` | – | 299,328 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/receiver/MediaButtonReceiver.kt` | – | – | 40 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt` | 135 | – | 104,105,142,155,217 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt` | – | – | 262,279,327,533,545,688,1061,1064,1099,1120,1443,2010,2012,2015,2016,2019,2019 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt` | – | – | 62,240,240,285,310,411,466,466,487,497,548 | – | – | 542O,567O,593O | – |
| `libraries/reader/app/src/main/java/io/legado/app/service/DownloadService.kt` | – | – | 72,110,147,197 | – | – | 276O | – |
| `libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt` | 134,137,138,510,512,552 | 315,487,951 | 148,149,225,262,265,372,394,434,627,646,702,733,786,808,814,842,1001,1002 | – | – | 789O,819E | – |
| `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt` | 1309,1505,1774,2129,2129 | 1515 | 129,130,131,132,181,444,446,488,490,543,663,690,853,1061,1297,1297,1297,1304,1309,1309,1505,1506,1551,1625,1625,1910,1988,1994,1998,2106 | 773,918 | – | 802O,1942E | – |
| `libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt` | – | – | 134 | – | – | 197O,241O | – |
| `libraries/reader/app/src/main/java/io/legado/app/service/TTSReadAloudService.kt` | – | – | 293,295,356,414,415,525,765,947,956 | 142,463,634 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/about/UpdateDialog.kt` | – | – | 24 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/ai/AiReasoningModeButton.kt` | – | – | 73 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatMessageParts.kt` | – | – | 27,27,28 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt` | – | – | – | – | 954D | 942O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatViewModel.kt` | – | – | 87,137,258,388,497,554 | 740 | – | 235O,626E,646O,672O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiReasoningCard.kt` | – | – | – | – | – | 101E,105E | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiThinkingStepsCard.kt` | – | – | 47 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/animation/DampedDragAnimation.kt` | – | – | – | – | – | 133O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/AddToBookshelfDialog.kt` | 136,137 | – | – | 117 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/BaseAssociationViewModel.kt` | – | 18,20 | – | 19,21 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/FileAssociationActivity.kt` | 77,251,266 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportDictRuleDialog.kt` | – | – | 76,139,141,153,159,163,180 | 179 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportDictRuleViewModel.kt` | – | 88,92 | 65 | 88,92 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportHttpTtsDialog.kt` | – | – | 80,143,145,158,164,168,185 | 184 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportHttpTtsViewModel.kt` | – | 95,102 | 38,70 | 95,102 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportReplaceRuleDialog.kt` | – | – | 84,181,202,208,224,230,234 | 180 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportReplaceRuleViewModel.kt` | – | 103,108 | 66 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportThemeDialog.kt` | – | – | 79,142,144,157,163,167 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportThemeViewModel.kt` | – | 82,87 | 60 | 82,87 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportTxtTocRuleDialog.kt` | – | – | 79,142,144,157,163,167 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/ImportTxtTocRuleViewModel.kt` | – | 88,92 | 65 | 88,92 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/OnLineImportViewModel.kt` | – | – | 21,21 | – | – | 80O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/VerificationCodeDialog.kt` | 111,124,150 | – | 35 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/audio/AudioPlayViewModel.kt` | – | 268 | 357,358,359 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/bookmark/AllBookmarkViewModel.kt` | – | 236 | – | 206,262,287 | 231D | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheListSort.kt` | – | – | 14 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageScreen.kt` | – | – | 375 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt` | – | – | 190,309,315,315,336,356,361,384,389,389,441,442,444,486,487,505,580,594,594,677,727,728,734,735,736,742,779 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/CacheMaintenanceScreen.kt` | – | – | 78 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/changecover/ChangeCoverViewModel.kt` | 128,167 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/changesource/ChangeBookSourceComposeViewModel.kt` | – | – | 110,160,275,279,376,387,402,479 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/changesource/ChangeChapterSourceViewModel.kt` | – | – | 119,330,362,400 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/changesource/ChangeSourceConfig.kt` | – | – | 9 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/changesource/ObservableSourceConfig.kt` | – | – | 61,65 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/explore/ExploreShowViewModel.kt` | – | – | 537,555 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt` | – | – | 308 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportViewModel.kt` | – | – | 128,128,130,131,168,185,210 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/import/remote/RemoteBookScreen.kt` | – | – | – | 490,556 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/import/remote/RemoteBookViewModel.kt` | – | – | 328 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoContract.kt` | – | – | 68 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoRouteScreen.kt` | 99 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoScreen.kt` | – | – | 543,544 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoViewModel.kt` | 1691 | – | 141,1901,1982 | 1903 | – | 780O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/edit/BookInfoEditScreen.kt` | 703,716 | – | 623,624,703 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/edit/BookInfoEditViewModel.kt` | – | 237 | – | – | – | 236O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/BookCharacterDetailScreen.kt` | – | – | 382,406 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/BookCharacterDetailViewModel.kt` | – | – | 145,146 | 273,285 | – | 177O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/BookCharacterListScreen.kt` | – | – | 136 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/BookCharacterListViewModel.kt` | – | – | 134 | 136 | – | 183O,227O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/BookCharacterNetworkViewModel.kt` | – | – | 201,232,279,281 | – | – | 157O,210O,260O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/BookEventDetailViewModel.kt` | – | – | – | – | – | 120O,134O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/BookEventListViewModel.kt` | – | – | 81 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/BookKnowledgeDetailScreen.kt` | – | – | 196 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/BookKnowledgeDetailViewModel.kt` | – | – | – | 199 | – | 137O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/CharacterAvatarImage.kt` | – | – | 103 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreen.kt` | – | – | 284,289,333,561,1081,1729 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt` | – | – | 63,407,410,411,416,606,645,701,707,751,818,916,1121 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaCoilTransformations.kt` | – | – | 20,20 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt` | – | – | 47,50,52 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderInteraction.kt` | – | – | 65,65,127,163,186,343 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderRouteScreen.kt` | – | – | 104,302 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt` | 603,2054 | – | 227,229,230,245,571,571,590,592,596,599,640,651,711,732,854,862,865,874,952,1126,1127,1129,1131,1133,1798,1854,1880,1903,2257,2258,2259,2260,2261,2262,2263,2264,2301,2302,2303,2304,2305,2461,2461 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderSheets.kt` | – | – | 377 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt` | – | – | 500,1332 | 1019,1043,1427,1429 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaSettingsPanel.kt` | – | – | 184,190,194 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaWebtoonRow.kt` | – | – | 89,128 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/config/SvgPathParser.kt` | – | – | 14,37,43,44,55,56,68,69,70,78,79,80,90,91,99,100,109,110,118,119,128,129,130,131,132,133,134,146,147,148,149,150,151,152,164,165,166,167,168,190,191,192,193,194,216,217,218,219,220,232,233,234,235,236,249,250,251,252,253,254,255,255,256,256,287,332 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/EyeProtection.kt` | – | – | 41,41,41,42,42,42,43,43,43 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/MarkingContract.kt` | – | – | 16 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/MarkingDelegate.kt` | – | – | – | 261 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/MarkingSelectionMenu.kt` | – | – | – | 168 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/pageestimate/PageEstimateCalibrationStore.kt` | – | – | 12,12 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/pageestimate/PageEstimateMetrics.kt` | – | – | – | – | – | 52O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/pageestimate/WholeBookPageCoordinator.kt` | – | – | 47,49,78,81,99,105,192,225,322,326,359 | – | – | 400O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/pageestimate/WholeBookPageIndex.kt` | – | – | 18,24,25,37,38,41,43,49,57,59,60,65,72,74,78,79,83,92,93,97,102,103,111,118 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAiDelegate.kt` | – | 539,958 | 314,1297,1297,1302,1303,1303 | – | – | 1200O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudCastDelegate.kt` | – | – | 102,459 | – | – | 346O,360E | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudDelegate.kt` | – | – | 47 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookContract.kt` | – | – | 523,1055,1114,1796 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt` | 1668 | – | 142,143,221,229,255,287,340,343,470,471,912,913,914,915,945,1021,1077,1335,1567,1568,1572,1587,1668,1731,1741,1751,1822,1829,2225,2945,2982,3028,3048,3234 | 2316 | – | 746O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt` | – | 375,414,418 | 58 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookmarkDelegate.kt` | – | – | 95 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookmarkNavigateDelegate.kt` | – | – | 183 | 202 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarFloating.kt` | – | – | 84,168 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarTitle.kt` | – | – | 902,903,956,967 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarTool.kt` | – | – | 556,563 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt` | – | – | 1139 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt` | – | – | 71,392,392,397,399,402,403 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookSearchBar.kt` | – | – | 24 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt` | – | – | 688,716,739,1139,2075,2404 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadButtonConfigDelegate.kt` | – | – | 18 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadConfigUpdateBus.kt` | – | – | 8,9 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadConfigUpdateDelegate.kt` | – | – | 470,486 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadContentEditDelegate.kt` | – | – | 23,75,128,176,194,194 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadContentProcessDelegate.kt` | – | – | – | 154,156 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadHighlightRuleDelegate.kt` | – | 250,252 | 182,220,306,307,330,330,350 | 250,252 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadingProgressSyncDelegate.kt` | – | – | 19 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadMenuActionDefs.kt` | – | – | 42,530 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadReplaceRuleDelegate.kt` | – | – | 88 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadStyleDelegate.kt` | – | – | 38 | – | – | 455O,495E,520O,542O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/SelectionMenuMotion.kt` | – | – | 15 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/AiTextCleanSheet.kt` | – | – | – | – | – | 177O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/AiTextRewriteSheet.kt` | – | – | – | – | – | 373O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/CastSheetCard.kt` | 92,98,103,114 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ChapterSummarySheet.kt` | – | – | – | – | – | 135O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ClickActionConfigSheet.kt` | – | – | 104,160 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/DownloadSheet.kt` | – | – | 105 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/FloatingBarIconConfigSheet.kt` | – | – | 141 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/HighlightRuleEditSheet.kt` | – | – | 985 | – | – | 266O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/MarkingSheet.kt` | – | – | – | 87,95,409 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/PhotoSheet.kt` | – | – | 56 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadAloudScreen.kt` | – | – | 194 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderBookSheet.kt` | – | – | 291,314,1027 | – | 1125D,1364D | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderMoreActionsSheet.kt` | – | – | 138,164,286 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/SystemMenuPage.kt` | – | – | – | 643 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TextProcessingSheet.kt` | – | – | 85,94,102,104,104 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TextSelectMenuConfigSheet.kt` | – | – | 90,91,115,116 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ThemeListContent.kt` | – | – | 163,211,701,706 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TypographyPage.kt` | – | – | 100,221,226 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TypographyTabs.kt` | – | – | 143,144,145 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/TextActionSelectionMenu.kt` | – | – | 252,252,256,257,658 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cache/TtsCacheScreen.kt` | – | – | 86,161 | – | 68D | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cache/TtsCacheViewModel.kt` | – | – | 95,154,154,154 | – | 222D,223D | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/BgmPoolContract.kt` | – | – | 160,176 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/BgmPoolScreen.kt` | – | – | 239,270 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/CastCapsuleStyleScreen.kt` | – | – | 131,154,201,226,259,505,505 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/CastPoolTree.kt` | – | – | 42,105,109,132,162,165,166,172,173 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/CastPoolWidgets.kt` | – | – | 159 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/MultiRoleRuleContract.kt` | – | – | 37,89,127,127 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/MultiRoleRuleViewModel.kt` | – | – | 116,332 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/RegexCastRuleContract.kt` | – | – | 17,52 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/RegexCastRuleViewModel.kt` | – | – | 383,384 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectScreen.kt` | – | – | 179,180 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectViewModel.kt` | – | – | – | – | – | 73O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/casting/BookVoiceCastingScreen.kt` | – | – | 203,424 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/casting/BookVoiceCastingViewModel.kt` | – | – | 116,127,141 | – | – | 231O,232O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/casting/CastBubbleSheet.kt` | – | – | – | 42 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cloudtts/CloudTtsContract.kt` | – | – | 221 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cloudtts/CloudTtsScreen.kt` | – | – | 226,1413 | 727 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cloudtts/CloudTtsViewModel.kt` | 954 | 1059,1065 | 1095,1095,1095,1115,1115,1132 | 391,396,852,858,1059,1065,1195 | – | 667O,702O,1187O,1220O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/morph/PlayerMorphFrames.kt` | – | – | 88 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/player/PlayerThemeOverride.kt` | – | – | 61,62 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/player/ReadAloudPlayerCoordinator.kt` | – | – | 461,501 | 585,592 | – | 419O,420O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readRecord/component/ReadRecordStats.kt` | – | – | 64,66 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readRecord/ReadRecordOverviewScreen.kt` | – | – | 217,500 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readRecord/ReadRecordScreen.kt` | – | – | 453,828,923 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readRecord/ReadRecordViewModel.kt` | – | – | 302,308,359,359 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt` | – | – | 520,559,801 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchViewModel.kt` | – | – | 1043,1047,1049,1055,1057,1058 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/searchContent/SearchContentResult.kt` | – | – | 8,10 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/searchContent/SearchContentScreen.kt` | – | – | 497 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/edit/BookSourceEditRoute.kt` | – | – | – | 47 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/edit/BookSourceEditScreen.kt` | – | – | 118,136,153 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/edit/BookSourceEditViewModel.kt` | – | 296,300 | 295,415,419,426 | 133,175,294,295,296,299,300 | – | 219O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt` | – | – | 599 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceViewModel.kt` | – | 499,543,553 | 141,179,230,710,718,718 | 543,545,553 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/rule/preview/TxtTocRulePreviewViewModel.kt` | – | – | 134,138,195,252 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/rule/TxtTocRuleViewModel.kt` | – | 157,158,207 | – | 157,158,207 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/TocScreen.kt` | – | – | 276,281,285 | – | 510D,523D | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/TocViewModel.kt` | – | – | 227,231,466,527,547,573,921,1046,1094 | 391 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/video/VideoPlayerScreen.kt` | – | – | 903,1348,1383,1391,1395,1471 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/video/VideoPlayerViewModel.kt` | – | – | 28 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/browser/WebViewModel.kt` | 103,103 | – | 80,93 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/browser/WebViewRouteScreen.kt` | 248 | – | 183 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/ai/AiConfigViewModel.kt` | – | – | 41,42,44,62,75 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/ai/AiModelEditViewModel.kt` | – | 147 | – | 177 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/ai/AiProviderEditScreen.kt` | – | – | 387,397 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/ai/AiProviderEditViewModel.kt` | – | 273,305 | – | 433,444 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/backupConfig/BackupConfig.kt` | – | – | 8 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/backupConfig/BackupConfigViewModel.kt` | – | – | 182,185,204,207,226,243,376,377,386,387,397,398,407,408 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/bookshelfConfig/BookshelfConfig.kt` | – | – | 8 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/bookshelfConfig/BookshelfManageScreenConfig.kt` | – | – | 11 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigViewModel.kt` | – | – | – | – | – | 139O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubblePreviewCache.kt` | – | – | 76,77 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/coverConfig/CoverConfig.kt` | – | – | 8 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/downloadCacheConfig/DownloadCacheConfig.kt` | – | – | 8 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/importBookConfig/ImportBookConfig.kt` | – | – | 8 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/DirectLinkUploadBottomSheet.kt` | – | 121 | – | 120 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/OtherConfig.kt` | – | – | 10,11,12 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/readConfig/ReadConfig.kt` | – | – | 25,26,27,28,29,30,31 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/readMangaConfig/ReadMangaConfig.kt` | – | – | 9 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeConfig/LabelColorManageSheet.kt` | – | – | 92,149,149,150,151,151,151,152 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeConfig/MainNavigationSettingsSheet.kt` | – | – | 154,155 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeConfig/ThemeConfig.kt` | – | – | 21,22,23,24 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeConfig/ThemeConfigViewModel.kt` | – | 490,494,562 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeManage/ThemeManageRouteScreen.kt` | – | – | – | – | – | 64O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeManage/ThemeManageViewModel.kt` | – | 110 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/dict/DictSheet.kt` | – | – | 305 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/dict/DictViewModel.kt` | – | – | 70 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/dict/rule/DictRuleViewModel.kt` | – | 134,135,213 | – | 134,135,213 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/file/FileManageActivity.kt` | 159,160,161 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/file/utils/FilePickerIcon.java` | – | – | 6,11,15,19,23,27,32,60,100,142,181 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/highlightTagRule/HighlightTagRuleViewModel.kt` | – | 140,141,216 | – | 140,141,216 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/login/SourceLoginJsExtensions.kt` | – | – | 36,41,45,50,51,73,78,97 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/login/SourceLoginSheets.kt` | – | – | 172,333 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/login/SourceLoginViewModel.kt` | 296 | – | 69,116,226,228 | 216 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookItem.kt` | – | – | 325,332,913 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfCoverPreloader.kt` | 80 | – | 281 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt` | – | – | 353,420,441,478,1033,1042,1129,1148 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt` | – | 1350,1360,1380,1392,1406 | 283,285,469,625,628 | 740 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/explore/ExploreScreen.kt` | – | – | 249,250 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/explore/ExploreViewModel.kt` | – | – | 195,236,236,245,248,251 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/home/HomeScreen.kt` | – | – | 681 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/HomepageModuleFeed.kt` | – | – | 114,139,289,382,383,461 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/HomepageModuleManageSheet.kt` | 135,449,466,501,508 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/HomepageViewModel.kt` | – | – | 160,205,237,239,240,243,245,256,328,333,368,432,433,467,470,529,548,585,601,623,676,677,837,838,1011,1121 | 86,149,324,535,689,1176 | – | 440O,457O,737O,777O,930O,991O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/manage/AddCustomModuleDialog.kt` | – | – | – | 64 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/manage/CustomSetAddModulesPage.kt` | – | – | 59,66 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/modules/ButtonGroupModule.kt` | – | – | 60,61,86 | 57 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/modules/GridRankingModule.kt` | – | – | 71 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/ListDetailSceneStrategy.kt` | – | – | 117,191,192,194,195,273,381,385 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt` | 617 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt` | 1299 | – | 263,267,1010,1027,1030,1031,1037,1043,1044,1158,1188,1325,1339,2151,2168 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavigator.kt` | – | – | 67,79,200,220 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavKey.kt` | – | – | 303,356 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavRouteTracker.kt` | – | – | 25,25,62,77 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/ModalOverlaySceneStrategy.kt` | – | – | 58,61,68,357 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/rss/RssViewModel.kt` | – | – | 213 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/replace/edit/ReplaceEditViewModel.kt` | – | – | – | 147 | – | 212O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleScreen.kt` | – | – | 341 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleViewModel.kt` | – | 294,295 | – | 480,482 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt` | – | – | 161,161,164 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt` | – | – | – | – | – | 26O,61O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt` | – | 70 | – | 69 | – | 38O,100O,111O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesViewModel.kt` | – | – | 49,50,51,52,53,54 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt` | 124,151 | – | 286 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssJsExtensions.kt` | – | – | 35,50,60,67,71,87,156 | 134 | – | 162O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadRouteScreen.kt` | – | – | 253 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadWebController.kt` | – | – | 435 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/edit/RssSourceEditScreen.kt` | – | – | 62,72,78,80 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/edit/RssSourceEditViewModel.kt` | – | – | 143 | 81,84,141 | – | 94C | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/manage/RssSourceViewModel.kt` | – | 245,246 | – | 245,246 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/subscription/RuleSubScreen.kt` | – | – | 283 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/tagGroupRule/TagGroupRuleViewModel.kt` | – | 133,134,221 | – | 133,134,221 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/theme/FadingEdge.kt` | – | – | 23,60,81,102 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/theme/LocalAppUiConfiguration.kt` | – | – | 9 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/theme/ReaderMistChrome.kt` | – | – | 37,37 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeComponents.kt` | – | – | 39 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeEngine.kt` | – | – | 100 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeResolver.kt` | – | – | 64,68,118 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/code/CodeView.kt` | 171,186,295 | – | 94,131,147,150,151,171,186,262,270,299,327 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/alert/MarkdownDialog.kt` | – | – | 16 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/book/SearchBookPreviewSheet.kt` | – | – | – | – | 129D | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/MediumAnimatedButton.kt` | 30,30 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/MediumToggleButton.kt` | 53,53 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/SmallAnimatedButton.kt` | 36,36 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/SmallToggleButton.kt` | 56,56 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/card/HighlightTagRow.kt` | – | – | 31 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/card/InfoCard.kt` | – | – | 75 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/CastFieldStack.kt` | – | – | 83,183,301,311,510 | – | – | 127O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/conflict/BookshelfConflictSheet.kt` | – | – | 72,73,74 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/effect/BgEffectBackground.kt` | – | – | 48 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/effect/BgEffectConfig.kt` | – | – | 29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/effect/BgEffectPainter.kt` | – | – | 59,59,60,61,77,78,81,82,99,99,99,99,150,151,152,153,157,158,159,160 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/effect/OS3BgFrag.kt` | – | – | 8,9,10,64,66,67 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/explore/ExploreKindItemState.kt` | – | – | 59 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/explore/ExploreKindLayout.kt` | – | – | 46,53,57 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/explore/ExploreKindMultiTypeItem.kt` | – | – | 236,278,317 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/heatmap/HeatmapCalendarComponents.kt` | – | – | 219,224 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/heatmap/RememberDateUtil.kt` | – | – | 10,90,93,132 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/image/cover/CoilBookCover.kt` | – | – | 80,83,92,103,472,489 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/image/cover/CoverImageRequest.kt` | – | – | 29,30,32,33 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/image/cover/CoverMemoryKey.kt` | – | – | 8 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/image/sourceIcon/SourceIcon.kt` | – | – | 65,66 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/importComponents/ImportComponents.kt` | 161 | – | – | 397,417 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/JsonConfigEditor.kt` | – | – | 54 | 46,123 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/JsonRawEditor.kt` | – | – | – | 47,57 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/lazylist/VerticalFastScroller.kt` | – | – | 63,293,293 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/pager/PagerHeight.kt` | – | – | 51,52 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/AnimatedPlayPauseButton.kt` | – | – | 138,139,141,142 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/PlayerBackground.kt` | – | – | 109,109,110,110,111,111,117,117,117,117,118,118,118,118,119,119,119,119,120,120,120,120 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/privacy/PrivateAppStartGate.kt` | – | – | – | – | – | 97O,104E | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/privacy/PrivateCoverBlurTransformation.kt` | – | – | 67,73,87,93 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/privacy/PrivateDotMatrix.kt` | – | – | 27,30 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/privacy/PrivateListMasking.kt` | – | – | 49,64,91 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/privacy/PrivateReadGate.kt` | – | – | 37 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/reader/ReaderMenuGlass.kt` | 49 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/reader/ScrollFabButtons.kt` | – | – | 50 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/ReorderableConfigList.kt` | – | – | 96,254,254 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/settingItem/CompactSettingItems.kt` | – | – | 75,93,95,98 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/settingItem/ListSettingItem.kt` | – | – | 71,94 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/settingItem/TinySettingItems.kt` | – | – | 286 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/SplicedColumnGroup.kt` | – | – | 90,91,128,160 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt` | – | – | 65,69,148 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/PagerTabSync.kt` | – | – | 16 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/AnimatedText.kt` | – | – | 51 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/HtmlContent.kt` | – | – | 112,206,349,349,349,357,358,359,360,432,580,580,611,629,635 | 432 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/MarkdownBlock.kt` | – | – | 864,865,885,887 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/VoiceAuditionButton.kt` | – | – | 52,52,53,251 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/BottomWebViewDialog.kt` | – | 420,653 | 147,522,589,598,620,671,690 | 420,653 | – | 616O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/CodeDialog.kt` | – | – | 48 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/PhotoDialog.kt` | – | – | 58 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/image/CoverImageView.kt` | – | – | 58,61 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/image/PhotoView.kt` | 803 | – | 247,369,459,460,510,511,582,588,591,872,872,872,872,873,896,897,898,899,917,918,923,924,925,926,929,929,930,930,990,991,1029,1210,1211,1220 | – | – | 285E,1015O | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/recycler/DragSelectTouchHelper.kt` | 201,702,703,721,723 | – | 808,820 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/recycler/ItemTouchCallback.kt` | 59 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/recycler/scroller/FastScroller.kt` | 177,186,231,248,265,311,332,495 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/recycler/scroller/FastScrollRecyclerView.kt` | – | – | 56,56 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/recycler/ViewPager2Container.kt` | 37,39,54,56,73,92 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/SearchView.kt` | 44,45,47,61,62,92 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/seekbar/VerticalSeekBar.kt` | 271 | – | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/text/ScrollMultiAutoCompleteTextView.kt` | – | – | 80 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/text/ScrollTextView.kt` | – | – | 79 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt` | 376,414,755 | – | 52,55,123,262,481,487,530,551,578,587,661,677,687,696,707 | 177,216 | – | 488E,570O,694O,705O | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/AlphanumComparator.kt` | – | – | 25,25,32,32,53,58,67 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/AnimationExtensions.kt` | – | – | 11 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ArchiveUtils.kt` | – | 64,82 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt` | – | – | 53,96,127,155 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ByteArrayExtensions.kt` | – | – | 15,15,16,18,18,36,36,37,39,39,42 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ChineseUtils.kt` | – | – | 35 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/CollectionExtensions.kt` | – | – | 6 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ColorUtils.kt` | – | – | 34,99,99,100,100,113,113,114,114,115,115 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/compress/ZipUtils.kt` | 73,240,290 | – | 396 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ConflateLiveData.kt` | – | – | – | – | – | 26E,32O | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt` | – | – | 67,70 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ConvertExtensions.kt` | 73 | – | 20,39,93 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/CustomExportUtils.kt` | – | – | 10 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/DrawableUtils.kt` | – | – | 32,33 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/EncodingDetect.kt` | 28 | – | 88 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/EventBusExtensions.kt` | – | – | 13 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/FileDocExtensions.kt` | 31,59,90,93,98,100,104,108,209,278,279,282,292,293,296,323,325,332,334,342,368 | 347 | 153 | – | – | 423O | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/FileExtensions.kt` | – | – | – | – | – | 75O | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/FileUtils.kt` | – | – | 29 | – | 659L | 366E | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/FragmentExtensions.kt` | – | – | 26 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/GsonExtensions.kt` | – | – | 201 | 61,66,70,76,82,88,92,99 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/HtmlFormatter.kt` | 178 | – | 14,16,16,17,22,25,28,32,34,35,43,43,43,43,43,43,43,43,43,64,66,70,144,172,178,178 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ImageSaveUtils.kt` | – | – | 34 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/InfoMap.kt` | – | – | 16,43 | 17 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/IntentExtensions.kt` | – | – | – | 15,20 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/JsoupExtensions.kt` | 67 | – | 76 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/JsURL.kt` | – | – | 35,35,35 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/LogUtils.kt` | – | – | 31 | – | 28N,110N | 66C | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/MapExtensions.kt` | – | – | 12 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/NetworkUtils.kt` | – | – | 21,21,21,21,21,21,21,21,23,23,23,23,23,23,23,23,108,109,115,116,134,135,141,142,226,239,285 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/PaintExtensions.kt` | – | – | 21,31,32,37,38 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/PreferencesExtensions.kt` | – | – | 29,34 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/QRCodeUtils.kt` | 99,145,457,464 | – | 54,56,58,89,90,92,406,406 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/RealPathUtil.kt` | 126,136 | – | 37,39,52,68,75,77,98,100 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/RegexDeadlineSequence.kt` | – | – | 8,25 | – | – | 16T,22T | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/RegexExtensions.kt` | – | – | 64,65,66,79,79 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/Snackbars.kt` | – | – | 10,22,34,46,58,70,82,97,112,127,142,157 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/StringExtensions.kt` | – | – | 146,153,154,165 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/StringUtils.kt` | 190,198,222,223 | – | 40,40,45,45,47,48,49,50,51,52,53,72,142,145,149,152,154,154,165,168,172,173,173,190,190,190,198,198,222,222,223,223,303,303,306,306,330 | – | 61D,81N,94N,111D | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/SvgUtils.kt` | – | – | 39 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/TextProjectionExtensions.kt` | – | – | 19,25,30,31,32,33,41,41 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/TimeUtils.kt` | – | – | – | – | – | 6O,8E | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ToastUtils.kt` | – | – | 19 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ToolbarUtils.kt` | – | – | 25 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/UriExtensions.kt` | 89,126,230,256,282,313 | 343,348 | – | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/UrlUtil.kt` | – | – | 17,119,119 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/Utf8BomUtils.kt` | – | – | 10,10,11,11,12,12,21,21,22,22,23,23,34,34,35,35,36,36 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/UuidExtensions.kt` | – | – | 8,8,9,9 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/viewbindingdelegate/ActivityViewBindings.kt` | – | – | 10,10 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/viewbindingdelegate/FragmentViewBindings.kt` | – | – | 19,19,27,27,29,30,30,41,41,43 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ViewExtensions.kt` | – | – | 57,112,198,208,209 | – | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/web/KtorServer.kt` | 97 | – | – | – | – | 68C | – |
| `libraries/reader/app/src/main/java/io/legado/app/web/socket/BookSearchWebSocket.kt` | – | – | 34,34,36,36,39,39,59 | 57 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/web/socket/BookSourceDebugWebSocket.kt` | – | – | 32,33 | 30 | – | – | – |
| `libraries/reader/app/src/main/java/io/legado/app/web/socket/RssSourceDebugWebSocket.kt` | – | – | 32 | 30 | – | – | – |
| `libraries/reader/app/src/testComic/java/io/legado/app/data/repository/manga/translation/MangaInpaintPixelsTest.kt` | – | – | 24,28,28,28,41,41,41,45,45,46,53,56 | 62 | – | – | – |
| `libraries/reader/app/src/testComic/java/io/legado/app/data/repository/manga/translation/MangaOcrCropTest.kt` | – | – | 12,18,18,31,31,31,31,32,32,32,33,33,44,45,54,55,56,57 | – | – | – | – |
| `libraries/reader/app/src/testComic/java/io/legado/app/data/repository/manga/translation/MangaPaddleDbPostprocessorTest.kt` | – | – | 15,15,31,31,46,46,47,47 | – | – | – | – |

**reader/book · 36 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/reader/modules/book/src/main/java/me/ag2s/base/PfdHelper.java` | – | – | 21,21,48,57,60,64,68,72 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/browsersupport/NavigationHistory.java` | – | – | 113,146,197 | – | – | 183E,190O | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/browsersupport/Navigator.java` | – | – | 46 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/Date.java` | – | – | – | – | 64U,74U | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/Guide.java` | – | – | 49,75 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/Identifier.java` | – | – | 71 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/LazyResource.java` | – | – | 84,92,99 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/MediaType.java` | – | – | 25,29 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/MediaTypes.java` | – | – | 17,29,60,60,100 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/Metadata.java` | – | – | 235 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/Relator.java` | – | – | 62,77,224,449,449,529,854,969,994,1064,1079 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/Resource.java` | – | – | 32,42,54,68,115,119,134,144,165,169,187 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/Resources.java` | – | – | 83,148,322,329,332,392 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/Spine.java` | – | – | 71,88,174 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/TableOfContents.java` | – | – | 66,91,103,125,138,146,149,156,165,167,175,183 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/epub/EpubWriter.java` | – | – | 170,177 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/epub/PackageDocumentReader.java` | – | – | 49,49,329 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/CollectionUtil.java` | – | – | 60 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/commons/io/BOMInputStream.java` | – | – | 97,202,203,206,208,248,277,277,301,310,316,326,333 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/commons/io/ByteOrderMark.java` | – | – | 75,95,124,132,133,133,135,135,157,157,197 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/commons/io/ProxyInputStream.java` | – | – | 37,37,76,83,96,105,197 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/commons/io/XmlStreamReader.java` | – | – | 96,96,105,105,406,415,681,708,723,723,805,805,805,808,808,808,811,811,811,811,811,814,814,814,814,814,817,817,817,817,817 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/IOUtil.java` | – | – | 42,42,55,58,62,65,74,77,80,99,166,441,481,509,550,568,599,622,653,726,751,847,858,880,948,948 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/NoCloseWriter.java` | – | – | 33 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/ResourceUtil.java` | – | – | 38,39,42,80,131,132 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/StringUtil.java` | – | – | 29,32,47,76,180,184 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/URLEncodeUtil.java` | – | – | 29,33,45,47,69,86,86,90,93,100 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/zip/AndroidZipEntry.java` | – | – | 34,136,137,138,139,140,141,275,287,288,289,290,293,295,296,297,298,315,345 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/zip/AndroidZipFile.java` | – | – | 123,125,125,128,130,130,143,145,145,146,146,149,151,151,152,152,164,165,165,176,177,177,178,178,198,198,222,222,242,254,254,332,341,341,385,466 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/domain/UmdChapters.java` | – | – | 26,30,38,47,50,51,52,53,57,57,69,87,102,108,115,122,124,124,133,143,145,169,175,185 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/domain/UmdCover.java` | – | – | 31,36,81,89,93 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/domain/UmdHeader.java` | – | – | 79 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/tool/StreamReader.java` | – | – | 43,43,46,51,51,54,57,65,65,76,76,83,83,86,86,91,91,94,94,99,99,102,102,103,103,108,108,111,111,112,112,121,121,127,127 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/tool/UmdUtils.java` | – | – | 24,27,29,38,40,43,52,54,57,62,72,74,75,78,78,85,85,96,104,119,123,123,125 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/tool/WrapOutputStream.java` | – | – | 50,55 | – | – | – | – |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java` | – | – | 81,104,208 | – | – | – | – |

**reader/rhino · 16 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/reader/modules/rhino/src/main/java/com/script/AbstractScriptEngine.kt` | – | – | 54 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/ClassNameMatcher.kt` | – | – | 12,34,35 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/ExternalScriptable.kt` | 162 | – | 163,219 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/JavaAdapter.kt` | – | – | 69,83 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/JSAdapter.kt` | – | – | 86,95,190,190,203,203,253 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/ProtectedNativeJavaClass.kt` | – | – | 25,29 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/ReaderSystemProperties.kt` | – | – | 27,30,31 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/ReadOnlyJavaObject.kt` | – | – | 27 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/RhinoCompiledScript.kt` | – | – | 58 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/RhinoContextLocal.kt` | – | – | 18 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/RhinoScriptEngine.kt` | – | – | 94,102,135,279,299,299,428 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/RhinoTopLevel.kt` | – | – | 70,86,104,105 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/rhino/RhinoWrapFactory.kt` | – | – | 86 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/ScriptException.kt` | 44 | – | – | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/SimpleBindings.kt` | – | – | 34 | – | – | – | – |
| `libraries/reader/modules/rhino/src/main/java/com/script/SimpleScriptContext.kt` | – | – | 52,56,77 | – | – | – | – |

**runtime/anima · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/anima/AnimaModelTransferService.kt` | – | – | 36 | – | – | – | – |

**runtime/api · 124 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/ChatRuntimeHolder.kt` | – | – | 118,121,133,157 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt` | – | – | 44,85,286,298 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationRoundManager.kt` | – | – | 42,49,60,88,95,102,102,117,125,137 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt` | – | – | 98,348,896,897,898,943,945,1077,1084,1092,1178,1202 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt` | – | – | 41,240,241,424,441,442,547,578,583,600,601,670 | – | – | 499O,546O,698E | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt` | – | – | 186,205,219,236,245 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/SubtaskExecutionState.kt` | – | – | 127,138,142,147,147 | 80,83,85,105,111 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt` | – | – | 85,227,296,376,624,625,688,690,710,722,722,726,726,731,731,1034,1040,1050,1060,1068,1069,1237,1252,1806 | 296,303,371,1754,1762,1776 | – | 1580O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublication.kt` | – | – | 37,38,40 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt` | – | – | 186,196,231 | – | – | 65O,92O,111E,125E,173E,184O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt` | – | – | 311,316,477,586,596,666,672,674,948,951,954,957,987,1042 | 304,308,943,965,970,971,984 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt` | – | – | – | – | 64D | 65O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AccountInferenceProfile.kt` | – | – | 16 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt` | – | – | 402,471 | 400 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AnthropicContentBlockReplay.kt` | – | – | 319,327,379 | 42,49,90,92,100,116,132,168,176,284,309,391,420,422 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyPoolAvailabilityTester.kt` | – | 205 | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProvider.kt` | – | – | 95 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt` | – | – | 164 | 77 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatToolCallAccumulator.kt` | – | – | – | 15,32,41,63,67,68 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekAnthropicReasoningCompiler.kt` | – | – | – | 7,8 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekModelContract.kt` | – | – | – | 11 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepseekProvider.kt` | 284 | – | 258 | 77,83,122,123,197,206,246,257,277,300,320,331,354,421,431,443,453,463 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchBindingResolver.kt` | – | – | 11,34,64,94 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidence.kt` | – | – | 150,156,186 | 70 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchGateway.kt` | – | – | 229,262,356 | 325 | – | – | 35 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchHttpFailurePolicy.kt` | – | – | – | 17 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchMainModelProjection.kt` | – | – | – | 38,50,53,68,73,79 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchModels.kt` | – | – | – | 144,167,194,205,208,275,280 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchRequestCompiler.kt` | – | – | – | 12 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt` | – | – | 25,32 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchToolPkgBridge.kt` | – | – | 239,252,285 | 85,337,353,486,536,543,561,565,575 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DoubaoAIProvider.kt` | – | – | – | 56,60 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiContentPartReplay.kt` | – | – | – | 24,35,36,72,84,109,113,113,135,158,192,199,215 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt` | 758 | – | 354,418,419,423,424,474,475,478,729,1165,1166,1177,1178,1185,1666,1875 | 170,176,205,254,255,256,264,269,276,277,421,429,484,486,515,518,552,556,557,579,590,599,612,638,639,644,650,663,665,714,715,715,756,762,901,920,923,1138,1365,1368,1374,1383,1384,1407,1445,1446,1570,1619,1753,1760,1762,1764,1784,1805,1850 | – | 994O,1140O,1252O,1257E | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiReasoningCompiler.kt` | – | – | 54,67 | 39 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiToolHistoryProtocol.kt` | – | – | 91 | 123 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/KimiProvider.kt` | 218 | – | – | 60,69,73,82,88,108,109,162,166,196,214,233,251,262,287,346,357,375,385,395 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/LlmLogPrivacy.kt` | – | – | 107,199 | 139,163 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/LlmRetryPolicy.kt` | – | – | – | – | – | 25O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaCapabilityProbe.kt` | – | – | 72,86 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkScanner.kt` | – | – | 16,25,36,45,49,49,58,64,64,65,72,72 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MistralProvider.kt` | – | – | 46,47,51,52 | 41,48,58,61 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt` | – | – | 389,394,400,404,486,489,502,505,830,835,840,845,851,858,864,869,874,879,888,893,898,902,917,920 | 213,238,560,564,570,573,908,909 | – | 288O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelCapabilityProfile.kt` | – | – | 251,302,426 | 256,262,263 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt` | – | – | 156,157,201,421 | 557,563,567,616,618,619,629,655,659,663,673,697,699,705 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/NvidiaAIProvider.kt` | – | – | 111 | 70,73 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchAdmissionController.kt` | – | – | – | – | – | – | 27 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchAnswerNormalizer.kt` | – | – | 27,28,35,35,35,36,45,58,59,76,82,83,89 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchBindingResolver.kt` | – | – | 124,150,169,173,177,211,218,239 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchCompatibilityProbe.kt` | – | – | – | – | – | 45O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchCompatibilityRepository.kt` | – | – | – | 122,129,132,143,146,171,175,188 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt` | – | – | 287,305 | 123 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchGateway.kt` | – | – | 73,87,143 | 239 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchHttpFailurePolicy.kt` | – | – | 18 | 37 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchMainModelProjection.kt` | – | – | – | 39,61,64,74,77,100,106 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchModels.kt` | – | – | – | 188,402,406,451,495,498,499,502,504,505,507,520,535,555,575,590,605,652,667,671,675,679,683 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchPolicy.kt` | – | – | 13 | 398,424,450 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchReadiness.kt` | – | – | 117,136,182 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchRequestCompiler.kt` | – | – | – | 33,43,45,48,72,77,79,83,85,92,94,99 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt` | – | – | 235,260,286,599,601,604,741,743,748 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchUrlIdentity.kt` | – | – | 99,103,104,107,107,113,114,169,224 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIModelRequestConstraints.kt` | – | – | 21,29 | 26,36 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIPromptCachePolicy.kt` | – | – | – | 11,35,35,43 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesExecutionPersistence.kt` | – | – | – | – | – | 32O,41O,46O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesProvider.kt` | – | – | 248 | 152,152,163,164,168,177,203,238,246,278,324,331,424,428,429,442,449 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesStreamState.kt` | – | – | – | 41,74,100,108 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesTerminalSnapshot.kt` | – | – | 42,44 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesToolSearchCompiler.kt` | – | – | – | 16,18 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIUsageObservation.kt` | – | – | – | 16 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenRouterProvider.kt` | – | – | 155,183,186 | 71,113 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderStreamSessionGate.kt` | – | – | 125 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderToolCallIdentityContract.kt` | – | – | – | 67 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderToolHistoryProtocol.kt` | – | – | 20 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/QwenAIProvider.kt` | – | – | 143 | 68 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimiterRegistry.kt` | 17 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestConcurrencyRegistry.kt` | 26 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestThinkingQualityOverride.kt` | – | – | 20 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ResponsesToolCallAccumulator.kt` | – | – | 50,50,87,89,93,95 | 45,66,72,73 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ServerSentEventReader.kt` | – | – | 85,103,137,146,146,147 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/StructuredToolCallBridge.kt` | – | – | 347,350,653,654,659,660,680,690,725,778,781 | 39,187,189,208,226,246,270,281,302,348,364,379,394,396,413,417,418,433,466,530,537,558,565,585,627,630,643,657,701,704,729,746,747,752,760 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt` | – | – | 400 | 225,226,229,299,302,350,431,448,451,453,460,463,465,724,725,731 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgOpenAIWebSearchBridge.kt` | – | – | 251,264,297 | 99,367,383,600,650,663,702,724,728,744,798 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt` | – | – | 412,413,492,493,494,507,508,509,510,513,514,515,516,517,518,519,520,529,530,531,532,559 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt` | – | – | 52,53,54,177,193 | 44,44,45,45,52,152,166,184,190,217,223,224,224 | – | 99C,107C | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrProtocol.kt` | – | – | 52,68 | 10,46 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/OfficialHttpSttClient.kt` | – | – | 79,81,86,93 | 41,42,42,43,44,48,48,76,84,85,86,89,91,93 | – | 19O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/OfficialStreamingSttClient.kt` | – | – | 84,85,92,170,184,187,204,208,211,223 | 66,85,101,104,104,126,129,130,131,144,144,171,175,179,182,182,184,234 | 158U | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/OfficialSttPresets.kt` | – | – | 36,72 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/OnnxSileroVad.kt` | – | – | 98,104,173,227,236,246,254,262,266,269,273,276,286 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt` | – | – | 428,429,508,509,510,523,524,525,526,529,530,531,532,533,534,535,536,545,546,547,548,575 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/PersonalWakeEnrollment.kt` | – | – | 71,86,86 | – | – | 54O,58O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/PersonalWakeFeatureExtractor.kt` | – | – | 51,54,54,56,74,74,74,74,75,75,75,75,76,76,76,76,86,86,86,96,103,105,105,110,110,122,125,127,127,129,129,143,143,152,155,156,158,158,158,158,167,171,171,176,176,181,181,181,181,192,193,208,214,215,233,233,245,246,258,258,269,269,277,277,277,277,277,293,294,294,295,296,297,297,298,312,313,314,314,315,315,317,318,319,320,343,346,348,354,355,356,361,361,364,364,386 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/PersonalWakeListener.kt` | – | – | 120,182,182,230,230,321,337,337,337,339,350,350,356,356,357,357,357,357,357,357,358,358,363,363,374,375,392 | – | – | 397O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaMnnSpeechProvider.kt` | 540 | – | 278,321,409 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSpeechProvider.kt` | – | – | 239,290,359,525,525 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt` | – | – | 204,294,582,600,615 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechAudioInput.kt` | – | – | 76,85,86,87 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechHttpTranscription.kt` | – | – | 50,55 | 48,53,53,54,54,54 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechPrerollStore.kt` | – | – | – | – | – | 49O,82O,106O,115O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechServiceFactory.kt` | – | – | 193 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechVoiceCallAudioPolicy.kt` | – | – | 23 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/AccessibilityVoiceProvider.kt` | – | – | 40,102,158,218,237,258 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/BoundedSpeechPrefetch.kt` | – | – | 15 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/DoubaoVoiceProvider.kt` | – | – | 57,58,78,79 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/DoubaoWebVoiceProvider.kt` | – | – | 85 | 77,78,81,81,83,108,108,121 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/HttpVoiceProvider.kt` | – | – | 281,293,448,569,570,806,838,849,860,868,873,874,890,968,1012,1026,1026 | 752,785 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/MimoVoiceProvider.kt` | – | – | 43,90,92,125,127 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/MiniMaxVoiceProvider.kt` | – | – | 82,84,117,119 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialTtsAudioStream.kt` | – | – | 15,17,20,21,22,22,23 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialTtsPresets.kt` | – | – | 65,77,86 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialVoiceProvider.kt` | – | – | 138,142,143,233,234,236,236,237,238,238 | 137,139,200,232 | 216U | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt` | – | – | 143,144 | 218,379,383,388,389,401,405,406,409,412,413,427 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedSpeechService.kt` | – | – | 12,26 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt` | – | – | 96,222,240 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt` | – | – | 57,68,106,137,140,154,155,155,156,156,157,158,158,335,336,341,345,375 | 162,179,201,213,216,225,288,293,301,392,392 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt` | – | – | 27,27,52,55 | 71,74 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt` | 383,399 | – | 74,76,76,254,269,435,456,456,457,457,458,458,463,463,464,464,469,469,470,470,475,475,475,476,476 | – | – | 499O | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayPreferences.kt` | – | – | 43,44,45,47,48,49,60,61,62,64,65,66,69,70,71,75,76,77 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt` | – | – | 139,159,166,168,174,177,189 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsAudioFiles.kt` | – | – | 22,22,24,49,50,50 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsDocumentInput.kt` | – | – | 86,86,87,87 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/VitsVoiceProvider.kt` | – | – | 119,133,146,168,215,235,313,337,345,357,385,412,424,439,449,453,459,854,917,921,970,994,1005,1019,1042,1076,1078,1094,1109,1117,1208,1219,1240,1268,1273,1277,1283,1289,1295 | 761,793 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceListFetcher.kt` | – | – | 71,138,140,145 | 104 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt` | – | – | 142 | – | – | – | – |

**runtime/application · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/application/ActivityLifecycleIntegration.kt` | – | – | – | – | – | 145O | – |

**runtime/avatar · 15 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/common/factory/AvatarControllerFactory.kt` | – | – | 8,18 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/common/factory/AvatarModelFactory.kt` | – | – | 7,20,35,45,61 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/common/state/AvatarMoodType.kt` | – | – | 62 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/common/view/AvatarView.kt` | – | – | 16 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/control/DragonBonesAvatarController.kt` | – | – | 17,18,116,129,138,167,178,193,213,217 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/model/DragonBonesAvatarModel.kt` | – | – | 9,10,39,40 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarModelFactoryImpl.kt` | – | – | 45,47,48,49,115,148,149,150,151,152,172,175,202,205,232,233,234,235,259,260,261,262,283,284,285,286,324,333,371 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/control/FbxAvatarController.kt` | – | – | 121,126,150,151,152,154,159,164,169,196,203,214 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/control/GltfAvatarController.kt` | – | – | 122,128,151,152,153,155,160,165,170,196,203,214 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt` | – | – | 293,476,761,762,763,764,770,771,772,773,1006,1034,1035,1036,1037,1038,1039,1040,1041,1047,1048,1049,1055,1056,1057,1058,1059,1060,1061,1062,1068,1069,1070,1071,1072,1073,1074,1075,1076,1077,1078,1079,1106,1110,1119,1144,1155,1181,1260,1347,1374,1375,1401,1505,1505,1507,1613 | 452,661,662,688,697,704,707,719,723,769,782 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/control/MmdAvatarController.kt` | – | – | 120,121,122,124,129,134,140,145,171,176,185 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/control/Mp4AvatarController.kt` | – | – | 125,126,127,161,172,187 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/model/Mp4AvatarModel.kt` | – | – | 38 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/control/WebPAvatarController.kt` | – | – | 15,97,98,99,133,144,159,192,196 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/model/WebPAvatarModel.kt` | – | – | 8,52 | – | – | – | – |

**runtime/browser · 63 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkArchiveIO.java` | – | – | 44,71,71,88,92 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkFolderIndex.java` | – | – | 75,77,91,100,102,112,125,130,133,138,141,149,159,162,171,176 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkMergePlan.java` | – | – | 99,100,119,138 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserAdBlockCompiledCache.kt` | – | – | 771,774,798,841,844,850,851,855,860,868,868 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserAdBlockPolicy.kt` | – | – | 1213,1218,1389,1707,1714,1726,1739,1742,1804,2126,2131,2133 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserAdBlockStore.kt` | 2491 | – | 343,974,1126,1197,1217,1468,1510,1528,1926,2019 | 1861,1906,1907,1909,1968,2048,2123,2129,2138,2221,2228,2231,2234,2245,2248,2260,2263,2603 | – | 379O,455O,805O,1579O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserClickTargetValidation.kt` | – | – | 99 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserCredentialSupport.kt` | – | – | 167,171,205,210,222,281,298,323,323,342,357,412 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDiagnosticModels.kt` | – | – | 85,203,205,315,378,444,449,449,449,449,452,452,452 | – | 184U | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDisplaySettingsSupport.kt` | – | – | 27,190,196,205,214,228,231,244,246,279,286 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadDrawerPolicy.kt` | – | – | 163,320 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadFileNamePolicy.kt` | – | – | 45,52,53,54,55,59,60,60,74,77,78,79,82 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadFiles.java` | – | – | 30,30,74 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadM3u8Policy.kt` | – | – | 189 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadNameBounds.kt` | – | – | 9 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt` | – | – | 359,879,947,948,1700,1702,1735,1780,1784,1835,1844,1863,1867,1889,1901,1925,1934,1938,1992,2038,2088,2133,2172,2192,2208,2305,2374,2380,2405,2426,2438,2441,2468,2660,2681,2704,2717,2728,2749,2753,2852,2990,3235,3240,3242,3325,3329,3331,3843 | 220,227,298,340,347,355,356,361,364,364,2454,2454,2587,2950,2985,2989,2989 | – | 604O,645O,842O,901O,1521O,1710O,1871O,1976O,1979O,2142O,2146O,2382O,2513O,2854O,2882O,2907O,2924O,2945O,3004O,3058O,3154O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadTransport.kt` | – | – | 244,263,276,326,729,786,801,817,851,857,865,913,917,919 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserFloatingCandidatePolicy.kt` | – | – | 258,259,270,271,333,333,333,336,336,336,336,340,340 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserGestureNavigationFrameLayout.kt` | – | – | 16 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserHlsPlan.java` | – | – | 90,127,193 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserHlsVod.java` | – | – | 165 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserImageViewerPolicy.kt` | – | – | 115 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserMediaCandidate.kt` | – | – | 516,523,571,694,981,982,1011 | – | – | 96O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserNetworkLogPolicy.kt` | – | – | 238,265,269 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPageDiagnosticSupport.kt` | – | – | 78 | 71 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPageExecutionSupport.kt` | 362,363,364,1441,1441,1441,1470,1536,2580,2611,2655,2801,3949,3983,4210 | – | 100,349,417,504,529,532,544,553,575,575,575,576,583,604,620,627,627,642,642,642,697,698,699,736,736,764,774,787,787,797,1536,1553,1553,1559,1562,1594,1637,1639,1643,1644,1645,1646,1671,1676,1725,1798,1799,1800,1801,2005,2007,2087,2126,2149,2312,2326,2508,2611,2615,2718,2962,2962,3021,3046,3239,3537,3539,3944,3978,4128,4128,4196,4295,4430,4433,4460,4463,4542,4545,4602 | 3619,3660,3663,3771,4440,4597,4617 | 2484D,2493D,3874R | 2359O,2380O,2392O,2405O,2457O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPageSourceSupport.kt` | – | – | 187,250,276 | 213,303,395 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPlayerSupport.kt` | – | – | 267,276,279 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPluginCenter.kt` | – | – | 154,156,165 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserReaderArticle.kt` | – | – | 119 | 152,153 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserScreenshotSupport.kt` | – | – | 57,58,65,65,91,91,95,95,118,166,166,197,197 | 157 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserSessionRecoveryStore.kt` | – | – | – | 83 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserSessionRecoverySupport.kt` | – | – | 32,44,56 | – | – | 73O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserSurfaceCapture.kt` | – | – | 260,260,261,261 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserToolSupport.kt` | 1076,1296 | – | 326,327,429,429,493,600,941,1030,1258,1309,1329,1338,1385,1440 | 136,1433 | – | 26O,40O,62O,77O,298O,439O,612O,638T,640T,645T,702T,704T,708T,754T,786T,847E,880E | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserTranslationClient.kt` | – | – | 133,134,136,136 | 62,71,79,79,82,90,90,90,90,91,92,93,95,96,105,105,105,105,107,111,112,114,114,115,117,117,124,129,129,132,140 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserTranslationConfig.kt` | – | – | – | 58,63,80,82,82,83 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt` | – | – | 321,2538,3559,3630,3658,3660,4147,4213,4214,4265,4265,4385 | 3539,3540,3857,3956 | – | 117O,738O,1077O,1852O,2015O,2517O,2984O,3016O,3259O,3304O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt` | – | – | 812,1929 | 1016,1027,1456,1819,1854,2363 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserSettingsStore.kt` | 303 | – | – | 419,437 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt` | – | – | 86,86,112,122,141,164,177,203,211,213,222,222,239,242,258,261,269,291,311,328,331,339,341 | 376 | – | 142O,178O,228O,292O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionProfile.kt` | – | – | 299 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionSiteSettingsPolicy.kt` | – | – | – | 189,198,214,222 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/extension/BrowserDevelopmentTools.kt` | – | – | 76,81,193,201,205,221,248,254,268,320,320,323,323,350 | 55,64,64,65,65,67,67,68,70,78,79,94,94,101,102,109,110,111,112,174,190,197,206,214,240,250,258,262,271,272,273,274,286,303,308,311,311,312,312,313,326,330,331,332,332,333,335,339,340,343,344,345 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/extension/BrowserExtensionBootstrap.kt` | – | – | 23,60 | 10,12,13,14,16,17 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/extension/BrowserExtensionRuntime.kt` | – | – | 52,57,92,106,145,170,170,175 | 113,134,177,188 | – | 24O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/presentation/BrowserPresentationCoordinator.kt` | – | – | – | – | – | 486O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/install/UserscriptImportCoordinator.kt` | – | – | 29 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt` | 185,200,207,274,275,276,406,407,408,414,557,599,602,730,916 | – | 40,40,44,77,109,116,158,215,226,256,260,304,318,435,442,443,452,453,463,464,465,481,482,494,494,501,501,672,953,954,997,998,1001,1002,1209,1209,1214,1218,1221,1226,1242,1246,1266,1272,1305 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptCookieService.kt` | – | – | 153 | 25 | 214U | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptStorageNotifier.kt` | – | – | – | 15 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStore.kt` | – | – | 11,11,22 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptUnsafeWindowBridgeScript.kt` | 352,363,397,443,458 | – | 111,150,179,194,200,221,226,243,278,303,338,353,410,500,572 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptWebRequestEngine.kt` | – | – | 60,76 | 144,145,145,146,146 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt` | – | – | 238,282,325,326,327,333,342,448,538,573,579,604,605,661,665,675,679,679,917,1253,1291,1309,1344,1420,1467,1521,1530,1552,1579,1628,1674,1683,1697,1764,1767,1784,1866,1887,1889,1892,1926,1928,1931,2204,2245,2265,2279,2402,2478,2672,2678,2681,2688,2734,2751,2759,2781 | 645,684,1443,1574,1577,1595,1719,1806,1837,1875,1918,1953,1999,2051,2079,2160,2177,2191,2195,2209,2218,2222,2226,2230,2269,2269,2284,2289,2289,2323,2342,2384,2419,2491,2503,2538,2549,2557,2562,2596,2619,2630,2788,2836,2850,2866 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt` | – | – | 168,704,773,773,1061 | 1000 | – | 231O,417O,484O,515O,769O,794O,898O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStore.kt` | – | – | 127 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptCapabilityRegistry.kt` | – | – | 216,240 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptLogReport.kt` | – | – | – | – | – | 10O | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptManagementPolicy.kt` | – | – | 77,281 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptMatcher.kt` | – | – | 236,241 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptMetadataParser.kt` | – | – | 19,25,35,40,41,52,72,73,74,75,77,78,80,93,99,101,108 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptSourceTools.kt` | – | – | 65,66 | 18,28 | – | – | – |

**runtime/chat · 8 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt` | – | – | 76,418,491,694,813,926,930,1125 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/chat/AssistantReplayHistoryProjection.kt` | – | – | 93,146,185,361,365,372,637,639,641,644,713,800,815 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/chat/AssistantTurnCancellation.kt` | – | – | 69,84,93 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/chat/ConversationCompactionContract.kt` | – | – | 151,520 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/chat/ConversationSummaryTranscriptFormatter.kt` | – | – | 35,61,212,213 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/chat/ConversationToolResultPruner.kt` | 90 | – | 90,117,153,233,234 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt` | – | – | – | – | – | 27O | – |
| `apps/android/src/main/java/com/kiyori/runtime/chat/hooks/PromptHookRegistry.kt` | – | – | – | – | – | 270O,276O,303O | – |

**runtime/config · 3 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/config/FunctionalPrompts.kt` | – | – | 570,571,572,574,784 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt` | – | – | 652,665,700,768,769,770,774,775,782,783,784,785,803,804,807,809,810,810 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPromptsInternal.kt` | – | – | 1629,4643,4643 | – | – | – | – |

**runtime/engines · 19 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpEngineAdapter.kt` | 509 | – | 58,65,354,406,423,427,436,478,493,507,509,659,734,825,825,825,828,850,851 | 369,370 | – | – | 73 |
| `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpHostTools.kt` | – | – | 94,95,95,98,106,204 | 30,31,68,68,70,70,112,121,123,124,125,125,127,128,130,135,135,151,256,257,259,261,264,270 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpTools.kt` | – | – | 15,57,70,104,134,159,160,161,163,173,187 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt` | – | 147 | 26 | – | – | – | 40 |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexCompactionCoordinator.kt` | – | – | 69,81,97,185 | – | – | – | 63 |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexDynamicTools.kt` | – | – | 503,505,558,721,721 | 39,47,514,518,519,521,530,536,543,733,735,735,754,758,759,760 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt` | – | 196,460 | 90,547,1166,1168,1191,1377,1413,1438,1673,1675,1675,1676,1685,1685,1687,1712,1749,1812 | 382,383,384,387,391,407,493,494,495,498,505,608,609,610,613,617,861,862,863,866,953,954,955,958,1128,1226,1299,1318,1333,1374,1382,1387,1457,1459,1463,1466,1469,1472,1594,1595,1600,1602,1646,1718,1723,1723,1753,1779 | – | 107E,992E | 105,990 |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt` | – | – | 17,69,185 | 332 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexInteractionCodec.kt` | – | – | 27,326,326,353,403 | 147,342,346,347,362,368,378,378,388,394,400,412,419,424,431 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexQuotaReducer.kt` | – | – | 37,74,184,281,339,365,365,389,398,481,482,498,559,559,564,565 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexRecovery.kt` | – | – | – | 132,171 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexRpcPeer.kt` | – | – | 79,115,119,146,162,169,180,188,199,210,215,233,243,249,260,279,290 | 111,120,139,145,147,170,189,191,268,284,304 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/HostCallBudget.kt` | – | – | 93,125,165,170,188,207,255,259,272,281,284,298,300 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/ManagedCodexLogin.kt` | – | 331 | 178,282,297 | 74,208,223,266,373,375,383 | – | 115O | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/TurnStartCorrelator.kt` | – | – | 6,9 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/dsh/DeepSeekHarnessAdapter.kt` | 156 | 157,163,172,187,199,248,268 | 44,63,120,131,216,341 | – | – | – | 50 |
| `apps/android/src/main/java/com/kiyori/runtime/engines/dsh/DshEventReducer.kt` | – | – | 21 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/dsh/DshProtocolProfile.kt` | – | – | 9,89 | 155,156,160,165 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/engines/tools/EngineToolBroker.kt` | – | – | – | 38,41,43,52,57,60,78,99,102,103,106,115,124,127,133,137,145,179,188,196,199 | – | – | – |

**runtime/extensions · 33 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt` | – | – | 94 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt` | 1389 | – | 119,174,199,225,228,243,243,253,254,259,259,268,275,293,293,296,308,316,551,552,553,554,555,556,658,660,660,661,661,667,668,682,690,700,701,703,708,709,711,711,714,720,737,766,803,826,827,829,831,849,879,880,886,892,975,1000,1132,1137,1304 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt` | – | – | 149,170,182,190,220 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/ScreenControlTools.kt` | – | – | 193 | 181,184,191,194,228,709,777,788,800,818,836,850,857,872 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/ScreenControlToolSchemas.kt` | – | – | 176,200 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt` | – | – | 138,152,178,185,203,203,206,217,226,229,244,244,251,252,257,257,265,377,406,420,498,510,541 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentForkProjector.kt` | – | – | 46,60 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt` | – | – | 443,445,467,528,616,616,654,821,825,937,964,968,999,1004,1022,1056,1108,1131,1194,1197,1353,1570,1688,1701,1795,1837,1899,2013,2085,2086,2087,2088,2089,2372,2435,2462,2475,2495,2546,2726,2799,2811,3047,3069,3136,3137,3138,3138,3138,3139,3139,3139 | 449,499,867,1157,1285,1287,1386,1390,1394,1401,1453,1533,1615,1797,2115,2124,2134,2153,2204,2220,2365,2387,2517,2526,2702,2770,2785,2813,2814,2840,2841,2848,2893,2926,2939,2952,3023,3067 | – | 86O,292O,356O,562O,1016O,2009O,2551T,2553T,2588O,2692O | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt` | 671 | – | 472,476,489,542,546,561,561,593 | 341 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentTools.kt` | – | – | – | 181,184,192,223,236,283 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolbox/ToolboxPlugin.kt` | – | – | 33,73,84 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgAiProviderRegistry.kt` | – | – | 28 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt` | – | – | 210,211,223,232,233 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt` | – | 114 | 152,156,157,158,161,172,174 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt` | – | – | 221,474,485,602,706 | 69,576 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookBridgeSupport.kt` | – | – | 172 | 137 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt` | – | – | 196,202 | 237 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt` | – | – | 39,40,41,116,151,169,177,200,290,290 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/SafeMathExpressionEvaluator.kt` | – | – | 22,64,86,86,87,90,90,92,92,94,104,104,127,144,168,183,196,200,207,210,213,220,226,241,241,244,245,249,253,253,257,257,261,265,269,272,273,276,277 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/ToolPreview.kt` | – | – | 7,7,7,8,8,10,11,11,11,12,12,13,14,15,15,15,25,36,43,55,65,65,70 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerGeometryEngine.kt` | – | – | 104,105,106,132,133,193,194,319,337 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt` | – | – | 357,357,608 | 233 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt` | – | – | 63,80,80,81,86,91,92,93,216,218,259,261,264,277,279,282,282,302,313,340 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt` | – | – | 26,26,26,30,30,33,33 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/floating/ToolPkgFloatingWindowController.kt` | – | – | 41,42,100,148,188,257,260 | 108,130,137,155,193,255 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/floating/ToolPkgFloatingWindowOptions.kt` | – | – | – | 40,68 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` | – | – | 673,694,773,809,965,1036,1051,1053,1067,1090,1099,1101,1109,1139,1152,1172,1206,1215,1221,1367,1371,1396,1450,1454,1469,1479,1485,1517,1520,1522,1532,1668,1923,1924,1955,1970,1979,1980,1983,1987,1995,2016,2048,2091,2181,2350,2362,2366,2534,2667,2685,2771,2786,2839,2954,2978,3049,3220,3236,3243,3246,3247,3282,3308,3341,3352,3356,3364,3388,3392,3397,3428,3435,3565,3634,3646,3650,3677,3686,3689,3933,3960,3966,3978,4002,4027,4062,4067,4087,4161,4232,4240 | 405,419,1798,1999,2001,2344,2351,2353,2363,2367,2369,2381,2409,3872 | – | 721O,743E,751E,1858O,1890E,2094O,2119E,2184O,2213E,2833O | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt` | – | 467 | 279,417,497,569,578,590,694,726,833,874,917,955,957,962,965,966,972,979,1062,1089,1160,1172,1203 | 448 | – | 453O,942O | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgApiVersion.kt` | – | – | 32,33,34 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgComposeDslParser.kt` | – | – | 34,131,153,172 | 61,69,80 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt` | – | – | 90,96,97,100,107,113,147,148,154,161,170,178,186,213,226,239,250,251,259 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgMainRegistrationScriptParser.kt` | – | – | 212,220,223,253,267,270,273,303,315,319,323,350,366,369,406,426,436,439,442,468,477,480,505,514,517,524,559,569,572,575,601,610,620,624,632,696,701 | 209,250,300,347,423,465,502,556,598,680,683 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt` | – | – | 48,80,82,135,155,168 | – | – | – | – |

**runtime/imagegeneration · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt` | – | – | 36,37,72,73,89,90 | – | – | – | – |

**runtime/imageprocessing · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt` | – | – | 49,79,82,83,110,111,111,158,159,165,193,193,193,194,195,196,198,205 | – | – | – | – |

**runtime/performance · 4 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt` | 213 | – | 338,339,340,341,342,343 | 352,391 | – | 212O | – |
| `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceProbe.kt` | – | – | 101,102,113,114,114,120,122,128,130,136,142,149,150,154,158,162,168,171,178,192,192,193,200,219,228,229,230,232,242,243,244,253,257,258,264,274,274,282,288,289,406,407,408,410,412,421,426,436,436,438,444,447,449,451,461,470,502,507,514,515,516,517,518,521,524,532,574,587,587 | – | – | 295O | – |
| `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceRecords.kt` | – | – | 117,118,119 | 47,80,84,90,93,99,105,164,227,268,347,351,422,423,424,429 | 374D | 50O | – |
| `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/SceneMetricParser.kt` | – | – | 21,35,53,54,55,69,72,79,100,103,104,108,120,186,192,192,227,242,244,245,246,247,248,252,253,259,260,276,277,278,346,346,352,352,354,354,355,355,358,359,361,361,367,372,386 | – | – | – | – |

**runtime/player · 36 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/player/Anime4KShaderManager.kt` | – | – | 19,27,49 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicCatalogApi.kt` | – | – | 319,395 | 20,22,39,48,63,79,82,88,105,119,119,122,125,129,135,135,137,146,148,155,165,171,172,173,173,199,235,258,263,270,280,299,307,318,324,327,327,339,355,380 | – | 68O,126O,173O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicCatalogSearch.kt` | – | – | 88,155 | 17,30,44,59,69,70,71,108,109,125,125,129,146,157,160,166,173 | – | 37O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicComments.kt` | – | – | – | 19,39,44,46,53,68 | 18R | 54O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicDesktopLyrics.kt` | – | – | 87,102 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicDiscoveryApi.kt` | – | – | 93,97,207,342,343 | 86,103,120,121,122,122,152,153,156,157,162,165,173,184,196,212,235,262,263,266,269,276,318 | – | 91O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicDownloadOptions.kt` | – | – | 50,51 | 22,26,26,26,57 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicDownloadProcessor.kt` | – | – | 49,50,51,53,68 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicEmbeddedLyrics.kt` | – | – | 33,34,38,41,43,47,55,58,62,62,116,125 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicHttp.kt` | – | – | 118,119,119 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicLibraryModels.kt` | – | – | 30,35,36,53 | 13,15,17 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicLibraryStore.kt` | – | – | – | 19,24 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt` | – | – | 53,53,151,151,151 | 61,67,75,76,76,77,78,78,80,80,81,84,85,95,100,103,117,125,163,163,164,165,173,175,176,176,184,189 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt` | – | – | – | 15,15,32 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalMetadata.kt` | – | – | 46,54,59,67,138,138,138,138,148 | 246,250,284 | – | 204O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicNeteaseCrypto.kt` | – | – | 36,108 | 51,70,80,94 | – | 49O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicPlaylistDuplicates.kt` | – | – | – | 8,9,9 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicQuality.kt` | – | – | 20,37,42,42,43,44,55 | 25,32,35 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicSearchModels.kt` | – | – | 46,54,55 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicSnapshotEncoding.kt` | – | – | – | 11,13,14 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicSnapshotStore.kt` | – | – | – | 37,39,42 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt` | 264 | – | 141,153,355 | 183,322,354,358,364,365 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceIpc.kt` | 97 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceProtocol.kt` | – | – | – | 30 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicSources.kt` | – | – | 38,39 | 30,31,45,46,52,60,60,68 | – | 40O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicToolPolicy.kt` | 105,113 | – | 27,30,36,52,54,60,89,94,125,125,128,128 | 65,116,129,153 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt` | 817 | – | 416,425,718,763,765,783,790,816,820,825,855,863,891 | 26,27,106,109,109,118,121,122,164,206,209,223,223,224,224,225,225,225,226,226,669,669,685,711,711,727,729,733,734,748,750,753,756,757,757,757,758,761,791,872,877,902,932,932,936,936 | – | 146T,759O,872O,925T | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt` | – | – | – | 64,120,126,128,132 | – | 176O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmaku.kt` | – | – | 33,34,36,38,94,109,110 | 23,57 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt` | – | – | 20,20 | 9,13,16,17 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDebugLogBuffer.kt` | – | – | 237,241,380,380,380 | – | – | 143O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerHlsResources.java` | – | – | 43,67,76 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerModels.kt` | – | – | 263 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerQueueResolver.kt` | – | – | 184,185 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` | – | – | 858,864,885,885,930,1178,1818,1875,1887,1908,1926,1938,2257,2345,3140 | – | – | 2338O,2950O | – |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSettingsStore.kt` | – | – | 306,307 | 47,56 | – | 305O | – |

**runtime/subpack · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/subpack/ExeEditor.kt` | 133,139 | – | – | – | – | – | – |

**runtime/tools · 132 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/BackgroundAppTaskManager.kt` | – | – | 88,89,90,91,92,158,165,166,176,189,190,197,198,205,206 | – | – | 526O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/KeypadEvidence.kt` | – | – | 108,112,119 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/KeypadSequence.kt` | – | – | 71,73,91 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt` | 1578,2298 | – | 278,399,504,524,1323,1328,1333,1336,1345,1347,1459,1551,2090,2094,2104,2149,2152,2172,2176,2181,2186,2191,2193,2195,2203,2205,2212,2218,2224,2225,2233,2239,2244,2253,2254,2266,2268,2309,2317,2318,2333,2338,2349,2351,2351,2354,2354,2356 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgentActionParser.kt` | – | – | 76,82,82,92,108,109,109,109,116,116,130,138,139 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgentCompletionVerdict.kt` | – | – | 30 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgentInputPolicy.kt` | – | – | 11,12 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgentJobRegistry.kt` | – | – | 16,60 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgentLoopGuard.kt` | – | – | 71,231,231,233,233,305,327,328,354,355,356,357,395,436,436,436,436,455,475,477,480,484 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgentProgressTracker.kt` | – | – | 151,163,331,331,332,332,333,333,334,334,352,506,513 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgentStepTitleFormatter.kt` | – | – | 54,54,55,55,56,56,57,57,86,87,91,95,99,103,108,111,111,116 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAutomationTaskLogStore.kt` | – | – | 183,205,209,209,210,227,268 | 353,385,398,415,417 | – | 113O,161O,221O,255O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/ScreenChoice.kt` | 75,83 | – | 44 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/ScreenControlTurn.kt` | – | – | 80,81,87,88 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/AutomationDomainModels.kt` | – | – | – | 398 | – | 336O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/ControlArbiter.kt` | – | – | 38,41,47,55,62,68,75,82,91,101,126,127,140,165 | – | – | 22O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt` | – | – | – | 572,581,834,848 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PhoneActionPolicy.kt` | – | – | 24,194 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PhoneAutomationCoordinator.kt` | – | – | 99,139,216,247,275,276,279,301,322,324,358,358,450,492,492,533,549,561 | – | – | 267O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PrimaryAccessibilitySession.kt` | – | – | 92,95,139,258,268 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/SafeAutomationEvent.kt` | – | – | 53 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/ScreenLeaseManager.kt` | – | – | 25,32,39,43,53,53,66,73,80,85,85,87,92,101,105 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayAppCatalog.kt` | 58 | – | 83,103,133 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt` | – | – | 162,177,188,204,212,319,322,357 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VisualFrameDigest.kt` | – | – | 34 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/ShowerController.kt` | – | – | 30,43,48,60,75,75,81,81,87,239 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/VirtualDisplayManager.kt` | – | – | 75 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt` | 243 | – | 189,227,229,256,268,268,272,272,277,277,303,320,322,328,341,362 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHook.kt` | – | – | 14,14 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/ArtifactStorageAccess.kt` | – | – | – | 22,26,29 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/BrowserAndWebToolRegistrations.kt` | – | – | 19,19,19 | 240 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/accessbility/AccessibilityUITools.kt` | – | – | 209,652,657,658,659,660 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt` | – | – | 74,79,83,83,144,154,155,156,157,158,195,196,197,198,271,407,449,450,451,454,455,456,459,460,461,1899,1916,1921,1922,2041,2042,2042,2459,2487,2497,2502 | – | 140U,141U,142U,143U,2079U | 135O,907C,2226O,2227O,2550O,2863O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerSystemOperationTools.kt` | – | – | – | – | – | 522O,543O,551O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerUITools.kt` | 1146 | – | 315,954,955,960,993,994,999,1023,1056,1057,1067,1068,1088,1089,1090,1096,1118,1121,1127,1130,1259,1358,1359,1360,1361 | – | – | 523O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/root/RootUITools.kt` | – | – | 260,579,580,640 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/BluetoothSessionManager.kt` | – | – | 167,207,252,271,278,283,295,304,370,430,436,466,496,563,583,649,663,679,687 | – | – | 307T,309T | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ChatCallCodec.kt` | – | – | 17,20,24,82,87,92,96,104,112,132,171 | 68 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ConversationPlanTools.kt` | – | – | 194 | 189,226,229,235,241,249,251 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/DeviceControlSupport.kt` | – | – | 50,51,63,82,208,215,216,217 | 292 | – | – | 55 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FFmpegConversionContract.kt` | – | – | 50,50,62,63,76,87,88 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FFmpegToolResultContract.kt` | – | – | 182,236 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileMediaReadPolicy.kt` | – | – | 28 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt` | – | – | 70 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt` | – | – | 452 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplace.kt` | – | – | 80,80 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt` | – | – | 68,82 | – | – | 28O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileSearch.kt` | – | – | 32,161 | 159 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt` | – | – | 36,37,63,64,134,135,137,311,353,379,435,435,437 | 433 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalNoReplaceCopy.kt` | – | – | 118 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalTextDocument.kt` | – | – | 51 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedArchive.kt` | – | – | 64,64,129,135,153 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedLocalFileBridge.kt` | – | – | – | 61 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt` | – | – | 49,49,55,55,77 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt` | – | – | 274,275,440,440,449,462,887 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryToolArguments.kt` | – | – | 27,67 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NetworkDirectoryClient.kt` | – | – | 167,187,189,192,298,308 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt` | 370 | – | 1091 | – | 1081U | 1448O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt` | 129,132,144,154,158,171,174,231,244,246,257,274,286,288,306,308,321,328,330,343,352,354,365,367,370,383,385,388,659 | 539,543,561,574,593,605,608,610,616,620 | 34,34 | – | 686D | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt` | – | – | 103,104,137,190,192,194,200,230,231 | 312 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearch.kt` | – | – | – | 53 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt` | 603,617,637,869,1080 | – | 821,1032,1589,1595,1598,1603,1607,1610,1616,2049 | 740,741,752,1130,1136,1151 | – | 381O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardCalculator.kt` | – | – | 39 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardCharacterCardSettingsTools.kt` | – | 153,170 | 371,373 | 361 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt` | – | – | 219,228,489,645,1293,1298,1740 | – | – | 1815O,1826O,1836O,2011O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardDeviceInfoToolExecutor.kt` | – | – | 125,126,127,128,129 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt` | 3512,3726 | – | 2600,3519,3672,3819,3922 | 3668 | 315U,2819U | 385O,439O,2657O,2713O,3518O,3818O,3942O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt` | – | – | 68,72,177,254,356,447,470,529,571,712,792 | 270,443,461,551,721,740,742 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardIntentToolExecutor.kt` | – | – | 41,42,176,190,200 | 105,115,459 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardMediaStudioTools.kt` | – | – | 35 | 49,89,94,96,131,142,161,172,265,280,292,304,313,320,358,367,396,428,437,471,511,520,528,553,573,590,601,609,617,624,649,654,658,685,707,716,721,729,747,752,778,790,807,809,833,835,860,862,882,884 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardMusicLibraryTools.kt` | 90,93,445,458,464,471 | – | 93,212,314,332 | 23,107,107,109,110,111,112,113,119,120,154,163,165,178,178,179,188,191,200,203,214,219,225,225,237,257,263,271,280,289,298,309,312,314,355,360,361,378,385,484,484,491,491 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardMusicPlaybackTools.kt` | – | – | 273,276,282 | 265 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt` | – | – | 687 | 46,90,93,101,102,106,122,131,142,147,149,175,181,183,207,219,221,321,328,383,388,407,440,477,484,501,519,524,526,545,553,560,568,574,576,591,595,597,615,626,631,633,664,706,716,734,736,743,762,770,772,778,778,785,787,804,807,817,831,858,887,906,932,938,943,950,954,969,975,984,988,992,994,1016,1029,1037,1041,1048,1063,1076,1078,1089,1091,1101,1103 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardSendBroadcastToolExecutor.kt` | – | – | 31,32,109 | 105 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardSoftwareSettingsModifyTools.kt` | – | – | 546,684,961,969,1166,1219,1278,1547 | 539,562,677,1709,1722,1934 | – | 1519O,1521E,1531E | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardSystemOperationTools.kt` | 229 | – | 117,119,208,1824,1825,1827,1828,2607 | 256,329,377,639,703,1367,1370,1380 | – | 922O,1036O,1565O,1636O,2437E | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardTerminalCommandExecutor.kt` | – | – | 77,92,637,779,813,814,815,816,817,818,819,820,822 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardUITools.kt` | 886 | – | 298,299,840,840 | – | 825L,828D | 910O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWeatherTools.kt` | – | – | 392 | 48,96,99,105,118,123,130,140,148,153,161,166,176,180,186,209,218,239,247,249,263,266,277,293,308,310,311,312,315,320,323,326,402,409,417,429,452,464,477,487,497,498,500,504,517,526,531,532 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebPackagerTools.kt` | – | 203 | – | 49,77,111,120,130,159,169,172,193,204,219,221,241,258,266,272,277,305 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt` | – | – | 128,180,213,437,450,467,468,470,496,531,575,578,594,619,660,1711,1734,1735,1743,1746,1747,1772,1773,1774,1775,1778,1786,1787 | 205,427 | – | 652O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWorkflowTools.kt` | 175,308,355,419,430,490,829 | – | 539,553,712,714,722,725,726,727,731,736,756,759,767,771,781,785,789,790,794,798,1274,1293,1301,1316,1364 | 703,705,747,749,772,958,962,1175,1182 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/TerminalOutputCapture.kt` | – | – | 89 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/ToolPkgApiV2DomainTools.kt` | – | – | 333 | 72,93,103,112,118,129,143,145,149,163,168,170,184,198,216,222,249,260,263,270,273,280,283,291,295,304,322,388,414,433,441,453,455 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/UiHierarchyXmlSelector.kt` | – | – | 12,78,79,80,81,143,228 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/calculator/ExpressionContext.kt` | – | – | 16,17,33,39,74,78,82,93,105,106,107,108,109,110,111,112,113,114,115,116,117,118,118,122,129,137,140,147,149,157,161,165,169,173,177,181,185,193,193,195,210,212,215,306,307 | – | 291D | 126O,127E,285O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/calculator/ExpressionParser.kt` | – | – | 75,79,93,284,284,286,286,292,413,423,429,495,515,533,556,557,563,578,583 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/calculator/JsCalculator.kt` | – | – | – | – | 82D | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/climode/CliToolModeSupport.kt` | – | – | 515,530 | 591 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/condition/ConditionEvaluator.kt` | – | – | 49,58,80,90,98,107,130,175 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/FileSystemToolRegistrations.kt` | – | – | 37,38,40 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsComposeDslBridge.kt` | 32,229 | – | 15,15,23,28,46,66,70,109,132,244,244,254,285,333,333,347,350,353,377,379,380,382,394,396,397,399,410,412,425,431,434,437,448,467,468,485,495,495,590,591,623,762,857,863,869,875,910,911,941,1065 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsComposeDslRuntimeScript.kt` | 11 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt` | 860 | – | 205,250,261,266,405,413,418,424,427,449,471,620,779,780,821,826,951,953,957,959,961,1014,1074,1076,1078,1151,1152,1263,1265,1348,1440,2436,2462 | 465,567,625,793,800,807,828,890,1017,1035,1349,1353,1360,1396,1585,1591,1598,2001,2034,2104,2181,2182,2292,2301,2437,2441,2448,2492,2627,3235 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExecutionResultProtocol.kt` | – | – | 30 | 12,22,53 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExecutionScriptBuilder.kt` | 119,521 | – | 23,32,193,194,194,228,267,272,274,307,311,330,331,334,348,349,350,391,392,394,395,397,398,410,556,741,821,824,825,836,839,840,852,986,988,990,1049,1051,1180,1330,1331,1335,1335,1360,1365,1372,1377,1390,1391,1391,1402,1404,1439,1440,1444,1451,1467,1529,1539,1551,1575,1576 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExecutionTrace.kt` | – | – | 149 | 135 | – | 33O,96O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExternalJavaCodeLoader.kt` | – | – | 149,188 | 78,82,115,234,378,385 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsInitRuntimeScriptBuilder.kt` | 502 | – | 54,112,139,158,168,170,195,195,196,196,197,242,248,262,263,331,336,346,346,346,346,364,366,367,368,369,372,373,375,378,379,383,383,386,387,388,392,393,394,395,467,496,497,499,508 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsJavaBridge.kt` | 32,136,533 | – | 12,64,78,95,118,158,248,250,345,370,372,376,420,420,444,444,453,502,529,657,680,686,687,690,697,698,876,921,959,961,1024,1027,1070,1112,1150,1312,1347,1348 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsJavaBridgeDelegates.kt` | – | – | 224,407,419,532,661,661,679,680,686,693,934,953,992,1031,1050,1118,1134,1148,1232,1372,1373,1378,1395,1396,1401,1423,1432,1466,1593,1655,1706,1777,1783,1783,1787,1978,1999,2054,2111 | 108,110,136,144,888,895,946,970,1084,1099,1113,1135,1149,1167,1182,1196,1212,1227,1550,1573,1866,1879 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsLibraries.kt` | – | – | 122,129,130,154 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt` | – | – | 113,178,276,445,451,452,455,456,459,460,463,464,1040,1041,1053,1054,1070,1096,1134,1139,1140,1144,1148,1150,1151,1152,1153,1155,1159,1163,1164,1169,1170,1172,1177,1186,1188,1192,1194,1198,1202,1215 | 111,198,202,207,216,287,433,435,441,616,639,657,678,700,714,725,733,736,793,1091,1244 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolManager.kt` | – | – | 87,95,99,103,104,108,114,116,117,118,119,120,178,192,193,281,467,470,473,474,477,480,483,487 | 218,220 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolPkgApiRuntime.kt` | – | – | 43,43,43,60,60,61,61,91,104,120,153,171,216,217,254,255 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolPkgExecutionContext.kt` | – | – | 85,86,87,92,93,94,95,135 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolPkgRegistration.kt` | 1312 | – | 130,201,202,209,213,294,296,298,322,324,339,341,343,369,371,384,386,502,504,506,530,532,547,549,551,577,579,592,594,696,698,700,726,728,747,749,749,768,768,769,806,806,819,857,862,873,900,995,1029,1191,1193,1195,1235,1237,1298,1308,1358 | 179 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolPkgTerminalErrorPolicy.kt` | – | – | 47,48,49,111 | 95 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsTools.kt` | 302,431,573,596,599,698,699,750,758,771,782,784,798,872,934,1075,1114,1171,1205,1919 | – | 340,340,341,341,343,1091,1269,1270,1270,1284,1285,1285,1331,1332,1955,1956,1959,1959,1959,1962,1962,1966,1966,1967,1967,1973,1974,1974 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/ToolPkgBilibiliBridge.kt` | – | – | 538,825,845,853 | 105,337,342,632,701 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/ToolPkgInvocationArgumentError.kt` | – | – | – | 17 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt` | – | – | 54,54,175,279,450,515,531,562,646,676 | 170,211,213,234,238 | – | 64O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/PackageProxyParams.kt` | – | – | – | 56 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/skill/SkillManager.kt` | – | – | 60,82,95,96,104,112,129,196,209,224 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/action/ActionListenerFactory.kt` | – | – | 27,44,149 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/action/ActionManager.kt` | – | – | 119,184,241,244 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/action/AdminActionListener.kt` | – | – | 83,93,115,167,186 | – | – | 169O,188O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/action/DebuggerActionListener.kt` | – | – | 74,88,250,276,298,299,311 | – | – | 204O,231O,258O,278O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/action/RootActionListener.kt` | – | – | 84,98,120,320 | – | – | 198O,291O,322O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/action/StandardActionListener.kt` | – | – | 37,42,64,108,124 | – | – | 110O,126O | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/AndroidIntentShellCommand.kt` | – | – | 37,64,190 | 34,58 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/MediaProjectionCaptureManager.kt` | – | – | 231 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/RootAuthorizer.kt` | 522 | – | – | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/shell/DebuggerShellExecutor.kt` | – | – | 218,243 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/shell/RootShellExecutor.kt` | – | – | 253,258,539,564 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/shell/ShellExecutorFactory.kt` | – | – | 27,46,142 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/shell/StandardShellExecutor.kt` | – | – | 164 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/ShizukuInstaller.kt` | 136,200 | – | 232,232,233,233,238,238,239,239 | – | – | 276O,283C | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/shower/KiyoriShowerShellRunner.kt` | – | – | 10 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/SystemAndUiToolRegistrations.kt` | – | – | 277 | 72 | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/ToolProgressBus.kt` | – | – | 57,57,59,68,68,68,112,134,139 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt` | – | – | 58 | – | – | – | – |

**runtime/workflows · 2 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt` | – | – | 165,294,400,419,438,617,682,683,691,691,715,719,722,723,730,736,773,790,790,812,818,832,833,886,889,893,893,894,931,935,935,936,956,958,977,1003,1004,1060,1066,1074,1082,1089,1094,1105,1113,1120,1130,1167,1175,1188,1194,1206,1244,1254,1269 | 257,306,308,616,1059 | – | 66O,510O,516O | – |
| `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt` | – | – | 65,66,88,89,130,131,180,181,282,338,339,340,341,342,406,407,437,441,444,448 | – | 310D | 140O,189O,391O,449E | – |

**runtime/workspace · 2 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/runtime/workspace/DepthLimitedFileObserver.kt` | – | – | 72 | – | – | – | – |
| `apps/android/src/main/java/com/kiyori/runtime/workspace/WorkspaceChangeTracker.kt` | – | – | 71,97,123,149,220 | – | – | – | – |

**tools/ffmpegkit_native_build · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `tools/ffmpegkit_native_build/overlay/android-8.1-lts/android/ffmpeg-kit-android-lib/src/main/java/com/arthenica/ffmpegkit/NativeLoader.java` | – | – | 37,39 | – | 119D | – | – |

**tools/local_image_generation · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `tools/local_image_generation/qnn/verification/AnimaNativeArtifactImportTest.kt` | – | – | – | 45,77 | – | – | – |

**tools/mihomo_parent_launcher · 1 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `tools/mihomo_parent_launcher/LifetimeIntegrationTest.java` | – | – | 26,27,28,34,40,41,50,50,51,53,72 | – | – | – | – |

**tools/shower · 13 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/DisplayCapture.java` | – | – | 27,129,135,142 | – | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/DisplayOutputPipeline.java` | – | – | 93,94,180,235,244,251,252,283,309,371,372,394,485,542,543,556,556,557,579,617,668,675,743,752,846,850,850,851 | – | – | 181O | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/DisplaySemanticEngine.java` | – | – | 512,512,521,522,522,523,533,534,560,560,562,611,667,682,721,725,726,733,790,801,802,832,843,928,961,963,1021,1024,1105,1112,1117,1119,1119,1119,1119 | 73 | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/InputController.java` | – | – | 154 | – | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/IShowerService.java` | – | – | 48,199,529 | – | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/IShowerVideoSink.java` | – | – | 11,48,71 | – | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/Main.java` | – | – | 71,150,151,225,226,302,302,303,325,331,331,332,337,338,353,353,354,358,376,437,437,438,441,441,442,459,485,617,625,647,658,699,722,723,723,726,735,737,743,746,753,755,757,764,769,774,779,784,789,794,798,847,966,1062,1075 | – | 115U | 61O,110O,125O,383O,396O,967E | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/PageDispatchIdentity.java` | – | – | 212,296,349,352,355 | – | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/SessionManager.java` | – | – | 221,344,362,362,377,386,390,398,404,440,441,442,561,561,599,654,662,670,679,683,694,706,714,723,795,804,824,867,935,1106,1113,1134,1205,1209,1298 | 229,282,381,418,478,594,634,635,1125,1191,1292,1311,1346 | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/shell/Workarounds.java` | – | – | 81,94 | – | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/ShowerBinderContainer.java` | – | – | 16,17 | – | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/wrappers/ActivityManager.java` | – | – | 98,98,98,105,118,119,119,123,126,129,133,135,138,151,151,151,152,152 | – | – | – | – |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/wrappers/DisplayManager.java` | – | – | 63,93,129,136,138 | – | – | – | – |

**webtoapp/app · 493 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/webtoapp/upstream/app/build.gradle.kts` | – | – | 255,255,271,291,300,305,380,382,388,394,394,397,403,456,486,509,510,520,521,530 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/engine/GeckoHttpStatusExtension.kt` | – | – | 71 | 56 | – | – | – |
| `libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/engine/GeckoShareExtension.kt` | – | – | 15 | 42,143 | – | – | – |
| `libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/engine/GeckoTappedLinkExtension.kt` | – | – | – | 30,32,33 | – | – | – |
| `libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/engine/GeckoViewEngine.kt` | 751 | – | 96,110,159,299,480,484,485,486,488,492,493,494,495,496,500,501,502,503,504,511,512,553,554,555,556,557,558,564,569,570,573,575,1480,1481,1482,1526,1526,1541,1541,1599,1664,2549,2552,2555 | 119,123,326 | – | – | – |
| `libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/engine/GeckoXhrUploadPort.kt` | – | – | – | 28,33 | – | – | – |
| `libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/notification/NotificationFcmService.kt` | – | – | 34,35,39,40,41,43,44,45 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/activation/ActivationCode.kt` | – | – | 34,44 | 57,63 | – | 29O,51C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/activation/ActivationManager.kt` | – | – | 89,269,326,348,349,350,351,352,353,354,398,399,401,406,407,412,413,414,425,427,441,442,472,540,540,547,557,563,566,567,570 | 153 | – | 377O,388O,428O,546O,556O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/activation/ActivationStatus.kt` | – | – | – | – | – | 24E,40E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/activation/DeviceIdGenerator.kt` | – | – | 138,138 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/activation/RemainingDaysNotice.kt` | – | – | – | – | – | 28O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/activation/RemoteActivationVerifier.kt` | – | – | 41,41,285,286,287,288,289,290,291,355,355,403,408,415,416,417,419,425,430,439 | 281 | – | 106O,145C,409C,417O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/adblock/AdBlocker.kt` | 1158 | – | 125,126,135,615,617,640,641,642,643,651,652,654,658,660,661,662,663,664,666,667,669,670,671,672,672,673,780,784,791,793,932,941,995,1046,1051,1124,1125,1126,1127,1128,1304,1339,1416,1417,1419,1427,1642,1653,1773,1774,1793,1794,1841,1844,1891,1894,1988,1991,1997,1997,2030,2031,2038,2039,2047,2050,2131,2131,2131,2131,2132,2132,2134,2146,2146,2146,2146,2147,2147,2149,2161,2161,2161,2161,2162,2162,2194,2194,2194,2194,2195,2195,2197,2289,2289,2289,2289,2331,2336,2426,2428,2430,2432,2433,2440,2497,2501,2501,2507,2507,2508,2539,2541,2542,2543,2595,2598,2608,2609,2865 | – | – | 1413O,2378O,2391O,2432C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/adblock/AdBlockFilterCache.kt` | – | – | – | – | – | 32C,51C,116O,163E,179O,239E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/adblock/CosmeticFilterScript.kt` | 76 | – | 4,22,35,37,38,39,50,54,57,58,62,62 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/adblock/UBlockFilterSources.kt` | – | – | 25 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/AgentPrefs.kt` | – | – | 19,23 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/diff/LineDiff.kt` | – | – | 21,21,21,21,21,21,22,22,22,22,31,31,32,34,34,34,34,35,38,42,43 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/engine/AbortController.kt` | – | – | 10 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/engine/AgentEngine.kt` | 281 | 558 | 189,197,209,291,296,404,416,469,495 | 509,517,524 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/engine/CompactService.kt` | 250 | – | 161,170,171 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/export/SaveSessionAsAppUseCase.kt` | – | – | – | 271,314 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/export/SaveSessionAsModuleUseCase.kt` | – | – | – | 104 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/export/SessionArtifactDetector.kt` | – | – | 144,343,346,388,389 | 108,147,350,355 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/files/ProjectFileManager.kt` | – | – | 52,55,78,80,105,106,120,120,121,122,124,158,161,167,186,195,340 | – | 371D | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/imagery/GeminiImageGenerator.kt` | – | – | 99,100 | 90 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/imagery/OpenAiImageGenerator.kt` | – | – | 95,97 | 91 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/llm/AnthropicProvider.kt` | – | – | 40,41,42,42,42,42,42,42,43,44,44,45,46,46,47,47,47,47,48,50 | 39,67 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/llm/GeminiProvider.kt` | – | – | 40,43,47,48 | 39 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/llm/LlmGateway.kt` | – | – | 15 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/llm/OllamaProvider.kt` | – | – | 44,45,45,47 | 42 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/llm/OpenAiCompatProvider.kt` | – | – | 38,84,87,91,96,102,103,103,104,106,107,109,109,112,116,146,146 | 82 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/llm/ResponsesProvider.kt` | – | – | 51,53,57,61,62,63,64,65,71,72,80,81,82,83,84,85,86,87,102,106,130 | 50 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/llm/ThoughtSignatures.kt` | – | – | 44,50 | 28 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/mcp/HostMcpController.kt` | – | – | 33,33,120,129,162,202 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/mcp/LoopbackHttpServer.kt` | – | – | 92,96,99,101,122,124,138,144 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/mcp/McpDispatcher.kt` | – | – | 43,45,49,137,139,144,147,148,160,203,205 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/permission/PermissionChecker.kt` | – | – | 68,68,79,79,113 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/plan/PlanManager.kt` | 27,47 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt` | – | – | 475,475,489,502,502,502,506,509,513,514,524,525,545,547 | – | – | 453O,470O,480O,558O,631O,653O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/session/AttachmentNote.kt` | – | – | 16 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/session/SessionModels.kt` | – | – | – | – | – | 17O,18O,77O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/session/SessionStore.kt` | – | – | 25,26,28,28,34,36,37,45,52,53,54,80,82,93,96,102,104,122,133,171,174,175,177,184,191 | 187 | – | 101O,174O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/skill/AgentSkillLibrary.kt` | – | – | 87,88,92 | 64 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/todo/TodoManager.kt` | – | – | 89,90,91,94,97,98,98 | – | – | 13O,92O,100O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/AppLifecycleTools.kt` | – | – | 29,31,32,80,82,108,110,111,137,139,162,164,165,166,187,189,210,212,230,232,233,252,254 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/AskUserTool.kt` | – | – | 69,72,73,80 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/BuildEnvPlayTools.kt` | – | – | 62,64,102,104 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/ConfigTemplateTools.kt` | – | – | 41,43,45,69,71,73,75,98,99,101,130,134,157,159 | – | 22U | 107O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/CreateAppTool.kt` | – | – | 48,51,59,61,62,63,194,195,196 | 193 | – | 98O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/CreateModuleTool.kt` | – | – | 29 | 31 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/DeleteFileTool.kt` | – | – | 23,26 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/EditFileTool.kt` | – | – | 28,31,33,35,37 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/GetAppTool.kt` | – | – | 25,28 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/GetModuleTool.kt` | – | – | 27,30 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/GlobTool.kt` | – | – | 27,30,33,51,53,57 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/GrepTool.kt` | – | – | 32,35,39,40,41,42,43,91,115,117,120 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/HostsRuntimeTools.kt` | – | – | 73,76,79,80,86,87,94,127,169,171,200,203 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/imagery/GenerateImageTool.kt` | – | – | 40,45,61,62,63,114 | – | – | 145O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/imagery/ViewImageTool.kt` | – | – | 32,35 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/ListAppsTool.kt` | – | – | 24 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/ListModulesTool.kt` | – | – | 25 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/PortEngineTools.kt` | – | – | 43,45,94,124,126,147,149 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/PreviewScript.kt` | – | – | 6,43 | 59 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/PreviewTool.kt` | – | – | 43,45,51,52,53,54 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/ReadAppFileTool.kt` | – | – | 40,43,45,46 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/ReadFileTool.kt` | – | – | 27,30,32,33,62 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/StatsModifierImportTools.kt` | – | – | 33,57,64,95,97,121,123,124,125,158,159,199 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/TodoTools.kt` | – | – | 51,52,53,82,83,92,93,94 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/UpdateAppTool.kt` | – | – | 28,31,33,55,55 | 37,42 | – | 49O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/UpdateModuleTool.kt` | – | – | 30,33,35,49,56 | 44,49,64 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/WriteFileTool.kt` | – | – | 25,28,30 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/ToolContext.kt` | – | – | 20,21,63 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/ToolRegistry.kt` | – | – | 7 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/ToolResult.kt` | – | – | 38,89,90,92 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/AiApiClient.kt` | – | – | 69,77,82,92,196,204,211,215,225,314,325,328,336,339,349,362,377,378,380,381,384,397,399,400,401,402,406,407,409,410,414,645,646,697,700,701,721,721,722,727,728,760,761,784,785,820,821,846,866,867,902,903,932,999,1052,1062,1065,1066,1074,1075,1087,1091,1107,1157,1220,1221,1269,1269,1270,1275,1276,1309,1310,1345,1346,1409,1410,1445,1448,1454,1455,1456,1486,1487,1507,1509,1510,1511,1555,1565,1570,1599,1599,1600,1605,1606,1612,1614,1615,1616,1655,1659,1662,1663,1731,1782,1784,1790,1809,1811,1813,1825,1831,1839,1847,1865,1874,1890,1896,1901,1906,1923,1929,2055,2056,2059,2062,2265,2266,2272,2288,2296,2308 | 307,695,758,845,931,997,1048,1156,1444,1458,1553,1572,1647,1665,1729,1977,1995,2012,2264,2286 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/AiConfigManager.kt` | – | – | 49,49,53,64,73,90,107,123,138,153,166,234,234,237,276,278,290,305,308,309 | 263,274,303,338,345 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/AiStreamModels.kt` | – | – | 50,51,59,59,67,68,69,70,71,81,82,96,98 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/ApiKeyRotation.kt` | – | – | 49,140,141,183,288,288,293,324,326,329,329,348,349 | 286 | 339U | 56O,69O,93O,342E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/ModelsDevRepository.kt` | – | – | 167,190,192,193,199,200,221,222,223,224,225,226,228,229,232,235,236,237,238,239,241,258,259,262,264,266,267,289,290,311 | 183 | – | 250E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/OpenCodeGo.kt` | – | – | 32 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/announcement/AnnouncementManager.kt` | 65 | – | 164,171,182,189,194,201 | – | – | 142O,160E,171O,225O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkAnalyzer.kt` | – | – | 106 | – | – | 73O,122E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkArtifactVerifier.kt` | – | – | 41,127,227,236,285,344,405,410,427,438,449,459,470 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildCache.kt` | – | – | 450,453,456,460,463,466,469 | 30,42,44,345,355 | – | 28O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt` | 1834,1838,1842,5139 | – | 161,162,162,163,163,483,505,528,777,861,1060,1109,1176,1396,1471,1925,2683,2944,2954,3110,3572,3572,3716,3716,3716,3717,3717,3718,3718,3723,5076,5090,5371,5375 | 5141 | – | 388O,544O,726E,1326E,1501O,1548O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt` | – | – | – | – | – | 165O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkExportPreflight.kt` | – | – | 97 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkNetworkSecurityConfig.kt` | – | – | 55,58,97 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkTemplate.kt` | – | – | 59,59 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/AppContentEmbedder.kt` | – | – | 239,261,276 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ArscEditor.kt` | – | – | 81,172,172 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ArscPackageGrafter.kt` | – | – | 16,33,33,60,63,124,174,242,262,264,269,292 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ArscRebuilder.kt` | – | – | 76,85,108,113,125,132,206,207,222,273,275,276,277,278,279,280,359,360,377,384,391,393,411,412,416,417,426,491,497,513,513,516,516,517,517,522,525,529,532,542,542,547,547,624,625,627,631,632,634,640,657,658,659,660,662,663,669,670 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/AxmlEditor.kt` | – | – | 193,193,276,277,278,279,280,295,296,301,302,303,304,311,312,314,314,319,320,322,322 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/AxmlRebuilder.kt` | 455,457,460,460,466,467,468,575,577,580,580,587,588,692,1434 | – | 137,200,285,286,318,319,338,354,382,450,461,542,581,627,641,800,873,895,896,920,942,943,993,1012,1295,1350,1354,1354,1414,1470,1476,1484,1539,1545,1548,1550,1664,1683,1719,1747,1849,1859,1884,1928,1929,2023,2085,2086,2175,2253,2254,2302,2319,2324,2339,2356,2485,2486,2582,2582,2596,2596,2599,2619,2620,2622,2622,2628,2629,2631,2631,2656 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/BuildHistory.kt` | – | – | 10,41,42,60 | 87 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/BuildInputPreflight.kt` | – | – | 46,189,190,191,192,194,225,241,290,321 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/BuildLogger.kt` | 48 | – | – | – | 25D,26D | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/BuildMetadataWriter.kt` | – | – | – | 43,47,56,60,64,69,99,100 | 35U | 34O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ElfAligner16k.kt` | – | – | 35,71,93,128,128,128,128,160,203,203,203,203,206,207 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/FeatureStackGrafter.kt` | – | – | 47,80,87,120,134,142,144 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/JarSigner.kt` | 361,506,1198,1202 | – | 212,331,604,630,630,631,631,634,634,635,635,638,1194,1198,1202,1357,1447,1453 | 271 | 139U,144U | 402E,412O,754O,764E,774O,979O,1103O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/NativeLaunchSceneEmbedder.kt` | – | – | 20 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/PerAppSigningIdentity.kt` | – | – | 156 | – | – | 194O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/SaepPolicy.kt` | – | – | 75,75 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ShellTemplateProvider.kt` | – | – | 102 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ZipAligner.kt` | – | – | 426,426,427,427 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ZipUtils.kt` | 147 | – | 60,61,63,64 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/app/ProjectDirCleaner.kt` | – | – | 15 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appearance/BrowserDisguiseEngine.kt` | 79,88,187,188,191,258,259,260,261,262,263,289,296,297,298 | – | 309,312,368,369,370,371,372,372 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appearance/BrowserDisguiseJsGenerator.kt` | – | – | 66,66,68,68,77,77,135,135,135,136,136,143 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appearance/DeviceDisguiseConfig.kt` | – | – | 170 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appmodifier/AppCloner.kt` | – | – | – | 42,552 | – | 163O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appmodifier/AppListProvider.kt` | – | – | 126,130 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appmodifier/AppModifyPayload.kt` | – | – | – | 33,36 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appmodifier/CloneManifestRewriter.kt` | – | – | 81,126,169,372,395,429,500,549,550,575,586,588,592,620,646,648,683,684,685,730,731,733,733,736,737,739,739,758 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appmodifier/ClonePackageNames.kt` | – | – | 50,51,51,52,52 | – | – | 26O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appmodifier/PayloadIntegrity.kt` | – | – | 16 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/autostart/AutoStartManager.kt` | – | – | 167 | – | 299D,415D | 182O,290O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/autostart/ScheduledStartReceiver.kt` | – | – | 38 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/backup/DataBackupManager.kt` | 1566 | – | 257,427,464,505,586,698,769,770,771,826,831,833,838,839,849,860,879,969,976,984,989,996,1004,1011,1017,1026,1033,1040,1045,1053,1061,1068,1075,1082,1100,1116,1124,1132,1141,1159,1251,1253,1256,1262,1263,1264,1271,1275,1280,1281,1288,1295,1301,1304,1308,1313,1319,1493,1496,1498,1533,1566 | 768,785,794,803,894 | 184D | 194O,220O,344O,629O,692O,693O,770O,1583E | 38 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/backup/LegacySourceBundleImporter.kt` | – | – | 59 | 76 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/backup/ShellConfigRestore.kt` | – | – | – | 268 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/BgmPlayer.kt` | – | – | 294,314 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/OnlineMusicApi.kt` | – | – | 123,124,127,131,133,136,139,148,150,153,156,157,185,190,197,208,236,239,241,243,244,245,282,283,287,292,293,311,316,323,337,361,364,365,366,367,368,369,411,416,423,424,436,460,461,462,463,464,465,466,471,487,550,557,558,562,563,570,573,577,580,586 | 122,184,207,230,281,310,336,360,410,435,453,486 | – | 98O,101E,104E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/AesCryptoEngine.kt` | – | – | 196,196,197,197,229,229,230,233,235,271,287,362 | – | – | 35O,37C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/AssetDecryptor.kt` | – | – | 175,176,177,178,337,338,339,340 | 115 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/AssetEncryptor.kt` | – | – | 61,62,63,64,101,102,103,104 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/EmbeddedKey.kt` | – | – | 37,37,46,46 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/EnhancedCrypto.kt` | – | – | 293,293,325,339,376,377,378,379,383,383,384,384,385,385,386,387,388,389,404,405,406,407,409,410,412,413,415,416,418,419,420,421,423,424 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/IndexedVideoAsset.kt` | – | – | 64 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/KeyManager.kt` | – | – | 53,56,64,133 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/RuntimeProtection.kt` | – | – | 69,166 | – | – | 92O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/SecureAssetLoader.kt` | – | – | 58,63 | 43 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/SecureMemory.kt` | – | – | 28,66,76,229 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/StringObfuscator.kt` | 92 | – | 67,67,67,77,77,77 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/dns/DnsAddressSelection.kt` | – | – | 31 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/dns/DnsManager.kt` | – | – | 101,129 | – | – | 103C,129C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/download/DependencyDownloadEngine.kt` | – | – | 98,171,233,235,235,235,237,241,243,247,259,268,274,274,282,322,323,324,330,331,369,412 | – | 554D | 134O,208O,236O,326O,338O,340O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/download/EngineFileManager.kt` | – | – | 111 | – | – | 81O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/download/GeckoEngineDownloader.kt` | 126,149,181 | – | 66,181,181 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/GeckoPromptSupport.kt` | – | – | 4,67,75 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/GeckoRuntimeProvisioner.kt` | 243 | – | 234,238,238,239,247,250 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/GeckoUploadMaterializer.kt` | – | – | 48 | – | – | 44O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/ScriptPopupHost.kt` | – | – | 78,88 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/errorpage/ErrorPageGames.kt` | – | – | 17,41,46,130,130,130,133,133,134,134,135,135,136,136,139,139,143,144,144,144,144,145,145,145,145,145,145,146,146,146,146,147,147,148,148,159,160,174,174,174,185,185,194,194,234,238,282,293,377 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/errorpage/ErrorPageManager.kt` | – | – | 142,394,540,716 | – | 813U | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/errorpage/HttpErrorPolicy.kt` | – | – | 25,26 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/errorpage/NetworkErrorDiagnostics.kt` | – | – | 197 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/export/AppExporter.kt` | – | – | 245 | – | 41D | 245O,251O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/export/AppSourcePackager.kt` | – | – | 79 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/BrowserExtensionStore.kt` | – | – | 364 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionAuthChannel.kt` | – | – | 13 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionContentScriptRegistry.kt` | – | – | 144,227 | 193,225,249 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionMobileCompat.kt` | – | – | 45,45,55,56,56,57,83,83,84,84,87,87,88,88,94,175,202,203,227,228,271,295,349,392,403,412,413,444,534,536,547,754,780,780,781,781,788,788,789,789,794,794,795,795 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionParser.kt` | – | – | 206,229,339,449,492,493,494,495,535,536,537,538 | 78,146,290,386 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionPolyfill.kt` | 1946 | – | 25,26,35,37,53,54,58,69,117,217,217,217,217,222,222,228,228,235,235,237,237,264,266,266,297,383,395,503,516,622,625,626,627,634,904,1580,1580,1651,1682,1683,1684,1695,1696,1697,1728,1763,1799,1814,1820,1832,1835,1874,1875,1902,1935,1935,1936,1938,1939,1942,1946,1947,1982,1984,1984,1997 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionRuntime.kt` | – | – | 246,295,320,415,428,438,491,492,525,600,607,665,672,796,812,829,858,864,878,1037 | 284,288,524,579,588,592,872,910,923,966,1007,1017,1044,1048 | – | 421O,870O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionScriptingBridge.kt` | – | – | 64,98 | 25,53,91,119,127,139,142 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeHostPermissions.kt` | – | – | 8,53,54,84,84,170 | 21,69 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/DeclarativeNetRequestEngine.kt` | – | – | 188,213,235,247,259,268,328,332,582,587 | 474,478,618,629,671,674,677 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ExtensionFileManager.kt` | – | – | 345,369,376,378,389,425,472,482,505,519,525 | 336,386 | – | 116O,146O,197O,204O,601O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ExtensionModule.kt` | – | – | 30,39,41,42,401 | 319,321 | – | 311O,313O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ExtensionResourceInterceptor.kt` | – | – | 95,95,151,152,220,221,237 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ExtensionStorageSync.kt` | – | – | 39,46 | 59 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/GreasemonkeyBridge.kt` | 100,100 | – | 68,75,108,110,121,200,201,244,247,251,260,261,263,269,270,272,278,359,373,464,482,483,485,491 | 47,48,181,304,310,315,399,404,417 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/UserScriptParser.kt` | – | – | 44,65,66,84,84,84 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/UserScriptWindowScript.kt` | 635 | – | 256,295,297,314,323,348,357,379,379,381,386,463,464,478,484,485,491,498,504,508,514,518,518,526,567,591,597,598,610,610,618,631,635,635,641,641,648 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/WebRequestBridge.kt` | – | – | 116,119 | 138 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/floatingwindow/FloatingWindowManager.kt` | 136,712 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/floatingwindow/FloatingWindowService.kt` | – | – | 514,545,556,557,559,564 | 94 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/FrontendProjectBuilder.kt` | – | – | – | – | – | 93O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/GitHubRepoFetcher.kt` | – | – | 123,245,245,297,298,299,305,306,307,308,314,315,322,323 | – | – | 131C,161O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/ProjectDetector.kt` | – | – | 209,210,211,281,382,384 | 93 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoBuildEnvironment.kt` | – | – | 76,130,140,207,208,209,210,211,213,214,216,216,217,217,219,219,221,221,223,223,224,224,226,226,229,231,232 | – | – | 54O,105O,154E,182E,193E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoDependencyManager.kt` | – | – | 71,72,73,74,79,80,80,128,148,149,154,156,160,162,166,166 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoDirectBuilder.kt` | 424 | – | 20,21,100,127,146,154,239,249,313,315,336,338,560,564,663,666 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoRuntime.kt` | – | – | 162,164,165,166,167,171,194 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoToolchainManager.kt` | – | – | 314,315,316,317 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/files/FileLibraryDocumentsProvider.kt` | 66 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/files/ManagedFileLibrary.kt` | 118,136,172,189 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/HostRuntimePrefs.kt` | – | – | 64,74,98,115,130,142,165,166,167,169,170,180,189,196,197,198 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/HostLanguage.kt` | – | – | 9,11,12,27 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/LanguageManager.kt` | – | – | 66,70,90,91 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/RandomAppNameGenerator.kt` | – | – | 194 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsA.kt` | – | – | 11796,11796,11797,11797,11798,11798,11799,11799,11800,11800,11801,11801,11802,11802,11803,11803,11804,11805 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsD.kt` | – | – | 47,48,50,51,52,53,5011,5012,5014,5015,5016,5017,5020,6160,6161,6162,6163,6164,6165,6166,6167,6168,6169 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/iconeditor/MaterialSymbolCatalog.kt` | – | – | 9 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/kernel/BrowserIdentity.kt` | – | – | 9,37,37,121,136,137,142,208,211,211,214,214,217,217 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/kernel/BrowserKernel.kt` | – | – | 144 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/kernel/KernelFlavor.kt` | – | – | 72,180,181,215,220,221,221,221,223,223,224,224 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/legal/ThirdPartyLicenses.kt` | – | – | – | 41 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/HostProcessLauncher.kt` | – | – | 27 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/LocalBuildEnvironment.kt` | – | – | 114,114,219,224,225,367,384,544,675,676,677,678,681,682,687,688,694,695,696,698,703,707,708,709,778 | 776 | – | 336O,343E,362O,410E,669O,746E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/LocalDnsBridgeProxy.kt` | – | – | 51,230,231,232,488 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/NativeNodeEngine.kt` | – | – | 112 | – | – | 174O,204E,241E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/NodeProjectBuilder.kt` | – | – | – | – | – | 75O,123O,137O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/PerformanceOptimizer.kt` | – | – | 42,42,51,61,61,70,70,117 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/PerformanceOptimizerApk.kt` | – | – | 214 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/PureBuildEngine.kt` | – | – | 19,20,26,27,28,267,357,358,368,369,370 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/RuntimeExecPolicy.kt` | – | – | 14,36,47 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/StaticExecProcess.kt` | – | – | 36,49,49,76,83,99,110,118,120,131,134,159,161,161,165,165,166,166,172,172,173,173,181,182,187,188 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/logging/AppLogger.kt` | 109,348,397,424,441,441,443,513 | – | 88,109,131,131,344,344,348,397,424,443,513,517 | – | 74D,77D | 95O,330E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/market/ChromeWebStoreSearch.kt` | – | – | 165,167,175,187,224,225,230,231,232,233,235,236,237,251,276,375,375,377,377,377,379,379,385 | 199,202 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/market/GreasyForkSearch.kt` | – | – | 140,174 | 227,228 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/market/ModuleMarketRepository.kt` | 239 | – | 44,95,98,100,214,219,222,224,336 | 143,156,207,356,374 | – | 391E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/network/CnMirrorProbe.kt` | – | – | 23,27,90,114 | – | – | 76O,104O,118O,123O,137E,147C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/network/GitHubHosts.kt` | – | – | 73,74,82 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeBootstrap.kt` | – | – | 26 | 25 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeDependencyManager.kt` | 712,731,746,751,768 | – | 421,435,472,472,473,473,532,533,534,535,536,537,590,590,591,591,593,593,622,624,625,626,627,628,662,670,674,675,675,692,712,726,728,731,732,746,751,768,823,823,827,828,829,830,836,843,849 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt` | – | – | 79,80,81,413,417,419 | 411 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeService.kt` | – | – | 413,416 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt` | 98,142,226 | – | 124 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/RecentOutputBuffer.kt` | – | – | 7,33 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationFcmManager.kt` | – | – | 219 | 52,54,184 | – | 190O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt` | – | – | 430 | 358,399,401,405 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt` | – | – | 430,438,454,533,755 | 481,557,583,594 | – | 297O,478O,486O,496O,501O,561O,672O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/PushNotificationHelper.kt` | – | – | – | – | – | 50O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/onboarding/OnboardingPrefs.kt` | – | – | 32,37,38,40,45 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/perf/NativePerfEngine.kt` | – | – | 239,250,251,257 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/perf/NativeSysOptimizer.kt` | – | – | 78,79,80,81,82,83,84,85,86 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/php/PhpAppRuntime.kt` | – | – | 158,163,405 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/AabExportCoordinator.kt` | – | – | – | 115,121 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/AabExporter.kt` | – | – | – | – | – | 45C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/AabSigner.kt` | – | – | 73,259,278,278,278 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/ApkToAabAssembler.kt` | – | – | 31 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/arsc/ArscReader.kt` | – | – | 168,175,183,184,208,215,222,292,300,301,302,303,306,306,308,379,386,387,390,391,392,393,397,399,402,429,429 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/arsc/ArscToProtoTable.kt` | – | – | 39,72,73,74,80,83,129 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/axml/AxmlReader.kt` | – | – | 180,228,252,256,284,285,290,291,292,293,299,302,305 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/axml/ProtoManifestRewriter.kt` | – | – | 35,45,51 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/ChromePluginRows.kt` | – | – | 8,14,19,78,97,102,105,106,106,107,115,116,119,168 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/GeckoPluginHost.kt` | – | – | 7,75,76,77,117,119,122,122,123,123,123,123,127,127,127,130,205,205,206 | 20,24,26,151,167,192 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginBridge.kt` | – | – | 59,64,80,116,118,121,123,133,250 | 112 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginConfigStore.kt` | – | – | 35 | 43,71 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginImporter.kt` | 277,278,280,281 | – | 20,72,78,101,122,157,185,186,205,283 | 74,78,141 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginInjection.kt` | – | – | 14,42,61,93,95,106,108,109,109,110,113,206 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginMigrator.kt` | – | – | 155,158,161,165,170,184,185,188 | 239,326,330,348 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginModels.kt` | – | – | 28,43,43,43,48,56,67,78,122,220,240,279,361,364,474 | 382,383,524,525 | – | 493O,495O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginSession.kt` | – | – | 14,337,338,428 | 199 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginStore.kt` | – | – | 122,172,173,174,189,203,216,240,266,301,362,410,532,583,593,694,718,753,818,819,822,864 | 165,180,206,262,265,342,674,794 | – | 699O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/port/PortManager.kt` | – | – | 172,185,251,254,255,256,262,270,273,309,324,325,349,452,463,463 | – | – | 70O,74E,307O,346O,398T,399T | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/port/PortQueryReceiver.kt` | – | – | – | 19,21 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/port/PortReleaseReceiver.kt` | – | – | 17 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/port/PortSessionAuth.kt` | – | – | 42,51 | – | – | 37O,54O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/port/ProcessPortScanner.kt` | – | – | 67 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/port/WtaAppPortDiscovery.kt` | – | – | 78,133,173,185,192 | 243,245 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/privacy/FingerprintGenerator.kt` | – | – | 206,207,208,209,221,222 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/privacy/IsolationConfig.kt` | – | – | – | 69,71 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/privacy/IsolationManager.kt` | – | – | – | 74,88 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/privacy/IsolationScriptInjector.kt` | – | – | 108,140,140,190,229,229,272,317,325,325,448,450,514,532,560,560,576,579,584,586,684,689,713,790,795,829,834,835 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/pwa/PwaAnalyzer.kt` | – | – | 186,274,274,274,274,275,275,275,275,281,382,382,382,382,383,383,383,383,387,394,394,394,394,395,395,395,395,399,405,406,411,411,411,411,412,412,412,412,417,425,425,425,425,426,426,426,426,431,468,469,470,481,482,483,500 | 302,306 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/ElfInterpPatcher.kt` | – | – | 60,74,85,85,86,88,127,127,142,142,143,145,202,235,236,237,238,241,241 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/PythonDependencyCache.kt` | – | – | 22 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/PythonDependencyManager.kt` | – | – | 88,117,542,543,557,558,559,580,584,680,681,682,695,699,856,857,858,859,860,861,861,862,864,865,867,869,873,989,989,1074,1209,1223 | – | – | 911T,913T | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/PythonLaunchTarget.kt` | – | – | 22,22,43,43,43,53,59,69,69,70 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/PythonRuntime.kt` | 247 | – | 190,191,192,193,195,206,207,221,221,223,224,225,228,229,230,234,596,597,598,599,600,692,703,703,704,705,706,720,721,735,738,740,740,743,753,754,765,766,776,777,787,788,805 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/ReadinessBudget.kt` | – | – | 36,36,39,41 | – | – | – | 22 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt` | – | – | 136,142,164 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt` | – | – | 45,58,144,145 | 140 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/scraper/OfflinePackPreviewSite.kt` | – | – | 43,98,109 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/scraper/StaticAssetScraper.kt` | – | – | 23,26,50,54,58,62,190,200,205,209,210,219,224,320,326 | – | – | 131O,152T,191T,283T,307O,317E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/scraper/WebsiteScraper.kt` | – | – | 36,36,40,44,48,52,52,52,196,209,210,210,213,219,237,242,243,252,257,294,295,318,326,340,347,358,367,374,388,402,408,412,530,539,539,539,539,558,580,596,621,660,660,756 | – | – | 148O,179T,197T,220T,236T,260E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/script/UserScriptStorage.kt` | – | – | 114 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/share/SharedContentInbox.kt` | – | – | 52,55,116,119,126,168,169,169,211,211,213,216,216,251,317,433,498,507 | 585,611,614 | – | 177O,320O,559O,597O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/share/ShareInboxBridge.kt` | – | – | 17,22,25,35 | 41 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/share/SharePagePayload.kt` | – | – | 22,52,54,70,77,77,99,189,189,189,189,190,190,193,212,212,212,234 | 239,242 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/share/ShareReceiveContract.kt` | – | – | 16,25,48,49,54,118 | – | – | 141O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/shell/NativeLaunchScene.kt` | – | – | 86,86 | 42,44,46,51,54,56,58,66,69 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/shell/ShellLogger.kt` | – | – | 169,169,260 | – | 27D | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/shell/ShellModeManager.kt` | – | – | – | 75 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/shell/StartupAssetIndex.kt` | – | – | 32 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/AppStartupManager.kt` | – | – | 48 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppHealthMonitor.kt` | – | – | 132 | – | – | 49O,57E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppStatsRepository.kt` | – | – | – | – | – | 29O,49O,119E,124E,164E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppUsageStats.kt` | – | – | – | – | – | 33O,77O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppUsageStatsDao.kt` | – | – | – | – | – | 44O,53E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/AppUsageTracker.kt` | – | – | 22,41,49,53 | – | – | 22O,31E,42E,49O,53O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/BatchImportService.kt` | – | – | 78,78,85,94,95,104,105,165,165,166,166 | 237 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/ThumbnailPageScript.kt` | – | – | 18,183 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/update/ApkUpdateInstaller.kt` | – | – | 21,46,46,83,84,90 | – | – | 214O,226O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/update/AuthorReposCache.kt` | – | – | – | – | – | 31O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/update/UpdateChecker.kt` | – | – | 174,327 | 134,183,271 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/update/UpdatePrefs.kt` | – | – | 35,39,43,49,55,61 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/usecase/SaveAppUseCase.kt` | – | – | – | – | – | 85O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/AudioUnlockInjector.kt` | – | – | 9,21,71 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/BackgroundMediaRuntime.kt` | – | – | 8,10,11 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/BackgroundMediaScript.kt` | 25,31 | – | 9,88 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/CameraCaptureIntents.kt` | – | – | 14,15,17 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/CertificateHostnameMatcher.kt` | – | – | 8 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/CloudflareCompat.kt` | – | – | 122,179,188 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/CronetForwarder.kt` | – | – | 134,212,296,347,349,356 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/CustomCaTrustStore.kt` | – | – | 14,23,25,74,99 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/DirectoryFileResponse.kt` | – | – | 19,20,23,24,24,41,42,51,52 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/DirectoryPickerHost.kt` | – | – | 9 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/DocumentDownloadPolicy.kt` | – | – | 44 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/DownloadBridge.kt` | 341,566 | – | 95,104,104,112,114,124,125,131,131,137,178,228,321,360,400,480,481,484,521,537,547,595,622,654 | – | – | 1323O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/FileChooserLifetime.kt` | – | – | 23,93,97,98,118,126 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/GeolocationBridge.kt` | 109,172,354 | – | 87,89,102,112,116,123,133,149,151 | 367 | – | 353E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/HtmlRuntimeLoadInspector.kt` | – | – | 150,150,151,151,151 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LegacyProxyFetchBridge.kt` | – | – | 227,232 | – | – | 293O,303O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LocalDirectoryScript.kt` | – | – | 15,21,76,77 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LocalDirectoryStore.kt` | – | – | – | 101,109,115,274,288,296,301,406,448 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LocalHttpHostMappingBridge.kt` | – | – | 188,189,190,224,283,441,469 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LocalHttpServer.kt` | – | – | 136,265,277,337,337,341,342 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LocalHttpToSocksBridge.kt` | – | – | 160,161,285,359,360,362,392,395,399,406,443,446 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LocalNetworkPermission.kt` | – | – | 51,52 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LongPressHandler.kt` | – | – | 185,187,200,201,212,221,416,417,419 | 352 | – | 426O,438O,499O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/MediaSessionBridge.kt` | 292,504 | – | 16,17,18,23,27,28,62,66,68,73,78,79,111,206,359,528,661,791 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/MediaSessionCore.kt` | – | – | 27,68,78,285,816,832,838 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/MouseInputCompat.kt` | – | – | 17,18,20,33,93 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/NativeBridge.kt` | – | – | 538,539,539,540,540,541,542,542,1560,1636,1643,2137 | 891,912,980,1029,1128,1397,1528,1534,1678,1725,1746,1887,2135,2295,2299,2349,2388 | – | 838O,863O,1032O,1042E,1043E,1246E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PackagedWebMetadata.kt` | 67 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PacScriptEvaluator.kt` | – | – | 110,110,110,110,139,156,158,165,209,230,230,252,256,257,267,289,301,316 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PageKeyEvents.kt` | – | – | 20 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PageZoomPlan.kt` | – | – | 38,42,43,43,58,58,70,72,74 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PrintBridge.kt` | 281 | – | 52,61,107,117,199,217,248,251 | – | – | 267C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PrivateNetworkXhrScript.kt` | 109,316,324 | – | 32,32,77,79,84,123,124,130,136,194,197,197,214,214,253,264,321,321,334,338,353,354 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PwaOfflineSupport.kt` | – | – | 108,170 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/ReloadCircuitBreaker.kt` | – | – | 27 | – | – | – | 21 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/ShareBridge.kt` | 83,95 | – | 23,23,76,82,88,146,158,298 | – | – | 120C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/ShareBridgeScript.kt` | 95,98 | – | 6 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/StaticAssetPack.kt` | – | – | 10,11,105,107 | – | – | 108C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/StatusBarPageColorTracker.kt` | – | – | 39,42,42,43,43,44,44,45,45,59,61,62,63,64,90,97,99,101,161,161,164 | 209,222 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/TappedPopupHandoff.kt` | – | – | – | 32 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/TlsMitmBridge.kt` | – | – | 238,239,411,412,731 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/TlsMitmCaManager.kt` | – | – | 174 | – | – | 99O,194O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/TranslateBridge.kt` | – | – | 48,51,55,56,58,58,97,114,123,161,164,164 | 67,91,93,95,210,211,214,239,246,261,279,307 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/TranslateProxyRoute.kt` | – | – | 12 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/TranslateTextPlan.kt` | – | – | 78,97,99 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/VideoElementFit.kt` | 92,176,263 | – | 99,112,114,125,150,152,161,300,318,320 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/VideoPosterCompat.kt` | – | – | 45,53,54 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WasmStreamCompat.kt` | – | – | 24,41,41 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebMediaPlaybackService.kt` | – | – | 222,225 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebNotificationBridge.kt` | – | – | 28,28,99 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebPermissionRequests.kt` | – | – | 7,9,19,19,41 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebScrollTracker.kt` | – | – | 26,35,49,49 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebSpeechSynthesisBridge.kt` | – | – | 310,310 | 112,179,189,191,270 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebSpeechSynthesisScript.kt` | – | – | 38,86,117,147,157,178,207 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewManager.kt` | – | – | 379,402,442,523,570,738,936,937,1086,1171,1176,1181,1211,1225,1423,1426,1643,2114,2130,2226,2227,2409,2564,2777,2984,2984,3248,3249,3358,3405,3408,3417,3420,3420,3421,3430,3477,3480,3487,3502,3570,3743,4093,4127,4144,4163,4182,4200,4215,4230,4247,4268,4286,4304,4323,4352,4372,4384,4480,4493,4650,4688,4734,4739,4878,4981,5110,5128,5335,5739,5797,5800,5824,5825,5830,5913,5920,5950,5975,6134,6134,6169,6170,6174,6175,6175,6175,6176,6176,6177,6225,6280,6281,6284,6327,6343,6347,6385 | 3528,5870 | – | 2261O,2383E,2411E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewPool.kt` | – | – | – | – | – | 30O,39E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewProfileWiper.kt` | – | – | 13,39,83 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewStreamRoutes.kt` | – | – | 58,70,71,103,107,127,129,210,220,222,233 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/wordpress/WordPressDependencyManager.kt` | – | – | 465,479 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/wordpress/WordPressManager.kt` | – | – | 242,561,563,564 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/wordpress/WordPressPhpRuntime.kt` | – | – | 119,267 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/converter/Converters.kt` | – | – | 43,47,67,74,76,91,91,148 | 108,110,122,128,179,198,218,234,240,246,252,258,264,275,280,294,309,315,321,327,333,339,345,351,357 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/home/AppListOrder.kt` | – | – | 47,47,50,50,69,87,88 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/AiConfig.kt` | – | – | 376,388 | – | – | 332O,367O,416O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/AppCategory.kt` | – | – | – | – | – | 15O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/ExportPermissionCatalog.kt` | – | – | 433,444,460,465,479,497,500,507 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/MultiWebAppearance.kt` | – | – | 48 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/ToolbarVisibility.kt` | – | – | 45,73 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/WebApp.kt` | – | – | – | 1496,1500 | – | 117O,118O,725O,1228O,1502O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/ConfigTemplateStore.kt` | – | – | 13,29,95,101,102,110,113 | 42,100,109 | – | 54O,116O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt` | – | – | – | – | – | 53O,80O,94O,126O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/AgentComposerInput.kt` | – | – | 20,20,35,39,49 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/AgentViewModel.kt` | 1329,1332,1409 | – | 77,82,498,606,629,831,883,970,971,1280,1372,1437,1440,1689,1693,1777,1808,1809,1809,1816,1818,1830,1849,1851,1863,1865,1870,1874,1879,1880,2056,2196,2209 | – | – | 995O,1635O,1646O,1757O,1770O,1799O,1819E,1919O,1934O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/AgentDrawer.kt` | – | – | 112 | – | – | 432E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/AssistantTimeline.kt` | – | – | 44,45,46,47 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/CodeRenderer.kt` | – | – | 77 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/MarkdownText.kt` | 295,301,308 | – | 232,233,266,272,277,278,296,296,302,303,309,310,310,338,358,382,396,421,421,421,450 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/MessageBubbles.kt` | – | – | 641,1283 | 1280,1295 | 305D | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/PermissionDialogs.kt` | – | – | 165,167,172,173,179,186,187,217,218,220,222 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/SessionTranscript.kt` | – | – | – | – | 17D | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/SyntaxHighlight.kt` | – | – | 12,37,57,85,97,97,106,114,114,123,130,130,136,142,144,153,166,168 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt` | – | – | 147,149 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/HostPreviewMotion.kt` | – | – | 20 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/codepreview/HtmlPreviewActivity.kt` | – | – | 523,954 | – | 449D | 308O,406O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/ActivationCodeCard.kt` | 1850 | – | 1040,1041,1042,1043,1048,1049,1227 | – | 759D,1225V | 1538E,1746E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/AutoStartCard.kt` | – | – | 71,73 | – | 62D | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/BgmSelector.kt` | 535,553,554,560,585,587,588,588,594 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CodeSyntaxTransformation.kt` | – | – | 194,194,201,202,202 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/EnhancedActivationDialog.kt` | 597 | – | 597 | – | 593D | 484E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/FloatingWindowConfigCard.kt` | 437 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/LrcEditorDialog.kt` | – | – | 121,122,123,259,265,272,278,294,295,295,296,305,306,306,307 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/ManualLrcAligner.kt` | – | – | 95,105,174,412,556 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/MaterialIconEditorDialog.kt` | – | – | 70,71,72,73,74,75,397 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/OnboardingScreen.kt` | – | – | 84 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/OnlineMusicSearchDialog.kt` | 327,332 | – | 127,473,1223 | – | 1124D | 68O,330O,335O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/RuntimePortConfigSection.kt` | – | – | 39 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/StatusBarConfigCard.kt` | 85 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/StatusBarImageCropper.kt` | 146,146,221,240,313,313 | – | – | – | – | 413O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/VideoTrimmer.kt` | 169 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/WebSwipeRefreshLayout.kt` | – | – | 59 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/WtaCodeEditorDialog.kt` | – | – | 176,192,213 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/WtaErrorView.kt` | – | – | – | – | 58U | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaIllustrations.kt` | – | – | 204,205,212,212 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaSettingReveal.kt` | – | – | 35,35 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/gallery/GalleryPlayerActivity.kt` | – | – | – | 75 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/gallery/GalleryPlayerScreen.kt` | – | – | 874 | – | 1015U | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/media/MediaAppActivity.kt` | – | – | – | 68,134 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt` | – | – | 298,300 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/plugin/PluginSurface.kt` | – | – | 205,267,322,860,863 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AboutScreen.kt` | – | – | 239,564,1446,1727 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AiSettingsScreen.kt` | – | – | 598,907 | – | – | 833O,833O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt` | 875 | – | 1468 | – | 1602D | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/BuildStartGate.kt` | – | – | 6 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/ConfigTemplateMenuButton.kt` | – | – | – | – | – | 45O,161O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/common/ProjectImportSupport.kt` | – | – | 31 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/runtime/GoProjectImportAnalyzer.kt` | – | – | 88,88,92,92 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/runtime/NodeJsProjectImportAnalyzer.kt` | – | – | 96,101,108,109,110,118,123,127 | 45 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/runtime/PhpProjectImportAnalyzer.kt` | – | – | 52,55,58,61,146,156 | 144 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/runtime/PythonProjectImportAnalyzer.kt` | – | – | 143,153,153,158 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppWebViewCards.kt` | – | – | 86,381,1886,4820,4820 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateFrontendAppScreen.kt` | 317,399,400,406,409,413,413,417,426,427,439,442,525,548,577,985 | – | – | – | – | 1088C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateGalleryAppScreen.kt` | – | – | 637 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateGoAppScreen.kt` | 196,388,429 | – | 219,219,227,227 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateHtmlAppScreen.kt` | 250,251,1164,1227,1230,1305,1312,1324,1331,1343 | – | 438,458,973,2334,2335 | – | – | 1507O,2245C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateMediaAppScreen.kt` | – | – | 789 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateMultiWebAppScreen.kt` | 406,407,408,410 | – | 363,829,864,1039 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateNodeJsAppScreen.kt` | 485,633,801,930 | – | 198,203,205,210,210,222,232,232,238,238,265,266,267,283,556,559,560,565,565,579,579 | 196,554 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreatePhpAppScreen.kt` | 506,557 | – | 194,208,328,329 | 193 | – | 267C,305C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreatePythonAppScreen.kt` | 492,552 | – | 192,220,223,235,248,249,259,260,281 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/DeviceDisguiseCard.kt` | – | – | – | – | – | 242O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/FileManagerScreen.kt` | 278 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/files/FileLibraryActions.kt` | – | – | 105,109 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/files/FileLibraryDialogs.kt` | 79,135 | – | 161 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/files/FileLibraryList.kt` | 103 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt` | 1201,1226 | – | 535,557,583,601,602,602,628,869,897,1039,1048,1049 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/HostsAdBlockScreen.kt` | – | – | 194,198,223,330,331,342,365,366,379,538,600,606,616,723 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/LinuxEnvironmentScreen.kt` | 156 | – | 162,166 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/ModuleMarketScreen.kt` | – | – | 859 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/MultiWebAppearanceEditor.kt` | – | – | 119,153,163,170 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/PermissionConfigScreen.kt` | – | – | 284,670,792 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/PluginEditorScreen.kt` | – | – | 144,155,157,158,160,383 | 145 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/PortManagerScreen.kt` | – | – | – | – | – | 126O,128O,412E | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/RuntimeDepsScreen.kt` | – | – | 161 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/StatsScreen.kt` | – | – | 230,550,611,627,628,629 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/GalleryWatchHistory.kt` | – | – | – | 32,35,51,54 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/SafeBitmapImage.kt` | – | – | 19,20 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/ScreenEdgePadding.kt` | – | – | 53 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/TopTabChrome.kt` | – | – | 13,13,13,44 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/WindowHelper.kt` | – | – | 70,71,373,599 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shared/ZoomableState.kt` | – | – | 26,31,67,136 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ConsolePanel.kt` | – | – | 127,188 | – | 54D | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/EncryptedHtmlCatalog.kt` | – | – | 44 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/MultiWebLayout.kt` | – | – | 12,70 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/MultiWebShellMode.kt` | 953 | – | 316,327,353,359,363,366,380,384,392,393,524,625,625,932,933,1130,1407,1662,1665,1665,1950,1950,1950,1952,1953,1976,1977,1982,1983,1993,1997,1997,2022,2023 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/PackagedAssetCatalog.kt` | – | – | – | 33 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/PackagedInlineVideo.kt` | – | – | 99,99,100,100 | 143 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/PackagedNativePdf.kt` | – | – | 36,40,92,97,107 | 87,193 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/PackagedNativeVideo.kt` | – | – | 101,268,271 | 98,209,264,311 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/PackagedWebSite.kt` | – | – | 92 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/PagedGalleryItems.kt` | – | – | 25 | 21 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivity.kt` | 750 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellBgmPlayer.kt` | – | – | 87,88,89,92,98,107,107,107,286,302 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellBrowserView.kt` | – | – | 185 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellErrorScreen.kt` | – | – | – | – | 67U | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellGallery.kt` | 745,746,747 | – | 1147 | – | – | 757C,773C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellPermissionDelegate.kt` | 572 | – | 300,409,788,819,830,831,833,838 | – | 445U | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellPrerenderHost.kt` | – | – | – | 138 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellScreen.kt` | 769 | – | – | 166 | – | 677O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellServerModes.kt` | 103 | – | 510 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellStartupPermissions.kt` | – | – | 181 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellTranslateScript.kt` | – | – | 18,20,38,40,41,59,60,60,103,134,208,215,281,310,311,312,312,313,314,315,338,339,339,340,340,341,342,342,347,348,349,349,349,361,363,363,364,365,385,387 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewCallbacks.kt` | – | – | – | – | – | 84O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewConfig.kt` | – | – | 352 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewNavigation.kt` | – | – | 26,29 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/TopTabSwipe.kt` | – | – | 32,34 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/TvSitePicker.kt` | – | – | 55 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/splash/SplashLauncherActivity.kt` | 277 | – | – | 69 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/theme/ThemeManager.kt` | – | – | 41,135,148,161,169,177,185,206,220,227,232,245,259,265,271,277,283,289,295 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/EditState.kt` | – | – | 112 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt` | – | – | 1398 | – | – | 1031O,1097O,1112O,1127O,1193O,1314O,1336O,1355O,1390O,1451O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/PreviewStates.kt` | – | – | 56 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt` | 703,4068,4694,4694,4763 | – | 477,613,1034,3254,3265,3266,3268,3273,3871 | 988 | 555U,584U | 3398O,4363O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/AlbumFolderName.kt` | – | – | 5 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/ApkDownloadHandoff.kt` | – | – | 20,39 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/BgmStorage.kt` | – | – | 100,144,276,277,278,283,284,285,286,299,299,345,466,467,468,469,475,476,477,480,486,495,495,495 | 358 | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/ConfigPresetStorage.kt` | – | – | – | 36,65 | – | 13O,14O,21O,22O,98O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/Constants.kt` | – | – | 7,7 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/DownloadHelper.kt` | – | – | 73,74,85,92 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/DownloadNotificationManager.kt` | – | – | 108,127,128,169 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/DownloadSavePrompter.kt` | – | – | 93,93 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/Extensions.kt` | 147 | – | 147 | – | 149D | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt` | – | – | 25,25,25,26,27,28,28,28,28,28,100,104,106,117 | – | – | 162O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/HtmlProjectProcessor.kt` | – | – | 17,17,17,18,18,18,19,19,19,20,23,23,23,25,25,25,33,34,34,35,40,48,48,278,282,283,293,294,295,296,301,302,303,304,324,332,441,448,455,511,521,521,521,522,522,523,523,527 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/IconLibraryStorage.kt` | – | – | – | – | – | 23O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/JsStrings.kt` | – | – | 10 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/MediaSaver.kt` | – | – | – | – | – | 396O,399O,402O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/NetworkTrustStorage.kt` | – | – | 41,70,71,144,144,145,145,146,146,147,147,159,159,162,162,170,170,170,190,193,203 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/OfflineManager.kt` | 149 | – | – | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/ParallelDownloadInput.kt` | – | – | 64,143,149,166,168,187,202 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/PermissionPresetStorage.kt` | – | – | – | 25 | – | 12O,13O,33O | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/SafeZip.kt` | – | – | 15,18,19,37,65,100,100,125,125,125 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/TextFileClassifier.kt` | – | – | 37 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/UrlMetadataFetcher.kt` | – | – | 19,19,19,19,19,23,23,23,23,23,27,31,31,31,31,31,35,35,35,35,35,39,39,39,39,39,43,43,43,43,43,47,47,47,50,51,115,116,117,122,123,124,125,136,142,147 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/WakeLockCompat.kt` | – | – | 24 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/WebDownloadTransfer.kt` | – | – | 119,196 | – | – | – | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/ZipProjectImporter.kt` | – | – | 200,201 | – | – | 121C | – |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/WebToAppApplication.kt` | – | – | 242,249,253,257,265,273,281 | – | – | – | – |

**webtoapp/shell · 2 个命中文件**

| 产品仓相对路径 | N | G | I | J | D | W | B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `libraries/webtoapp/upstream/shell/build.gradle.kts` | – | – | 363,364,365,366,367,448,450,456,462,462,465,471 | – | – | – | – |
| `libraries/webtoapp/upstream/shell/src/main/java-overrides/com/webtoapp/core/autostart/ScheduledStartReceiver.kt` | – | – | 31 | – | – | – | – |

</details>

## 3. 制度性与根因诊断

**同样的 Long 有三种契约。** 日历目标和跨启动证据必须保留绝对时间。一次操作的预算只看进程内的经过时间，Android 需要计入休眠时用 elapsedRealtime。只累计 CPU 唤醒时间才考虑 uptimeMillis。展示文本在界面边界按用户区域和时区生成，不向协议反向喂值。现在各 owner 分头拼接日期、捕获异常或计算差值，类型系统难以区分。已有可借鉴的分流见 `apps/android/src/main/java/com/kiyori/data/engines/CodexQuotaRepository.kt:135–137`、212–216，refresh 将 nowMono、nowWall 一并传入 isFresh。只借鉴分工，不照搬异常时将墙钟作为单调时钟的处理。为测试注入时钟即可，不在进程间增设时间服务。

**单例化不能证明线程安全。** `libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt:1021–1029` 的 STANDARD_DATE_FORMAT 用 ThreadLocal、Locale.US、GMT 且关闭宽松解析。`apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:58–59` 的 dateFormat 在 478、488 行 drainPendingLogsSync 中使用，103–108、448 行可见单线程执行器。另一个 startupFileDateFormat 在 389 行另有调用点，应单独追踪，不能对整个类认证。已有 `ci/script/check_architecture_boundaries.py:9042–9057` 固定了部分日志格式与取时字面量，改动前应先拆分协议约束和实现约束。

**失败出口需要保留语义。** 参数校验、外部资源失效、服务无结果、部分提交以及协程取消有不同后果。Result 的 getOrThrow 可让外层统一处理失败，getOrNull 也可能丢失可诊断原因。只要求减少符号会把“可见错误”改成“空集合成功”。例如 `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechHttpTranscription.kt:45–56` 的 parseText 对普通响应检查字段类型，Deepgram 直接取 channels 和 alternatives 第 0 项，空数组会抛解析异常。应验证错误能否到达任务出口，不能合成空转写成功。依据 `CONTEXT.md:69`、`docs/doc-src/contracts/legado_md3_reading.md:72–80`，阅读源、书架和目录的结果判定仍在阅读进程。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F34-01` | P1 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:310` parseDateTime | 排程可接受错误日期或忽略尾部，保存成功不保证排程受理 | 持久时间语法与状态分离 | 高 | 需兼容设计 |
| `F34-02` | P1 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:271` withExclusiveMaintenance | 墙钟回拨延长禁止写入窗口，前拨可能提前中止 | 租约等待计时 | 中 | 需兼容设计 |
| `F34-03` | P1 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:895` launchMihomoProcess | 核心探活可提前报错并停进程，或远超预算 | 就绪轮询计时 | 中 | 否 |
| `F34-04` | P1 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt:74` importByJson | 书架项类型延迟失败可能留下部分写入，部分非法项会跳过后报成功 | 泛型擦除与提交边界 | 中 | 需兼容设计 |
| `F34-05` | P1 | `libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt:334` toNewUrl | 旧书源缺内层分隔符可中断整批转换，恢复路径亦复用 | 嵌套分段越界 | 中 | 需兼容设计 |
| `F34-06` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/association/FileAssociationActivity.kt:251` importBook | 树目录和输出流空值落入泛化错误，目录失效与写入失败混淆 | 平台可空值与错误路由 | 中 | 需兼容设计 |
| `F34-07` | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt:99` readCachedParams | 同一凭据下回拨可使网页参数负龄命中 | 进程内 TTL | 低 | 否 |
| `F34-08` | P2 | `libraries/reader/app/src/main/java/io/legado/app/model/Debug.kt:71` log | 把耗时当日期，受时区偏移、整小时回绕和调时影响 | 诊断计时与显示混用 | 低 | 否 |
| `F34-09` | P2 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/files/ProjectFileManager.kt:371` TIME_FMT | 文件面板和工具共用可变格式器，跨线程并发及区域切换有条件风险 | 共享对象生命周期 | 中 | 需兼容设计 |

### F34-01 工作流的输入、展示与受理

`apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt:55–75` 用当前日历初始化，仅按带秒的空格格式读取，异常后保留日历初值。442–453 行 String.format 用 currentLocale 写入 specific_time。调度侧 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:300–320` 依次尝试 T 分隔、带秒、到分钟和纯日期四种模式，没有关闭宽松解析或要求消费全串。比如已有纯日期可由调度侧接受，重新编辑时却可能显示当前时间。非闰年 2 月 29 日、附偏移量文本会遇到归一化或只取前缀的风险。不同区域下年份体系、数字字形是否受 Android 实现影响留待实测。

同文件 129–171 行 scheduleOneTimeWorkflow 会拒绝异常和过去时间，按目标 epoch 减当前 epoch 求初始延迟是合理用法。但 `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:236–252` 的 createWorkflow 先写文件，再忽略 scheduleWorkflow 的布尔返回值。536–559 行可返回 false。577–579 行重排先撤旧，597–605 行查询有异常到 null 的保护，因此不宣称预览必崩。无效更新不能先撤去有效计划，已写文件却调度失败时必须明确区分“保存完成”和“未排程”，不能引导重复创建。WorkManager 入队和实际准点执行仍是两个验收项。

### F34-02 恢复的五秒预算

`apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:439–451` 的 restoreFromBackupFileInternal 进入排他维护后才关库、交换文件。协调器 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:256–284` 先置 ENTERING_MAINTENANCE、取得写锁，后用 111 行的 5,000 ms 常量每 5 ms 轮询挂起写租约。若租约仍在且第 1 秒回拨 120 秒，墙钟剩余预算从约 4 秒变为约 124 秒。若前拨超过剩余预算，可能抛 DataMaintenanceInProgressException。此预算从获取锁后开始，不能声称五秒涵盖锁等待、复制或恢复全程。

已有保护包括中断标志恢复、280 行二次检查、318–333 行 finally 解锁并保留恢复或重启要求。没有证据表明未排空也会覆盖文件。仅替换等待时间来源，608、640、689 行 updatedAtMs 仍写绝对时间。`docs/doc-src/contracts/platform_storage.md:19–23` 的恢复意图、回滚副本和跨进程验收条件不变。

### F34-03 代理核心的十二秒预算

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:774` 的 startProcess 在 801 行委托 launchMihomoProcess。251 行定义 12,000 ms，895–909 行在进程仍活着时检查控制器，存在 TUN 时还需其就绪，每轮休眠 120 ms。某轮探测未就绪、下一轮前墙钟前拨超过预算即可走 CORE_START_FAILED，945–954 行会停进程、清理工作目录和重抛。回拨则可能拖长等待，进程退出会提前结束。保持 889 行 startedAtEpochMillis 用于绝对时间，单独在循环入口采样单调起点。单次探测和线程调度也可能超时，不能把循环条件当作硬实时上界。

### F34-04 JSON 数组成功解码后的书架写入

`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt:1388–1414` 两个 importBookshelf 入口都在 execute 内 getOrThrow，有 onError、onFinally。对应 `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt:33–64` 也用 runCatching 包裹 URI 和文本入口。关键在 `libraries/reader/app/src/main/java/io/legado/app/utils/GsonExtensions.kt:70–79` 的 fromJsonArray 只向 TypeToken 传 T::class.java，T 为 Map 时未保留 String 值约束，并过滤 null。回到 use case 74–105 行才按 String 读取 name、author，逐项检索并写库。

混合数组若先有可入库项，后有 name 为嵌套对象的项，取值处可能才发生类型转换异常。未见该循环包含整批事务，不能把 onError 解释为零写入。缺 name 会直接跳过，只有空名项的数组也可走成功。另有 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/WebBook.kt:475–492` 对协程活性做保护，未匹配也走失败结果。调用者 88 行 getOrNull 丢弃原因，需区分无匹配、解析失败、取消，保留已有重复项跳过和分组规则。仅在导入本地验证完整形状，禁止改公共 Gson 辅助函数影响所有书源。

### F34-05 旧备份的两层分隔符

`libraries/reader/app/src/main/java/io/legado/app/ui/config/backupConfig/BackupConfigScreen.kt:97` 交给 importUri。`libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt:106–109` 先转换再批量插入，162–189 行逐项经 fromOldBookSource 映射搜索和发现地址。331–334 行检查的是外层竖线段数，若第二段只有 charset 而没有等号，内层 split 仅一个元素。41–49、74–82 行的 onFailure 已可提示失败。不能据此称进程崩溃或该批书源已部分插入。另一路 `libraries/reader/app/src/main/java/io/legado/app/help/storage/Restore.kt:178–190` 仅在标准书源读取未取得列表且旧文件存在时转入此路径，此前可已处理书组。故需在恢复开始写数据前预检实际选中的旧格式。不允许吞掉坏条目继续报成功。

### F34-06 至 F34-09 的保护与触发条件

- **F34-06**　`libraries/reader/app/src/main/java/io/legado/app/ui/association/FileAssociationActivity.kt:228–271` 从保存的目录 URI 进入 IO，treeDoc 为空时在 251 行早于 checkWrite 抛错，266 行写流可能为空。293–307 行只对 InvalidBooksDirException 保留 pendingImportUri 并引导重选，其他错误走提示后结束。现有 createFile 已有显式空值分支。不能把输出流缺失、提供方暂时失败或取消都归成目录授权丢失。另见 `libraries/reader/app/src/main/java/io/legado/app/utils/FileDocExtensions.kt:87–108` 的 fromUri，downloads 分支使用 lastPathSegment、toLong、列下标和返回 URI，非 content 分支假设 path 可用，须分别验证来源。
- **F34-07**　`apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoSpeechProvider.kt:15–23`、32–36 行复用惰性客户端。`apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt:92–107` 持锁按 cookieKey 隔离，33 行定义 30 分钟。35 分钟后若墙钟回拨 60 分钟，年龄为负 25 分钟仍可命中。121–128 行仅未命中才取新参数，252–260 行会使未启动的会话参数失效，不能推导凭据越界。按 `docs/doc-src/contracts/speech_transcription.md:33–36` 过期失败不切游客，不重发已开始的请求。
- **F34-08**　`libraries/reader/app/src/main/java/io/legado/app/model/Debug.kt:37–42`、65–75、84–90 行 log 与 replaceSession 已同步，时间格式器不存在据此可证的并发竞态。两次墙钟差分别生成 elapsedMillis、日期化的消息前缀。时区为 UTC+05:30 时 1 秒的差值作为 epoch 日期可显示第 30 分钟，超过一小时只显示分钟分量。用同一次 elapsed 采样算总分钟、秒和毫秒，timestamp 继续写 epoch。
- **F34-09**　`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/files/ProjectFileManager.kt:336` 的 FileInfo.formatTime 调用伴生对象 TIME_FMT。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/AgentDrawer.kt:491` 和 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/ListFilesTool.kt:22–28` 均调用它，后者经 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/ToolRegistryFactory.kt:88` 注册。格式器缓存了创建时的区域和时区，未见同一锁。两个入口是否并行执行、适配后是否保留需验证。`libraries/webtoapp/build.gradle.kts:11–18`、34–39 行表明正式输入经过生成，不能直接把快照当成产物。

## 5. 分阶段打磨与重构方案

以下 T34-xx 与同号发现、验证一一对应。每行列明独占的生产文件，测试归同一单号，新增测试类按第 8 节过滤名放到各模块 src/test/java 下与首个生产文件相同的包中，已有类复用。文件外调用点只作只读验收锚点。可在各模块使用参数注入，不共享跨模块单例。若其他专项已领取相同文件，按文件串行合并，重新核对行号。

| 工单 | 独占文件 | owner、变更接口与收益 | 回滚边界 |
| --- | --- | --- | --- |
| Phase 1 低风险快赢 T34-02 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt` | 协调器内部抽取 awaitLeaseDrain(nowElapsedMs, sleep)，取差值比较 5,000，保留锁内准入、中断和最后复查。隔离调时 | 恢复等待函数，绝不回退已持久化的恢复要求 |
| Phase 1 T34-03 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt` | launchMihomoProcess 局部用 elapsedRealtime 标记开始，探测前复查预算，休眠至多为剩余时间。保留 TUN 和进程存活门禁 | 回退轮询代码，沿用现有停核及清理流程 |
| Phase 1 T34-07 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt` | 客户端注入 nowElapsedMs，锁内同时更换写入与读取，年龄在 0..TTL 才命中，保持原等号语义 | 回退整个读写对，丢弃实例内旧参数，不动账号 |
| Phase 2 核心治本 T34-01 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt`、`apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt`、`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt` | Scheduler 提供 parseSpecificTime(raw, zone) 与按现有格式序列化的函数。编辑器、预览与调度共享。Repository 在写入和撤旧前验证已启用触发器，显式区分未启用、非法、调度拒绝和已请求。保留已保存事实 | 先落兼容读，再改写端。新旧往返不等价则暂停上线，保留原始配置与已排工作，不自动重投 |
| Phase 2 T34-04 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt` | 阅读 use case 用 decodeEntries(json) 逐项检查对象与字段类型，先验证后检索，保留作者可缺省、重复跳过。返回已提交数、跳过与失败类型，ViewModel 使用原消息出口。取消继续抛出 | 回退解析与呈现对，保留已入库项，按原主键复核，不整批重播 |
| Phase 2 T34-05 | `libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/storage/Restore.kt` | 阅读恢复 owner 将 parseOldSources 与 insert 分开，内层分段校验后再取值，先固化既有多段、JS、POST 语义。标准格式优先，旧格式同一份解析结果预检后交给原 DAO。失败指出条目序号和字段 | 回退转换和预检，不覆盖源备份，不自行清库或切换来源 |
| Phase 2 T34-06 | `libraries/reader/app/src/main/java/io/legado/app/ui/association/FileAssociationActivity.kt`、`libraries/reader/app/src/main/java/io/legado/app/utils/FileDocExtensions.kt` | 阅读入口在 I/O 边界检查树、路径、下载 ID、游标列和流，目录失效走现有重选分支，其余显式失败，取消不发提示。避免未成功复制仍提交书籍 | 还原分支，保留原授权与目标文件。已写一部分时禁止自动删除或重试 |
| Phase 3 长尾清债 T34-08 | `libraries/reader/app/src/main/java/io/legado/app/model/Debug.kt` | Debug 会话重置单调起点，formatElapsed(ms) 用整数运算，保留已有前缀样式和事件字段，消除时区偏移 | 同步回退起点与消费端，不改历史日志 |
| Phase 3 T34-09 | `tools/webtoapp/integration.py` | WebToApp 的既有适配阶段核对上游 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/files/ProjectFileManager.kt:336` 和 371 两处输入，限定主工作台。优先在允许的适配边界把格式器改为每次调用局部变量，保留样式。若该适配不属于许可范围则停止该工单，走正式上游评审 | 撤回单项适配并重新核验来源，不直接改生成目录、来源锁或独立壳 |

排程改动先收集脱敏历史样本。旧四种形状要求全串匹配、严格日历合法性和同一明确的本地时区解释。先验证旧本地数字与历法能无歧义还原，再考虑以 Locale.ROOT 固定同一数字布局。遇到无法判定的年份、夏令时缺口或重叠时保留原文并报告，不静默改为 UTC 或当前时间。不要扩充协议接受范围。`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:64–80` 对未启用也返回 false，故不能把所有 false 改为失败。

## 6. 兼容性、风险与红线核对表

| 边界 | 只读核对与禁止事项 |
| --- | --- |
| 产品及构建 | 保持原生 Kotlin/Compose、现有 Rust/JNI，自有应用和辅助 APK 固定 0.1.0 / 1。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo 离线能力及 `apps/android/libs/office-runtime-arm64`、local.properties、work/。缺少未跟踪 AAR 或本机输入属于验证条件 |
| 固定标识白名单 | 保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/` Java/AIDL、JNI 签名、native 协议、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`。保留 ObjectBox 版本和 UID 备份，不修改数据库、备份和既有时间字段单位 |
| 进程与所有权 | 阅读进程不反依赖 :app。保留 :nightmare 原版 MainActivity、HarnessViewModel、执行器及命名空间。:webtoapp:shell 不混入宿主。遵守 `docs/doc-src/contracts/webtoapp_packaging.md:6–9` 的锁定与补丁审查，不绕开哈希校验。libraries/terminal 独立。时钟参数无业务状态，UI 不写第二份排程、书架、网络、日志或凭据 |
| 兼容格式反例 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt:1359–1364` 已区分 UTC 输入和本地展示，1397、1408–1410 行排序另解析并以 0 表达失败。六位小数在 Android 不同实现的解析精度须用历史样本核对，禁止从桌面 JVM 推定必定错位。本工单不改兼容层 |
| 文档与隐私 | 不改 README.md 或 README.en.md。如将来确需改，先记录目标读者、理由、权威来源、排版验证、双语核对并核验两语。保留 docs/TODO/history/、许可证及恢复证据。错误只记类别、条目位置和必要状态，不写原始 URI、Cookie、响应体、书源或个人日志 |

**重启反例。** 设备开机第 8 小时写入 28,800,000 的 elapsed 值，重启后第 2 分钟读到 120,000，直接相减得到负值，按小于 TTL 判定会误命中。即使差值为正也不能证明属于同一启动周期。进程重建与设备重启不同，前者通常不重置 elapsedRealtime，但实例缓存仍应自然失效。持久目标和日志保留 epoch，跨启动后由原 owner 按其协议重新判断。对照 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:745` 的 hasValidToolCache 已检查缓存年龄非负。协议绝对时间不能全仓批量替换，单纯 coerceAtLeast(0) 也不能把墙钟变成单调钟。

## 7. 防退化制度与自动化守卫设计

1. **增量规则。** 以第 2 节路径、符号、表达式及所在函数为基线，行号只定位。后续 CI 用 Kotlin PSI 或 Android Lint 对变化函数解析接收者，跳过注释、JS 字符串、Map、测试断言和 JSON 写入。新增 N、G、I、J 需展示同一快照的支配条件、合法失败出口或契约测试。检查 split 外层 size 不能替代内层校验，挂起后再次读取可变字段要重新证明。getOrThrow 的 isSuccess 或外层明确转译可放行。不得用空 catch、getOrNull 或默认成功消除告警。
2. **时间规则。** 对 deadline 比较、while 条件、TTL 命中和耗时减法向后追溯局部变量与 System 方法引用，命中墙钟时要求说明是日历目标还是经过时间。单调值流入 Room、偏好、备份、跨进程协议和文件名时反查单位及生命周期。对格式器检查 object、companion、顶层 val、lazy 和被捕获字段，只有局部、不变实现、同锁全覆盖或线程隔离可放行。对协议解析检查完整消费、历法、时区和无效日期。展示端允许用户 Locale，配置变化时核对重建。
3. **合入与撤销。** 先在变更范围告警，对已验证的九条路径逐个升级为阻断测试，豁免记录 owner、依据、样例和复核条件。存量词法数不作清零目标。时钟测试注入独立 wall 与 elapsed，等待用假睡眠推进。失败样例只用合成数据，逐单回退代码后重跑同号验证，禁止从日志恢复或复制真实账号、工作流和书籍。

## 8. 后续实测与 `verification_pending` 清单

以下均为未来开发环境的建议命令，需先按工单补齐定向用例并备齐受保护输入。模块见 `settings.gradle.kts:43–57`。仅执行过滤命令不代表设备、生成适配或跨进程验收通过，须确认实际发现并执行了用例。本轮未执行任何一项。

| 验证 ID | 状态 | 建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V34-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkflowSpecificTimeContractTest"` | 四种旧格式在中、英、阿拉伯和泰语环境读写往返。无效日期、尾随内容、夏令时歧义失败可见。旧排程不被非法更新取消，未启用和调度拒绝分开。隔离设备复核重启前后的目标瞬间及实际 WorkManager 受理 |
| V34-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MaintenanceLeaseClockTest"` | 写租约跨调时 ±120 秒，5 秒单调预算后仍占用则不进 block。排空、中断、恢复未完成、成功锁至重启逐项验收，单独核对多进程写屏障及旧日志可读 |
| V34-03 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MihomoReadinessClockTest"` | 假进程与本地探针覆盖控制器、TUN、主动退出、休眠、前后调钟。12 秒后不再发起新轮询，超时只清理当前代一次，无静默直连。设备另量单探针开销 |
| V34-04 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*ImportBookshelfShapeTest"` | 测混合类型、空对象、null 项、重复项、空作者、取消和后续服务失败。非法形状在首次写入前失败，合法写入后发生的失败能区分部分完成，加载态释放，无重复导入 |
| V34-05 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*LegacySourceParsingTest"` | 合成旧书源覆盖无等号、空段、多段、JS、POST、合法字符集，标准格式优先。普通导入与恢复同判，坏旧源不触发提前写库，原件不变 |
| V34-06 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*FileAssociationFailureTest"` | 文档提供方夹具覆盖失效目录、空流、缺列、无效下载 ID、写入中断和取消。仅目录失效保留重选，不误入库。隔离设备复核 SAF 授权撤销 |
| V34-07 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*DoubaoAsrClientTest"` | 扩展既有 `apps/android/src/test/java/com/kiyori/runtime/api/speech/DoubaoAsrClientTest.kt:28` 的 fixture。覆盖 TTL 前、等于、超过 1 ms、墙钟回拨、换凭据及实例重建，登录过期不改游客，无外网和凭据输出 |
| V34-08 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*ReaderDebugElapsedTest"` | 同一事件的前缀与 elapsedMillis 一致。UTC、UTC+05:30、超过 60 分钟、回拨、会话更换均不漂移。绝对时间仍能排序和展示 |
| V34-09 | verification_pending | `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*ProjectFileTimeTest"` | 先核对生成输入及来源锁，再以屏障并发调用 UI 和工具对应格式化路径，与各自独立实例逐条比对。变更 Locale、时区后无过期缓存，独立壳与宿主包边界不变 |

### 可核验源码摘录

#### F34-01 · WorkflowScheduler.parseDateTime

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:310-313`

```kotlin
                val sdf = SimpleDateFormat(format, Locale.getDefault())
                val date = sdf.parse(dateTimeStr)
                if (date != null) {
                    return date.time
```

命中可解析前缀就可返回，仍需校验严格日期及全串消费。G262 的 W036 仅负责 Android 应用内工作流，CI 准备归 W001，不能按“工作流”一词合并两条执行链。

#### F34-02 · withExclusiveMaintenance 的 drainDeadline

`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:271-272`

```kotlin
            val drainDeadline = System.currentTimeMillis() + LEASE_DRAIN_TIMEOUT_MS
            while (activeSuspendWriteLeases.get() > 0 && System.currentTimeMillis() < drainDeadline) {
```

有挂起写租约时，墙钟变化能改变排空等待时长。只核锁内等待预算，保留末次租约复查和恢复记录的绝对时间。

#### F34-03 · launchMihomoProcess 的 controllerReady

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:895-898`

```kotlin
            val deadline = System.currentTimeMillis() + READINESS_TIMEOUT_MILLIS
            var controllerReady = false
            while (System.currentTimeMillis() < deadline && process.isAlive) {
                if (controllerVersionIsReady(active) && (tunSession == null || controllerTunIsReady(active))) {
```

未就绪且进程存活时，调时会影响下轮探测的准入。预算应按单调耗时计算，控制器与可选 TUN 的就绪条件仍须成立。

#### F34-04 · ImportBookshelfUseCase.importByJson

`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt:74-79`

```kotlin
        val books = GSON.fromJsonArray<Map<String, String?>>(json).getOrThrow()

        withContext(Dispatchers.IO) {
            books.forEach { bookInfo ->
                val name = bookInfo["name"] ?: ""
                val author = bookInfo["author"] ?: ""
```

数组解码与逐项读值分开，缺名转为空串，值类型不符可能在处理后项时才暴露。用正确首项和错误尾项检查首次入库前是否已完成整批形状验证。

#### F34-05 · ImportOldData.toNewUrl 的 charset

`libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt:331-335`

```kotlin
        var urlList = url.split("|")
        url = urlList[0]
        if (urlList.size > 1) {
            map["charset"] = urlList[1].split("=")[1]
        }
```

外层段数检查不能保证内层存在第二段。旧格式缺少等号应在提交前明确报错，已有失败处理限制了对进程崩溃的推断。

#### F34-06 · FileAssociationActivity.importBook 的 treeDoc

`libraries/reader/app/src/main/java/io/legado/app/ui/association/FileAssociationActivity.kt:249-252`

```kotlin
                        val treeDoc =
                            DocumentFile.fromTreeUri(this@FileAssociationActivity, treeUri)
                        if (!treeDoc!!.checkWrite()) {
                            throw InvalidBooksDirException(
```

树对象为空时先触发非空断言，无法到达显式目录异常分支。验收需区分目录失效与权限检查明确返回不可写。

#### F34-06 · importBook 的 openOutputStream

`libraries/reader/app/src/main/java/io/legado/app/ui/association/FileAssociationActivity.kt:266-268`

```kotlin
                                contentResolver.openOutputStream(doc.uri)!!.use { oStream ->
                                    inputStream.copyTo(oStream)
                                    oStream.flush()
```

即使目录可写，目标流仍可能为空。核对复制未完成时不提交书籍，不因提供方临时失败而误判目录失效。

#### F34-07 · DoubaoAsrClient.readCachedParams

`apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt:99-103`

```kotlin
        if (System.currentTimeMillis() - entry.cachedAtMs > SESSION_CACHE_TTL_MS) {
            cachedSessionParams = null
            return@synchronized null
        }
        entry.params
```

同一缓存身份下，负龄未触发过期分支。读写应共用单调时基，验证负龄拒绝与恰等于 TTL 的既有边界。

#### F34-08 · Debug.log 的 showTime

`libraries/reader/app/src/main/java/io/legado/app/model/Debug.kt:70-72`

```kotlin
            if (showTime) {
                val time = debugTimeFormat.format(Date(System.currentTimeMillis() - startTime))
                printMsg = "$time $printMsg"
```

仅在显示计时时将墙钟差值交给日期格式器，时区与小时回绕可影响前缀。核对非整点时区下的总分钟与事件耗时一致，事件时间戳仍用绝对时间。

#### F34-09 · ProjectFileManager.FileInfo.formatTime

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/files/ProjectFileManager.kt:336-336`

```kotlin
        fun formatTime(): String = TIME_FMT.format(Date(modifiedAt))
```

文件时间展示调用同一命名格式器。两个消费端实际是否并发、生成后的实现是否保留此调用均待核。

#### F34-09 · ProjectFileManager.TIME_FMT

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/files/ProjectFileManager.kt:371-371`

```kotlin
        private val TIME_FMT = SimpleDateFormat("MM-dd HH:mm", Locale.getDefault())
```

伴生对象在初始化时固定默认区域，复用可变格式器。只读核对来源，按 R48-04 保留上游、来源锁和独立壳，禁止直接修改快照或生成目录。
