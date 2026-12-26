---
id: "78"
wave: 13
title: "浏览器书签导入、目录合并与回读"
category: "扩展生态和工作台协作"
scope: ["apps/android/src/main/java/com/kiyori/runtime/browser/browser/", "apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/", "apps/android/src/main/java/com/kiyori/feature/browser/", "apps/android/src/main/java/com/kiyori/app/", "apps/android/src/test/java/com/kiyori/", "apps/android/src/androidTest/java/com/kiyori/app/ai/shell/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261122-ui-plan", "20261226-wave0-deadcode-arch-docs"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 1
  p2: 4
verification_pending_items: 7
---

# 78 浏览器书签导入、目录合并与回读

[树形样本](#合成树与两次回读) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [源码](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

应优先复测已有多条同址书签的库。即使连续两次导入后数量和标题集合都对，两份标题与图标仍可能换到对方 ID。条件是目标同级手动序号并列，首次导入又刷新了用于区分并列项的更新时间。空库往返会重新分配顺序，单测只跑空库会漏掉这一支。

两库 main 对应页首提交。读取双方 AGENTS、CONTEXT、`docs/doc-src/contracts/browser.md:97-107`、`docs/TODO/kiyori_browser_bookmarks/01_data_and_runtime_contract.md:7-24`、`docs/TODO/kiyori_browser_bookmarks/02_drawer_interaction_and_validation.md:7-19`。只推演浏览器现有 v1 文件、文本、目录和 DataStore，排除阅读器书签、下载、WebView 内部及网络。没有读取用户资料或运行脚本、测试和构建。

`git ls-files 'apps/android/src/*.kt' 'apps/android/src/*.java'` 得 3927 个跟踪文件。相同路径以 `git grep -l -E` 对 HEAD 检索以下表达式，按路径去重得 30 个文件，全部按命中点分类。另 3897 个未逐行审查，字符串反射、提供方实际行为、生命周期时序不在静态覆盖内。

~~~text
BookmarkAddress|BookmarkArchiveIO|BookmarkFolderIndex|BookmarkMergePlan|WebSessionBookmark|BrowserBookmarkFiles|applyBookmarkMutation|bookmarkStateFlow|decodeBookmarkCollection|KiyoriBookmarkDrawerHost|BrowserRecordOrder
~~~

正式批次 `20261122-ui-plan` 的 `03-UI与交互设计/2026-11-22_全应用UI统一调研与交接/ui_unification_prompt.md:113` 与 `20261226-wave0-deadcode-arch-docs` 对应 `work/20261226-wave0-arch-deadcode-docs/plan.md:1945` 分别记录旧版抽屉体量，均未裁决合并。旧图 A–E 定向检索无该合并链，D:57 为文件管理器书签。第 14 篇 325、337–338 行是 Compose 清点，第 24 篇 235、432 行登记 SAF 和流操作。第 09 篇 F09-01 → [46](46_synthesis_dedup_and_conflict_resolution.md) G064 → [50](50_synthesis_execution_work_orders.md) W078 管返回资格，前置 W060。F30-01/03 → G225/227 → W060、F30-02 → G226 → W032 为视图和下载，F30-04 至 07 → G228–231 也未处理书签事务。此处只加书签差量，遵守 [48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 10。

## 2. 现状量化画像与热点分布

| 命中层 | 文件 | 核对深度与热点 |
| --- | ---: | --- |
| main | 17 | runtime 8、feature 5、app 4。四个 Java 核心 54、106、182、151 行，另有 BrowserRecordOrder 62 行。精读这 555 行、406 行存储中的书签分支、171 行文件入口及 1866 行抽屉相关分支，其他调用点定向核对 |
| compatibility | 3 | 542 行书签策略与序列化模型只读。历史策略命中共享工具，不展开历史操作 |
| test | 9 | 归档 IO、索引、合并计划分别 10、9、11 个 @Test，书签策略 7、文件 3、混合事务 17、顺序 9、弹窗 11、首页 10，合计 87 个注解，含非书签测试 |
| androidTest | 1 | `apps/android/src/androidTest/java/com/kiyori/app/ai/shell/KiyoriBrowserBackOwnershipAndroidTest.kt:48-53` 组合入口只作返回反证，不等于 SAF 验收 |

### 双入口如何共用一笔写入

1. `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt:241,279,404` 计普通空间条目并打开抽屉。`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1360-1368` → `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBookmarkDrawerHost.kt:34-40,54-62` 订阅完整状态，委托同一存储。浏览器则在 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:302,357,381` 读状态并接回调，`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt:1127-1135,1725-1728` 挂同一抽屉。仅核对 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:1524-1525` 的转发。
2. `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:173-217,260-264,478-502,890-903` 先注册选择器，不可读时无操作菜单。生产端构造 ImportArchive 仅 188、894 两处。导入只传归档与空间，无选中父目录参数。`apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt:35-56,114-129,147-158` 文件按启动时空间读取，取消返回空 URI 即止。文件和文本共用解码器，忽略未知字段，显式错误版本被拒。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:19-24,211-217,541` 缺 version 用 1，文件夹及书签列表必需，混合来源不可导入。
3. `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkArchiveIO.java:12-14,37-80,84-105` 严格 UTF-8，最多读 16 MiB 加探测字节，零进展拒绝，剪贴板输出按 100000 个 UTF-16 单元复核。`apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt:76-111,134-145,159-166` 编码先于选文件，重建丢缓冲时要求重导，输出用 wt，关闭后才提示成功。提供方可能已建空件，写或关闭失败可能留前缀。没有远端原子替换保证，不自行删除、重试或把本地集合回滚。
4. `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt:38-52,75-102,217-245,374-405` 在 NonCancellable 内一次 edit 重读两个键、应用策略、复核结构，逐个写有差异的键。同一 Preferences 提交才可见，两次赋值不构成两次发布。缺键可空，损坏、重复 ID、悬空父级中断。读取错误转 Unreadable，首页计数的空投影不得参与写入。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBrowserHostState.kt:638-659` 旧扁平记录默认以 createdAt 作 ID 和序号，普通根目录，读时不迁移。

### 合成树与两次回读

以下仅用合成数据。网址共用 `https://marks.test`，字母是本地示意标记。普通根的两个同名目录均可由旧数据或重命名产生。每类从上到下为手动顺序。目录计数只计后代书签。

~~~text
普通 /                              秘密 /
├─ A 资料 (3)                       └─ S 资料 (1)
│  ├─ C 空盒 (0)                        └─ s 原有 /a
│  ├─ a 说明 /a
│  ├─ b 说明 /b
│  └─ c 副本 /a
├─ B 资料 (1)
│  └─ d 说明 /a
└─ e 顶层 /a#part
~~~

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:183-209,456-519` 取普通根得 3 目录 5 书签，单取 C 得 1 目录 0 书签，C 的 parentId 置空。普通根导入空目标，A、B 都新增，C 在 A 下保留。导入图中秘密目标时，A 对 S，a 对 s 且保留 s 的 ID、创建时间与位置，b、c 追加，B 另建，d 挂其下，e 在秘密根。最终秘密 3 目录 5 书签，普通不变。正常无并列时第二次合并无新增且元数据相同不刷时间。把 B 单独导入普通原库时，它是归档内第一个同名根，会对 A 而非按源 ID 回到 B。子树备份不携带归档外兄弟序号，不能据此承诺原位覆盖。

- `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkFolderIndex.java:58-112,123-154` 以 order、createdAt、ID 排兄弟，显式栈从 null 根前序展开，反向汇总区间与数量。重复 ID、断父、跨空间或不可达环拒绝。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkMergePlan.java:62-110,117-149` 两空间两类 ID 先占位，目标父级内按去首尾空格且忽略大小写的目录名逐个出队。未配对项追加，不把新建的 A 再给 B。目录和书签各有追加计数，ID 或顺序耗尽抛错。
- `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkAddress.java:12-48` 处理主机、默认端口、缺失路径，保留原路径、查询顺序。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt:352,369-370` 书签保留片段。相同域名和标题的 /a 与 /b 分开，/a 与 /a#part 分开，同目录同址按出现序号逐条配对。发送到主页的固定目标在策略 439–453、495–502 行走不同分支。
- `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:265-288,305-338,472-477,918-925,1725-1737` 先目录后书签，标题与创建时间只影响视图。拖动切手动、清搜索、仅接受同类，先显示 proposed，失败只撤当前提案。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserRecordOrder.java:14-32` 只接受完整同级排列，成员增删会拒绝，成员相同的另一次排列仍可提交。重排 A、B 后再次导入按新的出现次序匹配，不能沿用上次映射。新项创建时间统一为导入时刻，时间视图不承担还原旧日期的合同。

## 3. 制度性与根因诊断

**把回读后的目标再当作下一轮输入。** 对固定备份 A、固定空间和无并发修改的库 S，令 M 为真实合并，R 为编码、重读和手动排序。应比较 `R(M(R(M(S,A)),A))` 与 `R(M(S,A))` 的每个 ID、父级、相对位置、URL、标题、图标及两类时间。`apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserLibraryTransactionTest.kt:155-170` 已比较第二次结果，但首次从空集合开始，重复地址序号不同。`apps/android/src/test/java/com/kiyori/runtime/browser/browser/BookmarkMergePlanTest.java:117-141` 保护第 N 个匹配和 5000 个同名兄弟，未经过真实更新时间回读。`apps/android/src/test/java/com/kiyori/runtime/browser/browser/WebSessionBookmarkPolicyTest.kt:141-178` 覆盖子树往返，未覆盖目标中有并列位置。

**导入计划不会在页面预演。** 生产仅在策略 477 行创建 BookmarkMergePlan。菜单与粘贴框直接委托同一策略，也没有导入前新增数或覆盖数。能比的是用户当前所见、冻结的备份范围、事务内最新目标与回读结果。不能将拖动提案、标题排序或空库的模拟结果当作已批准的合并预览。禁止为补测另做预览页。

**用户确认与存储受理之间仍要解码。** `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt:401-406,449-476` 用 saving 锁定按钮，失败保留草稿。`apps/android/src/test/java/com/kiyori/feature/browser/BrowserModalUiTest.kt:256-289` 模拟写失败再成功，未卸载整个宿主。文件与文本的解码仍在组合范围中。这里要区分确认前主动取消、确认后组合退出、事务开始后退出和进程死亡。

## 4. 发现清单（Findings）

| 编号 | 等级 | 位置与符号 | 触发与影响 | 根因及已有保护缺口 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F78-01 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:479-482,503-516` mergeBookmarks，`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt:385-393` decodeBookmarkCollection | 目标同级同址同 order，刷新元数据改变回读次序，原备份重导会再次改写对应 ID 的标题和图标 | 目标按 updatedAt 倒序破平局，写回时刷新同一字段。有效结构仅验证身份与拓扑 | 中 | 保留 ID、创建时间和相对位置，兼容策略只读 |
| F78-02 | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:480-481,490-499` includeBookmark 与 place，`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkMergePlan.java:85-88,133-140` byUrl | 旧库若有可规范化但未规范化的地址，原样导出后导回同库可多一条 | 目标按存量原文分组，导入按规范地址查找。存储结构验证不要求 URL 已规范化 | 中 | 不改写旧址，不去重删除历史条目 |
| F78-03 | P2 | `apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt:68-83,114-129` runTransfer，`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:890-896` Import，`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt:217-225` applyBookmarkMutation | 已选非空文件或已点文本导入，若组合在后台解码返回前释放，本次有效导入可未交存储 | 请求空间冻结、防双击及 edit 的不可取消区均未覆盖这段交接 | 中 | 取消选择零写，不扩大 URI 授权，不承诺跨进程保活 |
| F78-04 | P2 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:260-288,478-490` archiveSnapshot 与 shownBookmarks | 子目录搜索可看到目录外命中，导出或复制却含本树未命中项、漏掉树外命中项，用户难据菜单判断范围 | 搜索投影按全空间，备份按当前树。冻结正确但入口未标明作用范围 | 低 | 只澄清现有动作，不增加筛选导出或预览 |
| F78-05 | P2 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt:459-468` 文本确认，`apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt:41-45` decodeBookmarkArchive，`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkArchiveIO.java:69-85` read、checkText | 手动粘贴含首尾空白且原文超限，裁剪后可通过文本预算，同字节文件被拒 | 共用对话框先 trim，严格 UTF-8 计数只能看到裁剪后文本。自动预填上限不约束手动输入 | 低 | 保留 16 MiB、剪贴板上限和普通命名表单语义 |

**F78-01 手算反例。** 同父两条 /a，order 均为 7。ID 22 的 updatedAt 为 90，ID 11 为 80，故旧手动序为 22、11。备份两项按序 X、Y，标题和图标均与旧值不同。时刻 100 首次写 22=X、11=Y，二者时间同为 100，读出按 ID 成 11=Y、22=X。时刻 120 再导，11=X、22=Y，两次内容归属不同。并列序号能通过当前解码，是否存在于历史实库未知。若目标序号唯一或输入元数据全相同，不触发上述交换。

**F78-02 自身往返。** 普通根仅一条 `HTTPS://MARKS.TEST:443/a`，结构可读，导出验证成功，目标分组键仍为大写原文，导入键是 `https://marks.test/a`。第一轮新增规范副本，第二轮能命中副本。若再把两条一起导出后回灌，规范地址组需要两个位置，仍可能增一。经策略 269–304 行常规新存已规范化，不能推断当前所有库都会增长。完整导航地址以外的同名、同域不应折叠。

**F78-03 至 05 的界线。** 文件选择取消和已进入 edit 的路径均有保护。交接风险只在进程存活、组合被销毁且交接未完成时成立。搜索样本在 A 内搜“顶层”，列表命中 e，备份含 A、C、a、b、c，不含 e。两种空间仍隔离。文本样本取合法小归档，在尾部补 ASCII 空格至 16 MiB 加一字节，静态上两入口判断不同。设备输入法能否提交大文本待验。未发现外部文件的部分写入能让本地两个键只提交其一的路径。

## 5. 分阶段打磨与重构方案

第 50 篇 558–1389 行唯一写权表逐路径检索以下文件均未登记。304 行把抽屉列作 G064 证据，1232–1245 行 W078 写集未列抽屉，故不据此扩大旧写权。再对已归档 51–76 第 5 章用下列完整文件名核对，无同文件持有人。以下均为待统一签发的建议，不授权直接写仓。若同轮先行入册，以最早持有人接收差量和断言，重核依赖后再做。W078 只接返回验收，W060、W032 不领书签改动。

| 单与唯一负责人 | 独占路径 | 关联与交付 |
| --- | --- | --- |
| 78-A 书签存储维护者 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt`、`apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserLibraryTransactionTest.kt` | F78-01/02 → V78-01/02/03/07。仅在 ImportArchive 分支准备目标、核对计划结果与持久化差量 |
| 78-B 文件传输维护者 | `apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt`、拟增 `apps/android/src/test/java/com/kiyori/feature/browser/BookmarkImportTransferTest.kt` | F78-03/05 → V78-04/05/07。统一已确认输入交接，沿用原解码、回调与选择器 |
| 78-C 抽屉维护者 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt`、`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt`、`apps/android/src/test/java/com/kiyori/feature/browser/BrowserModalUiTest.kt` | F78-03/04/05 → V78-04/05/06/07。将文本接入 B，保留非导入表单，明确原有范围，向 W078 交返回断言 |

**第一阶段，78-A 固定身份。** 在 edit 内取 current，以现有手动比较器冻结每个目标父级的旧 ID 序。仅对导入构造短生命周期的目标视图，合法旧地址用现有规范器作匹配键，不能解析的旧值原样保留且不能命中合法输入。把视图交给现有 applyWebSessionBookmarkMutation，一次执行计划，按旧 ID 恢复原 URL。对有并列且预计回读会换位的受影响同级，按旧序后接新项，复用 BrowserRecordOrder.permutation 仅重编该组手动序号。其他父级、空间、未动元数据与时间逐项断言。若必须保留数值序号且无法兼得，先拒绝有歧义的整笔提交并显示失败，不能擅自跑全库迁移。仅在最终结果与原集合不同才写对应键。不得引入第二个合并器或修改兼容源码。

**第二阶段，78-B 交接已确认输入。** 保留空 URI、目标不匹配、未点确认的立即退出。有效选择回调和文本确认都立即进入同一个挂起操作，建议 `acceptConfirmed(input, frozenSpace, commit)`。文件从回调以 UNDISPATCHED 启动，入口即进入受限的 NonCancellable 区，内部只包现有后台有界读取、解码和一次原存储回调。读取和解码不得阻塞主线程。只持应用上下文的 resolver、输入与原存储回调，不留 Activity，不延长 URI 许可。用 use 关流。字节上界不能约束阻塞时长，打开文件时由传输层接入支持取消信号的提供方接口，读取中断由传输层关闭本次流并报错，不能靠取消界面兜底。出区校验宿主活性再更新反馈，操作失败与取消分流，不把取消变成重试。该边界不包系统选择等待、导出、UI 反馈或整张抽屉。

**第三阶段，78-C 接入并验收。** 导入专用提交传原文给 B，原文先过 checkText，再按原有文本语义去首尾空白并用 decodeBookmarkArchive，普通新建和改名沿用 trim。搜索中复用原菜单文案标清“当前文件夹及子目录”或“当前空间全部书签”，复制同范围。保留现有搜索、手动排序和弹层返回顺序。按 C → B → A 逆序撤接线、交接及目标视图，先排空已受理事务并冻结有歧义输入。代码回退不能撤销已写入的标题、顺序或外部文件，恢复只核对获得授权且同代的双键副本，不自动导回覆盖。

## 6. 兼容性、风险与红线核对表

| 约束 | 维持项与停止条件 |
| --- | --- |
| R48-01/04/05 | 自有版本 0.1.0/1、库 0.1.0、com.kiyori、com.ai.assistance.operit、历史路由、AIDL/JNI、协议与兼容入口冻结。reader 不依赖 app，Nightmare 命名空间和执行器、webtoapp:shell 独立性、上游及来源锁不动，terminal 只核父仓 |
| R48-02/03/06 | 唯一写者仍为 WebSessionHistoryStore，保留 web_session_browser_store、bookmarks_json、bookmark_folders_json、v1、旧扁平默认值及 ObjectBox 版本、UID 和备份。秘密空间只做隐藏筛选。发现跨空间、读坏写空、失败报成功即停。禁止静默回根、猜测修复、自动重导 |
| R48-07/08 | 离线输入、授权文件、署名、许可、双语 README、历史验证和恢复记录原样保留。忽略的本机依赖缺失只限制实测。导出只用用户选择的 URI，不扫描共享目录 |
| R48-09/10 | 以下均为未来授权环境的建议。只在隔离测试进程与合成数据验证，拒绝读取、留存或上报真实书签、剪贴板和 URI。未运行、跳过、零命中均不能验收。签发前重检 50 与后续新篇路径 |

## 7. 防退化制度与自动化守卫设计

- 78-A 在真实策略和原序列化器外包固定时钟的纯测试。生成器固定种子，交叉普通/秘密、根/子树、有无重复兄弟、同址 0/1/2/3 条、并列/唯一序号。预期表用手写 ID 序及字段，不调用被测 plan 生成真值。把目标地址改回原文建桶、去掉并列重排时，对应反例必须变红。
- 78-B 用可控流在读取前、解码后、首次 edit 内和关闭时设栅栏，计受理、提交、失败及关闭次数。故障只在测试替身注入。用隔离的临时 Preferences 在同一 edit 第二键赋值前抛错，重开核双键同代。导出故障单独断言无成功提示，不以文件存在为成功。
- 78-C 在浏览器与负一屏共用抽屉夹具检查可见行、作用范围、实际解码树和回读。切到标题排序后备份仍保留手动相对序。比较手动拖动前后、成员变化拒绝和同成员重排被接受三种情况。只留匿名样本号、计数、阶段和断言结果，禁止原文及地址日志。
- `docs/TODO/kiyori_browser_product_completion/10_validation_build_git_and_device_acceptance.md:9-14,32-34,54` 的宿主结果使用临时副本，Kotlin 与设备项仍各自待验。工单验收须逐个核实际执行类、用例数、失败和跳过，不能借旧结果销项。

## 8. 后续实测与 `verification_pending` 清单

U 指另获授权、产品根具备指定 JDK、Android SDK、离线依赖和 Gradle 包装器。D 另需可重置的隔离 Android 测试设备、测试提供方及授权安装的同提交 Debug 包。现有类中的增量断言和 78-B 新测试类均尚未编写。所有命令都未运行。

| 编号 | 状态 | 前提、工单与建议命令 | 样本与通过、失败判据 |
| --- | --- | --- | --- |
| V78-01 | verification_pending | U，F78-01 → 78-A，`.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserLibraryTransactionTest"` | 用 22、11 并列样本，先序列化再回读，两次导入分取 100、120。首轮 22=X、11=Y 且相对位次保留，次轮逐字段不变才过。仅计数相等、换位或再刷时间均失败 |
| V78-02 | verification_pending | U，F78-02 → 78-A，`.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserLibraryTransactionTest" --tests "*BookmarkMergePlanTest"` | 旧大写主机加默认端口自导两轮，另加 /b、不同片段、不同查询顺序与异父同址。原 ID、原文和合法重复数不变才过。多一条或吞掉不同路径失败 |
| V78-03 | verification_pending | U，F78-01/02 → 78-A，`.\gradlew.bat :app:testDebugUnitTest --tests "*BookmarkFolderIndexTest" --tests "*WebSessionBookmarkPolicyTest" --tests "*BrowserLibraryTransactionTest" --tests "*BrowserRecordOrderTest"` | 树样本分别导空库、秘密 S、单独 C。预期 3/5、3/5、1/0。互换 A/B 并回读再合并按新序配对。混源、断父、环、重复 ID、旧排列缺成员均应拒绝，误折叠、串空间或无效输入提交失败 |
| V78-04 | verification_pending | U+D，F78-03 → 78-B/C，拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "*BookmarkImportTransferTest"`，设备双入口手动旋转与离开 | 空 URI 零写，非空合法 URI 或文本确认后卡住解码再卸载，放行后仍按冻结空间一次提交。已进 edit 再退出也仅一次。旧页提示、改投普通空间、零次或双提交失败。杀进程不计入确认后离页样本 |
| V78-05 | verification_pending | U，F78-05 → 78-B/C，`.\gradlew.bat :app:testDebugUnitTest --tests "*BookmarkArchiveIOTest" --tests "*BrowserBookmarkFilesTest" --tests "*BrowserModalUiTest"` | 合法 JSON 补空格到限值及多一字节，文件和文本前者可读后者零写。另测 BOM、非法 UTF-8、不完整代理对和剪贴板 100000/100001。丢草稿、越界接受、取消仍写或普通改名不裁剪失败 |
| V78-06 | verification_pending | U+D，F78-04 → 78-C，`.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserModalUiTest"`，设备分别从两入口导出、复制 | 在 A 搜“顶层”仅 e 命中，菜单明确按当前树，两种备份仅 A、C 和 a、b、c。根目录切标题/时间排序后再导仍为 3/5，手动序不变。文案暗示仅搜索结果、丢空盒或错误改变归档顺序失败 |
| V78-07 | verification_pending | U+D，F78-01 至 05 → 78-A/B/C，`.\gradlew.bat :app:testDebugUnitTest --tests "*BookmarkImportTransferTest" --tests "*BrowserLibraryTransactionTest"`，设备用合成提供方中断输出 | 插入新目录及内容时在第二键前抛错，重开仍见完整旧树。正常路径重开见完整新树。另测损坏原值、短读停滞、输出抛错、关闭失败、重建丢快照。须无替代空库、无成功提示、无自删外部文件。出现两键版本不一致、伪成功或自动重试失败 |

### 可核验源码摘录

#### F78-01 · mergeBookmarks 写回匹配项

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:512-516`

```kotlin
            folderId = parent,
            createdAt = previous?.createdAt ?: now,
            updatedAt = now,
            order = position.order,
            secret = secret,
```

位置数值与旧创建时间能保留，更新时间却取本次时刻。并列项同次更新后，回读需要继续保持原有先后。

#### F78-01 · decodeBookmarkCollection 的手动顺序

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt:389-391`

```kotlin
        bookmarks = if (!sorted) bookmarkRows else bookmarkRows.sortedWith(
            compareBy<WebSessionBookmark> { it.order }.thenByDescending { it.updatedAt }.thenBy { it.id },
        ),
```

相同 order 先比较更新时间，再比较 ID。验收要把本轮重读的顺序带入下一次匹配。

#### F78-02 · mergeBookmarks 登记目标地址

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:479-482`

```kotlin
    val manualOrder = compareBy<WebSessionBookmark> { it.order }.thenByDescending { it.updatedAt }.thenBy { it.id }
    for (item in bookmarks.sortedWith(manualOrder)) {
        plan.includeBookmark(item.id, item.folderId, item.secret, item.url, item.order)
    }
```

目标按手动序入队，传入的是已有 URL 原文。旧记录若有大小写或默认端口差异，需和入站端比较同一个键。

#### F78-02 · mergeBookmarks 生成来源匹配键

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:491-493`

```kotlin
    for (item in incoming) {
        val url = requireNotNull(normalizeWebSessionBookmarkUrl(item.url))
        val parent = fixedDestination ?: plan.destinationOf(item.folderId)
```

来源先规范化，再按映射后的目标目录查找。修复只改变匹配依据，旧值与不同路径仍须保留。

#### F78-03 · rememberBrowserBookmarkFiles 的导入回调

`apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt:122-127`

```kotlin
        runTransfer("书签备份超过 16 MiB，未导入") {
            val archive = withContext(Dispatchers.IO) {
                val input = context.contentResolver.openInputStream(uri) ?: error("无法读取所选文件")
                decodeBookmarkArchive(input.use(::readBrowserBookmarkArchiveText))
            }
            importArchive(archive, secret)
```

文件读取与解码在交给存储之前挂起。若组合范围已取消，回到调用方时可能无法执行最后一行。

#### F78-03 · WebSessionBookmarkSheet 的文本确认

`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:891-895`

```kotlin
                        val space = secretMode
                        try {
                            val archive = withContext(Dispatchers.Default) { decodeBookmarkArchive(value) }
                            onMutation(WebSessionBookmarkMutation.ImportArchive(archive, space))
                            currentCoroutineContext().ensureActive()
```

文本同样先切换调度器解析。提交后的活性检查能保护旧页反馈，确认到正式受理的间隔仍要单独验证。

#### F78-04 · archiveSnapshot 冻结范围

`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:260-264`

```kotlin
    fun archiveSnapshot(): () -> WebSessionBookmarkArchive {
        val frozenFolder = currentFolderId
        val frozenSecret = secretMode
        return { collection.buildBookmarkArchive(frozenFolder, frozenSecret) }
    }
```

备份函数只冻结目录和空间，不带查询词。搜索态文案须与这棵实际导出的树一致。

#### F78-05 · WebSessionBookmarkTextDialog 的 onConfirm

`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt:464-468`

```kotlin
                            scope.launch(start = CoroutineStart.UNDISPATCHED) {
                                try {
                                    val validationError = onConfirm(value.trim())
                                    ensureActive()
                                    if (validationError == null) onDismiss() else error = validationError
```

共用确认逻辑先裁剪，后续的文本限额看不到原始空白。导入须先按原文核预算，其他表单继续按原规则处理。
