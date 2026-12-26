---
id: "18"
wave: 4
title: "内存泄漏、BitmapFactory 无界解码与 onTrimMemory 治理"
category: "协程、ANR、内存、状态恢复与后台功耗"
scope: ["apps/android/src", "apps/android/lint-baseline.xml", "libraries/reader", "libraries/nightmare", "libraries/webtoapp", "libraries/fbx", "extensions/apktool", "tools/shower", "tools/webtoapp/integration.py"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 4
verification_pending_items: 6
---

# 18 内存泄漏、`BitmapFactory` 无界解码与 `onTrimMemory` 治理

## 1. 审计目标、范围、前置基线与扫描方法

先修两处可以直接从源码证明的资源管理错误。阅读胶囊的两只缓存用条目数执行字节预算，阅读资产二次打开的流没有独立关闭。峰值方面，优先处理小预览读取原图、脚本位图句柄和默认 OCR。复核入口见[发现清单](#4-发现清单findings)、[实施分工](#5-分阶段打磨与重构方案)、[验收矩阵](#8-后续实测与-verification_pending-清单)。

- 依据双方 `AGENTS.md`、`CONTEXT.md:39–49、70–72、141–148` 及 `docs/doc-src/contracts/image_processing.md:38–55、72–73`、`docs/doc-src/contracts/legado_md3_reading.md`、`docs/doc-src/contracts/webtoapp_packaging.md`、`docs/doc-src/architecture/nightmare_mobile.md:3、108、138–140`。按申请资源者、最后消费者、清理事件追踪，保留原执行链及失败语义。
- 既有报告库 `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:134` 用 decodeFile 作为扫描列。`10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md` 及 `work/20261226-blueprint-e-perf-apk/blueprint.md:7、24、39、54` 已覆盖运行性能、包体、安全和分波验证。本轮补齐所有直接 decode 变体、资源转交、旧压制项与进程内存信号，排除旧实测数字。第 31 篇负责编辑器导出峰值和工作台业务，第 37 篇负责 Lint 基线变更，第 24 篇负责磁盘配额。
- 在主仓根以 `rg --files -g '*.{kt,java,kts,js,ts}'` 定分母，`rg -a -U -n --path-separator / 'BitmapFactory\s*(\.|::)\s*decode\w+\s*\(' -g '*.{kt,java,kts,js,ts}'` 回查上下文、options、调用者和释放点。`-a` 避免含零字节的上游源码被截断。另查类型别名、静态导入和方法引用，未见额外调用。按源码位置去重，排除 `libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt:34` 注释。日志 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1120、1128` 不带调用括号，不入数。
- 压力治理检索 KT/Java 非测试的 `override fun onTrimMemory`、`override fun onLowMemory`、`\bLruCache<`，沿实际注册与初始化路径查委托。另核 57 条静态字段历史定位，定向交叉检查长生命周期回调、悬浮窗与观察者。未作所有第三方库、隐式图片加载、反射、JNI 内部分配或每种监听器的动态可达性证明。`libraries/terminal` 仅父仓 gitlink。全程离线只读，未运行脚本、构建、测试或 Lint。completed 指静态交付。

## 2. 现状量化画像与热点分布

### 2.1 直接调用分母

9,177 个候选文件，221 个带括号的文本位置减 1 处注释，得到 105 文件 220 处。非测试 86 文件 171 处，含上游、辅助工具和补丁源码，不等于最终 APK 调用数。测试与探针 19 文件 49 处。

| 目录或源集 | 非测试文件 | 非测试调用 | 测试文件 | 测试调用 | 非测试显式 LruCache 文件 / 命中 |
| --- | ---: | ---: | ---: | ---: | ---: |
| apps/android（main 37/64，compatibility 3/4） | 40 | 68 | 6 | 9 | 13 / 14 |
| libraries/reader/app | 25 | 43 | 7 | 24 | 13 / 14 |
| libraries/reader/modules/rhino | 0 | 0 | 0 | 0 | 1 / 1 |
| libraries/nightmare（含 upstream） | 10 | 35 | 3 | 4 | 1 / 1 |
| libraries/webtoapp（嵌入层 1/2，上游 7/19） | 8 | 21 | 3 | 12 | 2 / 2 |
| libraries/fbx | 1 | 2 | 0 | 0 | 0 / 0 |
| extensions/apktool | 1 | 1 | 0 | 0 | 0 / 0 |
| tools/shower | 1 | 1 | 0 | 0 | 0 / 0 |
| 合计 | 86 | 171 | 19 | 49 | 30 / 32 |

LruCache 列计含泛型类型的源码行，包含子类声明，不涵盖自定义 Map。171 处按入口为文件 66、字节 47、流 44、资源 8、FD 6。加测试后分别为 94、65、47、8、6。数量热点是 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:725` 等 13 处、`libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt:49` 等 9 处、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/BoundedBitmaps.kt:39` 等 8 处。后两者以探测配采样为主，风险排序应看输入来源和同时持有量。

### 2.2 非测试逐点账

同一行的行号与标记从左至右一一对应。F、B、S、R、D 分别代表 `decodeFile`、`decodeByteArray`、`decodeStream`、`decodeResource`、`decodeFileDescriptor`。探 60 处仅取头，采 37 处有采样计划（可能为 1），定 1 处固定采样，双 1 处同一调用点兼作探测和采样，资 6 处资源原尺路径，全 66 处未要求降采样，含已验尺寸、需原像素和来源待核三类。全不等于缺陷。R 还可能受资源密度缩放影响。

S 默认可见 `use`，例外单列 ExeEditor 借流及 BitmapUtils 二次流。D 关注描述符所有权。F/B/R 本调用无外置流需关。表中“方向待核”表示该解码处未见完整归一，需查上游是否已烘焙方向。探测、截图、纹理、控制边和自产像素默认不在解码器强转。交 UI、缓存或调用者表示此处不能确认独占，局部图仅标出可见的清理路径，不能推论异常时一定释放。

| 路径与行号 | 顺序 | 符号、输入、方向与结果归属 |
| --- | --- | --- |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:305、315` | S全、R资 | loadBitmapFromUri 通知头像，407 调用，外来方向待核。315 是内置通知图标。结果交通知持有 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:134` | R资 | 浮窗通知图标，内置资源随服务使用，勿抢收 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt:202` | S全 | recognizeTextFromUri 的流分支，照片方向待核。205 成功路径回收，核异步识别完成点 |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaImageExport.kt:22、31` | F探、F全 | originalSize 与 write，原尺寸复制，改尺寸分配源和目标，40–41 分别回收。自产像素 |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt:161、163` | S探、S全 | importImage 两次开流，162 限两边 2048，165 再验，171 回收。重开内容一致性及转 PNG 前方向待核 |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageFiles.kt:200、226` | S探、S采 | dimensions 与 decode，按目标和堆预算，228 起校正方向，交渲染器，保留区域解码 |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:418、427、430` | S全、S全、F全 | decodeAvatarBitmap 依次为 content、asset、文件，外部方向待核，398 正常路径统一回收，见 F18-01 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleImageBackgroundSurface.kt:108、117` | S探、S采 | decodeBoundedBubbleBitmap，按下一档边长采样，方向待核，ImageBitmap 缓存共享 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelImageCanvas.kt:41` | S双 | readDocumentNovelImage 的局部 decode 由 47–50 两次调用。ZIP 流每轮关闭并读至末尾，方向待核，65 明示交 GC |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeImport.kt:49、77、82` | S探、S探、S采 | copyDocumentImageInput 与 recognizeDocumentImage，85–94 覆盖镜像旋转，109–110 判同后回收 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPreview.kt:142` | F全 | load 回读私有 Office 首页 PNG，交 DocumentPreview，非任意正文直解 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1620` | F探 | preparePageOutput 核验已导出图片页，无像素对象 |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/screenocr/screen/FloatingScreenOcrScreen.kt:364` | F全 | 截图文件交 screenshotBitmap 供圈选，保留原坐标，按 UI 寿命释放 |
| `apps/android/src/main/java/com/kiyori/feature/scanner/CodeScannerDecoder.kt:57、63` | S探、S采 | decodeScannerImage，最长边目标 2048，另建 IntArray，71 finally 回收。相机方向及镜像识别待核 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:417、1590` | S全、S全 | handleColorQrImportFromUri 与导出头像，方向待核。候选图与 512 裁图临时持有，见 F18-01 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:161` | S全 | parseNinePatchBubbleParams 读取控制边，保持原像素，局部对象。先验尺寸，不旋转或采掉边线 |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsCoreSections.kt:513` | S全 | rememberSourcePreviewBitmap 直接转 ImageBitmap，用户源方向待核，交 Compose |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaPreviewEngine.kt:166、173` | F探、F采 | decodeScaledImage，缩放后判同回收源，交预览缓存，照片方向待核 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt:56` | F探 | probeMedia 取尺寸，不分配图。显示坐标方向需与预览一致 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:598、605` | B探、B采 | decodeBoundedQuestionImage，题图 BLOB 按下一档采样，源方向待核，交共享 ImageBitmap |
| `apps/android/src/main/java/com/kiyori/platform/engines/CodexImageGeneration.kt:86、99、169` | F探、F采、B探 | importVerifiedStream 校验 8192 上限与约 512 试解，100 回收，保留原文件。generateArtifact 校验 PNG ≤4096 |
| `apps/android/src/main/java/com/kiyori/platform/engines/CodexImageInput.kt:81、89、181、188` | B探、B采、B探、B采 | prepareWorkspaceImage 与 prepare 分两路采样，95、163、195–196 清理，重编码方向待核 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:1049` | F探 | captureScreenContent 截屏尺寸，保留屏幕坐标 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:891` | F探 | checkpointMessage 读取图片头，后续文件流 892 附近独立 use |
| `apps/android/src/main/java/com/kiyori/platform/util/ImageBitmapLimiter.kt:34、56、150` | B探、B采、B探 | decodeDownsampledBitmap 返给调用方，decodeImageBounds 单探测。通用字节方向待核 |
| `apps/android/src/main/java/com/kiyori/platform/util/ImagePoolManager.kt:597、611、629、642、654、827` | F探、B探、F采、B采、B探、F探 | readImageBoundsFromFile/Bytes，decodeBitmapFromFile/Bytes，后两处识别 MIME。文件可归一方向，字节路径另核，交池处理 |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/view/WebPRenderer.kt:129` | S全 | API 28 以下静态头像分支，方向按动画素材，交 Drawable，139 起 onDispose |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/ScreenControlTools.kt:413` | B全 | executeObserve 截图转池，按屏幕坐标，局部图 finally 释放 |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicDownloadProcessor.kt:91` | F探 | musicPictureBlock 读取封面尺寸，无位图释放负担 |
| `apps/android/src/main/java/com/kiyori/runtime/subpack/ExeEditor.kt:87` | S全 | changeIcon 借用流，97 资产调用者 use，149 cleanup 回收保留的图标。外传图标方向与调用者关流待核 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt:2453` | F全 | captureScreenshotBitmap 返位图与尺寸给调用者，不改变截图坐标 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:671、735` | B全、B全 | observe 两条截屏通路，按屏幕坐标处理，局部 bmp 有回收路径 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PrimaryAccessibilitySession.kt:661` | B全 | capturePrimaryViaShower 屏幕帧，按原坐标消费，局部 bmp 有回收路径 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/accessbility/AccessibilityUITools.kt:627` | F探 | captureScreenshotToFile 取截图尺寸 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerUITools.kt:532、582` | F探、F全 | captureScreenshotToFile 取尺寸，captureScreenshotBitmap 将原坐标位图交调用者 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:525` | F全 | handleSpecialFileRead 默认 OCR，570 finally 回收。外来照片方向待核 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardUITools.kt:928` | F探 | captureScreenshotToFile 取截图尺寸 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1111` | B全 | imageProcessing 注册句柄，按脚本原始像素坐标，显式释放与引擎清理见 F18-03 |
| `apps/android/src/main/java/com/kiyori/ui/common/icons/LogoLoader.kt:92、104` | B探、B采 | renderRaster 依目标采样，129 释放重绘源，结果交图标消费者。按标识原图处理 |
| `apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt:517` | F全 | ImageGalleryStrip 限高展示，照片方向待核，UI 共享。见 F18-01 |
| `extensions/apktool/runtime_patch_src/brut/androlib/res/decoder/ResNinePatchStreamDecoder.java:29` | B全 | 九宫格 PNG 原像素边线，不作 EXIF 重排，85、88 回收源与目标，扩展补丁源码 |
| `libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt:476、486` | B全、F全 | loadTextureFromBytes/File 交 uploadBitmapTexture，495、507 可见回收，纹理按 UV，需校验纹理上限 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/AgentSession.kt:127、130` | F探、F采 | describe 采样输入，交描述流程，外部图片方向待核 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Backend.kt:969` | B定 | blankPicture 直接 sample=8，后端 PNG，局部判空白并回收 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/NodeInspector.kt:5948` | F全 | DrawPanel 读取绘制图层，原坐标供画布使用 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/ResultsStore.kt:367、371、412、416` | F探、F采、F探、F采 | thumbnail、full 两套采样读取结果文件，交结果视图，按产物坐标 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Executor.kt:1593、2666` | F全、B全 | withDrawing 原坐标叠层，android_graphics_decode 由 2627 传入结果 JPEG，交执行流程 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Fused.kt:1982、2024、2271、2332、2404` | B全、B全、B探、B全、B全 | runDitEditCut、runDitMasked 返回后端 PNG，dims 探测，2332、2404 为生成与修复中间图，执行器持有，保留画布 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:725、1023、2038、2458、2530、3721、3855、3982、3983、4092、4095、4170、4173` | B全、F全、S探、B全、B全、F全、F全、F全、F全、F全、S全、F全、S全 | 725、2458、2530 后端图，1023 ultrafixOp 源，2038 fitWanFrame 探测，3721 lpEdit、3855 describeProbe、3982–3983 对照图，4092/4095 segmentProbe 与 4170/4173 parseProbe 文件或 URI。交操作域，外部方向及峰值待核，探针不推定用户可达 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:2324、2350` | F全、B全 | ultrafixResult 源文件与后端 PNG，由原任务消费，保持结果尺寸与通道 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ImageStore.kt:96、99、104` | B全、B探、B采 | decode 的 maxEdge≤0 直解，正值才探测并采样。两路走 upright，121–136 镜像旋转，交调用方或存储 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/AgentScreen.kt:454、457` | F探、F采 | ChatPicture 采样后包装为 Compose 图，文件方向待核 |
| `libraries/reader/app/src/main/java/io/legado/app/App.kt:154` | F全 | initialize 主题图取色，后缩至各边最多 256，临时图。色板不需方向转换 |
| `libraries/reader/app/src/main/java/io/legado/app/base/BaseActivity.kt:271` | F全 | initTheme 再走主题图取色，后缩放，临时图，核复用及极小边界 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaImageEditor.kt:43、47` | B探、B全 | edit 先限双边 ≤4096 且近方形，按模型画布处理，finally 释放 edited，输出交调用者 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:829` | S全 | readBitmap 回读翻译缓存，传给合成逻辑，保持同一坐标 |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ReaderBookmarkBadgeRenderer.kt:40、46` | F探、F采 | load 装饰图采样后交徽标绘制，外部方向待核 |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ReaderTextBackgroundLoader.kt:49、64` | S探、S采 | fileDimensions/load 采样交按字节缓存，130–135 原始 .9 图例外，保留切片坐标 |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:872` | S探 | checkImage 文件头有效性，不发布像素 |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaImageDimensions.kt:62` | S探 | readRatio 另读取 EXIF 算比例，无位图 |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/PackageSvgResourceResolver.kt:50、60` | F探、F采 | decodeRaster 栅格采样后交资源调用方，按素材坐标 |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAvatarCache.kt:68、73` | S全、F全 | fromUri/fromFile 后中裁缓存，照片方向待核，避免回收可被共享的源，见 F18-02 |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt:145、149` | F探、F采 | CastCapsuleImageCache.decode 整除计算样本，未保证硬上限，交底图缓存，方向待核 |
| `libraries/reader/app/src/main/java/io/legado/app/lib/prefs/ImagePreviewPreference.kt:42` | F全 | updatePreview 文件预览，交控件，方向待核 |
| `libraries/reader/app/src/main/java/io/legado/app/model/ImageProvider.kt:39、198` | R资、F探 | 错误图标随 provider 持有，getImageSize 仅查尺寸 |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:253` | S全 | upBookCover 书内封面流 use，转写临时图，外来方向及像素待核 |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:317` | B全 | upBookCover 书内封面字节转写，临时图，外来方向及像素待核 |
| `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:135` | R资 | 内置通知图标，服务持有 |
| `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:269` | R资 | 内置通知图标，服务持有 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/CharacterAvatarImage.kt:117、126` | S探、S采 | decodeCharacterAvatarBitmap 两流采样，交头像消费，方向待核 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/HighlightRuleEditSheet.kt:1238` | F全 | NinePatchEditorDialog 原图编辑，按控制边处理，交 UI |
| `libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt:24` | B全 | selectQrImage 先读完整字节，再交扫码解析，临时位图，方向待核 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppContainerBackground.kt:94` | F全 | loadNinePatch 按原始控制边读文件，交背景绘制 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:592` | B全 | bytes2Bitmap 直解缓存字节交调用者，内容方向由来源决定 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt:49、54、93、97、110、124、128、151、156` | D探、D采、D探、D采、R资、R探、R采、S探、S采 | decodeBitmap 两组 FD 均由 fis.use，资源有原尺及采样两路，decodeAssetsBitmap 第二流未覆盖，见 F18-04。方向由调用者负责，返回图转交 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ConvertExtensions.kt:72` | B全 | toBitmap 写 outWidth/outHeight 未设置采样，方向待核，结果交调用者 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/QRCodeUtils.kt:332、349、351` | F探、F采、F全 | compressBitmap 有条件采样及直解两路，结果交扫码，方向待核 |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/AppStudioInputs.kt:138、149` | F探、F采 | icon 验头后约按 256 采样，校验图回收，不做照片方向转换 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/PerformanceOptimizerApk.kt:94` | B全 | compressImageBytes 原分辨率重压缩，109 回收。捕获失败不能限制分配，原方向元数据待核 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/StatusBarImageCropper.kt:117、127` | S探、S采 | 状态栏裁图两流，结果交 UI，外来方向待核 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/BoundedBitmaps.kt:39、45、56、62、97、103、118、124` | F探、F采、B探、B采、S探、S采、D探、D采 | File、Bytes、Reopenable、FileDescriptor 四组。流各 use，FD 由调用者持有，需可复读，图交调用者，未统一归一方向 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt:147` | B探 | downloadAndSaveIcon 图标有效性探测，无图 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/IconStorage.kt:25、32` | S探、S采 | saveIconFromUri 两流，缩放后 44–46 回收，图标方向待核 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/MediaStorage.kt:215、222、286` | F探、F采、F探 | generateImageThumbnail 重绘，201、270 有回收路径，getImageInfo 探头。照片方向待核 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/SplashStorage.kt:66、73` | S探、S采 | saveImageFromUri 两流，87–94 清理，照片方向待核 |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/DisplayOutputPipeline.java:396` | B全 | 显示帧字节回读，原坐标，局部 decoded 回收 |

### 2.3 测试与探针逐点账

以下各行给出 decode 后缀。CodexImageInputTest、Anima2048RequestTest、DitRefLogTest、BookHelpImageFileTest 所列处，MangaAiCalibrationInstrumentedTest 第 61、161 行，MangaTranslationInstrumentedTest 第 59、90 行及 MangaTranslationRepositoryTest 第 107、739、759 行共 11 处只探头。其余 38 处未指定采样，按夹具或现场截图原像素校验、测试视图及比较使用，未统一归一方向。三个 Stream 均在 use 内，结果按用例作用域管理，含外部校准图的设备测试应限制夹具大小。未据测试路径认定生产泄漏。

| 路径与行号 | 解码后缀 |
| --- | --- |
| `apps/android/src/androidTest/java/com/kiyori/feature/documents/DocumentPageExportAndroidTest.kt:39` | File |
| `apps/android/src/androidTest/js/browser_surface_capture_probe.js:44` | File |
| `apps/android/src/test/java/com/kiyori/data/anima/AnimaImageExportTest.kt:33、52` | ByteArray、ByteArray |
| `apps/android/src/test/java/com/kiyori/data/imageprocessing/ImageFilesTest.kt:36、51、55` | File、File、File |
| `apps/android/src/test/java/com/kiyori/feature/files/OriginalImagePagerTest.kt:129` | File |
| `apps/android/src/test/java/com/kiyori/platform/engines/CodexImageInputTest.kt:40` | ByteArray |
| `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/Anima2048RequestTest.kt:82` | ByteArray |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/DitRefLogTest.kt:110` | ByteArray |
| `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/FusedSamplerTest.kt:375、400` | ByteArray、ByteArray |
| `libraries/reader/app/src/androidTest/java/io/legado/app/feature/manga/translation/MangaAiGeometryInstrumentedTest.kt:84` | File |
| `libraries/reader/app/src/androidTestComic/java/io/legado/app/feature/manga/translation/MangaAiCalibrationInstrumentedTest.kt:61、119、161、253、296` | File、File、File、File、File |
| `libraries/reader/app/src/androidTestComic/java/io/legado/app/feature/manga/translation/MangaInpaintInstrumentedTest.kt:47` | File |
| `libraries/reader/app/src/androidTestComic/java/io/legado/app/feature/manga/translation/MangaTranslationInstrumentedTest.kt:59、90` | File、File |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaPageComposerTest.kt:352` | ByteArray |
| `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepositoryTest.kt:107、179、573、739、759、784、788、918、1034、1053、1063、1476、1489` | ByteArray、File、File、File、File、File、File、File、File、File、File、File、File |
| `libraries/reader/app/src/test/java/io/legado/app/help/book/BookHelpImageFileTest.kt:254` | Stream |
| `libraries/webtoapp/upstream/app/src/androidTest/java/com/webtoapp/core/apkbuilder/AndroidTvExportTest.kt:139` | Stream |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/apkbuilder/LauncherIconGenerationTest.kt:55、88、120、136、158、169、183、245、256、318` | ByteArray、ByteArray、ByteArray、ByteArray、ByteArray、ByteArray、ByteArray、ByteArray、ByteArray、Stream |
| `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/iconeditor/MaterialIconArtworkTest.kt:71` | File |

### 2.4 静态字段和观察者追踪

| 范围 | 定量与定位 | 复核结论 |
| --- | --- | --- |
| 主应用历史基线 | `apps/android/lint-baseline.xml:4276–4897`，57 条 StaticFieldLeak，55 唯一路径，54 个文件仍在，39 个文件含 applicationContext 字面量 | 两组重复文件是生命周期注册表及 UIDebuggerViewModel。`apps/android/lint-baseline.xml:4380` 指向的 AutoGlmViewModel 路径已不在。`apps/android/src/main/java/com/kiyori/runtime/tools/system/shell/AccessibilityShellExecutor.kt:9–14` 已不存历史服务字段。文件存在与字面量命中均不能单独判定泄漏或安全 |
| 进程对象与页面 | `apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:42`、`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:181–182`、`apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:1554–1560`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:117` | 工厂、调用方或赋值处已取应用上下文。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/lifecycle/AppLifecycleHookPluginRegistry.kt:129–137` 保留参数，但 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:452–453` 和 `apps/android/src/main/java/com/kiyori/runtime/application/ActivityLifecycleIntegration.kt:132–135` 传入应用上下文，后台事件还清掉前台快照 |
| Activity、窗口与 Listener | `apps/android/src/main/java/com/kiyori/platform/lifecycle/KiyoriActivityLifecycle.kt:38、63–83、110、117` 使用弱引用及注册、终止配对。`libraries/reader/app/src/main/java/io/legado/app/App.kt:182`、`libraries/reader/app/src/main/java/io/legado/app/help/LifecycleHelp.kt:20–27、77–84、102–103` | 阅读 startedActivities 为强集合，有 stop 与 destroy 两条移除路径。`apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt:116、574–589` 和 `apps/android/src/main/java/com/kiyori/ui/common/displays/UIOperationOverlay.kt:93、343–348` 单例持视图，使用应用上下文且有移窗和置空路径，需测试异常移窗 |
| 实现内压制 | KT/Java 共 18 处，reader 2、webtoapp 16，独立于 XML | `libraries/reader/app/src/main/java/io/legado/app/model/AudioPlay.kt:35`、`libraries/reader/app/src/main/java/io/legado/app/model/VideoPlay.kt:62` 是对象级压制，后续新增字段仍需查。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/LanguageManager.kt:56`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/HostRuntimePrefs.kt:221`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/theme/ThemeManager.kt:70` 单例工厂用应用上下文。未将压制数当泄漏数 |
| observeForever | 6 个非测试注册点。`libraries/reader/app/src/main/java/io/legado/app/service/playback/PlaybackCapsuleGatewayAdapter.kt:48–50`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/audio/AudioPlayCoordinator.kt:53–56`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/player/ReadAloudPlayerCoordinator.kt:67–70` | 三条事件流可见同一 observer 移除。另三处 `libraries/reader/app/src/main/java/io/legado/app/ui/book/audio/AudioPlayViewModel.kt:114–116`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoViewModel.kt:211–213`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1798–1800` 均构造清理逻辑，是否执行到需验取消、销毁和异常 |
| 系统监听与业务回调 | `apps/android/src/main/java/com/kiyori/feature/demo/state/DemoStateManager.kt:57–58、178–181` 与 `apps/android/src/main/java/com/kiyori/feature/demo/viewmodel/ShizukuDemoViewModel.kt:25、204–205`，`apps/android/src/main/java/com/kiyori/feature/settings/screens/ExternalHttpChatSettingsScreen.kt:174–180`、`apps/android/src/main/java/com/kiyori/runtime/tools/system/MediaProjectionCaptureManager.kt:120、220` | 状态订阅由外层 onCleared 清理，网络和投屏均可见移除。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserImageMode.kt:45–52` 明示 Application 级共享会话，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardSystemOperationTools.kt:79–104` 按进程单次注册硬件观察。页面退出不应拆掉这些进程订阅。一次性授权回调另见 F18-05 |

### 2.5 缓存和压力入口

非测试 Kotlin 覆写共 10 个 onTrimMemory、11 个 onLowMemory。按源码位置主应用为 2/4，阅读为 0/0，Nightmare 为 1/0，WebToApp 上游与独立壳合计 7/7。下表区分 callback 本身、缓存入口和实际挂接。第三方 Coil 等库自身回调需另验。

| 所有者与位置 | 现状与等级 | 治理边界 |
| --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:885–911`、`apps/android/src/main/java/com/kiyori/platform/util/ImagePoolManager.kt:116、392–399`、`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:230、303–309` | 初始化主应用后，低内存或 level ≥ UI_HIDDEN 时清两池内存计数和映射，保磁盘。默认内存预算分别 24、32 MiB。较低等级仍派插件事件 | 无直接 RUNNING_LOW/CRITICAL 两池动作。插件分发不能证明每个缓存都已处理 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleImageBackgroundSurface.kt:95–98`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:590–593`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaPreviewEngine.kt:20–30` | 12、16、24 MiB 名义预算，剪辑还有双许可和 clearCache。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPreview.kt:71–74、207–208、223` 另有 8 MiB LRU 与成功写入时限制 20 项的 Office 表 | 预览、题图与片段均有独立寿命。无证据说明这些预算同时占满。Office 失败写入消息另走路径 |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:114、1188、2359`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:59–60、405、1025` | 主会话与独立播放器均有缩略图淘汰点，不能跨进程共享引用 | 保持 Surface 租约。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:52、94、347` 与 `apps/android/src/main/java/com/kiyori/runtime/player/MusicDesktopLyrics.kt:46、56、176` 属窗口配置回调，低内存空实现且成对解绑。`apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:586–597` 保存状态 |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/LatexCache.kt:22–43、93、149–154`、`apps/android/src/main/java/com/kiyori/ui/common/icons/LogoLoader.kt:140–141`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayAppCatalog.kt:43` | 公式图按 KiB 截断且淘汰回收，Logo 计编码字节，虚拟屏图标按 96 项 | `apps/android/src/main/java/com/kiyori/ui/common/markdown/DisplayMathBlock.kt:262`、`apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownInlineSpannable.kt:490` 用 getDrawable，未见主路径调用 getLatexBitmap，不能声称已发生回收后绘制 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:162–163、207、539、616`、`libraries/reader/app/src/main/java/io/legado/app/model/ImageProvider.kt:59–80、126、253`、`libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ReaderTextBackgroundLoader.kt:26–29` | 阅读正文、图片与背景已有大小核算或调整，ImageProvider 特意避免淘汰即 recycle。`libraries/reader/app/src/main/java/io/legado/app/help/CacheManager.kt:17–20` 通用值按字符串估算 | 与两只胶囊缓存的计量错误分开处理。没有在阅读源码中找到明确覆写不代表库内没有回收 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:100–122、140–143`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/LoraBrowser.kt:563` | UI_HIDDEN 与 onStop 参与 BackendIdle 宽限，较高等级或 RUNNING_LOW/CRITICAL 触发 pressure，另有 PictureModels.releaseAll。LoRA 列表缓存 60 项 | BACKGROUND 不等价于立刻卸载后端。保留忙任务保护和旋转例外，不能据模型释放推论 UI 图已清 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewMemoryTrimmer.kt:20–44`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellScreen.kt:503–524`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:3465–3489` | LIGHT 修剪图缓存，HEAVY 清图，COMPLETE 才释放 WebViewPool 并给出销毁判据。两处均 onDispose 反注册 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/MultiWebShellMode.kt:416–423` 另有配对。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivity.kt:1250–1261`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:1601–1612` 日志不能替代实际压力处理 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/WebToAppApplication.kt:153–189`、`libraries/webtoapp/upstream/shell/src/main/java-overrides/com/webtoapp/WebToAppApplication.kt:81–112` | 上游与独立壳均有低内存和 ≥ BACKGROUND 清理，包含编码缓存 | 嵌入路径不是独立壳的生命周期。见 F18-07 |

## 3. 制度性与根因诊断

1. 显示约束和解码约束分离。260 dp 预览、512 像素合成、2048 边长输入及原尺寸导出要求不同。入口验证 MIME 或短边不能替代对解码后像素、旋转副本、ROI、像素数组与同时在途量的预算。`apps/android/src/main/java/com/kiyori/platform/util/ImagePoolManager.kt:244–262、303、435` 还显示文件与字节路径方向处理不同。
2. 生命周期边界跨越了缓存条目、Bitmap 实例和消费者。移除键只证明一条引用消失。只覆盖第一个流的 use、把多 ID 视作多张图、把每项大小默认为 1 的 LRU 当字节池，均可通过普通成功路径测试。`CONTEXT.md:145–148` 关于异步发布与真实所有者的要求还需落实到释放与队列。
3. `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:146–149、235、314、393–400` 有意隔离子进程。全局清理代码不能覆盖其他进程或所有惰性缓存，统一动作若触发未用模块初始化也会反向增加内存。信号可能不来，前置限额与正常离场清理必须独立有效。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F18-01` | P1 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:313–338、398、418–430`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:417、439–475、1590`、`apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt:517–521` | 小图展示、头像合成和彩码处理可先分配完整源图，多张或多候选并存 | 缺按用途预解码计划 | 中 | 否 |
| `F18-02` | P1 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAvatarCache.kt:29、40–42、68–80`、`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt:127–153` | 两个 LRU 预算实际按条目，头像全解后中裁，胶囊底图采样上限有偏差 | 容量单位与负载不一致 | 中 | 否 |
| `F18-03` | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1096–1159、1214–1217`、`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:88、1643–1644、3370–3371` | 读入或创建图前缺少本地像素总账，完整裁切可能共用对象，按单 ID 回收会影响其他消费者 | 句柄与像素所有权错位 | 高 | 需兼容设计 |
| `F18-04` | P2 | `libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt:146–156`、`libraries/reader/app/src/main/java/io/legado/app/help/config/ReadStyleResolver.kt:159` | assets 同变量二次打开，第二条流无确定性关闭 | 作用域与资源错配 | 低 | 否 |
| `F18-05` | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/system/ShizukuAuthorizer.kt:37、360、417–425、479–504`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorScreen.kt:757–766` | 结果未回时页面闭包留在共享等待列表，离场后仍可能提交过期配置 | 请求共享缺订阅者撤销 | 中 | 需兼容设计 |
| `F18-06` | P2 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:898–911`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:590–605` | 主进程仅显式清两个池，前台较低等级和可重建预览未形成分级路径 | 缓存分散 | 中 | 否 |
| `F18-07` | P2 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:17–26`、`tools/webtoapp/integration.py:153–157` | 嵌入委托可见 attach 和 onCreate，未见应用级内存事件等价转发，非 WebView 页面可能漏清理 | 嵌入生命周期覆盖不足 | 中 | 需兼容设计 |
| `F18-08` | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:523–528、570`、`apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt:184–205`、`libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt:22–25` | 文件 OCR、高质量 URI 和选图扫码能在内容分析前解完整图，扫码还持有整份编码字节 | 外部输入没有与识别任务匹配的硬边界 | 中 | 需兼容设计 |

**F18-01**　`buildDefaultGroupAvatar` 限 9 个成员，但先填满 tiles 才绘制 512 方图。假设 9 张各 4000×3000、每像素 4 字节，仅源图约 412 MiB，实际头像可能早已裁小。彩码失败重试能再放大 1.5 倍边长，导致单个候选约 2.25 倍像素。`apps/android/src/main/java/com/kiyori/platform/engines/CodexImageGeneration.kt:86–101` 限边 8192 且用 512 档试解后立即释放，但保存原文件。展示侧仍可为单张 8192 方图请求约 256 MiB 像素。以上为算例，未观测 OOM。

**F18-02**　头像用 android.util.LruCache，底图用 androidx.collection.LruCache。两者默认每项 1，均未覆写 sizeOf。前者的 6×1024² 是 6,291,456 项，后者至少 8,388,608 项。`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastRenderOptions.kt:54–68` 串行且最多预热 64 个不同头像，这限制并发但没有限制跨章节累计存留。底图 2047 边整除 1024 得 1。`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:2235、2994、3389` 同步读缓存，修预算后还须验证活跃图不会被反复挤掉。

**F18-03**　引擎会在 resetState 与 destroy 时回收，无法由此推出运行期间有额度。`Bitmap.createBitmap(originalBitmap, x, y, w, h)` 对不可变完整源矩形有机会返回原实例。新旧 ID 指向同一对象时，释放一个 ID 后仍可查到另一个 ID。并发 Map 本身不提供借用期间的寿命保证，别名能否在具体系统出现需设备验证。脚本坐标协议要求精确像素，不可用缩小原图修补。

**F18-08**　默认 OCR 在 IO 线程并在 finally 回收，已降低主线程与成功后驻留风险。高质量分支直接读流，LOW 路径走 InputImage，不能一并判定。阅读扫码由结果回调发起，`libraries/reader/app/src/main/java/io/legado/app/utils/QRCodeUtils.kt:278–294` 已有亮度反转和旋转尝试，仍需验证镜像及细小码。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeImport.kt:65–110` 有采样、EXIF、判同释放，是主应用可比实现，不能让阅读反向依赖它。

**P2 的反证与边界**　F18-04 的 use 接收者是第一次打开的流，局部变量重赋不会更换接收者。F18-05 在结果、注册异常、请求异常和 Binder 断开时已有清理（`apps/android/src/main/java/com/kiyori/runtime/tools/system/ShizukuAuthorizer.kt:66–72、394–410、428–439、461–474、508–519`），风险限于等待窗口或结果滞后。F18-06 已有磁盘保留和插件通知。F18-07 已有界面级回调，只将嵌入应用级传递列为条件性缺口，需排除依赖隐式注册。

## 5. 分阶段打磨与重构方案

以下各工单只锁本行列出的文件，新增文件注明“拟建”。每单以单独变更回退，不混改构建脚本、仓库历史或基线。先做 18A–C，再做 18D–G，最后做 18H–I。阶段内仅标注的依赖需要串行。

| 阶段及工单 | 独占文件 | 所有者、实施要点和收益 | 回滚条件与守卫 |
| --- | --- | --- | --- |
| Phase 1 · 18A / F18-04 | `libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt` | decodeAssetsBitmap 两次 open 各自 use，先验有效宽高再开第二流，保留 sRGB 和原采样算法，缩短资源占用 | 任一路异常关闭数不符或渲染差异则撤本单，V18-01 |
| Phase 1 · 18B / F18-02 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAvatarCache.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastRenderOptions.kt` | 由原对象覆写 sizeOf，按 allocationByteCount 至少计 1，以 Long 验总额。按实际绘制上界设置头像请求尺寸、两阶段采样和底图硬边，保留中心裁切与圆角归属，按书页当前使用集合协调预热，移除只断引用 | 活跃头像缺失、持续颠簸或控制边变化即回退该组，V18-01 |
| Phase 1 · 18C / F18-05 | `apps/android/src/main/java/com/kiyori/runtime/tools/system/ShizukuAuthorizer.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/VirtualDisplayHeaderControl.kt`、`apps/android/src/main/java/com/kiyori/feature/demo/screens/ShizukuDemoScreen.kt` | 保留现有请求签名，内部增加可解绑注册，单个 UI 持有订阅令牌。页退出撤销本订阅，锁内取出后交付前再验存活和配置代际，保留其他等待者及共享请求。另两处订阅分别见 666、512 行 | 共享请求多发、误撤他人或错误授权则整组回退，V18-02 |
| Phase 2 · 18D / F18-01 | `apps/android/src/main/java/com/kiyori/platform/util/ImageBitmapLimiter.kt`、`apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt`、`apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsCoreSections.kt` | 在现有限制器旁提供纯计算 `plan(width, height, orientation, target, maxBytes, liveBytes)`，调用者保留状态。头像按格顺序解绘释放，图库仅按容器像素加载预览，保存仍复制原件。彩码逐候选验峰值，保留色彩及识别规则，禁止吞取消后继续放大 | 原件变化、彩码识别率回退或裁切漂移即撤消费者及计划改动，先撤依赖它的 18E，V18-03 |
| Phase 2 · 18E / F18-08，依赖 18D | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt` | 主应用复用计划。保留 OCR 入口与 LOW 分支，先限制解码及预处理双份预算，按识别精度定目标或明确拒绝，校正照片方向，异步引擎完成后才释放独占图。通知头像走小目标，内置图标不变 | OCR 降质、服务兼容或通知异常回退本单，V18-03 |
| Phase 2 · 18F / F18-08 | `libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt`、`libraries/reader/app/src/main/java/io/legado/app/utils/QRCodeUtils.kt`、`libraries/reader/app/src/main/java/io/legado/app/utils/ConvertExtensions.kt`、`libraries/reader/app/src/main/java/io/legado/app/App.kt`、`libraries/reader/app/src/main/java/io/legado/app/base/BaseActivity.kt` | 阅读本地复用采样计算，扫码直接读受限流，去除 outWidth 假约束。取色按原色板算法小目标解码，短边至少 1。由阅读 App 为已创建缓存注册一次本进程回调，引用 18B 的本地修剪接口 | 扫码或主题色差异、重复注册时回退该单，V18-01、V18-03 |
| Phase 2 · 18G / F18-03 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt`、`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt` | 引擎内原 registry 改为按对象身份记账，`acquire(id)` 借用至操作完成，`release(id)` 幂等删除，最后句柄及借用全部结束后才清理。读、建、裁、编码先预留并在失败时释放，reset/destroy 封闭旧代和迟到结果 | 句柄字符串、回调或坐标变化，双释放或残余计数不为零则整体回退，V18-04 |
| Phase 3 · 18H / F18-06 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt`、`apps/android/src/main/java/com/kiyori/platform/util/ImagePoolManager.kt`、`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleImageBackgroundSurface.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaPreviewEngine.kt`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentPreview.kt`、`apps/android/src/main/java/com/kiyori/platform/lifecycle/MemoryPressurePolicy.kt`（拟建） | 主进程只发等级，所有者按首次使用登记、退出解绑，实例缓存不得被进程表强留。保留两池无参 trim 及插件原始 level。修剪预览而不清编辑、正文、题库事实与磁盘 | 产生冷初始化、内存反升、编辑丢失或重复派发则撤新增注册与策略，V18-05 |
| Phase 3 · 18I / F18-07 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt` | 先验证实际生成委托是否接收事件。确实缺失才在 initialize 成功后向 host 单次注册本进程转发，原委托执行原清理。区分框架子回调，防重复与重入。不碰 shell、生成源及浏览器窗口 | 已有隐式接线则只留测试。重复清理或跨进程加载即撤转发，V18-06 |

18D 的预算检查按 `width > 0 && height > 0`、边长和除法防溢出依次进行，按格式上界计行跨度、输出、副本、编码缓冲及并发在途量。先按 EXIF 决定横纵轴，用向上取整的采样后边长试算，取可满足清晰度和预算的二次幂。不可重开或来源可变时在原 owner 的限额临时副本上读头和解码，结束删除该副本。拒绝时沿既有错误通道返回，不能改成有损导出。九宫格和脚本坐标只做准入，不隐式缩放。

18H 的建议策略为显式枚举优先。历史设备 RUNNING_MODERATE 不做重操作，RUNNING_LOW 先去冷项到半额，RUNNING_CRITICAL 清可重建闲置项。UI_HIDDEN 延续两池原动作，额外只收不可见缩略图，BACKGROUND 及更高档和 onLowMemory 清其余可重建缓存。未知级别按平台定义所属区间保守归类。避免单一 ≥20 吞掉前台 10、15，也不将 20 解释为严重压力。只处理内存引用，不在回调中做 IO、强制 GC、清私有数据或启动其他进程。正常离场的释放不依赖旧系统回调送达。

## 6. 兼容性、风险与红线核对表

| 约束 | 白名单与回滚边界 |
| --- | --- |
| 版本、身份及协议 | 固定 0.1.0 / 1、com.kiyori、com.ai.assistance.operit 和 com.ai.assistance.operit.terminal。`apps/android/src/compatibility/` 的入口、AIDL、JNI、脚本 image_processing、native 协议、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` 均保留。18E 只改实现 |
| 持久化与状态 | 不改 ObjectBox 版本、UID 备份、数据库、偏好和磁盘格式。ImageEditorViewModel、ImageFiles 与渲染器保持 128MP 输入、32MP 输出、裁剪区域 1:1 及透明通道规则，文档和题库由原 owner 持有。回退不删用户图片、草稿、记录 |
| 进程与能力 | `settings.gradle.kts:32–37、49–57` 所列模块继续隔离。阅读不依赖 app，Nightmare 原 MainActivity、HarnessViewModel、执行器与命名空间不动。WebToApp 独立壳不混入宿主。终端 gitlink、Office、Ubuntu、FFmpeg、ONNX、Mihomo、RealSR 及离线运行时保留，不迁移语言栈 |
| 审计与验收 | 不改根 README 双语文件、历史、许可证、恢复证据。新克隆 local.properties、私有 AAR/JAR、office-runtime-arm64、build 产物不可见不作缺陷。后续主开发机按单回退，未完成验证保持待验 |

## 7. 防退化制度与自动化守卫设计

- 静态检查拟建 `ci/script/check_bitmap_ownership.py`，由第 44 篇统一接入。按模块、符号、调用类型与上下文匹配，语法解析排除注释和日志，处理导入别名、Java、测试与嵌入 JS。外部流或字节解码要求可追踪的头检查及预算、可重开性、方向决策和所有者。受控图标、原像素协议须逐符号附理由，禁整目录放行。对 use 内重赋 open 的模式和按字节声明但未覆写 sizeOf 的缓存设负例。参考 `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/util/NoUnboundedBitmapDecodeTest.kt:17、38–54`，补 FD、别名及每个实际源根存在性校验。
- 纯 JVM 表驱动测试与各单同交付，使用假流、假句柄和假订阅，不依赖平台 Bitmap 桩。用例涵盖零负尺寸、极窄长图、溢出、双次 open 第二次失败、同对象两个 ID、晚到结果、重复销毁及未知压力等级。真实解码、allocationByteCount、EXIF 和 GL/Compose 消费留给设备。测试文件按 `V18-01` 至 `V18-06` 的独立类名归对应单，跨工单场景在最后依赖单落地。
- 生命周期检查同时查看注册者及注销者，核实同实例、同键、同代际。白名单限定进程 owner 和单次注册证据。对新增静态 Activity、View、裸 Context、observeForever 和整对象压制要求所有权说明。缺失旧路径交第 37 篇以真实 Lint 结果退出基线，不直接删除 XML。
- 上线门槛用相同机型、相同输入集记录在途像素峰值、缓存账面字节、命中率、旧窗口存活链及重复压力后的稳定区间。PSS 为进程整体样本，不当精确峰值。只保留去标识数值和调用点，不归档图片、原始堆转储、账号或日志。

## 8. 后续实测与 `verification_pending` 清单

仅供具备已有依赖和本地构建输入的主开发机。拟建测试类名用于后续定向执行，当前未创建或运行。命令在源码根串行执行，设备使用隔离测试资料。合入前再执行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，核对实际产物与设备验收分开记录。

| 验证单 | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| `V18-01` | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderBitmapOwnershipTest"`，`adb shell dumpsys meminfo com.kiyori:reader`。测试二次开流、解码抛错、64 个头像、跨书切换及原始 .9 图 | 每个成功打开的流关闭一次。真实缓存总量按实际分配核算且不越预算，重复切书不累积旧书头像，当前页无持续缺图、控制边丢失或回收后绘制 |
| `V18-02` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*PermissionObserverLifetimeTest"`，`.\gradlew.bat :app:lintDebug`。两个等待者、离场、旋转、Binder 断开、迟到回调，另用设备内存分析器查旧窗引用 | 退订者不再更新 UI 或配置，存活者只收一次，注册失败和销毁后无旧令牌。反复 20 次后无新增旧 Activity 强持有链，基线无新增同类项 |
| `V18-03` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*ImageDecodeBudgetTest"`，`adb shell dumpsys meminfo com.kiyori`。设备覆盖八类 EXIF、12MP 九头像、8192 方图、彩码、OCR、阅读扫码和不可重开 URI | 独占头像源同时至多一张，图库解码按容器且另存原件一致。坏图或超额在分配前明示，方向正确，固定识别样本结果无退化，记录原生及托管堆分配峰值 |
| `V18-04` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*JsBitmapLeaseTest"`。设备补测只读位图全幅 crop，交换释放顺序，编码中取消、重置并销毁 | 同实例两 ID 任一先释放不损坏另一消费者。最后借用结束后只释放一次，计数归零，旧代不可写回，越界及超额不改已有坐标与句柄 |
| `V18-05` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryPressurePolicyTest"`。设备按实际前后台执行 `adb shell am send-trim-memory com.kiyori RUNNING_LOW`、`adb shell am send-trim-memory com.kiyori UI_HIDDEN`、`adb shell am send-trim-memory com.kiyori BACKGROUND` 并比较 `adb shell dumpsys meminfo com.kiyori` | 单测覆盖 5、10、15、20、40、60、80、未知值和低内存事件。设备核对已送达等级，前台业务不断，后台可重建项下降，无重复派发、冷启动新池或磁盘删除。平台拒发时保持待验 |
| `V18-06` | verification_pending | `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*EmbeddedTrimDispatchTest"`，`adb shell am send-trim-memory com.kiyori:webtoapp BACKGROUND`。比较编辑页、WebView、选择器、独立壳，另以 `adb shell dumpsys meminfo com.kiyori:nightmare` 对照旋转与短暂离场 | 在已初始化进程记录实际委托触发次数，应用级每事件一次，未初始化时零次。选择器、活跃 WebView 和后台生成任务保持原约束，独立壳无宿主依赖，未观察到回调时不可写通过 |

### 可核验源码摘录

#### F18-01 · buildDefaultGroupAvatar

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:330-331`

```kotlin
            val avatarBitmap = avatarUri?.let { decodeAvatarBitmap(it) }
            tiles.add(Tile(bitmap = avatarBitmap, label = card?.name ?: "AI"))
```

成员循环把解码结果逐一留在 tiles，九格上限约束张数。应按目标格尺寸核算解码及合成的同时存活量。

#### F18-01 · decodeAvatarBitmap

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:425-428`

```kotlin
                            val assetPath = path.removePrefix("/android_asset/")
                            context.assets.open(assetPath).use { input ->
                                BitmapFactory.decodeStream(input)
                            }
```

本地资源分支用 use 关闭流，但未传采样参数。核对大图时要区分流的寿命与解码像素的寿命。

#### F18-01 · baseCandidates 与 scales

`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:447-452`

```kotlin
                    val maxDim = maxOf(base.width, base.height)
                    val scales = if (maxDim <= 900) {
                        floatArrayOf(1.0f, 1.5f, 2.0f, 0.75f, 0.5f)
                    } else {
                        floatArrayOf(1.0f, 1.25f, 1.5f, 0.75f, 0.5f, 0.35f)
                    }
```

大图分支仍会尝试边长 1.5 倍的候选，仅在识别走到该轮时才增加分配。验收要同时看峰值和识别结果。

#### F18-01 · preview

`apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt:515-518`

```kotlin
    val file = gallery.getOrNull(index) ?: return
    val preview by produceState<android.graphics.Bitmap?>(null, file) {
        value = withContext(Dispatchers.IO) { BitmapFactory.decodeFile(file.path) }
    }
```

预览在 IO 线程直接按路径解图。后续界面高度上限无法限制这次解码，预览采样也不应改动保存原件。

#### F18-02 · CastAvatarCache.cache

`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAvatarCache.kt:29-32`

```kotlin
    private val cache = LruCache<String, Bitmap>(6 * 1024 * 1024)

    fun cached(uri: String): Bitmap? =
        if (uri.isEmpty()) null else cache.get(uri)?.takeIf { !it.isRecycled }
```

直接实例化的 LRU 沿用默认条目计数。读取时排除已回收对象，仍需用不同尺寸图片验证实际字节预算。

#### F18-02 · CastCapsuleImageCache.cache

`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt:127-129`

```kotlin
    private val cache = LruCache<String, Bitmap>(
        maxOf(8 * 1024 * 1024, (Runtime.getRuntime().maxMemory() / 16).toInt()),
    )
```

从进程最大堆换算容量后直接传给 LRU，缺少逐项字节计费。应验证缓存移除不会回收正在绘制的引用。

#### F18-02 · CastCapsuleImageCache.decode

`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt:146-148`

```kotlin
        val side = maxOf(bounds.outWidth, bounds.outHeight)
        if (side <= 0) return null
        val sample = (side / 1024).coerceAtLeast(1)
```

已拒绝无效边长，但 2047 整除 1024 仍为 1。验收应观察解码后的实际长边。

#### F18-03 · image_processing.create

`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1139-1144`

```kotlin
                            val width = args[0].jsonPrimitive.int
                            val height = args[1].jsonPrimitive.int
                            val bitmap =
                                Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
                            val id = UUID.randomUUID().toString()
                            bitmapRegistry[id] = bitmap
```

宽高来自调用参数，先分配 ARGB_8888 再登记句柄。像素预算应在分配前校验，拒绝时保持坐标语义。

#### F18-03 · image_processing.crop

`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1157-1159`

```kotlin
                            val croppedBitmap = Bitmap.createBitmap(originalBitmap, x, y, w, h)
                            val newId = UUID.randomUUID().toString()
                            bitmapRegistry[newId] = croppedBitmap
```

裁切结果无条件分配新 ID。不可变全幅裁切若返回原对象，需要按对象身份合并计费并保留全部借用。

#### F18-03 · image_processing.release

`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1214-1217`

```kotlin
                        "release" -> {
                            val id = args[0].jsonPrimitive.content
                            AppLogger.d(TAG, "Attempting to release bitmap with ID: $id")
                            bitmapRegistry.remove(id)?.recycle()
```

移除一个 ID 立即回收实例。验收需覆盖两个 ID 同指一个对象时的交错释放，别名是否出现仍待设备验证。

#### F18-04 · decodeAssetsBitmap 首次打开

`libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt:146-148`

```kotlin
        var inputStream = context.assets.open(fileNameInAssets)
        return inputStream.use {
            val op = BitmapFactory.Options()
```

use 绑定首次打开的流，后续局部变量赋值不会更换该接收者。

#### F18-04 · decodeAssetsBitmap 再次打开

`libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt:152-156`

```kotlin
            op.inSampleSize = calculateInSampleSize(op, width, height)
            inputStream = context.assets.open(fileNameInAssets)
            op.inJustDecodeBounds = false
            op.inPreferredColorSpace = ColorSpace.get(ColorSpace.Named.SRGB)
            BitmapFactory.decodeStream(inputStream, null, op)
```

采样后重开并解码第二条流，未在这一层给它单独的关闭作用域。正常与异常路径都应核对两次关闭。

#### F18-05 · pendingPermissionCallbacks

`apps/android/src/main/java/com/kiyori/runtime/tools/system/ShizukuAuthorizer.kt:416-419`

```kotlin
            synchronized(stateLock) {
                pendingPermissionCallbacks += onResult
                if (permissionRequestListenerRegistered) {
                    AppLogger.d(TAG, "Shizuku permission request already pending; joining it")
```

多个订阅者共用一次申请，加入列表发生在检查已有监听之前。结果到达后的清理无法缩短等待期间离场闭包的存活时间。

#### F18-05 · requestShizukuPermission 授权回调

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorScreen.kt:757-762`

```kotlin
                                    ShizukuAuthorizer.requestShizukuPermission { granted ->
                                        shizukuRunning = runCatching { ShizukuAuthorizer.isShizukuServiceRunning() }.getOrDefault(false)
                                        shizukuGranted = granted
                                        if (granted) {
                                            if (!state.recording && state.config.access != MonitorAccess.PRIVILEGED) {
                                                monitor.configure(state.config.copy(access = MonitorAccess.PRIVILEGED))
```

授权成功后回调按页面捕获的状态决定配置。延迟返回时须验证页面仍有效且配置代际未变，其他等待者应照常收取结果。

#### F18-06 · KiyoriApplication.onTrimMemory

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:903-908`

```kotlin
        if (level >= android.content.ComponentCallbacks2.TRIM_MEMORY_UI_HIDDEN) {
            ImagePoolManager.trimMemory()
            MediaPoolManager.trimMemory()
        }
        AppLifecycleHookPluginRegistry.dispatchAsync(
            event = AppLifecycleEvent.APPLICATION_TRIM_MEMORY,
```

两个池的直接修剪有 UI_HIDDEN 门槛，插件派发在条件外。核查前台低等级时要分别记录两路处理。

#### F18-06 · qbQuestionImageCache.sizeOf

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:590-594`

```kotlin
private val qbQuestionImageCache =
    object : android.util.LruCache<String, ImageBitmap>(16 * 1024 * 1024) {
        override fun sizeOf(key: String, value: ImageBitmap): Int =
            (value.width * value.height * 4).coerceAtLeast(1024)
    }
```

题库配图已有像素估算上限。此处能证明局部容量约束，分级回调能否到达仍需单独验收。

#### F18-07 · WebToAppRuntime.initialize

`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:24-26`

```kotlin
        val runtime = WebToAppApplication()
        delegate = runtime
        runtime.initializeEmbedded(application)
```

宿主构造并保留嵌入应用委托。需要在该进程核对实际回调接收者和次数，避免重复转发。

#### F18-07 · initializeEmbedded 生成规则

`tools/webtoapp/integration.py:153-157`

```python
    if relative.name == "WebToAppApplication.kt":
        text = replace_once(text, "    override fun attachBaseContext(base: Context) {",
            "    fun initializeEmbedded(host: Application) {\n"
            "        attachBaseContext(com.webtoapp.embedded.WebToAppContext.wrap(host))\n"
            "        onCreate()\n    }\n\n    override fun attachBaseContext(base: Context) {", "application-delegate")
```

生成片段建立上下文并调用 onCreate。仅据这段无法排除已有隐式注册，保留条件性判断，上游和生成件保持只读。

#### F18-08 · StandardFileSystemTools 默认 OCR

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:524-528`

```kotlin
                    withContext(Dispatchers.IO) {
                        val bitmap = android.graphics.BitmapFactory.decodeFile(path)
                        if (bitmap != null) {
                            try {
                                val ocrText = com.ai.assistance.operit.util.OCRUtils.recognizeText(context, bitmap)
```

文件分支在 IO 线程解码后交给 OCR。应在此之前校验输入尺寸，另测识别精度与回收时机。

#### F18-08 · OCRUtils 高质量 URI

`apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt:201-205`

```kotlin
                context.contentResolver.openInputStream(uri)?.use { inputStream ->
                    val originalBitmap = BitmapFactory.decodeStream(inputStream)
                    if (originalBitmap != null) {
                        val result = recognizeTextFromBitmap(originalBitmap, language, quality)
                        originalBitmap.recycle() // 回收从输入流创建的Bitmap
```

高质量路径从流直接构造位图并在识别返回后回收。LOW 分支走 InputImage，不套用本段判断。

#### F18-08 · QrCodeActivity.selectQrImage

`libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt:22-25`

```kotlin
    private val selectQrImage = registerForActivityResult(SelectImageContract()) {
        it.uri?.readBytes(this)?.let { bytes ->
            val bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
            onScanResultCallback(QRCodeUtils.parseCodeResult(bitmap))
```

扫码回调同时涉及完整编码字节和解码位图。应用阅读模块自身的有界读取能力，并用小码与旋转样本检查识别结果。
