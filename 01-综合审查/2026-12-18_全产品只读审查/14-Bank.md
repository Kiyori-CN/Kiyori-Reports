# 14　换题库后，原来的笔记、试卷与学习记录还在原处吗

固定审查点 `4ea5240df17c`，2026-12-18。适用于原生 Android 题库，含用户界面和 Agent 共享的导入链。未读取任何个人题目、答案、密钥或备份。操作前建议单独保留可重新导入的原始文件和学习记录副本。现有导出能否完整回导尚未验证，不应依赖单份导出来替代原始题库。

## 两种不同的“保留”

| 用户理解 | 当前保存了什么 | 缺的保证 |
| --- | --- | --- |
| 替换后仍能看到我的笔记 | 个人数据库中的正文行 | 正文仍属于原来的题目和版次 |
| 我可以继续做上次的试卷 | 会话、序号、规范题和原题编号 | 当时的选项、答案、位置和计分规则可重放 |
| 删除一个题集后其他题照常做 | 目录与部分活跃页面会刷新 | 已删除位置不会使后续题号错位，分子分母一致 |
| 导入失败后可重试 | 已有部分写入和预检状态可能保留 | 旧库可开、提交结果可查询、重试不会重复追加 |

证据可复核。用项目解释器在内存 SQLite 中取固定提交的笔记建表、读写和索引 SQL 片段，构造了两份自增编号从 1 开始的独立数据。[脚本](evidence/questionbank_cases.py)与[运行结果](evidence/questionbank_cases.json)展示笔记错配、缺列建索引错误和统计分母反例。脚本中的答题与计数部分是简化计算，未执行 Android 代码。以下优先级依据最坏影响与触发门槛，不代表已发生事故。

## 导入与发布

### BANK-01 · P1 · 静态确认 · 替换前仅做表名和计数检查，兼容性错误留到旧库被覆盖后

**影响** 文件能预览、能显示题数，却可能在最后报导入失败。重开题库时仍指向存在结构错误的新文件。选择“增量合并”但当前题目数为零时也走该分支，空题集等既有目录可能丢失。

**证据** 五张表名存在并能计数即 valid。示例五表各一行，缺 `source_files.relative_path`，前置计数全是 1，初始化第一条相关索引得到 `no such column: relative_path`。复制与改名完成后才执行 `ensureCatalogOpen` 和建表建索引事务，旧文件没有保留到可用性确认。还存在完全兼容但零题的输入。

**建议** 在隔离目录完成一致副本、表与列契约、关系及索引可建性、关键读取和实际打开验证。明示“0 题将替换现有 N 题”，缺列、无效版本或空输入按产品约定阻止发布。判定可走空库优化时也检查目录及导入记录。

**验收** 保留带笔记的旧库 A，依次准备缺列、空题、有题无原题关系、正确的四个 B。对 UI 和工具检查前三种的明确拒绝或专门确认、A 仍可做题、重启可用。第四种才切换。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:65-77,249-271,3803-3818,3842-3859,4422-4449` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1694-1712` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:462-477`

### BANK-02 · P1 · 条件风险 · 改名失败后删除旧库再试，第二次失败将失去两个候选文件

**影响** 恢复一次普通导入故障可能需要重新获取题库。旧库存在用户手工添加内容时，原始外部文件也无法完整补回。

**证据** 首次 `renameTo` 返回 false 时直接删除当前目标。若删除成功而第二次仍失败，catch 会删除临时文件。旧连接关闭异常被吞掉，旧 WAL、SHM 删除结果也未校验。此项取决于文件系统失败次序，未在设备上制造故障。

**建议** 旧代完整保留到新代健康检查通过。用同目录的候选代、明确的提交记录和启动恢复流程，切换前暂停读写并确认连接关闭。出错时只清理本次创建且未提交的文件，保留可诊断原因。

**验收** 用替身逐一注入第一次改名失败、目录不可写、关闭失败、旁文件处理失败、切换后首次打开失败及各步骤进程退出。重启只能打开完整 A 或已确认的 B。禁止以创建空库视为恢复成功。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:28-40,3814-3856` · `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:431-488,820-840`

