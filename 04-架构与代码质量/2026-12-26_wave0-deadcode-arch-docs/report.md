# Route 4｜Kiyori 依赖边界、代码清理与 Markdown 治理审计

同一干净提交实测架构检查失败 728 条，任务对照数 642 少计 86 条，缺少旧明细，不能推断新增回归。618 条直接依赖中天气、设置组件、聊天组件、app.ai 目标合计 478 条。另有 44 条旧边计数和 66 条其他契约诊断。识别 3 个可单独移除的私有函数与 1 个空占位，保护动态入口。8,508 份 Kotlin/Java 中 389 份超过千行。文档门禁仅报完整目录缺一行，另有 Room、模块表与脚本指引漂移。优先隔离日志暴露风险，按 Wave 3/4 分批验证。

## 观察范围与基线

- 架构评审 · 20261226-wave0-deadcode-arch-docs
- 2026-12-26T14:15:00\+08:00
- Codex · gpt-6.3-astra · local
- 68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净
- 主仓 Git 索引 13,584 项及本机 Markdown、源码区空叶目录。复核 Manifest、资源、Java/Kotlin、JS/TS、XML、Gradle、CI、工具与字符串引用。
- 架构脚本、123 条 ownership、16 条 exception、根 settings、终端 gitlink 和上游边界。
- 文档结构、链接、命名、目录差异、关键类名与命令漂移。业务健壮性以 apps/android/src/main/java/com/kiyori 下 2,440 个 Kotlin/Java 文件为分母。

## 未检查的范围

- 子模块正文、私有配置、二进制反编译、设备、真实服务、安装、构建、提交和投稿。work 与 .cxx 的文档只做本地聚合，不摘录恢复内容。
- 磁盘 Markdown 排除 .git、.venv、build、node\_modules 和 libraries/terminal。代码和巨石以父仓受控源码为准，不把下载缓存或构建副本重复计入。

## 用户与 Agent 场景

- 维护者收紧 CI 边界并识别可拆文件
- 开发者筛除失效界面和资产
- 工具作者依文档配置脚本
- 用户在令牌配置页加载第三方页面

## 推荐处理顺序

- LOG-01
- LOG-02
- ARCH-01
- ARCH-02
- ARCH-03
- ARCH-04
- ARCH-05
- CLEAN-01
- CLEAN-02
- LAYOUT-01
- DOC-01
- DOC-02
- DOC-03
- DOC-04
- SIZE-01
- ROB-01
- ROB-02

## 观察基线与复核方法

按父仓相对路径定位，K/ 代表 apps/android/src/main/java/com/kiyori/。所有数量仅适用于 2026-12-26 指定提交。主仓 main 与 origin/main 本地跟踪一致。父仓 gitlink 和终端 checkout 均为 5bbe6bd5ecf55c0101cbfd595a78ae1ea6579dcb。未核实远端。  
　实际执行 .venv/Scripts/python.exe -B 加以下参数  
　1. ci/script/check\_architecture\_boundaries.py 退出 1，Architecture boundaries: FAIL。默认解析 m03，逐条读取错误输出。  
　2. ci/script/check\_documentation.py --repository . 退出 1，文档检查 816 个文件，1 个问题。docs/CATALOG.md:1 目录已过期。  
　3. ci/script/check\_formal\_readiness.py --repository . --require-main 退出 0，Formal development readiness: PASS。此结果不能覆盖其他门禁。  
　无写入模式、无构建、无工作树清理。所有后续实施均须独立获准。单批以实施前 SHA 和原配置为回滚点，若出现新依赖边、API 变化或数据语义差异，撤回该批补丁。不得为退出码改宽规则。

## 清理方法和保护边界

用 git ls-files -z 枚举索引，rg --files --hidden --no-ignore 配合排除规则统计 Markdown，rg -n 复核候选。5,997 份 apps 和 libraries 非测试 Kotlin/Java 文件中按行首匹配类型、页面名及邻接 Composable 的函数，共 15,663 次声明命中。词法分类含 Activity 85、Screen 336、Page 179、ViewModel 153、其他 Compose 候选 5,058，余为 class、object 和 interface。多行声明、嵌套类、字符串示例及重载可漏报或误报。  
　对跟踪文本做区分大小写的标识符计数，交叉 8,328 kt、180 java、649 xml、39 kts、29 aidl、360 js、274 ts、427 py 及清单、配置、路由、文档。126 个声明在本文件至多一次、外部无命中或仅见测试及文档。额外按文件作用域补入 2 个私有候选并按生产符号补入 3 个适配案例。未发现可稳删的 Activity、Screen 或 ViewModel。保留命令执行器、默认助手、原番剧和视频、办公内部交接等历史路由。  
　资源按 R.type.name 和 XML 引用初筛 drawable 281、layout 46、raw 10、xml 29，另按文件名复核 assets 784。173 项缺常规资源引用，其中 171 项在阅读库，另有 140 项资产无明确生产文件名命中。模板、上游、枚举目录与 native 动态拼接全部保护。不同模块重名可能掩盖漏用。457 个脚本按文件名和 stem 过滤，190 项进入复核，含 49 项 ci/test/test\_\*.py 自动发现。其他 JS/TS 入口检查公开 URL、tsconfig、bundle 与命令行。空目录仅统计源码区空叶，不穿越重解析点，排除工具缓存、构建、work、办公输入与子模块。  
　清单单位为对象或路径，合计 709 项，不代表文件总数。S = SAFE\_DELETE 稳删 4，V = VERIFY\_FIRST 待核 174，K = KEEP\_COMPAT 保留 531。零表示本轮静态未见其他匹配，文档或测试表示未发现普通生产命中。白名单按所在文件保守扩大，优先于任何推断。

## 实测规则分布与杠杆

ARCH002 ×460，ARCH001 ×90，ARCH005 ×48，ARCH013 ×44，ARCH004 ×17，ARCH042 ×11，ARCH009/ARCH010 ×10，ARCH009 ×9，ARCH027 ×9，ARCH040 ×5，ARCH050 ×4，ARCH003 ×3，ARCH041 ×3，ARCH046 ×3，ARCH024 ×2，ARCH028 ×2，ARCH043 ×2，ARCH008 ×1，ARCH018 ×1，ARCH020 ×1，ARCH021 ×1，ARCH022 ×1，ARCH026 ×1  
　直接依赖 618 条，涉及 29 个源规则、135 个文件、281 个目标标识。另有 ARCH013 44 条和其他 66 条。ARCH009/ARCH010 是共用输出标签。按目标互斥切分 A1 天气 206、A2 设置组件 95、A3 聊天组件 81、A4 app.ai 96、A5 其余 140。前三类中 191、84、75 条分别来自本域，先验证 owner 细分是否能消除合计 350 条同域误拦，禁止直接将这些条目视为误报。  
　单文件首位 WeatherRepository.kt 27，其后 AiScreens.kt 25、QWeatherProvider.kt 24、EnvironmentVariablesScreen.kt 23、WeatherCacheStore.kt 21。共享组件 AssistantSections 20、AssistantInlineBanner 19、AssistantStatusPill 17。  
　operit-ui--com-kiyori-feature-toolbox ×208，operit-ui--com-kiyori-feature-settings ×143，operit-ui--com-kiyori-feature-chat ×85，operit-ui--com-kiyori-app-ai ×65，operit-core--com-kiyori-runtime-tools ×17，kiyori-integration-operit ×16，operit-ui--com-kiyori-ui ×12，kiyori-data-engines ×7，kiyori-anime ×7，kiyori-platform-engines ×7，kiyori-reader-chrome-integration ×6，kiyori-webtoapp-integration ×6，operit-ui--com-kiyori-feature-files ×5，operit-ui--com-kiyori-feature-knowledge ×5，operit-ui--com-kiyori-feature-extensions ×4，operit-ui--com-kiyori-feature-github ×4，kiyori-data-cleanup-page ×3，kiyori-capability-engines ×3，kiyori-runtime-engines ×3，kiyori-personal-data-projection ×2，kiyori-reader-host-ai-chat ×2，operit-data--com-ai-assistance-operit-data ×1，kiyori-app ×1，operit-ui--com-kiyori-feature-assistant ×1，kiyori-photo-camera-chrome ×1，kiyori-code-scanner ×1，kiyori-nightmare-integration ×1，kiyori-reader-launch-integration ×1，kiyori-platform ×1

## 目标按包名前五段聚类

com.kiyori.feature.toolbox.weather ×206，com.kiyori.feature.settings.components ×95，com.kiyori.feature.chat.components ×81，com.kiyori.app.ai.shell ×43，com.kiyori.app.ai.navigation ×28，com.kiyori.feature.settings.screens ×22，com.kiyori.app.ai.components ×21，com.kiyori.feature.extensions.screens ×20，com.kiyori.engine.ipc.antigravity ×12，com.kiyori.feature.toolbox.screens ×8，com.kiyori.runtime.engines.codex ×8，com.ai.assistance.operit.core ×5，com.kiyori.feature.knowledge.screens ×5，com.kiyori.design.theme.LocalLiquidGlassBackdrop ×3，com.kiyori.integration.ai.accounts ×3，com.kiyori.feature.files.components ×2，com.kiyori.platform.accounts.secure ×2，com.kiyori.design.theme.KiyoriSurfaceTokens ×2，com.kiyori.app.ai.PendingChatDraftRequest ×2，com.kiyori.app.ai.PendingChatDraftHandler ×2，com.kiyori.feature.browser.chrome ×2，com.kiyori.engine.ipc.SandboxStorageContract ×2，com.kiyori.feature.knowledge.viewmodel ×2，com.kiyori.engine.ipc.SandboxFilesystemContract ×2，com.kiyori.feature.browser.appshell ×1，com.kiyori.feature.permissions.PermissionLevel ×1，com.kiyori.feature.permissions.ToolPermissionSystem ×1，com.kiyori.feature.toolbox.ToolboxLayoutPreview ×1，com.kiyori.feature.toolbox.ToolboxLibrary ×1，com.kiyori.ui.common.gestures ×1，com.kiyori.runtime.api.chat ×1，com.kiyori.platform.accounts.deepseek ×1，com.kiyori.platform.engines.CompanionRuntimeProbeResult ×1，com.ai.assistance.operit.data ×1，com.kiyori.design.theme.rememberShouldRenderRealtimeLiquidGlass ×1，com.kiyori.design.theme.rememberKiyoriSolidLayerBackdrop ×1，com.kiyori.design.theme.kiyoriTopBarIconPrimary ×1，com.kiyori.feature.documents.DocumentKind ×1，com.kiyori.feature.documents.DocumentWorkspace ×1，com.kiyori.feature.files.openFileInOtherApp ×1，com.kiyori.engine.ipc.SandboxBucketSummary ×1，com.kiyori.engine.ipc.SandboxFileEntry ×1，com.kiyori.design.theme.kiyoriMistBackdrop ×1，com.kiyori.ui.components.KiyoriCapsuleChip ×1，com.kiyori.ui.components.KiyoriSlider ×1，com.kiyori.feature.permissions.ToolPolicySnapshot ×1，com.kiyori.engine.ipc.IAntigravityEvents ×1，com.kiyori.engine.ipc.IAntigravityRuntime ×1，com.kiyori.engine.ipc.SandboxCleanupResult ×1，com.kiyori.engine.ipc.SandboxDirListing ×1，com.kiyori.engine.ipc.SandboxFsOpResult ×1，com.kiyori.engine.ipc.SandboxPathStat ×1，com.kiyori.engine.ipc.SandboxStorageSnapshot ×1，com.ai.assistance.operit.R ×1，com.kiyori.design.theme.kiyoriMistBackdropColors ×1，com.kiyori.design.theme.resolveKiyoriMistBackdropColors ×1，com.kiyori.design.theme.KiyoriResolvedAppearance ×1，com.kiyori.design.theme.LocalKiyoriResolvedAppearance ×1，com.kiyori.integration.imagegeneration.KiyoriImageGenerationAppearance ×1，com.ai.assistance.operit.BuildConfig ×1，com.kiyori.data.engines.WorkspaceRootRepository ×1，com.kiyori.integration.http.ExternalChatRequestBodyReader ×1，com.kiyori.integration.ai.engines ×1，com.kiyori.feature.chat.details ×1

## 三维交叉统计，直接依赖部分

