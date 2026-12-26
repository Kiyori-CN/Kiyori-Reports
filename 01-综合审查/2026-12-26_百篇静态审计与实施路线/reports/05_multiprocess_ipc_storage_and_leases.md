---
id: "05"
wave: 1
title: "多进程 IPC 健壮性、跨进程存储竞态与进程死亡恢复"
category: "构建提速、测试深度加速、多进程启动与 IPC 底座"
scope: ["apps/android", "libraries/reader", "libraries/nightmare", "libraries/webtoapp", "tools/webtoapp", "libraries/agent-runtime-contract", "apps/codex-runtime", "apps/antigravity-runtime", "libraries/shower", "tools/shower"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 7
  p2: 4
verification_pending_items: 11
---

# 05 多进程 IPC 健壮性、跨进程存储竞态与进程死亡恢复

**最先处理恢复排他、播放器失联和 FFmpeg 取消。** 静态路径可证同一快照可由两个进程各自进入维护、播放器断开不平衡解绑、取消返回早于可证的原生终态。尚无现场数据证明已经损坏数据库、永久挂起或泄漏。下文的 completed 只覆盖静态审计。

[量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [守卫](#7-防退化制度与自动化守卫设计)

## 1. 审计目标、范围、前置基线与扫描方法

核对同 UID 各进程能否同时改写同一持久化对象、每笔请求和回复是否在发送前控制总量、远端或调用方消失后谁撤销资源、谁有权接收下一笔结果。非目标包括新增功能、更改产品身份、裁剪离线组件、重新计算冷启动与 APK 收益。

读两仓 AGENTS、产品 CONTEXT、报告库入口和下列同日资料。旧批次观察提交 68fc7760，统计与实现均回查本篇 YAML 源码基线。下表路径相对报告库，其余实现路径相对源码库。

| 既有范围 | 原文和施工图 | 本轮增量 |
| --- | --- | --- |
| Wave 0 三个工作区、服务和分派 | `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:65`、`work/20261226-wave0-perf-apk/plan.md:13–16` | 从当前 Manifest 及适配逻辑重建表，另追恢复进程、连接终态和双向负载。旧 AXML 行号不作本轮组件数。 |
| A 首读、外观移交 | `10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:17`、`work/20261226-blueprint-a-subprocesses/blueprint.md:37–47` | 只追同名文件读写、工坊内部多进程与阅读选段，避开外观和启动排期。 |
| E 性能与导出入口 | `10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:52`、`work/20261226-blueprint-e-perf-apk/blueprint.md:51–52` | 保持组件可见性合同，只核对实际恢复调用、数据替换是否排他与服务租约代际。 |

PowerShell 静态读 XML 中 application 直接子节点，按 activity、provider、service、receiver 计数。用 rg 扫全部可见 AndroidManifest.xml、AIDL、所列目录 Kotlin/Java，沿构造、发送、接收、持久化及释放回查。源集按物理目录计，不把适配前后重复相加当编译单元。排除第三方依赖合并结果、生成目录、构建产物、运行时反射和缺失的 terminal 子模块源码。未执行生成器、脚本、测试、构建或设备操作。

## 2. 现状量化画像与热点分布

**进程边界。** 全仓可见 27 份 Manifest 含模板、变体和上游副本。宿主相关 4 份输入按下表拆分，显式及生成规则合计默认进程与 12 个独立后缀。Gecko 动态子进程另计，辅助 APK 不并入同一 UID。此处不声称最终安装清单或同时存活 PID 数。

| 物理输入与定位 | 源组件数 | 候选进程及归属 |
| --- | ---: | --- |
| `apps/android/src/main/AndroidManifest.xml:173`、`apps/android/src/main/AndroidManifest.xml:341`、`apps/android/src/main/AndroidManifest.xml:370`、`apps/android/src/main/AndroidManifest.xml:472`、`apps/android/src/main/AndroidManifest.xml:509–530` | 71 | 默认 65，含性能监控、视频悬浮服务。:repair 2，:crash、:music_script、:player、:ffmpeg 各 1。音乐脚本另有 isolatedProcess。 |
| `libraries/reader/app/src/main/AndroidManifest.xml:19–133` | 29 | :reader 含外部入口、服务、Provider。ReaderHost 桥窗口归宿主。 |
| `libraries/nightmare/src/main/AndroidManifest.xml:17–43` | 5 | :nightmare。Activity、Provider、接收器及两服务。 |
| `libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:260–314`、`libraries/webtoapp/upstream/app/src/main/AndroidManifest.xml:424` | 31 | `tools/webtoapp/integration.py:297–328` 将 24 个默认组件改为 :webtoapp，另加 2 个桥服务。:webtoapp_previewSystemCa、:webtoapp_previewSystemAndUserCa、:webtoapp_previewUserCa 各 2，:webtoapp_nodejs 1。 |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:13–26`、`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:144–158` | 动态 | 前缀与 Gecko 检测、UID 及阅读和生成分派。上游 shell 的 :nodejs 属独立导出模板。RealSR 为外部执行进程，见 `docs/doc-src/contracts/image_processing.md:66`，不套用 ServiceConnection 计数。 |

**量化口径。** 下面每格为「匹配文件数/匹配行数」。K/J 为该目录 rg 可见 kt、java 文件数。依次用 `getSharedPreferences(`，`preferencesDataStore(` 或 MultiProcessDataStoreFactory.create、PreferenceDataStoreFactory.create，Room.databaseBuilder、SQLiteDatabase.open 或 openOrCreateDatabase(，putExtra( 或 putParcelableArrayListExtra(、putStringArrayListExtra(，onServiceDisconnected(，.linkToDeath(。同格多词按行去重，含包装定义和直接调用，不展开扩展函数、间接 Bundle 或反射。零只表示该规则未命中。

| 模块/源目录 | K/J | SP | DataStore | DB | Intent | 断开 | 死亡 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android/src/main | 2457 | 33/52 | 23/23 | 4/5 | 49/115 | 6/6 | 0/0 |
| apps/android/src/compatibility | 215 | 4/4 | 5/5 | 2/3 | 14/43 | 3/4 | 3/3 |
| libraries/reader/app/src/main | 1971 | 13/18 | 2/2 | 2/5 | 30/210 | 0/0 | 0/0 |
| libraries/reader/modules/book/src/main 与 rhino/src/main | 78+35 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| libraries/nightmare/src/main | 16 | 2/4 | 0/0 | 0/0 | 1/1 | 0/0 | 0/0 |
| libraries/nightmare/upstream/app/src/main | 216 | 15/57 | 0/0 | 0/0 | 3/8 | 0/0 | 0/0 |
| libraries/webtoapp/src/main | 32 | 2/2 | 0/0 | 1/4 | 3/5 | 2/4 | 0/0 |
| libraries/webtoapp/upstream/app/src/main | 843 | 30/56 | 5/5 | 2/2 | 37/120 | 2/2 | 0/0 |
| libraries/webtoapp/upstream/app/src/google | 12 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| libraries/webtoapp/upstream/shell/src/main（隔离对照） | 5 | 0/0 | 1/1 | 0/0 | 0/0 | 0/0 | 0/0 |
| libraries/agent-runtime-contract/src/main | 7 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| apps/codex-runtime/src/main | 8 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| apps/antigravity-runtime/src/main | 10 | 0/0 | 0/0 | 0/0 | 0/0 | 1/1 | 2/2 |
| libraries/shower/src/main | 14 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 1/1 |
| tools/shower/app/src/main | 27 | 0/0 | 0/0 | 0/0 | 1/1 | 0/0 | 3/3 |

**存储热点按跨进程写入风险排序。** 普通运行时未证实两个业务进程都调用 user_preferences.edit，也未确认常态下两份单进程 DataStore 同时写同一文件。确认的写入交叠入口是镜像 SP 与维护期整文件替换。SQLite 本身有锁，Room 多实例通知与文件替换互斥是两件事。

| 文件或键 | 读写方、证据和反证 |
| --- | --- |
| databases/app_database、shared_prefs、files 下的 DataStore 及 databases 同名文件 | 主设置 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:1301` 与 :repair 的 `apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt:134` 均执行 restoreFromBackupUri。恢复会替换快照包含的同名对象；独立的 dataDir/datastore 与 files/datastore 要分别追踪。 |
| files/datastore/user_preferences.preferences_pb 的 app_language 与 shared_prefs/kiyori_language_confirmed_mirror.xml 的 app_language | `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:29–30`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:84`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:342–375`。主进程写事实与镜像。:player、:ffmpeg、:repair、:crash 读镜像，未命中时读事实并回写镜像。isolated 音乐、阅读、生成和工坊在此之前返回。 |
| legado_md3_legado.db、files/legado-md3/datastore/settings.preferences_pb | :reader 经 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderContext.kt:19–23`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderContext.kt:40–44`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderContext.kt:79–80` 包装，`libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:130`、`libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:339` 建库，`libraries/reader/app/src/main/java/io/legado/app/data/repository/SettingsRepository.kt:30–42` 做三段迁移。主进程不新建阅读库。 |
| nightmare.device_probe 的 hmx_self_test_bad | :nightmare 的 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/DeviceProbe.kt:173–178`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/DeviceProbe.kt:247`，前缀见 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt:43–44`。无宿主常态同键写证据。 |
| webtoapp.webtoapp.db、host_runtime_prefs 的 webapp_separate_tasks | 工坊与预览共用包装目录 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppContext.kt:23–36`。库名与多实例通知见 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/database/AppDatabase.kt:33`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/database/AppDatabase.kt:1345–1352`。预览跨进程按 ID 查库并观察 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:991–1015`。运行偏好 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/HostRuntimePrefs.kt:27`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/HostRuntimePrefs.kt:204` 走 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/PreviewPreferences.kt:17` 的多进程工厂。适配器 `tools/webtoapp/integration.py:229–238` 移除破坏式降级。 |
| files/crash-reports、cache/ffmpeg-runtime 下的 requestId.log | `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashReportStore.kt:87–91` 单读，更新和写入走 `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashReportStore.kt:214–237` 的 AtomicFile、.store.lock 文件锁，不能推断每个读取都加锁。FFmpeg 子进程写，主进程终态读取、删除，死亡时保留诊断。见 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt:24–34`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt:178–184`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:244–267`。 |
| noBackupFilesDir/performance-monitor/prefs.json 和 records | `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:38–42`、`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:73–90` 主进程持有单写通道。进程消失时 .pending 保留，正常 finish 原子转 .jsonl，列表标 interrupted，见 `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceRecords.kt:125–135`、`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceRecords.kt:155–172`。 |

**交易热点及已有保护。** 全仓 29 份 AIDL，宿主兼容层 16 份、配套合同 13 份，8 个接口（4 个 oneway），21 个 parcelable 声明。以下大小均为源码上限或推演，Binder 事务共享进程缓冲区，常见约 1 MiB 的池不能视作单笔可用额度。UTF-16 字符量、UTF-8 文件量、Parcel 实际大小和共享内存映射分别计量。

| 链路 | 发送、回包、断连与边界 |
| --- | --- |
| Player | `apps/android/src/compatibility/aidl/com/ai/assistance/operit/core/player/runtime/IPlayerRuntime.aidl:8–27` 和 `apps/android/src/compatibility/aidl/com/ai/assistance/operit/core/player/runtime/IPlayerRuntimeCallback.aidl:68–74` 双向 oneway，Surface 传句柄，缩略图传 Bitmap、截图回路径。服务缓存 20 MiB 见 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:1271`，缓存容量不能当作单笔 Binder 大小。 |
| FFmpeg | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeModels.kt:102–138`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeModels.kt:356–360` 在构造时限制命令或参数总量 65,536 字符，最多 1,024 项、单项 16,384、路径 4,096。日志文件上限 4 MiB，传输路径。探测输入、回复与取消另见 F05-03/07。 |
| 配套 APK | `libraries/agent-runtime-contract/src/main/aidl/com/kiyori/engine/ipc/IAgentRuntime.aidl:11–22` 用 FD 交接文件和一次性授权，目录仍是 String。Codex `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:388–410`、`apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:597` 持有一次解绑。Antigravity `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:477–502` 有断开、空绑定和 15 秒等待，`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:393` 监听 turn 的调用方死亡。Shower 旧代理卸载及死亡清缓存见 `libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerBinderRegistry.kt:49–73`。 |
| 工坊、Node | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:81`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:102`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:428–446` 请求与成功响应超过 **48,000 字符** 改用文件，和 `docs/doc-src/contracts/webtoapp_packaging.md:50` 的 48 KB 口径不同。错误消息、进度不自动享受此界限。发送前后失联分别给 IPC_UNAVAILABLE 和 RESULT_UNKNOWN，释放见 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:156–165`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:236–254`。构建桥只送路径及元数据，见 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppBuildBridge.kt:117–146`。预览 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:204–212` 可带整段 JSON，但未找到 startPreview 的直接生产调用，不据此判高危。Node 环境逐项装 Bundle，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:127–142`，实际体积待测。 |
| 音乐、阅读、TTS | `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceIpc.kt:25–30` 脚本 512 KiB、总载荷 1 MiB、每帧 64 KiB，按帧应答。`apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:85–115` 断开/空绑定/失效和 10 秒超时，回收见同文件 47–50。阅读导入 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderImportActivity.kt:31–42` 仅转文本，文件走授权 URI；`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:65`、`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:148` 音频走只读 FD/URI，配置清单仍是 JSON。 |
| 性能和小窗 | 两项服务和 owner 同主进程，进程同时消失时不能等 onDestroy 落盘。性能窗口撤权时保留记录见 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:195–203`。视频窗口 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:152–160`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:339–354` 观察会话、检查当前归属并撤窗。死亡监听应位于连接 :player 的一侧。 |

## 3. 制度性与根因诊断

1. **进程内单例与持久化对象的作用域不一致。** 主进程、恢复进程各有 Kotlin object，接触的包目录却相同。已有日志、回滚、SQLite 完整性和多实例失效通知均不承担跨进程准入。`docs/doc-src/contracts/platform_storage.md:19–22` 已明示真实静默待验。镜像 SP 的读取路径还混入写入职责。
2. **服务身份、业务代际、操作终态分散校验。** Player 事件有序，绑定死信却不捕获原身份。FFmpeg 远端已接受取消、终态送达和临时文件可删是不同事实。性能监控已有服务代际，异步动作仍可能超越所属 startId。与 CONTEXT 的旧服务不得覆盖新状态、结果未知不得重复提交要求存在差距。
3. **负载约束只落在部分字段。** 目录限制条数，FFprobe 限输入文件，阅读在收到 Intent 后才截取，均不能证明实际发送帧有界。缺的门禁是双向序列化预算、失败时调用者可见的终态、旧代事件被拒三者同时成立。现有 `apps/android/src/test/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicyTest.kt:331` 测迟到角色令牌，`apps/android/src/androidTest/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeServiceAndroidTest.kt:232` 测排队取消，两者不能替代绑定乱序和原生活跃期取消。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F05-01` | P1 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:109–121`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:538–546` | 主设置和修复进程可各持局部维护锁，替换同名库时其他 owner 仍可能开着文件。 | 排他范围 | 高 | 需兼容设计 |
| `F05-02` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:109–111`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:650–664` | 非预期失联先清 isBound，未对称解绑。旧死亡通知也可能落到新代。 | 连接身份 | 中 | 需兼容设计 |
| `F05-03` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:220–233`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:265–268` | 超过 2.5 秒未确认停止仍撤销导出目录，可能与在途原生读写交错。 | 取消与释放 | 高 | 需兼容设计 |
| `F05-04` | P1 | `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:24–25`、`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:38–57` | 两个配套服务最多 2,000 项目录列表可形成超大单笔字符串回复。 | 聚合字节预算 | 中 | 需兼容设计 |
| `F05-05` | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:281–304` | 热会话传输或回复错误会重新初始化并再发原操作，存在重复外部请求窗口。 | 结果未知重放 | 中 | 否 |
| `F05-06` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:673–681`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderHost.kt:36` | 转写全文直接交给 chooser，阅读选段也先传后截，长文本可能使交接失败。 | Intent 发端预算 | 低 | 需兼容设计 |
| `F05-07` | P1 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:631–654`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:777–788`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:210–220` | 存活 Binder 的终态发送失败仅记日志，等待者无独立完成证据。普通 RemoteException 也会按进程死亡清整代。 | 终态传输与死亡混淆 | 高 | 需兼容设计 |
| `F05-08` | P2 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:786–811`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:362–375` | 多个普通子进程缺镜像时读取宿主 DataStore 并写同镜像，旧值可能迟到。 | 读路径有写副作用 | 中 | 需兼容设计 |
| `F05-09` | P2 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:191–210`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:96–101` | 重启等待可能消费旧连接已完成的 deferred，接着过早重发启动。 | 重连代际 | 中 | 需兼容设计 |
| `F05-10` | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:142–172`、`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:177–208` | 覆盖层变更排队，调用方立即读取旧状态停服。旧异步停止也可能终止新 startId。 | 命令与状态不同步 | 中 | 否 |
| `F05-11` | P2 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:852–892`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:96–138` | 轨道、章节完整聚合进 onFileLoaded，未见总帧上限，异常媒体可能丢加载回执。 | 负载边界 | 中 | 需兼容设计 |

**F05-01。** `apps/android/src/main/AndroidManifest.xml:527–530` 将 DataRecoveryActivity 放在 :repair。其 ViewModel 与主设置页分别调用同一入口，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:427–432` 的 Mutex 只在各自进程串行。DataMaintenanceCoordinator.withExclusiveMaintenance 用 ReentrantReadWriteLock 和本地租约，当前进程关闭 Room、ObjectBox、题库，随后 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:565–624` 依次替换文件、偏好、数据库并处理 sidecar。若快照包含活动阅读库或工坊库，其他进程的连接不会因本 JVM close 自动关闭。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:463–471` 有候选校验，另有预写日志和未确认提交留档。缺口在替换前的进程间准入，不能由此断言历史恢复损坏。

**F05-02。** `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:319–373` 长期复用连接，BIND_AUTO_CREATE 成功后注册 deathRecipient。正常 disconnect 在 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:379–398` 仅当 isBound 才 unbind。异常 handleDisconnected 只 unlink 并置 false，onServiceDisconnected 与 onBindingDied 均走此路径，系统可能仍持注册。死亡回调 post 后才读取可变 runtimeGeneration，故即使 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:621–636` 拒绝旧业务序号，也挡不住旧死信被赋新代号。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:652–679` 复用同一连接，`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:2797–2856` 正确清 pending/active Surface、截图、seek，发布 DEAD 并退回浏览器。服务端还有 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:855–865` 和 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:1236–1237` 释放远端 wrapper。保留显式恢复，不自动重连，遵守 `docs/doc-src/dev-core/PLAYER_ARCHITECTURE.md:207`。

**F05-03。** `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:709–739` 排队时能直接产生取消终态，已有 session 时 cancel 返回 true 只代表发起撤销。客户端等待超时后仍抛 CancellationException，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:270–272` 删除 pending。导出层 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:96–110`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:191` 在该目录保存进度、暂存输出及叠层，并在 finally 删除。已打开 FD 可能继续有效，后续按路径打开则无保证。与 `docs/doc-src/contracts/toolbox_workbench.md:104` 要求的等待退出存在差距，需核验该请求实际停止，常驻服务无需退出。

**F05-04。** `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:242–269` 收集 name、类型、大小、时间、占用及可写性。若 2,000 项平均 200 个 ASCII 字符，仅名称已约 800,000 字节，六个字段的 JSON 其余部分按每项至少 80 字符再加约 320,000 字节，可能超过常见共享缓冲。`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexRuntimeService.kt:164–173` 与 `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:468–477` 均按 epoch 检查后整串返回。接收端 decode 的数量保护在事务之后，文件 FD 路径不受此结论影响。

**F05-05。** `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:118–128` send 后等帧 15 秒，`apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:167–186` 缺字段、类型或解析失败为 RESPONSE。热复用分支遇 CONNECTION 或 RESPONSE 可进入 fresh 初始化并再调 action。`apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceProtocol.kt:38–47` 先执行网络再发 reply，`apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:323–353` 允许 POST/PUT。若网络已完成而脚本回复丢失，重建会再次运行同一操作。取消会向上抛、普通业务失败不在该分支，重复写仅在有副作用的脚本和相应时序下成立。

**F05-06。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:63`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:181–182` 接受编辑和反复追加，分享只检查非空与空闲。以 55 万个 UTF-16 单元估算，正文约 110 万字节，还未计 chooser 包装。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:624–636` 传选段，`apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:99`、`apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:252` 接收后才取 1,500 字符。选段实际受可选页面约束，后者为低置信度伴随项，P1 主要来自转写。

**F05-07。** 双向死亡通知存在，见 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:358–365`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:163–170`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:221–242`。客户端按代清理、按事件游标接纳见 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:447–481`。但完成时先 CAS 终态、移出 active，再投递 oneway 回复，发送端 emit 失败仅记录，连接存活就未必触发任何死亡通知。连接等待 10 秒不覆盖 pending.terminal.await。另一方向 submit 将所有 RemoteException 都当死亡，包含 TransactionTooLargeException，可能连累同代其他任务。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeMediaInformationParser.kt:73–83`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeMediaInformationParser.kt:177–179` 限 1 MiB 输入 JSON、128 流、字段 4,096 字符，实际投影远小于原始 JSON 的情形很常见。尚无实测证明正常探测超限，风险还包括并发缓冲压力。

**其余可证时序。** F05-08 的 `apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt:116–132` 委托同 owner，镜像命中时不打开事实文件，未命中才跨进程参与刷新。F05-09 的 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:59–88` 只在断开回调时重建 deferred；重启发出后若回调未到，8 秒等待可立即返回，固定 200 ms 不能证实新连接。启动请求按 ID 清理是已有保护，状态请求却共用一个槽，见 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:217–234`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:269–270`。F05-10 的 `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:94–114` 已按 token 防旧销毁，但 controls 忙时 setOverlay 排队、beginRecording 在 IO 中，隐藏窗口读到 recording=false 可先 stopSelf；`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:445–455` 的销毁路径无力复原被误停的新动作。F05-11 的 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeModels.kt:234–235` 原样交接标题，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:996–1003` 回调异常仅记日志。字幕限制 16,384 字符见 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:831`，不覆盖章节总量。

## 5. 分阶段打磨与重构方案

工单按文件独占。相同连接或同一 Application 只由一单持有，按阶段串行提交内部步骤。括号内新增文件为拟议目标，不作为现存证据。先用测试固定当前兼容语义，再按下列切换条件接线。预算初值为工程保护线，需按实测校准。

**Phase 1（低风险快赢）。** 先给高风险恢复、导出和绑定补失败时序测试，阻止新增同类边界。优先交付下列局部改造。

| 工单 | 独占目标 | 修改与验收目标 |
| --- | --- | --- |
| 05-A / F05-04 | `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt`、`apps/android/src/test/java/com/kiyori/integration/ai/engines/SandboxFilesystemEngineTest.kt` | encodeDirListing 增加按转义后 UTF-16 长度累计的内部预算并预留包络，建议 128 KiB。越界返回现有 accepted=false 和明确错误，保留 MAX_DIR_ENTRIES 与原 truncated 语义，拒绝静默少列。两 APK 从同一合同重建。 |
| 05-B / F05-05 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt`、`apps/android/src/test/java/com/kiyori/runtime/player/MusicSourceProtocolTest.kt` | 每次操作记录是否尝试派发 action，派发后 CONNECTION/RESPONSE 返回结果未知，结束旧会话；只有确定未派发才允许既有首次初始化。测试网络已回、reply 断开时请求计数为 1。 |
| 05-C / F05-06 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderHost.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModelTest.kt` | 在各自发端检查完整 Intent，含 chooser 嵌套。转写超预算明确告知沿用原导出入口，保留全文；阅读按既有消费者有效范围处理选段，确保先 trim、保留 1,500 字符及原显示语义，其他字段超预算明确失败。无反向依赖。 |

**Phase 2（核心治本）。** 05-D 先行并独占 Application 接线，05-E 与 05-F 独立。恢复排他未通过前不要放开跨进程替换。与备份专题共用 05-D 的边界，不另建恢复引擎。

| 工单 | 独占目标 | 目标接口、收益与失败处理 |
| --- | --- | --- |
| 05-D / F05-01、08 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt`、`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt`、`apps/android/src/main/java/com/kiyori/data/backup/ProcessMaintenanceLease.kt`（拟新增） | 先将镜像刷新权限收回主 owner，普通子进程只消费经 owner 发布的只读确认投影，缺失时明确记录未就绪并向 owner 请求确认，避免 Application 互等，恢复入口不强启宿主。再给受影响进程在首个存储访问前登记共享文件租约，锁与维护意图置于恢复集合外的 noBackupFilesDir。独占入口先阻止新开，再等本地 owner 关闭及外进程退出或确认静默；普通进程自身仍有未关闭缓存时拒绝原地替换，经既有修复入口处理。绝不在持共享锁时升级，超时明确返回忙。提交后跨进程保留重启/恢复屏障，冷启动校验原 journal 后才清。先盘清 Provider 早于 onCreate 的入口，不能证明全部覆盖则不进入替换。 |
| 05-E / F05-02 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt`、`apps/android/src/androidTest/java/com/kiyori/runtime/player/runtime/PlayerRuntimeServiceAndroidTest.kt` | 每次 connect 建独立 Attempt，持 generation、ServiceConnection、binder、recipient 和注册标志。统一 finish(attempt, cause) 在主线程校验对象身份，先摘除再 unlink、unbindOnce，最后通知 listener。空绑定与死信复用收口。断开后下一次显式打开才建新代。 |
| 05-F / F05-03、07 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt`、`apps/android/src/androidTest/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeServiceAndroidTest.kt` | 首先发送前测完整结果，超限在原回调发有界失败。仅死亡证据可终结整代，其他异常报告单请求未知。再把导出目录释放绑定到 requestId 与 generation，取消时返回内部 Settled 或 AwaitingConfirmation，后者保留租约、禁止发布、让原 owner 继续观察，不把等待超时当作退出。服务端在终态分发失败时保留有界无敏感信息的完成凭据，客户端仅在失联/取消等异常时按同 ID 核对，凭据不可作成功结果重放。若始终无证据则显式待清理，重启确认旧进程无任务后再清。 |

**Phase 3（长尾清债）。** 补足辅助进程、同进程租约和大媒体元数据的极端状态，按下表独立回滚。

| 工单 | 独占目标 | 修改与收益 |
| --- | --- | --- |
| 05-G / F05-09 | `tools/webtoapp/integration.py`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/NodeBindingEpoch.kt`（拟新增） | 通过既有 adapt_source 和 replace_once 定点适配 NodeServiceClient。重启前捕获当前代，等待大于旧代且 Binder 变更的新连接；失败时阻止后续 startServer。并发状态合并在同代单次查询，旧代断开完成所有等待者；补空绑定与绑定失效释放，不改固定上游和独立 shell。 |
| 05-H / F05-10 | `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt`、`apps/android/src/test/java/com/kiyori/runtime/performance/monitor/PerformanceMonitorLifecycleTest.kt` | 由 monitor 在 controls 锁内执行已排队的 applyServiceCommand(token, startId, action)，返回提交后的租约状态。服务按命令顺序串行，收尾检查最新 token 和未决动作，使用 stopSelfResult(startId)。撤窗保留正在启动的记录，保留预览计数和 .pending。 |
| 05-I / F05-11 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt`、`apps/android/src/androidTest/java/com/kiyori/runtime/player/runtime/PlayerTrackPayloadAndroidTest.kt`（拟新增） | onFileLoaded 发送前先廉价累计字段和条目，再测完整 parcel，超过预算用现有有界错误回调，不伪造空轨道。不要修改 mpv、JNI、AIDL 或 Surface 路径。 |

## 6. 兼容性、风险与红线核对表

| 保护项 | 白名单、边界及回滚 |
| --- | --- |
| 身份和持久格式 | 保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、0.1.0 / 1、历史路由、.operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION、ObjectBox 版本和 UID 备份。05-D 不改原库名、SP 键、schema 与快照格式。切换失败先保留锁、journal、回滚副本并停止替换，按原恢复流程确认一致后再退代码，不能降级绕过未决事务。 |
| 状态归属 | 语言事实仍归 UserPreferencesManager。05-D 的投影不接受业务写。主 PlayerSession、PerformanceMonitor、MediaStudioWorkspace、脚本和配套服务各守原边界。05-B/C/H 按单回退业务改动，先结束未决请求和记录，保留未封口证据，不重复外部提交。 |
| IPC、Native | `apps/android/src/compatibility/` 内系统组件身份、Java/JNI 签名、AIDL 描述符、顺序、parcelable 布局和原协议名受保护，仅评审内部实现。05-A 保持旧错误包络；05-E/F/I 切换前排空旧代，已发任务无证据不删文件，退回匹配的宿主/服务实现，不重放任务。 |
| 模块、第三方与离线资源 | :reader 不反向依赖 :app，:nightmare 原 MainActivity、HarnessViewModel、执行器和命名空间不变，:webtoapp:shell 与宿主隔离。05-G 仅回退适配器和配套内部实现，固定上游不动。libraries/terminal 只审父仓引用。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、office-runtime-arm64、local.properties 及 work 历史证据，不把缺失输入报作缺陷。 |
| 文档与验收 | 原生 Kotlin/Compose 与既有 Rust/JNI。无新功能、静默替代、强杀恢复或自动重放。默认不改 README.md / README.en.md，如另案变更先补五项说明和双语核对。不改 docs/TODO/history、许可或既有待验证记录。 |

## 7. 防退化制度与自动化守卫设计

- **存储准入。** 后续静态规则按清单进程、Context 包装、规范化路径和访问类型建立清单，区分偏好键写、整文件替换、SQLite 普通事务。发现跨进程同路径写需有唯一委托、MultiProcessDataStoreFactory 或同一文件锁及维护排他证明；未知动态名只进入人工核查。新增测试在进入维护、已静默、替换中及需重启四阶段尝试并发打开，两个恢复方至多一个可进入替换。
- **事件乱序。** 用 JVM 假连接和可控调度器排列 bind、注册、死亡、disconnect、重开、旧回执、cancel 和迟到 onDestroy。断言成功绑定至多解绑一次、终结后恰好一次，新代状态不变，任何目录删除前有对应请求终态或已证死亡。性能记录分别覆盖 token 不匹配和同 token 不同 startId，禁止旧命令撤销新租约。
- **预算。** JVM 对 UTF-16、JSON 转义、多字节、列表累加做边界测试。设备测试对完整请求、回包、错误、嵌套 Intent 调 writeToParcel/dataSize，记录帧长分位、在途数及失败类别，建议普通控制帧 128 KiB 预警、256 KiB 拦截起评，不能套用到 FD 映射文件大小。单独压测并发 oneway。新增 AIDL String 列表、大 Bundle、Bitmap 回调要求附超限语义和承担预算的测试。
- **基线与隐私。** 预检只阻断新增未说明边界，不按 linkToDeath 命中次数验收。用 `ci/script/check_architecture_boundaries.py:9270–9277` 现有路径清单作接入参照。适配器定位失败必须停止生成。只记匿名代次、事件类别、字节数与计数，不记文本、环境值、URL、凭据、真实文件名或完整请求。现有 JVM 测试仅作回归入口，新增案例通过前不消项。

## 8. 后续实测与 `verification_pending` 清单

V05 与 F05 按尾号一一对应。以下均为建议命令，**本轮未运行**。在另获授权、工具链和离线输入齐备的环境从源码根执行。先补各单所列场景；设备仅用可恢复测试数据，进程消失由测试替身、受控设备生命周期或自然回收观察，不对用户进程执行强杀。记录设备 API、变体、Git SHA、两端代际与失败分布。

| 验证单元 | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| V05-01 | verification_pending | `./gradlew.bat :app:connectedDebugAndroidTest`，补主进程、修复、阅读、工坊并发恢复及 Provider 冷启动测试。 | 竞争者只有一方准入，未静默零替换。中断重启保留原日志并可恢复，校验数据库、WAL 与偏好同代，无旧写回。 |
| V05-02 | verification_pending | `./gradlew.bat :app:connectedDebugAndroidTest`，扩展 PlayerRuntimeServiceAndroidTest，配合 `adb shell dumpsys activity services com.kiyori`，覆盖全屏和小窗、两种死亡通知先后顺序、迟到销毁。 | 至少 20 轮显式重开后旧注册净增 0，DEAD 仅一次，Surface 无双持，旧死信不影响新代，无自动重载。 |
| V05-03 | verification_pending | `./gradlew.bat :app:connectedDebugAndroidTest`，扩展 FFmpegRuntimeServiceAndroidTest，取消分别早于创建和原生停止延后超过 2.5 秒。 | 终态前无删目录或发布，终态后只清本任务一次，迟到回调能结算。 |
| V05-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*SandboxFilesystemEngineTest"`，再用 `./gradlew.bat :app:connectedDebugAndroidTest` 对两个配套 APK 的长短目录测 Parcel。 | 两端同一大小策略，边界内无缺项，越界明确失败，无超大事务、误报空目录或旧 epoch 通过。 |
| V05-05 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MusicSourceProtocolTest" --tests "*MusicSourceIpcTest"`，模拟网络完成后 reply 丢失、分片缺失和取消。 | 外部写调用计数为 1，失联结果可见，旧连接释放，显式新调用可重新绑定。 |
| V05-06 | verification_pending | `./gradlew.bat :app:connectedDebugAndroidTest :reader:connectedDebugAndroidTest`，补全文追加、长选段、emoji 和嵌套 chooser。 | 短内容兼容，预算外无超大事务，全文仍可导出，选段提示与既有消费语义一致。 |
| V05-07 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*FFmpegRuntimeProtocolTest" --tests "*FFmpegRuntimeMediaInformationParserTest"`，另用 `./gradlew.bat :app:connectedDebugAndroidTest` 注入活连接回调失败、真死亡与并发请求。 | 传输错误不清无关请求，真实死亡按代收口，丢回执不无限等待、不再提交，无残留 pending。 |
| V05-08 | verification_pending | `./gradlew.bat :app:connectedDebugAndroidTest`，补镜像缺失、切换语言、四种普通子进程交替冷启动。 | 主 owner 为唯一镜像写者，子进程不打开宿主单进程 DataStore，最终投影与主值一致，无启动环等。 |
| V05-09 | verification_pending | `./gradlew.bat :app:assembleDebug` 后用 `adb shell dumpsys activity services com.kiyori` 观察受控工坊 Node 重建，覆盖断开延迟、空绑定与并发状态查询。 | 仅新 Binder 可满足重启等待，超时不继续启动，旧回复不完成新查询，独立 shell 未改。 |
| V05-10 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*PerformanceMonitorLifecycleTest" --tests "*PerformanceRecordsTest"`，再用 `./gradlew.bat :app:connectedDebugAndroidTest` 检查撤权、慢建档与主进程重建。 | 旧 stop 不撤新服务，预览不断、停录后无多余采样，.pending 如实显示中断，正常记录只封口一次。 |
| V05-11 | verification_pending | `./gradlew.bat :app:connectedDebugAndroidTest`，拟新增 PlayerTrackPayloadAndroidTest，测大章节列表与缩略图并发。 | 正常媒体完整回包，超预算只返回有界可见错误，加载状态可退出，Surface 交接仍按原序。 |

### 可核验源码摘录

#### F05-01 · DataMaintenanceCoordinator.rwLock

`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:113-115`

```kotlin
    private val rwLock = ReentrantReadWriteLock(true)
    private val maintenanceAdmissionLock = Any()
    private val activeSuspendWriteLeases = AtomicInteger(0)
```

读写锁与租约计数均在当前虚拟机。恢复前须另有其他进程已静默的证据，本段不能推断旧快照已损坏。

#### F05-02 · PlayerRuntimeConnection.deathRecipient

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:109-112`

```kotlin
    private val deathRecipient =
        IBinder.DeathRecipient {
            mainHandler.post { handleDisconnected() }
        }
```

死亡通知只把无参处理器投到主线程，排队时未捕获死亡连接的身份。旧回调晚到时应只释放原注册。

#### F05-02 · PlayerRuntimeConnection.handleDisconnected

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:650-654`

```kotlin
    private fun handleDisconnected() {
        val generation = runtimeGeneration
        val expected = disconnectExpected
        serviceBinder?.let { binder ->
            runCatching { binder.unlinkToDeath(deathRecipient, 0) }
```

处理时才取当前代和 Binder。解绑须与绑定成功逐代配对，解除死亡监听不能替代解除服务绑定。

#### F05-03 · FFmpegRuntimeClient · pending.terminal

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:224-227`

```kotlin
                        cancel(runtime, request.requestId)
                        withContext(NonCancellable) {
                            val settled = withTimeoutOrNull(2_500L) { pending.terminal.await() }
                            when (settled) {
```

取消后另等 2.5 秒，超时可得到空值。验收时应区分已停止与仍待确认。

#### F05-03 · MediaExportEngine · sessionDir

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:265-268`

```kotlin
        } finally {
            withContext(NonCancellable) {
                runCatching { sessionDir.deleteRecursively() }
            }
```

调用退出后在不可取消的清理段删除目录。仅当对应原生请求已停止使用该目录时才应释放。

#### F05-04 · SandboxFilesystemContract.encodeDirListing · entries

`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:44-48`

```kotlin
        val arr = JSONArray()
        listing.entries.forEach { e ->
            arr.put(
                JSONObject()
                    .put("name", e.name)
```

第 25 行限制目录项数，循环仍将各项名称写入同一数组。需要核算转义后完整回复的字节数，文件打开的限制不适用于此处。

#### F05-04 · SandboxFilesystemContract.encodeDirListing · root

`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:56-57`

```kotlin
        root.put("entries", arr)
        return root.toString()
```

数组随根对象一次编码成字符串。以两个服务均可接收的完整封装为界，超预算须返回明确错误。

#### F05-05 · MusicSourceClient · MusicSourceFailure.RESPONSE

`apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:283-287`

```kotlin
                    if (failure is MusicSourceException && failure.reason in setOf(MusicSourceFailure.CONNECTION, MusicSourceFailure.RESPONSE)) {
                        invalidate()
                    } else {
                        if (!active.alive) invalidate()
                        throw failure
```

热会话的连接和响应异常使旧会话失效，其他错误仍向上抛。前两种异常本身不能证明操作尚未派发。

#### F05-05 · MusicSourceClient · driveMusicSource

`apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:297-300`

```kotlin
                    val result = driveMusicSource(
                        initial = sendInit(fresh, script),
                        action = action,
                        invoke = { sendAction(fresh, it) },
```

新会话继续接收原 action。验证要在旧请求已生效但回复缺失时计数，首次初始化不算重发。

#### F05-06 · SpeechToTextScreen · Intent.EXTRA_TEXT

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:674-678`

```kotlin
                            enabled = state.text.isNotBlank() && !state.busy,
                            onClick = {
                                context.startActivity(
                                    Intent.createChooser(
                                        Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, state.text),
```

非空且空闲即可把转写全文放入分享操作。须在发端连同 chooser 测量，并在超限时保留原文。

#### F05-06 · ReaderHost · selected_text

`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderHost.kt:34-36`

```kotlin
        chapterTitle?.takeIf { it.isNotBlank() }?.let { putExtra("chapter_title", it) }
        chapterIndex?.let { putExtra("chapter_index", it) }
        selectedText?.takeIf { it.isNotBlank() }?.let { putExtra("selected_text", it) }
```

阅读侧同样在发端放入选段，接收侧截断发生得更晚。该伴随项的实际规模仍受可选择页面约束。

#### F05-07 · FFmpegRuntimeService.emit

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:785-788`

```kotlin
            }
                .onFailure { error ->
                    Log.e(TAG, "Unable to dispatch FFmpeg runtime callback", error)
                }
```

完成分支在第 631–636 行先摘除活动请求，发送异常在此只记日志。需独立核对未收到终态的请求，不能依据 Binder 仍存活判完成。

#### F05-07 · FFmpegRuntimeClient · RemoteException

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:213-216`

```kotlin
                } catch (error: RemoteException) {
                    pending.terminal.complete(FFmpegRuntimeTerminal.ProcessDied)
                    handleRuntimeDisconnected(runtime.runtimeGeneration)
                }
```

普通远端异常也进入进程死亡处理。验收须保留同代其他请求，除非已有整代死亡的独立证据。

#### F05-08 · UserPreferencesManager.getCurrentLanguage

`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:371-375`

```kotlin
        val resolved = runBlocking {
            appLanguage.first()
        }
        cachedLanguageCode = resolved
        runCatching { languageMirrorPrefs.edit().putString("app_language", resolved).apply() }
```

进程内缓存和镜像都未命中时，读取路径会把结果再写回镜像。应验证普通子进程冷启不会覆盖主进程已确认的新值，阅读等早退分支另计。

#### F05-09 · NodeServiceClient.restartEngine

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:203-207`

```kotlin
        val reconnected = withTimeoutOrNull(8_000L) { connectDeferred.await() }
        if (reconnected == null) {
            AppLogger.w(TAG, "restartEngine：等 :nodejs 重新 connect 超时")
        } else {
            AppLogger.i(TAG, "restartEngine：:nodejs 子进程已重建")
```

这里等待当前 deferred，没有在该判断中要求返回新连接。只读上游，适配层须核对重连代次后才能继续。

#### F05-09 · NodeRuntime · restartEngine

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:100-103`

```kotlin
                NodeServiceClient.restartEngine(context)
                NodeServiceClient.startServer(
                    context = context,
                    projectDir = projectDir,
```

首次启动返回 V8 耗尽时，重启调用结束就接续启动。此处不能把超时日志当成重连成功。

#### F05-10 · PerformanceMonitorService · ACTION_HIDE_OVERLAY

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:170-172`

```kotlin
                ACTION_HIDE_OVERLAY -> {
                    monitor.setOverlay(false)
                    if (!monitor.state.value.recording) stopSelf()
```

隐藏后读取 recording 决定停服。若开始录制的命令仍在排队或创建记录，读取时可能尚未发布新状态。

#### F05-10 · PerformanceMonitor.beginRecording

`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:206-209`

```kotlin
        stopSampler()
        val deviceModel = "${initialProfile.brand} ${initialProfile.model}".trim()
        writer = withContext(Dispatchers.IO) { records.create(state.value.config, deviceModel = deviceModel) }
        mutableState.value = state.value.copy(
```

创建记录的 IO 位于状态发布之前。应在命令提交后结合最新 startId 判断能否停服，保留已有 token 检查。

#### F05-11 · PlayerRuntimeService · PlayerRuntimeTrackSnapshot

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:100-105`

```kotlin
                                    audioTracks =
                                        tracks.audioTracks.map { track -> track.toRuntimeTrack() },
                                    subtitleTracks =
                                        tracks.subtitleTracks.map { track -> track.toRuntimeTrack() },
                                    chapters =
                                        tracks.chapters.map { chapter ->
```

音轨、字幕、章节逐项映射进同一快照，按单条标题限制无法推导完整帧上限。

#### F05-11 · PlayerRuntimeService · onFileLoaded

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:133-138`

```kotlin
                                currentCallback.onFileLoaded(
                                    generation,
                                    sequence,
                                    currentLoadCommandId,
                                    snapshot,
                                )
```

加载回调一次携带整个快照。应在发送前验证总负载，不能把过大快照替换成空轨道成功态。
