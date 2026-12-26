# 施工图 E · 全仓运行性能/ANR/重组、APK 安全瘦身与高危崩溃/安全清债

- 基线提交：`Kiyori@main`（`68fc7760d3534b1aef3dce568ac951cba609ddd8`）
- 上游依据：`20261226-wave0-perf-startup-apk`（专题 B/C，与施工图 A 覆盖的专题 A 零重叠）、`20261226-wave0-deadcode-arch-docs`（健壮性统计）及实时源码核验（`proguard-rules.pro`、`AndroidManifest.xml`、`SandboxFileSystemTools.kt` 等）。
- 红线约束：绝不删减或改联网下载离线运行时（Office/Ubuntu/FFmpeg/ONNX/Mihomo）；严守 16 KB ELF 对齐、Schema、AIDL/JNI 签名、`versionName = 0.1.0` / `versionCode = 1`；模拟差额不直接宣称为实际减包收益；真机帧率/功耗/ANR/实包体验均标 `verification_pending`。

## 一、全仓运行性能、ANR 与 Compose 重组施工图（Batch E1，覆盖 B01–B12）

| 编号 | 级别 | 核心热点 | 目标文件 | 改造方案与单测锚点 |
| --- | --- | --- | --- | --- |
| `B01` | major | 服务提升前与状态回调同步等待偏好 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt, apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/WakeWordPreferences.kt` | 先复核当前任务要求的前台类型，使用已确认配置或有序的异步准入，复用现有职责观察，空闲判断绑定 startId 和责任代际，保留恢复门禁。 |
| `B02` | major | 设置点击同步等待持久化，失败仍走重载 | `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt, apps/android/src/main/java/com/kiyori/feature/settings/screens/LanguageSettingsScreen.kt` | 交给现有偏好 owner 异步提交，主线程仅处理确认结果、系统资源和有效代际重载，失败可见并释放 busy。 |
| `B03` | moderate | 文件选择回调在 UI 协程全读 JSON | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt` | 按现有格式契约把类型查询、读取和解析调度到后台，传播取消，确认后才刷新一次。 |
| `B04` | major | 书源文本和二维码图片在结果回调同步处理 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt, libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt` | 在阅读侧按生命周期取消读取，正确处理短读，图像按识别需要采样并核对 EXIF，结果回主线程后才投递。 |
| `B05` | moderate | 语言选择用主线程 commit 后重建 Activity | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt, libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareLocales.kt` | 模块内异步串行提交，成功更新语言后由有效 Activity 重建，保留 nightmare 命名空间和原版语言选择。 |
| `B06` | moderate | 分页连续浮点偏移在壳组合阶段被读取 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | 将位置和 alpha 读取推迟到布局或绘制，仅派生挂载、命中和可访问性阈值。 |
| `B07` | moderate | 仅展示数量却订阅整份下载与历史列表 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt` | 对三个来源分别投影 count 并 distinctUntilChanged，历史直接比较两枚举，按目录和顺序记忆快捷项。 |
| `B08` | moderate | 悬浮控件各自监听省电模式 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt, apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt` | 每进程共享有订阅时才工作的省电观察，保留开关、减少透明、API 和省电约束，测量后才调整采样层。 |
| `B09` | moderate | 输入栏与建议面板重复观察整份聊天状态 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt, apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | 仅共享同会话、同生命周期的绑定和当前记录投影，保留队列与工具状态，先确认隐藏期消费者，再拆分建议内容。 |
| `B10` | minor | 页签概览重新过滤整个 tabs | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBrowserHostState.kt, apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt` | 确认列表不会原地突变后按 tabs 与 profile 缓存投影，保持共享 WebView 和隐私范围。 |
| `B11` | minor | 混合动作结果和历史行使用位置身份 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt, apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt` | 使用原任务稳定身份加原条目标识区分同名，定义结果类型，先证明身份可用，保持 UNKNOWN。 |
| `B12` | moderate | 停止路径有无结构的全局 IO 任务 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt, libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt` | 将停服序列化在原服务所有者内，按会话确认停止，使用保持模块隔离的应用上下文并保留死亡通知清理。 |

## 二、APK 体积安全压降与 16 KB 底层治理施工图（Batch E2，覆盖 C01–C05 + R8 过宽 Keep 审计）

| 编号 | 级别 | 核心问题 | 目标文件 | 改造与配对实验方案 |
| --- | --- | --- | --- | --- |
| `C01` | major | 23 段未索引填充占用 27,500,562 B | `apps/android/build.gradle.kts, tools/android/audit_android.py` | 建立只读布局检查，在独立干净输出目录构建对照，使用原打包及签名链生产交付物。 |
| `C02` | moderate | 两个 gzip 中仍存非装载符号与调试节 | `apps/android/build.gradle.kts, apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt` | 仅在原任务内对受控派生副本试验工具链 strip，生成新输出摘要，核对动态符号、依赖、对齐及授权，保留源锁和符号旁证。 |
| `C03` | major | arm64 aapt2 的两段 LOAD 不满足 16 KB 同余 | `apps/android/build.gradle.kts, apps/android/src/main/assets/templates/android/setup_android_env.sh` | 在模板输入端使用同功能、同接口、来源可审计的对齐产物，补充独立工具检查，保留离线模板。两份脚本的固定摘要及 Android 模板来源记录须与工具一起核准，禁止跳过校验。 |
| `C04` | moderate | Release 关闭代码与资源收缩，宽泛 keep 规则需在 Nightly 对照评估 | `apps/android/build.gradle.kts, apps/android/proguard-rules.pro` | 以 Nightly 双构建导出 usage、mapping、seeds 和 whyareyoukeeping，对动态图标 getter 及外部类型契约做逐项白名单验证，先查 consumer 合并结果。 |
| `C05` | minor | 跨目录同摘要载荷的理论上限不足 1 MB | `apps/android/build.gradle.kts` | 仅选择已核准路径别名的图像做无损实验，维持授权、字体字形与各消费者的路径。 |
| `C06` | moderate | 两份 POI XML 以 STORE 入包，全局 noCompress 含 xml | `apps/android/build.gradle.kts` | 仅在能精确选中两项且确认读取接口支持时做隔离对照，不能按后缀批量修改，不能篡改签后 APK。 |
| `C07` | minor | PNG 与 JPG 载荷有限，先验证最大候选 | `apps/android/build.gradle.kts, apps/android/src/main/AndroidManifest.xml` | 优先无损 WebP 对照，已有 JPEG 禁止二次有损。逐项检查透明、色域、动画、资源 ID 与旧路径，无确定增益保持原件。 |

### 新增关键 R8 发现（实时核验 `apps/android/proguard-rules.pro`）
- **L119–L120 过宽通配 Keep 规则**：`-keep class androidx.compose.material.icons.filled.** { *; }` 与 `-keep class androidx.compose.material.icons.outlined.** { *; }` 会在 Release 开启 R8 时强行保留全部数千枚 Material Extended 图标类。开展 Nightly R8 配对实验时须核查真实反射入口并收窄为精确类清单。

## 三、静态高危崩溃与 Android 安全边界清债施工图（Batch E3）

### 3.1 核心生产主链路 `!!` / `.getOrThrow()` / 空 `catch` Top 热点（实测统计）
- `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt`：**29 处 `!!` + 10 处 `.getOrThrow()`**；
- `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsTools.kt`：**20 处 `!!`**；
- `apps/android/src/main/java/com/kiyori/runtime/engines/dsh/DeepSeekHarnessAdapter.kt`：**7 处 `.getOrThrow()`**；
- `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt`：**6 处 `.getOrThrow()`**；
- `apps/android/src/main/java/com/kiyori/app/ai/shell/ConnectedServicePages.kt`：**5 处 `.getOrThrow()`**；
- `apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt` 与 `OpenAISttProvider.kt`：各有 6 处空 `catch (e: Exception)`（`ROB-02`）；
- 另有 3 处单行空捕获：`WebPRenderer.kt:146`、`StreamingJsonXmlConverter.kt:160`、`AttachmentDelegate.kt:1096`。

### 3.2 `AndroidManifest.xml` 导出组件最小暴露与 Intent 校验清单
- `L323` `com.kiyori.feature.reading.ReaderHostTtsSettingsActivity`：核查是否仅由同包 `:reader` 进程调用；若无外部调用契约，建议收紧为 `android:exported="false"`；
- `L528` `.ui.recovery.DataRecoveryActivity`、`L628` `.integrations.intent.ExternalChatReceiver`、`L684` `.core.tools.agent.ShowerBinderReceiver`：核查 incoming Intent 校验、权限保护与防 Intent 重定向。

## 四、分波次验证矩阵与回滚清单
1. Batch E1（性能/ANR/重组）：每项改造配定向 JVM 单测与微基准（`tools/android/select_targeted_tests.py` 路由）；
2. Batch E2（APK/16KB/R8）：串行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` + `check_android_mode.py --show-gaps --max-gap-bytes 1048576` + `audit_android.py`；
3. Batch E3（健壮性与安全）：定向单测覆盖 `SandboxFileSystemTools`、`DeepSeekHarnessAdapter`、`DeepgramSttProvider`、`OpenAISttProvider` 及 Manifest 导出组件契约测试。
