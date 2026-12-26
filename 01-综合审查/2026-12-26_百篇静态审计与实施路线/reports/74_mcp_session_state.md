---
id: "74"
wave: 13
title: "MCP 部署状态、共享连接与工具目录"
category: "扩展生态和工作台协作"
scope: ["apps/android/src/main/java/com/kiyori/data/mcp/", "apps/android/src/main/java/com/kiyori/runtime/tools/mcp/", "apps/android/src/main/java/com/kiyori/feature/extensions/screens/mcp/viewmodel/", "apps/android/src/main/java/com/kiyori/feature/extensions/screens/MCPConfigScreen.kt", "apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt", "apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt", "apps/android/src/main/java/com/kiyori/runtime/tools/system/Terminal.kt", "apps/android/src/main/java/com/kiyori/feature/startup/screens/PluginLoadingScreen.kt", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/", "apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/mcp/", "apps/android/src/test/java/com/kiyori/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20260911-operit-sep", "20260919-operit-compare", "20261211-enterprise", "20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 2
verification_pending_items: 7
---

# 74 MCP 部署状态、共享连接与工具目录

## 1. 审计目标、范围、前置基线与扫描方法

本机 F 盘双 main 已按 [总索引](../00_MASTER_INDEX.md) 核对。completed 仅指静态交付。使用 Git 只读清单、rg 与 PowerShell 文本读取，未执行工程、脚本、测试、构建、Lint、安装、联网或外部服务。只核对宿主既有状态契约。设备时序、真实服务清单、终端内部行为均待实测。没有新增产品功能或更改产品文件。

读双方 AGENTS、产品 CONTEXT（尤其 `CONTEXT.md:136-146`）、报告库索引说明。`docs/doc-src/contracts/extensions_workspace.md:198-228,234-240` 规定配置与工具发布共锁、逐服务就绪、命令最多提交一次、共享连接取消释放和 helper 就绪约束。`docs/doc-src/contracts/ai_execution.md:162-165` 要求沿既有注册表过滤和激活。`docs/doc-src/contracts/product_shell.md:263` 的启动进度由 PluginLoadingState 负责，隐藏界面不取消初始化。

| 已有证据或裁决 | 本篇处理 |
| --- | --- |
| `07-专项问题调查/2026-09-11_Operit九月修复审计/01_september_bugfix_audit.md:56`、`09-技术调研与竞品分析/2026-09-19_上游版本适配对照/02_plus6_delivery.md:20,35-36` | 早期批量注册缺口已有后续实现。当前逐服务发布和禁用再启用的代际保护成立。只核查进入保护前后的分支 |
| `01-综合审查/2026-12-11_企业级产品三轮审计/01_audit_report.md:407`、`04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md:318`、`10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:46,105,200`、`work/20261226-blueprint-b-arch-deadcode/blueprint.md:17,76,168` | 不转录历史输出，不推定旧处置已生效。图 B 的 P0-LOG 仅交 W002，Deployer 和 SharedSession 日志建议留在原范围，检索 A/C/D/E 工作图未见本状态机的同名实施入口 |
| [46](46_synthesis_dedup_and_conflict_resolution.md) G089、G290、G295，[48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 10，[50](50_synthesis_execution_work_orders.md) W002、W039、W015 | F12-01/G089 处理包导入与刷新反馈，F37-04/G290 静态持有检查属 W015 协调，F37-09/G295 的 Deployer 第 314 行路径 Lint 明确排除，50 未给 G295 独立文件写权。17 的阻塞调用清单、24 的结果暂存、34 的词法索引、42 第 6 章的 registry 约束均不复计 |
| [69](69_tool_invocation_ledger.md)、[72](72_toolpkg_registry_reload.md) F72-06 | 69 管调用账本，72 管普通脚本重扫与旧执行器。这里核对 MCP 激活时远端返回的工具集合、配置代际及单次派发，PackageManager 仍由 W039 合并 |

## 2. 现状量化画像与热点分布

在产品根以 `git ls-files` 取下表目录递归 `*.kt` 及列名单文件，行数为 UTF-8 ReadAllLines 的物理行。32 个生产与兼容文件共 10,520 行，18 个测试文件共 1,784 行。对这些文件按 `capturePluginRegistration`、`registerMcpService`、`getCachedTools`、`registerTool`、`activeCalls`、`connect`、`closeSession`、`removeMCPServer` 和 `updateServerStatus` 检索，逐段复核下文两条发布链与两条删除链。另追四个调用端，不计入分母。不宣称逐行覆盖项目分析器、命令生成器、页面布局、协议解析或所有工具消费者。

| 范围 | 文件 / 行 | 热点与已有守卫 |
| --- | ---: | --- |
| `apps/android/src/main/java/com/kiyori/data/mcp/` | 22 / 5919 | Starter 1174、Repository 999、BridgeClient 717、Bridge 662、Deployer 466。启动与复用、缓存与实时目录交叉 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/` | 2 / 737 | Executor 与 Manager 同处一个 716 行文件，连接取得与使用须分别计数 |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/mcp/viewmodel/` 与 `apps/android/src/main/java/com/kiyori/feature/extensions/screens/MCPConfigScreen.kt` | 3 / 2351 | 两个 ViewModel 各自防重，页面另有刷新和改名入口 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/` 及 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/mcp/` | 5 / 1513 | 配置、状态、缓存与兼容包转换仅读取 |
| `apps/android/src/test/java/com/kiyori/data/mcp/`、`apps/android/src/test/java/com/kiyori/runtime/tools/mcp/`、`apps/android/src/test/java/com/kiyori/feature/extensions/Mcp*Test.kt` | 18 / 1784 | rg 按含 `@Test` 的行计 73、25、8，共 106。仅表明已有测试文本 |

四个外部调用点为 `apps/android/src/main/java/com/kiyori/feature/startup/screens/PluginLoadingScreen.kt:864-879,967-1016` 的批启动及成功率，`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:306-309,331-374` 的缺项或失活时激活，`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3471-3474,3626-3628,4079-4118` 的 MCP 包入口，以及 `apps/android/src/main/java/com/kiyori/runtime/tools/system/Terminal.kt:96-121,134-135,230-240` 的终端所有者接口。

## 3. 制度性与根因诊断

### 三种不同的有效期

1. 配置身份。`apps/android/src/main/java/com/kiyori/data/mcp/McpPluginRuntimeIdentity.kt:6-39,43-58` 将连接字段与单调代际一起比较，展示名不参与，指纹不含代际。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:447-479,706-727` 先写盘、推进代际并注销，再发布配置。发现提交重查捕获值。相同配置恢复后旧任务仍无发布权，匹配指纹的旧缓存却可能可读。两者目的不同。
2. 连接取得。`apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:496-506,560-646,655-684,705-715` 按服务串行建连，登记锁不跨 I/O；等待前加一，外层 finally 减一，注销且归零才移除旧 entry。注销后立即重装可沿用原互斥锁，晚到成功或失败都过代际检查。shutdown 留配置，清 client 和失败。计数在取得调用返回时已经释放，不能证明后续清单读取或提交仍属于该登记。
3. 物理传输。`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridge.kt:465-505` 对 spawn 用独立短连接，普通命令共享串行连接，失败锁内清理。`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeConnection.kt:29-68` 校验命令和回包 ID，取消时关闭该 socket。`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt:512-545,705-707` 只发一次工具命令，失联后不重放，disconnect 只清标志。单条回包正确仍无法证明多条命令使用同一配置。

### 从页面到工具再到卸载

`apps/android/src/main/java/com/kiyori/feature/extensions/screens/mcp/viewmodel/MCPDeployViewModel.kt:50-67,78-114,118-125` 先按请求号保护命令草稿，默认重新分析，部署中拒绝重复，进度最多保留 2000 行，取消继续抛出。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/mcp/viewmodel/MCPViewModel.kt:53-74,98-100` 对安装或卸载另行占位。启动器也可自动部署，两个 UI 标志均无法仲裁它。

`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:448-452,509-521,539-558,569-593` 按安装列表分组，先捕获配置、注册服务，再进四个许可的处理区，单服务响应后立即尝试发布。四个许可只包处理段，不能外推为全程最多四个注册。启动发布经过 Repository，运行中激活经 PackageManager，后者另取清单。退出时 `apps/android/src/main/java/com/kiyori/data/mcp/McpRuntimeTools.kt:8-16` 清本机工具和匹配登记，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:539-551` 删除配置和元数据后单独删状态。没有证据把本机注销等同于 helper 立即停止或两个文件共同提交。

## 4. 发现清单（Findings）

| 编号 | 等级 | 证据 | 触发与影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F74-01 | P1 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:519-521,553-558,688-729`、`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:200-220,451-459` | 自动部署改写配置后，仍以旧代发布，服务已响应而目录可能未装入。并发编辑或卸载也可能被旧部署写回覆盖 | 把部署前身份用到部署后，保存没有原值条件 | 高 | R48-02、03、05，保留配置和禁用事实 |
| F74-02 | P1 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:731-755,788-788`、`apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:845-865` | 远程服务改显示名后再次启动，发现可以成功，实际按原 ID 取客户端时却可能找不到该服务 | 桥登记键由文案导出，执行键来自持久 ID | 中 | R48-05，原 ID、协议和历史映射不改 |
| F74-03 | P1 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:616-642,832-863`、`apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:854-865,937-950` | 同配置缓存超期，服务就绪但返回空清单或刷新失败，旧非空工具仍可重新注册 | 新鲜度只控制是否发起发现，发布再读只比指纹 | 中 | R48-03、06，失败不能伪装成成功或清空用户配置 |
| F74-04 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4079-4117`、`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:349-374` | 重新激活后撤下的工具仍可能命中。加载中禁用或删除后也可能写回旧执行器 | 激活仅开头检查登记，末尾逐项追加，绕开配置发布检查和集合替换 | 高 | R48-02、05，复用 MCP 所有者，W039 唯一接线 |
| F74-05 | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:283-304,321-330,402-417,560-586`、`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt:492-516` | 取得客户端后若注销或同名替换，可能从新客户端读参数定义，却在旧客户端按名尝试重连提交 | 两次取连接，提交未持有同代资格 | 高 | R48-03，已提交或不明不重试 |
| F74-06 | P2 | `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:389-402,603-617,625-672`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:679-699` | 卸载后刷新遇到旧活跃记录，可以重建已删除的运行状态 | 直接用返回名写独立状态，未与安装成员及删除顺序核对 | 中 | R48-02、06，不扩大为配置复活 |
| F74-07 | P2 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPSharedSession.kt:30-50,65-75`、`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:75-95,105-139` | 终端会话消失后再次需要启动桥时，旧 ID 仍可交给环境检查和部署 | 双检只判断非空，未复核终端生命周期 | 中 | R48-02、04，终端只用父仓现有接口 |

### 触发顺序和反证

**F74-01**　自动路径须已有可捕获的本地配置、托管目录未就绪，且实际生成的连接配置变化。例如原参数与重新分析结果不同。保存进入 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:517-531` 后替换服务项，触发代际推进。旧回执被正确拒绝，但 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:556-558,581-593,913-929` 按 isResponding 统计，未收到真实发布结果。若没有初始服务配置，身份可能直接为空，不能断言自动部署必达。外部目录、虚拟路径见 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:117-150`，不走这次写回。物理部署在目录校验后若与卸载交错，旧保存能再插入服务项，未证明元数据也恢复。安装和卸载共用的文件锁见 `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:344-386,389-402`，部署保存没有接入。失败或取消不能抹去已经提交的配置。

**F74-02**　`apps/android/src/main/java/com/kiyori/feature/extensions/screens/MCPConfigScreen.kt:987-988,1004-1018,1882-1895` 首次从名称生成 ID，编辑用 copy 保留 ID、更新名称。`apps/android/src/main/java/com/kiyori/data/mcp/McpMetadataEdit.kt:32-47` 允许这种修改。改名前两者通常相同，当前连接也按契约继续有效。差异出现于下次桥登记，启动验证用 actualServiceName，`apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:279-283,476-480,600-604` 则将工具前缀当服务名。若旧键不存在，连接可能失败。若保留旧登记，不能仅凭同名推定其仍归当前实例。本地配置导出按 pluginId 为键，未把该反例扩大至所有本地插件。

**F74-03**　`apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:721-745` 中 hasValidToolCache 要求非空且年龄在零至不足一天，getCachedTools 仅比配置指纹。旧目录有工具 A，过期后 ready 成功，`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt:584-623` 将有效空数组、缺失结果与一般失败均投为 emptyList。Starter 只写非空清单并吞普通缓存错误，Repository 又优先读旧 A。即使旧缓存不存在，空表直接 return 也越过旧工具清理。新非空成功写入、配置指纹已变分别是反证。有效缓存可继续支持既有离线发现，不等价于实时可派发。

**F74-04**　激活前检查后，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/mcp/MCPPackage.kt:41-68` 另建客户端并同步等待连接和清单读取，空列表也能形成包。旧集合 A、B，恢复后仅 B，PackageManager 提示只列 B，处理器中 A 未被这条路径注销。若配置在读取后改变，晚到的逐项注册还可落在原注销之后。此处只确认旧执行器可恢复到名称表；Manager 若无登记，后续执行仍可被拒绝。普通启动在非空成功时经配置锁先清旧项，是可复用的正例。

**F74-05**　取 A 后通过 isActive，再发生同名替换。第二次取得 B，或者已注销时为空，后者仅令 schema 缺失。参数转换后仍调用 A；注销执行的 disconnect 会令 A 进入 connect 分支。`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt:319-364,487-498` 的连接按服务名探测 ready，isActive 只看 active，两者都没有宿主登记代。若桥已无服务，重连会失败。此项判定的是过期调用仍有尝试提交的路径，未证实工具已运行，更不推断实际执行结果。取消和线程中断已有向上传播分支，验收须覆盖真正派发边界。

**F74-06**　`apps/android/src/main/java/com/kiyori/feature/extensions/screens/MCPConfigScreen.kt:172-185` 先同步桥再刷新列表。旧查询先取得活跃快照，删除完成后才处理，缺失状态在 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:773-776` 被判未运行，updateServerStatus 会创建记录。后面的 installedPluginIds 循环只处理停机时间，不能挡住前面写入。也可能在删除后桥仍报告旧记录时发生。过期状态不赋予工具权限，未发现由此恢复配置的证据。

**F74-07**　`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:33-35,132-148,287-293,432-443` 虽声明共享包装函数，实际两条部署分支各自创建会话并在 finally 用 NonCancellable 关闭。桥启动时环境探测和桥部署才真正复用共享 ID，守护会话另建。全主源码未找到对 MCPSharedSession.clearSession 的调用。已有桥可响应时提前返回，旧 ID 不影响这条路径。终端接口已有存活和代际查询，不能仅据缓存 ID 断言内部会挂死，也没有双重关闭或必现泄漏证据。

## 5. 分阶段打磨与重构方案

按完整路径核对 50 第 5 章，再用拟改文件名检索已归档 51–73 第 5 章。MCPStarter 归 W002（50 第 584 行），PackageManager 归 W039（50 第 942 行、72 第 5 章同一写者）。以下只交这两单差量和断言，其他拟改文件无同名持有人。所有兼容层、终端、AIToolHandler、页面和 ViewModel 只作消费端检验。新测试均尚不存在。每个文件只列一个写者。

### 第一阶段　锁定部署与服务身份

- **74-A，部署维护者，F74-01 → V74-01。** 独占 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt`、拟建 `apps/android/src/test/java/com/kiyori/data/mcp/plugins/McpDeploymentLifecycleTest.kt`。在分析前取得服务原值与安装身份，保存段复用 withPluginFilesMutation，重查目标及路径，按 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/McpDeploymentInput.kt:18-26` 选定唯一项，保留既有 cwd 和禁用约束。借用 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:926-945` 的 savePluginConfig(expectedConfig) 执行原值比较，未配置原值用现有空快照。锁内不做终端 I/O。自有保存后记录实际配置与代际，命令前后复核，冲突或身份无法证明时明确中止。已落盘后取消须保留部分完成事实，释放本次会话再传播。回滚撤接线，保留已写原件，禁止拿旧快照覆盖。
- **W002，启动器原持有人，F74-01、02、03、07 → V74-01、02、03、07。** `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt` 仅交差量。先完成部署并核对 74-A 回执，再在桥注册和发现之前冻结当前身份。出现第三方变更即弃本次，禁止发现结束后重抓代际给旧结果背书。远程注册、缓存发送、禁用撤销及发现统一用已验证的稳定服务键。新登记保留原 pluginId，既有活跃别名仅凭原登记事实确认，歧义或冲突显式停止，不能猜名、改持久 ID 或双注册。逐服务处理回传 74-B 的实际发布结果，分别统计无工具、未就绪与失效，禁止只按 isResponding 计成功。共享引用只用 74-D 已核验结果。合并前复核旧日志约束，撤回按调用关系先撤消费端，保留旧单脱敏修正。

### 第二阶段　统一目录发布和派发准入

- **74-B，MCP 仓库维护者，F74-02、03、04、06 → V74-02、03、04、06。** 独占 `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt`、拟建 `apps/android/src/test/java/com/kiyori/data/mcp/McpCatalogPublicationTest.kt`、`apps/android/src/test/java/com/kiyori/data/mcp/McpRuntimeStatusTest.kt`。由现有仓库提供 `publish(id, expected, source, outcome)`，网络读取在锁外，同一服务的并发发现按登记内请求序号拒绝旧完成。只有未过期匹配缓存可走原缓存分支。实时成功包括空集合，先经现有 cacheServerTools 记录，再经 publishPluginRegistration 重查配置与请求顺序，用原注销入口撤差集、替换描述并返回结果。空集合清旧工具，不伪造离线错误，保留合法服务的后续显式发现入口。失败不将过期清单作为新成功，不清历史配置，明确当前未确认。跨挂起点不能把锁内回调改成阻塞等待，无法证明顺序时用每服务单次在途发现合并等待者。回滚先撤 W039 与 W002 接线再撤仓库改动，按原配置重新核验，不复活作废目录。
- **W039，包管理原持有人，F74-04 → V74-04。** `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` 仅交 useMCPServer 差量。捕获宿主登记与配置，复用 74-B 的发现与发布，拿到已发布清单才产生提示。沿用原包转换、权限过滤与激活语义，不能把兼容方法的空结果直接当权威空表，不动 72 的普通脚本重扫。回滚原单撤 MCP 调用点，停止接受未验证结果。
- **74-C，连接与执行维护者，F74-03、04、05 → V74-03、04、05。** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt`、`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt`、拟建 `apps/android/src/test/java/com/kiyori/runtime/tools/mcp/McpSessionLifecycleTest.kt`。保留旧公开方法，内部清单读取分别返回成功列表、失败与取消，缺数组或非法条目不得解释成完整撤回。由 Manager 对一次执行借出 entry、generation、client 和登记修订，沿用连接锁，finally 恰归还一次。状态、schema、派发使用同一实例。重连后用此次清单核对工具仍存在，将变化交 74-B 同代处理，替换导致本次失效则明确拒绝。进入实际提交前在登记锁内校验并标记已准入，I/O 在锁外，不能用已注销客户端自动重连。先撤权则零提交，先准入则保留首个结果或未知，不重放。回滚先停新借用，排空已准入者，再退内部接口，保留原取消及错误语义。

### 第三阶段　收束删除与共享资源

- **74-B 原单续办 F74-06。** 状态同步发出前冻结安装成员及身份，列表返回后仅允许当前同代、明确归属且仍安装的项写入。与本地卸载、远程删除共用既有文件变更互斥段，桥查询在段外。过期列表既不重建状态也不将新登记判停。配置与状态分别报告，删除后状态清理失败仅核对残留，不能重删同名新安装。回滚停同步写者后恢复原投影，不恢复被删除配置。
- **74-D，共享会话维护者，F74-07 → V74-07。** 独占 `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPSharedSession.kt`、拟建 `apps/android/src/test/java/com/kiyori/data/mcp/plugins/McpSharedSessionLifecycleTest.kt`。去掉绕过健康检查的快返，在原 mutex 下按终端、ID、shellGeneration 检查，已消失只摘对应旧引用，已有但未就绪走 ensureSessionReady，失败显式返回。仅在原创建入口建立会话，取消不发布半成品。旧清理以 ID 与代际比较，禁止关闭部署专用或守护会话。回滚先撤 W002 消费差量，停借用、释放能证明自有的资源，不按标题批量关闭。

## 6. 兼容性、风险与红线核对表

| 约束 | 保留和阻断条件 |
| --- | --- |
| R48-01、05 | 自有 APK 0.1.0/1、库 0.1.0，com.kiyori、com.ai.assistance.operit、历史路由、Java/AIDL/JNI、Parcelable、MCP 和 ToolPkg 协议、原工具前缀、市场兼容值及 .operit/config.json 全部保持。需改 compatibility、历史登记键或协议即停 |
| R48-02、03、06 | 原配置、Manager、处理器、终端各持一种事实。保留权限、备份、Room 37、ObjectBox 5.4.2 模型及 UID 备份。不记配置正文、原始请求、凭据或终端标识。未决禁止自动重试、换端点或伪造成功 |
| R48-04、07、08 | reader 不依赖 app。Nightmare 保留原命名空间及执行器，webtoapp:shell 独立，上游和来源锁只读，terminal 只核父仓。离线输入、许可证、README 双语、历史证据不改，本机忽略输入缺失不判缺陷 |
| R48-09、10 | 禁止用真实账号或外部服务验证，不改 CI、选测器和旧批次。后续切换以单写者同批接线为前提，文件冲突、身份不明或跨代写入即停止 |

## 7. 防退化制度与自动化守卫设计

使用原 JVM 测试入口和可控的假命令发送器、假时钟、内存登记与临时目录。以可释放等待点控制顺序，分别停在保存前、发现返回前、提交准入前后、删除完成后，再倒序放行旧任务。每次记录合成序号、操作类型、集合大小、提交次数和释放次数，禁录参数正文。每一例同时取 Manager 登记、处理器键集合、缓存投影、进度终态；单看结果字符串不通过。

保留 `apps/android/src/test/java/com/kiyori/data/mcp/McpPluginRuntimeIdentityTest.kt:34-58` 的恢复同配置和编辑文案对照、`apps/android/src/test/java/com/kiyori/feature/extensions/McpDeploymentCommandLoadingTest.kt:24-54` 的乱序分析、`apps/android/src/test/java/com/kiyori/runtime/tools/mcp/MCPManagerTest.kt:61-250` 的同服务串行及取消、`apps/android/src/test/java/com/kiyori/data/mcp/plugins/MCPBridgeClientTest.kt:62-117,192-225` 的显式下一次重连与单次提交。另静态核对 `apps/android/src/test/java/com/kiyori/data/mcp/plugins/MCPBridgeConnectionTest.kt:63-116,148-187` 的回包及取消文本，本文不启动其套接字夹具。新断言须能检出故意先放行旧任务、跳过折返复核、把失败改为空成功等反例。缺样本、筛选零命中或跳过均保留待验。

## 8. 后续实测与 `verification_pending` 清单

均未执行。以下是后续另获授权、有本机 Android 工具链及离线依赖、在产品根补齐第 5 章拟建类后可用的命令。所有模拟只在本机内存完成，不启动真实插件、终端或桥服务。

| 编号 | 状态 | 关联和前提 | 建议命令 | 样本及通过、失败标准 |
| --- | --- | --- | --- | --- |
| V74-01 | verification_pending | F74-01，74-A、W002 接通假部署 | `./gradlew.bat :app:testDebugUnitTest --tests "*McpDeploymentLifecycleTest" --tests "*McpDeploymentCommandLoadingTest"` | 配置不变、自改、并发禁用、卸载、保存后取消。仅自改确认后使用新代，冲突不覆盖，取消只释放本次，拒绝发布不计成功。旧代成功或重复提交即失败 |
| V74-02 | verification_pending | F74-02，74-B、W002 接入模拟服务表 | `./gradlew.bat :app:testDebugUnitTest --tests "*McpCatalogPublicationTest" --tests "*McpPluginRuntimeIdentityTest"` | 改名、同名展示、历史映射不明和本地原键。显示修改不中断当前连接，下次发现与派发同键，歧义停止。错键、双注册或改 ID 即失败 |
| V74-03 | verification_pending | F74-03，74-B/C、W002 接入假时钟 | `./gradlew.bat :app:testDebugUnitTest --tests "*McpCatalogPublicationTest" --tests "*MCPBridgeClientTest"` | 一天前一毫秒、恰一天、指纹变化、明确空表、缺数组、写盘失败。合法缓存可读，空成功撤旧，失败显式未确认。旧表重新发布或失败当空均失败 |
| V74-04 | verification_pending | F74-04，74-B/C 与 W039 接通包激活 | `./gradlew.bat :app:testDebugUnitTest --tests "*McpCatalogPublicationTest"` | A、B 缩为 B，再减至空，激活期间禁用再启用，后发先回。处理器与新提示一致，旧完成不能写回。残留 A 或旧回执覆盖即失败 |
| V74-05 | verification_pending | F74-05，74-C 在准入前后设置等待点 | `./gradlew.bat :app:testDebugUnitTest --tests "*McpSessionLifecycleTest" --tests "*MCPManagerTest" --tests "*MCPToolExecutorTest"` | 两请求共享连接，第二个取消，读定义时卸载重装，提交后失联与 shutdown。旧代未准入无发送，已准入至多一次，计数归零，新代可显式重连。混代、重放或取消丢失即失败 |
| V74-06 | verification_pending | F74-06，74-B 接入可延迟列表和假状态存储 | `./gradlew.bat :app:testDebugUnitTest --tests "*McpRuntimeStatusTest" --tests "*McpInstallOperationTest"` | 本地及远程删除前后刷新，同名重装、独立状态删除失败。旧回执不建行，不停止新代，部分完成可识别。孤行复生或重删新安装即失败 |
| V74-07 | verification_pending | F74-07，74-D、W002 接入假终端 | `./gradlew.bat :app:testDebugUnitTest --tests "*McpSharedSessionLifecycleTest"` | 健康并发复用、会话消失、同 ID 换代、取消创建、迟到清理。每代至多一个共享引用，不传旧 ID，专用会话独立释放。旧引用复用或误关新代即失败 |

### 可核验源码摘录

#### F74-01 · startAllDeployedPlugins

`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:519-521`

```kotlin
                            val expected = MCPLocalServer.getInstance(context).capturePluginRegistration(pluginId)
                                ?: return@async
                            val serviceName = registerPlugin(pluginId, progressListener)
```

身份在 registerPlugin 之前取得，判据是其间发生部署写回时要核对所用代际。

#### F74-01 · saveMCPConfigToLocalServer

`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:457-459`

```kotlin
            val config = parseMcpDeploymentConfig(pluginId, mcpConfigJson)
            mcpLocalServer.addOrUpdateMCPServer(pluginId, config.command, config.args, config.env, config.disabled, config.autoApprove)
            true
```

这里提交整项配置，参数没有原值条件。应区分本次合法保存和第三方更新。

#### F74-01 · startAllDeployedPlugins 的成功集合

`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:579-582`

```kotlin
                jobs.awaitAll()

                val successfulResults = allVerificationResults.filter { it.isResponding }
                if (successfulResults.isNotEmpty()) {
```

总数依赖响应标志。验证时须让发布被拒绝，核对最终提示是否仍报成功。

#### F74-02 · registerPlugin 的桥键

`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:732-736`

```kotlin
            val serverName =
                pluginInfo.name.replace(" ", "_").lowercase().ifEmpty {
                    pluginId.split("/").last().lowercase()
                }
            var actualServiceName = serverName
```

服务名从展示文案导出。改名后再次登记时须与原 ID 的实际执行入口核对。

#### F74-02 · registerToolsForLoadedPlugins

`apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:861-865`

```kotlin
                val published = mcpLocalServer.publishPluginRegistration(pluginId, registration) {
                    // 覆盖旧工具集，移除服务端已撤回的工具与描述。
                    unregisterMcpRuntimeTools(context, pluginId)
                    mcpManager.registerServer(pluginId, serverConfig)
                    toolsToRegister.forEach { toolInfo ->
```

宿主以 pluginId 登记。成功发现还需验证同一服务可按此键取得。

#### F74-03 · cacheToolsFromService

`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:838-842`

```kotlin
            val client = MCPBridgeClient(context, serviceName)
            val tools = client.getTools()

            if (tools.isNotEmpty()) {
                val cachedTools = tools.map { toolJson ->
```

非空才进入缓存构造。合法空清单与一般失败应有不同的终态。

#### F74-03 · getToolsForPlugin

`apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:939-943`

```kotlin
        val cachedTools = mcpLocalServer.getCachedTools(pluginId)
        if (cachedTools != null && cachedTools.isNotEmpty()) {
            AppLogger.d(TAG, "从缓存为插件 $pluginId 获取了 ${cachedTools.size} 个工具")
            return cachedTools.map {
                UnifiedToolInfo(it.name, it.description, it.inputSchema)
```

重新读取非空历史缓存的分支直接返回，是否仍在有效期应与本次发现结果共同核对。

#### F74-04 · useMCPServer 的加载入口

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4086-4091`

```kotlin
        val serverConfig =
            mcpManager.getRegisteredServers()[serverName]
                ?: return "Cannot get MCP server configuration: $serverName"

        // 创建MCP包
        val mcpLoadResult = MCPPackage.loadFromServer(context, serverConfig)
```

先读取注册配置再发现工具。核验时在读取后改变配置，检查后续是否重验。

#### F74-04 · useMCPServer 的工具登记

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4109-4112`

```kotlin
            aiToolHandler.registerTool(
                name = toolName,
                executor = mcpToolExecutor
            )
```

这里按返回项注册。缺席的旧工具和迟到的旧回复分别用缩表、注销样本核验。

#### F74-05 · getOrCreateClientSuspend 的计数归还

`apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:578-583`

```kotlin
        } finally {
            synchronized(registrationLock) {
                entry.activeCalls--
                // 在途请求归零前保留同服务锁，防止卸载后立即重装产生两条并行连接。
                if (entry.config == null && entry.activeCalls == 0) {
                    servers.remove(serverName, entry)
```

计数保护取得客户端期间的同名登记锁，调用返回后不再覆盖执行器余下操作。

#### F74-05 · getToolInfoSuspend

`apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:404-407`

```kotlin
            val client = mcpManager.getOrCreateClientSuspend(serverName) ?: return null
            val tools = client.getTools()

            return tools.find { it.optString("name") == toolName }
```

按名称重新取得客户端，须验证它与最终调用的实例和代际相同。

#### F74-05 · MCPBridgeClient.callTool

`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt:495-499`

```kotlin
                    // Connect if not connected
                    if (!isConnected.get()) {
                        AppLogger.d(TAG, "尝试重新连接 $serviceName 服务")
                        val connectSuccess = connect()
                        if (!connectSuccess) {
```

本地断开后这里还可以尝试连接。撤销登记的调用应在提交前停止，已提交的命令不能重放。

#### F74-06 · syncBridgeStatus

`apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:648-652`

```kotlin
                                if (isActive && !wasRunning) {
                                    mcpLocalServer.updateServerStatus(
                                        serverId = serviceName,
                                        lastStartTime = now,
                                        errorMessage = ""
```

运行状态按回包中的服务名称写入。只有当前仍归该插件的记录可接受这次刷新。

#### F74-06 · updateServerStatus

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:686-689`

```kotlin
        updateServerStatuses { current ->
            val currentStatus = current.toMutableMap()
            val existingStatus = currentStatus[serverId] ?: ServerStatus(serverId)
            currentStatus[serverId] = existingStatus.copy(
```

状态缺失时会创建默认行。此处仅说明运行记录可以重建，不能据此认定安装恢复。

#### F74-07 · getOrCreateSharedSession

`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPSharedSession.kt:30-32`

```kotlin
    suspend fun getOrCreateSharedSession(context: Context): String? {
        // 快速检查，避免不必要的锁定
        sharedSessionId?.let { return it }
```

非空引用在进入互斥段之前返回，不能单凭 ID 证明终端仍健康。

#### F74-07 · Terminal.isSessionHealthy

`apps/android/src/main/java/com/kiyori/runtime/tools/system/Terminal.kt:236-240`

```kotlin
    fun isSessionHealthy(sessionId: String): Boolean {
        val session = terminalState.value.sessions.find { it.id == sessionId } ?: return false
        return session.initState == SessionInitState.READY &&
            session.sessionWriter != null &&
            session.terminalSession?.process?.isAlive == true
```

宿主已有就绪、写入器和进程存活判据。共享引用可委托该接口，终端子模块保持只读。
