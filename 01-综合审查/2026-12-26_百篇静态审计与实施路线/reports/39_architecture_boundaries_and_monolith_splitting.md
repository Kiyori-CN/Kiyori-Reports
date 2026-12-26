---
id: "39"
wave: 8
title: "剩余 177 条长尾架构违例与 Top 30 巨石文件同包拆分（增量深挖）"
category: "架构边界与代码质量"
scope: ["apps/android", "apps/antigravity-runtime", "apps/codex-runtime", "libraries", "tools", "buildSrc", ".agents", "config/architecture", "ci/script/check_architecture_boundaries.py", "ci/test/test_architecture_boundaries.py"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-b-arch-deadcode-log", "20261226-wave0-deadcode-arch-docs"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 3
verification_pending_items: 10
---

# 39 剩余 177 条长尾架构违例与 Top 30 巨石文件同包拆分（增量深挖）

## 1. 审计目标、范围、前置基线与扫描方法

**先保留现有拒绝结果，按责任和行为证据逐项消账。** 历史 A5r 的 111 处引用在当前树均能按原行定位。另 66 条属于契约、摘要或集合差异。前者包括公开类型与仅见导入的情况，后者包括真实语义冲突和旧规则误判。当前缺少重新运行检查器的结果，无法把 177 当成今天的失败总数。全仓跟踪 Kotlin 源文件中有 383 份超过千行，Top 30 里只有 13 份进入本轮自有应用拆分候选。未进行产品改动。

### 1.1 既有基线覆盖范围与本次增量

- 报告库 `10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md` 与 `_catalog/20261226-blueprint-b-arch-deadcode-log.json:8` 记录的是 `68fc7760d3534b1aef3dce568ac951cba609ddd8`。`work/20261226-blueprint-b-arch-deadcode/blueprint.md:245–278` 中，728＝618 直接边＋44 继承计数＋66 其他契约。B 前七批 A6、A1、A2、A3、A4、A5i、A5u 预计减 44＋206＋95＋81＋96＋16＋13＝551，其中接线 206、拟细化规则 301、失效登记 44。**未执行，不能把任何一项记成本轮收益。**
- B 同文 998–1121、2212–2551 已给方向及 A5r 行表。`work/20261226-wave0-arch-deadcode-docs/plan.md:87–107`、1657–1737、1738–1849 已有分批思路、旧诊断和大文件定位。本轮把历史原号、当前调用及声明、不能直接断开的签名、责任 PR 和失败条件连在一起。第 5.2 节逐项列 A5r，第 5.3 节列 A7–A9，第 5.4 节列 M01–M30。旧号保留空档，B 前七批不再列项。
- 静态对照两库 `AGENTS.md` 与产品 `CONTEXT.md`。关键依据为 `docs/doc-src/contracts/toolbox_workbench.md:81–82` 的双库与导航代次、`docs/doc-src/contracts/browser.md:3` 的共享会话、`docs/doc-src/contracts/ai_execution.md:3` 的权限委派、`docs/doc-src/contracts/product_shell.md:136–137` 的配置与来源返回、`docs/doc-src/contracts/platform_storage.md:30` 的路径所有权、`docs/doc-src/contracts/webtoapp_packaging.md:19` 的构建边界及 `docs/doc-src/contracts/legado_md3_reading.md:17` 的阅读呈现约束。

### 1.2 可复核口径

1. 只读文本、rg、git grep。以 `git grep -l '^' HEAD -- '*.kt'` 的 8,328 个非空路径并入 `git grep -L '^' HEAD -- '*.kt'` 的 1 个空文件。对基线工作树逐文件取 UTF-8 `ReadAllLines().Length`，含注释、字符串及空白行，CRLF 计一次，末尾换行本身不另造一行，连续换行之间的空行计数。严格大于 1,000，行数降序，同长路径升序。父仓 gitlink 看不到终端内部，未纳入。跟踪的参考样例、测试、上游原件与兼容源码均计数，未将其视为等量交付代码。
2. 将 B 的源段和目标缩写展开到完整路径和限定名，逐行比对，再按包声明、类型、扩展函数、资源或构建来源交叉查找。`ci/script/check_architecture_boundaries.py:1219–1254` 把 import 和全限定表达式分开，星号处正则止于末点。第 5.2 节保留原拼法。另见行是同文件词法定位，非编译器解析结果。编号与定位变化分开记录，同目标不同位置各保留。
3. A7–A9 用当前锁文件、调用、符号、路径及集合交叉核对。字面量按检查器 47–62、1070–1076、1718–1748 的五棵树、文本后缀和排除目录，仅取跟踪文本。导入按显式项目根统计，主题含兼容源码，语义色另含测试。对明确按 LF 归一的文件作文本 SHA-256 静态比对，表中只给前十位便于对账。未复现 Manifest 语义规范化、移动专用归一、完整词法遮罩和依赖引擎。未运行脚本、构建、测试或设备验证，未读取终端子仓或将缺失的本地构建输入列为问题。

## 2. 现状量化画像与热点分布

| 父仓路径 | 跟踪 .kt | 超千行文件 | 这些文件物理行 | Top 30 文件 | Top 30 行 |
| --- | ---: | ---: | ---: | ---: | ---: |
| apps/android | 3891 | 242 | 447134 | 15 | 66768 |
| libraries/webtoapp | 1351 | 61 | 159530 | 10 | 77562 |
| libraries/nightmare | 457 | 23 | 55672 | 3 | 21663 |
| libraries/reader（含空文件 LabConfig.kt） | 2506 | 57 | 85275 | 2 | 7399 |
| 其余父仓目录，含 .agents/skills 的 5 份参考输入 | 124 | 0 | 0 | 0 | 0 |
| 合计 | 8329 | 383 | 747611 | 30 | 173392 |

应用 242 份分为 main 214、compatibility 19、test 9。全部 383 份中 14 份路径含 test 或 androidTest 源集。`libraries/reader/app/src/main/java/io/legado/app/ui/widget/recycler/DragSelectTouchHelper.kt` 正好 1,000 行，不入表。Wave 0 的 389 份含 7 份 Java，原 Kotlin 382。跨表新增的是 `libraries/reader/app/src/test/java/io/legado/app/ui/theme/ReaderPresentationTest.kt:57` 的 ReaderPresentationTest，现 1,005 行。Top 30 名次和物理长度与原表一致。`git grep -c '^'` 对 StringsA、C、D 末尾空白行各少计一行，不能作为最终长度。第 31 名 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt` 为 3,405 行，与第 30 名相差 41 行。长度只衡量审阅体量。

| 原批次 | B 对象数 | 当前静态定位 | 分布与决策依据 |
| --- | ---: | --- | --- |
| A5r | 111 | 45 份源、105 个不同目标拼法，111 同行，0 移行，0 源路径丢失 | 102 次 import、9 次全名。ARCH002/003/004/005 分别 78/3/1/29。变量页 16、AiScreens 12、对话外观 8、题库管理 7，共 43 |
| A7 | 20 | 1 清单、4 字面量、2 旧登记、7 现行调用、6 文件锁 | 两个旧调用路径均已缺席。6 个关键文件摘要均不等，未经迁移与回滚实测不得换锁 |
| A8 | 18 | 018/020/021/022 各 1，024 两条、026 一条、027 九条、028 两条 | 首页旧 5 符号及 3 测试导入与新实现脱节，账户网页是新增退出类型消费点 |
| A9 | 28 | 040/041/042/043/046/050 分别 5/3/11/2/3/4 | 旧浏览器主题前缀造成联动误报，主题解析器导入同数异集，旧日志消费 4 文件 |

**反证。** B609、B612 只找到导入名，仍有推断值和账号调用，不能据此删除协议类型。B580、B581 同一类型两处出现但当前读入口主动清旧文件并返回空，写入口同样只清理。B726 报内容未渲染，实际具名传入。三类情况分别需要编译证明、保留签名、修正规则与契约的比对方式。没有从计数推导运行缺陷、耗时或包体收益。

## 3. 制度性与根因诊断

1. **路径职责和事实所有者没有一一对应。** `ci/script/check_architecture_boundaries.py:2177–2247` 精确文件优先，其次最长路径，同级歧义报错，禁根检查先于正向集合，旧边按三元键计次。改目录、换全名、拆出新文件都可能转移诊断。评审缺少按调用用途区分“只读投影、授权命令、装配、稳定 ABI”的证据。
2. **迁移快照与行为契约混在一个输出中。** 例如 `ci/script/check_architecture_boundaries.py:1439–1446` 用同一段拼接文本同时检查主题参数和 content。局部变量名或色板来源一变，后者也会报警。`ci/script/check_architecture_boundaries.py:2404–2431` 的字面量和摘要能提示漂移，但不能替代旧库恢复、错误传播与权限断言。
3. **拆分风险取决于提交点。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1851` 先占锁校验题位，再在状态库事务中判题。`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2057` 在对话锁内重读快照范围。把判定、写入和发布分别交给不同对象会使旧状态越过锁或代际。词典、原版执行器、第三方来源与自有手写门面的准入也应分开。
4. **同文件有多个拟议改动。** 例如 A4 改设置装配、A5r 仍有页面边、A8 还锁消费者。若每组都刷新快照，先合并的 PR 会掩盖后续回归。先冻结完整原始多重集和调用契约，按实际文件合单，最后审查差量。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F39-01` | P1 | `apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt:46` 的 BuiltInPlan.profile，`apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:561` 的 readCodexRateLimits | 能力层与运行时类型相互牵引，照搬投影会改公开签名或重启已停用全局额度写入 | ABI 与运行态混用 | 高 | 需兼容设计 |
| `F39-02` | P1 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1873` 的 ConversationTools 转型，`apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:152` 的 onRunSettled | 结算绑定具体处理器，装饰或替换后可能不再执行清理 | 生命周期命令缺少明确契约 | 高 | 需保持审批与租约 |
| `F39-03` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:545` 的 closeActiveInstanceForMaintenance，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1402` 的 CURRENT_SCHEMA_VERSION | 题库维护与恢复耦合，六处摘要变化不能由批量换锁证明兼容 | 数据维护证据不足 | 高 | 需兼容设计 |
| `F39-04` | P1 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:290` 的 commitDualStoreEnvironmentEdits，`apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:132` 的 viewModel | 设置页跨域了解部分提交和实例键，粗拆易丢草稿或新建第二实例 | 编辑会话和显示协议未分离 | 中 | 需保持唯一状态 |
| `F39-05` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1958` 的 applyAnswerInsideTransaction，`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2637` 的 persistStreamingSnapshot | 超长文件混合投影、事务与完成发布，按行拆分可能跨越确认点 | 缺少锁和提交边界验收 | 高 | 需保事务与代际 |
| `F39-06` | P2 | `apps/android/src/main/java/com/kiyori/app/ai/navigation/AccountWeb.kt:102` 的 MINIMIZED_INDICATOR，`apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:846` 的 WeatherConditionIcon | 移动期导入、旧首页符号和实际消费者不一致，可能为过检恢复旧实现 | 快照漂移 | 中 | 需保路由 |
| `F39-07` | P2 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:17` 的 content，`ci/script/check_architecture_boundaries.py:1445` 的 expected 前缀 | 渲染槽与旧配色绑定，独立误报遮住真冲突，其他集合还出现同数异项 | 校验粒度 | 中 | 否，视觉需裁决 |
| `F39-08` | P2 | `libraries/nightmare/build.gradle.kts:12` 的 sourceLock，`libraries/webtoapp/build.gradle.kts:13` 的 sourceLock | 把所有超长文件纳入同一整改指标会诱发改写上游输入和兼容门面 | 来源准入缺位 | 低 | 需冻结 |

### 4.1 P1 的证据边界和处理顺序

- F39-01。`apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt:44–46` 暴露运行时类型，直接改为 internal 输入会造成可见性或签名问题。先在内部调用端逐字段对照，再决定能否完全撤边。`apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:561–571` 原同步清理是保护，保留未过的两条全名诊断比恢复全局存储安全。
- F39-02。`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1866–1882` 已有 CAS、关闭租约、取消作用域和独立异常隔离。风险仅成立于有 activeRun 且处理器不再是该具体类。抽取动作仍在同一关闭路径，旧 sessionId、hostEpoch 和 stop/close 分流必须等价。
- F39-03。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:221–224` 对题库文件以读写模式打开，545 的关闭针对维护。移除依赖前要同时验备份一致性与恢复排他。`apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:51` 已有交换事务，本轮只要求逐失败点证明，不增第二套恢复器。
- F39-04。`apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:289–318` 先后调用两路比较并写入，PartialFailure 会推进成功部分基线。不能改为一个 Boolean 或对全部键盲重试。`apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:133` 的键包含空间 ID，须保持同一 ViewModelStoreOwner 与键。
- F39-05。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:111` 的 createSessionOnMain 与 4376 的 closeSession 仍作用于共享实例。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:221` 的 getSharedInstance 位于第 73 名、2,371 行的门面内，虽未进 Top 30，M17、M19 仍须受它约束。M27 内部下载、M13 聊天写入、M30 持久化与完成须分别验证既有锁、事务和发布顺序。没有证据表明当前已发生重复执行。

## 5. 分阶段打磨与重构方案

### 5.1 阶段、责任与文件独占

**Phase 1（低风险快赢）**。先在独立审计工单保存 B 原号到候选树的差量和旧行为反例，不改任何规则。B609、B612 仅作为两份文件内的导入候选，先独立编译和回放实际账号路径。B037 仍有 Step、Operation，B580/581 仍在公开签名，两者均不能按此法处理。M09、M17、M18、M24 优先只提取无状态计算，逐文件过语义与路径检查。V39-01、02、08、09 先建立对照。

**Phase 2（核心治本）**。先定义只读输入、动作和原有失败分支，再在原宿主注入，最后切换消费端。每个责任代码是一份文件边界，下表路径为拟议新增落点或沿用 B 的设计，均未实现。第 5.2 节源文件列是实际编辑集合，目标声明列原则上只读。需要改装配点时由其唯一归属单提供槽，消费单不改装配点。新文件不自动获得导入权限，当前角色若不支持该接口则拆分输入或继续阻塞。V39-03 至 08 逐域验收。

| 责任代码与负责人 | 专属落点或接口草案 | 必须保留的事实 |
| --- | --- | --- |
| NAV · 设置导航 | `apps/android/src/main/java/com/kiyori/integration/ai/settings/AiSettingsDestinations.kt`、`apps/android/src/main/java/com/kiyori/integration/ai/settings/WebAppearanceEntry.kt`、`apps/android/src/main/java/com/kiyori/integration/ai/accounts/AccountBrowserLayer.kt`，传原签名内容槽 | sealed Screen、routeId、来源、浏览器释放方式 |
| PERM · 权限 | `apps/android/src/main/java/com/kiyori/integration/ai/settings/PermissionPresentation.kt`，`observePolicy()` 和原决策回调 | ToolPermissionSystem 单例和原权限顺序 |
| AUTH · 账号 | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/AntigravityStepProjection.kt`，按注册标识和 epoch 投影操作 | 连接、登录、配额事实均仍在原 owner |
| FILES · 文件与文档 | `apps/android/src/main/java/com/kiyori/integration/ai/files/FileSurfaceSlots.kt`，接文件页、文档和抽屉内容槽 | 主进程会话、目录、授权与调用结果 |
| TOOLS · 工具箱 | `apps/android/src/main/java/com/kiyori/integration/ai/settings/ToolboxSettingsSlots.kt`，只读目录和偏好 | ToolboxPreferences 持有排序与空列表 |
| HIST · 浏览器与壳手势 | `apps/android/src/main/java/com/kiyori/capability/browser/presentation/HistorySelection.kt` 给键和记录视图，手势由原宿主传 `isClaimed()` | 不存第二份历史，手势不写浏览器状态 |
| ENG · 引擎装配 | `apps/android/src/main/java/com/kiyori/capability/engines/RuntimeInputs.kt`、`apps/android/src/main/java/com/kiyori/capability/engines/FrozenInferenceInput.kt`、`apps/android/src/main/java/com/kiyori/runtime/engines/acp/BoundedBodyReader.kt`、`apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt` | 只传冻结字段及命令，保有界读取、真实根与批准链 |
| QUOTA · 额度 | `apps/android/src/main/java/com/kiyori/capability/engines/QuotaProjection.kt`，区分完整与增量更新 | 原 reducer 唯一归约，EncryptedQuotaStore 按来源落盘 |
| LABEL · 扩展分类 | `apps/android/src/main/java/com/kiyori/ui/components/extensions/CategoryVisuals.kt`，只收文本和色值 | 旧扩展符号仍按原签名委托 |
| BOX · 沙盒 | `apps/android/src/main/java/com/kiyori/integration/ai/engines/SandboxStorageProjection.kt`，原 DTO 到显示记录、受限命令 | 仅原 IPC 连接执行，命令与 UI 不互持 |
| MEM · 记忆 | `apps/android/src/main/java/com/kiyori/integration/ai/settings/MemorySettingsSlots.kt`、`apps/android/src/main/java/com/kiyori/ui/components/MemoryLabels.kt` | 同空间原生命周期，存储、复核留原仓储 |
| READ · 宿主桥接 | `apps/android/src/main/java/com/kiyori/integration/ai/ReaderPresentationSlots.kt`，宿主提供外观、提示和内容 | reader、nightmare 原模块只读，不导入宿主 |
| APPEAR · 对话外观 | `apps/android/src/main/java/com/kiyori/integration/ai/settings/ChatAppearanceSlots.kt`，透传同一草稿和保存动作 | 原角色目标校验和返回，禁止新建偏好 |
| ENV · 环境编辑 | `apps/android/src/main/java/com/kiyori/integration/ai/settings/EnvironmentEdits.kt`、`apps/android/src/main/java/com/kiyori/ui/components/settings/environment/EnvironmentGroups.kt` | 编排沿用两路 CAS，UI 只管草稿和局部展开 |
| QB · 题库 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionManagementProjection.kt`，原宿主把绑定后的值与回调交给 UI | Workspace 唯一持有，测试保密与维护排他 |
| M、DB、WE、SC · 清单、持久化、天气、屏控 | 仅评审第 5.3 节对应事实和给出测试证据，各自不直接改锁 | 数据方案与兼容输入冻结，保留旧键迁移 |
| SHELL、STYLE、LOG、PATH · 壳、主题、日志、存储 | 逐项提供行为夹具，统一由下述门禁单审查快照 | 组件身份、样式、脱敏和历史路径不变 |

**接口收口次序。** ENG 先让现有装配端提供 `WorkspaceBoundaryReader.getRoot/getMount/findMostSpecificBoundaryFor/verifyRemoteHostFingerprint`，底层仍调 `apps/android/src/main/java/com/kiyori/data/engines/WorkspaceRootRepository.kt:22`。读取器提供 `parseContentLengthHeader(String?): Long?` 和 `readBytes(InputStream, Long, Int): ByteArray`，延用原拒绝语义。建议为既有内部关闭路径传 `settleRun: (RunId) -> Unit`，只在原生效条件触发，宿主依次尝试清理和结算并分别记录脱敏失败。公开构造器及稳定数据类不加必填参数。ENV 以 `commit(edits)` 返回逐分支映射及成功键，草稿基线由原会话推进。QB 只给管理页 `onPreview(raw)`、`onSubmit(input)` 与不可变行，禁止 UI 得到连接对象。

**Phase 3（长尾清债）**。M12、M13、M19、M20、M22、M23、M27、M28、M30 按第 5.4 节单文件委托推进。A7–A9 只在行为证据齐备后按原号给最小锁差，不能通过替换整份清单过关。13 份自有文件之外的 17 份仅保留来源设计，未解决的兼容依赖继续列为阻塞。其余 353 份按持久化、跨进程和发布点风险评审，不设机械行数达标目标。V39-09、10 复看完整候选树。

### 5.2 A5r 逐项清单

下列 111 行对应 B 原号。证据列的首个行号即原号行与本次实见行，所有目标原拼法都在。B037 列举包内 Step 声明作为使用证据，B565 指向字符串输入，B582 指向 BuildConfig 生成配置。出现“仅导入”只表示未发现其他同名单词。责任单还必须通过第 7 节的统一负例。

| B 原号 | 规则 · 责任 | 当前源与另见行 | 原目标与现声明或输入 | 增量动作 | 约束与逐项守卫 |
| --- | --- | --- | --- | --- | --- |
| B001 | ARCH002 · QB | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:17` 另见 545 | `com.kiyori.feature.toolbox.screens.questionbank.QuestionBankWorkspace` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:117` | 维护前仅接关闭活动实例命令，保留原强类型入口待独审 | 先停写再换库，旧备份可恢复，拒删兼容 import |
| B002 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/navigation/AccountWeb.kt:14` 另见 93 | `com.kiyori.feature.browser.appshell.KiyoriBrowserHome` · `apps/android/src/main/java/com/kiyori/feature/browser/appshell/KiyoriBrowserHome.kt:65` | 账户页只接浏览器内容槽，传回退出意图 | 关闭和最小化各消费一次，联验 686 |
| B012 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:66` 另见 1086,1110 | `com.kiyori.feature.extensions.screens.EngineToolConnectionPage` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/EngineToolConnectionPage.kt:48` | 按引擎标识转交连接页 | 两入口返回各自来源，禁止串号 |
| B013 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:79` 另见 1827 | `com.kiyori.feature.settings.screens.AgentInteractionSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt:60` | 交互设置接原设置返回动作 | 嵌入与独立返回各一次 |
| B014 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:80` 另见 1850 | `com.kiyori.feature.settings.screens.AgentNotificationSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt:175` | 通知页只接原导航参数 | 不重复发通知授权 |
| B015 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:81` 另见 1556 | `com.kiyori.feature.settings.screens.AgentPersonalizationScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentPersonalizationScreen.kt:75` | 个性化页以原路由装配 | 切账号后不复用旧偏好 |
| B016 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:83` 另见 2205 | `com.kiyori.feature.settings.screens.ChatBackgroundSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:305` | 背景页委派原草稿 | 取消不提交背景 |
| B017 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:85` 另见 2228 | `com.kiyori.feature.settings.screens.ChatChromeSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:340` | 外观框架页沿用返回槽 | 预览关闭恢复宿主 |
| B018 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:87` 另见 2181 | `com.kiyori.feature.settings.screens.ChatStyleSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:205` | 样式页注入原设置会话 | 两种风格切换不复制草稿 |
| B019 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:89` 另见 1803 | `com.kiyori.feature.settings.screens.EnvironmentVariablesScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:106` | 变量页只转发打开请求 | 离页保留未保存确认 |
| B020 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:93` 另见 2253 | `com.kiyori.feature.settings.screens.GlobalFontSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:434` | 字体槽保留配置来源 | 字体缩放不重复应用 |
| B021 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:96` 另见 1683 | `com.kiyori.feature.settings.screens.MemorySettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:93` | 由记忆宿主提供当前空间设置槽 | 切空间后拒发旧状态 |
| B022 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:100` 另见 1583,1609 | `com.kiyori.feature.settings.screens.ScreenControlSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt:105` | 屏控两处分支共享目标构造 | 两来源返回与原授权隔离 |
| B023 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:102` 另见 1634,1657 | `com.kiyori.feature.settings.screens.SubagentSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/SubagentSettingsScreen.kt:25` | 保留两处子代理设置参数 | 全局与会话上下文不互换 |
| B030 | ARCH002 · PERM | `apps/android/src/main/java/com/kiyori/app/ai/shell/AgentSettingsPage.kt:55` 另见 93,152,153,154 | `com.kiyori.feature.permissions.PermissionLevel` · `apps/android/src/main/java/com/kiyori/feature/permissions/ToolPermissionSystem.kt:35` | 将级别映射为可空展示值 | 未加载不得当成允许 |
| B031 | ARCH002 · PERM | `apps/android/src/main/java/com/kiyori/app/ai/shell/AgentSettingsPage.kt:56` 另见 84,92 | `com.kiyori.feature.permissions.ToolPermissionSystem` · `apps/android/src/main/java/com/kiyori/feature/permissions/ToolPermissionSystem.kt:62` | 由权限单例提供总开关流 | 多次重组只观察，不二次发起授权 |
| B037 | ARCH002 · AUTH | `apps/android/src/main/java/com/kiyori/app/ai/shell/AntigravityAccountPage.kt:36` 另见 93、103 | `com.kiyori.engine.ipc.antigravity.*` · `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravityAccount.kt:33` | 用报告快照代替整包导入，先展开 Step 和 Operation 等实际依赖 | 登录与校验分开，未映射步骤拒合入 |
| B038 | ARCH002 · AUTH | `apps/android/src/main/java/com/kiyori/app/ai/shell/AntigravityAccountPage.kt:37` 另见 107 | `com.kiyori.engine.ipc.antigravity.Result` · `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravityAccount.kt:37` | 结果枚举映射为同代际步骤展示 | 区分 PASSED、ACTION、FAILED，消除 Result 同名歧义 |
| B053 | ARCH002 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriApplicationSettingsPages.kt:200` 全名 | `com.kiyori.feature.settings.screens.appearance.KiyoriAppearanceCenterPage` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriAppearanceCenterPage.kt:180` | 外观中心用宿主槽传原回调 | 主设置和 Web 导出入口的聊天链接策略分开 |
| B061 | ARCH002 · FILES | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileSearchPage.kt:350` 全名 | `com.kiyori.feature.files.components.FileManagerArchiveActionOptions` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:47` | 归档选项只收动作槽，传原管理器和动作状态 | 模拟关闭归档，禁止虚拟位置写入 |
| B063 | ARCH002 · FILES | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriStoragePathsPage.kt:34` 另见 428 | `com.kiyori.feature.files.components.RuntimeSandboxStorageSheet` · `apps/android/src/main/java/com/kiyori/feature/files/components/RuntimeSandboxStorageSheet.kt:87` | 沙盒面板交给原租约持有者装配 | 销毁面板不销毁共用会话 |
| B065 | ARCH002 · TOOLS | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriToolboxSettingsPage.kt:74` 另见 233 | `com.kiyori.feature.toolbox.ToolboxLayoutPreview` · `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxToolList.kt:77` | 预览槽只读当前布局和选项 | 预览不写偏好 |
| B066 | ARCH002 · TOOLS | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriToolboxSettingsPage.kt:75` 另见 139 | `com.kiyori.feature.toolbox.ToolboxLibrary` · `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxLibrary.kt:84` | 库分支传工具清单、偏好及返回事件 | 空清单不补齐，返回只消费一次 |
| B067 | ARCH005 · HIST | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:54` 另见 92 | `com.ai.assistance.operit.core.tools.defaultTool.websession.browser.WebSessionHistoryEntryKey` · `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionHistoryPolicy.kt:52` | 清理选择集收不透明原键快照 | 同 URL 不同条目不得误删 |
| B068 | ARCH005 · HIST | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:55` 另见 93 | `com.ai.assistance.operit.core.tools.defaultTool.websession.browser.WebSessionSearchRecord` · `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBrowserHostState.kt:162` | 搜索历史仅传可见字段和删除命令 | 搜索记录不得混用网页历史键 |
| B069 | ARCH005 · HIST | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:56` 另见 245 | `com.ai.assistance.operit.core.tools.defaultTool.websession.browser.entryKey` · `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionHistoryPolicy.kt:68` | 删除前由浏览器重算原键并核验 | 列表变动撤销旧选择 |
| B070 | ARCH004 · HIST | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriHomePagerGesture.kt:23` 另见 206,396 | `com.kiyori.ui.common.gestures.AiContentHorizontalGestureOwnership` · `apps/android/src/main/java/com/kiyori/ui/common/gestures/AiContentHorizontalGestureOwnership.kt:28` | 注入当前拖动占用查询，保留两处判定 | 横向子项占用时拒绝父翻页，释放后恢复 |
| B071 | ARCH005 · HIST | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriPersonalDataProjection.kt:5` 另见 21,30,32 | `com.ai.assistance.operit.core.tools.defaultTool.websession.browser.WebSessionHistoryEntryKey` · `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionHistoryPolicy.kt:52` | 统计投影使用相同的键类型映射 | 计数按原键去重，禁止复制历史表 |
| B072 | ARCH005 · HIST | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriPersonalDataProjection.kt:6` 另见 31,37 | `com.ai.assistance.operit.core.tools.defaultTool.websession.browser.entryKey` · `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionHistoryPolicy.kt:68` | 映射与筛选共用原 entryKey 语义 | 两种来源同键交集保持不变 |
| B073 | ARCH003 · ENG | `apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt:3` 另见 46 | `com.kiyori.runtime.api.chat.llmprovider.AccountInferenceProfile` · `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AccountInferenceProfile.kt:18` | BuiltInPlan 经装配点冻结字段，公开 profile 未闭合保留诊断 | 绑定、授权代、端点逐字段相等，禁重新查默认 |
| B074 | ARCH003 · ENG | `apps/android/src/main/java/com/kiyori/capability/engines/RuntimeArchitecture.kt:3` 另见 240 | `com.kiyori.platform.accounts.deepseek.DshSessionCapabilityProbe` · `apps/android/src/main/java/com/kiyori/platform/accounts/deepseek/DeepSeekAccountBridge.kt:48` | 接主机配对、登录、协议、传输与模型数值 | 已配对但传输未验不得就绪 |
| B075 | ARCH003 · ENG | `apps/android/src/main/java/com/kiyori/capability/engines/RuntimeArchitecture.kt:4` 另见 157 | `com.kiyori.platform.engines.CompanionRuntimeProbeResult` · `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:64` | 伴生探针只给状态、问题标记和 CLI 版本 | 未安装不等同版本未知 |
| B076 | ARCH005 · ENG | `apps/android/src/main/java/com/kiyori/data/engines/ArtifactReceiptRepository.kt:8` 另见 75 | `com.kiyori.platform.accounts.secure.AndroidKeystoreRegistrationCipher` · `apps/android/src/main/java/com/kiyori/platform/accounts/secure/DeviceRegistrationStore.kt:58` | 在装配点创建原密钥库实现并提供命令 | 密钥不可导出，失败不落明文 |
| B077 | ARCH005 · ENG | `apps/android/src/main/java/com/kiyori/data/engines/ArtifactReceiptRepository.kt:9` 另见 40 | `com.kiyori.platform.accounts.secure.RegistrationCipher` · `apps/android/src/main/java/com/kiyori/platform/accounts/secure/DeviceRegistrationStore.kt:49` | 仓储仅收带上下文的封装与解封命令 | 别名和密文域不变，错域须拒绝 |
| B078 | ARCH005 · QUOTA | `apps/android/src/main/java/com/kiyori/data/engines/CodexQuotaRepository.kt:6` 另见 139,216,305,311 | `com.kiyori.runtime.engines.codex.CodexQuotaReducer` · `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexQuotaReducer.kt:130` | 运行时完成归约，仓储仅调既有 reducer 的适配器 | 缺字段不清空，过期事件不覆盖 |
| B079 | ARCH005 · QUOTA | `apps/android/src/main/java/com/kiyori/data/engines/CodexQuotaRepository.kt:7` 另见 66,152 | `com.kiyori.runtime.engines.codex.CodexQuotaView` · `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexQuotaReducer.kt:41` | 导出按来源隔离的额度视图 | 只读，不从全局缓存补值 |
| B080 | ARCH005 · QUOTA | `apps/android/src/main/java/com/kiyori/data/engines/CodexQuotaRepository.kt:8` 另见 81,304,307,310 | `com.kiyori.runtime.engines.codex.FullQuotaParseResult` · `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexQuotaReducer.kt:76` | 完整解析结果逐分支映射 | 无效、无数据与成功不得合并 |
| B081 | ARCH005 · QUOTA | `apps/android/src/main/java/com/kiyori/data/engines/CodexQuotaRepository.kt:9` 另见 155,385,399 | `com.kiyori.runtime.engines.codex.SparseQuotaUpdate` · `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexQuotaReducer.kt:100` | 稀疏更新保留缺席和值的区分 | 单窗口更新不抹另一个窗口 |
| B082 | ARCH005 · ENG | `apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt:5` 另见 34,125,145 | `com.ai.assistance.operit.data.model.MessageVariantEntity` · `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageVariantEntity.kt:23` | Room 内映射消息变体，保留事务和实体 | 切变体时旧回执不得误投，禁止实体改包 |
| B097 | ARCH002 · FILES | `apps/android/src/main/java/com/kiyori/feature/chat/components/LinkPreviewDialog.kt:35` 另见 120,170 | `com.kiyori.feature.documents.DocumentKind` · `apps/android/src/main/java/com/kiyori/feature/documents/DocumentModel.kt:19` | 文档类目转只读可打开能力 | 不可编辑项不暴露写动作 |
| B098 | ARCH002 · FILES | `apps/android/src/main/java/com/kiyori/feature/chat/components/LinkPreviewDialog.kt:36` 另见 121 | `com.kiyori.feature.documents.DocumentWorkspace` · `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:74` | 工作区只经当前文档打开命令 | 不新建工作区，打开失败可见 |
| B099 | ARCH002 · FILES | `apps/android/src/main/java/com/kiyori/feature/chat/components/LinkPreviewDialog.kt:37` 另见 308 | `com.kiyori.feature.files.openFileInOtherApp` · `apps/android/src/main/java/com/kiyori/feature/files/FileExternalOpen.kt:13` | 外部打开复用既有 Uri 和 MIME 转发 | 临时授权范围、无处理器结果保持 |
| B177 | ARCH002 · LABEL | `apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/PackageDetailsDialog.kt:33` 另见 334 | `com.kiyori.feature.extensions.screens.localizedPackageCategoryLabel` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageCategoryUiPolicy.kt:401` | 分类文案接语言和原类别 | 未知分类保留原显示策略 |
| B178 | ARCH002 · LABEL | `apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/PackageDetailsDialog.kt:34` 另见 328 | `com.kiyori.feature.extensions.screens.resolveColors` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageCategoryUiPolicy.kt:446` | 把 Visual 配色与 Palette 重载分清，传已解析色值 | 亮暗两种对照，防错误重载 |
| B179 | ARCH002 · LABEL | `apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/PackageDetailsDialog.kt:35` 另见 327 | `com.kiyori.feature.extensions.screens.resolvePackageCategoryVisual` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageCategoryUiPolicy.kt:411` | 分类视觉给无状态描述 | 图标与类别稳定映射，切主题重新取色 |
| B181 | ARCH002 · FILES | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerToolboxDrawer.kt:8` 另见 99 | `com.kiyori.feature.browser.chrome.KiyoriGroupedToolboxDrawer` · `apps/android/src/main/java/com/kiyori/feature/browser/chrome/KiyoriToolboxDrawer.kt:72` | 文件抽屉注入分组内容槽 | 返回只关当前抽屉 |
| B182 | ARCH002 · FILES | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerToolboxDrawer.kt:10` 另见 102 | `com.kiyori.feature.browser.chrome.KiyoriToolboxSectionGroup` · `apps/android/src/main/java/com/kiyori/feature/browser/chrome/KiyoriToolboxDrawer.kt:63` | 由宿主构造分组视图 | 顺序、折叠和空组维持原偏好 |
| B183 | ARCH002 · BOX | `apps/android/src/main/java/com/kiyori/feature/files/components/RuntimeSandboxStorageSheet.kt:62` 另见 582 | `com.kiyori.engine.ipc.SandboxBucketSummary` · `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt:191` | 按桶投影摘要和受限统计 | 空桶与读取失败分开 |
| B184 | ARCH002 · BOX | `apps/android/src/main/java/com/kiyori/feature/files/components/RuntimeSandboxStorageSheet.kt:63` 另见 104,655 | `com.kiyori.engine.ipc.SandboxFileEntry` · `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt:201` | 文件条目仅传展示与操作标识 | 拒绝已失效会话条目 |
| B185 | ARCH002 · BOX | `apps/android/src/main/java/com/kiyori/feature/files/components/RuntimeSandboxStorageSheet.kt:64` 另见 344,346 | `com.kiyori.engine.ipc.SandboxStorageContract` · `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt:19` | 原合同执行存储命令与校验 | 未知操作显式失败，传输界限不放宽 |
| B190 | ARCH002 · MEM | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt:61` 另见 342 | `com.kiyori.feature.knowledge.screens.dialogs.MemoryReviewSheet` · `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/MemoryReviewSheet.kt:93` | 复核面板经宿主内容槽注入 | 撤销与批准各提交至原会话一次 |
| B191 | ARCH002 · MEM | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/MemoryDialogs.kt:89` 全名 | `com.kiyori.feature.knowledge.screens.MemoryDetailInspectorContent` · `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryDetailPane.kt:113` | 详情面板改接选中项渲染槽 | 详情关闭不重置上层查询 |
| B192 | ARCH002 · MEM | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/MemoryReviewSheet.kt:81` 另见 474 | `com.kiyori.feature.knowledge.screens.memoryCategoryLabel` · `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryLibraryContent.kt:131` | 分类标签收稳定类别值 | 语言切换不改底层分类 |
| B193 | ARCH002 · MEM | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/MemoryReviewSheet.kt:82` 另见 699 | `com.kiyori.feature.knowledge.screens.memoryOriginLabel` · `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryDetailPane.kt:95` | 来源渠道标签只映射 origin | 空渠道遵循原资源映射 |
| B194 | ARCH002 · MEM | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/MemoryReviewSheet.kt:83` 另见 330 | `com.kiyori.feature.knowledge.screens.memorySourceLabel` · `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryLibraryContent.kt:143` | 来源文本只映射 source | 来源与渠道不能互换 |
| B195 | ARCH005 · READ | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:57` 另见 271 | `com.kiyori.design.theme.kiyoriMistBackdrop` · `apps/android/src/main/java/com/kiyori/design/theme/KiyoriSurfaceTokens.kt:155` | 宿主包装阅读聊天背景修饰符 | 不引入 reader 对 app 依赖，亮暗皆验 |
| B196 | ARCH005 · READ | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:69` 另见 399 | `com.kiyori.ui.components.KiyoriCapsuleChip` · `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:848` | 胶囊改接展示槽与点击回调 | 选中状态和一次点击保持，禁止跨进程 UI 对象 |
| B219 | ARCH002 · APPEAR | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:48` 另见 329 | `com.kiyori.feature.settings.screens.theme.ThemeSettingsBackgroundTab` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsBackgroundTab.kt:38` | 背景页仅把保存动作交给原写入者 | 取消与保存结果分离 |
| B220 | ARCH002 · APPEAR | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:49` 另见 259 | `com.kiyori.feature.settings.screens.theme.ThemeSettingsChatTab` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:528` | 聊天页透传原 shared 快照 | 切换对话不串配置 |
| B221 | ARCH002 · APPEAR | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:50` 另见 456 | `com.kiyori.feature.settings.screens.theme.ThemeSettingsFontTab` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsBasicTab.kt:120` | 字体页复用现有全局保存动作 | 预览不预写偏好 |
| B222 | ARCH002 · APPEAR | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:51` 另见 283 | `com.kiyori.feature.settings.screens.theme.ThemeSettingsFooter` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsTabs.kt:201` | 页脚单独接保存和返回 | 连点不重复提交 |
| B223 | ARCH002 · APPEAR | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:52` 另见 337,399 | `com.kiyori.feature.settings.screens.theme.ThemeSettingsInputTab` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsInputTab.kt:31` | 输入页保留原函数引用和直接调用 | 两条路径保存结果一致 |
| B224 | ARCH002 · APPEAR | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:53` 另见 337,419 | `com.kiyori.feature.settings.screens.theme.ThemeSettingsInterfaceTab` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsInterfaceTab.kt:37` | 界面页保留选项分支 | 两处可达，界面设置不串输入设置 |
| B225 | ARCH002 · APPEAR | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:54` 另见 290 | `com.kiyori.feature.settings.screens.theme.ThemeSettingsSchemesTab` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSchemesTab.kt:91` | 方案页复用原方案 ID | 切主题不改自定义方案 |
| B226 | ARCH002 · APPEAR | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:55` 另见 70,138 | `com.kiyori.feature.settings.screens.theme.ThemeSettingsShared` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsContentEditor.kt:43` | 单一 shared 由页面创建，按叶投影入参 | 禁各 Tab 独立创建写入器 |
| B242 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:70` 另见 307,310,318,322 | `com.kiyori.feature.extensions.screens.EnvironmentCommitFailureKind` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/EnvironmentEditorCoordinator.kt:8` | 冲突和写入故障传具名错误码 | 两类横幅和重试条件分开 |
| B243 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:71` 另见 297,305,317 | `com.kiyori.feature.extensions.screens.EnvironmentCommitResult` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/EnvironmentEditorCoordinator.kt:13` | 完整成功、部分成功、失败分支无损映射 | 逐分支核对基线、未保存标志 |
| B244 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:72` 另见 127,148 | `com.kiyori.feature.extensions.screens.PackageEnvironmentVariableGroup` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:186` | 输出不可变分组行 | 折叠按包身份保持 |
| B245 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:73` 另见 161 | `com.kiyori.feature.extensions.screens.PackageEnvironmentVariableItem` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:174` | 行投影分离展示元数据与编辑值 | 不把环境值写日志 |
| B246 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:74` 另见 128,129,131,155 | `com.kiyori.feature.extensions.screens.PackageEnvironmentVariableKey` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:137` | 稳定键保留原作用域和名称 | 同名跨包不得合并 |
| B247 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:75` 另见 298,306 | `com.kiyori.feature.extensions.screens.applyCommittedEditsToBaseline` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/EnvironmentEditorCoordinator.kt:117` | 只把 savedEdits 回写基线 | 部分失败不推进失败键 |
| B248 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:76` 另见 237 | `com.kiyori.feature.extensions.screens.buildPackageEnvironmentCategories` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:217` | 构建分类使用原分组次序 | 空分类和重复包对照 |
| B249 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:77` 另见 290 | `com.kiyori.feature.extensions.screens.commitDualStoreEnvironmentEdits` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/EnvironmentEditorCoordinator.kt:40` | 保留全局再包级 CAS 的 IO 命令 | 第二步冲突仅重试未保存项 |
| B250 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:78` 另见 503 | `com.kiyori.feature.extensions.screens.countConfiguredMultiKeys` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:126` | 多键计数只接所需输入，返回数量 | 零与不可解析区分 |
| B251 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:79` 另见 176 | `com.kiyori.feature.extensions.screens.distinctPackageEnvironmentVariableKeys` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:286` | 按原复合键去重 | 保留首次顺序并验跨域同名 |
| B252 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:80` 另见 239 | `com.kiyori.feature.extensions.screens.filterPackageEnvironmentVariableGroups` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:237` | 筛选只返回可见组 | 查询不清空隐藏草稿 |
| B253 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:81` 另见 193 | `com.kiyori.feature.extensions.screens.initialExpandedPackageNames` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:274` | 仅首次初始化展开集合 | 手动收起后重组不得再次展开 |
| B254 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:82` 另见 147 | `com.kiyori.feature.extensions.screens.normalizePackageEnvironmentCategoryLabel` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:200` | 标准化显示名维持旧规则 | 空白和大小写样例对照 |
| B255 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:83` 另见 151 | `com.kiyori.feature.extensions.screens.packageEnvironmentCategoryKey` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:203` | 键计算与翻译分离 | 切语言后编辑身份稳定 |
| B256 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:84` 另见 266 | `com.kiyori.feature.extensions.screens.packageEnvironmentEdits` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:14` | 按冻结基线计算包级差量 | 未更改键不进 CAS |
| B257 | ARCH002 · ENV | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:85` 另见 145 | `com.kiyori.feature.extensions.screens.sortPackageEnvironmentVariableGroups` · `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt:206` | 排序采用原比较器和稳定次序 | 等值项顺序不跳 |
| B276 | ARCH002 · MEM | `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:71` 另见 132 | `com.kiyori.feature.knowledge.viewmodel.MemoryViewModel` · `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:158` | 宿主注入当前空间状态及动作 | 保留 settings 与空间 ID 组成的原键 |
| B277 | ARCH002 · MEM | `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:72` 另见 134 | `com.kiyori.feature.knowledge.viewmodel.MemoryViewModelFactory` · `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:2032` | 工厂仅在原生命周期域取用一次 | 回到同空间不并建第二个实例 |
| B314 | ARCH002 · PERM | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ToolPermissionSettingsScreen.kt:58` 另见 114 | `com.kiyori.feature.permissions.ToolPolicySnapshot` · `apps/android/src/main/java/com/kiyori/feature/permissions/ToolPermissionSystem.kt:53` | 只传只读策略摘要和决策回调 | 覆盖规则与总开关顺序不动 |
| B351 | ARCH002 · QB | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:73` 另见 939 | `com.kiyori.feature.toolbox.screens.questionbank.DailyTrendPoint` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankModels.kt:418` | 趋势点映射只读日期序列 | 缺日与零值保持区分 |
| B352 | ARCH002 · QB | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:74` 另见 998 | `com.kiyori.feature.toolbox.screens.questionbank.ImportPreviewReport` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankModels.kt:534` | 导入预览只收统计和错误 | 预览不写库 |
| B353 | ARCH002 · QB | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:75` 另见 1535 | `com.kiyori.feature.toolbox.screens.questionbank.QuestionBankParsers` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankParsers.kt:28` | 经原解析器提供粘贴预览命令 | 同一文本结果等值，取消不导入 |
| B354 | ARCH002 · QB | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:76` 另见 95,177,565,760 | `com.kiyori.feature.toolbox.screens.questionbank.QuestionBankUiState` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:31` | UI 按页切取 Workspace 状态 | 目录或导航代次改变拒绝旧快照 |
| B355 | ARCH002 · QB | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:77` 另见 442 | `com.kiyori.feature.toolbox.screens.questionbank.QuestionBankVectorIndex` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:61` | 只注入 deriveEmbeddingsUrl 的预览计算 | 禁止为展示创建索引或联网 |
| B356 | ARCH002 · QB | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:78` 另见 96,178,566,761 | `com.kiyori.feature.toolbox.screens.questionbank.QuestionBankWorkspace` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:117` | 操作由唯一工作区回调，显式状态流入 | 管理页不可直接建库，保测试保密 |
| B357 | ARCH002 · QB | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:79` 另见 1268,1278,1480 | `com.kiyori.feature.toolbox.screens.questionbank.RawQuestionInput` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankModels.kt:242` | 表单提交映射原草稿字段 | 必填校验与选项顺序不漂移 |
| B565 | ARCH005 · READ | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt:15` 全名 | `com.ai.assistance.operit.R.string.ks_unsupported` · `apps/android/src/main/res/values/ki_toolbox.xml:17` | 宿主传系统版本不支持提示，保留资源键 | 低版本只提示，不启动原执行器 |
| B572 | ARCH005 · READ | `apps/android/src/main/java/com/kiyori/integration/reading/ReaderLauncher.kt:44` 全名 | `com.kiyori.integration.imagegeneration.KiyoriImageGenerationAppearance.applyTo` · `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationAppearance.kt:44` | 由宿主提供 Intent 外观填充函数 | 同一快照键和值，禁止阅读反向拿生图状态 |
| B577 | ARCH005 · NAV | `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppAppearanceActivity.kt:22` 另见 70 | `com.kiyori.feature.settings.screens.GlobalFontSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:434` | 字体页复用 Web 外观入口的字体槽 | 主进程返回，不混入独立 shell |
| B578 | ARCH005 · NAV | `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppAppearanceActivity.kt:23` 另见 76 | `com.kiyori.feature.settings.screens.LanguageSettingsScreen` · `apps/android/src/main/java/com/kiyori/feature/settings/screens/LanguageSettingsScreen.kt:65` | 语言页沿同一 Web 入口委派 | 切语言重建不重复打开聊天入口 |
| B579 | ARCH005 · QUOTA | `apps/android/src/main/java/com/kiyori/platform/engines/EncryptedQuotaStore.kt:7` 另见 39,68,83 | `com.kiyori.runtime.engines.codex.CodexQuotaView` · `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexQuotaReducer.kt:41` | 原加密存储接按来源序列化值 | 旧密文可读且不跨来源 |
| B580 | ARCH005 · QUOTA | `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:561` 全名 | `com.kiyori.runtime.engines.codex.CodexRateLimitSnapshot` · `apps/android/src/main/java/com/kiyori/runtime/engines/codex/ManagedCodexLogin.kt:39` | 保留同步清理并返回空的兼容签名，先隔离消费 | 读不复活全局额度，签名未闭合不销号 |
| B581 | ARCH005 · QUOTA | `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:568` 全名 | `com.kiyori.runtime.engines.codex.CodexRateLimitSnapshot` · `apps/android/src/main/java/com/kiyori/runtime/engines/codex/ManagedCodexLogin.kt:39` | 保留禁写入口和同步清理，拒绝引入新存储 | 传任意快照均不恢复全局文件 |
| B582 | ARCH005 · AUTH | `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:10` 另见 110,147,197,346 | `com.ai.assistance.operit.BuildConfig` · `apps/android/build.gradle.kts:610` | 宿主传构建版本给同一握手参数 | 逐调用核 VERSION_NAME 不得替换市场版本 |
| B583 | ARCH005 · AUTH | `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:21` 另见 46,92,95,131 | `com.kiyori.integration.ai.accounts.AntigravityBinding` · `apps/android/src/main/java/com/kiyori/integration/ai/accounts/AntigravityBinding.kt:20` | 绑定操作经现有连接租约命令 | 释放只一次，旧代回调不得解绑新连接 |
| B584 | ARCH005 · AUTH | `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:22` 另见 92 | `com.kiyori.integration.ai.accounts.AntigravityInstallation` · `apps/android/src/main/java/com/kiyori/integration/ai/accounts/AntigravityBinding.kt:11` | 安装状态按一次探测映射 | 缺失与失效分开，禁重新绑定 |
| B585 | ARCH005 · QUOTA | `apps/android/src/main/java/com/kiyori/platform/engines/market/ExternalEcosystemMarkets.kt:3` 另见 82,87,94,112 | `com.kiyori.runtime.engines.codex.CodexRpcPeer` · `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexRpcPeer.kt:41` | 市场只收限定查询命令，RPC 留运行时 | 超时和取消传播，不复用错误会话 |
| B586 | ARCH005 · ENG | `apps/android/src/main/java/com/kiyori/platform/storage/WorkspaceAccessResolver.kt:8` 另见 53 | `com.kiyori.data.engines.WorkspaceRootRepository` · `apps/android/src/main/java/com/kiyori/data/engines/WorkspaceRootRepository.kt:22` | 注入最具体挂载查询和指纹验证接口 | 嵌套根、缺失挂载、指纹变化均回放 |
| B587 | ARCH005 · ENG | `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AcpHostTools.kt:5` 另见 106,109 | `com.kiyori.integration.http.ExternalChatRequestBodyReader` · `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatRequestBodyReader.kt:33` | 注入有界读取器沿原解析与上限 | 缺长度、超限、短读均保持拒绝 |
| B588 | ARCH005 · AUTH | `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt:19` 另见 36 | `com.kiyori.integration.ai.accounts.AntigravityAccountOwner` · `apps/android/src/main/java/com/kiyori/integration/ai/accounts/AntigravityAccountOwner.kt:159` | 引擎只接账号会话租约与撤销命令 | 代际变化拒旧会话，锁仍属账号管理方 |
| B589 | ARCH005 · ENG | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1873` 全名 | `com.kiyori.integration.ai.engines.ConversationTools` · `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:93` | 宿主注入结算动作代替具体向下转型 | CAS 后临写清理失败也执行结算，停与关分离 |
| B591 | ARCH002 · BOX | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:18` 另见 285,580,616,640 | `com.kiyori.engine.ipc.SandboxFilesystemContract` · `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:22` | 原 IPC 侧统一转文件合同与限制值 | 同路径同决策，不允许工具直接访问沙盒 |
| B609 | ARCH002 · AUTH | `apps/android/src/main/java/com/kiyori/ui/engines/AntigravitySettings.kt:25` 仅导入 | `com.kiyori.engine.ipc.antigravity.AntigravityQuota` · `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravityQuota.kt:6` | 先独立验证能否移除无同名使用的导入 | 只动 import，实际 lastQuota 流仍归账号 |
| B611 | ARCH002 · ENG | `apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt:458` 全名 | `com.kiyori.feature.chat.details.extractBoundedDiffPreview` · `apps/android/src/main/java/com/kiyori/feature/chat/details/EnginePatchReview.kt:261` | 由宿主注入有界差异文本投影 | 截断和空差异对照，UI 禁直取完整文件 |
| B612 | ARCH002 · AUTH | `apps/android/src/main/java/com/kiyori/ui/engines/EngineModelPanel.kt:43` 仅导入 | `com.kiyori.engine.ipc.antigravity.AntigravityCatalogModel` · `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravitySessionParcels.kt:325` | 先独立验证能否移除无同名使用的模型导入 | 只动 import，推断模型及选择行为保持 |
| B613 | ARCH002 · AUTH | `apps/android/src/main/java/com/kiyori/ui/engines/EngineModelPanel.kt:44` 另见 374,384 | `com.kiyori.engine.ipc.antigravity.Operation` · `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravityAccount.kt:11` | 抽出 CHECK 请求回调，保留两处触发 | 一次触发一次检查，不变为登录 |

### 5.3 A7、A8、A9 契约逐项清单

依次为 B663–682、B683–700、B701–728。箭头左为现行登记或检查器预期，右为当前静态观测。锁 20–31 指 `config/architecture/critical-file-hashes.txt` 行，色板、根主题、路径锁依次指 `config/architecture/m05a1-color-schemes-sha256.txt`、`config/architecture/m05a3-root-theme-sha256.txt`、`config/architecture/m05e-storage-paths-sha256.txt`。缺席项以登记行或现替代点为锚，不能当成现存旧源。脚本行号均指 `ci/script/check_architecture_boundaries.py`。B683–685、687、699 仅核实锁规则与现行入口，专用归一结果留待 V39-01，不用裸文件哈希代替。

| B 原号 | 规则 · 责任 | 当前证据 | 历史目标与现状 | 增量动作 | 约束与逐项守卫 |
| --- | --- | --- | --- | --- | --- |
| B663 | ARCH008 · M | `apps/android/src/main/AndroidManifest.xml:105` | KiyoriApplication，338–341 数据提供器在 :repair；config/architecture/manifest-structure-hashes.txt:6 为 m03 锁 | 逐组件对齐进程、导出、权限、authorities 与合并删除节点 | 用乱序 XML 验等价，篡改进程应拒，未重算语义摘要 |
| B664 | ARCH009/ARCH010 · DB | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1402` | CURRENT_SCHEMA_VERSION 现 37，旧 34 声明 1→0（stable-identifiers.txt:8） | 按 976、1053、1093 三段迁移查注册与实体 | 34→35→36→37 及逐级失败回滚后方可换锁 |
| B665 | ARCH009/ARCH010 · DB | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1518` | app_database 同名字面量 18→22（stable-identifiers.txt:15） | 分组核 builder、备份和恢复副本指向 | 不得因计数多而改库名或建第二活库 |
| B666 | ARCH009/ARCH010 · DB | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolPkgRegistration.kt:1304` | com.operit. 文本 24→30（stable-identifiers.txt:16），含兼容标识及注释 | 分开标记运行期匹配和说明文字 | 旧插件仍命中，第三方同名不能获官方身份 |
| B667 | ARCH009/ARCH010 · WE | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherConfigStore.kt:102` | kiyori_home_weather 1→2，另一处 WeatherCacheStore.kt:83 | 标明配置与摘要键各自用途 | 仅按键读取，迁移不得清空共享旧文件 |
| B668 | ARCH009 · WE | `config/architecture/persistence-api-calls.txt:72` | 原 apps/android/src/main/java/com/kiyori/app/ai/weather/KiyoriWeatherRepository.kt 缺失，改见 apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherCacheStore.kt:39 | 按 672–675 分摊旧 PREFERENCES_NAME 登记 | 旧配置和摘要可分别迁移后再撤旧项 |
| B669 | ARCH009 · SC | `config/architecture/persistence-api-calls.txt:68` | 原 apps/android/src/main/java/com/kiyori/feature/settings/screens/GlobalDisplaySettingsScreen.kt 缺失，现见 apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt:182 | 对照 floating_chat_prefs 读写键，不整页映射 | 启动和回车偏好另核 AgentGeneralSettingsScreens.kt:57 |
| B670 | ARCH009 · DB | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:221` | SQLiteDatabase.openDatabase 取 qbFile.absolutePath，224 为 OPEN_READWRITE | 按真实文件集合核对维护窗口、关闭与异常释放 | 模拟锁冲突，不能交付半份备份，联验 001 与 680 |
| B671 | ARCH009 · SC | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt:182` | applicationContext 读取 floating_chat_prefs | 确认与 669 同文件名、同模式及逐键承接 | 旧值、空值和撤销分别验证 |
| B672 | ARCH009 · WE | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherCacheStore.kt:39` | LEGACY_PREFS_NAME 读旧库，47 取 LEGACY_KEY_SNAPSHOT | 为摘要读取登记准确调用 | 旧摘要过期或损坏不覆盖新鲜缓存 |
| B673 | ARCH009 · WE | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherCacheStore.kt:38` | PREFS_NAME 对应 81 的 kiyori_weather_cache_v2 | 确认摘要与 slot 的键空间分离 | 删除单 slot 不清用户配置 |
| B674 | ARCH009 · WE | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherConfigStore.kt:31` | LEGACY_PREFS_NAME，39 前后做 migrateLegacyConfig | 原 loadConfig 仅在新值缺席时迁移 | 有新值不得倒灌，凭据不搬入配置 |
| B675 | ARCH009 · WE | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherConfigStore.kt:30` | PREFS_NAME 对应 100 的 kiyori_weather_v2 | 核 saveConfig 单一写入路径 | 重进等值，环境凭据仍归 EnvPreferences |
| B676 | ARCH009 · ENG | `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt:393` | terminal_settings 读取 chroot_enabled | 核对原缺省 false、显式环境与目录分流 | 缺挂载不静默换工作区，不改终端子模块 |
| B677 | ARCH009/ARCH010 · DB | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90` | 版本引用，锁 20，07FF29A751→8A46994C91 | 逐表比对迁移、索引和注册，合 664 | 旧副本完整性与外键检查均过 |
| B678 | ARCH009/ARCH010 · DB | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:21` | MessageEntity，锁 23，4539EA045F→8F2F5E4AEB | 核旧行空值、映射和消息排序 | 旧消息导入回读字段相等，禁止改实体名 |
| B679 | ARCH009/ARCH010 · DB | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageVariantEntity.kt:23` | MessageVariantEntity，锁 24，F36DA36C15→FE5873BDB7 | 比对基消息删除后变体提升及外键 | 提升后重放和回执不串消息，联验 082 |
| B680 | ARCH009/ARCH010 · DB | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:71` | 原始快照，锁 29，01D0BED240→A55C45A104 | 对照 62、67 凭据排除和 545 维护关闭 | 旧包可导入且不含设备凭据，禁止直改保护区 |
| B681 | ARCH009/ARCH010 · DB | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:29` | 备份，锁 30，B04D4663F2→B0A2D23427 | 审查一致性副本与活动库边界 | 写入中断不得发布未完成副本 |
| B682 | ARCH009/ARCH010 · DB | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:51` | RoomDatabaseFileSwapTransaction，锁 31，7D7830FDE6→3B94CF2E26 | 逐点验证替换与旧文件回退 | 模拟第 N 次替换失败后原库仍能重开 |
| B683 | ARCH018 · SHELL | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:141` | onCreate 及 314 主进程判定，检查器 2654 锁归一源码 | 按进程列出初始化与注册先后 | 子进程不能再起主服务，首 Activity 前注册不丢 |
| B684 | ARCH020 · SHELL | `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:234` | 根 KiyoriApp，检查器 2833 仍验移动摘要 | 固定装配顺序和活动容器数量 | 根入口与内容宿主均只能一次 |
| B685 | ARCH021 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriShellState.kt:65` | ShellState 在 643 恢复退出枚举，检查器 2986 | 冻结保存槽位与旧快照样本 | 恢复最小化不能误关，返回一次消费 |
| B686 | ARCH022 · NAV | `apps/android/src/main/java/com/kiyori/app/ai/navigation/AccountWeb.kt:12` | 退出类型进口 3→4，102 明确 MINIMIZED_INDICATOR | 与 002 同单评审最终装配点和 KiyoriBrowserHome.kt:54 映射 | 验关闭、最小化、账户返回，拒新会话 |
| B687 | ARCH024 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:131` | AppShell 入口仍在，检查器 3395 归一锁 | 对比页面层级与可见性后才评审摘要 | 后台页面不得抢 Back，联验 688 |
| B688 | ARCH024 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:101` | 项目导入 50→54，含 WeatherAppScreen | 校验新增四项逐符号用途并与 B A1 对齐 | 只允许宿主展示，天气数据不能反向持有壳 |
| B689 | ARCH026 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriPrimaryNavigation.kt:44` | 项目导入 13→11，FloatingCapsuleBottomBar 代旧行组件 | 保持目的地与选择映射 | 长按、窄屏、来源返回顺序一致 |
| B690 | ARCH027 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:104` | 项目导入 11→22，360 用 WeatherRepository 单例 | 按实际摘要、图标和调色板逐边判定 | 拒另起天气采集，联验 694 |
| B691 | ARCH027 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:460` | KIYORI_HOME_SEARCH_FRAME_GRADIENT_COLORS 缺席，当前焦点态取 primary | 由描边颜色与焦点映射夹具接替原常量契约 | 浅深色和有无焦点四格锁定 |
| B692 | ARCH027 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:701` | KIYORI_HOME_SELECTED_LIGHT_COLOR 缺席，选中亮色取 White | 固定选中与未选中状态投影 | 未选中透明，亮色选中态可区分 |
| B693 | ARCH027 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:700` | KIYORI_HOME_SELECTED_DARK_COLOR 缺席，暗色取 primaryContainer | 对照主题和透明度 0.90 | 暗色切换不得沿用亮色快照 |
| B694 | ARCH027 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:846` | kiyoriWeatherIcon 缺席，改用 WeatherConditionIcon | 单测摘要到图标与空状态 | 保留气象域唯一映射，不重建私有图标 |
| B695 | ARCH027 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:425` | kiyoriGradientSearchFrame 缺席，当前 KiyoriHomeSearchFrame | 把旧修饰符检查绑定到现有绘制分支 | 聚焦、窄屏高度和边框均回放 |
| B696 | ARCH027 · SHELL | `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriSoftwareHomeSearchTest.kt:17` | 旧梯度常量 import 缺席，现引入主题边框 alpha | 与 691 合并测焦点选择，替代同名导入断言 | 交换两状态应失败，保留几何测试 |
| B697 | ARCH027 · SHELL | `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriSoftwareHomeSearchTest.kt:25` | 旧亮色常量 import 缺席，已有 Mode 类型 | 与 692 共用模式乘亮色样本 | 交换选中条件应失败 |
| B698 | ARCH027 · SHELL | `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriSoftwareHomeSearchTest.kt:25` | 旧暗色常量 import 缺席，仍有 Mode 类型 | 与 693 共用模式乘暗色样本 | 主题切换不失选中，固定白色应失败 |
| B699 | ARCH028 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriBrowserSearch.kt:163` | resolveKiyoriWebSearchRequest，检查器 3987 锁源码 | 固定地址解析、提交回调及退出路径 | 无效输入不得新建第二个浏览器 |
| B700 | ARCH028 · SHELL | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriBrowserSearch.kt:26` | 项目导入 9→11，多两项 mist 修饰与配色 | 对照宿主外观和输入分层登记 | 不放行任意浏览器运行时导入 |
| B701 | ARCH040 · STYLE | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriColorSchemes.kt:251` | resolveKiyoriColorScheme，色板锁 1，5EA1CE9F14→D5EBAEAF6F | 逐角色比较浅暗、浏览器与中性色板 | 现有调用者仍可解析，禁删旧公开常量 |
| B702 | ARCH040 · STYLE | `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationSettingsSheet.kt:35` | KiyoriBrowserTheme 消费 10→13，新增四处少一处 | 核翻译、工具抽屉、页面工具和图片面板，追旧下载抽屉 | 新增一层重复主题应失败 |
| B703 | ARCH040 · STYLE | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:58` | KiyoriSettingsTheme 37→41 | 审天气设置与城市页、终端页、主题工作室 | 不得由叶节点另建偏好 owner |
| B704 | ARCH040 · STYLE | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:70` | LocalKiyoriSettingsColors 63→99 | 按消费路径逐项验祖先 provider，合 351–357 | 移除任一必需 provider 的负例能报错 |
| B705 | ARCH040 · STYLE | `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSnapshotPreview.kt:17` | resolveKiyoriColorScheme 条件清单 5→5，新增预览、少根宿主 | 比较路径集合并验证实际替代解析链 | 只看总数必须判不充分 |
| B706 | ARCH041 · SC | `config/architecture/m05a2-semantic-consumer-imports.txt:188` | GlobalDisplaySettingsScreen.kt 旧路径缺失，apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt:72 引入同一 Tone | 与 669 共核职责后按实际页面重建条目 | 禁止整目录替换 |
| B707 | ARCH041 · STYLE | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt:72` | KiyoriSemanticTone 等五类导入文本 252→357 | 按路径和符号保留次数，逐条判迁移或新增 | 不能扩大至任意 design 包，复核测试源 |
| B708 | ARCH041 · STYLE | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriSettingsIconBadge.kt:13` | KiyoriSemanticColors 限定文本 6→7，多此导入 | 分开统计 import 和代码全名，保留原联合约束 | 测试内限定类型也计入，禁换语法逃逸 |
| B709 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriTypography.kt:38` | applyFontFamilyAndScaleToTypography，根主题锁 1，850858FD44→87FA6FEC63 | 比对所有字体角色和用户倍率 | 系统与自定义字号各缩放一次 |
| B710 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:92` | rememberShouldRenderRealtimeLiquidGlass，根主题锁 3，413A7C9A30→BD65720E0E | 审支持级别、省电和背景对象生命周期 | 退出释放订阅，禁无条件实时绘制 |
| B711 | ARCH042 · STYLE | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:70` | KiyoriExternalIntentActivity 子类，根主题锁 6，BE7B4AF9B4→A7CF1F4F69 | 只读核主题接线、系统栏与外部 Intent | 原组件签名和启动路径不可改 |
| B712 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:21` | 宿主项目导入 5→17，含预览与跨进程快照 | 列出构建预览、应用值和进程投影各自依赖 | 进程不得新增独立主题写入 |
| B713 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:61` | 旧 useSystemTheme 收集缺席，改用 globalAppearanceConfigFlow | 锁唯一偏好流及订阅生命周期 | 系统切换仅在跟随时生效 |
| B714 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:81` | 旧 themeMode 单独收集缺席，effectiveConfig 选择草稿或应用值 | 验证预览覆盖与撤销顺序 | 取消不改实际配置 |
| B715 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:65` | 旧 THEME_MODE_LIGHT 初值缺席，当前配置默认构造 | 分开验证未水合与已持久两种初态 | 加载前不得把默认值写回 |
| B716 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:166` | 旧五键 remember 字符串缺席，现有扩展键 | 以自定义字体同路径内容变化和倍率为输入验失效 | 字体更新后缓存不滞留 |
| B717 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:194` | 旧 if(useSystemTheme) 缺席，系统暗色为输入 | 系统明暗乘显式模式矩阵 | 固定模式不得随系统翻转 |
| B718 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:195` | 旧 THEME_MODE_DARK 比较缺席，现 resolveDarkTheme | 校对显式暗色和系统值冲突时优先级 | 显式暗色不能被亮系统覆盖 |
| B719 | ARCH042 · STYLE | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:197` | 直接 resolveKiyoriColorScheme 调用缺席，现 resolveKiyoriAppearance | 测主题包、暗色及预览解析一致性 | 只在宿主计算，对照 705 |
| B720 | ARCH043 · LOG | `apps/android/src/main/java/com/kiyori/feature/chat/components/part/AcademicSearchToolResultDisplay.kt:44` | KiyoriLogger 62→64，另见 apps/android/src/main/java/com/kiyori/feature/chat/components/part/GenericWebSearchToolResultDisplay.kt:45 | 先合 B 的脱敏与 35，再核两个消费者准入 | 地址和异常不得原文出现在日志 |
| B721 | ARCH043 · LOG | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriRuntimePage.kt:59` | 排除继承源码后 AppLogger 仍有四个消费者，详见下文 | 逐一核重载、标签和脱敏后同委托，保留旧门面 | 兼容 mock 仍生效，禁止全局替换 |
| B722 | ARCH046 · PATH | `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:14` | 路径锁 1，845364F237→8D1D32A13E | 逐入口比对实际目录、权限和计算时机 | 新旧共享目录不自动合并 |
| B723 | ARCH046 · PATH | `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriBackupPaths.kt:10` | 路径锁 2，429BAADBE9→7F57C92164 | 对照公共快照、模型配置及旧目录映射 | 读历史样本不改写旧目录 |
| B724 | ARCH046 · PATH | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:55` | 直接消费者 9→10，1054 和 1108 展示路径 | 核只读预览能否复用原投影，禁止另算备份位置 | 展示与真实导出路径一致，联验 681 |
| B725 | ARCH050 · STYLE | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:14` | MaterialTheme 用 resolved 色与形状、父字体，旧连续前缀不符 | 拆成单次调用、色板、字体、形状四个独立检查 | 篡改任一参数均失败 |
| B726 | ARCH050 · STYLE | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:17` | content = content 已存在，受旧参数前缀连带影响 | 按同一调用的实参绑定检验透传 | 空 lambda、错槽或调用两次均失败 |
| B727 | ARCH050 · STYLE | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:15` | 直接继承 MaterialTheme.typography，未见旧 parentColorScheme 分支 | 保留字体继承强断言，独立核宿主色板来源 | 字体替换或不跟随宿主都拒绝 |
| B728 | ARCH050 · STYLE | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:12` | LocalKiyoriResolvedAppearance 取代独立暗亮选择，与旧断言冲突 | 须视觉负责人确认全局方案并补主题切换对照 | 裁决前保留阻塞，禁同时无条件接受两种语义 |

B721 的其他三个非继承来源为 `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:5`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt:56`、`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:32`。现有 `apps/android/src/main/java/com/kiyori/platform/util/AppLogger.kt:4` 引入 KiyoriLogger，四个旧门面消费者不等于四套日志系统。B720 按 `config/architecture/inherited-runtime-sources.txt` 排除继承来源后对照 `config/architecture/m05b-kiyori-logger-consumers.txt`。B724 的 `apps/android/src/main/java/com/kiyori/data/backup/BackupDirectoryStats.kt:4` 已在原表，实际要核的增项是 ChatBackupSettingsScreen。

### 5.4 Top 30 逐文件同包责任与回滚

每行是一份原文件及同目录同 package 下的**拟议**落点，数字为实见声明起始行，不能机械截取行段。旧文件、公开符号、顶层 JVM 文件门面、默认参数、可见性、重载、注解与调用方保持不变。P 为先拆纯计算，O 为保留原 owner 的委托。U 是 WebToApp 来源级设计，N 是 Nightmare 上游建议，C 是兼容 ABI 评审，R 是阅读独立评审。U/N/apps/android/src/compatibility/java/com/ai/assistance/operit/R 全部只读，不改原件或生成物。表内“撤”指撤回该单的设计或应用侧委托，不回写上游、不改持久化数据。

| 排名 · 类别 | 行数 | 当前源码与符号 | 同包落点及职责 | 唯一所有者、事务与线程 | 回滚触发与范围 |
| --- | ---: | --- | --- | --- | --- |
| M01 · U | 16423 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsE.kt:1290` · pythonProcessExited，15565 pluginImportSuccess | 词典 · PythonExitText.kt 按退出码格式化，PluginImportText.kt 按名称取词 | Strings.lang 逐次读取，不缓存语言，不增 IO | 码值、占位或换语言输出不同即撤词条分组 |
| M02 · U | 13599 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsA.kt:4151` · moduleImportFailed，12181 batchImportResult | 词典 · ModuleImportText.kt 与 BatchImportText.kt 分离错误和计数 | 语言只归 Strings，双计数参数依原次序 | 交换 added 与 skipped 的样本必须失败，否则退回映射 |
| M03 · N | 9922 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:68` · HarnessViewModel，1487 refreshModels，8882 runBatch，9168 runCanvas | 生图 · 上游提案 ModelListProjection.kt 仅投影模型，BatchSpecView.kt 只读批次参数 | 原 HarnessViewModel 和 run 保留作业、原执行器及取消，UI 发布沿原线程 | 批与画布互斥、撤销或模型刷新漂移即撤提案 |
| M04 · U | 7670 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsD.kt:1696` · localMcpBindFailed，5083 goFrameworkTip | 词典 · McpBindText.kt 和 FrameworkTipText.kt 按调用域分组 | 同步取现语言，不改 nullable 入参及返回 | 空 framework 结果改变就退分组 |
| M05 · U | 7040 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsC.kt:279` · builtinPluginDescription，2977 chatEndpointDefaultHint | 词典 · BuiltinPluginText.kt 处理原 ID 映射，EndpointHintText.kt 处理提示 | 无第二语言表，原 fallback 参数仅按既有规则传递 | 未知 ID 或默认端点占位变化即退 |
| M06 · U | 6932 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsB.kt:541` · templateImported，6919 legalDisclaimer | 词典 · TemplateImportText.kt 与 DisclaimerText.kt 分域 | 按 Strings.lang 在原调用线程解析，保留属性 getter | 模板名与声明原文字节不等即退，不改许可 |
| M07 · U | 6455 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewManager.kt:50` · WebViewManager，1981 createWebViewClient，3603 createWebChromeClient | 网页打包 · WebClientPolicy.kt 与 ChromePermissionPolicy.kt 只给回调判定 | WebViewManager 留 WebView、回调和主线程，权限只由原宿主答复 | 旧视图回调、权限重复完成即撤 |
| M08 · N | 6105 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/NodeInspector.kt:164` · nodeStripOrder，240 NodeInspector，4651 BatchDialog | 生图 · 上游提案 NodeOrdering.kt 只读图排序，InspectorBatchView.kt 投影对话参数 | 画布状态和编辑事件仍在原 Compose 宿主，不建另一图 | 图顺序或取消产生编辑就撤 |
| M09 · P | 6057 | `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPromptsInternal.kt:9` · internalToolCategoriesEn，3044 internalToolCategoriesCn | AI 提示 · SystemToolPromptsEnRows.kt、SystemToolPromptsCnRows.kt 生成原分类列表 | 原 object 保留属性初始化次序与唯一列表，调用线程同步，无二次 lazy | 两语种工具 ID、参数、排序、换行逐字节不等就回内联 |
| M10 · N | 5636 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:21` · HarnessOps，149 run，4158 parseProbe | 生图 · 上游提案 ProbeInputView.kt 仅格式检查，OperationLabels.kt 仅展示映射 | HarnessOps.run 仍是原调度，sink、原生资源和协程不转移 | 任一 op 映射、进度、取消或异常不同就撤 |
| M11 · U | 5495 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt:74` · lockFor，379 buildApkInternal，4465 buildWebViewBehaviorBlock | 网页打包 · WebBehaviorEncoding.kt 组行为块，PackageIdentityView.kt 映射已解析身份 | ApkBuilder 保留按包 Mutex、签名、构建 IO 及原发布次序 | 同包并发、取消或输出条目差异即撤，壳模板独立核验 |
| M12 · O | 5097 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:31` · lock，1851 submitSessionAnswer，1958 applyAnswerInsideTransaction，4549 stepBuildFts4IndexBatch | 题库 · QuestionGradeInputs.kt 只投影题位，QuestionFtsBatchPlan.kt 算批次界限 | 原库保留 ReentrantLock、双连接与 state.inTransaction，原调用线程，禁止锁内挂起 | 答题中断或 FTS 恢复不等即退委托，旧副本复测 |
| M13 · O | 4827 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:126` · selectChatHistoriesForExport，777 globalMutex，1795 repairAssistantReplayHistory，2041 commitConversationCompaction | 对话历史 · ChatExportSelection.kt 只筛选，ChatReplayRepairPlan.kt 只生成修复意图 | ChatHistoryManager 留 globalMutex、chatMutexes、原 Room 提交与 IO，上下文锁序不调 | 同会话压缩竞态或变体重放不同即撤，不反迁库 |
| M14 · U | 4825 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppWebViewCards.kt:445` · AdBlockCard，1869 parseHostsMappingsInput，2231 BrowserToolbarCard | 网页打包 · HostsMappingParser.kt 仅解析，WebCardContent.kt 提取无状态卡片体 | 原 Compose 表单及保存事件在主线程，保留顶层 JVM 门面 | 输入顺序或重组丢草稿即退 |
| M15 · U | 4773 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:162` · WebViewActivity，535 launchFileChooserIntent，1563 clearWebViewRefs | 网页打包 · ChooserIntentSpec.kt 生成描述，RetiredViewMatch.kt 判退役对象 | Activity 留注册、结果、WebView 引用和 UI 线程销毁 | 旧选择结果写入新页面或重复释放即退 |
| M16 · C | 4741 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:254` · OpenAIProvider，2013 parseXmlToolCalls，3420 executeResumableResponsesStream | AI 提供商 · 只读提案 XmlToolCallProjection.kt 和 ResponsesFrameView.kt | 兼容 open 方法、请求、流、取消与快照回调原地，禁止第二个网络调用或会话 | 旧 Java 重载、工具闭合、续传身份变化即撤提案 |
| M17 · P | 4676 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPageExecutionSupport.kt:1389` · browserTextSelectionScript，2538 playwrightLikeInputRuntimeJs，3530 evaluateJavascriptAsync | 浏览器 · SelectionScriptSource.kt、PlaywrightInputSource.kt 只生成脚本文本 | 原 StandardBrowserSessionTools 持 token、WebView 和主线程求值，保顶层函数 | 字节、转义、旧文档拒绝结果漂移即撤 |
| M18 · P | 4636 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:294` · parseComposeDslFilePickerRequest，1143 dispatchActionInternal，1803 dispatchActionInternal | 扩展 UI · ComposePickerRequestParser.kt 解析请求，ComposeModifierArgs.kt 只算修饰参数 | 双 dispatchActionInternal 作用域各自保留，事件、选取器及重组在原 UI 宿主 | 同输入双派发、取消后写回或状态键变即撤 |
| M19 · O | 4485 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:111` · createSessionOnMain，3063 buildBrowserState，4376 closeSession | 浏览器 · BrowserStateFields.kt 投影状态字段，BrowserBackDecision.kt 只算返回决定 | 创建与关闭仍归共享会话，主线程取 WebView 值，禁后台持引用 | 迟到回调误关新页或全屏返回顺序变化即退 |
| M20 · O | 4367 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:306` · buildLexicalQueryTokens，1237 applySupersessionInTx，2676 rebuildVectorIndices | 记忆 · MemoryLexicalTokens.kt 算词元，MemoryRebuildBatch.kt 只规划批次 | MemoryRepository 按 profile 保留 ObjectBox 事务、向量写入和 IO，Rust 算法不搬 | 索引重建取消、切空间或替代关系错误即撤 |
| M21 · U | 4350 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/Strings.kt:9` · _currentLanguage，44 lang，983 batchImportResult | 词典 · LanguageGetterMap.kt 描述转发键，BatchStringRoutes.kt 核对词典路由 | Strings._currentLanguage 与 context 仍唯一，原状态更新线程，getter 实时求值 | 切语言缺失重组、代理环或参数不一致即退 |
| M22 · O | 4349 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:137` · ChatViewModel，1551 resolveRewindTimestamp，3685 startConversationAuditPaging | 聊天 UI · RewindCandidate.kt 映射时间候选，ChatAuditPageRows.kt 投影审计行 | ChatViewModel 保留原协程、分页作业及会话切换，查询仍经仓储 | 切会话后旧分页写入或回退时间错即退 |
| M23 · O | 4311 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1185` · mergePackageScanCandidateResults，2335 parseJsPackage，2740 installOrUpdateToolPkgArtifact | 扩展 · ScanCandidateOrder.kt 合并候选，PackageMetadataFields.kt 提取解析结果 | PackageManager 保留单例、扫描缓存、安装与发布原线程，禁止解析阶段注册 | 重复候选次序或安装失败后状态不同即退 |
| M24 · P | 4225 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:181` · resolveLinuxCodeSearchTarget，1162 writeFile，1792 copyFileCrossEnvironment | 文件工具 · LinuxSearchInput.kt 投影映射后参数，CrossCopyPlan.kt 算分块描述 | 原 open 写方法、权限决策、Linux 映射及跨端 IO 仍在原后端 | 跨端取消、原错误分类或路径授权变化即退 |
| M25 · C | 4023 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:120` · PromptHookToolSchemaCodec，1352 sendMessage，2633 finalizeAssistantResponse | AI 执行 · 只读提案 PromptHookFields.kt 做 schema 映射，AssistantFinishView.kt 产只读终态 | EnhancedAIService 原协程、取消和工具闭合，Room 确认后才发布 | 工具重复、取消仍入成功或用量错误即撤提案 |
| M26 · R | 3931 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:201` · ReaderCanvasSurface，543 settlePageTurn，2644 drawCurlFrontShadows | 阅读 · 同模块 CurlShadowGeometry.kt 计算绘制参数，TurnHint.kt 提供方向投影 | ReaderCanvasSurface 持位置、位图租约和手势，主线程绘制，禁跨入 app | 取消翻页、选区或无障碍焦点变化即撤 |
| M27 · O | 3844 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:137` · resolveBrowserDownloadSegmentThreadCount，490 BrowserDownloadManager，2292 configureTaskSegments | 下载 · DownloadSegmentBounds.kt 算分段，DownloadTaskFields.kt 仅投影持久字段 | BrowserDownloadManager 保留任务、合并、持久化和 IO，系统下载独立 | 断点续传、校验、取消误发完成即退，保留旧任务 |
| M28 · O | 3684 | `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:139` · stagedWrites，152 onRunSettled，1659 handleFsWriteCommit | AI 工具 · StageCommitFields.kt 校验冻结元数据，ToolCallKeys.kt 仅构建原调用键 | ConversationTools 保留批准、在途去重和 stagedWrites，沿原挂起与锁边界 | 重复提交或清理阻断结算即退，合 589 |
| M29 · R | 3468 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:816` · isReaderSessionStale，1790 applyDirectReaderPaginationBatch，2935 completeComposePageTurn | 阅读 · 同模块 PaginationWindowFields.kt 投影窗口，PageTurnTarget.kt 算页边界 | ReadBookController 留会话检查、分页作业和主线程发布，不依赖 app | 旧批误覆盖、章节切换或手势重复提交即撤 |
| M30 · O | 3446 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:899` · cancelMessageInternal，2439 claimStreamingSnapshot，2637 persistStreamingSnapshot，2701 completeAssistantResponse | AI 流 · TurnCancelDecision.kt 归类取消，TurnSnapshotFields.kt 投影同一次快照 | MessageProcessingDelegate 保留流收集、原子认领、持久化等待和完成原协程 | 写失败仍发布、旧回合覆盖或完成两次即退 |

**上游与生成来源。** `libraries/webtoapp/build.gradle.kts:11–18` 的 prepareWebToApp 取 upstream.json、source-patches.json 和上游目录，34–39 接入生成树。六个词典文件由上游维护者评审词键分区，M21 仍是唯一语言入口。其余四个由上游 WebView、构建、表单、Activity 维护者审阅。主仓集成方只对来源、覆盖和原有调用做差异检查。`libraries/nightmare/build.gradle.kts:9–21` 的 prepareNightmare 同时声明原始来源、UI 适配和 native 输入，M03、M08、M10 仅可反馈职责建议，主仓不切原执行链。阅读 R 的依据是 `libraries/reader/upstream.json` 和实际模块路径，需先判断本地适配和来源归属。仅凭路径不认定为可改的自有文件或已打包内容。C 两份仅通过现有兼容调用方做行为对照。

### 5.5 合单、排他和回滚次序

1. 用仓库相对路径作唯一写入键，第 5.2 节的源文件列按责任合并，同一文件所有原号一次评审。声明定位不分配写权。第 5.3 节默认只核证据。若需源码调整，先交还下列原单。M 各编号只编辑本行原件和本行同包提案中获准的文件。共用门禁单独串行处理。真实提交前比较文件交集，非空即合并或拆回接口提供方。
2. 对 B 逐行清单 1127–2211 与 A5r 的源路径求交，共 12 个同文件冲突。A2＋A4 共管的五份按 A4 主单合入，分别为 AgentSettingsPage（030–031）、ChatAppearanceSettingsScreens（219–226）、EnvironmentVariablesScreen（242–257）、MemorySettingsScreen（276–277）、ToolPermissionSettingsScreen（314）。仅与 A4 相交的五份为 AiScreens（012–023）、AntigravityAccountPage（037–038）、QuestionBankManageSubPages（351–357）、WebToAppAppearanceActivity（577–578）、EngineModelPanel（612–613）。KiyoriToolboxSettingsPage（065–066）归 A2，ConversationToolsPanel（611）归 A3。另有 M22 ChatViewModel 与 A3、A4 相交，归 A3 主单。上述主单独占实际文件，表中责任方提供接口和验收，不开平行编辑。AccountWeb 与 KiyoriApplicationSettingsPages 是 NAV 联调点，未计入 12 份交集。B686 与 B002 同归 NAV。A5i、A5u 的 IPC 和阅读装配由原单提供，AUTH、BOX、READ 只切各自消费端。A1 同验天气文件和 B667、668、672–675、703、721，A6 仅由门禁单逐键处理。
3. 与本轮 04/05 合并跨进程接口和宿主测试，06–15 共同验收主题、手势和无障碍，16–20 验协程、取消和生命周期。21/23 接 DB 与 M13 的真实库及恢复，22 接 M12/M20，32 接 QB 页面、文件和天气，28/29 接 M22、28、30 与引擎结算，30 接 M17、19、27，33 接账号，35 与 B 负责安全、日志脱敏及 Manifest。36 只审词典契约，38 只审 B609/612 的可删证据，40–43 的 Rust、JNI、脚本及伴生运行时只消费对应接口证据。若同时涉及 21/28 的 ChatHistoryManager，以 21 的数据单为唯一文件编辑者。M28 和 B589 同批，保留两份文件各自的 owner。B721 的 ChatAppearanceSettingsScreens 由 A4 主单按 APPEAR 证据执行，WeatherRepository 交 A1，其他两个归 LOG，35 提供负例。跨篇数字不重复记收益。
4. 唯一门禁单持有 `ci/script/check_architecture_boundaries.py`、`ci/test/test_architecture_boundaries.py`、`config/architecture/package-ownership.toml` 和本篇涉及的 `config/architecture/` 锁。统一收 B 及本篇候选，先看原规则下的新增和消失，再逐条审合法变化。锁与实现需要原子落地时合入同一串行 PR，其他单只提交证据。先退相应锁差量和触发它的委托，再撤无消费者的内部适配。无须恢复旧数据格式，也不得直接重建快照。

## 6. 兼容性、风险与红线核对表

| 检查面 | 保留白名单与交付边界 | 阻断与回滚 |
| --- | --- | --- |
| 版本与身份 | 自有 APK 固定 0.1.0 / 1，保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal 与 BuildConfig.OPERIT_MARKET_COMPAT_VERSION | namespace、应用 ID、签名调用或市场判断漂移则退该单 |
| 技术与进程 | 原生 Kotlin、Compose 与既有 Rust/JNI。保留 :reader 单向依赖、:nightmare 原版 MainActivity、HarnessViewModel、命名空间和执行器、:webtoapp:shell 独立模板 | 进程、导出、生命周期或入口变化即停，原件只读 |
| 状态与通信 | Shell、Browser Runtime、下载、题库、记忆、授权、密文和 Room 各归原 owner。保留 `apps/android/src/compatibility/` Java/AIDL、JNI 签名、native 协议、公开包名及符号、历史路由和 `.operit/config.json` | 任何第二实例或静默重试、降级、直连均阻止合入，失败必须可见 |
| 数据与恢复 | 保留旧偏好、备份、实体、索引、UID、`apps/android/objectbox-models/default.json` 和 `apps/android/objectbox-models/default.json.bak`。不升级 ObjectBox，不改持久格式 | 只用隔离副本验升级，未过不换锁。数据回退采用既有同版本兼容备份与原交换事务，禁止降级覆盖活库 |
| 来源和离线依赖 | `libraries/terminal` 只核父仓引用。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、`local.properties`、`work/` 及来源锁 | 不删不改为联网取回，不替换原版执行器，不动许可证 |
| 文档与证据 | 不改根 README.md、README.en.md、docs/TODO/history/。若今后确需改根说明，须先记录目标读者、变更理由、权威来源、排版验证、双语核对 | 历史证据原样保留，所有动态项保持待验 |

## 7. 防退化制度与自动化守卫设计

- **逐边账本。** 在现有架构单测增加参数化正反例。按“规则、归属、源路径、目标、引用种类”计次，另存原号和源码行作追溯。候选不得新增未审依赖，新增拒绝项必须清零。先检查所有新文件恰有一个 owner，再查禁根、允许根、继承消耗，禁止扩大包根、删禁根、空置正向表、加星号继承、移文件规避或全量重录。注入别名、Java static、星号、重复全名、同路径双 owner 和超额继承，逐一断言拒绝。迁移后旧源与新源合计不能产生第二条未审边。
- **契约与集合。** 对 B663 用语义重排正例、进程及 authorities 变化反例。B664–682 按精确路径、API、参数、次数和单行锁审变更，旧备份、坏副本和失败回滚缺一不可。对 B705 构造同数换路径反例，对 B708 分开保留 import 和代码引用。B725–728 在同一函数内定位唯一 MaterialTheme 调用并按括号层级绑定实参，检验颜色、字体、形状和透传。具名参数换序可通过，空内容、被遮蔽形参或另一处无关调用不得通过。视觉裁决前旧色板冲突仍报。
- **所有者与时序。** 纯 JVM 夹具记录锁进入、读取、校验、写入、确认、发布、取消、释放的顺序，不记录业务正文或凭据。以“确认失败后无成功发布、每个代次终态最多一次、旧代不能写新状态”为不变量。B589 模拟清理失败仍结算，ENV 模拟全局成功且包级冲突，M12 断言评分写入不逸出事务，M13 断言同对话重新检查范围，M17/M19 断言旧文档和旧 WebView 不能覆盖当前页面。跨库或跨进程原子性不得由 JVM 模拟结论替代。
- **文件准入。** 每次比较跟踪文件、来源类别、声明和实际调用点。新增超千行先提示归属、状态和可分离职责，行数本身不触发删代码。新帮助文件限原 package 和无状态 internal 声明，检查无新单例、数据库、可变缓存、协程根或网络连接。对 public、protected、open、顶层 Java 文件类和默认参数对照编译前后 ABI。原实现带文件私有依赖时先传不可变参数，不为拆文件扩大可见性。脚本字符串和双语指令以原字节、顺序、占位及空值为金样。

## 8. 后续实测与 `verification_pending` 清单

以下均为具备相应输入后在产品仓单独执行的建议，未运行。每次 Gradle 串行执行。筛选套件前先核测试发现数量，零用例不算通过。旧诊断未闭合时保留失败证据，不能因候选少报几条就宣告整门通过。

| 验证号 | 状态 | 对应发现 | 建议命令及补充操作 | 验收判据 |
| --- | --- | --- | --- | --- |
| V39-01 | verification_pending | F39-01、06、07 | `.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --phase m03`，基线和候选各留完整输出 | 当前真实分母逐项还原，分开 A5r、A7–9 与前七批，候选无未审新边，最终全量退出成功 |
| V39-02 | verification_pending | F39-01、06、07 | `.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_architecture_boundaries.py`，补第 7 节正反例后重跑 | 禁根、全名、同数异集、继承超额、主题缺内容均能被拒 |
| V39-03 | verification_pending | F39-01、02 | `.\gradlew.bat :app:testDebugUnitTest --tests "*CodexQuota*" --tests "*Antigravity*" --tests "*RuntimeSandboxStorageAndWorkspaceContractTest"`，加结算故障夹具 | 旧全局额度不恢复，换代拒旧回调，清理和结算各一次，越界读取失败 |
| V39-04 | verification_pending | F39-03 | `.\gradlew.bat :app:testDebugUnitTest --tests "*AppDatabase*" --tests "*RoomDatabase*"`，另用隔离设备副本逐级迁移、旧包恢复并中断换库 | 34 至 37 各步完整性、外键和消息变体无损，坏包失败后原库可开，不含凭据 |
| V39-05 | verification_pending | F39-04 | `.\gradlew.bat :app:testDebugUnitTest --tests "*EnvironmentEditorCommitTest" --tests "*PackageEnvironment*"`，另验空间切换与退出 | 部分提交仅推进成功键，冲突保留草稿，原空间单一实例 |
| V39-06 | verification_pending | F39-05、03 | `.\gradlew.bat :app:testDebugUnitTest --tests "*QuestionBank*" --tests "*ChatHistory*" --tests "*MessageProcessingDelegateTest"`，补并发答题、索引暂停和持久化拒绝 | 锁内重读且无重复判题，断点可续，未确认正文及工具不发布 |
| V39-07 | verification_pending | F39-06、07 | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriSoftwareHome*" --tests "*KiyoriShell*" --tests "*KiyoriThemePack*"`，另做真机明暗、分屏、字体和来源返回对照 | 账户退出只消耗一次，重建不串页，主题预览可撤，视觉冲突有裁决 |
| V39-08 | verification_pending | F39-02、05 | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserDownload*" --tests "*KiyoriBrowserHome*"`，真机切 WebView、前后台、取消下载、恢复分段 | 同一共享会话，旧视图回调无效，系统与内部任务不互接管，合并一次 |
| V39-09 | verification_pending | F39-05、08 | `.\gradlew.bat :app:testDebugUnitTest --no-daemon --console=plain`，加入 M09、17、18、24 字节及 ABI 对照，核来源锁与 R 模块独立行为 | 门面和默认参数不漂移，原始脚本逐字节一致，上游及兼容输入无差异，未测的库现场不得签收 |
| V39-10 | verification_pending | F39-01 至 08 | `.\.venv\Scripts\python.exe -B ci/script/check_formal_readiness.py --repository . --require-main`，随后 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` 并核验实包 | 准备检查和构建成功，应用身份、Manifest、进程、独立壳和离线输入符合原合同，构建不能替代 V39-03 至 09 的现场验收 |

### 可核验源码摘录

#### F39-01 · ExecutionRoute.BuiltInPlan.profile

`apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt:44-47`

```kotlin
    class BuiltInPlan(
        val plan: TurnPlan,
        val profile: AccountInferenceProfile,
    ) : ExecutionRoute
```

运行时类型直接出现在构造参数和公开属性上。迁移前须核对两处签名与调用方编译结果，单删导入无法隔离依赖。

#### F39-01 · LocalEngineLinkStore.readCodexRateLimits

`apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:561-564`

```kotlin
    fun readCodexRateLimits(): com.kiyori.runtime.engines.codex.CodexRateLimitSnapshot? {
        clearCodexRateLimits()
        return null
    }
```

返回类型仍引用旧快照，实际读取却清理旧状态并返回空。B580 与写侧 B581 应分别核对，保留兼容签名也不得恢复无身份区分的全局写入。

#### F39-02 · CodexEngineAdapter 中的 settledRun 与 convTools

`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1872-1877`

```kotlin
        val settledRun = activeRunId
        val convTools = toolHandler as? com.kiyori.integration.ai.engines.ConversationTools
        if (settledRun != null && convTools != null) {
            runCatching { convTools.stagedWrites.cleanupRun(settledRun) }
            runCatching { convTools.onRunSettled(settledRun) }
        }
```

存在活动轮次时，具体类型转型仍决定两项清理是否触发。用装饰过的处理器复核，同一轮的暂存清理与结算都应按原关闭语义执行一次。

#### F39-02 · ConversationTools.onRunSettled

`apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:156-160`

```kotlin
            val keysToDrop = callEntries.entries
                .filter { it.value.runId == runId.value && it.value.deferred.isCompleted }
                .map { it.key }
            if (callEntries.size > 256) {
                keysToDrop.forEach { callEntries.remove(it) }
```

结算只在容量条件满足时移除本轮已完成条目。不能将未转发回调推定为每次都会遗留缓存，也不能清空尚在活动的其他轮次。

#### F39-03 · RawSnapshotBackupManager 中的 closeActiveInstanceForMaintenance

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:543-546`

```kotlin
                    ObjectBoxManager.closeAll()
                    // SNAP-03: 同步关闭题库活动 SQLite 连接，防止替换 files/Kiyori/question-bank 期间并发写入。
                    QuestionBankWorkspace.closeActiveInstanceForMaintenance()
                    AppLogger.i(TAG, "restore closed databases (room + objectbox + questionbank) under maintenance barrier")
```

替换前同时涉及 ObjectBox 和题库连接。拆分后仍应在同一维护屏障下确认原连接关闭，再进入目录替换。

#### F39-03 · AppDatabase.CURRENT_SCHEMA_VERSION

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1401-1402`

```kotlin
        // Room 和备份预检共用版本。两处分别写数字会导致新建库无法从同版本备份恢复。
        const val CURRENT_SCHEMA_VERSION: Int = 37
```

原库与备份预检共用版本 37。文件摘要更新本身无法证明旧库恢复和异常回滚可用。

#### F39-04 · EnvironmentVariablesScreen 对 PartialFailure 的处理

`apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:305-308`

```kotlin
                is EnvironmentCommitResult.PartialFailure -> {
                    baselineValues = applyCommittedEditsToBaseline(baselineValues, result.savedEdits)
                    hasUnsavedConflict = result.failureKind == EnvironmentCommitFailureKind.CONFLICT
                    partialRetryAvailable = true
```

部分提交仅推进已保存项的基线，冲突和重试资格各有状态。回归须检查余下草稿能保留且已成功项不再提交。

#### F39-04 · MemorySettingsScreen 的 MemoryViewModel 键

`apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:132-135`

```kotlin
    val viewModel: MemoryViewModel = viewModel(
        key = "settings:$resolvedSpaceId",
        factory = MemoryViewModelFactory(context.applicationContext, resolvedSpaceId),
    )
```

同一个空间参与实例键和工厂构造。拆出显示层后应核对同空间复用与切换空间隔离两条路径。

#### F39-05 · submitSessionAnswer 调用 applyAnswerInsideTransaction

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1867-1872`

```kotlin
        val now = nowIso()
        state.inTransaction {
            applyAnswerInsideTransaction(
                state = state,
                sessionId = sessionId,
                collectionId = meta.collectionId,
```

判题接收的是当前事务的状态连接。保持原锁内题位校验和事务边界，验收中断时不得留下部分答题状态。

#### F39-05 · MessageProcessingDelegate.persistStreamingSnapshot

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2641-2646`

```kotlin
        persistStreamingAuditSnapshot(state, contentSnapshot)
        val projection = AssistantReplayHistoryProjector.project(contentSnapshot)
        if (AssistantReplayHistoryProjector.projectedEligibility(projection) != AssistantReplayEligibility.NONE) {
            addMessageToChat(
                state.chatId,
                state.aiMessage.copy(content = projection.content)
```

代码先调用审计持久化，再判投影资格，加入对话的正文取自投影。这里能证明调用顺序，底层写入确认和取消仍须分别验收。

#### F39-06 · AccountWeb 的 exitPresentation

`apps/android/src/main/java/com/kiyori/app/ai/navigation/AccountWeb.kt:100-103`

```kotlin
            pendingForegroundUrl = pending,
            onPendingForegroundUrlHandled = { pending = null },
            exitPresentation = KiyoriBrowserExitPresentation.MINIMIZED_INDICATOR,
            systemBackEnabled = true,
```

账户网页直接消费最小化退出形态并启用系统返回。刷新消费者集合时须保留这个入口及其一次性返回语义。

#### F39-06 · KiyoriSoftwareHome 的 WeatherConditionIcon

`apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:846-850`

```kotlin
                        WeatherConditionIcon(
                            condition = state.condition,
                            isDay = state.isDay,
                            modifier = Modifier.size(23.dp),
                        )
```

首页图标使用当前天气和昼夜状态。对照实际分支修正旧符号清单，避免仅为匹配历史文本复活旧实现。

#### F39-07 · KiyoriBrowserTheme 的 content 参数

`apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:14-17`

```kotlin
        colorScheme = resolved?.colorScheme ?: MaterialTheme.colorScheme,
        typography = MaterialTheme.typography,
        shapes = resolved?.shapes ?: MaterialTheme.shapes,
        content = content,
```

当前调用明确透传内容，色彩和形状另有解析逻辑。B726 的槽位判断要与视觉策略分开验收。

#### F39-07 · ARCH050 的 expected 拼接

`ci/script/check_architecture_boundaries.py:1441-1446`

```python
        expected = f"{theme_call}(colorScheme={colors},{motion}typography={typography},shapes=KiyoriMaterialShapes,"
        if body.count(expected) != 1 or body.count(theme_call + "(") != 1:
            errors.append(f"ARCH050 Material theme must use its resolved colors, typography and shared shapes: {path}")
        if path != M05A1_SETTINGS_THEME_PATH and path != M05A3_DESIGN_THEME_PATH:
            if expected + "content=content" not in body:
                errors.append(f"ARCH050 theme must render the supplied content: {path}")
```

第二项检查重用了包含形状与排版的完整前缀。前缀变化可同时触发两条诊断，应独立拒绝空槽、错槽或重复渲染。

#### F39-08 · Nightmare 的 sourceLock 与 originalSources

`libraries/nightmare/build.gradle.kts:12-14`

```kotlin
    sourceLock.set(layout.projectDirectory.file("upstream.json"))
    originalSources.set(layout.projectDirectory.dir("upstream"))
    foxletSources.set(layout.projectDirectory.dir("foxlet"))
```

构建输入分别指向来源锁、原版树和 Foxlet。按物理行数排序不授予这些输入或原执行器拆分权限。

#### F39-08 · prepareWebToApp 的 sourceLock 与 sourcePatches

`libraries/webtoapp/build.gradle.kts:13-15`

```kotlin
    sourceLock.set(layout.projectDirectory.file("upstream.json"))
    sourcePatches.set(layout.projectDirectory.file("source-patches.json"))
    upstream.set(layout.projectDirectory.dir("upstream"))
```

构建将来源锁、补丁清单和上游目录分开登记。审阅长文件时保护整组输入，不能直接改写原件或生成树。
