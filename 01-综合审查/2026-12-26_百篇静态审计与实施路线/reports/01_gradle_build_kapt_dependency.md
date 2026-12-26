---
id: "01"
wave: 1
title: "Gradle 构建速度、KAPT→KSP 与 18 模块依赖目录治理"
category: "构建提速、测试深度加速、多进程启动与 IPC 底座"
scope: ["settings.gradle.kts", "build.gradle.kts", "gradle.properties", "gradle/", "buildSrc/", "apps/android/", "apps/codex-runtime/", "apps/antigravity-runtime/", "libraries/", "tools/webtoapp/", "tools/android/check_environment.py", "ci/", ".github/workflows/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-blueprint-c-docs-standard", "20261226-wave0-perf-startup-apk"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 6
verification_pending_items: 10
---

# 01 Gradle 构建速度、KAPT→KSP 与 18 模块依赖目录治理

先收紧生成任务的输入输出，再按任务图缩小壳构建和阅读测试扫描的触发范围。宿主 Room 可以做单处理器 KSP 对照实验，ObjectBox 继续走现有 KAPT 链。未测得构建耗时、依赖最终选择或缓存命中率，不能承诺加速幅度。

导航　[范围](#1-审计目标范围前置基线与扫描方法) · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [实测](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

目标是识别配置、注解处理、制品准备和增量失效的可控成本，保持当前 APK、数据和互操作合同。范围限主构建，未开发功能，未升级依赖。`completed` 仅指静态审计完成。本地 `F:\Project\Kiyori` 与 `F:\Project\Kiyori-Reports` 均为 main，SHA 见页首。未调用 Wrapper、构建、测试、Lint、仓库脚本、安装或联网，未读本地凭据。产品路径相对 Kiyori，既有报告路径相对报告库。

**已有基线与增量。** 核对 `04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md:1324`、`10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.md:53` 的模块表纠偏，以及 `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:877` 的收缩与载荷边界。文档数量同步、R8 和 APK 瘦身仍归原专题。本轮重新展开模块、坐标和生成器，重点检查编译图与宿主运行图差异、任务输入、缓存与可回滚迁移。遵循 `AGENTS.md:39`、`CONTEXT.md:154`、`docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:97`、`docs/doc-src/contracts/webtoapp_packaging.md:57` 和 `ci/README.md:105`。

**复查步骤。** 对照 `git rev-parse HEAD`、`git --no-optional-locks status --short --branch`、`git ls-tree HEAD libraries/terminal`。以 `settings.gradle.kts:26` 至 `settings.gradle.kts:60` 的 include 和 projectDir 为两组集合，逐 ID 匹配，读取映射目录下脚本。父仓 `libraries/terminal` 只见 gitlink `5bbe6bd5ecf55c0101cbfd595a78ae1ea6579dcb`，不进入子仓，不将不可见计零。`buildSrc` 单列。`apps/android/src/main/assets/templates/android/gradle/libs.versions.toml` 与 `tools/shower/gradle/libs.versions.toml` 未导入根构建，锁定上游 Gradle 脚本只作生成来源。忽略的 Office、AAR、本地配置等不作缺陷。

按 `git ls-files` 限定跟踪路径，以 `rg -n` 和 PowerShell 逐行核对。下表插件数匹配 `^\s*(?:alias\(|id\()`，工程边匹配 `^\s*\w+\(project\(`，注册点匹配 `tasks\.register`，处理器配置匹配 `^\s*(?:kapt|ksp)\(`。GAV 指以数字开头的显式版本字符串，匹配 `"([\w.-]+:[\w.-]+):([0-9][\w.-]*)(?:[:@][^"]+)?"`，每命中行一次，含测试、条件分支、平台与 protoc 分类器，排除变量版本和无版本 BOM 成员。TOML 按 `[libraries]` 的 module 或 group:name 归一，用 version 或 version.ref 回查，缺显式版本单列。统计的是声明，不等于 Gradle 最终解析数或实际执行任务数。

## 2. 现状量化画像与热点分布

15 行 include 展开 18 个 ID，18 行目录映射。下表第二列行号属 `settings.gradle.kts`，路径列锚点指向各脚本的应用插件。可读脚本均为一模块一文件，4 个应用、13 个库。异版指同 GA 在根目录有可比的显式版本且不同。

| 模块 | 映射行 | 构建文件与锚点 | 文件数 | 行数 | 插件 | 工程边 | 注册点 | GAV／异版 | KAPT／KSP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `:app` | 43 | `apps/android/build.gradle.kts:28` | 1 | 1822 | 6 | 12 | 16 | 0／0 | 3／0 |
| `:dragonbones` | 44 | `libraries/dragonbones/build.gradle.kts:4` | 1 | 74 | 2 | 0 | 0 | 0／0 | 0／0 |
| `:terminal` | 45 | `settings.gradle.kts:45` → `libraries/terminal` | 不可见 | — | — | — | — | — | — |
| `:mnn` | 46 | `libraries/mnn/build.gradle.kts:6` | 1 | 103 | 1 | 0 | 0 | 0／0 | 0／0 |
| `:llama` | 47 | `libraries/llama/build.gradle.kts:4` | 1 | 68 | 1 | 0 | 0 | 0／0 | 0／0 |
| `:mmd` | 48 | `libraries/mmd/build.gradle.kts:4` | 1 | 67 | 1 | 0 | 0 | 0／0 | 0／0 |
| `:fbx` | 49 | `libraries/fbx/build.gradle.kts:4` | 1 | 66 | 1 | 0 | 0 | 0／0 | 0／0 |
| `:showerclient` | 50 | `libraries/shower/build.gradle.kts:4` | 1 | 37 | 1 | 0 | 0 | 0／0 | 0／0 |
| `:quickjs` | 51 | `libraries/quickjs/build.gradle.kts:4` | 1 | 57 | 1 | 0 | 0 | 0／0 | 0／0 |
| `:reader` | 52 | `libraries/reader/app/build.gradle.kts:7` | 1 | 349 | 7 | 2 | 2 | 3／1 | 0／2 |
| `:reader:book` | 53 | `libraries/reader/modules/book/build.gradle.kts:4` | 1 | 39 | 1 | 0 | 0 | 0／0 | 0／0 |
| `:reader:rhino` | 54 | `libraries/reader/modules/rhino/build.gradle.kts:4` | 1 | 45 | 1 | 0 | 0 | 0／0 | 0／0 |
| `:nightmare` | 55 | `libraries/nightmare/build.gradle.kts:5` | 1 | 139 | 2 | 0 | 2 | 3／0 | 0／0 |
| `:webtoapp` | 56 | `libraries/webtoapp/build.gradle.kts:6` | 1 | 235 | 3 | 0 | 6 | 38／23 | 0／1 |
| `:webtoapp:shell` | 57 | `libraries/webtoapp/shell/build.gradle.kts:5` | 1 | 484 | 2 | 0 | 5 | 32／19 | 0／0 |
| `:agent-runtime-contract` | 58 | `libraries/agent-runtime-contract/build.gradle.kts:4` | 1 | 36 | 1 | 0 | 0 | 0／0 | 0／0 |
| `:codex-runtime` | 59 | `apps/codex-runtime/build.gradle.kts:7` | 1 | 125 | 1 | 1 | 1 | 0／0 | 0／0 |
| `:antigravity-runtime` | 60 | `apps/antigravity-runtime/build.gradle.kts:6` | 1 | 126 | 1 | 1 | 3 | 0／0 | 0／0 |
| 可读合计 | 18 个映射 | 不含根与 buildSrc | 17 | 3872 | 33 | 16 | 35 | 76／43 | 3／3 |

**热点排序。** 按脚本行数，前五为 app、shell、reader、webtoapp、nightmare。`apps/android/build.gradle.kts:1487` 与 `apps/android/build.gradle.kts:1629` 覆盖 12 条 implementation 工程边。`libraries/reader/app/build.gradle.kts:237` 仅指向 book、rhino。`apps/codex-runtime/build.gradle.kts:120` 与 `apps/antigravity-runtime/build.gradle.kts:122` 各只指向 contract。`apps/antigravity-runtime/build.gradle.kts:23` 的 bash 和 `apps/antigravity-runtime/build.gradle.kts:31` 的 ACP 三文件同步、`libraries/webtoapp/build.gradle.kts:71` 的壳 APK 属文件或任务边，均另查。

**版本交集。** 根目录 92 个版本键、146 个库别名、145 个不同 GA，`gradle/libs.versions.toml:194` 的 Guava 有 Android/JRE 两个变体。reader 为 87、143、143。两目录 44 个共同 GA 中 35 个显式同版、8 个仅单侧显式（7 个 Compose 与 lifecycle-runtime-compose）、1 个显式异版。该异版为 `gradle/libs.versions.toml:57` 的 jsoup 1.24.1 与 `libraries/reader/gradle/libs.versions.toml:48` 的 1.16.2。`libraries/reader/app/build.gradle.kts:15` 使用非传递 readerParserInputs，`libraries/reader/app/build.gradle.kts:232` 引入重定位 JAR，宿主 `apps/android/build.gradle.kts:1692` 保留原 jsoup。两套 CommonMark 分组不同，`buildSrc/src/main/kotlin/com/kiyori/buildlogic/reader/ReaderMarkdownTransform.kt:40` 校验原件，不能按名称合并。

76 条 GAV 共 51 个 GA，43 条异版涉及 26 个 GA，7 条同版，26 条无根显式版本可比。WebToApp 两个脚本占 70 条，25 个 GA 重合，其中 24 个版本相同。唯一彼此不同的是 DataStore preferences，见下表。`libraries/reader/app/build.gradle.kts:309` 至 312 四条 ML Kit 用 readerLibs 版本变量，未算字面量。

| 家族 | 宿主依据 | 其他请求及边界 |
| --- | --- | --- |
| Room | `gradle/libs.versions.toml:50` 2.8.5 | `libraries/reader/gradle/libs.versions.toml:74` 同版，`libraries/webtoapp/build.gradle.kts:105` 三项 2.7.2，`libraries/webtoapp/shell/build.gradle.kts:440` 仅 runtime 2.7.2 |
| OkHttp、协程 | `gradle/libs.versions.toml:54` 5.5.1、`gradle/libs.versions.toml:75` 1.11.0 | `libraries/webtoapp/build.gradle.kts:116`、`libraries/webtoapp/build.gradle.kts:109` 为 4.12.0、1.7.3，壳见 `libraries/webtoapp/shell/build.gradle.kts:448`、`libraries/webtoapp/shell/build.gradle.kts:442` |
| DataStore | `gradle/libs.versions.toml:60` 1.3.0 | `libraries/webtoapp/build.gradle.kts:132` 1.2.1、`libraries/webtoapp/shell/build.gradle.kts:461` 1.0.0 |
| SLF4J | `gradle/libs.versions.toml:68` 2.0.20，`apps/android/build.gradle.kts:1736` 同时引用 API 和 simple | `libraries/reader/app/build.gradle.kts:235` API 1.7.36，需区分库本地测试与宿主绑定 |
| Compose | `gradle/libs.versions.toml:14` BOM 2026.09.00、train 1.13.0-beta01、Material3 1.5.0-beta01 | `libraries/webtoapp/shell/build.gradle.kts:433` 与 `libraries/webtoapp/shell/build.gradle.kts:437` 的 2026.06.01、1.5.0-alpha17 为 API23 独立合同，`tools/webtoapp/configure_build.py:66` 明示保留 |

**处理器链和基线。** `toolchains.json:16` 与 `gradle/wrapper/gradle-wrapper.properties:4` 对应 AGP 9.5.1、Kotlin 2.4.21、Gradle 9.9.2。根 `build.gradle.kts:22` 至 26 只声明 apply false。`settings.gradle.kts:14` 导入 readerLibs，`libraries/reader/gradle/libs.versions.toml:26`、`libraries/reader/gradle/libs.versions.toml:299` 的 KSP 2.3.12 由 reader 和 webtoapp 共用。

| 入口 | 处理器与输入 | 产物与风险边界 |
| --- | --- | --- |
| `apps/android/build.gradle.kts:31` | `gradle/libs.versions.toml:319` 的 com.android.legacy-kapt，`apps/android/build.gradle.kts:1617` 至 1622 为 kotlin-metadata-jvm 2.4.21、Room compiler 2.8.5、ObjectBox processor 5.4.2。三行中只有两个处理器 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:56` 的 31 个实体、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:91` 的 exportSchema=false、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1402` 的 schema 37 和紧随其后的 36 条迁移。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:30` 调用 MyObjectBox.builder() |
| `libraries/reader/app/build.gradle.kts:11` | AndroidX Room 插件 + KSP，`libraries/reader/app/build.gradle.kts:228` 的 Room 和 `libraries/reader/app/build.gradle.kts:244` 的 Glide 5.0.9，后者对应 `libraries/reader/app/src/main/java/io/legado/app/help/glide/LegadoGlideModule.kt:19` | `libraries/reader/app/build.gradle.kts:180` 指定 schemas、增量、expandProjection、generateKotlin=false，`libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:139` 为 133，`libraries/reader/app/schemas/` 有 133 个跟踪文件 |
| `libraries/webtoapp/build.gradle.kts:8` | KSP 直接挂 `libraries/webtoapp/build.gradle.kts:107` 的 Room compiler，未应用 Room 插件。`libraries/webtoapp/build.gradle.kts:48` 输出到 generated/schemas | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/database/AppDatabase.kt:22` 上游版本 47，`tools/webtoapp/integration.py:229` 在适配时移除破坏性回退，`libraries/webtoapp/build.gradle.kts:36` 消费生成源码。壳没有 KSP 声明 |

**构建逻辑。** `git ls-files 'buildSrc/src/main/*' 'buildSrc/src/test/*'` 分别得到 23、13 个文件。主源码 18 个 `*Task.kt` 各有一个 `@TaskAction`，文件首列注解统计为 3 个 `@CacheableTask`、9 个 `@DisableCachingByDefault`、6 个未显式选择（BuildMuslBridgeTask、GenerateShellStringsTask、GenerateWebToAppProtoTask、PrepareWebToAppTask、SyncNativeExecutableJniLibsTask、VerifyCodexRuntimeInputsTask）。另有 2 个 `@CacheableTransform`，不算任务。注解缺失不能推断每轮重跑。`gradle.properties:28` 至 32 已启并行、daemon、16 workers、构建缓存且禁止从 compile classpath 发现 KAPT 处理器。未见仓库显式开启配置缓存，用户级设置未知。`.github/workflows/android-build.yml:316` 的 --no-build-cache 要独立分组。

## 3. 制度性与根因诊断

**配置期解析与配置缓存必须分证。** `docs/TODO/ui_style_unification/index.md:72` 历史归因指向 ObjectBox 5.4.2。`build.gradle.kts:7` 及 `gradle/libs.versions.toml:86` 仍一致。本轮不复用历史日志充当当前栈，也不关闭告警。对根、17 个模块、buildSrc 构建脚本检索 `resolvedConfiguration`、`.resolve()`、`.singleFile`、`.asPath`、`.files`、`.elements`、`beforeResolve` 及配置回调。未找到第二处可静态确认的配置期 classpath 强制解析。AGP、KSP、Room、AboutLibraries 的插件实现未在本轮审计范围，不能据此排除。

- `apps/android/build.gradle.kts:327` 的两个净化输入共用一个 elements.map，`apps/android/build.gradle.kts:340` 在 doFirst 中取值。`libraries/reader/app/build.gradle.kts:25` 与 `libraries/webtoapp/build.gradle.kts:63` 分别延迟映射两项。`libraries/webtoapp/shell/build.gradle.kts:354` 枚举的是 mergeReleaseAssets 执行末尾的 outputs。五个映射点、布局 Provider.get() 和 NDK 属性求值均不足以证明配置期解析依赖。
- `apps/android/build.gradle.kts:1370` 的 shouldResolveConsistentlyWith 是宿主编译和运行版本一致性约束。`apps/android/build.gradle.kts:1808` 的 configurations.all 会积极配置容器，不能据此断言下载。`apps/android/build.gradle.kts:1473` 的 OkHttp JVM 替换只限单测。不能以消警为由移除它们。
- `libraries/nightmare/build.gradle.kts:90` 在 afterEvaluate 配置独立测试，base.get() 位于注册任务的配置体；它没有 reader 的目录扫描。`apps/android/build.gradle.kts:432`、`apps/codex-runtime/build.gradle.kts:10`、`apps/antigravity-runtime/build.gradle.kts:9` 读取本机配置，另有 `apps/antigravity-runtime/build.gradle.kts:17` 的锁文件解析。它们扩大配置输入，尚无证据证明导致缓存拒绝，禁止把内容打日志。

**约束缺口。** app 同时持有 Variant 接线、ZIP 字节检查和依赖净化，`AGENTS.md:39` 的任务归属尚未完全落地。WebToApp 的任务类和模块脚本由同一个显式适配器生成，修改产物会留下再次生成覆盖的风险。宿主编译图一致性没有自动延伸到被嵌入库的独立编译图、处理器和测试图。当前 `tools/android/check_environment.py:41` 只从根 TOML 核对 AGP、Kotlin，`tools/android/check_environment.py:62` 依赖根脚本字符串，`tools/android/check_environment.py:69` 的单层 glob 未覆盖嵌套模块。缺少基于 settings 的有效模块、例外和消费图联合校验。

## 4. 发现清单（Findings）

优先级依据可触发的产物错误、配置缓存落地阻塞及改造风险。未见已证实的数据损坏或阻断现行发布的 P0。P1 为优先消除的具体构建风险，P2 为成本、维护与需先验证的改造机会。

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F01-01` | P1 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateShellStringsTask.kt:34`、`tools/webtoapp/configure_build.py:61` | generate() 在执行期访问 project.rootProject，配置缓存存在明确不兼容调用，适配器会再生成 | 任务依赖未注入 | 中 | 需兼容设计 |
| `F01-02` | P1 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:38`、`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:58` | 同一输入树若有多个同 ABI 同名候选，会按遍历顺序覆盖，缺个别 ABI 也没有逐项检查 | 输入范围和产物唯一性 | 中 | 需兼容设计 |
| `F01-03` | P1 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt:23`、`libraries/webtoapp/shell/build.gradle.kts:336` | 删除或改名输入后，旧 Java 或壳资产有机会留在生成目录，影响增量与全新构建一致性 | 输出目录缺少镜像语义 | 中 | 需兼容设计 |
| `F01-04` | P2 | `libraries/reader/app/build.gradle.kts:100`、`libraries/reader/app/build.gradle.kts:145` | 无 --tests 且存在调试测试任务时，配置期查找任务并扫描测试源码，非测试请求也可能付费 | 测试分类耦合配置 | 中 | 否 |
| `F01-05` | P2 | `libraries/webtoapp/build.gradle.kts:69`、`libraries/webtoapp/build.gradle.kts:76` | preBuild 直接依赖 release 模板，可能扩大到不消费资产的编译请求 | 制品生产与消费接线过宽 | 中 | 需兼容设计 |
| `F01-06` | P2 | `apps/android/build.gradle.kts:1615`、`apps/android/build.gradle.kts:1622` | Room 与 ObjectBox 共用 KAPT，metadata 注释仍讲 2.8.4。仅拆 Room 仍要生成 KAPT stub，收益未知 | 缺少按处理器验收 | 高 | 需兼容设计 |
| `F01-07` | P2 | `libraries/webtoapp/build.gradle.kts:105`、`libraries/reader/app/build.gradle.kts:235`、`gradle/libs.versions.toml:50` | 43 条字面异版跨嵌入库和独立壳，缺少按最终消费图的例外清单 | 版本归属与图核验 | 中 | 需兼容设计 |
| `F01-08` | P2 | `apps/android/build.gradle.kts:393`、`apps/android/build.gradle.kts:708`、`apps/android/build.gradle.kts:1179` | 脚本闭包捕获辅助函数与常量，Debug 包有多个收尾读取者，配置缓存序列化及重复 I/O 待测 | 任务类型和输入边界 | 高 | 需兼容设计 |
| `F01-09` | P2 | `build.gradle.kts:68`、`build.gradle.kts:81`、`tools/android/check_environment.py:69` | 应用和库重复 finalizeDsl，脚本与检查器对模块深度和配置位置的假设不一致 | Convention Plugin 与守卫缺口 | 中 | 需兼容设计 |

### F01-01 执行期项目访问会随适配器再生

`libraries/webtoapp/shell/build.gradle.kts:322` 注册 generateShellStrings，`libraries/webtoapp/shell/build.gradle.kts:334` 将其挂在 preBuild。`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateShellStringsTask.kt:31` 至 45 的 @TaskAction 直接以 project.rootProject.file 求解释器路径，和 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareNightmareTask.kt:34` 在属性初始化时使用 project.objects 时机不同。即使任务命中 UP-TO-DATE 而绕过动作，也不能证明首次执行兼容。`tools/webtoapp/configure_build.py:39` 至 63 重新提取并写入三个任务，`tools/webtoapp/configure_build.py:95`、`tools/webtoapp/configure_build.py:185` 再写两份脚本。它是独立显式入口，未见每次构建都会运行。修复需在生成源与实物双向对证。

### F01-02 仅同一模块、同一变体输入树的同名候选可能覆盖

`libraries/webtoapp/upstream/app/src/main/cpp/CMakeLists.txt:56` 与 `libraries/webtoapp/upstream/app/src/main/cpp/CMakeLists.txt:61` 是两个不同目标。`libraries/webtoapp/build.gradle.kts:197`、`libraries/webtoapp/build.gradle.kts:209` 和 `libraries/webtoapp/shell/build.gradle.kts:378`、`libraries/webtoapp/shell/build.gradle.kts:390` 注册 node 与 Go 两种任务。`build.gradle.kts:62` 已按模块隔离，输出还按目标、variant 分目录，两个目标彼此不覆盖。问题在单次 sync() 扫描整个 `intermediates/cxx/<配置>`，只按文件名及祖父目录 obj 过滤。若该树同时存在两个配置散列目录，且各有 `obj/arm64-v8a/node_launcher`，两者均写同一 `arm64-v8a/libnode_launcher.so`。`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:46` 只拒绝完全空集。未见现场目录，未认定 AGP 已留下重复项。先限定当前生产任务的输出，再逐 ABI 校验唯一性，不能以最新时间戳消歧。

### F01-03 输入删除与仅覆盖写入不对称

`libraries/webtoapp/build.gradle.kts:39` 直接编译 generated/proto/java。五份跟踪 proto 由 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt:24` 在输出内展开 _include，随后对现存 proto 生成，未显式清走失效类型。其第 21 行还会对依赖提供的编译器执行 setExecutable，宜复制至私有临时目录后处理。壳 `libraries/webtoapp/shell/build.gradle.kts:336` 用 Copy 复制一个 PHP 路由文件与 web_extensions 下 15 个跟踪文件，源文件改名时目标旧文件缺少清理约束。反证是 `libraries/webtoapp/shell/build.gradle.kts:198` 的源码已用 Sync，`libraries/webtoapp/build.gradle.kts:70` 的模板也用 Sync，风险只针对上述两条路径。上游有锁，触发窗口主要是已审阅的来源更新、切换提交与复用构建目录。用临时夹具验证，不能直接改锁定上游。

### 其余热点的触发条件

- F01-04。按 `libraries/reader/app/build.gradle.kts:90` 的八类标记、区分大小写的 @Test 和原正则复核跟踪 Java/Kotlin。`libraries/reader/app/src/test/java` 有 470 文件、464 份含 @Test、42 份再命中标记，`libraries/reader/app/src/testComic/java` 为 8、8、0。合计 478 文件，本次检出大小 2,663,340 字节。`libraries/reader/app/build.gradle.kts:108` 在判断 @Test 前读全文。42 是候选文件数，不是实际测试类数或独立进程数。`libraries/reader/app/build.gradle.kts:130` 的 CLI 分支及缓存复用都可能绕开扫描。
- F01-05。`libraries/webtoapp/shell/build.gradle.kts:85` 启用 R8/资源收缩，`libraries/webtoapp/shell/build.gradle.kts:370` 指定输出名。preBuild 路径能引入独立壳 release，但依赖边不代表每轮都执行编译或压缩。需实测纯编译、JVM 测试与打包三种图。`libraries/webtoapp/shell/build.gradle.kts:352` 的 doLast 选择首个目录删 omni.ja；`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/WebToAppGeckoTransform.kt:20` 已在指定 AAR 排除该项，保留最终缺失断言，不能扩大排除范围。
- F01-06。`apps/android/build.gradle.kts:38` 至 46 固定 objectbox.modelPath 及相对输入，`docs/doc-src/dev-core/BUILDING.md:503` 记录错推 UID 路径的历史后果。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/Memory.kt:17`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/DocumentChunk.kt:13`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MemoryAutoSaveCandidate.kt:8` 中共六个 ObjectBox @Entity。不能用 reader 的 KSP 构建替代宿主两处理器共存验证。metadata 是处理器类路径辅助库，`docs/TODO/kiyori_architecture_refactor/21_quality_debt_and_stage4_readiness_manifest.md:333` 有历史兼容依据，当前仍需单独验证。
- F01-07 至 09。`apps/android/build.gradle.kts:1644` 和 `libraries/nightmare/build.gradle.kts:129` 各有 17 个 Compose 约束。`libraries/webtoapp/shell/build.gradle.kts:73` 的 3.22.1 声明按根 finalizeDsl 逻辑会被 `gradle.properties:38` 的 4.5.1 覆盖，真实命令待核，不能报已使用旧 CMake。17 个脚本均写 compileSdk 37 和 JVM_17，其中 8 个另写 compileSdkMinor 2，15 个 minSdk 26，例外为 `libraries/nightmare/build.gradle.kts:32` 的 31 与 `libraries/webtoapp/shell/build.gradle.kts:46` 的 23。app 5 个 doLast、1 个 doFirst 为源码位置，净化函数复用两次。`apps/android/build.gradle.kts:1150` 在两旁车都不存在时提前返回，不能把该分支算成每轮整包哈希。

## 5. 分阶段打磨与重构方案

以下均为待实施工单。为防多人同时改同一入口，文件只分配一次。表中 `T/` 指 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/`，`U/` 指 `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/`，`B/` 与 `C/` 分别是上述两目录的上级 `buildlogic/`。花括号逐项展开。括注“新增”指计划文件。生成器及其五项产物归同一负责人，后续阶段不再次分配。不同工单可以独立回滚，引用新别名或插件的消费者须在其提供方之后合入，回滚顺序相反。

### Phase 1（低风险快赢）

| 工单 | 独占文件清单 | 改法、收益和回滚 |
| --- | --- | --- |
| A 先冻结图谱，F01-06、07、09 | `ci/script/check_gradle_contracts.py`、`ci/test/test_gradle_contracts.py`、`ci/gradle_dependency_exceptions.json`（均新增），`.github/workflows/pr-check.yml`、`ci/README.md` | 先报告后阻断新增漂移，记录模块、GA、请求版本、图、理由、退出条件。保持现有全量检查，新增检查可单独撤回，不能降低原门槛 |
| B Proto 输出，F01-03 | `T/GenerateWebToAppProtoTask.kt`、`U/GenerateWebToAppProtoTaskTest.kt`（测试新增） | 注入 FileSystemOperations，临时目录分别放 protoc 副本、include 和本轮 Java，成功后仅对专属 output 做 sync。失败立即中断，不消费旧文件。移除改名残留并避免改动依赖缓存。回滚本任务与测试，在隔离输出重建 |
| C 别名供给，F01-06、07 | `gradle/libs.versions.toml`、`build.gradle.kts`、`libraries/nightmare/build.gradle.kts` | 首先添加等价 KSP、Roborazzi 三别名及工坊所需同版本别名，根 apply false 切到同值 KSP，readerLibs 仍供原消费者并校验同值。Roborazzi 仅测试域改引用。保留根 ObjectBox classpath、两类 finalizeDsl 与变换。回滚先撤消费者，再撤新增别名 |

### Phase 2（核心治本）

| 工单 | 独占文件清单 | 改法、收益和回滚 |
| --- | --- | --- |
| D 工坊生成源与实际任务，F01-01 至 03、05、07 | `tools/webtoapp/configure_build.py`、`libraries/webtoapp/build.gradle.kts`、`libraries/webtoapp/shell/build.gradle.kts`、`T/{GenerateShellStringsTask,SyncNativeExecutableJniLibsTask,BuildMuslBridgeTask}.kt`、`U/{GenerateShellStringsTaskTest,SyncNativeExecutableJniLibsTaskTest}.kt`、`ci/test/test_webtoapp_build_adapter.py`（三测试新增） | 分提交处理解释器注入、产物唯一性与壳 Sync、模板消费边、同值别名。每步同时更新生成器和相关产物，BuildMuslBridgeTask 仅核再生一致性。回滚对应生成源与实物，不回退上游锁 |
| E 阅读测试分类，F01-04、07 | `libraries/reader/app/build.gradle.kts`、`libraries/reader/gradle/libs.versions.toml`、`T/CollectReaderTestPatternsTask.kt`、`U/CollectReaderTestPatternsTaskTest.kt`（后两项新增） | 将源码分类延至测试任务依赖，保留任务名与 XML。ANTLR、commons-lang3、SLF4J 以原值入阅读目录，SLF4J 跨图差异单列。若覆盖率或 CLI 语义变化，撤回分类提交 |
| F 宿主构建与处理器，F01-06、08 | `apps/android/build.gradle.kts`、`T/{VerifyPlayerNativeInputsTask,VerifyDebugPlayerRuntimePackagingTask,VerifyDebugScriptProxyRuntimePackagingTask,InvalidateStaleDebugSidecarsTask,SanitizeDependencyJarTask}.kt`、`U/{PlayerPackagingTest,SanitizeDependencyJarTaskTest,DebugSidecarsTest}.kt`（上述五类、三测试新增）、`ci/test/test_player_assets.py`、`docs/doc-src/dev-core/BUILDING.md` | 先将闭包迁到类型化任务，独立验收再试 Room KSP，两次提交保持可分离。未获净收益仅撤处理器提交，恢复 KAPT Room 和原 metadata、生成目录接线；严禁以删库解决差异 |

**D 的接口与顺序。** GenerateShellStringsTask 声明 `@Input abstract val pythonExecutable: Property<String>`，注册时从根布局选择仓库 .venv 解释器，动作使用注入的 ExecOperations，保留所有显式参数和异常。同步任务增加 `expectedAbis: SetProperty<String>` 及来自本变体生产任务的 `binaries: ConfigurableFileCollection`，限定目标名，校验实际 ABI 集合及每组文件数均为 1 后再写输出。宿主 arm64，壳按 `libraries/webtoapp/shell/build.gradle.kts:61` 的四 ABI 与实测目标清单核对。若 AGP 无法公开精确输出，保留现有输入目录并显式拒绝歧义，禁止猜测。壳资产改为独占目录 Sync。模板通过独立 consumable 配置发布 release APK 文件及 builtBy，工坊以 resolvable 配置取单一输入，新增类型化任务，以 `SyncShellTemplateTask.outputDirectory` 接 `variant.sources.assets.addGeneratedSourceDirectory`。新增 `T/SyncShellTemplateTask.kt` 和 `U/SyncShellTemplateTaskTest.kt` 归 D。原 `preBuild` 模板边在证明所有打包变体都消费新目录后移除，prepareWebToApp 与 proto 前置保持。缺件必须失败，禁止消费历史 APK。

**E 的接口。** `CollectReaderTestPatternsTask.sources: ConfigurableFileCollection` 以相对路径记录双源码根与分类规则版本，稳定输出排序去重的 `patterns: RegularFileProperty`。原 Test 与热池任务使用同一输出构造可序列化文件过滤器，输入显式 dependsOn 并声明 patterns 作为输入，执行期按 class 相对路径匹配正集、补集及内部类。保留 --tests 原生分支、空集合原语义、forkEvery 和 jvmArgumentProviders。复用原任务配置时在追加互相依赖前冻结必要值，避免循环。不得在配置期调用 patterns.get().asFile.readLines()，不得用臆测任务名的字符串筛选排除间接请求。

**F 的接口。** 包检查以 RegularFileProperty 和 ListProperty 输入，固定上游哈希、ELF 对齐、许可证、组件、Mihomo、旁车失效语义保持。净化任务接单一 `inputJar`、`excludedPrefixes`、`expectedUnsafeEntries`、`outputJar`，保留事前引用检查、确定性排序和事后无残留检查，调用方使用 flatMap/builtBy。无输出校验显式禁构建缓存，保留四个 Debug finalizer。`ci/test/test_player_assets.py:174` 目前直接断言脚本文字，随实现迁移到真实类型及行为验证，禁止删断言消警。

随后在隔离候选中仅添加同版 KSP 插件，把 `kapt(libs.room.compiler)` 换为 `ksp(libs.room.compiler)`，用 `room.generateKotlin=false` 优先对齐 Java 生成方式，核对 DAO 空值性、类型转换、identity hash 与 generated sources 可见性。保留 `kapt(libs.kotlin.metadata.jvm)`、`kapt(libs.objectbox.processor)` 和全部 UID 接线。先验证 Kotlin 2.4 元数据依赖与 KSP/KAPT 相互引用；遇生成类不可见、两份实现、schema 差异或增量变慢就撤回。仅当单独实验确认 metadata 对剩余处理器无作用才另议移除，本方案不移除。工坊的 Room 2.7.2、OkHttp 与阅读 SLF4J 先原值别名化，再按图逐族审议，不随处理器试验升级。

### Phase 3（长尾清债）

| 工单 | 独占文件清单 | 改法、收益和回滚 |
| --- | --- | --- |
| G 小范围 Convention Plugin，F01-09 | `buildSrc/build.gradle.kts`、`buildSrc/settings.gradle.kts`、`buildSrc/README.md`、`B/AndroidLibraryDefaultsPlugin.kt`、`C/AndroidLibraryDefaultsPluginTest.kt`（类与测试新增）、`libraries/llama/build.gradle.kts`、`libraries/mmd/build.gradle.kts`、`libraries/fbx/build.gradle.kts`、`tools/android/check_environment.py`、`ci/test/test_android_toolchains.py` | 仅三库试行，把重复 SDK、Java 17 与 arm64 默认值归一。工具预检按 settings 枚举，先测后移除模块重复声明。回滚三个应用点与检查器后撤插件，根 finalizeDsl 仍生效 |

G 采用 `AndroidLibraryDefaultsPlugin : Plugin<Project>`，`pluginManager.withPlugin("com.android.library")` 后使用公开 LibraryExtension；`buildSrc/settings.gradle.kts:7` 已导入根目录，仅补 google() 和同版 AGP API 的 compileOnly、测试 classpath，保持 `buildSrc/build.gradle.kts:8` 的 JDK 27、JVM 17 与 Gradle 内置 kotlin-dsl。用 gradlePlugin 注册 `kiyori.android.library-defaults`，先核对 apply 时类加载，避免重复装载 AGP。不接管业务依赖、namespace、Compose、目标专属 CMake 参数和 app Variant。`libraries/llama/build.gradle.kts:29` 的 LLAMA_BUILD_COMMON、`libraries/fbx/build.gradle.kts:24` 和 `libraries/mmd/build.gradle.kts:24` 的差异留原处。根 native staging、sources、两种 Transform、terminal 统一覆盖维持原位。若 buildSrc 变更引起全局重配抵消收益，只以维护性和一致性验收，不宣称提速。

## 6. 兼容性、风险与红线核对表

| 边界 | 白名单与验收不变量 | 失败处置 |
| --- | --- | --- |
| 身份与版本 | `apps/android/build.gradle.kts:459`、`apps/android/build.gradle.kts:498`、`apps/android/build.gradle.kts:507` 的 com.ai.assistance.operit、com.kiyori、BuildConfig.OPERIT_MARKET_COMPAT_VERSION，保留 com.ai.assistance.operit.terminal、.clone 和签名分支。自有应用及辅助 APK 0.1.0 / 1，自有库 0.1.0；上游诊断版本独立 | 包名、签名、版本、JNI 或市场合同不符，撤对应接线 |
| 唯一 owner 与进程 | Kotlin/Compose、现有 Rust/JNI 不变。`:reader` 禁反依赖 `:app`，`:nightmare` 保留原 MainActivity、HarnessViewModel、执行器、命名空间与独立 JVM 测试，`:webtoapp:shell` 仅为导出模板。AI、UI、适配器不持第二份状态 | 发现宿主类泄入壳、跨进程服务或账号存储混用立即阻断；无替代模板 |
| 数据与协议 | 保护 `apps/android/src/compatibility/java/`、`apps/android/src/compatibility/aidl/`、JNI、native 协议、历史路由、`.operit/config.json`、Room 版本与迁移链、`apps/android/objectbox-models/default.json` 及 `apps/android/objectbox-models/default.json.bak`。不动 ObjectBox 5.4.2 | 用只读备份副本验收，差异阻断处理器切换，不清库、不重造 UID、不启破坏性回退 |
| 依赖与资产 | `apps/android/libs/office-runtime-arm64`、Ubuntu、FFmpeg、mpv、ONNX、Mihomo、Cronet、离线识别、Gecko 定向变换、POI 和 BC 净化、阅读 jsoup 与 Markdown 隔离、上游许可均保留。`libraries/terminal` 仅父仓边界 | 保留 `local.properties`、`work/`、.venv 和固定输入，禁止无差别清理、强制在线获取、跳过原验证 |
| 文档与验证 | 不改根 README.md / README.en.md、`docs/TODO/history/` 或许可证。后续若确需改根说明，先记录目标读者、变更理由、权威来源、排版验证、双语核对 | 待测项继续待测，构建或本地静态检查不能替代设备与远端 CI |

## 7. 防退化制度与自动化守卫设计

1. A 在 `ci/script/pr_check.py:48`、`ci/script/pr_check.py:55` 和 `.github/workflows/pr-check.yml:534` 的完整 Android 范围内接入。解析 include、projectDir 并要求集合相等、目录唯一，未知语法显式要求人工复核。对 terminal 仅读 gitlink。用 tomllib 解析两个目录，对重复 GA 保留多变体，根 AGP/Kotlin 对 toolchains，KSP、Room、Compose、ObjectBox 插件与处理器按消费域校验。拒绝新增未登记 GAV 和同一模块同一处理器同时走 kapt/ksp。以错误别名、未导入模板、合法 jsoup、壳 Compose、Guava 双变体和错误反向依赖作正反夹具。
2. D 在隔离副本将 configure_build 输出导向临时目录，与两个脚本、三个任务类逐字节比对，禁止触碰锁定上游。检测 @TaskAction 及委托方法中执行期 project 访问，结合 Gradle 配置缓存报告验证。无 @CacheableTask 不自动报错。`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildMuslBridgeTask.kt:26` 整个工具链目录快照与第 100 行 PATH 工具选择需先测成本，保留摘要和失败约束，不能直接改成 @Internal 或开启共享缓存。
3. B、D 用临时目录模拟移除 proto、源资产改名、编译器失败、同 ABI 双候选、不同 ABI 同名、缺指定 ABI、不同任务输出独立。断言失败时无部分产物被下游接受。对稳定输入两次运行比较文件集合、内容及来源，不以文件时间排序。
4. E 以 CLI、无标记、嵌套类和双根样本比较隔离池与热池 XML 的类名和用例标识多重集合，要求全集相等、两组无重复。F 对净化前缺预期项、残存引用和输出残留均要求失败。`apps/android/src/test/java/com/kiyori/data/model/ObjectBoxModelIdentityTest.kt:23` 和 `apps/android/src/test/java/com/kiyori/data/model/ObjectBoxModelIdentityTest.kt:53` 分别守 UID 和旧库关系。
5. G 在含两个层级目录的测试工程验证插件应用顺序、SDK minor、ABI、JVM、CMake 以及 staging/source 路径。CI 比较前后 dependencyInsight 的选中版本和选择原因，分开记录主库、宿主运行与独立壳。配置期告警以模块、配置名、首个责任栈帧分组，已知 ObjectBox 单列跟踪，不屏蔽其它警告。

## 8. 后续实测与 `verification_pending` 清单

以下十项均为 `verification_pending`，命令均未执行。后续仅在获授权、gitlink 可用、工具链和固定输入完整的开发机，用隔离基线与候选工作区从产品根按顺序执行。用现有 JDK/NDK/Wrapper 和项目 .venv，确保依赖与外部任务所需输入已备。禁止上传构建扫描、密钥或完整本机日志。命令中的测试和验证文件若为新增，限相应工单合入后。与正式构建分开做性能采样。

| 编号 | 未执行的建议命令或操作 | 通过条件 |
| --- | --- | --- |
| `V01-01` | `.\gradlew.bat help --warning-mode all --stacktrace --no-configuration-cache --profile`，再用同参数执行 `.\gradlew.bat :app:assembleDebug --dry-run --warning-mode all --stacktrace --no-configuration-cache --profile`；栈不足时在隔离诊断 init script 为 debugCompileClasspath 和 debugRuntimeClasspath 加 incoming.beforeResolve 记录阶段、项目和首个外部栈帧，单独用 -I 复跑 | 分清插件配置、图计算和任务动作。ObjectBox 只记基线，其它新增配置期解析须有责任帧和处置。无栈不强归因 |
| `V01-02` | `.\gradlew.bat :webtoapp:shell:generateShellStrings --configuration-cache --configuration-cache-problems=fail --rerun-tasks`，再对 `.\gradlew.bat :app:assembleDebug --configuration-cache --configuration-cache-problems=fail` 各重复同命令两次 | 首次实际执行不访问 Project，第二次同参数复用配置，无新增问题。第三方残余逐条登记，未通过前不全局开启 |
| `V01-03` | `.\gradlew.bat :webtoapp:compileDebugKotlin --dry-run`、`.\gradlew.bat :webtoapp:testDebugUnitTest --dry-run`、`.\gradlew.bat :app:assembleDebug --dry-run`，再执行 `.\gradlew.bat :webtoapp:shell:assembleRelease :webtoapp:syncShellTemplate` | 纯编译去除不必要 release 任务，需资产的测试和打包保留依赖。核对 template/webview_shell.apk 与 shell-release.apk 哈希一致、无宿主类、缺模板失败。Debug、Clone、Nightly 各验消费边 |
| `V01-04` | `.\gradlew.bat :buildSrc:test --no-build-cache --no-daemon --console=plain`，再执行 `.\gradlew.bat :webtoapp:generateWebToAppProtos :webtoapp:shell:syncShellRuntimeAssets` | 覆盖第 7 节删除、双候选、缺 ABI、失败夹具。独立空输出和已有输出的内容清单一致，原编译器输入和锁未变 |
| `V01-05` | `.\gradlew.bat :reader:testDebugUnitTest`，再执行 `.\gradlew.bat :reader:testDebugUnitTest --tests io.legado.app.data.repository.LocalUiStatusMigrationTest` 和 `.\gradlew.bat help --profile --no-configuration-cache` | 全量两份 XML 合并与基线一致，定向只走原生任务。分类动作不进入 help，配置阶段不再读取 478 份测试正文，命令行过滤保持 |
| `V01-06` | `.\gradlew.bat :app:resolvableConfigurations :reader:resolvableConfigurations :webtoapp:resolvableConfigurations`，`.\gradlew.bat :app:dependencyInsight --dependency androidx.room --configuration debugRuntimeClasspath`。按实际可解析配置分别复跑 app、reader、webtoapp 的 debugCompileClasspath、debugRuntimeClasspath、处理器图及壳 releaseRuntimeClasspath，替换过滤为 okhttp、slf4j-api、datastore-preferences、compose、kotlin-metadata-jvm | 记录每图 requested、selected、reason，差异有登记。处理器图和宿主运行图独立验收，无原始 BC 重入、无阅读旧解析器泄漏，无未经批准的升级 |
| `V01-07` | `.\gradlew.bat :app:tasks --all` 确认实际处理器名，基线 `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin --info`，候选加实有 KSP Debug 任务。随后 `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.data.model.ObjectBoxModelIdentityTest --tests "com.kiyori.data.db.AppDatabase*MigrationTest"` | 每库只生成一份实现，旧库可重开，Room 表结构、identity hash、DAO 行为不变，ObjectBox 原模型和备份零差异。无宿主导出 schema 时使用数据库副本比对，不要求篡改 exportSchema |
| `V01-08` | 专用授权设备上 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppDatabaseProviderExecutionMigrationAndroidTest`，并在隔离测试资料上以基线与候选分别验证宿主旧库升到 37、阅读 133、工坊 47 及 API23 壳导出安装 | 数据关系、使用记录与读取行为对等，工坊不破坏性回退，独立壳不含宿主。禁止用真实用户库做写入实验，单个迁移测试不代表全链 |
| `V01-09` | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_gradle_contracts ci.test.test_android_toolchains ci.test.test_player_assets ci.test.test_webtoapp_build_adapter ci.test.test_pr_check`，`.\gradlew.bat :llama:assembleDebug :mmd:assembleDebug :fbx:assembleDebug :nightmare:testDebugUnitTest` | 检查器正反夹具、生成一致性、CI 范围和隔离 JVM 通过。核对实际 CMake 命令、ABI、编译目标与三库产物；远端 PR 还需独立复核完整 lane |
| `V01-10` | 同机同输入 `.\gradlew.bat :app:assembleDebug --profile --no-configuration-cache --console=plain`，再在 V01-02 通过后以 --configuration-cache 对照。最后串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 区分首次空输出、无改动、普通 Kotlin 单文件改动、DAO 实现改动。各组预热一次后至少五对交错样本，记录配置、stub、KAPT、KSP、壳、终检、总时长中位数与范围、缓存状态和峰值内存。收益须超重复波动且其它组无持续回退，否则保留基线。最后核验 `build/android/app/outputs/apk/debug/app-debug.apk` 身份、签名、固定载荷、四项收尾结果和 SHA-256 |

所有计时只比较同类缓存状态、相同 worker 上限和相同 daemon 策略。冷构建使用独立空产物目录，不清理开发者缓存。任一关键制品或数据合同不满足时，撤回相应工单，保留差异证据。

### 可核验源码摘录

#### F01-01 · GenerateShellStringsTask.generate

`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateShellStringsTask.kt:31-34`

```kotlin
    @TaskAction
    fun generate() {
        val windows = System.getProperty("os.name").lowercase().contains("windows")
        val python = listOf(project.rootProject.file(if (windows) ".venv/Scripts/python.exe" else ".venv/bin/python").absolutePath)
```

任务执行到解释器路径求值时才访问项目对象。复核配置缓存需覆盖实际生成和复用两次请求，仅有跳过动作的记录不足以验收。

#### F01-01 · configure_build 的 GenerateShellStringsTask 生成模板

`tools/webtoapp/configure_build.py:60-63`

```python
            body = body[:start] + '''        val windows = System.getProperty("os.name").lowercase().contains("windows")
        val python = listOf(project.rootProject.file(if (windows) ".venv/Scripts/python.exe" else ".venv/bin/python").absolutePath)
''' + body[end:]
        write(ROOT / f'buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/{name}.kt', task_imports + body)
```

显式再生时该分支会写回路径表达式。应核对生成源和受管产物一致性，保持固定上游与来源锁只读。

#### F01-02 · SyncNativeExecutableJniLibsTask.sync 的候选集

`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:38-42`

```kotlin
        val executableTargets = cxxRootDir.walkTopDown()
            .filter { file ->
                file.isFile &&
                    file.name == executableName.get() &&
                    file.parentFile?.parentFile?.name == "obj"
```

过滤依据覆盖整棵输入树，两个不同配置目录中的同名产物都可能入选。是否实际存在重复输入需要现场目录证据。

#### F01-02 · sync 的 destFile

`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:54-58`

```kotlin
        executableTargets.forEach { binary ->
            val abi = binary.parentFile.name
            val destFile = outputRoot.resolve("$abi/${packagedLibraryName.get()}")
            destFile.parentFile.mkdirs()
            binary.copyTo(destFile, overwrite = true)
```

同一调用中相同 ABI 落在同一目标，后一次允许覆盖。逐 ABI 计数应在发布前完成，分模块的两个独立输出无需合并去重。

#### F01-03 · GenerateWebToAppProtoTask.generate

`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt:31-34`

```kotlin
        exec.exec {
            commandLine(listOf(binary.absolutePath, "--proto_path=${root.absolutePath}", "--proto_path=${include.absolutePath}", "--java_out=lite:${target.absolutePath}") +
                root.walkTopDown().filter { it.isFile && it.extension == "proto" }.sortedBy { it.path }.map { it.absolutePath }.toList())
        }.assertNormalExitValue()
```

这里只把现存协议交给编译器。对已删类型，进程正常退出仍需另比全新输出清单，尤其要覆盖复用相同目标目录的场景。

#### F01-03 · syncShellRuntimeAssets 任务类型

`libraries/webtoapp/shell/build.gradle.kts:336-338`

```kotlin
val syncShellRuntimeAssets = tasks.register<Copy>("syncShellRuntimeAssets") {
    description = "Mirror runtime-only asset files from app module to shell template (single source of truth: app/src/main/assets)."
    group = "build"
```

注册类型为 Copy。以合成资产改名对照全量与增量目录，不能仅凭任务名推定失效文件已移出。

#### F01-04 · afterEvaluate 中的 readerHasCliTestFilter

`libraries/reader/app/build.gradle.kts:144-147`

```kotlin
afterEvaluate {
    val debugTestTask = tasks.findByName("testDebugUnitTest") as? Test
    if (debugTestTask != null && !readerHasCliTestFilter) {
        val isolatedPatterns = collectReaderIsolatedTestPatterns()
```

该条件检查的是任务存在与 CLI 过滤状态。核对配置成本时要分开记录带过滤与无过滤的请求，并保留原测试分池和套件身份。

#### F01-04 · collectReaderIsolatedTestPatterns

`libraries/reader/app/build.gradle.kts:105-109`

```kotlin
        root.walkTopDown()
            .filter { it.isFile && (it.extension == "kt" || it.extension == "java") }
            .forEach { src ->
                val text = src.readText(Charsets.UTF_8)
                if (!text.contains("@Test")) return@forEach
```

没有测试标记的候选文件同样先读取全文。文件计数与实际测试类、JVM 数量要分别取证。

#### F01-05 · syncShellTemplate 与 preBuild

`libraries/webtoapp/build.gradle.kts:71-76`

```kotlin
    dependsOn(":webtoapp:shell:assembleRelease")
    from(shellApk) { rename { "webview_shell.apk" } }
    into(layout.buildDirectory.dir("generated/templateAssets/template"))
}
android.sourceSets.getByName("main").assets.directories += layout.buildDirectory.dir("generated/templateAssets").get().asFile.absolutePath
tasks.named("preBuild") { dependsOn(syncShellTemplate) }
```

资产注册与 release 依赖相连。应比对各入口任务图和实际执行状态，仍须确保打包时内置的是正确的独立壳模板。

#### F01-06 · kapt 的处理器集合

`apps/android/build.gradle.kts:1617-1622`

```kotlin
    kapt(libs.kotlin.metadata.jvm)
    kapt(libs.room.compiler) // 使用kapt代替ksp

    // ObjectBox
    implementation(libs.objectbox.kotlin)
    kapt(libs.objectbox.processor)
```

两种处理器同处宿主 KAPT 配置。Room 的单独实验须保留 ObjectBox 处理器、版本、模型和 UID 备份，分别核对生成结果及实测开销。

#### F01-07 · WebToApp 的 Room 依赖

`libraries/webtoapp/build.gradle.kts:105-107`

```kotlin
    implementation("androidx.room:room-runtime:2.7.2")
    implementation("androidx.room:room-ktx:2.7.2")
    ksp("androidx.room:room-compiler:2.7.2")
```

此处运行库与编译器同写 2.7.2。需要各自核实运行时解析和处理器类路径，不能把宿主解析结果外推到独立壳。

#### F01-07 · 根版本目录 room

`gradle/libs.versions.toml:50-50`

```toml
room = "2.8.5"
```

这里能确认根目录版本与嵌入库的字面差异。只有按消费图核对后才可决定保留例外或收拢声明。

#### F01-08 · assembleDebug 的 finalizedBy

`apps/android/build.gradle.kts:1179-1184`

```kotlin
tasks.matching { task -> task.name == "assembleDebug" }.configureEach {
    finalizedBy(
        verifyDebugPlayerRuntimePackaging,
        verifySingleDebugLauncher,
        verifyDebugScriptProxyRuntimePackaging,
        invalidateStaleDebugSidecars,
```

同一收尾阶段登记四条职责。实际读取量受任务状态和旁车存在性影响，合并读取前要保留每一项独立失败的判据。

#### F01-08 · 输入 JAR 的 zipTree

`apps/android/build.gradle.kts:393-395`

```kotlin
            from(inputJarProvider.map { inputJar -> zipTree(inputJar) }) {
                excludedPrefixes.forEach { prefix -> exclude("$prefix**") }
                exclude(
```

转换由脚本中的 Provider 闭包描述，另有逐前缀排除。迁移验证需比对条目集合与缓存报告，单凭该闭包无法判定实际缓存失败。

#### F01-09 · LibraryAndroidComponentsExtension.finalizeDsl

`build.gradle.kts:79-83`

```kotlin
    plugins.withId("com.android.library") {
        extensions.configure<LibraryAndroidComponentsExtension> {
            finalizeDsl { dsl ->
                dsl.ndkVersion = selectedNdk.get()
                dsl.externalNativeBuild.cmake.version = selectedCmake.get()
```

库模块在 DSL 定稿时接受根配置，与同文件 66–70 行的应用分支相对照。模块内的原始版本文本无法独立证明实际构建使用的版本。

#### F01-09 · check_environment 的 base 与 pattern

`tools/android/check_environment.py:69-72`

```python
    for base, pattern in ((repository / "apps/android", "build.gradle.kts"), (repository / "libraries", "*/build.gradle.kts")):
        for build in base.glob(pattern):
            if build.parent.name == "terminal":
                continue
```

库侧通配只有一级，无法列入嵌套壳脚本。按模块清单核查覆盖时仍应保留终端子模块的独立边界。
