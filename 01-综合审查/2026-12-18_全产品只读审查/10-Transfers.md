# 10　文件移动、冲突处理与结果可恢复性

先把文件管理界面和 Agent 的默认文件工具分开。这里检查的是带 `move_mode`、`copy_mode` 的严格操作链。它已经有临时发布、校验、原子不覆盖、剪贴板代际和结果未知时停止的设计。下列问题主要出现在**同一批多个请求之间**，以及文件已经写入后如何解释和保存结果。

## 建议优先复核的普通使用场景

用户把相机和聊天软件里各一张 `x.jpg` 移到一个相册。两个来源的内容不同，目标相册本来已有第三张同名图片。用户在第一次冲突时勾选“对其余冲突应用相同操作”，再点“移动并替换”。

| 顺序 | 已执行的动作 | A 目录 | B 目录 | 目标目录 D | 用户看到的累计结果 |
| --- | --- | --- | --- | --- | --- |
| 初始 | 选择两个不同来源 | A 图 | B 图 | 旧图 | 2 个来源 |
| 1 | 确认替换旧图 | 空 | B 图 | A 图 | 1 项完成 |
| 2 | 对再次发生的文件冲突套用决定 | 空 | 空 | B 图 | 2 项完成 |
| 结束 | 按最终内容核对 | 空 | 空 | 仅 B 图 | A 图没有独立副本 |

这是根据成功分支做的静态推演。条件包括目标支持严格替换、文件均可读写、没有并发改动、快照都通过校验。并未对真实文件执行移动。随附[独立内存模型](evidence/transfer_cases.py)和[五组样例结果](evidence/transfer_cases.json)，用于将验收用例交给维护者，不能代替 Kotlin 实现测试。样例中替换旧目标是用户明确的选择，需防范的是这项选择还覆盖了本批次的来源和新成果。

### FILE-01 · P1 · 静态确认 · 同名文件批量移动可覆盖本批刚提交的成果，最后两项都显示完成

**影响** 跨目录选来的不同文件使用同一目标名。套用前一次替换决定后，先移动的文件可能在原位置和目标位置都不再存在。复制也可能只留最后一份目标，但原始文件仍在。建议列为下一轮文件写入改动的首个阻断用例。

**证据** 分类及首页搜索都进入 `prepareCategoryTransfer`。源按相对路径区分，目标按 `displayName` 扁平化。冲突选择按 `file.isDirectory` 存储，后续同类冲突在指纹可用时自动完成。各次都重新检查指纹，仍无法识别当前目标是本批刚发布的成果。`replaceLocalConfirmed` 清除旧目标并在移动时删除源，完成计数按逐条回执计算。现有测试分别覆盖不同目录同名、保留两份、跨文件自动替换，但未将三者合并。

**建议** 在确认页建立不可变的批次计划，按环境和实际目标保留每个已选项目的去向。识别同一目标被多个来源占用、已被本批写入、与待处理源相同。把“覆盖原有文件”和“同一批内名称重复”分成两种冲突，后者不继承替换。让用户明确选择保留两份、改名或跳过。最终发布仍使用原子不覆盖，不能用预检替代。

**验收** 加入上表及三张同名图片移入空目录、同名但内容不同、多个后缀、目标位于 Linux、用户中断后重新查看历史。对每个显示成功的移动，检查最终有且仅有一个可辨认的目标成果，或明确的后续处置记录。测试断言应检查内容和原路径，不能只数回执。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:297-310` · `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileSearchPage.kt:335-349` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:156-167,238-243,2116-2145,2172-2183,2251-2258,2266-2285` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedLocalFileBridge.kt:66-70` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplace.kt:36-62` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerCategoryActionsTest.kt:224-247` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerWorkLifecycleTest.kt:623-641`

### FILE-02 · P1 · 条件风险 · 目标文件本身也在所选来源中，前一项可能先覆盖尚未处理的来源

**影响** 选择 `A/x.jpg` 和 `D/x.jpg`，移动到 D。若 A 先执行并确认替换 D，D 原图已被覆盖。轮到第二项才报“来源与目标相同”，无法恢复被覆盖的内容。即使不勾选应用到后续，也存在此情形。

