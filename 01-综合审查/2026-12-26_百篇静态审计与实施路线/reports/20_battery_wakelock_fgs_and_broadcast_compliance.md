---
id: "20"
wave: 4
title: "后台功耗、WakeLock/前台服务（Android 14–16）与动态广播合规"
category: "协程、ANR、内存、状态恢复与后台功耗"
scope: ["apps", "libraries", "tools/shower", "tools/webtoapp", "extensions/message_insert"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 3
verification_pending_items: 9
---

# 20 后台功耗、WakeLock/前台服务（Android 14–16）与动态广播合规

## 1. 审计目标、范围、前置基线与扫描方法

**优先处理同一应用内互相消耗的后台配额。** 宿主 TTS 中转、工坊 Agent、APK 构建三项均声明并请求 dataSync，未找到双参数超时收尾。工坊 Agent 在绑定时即申请前台，回合结束仅释放部分资源。即便业务任务很短，空闲服务也可能挤占其他进程的预算。无实测证据证明已经耗尽、崩溃或超标。

导航　[清单](#inventory) · [归因](#causes) · [发现](#findings) · [工单](#tickets) · [兼容](#compat) · [守卫](#checks) · [验收](#verify)

按两仓 `AGENTS.md`、产品 `CONTEXT.md` 的状态所有权和失败可见要求，只读静态核对。`docs/doc-src/contracts/product_shell.md:259–262` 约束通知、工作流、AI 常驻，`docs/doc-src/contracts/performance_monitor.md:36–41` 保护用户记录租约，`docs/doc-src/contracts/legado_md3_reading.md:103–110` 要求阅读媒体冷启可用，`docs/doc-src/contracts/network_proxy.md:53–54`、71 行界定网络与 VPN，`docs/doc-src/contracts/webtoapp_packaging.md:49–50` 界定打包桥。未改产品、未运行项目脚本、构建、Lint、测试或设备命令，未联网。completed 仅指静态交付。

**增量边界。** 报告库 `work/20261226-wave0-perf-apk/plan.md:174–188` 和 `work/20261226-blueprint-e-perf-apk/blueprint.md:11` 的 B01 已处理规划层的 AI 首读、职责准入、退出代际。本轮 `work/full-audit-2026-12-26/reports/03_multiprocess_cold_start_and_init.md:139` 负责合并入口，`work/full-audit-2026-12-26/reports/05_multiprocess_ipc_storage_and_leases.md:115` 负责监控旧命令停服，`work/full-audit-2026-12-26/reports/13_audio_focus_mediasession_haptics_and_motion.md:116` 已指出有声书焦点拒绝早退。这里补足按类型计费、提升结果对后续操作的约束、超时与锁的分别释放、广播发送方和闹钟复活条件，不重复计分上述问题。

<a id="inventory"></a>

## 2. 现状量化画像与热点分布

### 2.1 分母与复核口径

在源码根用 `rg --files --hidden -g '!.git' -g '*.kt' -g '*.java'` 得 8,509 文件，按路径段 `src/main/` 或 `src/compatibility/` 保留 6,017 个物理输入，含原件与模板。另扫全部 28 份 AndroidManifest.xml（含一份隐藏技能参考、上游清单、变体和模板），并以 `rg -a -n` 检索调用、常量、反射字符串和非 JVM 文本。排除测试、注释、函数定义、同名本地包装调用，保留 API 版本分支、Compat 代调与直接调用，按文件/行数统计。测试侧另有两处漫画测试建锁，不作生产证据。以 git grep 复核核心调用、建锁与闹钟词的 Kotlin/Java 命中文件，未见新增文件。字节码、终端 gitlink、依赖合并结果与运行期生成代码未还原。

| 目录 | 文件 | newWakeLock 直接 | startForegroundService | startForeground | 双参数超时覆盖定义 | registerReceiver | unregisterReceiver | AlarmManager 词含导入 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android 主 | 2457 | 2/2 | 9/10 | 7/9 | 2/2 | 9/12 | 6/6 | 0 |
| apps/android 兼容 | 215 | 2/2 | 7/10 | 7/9 | 3/3 | 2/2 | 2/2 | 0 |
| libraries/reader | 2084 | 4/4 | 2/2 | 8/9 | 1/1 | 8/8 | 6/6 | 0 |
| libraries/nightmare | 251 | 1/1 | 2/2 | 3/6 | 0 | 2/2 | 0 | 0 |
| libraries/webtoapp | 880 | 3/3 | 7/9 | 7/16 | 0 | 4/5 | 3/3 | 7/27 |
| apps/codex-runtime、apps/antigravity-runtime | 8+10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tools/shower、其余 | 27+85 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 总计 | 6017 | 12/12 | 27/33 | 32/49 | 6/6 | 25/29 | 17/17 | 7/27 |

排除 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt:66` 的零参私有方法、`libraries/reader/app/src/main/java/io/legado/app/service/WebService.kt:52` 的伴生入口、依赖下载注册包装。提升计入 `apps/android/src/main/java/com/kiyori/runtime/application/ForegroundServiceCompat.kt:29–33` 的两支转发。另有通知或恢复 PendingIntent，不能从 33 行倒推服务数量。Shower 反射另列。

### 2.2 清单与提升配对

按源码输入推导宿主 13+10+3+7=33 个带类型声明，32 个有直接或继承提升实现。14 个含 dataSync，其中 10 个有回调路径，3 个缺失，1 个为未见自提升的磁贴。实际生效类型与时间由设备确认。下表声明行对应各块指定的完整清单路径。D 为 dataSync，S 为 specialUse，P 为 mediaPlayback，M 为 microphone，C 为 mediaProjection，E 为 systemExempted。两参提升取清单类型。标“超时”均指 `onTimeout(startId, fgsType)`。

**宿主。** `apps/android/build.gradle.kts:498–501` 的 com.kiyori target 36。`apps/android/src/main/AndroidManifest.xml:21–26`、42、66–68、74 行具基础、分型、WAKE_LOCK、录音和用户发起任务权限。单独声明 MEDIA_PROCESSING 权限未发现该类型服务。以下行均在该清单。

| 声明与服务 | 入口、提升和收尾证据 | 判断 |
| --- | --- | --- |
| 173–174 PerformanceMonitorService S | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:471–475` 请求，217–221 提升，175–178 拒绝停服 | 保持前台记录和悬浮租约，无新增锁 |
| 191–192 PhotoQuestionFloatingService S+C | `apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt:318–322` 请求，91–98、131–133 按授权阶段追加 C，114–119 失败退出，299–308 清理 | 不预领投屏 |
| 370–372 PlayerFloatingService P | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:366` 请求，125 提升，345 注销 | 保留 PlayerSession |
| 478–480 KiyoriSystemVpnService E | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriSystemVpnService.kt:212` 请求，100–106 捕获 SecurityException，187–198 撤销与清理 | 还需已配置的 VPN 资格，声明本身不保证获准 |
| 504–506 MusicPlaybackService P | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/MusicPlaybackService.kt:218` 请求，93–103 提升或退出，205–209 释放 | 播放与焦点按 13 |
| 556–559 FloatingChatService D | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/FloatingWindowDelegate.kt:151` 请求，`apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:300–313` 提升，574–583 超时走 656–684 onClose，finally 停服 | 量测窗口和 Binder 收尾耗时 |
| 562–565 BrowserDownloadForegroundService D | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/BrowserDownloadRuntime.kt:231–238` 分支，416–425 用户发起 Job，439 旧请求，586 提升，615–619 超时，687–699 开机排除 API 34+ | 清单 568 行 JobService 独立，不能推论 35+ 下载默认消耗 D |
| 600–603 ScreenCaptureService C | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt:34–44` 先普通服务，受拒后另请求前台，80–98 提升 | F20-04 |
| 617–620 AIForegroundService D+M+S | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:722` 请求，`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:990–998` D 或 D+S，1130–1142 D+M，1341–1352 超时移前台并 stopSelf(startId) | F20-03 |
| 635–638 UIDebuggerService S | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerScreen.kt:109` 请求，`apps/android/src/compatibility/java/com/ai/assistance/operit/services/UIDebuggerService.kt:86–93` 提升，109–112 撤销 | 提升处未见局部拒绝处理 |
| 744–746 LocalImageImportService D | `apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt:43–53` 提升，89–90 超时和销毁检查 ownsTransfer | 未检出直接外部类名启动引用，保留兼容能力 |
| 748–750 AnimaModelTransferService D | `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt:281` 请求，`apps/android/src/main/java/com/kiyori/runtime/anima/AnimaModelTransferService.kt:58–65` 提升，109–132 超时与按 startId 退出 | 保留正在转移的所有权 |
| 776–778 KiyoriTtsRelayForegroundService D | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt:35` 请求，63 提升，70 粘性，73–75 销毁 | F20-01 |

同清单其余 10 项为 124 无障碍、489 VPN 磁贴、509 音源、515 播放运行时、521 FFmpeg、568 下载 Job、606 通知监听、725/739 助手两服务、763 系统 TTS。未见直接 FGS 提升，不能给所有绑定组件补 D。独立 target 36 的 `apps/codex-runtime/build.gradle.kts:44–46`、`apps/antigravity-runtime/build.gradle.kts:64–66` 分别对应 `apps/codex-runtime/src/main/AndroidManifest.xml:30–31` 的 CodexRuntimeService、`apps/antigravity-runtime/src/main/AndroidManifest.xml:16–22` 的 AntigravityService 与 AntigravitySessionService，均未见分型或前台调用。`tools/shower/app/build.gradle.kts:12–14` 独立工具 target 36，无服务声明。


**阅读与图片生成。** `libraries/reader/app/src/main/AndroidManifest.xml:114–125` 的阅读服务同属宿主 UID。`libraries/reader/app/src/main/java/io/legado/app/base/BaseService.kt:48–54` 创建时先调用虚方法提升再同步读偏好，70–78 按标志补调，101–105 超时 stopSelf。D 五项继承此处理，正常播放四项不按 D 计。`libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:183–185` 是通用启动包装。

| 阅读清单行和类型 | 实现与路径 |
| --- | --- |
| 114 CacheBookService D | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:387` 请求，`libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:50` 继承，633 提升，190–206 销毁 |
| 115 BookSourceCheckService D | `libraries/reader/app/src/main/java/io/legado/app/service/BookSourceCheckService.kt:28–39` 请求，160 提升，130–134 收尾 |
| 116 ExportBookService D | `libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt:87` 继承，184 提升 |
| 117 WebService D，118 WebTileService D | `libraries/reader/app/src/main/java/io/legado/app/service/WebService.kt:40–54` 继承和请求，218 提升。`libraries/reader/app/src/main/java/io/legado/app/service/WebTileService.kt:23` 继承 TileService，59、68、80 委托前者启停，未见自身提升 |
| 121 TTSReadAloudService、122 HttpReadAloudService P | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:87–124` 选类，273 请求。`libraries/reader/app/src/main/java/io/legado/app/service/TTSReadAloudService.kt:45`、`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:122` 共用 `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:106`、1787–1798 提升 |
| 123 AudioPlayService、124 VideoPlayService P | `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:71`、728 和 `libraries/reader/app/src/main/java/io/legado/app/service/VideoPlayService.kt:27`、101 分别继承、提升 |
| 125 DownloadService D | `libraries/reader/app/src/main/java/io/legado/app/service/DownloadService.kt:35–59` 继承并注册，234 提升 |

`libraries/nightmare/src/main/AndroidManifest.xml:30–44` 三项 S 均有 subtype。OpService 在 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/OpService.kt:92–106` 处理入口，155–157 提升，125 按 startId 停。BackendKeepAliveService 在 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BackendKeepAliveService.kt:109` 请求，55–63 提升并处理空 Intent。ApiService 在 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/api/ApiService.kt:104` 请求，89–91 提升，61–67 粘性与销毁。`libraries/nightmare/upstream/app/src/main/AndroidManifest.xml:184`、198、209 是上游对照，不重复计。原版后端常驻与推理期间的 CPU 锁分开。

**工坊与独立壳。** `libraries/webtoapp/build.gradle.kts:11–18`、35–36 指向生成输入。只读 `tools/webtoapp/integration.py:135`、297–329 可见改 Service 导入、组件进程和导出策略，未见移除顶层 uses-permission。`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:67` 的 WebToAppService 未见超时覆盖。新增 WebToAppBuildService 和 WebToAppAgentService 是桥，不等于上游同业务 FGS。以下两列分别引用 `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:401–519` 与 `libraries/webtoapp/upstream/shell/src/main/AndroidManifest.xml:229–286`。独立壳按 `libraries/webtoapp/shell/build.gradle.kts:45–48`、98、209 起选择源码，模板 target 35，五个重复实现只计一次物理调用。导出后需另读最终包。

| 服务类型 | 工坊行 | 壳行 | 发起与提升位置 |
| --- | ---: | ---: | --- |
| AgentService D | 402–405 | 无 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/AgentViewModel.kt:1705–1711` → `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:89–91`、368–379 |
| ApkBuildService D | 408–411 | 无 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt:153` → 40–56、72–85 |
| WebMediaPlaybackService P | 414–417 | 240–243 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebMediaPlaybackService.kt:211–215`、267 → 61–80、103–115，控制通知另有前台 PendingIntent |
| BackgroundRunService S | 474–477 | 230–233 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/background/BackgroundRunService.kt:68`、199 → 277–286 |
| NotificationPollingService S | 485–488 | 248–251 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt:81`、109、189 → 286–295 |
| NotificationWebSocketService S | 496–499 | 259–262 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt:103`、132、199 → 330–340、393–404，早期和正式通知各一组 |
| FloatingWindowService S | 516–519 | 279–282 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivity.kt:987–992` → `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/floatingwindow/FloatingWindowService.kt:107–113`，229–237 销毁 |

工坊 421、506 行及壳 269、289 行另列 NodeService、NotificationFcmService，无前台提升命中。工坊 52–57 行和壳 81–86 行各自声明对应权限。`apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/tasker/WorkflowTaskerReceiver.kt:77–94` 只见开机重排工作流。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/autostart/BootReceiver.kt:147–160` 与 `libraries/webtoapp/upstream/shell/src/main/java-overrides/com/webtoapp/core/autostart/BootReceiver.kt:113–126` 可启动轮询与 WebSocket，属 S，仍要满足真实用途和有效配置，不能直接套用 D 开机禁令。

### 2.3 WakeLock 与闹钟逐项核对

12 处直接建锁中 7 处传超时，5 处无参。WifiLock、窗口常亮和反射屏幕锁另算。下表的分钟和小时均为源码参数，每次重新申请、系统撤销和进程退出会影响实际持有时间。

| owner 与建锁证据 | 超时、释放与反证 |
| --- | --- |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:322–340` | 10 分钟，236、398 请求，629 销毁释放，窗口级而非一次函数 finally |
| `apps/android/src/main/java/com/kiyori/runtime/anima/AnimaModelTransferService.kt:63–65`、`apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt:46–47` | 各 6 小时，前者 82–125 正常、失败与销毁，后者 53–90 代际、超时与销毁；锁到期不会代替服务退出 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/MusicPlaybackService.kt:62`、128–135、205 | 非计数、无参，按 `apps/android/src/main/java/com/kiyori/runtime/player/MusicSystemProjection.kt:72` 连接、缓冲、播放需要，投影变化或销毁放锁，不能固定截断长曲 |
| `libraries/reader/app/src/main/java/io/legado/app/service/WebService.kt:68–79`、92、133、145 | 默认关闭的非计数 CPU/Wi-Fi 锁，可多次无参申请，销毁释放，不能按申请次数认定引用泄漏 |
| `libraries/reader/app/src/main/java/io/legado/app/service/BookSourceCheckService.kt:60–66`、125–149、201–203 | 无参，finally 与销毁双路径，但通知先于释放，见 F20-08 |
| `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:106–116`、223、248、285、311 与 `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:209–220`、376、732、755 | 配置门控、非计数、无参，暂停和销毁释放，含 Wi-Fi 锁。焦点路径按 F13-02 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/RunWakeLock.kt:16–41` | 1 小时，`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:1255–1263`、2605–2609 两组 begin/end 有 finally，保留原执行器 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:399–410`、436 与 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt:107–134` | Agent 为 20 分钟，180、350 释放，存在跨代风险。构建为 6 小时，54 销毁释放，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt:319–329` finally 归还服务引用 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/WakeLockCompat.kt:30–54` | 缺权限或异常返回空。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/background/BackgroundRunService.kt:30–31`、228–232、318–319、385–409 为 4 小时锁每 3 小时续，销毁撤回；`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt:328–344`、523 为 30 秒，最后一项 finally 释放；`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt:460`、527–528、765 为 15 秒，异步连接提交 finally 即放，不能证明持有到握手完成 |
| `tools/shower/app/src/main/java/com/ai/assistance/shower/DisplayOutputPipeline.java:802–818` | API 33+ 按显示屏反射，SCREEN_BRIGHT_WAKE_LOCK 无参，207 创建，408–424 release 检查 isHeld。取不到时有错误路径，权限、屏幕关闭与异常销毁需独立现场验证 |

**闹钟共 7 个 JVM 文件，6 个调度 owner，10 行 set 系列调用，含版本和拒绝分支。** 工坊上游清单 `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:59–61` 与壳 `libraries/webtoapp/upstream/shell/src/main/AndroidManifest.xml:92–96` 同列 SCHEDULE_EXACT_ALARM 和 USE_EXACT_ALARM，不能由宿主主清单无该词推出最终无权限。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellStartupPermissions.kt:157–161`、202 是声明和权限检查。API 31+ 核对 canScheduleExactAlarms，33+ USE 有适用范围，34 新装多数 target 33+ 的 SCHEDULE 不预授，须按实际权限与豁免判断，不主张把两者同时当作必要条件。

- `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/autostart/AutoStartManager.kt:73–108` 按配置启停。180–237 以 RTC_WAKEUP、固定请求码 0、不可变广播申请，精确、无权限近似及 SecurityException 后近似共三支，244–256 同身份取消。183–187 的防抖早退在重算之前，需验快速编辑。现有近似路径须如实区分，不能承诺准点。
- `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/NativeBridge.kt:1234–1275` 用 tag 与时间计算请求码，精确或近似两支，异常返回 false。1054–1072 取消已发通知，未见取消未来 Alarm 的对应调用。不能推定现有接口承诺撤销未来闹钟。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/backup/DataBackupManager.kt:1577–1587` 另有一次性 Activity RTC_WAKEUP，set 后退出进程，不保证准时拉起。
- 其余四行在 BackgroundRunService 214、NotificationPollingService 203、NotificationWebSocketService 216/218，使用 elapsedRealtime，后者低版本 set 分支在 minSdk 26 不走。两条 60 秒、一条 30 秒的延迟意图均可能受 Doze 和后台启动约束。取消配对与例外见 F20-05。

### 2.4 动态广播台账

29 行中，6 行是空接收器的电量粘性快照，3 行是同一注册按 API 分支重复，余 20 个逻辑注册。按现代分支分为 NOT_EXPORTED 13、EXPORTED 2、系统广播专用旧重载 5。17 处见注销调用，3 处设计为应用进程生命周期。配对统计表示存在语句，未证明所有异常都能走到。

| 生命周期 | 注册 → 注销与发送者 |
| --- | --- |
| 组件与窗口，使用非导出标志 | `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:72–82`；`apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:114–120`；`apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:111–117` 均随组合释放。`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/FloatingWindowDelegate.kt:110–120` → 281，四个内部 action |
| 音频与屏幕 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/MusicPlaybackService.kt:87` → 207、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:114–116` → 345，私有标志接系统事件 |
| 系统旧重载 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelInfo.kt:97–100` 时间电量；`libraries/reader/app/src/main/java/io/legado/app/help/AppFreezeMonitor.kt:33–48` 与 79–81 屏幕开关，关闭记录时拆；`libraries/reader/app/src/main/java/io/legado/app/receiver/NetworkChangedListener.kt:38–63` 仅 API 24 以下用广播，当前宿主走 callback；`libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:597` → 232、`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:1566` → 384 仅 noisy。五处未发现混入私有 action |
| 两项 EXPORTED | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:3336–3348` 有注册位，`libraries/reader/app/src/main/java/io/legado/app/receiver/TimeBatteryReceiver.kt:14–16` 只订阅系统时钟、电量。`libraries/reader/app/src/main/java/io/legado/app/service/DownloadService.kt:40–59` 的下载完成仅触发 queryState，173–190 重查自身任务及成功状态。不能因 EXPORTED 就认定信任了外部结果 |
| 跨 UID 来源待验 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/BluetoothSessionManager.kt:179–192` 经典蓝牙发现，见 F20-07。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/DownloadNotificationManager.kt:85–103` → 521–526，仅活动 ID 唤起进度查询，154 查 DownloadManager。发送方若为特权独立 UID，NOT_EXPORTED 可能漏收，需与现有轮询一并测 |
| 工坊内部 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/BgmMediaNotifier.kt:75–85` → 168，33+ NOT_EXPORTED，低版本旧重载的自定义命令应另验包内约束。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewDocumentActivity.kt:34–38` 关闭文档用 Compat |
| 三处进程常驻 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:206–220` 监听代理变化；`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:219–242` 外观；`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/download/DependencyDownloadNotification.kt:38–55`、79–96 应用单例暂停/恢复。三者无同文件注销，不等价于界面泄漏 |
| 六处空 receiver | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:728`、`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceProbe.kt:316`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardDeviceInfoToolExecutor.kt:66`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BatteryHeat.kt:28`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:759–760`、`libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:386`。另有 `extensions/message_insert/src/shared.ts:731` 与 `extensions/message_insert/dist/shared.js:525` 同源查询，均不要求注销 |


<a id="causes"></a>

## 3. 制度性与根因诊断

**平台适用条件。** 以下是核对代码的规则，未对设备或商店作合规认证。

- API 34、target ≥34 需清单类型、基础权限、匹配分型权限与运行条件齐备。未指定有效类型、请求超出声明、权限或运行资格不满足要分别处理。S 要有真实特殊用途和 subtype，E 还受系统资格约束。API 31 起对 target ≥31 的后台启动限制与服务内提升失败分属两个调用栈。系统认可的用户操作等例外逐次判断。录音的 while-in-use 检查、一次性投屏同意另有条件，普通权限检查或 Activity 非空都不是成功回执。POST_NOTIFICATIONS 被拒不直接取消 FGS 启动资格，仍须提供通知。
- API 35+ 且 target ≥35，后台 D 和 mediaProcessing 在连续 24 小时窗口各有 6 小时预算，按应用同类型共享，不能按服务、进程或多类型组合重复领取。用户将应用带回前台会重置计时。不能把并发墙钟时长简单相加，也不能把 6 小时 WakeLock 当作预算。耗尽后系统调用双参数 onTimeout，服务仅有数秒退出，应尽速 stopSelf，不依赖 onDestroy 才启动收尾。超时未停可能触发 RemoteServiceException；配额耗尽再启动可能被 ForegroundServiceStartNotAllowedException 拒绝。shortService 的约三分钟及 ANR 机制另计，此处无对应声明。
- API 35、target ≥35 不从 BOOT_COMPLETED 新启 D、媒体播放、投屏等受限类型。麦克风另有更早限制。依赖悬浮窗权限作为后台启动例外还需实际可见的悬浮窗。API 36 保持上述条件；Android 16 上从 FGS 发起的常规 JobScheduler、WorkManager 工作也要核对作业配额，适用于各 target。用户发起数据传输作业有独立准入与豁免，不能据此把所有服务改 Job 或把作业配额等同 D 限时。
- 动态广播在 API 34、target ≥34 对非纯系统过滤器要求显式导出选择，仅系统广播有例外。Compat 非导出适合包内事件，特权外部发送者须按 action 和实际 UID 测试。签名权限、受保护系统事件与通知操作 PendingIntent 是不同约束。默认不放宽接收面。

**结构性缺口。** 清单宣告可用能力，服务实例处理提升，业务 owner 执行工作，绑定客户端又持有另一种生命周期。目前缺少贯穿这四步的受理结果和结束条件。成功发出 Intent 后仍可提升失败，绑定解除后 started 服务仍能存活，旧 Job 的 finally 也可能碰到新锁。后台恢复把“用户希望开启”和“本次已被系统允许”混为一个位。与 CONTEXT 的单一状态、异步代际和失败可见不变量有偏差。治理应由原 owner 对齐真实生命周期，避免建立跨进程全局计时或权限副本。

<a id="findings"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F20-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt:53–75` | D 中转缺超时回调，空 Intent 恢复未绑定已确认配置 | 恢复与退出契约 | 中 | 需兼容设计 |
| F20-02 | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:89–110`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt:40–54` | 两项 D 无超时退出，提升被拒仍继续，空闲绑定可持续占用预算 | started 与 bound 生命周期 | 高 | 需兼容设计 |
| F20-03 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1660–1677` | 麦克风提升返回失败后仍可走到识别；两次类型组合不同 | 准入结果丢失 | 高 | 需兼容设计 |
| F20-04 | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:52–70`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt:90–98` | 提升失败只记错，等待超时仍尝试获取投屏 | 以时间代替就绪 | 中 | 需兼容设计 |
| F20-05 | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/background/BackgroundRunService.kt:265–285`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt:280–295`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt:343–354` | 提升被拒仍可能重排唤醒，WebSocket 通知停止与既有闹钟清理不同步 | 重启资格过早提交 | 中 | 需兼容设计 |
| F20-06 | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:173–184`、399–410 行 | 旧回合 finally 无条件释放服务共享锁，可提前结束新任务保护 | 锁无回合身份 | 中 | 需兼容设计 |
| F20-07 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/BluetoothSessionManager.kt:179–192` | 取消发现异常可跳过反注册，非导出接收特权发端待验 | 清理缺隔离 | 低 | 否 |
| F20-08 | P2 | `libraries/reader/app/src/main/java/io/legado/app/service/BookSourceCheckService.kt:125–134` | 无参锁的 finally 先发布通知，通知异常可中断放锁和停服 | 清理次序 | 低 | 否 |
| F20-09 | P2 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:220–242`、`libraries/reader/app/src/main/java/io/legado/app/help/AppFreezeMonitor.kt:34–48` | 注册成功前提交已注册位，失败可能失去后续观察或错误注销 | 状态先于系统确认 | 低 | 否 |

**F20-01。** `apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:100–115` 写入配置或启用意图后调用启动，发端没有就地处理拒绝。服务第 63 行提升也没有失败出口。START_STICKY 在系统重建时可能收到空 Intent，第 60–64 行取默认端口和空配置。`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:63–79` 仅绑定本机，136 行依实际配置决定校验。须保持原有访问控制与用户明确选择；仅能静态确认恢复参数可能不同，不能推断发生过越权。已有 ACTION_STOP 和销毁清理，但不覆盖系统限时的主动退出。

**F20-02。** `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/AgentViewModel.kt:154` 绑定入口先请求前台，1707–1711 被拒仍绑定，2277 清理解绑。服务 89–91 即提升空闲通知，173–184 完成回合未见 stopForeground 或 stopSelf。363–379 只记失败，调用方仍设 running。构建端 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt:142–156` 先增引用再请求，其 48–50、72–85 在提升异常后仍可持锁并粘性返回。正常构建有 finally，无法替代平台超时。已绑定服务 stopSelf 后仍可能活到最后一个解绑，需显式退前台、归还任务租约，不能取消其他用户已提交的正常构建。

**F20-03。** 1114–1142 已查 RECORD_AUDIO、等 Activity、捕获 SecurityException，但 1661 未消费 Boolean，随后 1671–1677 标志置位并尝试 MIC。首次 D 或 D+S、二次 D+M，不再携带 S；HTTP 与常听同时有效时需以当前职责求并集，并核定仅常听、仅外部服务是否真正承担同步。多类型并不消除 D 限时。已有 1341–1352 超时停服，不重复报缺失。不能凭此断言设备实际允许录音。

**F20-04。** 授权后按 30 ms 检查，条件是 ready 或已满 1500 ms。服务第 95 行只有提升成功才设 ready，异常没有同步否决。Activity 第 68–75 行捕获失败并清空，这一反证降低残留风险，但无法使超时具备授权含义。只对本次同意且本代提升确认后取得投屏，拒绝与超时都撤销本代等待，不复用旧结果。

**F20-05。** BackgroundRunService 在提升前置 allowAutoRestart，第 305–319 行在移除任务及销毁安排重启，168–219 有同身份取消、无配置跳过。轮询服务同样在 280–281 提前提交，310–320 重排，158–208 有取消和配置保护。WebSocket 在 385–404 保存配置、标运行后才提升，430–439 可重排；695–722 通知走 ACTION_STOP，只设 shouldReconnect=false 并收尾，区别于 113–118 清配置和取消的 stop(context)。若移除任务时已有闹钟，349–354 可重新读取配置。225–248 有同类 PendingIntent 取消工具。普通非精确唤醒和 getForegroundService 并不保证后台启动获准。拒绝后是否反复投递待测，不能推断每分钟必醒。BackgroundRunService 第 54–57 行通常挡住重复 start，但 289–294 对关闭保活的新命令无反向清理，230–231 的续期也未重验资格。

**F20-06。** 第 95–108 行异步等待旧 Job 退出，109–110 立即开始新回合。400 行发现锁仍持有就复用；旧 finally 对 running 做 sessionId 检查，却直接执行 180 行 releaseWakeLock。同会话新回合也可能共用 sessionId。关联 F20-02，一并改一个服务，保留旧回合中断持久化和新回合执行。

**其余三项。** F20-07 的 finally 先 cancelDiscovery 再 unregister，前者遇权限撤销可抛出，后者 runCatching 保护不到前句。F20-08 的 showFinishedNotification 第 166–190 行含 notify，已有 148–153 销毁补偿、201–203 持有位，仍不宜令清理依赖通知成功。F20-09 的 ReaderDesign 222 行提前写位，235–242 包裹注册后不处理失败；AppFreezeMonitor 47–48 同样先写标志，其异常未同样捕获。两项均为条件性失败，无现场泄漏计数。


<a id="tickets"></a>

## 5. 分阶段打磨与重构方案

下列为未来开发工单，路径即唯一写集。每单保留原业务 owner、自有错误通道和原用户停止语义。新增测试在独立守卫单统一归档。变更失败按单撤回，先停止新受理，等在途任务由原 owner 结算，避免回滚触发重放。

### Phase 1（低风险快赢）

- **A，F20-07。** 仅 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/BluetoothSessionManager.kt`。注册成功后立即进入受保护块，cancelDiscovery 的嵌套 finally 独立注销同一实例，保留原取消异常并区分权限错误。先不扩大接收范围，真机证明确有漏收才评估仅限受保护系统发现动作的独立注册。目标是每次成功注册对应一次注销。回滚只撤本地清理块。
- **B，F20-08、09。** 仅 `libraries/reader/app/src/main/java/io/legado/app/service/BookSourceCheckService.kt`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/AppFreezeMonitor.kt`。将放锁和停服置于通知之外的独立 finally，按该次校验的有效执行窗口限时，长批次只在仍有任务且有进展时续租。两个注册位仅在成功后提交，失败明确记录并允许下一次正常初始化，注销同 Context。回滚按三个本地变更整体撤销，不改配置格式。

### Phase 2（核心治本）

- **C，F20-01。** 仅 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt`、`apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt`。发端、提升端分别返回或发布拒绝；由原偏好 owner 给出同代已确认配置，空 Intent 无法确认时明确停止，不取默认值代替。实现 `finishRelay(startId, reason)`，超时先阻止本代新请求，立即退前台与停服，原服务端幂等关监听；业务耗时收尾不得阻塞退出。用既有引擎状态区别意愿与运行。回滚恢复服务和入口一对，不写新密钥或复制存储。
- **D，F20-03。** 仅 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt`，并入 B01 同一文件的唯一变更，其他首读改造不在本单。按原职责求 `requiredTypes(activeDuties)`，仅合法有效组合才提升。分辨同代已获准、当次拒绝和仍待前台，不在失败时启动新 MIC，也不误停已获准的独立工作。初次提升异常清理 isRunning，保留超时立即退出。回滚恢复原职责计算和服务内调用，不动偏好或启动顺序。
- **E，F20-04。** 仅 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt`。用原服务本次请求的 `Ready / Denied / Expired` 代替全局布尔与超时放行，发端捕获启动拒绝，服务拒绝立即停本代，Activity 销毁移除回调。保留 MediaProjectionHolder 作为授权资源 owner。回滚两端同撤，旧结果不跨代。
- **F，F20-02、05、06。** 工坊补丁登记文件集中提交，禁止多人同时改 `libraries/webtoapp/source-patches.json`。唯一源码写集为 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/AgentViewModel.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/background/BackgroundRunService.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt`。遵循 `tools/webtoapp/integration.py:79–94` 的固定 revision 与审阅哈希，不改上游锁或生成目录。整体回滚源码和对应记录，壳与宿主分别验收。
  - 首先将连接与活跃回合分离。绑定不预占 D，原用户操作尚有效时按需发起服务。`promote(startId): Admission` 只有成功才提交 running、持锁和执行，拒绝明确反馈，不能把绑定视作获准。以每回合唯一代际控制锁，旧回合只归还自己的租约。最后一个活跃任务完成立即撤销前台与 started 状态，绑定可留到原客户端退出。
  - 两服务分别实现双参 onTimeout。按类型终止本次服务资格，禁止新提升，立即移通知、解锁、停服。异步任务沿原中断和构建取消路径结算，不在回调内等网络、写盘或 join。构建引用与实际活跃构建配对，空重建不无条件取锁。同一类型的系统超时不能被旧 startId 忽略，旧任务完成也不能撤掉后来合法取得的新资格。
  - 三服务只在提升确认后开启可恢复位。显式停止、授权拒绝和用户关闭时，先撤资格与同身份闹钟，再拆续期和锁。通知停止与外部停止共用已有清理，收到旧 Intent 时复核有效配置和代际。保留系统确实允许的活动任务恢复，禁止新增精确闹钟、外部拉活或假报运行。

### Phase 3（长尾清债）

- **G，全部发现。** 仅拟新增 `apps/android/src/test/java/com/kiyori/runtime/ForegroundAdmissionContractTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/service/ServiceCleanupContractTest.kt`、`libraries/webtoapp/src/test/java/com/webtoapp/embedded/ForegroundLeaseContractTest.kt`。用第 7 节矩阵固化结果，单独撤回有误的测试，不改产品。合并清单、精确权限用途与独立壳导出按 V20-01/06 出具差异记录，未取得实包前不删除权限、不改分型。F 单与 B01 各自串行，同一文件跨报告只落一份修改。

<a id="compat"></a>

## 6. 兼容性、风险与红线核对表

| 边界 | 保留项和回滚条件 |
| --- | --- |
| 版本与身份 | 原生 Kotlin/Compose 与 Android Rust/JNI，0.1.0 / 1、com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal 原样。`apps/android/src/compatibility/` 仅 D/E 单内部调整，组件名、action、AIDL/JNI、通知身份、路由、native 协议不改 |
| 状态与多进程 | PlayerSession、BrowserDownloadManager、PerformanceMonitor、AI 职责、TTS 偏好及服务端各持原事实。:reader 不依赖 :app，:nightmare 的 MainActivity、HarnessViewModel、原执行器及命名空间不动。:webtoapp:shell 独立，不引宿主，libraries/terminal 仅审父仓边界 |
| 稳定数据与恢复 | 不改数据库、ObjectBox 版本及 UID 备份、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`、历史格式和目录。不以 token 空值、静默重启、换类型或隐式降级掩盖失败。状态重放、正常播放中断、用户主动任务被误杀均阻断交付 |
| 离线及证据 | 保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、local.properties、work 与历史证据。新克隆缺忽略二进制或工具链不算缺陷。根双语 README 不改，若另议须五项说明及双语核对。不动 TODO 历史、许可证、旧 verification_pending |
| 外部边界 | 不扩大广播导出范围，不把系统事件全部私有化，不强求精确闹钟授权，不为保活增加锁。仅记录脱敏类别、计数、时长，不采集令牌、原始通知或用户内容 |

<a id="checks"></a>

## 7. 防退化制度与自动化守卫设计

1. 清单守卫按 applicationId、variant、组件全名联结最终清单与类继承图，跟踪两参、三参、ServiceCompat 与本地包装。对实际提升校验类型非空、请求子集、对应权限和 S 的 subtype。对 D、mediaProcessing 要求可达双参超时及快速退出，磁贴仅委托例外写明调用目标。按物理包隔离独立壳，检测 EXACT 权限增量和开机进入受限类型的调用链。
2. A、C、D、E 单以假系统回执枚举发端拒绝、服务内拒绝、超时、授权撤回、旧回调迟到、已有并行职责。断言拒绝后无新的 MIC、投屏或监听，停服恰一次，旧代清理不改变新状态。检查 onTimeout 不等待 IO、join 或阻塞读。
3. F 单用可控调度依次触发旧回合取消、新回合启动、旧 finally、同会话不同代、最后解绑、超时；观察当前任务数、持锁数与前台资格。锁按代配平，空闲 D 为零。对拒绝→销毁、移任务→通知停止→闹钟到达，断言无新调度与取锁，正常在途任务不被意外取消。
4. A、B 单及其他已有路径用静态规则追踪 newWakeLock 到申请、释放、超时和外层 finally。无参锁须登记生命周期、终止信号和异常出口；禁止仅因存在 release 即放行。广播按 Context、实例、action 集合和注册成功位匹配，空接收器排除，进程常驻注明 owner，纯系统白名单掺入自定义 action 立即失败。测试注入 notify、cancelDiscovery、注册失败，断言释放次数和可再次初始化。

<a id="verify"></a>

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。未来在获准、依赖齐全的开发环境串行执行，设备使用隔离测试数据。命令为入口，验收需配合所列动作。只保存脱敏计数、包哈希、设备 API/target、前后台区间和时间线。若无现场保留原状态。

| 编号 | 状态 | 推荐命令与动作 | 通过判据 |
| --- | --- | --- | --- |
| V20-01 | verification_pending | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后 `apkanalyzer manifest print build/android/app/outputs/apk/debug/app-debug.apk`，对独立壳和导出样本各执行 `apkanalyzer manifest print <apk>` | 逐组件核实 33 项输入及依赖增量、权限来源、真实 target、进程、subtype 和两种精确权限适用范围，单列合并差异 |
| V20-02 | verification_pending | G 落地后 `.\gradlew.bat :app:testDebugUnitTest --tests "*ForegroundAdmissionContractTest" --no-daemon`，API 34/35/36 从可见界面、切后台、撤录音或投屏授权重复，`adb shell dumpsys activity services com.kiyori` | F20-03/04 拒绝后新录音或投屏调用为零，授权成功路径仍可用，旧结果不影响新请求，正常音乐、VPN、悬浮和记录可启停 |
| V20-03 | verification_pending | API 35/36 专用设备先 `adb shell device_config get activity_manager data_sync_fgs_timeout_duration`，获准后 `adb shell device_config put activity_manager data_sync_fgs_timeout_duration 60000`，分进程重叠与串行运行受控 D 后退后台，再 `adb shell dumpsys activity services com.kiyori` | F20-01/02/03 与既有 D 全部及时退出、无超时崩溃、无自动重启规避。分别核验配额耗尽再启和用户回前台重置；缩时仅验证回调。结束立即 put 回原值，原为 null 才 `adb shell device_config delete activity_manager data_sync_fgs_timeout_duration` |
| V20-04 | verification_pending | `adb shell dumpsys activity services com.kiyori`，在隔离构建用假发端拒绝、空 Intent 重建、显式停止及 TTS 原配置切换，核对引擎状态 | F20-01 只按已确认配置恢复，拒绝可见，未确认时无新监听，关闭后无残留，不记录凭据 |
| V20-05 | verification_pending | G 后 `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*ForegroundLeaseContractTest" --no-daemon`，回合交错和并发构建期间 `adb shell dumpsys power` | F20-02/06 旧 finally 不解新锁，最后一项完成解除前台与锁；拒绝不假报，正常长构建和切换窗口不中断 |
| V20-06 | verification_pending | `adb shell dumpsys alarm`、`adb shell dumpsys deviceidle`，宿主和独立壳分别测试精确许可有无、快速编辑、重启、移任务后通知停止、提升拒绝、自然 Doze | F20-05 显式停止后重启项和续期归零，迟到事件不复活，拒绝无循环唤醒。合法活动可持续，近似投递不当精确验收 |
| V20-07 | verification_pending | `adb shell dumpsys activity broadcasts`，API 32/33/34/36 各重复 20 次界面进出、蓝牙扫描取消与权限撤销，另验系统下载、时钟、电量、代理、跨进程外观 | F20-07/09 注册回基线，常驻单例每进程最多一份，允许的真实发送者可达，私有命令保持包内。拒绝或无硬件单列 |
| V20-08 | verification_pending | G 后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ServiceCleanupContractTest" --no-daemon`，故障注入和长任务前后 `adb shell dumpsys batterystats com.kiyori`、`adb shell dumpsys power` | F20-08/09 通知异常、取消、注册异常收尾正确；阅读、音乐、生成、聊天分别记录锁时长和停止后差值。Shower 另按显示屏验证销毁，不能以 UID 统计代替逐锁核验 |
| V20-09 | verification_pending | API 34–36 前后台对照 `adb shell dumpsys jobscheduler com.kiyori` 与 `adb shell dumpsys activity services com.kiyori`，正常重启后复查工作流和浏览器下载 | 用户发起 Job 与普通工作分别归类，核实 Android 16 配额和被拒状态，34+ 下载不误走旧开机服务，开机无新受限类型，记录未复现与无法覆盖的分支 |


### 可核验源码摘录

#### F20-01 · KiyoriTtsRelayForegroundService.onStartCommand

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt:60-63`

```kotlin
        val port = intent?.getIntExtra(EXTRA_PORT, KiyoriTtsRelayConfig.DEFAULT_HTTP_PORT)
            ?: KiyoriTtsRelayConfig.DEFAULT_HTTP_PORT
        val token = intent?.getStringExtra(EXTRA_TOKEN).orEmpty()
        startForeground(NOTIFICATION_ID, buildNotification(port))
```

空 Intent 仍组装默认参数并提升，成功分支第 70 行返回 START_STICKY。应分验恢复时配置确认与 dataSync 超时停服，不能据此推定服务器已接受空参数。

#### F20-02 · AgentService.onStartCommand

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:89-92`

```kotlin
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        promoteToForeground(Strings.agentNotifIdle)
        return START_NOT_STICKY
    }
```

启动请求即提升为空闲通知，返回值只约束重建，不证明绑定期间已退出。按 48-C、W028，上游仅取证，空闲退出和超时仅在许可适配层审查，原件与来源锁无写权。

#### F20-02 · ApkBuildService.onStartCommand

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt:47-50`

```kotlin
        ensureChannel()
        promoteToForeground(buildNotification(Strings.buildServiceRunning(appName)))
        acquireWakeLock()
        return START_STICKY
```

提升调用正常返回即进入持锁路径，须验证内部处理提升异常后不会继续。48-C、W028 撤销 20-F 的直接写集，许可适配须校验唯一锚点、宿主和独立壳，超界仅交失败夹具。

#### F20-03 · AIForegroundService.startWakeListeningLocked

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1660-1665`

```kotlin
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
            tryPromoteToMicrophoneForeground()
        }

        wakeResumeJob?.cancel()
        wakeResumeJob = null
```

第 1114 行声明返回 Boolean，此处未按结果分流，第 1672 行仍有识别入口。验收须观察提升被拒时识别调用为零，兼容服务身份保持不变。

#### F20-04 · ScreenCaptureService.isMediaProjectionForegroundReady

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt:95-98`

```kotlin
            isMediaProjectionForegroundReady = true
        } catch (e: Exception) {
            AppLogger.e(TAG, "Error starting foreground service", e)
        }
```

该异常分支只记录错误，没有向等待方发布本次提升成功。失败应与等待超时分开验。

#### F20-04 · ScreenCaptureActivity 的 getMediaProjection

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:64-67`

```kotlin
                        if (isReady || elapsed >= timeoutMs) {
                            try {
                                MediaProjectionHolder.mediaProjection =
                                    mediaProjectionManager.getMediaProjection(resultCode, data)
```

就绪和超时共用获取入口。仅超时且未就绪时不能消费授权，后续捕获异常不能替代准入检查。

#### F20-05 · BackgroundRunService.allowAutoRestart

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/background/BackgroundRunService.kt:265-269`

```kotlin
        persistConfig(this, appName, notificationTitle, notificationContent, keepCpuAwake)
        cancelRestart(this)
        allowAutoRestart = true

        try {
```

提升前已打开重启资格，第 283–286 行的失败出口未撤销，销毁时第 314–315 行仍可据此调度。上游仅取证，按 48-C、W028 在许可适配层核验失败后不重排，禁止直接写原件或来源锁。

#### F20-05 · NotificationPollingService.onStartCommand

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt:291-295`

```kotlin
            isRunning = true
        } catch (e: Exception) {
            AppLogger.e(TAG, "startForeground 失败", e)
            stopSelf()
            return START_NOT_STICKY
```

与第 280–281 行对读，提升异常后停服不代表撤销重启资格。上游仅取证，48-C、W028 只在许可适配层核验，超界冻结。

#### F20-05 · NotificationWebSocketService 的 ACTION_STOP

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt:343-347`

```kotlin
        if (intent?.action == ACTION_STOP) {
            shouldReconnect.set(false)
            stopSelfGracefully()
            return START_NOT_STICKY
        }
```

停止重连与撤销既有闹钟需分别核验，第 117 行另有显式取消路径。上游仅取证，48-C、W028 只审许可适配，不能绕过来源锁。

#### F20-06 · AgentService 的回合 finally

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:177-180`

```kotlin
                if (currentSessionId == sessionId && _activeTurn.value?.sessionId == sessionId) {
                    _activeTurn.value = _activeTurn.value?.copy(isRunning = false)
                }
                releaseWakeLock()
```

会话判断仅包住运行状态更新，释放不受同一条件约束。上游仅取证，48-C、W028 在许可适配层以迟到旧回合不得释放新回合的锁为判据。

#### F20-06 · AgentService.acquireWakeLock

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:399-401`

```kotlin
    private fun acquireWakeLock() {
        if (wakeLock?.isHeld == true) return
        val pm = getSystemService(POWER_SERVICE) as PowerManager
```

已有锁会直接复用，第 403 行关闭引用计数，需验证共享锁归属。48-C、W028 限许可适配，原件与锁清单只读，超界只交反例。

#### F20-07 · BluetoothSessionManager.scanClassic

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/BluetoothSessionManager.kt:189-192`

```kotlin
            delay(durationMs)
        } finally {
            adapter.cancelDiscovery()
            runCatching { context.unregisterReceiver(receiver) }
```

取消发现先抛异常时，反注册的保护块不会执行。应分别验证清理次数与系统广播能否到达非导出接收器。

#### F20-08 · BookSourceCheckService 的 checkJob

`libraries/reader/app/src/main/java/io/legado/app/service/BookSourceCheckService.kt:130-134`

```kotlin
                        } finally {
                            showFinishedNotification()
                            releaseWakeLock()
                            stopForeground(STOP_FOREGROUND_DETACH)
                            stopSelf()
```

第 125 行无参持锁，结束通知先于放锁和停服。通知抛错时仍须各自完成清理，验证保持在 reader 内。

#### F20-09 · ReaderDesign.registerLiveReceiver

`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:220-223`

```kotlin
    fun registerLiveReceiver(context: Context) {
        if (liveReceiverRegistered) return
        liveReceiverRegistered = true
        val receiver = object : BroadcastReceiver() {
```

第 235–242 行才在 runCatching 中注册，失败后前置标记可能阻挡下次调用。验收区分注册失败后重试与成功后去重。

#### F20-09 · AppFreezeMonitor.init

`libraries/reader/app/src/main/java/io/legado/app/help/AppFreezeMonitor.kt:46-49`

```kotlin
        if (!registeredReceiver) {
            registeredReceiver = true
            context.registerReceiver(screenStatusReceiver, screenStatusReceiver.filter)
        }
```

登记位先于系统调用，第 35–37 行关闭时据它注销。注册未成功时不能错误注销，成功后只注销一次。