### BANK-03 · P1 · 静态确认 · 现有同步发生在底层输出流关闭之后

**影响** 界面提示“原子替换”时，数据是否成功同步到存储设备没有得到确认。普通复制成功不能验证掉电时的结果。

**证据** `BufferedOutputStream(fos).use` 的块内只有写及 flush，块退出后才调用 `runCatching { fos.fd.sync() }`，并丢弃结果。外层 `fos.use` 不能阻止包装流关闭底层流。同样要注意副本是主库文件，输入若仍有未并入主文件的事务，需要另行处理一致性。

**建议** 在包装流仍打开时按“写完、flush、sync、检查结果、关闭、验证、发布”执行。同步失败终止发布。限定可导入的是独立一致的题库副本，对仍在写入的外部数据库使用受支持的快照流程。

**验收** 用可记录调用顺序的输出流和同步失败替身断言顺序。模拟未合并日志的输入，校验最新题集与题目，不能丢行后宣告成功。设备掉电与文件系统持久性单列验证。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3824-3850,4417-4437`

### BANK-04 · P2 · 静态确认 · 预检把无效 SQLite 显示成标准题库，把压缩包文件数显示成有效题数

**影响** 看到“有效 2 题”的用户可能导入两个各有上千行的文件。选错数据库也会看到有“确认导入题库”按钮的标准预览。

**证据** SQLite 预览读取 detail 的计数却没有使用 `valid`，固定 `isSqliteCatalog = true`、零错误。提交按钮允许全部该类型文件。实提时有第二次校验，缺表会被挡住。ZIP 预检仅按后缀计数，将 fileCount 写入 validRows，界面使用“题”。

**建议** 预检结果拆成“发现候选文件”“已解析题目”“不兼容及原因”。无效输入禁用确认并提供重新选择。对大包分阶段显示“发现 2 份文件，题数待解析”，真实解析后再呈现有效、无效和重复记录。

**验收** 缺表库、有效空库、包含 2 个文件共 321 题的 ZIP、不能解析的同后缀文件分别核对按钮、单位、数量和读屏说明。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankParsers.kt:68-120` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt:1939-1959,2079-2099` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3803-3808,4422-4435`

### BANK-05 · P1 · 条件风险 · 选择同名新文件可能继承上一个文件的“替换”选择

**影响** 用户在目录 A 选中 `catalog.sqlite3`，勾选替换，转去选择目录 B 中的同名文件。若预览卡仍在原组合位置，新任务保留这个高影响选项，主按钮只写“确认导入题库”。

**证据** 预检开始只改 busy、进度，没有移除旧预览。预览卡的 `remember(preview.fileName)` 保存替换、标题和归类选项。若先前预检失败，旧暂存文件可能已被清理，旧卡仍可见。前者的真实触发还取决于组合是否被移出。

**建议** 每次选择建立独立导入 ID，绑定文件、预检、映射、替换确认和作业。新文件默认合并。替换使用清晰的“替换现有 N 题”按钮，确认页对照目标和来源。取消或预检失败后只保留可再次提交的文件。

**验收** 同名同大小不同内容两份文件连续选取，分别覆盖第二次成功、失败、旋转、后台返回。任何前一份的替换授权不得沿用。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1581-1620,1647-1664` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt:1023-1067,1927-1937,1952-1959,2083-2099`

### BANK-06 · P1 · 静态确认 · “取消任务”无法保证停止同步解析和写入

**影响** 用户在导入中点了取消，仍可能看到文件被替换、题目写入或稍后显示完成。新预检也可能被上一个任务的进度与结束状态覆盖。

