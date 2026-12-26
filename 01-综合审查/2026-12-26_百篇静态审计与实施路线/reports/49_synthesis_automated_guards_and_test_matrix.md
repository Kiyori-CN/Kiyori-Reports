---
id: "49"
wave: 10
title: "防退化自动化守卫与最小验证命令总矩阵"
category: "全仓汇总与实施治理"
scope: ["work/full-audit-2026-12-26/reports/", "10-重构与演进方案/2026-12-26_blueprint-*", "work/20261226-blueprint-*", "_catalog/", ".github/workflows/", "ci/", "tools/android/", "apps/", "libraries/", "docs/doc-src/dev-core/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-c-docs-standard", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 2
verification_pending_items: 8
---

# 49 防退化自动化守卫与最小验证命令总矩阵

**先读** [准入与分批](#schedule) · [保护清单](#redlines) · [守卫建设](#guards) · [最小命令](#commands) · [专项矩阵](#matrix) · [汇总复验](#synthesis) · [本篇待验](#own)

**执行原则**　受信基准决定必验集，开发者可合并一次运行的成本，每个断言仍须有自己的证据。先修 F44-01（G345）的冷检出顺序。B 的 P0-LOG、P0-JS 各走一条独立复核线。所有动态结论均为 `verification_pending`，包括有现成命令的行。

## 1. 审计目标、范围、前置基线与扫描方法

本篇为主开发机设计验收流程，限定于既有能力、兼容性和质量治理。`completed` 仅指本次静态审计正文完成。未执行仓库脚本、构建、测试、Lint、安装、联网、提交、投稿或设备操作。终端只审父仓契约。当前缺少被忽略的固定输入属环境边界，不登记为缺陷。以下代码及命令均供将来具备相应权限的人员使用。

1. 从报告库 `work/full-audit-2026-12-26/reports/` 逐文件读入 01–48 全文。按一级课题号与第 7、8 章标题定位，提取表格首列的 V 键，去掉旧反引号及状态列，保留原操作、判据与位置。01 单独处理无状态列，39–41、43 保留关联列，42 拆出与状态并列的主键。只认行首，段落里的互引不计。逐篇把结果与头部计数和 46 的分母对账。
2. 对照 [46 主库](../reports/46_synthesis_dedup_and_conflict_resolution.md) 第 136–565 行 G→F、[47 排期](../reports/47_synthesis_priority_roadmap_and_roi_matrix.md) 第 106–150、214–219 行及 [48 强制修正](../reports/48_synthesis_redlines_and_compatibility_audit.md) 第 76–120、167–172、223–232 行。每节给出关联组全集、阶段窗口、红线和原守卫区间。同篇多对多保持原状，禁止按尾号猜配，只有原文明示才缩小关联。四组合并保留各自验收分支。
3. 逐目录读五套归档 `report.md`、`report.json` 与对应工作稿 `blueprint.md`、`report.json`，用 `_catalog/` 的批次标识联合原 ID 对齐。旧施工图提供场景、修复建议及当时观察。当前增量是跨门禁的断言分配、命令可用性、反例及证据复用边界，不把历史预测和候选删除权带进本轮。
4. 产品侧依 `AGENTS.md:35–53,85–104`、`CONTEXT.md:39–50,136–167`、`docs/doc-src/dev-core/QUALITY_VALIDATION.md:6–25,83–133`、`docs/doc-src/dev-core/android_validation.md:7–18,38–50`、`ci/README.md:20–72,161–176` 核对。用 PowerShell 读取、rg 枚举文件和符号，检查引用入口及参数、测试源集、输入与输出路径。声明、文件、任务和实际 executed case 四类分母分列，不根据文件存在推断行为。

## 2. 现状量化画像与热点分布

### 源码与专项分母

| 层面 | 扫描文件或分母 | 命中和解释 |
| --- | ---: | --- |
| 根 Android 模块 | `settings.gradle.kts:26–40,43–60` 计 18 个 ID | `tools/android/select_targeted_tests.py:12–16` 的 MODULES 仅 3 个，另外 15 个无独立模块键。嵌套路径仍可能落入上层键 |
| `ci/test`、`ci/script`、`tools/android` | 58、25、23 文件 | 其中 .py/.kt/.java 分别 57、24、15，首目录有 57 个 test_*.py，不能覆盖全部工具测试 |
| `apps/android/src/test`、`libraries/reader/app/src/test`、`libraries/webtoapp/src/test` | 1,205、476、5 文件 | 文件名以 Test.kt 或 Test.java 结尾分别 1,186、464、5。`libraries/reader/app/src/testComic` 另 8 文件，见 `libraries/reader/app/build.gradle.kts:71,101` |
| `apps/codex-runtime/src/test`、`apps/antigravity-runtime/src/test` | 2、4 文件 | 同后缀 2、3。共享协议变化不能只跑宿主 |
| `apps/android/src/androidTest`、`libraries/reader/app/src/androidTest` | 90、15 文件 | 同后缀 59、15。编译、设备实际执行及可用夹具需分别统计 |
| 专项 01–45 | 375 F / 371 G / 388 V | 1/201/173 为原 P0/P1/P2。46 合并 G019、G020、G121、G315，四组各合两个 F，仍保留全部 388 V |
| 汇总 46、47、48 | 6、9、10 V | 25 项单列，连同专项共 413。旧图 27 条不进入此分母，本篇 8 条也不回填 |
| 专项操作列词项，按含该词的 V 去重 | 388 行 | gradlew 297，--tests 218，至少两处 --tests 90，:reader:testDebugUnitTest 29，:app:assembleDebug 34，connected…AndroidTest 26，adb 83；不同词可同现 |
| 同列工具 | 388 行 | python 51，node/npm 17，cargo 5，lintDebug/updateLintBaseline 7，select_targeted_tests 4。仅统计操作列，不含章首定义或验收列，不能当作实际现场总数 |
| 点名 Python 模块 | 操作列 `ci.test.` 后接单词共 47 次、40 个不同名称 | 对照 `ci/test/<名称>.py`，16 有同名文件、24 缺同名文件。仅统计显式 dotted 名称，不含 discover 的模式；拟建明细附在对应小节 |

`rg --files` 以当前默认忽略规则递归计文件，未取子模块内容。最常见的完全相同命令片段为反斜线版 Debug 构建 15 次、活动服务摘要 11 次、内存摘要与正斜线版 Debug 构建各 10 次。不同时间截面的服务和内存样本不可复用。`docs/TODO/android_focus/index.md:8–13` 中 reader 隔离池 42 套取代 148 套，228.93/229.11 秒是任务观察值。547,202,106 字节且零空隙的历史包不能与旧 587,469,119 字节样本直接相减报净收益。

### 旧施工图独立验收入口

以下批次全名见页首。第 46 篇第 604–630 行逐个保留关联。路径为报告库相对路径，归档链接的同目录还有 `report.json`，工作稿同理。行数为本次读取的两份 Markdown 行数。

| 批及来源 | 行数与条数 | 旧 ID、单独场景和新线索 | 拒绝条件 |
| --- | --- | --- | --- |
| [A](../../../10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md) · [工作稿](../../20261226-blueprint-a-subprocesses/blueprint.md) | 624 / 1180，13 | RA1/RA2/RA3 核首读、采样和大字，NA1/NA2/NA3 核单次认领、语言和稳定键，WA1/WA2/WA3/WA4/WA5 核入口、数据库首发、停止、项目和构建页，XA1/XA2 核只读根和实时门控。用 03–07、10、13、16 的相应装包与设备步骤 | 入口缺分支、旧代改新代或独立壳串宿主即拒绝。WA3 停止交 G120，重连另走 G040 |
| [B](../../../10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md) · [工作稿](../../20261226-blueprint-b-arch-deadcode/blueprint.md) | 3019 / 2769，5 | P0-LOG、P0-JS 见下。B-ARCH、B-LOCK 走 39 的引用多重集及 ABI 比较，B-DEAD 走 38 与 48-B。旧 178 中 49 个只重审，129 个保留 | 旧计数代替现状、近名替代、凭静态未命中删动态资源均拒绝 |
| [C](../../../10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.md) · [工作稿](../../20261226-blueprint-c-docs/blueprint.md) | 112 / 59，2 | C-DRIFT 用 01、45 校模块与脚本，C-INDEX 用文档检查及人工追溯索引、编号、完成态 | 格式正常但入口错误或旧未验被改完成仍拒绝 |
| [D](../../../10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md) · [工作稿](../../20261226-blueprint-d-ui-gaps/blueprint.md) | 198 / 110，4 | D1-CORE、D2-OVERLAY、D3-MAIN-FLOWS、D4-SUBMODULES 各走 06–12 相应主题、外部窗、窄屏与子模块路径。A/D 重合九项交 A，D 独立复验 | 只比配色漏实际触摸、返回或确认次数即拒绝。旧 D3 路径先校当前入口 |
| [E](../../../10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md) · [工作稿](../../20261226-blueprint-e-perf-apk/blueprint.md) | 146 / 57，3 | E1-PERF 用 14、17 的同机轨迹，E2-APK-R8 用 26、27、41 的同包审计和图标可达性，E3-ROB-SEC 用 34、35 的合成输入及最终清单 | 旧空隙计收益、只看 Keep 文本或词频、混合不同签名样本均拒绝 |

**B 分两份受限复核记录。** 依据 [46 第 617、618 行](../reports/46_synthesis_dedup_and_conflict_resolution.md)，在 35 的 V35-03 输出策略和 V47-04 的隔离夹具外，分别按旧 JSON 的 locations 复位当前调用及输出端。P0-LOG 逐核网页、模型、传输、MCP 旧 17 处，在正常与失败路径投放无敏感含义的不同合成标记，核系统、文件、导出只留允许字段。P0-JS 对脚本、桥接各跑可达及被禁路径，核桥两端和持久日志，预期禁用无写、合法调用不含标记。任一路泄出即停该链，未触发、来源变更、只验证另一条均不得放行。仅保存路径代号、类型和计数，不采集真实日志。两条不并入 F44-01，也不靠 G272、G273 或 G328 销项。

## 3. 制度性与根因诊断

**三个层次。** 代码路径决定哪些消费者应查，测试程序决定实际跑哪些 case，产品 owner 决定什么结果构成正确。`tools/android/select_targeted_tests.py:50–63,66–88` 已处理同文件多个类、关联套件和 testComic；`ci/README.md:20,67–71` 又区分本地与 PR 候选。两者都没有义务解释一份审计矩阵中每个现场断言。若将建议命令直接转为完成态，会丢掉命令之外的验收条件。新发现限定在合并计划时的风险，不重报 02 的选路缺口、44 的流程缺陷或 48 的原始越界建议。

**可复核反例。** `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:37,156,298` 确有类、保密和工具桥场景。V22-04、V22-05、V22-06、V22-07、V22-09、V32-05 使用同一个未加第二过滤器的命令片段。把其中任一项的冷启、两次恢复、屏障、不同 FTS、故障点或跨会话保密删除，其他五项仍可收到同一份类级 XML。另有 V22-08、V32-06 选中该类并同时要求不同第二套件，不能仅验首套命中。重跑整个类也无法替代缺少的输入。

**输入到结论的失配。** `libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt:19–21,31–42` 有实际 migrateAll 和建库动作，空 ALL_MIGRATIONS、单起点 50 仍不能覆盖 V21-03 的各起点。`ci/script/normalize_lint_baseline.py:112–136` 能向另一位置输出交集并报告 current-only，但交集本身不含新增问题的完整身份。`tools/android/export_android.py:86–104` 严格核旁车，实际 APK 与自己生成的摘要一致仍不足以证明受信来源。三者共同要求把“执行发生”“样本完整”“独立对照成立”分字段判定。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F49-01 | P1 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:37,156,298` | 六个 V 可共用同一测试命令。若按命令去重结案，会丢失重开、故障注入及跨会话边界 | 验收主键粒度 | 中 | 需兼容设计 |
| F49-02 | P1 | `libraries/reader/app/build.gradle.kts:130–146,154–174` | 聚合计划把定向和全量混在一次 Gradle 时，其他模块的 --tests 也可改变 reader 分池；旧 XML 易混入本轮 | 任务图与证据范围耦合 | 中 | 否 |
| F49-03 | P1 | `tools/android/audit_android.py:209–215,484–485,527–537`、`tools/android/export_android.py:86–104` | 同变体复用路径，后生成包可能与先前的审计、映射或现场证据错配。仅比较旁车无法证明证书来源及设备所装版本 | 证据跨阶段缺少共同身份 | 中 | 需兼容设计 |
| F49-04 | P2 | `tools/android/select_targeted_tests.py:110–119,159–163` | 混合现有与拟建入口时，计划可同时出现零命中、宽泛 discover 和未就绪子项，单个总退出码无法解释各子项状态 | 入口成熟度和分母未拆开 | 低 | 否 |
| F49-05 | P2 | `docs/TODO/android_focus/index.md:8–13`、`docs/doc-src/dev-core/QUALITY_VALIDATION.md:123–133` | 跨报告复用同名性能观察时，旧隔离池、不同构建和不同计时窗口可能被拼成结论 | 缺少配对条件和失效规则 | 低 | 否 |

**F49-01。** 将 V 分解为必需的场景、正例、反例与结果字段。用 `(V, scenario, assertion, variant, environment)` 关联执行记录。类名仅用于筛选。以 V22-07 为例，JDBC 命中后仍缺 FTS5、FTS4 设备两格，等量错位不能用正常计数代验。原执行器无须额外发送任何请求。由 44-G 验缺格，22/32 的原 owner 提供方法到场景的映射。

**F49-02。** `readerHasCliTestFilter` 扫描所有 taskRequests；`!readerHasCliTestFilter` 才创建隔离逻辑，且仅在隔离模式集非空时注册热池。即使 reader 自身没有过滤，附带 app 过滤器仍可能改图。现有两池共用 classpath 和互补模式是正向保护。验全量时独立无过滤调用，按本轮实际图核两个任务；新图非预期缺池必须退回审查。对定向调用只收原 AGP 任务的当次结果，绝不借旧热池 XML。热池允许无匹配的配置不豁免计划中的必验场景。

**F49-03。** `verify_signing` 要求独立期望摘要，`verify_exported_sidecars` 核文件与旁车，均保留。构建 B 覆盖同路径 A 后，B 的侧车即使有效，也不能继续使用 A 的 JNI、R8、安装或性能结果。按提交、变体、实际 APK 字节摘要、证书锚点来源、映射 ID 与现场安装摘要联结。不同构建只共享不依赖该制品、且输入完全一致的静态事实。任何错位拒签，缺值留待验。此处未断言已发生误发。

<a id="schedule"></a>

## 5. 分阶段打磨与重构方案

### 里程碑与独占边界

| 阶段 | 前置、责任与实施顺序 | 放行证据及停线 |
| --- | --- | --- |
| Stage 0 · M0 | 44-A/B 独占两条工作流和 readiness，先核受信路径、URL、候选 gitlink 模式和对象，再由受权环境准备固定输入，最后完整 readiness。B 两旧项只读取证可并行 | V44-01、V46-01、V47-01 分 PR 与 Build 核冷检出。缺文件、错对象、未启动均不得交付。保持 F44-02 已有保护根禁覆写 |
| Stage 1 · M1 | 02 选路→44-F 事件计划→44-G 证据验证。并行处理 35、42、23 的脱敏、生产隔离、备份排除。先冻结 37 增量 | V47-02、V47-03、V47-04。必跑项缺失、合成标记外泄、测试污染生产即停 |
| Stage 2 · M2 | 05-D/23 静默及兼容恢复先行，48-D→48-E 后才可切换。21-B 在原 kapt 固定 schema 37，22 核配对；28、43 各验提交结果 | V47-05、V47-06、V47-07，V48-03、V48-04。半代、重发、数据关系改变先停写，保留可恢复副本 |
| Stage 3 · M3 | 进程准入后验启动、租约、取消、反馈及原生回调。共享适配经 48-C。40/41 以真实 ABI 构建衔接 27 | V47-08 运行时部分。旧代写、误释放、回调缺失撤相应调用方和变换 |
| Stage 4 · M4 | 壳和外观先于窗口、返回、页面呈现。06–15、19、36 等由原 UI owner 按入口取样，A/D 同文件只写一次 | V47-08 交互部分及各篇设备格。语义、焦点、真实手势和来源返回任一不符退该页 |
| Stage 5 · M5 | 21-B 固证且迁移复核后，01-F 仅隔离试同版 Room KSP，ObjectBox kapt 不动。02 分池、26/27 瘦身、37–39 旧债逐变量再测，44/45 对账 | V47-07 对照部分及 V47-09。无可重复收益撤优化，未验不抹除，证据覆盖登记不等于验收通过 |

**F44-01 的硬顺序。** `.github/workflows/pr-check.yml:36,60–63,126–130,235,404–411` 和 `.github/workflows/android-build.yml:112,122–123,131–137` 显示冷检出关闭子模块、完整检查早于初始化。`ci/script/check_formal_readiness.py:96–106` 的 URL、索引模式检查有价值，不能证明输入已准备好。完整检查第 266–275、302–318 行还要求 TerminalManager.kt、SSHFileConnectionManager.kt。只接受独立受信来源、核准精确对象及完整文件后再执行。不能在候选自选的 URL 或候选脚本中用特权取件，不绕过缺失分支。受保护目录无输入的本机不模拟通过，不修改子模块。远端实际结论仍待验。

### 本篇工单

以下均为拟建的测试工作，纳入 44-G 的同一维护队列。各 PR 只有下表写集，接口由原单持有人在原文件一次实现，49 不另开脚本、基线或业务状态。其他生产路径均为只读验收对象。

| 期次与依赖 | 唯一写集 | 拟交付接口、反例和收益 | 回滚 |
| --- | --- | --- | --- |
| Phase 1 低风险快赢，49-A，M0 后接 44-F/G | `ci/test/test_evidence_matrix.py` | F49-01、04。用小型合成计划调用 `verify(plan, observations, base_policy)`。一类六断言删一格、候选删规则、零匹配必须定位到缺格。避免重复启动和误销项 | 撤新增测试，保留人工逐格复核及既有必验 |
| Phase 2 核心治本，49-B，依 49-A 和 02、44-G | `ci/test/test_evidence_identity.py` | F49-02、03。构造不同任务图、过滤器、旁车、证书来源与安装摘要。断言同包同轮复用成立，异包或旧 XML 拒绝，避免跨变体误签 | 撤复用许可，原单分别执行，未满足前停止交付 |
| Phase 3 长尾清债，49-C，依 49-B 和实测口径 | `ci/test/test_evidence_replay.py` | F49-05。把同输入配对、计时窗不同、分母变化、缺失败轮分别作为样本，核“可比、未决、拒绝”的差异。阻断历史收益重复入账 | 撤自动收益判定，保留原始脱敏统计与人工复核 |

**锁和调度。** 44-A 按冷准备、产物、37、40、42、44-F/G/H 接线顺序串行修改 `.github/workflows/pr-check.yml`、`.github/workflows/android-build.yml`。`ci/test/test_pr_check.py` 归 40-A，`ci/README.md` 归 37-G，`tools/android/audit_android.py` 归 41-B，选测归 02。44-G 独占 `ci/script/check_gate_results.py`、`ci/test/test_gate_results.py`、`config/ci/required-evidence.toml`。先标准化绝对路径、大小写、生成源及输出，求交非空则合单或加前驱，禁止并行写。逐个释放零前驱节点，残留环或缺失前置拒绝排期。

独立工作区只读检查、无共享缓存输出的离线夹具可并行。示例与 Web 生成须在打包前结束，隔离 test/normal 目的根，互比快照。Gradle 全部串行，包括独立工程、基线、变体和设备任务。超时先等原进程并封存失败，不并发重跑。设备按序列、包、用户、数据代和全局设置互斥。性能独占主机或设备，跟踪与常规采样分轮。失败沿依赖逆序撤销本轮变化，不删共享输入及未决证据。

<a id="redlines"></a>

## 6. 兼容性、风险与红线核对表

| 对应 48 条款 | 不可误改的白名单及所有者 | 阻断、回滚和例外 |
| --- | --- | --- |
| R48-01、05 | 原生 Kotlin/Compose 和现有 Rust/JNI。自有 APK 0.1.0 / 1，自有库 0.1.0。`com.kiyori`、`com.ai.assistance.operit`、`com.ai.assistance.operit.terminal`、`apps/android/src/compatibility/` Java/Kotlin/AIDL、JNI 签名与协议、Parcelable 顺序、历史路由、ToolPkg/MCP、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` | 不以改版本处理覆盖问题。签名、ABI、身份漂移先撤整组桥接或打包变化，不混装。保留上游署名 |
| R48-02、03 | Shell 管导航，主进程持偏好与 PlayerSession，:player 持 mpv，浏览器共享 WebSession，内部下载归 BrowserDownloadManager，文件租用同一 FileManagerSessionStore，工具走能力，Room writer 确认后发布 | 不复制事实、不因超时或 EOF 重发、换模型、换端点或静默直连。旧代只释放自己的资源。先冻结副作用、撤消费者，原错误可见 |
| R48-04、10 | :reader 不反依赖 :app，:nightmare 保留原 MainActivity、HarnessViewModel、执行器、命名空间与存储，:webtoapp:shell 独立，`libraries/terminal` 仅父仓固定引用 | 09-E、20-F、21-E、T25-A、26-D 涉及的 6+7+3+5+3 个 upstream 路径全部只读。5 个已有登记仍须再审。由 48-C 在 `tools/webtoapp/integration.py` 与 `tools/webtoapp/test_integration.py` 按序逐项审准，单锚转换、宿主与壳分验。不能适配即停，正式补丁另案授权，不改来源或锁 |
| R48-06 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91,1402` 现 37、exportSchema=false。`apps/android/objectbox-models/default.json` 及 `apps/android/objectbox-models/default.json.bak`、UID、版本、持久格式、偏好、恢复记录保留 | 21-B 原 kapt 先导出、比身份及旧库重开，迁移修复另提交，01-F 只动隔离对照。失败先撤处理器，不擅升 ObjectBox、不清库或降级开库；先排空和隔离，再用已验证兼容副本 |
| R48-07 | Office、Ubuntu、FFmpeg、ONNX、Mihomo 等离线能力、模型、固定 AAR、`apps/android/libs/office-runtime-arm64`、`local.properties`、`.venv`、`work/` 恢复证据 | 缺失记受阻，不强制联网补齐。拒绝覆盖不明根和链接、按后缀删文件或混用原始用户数据 |
| R48-08、09 | 根 `README.md`、`README.en.md` 默认冻结。保护 `docs/TODO/history/`、许可证、协议夹具和未验原义。候选不得改受信策略自证 | README 例外先记目标读者、变更理由、权威来源、排版验证、双语核对，再核宽窄与双语。签名、远端、现场、私有输入各自授权。报告只在交接目录，正式入库另走审查 |

<a id="guards"></a>

## 7. 防退化制度与自动化守卫设计

### 验收记录与守卫建设

**触发。** 44-F 按受信事件策略解析旧路径、新路径、变更原因及共享输入。PR 树需与两个父提交一致，push 和独立交付分别核事件白名单。本地未提交、候选提交、PR 合并树和远端作业四种结果分开。生成源变化同时触发生成差分和所有消费者。未知路径、删除、改名、混合语言变更须保留并集，不能靠不存在的路径或空 diff 免检。普通改动按风险选相应格，完整维护轮次和原 CI 必跑集合不因本地选测缩减。

**拟建记录。** 由 44-F 生成事件、候选、base、命中原因、原 F/G、责任人、规则号、V、场景、前置、命令、必跑条件、预期方法集合及负样本；44-G 读取实际调用参数、runner 版本、根目录代号、输入与产物摘要、变体、任务、方法、开始结束时间、执行/失败/错误/跳过数、环境和证据引用。稳定例外须给路径、符号、理由、批准者及复查条件。永久兼容标识不设自动删除期。不同候选或工具链、输入、策略、设备、数据代、冷暖条件变化使相关记录失效。

**判决。** 每行初态 `verification_pending`。先核候选与分母，再逐个必需场景核已执行的正例及能被精确规则拦截的反例。缺环境或未实现记受阻，未采样或无可信结果记未验，准许跳过另列依据，契约不符记失败。任何必验空集合、过滤器部分命中、全跳过、NO-SOURCE、任务未启动、无新鲜证据或强制重测仅取缓存，均阻断通过。反例因编译失败或找不到文件而退出不算拦截。只在每格证据齐全且与原判据一致时才能记录该行通过。跨行复用以输入、命令参数、任务图、时间窗与可验证场景完全相同为限，复用后仍逐断言登记。

**证据目录。** 建议主开发机产品仓忽略区 `work/verification/<candidate>/<run>/<variant>/<V>/`，每次新目录，保存最小化清单、执行计数、必要的脱敏断言或对照指标。XML、Lint、签名和采样先在隔离环境解析，再保留必要摘要与受控位置。只在当前专项 TODO 回填范围、失败与未验原因。远端留事件、候选 SHA、运行 ID 和逐检查结果，不能把本地成功填入远端。禁止把程序包、密钥、数据库、私有输入、日志正文、截图原图或追踪原件带入报告库。本流程不自动提交、分发、安装或清理。

| 守卫、维护方与路径 | 触发与最小观测 | 正反例和失败动作 |
| --- | --- | --- |
| 准入与路由，44-A/B/F/G，`ci/script/check_formal_readiness.py`、`ci/script/pr_check.py`、拟增 `config/ci/routes.toml` | 冷检出、共享脚本、工作流、来源锁、路径变化，核受信计划与实际阶段、消费者与输出 | 受信对象且齐备才继续。错对象、缺任一终端输入、缓存命中仍坏、候选缩小范围或缺必跑项拒绝 |
| 纯 JVM，44-H 拟增 `ci/contract/GuardSuite.java`、`ci/contract/GuardCases.java`、`ci/script/collect_contract_facts.py` | 03/07/11/21/36/39 的事实生产者给固定列 UTF-8 输入，含版本、来源、计数、符号和参数，受信 JDK 运行 `evaluate(base, candidate, exceptions)`。先自测，再真实候选比较 | 别名误判、空集、缺列、重复键、修改受信基准拒绝。PROC 隔离入口、ROOM 实际边、COLOR 未舍入阈值、A11Y 操作角色、TEXT 资源、ARCH 禁边分别产出定位。只读事实不生成第二业务 owner |
| Python 差量，11-I、14-H、15F、16-F、T25-I、36-H 的原路径 | 变更涉及语义、列表、Flow、协程、网络、资源时走各自夹具。先以受信基准对照真实符号，多行、别名、字符串、生成源分别测试 | 正常装饰子图标、局部超时、已交接的响应可过。无标签独立动作、泄漏租约、吞父取消、无人关闭或七语缺键触发。无法静态定论的目标转人工 |
| Lint，37-G 唯一持有 `apps/android/lint-baseline.xml`、`ci/script/normalize_lint_baseline.py` 及拟增差量测试 | Kotlin/XML、生成 DSL、资源、基线和工具版本变化。独立工作区、同工具链、同规则、同变体重建未遮挡报告。按规则、路径、稳定上下文及出现次数做多重集差 | 移行同问题可过，新增、同数换项、增 suppression、减少模块或扩大 baseline 拒绝。只在审阅通过后按交集缩减并同步期望摘要。新启发式先报告再转强制 |
| Android Lint 检测规则草案，11-I/36-H/37-G 共同评审，先由原单静态检查及样本承载 | UAST 追调用目标、命名/位置参数和一跳常量。XML 追可译资源与最终合并值。测 Text、Toast、contentDescription、clickable 及父合并语义 | 合法协议字面量、父操作已命名、动态图案由人工复核。新增硬编码展示、无名点击、确定性缩小热区拒绝。不假设已有自定义 detector，不用静态图标大小替代触控 |
| 架构，39 独占 `ci/script/check_architecture_boundaries.py`、`ci/test/test_architecture_boundaries.py`、`config/architecture/package-ownership.toml` | 源码、依赖、公开类型、声明归属变化，复用全量判决及受信禁止边多重集。屏蔽注释/字符串，区分兼容桥及实际调用 | 合法同包拆分可过，reader→app、重复 owner、同数换边、通过改锁掩盖违例拒绝。旧硬失败单列 |
| 交付与运行，40/41/42/43，`tools/android/audit_android.py`、`tools/example_packages/sync_example_packages.py`、`apps/web-chat/package.json` | 原生、包装、依赖和前端变更。验证基线样本再验 JNI、ABI、资产、壳、Web 与双配套实际输入及调用结束 | 错证书、映射不合、未审核新增资产、测试包入正式根、仅注册未回调或缺任一配套证据即停对应链。未许可组件不得入公共 CI |

### Python 点名入口逐项核对

表中每个路径都是**拟建**测试的精确查询条件。复算时从专项操作列只取 `ci\.test\.\w+`，按完整名称去重、以斜杠替换点并加 .py，在产品根逐项执行静态查询 `Test-Path -LiteralPath $file -PathType Leaf`。同时查 `rg --files ci/test` 的精确相对路径和原单第 5 章。下表 24 个路径当前均无同名文件。交付后逐个以 `& $py -B -m unittest -v $module` 验证，`$module` 取该文件不含 .py 的点分路径，实收方法及正反分支必须逐项对齐。不要用 discover 的总成功代替。若原单改名，先复核继任路径和断言再更新映射，无须重复立项。表中“行”为对应原篇第 5 章物理行。

| 精确查询路径 | 唯一原单及行 | 原 V 与验收子项 |
| --- | --- | --- |
| `ci/test/test_gradle_contracts.py` | 01-A，140 | V01-09 构建图与输入 |
| `ci/test/test_webtoapp_build_adapter.py` | 01-D，148 合 27-E，162，同一构建维护者 | V01-09 生成一致性、V27-01 消费规则分验 |
| `ci/test/test_summarize_unit_test_timings.py` | 02-C，203 | V02-08 时长聚合，不能跳过原始 XML |
| `ci/test/test_compose_flow_lifecycle.py` | 15F，135 | V15-01 订阅例外和误报 |
| `ci/test/test_coroutine_ownership.py` | 16-F，143 | V16-05 取消与归属 |
| `ci/test/test_mmd_asset_paths.py` | 26-E，157 | V26-05 纹理路径，V48-06 复用 |
| `ci/test/test_asset_inventory.py` | 26-A，136 | V26-06 内外包分类 |
| `ci/test/test_android_dependency_usage.py` | 27-C，155 | V27-01 传递依赖使用 |
| `ci/test/test_android_log_payload_policy.py` | 35-03，132 | V35-03 输出允许字段 |
| `ci/test/test_android_component_contract.py` | 35-06，136 | V35-06 组件及变体 |
| `ci/test/test_android_network_policy.py` | 35-07，137 | V35-07 最终网络资源 |
| `ci/test/test_android_signing_roles.py` | 35-08，138 | V35-08 签名职责分离 |
| `ci/test/test_check_lint_delta.py` | 37-G，141 | V37-03 无遮蔽增量 |
| `ci/test/test_nightmare_owned_resources.py` | 37-T，142 | V37-06 自有键范围 |
| `ci/test/test_tool_test_targets.py` | 38-A，148，接入由 02-A 完成 | V38-01 现有 24 工具文件对照 |
| `ci/test/test_manual_verification_inputs.py` | 38-B，149 | V38-06 手工输入与副作用 |
| `ci/test/test_resource_retention.py` | 38-C，153 | V38-07 资源引用与保留 |
| `ci/test/test_asset_removal.py` | 38-E，158 | V38-07 资产删除负例 |
| `ci/test/test_workflow_execution.py` | 44-A，157 | V44-01、V44-04 冷启动与交付次序 |
| `ci/test/test_ubuntu_install_evidence.py` | 44-D，160 | V44-09 跳过与行为分离 |
| `ci/test/test_route_coverage.py` | 44-F，169 | V44-03 事件和路径路由 |
| `ci/test/test_gate_results.py` | 44-G，170 | V44-05、V44-07 证据完整和复用 |
| `ci/test/test_contract_facts.py` | 44-H，171 | V44-05 事实格式、拒绝缩分母 |
| `ci/test/test_issue_workflow.py` | 44-I，175 | V44-10 纯模拟事件 |

**另表前置。** 汇总 V48-05 的 `ci/test/test_audit_retention_contract.py` 由 48-B（第 205 行）拟增，同样按精确路径检查后点名 `ci.test.test_audit_retention_contract`，不占上述 24。V46-06 的 `tools/android/test/test_audit_selection_coverage.py` 另为拟建工具项。两者都不能算当前必有文件。与之不同，V38-02 的 24 份工具测试是已有三目录目标，不能重建成上述 24 项。

<a id="commands"></a>

### 最小命令与强制纠偏

以下 Windows PowerShell 在产品根分条操作，先确认工具链、固定输入、子模块、依赖、许可和隔离条件。`$baseSha` 为本轮实际起点，`$candidateSha` 为已形成的候选，不能保留历史示例 SHA、临时 HEAD~1 或把两者设成同一个未核值。`$paths` 是已复核的仓内相对路径数组，`$cert` 来自独立可信公共证书，`$report` 是全新报告路径。每步核退出码、真实文件与分母后才继续，不自动执行脚本打印内容。

```powershell
$py = '.\.venv\Scripts\python.exe'
$apk = 'build/android/app/outputs/apk/debug/app-debug.apk'
```

| 单元及触发 | 现有最小命令，逐条串行，具体专项附加步骤仍需执行 | 通过边界 |
| --- | --- | --- |
| C0 完整准入 | 受信终端两输入齐备后在本地 main 执行 `& $py -B ci/script/check_formal_readiness.py --repository . --require-main`。已形成候选另做 `& $py -B ci/script/check_fresh_clone.py --repository .` | PR 按实际候选与原事件契约调用，不能把 main 参数强套分离 HEAD。fresh clone 不验未提交工作区 |
| C1 本地选路 | 二选一，`& $py -B tools/android/select_targeted_tests.py --base $baseSha` 或 `& $py -B tools/android/select_targeted_tests.py @paths`。核脚本 `& $py -B -m unittest ci.test.test_select_targeted_tests` | `tools/android/select_targeted_tests.py:39–47,91–145,148–163` 只打印。默认 HEAD，含未跟踪、移动拆删增。位置路径不得与 --base 同用。空列表不算验证 |
| C2 CI 与工具 | `& $py -B -m unittest discover -s ci/test -p 'test_*.py'`。工具逐目录独立用 `& $py -B -m unittest discover -s tools/anima -p 'test_*.py'`，将目录换为 `tools/local_image_generation/qnn`、`tools/example_packages` 分别执行 | 目录规则见 38 第 123–130 行，13、10、1 文件及 100 个声明单独对账。特殊依赖或执行限制逐项说明，声明数不等于实收数 |
| C3 模块 | `.\gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest" --no-daemon --console=plain` 为过滤示例。全量阅读单跑 `.\gradlew.bat :reader:testDebugUnitTest --no-daemon --console=plain`。工坊 `.\gradlew.bat :webtoapp:testDebugUnitTest --no-daemon --console=plain` | 打印的 ./gradlew 换 Windows wrapper。根据实际消费者另跑 `.\gradlew.bat :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest --no-daemon --console=plain`。绑定、桥、运行输入另验，缺配套不准代签 |
| C4 架构、Lint | `& $py -B ci/script/check_architecture_boundaries.py --repository . --require-main`、`& $py -B ci/script/normalize_lint_baseline.py --check`、`.\gradlew.bat :app:lintDebug --no-daemon --console=plain` | 主分支全量与 m03 JSON 不混，`ci/script/check_architecture_boundaries.py:11249–11265` 有 --phase m03 和 --json。真实新增、模块覆盖按 37、39 验 |
| C5 文档和候选 | `& $py -B ci/script/check_documentation.py --repository . --base $baseSha`。候选形成后分别用 `& $py -B ci/script/check_repo_hygiene.py --base $baseSha --candidate $candidateSha`，仅替换脚本为 `ci/script/check_markdown_links.py`、`ci/script/check_localizations.py` 再各跑一次 | 点名脚本不能互相替代。工作区结构、候选文件、正文事实、浏览器排版四份结论独立 |
| C6 前端和扩展 | 锁定依赖就绪后 `npm --prefix apps/web-chat run typecheck`、`npm --prefix apps/web-chat run build`、`npm run test:toolpkg:types`、`node --test tools/example_packages/*.test.mjs tools/compose_dsl/*.test.mjs ci/test/music_source_bridge.test.cjs` | 只用离线夹具。同步正式资产另在隔离副本用 `npm run build:webchat`，比较快照再打包。真实服务、live、真实 PTY 不在该命令内 |
| C7 原生 | 受管主机先 `. .\tools\android\activate.ps1 -HostTests`、`& $py -B tools/android/check_environment.py --host-tests`，再 `cargo test --locked --workspace --features kiyori_core/anima-tokenizer`。专项 Clippy、JNI、CTest 按 40、41 全参数 | Windows DLL 由 V40-02 同次构建供 V40-03、04、05，不能移用异平台库。Linux QuickJS 用 `ci/README.md:76–88` 固定源码。C++ 必须实收测试，宿主不能代 ARM64 |
| C8 完整维护轮次 | `.\gradlew.bat :buildSrc:test testDebugUnitTest compileDebugAndroidTestKotlin compileDebugAndroidTestJavaWithJavac lintDebug --continue --stacktrace --no-build-cache --no-daemon --console=plain` | 分模块查任务与 XML。--continue 不改变失败。Shower 单独 `.\gradlew.bat -p tools/shower testDebugUnitTest lintDebug assembleDebug --no-daemon --console=plain`。服务端改动按 `docs/doc-src/dev-core/QUALITY_VALIDATION.md:90–102` 单验 Release 与宿主内 JAR |
| C9 最终实包 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`、`& $py -B tools/android/check_android_mode.py $apk --show-gaps`、`& $py -B tools/android/audit_android.py $apk --expected-certificate-sha256 $cert --report $report` | 正常收尾独立串行。核 SHA-256、身份、签名、单启动、ABI、16 KiB 双层、离线资产。授权导出后才 `& $py -B tools/android/export_android.py --verify`，不能用 Debug 流程签收 Release |
| C10 设备 | 仅一台授权隔离机在线，`adb devices -l`、`adb shell getprop ro.build.version.sdk`、`adb shell getconf PAGE_SIZE` 先确认。按原行筛选后单跑 `.\gradlew.bat :app:connectedDebugAndroidTest --no-daemon --console=plain` 或相应模块及方法 | 需要单独部署许可，手工交互、网络、权限、实际 PID、设备页大小和帧时按具体行留证。命令仅列设备或读属性不算行为验收 |

**强制执行差异，以此处和 48 条款优先。** 表中引用的原操作提供追溯，执行前应用以下修订。

1. **V16-04 导入根。** `tools/webtoapp/test_integration.py:10,13–18,166` 用顶层 `import integration as wta`。不能依赖产品根的 `-m unittest tools.webtoapp.test_integration` 恰好能找到同名模块。改成 `& $py -B -m unittest discover -s tools/webtoapp -p test_integration.py`，确认真实来源及非零 IntegrationTest。V26-03、V38-04 直接文件入口和 V48-01 的 discover 都保留。不得为此复制 integration.py。
2. **显式发现目录。** V25-07 对应 T25-I 原拟建 `ci/tests/test_okhttp_ownership.py`，是复数目录，暂未落地。按原单建成后独立 `& $py -B -m unittest discover -s ci/tests -p test_okhttp_ownership.py`，同时由 44-F 纳入必验。未建时不能把单数目录的成功填入。V11-07 前置 `ci/test/test_compose_accessibility.py`、`ci/script/check_compose_accessibility.py`，V14-08 前置 `ci/script/test_compose_render_contracts.py`，V36-07 前置 `tools/localization/test_locale_contract.py`，V41-08 前置 `tools/android/test/test_cpp_delivery.py`，各归原单，不因目录不同复制测试。
3. **PowerShell 参数。** 表内裸 python 或相对 .venv 统一使用 `& $py`，保留 -B 和原参数。所有 -P 属性整段加双引号，特别是包名、点、逗号及方法号。包含尖括号的制品、摘要、目录须替换为已验证的实参，不能字面粘贴。V37-08 的环境变量须显式对应 C5 的两个 SHA。V11-07、V45-12、V48-10 统一用实际起点。V07-05 只能经支持原生二进制重定向的终端输出隔离路径。V03-10 及 17 的 trace 逐轮唯一命名，采集和复制均限受权临时位置。禁留全量转储。
4. **拟建和运行边界。** V42-04、05、06 中 `tools/example_packages/write_request_policy.test.mjs`、`tools/example_packages/qqbot_send_contract.test.mjs`、`tools/example_packages/deepsearching_hook_contract.test.mjs`，V43-01、02、03、06、10 的 `apps/web-chat/scripts/check-turn.mjs`、`apps/web-chat/scripts/check-delivery.mjs`、`tools/android/check_companion_delivery.py`，以及 V44-05 的 GuardSuite 必须原单先完成，不能让其余现有入口代测。`apps/web-chat/package.json:7–11` 的 preview 是常驻本地服务，仅监听回环、用独立终端核受控交互，结束关闭本轮实例。禁止运行真实服务用例。
5. **设备与配置。** 原行出现安装、进程退出、调参、系统设置、真实模型或专有二进制时，必须独立授权、有可恢复基线且目标仅为可弃样本。V20-03 只在专用设备单独获准并能恢复原值或未设状态时才作超时对照。系统限制则保留受阻。V04-02、V19-05 要确认旧 PID 已消失，V22-04 主动终止不能充自然回收。涉及网络的回放只用本机或隔离受控端与合成事件；实网、真实账号、签名和发行均不在默认执行范围。
6. **过滤与全量。** V21-08 将原复合命令拆成 app connected、reader connected、webtoapp 过滤单测三次，参数只挂目标任务。测试图不同轮分开保存。任一 --tests 模式、Instrumentation 方法或多模块目标未实收均未满足；先用实际模块任务清单和源码核名，缺类回原单核对扩展或别名。禁止删过滤器换宽泛通过。V02-01/08 若当前 wrapper 不支持 --rerun，则两组统一重建 --rerun-tasks 对照并重记条件。
7. **临时差分与受限输入。** V37-02 指定 --output 到全新 build 交集文件，避免 `ci/script/normalize_lint_baseline.py:136` 默认写回。V37-03 的未遮蔽空输入只许在隔离副本内，禁止替换生产基线。V27-02、07、08 按优化包→配对映射→普通包顺序，每步先记录真实产物再覆盖。所有工坊生成只经适配器及生成入口，受限配套和签名只在获准本机，禁止为补齐测试擅改上游。

<a id="matrix"></a>

### 专项验收矩阵，独立 388 项

| 区间 | 按篇定位 |
| --- | --- |
| 专项第 1 波 | [01](#q01) · [02](#q02) · [03](#q03) · [04](#q04) · [05](#q05) |
| 专项第 2 波 | [06](#q06) · [07](#q07) · [08](#q08) · [09](#q09) · [10](#q10) |
| 专项第 3 波 | [11](#q11) · [12](#q12) · [13](#q13) · [14](#q14) · [15](#q15) |
| 专项第 4 波 | [16](#q16) · [17](#q17) · [18](#q18) · [19](#q19) · [20](#q20) |
| 专项第 5 波 | [21](#q21) · [22](#q22) · [23](#q23) · [24](#q24) · [25](#q25) |
| 专项第 6 波 | [26](#q26) · [27](#q27) · [28](#q28) · [29](#q29) · [30](#q30) |
| 专项第 7 波 | [31](#q31) · [32](#q32) · [33](#q33) · [34](#q34) · [35](#q35) |
| 专项第 8 波 | [36](#q36) · [37](#q37) · [38](#q38) · [39](#q39) · [40](#q40) |
| 专项第 9 波 | [41](#q41) · [42](#q42) · [43](#q43) · [44](#q44) · [45](#q45) |
| 汇总复验 | [46](#q46) · [47](#q47) · [48](#q48) |

**读法。** 从 46 的 F→G 表反查原课题，或全文定位首列 `| V22-07 |`。每节链接直接指向报告库 `work/full-audit-2026-12-26/reports/` 的确切文件。L 表示该文件物理行号，从 YAML 首行算起。可在同一版本报告目录用 PowerShell 查询，例 `$f = Get-Item -Path .\22_*.md`，再 `Select-String -LiteralPath $f.FullName -Pattern '^\|\s*.?V22-07\b' -Encoding utf8`。原第 7 章列出夹具、规则和补测项，第 8 章首尾限定环境、操作与判据。矩阵保留原操作的实质步骤和完整判据，并按上文修正入口及危险默认值，出现“第几章”“本表”“上文”或缩写均回指该原篇。行号随版本漂移时先按 ID 复位，不能直接套旧行。

**前置与取证。** 第一字按当前最关键执行前提分类。“现”51 行有现行入口，仍须核实实际目标。“补”189 行需先补场景、方法、样本或接线，含已有命令中尚缺的用例。“拟”113 行须先完成拟建测试、脚本或隔离实验。“场”35 行以现场手工操作或观察为主。这是本篇调度分类，补与拟均不能直接算作已有断言，现也不保证全部依赖已就绪。以原单的真实文件、方法和参数为准。第 46–48 篇不进入本段数字。

**后缀可并列。** “放”184 行要合成夹具、离线回放或故障注入；“包”49 行须构建、检查实物或对照变体；“机”194 行需设备、系统或现场交互；“测”51 行需配对度量；“限”39 行强调专有输入、配置变化、独立签名、远端等条件。后缀是优先筛选索引，原操作和放行列的全部附加条件仍有效。设备一律以 C9、C10 同一经核产物或相应受权变体为前提。真机不能由模拟器、JVM 或静态规则替代，受控网络回放不能签收实网。硬件、厂商、API、密度、方向、语言、系统栏、输入法、动画、进程、授权、代理和服务条件按所测场景留档，缺轴只签已覆盖样本。

**过滤器专项预检。** 只取 01–45 操作列反引号命令中的 --tests 选项，每个选项单独计。按其 Gradle 任务所属模块，在 `src/test`（reader 加 `src/testComic`）的 .kt/.java 文本以 `\bclass\s+([A-Za-z_][A-Za-z_0-9]*)\b` 取候选，按大小写和星号匹配类短名，先剥离 11 的方法后缀和 43 的 late 后缀。218 行给出 348 个模式，214 个有同模块候选，134 个未见。97 行全有候选、41 行部分有、80 行全未见。标为“未见类”的是原过滤模式，必须先回原单核类名、方法、生成源和实际报告，不能按缺名直接创建重复单测。文本可能命中注释或漏掉生成和特殊声明，不验证包名、方法及执行。以 V03-04 为例，KiyoriApplicationWorkManagerConfigurationTest 的存在无法证明 ProcessStartupPolicyTest 已落地。此口径不计命令缩写、无过滤任务和 AndroidTest。

**X 规则逐行生效。** 每行判据为合取，只有实际观测同时满足放行列和该篇守卫才算满足。若应拒绝的样本被接纳、应成功的样本失败、数值越界、次数或归属不合，即该项失败；无环境、无证据、命令未实现、超出授权或跳过则保留待验，禁止替代性放行。性能行先验证结果等价，固定提交对、硬件、工具和输入，预热及冷暖分层、基线和候选交替，按原篇轮数留失败和超时。无指定阈值不杜撰阈值，未超过重复波动不给收益结论。以下 388 行及另表 25 行全部为 `verification_pending`。

<a id="q01"></a>

#### 01 Gradle 构建速度、KAPT→KSP 与 18 模块依赖目录治理

[原篇 01](../reports/01_gradle_build_kapt_dependency.md) · 第 7 章 178–185 行，第 8 章 186–203 行 · 10 项 · [回目录](#matrix)

**S1→S5 · R48 条款 01、04、06**　按本篇原 F 序对应 G001、G002、G003、G004、G005、G006、G007、G008、G009。构建图及处理器变更，01/21 核任务输入输出与 DAO 身份。漏 ABI、双实现、旧库不可重开均拒绝。

共用条件（原 L188、L203）　以下十项均为 `verification_pending`，命令均未执行。后续仅在获授权、gitlink 可用、工具链和固定输入完整的开发机，用隔离基线与候选工作区从产品根按顺序执行。用现有 JDK/NDK/Wrapper 和项目 .venv，确保依赖与外部任务所需输入已备。禁止上传构建扫描、密钥或完整本机日志。命令中的测试和验证文件若为新增，限相应工单合入后。与正式构建分开做性能采样。 所有计时只比较同类缓存状态、相同 worker 上限和相同 daemon 策略。冷构建使用独立空产物目录，不清理开发者缓存。任一关键制品或数据合同不满足时，撤回相应工单，保留差异证据。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V01-01 | L192 | 现·包 | `.\gradlew.bat help --warning-mode all --stacktrace --no-configuration-cache --profile`，再用同参数执行 `.\gradlew.bat :app:assembleDebug --dry-run --warning-mode all --stacktrace --no-configuration-cache --profile`；栈不足时在隔离诊断 init script 为 debugCompileClasspath 和 debugRuntimeClasspath 加 incoming.beforeResolve 记录阶段、项目和首个外部栈帧，单独用 -I 复跑 | 分清插件配置、图计算和任务动作。ObjectBox 只记基线，其它新增配置期解析须有责任帧和处置。无栈不强归因 |
| V01-02 | L193 | 现·包 | `.\gradlew.bat :webtoapp:shell:generateShellStrings --configuration-cache --configuration-cache-problems=fail --rerun-tasks`，再对 `.\gradlew.bat :app:assembleDebug --configuration-cache --configuration-cache-problems=fail` 各重复同命令两次 | 首次实际执行不访问 Project，第二次同参数复用配置，无新增问题。第三方残余逐条登记，未通过前不全局开启 |
| V01-03 | L194 | 补·包 | `.\gradlew.bat :webtoapp:compileDebugKotlin --dry-run`、`.\gradlew.bat :webtoapp:testDebugUnitTest --dry-run`、`.\gradlew.bat :app:assembleDebug --dry-run`，再执行 `.\gradlew.bat :webtoapp:shell:assembleRelease :webtoapp:syncShellTemplate` | 纯编译去除不必要 release 任务，需资产的测试和打包保留依赖。核对 template/webview_shell.apk 与 shell-release.apk 哈希一致、无宿主类、缺模板失败。Debug、Clone、Nightly 各验消费边 |
| V01-04 | L195 | 补·放 | `.\gradlew.bat :buildSrc:test --no-build-cache --no-daemon --console=plain`，再执行 `.\gradlew.bat :webtoapp:generateWebToAppProtos :webtoapp:shell:syncShellRuntimeAssets` | 覆盖第 7 节删除、双候选、缺 ABI、失败夹具。独立空输出和已有输出的内容清单一致，原编译器输入和锁未变 |
| V01-05 | L196 | 现·放 | `.\gradlew.bat :reader:testDebugUnitTest`，再执行 `.\gradlew.bat :reader:testDebugUnitTest --tests io.legado.app.data.repository.LocalUiStatusMigrationTest` 和 `.\gradlew.bat help --profile --no-configuration-cache` | 全量两份 XML 合并与基线一致，定向只走原生任务。分类动作不进入 help，配置阶段不再读取 478 份测试正文，命令行过滤保持 |
| V01-06 | L197 | 现 | `.\gradlew.bat :app:resolvableConfigurations :reader:resolvableConfigurations :webtoapp:resolvableConfigurations`，`.\gradlew.bat :app:dependencyInsight --dependency androidx.room --configuration debugRuntimeClasspath`。按实际可解析配置分别复跑 app、reader、webtoapp 的 debugCompileClasspath、debugRuntimeClasspath、处理器图及壳 releaseRuntimeClasspath，替换过滤为 okhttp、slf4j-api、datastore-preferences、compose、kotlin-metadata-jvm | 记录每图 requested、selected、reason，差异有登记。处理器图和宿主运行图独立验收，无原始 BC 重入、无阅读旧解析器泄漏，无未经批准的升级 |
| V01-07 | L198 | 拟·放 | `.\gradlew.bat :app:tasks --all` 确认实际处理器名，基线 `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin --info`，候选加实有 KSP Debug 任务。随后 `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.data.model.ObjectBoxModelIdentityTest --tests "com.kiyori.data.db.AppDatabase*MigrationTest"` | 每库只生成一份实现，旧库可重开，Room 表结构、identity hash、DAO 行为不变，ObjectBox 原模型和备份零差异。无宿主导出 schema 时使用数据库副本比对，不要求篡改 exportSchema |
| V01-08 | L199 | 拟·机·限 | 专用授权设备上 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppDatabaseProviderExecutionMigrationAndroidTest"`，并在隔离测试资料上以基线与候选分别验证宿主旧库升到 37、阅读 133、工坊 47 及 API23 壳导出安装 | 数据关系、使用记录与读取行为对等，工坊不破坏性回退，独立壳不含宿主。禁止用真实用户库做写入实验，单个迁移测试不代表全链 |
| V01-09 | L200 | 拟·包·限 | `& $py -B -m unittest ci.test.test_gradle_contracts ci.test.test_android_toolchains ci.test.test_player_assets ci.test.test_webtoapp_build_adapter ci.test.test_pr_check`，`.\gradlew.bat :llama:assembleDebug :mmd:assembleDebug :fbx:assembleDebug :nightmare:testDebugUnitTest` | 检查器正反夹具、生成一致性、CI 范围和隔离 JVM 通过。核对实际 CMake 命令、ABI、编译目标与三库产物；远端 PR 还需独立复核完整 lane |
| V01-10 | L201 | 现·包·测·限 | 同机同输入 `.\gradlew.bat :app:assembleDebug --profile --no-configuration-cache --console=plain`，再在 V01-02 通过后以 --configuration-cache 对照。最后串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 区分首次空输出、无改动、普通 Kotlin 单文件改动、DAO 实现改动。各组预热一次后至少五对交错样本，记录配置、stub、KAPT、KSP、壳、终检、总时长中位数与范围、缓存状态和峰值内存。收益须超重复波动且其它组无持续回退，否则保留基线。最后核验 `build/android/app/outputs/apk/debug/app-debug.apk` 身份、签名、固定载荷、四项收尾结果和 SHA-256 |

<a id="q02"></a>

#### 02 单测二阶提速与定向选测补盲

[原篇 02](../reports/02_unit_test_parallelism_and_mapping.md) · 第 7 章 230–238 行，第 8 章 239–254 行 · 8 项 · [回目录](#matrix)

**S1→S5 · R48 条款 09**　按本篇原 F 序对应 G010、G011、G012、G013、G014、G015、G016、G017、G018。选测与隔离池，02 比全量测试方法多重集、跨模块变更、取消后清理。过滤态冒充全量或跳过增多拒绝。

共用条件（原 L241、L254）　以下均供具备完整环境的主开发机在产品根目录串行执行，Python 使用项目 .venv。此次未执行表内验证命令。新增文件或属性只在对应工单落地后可用。性能测量先固定提交、JDK、输入包及授权开关，保留每轮独立输出。Gradle 使用任务级 --rerun 强制测试重跑，若主机版本不支持，记录采用 --rerun-tasks 的差异并统一重建对照，不混合比较。 静态审计到此闭合。真实慢榜、测试覆盖等价、复用稳定性和性能收益均以上述主机结果为准。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V02-01 | L245 | 现·测 | `./gradlew.bat :app:testDebugUnitTest --rerun "-Pkiyori.test.maxParallelForks=4" --profile --no-daemon --console=plain` | 同机预热一次后至少五轮。取 build/android/app/test-results/testDebugUnitTest 下本轮 TEST-*.xml，以 suite name 和 classname 去重诊断、保留原始实例，按各套每轮时间合计的跨轮中位数降序报实际 Top 30、最慢方法、最大值、跳过原因和与 T 表交集。缺轮缺套不补零。profile 独立取任务时长，列出首次加载成本。 |
| V02-02 | L246 | 补·放 | `& $py -B -m unittest ci.test.test_select_targeted_tests`，再 `& $py -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt` | 原有 Git、去重与边界测试保留，根输入按六模块修订。工具箱命中第 4 节 6 套或显式 app 全量，不把字符串断言当强依赖。 |
| V02-03 | L247 | 补·放 | `& $py -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt`，再 `./gradlew.bat :app:testDebugUnitTest --tests com.kiyori.design.theme.KiyoriThemePackSafetyAndConsumersTest --no-daemon --console=plain` | 打印 reader 两套及 app 消费者，分开执行所列命令，覆盖同版、旧版、零版和新版本接收。 |
| V02-04 | L248 | 补·放 | `& $py -B tools/android/select_targeted_tests.py libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt`，再 `& $py -B tools/android/select_targeted_tests.py libraries/nightmare/upstream/app/src/main/res/values-ru/strings.xml` | 前者打印 app、codex-runtime、antigravity-runtime，后者打印 app 和 nightmare。分别执行输出，核对 CodexSandboxStorageTest、AntigravitySandboxStorageTest、NightmareLocaleTest 及独立全屏任务报告，不能由 app 编译替代。 |
| V02-05 | L249 | 补·放·测 | `./gradlew.bat :app:testDebugUnitTest --rerun --tests com.kiyori.runtime.browser.browser.Round2DownloadVerificationTest --tests com.kiyori.runtime.tools.agent.VirtualDisplayRegistryAndResolverTest --tests com.kiyori.feature.anime.AnimeScreenTest --no-daemon --console=plain` | 交替 1/4 forks，各重复至少 10 轮。先证读已开始、退避已进入、旧响应已终止，再判取消与晚到不覆盖。保留真实等待分支、触摸取消和旧 session 失效，零新增跳过、无假通过。 |
| V02-06 | L250 | 补·放·测 | `./gradlew.bat :reader:testDebugUnitTest --rerun-tasks "-Pkiyori.reader.test.maxParallelForks=1" --no-daemon --console=plain` | 无 --tests。对照组先存 build/android/reader/test-results 下两个任务的新 XML。02-D 后加 `-Pkiyori.reader.test.reuseMain=true` 再做 1 和 4 路，五对比较。核交集、并集、状态、跳过及峰值内存，三套之外无意外迁移。 |
| V02-07 | L251 | 拟·放，未见类 `io.legado.app.support.ReaderPoolOrderTest` | 02-D 后 `./gradlew.bat :reader:testDebugUnitTest --rerun --tests io.legado.app.support.ReaderPoolOrderTest --no-daemon --console=plain` | 外层单一测试在同一 worker 内用 JUnitCore 显式编排 R10、R11、R34 正反序、重复及固定种子乱序共至少 20 轮，核每个子结果且不递归发现自身。记录 worker 身份、调度器、Context、任务与尾部哨兵，注入释放异常须明确失败。该命令不替代 V02-06。 |
| V02-08 | L252 | 拟·测 | `./gradlew.bat :app:testDebugUnitTest --rerun "-Pkiyori.test.maxParallelForks=1" --profile --no-daemon --console=plain`，依次改为 2、4，再按 V02-01 同口径采集。02-C 后另跑 `& $py -B -m unittest ci.test.test_summarize_unit_test_timings` | 固定 250 类回收，分别比较时间、长尾、真实内存及失败。验证重复 XML、旧结果、参数化身份、缺轮和独立跳过。无稳定改善就维持原默认值。 |

<a id="q03"></a>

#### 03 全进程冷启提速与 ContentProvider/Startup 深扫（增量深挖）

[原篇 03](../reports/03_multiprocess_cold_start_and_init.md) · 第 7 章 198–204 行，第 8 章 205–222 行 · 10 项 · [回目录](#matrix)

**S3→S4 · R48 条款 02、04、06、08**　按本篇原 F 序对应 G019、G020、G021、G022、G023、G024、G025、G026。启动及 Provider，03 按变体解析进程名、隔离 UID、顺序及首读。准入前读库、隔离进程触宿主均拒绝。

共用条件（原 L207、L222）　以下均为后续有完整输入、构建环境和获准测试设备时的建议，**本轮全部未执行**。命令在产品仓根串行运行。拟新增测试须在相应工单落地后执行，测试过滤为空不作通过。仅使用脱敏、可丢弃的测试资料，不操作用户库，不向非导出组件放宽授权。 静态结果截至上述双 HEAD。没有现场证据支持 P0、真实耗时排名或已完成修复的判断。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V03-01 | L211 | 现 | 对 debug、clone、nightly、release 分别以实际名替换 v，运行 `.\gradlew.bat :app:dependencies --configuration vRuntimeClasspath --console=plain` 与 `.\gradlew.bat :app:dependencyInsight --dependency startup-runtime --configuration vRuntimeClasspath`，再查 firebase、mlkit、profileinstaller、splitties、geckoview | 归档选择版本和来源，补齐本地 AAR 与获准的 terminal 合并边界。未解析项不得填零 |
| V03-02 | L212 | 现 | `.\gradlew.bat :app:tasks --all` 确认各变体任务，再逐个执行 `.\gradlew.bat :app:processDebugMainManifest --no-daemon --console=plain` 及 Clone、Nightly、Release 对应任务，留存 merged XML 与 blame | 每个变体给出最终候选、移除、重写、来源与进程，15 项逐项销账，所有新增项有归属 |
| V03-03 | L213 | 现·包·机 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，对 `build/android/app/outputs/apk/debug/app-debug.apk` 运行 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk`，其他获准变体逐包复核，测试机 `adb shell dumpsys package com.kiyori`，clone 改包名 | 对齐 APK 与安装态，记录 SHA-256、API、enabled、UID、Gecko、生成 authority、Startup 根和递归边。仅有源码计数不得过关 |
| V03-04 | L214 | 补·机，未见类 `*ProcessStartupPolicyTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*ProcessStartupPolicyTest" --tests "*KiyoriApplicationWorkManagerConfigurationTest"`，再在 API 26、27、28、31+ 测试机分次冷启并 `adb shell ps -A` | 隔离服务无宿主访问，旧 API attach 不依赖未就绪 Application，异常分类稳定；主恢复一次且无越序写，损坏日记仍锁定 |
| V03-05 | L215 | 拟·机 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.provider.ProviderColdEntryTest,com.kiyori.runtime.api.voice.relay.TtsFirstCallTest"`，补测系统 SAF、授权阅读、分享、账号、代理、TTS 和工坊首次入口 | 安装与业务请求分段，权限拒绝一致；无 SAF 不建目录，工作区冲突可诊断，数据根不越界，TTS 同时首屏时无死锁，主体不重复 |
| V03-06 | L216 | 补·放·机 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.player.runtime.PlayerRuntimeServiceAndroidTest"`，分别注入采样异常、默认网络、绑定网络与重绑 | 不同进程、代际正确，同网一次能力读取，失败后注册余额 0，ready 与失败互斥；记录 bind 到 ready 和首帧 |
| V03-07 | L217 | 补·机·测 | `.\gradlew.bat :app:testDebugUnitTest --tests "*FFmpegRuntimeProtocolTest"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.ffmpeg.runtime.FFmpegRuntimeServiceAndroidTest"` | 首绑、首提交、首回调、首终态分别计时。复测积压、空目录、probe、死亡、重绑和会话 0，主线程及 Binder 不全扫，旧探测不删新任务，保护与拒绝语义不变 |
| V03-08 | L218 | 拟·机 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.util.crash.CrashReportStoreAndroidTest,com.kiyori.feature.recovery.RecoveryPresentationTest"`，隔离样本另用 `adb shell am start -W -n com.kiyori/com.ai.assistance.operit.ui.recovery.DataRecoveryActivity`，崩溃页走应用内受控入口 | 测偏好损坏、镜像缺失、冷主进程、升级、旋转和交接失败，报告可读且不误标解决，救援不自动运行 SQL，语言主题不串代，浮窗行为不变 |
| V03-09 | L219 | 场·机·测·限 | 在受控诊断构建对照 `adb shell dumpsys activity providers` 和 `adb shell ps -A`，从 Android Studio 记录各进程冷启动方法跟踪，覆盖主、工具、预览、Node、音乐、真实 Gecko 及 SDK 首用 | 补齐每 PID 的安装、Initializer.create、SDK 实例化与首次使用时点，验证 FCM 未配置/已配置及 OCR。实例化不等于联网，未授权实网保持未决。无敏感参数落盘 |
| V03-10 | L220 | 场·机·测 | `adb shell perfetto -o /data/misc/perfetto-traces/kiyori03.pftrace -t 20s sched freq am wm gfx view binder_driver dalvik`，另终端触发合法入口；`adb pull /data/misc/perfetto-traces/kiyori03.pftrace` 至授权诊断目录。StrictMode 另轮执行 | 同机、同温、同数据、同编译状态按全冷、主热子冷、热重入各至少 20 对交替样本，计 attach、Provider、onCreate、bind、ready、首请求与可操作帧。报 p50/p95、失败和慢帧，主指标与慢帧率相对恶化不超 5%，原零保持零。未达样本或只前移绑定无端到端收益，不宣称提速 |

<a id="q04"></a>

#### 04 跨进程视觉/转场/任务栈融合补盲（增量深挖）

[原篇 04](../reports/04_cross_process_fusion_and_chrome_sync.md) · 第 7 章 145–153 行，第 8 章 154–167 行 · 8 项 · [回目录](#matrix)

**S3→S4 · R48 条款 02、03、04**　按本篇原 F 序对应 G027、G028、G029、G030、G020、G031、G032。外观与任务交接，04 用乱序屏障校对发送代、租约与来源。旧宿主结束新播放或未确认即发快照拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V04-01 | L160 | 现·包 | `./gradlew.bat :app:processDebugMainManifest --no-daemon --console=plain`，再串行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，用 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk` 对照合并结果 | 9 个已列导出入口逐一核对，依赖新增项另列。播放器两个窗口均留主进程，服务进程、导出与 affinity 无意外变化 |
| V04-02 | L161 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageEditorDeepRegressionTest" --no-daemon`，外部测试调用方发起 EDIT 后退后台，`adb shell am kill com.kiyori`，确认进程已更替再经 Recents 恢复 | 仅当进程真的更替才计样。副本返回一次，取消与失权写入零，冲突和内部图库不覆写原调用者；SEND、多图分享列表与 Main 附件路径分别核对 |
| V04-03 | L162 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*PlayerSurfaceLeasePolicyTest" --no-daemon`，桌面小窗恢复、快速换片、旋转、权限往返后用 `adb shell dumpsys activity activities` 核对 | 新宿主只认领一次，旧回调不影响新会话，派发与窗口承接可区分。Surface 同时有效 owner 不超过一个，窗口移除后没有孤立播放 |
| V04-04 | L163 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriGlobalAppearanceEngineTest" --no-daemon`，以发送夹具冻结甲窗口 IO，先提交乙，再释放甲。另模拟哈希相同的冷启先交接 | 旧输入不得获更高序号，未完成输入不外发。包、字体、语言、触感同源；同哈希时首个目标也收到完整内容，预览外发零 |
| V04-05 | L164 | 场·机·测 | `adb shell dumpsys window windows` 结合测试机系统录屏，API 30、31、34+ 下冷开、热开、旧 VIEW、桌面小窗恢复，交叉系统明暗和应用强制极性、三键和手势 | 单列系统帧与应用帧。确认白底来源后才实施 G，变更后不新增反色跳帧、双重开闭动画或系统栏残留。取消预测返回保持原窗 |
| V04-06 | L165 | 拟·机，未见类 `*CrashTaskContractTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*CrashTaskContractTest" --no-daemon`（A 实施后）。授权测试夹具分别触发两类报告，用 `adb shell dumpsys activity recents` 和 `adb shell dumpsys activity activities` 对照 | APP_FATAL 保留既定重启语义。播放器故障 Back、恢复成功、过时代际、派发异常分列；派发异常未解决，主进程拒绝有可见反馈，外部来源任务无误清 |
| V04-07 | L166 | 场·机 | `adb shell am start -W -a com.ai.assistance.operit.action.OPEN_DATA_RECOVERY -p com.kiyori`；另经系统文件选择器预热 Provider 后由实际外部 Activity 打开。API 32 与 33+ 切语言和主题，只查看，不执行恢复 | 分列冷、热进程。诊断和救援界面可操作，栏图标可辨；配置缺失不阻断报告，不写主偏好。按发起方式验证返回及卡片归属 |
| V04-08 | L167 | 场·机 | `adb shell dumpsys activity services com.kiyori` 和 `adb shell dumpsys activity recents`，对照播放中换字体、禁触感、减弱动效、语言切换，再走 TTS、Assist、Widget 和两项 Tasker 配置 | 暗色画布保留，已确认字体生效，禁触感后反馈调用零，服务通知与已支持语言一致；辅助跳板无残卡，配置返回调用者，服务未因换肤重复创建 |

<a id="q05"></a>

#### 05 多进程 IPC 健壮性、跨进程存储竞态与进程死亡恢复

[原篇 05](../reports/05_multiprocess_ipc_storage_and_leases.md) · 第 7 章 172–178 行，第 8 章 179–195 行 · 11 项 · [回目录](#matrix)

**S2→S3 · R48 条款 02、03、05、06**　按本篇原 F 序对应 G033、G034、G035、G036、G037、G038、G039、G019、G040、G041、G042。IPC、维护、导出，05 按 operation/epoch 验静默及终态。仅断连即替换、reply 丢失后重复派发拒绝。

共用条件（原 L181）　V05 与 F05 按尾号一一对应。以下均为建议命令，**本轮未运行**。在另获授权、工具链和离线输入齐备的环境从源码根执行。先补各单所列场景；设备仅用可恢复测试数据，进程消失由测试替身、受控设备生命周期或自然回收观察，不对用户进程执行强杀。记录设备 API、变体、Git SHA、两端代际与失败分布。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V05-01 | L185 | 补·放·机 | `./gradlew.bat :app:connectedDebugAndroidTest`，补主进程、修复、阅读、工坊并发恢复及 Provider 冷启动测试。 | 竞争者只有一方准入，未静默零替换。中断重启保留原日志并可恢复，校验数据库、WAL 与偏好同代，无旧写回。 |
| V05-02 | L186 | 补·机 | `./gradlew.bat :app:connectedDebugAndroidTest`，扩展 PlayerRuntimeServiceAndroidTest，配合 `adb shell dumpsys activity services com.kiyori`，覆盖全屏和小窗、两种死亡通知先后顺序、迟到销毁。 | 至少 20 轮显式重开后旧注册净增 0，DEAD 仅一次，Surface 无双持，旧死信不影响新代，无自动重载。 |
| V05-03 | L187 | 补·机 | `./gradlew.bat :app:connectedDebugAndroidTest`，扩展 FFmpegRuntimeServiceAndroidTest，取消分别早于创建和原生停止延后超过 2.5 秒。 | 终态前无删目录或发布，终态后只清本任务一次，迟到回调能结算。 |
| V05-04 | L188 | 补·机·限 | `./gradlew.bat :app:testDebugUnitTest --tests "*SandboxFilesystemEngineTest"`，再用 `./gradlew.bat :app:connectedDebugAndroidTest` 对两个配套 APK 的长短目录测 Parcel。 | 两端同一大小策略，边界内无缺项，越界明确失败，无超大事务、误报空目录或旧 epoch 通过。 |
| V05-05 | L189 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*MusicSourceProtocolTest" --tests "*MusicSourceIpcTest"`，模拟网络完成后 reply 丢失、分片缺失和取消。 | 外部写调用计数为 1，失联结果可见，旧连接释放，显式新调用可重新绑定。 |
| V05-06 | L190 | 补·机 | `./gradlew.bat :app:connectedDebugAndroidTest :reader:connectedDebugAndroidTest`，补全文追加、长选段、emoji 和嵌套 chooser。 | 短内容兼容，预算外无超大事务，全文仍可导出，选段提示与既有消费语义一致。 |
| V05-07 | L191 | 补·放·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*FFmpegRuntimeProtocolTest" --tests "*FFmpegRuntimeMediaInformationParserTest"`，另用 `./gradlew.bat :app:connectedDebugAndroidTest` 注入活连接回调失败、真死亡与并发请求。 | 传输错误不清无关请求，真实死亡按代收口，丢回执不无限等待、不再提交，无残留 pending。 |
| V05-08 | L192 | 补·机 | `./gradlew.bat :app:connectedDebugAndroidTest`，补镜像缺失、切换语言、四种普通子进程交替冷启动。 | 主 owner 为唯一镜像写者，子进程不打开宿主单进程 DataStore，最终投影与主值一致，无启动环等。 |
| V05-09 | L193 | 场·包·机 | `./gradlew.bat :app:assembleDebug` 后用 `adb shell dumpsys activity services com.kiyori` 观察受控工坊 Node 重建，覆盖断开延迟、空绑定与并发状态查询。 | 仅新 Binder 可满足重启等待，超时不继续启动，旧回复不完成新查询，独立 shell 未改。 |
| V05-10 | L194 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*PerformanceMonitorLifecycleTest" --tests "*PerformanceRecordsTest"`，再用 `./gradlew.bat :app:connectedDebugAndroidTest` 检查撤权、慢建档与主进程重建。 | 旧 stop 不撤新服务，预览不断、停录后无多余采样，.pending 如实显示中断，正常记录只封口一次。 |
| V05-11 | L195 | 拟·机 | `./gradlew.bat :app:connectedDebugAndroidTest`，拟新增 PlayerTrackPayloadAndroidTest，测大章节列表与缩略图并发。 | 正常媒体完整回包，超预算只返回有界可见错误，加载状态可退出，Surface 交接仍按原序。 |

<a id="q06"></a>

#### 06 dsh-Go UI 规范长尾盲区复核（增量深挖）

[原篇 06](../reports/06_dsh_go_ui_coverage_gaps.md) · 第 7 章 130–143 行，第 8 章 144–156 行 · 7 项 · [回目录](#matrix)

**S4→S4 · R48 条款 02、03、10**　按本篇原 F 序对应 G043、G044、G045、G046、G047、G048、G049。救援、确认和桌面，06 回放旧表、写后读失败、重复点按。错代呈现、叠两层确认、未保存即返 ID 拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V06-01 | L150 | 拟·放，未见类 `*RecoveryResultProjectionTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*RecoveryResultProjectionTest" --tests "*CrashReportScreenTest" --no-daemon`，短窗和宽窗模拟查询变更、报告缺失、读取失败 | 旧表可辨且不误作当前结果，恢复后不显示旧库结果。崩溃页四态可分，失败可重试，忙时无双执行 |
| V06-02 | L151 | 拟·放，未见类 `*ArchiveVaultPresentationTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*ArchiveVaultPresentationTest" --tests "*ArchivePasswordVaultTest" --no-daemon`，假 owner 注入读写分别失败 | 单删只有一次原子写，写成功后读失败不宣称保留或回滚，取消不重提，敏感文本无外泄 |
| V06-03 | L152 | 拟·放，未见类 `*HistoryConfirmationTest`、`*ArchiveVaultPresentationTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*HistoryConfirmationTest" --tests "*KiyoriDialogInteractionTest" --tests "*ArchiveVaultPresentationTest" --no-daemon`，合成记录逐层返回 | 解锁、选择、确认任一时刻只有一个可交互模态层，安全窗口持续，忙时锁定；三种历史确认取消零副作用，确认各一次 |
| V06-04 | L153 | 拟·机，未见类 `*WidgetPickerPresentationTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*WidgetPickerPresentationTest" --no-daemon`，桌面进入配置，慢枚举、无项、失败、成功、取消各一次 | 慢枚举不误报空，失败有说明，不自动重存。仅成功回传原 ID 与 OK，取消不触发成功刷新 |
| V06-05 | L154 | 拟·机，未见类 `*PermissionGroupPresentationTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*PermissionGroupPresentationTest" --tests "*KiyoriOnboardingPermissionsTest" --tests "*KiyoriOnboardingContractTest" --no-daemon`，API 32 / 33+ 首启、重看、权限设置，2.0× 字号与 TalkBack | 适用与展示分母清楚，首启每项一次，四筛选对应实际行数，未授权不称授权，重看不改首启标志 |
| V06-06 | L155 | 拟·机，未见类 `*MusicDiscoveryLoadingTest`、`*ModuleSkeletonPolicyTest` | 依次 `./gradlew.bat :app:testDebugUnitTest --tests "*MusicDiscoveryLoadingTest" --no-daemon` 和 `./gradlew.bat :reader:testDebugUnitTest --tests "*ModuleSkeletonPolicyTest" --no-daemon`，离线夹具控制慢、空、失败、分页，系统动画关闭和正常各一次 | 骨架不抢焦点，加载说明仅一次，结束后不滞留；错误与空态互斥，已有内容分页不重置。阅读减弱时无循环 |
| V06-07 | L156 | 拟·机，未见类 `*FileRefreshPresentationTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*FileRefreshPresentationTest" --tests "*FileManagerChromeAndListRefactorTest" --no-daemon`，280 / 600 / 840dp、1.0× 与 2.0×，逐栏横滑、惯性、阈值上下松手、选择再取消 | 宽窄入口与文档一致，空闲时各栏达到 64dp 后松手仅刷新该栏一次，横滑与惯性零次。五格、选择条、滚动末项和取消热区互不遮挡，实测命中至少 48dp |

<a id="q07"></a>

#### 07 Design Token 收口、LiquidGlass 性能/一致性与对比度审计

[原篇 07](../reports/07_design_tokens_liquidglass_and_contrast.md) · 第 7 章 129–134 行，第 8 章 135–146 行 · 6 项 · [回目录](#matrix)

**S4→S4 · R48 条款 02、04、10**　按本篇原 F 序对应 G050、G051、G052、G053、G054、G055。颜色、透明与采样，07 输出前景背景实际合成值。普通字低于 4.5、关键图形低于 3 或禁用仍采样拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V07-01 | L141 | 补·机，未见类 `*ChatBubbleMaterialTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*ChatBubbleMaterialTest"`，API 32/33+ 双色壁纸，用户、AI、Cursor，减透明切换 | 有框且请求液态玻璃时减透明分支底色可见，继承墨色与填色配对。显式无框、图片、WaterGlass、仅省电各走原契约。 |
| V07-02 | L142 | 补·机，未见类 `*QbContrastTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*QbContrastTest" --tests "*KiyoriDesignThemeTest"`，练习与题库索引、两种字号及强制深浅 | 八格普通文字均 ≥4.5，必要图形 ≥3。判题标记与可编辑语义仍可区分。 |
| V07-03 | L143 | 补·机·测，未见类 `*ReaderLayerPlanTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*ReaderLayerPlanTest" --tests "*ReaderAppearanceAndLocaleSyncTest"`，阅读 RSS、朗读与普通列表交替 | 禁采正文及 Haze 无录制，无空内容源，正常页不丢背景。缺键与合法 0、60、61、70、越界 71 对照宿主，A 图修复后 61–70 不截断。 |
| V07-04 | L144 | 补·机，未见类 `*WorkbenchShapeContractTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkbenchShapeContractTest"`，在 320/600dp 复核工坊首页、构建页及音乐歌单 | 等义卡、控件按角色对齐，歌单点击裁剪、封面顶角与边线重合，波形及导出壳无变化。 |
| V07-05 | L145 | 现·包·机 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后用隔离设备，`adb exec-out screencap -p > frame.png`（支持二进制重定向的终端）。系统与应用深浅交叉，开关浮窗、底栏、顶栏、扩展 FAB。壁纸极亮、极暗与高频纹理，底色 0/42/70 | 依契约核对窗口极性。以相同帧无字背景与实际前景核验最差配对，避开抗锯齿边沿。普通文 ≥4.5、必要状态 ≥3。单次截屏不覆盖滚动与动态透镜。 |
| V07-06 | L146 | 场·机·测 | API 32、低配及常规 API 33+，`adb shell dumpsys power` 记录状态，`adb shell perfetto -o /data/misc/perfetto-traces/kiyori07.perfetto-trace -t 20s sched freq gfx view am wm`。同页滚动三轮，切省电、减少透明、启用与省电减效。记录主壳、阅读、工坊进程名与同一快照 | 检查生产及消费计数、监听注册与注销、GPU 帧时间分位和丢帧。无资格时实时采样及透镜均为零，省电减效关闭时不误停，离窗无残留，恢复无双挂。同设备同刷新率对比改前改后，若 P95 或丢帧持续恶化须定位后再合入。 |

<a id="q08"></a>

#### 08 Android 15/16 Edge-to-Edge、窗口 Insets 与废弃系统 API 清查

[原篇 08](../reports/08_edge_to_edge_insets_and_deprecated_apis.md) · 第 7 章 157–163 行，第 8 章 164–177 行 · 8 项 · [回目录](#matrix)

**S4→S4 · R48 条款 02、04、05**　按本篇原 F 序对应 G056、G057、G058、G059、G060、G061、G062、G063。系统栏和 IME，08 按坐标复算动态可用区。二次扣减、控件被遮、授权结果被重复消费拒绝。

共用条件（原 L166）　以下均未执行。未来在获准开发环境、依赖与签名输入齐备后，自产品根串行验证。整包建议 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，核 `build/android/app/outputs/apk/debug/app-debug.apk` 后再用授权测试设备。设备基线取 API 35、36，各跑三键和手势，竖屏、横屏左孔与反向右孔，IME 关、开、收起动画与硬键盘。记录屏幕、窗口、可见系统栏、IME 和操作区同坐标像素、导航模式、输入法与主题；另用 29/30 验证兼容分界。只用合成数据，窗口诊断仅保留脱敏几何。新增测试须先实现，命令不代表目标已存在或通过。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V08-01 | L170 | 补·机 | `.\gradlew.bat :app:testDebugUnitTest --tests "*AiChatImePolicyTest"`；阅读回跳、工坊回跳，经典、Agent、配置页、内嵌终端来回切换 | 键盘关闭时发送键在安全区，开启时可见可点，模式恢复，草稿不变，终端不被外层再次压缩 |
| V08-02 | L171 | 补·机，未见类 `*ChatWindowInsetsContractTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*ChatWindowInsetsContractTest"`；主聊天、题库 AI、悬浮对照，逐帧测键盘与投放框 | 第 7 节向量全通过。稳定态相对基线的额外位移符合差量，取整误差至多 1px，无残留导航高度空带 |
| V08-03 | L172 | 场·机 | `adb shell dumpsys window displays`；合成脚本与网页源码，末行编辑、符号插入、查找、软硬键盘切换 | 最后一行与符号键可达，光标和补全锚点未越边；关闭后底栏完整且无双留白 |
| V08-04 | L173 | 补·机 | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriBottomBarLayoutTest" --tests "*KiyoriDraggableBottomDrawerPolicyTest"`；主导航、文件选择、抽屉嵌套、剪辑、文档、音乐、设置、引导 | 注入导航 0/24/48dp 与不对称挖孔，首尾动作及关闭键不被覆盖。反方向、分屏和 2 倍字号可滚达；背景铺满且已有消费不重复 |
| V08-05 | L174 | 补·机，未见类 `*ReaderWindowPolicyTest` | `.\gradlew.bat :reader:testDebugUnitTest --tests "*AppScaffoldInsetsTest" --tests "*ReaderWindowPolicyTest"`；阅读翻页、菜单、视频、分屏与浅深主题 | 29 保留可用行为，30+ 每种状态只有一条显隐路径，退出后图标极性和可见性恢复，页面几何不抖动 |
| V08-06 | L175 | 补·机，未见类 `*OverlayGeometryTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*OverlayGeometryTest"`；再单独 `.\gradlew.bat :app:lintDebug`，对照新报告与基线；测试自有空白界面在折叠、分屏与旋转下的坐标 | 高亮与目标边界误差至多 1px，拖动可达，显示 ID 与投影比例正确；核实剩余内部资源读点及抑制，旧快照无新增豁免 |
| V08-07 | L176 | 现·包·机 | `.\gradlew.bat :webtoapp:assembleDebug` 和 `.\gradlew.bat :webtoapp:shell:assembleDebug` 分开执行，另验主包文档、相册、图片生成、网页预览和独立壳 | 核对各产物实际 target 与源码来源。切主题、沉浸、三键和 RESIZE/覆盖模式，图标可辨、无黑带和双重 IME，独立壳无宿主类 |
| V08-08 | L177 | 补·机，未见类 `*ScreenCaptureResultContractTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*ScreenCaptureResultContractTest"`；API 34–36 自有测试页显式授权、取消、旋转重建、服务超时 | 每次意图最多一次授权呈现和一次结果消费；服务确认就绪才取投影，拒绝或超时无残留，旧回执不改新会话，无敏感值留存 |

<a id="q09"></a>

#### 09 预测性返回（Predictive Back）与全仓 Back 仲裁审计

[原篇 09](../reports/09_predictive_back_and_back_arbitration.md) · 第 7 章 175–181 行，第 8 章 182–195 行 · 8 项 · [回目录](#matrix)

**S4→S4 · R48 条款 02、04**　按本篇原 F 序对应 G064、G065、G066、G067、G068、G069、G070。返回链，09 组合前后台与取消/提交，核窗口回执。隐藏页消费、取消后出栈、串窗回执拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V09-01 | L188 | 现 | `./gradlew.bat :app:dependencyInsight --configuration debugCompileClasspath --dependency navigationevent`，再对 :app、:reader、:webtoapp 的 debugRuntimeClasspath 和 :webtoapp:shell 的 releaseRuntimeClasspath 分别运行 dependencyInsight，分别查 navigationevent 与 activity-compose。核实解析源码后执行 `./gradlew.bat :app:compileDebugKotlin` | 列明各变体选择版本、引入链、API 签名与 owner。新旧入口没有同时启用，主应用不借阅读内部类，独立壳未混入宿主。 |
| V09-02 | L189 | 现·包·限 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后执行 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk`。独立执行 `./gradlew.bat :webtoapp:shell:assembleRelease :codex-runtime:assembleDebug :antigravity-runtime:assembleDebug`，分别对实际产物运行 apkanalyzer manifest print，复查生成源 | 60 个候选逐个对账，依赖新增或覆盖逐项列出原因。阅读 7 和工坊 15 + 5 例外未被全局切换，模板保持独立。生成后 nightmare 无双关层。 |
| V09-03 | L190 | 补·机，未见类 `*KiyoriSheetBackOwnershipTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriSheetBackOwnershipTest"`，再执行 `./gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.app.ai.shell.KiyoriBrowserBackOwnershipAndroidTest"`，手动在搜索进书签详情的进入帧、稳定后与退出帧返回 | 现有 `apps/android/src/androidTest/java/com/kiyori/app/ai/shell/KiyoriBrowserBackOwnershipAndroidTest.kt:22`、48 行仅提供组合入口。另验详情只退一级，查询保留，回到 Browse 后才清查询。历史多选先退批量。忙碌、嵌套确认、IME 均不得连关两层。 |
| V09-04 | L191 | 补·机，未见类 `*RetainedRouteBackTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriShellStateTest" --tests "*KiyoriSettingsRouterLifecycleTest" --tests "*RouteBackGuardRegistryTest" --tests "*RetainedRouteBackTest"`。用 `adb shell dumpsys activity activities` 确认前台窗口后手动切 Help、设置、Browser、文件管理、工具箱和 AI 抽屉 | 两种挂载顺序、换页当帧与恢复后旧网页历史及草稿不变。设置先逐级退再回真实来源，Browser 仅前台消费，AI 一级回 AI 首页后再回软件首页。 |
| V09-05 | L192 | 补·机，未见类 `*KiyoriShellBackInputTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriShellBackInputTest"`，API 26/32、33、34、35/36 分别做离散返回及平台支持的手势，辅以 `adb shell input keyevent 4`。覆盖首启、旋转、后台重入、确认期间换路由、时钟改变 | 取消不执行退出或 pop，根首下仅一条确认，两秒窗内第二下依合同退出，离开根后旧确认失效。无进度提交也只执行一次，显式退出不被改写。 |
| V09-06 | L193 | 补·机，未见类 `*BookshelfBackSettlementTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*PlaybackPlayerAnchorsTest" --tests "*ModalOverlayBackInteractionTest" --tests "*MainBookPageOverlayBackTest" --tests "*BookshelfBackSettlementTest"`，对照真实阅读主入口、二维码和文件管理 | 取消时书架文件夹及焦点不变，提交后中断动画仍与已提交根态一致。浮层先收，视频冷启保留父页，目录退尽才退出。分别记录 dispatcher 注入与系统实际进度，关闭预览不视作失败。 |
| V09-07 | L194 | 补·机，未见类 `*BottomWebViewBackTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*BottomWebViewBackTest"`。在已批准的本地内容中打开阅读网页 Dialog、工坊脚本窗口和独立壳，比较实体键、`adb shell input keyevent 4`、系统手势、IME 和取消 | 阅读按全屏、历史、关窗逐层消费，脚本先询问内容，未消费才关，取消不隐藏，onDismiss 仅一次。不得为修复一个窗口给整个 Activity 重复注册。 |
| V09-08 | L195 | 补·放，未见类 `*WebBackOwnershipTest` | `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*WebBackOwnershipTest"`，随后 `./gradlew.bat :webtoapp:prepareWebToApp :webtoapp:shell:assembleRelease`。以本地夹具模拟同进程双窗口和跨进程对照，交错两个页面回执、超时、销毁、快速重按与新窗口首退 | 旧结果不改变新窗口，原先已阻止的动作不产生历史步进。各窗口独立计时，保留确认和立即退出两种配置。可用内核逐一验收，未包含的内核另记适用范围。 |

<a id="q10"></a>

#### 10 大屏/平板/折叠屏/横屏、280dp 窄屏、2.0× 大字号与 RTL 布局审计

[原篇 10](../reports/10_adaptive_layout_foldable_font_and_rtl.md) · 第 7 章 135–140 行，第 8 章 141–156 行 · 10 项 · [回目录](#matrix)

**S4→S4 · R48 条款 02、10**　按本篇原 F 序对应 G071、G072、G073、G074、G075、G076、G077、G078、G079、G080。窄屏与折叠，10 组合可用宽高、方向、字体、分隔带。关键动作不可达、双栏锚点串用拒绝。

共用条件（原 L143）　以下命令均供补齐合法构建输入且获得运行授权后使用，本轮未执行。J(n) 为在产品根运行 `.\gradlew.bat :app:testDebugUnitTest --tests "*Adaptive10A[n]Test" --console=plain`，替换 [n] 为工单数字，须先落地第 5 章测试类。D 为授权设备执行 `adb shell dumpsys window displays`、`adb shell settings get system font_scale`，配合系统设置或模拟器姿态控制、实机交互及脱敏测量记录，命令本身不验证 UI。需装包时另行串行运行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`。设备对比 API 33 与 34 及以上可用环境，按系统允许档位记录实际字号，2.0× 至少在支持设备验证。覆盖应用默认与最大字号、七语种、LTR/强制 RTL、280×480、横向 680×280、600/840/1200 宽及分屏，记录真实根视口、密度、IME 与应用版本对应 SHA。仅用合成内容，设备改动后还原。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V10-01 | L147 | 拟·机 | F10-01，J(4) + D | Agent 处理中追加草稿或附件，对照 Classic，收放键盘。模型仍可辨识，停止与续发各触发原回调一次，草稿和焦点不丢。 |
| V10-02 | L148 | 拟·机 | F10-02，J(6) + D | 两栏不同路径，切 RTL、横屏和切口，核左右语义、菜单来源、同步说明与模拟目标一致。交换前后状态跟随原内容，不执行真实传输。 |
| V10-03 | L149 | 拟·机 | F10-03，J(1) + D | DOCX 编辑与只读，六个动作及行距均能定位，触区独立，末项只派发 IncrementIndent 的原命令，禁用态零调用。 |
| V10-04 | L150 | 拟·机 | F10-04，J(2) + D | 错题、已藏、提交、测试保存与忙态，宽度过 296 前后无重叠、误移除或双提交，题面仍留可滚区域。 |
| V10-05 | L151 | 拟·机 | F10-05，J(2) + D | 短高可编辑和不可编辑分别验证。四档、三延时、开关及允许时勘误均滚达，完成与 Back 保持原行为。 |
| V10-06 | L152 | 拟·机 | F10-06，J(3) + D | 搜索面板下方仅 160dp、键盘开关和宽屏分屏。九项可辨认、末项滚达，选择只调用一次，关闭不丢草稿、不发起额外导航。 |
| V10-07 | L153 | 拟·机 | F10-07，J(7) + D | 非居中播放头、双标记、多速片段。LTR/RTL 的绘制和命中差不超过约定取整误差，拖动方向一致，撤销一次恢复原项目。 |
| V10-08 | L154 | 拟·机 | F10-08，J(7) + D | H=150/240、检查器开关、全屏往返及 680 边界两侧。工具和 V1 先后可完整操作，视口正高，原项目、选区与播放头不跳变。 |
| V10-09 | L155 | 拟·机 | F10-09，J(8) + D | 两栏显示到秒、长容量、只读及 0.8/1/1.3 倍率，复核最终一行完整、末字可见、属性可达。真机人工确认可读，无法兼顾时不放行。 |
| V10-10 | L156 | 拟·机 | F10-10，J(5)、J(6)、J(7) 串行 + D | 注入 840 宽、300–312 分离带及偏移父框，再测真实书本、桌面、展开、预分区。两栏等宽，轨道与关键命中区不跨遮挡，折返后状态不变，原抽屉两方向限宽仍成立。 |

<a id="q11"></a>

#### 11 无障碍（TalkBack / 语义树 / 48dp 触控热区）全仓审计

[原篇 11](../reports/11_accessibility_talkback_and_touch_targets.md) · 第 7 章 137–143 行，第 8 章 144–157 行 · 8 项 · [回目录](#matrix)

**S4→S4 · R48 条款 02、04**　按本篇原 F 序对应 G081、G082、G083、G084、G085、G086、G087、G088。无障碍，11 检合并语义、操作角色、状态、命中边界。独立无名动作、一次触发两次、可证有效热区小于 48dp 拒绝。

共用条件（原 L146）　以下全部未执行。拟新增文件及测试方法须先按工单落地，使用准备齐全的开发环境。阅读按 `libraries/reader/app/build.gradle.kts:146` 的显式过滤分支选测。每次核对实际执行数大于零和测试报告。设备步骤使用脱敏夹具，分别记录 TalkBack 逐项焦点与触屏结果。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V11-01 | L150 | 补·放，未见类 `*InteractionAccessibilityTest.project*` | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.project*"`，F11-01、08。目录存在或消失、有无打开回调、忙碌和项目展开 | 打开与复制名称和结果一致，移除只改选定草稿序号，当前与禁用可区分，置顶及展开随 owner 变化，新建与更多仍可单独调用 |
| V11-02 | L151 | 补·放，未见类 `*InteractionAccessibilityTest.diff*` | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.diff*"`，F11-02。无变更及两段变更，字号上下界 | 加减、复位、前后跳转可区别，12sp 复位准确，禁用方向无变化，无锚点无跳转动作，重排不改滚动目标 |
| V11-03 | L152 | 补·放，未见类 `*ReaderInteractionAccessibilityTest*` | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderInteractionAccessibilityTest*"`，F11-03、05。三种时长、零长度、取消、无效数和代码片段 | 音频与朗读提交各自整数单位，视频 0.25 只乘时长一次。禁用、无效、取消均零提交，状态回归外部值。复制按钮有名且只写一次，入口未能导航时单列阻塞 |
| V11-04 | L153 | 补·放，未见类 `*InteractionAccessibilityTest.office*` | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.office*"`，F11-04、07、08。六色、四档、0.0040 和非预设细调，切换抽屉页 | 每色有独立名称，笔宽最多一个选中且不改真实值。仅当前可见分区贡献标题，开关一行一个可操作节点，批注命令未变 |
| V11-05 | L154 | 补·放，未见类 `*InteractionAccessibilityTest.hue*` | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.hue*" --tests "*MusicThinSliderTest"`，F11-06。浅深并列、0/360、拖动中、非有限值 | 名称可区分、度数与画面相同，等价端点不重复提交，合法调节一次终态，工作室草稿不提前持久化，已有音乐用例保持通过 |
| V11-06 | L155 | 补·放，未见类 `*InteractionAccessibilityTest.switch*`、`*InteractionAccessibilityTest.group*` | `.\gradlew.bat :app:testDebugUnitTest --tests "*InteractionAccessibilityTest.switch*" --tests "*InteractionAccessibilityTest.group*" --tests "*KiyoriDshLayoutKitTest"`，F11-07、08。模拟主行、拇指位置与统计空组 | 一个 Switch 角色配一份状态，每次用户动作仅一个原回调，折叠状态可辨，空组禁用，清除与合并后没有重读、丢失次操作或背景穿透 |
| V11-07 | L156 | 拟·放 | `& $py -B -m unittest discover -s ci/test -p test_compose_accessibility.py`，再运行拟增 `& $py -B ci/script/check_compose_accessibility.py --base $baseSha`，正式评审改用该分支基线 | 夹具命中负例、正例零误拦，别名与位置参数不漏，未解析调用单列，撤掉父标签后豁免自动失效；核对上游和生成来源未重复派单 |
| V11-08 | L157 | 现·包·机 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，按标准安装流程部署测试机，`adb shell wm density` 读取密度。280/360/600dp、1×/2×、LTR/RTL，在 TalkBack 开启和关闭时分别走 F11-01–08 | 用标题导航、逐项滑动、双击、可调节动作和键盘确认名称状态及焦点。另对每目标从中心到四边及四角逐点触测，检查距中心 ±23dp 和邻项中线两侧，结合实际边界核验独占可达区域至少 48×48dp，零相邻误触。核对折叠后焦点归属、滚动取消与二次打开，未进入的分支保持待验 |

<a id="q12"></a>

#### 12 全应用空态、加载态、错误态、离线态与权限拒绝 UX 统一

[原篇 12](../reports/12_error_empty_loading_and_permission_ux.md) · 第 7 章 154–160 行，第 8 章 161–176 行 · 8 项 · [回目录](#matrix)

**S4→S4 · R48 条款 03、02**　按本篇原 F 序对应 G089、G090、G091、G092、G093、G094、G095、G096。状态页与权限，12 给慢、空、失败、旧快照、取消分别入模。错误作空、授权返回自动录音拒绝。

共用条件（原 L163、L176）　以下均未执行。建议在具备正式输入的环境按工单实现后串行运行，Windows 源码根执行。拟新增类须先随对应工单落地。涉及设备的操作仅在隔离测试账号、合成数据和可控服务中验证，Gradle 通过不代替现场。 对上述界面另用同一提交的测试构建（建议命令 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`）在窄屏、大字号、横竖切换和离开后返回复核。记录构建 SHA、系统版本、失败注入点、屏幕语义及脱敏调用计数，无证据继续保持待验。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V12-01 | L167 | 补·放·机，未见类 `*PackageImportFeedbackTest` | C 导入 · `.\gradlew.bat :app:testDebugUnitTest --tests "*PackageImportFeedbackTest" --no-daemon` | 注入无流、元数据错误、发布后重读失败、提交未知、取消与连点。未启动写入为零次，已交接最多一次，点核对只重读。正文、复制无哨兵与堆栈。 |
| V12-02 | L168 | 补·放·机 | D 成员 · `.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationDetailsTest" --no-daemon` | 消息 DAO、hydrate、成员审计、全员审计分别抛错，可见对应错误。成功空才展示空，切成员后旧结果不回写，无发送、编辑或续跑。 |
| V12-03 | L169 | 补·放·机，未见类 `*SquadPayloadStateTest` | A 事件 · `.\gradlew.bat :app:testDebugUnitTest --tests "*SquadPayloadStateTest" --no-daemon` | 延迟、引用缺失、读取失败均不可复制正文，合法无附件明确摘要，成功后文本与标签对应。切事件不复用旧结果。 |
| V12-04 | L170 | 补·放·机 | E 天气 · `.\gradlew.bat :app:testDebugUnitTest --tests "*WeatherCityPolicyTest" --tests "*WeatherUiRobolectricTest" --tests "*WeatherToolRegressionTest" --no-daemon` | 假服务分别返回合法无结果、503、空体、坏 JSON、传输中断，各配本地有无候选。仅成功空提示无匹配，部分可用有标记，重试不换源、不额外提交，工具无伪成功。 |
| V12-05 | L171 | 补·放·机，未见类 `*PackageImportFeedbackTest` | C 快照 · `.\gradlew.bat :app:testDebugUnitTest --tests "*PackageImportFeedbackTest" --no-daemon` | 独立测试首次失败、旧快照刷新失败、合法空、筛选空和单包解析失败。成功后消除旧错误，刷新不会触发导入，等待与空态互斥。 |
| V12-06 | L172 | 补·机 | F 录音 · `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechToTextViewModelTest" --no-daemon`，设备 `adb shell am start -a android.settings.APPLICATION_DETAILS_SETTINGS -d package:com.kiyori` | 分别实测 Android 12 与 13+ 拒绝、重复点按和手动管理返回。未额外请求通知、未自动录音、旧 profile 不启动，文件模式仍可选。另从应用内点管理入口验证跳转。 |
| V12-07 | L173 | 补·放·机 | B 目录 · `.\gradlew.bat :app:testDebugUnitTest --tests "*FileManagerCategoryActionsTest" --no-daemon` | 注入根目录、子目录不可读和恢复。失败无虚假数量，不可确认。同路径重读不调用复制或移动，越界目录始终拒绝。 |
| V12-08 | L174 | 补·放·机，未见类 `*BubbleReadStateTest` | G 气泡 · `.\gradlew.bat :reader:testDebugUnitTest --tests "*BubbleReadStateTest" --no-daemon` | 首读异常、已有样式刷新失败、取消后重进均不报无样式，两个入口能重读。成功至少有内置项，操作次数中应用、删除和导入均为零。 |

<a id="q13"></a>

#### 13 音频焦点、MediaSession、触感反馈与减弱动效体系审计

[原篇 13](../reports/13_audio_focus_mediasession_haptics_and_motion.md) · 第 7 章 151–164 行，第 8 章 165–179 行 · 9 项 · [回目录](#matrix)

**S3→S4 · R48 条款 02、04、05**　按本篇原 F 序对应 G097、G098、G099、G100、G101、G102、G103、G104。音频、触感和动画，13 对比焦点与人工中断次序。失焦重复播放、用户已停仍恢复、禁用仍反馈拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V13-01 | L171 | 补·放，未见类 `*VideoAudioFocusPolicyTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*VideoAudioFocusPolicyTest" --tests "*MusicSystemProjectionTest" --tests "*MusicPlaybackPolicyTest" --no-daemon` | 初播、切歌、返回视频均先获准后解除暂停；旧请求、撤销后的 EOF 和快照不重启播放 |
| V13-02 | L172 | 场·机 | `adb shell dumpsys audio`、`adb shell dumpsys media_session`、`adb shell dumpsys activity services com.kiyori`，在 Android 15+ 和较低支持版本测音乐→全屏→小窗→听视频→返回，含锁屏、系统媒体键、来电、短提示、有线和蓝牙断开 | 同一原生会话无重叠发声，音乐 Session 仅在对应模式活动，位置、动作与实际暂停一致。拒焦、LOSS、TRANSIENT、DUCK、noisy 后无越权续播，结束无残留焦点 |
| V13-03 | L173 | 补·机，未见类 `*AudioPlayFocusPolicyTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*AudioPlayFocusPolicyTest" --no-daemon`，配合 `adb shell dumpsys power` 与 `adb shell dumpsys audio` 检查有声书拒焦、临时失焦后手停或拔线、缓冲中暂停 | 锁和焦点回到操作前基线，人工中断后 GAIN 不恢复，临时恢复仅一次，保留忽略设置 |
| V13-04 | L174 | 补·机，未见类 `*TtsInterruptionPolicyTest`、`*TtsPreviewRouteTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*QueuedTtsPlaybackTest" --tests "*TtsInterruptionPolicyTest" --tests "*TtsPreviewRouteTest" --no-daemon`，再用 `adb shell dumpsys audio` 测两种 usage、两种试听、插拔与通话切换 | 通信配置可用或明确报错；被系统终止的请求结算一次，后续显式播放可用，无断线外放、重复合成或跨代误停 |
| V13-05 | L175 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*SpeechInteractionManagerTest" --no-daemon`，配合 `adb shell dumpsys audio` 交叉跑网页手势播放、网页阅读、主动录音、半双工播报、被动唤醒、附件与静音背景 | 分别记录 WebView 和系统语音服务是否申请焦点，采集退出恢复原路由，失效识别帧不提交，静音背景不抢占，未将网页自动暂停当作通过前提 |
| V13-06 | L176 | 补·机，未见类 `*BrowserHapticPolicyTest`、`*ReaderFeedbackPolicyTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*BrowserHapticPolicyTest" --tests "*ReaderFeedbackPolicyTest" --tests "*KiyoriReaderChromeTest" --no-daemon`，在已同步配置下选文、长按两浮标、切书与返回 | 主应用和阅读禁用均零调用，局部关闭优先，主动开启仅一次，操作和选择语义保持 |
| V13-07 | L177 | 补·放，未见类 `*WaveMotionPolicyTest`、`*SystemMotionPolicyTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriMotionTest" --tests "*WaveMotionPolicyTest" --tests "*SystemMotionPolicyTest" --no-daemon` | 四组配置满足逻辑或，重订阅不累积，不能把真实音量或播放时钟当成装饰循环关闭 |
| V13-08 | L178 | 场·机·测 | `adb shell settings get global animator_duration_scale`，经设置界面在当前窗口切换并恢复原值，配合 `adb shell dumpsys gfxinfo com.kiyori framestats` 在 60/120 Hz 观察主应用、阅读、生成和工坊 | 无需重建即切换；禁用时波形装饰、导航位移与加载点循环消失，恢复无双重循环。按进程分取跟踪，帧统计单独不能证明偏好生效 |
| V13-09 | L179 | 现·包·机 | 输入齐备后 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，配合 `adb shell dumpsys package com.kiyori` 对照现有验证设备、生成适配来源与组件 | 构建与实包组件、版本、进程和非导出边界独立核对，阅读无反向依赖，独立壳无宿主混入。不能代替 V13-02 至 V13-08 的现场证据 |

<a id="q14"></a>

#### 14 Compose 重组热点、状态稳定性与列表虚拟化深度审计（增量深挖）

[原篇 14](../reports/14_compose_recomposition_and_stability.md) · 第 7 章 628–636 行，第 8 章 637–651 行 · 9 项 · [回目录](#matrix)

**S4→S5 · R48 条款 02、03**　按本篇原 F 序对应 G105、G106、G107、G108、G109、G110、G111、G112。Compose 列表，14 对比同数换序、稳定键和参考求值。旧组误选、重复身份或等价性丢失拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V14-01 | L643 | 拟·测 | 在临时验证分支按模块配置 Compose Compiler 的 reportsDestination 与 metricsDestination，再运行 `.\gradlew.bat :app:compileDebugKotlin :reader:compileDebugKotlin --rerun-tasks` | 归档 ChatArea、UnifiedMarkdownCanvas、BookshelfScreen、StudioTimelineView 的参数与跳过报告。核实 Strong Skipping、Lambda 缓存和豁免，不能用静态计数替代。 |
| V14-02 | L644 | 补·放，未见类 `io.legado.app.ui.main.bookshelf.ShelfProjectionTest` | `.\gradlew.bat :reader:testDebugUnitTest --tests "io.legado.app.ui.main.bookshelf.ShelfProjectionTest"`，同一组合中空组到加载、等数换序、搜索切换、编辑勾选 | 当前组、菜单、计数、独立网格回顶与 owner 同步。私密组、拖动和退出不回退。 |
| V14-03 | L645 | 补·放·测，未见类 `com.kiyori.ui.common.markdown.MarkdownLayoutInputTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.ui.common.markdown.MarkdownLayoutInputTest"`，1/100/1000 个列表节点，固定正则与逐次构造对照 | 有序及无序前缀、空白和非匹配输出完全相同。同 stableId、等长替换、同宽字体缩放或主题变更时实际布局和语义同步。 |
| V14-04 | L646 | 补·放·测，未见类 `com.kiyori.feature.toolbox.screens.ffmpegtoolbox.studio.ui.TimelineSnapProjectionTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.toolbox.screens.ffmpegtoolbox.studio.ui.TimelineSnapProjectionTest"`，10/1000/10000 边，连续 600 个播放头位置 | 线性参考与新搜索逐点相等，覆盖平距、4/5 ms 排除边界、关闭、变速、总长、fps。预热建表后仅移动播放头新增静态排序 0 次。 |
| V14-05 | L647 | 补·放·机，未见类 `com.kiyori.feature.toolbox.screens.questionbank.ui.OutlineProjectionTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.toolbox.screens.questionbank.ui.OutlineProjectionTest"`，0/1/6/7/6000 题，混合题型 | 展平后顺序与 occurrenceId 一致，无丢题重题。设备首屏仅挂载视口和预取所需行，错题删除与跳题正确。 |
| V14-06 | L648 | 补·放，未见类 `com.kiyori.feature.floating.ui.fullscreen.components.FloatingMessageKeyTest`、`com.kiyori.feature.chat.components.LocatorEntryProjectionTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.floating.ui.fullscreen.components.FloatingMessageKeyTest" --tests "com.kiyori.feature.chat.components.LocatorEntryProjectionTest"`，100/10000 消息 | 同戳、隐藏、倒序头插、收藏切换、搜索结果换代和补页时唯一且可保存。无法保证来源身份的集合保持待审。 |
| V14-07 | L649 | 补·放，未见类 `com.kiyori.feature.files.components.TransferProjectionTest`、`com.kiyori.feature.settings.components.ModelPickerProjectionTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.files.components.TransferProjectionTest" --tests "com.kiyori.feature.settings.components.ModelPickerProjectionTest"`，100/10000 传输项和模型 | 结束统计、暂存残留、UNKNOWN、停止提示一致，索引列表分配为 0。未开启仅选中时单次勾选不应重筛全部模型。 |
| V14-08 | L650 | 拟·放 | H 完成后 `& $py -B ci/script/test_compose_render_contracts.py` | 对动态序号、静态槽、位置键、网格 span、同名函数、包装、含注释的多行调用与空键捕获逐例比较预期，复核误报再接 CI。 |
| V14-09 | L651 | 场·机·测 | 真机每组动作建议 10 次。主进程 `adb shell dumpsys gfxinfo com.kiyori reset`，回放后 `adb shell dumpsys gfxinfo com.kiyori framestats`。另用 `adb shell perfetto -o /data/misc/perfetto-traces/compose14.pftrace -t 20s sched freq gfx view wm am` 分进程对照，配合 Layout Inspector 和分配采样 | 分开记录主进程、:reader。复测流式 Markdown、悬浮消息、文件、页签隐私切换、书架、翻页、时间轴、题号和设置。对照 P50/P95 帧时、慢帧、重组/跳过与分配。无旧内容、无重复键、无误触、无额外提交，关键路径无可重复退化，收益超出同版噪声后才报告。 |

<a id="q15"></a>

#### 15 Compose 后台 Flow 采集泄漏（collectAsState → collectAsStateWithLifecycle）审计

[原篇 15](../reports/15_compose_lifecycle_flow_collection.md) · 第 7 章 149–154 行，第 8 章 155–168 行 · 8 项 · [回目录](#matrix)

**S3→S4 · R48 条款 02、04**　按本篇原 F 序对应 G113、G114、G115、G116、G117、G118。订阅和租约，15 分可见、STARTED、悬浮与销毁。隐藏仍耗资源或误停活跃播放拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V15-01 | L161 | 拟·放 | `& $py -B -m unittest ci.test.test_compose_flow_lifecycle`，回放静态规则夹具 | 泛型和增量命中正确，字符串、生成重复输入不报警，窗口无释放证据须复核 |
| V15-02 | L162 | 拟·放，未见类 `*AuditPresentationLeaseTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*AuditPresentationLeaseTest" --tests "*ChatServiceErrorProjectionTest" --tests "*ConversationAuditRepositorySearchTest"` | F15-01、02 双宿主租约和队列时序通过，错误可见，停订后恢复无漏页、重复页和旧会话告警 |
| V15-03 | L163 | 补·放，未见类 `*EmojiPresentationTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*EmojiPresentationTest"`，切换角色、关闭设置、返回选择器 | F15-03 不向旧目标写入，隐藏后纯展示订阅最终归零，失败显式呈现 |
| V15-04 | L164 | 现·包 | `./gradlew.bat :app:dependencyInsight --configuration debugCompileClasspath --dependency lifecycle-runtime-compose`，再串行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 核实解析版本、各宿主编译及 Debug 产物。`apps/android/build.gradle.kts:1589` 仅直接说明 runtime-ktx，不臆测完整依赖图 |
| V15-05 | L165 | 场·机 | `adb shell input keyevent KEYCODE_HOME` 与 `adb shell dumpsys activity activities`，分别测试主聊天提示中途切根页、详情后台新增记录、市场相邻页及分屏 | 区分同 STARTED、低于 STARTED 和返回。隐藏不确认提示，重新可见仅推进一次。停止后详情不重查，恢复补齐。F15-04 完全离屏收集退出，安装继续且切回不重复加载 |
| V15-06 | L166 | 场·机 | `adb shell dumpsys activity services com.kiyori`，测试悬浮聊天 GONE、显示、销毁，播放小窗、监控记录与设备授权等待 | 活动窗口独立运行，销毁后其组合与订阅释放，录制和授权按各自租约结束，MAIN 与 FLOATING 互不确认 |
| V15-07 | L167 | 场·机 | `adb shell input keyevent KEYCODE_HOME`，工坊 STATS、阅读音频下载面板分别保留后退出前台，再从最近任务恢复 | F15-05 两条统计观察停止，恢复为最新值且不新增健康请求。F15-06 下载继续，停止期不因完成章重查展示列表，恢复一次对齐，书架首帧排序不跳 |
| V15-08 | L168 | 场·机·测 | `adb shell perfetto -o /data/misc/perfetto-traces/kiyori15.pftrace -t 30s sched freq idle am wm gfx view`，搭配测试版匿名订阅与 DAO 计数，对照同输入前台、隐藏、恢复各至少三轮 | 分别报告订阅峰值、末退出时刻、查询次数、CPU 调度与恢复首帧。仅调度轨迹不能推出耗电量，节电结论需相同设备和亮度下独立功耗采样 |

<a id="q16"></a>

#### 16 结构化并发、CancellationException 吞噬与裸 Scope 清债

[原篇 16](../reports/16_structured_concurrency_and_cancellation.md) · 第 7 章 156–162 行，第 8 章 163–175 行 · 7 项 · [回目录](#matrix)

**S3→S3 · R48 条款 02、03、04**　按本篇原 F 序对应 G119、G120、G121、G122、G123、G124。协程退出，16 对照父取消与局部超时。吞取消、旧代写回、读端退出前释放拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V16-01 | L169 | 拟·放，未见类 `*RecordingShutdownTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*RecordingShutdownTest" --tests "*SpeechInteractionManagerTest"`，阻塞读、VAD、手动停止、取消上传交错 | F16-01 每代只关闭一次，写端退出前不关闭流，取消不置 ERROR、不发新音频，超时仍有清理者。 |
| V16-02 | L170 | 补·放，未见类 `*AntigravityChannelHandoffTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*AntigravityChannelHandoffTest" --tests "*AntigravityBindingTest"`，同调度器及跨调度器分别取消 | F16-03 本地超时与父取消分开，获准后未交接的通道、描述符、绑定和 relay 均有一次清理，已移交或新代连接不被误关。 |
| V16-03 | L171 | 拟·放，未见类 `*SearchScopeOrderTest`、`*DispatchersMonitorTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*SearchScopeOrderTest" --tests "*DispatchersMonitorTest"`，按 `libraries/reader/app/build.gradle.kts:145–147` 的显式过滤路径核对两类均被选中 | F16-04 快速 A→B、退出再建后最终 B，临时范围不落盘。F16-05 单探针失败其他两路继续，父取消全部退出，连续超时每路至多一个在途。 |
| V16-04 | L172 | 补·放，未见类 `*PreviewCancellationTest` | `& $py -B -m unittest discover -s tools/webtoapp -p test_integration.py`，随后 `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*PreviewCancellationTest"` | F16-02/06 来源和替换次数正确。取消、无回包、旧停止晚于新启动均不残留 pending，不误停新代。窗口退出后无迟到清标志或旧表面投递。 |
| V16-05 | L173 | 拟·放 | `& $py -B -m unittest ci.test.test_coroutine_ownership`，加入同步解析、同变量重抛、嵌套超时、已提交收尾和变量 Job 夹具 | 16-F 能区分确定违规、需复核及受保护路径。被取消的普通返回、缺失清理及 GlobalScope 样例被定位，兼容层不被改写。 |
| V16-06 | L174 | 现·包·机·限 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后在授权设备使用受控录音和同签名配套服务，`adb shell dumpsys audio`、`adb shell dumpsys activity services com.kiyori` | F16-01/03 在读阻塞、转写中断和冷启动取消下，录音资源最终释放，无残留租约，新轮可独立工作。结合测试版脱敏计数核验，单看 dumpsys 不判通过。 |
| V16-07 | L175 | 场·机 | 设备交错打开两个受控工坊预览、重复 Back 与配置重建，执行 `adb shell input keyevent KEYCODE_BACK`、`adb shell dumpsys activity activities` | F16-02/06 旧代延时、迟到回包、无端口关闭不影响当前预览，窗口释放后关联任务归零。单独验证原壳模板不依赖宿主。 |

<a id="q17"></a>

#### 17 主线程 I/O、runBlocking、锁竞争与 ANR 风险全仓审计（增量深挖）

[原篇 17](../reports/17_main_thread_io_runblocking_and_anr.md) · 第 7 章 269–275 行，第 8 章 276–291 行 · 10 项 · [回目录](#matrix)

**S3→S5 · R48 条款 02、03、04、05**　按本篇原 F 序对应 G125、G126、G127、G128、G129、G130、G131、G132、G133、G134。主线程和锁，17 静态查阻塞调用链，再按 PID 检轨迹。慢目的端阻塞首帧、主线程等池锁拒绝。

共用条件（原 L278）　以下均未执行。建议在输入齐备、获准的开发机和隔离设备上串行进行。设备项用相同系统、编译状态、温度和脱敏夹具，基线与候选冷、热分组交替各至少 20 次，报中位、p95、最大值、超时及失败数。策略采集与 Perfetto 分轮，不能将预算数字当成现场 ANR 阈值。Perfetto 在另一个终端触发对应操作，迹线仅留授权目录。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V17-01 | L282 | 现·包·机·测 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，随后 `adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori`，分别拉起目标进程 | APK 身份正确，各目标进程测试夹具能捕获已知主线程读写，后台对照无错报，受保护入口不变 |
| V17-02 | L283 | 补·机·测 | `./gradlew.bat :app:testDebugUnitTest --tests "*DocumentOfficeEngineTest"`，再用 `adb shell perfetto -o /data/misc/perfetto-traces/print17 -t 30s sched gfx view binder_driver` 覆盖长文本、大 PDF、Office、慢目的端和中途切文档 | 主线程无同步渲染或复制，修订变化失败可见，每轮回调一次，FD 释放且 JNI 结束后才关闭引擎 |
| V17-03 | L284 | 场·机·测 | `adb shell perfetto -o /data/misc/perfetto-traces/nav17 -t 30s sched view binder_driver`，本地插件夹具覆盖队列积压、反向控制、四种决策和销毁 | 导航无同步等队列，合同结果一致，过期回调零发布、零重复导航，未迁移插件单列阻断 |
| V17-04 | L285 | 场·机·测 | `adb shell perfetto -o /data/misc/perfetto-traces/voice17 -t 30s sched am binder_driver`，切换多角色、无书媒体键、慢 DAO、服务未 Idle | 主线程无同步 DAO、Binder 配置等待；书与角色代际正确，位置、暂停、广播完成和单路播放保持 |
| V17-05 | L286 | 场·机·测 | `adb shell perfetto -o /data/misc/perfetto-traces/import17 -t 30s sched view binder_driver`，七页各测短读、未知长度、空流、慢流、取消、连续选择 | 全读不在主线程，部分输入不提交，失败可见，旧选择零覆盖，正常格式逐项一致 |
| V17-06 | L287 | 拟·机·测，未见类 `*AttachmentPreviewDispatchTest` | G 落地后 `./gradlew.bat :app:testDebugUnitTest --tests "*AttachmentPreviewDispatchTest"`，`adb shell perfetto -o /data/misc/perfetto-traces/pool17 -t 30s sched gfx view dalvik`。分别打开音视频附件，覆盖热命中、移除内存保留磁盘、慢盘、超预算和快速切换 | 主线程不等池锁、不读 .b64、不更新时间戳或执行 Base64 解码，预算与错误语义保留，旧请求不覆盖下一附件 |
| V17-07 | L288 | 补·机·测 | `./gradlew.bat :reader:testDebugUnitTest`，另用 `adb shell perfetto -o /data/misc/perfetto-traces/restart17 -t 20s sched am view`，隔离夹具模拟排队、写失败、超时和看门狗 | 主线程不轮询，常规重启仅确认后一次，失败可重试且不误报，原异常处置守卫仍有效 |
| V17-08 | L289 | 场·机·测 | `adb shell perfetto -o /data/misc/perfetto-traces/widget17 -t 20s sched am binder_driver`，配置双击、提交失败、快速销毁与删除 | 成功确认只在 commit 后，失效 ID 不复活，主线程无同步提交或 updateAll 等待 |
| V17-09 | L290 | 场·机·测 | `adb shell perfetto -o /data/misc/perfetto-traces/ui17 -t 30s sched gfx view dalvik binder_driver`，分轮测代理预热竞争与审计列表展开 | 无主线程等构造锁或解密，代理事实一致。单独报告行投影 p95，若无实际收益保留原实现，搜索与展开结果一致 |
| V17-10 | L291 | 补·机·测·限，未见类 `*StudioEditorInputTest` | K 接线后 `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*StudioEditorInputTest"`，再 `./gradlew.bat :app:assembleRelease --no-daemon`。检查生成 CreateHtmlAppScreen 的四个编辑分支，测试慢读、二进制样本、超限、文件消失及连续点击 | 元数据、采样与正文读取不在主线程，读取失败不打开可覆盖原文的空编辑器，旧选择不覆盖新输入。独立壳无 helper 依赖，Release 无采样行为。缺签名或固定输入保持待验 |

<a id="q18"></a>

#### 18 内存泄漏、BitmapFactory 无界解码与 onTrimMemory 治理

[原篇 18](../reports/18_memory_leaks_bitmaps_and_trim_memory.md) · 第 7 章 257–263 行，第 8 章 264–275 行 · 6 项 · [回目录](#matrix)

**S3→S5 · R48 条款 03、04、07**　按本篇原 F 序对应 G135、G136、G137、G138、G139、G140、G141、G142。内存，18 审源尺寸、分配上限、共享所有权和 trim 转发。无界解码、提前释放仍在用对象拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V18-01 | L270 | 拟·机·测，未见类 `*ReaderBitmapOwnershipTest` | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderBitmapOwnershipTest"`，`adb shell dumpsys meminfo com.kiyori:reader`。测试二次开流、解码抛错、64 个头像、跨书切换及原始 .9 图 | 每个成功打开的流关闭一次。真实缓存总量按实际分配核算且不越预算，重复切书不累积旧书头像，当前页无持续缺图、控制边丢失或回收后绘制 |
| V18-02 | L271 | 拟·机·测，未见类 `*PermissionObserverLifetimeTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*PermissionObserverLifetimeTest"`，`.\gradlew.bat :app:lintDebug`。两个等待者、离场、旋转、Binder 断开、迟到回调，另用设备内存分析器查旧窗引用 | 退订者不再更新 UI 或配置，存活者只收一次，注册失败和销毁后无旧令牌。反复 20 次后无新增旧 Activity 强持有链，基线无新增同类项 |
| V18-03 | L272 | 拟·机·测，未见类 `*ImageDecodeBudgetTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*ImageDecodeBudgetTest"`，`adb shell dumpsys meminfo com.kiyori`。设备覆盖八类 EXIF、12MP 九头像、8192 方图、彩码、OCR、阅读扫码和不可重开 URI | 独占头像源同时至多一张，图库解码按容器且另存原件一致。坏图或超额在分配前明示，方向正确，固定识别样本结果无退化，记录原生及托管堆分配峰值 |
| V18-04 | L273 | 拟·机，未见类 `*JsBitmapLeaseTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*JsBitmapLeaseTest"`。设备补测只读位图全幅 crop，交换释放顺序，编码中取消、重置并销毁 | 同实例两 ID 任一先释放不损坏另一消费者。最后借用结束后只释放一次，计数归零，旧代不可写回，越界及超额不改已有坐标与句柄 |
| V18-05 | L274 | 拟·机·测，未见类 `*MemoryPressurePolicyTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryPressurePolicyTest"`。设备按实际前后台执行 `adb shell am send-trim-memory com.kiyori RUNNING_LOW`、`adb shell am send-trim-memory com.kiyori UI_HIDDEN`、`adb shell am send-trim-memory com.kiyori BACKGROUND` 并比较 `adb shell dumpsys meminfo com.kiyori` | 单测覆盖 5、10、15、20、40、60、80、未知值和低内存事件。设备核对已送达等级，前台业务不断，后台可重建项下降，无重复派发、冷启动新池或磁盘删除。平台拒发时保持待验 |
| V18-06 | L275 | 拟·机·测，未见类 `*EmbeddedTrimDispatchTest` | `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*EmbeddedTrimDispatchTest"`，`adb shell am send-trim-memory com.kiyori:webtoapp BACKGROUND`。比较编辑页、WebView、选择器、独立壳，另以 `adb shell dumpsys meminfo com.kiyori:nightmare` 对照旋转与短暂离场 | 在已初始化进程记录实际委托触发次数，应用级每事件一次，未初始化时零次。选择器、活跃 WebView 和后台生成任务保持原约束，独立壳无宿主依赖，未观察到回调时不可写通过 |

<a id="q19"></a>

#### 19 配置变更、深浅色切换与后台杀进程状态恢复审计

[原篇 19](../reports/19_process_death_and_state_restoration.md) · 第 7 章 173–179 行，第 8 章 180–195 行 · 10 项 · [回目录](#matrix)

**S1→S4 · R48 条款 02、03、06**　按本篇原 F 序对应 G143、G144、G145、G146、G147、G148、G149、G150、G151。恢复，19 分重建、原进程及新 PID 复入。恢复敏感草稿、旧代覆盖、把未换 PID 计为进程死亡拒绝。

共用条件（原 L182）　以下命令均未运行。测试类注明“新增”者需对应工单先落地。后续在补齐本地输入的授权环境串行执行，使用无个人信息的测试数据。设备探针仅限可回收测试任务，切换主题、旋转与折叠后还原环境。后台回收需先让 Activity 停止并完成保存，从最近任务返回，核对原 PID 消失与新 PID 出现。若前台服务使进程仍存活，该次无效，不能用 force-stop 或“不保留活动”冒充系统回收。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V19-01 | L186 | 现·包·机 | 事件基线。`.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后核对 `build/android/app/outputs/apk/debug/app-debug.apk`，`adb shell dumpsys activity activities` 配合测试生命周期计数 | 核对合并 Manifest 与 app、reader、nightmare、webtoapp 各宿主。区分旋转取消与确认、同方向折叠、分屏、应用切色及系统切色。记录进程、窗口是否重建和所在页，四类宿主分别验收 |
| V19-02 | L187 | 拟·放·机，未见类 `*DanmakuInputRestorationTest` | F19-01。`.\gradlew.bat :app:testDebugUnitTest --tests "*DanmakuInputRestorationTest"`（新增） | 两入口输入合成标记，保存后检查可恢复字段中不存在密钥，未提交输入重建后为空，已提交凭据仍由原存储管理 |
| V19-03 | L188 | 拟·机，未见类 `*ThemePickerRequestTest` | F19-02。`.\gradlew.bat :app:testDebugUnitTest --tests "*ThemePickerRequestTest"`（新增），选图及裁剪期间各做一次宿主重建 | AI 普通图与九宫图、全局头像、AI 字体只写原目标一次。取消、重复回调、角色切换和身份缺失均零写入，失败明确 |
| V19-04 | L189 | 拟·机，未见类 `*RouteRestoreContractTest` | F19-03。`.\gradlew.bat :app:testDebugUnitTest --tests "*RouteRestoreContractTest" --tests "*KiyoriShellStateTest" --tests "*KiyoriExternalIntentActivityTest"`（首项新增） | 工作流详情、工具来源、嵌套设置在重建和任务恢复后逐层 Back 正确。新 Intent 不被旧跳转覆盖，过期动态路由不执行，不恢复完整外部参数 |
| V19-05 | L190 | 补·机 | F19-04。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatDraftProtectionTest"` 扩展后，`adb shell pidof com.kiyori`、`adb shell input keyevent KEYCODE_HOME`，待停止后 `adb shell am kill com.kiyori`，任务返回再查 PID | 两对话分别输入并切换，已确认检查点仅恢复至原对话，明确记录未落盘窗口。迟到保存、已发送、主动删除及跨身份不复活，未知提交无重发 |
| V19-06 | L191 | 拟·机，未见类 `*NodeEditRestorationTest` | F19-05。`.\gradlew.bat :app:testDebugUnitTest --tests "*NodeEditRestorationTest"`（新增），按 V19-05 回收 | 新增和编辑分别在未确认、已取消、底层节点已变更时恢复。允许保留的值与正确节点匹配，敏感参数要求重填，未确认零提交零执行 |
| V19-07 | L192 | 拟·机·测，未见类 `*MemoryEditRestoreTest`、`*PhotoDraftBudgetTest` | F19-06。`.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryEditRestoreTest" --tests "*PhotoDraftBudgetTest"`（均新增），设备按 V19-01、05 复测 | 分别输入 0、4 千、5 万、20 万码元与多标签、连续多页，记录各 Activity 的 Parcel 增量、总量、恢复耗时与异常。保存包不随正文线性增长，原文无截断，失效引用不串记录，超评审线有分解 |
| V19-08 | L193 | 补·机 | F19-07。`.\gradlew.bat :app:testDebugUnitTest --tests "*FileManagerSessionStoreTest"` 扩展后，在 Shell 单窗及阅读文件窗并存时重建 | 双栏使用不同目录、排序与过滤，检查锚点和活动窗格。仅配置交接不清 Store，真实退出最后一窗只清一次。回收后不套用其他目录的位置，不恢复过期授权 |
| V19-09 | L194 | 拟·机，未见类 `*HistoryFilterRestoreTest` | F19-08。`.\gradlew.bat :app:testDebugUnitTest --tests "*HistoryFilterRestoreTest"`（新增） | 选择非默认引擎并深滚，交叉测试慢查询、删除锚点、重建及进程回收。仅条件和记录均匹配时定位，不误复用索引或保存原始词 |
| V19-10 | L195 | 拟·机，未见类 `*WorkbenchSearchRestoreTest` | F19-09。`.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*WorkbenchSearchRestoreTest"`（新增），`adb shell pidof com.kiyori:webtoapp` 对照任务恢复 | 复核生成的 MainViewModel、Manifest 和本地页面。新旧 VM 分别验搜索开合与查询一致性，分类记忆开关各测一次，并覆盖已删除分类。独立模板无宿主改动 |

<a id="q20"></a>

#### 20 后台功耗、WakeLock/前台服务（Android 14–16）与动态广播合规

[原篇 20](../reports/20_battery_wakelock_fgs_and_broadcast_compliance.md) · 第 7 章 229–237 行，第 8 章 238–253 行 · 9 项 · [回目录](#matrix)

**S3→S3 · R48 条款 02、04、10**　按本篇原 F 序对应 G152、G153、G154、G155、G156、G157、G158、G159、G160。前台服务和广播，20 逐变体核类型、权限、时限及注册差。拒绝后持锁、旧 finally 撤新回合拒绝。

共用条件（原 L240）　以下均未执行。未来在获准、依赖齐全的开发环境串行执行，设备使用隔离测试数据。命令为入口，验收需配合所列动作。只保存脱敏计数、包哈希、设备 API/target、前后台区间和时间线。若无现场保留原状态。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V20-01 | L244 | 现·包 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk`，对独立壳和导出样本各执行 `apkanalyzer manifest print <apk>` | 逐组件核实 33 项输入及依赖增量、权限来源、真实 target、进程、subtype 和两种精确权限适用范围，单列合并差异 |
| V20-02 | L245 | 拟·机，未见类 `*ForegroundAdmissionContractTest` | G 落地后 `.\gradlew.bat :app:testDebugUnitTest --tests "*ForegroundAdmissionContractTest" --no-daemon`，API 34/35/36 从可见界面、切后台、撤录音或投屏授权重复，`adb shell dumpsys activity services com.kiyori` | F20-03/04 拒绝后新录音或投屏调用为零，授权成功路径仍可用，旧结果不影响新请求，正常音乐、VPN、悬浮和记录可启停 |
| V20-03 | L246 | 场·机·限 | API 35/36 专用设备先 `adb shell device_config get activity_manager data_sync_fgs_timeout_duration`，获准后 按原行执行专用机受控超时实验并保证还原，分进程重叠与串行运行受控 D 后退后台，再 `adb shell dumpsys activity services com.kiyori` | F20-01/02/03 与既有 D 全部及时退出、无超时崩溃、无自动重启规避。分别核验配额耗尽再启和用户回前台重置；缩时仅验证回调。结束立即 put 回原值，原为 null 才 `adb shell device_config delete activity_manager data_sync_fgs_timeout_duration` |
| V20-04 | L247 | 场·机 | `adb shell dumpsys activity services com.kiyori`，在隔离构建用假发端拒绝、空 Intent 重建、显式停止及 TTS 原配置切换，核对引擎状态 | F20-01 只按已确认配置恢复，拒绝可见，未确认时无新监听，关闭后无残留，不记录凭据 |
| V20-05 | L248 | 拟·机，未见类 `*ForegroundLeaseContractTest` | G 后 `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*ForegroundLeaseContractTest" --no-daemon`，回合交错和并发构建期间 `adb shell dumpsys power` | F20-02/06 旧 finally 不解新锁，最后一项完成解除前台与锁；拒绝不假报，正常长构建和切换窗口不中断 |
| V20-06 | L249 | 场·机 | `adb shell dumpsys alarm`、`adb shell dumpsys deviceidle`，宿主和独立壳分别测试精确许可有无、快速编辑、重启、移任务后通知停止、提升拒绝、自然 Doze | F20-05 显式停止后重启项和续期归零，迟到事件不复活，拒绝无循环唤醒。合法活动可持续，近似投递不当精确验收 |
| V20-07 | L250 | 场·机 | `adb shell dumpsys activity broadcasts`，API 32/33/34/36 各重复 20 次界面进出、蓝牙扫描取消与权限撤销，另验系统下载、时钟、电量、代理、跨进程外观 | F20-07/09 注册回基线，常驻单例每进程最多一份，允许的真实发送者可达，私有命令保持包内。拒绝或无硬件单列 |
| V20-08 | L251 | 拟·机，未见类 `*ServiceCleanupContractTest` | G 后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ServiceCleanupContractTest" --no-daemon`，故障注入和长任务前后 `adb shell dumpsys batterystats com.kiyori`、`adb shell dumpsys power` | F20-08/09 通知异常、取消、注册异常收尾正确；阅读、音乐、生成、聊天分别记录锁时长和停止后差值。Shower 另按显示屏验证销毁，不能以 UID 统计代替逐锁核验 |
| V20-09 | L252 | 场·机 | API 34–36 前后台对照 `adb shell dumpsys jobscheduler com.kiyori` 与 `adb shell dumpsys activity services com.kiyori`，正常重启后复查工作流和浏览器下载 | 用户发起 Job 与普通工作分别归类，核实 Android 16 配额和被拒状态，34+ 下载不误走旧开机服务，开机无新受限类型，记录未复现与无法覆盖的分支 |

<a id="q21"></a>

#### 21 Room 数据库（`:app`/`:reader`/`:webtoapp`）索引、查询与全链迁移审计

[原篇 21](../reports/21_room_schema_indices_and_migrations.md) · 第 7 章 198–206 行，第 8 章 207–220 行 · 8 项 · [回目录](#matrix)

**S2→S5 · R48 条款 04、06**　按本篇原 F 序对应 G161、G162、G163、G164、G165、G166、G167、G168。数据库，21 对实际注册建图并逐起点比较数据。缺边、空数组、跳边丢子表、无稳定收益加索引拒绝。

共用条件（原 L209）　仅供后续具备合同工具链和本地固定输入的开发机串行执行。新测试名对应第 5 节，尚未创建。先核资产、runner 和任务可用性，设备测试使用隔离测试库。命令从产品根目录运行。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V21-01 | L213 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests '*AgentProjectTest*'` | v30 多项目、多聊天、无路径和重复路径，FK ON/OFF 在事务前设置并回读，30→31 合法关联键对双向差集均空，删项目不删聊天。记录正式升级连接实际开关另由 V21-02 取证 |
| V21-02 | L214 | 拟·机 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest"` | 36 单边、36 个历史起点直达 37、新建与同版重开、逐起点副本探针，按 2.3 比结构和数据；恢复器额外验证未来版、坏元数据、孤儿拒绝。缺可信旧样本的格子单列待补，禁止记通过 |
| V21-03 | L215 | 补·机 | `.\gradlew.bat :reader:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=io.legado.app.MigrationTest"` | 10–132 各起点、133 重开，重点 15/16/17、50、82、98、99、102、123 两套、124、127。1–9 与未知高版本在副本证明不丢数据，不支持时显式失败、原文件未替换 |
| V21-04 | L216 | 拟·放，未见类 `*ChapterReplaceTransactionTest*` | `.\gradlew.bat :reader:testDebugUnitTest --tests '*ChapterReplaceTransactionTest*'` | 本地、远端、导出及阅读刷新，在删除后、插入中、更新前注入异常，重开仍读旧全集。成功后仅新目录、进度代际正确，无提前通知 |
| V21-05 | L217 | 拟·放，未见类 `*CategoryTransactionTest*` | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest --tests '*CategoryTransactionTest*'` | 检查生成 builder 及源锁。解绑后故障两表同退，成功只删分类、项目仍在，发布身份、排序、统计不变。测试库内覆盖 8–46 可取样本与 10/11 跳边，45→47 保留项目和统计子行，1–7、降级只拒绝；缺早期夹具单列 |
| V21-06 | L218 | 拟·放，未见类 `*BranchReadBudgetTest*` | `.\gradlew.bat :app:testDebugUnitTest --tests '*BranchReadBudgetTest*' --tests '*ChatContentDaoBatchTest*'` | 0/1/1000 事件、共享与缺失载荷、截断、取消和锁定后代。读取元数据次数随窗口数增长，事件顺序、父链、审计校验和锁定拒绝行为一致 |
| V21-07 | L219 | 拟·放，未见类 `*ShelfChapterCountsTest*` | `.\gradlew.bat :reader:testDebugUnitTest --tests '*ShelfChapterCountsTest*'` | 0/1/999/1000 本、无缓存、全卷和并发取消。逐书值相同，每批至多一次取书和一次聚合，过期结果不发布 |
| V21-08 | L220 | 拟·机·测，未见类 `*WebRoomQueryPlanTest*` | `.\gradlew.bat :app:connectedDebugAndroidTest`、`.\gradlew.bat :reader:connectedDebugAndroidTest`、`.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*WebRoomQueryPlanTest*"`，按此序分三次 | 计划套件分别以 1 千、10 万行及倾斜会话执行 EXPLAIN QUERY PLAN，比较原始与候选、首屏/续页和高频写。宿主 JVM 结果另用设备复核，记录 p50/p95、库及 WAL 增量。行集或约定顺序改变、读收益不稳定或写回归未经评审则不新增索引 |

<a id="q22"></a>

#### 22 ObjectBox（记忆/向量）与题库双 SQLite 引擎性能与并发审计

[原篇 22](../reports/22_objectbox_and_questionbank_sqlite_audit.md) · 第 7 章 129–135 行，第 8 章 136–150 行 · 9 项 · [回目录](#matrix)

**S2→S5 · R48 条款 02、06**　按本篇原 F 序对应 G169、G170、G171、G172、G173、G174、G175、G176、G177。向量与双库，22 校空间、配置代、UID、成对替换及 FTS。等量错位报 ready、未确认即覆盖拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V22-01 | L142 | 补·放 | F22-01，`./gradlew.bat :app:testDebugUnitTest --tests "*MemoryRepositoryCompatibilityTest"` | 暂停检索、归档或编辑、释放嵌入响应，覆盖建路径及清路径。重开后新事实与时间戳保留，删除后不复活 |
| V22-02 | L143 | 补·放 | F22-02，`./gradlew.bat :app:testDebugUnitTest --tests "*MemoryRepositoryHardeningTest"` | 同维 A→B、不同空间同 ID、配置未改三组。跨模型不参与余弦，原配置排序不变，冲突可见 |
| V22-03 | L144 | 补·放 | F22-03，`./gradlew.bat :app:testDebugUnitTest --tests "*ObjectBoxModelIdentityTest" --tests "*MemoryObjectBoxCompatibilityTest" --tests "*MemoryRepositoryCompatibilityTest"` | 历史 UID 和关系保留。成功恢复须重启，回滚完整后可重新取同空间新句柄，旧订阅失效，已删除空间无重开 |
| V22-04 | L145 | 补·放·机 | F22-04，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"`；隔离设备在预置断点 `adb shell am force-stop com.kiyori` 后手动冷启 | 两次改名、重开、落标记前后分别退出，另在可还原的测试环境模拟断电。连续两次启动只能得到完整旧代、已提交新代或保留原件的明确阻断，禁止误开空库 |
| V22-05 | L146 | 补·放 | F22-05，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 两种改名在每个提交边界注入故障，两次恢复后路径匹配且不重复改写，第三值冲突被阻断，历史题面和笔记未变 |
| V22-06 | L147 | 补·放 | F22-06，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 延迟取消清理和最后 sync，屏障返回后旧写者发布、删除次数均为 0，超时不进入替换，回滚后新代可读 |
| V22-07 | L148 | 补·放·机 | F22-07，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 两种 FTS 能力设备及 JDBC 分开验。等量错位、游标前缺洞均不得 ready，暂停重开不自启，续建和 ATTACH 后逐题核对通过 |
| V22-08 | L149 | 补·机·测 | F22-08，`./gradlew.bat :app:testDebugUnitTest --tests "*MemoryRepositoryHardeningTest" --tests "*QuestionBankCoreAndToolsTest"`；设备采集 `adb shell dumpsys meminfo com.kiyori` | 固定设备和模型，1 万、5 万、10 万条，冷暖各 5 轮，每轮至少 30 次查询并发写入。对照结果 ID 与顺序、暂停响应、P95 锁等待、堆峰值和清单累计字节。无 OOM、结果一致、峰值及 P95 不高于同机基线，超预算显式拒绝。瞬时峰值另用分配跟踪核对 |
| V22-09 | L150 | 补·放 | F22-09，`./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"` | 逐点注入打开后初始化、语句编译、取行、DETACH 和最后刷盘异常。未移交资源余额为 0，失败连接隔离，下一次可正常附加，已提交写入不重复 |

<a id="q23"></a>

#### 23 备份/恢复协议、崩溃自愈与敏感凭据隔离复审

[原篇 23](../reports/23_backup_restore_recovery_and_cred_isolation.md) · 第 7 章 156–162 行，第 8 章 163–175 行 · 7 项 · [回目录](#matrix)

**S2→S2 · R48 条款 03、06、07**　按本篇原 F 序对应 G178、G179、G180、G181、G182、G183、G184。备份恢复，23 在各阶段注入中断。携带设备凭据、活跃写者未静默、半代成功拒绝。

共用条件（原 L165）　以下全为后续建议。在授权开发环境、受保护输入齐全、仅含合成资料的隔离测试设备上串行执行。新增测试名以第 5 节工单实现为前提。设备项共用 23-H 的 BackupRestoreContractTest，采用 AndroidJUnitRunner 的方法筛选。仅保留类别、计数、状态和通过与否，不记录值、文件正文、账号或用户日志。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V23-01 | L169 | 补·放，未见类 `*BackupEntryPolicyTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*BackupEntryPolicyTest" --tests "*BackupCompatibilityAndAtomicityTest" --tests "*RoomDatabaseBackupPreferencesTest"` | 三组系统规则同步，旧 GitHub、旧 HTTP、天气偏好、同步密文、恢复目录在默认包和模型包均不迁移。显式模型选择只改变约定的模型配置，普通资料与历史合法包名保留 |
| V23-02 | L170 | 拟·机 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.backup.BackupRestoreContractTest#systemTransfer"` | API 30 与 31 以上隔离设备，在批准的测试传输环境分别核对旧版、云及设备迁移。测试前后由 owner 返回合成标记是否存在。普通对照能恢复，设备档、环境变量及原子伴随件不迁移。缺实际传输环境时只记声明核验，继续待验 |
| V23-03 | L171 | 补·放，未见类 `*RestoreCommitProtocolTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*RestoreCommitProtocolTest" --tests "*Round2AuditVerificationTest" --tests "*Round3AuditVerificationTest"` | 覆盖 preparing 到 committed 及 needs_recovery，原件完好副本损坏时零覆盖，证据不足保持锁定。清理失败后二次启动不反向恢复已提交代 |
| V23-04 | L172 | 拟·机 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.backup.BackupRestoreContractTest#restoreGeneration"` | Room 旧版升级至 37 及同版、含主库的原始快照均在正常访问前换代一次。提交后中止、设备存储不可写、再启动不得暴露旧映射。纯资料包及完整回滚不误换代 |
| V23-05 | L173 | 补·放，未见类 `*OwnerMaintenanceTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*OwnerMaintenanceTest" --tests "*AnimeSyncCredentialsTest"` | 番剧、工程、偏好写端纳入排空，租约超时不进入替换，成功后旧驻留任务不能覆盖新代。凭据迁移中止、已退出、旧档残留时不复活旧账号 |
| V23-06 | L174 | 补·放，未见类 `*DomainCaptureTest`、`*RawRestorePlanTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*DomainCaptureTest" --tests "*RawRestorePlanTest"` | 题库忙、关库失败或任一配对成员未确认时不发成功包。空有效计划、未声明域、模型选项冲突、恢复控制文件不会形成写入。兼容旧档和非敏感正常条目有正例 |
| V23-07 | L175 | 拟·机 | `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.backup.BackupRestoreContractTest#roundTrip"` | 以真实 Android SQLite 与现有 ObjectBox 做并发写下定时、手动和原始导出再导入，按 profile、题库目录和练习状态核对合成代次。覆盖空间不足、预算边界、WAL、进程中断和冷启。只允许可重开的一致副本或明确失败且上一代可读。设备断电和厂商传输没有独立现场证据前不关闭对应验收 |

<a id="q24"></a>

#### 24 磁盘缓存、临时产物、回收站与存储膨胀治理审计

[原篇 24](../reports/24_disk_cache_temp_files_and_storage_quota.md) · 第 7 章 1165–1171 行，第 8 章 1172–1185 行 · 8 项 · [回目录](#matrix)

**S2→S5 · R48 条款 02、06、07**　按本篇原 F 序对应 G185、G186、G187、G188、G189、G190、G191。磁盘治理，24 枚举根、租约、旁车、预约和回收。删在用、未知根、失败后超额或撤证据拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V24-01 | L1178 | 拟·放 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.app.ai.shell.KiyoriDataCleanupTest'`；手动清理时并行保持上传、阅读与打包交接。 | 超 5 分钟仍租用文件及未知根不变。失败明确，WebView 不重复统计。 |
| V24-02 | L1179 | 拟·放 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.integration.http.Wave7WebBridgeHardeningTest'`；新建 store 重读正常 .tmp 附件、未完成旁车与删除失败记录。 | 合法附件在期限内可用，孤立旁车精确识别，未删数据计费，枚举失败可重查，64 项及 128 MiB 边界无超收。 |
| V24-03 | L1180 | 拟·放 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.browser.browser.BrowserDownloadCleanupTest'`；叠加旧 tempPath、HLS 和目标名复用场景。 | 失败保留回执与必要授权，重试幂等。成功结果、用户同名文件、可续片及离线包无误删。 |
| V24-04 | L1181 | 拟·放，未见类 `io.legado.app.utils.ACacheQuotaTest` | `.\gradlew.bat :reader:testDebugUnitTest --tests 'io.legado.app.utils.ACacheQuotaTest'`；小额夹具重复覆盖并注入删除失败。 | 步数有界，覆盖按差量，拒绝超额仍保留旧值，重扫后账实相等，不触碰持久规则。 |
| V24-05 | L1182 | 拟·放，未见类 `com.kiyori.platform.logging.ApplicationLogRetentionTest` | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.platform.logging.ApplicationLogRetentionTest' --tests 'com.kiyori.platform.logging.KiyoriPackageLogFilesTest'`；连续崩溃保留及导出。 | 活动段受限，钉住证据单计且不丢，扩展轮转不变，快照顺序可复核，失败可见。 |
| V24-06 | L1183 | 拟·放，未见类 `com.kiyori.platform.storage.TemporaryStorageBudgetTest` | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.platform.storage.TemporaryStorageBudgetTest'`；并行 PCM、WAV、分段合成及分析暂存，模拟写入失败、取消和远端终态未知。 | 分块预约不超额，取消不提前清除在用文件，确认终止后重复回收无新增扣账，未发布失败不丢原件。 |
| V24-07 | L1184 | 拟·放 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.platform.storage.TemporaryDirectoryCleanerTest' --tests 'com.kiyori.runtime.tools.builtin.standard.LocalFileRecycleBinTest'`；首根异常、并发新代、链接及回收记录缺损。 | 次根仍执行，保留 .nomedia 和新代，链接目标与全部手动回收证据不变。 |
| V24-08 | L1185 | 现·包·机·测 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，隔离调试实例以 `adb shell df -k /data /sdcard` 和 `adb shell run-as com.kiyori du -sk cache files no_backup` 记录前后总量；在测试夹具控制的阶段终止并重启写入进程，覆盖低空间、双进程、WebView 与卷离线。 | 分别记录峰值、两轮后残留、未确认数量和受保护文件摘要；仅已授权且确认失去引用的夹具被清，空间不足显式失败，后台恢复完成前零删除。设备不支持 run-as 时保留待验，禁止提权或以构建通过代替。 |

<a id="q25"></a>

#### 25 OkHttpClient 泛滥收口、连接泄漏与网络代理一致性审计

[原篇 25](../reports/25_okhttp_pooling_and_proxy_consistency.md) · 第 7 章 243–249 行，第 8 章 250–262 行 · 7 项 · [回目录](#matrix)

**S1→S5 · R48 条款 03、04**　按本篇原 F 序对应 G192、G193、G194、G195、G196、G197、G198。网络，25 以本地替身核策略、关闭、重定向和撤销。隐式直连、字段跨源继承、旧代重连拒绝。

共用条件（原 L252）　以下均为具备构建输入且另行获准后的建议，当前未执行。拟建测试须先落地并确认实际运行数大于零，命令在源码根按行串行执行，不使用真实账户、订阅或公网服务。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V25-01 | L256 | 拟·放，未见类 `*ServiceRouteAssemblyTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*ServiceRouteAssemblyTest" --tests "*NetworkRouteGuardTest"`，注入路由成功、失败、切代及 PAC 候选 | 计划与题库选择正确模块，账号装配失败无默认客户端发布；旧连接拒绝新请求且既有流不中断。 |
| V25-02 | L257 | 拟·放，未见类 `*ResponseHandoffTest`、`*ProxyClientLifetimeTest` | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ResponseHandoffTest" --tests "*ProxyClientLifetimeTest"`，模拟桥未决、取消、配置轮换 | 未决不发请求，已交付对象归消费者，取消丢失的对象被关闭，缓存受界且普通阅读不被取消。 |
| V25-03 | L258 | 拟·放，未见类 `*RedirectCredentialScopeTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*RedirectCredentialScopeTest" --tests "*BrowserDownloadTransportTest"`，同源、变端口、跨源、降级及多跳回原站 | 非授权原站字段不继承或复活，目标 Cookie 只取获准身份，HEAD、Range、重试和分片保持任务快照。 |
| V25-04 | L259 | 补·放 | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest`，补齐七处失败响应替身测试并核对生成源 | 上游补丁摘要匹配，七处带正文失败、提前返回和读取异常均释放，宿主接桥，独立壳无宿主依赖。 |
| V25-05 | L260 | 拟·放，未见类 `*ToolHttpTransportTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*ToolHttpTransportTest"`，分别在响应头前、阻塞读、交付及文件提交前取消 | 活动 Call 清零，取消后不继续候选、不发布半成品；同配置重复请求减少资源创建，不串代理、Cookie 或取消。 |
| V25-06 | L261 | 现·包·机·放 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，随后在授权隔离设备用本机替身核对六类 WebSocket、阅读桥和下载，`adb shell dumpsys meminfo com.kiyori` 辅助观察 | 握手和重连使用当时预期候选，旧实例不能覆盖新实例，关闭后无残留会话；记录进程、线程及连接计数，内存快照不单独证明回收。 |
| V25-07 | L262 | 拟·放 | 仅 T25-I 复数目录就绪后，`& $py -B -m unittest discover -s ci/tests -p test_okhttp_ownership.py`，对照本表与新增构造、丢失关闭的夹具 | 同一基线还原 77 处，派生、合法例外和注释分类正确；违规差量阻断，输出不含请求内容或认证信息。 |

<a id="q26"></a>

#### 26 静态资产去重、转 WebP 与按需交付深度评估（增量深挖）

[原篇 26](../reports/26_apk_size_assets_native_and_ondemand_audit.md) · 第 7 章 169–174 行，第 8 章 175–187 行 · 7 项 · [回目录](#matrix)

**S2→S5 · R48 条款 04、07**　按本篇原 F 序对应 G199、G200、G201、G202、G203、G204、G205。资产与包体，26 按源、合并、包内外、安装副本分账。缺离线载荷、改授权、按历史空隙记收益拒绝。

共用条件（原 L177）　以下命令仅供后续具备完整固定输入的开发环境串行执行。以产品根目录为工作目录，标准 Debug 与每个单变量候选使用独立干净输出，记录提交、输入摘要、变体、ABI、工具链和签名身份。拟增测试需先随工单落地。本轮均未执行。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V26-01 | L181 | 补·放，未见类 `*SampleDeliveryContractTest*` | F26-01，`./gradlew.bat :webtoapp:testDebugUnitTest --tests "*SampleDeliveryContractTest*" --no-daemon`，以本地夹具注入清单故障、校验失败、中断和并发清理。 | 旧完整代不提前消失，未完成目录不可读，撤回与断网有区别，失败可见，清理不伤在用读者。 |
| V26-02 | L182 | 现·包·机·限 | F26-02，`./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后在隔离测试机以 `adb install -r build/android/app/outputs/apk/debug/app-debug.apk` 做同版本覆盖，预置前端与其他示例完整、局部缺失及编辑过的目录。 | 内容修订能被识别，失败不写完成状态，旧编辑不被删除，离线打开原可用样例，隐藏资产路径完整。 |
| V26-03 | L183 | 补·包 | F26-03，`& $py -B tools/webtoapp/test_integration.py`，再串行 `./gradlew.bat :webtoapp:shell:assembleRelease :app:assembleDebug --no-daemon`，逐一提取三语 Laravel 并核导出模板。 | 源锁仍有三份，展开字节、清单和语言说明与对照一致，壳无宿主及样例目录。计入映射和代码后同口径实包无净收益即撤实验。 |
| V26-04 | L184 | 现·包·机·测 | F26-04，分别执行 `./gradlew.bat :app:assembleDebug --no-daemon` 和 `aapt2 dump resources build/android/app/outputs/apk/debug/app-debug.apk`，核对 10 个资源及 API 26 与较新设备的深浅色、缩放和低内存渲染。 | 逐图授权明确，类型、名称、密度、像素、透明边缘与交互一致，记录解码耗时、峰值和 ZIP 实差。无稳定净改善保留 PNG。 |
| V26-05 | L185 | 拟·机·限，未见类 `*BundledEmojiAssetContractTest*` | F26-05，`./gradlew.bat :app:testDebugUnitTest --tests "*BundledEmojiAssetContractTest*" --no-daemon`、`& $py -B -m unittest ci.test.test_mmd_asset_paths`，再离线恢复旧备份、重置分类、真机装载两类纹理引用。 | 默认项共 53 条且分类不变，旧副本、透明和动画正确，20 个纹理路径及渲染均有效。 |
| V26-06 | L186 | 拟·包·机·限 | F26-06，`& $py -B tools/android/check_android_mode.py build/android/app/outputs/apk/debug/app-debug.apk --show-gaps`，再用 `& $py -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 <受控证书摘要>`，另跑拟增 `& $py -B -m unittest ci.test.test_asset_inventory`。 | 分别交付源码、合并、依赖、内外包和安装副本账目。签名、16 KiB、原生依赖、桌面校验、Office STORE、工具发现及断网首次打开逐项通过。历史空隙不计入新收益。 |
| V26-07 | L187 | 补·包·机·限 | F26-07，`./gradlew.bat :app:testDebugUnitTest --tests "*SherpaSttModelsTest*" --no-daemon`，另在已备齐合法权重的隔离目录分别构建默认及 `./gradlew.bat :app:assembleDebug "-Pkiyori.bundleSherpaSttModel=true" --no-daemon`。 | 七项 141,346,210 B 和校验值一致。默认包不含权重且缺模型提示明确，定制包可离线，导入、恢复、取消和租约不回退，MNN JNI 均在。 |

<a id="q27"></a>

#### 27 全仓 R8/ProGuard Keep 精简与死依赖/传递依赖审计（增量深挖）

[原篇 27](../reports/27_r8_proguard_keep_rules_and_dead_deps.md) · 第 7 章 181–187 行，第 8 章 188–201 行 · 8 项 · [回目录](#matrix)

**S3→S5 · R48 条款 04、05、07**　按本篇原 F 序对应 G206、G207、G208、G209、G210、G211、G212。R8 与依赖，27 核 mapping、真实 DEX、回调与跨版读写。拿普通包验优化映射或缺稳定描述符拒绝。

共用条件（原 L190）　以下八项均未执行。后续仅在获授权且 gitlink、项目 .venv、固定输入和工具链齐备的隔离检出中串行执行。新增测试须先落地。比较同一基线、同一开关、同一 ABI 的前后候选，普通与优化包分开记录。每步检查退出码，不取历史产物补缺。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V27-01 | L194 | 拟·放 | `.\gradlew.bat :buildSrc:test --tests "*NightlyOptimizationTest" --no-daemon`，`& $py -B -m unittest ci.test.test_android_r8 ci.test.test_android_dependency_usage ci.test.test_webtoapp_build_adapter` | 缺省、真、假、非法开关符合合同；映射、回调、重复请求、再生成各正反例通过 |
| V27-02 | L195 | 补·包·限 | `.\gradlew.bat :app:assembleNightly "-Pkiyori.nightly.r8=true" --no-daemon --console=plain`，随后 `& $py -B ci/script/check_android_r8.py --apk build/android/app/outputs/apk/nightly/app-nightly-r8.apk --mapping build/android/app/outputs/mapping/nightly/mapping.txt --apkanalyzer (Get-Command apkanalyzer.bat).Source` | 原有 28+2 项与新增调用契约齐全。记录 APK 摘要、映射 ID、缺类和 Compose 诊断；另按安装合同核签名 |
| V27-03 | L196 | 场·包·机·限 | `apkanalyzer.bat dex code --class com.ai.assistance.operit.core.tools.javascript.QuickJsNativeHostDispatcher build/android/app/outputs/apk/nightly/app-nightly-r8.apk`，对 NodeJniOutputBridge、Pair 和实际回调实现按相应类名复核。授权设备先 `adb devices -l`，再用隔离包和本地样本走脚本、llama、MNN、Node | onCall、onToken、onAudioData、onOutput、Pair 两个 getter 的描述符准确；收到约定输出，停止、取消、重启无异常。仅列设备不算通过 |
| V27-04 | L197 | 补·机·限 | `.\gradlew.bat :webtoapp:testDebugUnitTest :webtoapp:shell:assembleRelease :webtoapp:syncShellTemplate`，再对同签名隔离样本进行普通写入、优化读取、优化写入、普通读取及导出安装 | 第 7 节字段逐项一致，含缺省、嵌套和枚举。模板哈希与生成资产相符、无宿主类型，API23 壳和宿主分开验收 |
| V27-05 | L198 | 现 | `.\gradlew.bat :app:dependencies --configuration nightlyRuntimeClasspath`，再用 `.\gradlew.bat :app:dependencyInsight --configuration nightlyRuntimeClasspath --dependency okhttp`，依次替换为 hnswlib、slf4j、glide、commonmark、bcprov、bcpkix、cronet、coil。各可读模块先用 `.\gradlew.bat :reader:resolvableConfigurations` 的对应模块入口确认配置，再查编译、运行、测试和壳 release 图 | 逐边记录请求、选中原因、变体、引入者和资源。无原件重入、无服务丢失、无跨壳排除或测试变体污染。terminal 只核父图 |
| V27-06 | L199 | 现·包·机 | `.\gradlew.bat :reader:testDebugUnitTest :nightmare:testDebugUnitTest :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest`，`.\gradlew.bat :quickjs:assembleDebug :agent-runtime-contract:assembleDebug :dragonbones:assembleDebug :mnn:assembleDebug :llama:assembleDebug :mmd:assembleDebug :fbx:assembleDebug` | 每次只改一边，区分 NO-SOURCE 与通过。比较合并 Manifest、资源、AIDL、服务文件、处理器结果及下游消费，协程 Main 调度和 IPC 另在设备验证 |
| V27-07 | L200 | 现·包·限 | `javap -p -c -classpath <已解析的对应制品> org.apache.commons.compress.compressors.CompressorStreamFactory`，同法查可选分支。每次只移开一个抑制簇或添加单符号 `-whyareyoukeeping` 诊断，重跑 V27-02 | 对照合并 configuration、seeds、usage、mapping 与诊断，记录每个缺类调用方、探测和实际路径。SVG、SevenZ、办公、阅读 JS、翻译、Cronet、图像和 Binder 配对样例无回退才可合并 |
| V27-08 | L201 | 现·包·测·限 | 存好当次摘要后 `.\gradlew.bat :app:assembleNightly --no-daemon --console=plain`，最后 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，`Get-FileHash build/android/app/outputs/apk/debug/app-debug.apk` | 普通 Nightly 名称和任务图恢复；分别对比相同模式 APK 的 DEX、资源、签名、离线载荷和对齐。无可重复收益只记录声明清理，不报告减包值 |

<a id="q28"></a>

#### 28 AI 对话执行链路、流提交、中断恢复与多引擎融合审计

[原篇 28](../reports/28_ai_chat_execution_streaming_and_engines_audit.md) · 第 7 章 153–159 行，第 8 章 160–172 行 · 7 项 · [回目录](#matrix)

**S2→S3 · R48 条款 02、03、06**　按本篇原 F 序对应 G213、G214、G215、G216、G217、G218。对话流，28 核 Room 确认后发布、取消、恢复与用量。EOF 充成功、重发未知提交或重复累计拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V28-01 | L166 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*MessageProcessingDelegateTest"`，普通最终写失败、朗读失败和重生成争槽 | F28-01，失败无完成通知、无成功空回执，已确认正文不被朗读异常抹去，同 chat 只受理一轮 |
| V28-02 | L167 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*MessageTargetOwnershipTest" --tests "*RunJournalCrashAndMigrationTest"`，终态后关闭重开同一测试库 | F28-02，首次派发前已绑定唯一主键，核对编辑冲突，PENDING 能进入扫描，可信终稿只交付一次，无证据保留部分，零新增推理 |
| V28-03 | L168 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*ExternalEngineTurnRunnerTest" --tests "*AntigravityProtocolTest" --tests "*TurnStartCorrelatorAndStagedLinkTest"`，两种停止入口，跨 4/5/8 秒边界 | F28-03，旧代不改新轮，未知中断显式待核对，旧 session 关闭一次，不重发 start 或 prompt |
| V28-04 | L169 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*ExternalEngineTurnRunnerTest" --tests "*AntigravityProtocolTest"`，同绑定连续两轮及冷启动 | F28-04，旧用量可标上次，缺报不写本轮指标、不刷新旧时间，明确零有效，累计、上下文和账号额度分离 |
| V28-05 | L170 | 补·放 | `cargo test -p kiyori_core committed_responses` 后执行 `./gradlew.bat :app:testDebugUnitTest --tests "*OpenAIResponsesCommitBoundaryTest" --tests "*RustResponsesRoomToolIntegrationTest" --tests "*ServerSentEventReaderTest"` | F28-05，重复参数估算与回调增量均为零，错误候选不可见，0/1 起点、4 MiB 边界及坏码点符合原合同 |
| V28-06 | L171 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*ConversationChoiceRestoreTest" --tests "*ModelDirectoryIdentityTest" --tests "*AcpTranscriptTest"`，再在隔离测试设备以 `adb shell am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori` 检查空白与历史会话切换 | F28-06，浏览零写入，旧修订和账号失效被拒，跨引擎保留原历史，套餐不走 Hosted，ACP load 不泄入旧事件 |
| V28-07 | L172 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*ModelRequestCompilerTest" --tests "*ResponsesRequestSharedParityTest" --tests "*OpenAIProviderAttemptBoundaryTest" --tests "*OpenAIResponsesSubmissionFaultInjectionTest" --tests "*OpenAIResponsesExternalCancellationTest" --tests "*AssistantReplayHistoryProjectionTest" --tests "*EnhancedAIServicePureLogicTest"` | 官方与兼容能力隔离，未知提交仅原 POST，已知 ID 仅同响应续接，EOF 不造成功，末轮无新工具，旧历史闭合与原始审计同时保全 |

<a id="q29"></a>

#### 29 子智能体编队、对话项目/计划模式与完整审计链路体检

[原篇 29](../reports/29_subagent_workspace_plan_and_audit_trail.md) · 第 7 章 130–136 行，第 8 章 137–148 行 · 6 项 · [回目录](#matrix)

**S2→S4 · R48 条款 02、03、06**　按本篇原 F 序对应 G219、G220、G221、G222、G223、G224。子智能体，29 校正交身份、审批、工作区和审计。越权续聊、分支串写、迟到覆盖新修订拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V29-01 | L143 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*SubagentCoordinatorTest" --tests "*SubagentCoreTest" --tests "*Wave6SubagentHardeningTest"` | F29-01。变更四项偏好后首个直接续聊即采用新值，双入口只准备一次。覆盖两代回执、前后台重叠等待、工具预占与软收尾、权限矩阵、缓存明细和零用量，超过 8 轮仅保留最近 8 次 |
| V29-02 | L144 | 补·放·机，未见类 `*SubagentAuditDeliveryTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*SubagentAuditDeliveryTest" --tests "*ConversationAuditCompletenessPolicyTest" --tests "*ConversationAuditPayloadStreamingTest"` | F29-02。9 个路径覆盖事件类型和归属。追加失败可见，中断状态后续不丢，取消传播，无额外执行。另以隔离设备合成聊天导出并重开，成功样本正文可读且封印游标等于截止头，校验失败不得发布 |
| V29-03 | L145 | 补·放，未见类 `*ConversationBranchSelectionTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*ConversationBranchSelectionTest" --tests "*ConversationAuditPayloadLifecycleContractTest"` | F29-03。晚修订条件下 A 分支无 B 专属正文，合法修订和父关系闭合，完整分支无遗漏。兄弟链互不影响，异常清理保留源记录和仍被引用的载荷 |
| V29-04 | L146 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*AgentProjectTest" --tests "*NativePlanModeAndChangesTest"` | F29-04。同目标暂停且无显式状态时全完成仍暂停，显式状态胜出，活动目标自动完成，空清单保留与清除分明，失败时目标和任务一起回滚 |
| V29-05 | L147 | 补·放·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*NativePlanModeAndChangesTest" --tests "*ConversationDetailsTest"` | F29-05。分别在保存中、提交后、等待启动回执时移除并重建卡片。无永久忙碌、无自动重发、无跨会话写入。设备补看主界面和悬浮窗、五页签及成员只读预览 |
| V29-06 | L148 | 补·放·机，未见类 `*WorkspaceRevertSelectionTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceRevertSelectionTest" --tests "*WorkspaceChangesParserTest"` | F29-06。两组合成工作区含相同相对路径。确认前切换绑定、环境或模式，旧选择失效，模拟撤销器零调用，同绑定正常确认一次。设备复核切换是否保留组合，禁止对实际文件执行撤销 |

<a id="q30"></a>

#### 30 共享浏览器、WebView 安全与生命周期、下载器与广告拦截审计

[原篇 30](../reports/30_browser_webview_downloader_and_adblock_audit.md) · 第 7 章 129–135 行，第 8 章 136–149 行 · 8 项 · [回目录](#matrix)

**S3→S4 · R48 条款 02、03、07**　按本篇原 F 序对应 G225、G226、G227、G228、G229、G230、G231。浏览器与下载，30 比视图、请求、缓存及发布代。旧 handler 提交、缺片拼接、在用隐私会话提前回收拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V30-01 | L142 | 拟·放，未见类 `*BrowserViewOwnershipTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserViewOwnershipTest"`（拟建），挂起规则准备后关闭、换页、切修订、同 ID 新建 | 旧实例零日志及脚本写入，在世后台标签仍能应用最新规则，执行失败不写 applied。 |
| V30-02 | L143 | 拟·放，未见类 `*BrowserDownloadPublicationTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserDownloadPublicationTest" --tests "*BrowserDownloadRuntimePolicyTest"`（首套拟建），覆盖单片、多片、SAF、HLS 及未启动取消 | 停止先行无成品，提交先行无假取消，每代一次结算。并行任务不受影响，删除范围不变。 |
| V30-03 | L144 | 拟·放，未见类 `*WorkspacePreviewLifetimeTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspacePreviewLifetimeTest"`（拟建），切换预览、模拟渲染退出与选择器迟到 | 三类预览只绑定自身 handler，回调至多一次，旧按钮和 update 不再接触退役实例。 |
| V30-04 | L145 | 拟·放，未见类 `*TokenPopupLifetimeTest`、`*BrowserViewOwnershipTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*TokenPopupLifetimeTest" --tests "*BrowserViewOwnershipTest"`（拟建），两种弹窗及创建失败逐步检查 | 临时视图恰释放一次，计时及挂接无遗留，父标签原转发语义和普通、无痕隔离不变。 |
| V30-05 | L146 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserDownloadTransportTest" --tests "*BrowserDownloadM3u8RuntimeTest"`，本地夹具含验证器变更、缺回显、短片、重复范围与中断 | 变更不拼旧片，缺回显仍查区间与总长，短片无成包，组取消可收敛。保留过滤后原偏移与初始化上下文。 |
| V30-06 | L147 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserAdBlockPolicyTest" --tests "*BrowserAdBlockStartupContractTest" --tests "*BrowserAdBlockCompiledCacheTest"`，补同内容更新与旧缓存样本 | 主框架不拦截，例外规则保持，一致内容不推进修订，失效缓存由权威规则恢复。 |
| V30-07 | L148 | 现·包·机 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，在预装测试版本的设备用 `adb shell dumpsys webviewupdate` 记录 provider，并走多标签、宿主移交、本地与远程切换、受控退出回调 | 活动视图唯一，最后无痕页才退役 Profile，失效页有明确提示且不自动重放。按角色验证桥来源、框架和访问开关，打包与阅读独立验收。 |
| V30-08 | L149 | 场·机·测 | `adb shell dumpsys meminfo com.kiyori`，在空闲、动态替换节点、连续开闭 30 轮后取聚合值，另用调试夹具记录渲染器 DOM 持有数 | 比较相同存活节点规模，移除节点不随轮次累积，回插和网页自改样式正确。主进程内存不能单独证明渲染器释放，缺渲染证据保持待验。 |

<a id="q31"></a>

#### 31 播放器、小窗、音乐、剪辑与图片编辑工作台边缘态审计

[原篇 31](../reports/31_media_player_music_editor_and_studio_audit.md) · 第 7 章 169–174 行，第 8 章 175–190 行 · 10 项 · [回目录](#matrix)

**S2→S4 · R48 条款 02、03、06**　按本篇原 F 序对应 G232、G233、G234、G235、G236、G237、G238、G239、G240、G241。媒体工作台，31 交错租约、导出、撤销和多实例。双终态、旧草稿写回、分配超限拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V31-01 | L181 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*PlayerSurfaceLeasePolicyTest"`，真机延迟浮窗 attach ACK、恢复全屏、换 token、销毁、断连 | 旧命令始终可结算，未确认时无新启动，完成后恢复只产生一次启动请求，零双挂载 |
| V31-02 | L182 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*MusicPlaybackPolicyTest" --tests "*MusicSystemProjectionTest"`，设备交错 A 在 90 秒、B 请求 0 秒、视频接管、丢焦、手动恢复及听视频返回 | B 保存起点仍为 0，A 未复播，拒焦无声，手动授权后才播放，临时视频不写音乐快照 |
| V31-03 | L183 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaStudioWorkspaceAndToolsTest"`，同步四项、纯异步、混排、错误 ID、同工程改速、字幕替换与换工程 | 成功仅一次撤销，失败及冲突零额外修改，保留人工结果，已执行数等于实际，回执属于原工程 |
| V31-04 | L184 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaStudioWorkspaceAndToolsTest"`，对 UI 与工具分别挂起首次调度，另以 SRT 和视频阻塞移动前后 | 每个任务恰一终态、等待者结束、可再启动。取消胜出无成品，移动胜出保留并报告真实路径，旧代不影响新代 |
| V31-05 | L185 | 补·机，未见类 `*MediaPublicationTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaPublicationTest" --tests "*MediaProjectCompilerTest"`，设备覆盖 MP4、GIF、纯音频、SRT、异常探测、磁盘不足、已有同名文件 | 有效媒体流符合规格，探测失败不发布，SRT 独立成功；无误删、无静默普通移动，清理失败可诊断 |
| V31-06 | L186 | 补·机·测 | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaProjectCompilerTest"`，10、100、500 段曲线与转场工程；真机同设备各三轮 `adb shell dumpsys gfxinfo com.kiyori framestats` 并采 Perfetto | 相同快照完整求值一次，帧与导出参照一致。对照分配、P95 帧时、掉帧率和历史内存，无新增退化再合入 |
| V31-07 | L187 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageEditorDeepRegressionTest"`，等待 r+1 确认落盘再丢弃，重建后再次编辑丢弃，另测真正新建 | 已有草稿内容回到被确认的基线且修订单调，来源未知时不删主备，新建仅删本会话，失败不离场 |
| V31-08 | L188 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageDraftStoreAndFaultTest" --tests "*ImageEditorDeepRegressionTest"`，同根双实例错序、同修订高代际、删除后迟到写 | A 已提交内容不被旧 B 覆盖，同会话高代际记账可写，墓碑有效，冲突可见，活跃素材仍可读 |
| V31-09 | L189 | 补·机·测 | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageRenderEnginePixelTest"`，设备以 12MP 实色、模糊半径 64、拼图及区域解码运行，分阶段采 `adb shell dumpsys meminfo com.kiyori` 与分配轨迹 | 估算覆盖各阶段同时存活载荷，超预算在分配前显式拒绝；像素对照无接缝，退出后无持续增长。区分 Java、原生和图形内存 |
| V31-10 | L190 | 补·机·测·限 | `./gradlew.bat :app:testDebugUnitTest --tests "*RealSrModelsTest" --tests "*ImageRenderEnginePixelTest"`，用已安装本地模型测试两实例、4 倍超限、透明渐变及取消，`adb shell dumpsys meminfo com.kiyori` 并单独采子进程 | 超限底图零源解码，冲突不并行拆分，透明 PNG 尺寸正确，Alpha 对同网格双线性参照误差预设不超过 1 个 8 位灰阶，纯透明与不透明端点正确，取消后子进程、锁、素材租约和临时文件均完成清理 |

<a id="q32"></a>

#### 32 文件管理、文档工作台、题库、天气、语音与性能监控审计

[原篇 32](../reports/32_files_docs_qbank_weather_stt_perfmon_audit.md) · 第 7 章 153–162 行，第 8 章 163–179 行 · 11 项 · [回目录](#matrix)

**S2→S4 · R48 条款 02、03、06**　按本篇原 F 序对应 G242、G243、G244、G245、G246、G247、G248、G249、G250、G251、G252。文件、题库、语音等，32 按 owner 注入取消与拒绝。回收冲突覆写、测试泄题、旧授权起录拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V32-01 | L169 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*FileManagerStorageManagementTest" --tests "*FileManagerArchivePaneTest" --tests "*FileManagerTransferPolicyTest"`。另在隔离设备经应用图标进入文件管理，交换窗格、撤销 SAF、切本地与远程 Linux | A。归档、回收、SAF 无误写，失权有说明。Linux 仅本地普通路径可映射，状态不串栏。 |
| V32-02 | L170 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*LocalFileRecycleBinTest"`，移动后注入读取异常，再模拟恢复冲突 | B。探测未知保留原路径记录及内容，已有目标不覆盖，不触发永久删除。 |
| V32-03 | L171 | 补·机·限 | `./gradlew.bat :app:testDebugUnitTest --tests "*DocumentWorkspaceTest"`，补齐旧 close 交错，另在具备受保护输入的设备轮换 DOCX、XLSX、PPTX 与文本 | D。关闭完成前不解锁，失败保副本，取消后不把 CLOSED 显示为活动可编辑，始终单引擎。 |
| V32-04 | L172 | 补·机·测 | `./gradlew.bat :app:testDebugUnitTest --tests "*DocumentNovelTypesettingTest"`，设备重复窄屏改字号和翻页，`adb shell dumpsys gfxinfo com.kiyori framestats` | J。偏移与段界不漂移，记录 measure 次数、帧分布与内存，优化无收益或尾延迟恶化则不合入。 |
| V32-05 | L173 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"`，合成同题跨会话、不同位置与讲题参考交集 | E。工具 JSON 及模型替身输入均按当前活动范围保护，交卷后依原规则释放，旧卷快照不改写。 |
| V32-06 | L174 | 补·放·测，未见类 `*QuestionBankSearchGenerationTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankSearchGenerationTest" --tests "*QuestionBankCoreAndToolsTest"`，分档合成大库，FTS5、FTS4、短词、混合模式和输入法重提 | F。迟到请求不写结果、错误或忙态。记录锁等待、候选数、峰值堆及取消到退出时间，结果顺序符合当前模式。 |
| V32-07 | L175 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*WeatherNetworkRegressionTest" --tests "*WeatherCachePolicyTest"`，仅模拟服务，切换配置、来源、城市及定位缺测 | G。无混代、无跨源错误复用，拒绝非法主机和跳转。四级位置、六级名称次序符合代码，已配和风失败不隐式转免费。 |
| V32-08 | L176 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*SpeechToTextBackConfirmationTest"`，延迟授权、同 ID 编辑、离场和重新进入 | H。配置已变或旧回执均零启动，稳定输入仅启动一次，凭据不进入保存状态。 |
| V32-09 | L177 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*SpeechToTextViewModelTest"`，流式尾帧与取消交错，另在隔离设备验证麦克风被占用与返回 | C。取消至 IDLE 无识别态回跳，失败及取消正文不变，自然完成追加一次，可再次取得麦克风。 |
| V32-10 | L178 | 补·机 | `./gradlew.bat :app:testDebugUnitTest --tests "*PerformanceMonitorLifecycleTest"`，模拟 3,600 点、同步或改名失败，`adb shell dumpsys activity services com.kiyori` 核对设备租约 | I。失败保留中断提示及可用原件，成功才报保存，撤悬浮不影响记录，无租约时服务退出且无采样。 |
| V32-11 | L179 | 场·机·测 | `adb shell perfetto -o /data/misc/perfetto-traces/kiyori32.pftrace -t 30s sched freq gfx view`，同机对比空闲、预览、记录、悬浮和暂停，另用 `adb shell dumpsys meminfo com.kiyori` | I。窗口满 180 点后对比调度、分配、相邻时间戳偏差与 P95，结果等价，暂停不补点，主线程开销不回退。 |

<a id="q33"></a>

#### 33 账号中心、权益门禁、AI 控屏与番剧/哔哩哔哩模块审计

[原篇 33](../reports/33_accounts_entitlements_screen_control_anime_audit.md) · 第 7 章 127–136 行，第 8 章 137–152 行 · 10 项 · [回目录](#matrix)

**S1→S3 · R48 条款 02、03、06**　按本篇原 F 序对应 G253、G254、G255、G256、G257、G258、G259、G260、G261。账号、控屏与番剧，33 比授权代际、协商和屏幕租约。清除失败报成功、跨代接管、隐式重发拒绝。

共用条件（原 L139）　下列命令均为建议，需在具备授权和完整本地输入的源码根目录串行执行。带“拟建”测试须先随对应工单落地。JVM 只使用本地替身；设备项用已经隔离的测试机、合成数据和本地夹具，禁止连接生产账号及真实第三方站点。设备命令只定位或启动采样，仍须完成同行操作与判据。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V33-01 | L143 | 拟·放，未见类 `*KiyoriAccountTransitionTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriAccountTransitionTest" --tests "*KiyoriTicketVerifierTest" --tests "*KiyoriEntitlementCatalogTest"` | C 拟建转换测试。清除异常不报成功，重读结果可辨；跨截止网络失败不显示有效，未到期正常。有效模块现行准入策略不变。 |
| V33-02 | L144 | 现·放 | `.\gradlew.bat :app:testDebugUnitTest --tests "*GitHubAccountSessionTest" --tests "*BilibiliAccountTest" --tests "*AnimeBangumiAccountTest"` | 原三类身份夹具。迟到提交不能恢复旧账号，保存失败保留原记录，网络失败不伪造连接。 |
| V33-03 | L145 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BilibiliLoginControllerTest"` | A 扩展夹具。截止前不足 3 秒、等待后到点和后台恢复三组不再发过期请求，旧结果不提交。 |
| V33-04 | L146 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests "*NativeScreenControlPluginTest"` | B 扩展夹具。启动慢读、取消、连续相反写入后，菜单与提示跟随已确认偏好，四项工具契约不变。 |
| V33-05 | L147 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests "*VirtualDisplayRegistryAndResolverTest" --tests "*PhoneAutomationCoordinatorTest" --tests "*ScreenControlHardeningRegressionTest"` | D 扩展夹具。299,999 ms 不回收，300,000 ms 仅收起空闲可认领；释放未确认不补位，旧 epoch 不可提交，任务租约最终释放。 |
| V33-06 | L148 | 场·机 | `adb shell dumpsys display` | Android 12+ 具备 IME 协商能力的隔离设备，仅核对合成显示数量。三屏满额、撤销、保持、收起后持续唤醒跨下一轮扫描、模拟释放未确认再恢复；对照登记与实体数量，核对键盘恢复或标明失败且禁止复用。禁止保存完整转储。 |
| V33-07 | L149 | 拟·放，未见类 `*AnimeChallengeResumeTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*AnimeChallengeResumeTest" --tests "*AnimeRuleEngineTest"` | E 拟建续办测试。两个页面的搜索只更新搜索、选集只更新线路，旧代和普通拒绝不恢复；超限明确失败，合法历史规则输出一致。 |
| V33-08 | L150 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BangumiTest" --tests "*BilibiliAccountApiTest"` | F 扩展夹具。明确等待期间不重复发包，其他服务不受影响，期满无自动重试，手动重试同页，错误无明文。 |
| V33-09 | L151 | 现·包·机 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 完整本地输入就绪后核对 `build/android/app/outputs/apk/debug/app-debug.apk`，确认编译及受保护标识不变。另在隔离机用合成账号重复退出失败与冷启动，确认无误报；构建成功不代替设备检查。 |
| V33-10 | L152 | 场·机·测 | `adb shell dumpsys gfxinfo com.kiyori framestats` | 设备离线加载普通及预算边界的获准规则夹具，分别测单来源、12 来源、验证回调与取消。结合本地采样器检查主线程无正文解码或动态匹配，记录匹配耗时分位数、取消后占用和帧时，不以帧统计单独证明计算上界。 |

<a id="q34"></a>

#### 34 空安全崩溃隐患、日期 Locale 与单调时钟陷阱全仓审计（增量深挖）

[原篇 34](../reports/34_null_safety_exceptions_and_date_locale_audit.md) · 第 7 章 5131–5136 行，第 8 章 5137–5151 行 · 9 项 · [回目录](#matrix)

**S2→S3 · R48 条款 03、04、06**　按本篇原 F 序对应 G262、G263、G264、G265、G266、G267、G268、G269、G270。时间及异常，34 区分墙钟、单调预算、持久化格式。调时重置等待、异常作空、旧格式不读拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V34-01 | L5143 | 补·放·机，未见类 `*WorkflowSpecificTimeContractTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkflowSpecificTimeContractTest"` | 四种旧格式在中、英、阿拉伯和泰语环境读写往返。无效日期、尾随内容、夏令时歧义失败可见。旧排程不被非法更新取消，未启用和调度拒绝分开。隔离设备复核重启前后的目标瞬间及实际 WorkManager 受理 |
| V34-02 | L5144 | 补·放，未见类 `*MaintenanceLeaseClockTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*MaintenanceLeaseClockTest"` | 写租约跨调时 ±120 秒，5 秒单调预算后仍占用则不进 block。排空、中断、恢复未完成、成功锁至重启逐项验收，单独核对多进程写屏障及旧日志可读 |
| V34-03 | L5145 | 补·放·机·测，未见类 `*MihomoReadinessClockTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*MihomoReadinessClockTest"` | 假进程与本地探针覆盖控制器、TUN、主动退出、休眠、前后调钟。12 秒后不再发起新轮询，超时只清理当前代一次，无静默直连。设备另量单探针开销 |
| V34-04 | L5146 | 补·放，未见类 `*ImportBookshelfShapeTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*ImportBookshelfShapeTest"` | 测混合类型、空对象、null 项、重复项、空作者、取消和后续服务失败。非法形状在首次写入前失败，合法写入后发生的失败能区分部分完成，加载态释放，无重复导入 |
| V34-05 | L5147 | 补·放，未见类 `*LegacySourceParsingTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*LegacySourceParsingTest"` | 合成旧书源覆盖无等号、空段、多段、JS、POST、合法字符集，标准格式优先。普通导入与恢复同判，坏旧源不触发提前写库，原件不变 |
| V34-06 | L5148 | 补·放·机，未见类 `*FileAssociationFailureTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*FileAssociationFailureTest"` | 文档提供方夹具覆盖失效目录、空流、缺列、无效下载 ID、写入中断和取消。仅目录失效保留重选，不误入库。隔离设备复核 SAF 授权撤销 |
| V34-07 | L5149 | 补·放 | `./gradlew.bat :app:testDebugUnitTest --tests "*DoubaoAsrClientTest"` | 扩展既有 `apps/android/src/test/java/com/kiyori/runtime/api/speech/DoubaoAsrClientTest.kt:28` 的 fixture。覆盖 TTL 前、等于、超过 1 ms、墙钟回拨、换凭据及实例重建，登录过期不改游客，无外网和凭据输出 |
| V34-08 | L5150 | 补·放，未见类 `*ReaderDebugElapsedTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*ReaderDebugElapsedTest"` | 同一事件的前缀与 elapsedMillis 一致。UTC、UTC+05:30、超过 60 分钟、回拨、会话更换均不漂移。绝对时间仍能排序和展示 |
| V34-09 | L5151 | 补·放，未见类 `*ProjectFileTimeTest` | `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*ProjectFileTimeTest"` | 先核对生成输入及来源锁，再以屏障并发调用 UI 和工具对应格式化路径，与各自独立实例逐条比对。变更 Locale、时区后无过期缓存，独立壳与宿主包边界不变 |

<a id="q35"></a>

#### 35 Android 安全边界、组件暴露、TLS/PendingIntent 与裸日志审计（增量深挖）

[原篇 35](../reports/35_security_components_crypto_and_log_redaction.md) · 第 7 章 150–156 行，第 8 章 157–170 行 · 8 项 · [回目录](#matrix)

**S1→S3 · R48 条款 03、05、09**　按本篇原 F 序对应 G271、G272、G273、G274、G275、G276、G277、G278。安全边界，35 逐变体核最终清单、证书角色和合成标记。错误许可、明文输出、签名自证拒绝。

共用条件（原 L159）　以下命令均未执行。仅供获授权开发环境在相应工单与测试落地、构建输入就绪后串行运行。所有样本为隔离合成夹具，禁读个人日志和签名私料，禁止访问外部服务。以提交、产物摘要、变体与脱敏结果关联证据。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V35-01 | L163 | 补·放·机，未见类 `*ReaderTransportPolicyTest` | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTransportPolicyTest" --no-daemon` | 本地隔离传输夹具中受信且匹配的连接成功，链或主机不匹配明确失败，三个客户端策略一致，原代理路由不变。Cronet 设备分支另在受控设备核验 |
| V35-02 | L164 | 补·放，未见类 `*DocumentLogContractTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentLogContractTest" --no-daemon` | 合成 SAF 查询、打开、重命名保留原结果；两路捕获不含标识、显示名与异常标记 |
| V35-03 | L165 | 拟·放 | `& $py -B -m unittest ci.test.test_android_log_payload_policy` | 规则正负例通过；隔离环境另用合成书籍、模型配置核对返回值与解析结果一致，系统输出替身与标准流无标记，不能只凭规则通过结项 |
| V35-04 | L166 | 补·机，未见类 `*ReaderPendingIntentTest` | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderPendingIntentTest" --no-daemon` | API 26、31、34 以上覆盖普通、更新与必要填充动作，通知内容和控制目标正确，普通操作不可变；受控设备核对朗读、缓存、音视频通知返回 |
| V35-05 | L167 | 补·机 | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriMainIntentDecoderTest" --no-daemon` | 旧版与 33+ 单项、列表、文字、OAuth 和本地 HTML 合同保持，类型错误无副作用，分享日志无 URI。阅读私有转交与图片输出按原授权另验 |
| V35-06 | L168 | 拟·包 | `.\gradlew.bat :app:verifySingleDebugLauncher --no-daemon`，逐包 `apkanalyzer manifest print <apk>`，另跑 `& $py -B -m unittest ci.test.test_android_component_contract` | debug、clone、nightly、release、辅助 APK、shell 与样例生成包分别对账。终端及 AAR 增量逐项可解释；TTS 设置可打开、阅读权限保持、非预期调试入口为零 |
| V35-07 | L169 | 拟·包·放 | `& $py -B -m unittest ci.test.test_android_network_policy`，逐包 `apkanalyzer manifest print <apk>` | 回查最终 XML 和资源引用，在离线夹具对比固定服务、环回、用户来源。无未备案明文例外或调试锚混入，已有兼容场景可用 |
| V35-08 | L170 | 拟·包·限 | `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*WebToAppSigningMigrationTest" --no-daemon`，隔离产物逐包 `apksigner verify --verbose <apk>`，另跑 `& $py -B -m unittest ci.test.test_android_signing_roles` | 逐包签名有效且配对关系另获证明，模板和用户导出分账。合成旧身份可连续升级，迁移失败明确终止。缺真实对应变体则保留待验 |

<a id="q36"></a>

#### 36 7 语种真·国际化闭环与全仓硬编码中文抽取方案

[原篇 36](../reports/36_i18n_hardcoded_strings_and_locale_parity.md) · 第 7 章 654–660 行，第 8 章 661–674 行 · 8 项 · [回目录](#matrix)

**S4→S5 · R48 条款 02、04、08**　按本篇原 F 序对应 G279、G280、G281、G282、G283、G284、G285、G286。七语，36 按自有源集核键、格式、复数及展示点。复制默认文案充翻译、替换协议字面量拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V36-01 | L667 | 补·放，未见类 `*OnboardingLocaleContractTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*OnboardingLocaleContractTest" --tests "*KiyoriStartupExperienceSurfaceTest"` | 七语 115 键逐一覆盖，六组共 690 单元新增；未选、选中、授权中、继续、停止、回顾语义正确，协议正文与同意版本未动 |
| V36-02 | L668 | 补·放，未见类 `*LocaleCoverageTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*LocaleCoverageTest" --tests "*KiyoriApplicationSettingsLocalizationTest"` | 合并目录后每语可核算，增量 757 键逐项有译文或审批记录，G06 独立跟踪，pt 513 个补项不回退，旧别名不丢失 |
| V36-03 | L669 | 现·包·机 | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，再在专用设备 `adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori` | 核实 Debug APK，安装在隔离测试设备后逐语切换，题库暂停与清除可区分，剪辑时间码与画板数值一致，重建后活动状态不变 |
| V36-04 | L670 | 补·放，未见类 `*WorkshopCopyTest` | `./gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest --tests "*WorkshopCopyTest"` | 核对生成目录只有一个替换页，原标签 ms/id/in 与 pt-BR 映射可追溯。构建离开弹窗两动作分别只触发假回调一次，独立壳无宿主依赖 |
| V36-05 | L671 | 补·放，未见类 `*BookExportCopyTest` | `./gradlew.bat :reader:testDebugUnitTest --tests "*EmbeddedReaderLocaleTest" --tests "*BookExportCopyTest"` | 检查七语、系统、zh-HK 与 zh-TW，导出筛选和插图译文随阅读 Context 更新，导出表达式、文件名规则、应用语言不变 |
| V36-06 | L672 | 补·放，未见类 `*PickerLocaleContractTest` | `./gradlew.bat :nightmare:prepareNightmare :nightmare:testDebugUnitTest --tests "*NightmareLocaleTest" --tests "*PickerLocaleContractTest"` | 核实前缀、支持键剔除与俄语数量适配，生成模块和宿主设置相反时空态、忙碌、数量均用模块语言，模型名称不变 |
| V36-07 | L673 | 补·放，未见类 `*WorkflowCountCopyTest` | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkflowCountCopyTest"`，再 `./gradlew.bat :app:lintDebug`，`& $py -B -m unittest discover -s tools/localization -p test_locale_contract.py` | 基线遮蔽项由独立测试覆盖。真实数量、步骤编号、双计数分类正确，合法重排通过，删参、类型交换、错误复用、空扫描和过期豁免均能被拦截 |
| V36-08 | L674 | 场·机 | `adb shell wm size`、`adb shell wm density`、`adb shell settings get system font_scale`，在测试设备调整窗口和字号后 `adb exec-out screencap -p > workflow-locale.png` | 记录实际窗口 dp，280/320/360dp × 1.0/1.3/2.0 倍 × 七语，重点 es、pt-BR、ms，部分选中时计数与双按钮完整且顺序正确，首启和导入动作无裁切、目标至少 48dp，TalkBack 名称完整。截图仅留本地，恢复设备设置 |

<a id="q37"></a>

#### 37 apps/android/lint-baseline.xml 全量告警分级清零路线

[原篇 37](../reports/37_lint_baseline_702_triage_and_burn_down.md) · 第 7 章 196–203 行，第 8 章 204–219 行 · 10 项 · [回目录](#matrix)

**S1→S5 · R48 条款 04、05、09**　按本篇原 F 序对应 G287、G288、G289、G290、G291、G292、G293、G294、G295。Lint，37 复核规则、路径、上下文和重复数。旧锁扩大、同数换项、新抑制或只取 app 拒绝。

共用条件（原 L206）　以下均为后续获准开发环境中的建议，工作目录为产品根，命令按 Windows PowerShell 书写。使用隔离工作区、受控测试数据和独立临时报告。新测试与检查器须先实现，所有设备项仍需人工或仪器验收，命令本身仅是入口。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V37-01 | L210 | 现 | `& $py -B ci/script/normalize_lint_baseline.py --check`，再运行 `& $py -B -m unittest ci.test.test_normalize_lint_baseline` | 摘要、路径与重复计数通过，基准输入只读，新问题未写入。补充同摘要文件同步改动、零块、乱序和多位置夹具 |
| V37-02 | L211 | 现 | `.\gradlew.bat :app:updateLintBaseline "-Pkiyori.lintBaseline=../../build/android/app/lint-baseline-current.xml" --no-daemon --console=plain`，再运行 `& $py -B ci/script/normalize_lint_baseline.py --prune-against build/android/app/lint-baseline-current.xml --output build/android/app/lint-intersection-review.xml` | 仅生成临时文件，锁定覆盖与版本。以冻结基线取交集时 retained + stale = 702，retained + current-only = 临时总数。五条缺路径、聊天迁移、两处接收器逐项复审。严禁把快照复制回仓 |
| V37-03 | L212 | 拟·放 | `& $py -B -m unittest ci.test.test_check_lint_delta`（拟新增），在两份隔离工作区分别以只读预置合法空基线副本执行 `.\gradlew.bat :app:lintDebug "-Pkiyori.lintBaseline=../../build/android/app/lint-empty.xml" --no-daemon --console=plain` | 对比 base 与 candidate 未过滤报告。等量换点、增加 warning、提高严重度、漏模块、放宽规则、工具漂移均阻断，纯迁行不误伤。确认空基线未被任务写回 |
| V37-04 | L213 | 补·放·机·限 | `.\gradlew.bat :app:processDebugMainManifest :app:testDebugUnitTest --no-daemon --console=plain` | 核对合并清单、授权正反例、清晰失败和敏感信息最小化。逐用途验证六个 WebView 旧位置、导航切换、合法本机与受控远端请求、旧协议读取、电池请求拒绝。任一未归属保留未决 |
| V37-05 | L214 | 现·包·机 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，在授权测试机执行 `adb shell dumpsys meminfo com.kiyori` 辅助采样 | 旋转、退出、服务重建与调试悬浮窗切换后，另用内存分析器核实旧 Activity、窗口、服务回调保留链和释放次数。总内存下降不足以销账 |
| V37-06 | L215 | 拟·放 | `& $py -B -m unittest ci.test.test_nightmare_owned_resources`（拟新增），再运行 `.\gradlew.bat :nightmare:lintDebug :nightmare:testDebugUnitTest --no-daemon --console=plain` | 八套自有键与格式一致，负例删一个自有键必须失败。只接受来源已证的上游例外，核对切换语言不改变宿主 |
| V37-07 | L216 | 补·机·测 | `& $py -B -m unittest ci.test.test_compose_dsl_shapes`，再运行 `.\gradlew.bat :app:testDebugUnitTest --tests "*ChatHistoryPresentationTest" --no-daemon` | 在隔离副本按生成入口重生两遍无差异。另测 DSL 修饰顺序、命名调用、纹理背景与快速拖动。比较相同轨迹的重组与帧耗时，交互不退化才认可 |
| V37-08 | L217 | 现·放 | `& $py -B ci/script/check_localizations.py --base "$env:BASE_SHA" --candidate "$env:CANDIDATE_SHA"`，再运行 `.\gradlew.bat :app:testDebugUnitTest --tests "*LocalePreferenceTest" --no-daemon` | 预置实际 SHA。按七语检查 0、1、2、多数、多参数和键迁移，印尼语切换与重启回读一致。补测复数文件、协议标签和窄屏大字，不用 strings.xml 检查替代 |
| V37-09 | L218 | 补·包·机 | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriPathsTest" --no-daemon`，再运行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 补提交失败、SAF、私有路径映射和容量显示夹具，API 26、31、33、36 设备核状态栏、虚拟屏、窗口旋转、图标、组件尺寸与返回。绝不在不支持版本强行进入 Nightmare |
| V37-10 | L219 | 现 | `.\gradlew.bat :app:lintDebug --no-daemon --console=plain`，再串行运行 `.\gradlew.bat lintDebug --continue --no-build-cache --no-daemon --console=plain` | 强制核每模块报告和任务结果，按第 7 章对账，区分过滤与未过滤结果。独立子模块只收父仓任务边界证据。真实余额、未决和回滚演练齐全才关闭工单 |

<a id="q38"></a>

#### 38 资源/资产/测试夹具与长尾死代码安全盘点（增量深挖）

[原篇 38](../reports/38_dead_code_dead_pages_and_junk_files_triage.md) · 第 7 章 171–177 行，第 8 章 178–190 行 · 7 项 · [回目录](#matrix)

**S5→S5 · R48 条款 07、10**　按本篇原 F 序对应 G296、G297、G298、G299、G300、G301。保留审查，38 核夹具消费者、动态资源、来源证据。工具漏测、旧候选无现证据即删拒绝。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V38-01 | L184 | 拟·放 | `& $py -B tools/android/select_targeted_tests.py tools/anima/test_verify_calibrated_dit.py tools/local_image_generation/qnn/test_fp16_math.py tools/example_packages/test_audit_packages.py`，再运行 `& $py -B -m unittest ci.test.test_tool_test_targets ci.test.test_select_targeted_tests` | 改前确认建议缺口，改后 24/24 路径选中自身，混合输入保留既有 CI 目标，建议器不执行测试 |
| V38-02 | L185 | 现·放·限 | `& $py -B -m unittest discover -s tools/local_image_generation/qnn -p test_fp16_math.py`，对第 4 章其余 23 项依次代入目录和文件名。另按 `docs/doc-src/dev-core/QUALITY_VALIDATION.md:37` 运行离线 Node 测试 | 记录逐文件实收、跳过与失败。100 声明与结果差异有逐项解释，22 份受现有规则覆盖的测试另按原发现命令核对清单，不能以仅 ci/test 通过替代 |
| V38-03 | L186 | 现·放·限 | `& $py -B tools/legado_md3/audit_integration.py --upstream "$env:KIYORI_READER_UPSTREAM"`，变量指向已备好锁定提交的上游源码库。再运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderEpubFileContractTest" --no-daemon --console=plain` | 缺失输入与非法资源改值为零，核对 156 项来源、16 个 Binding，EPUB 2 和 3 均读到，若分配至隔离任务需以对应任务 XML 补证 |
| V38-04 | L187 | 现·放 | `& $py -B tools/webtoapp/integration.py audit`、`& $py -B tools/webtoapp/test_integration.py`、`.\gradlew.bat :webtoapp:testDebugUnitTest :webtoapp:shell:processDebugResources --no-daemon --console=plain` | 锁无未审差异、壳三键存在，核对映射与合并 manifest。逐项标记 12 份上游资源的测试归属，仅实际测试报告可计已执行 |
| V38-05 | L188 | 补·放，未见类 `*CodexProtocolFixtureContractTest` | `.\gradlew.bat :app:testDebugUnitTest --tests "*CodexProtocolFixtureContractTest" --tests "*CodexRpcTranscriptTest" --tests "*ObjectBoxModelIdentityTest" --no-daemon --console=plain` | 三组真实样本被读取，版本或摘要负例能明确报告偏差，重复与迟到场景不新建第二状态，旧 ObjectBox 模型仍可读取 |
| V38-06 | L189 | 拟·机·限 | `& $py -B -m unittest ci.test.test_manual_verification_inputs`。仅在终端独立输入已按契约备齐的环境另运行 `& $py -B ci/script/check_ubuntu_rootfs_asset.py --repository .` | 五项手动记录有责任人和副作用，源归档验证与 APK 验证分列。Shower 和三个探针须由维护者在授权隔离设备按原手册复核入口与清理结果，离线检查不得触发设备动作 |
| V38-07 | L190 | 拟·包·机 | `& $py -B -m unittest ci.test.test_resource_retention ci.test.test_asset_removal`，随后 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 清理负例均被阻断。检查实际 APK 与模板目标、表情分类、toon 双路径、媒体与许可对应，区分受构建过滤的文件。授权设备离线核查原有模板展开、表情读取及 MMD 渲染，构建通过不能代替现场结果 |

<a id="q39"></a>

#### 39 剩余 177 条长尾架构违例与 Top 30 巨石文件同包拆分（增量深挖）

[原篇 39](../reports/39_architecture_boundaries_and_monolith_splitting.md) · 第 7 章 371–377 行，第 8 章 378–393 行 · 10 项 · [回目录](#matrix)

**S5→S5 · R48 条款 02、04、05、10**　按本篇原 F 序对应 G302、G303、G304、G305、G306、G307、G308、G309。架构，39 比实际声明、禁止边多重集及公开 ABI。换禁边抵消、改锁遮蔽、包名推断所有权拒绝。

共用条件（原 L380）　以下均为具备相应输入后在产品仓单独执行的建议，未运行。每次 Gradle 串行执行。筛选套件前先核测试发现数量，零用例不算通过。旧诊断未闭合时保留失败证据，不能因候选少报几条就宣告整门通过。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V39-01 | L384 | 现 | F39-01、06、07 · `& $py -B ci/script/check_architecture_boundaries.py --phase m03`，基线和候选各留完整输出 | 当前真实分母逐项还原，分开 A5r、A7–9 与前七批，候选无未审新边，最终全量退出成功 |
| V39-02 | L385 | 补·放 | F39-01、06、07 · `& $py -B -m unittest discover -s ci/test -p test_architecture_boundaries.py`，补第 7 节正反例后重跑 | 禁根、全名、同数异集、继承超额、主题缺内容均能被拒 |
| V39-03 | L386 | 补·放 | F39-01、02 · `.\gradlew.bat :app:testDebugUnitTest --tests "*CodexQuota*" --tests "*Antigravity*" --tests "*RuntimeSandboxStorageAndWorkspaceContractTest"`，加结算故障夹具 | 旧全局额度不恢复，换代拒旧回调，清理和结算各一次，越界读取失败 |
| V39-04 | L387 | 补·机 | F39-03 · `.\gradlew.bat :app:testDebugUnitTest --tests "*AppDatabase*" --tests "*RoomDatabase*"`，另用隔离设备副本逐级迁移、旧包恢复并中断换库 | 34 至 37 各步完整性、外键和消息变体无损，坏包失败后原库可开，不含凭据 |
| V39-05 | L388 | 补·放 | F39-04 · `.\gradlew.bat :app:testDebugUnitTest --tests "*EnvironmentEditorCommitTest" --tests "*PackageEnvironment*"`，另验空间切换与退出 | 部分提交仅推进成功键，冲突保留草稿，原空间单一实例 |
| V39-06 | L389 | 补·放 | F39-05、03 · `.\gradlew.bat :app:testDebugUnitTest --tests "*QuestionBank*" --tests "*ChatHistory*" --tests "*MessageProcessingDelegateTest"`，补并发答题、索引暂停和持久化拒绝 | 锁内重读且无重复判题，断点可续，未确认正文及工具不发布 |
| V39-07 | L390 | 补·机 | F39-06、07 · `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriSoftwareHome*" --tests "*KiyoriShell*" --tests "*KiyoriThemePack*"`，另做真机明暗、分屏、字体和来源返回对照 | 账户退出只消耗一次，重建不串页，主题预览可撤，视觉冲突有裁决 |
| V39-08 | L391 | 补·机 | F39-02、05 · `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserDownload*" --tests "*KiyoriBrowserHome*"`，真机切 WebView、前后台、取消下载、恢复分段 | 同一共享会话，旧视图回调无效，系统与内部任务不互接管，合并一次 |
| V39-09 | L392 | 补·放·机 | F39-05、08 · `.\gradlew.bat :app:testDebugUnitTest --no-daemon --console=plain`，加入 M09、17、18、24 字节及 ABI 对照，核来源锁与 R 模块独立行为 | 门面和默认参数不漂移，原始脚本逐字节一致，上游及兼容输入无差异，未测的库现场不得签收 |
| V39-10 | L393 | 现·包·限 | F39-01 至 08 · `& $py -B ci/script/check_formal_readiness.py --repository . --require-main`，随后 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` 并核验实包 | 准备检查和构建成功，应用身份、Manifest、进程、独立壳和离线输入符合原合同，构建不能替代 V39-03 至 09 的现场验收 |

<a id="q40"></a>

#### 40 Rust 四个 Crate 的工程安全、JNI 可靠性与性能审计

[原篇 40](../reports/40_rust_crates_safety_clippy_and_ffi_audit.md) · 第 7 章 184–190 行，第 8 章 191–204 行 · 8 项 · [回目录](#matrix)

**S3→S5 · R48 条款 01、05、09**　按本篇原 F 序对应 G310、G311、G312、G313、G314、G315、G316、G317。Rust/JNI，40 核原异常、回执顺序及 Android 实库。错误当空成功、宿主 DLL 代替实包拒绝。

共用条件（原 L193）　以下均为未来获准环境的建议命令，本轮未执行。V40-02 至 V40-05 使用同一份 V40-02 生成的 Windows 宿主库。验证失败保留状态，禁止把宿主结果外推至设备。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V40-01 | L197 | 现 | F40-03/04/08 · `cargo +1.100.0 clippy --locked --workspace --all-features --lib --no-deps -- -D clippy::unwrap_used -D clippy::expect_used -D clippy::panic -D clippy::unreachable`，另跑 `cargo +1.100.0 test --locked --workspace --all-features` | 首轮区分词法基线与实际诊断，整改后生产目标无上述违规，四包和恢复集成测试均入列，含两 JNI 包原有五项用例 |
| V40-02 | L198 | 补·放 | F40-01/02/04 · `cargo +1.100.0 build --locked -p kiyori_search_jni -p kiyori_runtime_jni` 后 `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java target/debug/kiyori_search_jni.dll` | 两入口同形，错误无部分块，取消先于输入读取，陈旧编号无影响，非法代理项和空元素拒绝，无 JNI 警告 |
| V40-03 | L199 | 补·放 | F40-01/02/03/06 · `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/ai/KiyoriResponsesCore.java target/debug/kiyori_runtime_jni.dll` | HTTP 双表及原编译错误一致，NUL 和补充字符无损，已确认状态、未知扩展、缺失和零计数分别符合审阅后的合同，回执失败不发布 |
| V40-04 | L200 | 补·放 | F40-02 · `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/memory/KiyoriMemoryCore.java target/debug/kiyori_runtime_jni.dll` | 图 v1、区间、超限及非法文本结果稳定，Kotlin 子串可按偏移读取，无跨代理切分 |
| V40-05 | L201 | 补·放·测·限 | F40-02/07 · `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/anima/AnimaTokenizerBridge.java target/debug/kiyori_runtime_jni.dll`，另在已有受权模型 lease 下核对原夹具 | 原拒绝码、pending 优先、无异常裸 null 防线通过。有效模型另验 ID、权重、EOS 和峰值，缺模型保留待验 |
| V40-06 | L202 | 补·放 | F40-05/06 · `./gradlew.bat :app:testDebugUnitTest --tests "*NativeCodeSearchTest" --tests "*KiyoriNativeSearchTest" --tests "*KiyoriCommittedResponsesStreamTest" --tests "*KiyoriMemoryCoreTest" --no-daemon --console=plain` | 合法空包通过、缺字段及部分坏块整包失败，展示路径不泄漏宿主路径，已关闭会话无复用，快照提交顺序及内存图映射一致 |
| V40-07 | L203 | 补·机·测 | F40-07 · `cargo +1.100.0 test --locked --release -p kiyori_core --test responses_recovery`，同设备同数据分别采集基线与候选的 Android Studio Memory Profiler 原生分配及 `adb shell dumpsys meminfo com.kiyori` | 固定长流和搜索语料分别测量预热后至少五轮，比较峰值、分配次数、累计字节和尾耗时。输出字节、摘要、取消与重放完全一致，分配或峰值改善超出基线波动，耗时不退化才合入 |
| V40-08 | L204 | 现·包·机·限 | F40-01/02/08 · `./gradlew.bat :app:buildNativeRipgrep :app:buildNativeRuntime :app:assembleDebug --no-daemon --console=plain`，复核有效编译参数和目标 panic cfg，再按 `tools/android/README.md:92–98` 用 `& $py -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 <独立可信证书摘要> --report <新报告路径>` | 实际 release 原生库为 unwind，22 导出与四类绑定无差异，16 KB 和 APK 身份通过。ARM64 设备另验正常调用、取消、会话关闭和写后恢复，无终止、重复发布或静默回退 |

<a id="q41"></a>

#### 41 7 个 C/C++ 原生库、JNI 边界安全与 16 KB 对齐审计

[原篇 41](../reports/41_cpp_native_libs_jni_and_16kb_audit.md) · 第 7 章 158–165 行，第 8 章 166–181 行 · 10 项 · [回目录](#matrix)

**S3→S5 · R48 条款 05、07**　按本篇原 F 序对应 G318、G319、G320、G321、G322、G323、G324、G325、G326。C++/JNI，41 核真实终止、引用释放、ELF 和 ZIP。重复释放、页对齐仅验一层或压缩方式误判拒绝。

共用条件（原 L168）　以下命令均未执行。仅在获准的完整开发环境串行运行，先准备受管工具链、固定输入、离线样例和可信证书。A、B、C、K 所列新增测试须先落地。设备类和方法名均为提案。`<APK>`、`<ELF>` 等由对应变体的实际路径替换，记录退出码、构建身份及脱敏计数，不覆盖历史旁件。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V41-01 | L172 | 拟·机，未见类 `*CppTerminalContractTest` | F41-01/02 · `.\gradlew.bat :app:testDebugUnitTest --tests "*CppTerminalContractTest" --no-daemon --console=plain`，随后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#streamTerminal"` | llama、MNN 文本及结构化流区分正常结束、普通停止、显式取消、回调失败，首错可见，取消仍是取消，失败不发布工具或成功终态 |
| V41-02 | L173 | 拟·机 | F41-02/03 · `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#handleLifetime"` | 用可控同步点记录模板、生成、脚本、jobs、中断、关闭、重入的进入退出顺序。关闭后无新借用，最后退出后只销毁一次，无死锁，VM 在线程有效期内删除全局引用 |
| V41-03 | L174 | 拟·放 | F41-01/03/06/07 · `cmake -S libraries/native_support/test -B <独立宿主测试目录>`，再 `cmake --build <独立宿主测试目录>`、`ctest --test-dir <独立宿主测试目录> --output-on-failure` | 假 JNI 环境逐个替代分配、获取、调用与转换返回。失败后普通 JNI 调用数为零，作用域释放守恒，挂起异常原样返回或被明确接收，线程附着计数平衡 |
| V41-04 | L175 | 拟·机·限 | F41-04/06 · `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#tensorAndImage"` | 合法模型、位图、映射读写与原基线一致。契约拒绝分支由假后端验证，拒绝时零写入，三类 reshape 缓存一致，Bitmap 成功锁定与解锁等数，回调副本和 VARP 归零 |
| V41-05 | L176 | 拟·机·限 | F41-05/07 · `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#rendererLifecycle"` | 已授权本地 DragonBones、FBX、MMD 样例切换、暂停及重建，旧回调不影响新代，时长读取和销毁互斥，显式清空仍可用，摘要 8 / 6 与顶点步幅保持一致 |
| V41-06 | L177 | 拟·机 | F41-01/03/06/09 · `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#callbackRefs"`，使用已启用 CheckJNI 的测试环境 | 覆盖 QuickJS 主机错误信封、MNN 音频替换、历史遍历、Anima 进度与失败回调。无 CheckJNI 告警、局部引用无随迭代增长趋势，不复用过期全局引用，敏感内容不入日志。设备不具备对应运行时则该项仍待验 |
| V41-07 | L178 | 补·包，未见类 `*ShellLauncherElfTest` | F41-08 · `.\gradlew.bat :buildSrc:test --tests "*ShellLauncherElfTest" --no-daemon --console=plain`，再 `.\gradlew.bat :app:buildShellIdentityLauncher --no-daemon --console=plain`，`llvm-readelf -lW build/android/app/generated/shellIdentityLauncherAssets/operit_shell_exec` | 正式与手工产物名字对齐，程序头、同余、范围均通过。两项共用任务的输出和约束不串用。正式资产解压后摘要等于生成物，不执行身份切换 |
| V41-08 | L179 | 拟·包·限 | F41-08/09 · `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，再 `& $py -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 <可信摘要> --report <新路径>`，补跑 `& $py -B -m unittest discover -s tools/android/test -p test_cpp_delivery.py` | 审计规则正反夹具、签名、身份、单共享 C++ 供应者、依赖闭合、ZIP 及全部 LOAD 合格。预编译 Sherpa、传递库、六库、资产各有记录，无缺项被当作通过 |
| V41-09 | L180 | 现·包·限 | F41-09 · 获准的本机签名环境运行 `.\gradlew.bat :app:assembleRelease --no-daemon --console=plain`，在构建树 `rg --hidden --no-ignore -n -g compile_commands.json -g build.ninja -e visibility -e strip -e NDEBUG -e "-O[0-3szg]" -e max-page-size .cxx/android`，对每份编译及打包样本运行 `llvm-readelf -W -S -d -n --dyn-syms <ELF>` 和 `javap -s -p <对应类文件>` | 记录真实生效选项及大小，不外推调试配置。逐项核定 120 个同编声明、1 个额外兼容名称、23 个预编译声明的绑定方式和三项 Anima C++ 合同。保留可回溯未剥离符号，Debug 与 Release 分别验收，不用 Debug 身份检查替 Release 背书 |
| V41-10 | L181 | 现·包·机·限 | F41-05/08/09 · 对每一正式候选运行 `apksigner verify --verbose --print-certs <APK>`、`zipalign -c -P 16 -v 4 <APK>`、`llvm-readelf -lW <ELF>`。分别在已授权 4 KB 与 16 KB 环境用 `adb shell getconf PAGE_SIZE` 确认页大小，随后在对应设备回归已安装同一摘要的候选 | 证书与独立可信摘要一致，压缩方式、解包与 ELF 验收各自成立。两类设备原生库装载、模型与脚本正常退出、预览释放、Shower 按本屏 epoch 解绑均符合原合同。无真实样本或设备时不宣称 16 KB 兼容已完成 |

<a id="q42"></a>

#### 42 内置 JS/TS 扩展包（`extensions/` 与 `assets/packages/`）专项审计

[原篇 42](../reports/42_extensions_js_ts_ecosystem_audit.md) · 第 7 章 219–224 行，第 8 章 225–238 行 · 8 项 · [回目录](#matrix)

**S1→S3 · R48 条款 03、04、09**　按本篇原 F 序对应 G327、G328、G329、G330、G331、G332、G333。扩展，42 比编译前快照和生产白名单，回放桥接。测试输出入包、未知请求结果再发拒绝。

共用条件（原 L227）　以下均未执行。命令面向获授权、依赖齐备且隔离的开发副本，在产品仓根串行运行，Python 为项目虚拟环境。新测例和同步隔离改造先落地再运行对应项。禁用真实账号、发送、设备热重载和实网。当前数目只作本基线断言，后续按已审清单求集合。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V42-01 | L231 | 现 | F42-05 · `node node_modules/typescript/bin/tsc -p extensions/tsconfig.json --pretty false`，`npm run build:examples:github`，`git diff --exit-code -- extensions apps/android/src/main/assets/packages` | 先保存提交快照，重编 54 对根 TS、1 个 GitHub bundle 与快照逐字节核对，核对 3 个直接 JS 未改，40 对正式副本无差。另查缺失及额外文件，不靠 diff 检查未跟踪输出 |
| V42-02 | L232 | 补·放 | F42-01、05 · `& $py -B -m unittest ci.test.test_toolpkg_sync ci.test.test_pr_check`，`& $py -B -m unittest discover -s tools/example_packages -p test_audit_packages.py` | 模拟 normal/test 两种计划、输出被改、缺项、缓存冷暖与锁变化；测试区与正式区隔离，主目录无额外归档或示例，双作业条件仍受覆盖 |
| V42-03 | L233 | 补·包·机 | F42-01 · `./gradlew.bat :app:testDebugUnitTest --tests "*BuiltInPackageMetadataContractTest" --tests "*PhoneAutomationRetirementTest" --no-daemon`，`./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，`& $py -B tools/example_packages/audit_packages.py --apk build/android/app/outputs/apk/debug/app-debug.apk` | 乙改造后核 40 个普通 JS 和 14 个生成归档，无多项、重名或退役名。升级夹具清两名偏好、拒导入并保留无关包。另在获授权测试设备离线核验注册、启停与历史卡片，记录外部目录状态，不能用 APK 代替现场 |
| V42-04 | L234 | 拟·放 | F42-02、04 · `node --test tools/example_packages/http_bridge.test.mjs tools/example_packages/write_request_policy.test.mjs tools/example_packages/remote_kiyori.test.mjs` | 断言普通、流式、multipart 参数和单位；模拟读写超时、非成功正文、丢回执，写请求一次、无自动重送，原业务 ID 可查、日志和错误结果无合成敏感标记或原堆栈 |
| V42-05 | L235 | 拟·放 | F42-03、04 · `node node_modules/typescript/bin/tsc -p extensions/qqbot/tsconfig.json`，`node --test tools/example_packages/qqbot_send_contract.test.mjs` | 群与私聊、自动回复均覆盖有效回执、允许空体、无效体、明确拒绝及未知态；不虚报成功、不擅自补发，不改变 token、gateway 和本地控制判据 |
| V42-06 | L236 | 拟·放 | F42-06 · `node node_modules/typescript/bin/tsc -p extensions/deepsearching/tsconfig.json`，`node --test tools/example_packages/deepsearching_hook_contract.test.mjs tools/example_packages/kiyori_editor.test.mjs` | 校验 Hook 标准与兼容形状、缺省字符串、取消注销和迟到结果。非包跳过，读取与删除失败可区分且不暴露路径，HJSON 可读 |
| V42-07 | L237 | 补·放 | F42-02、07 · `node --test tools/example_packages/code_runner_runners.test.mjs tools/example_packages/code_runner_python.test.mjs tools/example_packages/terminal_timeout.test.mjs` | 用模拟终端对齐 21 个导出、旧 data、stdout/stderr、退出码、超时和会话；新增独立烟测函数字符串验证、完成回调抛错只尝试一次，诊断无原始异常 |
| V42-08 | L238 | 补·放 | F42-02、07 · `node --test tools/example_packages/builtin_reliability.test.mjs tools/example_packages/qweather.test.mjs` | 20 个导出不变，日期、手电筒未知态、天气部分失败、编辑待确认与完成异常均按原协议交付，唯一 weather_service、唯一完成点、无重复业务操作 |

<a id="q43"></a>

#### 43 WebChat 前端与 Codex/Antigravity 配套运行时审计

[原篇 43](../reports/43_webchat_and_companion_runtimes_audit.md) · 第 7 章 144–150 行，第 8 章 151–168 行 · 12 项 · [回目录](#matrix)

**S2→S4 · R48 条款 02、03、05、09**　按本篇原 F 序对应 G334、G335、G336、G337、G338、G339、G340、G341、G121、G342、G343、G344。Web 和配套，43 比首帧、会话、二进制身份及关闭。迟到回调生效、私有输入缺失仍交付拒绝。

共用条件（原 L153）　以下 12 项均未执行。命令供授权开发环境串行使用。拟建脚本及测试须先随相应 PR 落地，依赖、许可输入与合成样本预置。设备仅用隔离测试环境与假服务。不操作真实账号或重放生产请求。`$apk`、`$codexApk`、`$agyApk` 为同批本地成品路径。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V43-01 | L157 | 拟·放 | F43-01 · `node apps/web-chat/scripts/check-turn.mjs --case interruption` | 首帧前断连、截断、取消、首帧后错误分型正确，未知不宣称未发，单次 POST，读历史不触发重提 |
| V43-02 | L158 | 拟·放 | F43-02 · `node apps/web-chat/scripts/check-turn.mjs --case ownership` | 换会话、窗口、令牌后，旧事件不改新视图，原队列无卡住项，错 chat_id 拒收 |
| V43-03 | L159 | 拟·放 | F43-03 · `npm --prefix apps/web-chat run typecheck`，`node apps/web-chat/scripts/check-turn.mjs --case upload` | 缺 ID 不进 ready，混合批、重试、移除、迁移和过期逐件闭合，受理清理数等于实交数 |
| V43-04 | L160 | 现·放 | F43-04 · `npm --prefix apps/web-chat run build` 后 `npm --prefix apps/web-chat run preview -- --host 127.0.0.1`，离线夹具对比两种外观 | 普通文本及 Markdown 保真，结构块仅生成准许节点和属性，拒绝有提示，原文未改 |
| V43-05 | L161 | 场·机·放 | F43-05 · `npm --prefix apps/web-chat run preview -- --host 127.0.0.1`，经本机测试映射验证 Android Chrome、WebView 及受支持移动浏览器 | 窄屏、横竖屏、分屏、缩放、两种输入栏、全屏输入和弹层均可操作，键盘收起不留空隙，监听随卸载清零 |
| V43-06 | L162 | 拟·包·测 | F43-06 · `npm run build:webchat`，`./gradlew.bat :app:assembleDebug`，`node apps/web-chat/scripts/check-delivery.mjs --apk "$apk"` | 同工具链基线与候选逐路径对账，列出首屏 JS/CSS 原值和 gzip、完整 dist、APK web-chat 条目压缩前后字节，无遗漏和未审增量 |
| V43-07 | L163 | 补·机·限，未见类 `*RuntimeOpenGuardTest` | F43-07 · `./gradlew.bat :app:testDebugUnitTest --tests "*RuntimeOpenGuardTest"`，另在隔离设备验证已授权新旧配对 | 主版不合拒绝，旧次版按能力工作，错 ID 或 epoch 不交付，原拒绝码保留 |
| V43-08 | L164 | 补·机·限 | F43-08 · `./gradlew.bat :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest`，隔离设备重复开启、停止、解绑后以 `adb shell ps -A -o PID,PPID,NAME` 核对测试进程 | 第二管道失败不留 FD，正常退出与强制退出有确认，无遗留子进程及伴随进程，无法确认时不释放保护 |
| V43-09 | L165 | 拟·放，未见类 `*RuntimeOpenGuardTest*late*` | F43-09 · `./gradlew.bat :app:testDebugUnitTest --tests "*RuntimeOpenGuardTest*late*"`，拟建 late 系列假 Binder 用例 | 阶段超时、迟到成功、取消、已连接后失联均一次清理，工作队列有界且不重发 |
| V43-10 | L166 | 拟·包·限 | F43-10 · `./gradlew.bat :codex-runtime:verifyCodexRuntimeInputs :antigravity-runtime:verifyAntigravityInput`，私有环境 `& $py -B tools/android/check_companion_delivery.py --codex "$codexApk" --antigravity "$agyApk"` | Debug 与 clone 分别记录四个程序的唯一 ABI 条目及摘要，锁与握手常量一致，未授权二进制不进入公共 CI |
| V43-11 | L167 | 补·放 | F43-11 · `./gradlew.bat :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest`，两模块补入泵的合成长行、空行和多字节跨块样本 | 读取缓存有界、条数受限、入环总量不超 64 KiB，持续排空且不留原文 |
| V43-12 | L168 | 补·放，未见类 `*LeaseIdentityTest` | F43-12 · `./gradlew.bat :antigravity-runtime:testDebugUnitTest --tests "*LeaseIdentityTest"` | 首建一次，非首次读错原件不变，登录或退出跨代旧回合拒绝，额度并行不回收会话，凭据不进入宿主或测试记录 |

<a id="q44"></a>

#### 44 CI/脚本制度、质量门禁完整性与防退化契约测试蓝图

[原篇 44](../reports/44_ci_governance_and_contract_guard_blueprint.md) · 第 7 章 189–213 行，第 8 章 214–229 行 · 10 项 · [回目录](#matrix)

**S0→S5 · R48 条款 07、09**　按本篇原 F 序对应 G345、G346、G347、G348、G349、G350、G351、G352、G353、G354。CI，44 校事件、必检集、冷准备和产物。缺输入继续、跳过绿、事件越权分发均拒绝。

共用条件（原 L216）　以下均未执行。命令由后续获准开发人员从产品根在固定环境运行，Python 使用项目虚拟环境。拟增测试须在对应工单交付后执行。Gradle 串行，临时夹具不得指向工作区真实输入。远端只读查询仅限以后获得授权时，不触发新运行或写操作。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V44-01 | L220 | 拟·放·限 | F44-01。`& $py -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`。有授权后 `gh run view $runId --json event,headSha,conclusion,jobs` 分别核两条流程 | 冷检出先验固定引用再准备源码，完整 readiness 成功才继续。两必需文件分别缺失、错误引用、准备失败都阻断。PR 仍可收失败摘要，Build 不交付。查实际 required check 与候选 SHA，若无运行保留待验 |
| V44-02 | L221 | 补·放 | F44-02。`& $py -B -m unittest ci.test.test_android_dependencies` | 在隔离新根用合成一包、四包对照缓存命中和未命中，摘要不符、最后一包坏、NDK 缺项、已有受保护目录和链接全部先拒绝。原文件逐字不变。真实归档锁须独立核准后才验消费 |
| V44-03 | L222 | 拟·放 | F44-03。`& $py -B -m unittest ci.test.test_pr_check ci.test.test_route_coverage` | 第 4 章十个现存样本、改名、删除、混合、未知输入、共用构建脚本均回放，核 PR、push、最终 Gradle 任务及登记差异。保留合成前缀测试 |
| V44-04 | L223 | 拟·包·限 | F44-04。`& $py -B -m unittest ci.test.test_workflow_execution ci.test.test_android_export ci.test.test_android_audit`。获准完整 Debug 构建并经原审计导出后 `& $py -B tools/android/export_android.py --verify` | push 与两个 Debug 名称同验签、审计、旁车，缺任何一项禁止上传。其余三个任务不伪报 Debug 验收，真实分发另授权 |
| V44-05 | L224 | 拟·放·机 | F44-05。`& $py -B -m unittest ci.test.test_contract_facts ci.test.test_gate_results ci.test.test_architecture_layout ci.test.test_localizations`，`java ci/contract/GuardSuite.java --self-test`，`& $py -B ci/script/check_architecture_boundaries.py --repository . --phase m03 --json` | 第 7 章每组正反样本得到准确规则 ID。篡改基准、减少分母或跳过必验不得绿。原架构检查全量结论单列。真实迁移按 V21-02/03，设备语义按 11、主题按 07 独立复核 |
| V44-06 | L225 | 现·放 | F44-06。依已锁离线测试依赖 `node --test tools/compose_dsl/toolpkg_api_runtime.test.mjs tools/example_packages/qweather.test.mjs ci/test/music_source_bridge.test.cjs`，`npm run test:toolpkg:types` | 对照全部 30 个工具 Node 入口和额外音乐桥，逐个具备触发归属或明确排除理由。新增、删除测试及空发现回放，未启动 live 工具 |
| V44-07 | L226 | 拟·放 | F44-07。`& $py -B -m unittest ci.test.test_android_audit ci.test.test_anima_native_build ci.test.test_gate_results` | 同摘要同工具输入只生产一次图像结果，独立报告和嵌套结果逐字段等价，变更 APK 或缺字段必须失败。两阶段 Python 测试仅在输入与覆盖确证相同时归并 |
| V44-08 | L227 | 补·放 | F44-08。`& $py -B -m unittest ci.test.test_repo_hygiene` | 模拟 Git 0、2、其他错误与无可解析行，状态 2 永不变绿。另验脏树、二进制、受管编码错误、坏 JSON/XML 和候选计数守恒 |
| V44-09 | L228 | 拟·放·限 | F44-09。`& $py -B -m unittest ci.test.test_ubuntu_install_evidence`。在独立授权的终端输入与 Bash 环境 `& $py -B ci/script/check_ubuntu_install_contract.py --repository . --skip-execution`，另次去掉跳过参数 | 语法、跳过、执行失败、完整通过四种结果可区分。跳过模式不出现行为通过，需行为证据时明确拒绝 |
| V44-10 | L229 | 拟·放 | F44-10。`& $py -B -m unittest ci.test.test_issue_workflow` | 仅模拟 API，覆盖打开与分页、PR、正文补充、人工评论、部分成功、重试、并发。状态冲突停止写入，无真实工单操作 |

<a id="q45"></a>

#### 45 领域契约与用户指南深度内容漂移核查（增量深挖）

[原篇 45](../reports/45_markdown_docs_drift_and_todo_governance.md) · 第 7 章 360–371 行，第 8 章 372–391 行 · 12 项 · [回目录](#matrix)

**S1→S5 · R48 条款 08、10**　按本篇原 F 序对应 G355、G356、G357、G358、G359、G360、G361、G362、G363、G364、G365、G366、G315、G367、G368、G369、G370、G371。事实与指南，45 双向追索入口和 owner。文档结构通过但事实不符、缺现场却标完成拒绝。

共用条件（原 L374、L391）　下列 12 项均未执行，命令仅供配置齐备的开发环境在产品根使用。JVM 过滤器是现有入口，缺失场景按第 7 节另补，再记录命中数量、变体、设备、关键状态和失败证据。真机步骤在隔离测试资料上操作，启动命令只打开应用，不能代替手动验收。 完成标准是正文、现有实现和可复查证据一致。任一动态结果冲突均保留待验记录，先回到对应条件和所有者重新裁决。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V45-01 | L378 | 补·机 | `.\gradlew.bat :app:testDebugUnitTest --tests '*KiyoriArtifactStoragePolicyTest'` | 从两个设置页和可达侧栏分别保存两个环境，刷新、重启后比对偏好与既有会话。模拟第二次失败和中断，记录补偿范围。 |
| V45-02 | L379 | 补·机 | `.\gradlew.bat :app:testDebugUnitTest --tests '*AgentProjectTest' --tests '*ToolboxPreferencesTest'` | 新装、显式空快捷、旧快捷、0/1/24/25 条路径样本，核实无补回、有效目录边界与项目入口。 |
| V45-03 | L380 | 补·放·机 | `.\gradlew.bat :app:testDebugUnitTest --tests '*NativePlanModeAndChangesTest' --tests '*SubagentCoreTest'` | 比较保存与请求执行、父计划开关、只读继承、全局禁用和必需能力被拒绝。真机复核五页签及编队审批。 |
| V45-04 | L381 | 场·机 | `adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1` | 中文与英文、窄屏大字、三种设置来源逐条对 19 行、搜索、五组权限、引导、协议返回。旧截图只标观察版本。 |
| V45-05 | L382 | 补·机 | `.\gradlew.bat :app:testDebugUnitTest --tests '*KiyoriEntitlementCatalogTest'` | 核对当前开关与无票据状态，SDK 31 前后检查启动门槛，区分停用本地强制与服务端校验。 |
| V45-06 | L383 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests '*DeepSeekWebSearch*Test' --tests '*OpenAIHostedWebSearch*Test'` | 用假 Key、模拟传输验证两包默认关闭、启用后的工具与页面投影、探测可达性、空值和非 HTTPS、解析错误、结果卡。不得用真实付费请求代测。 |
| V45-07 | L384 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests '*LogConsoleRecordsTest'` | 五个来源均用隔离假日志。核对仅前三项实时、取消不清理、确认只影响目标、活跃图片任务跳过、导出仍需核对。 |
| V45-08 | L385 | 补·机 | `.\gradlew.bat :app:testDebugUnitTest --tests '*ToolboxCatalogTest' --tests '*KiyoriIconColorsTest' --tests '*ImageEditorLayoutTest'` | 核对三态轮转、旧 ID 与可见项、主题与图形角色。真机测搜索栏、文件管理溢出菜单和四种图像布局，保留缩放证据。 |
| V45-09 | L386 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests '*MemoryRetrievalScorerTest'` 与 `cargo test -p kiyori_core usage` | 对照同一候选集的逐项贡献。复用 PR40-B 对未知字段、非空计数、4 MiB 流边界与 JNI 入参的验证，另核 JNI 真实调用。 |
| V45-10 | L387 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.player.Music*Test' --no-daemon --console=plain` | 记录非零音乐类命中与结果。另用 `.\gradlew.bat :app:dependencyInsight --dependency androidx.webkit:webkit --configuration debugRuntimeClasspath` 查实际解析版本及系统能力差异。 |
| V45-11 | L388 | 场·机 | `adb shell monkey -p com.kiyori -c android.intent.category.LAUNCHER 1` | 真机用模拟定位及服务检查天气、城市管理和相机来源。独立校验音乐既有安装激活、媒体任务并发、阅读进程返回、打包桥两方向阈值与独立壳隔离。 |
| V45-12 | L389 | 现 | `& $py -B ci/script/check_documentation.py --base $baseSha` | 修文后执行既有检查，再按第 7 节做语义复核。核对 40 个文件的工单归属、链接与历史原文，根 README 双份零差异。脚本通过不能替代前 11 项。 |

<a id="synthesis"></a>

### 汇总复验，独立 25 项

以下仅复验跨篇合并、里程碑和红线。V46、V47、V48 仍各自待验，不改变 388 项的分母。命令中如有报告库维护步骤，必须先结束产品验收，再由获权维护者在报告库独立运行。

<a id="q46"></a>

#### 46 跨报告去重、冲突仲裁与全局 Finding 总库

[原篇 46](../reports/46_synthesis_dedup_and_conflict_resolution.md) · 第 7 章 707–713 行，第 8 章 714–725 行 · 6 项 · [回目录](#matrix)

去重别名仅合写，分验原调用链及旧图余项。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V46-01 | L720 | 拟·放·限 | `& $py -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`，后者拟建。获授权后分别查 PR 和 Build 的 `gh run view $runId --json event,headSha,conclusion,jobs` | G345 全新工作区准备后才消费。错误引用、缺任一必需文件、准备失败均阻断，正常候选不因时序失败。无对应远端运行不销账 |
| V46-02 | L721 | 拟·机 | `.\gradlew.bat :app:connectedDebugAndroidTest`，含拟增 RecoveryPresentationTest。按 V03-08、V04-07、V05-08 分别走冷主进程、预热、偏好故障、切换和旋转 | G019、G020 先恢复，镜像唯一发布，救援窗口无宿主直接订阅，普通浮窗不退化，未执行恢复时不自动换库 |
| V46-03 | L722 | 补·放 | `.\gradlew.bat :app:testDebugUnitTest --tests "*AntigravityChannelHandoffTest" --tests "*RuntimeOpenGuardTest" --tests "*MaintenanceLeaseClockTest" --tests "*DoubaoAsrClientTest"`，前三项按原工单补建 | G121 双引擎按阶段留证，G340 身份不符不得交付。迟到与构造失败关闭恰一次，禁重发。G263、G268 另验墙钟跳变、负龄与来源切换 |
| V46-04 | L723 | 拟·机 | `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin`，再 `.\gradlew.bat :app:connectedDebugAndroidTest`，按 V21-01、V21-02 和 V01-07 分别保留原处理器及隔离候选资料 | 先取得原 37，再分验外键开启及关闭的 30→31 关联、旧库重开、DAO、identity hash、ObjectBox UID 与备份。任一不等停试验 |
| V46-05 | L724 | 补·包 | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:shell:assembleRelease`，另跑 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriDshControlsTest"`，随后串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 工坊固定来源和适配差异可审，独立壳无宿主接入。A/D 九项只有一份改动，分别留 UI 结果。以同变体实际签包重算差异。两条旧 P0 另用合成标记核日志及桥接可达性，未覆盖的路径不得销账 |
| V46-06 | L725 | 拟·放·限 | `cargo test --locked -p kiyori_core usage`，按 V40-03 补 JNI，另跑 `.\.venv\Scripts\python.exe -B -m unittest tools.android.test.test_audit_selection_coverage`（拟建）。正式投稿后由报告库维护者在报告库运行 `python -B -X utf8 tools/library.py check` | G315 三层协议证据一致，五类选测样例均含直达及约定消费者。按第 7 章重放归属、锁和 UID 差异反例。资料库检查只证明正式资料完整，不能替代本地交接表和产品验收 |

<a id="q47"></a>

#### 47 全局 ROI 优先级矩阵与分阶段打磨总排期图

[原篇 47](../reports/47_synthesis_priority_roadmap_and_roi_matrix.md) · 第 7 章 275–290 行，第 8 章 291–307 行 · 9 项 · [回目录](#matrix)

逐里程碑留证，成本与收益按同口径对照。

共用条件（原 L293、L307）　以下均为主开发机后续建议。使用产品仓根目录、项目 `.venv` 及受信输入，按表中次序逐条串行。标为拟增的夹具或测试方法须先落地并确认能被发现。命令是各阶段代表入口，完整断言仍逐项追踪源 V，不能用这 9 行冲销 388 项。仅在获准的隔离环境和合成数据上操作，不提交、不推送。设备、远端及真实服务证据分列。 交接时由 49 将命令展开为同 SHA、同输入、同断言的证据组，50 先锁写集和依赖再派工。复核发现原号失效时保留映射与失效原因，重新评分。任何尚未取得现场证据的条目继续保持 `verification_pending`。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V47-01 | L297 | 拟·放·限 | M0。先 `& $py -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`（后者拟增），再在准备好的 main 基准执行 `& $py -B ci/script/check_formal_readiness.py --repository . --require-main`。形成候选后另跑 `& $py -B ci/script/check_fresh_clone.py --repository .` | 冷工作区按正确引用准备后两份输入可读，缺任一仍拒绝。授权后对照两条实际运行的事件与候选树，PR 不套 main 限制，临时 clone 不替原树 |
| V47-02 | L298 | 补·放 | M1。先 `& $py -B -m unittest ci.test.test_select_targeted_tests ci.test.test_pr_check`，再 `& $py -B tools/android/select_targeted_tests.py libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt tools/example_packages/test_audit_packages.py`，审查输出后分别执行，扩展至 V38-01、02 | 宿主、两配套运行时和工具自身均入计划，回报同候选真实用例。整体验证仍覆盖删除、重命名、资源与六模块映射 |
| V47-03 | L299 | 补·放 | M1。执行 `& $py -B -m unittest ci.test.test_android_dependencies ci.test.test_toolpkg_sync`，随后 `.\gradlew.bat :app:testDebugUnitTest --tests "*BuiltInPackageMetadataContractTest"` | 在隔离根核验旧输入未覆盖、失败不污染正式目录，正式包内只含预期资源，缓存命中也核清单 |
| V47-04 | L300 | 拟·放·机 | M1。拟增夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriAccountTransitionTest" --tests "*DanmakuInputRestorationTest" --tests "*DocumentLogContractTest"`，随后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTransportPolicyTest"` | 本机清除失败可见，凭据草稿和日志中无合成标记。阅读受信样本通过、校验失败不直连。另依 B 复核两旧通路、系统与文件输出，缺调用证据单列。设备 Cronet 另验 |
| V47-05 | L301 | 拟·放 | M2。扩展 `.\gradlew.bat :app:testDebugUnitTest --tests "*MessageProcessingDelegateTest"`，随后 `npm --prefix apps/web-chat run typecheck` 和拟增 `node apps/web-chat/scripts/check-turn.mjs --case interruption` | 注入最终写失败、首帧前断连与明确拒绝。没有空成功、二次 POST 或越会话结算。区分写入完成与后续朗读失败 |
| V47-06 | L302 | 拟·机 | M2。补齐恢复测试后 `.\gradlew.bat :app:testDebugUnitTest --tests "*RestoreCommitProtocolTest" --tests "*RawRestorePlanTest"`，再于隔离设备 `.\gradlew.bat :app:connectedDebugAndroidTest`，逐项核 V05-01、V23-01 至 V23-05 | R09 未静默零替换，R10 坏副本零破坏，系统和原始导出均排除敏感项。恢复后数据库、WAL、绑定和题库双库同代，无法确认保留证据 |
| V47-07 | L303 | 拟·机 | M2 固证，M5 对照。先 `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin --info`，再 `.\gradlew.bat :app:testDebugUnitTest --tests "*AgentProjectTest*" --tests "*ObjectBoxModelIdentityTest"`。拟增设备链测试后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest"` | 原 kapt 的 37 结构、30→31 关联、36 条迁移边及旧起点复核，先锁证据再测候选。生成物唯一，UID 不变。基准缺失或旧库未证则 01-F 不启动 |
| V47-08 | L304 | 补·机·测 | M3、M4。先 `.\gradlew.bat :reader:testDebugUnitTest --no-daemon --console=plain`，再 `.\gradlew.bat :app:testDebugUnitTest --no-daemon --console=plain`、`.\gradlew.bat :app:connectedDebugAndroidTest`。获准设备上用 `adb shell dumpsys activity services com.kiyori` 对照生命周期和本地 Perfetto 轨迹 | 无过滤核两池用例身份、无交集与跳过原因。按 03–20、30–33、36、40–43 原 V 验进程、JNI、焦点、帧、内存、功耗与回调。API 34–36、280dp、横竖屏、折叠、2.0×、RTL、七语与 TalkBack 矩阵逐格留证 |
| V47-09 | L305 | 现·包·测·限 | M5。依次 `& $py -B ci/script/check_architecture_boundaries.py --phase m03`、`& $py -B ci/script/normalize_lint_baseline.py --check`、`.\gradlew.bat :app:lintDebug`，按 V01-10 测量，最后串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，再 `& $py -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 $expectedCert` | 证书摘要由独立受信基准提供。核架构和 Lint 差集、同变体总字节、包身份、签名、16 KiB、完整离线资产和原生回调。收缩构建另按 27 的 V 表验证。Debug 通过不能替代收缩、设备、文档或远端验收 |

<a id="q48"></a>

#### 48 全方案红线、状态所有权与兼容性红队总复核

[原篇 48](../reports/48_synthesis_redlines_and_compatibility_audit.md) · 第 7 章 243–252 行，第 8 章 253–268 行 · 10 项 · [回目录](#matrix)

红线逐条件否决，禁止跳过来源与独立授权。

| 原验证 ID | 原行 | 前置与取证 | 操作和建议命令，先套用纠偏 | 放行条件，逐项满足，反例依 X 规则 |
| --- | ---: | --- | --- | --- |
| V48-01 | L259 | 补·放 | F48-01。`& $py -B -m unittest discover -s tools/webtoapp -p test_integration.py`，再 `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:shell:assembleRelease --no-daemon` | 24 项逐项留审阅决定，缺依据及多锚点拒绝，来源锁未漂移。独立壳无宿主类，宿主与模板分别过领域回归，未准入分支仍冻结 |
| V48-02 | L260 | 补·放 | F48-02。`.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriDshControlsTest" --no-daemon`，再 `.\gradlew.bat :reader:testDebugUnitTest :webtoapp:testDebugUnitTest --no-daemon` | 复算 25、15、77、10、9 的集合关系，9 项无双写，预检独列。独立与嵌入窗口逐项核 280dp、2.0 倍字、RTL、单次回调、Back 来源及忙态屏障 |
| V48-03 | L261 | 补·机 | F48-03。补齐 03-D 和 05-D 夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*ProcessStartupPolicyTest"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest` | 覆盖主进程、阅读、工坊、修复、崩溃、Provider 先入与旧代延迟。未静默时替换零，恢复中断保留日记；救援无需启动故障主进程，无默认值冒充已确认 |
| V48-04 | L262 | 拟·机 | F48-04。`.\gradlew.bat :app:testDebugUnitTest --tests "*AgentProjectTest*"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest"` | 先 KAPT 37，再迁移修复，再 Room KSP 隔离对照。外键开关、合法关系、身份和 DAO 一致，ObjectBox 版本及 UID 两件零差异，历史不全不放行相应边 |
| V48-05 | L263 | 拟·放 | F48-05。`& $py -B ci/script/check_architecture_boundaries.py --phase m03`，补 48-B 后 `& $py -B -m unittest ci.test.test_audit_retention_contract` | B 的 23 个声明、3 个文件和 23 个旧空叶按候选树重定，无整文件误删、无扩大目录、无批量改锁，BoundsPx 的真实消费者保持 |
| V48-06 | L264 | 补·放 | F48-06。补 26-E 后 `.\gradlew.bat :app:testDebugUnitTest --tests "*BundledEmojiAssetContractTest*"`，再 `& $py -B -m unittest ci.test.test_asset_removal` | 同批对照分类、文件数、像素、MIME、旧备份恢复、授权和净载荷。独立检离线模型与模板。无证明不替换，Debug、Nightly、Release 分开记账 |
| V48-07 | L265 | 拟·放 | F48-07。`& $py -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution ci.test.test_android_dependencies ci.test.test_toolpkg_sync ci.test.test_gate_results` | 模拟冷检出、错误 gitlink、缺项、未授权事件、旧报告、测试混装及已有本地输入。全部异常正确阻断，主树输入不改、不上传、不写 issue。真实受信 CI 另验 |
| V48-08 | L266 | 现·包·机·限 | R48-01、04、05。`cargo +1.100.0 test --locked --workspace --all-features`，再 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，结合 V40-02–04 与 41 的实包验收 | 对应宿主、配套、壳分别核版本身份与生成来源，核 AIDL 旧客户端、JNI 主机与设备回调、16 KB 两层对齐。只生成主 Debug 不足以验配套或发行构建 |
| V48-09 | L267 | 补·放 | R48-02、03、06。`.\gradlew.bat :app:testDebugUnitTest --tests "*MessageProcessingDelegateTest" --tests "*MemoryRepositoryCompatibilityTest" --tests "*BackupCompatibilityAndAtomicityTest"`，补齐 43-D 后 `node apps/web-chat/scripts/check-turn.mjs --case interruption` | 未知提交无重发，恢复仅同一响应，停止或切代后不覆盖新状态，工具闭合。再按 22、23、31–33 隔离夹具验双库、导出、控屏及凭据排除，跨域未验证不得整组通过 |
| V48-10 | L268 | 现 | R48-08、10。`& $py -B ci/script/check_documentation.py --base $baseSha`，若施工起点改变改用实际起点 | 45 的 40 个文件唯一归属，D30 不重复改。根 README 默认零差异，例外五项与双语人工预览齐备。目录只再生，历史、许可证与未验状态不被覆盖。静态检查、现场验收和正式入库各自记账 |

<a id="own"></a>

## 8. 后续实测与 `verification_pending` 清单

本篇新增八个治理验证单元，均未执行。不计入专项 388、汇总复验 25 或旧图 27。命令仅供后续具备受信输入的开发机使用。沿用第 7 章变量；拟建测试必须先交付，受限部分单独授权，任一必验缺失不放行。

| 验证单元 | 状态 | 关联与前置、建议命令 | 通过与失败判据 |
| --- | --- | --- | --- |
| V49-01 | verification_pending | F49-01、04。49-A 与 44-G 后，`& $py -B -m unittest -v ci.test.test_evidence_matrix ci.test.test_gate_results`。将受审 388 键索引作为只读外部输入，另分 25、8 与历史 UID | 388 唯一、逐条复位，G 的四个双项保持验收并集。故意漏一、重一、跨表混入、旧 SHA 或空计划均须拒绝。没有输入不能输出通过 |
| V49-02 | verification_pending | F49-01。22、32 原夹具就绪，执行 `.\gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest" --no-daemon --console=plain`，以 49-A 回放六条同命令记录，再按 V22-04、V22-07 补隔离设备结果 | 六条按各自 case 取证。缺等量错位、两次恢复或保密任一格只阻断相关项及其依赖。单份类 XML 不能使全部转绿 |
| V49-03 | verification_pending | F49-02。先 `.\gradlew.bat :reader:testDebugUnitTest --rerun-tasks --no-daemon --console=plain` 保存两池清单，再独立 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderPresentationTest" --rerun-tasks --no-daemon --console=plain`，49-B 后 `& $py -B -m unittest -v ci.test.test_evidence_identity` | 全量按当前任务图核两个互补集合、跳过与重复用例；定向只收当次 AGP XML。把旧热池 XML、缺目标或他模块过滤误标全量均须拒绝 |
| V49-04 | verification_pending | F49-03。49-B 后 `& $py -B -m unittest -v ci.test.test_evidence_identity ci.test.test_android_audit ci.test.test_android_export`。受权环境按 C9 生成真实包，再在独立样本里交叉配错旁车、映射、受信证书及安装代 | 每种错配在正确阶段拒绝。真实 Debug、普通 Nightly、优化 Nightly 均有独立摘要，不同摘要不能共享安装或回调证据。缺许可保持待验 |
| V49-05 | verification_pending | F49-04。02-A、38-A、44-F 后 `& $py -B -m unittest -v ci.test.test_select_targeted_tests ci.test.test_tool_test_targets ci.test.test_route_coverage`。以 C1 两种合法输入复跑，另用 `& $py -B tools/android/select_targeted_tests.py --base $baseSha settings.gradle.kts` 作参数负例 | 合法建议不触发测试；混用参数须以解析错误拒绝。三目录原 24 文件、共享契约的宿主与配套均有独立归属。空打印、只命中任一端、缺必跑集合均阻断 |
| V49-06 | verification_pending | F49-04。待各原单交付，逐一执行 `& $py -B -m unittest -v $module`，对照上文 40 个原模块及 48-B 另项。补 44-H 后运行 `java ci/contract/GuardSuite.java --self-test` 和 `& $py -B -m unittest -v ci.test.test_contract_facts` | 24 个原缺口逐一核归属、实际方法和输入，旧 16 个保留，48-B 单列。删一模块、空夹具、反例未触发、目录写错或仅自测无候选事实均拒绝 |
| V49-07 | verification_pending | F49-05。49-C 后 `& $py -B -m unittest -v ci.test.test_evidence_replay`。照 V01-10、V02-01、V17-02 分别采构建、测试、设备的独立对照 | 同口径可复算，混入历史 148 池、以任务时长冒充逐套排名、换机或缺失败轮均不产收益。缺设备仅保留未验分支 |
| V49-08 | verification_pending | F49-01 至 05 端到端。44-A/B/F/G 完成后 `& $py -B -m unittest -v ci.test.test_formal_readiness ci.test.test_workflow_execution ci.test.test_gate_results`，输入确认后执行 C0。获准后按 V44-01 只读确认 PR、Build 各自现有运行 | 冷检出先验证引用、备齐两输入、完整 readiness，再准入消费；错对象、任一文件缺失、越权交付、工坊上游写入或 21-B 前尝试 01-F 均不得放行。B 两旧 P0 缺任一独立证明时该链仍未验。无远端运行不得签收 |

[回到专项验收矩阵](#matrix) · [回到最小命令](#commands)

### 可核验源码摘录

#### F49-01 · practiceModesEnforceTestSecrecyFrozenOrderAndAtomicDraftFinish

`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:155-159`

```kotlin
    @Test
    fun practiceModesEnforceTestSecrecyFrozenOrderAndAtomicDraftFinish() {
        QuestionBankParsers.loadDemoQuestions(db)
        val medCol = db.listAllCollections().first { it.subject == "生理学" }
        val outline = db.getCollectionOutline(medCol.collectionId)!!
```

该方法以演示题库进入练习契约，后续第 173–183 行分开核对交卷前保密和交卷后完成。V49-02 应逐场景对账，不能据此代签 V22-07 两种 FTS 引擎及恢复样本。

#### F49-02 · readerHasCliTestFilter

`libraries/reader/app/build.gradle.kts:130-132`

```kotlin
val readerHasCliTestFilter = gradle.startParameter.taskRequests.any { req ->
    req.args.any { it == "--tests" || it.startsWith("--tests=") }
}
```

条件遍历本次调用全部任务请求，连其他模块的过滤器也会进入判断。V49-03 的 reader 全量必须单独无过滤调用，再与定向运行分轮取证。

#### F49-02 · debugTestTask 与 isolatedPatterns

`libraries/reader/app/build.gradle.kts:144-148`

```kotlin
afterEvaluate {
    val debugTestTask = tasks.findByName("testDebugUnitTest") as? Test
    if (debugTestTask != null && !readerHasCliTestFilter) {
        val isolatedPatterns = collectReaderIsolatedTestPatterns()
        if (isolatedPatterns.isNotEmpty()) {
```

只有原任务存在、未指定过滤且模式非空才继续创建隔离分工。全量按本轮实际任务图取互补集合，定向不接收以往热池结果。

#### F49-03 · verify_exported_sidecars

`tools/android/export_android.py:101-104`

```python
    expected_checksum_line = f"{actual_sha256}  {source.name}\n"
    actual_checksum_text = checksum_path.read_text(encoding="utf-8")
    if actual_checksum_text != expected_checksum_line:
        raise ValueError(f"{STALE_SIDECAR_MESSAGE}: {checksum_path.name} 与实际 APK 摘要不一致")
```

校验文件将当前包的字节摘要与文件名绑定。V49-04 还应独立核对候选、变体、映射与安装摘要，旁车吻合无法证明不同阶段取的是同一包。

#### F49-03 · audit_android.main 的证书参数和报告路径

`tools/android/audit_android.py:530-534`

```python
    parser.add_argument("--expected-certificate-sha256", required=True)
    parser.add_argument("--report", type=Path, help="New report path; existing evidence is never overwritten")
    args = parser.parse_args()
    if args.report is not None and args.report.exists():
        raise FileExistsError(f"Audit report already exists: {args.report}")
```

入口强制期望证书摘要，并拒绝覆盖旧报告。须核对期望值的独立受信来源，新报告与旧安装记录错配时不得复用。

#### F49-04 · select_targeted_tests.main

`tools/android/select_targeted_tests.py:159-163`

```python
    if not commands:
        print("No changed paths.", file=sys.stderr)
    for command in commands:
        print(command)
    return 0
```

建议为空时也会正常返回，有命令时仅打印。V49-05、06 分别核对选路集合及每条实际方法，禁止将成功退出当作必验项全部执行。

#### F49-05 · kiyori.test.maxParallelForks 与 maxHeapSize

`apps/android/build.gradle.kts:1300-1302`

```kotlin
    val requestedForks = providers.gradleProperty("kiyori.test.maxParallelForks").orNull?.toIntOrNull()
    maxParallelForks = (requestedForks ?: (Runtime.getRuntime().availableProcessors() / 4).coerceIn(1, 4)).coerceAtLeast(1)
    maxHeapSize = "3g"
```

宿主单测并发值可由属性覆盖，缺省还受主机核数影响。V49-07 配对时固定实际并发、堆、套件与计时窗，历史任务总时长不能直接折算逐套收益。
