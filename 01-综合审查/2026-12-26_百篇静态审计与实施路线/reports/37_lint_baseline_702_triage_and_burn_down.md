---
id: "37"
wave: 8
title: "apps/android/lint-baseline.xml 全量告警分级清零路线"
category: "国际化闭环、Lint/死代码/架构长尾与 Rust 原生层"
scope: ["apps/android/lint-baseline.xml", "apps/android/build.gradle.kts", "apps/android/src/main", "apps/android/src/compatibility", "libraries/nightmare/lint.xml", "libraries/nightmare/src/main/res", "ci/script", "ci/test", ".github/workflows", "tools/compose_dsl"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 4
verification_pending_items: 10
---

# 37 apps/android/lint-baseline.xml 全量告警分级清零路线

**先封新增，再逐项退出。** 702 条是受审历史存量，旧 XML 不含每条当前严重度。优先解决新增诊断能否被看见、能否与旧记录区分，以及谁有权确认兼容例外。当前告警总数、可安全删除条数和运行时影响均待验证。

[扫描口径](#1-审计目标范围前置基线与扫描方法) · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [实施](#5-分阶段打磨与重构方案) · [保护](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [验证](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

依据两库 `AGENTS.md`、产品 `CONTEXT.md`、`docs/doc-src/dev-core/QUALITY_VALIDATION.md:89`、`docs/doc-src/dev-core/QUALITY_VALIDATION.md:107` 和 `ci/README.md:161`，审查现有 Android Lint 债务与准入规则。仅向报告库 work 交接，未运行两库任何脚本、构建、Lint、测试或网络操作。所有数字来自锁定树的只读 PowerShell XML、文本和 rg 检索。终端只认父仓 gitlink。忽略本地构建输入缺失，不推断 APK 或设备行为。

- 产品库 `settings.gradle.kts:43`、`settings.gradle.kts:55` 绑定两个模块。按 `apps/android/build.gradle.kts:631` 的默认路径解析 `apps/android/lint-baseline.xml:2` 至 `apps/android/lint-baseline.xml:7718`，按文档顺序给每个直接子 issue 从 1 编号，展开全部 location，路径相对 apps/android。按 ID、路径、坐标、脚本签名分组。另读 `libraries/nightmare/lint.xml:7`，规则开关和实例分开。
- 每条 errorLine1 用 XML 解码后的整行去首尾空白，在原路径全文做区分大小写的相等匹配。只用于定位，未模仿 Lint 语义。再按规则回读源码、资源、生成器、CI 与测试。表中“原句”包括相同短行，哪怕只匹配一次也需确认符号。缺文件不以同名自动认领。
- 报告库 `work/20261226-wave0-arch-deadcode-docs/plan.md:2383` 追踪历史文档路径，`work/20261226-blueprint-b-arch-deadcode/blueprint.md:5` 限定既有架构、日志与清理清单。`work/20261226-blueprint-d-ui-gaps/blueprint.md:6` 已约束七语 UI，`work/20261226-blueprint-e-perf-apk/blueprint.md:50` 已筛导出组件。这里补足每个基线序号的处置依据、去重与回滚，不重复可达性判定。35 承担全安全边界及修复，36 承担全语种和调用点迁移，01 承担处理器迁移。37 只收其针对历史实例的验收回执，避免重复修改同一源文件。

## 2. 现状量化画像与热点分布

**702 issue，702 location，29 ID，211 个原路径。** 其中 209 个文件型路径、2 个目录型路径。全部单位置，按 file + line 有 685 组，加入 column 有 691 组（均含两个无行列的目录）。同一行的 17 组双记录中，11 组是 UseKtx 同行双提示，5 组是内嵌尺寸与反射两种规则，1 组是 ComposableNaming 与 ModifierParameter。按行去重会丢诊断。47 个路径涉及多个 ID。

| 模块及分区 | 原路径数 | issue 数 | 统计边界 |
| --- | ---: | ---: | --- |
| :app · feature | 91 | 174 | src/main/java/com/kiyori 下首段 |
| :app · ui | 16 | 153 | 含 DSL |
| :app · runtime | 34 | 85 | 含工具、浏览器 |
| :app · data | 20 | 35 | 含偏好 |
| :app · platform | 8 | 17 | 文件、平台工具 |
| :app · design | 2 | 9 | 主题与绘制 |
| :app · app | 2 | 5 | 同上首段口径 |
| :app · integration | 1 | 2 | 同上首段口径 |
| :app · src/compatibility | 23 | 55 | 单独保护 |
| :app · src/main/res | 12 | 159 | 含目录 2 |
| :app · src/main/AndroidManifest.xml | 1 | 5 | 源清单 |
| :app · build.gradle.kts | 1 | 3 | SDK、ABI、处理器 |
| :app 合计 | 211 | 702 | XML 记录，不按当前行号合并 |
| :nightmare · lint.xml | 1 | 不并入 | 1 个整模块忽略规则，实际过滤条数未知 |

### 全量索引与处置顺序

“序号”是冻结 XML 中闭区间，“首行”指首个 id 属性行。“原句”依次为原文件唯一命中、多处命中、原文件无此行、路径消失、无源行。A 先做边界和生命周期复核，B 核对行为与兼容性，C 风格与低风险长尾。每行都先过同一失效核对，优先级是调查顺序，和第 4 章制度发现的严重度分开。

| 序号 | Issue ID | 首行 | 条数 | 路径数 | 原句 | 批次与退出依据 |
| --- | --- | --- | ---: | ---: | --- | --- |
| 1–5 | InternalInsetResource | `apps/android/lint-baseline.xml:5` | 5 | 5 | 3/0/2/0/0 | B，同 191–195 一起验证窗口坐标 |
| 6 | LocaleFolder | `apps/android/lint-baseline.xml:60` | 1 | 1 | 0/0/0/0/1 | B，印尼语配置实机判定 |
| 7 | OldTargetApi | `apps/android/lint-baseline.xml:67` | 1 | 1 | 0/0/1/0/0 | B，复核当前 target 合同 |
| 8–16 | SdCardPath | `apps/android/lint-baseline.xml:78` | 9 | 7 | 7/0/2/0/0 | B，分离路径判断、映射、输出与示例 |
| 17–18 | TrimLambda | `apps/android/lint-baseline.xml:177` | 2 | 2 | 2/0/0/0/0 | C，空白语义等价 |
| 19–24 | UnusedAttribute | `apps/android/lint-baseline.xml:199` | 6 | 3 | 6/0/0/0/0 | B，清单 2、桌面组件 4 分验 |
| 25 | BatteryLife | `apps/android/lint-baseline.xml:265` | 1 | 1 | 1/0/0/0/0 | A，用户操作和分发政策 |
| 26–27 | InflateParams | `apps/android/lint-baseline.xml:276` | 2 | 2 | 1/0/1/0/0 | B，预览与背景布局 |
| 28 | RedundantLabel | `apps/android/lint-baseline.xml:298` | 1 | 1 | 0/1/0/0/0 | C，合并清单和启动器标签一致 |
| 29–132 | ComposableNaming | `apps/android/lint-baseline.xml:309` | 104 | 7 | 102/0/2/0/0 | C，生成器与手写入口分开 |
| 133–160 | ModifierFactoryExtensionFunction | `apps/android/lint-baseline.xml:1453` | 28 | 2 | 28/0/0/0/0 | B，验证修饰链顺序 |
| 161–190 | ModifierParameter | `apps/android/lint-baseline.xml:1761` | 30 | 25 | 15/13/2/0/0 | B，先核调用者再改签名 |
| 191–195 | DiscouragedApi | `apps/android/lint-baseline.xml:2091` | 5 | 5 | 3/0/2/0/0 | B，与 1–5 共用源码工单 |
| 196–199 | Typos | `apps/android/lint-baseline.xml:2146` | 4 | 3 | 1/0/3/0/0 | C，旧文案与协议片段分开 |
| 200–285 | PluralsCandidate | `apps/android/lint-baseline.xml:2190` | 86 | 1 | 66/0/20/0/0 | B，按资源键和数量语义交 36 |
| 286 | ChromeOsAbiSupport | `apps/android/lint-baseline.xml:3136` | 1 | 1 | 0/0/1/0/0 | B，保留既有 ABI 决策 |
| 287 | GetInstance | `apps/android/lint-baseline.xml:3147` | 1 | 1 | 1/0/0/0/0 | A，兼容读取边界 |
| 288 | HardwareIds | `apps/android/lint-baseline.xml:3158` | 1 | 1 | 1/0/0/0/0 | A，设备信息最小化 |
| 289–294 | SetJavaScriptEnabled | `apps/android/lint-baseline.xml:3169` | 6 | 6 | 4/1/1/0/0 | A，按用途与文档代际验证 |
| 295–296 | ExportedReceiver | `apps/android/lint-baseline.xml:3235` | 2 | 1 | 0/2/0/0/0 | A，先取当前组件名 |
| 297 | InsecureBaseConfiguration | `apps/android/lint-baseline.xml:3257` | 1 | 1 | 1/0/0/0/0 | A，网络准入按请求归属复核 |
| 298–389 | ObsoleteSdkInt | `apps/android/lint-baseline.xml:3268` | 92 | 37 | 36/47/8/0/1 | B，仅处置已证恒定的条件与资源限定 |
| 390–446 | StaticFieldLeak | `apps/android/lint-baseline.xml:4276` | 57 | 55 | 35/13/8/1/0 | A，核实构造和释放 |
| 447–449 | FrequentlyChangingValue | `apps/android/lint-baseline.xml:4903` | 3 | 1 | 0/0/3/0/0 | B，追到拆分后的滚动组件 |
| 450 | KaptUsageInsteadOfKsp | `apps/android/lint-baseline.xml:4936` | 1 | 1 | 1/0/0/0/0 | C，等 01 的 Room 兼容验收 |
| 451 | UsableSpace | `apps/android/lint-baseline.xml:4947` | 1 | 1 | 1/0/0/0/0 | B，保留容量展示语义 |
| 452–499 | TypographyDashes | `apps/android/lint-baseline.xml:4958` | 48 | 7 | 27/0/21/0/0 | C，分离范围与模型标识 |
| 500–513 | TypographyEllipsis | `apps/android/lint-baseline.xml:5486` | 14 | 7 | 0/0/14/0/0 | C，先查已变更文案 |
| 514–702 | UseKtx | `apps/android/lint-baseline.xml:5640` | 189 | 95 | 117/31/37/4/0 | C，写入行为先按 B 复核 |
| 合计 | 29 种 | `apps/android/lint-baseline.xml:7708` 为末项 ID | 702 | 去重 211 | 459/108/128/5/2 | 不据原句命中率删项 |

### 热点与反例

前五个路径集中了 249 条。`apps/android/src/main/res/values-en/strings.xml:23` 的 chat_model_count 所在文件 95 条（86 数量、6 横线、2 省略号、1 拼写）。`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslGeneratedRenderers.kt:127` 的 renderComposeDslNodes 所在文件 94 条（89 命名、5 工厂）。`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:2525` 的 applyComposeDslNodeDebugLayoutModifier 所在文件 28 条（23 工厂、3 命名、2 KTX）。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:236` 所在文件 18 条（17 SDK、1 KTX）。`apps/android/src/main/java/com/kiyori/feature/demo/screens/ShizukuDemoScreen.kt:220` 所在文件 14 条（1 电池、4 SDK、9 KTX）。

第 399、518、530、578、579 条引用的原路径已不存在，依次涉及 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/autoglm/AutoGlmViewModel.kt`、`apps/android/src/main/java/com/kiyori/runtime/subpack/ApkReverseEngineer.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/autoglm/AutoGlmOneClickToolScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/GlobalDisplaySettingsScreen.kt`（两项）。只能列为优先核销候选，不能复活退役代码或假定逻辑没有迁移。

## 3. 制度性与根因诊断

1. **生成时代与诊断范围不同。** XML 头保留 lint 8.13.2、variant=all、dependencies=true。`docs/TODO/documentation_system_refinement/02_lint_baseline_history.md:8` 至第 22 行记录的是 11 月 AGP 9.4.1 那次 917 项快照，最终交集 retained 702、stale 391、current-only 215。`gradle/libs.versions.toml:5` 当前 AGP 9.5.1。历史 215 不能当今日新增，XML 头也不能当今日工具版本。`apps/android/build.gradle.kts:634` 仍开启依赖检查，跨模块报告要区分诊断来源和报告归属。
2. **已审输入完整性与本次新增准入分属两个问题。** `ci/script/normalize_lint_baseline.py:23` 固定摘要，`ci/script/normalize_lint_baseline.py:42` 校验段落顺序，`ci/script/normalize_lint_baseline.py:78` 用 Counter 留交集，`ci/script/normalize_lint_baseline.py:130` 只打印 current-only。`ci/script/normalize_lint_baseline.py:138` 起的 check 路径检查归一化、失效和摘要。`ci/test/test_normalize_lint_baseline.py:47`、`ci/test/test_normalize_lint_baseline.py:65` 已保护迁行和重复计数。上述保护值得保留，但缺少针对合并基准与候选实际诊断的比较。
3. **相同签名只表达数量。** 按 `ci/script/normalize_lint_baseline.py:30` 的 ID、完整 message、顺序敏感的 location.file 元组（路径分隔符归一）重算，仅 355 种签名。245 种单次，110 种重复，后者覆盖 457 条。89 个生成函数同签名，23 个手写工厂同签名，12 处 SAF URI 同签名。删一个旧调用又在另一函数加入同类调用，旧交集可以维持原数。这是维护算法的辨识上限，未断言 AGP 内部匹配算法相同。
4. **数量、代码位置与责任域不一一对应。** 一个模板会放大 94 条，一处尺寸读取触发两条，一个旧清单坐标不能唯一定位接收器。`CONTEXT.md` 的唯一所有权要求把证据追到生成源、真实生命周期和外部协议。若只给每个 ID 一个处理脚本，会把兼容读取、持久化提交、标识文本和普通样式建议混在一起。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F37-01` | P1 | `.github/workflows/pr-check.yml:115`、`ci/README.md:163` | 基线校验和新增 error 已有约束，新增 warning 缺逐实例拒绝条件 | 准入标准 | 中 | 否 |
| `F37-02` | P1 | `ci/script/normalize_lint_baseline.py:30`、`apps/android/lint-baseline.xml:4903` | 457 条落在重复签名中，迁移和等量换点可能掩盖遗漏 | 诊断身份 | 中 | 否 |
| `F37-03` | P1 | `apps/android/src/main/res/xml/network_security_config.xml:4`、`apps/android/src/main/AndroidManifest.xml:626` | 边界类记录需重建用途及控制证据，旧坐标不足以签批 | 外部契约 | 高 | 需兼容设计 |
| `F37-04` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:54`、`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:42` | 57 条静态引用和 Context 提示不能套用统一泄漏结论 | 生命周期 | 中 | 需兼容设计 |
| `F37-05` | P1 | `libraries/nightmare/lint.xml:7`、`ci/script/check_localizations.py:17` | 上游翻译豁免覆盖同模块自有资源，宿主检查根未涵盖该模块 | 例外范围 | 中 | 需兼容设计 |
| `F37-06` | P2 | `tools/compose_dsl/templates/ToolPkgComposeDslGeneratedRenderers.kt.tpl:127`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelectorComponents.kt:150` | 直接改产物易反弹，滚动读取迁移后仍需复测 | 生成链与呈现 | 中 | 需兼容设计 |
| `F37-07` | P2 | `apps/android/src/main/res/values-en/strings.xml:23`、`apps/android/src/main/res/values-pt-rBR/strings.xml:3977` | 数量、排版和协议标记需要不同验收 | 资源语义 | 中 | 需兼容设计 |
| `F37-08` | P2 | `apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:80`、`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:236` | 自动应用 KTX 或删判断可能改写提交结果与平台行为 | 机械替换 | 中 | 需兼容设计 |
| `F37-09` | P2 | `apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt:682`、`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:314` | 内部尺寸、跨环境路径和存储语义不能以字符串替换统一消除 | 平台边界 | 中 | 需兼容设计 |

### 关键 P1 的决策证据

**F37-01。** `.github/workflows/pr-check.yml:240` 已检查 baseline 步骤结果，第 513、534 行在相应任务集运行 `:app:lintDebug`，`.github/workflows/android-build.yml:361` 也调用该任务。PR 第 115 行只传 `--check`，不传临时报告。现有交集不会主动吸收新问题，这是保护；但当前签名多出的条目即使被打印，也不自行导致 check 失败。另在 `apps/android/src/main/java/com/kiyori/feature/github/GitHubLoginWebViewDialog.kt:263` 可见局部 SetJavaScriptEnabled 抑制，不能把这类旁路计入 702 或声称全仓只有 6 处。应同时看新增源码抑制、开关及完整诊断差集。

**F37-02。** `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt:165` 留有拆分说明。旧 447–449 的 layoutInfo、firstVisibleItemIndex、firstVisibleItemScrollOffset 均可在 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelectorComponents.kt:144` 的 HistoryQuickScroller 第 150、167、168 行找到。旧文件可不再出警，但新文件仍有相同读取，只有跨文件复核才能区分转移与消除。两个 ExportedReceiver 的旧句均为起始标签，`apps/android/src/main/AndroidManifest.xml:388` 和 `apps/android/src/main/AndroidManifest.xml:444` 已在其他声明上下文中。禁止凭这两行指定组件整改。

**F37-03。** 单列 12 条防御性复核（25、287–297），不因规则名称直接认定漏洞、越权或上线违规。

- `apps/android/src/main/AndroidManifest.xml:117` 指向 `apps/android/src/main/res/xml/network_security_config.xml:4`。base-config 允许明文，第 7 行信任系统证书。区分浏览器用户目的地、本机服务和自有远端请求，逐 owner 证明必要范围。自有敏感流量遵循受控传输；任何策略收紧先验证既有代理、局域网和工作区，不增加静默直连。`docs/doc-src/contracts/network_proxy.md:8` 的路由规则继续有效。
- 295–296 先由 35 用当前合并清单确定组件名与合法调用者。`apps/android/src/main/AndroidManifest.xml:627` 的 ExternalChatReceiver 只是复核样本。`apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/intent/ExternalChatReceiver.kt:52` 的 onReceive 已检查 action，后续区分内部来源、集成开关和授权信息。第 685 行的 DUMP 保护属于另一组件，不能用它覆盖全部导出接收器。保留互操作，按各自需求证明最小曝光与拒绝路径。
- 289–294 按六个原路径核对。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:261` 的 configureWebView 默认关闭文件及内容访问（279–280），第 480 行起有桥，第 4073–4074 行按本地模式变更，验收要覆盖切回远端。`apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt:172` 现有插件分派，原启用句在该文件未命中，须追踪真实渲染者。`apps/android/src/main/java/com/kiyori/ui/common/markdown/EnhancedCodeBlock.kt:953` 和第 1062 行有两个启用点，后者第 1071 行限制网络加载。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt:1620` 在第 1641–1642 行限制文件及内容。`apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt:169` 有 BlobDownloadInterface，第 174 行启用脚本。`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceReadOnlyDocumentPreview.kt:286` 的 ReadOnlyHtmlWebView 第 294 行启用脚本，第 300–301 行限制文件与内容访问。按浏览、工具、预览分别核对来源、授权、导航重置与桥释放，不能全局禁用或放行。
- `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1242` 的 crypto 在第 1265 行是旧协议解密路径，不能由此推定新写入也使用该模式。仅允许经证明的必要兼容读取，限制调用范围并验证失败可见，不更改既有数据格式。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardDeviceInfoToolExecutor.kt:26` 读取 ANDROID_ID，第 134 行传入结果，需复核使用目的、授权和脱敏，不能推定已外传。`apps/android/src/main/AndroidManifest.xml:65` 与 `apps/android/src/main/java/com/kiyori/feature/demo/screens/ShizukuDemoScreen.kt:220` 存在电池优化请求声明和入口，核对真实可达性、用户主动操作、拒绝后行为与发布渠道政策，不能靠 demo 目录名豁免。

**F37-04。** 按消息分为静态字段含引用链 37、直接静态提示 2、字段泄漏提示 18。`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:39` 的 getInstance 用 applicationContext 构造。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:217` 同样使用应用上下文，第 233 行还有按会话移除。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:41` 与第 54 行同时涉及 Context 与 INSTANCE，initialize 第 117 行使用应用上下文；第 69 行置空与第 503 行 onCleared 不能互相代证资源释放。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/lifecycle/AppLifecycleHookPluginRegistry.kt:62` 缓存 applicationCreateParams，第 122 行 recordReplayableState 需核参数所持对象和回放寿命。逐条记录构造来源、存活作用域、回调解绑和接管代际，未取得保留链证据前不写成 57 个泄漏。不得用弱引用代替必需的生命周期清理。

**F37-05。** `libraries/nightmare/lint.xml:3` 说明例外面向第三方，但第 7 行没有路径约束。`libraries/nightmare/build.gradle.kts:59` 接入生成资源，`docs/doc-src/architecture/nightmare_mobile.md:85` 要求上游资源加 nightmare_ 前缀。当前手写 values、values-es、values-id、values-ko、values-ms、values-pt、values-ru、values-zh 共 16 个 kiyori_*.xml，各套 `libraries/nightmare/src/main/res/values/kiyori_account.xml:2` 同类 1 键、`libraries/nightmare/src/main/res/values/kiyori_image_generation.xml:2` 同类 17 键，逐套排序后键集合相等，共 144 个 string 节点。没有据此证明译文质量。`ci/script/check_localizations.py:17`、`ci/script/check_localizations.py:82` 只选 app 的 strings.xml，不能为模块自有键担保。

## 5. 分阶段打磨与重构方案

### Phase 1 低风险快赢

- **G，门禁维护者独占。** 文件为 `ci/script/normalize_lint_baseline.py`、`ci/test/test_normalize_lint_baseline.py`、`.github/workflows/pr-check.yml`、`ci/README.md`、`apps/android/lint-baseline.xml`，拟新增 `ci/script/check_lint_delta.py`、`ci/test/test_check_lint_delta.py`。保留当前摘要和交集函数，增加 `compare_reports(base, candidate, scope) -> Delta` 与 `validate_prune(reviewed, proposed, full) -> Review`。先证明解析与覆盖完整，再强制拒绝增量。只有 G 可以在源码合并后串行提交缩减，XML、测试和 EXPECTED_SHA256 同审，不做全量重写。
- **T，Nightmare 集成人员独占。** `libraries/nightmare/lint.xml`、拟新增 `ci/test/test_nightmare_owned_resources.py`。先测试手写键，再在独立验证环境核实 detector 实际报告路径，拟把 MissingTranslation 限于已验证的第三方生成资源路径。若资源合并使路径不可分，停止范围变更，保留现有例外并让自有键测试强制运行。由 G 在现有门禁单测入口核对收录，T 不另改工作流。
- **首轮核对。** 按本篇前三项验证取同环境全量快照，优先查 5 条原路径消失、14 条省略号、3 条迁移、旧 target 和 2 个无行记录。先关联新路径及规则变更，再逐条批准交集删减。不得事先承诺会删掉以上数量。每次记录保留、失效、当前独有、迁移、已证修复与未决，最后三项作为归因维度，不再加到总条数。

### Phase 2 核心治本

**独占划分。** 以下清单是可复算的文件选择规则，直接以第 2 章冻结序号取 `apps/android/` 加该项 location.file。先按完整路径聚合，再按表自上而下首次命中分配，整文件所有 ID 归一单；目录项只核资源限定，不取得子文件无限修改权。已消失路径只追账。表中数字是原路径和记录数，便于领单方复算。G、T 不在表中，任何一单都不直接改正式 XML。

| 工单及负责人 | 文件选择规则 | 原路径 | 记录 | 独占交付 |
| --- | --- | ---: | ---: | --- |
| B 构建 | `apps/android/build.gradle.kts` | 1 | 3 | 与 01 共用一单，SDK、ABI、Room 决策 |
| M 清单 | `apps/android/src/main/AndroidManifest.xml` | 1 | 5 | 35 合并组件、属性与标签复核 |
| N 网络 | `apps/android/src/main/res/xml/network_security_config.xml` | 1 | 1 | 35 核对网络范围 |
| R 资源 | 其余 `apps/android/src/main/res/` 记录 | 11 | 158 | 36 领语言资源，两个 widget XML 与图标只做平台核对 |
| D DSL | 路径含 `/ui/common/composedsl/` | 3 | 128 | 生成器、手写分派、修饰链一起审 |
| C 兼容 | `apps/android/src/compatibility/` | 23 | 55 | 稳定签名、身份与 System API |
| J 内容 | 含 SetJavaScriptEnabled | 6 | 24 | 按六个用途交内容 owner |
| P 工具与权限 | 依次含 GetInstance、HardwareIds、BatteryLife | 1+1+1 | 2+1+14 | 各一单，35 取证，清单由 M 管 |
| I 窗口 | 含 InternalInsetResource | 5 | 17 | 每个窗口 owner 一次处理重叠 ID |
| L 生命周期 | 含 StaticFieldLeak | 44 | 66 | 构造、解绑、状态释放 |
| S 存储 | 含 SdCardPath | 7 | 19 | 真实文件与映射合同 |
| H 历史呈现 | 含 FrequentlyChangingValue | 1 | 4 | 追到 HistoryQuickScroller |
| U 组件 | 依次含 ModifierParameter、InflateParams、ComposableNaming、TrimLambda | 22+1+2+1 | 39+7+4+1 | 按调用图分单 |
| K 平台与长尾 | 依次含 ObsoleteSdkInt、UseKtx | 17+62 | 35+119 | 按 API 和行为验证 |
| 合计 | 首次命中后移出候选集合 | 211 | 702 | 零重复分派 |

D 额外独占 `tools/compose_dsl/generate_compose_dsl_artifacts.py`、`tools/compose_dsl/templates/ToolPkgComposeDslGeneratedRenderers.kt.tpl`、`ci/test/test_compose_dsl_shapes.py`，H 额外独占 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelectorComponents.kt`。跨单调用者仍由其文件所属单提交，依赖变更必须在同一集成提交中通过编译再合入。新增涉及的调用路径先查上表，未分配的以完整路径登记唯一领单人。35、36 有已排期修复时本篇收证，不再另开相同源码补丁。

**执行次序与可验收目标。**

1. 先由 M/N/J/P 和涉及兼容代码的 C 落实 F37-03。给每一项保留 `BoundaryEvidence(componentOrDocument, purpose, allowedCaller, rejectionTest, owner)` 审阅记录，仅放测试证据和脱敏标识。不能归属的接收器标为未决，不能拿任意两个已保护的组件冲销。L、I、C 按 F37-04 优先审计页面引用、服务回调与长寿命缓存，只有非 UI 服务依赖才可转应用上下文。原 UI 所需窗口、主题及释放由原 owner 继续持有。
2. I 复核双报。除 UIAutomationProgressOverlay 的 getStatusBarHeight 外，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:119`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/VirtualDisplayManager.kt:167` 仍用 getIdentifier 查内部高度。另两处旧句未命中。由已附着窗口提供 `insetsFor(displayId, windowToken)` 的只读测量，未附着时显式等待布局，主屏、虚拟屏和悬浮窗按各自坐标校验，禁止共享全局高度、猜固定像素或默认为零。按同一源码改动分别核销两条诊断。
3. S/C 分开处理路径与容量。8–16 按顺序为用户路径规则 1、私有路径判断 1、列表根判断 1、插件路径映射 2、公开下载路径 1、私有路径判断 1、参数示例 2。`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:314` 是外部映射，`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:504` 返回公共下载路径，`apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt:125` 和第 281 行是示例。真实访问委托既有路径和权限 owner，映射与示例保持协议。`apps/android/src/compatibility/java/com/ai/assistance/operit/provider/DataDocumentsProvider.kt:65` 的 queryRoots 第 79 行仅填写 COLUMN_AVAILABLE_BYTES，报告可用空间不得变成主动分配、清缓存或宣称一定可写入。
4. H 把 HistoryQuickScroller 的显示阈值与逐帧位移分离。阈值用可观察派生布尔值，连续几何读取移至布局或绘制阶段，保留拖动、列表状态和唯一交互回调。D 先改 `tools/compose_dsl/generate_compose_dsl_artifacts.py:2070` 所读模板及生成表达式，再审第 2124 行输出。104 个命名提示分成 103 个 Unit 和 1 个带返回值者，89 个来自生成文件。手写的 `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt:172` 调用 RenderIfMatched，先核插件签名，不能全局替换协议字符串。28 个工厂按 5 个生成、23 个手写区分；对实际构造器使用 `fun Modifier.apply…(...): Modifier`，保留 receiver 在链上的位置；解析回调仍须按原函数类型适配。目标是下一次生成不会恢复旧声明。
5. U 与关联路径 owner 共审 30 个 ModifierParameter。28 个参数顺序先转具名调用，再评估首可选参数位置；`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:212` 的第 238 行是抽检点。另一个 `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt:1625` 为 renderMoodTag 的 _modifier，一个 `apps/android/src/main/java/com/kiyori/design/theme/AppBackgroundLayer.kt:48` 默认 fillMaxSize，改名或挪默认值须保持调用端和尺寸。同文件第 162 行与 `apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsBackgroundSection.kt:197` 仍用 null root 加载 PlayerView。验证 AndroidView 的 LayoutParams 和纹理显示，只有存在真实父容器时才传 parent 且不提前 attach。
6. R 对 86 个不同英文数量键逐键核验。66 条原句唯一命中；余 20 中 6 个同名键仍在、14 个在该 strings.xml 不见原键。`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt:1768` 和 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:1384` 共用 chat_model_count，`apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:435` 使用 workflow_selected_count。数量决定语法者由 36 原子更新七语资源和所有消费处，使用 `pluralStringResource(id, count, count)` 时按真实格式参数传值，多计数拆审，固定标识不转复数。`apps/android/src/main/res/xml/locales_config.xml:8` 声明 id，`apps/android/src/main/res/values-id/strings.xml:3` 有对应条目。先验系统选择、资源打包与回读，不因历史 LocaleFolder 建议直接改名。
7. B/M/C/K 在 `apps/android/build.gradle.kts:500` 的 minSdk 26、targetSdk 36 下核 91 条代码提示（按旧句 VERSION_CODES，LOLLIPOP 16、M 16、N 21、O 38）和 `apps/android/src/main/res/mipmap-anydpi-v26/ic_kiyori_launcher.xml:2` 的 1 个目录限定。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:236` 的低于 O 判断和第 610 行低于 Q 的判断必须分开，后者仍覆盖支持范围。`libraries/nightmare/build.gradle.kts:32` 的 31 与 `apps/android/src/main/AndroidManifest.xml:7` 的 overrideLibrary 不能充当宿主全局最低版本。保留第 114、116 行 localeConfig 与返回属性及 `apps/android/src/main/res/xml/toolpkg_desktop_widget_info.xml:5`、`apps/android/src/main/res/xml/voice_assistant_widget_info.xml:5` 的宽高属性，核 31/33 以上设备和旧系统行为。旧 target 34 已变化，`apps/android/build.gradle.kts:518` 仍限定 arm64-v8a，`apps/android/build.gradle.kts:1618` 仍用 Room kapt，不为消数擅调 SDK、扩 ABI 或迁移处理器。

### Phase 3 长尾清债

- UseKtx 共 189 条。String.toUri 101、toColorInt 17、htmlEncode 2、Int.toDrawable 10 先比空值、异常、编码和颜色；`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:73` 的 Uri.parse 保持取消传播。Bitmap.get 4、scale 7、createBitmap 14、Canvas.withClip 3、withTranslation 1 需核采样、密度、裁剪及恢复顺序。SharedPreferences.edit 30 条单独审。`apps/android/src/main/java/com/kiyori/data/preferences/AgreementPreferences.kt:27` 以 apply 结束，`apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:61` 的 saveSelection 返回第 80 行 commit 的 Boolean，第 97 行另有 apply。保留同步返回值、写入先后和失败传播，连 `edit(commit = true)` 也不能无条件代替布尔结果。`apps/android/src/main/java/com/kiyori/data/preferences/UserProfileDocumentRepository.kt:150` 的迁移提交单列保护。
- 48 条横线覆盖 9 键，`apps/android/src/main/res/values-en/strings.xml:463` 为数字范围，模型名、命令、版权文字不能统一替换。14 条省略号均未命中原句，第 24 行 chat_starting_export 已用单字符省略号。拼写 4 条中 3 条旧 autoglm_step1_title 原句不见，`apps/android/src/main/res/values-pt-rBR/strings.xml:3977` 的 conversation_media_video_link 含结构化标签，保持标记、占位和解析语义。`apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:116` 和 `apps/android/src/main/java/com/kiyori/ui/common/markdown/StreamMarkdownRenderer.kt:340` 的 trim 先验证 Unicode 空白。`apps/android/src/main/AndroidManifest.xml:110`、第 377 行同用 app_name，合并后标签及入口无差异才处理冗余。
- 每个 owner 在当批归还所有旧序号的状态。仍有依据的兼容例外必须保留可见并周期重审。只有经完整报告证明记录全部可退时，G 才可清空 issue 块，保留合法空根并验证不会自动重建。未决例外存在时继续公开剩余数量，禁止用改 ID、文件搬迁或移入其他抑制形成名义清零。

## 6. 兼容性、风险与红线核对表

| 范围 | 保护清单及例外边界 | 触发回滚与处理 |
| --- | --- | --- |
| 版本、技术栈 | 自有应用和辅助 APK 冻结 0.1.0 / 1，保留 Kotlin、Compose 与现有 Rust/JNI。应用 ID com.kiyori、namespace com.ai.assistance.operit 和 com.ai.assistance.operit.terminal 不动 | 变体、身份、最低版本或 ABI 未授权变化即撤整单 |
| 稳定接口 | `apps/android/src/compatibility/java/`、`apps/android/src/compatibility/aidl/`、JNI、外部路由、native 协议名、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` 受保护。保护身份并不豁免安全检查 | 签名、协议或历史调用失败，撤接口变更，安全控制独立保留 |
| 唯一状态与进程 | `docs/doc-src/contracts/browser.md:3` 的共同 WebSession，代理、下载、工具授权、偏好、服务与窗口各归原 owner。:reader 不反依赖 :app，:webtoapp:shell 保持独立，终端只审父仓引用 | 导航代际污染、重复会话、漏释放或静默降级即撤对应单，恢复原所有者 |
| Nightmare | `libraries/nightmare/build.gradle.kts:25` 的 com.abrah.nightmare、原版 MainActivity、HarnessViewModel、执行器、独立语言与生成资源边界均保留。仅确证上游缺译可进入既有例外范围 | 自有缺键仍过、上游误报泛滥或语言串改，停止例外迁移，保留自有键测试，不补造译文 |
| 数据、文件与离线能力 | 不动数据库格式、ObjectBox 版本与 UID 备份、旧偏好、原提交确认和归档。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、`local.properties`、`work/` 证据 | 历史回读、授权、容量展示或离线能力退化即撤本批，不改用户文件或以联网代替 |
| 资料与准入 | 不改根 README 双语文件、历史 TODO、许可证或冻结批次。例外只能说明已有债务，不能放行新增项 | 若误删旧块，仅按最近受审版本原块与对应摘要一并复核恢复，严禁全量覆写。若会放回已修复项，先停合并并重做差异 |

## 7. 防退化制度与自动化守卫设计

1. **守输入。** 以可信合并基准中的脚本和正式 XML 为参照，候选 XML 必须是原 issue 块有序子序列，头、尾与保留块不改，归一化只用现有明确规则。即使同一 PR 改了 EXPECTED_SHA256 也不能增加、交换或替换块。检查 lint.xml、Gradle、源码注解、tools:ignore、noinspection、任务范围和基线路径变化，拒绝新增 suppression、降级、关闭依赖检查、跳过模块或改用空结果冒充通过。CI 权限边界及选测接线与 44 协同。
2. **守诊断。** 在同一工具、规则、依赖、模块、变体和离线条件下，为可信 base 和 candidate 生成不受正式 baseline 过滤的完整报告，常规 lintDebug 同时保留。用模块、变体、ID、全部相对路径、资源类型与键或完全限定符号、局部结构和消息构成多重集，坐标仅辅助定位。正差逐项拒绝，禁止以总数下降抵扣；同实例严重度升高亦拒绝。旧块与全量报告之间仍沿用原脚本交集，迁移映射单独人工举证，不能把新路径写入正式基线。重复、模糊映射、规则改名或缺上下文停止自动核销。缺模块、报告为空壳、生成失败、工具不一致或相同输入重复扫描不稳定均不得给出零新增结论。
3. **守范围与成本。** 每次变更先跑轻量 XML、摘要和 suppression 差异检查。Android、依赖、生成器、CI 及 Lint 配置变更强制相应模块诊断对比；缺可信基准先在隔离工作区重取，同 SHA、规则与工具摘要才复用。合入前按触达范围核验，定期串行全模块补查。完整证据只存脱敏结构、工具标识、报告摘要与计数，禁止上传原始敏感源码片段或设备数据。
4. **守例外。** 对当前确有必要的历史项登记原序号、ID、路径、符号或资源键、模块、原因、责任人、替代风险、反例测试、最后复核 SHA、到期日和退出条件。限既有兼容输入、上游生成资源与已证明的平台限制，应用上下文也需构造链证据。新增项额度为零。到期、责任变化或范围扩大阻断合并，未退的例外仍在剩余数内。Nightmare 另比较所有手写 values* 中 string、plurals、string-array 的名称、类型、占位索引和类型、空值、重复与语言完整性，不能只按文件名或前缀认上游。先用已知缺键夹具证明能拦截，再缩小原例外。
5. **守出账。** 每批应满足“前存量 = 本批保留 + 本批经证据确认移除”，分别公开真修复、过期签名、迁移未闭环和现存例外，另报未过滤报告新增数与正式报告可见数。退出目标为正式基线 issue 归零、无新增压制、无未决迁移、同范围新增诊断为零。若存在必要保留或历史外可见告警，分别报告实际余额。不能把其中任一指标代称全仓零警告。

## 8. 后续实测与 `verification_pending` 清单

以下均为后续获准开发环境中的建议，工作目录为产品根，命令按 Windows PowerShell 书写。使用隔离工作区、受控测试数据和独立临时报告。新测试与检查器须先实现，所有设备项仍需人工或仪器验收，命令本身仅是入口。

| 编号 | 状态 | 建议命令 | 验收与失败判据 |
| --- | --- | --- | --- |
| `V37-01` | verification_pending | `.\.venv\Scripts\python.exe -B ci/script/normalize_lint_baseline.py --check`，再运行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_normalize_lint_baseline` | 摘要、路径与重复计数通过，基准输入只读，新问题未写入。补充同摘要文件同步改动、零块、乱序和多位置夹具 |
| `V37-02` | verification_pending | `.\gradlew.bat :app:updateLintBaseline "-Pkiyori.lintBaseline=../../build/android/app/lint-baseline-current.xml" --no-daemon --console=plain`，再运行 `.\.venv\Scripts\python.exe -B ci/script/normalize_lint_baseline.py --prune-against build/android/app/lint-baseline-current.xml --output build/android/app/lint-intersection-review.xml` | 仅生成临时文件，锁定覆盖与版本。以冻结基线取交集时 retained + stale = 702，retained + current-only = 临时总数。五条缺路径、聊天迁移、两处接收器逐项复审。严禁把快照复制回仓 |
| `V37-03` | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_check_lint_delta`（拟新增），在两份隔离工作区分别以只读预置合法空基线副本执行 `.\gradlew.bat :app:lintDebug "-Pkiyori.lintBaseline=../../build/android/app/lint-empty.xml" --no-daemon --console=plain` | 对比 base 与 candidate 未过滤报告。等量换点、增加 warning、提高严重度、漏模块、放宽规则、工具漂移均阻断，纯迁行不误伤。确认空基线未被任务写回 |
| `V37-04` | verification_pending | `.\gradlew.bat :app:processDebugMainManifest :app:testDebugUnitTest --no-daemon --console=plain` | 核对合并清单、授权正反例、清晰失败和敏感信息最小化。逐用途验证六个 WebView 旧位置、导航切换、合法本机与受控远端请求、旧协议读取、电池请求拒绝。任一未归属保留未决 |
| `V37-05` | verification_pending | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，在授权测试机执行 `adb shell dumpsys meminfo com.kiyori` 辅助采样 | 旋转、退出、服务重建与调试悬浮窗切换后，另用内存分析器核实旧 Activity、窗口、服务回调保留链和释放次数。总内存下降不足以销账 |
| `V37-06` | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_nightmare_owned_resources`（拟新增），再运行 `.\gradlew.bat :nightmare:lintDebug :nightmare:testDebugUnitTest --no-daemon --console=plain` | 八套自有键与格式一致，负例删一个自有键必须失败。只接受来源已证的上游例外，核对切换语言不改变宿主 |
| `V37-07` | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_compose_dsl_shapes`，再运行 `.\gradlew.bat :app:testDebugUnitTest --tests "*ChatHistoryPresentationTest" --no-daemon` | 在隔离副本按生成入口重生两遍无差异。另测 DSL 修饰顺序、命名调用、纹理背景与快速拖动。比较相同轨迹的重组与帧耗时，交互不退化才认可 |
| `V37-08` | verification_pending | `.\.venv\Scripts\python.exe -B ci/script/check_localizations.py --base "$env:BASE_SHA" --candidate "$env:CANDIDATE_SHA"`，再运行 `.\gradlew.bat :app:testDebugUnitTest --tests "*LocalePreferenceTest" --no-daemon` | 预置实际 SHA。按七语检查 0、1、2、多数、多参数和键迁移，印尼语切换与重启回读一致。补测复数文件、协议标签和窄屏大字，不用 strings.xml 检查替代 |
| `V37-09` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriPathsTest" --no-daemon`，再运行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 补提交失败、SAF、私有路径映射和容量显示夹具，API 26、31、33、36 设备核状态栏、虚拟屏、窗口旋转、图标、组件尺寸与返回。绝不在不支持版本强行进入 Nightmare |
| `V37-10` | verification_pending | `.\gradlew.bat :app:lintDebug --no-daemon --console=plain`，再串行运行 `.\gradlew.bat lintDebug --continue --no-build-cache --no-daemon --console=plain` | 强制核每模块报告和任务结果，按第 7 章对账，区分过滤与未过滤结果。独立子模块只收父仓任务边界证据。真实余额、未决和回滚演练齐全才关闭工单 |

### 可核验源码摘录

#### F37-01 · lint-baseline 检查入口

`.github/workflows/pr-check.yml:113-115`

```yaml
        id: lint-baseline
        continue-on-error: true
        run: python3 ci/script/normalize_lint_baseline.py --check
```

这一步未输入候选 Lint 报告。任务结果另由汇总步骤检查，不能据 continue-on-error 推断整条流水线放行。

#### F37-01 · current_only 统计

`ci/script/normalize_lint_baseline.py:129-134`

```python
        print(
            "Lint baseline intersection: "
            f"retained={retained}, stale={stale}, current-only={current_only}"
        )
        if stale == 0:
            candidate = normalized
```

取交集时展示新签名数量，这个条件只看失效条数。核准原件摘要和阻止新 warning 需要分别取证。

#### F37-02 · _issue_signature 的位置字段

`ci/script/normalize_lint_baseline.py:30-34`

```python
def _issue_signature(issue: ElementTree.Element) -> tuple[str, str, tuple[str, ...]]:
    locations = tuple(
        location.attrib.get("file", "").replace("\\", "/")
        for location in issue.findall("location")
    )
```

位置只保留归一的路径。即使配合规则、消息和重复计数，同文件内等量换点仍须按符号配对。

#### F37-02 · FrequentlyChangingValue 原始读取

`apps/android/lint-baseline.xml:4903-4905`

```xml
        id="FrequentlyChangingValue"
        message="Reading a value annotated with @FrequentlyChangingValue inside composition"
        errorLine1="    val layoutInfo = listState.layoutInfo"
```

第 447 项记录的是旧文件的读取表达式。对照下列 HistoryQuickScroller 可追踪迁移去向，是否仍出警待测。

#### F37-03 · cleartextTrafficPermitted

`apps/android/src/main/res/xml/network_security_config.xml:4-7`

```xml
    <base-config cleartextTrafficPermitted="true">
        <trust-anchors>
            <!-- 信任系统证书 -->
            <certificates src="system" />
```

全局传输设置与信任锚是两项控制。按请求用途核实实际路径，配置本身不证明发生了敏感数据传输。

#### F37-03 · ExternalChatReceiver 声明

`apps/android/src/main/AndroidManifest.xml:626-630`

```xml
        <receiver
            android:name=".integrations.intent.ExternalChatReceiver"
            android:exported="true">
            <intent-filter>
                <action android:name="com.kiyori.EXTERNAL_CHAT" />
```

须用当前合并清单与接收方的来源校验配对。旧记录中的起始标签不能唯一认领这个组件。

#### F37-04 · AIToolHandler.getInstance

`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:40-43`

```kotlin
            return INSTANCE
                    ?: synchronized(this) {
                        INSTANCE ?: AIToolHandler(context.applicationContext).also { INSTANCE = it }
                    }
```

这里以应用上下文构造单例。仍需核查其注册的执行器和回调持有链，单例字段本身不能证明持有页面。

#### F37-04 · UIDebuggerViewModel.INSTANCE

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:52-54`

```kotlin
    companion object {
        @Volatile
        private var INSTANCE: UIDebuggerViewModel? = null
```

可见性修饰不能证明共享实例已解绑。分别核对最后一个消费者离开、置空与资源清理。

#### F37-05 · MissingTranslation 模块例外

`libraries/nightmare/lint.xml:7-7`

```xml
    <issue id="MissingTranslation" severity="ignore" />
```

例外没有限定资源路径。对自有键另做清单核对，保留上游边界和执行器。

#### F37-05 · RESOURCE_ROOT

`ci/script/check_localizations.py:17-18`

```python
RESOURCE_ROOT = "apps/android/src/main/res"
LOCALE_CONFIG_PATH = f"{RESOURCE_ROOT}/xml/locales_config.xml"
```

该检查根指向宿主。宿主语言检查通过不能为独立模块的自有资源背书。

#### F37-06 · renderComposeDslNodes 模板

`tools/compose_dsl/templates/ToolPkgComposeDslGeneratedRenderers.kt.tpl:126-129`

```kotlin
@Composable
internal fun renderComposeDslNodes(
    nodes: List<ToolPkgComposeDslNode>,
    onAction: (String, Any?) -> Unit,
```

生成函数声明由模板提供。仅编辑生成的 Kotlin 文件无法保证再次生成后仍满足命名约束。

#### F37-06 · HistoryQuickScroller 的 layoutInfo

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelectorComponents.kt:150-153`

```kotlin
    val layoutInfo = listState.layoutInfo
    val visibleItems = layoutInfo.visibleItemsInfo
    val visibleItemCount = visibleItems.size
    val totalItemCount = layoutInfo.totalItemsCount.takeIf { it > 0 } ?: itemCount
```

拆分后组件仍在组合中读取列表布局。应核实滚动时定位与重组频率，不能按旧路径消失直接核销。

#### F37-07 · chat_model_count

`apps/android/src/main/res/values-en/strings.xml:23-23`

```xml
    <string name="chat_model_count">%d models</string>
```

数量占位与英文名词放在同一字符串。核实调用端数量语义及单复数，再决定是否按数量资源处理。

#### F37-07 · conversation_media_video_link

`apps/android/src/main/res/values-pt-rBR/strings.xml:3977-3977`

```xml
    <string name="conversation_media_video_link">&lt;link type="video" id="%1$s"&gt;Vídeo&lt;/link&gt;</string>
```

翻译文字嵌在带类型和位置占位的标记中。调整排版须保留协议结构并做解析回读。

#### F37-08 · saveSelection 的 commit

`apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt:78-80`

```kotlin
            .putString(iconPrefKey(appWidgetId), widget.icon)
            .putInt(orderPrefKey(appWidgetId), widget.order)
            .commit()
```

第 65–67 行开始返回这条写入链的布尔结果。替换扩展函数前先证实提交时机及失败结果仍能传给调用者。

#### F37-08 · AIForegroundService 的 SDK_INT 分支

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:235-238`

```kotlin
            val channelId = buildReplyNotificationChannelId(enableSound, enableVibration)
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) {
                return channelId
            }
```

分支决定是否进入通知渠道创建路径。此处为只读兼容层，核对受支持平台和宿主行为，不从历史提示派发删改。

#### F37-09 · getStatusBarHeight

`apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt:681-684`

```kotlin
    private fun getStatusBarHeight(): Int {
        val resourceId = context.resources.getIdentifier("status_bar_height", "dimen", "android")
        return if (resourceId > 0) context.resources.getDimensionPixelSize(resourceId) else 0
    }
```

资源查找失败返回零。合并同一表达式的多条诊断时应以窗口实际坐标验收。

#### F37-09 · executeDeployCommands 的 terminalPluginPath

`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:312-315`

```kotlin
            val terminalPluginPath = if (pluginPath.startsWith("/storage/")) {
                // 如果是Android storage路径，转换为sdcard路径
                pluginPath.replace(Regex("^/storage/emulated/\\d+"), "/sdcard")
            } else if (pluginPath.startsWith("/sdcard")) {
```

此处处理终端视角的路径投影。须同时核对原存储位置与执行环境可见位置，不能批量替换路径文本。