191 ARCH002 operit-ui--com-kiyori-feature-toolbox → com.kiyori.feature.toolbox.weather  
　84 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.settings.components  
　75 ARCH002 operit-ui--com-kiyori-feature-chat → com.kiyori.feature.chat.components  
　21 ARCH001 operit-ui--com-kiyori-feature-settings → com.kiyori.app.ai.shell  
　16 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.extensions.screens  
　15 ARCH001 operit-ui--com-kiyori-app-ai → com.kiyori.app.ai.navigation  
　15 ARCH002 operit-core--com-kiyori-runtime-tools → com.kiyori.feature.toolbox.weather  
　13 ARCH001 operit-ui--com-kiyori-app-ai → com.kiyori.app.ai.shell  
　12 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.settings.screens  
　9 ARCH001 operit-ui--com-kiyori-app-ai → com.kiyori.app.ai.components  
　9 ARCH001 operit-ui--com-kiyori-feature-settings → com.kiyori.app.ai.components  
　8 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.settings.screens  
　7 ARCH001 operit-ui--com-kiyori-feature-toolbox → com.kiyori.app.ai.shell  
　7 ARCH002 operit-ui--com-kiyori-feature-toolbox → com.kiyori.feature.toolbox.screens  
　7 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.antigravity  
　5 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.settings.components  
　5 ARCH002 operit-ui--com-kiyori-feature-knowledge → com.kiyori.feature.knowledge.screens  
　4 ARCH005 kiyori-data-engines → com.kiyori.runtime.engines.codex  
　4 ARCH001 operit-ui--com-kiyori-feature-github → com.kiyori.app.ai.navigation  
　4 ARCH005 kiyori-platform-engines → com.kiyori.runtime.engines.codex  
　3 ARCH005 kiyori-data-cleanup-page → com.ai.assistance.operit.core  
　3 ARCH001 operit-ui--com-kiyori-feature-chat → com.kiyori.app.ai.navigation  
　3 ARCH002 operit-ui--com-kiyori-feature-extensions → com.kiyori.feature.extensions.screens  
　3 ARCH002 operit-ui--com-kiyori-feature-toolbox → com.kiyori.feature.settings.components  
　3 ARCH002 operit-ui--com-kiyori-ui → com.kiyori.feature.chat.components  
　3 ARCH002 operit-ui--com-kiyori-ui → com.kiyori.engine.ipc.antigravity  
　3 ARCH001 operit-ui--com-kiyori-ui → com.kiyori.app.ai.navigation  
　2 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.engine.ipc.antigravity  
　2 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.files.components  
　2 ARCH005 kiyori-personal-data-projection → com.ai.assistance.operit.core  
　2 ARCH005 kiyori-data-engines → com.kiyori.platform.accounts.secure  
　2 ARCH005 kiyori-anime → com.kiyori.app.ai.navigation  
　2 ARCH005 kiyori-anime → com.kiyori.design.theme.LocalLiquidGlassBackdrop  
　2 ARCH001 operit-ui--com-kiyori-feature-chat → com.kiyori.app.ai.PendingChatDraftRequest  
　2 ARCH001 operit-ui--com-kiyori-feature-chat → com.kiyori.app.ai.PendingChatDraftHandler  
　2 ARCH002 operit-ui--com-kiyori-feature-files → com.kiyori.feature.browser.chrome  
　2 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.knowledge.viewmodel  
　2 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.chat.components  
　2 ARCH005 kiyori-webtoapp-integration → com.kiyori.app.ai.components  
　2 ARCH005 kiyori-webtoapp-integration → com.kiyori.app.ai.shell  
　2 ARCH005 kiyori-webtoapp-integration → com.kiyori.feature.settings.screens  
　2 ARCH005 kiyori-platform-engines → com.kiyori.integration.ai.accounts  
　2 ARCH002 operit-ui--com-kiyori-ui → com.kiyori.feature.settings.components  
　1 ARCH002 operit-data--com-ai-assistance-operit-data → com.kiyori.feature.toolbox.screens  
　1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.browser.appshell  
　1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.extensions.screens  
　1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.permissions.PermissionLevel  
　1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.permissions.ToolPermissionSystem  
　1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.chat.components  
　1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.toolbox.ToolboxLayoutPreview  
　1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.toolbox.ToolboxLibrary  
　1 ARCH004 kiyori-app → com.kiyori.ui.common.gestures  
　1 ARCH003 kiyori-capability-engines → com.kiyori.runtime.api.chat  
　1 ARCH003 kiyori-capability-engines → com.kiyori.platform.accounts.deepseek  
　1 ARCH003 kiyori-capability-engines → com.kiyori.platform.engines.CompanionRuntimeProbeResult  
　1 ARCH005 kiyori-data-engines → com.ai.assistance.operit.data  
　1 ARCH005 kiyori-anime → com.kiyori.design.theme.rememberShouldRenderRealtimeLiquidGlass  
　1 ARCH005 kiyori-anime → com.kiyori.design.theme.rememberKiyoriSolidLayerBackdrop  
　1 ARCH005 kiyori-anime → com.kiyori.design.theme.kiyoriTopBarIconPrimary  
　1 ARCH002 operit-ui--com-kiyori-feature-assistant → com.kiyori.feature.settings.components  
　1 ARCH005 kiyori-photo-camera-chrome → com.kiyori.design.theme.KiyoriSurfaceTokens  
　1 ARCH002 operit-ui--com-kiyori-feature-chat → com.kiyori.feature.documents.DocumentKind  
　1 ARCH002 operit-ui--com-kiyori-feature-chat → com.kiyori.feature.documents.DocumentWorkspace  
　1 ARCH002 operit-ui--com-kiyori-feature-chat → com.kiyori.feature.files.openFileInOtherApp  
　1 ARCH001 operit-ui--com-kiyori-feature-extensions → com.kiyori.app.ai.components  
　1 ARCH002 operit-ui--com-kiyori-feature-files → com.kiyori.engine.ipc.SandboxBucketSummary  
　1 ARCH002 operit-ui--com-kiyori-feature-files → com.kiyori.engine.ipc.SandboxFileEntry  
　1 ARCH002 operit-ui--com-kiyori-feature-files → com.kiyori.engine.ipc.SandboxStorageContract  
　1 ARCH005 kiyori-reader-host-ai-chat → com.kiyori.design.theme.kiyoriMistBackdrop  
　1 ARCH005 kiyori-reader-host-ai-chat → com.kiyori.ui.components.KiyoriCapsuleChip  
　1 ARCH005 kiyori-code-scanner → com.kiyori.ui.components.KiyoriSlider  
　1 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.permissions.ToolPolicySnapshot  
　1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.IAntigravityEvents  
　1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.IAntigravityRuntime  
　1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxCleanupResult  
　1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxDirListing  
　1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxFilesystemContract  
　1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxFsOpResult  
　1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxPathStat  
　1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxStorageContract  
　1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxStorageSnapshot  
　1 ARCH005 kiyori-nightmare-integration → com.ai.assistance.operit.R  
　1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.KiyoriSurfaceTokens  
　1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.kiyoriMistBackdropColors  
　1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.resolveKiyoriMistBackdropColors  
　1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.KiyoriResolvedAppearance  
　1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.LocalKiyoriResolvedAppearance  
　1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.LocalLiquidGlassBackdrop  
　1 ARCH005 kiyori-reader-launch-integration → com.kiyori.integration.imagegeneration.KiyoriImageGenerationAppearance  
　1 ARCH005 kiyori-platform-engines → com.ai.assistance.operit.BuildConfig  
　1 ARCH005 kiyori-platform → com.kiyori.data.engines.WorkspaceRootRepository  
　1 ARCH005 kiyori-runtime-engines → com.kiyori.integration.http.ExternalChatRequestBodyReader  
　1 ARCH005 kiyori-runtime-engines → com.kiyori.integration.ai.accounts  
　1 ARCH005 kiyori-runtime-engines → com.kiyori.integration.ai.engines  
　1 ARCH001 operit-core--com-kiyori-runtime-tools → com.kiyori.app.ai.navigation  
　1 ARCH002 operit-core--com-kiyori-runtime-tools → com.kiyori.engine.ipc.SandboxFilesystemContract  
　1 ARCH002 operit-ui--com-kiyori-ui → com.kiyori.feature.chat.details

## 模块和大型文件

父仓 8,508 份 Kotlin/Java，按 UTF-8 解码后 splitlines 物理行数严格大于 1,000，共 389 份，Kotlin 382、Java 7。apps/android 242、webtoapp 61、reader 59、nightmare 23、tools/shower 4。Top 30 中上游与库文件仅作设计评估，来源锁、稳定绑定和 compatibility 冻结。保留门面、包、签名和生命周期，内部帮助文件按职责命名，纯数据与无状态处理先行。

## 同包拆分方案 1–10

1. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsE.kt \[16423 行，来源复核后设计\]  
　   定位 1290 pythonProcessExited / 3874 whatsNewTitle / 5116 russianPlural / 5820 hostsMappingParsedCount / 10323 fileLibraryItemCount / 11216 playStoreAppCount / 12880 appModifierResultCount / 13439 depConfirmClearCache / 14613 downloadFailed / 15005 buildServiceRunning / 15565 pluginImportSuccess / 15929 pluginSelectedCount  
　   拆分 WebViewExtStrings / PluginStrings / LibraryStrings；保留 StringsE 属性委托，锁定格式占位  
　2. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsA.kt \[13599 行，来源复核后设计\]  
　   定位 2985 njsFrameworkTips / 3560 sourceBundleReadme / 4151 moduleImportFailed / 5218 depProjectCount / 7116 screenAwakeTimeoutValue / 9657 remainingDaysOnLaunchMessage / 11278 remoteActivationFetchCertFailed / 12181 batchImportResult  
　   拆分 ProjectStrings / ModuleImportStrings / ActivationStrings；StringsA 保留旧键  
　3. libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt \[9922 行，来源复核后设计\]  
　   定位 1487 refreshModels / 8882 runBatch / 9168 runCanvas  
　   拆分 ModelRefresh / BatchExecution / CanvasExecution；ViewModel 持有 Job、队列和 StateFlow  
　4. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsD.kt \[7670 行，来源复核后设计\]  
　   定位 1696 localMcpBindFailed / 4788 pyFrameworkTip / 5083 goFrameworkTip  
　   拆分 LocalMcpStrings / FrameworkStrings / BuildTips；保持多语言顺序  
　5. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsC.kt \[7040 行，来源复核后设计\]  
　   定位 279 builtinPluginDescription / 2977 chatEndpointDefaultHint  
　   拆分 PluginDescriptionStrings / ChatEndpointStrings；按语言表做键集合对照  
　6. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsB.kt \[6932 行，来源复核后设计\]  
　   定位 541 templateImported  
　   拆分 TemplateImportStrings / TemplateMessages；按模板域拆，保留 StringsB 访问器  
　7. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewManager.kt \[6455 行，来源复核后设计\]  
　   定位 1243 configureWebView / 1981 createWebViewClient / 3603 createWebChromeClient / 4759 injectCompatibilityScripts / 5980 NotificationPolyfillHolder / 6155 PrivateNetworkApiBridgeScriptHolder  
　   拆分 WebViewConfiguration / ClientCallbacks / ChromeCallbacks / CompatibilityScripts；WebView 和释放权留原类  
　8. libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/NodeInspector.kt \[6105 行，来源复核后设计\]  
　   定位 164 nodeStripOrder / 240 NodeInspector / 1129 hiddenKnob / 1276 NodeInspectorBody / 3464 NodeActionsFooter / 4068 maskTileOver / 4451 DescribeToggle / 4651 BatchDialog / 5212 ImagePicker  
　   拆分 InspectorBody / NodeActions / BatchDialogContent / ImagePickerContent；选择态与回调上提  
　9. K/runtime/config/SystemToolPromptsInternal.kt \[6057 行，自有\]  
　   定位 9 internalToolCategoriesEn / 3044 internalToolCategoriesCn  
　   拆分 InternalCategoriesEn / InternalCategoriesCn 再按工具域拆列表；原 object 保持顺序与参数逐项一致  
　10. libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt \[5636 行，来源复核后设计\]  
　   定位 149 run / 428 inpaint / 680 diagnoseBlank / 894 loraNode / 1058 swapOp / 1274 ditEdit / 1830 wanVideo / 2681 runRolled / 4158 parseProbe / 4761 jsSmoke / 4886 pluginGraph / 5055 pluginsFromDisk / 5222 aspectProbe  
　   拆分 InpaintOps / VideoOps / ProbeOps / PluginGraphOps；保留请求分发与取消

## 同包拆分方案 11–20

11. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt \[5495 行，来源复核后设计\]  
　   定位 379 buildApkInternal / 1416 modifyApk / 2705 injectNodeJsNativeLibs / 2882 addPythonAppFilesToAssets / 3401 addHtmlFilesToAssets / 4465 buildWebViewBehaviorBlock  
　   拆分 ApkModification / NativeInjection / WebAssetWriter；签名、临时目录和提交顺序在 builder  
　12. K/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt \[5097 行，自有\]  
　   定位 128 initCatalogSchema / 275 initStateSchema / 566 browseSavedLibrary / 726 getCollectionOutline / 856 getOccurrenceQuestions / 998 getQuestionsByIds / 1137 searchKeyword / 1566 getPracticeSession / 1958 applyAnswerInsideTransaction / 2817 addQuestionsToCollection / 3106 updateOccurrenceQuestion / 3684 mergeCollections / 3774 createMockExamSession / 3942 getWeakPointsAnalysis / 4091 importExternalMedicalCatalogSqlite / 4549 stepBuildFts4IndexBatch  
　   拆分 CatalogSchema / StudySchema / PracticeQueries / FtsBatch / CatalogImport；原类持两库连接、ATTACH 和事务  
　13. K/data/repository/ChatHistoryManager.kt \[4827 行，自有\]  
　   定位 114 ChatExportProgress / 386 consumeImportedChat / 477 importOperitChatHistoriesStream / 594 importConversationAuditPackageStream / 1121 resolveAnchoredMessageLocked / 1292 deleteChatGroup / 1406 deleteGroup / 1559 deleteMessageVariant / 1691 updateMessage / 1795 repairAssistantReplayHistory / 2041 commitConversationCompaction / 2431 deleteMessagesFrom / 2806 createSubagentChat / 2929 createNewChat / 3402 createBranch / 3712 exportChatHistoriesToDownloadsInternal / 3875 exportLongTextHistories / 3967 importChatHistoriesFromUri  
　   拆分 HistoryImport / VariantMutations / ReplayRepair / HistoryExport；锁、Room 写入、分支提交继续归原类  
　14. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppWebViewCards.kt \[4825 行，来源复核后设计\]  
　   定位 211 LongPressMenuStylePreview / 445 AdBlockCard / 674 AdBlockSubscriptionSelectorDialog / 850 CustomRulesSection / 942 BrowserAdvancedConfigCard / 1933 ViewportModeSelector / 2083 selectFlavor / 2231 BrowserToolbarCard / 2315 FullscreenModeCard / 2553 ShareReceiveRows / 2725 LandscapeModeCard / 2938 AwakeModeOption / 3213 ErrorPageConfigCard / 3409 SpecialSettingsCard / 4436 FailoverAdvancedRow / 4588 CustomHtmlEditorRow  
　   拆分 AdBlockCards / ViewportCards / ToolbarCards / ErrorPageCards；共用表单草稿与保存事件  
　15. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt \[4773 行，来源复核后设计\]  
　   定位 134 isOwnInjectionMarker / 163 onUserInteraction / 535 launchFileChooserIntent / 1009 showPreview / 1687 WebViewScreen / 1862 usesPageEdgeColor  
　   拆分 FileChooserCoordinator / PreviewContent / WebViewContent；Activity 保持系统注册、结果及生命周期  
　16. apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt \[4741 行，KEEP\_COMPAT 冻结\]  
　   定位 123 OpenAIChatRequestFeatureCompiler / 601 tryHandleOpenAiImageResponse / 888 createChatRequestObject / 1151 buildMessagesAndCountTokens / 1666 StreamEmitter / 2013 parseXmlToolCalls / 2742 processResponsesStreamingEvent / 3233 processStreamingResponse / 3420 executeResumableResponsesStream / 4073 sendMessage  
　   拆分 ChatRequestMapping / XmlToolParsing / ResponsesEventDecoding；只供后续独立兼容评审，流会话、取消及 JNI 均不动  
　17. K/runtime/browser/browser/BrowserPageExecutionSupport.kt \[4676 行，自有\]  
　   定位 290 injectBrowserElementInteractionHelper / 1389 browserTextSelectionScript / 2538 playwrightLikeInputRuntimeJs / 3999 resolveElementRect / 4140 runPlaywrightLikeCode  
　   拆分 InteractionScripts / SelectionScripts / PlaywrightRuntime / RectMapping；原入口注入脚本和校验 WebSession 代际  
　18. K/ui/common/composedsl/ToolPkgComposeDslScreen.kt \[4636 行，自有\]  
　   定位 227 ComposeDslFilePickerMode / 294 parseComposeDslFilePickerRequest / 784 ToolPkgComposeDslPage / 1143 dispatchActionInternal / 1333 render / 1803 dispatchActionInternal / 1922 render / 2258 renderComposeDslAlertDialogNode / 2633 RenderCanvasNode / 3332 applySingleModifierOp / 3595 applyTapGesturesModifierOp / 3679 applyDragGesturesModifierOp  
　   拆分 DslPickerParsing / DialogNodes / CanvasNodes / ModifierOps；动作分发与权限仍归宿主  
　19. K/runtime/browser/browser/BrowserWebViewSupport.kt \[4485 行，自有\]  
　   定位 256 configureWebView / 1366 createBrowserHostCallbacks / 2764 navigateSessionBackOnMain / 3063 buildBrowserState / 3243 requestSessionThumbnailOnMain / 3544 applyBrowserAdBlockElementRulesOnMain / 3824 resolveTarget / 3927 handleNavigationOverrideOnMain / 4376 closeSession  
　   拆分 BrowserViewSetup / HostCallbacks / ThumbnailRequests / NavigationOverrides；原会话唯一持有 WebView、关闭和返回  
　20. K/data/repository/MemoryRepository.kt \[4367 行，自有\]  
　   定位 1801 runSearchMemoriesWithDebug / 2393 searchChunksInDocument / 2676 rebuildVectorIndices / 3087 createMemory / 3275 updateMemory / 3490 mergeMemoriesByUuids / 3843 exportMemoriesToJson / 3938 importMemoriesFromJson / 4151 approveProposal  
　   拆分 MemorySearch / VectorRebuild / MemoryTransfer / ProposalProjection；ObjectBox、索引代际与写序留原仓储

## 同包拆分方案 21–30

21. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/Strings.kt \[4350 行，来源复核后设计\]  
　   定位 337 moduleImportFailed / 421 depProjectCount / 572 screenAwakeTimeoutValue / 776 remainingDaysOnLaunchMessage / 983 batchImportResult / 1142 templateImported / 1725 builtinPluginDescription / 1951 chatEndpointDefaultHint / 2404 localMcpBindFailed / 2713 goFrameworkTip / 3037 pythonProcessExited / 3243 whatsNewTitle / 3402 hostsMappingParsedCount / 3854 fileLibraryItemCount / 3929 playStoreAppCount  
　   拆分 Strings 保留语言选择与 Context，提取 ModuleLabels / PluginLabels / LibraryLabels 代理；校验与 A–E 键一致  
　22. K/feature/chat/viewmodel/ChatViewModel.kt \[4349 行，自有\]  
　   定位 122 ChatHistoryDisplayMode / 159 logSpeechState / 457 setAutoSwitchChatOnCharacterSelect / 1283 shareMessages / 3283 executeCommandInWorkspace / 3685 startConversationAuditPaging / 4088 speakMessage  
　   拆分 ChatSharing / WorkspaceCommands / AuditPaging / ChatSpeech；ViewModel 保留 scope 和状态发布  
　23. K/runtime/extensions/toolpkg/PackageManager.kt \[4311 行，自有\]  
　   定位 1185 mergePackageScanCandidateResults / 2335 parseJsPackage / 2597 installOrUpdateStandaloneArtifact / 2740 installOrUpdateToolPkgArtifact / 2914 installDebugToolPkg / 3113 refreshExternalPackagesForDebug / 3323 enablePackage / 3479 validatePackageEnvironment  
　   拆分 PackageScanMerge / JsMetadataParsing / ArtifactInstall / PackageEnvironment；注册、授权与回滚单点提交  
　24. K/runtime/tools/builtin/standard/StandardFileSystemTools.kt \[4225 行，自有\]  
　   定位 373 handleSpecialFileRead / 756 readFileFull / 883 readFileBinary / 965 readFile / 1079 readFilePart / 1162 writeFile / 1306 writeFileBinary / 1422 deleteFile / 1620 moveFile / 1792 copyFileCrossEnvironment / 1986 copyDirectoryCrossEnvironment / 2111 copyFile / 2327 makeDirectory / 2452 findFiles / 2636 findMatchingFiles / 2742 fileInfo / 2881 zipFiles  
　   拆分 FileReads / FileWrites / CrossEnvironmentCopy / ArchiveOps；保留路径校验与权限分发  
　25. apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt \[4023 行，KEEP\_COMPAT 冻结\]  
　   定位 120 PromptHookToolSchemaCodec / 193 TurnTokenSnapshot / 1209 estimateRequestWindowFromMemory / 1352 sendMessage / 1935 enhanceToolDetection / 2093 buildTruncatedToolRepairSuffix / 2301 processStreamCompletion / 2633 finalizeAssistantResponse / 2709 handleToolInvocation / 2871 processToolResults / 3658 getAvailableToolsForFunction  
　   拆分 PromptSchemaCodec / RequestBudget / StreamFinalization / ToolResults；仅作独立兼容设计，持久化与终态留在原类  
　26. libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt \[3931 行，来源复核后设计\]  
　   定位 201 ReaderCanvasSurface / 320 canTurn / 543 settlePageTurn / 720 tapScrollPage / 812 showComposeAccessibilityMenu / 2040 ScrollPageStack / 2167 drawScrollPageContent / 2285 SimulationPageStack / 2644 drawCurlFrontShadows / 2813 ReaderPageCanvas / 3059 drawSelectionStylePreview / 3268 drawTextBackground / 3447 drawRoleCast / 3755 drawVisualTip  
　   拆分 ScrollPages / CurlDrawing / SelectionDrawing / RoleDrawing；翻页手势和无障碍状态留宿主  
　27. K/runtime/browser/browser/BrowserDownloadSupport.kt \[3844 行，自有\]  
　   定位 297 toJson / 811 startHttpDownload / 891 startInlineDownload / 1262 renameDownloadedFile / 1430 mergeM3u8PackageToMp4 / 1923 runHttpTask / 2051 downloadSegment / 2122 runM3u8Task / 2292 configureTaskSegments / 2404 mergeCompletedTask  
　   拆分 HttpTransfers / SegmentScheduling / M3u8Merge / DownloadNaming；下载任务、重试和完成通知不分叉  
　28. K/integration/ai/engines/ConversationTools.kt \[3684 行，自有\]  
　   定位 205 invoke / 375 handleFsList / 458 handleFsRead / 527 handleFsSearch / 626 handleFsViewImage / 778 handleArtifactView / 850 handleArtifactExport / 1057 handleFsEdit / 1152 handleFsWrite / 1239 commitWorkspaceFileWrite / 1501 handleFsWriteBegin / 1659 handleFsWriteCommit / 1765 handleFsDelete / 1907 executeTerminalCommand / 2234 handleMemorySearch / 2377 handlePlanUpdate / 2484 handleImageGenerate  
　   拆分 WorkspaceReads / StagedWrites / TerminalCommands / MemoryQueries；保留授权代际、提交锁与审计  
　29. libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt \[3468 行，来源复核后设计\]  
　   定位 127 ReadBookController / 362 previewBrightness / 903 directReaderWindow / 1293 publishDirectReaderPageWindow / 1646 startReaderChapterPagination / 1790 applyDirectReaderPaginationBatch / 1851 onAppThemeChanged / 2123 onMenuItemSelected / 2257 getActionMenuItems / 2467 handleEffect / 2808 onKeyDown / 2935 completeComposePageTurn / 3027 crossComposeChapterBoundary / 3161 centeredReaderMessagePage  
　   拆分 PageWindow / ChapterPagination / MenuActions / PageTurnEffects；控制器唯一发布窗口和翻页  
　30. K/platform/services/core/MessageProcessingDelegate.kt \[3446 行，自有\]  
　   定位 213 MessageProcessingDelegate / 389 launchConversationTitleGeneration / 496 SendUserMessageTurnState / 795 detachStreamingAiMessage / 899 cancelMessageInternal / 1138 sendUserMessage / 1196 submitUserMessage / 1298 submitExternalEngineTurn / 1444 executeSendUserMessageTurn / 1683 finishSendUserMessageTurn / 1783 prepareSendUserMessageTurn / 1990 prepareAssistantRequest / 2208 submitAssistantResponse / 2382 collectAssistantResponseStream / 2701 completeAssistantResponse / 2870 handleAssistantTurnFailure / 3043 regenerateAiMessageVariant  
　   拆分 TitleGeneration / SendPreparation / EngineSubmission / StreamCollection / TurnFailure；代际、取消和终态在原委托

## Markdown 统计与边界

严格按小写 .md 得 7,060 份，忽略大小写为 7,064 份，另 4 份在 .cxx。小写口径为 Git 跟踪 888、work 恢复区 4,249、.cxx 依赖 1,923。Git 中 docs 588。来源清单豁免 72 份，门禁读 816 份，再扣 132 份技能原文后 684 份参与目录生成输入，其中 16 份模板、许可或夹具不套用正文样式，668 份受管。完整目录跳过自身、专项目录和 123 份历史目录文件，按主题应收 559 行。专项目录核对 103/103。CONTEXT:65 附近题库算法及 84–91 附近对话细节宜下沉到已有契约，以索引保留状态所有者、兼容边界与迁移指针。  
　668 份未见 BOM、CRLF、缺末尾换行、异常 H1、跳级、围栏、表格、本地链接和常见锚点问题。30 篇超过 400 行无常见导航标识，含生成目录。文件名 3 个大小写混用，中文英文混用 0，162 个含连字符、459 个含下划线、122 个两者兼有，类别可重叠。历史日期、镜像、生态入口优先豁免。ADR 不补号，保留浏览器专项缺号 20，UI 专项 01 冲突按完整名称引用。103 个 index 中 89 个含 verification\_pending，按文字命中统计，不等同 89 项均未交付。257 份 TODO 文档含该标记。  
　全盘小写口径 BOM 0，CRLF 1,074，缺末尾换行 535。对受管范围外只做聚合测量，应用相同语法可能误判上游格式，禁止据此整理缓存、原文或恢复区。长文和路径复核清单见方案。

## 长文导航复核

