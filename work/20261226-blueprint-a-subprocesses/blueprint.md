# 施工图 A · 三个 Android 子进程的启动与外观融合

**交付性质**　2026-12-26，Kiyori `main@68fc7760d3534b1aef3dce568ac951cba609ddd8`，只读设计。配套 [report.json](report.json) 批次 `20261226-blueprint-a-subprocesses-fusion`。基于 [性能初审](../20261226-wave0-perf-apk/report.json)、[Wave 2.1 与 2.2A](../20261226-wave0-perf-apk/plan.md) 和 [UI 初审](../20261226-wave0-ui-audit/report.json)。A01–A06 为主线，带上同波 A08、A10、B05、B12 及三个前缀全部 23 项 P1/P2。Wave 2.2B/C、进程名探测、独立 APK 瘦身及 P3 不在本图。

[阅读](#phase-1) · [图片生成](#phase-2) · [应用工坊](#phase-3) · [共享外观](#phase-4) · [验收](#verify) · [调用索引](#calls) · [报告原始校验输出](#validate)

## 交付次序与读图规则

|阶段|建议涉及文件|可以先交|切换前必须证明|
|---|---:|---|---|
|1 阅读|13 基础 + 15 条件 = 28|首读状态机测试、解码和阅读 UI|服务构造、早到 Provider 与所有非书架入口可安全取得完整配置|
|2 图片生成|27|IO 取证、首窗和原子认领|旋转保留证据，原始操作不重放，语言失败不误重建|
|3 应用工坊|29|真实首批、首页布局、日志和 Node 分单|无快照入口仍先有语言，停止回执能归属到请求|
|4 共享桥接|21|修订仲裁、阅读门控、只读解析测试|复现错根才改变根选择，现场验证字体、删包与功耗|

计数按阶段内去重的候选生产、资源、适配脚本和测试文件，含下文列出的条件项。跨阶段共用路径各计一次，105 个阶段内条目对应 100 条不同路径。引用、原始上游、生成物、只运行的测试、后续 TODO 与正式文档维护不计入。`+` 为拟新增，`?` 为条件补丁。表中范围是未来开发建议，超出 Wave 原单的入口、UI 和测试应独立排期，当前产品仓写入数为零。

所有行号从 1 起，对应基线源码。路径前缀按下表展开，`R/App.kt:101–145` 表示该目录下的文件及闭区间。各阶段末尾列原始定位和测试方法，文中较短的文件名继承所在步骤的路径。草案中状态、辅助函数、回调与测试名均为拟新增或局部替换，省略 import、原样透传参数和 UI 排版。**现有声明以定位处为准**。采用现有模块包和 Gradle 模块名。所有性能数字是验证阈值或源参数，设备结论均为 `verification_pending`。

|代号|相对 Kiyori 根的目录|
|---|---|
|R|`libraries/reader/app/src/main/java/io/legado/app/`|
|N|`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/`|
|U|`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/`|
|W|`libraries/webtoapp/src/main/java/com/webtoapp/`|
|V|`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/`|
|H|`apps/android/src/main/java/com/kiyori/`|
|T|`apps/android/src/test/java/com/kiyori/`|
|RT|`libraries/reader/app/src/test/java/io/legado/app/`|
|NT|`libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/`|
|WT|`libraries/webtoapp/src/test/java/com/webtoapp/embedded/`|
|P|`tools/nightmare_mobile/`|
|Q|`tools/webtoapp/`|
|D|`apps/android/src/main/java/com/kiyori/design/theme/`|
|I|`apps/android/src/main/java/com/kiyori/integration/`|

**共同边界**　`CONTEXT.md:59,69,71`、`docs/doc-src/contracts/legado_md3_reading.md:98–114`、`docs/doc-src/architecture/nightmare_mobile.md:24–35,83–94`、`docs/doc-src/contracts/webtoapp_packaging.md:17–43,55–65`。宿主 `H/app/KiyoriApplication.kt:145–161,786–807` 先按 UID 和进程分派并提前返回。保持进程名、应用和组件身份、API、权限、SP/DataStore、数据库 Schema、版本、导出和工具路由。库无 `:app` 依赖，宿主只实现库定义的插槽。U/V 是固定输入，P/Q 才是修改生成逻辑的入口。禁止直接改 build 输出。

每一节按独立补丁实施。先提失败测试，再接实现，最后切调用者。任何未满足的切换条件都保持该段原行为，不增加第二套偏好、定时猜测、静默替代或生产双跑。UI 状态只在 Main 发布。IO 任务持 application 级作用域或明确的 VM 作用域，取消必须继续抛出。进程只保证本次存活期内的一次性，跨进程死亡仍按已有持久化契约处理。

<a id="phase-1"></a>

## Phase 1 · `:reader`

### 1.1　RA1 先建立首读和发布的两道门

沿 `I/reading/ReaderLauncher.kt:15–45` → `R/ui/main/MainIntent.kt:52–60` 看书架。真正早于 Activity 的是 `H/app/KiyoriApplication.kt:234–245` → `R/embedded/LegadoReaderRuntime.kt:15–26`。保留进程断言、代理、设计安装、非导出接收器、WebView、`ReaderContextOwner.install` 和 Splitties 注入顺序。`R/embedded/ReaderContext.kt:14–23,40–44,84–95` 只准安装一次，必须从 `appCtx` 取 `dataStore`，传真实宿主 Application 会把首个委托绑错目录。`R/data/repository/SettingsRepository.kt:30–42` 有 SP、LocalUiStatus、ShowBrightness 三段迁移。

**补丁 R1**　在 `R/help/config/AppConfigStore.kt:40–83` 拆 `init(context: Context)`。仅锁住任务创建与短发布，IO 取得第一条真实 Preferences，同步接口和非空返回类型保持。原 54–58 及 71–73 的 IOException 会发空值，且 catch 发完就结束。启动失败与真正空库必须分开。下列代码放在原 object，复用 L44 的 scope。

```kotlin
private val startLock = Any()
private var generation = 0L
private var flight: Deferred<Preferences>? = null
internal fun begin(context: Context): Deferred<Preferences> {
    val app = context.applicationContext // App 经 ReaderContext 返回 appCtx
    return synchronized(startLock) {
        flight ?: scope.async { app.dataStore.data.first() }.also { flight = it }
    }
}
internal fun installOnce(context: Context, task: Deferred<Preferences>, initial: Preferences) {
    synchronized(startLock) {
        if (task !== flight || core != null) return
        val store = context.applicationContext.dataStore
        val installed = buildCore(store, initial) // 原 L59–68 原样提取
        core = installed
        observeInstalled(store, installed, generation)
    }
}
fun init(context: Context) {
    if (core != null) return
    val job = begin(context)
    installOnce(context, job, runBlocking { job.await() })
}
```

`init` 留给原同步调用者和测试夹具。切换后受控书架不再执行它。`buildCore(store: DataStore<Preferences>, initial: Preferences): PendingOverlayCore` 保留单键和整批 edit；`observeInstalled(store: DataStore<Preferences>, installed: PendingOverlayCore, epoch: Long)` 只启动一个 scope.launch，collect 每次核对 core 引用与 epoch，直接 `onEmission`，不可 drop(1)，首读到订阅间可能有恢复写入。持续收集 IO 失败保留最后真值和 pending，发布可见的读错误，显式重订时先 join 旧 job，禁止重建 core。L150–155、165–191、258–301 的写实例身份回滚、等值确认和删键不变。沿用 `R/help/config/SettingsWriter.kt:19–50`，不再开一条落盘队列。

`R/App.kt:101–145,178–198` 拆为 `internal fun finishInitialization()` 和调用它的单一协调者。先保持同步链跑测试，门禁通过再由下一步触发。Main 上的 `StateFlow<Boot>` 初值 `Idle`，`Reading(epoch) → Installing → Ready`，异常为 `Failed(stage, code)`。只在 `Reading` 失败且旧 IO 完结、core 为空时持锁清 flight、generation++ 并显式重试。失败只显示阶段与重试/退出，禁止打印偏好。发布前取旧语言、查 `LocalConfig.appLocaleMigrated`（`R/help/config/LocalConfig.kt:20–21,80–84` 的 local SP，预读也放 IO），随后按序启动 Koin、Coil、AppConfig 各 gateway、ReadBookConfig(eagerLoad=false)、迁移、ReaderLocale、昼夜、崩溃处理、生命周期、Rhino、通知渠道、DefaultData，再启动原 L198 起后台工作。`Ready` 必须晚于 L197。将原 L110 标记移到 L142 迁移调用成功后，取值失败不能写标记。`R/data/repository/AppLocaleRepository.kt:16–39,65–80` 是阅读平台与镜像偏好，不能改包级 Locale。`AppLocaleRepository.kt:48–58,74–82` 有镜像相等时不触发写的分支。记录迁移前后 currentLanguage，确认无差量直接结束。若发生写入，在发布标记前通过原队列确认实际持久值，失败留标记为 false。`SettingsWriter.kt:36–63` 吞掉单写异常且等待可超时，不能把 pendingCount 清零当成功。需明确回执时，将本次迁移差量在原写入点接 `AppConfigStore.kt:106–107,193–196` 的 putAllAndAwait，禁止再补一次重复写。若需改变 repository 接口，先另列范围，当前 R2 不切换。SP 与 DataStore 无跨库事务，进程被杀后需依赖原幂等迁移，禁止保证跨崩溃恰一次。Koin 或 Rhino 已安装后的失败只报错退出，禁止原地重跑初始化。

### 1.2　RA1 条件切换与入口矩阵

**重要阻断证据**　Wave 2.1A 原文件集漏掉第二个基类和构造期读者。单改 BaseService.onCreate 会晚于子类字段赋值。原清单不扩时停在 R1 的测试和原同步发布顺序，不能承诺 Main 等待消失。下述 R2 是完整联动补丁，先以假首读屏障做竞态测试。

**仅书架使用异步入口**　新增非导出 `io.legado.app.embedded.ReaderShelfStartActivity : ComponentActivity()`，在阅读清单 L91 前声明 `android:process=":reader"`，沿用 `@style/Base.AppTheme`，无 intent-filter。`ReaderLauncher.openShelf` 的 L16 只替换目标，继续走 L36–52 的快照和无动画逻辑。`openSettings/openReadAloudSettings/openBookSources/openDocument` 原目标不变。新页只认宿主传来的外观，重新用 `MainIntent.createHomeIntent(this)` 构造固定目标，不中转外部组件。Main 在应用初始化末发起 begin，准备页先 accept 快照，再以 lifecycleScope 订阅，显示不读取 Koin 的同极性纯色面。加载期不要组合 AppTheme 或书架。`R/ui/main/bookshelf/BookshelfScreen.kt:982–993` 已有 isInitialLoading 防假空，不删。退出取消页面等待，进程任务照常完成。保留目标 MainActivity L435–447、509–556 原生命周期和路由。

```kotlin
// 拟放在 LegadoReaderRuntime，Main 是唯一安装者
internal suspend fun awaitReady() {
    val task = AppConfigStore.begin(appCtx)
    val first = task.await()
    withContext(Dispatchers.Main.immediate) { finishIfCurrent(task, first) }
}
private fun finishIfCurrent(task: Deferred<Preferences>, first: Preferences) {
    if (task !== activeRead || boot.value !is Boot.Reading) return
    boot.value = Boot.Installing
    AppConfigStore.installOnce(appCtx, task, first)
    app.finishInitialization()
    boot.value = Boot.Ready
}
```

`activeRead` 与 Reading 必须在发起等待前一并赋值，app 仅有 L26 原实例。异常在协调者按上节分类并完成单独的 `CompletableDeferred<Unit>` 就绪信号，失败也要 completeExceptionally。等待方须以自身任务身份和 Ready 双检，不能把上面的 early return 当成功。准备页只在 RESUMED 且尚未转交时启动一次，转交状态随 savedInstanceState 保留，启动成功立即 finish。新 Intent 更新待用快照，广播已接受更高 revision 则不能重放旧值。用 `Intent` 的原外观字段，不把外观以外的 extras 当路由。测冷、温、热三类，额外 Activity 若拖慢可操作帧或改变任务栈即撤回 R2。

|入口和精确位置|就绪前如何处理|
|---|---|
|`R/base/BaseComposeActivity.kt:52–76,88–125,127–132` 与 `R/base/BaseActivity.kt:61–79`|在两基类最早实例初始化块完成同步入口的前置校验，早于派生字段和 `ReaderLocale.context`。`R/embedded/ReaderLocale.kt:31–45` 没宿主语言时读配置，不能依赖 onCreate 才收到的 Intent。前者覆盖 Main、Welcome、CrashReport、Dict、OnLineImport、FileAssociation，后者覆盖 QrCode、FileManage 经 `R/base/VMBaseActivity.kt:7–13`、VerificationCode、OpenUrlConfirm。|
|`R/embedded/ReaderProcessTextActivity.kt:8–9`、`ReaderShortcutActivity.kt:11–12`、`ReaderImportActivity.kt:17–28`、`DocumentReadActivity.kt:22–50`、`R/lib/permission/PermissionActivity.kt:16–33`、`R/receiver/SharedReceiverActivity.kt:11–15`|六个独立入口在首个业务访问前接同一就绪门。可延迟的解析和转发走 lifecycleScope，保证 super 同步调用，销毁不启动新页面。保留导入白名单、文本重建、URI 授权、临时书隔离及权限结果。|
|`R/base/BaseService.kt:28–32,48–78,88–89`|最早 base init 位于子类构造前。先验 `CacheBookService.kt:62–63`、`WebService.kt:68`、`AudioPlayService.kt:104–106`、`BaseReadAloudService.kt:209,252–255`、`HttpReadAloudService.kt:130–135`。入口均在 `R/service/`。不能只守 onCreate。|
|同目录 `CacheBookService:106,124`、`BookSourceCheckService:89,114`、`ExportBookService:131,184`、`WebService:89,121`、`TTSReadAloudService:119,989`、`HttpReadAloudService:374,830`、`AudioPlayService:139,165`、`VideoPlayService:48,77`、`DownloadService:47,62`（均 .kt）|九个服务共用 BaseService，两个朗读经 BaseReadAloudService L303,402。保留通道在提升之前、startId、onBind 和粘性返回。L53–65 另有权限配置的同步等待，不计入 A01 收益。|
|`R/service/WebTileService.kt:23–85` 与 `R/receiver/MediaButtonReceiver.kt:30–54,76–108`|第十个服务单独守听取、点击与启动，保留本地网络权限和前台启动限制。接收器在 handleIntent 前就绪，保留有序广播返回与 abortBroadcast 时机，不能 launch 后才决定中止。|
|`R/api/ReaderProvider.kt:61–84,86–115,126–165`、`R/embedded/ReaderShareProvider.kt:8–14`|onCreate 仅装路由。业务 delete/insert/query 在控制器和 L138 的数据库访问前守门，Binder 工作线程只等最终信号，超时按契约可诊断失败。insert 原 runBlocking 在业务层。主线程本地重入绝不能等自身。update/getType 原拒绝不变，ShareProvider 只读文件协议不引入配置。|

**同步入口的边界**　R2 的目标仅消除受控书架首读等待。历史同步组件若抢先到达，`internal fun requireRuntimeOnMain()` 在 Ready 直接返回，Reading 时只允许衔接原有同步启动语义，即只取纯 IO 的 activeRead 结果再在当前 Main 栈执行同一个 finishIfCurrent，不等主线程 continuation，不持应用锁等待。禁止将此方法当通用 getter 兜底。先证明迁移不切回 Main、无 Installing 重入、组件类静态初始化不早读、服务首启耗时不恶化。若这些条件或同步失败出口不成立，**保留 R1 同步顺序，整个 R2 不切**。不能用超时后空偏好换取成功。独立检查 R2 的门本身没有给既有无配置访问者增加冷启阻塞。

### 1.3　RA2 阅读解码和按需采样

`R/embedded/ReaderDesign.kt:90–129,245–264,288–304` 对齐 `D/KiyoriGlobalAppearance.kt:120–155` 和 `D/KiyoriCrossProcessAppearance.kt:271–280`。只改读取默认与边界，保持 L252 的 `accept(intent: Intent?)`、字段键、相同 revision 内容变更及零修订。旧参数显式传来仍照读，不在库里跑宿主迁移。

```kotlin
val d = ReaderHostAppearance()
val opacity = intent.getIntExtra("kiyori.appearance.liquidGlassOpacity",
    d.liquidGlassOpacityPercent).coerceIn(0, 70)
fun readDp(key: String, default: Float, max: Float) =
    intent.getFloatExtra(key, default).coerceIn(0f, max)
// L291–293 仍用原三个键，对应 d 的 18f、16f、20f 和上界 24f、32f、48f
```

R02-01 这里的 Cast 是**朗读角色分配和背景音乐**。`R/ui/book/read/ReadBookScreen.kt:498–525` → `sheet/ReadAloudCastSheet.kt:143`、`sheet/BgmSceneSheet.kt:130` → `sheet/CastSheetCard.kt:61–76,173–178`。`ReadBookMenuBar.kt:74–91,159,194–205` 已强制实色，backdrop 可空。把 `ReadBookRouteScreen.kt:214–221` 的创建移到 L551–557 后、L727 前，别拿“曾经打开过”的 featureOverlaysInitialized 作为唯一条件。

```kotlin
val needsCard = isTopRoute && (state.activeSheet is ReadBookSheet.RoleCast ||
    state.activeSheet is ReadBookSheet.BgmScene)
val capture = needsCard && state.menuConfig.readMenuBottomBarBlurMode ==
    ReadMenuBlurMode.LiquidGlass && effectsAllowed
val menuBackdrop = if (capture) rememberLayerBackdrop() else null
val captureModifier = if (menuBackdrop != null) Modifier.layerBackdrop(menuBackdrop) else Modifier
```

L734 改 then(captureModifier)，L841 主菜单传 null，L869–871 只给真实卡片传源。Haze 分开按实际 Haze 消费判断，保留原正文排版和翻页。`effectsAllowed` 本阶段用原 API/开关/减少透明约束，Phase 4 改为共享策略。测退出动画、遮挡栈和开合首帧。不要让录制层包含卡片本身。

### 1.4　RA3 书内 UI 独立补丁

|项|具体替换及副作用约束|
|---|---|
|R02-02|`R/ui/book/read/sheet/ReadStyleSheet.kt:59–86` 的 Column 内在扣掉两侧 16dp 后用 BoxWithConstraints，按 `CardTabRow.kt:52–78,106–111,144–178` 实际 labelMediumEmphasized、最宽 SemiBold、每项内距和三段 4dp 计算。仅本实例传 scrollable 与 48dp 槽，原 information/more 分支、selectedTab、onPageChanged 不动。|
|R02-04|`R/ui/book/info/BookInfoHeaderComponents.kt:672–719` 的 FlowRow 每位作者和单作者都用独立 Box，`Modifier.combinedClickable(onClick = { onAuthorClick(false, author) }, onLongClick = { onAuthorClick(true, author) }).sizeIn(minWidth = 48.dp, minHeight = 48.dp)`，单作者仍传 null。来源 L704–715 同样扩大，只保留 onOriginClick。作者长按沿用 `R/ui/book/info/BookInfoViewModel.kt:1635–1644` 的 LONG_CLICK_AUTHOR 与 Search，默认动作说明取 `stringResource(R.string.action_search)`（`libraries/reader/app/src/main/res/values/strings.xml:86`），有书源覆盖时不承诺一定搜索，私密时不创建文本语义。|
|R02-05|`R/ui/book/search/SearchScreen.kt:863–903` 同文件提私有 `@Composable fun QualityField(value: String, label: String, hint: String, change: (String) -> Unit)`，内部 OutlinedTextField 绑定 value、onValueChange、singleLine、label 和 supportingText。沿用 MaterialTheme.shapes、LocalReaderMistTokens 的 sunkenFill 与 cardHairline，错误色走主题。三个 UpdateContentQuality 事件和 StartContentQuality 准入不变，不在组合里解析或保存。|
|R02-06|`R/ui/main/MainNavGraph.kt:786–813` 注入 design 时直接去宿主。只有 else → `R/ui/ai/chat/AiChatScreen.kt:121–141,448–478`。用 48dp IconButton 包 36dp 图标背景，唯一回调复用 L456–465，保留空列表保护和原描述。`SmallPlainButton.kt:17–36` 的全局默认不改。|

```kotlin
// 只给 ReadStyleSheet 的调用设置尺寸，用本地 CompositionLocal 避免改共享签名
internal val LocalCardTabHeight = compositionLocalOf { 32.dp }
val overflow = 4 * maxOf(min48Px, widestPx + 2 * sidePx) +
    3 * gapPx + 2 * trackPadding3Px > availablePx
CompositionLocalProvider(LocalCardTabHeight provides 48.dp) {
    CardTabRow(tabTitles, selectedTab, onTabSelected = select, scrollable = overflow)
}
```

`LocalCardTabHeight` 在 CardTabRow 文件定义并替换 L152，select 是 L73–82 原 lambda。`sidePx` 取等分状态 6dp，滚动状态 L163 自用 12dp。`widestPx` 来自 rememberTextMeasurer，语言、密度、字体变化重测，保留 180dp 上限和完整语义。布局不启动 IO，点击沿用现有作用域。

### 1.5　测试与撤回

- 新 `RT/help/config/ReaderStartupReadinessTest.kt`。`oneFlightAcrossShelfBinderAndService` 用 StandardTestDispatcher、慢首发和三并发请求，断言一次首读、一次安装、一次 collector、Rhino 和通道早于业务。`ioErrorNeverMarksMigration` 分别注入空真值、IOException、迁移抛错，只有成功可 Ready。`oldCollectorCannotUndoOverlay` 按旧发射、A/B 写、A 失败、B 确认喂入，观察无闪回。`serviceConstructorAndBinderDoNotDeadlock` 独立线程模拟 Provider 先到、Main 抢安装及过期任务，失败也释放所有 waiter。R2 增加实际 Manifest 组件启动、双 resume、返回、旋转和进程恢复用例。
- 扩 `RT/embedded/ReaderAppearanceAndLocaleSyncTest.kt`。`glassDefaultsAndHighRangeRoundTrip` 覆盖缺键、0、60、61、70、71 及三个浮点边界和同修订改变。新 `RT/ui/theme/ReaderFusionTest.kt`。`onlyVisibleCastOrBgmCaptures` 统计采样挂载，`tabsAuthorsFiltersAndScrollTargets` 用 320dp、1.6×、多作者和遮罩逐个点按，验证值、长按及嵌入/独立聊天分支。
- 撤回顺序为 R2 入口和调度整体 → R1。UI 的四小项可各自还原。Phase 4 已接线时先撤相应消费点。不删除 settings、local 或重置迁移标记，不改变服务权限。

### 文件清单与初审证据

计划 28 个文件。以下路径使用文首目录代号，标记只修饰紧随其后的路径。

- **现有文件（11）**　`R/help/config/AppConfigStore.kt`、`R/App.kt`、`R/embedded/LegadoReaderRuntime.kt`、`R/embedded/ReaderDesign.kt`、`R/ui/book/read/ReadBookRouteScreen.kt`、`R/ui/book/read/sheet/ReadStyleSheet.kt`、`R/ui/widget/components/tabRow/CardTabRow.kt`、`R/ui/book/info/BookInfoHeaderComponents.kt`、`R/ui/book/search/SearchScreen.kt`、`R/ui/ai/chat/AiChatScreen.kt`、`RT/embedded/ReaderAppearanceAndLocaleSyncTest.kt`
- **新增文件（2）**　`+RT/help/config/ReaderStartupReadinessTest.kt`、`+RT/ui/theme/ReaderFusionTest.kt`
- **仅 R2（15）**　`?I/reading/ReaderLauncher.kt`、`?libraries/reader/app/src/main/AndroidManifest.xml`、`?+R/embedded/ReaderShelfStartActivity.kt`、`?R/base/BaseActivity.kt`、`?R/base/BaseComposeActivity.kt`、`?R/base/BaseService.kt`、`?R/service/WebTileService.kt`、`?R/receiver/MediaButtonReceiver.kt`、`?R/api/ReaderProvider.kt`、`?R/embedded/DocumentReadActivity.kt`、`?R/embedded/ReaderImportActivity.kt`、`?R/embedded/ReaderProcessTextActivity.kt`、`?R/embedded/ReaderShortcutActivity.kt`、`?R/lib/permission/PermissionActivity.kt`、`?R/receiver/SharedReceiverActivity.kt`

|初审编号与优先级|现状|基线文件及行区间|
|---|---|---|
|A01 · P1|Application 阻塞等待首份配置和可能的迁移|`R/help/config/AppConfigStore.kt:51–74,77–81`<br>`R/App.kt:101–145,178–197`<br>`R/embedded/LegadoReaderRuntime.kt:15–26`<br>`H/app/KiyoriApplication.kt:234–309`<br>`R/api/ReaderProvider.kt:61–68,84–115`<br>`libraries/reader/app/src/main/AndroidManifest.xml:114–134`<br>`R/base/BaseComposeActivity.kt:58–90`|
|R01-01 · P1|阅读端把宿主 61–70 截为 60|`R/embedded/ReaderDesign.kt:115–123,252–264,288–301`<br>`D/KiyoriGlobalAppearance.kt:120–153`<br>`D/KiyoriCrossProcessAppearance.kt:170–178,271–280`<br>`H/app/KiyoriApplication.kt:194–205`<br>`H/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:164–178`|
|R02-01 · P2|正文固定菜单仍挂载通用采样层|`R/ui/book/read/ReadBookRouteScreen.kt:214–221,727–735,829–844,867–875`<br>`R/ui/book/read/ReadBookMenuBar.kt:91–92,194–205`<br>`docs/doc-src/contracts/legado_md3_reading.md:89–96`|
|R02-02 · P2|正文样式四选项未启用已有滚动能力|`R/ui/book/read/sheet/ReadStyleSheet.kt:57–86`<br>`R/ui/widget/components/tabRow/CardTabRow.kt:52–76,143–176`|
|R02-04 · P2|书籍详情的作者与来源紧邻且没有统一热区|`R/ui/book/info/BookInfoHeaderComponents.kt:694–715`|
|R02-05 · P2|内容质量筛选仍用三块原生填充输入框|`R/ui/book/search/SearchScreen.kt:33,868–903`|
|R02-06 · P2|内部聊天回到底部按钮关闭了最小尺寸约束|`R/ui/ai/chat/AiChatScreen.kt:449–478`<br>`R/ui/widget/components/button/series/SmallPlainButton.kt:17–37`|

### 回归测试定位与执行

以下为直接受影响及应保持通过的既有回归用例。列出的为基线方法行号和名称。仅文件清单中的测试需要按上文修改。新增用例沿用同模块测试设施，先用可注入的调度器、时钟或假源隔离磁盘与系统服务。

- `RT/help/config/PendingOverlayCoreTest.kt`　58 `写入后立即读到新值-落盘尚未发生`、66 `写入中 collector 回灌旧值不覆盖未落盘的新值`、84 `落盘完成后回灌新值-读取保持新值且 overlay 已清空`、99 `落盘完成后处理到旧回灌-读值不回滚`、115 `批量写入立即生效-单次落盘-回灌确认后清空 overlay`、132 `同 key 连续写入-旧写入落盘不移除新写入的 overlay`、147 `移除写入立即隐藏快照中的旧值`、156 `落盘顺序与提交顺序一致`、168 `写入异常时-overlay仍被清空且回退到磁盘旧值`、201 `同key连续写入-第一次失败第二次成功-最终正确应用第二次的值`、247 `等待批量写入时落盘异常会回滚并传给调用方`、269 `原子 transform 串行读取 overlay 并保持跨字段不变式`、316 `等待原子 transform 落盘失败会回滚并传给调用方`、344 `等待原子 transform 无差量时不入队并立即返回`
- `RT/embedded/ReaderManifestEntryTest.kt`　24 `providerFileNamesResolveToTheCheckedImportEntry`、39 `sPenMappingBelongsToThePrivateReaderActivity`
- `RT/embedded/ReaderAppearanceAndLocaleSyncTest.kt`　28 `acceptEnforcesMonotonicRevisionGuardAndParsesGlobalAppearanceFields`、101 `acceptIgnoresUnrelatedIntentAndClampsScaleBounds`、127 `resolveLocalesForTagMapsAllSupportedLanguageTagsCleanly`
- `RT/data/repository/AppLocaleRepositoryTest.kt`　19 `initialization_keepsPersistedLanguageWhenPlatformLocalesAreNotReady`、30 `setLanguage_updatesPlatformStateAndMirror`、47 `synchronizeFromPlatform_updatesExternalLanguageSelection`、64 `synchronizeFromPlatform_keepsExternalResetToAutoMeaningful`、81 `migration_doesNotOverwriteExistingPlatformLocale`、92 `synchronizeUnchangedLanguage_doesNotWriteMirrorAgain`
- `RT/ui/widget/components/reader/ReaderMenuVisualStateTest.kt`　10 `gradient without blur keeps tint but not contrast content`、23 `progressive haze enables contrast content`、35 `fill without blur can opt out of tint`、47 `fill with haze uses tint`、59 `liquid glass does not enable progressive contrast content`、72 `secondary surface disables style and tint`
- `RT/embedded/ReaderDocumentReadTest.kt`　95 `temporaryReadReusesIdentityProgressAndChaptersAcrossSourceRevision`、116 `startupMaintenanceCannotDeleteTxtHandoffAndOriginalTextIsReadable`、131 `existingShelfMembershipIsKeptAndSameNamedUrisRemainDistinct`、145 `emptyAndUnsupportedDocumentsDoNotCreateBookRecords`、152 `epubDocumentUsesOriginalMetadataContentsAndSingleBookIdentity`
- `RT/ui/book/read/ReaderFirstFrameTest.kt`　9 `first frame telemetry identifies the compose canvas renderer`、17 `loading frame telemetry is distinguishable from content`
- `RT/ui/theme/ReaderRefinementPresentationTest.kt`　102 `discoveryKeeps48dpTouchTargetAndCentersCompactText`、121 `loginHasTwoColumnsAndPreservesTextAndButtonCallbacks`、146 `fixedReadingBarsReachScreenEdgesAndDismissWithoutClosingBook`、173 `themeDrawerFitsLargeTextAndReturnsToFixedMainBar`

未来实施者在 Kiyori 根目录串行运行下列定向命令，每条通过后再进入下一条。每阶段最后执行[统一验证](#verify)。

```powershell
.\gradlew.bat :reader:testDebugUnitTest --tests "*PendingOverlayCoreTest" --tests "*ReaderManifestEntryTest" --tests "*ReaderAppearanceAndLocaleSyncTest" --tests "*AppLocaleRepositoryTest" --tests "*ReaderMenuVisualStateTest" --tests "*ReaderDocumentReadTest" --tests "*ReaderFirstFrameTest" --tests "*ReaderRefinementPresentationTest" --tests "*ReaderStartupReadinessTest" --tests "*ReaderFusionTest" --no-daemon --console=plain
```

<a id="phase-2"></a>

## Phase 2 · `:nightmare`

### 2.1　NA1 先准备、再取证、最后交接

`libraries/nightmare/src/main/AndroidManifest.xml:15–32` 的 singleTop、受保护的 HarnessEntry 与 `libraries/nightmare/src/main/res/values/nightmare_embedded.xml:3–4`、`values-v31/nightmare_embedded.xml:2–3` 共同维持 API 31 准入。只改 P 与 N，Chrome 在 I。`U/CrashReport.kt:53,258` 已公开 object 和 Report。保留 `U/HarnessViewModel.kt:68` 的 `HarnessViewModel(app: Application) : AndroidViewModel(app)`、原执行器、工作流和模型存储，不创建替代 VM。固定输入中有实际 NUL，搜索使用 `rg -a`，变换按 UTF-8 读全文，禁止截断到首个 NUL。

1. `P/ui_adaptation.py:103–138` 抽取 `U/MainActivity.kt:158–201` 时，将原含 this 的准备块生成到同文件顶层 `private suspend fun prepareImageGeneration(app: Application)`，替换接收者只对这段生效，原 L197 改为 app.applicationContext。只保留 Activity 内的 enableEdgeToEdge。L133–138 原来用类内 marker 同时闭合两层组合，改为在原 marker 前仅补齐组合括号，顶层函数放到类外，防止替换锚点随方法移位失效。保留 L118 从准备块剔除 takeOp 的操作，移除 L128 的后置注入，避免从可变 Activity.intent 再取一次。`N/ImageGenerationStartup.kt:16–36` 保留 `initialize: suspend () -> Unit`、content、两次 withFrameNanos 和取消语义。初始化 lambda 在 Main 先取 application，再将无 Activity 引用的 prepare 函数传进进程任务，禁止异步闭包隐式捕获 this@MainActivity。
2. 原顺序 installHandler → SelectedModel → DeviceProbe → ApiService.syncWith → UpscalerCatalog → ModelCatalog → Segmenter/Parser/PoseDetector/PartDetector/DepthEstimator → MaskDefaults → DitEngine → VideoGate → Prefs → 原 PromptTokens 非阻塞预热。不要提前触碰 NODE_TYPES。所有可能使准备失败的操作放 pending 前。`U/CrashReport.kt:277–318,321–345` 先读 breadcrumb、L286 清除、查退出、写 LAST_SHOWN，随后读取并删除 trace。`P/ui_adaptation.py:272–285` 仍用 maxNum=0 和精确进程筛选。`pending(context: Context): Report?` 有副作用，不能塞进 remember 或与 refreshModels 并行。
3. `U/HarnessViewModel.kt:9856–9870` 精确替换 L9865 为 `crashReport = GenerationPreparation.peek()`，保持 L9866–9869 顺序。L1240–1244 的私有 setter 和 dismiss 不变。`P/integration.py:245–256` 用原 `val vm: HarnessViewModel = viewModel()` 唯一锚点改写创建回调并保留原目的地处理。`U/MainActivity.kt:241,287–290` 生产传显式 vm，直接构造的单测没有准备票时 peek 返回 null，无 IO。原始 `CrashReport.pending` 直接单测仍可跑。

```kotlin
// N/ImageGenerationStartup.kt 拟新增。只有成功的准备可以进入 Published
internal object GenerationPreparation {
    private val io = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val lock = Any()
    private var attempt = 0L
    private var work: Deferred<Unit>? = null
    private var published: Ticket? = null
    private data class Ticket(val epoch: Long, val report: CrashReport.Report?)
    suspend fun await(app: Application, prepare: suspend (Application) -> Unit) {
        val job = synchronized(lock) {
            work ?: run {
                val epoch = ++attempt
                io.async {
                    prepare(app)
                    val report = try { CrashReport.pending(app) }
                    catch (c: CancellationException) { throw c }
                    catch (e: Exception) { recordDiagnosticFailure(e.javaClass.simpleName); null }
                    synchronized(lock) {
                        if (attempt == epoch) published = Ticket(epoch, report)
                    }
                }.also { work = it }
            }
        }
        job.await()
    }
    fun peek(): CrashReport.Report? = synchronized(lock) { published?.report }
    fun acknowledge(epoch: Long) = synchronized(lock) {
        if (published?.epoch == epoch) published = null
    }
}
```

实现时把 `attempt` 的分配、`currentEpoch()` 与 `retryFailed(epoch: Long)` 放同一锁。初始无任务，准备中共用 task，显式 retry 只允许上一任务已经异常结束且无 ticket，捕获局部 epoch，发票时再比较。成功后留已完成的 Unit job，ack 释放长 trace，不能把 Report 永久挂进 Deferred。`recordDiagnosticFailure` 只记脱敏错误类，延续原诊断不阻断启动契约。若 VM 构造失败，仍可从同一 ticket 重建。为防两个窗口先后 peek，同步 Main 以原 AndroidViewModel 工厂的创建回调为临界区，构造前取 epoch，成功返回后立即 acknowledge，不等下一帧。在原 MainActivity.setContent 外先定义 `val app = application`，具体接线用 `viewModel<HarnessViewModel> { val e = GenerationPreparation.currentEpoch(); HarnessViewModel(app).also { GenerationPreparation.acknowledge(e) } }`，替换 P/integration.py L250–252 的输出，输入锚点仍匹配原行。复用 VM 时 initializer 不执行。测试锁定 ViewModelStore 原 key。进程在 L308 后被杀仍可能错过展示，沿用已读先行，不能承诺跨死亡必达。

**旋转与操作**　`U/MainActivity.kt:92–93,199–206,255–273,321`。将新启动 `savedInstanceState == null` 的 takeOp 移到 setContent 前，与 onNewIntent 唯一入口保持对称。只做校验和内存暂存。保留 `P/integration.py:248–249` 精确别名、历史标志、EXTRA_OP 移除、NUL 参数与 nonce。把尚未执行的值和递增 nonce 放 Activity 保留的轻量 ViewModel，仅存值，不持有 Intent 或 Activity，不写 Bundle。旋转只继续未消费项。原单槽行为保持最后有效请求，已经送给 vm 的 nonce 不能重放。在 L321 LaunchedEffect 内由 Main `takeIfCurrent(nonce): String?` 先取走再调用 vm.runOp，未准备时不能执行。目的地 `nightmare.initial_view` 按 hostIntent 实例消费一次，和取证、操作三个通道分离。正常返回后重开不重新读取 last exit，确认新工作流仍用原生命周期刷新模型，保留 vm 自身的 refreshModels/resumeMove。

**适配测试要同步改**　`P/test_integration.py:15–38,58–80` 比较了还原后的上游完整 VM。先断言新诊断语句恰一次且早于 refreshModels，再只逆替换该句，保留 L77 全文相等。若准备函数移位，确保原 L26–29 的源码顺序检查仍覆盖生成的函数体和 IO 调度点。`P/integration.py:170–174` 先 adapt 再重写 R 名称再替换初始目的地，不能在两个脚本各自替换同一个锚点。

### 2.2　NA2 首窗和独立语言

`P/ui_adaptation.py:38–42`、原 `themes.xml:6–9` 与 `colors.xml:5` 使起始色固定为白。`P/integration.py:265–276` 会加 nightmare_ 前缀。保留生成日间 `nightmare_surface`，新 `values-night/nightmare_startup.xml` 定义同名深色并为 `nightmare_Theme.Nightmare` 提供匹配父主题和 windowBackground/statusBarColor/navigationBarColor，校验合并资源没有重名。API 31+ 同步检查 splash 背景。首个应用帧用 `MaterialTheme.colorScheme.background`，原加载/失败/重试文字改模块资源。L30–32 不输出原异常栈、路径或 message，改阶段码和本地化说明。两帧等待不证明 GPU 已显示。系统启动窗早于 Intent，系统浅色与宿主强制深色交叉时分开计系统帧和应用帧，不能声称 XML 可知宿主强制模式。

`U/ui/SettingsScreen.kt:1091–1113` 原接口在 API 33 以下隐藏，`P/ui_adaptation.py:286–307` 已去掉限制并改为单一 selectable。`P/integration.py:199–201` 负责替换 manager。保留现有系统、en、ru、zh 选项。将 `N/NightmareLocales.kt:9–26` 的 var 改只读 val 加挂起提交，改生成 pick 与 `NT/NightmareLocaleTest.kt:27–39` 的两次赋值，调用索引附后。

```kotlin
// 实例只传已包装的 applicationContext 给进程级串行写者
suspend fun save(value: LocaleList): Result<Long> =
    writer.submit(value.toLanguageTags()).await()
// writer 内一个消费协程，避免两个挂起提交交换顺序
private suspend fun persist(prefs: SharedPreferences, tags: String): Boolean =
    withContext(Dispatchers.IO) { prefs.edit().putString(TAGS, tags).commit() }
```

`writer.submit(tags: String): Deferred<Result<Long>>` 给每次选择分配序号，在单一 Channel 消费者中按 FIFO 写入，作业与选中页分离。使用 `NightmareContext.wrap(app)` 的 `embedded.locale/tags`，保留 `nightmare.` 前缀。写前先固定上次确认值。commit(false) 可能仍改 SP 内存，`N/NightmareContext.kt:43–59` 的 getResources 与 manager getter 应共读进程内**最后确认** tags，初次沿用原 SP，首次准备可在 IO 提前读，保留 Configuration 与 tags 双键。资源 getter 不能取写锁等待 IO。失败标 dirty，显式重试即使值与 SP 内存相同也要真正落盘并核实，不能按内存相等报告成功。成功先更新确认值，最后有效序号在 Main 通知当前 RESUMED owner 一次 recreate。过期完成不重建，若 A 成功 B 失败显示 B 失败并保持 A 为确认值。旋转由新宿主观察确认序号与自身资源标签，销毁者移除观察。空标签恢复系统。禁止包级 LocaleManager 写入或修改宿主语言，冷启动同步 getter 的 SP 代价单独跟踪。

### 2.3　NA2、NA3 资源与设置行

`N/ImageGenerationDesign.kt:10–35,63–88` 不改 Chrome API。`P/ui_adaptation.py:143,152–171,181–194,683` 的生成标题也要一起资源化。N 模块下八组 `kiyori_image_generation.xml` 同键同占位，默认英文，增加 `kiyori_gen_*`。它们是手写资源，不附加自动前缀。宿主引用 `com.abrah.nightmare.R` 别名，使用当前已包装 Context 的 resources，避免缓存宿主单例语言或对字符串做二次翻译。

```kotlin
@Composable private fun generationText(@StringRes id: Int): String {
    val base = LocalContext.current
    val config = LocalConfiguration.current
    return remember(base, config, id) { NightmareContext.wrap(base).getString(id) }
}
KiyoriSettingsNavRow(title = label, subtitle = descriptions[slot],
    icon = icons[slot], onClick = { selected = keys[i] })
```

- `I/imagegeneration/KiyoriImageGenerationChrome.kt:230–336,348–372,592–652,674–766`。预先在组合域解析抽屉、模型/工作流/作品、提示、搜索、菜单、关闭、设备、温度缺值和 load 状态。LazyListScope 非组合回调外先构造 labels。保留 go 先关闭再导航、计数与未保存状态。`readDeviceMetrics(context: Context): List<Pair<String,String>>` L721 用传入模块 context.getString 格式化，L693–699 确认包装后在 IO 采样，维持 L710–717 STARTED 每两秒和取消，不改变电池与进程 PSS 口径。`N/NightmareProxyBridge.kt:75–82` 返回的外部状态文本单独标注数据来源，禁止将无法本地化的远端文本承诺为全译。
- 同文件 L501–589 已有稳定键和 SaveableStateProvider。保留 APPEARANCE、PROMPTS、MODELS、PERFORMANCE、ADVANCED 映射与缺席分支。L529–560 套用 `H/ui/components/settings/KiyoriSettingsControls.kt:178–186,217–233,318–329` 的 NavRow 和 `KiyoriSettingsRowDivider(hasLeadingIcon = true)`，设备分隔使用无前导图标版本。L580–587 page 为空才用 AutoMirrored.ArrowBack 加带分类名的格式化文本。不要给行加第二个 clickable。L201 已提供 SettingsTheme。
- `N/GenerationLogScreen.kt:97–172,218–254,389–401,433–471`。搜索、错误过滤、标签、计数、重载、导出范围和凭据提醒、关闭、复制说明均走模块资源，回调内使用事前取好的字符串。四项顺序严格保留 `export(jsonl, share)` 的 false/false、true/false、false/true、true/true，正文、脱敏、快照、系统文档与分享路径不变。

### 2.4　测试与撤回

- 新 `NT/GenerationPreparationTest.kt` 的 `rotationDoesNotConsumeTwice`、`failureBeforePendingCanRetry`、`emptyReportIsTerminal`、`intentDuringLoadingRunsOnce` 用 CompletableDeferred、计数器和两个 ViewModelStore。断言等待者取消不取消取证、准备失败读零次、确认后无二次票、onNewIntent 新 nonce 一次、历史零次。扩 CrashHistory 的长 trace、同包他进程、无名记录、读流关闭。StartupTest L33、39、51–52、54、71 改按资源取期望，原 fixture 文本改 assertDoesNotExist，保留 L75 等取消断言。LocaleTest 增加失败、快速 ru→zh→系统及销毁测试，使用可控 writer 和 runBlocking 仅在测试等待。
- 新 `T/integration/imagegeneration/GenerationLocaleChromeTest.kt` 的 `independentLocaleReachesDrawerMetricsAndExport` 与 `rtlCategoryRetainsDraft`。宿主中文、模块英文/俄文，核对三入口和设备状态、空值及四导出回调，切 RTL、移除可选分类时返回不越界。同时改下表 T 中 Ui、Log、Navigation、Overlay、Settings 五个已有测试文件。原中文断言显式设置 zh 和对应宽度，结束清理模块语言，设备缺值和搜索说明从同一 Context 的资源断言。`P/ui_adaptation.py:479–480` 的设备图标描述和 `P/integration.py:324–326` 的 NarrowPhoneTest 变换要成对改。前者用模块 stringResource，后者把上游 L69 的原英文说明替换成测试 Application 对应资源值，保留 L70–78 宽度断言。不能改固定输入。
- P 两脚本、Startup 与 VM 生成测试一起撤销，恢复原取证点，禁止双读。语言 getter、writer、生成 pick 和测试成组退。昼夜和文案可独立退，保留命名空间、原图、模型、作品与原版后端。

### 文件清单与初审证据

计划 27 个文件。以下路径使用文首目录代号，标记只修饰紧随其后的路径。

- **现有文件（24）**　`P/ui_adaptation.py`、`P/integration.py`、`P/test_integration.py`、`N/ImageGenerationStartup.kt`、`N/NightmareLocales.kt`、`N/NightmareContext.kt`、`N/GenerationLogScreen.kt`、`I/imagegeneration/KiyoriImageGenerationChrome.kt`、`NT/ImageGenerationStartupTest.kt`、`NT/ImageGenerationCrashHistoryTest.kt`、`NT/NightmareLocaleTest.kt`、`libraries/nightmare/src/main/res/values/kiyori_image_generation.xml`、`libraries/nightmare/src/main/res/values-zh/kiyori_image_generation.xml`、`libraries/nightmare/src/main/res/values-ru/kiyori_image_generation.xml`、`libraries/nightmare/src/main/res/values-ko/kiyori_image_generation.xml`、`libraries/nightmare/src/main/res/values-es/kiyori_image_generation.xml`、`libraries/nightmare/src/main/res/values-ms/kiyori_image_generation.xml`、`libraries/nightmare/src/main/res/values-id/kiyori_image_generation.xml`、`libraries/nightmare/src/main/res/values-pt/kiyori_image_generation.xml`、`T/integration/imagegeneration/ImageGenerationUiTest.kt`、`T/integration/imagegeneration/ImageGenerationLogTest.kt`、`T/integration/imagegeneration/ImageGenerationNavigationTest.kt`、`T/integration/imagegeneration/ImageGenerationOverlayTest.kt`、`T/integration/imagegeneration/ImageGenerationSettingsTest.kt`
- **新增文件（3）**　`+NT/GenerationPreparationTest.kt`、`+T/integration/imagegeneration/GenerationLocaleChromeTest.kt`、`+libraries/nightmare/src/main/res/values-night/nightmare_startup.xml`

|初审编号与优先级|现状|基线文件及行区间|
|---|---|---|
|A02 · P1|加载页之后 ViewModel 构造仍执行退出诊断|`U/CrashReport.kt:277–318`<br>`U/HarnessViewModel.kt:9865–9869`<br>`P/ui_adaptation.py:274–282,112–137`<br>`N/ImageGenerationStartup.kt:16–36`|
|A10 · P2|生成窗口固定白底，失败页和工坊语言映射存在差异|`P/ui_adaptation.py:38–42`<br>`libraries/nightmare/upstream/app/src/main/res/values/themes.xml:6–9`<br>`libraries/nightmare/upstream/app/src/main/res/values/colors.xml:5`<br>`N/ImageGenerationStartup.kt:30–61`|
|B05 · P2|语言选择用主线程 commit 后重建 Activity|`N/NightmareLocales.kt:14–25`<br>`N/NightmareContext.kt:43–59`<br>`P/integration.py:198–202`<br>`U/ui/SettingsScreen.kt:1096–1104`|
|N01-01 · P1|图片生成独立语言没有覆盖抽屉和设备面板|`I/imagegeneration/KiyoriImageGenerationChrome.kt:248–268,347–372,592–612,638–652`<br>`docs/doc-src/architecture/nightmare_mobile.md:73–74,93–94`<br>`P/ui_adaptation.py:210–219,639–649`|
|N01-02 · P2|设置目录绕过共享行反馈和发丝线|`I/imagegeneration/KiyoriImageGenerationChrome.kt:527–574,579–588,674–679`|
|N01-03 · P2|日志导出说明未跟随模块语言|`N/GenerationLogScreen.kt:221–254,389–401`<br>`N/ImageGenerationDesign.kt:69–88`|
|N01-04 · P2|设置分类的进入与局部返回未采用镜像导航图标|`I/imagegeneration/KiyoriImageGenerationChrome.kt:501–517,550–559,579–589`<br>`H/ui/components/settings/KiyoriSettingsControls.kt:319–329`<br>`apps/android/src/main/AndroidManifest.xml:110–115`|

### 回归测试定位与执行

以下为直接受影响及应保持通过的既有回归用例。列出的为基线方法行号和名称。仅文件清单中的测试需要按上文修改。新增用例沿用同模块测试设施，先用可注入的调度器、时钟或假源隔离磁盘与系统服务。

- `NT/ImageGenerationStartupTest.kt`　22 `workbenchWaitsForInitializationWhileTheFirstFrameProvidesFeedback`、42 `failureDoesNotCreateAPartiallyInitializedWorkbenchAndRetryCanRecover`、59 `disposingTheLoadingScreenCancelsInitializationBeforePublishingReady`
- `NT/ImageGenerationCrashHistoryTest.kt`　39 `mainAndOtherToolCrashesAreNeverReportedAsImageGenerationCrashes`、47 `ownCrashStillReportsOnceWithReadableLocalizedReason`、55 `unrelatedExitsCannotHideAnOwnCrashBeyondTheOldEightRecordLimit`、61 `nativeAndAnrRemainReportableAndUsefulSystemDetailsArePreserved`、68 `idleMemoryReclaimIsSilentButAnInterruptedJobRemainsVisible`、78 `missingProcessIdentityCannotBeAttributedToImageGeneration`
- `NT/NightmareLocaleTest.kt`　18 `moduleLanguageChangesStringsWithoutChangingHostLanguageAndCanReturnToSystem`
- `NT/NightmareIsolationTest.kt`　19 `directoriesAndPreferencesStaySeparateAndWrappingIsIdempotent`、37 `sharingProviderHasExactlyTheIsolatedCacheRoot`、49 `sharingAllowsOwnCacheAndRejectsHostCache`
- `NT/InstalledModelSwitchTest.kt`　27 `drawerHomeReturnsFromEveryManagementDestinationWithoutChangingTheGraph`、58 `switchingAnInstalledModelKeepsTheGraphPromptAndSeed`、74 `anUninstalledModelOrAnActiveTaskCannotRetargetTheCanvas`、92 `selectionComesFromTheOpenGraphEvenWhenTheGlobalDefaultAlreadyNamesTheTarget`
- `T/integration/imagegeneration/ImageGenerationUiTest.kt`　53 `unsavedAndIdle`、54 `savedAndLoaded`、94 `settingsPagesUseTheHostThemeAndKeepAllFunctionalGroups`、108 `independentPageContainersAndDeviceDrawerUseCompactHostGeometry`、119 `libraryDestinationsKeepTheirRealContentInBothHostThemes`、149 `workbenchViewsKeepTheirRealControlsAcrossHostThemesAndLargeText`、173 `workflowActionDrawerUsesHostGeometryInBothThemesAndLargeText`
- `T/integration/imagegeneration/ImageGenerationSettingsTest.kt`　42 `appearanceKeepsModuleLanguageAndAccessibleDefaultViewChoices`、52 `modelSourceDraftAndScrollSurviveCategoryReturnWithoutSaving`、64 `optionalCategoryChangesKeepTheSelectedStableCategory`、79 `removingTheOpenOptionalCategoryReturnsToOverview`、92 `toolCategoryExistsEvenWhenOnlyAPoseModelIsAvailable`、102 `rotatingAnApiTokenHidesTheNewTokenEvenWhenTheOldOneWasRevealed`、118 `aFailedTempScanKeepsDeletionUnavailableAndCanBeRetried`、148 `animaSearchWithNoMatchShowsOneEmptyStateAcrossBothRuntimeGroups`、160 `settingsModelsLight`、161 `settingsModelsDark`、163 `settingsModelsWideKeepsAReadableFormWidth`、170 `settingsOverviewLargeFont`、172 `customSourceNarrowLargeFont`
- `T/integration/imagegeneration/ImageGenerationLogTest.kt`　72 `physicalTouchCanSwitchTabsInsideWorkbenchOverlay`、88 `copiesCompleteUnfilteredTaskAndOffersReadableAndStructuredExports`、106 `darkTimelineKeepsActionsReachable`、121 `narrowLargeTextKeepsBothPrimaryActionsAndTabsVisible`、131 `landscapeKeepsReadableListBelowCompactControls`、138 `earlierPagesAndLiveUpdatesKeepTheReaderInControl`、152 `physicalScrollAndLatestWorkAndFiltersCanBeCleared`、174 `longEntryExpandsAndCopiesFullTextWithDiagnosticContext`、193 `sessionPickerUsesTouchAndChangesTheCopiedTask`、214 `pickerDeletesAnArchiveAndClearKeepsTheRunningTask`、234 `summaryExplainsTimingAndMissingMemoryEvidence`
- `T/integration/imagegeneration/ImageGenerationNavigationTest.kt`　36 `allThreeManagementPagesOpenTheSameDrawerAndHomeKeepsWorkbenchIdentity`、68 `backClosesManagementDrawerBeforeReturningToHome`、86 `logsUseTheRealWorkbenchHeaderAndCannotPassGesturesToTheCanvas`
- `T/integration/imagegeneration/ImageGenerationDeviceSamplingTest.kt`　20 `onlySamplesWhileStartedAndStopsWhenTheDrawerCompositionIsCancelled`
- `P/test_integration.py`　15 `test_production_ui_adaptations_are_complete_and_keep_sources_pristine`、115 `test_all_locales_remove_sponsorship_but_preserve_existing_storage_paths`、129 `test_actual_pristine_tree_and_all_production_sources_are_locked`、138 `test_audit_rejects_mutation_extra_and_missing_original_files`、155 `test_exact_compatibility_patch_refuses_missing_or_ambiguous_input`、160 `test_resource_and_code_generation_preserves_android_references_and_source_bytes`、205 `test_original_model_and_result_storage_is_not_a_kIyori_fallback`
- `T/integration/imagegeneration/ImageGenerationOverlayTest.kt`　47 `deviceDrawerShowsItsContentAndHasAnAnimatedClose`、86 `fullPagePreservesWorkbenchAndBackClosesTheDrawerBeforeThePage`、111 `childBackHandlerConsumesWindowBackBeforeClosingTheFullPage`、130 `libraryHeadersStayInOneRowWhileTheirListsScrollAndKeepImportState`、171 `settingsCategoryReturnsToItsOverviewBeforeLeavingSettings`、196 `deviceReadingsDistinguishUnavailableBatteryDataFromZeroAndChipTemperature`、206 `dialogBackClosesNavigationBeforeDismissingItsUnderlyingSheet`、231 `newLaunchAppearanceUpdatesThemeWithoutReplacingWorkbenchState`
- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/NarrowPhoneTest.kt`　82 `theS25UltraDrawsEveryControl`、85 `a360dpPhoneDrawsEveryControl`、88 `a320dpPhoneDrawsEveryControl`

未来实施者在 Kiyori 根目录串行运行下列定向命令，每条通过后再进入下一条。每阶段最后执行[统一验证](#verify)。

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tools/nightmare_mobile -p test_integration.py
.\gradlew.bat :nightmare:testDebugUnitTest --tests "*ImageGenerationStartupTest" --tests "*ImageGenerationCrashHistoryTest" --tests "*NightmareLocaleTest" --tests "*NightmareIsolationTest" --tests "*InstalledModelSwitchTest" --tests "*NarrowPhoneTest" --tests "*GenerationPreparationTest" --no-daemon --console=plain
.\gradlew.bat :app:testDebugUnitTest --tests "*ImageGenerationUiTest" --tests "*ImageGenerationSettingsTest" --tests "*ImageGenerationLogTest" --tests "*ImageGenerationNavigationTest" --tests "*ImageGenerationDeviceSamplingTest" --tests "*ImageGenerationOverlayTest" --tests "*GenerationLocaleChromeTest" --no-daemon --console=plain
```

<a id="phase-3"></a>

## Phase 3 · `:webtoapp`

### 3.1　WA1 生成边界与语言仲裁

`Q/integration.py:22–42,104–108,128–161,247–274,293–329`。MainActivity、HomeScreen、BuildApkScreen、WtaScaffold 为手写 W，其他下文 V 的修改都在 `adapt_source(relative: Path, text: str) -> str` 按完整 relative.as_posix() 分支，`replace_once` 锚点丢失或重复应让构建失败。在 L271 之后仍要做 R 映射，新增字符串用独立 `wta_studio_*`，资源目录由 `libraries/webtoapp/build.gradle.kts:34–39` 追加生成源。不要注册第二套同名 Kotlin。独立 shell 保留 AssetTemplateProvider，L158–160 的模板限定、L162 起签名迁移和 L313–328 的导出限制不变。先测试改写后的源，再跑 JVM。

**应用委托**　`W/embedded/WebToAppRuntime.kt:17–27` → Q L153–157 → `V/WebToAppApplication.kt:75–113,135–140`。L78 Strings.initialize 保留，Node L80、shell L90 提前返回。只有精确工作台进程且已证实对应 previewTrust 为 HOST 的委托把 L96 改为 `StudioStartupLanguage.begin(this)`，其他分支照旧。不要把原 L106 的 previewTrust 判断提前到其依赖安装之前，由唯一调用 W L26 与 Q L153–157 同改，新增末参 `isStudioProcess: Boolean` 传入 L21 的进程精确匹配结果（不含 SDK 条件），原预览与 Gecko 一律不触发新分支。Koin 注册仍在 Main，构造期依赖不得提前访问文字。`V/core/startup/AppStartupManager.kt:22–32` 先日志和 shell，再安全、迁移、预热、后台服务。日志可立即启动，一切会产生用户文字的任务走 `whenLanguageReady`，避免重复启动或把整个 Application 延到组合里。

```kotlin
// W/embedded/StudioStartupLanguage.kt 新增，以下字段只在 Main 访问
private var epoch = 0L
private var owner: AppLanguage? = null
private val ready = MutableStateFlow<AppLanguage?>(null)
fun begin(app: Application) {
    val e = ++epoch
    val read = ioScope.async { LanguageManager.getInstance(app).getCurrentLanguage() }
    firstRead = read
    mainScope.launch {
        val language = try { read.await() }
        catch (c: CancellationException) { throw c }
        catch (x: Exception) { if (e == epoch) failRead(x); return@launch }
        if (e == epoch && owner == null) publish(app, language)
    }
}
fun acceptHost(app: Application, language: AppLanguage) {
    if (owner == language && ready.value == language && !writeFailed) return
    val e = ++epoch
    owner = language
    publish(app, language)
    commits.trySend(Write(e, language)).getOrThrow()
}
private fun publish(app: Application, language: AppLanguage) {
    if (ready.value != language) HostLanguage.apply(app, language)
    ready.value = language
}
```

1. `V/core/i18n/HostLanguage.kt:20–38`、`LanguageManager.kt:42–107` 和 `Strings.kt:7–48,4337–4344`。firstRead 是只含 IO 的 Deferred，Main 的 ready 初值 null，错误单独可见，不能一直挂起。保存的 auto 解析不能在 `Locale.setDefault` 之后再拿被改写的默认语言，启动前记录系统 locale，热切换从系统配置重新取。`I/webtoapp/WebToAppLauncher.kt:11–18` 在外观后写 EXTRA_HOST_LANGUAGE。`W/embedded/WebToAppDesign.kt:190–239` 的 accept 保留 Unit，内部只接受非空白、未被修订规则拒绝的 tag。用本次输入判有无快照，不能把缓存 tag 或 isInstalled 当作本次有值。先判整份 revision 再更新 appearance 和 hostLanguageTag。独立合法 language-only Intent 延续原语义，不清空外观。
2. `W/ui/MainActivity.kt:53–59,94–107,128–137,196–205` 的 onCreate 和 onNewIntent 共用 `private fun acceptEntry(intent: Intent?)`，先 WebToAppDesign.accept，再把**已准入**语言提交一次，保留初始路由、setIntent、shell 与 URL 分流。删除 L98–105 的重复写。带快照时在 super 前同步内存应用，不等 DataStore。无快照的嵌入首页延后文字内容到 ready，保持原按系统或已选语言的入口规则。未安装仍用 InitializeLanguage。`V/ui/components/LanguageSelector.kt:112,399,581` 独立选择不经新队列，不覆盖自主选择。`V/core/i18n/LanguageManager.kt:16–39,72–85` 目前没有 ms/id；保留既有映射，八套新文案按原始 tag 建局部资源 Configuration，id/in 同义处理。既有 Strings 全量翻译仍 `verification_pending`，不要新增枚举破坏 exhaustive when。
3. `commits` 单消费者，按 LanguageManager 的 selectedLanguageFlow.first() 与 `V/core/onboarding/OnboardingPrefs.kt:31–35` 的 completedFlow.first() 去重，已有值相同但未 selected 仍须写。先 setLanguage 成功再按需 setCompleted(true)，每次挂起前后重查 e，失败区分两步、允许显式重试。旧命令已落盘时由后续有效写按序覆盖，禁止旧完成回写 Strings 或导航。`Strings.attachContext` 使用模块 app，不能把 Activity 保存在 object。Phase 4 广播走同一 accept，初始化迟到不得翻转。
4. 非主入口的原同步语言契约必须先接。`W/embedded/WebToAppRuntime.kt:59–69` 的两个 Activity 基类和 Service 在最早业务使用前接 `requireSavedForDirectEntry()`，MainActivity 明确排除（attach 早于 onCreate）。仅原来同步的直接入口可以在无已确认值时衔接同一个 firstRead，不能阻塞等待 Main 发布。快捷方式先做原 HMAC 校验，不能信任其中的宿主 tag。首个 toast、插件、通知不得使用 Strings 默认中文。不能证实早期消费者安全时保留委托 L96，只合并去重和独立首页补丁。

|同进程入口核对|受影响路径|
|---|---|
|`libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml`，Q L297–329 改写进程及导出|V 下 `ui/webview/WebViewActivity.kt:162` 与 `WebViewDocumentActivity.kt:11`，`ui/shell/ShellActivity.kt:42`、`DownloadSaveActivity.kt:13`，`ui/media/MediaAppActivity.kt:40`、`ui/gallery/GalleryPlayerActivity.kt:34`、`ui/codepreview/HtmlPreviewActivity.kt:54`、`ui/splash/SplashLauncherActivity.kt:45–53,259–265`。额外六个带独立进程的预览声明 L257–312 走原路径。|
|`V/core/` 服务和两个手写桥|`agent/runtime/AgentService.kt:49`、`apkbuilder/ApkBuildService.kt:33`、`webview/WebMediaPlaybackService.kt:28`、`background/BackgroundRunService.kt:24`、`notification/NotificationPollingService.kt:31`、`notification/NotificationWebSocketService.kt:41`、`floatingwindow/FloatingWindowService.kt:28`，`W/embedded/WebToAppBuildBridge.kt:177`、`WebToAppAgentBridge.kt:294`。检查 Q L135 导入替换后的实际基类，首个通知前完成。|
|不继承上述基类|`libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/notification/NotificationFcmService.kt:8` 另经 Q L294–296。V/core 下 `autostart/BootReceiver.kt:18`、`ScheduledStartReceiver.kt:19`、`port/PortQueryReceiver.kt:13`、`PortReleaseReceiver.kt:30`、`notification/BridgeAlarmReceiver.kt:111`。Q 为实际文字分支显式接相同门，保留同步结果，不能给每个无文字调用加等待。`host/files/FileLibraryDocumentsProvider.kt:33–58` 创建只返回 true，两个 Provider 维持受限文件接口，不能在早于 Application 的 attachInfo 读语言。|

### 3.2　WA2 把真实首批与过滤结果一次交给首页

`V/data/repository/WebAppRepository.kt:22–26,152` → `V/ui/viewmodel/MainViewModel.kt:42–75,90–123,137–183,542–544,1482–1485`。两个 300ms 是平行管道。手写首页仅收摘要。用 `repository.allWebAppSummaries` 在任何 emptyList stateIn 之前映射首批。新 `StudioHomeProjection.kt` 导入 `com.webtoapp.data.dao.WebAppSummary` 与 `com.webtoapp.data.home.*` 中实际用到的排序声明。

```kotlin
internal sealed interface HomeBatch {
    data object Loading : HomeBatch
    data class Failed(val stage: String) : HomeBatch
    data class Ready(val all: List<WebAppSummary>, val visible: List<WebAppSummary>,
        val query: String, val category: Long?, val sort: AppListSort) : HomeBatch
}
@OptIn(FlowPreview::class)
internal fun queries(input: Flow<String>): Flow<String> =
    input.debounce { if (it.isBlank()) 0L else 300L }.distinctUntilChanged()

internal fun project(all: List<WebAppSummary>, query: String,
    category: Long?, sort: AppListSort): HomeBatch.Ready {
    val rows = all.filter { row ->
        val inGroup = when (category) {
            null -> true
            -1L -> row.categoryId == null
            else -> row.categoryId == category
        }
        inGroup && (query.isBlank() || row.name.contains(query, true) ||
            row.url.contains(query, true))
    }.sortedForHome(sort)
    return HomeBatch.Ready(all, rows, query, category, sort)
}
```

- 改写 VM。`internal val home: StateFlow<HomeBatch>` 用 retryEpoch.flatMapLatest 每代先发 Loading，再 combine(真实全量快照, queries(searchQuery), 已恢复选择, 已恢复排序)。先把可空分类包进非空 `Selection(id: Long?)`，否则 filterNotNull 会永远滤掉“全部”。以 `mapLatest { withContext(Dispatchers.Default) { project(...) } }` 计算，catch 在本代内部，取消重抛，其他异常发 Failed。原始仓库错误应早于 combine 转成明确失败，不能等不来的分类首值。stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000, replayExpirationMillis = 0), HomeBatch.Loading)。不可在没有订阅的旧 stateIn 上取 .value 认定空库。延迟期保留同一个上次结果和对应筛选元数据，输入和 Ready.query 不符仅显示筛选中，不显示无匹配，禁止旧列表发起排序。
- L57–75、93–100 将 `V/core/category/CategoryFilterStore.kt:16–35` 与 `V/core/home/AppListSortStore.kt:10–18` 的构造和首读放 IO。选择记忆关闭/不存在为 null，-1 未分类，正数验证真实分类首发。`V/data/home/AppListOrder.kt:11–25,36–60` 默认 UPDATED_DESC。公开非空 appListSort 先保留该默认但 UI 等 restored；用户已改选择或排序时用各自递增序号拒绝旧恢复。保存按单队列 IO 串行，用户搜索不触发保存。
- L51、115、161–183 与 `W/ui/screens/HomeScreen.kt:169–176,375–376,480–488,1004–1010,1134–1168` 原来两条订阅。替换为一次 `val batch by viewModel.home.collectAsStateWithLifecycle()`。按类型分支，Ready 才进 ProjectsTabContent，标题计数和 totalAppCount 用 all.size；all 空才是真空，visible 空且 all 非空显示清筛选，错误有 retry。保留工具、设置、构建会话与 uiState 事件。全量重排 L115 改在调用时捕获 `(home.value as? HomeBatch.Ready)?.all`，未就绪禁用，写入前重新验证当前全集身份，按原 CUSTOM 和 mergeVisibleOrder 合并，串行写并在冲突时要求刷新。不要对过滤子集直接 setHomeSortOrder。删除两个无消费者的旧摘要流。L137 的 filteredApps 保留类型，用相同 queries 和后台排序，`webApps` 仍供原其他用途。V/ui/screens/HomeScreen.kt 被 Q 跳过，其他屏同名局部变量不属于这个 VM。