**证据** 索引请求跳过全局“相同目录无需移动”的检查。其来源位置表示索引根。逐项执行时只判断本项自己的源和目标。单次替换后端也仅检查当前一对路径是否相同或互为祖先，没有其他已选来源的信息。对于用户此前明确希望覆盖某个目标的情况，仍需告知目标也已被选中。

**建议** 先归类已在目标目录中的条目，并保留其目标占用。针对多来源传输构造来源与去向的对应表，在执行任何变更之前展示“有 1 个目标也是本次选中的源文件”。允许调整目标或排除指定项目，确保用户见到的是完整影响范围。

**验收** 对同一批次排列两种顺序，覆盖已在目标目录、存储路径别名、复制和移动。明确解决前没有写入。相同决定在不同输入顺序下保留同样的用户内容。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerTransferState.kt:53-79` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:238-260,2134-2169` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplace.kt:18-30` · `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerSourceSelection.kt:8-19`

### FILE-03 · P1 · 条件风险 · 跨卷移动发布后，在删源前缺少对新目标仍然存在且未变的复核

**影响** 跨卷复制阶段完成后，若同步软件或用户从另一窗口移动、替换或修改了新目标，原流程仍可能继续删源。大目录的源端二次扫描会延长这个窗口。这里不假设存在恶意并发。

**证据** `copyLocalNoReplace` 校验临时内容并原子提交，回执只有清理警告及暂存路径。`verifiedMoveLocal` 收到跨卷异常后复制，重新检查源指纹就进入 `deleteManagedEntry`，没有再查新目标。已确认替换的实现则在发布后和移动删源前再次比对目标，已有对应测试。已有跨卷测试覆盖目标抢在发布前出现和删源失败。

**建议** 复用已确认替换的发布前快照和发布后复核逻辑。删源前验证目标身份、完整树及必要的内容摘要。目标缺失或变更时保留源并明确“目标已变化，未移除来源”。这能缩短未检查窗口，不能承诺常规文件系统上的跨卷原子事务。

**验收** 复用测试中的可注入 `commit`，在发布成功返回后、源隔离之前移走新目标、改动子项或改变目标大小，分别断言不删源、不覆盖对方结果、提供准确的待处理状态。同卷移动仍为单次原子提交。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedLocalFileBridge.kt:90-128` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalNoReplaceCopy.kt:39-52,69-101,126-155` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplace.kt:53-62` · `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalVerifiedMoveTest.kt:71-80,135-165` · `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplaceTest.kt:159-169`

### FILE-04 · P1 · 静态确认 · “已复制，源仍保留”还可能表示源目录已被部分删除

**影响** 用户按提示回到原位置找文件时，原路径可能已经不存在。剩余内容可能在隔离目录，完整副本可能只在目标。若把它当作两个完整副本，下一次整理就会出错。

**证据** 跨卷移动把源指纹变化、无法隔离和隔离后部分删除异常统一映射到 `SOURCE_RETAINED`。实际删除先把源改名到 `payload`，再逐项删除，后段失败可只留部分内容。确认替换发布后的移动异常也使用此码。面板与历史分别固定显示“源仍保留”“来源保留”。详情中的底层原因有时能提示残留，但标题与事实矛盾。

**建议** 让结果分别描述目标发布、原位置、隔离位置、清理进度。保留已有外部码的兼容读取，补充可选字段。仅在确认原位置内容完整时说“来源保留”，隔离后失败显示“目标已写入，来源清理未完成”，直接提供查看隔离位置和复制路径。

**验收** 分别模拟隔离前拒绝、隔离后复核失败且恢复成功、删到第二项失败、空隔离目录清理失败。逐项核对真实目录、当前面板、最近任务和重启后的结果。任何未知都不得直接提示源完整。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedLocalFileBridge.kt:101-114` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt:135-172` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplace.kt:53-69` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:2207-2217,2300-2305` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt:197-210` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt:124-127`

### FILE-05 · P1 · 静态确认 · 完成标记可能掩盖暂存清理失败，关闭进度后历史还不显示暂存位置