563 apps/android/src/main/java/com/kiyori/platform/util/stream/README.md  
　1236 apps/android/src/main/java/com/kiyori/runtime/tools/javascript/README.md  
　510 config/architecture/README.md  
　1400 docs/CATALOG.md  
　547 docs/TODO/agent\_task\_and\_project\_workspace/index.md  
　1108 docs/TODO/ai\_chat\_experience\_refinement/index.md  
　578 docs/TODO/api\_provider\_configuration\_redesign/index.md  
　626 docs/TODO/document\_workbench/02\_professional\_workbench.md  
　942 docs/TODO/document\_workbench/index.md  
　608 docs/TODO/documentation\_system\_refinement/index.md  
　651 docs/TODO/kazumi\_anime/index.md  
　1194 docs/TODO/kiyori\_architecture\_refactor/14\_validation\_command\_catalog.md  
　567 docs/TODO/kiyori\_browser\_product\_completion/05\_download\_center\_and\_settings.md  
　2222 docs/TODO/kiyori\_browser\_product\_completion/13\_player\_online\_playback\_reliability\_and\_compatibility.md  
　507 docs/TODO/memory\_knowledge\_refinement/index.md  
　1901 docs/TODO/mt\_file\_manager\_replica/index.md  
　747 docs/TODO/music\_player\_migration/index.md  
　736 docs/TODO/toolbox\_refinement/index.md  
　1196 docs/TODO/ui\_style\_unification/index.md  
　525 docs/TODO/unified\_accounts\_and\_engines/index.md  
　842 docs/TODO/unified\_model\_capability\_and\_resumable\_execution/index.md  
　1124 docs/doc-src/architecture/anima\_local\_generation.md  
　445 docs/doc-src/architecture/anima\_qnn\_flexible\_canvas.md  
　2022 docs/doc-src/architecture/browser\_plugin\_platform.md  
　530 docs/doc-src/architecture/document\_workbench.md  
　649 docs/doc-src/architecture/music\_player.md  
　671 docs/doc-src/contracts/ai\_execution.md  
　434 docs/doc-src/contracts/extensions\_workspace.md  
　660 tools/adb/JS\_ADB\_README.md  
　574 tools/adb/JS\_ADB\_README\_zh.md

## 健壮性分母与反例

主业务 2,440 文件。原文双叹号 382 处、精确 getOrThrow 调用 88 处、仅空白的 Exception catch 49 处。屏蔽注释、字符串和字符字面量后，双叹号 308、getOrThrow 88、空 Exception 82，后者含只有注释的清理块。词法筛选不含插值内代码，不能等价为崩溃数。日志另扫 apps 主与兼容源码，52 行同时匹配日志、敏感关键词及变量特征。MCPStarter:286 输出键名与配置状态，HttpLogSanitizer:38–45 忽略值，不能按关键词定性泄密。风险优先按 LOG-01/02 核实。

## 清理分级明细 1

S Page K/app/ai/shell/KiyoriApplicationSettingsPages.kt:405 KiyoriNavigationSettingsPage · 私有顶层函数，仅声明，未见字符串或反射入口  
　S Composable K/feature/chat/components/ChatArea.kt:1918 MessageActionMenuDivider · 私有顶层函数，仅声明，未见字符串或反射入口  
　S Composable K/feature/demo/components/PermissionLevelCard.kt:1255 getPermissionLevelDescription · 私有顶层函数，仅声明，未见字符串或反射入口  
　S 占位或备份 docs/.META/Legacy/TODO/.gitkeep · 0 字节，单一占位，无路径消费者  
　V Composable K/app/ai/shell/KiyoriAccountSheets.kt:129 KiyoriConnectedServicesSectionHeader · 文档或测试，核对 API、动态注册与测试契约  
　V Composable K/app/ai/shell/KiyoriBilibiliAccountSection.kt:119 KiyoriBilibiliAccountSummaryCard · 零，核对 API、动态注册与测试契约  
　V Composable K/app/ai/shell/KiyoriDoubaoAccountSection.kt:76 KiyoriDoubaoAccountSummaryCard · 零，核对 API、动态注册与测试契约  
　V class K/capability/engines/ConversationRoute.kt:11 SelectionTimepoint · 零，核对 API、动态注册与测试契约  
　V class K/capability/engines/ConversationRoute.kt:57 PlanModelStepId · 零，核对 API、动态注册与测试契约  
　V class K/capability/engines/DelegatedTask.kt:8 DelegatedTaskState · 零，核对 API、动态注册与测试契约  
　V class K/capability/engines/DelegatedTask.kt:287 GuardedCrossRuntimeCollaborationPort · 文档或测试，核对 API、动态注册与测试契约  
　V class K/capability/engines/EffectiveFeatures.kt:69 EffectiveFeatures · 文档或测试，核对 API、动态注册与测试契约  
　V object K/capability/engines/ToolFailure.kt:71 BraveLlmContextValidator · 文档或测试，核对 API、动态注册与测试契约  
　V object K/data/anima/AnimaGenerationRequest.kt:31 AnimaNoise · 测试，核对 API、动态注册与测试契约  
　V object K/data/anima/AnimaImageExport.kt:19 AnimaImageExport · 文档或测试，核对 API、动态注册与测试契约  
　V class K/data/anima/AnimaResultStore.kt:17 AnimaResultStore · 文档或测试，核对 API、动态注册与测试契约  
　V class K/data/anima/AnimaWorkspacePreset.kt:9 AnimaWorkspacePresets · 文档或测试，核对 API、动态注册与测试契约  
　V class K/data/engines/ConversationChoiceWriter.kt:68 ConversationChoiceWriter · 文档或测试，核对 API、动态注册与测试契约  
　V object K/data/imagegeneration/LocalImageExports.kt:13 LocalImageExports · 测试，核对 API、动态注册与测试契约  
　V class K/data/imagegeneration/LocalImageLogSummary.kt:6 LocalImageLogSummary · 测试，核对 API、动态注册与测试契约  
　V class K/data/imagegeneration/LocalPromptLibrary.kt:16 LocalPromptLibraryStore · 零，核对 API、动态注册与测试契约  
　V Composable K/design/theme/KiyoriPressable.kt:269 KiyoriSeparatedFeedbackTarget · 零，核对 API、动态注册与测试契约  
　V Composable K/design/theme/KiyoriSettingsIconColors.kt:13 resolveSettingsIconColors · 文档或测试，核对 API、动态注册与测试契约  
　V Composable K/feature/chat/components/ChatArea.kt:1871 CompactMessageActionMenuItem · 测试，核对 API、动态注册与测试契约  
　V Composable K/feature/chat/components/ChatStatisticsLedgerComponents.kt:80 StatisticsCompactRow · 零，核对 API、动态注册与测试契约  
　V Composable K/feature/chat/components/engine/EngineActivityPanel.kt:53 EngineActivityPanel · 文档或测试，核对 API、动态注册与测试契约  
　V Composable K/feature/chat/details/WorkspaceComponents.kt:122 WorkspaceHeading · 零，核对 API、动态注册与测试契约  
　V Composable K/feature/chat/details/WorkspaceComponents.kt:202 WorkspaceMetricTile · 零，核对 API、动态注册与测试契约  
　V Composable K/feature/chat/details/WorkspaceComponents.kt:278 WorkspaceDisclosureCard · 零，核对 API、动态注册与测试契约  
　V Composable K/feature/chat/details/WorkspaceComponents.kt:559 WorkspaceFilters · 零，核对 API、动态注册与测试契约  
　V Composable K/feature/chat/details/WorkspaceComponents.kt:707 WorkspaceRow · 零，核对 API、动态注册与测试契约  
　V Composable K/feature/settings/screens/ContextSummarySettingsScreen.kt:969 ChatRequestLimitSection · 文档或测试，仅同文件声明，复核历史描述  
　V Composable K/feature/settings/screens/ContextSummarySettingsScreen.kt:1025 SubagentEngineSettingsEntrySection · 文档或测试，仅同文件声明，复核历史描述  
　V Composable K/feature/settings/screens/TokenUsageStatisticsComponents.kt:88 UsageSegmentedBar · 零，核对 API、动态注册与测试契约  
　V Composable K/feature/toolbox/ToolboxPage.kt:935 ToolboxMenuAction · 零，核对 API、动态注册与测试契约  
　V Composable K/integration/ai/KiyoriBangumiAccountSection.kt:60 KiyoriBangumiAccountSummaryCard · 零，核对 API、动态注册与测试契约  
　V Composable K/integration/ai/KiyoriGitHubAccountSection.kt:73 KiyoriGitHubAccountSummaryCard · 零，核对 API、动态注册与测试契约  
　V object K/integration/ai/accounts/UsagePresentation.kt:72 UsagePresentationBuilder · 文档或测试，核对 API、动态注册与测试契约  
　V object K/integration/ai/engines/ModelDirectory.kt:71 ModelDirectoryBuilder · 文档或测试，核对 API、动态注册与测试契约  
　V object K/platform/browser/KiyoriBrowserNavigationPolicy.kt:6 KiyoriBrowserNavigationPolicy · 测试，核对 API、动态注册与测试契约  
　V class K/platform/engines/dsh/DshGatewayTransport.kt:12 DshMuxSubscribeFrame · 文档或测试，核对 API、动态注册与测试契约  
　V class K/platform/engines/market/ExternalEcosystemMarkets.kt:13 MarketEcosystem · 零，核对 API、动态注册与测试契约  
　V object K/platform/engines/market/ExternalEcosystemMarkets.kt:79 CodexPluginMarketClient · 文档或测试，核对 API、动态注册与测试契约  
　V object K/platform/engines/market/ExternalEcosystemMarkets.kt:234 DshPublicMarketClient · 文档或测试，核对 API、动态注册与测试契约  
　V class K/platform/files/KiyoriFilePickerRequests.kt:6 KiyoriFilePickerRequests · 测试，核对 API、动态注册与测试契约  
　V class K/platform/util/stream/StreamOperators.kt:493 TakeCompletedException · 零，核对 API、动态注册与测试契约  
　V class K/runtime/engines/acp/AcpEngineAdapter.kt:67 AcpEngineAdapter · 文档或测试，核对 API、动态注册与测试契约  
　V class K/runtime/engines/dsh/DshProtocolProfile.kt:45 DshConnectionEpochGuard · 测试，核对 API、动态注册与测试契约  
　V object K/runtime/engines/dsh/DshProtocolProfile.kt:64 DshProtocolProfile · 文档或测试，核对 API、动态注册与测试契约  
　V object K/runtime/tools/system/BundledApkIdentity.kt:7 BundledApkIdentity · 测试，核对 API、动态注册与测试契约  
　V Composable K/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:84 drawOnlyWhenVisible · 零，核对 API、动态注册与测试契约  
　V Composable K/ui/components/KiyoriBottomBar.kt:280 KiyoriActionBarAction · 测试，核对 API、动态注册与测试契约  
　V Composable K/ui/components/KiyoriDshControls.kt:456 KiyoriFloatingTopBar · 文档或测试，核对 API、动态注册与测试契约  
　V Composable K/ui/components/KiyoriDshControls.kt:533 KiyoriSectionHeader · 文档或测试，核对 API、动态注册与测试契约  
　V Composable K/ui/components/KiyoriDshLayoutKit.kt:1347 KiyoriBentoMetricTile · 文档或测试，核对 API、动态注册与测试契约  
　V Composable K/ui/components/KiyoriModalSideDrawer.kt:435 rememberSeparatingVerticalFoldLeftPx · 零，核对 API、动态注册与测试契约  
　V Composable K/ui/engines/RuntimeModelSheet.kt:174 RuntimeContextSummaryBar · 零，核对 API、动态注册与测试契约  
　V Composable K/feature/chat/components/part/ToolResultDisplay.kt:158 ToolResultDetailDialog · 本文件单现，核对其他同名、文档或跨端实现  
　V Composable K/feature/settings/screens/ChatHistorySettingsScreen.kt:2084 SectionHeader · 本文件单现，核对其他同名、文档或跨端实现  
　V drawable apps/android/src/main/res/drawable-nodpi/ic\_kiyori\_settings\_header\_top\_refresh.png · 仅见盘点记录，验证变体与打包  
　V drawable apps/android/src/main/res/drawable-nodpi/ic\_kiyori\_settings\_header\_top\_search.png · 仅见盘点记录，验证变体与打包  
　V assets apps/android/src/main/assets/desktop.apk · 测试，需审包和动态加载  
　V assets apps/android/src/main/assets/desktop\_version.txt · 测试，需审包和动态加载  
　V assets apps/android/src/main/assets/dragonbones/models/.keep · 零，需审包和动态加载  
　V assets apps/android/src/main/assets/web/echarts\_template.html · 零，需审包和动态加载  
　V 脚本 ci/script/build\_ffmpegkit\_native\_closure.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 ci/script/build\_player\_native\_closure.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 ci/script/check\_android\_r8.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 ci/script/check\_ubuntu\_apk\_packaging.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 ci/script/check\_ubuntu\_install\_contract.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/adb/execute\_js.bat · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/adb/execute\_js.sh · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/adb/run\_sandbox\_script.bat · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/adb/run\_sandbox\_script.sh · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/android/prune\_android\_history.ps1 · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/android/test/codex/smoke\_local\_app\_server.py · 文档或测试，检查人工 CLI、模块导入与工作流

## 清理分级明细 2

