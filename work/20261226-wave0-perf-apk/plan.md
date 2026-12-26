# Kiyori Route 2 执行计划 · Wave 2 / 3

本次交接只做审计与派单。每次派发复制本节、通用验收和对应工单，附 [报告](report.json) 中的完整 UID、证据与反证。UID 统一用 `20261226-wave0-perf-startup-apk/<ID>`。原始输入保存在 [初稿备份](report.original.json)，不参与投稿。

- 基线为 `main@68fc7760d3534b1aef3dce568ac951cba609ddd8`。报告规范化摘要为 `6747117887501abe515e1a41bfb04289902e36d1065444c29327ed1bcb3ac673`。
- 现有 Debug 样本 `build/android/app/outputs/apk/debug/app-debug.apk` 为 587,469,119 B，SHA-256 为 `2eb0e7879e77958720ff3da59c74c34a2dc74adb51b5c522945cfdbda6b4eb75`。未证明该包来自基线提交。后续比较必须重建配对样本。
- 29 项保留原 ID。A10 按生成窗口和工坊语言拆成两部分。A、B、C 是每批的执行槽位。按报告 order 取前十项优先复核，分别为 A01、A02、A04、A03、A05、B01、C01、C03、A06、B08。以下数字是目标、静态计数或单包模拟值，真机、构建对照与收益均为 `verification_pending`。

## 派发与合流

| 批次 | A 路 | B 路 | C 路 | 下一批前的检查 |
| --- | --- | --- | --- | --- |
| Wave 2.1 | 阅读首读 | 生成诊断与首窗 | 工坊语言、首批与后台任务 | 分进程独立首启、失败、恢复 |
| Wave 2.2 | 共享外观 | 前台服务 | ZIP 与模板 ELF | 同代外观、服务准入、实包账目闭合 |
| Wave 3.1 | 壳与玻璃 | 聊天投影 | 浏览器与文件行 | 同轨帧、状态与交互对照 |
| Wave 3.2 | 进程分派与内存回调 | 设置写入与导入 | 阅读导入 | 子进程路由、取消、短读与错序 |
| Wave 3.3 | RealSR 派生物 | Nightly R8 与依赖 | 重复与压缩候选 | 隔离单因素实验后再做合并复测 |

1. 取得未来实施授权后，由总控从同一已核准 SHA 准备三个独立 worktree，以工单号作目录和任务标识。先读最近 AGENTS、CONTEXT、正式开发准备清单和对应领域契约。核对 HEAD、工作树、未跟踪项和报告锚点。已有变化影响结论时更新证据再动手。当前交接不授权创建工作树、提交、安装、发布、联网取新制品或改动产品。
2. 15 单共 104 个互不重叠的路径，75 个既有、29 个拟新增。各单的「可写文件」是相对 Kiyori 根目录的完整白名单。标「新增」的文件及测试要在本单创建，其余路径只读。禁止编辑 upstream、生成树、子模块、凭据及锁定原件。适配器替换必须校验唯一命中并测试漂移失败。各 worktree 使用独立构建输出、报告和本地配置，不共享可写的 APK、mapping、构建树或临时文件。
3. 先补失败用例，再做最小修改。每行命令单独核对退出码，失败不可由后续命令成功掩盖。每个独立改动保留单独差异和可撤回点。按 A、B、C 顺序复核实际写集与未跟踪文件，串行集成已通过项。失败时撤回对应补丁并重跑依赖项，保留其他人修改。缺失消费者、测试依赖、来源许可或共享文件需求要报总控单独排期，不扩大白名单。共享 CI、正式文档、专项 TODO 和跨批接线只由总控在独立串行阶段更新。构建任务改动还须核对 CI 范围及行为测试。
4. 后一批以已通过的集成基线起步。2.2A 依赖 2.1 的入口与失败态，3.2A 回归 2.1C 的委托，3.3 复用 2.2C 的包体记账。未通过的依赖不带入后续样本。共享验证不构成共享写权限。

## 通用验收