**证据** `cancelImport` 只调用 Job.cancel。I/O 协程中的 `copyTo`、解析、同步提交和 ZIP 逐文件循环未传入取消信号，进度回调仅写状态。新任务未等待前一个退出，旧任务仍有写共享状态的路径。已进入同步工作后不能依赖捕获 CancellationException 来保证停止。

**建议** 区分可取消的读取、解析、准备和已开始的提交。可取消区按块、按批检查当前作业与取消请求，提交区显示“正在完成写入”并禁用取消。晚到进度只更新匹配的导入 ID。已有写入必须准确报告。

**验收** 在输入流半程、ZIP 第 2 份、SQLite 发布前、发布后分别按取消，立即选择文件 B。验证提交数、暂存区归属、界面状态和最终回执一一对应。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt:1743-1765` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:123-132,1577-1617,1647-1686,1713-1745` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3827-3848`

## 合并、去重和错误恢复

另做了[五个内存合并用例](evidence/questionbank_merge.py)，使用原始建表定义、偏移量查询和核心批量 SQL，启用外键。可查看[逐行标识结果](evidence/questionbank_merge.json)。未执行 Kotlin 包装、全文索引或可选图片等支路。初始仅 A 属于目录，同名指在题库中相对路径相同。各例合并后外键检查都通过。

| 输入 | 规范题 | 原题编号及规范题 | 能从题集关系取到 |
| --- | --- | --- | --- |
| 同一文件原样重导 | A | 1 A | A |
| 不同路径 B | A、B | 1 A、2 B | A、B |
| 同路径末尾新增 B | A、B | 1 A、3 B | 仅 A |
| 同路径同一行改为 B | A、B | 1 A | 仅 A |
| 删除原编号 2 后并入新文件 | A、B | 1 A、2 B | A、B，2 已改指 B |

### BANK-07 · P1 · 静态确认 · 同路径增量合并写入了无法从题集进入的题目

**影响** 用户更新同名题集，回执显示新增了规范题或原题，点开目录却找不到新题。仅靠计数或外键检查无法发现这种不一致。

**证据** `_ext_col_skip` 标记同 ID 或同相对路径的题集，仅题集和题集关联插入排除了这些 ID。规范题、版本和原题仍会独立写入。末尾新增 B 时原题存在但没有题集关联，改同一行时受来源、表、行的唯一约束，可能只新增规范题。上述两种均在内存 SQL 复现。

**建议** 预检展示“相同内容跳过、路径相同内容不同需选择、全新文件新增”。先建立本批接受的来源和原题集合，由它驱动所有关联写入。现有库提供只读核对清单，保留共享版本与用户记录，未确认前不做批量清理。

**验收** 将上述五组用例移植到现有合并测试。对每个宣告新增的原题，从题集进入、检索、打开详情和创建练习应指向同一题。被跳过的题集不产生孤立数据或虚增回执。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:214-230,3939-3975,3983-3992,4008-4026,4075-4091` · `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:431-488`

### BANK-08 · P1 · 静态确认 · 增量合并显式使用当前最大编号，能重新分配已删除原题的编号

**影响** 即使用户从未勾选替换，先删掉最新题集再合并其他题库，也可能把保留的笔记、错题和试卷挂到新题。

**证据** 本地建表使用 AUTOINCREMENT，但增量合并直接指定 `e.occurrence_id + MAX(当前原题编号)`。样本中已分配过 2，删除 2 后当前最大为 1，外部编号 1 被写回 2。旧学习状态按设计保留。只看自增列定义会漏掉此路径。

**建议** 采用数据库分配的新编号和显式来源映射，或在事务内按可靠的已分配上限预留区间。同时引入记录所属题库及原题标识校验。单独调整偏移量不能修复替换与历史错挂。