V 脚本 tools/anima/build\_harem\_android\_assets.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/build\_harem\_extra\_steps\_manifest.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/export\_adapter\_onnx.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/export\_qwen\_onnx.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/native\_attention\_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/native\_dit\_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/native\_engine\_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/native\_flow\_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/native\_runtime\_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_cpu\_pipeline.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_execute\_probe.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_generation\_package.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_dla.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_generation\_pipeline.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_graph\_metadata.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_high\_resolution.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_host.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_modulations.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_sampling.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_text\_encoder.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_text\_mnn.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_text\_weights.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_tiled\_decode.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_harem\_vae\_pipeline.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_host\_optimization.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_mnn\_adapter.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_mnn\_qwen.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_mnn\_vae.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_neuron\_compiled\_source.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_onnx\_exact\_nearest.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_text\_storage.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/anima/verify\_upstream\_dit.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/browser/console.fixture.mjs · 测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/browser/text\_selection.fixture.mjs · 测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/browser/translation\_document.fixture.mjs · 测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/browser/viewport\_override.fixture.mjs · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/compose\_dsl/dump\_current\_compose\_dsl\_ui.bat · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/compose\_dsl/host\_runtime\_support.mjs · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/design/color\_inventory.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/environment/repository\_inventory.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/environment/sync\_submodule\_symlinks.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/example\_packages/bilibili\_toolkit.live.mjs · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/example\_packages/browser\_extension\_runtime.fixture.mjs · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/example\_packages/code\_runner\_pty\_fixture.py · 测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/example\_packages/railway.live.mjs · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/example\_packages/railway\_test\_support.mjs · 测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/example\_packages/windows\_agent\_fixture.mjs · 测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/ffmpegkit\_native\_build/run\_host\_openh264\_sanitizer\_matrix.sh · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/ffmpegkit\_native\_build/run\_host\_scheduler\_sanitizer.sh · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/github/commit\_ai.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/legado\_md3/vendor\_library.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/native/build\_flexible\_probe.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/native/verify\_context\_policy.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/native/verify\_flexible\_chain\_device.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/native/verify\_flexible\_engine.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/native/verify\_flexible\_hmx\_client.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/native/verify\_flexible\_text.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/build\_graphs.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/compile\_attention\_probe.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/export\_attention\_probe.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/export\_flexible\_text\_reference.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/vae\_spatial\_reference.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/verify\_explicit\_fp16.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/verify\_flexible\_block.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/verify\_flexible\_text\_accumulation.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/verify\_fp16.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/local\_image\_generation/qnn/verify\_outer.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/localization/add\_string.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/localization/check\_strings.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/localization/count\_ui\_strings.py · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/localization/search\_string.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/realsr\_runtime/generate\_catalog.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/search\_packages/live\_verify.mjs · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/shell\_identity\_launcher/push\_android.bat · 零，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/shower/build\_server.bat · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/shower/kill\_shower\_server.bat · 测试，检查人工 CLI、模块导入与工作流  
　V 脚本 tools/webtoapp/configure\_build.py · 文档或测试，检查人工 CLI、模块导入与工作流  
　V 空叶目录 apps/android/src/flutterFoundation/java/com/kiyori/embedding · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/main/java/com/ai/assistance/operit/core/tools/javascript · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/main/java/com/ai/assistance/operit/ui/features/chat/components/lazy · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/main/java/com/ai/assistance/operit/util/stream · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/main/java/com/kiyori/app/ai/engines · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/main/java/com/kiyori/app/ai/weather · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/main/java/com/kiyori/platform/accounts/google · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/main/java/com/kiyori/platform/accounts/web · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/ai/assistance/operit/core/tools/javascript · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/ai/assistance/operit/data/mcp · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/ai/assistance/operit/integrations/http · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/ai/assistance/operit/util · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/kiyori/app/ai/engines · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/kiyori/app/ai/weather · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/kiyori/feature/chat/util · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/kiyori/feature/toolbox/screens/anima · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/kiyori/integration/anima · 本机现场，核对 sourceSets 和使用者

## 清理分级明细 3

V 空叶目录 apps/android/src/test/java/com/kiyori/platform/accounts/github · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/kiyori/platform/accounts/google · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/kiyori/platform/util/ripgrep · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/android/src/test/java/com/kiyori/ui/markdown · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 apps/antigravity-runtime/src/main/res/drawable · 本机现场，核对 sourceSets 和使用者  
　V 空叶目录 tools/hotbuild · 本机现场，核对 sourceSets 和使用者  
　V 模型夹具 test/internal-cuda-add.onnx · 101 B，rg 未见直接消费者，核对根路径及测试发现  
　V 脚本工厂 K/feature/token/webview/JsScripts.kt:45 · 无显式调用，架构台账跟踪，先处置日志与固定凭据风险  
　K class K/runtime/engines/codex/ManagedCodexLogin.kt:57 CodexManagedLoginChallenge · 白名单  
　K object libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdInspector.kt:33 MmdInspector · 库公开接口与绑定边界  
　K object libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNImageProcess.kt:10 MNNImageProcess · 库公开接口与绑定边界  
　K Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:1559 PreviewUp · 来源锁  
　K Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:1578 PreviewDown · 来源锁  
　K Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:1602 PreviewEmpty · 来源锁  
　K Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:1617 PreviewSampling · 来源锁  
　K object libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt:141 VideoClipEncodeNode · 来源锁  
　K object libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt:220 VideoFirstFrameNode · 来源锁  
　K object libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt:315 VideoSampleSplitNode · 来源锁  
　K object libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt:386 VideoVaeDecodeNode · 来源锁  
　K Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/Studio.kt:78 ScreenTitle · 来源锁  
　K Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/StudioControls.kt:112 StudioTonalButton · 来源锁  
　K Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/StudioControls.kt:146 dangerTextColors · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/core/ui/morph/BookMorphState.kt:303 rememberBookMorphState · 来源锁  
　K class libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/UnavailableMangaModelGateways.kt:37 UnavailableMangaInpaintModelGateway · 来源锁  
　K class libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/UnavailableMangaModelGateways.kt:51 UnavailableMangaVisionModelGateway · 来源锁  
　K object libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelectionCoordinates.kt:13 ReaderSelectionCoordinateMapper · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt:1200 AiChatEffectHandler · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoMetadataSections.kt:844 BookInfoKnowledge · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoMetadataSections.kt:924 BookInfoEvents · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/SystemMenuPage.kt:651 TinyColorSwatch · 来源锁  
　K interface libraries/reader/app/src/main/java/io/legado/app/ui/book/readRecord/ReadRecordOverviewViewModel.kt:109 ReadRecordOverviewEffect · 来源锁  
　K class libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/rule/TxtTocRuleContract.kt:62 TxtTocRuleRenderState · 来源锁  
　K interface libraries/reader/app/src/main/java/io/legado/app/ui/config/downloadCacheConfig/DownloadCacheConfigContract.kt:35 DownloadCacheConfigEffect · 来源锁  
　K class libraries/reader/app/src/main/java/io/legado/app/ui/dict/rule/DictRuleContract.kt:70 DictRuleRenderState · 来源锁  
　K class libraries/reader/app/src/main/java/io/legado/app/ui/highlightTagRule/HighlightTagRuleContract.kt:65 HighlightTagRuleRenderState · 来源锁  
　K interface libraries/reader/app/src/main/java/io/legado/app/ui/tagGroupRule/TagGroupRuleContract.kt:59 TagGroupRuleEffect · 来源锁  
　K class libraries/reader/app/src/main/java/io/legado/app/ui/tagGroupRule/TagGroupRuleContract.kt:61 TagGroupRuleRenderState · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/theme/AdaptivePadding.kt:36 adaptiveVerticalPadding · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeColorSchemeOverride.kt:181 animateColorSchemeAsState · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/util/MiuixUtils.kt:101 AdaptiveTopAppBar · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/util/MiuixUtils.kt:150 BlurredBar · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/checkBox/AppCheckbox.kt:48 AppTriStateCheckbox · 来源锁  
　K class libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/filePicker/FilePickerSheet.kt:16 FilePickerSheetMode · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/lazylist/LazyList.kt:27 ScrollbarLazyColumn · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/menuItem/RoundDropdownMenu.kt:124 RoundDropdownMenuLazy · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/privacy/PrivateLockedContent.kt:234 PrivateMaskTextLines · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/reader/ReaderMenuPrimitives.kt:84 DefaultReaderMenuTopSurface · 来源锁  
　K Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/reader/ReaderMenuPrimitives.kt:92 DefaultReaderMenuBottomSurface · 来源锁  
　K class libraries/reader/app/src/main/java/io/legado/app/utils/ActivityResultContracts.kt:58 StartActivityContract · 来源锁  
　K class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/SecureMemory.kt:211 SensitiveData · 来源锁  
　K class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginModels.kt:575 PluginPayload · 白名单  
　K class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/AiConfig.kt:393 AiSettings · 白名单  
　K class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/AiConfig.kt:406 LrcTask · 白名单  
　K class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/WebApp.kt:137 AnnouncementTriggerMode · 白名单  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/MaterialIconRef.kt:40 MaterialIconBadge · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/MaterialIconRef.kt:54 MaterialIconBadgeRound · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/MaterialIconRef.kt:93 MaterialIconGlyph · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/PreviewPane.kt:132 PreviewTab · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:42 StaggeredAnimatedItem · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:72 breathingFloat · 来源锁

## 清理分级明细 4

K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:93 AnimatedDialogContent · 来源锁  
　K class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:184 RippleAnimState · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:189 rememberRippleAnimatable · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/BgmSelector.kt:620 SelectedBgmItem · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:180 EmptyStatePlaceholder · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:197 LoadingPlaceholder · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:205 ErrorPlaceholder · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:220 CardContent · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:231 CardContentWithSpacing · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:326 WarningCard · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/LanguageSelector.kt:509 LanguageSettingsCard · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/Shimmer.kt:104 PostCardSkeletonList · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/VirtualNavigationBar.kt:158 FloatingVirtualNavigationBar · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaControls.kt:265 WtaCheckbox · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaPreviews.kt:39 WtaSettingsPreview · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AboutScreen.kt:2413 otherProjectsLoading · 来源锁  
　K class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/common/CreateScreenState.kt:3 CreateScreenSection · 来源锁  
　K Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewSplashOverlay.kt:228 ActivationDialog · 来源锁  
　K 适配 libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:61 GenerationLogScreen · tools/nightmare\_mobile/ui\_adaptation.py:659 注入日志页  
　K 适配 libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:63 WebToAppCompatActivity · tools/webtoapp/integration.py:132 注入别名  
　K 适配 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/PermissionConfigScreen.kt:214 PermissionConfigScreen · 上游镜像，保持原文  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_chapter\_item\_divider.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_edit.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_find\_book\_group.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_gradient\_black.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_gradient\_mask.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_gradient\_mask\_land.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_img\_border.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_item\_focused\_on\_tv.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_pause\_anim.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_play\_anim.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_prefs\_color.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_searchview.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_shadow\_bottom.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_shadow\_bottom\_night.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_shadow\_top.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_shadow\_top\_night.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_surface\_variant.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/bg\_textfield\_search.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/font\_bold.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/font\_style.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_add\_online.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_align\_center.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_align\_left.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_arrange.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_arrow\_back.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_arrow\_down.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_arrow\_drop\_down.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_arrow\_drop\_up.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_arrow\_right.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_arrow\_up.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_auto\_page.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_backup.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_baseline\_close.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_baseline\_sort\_24.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_book\_last.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_bottom\_books.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_bottom\_explore.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_bottom\_person.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_bottom\_rss\_feed.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_brightness\_auto.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_bubble\_chart.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_bug\_report.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_cfg\_donate.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_cfg\_replace\_enable.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_change\_source.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_chapter.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_chapter\_list.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_check\_source.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_cn\_convert.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_code.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_create\_folder\_outline.xml · 阅读来源与动态资源，保留

## 清理分级明细 5

K drawable libraries/reader/app/src/main/res/drawable/ic\_cursor\_left.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_cursor\_right.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_custom\_text.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_daytime.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_dottedline.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_drag\_handle.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_exchange.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_exchange\_order.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_expand\_more.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_fast\_forward.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_fast\_rewind.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_file.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_fill\_colors.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_filter.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_find\_replace.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_folder.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_folder\_open.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_format\_italic.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_fullscreen.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_github.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_groups\_fill.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_header.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_help.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_image.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_import.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_interface\_setting.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_locate.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_lock\_outline.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_menu.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_menu\_open.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_more\_vert.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_next.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_outline\_cloud\_24.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_padding.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_palette.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_praise\_filled.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_previous.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_read\_aloud.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_refresh.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_restore.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_return.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_scan.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_scoring.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_screen.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_search.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_segment.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_select\_all.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_select\_from.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_select\_invert.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_shadow.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_share.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_share\_layout.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_shortcut\_books.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_shortcut\_read\_aloud.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_shortcut\_recent.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_sort.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_speed.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_star.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_star\_border.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_star\_fill.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_storage\_black\_24dp.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_swap\_horiz.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_text\_weight\_0.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_text\_weight\_1.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_text\_weight\_2.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_timer\_black\_24dp.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_title\_font.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_underline.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_update.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_view\_quilt.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_visibility\_off.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/ic\_visibility\_on.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/image\_legado.png · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/image\_rss.jpg · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/left\_fade.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/legado\_md3\_ic\_brightness.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/recyclerview\_divider\_horizontal.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/recyclerview\_divider\_vertical.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/rounded\_rect.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/rounded\_top\_corners.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/selector\_common\_bg.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/selector\_fillet\_btn\_bg.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/selector\_tv\_black.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/shape\_card\_view.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/shape\_circle.xml · 阅读来源与动态资源，保留

## 清理分级明细 6