- 所有工单保留 `com.kiyori`、现有 namespace、`0.1.0 / 1`、Schema、UID、迁移、备份、AIDL/JNI、协议、权限、组件身份、任务栈和签名契约。保留全部离线运行时、语言、字体、模板、图标按名查找、模型与许可证。禁止新兜底、静默替代、第二份状态所有者及强杀进程。高风险涉及启动顺序、持久化、跨进程或原生兼容，中风险涉及 UI 状态、并发与生命周期，低风险只读量化。
- 以下命令只供未来实施，在各自 worktree 根目录运行。先按项目工具链执行 `. .\tools\android\activate.ps1`。定向测试中既有类须确实执行，新增类先实现再运行，零匹配、跳过、只编译均不算通过。Python 测试使用产品工程各自的项目环境。报告库预检始终使用系统 Python。每单测试后串行执行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，核产物路径、字节数、SHA、包名版本、签名及变体。集成后重跑受影响用例。
- 启动与 UI 在另获授权的同一设备、相同系统、温控、电源、数据集、编译状态及变体下做交替配对。建议每组至少 20 次，报告样本数、原始分布、p50/p95 及失败数。冷子进程、热重入、主进程冷启分桶，记录进程身份。按点击至实际首帧、可操作、首次成功响应分别计时，另记 TTID/TTFD。使用相同轨迹的 Perfetto、帧时间线、StrictMode 和组合计数归因。拟定保护线为主操作 p95 和慢帧率相对基线均不得恶化超过 5%，零基线保持零。波动超限先复测，不按一次采样下结论。
- 进入与返回覆盖工具箱、AI 快捷、负一屏、深浅主题、用户包、七种声明语言、旋转、Home/Recents、异常退出与重建。分别看系统起始窗、应用首帧、内容稳定及关闭。保留搜索、抽屉、焦点、滚动位置与 Back 归属。首本书可打开、画布可操作、工坊首项目可打开或确认空库可创建才算就绪。禁止用延长闪屏掩盖耗时。
- 内存按进程、空闲与有任务两组，记录退出即刻、30 s、120 s 的 Java/native/graphics PSS、监听数和旧 Activity 引用链。至少 10 轮开关，停服完成后核对堆根。没有堆证据不判泄漏。日志只记录脱敏计数、时间及代际。未获设备、覆盖升级或签名验收时，明确保留 `verification_pending`。
- 包体每次只变一个因素，固定源码、工具链、ABI、输入、签名与构建模式。比较全量与增量时单列变量，每组两轮。分开列压缩载荷、头、间隙、签名块、中央目录、总包与安装后占用。禁止直接改已签包或累加不同实验上限。交付差异、测试 XML 或命令结果、证据摘要、反证、剩余风险与回滚说明。

## Wave 2.1

### 2.1A · 阅读首读与迁移次序

**高风险**　A01

**实施目标**　按 App.kt L101–145 列出首次读者。先为 AppConfigStore 建立单次加载、失败与有序发布，IO 取值，主线程按原顺序安装语言、网关、Rhino 与通知渠道。把就绪约束接到最早消费者，包括 attachBaseContext。先验证清单 L114–134 的 10 个服务、媒体按钮与 Provider，再解除同步等待。

**兼容红线**　保留 pending overlay、迁移标记、语言和权限语义。不得在空占位上设置迁移完成，禁止直接把整个 initialize 放入 launch。若任一入口在门槛前读取或依赖白名单外修改，仅交单次加载测试与阻塞证据，保留原发布顺序。

**预期量化收益**　目标 UI 冷启 Main 同步等首值 1→0，每进程首值发布 1 次，升级迁移至多 1 次，就绪前业务写入 0 次。

**可写文件**

- `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt`
- `libraries/reader/app/src/main/java/io/legado/app/App.kt`
- `libraries/reader/app/src/main/java/io/legado/app/embedded/LegadoReaderRuntime.kt`
- `libraries/reader/app/src/main/java/io/legado/app/base/BaseComposeActivity.kt`
- `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt`
- `libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt`
- `libraries/reader/app/src/main/java/io/legado/app/base/BaseService.kt`
- `libraries/reader/app/src/main/java/io/legado/app/service/WebTileService.kt`
- `libraries/reader/app/src/main/java/io/legado/app/receiver/MediaButtonReceiver.kt`
- 新增 `libraries/reader/app/src/test/java/io/legado/app/help/config/ReaderStartupReadinessTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderStartupReadinessTest" --tests "*PendingOverlayCoreTest" --tests "*ReaderAppearanceAndLocaleSyncTest" --no-daemon --console=plain
```

