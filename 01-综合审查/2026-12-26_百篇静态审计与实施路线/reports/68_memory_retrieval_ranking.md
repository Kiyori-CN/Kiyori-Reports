---
id: "68"
wave: 12
title: "记忆检索评分、知识切片与分页稳定性"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/data/repository/", "apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/", "apps/android/src/main/java/com/kiyori/runtime/api/chat/library/", "apps/android/src/main/java/com/kiyori/feature/knowledge/", "apps/android/src/main/java/com/kiyori/platform/memory/", "apps/android/src/compatibility/java/com/ai/assistance/operit/", "apps/android/src/test/java/com/kiyori/", "crates/kiyori_core/src/memory.rs", "crates/kiyori_runtime_jni/src/lib.rs", "docs/doc-src/architecture/", "docs/doc-src/package-dev/memory.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261211-perf", "20261226-wave0-deadcode-arch-docs"]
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

# 68 记忆检索评分、知识切片与分页稳定性

同一份两块知识，检索 `aa1 bb2` 会先读第一块，把第一个编号换成大写 `AA1 bb2` 就会先读第二块。另一个更容易遗漏的变化发生在历史查询中。添加一条今天的关系，昨天的搜索就可能多出一条命中，即使返回的关系列表仍为空。两例都能从实际入选分支推算，尚未在设备上复现。