**验收** 删尾、删中间、删除多题集、清空重建、合并稀疏外部编号，均检查笔记和试卷与原题身份。旧笔记可在“原题已移除”查看，新题没有继承状态。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:214-223,2970-3017,3900-3905,4008-4026` · `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:762-781`

### BANK-09 · P1 · 静态确认 · ZIP 按文件逐次提交，失败后整包重试可重复追加已完成部分

**影响** 第 1 份已写入，第 2 份写入失败。一次“导入失败”提示会诱导用户整包重试。即使规范题去重，目录中的原题数、练习长度仍会增长。

**证据** 每项分别建题集、加题。来源和题集使用忽略冲突，写原题取最大位置及行号后追加。图片还有独立事务。没有整包事务或逐项完成凭证。解析阶段部分异常会加入错误表并继续，与这里的写入失败不同。

**建议** 以导入批次、源文件内容摘要和用户选定策略记录已提交范围。可接受部分结果时返回逐文件清单和“仅重试未导入项”，要求全部成功时在候选库验证后统一提交。区分有意重复追加。

**验收** 三份文件在第二份写入时人为报错，重启并重试。第一份无重复原题、无无主图片，第三份可继续。确认 UI 和 Agent 读到相同的提交清单。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1651-1684,1713-1755` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:2551-2575,2610-2633,2668-2685,2820-2835`

### BANK-10 · P2 · 静态确认 · 部分成功被概括为完成，跳过的行与文件没有准确交代

**影响** 同一个 CSV 里有效行与缺题干行并存，作为 ZIP 导入时，用户可能完全不知道缺了题。Agent 根据成功摘要继续安排练习，会高估可用内容。

**证据** ZIP 只要 parsed.questions 非空就添加该文件，解析错误仅在没有有效题时取第一条。汇总把 errors.size 当作跳过行数，错误可能其实是文件或截断提示。单文件路径的解析错误也没有并入结果。工具返回缺少 skippedRows。已存在的题集同样按一次“新增”累计。

**建议** 回执分开记录发现文件、处理文件、异常文件、有效行、跳过行、重复行、追加原题、已存在题集与新题集。导入有遗漏时首页直接显示“已写入 87 题，另有 3 行未导入”，附去标识化原因和定位。

**验收** 混合空行、缺题干、无法解析文件、重复题集和超过限制的批次，逐级核对预检、写入、Agent JSON 与最终目录，不允许无损形容词。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankParsers.kt:201-216,237-250,679-702` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1727-1753,1759-1777` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:462-483`

### BANK-11 · P1 · 条件风险 · ZIP 解析常驻全部题目和图片，单张限额在整张读取后才判断

**影响** 题图较多、内存较小或带大图的正常教材归档，可能在用户看到进度前触发内存压力。即使最终只保存小图，已分配的大数组仍形成峰值。

**证据** 解析器以条目声明大小累计最多 1 GiB，图片 `readBytes()` 后判断是否小于等于 8 MiB。已接受图存入 Map，所有题目列表一起返回，首个写入批次才处理图。累计 100 张各 3 MiB 的不同图，单是原始图片数据就约 300 MiB，未含其他对象。此为容量推算。

**建议** 按实际读取字节限制单项和总体，在限额处停止。逐项流式校验并暂存至有配额的私有目录，按引用和批次写入。保留取消响应、明确提示跳过大图和临时空间需求。

