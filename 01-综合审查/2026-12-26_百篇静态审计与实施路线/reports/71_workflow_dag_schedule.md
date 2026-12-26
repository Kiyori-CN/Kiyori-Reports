---
id: "71"
wave: 13
title: "工作流依赖、失败传播与定时触发"
category: "扩展生态和工作台协作"
scope: ["apps/android/src/main/java/com/kiyori/runtime/workflows/", "apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt", "apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/workflow/", "apps/android/src/main/java/com/kiyori/runtime/tools/condition/", "apps/android/src/main/java/com/kiyori/feature/workflows/", "apps/android/src/compatibility/java/com/ai/assistance/operit/core/workflow/", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/", "apps/android/src/test/", "apps/android/src/androidTest/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261211-enterprise", "20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 7
  p2: 1
verification_pending_items: 9
---

# 71 工作流依赖、失败传播与定时触发

[热点](#2-现状量化画像与热点分布) · [有向图](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [原码](#可核验源码摘录)

最先验证双入口汇合。即使只点了手动运行，另一定时入口下的工具也可能入队。第二个独立窗口在仓储，同一工作流的两个调用可以分别看到空闲，再分别登记。两者都能改变工具调用次数，前者用单次执行图验证，后者用两个任务的受控交错验证。

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 见篇首。只读核对 Git 跟踪路径、UTF-8 原行与调用关系，未执行脚本、构建、测试、设备操作或联网。静态 completed 仅表示取证完成。以 `git ls-files "apps/android/src/main/java/com/kiyori/runtime/workflows/*.kt"` 确认三文件，再用 `rg -n -e WorkflowExecutor -e WorkflowScheduler -e WorkflowRepository -e WorkflowLifecyclePlugin -e ConditionEvaluator -e WorkflowWorker apps/android/src` 分离生产入口、兼容类与测试。按函数顺序回溯谁选触发点、谁放行工具、谁发布运行状态和下次计划。

- 契约以 `docs/doc-src/package-dev/workflow.md:68-88,139-141` 的连接条件与手动触发、`docs/doc-src/contracts/extensions_workspace.md:56-60` 的读取代际、`docs/doc-src/contracts/product_shell.md:259` 的 WorkManager 边界为准。`docs/doc-src/feature-protocol/workflow_intent_trigger.md:12-13` 用于核对委托入口。保留现有授权、工具执行与取消所有者，不以目标架构替代真实调用。
- 正式批次 `20261211-enterprise` 的 F06、R2-19 及该批 index.md 第 175、204 行记录广播授权与去重整改。`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:697-705,742-768` 先取已授权匹配再执行外部限流和按主体等维度去重。不能用此旧案推定进程内所有触发已经互斥，也不重开广播问题。
- `work/20261226-wave0-arch-deadcode-docs/plan.md:2083,2760,2791` 的大文件、解析与日志定位，以及 B 图 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:168,197` 和正式 `10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:200,229`涉及 Intent 名称及 action。本篇另查节点结果到运行 JSON 的路径。检索 A–E 图上述类名，其他图无该组直接符号命中。
- [46 去重表](46_synthesis_dedup_and_conflict_resolution.md) G147/F19-05 的编辑草稿、G262/F34-01 的四种日期格式、保存与受理分离均归 W036。G286/F36-08 的操作行可读性和 G189/F24-05 的通用日志轮转不计入。03 的 WorkManager 初始化、17 的 runBlocking、24 的文件清单分别是上下文证据。按 [48 的硬约束](48_synthesis_redlines_and_compatibility_audit.md) R48-02、R48-06 与 [50 的写集](50_synthesis_execution_work_orders.md) 合并，具体用途纠正见第 5 章。

## 2. 现状量化画像与热点分布

六个指定文件 6/6 共 3,125 行，另读兼容 Worker 54 行，合计 3,179 行。以 Get-Content 的行数计，含空行与注释。表中单文件用完整路径定位，下文同名符号均指此表版本。

| 文件及行段 | 行数 | 覆盖点 |
| --- | ---: | --- |
| `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:405-495,504-657,676-964,1046-1273` | 1274 | 入口、引用、环、队列、条件、工具和回执 |
| `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:65-115,146-164,236-345,356-605,615-866` | 867 | 运行表、配置与历史文件、调度和事件 |
| `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:54-82,87-264,270-320,331-453` | 455 | 三类计划、四个入队点、取消与预览 |
| `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt:25-53` | 56 | 异步枚举启用项并按 ID 重读 |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/workflow/WorkflowLifecyclePlugin.kt:18-45,50-55` | 56 | 创建时复位、首次 Activity 启动触发 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/condition/ConditionEvaluator.kt:8-22,282-337` | 417 | 工具包能力表达式，与工作流边分开 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/workflow/WorkflowWorker.kt:15-50` | 54 | WorkManager 输入、调用、结果映射，仅取证 |

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/Workflow.kt:11-35,55-166,183-188` 列出 5 类节点、6 种触发来源、3 个持久执行状态。`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:42-47` 的节点态另有 Skipped。`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3667-3670` 对工具包状态调用 ConditionEvaluator，执行器 838–875 行自行判边，1070–1075 行自行比较两侧。不可把包条件测试算作图测试。

在 `apps/android/src/test` 和 `apps/android/src/androidTest` 对上述六个检索词按命中文件去重，共 10 个。7 个 ConditionEvaluator 测试、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/CancellableHttpAndToolsTest.kt:386-411` 的列表取消与失败、`apps/android/src/test/java/com/kiyori/data/repository/WorkflowRepositoryListTest.kt:16-17` 的目录失败恢复，以及 `apps/android/src/androidTest/java/com/kiyori/runtime/workflows/WorkflowExecutorAndroidTest.kt:22-68,71-127` 的 2 个设备用例。后者覆盖失败不阻断独立分支、错误边运行和成功边跳过，第二例未断言总结果。此分母不含间接调用或纯状态测试，例如 `apps/android/src/test/java/com/kiyori/feature/workflows/viewmodel/WorkflowReadStateTest.kt:9-22`。未测后台限制、实际时延、进程死亡、文件故障和真实工具副作用。

## 3. 制度性与根因诊断

### 入口与执行顺序

1. `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:181-183` 经 `apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt:1210-1221,1248-1260` 手动执行或取消。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWorkflowTools.kt:906-920` 也可无指定节点触发。`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:546-585` 无 ID 仅选全部 manual，指定 ID 则查一个触发节点，无匹配失败。定时 Worker 的 triggerNodeId 可空，四处当前构建器均填充，不能把历史缺值当常规路径。
2. `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/PluginRegistry.kt:72` 注册插件，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/workflow/WorkflowLifecyclePlugin.kt:24-39` 在首次 ACTIVITY_START 转交冷启动。`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:790-803` 对每个启用流中的每个 app_open 匹配分别 launch。另有 Tasker 632–633、Intent 767–768、语音 859–860 行。插件的进程标志不隔离手动和定时入口，未假定生命周期回调必并发。
3. `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:448-494,676-743` 将执行参数、条件两侧、提取源和附加引用与显式边合图，相同源目标只计一次入度。DFS 检查全图，非活动分支的多节点环也会被拒。自边在 addEdge 被丢弃，不能声称 DFS 覆盖自环。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWorkflowTools.kt:805,1184,1221-1228` 对部分写入口已过滤自边和无效节点。历史文件由 `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:132-136` 解码，不能一概推定来自这些入口。
4. `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:769-802,879-940` 排除触发节点重算入度。图可分叉，单次运行按队列逐个调用挂起函数，无同图并发执行证明。跳过与失败都会释放后继，多个前驱完成后显式边按 any 放行。`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:1093-1106` 的 AND/OR 只聚合能转换的成功输入，跳过、失败和尚未形成布尔值的输入不会自动变成 false。不得把拓扑等待等价成全前驱成功。

### 四张最小图与逐步判定

```text
甲   M(manual) → A → J ← B ← S(schedule)
乙   M → C(false) ─true→ X ──引用──→ Y     M ──成功──→ Y
丙   M → F(失败) ─on_success→ P
         F ─on_error→ H                    M → Q
丁   M → U(提取文本) → Z
```

- 甲只启动 M。正向集为 M、A、J，反查 J 又纳入 B、S。B 的触发前驱不计入度，过滤未启动 S 后无入边，走 true，若 B 是工具即进入执行。J 的 OR 汇合并不授权 B。单入口全选时没有这条未启动边。应保留可独立求值的历史引用源，禁止从另一触发分支借用工具。
- 乙的 X 是 Skipped，Y 的显式 M 边为真，引用只确保顺序。`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:164-170,966-987,1211-1229` 把跳过原因送入 Y 的参数，失败引用则抛错。丁令 U 输出恰好等于 `apps/android/src/main/res/values/strings.xml:4982` 的“跳过”，即使是 Success，144–145 行也会截断 Z。切换 `apps/android/src/main/res/values-en/strings.xml:4645` 后哨兵变为 Skip。两例共同表明状态和展示文本混用。
- 丙中 F 失败，P 跳过，H 满足错误边，Q 仍运行。`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:838-875,920-963` 对空条件的 Condition/Logic 默认要求 true，对一般空条件要求成功，支持三种错误和三种成功别名。无法解析的布尔文本按 false 比较，无效正则按未命中。若 H 成功且无其他未处理失败，总结果成功。去掉 H 或 H 再失败且无人处理，总结果失败。验收保留这一规则，不按“失败即停止”的邻近注释改写。

### 运行身份、取消和排程

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:510-535,1214-1229` 每次生成 runId，构造工具时传名称与参数。`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:379-431` 仍有拦截、参数验证和实际 invoke。runId 在这里标识执行记录，无法据此证明下游按同一次副作用去重。`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:386-405,437-463` 取消请求返回时还没有等待清理完成。执行器在队列和调用前检查取消，647–649、1259–1260 行重新抛出。同步工具已收下的操作不能据取消推断已撤销，未知结果不补发。

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:597-601` 启动调度初始化，与 app_open 是两条链。`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:54-76,278-295` 只选第一个 schedule，唯一名称以 workflowId 构造，查询识别 ENQUEUED、RUNNING。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/workflow/WorkflowWorker.kt:26-50` 委托仓储，普通结果映射 success 或 failure，宽捕获也返回 failure，没有 Result.retry 调用。周期下一轮、系统停止后重派、启动时替换以及用户再次触发要分开取证。旧 Worker 参数不含计划修订，不能证明可跨重启恰好执行一次。

| 路径 | 初次与再次安排 | 可复核的边界 |
| --- | --- | --- |
| interval | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:87-123,446-449` 按整分钟且最小 15 分钟，未设初始延迟，预览却按 now 加原始毫秒数 | 预览不能证明首次受理时刻。repeat=false 会被拒 |
| specific_time | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:129-171,300-320` 默认区域解析后按目标 epoch 求延迟，过去时间拒绝 | 时区、完整消费和旧计划保护归 T34-01。冷启动可能在新默认时区重新解释本地字符串 |
| cron | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:179-237,331-375,383-425` 仅日时分、每 N 小时、每 N 分钟，日历取默认区，日重复使用固定 24 小时 | 步进相对当前时间，夏令时切换后固定间隔与本地墙钟可能分离。未见本类监听时区变化，不能断言系统实际交付时刻 |

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（path:line） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F71-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:426-445,769-798,818-831` | 甲图未选的定时分支 B 也可调用工具 | 逆向依赖闭包同时充当执行许可，删去唯一触发边又将空集放行 | 高 | 需保留历史引用、触发身份和独立分支 |
| F71-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:144-170,831-836,885-887,1211-1229` | 乙图的跳过原因可被当作参数，丁图成功文本可被判跳过 | 节点状态与本地化文案相互转换 | 中 | 不改持久格式和既有错误处理 |
| F71-03 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:76-115,424-429,451-463,790-803` | 两个入口同查空闲后可双登记。取消后清理未结束又可开始下一次 | 检查与占用分锁，清理以 isActive 代替实际离场 | 高 | 单一仓储，未知副作用禁止自动重发 |
| F71-04 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:288-308,321-342,475-485,503-524` | 状态线程读取旧配置后若发生禁用或删除，整份写回可覆盖新值或重建已删文件 | 定义与统计共用文件，读改写缺共同串行边界 | 高 | 原路径、旧 JSON、用户禁用和删除意图 |
| F71-05 | P1 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:103-105,1231-1252`、`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:146-158,364-366,440-441` | 成功正文或失败文本可进运行 JSON，默认回调还会把完整状态交日志 | 执行数据直接进入两条诊断路径 | 中 | 保密与历史记录可读性 |
| F71-06 | P1 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt:97-108,455-462`、`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:201-237,331-375` | 两个星期预设无可接受分支。短间隔重复 cron 可能仅安排一次仍报成功 | 表单、预览、入队缺共同的可执行计划 | 中 | 仅现有子集，不扩充语法或自动替换 |
| F71-07 | P1 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt:28-43`、`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:116-120,164-168,221-225,260-264` | 已有等价请求在启动时再次走 REPLACE，运行中工作可能被中断，步进计划可能反复后移 | 没有把计划身份与在途请求对账 | 高 | Worker、唯一工作名与原输入键冻结 |
| F71-08 | P2 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:515-535,647-649`、`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:213-226,440-456` | 取消可留下 FAILED 与上一次成功详情并存，取消本次未形成对应记录 | 常规返回和取消使用不同结算路径 | 中 | 保留三态和旧历史，不伪造计数 |

本篇独立计 P0 0、P1 7、P2 1。以上为控制流与条件性交错。未观察到实际重复调用、隐私外发或用户库损失。以下反证限制修复范围。

- F71-03/04。并发容器和 synchronized 能保护单次表操作，不能连起两次临界区。A、B 分别通过第 424 行后才执行第 429 行即有两个 Job。旧任务取消后 isActive 先变 false，NonCancellable 的写回仍可能在途。即使完全解决重复运行，配置线程也能在统计读取和写入之间完成禁用，故两条独立验收。
- F71-05/08。`apps/android/src/main/res/values/strings.xml:5005` 的成功模板包含结果占位符，`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:127-140,517-527` 原样收集。30 份上限只控数量，通用日志的下游脱敏无法更改已独立构造的记录。取消路径会重抛，最新记录按文件修改时间选取。`apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt:1238-1244` 会刷新详情，不能据此断言界面必错标已有历史。
- F71-06/07。10 个预设中 4 个每日、2 个小时步进、2 个分钟步进匹配解析条件，另 2 个星期字段分别为 1、1-5，均非星号。手填 `*/5 * * * *` 且重复时，间隔低于 15 分钟，走一次性分支，Worker 无续排。若 `*/30 * * * *` 于 09:07 和 09:17 分别启动重算，基于当前分钟的候选依次是 09:37 和 09:47。只有发生替换才会改变已有请求。唯一工作名限制并存，不保留被替换任务进度。此处只计周期语义与等价重排差量。

## 5. 分阶段打磨与重构方案

### 文件归属及纠正

先查 50 第 186、362、444、914–919、1573 行，再按下表拟改文件名检索 51–70 各篇第 5 章，未命中其他持有人。W036 依赖 W003，原六路径不拆。50 第 914、915、917、918 行的“受信准备及后继门禁接线”四处用途误标，按原卡作以下限定，归属不变，纠正不计产品发现。

| 50 行 | W036 保留文件 | 原卡限定用途 |
| --- | --- | --- |
| 914 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt` | 调度日期、时区及受理判定 |
| 915 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt` | 日期配置的展示、编辑和往返 |
| 916 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt` | 保存、排程和原调用点，原说明无此误标 |
| 917 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt` | 节点编辑身份及恢复入口 |
| 918 | `apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt` | 编辑修订、未提交状态与恢复 |
| 919 | `apps/android/src/test/java/com/kiyori/feature/workflows/NodeEditRestorationTest.kt` | 原拟建恢复反例与断言 |

[F34-01、T34-01、V34-01](34_null_safety_exceptions_and_date_locale_audit.md) 与 [F19-05、19-F、V19-06](19_process_death_and_state_restoration.md) 继续有效，草稿实现不在本题。受信准备及后继 CI 接线归 50 第 141、495 行 W001/G345。下列增量只交原写手合并，W036 先做严格解析和受理分离，再按表内顺序审运行期差量。不能据本篇扩写原卡或把新测试计入原六文件。

### 三阶段、互斥写集与撤回

| 阶段与唯一负责人 | 完整写集或交接对象 | 关联与做法 | 撤回边界 |
| --- | --- | --- | --- |
| 一，71-A 执行器测试维护者 | 现有 `apps/android/src/androidTest/java/com/kiyori/runtime/workflows/WorkflowExecutorAndroidTest.kt` | F71-01/02/05/08 → V71-01/02/03/06/09。保留原两例，加入甲乙丙丁、回执截获和取消屏障，用合成节点及计数替身 | 单独撤新增用例，保持缺口未验 |
| 一，71-B 仓储测试维护者 | 拟增 `apps/android/src/test/java/com/kiyori/data/repository/WorkflowRunAdmissionTest.kt`、`apps/android/src/test/java/com/kiyori/data/repository/WorkflowRunRecordTest.kt` | F71-03/04/05/08 → V71-04/05/06/09。Robolectric 下隔离目录、两个仓储实例、控制读写挂起点与记录解码 | 撤测试替身，保留失败证据，不触用户目录 |
| 一，71-C 调度测试维护者 | 拟增 `apps/android/src/test/java/com/kiyori/runtime/workflows/WorkflowPlanReconciliationTest.kt` | F71-06/07 → V71-07/08。固定时钟与时区，记录请求名、类型、计划身份和替换次数 | 撤夹具，不批量重排 |
| 二，71-D 执行器维护者 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt` | F71-01/02/05/08 → V71-01/02/03/06/09。先划分活动图并保留引用依赖，再隔离诊断与业务结果，补内部取消回执 | 分别撤图判定和回执接线，暂停歧义图，禁止恢复正文日志 |
| 二至三，W036 原维护者，唯一接收方 | 仅上表 916 → 914 → 915，916 负责最终接入，逐次串行，917–919 不增写 | F71-03/04/05/08 → V71-04/05/06/09。先占用、文件串行与终态，再并入 F71-06/07 → V71-07/08 的周期校验和对账断言 | 先停歧义触发，排空旧运行，再逆序撤接入。保留原有效计划与已验证同代数据，不重播 |
| 三，71-E 启动维护者 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt` | F71-07 → V71-08。仅在 W036 的统一对账入口可用后接入，按确认结果计数，取消向上传递 | 撤新调用时停止无条件替换，保留 WorkManager 已受理项 |

### 合并接口和顺序

1. 71-D 在原执行器内先计算被选触发点的显式可达集。分开存储控制边与数据依赖，允许独立的无控制入口引用源，禁止把仅受未选入口控制的节点提升成根。若历史图只靠引用连接，先按来源及触发祖先验证，无法说明来源的有副作用节点不执行并返回可诊断原因。保留显式边 any 和错误处理，队列耗尽后核对所有应处理节点均有终态。将 `resolve(ref)` 限为成功值可用、跳过则消费者跳过、失败或缺失显式失败。成功返回的空字符串仍是合法值。状态只由类型判定。
2. W036 在现有 companion 运行表实现 `tryRegister(id, job, runId)`，检查、占用与发布同锁完成，锁外做 IO。取消后仍占用到 finally，按同一 Job 与 runId 移除。runId 由本次入口一次生成并传执行器，保留现有调用默认值。调用前校验在场身份和启用状态，返回后校验本代再发回调。同步工具若已开始，只记录提交状态未知，禁止据取消发起重试。
3. W036 让同 ID 的配置、启停、删除、状态和统计经同一进程内串行入口。锁内重读现存文件并校验同代，统计只合并统计字段，配置编辑不倒灌旧计数。删除使旧占用失效，重建同 ID 也不复用它。原目录同卷暂存、回读校验后原子替换，失败保留旧文件并上报。调度调用和执行工具在锁外，避免 runBlocking 重入。跨进程与崩溃一致性须独立验，进程锁无法证明。
4. 71-D 记录仅含受控事件类别、阶段和必要关联信息，不传工具返回、异常原文、标题或参数。W036 同步约束默认状态回调和写盘，旧记录只兼容读取。正常返回与取消共用一次结算，取消在有界清理中按原三态写 FAILED 并以现有 message 区分取消，维持既有取消不累加次数的口径，重抛取消。若已发布结果再收到取消，不二次结算。记录写入失败显示缺失，不能重跑工具补记录。
5. W036 让表单、预览、重排调用同一个计划校验函数，返回禁用、拒绝或可受理计划。只接受已有语法且符合调度下限的组合，拒绝不支持的星期、越界值及会降为单次的重复请求。先验证后改变原计划。相同计划已有在途工作时保留，已确认变更才按唯一名称替换并等待 Operation。可用非敏感规范化计划标记随现有请求 tag 记录，保留原名、原 tag 和输入键。旧请求无标记或查询失败时保留原请求并报告未确认，切勿按缺失重投。单次已完成、停止、未知提交分别判定，禁用和删除仍走显式撤销。若需要改兼容 Worker 才能证明旧请求身份，停该分支另审。

## 6. 兼容性、风险与红线核对表

| 约束 | 核对与停线条件 |
| --- | --- |
| 运行与存储 | 保留 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/WorkflowExecutionLog.kt:14-33` 的 runId、工作流及触发身份、时间、结果和结构。原 JSON、`__type`、路径、导入协议不变，历史记录不改写。无法读回或副作用未知即停，禁止删库、静默重建或猜测重发 |
| 时间和入口 | 保留历史四种日期、WorkManager、既有唯一名称与兼容 Worker 类，不加精确闹钟权限或新触发器。覆盖升级、时区切换和夏令时分别验，不宣称准点 |
| 身份与权限 | 固定 0.1.0/1、com.kiyori、原 Gradle namespace、兼容类、路由、AIDL/JNI、协议和已有授权流程。仅在原持有者内修复，不复制调度数据库或借插件扩大授权 |
| 其他隔离 | 不碰 ObjectBox 版本及 UID 双件、reader 依赖方向、Nightmare 原执行器与命名空间、WebToApp 上游及来源锁、独立 shell。terminal 只核父仓，离线能力、许可、双语 README 与历史证据保留，本机忽略输入缺失不立案 |

## 7. 防退化制度与自动化守卫设计

- 图判定采用手写期望轨迹，与生产遍历独立。对甲交换节点和边顺序、对乙替换语言、对丙变更错误别名，核对运行节点集合、终态与工具调用次数。错边放行、重复执行、用展示文案控制执行均失败。对引用环、重复边、缺端点再验不向工具提交歧义输入。
- 并发夹具用屏障控制先后，不靠延迟碰撞。断言同 ID 最大在途数为 1、不同 ID 可独立推进、迟到清理零覆盖。用合成标记分别扫描执行记录与日志替身，业务结果必须仍可供后续引用。故障后只检验副本和计数，不对真实服务发请求。
- 排程夹具独立列十个预设预期，模拟 Operation 拒绝、查询失败与已有 RUNNING。预览与受理分别断言，记录计划变更次数和原请求身份，设备时延单列。测试分派由 W003 汇入现有入口，CI 接线归 W001。命令零匹配、过滤错误或缺现场一律不算通过。

## 8. 后续实测与 `verification_pending` 清单

共 9 项，均未运行。执行前需独立授权、匹配的 Android 工具链、固定输入及可用依赖。根目录串行执行。A 需隔离设备和合成工作流，U 需对应新增单测落地，D 另需可恢复的隔离设备与受控时钟。除 V71-01 首次基线的原两例外，以下指定增量用例均尚不存在。均禁止真实外部副作用。

| 编号 | 状态 | 对应与前提、建议命令 | 样本与通过、失败判据 |
| --- | --- | --- | --- |
| V71-01 | verification_pending | 71-A/D，F71-01/02，A。`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 先跑原两例，再补丙的总结果、无 H、H 失败和多节点环。独立 Q 继续，已处理成功、未处理失败，环零调用。任一反向或漏断言失败 |
| V71-02 | verification_pending | 71-A/D，F71-01，A。`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 甲分别只选 M、只选 S、双 manual，交换顺序并补独立引用源。未选分支零调用，选中各一次，J 至多一次。多调用或遗失合法源失败 |
| V71-03 | verification_pending | 71-A/D，F71-02，A。`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 乙和丁在中英文切换。跳过不供值，成功“跳过”、Skip 及空串照常传递，失败引用显式失败。文案进工具或同值跨语言分叉失败 |
| V71-04 | verification_pending | 71-B/W036，F71-03，U。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowRunAdmissionTest"` | 两实例同 ID 同时准入、取消中再入、不同 ID。一次占用，清理后才可重进，不同 ID 均推进。同一时段双 invoke 或迟到撤新代失败 |
| V71-05 | verification_pending | 71-B/W036，F71-04，U。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowRunAdmissionTest"` | 暂停统计写入，交错禁用、更新、删除后同 ID 重建、替换失败。新配置与计数一致，原文件完整，已删不复活。旧代覆盖或损坏失败 |
| V71-06 | verification_pending | 71-A/B/D、W036，F71-05，U+A。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowRunRecordTest"` 后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 成功、失败、触发 extras 各用独立合成文本，回读 JSON 和日志替身。业务引用值保留，诊断零正文且可关联。任一泄入或损失业务值失败 |
| V71-07 | verification_pending | 71-C/W036，F71-06，U。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowPlanReconciliationTest"` | 十预设中八种支持、两种显式拒绝，另测 5 分钟重复与单次、越界及多字段。原有效计划保留，重复不降单次，误报受理或破坏原排程失败 |
| V71-08 | verification_pending | 71-C/E、W036，F71-07，U+D。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowPlanReconciliationTest"` 后 `adb shell dumpsys jobscheduler com.kiyori` 辅查 | 分别对已排、运行、完成、无标记和查询失败进行两次冷启动、重启设备与换区。比对隔离夹具中 WorkInfo ID、计划目标和调用计数，等价不替换，确认变更仅一次，未知不补发。漂移无提示或重复失败，只有系统快照不能通过 |
| V71-09 | verification_pending | 71-A/B/D、W036，F71-08，U+A。`.\gradlew.bat :app:testDebugUnitTest --tests "*WorkflowRunRecordTest"` 后 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.workflows.WorkflowExecutorAndroidTest"` | 先成功再在调用前、调用中和结算后取消，另注入记录写失败。取消向上传递、终态至多一次，历史与本次可区分，写失败可见。旧记录冒充本次、重复统计或自动重发失败 |

### 可核验源码摘录

#### F71-01 · getReachableNodeIds 的反向闭包

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:435-440`

```kotlin
        forwardVisited.forEach { queue.addLast(it) }
        while (queue.isNotEmpty()) {
            val current = queue.removeFirst()
            for (prev in reverseAdjacencyList[current].orEmpty()) {
                if (visited.add(prev)) {
                    queue.addLast(prev)
```

回溯不区分触发来源，汇合前驱 B 因此进入待处理集合。须保留其原始入口约束。

#### F71-01 · executeTopologicalOrder 的入口过滤

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:822-825`

```kotlin
                if (triggerNodeIds.contains(conn.sourceNodeId) && !startedTriggerNodeIds.contains(conn.sourceNodeId)) {
                    return@filter false
                }
                true
```

未选触发边被移除，随后 828–829 行对空集合放行。甲图断言 B 零调用。

#### F71-02 · resolveParameterValue 的引用状态

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:166-169`

```kotlin
                when (refState) {
                    is NodeExecutionState.Success -> refState.result
                    is NodeExecutionState.Skipped -> refState.reason
                    is NodeExecutionState.Failed -> throw IllegalStateException(context.getString(R.string.workflow_error_referenced_node_failed, value.nodeId))
```

Skipped 返回 reason，Failed 抛错。应避免把跳过说明送入业务参数。

#### F71-02 · isSkippedState 的文本比较

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:144-146`

```kotlin
    private fun isSkippedState(state: NodeExecutionState?): Boolean {
        return state is NodeExecutionState.Skipped || (state is NodeExecutionState.Success && state.result == context.getString(R.string.workflow_skip))
    }
```

成功结果恰与本地资源同文时也被阻断。普通成功文本应按值传递。

#### F71-03 · triggerWorkflowInternal 的检查与登记

`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:424-429`

```kotlin
        if (getRunningWorkflowJobs(id).isNotEmpty()) {
            return@withContext Result.failure(Exception(context.getString(R.string.workflow_already_running, workflow.name)))
        }

        val workflowJob = currentCoroutineContext().job
        registerRunningWorkflow(id, workflowJob)
```

两次调用分别加锁，中间允许另一任务通过检查。占用与发布应一次完成。

#### F71-04 · updateExecutionStatistics 的整份提交

`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:522-524`

```kotlin
            val file = getWorkflowFile(id)
            val content = json.encodeToString(updatedWorkflow)
            file.writeText(content)
```

503–505 行先读工作流，写回前没有重新确认定义代际。禁用或删除后迟到的旧统计不得覆盖。

#### F71-05 · executeNode 的成功日志

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:1239-1243`

```kotlin
                runLogger.d(
                    context.getString(R.string.workflow_log_node_success, node.name, resultMessage),
                    nodeId = node.id,
                    nodeName = node.name
                )
```

结果正文进入日志模板，保留内存业务值即可。持久诊断只收受控摘要。

#### F71-05 · saveExecutionRecord 的序列化

`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:149-151`

```kotlin
            val safeRunId = record.runId.replace(Regex("[^a-zA-Z0-9_-]"), "_")
            val file = File(dir, "${record.startedAt}_$safeRunId.json")
            file.writeText(json.encodeToString(record))
```

文件名净化不处理记录内容。要分别验证 JSON 和日志接收端。

#### F71-06 · ScheduleConfigDialog 的星期预设

`apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt:105-107`

```kotlin
        "*/30 * * * *" to stringResource(R.string.workflow_cron_preset_every_30_minutes),
        "0 0 * * 1" to stringResource(R.string.workflow_cron_preset_every_monday_midnight),
        "0 9 * * 1-5" to stringResource(R.string.workflow_cron_preset_workday_9am)
```

后两项星期字段不为星号，对照调度器 350–375 行会拒绝。不能继续承诺可调度。

#### F71-06 · scheduleCronWorkflow 的重复降为单次

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:227-231`

```kotlin
            } else {
                // Fallback to one-time for complex cron patterns
                scheduleOneTimeWorkflowWithDelay(workflowId, triggerNodeId, delay)
                AppLogger.d(TAG, "Scheduled cron workflow (one-time): $workflowId, trigger: $triggerNodeId, expression: $cronExpression")
            }
```

重复请求间隔不足时仍走一次性安排，237 行返回 true。要在变更旧计划前明确拒绝。

#### F71-07 · WorkflowSchedulerInitializer.initialize 的启动枚举

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt:36-39`

```kotlin
                    workflows.forEach { workflow ->
                        if (workflow.enabled) {
                            val success = repository.scheduleWorkflow(workflow.id)
                            if (success) {
```

每次初始化对启用项调用排程。已有工作须先核对身份。

#### F71-07 · scheduleIntervalWorkflow 的重复请求策略

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:116-120`

```kotlin
        workManager.enqueueUniquePeriodicWork(
            getWorkName(workflowId),
            ExistingPeriodicWorkPolicy.REPLACE,
            workRequest
        )
```

名称相同仍走替换。成功验收需要比对两次启动前后的在途请求。

#### F71-08 · executeWorkflow 的取消分支

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:647-649`

```kotlin
        } catch (e: CancellationException) {
            runLogger.w(context.getString(R.string.workflow_log_execution_cancelled, workflow.name))
            throw e
```

取消直接重抛，没有经过普通 buildResult。保留取消语义，同时按已有 runId 标明终态。

#### F71-08 · triggerWorkflowInternal 的取消清理

`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:451-456`

```kotlin
        } catch (e: CancellationException) {
            AppLogger.d(TAG, "Workflow execution cancelled: $id")
            withContext(NonCancellable) {
                updateExecutionStatus(id, ExecutionStatus.FAILED, System.currentTimeMillis())
            }
            throw e
```

仓储更新失败状态，未经过 441 行的记录保存。不得误将前一条成功记录当作本次回执。