**验收标准**　注入慢首读、IOException、迁移失败、并发写和重复初始化。新装、旧数据、空书架、快捷方式、服务先起、授权 Provider 先访问均无未初始化读取，无丢写、重复迁移或语言闪变。

### 2.1B · 生成首窗、退出诊断与语言持久化

**高风险**　A02 A10（生成） B05

**实施目标**　通过适配器把 pending 纳入已有 IO 准备，按启动代际向 VM 交付一次诊断。准备完成后才消费，旋转复用且失败重试不丢失。用昼夜资源对齐起始背景并把准备、失败、重试接入模块语言。语言提交串行异步化，成功后仅有效 Activity 重建。

**兼容红线**　保留 API 31 门槛、模型与 NODE_TYPES 初始化顺序、进程筛选、诊断取证后清理、历史 Intent 不重放及推理准入。不得持有 Activity、回写宿主语言或修改原始主题源。

**预期量化收益**　主线程 pending 和语言 commit 各降至 0，同一退出事件最多展示 1 次。目标深色冷开时固定白色应用帧 0 帧。

**可写文件**

- `tools/nightmare_mobile/ui_adaptation.py`
- `tools/nightmare_mobile/integration.py`
- `tools/nightmare_mobile/test_integration.py`
- `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt`
- `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareLocales.kt`
- `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt`
- `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ImageGenerationStartupTest.kt`
- `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ImageGenerationCrashHistoryTest.kt`
- `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/NightmareLocaleTest.kt`
- 新增 `libraries/nightmare/src/main/res/values-night/nightmare_startup.xml`
- `libraries/nightmare/src/main/res/values/kiyori_image_generation.xml`
- `libraries/nightmare/src/main/res/values-zh/kiyori_image_generation.xml`
- `libraries/nightmare/src/main/res/values-ru/kiyori_image_generation.xml`
- `libraries/nightmare/src/main/res/values-ko/kiyori_image_generation.xml`
- `libraries/nightmare/src/main/res/values-es/kiyori_image_generation.xml`
- `libraries/nightmare/src/main/res/values-ms/kiyori_image_generation.xml`
- `libraries/nightmare/src/main/res/values-id/kiyori_image_generation.xml`
- `libraries/nightmare/src/main/res/values-pt/kiyori_image_generation.xml`

**必跑定向测试**

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tools/nightmare_mobile -p test_integration.py
.\gradlew.bat :nightmare:testDebugUnitTest --tests "*ImageGenerationStartupTest" --tests "*ImageGenerationCrashHistoryTest" --tests "*NightmareLocaleTest" --tests "*NightmareIsolationTest" --no-daemon --console=plain
```

**验收标准**　增加长 trace、无进程名、他进程退出、旋转中重试、写失败与快速切换用例。看生成结果中 VM 构造无同步诊断。录屏核对首窗至画布并检查重试错误脱敏、模型状态及返回。

### 2.1C · 工坊语言、首批与生成适配

**高风险**　A03 A04 A08 A10（工坊） B12

**实施目标**　按①语言与首批、②日志、③Node 分三份可单独撤回的补丁。Application 早于 Intent，区分已确认宿主语言、无快照和预览，首个文字消费者前完成生效，去掉重复提交。首页从真实仓库首发建模加载、真实空、过滤空、错误和内容，空查询立即发，非空保留防抖，排序移至后台。通过同一适配器调整 MainViewModel、AppLogger、NodeRuntime 和 NodeServiceClient 的生成结果。日志用已有串行写队列。Node 两个停服分支按会话串行，排除旧请求误停新实例。

**兼容红线**　保留无快照语言路径、原语言选择权、预览、Gecko、Node、独立 shell、手动顺序及日志轮换。核实 ms/id 的真实翻译覆盖，缺词条列待验证。不得从 Application 猜测 Intent，不把临时空列表当首批。Messenger 发送与服务停止分开，保留端口回收、死亡通知和原 IPC。

**预期量化收益**　有快照首页同步等语言 1→0，初始空查询防抖 300→0 ms（虚拟时间），首发前假空态 0 帧，Main 日志枚举和 GlobalScope 停服各 0 次。

**可写文件**

- `tools/webtoapp/integration.py`
- `tools/webtoapp/test_integration.py`
- `libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt`
- `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt`
- `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt`
- 新增 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/StudioHomeProjection.kt`
- 新增 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/StudioStartupLanguage.kt`
- 新增 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/StudioNodeSession.kt`
- 新增 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/StudioStartupLanguageTest.kt`
- 新增 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/StudioHomeProjectionTest.kt`
- 新增 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/StudioNodeSessionTest.kt`
- 新增 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/StudioLogRotationTest.kt`