**验收** 低内存分档下测 100 张 3 MiB、单项刚越 8 MiB、多目录重复引用和中途取消。记录峰值 Java 堆、总内存、临时磁盘、收尾残留与缺图数量。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankParsers.kt:191-250` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1713-1756` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:2610-2624`

## 学习状态与编辑

### BANK-12 · P1 · 静态确认 · 相同原题编号会串用笔记、错题、收藏和题目对话

**影响** 替换或清空后重建的题库可复用编号 1。给新题写笔记会覆盖旧正文，点击收藏可能反而删除旧题收藏。向 AI 追问时可能使用此前另一题的对话。

**证据** 学习库与题目库是独立文件。笔记读取键是 profile 和 occurrence，冲突只改正文、时间。合成 SQL 中旧题 A 笔记出现在 B，保存后行变成“旧题 A 的 ID，题 B 的新正文”。错题键、收藏删除和获取题目对话也信任数字编号。列表甚至同时保留旧 questionId、展示当前题干。界面提示“个人学习历史、笔记不受影响”。

**建议** 使用有稳定来源的题库与原题身份。跨库匹配至少核对来源、题目指纹和版本，旧数据无可靠匹配时放在“原题已移除”，允许独立导出、人工匹配，禁止静默覆盖。给每次迁移保留可撤销映射。

**验收** A、B 均含 1 号题，内容不同。分别写笔记、错题、收藏与对话，往返切换并尝试编辑和清空。两组互不干扰。再验证同题不同版本和相同版本不同题集。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:28-36,343-372,1993-2022,2087-2114,2144-2199,2211-2238,2380-2403,3198-3223` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt:867-875,1039-1042`

### BANK-13 · P1 · 静态确认 · 历史试卷会用当前库的题面和答案重建，交卷也没有校对题目身份

**影响** 复盘时历史“正确”可能与屏幕上的标准答案矛盾。跨库后继续未交卷的旧试卷，可能按另一道题的答案给分，写入新题的熟练度和旧题集的进度。

**证据** 建卷保存了 question_id 和 occurrence_id，读取虽取出两者，实际只用后者关联当前内容。SlotGuard 只读原题号和作答时间，单题提交与整卷交卷都按当前内容评分。即使同库，仅在编辑器把标准答案 A 改为 B，也缺少原版快照。

**建议** 建卷冻结可还原的版本引用与评分规则，历史卷展示冻结版本，题库最新答案作为有标识的勘误。活跃卷缺少原版时阻止错误评分，允许导出未提交答案。提交事务内校验会话、版次与槽位的一致性。

**验收** 建卷后分别改答案、改选项顺序、替换库、删题。已交卷旧分数与旧解析一致。活跃卷不把 A 的草稿计到 B 名下，找不到原版时说明原因并保留输入。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1459-1468,1558-1580,1610-1636,1672-1697,1715-1747,1792-1811,4665-4673` · `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:156-200`

### BANK-14 · P2 · 静态确认 · 删除已答题后可能出现“已答 2 / 共 1 题”，末题位置也会被压回前面

**影响** 复盘、继续练习和 Agent 读取的总数相互矛盾，进度可能超过 100%。删除前排的题后，重新进入可能回到上一题。

**证据** 找不到原题的行在 items 被过滤，totalQuestions 用过滤后长度，answeredCount、正确和错误数仍看全部原始行。剩余位置沿用原 position，但存取游标都按剩余数量限制。原位置 1、2、3 删除 1，停在 3 会被记成 2，页面优先查找位置恰为 2 的题。

**建议** 将历史卷总数、可练数、缺失数分别保存。历史卷显示缺失占位，在可练视图仅对可练集合统计。游标以稳定槽位保存，渲染时再转成当前页索引。

**验收** 两题全答后删一题、三题删第一题再停留第三题、删除全部。重启后检查分母、统计、复盘和定位。现有整题集删除测试可直接扩展。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1610-1662` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:809-822,1198-1214` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:145-152,161-169` · `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:841-874`

### BANK-15 · P1 · 静态确认 · 编辑一处原题会就地改写共享版本和规范题，原有内容指纹仍保留

**影响** A、B 两份题集共用版本时，用户修改 A 中一道题，B 中那道题也可能跟着变。重新导入原始内容、对比版本和增量构建语义索引时可能把新旧内容混作同一条。

**证据** 规范化以题型、题干、选项等算指纹和题目 ID，再按答案等算版本 ID。编辑重新算出这些值后，用旧 versionId 和旧 questionId 做 UPDATE，未改指纹，也未把选中原题单独指向新版本。向量续建只按空间与 ID 差集识别待处理题目。

**建议** 先显示“该版本在 2 个题集中使用”，让用户明确修改范围。单处编辑新增版本，题面或选项改变时重算身份并调整所选关联。历史仍可定位原版，索引按实际输入摘要失效。重建冲突信息和受影响的引用计数。

**验收** 相同版共用、答案不同的两个版本、带图题、只改解释和改题干分别测试。确认其他题集、规范题、历史、全文与向量结果满足用户选择，再重导原文件检查去重。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankNormalizer.kt:148-180` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:2643-2656,2760-2776,2867-2936` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:215-256`