K drawable libraries/reader/app/src/main/res/drawable/shape\_fillet\_btn\_press.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/shape\_pop\_checkaddshelf\_bg.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/shape\_radius\_10dp.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/shape\_radius\_1dp.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/shape\_space\_divider.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/shape\_text\_cursor.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/shape\_translucent\_card.xml · 阅读来源与动态资源，保留  
　K drawable libraries/reader/app/src/main/res/drawable/tab\_right\_fade.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/activity\_file\_manage.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/activity\_qrcode\_capture.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/activity\_translucence.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/dialog\_custom\_group.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/dialog\_wait.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/item\_1line\_text.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/item\_change\_source.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/item\_file.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/item\_icon\_preference.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/item\_path\_picker.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/item\_source\_import.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/item\_text.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/popup\_action.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/view\_detail\_seek\_bar.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/view\_load\_more.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/view\_navigation\_badge.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/view\_simple\_counter.xml · 阅读来源与动态资源，保留  
　K layout libraries/reader/app/src/main/res/layout/view\_toast.xml · 阅读来源与动态资源，保留  
　K xml libraries/reader/app/src/main/res/xml/about.xml · 阅读来源与动态资源，保留  
　K xml libraries/reader/app/src/main/res/xml/legado\_md3\_network\_security\_config.xml · 阅读来源与动态资源，保留  
　K xml libraries/reader/app/src/main/res/xml/pref\_config\_aloud.xml · 阅读来源与动态资源，保留  
　K xml libraries/reader/app/src/main/res/xml/pref\_config\_backup.xml · 阅读来源与动态资源，保留  
　K xml libraries/reader/app/src/main/res/xml/pref\_config\_cover.xml · 阅读来源与动态资源，保留  
　K xml libraries/reader/app/src/main/res/xml/pref\_config\_other.xml · 阅读来源与动态资源，保留  
　K xml libraries/reader/app/src/main/res/xml/pref\_config\_read.xml · 阅读来源与动态资源，保留  
　K xml libraries/reader/app/src/main/res/xml/pref\_config\_theme.xml · 阅读来源与动态资源，保留  
　K xml libraries/reader/app/src/main/res/xml/pref\_main.xml · 阅读来源与动态资源，保留  
　K assets apps/android/src/main/assets/emoji/angry/angry\_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/angry/angry\_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/angry/angry\_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/angry/angry\_4.gif · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/angry/angry\_5.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/angry/angry\_6.gif · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/confused/confused\_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/confused/confused\_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/confused/confused\_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/confused/confused\_4.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/confused/confused\_5.png · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/confused/confused\_6.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/confused/confused\_7.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/crying/crying\_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/crying/crying\_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/crying/crying\_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/crying/crying\_4.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/crying/crying\_5.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/crying/crying\_6.png · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/happy/happy\_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/happy/happy\_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/happy/happy\_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/happy/happy\_4.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/happy/happy\_5.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/like\_you/like\_you\_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/like\_you/like\_you\_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/like\_you/like\_you\_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/like\_you/like\_you\_4.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/like\_you/like\_you\_5.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/like\_you/like\_you\_6.gif · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/miss\_you/miss\_you\_1.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/miss\_you/miss\_you\_2.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/miss\_you/miss\_you\_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/miss\_you/miss\_you\_4.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/miss\_you/miss\_you\_5.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/miss\_you/miss\_you\_6.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/sad/sad\_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/sad/sad\_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/sad/sad\_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/sad/sad\_4.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/sad/sad\_5.gif · CustomEmojiRepository.kt:299,309,324 枚举

## 清理分级明细 7

K assets apps/android/src/main/assets/emoji/sad/sad\_6.gif · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/speechless/speechless\_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/speechless/speechless\_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/speechless/speechless\_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/speechless/speechless\_4.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/speechless/speechless\_5.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/speechless/speechless\_6.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/surprised/surprised\_1.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/surprised/surprised\_2.webp · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/surprised/surprised\_3.gif · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/surprised/surprised\_4.jpg · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/emoji/surprised/surprised\_5.gif · CustomEmojiRepository.kt:299,309,324 枚举  
　K assets apps/android/src/main/assets/js/katex.LICENSE.txt · 许可原文  
　K assets apps/android/src/main/assets/js/terser.LICENSE · 许可原文  
　K assets apps/android/src/main/assets/licenses/commonmark.LICENSE.txt · 许可原文  
　K assets apps/android/src/main/assets/licenses/libreofficekit.MPL-2.0.txt · 许可原文  
　K assets apps/android/src/main/assets/templates/android/app/.gitignore · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/android/app/src/main/res/xml/backup\_rules.xml · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/android/app/src/main/res/xml/data\_extraction\_rules.xml · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/android/.gitignore · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/.gitignore · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/project.pbxproj · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/project.xcworkspace/contents.xcworkspacedata · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/project.xcworkspace/xcshareddata/WorkspaceSettings.xcsettings · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcworkspace/contents.xcworkspacedata · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcworkspace/xcshareddata/WorkspaceSettings.xcsettings · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Contents.json · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-20x20@1x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-20x20@2x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-20x20@3x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-29x29@1x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-29x29@2x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-29x29@3x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-40x40@1x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-40x40@2x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-40x40@3x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-60x60@2x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-60x60@3x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-76x76@1x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-76x76@2x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-83.5x83.5@2x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/LaunchImage.imageset/Contents.json · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/LaunchImage.imageset/LaunchImage@2x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/LaunchImage.imageset/LaunchImage@3x.png · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/lib/main.dart · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/linux/.gitignore · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/macos/.gitignore · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcodeproj/project.pbxproj · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcworkspace/contents.xcworkspacedata · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/Contents.json · WorkspaceUtils.kt:758 模板目录

## 清理分级明细 8

K assets apps/android/src/main/assets/templates/flutter/test/widget\_test.dart · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/flutter/windows/.gitignore · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/java/src/main/java/com/kiyori/app/Calculator.java · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/java/src/main/java/com/kiyori/app/Main.java · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/java/src/main/resources/application.properties · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/java/src/test/java/com/kiyori/app/CalculatorTest.java · WorkspaceUtils.kt:758 模板目录  
　K assets apps/android/src/main/assets/templates/shared/android-tools/aapt2-arm64-v8a · WorkspaceUtils.kt:758 模板目录  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon01.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon02.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon03.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon04.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon05.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon06.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon07.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon08.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon09.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon10.bmp · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/grid.frag · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/grid.vert · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd.frag · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd.vert · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd\_edge.frag · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd\_edge.vert · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd\_ground\_shadow.frag · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd\_ground\_shadow.vert · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/shadow\_shader.frag · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/shadow\_shader.vert · Saba 原版 native 资源  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon01.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon02.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon03.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon04.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon05.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon06.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon07.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon08.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon09.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/mmd/src/main/assets/mmd\_common\_toon/toon10.bmp · AndroidAssetSupport.cpp:127 动态拼名  
　K assets libraries/webtoapp/src/main/assets/licenses/musl.COPYRIGHT.txt · 许可原文  
　K 脚本 ci/script/check\_ubuntu\_rootfs\_asset.py · 独立终端制品校验入口  
　K 脚本 ci/test/music\_source\_bridge.test.cjs · 测试发现或单独执行  
　K 脚本 ci/test/test\_accessibility\_apk\_audit.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_android\_coexistence.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_android\_dependencies.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_android\_history.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_android\_r8.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_android\_toolchains.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_anima\_sdk\_cache.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_anima\_toolchain.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_architecture\_layout.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_browser\_page\_diagnostics.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_browser\_runtime\_ownership.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_builtin\_accessibility.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_cmake\_git\_source.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_compose\_dsl\_shapes.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_conversation\_audit\_deletion.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_conversation\_audit\_queries.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_cross\_environment\_copy\_binary\_safety.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_data\_capability\_ownership.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_design\_inventory\_paths.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_design\_theme\_contracts.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_documentation.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_ffmpeg\_runtime.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_formal\_readiness.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_github\_forge\_publish\_asset\_preservation.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_gradle\_jdk\_selection.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_image\_link\_xml.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_localizations.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_markdown\_links.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_message\_processing\_dex.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_nightmare\_adaptation.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_normalize\_lint\_baseline.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_office\_native\_bridge.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_office\_native\_build.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_office\_native\_package.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_office\_resources.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_office\_samples.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_player\_assets.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_pr\_check.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_qnn\_sdk\_converter.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_quickjs\_header.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_realsr\_runtime.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_repo\_hygiene.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_repository\_inventory.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_shell\_presentation\_contracts.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_shower\_build\_server.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_status\_bar\_appearance.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_toolpkg\_debug\_paths.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_toolpkg\_sync.py · pr-check.yml:82 自动发现  
　K 脚本 ci/test/test\_ubuntu\_apk\_packaging.py · pr-check.yml:82 自动发现  
　K 脚本 tools/anima/test\_adapter\_reference.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_aggregate\_quality.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_block\_reference.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_calibrate\_dit.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_compare\_generation.py · 测试发现或单独执行

## 清理分级明细 9

K 脚本 tools/anima/test\_compilation\_cache.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_dit\_reference.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_export\_calibrated\_dit.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_export\_graph\_fixtures.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_harem\_text\_reference.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_hybrid\_block.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_model\_recipe.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_onnx\_vae\_output.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_output\_layout\_repair.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_package\_contract.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_quantization\_ablation.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_quantized\_sampling.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_sampling\_reference.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_split\_attention.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_turbo\_source.py · 测试发现或单独执行  
　K 脚本 tools/anima/test\_verify\_calibrated\_dit.py · 测试发现或单独执行  
　K 脚本 tools/compose\_dsl/java-suspend-lifecycle.test.mjs · 测试发现或单独执行  
　K 脚本 tools/compose\_dsl/toolpkg\_api\_runtime.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/bilibili\_target.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/browser\_development.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/builtin\_reliability.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/code\_runner\_runners.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/http\_bridge.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/linux\_ssh.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/office\_console.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/office\_suite.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/qweather.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/railway.test.mjs · 测试发现或单独执行  
　K 脚本 tools/example\_packages/test\_audit\_packages.py · 测试发现或单独执行  
　K 脚本 tools/example\_packages/windows\_agent\_launcher.test.ps1 · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/native/test\_build\_native.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/native/test\_flexible\_runtime\_build.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_constant\_free\_model.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_device\_attention\_probe.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_export\_global\_block.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_flexible\_canvas.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_flexible\_package\_contract.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_fp16\_math.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_grouped\_query\_reindex.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_half\_bmm\_reference.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_hexagon\_inputs.py · 测试发现或单独执行  
　K 脚本 tools/local\_image\_generation/qnn/test\_vae\_local\_boundary.py · 测试发现或单独执行  
　K 脚本 tools/mihomo\_runtime/test\_tun\_handoff.py · 测试发现或单独执行  
　K 脚本 tools/nightmare\_mobile/test\_audit\_apk.py · 测试发现或单独执行  
　K 脚本 tools/nightmare\_mobile/test\_native\_build.py · 测试发现或单独执行  
　K 脚本 tools/nightmare\_mobile/test\_package\_anima.py · 测试发现或单独执行  
　K 空叶目录 apps/android/src/compatibility/aidl/android/view/accessibility · 稳定来源集  
　K 空叶目录 apps/android/src/compatibility/aidl/com/ai/assistance/operit/provider · 稳定来源集  
　K 空叶目录 apps/android/src/compatibility/java/com/ai/assistance/operit/core/subpack · 稳定来源集  
　K 空叶目录 apps/android/src/compatibility/java/com/ai/assistance/operit/util/ripgrep · 稳定来源集  
　K 占位或备份 apps/android/objectbox-models/default.json.bak · UID 备份  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/LaunchImage.imageset/LaunchImage.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app\_icon\_1024.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app\_icon\_128.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app\_icon\_16.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app\_icon\_256.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app\_icon\_32.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app\_icon\_512.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app\_icon\_64.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/web/icons/Icon-maskable-192.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/web/icons/Icon-maskable-512.png · 上游、模板或模块构建输入  
　K 占位或备份 apps/android/src/main/assets/templates/flutter/windows/runner/resources/app\_icon.ico · 上游、模板或模块构建输入  
　K 占位或备份 extensions/windows\_control/resources/pc\_agent/kiyori-pc-agent/data/.gitkeep · 发布包数据或日志目录  
　K 占位或备份 extensions/windows\_control/resources/pc\_agent/kiyori-pc-agent/logs/.gitkeep · 发布包数据或日志目录  
　K 占位或备份 libraries/llama/consumer-rules.pro · 上游、模板或模块构建输入  
　K 占位或备份 libraries/mmd/consumer-rules.pro · 上游、模板或模块构建输入  
　K 占位或备份 libraries/reader/app/src/main/java/io/legado/app/ui/config/labConfig/LabConfig.kt · 上游、模板或模块构建输入  
　K 占位或备份 libraries/reader/modules/book/consumer-rules.pro · 上游、模板或模块构建输入  
　K 占位或备份 libraries/webtoapp/upstream/app/src/main/assets/sample\_projects/python-django-ar/mysite/\_\_init\_\_.py · 上游、模板或模块构建输入  
　K 占位或备份 libraries/webtoapp/upstream/app/src/main/assets/sample\_projects/python-django-en/mysite/\_\_init\_\_.py · 上游、模板或模块构建输入  
　K 占位或备份 libraries/webtoapp/upstream/app/src/main/assets/sample\_projects/python-django/mysite/\_\_init\_\_.py · 上游、模板或模块构建输入  
　K 同字节配置1 apps/android/objectbox-models/default.json · 模型与历史夹具  
　K 同字节配置1 apps/android/src/test/resources/objectbox/model-before-build-layout-move.json · 模型与历史夹具  
　K 同字节配置2 extensions/apktool/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/context\_limiter\_c/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/custom\_ai\_provider/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/debug\_msg\_dump/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/deepsearching/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/desktop\_widget\_demo/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/dino\_runner/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/github/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/linux\_ssh/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/message\_insert/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/qqbot/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/remote\_kiyori/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/sidebar\_account\_book/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/sidebar\_bing\_action/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/sidebar\_model\_sites/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/sidebar\_opencode/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/sidebar\_sillytavern/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/subagent/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/template\_try/tsconfig.json · 各包独立编译入口  
　K 同字节配置2 extensions/windows\_control/tsconfig.json · 各包独立编译入口  
　K 同字节配置3 extensions/deepseek\_web\_search/tsconfig.json · 独立搜索包编译入口  
　K 同字节配置3 extensions/openai\_web\_search/tsconfig.json · 独立搜索包编译入口

