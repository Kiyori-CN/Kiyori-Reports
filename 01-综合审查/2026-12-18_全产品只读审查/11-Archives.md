# 11　压缩包预览、编辑副本与解压事务

## 先看会影响用户成果的三条路径

| 用户意图 | 当前代码的关键转换 | 建议必须维持的事实 |
| --- | --- | --- |
| 在压缩包里改一段文字并保留 | 虚拟条目变成缓存路径，工作台把本地绝对路径视作可同目录保存 | 只有用户可持续访问的目标才能作为保存成功的依据 |
| 从嵌套压缩包解压到外层所在目录 | 默认输出继承外层目录，“源目录”按钮又可切回缓存目录 | 预览缓存不能成为普通保存目标，源包身份要能说明 |
| 把多项解压到现有目录 | 逐根发布，后续失败时按路径将已发布项回移清理 | 避免回移发布后新增、替换的内容，给出正确的检查位置 |

以下结论基于固定代码分支。实际应用权限、设备缓存回收、各类归档解码和交错写入均待受控测试。不要拿唯一原件验证。

### ARC-01 · P1 · 条件风险 · 从归档打开的文本可把编辑副本保存到下次进程会清理的预览缓存

**影响** 用户从压缩包打开笔记，编辑后点主要动作“同目录保存”。若写入成功，界面报告“副本已保存”，草稿也可能随之清除。原包未被修改，而唯一编辑副本位于临时路径。新进程首次初始化预览缓存时会清理旧进程目录。

**证据** 归档会话在 `cacheDir/archive-preview/<进程标识>/entry-*/content` 提取条目。请求带 `archivePreview=true`，图片分支已专门隔离，文本与文档分支只把路径、名称、环境和打开方式交给工作台。工作台保留原始 `source`。保存弹窗对起始为斜杠的路径优先同目录保存，`saveCopy` 使用 `source` 的父目录创建新副本。确认成功后把 `savedText` 更新到当前正文，干净状态下持久化逻辑删除恢复草稿。删除旧进程缓存发生在下一次初始化，不能据此声称应用重启瞬间就丢失。

**建议** 从打开请求到工作台、最近历史、恢复草稿贯穿“归档临时副本”来源类型，带外层位置、条目路径和可选源指纹。保存入口默认“选择保存位置”，禁止将预览目录标为持久成果。成功后显示能再次打开的目标。既有旧缓存有可能夹着用户编辑文件，修复上线前评估一次性只读识别和用户主动迁出，不要直接扩大清理。

**验收** 以普通和嵌套 ZIP 内的 TXT、Markdown 和代码文件验证编辑、保存、原包不变、重新进入、进程重建、打开另一压缩包触发缓存清理。确认新文件仍可访问且内容逐字相同。取消选址和写入失败保留编辑内容，草稿不因临时路径而被误判为已保护。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:46-52,110-133` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:758-763,780-782` · `apps/android/src/main/java/com/kiyori/feature/files/FileManagerContentHost.kt:111-120,157-166` · `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:32-40,598-613,666-673,2032-2056,2088-2115` · `apps/android/src/main/java/com/kiyori/feature/documents/DocumentSettingsScreen.kt:145-159` · `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt:258-264` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NoReplaceCreateTool.kt:27-38` · `docs/doc-src/architecture/kiyori_file_manager.md:692-698`

### ARC-02 · P1 · 静态确认 · 嵌套包的“源目录”快捷键会把输出切回内部缓存，删除源包的含义也模糊

**影响** 内层包最初正确指向外层所在目录，但用户点一下“源目录”，可能改为应用预览缓存。若勾选“解压后删除源压缩包”，作用对象是内层临时副本，外层包内的原条目仍在。之后的浏览记录可能指向已经移走的临时副本。

**证据** `outputLocation` 递归继承外层目录。`extractBrowsingArchive` 同时建立两个位置，`location` 取真实内层缓存文件的父目录，`archiveDestination` 取外层输出。按钮直接把目标改为 `state.location`，同时无条件提供解压后删源。实际回收针对传入的物理 `source`。已有测试验证默认输出，但未覆盖主动点击快捷键后的实际参数。

**建议** 标明“外层压缩包所在目录”和“包内位置”。把后端读取地址与用户可选的保存地址分开。来自预览的输入不得把其缓存父目录设为保存目标。内层包不展示能让人误以为会修改外层包的删除选项。

**验收** 外层归档置于手机及本地 Linux，各打开第二层及第八层，分别使用默认目标、源目录、另一窗口和自选路径。保存结果不能落在预览缓存内，原始外层文件不变，历史回退仍可用。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerArchiveLocation.kt:3-16` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:116-133` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:533-544,554-563,611-618,657-664` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:47-66` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt:345-364` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerArchivePaneTest.kt:155-180`

### ARC-03 · P1 · 条件风险 · 解压到已有目录的失败回滚只按路径回移，且原生冲突可能留下未报告位置的暂存目录

**影响** 已发布的第一个目录对外可见。若其他操作在其中新增文件或替换该目录，而第二个顶层项目发布失败，回移操作可能成功带走新内容。常见原生冲突分支还会留下本次暂存目录，但返回信息中没有这个位置。就算没有其他内容被改动，失败后用户也可能不知道解压副本仍占用空间。

**证据** `published` 保存的是暂存和目标路径对。失败分支倒序执行 `commit(to, from)`，未比对发布后的内容是否改变。回移失败会显式附带暂存路径。回移成功却会原样抛出提交异常。原生 EEXIST 等错误抛出不带路径的 `LocalCopyException`，外层遇到此类型直接跳过清理，后端只透传异常自带的路径。其他普通异常则会走递归清理。现有注入普通 IOException 的测试没有覆盖这两种异常的差别。

**建议** 发布前记录每个根的身份及清单。回移前与回移后都核验。出现变化、无法确认身份或回移冲突时，保留有关内容和精确位置，报告部分完成，禁止递归清理不再确定归属的项目。对要求整体发布的用户明确推荐“新建文件夹”。

**验收** 扩展注入第二次发布失败的现有测试，将第二次发布的异常分别设为原生同型的 `LocalCopyException` 及普通 `IOException`。在第一次成功之后新建子项、改写文件、替换目录、把同名目标移走。无关字节和路径都不应被悄悄移除，所有保留的暂存目录均可定位。没有外部改动时仍能正常回滚。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedArchive.kt:217-229,251-272` · `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/standard/NativeNoReplaceCommit.kt:15-34` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt:33-56,135-172,379-386` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplace.kt:38-62` · `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalArchiveExtractionTest.kt:81-101,159-171` · `docs/doc-src/architecture/kiyori_file_manager.md:677-682`