**影响** 文件复制已经成功但清理失败，会停止余下批次。若正好是最后一项，面板可能显示全部完成、需检查 0 项，用户无法从摘要知道有残留。回到最近任务时，结构化恢复路径也可能找不到。

**证据** 成功回执允许有 `stagingPath`。传输映射首先根据 `response.success` 判完成，再因残留停止。完成计数和历史状态都未纳入残留条件。当前进度面板显示暂存路径，持久对象也包含该字段，历史展开却只显示名称、说明和目标。

**建议** 将“文件已发布”和“需要清理”放到不同字段与计数，展示“已复制 1 项，另有 1 个暂存位置待检查”。复用同一个结果组件绘制进度、最近任务及逐项详情。路径提供复制动作，禁止对残留进行无条件重放或清理。

**验收** 让成功回执携带路径并位于批次首项和末项。关闭面板、重启、打开历史。用户无需查看日志即可找到位置，剩余项标为未执行，已写入文件不再被复制。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalNoReplaceCopy.kt:85-101` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NoReplaceCopyTool.kt:26-31,48-55` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:2198-2217` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt:186-211` · `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/toolbox/screens/filemanager/models/FileManagerHistory.kt:34-40` · `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerTransferState.kt:7-13` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt:96-110`

## 任务记录和状态契约

### FILE-06 · P1 · 静态确认 · 最近任务只保留前 1000 个结果，后面的错误与恢复路径可能同时被舍弃

**影响** 1001 张照片中前 1000 张成功，最后一项出现未知结果。摘要仍会提醒核对，但用户重开应用后可能只找到 1000 条成功记录，找不到究竟要检查哪一项。大批次按来源根目录检查尤其困难。

**证据** 历史存储把任务详情截到 `take(1000)`，另存总数。抽屉已提示保存数量，汇总也按完整结果计算，但最需处理的一项并没有存储优先权。历史文件另有 32 MiB 总上限。

**建议** 限制详情时先保留待确认、隔离位置、部分完成和失败内容，余量再给普通成功项，附原序号、各状态总数及省略数量。超过预算仍无法保存关键项时明确提示，并允许用户在离开结果前导出一份脱敏清单。维持存储上限。

**验收** 构造异常位于第 1、1000、1001、10000 项以及异常本身超过 1000 项的批次。重建后仍能定位需要处理的文件，能区分未保存明细和实际未执行，统计总数不变。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerHistoryStore.kt:51-59,72-89` · `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/toolbox/screens/filemanager/models/FileManagerHistory.kt:19-40` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt:85-110` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:968-977`

### FILE-07 · P1 · 静态确认 · 运行中断后只剩整批起止位置，逐项完成边界无法从记录还原

**影响** 用户在数千项移动期间因进程退出中断，重开时知道结果待确认，但不知道刚才处理到谁、哪一项已发布、哪一个临时位置值得检查。建议按真实文件核对，不自动重复执行。

**证据** `beginTaskRecord` 写入标题、总数和根位置。传输和批量操作逐项结果先在内存累积，结束时一次 `finishTaskRecord`。恢复逻辑仅把没有结束时间的任务标为“结果待确认”。对可移除存储、来源跨目录且目标扁平化的批次，起止位置无法唯一恢复映射。现有契约也未承诺进程死亡后自动恢复。

**建议** 为移动、替换和永久删除优先记录批次内的源、目标和操作 ID。把不可逆步骤前需要核对的对象与已完成的分段结果持久化。采用小型增量记录，限制写放大。启动后提供只读核对列表，用户明确决定下一步，绝不自动补发。

