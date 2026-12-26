---
id: "94"
wave: 15
title: "长对话自有列表、窗口分页与滚动锚点"
category: "跨域可靠性与百篇总验收"
scope: ["apps/android/src/main/java/com/kiyori/feature/chat/components/", "apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt", "apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt", "apps/android/src/main/java/com/kiyori/feature/floating/", "apps/android/src/main/java/com/kiyori/platform/services/", "apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt", "apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt", "apps/android/src/test/java/com/kiyori/feature/chat/components/", "apps/android/src/test/java/com/kiyori/platform/services/core/", "docs/doc-src/contracts/ai_interaction.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-27"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 5
verification_pending_items: 11
---

# 94 长对话自有列表、窗口分页与滚动锚点

**先守住用户正在读的那一行。** 主聊天把当前窗口所有行放入可滚动的 Column，窗口浮聊使用官方反向 LazyColumn。自有列表有测试和配套重载，未发现生产正文调用。给自有列表增加补偿不能解决这两条路径的问题。优先让读取失败保留原窗口，撤销过期定位，再验证跨页的行身份和相对位置。

[证据范围](#scope94) · [路径](#path94) · [发现](#find94) · [工单](#work94) · [验证](#verify94)

<a id="scope94"></a>

## 1. 审计目标、范围、前置基线与扫描方法

本机 UTC+8 于 12 月 26 日开始，27 日完成。按两库 main 及上述 SHA 静态复核，工作目录位于 F 盘。以 `docs/doc-src/contracts/ai_interaction.md:24-28,42-50` 的成员身份、选择同步、失效与失败回执为准。42 行描述抽屉，不能把这条 LazyListState 合同套到聊天正文。只读 Git、rg 和 PowerShell 查签名、别名、调用、数据源和测试。没有执行脚本、构建、测试、设备交互、联网或读取真实聊天。下文数字为文本计数与示例推算。

| 前置证据 | 覆盖和本次界线 |
| --- | --- |
| 报告库 `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:1551-1560` B09、`work/20261226-blueprint-e-perf-apk/blueprint.md:19` | 旧项处理输入与建议订阅。本次仅查消息承载、边界和视口指令，不重算帧耗时。 |
| 报告库 `04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md:1252-1261` CLEAN-01、`work/20261226-blueprint-b-arch-deadcode/blueprint.md:1713-1721,2573,2600` | 视觉叶子 092–095 保留，S002、V020 是特定菜单符号。不能由入口零调用推导整包可删。旧 D 的 P02-02 是全屏主题。A、C 的进程和文档治理不授予布局写权。 |
| [14](14_compose_recomposition_and_stability.md) F14-05 → [46](46_synthesis_dedup_and_conflict_resolution.md) G109、[19](19_process_death_and_state_restoration.md) F19-08 → G150 | 全屏 MessageDisplay 与定位器筛选行键归 14-G，抽屉筛选归 19-J、61C。第 50 篇第 46 行只展开高优主组，G109 没有单独 W 仍保留 14-G 写权。本篇仅增 WINDOW 和主视口证据。 |
| [12](12_error_empty_loading_and_permission_ux.md) F12-02 → G090/W039，F15-01/02 → G113/114/W052，F28-01/03 → G213/215/W020 | 成员详情失败、提示可见期、回合提交和取消各由原单负责。这里查显示窗口的七个读取入口以及 UI 消费，W030 独占仓储。WebChat 43 的回合与协议只作兼容对照。 |
| [61](61_chat_archive_lifecycle.md) F61-03、63-C、70-B、73 的 F73-05/08、88 | 导入与单删冲突、绑定、摘要重放、菜单及视图事件、语音交接原案保留。这里查已有重复行的**读取**、分页和尺寸变化。95 的单卡渲染、会话资源和动作内容不在本篇。 |

<a id="path94"></a>

## 2. 现状量化画像与热点分布

`git ls-files '*.kt'` 共 8,329 项，`apps/android/src/main/*.kt` 2,433 项。以 `git grep -nE 'components\.lazy\b|RecyclerLazyColumn' -- '*.kt' ':!*components/lazy/*'` 排除实现与同包测试，外部只有下表三处导入。再查同包、别名、全部重载的调用者和 `ChatArea(`、`MessageDisplay(`。未把搜索命中当成执行次数，未证明反射、外部构建或未来接线不存在。

| 热点与分母 | 实际路径和排除项 |
| --- | --- |
| 自有包 50 个生产 Kotlin 文件、1 份说明。3 个同名入口、2 次包内转调、包外生产调用 0，同包测试 1 处 | `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/RecyclerLazyColumn.kt:385-406,415-431,443-458`，`apps/android/src/test/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchStateTest.kt:40-61`。外部 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollExtensions.kt:4-11,35`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:79,110-116,351-358`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt:30,46-50,160-168` 提供多种状态重载。只看 import 会误判。 |
| 主正文 1 个 ChatArea 调用点、1 条像素滚动链 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:452,473-474,600-601,1307-1335` 分开建正文与抽屉状态。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt:115-117,211-215,311-313,360-384,468,546` 两种头部布局复用正文。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:792-800,856-859,919,1025-1036` 逐行 key 后加间隔，向导航器传 ScrollState。抽屉 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt:507,2441`、定位弹窗 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:30-32,705,963-970` 另用官方惰性列表。 |
| WINDOW 正文 1 个官方 LazyColumn，FULLSCREEN 另有 2 个 MessageDisplay 调用点 | `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:244-246,721` → `apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:272-274` → `apps/android/src/main/java/com/kiyori/feature/floating/FloatingChatWindow.kt:67-68,99,196` → `apps/android/src/main/java/com/kiyori/feature/floating/FloatContext.kt:116,167`。`apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:16-20,106-118,186,395,704,737-742,802-819,920-929` 确认反向和 ComposeLazyListState 重载。全屏 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:627,714` → `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt:13,104-106`，单列排除。 |
| 6 类读取操作，3 个批量循环，5 个触发项为一页，最多 2 个逻辑页，单批 80 行 | `apps/android/src/main/java/com/kiyori/platform/services/core/CurrentChatWindowController.kt:15,24-34,146-165` 与 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:75,192-298,500-540,552-705,753-764,791-825`。`apps/android/src/main/java/com/kiyori/platform/services/core/ChatDisplayWindowPaging.kt:6-14,81-135` 从新到旧，仅 user、summary 计数，summary 自身即起页。多条 AI、工具或其他行不会增加触发数。 |
| 5 个关联测试文件，38 个 `@Test` 文本命中 | 在 app 的 test 与 androidTest 查 `ChatDisplayWindow\|DisplayPage\|LazyLayoutPrefetch\|ChatAutoFollow\|ChatScrollNavigator\|ChatRowsCache\|CurrentChatWindow\|RecyclerLazyColumn`。`apps/android/src/test/java/com/kiyori/platform/services/core/CurrentChatWindowControllerTest.kt:18-156` 14 项、`apps/android/src/test/java/com/kiyori/platform/services/core/CurrentChatWindowPrefixEpochTest.kt:45-253` 6 项、`apps/android/src/test/java/com/kiyori/feature/chat/components/ChatRowsCacheTest.kt:16-527` 15 项、`apps/android/src/test/java/com/kiyori/feature/chat/components/ChatRowsCacheBenchmarkTest.kt` 2 项、自有预取 1 项。含纯策略、基准与控制器反证，检索没有命中真实主屏跨页坐标断言或 WINDOW 换会话设备用例。 |

## 3. 制度性与根因诊断

### 从请求到行，再到坐标

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:354-374,607,930-963` 从主核心借用委托，浮窗经 `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:120,606-619,681,725-741` 使用所属核心。两宿主不应合并为同一可写选择。`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:102-112,145-189,301-353,753-764` 在发布前核取消及请求，只有最新侧记忆页数。全局选择用 collectLatest，独立窗口受初始化条件和本地选择约束。

`apps/android/src/main/java/com/kiyori/platform/services/core/CurrentChatWindowController.kt:74-89,118-143,168-184,201-248,258-304,317-323` 对 A→B→A 递增 revision，旧完成不能结束新加载。重试按对象身份原子认领。`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1821-1857,1879-1899` 同流对象也撤旧读，历史窗口不接收不属于本窗的新尾，正常追加持久化后刷标志。上述保护能拒绝过期结果，无法判断**当前**读取交回的空值是否来自异常，也不负责用户屏幕上某一行的位置。

### 自有列表的可复算对照

- **键迁移。** `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyList.kt:331-337` → `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListScrollPosition.kt:50-62,85,99-104,119-122` → `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutItemProvider.kt:94-108`。首项索引 60、偏移 18，30 一档、两侧各加 100，旧搜索区间 [0,190)，见 `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutNearestRangeState.kt:58-62`、`apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListItemProvider.kt:49-54`、`apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutKeyIndexMap.kt:64-66,76-92`。前插 5 个稳定键可找到 65，前插 150 个移到 210 就可能查不到并沿用 60，显式 request 清旧键。缩短越界还会在 `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListMeasure.kt:129-148` 收到末项偏移 0。不能把有限索引表解释为全局定位器。
- **高度和反向。** `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListState.kt:593-598,647-678` 仅在非前瞻完整重测、消耗绝对值不超 0.5、首键相同且偏移合法时补偿。例旧 offset −18、新 −7，差 +11，测量滚偏 7 加至 18，`apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListMeasureResult.kt:152-160` 将可见项减 11。若首键变化或新尺寸不容 18 就退出。`apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListMeasuredItem.kt:231-237` 反排放置为 H−offset−size，忽略额外视觉偏移，H=600、offset=0、行高 80→120，顶坐标 520→480、底仍 600。该式仅对自有代码推演。
- **预取撤销。** `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyListPrefetchStrategy.kt:157-172,196-211,230-234` 方向反转且候选变化时撤上次句柄。`apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchState.kt:547-552,607-629` 重入校验索引和已组合键，50 号原键 K 被插入挤走，暂停后续跑见新键就清理；首次尚无已组合键时读当时提供者。`apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/PrefetchScheduler.android.kt:224-232` 脱窗移除回调，不能等同于所有句柄已释放。既有测试第 85–100 行覆盖零预算、续跑和 apply 后取消，未覆盖换键、脱窗或重复取消。无生产接线证据，不报告现场预取泄漏。

### 主窗口与浮窗的演算

1. **页边界。** 按时间升序 U1…U11，每轮含一个 user 和其回复，无摘要。整段切成 [1]、[2…6]、[7…11]。从最新先向前扩至 [2…11]，再向前保留 [2…6] 得 [1…6]，向后保留 [2…6] 再接 [7…11]。若在 U9 前插 summary，新页从该 summary 开始，不能再按固定行差折算。`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:568-589,614-646` 向后只保留页数减一，原来仅一页且有更新时可无重合，必须预先区分这种情形。
2. **前插和裁头。** 以同一父坐标为准，旧行顶 y=148，scroll=112，屏内顶 36。向前补入净高 620 后 y=768，保持 scroll 使顶变 656，应在允许范围内取 732。向后裁掉同段则反算回 112。净高须计入加载栏、头尾提示、间隔和失败栏，见 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:793-828,919-939,1250-1259`。只改变行键不能移动 ScrollState。跨窗无共同键、主动跳转、拖动或切会话时禁止套用该差值。
3. **流式增高。** `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatAutoFollowController.kt:14-20,51-109,132-184` 对 3 倍密度容差为 72 px。最新、未拖动且允许跟随时，底 1000→1080 走 SNAP，1080→1300 走 SMOOTH。上滑离底暂停，向下进入容差且无新页才恢复。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:390-443,768-777` 另挡加载和显式定位。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:593-607` 按 chat 节流却只发 Unit，`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:858-915` 和正文分别有程序滚动标志，`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:443-468,639-647` 还可直滚旧 max。不能把一次动画成功当作最新窗口已经测量。
4. **反向窗口与重排。** WINDOW 的升序 [A,B,C] 反转成 [C,B,A]，插入更新提示后变 [提示,C,B,A]，B 从 1_B 变成 2_B，删除提示会再次迁移。若中间还有被过滤的 think，`apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:866-897` 以原列表总数倒推索引不再可靠，当前编辑回调为 null，故不推断误编辑。反向到底要求不能继续向索引零方向滚且首可见索引为零，`apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt:273-285` 已有此保护。存在更新页时，零号可能只是提示。
5. **等长换序。** [A,B,C,D] 中点在 B，改为 [A,C,B,D]，首尾和计数不变。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:378-412,471-473,1233-1251` 的 effect 仍可持旧列表，remember 却已为新列表生成状态。普通 HashMap 布局写入本身不会通知 snapshotFlow。即使时间顺序业务上不变，等长替换、收藏更新产生不等的新列表也需核对。该例是合成重排，未假设 DAO 会任意打乱时间序。

<a id="find94"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F94-01 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4306-4326,4350-4368,4422-4440,4467-4541`，`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:154-188,515-541,624-646` | 当前请求的范围读取失败可用空窗覆盖旧窗并清除双边界，标志查询失败可错误宣布已到末端，搜索失败可伪装零命中 | 读取异常在控制器前变成正常值 | 中 | R48-02/03/06，不能清历史、切选择或重放请求 |
| F94-02 | P2 | `apps/android/src/main/java/com/kiyori/platform/services/core/ChatDisplayWindowPaging.kt:81-119`，`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:192-231,244-265,278-298,336-353` | 长串无触发项时一次满批即交出半页，继续前翻拼成一整页后刷新又可缩回半页，定位与翻页所得范围不同 | 将临时批尾当历史尽头 | 中 | R48-02/07，保留两页、角色与摘要语义 |
| F94-03 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:19-27`，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatContentDao.kt:151-152,179-180,216-217`，`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:674-680,990` | 旧库同毫秒跨 LIMIT 的另一行可能永远不经正常翻页出现，点第二条还可能定位到第一条 | 时间范围游标和单值点击目标不能表达多行 | 高 | R48-05/06，DAO 和模型只读，歧义不写、不删 |
| F94-04 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:733-745,792-828,856-859,922-933,1250-1259` | 用户主动加载更早或更新页后，共同行位置随前方净高度改变，原始像素值可能指向另一段 | 只冻结跟随，未重建行内相对位移 | 中 | R48-02，不以索引替换失去的锚 |
| F94-05 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:413-417,431-433,446-476,1000-1014,1038-1058`，`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:521-524,685-705` | 定位重试已登记目标，若目标消失而当前窗非空，目标可能长期挡住两处自动对齐。反过来旧动画取消可清新目标 | 重试无结束回执，待跳转状态缺少操作身份 | 中 | R48-02/03，旧回调不得被新选择消费 |
| F94-06 | P1 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:756-773,822-835,920-933`，`apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt:170-208,217-229` | WINDOW 读旧页时可能立刻被带回最新，失败或实时更新后也可能再发 latest。手势回底可能不能恢复跟随 | 长寿命闭包持有初始布尔值，自动效果没有错误门禁 | 中 | R48-02/03，禁止失败后自动重试 |
| F94-07 | P2 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:733-743,756-767,788-818`，`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:600-601,858-869` | WINDOW 新回复、提示切换使未动消息换键。两宿主在组合存续期间切聊天可继承上一聊天暂停与位置 | 动态渲染序号入键，视口寿命宽于选择 | 中 | R48-02/05，不合并主窗与浮窗选择 |
| F94-08 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/README.md:5-9,18-23`，`apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/RecyclerLazyColumn.kt:385-406`，`apps/android/src/test/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchStateTest.kt:40-61` | 当前使用说明与直接调用图不符，可能把独立预取测试用作主聊天验收 | 迁移时事实缺少现行入口核对 | 低 | R48-08/10，保留来源、历史记录与自有实现 |
| F94-09 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:378-412,471-473,1233-1251`，`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:343-347,540-554,737-744` | 同数同首尾的中间更改后，导航标签可能回到末行或沿用旧序。陈旧锚还可能使最近项失配 | 状态重建、effect 重启及普通表清理使用三种判据 | 中 | R48-02，保留低频通知和原筛选逻辑 |

**01、02 的区分。** `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:259-290` 的变体装配本身也会失败。取消已单独抛出，普通异常却变成空列表或 false。例旧窗 [P,Q] 正在请求 R，若升序查询失败得到空，`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:639-646` 仍可提交 [Q]。定位预览成功后范围失败更直接，空集合经第 540 行提交，控制器第 294–299 行清两旗，随后才判目标不存在。相反预览本身失败会被当作无目标，导航器第 495–506、763–776 行已有 catch 却收不到异常。单指 UI 投影，磁盘丢失没有证据。

若读取全成功，另用一条 user 加 160 条非触发行，时间 1…161。整段只有一页，首次 desc 80 行得到 [82,161]，第 113–119 行为未闭合段也生成起点 0，因此 count=1 提前返回。OLDER 依次拼出 [2,161]、[1,161]，仍只一页。此时已有一页，最新侧 REFRESH 再取 [82,161]，原来读到的 1 退出窗口。普通刚好五次触发或遇到 summary 的完整块不必继续扫描。两页上限约束逻辑页数，不能据此承诺内存最多 160 行。

**03 的旧数据反例。** 79 条严格较新的行，随后两个 T，再一条更早的 R，均无触发项。倒序 80 行只取一个 T，下一批 `timestamp < T` 直接到 R，若没有 R，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:99-107` 的存在检查甚至不能指示剩下的 T。第 39–44 行按严格早于计数，两个 T 的 messageIndex 也相同。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatRowsCache.kt:303-329,464-489` 和 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt:23-27` 能区分同一投影内的 occurrence；向前补入同戳行后，原 occurrence 0 可变 1。`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:737-744` 另记完整键却仍择首项写入时间表。限定于存量重复行，不把正常新时间分配、跨会话同戳或 61 的写冲突重复立案。

**05、06 的结束条件。** 初次定位返回 false 有第 1048–1055 行条件清理。重试通过 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:936-941` 的 Unit 入口，目标已删除且时间在所有范围之外时，委托 finishLoad(false) 保持原内容，正文查不到目标在进入 finally 前返回。非空原窗仍在，后续放大 max 和开启跟随都遇到 pending 保护；发送事件另有路径，所以不称整个界面无法滚动。若不同跳转交错，旧 finally 未核身份。

浮窗的 `LaunchedEffect(scrollState)` 在首次 auto=true 时捕获这个普通参数。拖开使上游变 false 后，即便反向手势回到 0，旧闭包的 `!autoScrollToBottom` 仍不成立。另一个触发是内容可整窗容纳、无需拖动就能点更早，未暂停跟随便出现 hasNewer。若失效回执使 loading 从 true 变 false、hasNewer 仍为真，且这两个状态均被组合观察到，就可再次请求。主窗第 398–406 行已检查两种失败，不能外推到浮窗。这里只推演条件性重复读取，没有实测循环频率。

<a id="work94"></a>

## 5. 分阶段打磨与重构方案

文件名先核 [50](50_synthesis_execution_work_orders.md) 第 887、1036–1037 行及全路径，再检查已归档 51 起各篇第 5 章。65 第 70 行、73 第 78、84 行对正文与窗口都是调用证据。以下为后续施工界面，拟增文件尚不存在。每个文件只交一个人。上游差量不在本题开并行分支。

### 阶段一　先让读取结果有明确资格

- **94-A，窗口算法维护人，F94-01/02/03 → V94-01/02/03/04。** 独占 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatDisplayWindowPaging.kt`、拟增 `apps/android/src/test/java/com/kiyori/platform/services/core/ChatWindowRead94Test.kt` 和 `apps/android/src/test/java/com/kiyori/platform/services/core/ChatPaging94Test.kt`。给原切分器内部增加“起点经触发确认或确已读尽”判据，完整列表的 resolveDisplayPageRanges 语义不变。倒序扫到足够页首或真实 EOF 才交回，未闭合余段不参与提前退出。升序不能仅以当前块末端逆推相位，按同一修订从最近可证明的右边界（后续 summary 前或真实末端）逆算目标页。只滚动保留所需页的紧凑边界，最后按范围读目标正文。禁止每次拼批都重复分割整个已读前缀。全程可取消，极长单页若内存或等待不达标则停止交付，另核既有单页约束，不能暗裁正文。
- **只交 W030/61A 的 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt`。** 复用 4373–4385、4404–4420 行严格升降序，补齐上界、范围、预览及两侧存在性严格读。先消解边界 T，使用现有含端点范围 [T,T] 取全组，以整组替换批次边缘的部分 T，下一批才严格越过。用现有实体 messageId 在同一快照内确定组内顺序，透传只读来源对应关系，不改历史模型。全组重复跨越逻辑切点时按原分页规则在内存中切、携带组内位置；数据不足以唯一定位就拒绝精准跳转并显示原失败态，保留整组可读，禁止默认取第一条。`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:975,1004-1022` 共用预览和切页函数，保持其原签名与协议。
- **只交 63-C 的 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt`。** 先借请求，再做严格读、组边界和前后旗标确认，复核取消和消息修订后一次 apply。读失败只 finishLoad(failed=true)，目标无效不得先提交错误范围，取消继续抛出。已切到新选择时不能复活旧内容。沿用 `apps/android/src/main/java/com/kiyori/platform/services/core/CurrentChatWindowController.kt:125-129,146-183,317-323` 的认领和结束判据，不另设控制器。W030 与 63-C 必须先验异常、同戳及跨批对照，再允许 B/C 消费。回退先撤消费，再撤委托的严格读接线和切页变更，最后移除无人使用的内部入口，任何时候不回写旧库。

### 阶段二　主窗口的一次操作只消费一次布局

- **94-B，正文视口维护人，F94-03/04/05/07/09 → V94-04/05/06/07/08。** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatAutoFollowController.kt`、拟增 `apps/android/src/androidTest/java/com/kiyori/feature/chat/components/ChatViewport94Test.kt`。先把 B 图 S002 的独立核验交同一人在重定位后串入，受 R48-10 限制不得自动删。V020 及视觉叶保留。随后 14-G 先完成定位条目原始身份与筛选、自测 V14-06，再同一持有人接下述导航差量，最后 B 对接。95 只交单卡测量完成的断言，不能重写滚动。若接口需同步，以上变更同一候选原子验收。
- 复用正文原有完整行键表和跟随控制器。发起翻页先取可见且预期保留的一行，记录 `(选择代,操作序号,来源行,旧屏内顶,手势序号)`。对应窗口成功且该行在新布局中确认后，用同一坐标系执行 `scrollTo(clamp(newTop-oldScreenTop,0,max))` 一次，显式滚动期间登记程序来源。拖动、内容再次换代、失败、锚不唯一或出窗时到期，不拿旧索引找新行。明确回底优先撤销旧定位，等待最新窗成功、测量完成并无更新页再对齐，空窗释放意图。每次跳转单独标号，仅当前号可在拒收、未找到、失败、取消、关闭或完成时清理。重试在控制器实际认领后才关联目标。
- **只交 14-G 的 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt`。** 读取当前投影及当前锚表，中心用来源身份映射回新索引；按成员或几何变动合并发出一次布局就绪通知，清掉已退场完整键，避免每行每帧写 Compose 状态。列表内容变化不把中心直接重置为最后一项。筛选弹窗与正文同用可靠来源，底部点击只发送一次意图。**只交 W052 的 `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` 和 61C 的 `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt` 各自透传部分。** 选择代变化使旧 follow、动画和延迟回调失效，新会话沿用初次开启的跟随策略。原 Unit 流仅触发当前有效性复核，不另起竞争动画。重试带回原目标及终态，61C 只转发。失败按相反顺序撤正文接线、导航差量与透传，保留已过验的 14-G 和 B 基线，不能以撤销原菜单、筛选或单卡行为止损。

### 阶段三　独立验收反向窗口和自有列表

- **94-C，窗口浮聊维护人，F94-06/07 → V94-08/09。** 独占 `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt` 及拟增 `apps/android/src/androidTest/java/com/kiyori/feature/floating/FloatingViewport94Test.kt`。由所属核心的 getChatHistoryDelegate 读取原失败流，沿既有重试、关闭合同处理，只保留一种 latest 发起路径。加载更早先暂停，切换时按选择寿命重建滚动与手势观察，闭包通过 rememberUpdatedState 取当前跟随与边界。反排观察 canScrollBackward。按原顺序确认来源身份再过滤、倒序，用可保存的会话与行标识作键，提示独立前缀。回底等待同代消息与旗标就绪再滚 0。回退成对撤按钮和窗口适配，不触碰 FULLSCREEN、服务权限或语音。
- **94-D，自有列表证据维护人，F94-08 → V94-10/11。** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/README.md`、`apps/android/src/test/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchStateTest.kt` 和拟增 `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatWiring94Test.kt`。按 C/45 只更正当前消费者，保留 1.10.4 来源、许可、历史 ABI 说明与专项链接。补实际重载、有限键范围、变高和中途撤销守卫。回退限本次说明和断言，勿改 50 个实现文件或改换主屏组件。

## 6. 兼容性、风险与红线核对表

| [48](48_synthesis_redlines_and_compatibility_audit.md) 条款 | 必须保留及停线条件 |
| --- | --- |
| R48-01/05 | 自有 APK 0.1.0/1、自有库 0.1.0、com.kiyori、原 Gradle 命名空间与终端身份不动。Android Kotlin/Compose 路线、Rust/JNI、AIDL、路由、协议、兼容源集只读。有身份差异即撤。 |
| R48-02/03 | 服务控制器持消息、旗标、错误和请求资格，UI 只持本宿主临时阅读位置。选择、手势和操作代任一失效都不能越权发布。禁止用最新页替代定位失败或自动重发。 |
| R48-04/07 | reader 不反依赖 app，Nightmare 原命名空间、执行器、存储及 Foxlet 不动，webtoapp:shell 保持独立，上游及来源锁只读。terminal 只看父仓，离线输入不动，本机缺件不计缺陷。 |
| R48-06 | 不改 Room、ObjectBox 版本和 UID 备份，禁止重排存量记录、替换时间、裁剪正文、借显示页做摘要或回滚依据。歧义只阻止无法证实的单条操作。 |
| R48-08/09/10 | 不改双语根 README、上游许可、历史验收、CI 权限和发布设置。仅用合成样本，断言只记录匿名编号、方向、偏移和次数，禁止输出会话内容。旧路径变更先重定位，按第 5 章单写者串行撤回。 |

## 7. 防退化制度与自动化守卫设计

1. **数据对照。** 对同一冻结输入用完整列表从尾扫描得到参考页，再走分批读取。逐项比较原序身份、两端、页数、标志和目标成员，确保正反各遍历一次无遗漏。注入第 n 批、装配及旗标异常，对比提交前后消息和原请求资格。真实 EOF 才能接受空值，切走后不得连失败一起带回。无测试发现、失败样本只打印日志、把取消计成普通失败都拒绝。
2. **视口对照。** 在测试时钟下隔开请求、数据提交、布局完成、下一帧、拖动和释放。读取实际行相对滚动容器的坐标，未触边时误差至多 1 px，触边按 clamp 值，不以 lazy index 相等替代。程序滚动结束后的手势要能暂停、恢复，重试和切换只允许同代意图产生下一次对齐。额外验证不足一屏、超高单行、键盘和大字体重排。
3. **入口守卫。** 用当前调用图作为正例，变异样本分别把自有同名导入当调用、将渲染序号拼入稳定键、令状态闭包捕获首次常量、删除错误门禁。每个反例须被对应测试检出。若未来真正改接列表，先更新调用说明，再用同一设备用例验证新宿主。静态检查与自有组件测试均不能替换该证据。按 [49](49_synthesis_automated_guards_and_test_matrix.md) 收录实际执行数、跳过数及失败样本，不改选测脚本。

<a id="verify94"></a>

## 8. 后续实测与 `verification_pending` 清单

以下命令只供获准后在产品根执行。前提为锁定工具链、原有本地依赖和候选补丁齐备。94 后缀测试均为拟建，尚不存在。设备项另需隔离的已授权 Android 测试设备、合成聊天和测试专用可控时钟，依 `apps/android/build.gradle.kts:509,1764-1770` 原有 runner 与 Compose 测试入口。任何零收集、意外跳过或未到达目标分支均不得登记通过。

| 编号 | 状态 | 前提、对应工单与建议命令 | 样本及通过、失败标准 |
| --- | --- | --- | --- |
| V94-01 | verification_pending | F94-01/05，94-A，原控制器和前缀测试可用。`.\gradlew.bat :app:testDebugUnitTest --tests "*CurrentChatWindowControllerTest" --tests "*CurrentChatWindowPrefixEpochTest"` | A→B→A、替代读取、同流对象、重复失败与重试。仅同代可发布，旧 finally 不结束新加载；任一旧结果被接受即失败。 |
| V94-02 | verification_pending | F94-01，94-A，W030 与 63-C 严格读已接通。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatWindowRead94Test"` | 逐个令七入口及装配失败，另验真实空、取消。失败保留同代旧窗及双方标志，首次无内容显示失败，搜索有失败态；误清、自动重试或把取消记失败即拒。 |
| V94-03 | verification_pending | F94-02，94-A，批量源可控。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatPaging94Test*boundary*"` | 79/80/81/161 行、4/5/6 触发、连续摘要、无触发、多批右侧余段。首读、前后翻、刷新与完整切分一致，计数未闭合就停或刷新丢行即失败。 |
| V94-04 | verification_pending | F94-03，94-A/B，旧数据只用夹具。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatPaging94Test*duplicate*"` | 79 新行加两个 T 和 R，另设整组超 80、同戳跨页、异聊天同戳。逐行可读不重不漏，有可靠身份才定位，任何自动取首项或写回都拒。 |
| V94-05 | verification_pending | F94-04，94-B，装好分页夹具。`.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.components.ChatViewport94Test#prepend` | 重放 148/112/620 算例、双页逐出、无重合、读中拖动。重合保持屏内 36±1，边界按钳制值。无锚仍补偿或手势被覆盖即失败。 |
| V94-06 | verification_pending | F94-04/07/09，94-B，缓存与策略测试可用。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatRowsCacheTest"` | 流式尾补、重复时刻、前缀变化、3 倍密度 72/73 px 与小大增量。复用和跟随判决按既有预期，手势期执行跟随或旧行误复用即失败。 |
| V94-07 | verification_pending | F94-05/09，94-B 和 14-G，能阻塞定位及动画。`.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.components.ChatViewport94Test#locate` | 重试时目标删除、后点覆盖、同数换序、同戳歧义，随后 80/220 px 增高和显式回底。旧目标清理不伤新目标，中心随实测行，最新窗到位。误跳、卡住或回到旧 max 即拒。 |
| V94-08 | verification_pending | F94-05/07，94-B/C，两宿主可独立切换。`.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.chat.components.ChatViewport94Test#switchChat,com.kiyori.feature.floating.FloatingViewport94Test#switchChat` | A 暂停、B 同计数同戳、再回 A，交错旧动画与数据。新宿主按初始策略，旧意图与偏移未带入，浮窗本地选择独立。串用或错误同步即失败。 |
| V94-09 | verification_pending | F94-06/07，94-C，允许测试浮窗并控制 loading 可见帧。`.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.floating.FloatingViewport94Test#reverse` | 短窗点更早，长窗拖开再回零，插入 think、加载提示及新回复，制造 historyChanged 后等两次布局再手动回底。原消息键不变，失败期自动请求数 0，单次点击至多一次受理。抢滚或重复读取即拒。 |
| V94-10 | verification_pending | F94-08，94-D，原 Robolectric SDK 28 及拟补用例齐备。`.\gradlew.bat :app:testDebugUnitTest --tests "*LazyLayoutPrefetchStateTest"` | 0 预算、暂停换键、反向、越界、apply 后双取消、脱窗重挂。失效不续用，显式撤销释放一次，重新进入可正常预取。旧内容发布、泄漏或回调重复即拒。 |
| V94-11 | verification_pending | F94-08，94-D，已加入入口与独立布局对照。`.\gradlew.bat :app:testDebugUnitTest --tests "*ChatWiring94Test"` | 核 0 个生产自有正文入口、3 个外部重载文件和两条真实正文。独立夹具验 60→65、移出范围、显式 request、−18→−7 及反排变高。说明与接线相悖、超范围仍声称按键精确跟随或误认生产覆盖即失败。 |

### 可核验源码摘录

#### F94-01 · loadChatMessagesWindow 的异常值

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4363-4367`

```kotlin
                hydrateMessages(chatId, messageEntities)
            } catch (e: Exception) {
                if (e is CancellationException) throw e
                AppLogger.e(TAG, "按时间窗口加载聊天消息失败", e)
                emptyList()
```

取消会传播，其他失败返回空集合。必须分开验收真实空范围和装配异常。

#### F94-01 · revealMessage 的发布顺序

`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:540-541`

```kotlin
            applyCurrentChatDisplayWindow(request, revealedMessages)
            _chatHistory.value.any { it.timestamp == targetTimestamp }
```

先发布窗口再查目标，查不到返回 false 并不能撤销提交。

#### F94-01 · applyBoundaryFlagsInsideLock 的空窗分支

`apps/android/src/main/java/com/kiyori/platform/services/core/CurrentChatWindowController.kt:294-299`

```kotlin
        if (isEmpty) {
            this.hasOlderPersistedHistory = false
            this.hasNewerPersistedHistory = false
            _hasOlderDisplayHistory.value = false
            _hasNewerDisplayHistory.value = false
            return
```

空结果使两个持久标志和两个展示标志一起复位。要在进入该分支之前区分失败。

#### F94-02 · resolveDisplayPageRanges 的未闭合前缀

`apps/android/src/main/java/com/kiyori/platform/services/core/ChatDisplayWindowPaging.kt:113-118`

```kotlin
        if (!pageClosed) {
            pageStartIndex = 0
            cursor = -1
        }

        pageStartIndicesNewestFirst += pageStartIndex
```

对完整数据应保留余段，暂存满批时同一行为尚不能证明已读完。

#### F94-02 · collectOlderDisplayPagesBefore 的返回点

`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:253-257`

```kotlin
            collectedMessagesDesc += batch
            val currentAscendingMessages = collectedMessagesDesc.asReversed()
            if (countDisplayPages(currentAscendingMessages) >= pageCount) {
                return takeNewestDisplayPages(currentAscendingMessages, pageCount)
            }
```

取一页时任一非空批都已有至少一个起点。需另验该起点是否真由触发项或数据尽头确定。

#### F94-03 · MessageEntity 的键与联合索引

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:19-23`

```kotlin
        indices = [Index("chatId"), Index(value = ["chatId", "timestamp"])]
)
data class MessageEntity(
        @PrimaryKey(autoGenerate = true) val messageId: Long = 0,
        val chatId: String,
```

物理主键和时间索引分离，不能仅凭索引推定同一会话毫秒唯一。实体声明只读。

#### F94-03 · ChatContentDao 的排他上界

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatContentDao.kt:216-217`

```kotlin
            " WHERE chatId = :chatId AND timestamp < :beforeTimestampExclusive" +
            " ORDER BY timestamp DESC LIMIT :limit"
```

切到同戳组中间后，严格上界会排除尚未读出的同组行。保留原查询合同，在仓储读侧闭合组。

#### F94-03 · ChatScrollNavigator 的目标映射

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:674-678`

```kotlin
            onJumpToMessage = { targetTimestamp ->
                showLocatorDialog = false
                val targetIndex = chatHistory.indexOfFirst { it.timestamp == targetTimestamp }
                if (targetIndex >= 0) {
                    onJumpToMessage(targetIndex)
```

点击回传时间，窗内取首次匹配。定位器行键独立稳定后仍需验证目标身份。

#### F94-04 · ChatArea 的更早页点击

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:817-821`

```kotlin
                            .clickable {
                                onAutoScrollToBottomChange?.invoke(false)
                                if (!isLoadingDisplayWindow) {
                                    onLoadOlderDisplayWindow?.invoke()
                                }
```

先暂停跟随再请求。点击本身没有保存保留行相对视口的位置。

#### F94-04 · ChatMessageRowHost 的测量来源

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:1253-1258`

```kotlin
                onAnchorPositioned(
                    row,
                    ChatScrollMessageAnchor(
                        absoluteTopPx = coordinates.positionInParent().y,
                        heightPx = coordinates.size.height,
                    ),
```

保存的是父坐标和高度。跨布局要扣除对应滚偏，不能直接把绝对顶当旧屏内顶。

#### F94-05 · ChatArea 的重试入口

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:1003-1008`

```kotlin
                                if (selectionReadFailure != null) {
                                    onRetrySelectionRead?.invoke(selectionReadFailure)
                                } else if (failure != null) {
                                    failure.targetTimestamp?.let { pendingJumpToMessageTimestamp = it }
                                    onRetryDisplayWindow?.invoke(failure)
                                }
```

选择错误与窗口错误已有区分。后者在受理前登记了定位目标。

#### F94-05 · 显式定位提前返回

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:453-457`

```kotlin
        val targetTimestamp = pendingJumpToMessageTimestamp ?: return@LaunchedEffect
        val targetIndex = chatHistory.indexOfFirst { it.timestamp == targetTimestamp }
        if (targetIndex < 0) {
            return@LaunchedEffect
        }
```

找不到目标时还没进入负责清理的 finally。需用同代终态区分等待与目标已不存在。

#### F94-05 · ChatArea 的 maxValue 跟随门禁

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:413-417`

```kotlin
        snapshotFlow { scrollState.maxValue }
            .distinctUntilChanged()
            .collectLatest { maxValue ->
                if (latestMessagesCount > 0 && pendingJumpToMessageTimestamp == null) {
                    autoFollowController.followToBottomIfAllowed(
```

遗留待跳转会阻断这里的高度跟随。第 431–433 行也有同样限制。

#### F94-06 · ScrollToBottomButton 的 ComposeLazyListState 收集器

`apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt:173-176`

```kotlin
    LaunchedEffect(scrollState) {
        var lastIndex = scrollState.firstVisibleItemIndex
        var lastOffset = scrollState.firstVisibleItemScrollOffset
        snapshotFlow {
```

仅以状态对象作键，未随普通布尔参数变化重新捕获。手势源是动态状态，需分别核对。

#### F94-06 · 反向回底的跟随判断

`apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt:200-205`

```kotlin
                        val isAtBottom =
                            scrollState.isAtBottom(reverseLayout = reverseLayout) &&
                                !hasNewerDisplayHistory
                        if (isAtBottom && !autoScrollToBottom) {
                            onAutoScrollToBottomChange(true)
                            showScrollButton = false
```

判断读取了进入 effect 时的两个参数，须让下一次手势看到新的跟随与边界状态。

#### F94-06 · ChatMessagesView 的自动最新请求

`apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:768-772`

```kotlin
        if (autoScrollToBottom && hasNewerDisplayHistory && !isLoadingDisplayWindow && chatCore != null) {
            chatCore.showLatestMessagesForCurrentChat()
        } else if (floatContext.messages.isNotEmpty() && autoScrollToBottom) {
            scrollState.animateScrollToItem(0)
        }
```

这个分支判断加载却未看原控制器的失败。错误仍有效时不得再启动自动 latest。

#### F94-07 · WINDOW 的消息键

`apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:809-814`

```kotlin
            itemsIndexed(
                items = renderItems,
                key = { renderIndex, item ->
                    when (item) {
                        is com.ai.assistance.operit.data.model.ChatMessage -> "${renderIndex}_${item.timestamp}"
                        FloatingLoadOlderItem -> "floating_load_older_history"
```

新增首部提示即可改变 renderIndex。应使用来源身份，并保留提示专用键。

#### F94-07 · ChatMessagesView 的倒序和状态寿命

`apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:737-742`

```kotlin
    val scrollState = rememberLazyListState()
    val messagesCount = floatContext.messages.size
    val displayMessages =
        floatContext.messages
            .filter { it.sender != "think" }
            .asReversed()
```

过滤与倒序发生在显示侧。该状态未以本地聊天选择分区，换会话和同会话补页需分开验。

#### F94-08 · RecyclerLazyColumn 的状态类型

`apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/RecyclerLazyColumn.kt:385-389`

```kotlin
fun RecyclerLazyColumn(
    modifier: Modifier = Modifier,
    state: LazyListState = rememberLazyListState(),
    contentPadding: PaddingValues = PaddingValues(0.dp),
    reverseLayout: Boolean = false,
```

同包 LazyListState 只证明入口存在。须结合实际传入状态和调用点确认宿主。

#### F94-08 · 主正文 Column 的真实修饰符

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:792-797`

```kotlin
        Column(
            modifier =
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = horizontalPadding)
                    .verticalScroll(scrollState)
```

主正文使用 verticalScroll，正文逐行组合在第 856 行开始。独立预取测试无法替代这里的滚动验收。

#### F94-08 · 自有预取执行时的换键保护

`apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchState.kt:624-629`

```kotlin
            val key = itemProvider.getKey(index)
            if (keyUsedForComposition != null && key != keyUsedForComposition) {
                // key for the requested index changed, the request is now invalid
                cleanUp()
                return false
            }
```

已有组合的键不匹配时会清理并停止。单独验证此路径，不把它当成浮窗的运行证据。

#### F94-08 · LazyLayoutPrefetchStateTest 的直接调用

`apps/android/src/test/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchStateTest.kt:60-62`

```kotlin
        view.setContent {
            RecyclerLazyColumn(state = state) {
                items(100) { index ->
```

同包测试是真实调用者。其场景未接主屏的翻页、回底与选中聊天。

#### F94-09 · ChatScrollNavigator 的当前行状态

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:378-380`

```kotlin
    var currentMessageIndex by remember(chatHistory) {
        mutableStateOf(chatHistory.lastIndex.takeIf { it >= 0 })
    }
```

列表不相等即可重建状态并取末项。其生命周期与下面收集器的键集不同。

#### F94-09 · 中心位置收集器的重启输入

`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:393-398`

```kotlin
    LaunchedEffect(
        scrollState,
        viewportHeightPx,
        chatHistory.size,
        chatHistory.firstOrNull()?.timestamp,
        chatHistory.lastOrNull()?.timestamp,
```

等长且首尾不变时这组键不会变化。测量完成后需按当前投影与当前行身份重新计算中心。
