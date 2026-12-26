---
id: "77"
wave: 13
title: "浏览器用户脚本的更新、启停与同步"
category: "扩展生态和工作台协作"
scope: ["apps/android/src/main/java/com/kiyori/runtime/browser/userscript/", "apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt", "apps/android/src/main/java/com/kiyori/runtime/browser/extension/BrowserDevelopmentTools.kt", "apps/android/src/main/java/com/kiyori/feature/browser/", "apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/userscript/", "apps/android/src/test/java/com/kiyori/runtime/browser/userscript/", "apps/android/src/test/java/com/kiyori/feature/browser/WebSessionUserscriptUiPolicyTest.kt"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20260828-browser-logs", "20261226-wave0-deadcode-arch-docs"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 3
verification_pending_items: 6
---

# 77 浏览器用户脚本的更新、启停与同步

## 1. 审计目标、范围、前置基线与扫描方法

沿正常用户检查更新、确认、启停、切换页面、同步值和删除项目检查当前修订、状态与标签页副本。只读核对双库 main、双方 AGENTS、产品 CONTEXT、[总索引](../00_MASTER_INDEX.md) 和已归档课题。完成状态仅指静态审计，未运行脚本、构建、测试、Lint、安装、联网或设备操作。不审网页通信安全、权限、网络策略或脚本执行技术。

`docs/doc-src/contracts/browser.md:220-221,266-269` 与 `docs/doc-src/architecture/browser_extension_development.md:113-115` 区分会话挂接与 AI 写入约束。`docs/doc-src/architecture/browser_plugin_platform.md:52-53,105-115,182-188,323-325` 区分内置插件与可删除项目，要求完整源、只读检查、逐项确认、匹配诊断、定向分发与项目清理。第 91–99 行为历史快照，按后文和 HEAD 复核。

| 前置基线 | 本篇处理 |
| --- | --- |
| `20260828-browser-logs` 的 `07-专项问题调查/2026-08-28_浏览器与播放器交接复核/16_browser_runtime_diagnostics_and_menu_optimization.md:29-55`，`20261226-wave0-deadcode-arch-docs` 对应 `work/20261226-wave0-arch-deadcode-docs/plan.md:1866,1980,2052,2126` | 前者查 provider 诊断，后者列大文件。旧 UI 清单只列抽屉和行数。检索 A–E 施工图，B 的网页日志、D 的操作覆盖和 E 的体积不提供本篇状态结论。 |
| [08](08_edge_to_edge_insets_and_deprecated_apis.md) F08-03 → [46](46_synthesis_dedup_and_conflict_resolution.md) G058 → [50](50_synthesis_execution_work_orders.md) W079 | 编辑器符号栏与 IME 保持原单。09 的选择器、13 的静音、14 的 Compose 计数、24 的磁盘调用、34 的语法清单仅交叉，未转计。 |
| [25](25_okhttp_pooling_and_proxy_consistency.md) F25-05 → G196 → W012，[30](30_browser_webview_downloader_and_adblock_audit.md) F30-01 → G225 → W060 | 第 50 篇第 655 行已将管理器交 W012。这里只交管理器差量与断言。30 的规则回调、WebView 退役和 Profile 发布前回收留原单，本篇即使标签保持打开也可观察。 |
| [48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 R48-10 | 以唯一所有者、旧代不得覆盖、失败可见和文件互斥为准。先查 50 逐路径表，再按拟改文件名查 51–76 各篇第 5 章，除 W012 外未命中。 |

## 2. 现状量化画像与热点分布

`git ls-files 'apps/android/src/*[Uu]serscript*.kt'` 返回 47 个跟踪文件。按路径分组，`rg -n` 查调用和分支，`rg --count '^'` 计物理行，测试按 `@Test` 出现行统计。47 个文件做清单与关键字筛查，6 个指定入口按本题路径追踪，共 4,330 行。另 41 个按调用和反证选段，未逐行全审。无同名路径的宿主和工具入口另查，不并入分母。

| 区域 | 分母与热点 | 核查边界 |
| --- | --- | --- |
| main/runtime 下 userscript | 23 个。其中管理器 2,893 行、仓库 1,196 行，合计占六入口 4,089/4,330 | 查候选、提交、启停、页面基线、跨标签事件和删除。 |
| 同目录其余指定入口 | 解析器 109 行、导入协调器 79 行、通知器 23 行、标签状态 30 行，均含在上行 23 个内 | 查版本与四组匹配字段、导入汇合点、通知字段和清理键。 |
| main/feature 与 compatibility | 6 个界面文件、4 个兼容文件 | 读列表展示与更新计数、模型、持久化边界。未审布局或改变兼容入口。 |
| test | 运行时 13、界面 1，共 73 行命中 `@Test` | 计源码标注，未统计成功率。未覆盖其他命名的集成测试。 |

已有反证包括 `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/UserscriptMatcherTest.kt:11-24,230-248` 的无正向规则及排除优先、`apps/android/src/test/java/com/kiyori/runtime/browser/userscript/UserscriptPageStatusPolicyTest.kt:16-55` 的单次状态、`apps/android/src/test/java/com/kiyori/runtime/browser/userscript/UserscriptManagementPolicyTest.kt:19-78,145-161` 的更新分类与逐项删除、`apps/android/src/test/java/com/kiyori/runtime/browser/userscript/storage/UserscriptStorageTransactionTest.kt:10-26` 的修订恢复。这些断言无法直接判定第二次状态合并、迟到检查或另一个活动标签的读值。

## 3. 制度性与根因诊断

### 更新、确认与最终提交

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:2072-2105` 将单项和多项操作交同一管理器。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/install/UserscriptImportCoordinator.kt:26-44,67-76` 用 requestId 结算选择、取消和超时。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:715-755` 收到本地结果才创建 LOCAL_FILE 预览，用户确认后才写入。取消选择不更改旧脚本。

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptMetadataParser.kt:16-32,54-77` 从元数据块取名称、版本和两个 URL，缺版本记 0。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:162-199,374-390,1113-1135` 按 updateUrl、downloadUrl、sourceUrl 选第一个非空引用，实际只读一个响应。比较器按数字段和字符串段比较，检查仅接受更高版本。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptManagementPolicy.kt:103-155` 计算候选差异，管理器第 916–924、950–975 行分别走待确认或直接应用。仓库第 202–229、249–262、292–352 行防旧修订、降版和身份变化，校验暂存哈希，提交异常中止事务。这些检查没回答预览是否只有更新说明。

人工启停走仓库第 393–425 行，启用前检查兼容性。手动更新默认沿用原 enabled，见第 318–320 行。`apps/android/src/main/java/com/kiyori/runtime/browser/extension/BrowserDevelopmentTools.kt:140-141,157-158,184-186` 明确关闭新提交的 AI 脚本，启停或删除后同步。不得把 AI 默认关闭推广到所有人工安装。

### 筛选和当前页反馈

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptMatcher.kt:47-104` 的 matches 委托 diagnose，先核子框架、空地址和两类排除，再判断无正向规则、match、include。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:654-683` 与 `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptPageStatusPolicy.kt:17-56,74-77` 共用判据，后者只诊断顶层。保持相同 URL、顶层上下文和支持条件比较，不能把子框架差异当作筛选错误。

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:943-943,1146-1155` 分别触发新文档强制重置、有效历史更新。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:273-305,2671-2705` 强制重置会清空状态，同文档变更则重算后合并。`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptSheet.kt:441-449,815-823,867-882` 优先展示管理器提供的非空状态，即使规则计算正确也会显示旧结果。

### 跨标签值与项目退出

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:146-149,1788-1852,2088-2144,2774-2806` 将四种单键或批量写删放入 IO 协程，每键先取旧值、再提交、再向其他会话发送。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptStorageNotifier.kt:5-22` 封装脚本 ID、键、前后值和 remote。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt:179-202,338-338,441-458,952-970` 本地先写副本再通知，远端事件只触发监听。磁盘、事件、读取三处需分别验收。

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/userscript/storage/UserscriptJsonStore.kt:310-325` 删除注册项、资源索引、值、关联草稿和日志。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:447-459` 再处理修订目录，失败时只有警告，不能据成功提示判定物理目录已清空。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:602-638,801-817,1016-1054` 分开处理关标签与删项目。删除项目不应要求关闭仍供其他脚本使用的标签。

## 4. 发现清单（Findings）

| 编号 | 等级 | 证据与符号 | 影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F77-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:374-390,255-262` checkForUpdate、install | 更新地址仅返回更高版本的元数据时，确认后可能把只有头部的文件设为活动修订 | 检查响应直接充当安装正文，暂存校验只证明字节一致 | 中 | 保留已安装修订和来源，不自动换源 |
| F77-02 | P2 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:2671-2691` rebuildSessionBaseline | 停用再启用或同页地址由排除转匹配，列表仍可显示停用或未匹配 | 新基线匹配时无条件复用同 ID 的旧状态 | 中 | 不自动刷新页面，不伪造成功 |
| F77-03 | P1 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt:194-202,338-338,952-966` dispatchHostEvent、getValue | 远端监听收到新值，回调中读取或枚举仍见旧副本，删除也会残留 | 接收只通知，读取闭包未同步 | 中 | 不改 GM 签名与定向事件 |
| F77-04 | P1 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:447-459,784-818` deleteUserscript、persistValue；`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:2094-2097,2114-2117` | 并发同键写删可能报告错误旧值，已受理写入晚于删除完成时可能重新创建孤立值文件 | 逐次存取互斥，读取、提交、通知入队与卸载未共同排序 | 高 | 不改值文件、兼容存储或旧数据 |
| F77-05 | P2 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStore.kt:6-29` saveTab、removeSession | 删除脚本而标签继续使用时，该项目标签快照留在进程内 | 清理仅按 sessionId，缺删除项目维度 | 低 | 不删除同标签其他项目，不清停用项 |
| F77-06 | P2 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStore.kt:166-193` setUpdateCandidate、retainInstalledState | 检查返回晚于删除或修订切换，旧候选可重新进入更新数与批量清单 | 写入未核对发起检查的修订及当前检查轮次 | 中 | 保留最终提交冲突检查 |

### 触发条件、反证和边界

- **F77-01** 已装完整 v1，维护者的版本检查地址仅发 v2 元数据，下载地址另存完整源码。若管理页接受候选，仓库第 312–325 行记录 v2，之后同版本检查返回空。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptSourceTools.kt:58-74` 已区分空正文，仓库第 537–565 行草稿提交走此校验，远程更新未走。单地址直接给完整脚本可正常工作。旧修订仍有历史，未断言永久丢失。
- **F77-02** 在匹配页等停用状态可见再启用，策略返回 MATCHED，旧 DISABLED 被写回。相同问题适用于旧 NOT_MATCHED。新文档已清空旧表，本页运行中、成功或失败也有合理保留场景。仅将同一有效文档与修订下的真实运行结果留给合并。
- **F77-03** 两个已打开的标签 A、B 运行同一项目，A 改键后 B 已收到事件。第 179–189、618–629 行监听表只保存回调和键等信息，第 494–505 行批读仍取原对象。即使只有单写者、没有消息乱序也成立。新文档经仓库第 700–702、745–747 行重读持久值，可能掩盖差异。
- **F77-04** 两次操作都读到 0，随后先后写 1 和 2，第二条旧值可能仍是 0。另一时序是合法写入已排队，用户先删项目，写入后落盘。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/userscript/storage/UserscriptJsonStore.kt:153-182,862-875` 对单次 I/O 加锁，缺文件返回空状态，insertValue 不同于第 328–334 行草稿保存，未查项目仍存在。未重现实际调度。
- **F77-05** 第 2164–2177 行管理器保存标签快照，只有第 638 行退出标签时清理。列表变化时第 220–225、558–600 行更新界面和菜单，但未清标签快照。兼容仓库第 244–248 行对新项目推进数值 ID，仅判残留，未推断重装后可读或永久泄漏。
- **F77-06** 管理器第 823–828、860–877 行先取旧项再等待检查，若等待期间已执行第 222 行过滤，返回后依旧可追加。`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptSheet.kt:336-336,479-503` 空搜索展示全部候选并统计。管理器第 1312–1317 行应用草稿主动清候选，仍挡不住更迟的检查。仓库第 208–212 行终检拒绝旧修订，本条只计错误展示和无效重试。

## 5. 分阶段打磨与重构方案

每行一名持有人，同表文件不交叉。W012 仅接收差量，其文件不派给本篇。测试除标明扩展外均为拟建。前一阶段的接口先与 W012 对齐，配对提交通过对应 V 后才合入，未通过则整对回退。

| 单号与唯一负责人 | 独占文件 | 差量、回滚和验收 |
| --- | --- | --- |
| 77-A 仓库维护者 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt`、`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptMetadataParser.kt`、`apps/android/src/test/java/com/kiyori/runtime/browser/userscript/storage/UserscriptUpdateSourceTest.kt`、`apps/android/src/test/java/com/kiyori/runtime/browser/userscript/storage/UserscriptValueCommitTest.kt` | F77-01、04，另为 02、06 提供既有 activeRevisionId 的只读投影。分开回撤完整性检查与值提交排序，保留已提交数据。V77-01、04，联验 02、06。 |
| 77-B 状态策略维护者 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptPageStatusPolicy.kt`、`apps/android/src/test/java/com/kiyori/runtime/browser/userscript/UserscriptPageStatusPolicyTest.kt`（扩展） | F77-02 合并纯函数，V77-02。与调用点同步撤回，保留原匹配器和运行状态枚举。 |
| 77-C 脚本值读取维护者 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt`、`apps/android/src/androidTest/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptStorageSyncTest.kt` | F77-03 仅同步已有值副本，V77-03。失败撤本次读端调整，保留持久值、既有监听和发送协议。 |
| 77-D 标签状态维护者 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStore.kt`、`apps/android/src/test/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStoreTest.kt` | F77-05 增加按已删除项目回收的内部方法，V77-05。回退只撤该清理与调用，不恢复已删数据。 |
| 77-E 更新列表维护者 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStore.kt`、`apps/android/src/test/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStoreTest.kt` | F77-06 约束候选更新、计数和检查结束，V77-06。回退撤本次入表条件与配套调用，保留仓库冲突检查。 |
| W012 原负责人 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt` | F77-02、04、05、06 只交下述调用差量及同号 V。F77-01、03 只送断言。保留原网络、取消、视图归属和既有合并顺序。 |

### 第一阶段　固定更新输入和检查有效期

77-A 复用元数据块边界，按现有编辑器的正文非空标准识别只有头部的 UPDATE 响应。限于已有本地正文、更新响应仅剩头部且无外部依赖正文的明确退化。历史仅靠 @require 工作或原本仅含元数据的项目不据此一刀切，应按既有样本验证，不能改变其安装资格。候选生成前拒绝，install 进入暂存前复核，复用检查失败反馈，不能显示“已是最新”。保持既有单响应完整脚本路径，不静默请求另一地址，不改变本地导入和版本排序。仅从同一仓库快照配对 `(item, activeRevisionId)`，不得把 version、updatedAt 当修订。

77-E 与 W012 将单项、全部检查接到相同的 `begin(id, revision) → finish(ticket, result)`。发起票据逐项目递增，结果、空结果、失败以及 finally 只结算对应轮次。已安装快照变更与过滤候选在同一状态更新内完成。若项目已不存在、候选基准不同或票据过期，拒绝入表并不计入可用数。保留确认前最后的仓库校验。

### 第二阶段　按提交顺序同步值

77-A 在原仓库内提供 `mutateValue(id, key, change, enqueue)`。用同一值操作互斥区串行核实项目、读旧值、沿原 store 写删并按提交顺序入队，四个入口逐键走它。删除持 installMutex 后进入相同互斥区完成注销，值操作不反取安装锁，避免下载期间阻塞所有值写入。W012 在接收时按原顺序排入同一消费者，替代独立调度后争抢先后。持锁仅提交和安排非阻塞通知，禁止等待界面。删除先行则报告操作已失效，写入失败不发成功事件，取消向上传播，不重试未知提交。回退先停止受理并排空，禁止重放。

77-C 让当前文档已有 storage 对象按项目 ID 可被接收函数定位，收到变更时先写同一对象或移除键，再调用原监听。以字段缺失表示删除，保留字符串形式的 JSON null，未注册监听也更新副本，不回发远端事件。对象随原文档退出，不另建持久库。先验证单写者，再交叉核对并发结果，不能仅以回调次数判同步成功。

### 第三阶段　收束状态合并和卸载

77-B 只在同一文档、同一修订、连续可运行且新基线匹配时保留 QUEUED、RUNNING、SUCCESS 或 ERROR，其余使用新基线及原因。W012 串行发布页面快照，重置或修订切换丢弃旧运行结果，不新增自动运行。77-D 以仓库确认删除的 ID 为准，在同一管理器顺序中与 saveTab 互斥，删除对应外层键，拒收已退役项目的晚到保存。单删、批删、工具删除共同消费有效安装快照，不能将尚未加载、临时筛选、停用或失败项当成删除。保留关标签时按 session 清理。回滚按消费者、提供者逆序，停止未通过的发布，不改旧存储。

## 6. 兼容性、风险与红线核对表

| 对照 | 必须保持 | 阻断或回退条件 |
| --- | --- | --- |
| R48-01、04、05 | 自有应用及辅助 APK 0.1.0/1、库 0.1.0，包名、命名空间、历史路径、路由、协议、兼容入口、AIDL/JNI 不变。reader 不反依赖 app，Nightmare 原执行器与命名空间不动，webtoapp:shell 独立，WebToApp 上游与来源锁只读，terminal 仅父仓引用 | 出现跨域修改或市场兼容版本漂移即撤。 |
| R48-02、03 | 浏览器持有页面，仓库持有修订和持久值，管理器只投影，标签存储只管会话数据。手动与 AI 的启用约定分别保留 | 禁止自动刷新、静默换源、失败改成功、复制仓库和自动降级。 |
| R48-06、07 | 注册表、数值 ID、不可变修订、草稿、日志、日记、GM 数据格式、ObjectBox 版本及 UID 备份原样保护。保留离线能力及受保护输入 | 旧件不明停写并保留，禁止清库、追扫历史目录或补删用户文件。未跟踪本机输入缺失不计缺陷。 |
| R48-08 至 10 | 两语 README、许可、署名、历史证据、生成物与来源保持不变。当前工作只交草稿 | 仅合成数据。禁止记录脚本正文、真实页面、用户值或凭据。合并前复核新增课题路径和原工单锁。 |

## 7. 防退化制度与自动化守卫设计

1. 更新表驱动测试以检查前后的活动修订、事务开始次数、候选集合和可用数为判据。完整更新成立，头部响应和过期回执不得写入。将同版不同 revision、取消后重查、批量部分失败列为必测。
2. 对页面状态做连续转换断言。相同输入下比较匹配器结果、基线、已展示状态和原因。保留同文档真实结果，同时让禁用、排除、重启用和新文档分别覆盖旧基线。回归若只比较单次 resolve 则不能放行。
3. 值操作用可控调度器与屏障固定先后，逐键核对提交前后值、通知序列、接收端回调中读取、删除后文件存在性。双标签与双脚本互为负对照。无真实设备结果只标单元证据，不能据此关闭 V77-03。
4. 变更审查按 77-A 至 E 和 W012 的文件清单触发同号用例，管理器变更联跑六项。缺样本、跳过、命令无匹配或结果不齐均保持待验。仅存合成编号、状态枚举、事件顺序和计数。

## 8. 后续实测与 `verification_pending` 清单

以下命令均未执行。共用前提为另获测试授权、产品根目录、既有 Android 工具链和依赖可用，先落实对应工单与拟建用例。设备项另需专用测试设备及安装授权，使用受控离线样本。

| 编号 | 状态 | 前提与建议命令 | 样本、通过与失败 |
| --- | --- | --- | --- |
| V77-01 | verification_pending | F77-01 / 77-A，拟建测试与本地响应替身。`.\gradlew.bat :app:testDebugUnitTest --tests "*UserscriptUpdateSourceTest" --tests "*UserscriptManagementPolicyTest"` | 已装 v1，完整 v2、仅头 v2、历史仅外部依赖样本、同版、降版、已换修订、取消本地导入。合法完整更新确认后切换一次，原有纯依赖行为保持，完整源退化为仅头时明确失败且旧源不动。上述退化进入候选、静默换源或误提交均失败。 |
| V77-02 | verification_pending | F77-02 / 77-B、W012，扩展方法尚不存在。`.\gradlew.bat :app:testDebugUnitTest --tests "*UserscriptPageStatusPolicyTest" --tests "*UserscriptMatcherTest"` | 同一页停启、历史地址从排除到匹配、同 URL 换修订、纯重算、强制新页。重启用为 MATCHED，同代真实成功保留，旧停用或跨代成功覆盖即失败。 |
| V77-03 | verification_pending | F77-03 / 77-C，拟建设备测试，支持现有用户脚本的 WebView，双标签。`.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.browser.userscript.runtime.UserscriptStorageSyncTest"` | A 单写与批写、删除、JSON null，B 有监听和无监听各一次。读值、批读、键列表与当前提交一致，监听中立即读到新值，来源不回响。只在刷新后正确、重复通知或误删 null 均失败。 |
| V77-04 | verification_pending | F77-04 / 77-A、W012，拟建可控调度和隔离存储替身。`.\gradlew.bat :app:testDebugUnitTest --tests "*UserscriptValueCommitTest" --tests "*UserscriptStorageTransactionTest"` | 固定 0→1→2、写后删、删后迟写、写失败及批量交错。通知旧值逐个衔接，删除后不重建，其他项目完整。失序、孤立文件或失败通知成成功均失败。 |
| V77-05 | verification_pending | F77-05 / 77-D、W012，拟建内存测试。`.\gradlew.bat :app:testDebugUnitTest --tests "*UserscriptTabStateStoreTest"` | 两脚本两标签，先停用再删除其中一项，另测批删部分失败、工具删除、关单标签。仅已删项目跨标签清空，停用和失败项保留。晚到保存复活、残留或误清即失败。 |
| V77-06 | verification_pending | F77-06 / 77-E、77-A、W012，拟建延迟返回夹具。`.\gradlew.bat :app:testDebugUnitTest --tests "*WebSessionUserscriptUiStateStoreTest"` | 单查与全部检查乱序，等待时删除、同版改修订、新检查先返回。仅当前票据可改列表与检查标记，空搜索及批量计数一致。旧候选复现、旧 finally 提前结束新检查或误清新结果即失败。 |

### 可核验源码摘录

#### F77-01 · checkForUpdate 的 updateTarget

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:376-380`

```kotlin
        val updateTarget = entity.updateUrl ?: entity.downloadUrl ?: entity.sourceUrl ?: return null
        val preview =
            fetchRemotePreview(
                rawUrl = updateTarget,
                sourceType = UserscriptInstallSourceType.UPDATE
```

这里只取一个地址。更高版本若仅含元数据，应在发布可安装候选前报错。

#### F77-01 · install 暂存 preview.rawSource

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:255-259`

```kotlin
                    val stagedSourceFile = File(stagedRevisionDir, "source.user.js")
                    writeSyncedBytes(
                        stagedSourceFile,
                        preview.rawSource.toByteArray(Charsets.UTF_8),
                    )
```

待安装字节直接来自预览，哈希通过只证明这些字节成功写入。检查完整性须早于切换活动修订。

#### F77-02 · rebuildSessionBaseline 的状态保留条件

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:2681-2688`

```kotlin
            val baseline = pageState.scriptStatuses[scriptId] ?: return@forEach
            if (baseline.state == UserscriptPageRuntimeState.MATCHED ||
                baseline.state == UserscriptPageRuntimeState.QUEUED ||
                baseline.state == UserscriptPageRuntimeState.RUNNING ||
                baseline.state == UserscriptPageRuntimeState.SUCCESS ||
                baseline.state == UserscriptPageRuntimeState.ERROR
            ) {
                pageState.scriptStatuses[scriptId] = status
```

完整条件只比较新基线。须同时核对旧状态类型及其所属文档和修订，否则旧 DISABLED 会覆盖刚算出的 MATCHED。

#### F77-03 · dispatchHostEvent 的 storage_changed 分支

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt:194-201`

```kotlin
                        case "storage_changed":
                            runtime.emitValueChange(
                                Number(payload.scriptId || 0),
                                String(payload.key || ""),
                                runtime.parseJsonValue(payload.oldValueJson, undefined),
                                runtime.parseJsonValue(payload.newValueJson, undefined),
                                !!payload.remote
                            );
```

这里把解析后的前后值送进监听函数，下一行即返回。验收需在回调内部同步检查当前文档读到的值。

#### F77-03 · GM.getValue 与 GM_getValue

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt:952-955`

```kotlin
                    if (hasGrant("GM.getValue")) {
                        gmObject.getValue = function(key, defaultValue) { return Promise.resolve(runtime.normalizeValue(storage[key], defaultValue)); };
                        legacy.GM_getValue = function(key, defaultValue) { return runtime.normalizeValue(storage[key], defaultValue); };
                    }
```

两个读端共用 storage，返回 Promise 也直接取当前副本。更新与删除都应在触发监听前落实到这个对象。

#### F77-04 · persistValueAndBroadcast 的读写顺序

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:2094-2097`

```kotlin
        val oldValueJson = repository.readValueJson(scriptId, key)
        repository.persistValue(scriptId, key, valueJson)
        broadcastStorageChange(
            sourceSessionId = sourceSessionId,
```

这里顺序约束一次调用中的三个步骤。并发提交还需保证前一条新值对应后一条旧值。

#### F77-04 · UserscriptJsonStore.insertValue

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/userscript/storage/UserscriptJsonStore.kt:161-165`

```kotlin
    suspend fun insertValue(value: UserscriptValueEntity) {
        mutex.withLock {
            val state = readValueState(value.userscriptId)
            val nextValues = state.values.filterNot { it.storageKey == value.storageKey } + value
            writeValueState(value.userscriptId, state.copy(values = nextValues))
```

互斥保护本次值文件改写，未在此重查项目存在性。兼容层只读，由仓库在卸载与写入共同的临界区核实。

#### F77-05 · UserscriptTabStateStore.removeSession

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStore.kt:24-27`

```kotlin
    fun removeSession(sessionId: String) {
        stateByScript.values.forEach { tabs -> tabs.remove(sessionId) }
        stateByScript.entries.removeIf { it.value.isEmpty() }
    }
```

关闭单标签只会移走该 session 的快照。卸载后应只移除指定项目的外层键，其他项目继续使用原标签。

#### F77-06 · checkForUpdate 的异步候选发布

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:823-828`

```kotlin
                val current = repository.getInstalledScript(scriptId)
                val preview = repository.checkForUpdate(scriptId)
                if (current != null && preview != null) {
                    uiStore.setUpdateCandidate(
                        UserscriptManagementPolicy.buildUpdateCandidate(current, preview),
                    )
```

current 取自等待之前。返回时必须核实该项的修订与检查轮次仍有效，避免晚到结果参与统计。

#### F77-06 · setUpdateCandidate 的键覆盖

`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStore.kt:166-171`

```kotlin
    fun setUpdateCandidate(candidate: UserscriptUpdateCandidate?) {
        candidate ?: return
        mutableState.update { current ->
            current.copy(
                updateCandidates =
                    current.updateCandidates + (candidate.scriptId to candidate),
```

原子更新按 ID 放入非空候选，无法单靠之前执行的过滤阻止旧项重新进入。应在相同状态更新内判断有效期。