**验收** 在准备、目标发布、源隔离、批次结束前各模拟一次进程丢失。重开能直接定位可能受影响的项目，未能确认的保持未知。若记录介质写满，把“任务历史未保存”放到当前操作页。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:619-635,691-705,963-977,2122-2136,2289-2300` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerHistoryStore.kt:63-70` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerHistoryStoreTest.kt:41-49` · `docs/doc-src/architecture/kiyori_file_manager.md:535-541,555-561`

### FILE-08 · P2 · 静态确认 · 历史文件过大或损坏时，提示清空历史的入口也要先读成功

**影响** 本地历史异常后，用户可能长期无法保存新搜索与新任务。直接清空还可能丢掉对未确认文件操作有帮助的旧线索。

**证据** 初次 `update` 必须先 `read`。超大文件、解析失败或版本不支持会在执行删除变换前抛错。`removeSearch`、`removeTask` 仍经同一路径。抽屉无已结束条目时没有清空按钮。现有测试正确地要求损坏文件不能被新写入覆盖。

**建议** 提供独立的“历史记录无法读取”状态，保留原始文件。可重读、查看体积及版本，或经用户明确确认后把原文件原子归档并初始化空历史。版本较新和数据损坏要分开说明，不复制真实历史到诊断日志。

**验收** 用超出限制、格式不完整、未知版本、临时目录不可写四种夹具打开。失败时源文件字节不变。用户确认重建后新记录可用，并且能找到旧记录保留位置。未确认前不改变历史。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerHistoryStore.kt:32-60,91-96` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt:84-89` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerHistoryStoreTest.kt:61-66` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:955-985`

### FILE-09 · P2 · 静态确认 · 新建与单项重命名只检查外层成功，和复制、批量操作的终态校验不同

**影响** 若执行层返回字符串成功、内外状态矛盾或携带残留，部分入口会关闭弹层并记录完成，另一些会提示未知。当前标准后端正常路径通常返回一致结果，需用注入异常回执确认影响。

**证据** 严格复制和批量动作核对 `FileOperationData` 与 `ToolResult.success`，单项新建、单项改名直接按 `result.success` 归类。后者只有在异常抛出时才设未知。单改名还把后续排序偏好更新放在同一个异常处理区域，可能在成功统计已确定后写出“结果未确认”的信息。

**建议** 复用统一的文件写入回执解析器，保留“明确拒绝”“未确认”“已发布但待清理”的区别。文件操作成功后将偏好或索引更新的失败独立显示为次要提示，不改变已发生的文件事实。

**验收** 对新建、改名和批量操作输入相同的八种组合，含成功与失败、缺结构、标志矛盾、残留路径、抛错和提交后辅助步骤出错。核对重试资格、原输入、历史与真实文件一致。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:677-695,1852-1883,2198-2217,2356-2398` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerActionLifecycleTest.kt:118-123,268-273,284-291` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerWorkLifecycleTest.kt:140-149,755-769`

### FILE-10 · P2 · 静态确认 · 模板部分保持原名仍逐项提交，产生本可提前解释的失败

**影响** 对 `1.jpg` 和 `b.jpg` 使用 `{n}{ext}`，若顺序固定，第一项没有变化，第二项能改名为 `2.jpg`。界面会把本来已经符合要求的项交给同名拒绝分支。若新名字是后续项的原名，还可能受执行顺序影响。

**证据** 模板只在全部名称不变时返回错误，校验新目标间重名，未区分部分不变项。执行循环对每个来源调用 `rename_no_replace`。底层禁止目标等于来源或位于其下。预览取前四项，专项契约写前五项。

**建议** 表单就列出“将改名、无需更改、与当前名称冲突”三个数量，未变化项不写入。对于相互占用的目标，提示修改模板或调整顺序。若确需循环重命名，另设计可恢复的多步操作。统一预览约定并支持查看全部变化。

**验收** 包括部分不变、全部不变、x 到 y 且 y 到 z、同目录撞名、不同目录相同新名。用户确认前已能知道结果范围，最终统计不把无需更改算作失败或已写入。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerBatchRenamePolicy.kt:5-25` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt:245-255` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:597-599,634-657` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NoReplaceRenameTool.kt:18-31` · `docs/doc-src/architecture/kiyori_file_manager.md:497-500`

## 用户能否认出要操作的文件

### FILE-11 · P1 · 静态确认 · 彻底删除回收站同名记录时，确认页不显示原路径

**影响** 两个目录都曾删除同名同大小照片，用户只想清掉其中一张。永久删除前可能只看见相同的文件名与大小。执行用的内部身份仍区分两张照片，但用户失去最后一次辨别机会。

**证据** 回收列表持有完整的 `recycledOriginalPath` 和包含回收根的内部路径。确认页只有非写入、恢复、或普通非回收条目满足特定条件时才显示路径。`PURGE` 时对此类条目不显示原位置。结果标签对回收条目仅取 `displayName`，彻底删除没有目标路径。已有测试证明后端能独立选择同名记录。

