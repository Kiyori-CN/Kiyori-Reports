---
id: "92"
wave: 15
title: "代码检索、结果续页与跨端上下文"
category: "跨域可靠性与百篇总验收"
scope: ["apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/", "apps/android/src/main/java/com/kiyori/platform/search/", "apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/", "apps/android/src/test/java/com/kiyori/platform/search/", "crates/kiyori_search/src/", "crates/kiyori_search_jni/src/", "apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt", "apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt", "extensions/types/files.d.ts", "docs/doc-src/contracts/platform_storage.md", "docs/doc-src/contracts/android_rust_runtime_boundary.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261215-tools-early", "20261215-tools-third"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 4
verification_pending_items: 10
---

# 92 代码检索、结果续页与跨端上下文

**续读的可靠依据是原环境、返回的文件路径和从 1 开始的真实行号。** 现有接口没有下一页游标。重跑同一搜索、增大上限或让模型再规划一轮，都不能证明接上了上次的末项。最先应守住命中行、它的标记和它对应的文本。

[范围](#range92) · [链路](#flow92) · [发现](#find92) · [工单](#work92) · [验收](#verify92)

<a id="range92"></a>

## 1. 审计目标、范围、前置基线与扫描方法

在两库 main 的上述 HEAD 核对工作区状态，产品未见差异，报告库交接目录为本地材料。仅用 Git 只读查询、rg、PowerShell UTF-8 文本核对。以 `git ls-files` 取 scope 中六个源码目录内跟踪的 kt、rs，逐文件读主链，逐名核测试并精读关键断言。再用 `git grep -l -E 'CodeSearch|CodeContextSearch|KiyoriNativeSearch' -- '*.kt'` 交叉定位 11 个 Kotlin 文件，9 个在目录分母中，另两个为标准文件工具及 Linux 一致性测试。用 `GrepResultData`、`grep_code`、`grep_context`、`readFilePart` 顺查注册、格式化、JS、提示和文档。旁支只核相关行，不折算全仓覆盖率。

- [总索引](../00_MASTER_INDEX.md) 与产品 `CONTEXT.md` 的 Android/Rust 分工、`docs/doc-src/contracts/android_rust_runtime_boundary.md:115-140`、`docs/doc-src/contracts/platform_storage.md:59-63,159-169` 为当前判据。跨端限 Android、本地 Ubuntu、宿主 JVM 和脚本消费。排除远端搜索、历史 Dart 路线、文件管理器 find_files、真实模型质量与使用者自行更改文件后的全局快照保证。
- 正式批次 `20261215-tools-early` 第一轮留存第 263、297 行给出按行续读及文件过滤线索。`20261215-tools-third` 的 D-03 记录 VCS 日志误入，现有 walker 和用例已有对应处理，不能沿用旧命中数。复核旧图 A–E 的适用范围和检索符号，未用旧基线替代当前路径，未引入历史可选参数。
- [40](40_rust_crates_safety_clippy_and_ffi_audit.md) F40-01/02、04/05、07/08 → [46](46_synthesis_dedup_and_conflict_resolution.md) G310/311、313/314、316/317。JNI 异常、构造不变量、成功 DTO 缺字段、峰值和 CI 均不重计。本篇让合法、字段完整的结果进入消费者，另核文本、行、顺序与选择。旧 P2 的独占文件仍查 40 原单。
- [48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 10、[50](50_synthesis_execution_work_orders.md) W012、W064 先于新单。F18-08/G142/W057 的图像入口、F25-05/G196/W012 的网络取消不在本题。[66](66_hosted_search_provenance.md) F66-06 至 08、[69](69_tool_invocation_ledger.md) F69-01/02、[70](70_conversation_compaction.md) F70-06 只接边界断言。核过 51–90 第 5 章，91 同波按读写与检索拆分。

<a id="flow92"></a>

## 2. 现状量化画像与热点分布

分母 12 个文件，共 2,552 行（含空行，以逐文件读取的行数相加）。核心 7 个文件 1,487 行，外置测试 5 个文件 1,065 行。用 `@Test` 与允许前导空白的 Rust `#[test]` 计 44 个测试声明，包含 JNI 内联 1 个，未运行。

| 范围 | 文件与行数 | 测试声明 | 核对重点 |
| --- | --- | ---: | --- |
| Kotlin 检索层 | CodeContextSearch 349、CodeSearchTools 125、NativeCodeSearch 80、CodeSearchTarget 37 | 0 | 四文件共 591 行，候选、扩读和合并聚集于首个文件 |
| Kotlin 平台、Rust 核心、JNI | KiyoriNativeSearch 64、kiyori_search 的 lib.rs 498、kiyori_search_jni 的 lib.rs 334 | 1 | 扫描、取消、编码与各自计量单位 |
| Kotlin 测试 | CodeSearchTargetTest 69、CodeSearchToolsTest 315、NativeCodeSearchTest 26、KiyoriNativeSearchTest 44 | 10 + 8 + 1 + 2 | 映射、筛选、合并、真实桥入口 |
| Rust 外置测试 | `crates/kiyori_search/src/tests.rs:1-611` | 22 | 文件限制、跳过项、UTF-8、行号、故障与取消 |

### 一次调用中谁持有什么

1. `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsTools.kt:132-141` 展开选项。`apps/android/src/main/java/com/kiyori/runtime/tools/FileSystemToolRegistrations.kt:463-495` 先交网络分流，本地路径调用 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:4100-4113`，空环境为 android。Linux 由 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:1248-1250` 委托同一搜索实现。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchTools.kt:59-103` 拒绝 repo 和未知环境，grep_context 的显式文件不用目录 glob，grep_code 仍传原过滤器。
2. `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:177-205` 固定本地 provider 和映射，拒绝活动 SSH。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchTarget.kt:5-35` 在 guest 路径展开主目录、消解点段，再映回 guest；`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearch.kt:19-34,43-73` 检查目标类型、可读性并还原展示路径。Linux 三轮与扩读共用 session，Android 后两轮重新准备，单轮多个查询共用目标。固定 provider 并不锁文件内容。`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemToolsConsistencyTest.kt:157-225` 已有切换 provider 与下次拒绝的反例。
3. `crates/kiyori_search/src/lib.rs:75-155,208-246` 使用 hidden(false)，启用父级、Git ignore、全局与本地排除。下降前剪枝 .backup、.operit、backup、.git、.hg、.svn，深度 0 放行后仍按相对与完整路径过滤。普通同名文件不因目录剪枝被拒。首段有 NUL 跳过，非完整编码探测。打开、读取失败返回错误。`crates/kiyori_search/src/tests.rs:383-539` 覆盖隐藏源码与仓库规则，未推断设备本机全局配置。
4. `crates/kiyori_search/src/lib.rs:35-68,157-185,260-285,306-332,378-391,484-495` 按字节限单行 8 MiB、模式合计 1 MiB，模式最多 1,024 个，context_lines 最多 4,096，结果文件最多 10,000。损坏 UTF-8 走替换字符；正则匹配为整行布尔值，同一行多次出现只算一行。单命中摘要取 300 个 Unicode 标量，多命中取前五行各 80、拼接后再裁至 200，单行上下文取 400。`crates/kiyori_search_jni/src/lib.rs:68-91,214-239` 传首行、摘要、上下文、计数，校验请求 UTF-16。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:1831-1852` 无列号字段。虚构文本 `中😀甲` 中甲前有 7 个 UTF-8 字节、3 个 UTF-16 单元、2 个标量，均不得当成搜索返回列。
5. `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:66-139,150-170` 三轮从一条意图前缀出发，每轮之后最多取八条去重查询供下一轮使用。有效查询至多 1+8+8 次扫描，各取前 30 个文件块，去重前上界 510。每轮先展示 24 个、各 800 单元，最多扩读 8 个。末轮后非空才发第四次模型请求，展示前 60 个、各 1,000 单元。无显式选择时沿用全候选顺序。`apps/android/src/main/java/com/kiyori/runtime/config/FunctionalPrompts.kt:697-717,721-754` 要求 ID 按相关度降序。
6. `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchTools.kt:35-55` 的 totalMatches 汇总返回文件的匹配行数，grep_context 取合并前选中候选数，filesSearched 取各扫描报告数与合并文件数中的最大值。后者不能推断多轮去重覆盖总数。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:1877-1906,1948-1964` 文本最多显示 30 组，折叠有提示。`apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt:29-38` 在 toString 之后才做预算，`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:144-145` 读取文本。保存该文本不能恢复已折叠组，结构对象仍可持有更多结果。

### 续读与取消的边界

`crates/kiyori_search/src/lib.rs:113-126,135-154` 到文件上限即停，未指定路径排序，既不探测下一项也不产生游标。两次搜索可能遍历不同前缀，不能用页号拼接。对同一个已定位的文件，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:1126-1145`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:530-562` 返回 startLine 为首行零基索引，endLine 为实际展示末行一基值。只有末行完整且文件仍一致，才可从 endLine + 1 续读。截断半行不可直接跨过，重读也不能承诺取到超长行的剩余列。新调用重新解析后端。

`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:216-223,479-490`、`apps/android/src/main/java/com/kiyori/runtime/tools/SuspendToolExecutor.kt:20-30` 区分同步入口和收集方协程。`apps/android/src/main/java/com/kiyori/platform/search/KiyoriNativeSearch.kt:31-46` 在取消时发信号，退出后关闭句柄；`crates/kiyori_search/src/lib.rs:94-109,131-132,248-258,311-315,374-376` 在读取前后、模式间和返回前查信号。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchTools.kt:112-120` 重抛取消。候选表为调用局部；没有发现跨调用共用命中表。`apps/android/src/main/java/com/kiyori/runtime/tools/ToolProgressBus.kt:71-86,110-128` 对同会话同名无 owner 的进度允许替换，不能据进度条判断结果已提交。取消晚到的进度和正文分开验收，不宣称已观察到旧命中覆盖新请求。

## 3. 制度性与根因诊断

扫描保留完整行数和有限预览，扩读返回带编号的普通文本，合并又尝试从文本重建命中集合。三个阶段都知道行号，却没有核对预览是否仍包含该行、同号行的内容是否一致。另一处混淆在于候选 ID 只对本次摘要有效，位置键、模型排序和源文件行序各自解决不同问题。守卫应同时对照原始块、选择摘要、结构结果和最终显示，单验 JSON 字段齐全无法覆盖。

<a id="find92"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F92-01 | P1 | `crates/kiyori_search/src/lib.rs:273-284,306-309`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt:69-83` | Android 普通文件仅用 CR 分行时，搜索与按行读取对同一命中给出不同位置 | 换行规则分歧 | 中 | 沿用 PR40-C，不改文件协议 |
| F92-02 | P1 | `crates/kiyori_search/src/lib.rs:333-345,348-366,404-405,428-449`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:1907-1924` | 长前文先占满预览，返回正计数，正文可能没有任何命中行号 | 预算未为首命中留位 | 中 | 保持预览边界与 JNI |
| F92-03 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:99-108,181-183,270-288`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:1910-1939` | 扩读整段替换原块，丢失次命中，截断或文件变化时还可能给非命中行加标记 | 未核窗口与原命中集合 | 高 | 复用读取器，兼容类只读 |
| F92-04 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:40-42,92-110,166-170` | 后轮为同一位置选中的扩读已执行却未进入最终摘要，另一查询的不同命中也可能随首行去重消失 | 位置相同即先到者胜 | 中 | 不持久化候选 |
| F92-05 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:127-139,177-208,237-266` | 分离块重排影响相关度，重叠块的首命中行号与摘要可能来自不同候选 | 合并顺序替代选择顺序，元数据局部更新 | 中 | 不改变分组协议 |
| F92-06 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:127-133,323-326` | 明确提供的无效选择可能变成默认前几项或被转成有效 ID | 缺省与无效混同，宽松整数转换 | 中 | 保留未选择时的现有顺序 |
| F92-07 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:66-73,291-303`、`crates/kiyori_search_jni/src/lib.rs:234-239` | 意图或两级摘要在补充字符中间截断，可能产生无效查询或不完整的选段输入 | UTF-16 切片不保代理对 | 低 | 复用现有边界函数 |
| F92-08 | P2 | `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt:243-244,394-395`、`extensions/types/files.d.ts:136-148`、`crates/kiyori_search/src/lib.rs:121-125` | 中英参数与脚本说明称最大匹配数，调用方据此按行估算覆盖或续页会出错 | 文件上限、命中行与文本组混用 | 低 | 只校准说明，不加分页能力 |

### 能区分正常和异常分支的样本

- **01、02**　`甲\rneedle\n尾` 的 Rust 第一行含中间 CR，FileTextWindow 第二行才是 needle，兼容格式的 lines() 还会再切一次。`crates/kiyori_search/src/tests.rs:307-317` 已证有 CRLF 夹具，未覆盖裸 CR。另取前十行各 400 个甲，第 11 行唯一 needle，context_lines=10。前十行至少占 10×408+9=4,089 个标量，4,000 的预算先溢出。Rust 仍计首行为 11，toString 走已有编号分支而没有第 11 行可标。默认三行前文没有这一触发条件。
- **03**　单个原块标了第 3 和 7 行，扩读同一文件返回普通编号，第 7 行不再带标记。只有这个候选时 merge 直接透传，显示层只补第 3 行。若模型等待时第 3 行已变，旧标记将落在新文本上。另见 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:232-239,1129-1132` 与 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:545-548`，实际截断尾注不在 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:1861-1864` 接受的三类元行内，整段可能进入旧版中心反推。普通失败沿用原上下文，不能把它记为已扩读。
- **04**　第一轮 A 文件第 4 行未扩读，第二轮同位置被选读，读完后已有键阻止写入。若两个查询都命中第 4 行，分别又命中第 20、40 行，前 120 单元相同还会在轮内提前合并。完全重复才适合直接略过。
- **05**　同文件互不相邻的 80、5 行按此顺序选中，排序后反转。跨文件 A80、B8、A5 还受按文件聚合影响，原结构不能任意交错。另取 A 的第 20 行扩读成 1–45，第 8 行只含 5–11。按起点先放第 20 行块，合并后 firstMatchLine=8、lineContent 仍描述第 20 行。现有 `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchToolsTest.kt:170-198,200-261` 分别覆盖不同文件顺序和顺向重叠，不能排除该组合。
- **06、07**　有候选时 `{"selected":[-1]}` 过滤成空而触发默认选择，`{"selected":[60]}` 在最多 60 个可见项中反而得到空；正数小数经 optInt 可能改指别项。合法的空选择沿现约。另取 59 个甲后跟 😀，take(60) 留下高代理。正则过滤和 JNI 对非法代理的处理可能不同，不能据此声称每次都报同一错误。
- **08**　一个文件有三行命中，max_results=1 仍可返回 totalMatches=3。31 个短文件各一行，若限额为 31，结构可含 31 组而兼容文本只显示 30 组。`crates/kiyori_search/src/tests.rs:112-122` 明确保留按文件限制与零上限。差量是修正参数含义，折叠及保存策略没有另计。

<a id="work92"></a>

## 5. 分阶段打磨与重构方案

先按 50 逐路径 W 表，再用文件名核 51–90 第 5 章，最后比对 40 第 5 章仍在的 P2 专单。下面为未来写入分工，所有改动和新增用例均未实施。

### 阶段一　锁定输入和选择边界

- **92-A，代码检索维护者，唯一持有 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt` 与 `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchToolsTest.kt`。** F92-06/07 → V92-06/07。读和终选共用 `decodeIds(array, shownSize)`。无选择与空数组按原规则，非空数组只收真实整数且位于当前展示区，去重后取限额，合法混排保序；显式全无效或错误类型给已有工具错误，不自动取前几条。原有无法解析的响应与缺键单列夹具，不擅自改变历史缺省。复用 `apps/android/src/main/java/com/kiyori/platform/util/TextBoundaries.kt:3-9` 的 prefixWithin 替换 60、800、1,000 处切片。验证失败按选择和字符边界两个小提交逆序撤销。
- **92-B，文件工具说明维护者，F92-08 → V92-08。** 仅持有 `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt`、`extensions/types/files.d.ts`。中英文及声明注释同步写明 grep_code 按命中文件上限，计数为已返回文件的命中行；grep_context 按选中项。说明文本可能折叠，同环境按文件和行续读，不承诺重跑顺序。形参、默认值和结果 schema 不动。双语或类型差异整单撤回。

### 阶段二　从真实行构建可续读的证据

- **PR40-C，原 Rust 搜索维护者，接 F92-01/02 → V92-01/02/09。** 仅原单持有 `crates/kiyori_search/src/lib.rs` 和 `crates/kiyori_search/src/tests.rs`，92 不另开写单。流式分行明确 CR、LF、CRLF，片尾 CR 只允许吞掉紧接的 LF；空行、EOF、字节上限与既有 CRLF 临界行为逐项比对。若行定义跨调用方无法一致，暂停合入，不能直接把 CR 删除。首个命中到来时，计算该行含前缀和分隔的实际预算，按需移去最远的前文并保留省略指示，完整输出首命中行号和既有单行预览；其余按原顺序和预算处理。不得扩大 4,000 标量正文或丢失总命中数。普通样本要求输出逐字一致，异常则分别撤窗口和分行提交。
- **92-A 续接同一文件，F92-03/04 → V92-03/04/09。** 先把可解析的原始编号块转为有序行及真实标记集合。扩读核对展示路径、环境、实际范围、相交行内容和标记，合法的已裁行只比可证前缀，不把摘要当原文。只把完整、校验一致的行合回，保留窗口外的原命中、间断符和省略事实。范围缺首行、正文冲突、截断无法判定时给出明确失败，取消原样传播，绝不按正文中心配号。兼容旧无编号输入保留原独立路径。现有 `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchToolsTest.kt:65-145` 用未编号模拟内容，应另加真实编号夹具，保留原 provider 断言。
- **92-A 接着处理候选。** 用 `mergeEvidence(existing, candidate, validatedRead)` 保持首次出现位置，逐行比较真实标记与可见内容，不再用 120 单元前缀证明相等。相同记录不重复计入，同址的新标记或后轮已验证扩读并入原位。不同正文不能取旧文本再叠新标记。先撤候选更新，再撤扩读合并，保留状态为调用局部，禁止加入跨请求缓存。

### 阶段三　恢复选中顺序并核对交付

- **92-A 最后一批，F92-05 → V92-05/10。** 入组前记录选择序号。仅在求区间并集时按源行排序，同一组按行号渲染，首命中行号和对应摘要从同一原块成对取出。文件按首次选中序号，文件内分离组按最早贡献者序号还原；若业务要求任意跨文件交错，既有分组无法表达，保持兼容并向原契约维护者说明边界。撤销时只回退排序及成对赋值提交。
- **只交断言。** PR40-D 持有 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearch.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearchTest.kt`。W064 持有 `crates/kiyori_search_jni/src/lib.rs` 和 `docs/doc-src/contracts/android_rust_runtime_boundary.md`。W012 持有 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt`，其余读取窗口和 Linux 出口由 91 归并，只交实际范围、CRLF、截断与取消样本。兼容 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt` 全程只读。
- **仅核交付副本。** 66-C 持有 `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt` 与 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt`，69-A 持有 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt`，70-D 持有 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt`。交付 30/31 组对照，核对同次调用、正文与已折叠说明，不把折叠前内容误称为已保存。无新增写权，任一层漂移停该批，不改历史结果。

## 6. 兼容性、风险与红线核对表

| 约束 | 保留与停线条件 |
| --- | --- |
| R48-01/05 | 自有 APK 0.1.0/1、自有库 0.1.0，身份、命名空间、历史路由、AIDL、JNI 两入口、协议、脚本类型和结果序列化冻结。新增列、页令牌或改历史编号均拒收 |
| R48-02/03 | 授权、路径及 provider 仍归文件工具，Rust 无状态，选择仅归当前调用，模型不决定路径。拒绝静默换源、重发、猜行、错误转空成功和用进度覆盖结果 |
| R48-04/06 | reader 不反依赖 app，Nightmare 保留执行器与原命名空间，webtoapp:shell 独立，上游与来源锁只读，terminal 仅父仓引用。存储、旧消息、工作区、ObjectBox 版本及 UID 备份不动 |
| R48-07 至 10 | 保留离线资源、许可、双语 README、历史证据和本机输入。缺少忽略输入只记实测前提。沿现有可信验证链与唯一文件持有人交付，未授权不执行 |

## 7. 防退化制度与自动化守卫设计

1. PR40-C 用独立写定的短文本行号与命中表核 Rust 结果，不再仅用生产 ContextPreview 生成期望。固定短读边界，比对全量计数、预览包含首标记、空行及未截时字节一致性。合法零命中作为反例，读取失败不得返回之前的部分块。
2. 92-A 用现有 runModel、scanWithStats、readFilePart 注入点，分别保存虚构扫描块、模型收到的摘要、最终结构与 toString。断言每个展示 ID 的来源、扩读次数、标记并集、已选顺序、首行和摘要配对。对同一输入交换查询完成先后，不能改换 ID 的归属。未编号历史夹具和真实编号夹具分开断言。
3. 92-B 将双语声明与 TS 注释的语义对照纳入评审，92-A 在原测试文件中断言实际限额和折叠行为。使用工具流的取消屏障分别检查结果、进度、下一次调用。只记录合成序号、数量与判定，不记录真实路径内容。失败由对应原单阻断，无新 CI 文件。

<a id="verify92"></a>

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。R 指获准后在产品根具备 Rust 1.100.0、锁定依赖和可写临时夹具目录；A 另需项目规定的 JDK、Android SDK、Gradle、宿主 JNI 和 Robolectric 输入。`apps/android/build.gradle.kts:1278-1297` 已为 Test 连接宿主库。新增断言均为拟建，尚不存在，须先由对应持有人补齐。命令找不到用例、过滤后为零、缺前提或只有构建成功，均不得记通过。

| 编号 | 状态及对应 | 前提与建议命令 | 样本、通过与失败判据 |
| --- | --- | --- | --- |
| V92-01 | verification_pending · F92-01 / PR40-C | R+A，拟补两端。`cargo +1.100.0 test --locked -p kiyori_search`，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 同一普通文本分别用 CR、LF、跨缓冲 CRLF 和无末换行。Rust 与 Android 续读均命中第 2 行，空行无重复且上限行为一致才过，错位或吞行失败 |
| V92-02 | verification_pending · F92-02 / PR40-C | R，拟补。`cargo +1.100.0 test --locked -p kiyori_search` | 十行各 400 个甲后命中，对比三行前文和零窗口。必须保留第 11 行标记、计数 1 和现行预算，普通样本原样，缺行或扩容失败 |
| V92-03 | verification_pending · F92-03 / 92-A | A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 原第 3、7 行均命中，扩读普通编号、尾注截断、文件被换三组。相符时两标记各一次，冲突时明确失败。只剩首标记、误标或双编号失败 |
| V92-04 | verification_pending · F92-04 / 92-A | A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 第二轮才选读第 4 行，另使两个查询前 120 单元相同但后续命中不同。新增行在第四次模型输入及对应结果中可见，完全重复不增项；丢读或重复计入失败 |
| V92-05 | verification_pending · F92-05 / 92-A | A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 同文件先 80 后 5，及 1–45、5–11 两块。分离组保持选序，合并块首行 8 与摘要同源，交错文件保持首次选中顺序；反转或错配失败 |
| V92-06 | verification_pending · F92-06 / 92-A | A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 对 read 和 selected 注入空数组、负数、小数、越界及有效重复混排。空数组保留原约，纯无效可辨，混排仅取合法首序；错误扩读或默认补项失败 |
| V92-07 | verification_pending · F92-07 / 92-A | A，拟补。`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 在意图第 60、两级摘要第 800、1,000 单元放高代理，另放完整 emoji 和汉字。查询及提示无孤立代理、未超限且完整字符保持才过，否则失败 |
| V92-08 | verification_pending · F92-08 / 92-B、92-A | A，拟补。`rg -n max_results apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt extensions/types/files.d.ts`，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchToolsTest"` | 一文件三命中、31 文件各一命中。限 1 时总数 3，限 31 时结构 31、文本 30 并提示折叠，中英和 TS 单位一致；虚构续页、丢折叠说明或改变默认值失败 |
| V92-09 | verification_pending · F92-01/02/03/04 / PR40-C、92-A | R+A，已有范围和映射用例。`cargo +1.100.0 test --locked -p kiyori_search`，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodeSearchTargetTest" --tests "*NativeCodeSearchTest" --tests "*LinuxFileSystemToolsConsistencyTest"` | 仓库忽略目录、隐藏源码、同名普通文件、guest 映射和模型中途换 provider。范围符合规则、同次仍读 A、下一次 SSH 拒绝才过，错误零命中或切源失败 |
| V92-10 | verification_pending · F92-03/05/08 / 92-A | A，现有取消测试加拟建并发屏障。`.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriNativeSearchTest" --tests "*CodeSearchToolsTest"` | 旧调用分别在扫描、选读与终选挂起后取消，新调用只命中乙。旧流无结果或伪失败，新调用只含乙且结构与显示同源才过。迟到进度另记，旧正文出现、句柄互扰或取消被吞失败 |

### 可核验源码摘录

#### F92-01 · read_line 的分隔符

`crates/kiyori_search/src/lib.rs:273-275`

```rust
        let newline = available.iter().position(|byte| *byte == b'\n');
        let count = newline.unwrap_or(available.len());
        if bytes.len().saturating_add(count) > MAX_LINE_BYTES {
```

只以 LF 定位换行。第 309 行去掉行尾 CR，行内独立 CR 仍会保留。

#### F92-01 · FileTextWindow.read 的 finishLine

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt:81-83`

```kotlin
                    if (previousCR || ch == '\n') {
                        finishLine()
                    } else if (total < end && !truncated) {
```

普通文件读取把独立 CR 视为换行，第 71–74 行另处理 CRLF。需与搜索在同一输入上比较实际行号。

#### F92-02 · search_reader 先写 previous

`crates/kiyori_search/src/lib.rs:339-342`

```rust
                        context.push_numbered_line(*number, false, preview);
                        last_context_line = *number;
                    }
                }
```

前文先写入同一个有上限的窗口，第 348 行在 overflow 已置位时跳过当前行的预览。

#### F92-02 · ContextPreview.push_numbered_line 的预算检查

`crates/kiyori_search/src/lib.rs:436-440`

```rust
        if self.chars + newline_chars + prefix_chars > Self::MAX_CHARS {
            self.overflow = true;
            self.overflow_at_line_boundary = true;
            return;
        }
```

剩余空间连行号都容不下时直接结束，调用处还需证明对首命中保留了空间。

#### F92-03 · readSnippets 的 content

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:284-287`

```kotlin
                val read = readFilePart(AITool("read_file_part", params))
                val content = (read.result as? FilePartContentData)?.content
                val snippet = if (read.success && !content.isNullOrBlank()) content else match.line.matchContext
                if (snippet != null) put(candidate.location, snippet)
```

成功时只提取内容，没有核对实显范围或命中集合。读取失败沿用原预览，不能算验证过的扩读。

#### F92-03 · search 的 matchContext 替换

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:104-108`

```kotlin
                    candidates[location] = if (snippet.isNullOrBlank()) {
                        candidate
                    } else {
                        candidate.copy(match = match.copy(line = match.line.copy(matchContext = snippet)))
                    }
```

非空片段整段替换，原来匹配的其他行标记不会自动进入普通编号内容。

#### F92-04 · search 的 candidates 写入条件

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:99-103`

```kotlin
            for (candidate in batch) {
                val location = candidate.location
                if (location !in candidates) {
                    val match = candidate.match
                    val snippet = snippets[location]
```

位置已登记就不再取得该轮片段，需对照第二轮才读取的同一命中。

#### F92-04 · searchRound 的 seen

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:166-170`

```kotlin
        val seen = HashSet<Triple<String, Int, String>>()
        batches.flatten().filter { candidate ->
            val match = candidate.match
            seen.add(Triple(match.filePath, match.line.lineNumber, match.line.matchContext.orEmpty().take(120)))
        }
```

同址且可见前缀相同不能证明完整的标记集合一致。

#### F92-05 · mergeOverlappingMatches 的 last.copy

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:200-203`

```kotlin
                        merged[merged.lastIndex] = last.copy(
                            firstMatchLine = minOf(last.firstMatchLine, block.firstMatchLine),
                            maxLine = maxOf(last.maxLine, block.maxLine)
                        )
```

首命中行号可以变小，lineContent 却保留原块的值。正文与摘要必须以同一来源核对。

#### F92-05 · mergeOverlappingMatches 的 sorted

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:184-186`

```kotlin
                val sorted = parsed.mapNotNull { it.second }.sortedWith(compareBy<ParsedBlock> { it.minLine }.thenBy { it.maxLine })
                val merged = mutableListOf<ParsedBlock>()
                for (block in sorted) {
```

内部按源区间排序是求并集所需，第 208 行直接按该列表渲染时，分离区间的选择顺序可能变化。

#### F92-06 · ids 的 optInt

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:323-326`

```kotlin
    private fun ids(plan: JSONObject?, key: String): List<Int> {
        val values = plan?.optJSONArray(key) ?: return emptyList()
        return List(values.length()) { values.optInt(it, -1) }.filter { it >= 0 }
    }
```

过滤后的空列表无法区分未选择和明确给出负 ID。此处输入是模型选择，与 JNI 成功结果解码分开。

#### F92-06 · search 的 selectedIds 分支

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:129-133`

```kotlin
            if (selectedIds.isEmpty()) {
                allCandidates.take(maxResults)
            } else {
                selectedIds.distinct().mapNotNull(shown::getOrNull).take(maxResults)
            }
```

只有非空列表再查可见区。校验全部元素后仍需保留输入是否显式非空。

#### F92-07 · search 的 initialQuery

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:66-67`

```kotlin
        val initialQuery = listOf(intent.take(60)).filter { it.isNotBlank() }
        var queries = normalizeQueries(initialQuery).ifEmpty { initialQuery }
```

意图前缀按 UTF-16 单元截断，边界在代理对中间时会产生孤立高代理。

#### F92-07 · digest 的 maxCharsPerItem

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:301-302`

```kotlin
                append((match.line.matchContext ?: match.line.lineContent).trim().take(maxCharsPerItem))
                    .append("\n\n")
```

两轮类型的摘要共用此切片。验收要检查最终送入模型的字符串。

#### F92-08 · search_with_cancellation 的文件块限额

`crates/kiyori_search/src/lib.rs:122-125`

```rust
            response.blocks.push(block);
            if response.blocks.len() >= request.max_results {
                break;
            }
```

每个命中文件增加一个块，退出条件不读取该文件的命中行数。

#### F92-08 · grepCode 的 totalMatches

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchTools.kt:51-54`

```kotlin
            val matches = result.matches.take(maxResults)
            // 每个 SearchBlock 代表一个文件及其实际 matchCount，汇总真实命中行数而非文件个数。
            val totalMatches = matches.sumOf { it.matchCount }
            ToolProgressBus.update(tool.name, 1f, "Search completed")
```

Kotlin 汇总返回文件的命中行数，数值可以大于 max_results。

#### F92-08 · fileSystemToolsCn 的 max_results

`apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt:394-395`

```kotlin
                    ToolParameterSchema(name = "context_lines", type = "integer", description = "匹配行前后的上下文行数", required = false, default = "3"),
                    ToolParameterSchema(name = "max_results", type = "integer", description = "最大匹配数", required = false, default = "100")
```

参数文案未注明按文件限制。英文和脚本声明应使用相同单位，不改变算法或默认参数。