## 审查记录

### LOG-01 · P1 · 控制台回调将整条消息、来源与提示框默认值交给日志器

令牌页与 WebView 日志 · 风险 · 重大 · 条件成立 · 成本中 · 回归风险高

**影响对象**　开发者、Agent

**场景**　在令牌配置页加载能产生控制台消息或提示框的网页。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 在令牌配置页加载能产生控制台消息或提示框的网页。

**当前行为**　TokenConfigWebViewScreen:139 创建 WebViewConfig。其 148–152 传递消息与来源，183、194、206 还记录弹窗文本及默认值。AppLogger.d 转交 KiyoriLogger.d，后者在 160 行执行统一脱敏。

**预期行为**　使用无效哨兵覆盖 console、alert、confirm、prompt 与 URL，内存、文件及导出均不含哨兵，交互回调仍正常。

**影响**　未标注的自由文本可能不匹配脱敏规则。无法据此断定凭据已落盘。

**证据**　源码 · TokenConfigWebViewScreen:139 创建 WebViewConfig。其 148–152 传递消息与来源，183、194、206 还记录弹窗文本及默认值。AppLogger.d 转交 KiyoriLogger.d，后者在 160 行执行统一脱敏。 · 本地 main 68fc7760，静态只读 · apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:148

**位置**　apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:148-152 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:183-206 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/token/TokenConfigWebViewScreen.kt:139-139 · related\_logic  
　apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:159-161 · related\_logic

**修改建议**　在回调处只保留事件类别、等级与行号，卸下消息、URL 和默认值。沿用现有日志所有者。

**验收标准**　使用无效哨兵覆盖 console、alert、confirm、prompt 与 URL，内存、文件及导出均不含哨兵，交互回调仍正常。

**未验证**　受控 WebView 与日志导出验证待执行。

### LOG-02 · P1 · 旧脚本保留固定令牌样式常量及响应头、正文预览输出

令牌页脚本工厂 · 风险 · 重大 · 条件成立 · 成本中 · 回归风险高

**影响对象**　开发者、Agent

**场景**　复查旧脚本被重新接线时的输出与存储边界。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 复查旧脚本被重新接线时的输出与存储边界。

**当前行为**　JsScripts.kt:75–87 有固定值及本地存储分支，100、104 输出响应头集合及正文前 100 字符，170、208 输出跟踪标识和删除响应。脚本方法只找到声明，未证实被活跃页面注入。

**预期行为**　用合成回包检查脚本不包含固定凭据、不默认写入令牌，控制台不出现哨兵。

**影响**　重新接线可能暴露响应内容，固定值来源和有效性未知。

**证据**　源码 · JsScripts.kt:75–87 有固定值及本地存储分支，100、104 输出响应头集合及正文前 100 字符，170、208 输出跟踪标识和删除响应。脚本方法只找到声明，未证实被活跃页面注入。 · 本地 main 68fc7760，静态只读 · apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt:75

**位置**　apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt:75-104 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt:167-208 · related\_logic  
　config/architecture/inherited-runtime-sources.txt:753-753 · related\_logic

**修改建议**　停止输出完整头、正文和标识。由凭据所有者离线核对来源，确认有效则依授权处置。移除固定值分支前复核兼容和生成调用，缺少授权要显式失败。

**验收标准**　用合成回包检查脚本不包含固定凭据、不默认写入令牌，控制台不出现哨兵。

**未验证**　尚缺注入调用证据，禁止使用实际值试连。

### ARCH-01 · P1 · 天气、设置和聊天的同域边被宽泛禁止根拦截

Android 包所有权 · 风险 · 重大 · 已确认依据 · 成本中 · 回归风险高

**影响对象**　开发者、Agent

**场景**　按源 owner 与目标前缀分组 ARCH001 至 ARCH005。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 按源 owner 与目标前缀分组 ARCH001 至 ARCH005。

**当前行为**　天气 206 条中 191 条来自工具箱，设置组件 95 条中 84 条来自设置，聊天组件 81 条中 75 条来自聊天。检查器在 2209 行附近先匹配 forbidden，再考虑 allowed。WeatherRepository:5–9 导入本域 provider 和 domain。

**预期行为**　每条保留的内部依赖有可核实方向。反向依赖、全限定名绕行与未登记文件仍使测试失败。

**影响**　内部合法性待审的导入与运行时反向依赖同时报错，直接扩大允许根无法区分。

**证据**　源码 · 天气 206 条中 191 条来自工具箱，设置组件 95 条中 84 条来自设置，聊天组件 81 条中 75 条来自聊天。检查器在 2209 行附近先匹配 forbidden，再考虑 allowed。WeatherRepository:5–9 导入本域 provider 和 domain。 · 本地 main 68fc7760，静态只读 · ci/script/check\_architecture\_boundaries.py:2206

**位置**　ci/script/check\_architecture\_boundaries.py:2206-2249 · related\_logic  
　config/architecture/package-ownership.toml:2281-2300 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:1-10 · related\_logic

**修改建议**　先以负例固定跨层禁线，细分同包职责和依赖方向，再处理跨域入口。保持现有包名，不全局翻转优先级。

**验收标准**　每条保留的内部依赖有可核实方向。反向依赖、全限定名绕行与未登记文件仍使测试失败。

### ARCH-02 · P2 · 标准天气工具直接引用 feature 天气实现 15 次

天气能力与工具执行器 · 风险 · 一般 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　跟踪 AI 工具查询与城市管理。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 跟踪 AI 工具查询与城市管理。

**当前行为**　StandardWeatherTools.kt 的 15 条直接依赖指向 feature.toolbox.weather。buildStatus 接收 WeatherRepository。

**预期行为**　15 条归零，人工入口与 AI 工具共享同一仓储、缓存与权限。

**影响**　工具执行层依赖具体实现，后续 UI 拆分容易重复维护缓存、城市或凭据。

**证据**　源码 · StandardWeatherTools.kt 的 15 条直接依赖指向 feature.toolbox.weather。buildStatus 接收 WeatherRepository。 · 本地 main 68fc7760，静态只读 · apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWeatherTools.kt:40

**位置**　apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWeatherTools.kt:40-82 · related\_logic  
　apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWeatherTools.kt:235-256 · related\_logic

**修改建议**　在 capability 定义查询与管理接口，由 integration 装配并委托原 WeatherRepository。按原语义返回失败和授权结果。

**验收标准**　15 条归零，人工入口与 AI 工具共享同一仓储、缓存与权限。

### ARCH-03 · P2 · 44 条继承边全部由预期 1 次变成 0 次

依赖继承台账 · 风险 · 一般 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　比较继承账本和本轮命中计数。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 比较继承账本和本轮命中计数。

**当前行为**　ARCH013 的 44 项均为 expected 1, found 0。脚本仅在禁用或超出允许根时消耗继承边。

**预期行为**　每条注销有替代或删除证据，ARCH013 为零且无新增豁免。

**影响**　旧路径、移动符号或规则变化可共同造成失配，不能据此判断源代码已删除。

**证据**　源码 · ARCH013 的 44 项均为 expected 1, found 0。脚本仅在禁用或超出允许根时消耗继承边。 · 本地 main 68fc7760，静态只读 · ci/script/check\_architecture\_boundaries.py:2215

**位置**　ci/script/check\_architecture\_boundaries.py:2215-2249 · related\_logic  
　config/architecture/inherited-dependency-edges.json:1-1 · related\_logic

**修改建议**　逐行核对文件、import、全限定引用及改名前后所有者。仅注销已失效记录，不补录新增越界。

**验收标准**　每条注销有替代或删除证据，ARCH013 为零且无新增豁免。

### ARCH-04 · P1 · Room 实现为 37，机器快照为 34，执行契约仍写当前 33

Room、备份和文档 · 风险 · 重大 · 已确认依据 · 成本中 · 回归风险高

**影响对象**　开发者、Agent

**场景**　对照数据库迁移注册、恢复契约与架构基线。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 对照数据库迁移注册、恢复契约与架构基线。

**当前行为**　AppDatabase.kt:1402 定义 37，1438–1440 注册 34→35→36→37。stable-identifiers.txt:8 预期 34，ai\_execution.md:630 写当前 33，unified\_accounts\_and\_engines.md:41 已记 37。

**预期行为**　当前描述指向同一版本。旧库样本经迁移、备份还原、失败回滚后数据一致，未验证现场单独列出。

**影响**　恢复和备份审阅容易误选迁移上限，旧快照掩盖需要单独判断的文件变化。

**证据**　源码 · AppDatabase.kt:1402 定义 37，1438–1440 注册 34→35→36→37。stable-identifiers.txt:8 预期 34，ai\_execution.md:630 写当前 33，unified\_accounts\_and\_engines.md:41 已记 37。 · 本地 main 68fc7760，静态只读 · apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1402

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1402-1440 · related\_logic  
　config/architecture/stable-identifiers.txt:8-8 · related\_logic  
　docs/doc-src/contracts/ai\_execution.md:630-630 · related\_logic  
　docs/doc-src/contracts/unified\_accounts\_and\_engines.md:41-44 · related\_logic

**修改建议**　纠正现行文档，保留历史版本叙述。核验跨版本升级和备份恢复后再审阅字面量与哈希差异，禁止倒改 schema 或批量重录。

**验收标准**　当前描述指向同一版本。旧库样本经迁移、备份还原、失败回滚后数据一致，未验证现场单独列出。

**未验证**　覆盖升级、真机恢复与失败注入仍为 verification\_pending。

### ARCH-05 · P2 · ARCH050 报缺少 content，但实现已通过具名参数传递

浏览器主题与结构检查 · 风险 · 一般 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　复核 4 条浏览器主题诊断。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 复核 4 条浏览器主题诊断。

**当前行为**　KiyoriBrowserTheme.kt:13–18 调用 MaterialTheme 并传入 content = content、宿主字体及解析后的颜色和形状。检查仍要求独立中性调色板。

**预期行为**　正常委托通过，丢弃 content 或绕开主题失败，深浅色与多窗口另行验收。

**影响**　按旧文本恢复实现可能与统一主题设计冲突。

**证据**　源码 · KiyoriBrowserTheme.kt:13–18 调用 MaterialTheme 并传入 content = content、宿主字体及解析后的颜色和形状。检查仍要求独立中性调色板。 · 本地 main 68fc7760，静态只读 · apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:7

**位置**　apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:7-18 · related\_logic  
　ci/script/check\_architecture\_boundaries.py:1443-1463 · related\_logic

**修改建议**　核准现行主题决策，补齐具名参数和错误内容的正反例，按语义修订过时断言。

**验收标准**　正常委托通过，丢弃 content 或绕开主题失败，深浅色与多窗口另行验收。

### CLEAN-01 · P3 · 三个顶层私有 Compose 函数无引用

设置、聊天与权限 UI · 优化 · 轻微 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　按名称在声明文件与全仓复查，再排除系统注册及反射。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 按名称在声明文件与全仓复查，再排除系统注册及反射。

**当前行为**　KiyoriNavigationSettingsPage、MessageActionMenuDivider、getPermissionLevelDescription 全仓各仅一处声明，均为 private。相邻页面、菜单和权限视觉说明另有实现。

**预期行为**　三个标识无残留，调用侧 API 不变，设置导航、聊天菜单与权限说明通过回归。

**影响**　维护者可能继续修改无法进入的呈现逻辑。

**证据**　源码 · KiyoriNavigationSettingsPage、MessageActionMenuDivider、getPermissionLevelDescription 全仓各仅一处声明，均为 private。相邻页面、菜单和权限视觉说明另有实现。 · 本地 main 68fc7760，静态只读 · apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriApplicationSettingsPages.kt:404

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriApplicationSettingsPages.kt:404-441 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:1917-1923 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/demo/components/PermissionLevelCard.kt:1254-1267 · related\_logic

**修改建议**　只删除对应注解和函数体，重算引用后移除其独占 import。保留同文件其他成员、历史路由和字符串资源。

**验收标准**　三个标识无残留，调用侧 API 不变，设置导航、聊天菜单与权限说明通过回归。

### CLEAN-02 · P2 · 按文件名计数会误报枚举资源与构建期注入

资源和源码适配器 · 风险 · 一般 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　交叉搜索资产文件名和生成器中的符号。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 交叉搜索资产文件名和生成器中的符号。

