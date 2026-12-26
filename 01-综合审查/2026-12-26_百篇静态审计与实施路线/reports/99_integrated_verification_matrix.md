---
id: "99"
wave: 15
title: "百篇证据映射与增量验证矩阵"
category: "跨域可靠性与百篇总验收"
scope: ["work/full-audit-2026-12-26/reports/", "work/20261226-blueprint-*", "_catalog/", "settings.gradle.kts", "apps/", "libraries/", "buildSrc/", "ci/", "tools/android/", "tools/nightmare_mobile/", "tools/webtoapp/", "docs/doc-src/dev-core/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-c-docs-standard", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-27"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 0
  p2: 3
verification_pending_items: 6
---

# 99 百篇证据映射与增量验证矩阵

[原篇导航](#route) · [单号勘误](#fix) · [实施与回滚](#steps) · [合跑条件](#join) · [本篇待验](#own)

**给第 100 篇。** 先取 [96 主组](96_integrated_findings_register.md)，按 [50 旧单](50_synthesis_execution_work_orders.md) 与本轮实际归属登记写手，应用第 3 章例外，再领第 7 章原行。把每条 V 分成必需场景，逐个登记输入、实际执行和断言。可以合跑相同调用，不能合销不同结果。

## 1. 审计目标、范围、前置基线与扫描方法

本篇核验静态交接能否从任一 F 回到正文、原始源码与验收入口，并给出候选变动时重新核对的方法。未执行产品或报告库程序、构建、测试、Lint、安装、联网、签名、提交或投递。completed 只指这份静态审计。所有验证单元均为 `verification_pending`。文中的命令仅供相应授权和输入齐备后使用。

1. 以报告库 `work/full-audit-2026-12-26/reports/` 的物理行计数，含 YAML 和空行。第 4 章取首格同篇 F，第 8 章至摘录标题前取首格同篇 V，逐篇核连续号、头部数量、命令与验收列。忽略其他篇内嵌矩阵、范围端点和批量互引。01 的状态按章首，42、51 状态在首格，92 保留状态后的关联。61、64、65、73、93 的通过与失败分列合并展示。第 7 章保留原操作，不把二次修订当原话。旧 49 的 413 条逐键与原篇物理行复核，另给其执行修订行。
2. [46 旧主组](46_synthesis_dedup_and_conflict_resolution.md) 的 375 个 F 逐项对照 96，原 371 组未漂移。G019、020、121、315 各两条，合并仍取两边断言。追加 364 个 F 后领域 739 F、735 G，原等级 1/434/304，组级 1/433/301。46–50、96 以后治理记录、A–E 的 27 个历史 UID 均在这两个分母之外。核对 50 的 91 张卡、796 条路径及第 7 章 371 次显式 V 引用，去重 292 个 V。卡片引用表达验收依赖，不能据此给跨单补测试的写权。
3. 原始证据独立核三路。逐 F 取第三格中可拆的“完整路径:首个连续行段”逐个检查文件和边界，报告库工作稿另选根。再按摘录标题、路径、首末行抽取产品文件原行，比对围栏内全部字符、行数、缩进和归属键。最后独立从 `settings.gradle.kts:26-40,43-60` 与跟踪源文件比对测试目标。路径存在、源码逐字一致、实际覆盖分别出结论。未展开每个简称或省略路径的后续逗号区间，不能按正则命中数声称全部正文坐标都逐行复核。
4. 旧图按正式批次而非文件短名关联。[49 第 55–67 行](49_synthesis_automated_guards_and_test_matrix.md) 映射 A/B/C/D/E 各 13/5/2/4/3 项。工作稿 `work/20261226-blueprint-a-subprocesses/blueprint.md:763,769` 看回退与两侧入口，B 的 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:2563-2566` 只作历史候选，C 的 `work/20261226-blueprint-c-docs/blueprint.md:17,53` 查原验证地位，D 的 `work/20261226-blueprint-d-ui-gaps/blueprint.md:105` 查 UI 承接，E 的 `work/20261226-blueprint-e-perf-apk/blueprint.md:54-57` 查分批边界。沿用 96 对 46 的更正，171 个 UID/路径组合 109 同、4 异、58 未定，变化不能抵消原验收。A/D 九项同写手分验，B 的 P0-LOG 与 P0-JS 各留独立脱敏回执。

## 2. 现状量化画像与热点分布

| 本次读取范围 | 原始 F | 原始 V | 已在 reports 核到的源码摘录 |
| --- | ---: | ---: | ---: |
| 01–45 | 375 | 388 | 695 |
| 46–50 | 26 | 41 | 29，限 46–48 |
| 51–95 | 364 | 423 | 739 |
| 96–98 | 9 | 15 | 21 |
| 合计 | 774 | 867 | 1,484 |

**三个可复算的检查点。** 90 篇专项的 811 个 V，与 46–50 的 41 个和 96–98 的 15 个治理 V 无重号。98 篇的 774 个 F 每条至少复位一处正文连续定位，共 1,452 处、800 个路径字符串。F48-02 的两个工作稿定位、F48-05 的一个工作稿定位在报告库，其余在产品库。实收 764 个 F 的 1,484 段摘录覆盖 715 个不同产品路径，逐字比对无差异。按第 7 章的保守匹配法，1,257 段行区间相交，141 段同路径，86 段为补证。路径或行区间不同需看原释义，不等于原证据错误。

本次冻结时 49、50 的十个 F 仅将正文记入前述 774。49 另有配对附录草稿七段已核，表中“49 附 L”以该附录首行单独起算，合入后按标题与产品坐标复位。50 的五个 F 先列正文第一处，待第 100 篇配对附录接入后再核。以上 1,484 不含这两件或 99 自有摘录。484 个 F 在原篇对应的 V 行中至少一次被完整拼出，其余 290 个保留同节集合，不能当成不存在验证。加本篇六项后供 100 接入的累计独立键为 873 个，最终还需另加 100 自有项。

### 过滤器按出现次数核，重复调用不消项

从 V 行本身读取每个 `--tests` 的带值参数，以之前最近的模块测试任务绑定。V02-06 仅在判据写“无 --tests”，不计。10 的模板和 53 章末的额外基线另核。Git 跟踪的 Kotlin/Java 取模块 `src/test`，reader 加 `src/testComic`，buildSrc 独立，排除终端子模块和生成目录。识别行首可带 public、internal、open、final、abstract 修饰的 class 声明，按大小写比包名、短类及星号，带方法时另查 fun/void 声明。此法可漏嵌套、生成、特殊修饰、参数化命名和运行器动态展开，文本也可误中。候选必须由编译产物、运行器清单与本轮执行记录复核。

| 范围 | V 行及过滤器次数 | 同模块常规类候选 | 各 V 行全有 / 部分有 / 全无 | 解释 |
| --- | --- | --- | --- | --- |
| 01–45 | 218 行，348 次 | 214 | 97 / 41 / 80 | app 203/297、reader 8/34、webtoapp 1/12、buildSrc 1/2、Nightmare 1/2、antigravity-runtime 0/1 |
| 46–50 | 15 行，26 次 | 13 | 9 / 1 / 5 | app 12/24、reader 1/2，不能用专项数字代替汇总复验 |
| 51–95 | 369 行，602 次 | 290 | 83 / 108 / 178 | app 212/422、reader 76/166、Nightmare 2/14。312 次无常规候选中 5 次可追到上游生成输入 |
| 96–98 | 11 行，24 次 | 8 | 1 / 6 / 4 | 96、97、98 各为 1/4、7/13、0/7，V98-05 是 Python 工具入口 |
| 合计 | 613 行，1,000 次 | 525 | 190 / 156 / 267 | 常规源未命中 475 次。5 次另查生成源，其余 470 次须复核拟增、接线或别名 |

- 普通源文件数为 app 1,195、reader 478、Nightmare 16、webtoapp 5、antigravity-runtime 4、codex-runtime 2、buildSrc 13。只计上述源集 .kt/.java，文件数与类数、用例数不同。V59-07/08 三个候选来自 testComic，V78-02/03/05 和 V90-11 含 Java，不能只查 Kotlin 或只按文件名。reader 的源目录与模式扫描见 `libraries/reader/app/build.gradle.kts:71,101-124`。
- 51–95 直接按完整类段取 286 次，V66-09 三个通配另命中 10、15、2 个短类，V66-10 的结果呈现模式命中 2 个，再加 4 次才是 290。方法限定且类在常规源的 12 次中，8 次见方法或方法名前缀，4 次未见。V80-08 的大写前缀须保留连字符。R2 两个在 `apps/android/src/test/java/com/kiyori/integration/http/Round2AuditVerificationTest.kt:340,499`，R3 三个在 `apps/android/src/test/java/com/kiyori/integration/http/Round3AuditVerificationTest.kt:294,345,421`。漏掉这五次会得到 285。V86-08 在 `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliLibraryTest.kt:97` 有 history 前缀，仍须补三元组和回环。
- 分开处理 V43-09、61、65、94 中 1/5/8/2 个以星号连接类与方法提示词的模式。比如 `*UsageReadProjection65Test*count*` 的 count 只能提示要验的分支。先找拟建 UsageReadProjection65Test，再核方法名与样本，保留原始模式做实际发现比较。不要把整个模式当短类，也不能凭命中 count 的任意方法签收。
- 01–98 共 60 行显式指定 instrumentation 的 class 参数，按逗号拆成 63 次，12 次见常规类，51 次未见。 全限定类按模块 `src/androidTest` 的包与类交集计。控制台总量不能证明单个 class、#method 或逗号列表中的每个目标。V21-03 的 `libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt:19-42` 有测试入口，但仅有该入口不能证明逐起点迁移。
- 01–98 操作列中显式 ci.test. 模块共 44 个不同名字，16 个有文件，28 个未见，后者 18 个在 50 的路径表，10 个未列。 只有文件存在的先验，不推断可导入。三项关联旧 W 的例外见下表。其余未列同路径的七项为 V01-09、V16-05、V35-06/07/08、V44-09/10，依原案分别核 gradle_contracts、coroutine_ownership、android_component_contract、android_network_policy、android_signing_roles、ubuntu_install_evidence、issue_workflow 对应 test_ 模块，未启动该分支时保留待验。

## 3. 制度性与根因诊断

**名称到结果有三个断点。** 第一，类已存在而指定方法仍拟增。第二，上游测试经生成、排除与拆分，源文件命中不代表取到了目标任务。第三，合单把高优先级动作与其他测试前提串在一行，写集上限又禁止临时加文件。F49-01 至 05 已解决设计上的断言、身份、选路和比对口径，F50-04 已要求核发现集。下述增量限定为扩展到本轮目标、生成流程和原写集交叉核对时的具体漏项。

<a id="fix"></a>

### 第 100 篇逐单接入的勘误及例外

**先决**表示开始相应验证前必须具备。**后验**在提供方交付之后才可收齐。**条件**只随原 P2 或明确的跨单复验触发，不能把未触发写成通过。若旧 W 已列一个混合 V，该 V 的完整判据仍保留。可以先交付已验证的局部分支，最终签收须有全部条件证据，或由原责任人正式拆分任务范围、留下尚未履行的原行。不得据下表自行扩大 796 条写集。

| 继承入口 | 条件及差异 | 先后、补证和拒绝条件 |
| --- | --- | --- |
| W038，V06-02/03、V98-01 | 先决。撤销 06 L138 的旧目录，只认 50 L939 的 `apps/android/src/test/java/com/kiyori/feature/files/components/ArchiveVaultPresentationTest.kt`。旧包的同名类不得并建 | 按 98-A 先确认单一来源，再验保存后读错与单删一次。HistoryConfirmationTest 独立待核，不用同名路径冒充 |
| W070，V98-05、V81-11、V82-05 | 先决。按 98-D 先补登记现有 `tools/nightmare_mobile/test_integration.py`，82-A 只接存储端。W028 的同名工具测试不复用 | 在授权隔离输入上按 V98-05 两次生成并核新旧轮事件顺序，再按各 JVM 原行区分两份生成清单。原执行器、来源锁及生成内容不手改 |
| W001、W003、W014，G345 | 先决。F44-01 的冷检出先做受信准入，不能用候选的自选来源准备输入 | 先查受信 gitlink 和对象，再由授权环境准备两项终端输入，最后完整 readiness。PR 与 Build 分开取证，禁止让旧门禁报告代验。44-F/G 后才接 49-A/B/C |
| W028，V16-04、V09-07 | 先决。`tools/webtoapp/test_integration.py:10,13-18` 顶层导入 integration。第 16 篇根目录 dotted 入口改为第 50 篇 U | `& $py -B -m unittest discover -s tools/webtoapp -p test_integration.py` 后仍需 PreviewCancellationTest。V09-07 的工坊脚本及独立壳先按 48-C 验，阅读 BottomWebViewBackTest 随 09 的阅读窗口另核。三窗不能互签 |
| W012，V25-07 | 先决。T25-I 才提供 `ci/tests/test_okhttp_ownership.py`，复数目录 | 另行 `& $py -B -m unittest discover -s ci/tests -p test_okhttp_ownership.py`。单数 ci/test 的成功不满足该项。W007/W011 的 V25-02 还要分离 W012 交付的 ResponseHandoffTest 与 T25-H/F25-07 的 ProxyClientLifetimeTest，缓存寿命后验，不能由代理未决一格代签 |
| W050，G099，V13-04 | 先决。现有 QueuedTtsPlaybackTest 只证明原案例可定位。13-E 的 TtsInterruptionPolicyTest 未在旧写集逐名列出。13-H 的 TtsPreviewRouteTest 对应 F13-08 P2 | 先由原单核准实际测试落点与播放中断、终态，再由试听持有人补路由和设备。既有类可扩充时明确原筛选与新方法的对应并复核，不能直接删掉两条过滤器 |
| W036、W022、W011、W025，V34-01 至 05 | 先决。第 34 篇 L5103 规定首个生产文件同包。分别取 app 的 `com.kiyori.runtime.workflows.WorkflowSpecificTimeContractTest`、`com.kiyori.data.backup.MaintenanceLeaseClockTest`、`com.kiyori.platform.network.MihomoReadinessClockTest`，reader 的 `io.legado.app.domain.usecase.ImportBookshelfShapeTest`、`io.legado.app.help.storage.LegacySourceParsingTest` | 依 98-B 纠正 W036 四处用途，归 Android 工作流。V98-02 的 WorkflowPlanReconciliationTest、V98-03 的 MihomoRetirementTest 分属 71-C、89 的差量，不能抵日期与时钟断言。逐一确认路径后才收定向结果。W048 的 V46-03 共用 W022 的时钟证据，双引擎本身不能代签。V34-07 已有 DoubaoAsrClientTest，须补边界样本 |
| W028 及 T34-06、08、09 | 条件。前两项同包规则给出 `io.legado.app.ui.association.FileAssociationFailureTest`、`io.legado.app.model.ReaderDebugElapsedTest`。T34-09 首文件是 `tools/webtoapp/integration.py`，没有 JVM 包 | 后者在适配许可成立后由 W028 先确定自有模块测试落点及 ProjectFileTimeTest 的实际包名，不从上游抄写文件。`libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/NoUnboundedBitmapDecodeTest.kt:15,38` 是 18 的只读参照，既非 34 的时间测试，也不新派给 18 |
| W080、W083，V10-09/10 | 旧表只列 Adaptive10A1/2/3/4/6/7Test。V10-10 已被 W080 引用，J(5) 是完整折叠屏验证的额外前提，J(6) 与 J(7) 接 W080、W083。V10-09 的 J(8) 仅按原条件领 | 补齐后逐个替换模板数字，独立运行并验真实折叠姿态。现有 6 或 7 不代 5。仪器或设备不可得时保留现场待验 |
| W051、W056，V08-08、V18-05 | 跨单后验。ScreenCaptureResultContractTest、MemoryPressurePolicyTest 未逐名入表。后者源自 18H/F18-06，W056 只持附件池一侧 | 先验证采集准入、附件在途失效，由原单补系统授权、重建和各内存等级。若相应 P2 未实施，记录该 V 尚缺的分支，不借机改兼容入口或新建内存 owner |
| W065，G318–322，V41-01 至 06 | 先决为公共头和独立 CMake 夹具，先取 V41-03。W066–069 逐库接入后回到 W065 的 CppTerminalContractTest 和 CppBridgeContractTest，不能把终态集成结果当作下游开工前置 | 50 的 F → A → I。F 用 `cmake -S libraries/native_support/test -B build/tooling/kiyori-jni-test`、`cmake --build build/tooling/kiyori-jni-test --config Debug`、`ctest --test-dir build/tooling/kiyori-jni-test -C Debug --output-on-failure --no-tests=error`。A、I 逐原行核主机与设备方法。W069 仍保留 V41-10。F41-06/07/08/09 仅随对应分支另领改动，涉及它们的既有跨项验收照留，V41-07/08/09 不由 F 或 Debug 一并结案 |
| W071、W091，V27-01，V26-05，V38-06 | 已挂 V 的前提。在 50 的路径表未见 `ci/test/test_android_dependency_usage.py`、`ci/test/test_mmd_asset_paths.py`、`ci/test/test_manual_verification_inputs.py`。对应 27-C、26-E、38-B | 先核原单能否提供测试及映射，再由 W071/W091 共享第一项的同候选记录。后两项分别验纹理与手动输入责任。工具目录的宽发现不能抵偿未落地模块，设备检查另授权。V48-06 还须单验 asset_removal |
| W091，V26-06 | 条件。50 L1380–1381 有盘点实现与测试，L1643 未列 V26-06。若承接 26-A/F26-06 的实作或据此签资产账，须补这条原验证 | `& $py -B -m unittest ci.test.test_asset_inventory` 及原包内外各层对账，保留签名、断网首开与安装副本证据。若仅做既有终包检查，不把整个 P2 提升为开工条件。26-E 两图无改动许可 |
| W053，V90-06/07 | 后验。DocumentPrintCancellationTest 已是原拟建文件，打印选页和文本分片共用类 | 只交差量给 W053。一次类调用分别收选页、空交集、取消与超长单行，另取真实预览，文本通过不证明页码正确 |

**余项如何领。** 01–45 的 134 次无常规候选，按同模块测试文件主名与旧写集相交，83 次有同名拟增，51 次未列。后者在 06/13/14/18/34/36 分别为 6/4/4/3/8/2 次，共 27 次。加表外第 10 篇两个模板号是 29 个复核点，不能据此宣称少了 29 份必建文件。06 的确认、选取器、权限、加载和刷新测试，13 的两项动效，14 的消息键与三个投影，18 的观察者及嵌入式修剪，36 的 PickerLocaleContractTest、WorkflowCountCopyTest，连同其余未入表者，只在原案或跨项实际触发时核准。第 7 章“核”逐项给出全部原名。P2 未开工不得自动领取产品路径。

## 4. 发现清单（Findings）

| 编号 | 等级 | 位置与触发 | 现象与影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F99-01 | P2 | `apps/android/src/test/java/com/kiyori/data/repository/MemoryRetrievalScorerTest.kt:9-14`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursorsTest.kt:10,26,52,63`、`apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerInteractionTest.kt:51-59`。把四条新增方法筛选合入已有类时 | 类有基线用例，目标 totalOrder、overlappingFailedDrafts、heatmapEmptyDomain、mixRestoresFraction 仍未见。按类成功签收会漏排序、失败草稿、空域与恢复 | 类候选和方法执行共用一位状态 | 低 | 不改产品算法或现有断言 |
| F99-02 | P2 | `libraries/nightmare/build.gradle.kts:63-72,90-105`、`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareNightmareTask.kt:33-35`、`tools/nightmare_mobile/integration.py:309-317,397`。仅扫描常规目录或直接统计上游时 | V81-11、V82-05 五个模式可能被误列缺类或免验。另有独立全屏任务，主任务清单并非整个运行清单 | 未把生成来源、实际输出与终结任务放在同一轮对账 | 低 | R48-04，来源锁、执行器和独立命名空间冻结 |
| F99-03 | P2 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/QueuedTtsPlaybackTest.kt:13-20`、`tools/android/select_targeted_tests.py:74-87,121-129`。W050 继承 V13-04 时 | 既有停止用例能命中，两个测试名没有独立落点。按原写集直接发单，可能漏掉中断或早领另一项试听工作 | 旧单收全行，未分开当前持有人、外部测试提供方与后验时点 | 低 | R48-02/10，不转移播放器与试听控制权 |

F99-01 对应 V68-06/08、V95-06/08。F99-02 只判识别链，现有 testDirectory 声明和编译依赖是保护，未推定任务漏执行。F99-03 只治理单间依赖，不改 G099 或 F13-08 的等级。以上均为条件性误签风险，未观察到现场误签。

<a id="steps"></a>

## 5. 分阶段打磨与重构方案

以下为后续获准后在报告库独立交接副本拟建的三个文件，均尚不存在。第 100 篇消费只读副本。产品上的 `ci/test/test_evidence_matrix.py`、`ci/test/test_evidence_identity.py`、`ci/test/test_evidence_replay.py` 及 `ci/script/check_gate_results.py` 仍由 W001/44-G 独占。只传合成契约，不让产品 CI 读取外仓私有报告。

| 阶段和唯一负责人 | 互斥写集，报告库根相对 | 接口、守卫和验收 | 停止与回滚 |
| --- | --- | --- | --- |
| 一，99-A 验证清单维护者，F99-01 → V99-01/02 | `work/full-audit-2026-12-26/review/verification-targets.tsv` | 冻结原 V，`expand(V,ordinal,module,pattern) → requiredClass,requiredMethod,scenario`。保留重复模式的顺序，目标有专属方法时要求方法和场景都实收。先核 96-A 的 F/G，再比较四个缺法与 V80-08 五个前缀 | 发现缺号或用类代方法，撤未核的命中状态，恢复原行与待验 |
| 二，99-B 生成证据维护者，F99-02 → V99-03/04 | `work/full-audit-2026-12-26/review/verification-outputs.tsv` | 消费 A 的目标，`join(input, generator, sourceSet, task, run, class)` 关联生成输入、实际输出清单、编译及执行。按完整任务路径留主任务和终结任务，单个来源可关联多次执行 | 锁或生成来源变更立即使下游证据过期，只撤本次联结，保留原记录及上游 |
| 三，99-C 工单验收维护者，F99-03 → V99-05/06 | `work/full-audit-2026-12-26/review/verification-owners.tsv` | 读 50、96、当前分期与 A/B，`bind(W,V,scenario,provider,phase,artifact)`。路径唯一写手，消费者不限。分“原单先决、接入后验、条件增量”，先验证解锁节点，再排汇合回放 | 出现环、未领夹具、别名碰撞或未决被签收，退回该项和下游，撤汇合记录，原单及历史未验状态保留 |

排程先拆提供与验收节点。例 W065 公共夹具可解锁下游，终态回放反向依赖 W066–069 的实际接入，不生成整单环。缺输入时继续独立的静态核验，禁止以自动跳过释放交付。对真实产品写集的增减均由原责任人和总单重新核准，本篇无产品改动权。

## 6. 兼容性、风险与红线核对表

| 控制 | 验收边界与退回条件 |
| --- | --- |
| R48-01/02/03/05 | 自有 APK 0.1.0/1、库 0.1.0，com.kiyori、com.ai.assistance.operit、终端身份、兼容 Java/AIDL、JNI 签名、Parcelable 顺序、历史路由、偏好、市场版本和 ToolPkg/MCP 协议均冻结。壳、浏览器、播放器、下载、仓储与 Room writer 各持原事实。旧代不能改新代，未知提交不可重发或静默换源。错配先停副作用 |
| R48-04/10 | reader 不依赖 app，Nightmare 保留 MainActivity、HarnessViewModel、com.abrah.nightmare、Foxlet、存储和执行器。webtoapp:shell 独立。09-E、20-F、21-E、T25-A、26-D 的 24 处源路径只读，W028/48-C 只可在合同内适配，不改上游、来源锁、补丁登记和生成目录。terminal 仅父仓 gitlink。B 的 49 个候选重核，未批准删除 |
| R48-06/07 | W024 以原 kapt 冻结 Room 37 后才到 W090 和后续隔离评估。ObjectBox 5.4.2、模型、UID 与备份原样保留。题库两库同代恢复，先静默再切换，拒绝半代、清库降级及删除恢复日记。Office、Ubuntu、FFmpeg、ONNX、Mihomo、模型及本地固定输入和许可完整保留，被忽略输入缺失只记环境阻塞 |
| R48-08/09 | README 双语、历史证据、许可证和署名保护。远端、真实网络、服务、专有输入、签名、设备、系统变更各需相应授权。测试只用隔离合成数据，先脱敏，再留必要代号、计数、摘要及受控位置。凭据、日志正文、数据库、包体和原始追踪不入报告库。真实 CI 只用相应已授权事件和匹配候选 |
| [97 分期](97_integrated_priority_roadmap.md) 与 [98 裁决](98_integrated_redline_review.md) | 97-A 先判输入改写与排队，97-B 分来源准写和目录附件读取，97-C 分读端修订和实际引擎。98 的 700 个路径中 42 个被多篇提及、77 个碰旧锁，交集 14。先按第 98 篇逐文件定角色，不能把剩余路径全算新写集。测试补登记与生产放权分开 |

## 7. 防退化制度与自动化守卫设计

<a id="join"></a>

### 受信计划与合跑

1. 执行者在获准环境确定产品候选、比较起点、未提交差异指纹、报告版本、锁定工具链与输入。Windows 在产品根使用 `$py = '.\.venv\Scripts\python.exe'`，所有裸 python 改用 `& $py`，保留原参数。替换真实且已核准的变量与占位符，整个 -P 属性加引号。`& $py -B tools/android/select_targeted_tests.py --base $baseSha` 与显式路径二选一，只输出建议。`tools/android/select_targeted_tests.py:12-16,134-145,153-163` 只有三个模块键，空变化也可正常退出。候选不得删减受信必跑集合。
2. 计划键取报告版本、F、G 或治理来源、原 V、场景、正反断言、输入代、环境轴。执行键另取候选、工具链、完整命令及顺序、任务图、过滤器、源集、夹具、缓存状态、变体、包摘要、签名锚点、安装代、设备和时间窗。只有所有相关执行条件一致才合跑，仍须逐格映射报告和实际方法。完整命令相同但故障点、样本代或预热状态不同必须分轮。V22-04/05/06/07/09 与 V32-05 同一类保留六条，分别核重开、屏障、故障、FTS 与跨会话分支。V62-03/04/08 的 `*AttachmentPreparationTest` 还可能选到 62-E 的 MnnAttachmentPreparationTest。两类拟建后核实实际包并按全限定名分别跑 62-A 和 E，禁止合计数抵漏项。按 98-C 保留 62 原行的其余选择器。V97-04 的两个完整类名是 62-A 的 AttachmentPreparationTest 与 AttachmentMarkupCodecTest，V98-04 才是 62-A 和 MnnAttachmentPreparationTest 对照。
3. **计划差集**按序号保留重复模式。取当次真实执行清单，按模块、任务、类、方法、参数与场景匹配，逐个报告缺项、重复、意外扩入、跳过与失败。空计划、NO-SOURCE、过滤零命中、全跳过、强制重测仅命中缓存、旧 XML、缺必需结果均拒绝通过。预期负例必须到达被测拒绝点，编译失败、环境不齐或找不到方法均不算正确拒绝。状态分为受阻、未验、实测失败、通过。只有全格齐且所有断言成立才签通过。失败复跑另加轮次，不抹除失败。
4. **互斥**。Gradle 串行，包括独立工程和变体，超时等原进程退出并封存当轮证据。生成与资产同步先于打包。reader 全量单独无 --tests，按 `libraries/reader/app/build.gradle.kts:130-132,144-148,154-174` 查两池实际图和互补 XML，定向只收当次原任务。Nightmare 先检查 `prepareNightmare` 是否确产预期测试，再区分主任务及 testResultsFullscreen。主任务显式筛选不自动代表终结任务持有相同筛选条件。设备按序列、包、用户与全局设置独占，性能独占环境、固定同类缓存，保留失败轮和超时。硬件、输入、工具链或计时窗变动即失效。
5. **执行修订优先于复录**。第 49 篇 L193–227 的 C0–C10 及七项差异全部继承。V21-08 拆 app、reader connected 和 webtoapp 过滤三轮。V37-02 指定新输出，V37-03 仅隔离副本，不回写正式基线。V27-02/07/08 分开优化包、同次映射和普通包。V42-04/05/06 等拟建项先交付。V20-03 等系统设置需独立授权并能恢复旧值，否则不执行。第 50 篇第 7 章补充 U/O、W008 双轮生成、W017 本地预览、W071 独立壳等前提。最后只在许可的产品验收轮串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，核实实包和受信签名。构建、安装、远端、现场互不代签。

### 第 100 篇接入格式

以 `(report,revision,V,ordinal,scenario,assertion,axis)` 为不可复用的验收主键，同一场景可通过独立关系表指向多 F 与多个消费单。A 提供原文路径、物理行、F/G、完整选择器与候选等级，B 提供运行 ID、输入和实际输出、任务、方法及脱敏证据，C 提供唯一写手、消费者、前置、条件、处置和撤回范围。无明示 F 关系时先纳入原篇全部 V，再由责任人核第 5、7 章及判据裁细。不得凭编号尾数自动配对。追加 99 自有六项及 100 自有 V 用独立来源，不递归吸收本章复录表。收到旧 49、50 正式附录后按 F 重定位并重验逐字内容，保留原正文行号，禁止把本篇定位表等同两篇已正式收件。

<a id="route"></a>

### 逐篇原始验证矩阵

[01](#q01) · [02](#q02) · [03](#q03) · [04](#q04) · [05](#q05) · [06](#q06) · [07](#q07) · [08](#q08) · [09](#q09) · [10](#q10)

[11](#q11) · [12](#q12) · [13](#q13) · [14](#q14) · [15](#q15) · [16](#q16) · [17](#q17) · [18](#q18) · [19](#q19) · [20](#q20)

[21](#q21) · [22](#q22) · [23](#q23) · [24](#q24) · [25](#q25) · [26](#q26) · [27](#q27) · [28](#q28) · [29](#q29) · [30](#q30)

[31](#q31) · [32](#q32) · [33](#q33) · [34](#q34) · [35](#q35) · [36](#q36) · [37](#q37) · [38](#q38) · [39](#q39) · [40](#q40)

[41](#q41) · [42](#q42) · [43](#q43) · [44](#q44) · [45](#q45) · [46](#q46) · [47](#q47) · [48](#q48) · [49](#q49) · [50](#q50)

[51](#q51) · [52](#q52) · [53](#q53) · [54](#q54) · [55](#q55) · [56](#q56) · [57](#q57) · [58](#q58) · [59](#q59) · [60](#q60)

[61](#q61) · [62](#q62) · [63](#q63) · [64](#q64) · [65](#q65) · [66](#q66) · [67](#q67) · [68](#q68) · [69](#q69) · [70](#q70)

[71](#q71) · [72](#q72) · [73](#q73) · [74](#q74) · [75](#q75) · [76](#q76) · [77](#q77) · [78](#q78) · [79](#q79) · [80](#q80)

[81](#q81) · [82](#q82) · [83](#q83) · [84](#q84) · [85](#q85) · [86](#q86) · [87](#q87) · [88](#q88) · [89](#q89) · [90](#q90)

[91](#q91) · [92](#q92) · [93](#q93) · [94](#q94) · [95](#q95) · [96](#q96) · [97](#q97) · [98](#q98)

每节先列 F 所在原行和第 96 篇主组，再列附录**路径行**和产品行段。交表示同一路径且与第三格该路径后首组可解析的数字区间有重合，同表示路径同但按该保守规则无法证交，补表示该格没有同一完整路径，常为调用另一端或反证。一个 F 可同时有多类摘录。行段只作定位，不给新增写权。V 引用栏只提取原 V 行中完整同篇 F 标记，起止号只代表字面出现，简写、省略项及区间内部仍要回原篇核；**每个 F 均以同节 V 全集作复核起点**，该栏仅用于加速定位。

每个 V 的 L 指原报告行，引用段为该篇第 8 章共同条件或补充验证，原文中的“本章”“上文”和变量均回原篇。49/L 是旧矩阵修订行。前缀现、补、拟、场分别指现有入口、需补证、拟建、现场为主，放、包、机、测、限分别为回放、制品、设备、测量、受限；其余行“原前提”要求读引文和同行条件，补、机、包、限只作关键词提示。W 是旧 50 命令表引用，缺 W 绝不表示豁免。每行证据均按上述三表留存，逐一执行正反样本，缺任何强制格不通过。

**筛**按原行 --tests 值的顺序，**仪**按仪器类参数顺序。类表示一个常规候选，群后为展开类数，法表示见方法或前缀，缺法表示有类未见所需方法，生成表示只有上游生成线索，“拟”加数字表示常规源未见但旧 W 同模块测试文件同名，核表示还要核实新单、拟建、别名或生成来源。未列筛不代表不需要单测。所有行均待验，原命令含历史写法与须授权操作，不得整表直接执行。

<a id="q01"></a>

#### 01 Gradle 构建速度、KAPT→KSP 与 18 模块依赖目录治理

[原篇](01_gradle_build_kapt_dependency.md) · 第 7 章 L178–185 · 第 8 章起于 L186 · 9 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L103 F01-01 | G001 | L209交 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateShellStringsTask.kt:31-34`，L222交 `tools/webtoapp/configure_build.py:60-63` | 按全节核 |
| L104 F01-02 | G002 | L235交 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:38-42`，L249同 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:54-58` | 按全节核 |
| L105 F01-03 | G003 | L263同 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt:31-34`，L276交 `libraries/webtoapp/shell/build.gradle.kts:336-338` | 按全节核 |
| L106 F01-04 | G004 | L288同 `libraries/reader/app/build.gradle.kts:144-147`，L301同 `libraries/reader/app/build.gradle.kts:105-109` | 按全节核 |
| L107 F01-05 | G005 | L315同 `libraries/webtoapp/build.gradle.kts:71-76` | 按全节核 |
| L108 F01-06 | G006 | L330同 `apps/android/build.gradle.kts:1617-1622` | 按全节核 |
| L109 F01-07 | G007 | L345交 `libraries/webtoapp/build.gradle.kts:105-107`，L357交 `gradle/libs.versions.toml:50-50` | 按全节核 |
| L110 F01-08 | G008 | L367同 `apps/android/build.gradle.kts:1179-1184`，L382交 `apps/android/build.gradle.kts:393-395` | 按全节核 |
| L111 F01-09 | G009 | L394同 `build.gradle.kts:79-83`，L408交 `tools/android/check_environment.py:69-72` | 按全节核 |

> 以下十项均为 `verification_pending`，命令均未执行。后续仅在获授权、gitlink 可用、工具链和固定输入完整的开发机，用隔离基线与候选工作区从产品根按顺序执行。用现有 JDK/NDK/Wrapper 和项目 .venv，确保依赖与外部任务所需输入已备。禁止上传构建扫描、密钥或完整本机日志。命令中的测试和验证文件若为新增，限相应工单合入后。与正式构建分开做性能采样。

> 所有计时只比较同类缓存状态、相同 worker 上限和相同 daemon 策略。冷构建使用独立空产物目录，不清理开发者缓存。任一关键制品或数据合同不满足时，撤回相应工单，保留差异证据。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V01-01 | L192 | 现·包 49/L268 · W008 | `.\gradlew.bat help --warning-mode all --stacktrace --no-configuration-cache --profile`，再用同参数执行 `.\gradlew.bat :app:assembleDebug --dry-run --warning-mode all --stacktrace --no-configuration-cache --profile`；栈不足时在隔离诊断 init script 为 debugCompileClasspath 和 debugRuntimeClasspath 加 incoming.beforeResolve 记录阶段、项目和首个外部栈帧，单独用 -I 复跑 | 分清插件配置、图计算和任务动作。ObjectBox 只记基线，其它新增配置期解析须有责任帧和处置。无栈不强归因 |
| V01-02 | L193 | 现·包 49/L269 · W008 | `.\gradlew.bat :webtoapp:shell:generateShellStrings --configuration-cache --configuration-cache-problems=fail --rerun-tasks`，再对 `.\gradlew.bat :app:assembleDebug --configuration-cache --configuration-cache-problems=fail` 各重复同命令两次 | 首次实际执行不访问 Project，第二次同参数复用配置，无新增问题。第三方残余逐条登记，未通过前不全局开启 |
| V01-03 | L194 | 补·包 49/L270 · W008 | `.\gradlew.bat :webtoapp:compileDebugKotlin --dry-run`、`.\gradlew.bat :webtoapp:testDebugUnitTest --dry-run`、`.\gradlew.bat :app:assembleDebug --dry-run`，再执行 `.\gradlew.bat :webtoapp:shell:assembleRelease :webtoapp:syncShellTemplate` | 纯编译去除不必要 release 任务，需资产的测试和打包保留依赖。核对 template/webview_shell.apk 与 shell-release.apk 哈希一致、无宿主类、缺模板失败。Debug、Clone、Nightly 各验消费边 |
| V01-04 | L195 | 补·放 49/L271 · W008 | `.\gradlew.bat :buildSrc:test --no-build-cache --no-daemon --console=plain`，再执行 `.\gradlew.bat :webtoapp:generateWebToAppProtos :webtoapp:shell:syncShellRuntimeAssets` | 覆盖第 7 节删除、双候选、缺 ABI、失败夹具。独立空输出和已有输出的内容清单一致，原编译器输入和锁未变 |
| V01-05 | L196 | 现·放 49/L272 · 筛 类 · W090 | `.\gradlew.bat :reader:testDebugUnitTest`，再执行 `.\gradlew.bat :reader:testDebugUnitTest --tests io.legado.app.data.repository.LocalUiStatusMigrationTest` 和 `.\gradlew.bat help --profile --no-configuration-cache` | 全量两份 XML 合并与基线一致，定向只走原生任务。分类动作不进入 help，配置阶段不再读取 478 份测试正文，命令行过滤保持 |
| V01-06 | L197 | 现 49/L273 · W090 | `.\gradlew.bat :app:resolvableConfigurations :reader:resolvableConfigurations :webtoapp:resolvableConfigurations`，`.\gradlew.bat :app:dependencyInsight --dependency androidx.room --configuration debugRuntimeClasspath`。按实际可解析配置分别复跑 app、reader、webtoapp 的 debugCompileClasspath、debugRuntimeClasspath、处理器图及壳 releaseRuntimeClasspath，替换过滤为 okhttp、slf4j-api、datastore-preferences、compose、kotlin-metadata-jvm | 记录每图 requested、selected、reason，差异有登记。处理器图和宿主运行图独立验收，无原始 BC 重入、无阅读旧解析器泄漏，无未经批准的升级 |
| V01-07 | L198 | 拟·放 49/L274 · 筛 类/群2 · W090 | `.\gradlew.bat :app:tasks --all` 确认实际处理器名，基线 `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin --info`，候选加实有 KSP Debug 任务。随后 `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.data.model.ObjectBoxModelIdentityTest --tests "com.kiyori.data.db.AppDatabase*MigrationTest"` | 每库只生成一份实现，旧库可重开，Room 表结构、identity hash、DAO 行为不变，ObjectBox 原模型和备份零差异。无宿主导出 schema 时使用数据库副本比对，不要求篡改 exportSchema |
| V01-08 | L199 | 拟·机·限 49/L275 · 仪 类 | 专用授权设备上 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppDatabaseProviderExecutionMigrationAndroidTest`，并在隔离测试资料上以基线与候选分别验证宿主旧库升到 37、阅读 133、工坊 47 及 API23 壳导出安装 | 数据关系、使用记录与读取行为对等，工坊不破坏性回退，独立壳不含宿主。禁止用真实用户库做写入实验，单个迁移测试不代表全链 |
| V01-09 | L200 | 拟·包·限 49/L276 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_gradle_contracts ci.test.test_android_toolchains ci.test.test_player_assets ci.test.test_webtoapp_build_adapter ci.test.test_pr_check`，`.\gradlew.bat :llama:assembleDebug :mmd:assembleDebug :fbx:assembleDebug :nightmare:testDebugUnitTest` | 检查器正反夹具、生成一致性、CI 范围和隔离 JVM 通过。核对实际 CMake 命令、ABI、编译目标与三库产物；远端 PR 还需独立复核完整 lane |
| V01-10 | L201 | 现·包·测·限 49/L277 · W090 | 同机同输入 `.\gradlew.bat :app:assembleDebug --profile --no-configuration-cache --console=plain`，再在 V01-02 通过后以 --configuration-cache 对照。最后串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 区分首次空输出、无改动、普通 Kotlin 单文件改动、DAO 实现改动。各组预热一次后至少五对交错样本，记录配置、stub、KAPT、KSP、壳、终检、总时长中位数与范围、缓存状态和峰值内存。收益须超重复波动且其它组无持续回退，否则保留基线。最后核验 `build/android/app/outputs/apk/debug/app-debug.apk` 身份、签名、固定载荷、四项收尾结果和 SHA-256 |

<a id="q02"></a>

#### 02 单测二阶提速与定向选测补盲

[原篇](02_unit_test_parallelism_and_mapping.md) · 第 7 章 L230–238 · 第 8 章起于 L239 · 9 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L165 F02-01 | G010 | L260交 `tools/android/select_targeted_tests.py:85-87`，L272补 `apps/android/src/test/java/com/kiyori/feature/toolbox/AiDrawerShortcutsTest.kt:36-39` | 按全节核 |
| L166 F02-02 | G011 | L285交 `tools/android/select_targeted_tests.py:30-32`，L297补 `apps/android/src/test/java/com/kiyori/design/theme/KiyoriThemePackSafetyAndConsumersTest.kt:449-451` | 按全节核 |
| L167 F02-03 | G012 | L309同 `tools/android/select_targeted_tests.py:12-16`，L323补 `apps/codex-runtime/src/test/java/com/kiyori/codexruntime/CodexSandboxStorageTest.kt:56-57`，L334补 `apps/antigravity-runtime/src/test/java/com/kiyori/antigravityruntime/AntigravitySandboxStorageTest.kt:63-64` | 按全节核 |
| L168 F02-04 | G013 | L345同 `tools/android/select_targeted_tests.py:130-132`，L357补 `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/NightmareLocaleTest.kt:30-32` | 按全节核 |
| L169 F02-05 | G014 | L369交 `apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt:172-176` | 按全节核 |
| L170 F02-06 | G015 | L383交 `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:51-53`，L395同 `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:69-73` | 按全节核 |
| L171 F02-07 | G016 | L409交 `libraries/reader/app/build.gradle.kts:108-112` | 按全节核 |
| L172 F02-08 | G017 | L423同 `apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt:208-211` | 按全节核 |
| L173 F02-09 | G018 | L436交 `libraries/reader/app/build.gradle.kts:130-132` | 按全节核 |

> 以下均供具备完整环境的主开发机在产品根目录串行执行，Python 使用项目 .venv。此次未执行表内验证命令。新增文件或属性只在对应工单落地后可用。性能测量先固定提交、JDK、输入包及授权开关，保留每轮独立输出。Gradle 使用任务级 --rerun 强制测试重跑，若主机版本不支持，记录采用 --rerun-tasks 的差异并统一重建对照，不混合比较。

> 静态审计到此闭合。真实慢榜、测试覆盖等价、复用稳定性和性能收益均以上述主机结果为准。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V02-01 | L245 | 现·测 49/L291 · W090 | `./gradlew.bat :app:testDebugUnitTest --rerun -Pkiyori.test.maxParallelForks=4 --profile --no-daemon --console=plain` | 同机预热一次后至少五轮。取 build/android/app/test-results/testDebugUnitTest 下本轮 TEST-*.xml，以 suite name 和 classname 去重诊断、保留原始实例，按各套每轮时间合计的跨轮中位数降序报实际 Top 30、最慢方法、最大值、跳过原因和与 T 表交集。缺轮缺套不补零。profile 独立取任务时长，列出首次加载成本。 |
| V02-02 | L246 | 补·放 49/L292 · W003 | `python -B -m unittest ci.test.test_select_targeted_tests`，再 `python -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt` | 原有 Git、去重与边界测试保留，根输入按六模块修订。工具箱命中第 4 节 6 套或显式 app 全量，不把字符串断言当强依赖。 |
| V02-03 | L247 | 补·放 49/L293 · 筛 类 · W003 | `python -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt`，再 `./gradlew.bat :app:testDebugUnitTest --tests com.kiyori.design.theme.KiyoriThemePackSafetyAndConsumersTest --no-daemon --console=plain` | 打印 reader 两套及 app 消费者，分开执行所列命令，覆盖同版、旧版、零版和新版本接收。 |
| V02-04 | L248 | 补·放 49/L294 · W003 | `python -B tools/android/select_targeted_tests.py libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt`，再 `python -B tools/android/select_targeted_tests.py libraries/nightmare/upstream/app/src/main/res/values-ru/strings.xml` | 前者打印 app、codex-runtime、antigravity-runtime，后者打印 app 和 nightmare。分别执行输出，核对 CodexSandboxStorageTest、AntigravitySandboxStorageTest、NightmareLocaleTest 及独立全屏任务报告，不能由 app 编译替代。 |
| V02-05 | L249 | 补·放·测 49/L295 · 筛 类/类/类 · W009 | `./gradlew.bat :app:testDebugUnitTest --rerun --tests com.kiyori.runtime.browser.browser.Round2DownloadVerificationTest --tests com.kiyori.runtime.tools.agent.VirtualDisplayRegistryAndResolverTest --tests com.kiyori.feature.anime.AnimeScreenTest --no-daemon --console=plain` | 交替 1/4 forks，各重复至少 10 轮。先证读已开始、退避已进入、旧响应已终止，再判取消与晚到不覆盖。保留真实等待分支、触摸取消和旧 session 失效，零新增跳过、无假通过。 |
| V02-06 | L250 | 补·放·测 49/L296 · W090 | `./gradlew.bat :reader:testDebugUnitTest --rerun-tasks -Pkiyori.reader.test.maxParallelForks=1 --no-daemon --console=plain` | 无 --tests。对照组先存 build/android/reader/test-results 下两个任务的新 XML。02-D 后加 `-Pkiyori.reader.test.reuseMain=true` 再做 1 和 4 路，五对比较。核交集、并集、状态、跳过及峰值内存，三套之外无意外迁移。 |
| V02-07 | L251 | 拟·放 49/L297 · 筛 拟090 · W090 | 02-D 后 `./gradlew.bat :reader:testDebugUnitTest --rerun --tests io.legado.app.support.ReaderPoolOrderTest --no-daemon --console=plain` | 外层单一测试在同一 worker 内用 JUnitCore 显式编排 R10、R11、R34 正反序、重复及固定种子乱序共至少 20 轮，核每个子结果且不递归发现自身。记录 worker 身份、调度器、Context、任务与尾部哨兵，注入释放异常须明确失败。该命令不替代 V02-06。 |
| V02-08 | L252 | 拟·测 49/L298 | `./gradlew.bat :app:testDebugUnitTest --rerun -Pkiyori.test.maxParallelForks=1 --profile --no-daemon --console=plain`，依次改为 2、4，再按 V02-01 同口径采集。02-C 后另跑 `python -B -m unittest ci.test.test_summarize_unit_test_timings` | 固定 250 类回收，分别比较时间、长尾、真实内存及失败。验证重复 XML、旧结果、参数化身份、缺轮和独立跳过。无稳定改善就维持原默认值。 |

<a id="q03"></a>

#### 03 全进程冷启提速与 ContentProvider/Startup 深扫（增量深挖）

[原篇](03_multiprocess_cold_start_and_init.md) · 第 7 章 L198–204 · 第 8 章起于 L205 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L132 F03-01 | G019 | L228交 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811-813`，L240同 `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:371-375` | 按全节核 |
| L133 F03-02 | G020 | L254交 `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:18-21` | 按全节核 |
| L134 F03-03 | G021 | L267交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:86-88`，L279同 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:799-802` | 按全节核 |
| L135 F03-04 | G022 | L292同 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt:181-183`，L304同 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:345-348` | 按全节核 |
| L136 F03-05 | G023 | L317交 `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashProcessIdentity.kt:19-22` | 按全节核 |
| L137 F03-06 | G024 | L330交 `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt:59-60` | 按全节核 |
| L138 F03-07 | G025 | L341交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:35-38` | 按全节核 |
| L139 F03-08 | G026 | L354同 `apps/android/src/main/AndroidManifest.xml:354-357` | 按全节核 |

> 以下均为后续有完整输入、构建环境和获准测试设备时的建议，**本轮全部未执行**。命令在产品仓根串行运行。拟新增测试须在相应工单落地后执行，测试过滤为空不作通过。仅使用脱敏、可丢弃的测试资料，不操作用户库，不向非导出组件放宽授权。

> 静态结果截至上述双 HEAD。没有现场证据支持 P0、真实耗时排名或已完成修复的判断。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V03-01 | L211 | 现 49/L312 | 对 debug、clone、nightly、release 分别以实际名替换 v，运行 `.\gradlew.bat :app:dependencies --configuration vRuntimeClasspath --console=plain` 与 `.\gradlew.bat :app:dependencyInsight --dependency startup-runtime --configuration vRuntimeClasspath`，再查 firebase、mlkit、profileinstaller、splitties、geckoview | 归档选择版本和来源，补齐本地 AAR 与获准的 terminal 合并边界。未解析项不得填零 |
| V03-02 | L212 | 现 49/L313 | `.\gradlew.bat :app:tasks --all` 确认各变体任务，再逐个执行 `.\gradlew.bat :app:processDebugMainManifest --no-daemon --console=plain` 及 Clone、Nightly、Release 对应任务，留存 merged XML 与 blame | 每个变体给出最终候选、移除、重写、来源与进程，15 项逐项销账，所有新增项有归属 |
| V03-03 | L213 | 现·包·机 49/L314 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，对 `build/android/app/outputs/apk/debug/app-debug.apk` 运行 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk`，其他获准变体逐包复核，测试机 `adb shell dumpsys package com.kiyori`，clone 改包名 | 对齐 APK 与安装态，记录 SHA-256、API、enabled、UID、Gecko、生成 authority、Startup 根和递归边。仅有源码计数不得过关 |
| V03-04 | L214 | 补·机 49/L315 · 筛 拟023/类 · W023 | `.\gradlew.bat :app:testDebugUnitTest --tests "*ProcessStartupPolicyTest" --tests "*KiyoriApplicationWorkManagerConfigurationTest"`，再在 API 26、27、28、31+ 测试机分次冷启并 `adb shell ps -A` | 隔离服务无宿主访问，旧 API attach 不依赖未就绪 Application，异常分类稳定；主恢复一次且无越序写，损坏日记仍锁定 |
| V03-05 | L215 | 拟·机 49/L316 · W023 · 仪 核/核 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.provider.ProviderColdEntryTest,com.kiyori.runtime.api.voice.relay.TtsFirstCallTest"`，补测系统 SAF、授权阅读、分享、账号、代理、TTS 和工坊首次入口 | 安装与业务请求分段，权限拒绝一致；无 SAF 不建目录，工作区冲突可诊断，数据根不越界，TTS 同时首屏时无死锁，主体不重复 |
| V03-06 | L216 | 补·放·机 49/L317 · W041 · 仪 类 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.player.runtime.PlayerRuntimeServiceAndroidTest"`，分别注入采样异常、默认网络、绑定网络与重绑 | 不同进程、代际正确，同网一次能力读取，失败后注册余额 0，ready 与失败互斥；记录 bind 到 ready 和首帧 |
| V03-07 | L217 | 补·机·测 49/L318 · 筛 类 · W043 · 仪 类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*FFmpegRuntimeProtocolTest"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.ffmpeg.runtime.FFmpegRuntimeServiceAndroidTest"` | 首绑、首提交、首回调、首终态分别计时。复测积压、空目录、probe、死亡、重绑和会话 0，主线程及 Binder 不全扫，旧探测不删新任务，保护与拒绝语义不变 |
| V03-08 | L218 | 拟·机 49/L319 · W023 · 仪 类/核 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.util.crash.CrashReportStoreAndroidTest,com.kiyori.feature.recovery.RecoveryPresentationTest"`，隔离样本另用 `adb shell am start -W -n com.kiyori/com.ai.assistance.operit.ui.recovery.DataRecoveryActivity`，崩溃页走应用内受控入口 | 测偏好损坏、镜像缺失、冷主进程、升级、旋转和交接失败，报告可读且不误标解决，救援不自动运行 SQL，语言主题不串代，浮窗行为不变 |
| V03-09 | L219 | 场·机·测·限 49/L320 · W023/W041/W055/W070 | 在受控诊断构建对照 `adb shell dumpsys activity providers` 和 `adb shell ps -A`，从 Android Studio 记录各进程冷启动方法跟踪，覆盖主、工具、预览、Node、音乐、真实 Gecko 及 SDK 首用 | 补齐每 PID 的安装、Initializer.create、SDK 实例化与首次使用时点，验证 FCM 未配置/已配置及 OCR。实例化不等于联网，未授权实网保持未决。无敏感参数落盘 |
| V03-10 | L220 | 场·机·测 49/L321 · W023/W041/W043/W055/W070 | `adb shell perfetto -o /data/misc/perfetto-traces/kiyori03.pftrace -t 20s sched freq am wm gfx view binder_driver dalvik`，另终端触发合法入口；`adb pull /data/misc/perfetto-traces/kiyori03.pftrace` 至授权诊断目录。StrictMode 另轮执行 | 同机、同温、同数据、同编译状态按全冷、主热子冷、热重入各至少 20 对交替样本，计 attach、Provider、onCreate、bind、ready、首请求与可操作帧。报 p50/p95、失败和慢帧，主指标与慢帧率相对恶化不超 5%，原零保持零。未达样本或只前移绑定无端到端收益，不宣称提速 |

<a id="q04"></a>

#### 04 跨进程视觉/转场/任务栈融合补盲（增量深挖）

[原篇](04_cross_process_fusion_and_chrome_sync.md) · 第 7 章 L145–153 · 第 8 章起于 L154 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L86 F04-01 | G027 | L173交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:387-389`，L185交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:841-843` | 按全节核 |
| L87 F04-02 | G028 | L197同 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:157-162`，L212同 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:3272-3275` | 按全节核 |
| L88 F04-03 | G029 | L225同 `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:278-283`，L240交 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:351-355` | 按全节核 |
| L89 F04-04 | G030 | L254交 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:85-88`，L267交 `apps/android/src/main/java/com/kiyori/feature/player/PlayerControls.kt:661-663` | 按全节核 |
| L90 F04-05 | G020 | L279交 `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:18-21` | 按全节核 |
| L91 F04-06 | G031 | L292交 `apps/android/src/main/res/values/themes.xml:11-13`，L304交 `apps/android/src/main/java/com/kiyori/feature/player/PlayerScreen.kt:192-195` | 按全节核 |
| L92 F04-07 | G032 | L317交 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportViewModel.kt:118-123`，L332同 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:254-257` | 按全节核 |

> 以下 8 项均未执行。命令供以后获准且输入完整的开发和测试环境使用。使用隔离测试机、可弃样本与脱敏记录，主包冷启后按真实 UI 进入非导出页，禁止用 shell 直接启动内部组件。抓取任务和窗口信息时仅在本机核对必要字段。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V04-01 | L160 | 现·包 49/L333 | `./gradlew.bat :app:processDebugMainManifest --no-daemon --console=plain`，再串行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，用 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk` 对照合并结果 | 9 个已列导出入口逐一核对，依赖新增项另列。播放器两个窗口均留主进程，服务进程、导出与 affinity 无意外变化 |
| V04-02 | L161 | 补·机 49/L334 · 筛 类 · W035 | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageEditorDeepRegressionTest" --no-daemon`，外部测试调用方发起 EDIT 后退后台，`adb shell am kill com.kiyori`，确认进程已更替再经 Recents 恢复 | 仅当进程真的更替才计样。副本返回一次，取消与失权写入零，冲突和内部图库不覆写原调用者；SEND、多图分享列表与 Main 附件路径分别核对 |
| V04-03 | L162 | 补·机 49/L335 · 筛 类 · W042 | `./gradlew.bat :app:testDebugUnitTest --tests "*PlayerSurfaceLeasePolicyTest" --no-daemon`，桌面小窗恢复、快速换片、旋转、权限往返后用 `adb shell dumpsys activity activities` 核对 | 新宿主只认领一次，旧回调不影响新会话，派发与窗口承接可区分。Surface 同时有效 owner 不超过一个，窗口移除后没有孤立播放 |
| V04-04 | L163 | 补·放 49/L336 · 筛 类 · W023/W073 | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriGlobalAppearanceEngineTest" --no-daemon`，以发送夹具冻结甲窗口 IO，先提交乙，再释放甲。另模拟哈希相同的冷启先交接 | 旧输入不得获更高序号，未完成输入不外发。包、字体、语言、触感同源；同哈希时首个目标也收到完整内容，预览外发零 |
| V04-05 | L164 | 场·机·测 49/L337 · W042 | `adb shell dumpsys window windows` 结合测试机系统录屏，API 30、31、34+ 下冷开、热开、旧 VIEW、桌面小窗恢复，交叉系统明暗和应用强制极性、三键和手势 | 单列系统帧与应用帧。确认白底来源后才实施 G，变更后不新增反色跳帧、双重开闭动画或系统栏残留。取消预测返回保持原窗 |
| V04-06 | L165 | 拟·机 49/L338 · 筛 拟077 · W023/W077 | `./gradlew.bat :app:testDebugUnitTest --tests "*CrashTaskContractTest" --no-daemon`（A 实施后）。授权测试夹具分别触发两类报告，用 `adb shell dumpsys activity recents` 和 `adb shell dumpsys activity activities` 对照 | APP_FATAL 保留既定重启语义。播放器故障 Back、恢复成功、过时代际、派发异常分列；派发异常未解决，主进程拒绝有可见反馈，外部来源任务无误清 |
| V04-07 | L166 | 场·机 49/L339 · W023/W077 | `adb shell am start -W -a com.ai.assistance.operit.action.OPEN_DATA_RECOVERY -p com.kiyori`；另经系统文件选择器预热 Provider 后由实际外部 Activity 打开。API 32 与 33+ 切语言和主题，只查看，不执行恢复 | 分列冷、热进程。诊断和救援界面可操作，栏图标可辨；配置缺失不阻断报告，不写主偏好。按发起方式验证返回及卡片归属 |
| V04-08 | L167 | 场·机 49/L340 · W042 | `adb shell dumpsys activity services com.kiyori` 和 `adb shell dumpsys activity recents`，对照播放中换字体、禁触感、减弱动效、语言切换，再走 TTS、Assist、Widget 和两项 Tasker 配置 | 暗色画布保留，已确认字体生效，禁触感后反馈调用零，服务通知与已支持语言一致；辅助跳板无残卡，配置返回调用者，服务未因换肤重复创建 |

<a id="q05"></a>

#### 05 多进程 IPC 健壮性、跨进程存储竞态与进程死亡恢复

[原篇](05_multiprocess_ipc_storage_and_leases.md) · 第 7 章 L172–178 · 第 8 章起于 L179 · 11 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L106 F05-01 | G033 | L201交 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:113-115` | 按全节核 |
| L107 F05-02 | G034 | L213交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:109-112`，L226同 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:650-654` | 按全节核 |
| L108 F05-03 | G035 | L240交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:224-227`，L253交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:265-268` | 按全节核 |
| L109 F05-04 | G036 | L266同 `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:44-48`，L280同 `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:56-57` | 按全节核 |
| L110 F05-05 | G037 | L291交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:283-287`，L305交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:297-300` | 按全节核 |
| L111 F05-06 | G038 | L318交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:674-678`，L332交 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderHost.kt:34-36` | 按全节核 |
| L112 F05-07 | G039 | L344同 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:785-788`，L357交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:213-216` | 按全节核 |
| L113 F05-08 | G019 | L370交 `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:371-375` | 按全节核 |
| L114 F05-09 | G040 | L384交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:203-207`，L398交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:100-103` | 按全节核 |
| L115 F05-10 | G041 | L411交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:170-172`，L423交 `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:206-209` | 按全节核 |
| L116 F05-11 | G042 | L436交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:100-105`，L451交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:133-138` | 按全节核 |

> V05 与 F05 按尾号一一对应。以下均为建议命令，**本轮未运行**。在另获授权、工具链和离线输入齐备的环境从源码根执行。先补各单所列场景；设备仅用可恢复测试数据，进程消失由测试替身、受控设备生命周期或自然回收观察，不对用户进程执行强杀。记录设备 API、变体、Git SHA、两端代际与失败分布。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V05-01 | L185 | 补·放·机 49/L354 · W022/W023 | `./gradlew.bat :app:connectedDebugAndroidTest`，补主进程、修复、阅读、工坊并发恢复及 Provider 冷启动测试。 | 竞争者只有一方准入，未静默零替换。中断重启保留原日志并可恢复，校验数据库、WAL 与偏好同代，无旧写回。 |
| V05-02 | L186 | 补·机 49/L355 · W041 | `./gradlew.bat :app:connectedDebugAndroidTest`，扩展 PlayerRuntimeServiceAndroidTest，配合 `adb shell dumpsys activity services com.kiyori`，覆盖全屏和小窗、两种死亡通知先后顺序、迟到销毁。 | 至少 20 轮显式重开后旧注册净增 0，DEAD 仅一次，Surface 无双持，旧死信不影响新代，无自动重载。 |
| V05-03 | L187 | 补·机 49/L356 · W043/W044 | `./gradlew.bat :app:connectedDebugAndroidTest`，扩展 FFmpegRuntimeServiceAndroidTest，取消分别早于创建和原生停止延后超过 2.5 秒。 | 终态前无删目录或发布，终态后只清本任务一次，迟到回调能结算。 |
| V05-04 | L188 | 补·机·限 49/L357 · 筛 类 · W045 | `./gradlew.bat :app:testDebugUnitTest --tests "*SandboxFilesystemEngineTest"`，再用 `./gradlew.bat :app:connectedDebugAndroidTest` 对两个配套 APK 的长短目录测 Parcel。 | 两端同一大小策略，边界内无缺项，越界明确失败，无超大事务、误报空目录或旧 epoch 通过。 |
| V05-05 | L189 | 补·放 49/L358 · 筛 类/类 · W046 | `./gradlew.bat :app:testDebugUnitTest --tests "*MusicSourceProtocolTest" --tests "*MusicSourceIpcTest"`，模拟网络完成后 reply 丢失、分片缺失和取消。 | 外部写调用计数为 1，失联结果可见，旧连接释放，显式新调用可重新绑定。 |
| V05-06 | L190 | 补·机 49/L359 · W047 | `./gradlew.bat :app:connectedDebugAndroidTest :reader:connectedDebugAndroidTest`，补全文追加、长选段、emoji 和嵌套 chooser。 | 短内容兼容，预算外无超大事务，全文仍可导出，选段提示与既有消费语义一致。 |
| V05-07 | L191 | 补·放·机 49/L360 · 筛 类/类 · W043 | `./gradlew.bat :app:testDebugUnitTest --tests "*FFmpegRuntimeProtocolTest" --tests "*FFmpegRuntimeMediaInformationParserTest"`，另用 `./gradlew.bat :app:connectedDebugAndroidTest` 注入活连接回调失败、真死亡与并发请求。 | 传输错误不清无关请求，真实死亡按代收口，丢回执不无限等待、不再提交，无残留 pending。 |
| V05-08 | L192 | 补·机 49/L361 · W023 | `./gradlew.bat :app:connectedDebugAndroidTest`，补镜像缺失、切换语言、四种普通子进程交替冷启动。 | 主 owner 为唯一镜像写者，子进程不打开宿主单进程 DataStore，最终投影与主值一致，无启动环等。 |
| V05-09 | L193 | 场·包·机 49/L362 | `./gradlew.bat :app:assembleDebug` 后用 `adb shell dumpsys activity services com.kiyori` 观察受控工坊 Node 重建，覆盖断开延迟、空绑定与并发状态查询。 | 仅新 Binder 可满足重启等待，超时不继续启动，旧回复不完成新查询，独立 shell 未改。 |
| V05-10 | L194 | 补·机 49/L363 · 筛 类/类 · W061 | `./gradlew.bat :app:testDebugUnitTest --tests "*PerformanceMonitorLifecycleTest" --tests "*PerformanceRecordsTest"`，再用 `./gradlew.bat :app:connectedDebugAndroidTest` 检查撤权、慢建档与主进程重建。 | 旧 stop 不撤新服务，预览不断、停录后无多余采样，.pending 如实显示中断，正常记录只封口一次。 |
| V05-11 | L195 | 拟·机 49/L364 | `./gradlew.bat :app:connectedDebugAndroidTest`，拟新增 PlayerTrackPayloadAndroidTest，测大章节列表与缩略图并发。 | 正常媒体完整回包，超预算只返回有界可见错误，加载状态可退出，Surface 交接仍按原序。 |

<a id="q06"></a>

#### 06 dsh-Go UI 规范长尾盲区复核（增量深挖）

[原篇](06_dsh_go_ui_coverage_gaps.md) · 第 7 章 L130–143 · 第 8 章起于 L144 · 7 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L84 F06-01 | G043 | L162交 `apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt:46-49`，L175交 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:253-256` | 按全节核 |
| L85 F06-02 | G044 | L188交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:519-522`，L201同 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:549-552`，L214同 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:556-560` | 按全节核 |
| L86 F06-03 | G045 | L228交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:111-113`，L240同 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:127-131` | 按全节核 |
| L87 F06-04 | G046 | L254交 `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:117-121`，L268同 `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:77-81` | 按全节核 |
| L88 F06-05 | G047 | L282交 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionDisclosure.kt:438-442`，L296交 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:409-414` | 按全节核 |
| L89 F06-06 | G048 | L311交 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:463-467`，L325交 `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/modules/SkeletonPlaceholders.kt:39-44` | 按全节核 |
| L90 F06-07 | G049 | L340交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:247-251`，L354交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerToolboxDrawer.kt:71-74`，L367交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerPullRefresh.kt:32-34`，L379补 `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:1439-1441` | 按全节核 |

> 全部待授权开发环境执行。下列拟建测试须先按第 7 节落地，用原模块测试入口串行执行；真机使用同一提交的 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 产物和隔离样本。设备观察不以构建成功代替，不清应用数据、不访问私人记录。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V06-01 | L150 | 拟·放 49/L376 · 筛 拟077/类 · W077 | `./gradlew.bat :app:testDebugUnitTest --tests "*RecoveryResultProjectionTest" --tests "*CrashReportScreenTest" --no-daemon`，短窗和宽窗模拟查询变更、报告缺失、读取失败 | 旧表可辨且不误作当前结果，恢复后不显示旧库结果。崩溃页四态可分，失败可重试，忙时无双执行 |
| V06-02 | L151 | 拟·放 49/L377 · 筛 拟038/类 · W038 | `./gradlew.bat :app:testDebugUnitTest --tests "*ArchiveVaultPresentationTest" --tests "*ArchivePasswordVaultTest" --no-daemon`，假 owner 注入读写分别失败 | 单删只有一次原子写，写成功后读失败不宣称保留或回滚，取消不重提，敏感文本无外泄 |
| V06-03 | L152 | 拟·放 49/L378 · 筛 核/类/拟038 | `./gradlew.bat :app:testDebugUnitTest --tests "*HistoryConfirmationTest" --tests "*KiyoriDialogInteractionTest" --tests "*ArchiveVaultPresentationTest" --no-daemon`，合成记录逐层返回 | 解锁、选择、确认任一时刻只有一个可交互模态层，安全窗口持续，忙时锁定；三种历史确认取消零副作用，确认各一次 |
| V06-04 | L153 | 拟·机 49/L379 · 筛 核 | `./gradlew.bat :app:testDebugUnitTest --tests "*WidgetPickerPresentationTest" --no-daemon`，桌面进入配置，慢枚举、无项、失败、成功、取消各一次 | 慢枚举不误报空，失败有说明，不自动重存。仅成功回传原 ID 与 OK，取消不触发成功刷新 |
| V06-05 | L154 | 拟·机 49/L380 · 筛 核/类/类 | `./gradlew.bat :app:testDebugUnitTest --tests "*PermissionGroupPresentationTest" --tests "*KiyoriOnboardingPermissionsTest" --tests "*KiyoriOnboardingContractTest" --no-daemon`，API 32 / 33+ 首启、重看、权限设置，2.0× 字号与 TalkBack | 适用与展示分母清楚，首启每项一次，四筛选对应实际行数，未授权不称授权，重看不改首启标志 |
| V06-06 | L155 | 拟·机 49/L381 · 筛 核/核 | 依次 `./gradlew.bat :app:testDebugUnitTest --tests "*MusicDiscoveryLoadingTest" --no-daemon` 和 `./gradlew.bat :reader:testDebugUnitTest --tests "*ModuleSkeletonPolicyTest" --no-daemon`，离线夹具控制慢、空、失败、分页，系统动画关闭和正常各一次 | 骨架不抢焦点，加载说明仅一次，结束后不滞留；错误与空态互斥，已有内容分页不重置。阅读减弱时无循环 |
| V06-07 | L156 | 拟·机 49/L382 · 筛 核/类 | `./gradlew.bat :app:testDebugUnitTest --tests "*FileRefreshPresentationTest" --tests "*FileManagerChromeAndListRefactorTest" --no-daemon`，280 / 600 / 840dp、1.0× 与 2.0×，逐栏横滑、惯性、阈值上下松手、选择再取消 | 宽窄入口与文档一致，空闲时各栏达到 64dp 后松手仅刷新该栏一次，横滑与惯性零次。五格、选择条、滚动末项和取消热区互不遮挡，实测命中至少 48dp |

<a id="q07"></a>

#### 07 Design Token 收口、LiquidGlass 性能/一致性与对比度审计

[原篇](07_design_tokens_liquidglass_and_contrast.md) · 第 7 章 L129–134 · 第 8 章起于 L135 · 6 条发现 · 6 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L91 F07-01 | G050 | L152交 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:650-652`，L164交 `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:167-171` | 按全节核 |
| L92 F07-02 | G051 | L178同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:760-763`，L191同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:768-771`，L204交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1219-1222` | 按全节核 |
| L93 F07-03 | G052 | L217交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadRouteScreen.kt:347-350`，L230交 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppScaffold.kt:103-108` | 按全节核 |
| L94 F07-04 | G053 | L245交 `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaTokens.kt:69-74`，L260同 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriUiTokens.kt:62-65` | 按全节核 |
| L95 F07-05 | G054 | L273交 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:577-580`，L286同 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:584-585` | 按全节核 |
| L96 F07-06 | G055 | L297交 `apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayOverlay.kt:438-440`，L309交 `apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt:228-231` | 按全节核 |

> 以下均未执行。命令供后续开发机使用，拟新增类需先落地。设备采样仅限隔离夹具，记录系统、GPU、刷新率、字体、深浅和电源模式，不留真实聊天或用户图片。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V07-01 | L141 | 补·机 49/L394 · 筛 拟085 · W085 | `./gradlew.bat :app:testDebugUnitTest --tests "*ChatBubbleMaterialTest"`，API 32/33+ 双色壁纸，用户、AI、Cursor，减透明切换 | 有框且请求液态玻璃时减透明分支底色可见，继承墨色与填色配对。显式无框、图片、WaterGlass、仅省电各走原契约。 |
| V07-02 | L142 | 补·机 49/L395 · 筛 拟082/类 · W082 | `./gradlew.bat :app:testDebugUnitTest --tests "*QbContrastTest" --tests "*KiyoriDesignThemeTest"`，练习与题库索引、两种字号及强制深浅 | 八格普通文字均 ≥4.5，必要图形 ≥3。判题标记与可编辑语义仍可区分。 |
| V07-03 | L143 | 补·机·测 49/L396 · 筛 拟073/类 · W073 | `./gradlew.bat :reader:testDebugUnitTest --tests "*ReaderLayerPlanTest" --tests "*ReaderAppearanceAndLocaleSyncTest"`，阅读 RSS、朗读与普通列表交替 | 禁采正文及 Haze 无录制，无空内容源，正常页不丢背景。缺键与合法 0、60、61、70、越界 71 对照宿主，A 图修复后 61–70 不截断。 |
| V07-04 | L144 | 补·机 49/L397 · 筛 核 | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkbenchShapeContractTest"`，在 320/600dp 复核工坊首页、构建页及音乐歌单 | 等义卡、控件按角色对齐，歌单点击裁剪、封面顶角与边线重合，波形及导出壳无变化。 |
| V07-05 | L145 | 现·包·机 49/L398 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后用隔离设备，`adb exec-out screencap -p > frame.png`（支持二进制重定向的终端）。系统与应用深浅交叉，开关浮窗、底栏、顶栏、扩展 FAB。壁纸极亮、极暗与高频纹理，底色 0/42/70 | 依契约核对窗口极性。以相同帧无字背景与实际前景核验最差配对，避开抗锯齿边沿。普通文 ≥4.5、必要状态 ≥3。单次截屏不覆盖滚动与动态透镜。 |
| V07-06 | L146 | 场·机·测 49/L399 · W073/W076 | API 32、低配及常规 API 33+，`adb shell dumpsys power` 记录状态，`adb shell perfetto -o /data/misc/perfetto-traces/kiyori07.perfetto-trace -t 20s sched freq gfx view am wm`。同页滚动三轮，切省电、减少透明、启用与省电减效。记录主壳、阅读、工坊进程名与同一快照 | 检查生产及消费计数、监听注册与注销、GPU 帧时间分位和丢帧。无资格时实时采样及透镜均为零，省电减效关闭时不误停，离窗无残留，恢复无双挂。同设备同刷新率对比改前改后，若 P95 或丢帧持续恶化须定位后再合入。 |

<a id="q08"></a>

#### 08 Android 15/16 Edge-to-Edge、窗口 Insets 与废弃系统 API 清查

[原篇](08_edge_to_edge_insets_and_deprecated_apis.md) · 第 7 章 L157–163 · 第 8 章起于 L164 · 8 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L100 F08-01 | G056 | L183同 `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:109-114`，L198交 `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:412-417` | 按全节核 |
| L101 F08-02 | G057 | L213补 `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:427-432`，L228交 `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1109-1113` | 按全节核 |
| L102 F08-03 | G058 | L242同 `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt:232-237` | 按全节核 |
| L103 F08-04 | G059 | L257交 `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawer.kt:382-385`，L270交 `apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:309-312` | 按全节核 |
| L104 F08-05 | G060 | L283同 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1957-1960`，L296交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1985-1988` | 按全节核 |
| L105 F08-06 | G061 | L309交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:269-272` | 按全节核 |
| L106 F08-07 | G062 | L322交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt:117-122` | 按全节核 |
| L107 F08-08 | G063 | L337交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:37-39`，L349同 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:64-67` | 按全节核 |

> 以下均未执行。未来在获准开发环境、依赖与签名输入齐备后，自产品根串行验证。整包建议 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，核 `build/android/app/outputs/apk/debug/app-debug.apk` 后再用授权测试设备。设备基线取 API 35、36，各跑三键和手势，竖屏、横屏左孔与反向右孔，IME 关、开、收起动画与硬键盘。记录屏幕、窗口、可见系统栏、IME 和操作区同坐标像素、导航模式、输入法与主题；另用 29/30 验证兼容分界。只用合成数据，窗口诊断仅保留脱敏几何。新增测试须先实现，命令不代表目标已存在或通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V08-01 | L170 | 补·机 49/L413 · 筛 类 · W079 | `.\gradlew.bat :app:testDebugUnitTest --tests "*AiChatImePolicyTest"`；阅读回跳、工坊回跳，经典、Agent、配置页、内嵌终端来回切换 | 键盘关闭时发送键在安全区，开启时可见可点，模式恢复，草稿不变，终端不被外层再次压缩 |
| V08-02 | L171 | 补·机 49/L414 · 筛 拟079 · W079 | `.\gradlew.bat :app:testDebugUnitTest --tests "*ChatWindowInsetsContractTest"`；主聊天、题库 AI、悬浮对照，逐帧测键盘与投放框 | 第 7 节向量全通过。稳定态相对基线的额外位移符合差量，取整误差至多 1px，无残留导航高度空带 |
| V08-03 | L172 | 场·机 49/L415 · W079 | `adb shell dumpsys window displays`；合成脚本与网页源码，末行编辑、符号插入、查找、软硬键盘切换 | 最后一行与符号键可达，光标和补全锚点未越边；关闭后底栏完整且无双留白 |
| V08-04 | L173 | 补·机 49/L416 · 筛 类/类 · W079 | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriBottomBarLayoutTest" --tests "*KiyoriDraggableBottomDrawerPolicyTest"`；主导航、文件选择、抽屉嵌套、剪辑、文档、音乐、设置、引导 | 注入导航 0/24/48dp 与不对称挖孔，首尾动作及关闭键不被覆盖。反方向、分屏和 2 倍字号可滚达；背景铺满且已有消费不重复 |
| V08-05 | L174 | 补·机 49/L417 · 筛 类/核 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*AppScaffoldInsetsTest" --tests "*ReaderWindowPolicyTest"`；阅读翻页、菜单、视频、分屏与浅深主题 | 29 保留可用行为，30+ 每种状态只有一条显隐路径，退出后图标极性和可见性恢复，页面几何不抖动 |
| V08-06 | L175 | 补·机 49/L418 · 筛 核 | `.\gradlew.bat :app:testDebugUnitTest --tests "*OverlayGeometryTest"`；再单独 `.\gradlew.bat :app:lintDebug`，对照新报告与基线；测试自有空白界面在折叠、分屏与旋转下的坐标 | 高亮与目标边界误差至多 1px，拖动可达，显示 ID 与投影比例正确；核实剩余内部资源读点及抑制，旧快照无新增豁免 |
| V08-07 | L176 | 现·包·机 49/L419 | `.\gradlew.bat :webtoapp:assembleDebug` 和 `.\gradlew.bat :webtoapp:shell:assembleDebug` 分开执行，另验主包文档、相册、图片生成、网页预览和独立壳 | 核对各产物实际 target 与源码来源。切主题、沉浸、三键和 RESIZE/覆盖模式，图标可辨、无黑带和双重 IME，独立壳无宿主类 |
| V08-08 | L177 | 补·机 49/L420 · 筛 核 · W051 | `.\gradlew.bat :app:testDebugUnitTest --tests "*ScreenCaptureResultContractTest"`；API 34–36 自有测试页显式授权、取消、旋转重建、服务超时 | 每次意图最多一次授权呈现和一次结果消费；服务确认就绪才取投影，拒绝或超时无残留，旧回执不改新会话，无敏感值留存 |

<a id="q09"></a>

#### 09 预测性返回（Predictive Back）与全仓 Back 仲裁审计

[原篇](09_predictive_back_and_back_arbitration.md) · 第 7 章 L175–181 · 第 8 章起于 L182 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L109 F09-01 | G064 | L201交 `apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt:72-75`，L214交 `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:366-368` | 按全节核 |
| L110 F09-02 | G065 | L226交 `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:630-634`，L240交 `apps/android/src/main/java/com/kiyori/feature/help/screens/HelpScreen.kt:99-104` | 按全节核 |
| L111 F09-03 | G066 | L255交 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:517-522`，L270交 `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:1145-1150` | 按全节核 |
| L112 F09-04 | G067 | L285交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PageKeyEvents.kt:126-129`，L298交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivityInit.kt:235-238` | 按全节核 |
| L113 F09-05 | G068 | L311交 `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:521-525` | 按全节核 |
| L114 F09-06 | G069 | L325交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewNavigation.kt:19-23` | 按全节核 |
| L115 F09-07 | G070 | L339交 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/BottomWebViewDialog.kt:480-484`，L353交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/ScriptPopupHost.kt:67-70` | 按全节核 |

> 以下全部未执行。仅在具备受保护输入、已配置 Android 工具链与授权测试设备的开发环境串行开展。拟增测试在对应工单提交后运行。每次记录版本、进程、窗口和事件次序，不记录正文。涉及系统手势的条目须用设备实际边缘拖动、半途滑回、松手和紧接第二次操作，`adb shell input keyevent 4` 只校验离散提交。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V09-01 | L188 | 现 49/L432 | `./gradlew.bat :app:dependencyInsight --configuration debugCompileClasspath --dependency navigationevent`，再对 :app、:reader、:webtoapp 的 debugRuntimeClasspath 和 :webtoapp:shell 的 releaseRuntimeClasspath 分别运行 dependencyInsight，分别查 navigationevent 与 activity-compose。核实解析源码后执行 `./gradlew.bat :app:compileDebugKotlin` | 列明各变体选择版本、引入链、API 签名与 owner。新旧入口没有同时启用，主应用不借阅读内部类，独立壳未混入宿主。 |
| V09-02 | L189 | 现·包·限 49/L433 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后执行 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk`。独立执行 `./gradlew.bat :webtoapp:shell:assembleRelease :codex-runtime:assembleDebug :antigravity-runtime:assembleDebug`，分别对实际产物运行 apkanalyzer manifest print，复查生成源 | 60 个候选逐个对账，依赖新增或覆盖逐项列出原因。阅读 7 和工坊 15 + 5 例外未被全局切换，模板保持独立。生成后 nightmare 无双关层。 |
| V09-03 | L190 | 补·机 49/L434 · 筛 拟078 · W078 · 仪 类 | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriSheetBackOwnershipTest"`，再执行 `./gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.app.ai.shell.KiyoriBrowserBackOwnershipAndroidTest`，手动在搜索进书签详情的进入帧、稳定后与退出帧返回 | 现有 `apps/android/src/androidTest/java/com/kiyori/app/ai/shell/KiyoriBrowserBackOwnershipAndroidTest.kt:22`、48 行仅提供组合入口。另验详情只退一级，查询保留，回到 Browse 后才清查询。历史多选先退批量。忙碌、嵌套确认、IME 均不得连关两层。 |
| V09-04 | L191 | 补·机 49/L435 · 筛 类/类/类/拟078 · W078 | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriShellStateTest" --tests "*KiyoriSettingsRouterLifecycleTest" --tests "*RouteBackGuardRegistryTest" --tests "*RetainedRouteBackTest"`。用 `adb shell dumpsys activity activities` 确认前台窗口后手动切 Help、设置、Browser、文件管理、工具箱和 AI 抽屉 | 两种挂载顺序、换页当帧与恢复后旧网页历史及草稿不变。设置先逐级退再回真实来源，Browser 仅前台消费，AI 一级回 AI 首页后再回软件首页。 |
| V09-05 | L192 | 补·机 49/L436 · 筛 拟078 · W078 | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriShellBackInputTest"`，API 26/32、33、34、35/36 分别做离散返回及平台支持的手势，辅以 `adb shell input keyevent 4`。覆盖首启、旋转、后台重入、确认期间换路由、时钟改变 | 取消不执行退出或 pop，根首下仅一条确认，两秒窗内第二下依合同退出，离开根后旧确认失效。无进度提交也只执行一次，显式退出不被改写。 |
| V09-06 | L193 | 补·机 49/L437 · 筛 类/类/类/核 | `./gradlew.bat :reader:testDebugUnitTest --tests "*PlaybackPlayerAnchorsTest" --tests "*ModalOverlayBackInteractionTest" --tests "*MainBookPageOverlayBackTest" --tests "*BookshelfBackSettlementTest"`，对照真实阅读主入口、二维码和文件管理 | 取消时书架文件夹及焦点不变，提交后中断动画仍与已提交根态一致。浮层先收，视频冷启保留父页，目录退尽才退出。分别记录 dispatcher 注入与系统实际进度，关闭预览不视作失败。 |
| V09-07 | L194 | 补·机 49/L438 · 筛 核 · W028 | `./gradlew.bat :reader:testDebugUnitTest --tests "*BottomWebViewBackTest"`。在已批准的本地内容中打开阅读网页 Dialog、工坊脚本窗口和独立壳，比较实体键、`adb shell input keyevent 4`、系统手势、IME 和取消 | 阅读按全屏、历史、关窗逐层消费，脚本先询问内容，未消费才关，取消不隐藏，onDismiss 仅一次。不得为修复一个窗口给整个 Activity 重复注册。 |
| V09-08 | L195 | 补·放 49/L439 · 筛 拟028 · W028 | `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*WebBackOwnershipTest"`，随后 `./gradlew.bat :webtoapp:prepareWebToApp :webtoapp:shell:assembleRelease`。以本地夹具模拟同进程双窗口和跨进程对照，交错两个页面回执、超时、销毁、快速重按与新窗口首退 | 旧结果不改变新窗口，原先已阻止的动作不产生历史步进。各窗口独立计时，保留确认和立即退出两种配置。可用内核逐一验收，未包含的内核另记适用范围。 |

<a id="q10"></a>

#### 10 大屏/平板/折叠屏/横屏、280dp 窄屏、2.0× 大字号与 RTL 布局审计

[原篇](10_adaptive_layout_foldable_font_and_rtl.md) · 第 7 章 L135–140 · 第 8 章起于 L141 · 10 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L78 F10-01 | G071 | L162同 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:951-956` | V10-01 |
| L79 F10-02 | G072 | L177交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:80-85`，L192同 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:180-182` | V10-02 |
| L80 F10-03 | G073 | L204同 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:748-753` | V10-03 |
| L81 F10-04 | G074 | L219同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1083-1085` | V10-04 |
| L82 F10-05 | G075 | L231同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1270-1274` | V10-05 |
| L83 F10-06 | G076 | L245交 `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt:1095-1099` | V10-06 |
| L84 F10-07 | G077 | L259交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:479-481`，L271同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:1020-1024` | V10-07 |
| L85 F10-08 | G078 | L285同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:633-635` | V10-08 |
| L86 F10-09 | G079 | L297交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerFittedText.kt:20-25` | V10-09 |
| L87 F10-10 | G080 | L312交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:102-104`，L324同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:563-566` | V10-10 |

> 以下命令均供补齐合法构建输入且获得运行授权后使用，本轮未执行。J(n) 为在产品根运行 `.\gradlew.bat :app:testDebugUnitTest --tests "*Adaptive10A[n]Test" --console=plain`，替换 [n] 为工单数字，须先落地第 5 章测试类。D 为授权设备执行 `adb shell dumpsys window displays`、`adb shell settings get system font_scale`，配合系统设置或模拟器姿态控制、实机交互及脱敏测量记录，命令本身不验证 UI。需装包时另行串行运行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`。设备对比 API 33 与 34 及以上可用环境，按系统允许档位记录实际字号，2.0× 至少在支持设备验证。覆盖应用默认与最大字号、七语种、LTR/强制 RTL、280×480、横向 680×280、600/840/1200 宽及分屏，记录真实根视口、密度、IME 与应用版本对应 SHA。仅用合成内容，设备改动后还原。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V10-01 | L147 | 拟·机 49/L453 · W079 | F10-01，J(4) + D | Agent 处理中追加草稿或附件，对照 Classic，收放键盘。模型仍可辨识，停止与续发各触发原回调一次，草稿和焦点不丢。 |
| V10-02 | L148 | 拟·机 49/L454 · W080 | F10-02，J(6) + D | 两栏不同路径，切 RTL、横屏和切口，核左右语义、菜单来源、同步说明与模拟目标一致。交换前后状态跟随原内容，不执行真实传输。 |
| V10-03 | L149 | 拟·机 49/L455 · W081 | F10-03，J(1) + D | DOCX 编辑与只读，六个动作及行距均能定位，触区独立，末项只派发 IncrementIndent 的原命令，禁用态零调用。 |
| V10-04 | L150 | 拟·机 49/L456 · W082 | F10-04，J(2) + D | 错题、已藏、提交、测试保存与忙态，宽度过 296 前后无重叠、误移除或双提交，题面仍留可滚区域。 |
| V10-05 | L151 | 拟·机 49/L457 · W082 | F10-05，J(2) + D | 短高可编辑和不可编辑分别验证。四档、三延时、开关及允许时勘误均滚达，完成与 Back 保持原行为。 |
| V10-06 | L152 | 拟·机 49/L458 · W079 | F10-06，J(3) + D | 搜索面板下方仅 160dp、键盘开关和宽屏分屏。九项可辨认、末项滚达，选择只调用一次，关闭不丢草稿、不发起额外导航。 |
| V10-07 | L153 | 拟·机 49/L459 · W083 | F10-07，J(7) + D | 非居中播放头、双标记、多速片段。LTR/RTL 的绘制和命中差不超过约定取整误差，拖动方向一致，撤销一次恢复原项目。 |
| V10-08 | L154 | 拟·机 49/L460 · W083 | F10-08，J(7) + D | H=150/240、检查器开关、全屏往返及 680 边界两侧。工具和 V1 先后可完整操作，视口正高，原项目、选区与播放头不跳变。 |
| V10-09 | L155 | 拟·机 49/L461 | F10-09，J(8) + D | 两栏显示到秒、长容量、只读及 0.8/1/1.3 倍率，复核最终一行完整、末字可见、属性可达。真机人工确认可读，无法兼顾时不放行。 |
| V10-10 | L156 | 拟·机 49/L462 · W080 | F10-10，J(5)、J(6)、J(7) 串行 + D | 注入 840 宽、300–312 分离带及偏移父框，再测真实书本、桌面、展开、预分区。两栏等宽，轨道与关键命中区不跨遮挡，折返后状态不变，原抽屉两方向限宽仍成立。 |

<a id="q11"></a>

#### 11 无障碍（TalkBack / 语义树 / 48dp 触控热区）全仓审计

[原篇](11_accessibility_talkback_and_touch_targets.md) · 第 7 章 L137–143 · 第 8 章起于 L144 · 8 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L86 F11-01 | G081 | L163同 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:1378-1383` | V11-01、V11-08 |
| L87 F11-02 | G082 | L178同 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1803-1807` | V11-02 |
| L88 F11-03 | G083 | L192同 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/PlayerProgressSlider.kt:74-78` | V11-03 |
| L89 F11-04 | G084 | L206同 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1186-1187` | V11-04 |
| L90 F11-05 | G085 | L217交 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/MarkdownBlock.kt:640-645` | 按全节核 |
| L91 F11-06 | G086 | L232交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt:1157-1161` | V11-05 |
| L92 F11-07 | G087 | L246交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1333-1337` | V11-06 |
| L93 F11-08 | G088 | L260同 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:1782-1785` | 按全节核 |

> 以下全部未执行。拟新增文件及测试方法须先按工单落地，使用准备齐全的开发环境。阅读按 `libraries/reader/app/build.gradle.kts:146` 的显式过滤分支选测。每次核对实际执行数大于零和测试报告。设备步骤使用脱敏夹具，分别记录 TalkBack 逐项焦点与触屏结果。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V11-01 | L150 | 补·放 49/L476 · 筛 拟084 · W084 | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.project*"`，F11-01、08。目录存在或消失、有无打开回调、忙碌和项目展开 | 打开与复制名称和结果一致，移除只改选定草稿序号，当前与禁用可区分，置顶及展开随 owner 变化，新建与更多仍可单独调用 |
| V11-02 | L151 | 补·放 49/L477 · 筛 拟084 · W084 | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.diff*"`，F11-02。无变更及两段变更，字号上下界 | 加减、复位、前后跳转可区别，12sp 复位准确，禁用方向无变化，无锚点无跳转动作，重排不改滚动目标 |
| V11-03 | L152 | 补·放 49/L478 · 筛 拟074 · W074 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderInteractionAccessibilityTest*"`，F11-03、05。三种时长、零长度、取消、无效数和代码片段 | 音频与朗读提交各自整数单位，视频 0.25 只乘时长一次。禁用、无效、取消均零提交，状态回归外部值。复制按钮有名且只写一次，入口未能导航时单列阻塞 |
| V11-04 | L153 | 补·放 49/L479 · 筛 拟084 · W081/W084 | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.office*"`，F11-04、07、08。六色、四档、0.0040 和非预设细调，切换抽屉页 | 每色有独立名称，笔宽最多一个选中且不改真实值。仅当前可见分区贡献标题，开关一行一个可操作节点，批注命令未变 |
| V11-05 | L154 | 补·放 49/L480 · 筛 拟084/类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.hue*" --tests "*MusicThinSliderTest"`，F11-06。浅深并列、0/360、拖动中、非有限值 | 名称可区分、度数与画面相同，等价端点不重复提交，合法调节一次终态，工作室草稿不提前持久化，已有音乐用例保持通过 |
| V11-06 | L155 | 补·放 49/L481 · 筛 拟084/拟084/类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.switch*" --tests "*InteractionAccessibilityTest.group*" --tests "*KiyoriDshLayoutKitTest"`，F11-07、08。模拟主行、拇指位置与统计空组 | 一个 Switch 角色配一份状态，每次用户动作仅一个原回调，折叠状态可辨，空组禁用，清除与合并后没有重读、丢失次操作或背景穿透 |
| V11-07 | L156 | 拟·放 49/L482 · W084 | `.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_compose_accessibility.py`，再运行拟增 `.\.venv\Scripts\python.exe -B ci/script/check_compose_accessibility.py --base HEAD~1`，正式评审改用该分支基线 | 夹具命中负例、正例零误拦，别名与位置参数不漏，未解析调用单列，撤掉父标签后豁免自动失效；核对上游和生成来源未重复派单 |
| V11-08 | L157 | 现·包·机 49/L483 · W074/W081/W084 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，按标准安装流程部署测试机，`adb shell wm density` 读取密度。280/360/600dp、1×/2×、LTR/RTL，在 TalkBack 开启和关闭时分别走 F11-01–08 | 用标题导航、逐项滑动、双击、可调节动作和键盘确认名称状态及焦点。另对每目标从中心到四边及四角逐点触测，检查距中心 ±23dp 和邻项中线两侧，结合实际边界核验独占可达区域至少 48×48dp，零相邻误触。核对折叠后焦点归属、滚动取消与二次打开，未进入的分支保持待验 |

<a id="q12"></a>

#### 12 全应用空态、加载态、错误态、离线态与权限拒绝 UX 统一

[原篇](12_error_empty_loading_and_permission_ux.md) · 第 7 章 L154–160 · 第 8 章起于 L161 · 8 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L100 F12-01 | G089 | L182交 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:511-515`，L196同 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:594-598` | 按全节核 |
| L101 F12-02 | G090 | L210交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3170-3174`，L224交 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:455-459` | 按全节核 |
| L102 F12-03 | G091 | L238交 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1546-1549`，L251同 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1574-1576`，L263同 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1596-1600` | 按全节核 |
| L103 F12-04 | G092 | L277交 `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:134-136`，L289交 `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:405-407` | 按全节核 |
| L104 F12-05 | G093 | L301交 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:606-611` | 按全节核 |
| L105 F12-06 | G094 | L316交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:201-205` | 按全节核 |
| L106 F12-07 | G095 | L330同 `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:636-638`，L342交 `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:683-687` | 按全节核 |
| L107 F12-08 | G096 | L356补 `libraries/reader/app/src/main/java/io/legado/app/help/config/BubblePackageManager.kt:129-132`，L369交 `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigViewModel.kt:53-57`，L383交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BubbleStyleSheet.kt:70-74` | 按全节核 |

> 以下均未执行。建议在具备正式输入的环境按工单实现后串行运行，Windows 源码根执行。拟新增类须先随对应工单落地。涉及设备的操作仅在隔离测试账号、合成数据和可控服务中验证，Gradle 通过不代替现场。

> 对上述界面另用同一提交的测试构建（建议命令 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`）在窄屏、大字号、横竖切换和离开后返回复核。记录构建 SHA、系统版本、失败注入点、屏幕语义及脱敏调用计数，无证据继续保持待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V12-01 | L167 | 补·放·机 49/L497 · 筛 拟039 · W039 | C 导入 · `.\gradlew.bat :app:testDebugUnitTest --tests "*PackageImportFeedbackTest" --no-daemon` | 注入无流、元数据错误、发布后重读失败、提交未知、取消与连点。未启动写入为零次，已交接最多一次，点核对只重读。正文、复制无哨兵与堆栈。 |
| V12-02 | L168 | 补·放·机 49/L498 · 筛 类 · W039 | D 成员 · `.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationDetailsTest" --no-daemon` | 消息 DAO、hydrate、成员审计、全员审计分别抛错，可见对应错误。成功空才展示空，切成员后旧结果不回写，无发送、编辑或续跑。 |
| V12-03 | L169 | 补·放·机 49/L499 · 筛 拟039 · W039 | A 事件 · `.\gradlew.bat :app:testDebugUnitTest --tests "*SquadPayloadStateTest" --no-daemon` | 延迟、引用缺失、读取失败均不可复制正文，合法无附件明确摘要，成功后文本与标签对应。切事件不复用旧结果。 |
| V12-04 | L170 | 补·放·机 49/L500 · 筛 类/类/类 · W037 | E 天气 · `.\gradlew.bat :app:testDebugUnitTest --tests "*WeatherCityPolicyTest" --tests "*WeatherUiRobolectricTest" --tests "*WeatherToolRegressionTest" --no-daemon` | 假服务分别返回合法无结果、503、空体、坏 JSON、传输中断，各配本地有无候选。仅成功空提示无匹配，部分可用有标记，重试不换源、不额外提交，工具无伪成功。 |
| V12-05 | L171 | 补·放·机 49/L501 · 筛 拟039 · W039 | C 快照 · `.\gradlew.bat :app:testDebugUnitTest --tests "*PackageImportFeedbackTest" --no-daemon` | 独立测试首次失败、旧快照刷新失败、合法空、筛选空和单包解析失败。成功后消除旧错误，刷新不会触发导入，等待与空态互斥。 |
| V12-06 | L172 | 补·机 49/L502 · 筛 类 | F 录音 · `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechToTextViewModelTest" --no-daemon`，设备 `adb shell am start -a android.settings.APPLICATION_DETAILS_SETTINGS -d package:com.kiyori` | 分别实测 Android 12 与 13+ 拒绝、重复点按和手动管理返回。未额外请求通知、未自动录音、旧 profile 不启动，文件模式仍可选。另从应用内点管理入口验证跳转。 |
| V12-07 | L173 | 补·放·机 49/L503 · 筛 类 | B 目录 · `.\gradlew.bat :app:testDebugUnitTest --tests "*FileManagerCategoryActionsTest" --no-daemon` | 注入根目录、子目录不可读和恢复。失败无虚假数量，不可确认。同路径重读不调用复制或移动，越界目录始终拒绝。 |
| V12-08 | L174 | 补·放·机 49/L504 · 筛 核 | G 气泡 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*BubbleReadStateTest" --no-daemon` | 首读异常、已有样式刷新失败、取消后重进均不报无样式，两个入口能重读。成功至少有内置项，操作次数中应用、删除和导入均为零。 |

<a id="q13"></a>

#### 13 音频焦点、MediaSession、触感反馈与减弱动效体系审计

[原篇](13_audio_focus_mediasession_haptics_and_motion.md) · 第 7 章 L151–164 · 第 8 章起于 L165 · 8 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L105 F13-01 | G097 | L185交 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:2566-2571`，L200同 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1582-1585`，L213交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:174-179` | 按全节核 |
| L106 F13-02 | G098 | L228交 `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:247-254`，L245同 `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:623-628`，L260同 `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:609-612` | 按全节核 |
| L107 F13-03 | G099 | L273交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:317-320`，L286交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:342-345` | 按全节核 |
| L108 F13-04 | G100 | L299交 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:941-946`，L314同 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:2484-2486`，L326交 `apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt:154-157` | 按全节核 |
| L109 F13-05 | G101 | L339补 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:283-284`，L350交 `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:39-43`，L364交 `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:902-906` | 按全节核 |
| L110 F13-06 | G102 | L378交 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriMotion.kt:190-193`，L391补 `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:205-207`，L403交 `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:180-183` | 按全节核 |
| L111 F13-07 | G103 | L416交 `apps/android/src/main/java/com/kiyori/ui/common/WaveVisualizer.kt:73-78`，L431交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/components/ChatIndicators.kt:15-17` | 按全节核 |
| L112 F13-08 | G104 | L443交 `apps/android/src/main/java/com/kiyori/ui/speech/TtsAudioPreview.kt:32-35`，L456交 `apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:154-158`，L470同 `apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:184-188` | 按全节核 |

> 以下均未执行，测试类包含第 7 节拟新增项，须先落地再按项目现行过滤配置跑。设备检查限开发环境已授权样机，用无个人信息的本地音源和测试页面，只记录代际、事件类型、计数与顺序。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V13-01 | L171 | 补·放 49/L516 · 筛 拟042/类/类 · W042 | `./gradlew.bat :app:testDebugUnitTest --tests "*VideoAudioFocusPolicyTest" --tests "*MusicSystemProjectionTest" --tests "*MusicPlaybackPolicyTest" --no-daemon` | 初播、切歌、返回视频均先获准后解除暂停；旧请求、撤销后的 EOF 和快照不重启播放 |
| V13-02 | L172 | 场·机 49/L517 · W042 | `adb shell dumpsys audio`、`adb shell dumpsys media_session`、`adb shell dumpsys activity services com.kiyori`，在 Android 15+ 和较低支持版本测音乐→全屏→小窗→听视频→返回，含锁屏、系统媒体键、来电、短提示、有线和蓝牙断开 | 同一原生会话无重叠发声，音乐 Session 仅在对应模式活动，位置、动作与实际暂停一致。拒焦、LOSS、TRANSIENT、DUCK、noisy 后无越权续播，结束无残留焦点 |
| V13-03 | L173 | 补·机 49/L518 · 筛 拟049 · W049 | `./gradlew.bat :reader:testDebugUnitTest --tests "*AudioPlayFocusPolicyTest" --no-daemon`，配合 `adb shell dumpsys power` 与 `adb shell dumpsys audio` 检查有声书拒焦、临时失焦后手停或拔线、缓冲中暂停 | 锁和焦点回到操作前基线，人工中断后 GAIN 不恢复，临时恢复仅一次，保留忽略设置 |
| V13-04 | L174 | 补·机 49/L519 · 筛 类/核/核 · W050 | `./gradlew.bat :app:testDebugUnitTest --tests "*QueuedTtsPlaybackTest" --tests "*TtsInterruptionPolicyTest" --tests "*TtsPreviewRouteTest" --no-daemon`，再用 `adb shell dumpsys audio` 测两种 usage、两种试听、插拔与通话切换 | 通信配置可用或明确报错；被系统终止的请求结算一次，后续显式播放可用，无断线外放、重复合成或跨代误停 |
| V13-05 | L175 | 补·机 49/L520 · 筛 类 | `./gradlew.bat :app:testDebugUnitTest --tests "*SpeechInteractionManagerTest" --no-daemon`，配合 `adb shell dumpsys audio` 交叉跑网页手势播放、网页阅读、主动录音、半双工播报、被动唤醒、附件与静音背景 | 分别记录 WebView 和系统语音服务是否申请焦点，采集退出恢复原路由，失效识别帧不提交，静音背景不抢占，未将网页自动暂停当作通过前提 |
| V13-06 | L176 | 补·机 49/L521 · 筛 拟072/拟072/类 · W072 | `./gradlew.bat :app:testDebugUnitTest --tests "*BrowserHapticPolicyTest" --tests "*ReaderFeedbackPolicyTest" --tests "*KiyoriReaderChromeTest" --no-daemon`，在已同步配置下选文、长按两浮标、切书与返回 | 主应用和阅读禁用均零调用，局部关闭优先，主动开启仅一次，操作和选择语义保持 |
| V13-07 | L177 | 补·放 49/L522 · 筛 类/核/核 | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriMotionTest" --tests "*WaveMotionPolicyTest" --tests "*SystemMotionPolicyTest" --no-daemon` | 四组配置满足逻辑或，重订阅不累积，不能把真实音量或播放时钟当成装饰循环关闭 |
| V13-08 | L178 | 场·机·测 49/L523 · W072 | `adb shell settings get global animator_duration_scale`，经设置界面在当前窗口切换并恢复原值，配合 `adb shell dumpsys gfxinfo com.kiyori framestats` 在 60/120 Hz 观察主应用、阅读、生成和工坊 | 无需重建即切换；禁用时波形装饰、导航位移与加载点循环消失，恢复无双重循环。按进程分取跟踪，帧统计单独不能证明偏好生效 |
| V13-09 | L179 | 现·包·机 49/L524 | 输入齐备后 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，配合 `adb shell dumpsys package com.kiyori` 对照现有验证设备、生成适配来源与组件 | 构建与实包组件、版本、进程和非导出边界独立核对，阅读无反向依赖，独立壳无宿主混入。不能代替 V13-02 至 V13-08 的现场证据 |

<a id="q14"></a>

#### 14 Compose 重组热点、状态稳定性与列表虚拟化深度审计（增量深挖）

[原篇](14_compose_recomposition_and_stability.md) · 第 7 章 L628–636 · 第 8 章起于 L637 · 8 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L571 F14-01 | G105 | L657交 `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:449-452`，L670同 `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:548-552` | 按全节核 |
| L572 F14-02 | G106 | L684交 `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:825-830`，L699同 `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:840-845` | 按全节核 |
| L573 F14-03 | G107 | L714交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:187-191`，L728同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:194-197` | 按全节核 |
| L574 F14-04 | G108 | L741同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:1684-1687` | 按全节核 |
| L575 F14-05 | G109 | L754同 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt:139-142`，L767交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:968-971` | 按全节核 |
| L576 F14-06 | G110 | L780交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt:264-266`，L792同 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt:258-261` | 按全节核 |
| L577 F14-07 | G111 | L805交 `apps/android/src/main/java/com/kiyori/feature/settings/components/UpstreamModelPickerSheet.kt:83-86` | 按全节核 |
| L578 F14-08 | G112 | L818交 `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:1261-1264`，L831同 `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:1350-1352` | 按全节核 |

> 以下均为未来开发环境建议，未执行。A–H 对应的拟新增测试需先落地。命令从产品仓库根执行。阅读任务接线见 `libraries/reader/app/build.gradle.kts:145`。先在相同提交、设备、字体、页面数据和热状态留基线。真机采集使用脱敏夹具，不记录正文、凭据或路径。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V14-01 | L643 | 拟·测 49/L536 | 在临时验证分支按模块配置 Compose Compiler 的 reportsDestination 与 metricsDestination，再运行 `.\gradlew.bat :app:compileDebugKotlin :reader:compileDebugKotlin --rerun-tasks` | 归档 ChatArea、UnifiedMarkdownCanvas、BookshelfScreen、StudioTimelineView 的参数与跳过报告。核实 Strong Skipping、Lambda 缓存和豁免，不能用静态计数替代。 |
| V14-02 | L644 | 补·放 49/L537 · 筛 拟074 · W074 | `.\gradlew.bat :reader:testDebugUnitTest --tests "io.legado.app.ui.main.bookshelf.ShelfProjectionTest"`，同一组合中空组到加载、等数换序、搜索切换、编辑勾选 | 当前组、菜单、计数、独立网格回顶与 owner 同步。私密组、拖动和退出不回退。 |
| V14-03 | L645 | 补·放·测 49/L538 · 筛 拟085 · W085 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.ui.common.markdown.MarkdownLayoutInputTest"`，1/100/1000 个列表节点，固定正则与逐次构造对照 | 有序及无序前缀、空白和非匹配输出完全相同。同 stableId、等长替换、同宽字体缩放或主题变更时实际布局和语义同步。 |
| V14-04 | L646 | 补·放·测 49/L539 · 筛 拟083 · W083 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.toolbox.screens.ffmpegtoolbox.studio.ui.TimelineSnapProjectionTest"`，10/1000/10000 边，连续 600 个播放头位置 | 线性参考与新搜索逐点相等，覆盖平距、4/5 ms 排除边界、关闭、变速、总长、fps。预热建表后仅移动播放头新增静态排序 0 次。 |
| V14-05 | L647 | 补·放·机 49/L540 · 筛 拟082 · W082 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.toolbox.screens.questionbank.ui.OutlineProjectionTest"`，0/1/6/7/6000 题，混合题型 | 展平后顺序与 occurrenceId 一致，无丢题重题。设备首屏仅挂载视口和预取所需行，错题删除与跳题正确。 |
| V14-06 | L648 | 补·放 49/L541 · 筛 核/核 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.floating.ui.fullscreen.components.FloatingMessageKeyTest" --tests "com.kiyori.feature.chat.components.LocatorEntryProjectionTest"`，100/10000 消息 | 同戳、隐藏、倒序头插、收藏切换、搜索结果换代和补页时唯一且可保存。无法保证来源身份的集合保持待审。 |
| V14-07 | L649 | 补·放 49/L542 · 筛 核/核 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.files.components.TransferProjectionTest" --tests "com.kiyori.feature.settings.components.ModelPickerProjectionTest"`，100/10000 传输项和模型 | 结束统计、暂存残留、UNKNOWN、停止提示一致，索引列表分配为 0。未开启仅选中时单次勾选不应重筛全部模型。 |
| V14-08 | L650 | 拟·放 49/L543 | H 完成后 `.venv\Scripts\python.exe -B ci/script/test_compose_render_contracts.py` | 对动态序号、静态槽、位置键、网格 span、同名函数、包装、含注释的多行调用与空键捕获逐例比较预期，复核误报再接 CI。 |
| V14-09 | L651 | 场·机·测 49/L544 · W074/W082/W083/W085 | 真机每组动作建议 10 次。主进程 `adb shell dumpsys gfxinfo com.kiyori reset`，回放后 `adb shell dumpsys gfxinfo com.kiyori framestats`。另用 `adb shell perfetto -o /data/misc/perfetto-traces/compose14.pftrace -t 20s sched freq gfx view wm am` 分进程对照，配合 Layout Inspector 和分配采样 | 分开记录主进程、:reader。复测流式 Markdown、悬浮消息、文件、页签隐私切换、书架、翻页、时间轴、题号和设置。对照 P50/P95 帧时、慢帧、重组/跳过与分配。无旧内容、无重复键、无误触、无额外提交，关键路径无可重复退化，收益超出同版噪声后才报告。 |

<a id="q15"></a>

#### 15 Compose 后台 Flow 采集泄漏（collectAsState → collectAsStateWithLifecycle）审计

[原篇](15_compose_lifecycle_flow_collection.md) · 第 7 章 L149–154 · 第 8 章起于 L155 · 6 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L86 F15-01 | G113 | L174交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatToastHost.kt:56-60` | V15-02 |
| L87 F15-02 | G114 | L188交 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:532-536`，L202同 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:3688-3691` | 按全节核 |
| L88 F15-03 | G115 | L215同 `apps/android/src/main/java/com/kiyori/feature/settings/viewmodels/CustomEmojiViewModel.kt:115-120` | V15-03 |
| L89 F15-04 | G116 | L230交 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:281-285`，L244同 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketScreen.kt:415-417` | V15-05 |
| L90 F15-05 | G117 | L256交 `libraries/webtoapp/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt:363-365` | V15-07 |
| L91 F15-06 | G118 | L268交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderAudioDownloadSheet.kt:89-94` | V15-07 |

> 以下命令均未执行。使用具备既有本地输入的开发机，新增测试按 15F 落地后运行。设备只用隔离测试数据，串行采集同一版本、同一场景的前后数据。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V15-01 | L161 | 拟·放 49/L556 · W052 | `.venv/Scripts/python.exe -B -m unittest ci.test.test_compose_flow_lifecycle`，回放静态规则夹具 | 泛型和增量命中正确，字符串、生成重复输入不报警，窗口无释放证据须复核 |
| V15-02 | L162 | 拟·放 49/L557 · 筛 拟052/类/类 · W052 | `./gradlew.bat :app:testDebugUnitTest --tests "*AuditPresentationLeaseTest" --tests "*ChatServiceErrorProjectionTest" --tests "*ConversationAuditRepositorySearchTest"` | F15-01、02 双宿主租约和队列时序通过，错误可见，停订后恢复无漏页、重复页和旧会话告警 |
| V15-03 | L163 | 补·放 49/L558 · 筛 核 | `./gradlew.bat :app:testDebugUnitTest --tests "*EmojiPresentationTest"`，切换角色、关闭设置、返回选择器 | F15-03 不向旧目标写入，隐藏后纯展示订阅最终归零，失败显式呈现 |
| V15-04 | L164 | 现·包 49/L559 | `./gradlew.bat :app:dependencyInsight --configuration debugCompileClasspath --dependency lifecycle-runtime-compose`，再串行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 核实解析版本、各宿主编译及 Debug 产物。`apps/android/build.gradle.kts:1589` 仅直接说明 runtime-ktx，不臆测完整依赖图 |
| V15-05 | L165 | 场·机 49/L560 · W052 | `adb shell input keyevent KEYCODE_HOME` 与 `adb shell dumpsys activity activities`，分别测试主聊天提示中途切根页、详情后台新增记录、市场相邻页及分屏 | 区分同 STARTED、低于 STARTED 和返回。隐藏不确认提示，重新可见仅推进一次。停止后详情不重查，恢复补齐。F15-04 完全离屏收集退出，安装继续且切回不重复加载 |
| V15-06 | L166 | 场·机 49/L561 · W052 | `adb shell dumpsys activity services com.kiyori`，测试悬浮聊天 GONE、显示、销毁，播放小窗、监控记录与设备授权等待 | 活动窗口独立运行，销毁后其组合与订阅释放，录制和授权按各自租约结束，MAIN 与 FLOATING 互不确认 |
| V15-07 | L167 | 场·机 49/L562 | `adb shell input keyevent KEYCODE_HOME`，工坊 STATS、阅读音频下载面板分别保留后退出前台，再从最近任务恢复 | F15-05 两条统计观察停止，恢复为最新值且不新增健康请求。F15-06 下载继续，停止期不因完成章重查展示列表，恢复一次对齐，书架首帧排序不跳 |
| V15-08 | L168 | 场·机·测 49/L563 · W052 | `adb shell perfetto -o /data/misc/perfetto-traces/kiyori15.pftrace -t 30s sched freq idle am wm gfx view`，搭配测试版匿名订阅与 DAO 计数，对照同输入前台、隐藏、恢复各至少三轮 | 分别报告订阅峰值、末退出时刻、查询次数、CPU 调度与恢复首帧。仅调度轨迹不能推出耗电量，节电结论需相同设备和亮度下独立功耗采样 |

<a id="q16"></a>

#### 16 结构化并发、CancellationException 吞噬与裸 Scope 清债

[原篇](16_structured_concurrency_and_cancellation.md) · 第 7 章 L156–162 · 第 8 章起于 L163 · 6 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L90 F16-01 | G119 | L181交 `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:457-461`，L195交 `apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:441-445` | V16-01、V16-06 |
| L91 F16-02 | G120 | L209交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:148-151`，L222交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:177-181` | V16-04、V16-07 |
| L92 F16-03 | G121 | L236交 `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:459-462`，L249交 `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt:142-147` | V16-02 |
| L93 F16-04 | G122 | L264交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchViewModel.kt:106-108`，L276同 `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchViewModel.kt:957-962` | V16-03 |
| L94 F16-05 | G123 | L291交 `libraries/reader/app/src/main/java/io/legado/app/help/DispatchersMonitor.kt:34-37`，L304交 `libraries/reader/app/src/main/java/io/legado/app/help/DispatchersMonitor.kt:50-55` | V16-03 |
| L95 F16-06 | G124 | L319交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:2154-2157`，L332同 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:4115-4120` | 按全节核 |

> 下列命令供具备工具链、依赖及必要设备的后续开发环境串行使用。新增类和规则须先实施，再核对过滤器确有测试执行。静态完成不代表运行验收。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V16-01 | L169 | 拟·放 49/L575 · 筛 拟051/类 · W051 | `./gradlew.bat :app:testDebugUnitTest --tests "*RecordingShutdownTest" --tests "*SpeechInteractionManagerTest"`，阻塞读、VAD、手动停止、取消上传交错 | F16-01 每代只关闭一次，写端退出前不关闭流，取消不置 ERROR、不发新音频，超时仍有清理者。 |
| V16-02 | L170 | 补·放 49/L576 · 筛 拟048/类 · W048 | `./gradlew.bat :app:testDebugUnitTest --tests "*AntigravityChannelHandoffTest" --tests "*AntigravityBindingTest"`，同调度器及跨调度器分别取消 | F16-03 本地超时与父取消分开，获准后未交接的通道、描述符、绑定和 relay 均有一次清理，已移交或新代连接不被误关。 |
| V16-03 | L171 | 拟·放 49/L577 · 筛 核/核 | `./gradlew.bat :reader:testDebugUnitTest --tests "*SearchScopeOrderTest" --tests "*DispatchersMonitorTest"`，按 `libraries/reader/app/build.gradle.kts:145–147` 的显式过滤路径核对两类均被选中 | F16-04 快速 A→B、退出再建后最终 B，临时范围不落盘。F16-05 单探针失败其他两路继续，父取消全部退出，连续超时每路至多一个在途。 |
| V16-04 | L172 | 补·放 49/L578 · 筛 拟028 · W028 | `.venv/Scripts/python.exe -B -m unittest tools.webtoapp.test_integration`，随后 `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*PreviewCancellationTest"` | F16-02/06 来源和替换次数正确。取消、无回包、旧停止晚于新启动均不残留 pending，不误停新代。窗口退出后无迟到清标志或旧表面投递。 |
| V16-05 | L173 | 拟·放 49/L579 | `.venv/Scripts/python.exe -B -m unittest ci.test.test_coroutine_ownership`，加入同步解析、同变量重抛、嵌套超时、已提交收尾和变量 Job 夹具 | 16-F 能区分确定违规、需复核及受保护路径。被取消的普通返回、缺失清理及 GlobalScope 样例被定位，兼容层不被改写。 |
| V16-06 | L174 | 现·包·机·限 49/L580 · W048/W051 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后在授权设备使用受控录音和同签名配套服务，`adb shell dumpsys audio`、`adb shell dumpsys activity services com.kiyori` | F16-01/03 在读阻塞、转写中断和冷启动取消下，录音资源最终释放，无残留租约，新轮可独立工作。结合测试版脱敏计数核验，单看 dumpsys 不判通过。 |
| V16-07 | L175 | 场·机 49/L581 · W028 | 设备交错打开两个受控工坊预览、重复 Back 与配置重建，执行 `adb shell input keyevent KEYCODE_BACK`、`adb shell dumpsys activity activities` | F16-02/06 旧代延时、迟到回包、无端口关闭不影响当前预览，窗口释放后关联任务归零。单独验证原壳模板不依赖宿主。 |

<a id="q17"></a>

#### 17 主线程 I/O、runBlocking、锁竞争与 ANR 风险全仓审计（增量深挖）

[原篇](17_main_thread_io_runblocking_and_anr.md) · 第 7 章 L269–275 · 第 8 章起于 L276 · 10 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L196 F17-01 | G125 | L297交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:190-193`，L310交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:213-216` | 按全节核 |
| L197 F17-02 | G126 | L323交 `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:1696-1701`，L338交 `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:151-152`，L349交 `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:690-693` | 按全节核 |
| L198 F17-03 | G127 | L362交 `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:89-92`，L375交 `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:140-145` | 按全节核 |
| L199 F17-04 | G128 | L390交 `libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleScreen.kt:152-156` | 按全节核 |
| L200 F17-05 | G129 | L404交 `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt:105-110`，L419交 `apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:465-470`，L434交 `apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:487-489` | 按全节核 |
| L201 F17-06 | G130 | L446交 `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:262-265`，L459补 `libraries/reader/app/src/main/java/io/legado/app/help/config/SettingsWriter.kt:57-62` | 按全节核 |
| L202 F17-07 | G131 | L474交 `apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:77-80`，L487交 `apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:119-122` | 按全节核 |
| L203 F17-08 | G132 | L500交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:121-126` | 按全节核 |
| L204 F17-09 | G133 | L515交 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:1739-1742` | 按全节核 |
| L205 F17-10 | G134 | L528交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateHtmlAppScreen.kt:721-725`，L542交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateHtmlAppScreen.kt:1540-1544` | 按全节核 |

> 以下均未执行。建议在输入齐备、获准的开发机和隔离设备上串行进行。设备项用相同系统、编译状态、温度和脱敏夹具，基线与候选冷、热分组交替各至少 20 次，报中位、p95、最大值、超时及失败数。策略采集与 Perfetto 分轮，不能将预算数字当成现场 ANR 阈值。Perfetto 在另一个终端触发对应操作，迹线仅留授权目录。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V17-01 | L282 | 现·包·机·测 49/L595 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，随后 `adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori`，分别拉起目标进程 | APK 身份正确，各目标进程测试夹具能捕获已知主线程读写，后台对照无错报，受保护入口不变 |
| V17-02 | L283 | 补·机·测 49/L596 · 筛 类 · W053 | `./gradlew.bat :app:testDebugUnitTest --tests "*DocumentOfficeEngineTest"`，再用 `adb shell perfetto -o /data/misc/perfetto-traces/print17 -t 30s sched gfx view binder_driver` 覆盖长文本、大 PDF、Office、慢目的端和中途切文档 | 主线程无同步渲染或复制，修订变化失败可见，每轮回调一次，FD 释放且 JNI 结束后才关闭引擎 |
| V17-03 | L284 | 场·机·测 49/L597 · W054 | `adb shell perfetto -o /data/misc/perfetto-traces/nav17 -t 30s sched view binder_driver`，本地插件夹具覆盖队列积压、反向控制、四种决策和销毁 | 导航无同步等队列，合同结果一致，过期回调零发布、零重复导航，未迁移插件单列阻断 |
| V17-04 | L285 | 场·机·测 49/L598 · W049 | `adb shell perfetto -o /data/misc/perfetto-traces/voice17 -t 30s sched am binder_driver`，切换多角色、无书媒体键、慢 DAO、服务未 Idle | 主线程无同步 DAO、Binder 配置等待；书与角色代际正确，位置、暂停、广播完成和单路播放保持 |
| V17-05 | L286 | 场·机·测 49/L599 · W055 | `adb shell perfetto -o /data/misc/perfetto-traces/import17 -t 30s sched view binder_driver`，七页各测短读、未知长度、空流、慢流、取消、连续选择 | 全读不在主线程，部分输入不提交，失败可见，旧选择零覆盖，正常格式逐项一致 |
| V17-06 | L287 | 拟·机·测 49/L600 · 筛 拟056 · W056 | G 落地后 `./gradlew.bat :app:testDebugUnitTest --tests "*AttachmentPreviewDispatchTest"`，`adb shell perfetto -o /data/misc/perfetto-traces/pool17 -t 30s sched gfx view dalvik`。分别打开音视频附件，覆盖热命中、移除内存保留磁盘、慢盘、超预算和快速切换 | 主线程不等池锁、不读 .b64、不更新时间戳或执行 Base64 解码，预算与错误语义保留，旧请求不覆盖下一附件 |
| V17-07 | L288 | 补·机·测 49/L601 · W055 | `./gradlew.bat :reader:testDebugUnitTest`，另用 `adb shell perfetto -o /data/misc/perfetto-traces/restart17 -t 20s sched am view`，隔离夹具模拟排队、写失败、超时和看门狗 | 主线程不轮询，常规重启仅确认后一次，失败可重试且不误报，原异常处置守卫仍有效 |
| V17-08 | L289 | 场·机·测 49/L602 | `adb shell perfetto -o /data/misc/perfetto-traces/widget17 -t 20s sched am binder_driver`，配置双击、提交失败、快速销毁与删除 | 成功确认只在 commit 后，失效 ID 不复活，主线程无同步提交或 updateAll 等待 |
| V17-09 | L290 | 场·机·测 49/L603 | `adb shell perfetto -o /data/misc/perfetto-traces/ui17 -t 30s sched gfx view dalvik binder_driver`，分轮测代理预热竞争与审计列表展开 | 无主线程等构造锁或解密，代理事实一致。单独报告行投影 p95，若无实际收益保留原实现，搜索与展开结果一致 |
| V17-10 | L291 | 补·机·测·限 49/L604 · 筛 核 | K 接线后 `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*StudioEditorInputTest"`，再 `./gradlew.bat :app:assembleRelease --no-daemon`。检查生成 CreateHtmlAppScreen 的四个编辑分支，测试慢读、二进制样本、超限、文件消失及连续点击 | 元数据、采样与正文读取不在主线程，读取失败不打开可覆盖原文的空编辑器，旧选择不覆盖新输入。独立壳无 helper 依赖，Release 无采样行为。缺签名或固定输入保持待验 |

<a id="q18"></a>

#### 18 内存泄漏、BitmapFactory 无界解码与 onTrimMemory 治理

[原篇](18_memory_leaks_bitmaps_and_trim_memory.md) · 第 7 章 L257–263 · 第 8 章起于 L264 · 8 条发现 · 6 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L209 F18-01 | G135 | L281交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:330-331`，L292交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:425-428`，L305交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:447-452`，L320交 `apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt:515-518` | 按全节核 |
| L210 F18-02 | G136 | L333交 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAvatarCache.kt:29-32`，L346交 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt:127-129`，L358交 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt:146-148` | 按全节核 |
| L211 F18-03 | G137 | L370交 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1139-1144`，L385交 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1157-1159`，L397交 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1214-1217` | 按全节核 |
| L212 F18-04 | G138 | L410交 `libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt:146-148`，L422交 `libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt:152-156` | 按全节核 |
| L213 F18-05 | G139 | L436交 `apps/android/src/main/java/com/kiyori/runtime/tools/system/ShizukuAuthorizer.kt:416-419`，L449交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorScreen.kt:757-762` | 按全节核 |
| L214 F18-06 | G140 | L464交 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:903-908`，L479交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:590-594` | 按全节核 |
| L215 F18-07 | G141 | L493交 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:24-26`，L505交 `tools/webtoapp/integration.py:153-157` | 按全节核 |
| L216 F18-08 | G142 | L519交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:524-528`，L533交 `apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt:201-205`，L547交 `libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt:22-25` | 按全节核 |

> 仅供具备已有依赖和本地构建输入的主开发机。拟建测试类名用于后续定向执行，当前未创建或运行。命令在源码根串行执行，设备使用隔离测试资料。合入前再执行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，核对实际产物与设备验收分开记录。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V18-01 | L270 | 拟·机·测 49/L616 · 筛 拟058 · W058 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderBitmapOwnershipTest"`，`adb shell dumpsys meminfo com.kiyori:reader`。测试二次开流、解码抛错、64 个头像、跨书切换及原始 .9 图 | 每个成功打开的流关闭一次。真实缓存总量按实际分配核算且不越预算，重复切书不累积旧书头像，当前页无持续缺图、控制边丢失或回收后绘制 |
| V18-02 | L271 | 拟·机·测 49/L617 · 筛 核 | `.\gradlew.bat :app:testDebugUnitTest --tests "*PermissionObserverLifetimeTest"`，`.\gradlew.bat :app:lintDebug`。两个等待者、离场、旋转、Binder 断开、迟到回调，另用设备内存分析器查旧窗引用 | 退订者不再更新 UI 或配置，存活者只收一次，注册失败和销毁后无旧令牌。反复 20 次后无新增旧 Activity 强持有链，基线无新增同类项 |
| V18-03 | L272 | 拟·机·测 49/L618 · 筛 拟057 · W057 | `.\gradlew.bat :app:testDebugUnitTest --tests "*ImageDecodeBudgetTest"`，`adb shell dumpsys meminfo com.kiyori`。设备覆盖八类 EXIF、12MP 九头像、8192 方图、彩码、OCR、阅读扫码和不可重开 URI | 独占头像源同时至多一张，图库解码按容器且另存原件一致。坏图或超额在分配前明示，方向正确，固定识别样本结果无退化，记录原生及托管堆分配峰值 |
| V18-04 | L273 | 拟·机 49/L619 · 筛 拟059 · W059 | `.\gradlew.bat :app:testDebugUnitTest --tests "*JsBitmapLeaseTest"`。设备补测只读位图全幅 crop，交换释放顺序，编码中取消、重置并销毁 | 同实例两 ID 任一先释放不损坏另一消费者。最后借用结束后只释放一次，计数归零，旧代不可写回，越界及超额不改已有坐标与句柄 |
| V18-05 | L274 | 拟·机·测 49/L620 · 筛 核 · W056 | `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryPressurePolicyTest"`。设备按实际前后台执行 `adb shell am send-trim-memory com.kiyori RUNNING_LOW`、`adb shell am send-trim-memory com.kiyori UI_HIDDEN`、`adb shell am send-trim-memory com.kiyori BACKGROUND` 并比较 `adb shell dumpsys meminfo com.kiyori` | 单测覆盖 5、10、15、20、40、60、80、未知值和低内存事件。设备核对已送达等级，前台业务不断，后台可重建项下降，无重复派发、冷启动新池或磁盘删除。平台拒发时保持待验 |
| V18-06 | L275 | 拟·机·测 49/L621 · 筛 核 | `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*EmbeddedTrimDispatchTest"`，`adb shell am send-trim-memory com.kiyori:webtoapp BACKGROUND`。比较编辑页、WebView、选择器、独立壳，另以 `adb shell dumpsys meminfo com.kiyori:nightmare` 对照旋转与短暂离场 | 在已初始化进程记录实际委托触发次数，应用级每事件一次，未初始化时零次。选择器、活跃 WebView 和后台生成任务保持原约束，独立壳无宿主依赖，未观察到回调时不可写通过 |

<a id="q19"></a>

#### 19 配置变更、深浅色切换与后台杀进程状态恢复审计

[原篇](19_process_death_and_state_restoration.md) · 第 7 章 L173–179 · 第 8 章起于 L180 · 9 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L106 F19-01 | G143 | L201交 `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt:237-238` | V19-02 |
| L107 F19-02 | G144 | L212交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:226-228`，L224同 `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:496-499`，L237同 `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:241-244` | V19-03 |
| L108 F19-03 | G145 | L250同 `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:285-287`，L262交 `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:304-307` | V19-04 |
| L109 F19-04 | G146 | L275交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:110-114` | V19-05 |
| L110 F19-05 | G147 | L289交 `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:785-785` | V19-06 |
| L111 F19-06 | G148 | L299交 `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt:92-94`，L311交 `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt:54-57` | V19-07 |
| L112 F19-07 | G149 | L324交 `apps/android/src/main/java/com/kiyori/feature/files/FileManagerSessionStore.kt:19-23` | V19-08 |
| L113 F19-08 | G150 | L338补 `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:600-601`，L349交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt:571-571` | V19-09 |
| L114 F19-09 | G151 | L359交 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:212-214`，L371补 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:90-91` | V19-10 |

> 以下命令均未运行。测试类注明“新增”者需对应工单先落地。后续在补齐本地输入的授权环境串行执行，使用无个人信息的测试数据。设备探针仅限可回收测试任务，切换主题、旋转与折叠后还原环境。后台回收需先让 Activity 停止并完成保存，从最近任务返回，核对原 PID 消失与新 PID 出现。若前台服务使进程仍存活，该次无效，不能用 force-stop 或“不保留活动”冒充系统回收。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V19-01 | L186 | 现·包·机 49/L635 · W006 | 事件基线。`.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后核对 `build/android/app/outputs/apk/debug/app-debug.apk`，`adb shell dumpsys activity activities` 配合测试生命周期计数 | 核对合并 Manifest 与 app、reader、nightmare、webtoapp 各宿主。区分旋转取消与确认、同方向折叠、分屏、应用切色及系统切色。记录进程、窗口是否重建和所在页，四类宿主分别验收 |
| V19-02 | L187 | 拟·放·机 49/L636 · 筛 拟006 · W006 | F19-01。`.\gradlew.bat :app:testDebugUnitTest --tests "*DanmakuInputRestorationTest"`（新增） | 两入口输入合成标记，保存后检查可恢复字段中不存在密钥，未提交输入重建后为空，已提交凭据仍由原存储管理 |
| V19-03 | L188 | 拟·机 49/L637 · 筛 拟086 · W086 | F19-02。`.\gradlew.bat :app:testDebugUnitTest --tests "*ThemePickerRequestTest"`（新增），选图及裁剪期间各做一次宿主重建 | AI 普通图与九宫图、全局头像、AI 字体只写原目标一次。取消、重复回调、角色切换和身份缺失均零写入，失败明确 |
| V19-04 | L189 | 拟·机 49/L638 · 筛 拟078/类/类 · W078 | F19-03。`.\gradlew.bat :app:testDebugUnitTest --tests "*RouteRestoreContractTest" --tests "*KiyoriShellStateTest" --tests "*KiyoriExternalIntentActivityTest"`（首项新增） | 工作流详情、工具来源、嵌套设置在重建和任务恢复后逐层 Back 正确。新 Intent 不被旧跳转覆盖，过期动态路由不执行，不恢复完整外部参数 |
| V19-05 | L190 | 补·机 49/L639 · 筛 类 · W020 | F19-04。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatDraftProtectionTest"` 扩展后，`adb shell pidof com.kiyori`、`adb shell input keyevent KEYCODE_HOME`，待停止后 `adb shell am kill com.kiyori`，任务返回再查 PID | 两对话分别输入并切换，已确认检查点仅恢复至原对话，明确记录未落盘窗口。迟到保存、已发送、主动删除及跨身份不复活，未知提交无重发 |
| V19-06 | L191 | 拟·机 49/L640 · 筛 拟036 · W036 | F19-05。`.\gradlew.bat :app:testDebugUnitTest --tests "*NodeEditRestorationTest"`（新增），按 V19-05 回收 | 新增和编辑分别在未确认、已取消、底层节点已变更时恢复。允许保留的值与正确节点匹配，敏感参数要求重填，未确认零提交零执行 |
| V19-07 | L192 | 拟·机·测 49/L641 · 筛 拟026/拟026 · W026 | F19-06。`.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryEditRestoreTest" --tests "*PhotoDraftBudgetTest"`（均新增），设备按 V19-01、05 复测 | 分别输入 0、4 千、5 万、20 万码元与多标签、连续多页，记录各 Activity 的 Parcel 增量、总量、恢复耗时与异常。保存包不随正文线性增长，原文无截断，失效引用不串记录，超评审线有分解 |
| V19-08 | L193 | 补·机 49/L642 · 筛 类 | F19-07。`.\gradlew.bat :app:testDebugUnitTest --tests "*FileManagerSessionStoreTest"` 扩展后，在 Shell 单窗及阅读文件窗并存时重建 | 双栏使用不同目录、排序与过滤，检查锚点和活动窗格。仅配置交接不清 Store，真实退出最后一窗只清一次。回收后不套用其他目录的位置，不恢复过期授权 |
| V19-09 | L194 | 拟·机 49/L643 · 筛 核 | F19-08。`.\gradlew.bat :app:testDebugUnitTest --tests "*HistoryFilterRestoreTest"`（新增） | 选择非默认引擎并深滚，交叉测试慢查询、删除锚点、重建及进程回收。仅条件和记录均匹配时定位，不误复用索引或保存原始词 |
| V19-10 | L195 | 拟·机 49/L644 · 筛 核 | F19-09。`.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*WorkbenchSearchRestoreTest"`（新增），`adb shell pidof com.kiyori:webtoapp` 对照任务恢复 | 复核生成的 MainViewModel、Manifest 和本地页面。新旧 VM 分别验搜索开合与查询一致性，分类记忆开关各测一次，并覆盖已删除分类。独立模板无宿主改动 |

<a id="q20"></a>

#### 20 后台功耗、WakeLock/前台服务（Android 14–16）与动态广播合规

[原篇](20_battery_wakelock_fgs_and_broadcast_compliance.md) · 第 7 章 L229–237 · 第 8 章起于 L238 · 9 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L165 F20-01 | G152 | L259交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt:60-63` | V20-03、V20-04 |
| L166 F20-02 | G153 | L272交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:89-92`，L285交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt:47-50` | V20-05 |
| L167 F20-03 | G154 | L298交 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1660-1665` | V20-02 |
| L168 F20-04 | G155 | L313交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt:95-98`，L326交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:64-67` | 按全节核 |
| L169 F20-05 | G156 | L339交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/background/BackgroundRunService.kt:265-269`，L353交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt:291-295`，L367交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt:343-347` | V20-06 |
| L170 F20-06 | G157 | L381交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:177-180`，L394同 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:399-401` | 按全节核 |
| L171 F20-07 | G158 | L406交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/BluetoothSessionManager.kt:189-192` | V20-07 |
| L172 F20-08 | G159 | L419交 `libraries/reader/app/src/main/java/io/legado/app/service/BookSourceCheckService.kt:130-134` | V20-08 |
| L173 F20-09 | G160 | L433交 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:220-223`，L446交 `libraries/reader/app/src/main/java/io/legado/app/help/AppFreezeMonitor.kt:46-49` | 按全节核 |

> 以下均未执行。未来在获准、依赖齐全的开发环境串行执行，设备使用隔离测试数据。命令为入口，验收需配合所列动作。只保存脱敏计数、包哈希、设备 API/target、前后台区间和时间线。若无现场保留原状态。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V20-01 | L244 | 现·包 49/L658 · W028/W051 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk`，对独立壳和导出样本各执行 `apkanalyzer manifest print <apk>` | 逐组件核实 33 项输入及依赖增量、权限来源、真实 target、进程、subtype 和两种精确权限适用范围，单列合并差异 |
| V20-02 | L245 | 拟·机 49/L659 · 筛 拟051 · W050/W051 | G 落地后 `.\gradlew.bat :app:testDebugUnitTest --tests "*ForegroundAdmissionContractTest" --no-daemon`，API 34/35/36 从可见界面、切后台、撤录音或投屏授权重复，`adb shell dumpsys activity services com.kiyori` | F20-03/04 拒绝后新录音或投屏调用为零，授权成功路径仍可用，旧结果不影响新请求，正常音乐、VPN、悬浮和记录可启停 |
| V20-03 | L246 | 场·机·限 49/L660 · W028/W050/W051 | API 35/36 专用设备先 `adb shell device_config get activity_manager data_sync_fgs_timeout_duration`，获准后 `adb shell device_config put activity_manager data_sync_fgs_timeout_duration 60000`，分进程重叠与串行运行受控 D 后退后台，再 `adb shell dumpsys activity services com.kiyori` | F20-01/02/03 与既有 D 全部及时退出、无超时崩溃、无自动重启规避。分别核验配额耗尽再启和用户回前台重置；缩时仅验证回调。结束立即 put 回原值，原为 null 才 `adb shell device_config delete activity_manager data_sync_fgs_timeout_duration` |
| V20-04 | L247 | 场·机 49/L661 · W028/W050/W051 | `adb shell dumpsys activity services com.kiyori`，在隔离构建用假发端拒绝、空 Intent 重建、显式停止及 TTS 原配置切换，核对引擎状态 | F20-01 只按已确认配置恢复，拒绝可见，未确认时无新监听，关闭后无残留，不记录凭据 |
| V20-05 | L248 | 拟·机 49/L662 · 筛 拟028 · W028 | G 后 `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*ForegroundLeaseContractTest" --no-daemon`，回合交错和并发构建期间 `adb shell dumpsys power` | F20-02/06 旧 finally 不解新锁，最后一项完成解除前台与锁；拒绝不假报，正常长构建和切换窗口不中断 |
| V20-06 | L249 | 场·机 49/L663 · W028 | `adb shell dumpsys alarm`、`adb shell dumpsys deviceidle`，宿主和独立壳分别测试精确许可有无、快速编辑、重启、移任务后通知停止、提升拒绝、自然 Doze | F20-05 显式停止后重启项和续期归零，迟到事件不复活，拒绝无循环唤醒。合法活动可持续，近似投递不当精确验收 |
| V20-07 | L250 | 场·机 49/L664 | `adb shell dumpsys activity broadcasts`，API 32/33/34/36 各重复 20 次界面进出、蓝牙扫描取消与权限撤销，另验系统下载、时钟、电量、代理、跨进程外观 | F20-07/09 注册回基线，常驻单例每进程最多一份，允许的真实发送者可达，私有命令保持包内。拒绝或无硬件单列 |
| V20-08 | L251 | 拟·机 49/L665 · 筛 核 | G 后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ServiceCleanupContractTest" --no-daemon`，故障注入和长任务前后 `adb shell dumpsys batterystats com.kiyori`、`adb shell dumpsys power` | F20-08/09 通知异常、取消、注册异常收尾正确；阅读、音乐、生成、聊天分别记录锁时长和停止后差值。Shower 另按显示屏验证销毁，不能以 UID 统计代替逐锁核验 |
| V20-09 | L252 | 场·机 49/L666 · W051 | API 34–36 前后台对照 `adb shell dumpsys jobscheduler com.kiyori` 与 `adb shell dumpsys activity services com.kiyori`，正常重启后复查工作流和浏览器下载 | 用户发起 Job 与普通工作分别归类，核实 Android 16 配额和被拒状态，34+ 下载不误走旧开机服务，开机无新受限类型，记录未复现与无法覆盖的分支 |

<a id="q21"></a>

#### 21 Room 数据库（`:app`/`:reader`/`:webtoapp`）索引、查询与全链迁移审计

[原篇](21_room_schema_indices_and_migrations.md) · 第 7 章 L198–206 · 第 8 章起于 L207 · 8 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L139 F21-01 | G161 | L226交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:770-775`，L241交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:807-810` | 按全节核 |
| L140 F21-02 | G162 | L254交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90-91`，L265交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:169-173`，L279补 `apps/android/build.gradle.kts:1618-1622` | 按全节核 |
| L141 F21-03 | G163 | L293交 `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:130-132`，L305交 `libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt:19-21` | 按全节核 |
| L142 F21-04 | G164 | L317交 `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt:165-168` | 按全节核 |
| L143 F21-05 | G165 | L330交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:1536-1538`，L342交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt:157-161` | 按全节核 |
| L144 F21-06 | G166 | L356交 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1453-1456`，L369交 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:742-745`，L382交 `apps/android/src/main/java/com/kiyori/data/agent/AgentProjects.kt:438-442` | 按全节核 |
| L145 F21-07 | G167 | L396交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt:641-645`，L410交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt:662-666` | 按全节核 |
| L146 F21-08 | G168 | L424交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:260-261`，L435补 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:19-21` | 按全节核 |

> 仅供后续具备合同工具链和本地固定输入的开发机串行执行。新测试名对应第 5 节，尚未创建。先核资产、runner 和任务可用性，设备测试使用隔离测试库。命令从产品根目录运行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V21-01 | L213 | 补·放 49/L680 · 筛 类 · W024 | `.\gradlew.bat :app:testDebugUnitTest --tests '*AgentProjectTest*'` | v30 多项目、多聊天、无路径和重复路径，FK ON/OFF 在事务前设置并回读，30→31 合法关联键对双向差集均空，删项目不删聊天。记录正式升级连接实际开关另由 V21-02 取证 |
| V21-02 | L214 | 拟·机 49/L681 · W024 · 仪 核 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest` | 36 单边、36 个历史起点直达 37、新建与同版重开、逐起点副本探针，按 2.3 比结构和数据；恢复器额外验证未来版、坏元数据、孤儿拒绝。缺可信旧样本的格子单列待补，禁止记通过 |
| V21-03 | L215 | 补·机 49/L682 · W025 · 仪 类 | `.\gradlew.bat :reader:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=io.legado.app.MigrationTest` | 10–132 各起点、133 重开，重点 15/16/17、50、82、98、99、102、123 两套、124、127。1–9 与未知高版本在副本证明不丢数据，不支持时显式失败、原文件未替换 |
| V21-04 | L216 | 拟·放 49/L683 · 筛 拟025 · W025 | `.\gradlew.bat :reader:testDebugUnitTest --tests '*ChapterReplaceTransactionTest*'` | 本地、远端、导出及阅读刷新，在删除后、插入中、更新前注入异常，重开仍读旧全集。成功后仅新目录、进度代际正确，无提前通知 |
| V21-05 | L217 | 拟·放 49/L684 · 筛 拟028 · W028 | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest --tests '*CategoryTransactionTest*'` | 检查生成 builder 及源锁。解绑后故障两表同退，成功只删分类、项目仍在，发布身份、排序、统计不变。测试库内覆盖 8–46 可取样本与 10/11 跳边，45→47 保留项目和统计子行，1–7、降级只拒绝；缺早期夹具单列 |
| V21-06 | L218 | 拟·放 49/L685 · 筛 核/类 | `.\gradlew.bat :app:testDebugUnitTest --tests '*BranchReadBudgetTest*' --tests '*ChatContentDaoBatchTest*'` | 0/1/1000 事件、共享与缺失载荷、截断、取消和锁定后代。读取元数据次数随窗口数增长，事件顺序、父链、审计校验和锁定拒绝行为一致 |
| V21-07 | L219 | 拟·放 49/L686 · 筛 核 | `.\gradlew.bat :reader:testDebugUnitTest --tests '*ShelfChapterCountsTest*'` | 0/1/999/1000 本、无缓存、全卷和并发取消。逐书值相同，每批至多一次取书和一次聚合，过期结果不发布 |
| V21-08 | L220 | 拟·机·测 49/L687 · 筛 核 | `.\gradlew.bat :app:connectedDebugAndroidTest :reader:connectedDebugAndroidTest :webtoapp:testDebugUnitTest --tests '*WebRoomQueryPlanTest*'` | 计划套件分别以 1 千、10 万行及倾斜会话执行 EXPLAIN QUERY PLAN，比较原始与候选、首屏/续页和高频写。宿主 JVM 结果另用设备复核，记录 p50/p95、库及 WAL 增量。行集或约定顺序改变、读收益不稳定或写回归未经评审则不新增索引 |

<a id="q22"></a>

#### 22 ObjectBox（记忆/向量）与题库双 SQLite 引擎性能与并发审计

[原篇](22_objectbox_and_questionbank_sqlite_audit.md) · 第 7 章 L129–135 · 第 8 章起于 L136 · 9 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L67 F22-01 | G169 | L156交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:668-670` | V22-01 |
| L68 F22-02 | G170 | L168交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2134-2136`，L180同 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:406-408` | V22-02 |
| L69 F22-03 | G171 | L192交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:59-62`，L205交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:140-145` | V22-03 |
| L70 F22-04 | G172 | L220交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4161-4165`，L234补 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt:50-53` | V22-04 |
| L71 F22-05 | G173 | L247交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3381-3384`，L260同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3665-3670` | V22-05 |
| L72 F22-06 | G174 | L275交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2295-2299`，L289交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:378-382` | V22-06 |
| L73 F22-07 | G175 | L303同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4470-4474` | V22-07 |
| L74 F22-08 | G176 | L317交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:730-734`，L331交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:715-718` | V22-08 |
| L75 F22-09 | G177 | L344同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4428-4430`，L356交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:400-404` | V22-09 |

> 以下命令仅建议在具备依赖的授权开发环境从产品根目录串行执行。测试名称采用既有类，需先加入相应夹具。设备操作限隔离测试用户和合成数据，进程退出与断电分开验证，任何一项都未在本轮执行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V22-01 | L142 | 补·放 49/L699 · 筛 类 · W026 | F22-01，`./gradlew.bat :app:testDebugUnitTest --tests "*MemoryRepositoryCompatibilityTest"` | 暂停检索、归档或编辑、释放嵌入响应，覆盖建路径及清路径。重开后新事实与时间戳保留，删除后不复活 |
| V22-02 | L143 | 补·放 49/L700 · 筛 类 · W026 | F22-02，`./gradlew.bat :app:testDebugUnitTest --tests "*MemoryRepositoryHardeningTest"` | 同维 A→B、不同空间同 ID、配置未改三组。跨模型不参与余弦，原配置排序不变，冲突可见 |
| V22-03 | L144 | 补·放 49/L701 · 筛 类/类/类 · W026 | F22-03，`./gradlew.bat :app:testDebugUnitTest --tests "*ObjectBoxModelIdentityTest" --tests "*MemoryObjectBoxCompatibilityTest" --tests "*MemoryRepositoryCompatibilityTest"` | 历史 UID 和关系保留。成功恢复须重启，回滚完整后可重新取同空间新句柄，旧订阅失效，已删除空间无重开 |
| V22-04 | L145 | 补·放·机 49/L702 · 筛 类 · W027 | F22-04，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"`；隔离设备在预置断点 `adb shell am force-stop com.kiyori` 后手动冷启 | 两次改名、重开、落标记前后分别退出，另在可还原的测试环境模拟断电。连续两次启动只能得到完整旧代、已提交新代或保留原件的明确阻断，禁止误开空库 |
| V22-05 | L146 | 补·放 49/L703 · 筛 类 · W027 | F22-05，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 两种改名在每个提交边界注入故障，两次恢复后路径匹配且不重复改写，第三值冲突被阻断，历史题面和笔记未变 |
| V22-06 | L147 | 补·放 49/L704 · 筛 类 · W027 | F22-06，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 延迟取消清理和最后 sync，屏障返回后旧写者发布、删除次数均为 0，超时不进入替换，回滚后新代可读 |
| V22-07 | L148 | 补·放·机 49/L705 · 筛 类 | F22-07，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 两种 FTS 能力设备及 JDBC 分开验。等量错位、游标前缺洞均不得 ready，暂停重开不自启，续建和 ATTACH 后逐题核对通过 |
| V22-08 | L149 | 补·机·测 49/L706 · 筛 类/类 | F22-08，`./gradlew.bat :app:testDebugUnitTest --tests "*MemoryRepositoryHardeningTest" --tests "*QuestionBankCoreAndToolsTest"`；设备采集 `adb shell dumpsys meminfo com.kiyori` | 固定设备和模型，1 万、5 万、10 万条，冷暖各 5 轮，每轮至少 30 次查询并发写入。对照结果 ID 与顺序、暂停响应、P95 锁等待、堆峰值和清单累计字节。无 OOM、结果一致、峰值及 P95 不高于同机基线，超预算显式拒绝。瞬时峰值另用分配跟踪核对 |
| V22-09 | L150 | 补·放 49/L707 · 筛 类 | F22-09，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 逐点注入打开后初始化、语句编译、取行、DETACH 和最后刷盘异常。未移交资源余额为 0，失败连接隔离，下一次可正常附加，已提交写入不重复 |

<a id="q23"></a>

#### 23 备份/恢复协议、崩溃自愈与敏感凭据隔离复审

[原篇](23_backup_restore_recovery_and_cred_isolation.md) · 第 7 章 L156–162 · 第 8 章起于 L163 · 7 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L99 F23-01 | G178 | L181交 `apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt:54-57`，L194交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:349-354` | 按全节核 |
| L100 F23-02 | G179 | L209交 `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:460-463` | 按全节核 |
| L101 F23-03 | G180 | L222交 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:570-575` | 按全节核 |
| L102 F23-04 | G181 | L237交 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt:82-85`，L250交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioPersistence.kt:120-123` | 按全节核 |
| L103 F23-05 | G182 | L263交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:226-228`，L275交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:54-58` | 按全节核 |
| L104 F23-06 | G183 | L289交 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:48-49` | 按全节核 |
| L105 F23-07 | G184 | L300交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:829-831`，L312同 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:1112-1116` | 按全节核 |

> 以下全为后续建议。在授权开发环境、受保护输入齐全、仅含合成资料的隔离测试设备上串行执行。新增测试名以第 5 节工单实现为前提。设备项共用 23-H 的 BackupRestoreContractTest，采用 AndroidJUnitRunner 的方法筛选。仅保留类别、计数、状态和通过与否，不记录值、文件正文、账号或用户日志。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V23-01 | L169 | 补·放 49/L721 · 筛 拟018/类/类 · W018 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BackupEntryPolicyTest" --tests "*BackupCompatibilityAndAtomicityTest" --tests "*RoomDatabaseBackupPreferencesTest"` | 三组系统规则同步，旧 GitHub、旧 HTTP、天气偏好、同步密文、恢复目录在默认包和模型包均不迁移。显式模型选择只改变约定的模型配置，普通资料与历史合法包名保留 |
| V23-02 | L170 | 拟·机 49/L722 · W022 · 仪 核 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.backup.BackupRestoreContractTest#systemTransfer"` | API 30 与 31 以上隔离设备，在批准的测试传输环境分别核对旧版、云及设备迁移。测试前后由 owner 返回合成标记是否存在。普通对照能恢复，设备档、环境变量及原子伴随件不迁移。缺实际传输环境时只记声明核验，继续待验 |
| V23-03 | L171 | 补·放 49/L723 · 筛 拟022/类/类 · W022 | `.\gradlew.bat :app:testDebugUnitTest --tests "*RestoreCommitProtocolTest" --tests "*Round2AuditVerificationTest" --tests "*Round3AuditVerificationTest"` | 覆盖 preparing 到 committed 及 needs_recovery，原件完好副本损坏时零覆盖，证据不足保持锁定。清理失败后二次启动不反向恢复已提交代 |
| V23-04 | L172 | 拟·机 49/L724 · W022 · 仪 核 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.backup.BackupRestoreContractTest#restoreGeneration"` | Room 旧版升级至 37 及同版、含主库的原始快照均在正常访问前换代一次。提交后中止、设备存储不可写、再启动不得暴露旧映射。纯资料包及完整回滚不误换代 |
| V23-05 | L173 | 补·放 49/L725 · 筛 拟022/类 · W022/W034 | `.\gradlew.bat :app:testDebugUnitTest --tests "*OwnerMaintenanceTest" --tests "*AnimeSyncCredentialsTest"` | 番剧、工程、偏好写端纳入排空，租约超时不进入替换，成功后旧驻留任务不能覆盖新代。凭据迁移中止、已退出、旧档残留时不复活旧账号 |
| V23-06 | L174 | 补·放 49/L726 · 筛 拟022/拟022 · W022/W026/W027 | `.\gradlew.bat :app:testDebugUnitTest --tests "*DomainCaptureTest" --tests "*RawRestorePlanTest"` | 题库忙、关库失败或任一配对成员未确认时不发成功包。空有效计划、未声明域、模型选项冲突、恢复控制文件不会形成写入。兼容旧档和非敏感正常条目有正例 |
| V23-07 | L175 | 拟·机 49/L727 · W022 · 仪 核 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.backup.BackupRestoreContractTest#roundTrip"` | 以真实 Android SQLite 与现有 ObjectBox 做并发写下定时、手动和原始导出再导入，按 profile、题库目录和练习状态核对合成代次。覆盖空间不足、预算边界、WAL、进程中断和冷启。只允许可重开的一致副本或明确失败且上一代可读。设备断电和厂商传输没有独立现场证据前不关闭对应验收 |

<a id="q24"></a>

#### 24 磁盘缓存、临时产物、回收站与存储膨胀治理审计

[原篇](24_disk_cache_temp_files_and_storage_quota.md) · 第 7 章 L1165–1171 · 第 8 章起于 L1172 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L1110 F24-01 | G185 | L1191交 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt:91-93`，L1203补 `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:370-373` | 按全节核 |
| L1111 F24-02 | G186 | L1216交 `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:332-334`，L1228交 `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:309-312` | 按全节核 |
| L1112 F24-03 | G187 | L1241交 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2510-2513`，L1254同 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2642-2645` | 按全节核 |
| L1113 F24-04 | G188 | L1267交 `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:688-691`，L1280同 `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:765-770` | 按全节核 |
| L1114 F24-05 | G189 | L1295交 `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:522-526` | 按全节核 |
| L1115 F24-06 | G190 | L1309交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt:428-430`，L1321交 `apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordedSpeechProvider.kt:93-95` | 按全节核 |
| L1116 F24-07 | G191 | L1333交 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:691-696`，L1348交 `apps/android/src/main/java/com/kiyori/platform/storage/TemporaryDirectoryCleaner.kt:25-29` | 按全节核 |

> 下列均为后续授权环境的建议，未执行。新测试类须先由对应工单落地。所有故障仅用合成数据、可抛弃实例及隔离目录，禁止在用户设备清空应用、共享卷或真实日志。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V24-01 | L1178 | 拟·放 49/L739 · 筛 类 · W031 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.app.ai.shell.KiyoriDataCleanupTest'`；手动清理时并行保持上传、阅读与打包交接。 | 超 5 分钟仍租用文件及未知根不变。失败明确，WebView 不重复统计。 |
| V24-02 | L1179 | 拟·放 49/L740 · 筛 类 · W031 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.integration.http.Wave7WebBridgeHardeningTest'`；新建 store 重读正常 .tmp 附件、未完成旁车与删除失败记录。 | 合法附件在期限内可用，孤立旁车精确识别，未删数据计费，枚举失败可重查，64 项及 128 MiB 边界无超收。 |
| V24-03 | L1180 | 拟·放 49/L741 · 筛 类 · W032 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.browser.browser.BrowserDownloadCleanupTest'`；叠加旧 tempPath、HLS 和目标名复用场景。 | 失败保留回执与必要授权，重试幂等。成功结果、用户同名文件、可续片及离线包无误删。 |
| V24-04 | L1181 | 拟·放 49/L742 · 筛 拟031 · W031 | `.\gradlew.bat :reader:testDebugUnitTest --tests 'io.legado.app.utils.ACacheQuotaTest'`；小额夹具重复覆盖并注入删除失败。 | 步数有界，覆盖按差量，拒绝超额仍保留旧值，重扫后账实相等，不触碰持久规则。 |
| V24-05 | L1182 | 拟·放 49/L743 · 筛 核/类 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.platform.logging.ApplicationLogRetentionTest' --tests 'com.kiyori.platform.logging.KiyoriPackageLogFilesTest'`；连续崩溃保留及导出。 | 活动段受限，钉住证据单计且不丢，扩展轮转不变，快照顺序可复核，失败可见。 |
| V24-06 | L1183 | 拟·放 49/L744 · 筛 核 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.platform.storage.TemporaryStorageBudgetTest'`；并行 PCM、WAV、分段合成及分析暂存，模拟写入失败、取消和远端终态未知。 | 分块预约不超额，取消不提前清除在用文件，确认终止后重复回收无新增扣账，未发布失败不丢原件。 |
| V24-07 | L1184 | 拟·放 49/L745 · 筛 类/类 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.platform.storage.TemporaryDirectoryCleanerTest' --tests 'com.kiyori.runtime.tools.builtin.standard.LocalFileRecycleBinTest'`；首根异常、并发新代、链接及回收记录缺损。 | 次根仍执行，保留 .nomedia 和新代，链接目标与全部手动回收证据不变。 |
| V24-08 | L1185 | 现·包·机·测 49/L746 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，隔离调试实例以 `adb shell df -k /data /sdcard` 和 `adb shell run-as com.kiyori du -sk cache files no_backup` 记录前后总量；在测试夹具控制的阶段终止并重启写入进程，覆盖低空间、双进程、WebView 与卷离线。 | 分别记录峰值、两轮后残留、未确认数量和受保护文件摘要；仅已授权且确认失去引用的夹具被清，空间不足显式失败，后台恢复完成前零删除。设备不支持 run-as 时保留待验，禁止提权或以构建通过代替。 |

<a id="q25"></a>

#### 25 OkHttpClient 泛滥收口、连接泄漏与网络代理一致性审计

[原篇](25_okhttp_pooling_and_proxy_consistency.md) · 第 7 章 L243–249 · 第 8 章起于 L250 · 7 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L189 F25-01 | G192 | L268交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:79-82` | 按全节核 |
| L190 F25-02 | G193 | L281交 `apps/android/src/main/java/com/kiyori/platform/accounts/secure/OidcSignatures.kt:42-45` | 按全节核 |
| L191 F25-03 | G194 | L294同 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:71-73` | 按全节核 |
| L192 F25-04 | G195 | L306交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt:89-92` | 按全节核 |
| L193 F25-05 | G196 | L319交 `libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt:76-78` | 按全节核 |
| L194 F25-06 | G197 | L331交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:90-94` | 按全节核 |
| L195 F25-07 | G198 | L345同 `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:234-236` | 按全节核 |

> 以下均为具备构建输入且另行获准后的建议，当前未执行。拟建测试须先落地并确认实际运行数大于零，命令在源码根按行串行执行，不使用真实账户、订阅或公网服务。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V25-01 | L256 | 拟·放 49/L760 · 筛 拟011/类 · W011 | `.\gradlew.bat :app:testDebugUnitTest --tests "*ServiceRouteAssemblyTest" --tests "*NetworkRouteGuardTest"`，注入路由成功、失败、切代及 PAC 候选 | 计划与题库选择正确模块，账号装配失败无默认客户端发布；旧连接拒绝新请求且既有流不中断。 |
| V25-02 | L257 | 拟·放 49/L761 · 筛 拟012/核 · W007/W011 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ResponseHandoffTest" --tests "*ProxyClientLifetimeTest"`，模拟桥未决、取消、配置轮换 | 未决不发请求，已交付对象归消费者，取消丢失的对象被关闭，缓存受界且普通阅读不被取消。 |
| V25-03 | L258 | 拟·放 49/L762 · 筛 拟012/类 · W012 | `.\gradlew.bat :app:testDebugUnitTest --tests "*RedirectCredentialScopeTest" --tests "*BrowserDownloadTransportTest"`，同源、变端口、跨源、降级及多跳回原站 | 非授权原站字段不继承或复活，目标 Cookie 只取获准身份，HEAD、Range、重试和分片保持任务快照。 |
| V25-04 | L259 | 补·放 49/L763 · W028 | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest`，补齐七处失败响应替身测试并核对生成源 | 上游补丁摘要匹配，七处带正文失败、提前返回和读取异常均释放，宿主接桥，独立壳无宿主依赖。 |
| V25-05 | L260 | 拟·放 49/L764 · 筛 拟012 · W012 | `.\gradlew.bat :app:testDebugUnitTest --tests "*ToolHttpTransportTest"`，分别在响应头前、阻塞读、交付及文件提交前取消 | 活动 Call 清零，取消后不继续候选、不发布半成品；同配置重复请求减少资源创建，不串代理、Cookie 或取消。 |
| V25-06 | L261 | 现·包·机·放 49/L765 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，随后在授权隔离设备用本机替身核对六类 WebSocket、阅读桥和下载，`adb shell dumpsys meminfo com.kiyori` 辅助观察 | 握手和重连使用当时预期候选，旧实例不能覆盖新实例，关闭后无残留会话；记录进程、线程及连接计数，内存快照不单独证明回收。 |
| V25-07 | L262 | 拟·放 49/L766 · W012 | `python -B -m unittest discover -s ci/tests -p test_okhttp_ownership.py`，对照本表与新增构造、丢失关闭的夹具 | 同一基线还原 77 处，派生、合法例外和注释分类正确；违规差量阻断，输出不含请求内容或认证信息。 |

<a id="q26"></a>

#### 26 静态资产去重、转 WebP 与按需交付深度评估（增量深挖）

[原篇](26_apk_size_assets_native_and_ondemand_audit.md) · 第 7 章 L169–174 · 第 8 章起于 L175 · 7 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L102 F26-01 | G199 | L193交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt:55-56`，L204交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt:71-74` | V26-01 |
| L103 F26-02 | G200 | L217同 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:124-126`，L229交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt:72-76` | V26-02 |
| L104 F26-03 | G201 | L243交 `tools/webtoapp/integration.py:258-263` | V26-03 |
| L105 F26-04 | G202 | L258交 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionSearchEngine.kt:9-12`，L271交 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:558-558` | V26-04 |
| L106 F26-05 | G203 | L281交 `apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:321-324`，L294交 `libraries/mmd/src/main/cpp/android/AndroidAssetSupport.cpp:122-127` | V26-05 |
| L107 F26-06 | G204 | L309交 `apps/android/build.gradle.kts:1390-1395`，L324交 `libraries/webtoapp/shell/build.gradle.kts:340-345` | V26-06 |
| L108 F26-07 | G205 | L339交 `apps/android/build.gradle.kts:1211-1213`，L351交 `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:148-149` | V26-07 |

> 以下命令仅供后续具备完整固定输入的开发环境串行执行。以产品根目录为工作目录，标准 Debug 与每个单变量候选使用独立干净输出，记录提交、输入摘要、变体、ABI、工具链和签名身份。拟增测试需先随工单落地。本轮均未执行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V26-01 | L181 | 补·放 49/L780 · 筛 拟028 · W028 | F26-01，`./gradlew.bat :webtoapp:testDebugUnitTest --tests "*SampleDeliveryContractTest*" --no-daemon`，以本地夹具注入清单故障、校验失败、中断和并发清理。 | 旧完整代不提前消失，未完成目录不可读，撤回与断网有区别，失败可见，清理不伤在用读者。 |
| V26-02 | L182 | 现·包·机·限 49/L781 · W028 | F26-02，`./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后在隔离测试机以 `adb install -r build/android/app/outputs/apk/debug/app-debug.apk` 做同版本覆盖，预置前端与其他示例完整、局部缺失及编辑过的目录。 | 内容修订能被识别，失败不写完成状态，旧编辑不被删除，离线打开原可用样例，隐藏资产路径完整。 |
| V26-03 | L183 | 补·包 49/L782 · W091 | F26-03，`./.venv/Scripts/python.exe -B tools/webtoapp/test_integration.py`，再串行 `./gradlew.bat :webtoapp:shell:assembleRelease :app:assembleDebug --no-daemon`，逐一提取三语 Laravel 并核导出模板。 | 源锁仍有三份，展开字节、清单和语言说明与对照一致，壳无宿主及样例目录。计入映射和代码后同口径实包无净收益即撤实验。 |
| V26-04 | L184 | 现·包·机·测 49/L783 | F26-04，分别执行 `./gradlew.bat :app:assembleDebug --no-daemon` 和 `aapt2 dump resources build/android/app/outputs/apk/debug/app-debug.apk`，核对 10 个资源及 API 26 与较新设备的深浅色、缩放和低内存渲染。 | 逐图授权明确，类型、名称、密度、像素、透明边缘与交互一致，记录解码耗时、峰值和 ZIP 实差。无稳定净改善保留 PNG。 |
| V26-05 | L185 | 拟·机·限 49/L784 · 筛 拟091 · W091 | F26-05，`./gradlew.bat :app:testDebugUnitTest --tests "*BundledEmojiAssetContractTest*" --no-daemon`、`./.venv/Scripts/python.exe -B -m unittest ci.test.test_mmd_asset_paths`，再离线恢复旧备份、重置分类、真机装载两类纹理引用。 | 默认项共 53 条且分类不变，旧副本、透明和动画正确，20 个纹理路径及渲染均有效。 |
| V26-06 | L186 | 拟·包·机·限 49/L785 | F26-06，`./.venv/Scripts/python.exe -B tools/android/check_android_mode.py build/android/app/outputs/apk/debug/app-debug.apk --show-gaps`，再用 `./.venv/Scripts/python.exe -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 <受控证书摘要>`，另跑拟增 `./.venv/Scripts/python.exe -B -m unittest ci.test.test_asset_inventory`。 | 分别交付源码、合并、依赖、内外包和安装副本账目。签名、16 KiB、原生依赖、桌面校验、Office STORE、工具发现及断网首次打开逐项通过。历史空隙不计入新收益。 |
| V26-07 | L187 | 补·包·机·限 49/L786 · 筛 类 · W091 | F26-07，`./gradlew.bat :app:testDebugUnitTest --tests "*SherpaSttModelsTest*" --no-daemon`，另在已备齐合法权重的隔离目录分别构建默认及 `./gradlew.bat :app:assembleDebug -Pkiyori.bundleSherpaSttModel=true --no-daemon`。 | 七项 141,346,210 B 和校验值一致。默认包不含权重且缺模型提示明确，定制包可离线，导入、恢复、取消和租约不回退，MNN JNI 均在。 |

<a id="q27"></a>

#### 27 全仓 R8/ProGuard Keep 精简与死依赖/传递依赖审计（增量深挖）

[原篇](27_r8_proguard_keep_rules_and_dead_deps.md) · 第 7 章 L181–187 · 第 8 章起于 L188 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L123 F27-01 | G206 | L207交 `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:298-303` | 按全节核 |
| L124 F27-02 | G207 | L222交 `libraries/webtoapp/upstream/app/src/main/cpp/node_bridge.cpp:124-126`，L234交 `libraries/webtoapp/build.gradle.kts:34-36` | 按全节核 |
| L125 F27-03 | G208 | L246同 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/converter/Converters.kt:204-205`，L257同 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/converter/Converters.kt:124-128` | 按全节核 |
| L126 F27-04 | G209 | L271交 `apps/android/proguard-rules.pro:55-58` | 按全节核 |
| L127 F27-05 | G210 | L284交 `libraries/reader/app/proguard-rules.pro:61-63`，L296补 `libraries/reader/app/src/main/java/io/legado/app/data/repository/translation/GoogleTranslateClient.kt:42-46` | 按全节核 |
| L128 F27-06 | G211 | L310交 `libraries/reader/gradle/libs.versions.toml:283-284`，L321交 `libraries/reader/app/build.gradle.kts:199-199`，L331同 `libraries/reader/app/build.gradle.kts:305-305` | 按全节核 |
| L129 F27-07 | G212 | L341交 `libraries/quickjs/build.gradle.kts:55-57`，L353交 `apps/android/build.gradle.kts:1690-1692` | 按全节核 |

> 以下八项均未执行。后续仅在获授权且 gitlink、项目 .venv、固定输入和工具链齐备的隔离检出中串行执行。新增测试须先落地。比较同一基线、同一开关、同一 ABI 的前后候选，普通与优化包分开记录。每步检查退出码，不取历史产物补缺。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V27-01 | L194 | 拟·放 49/L800 · 筛 类 · W071/W091 | `.\gradlew.bat :buildSrc:test --tests "*NightlyOptimizationTest" --no-daemon`，`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_r8 ci.test.test_android_dependency_usage ci.test.test_webtoapp_build_adapter` | 缺省、真、假、非法开关符合合同；映射、回调、重复请求、再生成各正反例通过 |
| V27-02 | L195 | 补·包·限 49/L801 · W071/W091 | `.\gradlew.bat :app:assembleNightly "-Pkiyori.nightly.r8=true" --no-daemon --console=plain`，随后 `.\.venv\Scripts\python.exe -B ci/script/check_android_r8.py --apk build/android/app/outputs/apk/nightly/app-nightly-r8.apk --mapping build/android/app/outputs/mapping/nightly/mapping.txt --apkanalyzer (Get-Command apkanalyzer.bat).Source` | 原有 28+2 项与新增调用契约齐全。记录 APK 摘要、映射 ID、缺类和 Compose 诊断；另按安装合同核签名 |
| V27-03 | L196 | 场·包·机·限 49/L802 · W071/W091 | `apkanalyzer.bat dex code --class com.ai.assistance.operit.core.tools.javascript.QuickJsNativeHostDispatcher build/android/app/outputs/apk/nightly/app-nightly-r8.apk`，对 NodeJniOutputBridge、Pair 和实际回调实现按相应类名复核。授权设备先 `adb devices -l`，再用隔离包和本地样本走脚本、llama、MNN、Node | onCall、onToken、onAudioData、onOutput、Pair 两个 getter 的描述符准确；收到约定输出，停止、取消、重启无异常。仅列设备不算通过 |
| V27-04 | L197 | 补·机·限 49/L803 · W008/W071 | `.\gradlew.bat :webtoapp:testDebugUnitTest :webtoapp:shell:assembleRelease :webtoapp:syncShellTemplate`，再对同签名隔离样本进行普通写入、优化读取、优化写入、普通读取及导出安装 | 第 7 节字段逐项一致，含缺省、嵌套和枚举。模板哈希与生成资产相符、无宿主类型，API23 壳和宿主分开验收 |
| V27-05 | L198 | 现 49/L804 · W071 | `.\gradlew.bat :app:dependencies --configuration nightlyRuntimeClasspath`，再用 `.\gradlew.bat :app:dependencyInsight --configuration nightlyRuntimeClasspath --dependency okhttp`，依次替换为 hnswlib、slf4j、glide、commonmark、bcprov、bcpkix、cronet、coil。各可读模块先用 `.\gradlew.bat :reader:resolvableConfigurations` 的对应模块入口确认配置，再查编译、运行、测试和壳 release 图 | 逐边记录请求、选中原因、变体、引入者和资源。无原件重入、无服务丢失、无跨壳排除或测试变体污染。terminal 只核父图 |
| V27-06 | L199 | 现·包·机 49/L805 | `.\gradlew.bat :reader:testDebugUnitTest :nightmare:testDebugUnitTest :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest`，`.\gradlew.bat :quickjs:assembleDebug :agent-runtime-contract:assembleDebug :dragonbones:assembleDebug :mnn:assembleDebug :llama:assembleDebug :mmd:assembleDebug :fbx:assembleDebug` | 每次只改一边，区分 NO-SOURCE 与通过。比较合并 Manifest、资源、AIDL、服务文件、处理器结果及下游消费，协程 Main 调度和 IPC 另在设备验证 |
| V27-07 | L200 | 现·包·限 49/L806 | `javap -p -c -classpath <已解析的对应制品> org.apache.commons.compress.compressors.CompressorStreamFactory`，同法查可选分支。每次只移开一个抑制簇或添加单符号 `-whyareyoukeeping` 诊断，重跑 V27-02 | 对照合并 configuration、seeds、usage、mapping 与诊断，记录每个缺类调用方、探测和实际路径。SVG、SevenZ、办公、阅读 JS、翻译、Cronet、图像和 Binder 配对样例无回退才可合并 |
| V27-08 | L201 | 现·包·测·限 49/L807 · W071/W091 | 存好当次摘要后 `.\gradlew.bat :app:assembleNightly --no-daemon --console=plain`，最后 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，`Get-FileHash build/android/app/outputs/apk/debug/app-debug.apk` | 普通 Nightly 名称和任务图恢复；分别对比相同模式 APK 的 DEX、资源、签名、离线载荷和对齐。无可重复收益只记录声明清理，不报告减包值 |

<a id="q28"></a>

#### 28 AI 对话执行链路、流提交、中断恢复与多引擎融合审计

[原篇](28_ai_chat_execution_streaming_and_engines_audit.md) · 第 7 章 L153–159 · 第 8 章起于 L160 · 6 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L91 F28-01 | G213 | L178交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2852-2853`，L189交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:3389-3393` | V28-01 |
| L92 F28-02 | G214 | L203交 `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:664-669`，L218补 `apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt:62-65`，L231补 `apps/android/src/main/java/com/kiyori/data/engines/DeliveryRecovery.kt:68-71` | V28-02 |
| L93 F28-03 | G215 | L244交 `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1340-1344` | V28-03 |
| L94 F28-04 | G216 | L258交 `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:580-582`，L270交 `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1416-1419` | V28-04 |
| L95 F28-05 | G217 | L283交 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:2647-2649`，L295交 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3319-3322` | V28-05 |
| L96 F28-06 | G218 | L308交 `apps/android/src/main/java/com/kiyori/ui/engines/ConversationExecution.kt:488-493`，L323交 `apps/android/src/main/java/com/kiyori/data/engines/ConversationChoiceWriter.kt:196-201` | V28-06 |

> 均为后续在具备 Android、Rust、JNI 及测试输入的开发机串行执行的建议。现有测试须先加入所述场景，模拟协议端仅用脱敏夹具。下列结果本轮均未执行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V28-01 | L166 | 补·放 49/L819 · 筛 类 · W020 | `./gradlew.bat :app:testDebugUnitTest --tests "*MessageProcessingDelegateTest"`，普通最终写失败、朗读失败和重生成争槽 | F28-01，失败无完成通知、无成功空回执，已确认正文不被朗读异常抹去，同 chat 只受理一轮 |
| V28-02 | L167 | 补·放 49/L820 · 筛 类/类 · W029 | `./gradlew.bat :app:testDebugUnitTest --tests "*MessageTargetOwnershipTest" --tests "*RunJournalCrashAndMigrationTest"`，终态后关闭重开同一测试库 | F28-02，首次派发前已绑定唯一主键，核对编辑冲突，PENDING 能进入扫描，可信终稿只交付一次，无证据保留部分，零新增推理 |
| V28-03 | L168 | 补·放 49/L821 · 筛 类/类/类 · W020/W029 | `./gradlew.bat :app:testDebugUnitTest --tests "*ExternalEngineTurnRunnerTest" --tests "*AntigravityProtocolTest" --tests "*TurnStartCorrelatorAndStagedLinkTest"`，两种停止入口，跨 4/5/8 秒边界 | F28-03，旧代不改新轮，未知中断显式待核对，旧 session 关闭一次，不重发 start 或 prompt |
| V28-04 | L169 | 补·放 49/L822 · 筛 类/类 | `./gradlew.bat :app:testDebugUnitTest --tests "*ExternalEngineTurnRunnerTest" --tests "*AntigravityProtocolTest"`，同绑定连续两轮及冷启动 | F28-04，旧用量可标上次，缺报不写本轮指标、不刷新旧时间，明确零有效，累计、上下文和账号额度分离 |
| V28-05 | L170 | 补·放 49/L823 · 筛 类/类/类 | `cargo test -p kiyori_core committed_responses` 后执行 `./gradlew.bat :app:testDebugUnitTest --tests "*OpenAIResponsesCommitBoundaryTest" --tests "*RustResponsesRoomToolIntegrationTest" --tests "*ServerSentEventReaderTest"` | F28-05，重复参数估算与回调增量均为零，错误候选不可见，0/1 起点、4 MiB 边界及坏码点符合原合同 |
| V28-06 | L171 | 补·机 49/L824 · 筛 类/类/类 | `./gradlew.bat :app:testDebugUnitTest --tests "*ConversationChoiceRestoreTest" --tests "*ModelDirectoryIdentityTest" --tests "*AcpTranscriptTest"`，再在隔离测试设备以 `adb shell am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori` 检查空白与历史会话切换 | F28-06，浏览零写入，旧修订和账号失效被拒，跨引擎保留原历史，套餐不走 Hosted，ACP load 不泄入旧事件 |
| V28-07 | L172 | 补·放 49/L825 · 筛 类/类/类/类/类/类/类 · W020/W029 | `./gradlew.bat :app:testDebugUnitTest --tests "*ModelRequestCompilerTest" --tests "*ResponsesRequestSharedParityTest" --tests "*OpenAIProviderAttemptBoundaryTest" --tests "*OpenAIResponsesSubmissionFaultInjectionTest" --tests "*OpenAIResponsesExternalCancellationTest" --tests "*AssistantReplayHistoryProjectionTest" --tests "*EnhancedAIServicePureLogicTest"` | 官方与兼容能力隔离，未知提交仅原 POST，已知 ID 仅同响应续接，EOF 不造成功，末轮无新工具，旧历史闭合与原始审计同时保全 |

<a id="q29"></a>

#### 29 子智能体编队、对话项目/计划模式与完整审计链路体检

[原篇](29_subagent_workspace_plan_and_audit_trail.md) · 第 7 章 L130–136 · 第 8 章起于 L137 · 6 条发现 · 6 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L77 F29-01 | G219 | L154交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:966-968`，L166交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1038-1043` | V29-01 |
| L78 F29-02 | G220 | L181交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:920-924` | V29-02 |
| L79 F29-03 | G221 | L195交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt:150-154`，L209交 `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1447-1451` | V29-03 |
| L80 F29-04 | G222 | L223交 `apps/android/src/main/java/com/kiyori/data/agent/ConversationPlanStore.kt:652-657` | V29-04 |
| L81 F29-05 | G223 | L238交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:1338-1340`，L250交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:1409-1414` | V29-05 |
| L82 F29-06 | G224 | L265交 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:188-189`，L276交 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:580-585` | V29-06 |

> 以下命令仅供获得执行授权、恢复开发输入且完成相应工单后，在源码根目录串行使用。新增测试名见第 5 节。仅运行现有用例不能代替新增断言。设备部分限隔离合成数据，无须实网或真实用户文件。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V29-01 | L143 | 补·放 49/L837 · 筛 类/类/类 · W030 | `./gradlew.bat :app:testDebugUnitTest --tests "*SubagentCoordinatorTest" --tests "*SubagentCoreTest" --tests "*Wave6SubagentHardeningTest"` | F29-01。变更四项偏好后首个直接续聊即采用新值，双入口只准备一次。覆盖两代回执、前后台重叠等待、工具预占与软收尾、权限矩阵、缓存明细和零用量，超过 8 轮仅保留最近 8 次 |
| V29-02 | L144 | 补·放·机 49/L838 · 筛 拟030/类/类 · W030 | `./gradlew.bat :app:testDebugUnitTest --tests "*SubagentAuditDeliveryTest" --tests "*ConversationAuditCompletenessPolicyTest" --tests "*ConversationAuditPayloadStreamingTest"` | F29-02。9 个路径覆盖事件类型和归属。追加失败可见，中断状态后续不丢，取消传播，无额外执行。另以隔离设备合成聊天导出并重开，成功样本正文可读且封印游标等于截止头，校验失败不得发布 |
| V29-03 | L145 | 补·放 49/L839 · 筛 拟030/类 · W030 | `./gradlew.bat :app:testDebugUnitTest --tests "*ConversationBranchSelectionTest" --tests "*ConversationAuditPayloadLifecycleContractTest"` | F29-03。晚修订条件下 A 分支无 B 专属正文，合法修订和父关系闭合，完整分支无遗漏。兄弟链互不影响，异常清理保留源记录和仍被引用的载荷 |
| V29-04 | L146 | 补·放 49/L840 · 筛 类/类 | `./gradlew.bat :app:testDebugUnitTest --tests "*AgentProjectTest" --tests "*NativePlanModeAndChangesTest"` | F29-04。同目标暂停且无显式状态时全完成仍暂停，显式状态胜出，活动目标自动完成，空清单保留与清除分明，失败时目标和任务一起回滚 |
| V29-05 | L147 | 补·放·机 49/L841 · 筛 类/类 | `./gradlew.bat :app:testDebugUnitTest --tests "*NativePlanModeAndChangesTest" --tests "*ConversationDetailsTest"` | F29-05。分别在保存中、提交后、等待启动回执时移除并重建卡片。无永久忙碌、无自动重发、无跨会话写入。设备补看主界面和悬浮窗、五页签及成员只读预览 |
| V29-06 | L148 | 补·放·机 49/L842 · 筛 核/类 | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceRevertSelectionTest" --tests "*WorkspaceChangesParserTest"` | F29-06。两组合成工作区含相同相对路径。确认前切换绑定、环境或模式，旧选择失效，模拟撤销器零调用，同绑定正常确认一次。设备复核切换是否保留组合，禁止对实际文件执行撤销 |

<a id="q30"></a>

#### 30 共享浏览器、WebView 安全与生命周期、下载器与广告拦截审计

[原篇](30_browser_webview_downloader_and_adblock_audit.md) · 第 7 章 L129–135 · 第 8 章起于 L136 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L81 F30-01 | G225 | L155交 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3469-3473`，L169同 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:4392-4395` | 按全节核 |
| L82 F30-02 | G226 | L182同 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:1703-1706`，L195交 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2509-2513` | 按全节核 |
| L83 F30-03 | G227 | L209交 `apps/android/src/main/java/com/kiyori/platform/util/WebViewRenderProcessSupport.kt:32-36`，L223交 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:911-916` | 按全节核 |
| L84 F30-04 | G228 | L238交 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3790-3792`，L250同 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3914-3917` | 按全节核 |
| L85 F30-05 | G229 | L263交 `apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:142-145` | 按全节核 |
| L86 F30-06 | G230 | L276同 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3673-3677` | 按全节核 |
| L87 F30-07 | G231 | L290交 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:125-130`，L305交 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:147-150` | 按全节核 |

> 均未执行。命令供具备原构建输入的后续开发环境串行使用。拟建套件须先随对应工单实现。设备步骤只用隔离调试实例、合成页面与本地测试数据。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V30-01 | L142 | 拟·放 49/L854 · 筛 拟060 · W060 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserViewOwnershipTest"`（拟建），挂起规则准备后关闭、换页、切修订、同 ID 新建 | 旧实例零日志及脚本写入，在世后台标签仍能应用最新规则，执行失败不写 applied。 |
| V30-02 | L143 | 拟·放 49/L855 · 筛 拟032/类 · W032 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserDownloadPublicationTest" --tests "*BrowserDownloadRuntimePolicyTest"`（首套拟建），覆盖单片、多片、SAF、HLS 及未启动取消 | 停止先行无成品，提交先行无假取消，每代一次结算。并行任务不受影响，删除范围不变。 |
| V30-03 | L144 | 拟·放 49/L856 · 筛 拟060 · W060 | `.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspacePreviewLifetimeTest"`（拟建），切换预览、模拟渲染退出与选择器迟到 | 三类预览只绑定自身 handler，回调至多一次，旧按钮和 update 不再接触退役实例。 |
| V30-04 | L145 | 拟·放 49/L857 · 筛 拟002/拟060 · W002 | `.\gradlew.bat :app:testDebugUnitTest --tests "*TokenPopupLifetimeTest" --tests "*BrowserViewOwnershipTest"`（拟建），两种弹窗及创建失败逐步检查 | 临时视图恰释放一次，计时及挂接无遗留，父标签原转发语义和普通、无痕隔离不变。 |
| V30-05 | L146 | 补·放 49/L858 · 筛 类/类 · W032 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserDownloadTransportTest" --tests "*BrowserDownloadM3u8RuntimeTest"`，本地夹具含验证器变更、缺回显、短片、重复范围与中断 | 变更不拼旧片，缺回显仍查区间与总长，短片无成包，组取消可收敛。保留过滤后原偏移与初始化上下文。 |
| V30-06 | L147 | 补·放 49/L859 · 筛 类/类/类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserAdBlockPolicyTest" --tests "*BrowserAdBlockStartupContractTest" --tests "*BrowserAdBlockCompiledCacheTest"`，补同内容更新与旧缓存样本 | 主框架不拦截，例外规则保持，一致内容不推进修订，失效缓存由权威规则恢复。 |
| V30-07 | L148 | 现·包·机 49/L860 · W060 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，在预装测试版本的设备用 `adb shell dumpsys webviewupdate` 记录 provider，并走多标签、宿主移交、本地与远程切换、受控退出回调 | 活动视图唯一，最后无痕页才退役 Profile，失效页有明确提示且不自动重放。按角色验证桥来源、框架和访问开关，打包与阅读独立验收。 |
| V30-08 | L149 | 场·机·测 49/L861 · W060 | `adb shell dumpsys meminfo com.kiyori`，在空闲、动态替换节点、连续开闭 30 轮后取聚合值，另用调试夹具记录渲染器 DOM 持有数 | 比较相同存活节点规模，移除节点不随轮次累积，回插和网页自改样式正确。主进程内存不能单独证明渲染器释放，缺渲染证据保持待验。 |

<a id="q31"></a>

#### 31 播放器、小窗、音乐、剪辑与图片编辑工作台边缘态审计

[原篇](31_media_player_music_editor_and_studio_audit.md) · 第 7 章 L169–174 · 第 8 章起于 L175 · 10 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L76 F31-01 | G232 | L196同 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1313-1317`，L210补 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt:229-232` | 按全节核 |
| L77 F31-02 | G233 | L223同 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:874-878`，L237同 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1070-1074` | 按全节核 |
| L78 F31-03 | G234 | L251交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:302-307`，L266同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:378-382` | 按全节核 |
| L79 F31-04 | G235 | L280交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2379-2383`，L294同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2390-2394` | 按全节核 |
| L80 F31-05 | G236 | L308交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:277-280` | 按全节核 |
| L81 F31-06 | G237 | L321交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt:529-534`，L336补 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioModels.kt:755-759` | 按全节核 |
| L82 F31-07 | G238 | L350同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:1693-1698` | 按全节核 |
| L83 F31-08 | G239 | L365交 `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt:249-254` | 按全节核 |
| L84 F31-09 | G240 | L380交 `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderPlan.kt:180-184`，L394补 `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderEngine.kt:1055-1060` | 按全节核 |
| L85 F31-10 | G241 | L409交 `apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:37-41`，L423同 `apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:142-146` | 按全节核 |

> 下列十个验证单元均未执行。后续在具备完整本地输入且获准验证的源码根运行，先补上述定向用例。涉及设备时串行执行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，核对测试包摘要与基线，在专用设备使用合成媒体和可丢弃副本。设备证据仅保存脱敏代际、计数和量测值。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V31-01 | L181 | 补·机 49/L873 · 筛 类 · W042 | `./gradlew.bat :app:testDebugUnitTest --tests "*PlayerSurfaceLeasePolicyTest"`，真机延迟浮窗 attach ACK、恢复全屏、换 token、销毁、断连 | 旧命令始终可结算，未确认时无新启动，完成后恢复只产生一次启动请求，零双挂载 |
| V31-02 | L182 | 补·机 49/L874 · 筛 类/类 · W042 | `./gradlew.bat :app:testDebugUnitTest --tests "*MusicPlaybackPolicyTest" --tests "*MusicSystemProjectionTest"`，设备交错 A 在 90 秒、B 请求 0 秒、视频接管、丢焦、手动恢复及听视频返回 | B 保存起点仍为 0，A 未复播，拒焦无声，手动授权后才播放，临时视频不写音乐快照 |
| V31-03 | L183 | 补·放 49/L875 · 筛 类 · W034 | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaStudioWorkspaceAndToolsTest"`，同步四项、纯异步、混排、错误 ID、同工程改速、字幕替换与换工程 | 成功仅一次撤销，失败及冲突零额外修改，保留人工结果，已执行数等于实际，回执属于原工程 |
| V31-04 | L184 | 补·放 49/L876 · 筛 类 · W034/W044 | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaStudioWorkspaceAndToolsTest"`，对 UI 与工具分别挂起首次调度，另以 SRT 和视频阻塞移动前后 | 每个任务恰一终态、等待者结束、可再启动。取消胜出无成品，移动胜出保留并报告真实路径，旧代不影响新代 |
| V31-05 | L185 | 补·机 49/L877 · 筛 拟044/类 · W044 | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaPublicationTest" --tests "*MediaProjectCompilerTest"`，设备覆盖 MP4、GIF、纯音频、SRT、异常探测、磁盘不足、已有同名文件 | 有效媒体流符合规格，探测失败不发布，SRT 独立成功；无误删、无静默普通移动，清理失败可诊断 |
| V31-06 | L186 | 补·机·测 49/L878 · 筛 类 | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaProjectCompilerTest"`，10、100、500 段曲线与转场工程；真机同设备各三轮 `adb shell dumpsys gfxinfo com.kiyori framestats` 并采 Perfetto | 相同快照完整求值一次，帧与导出参照一致。对照分配、P95 帧时、掉帧率和历史内存，无新增退化再合入 |
| V31-07 | L187 | 补·放 49/L879 · 筛 类 · W035 | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageEditorDeepRegressionTest"`，等待 r+1 确认落盘再丢弃，重建后再次编辑丢弃，另测真正新建 | 已有草稿内容回到被确认的基线且修订单调，来源未知时不删主备，新建仅删本会话，失败不离场 |
| V31-08 | L188 | 补·放 49/L880 · 筛 类/类 · W035 | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageDraftStoreAndFaultTest" --tests "*ImageEditorDeepRegressionTest"`，同根双实例错序、同修订高代际、删除后迟到写 | A 已提交内容不被旧 B 覆盖，同会话高代际记账可写，墓碑有效，冲突可见，活跃素材仍可读 |
| V31-09 | L189 | 补·机·测 49/L881 · 筛 类 · W057 | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageRenderEnginePixelTest"`，设备以 12MP 实色、模糊半径 64、拼图及区域解码运行，分阶段采 `adb shell dumpsys meminfo com.kiyori` 与分配轨迹 | 估算覆盖各阶段同时存活载荷，超预算在分配前显式拒绝；像素对照无接缝，退出后无持续增长。区分 Java、原生和图形内存 |
| V31-10 | L190 | 补·机·测·限 49/L882 · 筛 类/类 | `./gradlew.bat :app:testDebugUnitTest --tests "*RealSrModelsTest" --tests "*ImageRenderEnginePixelTest"`，用已安装本地模型测试两实例、4 倍超限、透明渐变及取消，`adb shell dumpsys meminfo com.kiyori` 并单独采子进程 | 超限底图零源解码，冲突不并行拆分，透明 PNG 尺寸正确，Alpha 对同网格双线性参照误差预设不超过 1 个 8 位灰阶，纯透明与不透明端点正确，取消后子进程、锁、素材租约和临时文件均完成清理 |

<a id="q32"></a>

#### 32 文件管理、文档工作台、题库、天气、语音与性能监控审计

[原篇](32_files_docs_qbank_weather_stt_perfmon_audit.md) · 第 7 章 L153–162 · 第 8 章起于 L163 · 11 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L74 F32-01 | G242 | L185交 `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:328-330`，L197交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NoReplaceCreateTool.kt:28-31` | 按全节核 |
| L75 F32-02 | G243 | L210交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:45-48` | 按全节核 |
| L76 F32-03 | G244 | L223交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:705-708`，L236交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:731-734`，L249同 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:959-963` | 按全节核 |
| L77 F32-04 | G245 | L263交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelTypesetting.kt:148-150` | 按全节核 |
| L78 F32-05 | G246 | L275交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:879-882`，L288交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:908-911`，L301交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt:88-90` | 按全节核 |
| L79 F32-06 | G247 | L313交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:991-996`，L328交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1045-1050` | 按全节核 |
| L80 F32-07 | G248 | L343交 `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:62-65`，L356同 `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:648-651` | 按全节核 |
| L81 F32-08 | G249 | L369同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:794-797`，L382交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:201-204` | 按全节核 |
| L82 F32-09 | G250 | L395同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:161-164`，L408交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:102-106` | 按全节核 |
| L83 F32-10 | G251 | L422交 `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:261-265`，L436同 `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:306-310` | 按全节核 |
| L84 F32-11 | G252 | L450同 `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:332-335`，L463交 `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:311-313` | 按全节核 |

> 仅供后续获准环境在源码根目录串行执行。以下命令均未运行。测试扩展随第 5 节工单提交，使用合成资料、离线替身或隔离测试设备，禁止复用个人数据。性能跟踪只采调度与帧统计，同机同输入同间隔重复记录中位和 P95，未建立基线前不承诺收益。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V32-01 | L169 | 补·机 49/L894 · 筛 类/类/类 | `./gradlew.bat :app:testDebugUnitTest --tests "*FileManagerStorageManagementTest" --tests "*FileManagerArchivePaneTest" --tests "*FileManagerTransferPolicyTest"`。另在隔离设备经应用图标进入文件管理，交换窗格、撤销 SAF、切本地与远程 Linux | A。归档、回收、SAF 无误写，失权有说明。Linux 仅本地普通路径可映射，状态不串栏。 |
| V32-02 | L170 | 补·放 49/L895 · 筛 类 · W033 | `./gradlew.bat :app:testDebugUnitTest --tests "*LocalFileRecycleBinTest"`，移动后注入读取异常，再模拟恢复冲突 | B。探测未知保留原路径记录及内容，已有目标不覆盖，不触发永久删除。 |
| V32-03 | L171 | 补·机·限 49/L896 · 筛 类 · W053 | `./gradlew.bat :app:testDebugUnitTest --tests "*DocumentWorkspaceTest"`，补齐旧 close 交错，另在具备受保护输入的设备轮换 DOCX、XLSX、PPTX 与文本 | D。关闭完成前不解锁，失败保副本，取消后不把 CLOSED 显示为活动可编辑，始终单引擎。 |
| V32-04 | L172 | 补·机·测 49/L897 · 筛 类 | `./gradlew.bat :app:testDebugUnitTest --tests "*DocumentNovelTypesettingTest"`，设备重复窄屏改字号和翻页，`adb shell dumpsys gfxinfo com.kiyori framestats` | J。偏移与段界不漂移，记录 measure 次数、帧分布与内存，优化无收益或尾延迟恶化则不合入。 |
| V32-05 | L173 | 补·放 49/L898 · 筛 类 · W027 | `./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"`，合成同题跨会话、不同位置与讲题参考交集 | E。工具 JSON 及模型替身输入均按当前活动范围保护，交卷后依原规则释放，旧卷快照不改写。 |
| V32-06 | L174 | 补·放·测 49/L899 · 筛 拟027/类 · W027 | `./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankSearchGenerationTest" --tests "*QuestionBankCoreAndToolsTest"`，分档合成大库，FTS5、FTS4、短词、混合模式和输入法重提 | F。迟到请求不写结果、错误或忙态。记录锁等待、候选数、峰值堆及取消到退出时间，结果顺序符合当前模式。 |
| V32-07 | L175 | 补·放 49/L900 · 筛 类/类 · W037 | `./gradlew.bat :app:testDebugUnitTest --tests "*WeatherNetworkRegressionTest" --tests "*WeatherCachePolicyTest"`，仅模拟服务，切换配置、来源、城市及定位缺测 | G。无混代、无跨源错误复用，拒绝非法主机和跳转。四级位置、六级名称次序符合代码，已配和风失败不隐式转免费。 |
| V32-08 | L176 | 补·放 49/L901 · 筛 类 · W047 | `./gradlew.bat :app:testDebugUnitTest --tests "*SpeechToTextBackConfirmationTest"`，延迟授权、同 ID 编辑、离场和重新进入 | H。配置已变或旧回执均零启动，稳定输入仅启动一次，凭据不进入保存状态。 |
| V32-09 | L177 | 补·机 49/L902 · 筛 类 | `./gradlew.bat :app:testDebugUnitTest --tests "*SpeechToTextViewModelTest"`，流式尾帧与取消交错，另在隔离设备验证麦克风被占用与返回 | C。取消至 IDLE 无识别态回跳，失败及取消正文不变，自然完成追加一次，可再次取得麦克风。 |
| V32-10 | L178 | 补·机 49/L903 · 筛 类 · W061 | `./gradlew.bat :app:testDebugUnitTest --tests "*PerformanceMonitorLifecycleTest"`，模拟 3,600 点、同步或改名失败，`adb shell dumpsys activity services com.kiyori` 核对设备租约 | I。失败保留中断提示及可用原件，成功才报保存，撤悬浮不影响记录，无租约时服务退出且无采样。 |
| V32-11 | L179 | 场·机·测 49/L904 · W061 | `adb shell perfetto -o /data/misc/perfetto-traces/kiyori32.pftrace -t 30s sched freq gfx view`，同机对比空闲、预览、记录、悬浮和暂停，另用 `adb shell dumpsys meminfo com.kiyori` | I。窗口满 180 点后对比调度、分配、相邻时间戳偏差与 P95，结果等价，暂停不补点，主线程开销不回退。 |

<a id="q33"></a>

#### 33 账号中心、权益门禁、AI 控屏与番剧/哔哩哔哩模块审计

[原篇](33_accounts_entitlements_screen_control_anime_audit.md) · 第 7 章 L127–136 · 第 8 章起于 L137 · 9 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L68 F33-01 | G253 | L158交 `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:342-346` | 按全节核 |
| L69 F33-02 | G254 | L172交 `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliLoginController.kt:78-82` | 按全节核 |
| L70 F33-03 | G255 | L186交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:117-120`，L199交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:138-141` | 按全节核 |
| L71 F33-04 | G256 | L212交 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:215-218`，L225同 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:907-910` | 按全节核 |
| L72 F33-05 | G257 | L238交 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:1117-1120`，L251交 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt:939-944` | 按全节核 |
| L73 F33-06 | G258 | L266交 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:294-297`，L279交 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:782-785`，L292交 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt:420-423` | 按全节核 |
| L74 F33-07 | G259 | L305同 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:226-229` | 按全节核 |
| L75 F33-08 | G260 | L318交 `apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiApi.kt:157-160`，L331交 `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApi.kt:91-93` | 按全节核 |
| L76 F33-09 | G261 | L343交 `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:509-512` | 按全节核 |

> 下列命令均为建议，需在具备授权和完整本地输入的源码根目录串行执行。带“拟建”测试须先随对应工单落地。JVM 只使用本地替身；设备项用已经隔离的测试机、合成数据和本地夹具，禁止连接生产账号及真实第三方站点。设备命令只定位或启动采样，仍须完成同行操作与判据。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V33-01 | L143 | 拟·放 49/L918 · 筛 拟004/类/类 · W004 | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriAccountTransitionTest" --tests "*KiyoriTicketVerifierTest" --tests "*KiyoriEntitlementCatalogTest"` | C 拟建转换测试。清除异常不报成功，重读结果可辨；跨截止网络失败不显示有效，未到期正常。有效模块现行准入策略不变。 |
| V33-02 | L144 | 现·放 49/L919 · 筛 类/类/类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*GitHubAccountSessionTest" --tests "*BilibiliAccountTest" --tests "*AnimeBangumiAccountTest"` | 原三类身份夹具。迟到提交不能恢复旧账号，保存失败保留原记录，网络失败不伪造连接。 |
| V33-03 | L145 | 补·放 49/L920 · 筛 类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BilibiliLoginControllerTest"` | A 扩展夹具。截止前不足 3 秒、等待后到点和后台恢复三组不再发过期请求，旧结果不提交。 |
| V33-04 | L146 | 补·放 49/L921 · 筛 类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*NativeScreenControlPluginTest"` | B 扩展夹具。启动慢读、取消、连续相反写入后，菜单与提示跟随已确认偏好，四项工具契约不变。 |
| V33-05 | L147 | 补·放 49/L922 · 筛 类/类/类 · W062 | `.\gradlew.bat :app:testDebugUnitTest --tests "*VirtualDisplayRegistryAndResolverTest" --tests "*PhoneAutomationCoordinatorTest" --tests "*ScreenControlHardeningRegressionTest"` | D 扩展夹具。299,999 ms 不回收，300,000 ms 仅收起空闲可认领；释放未确认不补位，旧 epoch 不可提交，任务租约最终释放。 |
| V33-06 | L148 | 场·机 49/L923 · W062 | `adb shell dumpsys display` | Android 12+ 具备 IME 协商能力的隔离设备，仅核对合成显示数量。三屏满额、撤销、保持、收起后持续唤醒跨下一轮扫描、模拟释放未确认再恢复；对照登记与实体数量，核对键盘恢复或标明失败且禁止复用。禁止保存完整转储。 |
| V33-07 | L149 | 拟·放 49/L924 · 筛 拟063/类 · W063 | `.\gradlew.bat :app:testDebugUnitTest --tests "*AnimeChallengeResumeTest" --tests "*AnimeRuleEngineTest"` | E 拟建续办测试。两个页面的搜索只更新搜索、选集只更新线路，旧代和普通拒绝不恢复；超限明确失败，合法历史规则输出一致。 |
| V33-08 | L150 | 补·放 49/L925 · 筛 类/类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BangumiTest" --tests "*BilibiliAccountApiTest"` | F 扩展夹具。明确等待期间不重复发包，其他服务不受影响，期满无自动重试，手动重试同页，错误无明文。 |
| V33-09 | L151 | 现·包·机 49/L926 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 完整本地输入就绪后核对 `build/android/app/outputs/apk/debug/app-debug.apk`，确认编译及受保护标识不变。另在隔离机用合成账号重复退出失败与冷启动，确认无误报；构建成功不代替设备检查。 |
| V33-10 | L152 | 场·机·测 49/L927 | `adb shell dumpsys gfxinfo com.kiyori framestats` | 设备离线加载普通及预算边界的获准规则夹具，分别测单来源、12 来源、验证回调与取消。结合本地采样器检查主线程无正文解码或动态匹配，记录匹配耗时分位数、取消后占用和帧时，不以帧统计单独证明计算上界。 |

<a id="q34"></a>

#### 34 空安全崩溃隐患、日期 Locale 与单调时钟陷阱全仓审计（增量深挖）

[原篇](34_null_safety_exceptions_and_date_locale_audit.md) · 第 7 章 L5131–5136 · 第 8 章起于 L5137 · 9 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L5058 F34-01 | G262 | L5157交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:310-313` | 按全节核 |
| L5059 F34-02 | G263 | L5170交 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:271-272` | 按全节核 |
| L5060 F34-03 | G264 | L5181交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:895-898` | 按全节核 |
| L5061 F34-04 | G265 | L5194交 `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt:74-79` | 按全节核 |
| L5062 F34-05 | G266 | L5209交 `libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt:331-335` | 按全节核 |
| L5063 F34-06 | G267 | L5223交 `libraries/reader/app/src/main/java/io/legado/app/ui/association/FileAssociationActivity.kt:249-252`，L5236同 `libraries/reader/app/src/main/java/io/legado/app/ui/association/FileAssociationActivity.kt:266-268` | 按全节核 |
| L5064 F34-07 | G268 | L5248交 `apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt:99-103` | 按全节核 |
| L5065 F34-08 | G269 | L5262交 `libraries/reader/app/src/main/java/io/legado/app/model/Debug.kt:70-72` | 按全节核 |
| L5066 F34-09 | G270 | L5274同 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/files/ProjectFileManager.kt:336-336`，L5284交 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/files/ProjectFileManager.kt:371-371` | 按全节核 |

> 以下均为未来开发环境的建议命令，需先按工单补齐定向用例并备齐受保护输入。模块见 `settings.gradle.kts:43–57`。仅执行过滤命令不代表设备、生成适配或跨进程验收通过，须确认实际发现并执行了用例。本轮未执行任何一项。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V34-01 | L5143 | 补·放·机 49/L939 · 筛 核 · W036 | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkflowSpecificTimeContractTest"` | 四种旧格式在中、英、阿拉伯和泰语环境读写往返。无效日期、尾随内容、夏令时歧义失败可见。旧排程不被非法更新取消，未启用和调度拒绝分开。隔离设备复核重启前后的目标瞬间及实际 WorkManager 受理 |
| V34-02 | L5144 | 补·放 49/L940 · 筛 核 · W022 | `./gradlew.bat :app:testDebugUnitTest --tests "*MaintenanceLeaseClockTest"` | 写租约跨调时 ±120 秒，5 秒单调预算后仍占用则不进 block。排空、中断、恢复未完成、成功锁至重启逐项验收，单独核对多进程写屏障及旧日志可读 |
| V34-03 | L5145 | 补·放·机·测 49/L941 · 筛 核 · W011 | `./gradlew.bat :app:testDebugUnitTest --tests "*MihomoReadinessClockTest"` | 假进程与本地探针覆盖控制器、TUN、主动退出、休眠、前后调钟。12 秒后不再发起新轮询，超时只清理当前代一次，无静默直连。设备另量单探针开销 |
| V34-04 | L5146 | 补·放 49/L942 · 筛 核 · W025 | `./gradlew.bat :reader:testDebugUnitTest --tests "*ImportBookshelfShapeTest"` | 测混合类型、空对象、null 项、重复项、空作者、取消和后续服务失败。非法形状在首次写入前失败，合法写入后发生的失败能区分部分完成，加载态释放，无重复导入 |
| V34-05 | L5147 | 补·放 49/L943 · 筛 核 · W025 | `./gradlew.bat :reader:testDebugUnitTest --tests "*LegacySourceParsingTest"` | 合成旧书源覆盖无等号、空段、多段、JS、POST、合法字符集，标准格式优先。普通导入与恢复同判，坏旧源不触发提前写库，原件不变 |
| V34-06 | L5148 | 补·放·机 49/L944 · 筛 核 | `./gradlew.bat :reader:testDebugUnitTest --tests "*FileAssociationFailureTest"` | 文档提供方夹具覆盖失效目录、空流、缺列、无效下载 ID、写入中断和取消。仅目录失效保留重选，不误入库。隔离设备复核 SAF 授权撤销 |
| V34-07 | L5149 | 补·放 49/L945 · 筛 类 | `./gradlew.bat :app:testDebugUnitTest --tests "*DoubaoAsrClientTest"` | 扩展既有 `apps/android/src/test/java/com/kiyori/runtime/api/speech/DoubaoAsrClientTest.kt:28` 的 fixture。覆盖 TTL 前、等于、超过 1 ms、墙钟回拨、换凭据及实例重建，登录过期不改游客，无外网和凭据输出 |
| V34-08 | L5150 | 补·放 49/L946 · 筛 核 | `./gradlew.bat :reader:testDebugUnitTest --tests "*ReaderDebugElapsedTest"` | 同一事件的前缀与 elapsedMillis 一致。UTC、UTC+05:30、超过 60 分钟、回拨、会话更换均不漂移。绝对时间仍能排序和展示 |
| V34-09 | L5151 | 补·放 49/L947 · 筛 核 | `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*ProjectFileTimeTest"` | 先核对生成输入及来源锁，再以屏障并发调用 UI 和工具对应格式化路径，与各自独立实例逐条比对。变更 Locale、时区后无过期缓存，独立壳与宿主包边界不变 |

<a id="q35"></a>

#### 35 Android 安全边界、组件暴露、TLS/PendingIntent 与裸日志审计（增量深挖）

[原篇](35_security_components_crypto_and_log_redaction.md) · 第 7 章 L150–156 · 第 8 章起于 L157 · 8 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L105 F35-01 | G271 | L176交 `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:91-93` | 按全节核 |
| L106 F35-02 | G272 | L188交 `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:334-336` | 按全节核 |
| L107 F35-03 | G273 | L200交 `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java:129-134`，L215交 `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt:324-328` | 按全节核 |
| L108 F35-04 | G274 | L229交 `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:129-134` | 按全节核 |
| L109 F35-05 | G275 | L244交 `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainIntentDecoder.kt:266-270` | 按全节核 |
| L110 F35-06 | G276 | L258交 `apps/android/build.gradle.kts:1371-1376` | 按全节核 |
| L111 F35-07 | G277 | L273交 `apps/android/src/main/res/xml/network_security_config.xml:4-7` | 按全节核 |
| L112 F35-08 | G278 | L286交 `apps/android/build.gradle.kts:595-599`，L300交 `libraries/webtoapp/shell/build.gradle.kts:84-87` | 按全节核 |

> 以下命令均未执行。仅供获授权开发环境在相应工单与测试落地、构建输入就绪后串行运行。所有样本为隔离合成夹具，禁读个人日志和签名私料，禁止访问外部服务。以提交、产物摘要、变体与脱敏结果关联证据。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V35-01 | L163 | 补·放·机 49/L961 · 筛 拟007 · W007 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTransportPolicyTest" --no-daemon` | 本地隔离传输夹具中受信且匹配的连接成功，链或主机不匹配明确失败，三个客户端策略一致，原代理路由不变。Cronet 设备分支另在受控设备核验 |
| V35-02 | L164 | 补·放 49/L962 · 筛 拟010 · W002/W010 | `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentLogContractTest" --no-daemon` | 合成 SAF 查询、打开、重命名保留原结果；两路捕获不含标识、显示名与异常标记 |
| V35-03 | L165 | 拟·放 49/L963 · W002/W010 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_log_payload_policy` | 规则正负例通过；隔离环境另用合成书籍、模型配置核对返回值与解析结果一致，系统输出替身与标准流无标记，不能只凭规则通过结项 |
| V35-04 | L166 | 补·机 49/L964 · 筛 核 | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderPendingIntentTest" --no-daemon` | API 26、31、34 以上覆盖普通、更新与必要填充动作，通知内容和控制目标正确，普通操作不可变；受控设备核对朗读、缓存、音视频通知返回 |
| V35-05 | L167 | 补·机 49/L965 · 筛 类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriMainIntentDecoderTest" --no-daemon` | 旧版与 33+ 单项、列表、文字、OAuth 和本地 HTML 合同保持，类型错误无副作用，分享日志无 URI。阅读私有转交与图片输出按原授权另验 |
| V35-06 | L168 | 拟·包 49/L966 | `.\gradlew.bat :app:verifySingleDebugLauncher --no-daemon`，逐包 `apkanalyzer manifest print <apk>`，另跑 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_component_contract` | debug、clone、nightly、release、辅助 APK、shell 与样例生成包分别对账。终端及 AAR 增量逐项可解释；TTS 设置可打开、阅读权限保持、非预期调试入口为零 |
| V35-07 | L169 | 拟·包·放 49/L967 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_network_policy`，逐包 `apkanalyzer manifest print <apk>` | 回查最终 XML 和资源引用，在离线夹具对比固定服务、环回、用户来源。无未备案明文例外或调试锚混入，已有兼容场景可用 |
| V35-08 | L170 | 拟·包·限 49/L968 · 筛 类 | `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*WebToAppSigningMigrationTest" --no-daemon`，隔离产物逐包 `apksigner verify --verbose <apk>`，另跑 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_signing_roles` | 逐包签名有效且配对关系另获证明，模板和用户导出分账。合成旧身份可连续升级，迁移失败明确终止。缺真实对应变体则保留待验 |

<a id="q36"></a>

#### 36 7 语种真·国际化闭环与全仓硬编码中文抽取方案

[原篇](36_i18n_hardcoded_strings_and_locale_parity.md) · 第 7 章 L654–660 · 第 8 章起于 L661 · 8 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L606 F36-01 | G279 | L680交 `apps/android/src/main/res/values/strings_onboarding_redesign.xml:119-122` | 按全节核 |
| L607 F36-02 | G280 | L693交 `apps/android/src/main/res/values/strings_subagent.xml:116-116`，L703补 `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:445-449` | 按全节核 |
| L608 F36-03 | G281 | L717交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:259-261`，L729交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:268-270` | 按全节核 |
| L609 F36-04 | G282 | L741交 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:918-923`，L756交 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:927-931` | 按全节核 |
| L610 F36-05 | G283 | L770交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt:511-513`，L782交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt:1010-1014` | 按全节核 |
| L611 F36-06 | G284 | L796交 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationPickers.kt:54-57` | 按全节核 |
| L612 F36-07 | G285 | L809交 `apps/android/src/main/res/values-en/strings.xml:203-205` | 按全节核 |
| L613 F36-08 | G286 | L821交 `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:434-438`，L835交 `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:439-442` | 按全节核 |

> 以下 8 项全部未执行。命令在具备原工程输入的产品仓环境按需串行运行。新检查与新测试在对应 PR 落地后才可调用。所有设备步骤用受控样本，避开实际授权、删除、真实构建取消与对外分享。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V36-01 | L667 | 补·放 49/L980 · 筛 拟087/类 · W087 | `./gradlew.bat :app:testDebugUnitTest --tests "*OnboardingLocaleContractTest" --tests "*KiyoriStartupExperienceSurfaceTest"` | 七语 115 键逐一覆盖，六组共 690 单元新增；未选、选中、授权中、继续、停止、回顾语义正确，协议正文与同意版本未动 |
| V36-02 | L668 | 补·放 49/L981 · 筛 拟087/类 · W087 | `./gradlew.bat :app:testDebugUnitTest --tests "*LocaleCoverageTest" --tests "*KiyoriApplicationSettingsLocalizationTest"` | 合并目录后每语可核算，增量 757 键逐项有译文或审批记录，G06 独立跟踪，pt 513 个补项不回退，旧别名不丢失 |
| V36-03 | L669 | 现·包·机 49/L982 · W087 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，再在专用设备 `adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori` | 核实 Debug APK，安装在隔离测试设备后逐语切换，题库暂停与清除可区分，剪辑时间码与画板数值一致，重建后活动状态不变 |
| V36-04 | L670 | 补·放 49/L983 · 筛 拟075 · W075 | `./gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest --tests "*WorkshopCopyTest"` | 核对生成目录只有一个替换页，原标签 ms/id/in 与 pt-BR 映射可追溯。构建离开弹窗两动作分别只触发假回调一次，独立壳无宿主依赖 |
| V36-05 | L671 | 补·放 49/L984 · 筛 类/拟087 · W087 | `./gradlew.bat :reader:testDebugUnitTest --tests "*EmbeddedReaderLocaleTest" --tests "*BookExportCopyTest"` | 检查七语、系统、zh-HK 与 zh-TW，导出筛选和插图译文随阅读 Context 更新，导出表达式、文件名规则、应用语言不变 |
| V36-06 | L672 | 补·放 49/L985 · 筛 类/核 | `./gradlew.bat :nightmare:prepareNightmare :nightmare:testDebugUnitTest --tests "*NightmareLocaleTest" --tests "*PickerLocaleContractTest"` | 核实前缀、支持键剔除与俄语数量适配，生成模块和宿主设置相反时空态、忙碌、数量均用模块语言，模型名称不变 |
| V36-07 | L673 | 补·放 49/L986 · 筛 核 | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkflowCountCopyTest"`，再 `./gradlew.bat :app:lintDebug`，`python -B -m unittest discover -s tools/localization -p test_locale_contract.py` | 基线遮蔽项由独立测试覆盖。真实数量、步骤编号、双计数分类正确，合法重排通过，删参、类型交换、错误复用、空扫描和过期豁免均能被拦截 |
| V36-08 | L674 | 场·机 49/L987 · W075/W087 | `adb shell wm size`、`adb shell wm density`、`adb shell settings get system font_scale`，在测试设备调整窗口和字号后 `adb exec-out screencap -p > workflow-locale.png` | 记录实际窗口 dp，280/320/360dp × 1.0/1.3/2.0 倍 × 七语，重点 es、pt-BR、ms，部分选中时计数与双按钮完整且顺序正确，首启和导入动作无裁切、目标至少 48dp，TalkBack 名称完整。截图仅留本地，恢复设备设置 |

<a id="q37"></a>

#### 37 apps/android/lint-baseline.xml 全量告警分级清零路线

[原篇](37_lint_baseline_702_triage_and_burn_down.md) · 第 7 章 L196–203 · 第 8 章起于 L204 · 9 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L110 F37-01 | G287 | L225交 `.github/workflows/pr-check.yml:113-115`，L237补 `ci/script/normalize_lint_baseline.py:129-134` | 按全节核 |
| L111 F37-02 | G288 | L252交 `ci/script/normalize_lint_baseline.py:30-34`，L266交 `apps/android/lint-baseline.xml:4903-4905` | 按全节核 |
| L112 F37-03 | G289 | L278交 `apps/android/src/main/res/xml/network_security_config.xml:4-7`，L291交 `apps/android/src/main/AndroidManifest.xml:626-630` | 按全节核 |
| L113 F37-04 | G290 | L305交 `apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:40-43`，L318交 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:52-54` | 按全节核 |
| L114 F37-05 | G291 | L330交 `libraries/nightmare/lint.xml:7-7`，L340交 `ci/script/check_localizations.py:17-18` | 按全节核 |
| L115 F37-06 | G292 | L351交 `tools/compose_dsl/templates/ToolPkgComposeDslGeneratedRenderers.kt.tpl:126-129`，L364交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelectorComponents.kt:150-153` | 按全节核 |
| L116 F37-07 | G293 | L377交 `apps/android/src/main/res/values-en/strings.xml:23-23`，L387交 `apps/android/src/main/res/values-pt-rBR/strings.xml:3977-3977` | 按全节核 |
| L117 F37-08 | G294 | L397交 `apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:78-80`，L409交 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:235-238` | 按全节核 |
| L118 F37-09 | G295 | L422交 `apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt:681-684`，L435交 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:312-315` | 按全节核 |

> 以下均为后续获准开发环境中的建议，工作目录为产品根，命令按 Windows PowerShell 书写。使用隔离工作区、受控测试数据和独立临时报告。新测试与检查器须先实现，所有设备项仍需人工或仪器验收，命令本身仅是入口。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V37-01 | L210 | 现 49/L1001 · W015 | `.\.venv\Scripts\python.exe -B ci/script/normalize_lint_baseline.py --check`，再运行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_normalize_lint_baseline` | 摘要、路径与重复计数通过，基准输入只读，新问题未写入。补充同摘要文件同步改动、零块、乱序和多位置夹具 |
| V37-02 | L211 | 现 49/L1002 · W015 | `.\gradlew.bat :app:updateLintBaseline "-Pkiyori.lintBaseline=../../build/android/app/lint-baseline-current.xml" --no-daemon --console=plain`，再运行 `.\.venv\Scripts\python.exe -B ci/script/normalize_lint_baseline.py --prune-against build/android/app/lint-baseline-current.xml --output build/android/app/lint-intersection-review.xml` | 仅生成临时文件，锁定覆盖与版本。以冻结基线取交集时 retained + stale = 702，retained + current-only = 临时总数。五条缺路径、聊天迁移、两处接收器逐项复审。严禁把快照复制回仓 |
| V37-03 | L212 | 拟·放 49/L1003 · W015 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_check_lint_delta`（拟新增），在两份隔离工作区分别以只读预置合法空基线副本执行 `.\gradlew.bat :app:lintDebug "-Pkiyori.lintBaseline=../../build/android/app/lint-empty.xml" --no-daemon --console=plain` | 对比 base 与 candidate 未过滤报告。等量换点、增加 warning、提高严重度、漏模块、放宽规则、工具漂移均阻断，纯迁行不误伤。确认空基线未被任务写回 |
| V37-04 | L213 | 补·放·机·限 49/L1004 · W015 | `.\gradlew.bat :app:processDebugMainManifest :app:testDebugUnitTest --no-daemon --console=plain` | 核对合并清单、授权正反例、清晰失败和敏感信息最小化。逐用途验证六个 WebView 旧位置、导航切换、合法本机与受控远端请求、旧协议读取、电池请求拒绝。任一未归属保留未决 |
| V37-05 | L214 | 现·包·机 49/L1005 · W015 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，在授权测试机执行 `adb shell dumpsys meminfo com.kiyori` 辅助采样 | 旋转、退出、服务重建与调试悬浮窗切换后，另用内存分析器核实旧 Activity、窗口、服务回调保留链和释放次数。总内存下降不足以销账 |
| V37-06 | L215 | 拟·放 49/L1006 · W015 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_nightmare_owned_resources`（拟新增），再运行 `.\gradlew.bat :nightmare:lintDebug :nightmare:testDebugUnitTest --no-daemon --console=plain` | 八套自有键与格式一致，负例删一个自有键必须失败。只接受来源已证的上游例外，核对切换语言不改变宿主 |
| V37-07 | L216 | 补·机·测 49/L1007 · 筛 类 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_compose_dsl_shapes`，再运行 `.\gradlew.bat :app:testDebugUnitTest --tests "*ChatHistoryPresentationTest" --no-daemon` | 在隔离副本按生成入口重生两遍无差异。另测 DSL 修饰顺序、命名调用、纹理背景与快速拖动。比较相同轨迹的重组与帧耗时，交互不退化才认可 |
| V37-08 | L217 | 现·放 49/L1008 · 筛 类 · W015 | `.\.venv\Scripts\python.exe -B ci/script/check_localizations.py --base "$env:BASE_SHA" --candidate "$env:CANDIDATE_SHA"`，再运行 `.\gradlew.bat :app:testDebugUnitTest --tests "*LocalePreferenceTest" --no-daemon` | 预置实际 SHA。按七语检查 0、1、2、多数、多参数和键迁移，印尼语切换与重启回读一致。补测复数文件、协议标签和窄屏大字，不用 strings.xml 检查替代 |
| V37-09 | L218 | 补·包·机 49/L1009 · 筛 类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriPathsTest" --no-daemon`，再运行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 补提交失败、SAF、私有路径映射和容量显示夹具，API 26、31、33、36 设备核状态栏、虚拟屏、窗口旋转、图标、组件尺寸与返回。绝不在不支持版本强行进入 Nightmare |
| V37-10 | L219 | 现 49/L1010 | `.\gradlew.bat :app:lintDebug --no-daemon --console=plain`，再串行运行 `.\gradlew.bat lintDebug --continue --no-build-cache --no-daemon --console=plain` | 强制核每模块报告和任务结果，按第 7 章对账，区分过滤与未过滤结果。独立子模块只收父仓任务边界证据。真实余额、未决和回滚演练齐全才关闭工单 |

<a id="q38"></a>

#### 38 资源/资产/测试夹具与长尾死代码安全盘点（增量深挖）

[原篇](38_dead_code_dead_pages_and_junk_files_triage.md) · 第 7 章 L171–177 · 第 8 章起于 L178 · 6 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L105 F38-01 | G296 | L196交 `tools/android/select_targeted_tests.py:110-113`，L209同 `tools/android/select_targeted_tests.py:141-144` | 按全节核 |
| L106 F38-02 | G297 | L222交 `tools/legado_md3/audit_integration.py:134-137` | 按全节核 |
| L107 F38-03 | G298 | L235交 `tools/webtoapp/integration.py:247-250`，L248交 `libraries/webtoapp/shell/build.gradle.kts:477-479` | 按全节核 |
| L108 F38-04 | G299 | L260交 `tools/android/test/codex/codex_protocol_fixtures.json:5-8`，L273交 `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexRpcTranscriptTest.kt:105-108` | 按全节核 |
| L109 F38-05 | G300 | L286交 `ci/script/check_ubuntu_rootfs_asset.py:26-29`，L299交 `tools/shower/shower_ws_client.py:401-402` | 按全节核 |
| L110 F38-06 | G301 | L310交 `apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:308-312`，L324交 `libraries/mmd/src/main/cpp/android/AndroidAssetSupport.cpp:122-127` | 按全节核 |

> 以下 7 项均未执行。建议命令从产品仓根运行，Python 仅用项目虚拟环境。新检查仅在对应 PR 落地后执行。构建按仓约串行安排。依赖未齐、报告缺失、零发现、设备条件不足都保持待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V38-01 | L184 | 拟·放 49/L1022 · W003 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/anima/test_verify_calibrated_dit.py tools/local_image_generation/qnn/test_fp16_math.py tools/example_packages/test_audit_packages.py`，再运行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_tool_test_targets ci.test.test_select_targeted_tests` | 改前确认建议缺口，改后 24/24 路径选中自身，混合输入保留既有 CI 目标，建议器不执行测试 |
| V38-02 | L185 | 现·放·限 49/L1023 · W003 | `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/local_image_generation/qnn -p test_fp16_math.py`，对第 4 章其余 23 项依次代入目录和文件名。另按 `docs/doc-src/dev-core/QUALITY_VALIDATION.md:37` 运行离线 Node 测试 | 记录逐文件实收、跳过与失败。100 声明与结果差异有逐项解释，22 份受现有规则覆盖的测试另按原发现命令核对清单，不能以仅 ci/test 通过替代 |
| V38-03 | L186 | 现·放·限 49/L1024 · 筛 类 · W091 | `.\.venv\Scripts\python.exe -B tools/legado_md3/audit_integration.py --upstream "$env:KIYORI_READER_UPSTREAM"`，变量指向已备好锁定提交的上游源码库。再运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderEpubFileContractTest" --no-daemon --console=plain` | 缺失输入与非法资源改值为零，核对 156 项来源、16 个 Binding，EPUB 2 和 3 均读到，若分配至隔离任务需以对应任务 XML 补证 |
| V38-04 | L187 | 现·放 49/L1025 · W091 | `.\.venv\Scripts\python.exe -B tools/webtoapp/integration.py audit`、`.\.venv\Scripts\python.exe -B tools/webtoapp/test_integration.py`、`.\gradlew.bat :webtoapp:testDebugUnitTest :webtoapp:shell:processDebugResources --no-daemon --console=plain` | 锁无未审差异、壳三键存在，核对映射与合并 manifest。逐项标记 12 份上游资源的测试归属，仅实际测试报告可计已执行 |
| V38-05 | L188 | 补·放 49/L1026 · 筛 核/类/类 | `.\gradlew.bat :app:testDebugUnitTest --tests "*CodexProtocolFixtureContractTest" --tests "*CodexRpcTranscriptTest" --tests "*ObjectBoxModelIdentityTest" --no-daemon --console=plain` | 三组真实样本被读取，版本或摘要负例能明确报告偏差，重复与迟到场景不新建第二状态，旧 ObjectBox 模型仍可读取 |
| V38-06 | L189 | 拟·机·限 49/L1027 · W091 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_manual_verification_inputs`。仅在终端独立输入已按契约备齐的环境另运行 `.\.venv\Scripts\python.exe -B ci/script/check_ubuntu_rootfs_asset.py --repository .` | 五项手动记录有责任人和副作用，源归档验证与 APK 验证分列。Shower 和三个探针须由维护者在授权隔离设备按原手册复核入口与清理结果，离线检查不得触发设备动作 |
| V38-07 | L190 | 拟·包·机 49/L1028 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_resource_retention ci.test.test_asset_removal`，随后 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 清理负例均被阻断。检查实际 APK 与模板目标、表情分类、toon 双路径、媒体与许可对应，区分受构建过滤的文件。授权设备离线核查原有模板展开、表情读取及 MMD 渲染，构建通过不能代替现场结果 |

<a id="q39"></a>

#### 39 剩余 177 条长尾架构违例与 Top 30 巨石文件同包拆分（增量深挖）

[原篇](39_architecture_boundaries_and_monolith_splitting.md) · 第 7 章 L371–377 · 第 8 章起于 L378 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L72 F39-01 | G302 | L399交 `apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt:44-47`，L412交 `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:561-564` | V39-01、V39-02、V39-03、V39-10 |
| L73 F39-02 | G303 | L425交 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1872-1877`，L440同 `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:156-160` | V39-08 |
| L74 F39-03 | G304 | L454交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:543-546`，L467交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1401-1402` | V39-04 |
| L75 F39-04 | G305 | L478同 `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:305-308`，L491交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:132-135` | V39-05 |
| L76 F39-05 | G306 | L504同 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1867-1872`，L519同 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2641-2646` | V39-06、V39-09 |
| L77 F39-06 | G307 | L534交 `apps/android/src/main/java/com/kiyori/app/ai/navigation/AccountWeb.kt:100-103`，L547交 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:846-850` | V39-07 |
| L78 F39-07 | G308 | L561交 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:14-17`，L574交 `ci/script/check_architecture_boundaries.py:1441-1446` | 按全节核 |
| L79 F39-08 | G309 | L589交 `libraries/nightmare/build.gradle.kts:12-14`，L601交 `libraries/webtoapp/build.gradle.kts:13-15` | 按全节核 |

> 以下均为具备相应输入后在产品仓单独执行的建议，未运行。每次 Gradle 串行执行。筛选套件前先核测试发现数量，零用例不算通过。旧诊断未闭合时保留失败证据，不能因候选少报几条就宣告整门通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V39-01 | L384 | 现 49/L1042 · W088/W089 | F39-01、06、07 · `.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --phase m03`，基线和候选各留完整输出 | 当前真实分母逐项还原，分开 A5r、A7–9 与前七批，候选无未审新边，最终全量退出成功 |
| V39-02 | L385 | 补·放 49/L1043 · W088/W089 | F39-01、06、07 · `.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_architecture_boundaries.py`，补第 7 节正反例后重跑 | 禁根、全名、同数异集、继承超额、主题缺内容均能被拒 |
| V39-03 | L386 | 补·放 49/L1044 · 筛 群2/群5/类 · W088 | F39-01、02 · `.\gradlew.bat :app:testDebugUnitTest --tests "*CodexQuota*" --tests "*Antigravity*" --tests "*RuntimeSandboxStorageAndWorkspaceContractTest"`，加结算故障夹具 | 旧全局额度不恢复，换代拒旧回调，清理和结算各一次，越界读取失败 |
| V39-04 | L387 | 补·机 49/L1045 · 筛 群3/类 · W089 | F39-03 · `.\gradlew.bat :app:testDebugUnitTest --tests "*AppDatabase*" --tests "*RoomDatabase*"`，另用隔离设备副本逐级迁移、旧包恢复并中断换库 | 34 至 37 各步完整性、外键和消息变体无损，坏包失败后原库可开，不含凭据 |
| V39-05 | L388 | 补·放 49/L1046 · 筛 类/群2 · W089 | F39-04 · `.\gradlew.bat :app:testDebugUnitTest --tests "*EnvironmentEditorCommitTest" --tests "*PackageEnvironment*"`，另验空间切换与退出 | 部分提交仅推进成功键，冲突保留草稿，原空间单一实例 |
| V39-06 | L389 | 补·放 49/L1047 · 筛 群2/群7/类 · W027/W089 | F39-05、03 · `.\gradlew.bat :app:testDebugUnitTest --tests "*QuestionBank*" --tests "*ChatHistory*" --tests "*MessageProcessingDelegateTest"`，补并发答题、索引暂停和持久化拒绝 | 锁内重读且无重复判题，断点可续，未确认正文及工具不发布 |
| V39-07 | L390 | 补·机 49/L1048 · 筛 类/群2/类 | F39-06、07 · `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriSoftwareHome*" --tests "*KiyoriShell*" --tests "*KiyoriThemePack*"`，另做真机明暗、分屏、字体和来源返回对照 | 账户退出只消耗一次，重建不串页，主题预览可撤，视觉冲突有裁决 |
| V39-08 | L391 | 补·机 49/L1049 · 筛 群9/类 · W088/W089 | F39-02、05 · `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserDownload*" --tests "*KiyoriBrowserHome*"`，真机切 WebView、前后台、取消下载、恢复分段 | 同一共享会话，旧视图回调无效，系统与内部任务不互接管，合并一次 |
| V39-09 | L392 | 补·放·机 49/L1050 · W089 | F39-05、08 · `.\gradlew.bat :app:testDebugUnitTest --no-daemon --console=plain`，加入 M09、17、18、24 字节及 ABI 对照，核来源锁与 R 模块独立行为 | 门面和默认参数不漂移，原始脚本逐字节一致，上游及兼容输入无差异，未测的库现场不得签收 |
| V39-10 | L393 | 现·包·限 49/L1051 · W088/W089 | F39-01 至 08 · `.\.venv\Scripts\python.exe -B ci/script/check_formal_readiness.py --repository . --require-main`，随后 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` 并核验实包 | 准备检查和构建成功，应用身份、Manifest、进程、独立壳和离线输入符合原合同，构建不能替代 V39-03 至 09 的现场验收 |

<a id="q40"></a>

#### 40 Rust 四个 Crate 的工程安全、JNI 可靠性与性能审计

[原篇](40_rust_crates_safety_clippy_and_ffi_audit.md) · 第 7 章 L184–190 · 第 8 章起于 L191 · 8 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L138 F40-01 | G310 | L210同 `crates/kiyori_search_jni/src/lib.rs:27-32`，L225同 `crates/kiyori_search_jni/src/lib.rs:42-44`，L237同 `crates/kiyori_search_jni/src/lib.rs:53-55`，L249同 `crates/kiyori_runtime_jni/src/lib.rs:325-329` | V40-02、V40-03、V40-08 |
| L139 F40-02 | G311 | L263交 `crates/kiyori_search_jni/src/lib.rs:195-199`，L277同 `crates/kiyori_search_jni/src/lib.rs:101-103`，L289交 `crates/kiyori_runtime_jni/src/anima.rs:28-32`，L303同 `crates/kiyori_runtime_jni/src/lib.rs:207-209` | V40-04、V40-05 |
| L140 F40-03 | G312 | L315交 `crates/kiyori_core/src/assistant/model_profile.rs:95-98`，L328交 `crates/kiyori_core/src/assistant/responses_request.rs:19-22` | V40-01 |
| L141 F40-04 | G313 | L341交 `crates/kiyori_search/src/lib.rs:225-230`，L356同 `crates/kiyori_search/src/lib.rs:350-355` | 按全节核 |
| L142 F40-05 | G314 | L371交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearch.kt:58-62` | V40-06 |
| L143 F40-06 | G315 | L385交 `crates/kiyori_core/src/assistant/usage.rs:88-93`，L400同 `crates/kiyori_core/src/assistant/usage.rs:408-412` | 按全节核 |
| L144 F40-07 | G316 | L414交 `crates/kiyori_runtime_jni/src/committed.rs:127-132`，L429同 `crates/kiyori_search_jni/src/lib.rs:88-93` | V40-07 |
| L145 F40-08 | G317 | L444交 `.github/workflows/pr-check.yml:488-491`，L457交 `.github/workflows/android-build.yml:215-218` | 按全节核 |

> 以下均为未来获准环境的建议命令，本轮未执行。V40-02 至 V40-05 使用同一份 V40-02 生成的 Windows 宿主库。验证失败保留状态，禁止把宿主结果外推至设备。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V40-01 | L197 | 现 49/L1065 | F40-03/04/08 · `cargo +1.100.0 clippy --locked --workspace --all-features --lib --no-deps -- -D clippy::unwrap_used -D clippy::expect_used -D clippy::panic -D clippy::unreachable`，另跑 `cargo +1.100.0 test --locked --workspace --all-features` | 首轮区分词法基线与实际诊断，整改后生产目标无上述违规，四包和恢复集成测试均入列，含两 JNI 包原有五项用例 |
| V40-02 | L198 | 补·放 49/L1066 · W064 | F40-01/02/04 · `cargo +1.100.0 build --locked -p kiyori_search_jni -p kiyori_runtime_jni` 后 `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java target/debug/kiyori_search_jni.dll` | 两入口同形，错误无部分块，取消先于输入读取，陈旧编号无影响，非法代理项和空元素拒绝，无 JNI 警告 |
| V40-03 | L199 | 补·放 49/L1067 · W064 | F40-01/02/03/06 · `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/ai/KiyoriResponsesCore.java target/debug/kiyori_runtime_jni.dll` | HTTP 双表及原编译错误一致，NUL 和补充字符无损，已确认状态、未知扩展、缺失和零计数分别符合审阅后的合同，回执失败不发布 |
| V40-04 | L200 | 补·放 49/L1068 · W064 | F40-02 · `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/memory/KiyoriMemoryCore.java target/debug/kiyori_runtime_jni.dll` | 图 v1、区间、超限及非法文本结果稳定，Kotlin 子串可按偏移读取，无跨代理切分 |
| V40-05 | L201 | 补·放·测·限 49/L1069 · W064 | F40-02/07 · `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/anima/AnimaTokenizerBridge.java target/debug/kiyori_runtime_jni.dll`，另在已有受权模型 lease 下核对原夹具 | 原拒绝码、pending 优先、无异常裸 null 防线通过。有效模型另验 ID、权重、EOS 和峰值，缺模型保留待验 |
| V40-06 | L202 | 补·放 49/L1070 · 筛 类/类/类/类 | F40-05/06 · `./gradlew.bat :app:testDebugUnitTest --tests "*NativeCodeSearchTest" --tests "*KiyoriNativeSearchTest" --tests "*KiyoriCommittedResponsesStreamTest" --tests "*KiyoriMemoryCoreTest" --no-daemon --console=plain` | 合法空包通过、缺字段及部分坏块整包失败，展示路径不泄漏宿主路径，已关闭会话无复用，快照提交顺序及内存图映射一致 |
| V40-07 | L203 | 补·机·测 49/L1071 | F40-07 · `cargo +1.100.0 test --locked --release -p kiyori_core --test responses_recovery`，同设备同数据分别采集基线与候选的 Android Studio Memory Profiler 原生分配及 `adb shell dumpsys meminfo com.kiyori` | 固定长流和搜索语料分别测量预热后至少五轮，比较峰值、分配次数、累计字节和尾耗时。输出字节、摘要、取消与重放完全一致，分配或峰值改善超出基线波动，耗时不退化才合入 |
| V40-08 | L204 | 现·包·机·限 49/L1072 · W064 | F40-01/02/08 · `./gradlew.bat :app:buildNativeRipgrep :app:buildNativeRuntime :app:assembleDebug --no-daemon --console=plain`，复核有效编译参数和目标 panic cfg，再按 `tools/android/README.md:92–98` 用 `.\.venv\Scripts\python.exe -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 <独立可信证书摘要> --report <新报告路径>` | 实际 release 原生库为 unwind，22 导出与四类绑定无差异，16 KB 和 APK 身份通过。ARM64 设备另验正常调用、取消、会话关闭和写后恢复，无终止、重复发布或静默回退 |

<a id="q41"></a>

#### 41 7 个 C/C++ 原生库、JNI 边界安全与 16 KB 对齐审计

[原篇](41_cpp_native_libs_jni_and_16kb_audit.md) · 第 7 章 L158–165 · 第 8 章起于 L166 · 9 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L95 F41-01 | G318 | L187交 `libraries/llama/src/main/cpp/llama_jni_stub.cpp:1340-1345`，L202交 `libraries/mnn/src/main/cpp/mnnllmnative.cpp:680-685` | V41-01、V41-03、V41-06 |
| L96 F41-02 | G319 | L217交 `libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt:69-74`，L232交 `libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt:180-185`，L247交 `libraries/llama/src/main/cpp/llama_jni_stub.cpp:807-812` | V41-02 |
| L97 F41-03 | G320 | L262交 `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:787-791`，L276交 `libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt:123-128`，L291交 `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:767-771` | 按全节核 |
| L98 F41-04 | G321 | L305交 `libraries/mnn/src/main/cpp/mnnnetnative.cpp:233-238`，L320交 `libraries/mnn/src/main/cpp/mnnmodulennative.cpp:245-250` | V41-04 |
| L99 F41-05 | G322 | L335交 `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:181-186`，L350交 `libraries/dragonbones/cpp/JniBridge.cpp:368-372` | V41-05、V41-10 |
| L100 F41-06 | G323 | L364交 `libraries/mnn/src/main/cpp/mnnnetnative.cpp:141-143`，L376交 `libraries/mnn/src/main/cpp/mnnmodulennative.cpp:177-181`，L390同 `libraries/mnn/src/main/cpp/mnnmodulennative.cpp:368-370` | 按全节核 |
| L101 F41-07 | G324 | L402交 `libraries/fbx/src/main/cpp/fbx_jni.cpp:886-890`，L416交 `libraries/mmd/src/main/cpp/android/MmdRendererBridge.cpp:64-69` | 按全节核 |
| L102 F41-08 | G325 | L431交 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildShellIdentityLauncherTask.kt:185-187`，L443交 `tools/android/audit_android.py:416-418` | V41-07、V41-08 |
| L103 F41-09 | G326 | L455交 `tools/android/audit_android.py:310-313`，L468交 `libraries/llama/src/main/cpp/llama_jni_stub.cpp:871-874` | V41-09 |

> 以下命令均未执行。仅在获准的完整开发环境串行运行，先准备受管工具链、固定输入、离线样例和可信证书。A、B、C、K 所列新增测试须先落地。设备类和方法名均为提案。`<APK>`、`<ELF>` 等由对应变体的实际路径替换，记录退出码、构建身份及脱敏计数，不覆盖历史旁件。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V41-01 | L172 | 拟·机 49/L1086 · 筛 拟065 · W065/W066 · 仪 核 | F41-01/02 · `.\gradlew.bat :app:testDebugUnitTest --tests "*CppTerminalContractTest" --no-daemon --console=plain`，随后 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#streamTerminal` | llama、MNN 文本及结构化流区分正常结束、普通停止、显式取消、回调失败，首错可见，取消仍是取消，失败不发布工具或成功终态 |
| V41-02 | L173 | 拟·机 49/L1087 · W065/W066/W067 · 仪 核 | F41-02/03 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#handleLifetime` | 用可控同步点记录模板、生成、脚本、jobs、中断、关闭、重入的进入退出顺序。关闭后无新借用，最后退出后只销毁一次，无死锁，VM 在线程有效期内删除全局引用 |
| V41-03 | L174 | 拟·放 49/L1088 · W065/W066/W067 | F41-01/03/06/07 · `cmake -S libraries/native_support/test -B <独立宿主测试目录>`，再 `cmake --build <独立宿主测试目录>`、`ctest --test-dir <独立宿主测试目录> --output-on-failure` | 假 JNI 环境逐个替代分配、获取、调用与转换返回。失败后普通 JNI 调用数为零，作用域释放守恒，挂起异常原样返回或被明确接收，线程附着计数平衡 |
| V41-04 | L175 | 拟·机·限 49/L1089 · W065/W068 · 仪 核 | F41-04/06 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#tensorAndImage` | 合法模型、位图、映射读写与原基线一致。契约拒绝分支由假后端验证，拒绝时零写入，三类 reshape 缓存一致，Bitmap 成功锁定与解锁等数，回调副本和 VARP 归零 |
| V41-05 | L176 | 拟·机·限 49/L1090 · W065/W069 · 仪 核 | F41-05/07 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#rendererLifecycle` | 已授权本地 DragonBones、FBX、MMD 样例切换、暂停及重建，旧回调不影响新代，时长读取和销毁互斥，显式清空仍可用，摘要 8 / 6 与顶点步幅保持一致 |
| V41-06 | L177 | 拟·机 49/L1091 · W065/W067 · 仪 核 | F41-01/03/06/09 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#callbackRefs`，使用已启用 CheckJNI 的测试环境 | 覆盖 QuickJS 主机错误信封、MNN 音频替换、历史遍历、Anima 进度与失败回调。无 CheckJNI 告警、局部引用无随迭代增长趋势，不复用过期全局引用，敏感内容不入日志。设备不具备对应运行时则该项仍待验 |
| V41-07 | L178 | 补·包 49/L1092 · 筛 核 | F41-08 · `.\gradlew.bat :buildSrc:test --tests "*ShellLauncherElfTest" --no-daemon --console=plain`，再 `.\gradlew.bat :app:buildShellIdentityLauncher --no-daemon --console=plain`，`llvm-readelf -lW build/android/app/generated/shellIdentityLauncherAssets/operit_shell_exec` | 正式与手工产物名字对齐，程序头、同余、范围均通过。两项共用任务的输出和约束不串用。正式资产解压后摘要等于生成物，不执行身份切换 |
| V41-08 | L179 | 拟·包·限 49/L1093 | F41-08/09 · `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，再 `.\.venv\Scripts\python.exe -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 <可信摘要> --report <新路径>`，补跑 `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/android/test -p test_cpp_delivery.py` | 审计规则正反夹具、签名、身份、单共享 C++ 供应者、依赖闭合、ZIP 及全部 LOAD 合格。预编译 Sherpa、传递库、六库、资产各有记录，无缺项被当作通过 |
| V41-09 | L180 | 现·包·限 49/L1094 | F41-09 · 获准的本机签名环境运行 `.\gradlew.bat :app:assembleRelease --no-daemon --console=plain`，在构建树 `rg --hidden --no-ignore -n -g compile_commands.json -g build.ninja -e visibility -e strip -e NDEBUG -e "-O[0-3szg]" -e max-page-size .cxx/android`，对每份编译及打包样本运行 `llvm-readelf -W -S -d -n --dyn-syms <ELF>` 和 `javap -s -p <对应类文件>` | 记录真实生效选项及大小，不外推调试配置。逐项核定 120 个同编声明、1 个额外兼容名称、23 个预编译声明的绑定方式和三项 Anima C++ 合同。保留可回溯未剥离符号，Debug 与 Release 分别验收，不用 Debug 身份检查替 Release 背书 |
| V41-10 | L181 | 现·包·机·限 49/L1095 · W069 | F41-05/08/09 · 对每一正式候选运行 `apksigner verify --verbose --print-certs <APK>`、`zipalign -c -P 16 -v 4 <APK>`、`llvm-readelf -lW <ELF>`。分别在已授权 4 KB 与 16 KB 环境用 `adb shell getconf PAGE_SIZE` 确认页大小，随后在对应设备回归已安装同一摘要的候选 | 证书与独立可信摘要一致，压缩方式、解包与 ELF 验收各自成立。两类设备原生库装载、模型与脚本正常退出、预览释放、Shower 按本屏 epoch 解绑均符合原合同。无真实样本或设备时不宣称 16 KB 兼容已完成 |

<a id="q42"></a>

#### 42 内置 JS/TS 扩展包（`extensions/` 与 `assets/packages/`）专项审计

[原篇](42_extensions_js_ts_ecosystem_audit.md) · 第 7 章 L219–224 · 第 8 章起于 L225 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L161 F42-01 | G327 | L244交 `tools/example_packages/sync_example_packages.py:851-853`，L256同 `tools/example_packages/sync_example_packages.py:929-934`，L271补 `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateBundledToolPkgAssetsTask.kt:121-126` | V42-02、V42-03 |
| L162 F42-02 | G328 | L286交 `extensions/xai_draw.ts:716-719`，L299同 `extensions/xai_draw.ts:982-987` | V42-04、V42-07、V42-08 |
| L163 F42-03 | G329 | L314交 `extensions/qqbot/src/shared/qqbot_openapi.ts:29-31`，L326同 `extensions/qqbot/src/shared/qqbot_openapi.ts:52-57`，L341交 `extensions/qqbot/src/shared/qqbot_runtime.ts:443-446` | V42-05 |
| L164 F42-04 | G330 | L354交 `extensions/nanobanana_draw.ts:44-48`，L368补 `apps/android/src/main/assets/js/OkHttp3.js:22-24` | 按全节核 |
| L165 F42-05 | G331 | L380同 `tools/example_packages/sync_example_packages.py:277-279`，L392同 `tools/example_packages/sync_example_packages.py:1014-1017` | V42-01 |
| L166 F42-06 | G332 | L405同 `extensions/deepsearching/src/plugin/deep-search-plugin.ts:250-252`，L417交 `extensions/kiyori_editor.ts:2431-2435` | V42-06 |
| L167 F42-07 | G333 | L431交 `extensions/code_runner.ts:2948-2951`，L444交 `extensions/code_runner.ts:2974-2979`，L459补 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExecutionScriptBuilder.kt:525-530` | 按全节核 |

> 以下均未执行。命令面向获授权、依赖齐备且隔离的开发副本，在产品仓根串行运行，Python 为项目虚拟环境。新测例和同步隔离改造先落地再运行对应项。禁用真实账号、发送、设备热重载和实网。当前数目只作本基线断言，后续按已审清单求集合。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V42-01 | L231 | 现 49/L1109 | F42-05 · `node node_modules/typescript/bin/tsc -p extensions/tsconfig.json --pretty false`，`npm run build:examples:github`，`git diff --exit-code -- extensions apps/android/src/main/assets/packages` | 先保存提交快照，重编 54 对根 TS、1 个 GitHub bundle 与快照逐字节核对，核对 3 个直接 JS 未改，40 对正式副本无差。另查缺失及额外文件，不靠 diff 检查未跟踪输出 |
| V42-02 | L232 | 补·放 49/L1110 · W005 | F42-01、05 · `python -B -m unittest ci.test.test_toolpkg_sync ci.test.test_pr_check`，`python -B -m unittest discover -s tools/example_packages -p test_audit_packages.py` | 模拟 normal/test 两种计划、输出被改、缺项、缓存冷暖与锁变化；测试区与正式区隔离，主目录无额外归档或示例，双作业条件仍受覆盖 |
| V42-03 | L233 | 补·包·机 49/L1111 · 筛 类/类 · W005 | F42-01 · `./gradlew.bat :app:testDebugUnitTest --tests "*BuiltInPackageMetadataContractTest" --tests "*PhoneAutomationRetirementTest" --no-daemon`，`./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，`python -B tools/example_packages/audit_packages.py --apk build/android/app/outputs/apk/debug/app-debug.apk` | 乙改造后核 40 个普通 JS 和 14 个生成归档，无多项、重名或退役名。升级夹具清两名偏好、拒导入并保留无关包。另在获授权测试设备离线核验注册、启停与历史卡片，记录外部目录状态，不能用 APK 代替现场 |
| V42-04 | L234 | 拟·放 49/L1112 · W016 | F42-02、04 · `node --test tools/example_packages/http_bridge.test.mjs tools/example_packages/write_request_policy.test.mjs tools/example_packages/remote_kiyori.test.mjs` | 断言普通、流式、multipart 参数和单位；模拟读写超时、非成功正文、丢回执，写请求一次、无自动重送，原业务 ID 可查、日志和错误结果无合成敏感标记或原堆栈 |
| V42-05 | L235 | 拟·放 49/L1113 · W016 | F42-03、04 · `node node_modules/typescript/bin/tsc -p extensions/qqbot/tsconfig.json`，`node --test tools/example_packages/qqbot_send_contract.test.mjs` | 群与私聊、自动回复均覆盖有效回执、允许空体、无效体、明确拒绝及未知态；不虚报成功、不擅自补发，不改变 token、gateway 和本地控制判据 |
| V42-06 | L236 | 拟·放 49/L1114 | F42-06 · `node node_modules/typescript/bin/tsc -p extensions/deepsearching/tsconfig.json`，`node --test tools/example_packages/deepsearching_hook_contract.test.mjs tools/example_packages/kiyori_editor.test.mjs` | 校验 Hook 标准与兼容形状、缺省字符串、取消注销和迟到结果。非包跳过，读取与删除失败可区分且不暴露路径，HJSON 可读 |
| V42-07 | L237 | 补·放 49/L1115 · W016 | F42-02、07 · `node --test tools/example_packages/code_runner_runners.test.mjs tools/example_packages/code_runner_python.test.mjs tools/example_packages/terminal_timeout.test.mjs` | 用模拟终端对齐 21 个导出、旧 data、stdout/stderr、退出码、超时和会话；新增独立烟测函数字符串验证、完成回调抛错只尝试一次，诊断无原始异常 |
| V42-08 | L238 | 补·放 49/L1116 · W016 | F42-02、07 · `node --test tools/example_packages/builtin_reliability.test.mjs tools/example_packages/qweather.test.mjs` | 20 个导出不变，日期、手电筒未知态、天气部分失败、编辑待确认与完成异常均按原协议交付，唯一 weather_service、唯一完成点、无重复业务操作 |

<a id="q43"></a>

#### 43 WebChat 前端与 Codex/Antigravity 配套运行时审计

[原篇](43_webchat_and_companion_runtimes_audit.md) · 第 7 章 L144–150 · 第 8 章起于 L151 · 12 条发现 · 12 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L71 F43-01 | G334 | L174补 `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1320-1323`，L187交 `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1451-1453` | V43-01 |
| L72 F43-02 | G335 | L199交 `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1362-1364` | V43-02 |
| L73 F43-03 | G336 | L211交 `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1688-1692`，L225交 `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1855-1858` | V43-03 |
| L74 F43-04 | G337 | L238补 `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2020-2025`，L253交 `apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx:387-389` | V43-04 |
| L75 F43-05 | G338 | L265交 `apps/web-chat/src/ui/features/chat/util/styles/chat-foundation.css:128-131` | V43-05 |
| L76 F43-06 | G339 | L278交 `apps/web-chat/scripts/sync-to-android-assets.mjs:18-20` | V43-06 |
| L77 F43-07 | G340 | L290补 `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:140-143`，L303补 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:222-223`，L314交 `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:231-235`，L328交 `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:446-449` | V43-07 |
| L78 F43-08 | G341 | L341交 `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:169-172`，L354交 `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:606-611` | V43-08 |
| L79 F43-09 | G121 | L369交 `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:227-230`，L382交 `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:502-505` | V43-09 |
| L80 F43-10 | G342 | L395交 `apps/codex-runtime/build.gradle.kts:108-111`，L408交 `apps/antigravity-runtime/build.gradle.kts:117-119` | V43-10 |
| L81 F43-11 | G343 | L420交 `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/StdioPump.kt:64-67`，L433交 `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityStdioPump.kt:93-98` | V43-11 |
| L82 F43-12 | G344 | L448交 `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt:46-48` | V43-12 |

> 以下 12 项均未执行。命令供授权开发环境串行使用。拟建脚本及测试须先随相应 PR 落地，依赖、许可输入与合成样本预置。设备仅用隔离测试环境与假服务。不操作真实账号或重放生产请求。`$apk`、`$codexApk`、`$agyApk` 为同批本地成品路径。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V43-01 | L157 | 拟·放 49/L1130 · W021 | F43-01 · `node apps/web-chat/scripts/check-turn.mjs --case interruption` | 首帧前断连、截断、取消、首帧后错误分型正确，未知不宣称未发，单次 POST，读历史不触发重提 |
| V43-02 | L158 | 拟·放 49/L1131 · W021 | F43-02 · `node apps/web-chat/scripts/check-turn.mjs --case ownership` | 换会话、窗口、令牌后，旧事件不改新视图，原队列无卡住项，错 chat_id 拒收 |
| V43-03 | L159 | 拟·放 49/L1132 · W021 | F43-03 · `npm --prefix apps/web-chat run typecheck`，`node apps/web-chat/scripts/check-turn.mjs --case upload` | 缺 ID 不进 ready，混合批、重试、移除、迁移和过期逐件闭合，受理清理数等于实交数 |
| V43-04 | L160 | 现·放 49/L1133 · W017 | F43-04 · `npm --prefix apps/web-chat run build` 后 `npm --prefix apps/web-chat run preview -- --host 127.0.0.1`，离线夹具对比两种外观 | 普通文本及 Markdown 保真，结构块仅生成准许节点和属性，拒绝有提示，原文未改 |
| V43-05 | L161 | 场·机·放 49/L1134 | F43-05 · `npm --prefix apps/web-chat run preview -- --host 127.0.0.1`，经本机测试映射验证 Android Chrome、WebView 及受支持移动浏览器 | 窄屏、横竖屏、分屏、缩放、两种输入栏、全屏输入和弹层均可操作，键盘收起不留空隙，监听随卸载清零 |
| V43-06 | L162 | 拟·包·测 49/L1135 | F43-06 · `npm run build:webchat`，`./gradlew.bat :app:assembleDebug`，`node apps/web-chat/scripts/check-delivery.mjs --apk "$apk"` | 同工具链基线与候选逐路径对账，列出首屏 JS/CSS 原值和 gzip、完整 dist、APK web-chat 条目压缩前后字节，无遗漏和未审增量 |
| V43-07 | L163 | 补·机·限 49/L1136 · 筛 拟048 | F43-07 · `./gradlew.bat :app:testDebugUnitTest --tests "*RuntimeOpenGuardTest"`，另在隔离设备验证已授权新旧配对 | 主版不合拒绝，旧次版按能力工作，错 ID 或 epoch 不交付，原拒绝码保留 |
| V43-08 | L164 | 补·机·限 49/L1137 · W045 | F43-08 · `./gradlew.bat :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest`，隔离设备重复开启、停止、解绑后以 `adb shell ps -A -o PID,PPID,NAME` 核对测试进程 | 第二管道失败不留 FD，正常退出与强制退出有确认，无遗留子进程及伴随进程，无法确认时不释放保护 |
| V43-09 | L165 | 拟·放 49/L1138 · 筛 拟048 · W048 | F43-09 · `./gradlew.bat :app:testDebugUnitTest --tests "*RuntimeOpenGuardTest*late*"`，拟建 late 系列假 Binder 用例 | 阶段超时、迟到成功、取消、已连接后失联均一次清理，工作队列有界且不重发 |
| V43-10 | L166 | 拟·包·限 49/L1139 | F43-10 · `./gradlew.bat :codex-runtime:verifyCodexRuntimeInputs :antigravity-runtime:verifyAntigravityInput`，私有环境 `.venv/Scripts/python.exe -B tools/android/check_companion_delivery.py --codex "$codexApk" --antigravity "$agyApk"` | Debug 与 clone 分别记录四个程序的唯一 ABI 条目及摘要，锁与握手常量一致，未授权二进制不进入公共 CI |
| V43-11 | L167 | 补·放 49/L1140 | F43-11 · `./gradlew.bat :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest`，两模块补入泵的合成长行、空行和多字节跨块样本 | 读取缓存有界、条数受限、入环总量不超 64 KiB，持续排空且不留原文 |
| V43-12 | L168 | 补·放 49/L1141 · 筛 拟040 · W040 | F43-12 · `./gradlew.bat :antigravity-runtime:testDebugUnitTest --tests "*LeaseIdentityTest"` | 首建一次，非首次读错原件不变，登录或退出跨代旧回合拒绝，额度并行不回收会话，凭据不进入宿主或测试记录 |

<a id="q44"></a>

#### 44 CI/脚本制度、质量门禁完整性与防退化契约测试蓝图

[原篇](44_ci_governance_and_contract_guard_blueprint.md) · 第 7 章 L189–213 · 第 8 章起于 L214 · 10 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L91 F44-01 | G345 | L235交 `.github/workflows/pr-check.yml:33-36`，L248交 `.github/workflows/pr-check.yml:60-63`，L261交 `.github/workflows/pr-check.yml:125-127`，L273交 `.github/workflows/android-build.yml:109-112`，L286交 `.github/workflows/android-build.yml:122-123`，L297交 `.github/workflows/android-build.yml:134-137`，L310补 `ci/script/check_formal_readiness.py:266-269`，L323补 `ci/script/check_formal_readiness.py:272-276`，L337补 `ci/script/check_formal_readiness.py:313-318`，L352补 `ci/script/check_formal_readiness.py:409-413`，L366补 `ci/script/check_formal_readiness.py:415-419`，L380同 `.github/workflows/pr-check.yml:198-200`，L392同 `.github/workflows/pr-check.yml:221-224`，L405交 `.github/workflows/pr-check.yml:234-236` | V44-01 |
| L92 F44-02 | G346 | L417交 `ci/script/download_android_dependencies.sh:31-32`，L428交 `ci/script/prepare_android_dependencies.py:19-24`，L443交 `ci/script/prepare_android_dependencies.py:148-153`，L458交 `ci/script/prepare_android_dependencies.py:105-109` | V44-02 |
| L93 F44-03 | G347 | L472同 `ci/script/pr_check.py:169-173`，L486交 `apps/android/build.gradle.kts:1317-1321`，L500交 `apps/android/build.gradle.kts:1342-1345` | V44-03 |
| L94 F44-04 | G348 | L513交 `.github/workflows/android-build.yml:9-13`，L527交 `.github/workflows/android-build.yml:318-321`，L540交 `.github/workflows/android-build.yml:374-376` | V44-04 |
| L95 F44-05 | G349 | L552交 `.github/workflows/pr-check.yml:112-115`，L565补 `ci/script/normalize_lint_baseline.py:151-155`，L579交 `ci/script/check_localizations.py:408-412`，L593交 `ci/script/check_localizations.py:428-432` | V44-05 |
| L96 F44-06 | G350 | L607交 `.github/workflows/pr-check.yml:333-336`，L620交 `.github/workflows/android-build.yml:275-279`，L634交 `.github/workflows/pr-check.yml:320-322`，L646交 `package.json:17-19` | V44-06 |
| L97 F44-07 | G351 | L658交 `tools/android/audit_android.py:299-303`，L672交 `.github/workflows/pr-check.yml:566-569`，L685同 `.github/workflows/pr-check.yml:81-82`，L696同 `.github/workflows/pr-check.yml:530-530` | V44-07 |
| L98 F44-08 | G352 | L706交 `ci/script/check_repo_hygiene.py:43-46`，L719交 `ci/script/check_repo_hygiene.py:52-56`，L733交 `ci/script/check_repo_hygiene.py:202-205` | V44-08 |
| L99 F44-09 | G353 | L746交 `ci/script/check_ubuntu_install_contract.py:247-252`，L761交 `ci/script/check_ubuntu_install_contract.py:262-265` | V44-09 |
| L100 F44-10 | G354 | L774交 `.github/workflows/close-title-only-issues.yml:28-33`，L789交 `.github/workflows/close-title-only-issues.yml:43-46`，L802交 `.github/workflows/close-title-only-issues.yml:50-55` | V44-10 |

> 以下均未执行。命令由后续获准开发人员从产品根在固定环境运行，Python 使用项目虚拟环境。拟增测试须在对应工单交付后执行。Gradle 串行，临时夹具不得指向工作区真实输入。远端只读查询仅限以后获得授权时，不触发新运行或写操作。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V44-01 | L220 | 拟·放·限 49/L1155 · W001 | F44-01。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`。有授权后 `gh run view $runId --json event,headSha,conclusion,jobs` 分别核两条流程 | 冷检出先验固定引用再准备源码，完整 readiness 成功才继续。两必需文件分别缺失、错误引用、准备失败都阻断。PR 仍可收失败摘要，Build 不交付。查实际 required check 与候选 SHA，若无运行保留待验 |
| V44-02 | L221 | 补·放 49/L1156 · W013 | F44-02。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_dependencies` | 在隔离新根用合成一包、四包对照缓存命中和未命中，摘要不符、最后一包坏、NDK 缺项、已有受保护目录和链接全部先拒绝。原文件逐字不变。真实归档锁须独立核准后才验消费 |
| V44-03 | L222 | 拟·放 49/L1157 · W014 | F44-03。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_pr_check ci.test.test_route_coverage` | 第 4 章十个现存样本、改名、删除、混合、未知输入、共用构建脚本均回放，核 PR、push、最终 Gradle 任务及登记差异。保留合成前缀测试 |
| V44-04 | L223 | 拟·包·限 49/L1158 · W001/W014 | F44-04。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_workflow_execution ci.test.test_android_export ci.test.test_android_audit`。获准完整 Debug 构建并经原审计导出后 `.\.venv\Scripts\python.exe -B tools/android/export_android.py --verify` | push 与两个 Debug 名称同验签、审计、旁车，缺任何一项禁止上传。其余三个任务不伪报 Debug 验收，真实分发另授权 |
| V44-05 | L224 | 拟·放·机 49/L1159 · W014 | F44-05。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_contract_facts ci.test.test_gate_results ci.test.test_architecture_layout ci.test.test_localizations`，`java ci/contract/GuardSuite.java --self-test`，`.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --repository . --phase m03 --json` | 第 7 章每组正反样本得到准确规则 ID。篡改基准、减少分母或跳过必验不得绿。原架构检查全量结论单列。真实迁移按 V21-02/03，设备语义按 11、主题按 07 独立复核 |
| V44-06 | L225 | 现·放 49/L1160 · W014 | F44-06。依已锁离线测试依赖 `node --test tools/compose_dsl/toolpkg_api_runtime.test.mjs tools/example_packages/qweather.test.mjs ci/test/music_source_bridge.test.cjs`，`npm run test:toolpkg:types` | 对照全部 30 个工具 Node 入口和额外音乐桥，逐个具备触发归属或明确排除理由。新增、删除测试及空发现回放，未启动 live 工具 |
| V44-07 | L226 | 拟·放 49/L1161 | F44-07。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_audit ci.test.test_anima_native_build ci.test.test_gate_results` | 同摘要同工具输入只生产一次图像结果，独立报告和嵌套结果逐字段等价，变更 APK 或缺字段必须失败。两阶段 Python 测试仅在输入与覆盖确证相同时归并 |
| V44-08 | L227 | 补·放 49/L1162 | F44-08。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_repo_hygiene` | 模拟 Git 0、2、其他错误与无可解析行，状态 2 永不变绿。另验脏树、二进制、受管编码错误、坏 JSON/XML 和候选计数守恒 |
| V44-09 | L228 | 拟·放·限 49/L1163 | F44-09。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_ubuntu_install_evidence`。在独立授权的终端输入与 Bash 环境 `.\.venv\Scripts\python.exe -B ci/script/check_ubuntu_install_contract.py --repository . --skip-execution`，另次去掉跳过参数 | 语法、跳过、执行失败、完整通过四种结果可区分。跳过模式不出现行为通过，需行为证据时明确拒绝 |
| V44-10 | L229 | 拟·放 49/L1164 | F44-10。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_issue_workflow` | 仅模拟 API，覆盖打开与分页、PR、正文补充、人工评论、部分成功、重试、并发。状态冲突停止写入，无真实工单操作 |

<a id="q45"></a>

#### 45 领域契约与用户指南深度内容漂移核查（增量深挖）

[原篇](45_markdown_docs_drift_and_todo_governance.md) · 第 7 章 L360–371 · 第 8 章起于 L372 · 18 条发现 · 12 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L137 F45-01 | G355 | L397补 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:270-275` | 按全节核 |
| L138 F45-02 | G356 | L412补 `apps/android/src/main/java/com/kiyori/data/preferences/ToolboxPreferences.kt:25-26` | 按全节核 |
| L139 F45-03 | G357 | L423补 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:201-205` | 按全节核 |
| L140 F45-04 | G358 | L437补 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:597-600` | 按全节核 |
| L141 F45-05 | G359 | L450补 `apps/android/src/main/java/com/kiyori/capability/entitlement/KiyoriEntitlementContract.kt:47-52` | 按全节核 |
| L142 F45-06 | G360 | L465补 `extensions/openai_web_search/src/main.ts:1-4`，L478补 `extensions/deepseek_web_search/src/main.ts:1-4` | 按全节核 |
| L143 F45-07 | G361 | L491补 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatViewModel.kt:218-221` | 按全节核 |
| L144 F45-08 | G362 | L504补 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchPolicy.kt:67-71` | 按全节核 |
| L145 F45-09 | G363 | L518补 `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt:525-529` | 按全节核 |
| L146 F45-10 | G364 | L532补 `apps/android/src/main/java/com/kiyori/design/theme/KiyoriChromeGeometry.kt:41-44` | 按全节核 |
| L147 F45-11 | G365 | L545补 `apps/android/src/main/java/com/kiyori/integration/ai/navigation/AppRouteCatalog.kt:90-95` | 按全节核 |
| L148 F45-12 | G366 | L560补 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2062-2066` | 按全节核 |
| L149 F45-13 | G315 | L574补 `crates/kiyori_core/src/assistant/usage.rs:88-93`，L589补 `crates/kiyori_core/src/assistant/responses.rs:140-144`，L603补 `crates/kiyori_runtime_jni/src/lib.rs:33-37` | 按全节核 |
| L150 F45-14 | G367 | L617补 `apps/android/src/test/java/com/kiyori/runtime/player/MusicDetailPolicyTest.kt:1-8` | 按全节核 |
| L151 F45-15 | G368 | L634补 `gradle/libs.versions.toml:36-36` | 按全节核 |
| L152 F45-16 | G369 | L644补 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1300-1304`，L658补 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:612-615` | 按全节核 |
| L153 F45-17 | G370 | L671补 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:102-104` | 按全节核 |
| L154 F45-18 | G371 | L683补 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorNavigationAndLayoutRules.kt:79-83` | 按全节核 |

> 下列 12 项均未执行，命令仅供配置齐备的开发环境在产品根使用。JVM 过滤器是现有入口，缺失场景按第 7 节另补，再记录命中数量、变体、设备、关键状态和失败证据。真机步骤在隔离测试资料上操作，启动命令只打开应用，不能代替手动验收。

> 完成标准是正文、现有实现和可复查证据一致。任一动态结果冲突均保留待验记录，先回到对应条件和所有者重新裁决。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V45-01 | L378 | 补·机 49/L1178 · 筛 类 · W019 | `.\gradlew.bat :app:testDebugUnitTest --tests '*KiyoriArtifactStoragePolicyTest'` | 从两个设置页和可达侧栏分别保存两个环境，刷新、重启后比对偏好与既有会话。模拟第二次失败和中断，记录补偿范围。 |
| V45-02 | L379 | 补·机 49/L1179 · 筛 类/类 · W019 | `.\gradlew.bat :app:testDebugUnitTest --tests '*AgentProjectTest' --tests '*ToolboxPreferencesTest'` | 新装、显式空快捷、旧快捷、0/1/24/25 条路径样本，核实无补回、有效目录边界与项目入口。 |
| V45-03 | L380 | 补·放·机 49/L1180 · 筛 类/类 · W019 | `.\gradlew.bat :app:testDebugUnitTest --tests '*NativePlanModeAndChangesTest' --tests '*SubagentCoreTest'` | 比较保存与请求执行、父计划开关、只读继承、全局禁用和必需能力被拒绝。真机复核五页签及编队审批。 |
| V45-04 | L381 | 场·机 49/L1181 · W019 | `adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1` | 中文与英文、窄屏大字、三种设置来源逐条对 19 行、搜索、五组权限、引导、协议返回。旧截图只标观察版本。 |
| V45-05 | L382 | 补·机 49/L1182 · 筛 类 · W019 | `.\gradlew.bat :app:testDebugUnitTest --tests '*KiyoriEntitlementCatalogTest'` | 核对当前开关与无票据状态，SDK 31 前后检查启动门槛，区分停用本地强制与服务端校验。 |
| V45-06 | L383 | 补·放 49/L1183 · 筛 群10/群15 · W019 | `.\gradlew.bat :app:testDebugUnitTest --tests '*DeepSeekWebSearch*Test' --tests '*OpenAIHostedWebSearch*Test'` | 用假 Key、模拟传输验证两包默认关闭、启用后的工具与页面投影、探测可达性、空值和非 HTTPS、解析错误、结果卡。不得用真实付费请求代测。 |
| V45-07 | L384 | 补·放 49/L1184 · 筛 类 · W019 | `.\gradlew.bat :app:testDebugUnitTest --tests '*LogConsoleRecordsTest'` | 五个来源均用隔离假日志。核对仅前三项实时、取消不清理、确认只影响目标、活跃图片任务跳过、导出仍需核对。 |
| V45-08 | L385 | 补·机 49/L1185 · 筛 类/类/类 · W019 | `.\gradlew.bat :app:testDebugUnitTest --tests '*ToolboxCatalogTest' --tests '*KiyoriIconColorsTest' --tests '*ImageEditorLayoutTest'` | 核对三态轮转、旧 ID 与可见项、主题与图形角色。真机测搜索栏、文件管理溢出菜单和四种图像布局，保留缩放证据。 |
| V45-09 | L386 | 补·放 49/L1186 · 筛 类 | `.\gradlew.bat :app:testDebugUnitTest --tests '*MemoryRetrievalScorerTest'` 与 `cargo test -p kiyori_core usage` | 对照同一候选集的逐项贡献。复用 PR40-B 对未知字段、非空计数、4 MiB 流边界与 JNI 入参的验证，另核 JNI 真实调用。 |
| V45-10 | L387 | 补·放 49/L1187 · 筛 群17 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.player.Music*Test' --no-daemon --console=plain` | 记录非零音乐类命中与结果。另用 `.\gradlew.bat :app:dependencyInsight --dependency androidx.webkit:webkit --configuration debugRuntimeClasspath` 查实际解析版本及系统能力差异。 |
| V45-11 | L388 | 场·机 49/L1188 · W019 | `adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1` | 真机用模拟定位及服务检查天气、城市管理和相机来源。独立校验音乐既有安装激活、媒体任务并发、阅读进程返回、打包桥两方向阈值与独立壳隔离。 |
| V45-12 | L389 | 现 49/L1189 · W019 | `.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --base dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac` | 修文后执行既有检查，再按第 7 节做语义复核。核对 40 个文件的工单归属、链接与历史原文，根 README 双份零差异。脚本通过不能替代前 11 项。 |

<a id="q46"></a>

#### 46 跨报告去重、冲突仲裁与全局 Finding 总库

[原篇](46_synthesis_dedup_and_conflict_resolution.md) · 第 7 章 L707–713 · 第 8 章起于 L714 · 4 条发现 · 6 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L651 F46-01 | 治理 | L731交 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811-813`，L743交 `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:18-21` | 按全节核 |
| L652 F46-02 | 治理 | L756交 `tools/webtoapp/integration.py:96-100` | 按全节核 |
| L653 F46-03 | 治理 | L770交 `apps/android/build.gradle.kts:1618-1622`，L784交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90-91` | 按全节核 |
| L654 F46-04 | 治理 | L795交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:724-729` | 按全节核 |

> 以下是在授权开发机补齐输入、夹具和候选后才执行的建议。产品命令从产品根运行，表内引号按 PowerShell。未执行任何一项，拟建用例不可用或零命中均保留待验。设备仅使用隔离合成数据和已授权环境。各专题原 V 的其他断言继续保留。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V46-01 | L720 | 拟·放·限 49/L1207 · W001 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`，后者拟建。获授权后分别查 PR 和 Build 的 `gh run view $runId --json event,headSha,conclusion,jobs` | G345 全新工作区准备后才消费。错误引用、缺任一必需文件、准备失败均阻断，正常候选不因时序失败。无对应远端运行不销账 |
| V46-02 | L721 | 拟·机 49/L1208 · W023/W077 | `.\gradlew.bat :app:connectedDebugAndroidTest`，含拟增 RecoveryPresentationTest。按 V03-08、V04-07、V05-08 分别走冷主进程、预热、偏好故障、切换和旋转 | G019、G020 先恢复，镜像唯一发布，救援窗口无宿主直接订阅，普通浮窗不退化，未执行恢复时不自动换库 |
| V46-03 | L722 | 补·放 49/L1209 · 筛 拟048/拟048/核/类 · W048 | `.\gradlew.bat :app:testDebugUnitTest --tests "*AntigravityChannelHandoffTest" --tests "*RuntimeOpenGuardTest" --tests "*MaintenanceLeaseClockTest" --tests "*DoubaoAsrClientTest"`，前三项按原工单补建 | G121 双引擎按阶段留证，G340 身份不符不得交付。迟到与构造失败关闭恰一次，禁重发。G263、G268 另验墙钟跳变、负龄与来源切换 |
| V46-04 | L723 | 拟·机 49/L1210 · W024 | `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin`，再 `.\gradlew.bat :app:connectedDebugAndroidTest`，按 V21-01、V21-02 和 V01-07 分别保留原处理器及隔离候选资料 | 先取得原 37，再分验外键开启及关闭的 30→31 关联、旧库重开、DAO、identity hash、ObjectBox UID 与备份。任一不等停试验 |
| V46-05 | L724 | 补·包 49/L1211 · 筛 类 · W002/W028 | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:shell:assembleRelease`，另跑 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriDshControlsTest"`，随后串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 工坊固定来源和适配差异可审，独立壳无宿主接入。A/D 九项只有一份改动，分别留 UI 结果。以同变体实际签包重算差异。两条旧 P0 另用合成标记核日志及桥接可达性，未覆盖的路径不得销账 |
| V46-06 | L725 | 拟·放·限 49/L1212 · W064 | `cargo test --locked -p kiyori_core usage`，按 V40-03 补 JNI，另跑 `.\.venv\Scripts\python.exe -B -m unittest tools.android.test.test_audit_selection_coverage`（拟建）。正式投稿后由报告库维护者在报告库运行 `python -B -X utf8 tools/library.py check` | G315 三层协议证据一致，五类选测样例均含直达及约定消费者。按第 7 章重放归属、锁和 UID 差异反例。资料库检查只证明正式资料完整，不能替代本地交接表和产品验收 |

<a id="q47"></a>

#### 47 全局 ROI 优先级矩阵与分阶段打磨总排期图

[原篇](47_synthesis_priority_roadmap_and_roi_matrix.md) · 第 7 章 L275–290 · 第 8 章起于 L291 · 5 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L192 F47-01 | 治理 | L313交 `tools/android/select_targeted_tests.py:159-163` | 按全节核 |
| L193 F47-02 | 治理 | L327交 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:570-575` | 按全节核 |
| L194 F47-03 | 治理 | L342交 `apps/android/build.gradle.kts:1618-1622` | 按全节核 |
| L195 F47-04 | 治理 | L356交 `libraries/reader/app/build.gradle.kts:145-148` | 按全节核 |
| L196 F47-05 | 治理 | L369交 `settings.gradle.kts:35-40` | 按全节核 |

> 以下均为主开发机后续建议。使用产品仓根目录、项目 `.venv` 及受信输入，按表中次序逐条串行。标为拟增的夹具或测试方法须先落地并确认能被发现。命令是各阶段代表入口，完整断言仍逐项追踪源 V，不能用这 9 行冲销 388 项。仅在获准的隔离环境和合成数据上操作，不提交、不推送。设备、远端及真实服务证据分列。

> 交接时由 49 将命令展开为同 SHA、同输入、同断言的证据组，50 先锁写集和依赖再派工。复核发现原号失效时保留映射与失效原因，重新评分。任何尚未取得现场证据的条目继续保持 `verification_pending`。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V47-01 | L297 | 拟·放·限 49/L1226 · W001/W014 | M0。先 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`（后者拟增），再在准备好的 main 基准执行 `.\.venv\Scripts\python.exe -B ci/script/check_formal_readiness.py --repository . --require-main`。形成候选后另跑 `.\.venv\Scripts\python.exe -B ci/script/check_fresh_clone.py --repository .` | 冷工作区按正确引用准备后两份输入可读，缺任一仍拒绝。授权后对照两条实际运行的事件与候选树，PR 不套 main 限制，临时 clone 不替原树 |
| V47-02 | L298 | 补·放 49/L1227 · W003/W014 | M1。先 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_select_targeted_tests ci.test.test_pr_check`，再 `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt tools/example_packages/test_audit_packages.py`，审查输出后分别执行，扩展至 V38-01、02 | 宿主、两配套运行时和工具自身均入计划，回报同候选真实用例。整体验证仍覆盖删除、重命名、资源与六模块映射 |
| V47-03 | L299 | 补·放 49/L1228 · 筛 类 · W005 | M1。执行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_dependencies ci.test.test_toolpkg_sync`，随后 `.\gradlew.bat :app:testDebugUnitTest --tests "*BuiltInPackageMetadataContractTest"` | 在隔离根核验旧输入未覆盖、失败不污染正式目录，正式包内只含预期资源，缓存命中也核清单 |
| V47-04 | L300 | 拟·放·机 49/L1229 · 筛 拟004/拟006/拟010/拟007 · W004/W006/W007/W018 | M1。拟增夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriAccountTransitionTest" --tests "*DanmakuInputRestorationTest" --tests "*DocumentLogContractTest"`，随后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTransportPolicyTest"` | 本机清除失败可见，凭据草稿和日志中无合成标记。阅读受信样本通过、校验失败不直连。另依 B 复核两旧通路、系统与文件输出，缺调用证据单列。设备 Cronet 另验 |
| V47-05 | L301 | 拟·放 49/L1230 · 筛 类 · W020/W021/W030 | M2。扩展 `.\gradlew.bat :app:testDebugUnitTest --tests "*MessageProcessingDelegateTest"`，随后 `npm --prefix apps/web-chat run typecheck` 和拟增 `node apps/web-chat/scripts/check-turn.mjs --case interruption` | 注入最终写失败、首帧前断连与明确拒绝。没有空成功、二次 POST 或越会话结算。区分写入完成与后续朗读失败 |
| V47-06 | L302 | 拟·机 49/L1231 · 筛 拟022/拟022 · W022 | M2。补齐恢复测试后 `.\gradlew.bat :app:testDebugUnitTest --tests "*RestoreCommitProtocolTest" --tests "*RawRestorePlanTest"`，再于隔离设备 `.\gradlew.bat :app:connectedDebugAndroidTest`，逐项核 V05-01、V23-01 至 V23-05 | R09 未静默零替换，R10 坏副本零破坏，系统和原始导出均排除敏感项。恢复后数据库、WAL、绑定和题库双库同代，无法确认保留证据 |
| V47-07 | L303 | 拟·机 49/L1232 · 筛 类/类 · W024/W090 · 仪 核 | M2 固证，M5 对照。先 `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin --info`，再 `.\gradlew.bat :app:testDebugUnitTest --tests "*AgentProjectTest*" --tests "*ObjectBoxModelIdentityTest"`。拟增设备链测试后 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest` | 原 kapt 的 37 结构、30→31 关联、36 条迁移边及旧起点复核，先锁证据再测候选。生成物唯一，UID 不变。基准缺失或旧库未证则 01-F 不启动 |
| V47-08 | L304 | 补·机·测 49/L1233 | M3、M4。先 `.\gradlew.bat :reader:testDebugUnitTest --no-daemon --console=plain`，再 `.\gradlew.bat :app:testDebugUnitTest --no-daemon --console=plain`、`.\gradlew.bat :app:connectedDebugAndroidTest`。获准设备上用 `adb shell dumpsys activity services com.kiyori` 对照生命周期和本地 Perfetto 轨迹 | 无过滤核两池用例身份、无交集与跳过原因。按 03–20、30–33、36、40–43 原 V 验进程、JNI、焦点、帧、内存、功耗与回调。API 34–36、280dp、横竖屏、折叠、2.0×、RTL、七语与 TalkBack 矩阵逐格留证 |
| V47-09 | L305 | 现·包·测·限 49/L1234 · W090/W091 | M5。依次 `.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --phase m03`、`.\.venv\Scripts\python.exe -B ci/script/normalize_lint_baseline.py --check`、`.\gradlew.bat :app:lintDebug`，按 V01-10 测量，最后串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，再 `.\.venv\Scripts\python.exe -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 $expectedCert` | 证书摘要由独立受信基准提供。核架构和 Lint 差集、同变体总字节、包身份、签名、16 KiB、完整离线资产和原生回调。收缩构建另按 27 的 V 表验证。Debug 通过不能替代收缩、设备、文档或远端验收 |

<a id="q48"></a>

#### 48 全方案红线、状态所有权与兼容性红队总复核

[原篇](48_synthesis_redlines_and_compatibility_audit.md) · 第 7 章 L243–252 · 第 8 章起于 L253 · 7 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L153 F48-01 | 治理 | L274交 `tools/webtoapp/integration.py:79-83`，L288交 `tools/webtoapp/integration.py:88-91` | V48-01 |
| L154 F48-02 | 治理 | L301补 `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:786-790`，L315补 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1971-1976` | V48-02 |
| L155 F48-03 | 治理 | L330同 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:810-813`，L343交 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:318-321`，L356交 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:213-217` | V48-03 |
| L156 F48-04 | 治理 | L370交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90-91`，L381交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1401-1404`，L394交 `apps/android/build.gradle.kts:1618-1622` | V48-04 |
| L157 F48-05 | 治理 | L408同 `apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt:202-205`，L421交 `apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt:435-437` | V48-05 |
| L158 F48-06 | 治理 | L433交 `apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:308-313`，L448交 `apps/android/build.gradle.kts:562-564`，L460交 `apps/android/build.gradle.kts:588-590` | V48-06 |
| L159 F48-07 | 治理 | L472交 `.github/workflows/pr-check.yml:12-13`，L483交 `.github/workflows/android-build.yml:364-367`，L496交 `.github/workflows/android-build.yml:374-378` | V48-07 |

> 以下十组均未执行。命令只供后续获准的开发环境从产品根串行使用，Python 取项目虚拟环境，预置受审输入。新测试和校验接口随原单交付后再跑，缺脚本、样本、工具链、设备或授权均保留待验。仅用隔离副本与合成数据。实机、授权服务与远端 CI 的原篇验证仍由 49 登记，不随下表自动关闭。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V48-01 | L259 | 补·放 49/L1246 · W028/W075 | F48-01。`.\.venv\Scripts\python.exe -B -m unittest discover -s tools/webtoapp -p test_integration.py`，再 `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:shell:assembleRelease --no-daemon` | 24 项逐项留审阅决定，缺依据及多锚点拒绝，来源锁未漂移。独立壳无宿主类，宿主与模板分别过领域回归，未准入分支仍冻结 |
| V48-02 | L260 | 补·放 49/L1247 · 筛 类 · W072/W073/W074/W075/W076 | F48-02。`.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriDshControlsTest" --no-daemon`，再 `.\gradlew.bat :reader:testDebugUnitTest :webtoapp:testDebugUnitTest --no-daemon` | 复算 25、15、77、10、9 的集合关系，9 项无双写，预检独列。独立与嵌入窗口逐项核 280dp、2.0 倍字、RTL、单次回调、Back 来源及忙态屏障 |
| V48-03 | L261 | 补·机 49/L1248 · 筛 拟023 · W022/W023 | F48-03。补齐 03-D 和 05-D 夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*ProcessStartupPolicyTest"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest` | 覆盖主进程、阅读、工坊、修复、崩溃、Provider 先入与旧代延迟。未静默时替换零，恢复中断保留日记；救援无需启动故障主进程，无默认值冒充已确认 |
| V48-04 | L262 | 拟·机 49/L1249 · 筛 类 · W024 · 仪 核 | F48-04。`.\gradlew.bat :app:testDebugUnitTest --tests "*AgentProjectTest*"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest` | 先 KAPT 37，再迁移修复，再 Room KSP 隔离对照。外键开关、合法关系、身份和 DAO 一致，ObjectBox 版本及 UID 两件零差异，历史不全不放行相应边 |
| V48-05 | L263 | 拟·放 49/L1250 · W015/W089/W091 | F48-05。`.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --phase m03`，补 48-B 后 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_audit_retention_contract` | B 的 23 个声明、3 个文件和 23 个旧空叶按候选树重定，无整文件误删、无扩大目录、无批量改锁，BoundsPx 的真实消费者保持 |
| V48-06 | L264 | 补·放 49/L1251 · 筛 拟091 · W091 | F48-06。补 26-E 后 `.\gradlew.bat :app:testDebugUnitTest --tests "*BundledEmojiAssetContractTest*"`，再 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_asset_removal` | 同批对照分类、文件数、像素、MIME、旧备份恢复、授权和净载荷。独立检离线模型与模板。无证明不替换，Debug、Nightly、Release 分开记账 |
| V48-07 | L265 | 拟·放 49/L1252 · W001/W005/W013/W014 | F48-07。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution ci.test.test_android_dependencies ci.test.test_toolpkg_sync ci.test.test_gate_results` | 模拟冷检出、错误 gitlink、缺项、未授权事件、旧报告、测试混装及已有本地输入。全部异常正确阻断，主树输入不改、不上传、不写 issue。真实受信 CI 另验 |
| V48-08 | L266 | 现·包·机·限 49/L1253 · W008/W070/W071 | R48-01、04、05。`cargo +1.100.0 test --locked --workspace --all-features`，再 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，结合 V40-02–04 与 41 的实包验收 | 对应宿主、配套、壳分别核版本身份与生成来源，核 AIDL 旧客户端、JNI 主机与设备回调、16 KB 两层对齐。只生成主 Debug 不足以验配套或发行构建 |
| V48-09 | L267 | 补·放 49/L1254 · 筛 类/类/类 · W022 | R48-02、03、06。`.\gradlew.bat :app:testDebugUnitTest --tests "*MessageProcessingDelegateTest" --tests "*MemoryRepositoryCompatibilityTest" --tests "*BackupCompatibilityAndAtomicityTest"`，补齐 43-D 后 `node apps/web-chat/scripts/check-turn.mjs --case interruption` | 未知提交无重发，恢复仅同一响应，停止或切代后不覆盖新状态，工具闭合。再按 22、23、31–33 隔离夹具验双库、导出、控屏及凭据排除，跨域未验证不得整组通过 |
| V48-10 | L268 | 现 49/L1255 · W019 | R48-08、10。`.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --base dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`，若施工起点改变改用实际起点 | 45 的 40 个文件唯一归属，D30 不重复改。根 README 默认零差异，例外五项与双语人工预览齐备。目录只再生，历史、许可证与未验状态不被覆盖。静态检查、现场验收和正式入库各自记账 |

<a id="q49"></a>

#### 49 防退化自动化守卫与最小验证命令总矩阵

[原篇](49_synthesis_automated_guards_and_test_matrix.md) · 第 7 章 L139–1258 · 第 8 章起于 L1259 · 5 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L81 F49-01 | 治理 | 49 附 L5 `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:155-159` | V49-01、V49-02、V49-08 |
| L82 F49-02 | 治理 | 49 附 L19 `libraries/reader/app/build.gradle.kts:130-132`，49 附 L31 `libraries/reader/app/build.gradle.kts:144-148` | V49-03 |
| L83 F49-03 | 治理 | 49 附 L45 `tools/android/export_android.py:101-104`，49 附 L58 `tools/android/audit_android.py:530-534` | V49-04 |
| L84 F49-04 | 治理 | 49 附 L72 `tools/android/select_targeted_tests.py:159-163` | V49-05、V49-06 |
| L85 F49-05 | 治理 | 49 附 L86 `apps/android/build.gradle.kts:1300-1302` | V49-07 |

> 本篇新增八个治理验证单元，均未执行。不计入专项 388、汇总复验 25 或旧图 27。命令仅供后续具备受信输入的开发机使用。沿用第 7 章变量；拟建测试必须先交付，受限部分单独授权，任一必验缺失不放行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V49-01 | L1265 | 原前提 | F49-01、04。49-A 与 44-G 后，`& $py -B -m unittest -v ci.test.test_evidence_matrix ci.test.test_gate_results`。将受审 388 键索引作为只读外部输入，另分 25、8 与历史 UID | 388 唯一、逐条复位，G 的四个双项保持验收并集。故意漏一、重一、跨表混入、旧 SHA 或空计划均须拒绝。没有输入不能输出通过 |
| V49-02 | L1266 | 原前提 · 机 · 筛 类 | F49-01。22、32 原夹具就绪，执行 `.\gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest" --no-daemon --console=plain`，以 49-A 回放六条同命令记录，再按 V22-04、V22-07 补隔离设备结果 | 六条按各自 case 取证。缺等量错位、两次恢复或保密任一格只阻断相关项及其依赖。单份类 XML 不能使全部转绿 |
| V49-03 | L1267 | 原前提 · 筛 类 | F49-02。先 `.\gradlew.bat :reader:testDebugUnitTest --rerun-tasks --no-daemon --console=plain` 保存两池清单，再独立 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderPresentationTest" --rerun-tasks --no-daemon --console=plain`，49-B 后 `& $py -B -m unittest -v ci.test.test_evidence_identity` | 全量按当前任务图核两个互补集合、跳过与重复用例；定向只收当次 AGP XML。把旧热池 XML、缺目标或他模块过滤误标全量均须拒绝 |
| V49-04 | L1268 | 原前提 | F49-03。49-B 后 `& $py -B -m unittest -v ci.test.test_evidence_identity ci.test.test_android_audit ci.test.test_android_export`。受权环境按 C9 生成真实包，再在独立样本里交叉配错旁车、映射、受信证书及安装代 | 每种错配在正确阶段拒绝。真实 Debug、普通 Nightly、优化 Nightly 均有独立摘要，不同摘要不能共享安装或回调证据。缺许可保持待验 |
| V49-05 | L1269 | 原前提 | F49-04。02-A、38-A、44-F 后 `& $py -B -m unittest -v ci.test.test_select_targeted_tests ci.test.test_tool_test_targets ci.test.test_route_coverage`。以 C1 两种合法输入复跑，另用 `& $py -B tools/android/select_targeted_tests.py --base $baseSha settings.gradle.kts` 作参数负例 | 合法建议不触发测试；混用参数须以解析错误拒绝。三目录原 24 文件、共享契约的宿主与配套均有独立归属。空打印、只命中任一端、缺必跑集合均阻断 |
| V49-06 | L1270 | 原前提 | F49-04。待各原单交付，逐一执行 `& $py -B -m unittest -v $module`，对照上文 40 个原模块及 48-B 另项。补 44-H 后运行 `java ci/contract/GuardSuite.java --self-test` 和 `& $py -B -m unittest -v ci.test.test_contract_facts` | 24 个原缺口逐一核归属、实际方法和输入，旧 16 个保留，48-B 单列。删一模块、空夹具、反例未触发、目录写错或仅自测无候选事实均拒绝 |
| V49-07 | L1271 | 原前提 · 机 | F49-05。49-C 后 `& $py -B -m unittest -v ci.test.test_evidence_replay`。照 V01-10、V02-01、V17-02 分别采构建、测试、设备的独立对照 | 同口径可复算，混入历史 148 池、以任务时长冒充逐套排名、换机或缺失败轮均不产收益。缺设备仅保留未验分支 |
| V49-08 | L1272 | 原前提 · 限 | F49-01 至 05 端到端。44-A/B/F/G 完成后 `& $py -B -m unittest -v ci.test.test_formal_readiness ci.test.test_workflow_execution ci.test.test_gate_results`，输入确认后执行 C0。获准后按 V44-01 只读确认 PR、Build 各自现有运行 | 冷检出先验证引用、备齐两输入、完整 readiness，再准入消费；错对象、任一文件缺失、越权交付、工坊上游写入或 21-B 前尝试 01-F 均不得放行。B 两旧 P0 缺任一独立证明时该链仍未验。无远端运行不得签收 |

<a id="q50"></a>

#### 50 面向后续主开发机实施期的《无冲突可执行工单总集》

[原篇](50_synthesis_execution_work_orders.md) · 第 7 章 L1444–1646 · 第 8 章起于 L1647 · 5 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L97 F50-01 | 治理 | 正文 `.github/workflows/pr-check.yml:36`，附录待接 | 按全节核 |
| L98 F50-02 | 治理 | 正文 `tools/webtoapp/configure_build.py:63`，附录待接 | 按全节核 |
| L99 F50-03 | 治理 | 正文 `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:251`，附录待接 | 按全节核 |
| L100 F50-04 | 治理 | 正文 `tools/android/select_targeted_tests.py:150–163`，附录待接 | 按全节核 |
| L101 F50-05 | 治理 | 正文 `apps/android/build.gradle.kts:1617–1622`，附录待接 | 按全节核 |

> 以下八项只登记本篇跨单验收，不把原 V 的数量累加进来。沿第 7 章执行前置，新增脚本和测试须先经审查落地。远端运行需另有授权且已产生对应记录。

> 每项返回候选、原 F/V、前置、实际命令、退出状态、有效样本与脱敏摘要。已获准形成候选提交后运行 `.\.venv\Scripts\python.exe -B ci/script/check_fresh_clone.py --repository .`，它只证明提交树。处理状态分别记录已验范围、失败、撤回及缺失现场，不能由本篇静态完成状态推定产品已修复。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V50-01 | L1653 | 原前提 | 冷检出。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`，再执行 `gh run view $runId --json event,headSha,conclusion,jobs` | W001 两条获准流程逐一核候选 SHA、固定终端对象、硬检查。错误引用、缺任一必需文件及未授权来源均阻断，外来 PR 权限无扩大 |
| V50-02 | L1654 | 原前提 | 映射与写锁。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_evidence_matrix ci.test.test_evidence_identity ci.test.test_evidence_replay`，再执行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_select_targeted_tests ci.test.test_tool_test_targets` | 以第 7 章合成映射反例和真实交接表分别复核，201 主组、202 高优 F、20 旧 ID、10 个汇总 P1 不漏，91 张卡前置无环，796 条路径在开发机实物也互斥。错候选和空执行不通过 |
| V50-03 | L1655 | 原前提 · 包 | 生成与独立壳。`.\.venv\Scripts\python.exe -B -m unittest discover -s tools/webtoapp -p test_integration.py`，再执行 `.\gradlew.bat :buildSrc:test :webtoapp:testDebugUnitTest :webtoapp:shell:assembleDebug --no-daemon` | 五单 24 处和两份来源锁零直接写，锚点漂移拒绝，重复生成一致，壳不携宿主。越界提案冻结，不以构建绿灯销账 |
| V50-04 | L1656 | 原前提 · 机 · 筛 拟022/拟022 | 恢复联合验收。`.\gradlew.bat :app:testDebugUnitTest --tests "*RestoreCommitProtocolTest" --tests "*OwnerMaintenanceTest" --no-daemon`，再执行 `.\gradlew.bat :app:connectedDebugAndroidTest --no-daemon` | 合成副本和隔离设备。W022、W023 逐进程测早期访问、撤权、未静默、末件损坏、跨代回写与中断恢复。证据不足零替换，恢复窗不唤起故障 owner |
| V50-05 | L1657 | 原前提 · 机 · 仪 核 | 数据库与生成器。`.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin --no-daemon`，再执行 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest" --no-daemon` | 先取原 kapt 37 基准，核父子引用、旧样本逐边及同版重开。再分别验迁移、类型化任务和单变量处理器，结构、UID、身份与读回不等价则撤实验 |
| V50-06 | L1658 | 原前提 · 机 | 真实运行边界。`.\gradlew.bat :app:testDebugUnitTest :reader:testDebugUnitTest :nightmare:testDebugUnitTest --no-daemon`，再执行 `adb shell dumpsys window displays` | 补齐 V47-08、V48-02 和 V48-09 的授权真机矩阵，280dp、横屏、2.0 倍字号、RTL、读屏、焦点、跨进程返回逐项记录。A 九处单写，D 只补验。合成标记不落日志或恢复态 |
| V50-07 | L1659 | 原前提 · 限 | 多栈与副作用。`node apps/web-chat/scripts/check-turn.mjs --case interruption`，再执行 `.\gradlew.bat :app:testDebugUnitTest :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest --no-daemon` | 另按 X、F、I 与扩展命令逐栈取证。未知不重发，拒绝有提示，终态不重复，JNI 持有归还守恒，真实服务与模型缺失部分独立挂起 |
| V50-08 | L1660 | 原前提 · 包 | 终包与交付。`.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --base $baseSha`，再执行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 按终包检查实物与签名，分别核 Nightly、Release、离线、ABI、ZIP、ELF、白名单和旧数据回读。候选提交存在后再核新鲜克隆，资源与测试收益按同条件配对，不补写历史通过 |

<a id="q51"></a>

#### 51 阅读分页、字符边界与语义位置回读

[原篇](51_reader_pagination_semantic_offsets.md) · 第 7 章 L196–208 · 第 8 章起于 L209 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L102 F51-01 | G372 | L230交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt:267-270`，L243交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcher.kt:36-40` | V51-01、V51-08 |
| L103 F51-02 | G373 | L257交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentation.kt:25-28`，L270交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentation.kt:16-20` | V51-02 |
| L104 F51-03 | G374 | L284交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:3156-3158`，L296交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelection.kt:59-63` | V51-03 |
| L105 F51-04 | G375 | L310交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1272-1275`，L323交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2105-2109` | V51-04 |
| L106 F51-05 | G376 | L337交 `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCase.kt:25-29` | V51-05 |
| L107 F51-06 | G377 | L351交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1277-1279`，L363交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:137-140` | V51-06 |
| L108 F51-07 | G378 | L376交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1280-1285`，L391交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:154-159` | V51-07 |

> 以下命令全部未执行。每项均以获准的隔离开发副本、固定 JDK/SDK/Gradle、gitlink 和必要本机输入可用为前提，产品根下运行。除已列在源码中的原有断言外，各行新增边界样例均为拟建、当前不存在。V51-04 与 V51-07 引用的 ReaderSearchWindowTest 整类待建。只使用合成材料，先复核基线失败再看候选，不能将已有套件通过等同新增样例通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V51-01 | L215 | 原前提 · 补 · 筛 类/类 | F51-01，51-C/F，补齐检索与点击共用夹具 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*SearchContentRepositoryTest" --tests "*ReaderSearchMatcherTest"` | 同词三处、前项被改、非同词前缀插入、末 LF、正则全文与孤立片段。通过为确认原目标或明确拒绝歧义，纯平移仍成功。错选 5、跨域着色、正则假命中即失败。 |
| V51-02 | L216 | 原前提 · 筛 类/类 | F51-02，51-B/F，补原串到显示段映射断言 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTitleSegmentationTest" --tests "*ReaderSemanticContractTest"` | 距离 2，甲😀乙、甲e 加 U+0301 再加乙、甲乙丙丁，分隔符夹空格与多行标题。无孤立代理，丁到 4，已有合法分段和正文位置不变方通过。断簇或漂移即失败。 |
| V51-03 | L217 | 原前提 · 筛 类/类/类 | F51-03，51-D/F，补可控宽度及选区夹具 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderLayoutMathTest" --tests "*ReaderSelectionTest" --tests "*ReaderSearchMatcherTest"` | 第 2 章宽数组、音标独占宽度与零宽两组、完整及半个 😀。精确检索范围不变，交互选区按实际元素完整映射、无半代理方通过。颜色与手柄指向不同元素即失败。 |
| V51-04 | L218 | 原前提 · 筛 类/类/核 | F51-04，51-D/F，补书签草稿及保存调用计数 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderSelectionTest" --tests "*ReadBookDomainSplitBoundaryTest" --tests "*ReaderSearchWindowTest"` | 滚动 A90 ↔ B0，下一章单独选择、同章跨栏、标题混选、图文混选。不可表示时保存零次且可复制，合法单章已确认后只保存一次、重排可回读方通过。错章或无提示截短即失败。 |
| V51-05 | L219 | 原前提 · 筛 类/类 | F51-05，51-A，补重叠与同分确认样本 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*RelocateMarkingTargetUseCaseTest" --tests "*ReaderSemanticContractTest"` | 旧 8、三字片段与四个重复字，再加前后文能区分的对照。并列返回 null，唯一上下文胜者正确才通过。自动选 0 或漏唯一项均失败。 |
| V51-06 | L220 | 原前提 · 筛 类/类/类 | F51-06，51-B/E/F，必须由真实 parser 生成起点 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderSingleImageTest" --tests "*ReaderPageNavigatorTest" --tests "*ReaderChapterPaginationSnapshotTest"` | 单图样式、显示标题、首字 0，单栏切双栏再切回。标题落标题页，正文 0 落正文页，原快照仍按正文查询才通过。任何一侧串页即失败。 |
| V51-07 | L221 | 原前提 · 补 · 筛 核/类/类 | F51-07，51-E/F，拟建可控批次测试类与窗口观察者 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderSearchWindowTest" --tests "*ReaderPartialPagePolicyTest" --tests "*ReaderSelectionLifecyclePolicyTest"` | 目标 120，已到 80，邻章先完，后送旧任务与有效页。先不发布错误目标及半章快照，到齐只投递一次，主动退出后零补发才通过。只在最后纠正也算失败。 |
| V51-08 | L222 | 原前提 · 机 · 包 · 筛 类/类/类/类 | F51-01 至 07 联验，51-F 汇合后，需另获设备许可与预置离线测试书 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderPaginatorTest" --tests "*ChineseLineBreakerTest" --tests "*ReaderDoublePageTest" --tests "*ContentProcessorSemanticIntegrationTest"`，再 `.\gradlew.bat :app:assembleDebug` | 隔离设备用已核准候选打开第 2 章样本，切字号、单/双栏和旋转，保存后退出重开，线下核对搜索、选区、书签与章内字符。普通内容各次身份相同，异常保持未决，无额外网络或数据转换才通过。误跳、空进度覆盖、旧任务抢回均失败。单纯构建不构成现场通过。 |

<a id="q52"></a>

#### 52 阅读翻页手势、仿真卷页与取消结算

[原篇](52_reader_page_turn_state.md) · 第 7 章 L120–131 · 第 8 章起于 L132 · 4 条发现 · 6 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L80 F52-01 | G379 | L149交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:371-372`，L160交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:517-520`，L173交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1038-1039` | V52-01、V52-02、V52-06 |
| L81 F52-02 | G380 | L184交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:958-963`，L199交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:557-558` | V52-03 |
| L82 F52-03 | G381 | L210交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:815-819`，L224交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:792-794` | V52-04 |
| L83 F52-04 | G382 | L236补 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:3112-3115`，L249交 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:2309-2311` | V52-05 |

> 从产品根运行的候选入口见 `settings.gradle.kts:35,52-54`。J 需要具备工程规定的 JDK、Android SDK 和本地依赖，新增类须由相应工单先建，当前不存在。D 另需已授权的 Android 设备、有效 AndroidJUnit4 runner、GLES2 和可读回画面。以下均未执行，零发现测试、被跳过、缺环境或未到指定阶段都不通过验收。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V52-01 | L138 | 原前提 · 补 · 筛 核/类/类 | F52-01/02 · 52-A。J，拟建 ReaderTurnWindowTest。800×1200 的 A/B/C，原页装饰重包、布局代加一、目标换章与同章占位转实页。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnWindowTest" --tests "*ReaderPageNavigatorTest" --tests "*ReaderCommittedTurnPolicyTest"` | 合法重包与预期邻章交接放行，旧布局、异目标和过期序号拒绝。反例放行或合法回声被挡即失败 |
| V52-02 | L139 | 原前提 · 补 · 筛 核/类 | F52-01 · 52-B。J，拟建 ReaderTurnInterruptionTest。覆盖、滑动、视差、淡入、三种卷页在首帧、半程、结束前分别插入同号变宽、变高、仅布局代变化、切模式与新 DOWN。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnInterruptionTest" --tests "*ReaderPageTransitionTest"` | 同代中断或自然结束各一次，失效或取消零次，末帧到达后位移清零。空按推进、旧方向挂起或回闪失败 |
| V52-03 | L140 | 原前提 · 补 · 筛 核/类/类 | F52-02 · 52-B。J，拟建 ReaderTurnInterruptionTest。自动阅读普通与墨水屏各在长拖中到点，另测外部按键、语义动作和被消费的 MOVE。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnInterruptionTest" --tests "*ReaderAutoPagePolicyTest" --tests "*IosCurlTurnTest"` | 自动 A→B 后旧 UP 无回调，反向拖回和被截取消不前进。重新按下独立翻 C 才可达。旧 UP 到 C、双重取消启动或误触点击失败 |
| V52-04 | L141 | 原前提 · 补 · 筛 核/类/类 | F52-03 · 52-B。J，拟建 ReaderTurnDispatchTest。固定 Flow 先滚动后无动画，再切 Google、iOS、覆盖和滚动，逐次注入前后按键。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnDispatchTest" --tests "*ReaderGestureSettingsPolicyTest" --tests "*ReaderScrollStateTest"` | 仅一订阅。NONE 同步一次，滚动按保留行步距，忙时无额外提交。旧等待、方向错、单键重复或卷页误作滚动失败 |
| V52-05 | L142 | 原前提 · 补 · 筛 核/类/类 | F52-04 · 52-B/C。J，拟建 ReaderTurnStackTest。合成首章、中章、末章和仅含当前占位窗，邻页延迟或拒绝，双向拖动停帧及回弹。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnStackTest" --tests "*PageCurlGeometryTest" --tests "*GoogleCurlGeometryTest"` | 无业务邻章且无邻页时零提交，有邻章无页时纸面仍可见，拒绝不写进度，真实目标按原方向显示一次。露底、越章或错误边界失败 |
| V52-06 | L143 | 原前提 · 补 · 机 | F52-01/04 · 52-B/C。J+D，先独立运行 `.\gradlew.bat :reader:testDebugUnitTest --no-daemon`，再 `.\gradlew.bat :reader:connectedDebugAndroidTest --no-daemon`。核现有 GoogleCurlRendererDeviceTest、IosCurlRendererDeviceTest 与拟增重复关闭断言。320×480、480×320 正反各 20 轮，另在授权阅读界面冷捕获时变尺寸和离页 | 全量中拟建四类均有本轮结果。设备端点和取消色块正确、恢复 EGL、重入可用，画布退出不再取图或提交。任一缺报、旧帧复现、残留绑定或额外回调均失败 |

<a id="q53"></a>

#### 53 本地书籍多格式导入、章节寻址与重开

[原篇](53_reader_local_import_formats.md) · 第 7 章 L169–175 · 第 8 章起于 L176 · 11 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L87 F53-01 | G383 | L200交 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:326-330`，L214交 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:256-260` | V53-01 |
| L88 F53-02 | G384 | L228交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:430-433`，L241交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:609-613` | V53-02 |
| L89 F53-03 | G385 | L255交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/import/local/ImportBookViewModel.kt:198-203`，L270交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt:45-49` | V53-03 |
| L90 F53-04 | G386 | L284交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:425-431`，L300交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:449-452` | V53-04 |
| L91 F53-05 | G387 | L313交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:122-126` | V53-05 |
| L92 F53-06 | G388 | L327交 `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF8Book.kt:119-122`，L340交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:256-260` | V53-06 |
| L93 F53-07 | G389 | L354交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:414-417`，L367交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:145-149` | V53-07 |
| L94 F53-08 | G390 | L381交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:208-212`，L395交 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:896-900` | V53-08 |
| L95 F53-09 | G391 | L409交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt:19-23`，L423交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt:35-39` | V53-09 |
| L96 F53-10 | G392 | L437交 `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF6Book.kt:123-127` | V53-10 |
| L97 F53-11 | G393 | L451交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:217-220`，L464交 `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt:66-69` | V53-11 |

> 下列 11 个测试类均为拟建，当前不存在。共同前提为另行批准实测、在产品根备好锁定工具链和离线依赖、完成对应夹具并隔离个人书库。命令供实施阶段使用，本次均未执行。Robolectric 只验逻辑。涉及真实 SAF、PFD、页图及进程重启的项目，另需在已授权隔离设备用相同副本走第 2 章入口，关闭页面后重开，再正常退出并重启进程，按同行标准独立判定。无现场证据维持待验。

> 基线复查另用现有类 `.\gradlew.bat :reader:testDebugUnitTest --tests "io.legado.app.model.localBook.*" --tests "*ReaderDocumentReadTest" --tests "*BookHelpChapterCacheTest" --no-daemon --console=plain`。对照原 6 个本地解析类、文档及缓存两类的结果，保留原始夹具。新增测试数量另列，不能用拟建类替代历史回归。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V53-01 | L182 | 原前提 · 筛 核 | F53-01 · 53-A · 可丢弃的可写 TXT 副本与只读提供方 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*TxtSourceCommitTest" --no-daemon --console=plain` | 后文 1 MiB 前后各差 1 字节，正文增、减、等长，注入短读写和提交失败。通过须未编辑段逐字节相等，冷开偏移正确，拒绝时原件未变且不报成功。任一丢字、标题先提交或只改缓存伪装写回即失败 |
| V53-02 | L183 | 原前提 · 筛 核 | F53-02 · 53-B · 合成无图归档与独立文件、SAF 目标 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*ArchiveImportCommitTest" --no-daemon --console=plain` | 两子目录同名、已有同名原件、唯一短名、复制中断后重放。通过须唯一目标可重开，冲突零写，失败后旧文件和旧条目仍可读。任一已有目标缩短或重复发布即失败 |
| V53-03 | L184 | 原前提 · 筛 核 | F53-03 · 53-B · 临时 Room、可调授权的双目录和文档入口 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalRebindIdentityTest" --no-daemon --console=plain` | A 可读、A 确认缺失、暂失权、B 损坏及目标已占五组。通过须点击可读同名副本不迁 A，唯一确认失效才迁且重建，失败后恢复权限仍可读 A，文档按键复用。串书、错进度或失败迁键即失败 |
| V53-04 | L185 | 原前提 · 筛 核 | F53-04 · 53-C · 固定编码、规则与阈值的临时输入 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*TxtSplitBoundsTest" --no-daemon --console=plain` | UTF-8 无 BOM 的 8,999、9,000、9,001 字节，另测 BOM、GB18030、UTF-16LE/BE、跨 512,000 字节和代理对。通过须可读区间单调、末端等于实际 EOF，重开无错字。越界、丢尾、假补零或断码即失败 |
| V53-05 | L186 | 原前提 · 筛 核 | F53-05 · 53-C · 可控短跳过、短读和 available 的输入流 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*TxtWindowReadTest" --no-daemon --console=plain` | 顺逆读恰邻 8 MiB 窗口、跨窗、估值零、提前 EOF。通过须足量输入与独立原文切片一致，缺字节时明确失败且旧缓冲不发布。不完整缓存、越界或错位即失败 |
| V53-06 | L187 | 原前提 · 筛 核 | F53-06 · 53-D · 自制可读 KF8 与双格式容器 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*Kf8LastSectionTest" --no-daemon --console=plain` | 同节两锚、末章非零 off、单节无后继、卷头 skip、非法下一地址。通过须末段标志一次，卷头合法为空，非法非空引用明确报错。漏首段、重复或错误被当末章即失败 |
| V53-07 | L188 | 原前提 · 筛 核 | F53-07 · 53-E · 现有 EPUB 2/3 资源及自制多文件导航 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*EpubCrossResourceTest" --no-daemon --console=plain` | 两文件复用 end、同页起止、无导航有 spine、两者全空。通过须正文和呈现边界一致，跨页尾句保留，空目录明确拒绝。裁掉尾句、吞入下章或空表成功即失败 |
| V53-08 | L189 | 原前提 · 筛 核 | F53-08 · 53-A · 可人工令资源读取一次失败的临时 EPUB · `.\gradlew.bat :reader:testDebugUnitTest --tests "*EpubCacheFailureTest" --no-daemon --console=plain` | 先断读再恢复，分别留空白卷头、真实同前缀文本和旧编辑 nb。通过须失败时不落诊断正文，恢复重开显示原文并保留真实历史内容。错误固化、误删或把取消记成功即失败 |
| V53-09 | L190 | 原前提 · 筛 核 | F53-09 · 53-F · 同址可替换的四格式样本及临时 Room · `.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalFormatRevisionTest" --no-daemon --console=plain` | UMD 两章变三章、PDF 10 页变 11 页、EPUB 与 MOBI 同标题换正文，另测同址未变。通过须明确重导后热开冷开目录和正文同代，原键与进度保留。旧页图、过期目录或重复建书即失败 |
| V53-10 | L191 | 原前提 · 筛 核 | F53-10 · 53-D · 来源清楚且确认在既有支持范围的 KF6 对照样本 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*Kf6SectionMapTest" --no-daemon --console=plain` | 无分页无 NCX、仅 NCX、正常分页、空文本、Windows-1252 和 UTF-8。通过须已支持样本首尾标志完备、空输入明确拒绝。有效书丢节或假造成功即失败，缺符合合同样本保持待验 |
| V53-11 | L192 | 原前提 · 机 · 筛 核 | F53-11 · 53-F · 计数提供方及另行授权的隔离设备 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalInputLifetimeTest" --no-daemon --console=plain` | 百次重开、UMD 坏头、PDF 构造失败、持 EPUB 图片流切书、MOBI 交替。通过须探测流逐次归还，使用中的流可读，退出排空后计数回基线。提前关闭、未归还或依赖强制 GC 即失败 |

<a id="q54"></a>

#### 54 书源解析、链式规则与分页去重

[原篇](54_reader_rule_extraction.md) · 第 7 章 L163–175 · 第 8 章起于 L176 · 8 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L94 F54-01 | G394 | L198交 `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:314-317`，L211交 `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:210-213` | V54-01、V54-02 |
| L95 F54-02 | G395 | L224交 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:84-89`，L239交 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:113-117` | V54-03 |
| L96 F54-03 | G396 | L253交 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:92-96`，L267交 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:121-125` | V54-05 |
| L97 F54-04 | G397 | L281交 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:184-186`，L293交 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:204-209` | V54-06 |
| L98 F54-05 | G398 | L308交 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:295-298`，L321交 `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:168-171` | V54-04 |
| L99 F54-06 | G399 | L334交 `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:133-138`，L349交 `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:801-805` | V54-07 |
| L100 F54-07 | G400 | L363交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:222-225` | V54-08、V54-09 |
| L101 F54-08 | G401 | L376交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:188-191`，L389交 `libraries/reader/app/src/main/java/io/legado/app/data/entities/BookSource.kt:240-243` | V54-09 |

> 以下命令均为后续建议，本次没有执行。共同前提为另行获准的 Kiyori 根目录、匹配工具链、离线 Gradle 和 Android 测试依赖已缓存、阻止实际网络、无真实用户数据。A 至 D 的四个测试类目前均不存在，需先按第 5 章补建。每项只用内存及隔离副本，每例至多 4 个声明页、2 个正文并发工作项、3 个来源，脚本只做本地短字符串转换。越界访问直接使夹具失败。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V54-01 | L182 | 原前提 · 补 · 筛 核 | A / F54-01，拟建类就绪。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*RuleChainParityTest" --no-daemon` | NativeObject 及手工构造的 LinkedTreeMap，单键、两段文本、两段列表和空字段。首段保持旧值，双段按序各一次且尾段可见为通过。跳段、重复执行或行间带入旧键为失败 |
| V54-02 | L183 | 原前提 · 补 · 筛 类/类/类/核 | A / F54-01，原三类加拟建类。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*AnalyzeRuleFastPathReproTest" --tests "*AnalyzeUrlPagingTest" --tests "*RelatedBooksTest" --tests "*RuleChainParityTest" --no-daemon` | 同一组两项书名，以 HTML、JSONPath、XPath、捕获组和本地 JS 输入列表、详情、目录和正文。分别断言空串、空集合、空 init、无正文、章节空值读父键、换项后读本项。旧 10 例及新矩阵全过才通过，任一空值分类变化或脚本多执行均失败 |
| V54-03 | L184 | 原前提 · 补 · 筛 核 | B / F54-02，拟建类和页队列。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*TocPageIdentityTest.redirect*" --no-daemon` | A 指向 B，B 的响应基址改变，下一项为相对 C，C 回到 A。三次取回后停止，原始 url 保留，章和 C 落在新基址为通过。再请求 A、沿旧目录寻址或改动未跳转对照为失败 |
| V54-04 | L185 | 原前提 · 补 · 筛 核 | B / F54-05，拟建类和临时 Room。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*TocPageIdentityTest.metadata*" --no-daemon` | 同序同名换链接、同键新提取优先、原键缺项和无旧行。新章不接旧图或变量，合格旧值可读，内存与重载相符为通过。换章继承、旧串覆盖新键、旧数据无法解释仍替换目录为失败 |
| V54-05 | L186 | 原前提 · 补 · 筛 核 | C / F54-03，拟建类与声明页表。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*ContentPageCommitTest.pages*" --no-daemon` | A 给 A、B、B、下章 C，另测仅 B 再回 A、异址相同文本、缺体与空白。合法 A、B 各一次，枚举不递归，异址同文保留，缺体明确失败为通过。混章、重页、半章误存或新增请求均失败 |
| V54-06 | L187 | 原前提 · 补 · 筛 核 | C / F54-04，拟建类与同键旧章。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*ContentPageCommitTest.title*" --no-daemon` | 合成标题非空，分别关闭保存、最终替换为空、标题后取消、成功保存。前三项不改旧行，成功项按原流程保存且标题阶段一次为通过。标题抢先落表、失败后改旧值或吞取消为失败 |
| V54-07 | L188 | 原前提 · 补 · 筛 核 | C / F54-06，拟建类及完成屏障。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*ContentPageCommitTest.variables*" --no-daemon` | B、C 写同一短键，交换响应完成次序并与并发度 1 比较。按页序输出、最终键与子内容一致且取消后无迟到发布为通过。只保证正文顺序或分支间键值漂移为失败 |
| V54-08 | L189 | 原前提 · 补 · 筛 核 | D / F54-07，拟建类及校验依赖替身。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*SourceCheckSampleTest.volume*" --no-daemon` | 仅卷头、一章、两章，分别开关正文。关时不取样，开时无可读项明确目录失败，一章保留自身边界，两章取次章为通过。空集合抛错、错标网站或访问卷头为失败 |
| V54-09 | L190 | 原前提 · 补 · 筛 核 | D / F54-08、F54-07，拟建类及可控时钟。`.\gradlew.bat :reader:testDebugUnitTest --offline --tests "*SourceCheckSampleTest" --no-daemon` | 仅搜索且链接空、只有有效发现、发现未产出地址、保存异常、父取消与本次限时分批测。零可执行样本不计成功，有效发现可成功，保存失败与超时、取消分开，每项终态唯一为通过。错分组、重复计数、取消后补成功或详情含原始值为失败 |

<a id="q55"></a>

#### 55 离线章节队列、公平调度与缓存对账

[原篇](55_reader_offline_queue.md) · 第 7 章 L147–154 · 第 8 章起于 L155 · 10 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L103 F55-01 | G402 | L177交 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:389-391`，L189交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:816-820` | V55-01 |
| L104 F55-02 | G403 | L203交 `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:285-288`，L216交 `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:331-336` | V55-02 |
| L105 F55-03 | G404 | L231交 `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:238-241`，L244交 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:503-506` | V55-03、V55-11 |
| L106 F55-04 | G405 | L257交 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:316-321` | V55-04 |
| L107 F55-05 | G406 | L272交 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:361-365`，L286交 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:409-413` | V55-05 |
| L108 F55-06 | G407 | L300交 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:394-398`，L314交 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:758-762` | V55-06 |
| L109 F55-07 | G408 | L328交 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:772-775`，L341交 `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:884-889`，L356交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:680-683` | V55-07 |
| L110 F55-08 | G409 | L369交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:800-803`，L382交 `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ChangeBookSourceUseCase.kt:104-109` | V55-08 |
| L111 F55-09 | G410 | L397交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt:201-204`，L410交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt:82-87` | V55-09 |
| L112 F55-10 | G411 | L425交 `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:188-191`，L438交 `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:535-539` | V55-10 |

> 均未执行。以下命令以产品根为工作目录，前提是后续明确允许测试、Windows 的 Android 工具链及依赖已齐备。第 5 章标为拟建的类在当前基线不存在，须先落地。既有类中的新增场景也未实现。每条须核实测试结果包含指定用例，零用例或环境不齐保持待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V55-01 | L161 | 原前提 · 补 · 筛 核 | F55-01，55-D 拟建启动替身 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheDispatchReceiptTest"` | 缺书、正常、拒绝启动及第二本拒绝。仅真实接受项进计数，失败可见；误报整批、自动重放或恢复失败解冻即失败。 |
| V55-02 | L162 | 原前提 · 补 · 筛 核/类 | F55-02，55-B 拟建查询屏障 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheCoordinatorOrderTest" --tests "*ExplicitCacheBookFifoTest"` | 并发 1、8，A 先收晚查，B 先就绪，C 预读。A 有资格时先派，主动暂停后 B 前进，有在途时恢复 A 移尾。越序、饥饿或误杀 C 即失败。 |
| V55-03 | L163 | 原前提 · 补 · 筛 核 | F55-03，55-C 拟建服务夹具 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheBookCommandTest"` | 首个请求出缓冲后暂停、取目录中移除、暂停后明确恢复。冻结期间零新运行，取消后零旧代写入，恢复一次；提前完成等待者或静默解冻即失败。 |
| V55-04 | L164 | 原前提 · 筛 类/类 | F55-04，55-A 扩既有暂停类 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheBookModelResumeTest" --tests "*CacheDownloadQueueParityTest"` | i 暂停，分别发 Single、Indices、Range 覆盖 i 和 j。仅 j 可调度，手动恢复 i 一次。误启动、重复计数或漏 j 即失败。 |
| V55-05 | L165 | 原前提 · 补 · 筛 核/类 | F55-05，55-A 拟建假时钟 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheChapterAttemptTest" --tests "*CacheRetryBackoffTest"` | i 失败后 500 ms 完成 j，再试双章错峰失败。普通失败首次 1 秒、下次 2 秒退避分别结束后可领，第三次失败终结。提前摘书、取消后复活或多记终态即失败。 |
| V55-06 | L166 | 原前提 · 补 · 筛 核/类 | F55-06，55-A 拟建旧回调屏障 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheChapterAttemptTest" --tests "*CacheBookPendingReadRequestTest"` | 查询中抢读、同章等待式读取、先恢复再交旧取消、预读升级。每代一个正文写者，旧取消不改新代，读请求标志合并一致；任一错配即失败。 |
| V55-07 | L167 | 原前提 · 补 · 筛 核/类 | F55-07，55-D/E 拟建隔离目录 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheOfflineReadbackTest" --tests "*BookImageFileStoreTest"` | 新旧布局、零字节、截短写、在线无引用图和已保留图。合格件断网重读一致，缺引用补齐后才完成。跳过空件、误删旧件或损图通过即失败。 |
| V55-08 | L168 | 原前提 · 补 · 筛 核 | F55-08，55-C/F 拟建写者与事务屏障 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheBookMutationTest"` | 30 秒超时、无任务、图片占用、删书、换源同索引异 URL、事务失败。只在静默时提交，失败保留原书，旧代无迟写。假删除成功或错误复用即失败。 |
| V55-09 | L169 | 原前提 · 补 · 筛 类/核 | F55-09，55-E 扩既有规则并拟建文件夹具 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheMaintenanceRulesTest" --tests "*CacheOfflineReadbackTest"` | 扫描后合法化、重新占用、未知目录、images、空目录表和已确认孤章。仅最后一项可删，按实件核减。误删或错误计数即失败。 |
| V55-10 | L170 | 原前提 · 补 · 筛 核/核 | F55-10，55-B/C 拟建调度计数 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheCoordinatorOrderTest" --tests "*CacheBookCommandTest"` | 固定时钟等待目录，另使最后一章在摘要节流窗口结束。无空派发，结束时调度退出，新请求照常启动。重复空转或旧 stop 结束新命令即失败。 |
| V55-11 | L171 | 原前提 · 补 · 机 · 筛 核/核/核 | F55-03、07、08，55-C/E/F 拟建重建用例，另需获准的隔离设备与合成数据 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*CacheBookCommandTest" --tests "*CacheOfflineReadbackTest" --tests "*CacheBookMutationTest"` | 先重建服务和内存 owner，分别给空 Intent、旧索引与有效重投。再在设备记录实际投递与离线重开，区分停服、系统回收和用户停止。只认现有文件及可证实的同代请求；无证据续发、默认第零章、错误宣称恢复或丢已存正文均失败。仅 JVM 通过不结设备项。 |

<a id="q56"></a>

#### 56 WebDAV 阅读进度、多端冲突与同步回执

[原篇](56_reader_webdav_progress.md) · 第 7 章 L143–151 · 第 8 章起于 L152 · 10 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L74 F56-01 | G412 | L174交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1162-1165`，L187交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2664-2667` | V56-01 |
| L75 F56-02 | G413 | L200交 `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:432-435`，L213交 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:883-888` | V56-02 |
| L76 F56-03 | G414 | L228交 `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:132-135`，L241交 `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:173-176` | V56-03 |
| L77 F56-04 | G415 | L254交 `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:414-416` | V56-04 |
| L78 F56-05 | G416 | L266交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1127-1130`，L279交 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:743-748` | V56-05 |
| L79 F56-06 | G417 | L294交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:328-332`，L308交 `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:914-915` | V56-06、V56-11 |
| L80 F56-07 | G418 | L319交 `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:416-421` | V56-07 |
| L81 F56-08 | G419 | L334交 `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:461-464`，L347同 `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:380-383` | V56-08 |
| L82 F56-09 | G420 | L360交 `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:323-326`，L373交 `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:374-376` | V56-09 |
| L83 F56-10 | G421 | L385交 `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:253-256`，L398交 `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:455-460` | V56-10 |

> 均未执行。以下在另获验证授权、具备项目 Android 工具链及离线依赖的 Windows 产品根进行。新建类均为第 5 章拟增且当前不存在，只使用内存替身、无敏感信息的本地 Room 副本和可控调度器。真实 DAV、设备和旧客户端互操作不由这些用例背书。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V56-01 | L158 | 原前提 · 补 · 限 · 筛 核 | F56-01，56-C 与 W072 接齐，补拟建菜单类后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderDavMenuTest"` | 本地 3 章、远端 5 章，再反向及相等。拉取恰一次 GET、确认载荷来自远端，取消不变。未读就提示或误发 PUT 失败 |
| V56-02 | L159 | 原前提 · 补 · 筛 核/核 | F56-02，56-A/B 与 58 接齐，拟建替身后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavResponseTest" --tests "*ProgressDavDecisionTest"` | 目录有效且首次确缺、读中断、无效 JSON、拒绝、取消，对照正文与漫画。只有准许的确缺可条件创建；失败写入或取消被吞即失败 |
| V56-03 | L160 | 原前提 · 补 · 筛 核 | F56-03，56-B 拟建配置夹具后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavDecisionTest"` | A 就绪、B 准备或失败、清空、切回 A，延迟目录列表。目标与授权代始终相同，晚到批量零提交，A 可重新初始化。混代或卡死失败 |
| V56-04 | L161 | 原前提 · 补 · 筛 核/核 | F56-04，56-B/D 拟建目录副本后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavDecisionTest" --tests "*ProgressDavCommitTest"` | 两组下划线碰撞、同名异版、负位置、过末章、合法正文与漫画。仅唯一且坐标有效者更新原单位，错书写入或擅自改键失败 |
| V56-05 | L162 | 原前提 · 筛 核 | F56-05，56-C、53-F、W025、W072 具备暂停点后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderDavMenuTest"` | 点击后切书、弹框后重进同书、网络恢复同时翻页、连续确认。旧任务不导航、不向后来书发 PUT，当前操作只应用一次。串书或重复提示失败 |
| V56-06 | L163 | 原前提 · 补 · 筛 核 | F56-06，56-D、53-F、W025 与拟建内存库接齐后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavCommitTest"` | 初始第 5 章，延迟上传和批量第 6 章，期间本地前进第 8 章，再做删除与同键重建。旧任务不降位置、不改新行，合法仅动获准列；全行覆盖或误报本代成功失败 |
| V56-07 | L164 | 原前提 · 补 · 筛 核/核 | F56-07，56-A/B 拟建双端替身后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavResponseTest" --tests "*ProgressDavDecisionTest"` | 双端读同版，一端前进、回读或删，另一端迟到，另测弱标签、412、提交后断流。旧版不覆盖、不复建、不补发，缺证据明确未决。无条件写或承诺成功失败 |
| V56-08 | L165 | 原前提 · 补 · 机 · 筛 核 | F56-08，56-B 拟建时钟夹具后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavDecisionTest"` | 设备快慢各十分钟、同秒、日期缺失、无变化。较前合法记录都进入同一决议，不因墙钟漏读；重复应用或时间单独否决失败 |
| V56-09 | L166 | 原前提 · 补 · 筛 核/核 | F56-09，56-A/B/C 拟建响应及菜单夹具后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavResponseTest" --tests "*ReaderDavMenuTest"` | 未配置、同步关闭、离线、401、503、目录创建拒绝和正常成功。可见性一致，主动操作终态唯一，成功仅给已确认者。伪 Ready、无反馈或敏感输出失败 |
| V56-10 | L167 | 原前提 · 补 · 筛 核/核 | F56-10，56-A/B 拟建目录响应后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ProgressDavResponseTest" --tests "*ProgressDavDecisionTest"` | 空格、百分号、加号、非拉丁字符、不同显示名及重复候选。唯一 href 与单书请求同一对象，歧义停写。漏配、二次解码或猜选失败 |
| V56-11 | L168 | 原前提 · 筛 类/类 | F56-06 反证，保留现有两类与原 JVM 环境后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadBookProgressUploadTest" --tests "*ReadBookDomainSplitBoundaryTest"` | 同书换实例、逆序及上一书上传，另查委托结构。原有单调回执与隔离继续成立。未执行、旧章回写或第二状态源失败，不能替代 V56-06 |

<a id="q57"></a>

#### 57 订阅源更新、文章去重与已读收藏一致性

[原篇](57_reader_rss_subscriptions.md) · 第 7 章 L161–168 · 第 8 章起于 L169 · 11 条发现 · 12 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L87 F57-01 | G422 | L195交 `libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt:183-187`，L209交 `libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt:195-198` | V57-01 |
| L88 F57-02 | G423 | L222交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceEditRepository.kt:24-29` | V57-02 |
| L89 F57-03 | G424 | L237交 `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt:62-65`，L250交 `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt:125-128`，L263交 `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserDefault.kt:93-97` | V57-03、V57-04 |
| L90 F57-04 | G425 | L277交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt:126-131` | V57-05 |
| L91 F57-05 | G426 | L292交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt:55-58`，L305交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt:113-117` | V57-06 |
| L92 F57-06 | G427 | L319交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt:65-70` | V57-07 |
| L93 F57-07 | G428 | L334交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt:97-102`，L349交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortRouteScreen.kt:153-157` | V57-08 |
| L94 F57-08 | G429 | L363交 `libraries/reader/app/src/main/java/io/legado/app/data/entities/RssArticle.kt:38-41` | V57-09 |
| L95 F57-09 | G430 | L376交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt:119-124` | V57-10 |
| L96 F57-10 | G431 | L391交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt:192-197`，L406交 `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:25-26` | V57-11 |
| L97 F57-11 | G432 | L417交 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesViewModel.kt:92-95`，L430交 `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:16-17` | V57-12 |

> 以下 12 项均未执行，7 个拟增测试类及所列方法当前均不存在。逐行共同前提为先实现对应工单、夹具和测试方法，在产品根具备 Android SDK、JDK、Gradle 及离线依赖后运行。U 为隔离阅读 runner 和合成响应，D 为 U 加独立 Room，C 为 D 加 Compose 测试时钟。`libraries/reader/app/build.gradle.kts:130-145,171-175,190-194` 区分定向过滤与常规分池。每项定向通过后还需无过滤执行 `./gradlew.bat :reader:testDebugUnitTest --offline`，比对冷、热池用例身份和结果，不以定向运行替代分池验收。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V57-01 | L175 | 原前提 · 筛 核 | F57-01 → 57-A，D · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssImportTargetTest.retarget"` | 本地 A 与 B 保留字段相反，预览 A 改 B，再测未改址、重复 B、尾项空键。通过须重算且重新选择后只保留 B 字段，原址正常，冲突批无写。继承 A 或假完成失败 |
| V57-02 | L176 | 原前提 · 筛 核 | F57-02 → 57-B，D · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssOriginTransactionTest.rename"` | 同址、空目标、目标星标重合、文章迁移前注入失败。通过须成功时源和关联键同代，失败时逐表与操作前一致，旧空来源不变。任一半迁或覆盖目标失败 |
| V57-03 | L177 | 原前提 · 筛 核 | F57-03 → 57-C，U · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssAddressTest.redirect"` | 源、请求、响应三个目录，分别测普通相对、绝对、带选项链接和 PAGE。通过须普通相对项及下页在响应目录，来源键和模板保留。回旧目录、改写协议字段失败 |
| V57-04 | L178 | 原前提 · 筛 核 | F57-03 → 57-C，D · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssAddressTest.xmlIdentity"` | 默认 XML 两条缺链、规则条目有标题但无链、合法相对项及畸形 XML。通过须缺键可诊断、旧页未清、有效独立样本按序入库。合并空键、借源作文章或静默空页失败 |
| V57-05 | L179 | 原前提 · 筛 核 | F57-04 → 57-D，D · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssPageCommitTest.overlap"` | 页二甲乙丙，首尾仅另一分类或本分类已有，补同页重复、逆序、空游标和 PAGE 重页。通过须乙一次、各分类独立，真终页停止。误停、漏页、无进展反复提交失败 |
| V57-06 | L180 | 原前提 · 筛 核 | F57-05 → 57-D、57-E，C · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssPageCommitTest.search"` | 同源先搜甲再搜乙，交换完成顺序，覆盖有无翻页及同名普通分类。通过须两会话各见本次键序，空乙不借甲，普通分类不删。串页或持久化新词失败 |
| V57-07 | L181 | 原前提 · 筛 核 | F57-06 → 57-D，D · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssPageCommitTest.late"` | 迟到续页成功与错误分别跨下拉、清缓存、删源再导入，另在插入后清旧前抛错。通过须新代独占游标与写权，旧错误不扰页，异常整批撤销。旧行复现或混代失败 |
| V57-08 | L182 | 原前提 · 筛 核 | F57-07 → 57-E，D · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssReadProjectionTest.history"` | A、B 同链，普通点击和脚本入口互换先后，再查旧空源、失效源和清记录失败。通过须全局只一条，首次有效来源保留，不借查看源，清理失败可见。错源或假空失败 |
| V57-09 | L183 | 原前提 · 筛 核 | F57-08 → 57-E，C · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssReadProjectionTest.sameKeys"` | 同键同序依次只改已读、标题、图片，再插新键作对照。通过须持续收集时逐次投影及可见行同步更新。需退出页面才变或点击旧行失败 |
| V57-10 | L184 | 原前提 · 筛 核 | F57-09 → 57-F，D · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssDetailIdentityTest.sort"` | 两分类同链不同描述与顺序，另有自定义星标，覆盖列表、收藏、旧路由及无源离线打开。通过须命中所点分类、星标仍可读、order 不变。歧义写回或清后重插失败 |
| V57-11 | L185 | 原前提 · 筛 核 | F57-10 → 57-G、57-F，D · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssFavoriteCommitTest.lateBody"` | 正文暂停，另一窗口依次试删星、改组、更新进度、删后同键重加，另测无并发添加。通过须仅当前行的允许字段变，零行不能显示已写。复活、覆盖用户字段或重复重置失败 |
| V57-12 | L186 | 原前提 · 筛 核 | F57-11 → 57-G，C · `./gradlew.bat :reader:testDebugUnitTest --offline --tests "*RssFavoriteCommitTest.groups"` | 甲追加乙、另有甲乙、空组、仅甲及旧混合串。通过须甲乙两个标签分别可筛、移除乙保留甲，原整组删除不扩大。组合项代替成员、子串误选或混合收藏丢失失败 |

<a id="q58"></a>

#### 58 漫画跨章加载、双页布局与阅读位置

[原篇](58_reader_manga_session.md) · 第 7 章 L136–143 · 第 8 章起于 L144 · 10 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L90 F58-01 | G433 | L169交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:67-69`，L181交 `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:827-828` | V58-01 |
| L91 F58-02 | G434 | L192交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:266-268` | V58-02 |
| L92 F58-03 | G435 | L204交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt:66-69`，L217交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt:118-121` | V58-03 |
| L93 F58-04 | G436 | L230交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1215-1220`，L245交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:215-218` | V58-04、V58-11 |
| L94 F58-05 | G437 | L258交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:266-271`，L273交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:281-286`，L288交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt:29-32` | V58-05 |
| L95 F58-06 | G438 | L301交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:1224-1226`，L313交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1305-1309` | V58-06 |
| L96 F58-07 | G439 | L327交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt:59-63`，L341交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:1272-1277` | V58-07 |
| L97 F58-08 | G440 | L356交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1167-1172` | V58-08 |
| L98 F58-09 | G441 | L371交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:489-494`，L386交 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1282-1285` | V58-09 |
| L99 F58-10 | G442 | L399交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:439-444` | V58-10 |

> 均未执行。前提是后续获准使用匹配 HEAD 的 Android 开发环境、Gradle Wrapper、JDK、SDK 和 reader 依赖，在产品根串行执行。下列拟建类和新增场景当前不存在。只用合成图片、隔离数据库与本地替身，不访问真实书源、账号或系统分享目标。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V58-01 | L150 | 原前提 · 补 · 筛 核 | F58-01，A 拟建开书替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaReaderOpenTest"` | 显式 A 存在、A 缺而文本 B 存在、无键。命中 A 或按原无键契约处理，显式缺失只报错。触碰 B 的进度失败 |
| V58-02 | L151 | 原前提 · 补 · 筛 类/核 | F58-02，A/B 拟建可计数流及目录替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalMangaLoaderTest" --tests "*MangaReaderOpenTest"` | 文件、树、单文档、无权目录、2 与 10 自然顺序。有效来源页序正确，拒权显错，每次开流均关闭，混用目录与文件失败 |
| V58-03 | L152 | 原前提 · 补 · 筛 类 | F58-03，B 扩展现有目录套件，拟建解压替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*LocalMangaLoaderTest"` | 同书双实例、新实例读图时旧实例退出、同址减页和提取中断。新图完整且无旧尾页，跨根删除或残件入页失败 |
| V58-04 | L153 | 原前提 · 补 · 筛 类/核 | F58-04，A/C/D 拟建写入轨迹。`.\gradlew.bat :reader:testDebugUnitTest --tests "*DefaultMangaReaderSessionTest" --tests "*MangaPositionCommitTest"` | 上一章 300 页已知、未知、失败、暂停后晚到。成功重开 299，失败保留上一有效值。任何中间写入最大整数、错章或过界失败 |
| V58-05 | L154 | 原前提 · 补 · 筛 核/类 | F58-05，A/B/C/D 拟建两层缓存替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaChapterRefreshTest" --tests "*DefaultMangaReaderSessionTest"` | Ready 刷新换图、Failed 重试、开书失败重试、刷新期间切书。每次有效刷新仅一轮，新图或明确错误结束遮罩。旧章回填、离线件丢失或无任务却等待失败 |
| V58-06 | L155 | 原前提 · 补 · 筛 核/核 | F58-06，D/E 拟建 Compose 和 VM 联验。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaViewportCommitTest" --tests "*MangaPositionCommitTest"` | [2,3] 请求 3，停稳清请求，反转、切单页并重开。仍是 3，通过实际翻动才改变，自动写 2 失败 |
| V58-07 | L156 | 原前提 · 补 · 筛 类/核 | F58-07，D/E 拟建步进样本。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaReaderInteractionTest" --tests "*MangaViewportCommitTest"` | 宽封面、章中和章末宽图、奇数尾图，左右翻加反转。正反步进与滑动顺序相同，跨章前两半均可达。漏半、重复、按半幅写进度失败 |
| V58-08 | L157 | 原前提 · 补 · 筛 核 | F58-08，D/E 拟建动作替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaPositionCommitTest"` | 普通双图、单封面、尾图、竖屏横屏限定、条漫、动作前重排。仅真实两槽可按显示顺序交付两图，未显示邻图或失效后仍交付失败 |
| V58-09 | L158 | 原前提 · 补 · 筛 核/类 | F58-09，C/D/E 拟建卷名实测键。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaViewportCommitTest" --tests "*MangaReaderScreenLayoutTest"` | 目录选空卷，邻章迟到，横翻、竖翻、长条有无间隔。卷名可退出且邻页能提升。占位被当真页、空卷卡住或过渡卡误提升失败 |
| V58-10 | L159 | 原前提 · 筛 类 | F58-10，B/C 扩展关闭故障替身。`.\gradlew.bat :reader:testDebugUnitTest --tests "*DefaultMangaReaderSessionTest"` | 延迟加载后关闭，分别让保存、暂停、释放出错并重复 close。各资源恰好结算、失败可追踪，残活任务、晚写和自动补传失败 |
| V58-11 | L160 | 原前提 · 机 | F58-04、06、09，A/C/D/E 接齐及 56 补证后。`.\gradlew.bat :reader:testDebugUnitTest --no-daemon` | 无过滤复核 XML。线上替身和本地章各做前插 300 页、长条分段转双页、清请求重开；过界同步候选不得装门闩。匹配原图且无误写通过，零命中、跨章错位或旧回调覆盖失败。真实设备旋转、SAF 及离线重启仍须另取现场证据 |

<a id="q59"></a>

#### 59 漫画翻译图层、坐标变换与模型可用性

[原篇](59_reader_manga_translation.md) · 第 7 章 L128–135 · 第 8 章起于 L136 · 8 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L83 F59-01 | G443 | L156交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:508-509`，L167交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPageComposer.kt:68-70` | V59-01 |
| L84 F59-02 | G444 | L179交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:365-368`，L192交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:931-933` | V59-02 |
| L85 F59-03 | G445 | L204交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:282-284`，L216交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt:56-59` | V59-03 |
| L86 F59-04 | G446 | L229交 `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt:310-312`，L241交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:1134-1136` | V59-04 |
| L87 F59-05 | G447 | L253交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:278-279`，L264交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:1100-1102` | V59-05 |
| L88 F59-06 | G448 | L276交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:607-610` | V59-06 |
| L89 F59-07 | G449 | L289交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:836-838`，L301交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/MangaLocalEngine.kt:59-62` | V59-07、V59-09 |
| L90 F59-08 | G450 | L314交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:705-707`，L326交 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt:126-130` | V59-08 |

> 当前只读，以下命令均未执行。共同前提是另获验证授权，在产品仓根、与基线兼容的受信 JDK、Android SDK 和完整依赖环境逐项串行运行。所有样本均用合成图、匿名本地副本和假服务。V59-09 另需授权设备与可用 AndroidJUnit4 测试宿主。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V59-01 | L142 | 原前提 · 补 · 筛 类/类 | F59-01，59-A/B。拟增当前版和旧版快照对比。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationRepositoryTest" --tests "*MangaPageComposerTest" --no-daemon` | 13 版 OFF→DEVICE→OFF、DEVICE→OUTLINE 和旧版无来源，分别使用 OCR 与 AI 已排版页。重新读取 chunks，来源一致、旧遮罩消失、新证据保留且译文和请求数不变才通过。仅检测次数增加或旧遮罩残留即失败。 |
| V59-02 | L143 | 原前提 · 补 · 筛 类/类 | F59-02，59-A/B。拟增部分章节与同框不同字形。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationRepositoryTest" --tests "*MangaGoogleTranslatorTest" --no-daemon` | 两页只译一页，LOCAL/CLOUD 改来源、删测试副本的成图只留贴图、再换目标语。正确命中新布局和译文，纯重排零在线请求，同目标重复文字去重，AI_PAGE 只改气泡来源复用才通过。旧贴图混入、跨目标语命中或擅自重发即失败。 |
| V59-03 | L144 | 原前提 · 补 · 筛 类/类 | F59-03，59-A/C。拟增可暂停的假配置读取器。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationRepositoryTest" --tests "*MangaCloudOcrTest" --no-daemon` | 三带图处于 FOLLOW_SETTINGS，第一带后切 AI→Google→AI；另在云身份读取后替换准确度或服务配置。一个任务仅使用原快照或显式停止，任何新旧服务混用、错键复用或暴露原始配置均失败。 |
| V59-04 | L145 | 原前提 · 补 · 筛 类/类 | F59-04，59-A/D。拟增共享仓库双 VM、删失败和滞后采纳。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationViewModelTest" --tests "*MangaTranslationRepositoryTest" --no-daemon` | 书 A 两 key 同源、书 B 同名不同源。单页清除应只撤 A 同摘要，接着从全局窗口清除，旧查询晚返后两书均不再引用被删文件，设置词表仍在。残图、误清他书、假成功或清理触发新请求均失败。 |
| V59-05 | L146 | 原前提 · 补 · 筛 类/类 | F59-05，59-A/D。拟增顺序确定的 500 项词表和两次延迟保存。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationViewModelTest" --tests "*MangaTranslationRepositoryTest" --no-daemon` | 已有 k1 至 k500，建议顺序为 k1 与 k501。应保留 500 个旧键和值。另用未满表，在打开与确认间自动新增，再修改其他项。误删自动项、误加屏蔽、旧读覆盖新草稿即失败，显式删除不得重学。 |
| V59-06 | L147 | 原前提 · 补 · 筛 类/类 | F59-06，59-A/D。拟增分带暂停与发布阶段注入。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationRepositoryTest" --tests "*MangaTranslationViewModelTest" --no-daemon` | 第一带给合成新词，第二带分别取消、失败、改词表和成功。成功时第二带获得上下文且落盘一次，提交前终止时原发布与人工词表不变。首次失败后重开可见新词、旧回调改进度或重复提交均失败。 |
| V59-07 | L148 | 原前提 · 补 · 筛 类/类/类 | F59-07，59-A/E。已有缺失引擎和检测失败用例，拟增故障类别断言。`.\gradlew.bat :reader:testDebugUnitTest --tests "*UnavailableMangaLocalEngineTest" --tests "*MangaTranslationRepositoryTest" --tests "*MangaVisionModelRepositoryTest" --no-daemon` | 缺失、真实运行失败、取消、正常空页各跑 AI 可选锚点及 OCR 分支。仅原先允许的无锚路径继续，缺失与故障可区分，取消不发新请求，必需模型缺失不改旧发布。混类、静默改服务或假装空白成功即失败。 |
| V59-08 | L149 | 原前提 · 补 · 筛 类/类/类/类 | F59-08，59-A/B。拟增坐标组合和异色边界。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationImagesTest" --tests "*MangaOcrCropTest" --tests "*MangaInpaintPixelsTest" --tests "*MangaTranslationRepositoryTest" --no-daemon` | 方向 1–8，奇数原点、竖排倾斜四边形、跨输出带文字、左缘 10.6 像素，擦字框避开该列。AI_REGION 从 11 起贴，10 保持原样，核心区每行一次，遮罩外原像素不变。错列、重行或把裁片扩边写回锚点均失败。 |
| V59-09 | L150 | 原前提 · 机 · 仪 核 | F59-07，59-E。保留内置权重、断网、授权设备与测试 Runner 先确认，使用已有 `libraries/reader/app/src/androidTestComic/java/io/legado/app/feature/manga/translation/MangaVisionInstrumentedTest.kt:24-55`。`.\gradlew.bat :reader:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=io.legado.app.feature.manga.translation.MangaVisionInstrumentedTest --no-daemon` | 冷热两次 CPU 检测合成双气泡图，核对实际执行的类、权重取得和返回结果，断网完成且原断言通过才通过。加载失败、错变体或未运行不得销账。仅证明此检测器，不外推 Paddle、修复或云端可用性。 |

<a id="q60"></a>

#### 60 多角色朗读、分段音轨与试听缓存

[原篇](60_reader_cast_speech_segments.md) · 第 7 章 L138–146 · 第 8 章起于 L147 · 11 条发现 · 12 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L71 F60-01 | G451 | L172交 `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:140-143`，L185交 `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:638-639` | V60-01 |
| L72 F60-02 | G452 | L196交 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastSplitter.kt:117-122`，L211交 `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt:125-128` | V60-02 |
| L73 F60-03 | G453 | L224交 `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:1005-1009` | V60-03 |
| L74 F60-04 | G454 | L238交 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1992-1996` | V60-04 |
| L75 F60-05 | G455 | L252交 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1677-1681`，L266交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:189-190` | V60-05 |
| L76 F60-06 | G456 | L277交 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1355-1360` | V60-06 |
| L77 F60-07 | G457 | L292交 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:685-690`，L307交 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:138-142` | V60-07 |
| L78 F60-08 | G458 | L321交 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:877-882`，L336交 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:107-111` | V60-08 |
| L79 F60-09 | G459 | L350交 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1970-1974`，L364交 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudBgmPlayer.kt:279-283` | V60-09 |
| L80 F60-10 | G460 | L378交 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:208-212` | V60-10 |
| L81 F60-11 | G461 | L392交 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoiceAudition.kt:30-33`，L405交 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/VoiceAuditionButton.kt:161-164` | V60-11 |

> 以下均未执行。共同前提为另获授权，在产品根具备既有工具链、本机合法离线输入和第 5 章对应拟建夹具。用合成文字、假 DAO、假媒体时钟和文件状态替身，不访问真实凭据或语音源。命令均须实际命中相应用例。设备项另需授权隔离机和对应构建，按场景记录脱敏状态转换；命令本身不能证明真实设备时序。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V60-01 | L153 | 原前提 · 筛 核/类 | F60-01，60-A/B、W049、W055 接齐后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*CastRouteAndOffsetTest" --tests "*SpeechVoiceRouterTest"` | 系统默认、独立正则指定云音色，另测停用分组及统一语音空计划开流式。应仅执行选定有效路由，显示一致，查询占位源或误用旁白即失败 |
| V60-02 | L154 | 原前提 · 筛 核/类/类 | F60-02，60-A/B、W055 完成映射后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*CastRouteAndOffsetTest" --tests "*RegexCastSplitterTest" --tests "*ReadAloudMediaSeekTest"` | 用 4.1 六字例、双命中、标题及代理对。单句只请求一次，第三个发声字符回到原文 4，正反向一致。落入已删字、错句或拆代理对即失败 |
| V60-03 | L155 | 原前提 · 筛 核/类 | F60-03，60-B、W049 完成后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*CastRefreshPositionTest" --tests "*ReadAloudMediaSeekServiceTest"` | 唯一长句与重复句，读到 20 后改音色、增长标记并分别暂停或脱离跟随。当前句不被从头重放，下一句用新配置。抢页、误恢复或重读即失败 |
| V60-04 | L156 | 原前提 · 筛 核/类 | F60-04，W055 与 60-B 假时钟就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudMediaInputTest" --tests "*HttpReadAloudParagraphResumeTest"` | 100 字 10 秒、半句起播、0.5 倍和 2 倍速、缓冲及前后跳。稳定采样按实际媒体位置换算，误差至多一次采样对应字符。冻结期增长或迟到旧采样更新新句即失败 |
| V60-05 | L157 | 原前提 · 筛 核/类 | F60-05，60-E 与 W055 兼容读端就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderProfileIdentityTest" --tests "*HttpTtsAudioCacheKeyTest"` | 同配置仅改播放倍速重建服务仍命中，同 ID 名称改合成参数不能误认旧声。覆盖默认 HTTP 旧键。旧件被删、未经识别命中或静默重做即失败，缺修订证据保持待验 |
| V60-06 | L158 | 原前提 · 筛 核 | F60-06，W055 双分支替身就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudMediaInputTest"` | 冷流缓存、已有同键完整下载，开关流式并跨段间隔。初播与续播均不请求源；改文本后不得错用旧件。重复访问或跨句命中即失败 |
| V60-07 | L159 | 原前提 · 筛 核/类 | F60-07，60-D 与 W055 假库接齐后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*AudioDownloadCommitTest" --tests "*ReadAloudAudioStoreProgressTest"` | 首次全失败、最后一句超时、重下失败、两章共一句。新残章无完整标志，旧清单保全，删首章次章仍可读。假完成或引用丢失即失败 |
| V60-08 | L160 | 原前提 · 筛 核/核 | F60-08，60-D 与 W055 写入屏障就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*AudioDownloadCommitTest" --tests "*ReadAloudMediaInputTest"` | A 取消、B 等待、C 在移锁窗口进入，另测系统下载与实时同键、复制中断。只一写者，可见文件只为旧完整或新完整。半件、串写、旧任务删新临时件即失败 |
| V60-09 | L161 | 原前提 · 筛 核/类 | F60-09，60-B/F、W055 后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudAuxTrackTest" --tests "*HttpReadAloudParagraphResumeTest"` | 配乐开且同场景带媒体项暂停恢复，再测空列表、关配乐、标题和淡出中切静音。该播时一条、该停时零条，失声或旧曲迟起失败 |
| V60-10 | L162 | 原前提 · 筛 核/核 | F60-10，60-B/F、W055 后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudAuxTrackTest" --tests "*ReadAloudMediaInputTest"` | 在下一帧、媒体消息及准备回调前三次分别跳转。旧访问零次，当前正常命中一次，同一访问重复回调不再触发。迟响、重响或新访问被旧去重吞掉即失败 |
| V60-11 | L163 | 原前提 · 筛 核 | F60-11，60-G 请求替身后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*VoiceAuditionRequestTest"` | 两按钮同音色异文，旧请求最后返回，期间换声、改草稿或退出。只有各自有效请求可交播放器，正文队列、暂停态、计时及 BGM 不变。共享可写文件或旧状态回灌即失败 |
| V60-12 | L164 | 原前提 · 限 · 筛 核/类 | 接 F56-02、06 的 V56-02、06，60-C、56-A/B/D 与 W025 就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudDavReceiptTest" --tests "*ReadAloudBookSessionTest"` | 同书旧进度上传期间前进、换书、删后同键重建及远端读失败。仅可写且同一代确认时一次窄回执，正常本地位置保留。错误覆盖、失败仍写或回执落新书即失败。本项不另计 F |

<a id="q61"></a>

#### 61 对话归档、回收站与历史还原

[原篇](61_chat_archive_lifecycle.md) · 第 7 章 L130–136 · 第 8 章起于 L137 · 8 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L80 F61-01 | G462 | L156交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:403-408`，L171交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:416-419` | V61-01 |
| L81 F61-02 | G463 | L184交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:975-979` | V61-02 |
| L82 F61-03 | G464 | L198交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:1031-1034`，L211交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:317-318` | V61-03 |
| L83 F61-04 | G465 | L222交 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1012-1016`，L236交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2757-2760` | V61-04 |
| L84 F61-05 | G466 | L249交 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1017-1022`，L264补 `apps/android/src/main/java/com/kiyori/data/repository/ChatDeletionCompletion.kt:16-20` | V61-05 |
| L85 F61-06 | G467 | L278交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4681-4685` | V61-06 |
| L86 F61-07 | G468 | L292交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3756-3757`，L303交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3798-3801` | V61-07 |
| L87 F61-08 | G469 | L316交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:1032-1037` | V61-08 |

> 共 8 项，均未执行。共同前提为产品根 `settings.gradle.kts:26,43` 指向 `:app`，在另获授权的 Windows 环境备齐锁定 JDK、SDK、Gradle 输入与离线依赖，先实现第 5 章同名拟增测试，按行串行执行。`*61Test` 均尚不存在。涉及重建的行另需隔离设备、同一构建及合成库，完成操作后退出并终止测试进程，从原入口重开，再手选目标和幸存项；不得操作真实用户安装。设备不可用、筛选零用例、无可核输出均维持待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V61-01 | L143 | 原前提 · 筛 核 | F61-01 → 61A，双提交屏障。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveCommit61Test*collision*"` | v3、v4、ZIP 分别在取样前、后出现同 ID 已审计根和锁定子项，另有同名异 ID 对照。冲突不改原树，独立项成功，重开能选原根及原编队 · 旧行被改删、后代无根、复用现有审计或手选空壳 |
| V61-02 | L144 | 原前提 · 筛 核/类 | F61-02 → 61A，开启分步写入故障。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveCommit61Test*atomic*" --tests "*ChatHistoryManagerHardeningTest"` | 旧数组、v1/v2 合法更新，重复变体、缺所选变体、清行后取消和写失败。重开仅见完整新集或未变旧集，旧用量未知，历史重建不重复。空条按跳过计 · 剩下空头、半套消息、旧步骤消失、失败被计为成功 |
| V61-03 | L145 | 原前提 · 筛 核 | F61-03 → 61A，准备既存重复键副本。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveCommit61Test*timestamp*"` | 一会话两条同毫秒、两会话同毫秒、显式时间与后续新值、变体不同。歧义写前拒绝，旧重复行可读且单删受阻，不同会话可独立删。重开再选对照项核原文 · 点删一条影响其他行、时间被静默重写、变体串用 |
| V61-04 | L146 | 原前提 · 筛 核/类 | F61-04 → 61A/B/C，在首项挂起。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveDeletion61Test*eligibility*" --tests "*SubagentCoreTest"` | 两归档主项，第二项先还原、再次归档或新增锁定后代。按确认时身份复核，普通还原后重开在原组和项目可选，锁定树不删。另验手动单删活动项、同名同更新时间及当前在子项情况下的重选 · 把已还原项或新一代归档删掉、自动替代选中子项、已删项仍被加载 |
| V61-05 | L147 | 原前提 · 筛 核/类 | F61-05 → 61A/B/C/D，注入清理失败。`./gradlew.bat :app:testDebugUnitTest --tests "*ArchivedBatchResult61Test" --tests "*ChatDeletionCompletionTest"` | 后代锁定、回调异常、共享 payload、偏好清理异常、取消各一次。按第 7 章计数，已删撤待发，清理错误可辨，重开没有重复删除或重建已删对话 · 锁定或部分完成变普通成功、取消被吞、重删或误清共享内容 |
| V61-06 | L148 | 原前提 · 筛 核/类 | F61-06 → 61A/D，独立偏好与受控观察流。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatArchiveDeletion61Test*selection*" --tests "*CurrentChatSelectionObserverTest"` | 清残留卡 A 时切 B、反向切入将删子项、初读失败后显式重试。重开保留 B，删除集合内才清；另将缺失角色群重指派后核原 ID、同名异群、子项及署名 · 新选择丢失、误写全局、不相关成员被重定位或失败被判不存在 |
| V61-07 | L149 | 原前提 · 筛 核/类 | F61-07 → 61A，隔离目录与固定秒值。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatExportCollision61Test" --tests "*ChatHistoryExportContractTest"` | JSON、Markdown ZIP、HTML、TXT 双入口同秒，标题净化后同名，中途失败与取消。旧文件逐字节不变，成功导出独立可读，JSON 在新库重开可选主项，ZIP 内无重复名 · 原备份被截断、清理误删、两个成功结果指向同一文件或子项被平铺 |
| V61-08 | L150 | 原前提 · 筛 核 | F61-08 → 61A/D，可控统计读取。`./gradlew.bat :app:testDebugUnitTest --tests "*ChatImportOutcome61Test"` | 两条中第二条失败、全部成功后刷新抛错、全跳过、取消。区分已提交、未提交、刷新失败，重进设置按实际 ID 对数，再选已提交项，未自动重导 · 完整成功报导入失败、已提交项被重放、空包报新增或取消被吞 |

<a id="q62"></a>

#### 62 多模态附件、引用与请求绑定

[原篇](62_multimodal_attachment_binding.md) · 第 7 章 L153–160 · 第 8 章起于 L161 · 7 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L95 F62-01 | G470 | L181交 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2695-2697`，L193交 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:336-339`，L206交 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2720-2722` | V62-01、V62-02、V62-08 |
| L96 F62-02 | G471 | L218交 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:940-943`，L231交 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:975-978` | V62-03 |
| L97 F62-03 | G472 | L244交 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:294-298`，L258交 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:305-309` | V62-05、V62-09 |
| L98 F62-04 | G473 | L272交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:413-416`，L285交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:446-450` | V62-06 |
| L99 F62-05 | G474 | L299交 `apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentSelector.kt:133-137`，L313交 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2268-2272` | V62-04 |
| L100 F62-06 | G475 | L327补 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt:112-113`，L338交 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt:550-553`，L351交 `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2102-2106` | V62-08 |
| L101 F62-07 | G476 | L365交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt:104-108`，L379交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:630-635` | V62-07 |

> 以下均未执行。每项前提为另行获准、产品根固定工具链与本机依赖齐备、使用隔离合成样本。拟建类当前不存在，须先落地，筛选零用例或缺输入均保留待验。命令仅供后续授权人员使用。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V62-01 | L167 | 原前提 · 补 · 筛 核 | F62-01，62-A/B，拟建假分享入口与阻塞流，`.\gradlew.bat :app:testDebugUnitTest --tests "*AttachmentDispatchOrderTest"` | 2 项中 1 项 64 MiB 加 1 字节、全拒、切 B、取消、新建竞争。通过为只报实收、原目标正确且全部拒绝无自动检查文案，失败为报全收、跨会话或残留忙态 |
| V62-02 | L168 | 原前提 · 补 · 筛 核/核/类 | F62-01，62-A/B/C，拟建假采集和文本写入，`.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingAttachmentOwnershipTest" --tests "*AttachmentDispatchOrderTest" --tests "*PastedTextAttachmentTest"` | 两根同名路径、粘贴后编辑、采集第二步取消。通过为旧任务不改 B、不覆盖新编辑、未提交不残留，失败为异源替换或误删 |
| V62-03 | L169 | 原前提 · 补 · 筛 核/类 | F62-02，62-A，拟建工具替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*AttachmentPreparationTest" --tests "*AttachmentMarkupCodecTest"` | 真空目录、元数据后文件消失、拒读、1 MiB 两侧、32000 边界代理对。通过为合法空和明确省略可辨、失败保留上一版，失败为拒读显示为空或破坏字符 |
| V62-04 | L170 | 原前提 · 补 · 筛 核/核 | F62-05，62-A/B，拟建受控调度，`.\gradlew.bat :app:testDebugUnitTest --tests "*AttachmentDispatchOrderTest" --tests "*AttachmentPreparationTest"` | 同名不同字节、同内容不同副本、同路径批加两次，逆序完成加中间取消。通过为按回调序分配名称、批加同路径仅一次、取消不阻塞；静默按字节合并或倒序为失败 |
| V62-05 | L171 | 原前提 · 补 · 筛 核/核/核 | F62-03，62-D/W020 与 63-C、63-D 接齐后，拟建假池、受理器及第 63 篇两项夹具，联验 V63-01/06/11，`.\gradlew.bat :app:testDebugUnitTest --tests "*DirectAttachmentAdmissionTest" --tests "*GroupPersonaAdmissionTest" --tests "*PersonaRequestProjectionTest"` | 普通单卡、同群和 G1→G2，新稿与同卡改版交错。一图正常一图无尺寸、超 20 MiB 压缩成功及失败，暂停在改绑回调前后并注入外部清空。通过为原版输入只准备一次、失败零改绑零写入零派发且不消费，成功内部回调不自取消、确认后仅一条用户输入，外部清空阻断后继。只发描述、未确认先规划、误清新稿或已写再发均失败 |
| V62-06 | L172 | 原前提 · 补 · 筛 核 | F62-04，62-E，拟建本地模型与 FFmpeg 替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*MnnAttachmentPreparationTest"` | 视觉模型首帧成功、落盘失败、零帧、音轨失败。通过为有效输入才调用模型、临时项按归属释放，失败为空媒体继续推理或错误沿用原音频 |
| V62-07 | L173 | 原前提 · 补 · 筛 核/类/类 | F62-07，62-F/G，拟建可控失效池，`.\gradlew.bat :app:testDebugUnitTest --tests "*MediaRequestCompletenessTest" --tests "*MediaLinkParserTagOrderTest" --tests "*MediaLinkBoundaryTest"` | 音图视频交错、重复 ID、校验前后分别失效。通过为 Gemini 与兼容读取均保持首次序或明确失败，预览仍允许过期；漏段继续提交或预览抛错为失败 |
| V62-08 | L174 | 原前提 · 补 · 筛 核/核/类 | F62-06 与 F62-01 反证，62-A/G，拟建用户读端及分页来源夹具，`.\gradlew.bat :app:testDebugUnitTest --tests "*UserMediaDisplayTest" --tests "*AttachmentPreparationTest" --tests "*ConversationInputProjectionTest"` | 合法 file 与普通 PDF、同标题异来源、129 条分页、16000 上限、读取中换会话及切回。通过为 file 不作视频、来源独立、同源只保留有效版、历史原文不变，失败为误标、跨草稿或旧代覆盖 |
| V62-09 | L175 | 原前提 · 补 · 筛 类/核 | F62-03 对照，62-D/W020 与 63-C、63-D 合验，既有 Robolectric 与拟建路由替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodexImageInputTest" --tests "*DirectAttachmentAdmissionTest"` | Codex 4/5 件、单件 12 MiB 与多 1 字节、编码后 3 MiB 两侧、最长边 32768/32769、Antigravity 文本路径、两种模型能力。通过为支持项保序、拒绝整组不消费、无换路，失败为部分发送或超限仍通过 |

<a id="q63"></a>

#### 63 人设、群聊与提示词激活

[原篇](63_persona_prompt_activation.md) · 第 7 章 L170–176 · 第 8 章起于 L177 · 10 条发现 · 12 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L85 F63-01 | G477 | L200补 `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:629-632`，L213交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1690-1695`，L228交 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1714-1716`，L240交 `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:316-320`，L254交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:177-180` | V63-01、V63-11、V63-12 |
| L86 F63-02 | G478 | L267交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:2928-2932`，L281交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1306-1310`，L295交 `apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt:70-74` | V63-02 |
| L87 F63-03 | G479 | L309交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:186-189`，L322交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:162-166`，L336交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1858-1861` | V63-03 |
| L88 F63-04 | G480 | L349交 `apps/android/src/main/java/com/kiyori/data/preferences/PromptActivationCoordinator.kt:25-30`，L364交 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1051-1058`，L381交 `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2760-2765` | V63-04 |
| L89 F63-05 | G481 | L396交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:806-809`，L409交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:666-671` | V63-05 |
| L90 F63-06 | G482 | L424交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:2290-2293`，L437交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:686-691`，L452交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:420-424`，L466补 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:1660-1664` | V63-06 |
| L91 F63-07 | G483 | L480交 `apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:151-156`，L495交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:1300-1303`，L508交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:1306-1310` | V63-07 |
| L92 F63-08 | G484 | L522交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:111-113`，L534交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:277-279` | V63-08 |
| L93 F63-09 | G485 | L546交 `apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:125-129`，L560交 `apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:55-57` | V63-09 |
| L94 F63-10 | G486 | L572交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:1322-1325`，L585交 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:1327-1330` | V63-10 |

> 下列命令均为未来建议，前提是另行获准在产品根、完整 Android 工具链和本机依赖下执行。63-A/B/C/D 所列五个新增 Test 文件当前均不存在，含这些类的命令须先完成对应工单及夹具。设备测试另需隔离的 Debug 设备、受控本地服务替身、合成资料与可回滚的升级副本。`apps/android/build.gradle.kts:509,1721-1723,1764-1770` 已配置 AndroidJUnitRunner 与测试依赖。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V63-01 | L183 | 原前提 · 筛 核/类 | F63-01，63-C 接齐服务前置钩子后 `.\gradlew.bat :app:testDebugUnitTest --tests "*GroupPersonaAdmissionTest" --tests "*MessageCoordinationDelegatePureLogicTest"` | A 无绑定、G1→G2、G2→G2；改绑前后各暂停一次。首发绑定确认一次、用户输入一条且本轮不自取消。外部清空反而必须取消。未确认便规划或清空后再投递即失败。 |
| V63-02 | L184 | 原前提 · 筛 核 | F63-02，63-C/W057 接好选择器后 `.\gradlew.bat :app:testDebugUnitTest --tests "*GroupPersonaAdmissionTest"` | 已绑定空群、缺群、有效群、未绑定默认卡。前两项拒绝且保留输入，模型和规划调用均为零。有效群按计划，单卡照发。出现默认替发即失败。 |
| V63-03 | L185 | 原前提 · 筛 核/核 | F63-03，63-A/C 完成目录夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PersonaCatalogConsistencyTest" --tests "*GroupPersonaAdmissionTest"` | A、B 名册，发送前删 B 或 A 完成后删 B。前者无写入，后者保留已完成部分，均无 B 请求。真实默认卡正常。出现已删 ID 的缺省角色即失败。 |
| V63-04 | L186 | 原前提 · 筛 核 | F63-04，63-B、W052、W031 接入两端后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PromptActivationOutcomeTest"` | 在主题写后和查最近聊天时挂起 A，再选 B；另测 Web 同步开启与关闭各一次。旧代无新建或导航，false 不宣称同步成功，关闭时无激活。迟到切回 A 即失败。 |
| V63-05 | L187 | 原前提 · 筛 核 | F63-05，63-A/C 具备旧消息夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*GroupPersonaAdmissionTest"` | 复制同名卡、群内唯一群外同名、改名后旧名缺失、无绑定历史。唯一匹配用指定卡，歧义和明确缺失拒绝，无绑定按原默认。首项误选或改历史即失败。 |
| V63-06 | L188 | 原前提 · 筛 核 | F63-06，63-A/C/D、W020 接齐后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PersonaRequestProjectionTest"` | A 的 M1/P1/C1/T1 受理后同 ID 换为第二版，再切 B。旧轮仅见第一版，新发 A 仅见第二版，新发 B 仅见 B。混版、重复 SYSTEM 或把 VOICE 补充送到 CHAT 即失败。 |
| V63-07 | L189 | 原前提 · 筛 核 | F63-07，63-A 提供可挂起清理后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PersonaCatalogConsistencyTest"` | 取目录后新建并绑定 T，另注入单项读错及真正旧系统标签。新 T 与无法核实的引用保持，确认删除项按原规则清理，重开一致。部分读取触发永久差集即失败。 |
| V63-08 | L190 | 原前提 · 筛 核 | F63-08，63-A/B、W057 完成创建接线后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PromptActivationOutcomeTest"` | 卡下建群、群下建卡、复制群及创建中显式换卡。保留原可见优先级，新显式意图胜出。成功后相反键残留、旧创建抢占或失败虚报完成即失败。 |
| V63-09 | L191 | 原前提 · 筛 核 | F63-09，63-A 提供目录快照后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PersonaCatalogConsistencyTest"` | 读同名导入映射后删 T，再提交更新。过时更新失败、目录和请求均无 T，正常标签改名仍通过 ID 相连。目录无 T 而请求出现 T 即失败。 |
| V63-10 | L192 | 原前提 · 筛 类/核 | F63-10，63-A 新例和已有语音夹具就绪后 `.\gradlew.bat :app:testDebugUnitTest --tests "*CharacterCardDefaultsMigrationTest" --tests "*PersonaCatalogConsistencyTest"` | 缺 CHAT、显式空、非空、混合旧键及双语旧语音。只有应迁入的字段改变，第二次运行无差异。恢复空值、覆盖自定义或改模型即失败。 |
| V63-11 | L193 | 原前提 · 筛 类/类/核 | F63-01、02、03、06 与 GROUP-01 补证，63-C 以现有用例作对照 `.\gradlew.bat :app:testDebugUnitTest --tests "*GroupTurnInputTest" --tests "*Wave5GroupAndExternalHardeningTest" --tests "*GroupPersonaAdmissionTest"` | 候选 A、B，计划 B、A、下一轮 B，另测中间停止、空轮、同文异时及超限。首名只收一份当前输入，后继历史保留，停止后零新增。按名册强排、错删异时消息或重复提交即失败。 |
| V63-12 | L194 | 原前提 · 机 · 仪 核 | F63-01 至 10 联验，63-D 和各原 W 落地后 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.services.core.PersonaSwitchRequestTest` | 冷启动旧副本、两聊天交错、单卡换群、同卡编辑、跨作用域后再开新轮。驱动真实发送链至本地替身，分别核绑定、正文标记、模型覆盖和回执。每轮独立、无旧代回写、重开不丢有效引用才通过。上下文丢失、身份错投或未覆盖实际调用均不得放行。 |

<a id="q64"></a>

#### 64 推理请求并发、限流与配置换代

[原篇](64_provider_quota_scheduling.md) · 第 7 章 L142–152 · 第 8 章起于 L153 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L90 F64-01 | G487 | L174交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt:62-66`，L188交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/SlidingWindowRateLimiter.kt:25-30`，L203交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt:69-72` | V64-01、V64-02、V64-10 |
| L91 F64-02 | G488 | L216交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimiterRegistry.kt:11-15`，L230补 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestConcurrencyRegistry.kt:17-21` | V64-03 |
| L92 F64-03 | G489 | L244交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:167-171`，L258交 `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:852-855` | V64-04 |
| L93 F64-04 | G490 | L271交 `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigModelBindingCoordinator.kt:199-204`，L286交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:183-186` | V64-05 |
| L94 F64-05 | G491 | L299交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProvider.kt:47-51`，L313交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProvider.kt:102-105` | V64-06 |
| L95 F64-06 | G492 | L326交 `apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt:199-203` | V64-07 |
| L96 F64-07 | G493 | L340交 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:4153-4156`，L353交 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:4241-4243` | V64-08 |
| L97 F64-08 | G494 | L365交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt:80-84`，L379交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt:90-93`，L392交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/FunctionalConfigScreen.kt:500-503` | V64-09 |

> 下列命令均未执行。共同前提为另行获准的开发机，产品根目录、既有 Android 工具链与依赖齐备。先用纯内存假服务、虚拟时钟、受控协程及合成位置。传输替身须在任何网络 I/O 前截断，禁止连接真实站点、读取用户配置或调用真实模型。拟增文件和新增方法目前不存在。现有测试也需评估隔离后方可单独运行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V64-01 | L159 | 原前提 · 补 · 筛 核 | F64-01，64-A 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.ConfigAdmissionTest.window*"` | 注入第 3 章 0、1、62、63、64 秒序列，再测 59999/60000 毫秒。按开始计，D 等 B 过期，恰到边界放行 · D 提早进入、到期不醒、等候时占窗 |
| V64-02 | L160 | 原前提 · 补 · 筛 核 | F64-01，64-A 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.ConfigAdmissionTest.cancel*"` | 未收集、等窗、等并发、发放未恢复、进入委托后取消及异常。前四无新增开始，后两归还一次且不退款，下一位可进 · 超还、遗留在途、取消变成功或未开始消耗名额 |
| V64-03 | L161 | 原前提 · 补 · 限 · 筛 核 | F64-02，64-A/B/D 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.ConfigAdmissionTest.refresh*"` | 同配置两个管理器、另一个配置作对照。分钟 3→1→3，并发 2→1，等值刷新、旧引用迟到和正→零→正。保留仍有效的已登记历史，禁止交叉阻塞，零期按既有合同放行 · 清窗、同代拆出新预算、旧代反盖、无关配置受限或活跃租约被强停 |
| V64-04 | L162 | 原前提 · 补 · 筛 类 | F64-03，64-B 在现有类拟增暂停读样本 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.enhance.MultiServiceManagerConfigRefreshTest"` | 构造后改变启用位和温度，功能与指定序号各测一次。当前租约参数来自原快照，下一租取新值，派生抛错也还租 · 混版、漏还、重复释放、仅游标变动就重建 |
| V64-05 | L163 | 原前提 · 补 · 筛 核 | F64-04，64-C/B 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.data.preferences.ModelBindingReadIsolationTest"` | 暂停重排，穿插取租、显式替代、取消和补偿失败。只能读成对输入或明确失败，无法辨认时零次派发 · 另一合法模型被选中、补偿覆盖并发修改、锁等待不结束 |
| V64-06 | L164 | 原前提 · 补 · 筛 核 | F64-05，64-D 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.RotationPositionTest"` | 三个合成位置、两个相互独立实例，屏障同时起步。顺序模式连续推进两步，随机模式不写，删除后拒绝 · 重复旧步、复建缺项、随机写游标或输出非计数数据 |
| V64-07 | L165 | 原前提 · 补 · 筛 核 | F64-06，64-E 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.settings.sections.RequestQueueInputTest"` | 两栏分别试空、0、1、Int 上界和上界加一，推进防抖并主动保存。无效时整组零写，修正后保存恢复 · 溢出解除限制、有效值误拒、自动保存中止 |
| V64-08 | L166 | 原前提 · 补 · 筛 核 | F64-07，64-F 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.InferenceAdmissionBoundaryTest.attempt*"` | 内存传输模拟准备失败、允许重试的 429 后成功、提交未知、已知响应续接。每例一次逻辑准入，提交尝试分别为 0、2、1、1，最后一例另有一次续接 · 计数混用、未知重发、续接产生第二次提交 |
| V64-09 | L167 | 原前提 · 补 · 筛 核 | F64-08，64-F 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.InferenceAdmissionBoundaryTest.probe*"` | 先复核适用范围。普通占满时分别触发原服务检测和已委托分支的替身。同范围等待一次，独立范围须有原合同依据。类型判断、取消、释放一致 · 口径无依据、双重排队、普通计数被清空或失去原类型能力 |
| V64-10 | L168 | 原前提 · 筛 类/类/类/类 | 64-A/B/F 的 F64-01 至 04、07、08 回归，现有 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.ProviderConfigurationWiringTest" --tests "com.kiyori.runtime.api.chat.llmprovider.RateLimitedAIServiceDelegationTest" --tests "com.kiyori.runtime.api.chat.enhance.ManagedServiceLeaseStateTest" --tests "com.kiyori.runtime.api.chat.llmprovider.ProviderStreamSessionGateTest"` | 原边界、事件通道、旧会话晚清理和末租释放均通过，四类均有实际执行 · 缺类、失去委托事件、重复释放或旧句柄影响新会话 |

<a id="q65"></a>

#### 65 令牌计量、费用与统计对账

[原篇](65_usage_cost_reconciliation.md) · 第 7 章 L159–166 · 第 8 章起于 L167 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L107 F65-01 | G495 | L188交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:658-662`，L202交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:311-315`，L216交 `extensions/custom_ai_provider/src/main.ts:285-289` | V65-01、V65-10 |
| L108 F65-02 | G496 | L230交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:91-97`，L246交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:681-685` | V65-02 |
| L109 F65-03 | G497 | L260交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:361-364` | V65-03、V65-09 |
| L110 F65-04 | G498 | L273交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1058-1062`，L287交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:239-243` | V65-04 |
| L111 F65-05 | G499 | L301交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:110-111`，L312交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1094-1099` | V65-05 |
| L112 F65-06 | G500 | L327交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:979-983`，L341交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:991-995` | V65-06 |
| L113 F65-07 | G501 | L355交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:224-228`，L369补 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1290-1293` | V65-07 |
| L114 F65-08 | G502 | L382交 `apps/android/src/main/java/com/kiyori/integration/ai/accounts/UsagePresentation.kt:148-150` | V65-08 |

> 下列均未执行。U 前提为后续授权、产品根 Windows Gradle/JDK/SDK 及项目既有离线输入齐备。D 另需空白隔离 Debug 设备、专用假数据与可重开库，绝不指向日用安装。带 65 的测试及分支均拟建、尚不存在；测试类归属见第 5 章。没有样本或测试未选中按待核，不能报通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V65-01 | L173 | 原前提 · 筛 核/类/核 | F65-01 → 65A/B/C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgUsageFold65Test*bucket*" --tests "*ToolPkgUsagePayloadAdapterTest" --tests "*UsageReadProjection65Test*cost*"` | A 分子 1080、总量 99。B 用实际流式字段对照先记录上游 90，再判 150 不可当作精确数。已证实并规范到互斥桶后应为 90 · A 仍计 420，B 被无条件加读，示例源端未证实却宣布闭合 |
| V65-02 | L174 | 原前提 · 筛 核/类 | F65-02 → 65A，U，`./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgUsageFold65Test*valid*" --tests "*ProviderUsageSnapshotTest"` | -5/9、0/9、20/9/12、缺输出后补 9、推理 0、缓存只写。首组无完整覆盖，第二组有，超额推理无覆盖，合法稀疏值保留 · 错报零、超输出入账、漏合法更新或丢正文 |
| V65-03 | L175 | 原前提 · 筛 核/类 | F65-03 → 65B/C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsageReadProjection65Test*window*" --tests "*MessageTokenStatisticsTest"` | D 两种旧值、全零、仅本地值、跨本地午夜、超出 30 日及逐行裁剪反例。D 分子 2000，旧请求未知，日期和模型按相同输入守恒 · 出现 940、旧缓存命中、漏零次数或跨窗混算 |
| V65-04 | L176 | 原前提 · 筛 核 | F65-04 → 65B/C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsageReadProjection65Test*count*"` | 仅次数模型 2→3、无 token、同 token 不同次数、旧代迟到。0.25 元时结果 0.50→0.75，失败闭合计入已记录分母 · 行消失、次数停旧值、网络尝试另加 |
| V65-05 | L177 | 原前提 · 机 · 仪 核 | F65-05 → 65B/C，D，`./gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.UsageStorage65Test#reset` | 两模型先分别写分母 90 和 40，单清只清目标，全清重开两者均为零，再写 20 得 20，定价未动 · 构造失败、残留 90/110、删定价、用另一次补删掩盖错误 |
| V65-06 | L178 | 原前提 · 筛 核 | F65-06 → 65C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsagePricing65Test*save*"` | 假写者每次挂起时改选 B、返回、取消或抛错，只有 A 可能更新。完成且回读一致才发布，残留部分更新可见 · B 键变化、旧读取覆盖新价、失败提前关闭并表示成功 |
| V65-07 | L179 | 原前提 · 筛 核/类 | F65-07 → 65C，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsagePricing65Test*price*" --tests "*SettingsScreenLogicTest"` | 自定义三零、每次零、无模式的 COUNT、有意 TOKEN、改价与改汇率。区分已知零与无法判别，A 重估 13.80 原量不动。完整恢复需另有原持有人存在性证据 · 缺键直接号称免费，默认价冒充已保存，旧量被改，或把现价当历史扣款 |
| V65-08 | L180 | 原前提 · 筛 核/类 | F65-08 → 65D，U，`./gradlew.bat :app:testDebugUnitTest --tests "*QuotaWindow65Test" --tests "*ModelDirectoryIdentityTest"` | 窗口缺失、空白各配 35%，返回两项 null。5h 配 0 须保留；同池 30→35 取 35，异工作区独立 · 无窗口仍显示 35/65、有效零消失或同池相加 |
| V65-09 | L181 | 原前提 · 机 · 仪 核 | F65-03/04/07 → 65B/C，D，`./gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.UsageStorage65Test#archive` | 旧无覆盖与 v4 双零、变体、同 ID 审计冲突、空设备导入再重开。窗口按时间和内容变化，全部模型键和历史用量不因导入或改价重写 · 覆盖丢失、重报请求、冲突后出现额外行、越界时间计入 |
| V65-10 | L182 | 原前提 · 筛 核/类/类 | F65-01/02/04 → 65A/B，U，`./gradlew.bat :app:testDebugUnitTest --tests "*UsageReadProjection65Test*hop*" --tests "*ProviderUsagePersistenceTest" --tests "*TokenStatisticsDelegateTest"` | C、同 hop 替换、内部两次尝试、另起工具 hop、切会话与后台二次补基数。C 得 5/3/2，总 220，命中 60/90 · 重加终帧、分母变 200、已确认零遗失或后台覆盖前台 |

<a id="q66"></a>

#### 66 托管搜索引用、来源与证据卡片

[原篇](66_hosted_search_provenance.md) · 第 7 章 L115–120 · 第 8 章起于 L121 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L75 F66-01 | G503 | L142交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:478-483`，L157交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:587-592` | V66-01 |
| L76 F66-02 | G504 | L172交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:237-242`，L187交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:384-389` | V66-02 |
| L77 F66-03 | G505 | L202交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:653-657`，L216交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchMainModelProjection.kt:53-57` | V66-03 |
| L78 F66-04 | G506 | L230交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:588-593` | V66-04 |
| L79 F66-05 | G507 | L245交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt:11-14`，L258交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidence.kt:173-178` | V66-05 |
| L80 F66-06 | G508 | L273交 `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt:31-35`，L287补 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublication.kt:38-42`，L301交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:443-445` | V66-06 |
| L81 F66-07 | G509 | L313交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:148-151`，L326交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:149-154` | V66-07 |
| L82 F66-08 | G510 | L341交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:899-904`，L356交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:484-488` | V66-08 |

> 统一前提为后续另获验证授权，在产品根已有 JDK、SDK、Gradle 与离线缓存，禁实网、真实凭据与付费探测。V66-01 至 08 的类均拟增且当前不存在。命令只列建议，本篇未执行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V66-01 | L127 | 原前提 · 筛 核 | F66-01，66-A 落地后 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*OpenAIHostedWebSearchIntegrityTest.coverage*"` | 一个 search 设两查询且无来源、有引用，另测两个 search 仅一个缺项、全部缺项、一个坏来源。应依次 MISSING、PARTIAL、MISSING、PARTIAL。写入后自拒或坏项静默消失即失败 |
| V66-02 | L128 | 原前提 · 筛 核 | F66-02，66-A `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*OpenAIHostedWebSearchIntegrityTest.openPage*"` | 打开页单独、加 feed、同 URL 引用、独立 URL 加正常来源。分别 NONE 且有警告、仅 feed、一项真实引用、总数不增。打开页未入轨迹、误造 S 号或旧号改变即失败 |
| V66-03 | L129 | 原前提 · 筛 核 | F66-03，66-A `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*OpenAIHostedWebSearchIntegrityTest.markers*"` | 同末端重复引用及异号、空链接前移、原文自带方括号、过期标记和空派生串。正常重建字面一致，矛盾保留原文并显式 Invalid。错号送模型或误删原文即失败 |
| V66-04 | L130 | 原前提 · 筛 核 | F66-04，66-A `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*OpenAIHostedWebSearchIntegrityTest.span*"` | 多段、补充字符前后、正好到末尾、小数、负数、零宽、跨段、越界及切开代理对。合法定位与正文一致，其余明确失败。收窄成合法数字、拆字或猜测偏移即失败 |
| V66-05 | L131 | 原前提 · 筛 核 | F66-05，66-B `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*DeepSeekWebSearchCardinalityTest"` | 请求 1 回 0/1/2，50 回 49/50/51，重复 URL、错 rank、缺字段。正常空少足量保序，其余越限或坏项整组拒绝。部分冒充完整、去重重排或重复请求即失败 |
| V66-06 | L132 | 原前提 · 筛 核 | F66-06，66-C 与 69、W015 接好 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HostedSearchDeliveryTest.budget*"` | 两包序列化 23,999/24,000/24,001 单元，长正文短摘要、保存失败、取消及三份各 22,000 单元模型载荷。内联边界正确，完整模型 JSON 或明确无法交付，整批不超 64,000。预览误作证据、错误保存标志、残片或重跑即失败 |
| V66-07 | L133 | 原前提 · 筛 核 | F66-07，66-C 联 69 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HostedSearchDeliveryTest.proxy*"` | 直接与获准代理各一次，同名逆序完成和普通相似名称。UI 仍按目标，反馈保留外层调用 ID，搜索均去专属冗余字段，普通工具不变。串单、改协议名或多带正文即失败 |
| V66-08 | L134 | 原前提 · 筛 核 | F66-08，66-C 联 63-D、62-F、70 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HostedSearchReplayTest"` | 短结果先显示再模拟同角色重载，含已投影、普通工具及不闭合对照。原生与 XML 均无整页正文或未引来源，历史原文不变，未闭合不补结果。二次错误投影、原文入模或改库即失败 |
| V66-09 | L135 | 原前提 · 补 · 筛 群10/群15/群2 | 66-A/B 现有包策略与网关，限本地模拟传输 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*DeepSeekWebSearch*Test" --tests "*OpenAIHostedWebSearch*Test" --tests "*ToolPkg*WebSearchBridgePolicyTest"` | 两套字符上限及上限加一、无绑定、取消、超出 4 MiB、限流、域名策略、跟踪参数与业务参数。应仅 DeepSeek 指定状态退避，OpenAI 单次，身份按约合并。换端点、坏身份合并或多终态即失败 |
| V66-10 | L136 | 原前提 · 机 · 筛 群2/类 | 66-C 及读端联验，现有策略类 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*WebSearchResultPresentationPolicyTest" --tests "*ThinkToolsXmlNodeGrouperTest"`。另需获准的离线测试设备与预装含虚构会话的候选，`adb shell am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori` | 从对话打开 0/8/9 项、同名不同请求、无证、损坏旧件与超限说明，重开会话。确认增量展开、已引筛选、正文独立、普通复制与无外访。错位、跨请求状态串用、错误项丢失或只跑策略未看设备均不销账 |

<a id="q67"></a>

#### 67 长期记忆自动保存、重建与增量确认

[原篇](67_memory_rebuild_autosave.md) · 第 7 章 L126–132 · 第 8 章起于 L133 · 11 条发现 · 12 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L72 F67-01 | G511 | L156交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:254-257`，L169交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:41-44`，L182交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:922-926`，L196交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:316-321` | V67-01 |
| L73 F67-02 | G512 | L211交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:650-654`，L225交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:658-662` | V67-02 |
| L74 F67-03 | G513 | L239交 `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:169-172`，L252交 `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:308-313` | V67-03 |
| L75 F67-04 | G514 | L267交 `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:166-170`，L281交 `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:319-321` | V67-04 |
| L76 F67-05 | G515 | L293交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:4159-4162`，L306交 `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:183-188`，L321同 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:3203-3208` | V67-05 |
| L77 F67-06 | G516 | L336交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:97-102`，L351交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:156-161` | V67-06 |
| L78 F67-07 | G517 | L366交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:91-95`，L380交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:171-175` | V67-07 |
| L79 F67-08 | G518 | L394交 `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:485-490`，L409交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:49-53`，L423交 `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:326-330` | V67-08 |
| L80 F67-09 | G519 | L437交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:56-59`，L450交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:215-218` | V67-09 |
| L81 F67-10 | G520 | L463交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt:40-44`，L477交 `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:159-164`，L492交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:418-423` | V67-10 |
| L82 F67-11 | G521 | L507交 `apps/android/src/main/java/com/kiyori/data/preferences/MemorySearchSettingsPreferences.kt:96-101`，L522交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:186-190` | V67-11 |

> 全部未执行。共用前提为获准的隔离 Android 开发环境、原工具链和已有本机依赖可用，产品根运行。67-A 至 D 四个测试类及下列方法均尚不存在，需先实现，采用本地假服务、可控时钟、合成消息、独立临时空间及原测试所需 ObjectBox 宿主依赖。禁用真实网络，缺环境或无用例命中继续待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V67-01 | L139 | 原前提 · 筛 核 | F67-01 · 67-A/B `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.coverage"` | 5、8、20、21 轮和 49 行间隙。每个确认为已分析的 ID 都有实际输入，末十条外无依据清队或突破原预算即失败 |
| V67-02 | L140 | 原前提 · 筛 核 | F67-02 · 67-B `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryExtraction67Test.directCreate"` | 直接新增第二实体报错、取消、合法空分析。前两者不发全成功，已落第一条不重复；空分析可正常结束，混淆即失败 |
| V67-03 | L141 | 原前提 · 筛 核 | F67-03 · 67-C/B `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryGovernance67Test.diskFailure"` | 写失败、替换失败、损坏和正常冷重开。失败保留原件与待核行，正常重开提案与活动相符；仅内存成功或覆盖坏件即失败 |
| V67-04 | L142 | 原前提 · 筛 核 | F67-04 · 67-C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryGovernance67Test.capacity"` | 199、200、201 条及含一条已解决。不得挤掉任何待定，全满拒收且未清上游，有可回收名额则成功。任一不符即失败 |
| V67-05 | L143 | 原前提 · 筛 核 | F67-05 · W026/67-C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryGovernance67Test.resolutionRace"` | 批准与拒绝、批准与删除、嵌入等待期间修订。仅一个合法终态，旧批准不能归档新修订。终态逆转或未决报成功即失败 |
| V67-06 | L144 | 原前提 · 筛 核 | F67-06 · 67-D/B `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryRebuild67Test.sourceChanged"` | A 运行时改删 B，另试在发送后删除 P、单纯切到 Q、固定卡 P。无效来源不得新发或写，单纯切换不改原目标。漂移或旧快照生效即失败 |
| V67-07 | L145 | 原前提 · 筛 核 | F67-07 · 67-D/61A `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryRebuild67Test.readFailure"` | A 有效，B 分别为仅缓存缺项、合法空、持久缺失、严格读报错。四轮分母均为 2，首轮读到 B，末两轮可见失败。缩分母或混报空白即失败 |
| V67-08 | L146 | 原前提 · 筛 核 | F67-08 · W023/67-C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryGovernance67Test.retireSpace"` | P、Q、默认空间及归属不明旧件。只处理获准删除 P 的确定归属快照，旧实例禁止写回，其他原样。残留误报成功或误删即失败 |
| V67-09 | L147 | 原前提 · 筛 核 | F67-09 · 67-A `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.scanFailure"` | 服务解析、首空间标处理分别抛错，随后恢复。普通失败可见，健康空间有后续机会；取消终止。轮询消失或未知请求重发即失败 |
| V67-10 | L148 | 原前提 · 筛 核 | F67-10 · 67-A/C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.replay"` | 双选同项、同文异时、重放待定、同文异合并源。重复只一份输入及创建活动，不同源分别核定，重复或串并即失败 |
| V67-11 | L149 | 原前提 · 筛 核 | F67-11 · 67-A `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.deadline"` | 缓存 30 分钟目标后改 1 分钟，反向再试及轮中改值。重开前后以同一偏好目标为准，旧轮覆盖或不同步即失败 |
| V67-12 | L150 | 原前提 · 机 · 筛 核/类/类/类/类 | 全链 · 67-A 至 D `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueue67Test.restart" --tests "*ChatMemoryWindowPlannerTest" --tests "*ChatMemoryDateRangeTest" --tests "*MemoryAnalysisProtocolTest" --tests "*MemoryWriteAtomicityAndGovernanceTest"` | 重建第一窗后取消，提案已存清队前重开，租约 14/15 分钟及门槛 4/5，另测 23 小时日和 11 条长回合。已确认无重复效果、未决不猜测、合法上下文不推进，旧用例及新断言任何不符即失败。此处模拟重开，真机进程回收仍待独立现场核实 |

<a id="q68"></a>

#### 68 记忆检索评分、知识切片与分页稳定性

[原篇](68_memory_retrieval_ranking.md) · 第 7 章 L132–140 · 第 8 章起于 L141 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L89 F68-01 | G522 | L162交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2176-2179`，L175交 `crates/kiyori_core/src/memory.rs:159-163`，L189交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt:97-101` | V68-01、V68-10 |
| L90 F68-02 | G523 | L203交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2192-2197`，L218交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2219-2224` | V68-02 |
| L91 F68-03 | G524 | L233交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1937-1940`，L246交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2227-2233` | V68-03 |
| L92 F68-04 | G525 | L262交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:814-817`，L275交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryLexicalTerm.kt:63-67`，L289交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:819-824`，L304交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2470-2475` | V68-04 |
| L93 F68-05 | G526 | L319交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:294-299`，L334交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2408-2411`，L347交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:369-372` | V68-05 |
| L94 F68-06 | G527 | L360交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt:139-145`，L376交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2053-2057` | V68-06 |
| L95 F68-07 | G528 | L390交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt:29-33`，L404交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:206-209`，L417交 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1933-1936` | V68-07、V68-09 |
| L96 F68-08 | G529 | L430交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt:66-69`，L443交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt:78-84` | V68-08 |

> 下列均未执行。D 需在产品根有获准 Android 调试工具链、匹配 JNI、隔离测试设备、ObjectBox 测试空间和 68-A 拟建类，方法均尚不存在。J 需相同项目的宿主单测环境和拟增方法。R 需锁定 Rust 工具链和本地依赖。命令均由后续授权者执行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V68-01 | L147 | 原前提 · 机 · 仪 核 | D · F68-01 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#historyEdges` | T 前两条、T 后建边。历史 total=1，无续页，当前 total=2 且 B 有边分。历史多出 B 或当前图消失即败 |
| V68-02 | L148 | 原前提 · 机 · 仪 核 | D · F68-02 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#changedSeed` | 固定模型，初筛后和读边后分别暂停、归档唯一种子。旧页明确失效且已读不动，另行查询无纯边目标，未改变组保留 B。孤立 B、静默重发或旧页成功即败 |
| V68-03 | L149 | 原前提 · 机 · 仪 核 | D · F68-03 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#activationTime` | T、T+30 天，置顶关，limit=1。历史浏览及两条均命中的文本激活排序都是 A、B，当前浏览 B、A。投影与顺序互逆即败 |
| V68-04 | L150 | 原前提 · 机 · 仪 核 | D · F68-04 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#caseAndChunks` | 两份 2000 单元知识，各查大小写两组，limit=1 和 2。首块均为 1，首处 [100,103)，次块 [260,263)。改变大小写翻转或把编号前缀当整词即败 |
| V68-05 | L151 | 原前提 · 机 · 仪 核 | D · F68-05 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#emptyTerms` | 仅分隔符、空白、指定块 1、合法语义无词法位置。前两项失败且不强化，后两项使用相应合成夹具并保持成功语义。空词取首块、计数变化或误拒合法结果即败 |
| V68-06 | L152 | 原前提 · 机 · 筛 缺法 · 仪 核 | J+D · F68-06 68-B/68-A/W026 `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryRetrievalScorerTest.totalOrder"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#thresholdTie` | 置换 1、16 和同桶候选，完全并列 ID 升序，阈值 0.026 仅留 1。精确标题与高权重非平局保留原优先。成员随枚举改变即败 |
| V68-07 | L153 | 原前提 · 机 · 仪 核 | D · F68-07 68-C/68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#titleLocale` | 隔离进程使用两种校对规则，先确认 A、Ä、Z 顺序有差异，结束恢复语言。存活进程切语言后两种自动续查均报 MISMATCH，同语言可续。仅 ID 绕过判断即败，若进程重启另记 EXPIRED，不能算通过 |
| V68-08 | L154 | 原前提 · 筛 缺法 | J · F68-08 68-C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueryCursorsTest.overlappingFailedDrafts"` | 先发 32 个，再预留两个，正反序失败及取消，原 32 个均能取回。对照第 33 个真实发布应按 LRU 淘汰空闲旧项。少一项、泄漏草稿或淘汰在用项即败 |
| V68-09 | L155 | 原前提 · 机 · 仪 核 | D · F68-07/08 68-A/68-C 与 W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#pageBudget` | 合成长度固定、含代理对条目，页头加首项恰好可容与少 1 单元，具名跨词、自动跨角色、空 ID、同游标并行。失败不登记，成功无重复，跨角色 EXPIRED，耗尽原因正确。任一超预算或重复即败 |
| V68-10 | L156 | 原前提 · 筛 类/类 | R+J，备好宿主 JNI · F68-01/02/04 68-A 与 W026 `cargo +1.100.0 test --locked -p kiyori_core memory::tests`，再 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriMemoryCoreTest" --tests "*MemoryDocumentReaderTest"` | 已有超过十个种子的并列输入、反序边、长 ID、代理对、极限文长、编码错误样本按各套实际断言验收。十种子、合法跨度与显式失败应保持，协议漂移或零用例即败。通过也不能替代 D |

<a id="q69"></a>

#### 69 工具调用登记、同意与结果投递

[原篇](69_tool_invocation_ledger.md) · 第 7 章 L147–153 · 第 8 章起于 L154 · 5 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L91 F69-01 | G530 | L173交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1061-1065`，L187交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1589-1594`，L202交 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2912-2916`，L216补 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RustResponsesRoomToolIntegrationTest.kt:456-458` | V69-02、V69-07、V69-08 |
| L92 F69-02 | G531 | L228交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1433-1437`，L242交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1487-1492`，L257交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1625-1629`，L271补 `crates/kiyori_core/src/assistant/tool_invocation.rs:355-358` | V69-03 |
| L93 F69-03 | G532 | L284交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:909-914`，L299交 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2802-2805`，L312交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:590-595` | V69-05 |
| L94 F69-04 | G533 | L327交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1732-1737`，L342交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1499-1504` | V69-04 |
| L95 F69-05 | G534 | L357交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1164-1167`，L370交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycle.kt:18-23` | V69-06 |

> 均在未来获准的独立产品工作树执行。Gradle 需匹配 JDK、Android SDK、缓存及宿主 JNI，Room 用例另需 Robolectric 原生 SQLite 和合成隔离库。Cargo 需锁定工具链及离线依赖。拟建两类与原测试新增场景当前均未实现。命令仅列入口，未运行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V69-01 | L160 | 原前提 · 筛 类/类 | 69-A/E，全篇基线，具备 Rust 与 JVM 环境，`cargo test --offline -p kiyori_core tool_invocation` 及 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*KiyoriToolInvocationCoordinatorTest" --tests "*RustResponsesRoomToolIntegrationTest"` | 同键换序、改参、改工具、换代、旧 attempt、两并发领取、重复同结果与不同结果、旧行补齐。通过为唯一 EXECUTE、合法复用、冲突无写、旧完成时间保留。多执行或状态倒退即失败 |
| V69-02 | L161 | 原前提 · 补 · 筛 核/类 | F69-01，69-A/C/E，拟建 Room 夹具及原重放测试，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.unsettled*" --tests "*AssistantReplayHistoryProjectionTest"` | 重复观察 RUNNING、CANCELLING、UNKNOWN 与两领取者竞合。通过为第二次不执行、无终态、无后续请求、历史只留安全前缀。同次合法迟到完成可读。未决生成错误终态或再执行即失败 |
| V69-03 | L162 | 原前提 · 补 · 筛 核/类 | F69-02，69-A/B/E，拟建可控审计与发布中断，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.deliveryFault*" --tests "*ToolExecutionLifecycleTest"` | 单条返回后审计失败、双条流中间发布失败、提交失败、完成已确认后审计失败。通过为未确认保留 UNKNOWN、已确认保持原行、审计中断可辨、原异常不被覆盖。普通业务失败仍保存。错记 FAILED、改写已定行或假称审计完整即失败 |
| V69-04 | L163 | 原前提 · 补 · 筛 核/类 | F69-04，69-A/C/E，拟建审计对照，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.observed*" --tests "*ToolInvocationPermissionTest"` | 首拒后再见、业务失败后复用、成功后撤回同意。通过为本次请求有相应观察依据，业务状态与首发一致，撤回不交旧载荷。新增执行、拒绝失配或误报业务成功即失败 |
| V69-05 | L164 | 原前提 · 补 · 筛 核/类 | F69-03，69-D/A 与 W030，拟建护栏计数对照，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolDeliveryBudgetTest" --tests "*Wave6SubagentHardeningTest"` | 固定上限 2，四项并发、复用、权限拒绝、校验失败、执行后取消分组。通过为原尝试拦截不变、实际进入与计次执行器一致、暂停和熔断不变。放宽配额或按发布数冒充进入数即失败。导出口径不明则冻结生产变更 |
| V69-06 | L165 | 原前提 · 补 · 筛 核/类/类 | F69-05、02，69-A/B/E，拟建审批屏障，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.cancel*" --tests "*ToolExecutionLifecycleTest" --tests "*ToolExecutionCancellationTest"` | A 获准后 B 等待、A 领取后父取消、另一个 owner 已领取、旧代再登记。通过为未交接有中断依据、无伪造终态、已领取消未确认保留未知、旧批准失效。误撤他人领取或跳过再核即失败 |
| V69-07 | L166 | 原前提 · 补 · 筛 类/类/核 | F69-01 与 F66-07 联验，69-A/C 及 66-C，拟扩展发布测试并待搜索夹具落地，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolResultPublicationTest" --tests "*ToolExecutionManagerTest" --tests "*HostedSearchDeliveryTest"` | 直接与批准代理混合、同参不同 ID、倒序完成。通过为显示用目标名，模型只收目标专用投影，协议原名、调用 ID、终态顺序与历史一致。泄入完整来源、重复转义、错位或覆盖原结果即失败 |
| V69-08 | L167 | 原前提 · 补 · 筛 核/类/类 | F69-01、02，69-A/C/E，拟建批次与尺寸场景，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ToolLedgerDeliveryTest.batch*" --tests "*ToolResponseBudgetTest" --tests "*ToolResultPublicationTest"` | 24,000 与 24,001 UTF-16 单元，整批逼近 64,000，编码结果跨 8 MiB，准备取消、半发中断、重复完成。通过为提交先于终态、超限未确认不重做、只发连续前缀、失败不续写。错把字符等同字节、发布后重试或半批结果进入历史即失败 |

<a id="q70"></a>

#### 70 长对话摘要、裁剪与上下文重放

[原篇](70_conversation_compaction.md) · 第 7 章 L116–122 · 第 8 章起于 L123 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L78 F70-01 | G535 | L144交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4267-4272`，L159交 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:812-813` | V70-01、V70-02、V70-10 |
| L79 F70-02 | G536 | L170交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:565-569`，L184交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4221-4225` | V70-03 |
| L80 F70-03 | G537 | L198交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:83-86`，L211交 `apps/android/src/main/java/com/kiyori/runtime/chat/ConversationCompactionContract.kt:237-242` | V70-04 |
| L81 F70-04 | G538 | L226交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:2613-2619`，L242交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:442-448` | V70-05 |
| L82 F70-05 | G539 | L258交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:282-287` | V70-06 |
| L83 F70-06 | G540 | L273交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt:17-20` | V70-07 |
| L84 F70-07 | G541 | L286交 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:352-357`，L301交 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexCompactionCoordinator.kt:132-136` | V70-08 |
| L85 F70-08 | G542 | L315交 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt:205-206`，L326交 `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt:268-273` | V70-09 |

> 每项均须另获验证授权，在产品根具备既有 Android 工具链、项目要求的本机输入及对应工单接线后串行执行。拟增类或扩展场景尚不存在，须先实现。Room 使用隔离测试库，模型和 RPC 用受控替身，不接生产。命令失败、无匹配或任一反例成立均不通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V70-01 | L129 | 原前提 · 补 · 筛 核 | F70-01，70-A 拟建 Room 夹具，`.\gradlew.bat :app:testDebugUnitTest --tests "*CompactionSliceChainTest"` | S0/U1/A1/U2，点 U2 与点 A1，另测无 S0。前两者只带一次 S0，运行态 S1/U2，原行不变；缺旧摘要、用户越界或双摘要同窗失败 |
| V70-02 | L130 | 原前提 · 补 · 筛 类/核 | F70-01，70-A 拟建屏障及已有合同，`.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationCompactionContractTest" --tests "*CompactionSliceChainTest"` | 改 S0、切 A1 变体或改路由拒绝，原尾无锚追加允许，邻接摘要与无时间空隙拒绝。分支截在 A1 或 S1 分别保留正确摘要与所选正文；父子串写失败 |
| V70-03 | L131 | 原前提 · 补 · 筛 核/类 | F70-02，70-B 拟建读取故障与现有绝对阈值，`.\gradlew.bat :app:testDebugUnitTest --tests "*CompactionSendBoundaryTest" --tests "*AutoCompactionThresholdTest"` | 只在提交后读取抛错，零主请求、无低估值发布、保留草稿和 S1。重算含输入在 240×1024 下差一才放行，相等或多一必须停；误放行失败 |
| V70-04 | L132 | 原前提 · 补 · 筛 核/类 | F70-03，70-B 拟建双轮冻结夹具，`.\gradlew.bat :app:testDebugUnitTest --tests "*CompactionSendBoundaryTest" --tests "*ConversationSummaryTranscriptFormatterTest"` | 原请求 919/1000 只免一次，920、零、后台、换回复或附件、改 A2、改规则、夹入一次未触发发送均不免。任何旧标记复活或自动重发失败 |
| V70-05 | L133 | 原前提 · 补 · 筛 核 | F70-04，70-B 拟建三个入口替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*CompactionSendBoundaryTest"` | 生成阶段非取消异常，三路各有独立执行身份及本聊天一条失败，零提交；取消透传、无失败伪报。漏记、重复或向另一会话写入失败 |
| V70-06 | L134 | 原前提 · 补 · 筛 核 | F70-05，70-C 拟建 Hook 夹具，`.\gradlew.bat :app:testDebugUnitTest --tests "*SummaryPromptPipelineTest"` | 首段删合成哨兵，次段空操作不得恢复；次段显式列表优先，单改 prompt 可见。任一重现被删段或出站 typed 工具失败 |
| V70-07 | L135 | 原前提 · 补 · 筛 类 | F70-06，70-D 已有类拟扩展，`.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationInputProjectionTest"` | 正文提及单个开标签、完整引文在中间、计划和名册连续两次注入、非 USER 结尾。保留引文、末尾各一份、非用户不变；覆盖或累积失败 |
| V70-08 | L136 | 原前提 · 补 · 筛 核 | F70-07，70-E 拟建手动通知替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodexCompactionReceiptTest"` | 恢复期旧事件、缺线程、空应答、超时与断线不得成功。仅正确 v2 早到且受理后或正常到达完成一次，失败终态明确失败；多次确认或再提交失败 |
| V70-09 | L137 | 原前提 · 补 · 筛 类/核 | F70-08，70-E 拟建自动序列和原测试，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodexRpcTranscriptTest" --tests "*CodexCompactionReceiptTest"` | 先旧后新、反序、间隔两个普通完成、重复同 ID、两不同 ID、只有旧通知。前四组各一条，双 ID 两条，单旧兼容保留；吞项或重复记账失败 |
| V70-10 | L138 | 原前提 · 补 · 筛 类/类/类/类/核 | F70-01/05/06，70-A/C/D 共享验收，已有类与拟增组合断言，`.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationToolResultPrunerTest" --tests "*ConversationSummaryTranscriptFormatterTest" --tests "*ConversationCompactionContractTest" --tests "*ConversationInputProjectionTest" --tests "*SummaryPromptPipelineTest"` | 44 轮、总额 0/1/120000、单项 16384±1、代理对、跨行并行 A/B 和倒序。正常限内保序、原文不改、摘要无工具节点，未闭合拒绝；任一伪结果、断字符、重裁搜索或串错 ID 失败 |

<a id="q71"></a>

#### 71 工作流依赖、失败传播与定时触发

[原篇](71_workflow_dag_schedule.md) · 第 7 章 L153–158 · 第 8 章起于 L159 · 8 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L93 F71-01 | G543 | L179交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:435-440`，L194交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:822-825` | V71-01、V71-02 |
| L94 F71-02 | G544 | L207交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:166-169`，L220交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:144-146` | V71-03 |
| L95 F71-03 | G545 | L232交 `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:424-429` | V71-04 |
| L96 F71-04 | G546 | L247交 `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:522-524` | V71-05 |
| L97 F71-05 | G547 | L259交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:1239-1243`，L273交 `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:149-151` | V71-06 |
| L98 F71-06 | G548 | L285交 `apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt:105-107`，L297交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:227-231` | V71-07 |
| L99 F71-07 | G549 | L311交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt:36-39`，L324交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:116-120` | V71-08 |
| L100 F71-08 | G550 | L338交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:647-649`，L350交 `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:451-456` | V71-09 |

> 共 9 项，均未运行。执行前需独立授权、匹配的 Android 工具链、固定输入及可用依赖。根目录串行执行。A 需隔离设备和合成工作流，U 需对应新增单测落地，D 另需可恢复的隔离设备与受控时钟。除 V71-01 首次基线的原两例外，以下指定增量用例均尚不存在。均禁止真实外部副作用。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V71-01 | L165 | 原前提 · 机 · 仪 类 | 71-A/D，F71-01/02，A。`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 先跑原两例，再补丙的总结果、无 H、H 失败和多节点环。独立 Q 继续，已处理成功、未处理失败，环零调用。任一反向或漏断言失败 |
| V71-02 | L166 | 原前提 · 机 · 仪 类 | 71-A/D，F71-01，A。`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 甲分别只选 M、只选 S、双 manual，交换顺序并补独立引用源。未选分支零调用，选中各一次，J 至多一次。多调用或遗失合法源失败 |
| V71-03 | L167 | 原前提 · 机 · 仪 类 | 71-A/D，F71-02，A。`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 乙和丁在中英文切换。跳过不供值，成功“跳过”、Skip 及空串照常传递，失败引用显式失败。文案进工具或同值跨语言分叉失败 |
| V71-04 | L168 | 原前提 · 筛 核 | 71-B/W036，F71-03，U。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowRunAdmissionTest"` | 两实例同 ID 同时准入、取消中再入、不同 ID。一次占用，清理后才可重进，不同 ID 均推进。同一时段双 invoke 或迟到撤新代失败 |
| V71-05 | L169 | 原前提 · 筛 核 | 71-B/W036，F71-04，U。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowRunAdmissionTest"` | 暂停统计写入，交错禁用、更新、删除后同 ID 重建、替换失败。新配置与计数一致，原文件完整，已删不复活。旧代覆盖或损坏失败 |
| V71-06 | L170 | 原前提 · 机 · 筛 核 · 仪 类 | 71-A/B/D、W036，F71-05，U+A。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowRunRecordTest"` 后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 成功、失败、触发 extras 各用独立合成文本，回读 JSON 和日志替身。业务引用值保留，诊断零正文且可关联。任一泄入或损失业务值失败 |
| V71-07 | L171 | 原前提 · 筛 核 | 71-C/W036，F71-06，U。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowPlanReconciliationTest"` | 十预设中八种支持、两种显式拒绝，另测 5 分钟重复与单次、越界及多字段。原有效计划保留，重复不降单次，误报受理或破坏原排程失败 |
| V71-08 | L172 | 原前提 · 机 · 筛 核 | 71-C/E、W036，F71-07，U+D。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowPlanReconciliationTest"` 后 `adb shell dumpsys jobscheduler com.kiyori` 辅查 | 分别对已排、运行、完成、无标记和查询失败进行两次冷启动、重启设备与换区。比对隔离夹具中 WorkInfo ID、计划目标和调用计数，等价不替换，确认变更仅一次，未知不补发。漂移无提示或重复失败，只有系统快照不能通过 |
| V71-09 | L173 | 原前提 · 机 · 筛 核 · 仪 类 | 71-A/B/D、W036，F71-08，U+A。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowRunRecordTest"` 后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 先成功再在调用前、调用中和结算后取消，另注入记录写失败。取消向上传递、终态至多一次，历史与本次可区分，写失败可见。旧记录冒充本次、重复统计或自动重发失败 |

<a id="q72"></a>

#### 72 工具包发现、注册与热重载

[原篇](72_toolpkg_registry_reload.md) · 第 7 章 L130–135 · 第 8 章起于 L136 · 8 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L72 F72-01 | G551 | L156补 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgParser.kt:530-531`，L167交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1964-1967`，L180交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:74-78` | V72-01 |
| L73 F72-02 | G552 | L194交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:113-116`，L207交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3237-3242` | V72-02 |
| L74 F72-03 | G553 | L222交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1326-1330`，L236交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:467-471` | V72-03 |
| L75 F72-04 | G554 | L250交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4167-4171`，L264交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4190-4195` | V72-04、V72-09 |
| L76 F72-05 | G555 | L279交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:994-998`，L293交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3797-3799` | V72-05 |
| L77 F72-06 | G556 | L305交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3653-3657`，L319补 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolPackage.kt:634-636` | V72-06 |
| L78 F72-07 | G557 | L331交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt:109-112`，L344交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt:119-122` | V72-07 |
| L79 F72-08 | G558 | L357交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1366-1371` | V72-08 |

> 全部未执行。共同前提为另行获准验证、产品仓根目录、既有 Android SDK/JDK 和 Gradle 依赖齐备。A、E 新测试类尚不存在，B、D 扩展场景尚未编写。每条命令均须实际选中对应场景，零用例或环境缺失不能通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V72-01 | L142 | 原前提 · 筛 核/核 | F72-01，72-A/E 与 W039 接线后 · `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgCandidateIdentityTest" --tests "*ToolPkgRegistryLifecycleTest"` | 44 个清单键、同批重复子包、容器同名、大小写变体、同层双来源换序、合法资产覆盖。正常层级不变、冲突无半写才通过；依枚举换赢家即失败 |
| V72-02 | L143 | 原前提 · 筛 类/类/核 | F72-02，72-B/E 与 W039 接通真实启用 · `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgApiV2RuntimeContractTest" --tests "*ToolPkgLoadOrderTest" --tests "*ToolPkgRegistryLifecycleTest"` | 三种虚拟依赖单独及传递组合、同名实体、版本过高、环。排序与启用一致且不写虚构偏好才通过；版本不符借虚拟项放行或扫描过而启用缺失即失败 |
| V72-03 | L144 | 原前提 · 筛 核 | F72-03，72-C/E 与 W039，隔离偏好 · `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgRegistryLifecycleTest"` | 收件目录返回 null、真实空目录、单子包失败及全坏、主注册失败、依赖移除后冷启。错误分明、坏项不可运行、有效兄弟保留、未决偏好不丢才通过；失败写成禁用或空成功即失败 |
| V72-04 | L145 | 原前提 · 筛 类/核 | F72-04，72-B/E 与 W039，临时制品 · `./gradlew.bat :app:testDebugUnitTest --tests "*PackageScanPublicationGateTest" --tests "*ToolPkgRegistryLifecycleTest"` | 托管、普通文件、子包分别有无消费者。暂停扫描后删除再放行。受阻零改动且 false，无依赖删除后旧代不可复现才通过；先删后拒、假成功或复现即失败 |
| V72-05 | L146 | 原前提 · 筛 类/核 | F72-05，72-C/E、W039、W088，双读者屏障 · `./gradlew.bat :app:testDebugUnitTest --tests "*PackageManagerRefreshLifecycleContractTest" --tests "*ToolPkgRegistryLifecycleTest"` | 首读、后台重扫、主线程强刷、旧引用跨两轮。旧视图稳定且本轮包、类型和错误同代才通过；中间空态、容器混入或主线程阻塞即失败 |
| V72-06 | L147 | 原前提 · 筛 类/核 | F72-06，72-C/D/E 与 W039，假执行器 · `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgManagerTest" --tests "*ToolPkgRegistryLifecycleTest"` | 激活后同名换内容、删工具、撤包及等内容对照。旧解析不得新执行，新版仅按原激活条件执行，未变引擎不受影响才通过；误撤新版、旧脚本再入或重放即失败 |
| V72-07 | L148 | 原前提 · 筛 类/核 | F72-07，72-D/E 与 W039，受控回调 · `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgManagerTest" --tests "*ToolPkgRegistryLifecycleTest"` | 注册间隙发新版、同扫描代改顺序、首监听抛错、取消、注销再订阅。修订号单调递增、普通失败可见且其余可达、取消传播才通过；旧值盖新、漏报或重复登记即失败 |
| V72-08 | L149 | 原前提 · 补 · 筛 核/核 | F72-08，72-A/E 与 W039，模拟读取计数 · `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgCandidateIdentityTest" --tests "*ToolPkgRegistryLifecycleTest"` | 摘要后一次读取失败，内容不变再明确强刷，另测拒绝清单变化和连续成功命中。无后台重放、手动重扫可恢复、有效命中不重复注册才通过；永久失败命中或绕过拒绝即失败 |
| V72-09 | L150 | 原前提 · 补 · 筛 类/类/核 | F72-04、06、07，72-D/E 与 W039，既有与拟增测试齐备 · `./gradlew.bat :app:testDebugUnitTest --tests "*PackageManagerHardeningTest" --tests "*ToolPkgManagerTest" --tests "*ToolPkgRegistryLifecycleTest"` | 有活动上下文时连续刷新、禁用、清理、再获取、旧释放晚到。旧引擎仅销毁一次，clear 后可新取，destroy 后拒绝，正常与取消终态可分才通过；泄漏、误销毁或吞取消即失败 |

<a id="q73"></a>

#### 73 扩展钩子次序、预算与界面回执

[原篇](73_toolpkg_hook_delivery.md) · 第 7 章 L137–143 · 第 8 章起于 L144 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L90 F73-01 | G559 | L165交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:151-156`，L180交 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookRegistry.kt:119-123` | V73-01 |
| L91 F73-02 | G560 | L194交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookExecutionBudget.kt:63-68`，L209交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:129-134` | V73-02、V73-03 |
| L92 F73-03 | G561 | L224交 `apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt:59-63`，L238交 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:1073-1078` | V73-04 |
| L93 F73-04 | G562 | L253交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:305-310`，L268交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:330-333`，L281交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:344-348` | V73-05、V73-06 |
| L94 F73-05 | G563 | L295交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt:76-79`，L308交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt:93-98` | V73-07 |
| L95 F73-06 | G564 | L323交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt:33-36`，L336交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt:168-172` | V73-08 |
| L96 F73-07 | G565 | L350补 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:1320-1324`，L364交 `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:1903-1907`，L378交 `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSync.kt:133-137` | V73-09 |
| L97 F73-08 | G566 | L392交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt:156-161` | V73-10 |

> 以下均未执行。U 表示未来获准后在产品根使用仓库规定的 JDK、Android SDK、完整本机输入和离线 Gradle 缓存。第 5 章名字含 73 的 7 个测试类及下列方法目前均不存在，先由各卡补齐。D 另需获准的隔离调试机、已装匹配 Debug 包、本地合成插件与无真实账号的测试会话。D 命令只启动应用，随后执行样本所述操作。未满足前提、无匹配测试或漏收证据均保持待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V73-01 | L150 | 原前提 · 筛 核/类 | F73-01 → 73-A，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookInput73Test.replace*" --tests "*ChatInputHookSubmissionTest"` | 同包逆序声明 b、a，a 返回替换乙，b 允许，外层再见乙。跨包按加载序，普通及队列各只提交乙一次。另测 block、consume 均零发送 · 恢复甲、顺序错或消费后发送 |
| V73-02 | L151 | 原前提 · 筛 核/类 | F73-02 → 73-A，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookInput73Test.failure*" --tests "*PendingQueueSubmissionTest"` | Result.failure、空消息失败对象和业务错误含 timed out 均停止提交，取消原样传播。真超时保留已接受修改及一次告知，合法 null 允许 · 普通失败放行、取消变提示或队列已受理后重发 |
| V73-03 | L152 | 原前提 · 筛 核 | F73-02/03 → 73-A/B、W039、72-C、W059，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookClock73Test.deadline*"` | 输入、Prompt、摘要各跑 10 秒预算和 6 秒首项，下一项约 4 秒。另测 40ms 余量、准备 30ms、执行 25ms。拒绝晚变更，新阶段单独计算 · 晚变更进入文本、每项重获全额或截断消息接管 |
| V73-04 | L153 | 原前提 · 筛 核 | F73-03 → 73-B，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookClock73Test.slot*"` | 同一 slot 两订阅者，首项阻塞 12 秒，另 slot 正常。10 秒截止后不启第二项，同 slot 下一观察可继续，父取消立即停止准入。记录等待与清理分段耗时 · 等到 12 秒才放行、误取消同包其他调用、父超时被吞 |
| V73-05 | L154 | 原前提 · 筛 核/类 | F73-04 → 73-C，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookReply73Test.order*" --tests "*ToolPkgVariantSnapshotTest"` | 暂停转发时投甲、乙和终值甲乙，恢复后只得甲乙。另测无中间帧、两次相同帧、迟到帧及持久化变体。接管只一次 · 缺尾、重复整段、误删相同帧或再请求模型 |
| V73-06 | L155 | 原前提 · 筛 核 | F73-04 → 73-C、63-D，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookReply73Test.cancel*"` | 注册前、转发中、join 时取消。旧流收尾与同聊天新流重叠。宿主执行清理，迟到数据不发布，新控制器可取消 · 旧回调清新实例、取消被正常结束掩盖或遗留待取消记录 |
| V73-07 | L156 | 原前提 · 筛 核 | F73-05 → 73-D，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookReplay73Test"` | 主视图更新后关闭，浮窗仍开。暂停重放后切后台，再开同 ID。只重放当前打开代和仍有效应用状态，实时已送达不重复 · 关闭后旧 opened、后台收到过期前台或跨窗吞事件 |
| V73-08 | L157 | 原前提 · 筛 核 | F73-06 → 73-E，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookLifecycle73Test"` | 固定测试容量 2，暂停消费者投 3 件，再替换订阅。单独覆盖大载荷和同步拒绝。记录拒收原因，原订阅内有序，新订阅不收旧件，拒绝无 started · 无界增长、静默覆盖、跨代投递或改变拦截结果 |
| V73-09 | L158 | 原前提 · 筛 核/类/类 | F73-07 → 73-F，U，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ComposeEdit73Test" --tests "*ComposeDslDispatchGuardTest" --tests "*ComposeDslTextInputSyncTest"` | 输入甲失败后收到 complete，再点保存及迟到旧票。保存与关闭均 0。新输入乙同步成功后显式保存一次，按钮失败保持弹窗，取消释放等待者 · 失败变成功、等待悬挂或旧票释放新队首 |
| V73-10 | L159 | 原前提 · 机 · 筛 核 | F73-08/07 → 73-G/F，U+D，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookDialog73Test"`，`adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1` | 点击两聊天各一消息，使用无冲突、自定义标题、同值及不同值身份键四种结果。核原包、消息、模块和界面状态一致。模拟编辑失败、关闭重开及旧回调 · 键不一致仍显示、合法字段丢失、误关或重开后旧动作生效 |

<a id="q74"></a>

#### 74 MCP 部署状态、共享连接与工具目录

[原篇](74_mcp_session_state.md) · 第 7 章 L121–126 · 第 8 章起于 L127 · 7 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L68 F74-01 | G567 | L145交 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:519-521`，L157交 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:457-459`，L169同 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:579-582` | V74-01 |
| L69 F74-02 | G568 | L182交 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:732-736`，L196交 `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:861-865` | V74-02 |
| L70 F74-03 | G569 | L210交 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:838-842`，L224交 `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:939-943` | V74-03 |
| L71 F74-04 | G570 | L238交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4086-4091`，L253交 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4109-4112` | V74-04 |
| L72 F74-05 | G571 | L266交 `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:578-583`，L281交 `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:404-407`，L294交 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt:495-499` | V74-05 |
| L73 F74-06 | G572 | L308交 `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:648-652`，L322交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:686-689` | V74-06 |
| L74 F74-07 | G573 | L335交 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPSharedSession.kt:30-32`，L347补 `apps/android/src/main/java/com/kiyori/runtime/tools/system/Terminal.kt:236-240` | V74-07 |

> 均未执行。以下是后续另获授权、有本机 Android 工具链及离线依赖、在产品根补齐第 5 章拟建类后可用的命令。所有模拟只在本机内存完成，不启动真实插件、终端或桥服务。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V74-01 | L133 | 原前提 · 筛 核/类 | F74-01，74-A、W002 接通假部署 · `./gradlew.bat :app:testDebugUnitTest --tests "*McpDeploymentLifecycleTest" --tests "*McpDeploymentCommandLoadingTest"` | 配置不变、自改、并发禁用、卸载、保存后取消。仅自改确认后使用新代，冲突不覆盖，取消只释放本次，拒绝发布不计成功。旧代成功或重复提交即失败 |
| V74-02 | L134 | 原前提 · 补 · 筛 核/类 | F74-02，74-B、W002 接入模拟服务表 · `./gradlew.bat :app:testDebugUnitTest --tests "*McpCatalogPublicationTest" --tests "*McpPluginRuntimeIdentityTest"` | 改名、同名展示、历史映射不明和本地原键。显示修改不中断当前连接，下次发现与派发同键，歧义停止。错键、双注册或改 ID 即失败 |
| V74-03 | L135 | 原前提 · 筛 核/类 | F74-03，74-B/C、W002 接入假时钟 · `./gradlew.bat :app:testDebugUnitTest --tests "*McpCatalogPublicationTest" --tests "*MCPBridgeClientTest"` | 一天前一毫秒、恰一天、指纹变化、明确空表、缺数组、写盘失败。合法缓存可读，空成功撤旧，失败显式未确认。旧表重新发布或失败当空均失败 |
| V74-04 | L136 | 原前提 · 筛 核 | F74-04，74-B/C 与 W039 接通包激活 · `./gradlew.bat :app:testDebugUnitTest --tests "*McpCatalogPublicationTest"` | A、B 缩为 B，再减至空，激活期间禁用再启用，后发先回。处理器与新提示一致，旧完成不能写回。残留 A 或旧回执覆盖即失败 |
| V74-05 | L137 | 原前提 · 筛 核/类/类 | F74-05，74-C 在准入前后设置等待点 · `./gradlew.bat :app:testDebugUnitTest --tests "*McpSessionLifecycleTest" --tests "*MCPManagerTest" --tests "*MCPToolExecutorTest"` | 两请求共享连接，第二个取消，读定义时卸载重装，提交后失联与 shutdown。旧代未准入无发送，已准入至多一次，计数归零，新代可显式重连。混代、重放或取消丢失即失败 |
| V74-06 | L138 | 原前提 · 筛 核/类 | F74-06，74-B 接入可延迟列表和假状态存储 · `./gradlew.bat :app:testDebugUnitTest --tests "*McpRuntimeStatusTest" --tests "*McpInstallOperationTest"` | 本地及远程删除前后刷新，同名重装、独立状态删除失败。旧回执不建行，不停止新代，部分完成可识别。孤行复生或重删新安装即失败 |
| V74-07 | L139 | 原前提 · 筛 核 | F74-07，74-D、W002 接入假终端 · `./gradlew.bat :app:testDebugUnitTest --tests "*McpSharedSessionLifecycleTest"` | 健康并发复用、会话消失、同 ID 换代、取消创建、迟到清理。每代至多一个共享引用，不传旧 ID，专用会话独立释放。旧引用复用或误关新代即失败 |

<a id="q75"></a>

#### 75 扩展市场下载、安装标识与本地状态

[原篇](75_market_install_consistency.md) · 第 7 章 L117–122 · 第 8 章起于 L123 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L78 F75-01 | G574 | L142交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt:715-717`，L154交 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:183-186` | V75-01 |
| L79 F75-02 | G575 | L167交 `apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt:119-122`，L180交 `apps/android/src/main/java/com/kiyori/platform/util/SkillRepoZipPoolManager.kt:80-84`，L194交 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:216-219` | V75-02 |
| L80 F75-03 | G576 | L207交 `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:174-178`，L221交 `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:186-190` | V75-03 |
| L81 F75-04 | G577 | L235交 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt:66-69`，L248交 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:109-113` | V75-04 |
| L82 F75-05 | G578 | L262交 `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:194-198` | V75-05、V75-08 |
| L83 F75-06 | G579 | L276交 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt:435-438`，L289交 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt:169-173` | V75-06 |
| L84 F75-07 | G580 | L303交 `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:181-183` | V75-07 |

> 全部待验。前提为后续授权、产品根原工具链和 Android 本机输入齐备、第 5 章相应改动及拟建用例已落地。下表新测试类当前均不存在，既有测试注明需扩展。只用合成条目、隔离临时目录、假网络和受控调度，不访问真实账号。命令从产品根串行执行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V75-01 | L129 | 原前提 · 补 · 筛 核/类 | F75-01，75-A/B/D，拟建选择夹具 · `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketSelectionTest" --tests "*ArtifactMarketCompatibilityTest"` | 顺序颠倒、同 ID 多资产、目标缺失、宿主范围不符和 API 不符均不得错下或写标；合法双代与历史选中项下载、摘要、标记同版才通过，任一错位失败 |
| V75-02 | L130 | 原前提 · 补 · 筛 核 | F75-02，75-A/C/D，拟建仓库夹具 · `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketRepoSourceTest"` | 同分支缓存旧 ZIP 后选择新版、固定来源、MCP 默认分支无历史证明、资产乱序。新内容或明确拒绝且保旧，统计至多一次命中目标才通过；旧件记新、下载失败取池或统计错项失败 |
| V75-03 | L131 | 原前提 · 补 · 筛 核 | F75-03，75-B/D/F、W039，拟建双请求屏障 · `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketArtifactAttemptTest"` | 同源脚本更新、同摘要幂等、内置、异源同名、两个条目同一 ToolPkg、下载中本地替换。只允许确认的目标提交，迟到者不改文件和标记才通过；丢失本地变更或误放行失败 |
| V75-04 | L132 | 原前提 · 补 · 筛 核/类 | F75-04，75-E/F，拟建多根夹具 · `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketInstallProjectionTest" --tests "*MarketInstallMarkerTest"` | 旧完整标记、Skill 双根、MCP 缺一项和混版、坏文件、同名不同散列。遍历顺序反转结果一致且只有完整匹配确认为已安装才通过；误认、损坏其他项或读时写盘失败 |
| V75-05 | L133 | 原前提 · 补 · 筛 核 | F75-05，75-D/E/F/G、W039，拟建提交与文案夹具 · `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketInstallReceiptTest"` | 单独注入提交前拒绝、第二根失败、脚本缺配置、通知后刷新失败、统计失败。分开核落盘真相和呈现，已提交制品产生一次目录失效，重读不重装且主因保留才通过；任一误报失败 |
| V75-06 | L134 | 原前提 · 补 · 筛 类/核 | F75-06，75-F，扩展既有排序测试，拟建跨页测试 · `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketBrowseLoadingTest" --tests "*MarketCrossPageTest"` | 两个等值不同引用的排名页中间更改本地状态，详情切 A→B 后逆序完成，再在另一页安装。两页按各自版本收敛且过期读不覆盖才通过；安装中误点或按钮回旧失败 |
| V75-07 | L135 | 原前提 · 补 · 筛 核/类 | F75-07，75-B，拟建双调度器和删除失败夹具 · `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketDownloadHandoffTest" --tests "*MarketDownloadFilesTest"` | 空文件、校验失败、下载中取消、校验完成调度返回前取消、删除拒绝及并行文件。可删时无本次遗留，拒删时可诊断且保主因，他件不变才通过；误删、吞取消或假报未提交失败 |
| V75-08 | L136 | 原前提 · 补 · 机 · 筛 核/类/类 | F75-05、06，75-F/G，拟建账号与资源断言，扩展跨页夹具 · `.\gradlew.bat :app:testDebugUnitTest --tests "*MarketCrossPageTest" --tests "*MarketManageOperationTest" --tests "*MarketInstallStateStoreTest"` | 假账号 A→B、退出、旧管理读取迟到、公开安装仍进行、页面重建。管理列表和通知无串号，设备安装保留，八组文案键与占位一致，进度终态释放才通过；重发、抹除本地事实、将重读失败显示成安装失败均失败 |

<a id="q76"></a>

#### 76 工作区文本编辑、差异复核与撤销

[原篇](76_workspace_editor_integrity.md) · 第 7 章 L97–102 · 第 8 章起于 L103 · 9 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L57 F76-01 | G581 | L124交 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:548-553`，L139交 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorState.kt:65-68` | V76-01 |
| L58 F76-02 | G582 | L152交 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt:430-435`，L167交 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt:2639-2643` | V76-02 |
| L59 F76-03 | G583 | L181交 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1446-1450` | V76-03、V76-10 |
| L60 F76-04 | G584 | L195交 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1420-1421`，L206交 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:556-559` | V76-04 |
| L61 F76-05 | G585 | L219交 `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:449-454`，L234补 `apps/android/src/main/java/com/kiyori/data/engines/WorkspaceMutationCoordinator.kt:157-162` | V76-05 |
| L62 F76-06 | G586 | L249交 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:1279-1283`，L263同 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:981-984` | V76-06 |
| L63 F76-07 | G587 | L276交 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt:848-852`，L290交 `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt:346-349` | V76-07 |
| L64 F76-08 | G588 | L303交 `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:169-173` | V76-08 |
| L65 F76-09 | G589 | L317交 `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:1096-1099`，L330交 `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1752-1756` | V76-09 |

> 各项均未执行。U 需后续另获测试授权、产品根目录、既有 Gradle/JDK/Android SDK 与本机依赖齐全，补齐第 5 章拟增类或既有类中的新增用例。A 另需授权隔离 Android 设备及对应 instrumentation 夹具。只用合成数据、假 provider 和假撤销器，禁止真实 Git 写、真实用户文件和网络。未发现用例或未满足前提保持待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V76-01 | L109 | 原前提 · 筛 类 | U，F76-01，76-A/C、W060，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceEditorStateTest"` | 补同时间戳 A→外部 C、编辑 B，要求零写不关；磁盘 A 写 B 期间输入 D 则基线 B、草稿 D 未保存。清 D 或错误关闭失败 |
| V76-02 | L110 | 原前提 · 机 · 仪 核 | A，F76-02，76-B，`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.webview.workspace.editor.WorkspaceEditorInputAndroidTest"` | 拟增。反向选中 x，邻接表情，组合 n、ni、提交你，以及仅 finish 两次。一次撤销得原选区与 x，重做得最终稿，重复通知、残留 ni 或控件与外部不符失败 |
| V76-03 | L111 | 原前提 · 机 · 仪 核 | A，F76-03，76-E、W084，`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.details.WorkspaceEditorSessionAndroidTest"` | 拟增。提交 B 后分别在回执前和刷新中输入 C，均需保留 C 及离开保护。同稿 B 正常清脏；刷新到外部 D 后可无提示覆盖即失败 |
| V76-04 | L112 | 原前提 · 机 · 仪 核 | A，F76-04，76-E、W084，`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.details.WorkspaceEditorSessionAndroidTest"` | 拟增。固定目录及文件，脏稿点撤销后取消，原稿可继续编辑、撤销器零调用。确认后假执行失败也保稿，成功仅调用一次。任一反向失败 |
| V76-05 | L113 | 原前提 · 筛 类/核 | U，F76-05，76-C，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceChangesParserTest" --tests "*WorkspaceTextProjectionTest"` | 后者拟增。Linux 回读旧值、异值、失败均不得 Applied，正确 UTF-8、BOM、CRLF 样本逐字节相同才成功。原本地四例保持，开通 SAF 编辑或假成功失败 |
| V76-06 | L114 | 原前提 · 筛 核 | U，F76-06，76-D，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceSnapshotProofTest"` | 拟增。分片和平铺对象各测正确、缺失、同长损坏、非 UTF-8。损坏零写，非文本不误显，正确回读后更新一次；写后异值仍更新清单或报成功失败 |
| V76-07 | L115 | 原前提 · 筛 类 | U，F76-07，76-B，`.\gradlew.bat :app:testDebugUnitTest --tests "*EditorIncrementalLayoutTest"` | 补三行文本首行缩进及注释，含反向选区和表情。撤销等于操作前，重做等于首次操作后，比较文字、选区、行索引。光标跑到末行失败 |
| V76-08 | L116 | 原前提 · 筛 核/核 | U，F76-08，76-C/D、W084，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceSnapshotProofTest" --tests "*WorkspaceTextProjectionTest"` | 两类拟增。空清单、损坏清单、对象不可读、取消四路，只有合法空集可报无变化。故障得空或 0/0、转换取消均失败 |
| V76-09 | L117 | 原前提 · 筛 核/法 | U，F76-09，76-C、W084，`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceTextProjectionTest" --tests "*NativePlanModeAndChangesTest.gitPorcelainNumstatWorktreesAndUnifiedDiffParsersWorkAccurately"` | 首类拟增。仅 BOM、仅 CRLF、混合、末尾换行、完全相同、普通增删。异字节不报无更改，保留旧行号，纯展示零写；误判或重写失败 |
| V76-10 | L118 | 原前提 · 机 · 仪 核 | A，F76-03/04，76-E、W084，`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.details.WorkspaceEditorSessionAndroidTest"` | 拟增。写入冲突后选择重载，注入读失败与成功，前者仍可取回原稿并可见错误，后者以新内容为准。尝试切文件、返回，失败稿无提示丢失即失败 |

<a id="q77"></a>

#### 77 浏览器用户脚本的更新、启停与同步

[原篇](77_userscript_lifecycle.md) · 第 7 章 L129–135 · 第 8 章起于 L136 · 6 条发现 · 6 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L75 F77-01 | G590 | L153交 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:376-380`，L167交 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:255-259` | V77-01 |
| L76 F77-02 | G591 | L181交 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:2681-2688` | V77-02 |
| L77 F77-03 | G592 | L198交 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt:194-201`，L215交 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt:952-955` | V77-03 |
| L78 F77-04 | G593 | L228交 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:2094-2097`，L241补 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/userscript/storage/UserscriptJsonStore.kt:161-165` | V77-04 |
| L79 F77-05 | G594 | L255交 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStore.kt:24-27` | V77-05 |
| L80 F77-06 | G595 | L268补 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:823-828`，L283交 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStore.kt:166-171` | V77-06 |

> 以下命令均未执行。共用前提为另获测试授权、产品根目录、既有 Android 工具链和依赖可用，先落实对应工单与拟建用例。设备项另需专用测试设备及安装授权，使用受控离线样本。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V77-01 | L142 | 原前提 · 补 · 筛 核/类 | F77-01 / 77-A，拟建测试与本地响应替身。`.\gradlew.bat :app:testDebugUnitTest --tests "*UserscriptUpdateSourceTest" --tests "*UserscriptManagementPolicyTest"` | 已装 v1，完整 v2、仅头 v2、历史仅外部依赖样本、同版、降版、已换修订、取消本地导入。合法完整更新确认后切换一次，原有纯依赖行为保持，完整源退化为仅头时明确失败且旧源不动。上述退化进入候选、静默换源或误提交均失败。 |
| V77-02 | L143 | 原前提 · 筛 类/类 | F77-02 / 77-B、W012，扩展方法尚不存在。`.\gradlew.bat :app:testDebugUnitTest --tests "*UserscriptPageStatusPolicyTest" --tests "*UserscriptMatcherTest"` | 同一页停启、历史地址从排除到匹配、同 URL 换修订、纯重算、强制新页。重启用为 MATCHED，同代真实成功保留，旧停用或跨代成功覆盖即失败。 |
| V77-03 | L144 | 原前提 · 补 · 机 · 仪 核 | F77-03 / 77-C，拟建设备测试，支持现有用户脚本的 WebView，双标签。`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.browser.userscript.runtime.UserscriptStorageSyncTest"` | A 单写与批写、删除、JSON null，B 有监听和无监听各一次。读值、批读、键列表与当前提交一致，监听中立即读到新值，来源不回响。只在刷新后正确、重复通知或误删 null 均失败。 |
| V77-04 | L145 | 原前提 · 补 · 筛 核/类 | F77-04 / 77-A、W012，拟建可控调度和隔离存储替身。`.\gradlew.bat :app:testDebugUnitTest --tests "*UserscriptValueCommitTest" --tests "*UserscriptStorageTransactionTest"` | 固定 0→1→2、写后删、删后迟写、写失败及批量交错。通知旧值逐个衔接，删除后不重建，其他项目完整。失序、孤立文件或失败通知成成功均失败。 |
| V77-05 | L146 | 原前提 · 补 · 筛 核 | F77-05 / 77-D、W012，拟建内存测试。`.\gradlew.bat :app:testDebugUnitTest --tests "*UserscriptTabStateStoreTest"` | 两脚本两标签，先停用再删除其中一项，另测批删部分失败、工具删除、关单标签。仅已删项目跨标签清空，停用和失败项保留。晚到保存复活、残留或误清即失败。 |
| V77-06 | L147 | 原前提 · 补 · 筛 核 | F77-06 / 77-E、77-A、W012，拟建延迟返回夹具。`.\gradlew.bat :app:testDebugUnitTest --tests "*WebSessionUserscriptUiStateStoreTest"` | 单查与全部检查乱序，等待时删除、同版改修订、新检查先返回。仅当前票据可改列表与检查标记，空搜索及批量计数一致。旧候选复现、旧 finally 提前结束新检查或误清新结果即失败。 |

<a id="q78"></a>

#### 78 浏览器书签导入、目录合并与回读

[原篇](78_browser_bookmarks_merge.md) · 第 7 章 L126–132 · 第 8 章起于 L133 · 5 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L89 F78-01 | G596 | L151交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:512-516`，L165交 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt:389-391` | V78-01、V78-03、V78-07 |
| L90 F78-02 | G597 | L177交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:479-482`，L190交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:491-493` | V78-02 |
| L91 F78-03 | G598 | L202交 `apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt:122-127`，L217交 `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:891-895` | V78-04 |
| L92 F78-04 | G599 | L231交 `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:260-264` | V78-06 |
| L93 F78-05 | G600 | L245交 `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt:464-468` | V78-05 |

> U 指另获授权、产品根具备指定 JDK、Android SDK、离线依赖和 Gradle 包装器。D 另需可重置的隔离 Android 测试设备、测试提供方及授权安装的同提交 Debug 包。现有类中的增量断言和 78-B 新测试类均尚未编写。所有命令都未运行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V78-01 | L139 | 原前提 · 筛 类 | U，F78-01 → 78-A，`.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserLibraryTransactionTest"` | 用 22、11 并列样本，先序列化再回读，两次导入分取 100、120。首轮 22=X、11=Y 且相对位次保留，次轮逐字段不变才过。仅计数相等、换位或再刷时间均失败 |
| V78-02 | L140 | 原前提 · 筛 类/类 | U，F78-02 → 78-A，`.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserLibraryTransactionTest" --tests "*BookmarkMergePlanTest"` | 旧大写主机加默认端口自导两轮，另加 /b、不同片段、不同查询顺序与异父同址。原 ID、原文和合法重复数不变才过。多一条或吞掉不同路径失败 |
| V78-03 | L141 | 原前提 · 筛 类/类/类/类 | U，F78-01/02 → 78-A，`.\gradlew.bat :app:testDebugUnitTest --tests "*BookmarkFolderIndexTest" --tests "*WebSessionBookmarkPolicyTest" --tests "*BrowserLibraryTransactionTest" --tests "*BrowserRecordOrderTest"` | 树样本分别导空库、秘密 S、单独 C。预期 3/5、3/5、1/0。互换 A/B 并回读再合并按新序配对。混源、断父、环、重复 ID、旧排列缺成员均应拒绝，误折叠、串空间或无效输入提交失败 |
| V78-04 | L142 | 原前提 · 补 · 机 · 筛 核 | U+D，F78-03 → 78-B/C，拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "*BookmarkImportTransferTest"`，设备双入口手动旋转与离开 | 空 URI 零写，非空合法 URI 或文本确认后卡住解码再卸载，放行后仍按冻结空间一次提交。已进 edit 再退出也仅一次。旧页提示、改投普通空间、零次或双提交失败。杀进程不计入确认后离页样本 |
| V78-05 | L143 | 原前提 · 筛 类/类/类 | U，F78-05 → 78-B/C，`.\gradlew.bat :app:testDebugUnitTest --tests "*BookmarkArchiveIOTest" --tests "*BrowserBookmarkFilesTest" --tests "*BrowserModalUiTest"` | 合法 JSON 补空格到限值及多一字节，文件和文本前者可读后者零写。另测 BOM、非法 UTF-8、不完整代理对和剪贴板 100000/100001。丢草稿、越界接受、取消仍写或普通改名不裁剪失败 |
| V78-06 | L144 | 原前提 · 机 · 筛 类 | U+D，F78-04 → 78-C，`.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserModalUiTest"`，设备分别从两入口导出、复制 | 在 A 搜“顶层”仅 e 命中，菜单明确按当前树，两种备份仅 A、C 和 a、b、c。根目录切标题/时间排序后再导仍为 3/5，手动序不变。文案暗示仅搜索结果、丢空盒或错误改变归档顺序失败 |
| V78-07 | L145 | 原前提 · 机 · 筛 核/类 | U+D，F78-01 至 05 → 78-A/B/C，`.\gradlew.bat :app:testDebugUnitTest --tests "*BookmarkImportTransferTest" --tests "*BrowserLibraryTransactionTest"`，设备用合成提供方中断输出 | 插入新目录及内容时在第二键前抛错，重开仍见完整旧树。正常路径重开见完整新树。另测损坏原值、短读停滞、输出抛错、关闭失败、重建丢快照。须无替代空库、无成功提示、无自删外部文件。出现两键版本不一致、伪成功或自动重试失败 |

<a id="q79"></a>

#### 79 办公扩展工具协议与文件往返

[原篇](79_office_extension_contract.md) · 第 7 章 L126–131 · 第 8 章起于 L132 · 10 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L73 F79-01 | G601 | L154交 `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:30-33`，L167交 `extensions/office_suite/resources/runtime/kiyori_office/paths.py:145-148` | V79-01 |
| L74 F79-02 | G602 | L180交 `extensions/office_suite/src/shared/runtime.ts:517-521`，L194交 `extensions/office_suite/src/shared/runtime.ts:907-910` | V79-02 |
| L75 F79-03 | G603 | L207交 `extensions/office_suite/resources/runtime/kiyori_office/office.py:181-185`，L221交 `extensions/office_suite/resources/runtime/kiyori_office/protocol.py:239-244` | V79-03 |
| L76 F79-04 | G604 | L236交 `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:357-361`，L250交 `extensions/office_suite/resources/runtime/kiyori_office/validate.py:297-300` | V79-04 |
| L77 F79-05 | G605 | L263交 `extensions/office_suite/resources/runtime/kiyori_office/readers/xlsx_reader.py:157-160`，L276交 `extensions/office_suite/resources/runtime/kiyori_office/office.py:299-302` | V79-05 |
| L78 F79-06 | G606 | L289交 `extensions/office_suite/resources/runtime/kiyori_office/validate.py:348-353` | V79-06 |
| L79 F79-07 | G607 | L304交 `extensions/office_suite/resources/runtime/kiyori_office/readers/pptx_reader.py:117-122` | V79-07 |
| L80 F79-08 | G608 | L319交 `extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py:165-167`，L331交 `extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:101-105` | V79-08 |
| L81 F79-09 | G609 | L345交 `extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py:175-179`，L359交 `extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:336-340` | V79-09 |
| L82 F79-10 | G610 | L373交 `extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:678-681` | V79-10 |

> 以下均未运行。共同前提为另获执行许可，在隔离产品副本根已有仓库虚拟环境、pytest、相应离线库，按 `docs/TODO/office_document_suite/index.md:252` 令 PYTHONPATH 指向 `extensions/office_suite/resources/runtime`。Node 使用本地既有依赖与同源候选 dist，在文件和终端替身内运行。79-A 两个文件及全部选择器均为拟建，尚不存在。V79-11 使用既有入口。缺前提保持待验，不能按跳过计通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V79-01 | L138 | 原前提 | F79-01，79-A/C/D，文件替身及临时工作根。`node --test --test-name-pattern=source_identity tools/example_packages/office_roundtrip.test.mjs`、`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k source_identity` | Linux 同路径、Android 别名、两输入与独立旧目标。无原地声明拒绝改源，明确合法 Linux 原地一次，独立目标按 overwrite。任一误改或未授权 move 失败 |
| V79-02 | L139 | 原前提 | F79-02，79-A/D/E，三页合成 PDF。`node --test --test-name-pattern=partial_delivery tools/example_packages/office_roundtrip.test.mjs`、`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k partial_delivery` | 正常三页一一对应。第二页复制失败、移动未知和 Python 写入失败分开注入，保留第一页、明确第二页状态、第三页未发。漏报、重跑或丢源失败 |
| V79-03 | L140 | 原前提 | F79-03，79-A/B，临时文本。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k double_budget` | 1000 限额，短文本、1200 字末尾标记、长 diff 与结构结果。短文原样，超限从最终回执可恢复完整对应内容。路径只到前缀、缺末字、保存失败仍称成功均失败 |
| V79-04 | L141 | 原前提 | F79-04，79-A/F，python-docx。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k merge_bookmark` | ID 同名异、名同 ID 异、全唯一和交错合法端点。冲突时拒绝且旧目标不变，合法合并可重开、锚点唯一、严格检查通过。错跳或误拒失败 |
| V79-05 | L142 | 原前提 | F79-05，79-A/G，openpyxl 与 CSV。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k row_coverage` | 同名表 499、500、501 行，差异只在最后一行。完整范围给正确比较，部分范围明确截行且不得判相同。漏行未标或取消格数护栏失败 |
| V79-06 | L143 | 原前提 | F79-06，79-A/H，受控 XML 工作簿。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k formula_result_type` | 公式返回井号字符串、数值 0、错误型缓存和缺失缓存。前二者通过，后二者 strict 拒绝，缺值读回 null。任一误判或擅自重算失败 |
| V79-07 | L144 | 原前提 | F79-07，79-A/I，python-pptx。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k grouped_text` | 两层组内文字框和表格，组外同文。按子 ID 改字再读，图层顺序匹配、比较命中、原组和 EMU 保持。缺字、多次计入或改动动效失败 |
| V79-08 | L145 | 原前提 | F79-08，79-A/D/E，三页标号 PDF 和图片池替身。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k page_identity`、`node --test --test-name-pattern=page_identity tools/example_packages/office_roundtrip.test.mjs` | text/layout 选 2–3 保留 pages=[1,2]，导航及对应图片标 2、3，tables 保留 1 基。注册失败仍交文件并报未完成审阅。错页、缺页号或伪成功失败 |
| V79-09 | L146 | 原前提 | F79-09，79-A/E，pypdf。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k empty_selection` | 省略范围按原规则，选第 2 页仅旋转该页 90 度。空白、分隔符、逆序、越界须在写前失败。意外扩大、误改输入或旧目标失败 |
| V79-10 | L147 | 原前提 | F79-10，79-A/E，渲染器计数替身。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k image_limit` | 第 2–4 页上限 1 应拒绝且零次渲染。上限 3 应按序三次。省略范围按原默认规则，已导出图与最多八张附图独立统计。多写或静默少写失败 |
| V79-11 | L148 | 原前提 · 机 | 全部工单联合，原有依赖及可用的合成文件设备环境。`.\.venv\Scripts\python.exe -B -m unittest discover -s ci\test -p test_office_suite_contract.py`、`node --test tools/example_packages/office_suite.test.mjs`、`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests` | 既有断言全保留后，另在授权离线设备从文档内部打开已装同源包，四格式各做另存、读回、校验、预览。核源摘要、打印区、图表、页序与字体。设备未验保留待验，任一误覆盖、失真未报或结构与图像不符即失败 |

<a id="q80"></a>

#### 80 外部对话任务、排队与流式回执

[原篇](80_external_chat_job_settlement.md) · 第 7 章 L129–137 · 第 8 章起于 L138 · 6 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L84 F80-01 | G611 | L157交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:356-359`，L170交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:690-692` | V80-01、V80-07、V80-08 |
| L85 F80-02 | G612 | L182交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:314-318`，L196交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:474-476` | V80-02 |
| L86 F80-03 | G613 | L208交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:592-595`，L221交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:596-600` | V80-03 |
| L87 F80-04 | G614 | L235交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1645-1650`，L250交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1712-1715` | V80-04 |
| L88 F80-05 | G615 | L263交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:429-432`，L276交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:506-508` | V80-05 |
| L89 F80-06 | G616 | L288交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:343-348`，L303交 `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:299-302` | V80-06、V80-08 |

> 以下命令仅供后续获准的开发者在产品根、Android/JDK 与本地依赖齐备、测试隔离且禁止实网时使用。`docs/doc-src/dev-core/QUALITY_VALIDATION.md:82` 列出单测入口。第 5 章三个拟建测试类当前均不存在，V80-01 至 07 须先按表实现对应方法。V80-08 只选已存在的离线测试方法。均未执行。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V80-01 | L144 | 原前提 · 补 · 筛 核 | F80-01，80-A/B，拟建 readFlushWake · `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.readFlushWake"` | A 落盘失败后暂停恢复，分别让查询、B 提交、恢复协程先补写。不重启、不再提交 A，三序均投原结果且执行一次通过。只见可查、未投或重跑失败 |
| V80-02 | L145 | 原前提 · 补 · 筛 核 | F80-02，80-A/B，拟建 serviceCancellation · `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.serviceCancellation"` | 登记后未进体、执行中、结果已待写三个时点取消父作用域，同实例重开。三者依次为中断未知、中断未知、保留原结果且释放活动额通过。残留活动、覆盖答案或新执行失败 |
| V80-03 | L146 | 原前提 · 补 · 筛 核 | F80-03，80-A/B，拟建 deliveryHandoff · `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.deliveryHandoff"` | 领租后首调度前取消，再交换旧退避退出和新扫描顺序。新代可接管、无并行投递、迟到释放不删新租约通过。悬空、漏唤醒或双发失败 |
| V80-04 | L147 | 原前提 · 补 · 筛 核 | F80-04，80-C，拟建 lateReceipt · `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.tools.builtin.standard.ExternalTurnReceiptTest.lateReceipt"` | 外部异步执行与建流分别在受理前超时、等待中取消、取流前断开。迟到 Accepted 仅请求停止原轮，Busy/Rejected 零停止，下一轮无影响通过。误停、遗留未观察或补发失败 |
| V80-05 | L148 | 原前提 · 补 · 筛 核 | F80-05，80-B，拟建 localDeadline · `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSseLifecycleTest.localDeadline"` | 读端畅通时分别卡正文和终态，再切父取消、管道先关。自身超时一次 error、无 done，父取消传播，关闭不逸出 IO 异常，清理一次通过。错误伪装成功或迟到写失败 |
| V80-06 | L149 | 原前提 · 补 · 筛 核 | F80-06，80-A/B，拟建 failedRequeue · `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.failedRequeue"` | A 失败耗尽，B 占满，分别卡条目、字节和提交失败。原记录保留且不新投，容量释放后原身份累计重排通过。超额、假确认、重算回答或驱逐 B 失败 |
| V80-07 | L150 | 原前提 · 补 · 筛 核 | F80-01/02/03，80-A/B，拟建 restartMatrix · `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.ExternalSettlementTest.restartMatrix"` | 换监听保留在途，换服务复用已加载实例，换进程从合成 v1 文件重建。模拟首次恢复写入受阻再解除，旧任务中断只报未知、无重跑、维护期无越界写通过。误中断、无恢复或丢历史失败 |
| V80-08 | L151 | 原前提 · 筛 法/法/法/法/法/类 | F80-01 至 F80-06，80-A/B/C，现有离线对照，核实选中项 · `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.Round2AuditVerificationTest.R2-08*" --tests "com.kiyori.integration.http.Round2AuditVerificationTest.R2-15*" --tests "com.kiyori.integration.http.Round3AuditVerificationTest.R3-05*" --tests "com.kiyori.integration.http.Round3AuditVerificationTest.R3-06*" --tests "com.kiyori.integration.http.Round3AuditVerificationTest.R3-08*" --tests "com.kiyori.integration.http.SseWriterTest"` | 共享实例、受理互斥、补写、容量、慢消费者和管道关闭全部实际命中并通过才保留旧保证。任一漏选或回归失败。通过也不能替代前七项 |

<a id="q81"></a>

#### 81 本地生图模型、断点传输与安装确认

[原篇](81_local_model_transfer.md) · 第 7 章 L123–129 · 第 8 章起于 L130 · 10 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L72 F81-01 | G617 | L152交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:1677-1681`，L166交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:834-837` | V81-01 |
| L73 F81-02 | G618 | L179交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:1745-1749`，L193交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:1700-1704`，L207交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:1813-1817` | V81-02 |
| L74 F81-03 | G619 | L221交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:511-516`，L236交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:374-378` | V81-03 |
| L75 F81-04 | G620 | L250交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:558-562`，L264交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:577-581` | V81-04 |
| L76 F81-05 | G621 | L278交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:4004-4008`，L292交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelStorage.kt:98-101` | V81-05 |
| L77 F81-06 | G622 | L305交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:355-359`，L319交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:369-373` | V81-06 |
| L78 F81-07 | G623 | L333交 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:184-187`，L346交 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt:64-66` | V81-07 |
| L79 F81-08 | G624 | L358交 `apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt:35-39`，L372交 `apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt:65-67` | V81-08 |
| L80 F81-09 | G625 | L384交 `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt:164-168`，L398交 `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt:270-275` | V81-09 |
| L81 F81-10 | G626 | L413交 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:58-60`，L425交 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:147-151` | V81-10 |

> 以下命令均未执行。共同前提为另获验证授权、产品仓根、满足工具链合同与本机固定输入，Gradle 缓存齐备。V81-01 至 10 为拟建测试，当前不存在。使用独立临时根、合成小文件、伪连接与可替换文件系统，不接公网、不读用户模型、不调用推理。原版受保护路径只作黑盒对照，若无法注入须保留待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V81-01 | L136 | 原前提 · 筛 核 | F81-01，81-A，已有可用目录 · `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelDeliveryReceiptTest.replacement"` | 同名 ZIP 读错、DiT 准备失败、复制中取消原件均不变；正常替换新件齐全且无旧残留才通过，混代或损失失败 |
| V81-02 | L137 | 原前提 · 筛 核 | F81-02，81-A，可控目录枚举 · `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelDeliveryReceiptTest.registration"` | 同 ID、异 ID、缺件 inbox、单次枚举空。未登记无成功且源仍在，再扫成功仅确认一次通过；先删或先报成功失败 |
| V81-03 | L138 | 原前提 · 筛 核 | F81-03，81-B，两组合成镜像 · `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelTransferBoundaryTest.switchSource"` | 单流与四段各测同长异内容、206 缺区间及总量错。拒绝混入，固定内容可证且区间匹配才续传通过；错拼发布失败 |
| V81-04 | L139 | 原前提 · 筛 核 | F81-04，81-B，可计数流 · `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelTransferBoundaryTest.emptyRange"` | 一段连续空 EOF、一次短读后恢复、取消读等待。有限退出、保留已同步段、成功样本字节一致通过；无限开连接或泄漏失败 |
| V81-05 | L140 | 原前提 · 筛 核 | F81-05，81-C，双测试根与偏好写故障 · `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelMoveReceiptTest.restart"` | 首项少 1 字节、两次提交各失败、半途停机与权限撤回。未动保原根，已动可对账，重名不覆盖通过；静默空库或误续失败 |
| V81-06 | L141 | 原前提 · 筛 核 | F81-06，81-B，改名失败与空间边界 · `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.embedded.ModelTransferBoundaryTest.fullPart"` | 满片重开、模拟 416、可信前缀余量正好或少 1 字节。不得反复请求 EOF，证据不足不发布，正确预算才通过；盲改名失败 |
| V81-07 | L142 | 原前提 · 筛 核 | F81-07，81-D/E，移动后阻断扫描 · `.\gradlew.bat :app:testDebugUnitTest --offline --tests "com.kiyori.data.imagegeneration.LocalImageLibraryReceiptTest.afterMove"` | 另一个清单坏、缓存不可读、本条回读失败。区分已提交刷新错和未确认，恢复同 ID 不再复制通过；丢 ID 或虚报失败 |
| V81-08 | L143 | 原前提 · 筛 核/类 | F81-08，81-E/F，Robolectric 服务 · `.\gradlew.bat :app:testDebugUnitTest --offline --tests "com.kiyori.runtime.imagegeneration.LocalImageTransferLifecycleTest.cancelLease" --tests "com.kiyori.runtime.anima.AnimaModelTransferServiceTest"` | 旧取消晚于新启动、重复 start、旧完成与超时。只取消本代、正确停止、锁释放通过；误停、误留或残留锁失败 |
| V81-09 | L144 | 原前提 · 筛 核/法 | F81-09，81-G，注入空间和合成摘要 · `.\gradlew.bat :app:testDebugUnitTest --offline --tests "com.kiyori.data.anima.AnimaExtraResumeTest.space" --tests "com.kiyori.data.anima.AnimaExtraStepsTest.cancelDigestFailureAndForgedDtoPreserveOriginalManifest"` | 6 步已验证，余量 512 MiB 加 10,403,860 字节及少 1 字节。前者仅补第二件，后者拒绝；换清单前始终仅可用 8/12 步才通过。错件抵扣或提前生效失败 |
| V81-10 | L145 | 原前提 · 补 · 筛 核 | F81-10，81-D/E，模拟新实例 · `.\gradlew.bat :app:testDebugUnitTest --offline --tests "com.kiyori.data.imagegeneration.LocalImageImportRecoveryTest.randomId"` | 未完成 UUID、其他活跃锁、未知文件、已发布目录并置。仅可证明的无租副本进入回收，其他保留且有未决记录通过；误删或漏报失败 |
| V81-11 | L146 | 原前提 · 机 · 筛 生成/生成/生成 | 81-A 汇总，W023/W070 交叉，原生输入与既有用例可用 · `.\gradlew.bat :nightmare:testDebugUnitTest --offline --tests "com.abrah.nightmare.CustomModelsTest" --tests "com.abrah.nightmare.ModelStorageTest" --tests "com.abrah.nightmare.DownloadMirrorTest"` | 对照原重装、空标记、缺件、目标已存在、镜像设置。原用例命中且通过，并独立核生成入口和存储差异才通过；改写上游、旧库被接管或零命中失败。真机进程死亡、存储卷与系统回调另待授权验收 |

<a id="q82"></a>

#### 82 Anima 画布、原生推理与资源复用

[原篇](82_anima_canvas_runtime.md) · 第 7 章 L109–115 · 第 8 章起于 L116 · 4 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L77 F82-01 | G627 | L134交 `tools/nightmare_mobile/ui_adaptation.py:925-929`，L148交 `tools/nightmare_mobile/ui_adaptation.py:933-936`，L161交 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt:89-94`，L176交 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt:131-135` | V82-01、V82-02、V82-07 |
| L78 F82-02 | G628 | L190交 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:8928-8933`，L205交 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogSummary.kt:38-42` | V82-03、V82-07 |
| L79 F82-03 | G629 | L219交 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt:70-74`，L233交 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt:84-88`，L247补 `tools/local_image_generation/native/anima_flexible_engine.hpp:177-181` | V82-04、V82-05 |
| L80 F82-04 | G630 | L261交 `tools/local_image_generation/native/anima_flexible_pipeline.hpp:113-118`，L276交 `tools/local_image_generation/native/anima_flexible_vae.hpp:75-79`，L290交 `tools/local_image_generation/native/anima_flexible_pipeline.hpp:167-170` | V82-05、V82-06 |

> 以下命令均待另外授权后在产品根执行。Windows 测试使用受管工具链及现有固定输入，禁止临时换版本。每项留存实际执行数与跳过数，空跑、缺输入和缺采样不计通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V82-01 | L122 | 原前提 · 补 | F82-01、82-A、W070。已有完整锁定来源和仓库虚拟环境，增量断言尚不存在 · `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/nightmare_mobile -p test_integration.py` | 原始来源和重复生成保持一致，开档早于工作流与环境求值，取消后先 join 再封口。直接改原执行器、漏清理或顺序倒置均失败 |
| V82-02 | L123 | 原前提 · 筛 类 | F82-01、82-A、W070。Nightmare 宿主测试可用，新增快照失败与迟返夹具尚不存在 · `.\gradlew.bat :nightmare:testDebugUnitTest --tests "*GenerationLogStoreTest" --no-daemon` | A 完成后 B 环境读取失败、取消，另测首轮失败、终态盘满、删除并重开。A 字节不变、B 单独建档、运行中不能删除、封口后可清才通过。串档或删除保护提前解除均失败。锁的实际时序另查 V82-01 与 V82-07，不由存储测试代证 |
| V82-03 | L124 | 原前提 · 补 · 筛 核/类 | F82-02、82-B。需拟增摘要测试，现有日志套件同跑 · `.\gradlew.bat :nightmare:testDebugUnitTest --tests "*GenerationLogSummaryTest" --tests "*GenerationLogStoreTest" --no-daemon` | 两轮采样 11/23 秒，只有首轮 VAE 5 秒，末轮取消。保留各自范围和真实终态，单次原键仍可读。将 23 和 5 称为同一轮或把未执行当零均失败 |
| V82-04 | L125 | 原前提 · 补 · 筛 类 | F82-03、82-C。已有 Robolectric，拟增同错元数据夹具尚不存在。全包样本须授权，环境变量指向专用副本 · `.\gradlew.bat :app:testDebugUnitTest --tests "*LocalImageFlexibleCanvasTest" "-Pkiyori.anima.testArchive=$env:ANIMA_TEST_ARCHIVE" --no-daemon` | 172 图有效包可取得及释放租约，错图名、rank 0/9、端口缺失、转轴和字节越界在发布前拒绝。误拒正常档或异常档被发布均失败。无包时去掉属性，仅运行合成部分，完整项仍待验 |
| V82-05 | L126 | 原前提 · 筛 类/类/生成/生成 | F82-03、F82-04，82-C、82-D 的隔离对照。需可生成原版测试源及完整 Android 宿主输入 · `.\gradlew.bat :app:testDebugUnitTest --tests "*AnimaGenerationRequestTest" --tests "*AnimaHaremDirectoryTest" :nightmare:testDebugUnitTest --tests "*ResolutionTest" --tests "*ExecutorTest" --no-daemon` | 核 Harem 五桶噪声长度、旧修订可读但拒启、DiT 网格与后端重启缓存淘汰。混用两套尺寸域、失效句柄仍复用即失败。JNI CheckJNI 由 V41-06 另验 |
| V82-06 | L127 | 原前提 | F82-04、82-D。需 Windows 的 WSL、g++、Torch 与两个全新输出目录，预算注入用例尚不存在 · `.\.venv\Scripts\python.exe -B tools/local_image_generation/native/verify_tiles.py --wsl-distribution $env:WSL_DISTRO_NAME --output build/audit82-tiles`；`.\.venv\Scripts\python.exe -B tools/local_image_generation/native/verify_flexible_engine.py --wsl-distribution $env:WSL_DISTRO_NAME --output build/audit82-engine` | 宿主按工作区加余量少 1 字节、相等、超 1 字节及阶段间骤降测门槛，核 8×8、窄图、尾批、最大画布、取消检查点归还与缓存清空。大分配早于明确不足判定或残留借用即失败。 |
| V82-07 | L128 | 原前提 · 机 · 包 | F82-01、F82-02，82-A、82-B 与 W070。已授权测试机、专用离线模型和合成工作流，已安装对应候选 APK，允许本机观测 · `adb shell dumpsys meminfo com.kiyori:nightmare`，在既有工作台手动执行样本，前后比对自有诊断的会话序号、任务状态及采样时点 | 当前工作台独立观测横竖方三轮、取消后重入，原锁可重获、资源采样停止、日志不跨轮才通过；无法重入或旧档被追加即失败。仅有 PSS 或宿主几何通过不得签认 DSP 峰值与设备推理 |

<a id="q83"></a>

#### 83 虚拟形象多后端渲染与情绪状态

[原篇](83_avatar_renderer_lifecycle.md) · 第 7 章 L108–118 · 第 8 章起于 L119 · 8 条发现 · 9 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L70 F83-01 | G631 | L139交 `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:634-638`，L153交 `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:702-705`，L166交 `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:1122-1125` | V83-01 |
| L71 F83-02 | G632 | L179交 `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:1160-1164`，L193交 `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:618-623` | V83-02 |
| L72 F83-03 | G633 | L208交 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt:172-176`，L222交 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt:410-414` | V83-03 |
| L73 F83-04 | G634 | L236交 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt:114-117`，L249交 `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:319-323` | V83-04 |
| L74 F83-05 | G635 | L263交 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/view/FbxRenderer.kt:114-119`，L278交 `libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt:455-460`，L293交 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarRendererFactoryImpl.kt:61-66` | V83-05 |
| L75 F83-06 | G636 | L308交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:317-321`，L322交 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/control/MmdAvatarController.kt:106-111`，L337补 `libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdGlSurfaceView.kt:169-173` | V83-06、V83-07 |
| L76 F83-07 | G637 | L351交 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/view/Mp4Renderer.kt:65-70`，L366交 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/view/WebPRenderer.kt:115-117` | V83-08 |
| L77 F83-08 | G638 | L378交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt:61-62` | V83-09 |

> 以下命令均从产品根执行，须另获验证授权和可用 Android 工具链。设备项使用 `apps/android/build.gradle.kts:509` 的 AndroidJUnitRunner，测试类位于第 5 章拟建文件，当前均不存在。须使用隔离测试数据和获许可离线模型，未具备前提不得报告通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V83-01 | L125 | 原前提 · 补 · 机 · 仪 核 | F83-01 / 83-A，拟建，隔离设备存储 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarStorageTest` | 独占、共用 WebP/MP4、同名 ZIP、使用中和中断各一次。通过为独占按确认提交，其余无越界写且冲突明示。兄弟文件消失、旧内容被覆盖或返回假成功均失败 |
| V83-02 | L126 | 原前提 · 筛 类 | F83-02 / 83-A，已有三例，待补仓库写入替身 · `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.data.repository.AvatarConfigPersistenceTest` | 合法旧记录、缺项、混合数组、坏根及真正空配置。有效项读回且异常原文未变、正常写可用才通过，异常刷新后覆盖或错误冻结正常保存均失败 |
| V83-03 | L127 | 原前提 · 补 · 机 · 仪 核 | F83-03 / 83-B，拟建，有 Filament 的设备 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarLifecycleTest` | A 为 GLB，B 为延迟 JSON，分别阻塞 post 和准备完成；再试 B 失败、重挂及正常 A → B。最终视图、动画名单、帧标签都属最后目标且无旧写才通过，旧 B 发布或失败仍示前模即失败 |
| V83-04 | L128 | 原前提 · 补 · 机 · 仪 核 | F83-04 / 83-C 与 W069，拟建，单活库和两份不同动作表 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarBindingTest` | 不延迟销毁时设置同型换模、全屏有设置转无设置、预览折叠和双宿主竞争。当前控制器独享名单和变换，真实离场一次退登记，拒绝第二实例有明确反馈才通过。错绑或抢占即失败，另保留 V41-05 |
| V83-05 | L129 | 原前提 · 补 · 机 · 仪 核 | F83-05 / 83-D，拟建，六型可用且可控回调队列 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarErrorTest` | 初次和换模后分别注入后端错误，再放行旧 FBX 发现结果。当前错误一次可见、重组无重复、旧名称不写入才通过，空回调、错误错投或原始路径外显均失败 |
| V83-06 | L130 | 原前提 · 补 · 机 · 仪 核 | F83-06 / 83-E、83-C、62-C，拟建，虚拟消息序列 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarMotionTest#consumeOnce` | 首快照、思考、末标签、无标签、单次完成后换模及停启。持续动作可恢复，单次同序号不复播才通过。旧请求重领或新消息被旧完成复位即失败 |
| V83-07 | L131 | 原前提 · 补 · 机 · 仪 核 | F83-06 / 83-E 与 83-D，拟建，MMD、MP4、动静 WebP · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarMotionTest#sameNameRestart` | 连发两次同名，第一回调延迟、估时和结束交换次序。第二次从头播放且仅本代可完成，静帧不伪造时长才通过。缺第二次起播、重复复位或旧回调抢先清空均失败 |
| V83-08 | L132 | 原前提 · 补 · 机 · 仪 核 | F83-07 / 83-E 与 83-C/D，拟建，API 26–27 和 28+，具备所需 ABI · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarVisibilityTest` | 六型各试前后台、已暂停时挂载、仍可见悬浮窗、跨类型退场、MP4 换片失败及 stop 抛错。不可见稳定后无新增帧，可见窗正常，释放每实例一次才通过。旧帧被当新片、后台继续提交或 release 缺失均失败 |
| V83-09 | L133 | 原前提 · 补 · 机 · 仪 核 | F83-08 / 83-F，拟建，仅合成输入与隔离日志捕获 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarEmotionPrivacyTest` | 多标签、自定义触发和普通文本启停文件日志。推断结果相同且调试出口无合成原文或触发键才通过，任一命中即失败。禁止读取历史真实日志 |

<a id="q84"></a>

#### 84 本地音乐扫描、歌单与备份往返

[原篇](84_music_library_roundtrip.md) · 第 7 章 L124–130 · 第 8 章起于 L131 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L84 F84-01 | G639 | L150交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:280-283`，L163交 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:770-773`，L176交 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt:1635-1639` | V84-01、V84-08 |
| L85 F84-02 | G640 | L190交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt:22-24`，L202交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:806-809` | V84-02 |
| L86 F84-03 | G641 | L215交 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt:120-124`，L229交 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt:128-133` | V84-03 |
| L87 F84-04 | G642 | L244交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicPlaylistDuplicates.kt:23-26`，L257交 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDrawers.kt:551-552` | V84-04 |
| L88 F84-05 | G643 | L268交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt:82-86` | V84-05 |
| L89 F84-06 | G644 | L282交 `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:94-96`，L294交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:228-233` | V84-06 |
| L90 F84-07 | G645 | L309交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:317-321`，L323交 `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:217-220` | V84-07 |

> 以下均未执行。主机项的共同前提为获准验证、产品根 Windows 工具链及本机依赖齐备。涉及新类和扩展断言的部分目前不存在。各项仅使用虚构编号、合成元数据、替身和隔离副本，不涉及任何音乐内容。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V84-01 | L137 | 原前提 · 补 · 筛 核 | 84-C / F84-01，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicLibraryCommitTest"`。两入口分别给 99、100 张，L100 空或满，批次 1、2000 个不同键及重复键，2001 只在工作区边界作拒绝样本 | 99 张且合法只写一次新 ID，超限无空壳无旧项变更。尾项变化、虚报数量或拒绝后清选择即失败 |
| V84-02 | L138 | 原前提 · 筛 类 | 84-B/C / F84-02，补现有用例后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicLocalLibraryTest"`。P01 的编码 URI、历史路径、不同大小写 P02、移动后 P03、独立 SAF D01 | 同位置两入口只新增一个历史身份，旧键仍可读，P02、P03、D01 分开。按名称归并或删除历史别名即失败 |
| V84-03 | L139 | 原前提 · 补 · 筛 核/类 | 84-D/C / F84-03，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.toolbox.music.MusicLocalTagRefreshTest" --tests "com.kiyori.feature.toolbox.music.MusicRefactorTest"`。33 行分别在 15、16、17 后取消，同 URI 戳 S01 改 S02，再模拟权限收缩、空戳与一次警告 | 未变成功行可复用，失效行重读，旧代不能晚到覆盖。警告被永久当成功或已撤权行重现即失败 |
| V84-04 | L140 | 原前提 · 补 · 筛 核 | 84-B/C / F84-04，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicPlaylistDuplicatesTest"`。跨源同编号 T01/P01、T１ 与 T２、空歌手、取消勾选与重排后确认 | 正常组保留首项，歧义项不预选，明确取消者不移除，旧分组拒绝提交。误删、改序或触及实体文件即失败 |
| V84-05 | L141 | 原前提 · 筛 类/类 | 84-A / F84-05，扩展原类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicListBackupTest" --tests "com.kiyori.runtime.player.MusicListPolicyTest"`。八种信封、五平台编号、JSON 与 gzip、三种可选列表分别缺失、为空或错型，另有合法 L01 | 缺失按历史规则，合法空列表按映射，错型整批拒绝。少报仍成功、精确重复未拒或合并与替换顺序不符第 3 章即失败 |
| V84-06 | L142 | 原前提 · 补 · 筛 核 | 84-C / F84-06，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicBackupPreviewTest"`。预览后通过同一 owner 插入 T04、移除 T02、仅修改 L02、令原先缺失的 L01 出现，分别合并与替换 | 目标变化使旧替换零写并重新确认，合并保留最新顺序，L02 无损。按冲突数相等直接覆盖、未改目标也被写回旧值即失败 |
| V84-07 | L143 | 原前提 · 补 · 筛 核 | 84-C / F84-07，拟建类后 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.player.MusicLibraryCommitTest"`。导入后移除 T03，模拟写失败、内库字节上限及加一、写中取消、历史和手动资料晚到、重读及撤销 | 已提交状态与重读一致，失败不清撤销、不发成功，后继写不携带失败删除。半代、重复提交或误报成功即失败 |
| V84-08 | L144 | 原前提 · 补 · 机 | 84-A/C/D / F84-01、03、05、06、07，已有获准隔离 Android 测试实例、候选应用、虚构列表和可控文档提供方后 `adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1`。按界面走满额新建、扫描中断、在线编号列表导出到全新文档、选择器重建、短写报错、导入、撤销、再导入并冷启。测试实例只挂载合成目录与元数据替身 | 两入口不动旧尾项，扫描可恢复，目标异常不报完成，正常往返各 ID 与顺序一致，撤销仅在本会话无后续修改时有效。原件改变、尝试还原本地权限、重启复活已提交删除或无证据却记通过均失败 |

<a id="q85"></a>

#### 85 字幕、弹幕时间轴与轨道切换

[原篇](85_player_timed_text.md) · 第 7 章 L104–109 · 第 8 章起于 L110 · 5 条发现 · 7 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L65 F85-01 | G646 | L129交 `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt:50-53`，L142交 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuClock.kt:17-19` | V85-01、V85-06 |
| L66 F85-02 | G647 | L154交 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1844-1849`，L169交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:490-493` | V85-02 |
| L67 F85-03 | G648 | L182交 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1138-1141`，L195交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:403-407` | V85-03 |
| L68 F85-04 | G649 | L209交 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt:8-11`，L222交 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt:19-23` | V85-04、V85-07 |
| L69 F85-05 | G650 | L236交 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt:139-139`，L246交 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt:161-163` | V85-05 |

> 以下命令供后续获准后在产品根串行执行。各项均需兼容 JDK、Android SDK、Gradle 依赖与既有本地输入，拟建类及补例当前不存在。只允许隔离测试偏好与合成资料，禁止访问真实账号。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V85-01 | L116 | 原前提 · 筛 类 | F85-01 / 85-A、W042，已有类待补可控帧 · `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerDanmakuClockTest` | 90→10、实落 8、连续 10→4、漏采 true、内部 seek 和暂停/缓冲。末次用户跳转只在匹配落点重定一次，正常迟样不倒退，停更一秒冻结才通过。旧窗继续或内部跳转重置即失败 |
| V85-02 | L117 | 原前提 · 补 · 筛 核/类 | F85-02 / 85-B、W042，拟建，挂起加载器 · `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerTrackIntentTest --tests com.kiyori.runtime.player.PlayerCompanionPolicyTest` | 延迟 A 后依次分试关闭、内嵌 2、本地字幕、在线 B、只调音频、换集。前四种及换集均不能再提交 A，只调音频不误取消，正常 A 仅一次。旧文件占用或错误覆盖新状态即失败 |
| V85-03 | L118 | 原前提 · 补 · 筛 核/类 | F85-03 / 85-B、W042，拟建轨道类，已有画质类 · `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerTrackIntentTest --tests com.kiyori.runtime.player.PlayerQualitySwitchTest` | (+1.5, −0.25) 后换画质、刷新轨表两次、调音频、切集、晚到旧成功与新失败。只恢复一次，失败明示，切集全零且旧回执不改新值才通过。重复重发、未知冒充成功即失败 |
| V85-04 | L119 | 原前提 · 补 · 筛 核 | F85-04 / 85-C、W006、W018，拟建，隔离偏好和假上传端 · `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerShieldLedgerTest` | 4000 键、4001 键、有效词长 4000/4001、等时删除、原有超限本地账。合法往返，超限提示且无覆盖、无 PUT、不复活才通过。抛出未处理异常、丢墓碑或写后读不回即失败 |
| V85-05 | L120 | 原前提 · 补 · 筛 核 | F85-05 / 85-D，拟建，调度分离 · `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.runtime.player.PlayerCompanionSearchTest` | 搜索完成前后各加一条本地弹幕，插入调延迟、清空、换集或显式换源。查询只动集表及状态，换源可替换，旧代不写才通过。吞本地条目、恢复旧数据或误上传即失败 |
| V85-06 | L121 | 原前提 · 补 · 机 · 仪 核 | F85-01 至 03 / 85-A、85-B、W042，拟建设备类，兼容 ABI、固定 mpv、合成双轨及可控同片两档源 · `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.player.PlayerTimedTextAndroidTest` | 用 12.375 秒字幕/弹幕，0.5 秒延迟，1×/2×、正反 seek、听视频、导入移除、换档与切集。稳态显示点与 12.875 的误差不超过夹具一帧加采样间隔，关闭无复选，切集归零才通过。记录间隔及实际轨号，错集、错轨、主视频因附加失败中止即失败 |
| V85-07 | L122 | 原前提 · 筛 类/类 | F85-04、05 / 85-C、85-D，已有回归类 · `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.feature.anime.AnimeLibraryParityTest --tests com.kiyori.runtime.player.PlayerCompanionPolicyTest` | 旧副本、已删规则、合法 XML/JSON、重复条目、偏好往返。旧删除不复活、排序和来源过滤不变且两类均实际命中才通过。任何旧断言失败或零命中均失败 |

<a id="q86"></a>

#### 86 哔哩哔哩列表、分集与收藏对账

[原篇](86_bili_catalog_consistency.md) · 第 7 章 L114–120 · 第 8 章起于 L121 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L64 F86-01 | G651 | L142交 `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:122-124`，L154交 `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:147-150` | V86-01、V86-10 |
| L65 F86-02 | G652 | L167交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt:55-56`，L178交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliResourceScreen.kt:40-42`，L190交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt:99-102` | V86-02 |
| L66 F86-03 | G653 | L203交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:124-127`，L216交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:150-153` | V86-03 |
| L67 F86-04 | G654 | L229交 `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:35-38`，L242交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:101-105`，L256交 `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:102-106` | V86-04、V86-05 |
| L68 F86-05 | G655 | L270交 `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:14-17`，L283交 `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliCommentsController.kt:70-73` | V86-06 |
| L69 F86-06 | G656 | L296交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt:131-136`，L311交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt:126-130` | V86-07 |
| L70 F86-07 | G657 | L325交 `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:68-70`，L337交 `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:60-64` | V86-08 |
| L71 F86-08 | G658 | L351交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliHubScreen.kt:153-158`，L366交 `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliFeedScreen.kt:43-45` | V86-09 |

> 均未执行。以下命令仅供后续已获授权、具备本机 Android 输入、已缓存 Gradle 和必要 Robolectric SDK 的离线环境使用。产品根执行，隔离外网，假 API 和假接收端必须先就位。注明“增例”表示类已存在、指定新分支尚无完整用例；“拟建”表示整类当前不存在。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V86-01 | L127 | 原前提 · 补 · 筛 类 | F86-01 / 86-A、C，增例，合成详情 · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliLibraryTest"` | A 仅 P1，B 有 P2，A 请求 P2、P999；再测 A 合法 P2、空 A、缺 EP、指定 EP。通过需合法选择与 Referer 一致，越界保留 A 首项，空 A 或指定 EP 缺失不启动。跨投稿或错误 EP 入队失败 |
| V86-02 | L128 | 原前提 · 补 · 筛 核 | F86-02 / 86-C、D，拟建，恢复与假队列 · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCatalogSessionTest.restoreSelection*"` | 选乙后交换甲乙，删除乙，评论返回与同 UID 验证更新，最后手选甲。通过为重排仍乙，删除明确要求重选，已播不重放，手选有效目标一次。旧下标错选、无入口或重复启动失败 |
| V86-03 | L129 | 原前提 · 补 · 筛 核 | F86-03 / 86-C、D，拟建，双身份假状态流 · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCatalogSessionTest.accountReturn*"` | 甲详情→搜索→乙或退出→返回，延后甲的成功和失败；同账号不切换作对照。通过为前者不展示或请求甲目标，后者回原来源，公共词重查。任一帧跨代详情或旧错误覆盖失败 |
| V86-04 | L130 | 原前提 · 补 · 筛 类/核 | F86-04 / 86-A、B、C、D，增例及拟建，高视口 · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliLibraryTest" --tests "*BiliCatalogSessionTest.folderPaging*"` | 收藏目录 9、内容首批空且有后页、次页单条、后页失败再重试；本地筛选。通过需手动可续、过滤不自动读、重试同页且不发写请求。判全空、跨夹或自动连读失败 |
| V86-05 | L131 | 原前提 · 补 · 筛 类/核 | F86-04 / 86-A、B、C、D，增例及拟建，假搜索 · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliVideoSearchTest" --tests "*BiliCatalogSessionTest.searchPaging*"` | 区分原数组空、原批仅非视频、仅一条、次页全重复、新词先到。通过需原空终止，其余有后页时可显式继续，重复页自动暂停，旧词不发布。伪造结果、漏页或连发失败 |
| V86-06 | L132 | 原前提 · 补 · 筛 类/类 | F86-05 / 86-A、B，增例，主区与回复分别执行 · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCommentsTest" --tests "*BiliLibraryTest"` | 已知 12 后刷新缺数、零、关区、普通追加缺数与网络失败。通过依次未知、0、只显关闭、沿用 12、保留快照可重试。回复串根、错误吞没或关区仍报 12 失败 |
| V86-07 | L133 | 原前提 · 补 · 筛 核 | F86-06 / 86-D，拟建，条件读取可挂起 · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCatalogSessionTest.cinemaAccount*"` | 甲条件读取中换乙，分别迟到成功和失败，隐藏一类后再打开。通过为乙只消费合法新条件，隐藏不加载，旧任务不改 loading。旧条件重置新列表或双发首页失败 |
| V86-08 | L134 | 原前提 · 补 · 筛 法 | F86-07 / 86-A、B，增例，先核三元字段契约 · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliLibraryTest.history*"` | 正 max 同时间、仅业务变化，重复三元组、回环、同时间不同 EP。通过为合法变化只前进一步，重复或环停止，异 EP 分离，同记录去重。漏页、重复消费或误合并失败，未核协议不得放行 |
| V86-09 | L135 | 原前提 · 补 · 筛 核/类 | F86-08 / 86-D，拟建并对照既有控制器，用假读取计数 · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliCatalogSessionTest.tabRetention*" --tests "*BiliBrowseTest"` | 推荐第 3 页→我的→影视选条件→推荐→影视，另做相邻页、下载覆盖、模块退出。通过为同会话位置和条件保持，无重复首页，后台无新增，退出释放。跨栏丢页、隐藏抢操作或跨模块残留失败 |
| V86-10 | L136 | 原前提 · 补 · 筛 类/核 | F86-01、02 / 86-C、D，已有分组类加拟建 UI · `.\gradlew.bat --offline :app:testDebugUnitTest --tests "*BiliEpisodeRangeTest" --tests "*BiliCatalogSessionTest.partSheet*"` | 0、1、49、50、51、101 集，跨组搜索、组内反选、倒序、取消和确认。通过为各键恰属一组，取消不改当前集，确认后队列仍按原序且 cid 正确。越组改选、重复键或按显示序入队失败 |

<a id="q87"></a>

#### 87 宿主语音合成队列、流式音频与中转

[原篇](87_speech_queue_and_relay.md) · 第 7 章 L136–143 · 第 8 章起于 L144 · 12 条发现 · 12 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L75 F87-01 | G659 | L167交 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4232-4235`，L180交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/BoundedSpeechPrefetch.kt:47-50` | V87-01 |
| L76 F87-02 | G660 | L193交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:190-195`，L208交 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4200-4203` | V87-02 |
| L77 F87-03 | G661 | L221交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt:283-287`，L235补 `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt:140-145` | V87-03 |
| L78 F87-04 | G662 | L250交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:99-104`，L265交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:257-261` | V87-04 |
| L79 F87-05 | G663 | L279交 `apps/android/src/main/java/com/kiyori/platform/util/TtsSegmenter.kt:52-53` | V87-05 |
| L80 F87-06 | G664 | L290交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsStreamingAudio.kt:27-31` | V87-06 |
| L81 F87-07 | G665 | L304交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:248-252`，L318交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:343-346` | V87-07 |
| L82 F87-08 | G666 | L331交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsDocumentInput.kt:71-74` | V87-08 |
| L83 F87-09 | G667 | L344交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:142-146` | V87-09 |
| L84 F87-10 | G668 | L358交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:112-117`，L373交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:95-102` | V87-10 |
| L85 F87-11 | G669 | L390交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:249-251`，L402交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:480-485` | V87-11 |
| L86 F87-12 | G670 | L417交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:328-331`，L430交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:167-171`，L444交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:189-193` | V87-12 |

> 下列命令均未运行。共同前提为后续获准验证、产品根具备固定工具链与本地输入、对应工单及新增断言已落地。单测串行，用假服务、无真实账户或外部请求。设备项需获准专机、匹配构建、隔离样本和平台解码器。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V87-01 | L150 | 原前提 · 筛 核 | F87-01，W052 新夹具 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechQueue87Test"` | 四句首句中暂停、恢复，拒绝暂停和暂停时自动块到达。成功暂停不新增提交，恢复按序各一次，拒绝不丢尾，自动块超额可见失败。少句、错序或重播即失败 |
| V87-02 | L151 | 原前提 · 筛 核/类/类 | F87-02，W052、W050、87-B 接齐 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechQueue87Test" --tests "*BoundedSpeechPrefetchTest" --tests "*QueuedTtsPlaybackTest"` | 首句 false、抛错、主动取消、正常逆序准备。前两者后句零起播，取消不提示普通失败，正常顺播。任一旧句越界失败 |
| V87-03 | L152 | 原前提 · 筛 核/类 | F87-03，87-B、W052 和 88 合并后 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechClient87Test" --tests "*SpeechInteractionManagerTest"` | 文档 A 被聊天 B 接管、浮窗旧 stop 迟到、重置后再清理。B 不受影响，当前票据 stop 有效。误停、旧提交或死锁失败 |
| V87-04 | L153 | 原前提 · 筛 类 | F87-04，W050 补交错点后 `.\gradlew.bat :app:testDebugUnitTest --tests "*QueuedTtsPlaybackTest"` | A 已取未登记，停后 B 立即入队，A 才结算。B 就绪前保持 pending，B 完成后转空，句柄各结一次。提前空闲失败 |
| V87-05 | L154 | 原前提 · 筛 类/类 | F87-05，87-C 补测后 `.\gradlew.bat :app:testDebugUnitTest --tests "*TtsSegmenterTest" --tests "*TtsSynthesisContractTest"` | 无标点 1,025 字、边界代理对、小数及末标点。全部片段合法，顺序重组无丢字，工作台原测试仍成立。超平台限制失败 |
| V87-06 | L155 | 原前提 · 筛 类 | F87-06，87-D 补流后 `.\gradlew.bat :app:testDebugUnitTest --tests "*TtsStreamingAudioTest"` | 已知及未知长度，限值、加一字节、回读及停播。等限成功，越限不追加，关闭清文件且请求一次。重发或多写失败 |
| V87-07 | L156 | 原前提 · 筛 核/类 | F87-07，87-E 新事件夹具 `.\gradlew.bat :app:testDebugUnitTest --tests "*RealtimeTerminal87Test" --tests "*TtsSynthesisContractTest"` | 两种别名后接完成、失败、EOF 和空数据，另跑火山、阿里完成与缺帧。仅符合各自终态且有音频时交付一次。提前出文件失败 |
| V87-08 | L157 | 原前提 · 机 · 仪 核 | F87-08，87-F 新设备夹具 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.api.voice.TtsImport87Test` | 普通字、转义与 CDATA 混排，制表、换行、声明及超长。合法文本逐字保留，声明和超限明确失败。漏字却提示导入成功即失败 |
| V87-09 | L158 | 原前提 · 筛 类 | F87-09，87-G 提取解析并补测 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriTtsRelayEngineTest"` | 无指定、有效别名、缺失固定 ID、过期前缀 voice、默认系统名。仅合法目标命中，缺失时零引擎创建，误用当前配置即失败 |
| V87-10 | L159 | 原前提 · 筛 核 | F87-10，87-H 新客户端夹具 `.\gradlew.bat :app:testDebugUnitTest --tests "*RelayLifetime87Test"` | 旧代阻塞写期间重启、断开单端及满额。旧代资源归零，新代仍可接入，单端失败不取消同代其他端。跨代清状态、额外合成或重复响应头失败 |
| V87-11 | L160 | 原前提 · 机 · 仪 核 | F87-11，87-G/H 接齐且有离线 FFmpeg，设备 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.api.voice.relay.RelayOutput87Test` | WAV、MP3、AAC 交叉请求两格式，另取未知文件及转码失败。实际编码、模板和 MIME 匹配，失败无成品，非 HTTP 原格式不变。只换后缀失败 |
| V87-12 | L161 | 原前提 · 机 · 筛 类 · 仪 核 | F87-12，87-G 补 JVM 和设备回调 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriTtsRelayEngineTest"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.api.voice.relay.RelayOutput87Test` | 标准 PCM、短载荷、非整帧、start 拒绝、小缓冲、中途拒收及 stop。正常逐字节一致，失败无第二次开始、无越限且终态区分取消。前缀报成功或重复解码即失败 |

<a id="q88"></a>

#### 88 悬浮对话模式切换与语音转写交接

[原篇](88_floating_voice_handoff.md) · 第 7 章 L148–155 · 第 8 章起于 L156 · 6 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L83 F88-01 | G671 | L175交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:261-266`，L190交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:868-871`，L203交 `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:694-697` | V88-01、V88-02 |
| L84 F88-02 | G672 | L216交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:885-889`，L230交 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1135-1138` | V88-03 |
| L85 F88-03 | G673 | L243交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:246-251`，L258交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:536-539` | V88-04、V88-08 |
| L86 F88-04 | G674 | L271交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:626-631`，L286交 `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:370-374` | V88-05 |
| L87 F88-05 | G675 | L300交 `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:176-180`，L314交 `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechCaptureOperations.kt:28-32` | V88-06 |
| L88 F88-06 | G676 | L328交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:353-357`，L342交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:879-883` | V88-07 |

> 以下均未执行。命令从产品仓根发起，前提为获授权、本地 Android 工具链和依赖完整。88-B、88-C 的两个测试类及 88-A 的新增方法尚不存在，须由对应持有人先建。设备项仅限获许可的隔离测试机、测试宿主与假采集、假播放，不接真实服务。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V88-01 | L162 | 原前提 · 筛 核 | F88-01，88-B 与 62-C、83-C 接好选择屏障后 `.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingVoiceHandoffTest.selection*"` | A 录音中、等 final、准备中各建 B，另做 A→B→A 和首次无会话。通过为旧结果零发送、不进 B 编辑框，稳定 A 或正常首发仅一次。错投、抢回或重复创建失败 |
| V88-02 | L163 | 原前提 · 筛 核 | F88-01/02，88-B 等 63-C 协调替身就绪后 `.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingVoiceHandoffTest.admission*"` | 最后复核前及 requestedChatId 冻结后切 B、受理后再切 B。前两种不得投 B，后一种只留原 A 回执。显式后台改投、迟到清 B 或双通道发送均失败 |
| V88-03 | L164 | 原前提 · 筛 核 | F88-02，88-B 注入受理四种结局后 `.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingVoiceHandoffTest.receipt*"` | 自动终帧、编辑稿、键盘稿遇 Accepted、Busy、Rejected、等待取消，另在准备中输入。只清匹配已受理稿，忙和拒绝明确可见，未知不重投。提前清空、误显已受理或抹新稿失败 |
| V88-04 | L165 | 原前提 · 筛 核 | F88-03，88-B 假播放与轮次屏障可用后 `.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingVoiceHandoffTest.interrupt*"` | 问候尾窗暂停、插话等待时换轮或切键盘、正常主动打断、群聊替身。暂停后零启录，旧意图零取消新轮，正常一次恢复，原目标至多取消一次。任一越界失败 |
| V88-05 | L166 | 原前提 · 筛 类/类 | F88-04，88-A 扩展既有假引擎后 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechInteractionManagerTest" --tests "*VoiceEchoTextGuardTest"` | 外放与耳机、尾窗内外、相似和不同文字，交换 collector、IDLE、stop 顺序，再推进三秒。被拒帧始终零提交，窗外正常 final 一次。快照复活或误吞合法输入失败 |
| V88-06 | L167 | 原前提 · 筛 类/类/类 | F88-05，88-A 加连续按压场景后 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechInteractionManagerTest" --tests "*SpeechCaptureOperationsTest" --tests "*SpeechTranscriptAccumulatorTest"` | 首停挂起再按、显式取消后重开、异实例交接、修订及同文两句、空尾与错误。通过为忙时保首句，旧等待不碰新轮，合法两句各保留且整轮只投一次。partial 提升、重复或污染失败 |
| V88-07 | L168 | 原前提 · 补 · 机 · 仪 核 | F88-06，88-C 拟建测试宿主就绪后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.floating.FloatingVoiceHostTest#modeExit"` | 全屏到 WINDOW、VOICE_BALL、OCR，普通与减弱动画，直接换模式、临时隐藏、换宿主和关闭。通过为切离后旧终帧零投递，临时隐藏不等于拆除，球点击只转模式。旧组合继续发或重建双收失败 |
| V88-08 | L169 | 原前提 · 机 · 仪 核 | F88-03/04/06 与 87-B、W052，88-C 接好同批播放替身后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.floating.FloatingVoiceHostTest#playbackHandoff"` | 浮窗排队后文档或聊天取得新播放，迟到旧停止、插话和终帧交错。通过为只停止原代，未授权帧零提交，正常复听一次。停新播放、跨代入队或旧轮复录失败 |

<a id="q89"></a>

#### 89 代理配置切换、VPN 生命周期与进程回收

[原篇](89_vpn_reconfiguration.md) · 第 7 章 L123–129 · 第 8 章起于 L130 · 7 条发现 · 8 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L79 F89-01 | G677 | L151交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:460-464`，L165交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:830-834`，L179交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:491-494` | V89-01 |
| L80 F89-02 | G678 | L192交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:860-864`，L206交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:900-905`，L221交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:569-574` | V89-02、V89-08 |
| L81 F89-03 | G679 | L236交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:1070-1074`，L250交 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSystemVpnSettings.kt:59-62` | V89-03 |
| L82 F89-04 | G680 | L263交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:928-933`，L278交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:936-941` | V89-04 |
| L83 F89-05 | G681 | L293交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:1987-1992`，L308交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:2435-2438` | V89-05 |
| L84 F89-06 | G682 | L321交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:578-583`，L336交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:618-623` | V89-06 |
| L85 F89-07 | G683 | L351交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:1563-1568`，L366交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:1634-1639` | V89-07 |

> 以下均为将来获准后的建议。前提是产品根、匹配的本地 Android/JDK 工具链、完整离线依赖和拟建测试均已就位。只用内存假配置、假回调、假 Process 与匿名资源，不访问真实网络、不启真实 VPN、不改任何设备权限或用户设置。V89-01 至 07 的新增类当前均不存在。V89-08 只跑既有纯策略与生命周期夹具。命令均未执行。

> 静态材料不能证明设备上的调度次序、厂商回调、FD 实际存活时长或系统进程回收。设备结论仍为 verification_pending，原专项现场清单保持原义。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V89-01 | L136 | 原前提 · 筛 核 | F89-01，89-A/B 首读与就绪委托完成后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ProxyReadinessSettlementTest" --no-daemon` | 空存储、不可读及两个同时等待者。前者走默认配置，后者同代均收失败；悬置、重复启动或假成功即失败 |
| V89-02 | L137 | 原前提 · 筛 核 | F89-02，89-A/C 假存储可定点失败后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*VpnLifecycleSettlementTest" --no-daemon` | 启动初读、停止写入、撤权重读及退出观察读错各一次。服务对应释放，错误可见、观察者可处理下一代。停在过渡态、未捕获异常、旧回调关新会话即失败 |
| V89-03 | L138 | 原前提 · 筛 核 | F89-03，89-A/C 可阻塞覆盖回调后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*VpnLifecycleSettlementTest" --no-daemon` | 已连接时保存模式，覆盖等待中取消，再模拟应用内运行。保留已保存设置、传播取消、两处投影均未连接。任一复现 CONNECTED 或丢失提交即失败 |
| V89-04 | L139 | 原前提 · 筛 核 | F89-04，89-A/C 可独立调度 IO 与返回后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*VpnTunReplacementTest" --no-daemon` | 拒绝建立、建立成功、登记 B 后取消、撤权与销毁重合。拒绝时保留有效 A，成功只关 A，取消收回 A/B 各一次。漏关、重复关闭或复活已撤会话即失败 |
| V89-05 | L140 | 原前提 · 筛 核 | F89-05，89-A/B 已隔离重置副作用后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ProxyReadinessSettlementTest" --no-daemon` | 应用内运行时清理超时、取消及清理成功，另从 FAILED 重置。失败仍请求停核、保留原错，不进入存储删除；成功时新代就绪。沿用旧失败或提前成功即失败 |
| V89-06 | L141 | 原前提 · 筛 核 | F89-06，89-A/B 有可控锁次序后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ProxyRecoveryGenerationTest" --no-daemon` | A 故障已取、B 成功后 A 才获锁，分别用空和已满额度。B 就绪、指纹和计数无变；当前代仅按原限额恢复。旧代有副作用或重复同代恢复即失败 |
| V89-07 | L142 | 原前提 · 筛 核 | F89-07，W011 已提供退出结果夹具后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*MihomoRetirementTest" --no-daemon` | 首次退出、第二次退出、两次超时后迟到退出。未确认阶段禁止清目录、替换和成功发布，迟到退出仅收一次。出现第二活动核心或占位码判成功即失败 |
| V89-08 | L143 | 原前提 · 筛 类/类/类/类 | F89-02 至 07，89-A/B/C 与 W011 联验，已有类可选时，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*KiyoriMihomoRuntimeProcessPolicyTest" --tests "*MihomoProcessLifetimeTest" --tests "*MihomoTemporaryResourceTest" --tests "*KiyoriNetworkProxyMatrixTest" --no-daemon` | 既有分类、父线程中断、临时资源取消和系统接管矩阵均通过。新增 89-B 夹具另按 V89-06 命令喂合成接管、撤出、重复通知及旧关闭事件，设置不变，应用内按需恢复且不自动重建 TUN。任一退化或漏选即未通过 |

<a id="q90"></a>

#### 90 文档批注、印刷坐标与编辑草稿

[原篇](90_document_ink_print.md) · 第 7 章 L109–115 · 第 8 章起于 L116 · 10 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L63 F90-01 | G684 | L138交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:2269-2273`，L152交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:2156-2161`，L167交 `apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt:75-78` | V90-01、V90-11 |
| L64 F90-02 | G685 | L180交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1414-1418`，L194交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1515-1520` | V90-02 |
| L65 F90-03 | G686 | L209交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt:196-201`，L224交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt:288-292`，L238交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt:962-965` | V90-03 |
| L66 F90-04 | G687 | L251交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:13-15`，L263交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt:56-59` | V90-04 |
| L67 F90-05 | G688 | L276交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1450-1453`，L289交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:54-57` | V90-05 |
| L68 F90-06 | G689 | L302交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:296-301`，L317交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:307-310`，L330交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:210-214` | V90-06 |
| L69 F90-07 | G690 | L344交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:52-55`，L357交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStorage.kt:41-43` | V90-07 |
| L70 F90-08 | G691 | L369交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1608-1613`，L384交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1574-1578` | V90-08 |
| L71 F90-09 | G692 | L398交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1666-1669`，L411交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1676-1679` | V90-09 |
| L72 F90-10 | G693 | L424交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt:1271-1276`，L439交 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:78-82` | V90-10 |

> 全部未执行。表中“本机”需工程正式 JDK、SDK、已有离线输入和可用 Gradle 环境，在产品根目录运行；“设备”另需获准的隔离 Android 设备、打印服务和可丢弃样本。所有新增分支断言、注入点及新类尚未实现，已有类只提供入口。命令不自动完成手势、打印服务或进程重启的现场部分。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V90-01 | L122 | 原前提 · 筛 类/类 | W053、90-A，本机补夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentWorkspaceTest" --tests "*ReaderDocumentStoreTest"` | F90-01。本地 A→另存 B→改 C，恢复后正文 C、基线 B；选原件只准交 A 或明确不可证，选编辑交 C。再测已授权同格式 URI、旧 JSON 和新建草稿。交 B 冒充 A、改原件或污染阅读键均失败 |
| V90-02 | L123 | 原前提 · 筛 类/类 | W053，本机补 AtomicFile 替身后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentWorkspaceTest" --tests "*DocumentTextDraftTest"` | F90-02。等长旧值、仅 .bak、仅 .new、两次相继保存和重试。旧值不解除离开保护，备份按原契约恢复，孤立临时件不发布。错指纹可编辑或旧序列解锁即失败 |
| V90-03 | L124 | 原前提 · 机 · 筛 核 | 90-B、W053，本机新增类后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentPdfViewportTest"`，设备补手势 | F90-03。高 800 的相邻双色页按第 4 章放大，4 倍时 HUD、提字、PNG 均选后页，回 1 倍选首个实际可见页；切屏和滚动再验。只剩不可见前页却仍输出前页即失败 |
| V90-04 | L125 | 原前提 · 筛 核/类 | 90-B/C，本机补类与边界后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentPdfViewportTest" --tests "*DocumentInkTest"` | F90-04。零基 8191 可提交，8192 可阅读且明确禁画，不创建无效笔迹。崩溃、夹到上一页或更改历史即失败 |
| V90-05 | L126 | 原前提 · 筛 类/类 | 90-C、W053，本机补几何断言后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentInkTest" --tests "*DocumentWorkspaceTest"` | F90-05。横竖纸框各测连续跨线、异页、单点和偏离路径。仅同页相交笔迹整笔移除，一次撤销恢复。稀疏采样漏删、误删邻线或重复入栈即失败 |
| V90-06 | L127 | 原前提 · 补 · 机 · 筛 拟053 | W053，本机补原拟增类后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentPrintCancellationTest"`，设备按系统预览选页 | F90-06。三页带不同字标，选 [1,1]、[0,0]+[2,2]、重叠、无交集、全件与中途取消。文本和 Office 实际页与回执一致，空交集不写，取消仅一终态；PDF 直通另核系统最终范围和第 7 章非对称边距。少页报全、纸边截字或回调两次即失败 |
| V90-07 | L128 | 原前提 · 筛 拟053 | W053，本机补文本捕获后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentPrintCancellationTest"` | F90-07。1,080,000 个 ASCII 字母无换行，90 个 12000 字符分片，旧拼接预计多 178 个 LF。另测 CRLF 和跨片代理对。入分页器文本与同源编辑缓冲一致才通过，多换行、漏字或错页即失败 |
| V90-08 | L129 | 原前提 · 机 · 筛 核/类 | 90-D、W053，本机新增断言后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentInkRetentionTest" --tests "*DocumentWorkspaceTest"`，设备补终止重开 | F90-08。非空截断 PDF、只有文件头的 PNG、正常旧件和新件。不可解析者不得签票写出，可核实旧件由用户明确另存。坏件复制成功、自动删除旧件或后台重放即失败 |
| V90-09 | L130 | 原前提 · 筛 类 | W053，本机补提供者和删除失败替身后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentWorkspaceTest"` | F90-09。目标读回一致而删除失败仅报已交付且残留，摘要不符仍待确认，两者只提交一次。交换提示、自动重试或误删待核件即失败 |
| V90-10 | L131 | 原前提 · 筛 类/类 | 90-C，本机补轨迹夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentInkDrawingTest" --tests "*DocumentInkTest"` | F90-10。Writer 出纸绕行、幻灯片间隙返回、正常连续与双指取消各一组。纸面不跨越无效区间连线，正常笔不断，取消不入栈；导出多出跨纸连线即失败 |
| V90-11 | L132 | 原前提 · 机 · 筛 类/类/类 · 仪 类 | W053、90-B/C，设备扩展已有类后 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.documents.DocumentPageExportAndroidTest`；本机 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentEditBatchTest" --tests "*DocumentDraftCodecTest" --tests "*DocumentWorkspaceTest"` | F90-01、02、03、05、10 联验。第 3 章非对称标记随 0/90/180/270° 和裁后纸框回读，PDF 中心误差 ≤1 pt、PNG ≤2 px，按标记中心计。页数、邻页、保存未知、32 步墨迹及 50 项/4 Mi 字符文本限制、无变化保 redo 均正确；旧格式拒读、错位或重投即失败 |

<a id="q91"></a>

#### 91 文件文本窗口、分段替换与原件保护

[原篇](91_file_text_write_semantics.md) · 第 7 章 L112–119 · 第 8 章起于 L120 · 9 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L64 F91-01 | G694 | L141交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:829-833`，L155交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:37-40` | V91-01、V91-10 |
| L65 F91-02 | G695 | L168交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:38-39`，L179交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:603-605` | V91-02 |
| L66 F91-03 | G696 | L191交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3563-3567`，L205交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:892-894`，L217交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:1023-1026` | V91-03 |
| L67 F91-04 | G697 | L230交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:341-346`，L245交 `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:466-470` | V91-04 |
| L68 F91-05 | G698 | L259交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt:296-297`，L270交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt:367-369` | V91-05 |
| L69 F91-06 | G699 | L282交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:70-74` | V91-06 |
| L70 F91-07 | G700 | L296交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:258-262`，L310交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:269-273`，L324交 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:240-243` | V91-07 |
| L71 F91-08 | G701 | L337交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt:101-106`，L352交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:807-811` | V91-08 |
| L72 F91-09 | G702 | L366交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3555-3558`，L379交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:989-993` | V91-09 |

> 以下 10 项均未执行。共同前提是后续获准、产品根的离线 Android/JDK 与 Gradle 依赖完整，拟建类先落地。仅用 JVM 临时目录、合成字节及可控 provider、流、时钟和服务替身，不连真实用户存储或 SSH。命令只供后续授权验证，未收集到对应样本仍待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V91-01 | L126 | 原前提 · 补 · 筛 核 | F91-01，A/W012，拟建 origin 组。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*TextOriginGuardTest.origin*"` | BOM、合法替换字符和多字节保持原字节。首 512 字节后坏序列、NUL、特殊提取结果不入写口。误拒合法文本或坏字节被改写即失败 |
| V91-02 | L127 | 原前提 · 补 · 筛 核 | F91-02，B/W012，拟建切换替身。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*CompositeFileBindingTest"` | 查后、读后、合并后分别切换 A/B。一次请求只用 A，失效拒绝，下次新请求可用 B。跨实例一次或取消后写即失败 |
| V91-03 | L128 | 原前提 · 补 · 筛 核/核 | F91-03，B/C/W012，拟建条件写夹具。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*NonLocalWriteGuardTest.conditions*" --tests "*CompositeFileBindingTest.conditions*"` | SAF 单名变更、重名、不可查询、固定 Linux 实例及调试外部路径的迟到同名者，均须拒绝且旧件字节不变。合法普通短写仍用 wt。开流后才发现前置冲突即失败 |
| V91-04 | L129 | 原前提 · 补 · 筛 核 | F91-04，D，拟建双引擎替身。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*SandboxTextContractTest.create*"` | 显式空与非空 new 分别解析，缺参、冲突、stat 失败、仅 w 能力都零截断。既有显式 write_file 仍传 content。空文假成功或退到其他引擎即失败 |
| V91-05 | L130 | 原前提 · 补 · 筛 核/类 | F91-05，E，拟建原始区间基准。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*PatchBytePreservationTest" --tests "*FileReplacementDiffTest"` | CRLF、混合换行、无末换行，分别替换中间整行及删除局部。仅目标区改变，精确 edit 的重叠仍拒绝。任何额外 LF 化或歧义提交即失败 |
| V91-06 | L131 | 原前提 · 补 · 筛 核/类 | F91-06，A/W012，拟建可控属性夹具。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*TextOriginGuardTest.concurrent*" --tests "*LocalStagedTextWriteTest"` | 在暂存期间注入同身份、同长度、同 mtime 的不同字节，提交计数为零，竞争版保留。未变化时提交一次。覆盖竞争版、残留本次暂存或吞取消即失败 |
| V91-07 | L132 | 原前提 · 补 · 筛 核/类 | F91-07，D/F，拟建沙箱读替身。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*SandboxTextContractTest.window*" --tests "*FileTextWindowTest"` | 单行带 LF 的首行显示 1-1 of 1。空文、201 行默认取 200、8192 边界 CRLF、孤 CR、长行表情与超末行钳制同标准窗口。起点偏移、假末行或漏截断即失败 |
| V91-08 | L133 | 原前提 · 补 · 筛 核/类 | F91-08，B/C/F，拟建计数和取行替身。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ProviderWindowIntegrityTest" --tests "*LinuxFileSystemToolsConsistencyTest"` | 预计三行实际仅一行、调试非法计数均须返回明确错误。约定尾空行和 SSH 多尾分隔保真，预算裁剪有标记，取消向上传播。伪造行或普通成功掩盖短读即失败 |
| V91-09 | L134 | 原前提 · 补 · 筛 核/核 | F91-09，B/C/G/W012，拟建读回夹具。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*TextReceiptIntegrityTest" --tests "*NonLocalWriteGuardTest.receipt*"` | 正常短写、空写、第二块失败、关闭异常、无回读权、回读同长异文及取消。只正常可核对者给确认，失败保留阶段和不确定性，追加不重复。重发、越权读取或摘要冒充回读即失败 |
| V91-10 | L135 | 原前提 · 筛 类/类/类/类 | F91-01、06、07、09，A/F/G/W012，原有回归组和依赖可用。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*LocalTextDocumentTest" --tests "*LocalConfirmedReplaceTest" --tests "*ApplyFileOverwriteTest" --tests "*FileToolResponsePolicyTest"` | 另存冲突保原件，确认替换失败恢复或保留 previous，整文空写无需删除，摘要保首尾、UTF-8 字节数与实际行数一致。回归用例失败或未运行不得放行。这些旧例不替代新增矩阵 |

<a id="q92"></a>

#### 92 代码检索、结果续页与跨端上下文

[原篇](92_search_result_continuation.md) · 第 7 章 L126–133 · 第 8 章起于 L134 · 8 条发现 · 10 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L76 F92-01 | G703 | L155交 `crates/kiyori_search/src/lib.rs:273-275`，L167交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt:81-83` | V92-01、V92-09 |
| L77 F92-02 | G704 | L179交 `crates/kiyori_search/src/lib.rs:339-342`，L192交 `crates/kiyori_search/src/lib.rs:436-440` | V92-02 |
| L78 F92-03 | G705 | L206交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:284-287`，L219交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:104-108` | V92-03、V92-10 |
| L79 F92-04 | G706 | L233交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:99-103`，L247交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:166-170` | V92-04 |
| L80 F92-05 | G707 | L261交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:200-203`，L274交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:184-186` | V92-05 |
| L81 F92-06 | G708 | L286交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:323-326`，L299交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:129-133` | V92-06 |
| L82 F92-07 | G709 | L313交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:66-67`，L324交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:301-302` | V92-07 |
| L83 F92-08 | G710 | L335交 `crates/kiyori_search/src/lib.rs:122-125`，L348补 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchTools.kt:51-54`，L361交 `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt:394-395` | V92-08 |

> 以下均未执行。R 指获准后在产品根具备 Rust 1.100.0、锁定依赖和可写临时夹具目录；A 另需项目规定的 JDK、Android SDK、Gradle、宿主 JNI 和 Robolectric 输入。`apps/android/build.gradle.kts:1278-1297` 已为 Test 连接宿主库。新增断言均为拟建，尚不存在，须先由对应持有人补齐。命令找不到用例、过滤后为零、缺前提或只有构建成功，均不得记通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V92-01 | L140 | 原前提 · 补 · 筛 类 | verification_pending · F92-01 / PR40-C · R+A，拟补两端。`cargo +1.100.0 test --locked -p kiyori_search`，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 同一普通文本分别用 CR、LF、跨缓冲 CRLF 和无末换行。Rust 与 Android 续读均命中第 2 行，空行无重复且上限行为一致才过，错位或吞行失败 |
| V92-02 | L141 | 原前提 · 补 | verification_pending · F92-02 / PR40-C · R，拟补。`cargo +1.100.0 test --locked -p kiyori_search` | 十行各 400 个甲后命中，对比三行前文和零窗口。必须保留第 11 行标记、计数 1 和现行预算，普通样本原样，缺行或扩容失败 |
| V92-03 | L142 | 原前提 · 补 · 筛 类 | verification_pending · F92-03 / 92-A · A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 原第 3、7 行均命中，扩读普通编号、尾注截断、文件被换三组。相符时两标记各一次，冲突时明确失败。只剩首标记、误标或双编号失败 |
| V92-04 | L143 | 原前提 · 补 · 筛 类 | verification_pending · F92-04 / 92-A · A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 第二轮才选读第 4 行，另使两个查询前 120 单元相同但后续命中不同。新增行在第四次模型输入及对应结果中可见，完全重复不增项；丢读或重复计入失败 |
| V92-05 | L144 | 原前提 · 补 · 筛 类 | verification_pending · F92-05 / 92-A · A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 同文件先 80 后 5，及 1–45、5–11 两块。分离组保持选序，合并块首行 8 与摘要同源，交错文件保持首次选中顺序；反转或错配失败 |
| V92-06 | L145 | 原前提 · 补 · 筛 类 | verification_pending · F92-06 / 92-A · A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 对 read 和 selected 注入空数组、负数、小数、越界及有效重复混排。空数组保留原约，纯无效可辨，混排仅取合法首序；错误扩读或默认补项失败 |
| V92-07 | L146 | 原前提 · 补 · 筛 类 | verification_pending · F92-07 / 92-A · A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 在意图第 60、两级摘要第 800、1,000 单元放高代理，另放完整 emoji 和汉字。查询及提示无孤立代理、未超限且完整字符保持才过，否则失败 |
| V92-08 | L147 | 原前提 · 补 · 筛 类 | verification_pending · F92-08 / 92-B、92-A · A，拟补。`rg -n max_results apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt extensions/types/files.d.ts`，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 一文件三命中、31 文件各一命中。限 1 时总数 3，限 31 时结构 31、文本 30 并提示折叠，中英和 TS 单位一致；虚构续页、丢折叠说明或改变默认值失败 |
| V92-09 | L148 | 原前提 · 筛 类/类/类 | verification_pending · F92-01/02/03/04 / PR40-C、92-A · R+A，已有范围和映射用例。`cargo +1.100.0 test --locked -p kiyori_search`，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchTargetTest" --tests "*NativeCodeSearchTest" --tests "*LinuxFileSystemToolsConsistencyTest"` | 仓库忽略目录、隐藏源码、同名普通文件、guest 映射和模型中途换 provider。范围符合规则、同次仍读 A、下一次 SSH 拒绝才过，错误零命中或切源失败 |
| V92-10 | L149 | 原前提 · 补 · 筛 类/类 | verification_pending · F92-03/05/08 / 92-A · A，现有取消测试加拟建并发屏障。`.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriNativeSearchTest" --tests "*CodeSearchToolsTest"` | 旧调用分别在扫描、选读与终选挂起后取消，新调用只命中乙。旧流无结果或伪失败，新调用只含乙且结构与显示同源才过。迟到进度另记，旧正文出现、句柄互扰或取消被吞失败 |

<a id="q93"></a>

#### 93 引导权限、设置检索与来源恢复

[原篇](93_settings_onboarding_recovery.md) · 第 7 章 L126–131 · 第 8 章起于 L132 · 6 条发现 · 6 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L66 F93-01 | G711 | L149交 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:206-210`，L163交 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:260-264` | V93-01 |
| L67 F93-02 | G712 | L177交 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:270-273`，L190交 `apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainStartupGateCoordinator.kt:101-104` | V93-02 |
| L68 F93-03 | G713 | L203交 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:176-180`，L217交 `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:193-197` | V93-03 |
| L69 F93-04 | G714 | L231交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt:193-195`，L243交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt:201-205` | V93-04 |
| L70 F93-05 | G715 | L257交 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:141-145`，L271交 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:213-216` | V93-05 |
| L71 F93-06 | G716 | L284交 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:975-978`，L297交 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt:77-80` | V93-06 |

> 各行均未执行。前提为获准开发后在产品根使用匹配的 Android 工具链、JDK、SDK 与本机必需输入，先实现第 5 章对应拟建用例。命令仅作后续建议。现场部分另需已获授权的隔离测试设备与同一候选包，单测通过不替代实际返回、滚动和键盘观察。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V93-01 | L138 | 原前提 · 补 · 筛 核/类/类 | F93-01 / 93-C，拟建选择夹具。`./gradlew.bat :app:testDebugUnitTest --tests "*OnboardingChoiceRecoveryTest" --tests "*KiyoriOnboardingContractTest" --tests "*KiyoriOnboardingPermissionsTest"` | API 32、33、34，缺键、空键、相机选中。授权后重建，再撤销重建与存活刷新结果相同。拒绝保留明确选择，空键不回填，未点击不请求 · 过滤项复现、重看改键、自动续队列或首步非欢迎 |
| V93-02 | L139 | 原前提 · 补 · 筛 类/类 | F93-02 / 93-C，补齐现有测试的计数夹具后。`./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriStartupExperienceSurfaceTest" --tests "*KiyoriMainStartupGateCoordinatorTest"` | 未同意跳至协议、拒绝退出、清空跳过、末轮拒绝后显式完成、重复点按、重看关闭。首启有效完成写一次，拒绝协议、未点击和重看写零次 · 提前进内容、双写、重看改变完成值或协议过期未重确认 |
| V93-03 | L140 | 原前提 · 补 · 筛 核/类 | F93-03 / 93-A，拟建可控读取器。`./gradlew.bat :app:testDebugUnitTest --tests "*PermissionSnapshotRefreshTest" --tests "*KiyoriOnboardingContractTest"` | 两次读取逆序返回，旧代异常、新代失败与取消，系统设置原路返回。仅最新一对可见，失败标旧、取消传播。回调型动作只用假结果，恢复前台不提前解锁 · 混代、旧操作清除新请求的刷新标志、失败显示新鲜或新增申请 |
| V93-04 | L141 | 原前提 · 补 · 机 · 筛 核/类 | F93-04 / 93-B，拟建通知投影用例及窄屏现场。`./gradlew.bat :app:testDebugUnitTest --tests "*AgentNotificationVisibilityTest" --tests "*KiyoriSettingsSearchTest"` | 3 锚点 × 3 读数，模拟同 Context 恢复与重建。横幅和分组匹配，目标可见，显式返回原详情。应用回复开关关闭时声音行仍按原规则禁用 · 读错等同开启、返回仍显示旧提示、错组、自动更改偏好 |
| V93-05 | L142 | 原前提 · 补 · 筛 核/类 | F93-05 / 93-D，拟建异常流夹具。`./gradlew.bat :app:testDebugUnitTest --tests "*SettingsHistoryReadStateTest" --tests "*SettingsSearchHistoryStoreTest"` | 四段流及 51 个合成词。读错可重试，无旧标签写入；重订阅仅一份，新鲜值可见。编辑返回不提交，显式提交去重保留 50 条 · 写完成抹掉读错、失去重试、静默覆盖损坏值或查询触发网页记录 |
| V93-06 | L143 | 原前提 · 补 · 筛 核/类/类 | F93-06 / W052，拟建保存键判断用例及实体页面核验。`./gradlew.bat :app:testDebugUnitTest --tests "*SettingsSearchEntryStateTest" --tests "*KiyoriSettingsSearchNavigationTest" --tests "*KiyoriSettingsSearchTest"` | 底栏、负一屏、智能体详情。输入未提交词，打开权限或重看再回，保留词、位置且不自动起键盘；真正退出后普通重开为空。显式初始词只消费一次。搜语言并切语重开，新目录按当前配置解析，既有历史原词不改 · 暂挂丢词、退出复现旧词、手动切语后继续显示旧资源映射、返回错来源或结果点击直接改值 |

<a id="q94"></a>

#### 94 长对话自有列表、窗口分页与滚动锚点

[原篇](94_chat_lazy_layout_anchor.md) · 第 7 章 L136–143 · 第 8 章起于 L144 · 9 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L83 F94-01 | G717 | L166交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4363-4367`，L180交 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:540-541`，L191补 `apps/android/src/main/java/com/kiyori/platform/services/core/CurrentChatWindowController.kt:294-299` | V94-01、V94-02 |
| L84 F94-02 | G718 | L206交 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatDisplayWindowPaging.kt:113-118`，L221交 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:253-257` | V94-03 |
| L85 F94-03 | G719 | L235交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:19-23`，L249交 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatContentDao.kt:216-217`，L260交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:674-678` | V94-04 |
| L86 F94-04 | G720 | L274交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:817-821`，L288交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:1253-1258` | V94-05、V94-06 |
| L87 F94-05 | G721 | L303交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:1003-1008`，L318交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:453-457`，L332交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:413-417` | V94-07、V94-08 |
| L88 F94-06 | G722 | L346交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt:173-176`，L359交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt:200-205`，L374交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:768-772` | V94-09 |
| L89 F94-07 | G723 | L388交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:809-814`，L403交 `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:737-742` | 按全节核 |
| L90 F94-08 | G724 | L418交 `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/RecyclerLazyColumn.kt:385-389`，L432补 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:792-797`，L447补 `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchState.kt:624-629`，L462交 `apps/android/src/test/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchStateTest.kt:60-62` | V94-10、V94-11 |
| L91 F94-09 | G725 | L474交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:378-380`，L486交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:393-398` | 按全节核 |

> 以下命令只供获准后在产品根执行。前提为锁定工具链、原有本地依赖和候选补丁齐备。94 后缀测试均为拟建，尚不存在。设备项另需隔离的已授权 Android 测试设备、合成聊天和测试专用可控时钟，依 `apps/android/build.gradle.kts:509,1764-1770` 原有 runner 与 Compose 测试入口。任何零收集、意外跳过或未到达目标分支均不得登记通过。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V94-01 | L150 | 原前提 · 筛 类/类 | F94-01/05，94-A，原控制器和前缀测试可用。`.\gradlew.bat :app:testDebugUnitTest --tests "*CurrentChatWindowControllerTest" --tests "*CurrentChatWindowPrefixEpochTest"` | A→B→A、替代读取、同流对象、重复失败与重试。仅同代可发布，旧 finally 不结束新加载；任一旧结果被接受即失败。 |
| V94-02 | L151 | 原前提 · 筛 核 | F94-01，94-A，W030 与 63-C 严格读已接通。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatWindowRead94Test"` | 逐个令七入口及装配失败，另验真实空、取消。失败保留同代旧窗及双方标志，首次无内容显示失败，搜索有失败态；误清、自动重试或把取消记失败即拒。 |
| V94-03 | L152 | 原前提 · 筛 核 | F94-02，94-A，批量源可控。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatPaging94Test*boundary*"` | 79/80/81/161 行、4/5/6 触发、连续摘要、无触发、多批右侧余段。首读、前后翻、刷新与完整切分一致，计数未闭合就停或刷新丢行即失败。 |
| V94-04 | L153 | 原前提 · 筛 核 | F94-03，94-A/B，旧数据只用夹具。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatPaging94Test*duplicate*"` | 79 新行加两个 T 和 R，另设整组超 80、同戳跨页、异聊天同戳。逐行可读不重不漏，有可靠身份才定位，任何自动取首项或写回都拒。 |
| V94-05 | L154 | 原前提 · 机 · 仪 核 | F94-04，94-B，装好分页夹具。`.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.components.ChatViewport94Test#prepend` | 重放 148/112/620 算例、双页逐出、无重合、读中拖动。重合保持屏内 36±1，边界按钳制值。无锚仍补偿或手势被覆盖即失败。 |
| V94-06 | L155 | 原前提 · 筛 类 | F94-04/07/09，94-B，缓存与策略测试可用。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatRowsCacheTest"` | 流式尾补、重复时刻、前缀变化、3 倍密度 72/73 px 与小大增量。复用和跟随判决按既有预期，手势期执行跟随或旧行误复用即失败。 |
| V94-07 | L156 | 原前提 · 机 · 仪 核 | F94-05/09，94-B 和 14-G，能阻塞定位及动画。`.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.components.ChatViewport94Test#locate` | 重试时目标删除、后点覆盖、同数换序、同戳歧义，随后 80/220 px 增高和显式回底。旧目标清理不伤新目标，中心随实测行，最新窗到位。误跳、卡住或回到旧 max 即拒。 |
| V94-08 | L157 | 原前提 · 机 · 仪 核/核 | F94-05/07，94-B/C，两宿主可独立切换。`.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.components.ChatViewport94Test#switchChat,com.kiyori.feature.floating.FloatingViewport94Test#switchChat` | A 暂停、B 同计数同戳、再回 A，交错旧动画与数据。新宿主按初始策略，旧意图与偏移未带入，浮窗本地选择独立。串用或错误同步即失败。 |
| V94-09 | L158 | 原前提 · 机 · 仪 核 | F94-06/07，94-C，允许测试浮窗并控制 loading 可见帧。`.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.floating.FloatingViewport94Test#reverse` | 短窗点更早，长窗拖开再回零，插入 think、加载提示及新回复，制造 historyChanged 后等两次布局再手动回底。原消息键不变，失败期自动请求数 0，单次点击至多一次受理。抢滚或重复读取即拒。 |
| V94-10 | L159 | 原前提 · 补 · 筛 类 | F94-08，94-D，原 Robolectric SDK 28 及拟补用例齐备。`.\gradlew.bat :app:testDebugUnitTest --tests "*LazyLayoutPrefetchStateTest"` | 0 预算、暂停换键、反向、越界、apply 后双取消、脱窗重挂。失效不续用，显式撤销释放一次，重新进入可正常预取。旧内容发布、泄漏或回调重复即拒。 |
| V94-11 | L160 | 原前提 · 筛 核 | F94-08，94-D，已加入入口与独立布局对照。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatWiring94Test"` | 核 0 个生产自有正文入口、3 个外部重载文件和两条真实正文。独立夹具验 60→65、移出范围、显式 request、−18→−7 及反排变高。说明与接线相悖、超范围仍声称按键精确跟随或误认生产覆盖即失败。 |

<a id="q95"></a>

#### 95 可视化回答、结构化渲染与回放

[原篇](95_visual_answer_projection.md) · 第 7 章 L143–150 · 第 8 章起于 L151 · 10 条发现 · 11 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L94 F95-01 | G726 | L173交 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt:86-88` | 按全节核 |
| L95 F95-02 | G727 | L185交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:106-109`，L198交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:111-115` | 按全节核 |
| L96 F95-03 | G728 | L212交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:48-51`，L225交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:140-141` | 按全节核 |
| L97 F95-04 | G729 | L236交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:261-265` | 按全节核 |
| L98 F95-05 | G730 | L250交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:344-347`，L263交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:24-27` | 按全节核 |
| L99 F95-06 | G731 | L276交 `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt:688-690` | 按全节核 |
| L100 F95-07 | G732 | L288交 `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:508-513`，L303交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:50-50` | 按全节核 |
| L101 F95-08 | G733 | L313交 `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt:1283-1287` | 按全节核 |
| L102 F95-09 | G734 | L327交 `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerSession.kt:15-16`，L338交 `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualSandboxWebViewCard.kt:105-108` | 按全节核 |
| L103 F95-10 | G735 | L351交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:273-273` | 按全节核 |

> 下列命令均为建议，未执行。共同前提为后续获准在产品根验证，Android 工具链、私有构建输入及本地依赖就绪，相关工单已落地。Robolectric 夹具另需 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/ChatContentIntegrityTest.kt:13-14` 和 `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerInteractionTest.kt:48-49` 对应的 SDK 34、35。新增方法均尚不存在，拟建类见第 5 章。无匹配、跳过、缺输入不能算通过。仅用合成数据和本地替身，不运行实际网页。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V95-01 | L157 | 原前提 · 补 · 筛 核 | 95-A 拟建类与延迟流，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.VisualPreferenceReadinessTest'` | 首发前及已存 false 时工厂计数为 0，缺键确认后和 true 可进入。任一次提前创建即失败 |
| V95-02 | L158 | 原前提 · 补 · 筛 核 | 95-B 拟建可暂停存储替身，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.VisualPreferenceCommitTest'` | 关闭后等锁取消、提交中取消、失败回读遇新一代、两次切换及密度改写。最终提示与已确认值一致且取消传播。旧值回灌或错误当成功即失败 |
| V95-03 | L159 | 原前提 · 筛 类 | 95-C 补终态矩阵，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.ChatContentIntegrityTest'` | 同一完整 JSON 加闭栏和去闭栏，另测 v2、残缺、超限。成功可读，其他保留相应非空状态，二次摘要不变。中断成表或输出原负载即失败 |
| V95-04 | L160 | 原前提 · 筛 类 | 95-C 补字面对照，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.ChatContentIntegrityTest'` | 波浪线教学 viz、附说明、较长外栏、CRLF 及精确闭合反引号。仅最后一种合格协议投影，普通示例复制保真。误吞、误转或 widget 摘要展开即失败 |
| V95-05 | L161 | 原前提 · 筛 类 | 95-D 补轴样本，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerDataTest'` | [1.004,1.003]、重复值、混合类别及 ±Double.MAX_VALUE。数据原序与单位一致、严格递增时保留实际间距。精度丢失、重排或非有限位置即失败 |
| V95-06 | L162 | 原前提 · 补 · 筛 缺法 | 95-E 拟加方法，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerInteractionTest.heatmapEmptyDomain'` | 1 列和 7 列全缺失，另测全零和一真值。全缺失无数值图例，实零可读。出现虚构范围或漏掉 0 即失败 |
| V95-07 | L163 | 原前提 · 筛 类 | 95-D 补两种形状，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerDataTest'` | 无 verdict、推荐 0/1/缺省、同名列、显式 data 与根冲突。两种复制和数据视图准确区分索引，缺省无标。误标或拼接根字段即失败 |
| V95-08 | L164 | 原前提 · 补 · 筛 缺法 | 95-E 拟加方法，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerInteractionTest.mixRestoresFraction'` | 100.4→100 mL 和 20.05→20°C 分别可复位，改后复制当前值，复位后原摘要恢复。按钮消失或误改原文即失败 |
| V95-09 | L165 | 原前提 · 筛 类 | 95-F 补缓存替身，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualDataIntegrityTest'` | 同键同正文先空模型再单任务时间轴并反向，换重复序号及变体。同类复用、异类隔离，时长数为 1。状态串用或调整抛错即失败 |
| V95-10 | L166 | 原前提 · 筛 类 | 95-B 补双语样例，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.VisualAnswerEngineTest'` | 从两份提示提取 graph 数据，加相同合法头，均为 Ready。去掉 b 或复制节点 ID 均 Invalid。任一反向结果失败 |
| V95-11 | L167 | 原前提 · 筛 类/类/类 | 95-F 汇合 95-C、D 的合成回放夹具，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualDataIntegrityTest' --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerDataTest' --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.ChatContentIntegrityTest'` | 第 3 章的 13 行筛选、48→49 淘汰、混水、退化截面、网格，另加 49152/49153 字节声明和 16384/16385 码元 JSON。边界内合法、超界拒绝，卡片当前与消息初值分离。截表、复活、跨聊天写回或单位改变即失败 |

<a id="q96"></a>

#### 96 百篇审计的增量归并与冲突裁决

[原篇](96_integrated_findings_register.md) · 第 7 章 L1082–1087 · 第 8 章起于 L1088 · 2 条发现 · 4 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L1055 F96-01 | 治理 | L1103交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3171-3174`，L1116交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:91-95`，L1130交 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4363-4367` | 按全节核 |
| L1056 F96-02 | 治理 | L1144交 `tools/nightmare_mobile/ui_adaptation.py:212-215`，L1157交 `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:724-727` | 按全节核 |

> 下列为授权后的独立复演建议。资料命令从交接根运行，产品命令从产品根运行，使用合成数据和同 SHA 候选。拟建表格、夹具未提供时保留待验。静态复算没有替代该轮验收。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V96-01 | L1094 | 原前提 · 补 | 96-A，报告归档及拟建表齐备。`Import-Csv .\review\group-assertions.tsv -Delimiter ([char]9)` 后按 F、G 分组，对比 `rg -n '^\x7c G[0-9]{3} \x7c P[012] ' reports/96_integrated_findings_register.md`。副本分别注入同数换号、降级、治理编号、重复写手 | 原 739→735、旧映射不变、双项 4、等级及 811 个 V 完整。任一污染样本获准或主单丢失即失败 |
| V96-02 | L1095 | 原前提 · 补 · 筛 类/核/核/核 | 96-A，授权 Android 工具链、现有测试与拟建 ChatWindowRead94Test 等原单夹具齐全后，`.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationDetailsTest" --tests "*ChatWindowRead94Test" --tests "*CompactionSendBoundaryTest"`，另依 67-D 用拟建用例执行 `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryRebuild67Test.readFailure"` 复跑勾选 A/B、B 缓存缺项及异常。真空、读错、迟到逐个注入 | 成员显示可重试，勾选总数不降，压缩读错不发，窗口与边界保持，合法空独立通过。零命中、取消被吞或只证严格接口返回均失败 |
| V96-03 | L1096 | 原前提 | 96-B，正式批次只读可用。`(Get-Content -Raw -Encoding UTF8 ..\..\10-重构与演进方案\2026-12-26_blueprint-a-subprocesses-fusion\report.json \| ConvertFrom-Json).findings` 以 NA2 的三个定位对照 `Get-FileHash -Algorithm SHA256 tools/nightmare_mobile/ui_adaptation.py`（后者在产品根）。在只读副本排列首空、尾空与冲突样本 | 正式三处只计一个相同文件，NA2 为 5/0/7。换序改判、冲突仍记同或未定记异均失败 |
| V96-04 | L1097 | 原前提 · 补 | 96-B，拟建表就绪，`Import-Csv .\review\legacy-file-evidence.tsv -Delimiter ([char]9)` 后按 UID 与路径复核，产品根执行 `Get-FileHash apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt,docs/CATALOG.md`，另在内存副本置空摘要并模拟路径缺失 | 固定基线 27 UID、171 个组合、109/4/58，四异只占两条路径。缺路径单报，状态均待复核。误折跨 UID、覆盖历史、将变化等同已修均失败 |

<a id="q97"></a>

#### 97 跨域优先级、投入与分期验收

[原篇](97_integrated_priority_roadmap.md) · 第 7 章 L257–268 · 第 8 章起于 L269 · 3 条发现 · 6 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L213 F97-01 | 治理 | L286交 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:151-156`，L301交 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookRegistry.kt:116-121` | V97-01、V97-02 |
| L214 F97-02 | 治理 | L316交 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:830-835`，L331交 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:940-942` | V97-03、V97-04 |
| L215 F97-03 | 治理 | L343交 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1676-1681`，L358交 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:142-146` | V97-05、V97-06 |

> 后续仅在获准的产品根、同一候选、可信工具链及离线依赖已备时串行执行。拟建类或新增断言须先落地并核发现数，未建、零命中、跳过或报告不属本轮均不得通过。这里只验治理差量，原 811 项、49 的纠偏、设备及远端结果继续独立记录。reader 和 app 分次执行，定向过滤不证明全量分池。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V97-01 | L275 | 原前提 · 补 · 筛 核/类 | F97-01 / 97-A，73-A 拟建内外桥联测及普通、排队替身后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookInput73Test.replace*" --tests "*ChatInputHookSubmissionTest"` | 甲改乙后允许，外层和两入口分别只收乙一次。block、consume 零提交。只见桥内乙、外层回甲或二次受理均失败 |
| V97-02 | L276 | 原前提 · 补 · 筛 核/类/类 | F97-01 / 97-A，W020 已扩展，73-A/B 共用截止接齐，拟建失败样本后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookInput73Test.failure*" --tests "*PendingQueueSubmissionTest" --tests "*MessageProcessingDelegateTest"` | 同标识分测阻断、父取消、已受理后最终写失败、朗读失败。取消传播，未落库不完成，已落库不重写。若混同取消和超时、再发或空成功即失败 |
| V97-03 | L277 | 原前提 · 补 · 筛 核/核/类 | F97-02 / 97-B，91-A 拟建并由 W012 接线，隔离本地目录，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*TextOriginGuardTest.origin*" --tests "*TextOriginGuardTest.concurrent*" --tests "*LocalStagedTextWriteTest"` | 合法 BOM 与 U+FFFD 保留，首 512 字节后坏序列或等长等时竞争版零提交，稳定合法版恰一次。损坏原件、误拒或残留本次暂存即失败 |
| V97-04 | L278 | 原前提 · 补 · 筛 核/类 | F97-02 / 97-B，62-A 拟建并配同一文件样本和目录工具替身，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "com.kiyori.platform.services.core.AttachmentPreparationTest" --tests "com.kiyori.platform.services.core.AttachmentMarkupCodecTest"` | 成功空文件和空目录可辨。已有有效引用后注入拒读、返回错误类型和迟到响应，旧引用不变。两类须分别有本轮 XML 且命中预期方法。后缀误中 MnnAttachmentPreparationTest 或仅另一类通过均不得代签。误报空、清旧或由展示成功推准写即失败 |
| V97-05 | L279 | 原前提 · 筛 类 | F97-03 / 97-C，87-G 扩展现有类及假的工厂计数，使用隔离空缓存，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*KiyoriTtsRelayEngineTest"` | 无指定用原默认，有效别名命中目标，固定 ID 已删或过期前缀零创建。取当前项代替、误拒合法默认或缺少冷样本均失败 |
| V97-06 | L280 | 原前提 · 补 · 筛 核/类 | F97-03 / 97-C，W055 和 60-E 已有兼容读端、拟建修订样本，`.\gradlew.bat --offline :reader:testDebugUnitTest --tests "*ReaderProfileIdentityTest" --tests "*HttpTtsAudioCacheKeyTest"` | 同 ID 同名改合成参数不复用旧声，仅改播放倍率重建仍命中，默认 HTTP 历史键可读。删除旧件、无提示重制或以热命中代替 V97-05 均失败。缺修订来源保持待验 |

<a id="q98"></a>

#### 98 增量方案红线复核及百篇实施约束

[原篇](98_integrated_redline_review.md) · 第 7 章 L1113–1119 · 第 8 章起于 L1120 · 4 条发现 · 5 个待验单元 · [回导航](#route)

| 原篇行与发现 | 主组 | 附录定位行、关系与产品证据 | 第 8 章原行显式同篇 F 引用所落的 V |
| --- | --- | --- | --- |
| L1083 F98-01 | 治理 | L1136交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:520-523`，L1149交 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:550-553` | V98-01 |
| L1084 F98-02 | 治理 | L1162交 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:164-168`，L1176交 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:895-899` | V98-02、V98-03 |
| L1085 F98-03 | 治理 | L1190交 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:940-942`，L1202交 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:436-441` | V98-04 |
| L1086 F98-04 | 治理 | L1217交 `tools/nightmare_mobile/integration.py:171-174`，L1230交 `tools/nightmare_mobile/ui_adaptation.py:924-928`，L1244交 `tools/nightmare_mobile/test_integration.py:88-90`，L1256交 `tools/nightmare_mobile/ui_adaptation.py:940-944` | V98-05 |

> 仅供后续授权的开发机。命令从产品根执行，先核 HEAD、原 W 审批、可用 JDK/SDK、模块依赖、指定输入与隔离夹具。拟建测试尚不存在。命令均未执行，实际完整类名须与获准源码声明一致。缺输入、无权运行或无新鲜执行记录保持待验。

| 验证键 | 原行 | 证据、候选及旧 W 引用 | 原前提、关联与操作 | 样本与原判据 |
| --- | --- | --- | --- | --- |
| V98-01 | L1126 | 原前提 · 补 · 筛 拟038 | F98-01，W038 核准拟建类且旧目录未建。先 `git ls-files "*ArchiveVaultPresentationTest.kt"`，候选入索引后只应一条。再 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.files.components.ArchiveVaultPresentationTest" --no-daemon`。假保存后读错、单删、忙时返回 | 仅新包执行，写入与刷新分辨、单删一次、忙时不重交。双包、误称回滚、泄漏合成敏感字段或缺 V06-03 的独立模态证据均不签 |
| V98-02 | L1127 | 原前提 · 补 · 筛 核/核 | F98-02，W036 补登 T34-01 且 71-C 拟建类就绪。`.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.workflows.WorkflowSpecificTimeContractTest" --tests "com.kiyori.runtime.workflows.WorkflowPlanReconciliationTest" --no-daemon`。四种旧形状、尾随、日期越界、夏令时歧义、相同计划 | 合法往返一致，歧义保留原值并拒绝，相同计划无重排。改 CI、误判禁用、重复受理或缺任一套均失败 |
| V98-03 | L1128 | 原前提 · 补 · 筛 核/核 | F98-02，W011 补登两套拟建类，使用假时钟、假进程、探针对照。`.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.platform.network.MihomoReadinessClockTest" --tests "com.kiyori.platform.network.MihomoRetirementTest" --no-daemon`。前后调钟、TUN 未绪、迟到退出 | 预算后不再发起探测，未证退出不启新核，迟到只结算自身。空跑、跨代清理或仅测退核均失败 |
| V98-04 | L1129 | 原前提 · 补 · 筛 核/核 | F98-03，62-A/E 拟建两个类，假工具和本地模型替身。`.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.platform.services.core.AttachmentPreparationTest" --tests "com.kiyori.runtime.api.chat.llmprovider.MnnAttachmentPreparationTest" --no-daemon`。真空文件、读取失败、切会话、视频无帧及有效首帧，另给收集器一份只有 MNN 类的合成清单 | 两类预期方法各有实跑，失败不替换旧稿，必需媒体缺失不推理。单类清单必须拒收，任一缺类、误放或跨稿即失败 |
| V98-05 | L1130 | 原前提 · 补 · 机 | F98-04，W070 已补登现有脚本，新增断言尚未实现。隔离本地完整锁定来源、仓库虚拟环境就绪。`.\.venv\Scripts\python.exe -B -m unittest discover -s tools/nightmare_mobile -p test_integration.py`。连续两次生成、旧轮已封口后新轮参数异常、取消、health | 测试来自正确模块，原始来源不动，两次结果一致，新轮先开档且失败不污染旧轮，取消等待后再封口，health 不建档。漏断言、错模块或手改输出即失败。设备和存储另验 V82-02/07 |

<a id="own"></a>

## 8. 后续实测与 `verification_pending` 清单

本篇独立六项，均未执行。资料复演从本次交接根开始，产品验证从获准的同一候选产品根开始。A/B/C 表尚不存在，字段见第 7 章，TSV 用 UTF-8。所有错误样本只在隔离的合成副本构造，真实执行结果与人工构造的反例分别存证。每条验收同时要求实际命中、正例通过、负例在预期规则被拒绝。

| 编号 | 状态 | 关联、前提、命令与样本 | 通过及失败判据 |
| --- | --- | --- | --- |
| V99-01 | verification_pending | F99-01，99-A。获准后备齐正式原篇、96-A 和拟建表，`$targets = Import-Csv .\review\verification-targets.tsv -Delimiter ([char]9)`，`$targets \| Group-Object report,V,ordinal,scenario,assertion,axis`。在副本重排、同数替换、插入旧矩阵行和区间末号 | 与本章原键逐项双向相等，四个双 F 组保留两侧，重复模式按序号独立。漏原键、重复、按范围造新键、跨治理分母或空目标均拒绝 |
| V99-02 | verification_pending | F99-01，99-A。68、95 原持有人补齐四个方法后，授权工具链就绪，按 V68-06/08、V95-06/08 原命令分轮，另用 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.Round2AuditVerificationTest.R2-08*" --rerun-tasks` 和 V80-08 全命令。结果副本逐次去掉一个指定方法，只保留同类旧测试 | 四个目标各有确切方法及场景，五个大写前缀逐项命中，R2-08 与同方法另一个编号不重复计执行。删一项必须阻断该项。仅类 XML 或旧轮证据仍获准即失败。68 的设备分支仍独立 |
| V99-03 | verification_pending | F99-02，99-B。锁与原生输入齐备、可用隔离构建目录，授权后 `.\gradlew.bat :nightmare:prepareNightmare --offline --rerun-tasks`，按 V81-11 和 V82-05 分别执行原过滤器，另运行 `.\gradlew.bat :nightmare:testDebugUnitTest --offline --rerun-tasks`。记录各轮生成、任务和执行清单 | 五个上游候选逐项关联实际输出与声明包，主任务同终结任务的全屏集合互斥，明确过滤轮额外执行情况。上游被改、用 179 个源文件数作执行数、缺一代或借终结任务抵主目标均失败 |
| V99-04 | verification_pending | F99-02，99-B。取 V99-03 脱敏结果后 `$outputs = Import-Csv .\review\verification-outputs.tsv -Delimiter ([char]9)`，`$outputs \| Group-Object candidate,run,task,class`。在副本互换准备轮、插入被排除截图类、去掉一个输出、拿 reader 热池 XML 代定向结果 | 同轮且实际来源相符可联结，每个错配独立定位并拒绝。仅路径相同、旧结果或跳过直接变成功均失败，缺实际清单只留待验 |
| V99-05 | verification_pending | F99-03，99-C。原 13-E 及 H 所需测试经持有人核准并落地后，授权宿主先 `.\gradlew.bat :app:testDebugUnitTest --tests "*QueuedTtsPlaybackTest" --rerun-tasks`，另按 V13-04 三模式和获准的隔离音频设备操作。用仅含首模式的结果副本复核 | 停句、中断、试听和切路各有结果，正常重播仅一次，旧请求不跨代终止新请求。单模式不得签收另两者。漏试听、误外放、双终结或无设备却销现场项均失败 |
| V99-06 | verification_pending | F99-03，99-C。A/B 及当前分单齐备，`$owners = Import-Csv .\review\verification-owners.tsv -Delimiter ([char]9)`，`$owners \| Group-Object W,V,scenario,provider,phase`。复演 W065 先主机后联调、W091 启用与不启用盘点、W080 缺 J(5)、W048 等时钟证据。反例为整单互等、同路径两写手和删去外部前提 | 91 张旧卡的 371 次原引用逐条可回查，补项另记。先决未齐不得进入依赖节点，条件未触发保留未验，后验未完成不得整行销项。产生环、擅改路径、漏条件或把 P2 自动变成开工前置均失败 |

### 可核验源码摘录

#### F99-01 · MemoryRetrievalScorerTest 的基线排序

`apps/android/src/test/java/com/kiyori/data/repository/MemoryRetrievalScorerTest.kt:11-14`

```kotlin
    @Test
    fun fieldWeightedBm25RanksExactTitleAboveBodyOnlyMention() {
        val exactTitle = Memory(id = 1, title = "Redis 缓存策略", content = "使用 LRU 淘汰与 TTL 过期", importance = 0.5f)
        val bodyMention = Memory(id = 2, title = "系统部署笔记", content = "今天调整了 Redis 缓存策略 的连接池参数，顺便记录一些其他日志内容用于拉长文档长度", importance = 0.5f)
```

这里区分标题命中与正文命中。V68-06 的 totalOrder 需要单独的并列顺序样本，V99-02 不接受用旧方法代验。

#### F99-01 · VisualAnswerInteractionTest.widgetStateMustBeOneBoundedJsonValue

`apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerInteractionTest.kt:55-59`

```kotlin
    @Test
    fun widgetStateMustBeOneBoundedJsonValue() {
        val limit = "\"" + "证".repeat(16382) + "\""
        for (value in listOf(limit, "null", "true", "-1.5", "[1,2]", """{"k":"</script>"}""")) {
            assertTrue(isWidgetState(value))
```

现有方法检查状态值边界。V95-06、08 分别要求空域与恢复，取证须能指出两个新增方法和各自结果。

#### F99-02 · PrepareNightmareTask.testDirectory

`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareNightmareTask.kt:33-35`

```kotlin
    @get:OutputDirectory abstract val outputDirectory: DirectoryProperty
    @get:OutputDirectory val testDirectory: DirectoryProperty = project.objects.directoryProperty().convention(outputDirectory.dir("../test/java"))
    @get:OutputDirectory val nativeDirectory: DirectoryProperty = project.objects.directoryProperty().convention(outputDirectory.dir("../native-source"))
```

生成任务已经声明测试输出。V99-03 以此次输出和实际编译输入核对原始候选，不能把模块常规测试目录当成全集。

#### F99-02 · Nightmare test 源集

`libraries/nightmare/build.gradle.kts:63-66`

```kotlin
        getByName("test") {
            kotlin.directories += layout.buildDirectory.dir("generated/test/java").get().asFile.absolutePath
            resources.directories += "upstream/app/src/test/resources"
        }
```

测试 Kotlin 从构建目录接入，资源仍来自上游。V99-04 要求记录生成代与来源，旧目录残留不能替代本轮清单。

#### F99-02 · testResultsFullscreen 独立过滤

`libraries/nightmare/build.gradle.kts:101-105`

```kotlin
        dependsOn(original.dependsOn)
        mustRunAfter(original)
        filter { includeTestsMatching("*ResultsFullscreenTest") }
    }
    base.configure { finalizedBy(isolated) }
```

全屏任务有独立包含规则并在主任务之后收尾。其结果须单列，不能用来抵偿 V81-11 任一目标未命中。

#### F99-03 · QueuedTtsPlaybackTest 的取消样本

`apps/android/src/test/java/com/kiyori/runtime/api/voice/QueuedTtsPlaybackTest.kt:13-17`

```kotlin
class QueuedTtsPlaybackTest {
    @Test fun `stop cancels preparation completes abandoned sentences and leaves worker reusable`() = runBlocking {
        Dispatchers.setMain(UnconfinedTestDispatcher())
        val started = CompletableDeferred<Unit>()
        val cancelled = CompletableDeferred<Unit>()
```

旧用例构造准备中取消的受控时序。V99-05 另核两份待建夹具及试听设备，不按现有文件数批准 W050 的完整 V13-04。

#### F99-03 · android_tests 的候选条件

`tools/android/select_targeted_tests.py:83-87`

```python
    return {
        name
        for candidate in sources[module]
        if candidate.stem.startswith(path.stem) or candidate.stem in related
        for name in test_classes(candidate)
```

候选按文件名前缀与关联集合进入类发现，不能由生产文件反推出跨单测试全部就绪。V99-06 在单号与场景层另核提供方和接入顺序。