### ARC-04 · P1 · 条件风险 · 解压确认时看到的文件指纹未随请求提交，删源可能针对操作前刚被替换的新包

**影响** 用户对 A 包打开确认页并勾选解压后删除，此时下载或同步任务用同名 B 包替换了 A。确认后可能解压并回收 B。即使 B 可从回收站恢复，这也超出了用户看到的对象。

**证据** 动作准备阶段取得每个来源的检查结果。删除、恢复会提交指纹，归档参数没有携带相应指纹。后端从开始执行时重取快照，解压完成后依据这次快照回收。解压中发生变化已有检查，缺口位于确认前检查和实际执行之间。

**建议** 沿用现有 `fingerprint` 机制为归档操作附确认版本。写入前核对用户已确认的来源，尤其是批次后半段和带删源选项的操作。来源已变化时显示“压缩包在确认后更新，尚未解压或移入回收站”，提供重新检查。

**验收** 界面读取属性后替换同名包、修改大小或更新时间，再确认。后端拒绝旧确认，不产生新输出也不回收新包。操作期间变化及正常批量流程继续通过。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:498-517,592-596,645-664` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt:345-364` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedArchive.kt:220-224,252-255`

## 密码和打开行为

### ARC-05 · P1 · 静态确认 · 密码与确认框都静默截到 1024 个字符，两个不同的输入可能被视作一致

**影响** 使用长口令或粘贴管理器内容时，用户可能生成只能用截短值打开的 ZIP。原输入仍存于用户自己的工具中，解压时输入原值可能不被其他软件接受。超长输入的发生率未知。

**证据** `updateArchiveAction` 对密码和确认值都做 `take(1024)`，提交检查只比较两个裁后的字段。浏览会话和密码箱编辑也各自截取。两个在前 1024 个 UTF-16 单元完全相同、仅最后一个不同的值会变成相等。界面在该路径仅提示“两次密码不一致”。

**建议** 采用共同的显式长度限制。超出时说明上限和粘贴未被完整接受，阻止确认，避免将两个经过静默裁剪的字段视为相等。不要记录口令或将其放入可持久化界面状态。保留进程内单次票据设计。

**验收** 用合成字符序列检查上限前、上限、上限加一、跨代理对边界及后缀不同的长粘贴。确认没有以用户未选择的值生成文件，错误信息和日志不包含输入。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:533-544,600-606,672-676` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:67-74` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:90-97` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:1182-1190` · `apps/android/src/main/java/com/kiyori/data/preferences/ArchivePasswordVault.kt:150-158,169-183`

### ARC-06 · P2 · 静态确认 · 首页搜索的解压弹窗漏接密码和目标选择，出错后缺少可操作的更正入口

**影响** 用户从首页搜索找到加密包，菜单允许解压。需要手输密码时当前对话框却没有密码框，重新检查只读取文件信息。用户只能换入口或事先配置匹配记录。类似地，用户不能在这里按常规方式改目标目录。

**证据** 搜索页把单包送入 `extractIndexedArchive`，但 `FileManagerActionDialog` 没传可选的 `archiveOptions`，其默认值为空。分类页与目录页都传了选项。单包密码错误会清空结果以便用户改输入，只有接入选项组件才能完成这一交互。搜索页也未传 `onPermanentDeleteChange`，普通 Android 删除页的永久删除开关可能显示为可操作却无响应。

**建议** 把不同宿主共用的动作弹层接线集中到一个组件。对可选能力要么传入明确处理器并显示，要么显式隐藏。首页解压支持输入密码、查看真实输出目录与调整位置，保持误输后可修改。永久删除是否在此提供应由产品明确，保留危险操作确认。

**验收** 目录、分类、搜索分别进入相同的加密 ZIP，输入错误后再输入正确值，页面可完成同样操作。搜索页核对永久删除开关不可出现无响应状态，关闭不改变勾选或文件。

**位置** `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileSearchPage.kt:328-337,351-369` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt:79-88,148-174,259` · `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:315-320` · `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:655-662` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:184-194,677-681,702-710` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:47-88`