### 3.3　WA3 两个互不依赖的补丁

**日志**　`V/core/startup/LoggingStartup.kt:8–13`、`V/WebToAppApplication.kt:80–88,106–135` → `V/core/logging/AppLogger.kt:24–31,61–70,86–145,333–370,390–410,433–475,477–539`。保留 `init(context: Context, fileLoggingEnabled: Boolean = true)`、会话开始时间及 handler 安装。同步段只确定 Application、会话和是否接收，先把 open/header 放进现有单线程 executor 再开放队列。关闭文件日志分支不创建目录。flush、错误阈值、每 3000ms 轮换和停机均必须尊重首写顺序。

```kotlin
private fun queueOpen(app: Context, session: String) {
    executor.execute {
        if (session != sessionId) return@execute
        openSessionFiles(app) // L105–110，包含 filesDir 取值
        writeStartupInfo()
        cleanInactiveLogs(requireNotNull(logFile), MAX_LOG_FILES)
        flushBuffer()
    }
}
```

`openSessionFiles` 失败发布失败状态并用系统日志记录脱敏错误，不能在 writer 重入 AppLogger。文件未就绪时只入原 buffer，不 poll 丢弃，L369 只调度一次 flush。L130 shutdown 排在最后一个写任务后，writer 不等待自己，崩溃处理 L433 起保留原处理器串联。L285–315 可空路径和读日志接口单独测试。20 个文件、10 MiB、100 条阈值保留。Node/预览可能同根，不能仅比较自己 logFile。现有秒级命名有碰撞风险，用同前后缀加会话区分并在 writer 对活文件持有排他锁，清理只在取得目标锁且重新核对非当前、非符号链接的历史文件后执行，保护所有活文件，轮换同理。并发进程超过容量时先保护活文件，下一轮再核验。若现有日志消费者对文件名另有固定格式，保持原命名并先解决跨进程碰撞再切换。

