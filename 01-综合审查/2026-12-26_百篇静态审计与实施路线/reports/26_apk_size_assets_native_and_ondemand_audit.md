---
id: "26"
wave: 6
title: "静态资产去重、转 WebP 与按需交付深度评估（增量深挖）"
category: "包体瘦身、R8 收缩与三大核心业务域深度打磨"
scope: ["apps/android", "libraries/reader/app", "libraries/webtoapp", "libraries/nightmare", "libraries/mmd", "libraries/mnn", "libraries/shower", "libraries/agent-runtime-contract", "buildSrc", "tools/android", "tools/webtoapp", "tools/nightmare_mobile"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 2
  p2: 5
verification_pending_items: 7
---

# 26 静态资产去重、转 WebP 与按需交付深度评估（增量深挖）

## 1. 审计目标、范围、前置基线与扫描方法

**建议先修工坊示例的离线完整性，再做小图无损试验。** 宿主静态输入中最大的同内容组是三个语言版本各自需要的 Composer 锁文件。首轮只建议把 10 张按资源 ID 读取的图片送入对照实验。没有证据支持删除离线资产、增加下载入口或承诺 APK 减少多少字节。

- 前置报告库 `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:896`、`05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:1805`、`05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:2462`（C7、C05、C07）及 `work/20261226-wave0-perf-apk/plan.md:461`（3.3C）已统计旧 APK 外层 ZIP、同摘要组、图片与 POI。该样本 587,469,119 B，未索引空隙 27,500,562 B。产品 `docs/TODO/android_focus/index.md:13` 后记另一 Debug 样本 547,202,106 B、空隙 0 B。两者均为历史记录，不能把全差额归因于空隙，本篇对空隙、既有 strip 配置与已外置模型均不再计收益。
- 报告库 `10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:72`（E2）与 `work/20261226-blueprint-e-perf-apk/blueprint.md:24–34` 已规定 aapt2、16 KiB、R8、无损和别名边界。此处补上装配前的来源、提取后逻辑路径、类型与更新失败状态。R8 移交 27，既有二进制整改留 E2。
- 两仓 HEAD 与索引相符，产品主分支工作区干净。以下无特别说明的路径相对 `F:\Project\Kiyori`。以 `git -c core.quotepath=false ls-tree -rl HEAD` 取常规 blob，匹配首个精确目录段 `assets`、`res` 或 `jniLibs`，模板内再次出现 res 仍计外层资产。按完整对象 ID 分组，路径数至少 2 为重复组，组内超出一份的源码字节为 `(路径数−1)×blob长度`，含同目录、空文件，未解包归档。以 PowerShell 核物理长度和图片头，用 rg 核 Gradle、生成器、消费代码、许可、契约及反例。二进制定位给全路径、大小和读取处行号，不伪造二进制行号。
- 全部 1,513 个受控路径均可读取。Git 合计 84,460,867 B，物理合计 84,460,956 B。唯一长度差为 `apps/android/src/main/assets/templates/android/gradlew.bat` 的 2,674→2,763 B，`.gitattributes:12` 为 bat 指定 CRLF。以下统一按 Git 字节，宿主对应的工作树长度多 89 B。未运行脚本、构建、测试、转码、联网或设备操作，completed 只覆盖静态审计。

## 2. 现状量化画像与热点分布

### 从物理目录到宿主输入

`settings.gradle.kts:26–60` 映射模块，`apps/android/build.gradle.kts:1487–1496`、`apps/android/build.gradle.kts:1629–1630` 列宿主依赖。直接源集 1,116 项、72,929,275 B，生成器选入的上游受控原件 313 项、5,836,297 B。下表“重复”仅在本行目录内分组，列为组数及参与路径数。XML 重命名或改写、点文件筛选、编译与 overlay 均在此计量之后。

| 模块及实际输入目录 | 装配方式 | 文件数 | Git B | 重复组 / 路径 |
| --- | --- | ---: | ---: | ---: |
| `apps/android/src/main/assets` | 直接 | 380 | 46,266,700 | 11 / 52 |
| `apps/android/src/main/res` | 直接 | 208 | 5,534,115 | 2 / 4 |
| `libraries/agent-runtime-contract/src/main/res` | 直接 | 7 | 20,535 | 0 / 0 |
| `libraries/mmd/src/main/assets` | 直接 | 30 | 68,452 | 8 / 22 |
| `libraries/mnn/src/main/jniLibs` | 直接 | 1 | 3,755,168 | 0 / 0 |
| `libraries/nightmare/src/main/res` | 宿主适配 | 19 | 19,054 | 0 / 0 |
| `libraries/nightmare/upstream/app/src/main/assets` | 生成输入 | 4 | 2,490 | 0 / 0 |
| `libraries/nightmare/upstream/app/src/main/res` | 生成输入，已扣品牌 | 13 | 2,129,609 | 0 / 0 |
| `libraries/reader/app/src/comic/assets` | 并入 main | 5 | 11,461,108 | 0 / 0 |
| `libraries/reader/app/src/main/assets` | 直接 | 99 | 2,793,084 | 1 / 2 |
| `libraries/reader/app/src/main/res` | 直接 | 365 | 1,698,647 | 6 / 12 |
| `libraries/shower/src/main/assets` | 直接 | 1 | 1,306,208 | 0 / 0 |
| `libraries/webtoapp/src/main/assets` | 宿主适配 | 1 | 6,204 | 0 / 0 |
| `libraries/webtoapp/upstream/app/src/main/assets` | 生成输入 | 261 | 3,370,946 | 27 / 86 |
| `libraries/webtoapp/upstream/app/src/main/res` | 生成输入 | 35 | 333,252 | 1 / 2 |
| 全部宿主候选输入 | 跨行重新分组 | 1,429 | 78,765,572 | 56 / 183 |

- 按第一层类型，assets 781 项 65,275,192 B，res 647 项 9,735,212 B，jniLibs 1 项 3,755,168 B。全物理范围 81 组、237 项、超出一份 1,026,041 B，宿主范围 56 组、183 项、834,803 B。其中空 blob 一组 32 项（27 PNG、3 Python、1 ICO、1 .keep），零字节收益。跨类型还有 1 组 17,121 B，故同目录小计不可直接相加。Wave 0 的 APK 组包括依赖与生成物，无法和源码组相减。
- 其余 84 项逐桶闭合。文档与技能样例 9+2，`extensions/apktool/runtime_patch_src/brut/androlib/res` 2 个代码路径，配套 `apps/codex-runtime/src/main/assets` 3，`tools/shower/app/src/main/res` 19，阅读网页开发源 `libraries/reader/modules/web/src/assets` 29，Nightmare 指南 1、品牌 15，WebToApp 上游 debug 1、壳专用 res 3。独立运行时身份见 `apps/codex-runtime/build.gradle.kts:44`，阅读 main 额外接 comic 见 `libraries/reader/app/build.gradle.kts:66–71`。字体开发源与编译后网页同 blob 只计实际输入侧。
- `libraries/nightmare/build.gradle.kts:9–21`、`libraries/nightmare/build.gradle.kts:54–61` 绑定生成任务，`tools/nightmare_mobile/integration.py:163–169` 排除 mipmap 和 brand_logo.png，`tools/nightmare_mobile/integration.py:265–279` 改资源名，`tools/nightmare_mobile/integration.py:291–308` 处理原生输入与许可证。15 项共 199,109 B 不再申报裁减。工坊 `libraries/webtoapp/build.gradle.kts:11–18`、`libraries/webtoapp/build.gradle.kts:34–39` 和 `tools/webtoapp/integration.py:247–292` 处理 main，res 加 wta_。壳 `libraries/webtoapp/shell/build.gradle.kts:106–107`、`libraries/webtoapp/shell/build.gradle.kts:340–347`、`libraries/webtoapp/shell/build.gradle.kts:477` 选 35 项 app res、16 项 PHP 路由与 web_extensions、3 项壳 res，共 54 项 388,301 B，其中 51 项源路径与宿主共享。壳 APK 经 `libraries/webtoapp/build.gradle.kts:69–75` 以 webview_shell.apk 入包，不能再把 54 项加到外包。示例项目也被 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ExportArtifactFilter.kt:40` 排除在导出条目之外。
- 生成与供应链另列。宿主 `apps/android/build.gradle.kts:1380–1409` 注册 4 个 assets、6 个 jniLibs 生成源，另有 `apps/android/build.gradle.kts:1509–1510` 两个 AAR，工坊 `libraries/webtoapp/build.gradle.kts:193–230` 还有 native 生成接线。当前未具备 Office 固定目录、播放器 AAR、local.properties、Debug APK，`.gitignore:51–58` 另有 models、subpack、pets、toolpkg 等；`libraries/terminal` 只有 gitlink `5bbe6bd5ecf55c0101cbfd595a78ae1ea6579dcb`。均不作缺陷或零体积处理。

### 大文件与交付决策

| 源码热点或组 | 文件 / Git B | 真实入口与交付判定 |
| --- | ---: | --- |
| `apps/android/src/main/assets/network/geodata/geoip.dat`、`apps/android/src/main/assets/network/geodata/geosite.dat` | 2 / 16,583,067 + 4,290,986 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:1664–1683` 的 prepareGeodata 固定摘要并复制。保留离线原件及 `apps/android/src/main/assets/network/geodata/NOTICE.txt:8–9` 的 GPL 和不自动更新说明。 |
| `libraries/reader/app/src/comic/assets/manga-vision/detector-v4-s_int8.onnx` | 1 / 11,120,765 | `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaVisionModelRepository.kt:28–32`、`libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaVisionModelRepository.kt:53`、`libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaVisionModelRepository.kt:162` 在本配置有内置模型。保留首次离线复制和第三方声明，不能以存在下载分支为由移出。 |
| `apps/android/src/main/assets/desktop.apk`、`apps/android/src/main/assets/shizuku.apk` | 2 / 6,733,062 + 2,571,773 | `tools/android/export_android.py:54–64` 的 inspect_companions 校验 desktop 身份及版本标记，`tools/android/audit_android.py:506–515` 核对字节及签名。另见 `apps/android/src/main/java/com/kiyori/runtime/tools/system/ShizukuInstaller.kt:22`。无 Kotlin 字面引用不能证明 desktop 可删，保留两套各自协议。 |
| `apps/android/src/main/assets/templates` | 196 / 5,117,483 | 共享 `apps/android/src/main/assets/templates/shared/android-tools/aapt2-arm64-v8a` 单件 4,706,040 B。其余 195 项仅 411,443 B。`apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceUtils.kt:163–171`、`apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceUtils.kt:792–814` 已将单份资产写入两个目标。保留离线模板和既有 Flutter 工作区导出兼容，不恢复跨平台产品开发。 |
| `libraries/mnn/src/main/jniLibs/arm64-v8a/libsherpa-mnn-jni.so` | 1 / 3,755,168 | `libraries/mnn/build.gradle.kts:62` 接线，`apps/android/src/main/java/com/k2fsa/sherpa/mnn/OnlineRecognizer.kt:146`、`apps/android/src/main/java/com/k2fsa/sherpa/mnn/Vad.kt:88` 调用 loadLibrary。与 NCNN 数据模型分开，不移出、不改名。 |
| `libraries/shower/src/main/assets/shower-server.jar` | 1 / 1,306,208 | `libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerServerManager.kt:25–26`、`libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerServerManager.kt:162` 管装载复制。工具工程的图标与宿主模板同源不构成同包双份。 |
| `apps/android/src/main/assets/packages` | 40 / 1,307,468 | 最大 code_runner.js 186,727 B、kiyori_editor.js 144,659 B。白名单 `tools/example_packages/packages_whitelist.txt:1–54` 的 40 个 JS 文件名与此目录一致，余 14 个目录均见 manifest 和 dist/main.js。`apps/android/build.gradle.kts:424–429`、`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateBundledToolPkgAssetsTask.kt:119–137`、`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateBundledToolPkgAssetsTask.kt:190` 生成容器。不得把 54 项再加在 40 上，不推算容器压缩量。 |
| `apps/android/src/main/assets/test` | 3 / 64,717 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaCapabilityProbe.kt:12–14` 的 1.jpg、1.mp3、1.mp4 被 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt:156`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt:188`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt:220` 用于能力探测。保留媒体格式及内容。 |
| `libraries/webtoapp/upstream/app/src/main/assets/sample_projects` | 206 / 1,777,610 | 65 个一级目录，27 组 86 项，重复部分 654,118 B。先研究本地按需展开，保留所有项目与语言。现有外部依赖包另管，不将样例本体改为强联网。 |

### 图片候选与例外全表

按后缀交叉切片。PNG 81 项 1,013,285 B，排除 Flutter 模板 27 个零长占位后，非空 assets 24 项 511,941 B、res 30 项 501,344 B。54 项均有 PNG 签名，逐块读取 IHDR 和块类型，未见 acTL、npTc 或 .9.png，9 项含调色板 tRNS，5 项含 eXIf。该检查不验证 CRC、解码或权利。49 个 JPG 共 1,732,462 B 均有 JPEG 文件头。7 个 GIF89a 共 2,300,546 B，保留动画能力。34 个 WebP 共 426,544 B，11 个 VP8L、23 个 VP8X，后者动画位均未置位。另有 BMP 20 项 62,536 B、ICO 3 项 8,572 B、SVG 1 项 2,403 B，均不进通用转换。

| 非空 PNG 分组 | 数量 / Git B | 尺寸、调用和结论 |
| --- | ---: | --- |
| 浏览器搜索标识 | 9 / 54,159 | `apps/android/src/main/res/drawable-nodpi/ic_kiyori_search_engine_{baidu,sogou,bing,so360,quark,google,brave,yandex,duckduckgo}.png` 为穷举展开式，均 64×64、RGBA。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionSearchEngine.kt:11–65` 是 iconResId 枚举，`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt:561`、`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt:841`、`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt:1142` 用 painterResource。只试同 stem、同 nodpi 无损 WebP，先核品牌许可。 |
| 设置扫码 | 1 / 2,047 | `apps/android/src/main/res/drawable-nodpi/ic_kiyori_settings_header_scan.png`，128×128 RGBA，`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:558`、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:932` 以资源 ID 加载。与上组逐图独立判断。 |
| 宿主其他资源 | 4 / 116,518 | 应用图标 81,688 B、启动前景 21,901 B 涉及 `apps/android/src/main/res/xml/voice_assistant_widget_info.xml:13`、`apps/android/src/main/res/mipmap-anydpi-v26/ic_kiyori_launcher.xml:4` 和 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:491` 资源 URI。两个 `ic_kiyori_settings_header_top_{refresh,search}.png` 共 12,929 B，未定位明确消费者，不删除、不优先转。 |
| 宿主表情 | 2 / 366,441 | `apps/android/src/main/assets/emoji/crying/crying_6.png` 512×503、199,965 B 及 `apps/android/src/main/assets/emoji/confused/confused_5.png` 512×494、166,476 B 均 RGBA 且 sRGB。仅在旧文件、备份、分类和 MIME 回归过关后做第二组对照。 |
| 宿主模板 | 8 / 18,642 | Flutter 的 web 与 Android 预置名称是导出项目路径。保留原格式，见 `apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceUtils.kt:761–784` 的递归枚举。 |
| 阅读 | 11 / 83,013 | EPUB 和网页 8 项按路径保留。res 的 image_cover_default.png 600×900、14,151 B 含 gAMA、sRGB、pHYs，`libraries/reader/app/src/main/java/io/legado/app/model/BookCover.kt:98`、`libraries/reader/app/src/main/java/io/legado/app/model/BookCover.kt:107` 作为缺省封面，暂缓。image_legado.png 和 image_loading_error.png 均 tRNS。另有 14 项 bg 共 1,028,505 B，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ReaderTextBackgroundLoader.kt:109–110` 按 bg/ 相对路径解析，保留羊皮纸2.jpg 等旧名，不二次有损。 |
| 工坊 | 19 / 372,465 | 6 个 contact_icons 和 13 个 res。最大 `libraries/webtoapp/upstream/app/src/main/res/drawable-nodpi/about_avatar.png` 432×432 RGB、150,448 B，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AboutScreen.kt:604` 有引用，入口可达性未证。涉及上游锁、生成前缀和壳复用，暂缓全部转换。 |

## 3. 制度性与根因诊断

**文件相同和读取契约相同是两个条件。** 现有打包检查擅长校验独立 APK、来源摘要和原生协议。消费端还依赖目录枚举、分类、语言、drawable 与 mipmap 的区别、运行期可写副本以及压缩方法。比如 `libraries/webtoapp/upstream/app/src/main/assets/contact_icons/docs.png` 和 `libraries/webtoapp/upstream/app/src/main/res/mipmap-xxhdpi/ic_launcher.png` 共用 blob `fa2e3c69a5480437962996c5e91b6cb58d01dd09`，但前者是资产路径，后者经资源编译且进入壳。两个阅读 favicon.ico 分处 web 与 web/vue，同内容的 drawable 和 mipmap 启动图也有独立资源类型。只按哈希删文件会跨越这些边界。

**生成前的来源校验与提取后的完整性检查各管一段。** `docs/doc-src/contracts/webtoapp_packaging.md:6–9`、`docs/doc-src/contracts/webtoapp_packaging.md:68–73` 规定来源锁与真实依赖，`tools/webtoapp/test_integration.py:88–107` 检查语言锁和退役共享包。生成器完成后，前端与其他示例的提取有不同缓存条件，缺少逐项目、逐路径清单来判定安装完成。既有 `CONTEXT.md:59` 确认工坊拥有项目与打包，修正应落在工坊内，不让主进程或 UI 额外记录“已安装”。

**按需交付要拆分为按需复制、可选依赖更新、首次获取。** 模板与阅读模型已有本地按需复制。只有工坊现存的可选依赖缓存适合先加强更新流程。工具脚本有执行和注册语义，`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1304–1318` 的 scanAssetPackages 分流 JS 和容器；`ci/test/test_toolpkg_sync.py:86–99` 已校验源副本。不得用模型下载机制替换可执行内容的分发。Sherpa 只提供验证顺序和租约参考，不能成为第三方包的另一个所有者。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F26-01` | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt:50–104`，ensurePack | 新摘要触发先删旧再下载，断网可能失去原有可用包。无清单时任一文件即可被当作缓存。 | 下载、校验、发布共用正式目录 | 高 | 需兼容设计 |
| `F26-02` | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:53–76`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt:65–89`，extractSampleProject | 子文件复制失败可能仍写版本并返回成功，冻结版本下前端旧缓存还可能掩盖资源更新。 | 成功条件未绑定内容完整性 | 高 | 需兼容设计 |
| `F26-03` | P2 | `libraries/webtoapp/source-patches.json:85`、`libraries/webtoapp/source-patches.json:95`、`libraries/webtoapp/source-patches.json:105`，composer.lock；`tools/webtoapp/integration.py:247–292`，prepare | 三语言完全相同的锁文件逐路径装配，存在单份存储、本地恢复三路径的候选。直接少发路径会丢失依赖锁。 | 生成端沿用全树，缺少显式映射 | 中 | 需兼容设计 |
| `F26-04` | P2 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionSearchEngine.kt:11`，iconResId；`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:558`，KiyoriSettingsHeaderAction | 找到 10 张通过资源 ID 读取的优先试验图，合计 56,206 B。格式或包内净差未经验证。 | 缺少逐图、逐变体准入证据 | 低 | 否 |
| `F26-05` | P2 | `apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:309–335`；`libraries/mmd/src/main/cpp/android/AndroidAssetSupport.cpp:115–130`，ResolveBuiltinAssetPath | 同表情双分类、双目录 toon 纹理不能按摘要直接消除。表情转码还影响新副本后缀。 | 名称、分类和内容混合计量 | 中 | 需兼容设计 |
| `F26-06` | P2 | `apps/android/build.gradle.kts:1380–1409`，addGeneratedSourceDirectory；`libraries/webtoapp/shell/build.gradle.kts:340–347`，syncShellRuntimeAssets | 源码、生成物、壳、传递依赖和配套包分属不同装配面，目录榜会漏算 native 或重复记账。 | 缺少跨阶段路径与消费者对账 | 中 | 否 |
| `F26-07` | P2 | `apps/android/build.gradle.kts:1211–1222`，bundleSherpaSttModel；`apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:110–149`，FILES、TOTAL_BYTES | 构建注释约 125.6 MiB，七项合计 141,346,210 B，约 134.8 MiB。引用注释可能错误估算可外置容量。 | 重复维护静态容量数字 | 低 | 否 |

### F26-01 共享包更新窗口

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:188–213` 只为 python-fastapi 的 .pypackages 和 go-gin 的 vendor 接入共享包。目标存在内置包时优先复制，其他情况才调 ensurePack。上表 65 个目录中未见两个 shared 目录，父仓也未跟踪 sample-bundles 归档，故不以类注释中的历史大小计算收益。外部准备和 APK 实际内容待核。Django、Flask、Echo、Fiber 的旧归档已停用，不可重新接入。

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt:55–71` 先查目录含任一文件，清单不可得或缺对应条目时同走 info 为空分支，未核对完成标记。在线有记录时会比对缓存 SHA，新下载也传入期望 SHA 并用 SafeZip 解压（74–101 行），已有保护应保留。问题出在下载前删除目录、解压后才写 marker。刷新失败可能丢旧版，进程中断后未完成目录可能在无清单时被复用。是否经过缓存命中、是否影响实际用户取决于现场。不得把正式撤回、无网络与损坏混为“继续使用”，也不扩展既有在线安装路径。

### F26-02 示范项目复制不完整仍可报告成功

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt:101–109` 取安装版本码，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt:124–146` 在递归函数中记录异常后返回。外层可继续写 .version，读取只核入口非空和版本相等。实际调用在 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateFrontendAppScreen.kt:267`。因此入口成功而 CSS 或锁缺失时，有持续命中条件。应用冻结为 1，不能靠提高版本码刷新。

另一分支 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:87–99` 已混入 SAMPLE_CONTENT_VERSION 和安装更新时间，并在 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:122–178` 尝试补足隐藏资产，但 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:104–127` 的递归复制也只记异常，外层缓存仅需存在非 .version 项。三处 .vitepress/config.json 要在成包后复核，不能假定隐藏路径一定可列举。两支均先删输出再写，若该目录被编辑，直接强刷还可能覆盖用户更改。只对确认归属的可再生副本执行更新，保持原有已编辑工作区不变。

### F26-03 至 F26-07 的反证与决策条件

- F26-03 的 `libraries/webtoapp/upstream/app/src/main/assets/sample_projects/php-laravel/composer.lock` 与相邻 php-laravel-en、php-laravel-ar 的同名文件均为 blob `e39c11a69d036592772ac7abfd5bc85be045942a`，每项 292,121 B，超出一份 584,242 B。三个 composer.json 长度 298、295、303 B，不能合并。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/php/PhpSampleManager.kt:14`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/php/PhpSampleManager.kt:46` 依语言拼项目 ID 后委托提取。只在生成副本中试验，锁定上游绝不删。前端三个默认项目根与 dist 的 index.html 分别成对相同，但编辑和预览依赖不同路径，均保留。
- F26-04 优先清单的直接引用已证，品牌再编码和再分发权未逐件确认，未获证明的图片仅离线评估，保留原件和来源。应用图标、入口预览、NinePatch、色彩元数据、动画、WebView 路径与空文件均不套用批量规则。
- F26-05 的 53 个表情中含 31 JPG、7 GIF、13 WebP、2 PNG。`apps/android/src/main/assets/emoji/happy/happy_4.webp` 和 `apps/android/src/main/assets/emoji/miss_you/miss_you_1.webp` 同为 17,438 B。仓库 `apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:44` 支持 WebP，`apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:321–335` 以 UUID 加扩展名复制并登记分类。丢一条路径会丢一条默认项，同时保留两种格式又会增加默认项。MMD 的 20 个 BMP 共 7 组，超出一份 40,646 B，toon07–10 跨两目录 8 项同内容。`libraries/mmd/src/main/cpp/Saba/GL/GLTextureUtil.cpp:441–442` 经解析器读取，显式 @mmd_builtin/ 与普通 toonNN.bmp 分支不同，`libraries/mmd/UPSTREAM_SABA_VIEWER_MAPPING.md:66` 保留原目录。收益有限，保留全部物理路径。
- F26-06 的两组三份相同许可文本分别为 35,149 B 的 GPL 和 11,357 B 的 Apache。不同组件随附义务分开，全部保留。如 `apps/android/src/main/assets/local_image/licenses/NOTICE.txt:6–14` 同时指向非商业授权和 GPL，`libraries/nightmare/upstream/LICENSE:1` 有非商业限制，`tools/webtoapp/integration.py:331` 另写入工坊许可。不得因文本相同合并路径或将上游代码许可直接扩展到第三方标识。
- F26-07 以 `docs/doc-src/contracts/speech_transcription.md:24–29` 为边界。`apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSpeechProvider.kt:146–161` 先租约、再已安装、再定制内嵌，否则明确缺模型。模型 owner `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:167–186` 快查长度和内置名称，`apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:374–377`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:626–674` 在下载和导入核 SHA，`apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:677–684`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:717–733` 为逐文件移动并处理不支持原子移动的情形。不能将其描述成整目录事务，也不能把清单字节换算为压缩包节省。

## 5. 分阶段打磨与重构方案

以下工单仅建议后续实施，不新增功能。各单写集互斥，引用其他文件均只读，工坊涉及同一补丁清单的内容归一张单。新文件均为提案。

### Phase 1 低风险快赢

- **26-A · F26-06，构建维护者。** 仅新增 `tools/android/check_asset_inventory.py`、`ci/test/test_asset_inventory.py`。设计 `compare_inputs(source, merged, apk, nested) -> InventoryDiff`，分阶段列 sourceSet、逻辑路径、内容摘要、容器、压缩方法、所有者和保护理由。并入既有实包审计流程前先只报差异，缺输入明确标未知。收益是分离重复、遗漏与独立包。回滚只撤检查器和夹具。
- **26-B · F26-07，构建配置维护者。** 唯一写集 `apps/android/build.gradle.kts` 的模型容量注释，去掉手写容量，指向 FILES 与 TOTAL_BYTES。保持 bundleSherpaSttModel、ignoreAssetsPattern、noCompress、ABI 和签名配置原样。与 27 及 E2 对该文件串行合入。不改变默认包。回滚仅还原注释。
- **26-C · F26-04，浏览器与设置资源维护者。** 独占第 2 节穷举的 9 张搜索图和 1 张扫码图，及同目录同 stem 的 .webp 目标。授权、无损像素、密度、渲染和实际压缩载荷全部通过才按单图替换。不可并存同名资源或手改 R 常量。不改 Manifest。回滚逐图恢复原 PNG 并撤对应 WebP。

### Phase 2 核心治本

**26-D · F26-01、02、03，WebToApp 维护者。** 唯一写集如下，保留原始快照清单、许可证、上游原始哈希和三份原始锁。

- `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt`
- `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt`
- `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt`
- `libraries/webtoapp/source-patches.json`、`tools/webtoapp/integration.py`、`tools/webtoapp/test_integration.py`
- 拟增 `libraries/webtoapp/src/test/java/com/webtoapp/core/sample/SampleDeliveryContractTest.kt` 和 `libraries/webtoapp/src/main/java/com/webtoapp/core/sample/SampleContentVerifier.kt`。

1. 先修共享包。将清单结果区分有效、明确缺项、不可达、解析失败。按 packName 串行协调刷新、读者与 clearPacks，下载至同文件系统临时目录，保留 SafeZip 和既有下载校验，复核有效长度、摘要及必需子树。无有效来源记录不发布。先写完整标记再切换当前代，读者释放后才清理旧代。清单不可达时仅依原有离线规则重用已验证且匹配的代，明确缺项或损坏不报已就绪。不自动换源或用旧内容冒充更新成功。旧安装缺可信标记先保留，不能核实则通过现有错误链说明不可用。
2. 再统一完整性判据。拟设无状态 `verifySample(root: File, entries: List<SampleEntry>): Result<Unit>`，由生成器按已有项目 ID 列必需路径、长度、SHA-256 和内容修订摘要，区分可选依赖和必需样例。两个既有提取入口仍负责各自业务，递归失败传出，取消继续抛出，先在临时目录核验，成功后再发布 .version 与内容摘要。缓存命中也要核必需项，不依赖产品版本号刷新。用户改过的目录不得当缓存强删。保持旧路径可读，旧目录无法确认可再生性时停更并明确报告。
3. 最后才试锁文件本地去重。在 `tools/webtoapp/integration.py:248` 的 audit 成功后，验证三条受控路径完全同摘要，生成副本仅存默认语言那一份及显式映射；按项目提取时必须恢复该语言目录的 composer.lock。若发现原始路径直读、内容分叉、旧生成目录留下同名文件、锁依赖不匹配或整体成包无净收益，取消本实验，保留三份。不得从其他语言猜测丢失文件。现有三份源文件和三语独立 composer.json 永不改写。
4. 所有上游实现差异按 `tools/webtoapp/integration.py:76–95` 登记受审来源、原哈希、补丁摘要和理由。分步骤验收，优先回退第 3 步，重新生成全量目录和同版提取代码，再分别回退 2、1 步。回退前核对旧版可读路径和最后完整副本，保留用户目录，不用删除全部缓存解决兼容。

### Phase 3 长尾清债

**26-E · F26-05，表情及 MMD 维护者。** 独占第 2 节两张表情 PNG 和同目录同 stem 的 WebP 实验件，拟增 `apps/android/src/test/java/com/kiyori/data/repository/BundledEmojiAssetContractTest.kt`、`ci/test/test_mmd_asset_paths.py`。先固定分类、文件数、UUID 副本、MIME、重置与旧备份恢复，再逐图做无损对照。不迁移用户副本。重复 WebP、MMD、着色器只加路径夹具，不动资产和 C++。失败恢复 PNG，已有用户文件仍由 CustomEmojiRepository 读取。此阶段不扩展到下载示例本体、可执行工具、模型或模板。

## 6. 兼容性、风险与红线核对表

| 边界 | 不可变项与准入条件 | 拒绝或回滚条件 |
| --- | --- | --- |
| 产品与平台 | 自有 APK 及辅助 APK 固定 0.1.0 / 1，保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal。原生 Kotlin、Compose、现有 Rust/JNI，`apps/android/build.gradle.kts:459`、`apps/android/build.gradle.kts:498–500`、`apps/android/build.gradle.kts:518`。 | 身份、签名、ABI、最低 API 或安装覆盖变化即停。 |
| 唯一状态所有者 | WebToApp 持有项目与依赖，SherpaSttModels 持有模型，PackageManager 持有扫描注册，CustomEmojiRepository 管理默认副本。UI 和 AI 工具只消费。 | 第二份已安装状态、隐式联网、掩盖失败或误覆盖用户编辑均拒绝。 |
| 模块与进程 | :reader 不依赖 :app，:nightmare 原版 MainActivity、HarnessViewModel、执行器和命名空间不动。:webtoapp:shell 独立，模板缺失明确失败，绝不用宿主替代。libraries/terminal 只核父仓引用。 | 导出物出现宿主组件或跨进程私有状态被共享即退回原生成链。 |
| 离线与 native | Office、Ubuntu、FFmpeg、ONNX、Mihomo、MNN、aapt2、Shower、桌面及 Shizuku、全语言资源和许可证随原渠道保留。`apps/android/build.gradle.kts:625–629` 禁语言拆分，`apps/android/build.gradle.kts:639–653` 保护原生字节，`apps/android/build.gradle.kts:1206–1209` 保护 Office mmap 的 STORE。 | 不批量 strip、压缩、改后缀、替换原始工具或修改签后包。漏文件、变 method、校验失败或隐式依赖网络则恢复原输入。 |
| 兼容、持久化与文档 | 不动 `apps/android/src/compatibility/`、AIDL、JNI、native 协议、历史路由、`.operit/config.json`、BuildConfig.OPERIT_MARKET_COMPAT_VERSION、数据库、ObjectBox 版本和 UID 备份。保留 `apps/android/libs/office-runtime-arm64`、`local.properties`、`work/`、`docs/TODO/history/`、根双语 README 和许可原文。 | 暂存协议不可要求数据库迁移、丢旧资源 URI 或清除现场。缺授权、输入或回退证据时维持原交付。 |

## 7. 防退化制度与自动化守卫设计

- **26-A/B** 对应 F26-06、07。将 Git 同内容、生成输出、资源表、APK 项和嵌套容器分栏，跨容器只看来源关系；最终按外层 ZIP 每条 compress_size 计一次，单列头、签名、对齐和空隙。允许有理由的同摘要异路径，拒绝未登记的关键条目缺失、同逻辑路径多来源冲突、压缩方式或 ABI 漂移。空占位、隐藏文件、CRLF、资源别名、同名异内容、不同 ZIP method 和壳嵌套各建夹具。保留 `apps/android/src/test/java/com/kiyori/runtime/api/speech/SherpaSttModelsTest.kt:16–23` 已有 7 项、精确容量和摘要断言。
- **26-C/E** 对应 F26-04、05。白名单键为模块、资源类型、限定目录、stem 与来源授权记录。检查真实头、尺寸、色彩、动画、NinePatch 和 MIME。每张解码到同一色彩空间，对照非预乘 RGBA 和透明边界，拒绝颜色漂移、额外默认项或旧路径不可读。保存资源名到解析值的对应关系，不能依赖跨构建数字 ID 恒定。MMD 两目录每个逻辑名都要能独立打开。
- **26-D** 对应 F26-01–03。以本地清单和临时目录模拟无网、撤回、半包、同长度错误内容、磁盘满、取消、两读一写以及清理竞争。读者只能见完整代。三语言示例的输出集合与原路径、摘要逐个比较，含空文件和隐藏目录。把复制异常、同版覆盖、入口仍在但 CSS 缺失、语言锁分叉设为反例。沿用 `tools/webtoapp/test_integration.py:56–107` 的来源和锁检查，不以修改基线绕过。任何实包收益都要扣除映射、清单、代码及壳变化成本。

## 8. 后续实测与 `verification_pending` 清单

以下命令仅供后续具备完整固定输入的开发环境串行执行。以产品根目录为工作目录，标准 Debug 与每个单变量候选使用独立干净输出，记录提交、输入摘要、变体、ABI、工具链和签名身份。拟增测试需先随工单落地。本轮均未执行。

| 验证单元 | 状态 | 建议命令与场景 | 通过判据 |
| --- | --- | --- | --- |
| V26-01 | verification_pending | F26-01，`./gradlew.bat :webtoapp:testDebugUnitTest --tests "*SampleDeliveryContractTest*" --no-daemon`，以本地夹具注入清单故障、校验失败、中断和并发清理。 | 旧完整代不提前消失，未完成目录不可读，撤回与断网有区别，失败可见，清理不伤在用读者。 |
| V26-02 | verification_pending | F26-02，`./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后在隔离测试机以 `adb install -r build/android/app/outputs/apk/debug/app-debug.apk` 做同版本覆盖，预置前端与其他示例完整、局部缺失及编辑过的目录。 | 内容修订能被识别，失败不写完成状态，旧编辑不被删除，离线打开原可用样例，隐藏资产路径完整。 |
| V26-03 | verification_pending | F26-03，`./.venv/Scripts/python.exe -B tools/webtoapp/test_integration.py`，再串行 `./gradlew.bat :webtoapp:shell:assembleRelease :app:assembleDebug --no-daemon`，逐一提取三语 Laravel 并核导出模板。 | 源锁仍有三份，展开字节、清单和语言说明与对照一致，壳无宿主及样例目录。计入映射和代码后同口径实包无净收益即撤实验。 |
| V26-04 | verification_pending | F26-04，分别执行 `./gradlew.bat :app:assembleDebug --no-daemon` 和 `aapt2 dump resources build/android/app/outputs/apk/debug/app-debug.apk`，核对 10 个资源及 API 26 与较新设备的深浅色、缩放和低内存渲染。 | 逐图授权明确，类型、名称、密度、像素、透明边缘与交互一致，记录解码耗时、峰值和 ZIP 实差。无稳定净改善保留 PNG。 |
| V26-05 | verification_pending | F26-05，`./gradlew.bat :app:testDebugUnitTest --tests "*BundledEmojiAssetContractTest*" --no-daemon`、`./.venv/Scripts/python.exe -B -m unittest ci.test.test_mmd_asset_paths`，再离线恢复旧备份、重置分类、真机装载两类纹理引用。 | 默认项共 53 条且分类不变，旧副本、透明和动画正确，20 个纹理路径及渲染均有效。 |
| V26-06 | verification_pending | F26-06，`./.venv/Scripts/python.exe -B tools/android/check_android_mode.py build/android/app/outputs/apk/debug/app-debug.apk --show-gaps`，再用 `./.venv/Scripts/python.exe -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 <受控证书摘要>`，另跑拟增 `./.venv/Scripts/python.exe -B -m unittest ci.test.test_asset_inventory`。 | 分别交付源码、合并、依赖、内外包和安装副本账目。签名、16 KiB、原生依赖、桌面校验、Office STORE、工具发现及断网首次打开逐项通过。历史空隙不计入新收益。 |
| V26-07 | verification_pending | F26-07，`./gradlew.bat :app:testDebugUnitTest --tests "*SherpaSttModelsTest*" --no-daemon`，另在已备齐合法权重的隔离目录分别构建默认及 `./gradlew.bat :app:assembleDebug -Pkiyori.bundleSherpaSttModel=true --no-daemon`。 | 七项 141,346,210 B 和校验值一致。默认包不含权重且缺模型提示明确，定制包可离线，导入、恢复、取消和租约不回退，MNN JNI 均在。 |

### 可核验源码摘录

#### F26-01 · ensurePack 的缓存门槛

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt:55-56`

```kotlin
            val cacheUsable = payloadDir.isDirectory &&
                payloadDir.walkTopDown().any { it.isFile }
```

无清单分支在 58–63 行复用这一条件。目录里有文件无法证明离线包完整，验收要覆盖残留单文件。

#### F26-01 · ensurePack 的更新顺序

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt:71-74`

```kotlin
            packDir.deleteRecursively()
            packDir.mkdirs()
            val zipFile = File(packDir, "$packName.zip")
            val downloaded = DependencyDownloadEngine.downloadFileWithFallback(
```

79–81 行有新包摘要校验，下载失败时旧目录已被清理。26-D 的上游直接写集由 48-C/W028 撤销，仅在许可的嵌入适配层检验保留已核旧代，不改上游或来源锁，超界仅交负例。

#### F26-02 · copyAssetFolder 的子项异常

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:124-126`

```kotlin
        } catch (e: Exception) {
            AppLogger.w(TAG, "复制文件失败: $assetPath", e)
        }
```

递归复制分支记录异常后可正常返回。73–79 行随后仍可能写版本并返回成功，须以缺失必需项时不得发布为判据。

#### F26-02 · extractSampleProject 的前端缓存命中

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt:72-76`

```kotlin
            if (!forceRefresh &&
                outputDir.exists() &&
                cachedEntry.exists() &&
                cachedEntry.length() > 0L &&
                cachedVersion == currentVersion) {
```

非空入口和应用版本相同不能排除资源修订变化。26-D 按 48-C/W028 仅评审许可适配，保留 0.1.0/1，不更改上游、来源锁或既有补丁清单，超界停在负例。

#### F26-03 · prepare 的路径枚举

`tools/webtoapp/integration.py:258-263`

```python
    for p in sorted(src.rglob("*")):
        if not p.is_file() or p.name == "AndroidManifest.xml":
            continue
        relative = p.relative_to(src)
        if relative.parts[0] not in {"java", "res", "assets", "proto"}:
            continue
```

资产逐路径纳入，292 行按相对路径写出。三份 composer.lock 的内容相同只支持估算重复量，任何许可范围内的生成侧试验仍须离线按三条路径逐字取回，不改来源锁。

#### F26-04 · WebSessionSearchEngine.iconResId

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionSearchEngine.kt:9-12`

```kotlin
    val displayName: String,
    private val searchUrlPrefix: String,
    @DrawableRes val iconResId: Int,
) {
```

该字段绑定 drawable 身份，17 行实例传入资源 ID。仅在许可核清后按实际密度与主题复验显示和包内净差。

#### F26-04 · KiyoriSettingsHeaderAction 的扫描入口

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt:558-558`

```kotlin
                    KiyoriSettingsHeaderAction(R.drawable.ic_kiyori_settings_header_scan, "扫一扫", KiyoriIconRole.SCANNER, onOpenScanner)
```

设置入口也直接传入 drawable。源图大小只用于筛选，不承诺包体收益。

#### F26-05 · CustomEmojiRepository 的文件名和来源

`apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:321-324`

```kotlin
                    val targetFileName = "${UUID.randomUUID()}.$extension"
                    val targetFile = File(targetDir, targetFileName)

                    context.assets.open("$emojiAssetsDir/$category/$fileName").use { input ->
```

分类参与资产定位，扩展名进入新副本名，330–335 行逐项登记。验收应核两个分类的独立项及已有记录。

#### F26-05 · ResolveBuiltinAssetPath 的 toon 映射

`libraries/mmd/src/main/cpp/android/AndroidAssetSupport.cpp:122-127`

```cpp
    if (basenameLower.size() == 10 &&
        basenameLower.rfind("toon", 0) == 0 &&
        basenameLower.substr(6) == ".bmp" &&
        std::isdigit(static_cast<unsigned char>(basenameLower[4])) &&
        std::isdigit(static_cast<unsigned char>(basenameLower[5]))) {
        return "mmd_common_toon/" + basenameLower;
```

普通名称会重定向，117–119 行另有显式路径。两条加载路径均需保留，不能凭相同摘要删文件。

#### F26-06 · variant 的 assets 与 jniLibs

`apps/android/build.gradle.kts:1390-1395`

```kotlin
        assets.addGeneratedSourceDirectory(prepareOfficeRuntime) { it.assetsDirectory }
        assets.addGeneratedSourceDirectory(prepareRealSrRuntime) { it.assetsDirectory }
        val jniLibs =
            requireNotNull(variant.sources.jniLibs) {
                "Android variant ${variant.name} does not expose a JNI libs source directory."
            }
```

办公与超分的资产另行生成，1408–1409 行再挂接原生库。分变体按最终路径核对两面，缺少本机输入不判缺陷。

#### F26-06 · syncShellRuntimeAssets 的独立输入

`libraries/webtoapp/shell/build.gradle.kts:340-345`

```kotlin
    from("../upstream/app/src/main/assets") {

        include("php_router_server.php")

        include("web_extensions/**")
    }
```

独立壳筛选特定资产，和宿主分别对账。保持壳独立和各自许可路径。

#### F26-07 · kiyori.bundleSherpaSttModel 的默认值

`apps/android/build.gradle.kts:1211-1213`

```kotlin
    // Sherpa NCNN 语音模型（~125.6 MiB）已改为按需下载/离线导入，默认不打入首包 APK（可经 -Pkiyori.bundleSherpaSttModel=true 显式内嵌）。
    val bundleSherpaSttModel =
        providers.gradleProperty("kiyori.bundleSherpaSttModel").map { it.equals("true", ignoreCase = true) }.getOrElse(false)
```

容量注释和打包开关应分开读。默认关闭，仍需保留显式内嵌与离线导入。

#### F26-07 · SherpaSttModels.TOTAL_BYTES

`apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:148-149`

```kotlin
    val FILES_BY_NAME: Map<String, SherpaSttModelFileSpec> = FILES.associateBy { it.name }
    val TOTAL_BYTES: Long = FILES.sumOf { it.bytes }
```

按 110–146 行七项求和为 141,346,210 B，约 134.8 MiB。该数衡量清单原始字节，不能替代 APK 压缩后净差。
