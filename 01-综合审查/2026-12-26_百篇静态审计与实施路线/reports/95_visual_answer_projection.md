---
id: "95"
wave: 15
title: "可视化回答、结构化渲染与回放"
category: "跨域可靠性与百篇总验收"
scope: ["apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/", "apps/android/src/main/java/com/kiyori/feature/chat/components/visual/", "apps/android/src/main/java/com/kiyori/feature/chat/components/", "apps/android/src/main/java/com/kiyori/ui/common/markdown/", "apps/android/src/main/java/com/kiyori/runtime/chat/", "apps/android/src/main/java/com/kiyori/ui/engines/ExecutionBranches.kt", "apps/android/src/main/java/com/kiyori/platform/util/TtsCleaner.kt", "apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/", "apps/android/src/test/java/com/kiyori/feature/chat/components/visual/", "docs/doc-src/contracts/ai_execution.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 6
verification_pending_items: 11
---

# 95 可视化回答、结构化渲染与回放

同一条回答需要保留两套读法。点卡片的复制键，要拿到此刻的参数和全表。复制整条消息、朗读、总结和新建分支时，要从历史原文重新投影。最值得先修的是关闭开关仍可能先挂载组件、取消后提示词依据失真、未闭合块被当成完整结果，以及折线横坐标在复制前已经失去精度。

[范围](#s1) · [画像](#s2) · [链路](#s3) · [发现](#s4) · [工单](#s5) · [红线](#s6) · [守卫](#s7) · [待验](#s8)

<a id="s1"></a>

## 1. 审计目标、范围、前置基线与扫描方法

产品根 `F:\Project\Kiyori`、报告根 `F:\Project\Kiyori-Reports` 皆为 main，HEAD 如上。未特别注明的证据从产品根定位。依 `AGENTS.md:9-13,38-39,65-83`、`CONTEXT.md:136-166`、`docs/doc-src/contracts/ai_execution.md:12-38` 和 `docs/doc-src/contracts/unified_accounts_and_engines.md:53`，只核已有 Android 回答格式和读取路径。完成态只指静态审计。未运行脚本、构建、测试、页面、设备或外部服务，无真实对话，无媒体生成。

- 用 `git ls-files` 分别枚举 YAML 中原生插件与组件目录及同包 test 两目录。PowerShell 逐文件按物理行计数，`rg -c '@Test'` 按命中行计，核对 kind 分派、VisualBody 子类、RenderVisualBody、dataTable、currentBody 全部分支。另在 `apps/android/src` 搜索 `VisualAnswerTextExtractor`、`LocalVisualSessions`、`LocalMessageOccurrence`、`LocalCodeBlockVisualRenderer`、`NativeVisualAnswerPlugin` 及调用者，延伸到提示词、偏好、复制和总结。额外宿主、契约、生成资产不并入目录分母。
- 以合法合成声明手推状态和结果。表格、运算、交互重建有逐项对照，未证明现场发生率、原生分词器对所有缩进的归类、剪贴板实际内容、TalkBack 输出或设备首帧调度。小组件仅核状态类型、长度、回读和生命周期，不分析页面内部行为。
- 报告库 `10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:763,1777` 与 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:722,1717` 已讨论共用渲染入口及保留会话。此处沿用现有 Local，不领接口迁移。对照其他四图工作稿，未找到以原生卡投影为主的同名工单。

| 前置核对 | 留给既有负责人的范围 | 本篇差量 |
| --- | --- | --- |
| [14](14_compose_recomposition_and_stability.md) F14-02、08 → [46](46_synthesis_dedup_and_conflict_resolution.md) G106、G112，F07-01 → G050 | [50](50_synthesis_execution_work_orders.md) W085 保留 Markdown 布局与气泡色层。14 第 237 行仅列图表组合候选，[17](17_main_thread_io_runblocking_and_anr.md) 第 126 行记录插件同步读 | 保留节点位置，核身份、读值、文本和数据。未重报布局性能或主线程等待 |
| [28](28_ai_chat_execution_streaming_and_engines_audit.md) F28-01 → G213 → W020， [43](43_webchat_and_companion_runtimes_audit.md) F43-04 → G337 → W017 | 最终消息确认、前端 `apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx:354-361,387-388` | 已有消息的 Android 读端。恢复聊天正文仍读原格式，未评定 WebChat HTML |
| [66](66_hosted_search_provenance.md) F66-06 至 08、[70](70_conversation_compaction.md) F70-06 | 搜索裁剪、代理名、XML 和模型输入幂等 | 仅跟普通回答围栏到读端。无搜索特定发现，不新建工具结果协议 |

<a id="s2"></a>

## 2. 现状量化画像与热点分布

| 当前 HEAD 精确目录 | 文件 | 物理行 | @Test 行 | 审核重点 |
| --- | ---: | ---: | ---: | --- |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/` | 7 | 2307 | 0 | 解析 829、提取 363、几何 348、插件 302 行，另含算式和工具预览 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/` | 10 | 4798 | 0 | 图表实验 2083、卡片 1172、沙箱 535 行，另核会话、分页、触控、滑尺和小组件 |
| `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/` | 2 | 374 | 18 | 引擎 10、内容 8 |
| `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/` | 3 | 609 | 26 | 交互 14、数据 6、完整性 6 |
| 合计 | 22 | 8088 | 44 | 17 个生产文件共 7105 行。两大渲染文件占 3255 行，约 45.8% |

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:47-151,206-215,272-289` 的 18 个 wire 名对应 16 个分派分支，pie/donut 与 review/prototype 各共用一支，calculator 产出两种模型。17 种具体 body 在 `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:276-300` 和 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:23-85` 均有分支，未发现整类缺席。`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerSession.kt:69-82` 中 7 种重建当前参数，其余 10 种返回声明，图例和游标只影响查看。按分派覆盖统计，未把 44 行注解当作 44 条已通过记录。

| 模型组 | 已有约束和可复算的正常分支 | 尚需分辨 |
| --- | --- | --- |
| 柱、线、散点、饼、热力共 5 种 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:309-442` 系列至多 6、柱线积和散点各限 1200 点，饼 1–12 片且总和有限正，热力 1–32 行列。`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualGestures.kt:67-98` 单点或等值居中，跨 ±Double.MAX_VALUE 时先减半，0 的位置为 0.5 | 0 与缺测、分类轴与读数、显示缩写与数据原值 |
| 时间轴、图、清单、核对共 4 种 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:445-523,679-695,704-759` 限 128 区间或 32 步、40 节点 100 边、24 条清单、6 组核对。`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualTimelineModel.kt:12-43` 按轨排序计算再回原序，重叠和空隙切断顺移 | 同名任务依声明序号隔离，核对按组和项定位，不应按显示文字合并 |
| 混水、公式、截面、网格共 4 种 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:526-625` 校验范围、默认表达式、模板和坐标。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerGeometryEngine.kt:32-38,108-168,190-205,280-295,323-345` 混水按体积加权，退化截面面积为零，网格同点为 0 步而不可达为 -1 | 交互复位、单位、无法计算、不可达与空值分开 |
| 指标、矩阵、利弊、结论共 4 种 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:262-268,629-677,697-702` 显式 data 独占。只在 data 缺省时允许 comparison 从根读全组，2–6 列、1–16 行、行宽相符，推荐列从 0 起 | 取同样的值不能证明推荐语义仍在，见 F95-07 |

<a id="s3"></a>

## 3. 制度性与根因诊断

### 3.1 从开关到挂载

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:448` 绑定应用上下文，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/PluginRegistry.kt:71` 注册。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:81-91,167-197,284-300` 只安装一次，在系统提示词合成后按 CHAT 或未提供的功能类型、轻量子任务、总开关和会话模式裁决，再选语言与密度。`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/InputMenuTogglePluginRegistry.kt:102-124` 的点击走全局 toggleEnabledAsync。检索 Android 源集只找到 setChatMode、clearChatMode 定义，未证明普通界面能写单聊覆盖，不能据此提出新菜单。

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:308,573,779-780,1262-1265,1499-1508` 按聊天持有缓存并下发重复序号，宿主身份含聊天、时间戳及变体。`apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:258-261` 与 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/AiMessageComposable.kt:199-201` 在 AI 正文注入同一个接口。`apps/android/src/main/java/com/kiyori/ui/common/markdown/StreamMarkdownRenderer.kt:998-1004` 保持正文容器边界，`apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:585-605,644-651` 同时要求渲染器存在、语言等于完整信息串、类型匹配，引用子树撤注入。

`apps/android/src/main/java/com/kiyori/ui/common/markdown/FencedCodeBlockContent.kt:20-43,55-77,86-93` 仅剥一对有效反引号，未闭合保留 false。`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:110-125,145-177,179-213` 对未闭合区分准备和中断，闭合 widget 检查开关、非空、256 KiB，原生块按 48 KiB、深度 8、单对象、版本分型（`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:219-248`）。Ready 且关闭时为只读摘要。非法或版本不支持有错误卡，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:379-396` 的手动查看只取前 4096 个代码单元，不能拿这个预览替代数据或摘要。

### 3.2 同一次回答的三种读取

1. **卡内。** `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:214-245,248-265` 内联和全屏共用当前对象，参数变化后隐藏旧摘要。`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerChrome.kt:72-79,104-134` 点击时才生成剪贴板，显示按 12 行分页。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:7-16` 对全表逐行转义，页码不参与导出。折线隐藏系列后只用可见非空值定范围、阻止隐藏最后一组（`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt:263-296,361-365,394`），数据表仍含被隐藏的系列。合成 13 行双列，隐藏第二列再转到第 2 页，表页只展示第 13 行，卡片复制仍应有 13 行双列。
2. **整条消息。** `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:176-187,1413-1421,1577-1591,1695-1709` 把正文交给清理器，空串不写剪贴板。`apps/android/src/main/java/com/kiyori/platform/util/TtsCleaner.kt:90-99,111-112` 先抽出回答再应用用户规则。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:36-64,103-130,136-168` 中复制保护代码字面量，朗读取标题和摘要，清单用声明初值，交互演示仅给名称。关闭开关不能改写原声明。
3. **历史消费。** `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:1118-1139` 把裁剪后的文本送入 `apps/android/src/main/java/com/kiyori/runtime/chat/ConversationSummaryTranscriptFormatter.kt:45-71,75-95`，后者对钩子结果再做纯文本处理，群聊会滤掉空正文。`apps/android/src/main/java/com/kiyori/ui/engines/ExecutionBranches.kt:25-38,60-68` 在最近 10 条或 5 条用户提问内先清理再截取，最多 12000 个代码单元，仍为可编辑草稿。这里的回读不创建工具事件或发起重试。

### 3.3 重建与参数回算

`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerSession.kt:9-17,24-66` 以访问序保留 48 项。`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualSandboxWebViewCard.kt:66-81,102-119,134-138,171-186,265-274` 校验来源、主框架、视图身份和终止状态，仅接单个有界 JSON，销毁时停载并释放。`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualWidgetRuntime.kt:6-25` 按 UTF-16 长度限制序列化状态，重建从已存文本读取。按键手推，写入普通数值 7 后，同键重建可读 7，换变体即回初值；依次访问 1 至 48，重新读取 1，再放入 49，应淘汰 2。该结论适用于缓存再次查找，不承诺在组合中的引用随淘汰同步销毁。

合成等体积 100 mL、20°C 和 80°C 得 50°C，热水改 300 mL 得 65°C。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:58-83` 在当前副本上重算，整条消息仍应为 50°C。边长 2 cm、平行于面、中切的面积为 4 cm²，改变观察角不改变面积，体对角线法向在偏移 1 时退化为点。2×2 网格从左上到右下需 2 步，封住两邻格为不可达，表格不写成 0。上述均为静态推演。

<a id="s4"></a>

## 4. 发现清单（Findings）

| 编号 | 等级 | 证据与符号 | 触发与影响 | 根因及保护缺口 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F95-01 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt:86-88,128-143` rememberChatMessageDisplayConfig，`apps/android/src/main/java/com/kiyori/data/preferences/DisplayPreferencesManager.kt:264-268`，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:113-121,200-213` | 已保存关闭，历史回答先于 Flow 首值组合时，原生交互或 widget 创建分支可先得到 true。实际是否完成挂载待测 | 把未读当作缺少偏好。收到 false 后的撤下不能证明从未创建 | 中 | 保留缺键默认开启及关闭后只读 |
| F95-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:86-99,103-125,138-160,186-192,287-299` setEnabled、setDensity，`apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentPersonalizationScreen.kt:86,313-325,341-354` | 原已关闭，设置页发起开启后在等锁时离开，若作用域取消且尚未写入，提示词和菜单可持续认为已开，重进聊天仍按库中关闭值。密度同理 | 缓存先发布，锁外等待取消无清理，锁内取消直接抛出，成功只返回 Unit，普通失败回读前判代也不能防回读期间换代 | 高 | 唯一持久写者、取消传播、失败可见 |
| F95-03 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:45-55,107-125,136-141,231-236` visibleReply，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:145-149,179-198` | 终态缺闭栏但 JSON 已完整，界面报中断，复制和摘要却可输出成功数据。闭合的坏数据或未知版本则会消失，只有该块时快捷复制无动作 | 分段已记录 isClosed，消费只看语言和 Ready，两个清理入口各自折叠失败 | 中 | 不伪造完成，不回显原始负载 |
| F95-04 | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:48-53,110-125,251-272` parseOpeningFence，`apps/android/src/main/java/com/kiyori/ui/common/markdown/FencedCodeBlockContent.kt:30-42` | 波浪线教学块的信息串恰为 kiyori-viz 时，普通代码可在复制或分支中被转表或删空 | 字面保护允许两种围栏，却在 CodeFence 丢弃开符种类。完整信息串比较只能保护附带说明的例子 | 中 | 不扩大交互资格，保持摘要对 widget 的遮蔽 |
| F95-05 | P1 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:339-365,379-385,817-827` parseLine，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:24-27` | x 为 [1.004,1.003] 秒，y 为 [8,9] 米，两个坐标在表视图、卡片复制和整条复制均成为 1 秒；数值不同的测点丧失区分 | 先压缩标签，非严格递增时又丢弃整组数值。全表导出只解决行数 | 中 | 保序、不改轴间距规则及历史原文 |
| F95-06 | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:423-442` parseHeatmap，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt:688-697,721-724,795-797,829-852` | 1×1 温度矩阵只有 null，读数缺失、表格为破折号，图例却显示 0°C 到 1°C | 内部计算默认范围直接印成量程。行列非空不能保证有观测值 | 低 | 区分空集、实零和等值 |
| F95-07 | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:645-666` parseComparison，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:221-227,508-529`，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:50-50` | 列甲乙、推荐 1、无 verdict 时，图形标星乙，表格及两种 Markdown 无从区分推荐 0、1 或未指定 | 只保留列名和行值，推荐标志仅用于颜色和无描述星标，结论可为空 | 低 | 保留零基、根式及嵌套式 |
| F95-08 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt:1283-1289,1357-1362,1414-1424` WeightedMixCalculatorView，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:221-225,240-243` | 初始冷水量 100.4 mL，滑尺落在 100 mL 时结果和表已变、摘要隐藏，复位按钮却消失，10 mL 步进无法回到 100.4 | 复位用容差，参数快照用精确相等。解析允许小数，运算无提前舍入 | 低 | 不把旧参数改成整数 |
| F95-09 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerSession.kt:9-16,35-42,69-81` session，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualSandboxWebViewCard.kt:87-89,102-108`，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:208-213` | 若同宿主、序号和位置仅替换围栏语言且内部文本相同，先以 widget 缓存空模型，再按时间轴读可复用空时长列表。编辑是否保持同一变体待验 | 键无卡片类别，body 只在首次构造使用。`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualTimelineModel.kt:12-14` 要求时长数与任务数相等，当前副本可能触发前置条件失败 | 中 | 保留 48 项与隔离，不承诺跨进程 |
| F95-10 | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:233-244,262-273` buildSystemPromptSection，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:493-514` parseGraph | 中英文 graph 结构片段都只列 a 却连向 b。照搬结构且仅补标签仍不通过，实际模型照搬率未知 | 片段没有和声明校验共用引用完整性断言。解析器拒绝悬空边是有效保护 | 低 | 只校正示例，不自动补点 |

**判级边界。** F95-01、02 有明确的用户开关约束，触发依赖首发或取消时序。F95-03、05 可从分支推出反向状态或数值丢失，但不能据此推断历史存储被覆盖。F95-09 需要同一键跨类型，`apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerDataTest.kt:29-40` 已验证聊天、变体、重复序号、位置和正文分别改变时隔离的用例意图，尚未覆盖只改类型。若实际编辑总会换键，收窄为缓存函数的防错项，不上调为已发生故障。

<a id="s5"></a>

## 5. 分阶段打磨与重构方案

先查 [50](50_synthesis_execution_work_orders.md) 逐路径占用，再检索已归档 51–93 各篇第 5 章，以下写集未命中在先主单。同一个文件即使跨阶段也只由同一人改。新增测试类均为拟建，当前不存在。先放失败样例，再实施对应改动，最后复核消费者。回滚按消费者到生产者顺序进行，不回写旧消息。

### 第一阶段　先按确认状态挂载和注入

- **95-A 显示配置维护者，F95-01 → V95-01。** 仅写 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt` 与拟增 `apps/android/src/test/java/com/kiyori/feature/chat/components/VisualPreferenceReadinessTest.kt`。收集未首发时在配置内保留未决状态，只有已读且为 true 才让既有布尔出口为真，缺键由原 DataStore 映射。用可控延迟流观察首个可组合配置，禁用和未决均不能走创建分支。回滚撤该映射，不改默认存储。
- **95-B 原生插件维护者，F95-02、10 → V95-02、10。** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt`、`apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerEngineTest.kt` 与拟增 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualPreferenceCommitTest.kt`。在原互斥内串行读改写，缓存只发布已确认值。冷读不得覆盖更新代，等锁取消不发布，提交结果未知时使本代缓存失效并按原 owner 重读，取消继续抛出。读取失败不可缓存为开启或伪造密度，向调用者显式报告失败，无法确认时不追加提示。菜单相对切换在同一串行区读取已确认值，禁止嵌套等锁。独立小步把双语示例改为具名 a、b 两点和一条有效边，枚举选实际值。回滚分开撤示例与缓存改动，保留已经确认的用户设置。

### 第二阶段　把声明、展示和文本分开核验

- **95-C 文本投影维护者，F95-03、04 → V95-03、04。** 仅写 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt`、`apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/ChatContentIntegrityTest.kt`。CodeFence 保留开符，两个消费循环调用同一分类函数，输出字面、未闭合、无效、版本不支持、可投影及交互摘要。未闭合仅说明内容未完整，不在缺少流信息时声称生成已结束。失败只给固定可读状态，沿用 `apps/android/src/main/res/values/strings.xml:6884-6894` 的状态含义，不转录 reason 或负载。先保护字面量再去协议，普通波浪线 viz 保留教学代码，widget 摘要仍只留安全文字。回滚只撤分类与映射，不改消息和审计。
- **95-D 数据模型维护者，F95-05、07 → V95-05、07。** 独占 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerDataTest.kt`。在 parseLine 保留每项原始可读横坐标，数值定位单独以严格递增决定，非递增类别轴保留原标签而非 compact；不重新排序。数据表只在推荐列标题带现有星标的可读等价文字，同一索引规则用于所有行，保留原列名和重复列次序。旧判断与导出一起回退，无 schema 变更。
- **95-E 图表组件维护者，F95-06、08 → V95-06、08。** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerInteractionTest.kt`。先以非空观测集决定是否绘制数值图例，缺失格仍可选。再让混水的 isModified 与 `session.currentBody(body) != body` 一致，复位按原四个 Double 值恢复。两个改动独立回退，保持原计算器、滑尺步进及单位。

### 第三阶段　重建隔离与合并验收

- **95-F 会话维护者，F95-09 → V95-09、11。** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerSession.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualDataIntegrityTest.kt`。在内部 Key 加入由既有参数导出的原生或组件类别（body 是否存在），沿用原 host、occurrence、index、content 与访问序。类别参与查找，不改 host 或新增全局缓存。回滚在聊天视图正常销毁后撤此键，不保存旧 Session。协调 95-A 至 E 汇交断言，不代改其测试。
- **只交断言。** 第 94 篇持 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt`，只传同宿主重组、切聊天、重复时间戳和首值门控断言，滚动锚点、长列表和旧图 B 的 S002 留原单。W085 持 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt` 和 `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt`，只验注入范围、未闭合及准确索引。W015 持 `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt`，只验工具结果路径未获得正文入口。
- **运行时不重领。** 66-C 持 `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt`，70-D 持 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt`，63-D 持 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt`。只交相同正文摘要幂等及工具配对未变的反例。若届时文件归属更新，按 [48](48_synthesis_redlines_and_compatibility_audit.md) R48-10 重新核对后合入唯一持有人。

<a id="s6"></a>

## 6. 兼容性、风险与红线核对表

| 核对项 | 必须保留 | 停止与恢复 |
| --- | --- | --- |
| R48-01、05 身份与接口 | 0.1.0/1、自有库 0.1.0，com.kiyori、Gradle namespace、历史入口、AIDL/JNI、ToolPkg、MCP、v1 和两种矩阵声明 | wire、路由或受保护兼容源发生变更即退本批 |
| R48-02、03、06 状态 | 偏好归 DisplayPreferencesManager，聊天持有缓存，历史由原存储写者负责。保留数据库、ObjectBox 版本、UID 与备份，未确认结果不得重发 | 拒绝双缓存发布和历史回填。失败保留证据，原文与投影分开核对 |
| R48-04、07 独立边界 | reader 不反依赖 app，Nightmare 原执行器和命名空间、webtoapp:shell 独立，WebToApp 上游和来源锁只读，terminal 仅父仓引用 | 保留离线资产、许可和忽略输入。输入缺失暂停所需验证，不判源码问题 |
| R48-08 至 10 交接 | README 双语、历史记录、既有授权和来源不动。组件状态不进日志，禁放宽来源或主动加载内容 | 跨单写入、身份混用或验证缺席时停止对应交付，不删除旧记录 |

<a id="s7"></a>

## 7. 防退化制度与自动化守卫设计

1. **状态序列。** 偏好替身可控制首次发射、持锁、写入确认、取消和下一代。分别记录创建次数、已确认值、菜单显示与是否追加提示，禁止只看最终截图。用失败后下一代成功及旧读取迟到反证。只记枚举和次数。
2. **同源对照。** 同一声明经过 payload、parser、currentBody、dataTable、Markdown、语音清理、摘要及分支草稿，按行序、列序、单位、缺值和推荐列比较。原始声明保持不变，当前副本只允许交互参数变化。故意删闭栏、调换横坐标或翻转推荐索引时相应断言必须失败。已有 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerEngineTest.kt:99-135` 的矩阵样本同时给出 verdict，`apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerInteractionTest.kt:277-289` 也只检查末列和结论，故要加无结论对照。
3. **边界分组。** 同时覆盖 12/13 行、48/49 键、单观测与全缺失、0 与不可达、48 KiB 声明边界和 16384 码元状态界线。测试不创建页面，以无脚本普通文本及状态替身验证分流。`apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/ChatContentIntegrityTest.kt:47-72` 的摘要二次处理不泄露原负载仍是必守条件。任何新样例只在过滤器实际命中、零跳过且断言生效后才能记通过。

<a id="s8"></a>

## 8. 后续实测与 `verification_pending` 清单

下列命令均为建议，未执行。共同前提为后续获准在产品根验证，Android 工具链、私有构建输入及本地依赖就绪，相关工单已落地。Robolectric 夹具另需 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/ChatContentIntegrityTest.kt:13-14` 和 `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerInteractionTest.kt:48-49` 对应的 SDK 34、35。新增方法均尚不存在，拟建类见第 5 章。无匹配、跳过、缺输入不能算通过。仅用合成数据和本地替身，不运行实际网页。

| 编号 | 状态 | 前提与建议命令 | 样本、通过与失败标准 |
| --- | --- | --- | --- |
| V95-01 | verification_pending | 95-A 拟建类与延迟流，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.VisualPreferenceReadinessTest'` | 首发前及已存 false 时工厂计数为 0，缺键确认后和 true 可进入。任一次提前创建即失败 |
| V95-02 | verification_pending | 95-B 拟建可暂停存储替身，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.VisualPreferenceCommitTest'` | 关闭后等锁取消、提交中取消、失败回读遇新一代、两次切换及密度改写。最终提示与已确认值一致且取消传播。旧值回灌或错误当成功即失败 |
| V95-03 | verification_pending | 95-C 补终态矩阵，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.ChatContentIntegrityTest'` | 同一完整 JSON 加闭栏和去闭栏，另测 v2、残缺、超限。成功可读，其他保留相应非空状态，二次摘要不变。中断成表或输出原负载即失败 |
| V95-04 | verification_pending | 95-C 补字面对照，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.ChatContentIntegrityTest'` | 波浪线教学 viz、附说明、较长外栏、CRLF 及精确闭合反引号。仅最后一种合格协议投影，普通示例复制保真。误吞、误转或 widget 摘要展开即失败 |
| V95-05 | verification_pending | 95-D 补轴样本，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerDataTest'` | [1.004,1.003]、重复值、混合类别及 ±Double.MAX_VALUE。数据原序与单位一致、严格递增时保留实际间距。精度丢失、重排或非有限位置即失败 |
| V95-06 | verification_pending | 95-E 拟加方法，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerInteractionTest.heatmapEmptyDomain'` | 1 列和 7 列全缺失，另测全零和一真值。全缺失无数值图例，实零可读。出现虚构范围或漏掉 0 即失败 |
| V95-07 | verification_pending | 95-D 补两种形状，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerDataTest'` | 无 verdict、推荐 0/1/缺省、同名列、显式 data 与根冲突。两种复制和数据视图准确区分索引，缺省无标。误标或拼接根字段即失败 |
| V95-08 | verification_pending | 95-E 拟加方法，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerInteractionTest.mixRestoresFraction'` | 100.4→100 mL 和 20.05→20°C 分别可复位，改后复制当前值，复位后原摘要恢复。按钮消失或误改原文即失败 |
| V95-09 | verification_pending | 95-F 补缓存替身，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualDataIntegrityTest'` | 同键同正文先空模型再单任务时间轴并反向，换重复序号及变体。同类复用、异类隔离，时长数为 1。状态串用或调整抛错即失败 |
| V95-10 | verification_pending | 95-B 补双语样例，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.VisualAnswerEngineTest'` | 从两份提示提取 graph 数据，加相同合法头，均为 Ready。去掉 b 或复制节点 ID 均 Invalid。任一反向结果失败 |
| V95-11 | verification_pending | 95-F 汇合 95-C、D 的合成回放夹具，`.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.feature.chat.components.visual.VisualDataIntegrityTest' --tests 'com.kiyori.feature.chat.components.visual.VisualAnswerDataTest' --tests 'com.kiyori.runtime.extensions.plugins.visualanswer.ChatContentIntegrityTest'` | 第 3 章的 13 行筛选、48→49 淘汰、混水、退化截面、网格，另加 49152/49153 字节声明和 16384/16385 码元 JSON。边界内合法、超界拒绝，卡片当前与消息初值分离。截表、复活、跨聊天写回或单位改变即失败 |

### 可核验源码摘录

#### F95-01 · rememberChatMessageDisplayConfig 首发前的值

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt:86-88`

```kotlin
    val visualAnswersEnabled by displayPreferencesManager.enableVisualAnswers.collectAsState(
        initial = true,
    )
```

Flow 尚未给出持久值时即传入开启。首帧应区别尚未读出和读出后缺键。

#### F95-02 · setEnabled 的缓存发布

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:106-109`

```kotlin
        val generation = enabledGeneration.incrementAndGet()
        enabledCache = enabled
        notifyStateChanged()
        return writeMutex.withLock {
```

取消可发生在等锁阶段，届时缓存和监听者已看到请求值。确认前不得把该值当作提示词事实。

#### F95-02 · setEnabled 的取消路径

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:111-115`

```kotlin
                DisplayPreferencesManager.getInstance(ctx).saveDisplaySettings(enableVisualAnswers = enabled)
                Result.success(Unit)
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (error: Exception) {
```

锁内取消继续上抛是正确行为，但普通失败的回读不会在这条路径执行。验收需同时断言取消传播与缓存重新确认。

#### F95-03 · visibleReply 的 CodeFence 投影

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:48-51`

```kotlin
                is MarkdownSegment.CodeFence -> {
                    val value = when (part.language) {
                        VISUAL_FENCE_LANGUAGE -> formatVisualFenceAsReadableText(part.body, markdownTables)
                        WIDGET_FENCE_LANGUAGE -> "交互演示"
```

语言匹配即取 body，未先判闭合。终态未闭栏即使内部数据可解析，也不可生成成功表格。

#### F95-03 · formatVisualFenceAsReadableText 的解析结果

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:140-141`

```kotlin
        val spec = (VisualAnswerParser.parse(rawJson) as? VisualAnswerParseOutcome.Ready)?.spec ?: return ""
        if (!markdownTables) return listOf(spec.title, spec.summary).filter(String::isNotBlank).joinToString("。")
```

无法解析与版本不支持都被转为空。应保留可读状态，同时防止原声明流入摘要。

#### F95-04 · parseOpeningFence 的开符集

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:261-265`

```kotlin
        val ch = line[indent]
        if (ch != '`' && ch != '~') return null
        var run = 0
        while (indent + run < line.length && line[indent + run] == ch) run++
        if (run < 3) return null
```

识别两种开符有助于保护字面示例，但不能把它们都当作可视化协议入口。应把开符信息传递到消费侧。

#### F95-05 · parseLine 的数值和横轴标签

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:344-347`

```kotlin
            val d = (raw as? Number)?.toDouble() ?: raw?.toString()?.toDoubleOrNull()
            if (d != null && d.isFinite()) {
                xNums += d
                xLabels += formatCompactNumber(d)
```

一开始就生成紧凑字符串。严格递增检查失败后，仍需能取原始横坐标。

#### F95-05 · LineChart 的 dataTable

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:24-27`

```kotlin
        is VisualBody.LineChart -> VisualDataTable(
            listOf(xUnit.ifBlank { "X" }) + series.map { it.name.withUnit(unit) },
            xLabels.indices.map { i -> listOf(xNumeric?.get(i)?.number() ?: xLabels[i]) + series.map { it.values[i].number() } },
        )
```

xNumeric 为空时整列采用标签。验收比较单元原值和顺序，不能只数行。

#### F95-06 · InteractiveHeatmapView 的观测区间

`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt:688-690`

```kotlin
    val nonNulls = remember(body) { body.values.flatten().filterNotNull() }
    val minV = nonNulls.minOrNull() ?: 0.0
    val maxV = nonNulls.maxOrNull() ?: 1.0
```

过滤后空集生成两个默认端点。829–852 行图例需先确认存在有效观测。

#### F95-07 · ComparisonMatrixView 的推荐列

`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:508-513`

```kotlin
                body.columns.forEachIndexed { colIdx, colName ->
                    val isRec = body.recommendedColumn == colIdx
                    Surface(
                        modifier = Modifier.width(120.dp),
                        shape = EditorialTileShape,
                        color = if (isRec) palette.primaryBlueSoft else Color.Transparent,
```

渲染按索引突出推荐列，同名表头也可以区分。数据视图与导出应能还原这一判断。

#### F95-07 · ComparisonMatrix 的 dataTable

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:50-50`

```kotlin
        is VisualBody.ComparisonMatrix -> VisualDataTable(listOf("维度") + columns, rows.map { listOf(it.metric) + it.values })
```

制表只使用原列和行值。无结论时对调推荐索引不会改变当前表格。

#### F95-08 · WeightedMixCalculatorView 的 isModified

`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt:1283-1287`

```kotlin
    val isModified =
        abs(coldMl - body.coldMl) > 0.5 ||
            abs(hotMl - body.hotMl) > 0.5 ||
            abs(coldC - body.coldC) > 0.1 ||
            abs(hotC - body.hotC) > 0.1
```

小于阈值的真实参数变化也会进入计算和当前复制。复位可用性应与副本是否改变一致。

#### F95-09 · VisualAnswerSessions.session

`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerSession.kt:15-16`

```kotlin
    fun session(host: XmlRenderHostContext?, occurrence: Int, index: Int, content: String, body: VisualBody?) =
        entries.getOrPut(Key(host, occurrence, index, content)) { VisualAnswerSession(body) }
```

只有首次创建消费 body，查找不区分类别。应保留五项已有身份维度并区分空模型与原生声明。

#### F95-09 · VisualSandboxWebViewCard 的缓存入口

`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualSandboxWebViewCard.kt:105-108`

```kotlin
    val session = remember(sessions, host, occurrence, index, rawSource) {
        if (index < 0 || sessions == null) VisualAnswerSession(null)
        else sessions.session(host, occurrence, index, rawSource, null)
    }
```

有效索引且存在宿主缓存时，组件用原文和空模型进入相同查找。负索引分支不会触发这一复用。

#### F95-10 · buildSystemPromptSection 关系图数据

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:273-273`

```kotlin
            - `graph` 关系网络：{"nodes":[{"id":"a","label":""}],"edges":[{"from":"a","to":"b","label":"","directed":false,"style":"solid|dashed|dotted"}]}
```

片段列出 a，边还引用 b。双语片段均须自洽，不能放松端点校验。
