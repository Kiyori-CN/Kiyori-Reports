# 09　子智能体的中止、授权与运行反馈

用户需要知道当前发生了什么，父 Agent 需要知道下一步能否下指令。两者应看到来自同一回合的事实。本文追踪触摸入口、调度、持久记录和再查询。引用固定基线，未调用真实模型或更改权限。

## 哪些设计应保留

回执在权限查询前固定，旧的中止操作不会自然指向新回合。嵌套等待会让出许可。排队使用稳定会话键，过期的永久授权确认框会收起。自定义数值选择器已采用可换行选项、最小尺寸、表单内错误和键盘完成动作。这些都适合作为统一交互的起点。

## 用户操作与后台事实

### ACT-01 · P1 · 静态确认 · 中止等待超过 1.5 秒，事件仍直接写成已中止

**影响** 用户在时间线看到“已中止”后可能继续编辑同一文件，父 Agent 也可能重新派发，实际旧回合仍在退出。回执能正确表达尚未停止，审计摘要和终态却可与其矛盾。

**证据** 先冻结执行槽或外部回执，再按对象身份请求取消。`withTimeoutOrNull` 等待的结果没有被判断。只要请求被接受，就写 `SUBAGENT_INTERRUPTED`、摘要“已中止子智能体”和 `CANCELLED`。返回值仍带最新状态和忙碌阶段。抽屉按钮发出请求后未处理返回值。契约明确要求区分中止请求与结束。

**建议** 接受请求时记录“已请求中止”，保留原 `turn_id`。仅负责结算的代码写实际终态，包括恰好抢先成功的情况。退出期间显示“中止中，仍在等待本轮结束”，提供查看进度。未找到目标、已结束、操作未受理要有不同结果。

**验收** 保留现有排队和续发中止用例。故意把结算延迟到 1.6 秒及 15 秒，在边界前后检查抽屉、回执、审计和下一次续发。随后完成、失败、取消各验证一次，旧操作不能终止新一轮。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:2033-2095,2441` · `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:557-561,891-901` · `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt:318-336,368-379` · `docs/doc-src/contracts/ai_execution.md:579,592`

### ACT-02 · P1 · 条件风险 · 级联删除前先清运行元数据，删除失败时会话可能还在而预算已丢失

**影响** 已确认的会话树若在预检后被锁定或在事务中出错，聊天条目可能保留，创建时的预算快照、任务裁切标记和进程内最近回合却已不完整。直接删除无后代的叶节点又未走这条清理路径。

**证据** 历史管理器先做锁定预检，再调用删除前钩子，进入删除事务后重新检查，仍可能返回 false。钩子触发的 `cancelSubtree` 会先删除后代及祖先的运行元数据和最近结果。`deleteRuntimeMeta` 还忽略文件删除结果。只有后代集合非空才触发该钩子。

**建议** 把停止活动和清理持久物拆开。删除前只做有针对性的停止和核实。删除提交后拿实际删除的 ID 列表统一释放元数据、缓存及按保留策略允许移除的产物。清理失败记录可重试的未完成项。不要在失败时重新启动已停止的任务。

**验收** 在预检后锁定节点、模拟写事务失败、正常删除整树、删除单叶、模拟只读元数据目录。前两项恢复读取原预算，成功项只清本次已删除 ID，文件错误可定位。

**位置** `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2716-2778` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:74-82` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:413-425,2098-2114` · `docs/doc-src/contracts/ai_execution.md:585`

### ACT-03 · P1 · 条件风险 · 级联停止忽略已核对的后代列表及停止失败，删除可能赶在任务前面

**影响** 删除整组对话后，排队或执行中的工作可能继续到稍后才结束。晚到的写入可能找不到会话。尚未验证有任务实际越过删除继续执行。

**证据** 历史层传入明确的 `descendantIds`，插件忽略第二个参数。协调器重新查询失败时按空集合继续，逐项中断异常被捕获后丢弃，等待原 Job 及活动回合的结果未作为删除前置条件。此路径以祖先的后代为停止对象，祖先本身的在途任务须由上层另行保证。

**建议** 直接使用预检快照，按回执返回每个节点的停止结果。暂停该子树的新受理并在事务中复核版本。仍在结束时明确展示“正在停止 2 个任务，尚未删除”。如产品允许异步删除，需有持久删除状态及晚到写入规则。

**验收** 覆盖后代查询失败、停止单个失败、排队态、迟到回执、多个并发停止、祖先本身仍运行。故障期间不得将未确认停止表示成已全停，成功时无在途作业能再写入这棵已删除的树。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:78-82` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:2038-2073,2098-2114` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2722-2768`