**Node**　`V/core/nodejs/NodeRuntime.kt:19,36–76,87–151,172–191` 构造时和启动时均注册监听。`V/core/port/PortManager.kt:177–224,260–265` release 在锁外同步回调，旧回调 Thread + join(500L) 可能卡 Main，另一路 GlobalScope 无身份。`NodeServiceClient.kt:59–107,117–158,161–189,245–269` 已有 REQUEST_ID，`NodeService.kt:91–105,147–175,354–360` 支持定向停止，回执只有 STOP_APPLIED。不能靠 port 或 send 成功认定已停。

```kotlin
// W/embedded/StudioNodeSession.kt，工作台进程唯一队列
internal data class Lease(val serial: Long, val connection: Long,
    val requestId: String, val port: Int)
internal fun stop(lease: Lease) {
    commands.trySend(Stop(lease)).getOrThrow()
}
private suspend fun applyStop(old: Lease) {
    if (active != old || old.connection != connectionEpoch) return
    if (old.port > 0) releaseOwnedPortOnce(old)
    val result = sendTargetedStop(old.requestId, old.connection)
    if (active == old) finishStop(old, result)
}
```

- Q 改生成的 NodeRuntime 保留对外 `suspend fun startServer(...): Int`、`stopServer(): Unit` 和构造参数名 context，内部只存 applicationContext。首次真正启动才注册，失败、取消、死亡和停止对称解绑。用 SupervisorJob + IO 单消费者顺序处理 Start/Stop/Death，start 发送前建立零端口租约，调用者取消把取消事件入队，未发送则不发 STOP。发出后的慢启动允许先记录撤销意图，成功后先清理再准入新启动。原 V8 耗尽 L96–105 重启一次使用新 requestId。请求 ID 在 L87、101 两处传给 client.startServer，取代 client L122 内部生成，ReplyHandler L253、259 仍按 id 完成，逾期回复不发布。
- 去掉 L124–148 的线程与 join 和 L178–181 的全局任务，统一交给同一租约。release 前 mark releasing，handler 重入只投同一 token，外部已 release 不再二次 release。端口复用先比对拥有者。死亡 L39–54 也按原 connection 身份处理。L142 使用局部 messenger 快照，断开显式失败。替换 client L177–189 两处调用为 `suspend fun sendTargetedStop(requestId: String, connection: Long): StopResult`，沿用 L161 的请求字段，给每次停止独立 replyTo Messenger 绑定旧 token，防止匿名 ACK 串单。发送失败、未连接、超时、STOP_APPLIED=false 与已确认停止分开，未知状态经 L217 的 queryStatus 或死亡通知核对，不能假报 Stopped 或放行冲突重启。超时不自动重发。不可改协议。
- 真实启停配对在 V 下 `ui/webview/WebViewActivity.kt:1842,2783,2861`、`ui/shell/ShellServerModes.kt:469,515,546`、`core/shell/ShellServerLauncher.kt:272–288`、`core/stats/LivePreviewServerLauncher.kt:88–107`。纯取路径和生成预览的其他构造者见调用索引，不能为它们永久注册死亡监听。独立模板原件不改。