### ARC-07 · P2 · 静态确认 · 预览加密条目提示“打开”，提交密码后只重载目录

**影响** 用户点压缩包里的文件、输入密码再点“打开”，可能只回到目录。输错时也需要再次点原条目才发现错误。用户很容易误认为输入被接受或点击没有反应。

**证据** 内容读取失败时 `openEntry` 设置 `needsPassword`，没有保留待打开条目的请求。确认按钮调用 `session.load`，后者只刷新目录。ZIP 列目录时不解密正文。现有测试在错误及正确密码之后都手动再次调用 `openEntry`，说明测试证明了可恢复，却没有覆盖用户一次提交即可继续的预期。

**建议** 区分“需要密码才能列出目录”和“需要密码才能读取某一项”。后者保留条目身份、源指纹、窗格和请求代次。提交后恢复本次只读预览，导航或取消后清除意图。错误在原输入框下提示，避免重进目录。

**验收** 加密正文、加密目录、普通条目、取消、提交时换窗格、同名包被替换六种用例。正确口令一次确认后只打开原条目，错误不跳走，取消后无过期请求恢复。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt:97-118` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:55-83,90-99,101-137` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedArchive.kt:56-71,206-214` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerArchivePaneTest.kt:236-253`

### ARC-08 · P2 · 静态确认 · “保存密码”以读取成功为依据，未加密内容也可能把未验证输入记入密码箱

**影响** 对普通归档输入任意值并勾选保存，或打开混合加密包的未加密文件，可能把一个没有被验证过的输入关联到文件名。后续打开同名归档会增加无效尝试并污染用户记录。

**证据** 完整解压只要成功且手动输入非空、勾选保存，就执行 `remember`。预览成功也按相同条件保存。ZIP 的候选匹配仅在加密条目且读取正文时发生。条目未加密时，读取成功无法证明输入正确。这里讨论的是关联正确性，未读取密码箱或任何真实口令。

**建议** 读取层返回本次是否确实使用并验证了手输值。只对已验证的使用结果执行“记住”，未加密时显示“该项未使用密码，未保存”。新建加密包使用用户配置值的场景单独处理。保持不透明票据和原有加密存储方式。

