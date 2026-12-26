---
id: "90"
wave: 14
title: "文档批注、印刷坐标与编辑草稿"
category: "离线媒体、模型与跨设备数据"
scope: ["apps/android/src/main/java/com/kiyori/feature/documents/", "apps/android/src/test/java/com/kiyori/feature/documents/", "apps/android/src/androidTest/java/com/kiyori/feature/documents/", "docs/doc-src/architecture/document_workbench.md", "docs/doc-src/contracts/legado_md3_reading.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20260911-office", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 4
verification_pending_items: 11
---

# 90 文档批注、印刷坐标与编辑草稿

**先核对三个版本。** 打开本地 A.txt，编辑成 B 并另存副本，再改成 C，保留草稿后重启。恢复 C 并以 B 判断脏状态都符合预期。问题发生在选择“阅读原文档”时，私有源快照已由 B 重建，工作台可能把 B 交给阅读器。另两项优先检查是放大后“当前页”仍指向已被裁掉的前页，以及只打印一页却回报全部页。

## 1. 审计目标、范围、前置基线与扫描方法

- 两库 main 的 HEAD 如上，产品工作区只读。已读双方 `AGENTS.md`、产品 `CONTEXT.md`、报告库入口与总索引。对照 `docs/doc-src/architecture/document_workbench.md:27-34,222-234,282-286,351-370,486-499` 和 `docs/doc-src/contracts/legado_md3_reading.md:71-83`，核实原版式、页框、草稿和输出版本。completed 仅指静态交付。
- 用 `git ls-files "*feature/documents/*"` 枚举，按源集、扩展名分组。用 `rg -n 'DocumentInk|DocumentPageViewport|launchDocumentPrint|PageRange|persistDocumentDraft|restoreDraft|ReaderDocumentVersion|DocumentEditBatch'` 从声明追调用和测试。统计物理行含空行、注释。选页、坐标和版本案例均为手算或控制流推导，未执行工程、脚本、测试、构建或设备操作。
- 历史 `08-测试与验收/2026-09-11_办公套件测评与回归/03-复测/pasted-text.txt:18-20` 是提表和转换。79 处理扩展交接，53 的本地书导入从下游接收者展开。本篇止于宿主交付的字节、纸框与回执。未审小说排版、工具包转换、打印驱动、PDF 引擎内部及真实文件。
- `work/20261226-blueprint-b-arch-deadcode/blueprint.md:2344` 限定 Workspace 装配，D 图 `work/20261226-blueprint-d-ui-gaps/blueprint.md:89,102` 已有清除按钮间距和方向，E 图 `work/20261226-blueprint-e-perf-apk/blueprint.md:5` 保护离线输入。A/C 的进程与资料治理没有新增写点。19 已区分私有草稿与原生驻留，24 已清点暂存入口。F10-03/G073 和 F11-04/G084 的工具栏仍归 W081，朗读归 87-B。
- 46 的 G125/F17-01 聚焦主线程等待与取消，G244/F32-03 聚焦切窗关闭。50 的 W053 同持五个文件，此处只补内容和回执差量。对拟写文件名先查 50 逐路径表，再检索已归档 51–89 第 5 章，未发现其余同路径持有人。依 48 的强制约束派单。

## 2. 现状量化画像与热点分布

生产 104 文件（97 Kotlin、7 Java），单测 64 文件（59 Kotlin、5 Java），设备测试 3 文件。八个指定核心文件共 1,195 行，全读 8/8。其余 96 个生产文件按符号定向查找，不宣称逐行覆盖。以下行数不重复计入八文件。

| 分组 | 核心分母与热点 | 静态测试证据 |
| --- | --- | --- |
| 墨迹与页面 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:10-86`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt:15-147`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkPdf.kt:19-138`，3 文件 371 行 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkTest.kt:11-33` 和 `apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkDrawingTest.kt:18-49` 共 5 个 @Test，另有不可变提交检查 `apps/android/src/test/java/com/kiyori/feature/documents/DocumentRefactorTest.kt:115-140` |
| 视口与打印 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPageViewport.kt:5-39` 与 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:32-320`，2 文件 359 行，3 个 onWrite | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentPageViewportTest.kt:8-54` 有 7 个 @Test。两测试源集文档目录检索 PageRange、onWriteFinished、launchDocumentPrint 均为 0 |
| 编辑与恢复 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentEditBatch.java:38-145`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentDraftCodec.java:21-228`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextDraft.kt:11-92`，3 文件 465 行 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentEditBatchTest.java:22-167`、`apps/android/src/test/java/com/kiyori/feature/documents/DocumentDraftCodecTest.java:32-174`、`apps/android/src/test/java/com/kiyori/feature/documents/DocumentTextDraftTest.kt:11-75` 各 15、14、6 个 @Test |
| 跨层抽查 | 核心外的 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1394-1680` 持批注和页面输出，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt:815-826,962-965` 把阅读页接到输出 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt:742-762,792-817,1552-1562,1741-1754` 在全类 101 个 @Test 中抽查。设备 `apps/android/src/androidTest/java/com/kiyori/feature/documents/DocumentPageExportAndroidTest.kt:21-64` 已有双色 200×300 两页、第二页中心红线与实际 PDF 回读 |

## 3. 制度性与根因诊断

### 坐标与页身份要分开核验

1. PDF 预览 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt:88-96,124-136,274-318` 取平台页宽高，用 DISPLAY 渲染，图片和墨层同处带边距的页框，整个列表再按中心缩放、水平平移。页内采样 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt:90-103,132-145` 按本地宽高归一，绘制 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:65-85` 按纸框还原并裁剪。这里只把图层变换逆算一次。DocumentPageViewport 的 1–5 倍约束仅检出测试构造，实际 PDF 用 1–4 倍，双指回调没有消费旋转角。没有找到用户旋转或裁切 PDF 的独立编辑入口。
2. 合成 PDF 若平台报告纸框 600×800，点 (0.25,0.75) 回读应在 (150,600)。设列表 640×900，页框左上 (20,-100)、大小 600×800，未放大位置 (170,500)，中心 (320,450)，2 倍放大、水平平移 +40 后为 (60,550)。逆算先减平移，再绕中心除 2，减纸框原点即还原 (150,600)。超出视口部分只影响可见性。另取内置 CropBox 的页面，按裁后左上原点、宽 600 高 800 的图像坐标定义标记；若平台顺时针转 90° 且返回 800×600，期望 (200,150)，180° 为 (450,200)，270° 为 (600,450)。这些是指定测试基准，PDF 底部原点需先换轴。DISPLAY 与 PRINT 的框、像素取整和实际旋转遵从度待设备验证，禁止重复施加旋转。
3. Writer `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt:588-605,1399-1428,1431-1467` 按居中后的 paperLeft 接收指针，渲染瓦片减页原 left 再加 paperLeft。取页原 left=360、显示 left=600，top=2000，宽高 12000×16000 twip，视口 (1000,3000)，scale=0.05，屏上 (130,550) 得 (3600,14000)，归一仍是 (0.25,0.75)。导出请求应取原页框中的 (3360,14000)，减原框并除 20 后是 (150,600) pt。Impress 以 part 和 slideTop 分页，间隔不落纸，Calc 连续网格不走批注页面输出。
4. `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkPdf.kt:24-77,83-117` 核身份、代际、正文修订与渲染修订。PDF 不超过 200 页、4800 万像素，PNG 只画选页。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeRenderPlan.kt:119-156` 等比收缩后取整，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeEngine.kt:622-623` 限边 2048。600×800 页取 1440×1920 PNG，标记应在 (360,1440)。设备打印对照采用三页内容 A/B/C，区间 [1,1] 只应产生 B；另取 612×792 pt 画布，Office 固定边距 24 pt 时，600×800 比例的 Office 页面按 1400 目标宽取整为 1400×1867，缩放因子 744/1867，目标约 557.90×744 pt、左上约 (27.05,24)，底图同一点应落在 (166.52,582) 附近。同点是源页内预置的印刷标记。系统打印走 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt:414-422` 和 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:40-55`，PDF 直通源文件，Office 取引擎瓦片，两者均未接收 ink。契约明确叠墨的是页面 PDF/PNG，不能把系统打印未叠墨判为违约或擅增合成功能。

### 撤销、旧版记录与外部提交

- `apps/android/src/main/java/com/kiyori/feature/documents/DocumentFindPage.kt:42-52,78-79` 绑定 id、revision 和缓冲引用，拒绝截断结果的全替换。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentEditBatch.java:65-99,110-126` 校验 UTF-16 边界、UTF-8 长度、历史权重和正反偏移。例 `aaZ` 同时删除相邻两个 a，beforeStart 为 0、1，afterStart 都是 0；逆向依序加回，两次空串匹配不多消耗 Z。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:771-776,869-881,2015-2046` 再验归属、无变化不清 redo，50 条及 4 Mi 字符预算分别约束两栈。普通输入的大差异可能被预算裁掉，不能据此承诺无限撤销。
- `apps/android/src/main/java/com/kiyori/feature/documents/DocumentDraftCodec.java:45-85,121-170,173-190` 保持 KIYORI2 元数据、两组 UTF-16 单元、尾部和代理对校验。Receipt 验总长和含随机提交 ID 的头，未逐字验证正文。旧 JSON 受 14 MiB 预算，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextDraft.kt:13-21,63-91` 区分旧备份和未完成文件。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:2100-2132,2248-2278` 写前冻结未知标记，正常输入防抖 500 ms，外部成功才更新基线。未知态恢复后禁止重提，已有测试 `apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt:1712-1721`。
- 批注按来源、环境及输入摘要分键，schema 1 核指纹，最多 512 笔、65536 点、每笔 4096 点和 4 MiB。不同来源同名、同路径换字节不会直接复用旧键。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1394-1423,1427-1442,1456-1497` 维护 32 步历史，流式、待编辑或已改正文不得重放旧版式笔迹。正常分支不能证明底层已发布，也不能证明跨进程保留了撤销栈。

## 4. 发现清单（Findings）

| 编号 | 等级 | 源码位置与符号 | 触发与影响 | 根因及现有保护边界 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F90-01 | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:2156-2164,2269-2273` restoreDraft、`apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt:54-83` prepareReaderDocument | A 另存为 B，再改 C 并恢复，选择“阅读原文档”可将 B 写入 A 的阅读键，原外部文件未改写 | 保存基线被当作源字节。持久授权且同格式的 content URI 可直接返回，问题明确限定走私有快照的 TXT，含编码重建风险 | 高 | 需兼容设计 |
| F90-02 | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:283-286,1414-1419,1502-1524` persistDocumentInk | 平台结束写入却未发布新内容时，允许离开，再开可读到旧笔迹。仅余可恢复备份也会被当成无笔迹 | 序号只裁决哪次完成，没有回读。参照文本 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextDraft.kt:25-51` 的提交后核验。只查主文件，未走与文本同等的 AtomicFile 恢复语义。外显异常已有失败保护 | 中 | 需兼容设计 |
| F90-03 | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt:187-202,288-295`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt:815-826,965` | 视口高 800，4 倍放大后可见原列表 y=300–500。若前页仅余 y=0–80、后页跨 90–690，前页已不可见，当前页 PNG 仍取前页 | firstVisibleItemIndex 属布局坐标。图层缩放不重排列表，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:919-936` 提字也消费旧页，复验同页无法发现页号推导错误 | 中 | 否 |
| F90-04 | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt:88-96,297-318`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt:56-68,93-104`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:13-15` | 设备若可打开 8193 页的合成 PDF，页索引 8192 上落笔，预览或提交构造笔画触发 require，可能中断绘制或手势 | PDF 枚举全部页，未沿用笔画索引上限。64 MiB 输入限额不约束页数（`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:638-647`），200 页仅限制 PDF 导出。Office 有独立上限（`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeNativeBackend.kt:39-51`） | 低 | 需兼容设计 |
| F90-05 | P2 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:54-62,74-80` documentInkHits、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1450-1453` eraseInkStroke | 纸上横线 y=.5，橡皮 x=.5，两采样点 y=.4、.6，路径横穿但两端都超出默认半径。600×1200 页面半径 .025 对应横 15、纵 30 像素 | 只测离散橡皮点对笔画线段，归一平面欧距忽略纵横比。单点分支还缺少画笔半径，正常同页密集采样已有保护 | 中 | 否 |
| F90-06 | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:154-165,210-214,288-310,319-320` 两个 onWrite | 三页 TXT 只请求零基第 1 页，实际一页却回报全部。Office 无交集时如能写出也宣称全部 | 区间过滤与回执分开推导。Office 非空列表能逐页回报。PDF 90–105 行始终输出整份并回报全部，不能据此断言系统最终多打 | 中 | 需兼容设计 |
| F90-07 | P2 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:51-55,257-269` launchDocumentPrint、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStorage.kt:38-43,59-64,118-129` append | 大 TXT 单行每 12000 字符可凭空多两个 LF，分页随是否建立编辑缓冲变化 | 存储分片被当作段落。小 TXT 在 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:661-668` 无分隔拼接，大文件返回只读索引。异步搬移不能消除插入字符 | 低 | 否 |
| F90-08 | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1530-1546,1574-1580,1604-1627,1632` prepareRetainedPageOutput | 输出已写部分非空字节但进程中止，重启后残件可被列出并再次选中，损坏字节能通过目标同摘要校验 | 直接以最终扩展名创建候选，正常 finally 会清理，进程中止无法保证。重新出具票据只核路径、长度并按现值算摘要，跳过生成后的格式核验 | 中 | 需兼容设计 |
| F90-09 | P2 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1653-1679` deliverInkPdf | 目标已回读一致，仅私有副本删除失败，用户仍看到“结果待确认”，可能误判后另存 | opened 只能区分是否进入写入窗口，清理异常与真正无法核对共用出口。文本交付已有独立残留提示 | 低 | 需兼容设计 |
| F90-10 | P2 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt:588-605,1270-1277,1298-1299` inkPoint、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:78-82` drawDocumentInk | 一笔从页内 A 离开纸面沿外侧移动，再由同页 B 返回。A、B 被直接连线，屏幕及导出可出现未画过的横线 | 无效坐标只跳过采样，未结束当前连续路径。纸框 clipRect 无法移除两端都在纸内的连线 | 中 | 否 |

## 5. 分阶段打磨与重构方案

### 第一阶段，先固定样本与写锁

在 W023 前置与 W053 排期内接收差量，仍由 W053 单人合入所有 Workspace、ViewerScreen 和打印适配器接线。下列清单按文件互斥，拟增测试尚不存在。先补本文 V 的失败样本与正常对照，保留现有断言。新单只交纯计算或原类内判断，不接管文档、写流或导航。

| 唯一持有人与追溯 | 文件边界 | 实施与回滚 |
| --- | --- | --- |
| W053 工作台持有人，F90-01、02、03、05、06、07、08、09 → 同号 V，另 V90-11 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt`、`apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt`、原拟增 `apps/android/src/test/java/com/kiyori/feature/documents/DocumentPrintCancellationTest.kt` | 只交下述差量和断言，绝不再派本篇写者。保留 G125、G244 原验收，先排空引擎和选取器票据，逆序撤本篇接线，旧草稿、未决副本与原会话保留 |
| 90-A 宿主来源维护者，F90-01 → V90-01 | `apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt`、`apps/android/src/test/java/com/kiyori/feature/documents/ReaderDocumentStoreTest.kt` | 在写阅读键前拒绝把恢复基线当源字节。先撤消费者再撤判断，失效时保持显式失败，保留阅读键与原件 |
| 90-B PDF 视口维护者，F90-03、04 → V90-03、04、11 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt`、拟增 `apps/android/src/test/java/com/kiyori/feature/documents/DocumentPdfViewportTest.kt`、`apps/android/src/androidTest/java/com/kiyori/feature/documents/DocumentPageExportAndroidTest.kt` | 统一页号与超限手势判断，保留列表预热；撤显示和页号推导时保留输入上限，页号未定不发起当前页输出 |
| 90-C 批注几何维护者，F90-04、05、10 → V90-04、05、10、11 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt`、`apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkTest.kt`、`apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkDrawingTest.kt` | 同一几何函数供两阅读面调用，与 W053 同批切换内部回调。撤回先禁提交过期手势，再退回调用和算法，不改既存点集 |
| 90-D 页面输出维护者，F90-08 → V90-08 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkPdf.kt`、拟增 `apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkRetentionTest.kt` | 只抽取可重用的格式核验，不自行发布、清理或持票。撤调用后保留未核残件，禁止按龄删除 |

### 第二阶段，先核身份与提交，再解释内容

- **01、02。** W053 给 WorkspaceDocument 增内部只读的快照来源标记，正常打开采用真实来源，restoreDraft 一律标为恢复基线。90-A 在原 SOURCE 分支保留有效同格式授权 URI；缺少可证原件时沿现有错误出口要求重新打开实际来源，不能把 savedText、EDITOR 或同名路径充作原件。EDITOR 仍由显式选择交接。文本头、saved、当前正文以及原 ABI 均不变。批注在同一个 inkStorageLock 内按序列冻结一次编码，完成写入后用 AtomicFile.openRead 限长回读并与本次字节精确比较，再次核序列后才解除失败保护。读取兼顾主文件和有效 .bak，仅 .new 不算提交，核路径和链接后由 AtomicFile 恢复。已调用 finishWrite 后验证失败不再 failWrite 已结束的流。
- **03、04。** 90-B 在同一坐标原点换算 `visibleY = centerY ± viewportHeight/(2*zoom)`，根据实际列表 contentPadding 和 item offset 换算纸框，选首个正面积相交页。快照流同时观察布局、偏移、尺寸和 zoom。让导航、HUD、选页回调共用结果，预热仍可按布局锚点。无交集或尺寸未知不发布可导出页。W053 在当前页动作确认事实有效。该修订不改滚动模型，不能直接替换为单页适配器。90-C 共用 schema 1 索引判定，90-B 在超限页传入禁用的画笔输入并给出已有错误提示样式，保留浏览。拒绝时不消费手势、不创建 stroke，不映射至末个合法页。
- **05、10。** 以纸宽为单位，把临时命中向量变为 `(x,y*height/width)`，半径按现有宽度比例计，单点与线段都加半笔宽。两端传原纸框比例，不持久化屏幕宽高。橡皮连续段和笔画段先按扩张包围盒过滤再算最短距离，避免对全部点对生成集合；限定每次检查量，长运算离开绘制回调，提交前由 W053 核身份、笔迹序列、版式与 busy。若采样明确出纸、跨页或纸框代际变化，终止原连续段，本次手势只提交出纸前有效前缀一次，抬起前不接续；多指取消仍清空。不修改旧笔迹或引入第二套历史。
- **06、07。** W053 在已冻结的布局上一次计算 `indices = (0 until count).filter(containsPage)`，升序去重，空交集在写流前走失败出口。文本与 Office 按实际 finishPage 成功的索引压缩连续区间，文件关闭完成才交回执。PDF 矢量直通仍仅声明实际完整输出，单独核系统对全件的页段过滤。无缓冲 TXT 分片按原顺序无分隔供给原分页器，跨片保留尚未断行的正文，原换行只消费一次，编辑缓冲优先。保留 W053 的异步取消与终态仲裁，勿为修正换行把整份 TXT 再复制一遍。
- **08、09。** W053 在最终列表之外用同卷私有暂存，写完关闭并沿 90-D 校验格式、非零页数、可解码性、预期页数或尺寸及预算后再原子发布。不能原子发布就明确失败，保留可核对材料。旧同名规则的历史件在出具票据前重新校验，缺少历史摘要不追认原始内容，损坏件不能写目标。区分写入前、已进入写入窗口、目标回读已确认、仅清理失败，核对成功后更新阶段再尝试删除。已确认且残留时只报告清理问题，取消按已达到的阶段处理，不自动重试。

### 第三阶段，联合验收和撤回

先以合成件通过纯计算对照，再接 W053 的冻结快照、延迟回调和失败注入，最后验原生回读。任一旧件兼容失败先暂停对应发布，保留原记录和未决目标，排空写入、引擎和绘制租约。按 W053 消费端、90-A/B、90-C/D 的依赖倒序撤增量。不得删除恢复记录消除失败，不能把本次修正当作授权写回源文件。

## 6. 兼容性、风险与红线核对表

| 约束 | 放行判据与停止条件 |
| --- | --- |
| R48-01、04、05 | 自有 0.1.0/1、com.kiyori、com.ai.assistance.operit 命名空间、AIDL/JNI、兼容入口、协议和历史路由冻结。reader 不反依赖 app。Nightmare 旧执行器及命名空间、webtoapp:shell 独立边界、上游与来源锁均只读。terminal 仅核父仓引用 |
| R48-02、03、06 | Workspace 单写，Office 原引擎，系统只收一次交付；不得静默替换、重复提交或猜测未知。草稿路径、JSON 旧版、KIYORI2、批注 schema 1、来源环境、阅读键及 ObjectBox 模型版本与 UID 备份原样保留。错误不得携正文或真实路径 |
| R48-07、08 | 保留离线 Office、本地忽略输入、授权与许可证、历史证据、中英 README。缺设备和受保护输入只列待验。禁止读取个人资料、批量清理暂存和覆盖源件 |
| R48-09、10 | 只列后续验收，未执行 CI 或发版。W053 文件仅提交断言与差量，W081 和 87-B 均无写入，重复落点先停并重排唯一持有人 |

## 7. 防退化制度与自动化守卫设计

1. 用同名不同内容的两份合成 TXT 和三代正文做字节断言。先比较来源标志、编辑串、saved 和实际交接字节，再断言失败时阅读键内容未变。伪造 AtomicFile 的测试替身仅在夹具中让 finishWrite 返回而保留等长旧值；必须看到失败锁且仅最新序列可解锁。
2. 对同一页记录四角内缩标记和非对称中心点，组合横竖屏、1/2/4 倍、平移、非零页边距以及前页只剩一条边。断言页号、墨迹中心和底图标记均一致。仅中心红线无法区分 180°。对超限页、跨页和稀疏橡皮采样明确检查历史栈变化次数。
3. 打印假回调收集请求页、完成页、实际 PDF 页标识和终态次数。正文分片前后按 UTF-16 比较，空区间、越界区间与取消分别断言。另验 612×792 pt 纸、左右 54/18 pt 和上下 48/36 pt 的非对称可印边界。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:196-208,249-255,302-305` 使用 24/36 pt 固定边距，设备若有裁切，按实际 pageContentRect 及画布原点复核，不能重复平移。该项没有设备结论。
4. 分别注入生成中止、目标打开前失败、写入后回读不符、已确认后私有删除失败。核发布列表、提交次数、消息与残留同时成立。固定历史件仅用脱敏副本，校验器失败不能删源。未来沿现有测试任务收集每个分支，不把命令退出成功替代具体用例计数。

## 8. 后续实测与 `verification_pending` 清单

全部未执行。表中“本机”需工程正式 JDK、SDK、已有离线输入和可用 Gradle 环境，在产品根目录运行；“设备”另需获准的隔离 Android 设备、打印服务和可丢弃样本。所有新增分支断言、注入点及新类尚未实现，已有类只提供入口。命令不自动完成手势、打印服务或进程重启的现场部分。

| 验证 | 状态 | 前提与建议命令 | 样本、通过及失败标准 |
| --- | --- | --- | --- |
| V90-01 | verification_pending | W053、90-A，本机补夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentWorkspaceTest" --tests "*ReaderDocumentStoreTest"` | F90-01。本地 A→另存 B→改 C，恢复后正文 C、基线 B；选原件只准交 A 或明确不可证，选编辑交 C。再测已授权同格式 URI、旧 JSON 和新建草稿。交 B 冒充 A、改原件或污染阅读键均失败 |
| V90-02 | verification_pending | W053，本机补 AtomicFile 替身后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentWorkspaceTest" --tests "*DocumentTextDraftTest"` | F90-02。等长旧值、仅 .bak、仅 .new、两次相继保存和重试。旧值不解除离开保护，备份按原契约恢复，孤立临时件不发布。错指纹可编辑或旧序列解锁即失败 |
| V90-03 | verification_pending | 90-B、W053，本机新增类后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentPdfViewportTest"`，设备补手势 | F90-03。高 800 的相邻双色页按第 4 章放大，4 倍时 HUD、提字、PNG 均选后页，回 1 倍选首个实际可见页；切屏和滚动再验。只剩不可见前页却仍输出前页即失败 |
| V90-04 | verification_pending | 90-B/C，本机补类与边界后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentPdfViewportTest" --tests "*DocumentInkTest"` | F90-04。零基 8191 可提交，8192 可阅读且明确禁画，不创建无效笔迹。崩溃、夹到上一页或更改历史即失败 |
| V90-05 | verification_pending | 90-C、W053，本机补几何断言后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentInkTest" --tests "*DocumentWorkspaceTest"` | F90-05。横竖纸框各测连续跨线、异页、单点和偏离路径。仅同页相交笔迹整笔移除，一次撤销恢复。稀疏采样漏删、误删邻线或重复入栈即失败 |
| V90-06 | verification_pending | W053，本机补原拟增类后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentPrintCancellationTest"`，设备按系统预览选页 | F90-06。三页带不同字标，选 [1,1]、[0,0]+[2,2]、重叠、无交集、全件与中途取消。文本和 Office 实际页与回执一致，空交集不写，取消仅一终态；PDF 直通另核系统最终范围和第 7 章非对称边距。少页报全、纸边截字或回调两次即失败 |
| V90-07 | verification_pending | W053，本机补文本捕获后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentPrintCancellationTest"` | F90-07。1,080,000 个 ASCII 字母无换行，90 个 12000 字符分片，旧拼接预计多 178 个 LF。另测 CRLF 和跨片代理对。入分页器文本与同源编辑缓冲一致才通过，多换行、漏字或错页即失败 |
| V90-08 | verification_pending | 90-D、W053，本机新增断言后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentInkRetentionTest" --tests "*DocumentWorkspaceTest"`，设备补终止重开 | F90-08。非空截断 PDF、只有文件头的 PNG、正常旧件和新件。不可解析者不得签票写出，可核实旧件由用户明确另存。坏件复制成功、自动删除旧件或后台重放即失败 |
| V90-09 | verification_pending | W053，本机补提供者和删除失败替身后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentWorkspaceTest"` | F90-09。目标读回一致而删除失败仅报已交付且残留，摘要不符仍待确认，两者只提交一次。交换提示、自动重试或误删待核件即失败 |
| V90-10 | verification_pending | 90-C，本机补轨迹夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentInkDrawingTest" --tests "*DocumentInkTest"` | F90-10。Writer 出纸绕行、幻灯片间隙返回、正常连续与双指取消各一组。纸面不跨越无效区间连线，正常笔不断，取消不入栈；导出多出跨纸连线即失败 |
| V90-11 | verification_pending | W053、90-B/C，设备扩展已有类后 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.feature.documents.DocumentPageExportAndroidTest`；本机 `.\gradlew.bat :app:testDebugUnitTest --tests "*DocumentEditBatchTest" --tests "*DocumentDraftCodecTest" --tests "*DocumentWorkspaceTest"` | F90-01、02、03、05、10 联验。第 3 章非对称标记随 0/90/180/270° 和裁后纸框回读，PDF 中心误差 ≤1 pt、PNG ≤2 px，按标记中心计。页数、邻页、保存未知、32 步墨迹及 50 项/4 Mi 字符文本限制、无变化保 redo 均正确；旧格式拒读、错位或重投即失败 |

### 可核验源码摘录

#### F90-01 · 保存副本后的 savedText

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:2269-2273`

```kotlin
                    val saved = current.copy(savedText = current.text)
                    document = saved
                    message = success
                    try {
                        writeDraft(saved)
```

本次交付成功更新的是脏状态基线，原件路径没有随之改指副本。校验须让两个版本拥有不同内容。

#### F90-01 · restoreDraft 重建 snapshot

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:2156-2161`

```kotlin
                    val snapshot = File.createTempFile("source-", ".snapshot", root)
                    pendingSnapshot = snapshot
                    snapshot.writeText(draft.saved, Charsets.UTF_8)
                    WorkspaceDocument(
                        UUID.randomUUID().toString(), name, source,
                        (json.opt("environment") as? String)?.takeIf(String::isNotBlank), kind, snapshot,
```

重建字节来自上次保存的字符串。即使来源名仍正确，也不能据此把 UTF-8 重编码结果认作当初的原件。

#### F90-01 · prepareReaderDocument 的 SOURCE 读取

`apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt:75-78`

```kotlin
        } else {
            require(Files.isRegularFile(document.snapshot.toPath(), NOFOLLOW_LINKS)) { "文档源快照已失效" }
            Files.newInputStream(document.snapshot.toPath(), NOFOLLOW_LINKS).use { input ->
                val buffer = ByteArray(32768)
```

未直接返回持久授权 URI 时会读这个文件。常规文件检查只能证明快照存在，授予阅读键前还需核来源。

#### F90-02 · prepareDocumentInk 的恢复条件

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1414-1418`

```kotlin
                    val file = File(root, "annotations/$key.json")
                    val strokes = if (file.exists()) {
                        require(file.isFile && file.canonicalFile == file.absoluteFile && file.length() <= 4 * 1024 * 1024) { "批注恢复文件无效或超过预算" }
                        decodeDocumentInk(file.readText(Charsets.UTF_8), fingerprint)
                    } else emptyList()
```

只余旧备份时主路径可能不存在。应保留指纹与上限检查，区分可恢复备份和无记录。

#### F90-02 · persistDocumentInk 的成功边界

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1515-1520`

```kotlin
                        val stream = atomic.startWrite()
                        try { stream.write(encodeDocumentInk(value).toByteArray(Charsets.UTF_8)); atomic.finishWrite(stream) }
                        catch (failure: Exception) { atomic.failWrite(stream); throw failure }
                    }
                }
                if (sequence == inkSaveSequence) inkSaveFailed = false
```

序号仍是最新就解除失败状态。应在同锁内确认发布内容，再作这一裁决。

#### F90-03 · DocumentPdfReader 的页号发布

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt:196-201`

```kotlin
        navigation.snapshot = DocumentCanvasNavigationSnapshot(
            facts = DocumentNavigationFacts(
                ready = pages.isNotEmpty() && !busy,
                busy = busy,
                index = listState.firstVisibleItemIndex,
                count = pages.size,
```

导航页号取布局首项。视口缩放后须核实该项是否还与变换后的可见纸面相交。

#### F90-03 · DocumentPdfReader 的 graphicsLayer

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt:288-292`

```kotlin
                .graphicsLayer {
                    scaleX = zoomScale
                    scaleY = zoomScale
                    translationX = panX
                },
```

列表完成布局后再放大，水平平移也在此应用。核验要覆盖垂直裁切后前页完全消失的状态。

#### F90-03 · preparePageImage 的索引来源

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt:962-965`

```kotlin
                    pageCount = navigation.snapshot.facts.count,
                    onDismiss = dismiss,
                    onPdf = { dismiss(); workspace.prepareInkPdf { launchPageOutput(it, "pdf") } },
                    onImage = { dismiss(); workspace.preparePageImage(navigation.snapshot.facts.index) { launchPageOutput(it, "png") } },
```

当前页图像直接使用导航事实。核验需要比对可见标记和实际输出页，仅有正确页数不够。

#### F90-04 · DocumentInkStroke 的页域

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:13-15`

```kotlin
internal data class DocumentInkStroke(val page: Int, val color: Int, val width: Float,
    val highlighter: Boolean, val points: List<DocumentInkPoint>) {
    init { require(page in 0..8191 && width.isFinite() && width in .0005f..0.05f && points.size in 1..4096) }
```

构造时校验零基页号。输入上限应在创建预览对象前同样生效，历史格式保持不变。

#### F90-04 · DocumentInkStrokeDraftBuffer.liveStrokeForDraw

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt:56-59`

```kotlin
    fun liveStrokeForDraw(): DocumentInkStroke? {
        if (!active || mutablePoints.isEmpty()) return null
        return DocumentInkStroke(page, color, width, highlighter, mutablePoints)
    }
```

只要有进行中的点就能尝试构造笔画，无需等保存入口。测试必须覆盖首次绘制。

#### F90-05 · eraseInkStroke 的采样集合

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1450-1453`

```kotlin
    fun eraseInkStroke(page: Int, points: List<DocumentInkPoint>) {
        if (!inkState.ready || !inkPreferences.enabled) return
        val remaining = inkState.strokes.filterNot { stroke -> points.any { documentInkHits(stroke, page, it) } }
        if (remaining != inkState.strokes) changeInk(remaining)
```

任一橡皮点命中就移除整笔。两个采样点之间穿过笔画的情况没有参与这里的判断。

#### F90-05 · documentInkHits 的半径判定

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:54-57`

```kotlin
internal fun documentInkHits(stroke: DocumentInkStroke, page: Int, point: DocumentInkPoint, radius: Float = .025f): Boolean {
    if (stroke.page != page) return false
    if (stroke.points.size == 1) return hypot(stroke.points[0].x - point.x, stroke.points[0].y - point.y) <= radius
    return stroke.points.zipWithNext().any { (a, b) ->
```

同页限制已存在。单点采用归一平面距离，需与线段及实际笔宽在同一纸面尺度下比对。

#### F90-06 · PlainTextPrintAdapter.onWrite 的筛页

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:296-301`

```kotlin
                if (!containsPage(pages, pageIndex)) continue
                val page = pdf.startPage(pageIndex)
                val canvas = page.canvas
                canvas.drawColor(Color.WHITE)
                val startLine = pageIndex * linesPerPage
                val endLine = min(wrappedLines.size, startLine + linesPerPage)
```

筛选发生在启动页面之前。请求子区间时实际内容可以只含一页。

#### F90-06 · PlainTextPrintAdapter.onWrite 的回执

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:307-310`

```kotlin
                pdf.finishPage(page)
            }
            FileOutputStream(destination.fileDescriptor).use { pdf.writeTo(it) }
            callback.onWriteFinished(arrayOf(PageRange.ALL_PAGES))
```

写入成功后始终报告全件。应逐页核对完成集合和返回区间。

#### F90-06 · OfficeEnginePrintAdapter.onWrite 的空集

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:210-214`

```kotlin
                pdf.finishPage(page)
                written += PageRange(index, index)
            }
            FileOutputStream(destination.fileDescriptor).use { pdf.writeTo(it) }
            callback.onWriteFinished(if (written.isEmpty()) arrayOf(PageRange.ALL_PAGES) else written.toTypedArray())
```

有页时已收集真实索引。无页不应经过全件成功分支，需在写流前判定。

#### F90-07 · launchDocumentPrint 的文本拼接

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:52-55`

```kotlin
            val text = if (document.hasTextBuffer) document.text
            else document.content.sections.joinToString("\n\n") { it.readText() }
            require(text.isNotBlank()) { "当前文档没有可打印的正文内容" }
            PlainTextPrintAdapter(context.applicationContext, text, jobName)
```

是否驻留编辑缓冲决定是否额外加入换行。测试要在分页前比较输入串。

#### F90-07 · DocumentNovelWriter.append 的物理切点

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStorage.kt:41-43`

```kotlin
        // 尽量在段尾分片，超长无换行段落也有界，代理对绝不拆开。
        if ((pending.length >= 8000 && value == '\n') || (pending.length >= 12000 && !value.isHighSurrogate()))
            flush(continuesParagraph = value != '\n' && value != '\r')
```

达到分片上限时可以处于段落中间。打印消费端须保留字符连续性。

#### F90-08 · preparePageOutput 的候选路径

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1608-1613`

```kotlin
                    require((directory.listFiles()?.size ?: 0) < 20) { "批注私有输出已达 20 份，请先检查并清理已保留输出" }
                    File(directory, "${UUID.randomUUID()}.${if (imagePage == null) "pdf" else "png"}").also { check(it.createNewFile()) }
                }
                candidate = file
                if (imagePage == null) writeDocumentInkPdf(file, current, ink, engine)
                else writeDocumentPagePng(file, current, ink, engine, imagePage)
```

最终扩展名文件先创建，再开始写内容。进程中断可能绕过正常清理，候选不能直接进入可交付列表。

#### F90-08 · prepareRetainedPageOutput 的重新签票

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1574-1578`

```kotlin
                val ticket = withContext(ioDispatcher) {
                    val file = pageOutputFile(name)
                    require(file.length() in 1..(128L * 1024 * 1024))
                    DocumentInkPdfTicket(current.id, file, file.length(), documentInkFileHash(file), preserveOnCancel = true)
                }
```

摘要在重新选择时计算。能证明后续传输是否一致，不能证明此前的生成过程已完整结束。

#### F90-09 · deliverInkPdf 的回读和清理

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1666-1669`

```kotlin
                    val hash = digest.digest().joinToString("") { "%02x".format(it) }
                    check(count == ticket.bytes && hash == ticket.sha256) { "目标回读摘要不一致" }
                    check(ticket.file.delete() || !ticket.file.exists()) { "已导出，但私有输出清理失败" }
                }
```

目标长度和摘要先核实，随后才删除私有文件。删除失败不能抹掉已经确认的目标结果。

#### F90-09 · deliverInkPdf 的失败归类

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1676-1679`

```kotlin
            catch (failure: Exception) {
                error = if (opened) "批注导出结果待确认，请检查所选文件；私有副本已保留，未自动重试。"
                    else failure.message ?: "批注导出未开始"
            } finally { busy = false }
```

进入写入窗口后的异常共用未确认提示。验收需把目标未知和本地残留分开。

#### F90-10 · DocumentOfficeReader 的下一采样点

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt:1271-1276`

```kotlin
                                if (drawing) {
                                    val next = latestInkPoint(change.position)
                                    val draft = inkDraft
                                    if (next != null && draft != null && next.first == draft.page && draft.points.size < 4096 && next.second != draft.points.last())
                                        inkDraft = draft.copy(points = draft.points + next.second)
                                    change.consume()
```

无效坐标不追加，也没有结束这段草稿。再次进入同页时须防止把两个不相邻的有效采样直接相连。

#### F90-10 · drawDocumentInk 的路径连接

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:78-82`

```kotlin
            val path = Path().apply {
                moveTo(left + first.x * width, top + first.y * height)
                stroke.points.drop(1).forEach { lineTo(left + it.x * width, top + it.y * height) }
            }
            canvas.drawPath(path, paint)
```

所有后续点用连续直线连接。只裁掉纸框外的像素不能去掉错误的页内连线。