### 3.4　WA4 首页布局与四项动作

1. `W/ui/screens/HomeScreen.kt:369–389,441–474,580–630` 仅保留非嵌入 Scaffold FAB。嵌入 ExtendedFab 和 BottomBar 都去 FloatingBackdropBox.overlay，正文 HorizontalPager 留在 content。`I/webtoapp/KiyoriWebToAppChrome.kt:281–302,364–376` → `D/LiquidGlass.kt:121–149` 只录正文。采用 BottomCenter 的 Column，让布局本身把按钮置于胶囊上方，FAB 用 align(Alignment.End)，消除首帧 80dp 猜测。
2. 按下面示意，`bottomPx` 初值 0，不以 0 放置 FAB。测出的高度只用于末项留白。将 L1148、1165 的固定 96dp 改成本页 overlay 高度加间距，工具和设置 L1567、1711 只计底栏。以 `StudioControls.kt` 的 internal CompositionLocal 传值，避免改多个私有函数签名。`W/ui/design/WtaScaffold.kt:103–113` 紧跟 .padding(padding) 增加 .consumeWindowInsets(padding)，以首页专用 Local 控制，默认 false，原传零不变。`H/ui/components/KiyoriBottomBar.kt:309–329` 会拿剩余 navigationBars，子页自有 bottomBar 不另扣。不要在 overlay 第二次做导航栏 padding。
3. L1972、1991–2006、2025–2047、2059–2078 四个 QuickActionButton 按文案实测宽度优先 4 列，否则 2×2，再不足改列表，每槽 ≥48dp。预览、打包、编辑、AI 各持原回调，Windows 条件不变。L2135–2169 的 `KiyoriToolRow(icon, title, subtitle, onClick)` 只改函数体，17 处调用保留，W 设计桥新增 ToolRow，由宿主委托 KiyoriSettingsNavRow。L1817 起 AI 卡箭头改镜像。`I/webtoapp/KiyoriWebToAppChrome.kt:253–276` 的搜索和清除说明从模块资源函数取得。避免在非组合 onClick 内调 stringResource。