**必跑定向测试**

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tools/webtoapp -p test_integration.py
.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*StudioStartupLanguageTest" --tests "*StudioHomeProjectionTest" --tests "*StudioNodeSessionTest" --tests "*StudioLogRotationTest" --tests "*WebToAppContextTest" --tests "*AppStudioPolicyTest" --no-daemon --console=plain
```

**验收标准**　验证查询清空立即返回、非空连输 299 ms 内不发布且最终只发末值、慢首批和失败可见。检查旧日志超额、活跃文件不删、首条不丢。慢启动退出后立即重开，分别模拟有端口、无端口、未绑定和进程死亡，旧 Activity 可回收。

## Wave 2.2

### 2.2A · 跨进程主题包与阅读组合

**高风险**　A05 A06

**实施目标**　先在三进程记录规范根目录是否相同及指纹命中，禁止输出私有路径。只有复现错根才接宿主限定的只读资源入口。阅读按修订、指纹、明暗模式在 IO 预解析，颜色、形状、字体与玻璃消费同一已验证结果。明确 Intent 与广播到达次序和失效策略。

**兼容红线**　保留模块目录隔离、内置包快速路径与宿主唯一写权。不能把整个宿主 Context 交给工具。缺目录时避免恢复写入和 rw 锁。保留双零、同修订换包及只换字体语义，禁止无条件改成严格大于。

**预期量化收益**　目标三工具同包同指纹 3/3 命中，阅读组合内用户包文件读和 JSON 校验 0 次，旧结果覆盖 0 次。

**可写文件**

- `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt`
- `apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt`
- `apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt`
- `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt`
- `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt`
- `apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt`
- `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt`
- `libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt`
- `apps/android/src/test/java/com/kiyori/design/theme/KiyoriThemePackSafetyAndConsumersTest.kt`
- 新增 `apps/android/src/test/java/com/kiyori/design/theme/ToolAppearanceRevisionTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriThemePackSafetyAndConsumersTest" --tests "*KiyoriGlobalAppearanceEngineTest" --tests "*ToolAppearanceRevisionTest" --no-daemon --console=plain
.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderAppearanceAndLocaleSyncTest" --no-daemon --console=plain
```

**验收标准**　覆盖同 ID 替换、删除、损坏、指纹冲突、冷缓存、乱序、旋转及进程回收。组合栈无用户包磁盘读，三工具外观一致，旧包不复活，切换不写其他模块目录。

### 2.2B · 前台服务准入、监控与退出

**高风险**　B01

**实施目标**　以原偏好所有者发布的已确认值驱动服务。按启动来源核实提升类型与初始化前置项。把 HTTP、唤醒、监控首读与空闲复判移出主线程，避免仅判开关时加载完整配置。串行归并职责变化，按 startId 和代际重核退出条件。

**兼容红线**　不新增偏好镜像或假设关闭。同步返回的 START_STICKY 必须有真实依据。保留启动恢复、超时即时退出、通知权限、HTTP 端口合法性与凭据边界。若冷启无法同时满足提升和粘性判定，单独报阻塞，不放宽权限。

**预期量化收益**　提升、监控、状态、空闲与粘性判定五类路径 Main 同步读合计 0 次，过期停服 0 次。

**可写文件**

- `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt`
- `apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt`
- `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/WakeWordPreferences.kt`
- 新增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/AIForegroundAdmissionTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :app:testDebugUnitTest --tests "*AIForegroundAdmissionTest" --tests "*AIForegroundServiceCancellationTest" --no-daemon --console=plain
```

**验收标准**　模拟配置未就绪、慢存储、无效端口、唤醒与 HTTP 四组合、并发启动、重复 Intent、旧任务超时及销毁。核对真实服务类型、提升耗时、通知和重启语义。与主界面并发初始化时单独跟踪锁等待。

