---
id: "72"
wave: 13
title: "工具包发现、注册与热重载"
category: "扩展生态和工作台协作"
scope: ["apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/", "apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/", "apps/android/src/main/java/com/kiyori/runtime/tools/", "apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/", "apps/android/src/main/java/com/kiyori/feature/extensions/", "apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/", "extensions/", "docs/doc-src/contracts/extensions_workspace.md", "docs/TOOLPKG_FORMAT_GUIDE.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 2
verification_pending_items: 9
---

# 72 工具包发现、注册与热重载

[扫描范围](#1-审计目标范围前置基线与扫描方法) · [热点](#2-现状量化画像与热点分布) · [发现](#4-发现清单findings) · [施工](#5-分阶段打磨与重构方案) · [原码](#可核验源码摘录)

最先要补的是卸载前的依赖检查和扫描发布后的执行器失效。现在禁用会拒绝正在被依赖的包，删除却可能先改文件再调用禁用。另一个可直接对照的分支是同一扩展能通过依赖排序，却因启用端找不到宿主虚拟提供方而无法启用。

## 1. 审计目标、范围、前置基线与扫描方法

静态核对同一份制品从发现、注册脚本、子包、依赖、启用到读者和注销的身份。以两库 main 上述 HEAD 为准，产品状态干净，报告库交接目录未跟踪。只读 Git、rg、PowerShell 文本与清单解析，未执行仓库代码。依据 `CONTEXT.md:136-146`、`docs/doc-src/contracts/extensions_workspace.md:7-9,26-31,128-149,184-187`、`docs/TOOLPKG_FORMAT_GUIDE.md:228,328,617-620,1412-1415`。只计注册事实，权限、真实用户安装情况、市场下载和 Hook 执行预算不在统计内。

- [12](12_error_empty_loading_and_permission_ux.md) F12-01/G089 与 F12-05/G093 分别处理导入后刷新反馈和首读失败，见[46](46_synthesis_dedup_and_conflict_resolution.md)及[50](50_synthesis_execution_work_orders.md) W039。本文不重复判定弹窗、首屏或导入成功。即使全程无 UI，以下扫描、启用、卸载和读者交错仍可单独构造。
- [42](42_extensions_js_ts_ecosystem_audit.md) F42-01/G327/W005、F42-05/G331 处理生成目录和产物缓存。本文从宿主已看到的文件起算。第 73 篇接消费端 Hook 排队、预算和回执，第 75 篇接市场身份、下载及安装状态。第 24 篇的目录盘点、第 26 篇的离线资产边界及第 27 篇的序列化兼容沿用。没有借重扫改分发或清库。
- 报告库 `work/20261226-wave0-arch-deadcode-docs/plan.md:1823-1824` 的 4311 行热点与本次相符。`work/20261226-blueprint-b-arch-deadcode/blueprint.md:337` 记录页面旧导入，不授予删除权。沿用[39](39_architecture_boundaries_and_monolith_splitting.md) M23 的单例和缓存边界、F39-08/G309 的来源分类，候选判定按第 5 章合并到一处。遵守[48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 R48-10。
- 使用 `git ls-files` 分别限定 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/*.kt` 和 `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/*.kt`，含后代目录。用 `rg -n` 追踪 `loadAvailablePackages`、`registerToolPkgInto`、`enablePackage`、`deletePackage`、`addToolPkgRuntimeChangeListener`、`registerPackageTools` 的声明及调用。按包名与导入核实目标，排除 Android 系统 PackageManager、`apps/android/src/main/assets/js/AndroidUtils.js:391` 的同名类、阅读器主题包管理器以及各专用 Hook registry。没有把同名方法算成同一调用链。

## 2. 现状量化画像与热点分布

| 范围 | 分母与命中 | 核实结果与边界 |
| --- | --- | --- |
| 宿主实现 | toolpkg 树 18 个 Kotlin 文件，重点追踪其中 6 个及树外通用 PluginRegistry，7 个目标共 5836 行 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:80-146` 为 4311 行，`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageScanPublicationGate.kt:6-23` 所在文件 23 行。两者持请求代与发布入口。其余 12 个按符号追踪，不宣称逐行复核 |
| 装载和注册 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoader.kt:18-69,141-171` 172 行，`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgMainRegistrationScriptParser.kt:26-184` 709 行 | 外部、资产两个入口。独立注册引擎采集 registerToolPkg，主脚本失败整包拒绝，子脚本失败可保留有效兄弟 |
| 依赖与消费 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:41-119,220-268` 270 行，`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt:14-44,87-123` 255 行，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/PluginRegistry.kt:41-83` 96 行 | 3 个虚拟提供方。通用目录显式加入 8 个插件及 3 个原生能力。对 `apps/android/src/main/java` 统计带点号的监听注册，排除 PackageManager 自身转发后 12 文件，逐查提供方与总桥两个实例，其余只确认订阅位置 |
| 清单 | `git ls-files 'extensions/*/manifest.json' 'extensions/*/manifest.hjson'` 共 26 份，均为 JSON | 用 ConvertFrom-Json 展开 toolpkg_id 26 个和 subpackages.id 18 个，合计 44 个键按忽略大小写分组，重复组 0。例 `extensions/office_suite/manifest.json:3,27,39,51,63,75`。不含独立脚本、外部文件和设备活动记录，不能据此断言已安装包冲突 |
| 覆盖面 | 同路径测试树 22 个 Kotlin 文件，重点核 5 个，再查树外 V2 合同 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerHardeningTest.kt:18-57`、`apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerRefreshLifecycleContractTest.kt:10-29`、`apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PackageScanPublicationGateTest.kt:12-76`、`apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrderTest.kt:26-55`、`apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManagerTest.kt:18-115`。覆盖初始化、发布顺序、依赖、引擎身份，未据这些方法推断端到端通过 |

## 3. 制度性与根因诊断

### 发现顺序和名称的三种用途

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:664-678,708-744` 让主线程发起初始化即返回，后台等待同一个 future。初始先取偏好顺序，再扫描、处理内置默认启用、整理资源、发布运行态。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1820-1846` 排除带环境变量、子包及显式禁用项。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1293-1339,1861-1875` 全扫按 assets.list 顺序取资产，外部刷新可复用资产快照，先接托管 active 文件，后接收件目录，按规范路径去重。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/StandalonePackageFiles.kt:14-15` 的外部独立后缀有 js、ts、hjson，另收 toolpkg。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgArtifactStore.kt:139-165` 拒绝重复活动 ID 和缺失制品，未对目录枚举排序。该处的文件次序与压缩包内 manifest 选择优先级、启用后插件排序是三个问题。

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1030-1125,1185-1252` 在临时表合并。外部候选可覆盖资产，撞到资产子包会移除其所属容器和兄弟。相同精确键的后到外部项通常被拒绝，先到者留下。ToolPkg 分支没有消费 prepare 的布尔值，但 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1953-1977` 再查已有键，不能由此推出任意覆盖。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2638,4240-4252` 另对独立安装跨类型替换及多来源删除作限制，不能把主动安装规则直接套到原始目录扫描。依赖图只接收合并后的候选，排序不能恢复先前丢掉的身份。

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2077-2115` 每包独立创建并 finally 销毁注册引擎。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoader.kt:24-65,117-131,157-170` 将归档交给兼容解析器，主脚本进入 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgMainRegistrationScriptParser.kt:33-52,171-184`。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgParser.kt:510-535,573-598,771-785` 表明有声明但全坏的子包和主注册失败都会阻止装载，部分有效子包则可随错误并存。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1148-1159` 同时携带结果和错误。应保留这项差异，避免把一次候选错误升级为全目录清空。

### 发布锁的覆盖范围

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3775-3799` 强刷在入队前 begin，非主线程同步刷新，初次调用还有避免重复扫描的分支。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageScanPublicationGate.kt:9-22` 在 initLock 下比较代际，失效请求不会走发布回调。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1873-1888` 回调写两份扫描缓存、四张索引，再整理解包缓存和运行态。锁约束经过同一门的写者。未登记的删除、没有取锁的旧 Map 读者，以及已经注册进工具处理器的闭包各有单独的生命周期。

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:459-489` 的 notify 在内层 synchronized 块后；从 publish 调入时外层仍持同一个可重入锁。直接启停、改顺序的通知又可以在发布锁外发起。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:437-457,3373-3375,3913-3922` 显示顺序也会触发通知，启用名和子包状态还可分两轮保存。仅按扫描 generation 去重会误丢同一扫描内的合法启停。

### 固定宿主与动态读者

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:446-446` 调用 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/PluginRegistry.kt:54-83`。同 ID 的 register 会更换列表项，installAll 按 installedPluginIds 只安装一次，标记先于 register 回调。没有证据说明动态重扫会靠重装内置插件修复旧状态，也未观察到内置插件安装抛错，不另列事故。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:897-915` 负责订阅。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgAiProviderRegistry.kt:13-33,36-65` 按排序结果和小写 provider ID 生成整张映射，后写同键会覆盖先写项，没有快照代参数。此处只用它验证消费者可观察到的结果，不改 Hook 语义。

## 4. 发现清单（Findings）

本篇 P0 0、P1 6、P2 2。以下为可核对的分支与条件推演，未测现场概率。

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F72-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1189-1239,1953-1988`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:56-82` | 同批重复子包静默覆盖，大小写变体可共用启用匹配，多个外部同名来源先到者随枚举变化 | 候选内、跨候选和依赖键的等价规则分离 | 高 | R48-05，保留原键及来源层级 |
| F72-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:41-48,107-116,194-195`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3188-3199,3236-3252,3334-3339` | 满足版本要求的虚拟依赖可过扫描，手动启用仍报缺失 | 启用另写实体查找逻辑 | 中 | R48-02、05，保护历史提供方 |
| F72-03 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1326-1339,1873-1883,465-471` | 收件目录枚举失败或已启用候选解析暂时失败时，可从偏好中移除启用名 | 当前可运行集合被当作用户意愿 | 高 | R48-03、06，不能借扫描清历史选择 |
| F72-04 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3993-3996,4150-4224` | 有依赖时删除可先改文件或活动记录再忽略禁用拒绝。普通文件删除后旧扫描仍可能写回元数据 | 删除未共用依赖准入和代际失效 | 高 | R48-02、03、07，保留实物归属 |
| F72-05 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:989-1006,1413-1421,3775-3799` | 旧读者保留活表，重扫中可能看到空表或把容器当可执行包 | 写锁内逐表替换，读端无统一视图 | 高 | R48-02，原签名与线程约定不变 |
| F72-06 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1875-1884,3642-3658,3944-3950`、`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:319-341,349-374` | 重扫替换或移除已激活脚本后，旧工具名仍可能命中捕获旧包的执行器 | 扫描未按来源变更撤销投影 | 高 | R48-02、05，不能误撤其他注册或重复执行 |
| F72-07 | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:537-549`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt:105-123` | 首次订阅可能丢变更，任一通知抛错可能中断后续读者 | 快照与登记分离，广播缺少提交后错误边界 | 中 | R48-02、03，不可吞取消 |
| F72-08 | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1262-1269,1365-1382,2115-2129` | 同一内容一次瞬时装载失败后普通强刷可能一直复用失败 | 成功和失败共用内容缓存 | 中 | R48-03、07，不自动重试或绕过拒绝 |

**F72-01**　`docs/TOOLPKG_FORMAT_GUIDE.md:328-328` 要求子包 ID 在容器内唯一。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgParser.kt:530-531,562-578,1525-1525` 把裁剪后 ID 直接作包名，累加两个列表。若两个有效子脚本共用 ID，注册预检只查既有映射，最终容器列表可有两项而索引只剩后一项。若与自身容器同名，子包还会覆盖可用包表中的容器值。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgArtifactScanner.kt:175-175,334-334` 的路径防重与入口收集不能代替包键防重。`apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrderTest.kt:54-55` 构造的是带父前缀的名字与共享短别名，生产解析中二者可相同，`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:144-151` 的歧义保护对已命中完整键者不触发。相同来源层必须先辨明冲突再合并，不用排序替代冲突处理。

**F72-02**　`apps/android/src/test/java/com/kiyori/runtime/tools/javascript/ToolPkgApiV2RuntimeContractTest.kt:69-82,116-124` 用空实体表验证两个宿主依赖可排序。第三个为记忆。`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolPkgRegistration.kt:1304-1306,1320-1322,1335-1337` 也有对应宿主分支。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1904-1916` 校验时走排序器，`apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:1043-1056` 的启用却调用 collectRequiredToolPkgPackages 所在路径。无同名实体时，查子包再查可用名都为空，进入异常转字符串分支，未到保存。若同名实体存在，仍按实体版本裁决，不允许因版本不足转用虚拟项。

**F72-03**　以无资产同名项的已启用外部脚本为例。目录存在但 listFiles 返回 null 时得到空候选，或仅一个脚本读取出错时留下错误，`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1128-1182` 允许其他项继续。关系校验还会反复移除依赖失败的消费者，见 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1918-1943`。接着 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:388-392,459-471,742-742` 把缩减列表写到原偏好，冷启动也可发生。用户未执行禁用，后续恢复文件不能从该列表推回原选择。抛异常而未到 publish 的整扫不属此例。子包状态在 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:799-813` 已提前过滤，不能断言本次也必持久清掉所有子包开关。

**F72-04**　`apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/PackageDetailsDialog.kt:215-225,763-769` 为外部包提供删除并按布尔值通知成功。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3292-3316` 能找到已启用依赖者，但子包删除分支忽略禁用结果直接 true，托管路径先 deactivate，普通文件路径先 delete。后两者即使禁用被拒也可能继续。另设 A 在解析普通文件后暂停，B 在无依赖下删文件并 removeFromCachesAfterDelete，A 再 publish。若没有其他刷新先登记，代号仍可相等，索引复现而文件未复原。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2512-2525,4167-4172` 按错误来源删除和托管卸载均有失效与重扫，不能把这个窗口扩展到所有删除路径。

**F72-05**　`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:129-146` 各映射分别线程安全，getAvailablePackages 两处直接交回同一个对象。读者 A 保存引用，B 完成下一轮后 A 也会看到新内容；B 刚清掉容器索引时 A 若做 filterKeys，容器可混入可执行列表。`apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:126-126` 用该列表，`apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:2032-2035,2046-2049` 先遍历再按现态询问类型。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt:262-279` 也读当前映射。对照 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3825-3833` 清理路径已取锁。主线程首次异步返回的旧结果是有意行为，不能以阻塞等待修复。

**F72-06**　`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3424-3452` 正常激活才注册执行器。`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:64-66,184-212` 按名称存取，命中时额外活动性分支针对 MCP。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolPackage.kt:601-607,634-646` 从构造时的包选脚本，`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolManager.kt:381-396,423-429` 仍传入该脚本。普通刷新走 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:929-972` 的目录整理，不会因此注销旧工具。故考察同名纯脚本内容变化、工具删名和包撤出后的下一次解析。未证明每个上层调用都跳过其他检查或旧脚本必然执行。反例为 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3118-3149,4002-4017` 的调试刷新和显式禁用，另有 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt:229-241` 的 clear 可销毁引擎。普通重扫不等同于这些路径，不能全清后批量重放。

**F72-07**　初次订阅计算 A 后、插入列表前发布 B，B 的遍历没有新订阅者，随后它只收到 A。另一种次序是已入表先收到 B、再被 A 覆写。CopyOnWriteArrayList 能安全遍历，不能串行两次回调。若首个正常通知同步抛错，`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:447-456` 的小组件保护尚未进入，后续监听也未执行。初次注册外层已有错误记录，不覆盖普通广播。风险以交错或抛错为条件，未实测某一桥必然抛错。

**F72-08**　扫描签名含内容摘要、拒绝清单签名和受支持 API 文本。命中前仍先查拒绝清单，命中结果移除了注册耗时观测。若摘要已算完而后续临时读取失败，候选可只有错误，nextCache 仍存入。相同路径内容与策略下再次手动强刷不会重进解析。显式失效、签名变化和进程重建可解除。应区分可缓存的成功与未完成解析，维持一轮至多一次，不对未知副作用主动重放。

## 5. 分阶段打磨与重构方案

按第 50 篇逐路径查 W，再以本节拟改文件名查已归档 51–71 的第 5 章，未发现后者另占本篇拟改文件。以下为拟实施清单。W039 和 W088 各只交一次差量与断言，新增单不写其文件。其余源码、旧图、兼容层与合同均作只读证据。

### 第一阶段　先固定输入身份和依赖判据

- **72-A，候选合并维护者，F72-01、08 → V72-01、08。** 仅拟建 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgCandidateIdentity.kt`、`apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgCandidateIdentityTest.kt`。承接 M23 的候选判定职责，不并列创建另一份排序器。纯函数 `classify(candidates, sourceTier) → accepted, conflicts, reusable`，先核对同一候选的容器与全部有效子包，再核对同层的完整冲突组。比较用裁剪后的小写键，持久键和展示保留原值。对确定的托管、收件、内置层级及合法覆盖维持现行优先级；同层多来源没有唯一依据时整组明确报冲突，不按文件名猜赢家，也不把失败替换静默转为执行旧包。上线前先对历史目录做只读差分，出现此前能用的歧义包则停止该组切换，先评审兼容处置。仅无错误且完成解析的结果允许复用，保留拒绝检查。回退先撤 W039 调用点，再撤纯函数，保留冲突样本。
- **72-B，依赖解析维护者，F72-02、04 → V72-02、04。** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt` 与 `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrderTest.kt`。从 resolve 抽出同一快照的 `resolveReference(requirement)`，返回容器、子包或独立包、虚拟提供方、缺失或歧义。先作原版本范围检查，虚拟项只满足边，不加入偏好、不创建包。用同一图生成启用闭包和反向依赖，保留环、传递失败、独立项用户次序和稳定同分次序。回退同时撤启用接线和新图接口，不保留两份虚拟表。

### 第二阶段　将删除、刷新与工具失效交给原持有人

- **72-C，注册视图维护者，F72-03、05、06 → V72-03、05、06。** 仅拟建 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgRegistrySnapshot.kt`，独占现有 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt`。不可变值只携带已冻结的包、容器、子包、错误、启用投影、来源摘要及修订，不自持全局引用。`read(view)` 完成一次查询的过滤和分类，`diff(old, next)` 输出撤出、脚本或制品变更及失去可运行资格的键。来源不明显式标未完成，禁止猜成删除。先以相同旧样本对照视图，回退先退 facade 读端再退值类型。
- **W039，原包管理持有人，F72-01 至 08 → V72-01 至 09。** `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` 只由该单修改。以下是交给原单的增量，启用与删除决策都消费 72-B；不重写导入弹窗或安装事务。
  1. 扫描输入保留来源和枚举完成状态。收件目录存在而枚举失败时报告本轮无法完成，禁止以空集合发布或据此删缓存。单候选失败仅隔离失败项与依赖闭包，错误同代可见，正常项保留。启用偏好只随明确启停和确认移除更新，临时不可用不取得执行资格，也不擦掉用户意愿。复查冷启默认项和随后保存时同样不得丢未决键。
  2. `prepareDelete(view, id) → blocked 或 target`。在任何删除、停用记录及注销之前检查启用依赖者，受阻沿原布尔接口返回 false。复核来源身份与代次，由同一写者串行提交删除与启停。沿用原门在变更准入和完成时使交错扫描失效，进行中登记的扫描也不可穿透。文件操作在锁外，成功后从同代视图撤出并重扫，子包只处理启用态。区分实物已删后重扫失败和删除本身失败，不重删。若实物身份或提交状态不明，保留历史记录并停止后续清理。
  3. `publish(request)` 内复核当前请求，以旧视图与候选生成差量。登记激活时给闭包绑定所属包身份和修订，更新时先封住旧调用准入，再注销该包仍拥有的工具和状态，按原容器身份摘除旧引擎。不同代同名的新绑定不得被迟到清理撤掉。仅对受影响键失效，未变项继续用原引擎，后续由既有 usePackage 正常激活。不重放已开始的任务。同时提交新的只读视图和通知批次，禁止维护一份可独立改写的镜像。原独立安装、调试、删除写点一并走此出口，保留主线程异步返回和后台同步路径。
  4. 同锁登记监听并取得当前修订，扫描、启停及顺序变更各生成有序提交号，锁外投递给 72-D。聚合提交后通知异常，不能误报为未写入；保留已提交的事实，单独标明同步未完成。接线随 A/B/C/D 逐步落入原单。回滚按通知、读者、写者、判定函数逆序，先停新发布并等旧任务排空，删除或安装已提交时重新核实实物，不能靠恢复旧内存映射假装回滚。
- **W088，原能力接口持有人，仅 F72-05 → V72-05。** `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt` 的诊断枚举交同一视图的包与类型读取断言；如需要接线只由原单替换这对读取，不改结算。回退只撤该读取适配。

### 第三阶段　按修订投递并补齐验证

- **72-D，运行态订阅维护者，F72-06、07 → V72-06、07、09。** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt` 与 `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManagerTest.kt`。监听按身份原子去重，同一监听串行消费首值与后续提交，登记、注销带订阅代，过期批次不得覆盖新值。逐监听隔离普通异常并汇总失败，取消清理后传播，剩余未投递显式标记。锁内只摘除匹配旧身份的上下文，锁外销毁，保持 clear 后可重新获取、destroy 后禁止获取。回退先排空队列、撤 W039 的批次接线，再撤分发变化，保留旧身份释放保护。
- **72-E，回归验证维护者，F72-01 至 08 → V72-01 至 09。** 仅拟建 `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgRegistryLifecycleTest.kt`，独占 `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerRefreshLifecycleContractTest.kt`。以现有 Robolectric 环境、假文件目录与假执行器核对真实管理器入口。若发布方法重命名，原源码结构断言同步指向新出口并保留入队前登记和缓存同锁约束。回退时恢复对应版本的定位，保留行为反例，不能删断言换绿。

## 6. 兼容性、风险与红线核对表

| 约束 | 必须保留 | 停止条件 |
| --- | --- | --- |
| R48-01、04、05 | 自有 APK 0.1.0/1、自有库 0.1.0、com.kiyori、com.ai.assistance.operit、历史路由与稳定 ID、ToolPkg 和 MCP 协议、Java 桥、JNI/AIDL、市场兼容值 | 不改 compatibility、生成资产和来源锁。reader 不反依赖 app，Nightmare 原命名空间和执行器、独立 webtoapp:shell 与只读上游、terminal 父仓引用均冻结 |
| R48-02、03 | 唯一 PackageManager 和现有插件、工具、权限所有者。FORBID/ASK/ALLOW 不变，不重新执行旧调用，不静默换源 | 未决状态不得伪作成功，取消不转业务失败，异常只保留阶段、计数和脱敏类别 |
| R48-06、07 | 历史偏好、原制品和活动记录、备份、恢复日记、ObjectBox 版本及模型 UID 备份，办公和其他离线输入及许可 | 不改存储格式或批量改名。忽略的本机输入缺失不列缺陷，未证实可再生及无租约不删 |
| R48-08 至 10 | 双语 README、署名、历史证据、可信 CI 与单文件写锁 | 不改旧图、报告或验证基线，不以构建代替现场，冲突先交回原工单 |

## 7. 防退化制度与自动化守卫设计

1. 72-A/B 的纯测试枚举同一候选集正序、逆序和每个位置的失败。比较来源层、成功键、冲突组、失败闭包、启用名与加载次序。正例为独立包顺序可调、依赖优先，反例为用大小写变体越过重复检查或把虚拟提供方写入偏好。
2. 72-E 用屏障暂停在解析完成、进入发布、旧绑定摘除、监听首值登记四点。每轮记录修订、模拟来源编号、读者看到的键集合、注销和销毁次数，禁止 sleep 猜时序。先固定旧读者 A，再发布 B，验证 A 不变、B 无悬空子包、失败可追踪且旧调用不能新获准。把拒绝删除、目录不可枚举与真空目录分别计数。
3. 保留 `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PackageScanPublicationGateTest.kt:60-76` 的失效和异常传播合同。源码检查只验证进入发布门及请求登记顺序，不能用字符串存在代替消费者测试。新夹具不依赖网络、真插件账号、真实偏好和用户文件。任一行为反例未运行、缺样本或无法判定，仍记待验。

## 8. 后续实测与 `verification_pending` 清单

全部未执行。共同前提为另行获准验证、产品仓根目录、既有 Android SDK/JDK 和 Gradle 依赖齐备。A、E 新测试类尚不存在，B、D 扩展场景尚未编写。每条命令均须实际选中对应场景，零用例或环境缺失不能通过。

| 编号 | 状态 | 对应与前提 | 建议命令 | 样本及通过、失败判据 |
| --- | --- | --- | --- | --- |
| V72-01 | verification_pending | F72-01，72-A/E 与 W039 接线后 | `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgCandidateIdentityTest" --tests "*ToolPkgRegistryLifecycleTest"` | 44 个清单键、同批重复子包、容器同名、大小写变体、同层双来源换序、合法资产覆盖。正常层级不变、冲突无半写才通过；依枚举换赢家即失败 |
| V72-02 | verification_pending | F72-02，72-B/E 与 W039 接通真实启用 | `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgApiV2RuntimeContractTest" --tests "*ToolPkgLoadOrderTest" --tests "*ToolPkgRegistryLifecycleTest"` | 三种虚拟依赖单独及传递组合、同名实体、版本过高、环。排序与启用一致且不写虚构偏好才通过；版本不符借虚拟项放行或扫描过而启用缺失即失败 |
| V72-03 | verification_pending | F72-03，72-C/E 与 W039，隔离偏好 | `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgRegistryLifecycleTest"` | 收件目录返回 null、真实空目录、单子包失败及全坏、主注册失败、依赖移除后冷启。错误分明、坏项不可运行、有效兄弟保留、未决偏好不丢才通过；失败写成禁用或空成功即失败 |
| V72-04 | verification_pending | F72-04，72-B/E 与 W039，临时制品 | `./gradlew.bat :app:testDebugUnitTest --tests "*PackageScanPublicationGateTest" --tests "*ToolPkgRegistryLifecycleTest"` | 托管、普通文件、子包分别有无消费者。暂停扫描后删除再放行。受阻零改动且 false，无依赖删除后旧代不可复现才通过；先删后拒、假成功或复现即失败 |
| V72-05 | verification_pending | F72-05，72-C/E、W039、W088，双读者屏障 | `./gradlew.bat :app:testDebugUnitTest --tests "*PackageManagerRefreshLifecycleContractTest" --tests "*ToolPkgRegistryLifecycleTest"` | 首读、后台重扫、主线程强刷、旧引用跨两轮。旧视图稳定且本轮包、类型和错误同代才通过；中间空态、容器混入或主线程阻塞即失败 |
| V72-06 | verification_pending | F72-06，72-C/D/E 与 W039，假执行器 | `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgManagerTest" --tests "*ToolPkgRegistryLifecycleTest"` | 激活后同名换内容、删工具、撤包及等内容对照。旧解析不得新执行，新版仅按原激活条件执行，未变引擎不受影响才通过；误撤新版、旧脚本再入或重放即失败 |
| V72-07 | verification_pending | F72-07，72-D/E 与 W039，受控回调 | `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgManagerTest" --tests "*ToolPkgRegistryLifecycleTest"` | 注册间隙发新版、同扫描代改顺序、首监听抛错、取消、注销再订阅。修订号单调递增、普通失败可见且其余可达、取消传播才通过；旧值盖新、漏报或重复登记即失败 |
| V72-08 | verification_pending | F72-08，72-A/E 与 W039，模拟读取计数 | `./gradlew.bat :app:testDebugUnitTest --tests "*ToolPkgCandidateIdentityTest" --tests "*ToolPkgRegistryLifecycleTest"` | 摘要后一次读取失败，内容不变再明确强刷，另测拒绝清单变化和连续成功命中。无后台重放、手动重扫可恢复、有效命中不重复注册才通过；永久失败命中或绕过拒绝即失败 |
| V72-09 | verification_pending | F72-04、06、07，72-D/E 与 W039，既有与拟增测试齐备 | `./gradlew.bat :app:testDebugUnitTest --tests "*PackageManagerHardeningTest" --tests "*ToolPkgManagerTest" --tests "*ToolPkgRegistryLifecycleTest"` | 有活动上下文时连续刷新、禁用、清理、再获取、旧释放晚到。旧引擎仅销毁一次，clear 后可新取，destroy 后拒绝，正常与取消终态可分才通过；泄漏、误销毁或吞取消即失败 |

### 可核验源码摘录

#### F72-01 · ToolPkgArchiveParser.parseToolPkgFromIndexedEntries

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgParser.kt:530-531`

```kotlin
            val normalizedSubpackageId = rawSubpackageId
            val packageName = normalizedSubpackageId
```

解析器直接使用子包 ID，不能假设生产名字总带容器前缀。兼容入口只作证据，判定放在宿主候选合并前。

#### F72-01 · registerToolPkgInto

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1964-1967`

```kotlin
        val duplicateSubpackages =
            loadResult.subpackagePackages
                .map { it.name }
                .filter { availablePackagesTarget.containsKey(it) }
```

过滤条件仅查询此前已写入的目标表。同一候选内两个全新的相同名字均可通过这一步。

#### F72-01 · ToolPkgLoadOrderResolver.resolve

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:74-78`

```kotlin
            .map(String::lowercase)
            .toSet()
        val selectedContainers = containers.filter { container ->
            enabledKeys.contains(container.packageName.lowercase()) ||
                container.subpackages.any { subpackage ->
```

启用集合和容器名都按小写匹配。若合并层允许两个仅大小写不同的容器，单个启用名可能同时选中它们。

#### F72-02 · resolveReference

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:113-116`

```kotlin
            virtualHostProviders[normalized.lowercase()]?.let { provider ->
                return provider
            }
            return null
```

实体查找结束后，排序器仍能识别宿主提供方。虚拟项也须满足现行版本范围。

#### F72-02 · collectRequiredToolPkgPackages

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3237-3242`

```kotlin
            container.requires.forEach { requirement ->
                val resolvedName =
                    resolveToolPkgDependencyPackageName(requirement.id)
                        ?: throw IllegalArgumentException(
                            "ToolPkg '${container.packageName}' requires ${formatToolPkgRequirement(requirement)}, but that package is not available."
                        )
```

启用阶段查不到实体便报缺失。以无同名实体的既有虚拟依赖对照扫描结果。

#### F72-03 · scanExternalPackages

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1326-1330`

```kotlin
        val inboxFiles =
            if (externalPackagesDir.exists()) {
                (externalPackagesDir.listFiles() ?: emptyArray()).filter { file ->
                    file.isFile && (isStandalonePackageFileName(file.name) || file.name.endsWith(TOOLPKG_EXTENSION, ignoreCase = true))
                }
```

这里将目录枚举失败的 null 当空数组。目录确实没有文件和无法列目录需要分开验证。

#### F72-03 · refreshToolPkgRuntimeState

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:467-471`

```kotlin
            val cleanedEnabledPackageNames =
                normalizedEnabledPackageNames.filter { packageName -> availablePackages.containsKey(packageName) }
            if (persistIfChanged && cleanedEnabledPackageNames != normalizedEnabledPackageNames) {
                persistEnabledPackageNamesToPrefs(cleanedEnabledPackageNames)
            }
```

启用名按可用表删减并可写回。扫描暂不可用时，执行资格与原选择应分开判断。

#### F72-04 · deletePackage 托管分支

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4167-4171`

```kotlin
            toolPkgArtifactStore.deactivate(normalizedPackageName)
            disablePackage(normalizedPackageName)
            destroyToolPkgExecutionEngines(normalizedPackageName)
            invalidateExternalPackageScanCache()
            loadAvailablePackages(refreshExternalOnly = true)
```

托管分支先撤活动记录才调用禁用。失效和重扫已存在，仍要把依赖准入放在撤记录之前。

#### F72-04 · deletePackage

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4190-4195`

```kotlin
        val fileDeleted = packageFile.delete()

        if (fileDeleted) {
            AppLogger.d(TAG, "Successfully deleted package file: ${packageFile.absolutePath}")
            disablePackage(normalizedPackageName)
            removeFromCachesAfterDelete(normalizedPackageName)
```

普通路径先删文件再处理禁用与缓存。结合第 4204–4224 行检查旧扫描是否被撤销。

#### F72-05 · applyPackageScanSnapshot

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:994-998`

```kotlin
            availablePackages.clear()
            availablePackages.putAll(snapshot.availablePackages.filterKeys { !isRetiredPackageName(it) })

            toolPkgContainers.clear()
            toolPkgContainers.putAll(snapshot.toolPkgContainers.filterKeys { !isRetiredPackageName(it) })
```

这两张表在写锁内各自清空再填入。未取同一视图的读者仍有机会读到跨代类型。

#### F72-05 · getAvailablePackages

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3797-3799`

```kotlin
        }
        return availablePackages
    }
```

这里返回管理器直接持有的映射。验收应跨重扫保留旧引用并比较其键和值。

#### F72-06 · registerPackageTools

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3653-3657`

```kotlin
        executableTools.forEach { packageTool ->
            val toolName = "${toolPackage.name}:${packageTool.name}"
            aiToolHandler.registerTool(toolName) { tool ->
                packageToolExecutor.invoke(tool)
            }
```

执行器闭包保留注册时的包对象。工具名相同而内容改变时，必须核对新调用实际拿到哪一代。

#### F72-06 · PackageToolExecutor.invoke

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolPackage.kt:634-636`

```kotlin
         // Find the tool in the package
         val packageTool = toolPackage.tools.find { it.name == toolName }
             ?: return ToolResult(
```

此处在构造时持有的工具包内选择工具。兼容代码不改，由注册所有者使旧绑定失效。

#### F72-07 · addToolPkgRuntimeChangeListener

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt:109-112`

```kotlin
        if (!runtimeChangeListeners.contains(listener)) {
            runtimeChangeListeners.add(listener)
        }
        listener.onToolPkgRuntimeChanged(activeContainers)
```

首值已由调用者算好。登记前后若有新提交，首次回调不能用旧值覆盖新状态。

#### F72-07 · notifyToolPkgRuntimeChangeListeners

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt:119-122`

```kotlin
    fun notifyToolPkgRuntimeChangeListeners(activeContainers: List<ToolPkgContainerRuntime>) {
        runtimeChangeListeners.forEach { listener ->
            listener.onToolPkgRuntimeChanged(activeContainers)
        }
```

本层逐个直接调用监听。应检查一个普通异常是否阻断下一位，并单独处理取消。

#### F72-08 · scanExternalPackages

`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1366-1371`

```kotlin
                val cachedResult =
                    previousCache[file.absolutePath]
                        ?.takeIf { entry -> entry.signature == signature }
                        ?.result
                val result = cachedResult ?: parsePackageCandidate("external", candidate)
                nextCache[file.absolutePath] =
```

命中只看路径与签名，解析返回后即进入下轮缓存写入。验证先失败后同内容手动刷新能否重新解析。