### ACT-04 · P1 · 条件风险 · 后台授权可先展示后登记，点击记录可能和工具实际收到的决定不同

**影响** 用户看到“允许一次”已生效，工具却得到拒绝。任务看起来像是无故失败，时间线也可能给出相反解释。这里确认的是状态竞争窗口，未证明会执行未经同意的操作。

**证据** 请求先放入 `approvalEntries` 并发布到界面，之后才校验 `markAwaitingApproval` 的受影响行数。如果用户先点击而数据库校验返回 0，等待函数会直接返回 DENY。另一路中，五分钟超时或取消与决定并发时，`resolveBackgroundApproval` 先删除条目，再调用 `complete`，忽略是否完成成功，随后写入用户决定事件。两个界面入口均忽略返回布尔值。

**建议** 先验证并登记回合，再发布。让点击、超时、取消、回合替换竞争同一条从“待处理”到最终决定的状态变更。只有赢得决定且消费成功的路径记录生效情况。点击失败提示“该请求已结束，未更改授权”。单独记录用户的操作意图和实际消费结果。

**验收** 用屏障固定数据库延时，分别构造登记失败前点击、超时边界点击、另一端已经拒绝、同时双击。每个请求只产生一个有效决定，界面、时间线和工具看到同一结果。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:885-928,934-971,2439` · `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:427-437,601-636` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:83-91`

### ACT-05 · P2 · 条件风险 · 多个审批同时到达或退出时，较旧的列表快照可能最后发布

**影响** 待办条目可能消失或留下无效按钮，用户以为还需要重复点一次。失效条目即使被点击也不一定能成功解决请求。

**证据** 请求、决定、取消及 finally 均可能调用 `publishApprovals`。它从并发容器读取值、排序，然后整体赋值。构造快照与回写没有统一序列号。线程 A 完成旧列表排序后挂起，线程 B 更新并发布新列表，A 再赋值即可回退。抽屉的自动滚动和确认框存活又依赖这份列表。

**建议** 将原子变更和状态投影放在同一个串行状态所有者内，或用单一不可变映射的原子更新产生展示列表，外部 IO 留在锁外。保留请求 ID 作为键。不要靠定时全量刷新修补过期快照。

**验收** 注入两个同时审批、一个超时、一个取消，强制逆序完成快照。静止时可见集合恰好等于所有仍待决定的请求，已结束项不再恢复弹窗。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:902-922,934-971` · `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:351-366,426-437`

## 用户怎样决定是否允许

### ACT-06 · P2 · 设计建议 · 授权卡对永久选择强调最强，判断所需的信息却只显示两行

**影响** 长路径、覆盖目标或参数差异可能在省略号后面。用户需要离开当前审批列表才能阅读会话。三按钮等宽排布在窄窗、长译文和大字下也有拥挤风险。

**证据** 任务限一行，操作描述限两行，“查看”跳到子会话。拒绝为描边按钮，允许一次为色调按钮，始终允许为实色按钮。三者均设置 34 dp 高。已有全局永久授权二次确认，需保留。仅凭修饰符无法断定设备上的实际最小命中区。

**建议** 卡片首行按“读取 / 写入 / 发送 + 对象”组织，下一行显示所属任务。提供就地展开完整请求和单独的“打开会话”。主操作为“仅允许这一次”，并列“拒绝”。持久选择用明确的“所有对话始终允许此工具…”入口，复核范围后才确认。窄窗按内容换行，保留至少 48 dp 操作区和清晰焦点。

**验收** 以两个只在路径末尾不同的请求、高度相似的工具名测试辨识。320 dp、分屏、200% 字号、中文与最长翻译下，逐项用触摸、键盘和 TalkBack 核对对象、范围、命中区、顺序和返回焦点。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:427-437,601-715` · `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentSettingsSheet.kt:861-909` · `docs/doc-src/architecture/material_design_system.md:57-71`