### 2.2C · ZIP 布局对照与模板工具兼容

**高风险**　C01 C03

**实施目标**　先交只读布局分析及测试，分别计本地头、extra、数据描述符、间隙、签名和目录，检查重叠、截断及未支持格式。两轮干净输出和增量包保持同源同变体，若确认增量留白，交付侧采用已验证的独立全量输出。模板工具单独按 PT_LOAD 检查。仅在有获准、来源及许可可核的等功能输入时，联动替换二进制、两处 pin 和来源说明。

**兼容红线**　不能把签名块、对齐填充或嵌套 APK 算成可删空间。禁止改签后字节、绕过证书或摘要、删模板或把全量重打包结果当发布实测。工具替换无输入时只交审计和待验项。

**预期量化收益**　原样本复算 23 段、436 条、27,500,562 B。对照目标间隙占比 <0.1%，非承诺节省。模板 16 KiB 不同余段目标 2→0，全部 LOAD 的 p_align ≥ 16384。

**可写文件**

- `tools/android/audit_android.py`
- `ci/test/test_android_audit.py`
- 新增 `tools/android/apk_layout.py`
- 新增 `ci/test/test_apk_layout.py`
- `apps/android/src/main/assets/templates/shared/android-tools/aapt2-arm64-v8a`
- `apps/android/src/main/assets/templates/android/setup_android_env.sh`
- `apps/android/src/main/assets/templates/flutter/android/setup_android_env.sh`
- `apps/android/src/main/assets/templates/android/README.md`
- `apps/android/src/test/java/com/kiyori/feature/chat/webview/WorkspaceTemplateSharedAssetsTest.kt`