```kotlin
// overlay 的 BoxScope 内，bottomPx 由外层 remember 保存
Column(Modifier.align(Alignment.BottomCenter).fillMaxWidth()
    .onSizeChanged { if (bottomPx != it.height) bottomPx = it.height }) {
    if (activeTab == WorkbenchTab.PROJECTS) {
        WebToAppDesign.ExtendedFab(icon = Icons.Default.Add, label = createLabel,
            onClick = { showCreateDrawer = true },
            modifier = Modifier.align(Alignment.End).padding(end = 16.dp, bottom = 12.dp))
    }
    WebToAppDesign.BottomBar { /* 保留 L585 起三组 Item 及 Pager 动画 */ }
}
```

### 3.5　WA5 签名、向导、预览和宿主窗口

|定位|施工与调用边界|
|---|---|
|W02-01 `W/ui/screens/BuildApkScreen.kt:468–545,623–631,750–761`|测量 AAB、可选打开、主操作和间距。窄屏第一行完整构建/重试/安装，次行 AAB 和打开，忙时只有原取消按钮并保持 isCancelling。onExportAab、launchInstalledPackage、requestInstall、triggerBuild、cancelBuild 和签名开关各只调一次。状态摘要资源化。|
|W02-02 `V/ui/screens/CreateAppApkSection.kt:633–651,804–844,939–955,1208–1265`|Q 删除 L650 共享可见性。在导入对话框内两个单独 `remember { mutableStateOf(false) }`，密钥口令原本没有独立按钮，要补一个。导出、创建各自一个。作用域随关闭销毁，每枚描述用“显示/隐藏 + 字段名”。不保存口令或可见性，不动校验和密钥库。|
|W06-01 `V/ui/design/WtaControls.kt:112–145`、`H/ui/components/KiyoriDshControls.kt:187–231`|保留 WtaSwitch 全部五个参数。Q 在 onChange 定义后、原 Switch 前分派安装态。桥接受 thumbContent 和原 interactionSource。宿主提取同文件共有 Switch 实现，原 KiyoriSwitch 签名原样委托。自定义 thumb 优先，否则保留对比度 1.6 及勾选。触感只归原 onChange 一处，禁用不回调。|
|W03-01 `V/ui/screens/CreateAppScreen.kt:252–285,854–901`|保留私有 CreateAppBottomBar 的五个参数和 searching 门。零投影、0.5dp 线、导航一次、预览与保存按实测换行。canPreview、isPreviewSaving、isSaving 分开，不能把保存中当可预览。|
|W03-02 `V/ui/screens/OfflinePackPreviewScreen.kt:43–85`、`V/ui/codepreview/HtmlPreviewActivity.kt:109–144`|只换 topBar 槽，转 `W/ui/design/WtaScaffold.kt:165–184` 的 WtaTopBar(title, onBack = back, actions = …)。HTML 传 onBack 与 URL subtitle，源码/刷新/工具按宽收进原动作回调。离线 back 优先网页历史，保存仍回 `CreateOfflinePackScreen.kt:55–60`。|
|W04-01 `V/ui/agent/components/AgentPanel.kt:60–90,114–118`、`ui/screens/CreateGalleryAppScreen.kt:424–440`、`ui/plugin/PluginSurface.kt:347–365,694–703`、`ui/components/LongPressMenu.kt:44–61,417–432`|Q 改 1+1+2+2 个调用。新增独立 GuardedDrawer 插槽，默认可关的五处复用 ModalBottomDrawer。AgentPanel 关闭键从 sheetState.hide 改为调用宿主 dismiss。手势、Back、遮罩和关闭键共同遵守 dismissEnabled，退场完成后回调一次。插件 480dp 改为可用高度上限加可滚动正文，保留选择、删除及子页面处理。仅工作台安装态使用新插槽，预览和独立路径保留原行为。|
|W05-01 `I/webtoapp/WebToAppHostAiChatActivity.kt:240–241,259–326`、`H/feature/reading/ReaderHostAiChatActivity.kt:261–320`|两处同用 `H/ui/components/KiyoriTopBarActions.kt:175–199` 的 KiyoriCompactTopBar，titleContent 放原标题和 180dp 上限副标题，navigationSlot 原菜单，actions 原操作。共同取 mist.chromeFill、原 safeDrawing Top+Horizontal，保留各自 IME、抽屉、Back 和模型配置 SettingsTheme，不再叠第二条线。|

```kotlin
// W/embedded/WebToAppDesign.kt 的接口与对象转发同签，I 中唯一实现
@Composable fun GuardedDrawer(onDismiss: () -> Unit, enabled: Boolean,
    body: @Composable ColumnScope.(() -> Unit) -> Unit)
@Composable fun ToolRow(icon: ImageVector, title: String, subtitle: String, onClick: () -> Unit)
@Composable fun StudioSwitch(checked: Boolean, change: (Boolean) -> Unit,
    modifier: Modifier, enabled: Boolean, thumb: (@Composable () -> Unit)?,
    source: MutableInteractionSource)
// 宿主 GuardedDrawer 内
val canClose by rememberUpdatedState(enabled)
KiyoriModalBottomDrawer(onDismissRequest = onDismiss, gesturesEnabled = enabled,
    confirmDismiss = { canClose }, content = body)
```

原 `W/embedded/WebToAppDesign.kt:45–92,138–150,299–310` 的方法保持源兼容。`I/webtoapp/KiyoriWebToAppChrome.kt:76,239–250,379–389` 是唯一实现，`H/ui/components/KiyoriModalBottomDrawer.kt:26–52,57–76` 已有 confirmDismiss 和内部 Back。各新入口通过 `W/embedded/StudioControls.kt` 统一分发，非宿主调用不能碰 checkNotNull(chrome)。生成器要验证替换数量、import 是否仍使用、没有新宿主包引用。静态 UI 无额外任务，布局不触发持久化，原导航与构建 owner 持有副作用。

### 3.6　测试与撤回

- 新 `WT/StudioStartupLanguageTest.kt` 的 `snapshotBeatsLateRead`、`directEntryWaitsForSavedLanguage`、`failedWriteKeepsRoute`。模拟保存 zh，Intent en，再到 ru，迟到 zh 不得翻转，重复 onNewIntent 写入去重。预览、Node、快捷方式、无标签、auto、ms/id 和失效 revision 分测。`WT/StudioHomeProjectionTest.kt` 的 `blankAtZeroAndLatestAt300` 用 runTest、backgroundScope 真实收集和 runCurrent，0ms 首批、299ms 未发、300ms 末值，未满时清空立发。`firstBatchFailureAndCustomMerge` 覆盖首发前 Loading、空、过滤空、失败重试、迟到分类、-1、手排隐藏 ID 和 5 秒重订。
- 新 `WT/StudioLogRotationTest.kt` 的 `headerPrecedesFirstErrorAndActiveFilesSurvive` 用临时目录预置 22 文件、并发活锁、首条 ERROR、轮换及关闭，断言 writer 线程、顺序和容量。`WT/StudioNodeSessionTest.kt` 的 `staleStopCannotReleaseReusedPort` 与 `pendingDeathAndLateAck` 用假 messenger 重排 A/B、同端口、零端口、死亡、未绑定、重复释放和超时，核对仅旧 id、每租约至多一次，未知不报成功。
- 新 `T/integration/webtoapp/StudioChromeTest.kt` 的 `oneBackdropAndOneInset`、`guardedDrawerSwitchAndRtlRows`、`narrowActionsKeepIdentity`。用宿主 Compose 测试环境记录 CompositionLocal、bounds、操作计数和键盘/Back。扩 `Q/test_integration.py` 的 IntegrationTest，新增 `test_studio_generated_hooks_and_private_shell_boundary` 与 `test_signing_fields_and_dismiss_gates`，在 prepare 结果验证六处弹层、四个显隐、两个预览、两个停止分支及缺失/重复锚点抛错。独立 shell 必须另验实际导出 APK。
- 回滚按语言、投影+首页、日志、Node、控件+生成接线、AI 栏六组独立撤回。Q 文件共享需按分支逆补丁，不能整个覆盖。已生成文件由原 prepare 重建。保留项目顺序、密钥库、工作区、模板和运行会话。

### 文件清单与初审证据

计划 29 个文件。以下路径使用文首目录代号，标记只修饰紧随其后的路径。

- **现有文件（12）**　`Q/integration.py`、`Q/test_integration.py`、`W/embedded/WebToAppDesign.kt`、`W/embedded/WebToAppRuntime.kt`、`W/ui/MainActivity.kt`、`W/ui/screens/HomeScreen.kt`、`W/ui/design/WtaScaffold.kt`、`W/ui/screens/BuildApkScreen.kt`、`I/webtoapp/KiyoriWebToAppChrome.kt`、`H/ui/components/KiyoriDshControls.kt`、`I/webtoapp/WebToAppHostAiChatActivity.kt`、`H/feature/reading/ReaderHostAiChatActivity.kt`
- **新增文件（17）**　`+W/embedded/StudioStartupLanguage.kt`、`+W/embedded/StudioHomeProjection.kt`、`+W/embedded/StudioNodeSession.kt`、`+W/embedded/StudioControls.kt`、`+WT/StudioStartupLanguageTest.kt`、`+WT/StudioHomeProjectionTest.kt`、`+WT/StudioNodeSessionTest.kt`、`+WT/StudioLogRotationTest.kt`、`+T/integration/webtoapp/StudioChromeTest.kt`、`+libraries/webtoapp/src/main/res/values/wta_studio.xml`、`+libraries/webtoapp/src/main/res/values-zh/wta_studio.xml`、`+libraries/webtoapp/src/main/res/values-ru/wta_studio.xml`、`+libraries/webtoapp/src/main/res/values-ko/wta_studio.xml`、`+libraries/webtoapp/src/main/res/values-es/wta_studio.xml`、`+libraries/webtoapp/src/main/res/values-ms/wta_studio.xml`、`+libraries/webtoapp/src/main/res/values-id/wta_studio.xml`、`+libraries/webtoapp/src/main/res/values-pt/wta_studio.xml`

|初审编号与优先级|现状|基线文件及行区间|
|---|---|---|
|A03 · P1|工坊 Application 委托在 Activity 接收 Intent 前同步等语言首值|`V/core/i18n/HostLanguage.kt:20–38`<br>`V/core/i18n/LanguageManager.kt:61–96`<br>`V/WebToAppApplication.kt:90–106`<br>`W/ui/MainActivity.kt:53–59,94–105,196–205`<br>`Q/integration.py:153–157`<br>`I/webtoapp/WebToAppLauncher.kt:11–18`|
|A04 · P1|首次空查询受 300 ms 防抖，加载与空项目使用同一空列表|`V/ui/viewmodel/MainViewModel.kt:161–183,48–55,87–93,137–159`<br>`W/ui/screens/HomeScreen.kt:169–176,480–482,1134–1168`|
|A08 · P2|初始化同步枚举并清理日志目录|`V/core/logging/AppLogger.kt:87–120,525–537`<br>`V/core/startup/LoggingStartup.kt:8–13`<br>`V/core/startup/AppStartupManager.kt:22–32`<br>`V/WebToAppApplication.kt:113–135`|
|A10 · P2|生成窗口固定白底，失败页和工坊语言映射存在差异|`W/embedded/WebToAppDesign.kt:219–238`<br>`apps/android/src/main/res/xml/locales_config.xml:2–10`|
|B12 · P2|停止路径有无结构的全局 IO 任务|`V/core/nodejs/NodeRuntime.kt:172–191,19,124–135`<br>`V/ui/webview/WebViewActivity.kt:1705,1842`<br>`V/core/nodejs/NodeServiceClient.kt:177–189`|
|W01-01 · P1|新建项目按钮不在首页的正文采样范围内|`W/ui/screens/HomeScreen.kt:441–474,580–590`<br>`W/ui/design/WtaScaffold.kt:68–113`<br>`I/webtoapp/KiyoriWebToAppChrome.kt:281–302,364–376`<br>`H/ui/components/KiyoriDshPrimitives.kt:501–518`<br>`D/LiquidGlass.kt:172–185`|
|W01-02 · P1|工坊首页底部安全区可能消费两次|`W/ui/design/WtaScaffold.kt:71–114`<br>`W/ui/screens/HomeScreen.kt:369–389,579–589`<br>`I/webtoapp/KiyoriWebToAppChrome.kt:294–302`<br>`H/ui/components/KiyoriBottomBar.kt:309–329`|
|W01-03 · P2|工坊项目操作抽屉四项等宽且单行|`W/ui/screens/HomeScreen.kt:1991–2006,2025–2047,2059–2078`<br>`I/webtoapp/KiyoriWebToAppChrome.kt:253–276`|
|W01-04 · P2|工坊工具行保留普通点击与固定右箭头|`W/ui/screens/HomeScreen.kt:1570–1593,1817–1842,2135–2170,1594–1687,1763–1788`<br>`W/embedded/WebToAppDesign.kt:138–150`<br>`I/webtoapp/KiyoriWebToAppChrome.kt:379–389`<br>`H/ui/components/settings/KiyoriSettingsControls.kt:217–233`|
|W02-01 · P1|构建主操作只获得其他按钮排完后的剩余宽度|`W/ui/screens/BuildApkScreen.kt:428–435,468–545,623–631,750–761`<br>`docs/doc-src/contracts/webtoapp_packaging.md:13–21`|
|W02-02 · P1|三组签名显隐按钮没有名称且导入两字段联动|`V/ui/screens/CreateAppApkSection.kt:374–376,633–651,804–844,939–955,1247–1265`|
|W03-01 · P2|网页向导保存条仍用高投影双按钮|`V/ui/screens/CreateAppScreen.kt:252–285,854–901`<br>`V/ui/screens/create/WtaCreateFlowScaffold.kt:39–58`|
|W03-02 · P2|两种预览绕过工坊已安装的紧凑顶栏|`V/ui/screens/OfflinePackPreviewScreen.kt:54–85`<br>`V/ui/codepreview/HtmlPreviewActivity.kt:109–144`<br>`V/ui/screens/CreateOfflinePackScreen.kt:55–60`<br>`W/ui/design/WtaScaffold.kt:174–187`|
|W04-01 · P2|六处子面板仍直接构造 Material 底部弹层|`V/ui/agent/components/AgentPanel.kt:60–90`<br>`V/ui/screens/CreateGalleryAppScreen.kt:424–440`<br>`V/ui/plugin/PluginSurface.kt:347–365,694–703`<br>`V/ui/components/LongPressMenu.kt:44–61,417–432`<br>`W/embedded/WebToAppDesign.kt:65–69,299–310`<br>`I/webtoapp/KiyoriWebToAppChrome.kt:239–250`<br>`Q/integration.py:22–42,258–274`|
|W05-01 · P2|工坊与阅读带回的 AI 顶栏使用不同底色|`I/webtoapp/WebToAppHostAiChatActivity.kt:240–241,259–326`<br>`H/feature/reading/ReaderHostAiChatActivity.kt:261–320`|
|W06-01 · P1|签名开关走工坊独立配色，未使用宿主对比策略|`V/ui/design/WtaControls.kt:112–144`<br>`W/embedded/WebToAppDesign.kt:53–78`<br>`Q/integration.py:22–42,258–274`<br>`W/ui/screens/BuildApkScreen.kt:751–760`<br>`H/ui/components/KiyoriDshControls.kt:187–231`<br>`I/webtoapp/KiyoriWebToAppChrome.kt:239–277`|