[范围](#s1) · [热点](#s2) · [复算](#s3) · [发现](#s4) · [分工](#s5) · [红线](#s6) · [守卫](#s7) · [验证](#s8) · [摘录](#可核验源码摘录)

<a id="s1"></a>

## 1. 审计目标、范围、前置基线与扫描方法

产品与报告库均在 main，HEAD 如页首。产品状态干净，报告库已有本轮未跟踪交接目录。按两库 AGENTS、产品 CONTEXT 和 `docs/doc-src/contracts/android_rust_runtime_boundary.md:16,24,140-146` 确认角色空间、ObjectBox、检索设置和工具回执归 Android，Rust 接收冻结输入。对照 `docs/doc-src/architecture/memory_knowledge.md:77-90,120-131,151-159,172-184`、`docs/doc-src/package-dev/memory.md:68-80,83-93`、`docs/user-guide/memory_knowledge.md:61-71,84-94`。从真实工具执行到投影、续页逆查每个字段。没有读用户库、执行仓库脚本、构建、测试、安装或联网。

- 在产品根用 `git grep -n -E 'MemoryRetrievalScorer\.|MemoryQueryCursors\.|MemoryDocumentReader\(|MemoryLexicalTerm\(|MemoryResultProjection\.|KiyoriMemoryCore\.' HEAD -- 'apps/android/src/main/*.kt' 'apps/android/src/compatibility/*.kt'`，命中 9 文件 32 行，逐行归类。2 行类定义，6 行近似标题、冲突提示与治理，另 24 行涉及读取、类型、参数和计算。按 `documentTerms`、`chunks`、`runSearchMemoriesWithDebug`、`expand_graph` 反查漏掉的函数引用和跨语言消费者。这个分母包括构造与字段行，不等于 32 次运行。
- 逐读题定五文件、Kotlin 桥与 Rust 的两种算法。另沿仓储、执行器、兼容模型和试搜入口读相关行。覆盖五种排序的浏览与计分两支、两个分块查询来源、关系双向投影、自动及具名游标。未对云嵌入服务、第三方分词或 ObjectBox 内部排序作行为假设。没有统计线上频次、语言分布、错排率或峰值。
- `20261211-perf/O05` 原文 `05-性能与包体优化/2026-12-11_性能包体与生命周期/Kiyori-performance-size-audit-2026-12-11.txt:452-456` 已论全量物化与空间观察者。`20261226-wave0-deadcode-arch-docs` 的 `work/20261226-wave0-arch-deadcode-docs/plan.md:1809-1811,2154` 已列拆分及执行器。复查施工图 A–E 的目标文件，B 的静态清理与 E 的性能约束均不授予重写检索的权限。
- [22](22_objectbox_and_questionbank_sqlite_audit.md) F22-01/02/03 对应 [46](46_synthesis_dedup_and_conflict_resolution.md) G169/170/171 和 [50](50_synthesis_execution_work_orders.md) W026。索引写回、同维换模型、旧句柄另验。F22-08/G176 的锁内物化与 [45](45_markdown_docs_drift_and_todo_governance.md) F45-12/G366 的公式文档不重计。[40](40_rust_crates_safety_clippy_and_ffi_audit.md) F40-02/G311/W064 及 F40-07/G316 分管 JNI 失败和分配。67 管自动提取、重建和提案提交。本篇只交读侧结果差量，遵循 [48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 10。

<a id="s2"></a>

## 2. 现状量化画像与热点分布

| 热点和分母 | 已核主路径 | 保护和未覆盖部分 |
| --- | --- | --- |
| 32 行中的 12 行仓储，9 行执行器，3 行页面，8 行其余 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:60-104,120-133,163-248`、`apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt:1017-1057,1554-1560` | 先验证运行角色与参数，再取绑定空间。试搜用草稿、前五条和代际检查，不发游标。真实查询取保存设置 |
| 5 种排序 × 2 支 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1830-1917,1933-1953,1999-2014,2265-2305,2936-2946` | 全空间、未归类和目录树分开。先排占位、禁用 AI、尚未创建或录入的记录，再计可见数，接着筛类型归档、创建时间、分类、阈值、标签、正文版本、置顶与有效性。浏览五支均以 ID 收尾。计分后 TITLE 和 RELEVANCE 显式以 ID 收尾，另三支第二键为总分 |
| 4 路直接分及图、认知、精确加分 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:329-383,722-781,2043-2198,2217-2267`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt:43-146,152-168` | 关键词、标签、反向包含、语义分别给名次。向量缺失、维度或内容不符、余弦非有限或低于 0.28 均有排除分支。图后复读、认知重排，再给精确项加当轮最高分，最后按 ≥ 过滤。默认工具阈值 0，浏览无分数 |
| 2 个 JNI 入口，1 份 Rust 实现 | `apps/android/src/main/java/com/kiyori/platform/memory/KiyoriMemoryCore.kt:8-42`、`crates/kiyori_runtime_jni/src/lib.rs:43-60`、`crates/kiyori_core/src/memory.rs:16-79,104-175,178-225` | UTF-16 半开区间与 v1 图协议。前十种子按分降序、同分 ID 升序，边按源、目标和权重排序，排自环与越界。Rust 看不到日期、标签、游标或正文版本，不执行 BM25 或终排 |
| 2 类知识读取，另有旧备份 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryDocumentReader.kt:23-74,85-97`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MemoryLibraryPolicy.kt:87-90`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:909-946,2347-2385,4344-4351` | URI 元数据可缺，实际复制仍限 32 MiB，文本严格解码，非文本取解析正文，拒绝空白及超 200 万单元。导入先脱敏再分块，前 1000 单元为父摘要。内联读取临时切片，备份 parts 按原序恢复，无依据对旧块重切 |
| 2 种游标、7 类空因 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt:10-86`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt:23-50,70-106,148-150` | 自动游标绑定选区，具名集合 selection 为空且允许跨查询。已读耗尽、历史正文不可得、该时刻空、全库空、筛掉、阈值排空、无命中按序判定。历史或局部库规模为空，空分数与零分有别 |
| 基线夹具 | `apps/android/src/test/java/com/kiyori/data/repository/MemoryRetrievalScorerTest.kt:11-85`、`apps/android/src/test/java/com/kiyori/data/repository/MemoryDocumentReaderTest.kt:9-27`、`apps/android/src/test/java/com/kiyori/platform/memory/KiyoriMemoryCoreTest.kt:8-43`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursorsTest.kt:26-71` | 以上四个直接同名类有 4+4+3+3 个 @Test，`crates/kiyori_core/src/memory.rs:268-486` 有 9 个测试标记。未见这些用例跨过完整历史关系、混合大小写首块或两个失败预留的交错。计数不含其他间接测试 |

<a id="s3"></a>

## 3. 制度性与根因诊断

### 历史范围与关系传播，F68-01、02

固定两个允许 AI 使用的活动记录 A、B，均早于 T 录入，此后正文未改。A 的标题是 `abXcd`，B 无相关字样，查 `ab*cd`，BALANCED 下取关键词 1、边 0.4，其余权重 0，重要度 1，标题等长。该通配词不经分词扩展，不走反向包含，不是字面星号精确命中。N=2、df=1、标题 tf=1，BM25 为 `3 × (ln 2 + 0.35)`，归一后 1，A 得 `1.6/61 ≈ 0.026230`。

- T 后才从 A 建立指向 B 的权重 1 关系。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1588-1613` 建边未显式更新端点正文起点。再查 `as_of=T`，二者都在范围，仓储照常读今天的边。Rust 给 B 加 `0.4 × (0.026230 + 0.03) ≈ 0.022492`。工具阈值 0、limit=1 时第一条仍为 A，但 total 由 1 变 2，hasMore 由假变真，续页可得 B。`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt:97-106` 只隐藏邻居与冲突数。没有返回关系正文，变化的是命中集合。边权通道关闭、浏览或 B 在 T 尚未录入均不触发。
- 改为当前查询，边原本就存在。A 进入候选后、读边前被归档。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1045-1057` 推进修订和更新时间，未在该分支删除边。若本次仍读到该边，旧范围先给 B 加分，末端过滤移走 A 却保留未变的 B。于是只剩无独立命中的 B。这个交错可在本地暂停线程构造，模型和索引配置始终固定。旧 A 自身有复查保护，不能由此断言它的正文已发出。

### 激活度与名次，F68-03、06

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MemoryCognitivePolicy.kt:65-70,96-100,226-260` 使用 30 天默认半衰参数。设两条未置顶且从未强化的记录最后活动均为 T，可信度 1，A、B 重要度各 1、0.5。A 在 T 后一天失效，B 持续有效。T 时分别得 0.780、0.655。今天 T+30 天，衰减项为 `0.38/√2`，A 再乘 0.35 约为 0.234，B 约为 0.544。历史 `*` 选区保留二者，ACTIVATION 浏览用今天的时间，limit=1 先返回 B，投影却显示 B 为 0.655、下页 A 为 0.780。文本计分分支已取 T。即便统一时钟，系统也没有每次强化的历史快照，不能承诺重建过去全部活动。

另取两个等长标题 `abXcd` 和 `abYcd`，正文均无命中，重要度 1、更新时间相同，无边和其他通道。查 `ab*cd`，N=df=2，两个 BM25 均为 `3 × (ln 1.2 + 0.35) ≈ 1.597`。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt:66-68,113-115,139-146` 从 HashMap 枚举，比较器未打破完全并列。若枚举为 [16,1]，ID 16 得 1.6/61，ID 1 得 1.6/62≈0.025806。阈值 0.026 只留 16；枚举反过来只留 1。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2052-2068,2265-2267,2301-2302` 在打破平局后才按 ID 终排。这里证明缺少跨实现的确定规则，未断言固定数据库每次翻页都会抖动，也不能推导已发 UUID 会重复。

### 两种知识的同词异序，F68-04、05

构造 2000 个 UTF-16 单元，以汉字填充、不含断句标点，偏移 100 放 `bb2`、1900 放 `AA1`，两侧均为汉字。`crates/kiyori_core/src/memory.rs:5-7,33-67` 规划 [0,1800)、[1640,2000)，两编号各只进一块。代理对切点会调整，纯空白窗口可跳过，不能把每次步长写死。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:425-464` 对内联知识按同一桥生成块，对导入按持久块读取，返回一基块号与块内 UTF-16 区间。

1. `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:240-250,294-320,814-825,2443-2475,2525-2532` 对两个编号保留原词和小写扩展。小写查询的两项各命中一次，内联稳定取原序，导入按块号定名次。关键词权重 1、语义关，导入得分分别为 1.3/61、1.3/62。
2. `AA1 bb2` 形成 [AA1,bb2,aa1]，按字符串去重后仍有三项。`apps/android/src/main/java/com/kiyori/data/repository/MemoryLexicalTerm.kt:37-48,60-75` 检索前缀忽略大小写，第二块命中两次。内联取第二块，导入第二块 1.4/61、第一块 1.2/62，limit=1 同样翻转。全库关键词走单独的规范化集合。`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:838-868` 预览按词、块查询遇见次序最多保留三个不同块，`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt:71-84` 取首块前缀或父摘要，并未承诺等于文内混排榜首。
3. 仅输入两个竖线分隔符时，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryToolArguments.kt:16-19,29-32,46,69-75,138` 允许非空 query。拆词后全空，全库返回空，内联在本例找不到竖线而无结果，导入文档却走取前若干块的分支。对上述无竖线样本，limit=1 返回第一块并标无词法位置。默认强化会走 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1199-1208` 更新召回次数和最近访问时间。合法语义命中也可以没有词法位置，不能一概按提示字符串判错。

### 活游标与排序条件，F68-07、08

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:163-215,250-308` 只在没有显式条件时继承原选区。自动游标的设置由原选区携带，重传条件会构造新选区，具名集合允许跨查询。排序使用的 Locale 却在仓储重新读取。若进程仍在且默认语言从德语改为瑞典语，A、Ä、Z 在两种常见校对规则下分别是 A/Ä/Z 与 A/Z/Ä。第一页发 A 后仅传游标，第二页可能先发 Z，而显式重传原 title 条件会因 Locale 不同报 MISMATCH。此差异以运行设备实际 Collator 和进程存活为前提，进程重启应报 EXPIRED。

32 个已发布且空闲的游标再同时申请 X、Y，容量暂为 34。两个首屏都因预算失败。先释放 X，删除未发布的 X 后大小 33，接着淘汰最老的已发布游标，Y 尚在使用。释放 Y 后只剩 31 个有效历史。`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursorsTest.kt:52-61` 逐个申请再释放，无法触发该交错。已知自动 ID 变为过期，具名历史丢失则同名重建。无须假定同一回合能并行执行 34 次，只需先前已有 32 次成功及同作用域两个请求重叠。

<a id="s4"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F68-01 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2175-2198`、`crates/kiyori_core/src/memory.rs:144-167`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt:97-106` | 历史文本搜索打开边权时，晚建关系可改变总数和续页，即使 links 为空 | 历史约束只落在关系展示，传播仍用当前边 | 中 | 历史只读，不补造关系版本 |
| F68-02 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1045-1057,2176-2197,2217-2224` | 归档发生在初筛与传播之间时，源被剔除，纯靠该源入榜的邻居仍可通过阈值 | 只复核结果 ID，未复核贡献源 | 高 | 与 W026 共用修订判断，不另建事实源 |
| F68-03 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1937-1949,1999-2005,2227-2236`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt:65-66,95-96` | 历史浏览按激活度分页，过期乘数按今天计算，页序与显示值相反 | 两支采用不同参考时刻 | 低 | 不改历史有效期或 ACT-R 参数 |
| F68-04 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:814-824,2430-2457,2466-2475`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryLexicalTerm.kt:60-75` | 两编号只改一项大小写，内联和导入的首块均可翻转 | 忽略大小写匹配却按原字符串去重 | 中 | 保留原始正文、编号边界与偏移 |
| F68-05 | P1 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:294-300,2403-2411`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:341-343,358-372,455-464` | 仅分隔符的非空检索会把导入文档首块当成功命中，并可能强化 | 拆词为空与主动浏览共用返首块路径 | 低 | 保留合法浏览与强化协议 |
| F68-06 | P2 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt:66-68,114-116,139-146`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2053-2066,2265-2267` | 完全并列进入名次衰减时，容器枚举可决定阈值内的唯一 ID | 确定性排序晚于按名次计分 | 低 | 仅固定完全并列，不改既定优先级 |
| F68-07 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt:29-33,54-61`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:176-182,206-215`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1933-1936` | 进程存活且默认语言变化，仅传 ID 和显式续查可按不同规则处理 | 记录了标题语言但比较器未消费它 | 中 | 维持现有不匹配错误和自动继承 |
| F68-08 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt:66-85`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:293-308` | 满容量且两个失败预留重叠，可使无关的成功游标提前失效 | 未发布对象计入淘汰容量 | 中 | 不持久化，保留 32 份成功历史与在用保护 |

<a id="s5"></a>

## 5. 分阶段打磨与重构方案

先查 50 第 843、846 行，再按下列文件名检索已归档 51–67 全文并核第五章，未见另行认领。[67](67_memory_rebuild_autosave.md) 第五章的仓储写侧也交 W026。本篇仅提出三个独立工单和给 W026 的差量，不直接占用其路径。所有拟建文件均尚不存在。实施前按最新归档和规范路径重定位，已有持有人只接断言与差量。

| 阶段、唯一负责人 | 互斥文件 | 实施顺序、依赖及验收 | 回滚 |
| --- | --- | --- | --- |
| 一 · 68-A 记忆读取验收维护者 | 拟建 `apps/android/src/androidTest/java/com/kiyori/data/repository/MemoryQueryReadContractTest.kt` | F68-01 至 08 → V68-01 至 10。隔离测试空间以公开查询执行器和原仓储构造双记录与双块，伪时钟用相对当前时间的宽间隔，暂停点由 W026 注入内部测试依赖。记录候选 ID、预览块、分项、空因、已读差集，不复制检索实现 | 测试污染其他空间或无法重现基线即停，移除该夹具，保留失败记录 |
| 二 · 68-B 词法评分维护者 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt`、`apps/android/src/test/java/com/kiyori/data/repository/MemoryRetrievalScorerTest.kt` | F68-06 → V68-06。只在词法候选末键追加 `thenBy { it.memory.id }`。先以标题、精确编号、权重、时间不同的输入守住旧顺序，再验证全等；仓储调用方只交 W026 | 任一非平局次序或 BM25 原分改变，撤末键补丁 |
| 二 · 68-C 游标维护者 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursorsTest.kt` | F68-07/08 → V68-07/08/09。自动标题续查在 acquire 同步区既核原选区也核当前语言，失配不加 users。发布位通过同一监视器登记，容量按已发布数计算，按 LRU 只移除已发布且 users 为 0 的项。保留失败草稿最后一人释放即删、具名共享和并行互斥 | 先撤 W026 对发布方法的依赖，再撤内部实现。不得把未知 mq1_ 解释为新集合 |

### 第三阶段 · W026 单一合入窗口

| 既有独占文件与唯一负责人 | 只交给持有人的实施差量 | 验收与回退 |
| --- | --- | --- |
| W026 记忆对象库维护者，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt` | F68-01/02/03。`referenceMs = validAtMs ?: nowMs` 供两支激活使用。历史选区传零有效边权，跳过读边。当前选区在关系读取前核实候选版本，发布前在同一短读视图复核参与评分的源与结果身份、更新时间、可见范围。失配使本轮结果明确失效，禁止只删源、保留其下游或自动重发云请求。复用原范围与 W026 的版本参照 | V68-01/02/03/10。若合法当前关系消失、历史重新使用未来边或失效结果发布，停止合入，撤该组候选并保留失败判据 |
| W026 同一仓储文件，同一持有人 | F68-04/05/06/07。把拆词结果按 `trim().lowercase(Locale.ROOT)` 规范后合并扩展，去重再取 32，保留转义星号及单字原词。非空输入拆词为空时返回无匹配，不落入索引浏览。标签与同相似度候选并列用 ID 或块号收尾，反向包含保留已有主体顺序约定，先验证再改。TITLE 用本次已确认的语言构造 Collator，其他调用保持系统默认 | V68-04/05/06/07。不同匹配规则被合并、原有范围命令退化或标题错序时逐个撤对应差量，不重切存量块 |
| W026 同一维护者，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt` | F68-02/05/07/08。接 68-C 的已确认标题语言与发布接口。查无块沿既有失败分支退出，强化仍以成功读取为前提。无效结果不得打包。最终预算通过后在原锁内一次提交成功 UUID 和发布状态，释放仍在 finally。同步区不挂起，不跨网络持有 | V68-02/05/07/08/09。出现失败页推进、重入死锁或遗漏成功 UUID，停止放行并在撤 68-C 前撤调用改动 |

阶段三的两个仓储条目是一张卡的两个提交，按 22-C 与 67 的既定改动重定位，禁止并行改同一文件。68-C 可先保留旧内部调用形式完成过渡，切换与移除旧内部入口同批交付。回退维持原工具字段和既有数据，已知错误未解决前不把撤回候选当验收通过。

<a id="s6"></a>

## 6. 兼容性、风险与红线核对表

| 约束 | 保留和否决条件 |
| --- | --- |
| R48-01/04/05 | 自有 APK 0.1.0/1、自有库 0.1.0、com.kiyori、Gradle namespace、历史入口、工具字段、AIDL/JNI、图 v1、Long ID、UTF-16 均冻结。兼容源码只作判据。reader 不反依赖 app，Nightmare 命名空间与原执行器不动，WebToApp 上游与来源锁只读，独立 shell 不含宿主，terminal 只核父仓 |
| R48-02/03/06 | ObjectBox 5.4.2、`apps/android/objectbox-models/default.json` 和 `apps/android/objectbox-models/default.json.bak` 的 ID/UID、旧偏好及备份原样保留。仓储持有事实、游标对象持有本进程已读集合，试搜和 UI 不复制。保留禁用 AI、当前归档和历史替代时点约束。失败显式返回、取消清理后传播，禁用新模型或降级路径掩盖失效 |
| R48-07/08/09/10 | 不需重新生成向量或迁移旧文档，离线词法和已有工具链继续可用。缺失本机受保护输入只记前提。冻结双语 README、许可、来源、历史证据及所有其他工单持有文件。测试仅合成内容，禁止收集正文、真实用户目录或配置凭据。执行与现场证据单独授权 |

<a id="s7"></a>

## 7. 防退化制度与自动化守卫设计

1. 由 68-A 在同一份合成库上比较两种时钟、加边前后和归档前后。输出仅含测试序号、分项、页号和状态。当前边权正时必须确有新增候选，防止把所有图检索关掉来通过历史用例。令仅靠边入榜的目标另有独立词法命中，再检查失效后的新一轮独立查询能保留其自身贡献。
2. 由 68-B 置换输入、添加无关条目、对调同长度编号大小写。固定语料置换时比较全部名次和过阈值集合。添加无关条目会改变 IDF，只断言平局末键，不强求分数不变。以 UTF-16 块内范围回读原文，区分摘要、预览首块与文内检索的首块。
3. 由 68-C 对成功、失败、取消和最后释放建立显式交错表。每步断言 users 非负、未发布集合不能淘汰成功历史、同一作用域的成功页 UUID 两两不交。冻结测试库时，`未读 = total - excludedBySnapshotCount - memories.size`，hasMore 与未读大于零等价。活库变更只对本轮集合核算。
4. `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:1537-1586` 给出真实页头、分隔和空页文案。预算以最终字符串的 UTF-16 长度验收。未传游标、空字符串、未知自动 ID、具名集合、跨空间分别跑，不将“没有分数”编码为 0。守卫挂现有单测与设备测试入口，缺原生库或无设备时保持待验。

<a id="s8"></a>

## 8. 后续实测与 `verification_pending` 清单

下列均未执行。D 需在产品根有获准 Android 调试工具链、匹配 JNI、隔离测试设备、ObjectBox 测试空间和 68-A 拟建类，方法均尚不存在。J 需相同项目的宿主单测环境和拟增方法。R 需锁定 Rust 工具链和本地依赖。命令均由后续授权者执行。

| 编号 | 状态 | 前提、对应关系和建议命令 | 样本与通过、失败判据 |
| --- | --- | --- | --- |
| V68-01 | verification_pending | D · F68-01 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#historyEdges` | T 前两条、T 后建边。历史 total=1，无续页，当前 total=2 且 B 有边分。历史多出 B 或当前图消失即败 |
| V68-02 | verification_pending | D · F68-02 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#changedSeed` | 固定模型，初筛后和读边后分别暂停、归档唯一种子。旧页明确失效且已读不动，另行查询无纯边目标，未改变组保留 B。孤立 B、静默重发或旧页成功即败 |
| V68-03 | verification_pending | D · F68-03 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#activationTime` | T、T+30 天，置顶关，limit=1。历史浏览及两条均命中的文本激活排序都是 A、B，当前浏览 B、A。投影与顺序互逆即败 |
| V68-04 | verification_pending | D · F68-04 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#caseAndChunks` | 两份 2000 单元知识，各查大小写两组，limit=1 和 2。首块均为 1，首处 [100,103)，次块 [260,263)。改变大小写翻转或把编号前缀当整词即败 |
| V68-05 | verification_pending | D · F68-05 68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#emptyTerms` | 仅分隔符、空白、指定块 1、合法语义无词法位置。前两项失败且不强化，后两项使用相应合成夹具并保持成功语义。空词取首块、计数变化或误拒合法结果即败 |
| V68-06 | verification_pending | J+D · F68-06 68-B/68-A/W026 `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryRetrievalScorerTest.totalOrder"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#thresholdTie` | 置换 1、16 和同桶候选，完全并列 ID 升序，阈值 0.026 仅留 1。精确标题与高权重非平局保留原优先。成员随枚举改变即败 |
| V68-07 | verification_pending | D · F68-07 68-C/68-A/W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#titleLocale` | 隔离进程使用两种校对规则，先确认 A、Ä、Z 顺序有差异，结束恢复语言。存活进程切语言后两种自动续查均报 MISMATCH，同语言可续。仅 ID 绕过判断即败，若进程重启另记 EXPIRED，不能算通过 |
| V68-08 | verification_pending | J · F68-08 68-C `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryQueryCursorsTest.overlappingFailedDrafts"` | 先发 32 个，再预留两个，正反序失败及取消，原 32 个均能取回。对照第 33 个真实发布应按 LRU 淘汰空闲旧项。少一项、泄漏草稿或淘汰在用项即败 |
| V68-09 | verification_pending | D · F68-07/08 68-A/68-C 与 W026 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.repository.MemoryQueryReadContractTest#pageBudget` | 合成长度固定、含代理对条目，页头加首项恰好可容与少 1 单元，具名跨词、自动跨角色、空 ID、同游标并行。失败不登记，成功无重复，跨角色 EXPIRED，耗尽原因正确。任一超预算或重复即败 |
| V68-10 | verification_pending | R+J，备好宿主 JNI · F68-01/02/04 68-A 与 W026 `cargo +1.100.0 test --locked -p kiyori_core memory::tests`，再 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriMemoryCoreTest" --tests "*MemoryDocumentReaderTest"` | 已有超过十个种子的并列输入、反序边、长 ID、代理对、极限文长、编码错误样本按各套实际断言验收。十种子、合法跨度与显式失败应保持，协议漂移或零用例即败。通过也不能替代 D |

### 可核验源码摘录

#### F68-01 · runSearchMemoriesWithDebug 图输入

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2176-2179`

```kotlin
        val scopedById = memoriesToSearch.associateBy { it.id }
        val seedProjection = KiyoriMemoryCore.graph(scopedById.keys, scores, emptyList(), effectiveEdgeWeight)
        val graphEdges = buildList {
            seedProjection.seedIds.forEach { sourceId ->
```

范围已筛到历史时点，但这里仍传有效边权。历史选区应在读边前切断未版本化的关系贡献。

#### F68-01 · expand_graph

`crates/kiyori_core/src/memory.rs:159-163`

```rust
    for edge in ordered {
        if let Some(score) = seed_scores.get(&edge.source) {
            let boost = score * edge.weight * edge_weight + 0.03 * edge_weight;
            let total = boosts.entry(edge.target).or_insert(0.0);
            *total += boost;
```

只要源属于冻结种子，目标就能在 boosts 中从零开始累计。此处没有时间参数，不能让原生算法推断建边时刻。

#### F68-01 · MemoryResultProjection.entry

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt:97-101`

```kotlin
        val neighbors = if (includeLinks && asOfMs == null) {
            memoryRepository.getMemoryNeighbors(
                memoryId = memory.id, includeArchived = includeArchivedNeighbors, includeAiDisabled = false,
            )
        } else emptyList()
```

历史结果不会直接列邻居。验收须再比较 total、分数和续页成员，不能只看 links。

#### F68-02 · projection.boosts

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2192-2197`

```kotlin
        val projection = if (graphEdges.isEmpty()) seedProjection else
            KiyoriMemoryCore.graph(scopedById.keys, scores, graphEdges, effectiveEdgeWeight)
        projection.boosts.forEach { boost ->
            scores[boost.id] = scores.getOrDefault(boost.id, 0.0) + boost.score
            getScoreParts(boost.id).edgeScore += boost.score
        }
```

边分已经汇入目标，累加后只留下目标 ID 与总额。源若稍后失效，单独移除源无法撤掉该贡献。

#### F68-02 · scoredMemoryMap

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2219-2224`

```kotlin
        val scoredMemoryMap = memoryBox.get(scores.keys.toList()).filterNotNull()
            .filter { current -> scopedById[current.id]?.updatedAt?.time == current.updatedAt.time &&
                scopedById[current.id]?.archived == current.archived &&
                scopedById[current.id]?.folderPath == current.folderPath }
            .associateBy { it.id }
        scores.keys.retainAll(scoredMemoryMap.keys)
```

复查更新时间、归档和路径确实能排掉已变的源。仍需核对纯靠它入榜、自己没有变化的邻居。

#### F68-03 · sortUnscored

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1937-1940`

```kotlin
        fun sortUnscored(records: List<Memory>): List<Memory> {
            val activations = if (sortBy == MemorySearchSort.ACTIVATION) records.associate {
                it.id to MemoryCognitivePolicy.computeActivation(it, nowMs, normalizedHalfLifeDays, snapshot(it))
            } else emptyMap()
```

无分浏览使用函数开头取得的当前时间。对历史激活度排序，应与计分和展示共用同一个参考时刻。

#### F68-03 · cognitiveRefTimeMs

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2227-2233`

```kotlin
        val cognitiveRefTimeMs = validAtMs ?: nowMs
        scoredMemoryMap.forEach { (memoryId, memory) ->
            val baseScore = scores[memoryId] ?: return@forEach
            val snap = MemoryCognitivePolicy.read(memory)
            val activation = MemoryCognitivePolicy.computeActivation(
                memory = memory,
                nowMs = cognitiveRefTimeMs,
```

计分分支已优先采用 validAtMs。用该分支作对照可以隔离时间乘数与分词差异。

#### F68-04 · documentTerms

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:814-817`

```kotlin
    internal fun documentTerms(query: String): List<MemoryLexicalTerm> {
        val keywords = splitSearchKeywords(query)
        return (keywords + buildLexicalQueryTokens(query, keywords)).distinct().take(32).map(::MemoryLexicalTerm)
    }
```

原词和扩展词在同一次 distinct 中按字符串判等。大小写等价的编号可能成为两项，还会占用 32 项预算。

#### F68-04 · MemoryLexicalTerm.findIdentifier

`apps/android/src/main/java/com/kiyori/data/repository/MemoryLexicalTerm.kt:63-67`

```kotlin
        while (from < text.length) {
            val at = text.indexOf(head, from, ignoreCase = true)
            if (at < 0) return null
            from = at + 1
            if (isPart(text.getOrNull(at - 1))) continue
```

查找头部时忽略大小写，且继续检查前一字符边界。规范化不能取消边界检查。

#### F68-04 · searchInlineChunks

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:819-824`

```kotlin
    internal fun searchInlineChunks(chunks: List<String>, query: String, limit: Int): List<IndexedValue<String>> {
        val tokens = documentTerms(query)
        return chunks.withIndex().mapNotNull { chunk ->
            val matches = tokens.count { it.find(chunk.value) != null }
            if (matches == 0) null else chunk to matches
        }.sortedByDescending { it.second }.take(limit).map { it.first }
```

内联按命中项数直接排，重复项影响 take 之前的顺序。控制组应保持同分的原始块序。

#### F68-04 · searchChunksInDocument 词法贡献

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2470-2475`

```kotlin
                val coverageMultiplier = computeKeywordCoverageMultiplier(
                    matchedTokenCount = matchedTokenCount,
                    totalTokenCount = keywordTokensForLexicalMatch.size
                )
                val weightedScore = baseScore * effectiveKeywordWeight * coverageMultiplier
                scores[chunk.id] = scores.getOrDefault(chunk.id, 0.0) + weightedScore
```

导入块在得到名次后还按命中数计算覆盖率，错误计数会同时影响两个因子。

#### F68-05 · splitSearchKeywords

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:294-299`

```kotlin
    private fun splitSearchKeywords(query: String): List<String> {
        if (MemoryLexicalTerm.isIdentifier(query.trim())) return listOf(query.trim())
        return if (query.contains('|')) {
            query.split('|').map { it.trim() }.filter { it.isNotEmpty() }
        } else {
            query.split(Regex("\\s+")).map { it.trim() }.filter { it.isNotEmpty() }
```

仅由分隔符组成的输入可以非空但拆出零个关键词。应与未指定文内查询的浏览调用分开。

#### F68-05 · searchChunksInDocument 空词分支

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2408-2411`

```kotlin
        val keywords = splitSearchKeywords(query)
        if (keywords.isEmpty()) {
            return@withContext getChunksForMemory(memoryId).take(validLimit)
        }
```

这里直接按块号取前几项。即使正文没有任何词法或语义匹配，也可能产生非空列表。

#### F68-05 · executeGetMemoryByTitle

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:369-372`

```kotlin
                    limitParam = chunkLimitParam
                )
                if (selected.success && shouldReinforce) memoryRepository.recordRecall(memory.id, aiOnly = true)
                return selected
```

分块成功且未禁用强化时登记召回。应在这一行之前拒绝无有效词的伪命中。

#### F68-06 · scoreLexicalCandidates 排序末键

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt:139-145`

```kotlin
        }.sortedWith(
            compareByDescending<LexicalCandidate> { it.exactTitleMatch }
                .thenByDescending { it.exactIdentifierMatch }
                .thenByDescending { it.bm25Score }
                .thenByDescending { it.matchedTokenCount }
                .thenByDescending { it.memory.importance }
                .thenByDescending { it.memory.updatedAt.time }
```

精确项、BM25、次数、重要度和时间全部相同，比较器没有继续按 ID 区分。

#### F68-06 · keywordResults.forEachIndexed

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2053-2057`

```kotlin
            val maxBm25 = keywordResults.maxOfOrNull { it.bm25Score }?.coerceAtLeast(1.0) ?: 1.0
            keywordResults.forEachIndexed { index, candidate ->
                val memory = candidate.memory
                val rank = index + 1
                val baseScore = computeRrfBaseScore(rank)
```

列表位置立即变成从 1 开始的名次，后续总分排序无法复原此前的平局。

#### F68-07 · Selection.titleLocale

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt:29-33`

```kotlin
        val threshold: Double,
        val sort: MemorySearchSort,
        val settings: MemorySearchConfig,
        val titleLocale: Locale? = if (sort == MemorySearchSort.TITLE) Locale.getDefault() else null,
    )
```

只有标题排序冻结默认语言。其他排序的空语言不应触发游标失配。

#### F68-07 · resumedSelection

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:206-209`

```kotlin
        val effectiveSettings = resumedSelection?.settings ?: settings
        val selection = resumedSelection ?: MemoryQueryCursors.Selection(
            query, folderPath, kind, categoryParam, tagsParam.orEmpty().toSet(),
            pinnedOnly, validOnly, archiveVisibility, asOfMs, startTimeMs, endTimeMs,
```

省略检索条件时直接复用原选区。它与自身相等，不能发现环境已经变更。

#### F68-07 · titleOrder

`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1933-1936`

```kotlin
        val titleOrder by lazy(LazyThreadSafetyMode.NONE) {
            val collator = java.text.Collator.getInstance(Locale.getDefault())
            Comparator<Memory> { left, right -> collator.compare(left.title, right.title) }.thenBy { it.id }
        }
```

排序器另取当前默认语言，同序再按 ID。ID 可以固定当前语言中的平局，无法固定跨语言的相对顺序。

#### F68-08 · MemoryQueryCursors.acquire

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt:66-69`

```kotlin
        val state = State(requested ?: PREFIX + UUID.randomUUID(), selection.takeIf { requested == null })
        stores.getOrPut(scope) { LinkedHashMap(CAPACITY, 0.75f, true) }[state.id] = state
        state.users++
        return state to true
```

新状态在搜索前进入同一访问顺序表。并发失败场景中要把在用保护与成功历史的容量分开计算。

#### F68-08 · MemoryQueryCursors.release

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt:78-84`

```kotlin
        if (state.users == 0 && !state.published) {
            store.remove(state.id)
        }
        val iterator = store.values.iterator()
        while (store.size > CAPACITY && iterator.hasNext()) {
            if (iterator.next().users == 0) iterator.remove()
        }
```

删除自己的失败预留后仍以整表大小判断。另一个未发布预留还在表内时，最老的已发布空闲项可能提前出局。