### BANK-16 · P1 · 静态确认 · 跨题集错题练习将后续题的进度记到首个题集

**影响** 用户混合复习 A 和 B，B 的错题可能被归入 A 的目录，在 B 的大纲里仍像从未做过。

**证据** 全部错题或收藏练习把一组原题送入 `createAdHocSession`。会话头取首题的非空 collectionId，作答时 `collectionId.ifBlank { question.collectionId }` 优先选会话值，写题集进度和新增错题时都用同一值。单一题集与会话头为空的模拟卷不具备相同触发条件。

**建议** 把作答归属随每个冻结槽位保存，展示用的卷归属与统计用的原题来源分开。迁移时通过可信原题映射列出可纠正行，不自动改写来源不明的历史。

**验收** 构造 A1、B1、A2 的混合收藏练习，答错 B1，答对其余题。交换列表顺序后，每个原题的所属题集不变。核对错题树、题集大纲和熟练度。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:740-749` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1472-1502,1684-1696,1734-1749,1828-1868,3625-3638`

### BANK-17 · P2 · 静态确认 · 收藏与错题目录使用整个题集的作答量，星标集合上限还被截到 1000

**影响** 100 题的题集已答 80 题，仅收藏 2 题，目录模型可产生 2 题、已答 80 的组合。收藏超过 1000 条后，依赖首页集合的组件可能漏掉较早的收藏状态。

**证据** `browseSavedLibrary` 用保存子集计数作总数，分子直接读原题集摘要，文件夹聚合重复这一口径。刷新快照请求 2000 条收藏，而 listStudyItems 强制最多 1000 条。具体页面是否展示异常数字取决于消费字段。

**建议** 在选定子集中统计已答、错题及进度。每页批量查询原题的收藏布尔值，或另设仅查询 ID 的轻量通道，避免为判断星标加载题干及版本。

**验收** 100 题中只收藏 2 题，分别把 0、1、2 题作答，核对文件、文件夹和工具返回。收藏 1001 与 2001 条时，列表首尾星标应与独立详情吻合。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:539-607,2144-2176` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:222-246`

## 同一题库里的用户和 Agent

### BANK-18 · P1 · 静态确认 · 测试中搜索会隐藏答案，抽题与编辑回执没有同一保护

**影响** 学生在未交卷的测试中让 Agent 帮忙抽题，可能提前看到当前试题的答案、考点与解析。应用其他入口传达的测试规则会显得不可靠。

**证据** 搜索、详情、版本查询针对测试题处理结果。抽题默认包含解答，直接序列化返回。题目编辑也直接返回更新后的题目。序列化函数本身未校验测试状态。现有升级测试主要断言搜索和练习详情隐藏答案。

**建议** 在统一的题目输出边界按当前活动测试集合投影，覆盖抽题、编辑回执、历史和其他会展示答案的结果。明确授权导出与个人笔记的产品语义，区分自学与测试情境。对需要解释的限制提供“交卷后可查看解析”。

**验收** 一道题的题集建未交卷测试，在所有读写返回路径检查答案、考点、解析和正确性。交卷后恢复，另一份仍含同题的活动测试继续生效。加入历史复盘与当前测试交叠用例。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:311-375,430-445,727-756,1037-1059` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:936-939,1073-1076,1293-1341,2036-2051` · `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt:1100-1131`