### 回归测试定位与执行

以下为直接受影响及应保持通过的既有回归用例。列出的为基线方法行号和名称。仅文件清单中的测试需要按上文修改。新增用例沿用同模块测试设施，先用可注入的调度器、时钟或假源隔离磁盘与系统服务。

- `WT/WebToAppContextTest.kt`　14 `storageAndPreferencesCannotOverwriteHost`、26 `wrappingIsIdempotent`、30 `databaseDeletionTargetsOnlyTheModule`
- `WT/AppStudioPolicyTest.kt`　31 `rejectsMalformedInputsBeforeWriting`、63 `sameNamesGetDistinctStableIdentitiesAndConflictsFail`、74 `htmlUpdatePreparesNewRevisionAndFailurePreservesPreviousFiles`、114 `cancellationWhileWaitingDoesNotAcquireOrReplayMutation`、130 `perProjectBuildLeaseBlocksSameProjectWithoutBlockingCatalogOrOtherProjects`、167 `htmlFlagsAndBrowserToolbarHaveOneEffectiveValue`、185 `explicitArbitraryUserAgentWinsOverDesktopWithoutInventedClientHints`、196 `rejectsFakeIconsAndUnsignedExportsAndCleansOrphanBuildRecords`
- `WT/WebToAppSigningMigrationTest.kt`　15 `preservesTheExistingExportCertificate`、27 `invalidExistingKeyCannotSilentlyChangeTheSigningIdentity`
- `WT/WebToAppExportTest.kt`　23 `buildsAnIndependentlyVerifiedSignedHtmlApk`
- `T/ui/components/KiyoriDshControlsTest.kt`　14 `contrast ratio distinguishes black on white and identical colors`、22 `refactored domains do not regress to raw material sliders switches filter chips or cards`
- `Q/test_integration.py`　24 `test_snapshot_and_reviewed_patches_are_pinned`、29 `test_dependency_import_keeps_windows_and_retires_old_android_template`、44 `test_source_tampering_is_rejected`、56 `test_reviewed_patch_keeps_original_hash_and_rejects_tampering`、88 `test_security_updated_templates_keep_locale_locks_and_retire_stale_shared_packs`、110 `test_manifest_has_one_private_entry_and_own_provider`、134 `test_resources_cannot_override_host_names`、144 `test_host_apk_can_never_be_used_as_export_template`、150 `test_builder_and_home_use_the_host_adapters`
- `T/app/shell/KiyoriAiDrawerHostContractTest.kt`　50 `bothHostsUseSharedProjectionAndReaderProvidesSettingsThemeBeforeModelPage`