### ACT-07 · P2 · 静态确认 · 权限保存先收起对话框，失败和实际生效范围均缺少反馈

**影响** 记录已被删除、数据库写入失败、祖先权限较窄或全局工具已关闭时，用户很难理解为何选了更高档位仍无法工作。

**证据** 保存回调先把 `showPermissionDialog` 设为 false，再通过界面作用域提交并忽略布尔结果。记录消失会返回 false。保存会保留自定义工具名单，实际执行另从有效会话与全局开关求交。修改面板展示当前记录及可编辑档位，没有在此处呈现完整有效范围。

**建议** 面板保留“设置的权限”和只读的“当前实际权限”两行。收紧时列出一条具体约束，如“上级仍限制为只读”。保存成功再收起，失败保留选择和重试入口。保存到执行策略之间明确已开始的操作是否受影响。

**验收** 同时打开两端修改、保存时删会话、关闭全局工具、父级只读且子级申请完整、保存后有自定义禁用工具。逐项核对持久值、有效工具列表与面板提示。不要扩大已有权限。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:1018-1051,1070-1097,1140-1165` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:528-543,696-723` · `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:793-808,961-990`

### ACT-08 · P2 · 静态确认 · 高影响确认文案和排队位置绕过多语言资源

**影响** 切换到其他语言后，用户可能在关键的全局确认步骤读到中文。仅翻译标题无法说明永久决定对其他会话的影响。

**证据** 永久授权标题、范围描述、允许一次、审批卡、队列名次以及调整权限的无障碍说明直接写成中文。附近状态和保存操作使用 `stringResource`。模型选择的部分错误也直接拼接中文。

**建议** 一次迁移完整动作链，语义拆成请求者、工具、范围、动作、失败原因、队列位置和辅助说明。使用带索引的参数，允许译文调整工具名与动词顺序。工具标识保持原样。已有审计历史保持原文，新增事件按稳定事件码渲染。

**验收** 每个支持语言实际覆盖排队、授权、取消、过期、修改权限、最后一个模型不能取消等路径。核对工具长名、复数、读屏说明及确认和取消按钮的顺序。

**位置** `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:601-636,668-713,891-894,1018-1019` · `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentSettingsSheet.kt:738-766`

## 运行、等待与恢复

### ACT-09 · P1 · 条件风险 · 手动进入子会话直接发送时，计量和预算可能晚于首个模型步骤

**影响** 很快的回合可能完成于监控注册前，或者第一步已执行才建立用量基数。对应的成本、活跃时长、轮数与谱系状态可能不完整。此分析不把用户直聊默认纳入后台并发数，是否共享该上限应由产品明确。

**证据** 常规派发先建预算监控再提交。用户直聊会在发出状态后独立启动发送作业。外部监控从非终态通知查活动回执，再异步认领、读累计用量、创建 guard。`recordSubagentModelStep` 及 `getSubagentMaxModelTurns` 没有 guard 时直接返回空。旧回合退出后的再次检查已能照顾部分重叠，无法恢复已经彻底完成且不再活跃的回合。

**建议** 在受理边界确定是否属于子会话，绑定回执、使用量基线和本轮预算后再放行第一步。状态流继续负责显示。若直聊有独立预算政策，设置和事件中标清差异。

