---
id: "09"
wave: 2
title: "预测性返回（Predictive Back）与全仓 Back 仲裁审计"
category: "UI 规范盲区、Design Token、现代 Android 交互体验"
scope: ["apps/android", "apps/codex-runtime", "apps/antigravity-runtime", "libraries/reader", "libraries/nightmare", "libraries/webtoapp", "settings.gradle.kts", "tools/webtoapp", "tools/nightmare_mobile", "tools/shower"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-a-subprocesses-fusion"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 3
verification_pending_items: 8
---

# 09 预测性返回（Predictive Back）与全仓 Back 仲裁审计

[范围](#1-审计目标范围前置基线与扫描方法) · [画像](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [实施](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [验收](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

以 `CONTEXT.md:139` 不变量 #4 和 `docs/doc-src/contracts/product_shell.md:51–56`、`docs/doc-src/contracts/product_shell.md:303` 为准。对一次 Back 追问三个问题。当前焦点窗口和可见页面是谁？最上层允许做哪一个动作？手势取消、窗口被替换或异步确认晚到时，谁仍有权提交？保留既有方向、动画偏好与退出产品语义，不新增产品功能。优先封住旧页面、旧窗口和旧手势的提交机会，再替换事件入口。

**增量边界。** 报告库 `03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:1086`、`03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:3018` 与 `work/20261226-wave0-ui-audit/plan.md:373`、`work/20261226-wave0-ui-audit/plan.md:563` 已覆盖工坊保存条、记忆表单及 Back 验收提示。`10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md:34` 与 `work/20261226-blueprint-d-ui-gaps/blueprint.md:86` 划清外观施工范围。`10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:445`、`work/20261226-blueprint-a-subprocesses/blueprint.md:889` 负责工坊宿主插槽与调用闭包。本篇只增补输入注册、事件转发、进度撤销与提交身份，不再派发外观工单。以下未注明报告库的路径均相对产品根。

**静态口径。** 依 `settings.gradle.kts:26–60` 的 18 个 Gradle ID，逐个核对生产源码、源集别名与清单。PowerShell 读取 XML 的 activity 节点、application 属性、别名、移除标记，另查生成规则。用 rg 扫全仓 Kotlin/Java 的 `\b(BackHandler|PredictiveBackHandler|NavigationBackHandler)\s*[({]`，复查完全限定名、导入别名、包装器、`onBackPressedDispatcher`、`OnBackInvoked`、`KEYCODE_BACK`、Dialog、手势取消和回调清理。按文件路径去重，逐行计调用。排除测试断言、注释、导入、资源模板、脚本中的代码文本、模拟按键发送端。另查测试与 CI 作为反证。终端子模块只见父仓边界。未生成、编译或运行任何代码，以下数量不代表同时注册、合并 APK、系统手势覆盖率或已复现故障。

## 2. 现状量化画像与热点分布

### 模块与调用面

统计源目录中存在的 Kotlin/Java 文件和调用，包含上游输入，不把同一文件供两个产物使用算两遍。命中文件为三种处理器的并集。`NavigationBackHandler` 直接调用为 0，不能据此推断 Navigation 3 内部没有使用它。

| 模块或源集 | 文件分母 | 命中文件 | BackHandler | PredictiveBackHandler |
| --- | ---: | ---: | ---: | ---: |
| :app 的 src/main/java | 2447 | 103 | 117 | 0 |
| :app 的 src/compatibility | 215 | 3 | 3 | 0 |
| :reader 的 app/src/main | 1971 | 33 | 28 | 6 |
| :reader:book、:reader:rhino | 78 + 35 | 0 | 0 | 0 |
| :nightmare 自有 src/main、foxlet/foxlet/src/main | 16 + 19 | 0 | 0 | 0 |
| :nightmare 上游 app/src/main | 216 | 4 | 4 | 0 |
| :webtoapp 自有 src/main | 32 | 4 | 4 | 0 |
| :webtoapp 上游 app/src/main、src/google | 843 + 12 | 13 | 16 | 0 |
| :webtoapp:shell 上游 shell/src/main 自有输入 | 5 | 0 | 0 | 0 |
| :codex-runtime、:antigravity-runtime、:agent-runtime-contract | 8 + 10 + 7 | 0 | 0 | 0 |
| :dragonbones、:mnn、:llama、:mmd、:fbx、:showerclient、:quickjs | 3 + 10 + 3 + 4 + 4 + 14 + 4 | 0 | 0 | 0 |
| 17 个可读模块所列源集合计 | 5956 | 160 | 172 | 6 |
| :terminal | 不可见 | 未计 | 未计 | 未计 |
| 工程外工具 tools/shower/app/src/main，另计 | 27 | 0 | 0 | 0 |

主应用 main 的 feature 占 82 文件 / 92 处，app 14 / 16，integration 5 / 7，ui 2 / 2。热点有 `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostAiChatActivity.kt:118`、同文件 231、396 的三处，分别管模型配置、面板和抽屉。不能把调用数直接当成争抢数。另有 11 个 `KiyoriSheetBackHandler` 调用，分布于导航器和五个浏览器文件，四个集中在 `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:357–367`。包装器只有在没有注册表时才直接挂 Back，计入上表的只有其实现处。

源集有三处容易重复或遗漏。① `tools/webtoapp/integration.py:22–42`、`tools/webtoapp/integration.py:264–271` 跳过同名上游替换件，上游 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt:161` 在 16 处中，宿主只应使用 `libraries/webtoapp/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt:206`，按显式跳过规则静态扣除后为 15 + 4 处。② `libraries/webtoapp/shell/build.gradle.kts:202–221`、`libraries/webtoapp/shell/build.gradle.kts:478–484` 另取共享源码，例如 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/MultiWebShellMode.kt:930` 和 1280 的两处，壳自有零命中不等于壳无拦截。③ `libraries/nightmare/build.gradle.kts:54–61` 使用生成源，`tools/nightmare_mobile/ui_adaptation.py:153`、`tools/nightmare_mobile/ui_adaptation.py:417–419`、`tools/nightmare_mobile/ui_adaptation.py:698` 有抽屉改写、删除重复拦截和日志回调代码。原始四处只作输入量，最终数待查生成物。

### 逐窗口清单与实际消费点

共 27 份名为 AndroidManifest.xml 的文件。下表按应用边界归并，括号内为声明数。主 APK 自有输入中 29 + 16 + 1 + 15 = 61 个 activity 节点，扣除移除指令后 60 个候选，其中 33 个按宿主 true 推导，27 个显式或生成 false。别名、单独 APK、工具工程、依赖注入的额外组件均不加入 60。未核过合并清单前不得宣称为最终安装值。

| 清单与覆盖 | Activity 逐项归组 | 注册、转发或退出语义 |
| --- | --- | --- |
| `apps/android/src/main/AndroidManifest.xml:116` 默认 true，137–197（7） | ImageEditorActivity、InternalGalleryImageEditorActivity、PerformanceMonitorActivity、PhotoWorkbenchActivity、PhotoFloatingWorkbenchActivity、PhotoScreenPermissionActivity、CropImageActivity | 前两者共用 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:420` 的 visible 与导出层让位。记录详情见 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/MonitorRecordsTab.kt:174`。拍照两入口共用 `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchScreen.kt:169`，权限中转未见直接注册。裁剪依赖内部待查。 |
| `apps/android/src/main/AndroidManifest.xml:225–246`（1 移除 + 3） | live.pw.renderX.LatexView 为 tools:node remove。WebSessionPermissionRequestActivity、WebSessionDirectoryPickerActivity、UserscriptImportPickerActivity | 后三者继承 true，未见 Activity 自注册，核查系统选择器取消与原请求收尾，不算网页历史。 |
| `apps/android/src/main/AndroidManifest.xml:305–321`（4） | ReaderHostSettingsActivity、ReaderHostFilesActivity、ReaderHostAiChatActivity、ReaderHostTtsSettingsActivity | 主进程继承 true。依次为权限页交还 finish、内层设置、模型与抽屉、语音中继。证据见 `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostSettingsActivity.kt:19`、`apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostFilesActivity.kt:60`、`apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:122` 和 223、`apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostTtsSettingsActivity.kt:56`。 |
| `apps/android/src/main/AndroidManifest.xml:360–469`（4） | PlayerActivity、MainActivity、OperitAssistActivity、CrashReportActivity | `apps/android/src/main/java/com/kiyori/feature/player/PlayerScreen.kt:112` 委托播放器，主入口见 F09-03，助手未见直接注册，`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:57` 按操作或播放器状态拦截。 |
| `apps/android/src/main/AndroidManifest.xml:526–693`（5） | DataRecoveryActivity、ActivityConfigAIAgentAction、ScreenCaptureActivity、ToolPkgDesktopWidgetConfigActivity、WorkflowTaskerActivityConfig | 继承 true。未命中上述直接注册，不推断第三方父类、结果回传或独立窗口可以安全跳过。 |
| `apps/android/src/main/AndroidManifest.xml:779–794`（5） | WindowsWebExportActivity、WebToAppAppearanceActivity、WebToAppHostAiChatActivity、WebToAppHostFilesActivity、WebToAppHostUtilitiesActivity | 全为 false。导出和工具页顶栏仍委托 finish，外观子路由见 `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppAppearanceActivity.kt:42`，聊天三处见热点，文件设置见 `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostFilesActivity.kt:76`。 |
| `libraries/reader/app/src/main/AndroidManifest.xml:91–103`（7） | MainActivity、WelcomeActivity、PermissionActivity、QrCodeActivity、CrashReportActivity、DictActivity、FileManageActivity | 全为 false。阅读主入口走 BaseComposeActivity 和 NavDisplay。二维码及文件管理走 BaseActivity 链，API 33+ 尝试平台注册再转 AndroidX，见下文。余者未见单独注册同一平台回调。 |
| `libraries/reader/app/src/main/AndroidManifest.xml:18–29`、`libraries/reader/app/src/main/AndroidManifest.xml:104–132`（9） | ReaderProcessTextActivity、ReaderShortcutActivity、ReaderImportActivity、SharedReceiverActivity、OnLineImportActivity、VerificationCodeActivity、OpenUrlConfirmActivity、FileAssociationActivity、DocumentReadActivity | 无单独覆盖，按 true 推导。本组涉及导入、确认和中转，不套用阅读 MainActivity 的 false 或其退出规则。 |
| `libraries/nightmare/src/main/AndroidManifest.xml:15–20`（1） | com.abrah.nightmare.MainActivity，HarnessEntry 是别名 | 继承 true。抽屉与分类分别见 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ShellDrawer.kt:113`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ModelsScreen.kt:467`，须对生成源复核。 |
| `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:184–312`（9） | MainActivity、WebViewActivity、WebViewDocumentActivity，及 SystemCa、UserCa、UserOnly 各自的 PreviewActivity 和 DocumentActivity | 原 application true 被清空。生成后 9 个 false。主页搜索和非项目页签见 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:357`。八个预览入口经 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/PreviewTrust.kt:119–124` 与 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewDocumentActivity.kt:11` 汇入 WebViewActivity，按进程分隔。 |
| `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:326–369`（6） | ShellActivity、DownloadSaveActivity、MediaAppActivity、GalleryPlayerActivity、HtmlPreviewActivity、SplashLauncherActivity | 生成后均 false。ShellActivity 注册见下文，图库见 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/gallery/GalleryPlayerScreen.kt:108`，余者未见同类 Activity 直接注册。 |
| `libraries/webtoapp/upstream/shell/src/main/AndroidManifest.xml:167–223`（3） | ShellActivity、GodotShellActivity、DownloadSaveActivity，TvLauncher 为别名 | 模板 application true，独立壳使用自己的清单，见 `libraries/webtoapp/shell/build.gradle.kts:98`。不能复用工坊 false 的结论。 |
| `apps/codex-runtime/src/main/AndroidManifest.xml:23`、`apps/antigravity-runtime/src/main/AndroidManifest.xml:12`、`tools/shower/app/src/main/AndroidManifest.xml:16`（各 1） | 两个 RuntimeCheckActivity 与工具 MainActivity | 三者均未显式设值。各自平台默认，未见直接拦截。工具工程独立于 :showerclient。 |

工坊实际生成入口在 `libraries/webtoapp/build.gradle.kts:11–12` 和 35，`tools/webtoapp/integration.py:297–321` 先清 application 属性，再按子进程和 Activity 设置 false，`tools/webtoapp/test_integration.py:117` 已有断言。该行为符合 `docs/doc-src/contracts/webtoapp_packaging.md:32–35`。其余清单中的模板、变体、上游参考和空库不重复归入主 APK。API 33 以下不能用此属性替代 AndroidX 返回路径。

## 3. 制度性与根因诊断

**有序状态机仍然需要唯一入口。** `apps/android/src/main/java/com/kiyori/app/shell/KiyoriShellState.kt:513–572` 的 handleBack 先处理天气或音乐、抽屉、child、设置，再退搜索、文件子页、工具箱来源、软件首页和 REQUEST_EXIT。这是 Shell 状态内的分支次序，窗口级 Dialog 和页面编辑态要在此前消费。`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:357–378` 读取最新状态，FILE_MANAGER 让位给 `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:296–306` 的 navigateBack 和写入确认，设置处理器也在 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:807–814` 排除 child。保留这些职责，可避免把文件历史或未保存确认复制进 Shell。

**组合存活、触摸可见、路由栈顶、系统返回权是不同条件。** `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:179–184` 给后台 AI 单独的空 dispatcher，`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:776–789` 按目的地和设置展示模式切换，`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1632–1642` 还要求 AI 首页已落定。但前台 AI 宿主内可能同时组合多条路由。只按整个容器切换不能约束每个旧条目。阅读也存在 NavDisplay、宿主、播放浮层与页内选择态共用分发器的场景。注册顺序可以实现优先级，但跨动画和重新挂载必须复核条目身份。

**反证和保留规则。** `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:1700–1718` 明确关闭后台 Browser，在设置为挂起展示时交还 Browser。`apps/android/src/main/java/com/kiyori/feature/browser/appshell/KiyoriBrowserHome.kt:157–179` 的系统返回先交 presentation.handleBack，顶栏直接退来源，符合 `docs/doc-src/contracts/product_shell.md:162`。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalBottomDrawer.kt:38–65` 使用独立 Dialog，经 onDismissRequest 先问注册表，再走 confirmDismiss 和隐藏动画。侧抽屉在 `apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt:223–233` 保留可见退场期。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankScreen.kt:101–105` 按同一 handler 身份释放，238 行同时检查 visible 与抽屉。上述均为已有保护。busy 时消费空动作、历史页批量与书签搜索采用不同顺序，不据此判错。

**阅读与平台的边界。** `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:139` 继承 `libraries/reader/app/src/main/java/io/legado/app/base/BaseComposeActivity.kt:52–56`，不经过另一条 `libraries/reader/app/src/main/java/io/legado/app/base/BaseActivity.kt:116–125` 的 API 33+ 平台回调。后者在 super.onCreate 前尝试注册 PRIORITY_DEFAULT，收到时只转发 onBackPressedDispatcher.onBackPressed()，没有进度。`libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt:18` 直接继承，`libraries/reader/app/src/main/java/io/legado/app/ui/file/FileManageActivity.kt:31` 经 `libraries/reader/app/src/main/java/io/legado/app/base/VMBaseActivity.kt:13` 继承，文件管理在 `libraries/reader/app/src/main/java/io/legado/app/ui/file/FileManageActivity.kt:61–67` 先退目录再 finish。两者均声明 false，不能把尝试注册算作系统必然派发，也不建议再接第二个转发器。

### 六个显式预测回调的提交与取消

| 位置与准入 | 正常完成 | 取消或所有者切换 |
| --- | --- | --- |
| `libraries/reader/app/src/main/java/io/legado/app/core/ui/player/PlayerMorphHost.kt:153–199`，hostPresent 与 backEnabled | 入口复核，过期仍排空 flow。正常收集完才 launch 收起并 currentDismiss | 宿主 scope 恢复可见播放页，重抛取消，finally 清拖动。保留不播放预览时也消费空进度的路径。 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/ModalOverlaySceneStrategy.kt:133–142`，顶层 contentKey | 条件预览，完成后 onBack | backScope 执行 cancelPreview 后重抛。 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/searchContent/SearchContentScreen.kt:110–122`，isTopRoute | 条件预览，完成后 onBack | 仍为顶层且允许预览才恢复，重抛。 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/HomepageModuleManageSheet.kt:211–228`，五个子状态之一 | when 只关闭命中的第一层 | finally 清 backProgress，不在 finally 出栈。 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/ReadAloudVoiceSheet.kt:98–105`，show 且有选组 | 收集完成才清 selectedEngineKey | finally 清进度，取消不主动清选择。 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:506–526`，文件夹非根且非编辑 | 先 SetInFolderRoot(true)，再 animateTo(true) | 同一个 catch 覆盖收集与提交后的动画，详见 F09-05。 |

`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:558–560` 明确关闭预览，861 行为 NavDisplay，1106–1113 行另设宿主 BackHandler。`libraries/reader/app/src/main/java/io/legado/app/ui/main/PlaybackPlayerAnchors.kt:23–40` 说明宿主后注册以获得优先，播放层存在时让位。`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavigator.kt:443–464` 有来源和重复导航保护，根态 finish。六个处理器存在不证明系统会给它们发进度。改变宿主 enabled 或抢先启用预览会影响这套顺序。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F09-01 | P1 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt:69–84`、`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:366–368` | 从搜索结果进详情的退场帧，旧 Browse 仍有机会先清查询 | 拦截表缺少当前子路由资格 | 中 | 否 |
| F09-02 | P1 | `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:624–639`、`apps/android/src/main/java/com/kiyori/feature/help/screens/HelpScreen.kt:99–105` | 前一页仍能退网页或请求退路由，个别设置页也只看脏态 | 组合与前台权限未逐条绑定 | 中 | 需兼容设计 |
| F09-03 | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:509–526`、`apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:1145–1157` | 两套确认计时、提示及不同退出范围 | 兼容入口与 Shell 重复持有退出判定 | 中 | 需兼容设计 |
| F09-04 | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PageKeyEvents.kt:126–145`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivityInit.kt:232–252` | 旧回执可能被解释成允许回退，迟到回执可能落到新请求 | 异步消费结果缺窗口与请求身份 | 高 | 需兼容设计 |
| F09-05 | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:516–525` | 取消路径在原作用域内做挂起恢复，提交后的取消也可能试图反向动画 | 手势与提交后动画共用异常边界 | 中 | 否 |
| F09-06 | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewNavigation.kt:7–56` | 同一进程不同窗口可能共享退出确认时间或历史步进防重 | 进程级计时与窗口生命周期错位 | 中 | 需兼容设计 |
| F09-07 | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/BottomWebViewDialog.kt:480–494`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/ScriptPopupHost.kt:65–77` | 两个独立窗口的分层处理只显式接键盘事件，手势等价性缺证据 | 输入覆盖与窗口契约缺口 | 中 | 需兼容设计 |

**F09-01。** `apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt:37–49` 倒序遍历，命中立即终止。152 行先注册栈 pop，165–182 行 AnimatedContent 再组合具体页。书签 Browse 在上述四个拦截中最后注册清查询，694–708 行进入详情并未清空查询。进入动画尚未 dispose Browse 时，旧拦截仍有资格先于 pop。`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt:1098–1119` 的外层确实先询问此表。静态能证明的是资格重叠，是否在过渡期收到系统事件待测。修复必须保留稳定 Browse 中搜索、选择、排序、文件夹的既定次序。

**F09-02。** `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:474–481` 保活根页，565–571 行在允许交叉过渡时保留前一键，754–755 行已经提供 LocalIsCurrentScreen 和 LocalRouteInstanceId。HelpScreen 未使用这两个条件，能直接 webView.goBack 或调用 onBackPressed。`apps/android/src/main/java/com/kiyori/app/ai/screens/AiScreens.kt:1352` 传入 onGoBack，`apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:713–732` 在请求发生后才记当前实例，能挡住等待期间的换页，无法证明发起者就是当前实例。设置同类入口见 `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:256`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:278`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/LayoutAdjustmentSettingsScreen.kt:132`。反例为 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ExternalHttpChatSettingsScreen.kt:283`。不假定 Help 永久保活，需证实真实可交叉路径和回调优先级。

**F09-03。** 兼容 MainActivity 第 184 行调用 setupBackPressHandler，第 512 行回调常开，107–108 行自持 2000 ms，第二次 finish。Shell 的出口由 KiyoriApp 第 95、913 行另记同长度窗口，第二次 finishAffinity。正常页面有后注册消费者，不能据此推断一次 Back 同时执行两次退出。风险集中于启动、重建、路由空挡与系统时钟调整。负一屏明确退出仍独立保留。

**F09-04。** PageKeyEvents 第 23–33 行的对象只有一个 geckoWaiter。第 127 行安装下一次等待前先对旧回调 invoke(false)，false 在 ShellActivityInit 第 237 行会进入 navigate。第 136 行的代际仅保护超时任务，83–86 行 claimGeckoPrompt 不校验本次请求身份。另一条 System WebView 分支第 64–67 行异步回报，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:1198–1229` 在触发时先关 customView，BACK_JS 结果回来后仍可使用捕获的 wv 或当时字段中的 browserSurface。独立壳的入口在 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivity.kt:903`。两者都须防止旧动作推动新页面。Gecko 是否打入具体模板受 `libraries/webtoapp/shell/build.gradle.kts:466` 条件影响，未声称所有产物可达。

**F09-05。** 书架取消发生在收集期间时，原协程可能已经取消，同域 animateTo(false) 未必完成。若取消发生在 SetInFolderRoot(true) 之后，逻辑根态已前进，恢复目标应取已提交状态。与播放器另起宿主 scope 的做法对照，现阶段保留为条件性风险。

**F09-06。** ShellWebViewNavigation 的两个时间戳均为 object 字段。确认模式先在 A 窗口写提示时间，若同进程 B 在 2500 ms 内也是 FINISH，42–46 行没有窗口判断。立即退出模式另有 400 ms 保护，64–70 行只对历史时间做差，可能影响刚切入的 B。不同进程不共享这些字段。`libraries/webtoapp/src/main/java/com/webtoapp/ui/navigation/AppNavigation.kt:173–188` 的 120 ms BackNavigationGuard 保护 NavController.popBackStack，不覆盖网页对象。

**F09-07。** 阅读 Dialog 在 ACTION_UP 依次检查自定义全屏、网页历史、dismiss；工坊脚本窗口先询问内容 onBack。未发现这两段检查与窗口手势之间的显式等价分发。平台、宿主回调开关、IME 以及窗口类均会改变实际输入，不能据此断言手势必然跳层。只在重现差异后调整窗口入口。

## 5. 分阶段打磨与重构方案

以下为拟议工单。每个路径只归一单。涉及同一工坊来源补丁清单的修改合并成一单，内部按阶段串行。测试文件标“拟增”的路径属于方案，未当作现有证据。

### Phase 1（低风险快赢）

| 工单 | 独占文件 | 实施、所有者与收益 | 回滚 |
| --- | --- | --- | --- |
| A / F09-01 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt`、拟增 `apps/android/src/test/java/com/kiyori/ui/components/KiyoriSheetBackOwnershipTest.kt` | 在 AnimatedContent 的每个 route 下提供只读资格，组合父层资格与 route == backStack.current。KiyoriSheetBackHandler 同时约束注册表和无表分支，分发前读最新值。栈 pop 归当前导航器，外层资格失效则嵌套导航器也停用。原表和 confirmDismiss 继续唯一持有拦截顺序与关闭确认。 | 撤资格改动，保留定向过渡测试，禁止改为延迟吞键。 |
| B / F09-02 | `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt`、`apps/android/src/main/java/com/kiyori/feature/help/screens/HelpScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/LayoutAdjustmentSettingsScreen.kt`、拟增 `apps/android/src/test/java/com/kiyori/app/ai/components/RetainedRouteBackTest.kt` | 页面以 LocalIsCurrentScreen 与原业务 enabled 相与。路由回调捕获发起条目 ID，执行前与最新 currentScreenKey 比较，独立宿主沿用自身窗口。保留可见 busy 屏障。旧页面可继续保留输入，不能先改历史再校验。 | 仅回退页面接线和来源校验，不清 screenCache 或草稿。 |
| C / F09-05 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt`、拟增 `libraries/reader/app/src/test/java/io/legado/app/ui/main/bookshelf/BookshelfBackSettlementTest.kt` | 将取消处理限于进度收集。仅未提交且同一文件夹仍可见时由存活 scope 恢复，重抛取消。成功时只发一次 intent，再按 ViewModel 当前状态结算。新手势、换组和销毁撤销旧恢复作业。 | 退回原进度实现，保留关闭预览策略。 |

### Phase 2（核心治本）

**版本前提。** `apps/android/build.gradle.kts:500–501` 为 min 26 / target 36。`gradle/libs.versions.toml:18`、`gradle/libs.versions.toml:89` 将 activity-compose 和 activity-ktx 均定为 1.13.0，主应用接线在 `apps/android/build.gradle.kts:1511`、`apps/android/build.gradle.kts:1635`，图片生成在 `libraries/nightmare/build.gradle.kts:111` 共用前者。阅读目录 `libraries/reader/gradle/libs.versions.toml:57`、`libraries/reader/gradle/libs.versions.toml:80` 和 131–132 声明 NavigationEvent 1.2.0、Activity 1.13.0，`libraries/reader/app/build.gradle.kts:322–324` 已显式引用 core 与 compose。主应用依赖阅读模块不等于编译期可直接用其 implementation。工坊与模板在 `libraries/webtoapp/build.gradle.kts:90`、`libraries/webtoapp/shell/build.gradle.kts:428` 各声明 activity-compose 1.8.1，模板 target 35 见 `libraries/webtoapp/shell/build.gradle.kts:48`。实际选择版本、API 和宿主范围必须分别解析。

**D / F09-03 及迁移试点。** 独占 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt`、`apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt`、`apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt`、`apps/android/build.gradle.kts`、拟增 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriShellBackInput.kt` 和 `apps/android/src/test/java/com/kiyori/app/shell/KiyoriShellBackInputTest.kt`。先统一双击确认。保留 MainActivity 身份，把两个时间窗并入单一宿主确认入口，用单调时钟和显式未触发态，在启动交接、离开根及停止时按会话作废。只有确认根态可走既有 Shell 退出，兼容阶段若有独立 Activity 退出范围要保留，避免把旧 finish 扩为全任务退出。排查首启、协议、崩溃恢复和尚未挂载 Shell 的路径后再移除重复注册。

1. 完成 V09-01 后，若主应用采用该 API，通过 `settings.gradle.kts:14` 已导入的 readerLibs 目录显式依赖同版本 navigationevent-compose，按直接使用补齐 core。仅复用版本坐标，不开放阅读实现。核实已解析源码中 `androidx.navigationevent.compose.NavigationBackHandler` 的实际参数、状态类型、获取 dispatcher 的方式及与 Activity 的互操作关系。仓内仅有注释提及该符号，禁止照猜签名。
2. 先在 Shell 根一处替换输入，旧 BackHandler 与新入口互斥。项目内可定义 `begin(): Ticket?`、`preview(ticket: Ticket, progress: Float)`、`cancel(ticket: Ticket)`、`commit(ticket: Ticket)`，这些是本地协议草案。票据仅含窗口实例、路由实例、展示代次和动作标识，不保存第二份栈。预览只改临时视觉值，取消或失焦销毁票据。无进度的三键提交也须一次性取票并消费。重新核对顶层、会话、busy 和 RouteBackGuard 后只调用一次原 dispatchShellBack 或 requestGoBack，若已换主则作废，禁止再向下层派发。
3. 新入口不得假定 LocalOnBackPressedDispatcherOwner 自动隔离另一套 dispatcher。先验证隐藏 AI、独立 Dialog 和 NavDisplay 的事件归属，未证实前仅保留现有路径。背后是退出确认或未保存内容时不要预览一个尚未获准的目的地。回滚按相反顺序撤新入口与直接依赖，保留单一退出确认修复，禁止运行时捕错后再次 pop。

**E / F09-04、F09-06 及 F09-07 工坊部分。** 独占 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PageKeyEvents.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivityInit.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivity.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewNavigation.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/ScriptPopupHost.kt`、`libraries/webtoapp/source-patches.json` 和拟增 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/WebBackOwnershipTest.kt`。

- 先由窗口持有短期计时与待决请求。将确认时间和步进时间从全局对象移至该窗口的导航上下文，切换文档会话、停止、销毁时清理。保持 2500 ms、400 ms、各 BACK 行为和 TV 自定义视图优先级。独立壳不引用主应用对象。
- WebView 和 surface 回执校验窗口、当前页面和请求代次。拒绝在等待时重复探测同一输入。区分已阻止、允许、失效，不把替换或撤销转成 false。Gecko 回执现有格式缺请求身份，先证明可以在原桥接范围内串行隔离、丢弃旧代回执，不能证明时阻断该改造分支并单列协议兼容评审。保留原公开事件语义，不静默放行失败。
- 仅在 V09-07 证实脚本窗口差异后纳入该文件。按 `docs/doc-src/contracts/webtoapp_packaging.md:7–9` 登记原始与更新后摘要、理由及固定 revision。不可跳过校验，不能编辑生成目录。工坊和模板分别验收，回滚源码和登记清单须同批。

### Phase 3（长尾清债）

**F / F09-07 阅读部分。** 独占 `libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/BottomWebViewDialog.kt` 和拟增 `libraries/reader/app/src/test/java/io/legado/app/ui/widget/dialog/BottomWebViewBackTest.kt`。只有证实窗口手势缺失才统一成窗口内的布尔消费函数，沿用全屏、历史、关闭次序。按实际窗口类选受生命周期约束的入口，不能给 Activity 再挂常开回调，避免 ACTION_UP 与提交重复。回滚只撤该窗口接线。

**G / 全部发现。** 独占 `ci/script/check_architecture_boundaries.py`、`ci/test/test_shell_presentation_contracts.py`、`docs/doc-src/contracts/product_shell.md`。落实第 7 节增量检查。D 验收后仅按窗口分批评估下一处，优先处理明确有争抢的自定义层，保留阅读关闭预览、工坊 false、模板独立策略。新增规则误报时回滚对应规则及样例，保留既有边界断言。

## 6. 兼容性、风险与红线核对表

| 边界 | 白名单与不可改变项 | 放行及回滚条件 |
| --- | --- | --- |
| 唯一状态 | KiyoriShellState、Router、RouteBackGuardRegistry、WebSession、文件管理会话、PlayerSession、阅读 MainNavigator 和业务 ViewModel 仍各管原事实 | 新入口只暂存输入身份。任何双 pop、丢草稿、错误来源、隐式降级均停发并回滚对应工单。 |
| 版本与稳定身份 | 维持自有 0.1.0 / 1、com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、历史路由和 `apps/android/src/compatibility/`。D 仅可核定后收口回调实现 | 不改导出、Intent、JNI/AIDL、原生协议、.operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION。兼容入口有差异则撤 D 的入口变更。 |
| 进程及来源 | 阅读不反依赖 app。保留 nightmare 原 MainActivity、HarnessViewModel、执行器与命名空间。工坊、独立壳和主进程桥分开验收。libraries/terminal 只读 gitlink | 不把壳加入主进程，不将原始上游当生成源码，不全局开关预测动画。补丁登记不通过即阻断 E。 |
| 数据与资源 | 不更改持久格式、偏好、ObjectBox 版本与 UID 备份，不持久化手势票据。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo 及现有离线能力 | 无数据库迁移。保留 `apps/android/libs/office-runtime-arm64`、local.properties、既有 AAR 和 work 恢复证据。缺失本地构建输入只登记前提。 |
| 文档与验证 | 不动双语根 README、历史和许可证。仅原生 Kotlin/Compose、现有 JNI/Rust。静态报告不含日志正文、网址、令牌或个人数据 | 无现场证据时保持 verification_pending，不以构建代替输入、合并清单、设备验收。 |

## 7. 防退化制度与自动化守卫设计

1. 扩充已有 `ci/script/check_architecture_boundaries.py:1357` 和 `ci/script/check_architecture_boundaries.py:3451` 的侧抽屉、Shell 检查。只针对新增或迁移的调用，解析 import、别名、完全限定名，剔除字符串和注释。保活路由和 AnimatedContent 出场内容中的处理器须能追至当前条目资格或有效隔离 dispatcher。允许明确窗口 owner 和忙碌保护，按符号白名单并要求反例测试，禁止整目录豁免。静态规则无法证明生效次序，交由交互测试判定。
2. 将 `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriShellStateTest.kt:333`、同文件 1220 行和 `apps/android/src/test/java/com/kiyori/app/ai/navigation/RouteBackGuardRegistryTest.kt:19` 的状态测试延伸至真实双注册。排列前后台挂载次序、过渡中与结束后、Dialog 嵌套、手势取消后快速重试。记录匿名事件序号、窗口代次、消费层与动作计数，断言取消为零次业务改动，提交最多一次，忙碌拦截允许零次，后台零次。
3. 阅读已有 `libraries/reader/app/src/test/java/io/legado/app/ui/main/PlaybackPlayerAnchorsTest.kt:63–66` 的启用真值表、`libraries/reader/app/src/test/java/io/legado/app/ui/main/ModalOverlayBackInteractionTest.kt:119–122`、164–169 行的 dispatcher 注入。补入真实宿主后注册消费者和书架两个取消时间点。独立测试不能证明真实系统已推送进度。
4. 逐产物比较合并清单中的组件名、进程、显式值和推导值，排除 alias、remove 和参考模板。补丁审计后扫描生成源码。对新增平台手写转发、同一窗口同一动作同时启用两种输入、全局修改 false 清单要求专门审阅。工坊以两个同进程窗口、倒序回执和重复输入做负例，断言旧回执不触发新页面历史、提示或 finish。

## 8. 后续实测与 `verification_pending` 清单

以下全部未执行。仅在具备受保护输入、已配置 Android 工具链与授权测试设备的开发环境串行开展。拟增测试在对应工单提交后运行。每次记录版本、进程、窗口和事件次序，不记录正文。涉及系统手势的条目须用设备实际边缘拖动、半途滑回、松手和紧接第二次操作，`adb shell input keyevent 4` 只校验离散提交。

| 验证单元 | 状态 | 建议命令与操作 | 验收判据 |
| --- | --- | --- | --- |
| V09-01 | verification_pending | `./gradlew.bat :app:dependencyInsight --configuration debugCompileClasspath --dependency navigationevent`，再对 :app、:reader、:webtoapp 的 debugRuntimeClasspath 和 :webtoapp:shell 的 releaseRuntimeClasspath 分别运行 dependencyInsight，分别查 navigationevent 与 activity-compose。核实解析源码后执行 `./gradlew.bat :app:compileDebugKotlin` | 列明各变体选择版本、引入链、API 签名与 owner。新旧入口没有同时启用，主应用不借阅读内部类，独立壳未混入宿主。 |
| V09-02 | verification_pending | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后执行 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk`。独立执行 `./gradlew.bat :webtoapp:shell:assembleRelease :codex-runtime:assembleDebug :antigravity-runtime:assembleDebug`，分别对实际产物运行 apkanalyzer manifest print，复查生成源 | 60 个候选逐个对账，依赖新增或覆盖逐项列出原因。阅读 7 和工坊 15 + 5 例外未被全局切换，模板保持独立。生成后 nightmare 无双关层。 |
| V09-03 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriSheetBackOwnershipTest"`，再执行 `./gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.app.ai.shell.KiyoriBrowserBackOwnershipAndroidTest`，手动在搜索进书签详情的进入帧、稳定后与退出帧返回 | 现有 `apps/android/src/androidTest/java/com/kiyori/app/ai/shell/KiyoriBrowserBackOwnershipAndroidTest.kt:22`、48 行仅提供组合入口。另验详情只退一级，查询保留，回到 Browse 后才清查询。历史多选先退批量。忙碌、嵌套确认、IME 均不得连关两层。 |
| V09-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriShellStateTest" --tests "*KiyoriSettingsRouterLifecycleTest" --tests "*RouteBackGuardRegistryTest" --tests "*RetainedRouteBackTest"`。用 `adb shell dumpsys activity activities` 确认前台窗口后手动切 Help、设置、Browser、文件管理、工具箱和 AI 抽屉 | 两种挂载顺序、换页当帧与恢复后旧网页历史及草稿不变。设置先逐级退再回真实来源，Browser 仅前台消费，AI 一级回 AI 首页后再回软件首页。 |
| V09-05 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriShellBackInputTest"`，API 26/32、33、34、35/36 分别做离散返回及平台支持的手势，辅以 `adb shell input keyevent 4`。覆盖首启、旋转、后台重入、确认期间换路由、时钟改变 | 取消不执行退出或 pop，根首下仅一条确认，两秒窗内第二下依合同退出，离开根后旧确认失效。无进度提交也只执行一次，显式退出不被改写。 |
| V09-06 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*PlaybackPlayerAnchorsTest" --tests "*ModalOverlayBackInteractionTest" --tests "*MainBookPageOverlayBackTest" --tests "*BookshelfBackSettlementTest"`，对照真实阅读主入口、二维码和文件管理 | 取消时书架文件夹及焦点不变，提交后中断动画仍与已提交根态一致。浮层先收，视频冷启保留父页，目录退尽才退出。分别记录 dispatcher 注入与系统实际进度，关闭预览不视作失败。 |
| V09-07 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*BottomWebViewBackTest"`。在已批准的本地内容中打开阅读网页 Dialog、工坊脚本窗口和独立壳，比较实体键、`adb shell input keyevent 4`、系统手势、IME 和取消 | 阅读按全屏、历史、关窗逐层消费，脚本先询问内容，未消费才关，取消不隐藏，onDismiss 仅一次。不得为修复一个窗口给整个 Activity 重复注册。 |
| V09-08 | verification_pending | `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*WebBackOwnershipTest"`，随后 `./gradlew.bat :webtoapp:prepareWebToApp :webtoapp:shell:assembleRelease`。以本地夹具模拟同进程双窗口和跨进程对照，交错两个页面回执、超时、销毁、快速重按与新窗口首退 | 旧结果不改变新窗口，原先已阻止的动作不产生历史步进。各窗口独立计时，保留确认和立即退出两种配置。可用内核逐一验收，未包含的内核另记适用范围。 |

### 可核验源码摘录

#### F09-01 · KiyoriSheetBackHandler · registry.register

`apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt:72-75`

```kotlin
                registry.register {
                    if (currentEnabled) {
                        currentOnBack()
                        true
```

已注册的闭包按最新 enabled 决定是否消费。此处并未校验调用者所属的子路由，卸载注销也不能覆盖两页都在组合的时间段。

#### F09-01 · WebSessionBookmarkSheet · normalizedQuery

`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:366-368`

```kotlin
                    KiyoriSheetBackHandler(enabled = systemBackEnabled && normalizedQuery.isNotBlank()) {
                        searchQuery = ""
                    }
```

有查询且系统返回启用时会清空搜索。验收须从结果打开详情，在过渡中返回时只退详情，重新显示 Browse 后仍保留查询。

#### F09-02 · AppContent · renderKeys

`apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:630-634`

```kotlin
                            if (effectivePreviousKey != null && effectivePreviousKey != currentScreenKey) {
                                add(effectivePreviousKey)
                            }
                            add(currentScreenKey)
                        }.distinct()
```

前一条目和当前条目可以一起进入渲染列表。能否收到系统返回还取决于分发器和注册状态，不能只由渲染次序推断。

#### F09-02 · HelpScreen · BackHandler

`apps/android/src/main/java/com/kiyori/feature/help/screens/HelpScreen.kt:99-104`

```kotlin
    BackHandler {
        if (webView.canGoBack()) {
            webView.goBack()
        } else {
            onBackPressed()
        }
```

帮助页这处没有显式前台条件。验证历史可退和不可退两支，后台页两者都不得执行，前台仍按原顺序处理。

#### F09-03 · setupBackPressHandler · backPressedTime

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt:517-522`

```kotlin
                            // 第一次点击，显示提示
                            backPressedTime = currentTime
                            Toast.makeText(this@MainActivity, getString(R.string.press_back_again_to_exit), Toast.LENGTH_SHORT).show()
                        } else {
                            // 第二次点击，退出应用
                            finish()
```

兼容 Activity 自记首按并在第二次调用 finish。此处保留入口身份，比较两条链的实际触发条件，不能据两处定义断定一次按键必然双退。

#### F09-03 · onRequestExit · lastExitAttemptAt

`apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:1145-1150`

```kotlin
                onRequestExit = {
                    val now = System.currentTimeMillis()
                    if (now - lastExitAttemptAt <= EXIT_CONFIRM_WINDOW_MILLIS) {
                        activity.finishAffinity()
                    } else {
                        lastExitAttemptAt = now
```

壳另记首按，确认时调用 finishAffinity。验收要同时观察提示次数、根页资格和原任务栈的结束范围。

#### F09-04 · PageKeyEvents.awaitGecko

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PageKeyEvents.kt:126-129`

```kotlin
    private fun awaitGecko(onPrevented: (Boolean) -> Unit) {
        geckoWaiter?.invoke(false)
        val token = ++geckoGeneration
        geckoWaiter = onPrevented
```

替换等待者前向旧回调交付 false。第 136 行的代际约束用于延时回调，第 140–144 行 reportGecko 仍按当前槽位分发，需核验迟到回执的身份。

#### F09-04 · BACK_JS · dispatchBack

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivityInit.kt:235-238`

```kotlin
                        behavior == WebViewConfig.BACK_JS -> {
                            com.webtoapp.core.webview.PageKeyEvents.dispatchBack(webView, surface) { prevented ->
                                if (!prevented) navigate()
                            }
```

该分支把未阻止解释为继续导航。09-E 在此及下列工坊上游文件仅保留证据，按 48-C、R48-04 与 W028 由工坊维护者在合同内统一适配，越界另审，禁止直接写上游和来源锁。

#### F09-05 · PredictiveBackHandler · SetInFolderRoot

`libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:521-525`

```kotlin
            onIntent(BookshelfIntent.SetInFolderRoot(true))
            transitionState.animateTo(true)
        } catch (e: CancellationException) {
            transitionState.animateTo(false)
        }
```

提交意图后的动画也在同一捕获范围内。提交前撤销应恢复旧层，提交后取消不能逆转已提交的根状态，恢复本身能否完成还须现场确认。

#### F09-06 · ShellWebViewNavigation · lastHistoryStepAtMs

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewNavigation.kt:19-23`

```kotlin
    @Volatile
    private var lastExitPromptAtMs = 0L

    @Volatile
    private var lastHistoryStepAtMs = 0L
```

两个时间戳都归第 7 行的 object。可见性保证不隔离窗口，验收须让同进程两窗交错触发退出和历史步进。此处只读，沿用 48-C、R48-04 与 W028。

#### F09-07 · BottomWebViewDialog · setOnKeyListener

`libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/BottomWebViewDialog.kt:480-484`

```kotlin
        dialog?.setOnKeyListener { _, keyCode, event ->
            if (keyCode == KeyEvent.KEYCODE_BACK && event.action == KeyEvent.ACTION_UP) {
                if (binding.customWebView.size > 0) {
                    customWebViewCallback?.onCustomViewHidden()
                    return@setOnKeyListener true
```

抬键时先退出自定义视图，再按第 486–491 行处理网页历史及关闭窗口。逐层比对实体键和系统手势，仅此注册不能证明手势一定绕过处理器。

#### F09-07 · ScriptPopupHost · onBack

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/ScriptPopupHost.kt:67-70`

```kotlin
        dialog.setOnKeyListener { _, keyCode, event ->
            if (keyCode == KeyEvent.KEYCODE_BACK && event.action == KeyEvent.ACTION_UP) {
                if (!onBack()) dismiss(content)
                true
```

脚本窗口在抬键时先询问内容是否消费。按 48-C、R48-04 与 W028 仅作上游取证，宿主及独立壳分别核验脚本窗口存在时的手势、实体键和单次关闭回调。