未来实施者在 Kiyori 根目录串行运行下列定向命令，每条通过后再进入下一条。每阶段最后执行[统一验证](#verify)。

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tools/webtoapp -p test_integration.py
.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*WebToAppContextTest" --tests "*AppStudioPolicyTest" --tests "*WebToAppSigningMigrationTest" --tests "*WebToAppExportTest" --tests "*StudioStartupLanguageTest" --tests "*StudioHomeProjectionTest" --tests "*StudioNodeSessionTest" --tests "*StudioLogRotationTest" --no-daemon --console=plain
.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriDshControlsTest" --tests "*KiyoriAiDrawerHostContractTest" --tests "*StudioChromeTest" --no-daemon --console=plain
```

<a id="phase-4"></a>

## Phase 4 · 跨进程主题、外观与 LiquidGlass

### 4.1　XA1 先复现路径，再接入只读解析

**所有者与取证**　`H/app/theme/KiyoriTheme.kt:126–163,211–221,268–285` 取 appliedPackFingerprint 和自定义文件 length:mtime 后在 IO publish。`D/KiyoriCrossProcessAppearance.kt:62–106,318–355,372–393` 持有快照及修订。`I/imagegeneration/KiyoriImageGenerationAppearance.kt:44–50` 的 applyTo 由宿主安装委托。保持广播包限定、RECEIVER_NOT_EXPORTED、已有 Bundle 键、语言/字号和文件格式。自定义字体指纹是元数据，不能把它当内容摘要。

`H/app/KiyoriApplication.kt:794–807` 在 attach 时分别包装工坊、生成和原样阅读。`W/embedded/WebToAppContext.kt:11–36`、`N/NightmareContext.kt:17–44` 会创建自己的 files 子目录。`D/KiyoriThemePackValidator.kt:929–934` 取 applicationContext.filesDir。阅读 runtime 的 appCtx 与 L161 宿主 Application 也必须区分。先在同版本、同 UID 用户包夹具对照“当前根规范路径是否等于宿主根、是否存在、是否命中完整摘要、是否发生写操作”，只输出布尔和计数，禁止输出路径、字体名及用户 JSON。 **只有复现错根才换根**。若相等，仍拆只读解析和组合 IO。

`H/app/KiyoriApplication.kt:145–161,786–807` 只在对应工具初始化前创建受限设计层 reader。可在 super.attachBaseContext 包装前保存未包装 base.applicationInfo.dataDir 字符串，IO 中从固定 files/kiyori_theme_packs 派生。先与宿主真实 filesDir 对照，设备保护存储等不等价时禁止启用。工具不接收宿主 Context、任意目录、写接口或宿主 DataStore。只对固定目录开放受验证 ID，未复现前用当前经确认的根。原写入、恢复和 rw 锁 L565–586、644–688、801–861、881–918 只归主进程。

```kotlin
// D/KiyoriThemePackValidator.kt 内，专供工具，root 由宿主闭包绑定
internal fun readVerified(root: File, id: String, expected: String?): KiyoriThemePack {
    KiyoriThemePack.builtInById(id)?.let { return it }
    val publicId = KiyoriThemePack.publicThemeIdFor(id)
    require(KiyoriThemePack.isUserThemeId(id) && KiyoriThemePack.isValidThemeId(publicId))
    val parent = root.canonicalFile
    val raw = File(parent, id)
    val dir = raw.canonicalFile
    require(dir == raw.absoluteFile && dir.parentFile == parent && dir.isDirectory)
    val result = KiyoriThemePackValidator.validateFolder(dir)
    require(KiyoriThemePack.publicThemeIdFor(result.pack.id) == publicId)
    require(expected == null || expected == result.contentFingerprint)
    return result.pack.copy(id = id, builtIn = false, folderPath = dir.absolutePath,
        assetRevision = revisionFromFingerprint(result.contentFingerprint))
}
```

草案提取 L875–879 的私有 revisionFromFingerprint 供原写库和新读者共用，不复制算法。`D/KiyoriThemePack.kt:465–470` 的 isUserThemeId 只看前缀，不能省略有效 ID 和父目录检查。先验证根自身未跳出受信的 files 目录并拒绝链接，再在 IO 用已有 `.lock` 的只读 FileInputStream.channel 申请共享锁，与 L904–918 独占写锁互斥。锁冲突或目录缺失显式区分 Busy/Missing，不能新建锁或调用 recover。没有锁文件的历史目录必须先由原 owner 证明可安全读，未证明保持门禁。释放流和锁用 use，锁持有期间禁止调用写库。L225–274 的有界 manifest、JSON、资产和 validateParts 已有真实校验，L537–558 只是 forceRefresh，L740–789 缓存会按元数据命中。工具端禁止用 id-only 命中，也不能在失配、删除后复用旧缓存。

**字体与资产**　在同一读取窗口内完成 `resolveEffectiveFontSpec`（L62–113，自定义优先）与 `D/Type.kt:32–51,82–129` 的 createCustomTypography，禁止组合中 canonicalFile、exists、Font(file)。外部自定义路径只允许来自现有受信宿主快照，沿用 file:// 处理，只访问授权字体，不以 Intent 指定主题根。核对 L158 的 length:mtime，包内字体用已验证资产。若后续消费者仍会按 folderPath 延迟重开文件，则这一段仍有替换竞态。必须先在锁内构造已加载的内存字体和资源，验证退出锁后首绘无二次文件读取；无法证明时保留 `verification_pending`，不能声称目录锁永久保护路径。缺包、损坏、字体失效、无法取锁各出独立错误状态，显示可重试说明和返回，不伪装默认包已命中。无选包和内置包仍走纯内存快速路径。旧协议无指纹时完整校验并携带实测摘要，不复用同 ID 旧帧。

### 4.2　XA1 修订仲裁和整帧发布

`D/KiyoriCrossProcessAppearance.kt:230–248,390–412` 的 shouldAcceptRevision 接受等号，而 shouldAcceptSnapshot 对相同正修订的变化要求新包指纹，单换字体会被挡。`R/embedded/ReaderDesign.kt:219–245,245–304` 还拒绝负数并按内容去重。保留两个原方法并为工具增加明确的 `acceptToolSnapshot`，不修改其他业务调用者。把对快照的写入收口到每进程一个 Main owner，广播与 Intent 同一函数；Compose 不靠多个 LaunchedEffect 竞争决定时序。

```kotlin
internal fun acceptToolSnapshot(old: KiyoriCrossProcessAppearanceSnapshot?,
    next: KiyoriCrossProcessAppearanceSnapshot): Boolean =
    next.revision >= 0L &&
        KiyoriCrossProcessAppearance.shouldAcceptRevision(old?.revision, next.revision) &&
        old != next

internal data class ToolKey(val snapshot: KiyoriCrossProcessAppearanceSnapshot,
    val dark: Boolean, val resourcesEpoch: Long)
internal data class ToolFrame(val key: ToolKey, val value: KiyoriResolvedAppearance,
    val typography: Typography)

@MainThread fun request(key: ToolKey, revalidate: Boolean = false) {
    if (!revalidate && current == key) return
    current = key
    val ticket = ++serial
    work?.cancel()
    state.value = Loading(key)
    work = scope.launch(Dispatchers.Main.immediate) {
        try {
            val frame = withContext(io) { assemble(key) }
            ensureActive()
            if (ticket == serial && key == current) state.value = Ready(frame)
        } catch (c: CancellationException) { throw c }
        catch (e: Exception) {
            if (ticket == serial && key == current) state.value = Failed(key, safeCode(e))
        }
    }
}
```

- `scope` 为进程 SupervisorJob，io 注入 Dispatchers.IO。状态初始 Idle，首个明确无包或内置且无文件字体直接给 Ready。用户包首次 Loading 放同极性、不展示错误字体的静态表面。已有内容切换保持原组合身份和 VM，遮住旧视觉并禁止旧交互，待 Ready 一次换完整 frame，不能因转入 Loading 再发任务或重建导航栈。组合同步比对请求 key 与 Ready.key，禁止在 effect 尚未执行的一帧将旧 Ready 配新输入。异步 only-on-key，勿用 key(frame) 包整个工作台。
- `assemble(key: ToolKey): ToolFrame` 同一次 IO 取包与字体，纯颜色计算 `D/KiyoriGlobalAppearance.kt:325–343,493–526` 可用 Default，禁止持锁跨挂起点。保留 `surfacePreset`、透明度、强调色、动态媒体、图标、黑底、缩放等对应字段。结构化 key 包含 revision、包 ID、包/字体指纹、路径、fontScale、实际明暗和全部内容。A→B→A 依赖 serial，不能只比 key。保留最多四项轻量已解析结果，不缓存 Context、Bitmap 或永久持有资产字节。重入页面、删除或换包强制 revalidate，内存缓存不替代存在性检查。
- 顺序测试为初始 null、负数拒绝、0→0 不同内容接收、0→5、5→0/4 拒绝、5→5 同内容去重、同修订包变化或仅字体变化均准入。相同 revision 下没有跨进程全序信息，真实新事件按 Main 到达顺序，重复重组/旋转重放的 Activity 初始值不得覆盖已接收广播。保留当前宿主快照与已消费启动身份，重建只读现有状态，singleTop 的新 Intent 才重新比较。同修订两份不同数据且无新鲜度证明时不得宣称知道上游生成顺序。旧 IO 无论成功失败均不可晚发布。

### 4.3　XA1 三个接入点和阅读全链

**生成和工坊**　`I/imagegeneration/KiyoriImageGenerationChrome.kt:83–177,195–215` 与 `I/webtoapp/KiyoriWebToAppChrome.kt:78–174,180–201` 移除各自按 ID 的 fastPathPack、produceState、组合字体解析。初次 fromIntent 为 null 时沿用现有初始策略，不将缺失 Intent 当作 revision=0 的真实事件。两处 Theme 的嵌套调用复用同一个 frame 和 receiver。使用进程安装的只读解析器，只有最外层负责接收，注销须配对，多窗口按订阅计数。保留系统栏、降低动效、触感和 KiyoriSettingsTheme。工坊将已准入的真实广播投递 Phase 3 的 `WebToAppDesign.accept` 与语言 owner，避免它持有的旧 Intent 重新覆盖。图片生成只消费外观，不把 languageCode 写入 NightmareLocales。内层 `P/ui_adaptation.py:181–194` 仍按原画布色逻辑工作。

**阅读**　`H/app/KiyoriApplication.kt:161–234,237–307` 去掉任意形状命中与同步读包，把 cfg 构造和 mist 字段投影原样提作纯函数。`R/embedded/ReaderDesign.kt:133–174,178–200` 保持构造参数及旧回调类型，增加具有默认实现的组合插槽。给 Reader 的结果只含 Material 类型和本地数据，不传 KiyoriResolvedAppearance。

```kotlin
// R/embedded/ReaderDesign.kt，宿主实现持有完整 frame，库只收这一份投影
data class ReaderFrame(val colors: ColorScheme, val shapes: Shapes,
    val typography: Typography, val mist: ReaderMistTokens, val realtime: Boolean)
@Composable fun ProvideFrame(dark: Boolean, appearance: ReaderHostAppearance?,
    content: @Composable (ReaderFrame?) -> Unit) {
    ProvideHostAppearance(dark, appearance) { content(null) }
}
internal val LocalReaderFrame = compositionLocalOf<ReaderFrame?> { null }
```

1. `I/reading/KiyoriReaderChrome.kt:26–57` 实现 ProvideFrame，向外提供 LocalKiyoriResolvedAppearance，在其内容域内计算实时门，再调用 content(frame)。仅宿主层负责 Loading/Failed。原测试替身 `RT/ui/theme/ReaderRefinementPresentationTest.kt:72`、`ReaderPresentationTest.kt:784` 走接口默认实现。`appearanceResolver` 的 L35–38 调用与 Application L234 赋值成对改为只读已发布状态，不允许从同步 getter 启动磁盘工作。
2. `R/ui/theme/AppTheme.kt:31–56` 提前包外层 ProvideFrame，先按真实配置算 effectiveDark，预览 L70–84 用传入 dark，实际 L128–137 跟随系统。`CompositionLocalProvider(LocalReaderFrame provides frame)` 内再构造 presentation。L75–84,163–169,232–237 先读 frame.colors/mist/shapes；L109、265 移除重复 ProvideHostAppearance 调用。L145 嵌入 appFontPath 已为空，保持。`R/ui/theme/ThemeComponents.kt:279–310` 先取 frame.typography，`ReaderMistChrome.kt:40–49` 先读已提供的 token。把 frame 本身放进相关 remember 键，不能只依赖旧 hostAppearance。所有旧 resolveColorScheme、resolveMistTokens、resolveShapes、typographyFactory 仅保留无宿主/预览或已确认内存值，绝不在 remember 内调读库。
3. R01-03 `I/reading/KiyoriReaderChrome.kt:62–111` 的 styleLegacySheet 保持签名。对已安装宿主使用当前已确认 frame 的 isDark、mistBackdropColors.sheetFill、sheetFallbackFill、sheetHairline；首次准备完再显示对应弹层，换肤时只在 dialog 正 attached 的生命周期内重绘。L64 判断已存在 handle 只能跳过 padding 和 addView，不能跳过重新着色。无宿主测试保留原主题。三个调用为 `R/base/BaseBottomSheetDialogFragment.kt:34`、`R/base/BasePrefDialogFragment.kt:20`、`R/ui/widget/dialog/BottomWebViewDialog.kt:173`，不动 behavior、脚本、布局和 dismiss listener。用 attach 监听释放订阅，禁止把 dialog 缓存在进程对象。

### 4.4　XA2 LiquidGlass 生产者和消费者共用一个值

`D/LiquidGlass.kt:53–88` 原来每个 rememberIsPowerSaveMode 各注册。与 Wave 3.1A 的 B08 共用一次变更，避免两个 owner。保留其无参签名，抽一个进程内、仅持 applicationContext 的引用计数观察者。Main 上 0→1 注册原广播并立即重读，1→0 注销，冷订阅首值取真实 PowerManager，generation 使旧回调无效，注册失败可诊断且禁止假装成功注销。`rememberShouldRenderRealtimeLiquidGlass` L92–99、BackdropBox L121–149 与消费端 L167–185 使用同一来源。独立语义为用户开启、API ≥33、未减少透明、且未同时命中“省电时减少”和实际省电。无真实 backdrop 不执行 drawBackdrop。

```kotlin
// 放在 ReaderChrome 实现已提供 LocalKiyoriResolvedAppearance 的子组合
val realtime = rememberShouldRenderRealtimeLiquidGlass(resolved.config.liquidGlass)
// 阅读内部顶栏与 FAB 的同一判断
@Composable internal fun topBarLiquidGlassEnabled(): Boolean {
    val live = LocalReaderFrame.current?.realtime
    return LocalTopBarBackdrop.current != null &&
        Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU && live != false
}
```

|点位|门控写法|
|---|---|
|`R/ui/theme/AppTheme.kt:34–45`、`ui/widget/components/AppScaffold.kt:73–108,132,167,218`|嵌入模式把 presentation.topBarButtonStyle 与背景、内容两层 source 都接 frame.realtime，禁止旧 style 的 OR 重新打开。无注入保持原配置。|
|`ReaderSettingsPage.kt:236–247,344–355`，`R/ui/main/MainScreen.kt:286–293,546–554,696–705`|两个 headerBackdrop、首页 layerBackdrop 与 ProvideLiquidGlassBackdrop 用同一个布尔，关闭时下发 null，不能误取祖先过期源。非嵌入 useLiquidGlass/haze 不变。|
|`R/ui/widget/components/topbar/TopBarLiquidGlass.kt:28–49,115–116` → `AppFloatingActionButton.kt:100–113`|修饰器入口和 enabled 同时判断，数据源为空用原普通分支。保持 L35–39 的绘制夹值和深度/色散，解码见 Phase 1。工具条其他调用同样经共享函数。|
|`R/ui/book/read/ReadBookRouteScreen.kt:214–221,727–734,867–875`，`W/ui/screens/HomeScreen.kt:468–474,580–590`|给 1.3 的 effectsAllowed 和 3.4 的 overlay 接入同一政策。只对授权的实时候选采样，Haze 保持独立配置。不要将定义于 L260 之后的其他宿主修饰器限幅当作本次协议修改。|

### 4.5　验证与回滚

- 扩 `T/design/theme/KiyoriThemePackSafetyAndConsumersTest.kt`。`readOnlyRootNeverRecoversOrWrites` 用三个 TemporaryFolder、真实夹具、只读权限、缺失 live/.old 和符号链接，比较文件清单、摘要、时间、锁存在性及校验次数。`fingerprintMismatchRejectsValidButDifferentPack` 导入 A 后同 ID 换 B、删包、等长改资产、损坏 JSON，旧期望永远得不到 A/B 成功。另测共享读与独占写碰撞。
- 新 `T/design/theme/ToolAppearanceRevisionTest.kt` 的 `revisionMatrixAndFontOnly`、`lateAThenBThenACannotPublish`、`oneFrameFeedsEveryConsumer`。用 Deferred 乱序成功/失败、改变夜间、字体、方向，注入计数解析器断言组合线程磁盘数零、过期发布零、同时只有一代。扩 `RT/embedded/ReaderAppearanceAndLocaleSyncTest.kt` 做所有玻璃字段与三种修订来源的等价向量，跨模块比较放 app 测试。
- 新 `T/design/theme/LiquidGlassPowerObserverTest.kt` 的 `oneReceiverPerProcessAndNoPostDisposeDelivery` 与 `producerConsumerTruthTable`。假功耗源、API 32/33、两开关、降低透明、广播、消费者无源和多窗口；N 个订阅注册一次，最后离开零。扩 `T/ui/components/KiyoriReaderChromeTest.kt:84–109` 强制宿主暗/系统亮，连续换色不叠加 28dp，不改 behavior，离窗无订阅。
- 先撤实时观察与阅读 UI 接线，再按工具撤 frame 和请求入口，最后撤共享只读解析。恢复 Application 对应回调时同时恢复三端消费，不能保留空 resolver。保持宿主库、锁、修订文件、偏好、字体及模块私有目录原状。

### 文件清单与初审证据

计划 21 个文件。以下路径使用文首目录代号，标记只修饰紧随其后的路径。

- **现有文件（19）**　`H/app/KiyoriApplication.kt`、`D/KiyoriThemePackValidator.kt`、`D/KiyoriCrossProcessAppearance.kt`、`D/LiquidGlass.kt`、`I/reading/KiyoriReaderChrome.kt`、`I/imagegeneration/KiyoriImageGenerationChrome.kt`、`I/webtoapp/KiyoriWebToAppChrome.kt`、`R/embedded/ReaderDesign.kt`、`R/ui/theme/AppTheme.kt`、`R/ui/theme/ThemeComponents.kt`、`R/ui/theme/ReaderMistChrome.kt`、`R/ui/widget/components/AppScaffold.kt`、`R/ui/widget/components/topbar/TopBarLiquidGlass.kt`、`R/ui/widget/components/ReaderSettingsPage.kt`、`R/ui/main/MainScreen.kt`、`R/ui/book/read/ReadBookRouteScreen.kt`、`T/design/theme/KiyoriThemePackSafetyAndConsumersTest.kt`、`T/ui/components/KiyoriReaderChromeTest.kt`、`RT/embedded/ReaderAppearanceAndLocaleSyncTest.kt`
- **新增文件（2）**　`+T/design/theme/ToolAppearanceRevisionTest.kt`、`+T/design/theme/LiquidGlassPowerObserverTest.kt`

|初审编号与优先级|现状|基线文件及行区间|
|---|---|---|
|A05 · P1|工坊与生成的用户主题包目录落在模块私有子树|`D/KiyoriThemePackValidator.kt:929–934,541–554,881–896`<br>`H/app/KiyoriApplication.kt:794–806,158–166`<br>`W/embedded/WebToAppContext.kt:23–36`<br>`N/NightmareContext.kt:28–44`<br>`I/imagegeneration/KiyoriImageGenerationChrome.kt:122–152`<br>`I/webtoapp/KiyoriWebToAppChrome.kt:119–151`|
|A06 · P1|组合解析用户包会触达锁、文件和 JSON 校验|`H/app/KiyoriApplication.kt:171–222`<br>`I/reading/KiyoriReaderChrome.kt:28–46`<br>`R/ui/theme/AppTheme.kt:70–109`<br>`D/KiyoriThemePackValidator.kt:537–558,740–766,226–242`|
|R01-01 · P1|阅读端把宿主 61–70 截为 60|`R/embedded/ReaderDesign.kt:115–123,252–264,288–301`<br>`D/KiyoriGlobalAppearance.kt:120–153`<br>`D/KiyoriCrossProcessAppearance.kt:170–178,271–280`<br>`H/app/KiyoriApplication.kt:194–205`<br>`H/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:164–178`|
|R01-02 · P1|阅读顶栏与悬浮按钮没有使用省电标志|`R/embedded/ReaderDesign.kt:179–190,115–123,288–296`<br>`I/reading/KiyoriReaderChrome.kt:30–57,114–134`<br>`R/ui/theme/AppTheme.kt:31–45`<br>`R/ui/widget/components/AppScaffold.kt:71–110`<br>`R/ui/widget/components/topbar/TopBarLiquidGlass.kt:28–56,115–116`<br>`R/ui/widget/components/AppFloatingActionButton.kt:100–113`<br>`R/ui/widget/components/ReaderSettingsPage.kt:235–248,343–356`<br>`R/ui/main/MainScreen.kt:286–293,546–554,697–702`<br>`D/LiquidGlass.kt:92–99,167–185`|
|R01-03 · P2|旧书源弹层用系统夜间标志选择玻璃色|`I/reading/KiyoriReaderChrome.kt:30–45,62–85,88–110`<br>`R/base/BaseBottomSheetDialogFragment.kt:31–36`<br>`R/ui/theme/AppTheme.kt:131–136,232–234`|
|R02-01 · P2|正文固定菜单仍挂载通用采样层|`R/ui/book/read/ReadBookRouteScreen.kt:214–221,727–735,829–844,867–875`<br>`R/ui/book/read/ReadBookMenuBar.kt:91–92,194–205`<br>`docs/doc-src/contracts/legado_md3_reading.md:89–96`|
|W01-01 · P1|新建项目按钮不在首页的正文采样范围内|`W/ui/screens/HomeScreen.kt:441–474,580–590`<br>`W/ui/design/WtaScaffold.kt:68–113`<br>`I/webtoapp/KiyoriWebToAppChrome.kt:281–302,364–376`<br>`H/ui/components/KiyoriDshPrimitives.kt:501–518`<br>`D/LiquidGlass.kt:172–185`|

### 回归测试定位与执行

以下为直接受影响及应保持通过的既有回归用例。列出的为基线方法行号和名称。仅文件清单中的测试需要按上文修改。新增用例沿用同模块测试设施，先用可注入的调度器、时钟或假源隔离磁盘与系统服务。

- `RT/embedded/ReaderAppearanceAndLocaleSyncTest.kt`　28 `acceptEnforcesMonotonicRevisionGuardAndParsesGlobalAppearanceFields`、101 `acceptIgnoresUnrelatedIntentAndClampsScaleBounds`、127 `resolveLocalesForTagMapsAllSupportedLanguageTagsCleanly`
- `RT/embedded/ReaderDeepLinkAndChromeTest.kt`　44 `read aloud config tag maps to dedicated route and resolves to MultiRoleRule`、68 `existing six config tags and fallback keep identical route mappings`、94 `navigating to MultiRoleRule via onNewIntent preserves active reading stack and avoids duplicates`、110 `cloud TTS engines opened from MultiRoleRule preserves cold-start voice center back stack`、120 `ReaderDesignOwner enforces monotonic revision and applies same-revision content updates`、190 `ReaderHost logCenterIntent targets unified log host with explicit source`
- `RT/embedded/ReaderMistTokensTest.kt`　26 `light and dark mist tokens provide distinct non-transparent backdrop and hairline edges`、48 `ReaderDesign resolves default mist tokens when host override is omitted`、60 `ReaderDesign honors custom host mist token factory`、75 `ReaderHostAppearance resolves system and explicit dark theme correctly`、88 `ReaderDesignOwner install is idempotent-guarded and reset clears state`、113 `ReaderDesignOwner accept ignores null intent`
- `T/ui/components/KiyoriReaderChromeTest.kt`　38 `readerUsesTheExactSettingsHomeColorBadge`、56 `sharedReaderSheetKeepsHeaderAndActionReachableAndFinishesExternalDismissal`、84 `legacySheetHandleDoesNotCoverContentOrAccumulatePadding`
- `T/ui/components/KiyoriReaderThemeCompatibilityTest.kt`　26 `versionQualifiedNavigationBarsKeepBothColorSchemes`
- `T/ui/components/KiyoriBottomBarLayoutTest.kt`　59 `embeddedReaderUsesTheSameFixedFiveLabeledSlots`、95 `labeledAndIconOnlyBarsStayEqualAndPreserveIconCenter`、131 `navigationInsetsAreAddedOnceOutsideTheFixedContent`、151 `bottomAndSideOfEachSlotRespondAndDisabledSlotDoesNot`、169 `actualBilibiliBarKeepsFiveTabsAndSelectedState`、189 `floatingCapsuleBottomBarFitsFiveFourCharLabelsCleanly`、223 `everyDocumentFormatAndModeHasTheSameHeightAndBlockedActionsStillExplain`、245 `actualFileSelectionBarFitsNarrowScreenWithoutLosingDisabledState`
- `T/design/theme/KiyoriThemePackSafetyAndConsumersTest.kt`　50 `pngImagePackSurvivesImportListReloadExportAndReimport`、100 `ttfFontPackSurvivesImportReloadAndResolvesBundledFontPath`、145 `combinedPngAndTtfPackRoundTripsAndHitsMemoryCache`、197 `sameIdReplacementUpdatesFingerprintAndAssets`、238 `simulatedReloadFailureRollsBackCleanlyToPreviousWorkingPack`、295 `crashRecoveryRestoresBackupWhenLiveDirMissingOrCorruptAndListIsNonDestructive`、371 `crossProcessAppearanceDetectsSameIdResourceChangeAndAvoidsRevisionInflation`、443 `readerDesignOwnerRejectsStaleRevisionAndZeroOverPositiveRevision`、500 `appearanceConsumersMaintainContrastTouchTargetsAndEmptyStateDefaults`
- `T/design/theme/KiyoriGlobalAppearanceEngineTest.kt`　27 `oklchAllPresetsAndDerivedHuesPassWcagContrastGuard`、65 `themePackExtendsInheritanceAndExplicitNullResetWork`、109 `themePackValidatorRejectsMalformedAndUnsafeArchives`、140 `themePackLibrarySupportsAtomicInstallExportOverwriteAndDelete`、166 `resolveKiyoriAppearanceTransformsEntirePaletteSurfacesAndShapes`、193 `previewControllerIsolatesDraftAndSupportsUndo`、213 `crossProcessRevisionGuardRejectsStaleSnapshots`

未来实施者在 Kiyori 根目录串行运行下列定向命令，每条通过后再进入下一条。每阶段最后执行[统一验证](#verify)。

```powershell
.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderAppearanceAndLocaleSyncTest" --tests "*ReaderDeepLinkAndChromeTest" --tests "*ReaderMistTokensTest" --no-daemon --console=plain
.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriReaderChromeTest" --tests "*KiyoriReaderThemeCompatibilityTest" --tests "*KiyoriBottomBarLayoutTest" --tests "*KiyoriThemePackSafetyAndConsumersTest" --tests "*KiyoriGlobalAppearanceEngineTest" --tests "*ToolAppearanceRevisionTest" --tests "*LiquidGlassPowerObserverTest" --no-daemon --console=plain
```

<a id="verify"></a>

## 统一验证与退出条件

**证据层级**　已复用两份初审并逐项核对基线代码、生成规则、既有测试和仓库边界。已验证本批 JSON 格式。以下均为实施后操作，当前没有修改主仓，没有运行仓库解释器、Gradle、架构检查、设备或导出任务。所有新增测试、性能、真机和脚本生成结果均为 `verification_pending`。报告的 validate 不证明 Kotlin 草案能编译，也不代表已归档。

### 每阶段合并前

1. 以文首 SHA 先保存既有检查结果。按专项清单分步提交前先审差异和测试输出，核对测试方法确实执行，不能把未发现用例当通过。后续阶段以通过的前一阶段为集成基线，同时保留原 SHA 作为累计比较。Wave 2.2A 依赖三端已有首帧与失败承载面。Phase 2/3 分别先验证 P/Q 的精确替换，再通过对应变体生成并编译，固定输入文件差异必须为空。文档事实若变化，按仓库规则同步上文所列领域契约和专项记录。
2. `ci/script/check_architecture_boundaries.py:2506–2527,7363–7387,8334–8342,8503–8511,11251–11264`。不增加具体 Application 消费者或旧全局成员，保留主初始化接口。解析实现留在设计层，I 只适配。`I/webtoapp/KiyoriWebToAppChrome.kt:47` 的 resolveKiyoriColorScheme 是精确导入集合的一员，基线该文件仅有此导入。不要让 IDE 批量整理误删，也不要伪造调用。若重构改变受约束集合，单独核对契约后再切换。保持宿主主题和 Type 的创建点计数。禁止复制宿主主题、在库内导入宿主包、放宽检查器或更新白名单掩盖差异。这里约束的依赖方向是库代码不能引用宿主类型，宿主可以导入库。若检查要求与拟改接线冲突，停该补丁，先把适配收回原合法位置。
3. `T/ui/components/KiyoriDshControlsTest.kt:21–76` 的原始控件扫描与首审 G01-01 涉及的既存滑杆问题要先在相同 SHA 上单跑，区分原有结果和本轮回归。不能先认定失败，也不能放行新增违例。Phase 3 工坊和阅读的 AI 入口均保留模型页主题与抽屉投影。阅读库测试只依赖本库假实现，跨模块主题一致性由宿主测试负责。
4. 未来开发阶段从仓库根目录逐条执行。仓库脚本使用项目解释器，外部报告校验独立使用系统 Python。未通过的步骤保留输出，修正后重跑。assembleDebug 必须串行收尾，核对实际产物时间、大小和摘要，禁止用旧 APK 代验。

```powershell
git status --short --branch
git rev-parse HEAD
git diff --check
git diff --cached --check
git diff --stat 68fc7760d3534b1aef3dce568ac951cba609ddd8
git diff --exit-code 68fc7760d3534b1aef3dce568ac951cba609ddd8 -- libraries/nightmare/upstream libraries/webtoapp/upstream
.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --repository . --require-main --base 68fc7760d3534b1aef3dce568ac951cba609ddd8
.\gradlew.bat :app:assembleDebug --no-daemon --console=plain
Get-Item -LiteralPath build/android/app/outputs/apk/debug/app-debug.apk | Select-Object FullName,Length,LastWriteTime
Get-FileHash -Algorithm SHA256 -LiteralPath build/android/app/outputs/apk/debug/app-debug.apk
git status --short
```

### 现场验证矩阵

沿用 [Wave 0 计划第 28 行](../20261226-wave0-perf-apk/plan.md)。取得设备和数据授权后，同机、同 API、同编译状态与变体、同数据、温控、电源和网络。按主进程也冷、主进程热工具冷、工具热重入拆桶，记录进程身份和实际创建顺序。每组建议至少 20 对交替样本，保留失败、原始分布和样本数，列 p50、p95、慢帧率、崩溃、ANR。主操作 p95 和慢帧率相对基线各不得恶化超过 5%，原为零保持零。超限复测。没有足够成功样本不报提速。

|探针|时点和判断|
|---|---|
|公共时钟|宿主点击处理开始为 t0，分记调用 startActivity 前、目标进程 Application、首个呈现的应用帧、首个可操作内容帧、首个操作成功反馈。后三个时点依次为 t1、t2、t3，计 t1−t0、t2−t0、t3−t0。TTID/TTFD 独立列，若应用未报 fully drawn 则留空。跨进程同单调时钟，Perfetto 与 FrameTimeline 对照录屏，启动窗、过渡页、纯色和 loading 不算可操作。StrictMode 与组合计数用独立诊断轮次，禁止记录书名、文件名、模型路径、提示词、密钥和用户文本。|
|阅读|新装、升级迁移、空书架、已有书、文档、快捷方式、Provider 与播放服务先起、首读失败和抢入。记录首读开始/结束、core 发布、网关、书架第一条可点或真实空态、进入正文。冷读 Main 等待和总等待分别归因。额外页面、服务超时或任务栈变化均单独判失败。|
|图片生成|冷、热、无退出记录、长 trace、加载时旋转、新 Intent、重试、模型忙碌和快速语言切换。记录两个帧回调、取证、VM 构造和画布首个响应。核对模型、原工作流、历史和操作次数。抽屉与设备面板、设置、日志、导出确认随模块语言，宿主和阅读不变。|
|工坊|有无宿主快照、旧偏好、真实空库及大库、连续输入及清空、手排与分类、慢 Node 启停。首批按 DAO 真实发射计算，区分语言就绪、过滤完成和列表可点。核对 FAB 后方有可辨正文且不录自身，手势/三键导航均能滚到末项。对导出样本检查清单、DEX、资源和签名，独立 shell 无 Kiyori 宿主类和进程接线。|
|共享|系统亮/暗 × 宿主跟随/强制，内置/用户包、同 ID 替换、删除、字体单换、乱序广播、进程重建、降透明、省电、API 32 与 33+。320/360dp、横屏、大字、RTL、IME、边到边、弹层连开关。读写根与锁只记布尔，检查各端同修订的色、形状、字体、字号、玻璃与首次呈现，组合内主题文件 IO 次数应为零。|

**退出与回滚**　单项无法证明时保持 `verification_pending`。收集可复现输入、最后一个通过的阶段、受影响入口和最短失败路径。按依赖逆序撤回相关补丁，复跑同一组用例及 APK 验证。P/Q 以变换分支为单位，Phase 4 先解除消费再撤提供者。禁止用清库、清应用数据、恢复用户偏好或改版本掩盖回归。

<a id="calls"></a>

## 调用索引与迁移闭包

下列定位按源符号汇合声明、直接使用和测试。固定上游列出改写前行号。排除构建输出。`R/utils/ContextExtensions.kt:192` 为注释，L194 起是内存读者，运行时 init 的生产调用仅 `R/App.kt:104`。生成分支还应对照 `P/integration.py:245–256,309–326` 与 `Q/integration.py:22–42,153–157`，上游首页不参与工坊生成。Compose 默认参数、DI 和 Android 组件由前述入口矩阵补齐。保留原签名的高扇出控件由公共实现覆盖。索引中的同名局部值不代表 VM 消费，不能机械全替换。

### 阅读

**AppConfigStore.init**

- `R/App.kt:104`
- `R/utils/ContextExtensions.kt:192`（注释）
- `RT/core/ui/player/PlayerMorphHostInteractionTest.kt:63`
- `RT/data/repository/ReadRecordRepositoryTest.kt:36`
- `RT/data/repository/ReadRecordStatisticsConsistencyTest.kt:37`
- `RT/data/repository/ReadStyleThemeTransferTest.kt:45`
- `RT/domain/usecase/FindBookshelfConflictUseCaseTest.kt:30`
- `RT/domain/usecase/ResolveBookshelfConflictUseCaseTest.kt:43`
- `RT/embedded/ReaderDocumentReadTest.kt:64`
- `RT/feature/explore/ExploreKindSelectSheetTest.kt:64`
- `RT/feature/explore/ExploreMainViewModelTest.kt:48`
- `RT/help/book/ContentProcessorSemanticIntegrationTest.kt:84`
- `RT/service/readaloud/PlaybackCapsuleGatewayAdapterTest.kt:50`
- `RT/service/readaloud/ReadAloudBookSessionTest.kt:72`
- `RT/ui/book/audio/AudioPlayViewModelInitializationTest.kt:48`
- `RT/ui/book/read/ReadRecordAliasDelegateTest.kt:36`
- `RT/ui/book/read/ThemeListSelectionTest.kt:49`
- `RT/ui/book/readaloud/ReadAloudBarCapsuleInteractionTest.kt:61`
- `RT/ui/book/source/manage/BookSourceReorderScreenTest.kt:41`
- `RT/ui/book/toc/TocCacheRenameTest.kt:45`
- `RT/ui/book/video/VideoPlaySessionTest.kt:107`
- `RT/ui/main/FloatingNavigationContentTest.kt:70`
- `RT/ui/theme/ReaderPresentationTest.kt:717`
- `RT/ui/theme/ReaderRefinementPresentationTest.kt:59`
- `RT/ui/widget/components/AccessibilityRegressionTest.kt:66`
- `RT/ui/widget/components/menuItem/RoundDropdownMenuLazyTest.kt:56`
- `RT/ui/widget/dialog/BottomWebViewDialogTest.kt:51`

**卡片标签**

- `R/ui/book/manga/MangaSettingsPanel.kt:267`
- `R/ui/book/read/sheet/AiTextRewriteSheet.kt:107`
- `R/ui/book/read/sheet/MoreConfigSheet.kt:81`
- `R/ui/book/read/sheet/ReadAloudConfigContent.kt:91`
- `R/ui/book/read/sheet/ReaderAudioDownloadSheet.kt:146`
- `R/ui/book/read/sheet/ReaderBookSheet.kt:277`
- `R/ui/book/read/sheet/ReadStyleSheet.kt:70`
- `R/ui/book/read/sheet/SystemMenuPage.kt:92`
- `R/ui/book/read/sheet/TextProcessingSheet.kt:142`
- `R/ui/book/read/sheet/ThemeListContent.kt:229`
- `R/ui/book/read/sheet/TypographyPage.kt:166`
- `R/ui/book/readaloud/ReadAloudTimerSheet.kt:65`
- `R/ui/config/backupConfig/BackupConfigScreen.kt:394`
- `R/ui/config/coverConfig/CoverAlbumManageScreen.kt:321`
- `R/ui/widget/components/tabRow/CardTabRow.kt:52`

**阅读快照**

- `R/base/BaseActivity.kt:112`
- `R/base/BaseComposeActivity.kt:71,130`
- `R/embedded/ReaderDesign.kt:165`
- `RT/embedded/ReaderAppearanceAndLocaleSyncTest.kt:45,69,88,102,110,120`
- `RT/embedded/ReaderDeepLinkAndChromeTest.kt:137,153,167,181`
- `RT/embedded/ReaderMistTokensTest.kt:114`
- `RT/ui/theme/ReaderPresentationTest.kt:978`

**阅读主题接口**

- `H/app/KiyoriApplication.kt:247`
- `I/reading/KiyoriReaderChrome.kt:62`
- `R/base/BaseBottomSheetDialogFragment.kt:34`
- `R/base/BasePrefDialogFragment.kt:20`
- `R/embedded/ReaderDesign.kt:141,147,150,155,195`
- `R/ui/theme/AppTheme.kt:76,80,83,148,169,233,236`
- `R/ui/theme/ReaderMistChrome.kt:48`
- `R/ui/theme/ThemeComponents.kt:284,285,310`
- `R/ui/widget/dialog/BottomWebViewDialog.kt:173`
- `RT/embedded/ReaderMistTokensTest.kt:55,56,70,71`
- `RT/ui/theme/ReaderPresentationTest.kt:785`
- `RT/ui/theme/ReaderRefinementPresentationTest.kt:73`
- `T/ui/components/KiyoriReaderChromeTest.kt:95,98`

**阅读玻璃**

- `R/ui/widget/components/AppFloatingActionButton.kt:60,61,100,106`
- `R/ui/widget/components/ReaderSettingsPage.kt:48,49,101,106`
- `R/ui/widget/components/topbar/TopBarButton.kt:174,198,235,340,522,548,565,567,571,577`
- `R/ui/widget/components/topbar/TopBarLiquidGlass.kt:28,115`

### 图片生成

**创建或取得 Harness VM**

- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/agent/AgentCanvasTest.kt:26`
- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/LoadReadoutTest.kt:56,74,97,119,148,185,220`
- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ModelLabelTest.kt:22`
- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ResultFlowOutputTest.kt:23`
- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/RunBesideDownloadTest.kt:21,35`
- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/SwapFlowTest.kt:24`
- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/UseUpscalerTest.kt:17`
- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/WorkflowRestoreTest.kt:91,107,125,154,169,193,215,236,260,288`
- `NT/InstalledModelSwitchTest.kt:42`
- `T/integration/imagegeneration/ImageGenerationDrawerSummaryTest.kt:25,51`
- `U/HarnessViewModel.kt:68`
- `U/MainActivity.kt:206,290`

**页面和加载器**

- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/ResultsFullscreenTest.kt:78`
- `N/ImageGenerationStartup.kt:16`
- `NT/ImageGenerationStartupTest.kt:27,46,65`
- `U/MainActivity.kt:241,287`

**诊断读取**

- `libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/CrashReportTest.kt:118,137,141,146,158`
- `NT/ImageGenerationCrashHistoryTest.kt:43,49,52,58,63,65,70,72,75,80`
- `U/HarnessViewModel.kt:9865`

**语言写入**

- `NT/NightmareLocaleTest.kt:28,37`
- `U/ui/SettingsScreen.kt:1101`

### 应用工坊

**Node 实例和服务指令**

- `V/core/agent/export/SaveSessionAsAppUseCase.kt:137`
- `V/core/apkbuilder/ApkBuilder.kt:603`
- `V/core/apkbuilder/ApkExportPreflight.kt:129`
- `V/core/app/ProjectDirCleaner.kt:70`
- `V/core/nodejs/NodeRuntime.kt:19,87,101,131,180`
- `V/core/shell/ShellServerLauncher.kt:272`
- `V/core/stats/LivePreviewServerLauncher.kt:90`
- `V/ui/screens/AppPreviewResolver.kt:137`
- `V/ui/screens/CreateNodeJsAppScreen.kt:69,161,535`
- `V/ui/shell/ShellServerModes.kt:469`
- `V/ui/webview/WebViewActivity.kt:1842`

**首页列表**

- `V/ui/screens/AppModifierScreen.kt:164,323,329,339`
- `V/ui/screens/CreateMultiWebAppScreen.kt:734,885,889,896,910`
- `V/ui/screens/HomeScreen.kt:170`
- `V/ui/screens/PlayStoreScreen.kt:120,288`
- `V/ui/viewmodel/MainViewModel.kt:51,115,137,161,162`
- `W/ui/screens/HomeScreen.kt:169,170`

**工坊快照及语言**

- `libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/i18n/HostLanguageTest.kt:35,52`
- `V/core/i18n/Strings.kt:4344`
- `V/WebToAppApplication.kt:96`
- `W/ui/MainActivity.kt:54,56,101,197,199`

**工具行**

- `W/ui/screens/HomeScreen.kt:1573,1580,1587,1599,1607,1614,1626,1633,1640,1647,1654,1666,1673,1680,1765,1773,1780,2135`

<a id="validate"></a>

## 报告校验原始输出

系统 Python 进程退出码为 0。duplicates 列出与既有条目的相关候选，warnings 为空。以下 destination 是拟归档路径。

```powershell
python -B -X utf8 D:\10_Project\Kiyori-Reports\tools\review.py validate D:\10_Project\Kiyori-Reports\work\20261226-blueprint-a-subprocesses\report.json
```

```json
{
  "valid": true,
  "batch": "20261226-blueprint-a-subprocesses-fusion",
  "findings": 13,
  "profile": "architecture",
  "destination": "10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion",
  "duplicates": [
    {
      "id": "RA1",
      "candidates": [
        {
          "uid": "20261226-wave0-perf-startup-apk/A01",
          "score": 44,
          "reasons": [
            "同一文件 KiyoriApplication.kt"
          ]
        }
      ]
    },
    {
      "id": "RA2",
      "candidates": [
        {
          "uid": "20261226-wave0-dsh-ui-gaps/R02-01",
          "score": 47,
          "reasons": [
            "同一文件 legado_md3_reading.md"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/R01-01",
          "score": 42,
          "reasons": [
            "同一文件 KiyoriApplication.kt"
          ]
        }
      ]
    },
    {
      "id": "NA1",
      "candidates": [
        {
          "uid": "20261226-wave0-perf-startup-apk/A02",
          "score": 50,
          "reasons": [
            "同一文件 ImageGenerationStartup.kt"
          ]
        }
      ]
    },
    {
      "id": "NA2",
      "candidates": [
        {
          "uid": "20261226-wave0-dsh-ui-gaps/N01-01",
          "score": 52,
          "reasons": [
            "同一文件 KiyoriImageGenerationChrome.kt"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/N01-03",
          "score": 49,
          "reasons": [
            "标题用词接近",
            "同一文件 GenerationLogScreen.kt"
          ]
        },
        {
          "uid": "20261226-wave0-perf-startup-apk/B05",
          "score": 45,
          "reasons": [
            "同一文件 NightmareContext.kt"
          ]
        },
        {
          "uid": "20261226-wave0-perf-startup-apk/A10",
          "score": 44,
          "reasons": [
            "同一文件 ImageGenerationStartup.kt"
          ]
        }
      ]
    },
    {
      "id": "NA3",
      "candidates": [
        {
          "uid": "20261226-wave0-dsh-ui-gaps/N01-02",
          "score": 46,
          "reasons": [
            "标题用词接近",
            "同一文件 KiyoriImageGenerationChrome.kt"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/N01-04",
          "score": 44,
          "reasons": [
            "同一文件 AndroidManifest.xml"
          ]
        }
      ]
    },
    {
      "id": "WA1",
      "candidates": [
        {
          "uid": "20261226-wave0-perf-startup-apk/A03",
          "score": 48,
          "reasons": [
            "同一文件 WebToAppLauncher.kt"
          ]
        }
      ]
    },
    {
      "id": "WA3",
      "candidates": [
        {
          "uid": "20261226-wave0-perf-startup-apk/A08",
          "score": 51,
          "reasons": [
            "同一文件 WebToAppApplication.kt"
          ]
        },
        {
          "uid": "20261226-wave0-perf-startup-apk/B12",
          "score": 45,
          "reasons": [
            "同一文件 NodeRuntime.kt"
          ]
        }
      ]
    },
    {
      "id": "WA4",
      "candidates": [
        {
          "uid": "20261226-wave0-dsh-ui-gaps/W01-01",
          "score": 47,
          "reasons": [
            "同一文件 LiquidGlass.kt"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/W01-02",
          "score": 45,
          "reasons": [
            "同一文件 KiyoriWebToAppChrome.kt"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/W01-04",
          "score": 42,
          "reasons": [
            "同一文件 KiyoriWebToAppChrome.kt"
          ]
        }
      ]
    },
    {
      "id": "WA5",
      "candidates": [
        {
          "uid": "20261226-wave0-dsh-ui-gaps/W06-01",
          "score": 52,
          "reasons": [
            "同一文件 KiyoriWebToAppChrome.kt"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/W04-01",
          "score": 45,
          "reasons": [
            "同一文件 KiyoriWebToAppChrome.kt"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/W03-02",
          "score": 44,
          "reasons": [
            "同一文件 WtaScaffold.kt"
          ]
        }
      ]
    },
    {
      "id": "XA1",
      "candidates": [
        {
          "uid": "20261226-wave0-perf-startup-apk/A06",
          "score": 44,
          "reasons": [
            "同一文件 KiyoriApplication.kt"
          ]
        },
        {
          "uid": "20261226-wave0-perf-startup-apk/A05",
          "score": 42,
          "reasons": [
            "同一文件 KiyoriApplication.kt"
          ]
        }
      ]
    },
    {
      "id": "XA2",
      "candidates": [
        {
          "uid": "20261226-wave0-dsh-ui-gaps/R01-03",
          "score": 47,
          "reasons": [
            "同一文件 KiyoriReaderChrome.kt"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/G07-01",
          "score": 44,
          "reasons": [
            "同一文件 KiyoriGlobalAppearance.kt"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/R01-01",
          "score": 42,
          "reasons": [
            "同一文件 KiyoriApplication.kt"
          ]
        },
        {
          "uid": "20261226-wave0-dsh-ui-gaps/R01-02",
          "score": 42,
          "reasons": [
            "同一文件 LiquidGlass.kt"
          ]
        }
      ]
    }
  ],
  "warnings": [],
  "digest": "d701d7c2994a6cbc56e3195e5478f453a7a7c8abc883f302522efd01363abf8d",
  "status": "checked"
}
```