**必跑定向测试**

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_apk_layout.py
.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_android_audit.py
.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspaceTemplateSharedAssetsTest" --no-daemon --console=plain
```

**验收标准**　夹具含零间隙、描述符、签名块伪特征、畸形长度与错位 ELF。账目误差 0 B，比较成员名、内容摘要、存储方式、签名证书及构建差异。两种导出路径分别在 4/16 KiB 现场编译、链接最小资源，覆盖升级后再验。

## Wave 3.1

### 3.1A · 壳滑动、负一屏计数与玻璃监听

**中风险**　B06 B07 B08

**实施目标**　在布局或绘制 lambda 内取连续偏移与 alpha，仅将挂载、命中、无障碍阈值留在组合。分别投影下载、书签、历史计数并去重。进程内按订阅共享省电状态，末个订阅离开即注销。

**兼容红线**　保留 RTL、边界触控、离屏 Back、隐私书签与本地历史口径。保留 API、用户开关、降低透明度及省电限制，不能靠取消折射实现收益。

**预期量化收益**　相同阈值区间内由逐像素位移触发的壳级重组目标为 0。下载只变进度时新增计数发布 0 次。每进程 N 个玻璃控件的活跃省电接收器 ≤1，退出为 0。

**可写文件**

- `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt`
- `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt`
- `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt`
- `apps/android/src/test/java/com/kiyori/app/shell/KiyoriShellLayerAndPressableTest.kt`
- 新增 `apps/android/src/test/java/com/kiyori/app/ai/shell/MinusOneCountsTest.kt`
- 新增 `apps/android/src/test/java/com/kiyori/design/theme/LiquidGlassPowerObserverTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriShellLayerAndPressableTest" --tests "*KiyoriHomePagerGesturePolicyTest" --tests "*MinusOneCountsTest" --tests "*LiquidGlassPowerObserverTest" --no-daemon --console=plain
```

**验收标准**　回放同一左右滑轨迹和边缘中断，采集重组、CPU/GPU 帧和误触。千条历史、后台下载、所有玻璃开关与省电广播交叉测试，核对注册与注销配对。

### 3.1B · 聊天绑定与建议面板订阅

**中风险**　B09

**实施目标**　以会话 ID 和可见生命周期为键，复用已有当前会话投影，合并输入区和建议层重复的历史查找及引擎绑定。逐个确认隐藏期仍需的消费者，区分退出动画和真正离场。

**兼容红线**　保留原 ViewModel、历史窗口、稳定行键、正文选区、工具回执、排队和输入法。禁止按 65 个静态调用直接推算 65 次重组。

**预期量化收益**　同会话至少少 1 个重复绑定订阅。彻底隐藏的建议层因新消息额外触发的全表扫描目标为 0。

**可写文件**

- `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt`
- 新增 `apps/android/src/main/java/com/kiyori/feature/chat/screens/ChatInputProjection.kt`
- 新增 `apps/android/src/test/java/com/kiyori/feature/chat/screens/ChatInputProjectionTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :app:testDebugUnitTest --tests "*ChatInputProjectionTest" --no-daemon --console=plain
```

**验收标准**　用可计数 Flow 覆盖 A→B→A、迟到绑定、空 ID、面板开关和离场。长会话逐块输出时比对 CPU、组合次数、光标与滚动锚点，确保无串聊和重复提交。

### 3.1C · 页签过滤与文件操作行身份

**中风险**　B10 B11

**实施目标**　先证明 tabs 的更改会发布可区分快照，再按 profile 和列表缓存过滤结果。即时结果和历史结果各自用任务及条目的已有稳定标识定义 key 和 contentType。

**兼容红线**　保留共享 WebView、sessionId、普通和隐私隔离、双栏租约与 UNKNOWN。缺少稳定身份时保留该项现状并写明证据，禁止使用显示名、位置或修改持久化格式来拼键。

**预期量化收益**　仅进度变化时概览重滤 0 次。两组文件结果中重复键和插入导致的旧项身份变化均为 0。

**可写文件**

- `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserTabOverview.kt`
- `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt`
- `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt`
- 新增 `apps/android/src/test/java/com/kiyori/feature/browser/chrome/TabOverviewProjectionTest.kt`
- 新增 `apps/android/src/test/java/com/kiyori/feature/files/components/ActionResultIdentityTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :app:testDebugUnitTest --tests "*TabOverviewProjectionTest" --tests "*ActionResultIdentityTest" --no-daemon --console=plain
```

**验收标准**　对照同引用、替换、增删、重排与切换隐私模式，验证显示集合精确。构造同名、跨目录、重复操作、部分失败、插入与历史恢复，逐行比对状态归属。

## Wave 3.2

### 3.2A · 进程身份分派和工坊内存回调

**高风险**　A07 A09

**实施目标**　已可靠取得进程名时直接判断 webtoapp 前缀及 Gecko 所有后缀。复核委托是否已有回调，若确有缺口，在对应进程初始化时通过真实 Application 只注册一次内存回调，按原阈值交给已就绪委托。

**兼容红线**　保留非应用 UID 提前返回、旧平台身份来源、tab 前缀和原有子类型。不得因身份未知误入主进程。委托自身 super 调用不能形成递归，不能误清宿主或中断构建和预览。

**预期量化收益**　阅读与生成的两处 ownsProcess 附加 proc 读 2→0。确需转发的每次压力事件到达委托 1 次，重复注册 0 次。

**可写文件**

- `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt`
- 新增 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/ToolProcessRoutingTest.kt`
- 新增 `libraries/webtoapp/src/test/java/com/webtoapp/embedded/StudioMemoryDispatchTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*ToolProcessRoutingTest" --tests "*StudioMemoryDispatchTest" --tests "*WebToAppContextTest" --tests "*StudioNodeSessionTest" --no-daemon --console=plain
```

**验收标准**　对照原后缀表测试主进程、reader、nightmare、工坊、Node、预览、全部 Gecko 后缀、空名和相似名。模拟重复初始化、低内存、不同 trim 等级及委托未就绪，核对缓存清理次数和退出 PSS。

### 3.2B · 宿主语言保存与模型提示词导入

**高风险**　B02 B03

**实施目标**　两个设置入口共用异步保存结果，仅当持久化成功且代际有效时应用语言与重载。文档导入把 MIME 查询、JSON 和未知类型读取、解析移出 UI，关闭流并传递取消，最终确认一次。

**兼容红线**　保留 DataStore 与既有确认镜像的所有权和应用语言接口，不能用延时猜测写入成功。保存失败释放忙状态、显示错误且不清栈。彩色二维码已有 IO 路径不回退。

**预期量化收益**　两入口主线程同步等待 0 次，成功选择至多重载 1 次，失败重载 0 次。两种文档类型的主线程流读取 0 次。

**可写文件**

