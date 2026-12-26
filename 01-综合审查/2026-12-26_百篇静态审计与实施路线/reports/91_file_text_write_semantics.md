---
id: "91"
wave: 15
title: "文件文本窗口、分段替换与原件保护"
category: "跨域可靠性与百篇总验收"
scope: ["apps/android/src/main/java/com/kiyori/runtime/tools/", "apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt", "apps/android/src/main/java/com/kiyori/platform/files/", "apps/android/src/main/java/com/kiyori/integration/ai/engines/", "apps/android/src/test/java/com/kiyori/runtime/", "libraries/agent-runtime-contract/", "apps/codex-runtime/", "apps/antigravity-runtime/", "docs/doc-src/contracts/platform_storage.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261215-tools-early", "20261215-tools-third", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 3
verification_pending_items: 10
---

# 91 文件文本窗口、分段替换与原件保护

最值得先拦下的是两种可静态推导的错误写入。普通 Android 局部编辑会用两次宽松解码后的相等字符串确认原件，损坏字节可能在未编辑区被改写。运行时沙箱只取 `content`，调用者按约传入非空 `new` 也可能得到成功的空文件。两者都发生在返回摘要之前，不能靠核对摘要修正。

[范围](#scope) · [链路](#paths) · [发现](#findings) · [工单](#orders) · [验证](#verify) · [原码](#可核验源码摘录)

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

在两库 main 的上述 HEAD 静态阅读，按 `AGENTS.md`、`CONTEXT.md:136-149`、`docs/doc-src/contracts/platform_storage.md:31-45,52-68,73-78,91-99` 与 `docs/doc-src/package-dev/files.md:61-131` 区分展示、局部修改、整文更新和另存契约。不运行任何脚本或测试，不打开真实目标、书签、终端会话或用户数据。completed 仅指本次审计。路径默认从产品根起算，历史材料另标报告库。

- 分母按 `git ls-files 'apps/android/src/main/java/com/kiyori/runtime/tools/builtin/*FileSystemTools.kt'` 枚举，9/9 核到声明、委托或拒绝分支。另按 `rg -n 'create_only|expected_content|FileTextWindow|applyFileInternal|replaceUniqueFragment|writeLocalTextStaged' apps/android/src` 反向追到生产者、写口和测试。7 个文本工具名全查，`file_exists` 仅算依赖。二进制、搜索排序和 UI 保存不进入分母。
- 指定的五个辅助文件与 SAF 后端 6/6 覆盖。额外核沙箱两端的自有接线和共享打开模式。未检查 terminal 子模块内部、实际 SSH 文件系统、厂商 SAF 实现和外部进程时序。测试分母仅为第 2 章列出的 11 个精确同名候选，查到 8 个，不能推断整个测试库无间接覆盖。
- 报告库 `07-专项问题调查/2026-12-15_开发工具链前两轮留存/02_第二轮_正文恢复件.md:33-37,104` 与 `07-专项问题调查/2026-12-15_开发工具链第三轮黑盒测试/Kiyori工具链缺陷修复报告_第3轮_2026-12-15.md:419-438` 的 F8、F11、F12 已覆盖已存在拒绝、重名提示、行内编辑和大文件尾读。保留这些正例，增量为查询后出现、读后变化、损坏编码及分支差异。`work/20261226-blueprint-b-arch-deadcode/blueprint.md:2526-2530` 的 591 是沙箱 DTO 依赖，`work/20261226-blueprint-e-perf-apk/blueprint.md:41-57` 是异常热点，两者并入同一持有人复核，不重计。A/C/D 按上述符号检索无对应修改点。
- 经[46](46_synthesis_dedup_and_conflict_resolution.md)、[48](48_synthesis_redlines_and_compatibility_audit.md)、[50](50_synthesis_execution_work_orders.md) 对照，F18-08/G142/W057 与 F25-05/G196/W012 处理 OCR 和网络取消。F29-06/G224 是对话确认框换目录，F32-01/G242 是新建可用态，F32-02/G243/W033 管回收清单。24 的暂存清单和 34 的语法计数不能替代本文的字节比较。F62-02 只管附件消费。F66-06 与 66-C、70-D、69-A/C 的模型裁剪、输入投影、账本及发布均不在写集。76 的编辑器、撤销与备份不变。第 92 篇只交搜索消费断言。

<a id="paths"></a>

## 2. 现状量化画像与热点分布

| 热点与分母 | 实际调用及已具备的保护 | 边界 |
| --- | --- | --- |
| 7 个工具名 | `apps/android/src/main/java/com/kiyori/runtime/tools/FileSystemToolRegistrations.kt:74,94-149,171-188,339-391` 注册 read_file、read_file_part、read_file_full、write_file、apply_file、create_file、edit_file。普通与流式 apply 均先判网络和沙箱，余下每次取工具 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NetworkFileSystemTools.kt:21-27` 只放行目录浏览。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:38-56,67-109` 识别两个环境，支持以上七项中的五项，apply 与 edit 明确拒绝 |
| 5 档 Android 身份 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/ToolGetter.kt:93-109` 解析实时权限。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/accessbility/AccessibilityFileSystemTools.kt:7` 继承标准，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/admin/AdminFileSystemTools.kt:7` 与 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/root/RootFileSystemTools.kt:7` 沿调试继承链 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:62,962-978` 内部路径、linux、SAF 仍委托。五档不能算五份独立提交能力 |
| 2 个委托目标 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:160-175,756-768,1169-1175,1555-1561` 按环境分 Linux 和 repo。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:668-686,973-989` 校验目录查询、同名歧义，短写用 wt 防残尾 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:121-129,407-433,482-486` 单次内部委托复用实例。工具对象复用与整次补丁固定 provider 是两个条件 |
| 窗口 3 种实现 | `apps/android/src/main/java/com/kiyori/runtime/tools/ToolExecutionLimits.kt:6-11` 给出 32,000 与默认 200 行，后续内联 24,000 单独处理。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt:18-25,49-94,123-146` 按字节读前缀并多探一字节，截在 UTF-8 序列中间时保留完整字符。分行按 Kotlin 字符单元扣预算，跨缓冲 CRLF 计一次，起点超界钳到末行 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:1047-1048,1121-1145` 和 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:1629,1654-1680` 流式计行。Linux 与调试先数后取，沙箱以 8 MiB 上限读后切分。行号、截断提示另加，32,000 不能解释成最终传输字节上限 |
| 本地 3 条保护路径 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalTextDocument.kt:22-42,47-70` 严格读取与另存，`apps/android/src/main/java/com/kiyori/platform/files/KiyoriUtf8DocumentReader.kt:7-26` 最多 1 MiB、拒 NUL 和坏编码，合法 UTF-8 BOM 随内容保留。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:19-42,45-81` 同目录、严格编码、关闭后 force、保留权限、提交前查取消，创建走原生不覆盖 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplace.kt:15-40,41-70,73-88` 只管复制和移动。双指纹、旧目标移至 previous、失败恢复不压竞争者，发布后再验目标及旧件，移动删源前再验。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedLocalFileBridge.kt:67-68` 才分派此模式，文本编辑不自动获得该恢复保证 |

测试样本按 `git ls-files 'apps/android/src/test/*'` 精确匹配类名。`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindowTest.kt:14-96`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/FileToolResponsePolicyTest.kt:21-56`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ApplyFileOverwriteTest.kt:27-40,59-81,113-136`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemToolsConsistencyTest.kt:117-125,269-282,321-339` 分别覆盖窗口、摘要、替身写入及单操作固定与取消。另有 `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWriteTest.kt:14-68`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalTextDocumentTest.kt:14-66`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplaceTest.kt:22-159`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/FileReplacementDiffTest.kt:8-17`。未见同名 SandboxFileSystemToolsTest、SafFileSystemToolsTest、DebuggerFileSystemToolsTest。没有执行这些测试。

## 3. 制度性与根因诊断

1. **可显示不等于可逆。** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3388-3428` 的内部完整读只传路径和环境，已拒绝读取失败和非 FileContentData 结果，并校验可选整文 old。`apps/android/src/main/java/com/kiyori/platform/util/FileUtils.kt:86-105` 默认抽 512 字节，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:1596-1603` 抽前 1024 后宽松转码。选段显示允许替换字符，写回要求可还原的原始字节。不要把展示截断结果、特殊文件提取文本或模型重放文本用作原件。
2. **同一个补丁有多个决策点。** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3134-3179,3247-3265,3306-3325,3367-3385,3511-3518,3550-3573` 初查失败、已有同名、缺 new 均提前返回。edit 走精确字符算法。apply 的 replace/delete 经 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:398-405` 进入结构化算法。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt:22-44,136-171,304-317,371-415,699-705` 前者按 LF 逻辑匹配，从起点加一检查重叠并映回原始偏移。后者保留相似度门槛和重复检查，只在局部拼接时处理边界。不能用精确路径的测试为另一条路径担保。
3. **请求、提交和观察各有时间点。** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileToolResponsePolicy.kt:9-19,22-41` 从拟写字符串计算行数、字节、摘要，摘要差异超过 60 行留首 40 尾 15，超 6000 字符留首 4000 尾 1500。预先计算防止写后差异计算失败，不能证明后端已存入相同字节。普通写与追加、已有目标和仅新建的成功判据也不同。

<a id="findings"></a>

## 4. 发现清单（Findings）

| 编号 | 级别 | 证据与符号 | 触发与影响 | 根因及修复点 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F91-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:829-840,3388-3420` readFileFull，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:37-41,45-60` writeLocalTextStaged | 文件头是普通文本，后部含非法 UTF-8，编辑前段唯一片段。两次读取都生成替换字符，原损坏字节可被永久改写 | 仅写端严格。编辑首读和复核都按原字节严格校验，合法 U+FFFD 和 BOM 不能误拒 | 中 | R48-06 不清原件 |
| F91-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:115-133,3247-3256,3390-3397,3558-3569` applyFileInternal，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:38-39,124-125,347-348,603-605` fs | linux 补丁查存在、完整读、写之间活动连接变化，可能把 A 的内容写给 B 的同路径。单读已有固定实例 | 每个子操作重新解析 fs。整次操作只取一个 provider，失效即终止 | 高 | R48-02 不换后端 |
| F91-03 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3317-3320,3563-3567,1212-1215`，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:892-906,973-989`，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:582-586,603-605`，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:962-978,1023-1044` writeFile | 固定同一后端，查询后已有同名者或合并期间旧文变化。SAF 可复用同名文档并截断。Linux 和调试外部路径亦未转交条件 | create_only、expected_content 仅普通暂存消费。绑定真实目标、复核原文、限定仅新建，有条件请求无法实现时明确拒绝 | 高 | R48-03 不删后建，不授新权 |
| F91-04 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:334-354,689` handleCreateFile，`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:317-323,462-470` openWritableFd | 可写且空闲的沙箱接受 new 时可创建空文件报成功。stat 失败后若打开成功，还可能截断既有普通文件 | getOrNull 混淆查询失败与缺失，只读 content，再走普通 w。创建前校验入参和查询，禁止把截断流用于仅新建 | 高 | R48-05 AIDL 与引擎协议只读 |
| F91-05 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt:165-169,296-297,327-336,368-369` applyFuzzyOperations | 合法 CRLF 或混合换行文件，apply 只替换或删除中间一块，未触及的前后行也会被改为 LF。精确 edit 不走此分支 | 拆行后丢失分隔符再统一拼接。保留原始区间和分隔符，仅重建命中范围 | 中 | R48-06 保留未编辑字节 |
| F91-06 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:37-42,51-61,70-79` writeLocalTextStaged，`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWriteTest.kt:38-47` | 初次 expectedContent 比较后、最终属性检查前，同一文件被改成等长异文且 mtime 未变化时，更新仍可覆盖竞争内容 | 暂存后只比 fileKey、size 和 mtime。提交前再比完整原字节。已知最后复核至提交间的竞态不计入此项 | 中 | R48-06 不承诺跨进程事务 |
| F91-07 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:249-275` handleReadFilePart，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:229-244` FilePartContentData | 请求第一行时显示 Lines 2-1，末尾换行多出空行，缺 end 时可能取到整文 | 直接传 1 基起点且用 lines() 全切。统一按窗口计算行号、默认范围及截断，兼容类不改 | 低 | R48-05 保留字段 |
| F91-08 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt:98-106` providerLines，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:527-559`，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:796-807,844-863` readFilePart | 计数后文件缩短，预期三行却只返回无尾换行的一行，提前结束未标记。调试计数非空但无法解析时也可误报空文件 | 只检查多行及预算，未辨别无法解释的短缺。保留已约定真空行还原，其他矛盾报错 | 低 | R48-03 不猜正文 |
| F91-09 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileToolResponsePolicy.kt:13-19` summary，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:1218-1237,3550-3588,3603-3615`，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:989-1014` | wt 打开后写入或关闭异常，目标可能已改变但仅返回一般失败。流正常返回也未核实目标是否与拟写摘要相同 | 把调用返回当最终观测。按提交阶段区分失败和未确认，获准时回读同目标，摘要仍标拟写内容 | 中 | R48-03 不重发、不隐式恢复 |

**沙箱可达性与限制。** `apps/android/src/main/java/com/kiyori/integration/ai/engines/RuntimeSandboxStorageRepository.kt:190-205` 和 `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:285-294` 将 append=false 传成 w。`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexRuntimeService.kt:188-191`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:494-498` 校验调用方及代际，再由 `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexSandboxStorage.kt:188-189`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySandboxStorage.kt:196-197` 进入共享打开器。占用、非法父目录、链接和目录仍会拒绝。F91-04 只针对已获授权并实际分派到该工具的请求，未证明每个模型界面都能选中这两个环境。

**边界判别。** F91-02 使两端内容相同也能选错目标，F91-03 固定 provider 后仍可丢前置条件。F91-06 用有效编码和相同文件身份排除 F91-01。F91-09 只统计真正进入输出阶段后的证据空缺。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:1033-1066` 已在分块失败时停止，不应再切换写法。文件存在、非空、读回相同、归因于本次提交是四个不同判据。上述分支均未据此推断真实数据损失。

<a id="orders"></a>

## 5. 分阶段打磨与重构方案

按 50 的完整文件表先核 W，再检索 51–90 第 5 章。下列路径按最终写者互斥，测试均为拟新增且尚不存在。已分配给旧单的文件只交行为差量。不为入口、模型、搜索或账本再建写者。

### 第一阶段　先保护写前事实

- **91-A 本地暂存维护者，F91-01、06 → V91-01、06、10。** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/TextOriginGuardTest.kt`。给 W012 提供内部严格文本读方法，按块 REPORT，保留 BOM、末行与合法 U+FFFD，二进制或不可逆则停。写前用严格重编码的 expectedContent 与目标原字节流比较，暂存后在属性检查旁再比一次，查取消后原提交。保留 createOnly、不覆盖、普通显式整文写与已有追加分支，不套用编辑器 1 MiB 上限。回退先停条件写接线，保留原件与既有暂存清理。
- **91-B Linux 后端维护者，F91-02、03、08、09 → V91-02、03、08、09。** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/CompositeFileBindingTest.kt`。提取一次调用内的 exists、full、write 和确认读委托，显式传同一实例，沿用 readFileFullWithProvider，禁止再次取 fs。仅用能证明原文和提交条件的既有能力，连接失效不切换。回退前撤 W012 接线，冻结未确认写入。
- **91-C 外部写入适配维护者，F91-03、08、09 → V91-03、08、09。** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/NonLocalWriteGuardTest.kt`。确认 URI 和文档 ID 或原 shell 目标，打开前复核整文与取消，严格编码在截断前完成。仅创建操作不复用既有项，不能保证不覆盖则在开流前返回既有不支持失败。调试计数只接受合法数字或确证的空结果。回退保留条件拒绝，绝不转普通覆盖。
- **91-D 沙箱工具维护者，F91-04、07 → V91-04、07。** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/SandboxTextContractTest.kt`。以显式 new 为准，空串合法，缺失、字段冲突和 stat 失败均不打开写流。先盘点旧 content 调用者，既有 write_file 仍取 content，不串用。当前 w 不能仅新建，不得用它冒充排他创建或退到另一引擎，无法确认时走既有不支持结果。窗口接 91-F，保留沙箱原上限和权限。回退先撤窗口接入，保留创建前阻断。

### 第二阶段　保留原始偏移并验证结果

- **91-E 补丁维护者，F91-05 → V91-05。** 独占 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/PatchBytePreservationTest.kt`。匹配视图记录每行起止与原分隔符，定位后自后向前按原始区间拼接。全行删除只消费该行所属分隔，行内修改保留两侧，新增行按命中区换行，末行无分隔保持原状。保留既有缩进、阈值、歧义拒绝和精确算法。区间无法确定时失败。回退撤新拼接，冻结不能证明保真的修改。
- **91-F 分段读取维护者，F91-07、08 → V91-07、08、10。** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ProviderWindowIntegrityTest.kt`。复用 read 与 requestEnd，只有已知 provider 的尾空行条件才补齐。预算内仍缺行则返回原错误通道，超预算保留截断与实际末行。不得猜测缺失内容，原有单个尾空行协议本身不能分辨同时发生的修改。回退先撤 D 的接入，短缺继续可见。
- **91-G 文件回执维护者，F91-09 → V91-09、10。** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileToolResponsePolicy.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/TextReceiptIntegrityTest.kt`。纯函数消费提交阶段、既有摘要和后端观察，保持原字段与 diffMode。未开流明确失败，打开后异常只在已有读取授权且同一目标时比对原长与字节，无法确认、局部或他写一律返回既有失败并在 details 标明状态未确认。即使内容相同也不把失败推断为本次成功。正常非追加有可核对回读时，摘要不符不得报成功。追加不拿片段摘要比整文。取消直接抛出，禁止强行回读。撤回时保留未确认判据与原始错误。

### 第三阶段　单入口合入与联验

**W012 原持有人** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt`（50 第 656 行），承接 F91-01、02、03、06、09 → V91-01、02、03、06、09、10。此处只交差量。内部次序为 `bindOnce → exists → strictOriginal → merge → prepareSummary → guardedWrite → observeSameTarget`。创建跳过原文读取，旧文校验不得复用展示结果。各后端只回传本次调用事实，G 负责表达，不新增账本。与 G196 及 G142 差量同人合入。原文件管理器模式、非文本特殊读取、append 和工具鉴权另走原路。

合入时先落 A/B/C/D 的前置拒绝，再合 E/F/G 和 W012，最后按第 8 章联验。若失败，按 W012、消费者、辅助逻辑的逆序撤本次接线。不能安全回退的条件写保持显式失败，停止该批交付。保留未确认目标、竞争者和 previous，禁止用旧快照自动反写。第 92 篇只核编号文本和实显末行，66-C 的 ToolResponseBudget、ConversationMarkupManager 与 70-D 的 ConversationInputProjection 无写入差量。

## 6. 兼容性、风险与红线核对表

| 约束 | 本次裁决与退出条件 |
| --- | --- |
| R48-01、04、05 | 自有 0.1.0/1、身份、namespace、兼容入口、历史路由、AIDL/JNI、工具名与参数、FilePartContentData、书签及引擎协议不改。reader 不反依赖 app，Nightmare 原执行器和命名空间、webtoapp:shell 独立性、上游与来源锁只读，terminal 只核父仓引用。触碰即撤接线 |
| R48-02、03 | 既有权限层决定能力，原写入者唯一提交。不能证明身份、原文或仅新建条件时显式失败。未知不重复写、不换服务、不降级、不在取消后继续 IO。不得扩权以取得回读 |
| R48-06、07 | 原路径、旧偏好、原件、备份、ObjectBox 版本及 UID 备份不动。保留离线资源、许可与恢复证据。缺本机忽略输入只记待验，不补下载。新增严格读及二次比对有额外 IO，不承诺性能收益 |
| R48-08 至 10 | 双语 README、历史材料、工具协议和生成源冻结。旧测试不删除，不改 CI 授权。未获准的设备、云与签名步骤不得替代隔离验收。有同路径或共用生成源时先合并给旧持有人 |

## 7. 防退化制度与自动化守卫设计

- 在 A/E 的拟建单测中按固定种子生成 LF、CRLF、孤 CR、BOM、空末行、多字节及重复片段。按原始字节区间检查前后缀，不可只比规范化字符串。无改动、冲突、异常都断言目标快照和提交次数。保存真实 U+FFFD 为正例，非法序列宽松解码后相等为反例。
- B/C/D 的替身分别记录操作序号、不可逆阶段、实例代号、已写长度及关闭次数。模拟同路径不同实例及同实例不同版本，要求条件失败时零开流，提交后最多一次写尝试。仅留合成标记，不存真实内容、URI、路径或凭据。
- F 的窗口断言用独立行序列作基准，非空时 `endLine = startLine + 实显行数`，首行显示 startLine+1，截断不得留下半个代理对。对既有空文档零行元数据单独断言，不改兼容层的空范围文案。G 的回执断言对照实际字节观察和阶段，不能把摘要预计算当验证成功。由原选测维护者承接类名映射，缺用例、未收集或无结果不能放行。

<a id="verify"></a>

## 8. 后续实测与 `verification_pending` 清单

以下 10 项均未执行。共同前提是后续获准、产品根的离线 Android/JDK 与 Gradle 依赖完整，拟建类先落地。仅用 JVM 临时目录、合成字节及可控 provider、流、时钟和服务替身，不连真实用户存储或 SSH。命令只供后续授权验证，未收集到对应样本仍待验。

| 编号 | 状态 | 关联、额外前提与建议命令 | 样本与通过、失败标准 |
| --- | --- | --- | --- |
| V91-01 | verification_pending | F91-01，A/W012，拟建 origin 组。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*TextOriginGuardTest.origin*"` | BOM、合法替换字符和多字节保持原字节。首 512 字节后坏序列、NUL、特殊提取结果不入写口。误拒合法文本或坏字节被改写即失败 |
| V91-02 | verification_pending | F91-02，B/W012，拟建切换替身。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*CompositeFileBindingTest"` | 查后、读后、合并后分别切换 A/B。一次请求只用 A，失效拒绝，下次新请求可用 B。跨实例一次或取消后写即失败 |
| V91-03 | verification_pending | F91-03，B/C/W012，拟建条件写夹具。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*NonLocalWriteGuardTest.conditions*" --tests "*CompositeFileBindingTest.conditions*"` | SAF 单名变更、重名、不可查询、固定 Linux 实例及调试外部路径的迟到同名者，均须拒绝且旧件字节不变。合法普通短写仍用 wt。开流后才发现前置冲突即失败 |
| V91-04 | verification_pending | F91-04，D，拟建双引擎替身。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*SandboxTextContractTest.create*"` | 显式空与非空 new 分别解析，缺参、冲突、stat 失败、仅 w 能力都零截断。既有显式 write_file 仍传 content。空文假成功或退到其他引擎即失败 |
| V91-05 | verification_pending | F91-05，E，拟建原始区间基准。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*PatchBytePreservationTest" --tests "*FileReplacementDiffTest"` | CRLF、混合换行、无末换行，分别替换中间整行及删除局部。仅目标区改变，精确 edit 的重叠仍拒绝。任何额外 LF 化或歧义提交即失败 |
| V91-06 | verification_pending | F91-06，A/W012，拟建可控属性夹具。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*TextOriginGuardTest.concurrent*" --tests "*LocalStagedTextWriteTest"` | 在暂存期间注入同身份、同长度、同 mtime 的不同字节，提交计数为零，竞争版保留。未变化时提交一次。覆盖竞争版、残留本次暂存或吞取消即失败 |
| V91-07 | verification_pending | F91-07，D/F，拟建沙箱读替身。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*SandboxTextContractTest.window*" --tests "*FileTextWindowTest"` | 单行带 LF 的首行显示 1-1 of 1。空文、201 行默认取 200、8192 边界 CRLF、孤 CR、长行表情与超末行钳制同标准窗口。起点偏移、假末行或漏截断即失败 |
| V91-08 | verification_pending | F91-08，B/C/F，拟建计数和取行替身。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ProviderWindowIntegrityTest" --tests "*LinuxFileSystemToolsConsistencyTest"` | 预计三行实际仅一行、调试非法计数均须返回明确错误。约定尾空行和 SSH 多尾分隔保真，预算裁剪有标记，取消向上传播。伪造行或普通成功掩盖短读即失败 |
| V91-09 | verification_pending | F91-09，B/C/G/W012，拟建读回夹具。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*TextReceiptIntegrityTest" --tests "*NonLocalWriteGuardTest.receipt*"` | 正常短写、空写、第二块失败、关闭异常、无回读权、回读同长异文及取消。只正常可核对者给确认，失败保留阶段和不确定性，追加不重复。重发、越权读取或摘要冒充回读即失败 |
| V91-10 | verification_pending | F91-01、06、07、09，A/F/G/W012，原有回归组和依赖可用。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*LocalTextDocumentTest" --tests "*LocalConfirmedReplaceTest" --tests "*ApplyFileOverwriteTest" --tests "*FileToolResponsePolicyTest"` | 另存冲突保原件，确认替换失败恢复或保留 previous，整文空写无需删除，摘要保首尾、UTF-8 字节数与实际行数一致。回归用例失败或未运行不得放行。这些旧例不替代新增矩阵 |

### 可核验源码摘录

#### F91-01 · readFileFull 的普通文本读取

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:829-833`

```kotlin
            // Check if file is text-like by analyzing content
            if (FileUtils.isTextLike(file)) {
                val content = file.readText()
                return ToolResult(
                    toolName = tool.name,
```

这里在抽样判断之后读字符串。预览可以容忍替换字符，进入编辑前还要证明完整原字节可逆。

#### F91-01 · writeLocalTextStaged 的 expectedContent

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:37-40`

```kotlin
    if (expectedContent != null) {
        check(before != null && target.toFile().readText(Charsets.UTF_8) == expectedContent) {
            "File changed since it was read; original file was retained"
        }
```

第二次宽松解码仍可能得出同一个字符串。严格编码器只能发现待写字符串本身的问题。

#### F91-02 · LinuxFileSystemTools.fs

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:38-39`

```kotlin
    // 新操作使用当前 SSH/本地后端；操作内部和委托读取必须共享捕获的实例。
    private val fs get() = getLinuxFileSystem()
```

getter 每次调用重新取当前后端。一次补丁应只调用一次，不能在读后和写前重新选取。

#### F91-02 · LinuxFileSystemTools.writeFile

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:603-605`

```kotlin
        return try {
            val provider = fs
            val result = provider.writeFile(path, content, append)
```

写入再次捕获 provider。对照 124-125 和 347-348 的独立捕获，在合并期间切换活动实例应保持原目标。

#### F91-03 · applyFileInternal 写入前置条件

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3563-3567`

```kotlin
                            ToolParameter("path", path),
                            ToolParameter("content", mergedContent),
                            ToolParameter("expected_content", originalContent),
                            ToolParameter("append", "false"),
                            ToolParameter("environment", environment ?: "")
```

已有文件传回最初原文，创建另在 3319 传 create_only。应逐个核实接收者的写前检查。

#### F91-03 · SafFileSystemTools.writeFile 的合成路径

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:892-894`

```kotlin
                    val created = findChildForWrite(parentUri, name)
                        ?: createChildDocumentOrNull(parentUri, name, requireSafCreateMimeType(name))
                        ?: return@withContext ToolResult(
```

普通覆盖可以用已存在的同名文档，仅新建时不得接手查询后出现的目标。

#### F91-03 · DebuggerFileSystemTools.writeFile 的输出选择

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:1023-1026`

```kotlin
            // 使用固定的 base64 写入链路；失败后不能换方法重写，append 可能已经产生部分副作用。
            val redirectOperator = if (append) ">>" else ">"
            val maxInlineBase64 = 32768
            val base64ChunkSize = 16384 // 4的倍数，保证base64解码边界正确
```

外部路径按追加与否选择写法。合并时还需显式核对写入条件，不能靠失败后再执行。

#### F91-04 · SandboxFileSystemTools.handleCreateFile

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:341-346`

```kotlin
        val stat = repo.statPath(engineId, rawPath).getOrNull()
        if (stat != null && stat.exists) {
            return errorOpResult("create_file", env!!, rawPath, "目标文件已存在", FileCopyErrorCode.CONFLICT)
        }
        val content = tool.param("content") ?: ""
        val res = repo.withWriteStream(engineId, rawPath, append = false) { out ->
```

查询失败与缺失在此合并，并只读取 content。标准 new 入参和仅新建条件必须在打开之前验证。

#### F91-04 · SandboxFilesystemEngine.openWritableFd

`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:466-470`

```kotlin
        if (target.exists() && (isSymlink(target) || target.isDirectory)) return null
        val modeBits = ParcelFileDescriptor.MODE_CREATE or
            ParcelFileDescriptor.MODE_WRITE_ONLY or
            if (append) ParcelFileDescriptor.MODE_APPEND else ParcelFileDescriptor.MODE_TRUNCATE
        return runCatching { ParcelFileDescriptor.open(target, modeBits) }.getOrNull()
```

既有普通文件不在该拒绝条件内，非追加进入截断模式。该共享实现只作能力证据，不能直接扩展协议。

#### F91-05 · FileBindingService.applyFuzzyOperations 行视图

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt:296-297`

```kotlin
        val originalLines = originalContent.lines().toMutableList()
        val enrichedOps = mutableListOf<Triple<EditOperation, Int, Int>>()
```

行字符串列表未记录原分隔符，匹配视图应另保留原文区间。

#### F91-05 · applyFuzzyOperations 拼接出口

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt:367-369`

```kotlin

        return Pair(true, originalLines.joinToString("\n"))
    }
```

成功出口对全文件使用统一 LF。以未编辑区逐字节相等作为判据，精确 edit 的原偏移算法另行保留。

#### F91-06 · writeLocalTextStaged 提交前属性比较

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:70-74`

```kotlin
            val current = Files.readAttributes(target, BasicFileAttributes::class.java, NOFOLLOW_LINKS)
            check(current.isRegularFile && current.fileKey() == before.fileKey() &&
                current.size() == before.size() && current.lastModifiedTime() == before.lastModifiedTime()) {
                "File changed while preparing the write; original file was retained"
            }
```

所有属性一致仍不足以证明暂存期间原始内容未变化。只核此次检查以前的变更。

#### F91-07 · handleReadFilePart 的沙箱切片

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:258-262`

```kotlin
        val lines = bytes.toString(Charsets.UTF_8).lines()
        val totalLines = lines.size
        val startLine = (tool.param("start_line")?.toIntOrNull() ?: 1).coerceIn(1, totalLines.coerceAtLeast(1))
        val endLine = (tool.param("end_line")?.toIntOrNull() ?: totalLines).coerceIn(startLine, totalLines.coerceAtLeast(1))
        val slice = if (totalLines == 0) "" else lines.subList(startLine - 1, endLine).joinToString("\n")
```

按一基行号取子列表，未给结束行时取到总行数。应按既有窗口默认值和尾行规则裁定。

#### F91-07 · handleReadFilePart 返回坐标

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:269-273`

```kotlin
                partIndex = 0,
                totalParts = 1,
                startLine = startLine,
                endLine = endLine,
                totalLines = totalLines,
```

起点未经减一直接返回。修复位置是构造端，不能改变公用结果类型。

#### F91-07 · FilePartContentData.toString

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:240-243`

```kotlin
    override fun toString(): String {
        val partInfo =
                "Part ${partIndex + 1} of $totalParts (Lines ${startLine + 1}-$endLine of $totalLines)"
        return "[$env] $partInfo\n\n$content"
```

格式化时起点另加一，终点直接显示。这是兼容消费证据，文件保持只读。

#### F91-08 · FileTextWindow.providerLines

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt:101-106`

```kotlin
            if (!window.truncated && window.totalLines == expected - 1 &&
                (content.isEmpty() || content.last() == '\r' || content.last() == '\n')
            ) {
                return bound(window.lines + "", limit)
            }
            return window.lines to (window.truncated || window.totalLines > expected)
```

已约定的尾空行有补齐分支，其他缺行没有落入大于预期的判据。只拒不可解释的短缺。

#### F91-08 · DebuggerFileSystemTools.readFilePart 的总数解析

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:807-811`

```kotlin
            val totalLines = lineCountResult.stdout.trim().toIntOrNull() ?: 0

            // 3. 计算实际的行号范围（行号从1开始）
            val startLine = maxOf(1, startLineParam).coerceIn(1, maxOf(1, totalLines))
            val endLine = FileTextWindow.requestEnd(startLine, endLineParam).coerceAtMost(totalLines)
```

无法解析的非空响应也折成零，须和合法空文件分开处理。

#### F91-09 · applyFileInternal 的摘要计算顺序

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3555-3558`

```kotlin
            val contentSummary = withContext(Dispatchers.Default) { FileToolResponsePolicy.summary(mergedContent, path) }
            ToolProgressBus.update(tool.name, 0.85f, "Writing file...")
            val writeResult =
                writeFile(
```

摘要由合并结果计算，发生在写前，不能替代目标回读。

#### F91-09 · SafFileSystemTools.writeFile 的成功出口

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:989-993`

```kotlin
                output.use { it.write(content.toByteArray(Charsets.UTF_8)) }

                ToolResult(
                    toolName = tool.name,
                    success = true,
```

流写完关闭后即构造成功。1003-1014 返回一般失败，验收须分别注入写入和关闭异常，确认没有二次写入。