**建议** 所有回收操作都显示原路径、删除时间及所在卷。彻底删除先按原路径分组，重复名称优先展示差异目录。删除后历史保留可辨识的来源，技术记录 ID 在详情中提供。继续保留原始指纹与隔离删除检查。

**验收** 在两个目录和两个卷各准备一个同名同大小样例，分别选择一项、两项和全部。只看确认页和只听读屏都能识别目标。历史中任意失败都能对应到具体来源。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:356-376,565-568,637-653,681-687` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt:88-96,213-229,261-279` · `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBinTest.kt:223-242` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerRecyclePaneTest.kt:92-108`

### FILE-12 · P2 · 静态确认 · “可随时恢复”忽略原目录缺失、重名及存储生命周期

**影响** 用户容易把回收站当成永久可靠的备份。重新创建同名文件、移走父目录、卸载或清除应用数据后，恢复条件可能已经改变。

**证据** 删除确认文案写“将移至回收站，可随时恢复”。恢复逻辑要求原父目录存在、回收内容未发生变化、目标不被覆盖。正式契约还区分内部、专属与共享回收内容的保留方式。

**建议** 日常提示用“将移至回收站。恢复时需要原目录可用，且不能有同名项目。”在回收站说明中按实际卷告知保留方式。冲突时给出打开原目录的入口，用户自行处理后再重试。

**验收** 同名冲突、原父目录缺失、存储卷不可用、回收记录损坏分别显示原因和下一步。所有失败都保留尚可恢复的内容，不自动永久删除。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt:192-199` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:57-88,106-123` · `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBinTest.kt:183-210,243-252` · `docs/doc-src/architecture/kiyori_file_manager.md:483-495,519-524`

### FILE-13 · P2 · 设计建议 · 替换面板未展示当前来源路径，勾选范围也没有说明按文件与目录区分

**影响** 当来源来自多个目录、文件大小与修改时间相近，用户难以判断谁覆盖谁。当前面板的“对其余冲突应用相同操作”实际不会把文件操作应用到目录，下一次弹窗可能令人困惑。

**证据** 冲突状态已保存 `sourceName`，面板标题下只显示目标名称和目标目录。元数据只列时间、大小、类型和目录数量。批量决定的键是 `file.isDirectory`。初始确认也只显示前五项及余数。

**建议** 展示上下两行“来自”和“将替换”，用同一坐标对齐路径、大小和时间。把前缀折叠为可展开路径，确保不同的末级目录可读。勾选文案按类型显示“应用到后续文件冲突”，单独说明不覆盖本批已移动内容。保留“保留两份”的主要操作位。

**验收** 两个末尾相同的路径、不同来源的同名文件、文件和目录混合冲突、大字与读屏。能在当前页回答来源、目标、替换范围和后续影响，不需要记忆上一页的项目顺序。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerTransferState.kt:90-102` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt:60-85,91-143,154-159` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:2234-2239,2255-2258,2266-2275`

## 合并实现建议

先在现有 ViewModel 和严格后端之间引入纯函数批次规划，复用已有位置模型与受理结果。每个操作保留不可变的原始来源、目标、稳定序号、冲突类型与决定适用范围。后端是文件事实的最终判断者，视图层负责明确展示。

| 时点 | 最低需要的事实 | 用户看到的动作 |
| --- | --- | --- |
| 选择后 | 真实来源数量、跨目录重名和已在目标中的数量 | 查看全部、排除、选目标 |
| 首次写入前 | 各来源去向及与现有目标的关系 | 替换既有文件、保留两份、跳过 |
| 发布后 | 目标是否就绪、来源是否仍完整、残留位置 | 查看目标、查看待处理项 |
| 中断再打开 | 最后可核对的项目、已确认与未知边界 | 只读核对，明确决定后续动作 |

建议先补 FILE-01 至 FILE-05 的组合测试，然后收敛 FILE-06 至 FILE-09 的结果表达，最后调整文案与批量预览。这里未运行 Gradle 或对设备文件进行任何变更。