**验收** 使用立即返回的本地假模型、延迟 300 毫秒的数据库、连续直发两轮、进程刚启动直发。一次受理恰好一条结算，首步受预算约束，母会话正常发送开销也需测量。

**位置** `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1082-1098` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:617-644,806-877,1423-1459` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:53-61` · `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:893-907`

### ACT-10 · P2 · 条件风险 · 冷启动回收按全部活动记录处理，可能把停机时间计入耗时

**影响** 应用在任务第 10 秒被结束，隔夜再开，累计耗时可能增加整夜。若启动清理晚于新受理，还要防止新任务被当作遗留任务取消。

**证据** 冷启动插件在后台协程先清旧状态，再开启外部监控。SQL 针对所有运行或等审批的记录，用当前墙钟减开始时间加到累计值，并清空活动时间。没有进程代次条件。从已追踪的派发入口未见等待这次清理完成的屏障。时间公式已确认，清理与实时启动交错仍需注入延迟复核。

**建议** 记录运行代次和最后可信活动检查点。重启只清旧代次，缺少精确结束点时显示“上次运行中断，耗时不完整”。将新受理与本次一次性恢复协调，避免阻塞无关功能。不要用重启间隔估算模型费用。

**验收** 分别在排队、执行、审批时冻结时钟并模拟进程结束，隔夜重启，再在清理之前和之后发新任务。历史耗时与已知边界一致，新回合不被清理，重复恢复不会累计两次。

**位置** `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:300-304` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:53-61` · `apps/android/src/main/java/com/kiyori/data/agent/SubagentStore.kt:564-587,893-907,993-998` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1423-1436,2125-2133` · `docs/doc-src/contracts/ai_execution.md:587`

### ACT-11 · P2 · 静态确认 · 嵌套查询的等待秒数只约束查询环节，恢复执行资格还可能再排队

**影响** 并发上限为 1 时，父任务让出名额查询子任务并指定等待 1 秒，子任务占用名额 30 秒，父任务可能在 30 秒后才能继续。使用者无法从等待参数推断实际回到模型的时间。

**证据** 查询对等待时长做 0 到 120 秒限制，然后在 `withNestedWaitPermitYield` 内包裹 `withTimeoutOrNull`。退出时 `finishNestedWait` 在此限时范围外重新 `acquire`。这一步有必要，直接跳过会破坏并发不变量。单查还允许同谱系内的 ID，需明确等待自身的行为。

**建议** 契约和参数帮助标明查询等待与重新取回执行名额的区别。暴露“等待恢复执行”阶段及独立耗时，遇到本人或已知循环等待时尽早给出有意义的诊断。若产品要求严格端到端截止，需设计父任务超时结算，不能越过并发闸门。

**验收** 并发为 1 和 2、两个并行等待、父任务中断、子任务迟迟不结束分别计时。报告查询耗时及恢复许可耗时，确认没有名额泄漏、重复释放或误报任务已超时。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:1587-1640,1947-1975,2009-2030` · `docs/doc-src/contracts/ai_execution.md:586,590`

### ACT-12 · P2 · 优化实验 · 接近超时时进入审批，监控协程可能持续以毫秒级间隔唤醒

**影响** 用户离开手机等待审批时，明明活跃计时已暂停，监控仍在反复检查同一个数值。多任务一起等待时可能增加后台调度开销，未实测耗电。

**证据** 暂停时 `activeElapsedMs` 使用冻结的 `pausedAtMs`。监控按剩余活跃时间夹在 1 到 1000 毫秒之间延迟。若恰好剩 5 毫秒进入审批且暂停 60 秒，理论上约调度 12000 次，实际次数受系统调度、计时器和任务取消影响。现有测试关注扣除等待时长。

**建议** 首次暂停时挂起超时计时器，最后一层审批恢复时按剩余活跃时间重新安排。审批自身五分钟截止独立维护。用单调时钟和状态版本消除旧定时任务在恢复后误触发的机会。

**验收** 用假时钟及可计数的延时调度器测剩余 1、5、500、5000 毫秒，暂停 1 分钟及嵌套审批。暂停期间唤醒次数不随等待时间线性增长。恢复后正确触发，取消后无遗留计时器。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:685-692,905-920,2439` · `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt:445-473` · `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt:382-403`