### BANK-19 · P1 · 静态确认 · 界面保存向量配置后，Agent 语义检索仍读取已清空的旧字段

**影响** 同一个题库在手机内测试连通、搜索可用，Agent 却可能提示鉴权失败。服务无需凭据、缓存命中或无 Android 上下文的测试环境可能掩盖差异。

**证据** Android 工作区把密钥移入独立存储并清空数据库旧值，界面用 `readVectorApiKey`。语义和混合工具仍取旧字段。请求层仅在非空时添加鉴权头。没有读取或使用任何真实密钥。

**建议** 由工作区统一提供配置完整的向量检索操作，调用者传入查询与过滤条件。配置迁移、密钥解析、缓存和错误报告只维护一处。严禁为修复一致性把明文复制回旧表。

**验收** 用假凭据与本地替身覆盖新配置、旧配置迁移、清除、空凭据和无缓存命中。验证 UI、工具语义和混合路径使用相同配置，日志及返回对象不含凭据。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1004-1014,1927-1957,2154-2166,2203-2217` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:275-303` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:430-438,849-859`

### BANK-20 · P1 · 条件风险 · 更换嵌入服务地址后，留空仍会沿用旧服务的凭据

**影响** 用户从服务 A 切换到 B，依照“留空保持已存”保存，随后点测试或构建。若旧凭据仍有效，应用会尝试把 A 的凭据附在发往 B 的请求上。这里仅做代码追踪，没有发起网络请求。

**证据** 保存基础地址与更新凭据分开，空输入跳过写入。测试和构建随后分别取当前地址和已保存的凭据，用两者组装请求。向量空间指纹能校验索引对应的模型与端点，无法约束这次连接测试选择的凭据。

**建议** 地址与凭据按服务配置绑定。更换服务来源时，清楚展示目标并要求重新选择凭据或明确选择无凭据。增加单独的“移除已保存密钥”，更改过程中防止读取半套配置。首次构建前说明打算发送的题目字段。

**验收** 用两个仅在本地的不同服务替身和假凭据，检查切换、取消保存、并发测试、删除及切回。B 收不到 A 的鉴权值，未完成配置前不启动带凭据的请求。

**位置** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt:1304-1328,1353-1365` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1960-1978,1983-2017` · `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:177-188,849-859`

## 建议的实施顺序与界面

1. 先用候选库完成全部打开验证。给替换、合并和清空建立一次操作的身份，保留可重新打开的旧代。用户界面与工具共享入口和回执。
2. 为个人记录保存可靠的来源。旧数据先只读核对，分成已匹配、需确认和原题已移除。不能凭编号相同把已丢失来源的历史自动挂到现有题目。
3. 修复冻结版本、混合练习归属和统一结果投影。涉及学习库格式时保留旧格式可读，迁移副本校验完成前不改写唯一数据。
4. 单独修复向量配置与凭据归属，不必等待数据模型迁移完成。验收只使用替身。
5. 预检页按“来源、将改变的内容、个人记录的匹配结果、确认动作”排列。把“极速”“绝不”“数秒”改成实际题数和结果。模式使用有说明的互斥选项。示例为“合并新题集”“替换现有 8 份题集”。文案中的数字由预检生成。部分完成使用“已导入 6 份，2 份需处理”，可查看原因和重试范围。

## 外部机制核对

2026-12-18 按北京时间核对 [Kotlin use](https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.io/use.html)、[Android FilterOutputStream.close](https://developer.android.com/reference/java/io/FilterOutputStream) 和 [Android FileDescriptor.sync](https://developer.android.com/reference/java/io/FileDescriptor)，用于 BANK-03 的关闭顺序与同步语义。有关多文件一致性的边界见[第 13 份报告](13-Snapshots.md)。实际设备的 I/O 故障、进程重启、交互、屏幕阅读器、内存和联网行为均为 `verification_pending`。