- `apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt`
- `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt`
- `apps/android/src/main/java/com/kiyori/feature/settings/screens/LanguageSettingsScreen.kt`
- `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriAppearanceCenterPage.kt`
- `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt`
- 新增 `apps/android/src/test/java/com/kiyori/feature/settings/screens/LanguageCommitTest.kt`
- 新增 `apps/android/src/test/java/com/kiyori/feature/settings/screens/PromptImportDispatchTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :app:testDebugUnitTest --tests "*LanguageCommitTest" --tests "*PromptImportDispatchTest" --tests "*KiyoriAppearanceCenterTest" --no-daemon --console=plain
```

**验收标准**　模拟慢写、失败、快速连点、切后台、API 33 前后和系统语言变化。覆盖慢 URI、空 MIME、损坏 JSON、拒绝访问、离页重选，只有最新有效请求可以刷新。

### 3.2C · 阅读书源与二维码流处理

**中风险**　B04

**实施目标**　按页面生命周期在后台读取书源和图片，读取到 EOF 并正确处理短读和关闭。按原图方向和识别需求采样，UI 只消费有效代际的结果。

**兼容红线**　保留书源解析、二维码识别及用户确认语义。不能用 available 推断总长度，不改变共用 URI 接口对其他调用者的合同，不吞取消或截断有效内容。

**预期量化收益**　两路径 UI 线程读流与图像解码各为 0 次。短读夹具内容差异 0 B，每次有效选择最多投递 1 次。

**可写文件**

- `libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt`
- `libraries/reader/app/src/main/java/io/legado/app/utils/UriExtensions.kt`
- `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt`
- 新增 `libraries/reader/app/src/test/java/io/legado/app/utils/ReaderUriShortReadTest.kt`
- 新增 `libraries/reader/app/src/test/java/io/legado/app/ui/qrcode/QrImportLifecycleTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderUriShortReadTest" --tests "*QrImportLifecycleTest" --no-daemon --console=plain
```

**验收标准**　测试 available 为零、逐字节返回、无长度、损坏图、方向标记、超大图、旋转、取消和重选。对照同一组可识别样本，核对识别结果、帧时长、峰值堆及流关闭。

## Wave 3.3

### 3.3A · RealSR 私有依赖符号实验

**高风险**　C02

**实施目标**　仅在隔离 worktree 由原任务对已验源的 libc++_shared.so 和 libomp.so 派生副本试验工具链 strip。构建逻辑在 buildSrc 声明工具及参数输入，app 只接线。先保存符号旁证，再重算派生文件 SHA256SUMS，维持原 gzip 存取约定。

**兼容红线**　不改上游归档、source.properties、授权文件、外层同名库、导出、重定位或程序入口。不得用置零产物交付，禁止关闭校验。默认配置不变，许可或符号闭合不清时不合入。

**预期量化收益**　两项当前压缩载荷 2,773,446 B。初稿置零模拟差 1,942,631 B。建议试验门槛为实包可归因净减至少 1 MiB，动态导出差异 0，现场推理回归 0。

**可写文件**

- `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareRealSrRuntimeTask.kt`
- `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/PrepareRealSrRuntimeTaskTest.kt`
- `apps/android/build.gradle.kts`
- `tools/realsr_runtime/audit_apk.py`
- `ci/test/test_realsr_runtime.py`

**必跑定向测试**

```powershell
.\gradlew.bat :buildSrc:test --tests "*PrepareRealSrRuntimeTaskTest" --no-daemon --console=plain
.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_realsr_runtime.py
.\gradlew.bat :app:testDebugUnitTest --tests "*RealSrModelsTest" --no-daemon --console=plain
```

**验收标准**　在本单通用 Debug 构建后运行 `.\.venv\Scripts\python.exe -B tools/realsr_runtime/audit_apk.py build/android/app/outputs/apk/debug/app-debug.apk`。10 个依赖、3 个程序核对解压摘要、C++ 闭合、16 KiB 对齐、许可证。真机覆盖旧缓存升级、损坏检测、离线推理及回滚后重展开，未通过保持原产物。

### 3.3B · 依赖与 Nightly R8 对照

**高风险**　C04

**实施目标**　复用现有优化开关和 mapping 校验，补 DEX 类、指令与 ZIP 差额对照，列出合并 consumer 规则、usage、seeds、mapping 及关键保留链。对照组和实验组各自留存清单与摘要，再恢复标准 Nightly。依赖图分开记录请求版本、解析版本、引入链和本地 JAR。

