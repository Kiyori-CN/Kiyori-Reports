---
id: "59"
wave: 11
title: "漫画翻译图层、坐标变换与模型可用性"
category: "阅读器内容与会话一致性"
scope: ["libraries/reader/app/build.gradle.kts", "libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/", "libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/", "libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/", "libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/", "libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/engine/", "libraries/reader/app/src/comic/java/io/legado/app/di/MangaEngineModule.kt", "libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/", "libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/", "libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/", "libraries/reader/app/src/test/java/io/legado/app/feature/manga/translation/", "libraries/reader/app/src/testComic/java/io/legado/app/data/repository/manga/translation/", "libraries/reader/app/src/androidTest/", "libraries/reader/app/src/androidTestComic/", "docs/doc-src/contracts/legado_md3_reading.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-blueprint-a-subprocesses-fusion"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 2
verification_pending_items: 9
---

# 59 漫画翻译图层、坐标变换与模型可用性

优先修复两种会让用户看到旧译图的情况。第一种是切换气泡来源后点重新排版，检测器已执行，合成器却可能原样返回旧遮罩。第二种是在全局设置清除译图后返回漫画，原窗口仍记着已检查的页和已删除的路径。两者都需要检查最终显示与保存结果，仅统计调用次数不足以验收。

[链路](#path59) · [发现](#find59) · [分工](#work59) · [验证](#verify59) · [逐条源码](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

- 两库 main 与 YAML 的提交一致。按两库 AGENTS、产品 CONTEXT 及 `docs/doc-src/contracts/legado_md3_reading.md:14-21,100-112,175-176`、`docs/TODO/legado_md3_reading/index.md:155-167,276,382-386` 核固定 appComic 输入、进程隔离与离线验收。同一 APK 的阅读进程持有识别、排版和设置，宿主只交接入口。历史依赖图、原版构建记录不能证明当前现场推理可用。
- 用 `git ls-files libraries/reader/app/src` 取各源集下 `java/io/legado/app/` 后紧接 `data/repository/manga/translation/`、`data/repository/manga/engine/` 或 `feature/manga/translation/` 的直属 Kotlin 文件，按源集和目录分桶。以 UTF-8 物理行、`rg -N --no-filename '@Test\b'` 命中行计数。对所有桶检索入口、声明、读写、异常、取消和测试断言，逐段深读下文链路。额外追读构建、DI、领域模型、设置、原图解码、读屏路由与资源，不计入分母。没有逐像素运行、模型加载、签包、联网或设备验收，未穷举字形、语言与服务端响应。禁止把代码数量当调用量或缺陷率。
- 查正式目录与历史问题索引，对工作区三批 Wave 0、施工图 A–E 和本轮 01–50 复搜 `MangaTranslation`、`UnavailableManga`、`repository/manga`、`漫画` 与 reader。正式批次 20261226-wave0-deadcode-arch-docs 对应 `work/20261226-wave0-arch-deadcode-docs/plan.md:350-351,2005-2006,2107` 已把 K016/K017 归入来源保留，并列出仓库及测试大文件。A 图 `work/20261226-blueprint-a-subprocesses/blueprint.md:179,805` 管启动与漫画设置面板，B–E 未见本管线主单。保留不可用类、文件和来源记录，未把行数或低引用量另定问题。
- 对照 [46 归并表](46_synthesis_dedup_and_conflict_resolution.md)、[48 红线](48_synthesis_redlines_and_compatibility_audit.md) 和 [50 文件归属](50_synthesis_execution_work_orders.md)。02 的 R10/F02-06/G015 管 Main 调度器复原，F02-02/G011/W003 管选测映射，W090 继续负责分池和测试身份，W074 保留原交互工单。18 已列解码点，F18-08/G142/W057 管文件 OCR。F24-04/G188/W031 管 ACache，F25-07/G198 管派生客户端。26 已列 comic 资产和 F26-06/G204 装配面，F38-02/G297 保留阅读来源。以上均不再计分。50 的文件表未命中本篇拟写的翻译文件。[58 的 58-D、58-E](58_reader_manga_session.md) 分别承接 VM 和视口集成，58 独占 `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt`、翻页和路由接线，本篇只读投影，不接管原图预算或阅读位置。

<a id="path59"></a>

## 2. 现状量化画像与热点分布

| 源集和模块 | 文件 | 行 | 测试标注命中行 | 核查热点 |
| --- | ---: | ---: | ---: | --- |
| main 数据翻译 | 43 | 6497 | 0 | MangaTranslationRepository 1217 行，MangaBubbleMaskAnalyzer 928 行，MangaPageComposer 465 行 |
| main 引擎 | 2 | 150 | 0 | 产品能力、运行故障与缺失模型 |
| main 翻译界面 | 14 | 2215 | 0 | MangaTranslationOptions 505 行，MangaTranslationViewModel 417 行 |
| comic 翻译与引擎 | 10 + 1 | 1468 + 89 | 0 | Paddle 四边形、ML Kit、三类权重与本地修复 |
| test 数据翻译、引擎、界面 | 24 + 1 + 4 | 4419 + 67 + 1225 | 255 + 4 + 64 | 含仓库、切换、失败和旧锚点用例 |
| testComic 翻译 | 8 | 558 | 33 | 识别裁片、模型生命周期与遮罩 |
| androidTest、androidTestComic 翻译 | 5 + 5 | 437 + 807 | 11 + 7 | 只看夹具入口，设备和外部输入另验 |

生产 70 文件、10419 行。JVM 测试 37 文件、6269 行、356 个标注命中行。设备测试 10 文件、1244 行、18 个标注命中行。总计 117 文件、17932 行。测试标注包含需要特定输入的用例，不等于已发现或已通过的测试。

**真实装配与保留面**

| 层次 | 可复核入口 | 真实行为和反证 |
| --- | --- | --- |
| 产品 | `libraries/reader/app/build.gradle.kts:46,66-72,307-312`、`libraries/reader/app/src/main/java/io/legado/app/App.kt:117-117`、`libraries/reader/app/src/comic/java/io/legado/app/di/MangaEngineModule.kt:16-25`、`libraries/reader/app/src/main/java/io/legado/app/di/appModule.kt:426-434` | 产物常量 true，comic 代码、资产及两组补充测试并入主源集和测试源集。Koin 注册三种模型库与 LocalMangaEngine，单一翻译网关注入图编、云识别及其配置身份。ONNX 与四种 ML Kit 依赖有声明，未实测 ABI 加载。 |
| 可用性 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaLocalCapabilities.kt:6-10`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/MangaLocalEngine.kt:26-26,46-87`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/UnavailableMangaModelGateways.kt:23-61`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:199-218` | UI 投影构建能力，实装引擎继承 available=true。无引擎实现的 refresh 无操作，OCR 和修复状态为空，气泡状态 MISSING，下载删除或必需推理显式失败，分带辅助返回 null。旧 AUTO 先归 DEVICE。缺引擎时才有关闭设备气泡、内置擦字、旧 LOCAL 转 AI 并关自动的兼容路径。当前构建未绑定此路径，不能据它推定缺某个权重会改走云端。 |
| 模型文件 | `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaOcrModelRepository.kt:49-72,84-125,130-146`、`libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaInpaintModelRepository.kt:64-121`、`libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaVisionModelRepository.kt:49-69,94-102,147-169` | OCR 集逐文件校验，修复权重 refresh 强制重验，安装经临时文件、校验与原子移动，使用和删除受锁约束。气泡检测从私有目录或内置 `libraries/reader/app/src/comic/assets/manga-vision/detector-v4-s_int8.onnx` 取得 11120765 字节规格，已验证文件再次使用时只复查存在性与长度。URL 为空，未见生产界面调用 vision 下载或删除，显式下载入口不能当作自动恢复。缓存状态 READY 不保证推理成功。 |
| 入口 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderRouteScreen.kt:79-105,284-303,324-327`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:2241-2245,2293-2293`、`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationSheet.kt:72-95`、`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationContract.kt:62-63` | 原始 URL、源修订和章节进入 Bind，顶层且至少 STARTED 才激活，显示译图只替换派生文件。章内所有 key 已有图片才传 force=true，部分完成时也会遍历全章并尝试命中缓存。 |
| 工作调度 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt:232-278,302-332,346-409`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:185-187,436-447,1145-1171` | 单书覆盖优先，否则采用全局自动默认值。已加载页可跨章排队，未完成原图不由自动队列主动翻译。错误页和权限阻断有记忆。换书、当前运行源修订变化、失活或取消递增代际。工作锁串行翻译和清理，本地源复制到临时文件，线上源取阅读租约，按原字节摘要认页。 |

**识别到成图的坐标账**

1. `libraries/reader/app/src/main/java/io/legado/app/domain/reader/MangaRegionDecoder.kt:24-50` 以显示帧表示区域，EXIF 5–8 交换宽高，四角逆映射后取原始外接矩形。例如原图 1200×800，方向 6，显示框 [11,51)×[101,181) 对应原图 [101,181)×[749,789)。`libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaAndroidRegionDecoder.kt:106-131,144-154` 对全分辨率奇数原点先向下偶对齐，再裁回请求范围并旋转。采样预览不走这段全分辨率校正，不能从公式推断所有编码器的逐像素一致性。
2. `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaTranslation.kt:288-330`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt:19-35,49-90,119-130` 将分析与输出分带。长短边比不超过 3 时分析整页，长条按空白与文字保护区选缝，重叠 256–1024 像素。辅助 locate 只在支持语言时尝试 ML Kit，异常与真正 OCR 路径分开，见 `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/engine/LocalMangaEngine.kt:49-88`。以框中心 `top + (y1+y2) × (bottom-top) / 2000` 落在左闭右开核心区分配所有权。输出按核心行写入，不重复写重叠行。
3. `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaOcrPreprocessor.kt:16-40` 保持归一化基准。`libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaLocalTextDetector.kt:22-63` 的四种识别器等原生任务返回后查取消，再归一文字块与行框。`libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaPaddleOcr.kt:35-99` 分轴还原概率图，按支持轮廓与邻居生成识别裁片。`libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaOcrCropPlan.kt:9-20` 和 `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaOcrCropSampler.kt:41-64,105-139` 将高 48 的目标裁片反投到全图四角，量化后减局部原点，识别框扩边不写入原始锚点。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt:58-94,109-113` 与 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrProtocol.kt:60-123` 按上传尺寸归一化，Paddle 校验单页和文字多边形等长。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:916-945` 分组后筛归属，空页不发翻译，内部边缘截断则失败。
4. AI 路径以 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:832-906,1034-1075` 为准。模型相同的合并请求与不同模型的识别、文本、布局三段分开，编号图是一张附加图。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiAnchors.kt:132-161,183-191` 只为自由区域换算像素，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiFrames.kt:12-18` 拒绝显式错帧，未携帧的旧响应仍兼容。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiCrops.kt:40-66,100-109` 的原图裁片在此用于量字，高度按裁片原高除以采样高、再除以带高归一，不代表逐框另发云识别。已有 AI 排版或字体测量会跳过。`libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaSettingsRelevance.kt:88-108,133-154` 使用 Pipeline 推导设置相关性，运行选择仍在仓库 models、engine 与 composition 分支。
5. `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaContainerGeometry.kt:25-42,81-111,140-182` 负责归组、容器采信、相邻区分割与覆盖率检查。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt:132-168` 用带偏移还原全页框，再减裁片左上角。字号乘带高除以裁片高，越界四边形仅在本次渲染舍弃。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:649-725,737-766` 的 SMART 支持共享背景或模型修复，PATCH 直接覆盖或先处理共享背景，AI_REPAIR 只用擦除框后本地绘字，AI_REGION 再导入布局区域。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaInpaintPixels.kt:22-50` 与 `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaLocalInpainter.kt:68-117` 对 512 方图补边、反裁和回采样，最终按原掩模合成并保留源 alpha。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt:172-180` 使未变像素透明。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:778-821` 的 AI_PAGE 按带裁剪缩放整幅编辑图，不生成文字锚点，其余路径按位置贴透明差分。
6. `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:330-403,424-432,486-542,992-1013` 区分按源图找最后发布、按配置翻译、按存档重排三件事。分析含源语、目标语、术语修订和模型因素。`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaGoogleTranslator.kt:21-45` 按版本、目标语和原文复用同书纯文字，去重且最多三路，不接 AI 术语或上下文，force 也未传到这个字符串缓存。重排只用 SMART/PATCH 与既有译文，不追随新目标语言。`libraries/reader/app/src/main/res/values-zh-rCN/manga_translation.xml:21-29` 与 `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepositoryTest.kt:696-706,858-873` 支持保留已发布图片和离线重排，不能把改设置仍显示旧图一概判错。

## 3. 制度性与根因诊断

**同一张图有三种身份。** 读者找最后一次成功的图片，只要求同书同原图。重排保留文字，需要验证当前几何、布局、来源和原图尺寸。新翻译还要绑定解析出的提供者、语言、术语修订与本次识别结果。F59-01、02、03 的错误分别发生在准备几何、短路复用和请求期间。若统一强制失效会丢失离线查看和已付费分析。

**结果的作用域不同。** 译图存储由单例仓库持有，阅读窗口、全局窗口各持自己的检查表，原字节相同的多个页面 key 又会共享发布指针。清理不能只撤销发起窗口的一条映射。工作取消令牌也没有覆盖词表的独立写入。F59-04 至 06 分别处理失效传播、旧草稿和中途提交。

**能力和几何都要核输出。** `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepositoryTest.kt:1068-1082` 切来源后只断言检测次数和未重付识别，无法证明新几何写回。该文件 131-133、492-501、1195-1210 行还显示相同故障夹具在不同路径有不同期望。F59-07 保留原 AI 可选提示行为并澄清故障类型，F59-08 用真实像素边界检查区域重绘。

<a id="find59"></a>

## 4. 发现清单（Findings）

| 编号 | 等级 | 产品仓位置与符号 | 触发和影响 | 根因与已有保护的边界 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F59-01 | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:506-520` recompose，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiCrops.kt:54-59,109-109`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPageComposer.kt:54-70` prepare | 当前第 13 版非 AI 排版锚点从 DEVICE 换 OFF 或从 OFF 换 DEVICE 后重排，旧 bubbleShape、layoutBox 和来源可继续保存。 | 外层识别来源变更但量字 copy 保留版本。内层仅凭版本提前返回。全 AI 排版走更早的分支，也要检查无新形状时是否保留旧值。 | 中 | 保留原文、译文、坐标、离线能力 |
| F59-02 | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:347-368,445-452,573-581,677-682,931-945` analysisKey、renderKey、prepareOverlays | LOCAL/CLOUD 同源页切气泡来源，部分已译章节执行普通翻译，可在新几何前返回旧 PNG。没有整图但有旧贴图时，同边界也可能复用旧字形。 | 只有 AI 识别将来源入分析键，最终键未补该维度。几何文件虽分来源，原始 OCR 分组已消费容器，贴图也未核计划内容。 | 高 | 不删除旧发布，不自动重发付费分析 |
| F59-03 | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:283-298,327-332,351-351,472-479,964-969` engine，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt:56-59` | FOLLOW_SETTINGS 分段执行时切全局提供者，或计算云识别身份后更新配置，后续请求可能换路径，旧键可留有新配置生成的分段。 | 引擎多次取 live provider，云身份与实际配置分读。最终检查重用旧 models，持续变更即使拒绝整页也晚于分段写入，来回切换更难识别。 | 高 | 不改端点、代理或凭据存储，不静默切服务 |
| F59-04 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:716-723`，`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationGlobalSettingsContent.kt:24-41`，`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt:155-179,302-325`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:1105-1137` | 从已译漫画进入全局清除，再返回仍保留的书页 VM，可继续引用已删文件。同一原图映射两个 key 时清一页也可能留另一条。 | 只清发起者的映射，重绑遇已检查页会跳过。删除返回值也未逐项核实。进程重建后重查可避开内存残留。 | 高 | 不删设置、词表、源图和其他模型 |
| F59-05 | P1 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt:96-100,136-149`，`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaGlossarySheet.kt:41-53,101-108`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:276-280,1096-1102` | 打开词表后自动学到新词，再从旧草稿编辑一项，遗漏的新词会被登记为人工删除。已有 500 项时，若建议词既重复首个旧键又含新键，旧键可能被挤掉。 | 草稿按整表替换，异步读取只比书名。Map 加法重写旧值不移动重复键，takeLast 按迭代位置裁切，值优先不足以保护旧项。 | 中 | 尊重人工修改和明确删除 |
| F59-06 | P1 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:585-609,612-625,472-480,1096-1102` mergeTerms，`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt:378-409` | 长条首带完成、次带失败或取消，旧发布仍在，新术语却已持久化并影响后文。配置改变使整页最终检查拒绝时也可能发生。 | generation 保护 UI，ensureActive 保护部分步骤。术语按带写入 book.json，早于整页提交且没有绑定本页起始的人工词表修订。 | 高 | 不丢旧术语和成功分段，不补发请求 |
| F59-07 | P2 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/MangaLocalEngine.kt:46-62`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:90-108,835-839`，`libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/engine/LocalMangaEngine.kt:33-46` | DEVICE 作为 AI 可选锚点时，已装运行库执行失败与缺少能力均可表现为空锚点，排障无法区分。 | 具体故障继承 IllegalStateException，外层泛捕获覆盖内层分类。纯 OCR 分支会抛出，AI 现有测试明确允许无提示图继续，故仅认定诊断与契约缺口。 | 低 | 不扩大回退，不改现有推理选择 |
| F59-08 | P2 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPageComposer.kt:14-29`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt:126-130`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:649-653,705-713` | AI_REGION 的布局左边界映射为 10.6 像素时，碰撞检查从 11 开始，实际剪裁从 10 开始。若外侧编辑像素已变，可能多贴一列。 | 布局检查采用四边就近取整，绘制把布局和擦除合并为同一列表，统一调用左上截断的 pageRect。实际可见性取决于差分内容。 | 低 | 不收窄源字擦除，不改坐标协议 |

<a id="work59"></a>

## 5. 分阶段打磨与重构方案

所有改动均为候选。按文件唯一归属串行合入。下表同一工单跨阶段补齐自己的文件，其他工单只提交输入、断言与接口要求。集成前复查 50 和 58 文件锁，冲突时给原主单追加验收并由其合并。

| 工单及唯一负责人 | 文件清单 | 交付对应 |
| --- | --- | --- |
| 59-A 翻译仓库维护者 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/gateway/MangaTranslationGateway.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepositoryTest.kt` | F59-01 至 08 涉及仓库的调用、缓存、提交、清理和集成断言，V59-01 至 08 |
| 59-B 几何与排版维护者 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPageComposer.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationImagesTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaPageComposerTest.kt` | F59-01、02、08 的准备、投影与像素断言，V59-01、02、08 |
| 59-C 识别适配维护者 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt`、`libraries/reader/app/src/main/java/io/legado/app/di/appModule.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrTest.kt` | F59-03 的同一配置取值与注入，V59-03。仅碰翻译注册段。若启动主单取得 appModule 先由该主单集成该段，禁止双写 |
| 59-D 翻译界面维护者 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaGlossarySheet.kt`、`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationContract.kt`、`libraries/reader/app/src/test/java/io/legado/app/feature/manga/translation/MangaTranslationViewModelTest.kt` | F59-04、05、06 的失效接收、草稿提交与任务终态，V59-04 至 06。R10 的调度器复原若同时实施，归同一测试文件负责人 |
| 59-E 引擎契约维护者 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/MangaLocalEngine.kt`、`libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/engine/UnavailableMangaLocalEngineTest.kt` | F59-07 的分类说明与缺失能力反例，V59-07、09。不改运行库绑定与上游来源清单 |

**阶段一，先固定快照与可重复反例。** 59-A 在既有仓库夹具设置分带、分析、编码及提交四处受控暂停点，记录匿名页序号、调用数、结果版本和遮罩差异。59-B 先写方向和像素边界反例。59-C 用同一云配置读取结果生成公开身份与检测闭包，沿用 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrConfigRepository.kt:30-43,46-63` 的唯一存储，闭包只活在当前任务。身份只含 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrProtocol.kt:20-21` 现有公开字段。59-A 在入锁后一次解析 `effectiveSettings.copy(textEngine = resolvedEngine(provider))`，模型、键、调用均用同一份值。发请求前和发布前核对当前选择与快照，变化则留旧图并显式停止。来回切换也不能让一次任务向第二种服务发包。任何凭据不得放入键、日志或持久快照。59-E 先保留现有分支的正反例。

**阶段二，收紧几何复用和发布。**

- 59-B 将可复用条件改为版本、来源和所需几何输入一致。来源改变时从现存识别锚点恢复基础框，清除派生形状，分开处理本地布局与 AI 原作布局。OFF 不携带旧容器，OUTLINE 只用像素。证据不足以还原旧布局时明确说明不能安全重排并保留旧发布。59-A 在解码前复用 `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:556-558` 的连续带验证检查已存 chunks，维持 `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaTranslation.kt:209-252` 的 ID、遮罩和框约束。59-B 将 AI_REGION 布局裁剪委托 pageLayoutRect，59-A 仅将 eraseBoxes 交给 pageRect。
- 59-A 分离已发布读取、分析复用和成图复用。给非整页成图比较加来源与几何版本，贴图再比有序成员、计划摘要和裁片范围。普通重排仍保留已译分组，明确翻译时若新分组导致原文或 ID 改变，不能把旧译文强配给新组。历史无来源的 PNG 仍可按最后发布查看，缺乏复用证据时不自动改发付费请求。AI_PAGE 不加无效气泡条件。F59-07 在 AI 锚点入口区分缺失、确定运行失败与取消，保留既有无锚点视觉路径和 OCR 失败路径，仅给已允许继续的运行失败记脱敏分类。不得扩大已有捕获范围。
- 59-A 在页内维护暂存词条供下一带上下文使用，原始成功分析可按已验证身份复用。最终在 storage 临界区内复核任务有效、人工词表修订、配置与来源，提交发布指针后才并入新词，不能嵌套重入同一 Mutex。复用既有发布 chunks 中的 terms 作为同次提交核对材料，提交后词表落盘异常须明确报告部分完成，不伪称跨文件原子写。已有词优先占满 500 项，再追加未屏蔽的新键，绝不按合并后的尾部切片决定保留项。

**阶段三，闭合跨窗口失效和用户编辑。** 59-A 在单例网关暴露可重读的清理修订，按全局、书或同书源摘要失效，文件删除逐项核对。旧缓存采纳写回在锁内再查 cleared 和提交修订。59-D 消费失效后同时撤 images、checkedPages 与在途旧查询，重新激活先对账，只撤受影响的页，清理本身不触发付费翻译。59-D 用 `原键、基线值、目标值、草稿代际` 表达单项增改删，排队等待上次确认，59-A 在最新 BookState 上合并。删除名单只接收实际删除的键，同键已被改写时显式报冲突，异步读回不覆盖本地新编辑。保持整表历史读法和手工设置入口。58 只验证原路由在失效后能重新取原图，59 不持有接线文件。

**回滚。** 按 D 接收端、A 发布和缓存、B/C/E 适配契约的依赖逆序整组撤回，接口及调用者同步还原。保持历史 book.json、settings.json、原锚点与最后成功指针可读。在副本上对比回滚前后原图、词表和屏蔽名单，不回写自动推断历史，不恢复已明确删除的图片，不删除模型、不重放网络请求。新派生成果与旧键隔离，出现误复用先撤新命中逻辑，再核副本，保留已付费原始结果。

## 6. 兼容性、风险与红线核对表

| 核对面 | 保持条件 | 阻断或退回信号 |
| --- | --- | --- |
| 身份与来源 | 自有 0.1.0/1，库 0.1.0，应用 ID、Gradle namespace、io.legado.app、历史路由、AIDL/JNI、脚本协议及离线许可保持。保留来源锁、README 双语和历史证据。 | 引入 app 反依赖、替换固定 comic、删不可用类或改用其他推理库 |
| 唯一状态 | 书与全局设置、词表和发布归翻译仓库。云凭据仍归原加密存储，权重目录 noBackup，下载和使用服从原锁。 | 新主库、新凭据副本、未授权端点、串书或数据明文进入诊断 |
| 存量数据 | 保留源摘要、旧 PNG、latest、published.json、metadata、cleared、兼容枚举与备份语义。ObjectBox 版本、UID 和备份冻结，Room 不迁移。 | 旧文档需重新翻译才能查看、无法回读的全量改写、把损坏缓存当未翻译并自动付费 |
| 进程与旧单 | R48-01 至 R48-10 按适用范围逐项复核。Nightmare 原执行器与命名空间、独立 webtoapp:shell、WebToApp 上游和锁只读，terminal 仅父仓引用。 | 修改模板、生成物或上游实现。忽略的本机输入缺失只标待验 |
| 操作范围 | 保持手工强制重译、仅重排、单页与全局清除的差别。模型管理任务可独立于换书继续。 | 将取消等同撤销已发服务调用、自动下载、静默换引擎或把模型存在当成功 |

## 7. 防退化制度与自动化守卫设计

- 将同一合成页在分析前、贴图前、发布后及重启后分别采样。对照结构化字段 `sourceHash、coreTop、coreBottom、geometrySource、region id、mask runs、layoutBox`，仅用合成样本。以非白非黑邻域和透明边界检查掩模外像素，目标是原图不变区域逐像素相等。允许抗锯齿的字形内部单独比较，不能用整图相似度淹没一列越界。
- 假网关分别累计识别、纯文本和图编调用，定点暂停后改提供者、改术语、取消和清除。条件不成立的请求计数须为零。保证失败后原发布可读、修订无倒退、缓存不可读不会自动回到付费路径。明确区分可选提示缺失、已装库失败、无文字和用户取消。
- 复用既有测试类新增断言，尚未创建的场景在下表标注“拟增”。由 59-A 汇入阅读模块测试任务，按 XML 中类名、案例、跳过数、失败数和夹具身份签收，过滤后零例或被跳过一律未验。不得为使守卫通过解除现有分池隔离、弱化坐标检查，或改生产配置。

<a id="verify59"></a>

## 8. 后续实测与 `verification_pending` 清单

当前只读，以下命令均未执行。共同前提是另获验证授权，在产品仓根、与基线兼容的受信 JDK、Android SDK 和完整依赖环境逐项串行运行。所有样本均用合成图、匿名本地副本和假服务。V59-09 另需授权设备与可用 AndroidJUnit4 测试宿主。

| 编号 | 状态 | 对应、附加前提与建议命令 | 样本、通过与失败标准 |
| --- | --- | --- | --- |
| V59-01 | verification_pending | F59-01，59-A/B。拟增当前版和旧版快照对比。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationRepositoryTest" --tests "*MangaPageComposerTest" --no-daemon` | 13 版 OFF→DEVICE→OFF、DEVICE→OUTLINE 和旧版无来源，分别使用 OCR 与 AI 已排版页。重新读取 chunks，来源一致、旧遮罩消失、新证据保留且译文和请求数不变才通过。仅检测次数增加或旧遮罩残留即失败。 |
| V59-02 | verification_pending | F59-02，59-A/B。拟增部分章节与同框不同字形。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationRepositoryTest" --tests "*MangaGoogleTranslatorTest" --no-daemon` | 两页只译一页，LOCAL/CLOUD 改来源、删测试副本的成图只留贴图、再换目标语。正确命中新布局和译文，纯重排零在线请求，同目标重复文字去重，AI_PAGE 只改气泡来源复用才通过。旧贴图混入、跨目标语命中或擅自重发即失败。 |
| V59-03 | verification_pending | F59-03，59-A/C。拟增可暂停的假配置读取器。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationRepositoryTest" --tests "*MangaCloudOcrTest" --no-daemon` | 三带图处于 FOLLOW_SETTINGS，第一带后切 AI→Google→AI；另在云身份读取后替换准确度或服务配置。一个任务仅使用原快照或显式停止，任何新旧服务混用、错键复用或暴露原始配置均失败。 |
| V59-04 | verification_pending | F59-04，59-A/D。拟增共享仓库双 VM、删失败和滞后采纳。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationViewModelTest" --tests "*MangaTranslationRepositoryTest" --no-daemon` | 书 A 两 key 同源、书 B 同名不同源。单页清除应只撤 A 同摘要，接着从全局窗口清除，旧查询晚返后两书均不再引用被删文件，设置词表仍在。残图、误清他书、假成功或清理触发新请求均失败。 |
| V59-05 | verification_pending | F59-05，59-A/D。拟增顺序确定的 500 项词表和两次延迟保存。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationViewModelTest" --tests "*MangaTranslationRepositoryTest" --no-daemon` | 已有 k1 至 k500，建议顺序为 k1 与 k501。应保留 500 个旧键和值。另用未满表，在打开与确认间自动新增，再修改其他项。误删自动项、误加屏蔽、旧读覆盖新草稿即失败，显式删除不得重学。 |
| V59-06 | verification_pending | F59-06，59-A/D。拟增分带暂停与发布阶段注入。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationRepositoryTest" --tests "*MangaTranslationViewModelTest" --no-daemon` | 第一带给合成新词，第二带分别取消、失败、改词表和成功。成功时第二带获得上下文且落盘一次，提交前终止时原发布与人工词表不变。首次失败后重开可见新词、旧回调改进度或重复提交均失败。 |
| V59-07 | verification_pending | F59-07，59-A/E。已有缺失引擎和检测失败用例，拟增故障类别断言。`.\gradlew.bat :reader:testDebugUnitTest --tests "*UnavailableMangaLocalEngineTest" --tests "*MangaTranslationRepositoryTest" --tests "*MangaVisionModelRepositoryTest" --no-daemon` | 缺失、真实运行失败、取消、正常空页各跑 AI 可选锚点及 OCR 分支。仅原先允许的无锚路径继续，缺失与故障可区分，取消不发新请求，必需模型缺失不改旧发布。混类、静默改服务或假装空白成功即失败。 |
| V59-08 | verification_pending | F59-08，59-A/B。拟增坐标组合和异色边界。`.\gradlew.bat :reader:testDebugUnitTest --tests "*MangaTranslationImagesTest" --tests "*MangaOcrCropTest" --tests "*MangaInpaintPixelsTest" --tests "*MangaTranslationRepositoryTest" --no-daemon` | 方向 1–8，奇数原点、竖排倾斜四边形、跨输出带文字、左缘 10.6 像素，擦字框避开该列。AI_REGION 从 11 起贴，10 保持原样，核心区每行一次，遮罩外原像素不变。错列、重行或把裁片扩边写回锚点均失败。 |
| V59-09 | verification_pending | F59-07，59-E。保留内置权重、断网、授权设备与测试 Runner 先确认，使用已有 `libraries/reader/app/src/androidTestComic/java/io/legado/app/feature/manga/translation/MangaVisionInstrumentedTest.kt:24-55`。`.\gradlew.bat :reader:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=io.legado.app.feature.manga.translation.MangaVisionInstrumentedTest --no-daemon` | 冷热两次 CPU 检测合成双气泡图，核对实际执行的类、权重取得和返回结果，断网完成且原断言通过才通过。加载失败、错变体或未运行不得销账。仅证明此检测器，不外推 Paddle、修复或云端可用性。 |

### 可核验源码摘录

#### F59-01 · recompose · outdated

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:508-509`

```kotlin
                            val outdated = chunk.plan.localGeometryVersion < MangaPageComposer.GEOMETRY_VERSION ||
                                chunk.plan.geometrySource != settings.bubbleSource.name
```

来源改变即应重算，即使版本已是当前值。验收读取最终存档中的来源和遮罩。

#### F59-01 · MangaPageComposer.prepare · GEOMETRY_VERSION

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPageComposer.kt:68-70`

```kotlin
        if (plan.localGeometryVersion >= GEOMETRY_VERSION) return plan
        // Re-estimate old baselines from the original pixels, including caches inflated in previews.
        val unmeasured = plan.copy(regions = plan.regions.map { it.copy(sourceFontSize = it.fontMeasurement?.glyphHeight, bubbleShape = null) })
```

普通文字分支在清理旧形状之前仅按版本返回。全 AI 排版先进入另一条分支，不由这个早退直接证明。

#### F59-02 · renderKey

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:365-368`

```kotlin
    private fun renderKey(analysis: String, state: BookState, models: Models, version: Int = RENDER_VERSION): String = hash(
        "render-v$version|$analysis|${state.settings.composition}|${if (state.settings.composition in setOf(MangaComposition.SMART, MangaComposition.PATCH, MangaComposition.AI_REPAIR)) state.settings.fontScale else 1f}|${state.settings.imageEditPath}|${state.settings.geometryDiagnostics}|${fingerprint(models.image)}" +
            if (state.settings.composition == MangaComposition.SMART && state.settings.inpaintEngine.downloadable) "|${state.settings.inpaintEngine.cacheIdentity}" else ""
    )
```

LOCAL 和 CLOUD 的分析键不区分气泡来源，这里也没有补上。检查普通翻译命中整图和只命中贴图两种情形。

#### F59-02 · analyzeOcr · regroup

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:931-933`

```kotlin
        val detected = MangaContainerGeometry.regroup(bitmap.width, bitmap.height, source, containers,
            mergeLooseLines = settings.locator == MangaLocator.CLOUD || settings.localOcrEngine.downloadable).filter { band.owns(it) }
        if (detected.isEmpty()) return MangaTranslationPlan(emptyList(), noText = true)
```

容器在翻译前已经参与归组。仅拆分几何文件名不能证明旧分组适用于新输入。

#### F59-03 · engine · currentSettings.provider

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:282-284`

```kotlin
    /** Concrete text engine: [MangaTranslateEngine.FOLLOW_SETTINGS] reads the global translation setting. */
    private fun engine(settings: MangaTranslationSettings) =
        settings.resolvedEngine(translationSettings.currentSettings.provider)
```

FOLLOW_SETTINGS 每次解析都能读到实时选择。对同一页的模型解析、分析键和文本调用应核实同一份快照。

#### F59-03 · MangaCloudOcr.identity 与 detect

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt:56-59`

```kotlin
    suspend fun identity(provider: MangaCloudOcrProvider) = cloudOcrPublicIdentity(provider, configs.get(provider))

    suspend fun detect(bitmap: Bitmap, language: String, provider: MangaCloudOcrProvider): List<MangaTranslatedRegion> = withContext(Dispatchers.IO) {
        val config = configs.get(provider)
```

公开缓存身份和请求配置分两次获取。换配置时检查请求和落盘索引是否仍属于同一次读取。

#### F59-04 · MangaTranslationViewModel.refresh · checkedPages

`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt:310-312`

```kotlin
                for (page in candidates) {
                    if (checkedPages[page.key] == page) continue
                    val result = try { gateway.cached(page) }
```

同页已查时不会再次进入仓库。全局清理来自另一窗口，必须让原窗口撤掉旧检查结果。

#### F59-04 · clearAll · book.json

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:1134-1136`

```kotlin
                File(appCtx.filesDir, "manga-translation").listFiles().orEmpty().filter { it.isDirectory }.forEach { dir ->
                    dir.listFiles().orEmpty().filter { !it.name.startsWith("book.json") }.forEach { it.deleteRecursively() }
                }
```

清理保留书设置文件族。该段没有检查逐项删除结果，失效通知和实际删除状态需要分别验证。

#### F59-05 · setGlossary · blockedTerms

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:278-279`

```kotlin
        mutate(bookUrl) { it.copy(terms = terms.toMap(), termRevision = it.termRevision + 1,
            blockedTerms = (it.blockedTerms + (it.terms.keys - terms.keys)) - terms.keys) }
```

整表差集同时决定禁学名单。旧草稿遗漏的项和主动删除的项在这里无法区分。

#### F59-05 · mergeTerms · takeLast

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:1100-1102`

```kotlin
        mutate(bookUrl) { state ->
            state.copy(terms = (terms.filterKeys { it !in state.blockedTerms } + state.terms).entries.toList().takeLast(500).associate { it.toPair() })
        }
```

重复键虽然保留旧值，仍占合并后最初插入的位置。满表时应同时检验旧键集合与译名。

#### F59-06 · prepareAnalysis · mergeTerms

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:607-610`

```kotlin
                    require(!MangaPageComposer.hasLayoutOverlap(result)) { application.getString(io.legado.app.R.string.manga_translation_layout_overlap) }
                    mergeTerms(bookUrl, result.terms)
                    recent = (recent + result.regions).takeLast(6)
                    result
```

每带布局通过后就持久合并术语。此时后续图像编辑、编码和整页发布都可能失败。

#### F59-07 · analyzeAiTypesetting · anchors

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:836-838`

```kotlin
        val anchors = try { mangaAiAnchors(bitmap, detectContainers(bitmap, settings.bubbleSource)).filter { band.owns(it.textBox) } }
        catch (cancelled: CancellationException) { throw cancelled }
        catch (_: IllegalStateException) { emptyList() } // Optional local hints never remove the vision-only capability.
```

取消单独抛出，其余 IllegalStateException 进入可选锚点分支。该行为只适用于此处的 AI 路径。

#### F59-07 · MangaLocalEngineFailureException

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/MangaLocalEngine.kt:59-62`

```kotlin
internal class MangaLocalEngineFailureException(
    message: String,
    cause: Throwable? = null,
) : IllegalStateException(message, cause)
```

真实推理故障也是前述捕获类型的子类。现有无锚点视觉请求可继续，诊断须保留故障分类。

#### F59-08 · prepareOverlays · masks

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:705-707`

```kotlin
                                    val masks = if (settings.composition == MangaComposition.AI_REPAIR) region.eraseBoxes else region.eraseBoxes + region.layoutBox
                                    masks.forEach { box ->
                                        val mask = region.pageRect(box, size.width, chunk.band)
```

AI_REGION 将 layoutBox 与擦除框按同一策略取整。用非整数左边界核对实际导入区域与布局碰撞检查是否吻合。

#### F59-08 · MangaTranslatedRegion.pageLayoutRect

`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt:126-130`

```kotlin
internal fun MangaTranslatedRegion.pageRect(box: MangaTextBox, width: Int, band: MangaTranslationBand): Rect =
    box.pixels(width, band.bottom - band.top).apply { offset(0, band.top) }

internal fun MangaTranslatedRegion.pageLayoutRect(width: Int, band: MangaTranslationBand): Rect =
    layoutBox.layoutPixels(width, band.bottom - band.top).apply { offset(0, band.top) }
```

两种投影都加回带偏移，但调用的取整函数不同。只统一布局区域的判定和绘制，保留原有擦字范围。