**验收** 普通 ZIP、含普通与加密项的 ZIP、空目录包、正确及错误输入、主动保存新加密包。核对保存次数和文件名匹配，不记录具体口令。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt:341-355,366-374` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:118-132` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedArchive.kt:65-92` · `apps/android/src/main/java/com/kiyori/data/preferences/ArchivePasswordVault.kt:134-145,179-184` · `docs/doc-src/architecture/kiyori_file_manager.md:699-702`

### ARC-09 · P2 · 条件风险 · 密码箱读取失败可能连普通归档的浏览和解压一起阻断

**影响** 密码箱不可读时，用户即使只想看未加密的文件目录，也可能被密码箱错误拦住。普通文件和可选的自动匹配功能不容易区分。

**证据** 未手工输入时，预览调用 `listManagedArchive` 之前先取 `passwords(captured)`，完整解压也在打开归档前读取密码箱。读取检测到损坏、密钥问题或解析异常时会抛错。ZIP 元数据和未加密内容实际不需要密码。已有测试正确保护损坏记录不被覆盖。

**建议** 延迟到格式处理器确实要求口令时再请求用户选择自动匹配或手输。单独、明确地显示“密码箱无法读取，原记录已保留”。不要静默忽略密码箱错误或自动重建记录。普通条目不需要触发与其无关的密钥访问。

**验收** 注入不可读密码箱，未加密包可以浏览，确需密码时出现可理解的错误和手输入口，主动打开密码箱仍报告异常。全程原记录不变，不会自动写入新记录。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:65-89,110-119` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt:344-350` · `apps/android/src/main/java/com/kiyori/data/preferences/ArchivePasswordVault.kt:65-81` · `apps/android/src/test/java/com/kiyori/data/preferences/ArchivePasswordVaultTest.kt:29-41`

### ARC-10 · P2 · 静态确认 · 成功解压但回收源包异常，结果可能仍称“源压缩包保留”

**影响** 用户在结果页看到解压成功并保留了原包，实际原包可能已经移到回收站，只是移动后复核失败。用户难以找到原包或检查残留。

**证据** 解压先设说明“解压完成，源压缩包保留”。回收抛异常时在该说明后追加失败文字并返回成功，原始异常携带的 `stagingPath` 未被传递。回收实现明确存在“已移入，但复核失败”的异常路径。批量界面依据外层成功、结构化成功和路径作判断，此处可能全部符合完成条件。

**建议** 分列“解压结果”和“原包处理”。失败后根据实际回收结果说明原位保留、已进入回收站待复核、位置未知。保留具体检查路径和一键查看。不要因回收失败而重新解压。

**验收** 分别注入移动前拒绝、移动后读取失败、复核变化且原路恢复、恢复冲突。已发布输出不变，原包位置和下一步与磁盘一致，批量结果保留检查提示。

**位置** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt:349-364` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:23-53` · `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:677-694,702-710` · `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt:107-113,261-278`

## 大批量与资源消耗

### ARC-11 · P2 · 优化实验 · 多包解压为每一包重新构造整批路径，压缩嵌套判断也有二次增长

**影响** 每次处理几百或上千个小归档时，路径序列化、解析和 Linux 映射的时间有可能超过真正解压。批量压缩很多独立文件还会反复做祖先检查。

**证据** 解压按每个文件循环，仍生成整份 `sources` JSON。桥接层每次都解码、映射、重新编码，实际提取只消费单个 `source`。全成功的 1000 项批次将构造约 100 万个路径元素，未计桥接二次遍历。压缩校验另以 `normalized.none { ... normalized.any ... }` 检查任意祖先。以上为源码操作次数估算，没有设备耗时测量。

**建议** 仅多源压缩传 `sources`，对单包解压传本项来源和确认指纹。执行前一次构建批次路径映射，在每项写入前仍核验其真实性。祖先检测可用分段排序或路径集合逐级查父，保留重复、嵌套、同名前缀的区分。

**验收** 比较 10、100、1000 个小包及 1000、10000 个独立文件。记录序列化字节、映射次数、主线程最长停顿、堆峰值和总耗时。验证相邻前缀目录、不同祖先同名文件和 Android 与 Linux 互传。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:618-664` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedLocalFileBridge.kt:49-65` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt:209-225,341-370` · `apps/android/src/test/java/com/kiyori/feature/files/FileManagerCategoryActionsTest.kt:97-108`

### ARC-12 · P2 · 优化实验 · 每次预览都创建新目录并重扫缓存，错误和深层嵌套会增加无用占用

**影响** 反复打开同一视频或文档会重复生成副本。大文件预览几次后，小文件也可能无法再打开。密码错误、取消及嵌套深度超限可能留下空目录或已提取但未展示的副本。

**证据** 预览持有进程共享锁，先 `Files.walk` 统计当前缓存，再按至少 256 MiB 预算检查上限，创建唯一目录后单项解压。会话关闭不回收目录，进程更换后的首次预览才清旧目录。嵌套深度检查在提取之后。当前锁和额度能约束两窗格同时写入，不能简单去掉。7z 的整包解码上限是已有合同。

**建议** 先判断嵌套深度。记录预览副本生命周期、缓存键和打开引用，复用仍可验证的相同源与条目。仅回收明确属于临时预览且无引用的项。写入失败清理本次空容器。与 ARC-01 一起保证用户保存的副本绝不混入可回收缓存。

**验收** 两窗格并发打开同一条目、重复预览 100 次、取消和输错密码、已达第八层。测目录数量、重复字节、预览等待及锁占用。运行中媒体和编辑中的文档不会被提前清理，缓存总量仍受约束。

**位置** `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:46-52,99-144` · `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedArchive.kt:149-172,217-245,265-272` · `docs/doc-src/architecture/kiyori_file_manager.md:692-698`

## 开发前的验证约定

把“读取地址”“用户看到的来源”“可选择的持久目标”分开。对压缩和解压共用的操作面板，应由宿主提供完整能力集，通过同一份不可变操作记录驱动按钮、历史和结果。涉及原始内容的复核，优先比较文件树与字节，不能仅断言提示字符串。目录和分类两端应共享相同用例，同时覆盖首页搜索和嵌套预览入口。