**兼容红线**　旧项 20261218-full/APK-04 为暂缓，当前只复评。禁止改默认 minify、资源收缩、keep、依赖版本或共享 Gradle 文件。不要以图标数量推算可删字节。没有保留链证据时只交测量缺口，规则修改另审。

**预期量化收益**　目标 2 种配置 × 5 个依赖族得出 10 份解析结果，50 个样本 DEX 可复算。以 Nightly DEX 压缩载荷净降 >0 B 且所有兼容回归为 0 作为进一步试验条件，默认包预期变化 0 B。

**可写文件**

- `ci/script/check_android_r8.py`
- `ci/test/test_android_r8.py`
- 新增 `ci/script/compare_nightly_dex.py`
- 新增 `ci/test/test_nightly_dex_comparison.py`
- `apps/android/src/test/java/com/kiyori/ui/common/icons/MaterialIconNameResolverTest.kt`

**必跑定向测试**

```powershell
.\gradlew.bat :buildSrc:test --tests "*NightlyOptimizationTest" --no-daemon --console=plain
.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_android_r8.py
.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_nightly_dex_comparison.py
.\gradlew.bat :app:testDebugUnitTest --tests "*MaterialIconNameResolverTest" --no-daemon --console=plain
foreach ($config in 'debugRuntimeClasspath','nightlyRuntimeClasspath') {
  foreach ($dep in 'coil','glide','poi','xmlbeans','material-icons-extended') {
    .\gradlew.bat :app:dependencyInsight --configuration $config --dependency $dep --no-daemon --console=plain
    if ($LASTEXITCODE) { throw "dependencyInsight failed for $dep" }
  }
}
.\gradlew.bat :app:assembleNightly --no-daemon --console=plain
# 单独记录标准包清单及哈希，再构建实验组
.\gradlew.bat :app:assembleNightly "-Pkiyori.nightly.r8=true" --no-daemon --console=plain
.\.venv\Scripts\python.exe -B ci/script/check_android_r8.py --apk build/android/app/outputs/apk/nightly/app-nightly-r8.apk --mapping build/android/app/outputs/mapping/nightly/mapping.txt --apkanalyzer (Get-Command apkanalyzer.bat).Source
# 导出实验摘要，完成两组比对后恢复标准变体
.\gradlew.bat :app:assembleNightly --no-daemon --console=plain
```

**验收标准**　对照 APK 与 mapping ID、正文摘要及标记一一配对。覆盖错包和缺类夹具、Filled/Outlined 长尾和同名图标、镜像、DSL、抽屉、双输入风格、阅读规则、翻译、JNI、QuickJS、Binder 和序列化。对照结果排除 ZIP 间隙差异。

### 3.3C · 重复资源、POI 与图片量化

**低风险**　C05 C06 C07

**实施目标**　新建只读比较器，逐项校验 CRC 并按解压 SHA-256 分组，输出每组目录、方法、原始及载荷大小、最小保留上限。对两份 POI XML 单独模拟 raw DEFLATE 9，图片只在内存或独立实验输出评估无损转换，标明所有调用者及动态引用缺口。

**兼容红线**　不得改全局 noCompress、办公固定输入、OOXML 路径索引、字体、语种、已签 ZIP 或资源 ID。禁止以未命中字面引用为删除依据。历史路径和已有 JPEG 保持原样。

**预期量化收益**　原包目标复算 155 个重复组，其中 74 组跨目录、6,288 项，上限 883,515 B。两份 POI 模拟 1,058,349→51,441 B。两张表情 PNG 共 366,441 B 是输入量。当前单只交证据，产品包变化 0 B。

**可写文件**

- 新增 `tools/android/apk_resource_candidates.py`
- 新增 `ci/test/test_apk_resource_candidates.py`

**必跑定向测试**

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p test_apk_resource_candidates.py
```

**验收标准**　覆盖空文件、同内容不同 method、同名不同内容、多字节路径、嵌套 APK 不重复计费及损坏数据。清单与 C7 逐项匹配。下一阶段若不能精确选中两份 XML 或不能证明解码像素、透明度、色域及表格演示文稿离线读写无回归，保留原件。