### ACT-13 · P2 · 条件风险 · 为接住迟到回执而保留的等待缺少长期未响应的可见状态

**影响** 若独立发送方未完成受理结果，或受理后终态与最终消息迟迟未完成，中止中的任务可能长期占用会话和并发名额。正常迟到路径已有测试保护，不能简单取消等待。

**证据** 等待受理使用 `NonCancellable`。退出时也在不可取消区域等待终态及最终正文，之后才释放槽位。外层中止等待 1.5 秒只限制调用方。要触发长期滞留仍需上游不完成承诺，未认定已出现永久挂起。

**建议** 由发送方保证每个受理请求和每个回执都有唯一完成路径。为等待受理、终态、最终正文分别记录超时诊断和进度。超时后如需隔离迟到结果，要保留原身份及可回收的归属，避免释放名额后旧操作仍执行。

**验收** 保留迟到回执只归原提交的现有测试。分别延迟受理、终态及正文，取消父任务，验证诊断出现，迟到回执受到正确处理，且并发许可只归还一次。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:116-136,1445-1485,1538-1558,2064-2071` · `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoreTest.kt:50-62`

### ACT-14 · P2 · 条件风险 · 派发和续聊事件先于创建或实际受理，失败时可能留下误导记录

**影响** 用户依据审计历史复盘“这项工作给谁做过”，可能看到一条已委派或已发送的事件，却没有可查询的有效执行结果。

**证据** 父会话写 `SUBAGENT_SPAWNED` 或 `SUBAGENT_FORKED` 后才创建子会话。续聊写 `SUBAGENT_MESSAGED` 后才尝试派发。事件记录使用 `runCatching` 并取空值，不能保证父事件与子创建成功一一对应。子会话创建中的数据库事务值得保留。

**建议** 请求事件和实际结果用同一个操作 ID 串联。排队已登记、模型已受理、创建失败、冲突拒绝分别表达。用户视图将同一请求合并成一条可展开记录，避免制造更多杂乱。

**验收** 模拟写入父事件后创建失败、二次派发抢占、父事件不可写、普通成功。时间线可辨认请求是否生效，不存在只依据过去时事件名就推断执行过的路径。

**位置** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:726-772,1191-1210,1338-1357,1405-1428` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2785-2792,2887-2930`

## 推荐交互细节

| 场景 | 第一行 | 第二行及动作 | 面向父 Agent 的事实 |
| --- | --- | --- | --- |
| 排队 | “等候第 2 位” | “当前 1 个名额已占用”及“取消排队” | 位置、容量、尚无执行用量 |
| 等审批 | “将修改 3 个文件” | 展开目标列表，拒绝或仅允许一次 | 请求 ID、影响范围、等待时钟 |
| 请求已失效 | “这次请求已经结束” | “没有更改授权”及“查看结果” | 终止原因、决定是否被消费 |
| 等待恢复 | “子任务已返回，正在等待继续” | 允许查看子结果及停止父任务 | 查询完成时间、许可状态 |
| 中止已受理 | “正在停止本轮” | 显示仍在退出的步骤，禁止重复点击 | 原始回合及受理状态 |
| 结果不完整 | “已停止，保留了部分结果” | 打开可用内容，显式提供续聊 | 真实终态、正文完整性、产物身份 |

先修 ACT-01 至 ACT-05 的状态一致性，再把 ACT-06 至 ACT-08 放到同一轮交互评审。预算计量与启动恢复要和 [08 子智能体结果](08-Subagents.md) 联合验证。所有交互文案为候选，未经设备验证。
