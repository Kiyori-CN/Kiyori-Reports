---
id: "38"
wave: 8
title: "资源/资产/测试夹具与长尾死代码安全盘点（增量深挖）"
category: "国际化闭环、Lint/死代码/架构长尾与 Rust 原生层"
scope: ["apps/android/src", "apps/codex-runtime/src", "libraries/reader", "libraries/nightmare", "libraries/webtoapp", "libraries/mmd", "libraries/shower", "extensions/worldbook/tests", "docs/assets", "仓根脚本", "tools", "ci", ".github/workflows"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 1
  p2: 5
verification_pending_items: 7
---

# 38 资源/资产/测试夹具与长尾死代码安全盘点（增量深挖）

**本轮新增稳删 0，待复核 6，绝对保留兼容 1,578。** 1,584 个路径按清理权限分类。6 项均应原地冻结，先补消费或维护证据。优先核对 24 份工具测试的运行入口，它们含 100 个测试方法声明。不能据此认定这些测试从未执行。

[盘点与三档清单](#2-现状量化画像与热点分布) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [验证](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

本轮只查清理时容易漏掉的消费关系，不新增功能，不为页面、Activity、VM 或任意兼容路由发放删除许可。两仓 SHA 采用总索引基线。报告库路径另标，其余相对产品仓。静态读取 PowerShell、rg 与 git grep，未运行任何仓内程序、构建、测试、Lint、网络或设备操作。completed 只表示盘点完毕。

### 基线差集

- 报告库 `_catalog/20261226-blueprint-b-arch-deadcode-log.json:3` 确认正式 ID。`10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:5–17`、`10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:2980–3010` 指向旧源码 68fc7760 和 B-DEAD。核对报告库 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:2553–2769`，按行首 S001–004、V001–174 提取 178 条，既有 49 稳删、129 必留全部排除，未当成已实施。
- `rg --files --hidden -g '!.git'` 归一斜杠得到当前可见文件 13,586。以 git grep 缓存区非空行覆盖交叉核对，空文件仍以文件枚举为准。排除 B 的具体文件 96 个，即原占位 1、资源 2、资产 4、CI 5、tools 83、顶层测试模型 1。另 59 个声明与 23 个本机空叶不进入本轮文件样本。剩余 13,490 中仅按下列规则取集合。历史白名单仍参与查找消费者。独立子模块只看父仓契约，不把缺失本地依赖、构建输出或外部输入列为垃圾。
- 交叉边界见报告库 `work/full-audit-2026-12-26/reports/26_apk_size_assets_native_and_ondemand_audit.md:69–74`、`work/full-audit-2026-12-26/reports/27_r8_proguard_keep_rules_and_dead_deps.md:123–129`、`work/full-audit-2026-12-26/reports/02_unit_test_parallelism_and_mapping.md:157–168`。26 负责体积、重复、转码、示例完整性，27 负责 DEX/JNI/keep 与依赖，02 负责 Android 选测。本篇只登记删除风险、脚本发现规则与夹具接线。与 37 的 Lint、42 的扩展、44 的 CI 与 45 的文档治理共享证据，不重复计收益、改工作流或改两份 README。

### 计数规则

1. 先取外层 assets，再取四类 res。资源按模块根在 kt、java、xml、kts 排除 assets 与 test 目录后查 `R.类型.名`、`@类型/名`，去限定符，以第一个点前的文件名作为资源名。layout 再查去下划线、忽略大小写的 Binding 类名。独立壳、工坊 app 分开，Nightmare 宿主与上游同根初筛。计命中文件，一个键可能覆盖多个源集。再分辨引用、值别名、Manifest、上游锁、动态名称与真实编译输入。
2. 资产和 JS 探针查全仓可见文本的完整 basename，脚本加去最后一段扩展名的 stem。以 rg 区分大小写、词边界、转义字面量批量检索，去掉自身路径。命中含文档、测试、配置及同名，目录动态加载与省略扩展名的 require 可能漏命中。零命中仅为复查信号。额外看 getIdentifier、反射、META-INF、tools:keep、前缀改写、资产枚举、native 解析、目录契约与 CI glob。
3. 仓根 22 文件按脚本入口取 4。根与 tools、ci 扫 py、js、mjs、cjs、ts、sh、ps1、bat、cmd、kts、gradle 和无扩展名 gradlew。配置清单与 workflow 作为证据，不纳入脚本文件数。夹具取 fixtures、fixture、testData、test/resources、androidTest 下 assets/res/resources、testFixtures 目录，另取 src/test/java 下文件名以 Fixture.kt 或 Fixtures.kt 结尾的辅助类、tools/android/test 下 JSON、src/androidTest/js。未覆盖散嵌于普通测试代码的全部数据、二进制内部和外部调用者。

## 2. 现状量化画像与热点分布

### 资源的实际筛查分母

原四类 res 命中 374 路径，剔除 B 两张图，模板内 6 项计入资产，`.agents/skills/glance-appwidget-updates-and-memory/references/res/xml/` 的 2 个文档例子不作为产品资源。余 364 个文件。

| 模块根 | drawable | layout | xml | raw | 直接键命中 | 仅 Binding | 两者皆无 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android | 38 | 1 | 10 | 0 | 49 | 0 | 0 |
| libraries/reader | 231 | 45 | 11 | 1 | 116 | 16 | 156 |
| libraries/nightmare | 3 | 0 | 3 | 0 | 6 | 0 | 0 |
| libraries/webtoapp/upstream/app | 4 | 0 | 3 | 7 | 14 | 0 | 0 |
| libraries/webtoapp/upstream/shell | 1 | 0 | 0 | 2 | 3 | 0 | 0 |
| tools/shower | 2 | 0 | 2 | 0 | 4 | 0 | 0 |
| 合计 | 279 | 46 | 29 | 10 | 192 | 16 | 156 |

### 三档清单

按以下集合与例外可还原每个路径的档位。绝对保留兼容指**本轮一律禁止清理**，包括受锁保护、独立入口与缺少完整排除证据的正常输入，不代表每份都有端上调用。待复核专指已找出具体证据缺口且要单独确认归属的对象。稳删清单为空。

| 集合 | 路径数 | 稳删 | 待复核 | 绝对保留兼容 | 热点与筛查结果 |
| --- | ---: | ---: | ---: | ---: | --- |
| 上表四类资源 | 364 | 0 | 0 | 364 | 156 份均在阅读来源清单找到相对路径 |
| src/源集/assets | 780 | 0 | 0 | 780 | 675 有文件外同名，105 未命中 |
| 其余 assets | 39 | 0 | 0 | 39 | 阅读 Web 29、文档截图 9、Nightmare 指南 1 |
| 仓根脚本 | 4 | 0 | 0 | 4 | gradlew、gradlew.bat、build.gradle.kts、settings.gradle.kts 均有命中 |
| ci 脚本 | 78 | 0 | 1 | 77 | script 20、test 58，15 无文件外命中 |
| tools 脚本 | 242 | 0 | 1 | 241 | 33 无文件外命中，含 32 份测试 |
| 夹具目录及补充 JVM/协议样本 | 47 | 0 | 1 | 46 | 37 个目录文件、6 份 Kotlin 帮助类、4 份协议 JSON |
| 设备 JS | 30 | 0 | 3 | 27 | 22 无完整文件名命中，只有 3 份进入逐文件复核 |
| 合计 | 1,584 | 0 | 6 | 1,578 | 互斥路径数，非已确认死代码数 |

**六项待复核完整清单**。其余路径均按上表保留。下面的核验完成之前，不迁移、不改名、不删除。

| 路径与定位 | 已见用途 | 尚缺的判断依据 |
| --- | --- | --- |
| `ci/script/check_ubuntu_rootfs_asset.py:21` | main 检查源清单、归档与包锁 | 父仓维护入口和使用阶段，保留子模块边界 |
| `tools/shower/shower_ws_client.py:372` | main 是独立设备诊断入口 | 手动维护归属及默认副作用说明 |
| `tools/android/test/codex/codex_protocol_fixtures.json:7` | 三组脱敏协议记录，与版本锁相符 | 是否由现有测试重放，或作为留档样本维护 |
| `apps/android/src/androidTest/js/browser_tool_smoke.js:110` | main，含本地页面准备和清理 | 设备演练规程与适用样本 |
| `apps/android/src/androidTest/js/browser_tool_suite_probe.js:80` | main，末尾第 103 行导出 | 与上一项的覆盖分工及显式调用记录 |
| `apps/android/src/androidTest/js/runtime/ffmpeg/ffmpeg_probe.js:64` | run，末尾第 94 行导出 | 独立设备探针入口，不能拿同名产品工具 ID 当调用 |

### 长尾热点与反证

- 780 份资产分布为宿主 376、codex-runtime 3、MMD 30、Nightmare 上游 4、阅读 main 99 与 comic 5、Shower 1、工坊主库 1 与上游 261。105 个零文件名命中由宿主 82、MMD 16、阅读 5、工坊 2 构成。按用途恰为 53 份表情、22 份模板、16 份 toon BMP、14 份许可证或 NOTICE 类文件。不可将同名命中推算成压缩或删除收益。
- 206 个 sample_projects、196 个 templates 和 3 个 test 媒体已含在 780 内。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:25` 声明 SAMPLES_DIR，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ExportArtifactFilter.kt:40` 排除导出项，只约束导出物。`apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceUtils.kt:757–767` 拼 templates 路径，`apps/android/src/test/java/com/kiyori/feature/chat/webview/WorkspaceToolchainVersionContractTest.kt:48–52` 还核对 Flutter 模板工具链，契约在 `docs/doc-src/contracts/extensions_workspace.md:386`。宿主退役 Flutter 后仍有模板消费。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaCapabilityProbe.kt:12–14` 明确依赖三媒体。
- 其余 39 份资产也有反证。阅读 Web 内按文件名均有文本命中，例 `libraries/reader/modules/web/src/config/themeConfig.ts:10–11` 导入主题图。指南 `libraries/nightmare/upstream/guide/mkdocs.yml:15–16` 共用图标。双语 `README.md:29–37`、`README.en.md:29–37` 各用六图，另外三图见 `docs/user-guide/interface_gallery.md:57`、`docs/user-guide/interface_gallery.md:81`、`docs/user-guide/interface_gallery.md:89`。符合 `docs/doc-src/documentation_guide.md:131`，不能只扫首页。
- 47 份夹具按路径分为宿主 13、阅读 8、Nightmare 含 Foxlet 7、工坊 13、Worldbook 1、示例工具 1、协议 4。`tools/example_packages/ai_tool_feedback.test.mjs:486` 读 math-viz-widget，`extensions/worldbook/tests/worldbook.integration.test.ts:14` 读导入样本。`libraries/nightmare/foxlet/foxlet/src/test/kotlin/io/github/yinvoker/foxlet/RemoteIndexTest.kt:31` 有自己的 changeset 读取点。宿主 `apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeFixtures.kt:8` 导出的符号是 writeOfficeFixture，按文件名找类会漏报。

## 3. 制度性与根因诊断

`AGENTS.md` 的仓库清理规则要求按用途核对。`docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:75–79` 指定设备 JS 目录及共享 harness，`docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:104`、`docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:124–132` 分清 CI 与开发工具。沿这条分界检查，可见三类边界没有被同一把“引用数”尺子覆盖。

1. **源文件、生成文件和包内键分属不同阶段。** 阅读需保留原资源，Nightmare 和工坊还经过映射，工坊壳另读上游资源。源码有引用也可能随 manifest 变换消失。上游清单可以否决删除，却不能证明主工程已执行相应测试。
2. **测试有多套发现规则。** Kotlin 生成源、Java 服务描述符、Python discover、Node glob、ADB 手工入口的计数单位不同。按文件名做全仓活跃度统计会误报。反过来，能被 discover 发现的文件不一定进入当次选测。
3. **历史证据与运行契约有不同所有者。** 协议快照、内联测试、工具命令和上游资产各自独立维护。只有相关目录的说明、没有精确消费路径时，清理者无法区分维护样本与持续执行的用例。`CONTEXT.md:59`、`CONTEXT.md:69`、`CONTEXT.md:71` 所定工坊、阅读和图片生成归属不随目录合并改变，检查器只记录证据，不接管状态。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F38-01 | P1 | `tools/android/select_targeted_tests.py:110–119`、`tools/android/select_targeted_tests.py:141–144` | 24 份工具测试改动会得到 ci/test 发现建议，未包含被改的本目录套件。仅照建议运行可能漏掉模型格式和数值回归 | 选测缺发现根 | 中 | 否 |
| F38-02 | P2 | `tools/legado_md3/audit_integration.py:121–137`、`libraries/reader/kiyori-resource-overlay.json:59` | 阅读 156 份无直接键和 Binding 命中的资源仍受来源保留边界约束，按无引用删会危及导入审计 | 来源契约未进入清理判断 | 低 | 需兼容设计 |
| F38-03 | P2 | `tools/webtoapp/integration.py:247–264`、`libraries/webtoapp/shell/build.gradle.kts:477` | 工坊主库、壳、上游 debug 同名资源跨阶段复用，12 份上游测试资源也不能据锁推断已在宿主执行 | 生成与验证范围混同 | 中 | 需兼容设计 |
| F38-04 | P2 | `tools/android/test/codex/codex_protocol_fixtures.json:2–9`、`apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexRpcTranscriptTest.kt:97–105` | 样本与内联场景并存，未见文件重放关系，未来锁更新可能与快照脱节 | 版本对齐未绑定夹具用途 | 低 | 需兼容设计 |
| F38-05 | P2 | `ci/script/check_ubuntu_rootfs_asset.py:27`、`tools/shower/shower_ws_client.py:402`、`tools/adb/JS_ADB_README_zh.md:81–85` | 两个独立 CLI 与三个设备探针缺少逐项外部入口证据，误删和自动误跑均有代价 | 手工入口仅有局部说明 | 低 | 需兼容设计 |
| F38-06 | P2 | `apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:298–324`、`libraries/mmd/src/main/cpp/android/AndroidAssetSupport.cpp:115–127` | 105 份零文件名命中资产跨目录枚举、模板、原生路径与授权说明，无法用名称表给出安全删除许可 | 缺按用途分类的清理检查 | 低 | 需兼容设计 |

### F38-01 的复核与误报排除

`select(root, paths)` 对 tools 路径在 CI_TESTS 未登记时拼接 test_ 前缀。输入 `tools/local_image_generation/qnn/test_fp16_math.py:8` 的 StableNormTest，会尝试在 ci/test 查 test_test_fp16_math.py。没有同名目标，discover 置真，最终建议只在 ci/test 搜索。`tools/android/README.md:52` 说明未知工具走 discovery，实际搜索根没有包含工具本身。`.github/workflows/pr-check.yml:82–94` 对 QNN 和 Anima 列名选择，不能由 ci/test 的通配符外推到兄弟目录。这里只判断生成的建议和已见工作流，没有判断外部定时任务。

48 份零外部名称命中脚本中，2 个是 F38-05 的手工 CLI，余 46 份测试有如下明确分流。

| 组 | 文件数 | 反证或缺口 |
| --- | ---: | --- |
| ci/test | 14 | `.github/workflows/pr-check.yml:82` 的 test_*.py 发现覆盖文件名 |
| native 与 nightmare_mobile | 2 + 1 | `.github/workflows/pr-check.yml:531`、`.github/workflows/pr-check.yml:551` 分别按含 build 和全部测试文件发现 |
| compose_dsl 与 example_packages | 2 + 3 | `docs/doc-src/dev-core/QUALITY_VALIDATION.md:37` 以 Node 通配覆盖，不能等同每次 PR 都执行 |
| tools/anima | 13 | 52 个四空格 def test_ 声明。例 `tools/anima/test_verify_calibrated_dit.py:14` 检查产物名称、大小和摘要 |
| tools/local_image_generation/qnn | 10 | 43 个同口径声明。例 `tools/local_image_generation/qnn/test_fp16_math.py:9` 检查大值与零行 |
| tools/example_packages | 1 | 5 个同口径声明。`tools/example_packages/test_audit_packages.py:40` 的 AuditPackagesSelfTest 属于 Python，Node glob 不含它 |

后 24 份均有 unittest.TestCase 证据。为便于复查，以下为三目录内相对名，统一补 `test_` 前缀及 `.py` 后缀。它们进入绝对保留兼容档，缺口在选测范围，不在文件去留。

- `tools/anima/` 的 compare_generation、compilation_cache、export_calibrated_dit、harem_text_reference、model_recipe、onnx_vae_output、output_layout_repair、package_contract、quantization_ablation、quantized_sampling、split_attention、turbo_source、verify_calibrated_dit。
- `tools/local_image_generation/qnn/` 的 constant_free_model、device_attention_probe、export_global_block、flexible_canvas、flexible_package_contract、fp16_math、grouped_query_reindex、half_bmm_reference、hexagon_inputs、vae_local_boundary。
- `tools/example_packages/` 的 audit_packages。100 是静态声明总数，不包含动态参数化倍数，也未验证依赖、跳过条件和实际成功数。

### F38-02 至 F38-06 的决定性反证

- **F38-02**。156 份由 drawable 145、layout 2、xml 9 构成。逐个去掉 libraries/reader/ 前缀，在 `libraries/reader/upstream.json:29805` 等来源记录可找到全部 156 条相对路径，例 ic_shortcut_books、`libraries/reader/upstream.json:30093` 的 item_1line_text、`libraries/reader/upstream.json:30101` 的 item_change_source、`libraries/reader/upstream.json:30489` 的 legado_md3_network_security_config。最后一项还是原 network_security_config 的冲突改名。`tools/legado_md3/audit_integration.py:152–156` 会拒绝缺输入及违规资源改值。未按本地快照重算上游哈希。另有 `libraries/reader/app/build.gradle.kts:61` 的 viewBinding，`libraries/reader/app/src/main/java/io/legado/app/lib/prefs/IconListPreference.kt:156` 的 ItemIconPreferenceBinding.inflate 与第 168 行动态 mipmap 查找不能混算。值别名与 Media3 显式保护见 `libraries/reader/app/src/main/res/values/drawables.xml:4–13`。静音 raw 有 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1516` 的 openRawResource。
- **F38-03**。宿主 `apps/android/src/main/AndroidManifest.xml:117` 引用自身网络配置。`libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:179` 也用同名键。工坊上游 main 和 debug 各有一份，但生成器从 main 读取并在 `tools/webtoapp/integration.py:297–299` 清空 application 属性，不能把上游 debug 当宿主实际覆盖。资源名还经 `tools/webtoapp/integration.py:124` 加 wta_。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/ModuleIcon.kt:25–29` 按 drawable: 字符串查找，既不能据此证明某张图已用，也不能仅按静态键清理。独立壳另在 `libraries/webtoapp/shell/build.gradle.kts:106`、`libraries/webtoapp/shell/build.gradle.kts:477` 读取 app 与 shell 两树；三个壳资源分别由 `libraries/webtoapp/upstream/shell/src/main/AndroidManifest.xml:178–182` 和 `libraries/webtoapp/upstream/shell/src/main/AndroidManifest.xml:207` 绑定。即便证书槽文件看似空也不能删。
- 工坊 `libraries/webtoapp/upstream.json:1633–1644` 收录 12 个测试资源。`libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/PrivateNetworkBridgeFetchTest.kt:17–33` 用 fetch、xhr 拼接两个 cjs 名，`libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/webview/PrivateNetworkBridgeXhrTest.kt:28` 另取上传样本。`libraries/webtoapp/build.gradle.kts:34–42` 接线 generated/main，未见将该上游测试树整体并入。对照 `libraries/nightmare/build.gradle.kts:63–65` 显式接生成测试和上游测试资源。阅读也依赖 `libraries/reader/app/src/test/java/io/legado/app/model/localBook/ReaderEpubFileContractTest.kt:21–22` 拼接 EPUB 2、3。宿主 `apps/android/src/test/resources/META-INF/services/org.robolectric.config.AndroidConfigurer:1` 用服务描述符指向 `apps/android/src/test/java/com/kiyori/platform/ai/KiyoriNativeRuntimeConfigurer.kt:12`，属于按名发现。夹具不应随旧实现一起清除。
- **F38-04**。协议记录第 7、23、30 行对应最小文本、打断后迟到终态、审批解决。版本和 schema 摘要与 `config/agent-runtimes/codex.lock.json:10–13` 一致，未找到外部引用完整文件名或 minimal_text_turn 的重放入口。现有 CodexRpcTranscriptTest 以 CodexEventReducer.reduceNotification 手写等价主题的一部分，不能推断文件已读。三个对照样本分别由 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/SharedUsageProjectionTest.kt:15`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ResponsesRequestSharedParityTest.kt:21`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ResponsesCompilerSharedParityTest.kt:24` 直接读取，后者还有 `crates/kiyori_core/src/assistant/request_compiler.rs:322`。共享输入契约见 `docs/doc-src/contracts/android_rust_runtime_boundary.md:152`，不把 Codex 快照强行改成跨语言生产协议。
- **F38-05**。`ci/script/check_ubuntu_rootfs_asset.py:48–90` 另核归档成员、迁移标记、包锁，和校验最终 APK 的 `ci/script/check_ubuntu_apk_packaging.py:77–90` 不能互换。后者属旧 B，仅作反证。`tools/shower/shower_ws_client.py:12–14` 指向服务端脚本，`tools/shower/app/src/main/java/com/ai/assistance/shower/Main.java:52` 默认端口相符，客户端有设备副作用，应由人工决定运行。30 份设备 JS 中的 22 份零文件名命中，分为 bridge_contract 7、bridge_edges 1、script_mode_contract 11 及待复核 3。前 19 份有目录手册，其中 `apps/android/src/androidTest/js/runtime/javascript/bridge_contract/bridge_contract.js:3–8` 省略扩展名导入，`apps/android/src/androidTest/js/runtime/javascript/script_mode_contract/return_plain.js:3` 顶层直接返回，执行模式见 `tools/adb/JS_ADB_README_zh.md:51–59`。没有 module.exports 也能构成测试。浏览器另两份确有导出，第 2 章所列第三份探针对应 FFmpeg。无手册反向点名不能排除人工调用。
- **F38-06**。表情按类别和文件两次 list 后 open，单个文件名不必出现在代码。MMD 把 @mmd_builtin/ 显式路径和普通 toon 名分别处理。模板按目录展开。许可和 NOTICE 有独立分发义务，出现次数与是否需保留无关。宿主 `apps/android/src/main/java/com/kiyori/design/theme/AppBackgroundLayer.kt:162` 还直接 inflate 唯一布局。此次只把这些反例用于清理门禁，不重复 26 的文件去重建议。

## 5. 分阶段打磨与重构方案

以下均是后续独立 PR 建议。没有产品功能、运行时迁移或删除工单。每组只写所列文件，其他定位仅供读取。新增文件均为建议路径。

### Phase 1（低风险快赢）

- **38-A，F38-01，开发工具维护者**。独占拟新增 `tools/android/tool_test_targets.py`、`ci/test/test_tool_test_targets.py`。提供 `tool_test_targets(path: PurePosixPath) -> tuple[Discovery, ...]`，Discovery 只存目录、测试文件名模式、理由、必要环境。按三目录精确匹配已存在的 test_*.py，跨目录分别给出 unittest discover 命令参数，不执行。变更涉及已删除、重命名测试时列出原目录范围及原因，禁止回显任意未校验的输入。由 **02-A** 唯一持有 `tools/android/select_targeted_tests.py`、`ci/test/test_select_targeted_tests.py`、`tools/android/README.md`，在其 select 内合并该返回值并保留既有 ci/test 决策。作为同一交付依赖串行落地，02-A 未接入前不宣称修复。收益按 24 个路径能否选中自己核算。
- **38-B，F38-05，工具文档维护者**。独占拟新增 `tools/manual-verification-inputs.md` 与 `ci/test/test_manual_verification_inputs.py`。用五行维护命令归属、预期输入、调用形式、设备或子模块依赖、副作用、验收人与证据类别。只用文本解析确认路径及入口类型，不将目录当调用证据，不自动启动服务。向 44、45 交付索引位置，现有 CI 编排和手册入口由对应工单统一管理。

### Phase 2（核心治本）

- **38-C，F38-02、03，构建治理维护者**。独占拟新增 `ci/script/check_resource_retention.py`、`ci/test/test_resource_retention.py`。接口 `classify_resource(path, source_set, provenance, merged_keys) -> Evidence` 返回锁来源、改名后键、模块、适用变体和禁止删除理由。直接读取各库原锁及工坊映射，不复制第二份哈希表。区分源树保护、实际合并、测试执行三类证据。缺生成目录仅报告待验，拒绝据此批准删除。CI 接线归 44。
- **38-D，F38-04，Codex 协议测试维护者**。只新增 `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexProtocolFixtureContractTest.kt`。从仓根读取两份现有 JSON，验证脱敏标记、快照版本、v2 摘要、三组键与入站数组。使用现有 reducer 处理适合它的通知，控制帧按类型确认，不新增协议执行器。锁升级时要求显式保留旧版对应关系或补本版样本，历史记录不可覆写。此单只解决验证与用途，保持配套运行时及认证边界。

### Phase 3（长尾清债）

- **38-E，F38-06，资产维护者**。独占拟新增 `ci/script/check_asset_removal.py`、`ci/test/test_asset_removal.py`。输入 `removed_paths(base_tree, proposed_tree)` 的规范化路径，依据外层 assets 根分配给 `classify_asset(path, owner_rules)`。对动态目录、模板、媒体、许可、固定二进制和来源锁给出阻止原因，未识别项转人工复核。复用 26 的内容与格式核验结果，禁止重复设计资产优化流水线。
- 各工单按 V38 编号汇报。六项复核只有在契约维护者确认所有外部入口、历史恢复价值及等价替代后才允许另开裁决。若证据仍有冲突，继续原地保留。禁止按数量或容量设删除目标。

## 6. 兼容性、风险与红线核对表

| 边界 | 白名单与不变量 | 回滚与停止条件 |
| --- | --- | --- |
| 身份与技术栈 | 自有应用及辅助 APK 固定 0.1.0 / 1，原生 Kotlin、Compose、既有 Android Rust/JNI。保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal | 任何版本、命名空间或打包身份差异都停止，撤销对应工单 |
| 所有权与进程 | 保留 `libraries/reader/upstream.json`、`libraries/reader/kiyori-resource-overlay.json`，:reader 不反依赖 :app。:nightmare 保留原 MainActivity、HarnessViewModel、执行器及命名空间。:webtoapp:shell 独立，项目由 WebToApp 持有，Codex 通知只委托原 reducer | 若任务把壳并入宿主、增加第二份业务状态、静默替代或越进程依赖，撤回该检查或接线，恢复原输入 |
| ABI、路由与数据 | 保护 `apps/android/src/compatibility/`、Java/AIDL、JNI 与 native 协议、历史路由、`.operit/config.json`、BuildConfig.OPERIT_MARKET_COMPAT_VERSION、Room 和 ObjectBox 模型及 UID 备份。保留 `apps/android/src/test/resources/objectbox/model-before-build-layout-move.json`，读取见 `apps/android/src/test/java/com/kiyori/data/model/ObjectBoxModelIdentityTest.kt:20` | 不升级 ObjectBox、不碰落盘格式或执行迁移。若兼容样本缺失，先按已核准基线逐路径恢复并复核读取者 |
| 离线与父子仓 | Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、`local.properties`、`work/`、终端 gitlink、上游资源和许可证均保护。固定下载入口另见 `tools/README.md:34` | 不改强联网，不执行通用清理。来源校验冲突时先停用新检查改动，保留既有锁和老门禁，不改摘要迁就差异 |
| 文档与交付 | 根 README 双语、`docs/TODO/history/`、历史证据和许可原文不改。如后续确需首页变更，先记录目标读者、变更理由、权威来源、排版验证、双语核对 | 恢复单个工单的索引或说明并重查链接，绝不覆盖来源不明改动。38-A 回退先撤销调用方，再回退帮助模块，避免断导入 |

## 7. 防退化制度与自动化守卫设计

1. **只在候选差异上出具阻断依据。** 收集删除及重命名旧路径，先匹配既有 S/V 身份与保护根，再识别源集和最外层目录。证据含原路径、消费者路径与符号、发现方式、锁或文档归属、下一验证项。任何动态、反射、兼容、许可、测试、独立手工入口证据均否决自动删除。检查器不写回源码，不跟随链接，不读取私人配置。规则只报告或阻断，永不自动删除。
2. **构造正反例。** 纯文本伪树内模拟删阅读旧布局、改名后网络配置、壳 raw、许可证、模板内 res、服务描述符，期待明确阻断。只移除一个普通临时样本仍要求人工判断。同名上游 debug 与宿主 main 的命中不得合并为同一个被消费文件。上游测试有锁无主工程接线时只登记来源，测试状态维持待验。
3. **按发现方式测试建议器。** 针对 24 条路径逐条断言输出对应目录和匹配文件，同时用两个目录同名用例、仅 ci/test、混合变更、已删除路径及越界路径做反例。CI 的全量建议不得吞掉独立工具目标。Node glob、顶层 JS、CommonJS 导出分型验证。手工工具只验文本入口，任何设备、联网和服务动作不得由盘点器触发。
4. **留存最小结果。** 只记录分组数量、未识别路径与拒绝理由，附来源版本，禁止收集交互正文、凭据、完整日志和设备数据。基线集合变化须重新计算差集，不固化 1,584 或 100 为长期硬阈值。

## 8. 后续实测与 `verification_pending` 清单

以下 7 项均未执行。建议命令从产品仓根运行，Python 仅用项目虚拟环境。新检查仅在对应 PR 落地后执行。构建按仓约串行安排。依赖未齐、报告缺失、零发现、设备条件不足都保持待验。

| 编号 | 状态 | 建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V38-01 | verification_pending | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/anima/test_verify_calibrated_dit.py tools/local_image_generation/qnn/test_fp16_math.py tools/example_packages/test_audit_packages.py`，再运行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_tool_test_targets ci.test.test_select_targeted_tests` | 改前确认建议缺口，改后 24/24 路径选中自身，混合输入保留既有 CI 目标，建议器不执行测试 |
| V38-02 | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/local_image_generation/qnn -p test_fp16_math.py`，对第 4 章其余 23 项依次代入目录和文件名。另按 `docs/doc-src/dev-core/QUALITY_VALIDATION.md:37` 运行离线 Node 测试 | 记录逐文件实收、跳过与失败。100 声明与结果差异有逐项解释，22 份受现有规则覆盖的测试另按原发现命令核对清单，不能以仅 ci/test 通过替代 |
| V38-03 | verification_pending | `.\.venv\Scripts\python.exe -B tools/legado_md3/audit_integration.py --upstream "$env:KIYORI_READER_UPSTREAM"`，变量指向已备好锁定提交的上游源码库。再运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderEpubFileContractTest" --no-daemon --console=plain` | 缺失输入与非法资源改值为零，核对 156 项来源、16 个 Binding，EPUB 2 和 3 均读到，若分配至隔离任务需以对应任务 XML 补证 |
| V38-04 | verification_pending | `.\.venv\Scripts\python.exe -B tools/webtoapp/integration.py audit`、`.\.venv\Scripts\python.exe -B tools/webtoapp/test_integration.py`、`.\gradlew.bat :webtoapp:testDebugUnitTest :webtoapp:shell:processDebugResources --no-daemon --console=plain` | 锁无未审差异、壳三键存在，核对映射与合并 manifest。逐项标记 12 份上游资源的测试归属，仅实际测试报告可计已执行 |
| V38-05 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*CodexProtocolFixtureContractTest" --tests "*CodexRpcTranscriptTest" --tests "*ObjectBoxModelIdentityTest" --no-daemon --console=plain` | 三组真实样本被读取，版本或摘要负例能明确报告偏差，重复与迟到场景不新建第二状态，旧 ObjectBox 模型仍可读取 |
| V38-06 | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_manual_verification_inputs`。仅在终端独立输入已按契约备齐的环境另运行 `.\.venv\Scripts\python.exe -B ci/script/check_ubuntu_rootfs_asset.py --repository .` | 五项手动记录有责任人和副作用，源归档验证与 APK 验证分列。Shower 和三个探针须由维护者在授权隔离设备按原手册复核入口与清理结果，离线检查不得触发设备动作 |
| V38-07 | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_resource_retention ci.test.test_asset_removal`，随后 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 清理负例均被阻断。检查实际 APK 与模板目标、表情分类、toon 双路径、媒体与许可对应，区分受构建过滤的文件。授权设备离线核查原有模板展开、表情读取及 MMD 渲染，构建通过不能代替现场结果 |

### 可核验源码摘录

#### F38-01 · select 对工具路径的分派

`tools/android/select_targeted_tests.py:110-113`

```python
        elif key.startswith(("ci/", "tools/", ".github/")) or path.suffix == ".md":
            target = CI_TESTS.get(key, "test_" + path.stem.removeprefix("check_"))
            if path.parent == Path("ci/test") and path.stem.startswith("test_"):
                target = path.stem
```

工具路径进入同一分支，直接使用测试文件自身名称的条件却限定在 ci/test。要用位于其他目录的测试文件核对建议是否指向其真实发现根。

#### F38-01 · select 生成 discover 命令

`tools/android/select_targeted_tests.py:141-144`

```python
    if discover:
        commands.append("python -B -m unittest discover -s ci/test")
    elif python:
        commands.append("python -B -m unittest " + " ".join(sorted(python)))
```

discover 固定从 ci/test 发现，且与 python 集合互斥。判断漏选须查最终命令覆盖的目录，不能只核对是否生成了命令。

#### F38-02 · audit 的资源内容比对

`tools/legado_md3/audit_integration.py:134-137`

```python
        # 界面资源只有资源符号可改；所有布局、主题参数、翻译与图标均逐字节核对。
        if (resource_file(blob.path) is not None and actual != expected
                and blob.path.as_posix() not in PLATFORM_RESOURCE_ADAPTATIONS):
            resource_errors.append(path.as_posix())
```

此处比较预期字节并区分已列明的适配项。缺件另在 121–125 行记录，缺直接引用无法豁免任一检查。

#### F38-03 · prepare 的主库输入

`tools/webtoapp/integration.py:247-250`

```python
def prepare(output: Path) -> None:
    audit()
    src = UPSTREAM / "app/src/main"
    mapping = resources(src / "res")
```

主库准备阶段映射上游 main 资源。通过来源审计不能证明上游测试资源已由宿主运行。

#### F38-03 · shell 的 main 资源目录

`libraries/webtoapp/shell/build.gradle.kts:477-479`

```kotlin
android.sourceSets.getByName("main").res.directories += "../upstream/shell/src/main/res"
android.sourceSets.getByName("main").kotlin.directories += listOf(
    "../upstream/shell/src/main/java-overrides", "../upstream/app/src/godot/java",
```

独立壳另有资源根和源码输入，核对同名键要分模块、源集及生成阶段。这里只读归属。

#### F38-04 · transcripts.minimal_text_turn

`tools/android/test/codex/codex_protocol_fixtures.json:5-8`

```json
  "sanitized": true,
  "transcripts": {
    "minimal_text_turn": {
      "description": "EN03/EN04: initialize -> thread/start -> out-of-order turn/started -> duplicate Chinese delta -> item/completed calibration -> turn/completed",
```

夹具列出乱序与重复片段场景。要证明文件被重放，仍需找到读取并消费该键的测试路径。

#### F38-04 · CodexRpcTranscriptTest 内联 reduceNotification

`apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexRpcTranscriptTest.kt:105-108`

```kotlin
        val started = reducer.reduceNotification(
            CodexInboundMessage.Notification(
                "turn/started",
                JSONObject("""{"threadId":"thr_1","turn":{"id":"trn_1","status":"inProgress"}}"""),
```

此测试在调用处构造通知。它能佐证内联样本存在，不能推出夹具已被消费或所有其他入口都未使用夹具。

#### F38-05 · main 读取 rootfs 清单

`ci/script/check_ubuntu_rootfs_asset.py:26-29`

```python
    repository = args.repository.resolve()
    manifest_path = repository / "libraries/terminal" / "src" / "main" / "assets" / "ubuntu-rootfs-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["schema"] != "kiyori.rootfs.manifest.v1":
```

这段父仓代码说明检查器依赖的输入与模式。未进入子模块，也没有据此认定检查已被 CI 调用。

#### F38-05 · main 的 ensure_adb_forward 调用条件

`tools/shower/shower_ws_client.py:401-402`

```python
    if not args.no_adb_forward and args.host == "127.0.0.1":
        ensure_adb_forward(args.port)
```

满足条件时会调用转发操作。保留独立诊断入口，验收清单应标出设备授权与副作用，不自动执行探针。

#### F38-06 · copyBuiltinEmojisFromAssets 按分类枚举

`apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:308-312`

```kotlin
            categories.forEach { category ->
                val files = context.assets.list("$emojiAssetsDir/$category")
                files?.forEach { fileName ->
                    val extension = fileName.substringAfterLast('.', "")
                    if (extension.lowercase() !in SUPPORTED_EXTENSIONS) {
```

分类目录返回文件名，再按扩展名筛选。单个名称未写进代码也可能在枚举中被读取。

#### F38-06 · ResolveBuiltinAssetPath 的 toon 路径

`libraries/mmd/src/main/cpp/android/AndroidAssetSupport.cpp:122-127`

```cpp
    if (basenameLower.size() == 10 &&
        basenameLower.rfind("toon", 0) == 0 &&
        basenameLower.substr(6) == ".bmp" &&
        std::isdigit(static_cast<unsigned char>(basenameLower[4])) &&
        std::isdigit(static_cast<unsigned char>(basenameLower[5]))) {
        return "mmd_common_toon/" + basenameLower;
```

原生层由两位数字和后缀判别内置纹理并拼接路径。此处仅证明满足规则的名称存在动态解析入口，其他资产仍须逐类核实。