**当前行为**　53 个表情文件无逐名引用。CustomEmojiRepository 两次枚举后打开。MMD 通过 basename 拼接路径。Nightmare 适配脚本注入 GenerationLogScreen，WebToApp 通过别名注入兼容 Activity。

**预期行为**　动态资源、两个适配符号、上游锁与模板保留，变体审计能找到调用和输入。

**影响**　机械删除会破坏默认表情、渲染或生成代码编译。

**证据**　源码 · 53 个表情文件无逐名引用。CustomEmojiRepository 两次枚举后打开。MMD 通过 basename 拼接路径。Nightmare 适配脚本注入 GenerationLogScreen，WebToApp 通过别名注入兼容 Activity。 · 本地 main 68fc7760，静态只读 · apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:296

**位置**　apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:296-324 · related\_logic  
　libraries/mmd/src/main/cpp/android/AndroidAssetSupport.cpp:127-127 · related\_logic  
　tools/nightmare\_mobile/ui\_adaptation.py:659-659 · related\_logic  
　tools/webtoapp/integration.py:132-132 · related\_logic

**修改建议**　为每类资产登记加载器。构建期注入与源码镜像按 KEEP\_COMPAT 处理。

**验收标准**　动态资源、两个适配符号、上游锁与模板保留，变体审计能找到调用和输入。

### LAYOUT-01 · P2 · 模块清单和 reader 映射落后于 settings

构建与仓库布局 · 风险 · 一般 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　逐个解析根 include 和 projectDir。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 逐个解析根 include 和 projectDir。

**当前行为**　根声明 18 个 ID。REPOSITORY\_LAYOUT 列出 13 个，缺 webtoapp、webtoapp:shell、agent-runtime-contract、codex-runtime、antigravity-runtime。reader 实际映射到 app 及 modules 子目录。CONTEXT 和 ci/README 亦保留旧数量。

**预期行为**　18 个 ID 与路径双向核对，子模块 gitlink 无变化。

**影响**　可能漏审伴生应用或混淆逻辑模块与物理目录。

**证据**　源码 · 根声明 18 个 ID。REPOSITORY\_LAYOUT 列出 13 个，缺 webtoapp、webtoapp:shell、agent-runtime-contract、codex-runtime、antigravity-runtime。reader 实际映射到 app 及 modules 子目录。CONTEXT 和 ci/README 亦保留旧数量。 · 本地 main 68fc7760，静态只读 · settings.gradle.kts:26

**位置**　settings.gradle.kts:26-60 · related\_logic  
　docs/doc-src/dev-core/REPOSITORY\_LAYOUT.md:47-72 · related\_logic  
　CONTEXT.md:156-156 · related\_logic  
　ci/README.md:30-30 · related\_logic

**修改建议**　用 settings 为唯一来源，布局列精确映射，其他文档链接布局或质量矩阵。区分 Gradle ID 和进程名。

**验收标准**　18 个 ID 与路径双向核对，子模块 gitlink 无变化。

### DOC-01 · P2 · 完整目录缺一条受控项目记忆链接

文档生成器 · 风险 · 一般 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　运行 check\_documentation.py 并在内存调用 catalog\_content 比对。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 运行 check\_documentation.py 并在内存调用 catalog\_content 比对。

**当前行为**　816 文件报 1 项。docs/CATALOG.md 第 45 行后缺 2026-12-25-test-parallelism-and-dsh-controls-kit.md。docs/TODO/catalog.md 匹配 103 个专项。 缺项源为 .agents/project-memory/2026-12-25-test-parallelism-and-dsh-controls-kit.md。

**预期行为**　两份目录均与内存生成相同，文档检查退出 0。

**影响**　生成器校验失败，按目录浏览时漏项。

**证据**　源码 · 816 文件报 1 项。docs/CATALOG.md 第 45 行后缺 2026-12-25-test-parallelism-and-dsh-controls-kit.md。docs/TODO/catalog.md 匹配 103 个专项。 缺项源为 .agents/project-memory/2026-12-25-test-parallelism-and-dsh-controls-kit.md。 · 本地 main 68fc7760，静态只读 · docs/CATALOG.md:44

**位置**　docs/CATALOG.md:44-47 · related\_logic  
　ci/script/check\_documentation.py:309-317 · related\_logic

**修改建议**　在获准写主仓的后续批次同步派生目录，仅审阅应有的一行新增。

**验收标准**　两份目录均与内存生成相同，文档检查退出 0。

### DOC-02 · P2 · Windows 示例路径和旧脚本样例不再对应仓库

脚本开发指南 · 风险 · 一般 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　从指南第 84 行的 extensions 目录顺序执行到 Windows 示例。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 从指南第 84 行的 extensions 目录顺序执行到 Windows 示例。

**当前行为**　166、175、896 行仍指向 examples，168、177 指向 extensions。799 行将不存在的 extensions/various\_output.ts 作为实物样例。

**预期行为**　按平台检查示例输入和脚本入口存在，路径静态校验分开处理生成文件。

**影响**　按文档生成文件后，读者可能在错误目录查找。

**证据**　源码 · 166、175、896 行仍指向 examples，168、177 指向 extensions。799 行将不存在的 extensions/various\_output.ts 作为实物样例。 · 本地 main 68fc7760，静态只读 · docs/SCRIPT\_DEV\_GUIDE.md:84

**位置**　docs/SCRIPT\_DEV\_GUIDE.md:84-84 · related\_logic  
　docs/SCRIPT\_DEV\_GUIDE.md:166-177 · related\_logic  
　docs/SCRIPT\_DEV\_GUIDE.md:799-799 · related\_logic  
　docs/SCRIPT\_DEV\_GUIDE.md:896-896 · related\_logic

**修改建议**　统一示例输入目录，标记由读者创建的文件，替换 5.4 为已验证示例或明确是历史说明。

**验收标准**　按平台检查示例输入和脚本入口存在，路径静态校验分开处理生成文件。

### DOC-03 · P3 · 同专项重复 01，长文导航存在覆盖缺口

专项命名与导航 · 优化 · 轻微 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　复核专项目录中编号和页内导航标记。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 复核专项目录中编号和页内导航标记。

**当前行为**　ui\_style\_unification 同时有 01\_full\_inventory 和 01\_material\_design\_plan。浏览器专项缺 20。30 篇超过 400 行的维护文档未匹配常见页内导航，其中含派生目录。

**预期行为**　新增同号、未闭合标记有负例，历史编号和生成目录不被机械重排。

**影响**　编号无法单独定位，长文查找成本升高。

**证据**　源码 · ui\_style\_unification 同时有 01\_full\_inventory 和 01\_material\_design\_plan。浏览器专项缺 20。30 篇超过 400 行的维护文档未匹配常见页内导航，其中含派生目录。 · 本地 main 68fc7760，静态只读 · docs/TODO/ui\_style\_unification/01\_full\_inventory.md:1

**位置**　docs/TODO/ui\_style\_unification/01\_full\_inventory.md:1-1 · related\_logic  
　docs/TODO/ui\_style\_unification/01\_material\_design\_plan.md:1-1 · related\_logic  
　ci/script/check\_documentation.py:97-115 · related\_logic

**修改建议**　保留旧编号，用完整文件名明确顺序。新增编号查重，历史缺号不填。先比对长文主题和手工目录，再标记可生成区。

**验收标准**　新增同号、未闭合标记有负例，历史编号和生成目录不被机械重排。

### DOC-04 · P2 · 完成态元数据与待现场验收同时存在

专项归档 · 风险 · 一般 · 已确认依据 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　筛选 complete 或 completed 后检查正文及分项。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 筛选 complete 或 completed 后检查正文及分项。

**当前行为**　enterprise\_product\_audit/index.md:2 写 completed，第 57 行仍列真机、断电、多进程、实网、云备份及 Release/R8 待验收。89 个专项 index 含 verification\_pending 字样。

**预期行为**　历史原件、日期和哈希不变，所有未验证项保留可定位责任入口。

**影响**　按头部状态批量归档将隐藏未覆盖场景。

**证据**　源码 · enterprise\_product\_audit/index.md:2 写 completed，第 57 行仍列真机、断电、多进程、实网、云备份及 Release/R8 待验收。89 个专项 index 含 verification\_pending 字样。 · 本地 main 68fc7760，静态只读 · docs/TODO/enterprise\_product\_audit/index.md:2

**位置**　docs/TODO/enterprise\_product\_audit/index.md:2-6 · related\_logic  
　docs/TODO/enterprise\_product\_audit/index.md:55-57 · related\_logic  
　docs/TODO/agreement\_version\_confirmation/index.md:8-12 · related\_logic

**修改建议**　拆清审计完成与产品验收状态。只归档已验证阶段证据，活跃入口保留待验收项。

**验收标准**　历史原件、日期和哈希不变，所有未验证项保留可定位责任入口。

### SIZE-01 · P2 · 长文件拆分要保留连接、锁和提交的唯一所有者

题库数据库与聊天仓储 · 优化 · 一般 · 设计建议 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　在超过千行的文件中先分离纯映射和无状态查询。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 在超过千行的文件中先分离纯映射和无状态查询。

**当前行为**　QuestionBankDatabase 有 5,097 行，包含建表、练习、导入和 FTS；ChatHistoryManager 有 4,827 行，同时负责导入导出、修复和分支。

**预期行为**　公开及 JVM 调用面不变，事务、失败回滚、历史导入导出和搜索回归相同。

**影响**　跨文件移动时若新增连接、scope 或 writer，会改变事务与恢复时序。

**证据**　源码 · QuestionBankDatabase 有 5,097 行，包含建表、练习、导入和 FTS；ChatHistoryManager 有 4,827 行，同时负责导入导出、修复和分支。 · 本地 main 68fc7760，静态只读 · apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:24

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:24-81 · related\_logic  
　apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:477-477 · related\_logic  
　apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3402-3402 · related\_logic

**修改建议**　保留同包门面和外部签名，用显式参数传递现有连接或冻结输入。先独立迁出纯函数。

**验收标准**　公开及 JVM 调用面不变，事务、失败回滚、历史导入导出和搜索回归相同。

### ROB-01 · P2 · 环境非空约束和跨环境异常集中在同一实现

沙箱文件工具 · 风险 · 一般 · 条件成立 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　检查非法环境、空值与跨引擎复制中途失败。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 检查非法环境、空值与跨引擎复制中途失败。

**当前行为**　SandboxFileSystemTools 命中 29 处双叹号和 10 处 getOrThrow。list\_files 与 file\_exists 先分派引擎，复制路径递归读取和建目录。已有环境判断可排除部分空值。

**预期行为**　空环境、未知引擎、中途取消与复制失败均有确定结果，不能把部分复制报为成功。

**影响**　未来分派变动若破坏非空约束，错误结果构造也可能抛错。计数不证明崩溃。

**证据**　源码 · SandboxFileSystemTools 命中 29 处双叹号和 10 处 getOrThrow。list\_files 与 file\_exists 先分派引擎，复制路径递归读取和建目录。已有环境判断可排除部分空值。 · 本地 main 68fc7760，静态只读 · apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:124

**位置**　apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:124-158 · related\_logic  
　apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:539-574 · related\_logic

**修改建议**　在参数解析边界形成成对的非空环境和引擎标识，沿原错误结果传播并保留取消。

**验收标准**　空环境、未知引擎、中途取消与复制失败均有确定结果，不能把部分复制报为成功。

**未验证**　需要定向故障注入。

### ROB-02 · P2 · 两个录音提供方各有六处空 Exception 捕获

语音转录清理 · 风险 · 一般 · 条件成立 · 成本低 · 回归风险中

**影响对象**　开发者、Agent

**场景**　检查关闭、停止录音和文件收尾。

**操作步骤**　1. 在指定提交定位下列文件和行号，按正文的对应扫描口径复查。  
　2. 检查关闭、停止录音和文件收尾。

**当前行为**　DeepgramSttProvider 与 OpenAISttProvider 各 6 处。Deepgram 的 stopRecordingInternal 在 444–466 行分段清理。

**预期行为**　注入 stop、close、写入失败后其余资源仍释放，损坏音频不作为正常结果，日志无音频或密钥。

**影响**　单个资源释放失败可能不可诊断，独立清理仍需继续执行。

**证据**　源码 · DeepgramSttProvider 与 OpenAISttProvider 各 6 处。Deepgram 的 stopRecordingInternal 在 444–466 行分段清理。 · 本地 main 68fc7760，静态只读 · apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:436

**位置**　apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:436-467 · related\_logic  
　apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:370-490 · related\_logic

**修改建议**　区分可重复关闭和写入失败。保留原始失败，记录脱敏操作类型与结果，协程取消继续传播。

**验收标准**　注入 stop、close、写入失败后其余资源仍释放，损坏音频不作为正常结果，日志无音频或密钥。

**未验证**　尚未执行录音或资源释放故障注入。

## 验证边界与剩余风险

- 静态扫描依赖文件词法和已知注册点，无法证明所有运行时拼接、反射、外部消费及生成变体。保留项优先于任何候选。
- 基线诊断数按脚本逐项统计。多规则共用诊断计一次，单条巨大集合按一条计。未获得 642 条的源提交和差异集。
- 未运行设备、迁移、网络、Release、Gradle 或远端 CI。所有现场结论保留 verification\_pending。未核实固定令牌样式常量的有效性，未使用、导出或尝试认证。
- 同目录 plan.md 是本次独立交接文件，含三张工单表、728 行编号台账、清理明细与漂移复核队列。投稿需总控另行操作。
