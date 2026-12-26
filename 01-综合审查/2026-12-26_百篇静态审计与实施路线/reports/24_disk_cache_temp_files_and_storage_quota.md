---
id: "24"
wave: 5
title: "磁盘缓存、临时产物、回收站与存储膨胀治理审计"
category: "数据库、备份容灾、缓存治理与网络底座"
scope: ["apps/android", "apps/web-chat", "apps/codex-runtime", "apps/antigravity-runtime", "libraries", "extensions", "crates", "buildSrc", "ci", "tools"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-e-perf-apk-security"]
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

# 24 磁盘缓存、临时产物、回收站与存储膨胀治理审计

## 1. 审计目标、范围、前置基线与扫描方法

优先阻止清理器误删尚可消费的文件，其次保住失败清理的重试依据，最后控制占用。下文区分目录投影、具体写入、已发布原件和可再生副本。只交付静态审计，不改产品、不新增用户功能、不入库。双 main 基线取自本轮总索引，以本机 `F:\Project` 替代附件 D 盘。`completed` 仅指文稿。未运行项目脚本、构建、测试、Lint、安装、联网或设备命令。

- 已读双方 `AGENTS.md`、产品 `CONTEXT.md`。`docs/doc-src/contracts/platform_storage.md:20–55` 约束恢复、同卷提交、启动清理与回收站。`docs/doc-src/contracts/artifact_storage.md:3–12` 将交付位置交给原偏好及工作区。`docs/doc-src/contracts/media_downloads.md:39`、`docs/doc-src/contracts/media_downloads.md:81–86` 区分续传、播放缓存与离线包。`docs/doc-src/contracts/toolbox_workbench.md:104` 约束取消后的释放。
- 本题无专属前置批次。相邻施工图 `10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:39–72`、`work/20261226-blueprint-e-perf-apk/blueprint.md:5–20` 讨论性能、界面订阅与 APK。这里核对设备运行时落盘，不折算包体或内存收益。`work/full-audit-2026-12-26/reports/05_multiprocess_ipc_storage_and_leases.md:108–112` 及该文第 151–152 行已分配 FFmpeg 取消和终态，24 不再计入，沿用其停止证明。21–23 负责库、凭据及恢复屏障，18–20 的内存、UI 状态和调度不重复计分。
- `settings.gradle.kts:26–60` 对照 Android 模块。全仓以 `rg --files` 可见文件为分母，J 组为 kt/java，X 组为 rs/cpp/h/hpp/cc/c/ts/tsx/js/mjs/go/py/sh 并排除 `*.min.js`，均排除 `**/src/{test*,androidTest*,debug*,benchmark*,jvmTest*}/**`。保留上游镜像、生成 JS 与 TS、工具和 CI 夹具的物理文件数。`apps/android/main`、`apps/android/compatibility` 表示对应 src 子树，表内其余按目录聚合。终端仅 gitlink，独立壳以仓内可见源码为限。缺失的忽略输入、外部 SDK、系统 WebView、脚本运行时展开路径、内嵌 Shell 与动态调用不能依此穷尽。
- 用 `rg -a -n -o --no-heading --path-separator /` 分别取 R 根或路由、S 写入或创建候选、L 删除或清理操作。下列四行依次为 R、J 组 S、X 组 S、L。每次匹配算一次，两次同一行也算两次。含声明、注释、读打开、内存流、缓存变量和路径透传。S 单独命中保留委托与跨文件候选，R 单独命中保留目录入口。L 只统计 R 或 S 命中文件，缺 L 不证明未回收。宿主外的 CI、构建和工具代码独立计数，不加入设备治理。

```text
\b(cacheDir|externalCacheDirs?|getCacheDir|getExternalCacheDirs?|filesDir|getFilesDir|noBackupFilesDir|getNoBackupFilesDir|getExternalFilesDirs?|externalFilesDirs?|codeCacheDir|getCodeCacheDir|getDir|KiyoriPaths|OperitPaths|KiyoriBackupPaths|KiyoriPublicStore|KiyoriExportPreferences|KiyoriArtifactStoragePolicy|ArtifactStorageAccess|MediaStore|ArtifactPathRules|KiyoriPublicLocation|ACTION_CREATE_DOCUMENT|CreateDocument|getExternalStorage(Public)?Directory|DIRECTORY_(DOWNLOADS|PICTURES|MOVIES|DCIM|MUSIC|DOCUMENTS)|createTempFile|createTempDirectory)\b|\.kiyori-recycle-bin|Download/Kiyori
\b(FileOutputStream|FileWriter|createDirectory|createDirectories|createFile|move|moveTo|copyToRecursively|RandomAccessFile|writeText|writeBytes|appendText|appendBytes|outputStream|openOutputStream|openFileOutput|newOutputStream|createTemp(File|Directory)|mkdirs?|createNewFile|renameTo|copyTo|startWrite|setOutputFile|openFileDescriptor|bufferedWriter|appendingSink|sink|FileSink)\s*\(
\b(fopen|fwrite|mkstemp|mkdtemp|ofstream|create_dir_all|write_all|writeFileSync|writeFile|appendFile|createWriteStream|createTempFile|NamedTemporaryFile|TemporaryDirectory|write_text|write_bytes|copyFile|copy_file|saveFile|write_file|mkdirs?|save_file|downloadFile)\s*\(|\b(fs::write|File::create|Tools\.Files\.(write|copy|create|download))\s*\(
\b(delete|deleteIfExists|deleteRecursively|removeNext|prune|trimDiskCache|clearCache|cleanup|unlink|remove_file|remove_dir_all|rmtree|deleteFile|deleteOnExit)\s*\(
```

## 2. 现状量化画像与热点分布

按 R、S 并集形成 1,257 个定位文件，剔除 buildSrc、ci、tools 后保留 984 个候选，逐文件索引在本章末。423 个文件同时命中 R 和 S，不能视为 423 个独立写入者。下表斜线表示文件数和命中次数，交集、并集是文件数。容量均为源码常量或条件推算，没有设备占用读数。

| 目录 | 文件分母 | R 文件/次 | S 文件/次 | 交集 | 并集 | L 文件/次 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android/compatibility | 215 | 26/118 | 23/86 | 18 | 31 | 20/72 |
| apps/android/main | 2559 | 272/932 | 302/1173 | 193 | 381 | 183/634 |
| apps/antigravity-runtime | 10 | 4/26 | 5/10 | 3 | 6 | 4/9 |
| apps/codex-runtime | 8 | 4/13 | 5/15 | 3 | 6 | 3/7 |
| apps/web-chat | 60 | 0/0 | 0/0 | 0 | 0 | 0/0 |
| buildSrc | 23 | 2/2 | 15/55 | 2 | 15 | 10/18 |
| ci | 86 | 5/160 | 52/1315 | 1 | 56 | 11/38 |
| crates | 33 | 0/0 | 2/9 | 0 | 2 | 1/1 |
| extensions | 522 | 13/70 | 115/333 | 7 | 121 | 33/90 |
| libraries/agent-runtime-contract | 7 | 0/0 | 1/3 | 0 | 1 | 1/5 |
| libraries/dragonbones | 114 | 0/0 | 2/2 | 0 | 2 | 0/0 |
| libraries/fbx | 5 | 0/0 | 0/0 | 0 | 0 | 0/0 |
| libraries/llama | 4 | 0/0 | 0/0 | 0 | 0 | 0/0 |
| libraries/mmd | 42 | 0/0 | 0/0 | 0 | 0 | 0/0 |
| libraries/mnn | 14 | 0/0 | 0/0 | 0 | 0 | 0/0 |
| libraries/nightmare/foxlet | 19 | 2/2 | 3/7 | 0 | 5 | 2/8 |
| libraries/nightmare/src | 16 | 5/20 | 4/11 | 4 | 5 | 3/8 |
| libraries/nightmare/upstream | 245 | 33/150 | 60/316 | 24 | 69 | 44/214 |
| libraries/quickjs | 5 | 0/0 | 0/0 | 0 | 0 | 0/0 |
| libraries/reader/app | 1995 | 87/247 | 123/484 | 51 | 159 | 71/249 |
| libraries/reader/modules | 148 | 0/0 | 10/42 | 0 | 10 | 1/1 |
| libraries/scene | 4 | 0/0 | 0/0 | 0 | 0 | 0/0 |
| libraries/shower | 14 | 0/0 | 1/2 | 0 | 1 | 0/0 |
| libraries/webtoapp/src | 32 | 6/23 | 7/27 | 6 | 7 | 4/14 |
| libraries/webtoapp/upstream | 948 | 126/515 | 154/762 | 102 | 178 | 106/376 |
| tools | 510 | 14/51 | 197/703 | 9 | 202 | 22/47 |
| 合计 | 7638 | 599/2329 | 1081/5355 | 423 | 1257 | 519/1791 |

### 热点与目录归属

`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:14` 为 R 54、S 6 的路径中心，`apps/android/src/main/java/com/kiyori/platform/util/LegacyStoragePaths.kt:25` 为 R 43、S 0 的兼容入口。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:242` 为 R 52、S 54，混有 results、workflows、诊断和缓存。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:541` 与 `apps/android/src/main/java/com/kiyori/platform/util/DocumentConversionUtil.kt:315` 均命中 S 32 次。前者涉及活动快照，后者包含转换暂存。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/backup/DataBackupManager.kt:227` 的 R 35、S 19 含项目备份。排序只用于复核，按命中次数删目录会命中原件。

C 代表 cacheDir，E 代表 externalCacheDir，F 代表 filesDir，N 代表 noBackupFilesDir，P 代表共享卷 Download/Kiyori。下表“未见”仅限列出的写入与回收链。对只含目录路由、下游身份不明的候选默认保护，未列入自动删除范围。

| 位置或目录族 | 路由与实际消费者 | 现有界限、取消、死亡与受保护对象 |
| --- | --- | --- |
| C、E 根及 WebView | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:165–172`、`apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:381–382` 的 cacheRoots 与 clear | 手动清理缓存默认勾选。排除 Kiyori 和 WebView 两个顶层名，后者另调 Chromium clearCache(true)。五分钟文件年龄规则影响其他子树，未核实多进程 profile 实际覆盖。Cookie、密码、历史各自独立。 |
| P/cleanOnExit、C/Kiyori/cleanOnExit | `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:130–131`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:156–157`；`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:186`、`apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:58`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt:642`、`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:394–396` | 下次启动异步清，非逐次退出。未见总字节或代际隔离。保留共享根 .nomedia，目录枚举与删除失败上报。 |
| C/external_http_uploads → F/webchat_turn_attachments | `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1181–1203`、`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1281–1283`，WebChatUploadQuotaStore | 单文件 25 MiB，请求 26 MiB。暂存 64 项、128 MiB、30 分钟，消费者租约 2 小时。未接收批次可撤销，已晋升副本按聊天引用保护。进程死亡重新对账和手动清理分别见 F24-02、01。 |
| C/media-studio，P/MediaStudio 或显式目标父目录 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:64–99`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:227–267` 写 export-、进度、staged 与同目录隐藏 .part；`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt:137–157`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt:406–451`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt:541–542` 写 wf-、cover-、stt- | 正常退出有删除，失败及死亡未见全量对账或合并预算。若同卷暂存成片大小为 B，复制完成前后两份可接近 2B，未含蒙版、素材及音频。F/Kiyori/media-studio/projects、media 和已导出成品永不作 GC。 |
| C/speech-task-*、speech-recording-*、speech-audio-*、speech-*.wav、openai_stt_* | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:81–87`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:139–147`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordedSpeechProvider.kt:58–94`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordedSpeechProvider.kt:128–143`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:171–172` | 录音路径 `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechAudioInput.kt:82–90` 检查 25 MiB PCM。`apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechPcmAudio.kt:14–16`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechPcmAudio.kt:48–55` 的 32,000 B/s 对应最多约 819 秒，转换时 PCM 和 WAV 可并存。finally 或停止时处理，骤停不能保证执行。 |
| C/tts-task-*、tts-result-* 及语音中继 | `apps/android/src/main/java/com/kiyori/ui/speech/TtsWorkbenchViewModel.kt:76–108`、`apps/android/src/main/java/com/kiyori/ui/speech/TtsWorkbenchViewModel.kt:146–174` | 工作台组合音频 256 MiB 检查，任务目录 finally、结果随替换或销毁删除。导出中的文件保留。中继与其他供应商独立，未见共享死亡回收凭据。 |
| C/image-processing、image-editor、image-processing-share；F/Kiyori/image-editor | `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:27–34`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:259`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:2199–2217`、`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageFiles.kt:661–666` | 分享副本在初始化时按默认 24 小时清，独立于根清理五分钟。会话目录释放见 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:2795`。草稿、资产、预设、外部授权接收中的结果保护。 |
| 目标目录 .kiyori-*.part、.part.N、HLS 暂存、C/browser-hls-merge、music-download-*、dash-download-* | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:514–534`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:1449–1466`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:1904–1906`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2404–2415`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:3791–3795` | HTTP 暂停或重启可续，旧格式沿用 tempPath。失败留原片，合并 finally 清处理目录。段数上限不约束总字节。HLS 已发布离线包、SAF 成品、系统下载单独保护，失败退出详 F24-03。 |
| C/player-local-hls、缩略片、着色器与 N 播放会话 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerMediaResolver.kt:70`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:316–317`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:1184–1270`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeProtocolPolicy.kt:803–806` | 完整缓存准入单文件 20 GiB、4 小时，最小余量常量 1 GiB，硬底线 512 MiB，运行时检查见 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:1385–1390`。仅 :player 处理自己的会话，不套给离线下载。 |
| C/ffmpeg-runtime、ffmpeg-runtime-probes | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt:24–56`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt:90–115`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt:178–187` | 请求 ID 区隔日志和探测。日志单个 4 MiB，轮转默认 32 个、32 MiB、48 小时，有 protectedLogPaths。探测另有文件名约束。不能把日志的约束外推给渲染中间件。 |
| F/image_cache、image_pool、media_pool、skill_repo_zip_pool | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:559–566`、`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:644–645`、`apps/android/src/main/java/com/kiyori/platform/util/ImagePoolManager.kt:117–118`、`apps/android/src/main/java/com/kiyori/platform/util/ImagePoolManager.kt:924–951`、`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:230–241`、`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:507–545`、`apps/android/src/main/java/com/kiyori/platform/util/SkillRepoZipPoolManager.kt:12–63` | Coil 50 MiB。图池默认 256 条、256 MiB，剩一条时不再裁。媒体池默认 12 条，32 MiB 是内存限额，持久 .meta 与 .b64 分写。ZIP 默认 6 项，.download 与完成 ZIP 分离。按元数据裁剪不能证明无断写残片，历史消息引用优先。 |
| F/logs/kiyori.log、P 下 packageLogsPath、C/kiyori_log_*.snapshot | `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:456–539`、`apps/android/src/main/java/com/kiyori/platform/logging/KiyoriPackageLogFiles.kt:9–44`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatExportHelper.kt:289–345` | 主日志追加及冷启动重置见 F24-05。扩展受管日志 2 MiB × 5，校验文件名和链接。导出快照另有删除，死亡时需区分用户已导出文件和内部副本。 |
| F/crash-reports、N/performance-monitor、N/nightmare/generation-logs | `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashReportStore.kt:21–25`、`apps/android/src/main/java/com/kiyori/platform/util/crash/CrashReportStore.kt:158–176`、`apps/android/src/main/java/com/kiyori/platform/util/crash/CrashReportStore.kt:209–245`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportViewModel.kt:96–112`、`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceRecords.kt:414–455`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleRecords.kt:79` | 崩溃 JSON 有锁、AtomicFile 和 5 条保留参数。解析失败项不进入正常裁剪序列，不据此推导目录硬上限。导出走文本或日志，不假设每次崩溃都有 ZIP。性能每记录 3,600 样本，待封口、未解决和生成中证据交原 owner。 |
| F/Kiyori/photo-conversations、question-bank、conversation-audit、backup-staging；C/question-bank | `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:15–24`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:39–41`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:197–222`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:459–479` | 聊天照片、题库及向量、审计原文、备份事务、私有诊断与模型分类保护。暂存也须经事务完成或恢复确认，无通用 TTL。 |
| N/Kiyori/toolpkg、F/Kiyori/toolpkg-runtime、C/Kiyori/toolpkg 与 toolpkg-build | `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:330–452`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:724`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:838` | 包私有代际、迁移证据、活跃指针和运行时保留。旧解析缓存定向处理，构建事务由包管理器结算，不能按目录修改时间删除。 |
| N/legado-reader-documents；F、C、E、N 下 legado-md3 | `apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt:104–139`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderContext.kt:19–22`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderContext.kt:63–79`、`libraries/reader/app/src/main/java/io/legado/app/utils/LogUtils.kt:63–74`、`libraries/reader/app/src/main/java/io/legado/app/help/CrashHandler.kt:187–196` | 阅读源和 .name 通过 .pending 替换，死亡遗留须查文档引用。E/logs 和 E/crash 各有 7 天清理路径，宿主手动清理可能更早进入。ACache 详 F24-04，正文、书源与账号保护。 |
| C/webtoapp-handoff、webtoapp 命名空间、F 中 html_projects 和 built_apks | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppBuildBridge.kt:36–59`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppBuildBridge.kt:172`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppBuildBridge.kt:245`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppContext.kt:23–28`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppBuildSessionManager.kt:364–377` | 交接源与图标按 UUID，客户端有条件清、服务端退出清。两端骤停需重查任务。上游 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/adblock/AdBlockFilterCache.kt:19–48` 的 URL 读缓存有 24 小时新鲜度，不能推出落盘总量或宿主启用情况。项目、构建结果、签名和 shell 模板隔离。 |
| nightmare 命名空间及历史 F/Kiyori 模型 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt:32–44`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:839–864`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:2966`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CrashReport.kt:88–101`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:160–179` | diagnose_picture 有按操作重建路径。results、workflows、in-flight.txt、模型、运行时和旧作品库按原 owner 保护，禁止跨命名空间 TTL。 |
| N 下 accounts、connected_services、engine_links、网络、历史与本机密文 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorKeyVault.kt:22`、`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:516`，其余逐文件见附表 noBackupFilesDir | 设备身份、凭据、代理配置及探测、密文音乐库、文件管理历史、应用外观镜像、维护锁、原文错误副本全部默认保留，无通用到期。不能把 noBackup 当可丢弃。 |
| 配套 APK 私有分区与 tmp | `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexSandboxStorage.kt:42–72`、`apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexSandboxStorage.kt:176–177`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySandboxStorage.kt:87–103`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySandboxStorage.kt:184–185`、`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt:26–29`、`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt:479` | 共享契约默认临时 24 小时、受管工作区 7 天，按 bucket 与 inUse 筛选；导出单件 32 MiB。时限不能推广到用户普通工作区。宿主不遍历配套 APK。 |
| P/exports、Pictures、P/workspace、P/browser/downloads、外部专属下载、SAF、AI 指定根 | `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriExportPreferences.kt:11–16`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriExportPreferences.kt:41–52`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPublicStore.kt:55–110`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPublicStore.kt:120–165`、`apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:232–288` | MediaStore 与旧直写均有失败撤销路径。失败不等于授权删除现存文件。配置根可换，用户工作区、操作显式目标、P/plugins、mcp_plugins、bridge、workflow、models、websession、skills、ToolPkg 公开目录及 P/backup 均无自动清理授权。 |
| 共享卷 /.kiyori-recycle-bin/应用 ID、F/file-recycle-bin、旧外部专属 file-recycle-bin | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:13–41`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:57–112`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:143–174` | recycle 在 UUID 目录同步 record.properties 后同卷移动 payload，list 保留异常记录。restore 与 delete 复核身份。共享站仅手动清理，旧专属根仍需读取；异常记录、缺元数据、孤立 payload 均保留。回收移动不释放同卷空间，不设置自动 TTL 或按容量淘汰。 |

### 逐文件写入候选与路径索引

按完整源文件路径排序。首列以最早 R 或 S 命中行为锚，后三列为原符号及全部命中行号，重复行号对应多次命中。— 表示本文件未命中该组，消费者可能在别处。可由目录路由回查同名委托。该表是检索边界内的全集，只有上表与下文追到具体语义的路径可用于决策。未核实映射的记录一律不删。

<details>
<summary>展开 984 份源码文件的 R、S、L 命中明细</summary>

| 文件与首行 | R 根或路由 | S 写入候选 | L 清理候选 |
| --- | --- | --- | --- |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:25` | `OperitPaths` 25,531 | `FileOutputStream` 563、`mkdirs` 558 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/voice/OpenAIVoiceProvider.kt:191` | `cacheDir` 191 | `copyTo` 194、`FileOutputStream` 193 | `delete` 286,313 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/config/SystemPromptConfig.kt:6` | `filesDir` 446、`getExternalStorageDirectory` 445、`KiyoriArtifactStoragePolicy` 6,322 | — | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:247` | `cacheDir` 247,253,258,258,500,515 | — | `delete` 504,519 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt:24` | `cacheDir` 24,25,27,28,30,34,37,41,44,45,66,67,78,79,91,103,109 | — | `delete` 56,61,122,146 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:88` | `cacheDir` 88,92,317,797,800,800,803,807,823,827 | `createNewFile` 808、`FileOutputStream` 812,898、`mkdirs` 804,824 | `delete` 341,476,816,864 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:272` | — | `move` 272 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:252` | `cacheDir` 316,317,745,1224,1230、`createTempFile` 751、`filesDir` 252、`noBackupFilesDir` 1184,1255,1270 | `createTempFile` 751、`mkdirs` 746,1078,1259 | `delete` 774,1098、`deleteRecursively` 1202,1235,1294 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerMediaResolver.kt:70` | `cacheDir` 70,92 | `openFileDescriptor` 75 | `delete` 104 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/BrowserCredentialVault.kt:84` | `noBackupFilesDir` 84,672 | `mkdirs` 279、`startWrite` 285 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/BrowserDownloadInstallSupport.kt:129` | `cacheDir` 129,183 | `copyTo` 163、`FileOutputStream` 162、`mkdirs` 184、`renameTo` 172 | `delete` 99,134,153,169,177 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/userscript/storage/UserscriptJsonStore.kt:9` | `KiyoriPaths` 9,76,79 | `mkdirs` 421,502,505,532 | `delete` 177,319,322,366,437,472,694、`deleteRecursively` 431,458,466,500,501,530,531,595,650,688,693,703 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/javascript/ScriptExecutionReceiver.kt:7` | `OperitPaths` 7,304 | `mkdirs` 306 | `delete` 426 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgArtifactStore.kt:4` | `KiyoriPaths` 4,44,83,141,169,176,184,195,212,217 | `copyTo` 59、`FileOutputStream` 58、`renameTo` 68 | `delete` 75,204,268 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgParser.kt:1887` | — | `mkdirs` 1887,1943、`outputStream` 1893,1948 | `delete` 1902,1956 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:20` | `cacheDir` 190,433,435、`createTempFile` 433、`externalFilesDir` 196,315,326,577,582、`filesDir` 215,273,296,558,568,976、`getExternalFilesDir` 196,577、`KiyoriBackupPaths` 20,185、`KiyoriPaths` 21,263,493 | `createTempFile` 433、`FileOutputStream` 255,444,781、`mkdirs` 191,436,508,509,698,779,1096,1163,1166,1182、`move` 413,415 | `delete` 421,685,1080,1195、`deleteRecursively` 422,689 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:28` | `filesDir` 28,51 | — | `delete` 46、`deleteRecursively` 53 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt:25` | `OperitPaths` 25,86 | — | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mnn/MnnModelDownloadManager.kt:8` | `filesDir` 146,201,264,272、`OperitPaths` 8,115 | `FileOutputStream` 489,738、`mkdirs` 139,365,660、`renameTo` 538,790、`writeText` 210,264 | `delete` 204,439,450,583,583、`deleteRecursively` 577 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/FileManagerHomeLayout.kt:11` | — | `move` 11,58、`moveTo` 53 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/security/PluginDenylistRepository.kt:91` | `filesDir` 91 | — | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/DataDocumentsProvider.kt:135` | — | `createNewFile` 137、`mkdir` 135、`renameTo` 172,202 | `delete` 154、`deleteRecursively` 152 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:353` | `cacheDir` 353,370 | `writeText` 354,371 | `delete` 359,389 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt:57` | `filesDir` 57 | `createNewFile` 153、`mkdir` 149、`mkdirs` 60、`renameTo` 181 | `delete` 172 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:16` | `CreateDocument` 16,41 | — | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportViewModel.kt:103` | — | `openOutputStream` 103 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/LocalWebServer.kt:25` | `OperitPaths` 25,114 | — | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt:220` | `filesDir` 225、`getExternalStorageDirectory` 220 | `createNewFile` 364,534,542 | `deleteFile` 403,601 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/AssetCopyUtils.kt:15` | `cacheDir` 15 | `copyTo` 39,70,111、`FileOutputStream` 38,69,110、`mkdirs` 34,58,92 | `delete` 29、`deleteRecursively` 86 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/crash/PlayerCrashJournal.kt:100` | `filesDir` 110 | `startWrite` 100 | `delete` 43 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt:356` | `cacheDir` 356,356,357 | `FileOutputStream` 360 | — |
| `apps/android/src/main/assets/packages/browser.js:236` | — | `mkdir` 236、`Tools.Files.write` 238 | — |
| `apps/android/src/main/assets/packages/code_runner.js:613` | — | `Tools.Files.write` 613、`writeFileSync` 3333 | `delete` 1102,1164,1203,1238,1261,1296,1338,1358,1400,1467,1985,3206,3208,3209,3210,3240,3252 |
| `apps/android/src/main/assets/packages/daily_life.js:1327` | — | `mkdir` 1327 | — |
| `apps/android/src/main/assets/packages/extended_file_tools.js:104` | — | `copy_file` 104、`Tools.Files.copy` 112 | — |
| `apps/android/src/main/assets/packages/extended_http_tools.js:88` | — | `mkdir` 88、`Tools.Files.write` 91 | — |
| `apps/android/src/main/assets/packages/file_converter.js:242` | — | `mkdir` 242、`Tools.Files.write` 268,283 | `deleteFile` 291 |
| `apps/android/src/main/assets/packages/github.js:803` | — | `Tools.Files.write` 803 | `deleteFile` 660,801,1036 |
| `apps/android/src/main/assets/packages/kiyori_editor.js:31` | `Download/Kiyori` 31,91,95,96,281,341,345,346,2048,2059 | `mkdir` 2239、`Tools.Files.copy` 2555,2677 | `deleteFile` 2246,2363 |
| `apps/android/src/main/assets/packages/media_studio.js:220` | `Download/Kiyori` 220 | — | — |
| `apps/android/src/main/assets/packages/minimax_draw.js:161` | — | `mkdir` 161、`Tools.Files.download` 544 | — |
| `apps/android/src/main/assets/packages/nanobanana_draw.js:322` | — | `mkdir` 322、`Tools.Files.download` 578 | — |
| `apps/android/src/main/assets/packages/openai_draw.js:183` | — | `mkdir` 183、`Tools.Files.download` 268,332 | `deleteFile` 278,377 |
| `apps/android/src/main/assets/packages/question_bank.js:261` | `Download/Kiyori` 261,262 | — | — |
| `apps/android/src/main/assets/packages/qwen_draw.js:284` | — | `mkdir` 284、`Tools.Files.download` 485 | — |
| `apps/android/src/main/assets/packages/siliconflow_draw.js:305` | — | `mkdir` 305、`Tools.Files.download` 484,559 | — |
| `apps/android/src/main/assets/packages/super_admin.js:227` | — | `mkdir` 227、`Tools.Files.write` 231 | — |
| `apps/android/src/main/assets/packages/xai_draw.js:253` | — | `mkdir` 253、`Tools.Files.download` 755,844 | — |
| `apps/android/src/main/assets/packages/zhipu_draw.js:97` | — | `mkdir` 97、`Tools.Files.download` 162 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/CodexSettingsPage.kt:756` | `Download/Kiyori` 760、`KiyoriArtifactStoragePolicy` 756 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt:106` | `KiyoriPaths` 106 | — | `delete` 79,88,93 |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDownloadSettingsPage.kt:519` | `DIRECTORY_DOWNLOADS` 630,634,635、`Download/Kiyori` 519、`getExternalFilesDir` 635、`getExternalStoragePublicDirectory` 630,634 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileApplicationDirectories.kt:5` | `MediaStore` 5,21,22,22 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomeManager.kt:73` | `getExternalStorageDirectory` 219 | `move` 146,151、`moveTo` 73 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomePage.kt:59` | `Download/Kiyori` 186、`getExternalStorageDirectory` 138、`KiyoriArtifactStoragePolicy` 59,182 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagementPage.kt:263` | `filesDir` 263 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:194` | `ArtifactPathRules` 459、`DIRECTORY_DOWNLOADS` 194、`getExternalStoragePublicDirectory` 194、`KiyoriArtifactStoragePolicy` 256 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMoreFeaturesSettingsPage.kt:37` | `KiyoriExportPreferences` 37,245 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt:522` | `CreateDocument` 522 | `bufferedWriter` 2908、`openOutputStream` 2906 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriStoragePathsPage.kt:36` | `getExternalStorageDirectory` 69、`KiyoriArtifactStoragePolicy` 36,79,80、`KiyoriExportPreferences` 37,73,74,352,403,404、`KiyoriPaths` 38,121,122、`MediaStore` 373 | — | — |
| `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:51` | `filesDir` 559,563,566,644、`KiyoriPaths` 51,363,479,692,694 | — | — |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:382` | `cacheDir` 382、`externalCacheDir` 382 | — | `clearCache` 171 |
| `apps/android/src/main/java/com/kiyori/capability/engines/RuntimeWorkspacePromptContract.kt:21` | `KiyoriArtifactStoragePolicy` 21 | — | — |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaImageExport.kt:30` | — | `copyTo` 30 | — |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt:10` | `KiyoriPaths` 10,58,59 | `FileOutputStream` 210、`outputStream` 80 | `delete` 72,118,118,271 |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt:31` | `KiyoriPaths` 31 | `FileOutputStream` 171,294、`mkdir` 81,169,262、`mkdirs` 39,117,201、`move` 142,174,226,232,287,296,395、`outputStream` 120、`RandomAccessFile` 286、`writeBytes` 140 | `delete` 223,383,433,438 |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaOutputSettingsStore.kt:93` | — | `createFile` 93、`openOutputStream` 95 | `delete` 111 |
| `apps/android/src/main/java/com/kiyori/data/anima/AnimaResultStore.kt:18` | — | `mkdir` 27,81、`mkdirs` 18、`move` 44,90,129、`writeBytes` 29,83、`writeText` 30,84 | `delete` 48,49,50,93,93,94,113,152,153 |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditExporter.kt:80` | `KiyoriExportPreferences` 80 | `bufferedWriter` 219,411、`FileOutputStream` 179,218 | — |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditExportFile.kt:10` | `createTempFile` 10 | `createTempFile` 10、`move` 15 | `deleteIfExists` 21 |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditPayloadStore.kt:5` | `KiyoriPaths` 5,27,28,29 | `FileOutputStream` 75、`mkdirs` 70、`renameTo` 79 | `delete` 116,119 |
| `apps/android/src/main/java/com/kiyori/data/backup/BackupDirectoryStats.kt:4` | `KiyoriBackupPaths` 4,41,50,51,52,53,54 | — | — |
| `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:428` | `filesDir` 516、`noBackupFilesDir` 516 | `copyTo` 700、`FileOutputStream` 433,699、`mkdirs` 428,569、`move` 439,446 | `delete` 453,588,666、`deleteRecursively` 665 |
| `apps/android/src/main/java/com/kiyori/data/backup/LegacyBackupDirectories.kt:3` | `KiyoriBackupPaths` 3,13,15,17,19,21,23,25,27 | — | — |
| `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt:7` | `cacheDir` 130、`KiyoriBackupPaths` 7,87,93,346,347 | `copyTo` 252、`FileOutputStream` 251,391、`mkdirs` 109,131、`move` 326,329,331 | `delete` 146,175,260,375、`deleteRecursively` 147 |
| `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:9` | `cacheDir` 317、`createTempFile` 317、`KiyoriBackupPaths` 9,272,273,291,292 | `copyTo` 558,560、`createTempFile` 317、`FileOutputStream` 320,580、`mkdirs` 63,357,363,555、`move` 29 | `delete` 149,156,162,333、`deleteRecursively` 466,564 |
| `apps/android/src/main/java/com/kiyori/data/engines/ArtifactIndex.kt:80` | — | `FileOutputStream` 89、`mkdirs` 80,124、`move` 125 | `deleteIfExists` 151,183,285,291 |
| `apps/android/src/main/java/com/kiyori/data/engines/ArtifactReceiptRepository.kt:33` | `noBackupFilesDir` 33,73 | `FileOutputStream` 206、`mkdirs` 201、`move` 210 | `deleteIfExists` 227 |
| `apps/android/src/main/java/com/kiyori/data/engines/PatchProposalRepository.kt:362` | `createTempFile` 362,421 | `createDirectory` 412、`createTempFile` 362,421、`FileOutputStream` 364,423、`move` 427 | `delete` 316,393,434 |
| `apps/android/src/main/java/com/kiyori/data/engines/RuntimeSupportEntities.kt:19` | `noBackupFilesDir` 19 | — | — |
| `apps/android/src/main/java/com/kiyori/data/engines/StagedWorkspaceWriteStore.kt:202` | — | `FileOutputStream` 714,756、`mkdirs` 202,203,708,732,753 | `delete` 663,719,725,762,768、`deleteRecursively` 658,767 |
| `apps/android/src/main/java/com/kiyori/data/engines/WorkspaceMutationCoordinator.kt:135` | `createTempFile` 135,240 | `createDirectory` 290、`createTempFile` 135,240、`FileOutputStream` 140,242、`move` 297,304 | `delete` 155,203,271 |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageExports.kt:8` | `MediaStore` 8,43,44,45,46,47,51 | `openOutputStream` 15 | `delete` 54 |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt:141` | `KiyoriPaths` 141,142 | `outputStream` 168 | `delete` 122,127,169 |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelDownload.kt:93` | — | `mkdirs` 93、`move` 145,184、`writeBytes` 190 | `delete` 108,142,154,182,197 |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:17` | — | `mkdir` 155、`mkdirs` 17、`move` 186、`outputStream` 79,112、`RandomAccessFile` 39,136,196、`writeText` 184 | `delete` 194、`deleteRecursively` 153,190,209 |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelTransfer.kt:55` | — | `FileOutputStream` 55 | — |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalPromptLibrary.kt:18` | `KiyoriPaths` 18 | `startWrite` 43 | — |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt:87` | `cacheDir` 87、`filesDir` 87 | `FileOutputStream` 271,637、`mkdirs` 221,496,506,523,575、`move` 650,653 | `delete` 277,290,291,292,293,355,583,584,585,655 |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageFiles.kt:8` | `MediaStore` 8,507,508,509,510,512,515 | `mkdirs` 67,80,112,136,353、`openOutputStream` 529、`outputStream` 161,470 | `delete` 59,75,105,131,157,399,406,411,417,432,433,474,518,666 |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderEngine.kt:1693` | — | `moveTo` 1693 | — |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing/RealSrModels.kt:6` | `KiyoriPaths` 6,117 | `FileOutputStream` 84、`mkdirs` 139、`move` 149、`outputStream` 93、`RandomAccessFile` 122 | `delete` 150,152,158、`deleteRecursively` 161 |
| `apps/android/src/main/java/com/kiyori/data/mcp/McpConfigurationFile.kt:11` | `createTempFile` 19 | `createTempFile` 19、`FileOutputStream` 11、`move` 24 | `deleteIfExists` 29 |
| `apps/android/src/main/java/com/kiyori/data/mcp/McpPluginFiles.kt:48` | — | `createDirectories` 48,76,78,105、`move` 108,109,112、`newOutputStream` 82 | `delete` 36,41 |
| `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:20` | `cacheDir` 323,486、`createTempDirectory` 358、`createTempFile` 323,486、`OperitPaths` 20,85 | `createTempDirectory` 358、`createTempFile` 323,486、`outputStream` 327,500 | `delete` 339,380,432,525 |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridge.kt:7` | `OperitPaths` 7,177,215 | `writeText` 183,190 | — |
| `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPConfigGenerator.kt:258` | — | `mkdirs` 258、`writeText` 262 | — |
| `apps/android/src/main/java/com/kiyori/data/preferences/ArchivePasswordVault.kt:47` | `noBackupFilesDir` 47,49 | `startWrite` 165 | `delete` 91 |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:29` | `KiyoriBackupPaths` 29,639 | `writeText` 646 | — |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:401` | `filesDir` 401 | `FileOutputStream` 402 | `delete` 308 |
| `apps/android/src/main/java/com/kiyori/data/preferences/CustomEmojiPreferences.kt:26` | `filesDir` 26 | — | — |
| `apps/android/src/main/java/com/kiyori/data/preferences/ExternalHttpApiPreferences.kt:48` | `noBackupFilesDir` 48,273 | `startWrite` 284 | — |
| `apps/android/src/main/java/com/kiyori/data/preferences/FreeUsagePreferences.kt:5` | `OperitPaths` 5,91 | `FileOutputStream` 103 | — |
| `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:361` | `filesDir` 362、`noBackupFilesDir` 361,362 | `FileOutputStream` 373、`mkdirs` 367 | `delete` 380,398 |
| `apps/android/src/main/java/com/kiyori/data/preferences/UserProfileDocumentRepository.kt:56` | `filesDir` 56,57 | `startWrite` 218 | — |
| `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:550` | `cacheDir` 996、`getExternalFilesDir` 550 | `mkdirs` 554,921,998,1011,1034,1036、`outputStream` 951,1037 | `deleteRecursively` 705,961,970,1010,1145 |
| `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:49` | `KiyoriBackupPaths` 49,3754、`KiyoriPaths` 50 | `FileOutputStream` 320、`renameTo` 3119、`writeText` 3821,3842 | `delete` 326,3862 |
| `apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:25` | `filesDir` 25,356,369 | `copyTo` 123,257,326、`FileOutputStream` 122,325、`mkdirs` 117,253,318 | `delete` 160,184、`deleteRecursively` 77,190,267,361 |
| `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:113` | `filesDir` 113,327 | `mkdirs` 296、`renameTo` 308、`writeText` 307,309 | `delete` 310 |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryDocumentReader.kt:44` | `cacheDir` 44、`createTempFile` 44 | `createTempFile` 44、`outputStream` 47 | `delete` 74 |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:45` | `OperitPaths` 45,386 | — | `delete` 428 |
| `apps/android/src/main/java/com/kiyori/data/repository/UIHierarchyManager.kt:107` | — | `outputStream` 107 | — |
| `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:11` | `OperitPaths` 11,122 | `mkdirs` 141、`writeText` 151,241,268,299,485,524 | `delete` 158,328、`deleteRecursively` 336 |
| `apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt:124` | `cacheDir` 124、`createTempFile` 124 | `createTempFile` 124、`FileOutputStream` 392、`mkdirs` 185、`outputStream` 203、`writeText` 175 | `deleteIfExists` 148 |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:316` | `noBackupFilesDir` 316 | `mkdirs` 360、`renameTo` 363、`writeText` 362,364 | `delete` 365 |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriSubagentIcons.kt:50` | — | `moveTo` 50,62,77,90,103,131,147,158,176,184 | — |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:462` | `filesDir` 462,932 | `mkdirs` 677,905、`RandomAccessFile` 886,910、`renameTo` 692,697,699,715,731,823、`writeBytes` 686、`writeText` 688 | `deleteRecursively` 655,713,723,729,736,822,842,847,853 |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeDetailActions.kt:32` | `CreateDocument` 32 | `openOutputStream` 35 | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt:45` | `filesDir` 45 | `mkdirs` 70、`startWrite` 71 | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:49` | `CreateDocument` 297、`filesDir` 49 | `mkdirs` 75、`startWrite` 75 | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeUtilityPages.kt:121` | `CreateDocument` 121 | `openOutputStream` 465 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/AddBrowserDownloadDialog.kt:358` | `Download/Kiyori` 358 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt:95` | `CreateDocument` 95 | `copyTo` 108、`openOutputStream` 107 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserPageTools.kt:100` | `cacheDir` 111、`CreateDocument` 100、`createTempFile` 111 | `copyTo` 121、`createTempFile` 111、`openOutputStream` 121 | `delete` 116,131 |
| `apps/android/src/main/java/com/kiyori/feature/browser/UserscriptLogExportHelper.kt:4` | `KiyoriPublicLocation` 4,30 | `writeBytes` 29 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/UserscriptSourceExportHelper.kt:4` | `KiyoriPublicLocation` 4,33 | `writeBytes` 32 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserDiagnosticSheet.kt:155` | `CreateDocument` 155 | `openOutputStream` 162 | — |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoCameraChrome.kt:273` | — | `moveTo` 273,280,289,329,336,651,664,665,715 | — |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoImageEditors.kt:117` | `cacheDir` 117,274、`createTempFile` 117,274 | `createTempFile` 117,274 | `delete` 126,129,135,240,250,280 |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt:273` | `cacheDir` 273、`createTempFile` 273 | `createTempFile` 273、`outputStream` 274 | `delete` 275 |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionPresentation.kt:15` | `cacheDir` 15,17,20,24 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchScreen.kt:376` | — | `moveTo` 376 | — |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt:25` | `cacheDir` 96、`createTempFile` 96,205、`KiyoriPaths` 25,204 | `copyTo` 100,209、`createTempFile` 96,205、`outputStream` 100,209 | `delete` 103,106,212,237 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt:126` | `cacheDir` 126 | `mkdirs` 129、`writeBytes` 137 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:2263` | `filesDir` 2263 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:317` | — | `moveTo` 317,621 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsSheet.kt:75` | `KiyoriArtifactStoragePolicy` 75,441 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ExportDialogs.kt:39` | `cacheDir` 741、`KiyoriExportPreferences` 698,737、`OperitPaths` 39 | `copyTo` 701,751,780、`FileOutputStream` 751,780,835,919、`mkdirs` 742,758,771,776,808,911,916、`outputStream` 701、`renameTo` 822、`writeText` 825 | `delete` 715,862、`deleteRecursively` 845 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ShareImagePreviewDialog.kt:7` | `KiyoriPublicLocation` 223、`MediaStore` 7 | `copyTo` 228 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt:370` | — | `moveTo` 370,1522,1717,1765 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualEditorialDesign.kt:334` | — | `move` 334,348 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualGestures.kt:42` | — | `move` 42,56 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualSliderScale.kt:28` | — | `move` 28 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/WorkspaceExportFile.kt:13` | `createTempFile` 14 | `createTempFile` 14、`mkdirs` 13、`move` 20 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:115` | `Download/Kiyori` 175、`KiyoriArtifactStoragePolicy` 115,174 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1392` | — | `moveTo` 1392 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:125` | `Download/Kiyori` 233、`filesDir` 2378、`KiyoriArtifactStoragePolicy` 125,230,232 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/util/MessageImageGenerator.kt:396` | `cacheDir` 396 | `FileOutputStream` 404、`mkdirs` 398 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/KiyoriCodeEditorStudio.kt:108` | `filesDir` 108 | `mkdirs` 139、`writeText` 140 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceCreation.kt:10` | `createTempDirectory` 13 | `createTempDirectory` 13、`mkdirs` 10、`move` 17 | `deleteIfExists` 23 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceReadOnlyDocumentPreview.kt:393` | `cacheDir` 393,426、`createTempFile` 395,427 | `createTempFile` 395,427、`FileOutputStream` 397、`mkdirs` 393,426 | `delete` 147,463 |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceServerSecurity.kt:352` | — | `RandomAccessFile` 352 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceSetup.kt:92` | `DIRECTORY_DOCUMENTS` 195、`DIRECTORY_DOWNLOADS` 191、`filesDir` 185,488、`getExternalStorageDirectory` 188、`getExternalStoragePublicDirectory` 191,195、`KiyoriArtifactStoragePolicy` 92,184,199 | `mkdirs` 485 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceUtils.kt:6` | `Download/Kiyori` 22,135、`filesDir` 130、`KiyoriArtifactStoragePolicy` 6,25、`OperitPaths` 7,138 | `copyTo` 786,816,845、`mkdirs` 144,780,811,840,862、`outputStream` 785,815,844、`writeText` 884 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentDraftCodec.java:81` | — | `writeText` 81,82,88 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:79` | — | `moveTo` 79 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkPdf.kt:77` | — | `outputStream` 77,116 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStorage.kt:21` | — | `outputStream` 21 | `delete` 130 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeFiles.kt:46` | `noBackupFilesDir` 46 | `createDirectories` 54、`createDirectory` 272 | `delete` 386,391 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeImport.kt:29` | — | `createNewFile` 32、`mkdirs` 29、`outputStream` 35、`renameTo` 58 | `delete` 61 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficePackage.kt:166` | — | `mkdirs` 166、`outputStream` 167 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt:609` | — | `move` 609,617,624,666,773,829,861,876 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeRuntime.kt:30` | `noBackupFilesDir` 30,49 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeRuntimeResources.kt:114` | `createTempFile` 162 | `createDirectories` 114,133,147,148、`createDirectory` 129、`createTempFile` 162、`FileOutputStream` 140、`move` 152 | `delete` 163,314,318 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPageTurn.kt:86` | — | `moveTo` 86,90,99 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPreview.kt:76` | `cacheDir` 76、`createTempFile` 153 | `createTempFile` 153、`mkdirs` 152,209、`outputStream` 156、`startWrite` 211 | `delete` 189,215 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:91` | — | `FileOutputStream` 91,213,309 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentReaderSlider.kt:58` | — | `move` 58,64,70 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentSectionReader.java:28` | — | `RandomAccessFile` 28 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextCanvas.kt:137` | `noBackupFilesDir` 137 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextDraft.kt:41` | — | `startWrite` 41 | `delete` 19 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt:167` | `CreateDocument` 167,168 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt:166` | `ACTION_CREATE_DOCUMENT` 184、`CreateDocument` 166 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:86` | `cacheDir` 1368,1719,2188、`createTempFile` 541,628,2156、`noBackupFilesDir` 86 | `bufferedWriter` 2229、`copyTo` 467,1657,1729、`createNewFile` 1371,1609,1728、`createTempFile` 541,628,2156、`mkdirs` 200,449,458,540,627,1369,1510,1606,1720,1915,2358、`openOutputStream` 1656,1856,2228、`outputStream` 466,639,1729、`startWrite` 1515,2361、`writeBytes` 1920、`writeText` 946,2158 | `delete` 203,335,336,388,389,581,749,749,1258,1262,1350,1367,1382,1558,1632,1643,1668,1730,1923,1928,2179、`deleteRecursively` 455 |
| `apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt:72` | `createTempFile` 123、`noBackupFilesDir` 72,214 | `createTempFile` 123、`mkdir` 112、`move` 137、`outputStream` 125 | `delete` 205、`deleteIfExists` 139 |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:224` | `cacheDir` 224 | `outputStream` 246 | `delete` 210 |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketDownloadFiles.kt:11` | `createTempFile` 12 | `createDirectories` 11、`createTempFile` 12 | `deleteIfExists` 18 |
| `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt:38` | `createTempFile` 43、`filesDir` 113 | `createTempFile` 43、`FileOutputStream` 46、`mkdirs` 38、`move` 51 | `deleteIfExists` 56 |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:505` | `cacheDir` 505 | `copyTo` 508、`outputStream` 508 | `delete` 538 |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/SkillConfigScreen.kt:681` | `cacheDir` 681、`createTempFile` 681 | `createTempFile` 681、`outputStream` 684 | `deleteIfExists` 696 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:976` | `getExternalStorageDirectory` 976 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt:633` | `.kiyori-recycle-bin` 633 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:78` | `DIRECTORY_DOWNLOADS` 351、`getExternalStorageDirectory` 1549、`getExternalStoragePublicDirectory` 351、`KiyoriArtifactStoragePolicy` 78,349,679,680 | `createNewFile` 1079 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerShortcuts.kt:37` | `DIRECTORY_DOWNLOADS` 84、`getExternalStoragePublicDirectory` 84、`KiyoriArtifactStoragePolicy` 82 | `createDirectories` 37 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerCategoryIndex.kt:118` | `.kiyori-recycle-bin` 118 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:49` | `cacheDir` 49、`createTempDirectory` 182 | `createDirectories` 54、`createTempDirectory` 182、`mkdirs` 49、`move` 117,121,127 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerHistoryStore.kt:73` | `noBackupFilesDir` 137 | `FileOutputStream` 77、`mkdirs` 73、`move` 78,100 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:107` | `getExternalStorageDirectory` 107 | `createNewFile` 1888 | — |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/screenocr/screen/FloatingScreenOcrScreen.kt:601` | — | `moveTo` 601,678,694 | — |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt:170` | `CreateDocument` 170 | `openOutputStream` 178 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerChrome.kt:313` | — | `moveTo` 313,326 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:89` | — | `move` 89,90,91,92,98 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerLogExportHelper.kt:4` | `KiyoriPublicLocation` 4,30 | `writeBytes` 29 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemePacksSection.kt:183` | `CreateDocument` 183 | `openOutputStream` 194 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ArtifactStorageSettingsScreen.kt:44` | `ArtifactPathRules` 44,88,89,144、`getExternalStorageDirectory` 87、`KiyoriArtifactStoragePolicy` 45,69,72,73,74,75,106,107,110,121,186 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsHelpers.kt:11` | `KiyoriBackupPaths` 11,43,74 | `mkdirs` 43,74、`writeText` 46,77 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/backup/BackupSettingsTabs.kt:85` | `KiyoriBackupPaths` 85,471 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt:55` | `KiyoriBackupPaths` 55,1054,1108 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt:212` | `filesDir` 212 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:536` | `cacheDir` 536、`createTempFile` 536、`KiyoriPublicLocation` 2964,2990 | `createNewFile` 537、`createTempFile` 536、`writeBytes` 2989 | `deleteOnExit` 538 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TtsSettingsScreen.kt:149` | `CreateDocument` 149 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt:271` | `CreateDocument` 271 | `bufferedWriter` 283、`openOutputStream` 282 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:61` | `CreateDocument` 61 | `openOutputStream` 68 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:7` | `filesDir` 374、`KiyoriPaths` 7,96,372,407 | `createNewFile` 368,388、`mkdirs` 97,367,374,376、`move` 326,333、`openOutputStream` 342、`outputStream` 312、`RandomAccessFile` 451、`writeText` 72 | `delete` 90,91,256,260,467、`deleteRecursively` 267 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaOverlayRenderer.kt:38` | — | `FileOutputStream` 122,233、`mkdirs` 38,52 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt:9` | `KiyoriPaths` 9,137,406,451 | `FileOutputStream` 377,515、`mkdirs` 365,405,407,452 | `delete` 157,525、`deleteRecursively` 430,542 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioPersistence.kt:128` | — | `FileOutputStream` 139、`mkdirs` 128、`move` 154,162 | `delete` 164,179,180,181 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:6` | `KiyoriPaths` 6,601,999,2281,2653 | `copyTo` 609、`outputStream` 608 | `delete` 456,492,521,613,1060 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:213` | `CreateDocument` 213 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioExportSheet.kt:338` | `Download/Kiyori` 338 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt:951` | — | `moveTo` 951 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:832` | — | `moveTo` 832,1255 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/htmlpackager/HtmlPackagerScreen.kt:176` | `cacheDir` 176,411 | `copyTo` 497、`FileOutputStream` 497,531、`mkdirs` 178,491,494,510 | `deleteRecursively` 198 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/htmlpackager/HtmlProjectEntry.kt:11` | — | `copyTo` 11 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorCanvasStage.kt:553` | — | `moveTo` 553,568,642 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorToolPanels.kt:721` | — | `moveTo` 721 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:11` | `MediaStore` 11,176,212,214 | `openFileDescriptor` 101 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:235` | `CreateDocument` 235,243,251 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:17` | `KiyoriPaths` 17,216,217,218,222,223 | `copyTo` 2201,2220,2661、`mkdirs` 222,2199,2216,2653 | `delete` 590,638,1952,2025,2031,2034,2236,2680、`deleteRecursively` 2795 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatExportHelper.kt:6` | `cacheDir` 289、`createTempFile` 289、`KiyoriPublicLocation` 6,162,242,317 | `bufferedWriter` 166,246,321、`createTempFile` 289 | `deleteIfExists` 345 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatPreview.kt:9` | — | `RandomAccessFile` 9 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleRecords.kt:69` | `externalCacheDir` 69、`noBackupFilesDir` 79 | — | `delete` 276 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/MonitorRecordsTab.kt:123` | `CreateDocument` 123 | `openOutputStream` 130 | `delete` 393 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceCharts.kt:196` | — | `moveTo` 196,197,418,419 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:49` | — | `FileOutputStream` 4123、`mkdirs` 49,4116、`renameTo` 4164,4171,4213 | `delete` 3499,3500,3501,4119,4148,4149,4162,4169,4170,4195,4212,4218,4219,4220 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankParsers.kt:217` | — | `FileOutputStream` 279,1079,1146、`mkdirs` 217,1077,1138 | `delete` 307 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt:51` | — | `mkdirs` 51 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:219` | — | `FileOutputStream` 653,745、`mkdirs` 219,275、`move` 751,758、`RandomAccessFile` 227,276,677 | `delete` 160,163,670,671,774 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorKeyVault.kt:17` | `noBackupFilesDir` 17,22 | `startWrite` 56 | `delete` 48 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:7` | `KiyoriPaths` 7,2307,2314,2315 | `FileOutputStream` 1610、`mkdirs` 1605 | `delete` 1591,1606,1628,1711,1743、`deleteRecursively` 1821 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:796` | `Download/Kiyori` 796 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:244` | `CreateDocument` 244 | `bufferedWriter` 251、`openOutputStream` 251 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:87` | `cacheDir` 87 | `mkdir` 88 | `deleteRecursively` 146 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/texttospeech/TtsWorkbenchScreen.kt:129` | `CreateDocument` 129,139 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/tooltester/ToolTesterScreen.kt:52` | `OperitPaths` 52,81 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCharts.kt:276` | — | `moveTo` 276,736,751 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherConditionArt.kt:203` | — | `moveTo` 203,225,231,291 | — |
| `apps/android/src/main/java/com/kiyori/feature/workflows/components/GridWorkflowCanvas.kt:367` | — | `moveTo` 367,409,529,605 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/ArtifactTransferService.kt:170` | — | `FileOutputStream` 179、`mkdirs` 170、`move` 212,217 | `deleteIfExists` 270 |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:139` | `noBackupFilesDir` 139 | — | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt:44` | `Download/Kiyori` 466、`filesDir` 392,406,428、`KiyoriArtifactStoragePolicy` 44,465,470、`noBackupFilesDir` 1193 | `mkdirs` 414,429 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/RuntimeSandboxStorageRepository.kt:17` | `cacheDir` 257、`KiyoriArtifactStoragePolicy` 17,93 | `FileOutputStream` 264,393、`mkdir` 207、`mkdirs` 258,381、`renameTo` 278,411 | `cleanup` 130、`delete` 277,283,423、`deleteFile` 114 |
| `apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubAccountStore.kt:18` | `noBackupFilesDir` 18 | `mkdirs` 43、`startWrite` 44 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:228` | — | `moveTo` 228,496,543,561,605,652,698,734 | — |
| `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:125` | `filesDir` 125,618 | `copyTo` 411、`FileOutputStream` 572、`mkdirs` 567、`move` 409,578,585 | `delete` 412,592 |
| `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:395` | — | `bufferedWriter` 395 | `cleanup` 529,544 |
| `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1184` | `cacheDir` 1184、`filesDir` 1282 | `bufferedWriter` 1303、`copyTo` 1190、`mkdirs` 1186 | `delete` 1237,1240 |
| `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:185` | `cacheDir` 391 | `copyTo` 202、`FileOutputStream` 201、`mkdirs` 185,258、`renameTo` 271、`writeText` 270,272 | `delete` 52,219,273,310,311,334,338,366,372,374 |
| `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:745` | `filesDir` 745 | — | — |
| `apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:49` | `createTempFile` 519、`KiyoriExportPreferences` 49,497,506 | `createTempFile` 519、`mkdirs` 512、`move` 534、`outputStream` 522 | `delete` 542 |
| `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostFilesActivity.kt:34` | `KiyoriExportPreferences` 34,67 | `mkdirs` 67 | — |
| `apps/android/src/main/java/com/kiyori/platform/accessibility/KiyoriAccessibilityService.kt:609` | — | `moveTo` 609 | — |
| `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountStore.kt:56` | `noBackupFilesDir` 56 | `mkdirs` 108、`startWrite` 109 | `delete` 121 |
| `apps/android/src/main/java/com/kiyori/platform/accounts/doubao/DoubaoAccountRepository.kt:31` | `noBackupFilesDir` 31 | `mkdirs` 101、`startWrite` 102 | `delete` 75 |
| `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountSecurity.kt:64` | `noBackupFilesDir` 64 | `startWrite` 90 | `delete` 101 |
| `apps/android/src/main/java/com/kiyori/platform/accounts/secure/DeviceRegistrationStore.kt:123` | `noBackupFilesDir` 123,138 | `FileOutputStream` 179,212、`mkdirs` 172,201、`move` 184、`renameTo` 217,245 | `delete` 194,196,216 |
| `apps/android/src/main/java/com/kiyori/platform/engines/CodexImageGeneration.kt:23` | `createTempFile` 72,172、`noBackupFilesDir` 23 | `createTempFile` 72,172、`mkdirs` 71,171、`outputStream` 74、`renameTo` 102,176、`writeBytes` 175 | `delete` 113,186 |
| `apps/android/src/main/java/com/kiyori/platform/engines/EncryptedQuotaStore.kt:17` | `noBackupFilesDir` 17,48,49 | `FileOutputStream` 139、`mkdirs` 136、`move` 143 | `delete` 99、`deleteIfExists` 63,101,118 |
| `apps/android/src/main/java/com/kiyori/platform/engines/HostCodexProxyRelay.kt:226` | — | `copyTo` 226,234 | — |
| `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:162` | `noBackupFilesDir` 162,177 | `FileOutputStream` 494,617、`mkdirs` 184,201,209,266,277,482,492,524,547,614、`move` 498,621 | `delete` 261,351、`deleteIfExists` 302,311,334,455,509,577 |
| `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogFileMigration.kt:34` | `createTempFile` 141 | `copyTo` 160,200、`createTempFile` 141、`FileOutputStream` 158,171、`mkdirs` 34、`move` 145、`RandomAccessFile` 208 | `delete` 100,121,130 |
| `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogFileOperations.kt:27` | — | `copyTo` 27、`move` 95、`outputStream` 27,72、`RandomAccessFile` 35 | `delete` 51、`deleteIfExists` 96 |
| `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:117` | `filesDir` 117,334,360,361,400 | `copyTo` 318、`FileWriter` 525、`mkdirs` 335,363、`outputStream` 317 | `delete` 326,343 |
| `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriPackageLogFiles.kt:26` | — | `appendBytes` 45、`mkdirs` 26 | `delete` 44 |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:323` | `noBackupFilesDir` 323,325,327 | `mkdirs` 392,1617、`outputStream` 1673、`writeText` 412,848 | `delete` 538,937、`deleteRecursively` 1628 |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyConfigStore.kt:106` | `noBackupFilesDir` 106 | `mkdirs` 246、`startWrite` 250 | `delete` 160,161,184 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:20` | `createTempFile` 617,670、`OperitPaths` 20,186 | `createNewFile` 614,667、`createTempFile` 617,670、`mkdirs` 609,661、`outputStream` 678、`writeText` 618 | `delete` 576,595,598,674,688,691,695,698,1095 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:175` | — | `appendText` 175,838 | `delete` 860,1152 |
| `apps/android/src/main/java/com/kiyori/platform/storage/ArtifactPathRules.kt:10` | `ArtifactPathRules` 10、`Download/Kiyori` 11 | `createNewFile` 121、`mkdirs` 113 | — |
| `apps/android/src/main/java/com/kiyori/platform/storage/FileProviderShareGuard.kt:11` | `filesDir` 53,53,58、`KiyoriPaths` 11,34,35,36,37,38,39,40,55,56 | — | — |
| `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriArtifactStoragePolicy.kt:15` | `ArtifactPathRules` 23,24,37,38,72,94、`createTempFile` 74、`getExternalStorageDirectory` 23,37,72、`KiyoriArtifactStoragePolicy` 15 | `createTempFile` 74、`mkdirs` 73、`writeText` 76 | `delete` 79 |
| `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriBackupPaths.kt:8` | `KiyoriBackupPaths` 10、`KiyoriPaths` 8,12,14,16,18,20,22,24,26,28,30,32,34,36,38,40,42 | — | — |
| `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriExportPreferences.kt:10` | `getExternalStorageDirectory` 52、`KiyoriExportPreferences` 10、`KiyoriPaths` 12,12,16,17,50、`KiyoriPublicLocation` 49 | `mkdirs` 45 | — |
| `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPaths.kt:14` | `cacheDir` 29,30,34,37,40,157,409,421、`DIRECTORY_DOWNLOADS` 118,282、`filesDir` 16,18,21,27,28,31,32,33,35,36,39,161,164,167,170,173,176,179,200,273,430,460,464,469,474,478、`getExternalFilesDir` 282、`getExternalStoragePublicDirectory` 118、`KiyoriPaths` 14、`KiyoriPublicLocation` 224,288,290,292,294,296,298,300,302,304,306,308,536,668、`noBackupFilesDir` 335 | `mkdirs` 22,27,28,29,30,624 | — |
| `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriPublicStore.kt:8` | `DIRECTORY_PICTURES` 131、`getExternalStoragePublicDirectory` 130、`KiyoriExportPreferences` 45、`KiyoriPaths` 128、`KiyoriPublicLocation` 27,39、`KiyoriPublicStore` 24、`MediaStore` 8,20,64,65,72,73,74,81,82,83,84,101 | `mkdirs` 141、`openOutputStream` 91、`outputStream` 147、`writeBytes` 26 | `delete` 110,155 |
| `apps/android/src/main/java/com/kiyori/platform/storage/KiyoriStorageService.kt:8` | `KiyoriPublicStore` 8,9 | — | — |
| `apps/android/src/main/java/com/kiyori/platform/storage/ManagedWorkspaceRoots.kt:16` | `filesDir` 16、`KiyoriArtifactStoragePolicy` 19、`KiyoriPaths` 17 | — | — |
| `apps/android/src/main/java/com/kiyori/platform/storage/TemporaryDirectoryCleaner.kt:42` | — | `createFile` 42 | `delete` 28,36 |
| `apps/android/src/main/java/com/kiyori/platform/storage/ToolPkgLegacyImportCoordinator.kt:237` | `KiyoriPaths` 237,238,239,240 | `copyTo` 752、`FileOutputStream` 537,751,769、`mkdirs` 305,313,321,503,534,636,747,766、`move` 353 | `deleteRecursively` 397,402 |
| `apps/android/src/main/java/com/kiyori/platform/storage/ToolPkgPrivateDataLayout.kt:56` | `KiyoriPaths` 56,59,75,76 | `FileOutputStream` 124、`mkdirs` 119、`move` 129 | `delete` 110,137 |
| `apps/android/src/main/java/com/kiyori/platform/storage/ToolPkgStorageService.kt:62` | `KiyoriPaths` 133 | `mkdirs` 81、`startWrite` 85、`writeText` 62 | `delete` 106,116,177 |
| `apps/android/src/main/java/com/kiyori/platform/util/AnrMonitor.kt:438` | `getExternalFilesDir` 438 | `FileOutputStream` 441、`mkdirs` 439 | — |
| `apps/android/src/main/java/com/kiyori/platform/util/AppLogger.kt:5` | `KiyoriPaths` 5,30 | — | — |
| `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashReportStore.kt:217` | `filesDir` 245 | `mkdirs` 232、`RandomAccessFile` 235、`startWrite` 217 | `delete` 165 |
| `apps/android/src/main/java/com/kiyori/platform/util/DocumentConversionUtil.kt:91` | `cacheDir` 315,367,599,884,931 | `bufferedWriter` 91,144,209,316,360,499,536,589,631,769,805,828、`copyTo` 324,373,785、`FileOutputStream` 91,144,191,209,288,316,360,368,398,499,536,589,631,769,805,828,912 | `delete` 325,374,378,636,889,895,936,944 |
| `apps/android/src/main/java/com/kiyori/platform/util/FileUtils.kt:310` | `filesDir` 310 | `FileOutputStream` 311、`openFileDescriptor` 406 | `delete` 388 |
| `apps/android/src/main/java/com/kiyori/platform/util/HttpMultiPartDownloader.kt:128` | — | `FileOutputStream` 133、`mkdirs` 128,244、`RandomAccessFile` 129,247,279 | `delete` 264,290,294,325 |
| `apps/android/src/main/java/com/kiyori/platform/util/ImagePoolManager.kt:150` | `cacheDir` 150,214,219,838,862,888,908,920,925,958、`OperitPaths` 208 | `FileOutputStream` 847,853、`mkdirs` 210 | `delete` 911,912、`deleteRecursively` 962、`trimDiskCache` 222,854,924 |
| `apps/android/src/main/java/com/kiyori/platform/util/LegacyStoragePaths.kt:4` | `KiyoriPaths` 4,10,14,15,17,18,19,21,23,25,27,29,32,34,36,38,40,42,44,46,48,50,52,54,56,58,61,63,66,68,70,72,75,78,80,82,84,86,88,91,93,96、`OperitPaths` 12 | — | — |
| `apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:24` | `cacheDir` 24,250,264,268,413,480,508,521,525,541,551、`OperitPaths` 259 | `FileOutputStream` 200、`mkdirs` 26,261,420、`writeText` 512,513 | `delete` 95,108,163,176,350,356,426,431,441,445,543,544、`trimDiskCache` 269,514,524 |
| `apps/android/src/main/java/com/kiyori/platform/util/PathMapper.kt:20` | `filesDir` 20,22 | — | — |
| `apps/android/src/main/java/com/kiyori/platform/util/SkillRepoZipPoolManager.kt:20` | `cacheDir` 20,27,28,29,71、`OperitPaths` 27 | `copyTo` 108、`mkdirs` 29、`renameTo` 105 | `delete` 63,88,99,103,109,112,113 |
| `apps/android/src/main/java/com/kiyori/platform/util/vector/VectorIndexManager.kt:82` | `createTempFile` 83 | `createTempFile` 83、`mkdirs` 82、`move` 86、`outputStream` 85 | `delete` 88 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:23` | `KiyoriPaths` 23,1721 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:21` | `OperitPaths` 21,974 | `FileOutputStream` 996、`mkdirs` 991 | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/LlamaProvider.kt:14` | `OperitPaths` 14,34 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:18` | `cacheDir` 161,161,162,163,166,167,167,176,259、`OperitPaths` 18,53 | `FileOutputStream` 291、`mkdirs` 163,261 | `delete` 295,322,331,356,365,755 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:12` | `OperitPaths` 12,734,779 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:167` | `cacheDir` 167,404 | `FileOutputStream` 168,405、`RandomAccessFile` 537 | `delete` 312,334,345,378,425,474,478 |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:171` | `cacheDir` 171,420 | `FileOutputStream` 172,421、`RandomAccessFile` 553 | `delete` 328,351,361,394,441,490,494 |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordedSpeechProvider.kt:58` | `cacheDir` 58,129、`createTempFile` 58,129 | `createTempFile` 58,129、`outputStream` 131 | `delete` 94,143 |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaMnnSpeechProvider.kt:127` | `filesDir` 127,188 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSpeechProvider.kt:16` | `OperitPaths` 16,150 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:9` | `KiyoriPaths` 9,161 | `FileOutputStream` 458,635、`mkdirs` 323,492,564,678、`move` 719,726 | `delete` 356,376,453,654,684 |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechAudioInput.kt:72` | — | `outputStream` 72,109 | `delete` 133 |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechPcmAudio.kt:48` | `createTempFile` 48 | `createTempFile` 48、`outputStream` 51 | `delete` 55 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/DoubaoWebVoiceProvider.kt:37` | `cacheDir` 37 | `writeBytes` 138 | `delete` 42,43,139 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/HttpVoiceProvider.kt:76` | `cacheDir` 126,126,478,490 | `copyTo` 76、`FileOutputStream` 491 | `clearCache` 333,1061、`delete` 77,480,1065 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialVoiceProvider.kt:53` | `cacheDir` 53 | `writeBytes` 100 | `delete` 58,59,101 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:158` | `cacheDir` 158 | `FileOutputStream` 159、`writeBytes` 177 | `delete` 546,586,647 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:251` | `cacheDir` 251 | — | `delete` 269 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:163` | `cacheDir` 163 | `mkdirs` 163 | `delete` 154,170,191 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:192` | — | `mkdirs` 192、`RandomAccessFile` 291、`renameTo` 230 | `delete` 225,229 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:136` | `cacheDir` 136 | — | `delete` 202 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsAudioFiles.kt:42` | — | `outputStream` 42 | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsDocumentInput.kt:28` | — | `outputStream` 28、`writeText` 49 | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsStreamingAudio.kt:17` | — | `RandomAccessFile` 17 | `delete` 61 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/VitsVoiceProvider.kt:706` | `filesDir` 706 | `mkdirs` 716,733,735、`outputStream` 736、`writeText` 754 | `deleteRecursively` 714 |
| `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt:469` | `cacheDir` 624 | `mkdirs` 469,506,625,682、`RandomAccessFile` 1588、`writeBytes` 473,513,685、`writeText` 601 | `delete` 509 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BookmarkArchiveIO.java:52` | — | `copyTo` 52 | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserAdBlockCompiledCache.kt:143` | — | `copyTo` 199、`FileOutputStream` 153,167、`mkdirs` 143、`move` 207 | `delete` 214,215 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserAdBlockStore.kt:256` | `filesDir` 256,259、`noBackupFilesDir` 265 | `mkdirs` 260,266,1626、`startWrite` 1676,2305 | `delete` 1710,1717,1752,1761,1798,1817,1833,1840 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserBackgroundAnchor.kt:94` | — | `moveTo` 94,143 | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadFiles.java:56` | `createTempFile` 80 | `createDirectories` 65、`createTempFile` 80、`move` 56,76,86、`newOutputStream` 82 | `deleteIfExists` 89 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadM3u8Runtime.kt:60` | — | `createNewFile` 61、`mkdirs` 60,150、`renameTo` 268,271,278,281、`writeBytes` 63,273、`writeText` 275 | `delete` 292、`deleteRecursively` 219 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:30` | `cacheDir` 1449,2408、`DIRECTORY_DOWNLOADS` 3475、`filesDir` 514、`KiyoriPaths` 30,1390,3719,3732,3739 | `copyTo` 1399,1649,2419,2597、`createFile` 1645,2549,2591、`createNewFile` 2557,3725、`FileOutputStream` 1906、`mkdirs` 1905,2414,2485,2566,3720,3733,3753、`openOutputStream` 1648,2551,2594、`outputStream` 1398,2416、`startWrite` 2959、`writeText` 2558 | `delete` 1349,1404,1410,1540,1542,1550,1654,2075,2212,2500,2501,2554,2559,2603,2643,3189,3201、`deleteIfExists` 3195、`deleteRecursively` 2538 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadTransport.kt:723` | — | `FileOutputStream` 727、`mkdirs` 723、`RandomAccessFile` 888 | `delete` 885 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPageExecutionSupport.kt:23` | `ArtifactPathRules` 23,3871,3875、`ArtifactStorageAccess` 25,3861,3871,3875 | `mkdirs` 3846、`writeText` 3847 | `delete` 3849 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserScreenshotSupport.kt:9` | `ArtifactStorageAccess` 9,34 | `FileOutputStream` 154、`mkdirs` 153 | `delete` 185 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserSessionRecoveryStore.kt:65` | `noBackupFilesDir` 65 | `mkdirs` 66 | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserTranslationConfig.kt:40` | `noBackupFilesDir` 40 | `startWrite` 86 | `delete` 90 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:2416` | — | `moveTo` 2416 | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/extension/BrowserDevelopmentTools.kt:228` | — | `newOutputStream` 228 | `delete` 181、`deleteIfExists` 234 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptStorageFiles.kt:34` | — | `FileOutputStream` 138、`mkdirs` 34,104,134,155、`move` 159、`startWrite` 111 | — |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1489` | `filesDir` 1489 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt:388` | — | `move` 388 | — |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt:106` | `ArtifactStorageAccess` 106,119,126 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:34` | `filesDir` 438,573、`KiyoriArtifactStoragePolicy` 34,569 | `createNewFile` 584、`mkdirs` 496,577、`renameTo` 519、`writeText` 518,520,591 | `delete` 521,524,542,593 |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentTools.kt:13` | `ArtifactStorageAccess` 13,205 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:40` | `cacheDir` 852,853,854,862,866,870,870,871,875,880,2304,2305、`filesDir` 657,839,1812,1814、`getExternalFilesDir` 595,4229、`KiyoriPaths` 40,2807、`OperitPaths` 42,2559 | `mkdirs` 597,659,870,2246,2284,2289、`outputStream` 2259,2291,2314、`renameTo` 2822,2865、`writeText` 879 | `delete` 1816,2512,2854,2970,4190、`deleteIfExists` 2700、`deleteRecursively` 832,840,958,2858,2879 |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt:531` | — | `mkdirs` 531 | — |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/StandalonePackageFiles.kt:20` | `createTempFile` 21,69 | `copyTo` 72、`createTempFile` 21,69、`FileOutputStream` 24,71、`mkdirs` 20、`move` 79,89 | `delete` 84、`deleteIfExists` 37,87,90,101 |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgArtifactBuilder.kt:12` | `KiyoriPaths` 12,75 | `copyTo` 90、`FileOutputStream` 82 | — |
| `apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:5` | `KiyoriPaths` 5,189 | `move` 206、`outputStream` 88,115,199 | `delete` 130,135,136,185,185,207 |
| `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:41` | `noBackupFilesDir` 41 | `FileOutputStream` 403、`mkdirs` 387、`move` 409,416 | `delete` 427 |
| `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceRecords.kt:35` | — | `bufferedWriter` 44,342、`createNewFile` 42、`FileOutputStream` 43、`mkdirs` 35,445、`move` 135,448、`writeText` 447 | `delete` 414,416 |
| `apps/android/src/main/java/com/kiyori/runtime/player/Anime4KShaderManager.kt:10` | `filesDir` 10 | `mkdirs` 15、`outputStream` 38 | — |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicDownloadProcessor.kt:57` | — | `writeBytes` 57、`writeText` 69 | — |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicLibraryStore.kt:17` | `noBackupFilesDir` 17 | `startWrite` 30 | — |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalMetadata.kt:199` | `cacheDir` 199 | `mkdirs` 199、`writeBytes` 203 | `delete` 209 |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicSnapshotStore.kt:17` | `noBackupFilesDir` 17 | `startWrite` 25 | `delete` 20 |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt:56` | `cacheDir` 56 | `mkdirs` 56、`renameTo` 71、`writeText` 71 | `delete` 72,75 |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerLocalHls.kt:23` | `createTempFile` 24 | `createTempFile` 24、`mkdirs` 23、`writeText` 26 | `delete` 29 |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerQueueResolver.kt:6` | `MediaStore` 6,67,75,77,80,86,92,96,103,109,115,124,125,131,133 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1839` | `cacheDir` 1839,2337、`createTempFile` 1840 | `copyTo` 3006,3026、`createFile` 3000、`createTempFile` 1840、`mkdirs` 1839,3021、`openOutputStream` 3004、`writeText` 1841 | `delete` 625,1845,1850,1852,2765,2917,2924,2932,3009 |
| `apps/android/src/main/java/com/kiyori/runtime/subpack/ExeEditor.kt:30` | `cacheDir` 30,135 | — | `cleanup` 147,148 |
| `apps/android/src/main/java/com/kiyori/runtime/subpack/ExeIconChanger.kt:29` | `cacheDir` 29、`createTempFile` 51 | `copyTo` 48、`createTempFile` 51、`FileOutputStream` 75、`mkdirs` 29,47、`RandomAccessFile` 137 | `cleanup` 164、`delete` 45,58、`deleteRecursively` 166 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAutomationTaskLogStore.kt:82` | `filesDir` 82 | `mkdirs` 383、`renameTo` 389、`writeText` 388,390 | `delete` 391 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/VirtualDisplayManager.kt:109` | — | `FileOutputStream` 109 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/ArtifactStorageAccess.kt:8` | `ArtifactPathRules` 8,43,50、`ArtifactStorageAccess` 18、`KiyoriArtifactStoragePolicy` 9,44,48,51,53 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/accessbility/AccessibilityUITools.kt:615` | `cacheDir` 615 | `mkdirs` 616 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:486` | `cacheDir` 907,2225,2549,2856、`createTempFile` 487、`externalCacheDir` 486、`getExternalFilesDir` 2225,2549,2856 | `createTempFile` 487、`FileOutputStream` 2241,2309,2628、`mkdirs` 2231,2554,2610,2625,2859 | `delete` 498,952,2287,2364,2365,2651,2686、`deleteFile` 1175,1176,1179,1183,1192 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerUITools.kt:18` | `OperitPaths` 18,521 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ConversationPlanTools.kt:15` | `ArtifactStorageAccess` 15,30 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:857` | — | `createDirectory` 1005、`move` 857 | `delete` 768、`deleteFile` 730 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalConfirmedReplace.kt:31` | `createTempDirectory` 31 | `createTempDirectory` 31 | `delete` 58,66 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalDirectoryCopy.kt:28` | — | `mkdirs` 28 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:21` | `.kiyori-recycle-bin` 149、`filesDir` 157,167、`getExternalFilesDir` 153、`getExternalFilesDirs` 153 | `createDirectories` 21、`createDirectory` 25、`FileOutputStream` 31 | `delete` 48,91,100,100、`deleteIfExists` 48 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalManagedFileActions.kt:139` | `ArtifactPathRules` 139、`createTempDirectory` 158,253 | `createTempDirectory` 158,253、`newOutputStream` 257 | `delete` 163,173,186,188,292,347、`deleteIfExists` 292 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalNoReplaceCopy.kt:65` | `createTempDirectory` 65,173 | `createDirectory` 121、`createTempDirectory` 65 | `delete` 177,182 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:27` | `createTempFile` 42 | `createTempFile` 42、`FileOutputStream` 45、`move` 27 | `deleteIfExists` 81 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalTextDocument.kt:54` | `createTempDirectory` 54 | `createTempDirectory` 54 | `delete` 69、`deleteIfExists` 68 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedArchive.kt:226` | `createTempDirectory` 226 | `createDirectories` 240,241、`createDirectory` 227、`createTempDirectory` 226、`newOutputStream` 242 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedLocalFileBridge.kt:29` | `filesDir` 29,36 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NetworkDirectoryClient.kt:132` | — | `bufferedWriter` 132,157 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NoReplaceCreateTool.kt:15` | — | `createDirectory` 15、`createFile` 15 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:324` | — | `mkdirs` 324、`openFileDescriptor` 1261、`openOutputStream` 639、`outputStream` 327 | `delete` 583,1367、`deleteFile` 1352、`deleteRecursively` 581 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:364` | — | `FileOutputStream` 552、`mkdir` 364,574,608、`mkdirs` 542,550 | `deleteRecursively` 458,506 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:262` | `filesDir` 262 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardDeviceInfoToolExecutor.kt:53` | `getExternalStorageDirectory` 53 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:188` | `filesDir` 188,196 | `appendText` 1210、`copyTo` 1721,2271、`createDirectories` 2937、`createDirectory` 2005、`createFile` 3134、`FileOutputStream` 3071、`mkdir` 2400、`mkdirs` 1200,1341,1678,1911,1922,2022,2215,2398,3031,3061,3067,3792,3898、`move` 2943,3965、`outputStream` 1720,1922,2270,3935、`renameTo` 1682、`writeBytes` 1352,1911 | `delete` 397,451,1482,1501,1697,1727,3987、`deleteFile` 1422,1431,1434、`deleteRecursively` 1477,1702 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:16` | `KiyoriPaths` 16,33 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardSystemOperationTools.kt:52` | `OperitPaths` 52,917 | `copyTo` 924、`mkdirs` 918 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardUITools.kt:24` | `OperitPaths` 24,908 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebPackagerTools.kt:13` | `cacheDir` 320、`filesDir` 497,498、`getExternalStorageDirectory` 393,500、`KiyoriPaths` 13,496,499 | `copyTo` 341,367,374,457、`mkdirs` 321,327,336,339,361,365,450,456 | `deleteRecursively` 378 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt:82` | `cacheDir` 1637、`OperitPaths` 82,642 | `writeText` 654 | `cleanup` 720,761,765,805,823,832、`clearCache` 1057 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/ToolPkgApiV2DomainTools.kt:384` | `cacheDir` 392,392、`filesDir` 391,391、`OperitPaths` 384,385 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/FileSystemToolRegistrations.kt:57` | `ArtifactStorageAccess` 57,59,61,105,106 | `createFile` 376 | `deleteFile` 227 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:25` | `ArtifactStorageAccess` 46,1706,1707,1713,1716、`OperitPaths` 25,705,706 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExecutionScriptBuilder.kt:1314` | — | `mkdir` 1314 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExecutionTrace.kt:118` | — | `mkdirs` 118、`writeText` 120 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExternalJavaCodeLoader.kt:278` | `cacheDir` 302,339、`codeCacheDir` 302,339、`filesDir` 301,302 | `copyTo` 282、`FileOutputStream` 278、`mkdirs` 343 | `delete` 272 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:32` | `OperitPaths` 32,394,396 | `writeText` 634 | `delete` 674 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsToolPkgRegistration.kt:1119` | — | `writeText` 1119 | `delete` 1315,1341 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:13` | `OperitPaths` 13,58 | `writeText` 66 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/skill/SkillImportFiles.kt:53` | — | `move` 53,55,58 | `delete` 72,77 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/skill/SkillManager.kt:6` | `createTempDirectory` 328,369、`OperitPaths` 6,39 | `createTempDirectory` 328,369、`FileOutputStream` 523、`mkdirs` 515,520 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/MediaProjectionCaptureManager.kt:193` | — | `FileOutputStream` 193 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/shell/RootShellExecutor.kt:278` | `filesDir` 278 | `bufferedWriter` 580、`FileOutputStream` 285、`mkdirs` 280 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/ShizukuInstaller.kt:38` | `cacheDir` 38,64 | `FileOutputStream` 42 | `clearCache` 118,289 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/system/Terminal.kt:14` | `ArtifactPathRules` 14,100,109,287、`ArtifactStorageAccess` 16,98,109、`Download/Kiyori` 275,276 | — | `cleanup` 90 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/ToolProgressBus.kt:40` | `ArtifactStorageAccess` 40,144 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt:6` | `ArtifactPathRules` 6,18、`ArtifactStorageAccess` 17 | `writeText` 20 | `delete` 23 |
| `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslDebugSnapshotStore.kt:93` | `externalFilesDir` 93,97、`getExternalFilesDir` 93 | `mkdirs` 99,196、`writeText` 103,132,141,147,149,151,159,164,168,169,170,171,172,195,197 | `deleteRecursively` 98 |
| `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:13` | `cacheDir` 566、`createTempFile` 567、`MediaStore` 13,584、`OperitPaths` 180,542 | `copyTo` 559、`createTempFile` 567、`mkdirs` 542,566、`moveTo` 2738、`outputStream` 558 | `delete` 671,674,925,1546 |
| `apps/android/src/main/java/com/kiyori/ui/common/icons/KiyoriActionIcons.kt:22` | — | `moveTo` 22,23,25,26,27,35 | — |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/MarkdownImageRenderer.kt:7` | `KiyoriPublicLocation` 503、`MediaStore` 7 | `copyTo` 514 | — |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/PooledImageRenderer.kt:19` | `KiyoriPublicLocation` 19,88 | — | — |
| `apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt:524` | `CreateDocument` 524 | `copyTo` 530、`openOutputStream` 529 | — |
| `apps/android/src/main/java/com/kiyori/ui/media/OriginalImagePager.kt:83` | — | `move` 83,97,112 | — |
| `apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:140` | `cacheDir` 140 | — | `delete` 173,181,216,233 |
| `apps/android/src/main/java/com/kiyori/ui/speech/TtsWorkbenchViewModel.kt:59` | `cacheDir` 101,150 | `copyTo` 91,132、`mkdir` 151、`openOutputStream` 131、`outputStream` 59,89、`renameTo` 102 | `delete` 40,81,81,106,122,174、`deleteRecursively` 155 |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt:19` | `noBackupFilesDir` 19 | `FileOutputStream` 107、`mkdirs` 97、`move` 111 | — |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySandboxStorage.kt:26` | `cacheDir` 26,31,77,78、`noBackupFilesDir` 30,40,60 | `mkdir` 199,200 | `cleanup` 171,177、`delete` 206、`deleteFile` 159 |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityService.kt:50` | `cacheDir` 56、`noBackupFilesDir` 50,56,63 | — | — |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:54` | `cacheDir` 57,57,159,260,355、`noBackupFilesDir` 54,57,57,158,260,278,290,354,562 | `mkdir` 510、`mkdirs` 562 | `cleanup` 464、`deleteFile` 450 |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/NativeCli.kt:86` | — | `mkdir` 309、`mkdirs` 86 | `delete` 316 |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/Probe.kt:97` | — | `writeText` 97 | `delete` 45,52 |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexNetwork.kt:46` | — | `bufferedWriter` 46、`copyTo` 106,113 | — |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexRuntimeService.kt:29` | `cacheDir` 29,29、`noBackupFilesDir` 29,29 | `mkdir` 202 | `cleanup` 160、`deleteFile` 147 |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexSandboxStorage.kt:26` | `cacheDir` 26,31,73、`noBackupFilesDir` 30,42,72 | `mkdir` 191,192 | `cleanup` 164,169、`delete` 198、`deleteFile` 153 |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexStartup.kt:42` | — | `mkdirs` 42 | — |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:49` | `noBackupFilesDir` 49,54 | — | — |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/RuntimePolicy.kt:132` | `noBackupFilesDir` 190 | `FileOutputStream` 143、`mkdirs` 132,191,192,193、`move` 157,164、`writeText` 205 | `delete` 173 |
| `crates/kiyori_core/src/assistant/prompt_cache.rs:29` | — | `write_all` 29,32,35,38,41,44,48 | — |
| `crates/kiyori_search/src/tests.rs:21` | — | `create_dir_all` 21、`fs::write` 22 | `remove_dir_all` 42 |
| `extensions/apktool/dist/packages/apk_reverse.js:319` | `cacheDir` 320,328,445,446、`createTempFile` 462,815、`filesDir` 319,326,327、`getCacheDir` 445 | `createTempFile` 462,815、`mkdirs` 448,457,506 | `delete` 480、`deleteRecursively` 467,476,842 |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/ApkReverseHelperFacade.java:149` | — | `mkdirs` 149 | — |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/ApktoolBridgeSupport.java:63` | — | `mkdirs` 63 | `delete` 103 |
| `extensions/apktool/runtime_helper/src/main/java/com/operit/apkreverse/runtime/JadxBridgeSupport.java:20` | — | `mkdirs` 20 | — |
| `extensions/apktool/runtime_patch_src/jadx/core/dex/visitors/SaveCode.java:57` | — | `FileOutputStream` 57 | — |
| `extensions/apktool/src/packages/apk_reverse.ts:325` | `cacheDir` 326,335,481,482、`createTempFile` 500,941、`filesDir` 325,333,334、`getCacheDir` 481 | `createTempFile` 500,941、`mkdirs` 484,494,548 | `delete` 519、`deleteRecursively` 506,515,966 |
| `extensions/bilibili_toolkit/dist/packages/bilibili.js:22` | `Download/Kiyori` 22,23,24,26,27,28,30,32 | `mkdir` 37、`Tools.Files.download` 79、`Tools.Files.write` 37 | `deleteFile` 38,79 |
| `extensions/bilibili_toolkit/src/lib/artifacts.ts:33` | — | `mkdir` 33、`Tools.Files.write` 48 | `deleteFile` 68 |
| `extensions/bilibili_toolkit/src/lib/media.ts:527` | — | `Tools.Files.download` 527 | `deleteFile` 356 |
| `extensions/bilibili_toolkit/src/packages/bilibili.ts:22` | `Download/Kiyori` 22,23,24,26,27,28,30,32 | — | — |
| `extensions/browser.js:236` | — | `mkdir` 236、`Tools.Files.write` 238 | — |
| `extensions/browser.ts:357` | — | `mkdir` 357、`Tools.Files.write` 359 | — |
| `extensions/code_runner.js:613` | — | `Tools.Files.write` 613、`writeFileSync` 3333 | `delete` 1102,1164,1203,1238,1261,1296,1338,1358,1400,1467,1985,3206,3208,3209,3210,3240,3252 |
| `extensions/code_runner.ts:375` | — | `Tools.Files.write` 661、`writeFileSync` 375,2898 | `delete` 1181,1249,1294,1337,1362,1402,1449,1472,1521,1592,1946,2792,2794,2795,2796,2818,2826 |
| `extensions/daily_life.js:1327` | — | `mkdir` 1327 | — |
| `extensions/daily_life.ts:1413` | — | `mkdir` 1413 | — |
| `extensions/debug_msg_dump/dist/main.js:9` | — | `mkdir` 9、`Tools.Files.write` 93,106 | — |
| `extensions/debug_msg_dump/src/main.ts:5` | — | `mkdir` 5、`Tools.Files.write` 98,112 | — |
| `extensions/douyin_download.js:161` | — | `mkdir` 161、`Tools.Files.download` 168 | — |
| `extensions/douyin_download.ts:183` | — | `mkdir` 183、`Tools.Files.download` 191 | — |
| `extensions/extended_file_tools.js:104` | — | `copy_file` 104、`Tools.Files.copy` 112 | — |
| `extensions/extended_file_tools.ts:124` | — | `copy_file` 124、`Tools.Files.copy` 132 | — |
| `extensions/extended_http_tools.js:88` | — | `mkdir` 88、`Tools.Files.write` 91 | — |
| `extensions/extended_http_tools.ts:101` | — | `mkdir` 101、`Tools.Files.write` 103 | — |
| `extensions/file_converter.js:242` | — | `mkdir` 242、`Tools.Files.write` 268,283 | `deleteFile` 291 |
| `extensions/file_converter.ts:266` | — | `mkdir` 266、`Tools.Files.write` 295,311 | `deleteFile` 319 |
| `extensions/github.js:803` | — | `Tools.Files.write` 803 | `deleteFile` 660,801,1036 |
| `extensions/github/dist/local/fileApply.js:17` | — | `Tools.Files.write` 17 | `deleteFile` 15 |
| `extensions/github/src/local/fileApply.ts:16` | — | `Tools.Files.write` 16 | `deleteFile` 14 |
| `extensions/jmcomic.js:73` | `Download/Kiyori` 73,73,91,91 | `mkdir` 229 | — |
| `extensions/jmcomic.ts:72` | `Download/Kiyori` 72,72,90,90 | `mkdir` 313 | — |
| `extensions/kiyori_editor.js:31` | `Download/Kiyori` 31,91,95,96,281,341,345,346,2048,2059 | `mkdir` 2239、`Tools.Files.copy` 2555,2677 | `deleteFile` 2246,2363 |
| `extensions/kiyori_editor.ts:30` | `Download/Kiyori` 30,90,94,95,280,340,344,345,2050,2062 | `mkdir` 2287、`Tools.Files.copy` 2661,2805 | `deleteFile` 2293,2431 |
| `extensions/linux_ssh/dist/packages/linux_ssh.js:285` | — | `mkdir` 285、`mkstemp` 1275、`Tools.Files.write` 291 | `cleanup` 912,915、`unlink` 1287,1288 |
| `extensions/linux_ssh/src/packages/linux_ssh.ts:296` | — | `mkdir` 296、`mkstemp` 1462、`Tools.Files.write` 304 | `cleanup` 1027,1030、`unlink` 1474,1475 |
| `extensions/media_studio.js:220` | `Download/Kiyori` 220 | — | — |
| `extensions/minimax_draw.js:161` | — | `mkdir` 161、`Tools.Files.download` 544 | — |
| `extensions/minimax_draw.ts:168` | — | `mkdir` 168、`Tools.Files.download` 622 | — |
| `extensions/nanobanana_draw.js:322` | — | `mkdir` 322、`Tools.Files.download` 578 | — |
| `extensions/nanobanana_draw.ts:345` | — | `mkdir` 345、`Tools.Files.download` 679 | — |
| `extensions/office_suite/dist/shared/runtime.js:269` | — | `mkdir` 269,313,368,382,450,569,616、`Tools.Files.copy` 270,314,386、`Tools.Files.write` 271,456,570,729 | `deleteFile` 395,600、`rmtree` 112 |
| `extensions/office_suite/resources/runtime/kiyori_office/convert.py:140` | — | `mkdir` 142,187、`mkdtemp` 140 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/office.py:327` | — | `mkdir` 327,332 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/create.py:58` | — | `mkdir` 58 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:179` | — | `mkdir` 179,292,391 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/media.py:79` | — | `mkdir` 79 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/template.py:86` | — | `mkdir` 86 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:220` | — | `mkdir` 220,295,321,348,537,563,595,658,865 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/ops_pptx/edit.py:103` | — | `mkdir` 103,179,386,427 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/ops_pptx/slides.py:156` | — | `mkdir` 156,221,391,481 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/ops_xlsx/recalc.py:35` | — | `mkdir` 35、`mkdtemp` 152、`write_text` 36 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/ops_xlsx/write.py:202` | — | `mkdir` 202,341,409,452 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/paths.py:51` | — | `mkdir` 51,52,53,127,191,196,216、`mkstemp` 217、`NamedTemporaryFile` 197 | `unlink` 206,226 |
| `extensions/office_suite/resources/runtime/kiyori_office/render.py:165` | — | `mkdir` 167、`mkdtemp` 165 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/storage.py:42` | — | `mkdir` 42,44 | `unlink` 63,189 |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/conftest.py:27` | — | `mkdir` 27 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_cli.py:18` | — | `mkdir` 70、`write_text` 18,36,46,83 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_daily_office_workflow.py:80` | — | `write_bytes` 80,104,106,135,138,141 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_docx.py:183` | — | `write_bytes` 183 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_environment_fonts.py:12` | — | `write_bytes` 12,69、`write_text` 48,68 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_fix_plan_regressions.py:44` | — | `write_bytes` 44,124,135、`write_text` 159 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_and_validate.py:14` | — | `mkdir` 114,130,146,164、`write_bytes` 23,115,117,131,133,147,149,165,167、`write_text` 14,44,45,189 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_data_integrity.py:75` | — | `write_bytes` 75,78 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_paths_and_budget.py:30` | — | `mkdir` 43,87、`write_bytes` 88、`write_text` 30,45 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_pdf.py:284` | — | `write_bytes` 284 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_professional_layout.py:90` | — | `write_bytes` 90 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_protocol.py:56` | — | `write_text` 56 | — |
| `extensions/office_suite/resources/runtime/kiyori_office/tests/test_storage.py:13` | — | `mkdir` 14,39,85、`write_bytes` 13,15,16,18,51,53,113、`write_text` 17,141 | — |
| `extensions/office_suite/scripts/generate_tool_sources.py:204` | — | `mkdir` 204,208、`write_text` 205,210 | — |
| `extensions/office_suite/src/shared/runtime.ts:339` | — | `mkdir` 339,402,481,498,579,705,747、`Tools.Files.copy` 341,404,503、`Tools.Files.write` 346,589,706,865 | `deleteFile` 513,731、`rmtree` 146 |
| `extensions/openai_draw.js:183` | — | `mkdir` 183、`Tools.Files.download` 268,332 | `deleteFile` 278,377 |
| `extensions/openai_draw.ts:189` | — | `mkdir` 189、`Tools.Files.download` 303,383 | `deleteFile` 315,426 |
| `extensions/pdf_vision_parser.js:189` | — | `mkdirs` 189 | — |
| `extensions/pdf_vision_parser.ts:269` | — | `mkdirs` 269 | — |
| `extensions/qqbot/dist/shared/qqbot_auto_reply.js:301` | — | `mkdir` 301、`Tools.Files.download` 326、`Tools.Files.write` 302 | — |
| `extensions/qqbot/dist/shared/qqbot_state.js:121` | — | `Tools.Files.write` 121 | `deleteFile` 126 |
| `extensions/qqbot/src/shared/qqbot_auto_reply.ts:488` | — | `mkdir` 488、`Tools.Files.download` 515、`Tools.Files.write` 489 | — |
| `extensions/qqbot/src/shared/qqbot_state.ts:144` | — | `Tools.Files.write` 144 | `deleteFile` 150 |
| `extensions/question_bank.js:261` | `Download/Kiyori` 261,262 | — | — |
| `extensions/qwen_draw.js:284` | — | `mkdir` 284、`Tools.Files.download` 485 | — |
| `extensions/qwen_draw.ts:298` | — | `mkdir` 298、`Tools.Files.download` 560 | — |
| `extensions/sidebar_account_book/dist/shared/account_book_storage.js:38` | — | `mkdir` 38、`Tools.Files.write` 41,102 | — |
| `extensions/sidebar_account_book/dist/shared/account_book_web_runtime.js:118` | — | `mkdir` 122,123,124,125、`Tools.Files.copy` 118,119、`Tools.Files.write` 135 | `deleteFile` 106 |
| `extensions/sidebar_account_book/src/shared/account_book_storage.ts:65` | — | `mkdir` 65、`Tools.Files.write` 68,131 | — |
| `extensions/sidebar_account_book/src/shared/account_book_web_runtime.ts:180` | — | `mkdir` 184,185,186,187、`Tools.Files.copy` 180,181、`Tools.Files.write` 203 | `deleteFile` 163 |
| `extensions/sidebar_opencode/dist/shared/opencode_config_runtime.js:141` | — | `mkdir` 141、`Tools.Files.write` 160 | — |
| `extensions/sidebar_opencode/dist/shared/opencode_web_runtime.js:155` | — | `mkdir` 155,156 | — |
| `extensions/sidebar_opencode/src/shared/opencode_config_runtime.ts:183` | — | `mkdir` 183、`Tools.Files.write` 207 | — |
| `extensions/sidebar_opencode/src/shared/opencode_web_runtime.ts:209` | — | `mkdir` 209,210 | — |
| `extensions/sidebar_sillytavern/dist/shared/sillytavern_web_runtime.js:124` | — | `mkdir` 124,125,140 | `deleteFile` 130 |
| `extensions/sidebar_sillytavern/src/shared/sillytavern_web_runtime.ts:173` | — | `mkdir` 173,174,192 | `deleteFile` 180 |
| `extensions/siliconflow_draw.js:305` | — | `mkdir` 305、`Tools.Files.download` 484,559 | — |
| `extensions/siliconflow_draw.ts:359` | — | `mkdir` 359、`Tools.Files.download` 559,646 | — |
| `extensions/subagent/dist/packages/subagent.js:72` | — | `mkdir` 72、`Tools.Files.write` 76 | — |
| `extensions/subagent/src/packages/subagent.ts:117` | — | `mkdir` 117、`Tools.Files.write` 120 | — |
| `extensions/super_admin.js:227` | — | `mkdir` 227、`Tools.Files.write` 231 | — |
| `extensions/super_admin.ts:319` | — | `mkdir` 319、`Tools.Files.write` 325 | — |
| `extensions/toolpkg_wasm_demo/scripts/pack-toolpkg.mjs:130` | — | `writeFileSync` 130 | — |
| `extensions/types/core.d.ts:172` | `Download/Kiyori` 172 | — | — |
| `extensions/types/files.d.ts:120` | — | `mkdir` 120 | `deleteFile` 87 |
| `extensions/types/index.d.ts:277` | `Download/Kiyori` 277 | — | — |
| `extensions/types/toolpkg.d.ts:1624` | `Download/Kiyori` 1624 | — | `delete` 1055 |
| `extensions/windows_control/dist/packages/windows_control.js:789` | — | `mkdir` 789、`Tools.Files.write` 806 | — |
| `extensions/windows_control/resources/pc_agent/kiyori-pc-agent/public/scripts/services/api.js:69` | — | `writeFile` 69 | — |
| `extensions/windows_control/resources/pc_agent/kiyori-pc-agent/src/handlers/api-handler.js:742` | — | `copyFile` 742 | — |
| `extensions/windows_control/resources/pc_agent/kiyori-pc-agent/src/services/file-service.js:227` | — | `copyFile` 281、`writeFileSync` 227 | — |
| `extensions/windows_control/resources/pc_agent/kiyori-pc-agent/src/stores/config-store.js:43` | — | `writeFileSync` 43,82 | — |
| `extensions/windows_control/resources/pc_agent/kiyori-pc-agent/src/stores/runtime-store.js:14` | — | `writeFileSync` 14 | — |
| `extensions/windows_control/src/packages/windows_control.ts:1032` | — | `mkdir` 1032、`Tools.Files.write` 1052 | — |
| `extensions/worldbook/dist/shared/worldbook_storage.js:17` | — | `mkdir` 17、`Tools.Files.write` 22,45 | — |
| `extensions/worldbook/dist/shared/worldbook_variables.js:14` | — | `mkdir` 14、`Tools.Files.write` 17,54 | — |
| `extensions/worldbook/src/shared/worldbook_storage.ts:13` | — | `mkdir` 13、`Tools.Files.write` 18,41 | — |
| `extensions/worldbook/src/shared/worldbook_variables.ts:52` | — | `mkdir` 52、`Tools.Files.write` 55,106 | — |
| `extensions/worldbook/tests-dist/support/mock_runtime.js:19` | — | `mkdir` 19、`writeFileSync` 40,111 | `deleteFile` 43 |
| `extensions/worldbook/tests-dist/toolpkg_hook_runner.test.js:38` | — | `writeFileSync` 38,65 | — |
| `extensions/worldbook/tests/support/mock_runtime.ts:41` | — | `mkdir` 41、`writeFileSync` 62,150 | `deleteFile` 65 |
| `extensions/worldbook/tests/toolpkg_hook_runner.test.ts:54` | — | `writeFileSync` 54,89 | — |
| `extensions/xai_draw.js:253` | — | `mkdir` 253、`Tools.Files.download` 755,844 | — |
| `extensions/xai_draw.ts:297` | — | `mkdir` 297、`Tools.Files.download` 814,916 | — |
| `extensions/zhipu_draw.js:97` | — | `mkdir` 97、`Tools.Files.download` 162 | — |
| `extensions/zhipu_draw.ts:123` | — | `mkdir` 123、`Tools.Files.download` 209 | — |
| `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:328` | — | `mkdir` 328,349、`renameTo` 383 | `delete` 390,409,418,542,546 |
| `libraries/dragonbones/cpp/rapidjson/filewritestream.h:65` | — | `fwrite` 65 | — |
| `libraries/dragonbones/cpp/thirdParty/stb/stb_image.h:1216` | — | `fopen` 1216 | — |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/Foxlet.kt:47` | `noBackupFilesDir` 47 | — | — |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/FoxletConfig.kt:132` | `noBackupFilesDir` 132 | — | — |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ModelDownloader.kt:131` | — | `FileOutputStream` 332、`mkdir` 131、`mkdirs` 205、`renameTo` 152,244 | `cleanup` 176、`deleteRecursively` 155,438 |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ModelManifest.kt:31` | — | `FileOutputStream` 31 | — |
| `libraries/nightmare/foxlet/foxlet/src/main/kotlin/io/github/yinvoker/foxlet/ModelStore.kt:215` | — | `renameTo` 215 | `cleanup` 246、`delete` 194,196,236,317 |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:109` | `cacheDir` 129、`CreateDocument` 109 | `copyTo` 118、`openOutputStream` 117 | `delete` 124,155,175,371 |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt:48` | `noBackupFilesDir` 48,258 | `appendText` 89、`bufferedWriter` 225、`mkdirs` 80,223 | `delete` 144,147,156 |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt:30` | `cacheDir` 33、`codeCacheDir` 35、`externalCacheDir` 41、`filesDir` 32、`getCacheDir` 33、`getCodeCacheDir` 35、`getDir` 42,42、`getExternalCacheDir` 41、`getExternalFilesDir` 36,37、`getFilesDir` 32、`getNoBackupFilesDir` 34、`noBackupFilesDir` 34 | `mkdirs` 30 | — |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareFileProvider.kt:6` | `cacheDir` 6 | — | — |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/WorkflowOrder.kt:19` | `createTempFile` 20 | `createTempFile` 20、`FileOutputStream` 22、`mkdirs` 19、`move` 26 | `delete` 27 |
| `libraries/nightmare/upstream/app/src/main/cpp/portrait/ffportrait.cpp:320` | — | `fopen` 320 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/AgentSession.kt:65` | `filesDir` 65,72,158,173 | `mkdirs` 158,173、`writeBytes` 158,174 | `deleteRecursively` 72 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/agent/AgentTools.kt:177` | `filesDir` 177 | `mkdirs` 303、`writeBytes` 307 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/api/ApiCore.kt:52` | `cacheDir` 53、`filesDir` 52,54 | `copyTo` 318、`mkdirs` 297,307、`writeBytes` 298,325 | `deleteRecursively` 173,187,244,332 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BackendProcess.kt:351` | `DIRECTORY_DOWNLOADS` 463,810、`filesDir` 351,395、`getExternalFilesDir` 807、`getExternalStoragePublicDirectory` 462,809 | `copyTo` 439、`mkdirs` 415、`outputStream` 439、`renameTo` 443 | `delete` 427、`deleteRecursively` 428 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/CanvasScreen.kt:1939` | `cacheDir` 1939 | — | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/DrawWindow.kt:123` | — | `moveTo` 123 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/FaceEditSheet.kt:156` | — | `move` 156 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/GraphCanvas.kt:900` | — | `moveTo` 900 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/MaskEditor.kt:547` | — | `moveTo` 547 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/NodeInspector.kt:5075` | `MediaStore` 5075 | — | `delete` 3550 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/ResultsStore.kt:64` | `cacheDir` 64、`MediaStore` 113,382 | `copyTo` 165,255,259,291、`createNewFile` 243、`mkdirs` 212、`outputStream` 251、`renameTo` 165,254,290、`writeText` 164,289 | `delete` 165,255,291,295,478,479,480,483 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/WorkflowIo.kt:754` | `filesDir` 754 | `copyTo` 792、`mkdirs` 771、`move` 787、`renameTo` 832、`writeText` 782 | `delete` 784,793,813,813 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/Workflows.kt:929` | — | `move` 929 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ControlNetCatalog.kt:171` | — | `copyTo` 181、`mkdirs` 171、`renameTo` 180 | `delete` 176,179,182,187,188 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CrashReport.kt:88` | `filesDir` 88,321 | `copyTo` 229、`FileOutputStream` 224、`renameTo` 228、`writeText` 336 | `delete` 192,230,315 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:175` | `getExternalFilesDir` 283 | `copyTo` 1099,1711,1906、`createNewFile` 1351,1353、`mkdirs` 837,1140,1678、`outputStream` 895,901,1701、`renameTo` 908,1148,1710,1906、`writeBytes` 175,909,910,911,912,915、`writeText` 858,1905 | `delete` 175,1149,1712,1815,1906、`deleteRecursively` 836,917,1677,1719,1727,1735 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/detail/PartDetector.kt:82` | — | `copyTo` 97、`mkdirs` 82、`renameTo` 96、`writeText` 103 | `delete` 93,98,108、`deleteRecursively` 110 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/DitEngine.kt:20` | `getExternalFilesDir` 20 | `copyTo` 352,387、`mkdirs` 310,351、`outputStream` 387、`renameTo` 402、`writeText` 404 | `delete` 320,326,354,395,403,409,410,411 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/DitGpu.kt:124` | — | `renameTo` 124 | `delete` 121 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ErrorReport.kt:67` | `filesDir` 67 | — | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Fused.kt:1770` | `getExternalFilesDir` 1770 | `writeBytes` 1771,1772,1773 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Graph.kt:86` | `cacheDir` 86 | — | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt:107` | `cacheDir` 3524,5026,5029,5303、`filesDir` 242,839,847,864,2966,4346,4350、`getExternalFilesDir` 432,509,624,928,1030,1070,1228,1280,1472,1513,1579,1591,1835,1880,3669,3691,3734,3791,3928,4112,4159,4997,5016,5284,5324、`MediaStore` 107,2179,2182,2183,2185,3024,3094,3095,3097,3099,3103,3420,3445,4333,4334,4336 | `copyTo` 1918,3670、`mkdirs` 509,624,839,864,928,1030,1070,1228,1280,1472,1513,1591,1880,3669,3691,3734,3791,3928,4112,4159、`move` 1432、`outputStream` 841,866,3525,3693,3735,4121,4309,5284,5304,5324、`writeBytes` 513,642,994,1032,1042,1112,1246,1268,1321,1346,1410,1499,1543,1670,3792,3962,3968、`writeText` 1602,1603,1887,1888 | `delete` 2310、`deleteRecursively` 839,864 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:593` | `cacheDir` 6096、`filesDir` 593,673,5912,5927,6273,6280、`MediaStore` 6053 | `copyTo` 669,4196,4551,7852,7855、`mkdirs` 673,4190,4542,5912,5927、`move` 3909,4008,9663、`outputStream` 664,4196,4551,5914,5931、`writeText` 7847 | `delete` 611,1080,3090,3161,3226,3291,3356,3425,3591,3594,3601,3692,3819,4115,4581,4593,4611,4718,5991,6034,6464,7236,7269,7294,7912 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ImageCaption.kt:54` | — | `copyTo` 69、`mkdirs` 54、`renameTo` 69 | `delete` 37,66,69,148,403、`deleteRecursively` 139,150,405 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ImageSaver.kt:6` | `DIRECTORY_PICTURES` 87、`MediaStore` 6,14,43,62,69,83,84,86,92,96,97,101,115 | `copyTo` 59、`openOutputStream` 100 | `delete` 110 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/IpAdapter.kt:163` | — | `copyTo` 177、`mkdirs` 163,309、`renameTo` 176、`writeBytes` 314、`writeText` 180,182,367,392 | `delete` 173,178,186,192,194、`deleteRecursively` 188,195,196,377 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LocalDreamModels.kt:37` | `DIRECTORY_DOWNLOADS` 37、`getExternalStoragePublicDirectory` 37 | — | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraClean.kt:78` | — | `copyTo` 117、`outputStream` 79、`RandomAccessFile` 78,124、`renameTo` 116 | `delete` 118 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraInstall.kt:30` | — | `copyTo` 62、`mkdirs` 30,46、`renameTo` 61 | `delete` 57,63 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraLibrary.kt:66` | — | `RandomAccessFile` 66 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/LoraNotes.kt:39` | — | `mkdirs` 39、`renameTo` 43,45、`writeText` 41 | `delete` 44 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Mask.kt:624` | — | `moveTo` 624 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:96` | — | `copyTo` 677、`FileOutputStream` 384、`mkdirs` 96,97、`outputStream` 675、`RandomAccessFile` 192,520,551、`renameTo` 198,349,416,636,676、`writeText` 601 | `delete` 186,195,199,224,234,252,274,275,276,277,358,378,518,519,623,624,635,678、`deleteRecursively` 262 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelStorage.kt:25` | `DIRECTORY_DOWNLOADS` 106、`filesDir` 104、`getExternalFilesDir` 25,104、`getExternalStoragePublicDirectory` 106 | `createNewFile` 170、`mkdirs` 167,216,227、`move` 156、`outputStream` 231、`renameTo` 228,245 | `delete` 219,222,235,246,249 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/AudioMux.kt:82` | — | `copyTo` 82,206,259、`outputStream` 257、`RandomAccessFile` 239、`renameTo` 82,206、`writeText` 244 | `delete` 82,86,206,210,261,262 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/FilmJoin.kt:88` | — | `copyTo` 88、`renameTo` 88 | `delete` 82,88 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/FrameInterp.kt:96` | — | `mkdirs` 96、`renameTo` 108 | `delete` 105,116、`deleteRecursively` 117 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/LoadVideoNode.kt:52` | `cacheDir` 52 | `copyTo` 60、`mkdirs` 52、`outputStream` 60、`renameTo` 62 | `delete` 66 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/MotionTrack.kt:202` | — | `FileOutputStream` 202,230 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/NpuCanary.kt:84` | `cacheDir` 84,86、`filesDir` 84 | `copyTo` 93、`outputStream` 93、`renameTo` 94 | `delete` 95 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/NpuFiles.kt:47` | — | `mkdirs` 47,49 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/QnnRunner.kt:38` | `filesDir` 38 | — | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoNodes.kt:256` | `cacheDir` 256,429,432、`MediaStore` 454 | `mkdirs` 256 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt:425` | `cacheDir` 425 | `mkdirs` 425 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoWriter.kt:14` | `cacheDir` 92、`MediaStore` 14,31,70,153,316,328,329,331,332,336,337,344 | `copyTo` 340、`mkdirs` 156、`openOutputStream` 338 | `delete` 155,300 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/WanVideoNode.kt:310` | `cacheDir` 838,1325 | `mkdirs` 838、`move` 310、`RandomAccessFile` 919,980,1121,1170,1366、`writeText` 1011,1189 | `delete` 868,1015,1016,1022,1033,1034,1057,1092,1093,1115,1115,1187,1192,1193,1199,1334 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/PluginInstaller.kt:54` | — | `mkdirs` 54,108,130,134、`outputStream` 135、`renameTo` 87,89,97,164 | `delete` 166、`deleteRecursively` 87,96,100,103 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/portrait/AnimatePortraitNode.kt:101` | `cacheDir` 101 | `mkdirs` 101 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/portrait/LivePortrait.kt:158` | — | `mkdirs` 158、`renameTo` 169 | `delete` 138,166、`deleteRecursively` 140 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/pose/DepthEstimator.kt:77` | — | `copyTo` 87、`mkdirs` 77、`renameTo` 86、`writeText` 90 | `delete` 82,88,95、`deleteRecursively` 97 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/pose/PoseDetector.kt:76` | — | `copyTo` 86、`mkdirs` 76、`renameTo` 85、`writeText` 89 | `delete` 81,87,94、`deleteRecursively` 96 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/pose/WholeBodyPose.kt:77` | — | `copyTo` 87、`mkdirs` 77、`renameTo` 86、`writeText` 90 | `delete` 82,88,95、`deleteRecursively` 97 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/PromptTokens.kt:129` | `filesDir` 129 | — | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/PromptTranslate.kt:103` | — | `copyTo` 118、`mkdirs` 103、`renameTo` 118 | `delete` 115,118,125、`deleteRecursively` 128 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/QnnPack.kt:74` | `filesDir` 74 | `renameTo` 108 | `delete` 95,103 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/SafetensorsGguf.kt:78` | — | `FileOutputStream` 185、`RandomAccessFile` 78,122 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/segment/Parser.kt:129` | — | `copyTo` 141、`mkdirs` 129、`renameTo` 140、`writeText` 144 | `delete` 136,142,149、`deleteRecursively` 151 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/segment/Segmenter.kt:85` | — | `copyTo` 106,109、`mkdirs` 85、`outputStream` 106、`renameTo` 108、`writeText` 118 | `delete` 90,110,117,123、`deleteRecursively` 125 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Share.kt:16` | `cacheDir` 16,41,83 | `copyTo` 89、`mkdirs` 43、`outputStream` 64、`writeBytes` 52、`writeText` 102,120 | `delete` 42 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/SwapInputs.kt:237` | — | `writeText` 237 | `deleteRecursively` 241,252 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/TagDictionary.kt:64` | `filesDir` 64 | `copyTo` 95,106,122、`mkdirs` 64、`outputStream` 95、`renameTo` 106,122 | `delete` 101,105,106,118,121,122,128 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/TempCleaner.kt:16` | `cacheDir` 35,111、`filesDir` 16,16,17,17,109、`getExternalFilesDir` 84 | — | `delete` 72、`deleteRecursively` 72 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/TemplateLora.kt:99` | — | `mkdirs` 99,165、`outputStream` 402、`RandomAccessFile` 410 | `delete` 100,166 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/EraserIcon.kt:41` | — | `moveTo` 41,49,58,89,99 | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ResultsScreen.kt:912` | `cacheDir` 912 | — | — |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Upscalers.kt:250` | — | `copyTo` 254、`FileOutputStream` 413、`mkdirs` 250,328、`outputStream` 254、`renameTo` 257,347 | `delete` 256,341,346,352,389、`deleteRecursively` 259,269,353 |
| `libraries/nightmare/upstream/tools/check_dex_abstract.py:82` | — | `TemporaryDirectory` 82 | — |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaInpaintModelRepository.kt:40` | `noBackupFilesDir` 40 | `mkdirs` 83、`move` 90、`outputStream` 139 | `delete` 104,107,112 |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaOcrModelRepository.kt:36` | `noBackupFilesDir` 36 | `mkdirs` 81、`move` 108、`outputStream` 95,168 | `delete` 109,130,135 |
| `libraries/reader/app/src/comic/java/io/legado/app/data/repository/manga/translation/MangaVisionModelRepository.kt:34` | `noBackupFilesDir` 34 | `copyTo` 60、`mkdirs` 57,103、`move` 62,115、`outputStream` 60 | `delete` 68,117,136,141 |
| `libraries/reader/app/src/main/java/io/legado/app/base/BaseRuleViewModel.kt:178` | — | `bufferedWriter` 179、`openOutputStream` 178 | — |
| `libraries/reader/app/src/main/java/io/legado/app/data/entities/ReadAloudAudioDownload.kt:6` | `filesDir` 6 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/CoverAlbumRepository.kt:50` | `filesDir` 50、`getExternalFilesDir` 50 | `bufferedWriter` 363、`copyTo` 321,330、`FileOutputStream` 320,363、`mkdirs` 308,350、`move` 367,374、`renameTo` 329 | `delete` 218,328,331、`deleteRecursively` 129,155 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/DictionaryRepositoryImpl.kt:24` | `cacheDir` 24,25、`createTempFile` 67 | `createTempFile` 67、`mkdirs` 66、`move` 71,78、`writeText` 69 | `delete` 85,93 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/HighlightRuleAssetTransfer.kt:112` | — | `copyTo` 115、`mkdirs` 112 | — |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/HighlightRuleRepository.kt:373` | `filesDir` 373,395 | `copyTo` 399、`mkdirs` 396 | `delete` 77,89,90,377 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:84` | — | `moveTo` 84,89,94,204,364 | — |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt:67` | — | `mkdirs` 67 | `deleteRecursively` 119 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderActionRepository.kt:169` | `cacheDir` 169 | `copyTo` 188、`FileOutputStream` 171、`mkdirs` 169,187 | `delete` 98,105 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:50` | `cacheDir` 50 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrConfigRepository.kt:25` | `createTempFile` 53、`noBackupFilesDir` 25 | `createTempFile` 53、`FileOutputStream` 55、`move` 60 | `delete` 61 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:127` | `cacheDir` 1149、`createTempFile` 456,500,1149,1192、`filesDir` 127,169,1134 | `copyTo` 148、`createTempFile` 456,500,1149,1192、`FileOutputStream` 1194、`mkdirs` 127,169,1013、`move` 1195、`outputStream` 778,1153、`renameTo` 476,539 | `delete` 432,481,542,760,1111,1112,1114,1142,1158,1171,1196、`deleteRecursively` 1124,1135 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ReadStyleConfigStore.kt:199` | — | `move` 199 | — |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/ReadStyleRepository.kt:34` | `filesDir` 34,36,243 | `copyTo` 283,325,330,374,388、`mkdirs` 108,366、`outputStream` 165,325,369、`writeBytes` 203,223、`writeText` 147 | `delete` 99,102,103,151,163,201,221 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/TranslationCacheRepositoryImpl.kt:16` | `cacheDir` 16,20,28,70,85,180,188 | `appendText` 166、`mkdirs` 54,165、`writeText` 55 | `delete` 64,72,175,182,189 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/VideoContentRepository.kt:104` | — | `writeText` 104 | `delete` 88 |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ExportBookshelfUseCase.kt:23` | `filesDir` 43 | `FileOutputStream` 46、`openOutputStream` 23 | `delete` 44 |
| `libraries/reader/app/src/main/java/io/legado/app/embedded/LegadoReaderRuntime.kt:12` | `filesDir` 12、`getExternalFilesDir` 12 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderContext.kt:19` | `filesDir` 31,38、`getCacheDir` 20,20、`getCodeCacheDir` 21,21、`getDir` 30,30、`getExternalCacheDir` 24,24、`getExternalCacheDirs` 25,25、`getExternalFilesDir` 26,26、`getExternalFilesDirs` 27,28、`getFilesDir` 19,19、`getNoBackupFilesDir` 22,22 | `FileOutputStream` 35、`mkdirs` 64、`openFileOutput` 33 | `delete` 37、`deleteFile` 37 |
| `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderExternalFiles.kt:32` | `cacheDir` 32、`externalCacheDir` 33、`filesDir` 32、`getExternalFilesDir` 33、`getExternalStorageDirectory` 41 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderImportActivity.kt:79` | `getExternalFilesDirs` 81、`getExternalStorageDirectory` 79 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderTtsBridge.kt:138` | — | `copyTo` 143、`mkdirs` 138、`outputStream` 142 | — |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:106` | — | `move` 106 | — |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/AndroidReaderTextShaper.kt:54` | — | `openFileDescriptor` 54 | — |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ReaderBookmarkBadgeRenderer.kt:22` | — | `moveTo` 22 | — |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ReaderPageDecorationDrawCache.kt:137` | — | `moveTo` 137 | — |
| `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:2755` | — | `moveTo` 2755,2762,2767,2772,2777,3111,3622,3848 | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:184` | `filesDir` 184,184,185,186,187 | `copyTo` 705、`FileOutputStream` 704、`mkdirs` 263、`openFileDescriptor` 295,724、`writeText` 263 | `clearCache` 119,123、`delete` 130,180,183,185,186,187,223,855,867,894,959,960,962,974,975 |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/BookImageFileStore.kt:83` | `createTempFile` 84,202 | `createNewFile` 103、`createTempFile` 84,202、`FileOutputStream` 86,204、`mkdirs` 83,102,201、`move` 90,159,218 | `delete` 93,105,137,138,153,220 |
| `libraries/reader/app/src/main/java/io/legado/app/help/bookmark/BookmarkExporter.kt:41` | — | `openOutputStream` 41 | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/CoverFileCache.kt:8` | `cacheDir` 25,38,51,60,109,110,122、`filesDir` 8,24,26 | `mkdirs` 26,110、`renameTo` 89,91、`writeBytes` 88、`writeText` 76,98 | `delete` 90,128、`deleteRecursively` 109 |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/CoverInterceptor.kt:220` | `cacheDir` 220,222、`filesDir` 222,224 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaImageDimensions.kt:35` | `createTempFile` 36 | `createTempFile` 36、`mkdirs` 35、`move` 46、`outputStream` 45 | `delete` 48 |
| `libraries/reader/app/src/main/java/io/legado/app/help/coil/MangaPreviewCache.kt:19` | `cacheDir` 19 | `outputStream` 51、`writeText` 54 | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/AtomicTextFileStore.kt:24` | — | `FileOutputStream` 97、`mkdirs` 24、`move` 33,37,41,91,122,127,132,134,136 | `delete` 73,106,112,123,140,142 |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/BubbleDirectoryTransaction.kt:19` | — | `move` 19,23,43,57,58 | `delete` 84、`deleteRecursively` 82 |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/BubblePackageArchive.kt:32` | — | `FileOutputStream` 62、`mkdirs` 32,54,58 | `deleteRecursively` 95 |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/BubblePackageManager.kt:53` | — | `copyTo` 297、`FileOutputStream` 297,307、`mkdirs` 53,154,204,234,322,442,497、`writeText` 334 | `delete` 180,280,300,309、`deleteRecursively` 423 |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/ThemeConfigStore.kt:39` | `filesDir` 39 | — | `delete` 184,190 |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/ThemeImportExport.kt:171` | `filesDir` 171,178,185,194,200、`getExternalFilesDir` 171,178,200 | `FileOutputStream` 211、`mkdirs` 173,180,186,195,202 | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/ThemePackageManager.kt:88` | `cacheDir` 114、`filesDir` 310,756,763,765、`getExternalFilesDir` 756 | `copyTo` 772,1090,1098、`FileOutputStream` 606,924,1097、`mkdirs` 228,356,359,605,678,767,905,921,923,1096、`openOutputStream` 88,394、`renameTo` 378、`writeText` 679 | `delete` 255,382、`deleteRecursively` 189,284,375,380,385 |
| `libraries/reader/app/src/main/java/io/legado/app/help/CrashHandler.kt:184` | `externalCacheDir` 188,204 | `writeText` 184,196 | `delete` 192 |
| `libraries/reader/app/src/main/java/io/legado/app/help/DirectLinkUpload.kt:86` | `cacheDir` 86,91,95 | — | `delete` 62 |
| `libraries/reader/app/src/main/java/io/legado/app/help/FontLoader.kt:38` | `getExternalFilesDir` 38 | `mkdirs` 110、`outputStream` 126 | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:81` | `cacheDir` 81,152,179、`filesDir` 187 | — | `delete` 190,193 |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt:674` | — | `copyTo` 674 | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/JsExtensions.kt:459` | `cacheDir` 726 | `copyTo` 460,908、`outputStream` 459、`writeBytes` 494 | `delete` 455,463,763,830、`deleteFile` 761 |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/BgmPoolStore.kt:128` | — | `copyTo` 144、`mkdirs` 128、`outputStream` 144 | `delete` 119,121,122,148 |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/BgmPoolTransfer.kt:134` | `cacheDir` 198、`CreateDocument` 134 | `copyTo` 232,287,403、`FileOutputStream` 286、`mkdirs` 217,271,285 | `delete` 236、`deleteRecursively` 265 |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt:96` | `filesDir` 96,108 | `copyTo` 100、`mkdirs` 96、`outputStream` 100 | `delete` 111 |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastTransfer.kt:18` | `CreateDocument` 18 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoiceAudition.kt:32` | `cacheDir` 32 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/CloudTtsAudioSynthesizer.kt:39` | — | `mkdirs` 39,94、`writeBytes` 40,95 | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/HttpTtsAudioSynthesizer.kt:31` | — | `mkdirs` 31、`outputStream` 34 | `delete` 46 |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:18` | `externalCacheDir` 22、`filesDir` 18,84 | `copyTo` 109、`mkdirs` 98 | `delete` 102,137,140,141,147,153 |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/SystemTtsFileSynthesizer.kt:67` | — | `mkdirs` 67 | `delete` 68 |
| `libraries/reader/app/src/main/java/io/legado/app/help/RuleBigDataHelp.kt:61` | — | `writeText` 61,64,95,98,123,126,130 | `delete` 23,27,31,38,42,46,58,91,120 |
| `libraries/reader/app/src/main/java/io/legado/app/help/storage/Backup.kt:62` | `filesDir` 62、`getExternalFilesDir` 335 | `copyTo` 419,430、`createFile` 413、`FileOutputStream` 429、`mkdirs` 380、`openOutputStream` 415、`outputStream` 398、`writeText` 200,233,241,245,251,256,261,313 | `clearCache` 435、`delete` 156,324,325,355,356,377,388,412,436,437 |
| `libraries/reader/app/src/main/java/io/legado/app/help/storage/BackupConfig.kt:41` | `filesDir` 41,48,55,62 | `writeText` 136,141,483,488 | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/storage/Restore.kt:325` | `cacheDir` 325 | `mkdirs` 426,428,452,453 | `delete` 98,148、`deleteRecursively` 443,468 |
| `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetLoader.kt:53` | `cacheDir` 55、`getDir` 53 | `createNewFile` 224、`FileOutputStream` 225,317、`mkdirs` 223,310,312 | `delete` 144,160,201,235,279、`deleteOnExit` 204,236,281 |
| `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:363` | — | `copyTo` 364、`FileOutputStream` 363 | `delete` 465 |
| `libraries/reader/app/src/main/java/io/legado/app/model/ImageProvider.kt:152` | — | `copyTo` 153、`FileOutputStream` 152 | `delete` 173,204 |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:254` | — | `FileOutputStream` 254 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:600` | — | `copyTo` 604,612、`createFile` 600、`FileOutputStream` 611、`openOutputStream` 603 | `clearCache` 542、`delete` 544,549,551 |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:319` | — | `FileOutputStream` 319 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt:90` | — | `FileOutputStream` 202、`openFileDescriptor` 90 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt:80` | — | `writeBytes` 80 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/SharedJsScope.kt:25` | `cacheDir` 25 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/service/DownloadService.kt:107` | `DIRECTORY_DOWNLOADS` 107 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt:315` | — | `bufferedWriter` 315、`openOutputStream` 315,487,951 | `delete` 311,472,924 |
| `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:339` | `cacheDir` 339,341,346,1290、`externalCacheDir` 339,341,346,1290 | `copyTo` 1808,1857、`mkdirs` 1855、`outputStream` 1808,1886、`renameTo` 1856、`writeText` 1310,1312 | `delete` 743,1851,1858,1878,1898,1917,1946,2130 |
| `libraries/reader/app/src/main/java/io/legado/app/service/VideoFloatingWindow.kt:120` | — | `move` 120 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/about/AboutViewModel.kt:116` | `cacheDir` 202,203,204,205,207、`externalCacheDir` 116,139 | `copyTo` 212,224,232、`openOutputStream` 211,223、`outputStream` 232 | `delete` 118,124,209,214,220 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/FileAssociationActivity.kt:261` | — | `copyTo` 267,285、`createFile` 261、`FileOutputStream` 284、`openOutputStream` 266 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/OnLineImportViewModel.kt:82` | — | `copyTo` 121、`outputStream` 82,119 | `delete` 83 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/bookmark/AllBookmarkViewModel.kt:236` | — | `openOutputStream` 236 | `delete` 156 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/group/GroupEditSheet.kt:131` | — | `copyTo` 132、`FileOutputStream` 131 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/edit/BookInfoEditViewModel.kt:238` | — | `copyTo` 239,247、`FileOutputStream` 238、`renameTo` 246 | `delete` 245,248 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/knowledge/CharacterAvatarImage.kt:70` | `filesDir` 70,85 | `mkdirs` 70、`outputStream` 72 | `delete` 90 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreen.kt:1390` | — | `move` 1390,1453 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt:765` | — | `move` 765 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/BookmarkBadgeDelegate.kt:68` | `filesDir` 68 | `copyTo` 70、`outputStream` 70 | `delete` 56 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/config/SvgPathParser.kt:47` | — | `moveTo` 47,61 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/config/WaveUnderlineSpan.kt:64` | — | `moveTo` 64 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2943` | — | `move` 2943 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:341` | `CreateDocument` 341,1164,1170 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:928` | — | `move` 928 | `clearCache` 1117,2363、`delete` 1010,2247 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadButtonConfigDelegate.kt:133` | `filesDir` 133 | `copyTo` 136、`mkdirs` 134、`outputStream` 136 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadHighlightRuleDelegate.kt:361` | — | `bufferedWriter` 362、`openOutputStream` 361 | `delete` 132 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadReplaceRuleDelegate.kt:60` | — | `move` 60 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadStyleDelegate.kt:186` | `cacheDir` 214 | `mkdirs` 214、`openOutputStream` 186,314、`writeBytes` 216 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/HighlightRuleEditSheet.kt:236` | `filesDir` 244、`MediaStore` 236 | `copyTo` 269、`mkdirs` 245、`outputStream` 268 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderBookSheet.kt:157` | `CreateDocument` 157 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cache/TtsCacheViewModel.kt:30` | `cacheDir` 30、`externalCacheDir` 30 | `writeText` 216 | `delete` 169,182,184、`deleteFile` 47,165 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/BgmPoolContract.kt:159` | `CreateDocument` 159,176 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/BgmPoolScreen.kt:152` | `CreateDocument` 152 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/BgmPoolViewModel.kt:494` | `CreateDocument` 603 | `openOutputStream` 494 | `delete` 409 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/MultiRoleRuleViewModel.kt:468` | — | `openOutputStream` 468 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/RegexCastRuleScreen.kt:133` | `CreateDocument` 133 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/RegexCastRuleViewModel.kt:207` | — | `openOutputStream` 207 | `delete` 97 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectScreen.kt:114` | `CreateDocument` 114 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectViewModel.kt:85` | — | `openOutputStream` 85 | `delete` 59 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoicePoolScreen.kt:139` | `CreateDocument` 139 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cloudtts/CloudTtsViewModel.kt:552` | `cacheDir` 552,588 | `openOutputStream` 1141 | `delete` 1159 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt:237` | `CreateDocument` 237 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceViewModel.kt:650` | — | `bufferedWriter` 650、`openOutputStream` 650 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/rule/TxtRuleScreen.kt:169` | `CreateDocument` 169 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/TocScreen.kt:151` | `CreateDocument` 151 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigRouteScreen.kt:33` | `CreateDocument` 33 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigViewModel.kt:94` | — | `copyTo` 97、`openOutputStream` 94 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/downloadCacheConfig/DownloadCacheConfigViewModel.kt:104` | `cacheDir` 104、`externalCacheDir` 105 | — | `delete` 104、`deleteRecursively` 105 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/OtherConfigViewModel.kt:399` | `cacheDir` 490,491,492,493,498、`externalCacheDir` 399,421 | `copyTo` 496,503,515、`openOutputStream` 502,514、`outputStream` 496 | `delete` 401,406,500,505,511 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeConfig/MainNavigationSettingsSheet.kt:52` | — | `move` 52,157 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeConfig/ThemeConfigRouteScreen.kt:53` | `filesDir` 53 | `mkdirs` 53、`outputStream` 62 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeConfig/ThemeConfigViewModel.kt:225` | `filesDir` 225,228,607 | `copyTo` 572、`FileOutputStream` 495,563、`mkdirs` 607、`renameTo` 571 | `delete` 223,229,383,533,570,573,577,615、`deleteRecursively` 225 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeManage/ThemeManageRouteScreen.kt:33` | `CreateDocument` 33 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/dict/rule/DictRuleScreen.kt:159` | `CreateDocument` 159 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/highlightTagRule/HighlightTagRuleScreen.kt:158` | `CreateDocument` 158 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/login/SourceLoginJsExtensions.kt:82` | `cacheDir` 82 | — | `delete` 84 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:387` | `CreateDocument` 387 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt:1122` | — | `move` 1122 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/GroupManageSheet.kt:110` | — | `move` 110,239 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/manage/SetDetailPage.kt:88` | — | `move` 88,124 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/manage/SetListPage.kt:52` | — | `move` 52,79 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/manage/SourceBrowseDetailPage.kt:124` | — | `move` 124,165 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:1792` | `CreateDocument` 1792 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleScreen.kt:163` | `CreateDocument` 163 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/manage/RssSourceScreen.kt:146` | `CreateDocument` 146 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/manage/RssSourceViewModel.kt:363` | `filesDir` 363 | `writeText` 366 | `delete` 364 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeComponents.kt:76` | `cacheDir` 76 | `copyTo` 78、`outputStream` 78 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/FontSelectGrid.kt:307` | — | `openFileDescriptor` 307 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/AnimatedPlayPauseButton.kt:126` | — | `moveTo` 126,145 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/text/HtmlContent.kt:507` | — | `appendText` 507,533,546,582,602 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/BottomWebViewDialog.kt:618` | — | `writeBytes` 618 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/dialog/PhotoDialog.kt:92` | `MediaStore` 92 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/image/ArcView.kt:50` | — | `moveTo` 50,57 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/image/CoverImageView.kt:117` | — | `moveTo` 117 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/image/FilletImageView.kt:81` | — | `moveTo` 81 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/text/BevelLabelView.kt:204` | — | `moveTo` 204,213,232,242,264,273,295,304 | — |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:24` | `cacheDir` 24,38,41,41,47,52,54,55,70,70,71,73,634,656,713,725、`filesDir` 41 | `mkdirs` 70、`writeBytes` 236、`writeText` 94 | `delete` 718,728,766、`removeNext` 679,689,740 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/CollectionExtensions.kt:62` | — | `move` 62 | — |
| `libraries/reader/app/src/main/java/io/legado/app/utils/compress/LibArchiveUtils.kt:250` | — | `createNewFile` 262、`mkdirs` 250,258 | — |
| `libraries/reader/app/src/main/java/io/legado/app/utils/compress/ZipUtils.kt:71` | — | `copyTo` 188,264、`createNewFile` 259,380、`FileOutputStream` 71,97,156,263、`mkdirs` 250,255,372 | — |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:342` | `cacheDir` 342,394、`createTempFile` 343、`externalCacheDir` 394、`filesDir` 391、`getExternalFilesDir` 391 | `createTempFile` 343、`mkdirs` 342、`outputStream` 344 | — |
| `libraries/reader/app/src/main/java/io/legado/app/utils/DocumentUtils.kt:24` | — | `createDirectory` 31、`createFile` 24 | `delete` 13,15 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/FileDocExtensions.kt:306` | — | `bufferedWriter` 426、`copyTo` 349、`createFile` 424、`openOutputStream` 306,347,390,391,425、`outputStream` 307、`writeBytes` 400,401、`writeText` 338,340,342,395,396 | `delete` 354,356,358,437 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/FileExtensions.kt:39` | — | `bufferedWriter` 77、`createNewFile` 39,49,52、`FileOutputStream` 87、`mkdirs` 47,59,68、`outputStream` 77,86 | `delete` 51,66,82 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/FileUtils.kt:25` | `filesDir` 786,787,792、`getExternalStorageDirectory` 129 | `appendText` 556、`copyTo` 33,402,543、`createNewFile` 77,93,96,512,539,561、`FileOutputStream` 399,514,542、`FileWriter` 563、`mkdirs` 62,407,511,538,686、`move` 422,423,429、`renameTo` 41,368,444、`writeBytes` 496,506、`writeText` 25,494 | `delete` 44,95,337,349,369,376,380 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ImageSaveUtils.kt:7` | `MediaStore` 7,32,50,51,54,55,59,63,70,72 | `openOutputStream` 63 | `delete` 80 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/LogUtils.kt:63` | `externalCacheDir` 63 | — | `delete` 69 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/RealPathUtil.kt:11` | `cacheDir` 133、`getExternalStorageDirectory` 39,77,100、`MediaStore` 11,56,60,64,107 | `copyTo` 140、`FileOutputStream` 139、`openFileDescriptor` 136 | — |
| `libraries/reader/app/src/main/java/io/legado/app/utils/StringUtils.kt:372` | — | `copyTo` 372 | — |
| `libraries/reader/app/src/main/java/io/legado/app/utils/TTSCacheUtils.kt:9` | `cacheDir` 9、`externalCacheDir` 9 | — | `delete` 11,13 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/UriExtensions.kt:178` | — | `FileOutputStream` 262、`openFileDescriptor` 282,313、`openOutputStream` 183,256、`outputStream` 249、`writeBytes` 178,192,201,204,212,217、`writeText` 200 | — |
| `libraries/reader/app/src/main/java/io/legado/app/web/KtorServer.kt:68` | `cacheDir` 68 | `copyTo` 143、`outputStream` 77 | `delete` 111,119 |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/browsersupport/NavigationHistory.java:152` | — | `move` 152,153,159 | — |
| `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/util/zip/AndroidZipFile.java:109` | — | `RandomAccessFile` 109 | — |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/domain/UmdChapters.java:81` | — | `writeBytes` 81,86,88,90,101,103,105,147,153,161,162,164,169 | — |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/domain/UmdCover.java:80` | — | `writeBytes` 80,82,84 | — |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/domain/UmdEnd.java:16` | — | `writeBytes` 16 | — |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/domain/UmdHeader.java:55` | — | `writeBytes` 55,57,59,77 | — |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/tool/UmdUtils.java:97` | — | `FileOutputStream` 97 | — |
| `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/tool/WrapOutputStream.java:40` | — | `writeBytes` 40,44 | — |
| `libraries/reader/modules/web/scripts/sync.js:39` | — | `mkdir` 39、`mkdtemp` 43 | — |
| `libraries/reader/modules/web/scripts/sync.test.mjs:9` | — | `copyFile` 18、`mkdir` 14,15,16,50、`mkdtemp` 9、`writeFile` 17,19,20,21,30,51 | `unlink` 42 |
| `libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerServerManager.kt:170` | — | `FileOutputStream` 175、`mkdirs` 170 | — |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/AppStudioHtmlStore.kt:38` | `filesDir` 38 | `copyTo` 58、`mkdirs` 39,51,57,65、`writeText` 66 | `deleteRecursively` 107 |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/AppStudioProjects.kt:44` | `cacheDir` 44、`createTempFile` 44 | `createTempFile` 44、`outputStream` 48 | `delete` 61 |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt:105` | `cacheDir` 105、`filesDir` 1330 | `copyTo` 1332、`mkdirs` 106,438,1330、`writeText` 109,441 | `delete` 184,962,1036,1104,1215、`deleteRecursively` 131,1000,1035,1214 |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppBuildBridge.kt:36` | `cacheDir` 36 | `copyTo` 50,55、`mkdirs` 42,44,49、`outputStream` 50,55 | `deleteRecursively` 59,172,245 |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppBuildSessionManager.kt:364` | `filesDir` 364,377、`getExternalFilesDir` 372 | `mkdirs` 375,377 | — |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppContext.kt:24` | `cacheDir` 27、`codeCacheDir` 29、`externalCacheDir` 33、`filesDir` 26、`getCacheDir` 27、`getCodeCacheDir` 29、`getDir` 34,34、`getExternalCacheDir` 33、`getExternalFilesDir` 30,30、`getFilesDir` 26、`getNoBackupFilesDir` 28、`noBackupFilesDir` 28 | `mkdirs` 24,31 | — |
| `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaShapes.kt:31` | — | `moveTo` 31,120 | — |
| `libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/engine/GeckoViewEngine.kt:550` | `cacheDir` 1654,1715,1759,1789,2445、`filesDir` 550,658 | `writeText` 590 | `clearCache` 2449、`deleteRecursively` 660 |
| `libraries/webtoapp/upstream/app/src/main/assets/sample_projects/nodejs-express-ar/server.js:11` | — | `writeFileSync` 11 | — |
| `libraries/webtoapp/upstream/app/src/main/assets/sample_projects/nodejs-express-en/server.js:20` | — | `writeFileSync` 20 | — |
| `libraries/webtoapp/upstream/app/src/main/assets/sample_projects/nodejs-express/server.js:21` | — | `writeFileSync` 21 | — |
| `libraries/webtoapp/upstream/app/src/main/assets/sample_projects/nodejs-koa-ar/server.js:8` | — | `writeFileSync` 8 | — |
| `libraries/webtoapp/upstream/app/src/main/assets/sample_projects/nodejs-koa-en/server.js:11` | — | `writeFileSync` 11 | — |
| `libraries/webtoapp/upstream/app/src/main/assets/sample_projects/nodejs-koa/server.js:18` | — | `writeFileSync` 18 | — |
| `libraries/webtoapp/upstream/app/src/main/cpp/perf_engine.c:479` | — | `fopen` 479 | — |
| `libraries/webtoapp/upstream/app/src/main/cpp/sys_optimizer.c:61` | — | `fopen` 61,193,203 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/adblock/AdBlocker.kt:1454` | `filesDir` 1454,2525,2548,2570,2586 | `writeText` 2526,2549 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/adblock/AdBlockFilterCache.kt:24` | `cacheDir` 24,25,26,48,50,51,94,95,96,117,118,161,281,282,283、`filesDir` 24,48,62,73,85,94,117,180,261,266,273,281 | `FileOutputStream` 120、`mkdirs` 48,62,117、`writeText` 50,51,63,161 | `clearCache` 271、`delete` 85,95,96,191,261,266、`deleteRecursively` 273 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/export/SaveSessionAsModuleUseCase.kt:240` | — | `copyTo` 241、`mkdirs` 240 | `deleteRecursively` 209,225,229 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/files/ProjectFileManager.kt:14` | `filesDir` 14 | `copyTo` 62,281,301、`createNewFile` 283、`mkdirs` 15,21,33,46,60,279,300、`outputStream` 62、`writeBytes` 43,47、`writeText` 30,34 | `delete` 65,210,213,302,306,307、`deleteRecursively` 27,291 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/plan/PlanManager.kt:31` | — | `mkdirs` 31 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/skill/AgentSkillLibrary.kt:42` | — | `mkdirs` 42、`startWrite` 44 | `delete` 56 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/EditFileTool.kt:71` | — | `writeText` 71 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/imagery/GenerateImageTool.kt:115` | — | `writeBytes` 115 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/ReadAppFileTool.kt:59` | `filesDir` 59 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/tool/builtin/WriteFileTool.kt:40` | — | `writeText` 40 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/ModelsDevRepository.kt:116` | `cacheDir` 116,116,130,157,248 | `mkdirs` 116、`writeText` 137 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildCache.kt:82` | `filesDir` 82 | `copyTo` 257、`mkdirs` 82,253,296、`writeText` 265 | `delete` 271,272、`deleteRecursively` 282,295,361 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt:55` | `cacheDir` 252,646,2677,3247、`createTempFile` 3247、`filesDir` 59,61,629,635,700,703,849,883,1168,1874,2589,4136,4138,4223、`getExternalFilesDir` 55,4133 | `copyTo` 963,1404,3114、`createTempFile` 3247、`FileOutputStream` 1530、`mkdirs` 58,61,252,257,3111,4136,4140、`outputStream` 3114,3250 | `delete` 280,301,541,542,1017,1242,1284,1357,2439,3257,4119,4120,4124,4125、`deleteRecursively` 278 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkExportPreflight.kt:145` | `filesDir` 145,149 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkTemplate.kt:125` | `cacheDir` 125 | `mkdirs` 128 | `clearCache` 230、`delete` 231 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/BuildLogger.kt:11` | `filesDir` 15,17、`getExternalFilesDir` 11 | `appendText` 151、`mkdirs` 14,17 | `delete` 167 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/BuildMetadataWriter.kt:76` | — | `writeText` 76 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ElfAligner16k.kt:47` | — | `copyTo` 49、`mkdirs` 47,74,88,100、`writeBytes` 89,101 | `delete` 80,85 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/GodotAndroidExport.kt:28` | `cacheDir` 77、`createTempFile` 85、`filesDir` 28 | `copyTo` 64,72、`createTempFile` 85、`mkdirs` 78、`outputStream` 94、`renameTo` 112 | `delete` 115 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/JarSigner.kt:268` | `filesDir` 268,283,448,449,458,463,476,566,579,596,889,901,908,909,910,918,999,1004,1005,1006,1079,1080,1081,1082,1096,1097,1235,1237,1506,1507,1508,1509,1510 | `copyTo` 890、`FileOutputStream` 743,902,1000,1064、`mkdirs` 1277、`writeText` 283,585,606,908,909,913,1004,1005 | `delete` 509,521,532,915,1006,1079,1080,1081,1082,1237,1283,1336,1360,1506,1507,1508,1509,1510 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/Mp4FastStart.kt:24` | `createTempFile` 49 | `createTempFile` 49、`outputStream` 51、`RandomAccessFile` 24 | `delete` 71 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/PerAppSigningIdentity.kt:129` | `filesDir` 129,137,150,159 | `startWrite` 167 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ShellTemplateProvider.kt:51` | `cacheDir` 51,51,71,72 | `copyTo` 85、`FileOutputStream` 84、`mkdirs` 51、`writeText` 88 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ZipAligner.kt:52` | — | `FileOutputStream` 284、`RandomAccessFile` 264,343,367、`renameTo` 52 | `delete` 51,58,63 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ZipUtils.kt:115` | — | `copyTo` 115,128,151,159 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/app/ProjectDirCleaner.kt:17` | `filesDir` 17,28,38,45,48,91,113 | — | `deleteRecursively` 51 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appmodifier/AppCloner.kt:65` | `cacheDir` 66、`getExternalFilesDir` 65 | `FileOutputStream` 442、`mkdirs` 65,66 | `delete` 294,295,353,363 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/appmodifier/PayloadIntegrity.kt:53` | `filesDir` 53 | `openFileOutput` 60 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/backup/DataBackupManager.kt:227` | `cacheDir` 1428、`createTempFile` 1428、`externalFilesDir` 1102,1103,1106,1393,1395、`filesDir` 227,903,937,956,1092,1098,1114,1122,1331,1332,1333,1334,1335,1336,1337,1338,1339,1340,1341,1342,1343,1388,1389,1401,1416,1422、`getExternalFilesDir` 1102,1393 | `copyTo` 381,1353,1353,1431,1431,1469、`createTempFile` 1428、`FileOutputStream` 1352,1430、`mkdirs` 903,1346,1350,1455、`openOutputStream` 356、`writeBytes` 904,905,1459,1463、`writeText` 1467 | `delete` 919,1438,1451,1475,1481、`deleteRecursively` 939 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/backup/LegacySourceBundleImporter.kt:25` | `cacheDir` 25、`filesDir` 96,106,119,227 | `copyTo` 42,49,58,65,124,230、`FileOutputStream` 49,58,65、`mkdirs` 25,48,57,106,119,227 | `deleteRecursively` 87 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/BgmPlayer.kt:305` | `cacheDir` 305 | `copyTo` 311、`outputStream` 310 | `delete` 340 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/OnlineMusicDownloader.kt:72` | — | `FileOutputStream` 110、`writeText` 72 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/download/DependencyDownloadEngine.kt:307` | — | `FileOutputStream` 307,310、`renameTo` 399 | `delete` 372,390,453,461,496 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/download/EngineFileManager.kt:28` | `filesDir` 28,30 | `mkdirs` 30,34 | `deleteRecursively` 93 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/download/GeckoEngineDownloader.kt:68` | `cacheDir` 68 | `copyTo` 288,294、`FileOutputStream` 234,287,293 | `delete` 118,124,145,243 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/GeckoRuntimeProvisioner.kt:165` | — | `copyTo` 166,198,204、`outputStream` 189、`renameTo` 165、`writeText` 169 | `delete` 167,174 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/GeckoUploadMaterializer.kt:82` | — | `copyTo` 87、`FileOutputStream` 87、`mkdirs` 82 | `delete` 55,76 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/errorpage/ErrorPageFile.kt:10` | `cacheDir` 10,11,24,25 | `mkdirs` 12、`writeText` 15 | `delete` 19,32、`prune` 16,27 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/errorpage/ErrorPageGames.kt:162` | — | `move` 162,162,165,165,166,166,169、`moveTo` 186,187,188,189,194,254,278 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/errorpage/ErrorPageManager.kt:851` | — | `writeText` 851 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/export/AppExporter.kt:242` | `DIRECTORY_DOCUMENTS` 275,277、`getExternalFilesDir` 275、`getExternalStoragePublicDirectory` 277 | `FileOutputStream` 255、`mkdirs` 242 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/export/AppSourcePackager.kt:36` | `cacheDir` 36、`filesDir` 117,355 | `copyTo` 69、`FileOutputStream` 42、`mkdirs` 36、`renameTo` 68 | `delete` 65,70,74 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionResourceLoader.kt:65` | `filesDir` 65 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionRuntime.kt:456` | `DIRECTORY_DOWNLOADS` 456 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ExtensionFileManager.kt:36` | `cacheDir` 47、`filesDir` 36,51,55 | `copyTo` 119,406、`FileOutputStream` 118,603、`mkdirs` 36,42,47,51,55,261,281,403,405、`outputStream` 188、`RandomAccessFile` 598、`renameTo` 354,355,361、`writeBytes` 265、`writeText` 481,518,524 | `delete` 121,129,157,612、`deleteRecursively` 315,326,351,352,354,358,360,365,367,560,570,581 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ExtensionResourceInterceptor.kt:174` | `filesDir` 174,212,223 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/GitHubRepoFetcher.kt:131` | `cacheDir` 131、`filesDir` 160 | `FileOutputStream` 134,199、`mkdirs` 164,196,198 | `delete` 99,102,152、`deleteRecursively` 163,219,228,232 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt:65` | `filesDir` 65,150 | `copyTo` 134、`mkdirs` 84,139、`outputStream` 133、`writeText` 89 | `deleteRecursively` 83,152 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoArchive.kt:26` | — | `RandomAccessFile` 26 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoBuildEnvironment.kt:211` | `filesDir` 211 | `copyTo` 377、`mkdirs` 356 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoDependencyManager.kt:30` | `cacheDir` 149、`filesDir` 30,34,148 | `copyTo` 187、`mkdirs` 30,257、`writeText` 258 | `clearCache` 224,227、`deleteRecursively` 225,226 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoDirectBuilder.kt:112` | — | `copyTo` 133,143、`mkdirs` 112,116,128,142,159,693、`writeText` 144,403,413,573 | `deleteRecursively` 692 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoRuntime.kt:57` | `filesDir` 57,160 | `copyTo` 357、`mkdirs` 57,343,356 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/golang/GoToolchainManager.kt:77` | `cacheDir` 117,144,150,317、`externalCacheDir` 125,143、`filesDir` 77,316 | `copyTo` 440、`FileOutputStream` 440、`mkdirs` 77,83,92,95,98,102,134,135,143,144,165,241,389,420,424,439 | `clearCache` 209、`delete` 249,279、`deleteRecursively` 112,152,162,210,277 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/files/FileLibraryDocumentsProvider.kt:29` | `filesDir` 29、`getExternalFilesDir` 29 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/host/files/ManagedFileLibrary.kt:30` | `createTempFile` 167、`filesDir` 30,30,35 | `copyTo` 153,156,162、`createTempFile` 167、`mkdir` 130,152,169,252、`mkdirs` 166、`outputStream` 162、`renameTo` 180 | `delete` 169,183,194,198、`deleteRecursively` 174 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/iconeditor/MaterialIconArtwork.kt:91` | — | `moveTo` 91 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/image/OptimizedImageLoader.kt:51` | `cacheDir` 51 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/HtmlProjectOptimizer.kt:245` | — | `copyTo` 245、`writeText` 318,336 | `delete` 246,249,254 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/LinuxEnvironmentManager.kt:129` | `cacheDir` 215,341,341,342,343,344、`filesDir` 191,375 | `mkdirs` 129 | `clearCache` 338,340、`deleteRecursively` 128,344 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/LocalBuildEnvironment.kt:43` | `cacheDir` 55,374,677,789、`createTempFile` 179,789、`filesDir` 43,53,537,542 | `copyTo` 833,854、`createTempFile` 179,789、`FileOutputStream` 854、`mkdirs` 43,45,47,49,51,53,55,178,787,839,851,853、`outputStream` 833、`renameTo` 196、`writeText` 197 | `clearCache` 755、`delete` 202,807、`deleteRecursively` 751,752,760,788 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/NativeNodeEngine.kt:48` | `cacheDir` 193、`filesDir` 48,192 | `copyTo` 155、`FileOutputStream` 154,262、`mkdirs` 69,259、`renameTo` 135 | `delete` 142,143、`deleteRecursively` 278 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/NodeProjectBuilder.kt:76` | — | `copyTo` 219、`mkdirs` 76,204,216,218 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/PerformanceOptimizerApk.kt:64` | `cacheDir` 65、`getCacheDir` 64,152 | `copyTo` 129、`mkdirs` 65、`writeText` 155 | `delete` 130,133,137,158,161,163 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/PureBuildEngine.kt:150` | — | `copyTo` 233,420,428,445、`mkdirs` 150,205,436,444、`writeText` 222,402 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/linux/StaticExecProcess.kt:68` | — | `FileOutputStream` 68 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/logging/AppLogger.kt:105` | `filesDir` 105 | `FileWriter` 483,500、`mkdirs` 106 | `delete` 534 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/market/ModuleMarketRepository.kt:75` | `cacheDir` 75,76,353,364,371,382,389 | `mkdirs` 76、`writeText` 364,382 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeDependencyManager.kt:80` | `filesDir` 80,152 | `copyTo` 196,238,377,784、`FileOutputStream` 376、`mkdirs` 80,89,152,375、`RandomAccessFile` 467、`renameTo` 782、`writeBytes` 781、`writeText` 108 | `clearCache` 295、`delete` 352,785、`deleteRecursively` 296 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:279` | `filesDir` 363 | `copyTo` 288,331,373,397、`mkdirs` 279,287,314,328,365、`outputStream` 330、`renameTo` 393 | `deleteRecursively` 277,312,364,399,402 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeService.kt:257` | `cacheDir` 407、`filesDir` 406 | `writeText` 257 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/perf/SystemPerfOptimizer.kt:226` | `cacheDir` 226,226,227 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/php/PhpAppRuntime.kt:61` | `cacheDir` 153,366、`filesDir` 61,152,367,444 | `copyTo` 290,452、`mkdirs` 61,277,289,368,446 | `deleteRecursively` 445 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/php/PhpServerLaunch.kt:45` | `cacheDir` 45,47 | `copyTo` 50,53、`outputStream` 50、`renameTo` 52 | `delete` 58 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/AabExportCoordinator.kt:24` | `getExternalFilesDir` 24 | `mkdirs` 25 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/AabExporter.kt:43` | `cacheDir` 45 | `mkdirs` 43 | `delete` 46,101 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/AabSigner.kt:39` | `createTempFile` 131、`noBackupFilesDir` 127,130 | `copyTo` 105、`createTempFile` 131、`FileOutputStream` 51、`mkdirs` 39,130 | `delete` 40,115,151 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/playstore/aab/ApkToAabAssembler.kt:41` | — | `copyTo` 296、`FileOutputStream` 58、`mkdirs` 41 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginConfigStore.kt:29` | `filesDir` 29 | `mkdirs` 29、`writeText` 80 | `delete` 64 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginImporter.kt:296` | `cacheDir` 296、`filesDir` 302 | `copyTo` 306,323、`outputStream` 298 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginMigrator.kt:206` | `filesDir` 206,207,208,323,343 | `copyTo` 287、`mkdirs` 268,286,296、`renameTo` 365、`writeText` 277,278,297,300,359 | `deleteRecursively` 267,364 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginStore.kt:88` | `filesDir` 88,90 | `mkdirs` 88,683,870,873、`renameTo` 857,879,882,883,889、`writeText` 233,672,684 | `deleteRecursively` 616,848,856,872,878,886,888 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/ElfInterpPatcher.kt:30` | `filesDir` 30 | `RandomAccessFile` 80,137 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/PythonDependencyCache.kt:44` | — | `mkdirs` 51、`renameTo` 55,56,57、`writeText` 44 | `deleteRecursively` 62 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/PythonDependencyManager.kt:154` | `cacheDir` 420,670,670,672,860、`createTempFile` 502、`filesDir` 154,162,859 | `copyTo` 1009,1028,1030,1086,1153,1174、`createTempFile` 502、`FileOutputStream` 1085,1152、`mkdirs` 154,158,162,468,782,1026,1084,1149,1151,1173、`writeText` 469,472,503,673 | `clearCache` 959、`delete` 439,1046,1096、`deleteRecursively` 762,772,781,960 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/PythonRuntime.kt:59` | `cacheDir` 192,600、`filesDir` 59,191,417,599 | `copyTo` 427,451,473,514、`mkdirs` 59,419,441,450,463,472,489,510、`outputStream` 513、`writeText` 678 | `deleteRecursively` 418 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:53` | `filesDir` 53,279 | `copyTo` 113,236,270、`mkdirs` 70,117,234,268、`outputStream` 112,236,270、`writeText` 76 | `deleteRecursively` 69,281 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt:52` | `filesDir` 52,111 | `mkdirs` 72、`writeText` 101 | `delete` 95、`deleteRecursively` 71,98,111 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/scraper/StaticAssetScraper.kt:145` | — | `mkdirs` 145,215、`writeBytes` 216、`writeText` 315 | `deleteRecursively` 144 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/scraper/WebsiteScraper.kt:21` | `filesDir` 21,772,793,800 | `mkdirs` 158,384、`writeBytes` 385、`writeText` 574 | `deleteRecursively` 307,795,802 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/script/UserScriptStorage.kt:19` | `filesDir` 19 | `mkdirs` 20、`writeText` 44 | `delete` 101,116 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/share/SharedContentInbox.kt:23` | `cacheDir` 23,45 | `FileOutputStream` 383、`mkdirs` 378,610、`RandomAccessFile` 237、`writeText` 627 | `delete` 282,283,346,400,562,603、`prune` 292 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/share/ShareReceiveContract.kt:22` | `cacheDir` 22 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/shell/ShellLogger.kt:46` | `filesDir` 51、`getExternalFilesDir` 46 | `FileWriter` 178,204,236、`mkdirs` 55、`writeText` 154,266 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/shell/ShellServerLauncher.kt:60` | `filesDir` 60,132,186,256,301 | `copyTo` 119、`mkdirs` 117、`outputStream` 119 | `deleteRecursively` 65,105,141,195,265,310 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/stats/WebsiteScreenshotService.kt:46` | `filesDir` 46 | `FileOutputStream` 269、`mkdirs` 46 | `delete` 282,286 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/update/ApkUpdateInstaller.kt:71` | `filesDir` 72、`getExternalFilesDir` 71 | `FileOutputStream` 210、`mkdirs` 72,73 | `delete` 129,194 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/CameraCaptureIntents.kt:8` | `MediaStore` 8,30 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/CronetDependencyManager.kt:42` | `cacheDir` 75、`filesDir` 42 | `copyTo` 128,136、`mkdirs` 42,47,107、`outputStream` 127、`renameTo` 135 | `clearCache` 61、`delete` 98,113,131,134,137、`deleteRecursively` 62 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/DownloadBridge.kt:589` | `cacheDir` 589,689、`DIRECTORY_DOWNLOADS` 1020,1092,1190,1306、`filesDir` 1020,1093,1191、`getExternalFilesDir` 1020,1092,1190、`getExternalStoragePublicDirectory` 1306、`MediaStore` 987,1056 | `copyTo` 693,731,981,1008,1035,1244,1253、`createFile` 1294、`FileOutputStream` 591,692,1007,1034,1080,1110,1230,1252、`mkdirs` 994,1021,1066,1096,1205、`openOutputStream` 908,1295 | `delete` 59,62,76,76,698,702,797 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/GeolocationBridge.kt:393` | — | `sink` 393 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LocalDirectoryStore.kt:151` | — | `createDirectory` 357、`createFile` 267、`FileOutputStream` 369、`moveTo` 151,208、`openOutputStream` 373、`writeBytes` 269,365 | `delete` 264,280,287 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/LongPressHandler.kt:12` | `DIRECTORY_PICTURES` 451,471、`getExternalStoragePublicDirectory` 471、`MediaStore` 12,449,450,451,452,456,465,481,482,484 | `FileOutputStream` 476、`mkdirs` 473、`openOutputStream` 460 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/MitmCaKeyStore.kt:48` | — | `writeBytes` 48,57 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PdfPrintDocumentAdapter.kt:67` | — | `copyTo` 68、`FileOutputStream` 67 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PrintBridge.kt:267` | `cacheDir` 267 | `FileOutputStream` 269 | `delete` 303 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/ShareBridge.kt:116` | `cacheDir` 116,119 | `FileOutputStream` 337、`mkdirs` 116,332 | `delete` 351、`deleteRecursively` 111,122 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/TlsMitmCaManager.kt:77` | — | `mkdirs` 77、`writeBytes` 133 | `clearCache` 271 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/VideoElementFit.kt:145` | — | `sink` 145,158 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewManager.kt:1374` | `filesDir` 1374,1594 | — | `cleanup` 6325,6331,6344,6352、`clearCache` 321 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewProfileWiper.kt:31` | `cacheDir` 31,31,42,47,61,65,66 | — | `delete` 95,97 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/wordpress/WordPressDependencyManager.kt:117` | `filesDir` 117,126 | `copyTo` 362,516,544、`FileOutputStream` 515,543、`mkdirs` 117,122,126,345,512,514,540,542、`writeText` 365 | `clearCache` 231、`delete` 373,398,429、`deleteRecursively` 232,344 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/wordpress/WordPressManager.kt:73` | — | `copyTo` 490,607、`mkdirs` 73,92,113,160,268,508,599,604,606、`renameTo` 618、`writeText` 403,514,544 | `delete` 413,431,438、`deleteRecursively` 112,125,159,189,616 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/wordpress/WordPressPhpRuntime.kt:111` | `cacheDir` 112,228、`filesDir` 111,229,299 | `copyTo` 307、`mkdirs` 230,301 | `deleteRecursively` 300 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/ConfigTemplateStore.kt:36` | `filesDir` 36 | `writeText` 76 | `delete` 58 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/AgentViewModel.kt:68` | `cacheDir` 635、`filesDir` 68 | `mkdirs` 635,1038、`writeText` 640,770,1040 | `delete` 612,668,988、`deleteRecursively` 987 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/ActivationCodeCard.kt:771` | `CreateDocument` 771 | `openOutputStream` 775 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/DataBackupDialog.kt:148` | `CreateDocument` 148 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/SampleProjectCard.kt:57` | — | `moveTo` 57,80,161,193 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/StatusBarImageCropper.kt:408` | `filesDir` 408 | `FileOutputStream` 414、`mkdirs` 410 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaIllustrations.kt:212` | — | `moveTo` 212 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaShapes.kt:37` | — | `moveTo` 37,145 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/icons/LrcAlignIcon.kt:28` | — | `moveTo` 28,37,51,62,65,68,78,87,92,97,111,114 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AppPreviewResolver.kt:74` | `cacheDir` 330、`filesDir` 74 | `mkdirs` 330、`writeText` 332 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/BuildFailureReport.kt:103` | — | `RandomAccessFile` 103 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/ConfigTemplateMenuButton.kt:82` | `CreateDocument` 82 | `openOutputStream` 90 | `delete` 384 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/runtime/GoProjectSourceLoader.kt:18` | — | `copyTo` 42、`mkdirs` 18,39、`outputStream` 41 | `deleteRecursively` 16 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:666` | `cacheDir` 859,966、`CreateDocument` 666 | `copyTo` 862,972、`openOutputStream` 970、`outputStream` 861 | `delete` 868,975 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateFrontendAppScreen.kt:1088` | `cacheDir` 1088 | `copyTo` 1107、`mkdirs` 1089,1101、`outputStream` 1106 | `deleteRecursively` 147,197,363,1117 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateHtmlAppScreen.kt:178` | `cacheDir` 444,1506,2245、`filesDir` 178 | `copyTo` 1510,2321、`mkdirs` 444,447,1506,2247,2312、`outputStream` 1509,2320、`writeText` 448 | `deleteRecursively` 2246,2273 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateMultiWebAppScreen.kt:206` | `filesDir` 206 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateNodeJsAppScreen.kt:378` | `filesDir` 378 | — | `deleteRecursively` 169 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreatePhpAppScreen.kt:267` | `cacheDir` 267,305 | `copyTo` 1138、`mkdirs` 268,306,1131、`outputStream` 1137 | `deleteRecursively` 273,281,337,345 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/FileManagerScreen.kt:77` | `ACTION_CREATE_DOCUMENT` 77 | — | `delete` 324 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/files/FileLibraryActions.kt:53` | `cacheDir` 53、`filesDir` 53、`getExternalFilesDir` 53 | `copyTo` 121、`openOutputStream` 120 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/RuntimeDepsScreen.kt:184` | `filesDir` 184,185,186 | — | `clearCache` 398,400,401,402,599,600,601,602 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/HtmlShellSitePreparation.kt:26` | `filesDir` 26 | — | `deleteRecursively` 38,59 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/IndexedProjectExtraction.kt:26` | `createTempFile` 27 | `createTempFile` 27、`mkdir` 28、`mkdirs` 26,40、`outputStream` 64、`renameTo` 56 | `delete` 28,55、`deleteRecursively` 59 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/MultiWebShellMode.kt:143` | `filesDir` 143 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/PackagedNativePdf.kt:138` | `cacheDir` 138、`createTempFile` 138 | `createTempFile` 138、`outputStream` 141 | `delete` 162,171 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellBgmPlayer.kt:294` | `cacheDir` 294 | `copyTo` 299、`outputStream` 298 | `delete` 218 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellGallery.kt:757` | `cacheDir` 757,773 | `copyTo` 759,776、`outputStream` 759,775 | `delete` 813 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellMediaContent.kt:490` | `cacheDir` 490、`createTempFile` 490 | `copyTo` 506、`createTempFile` 490、`RandomAccessFile` 492 | `delete` 494,498,511 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellPermissionDelegate.kt:10` | `cacheDir` 446、`createTempFile` 447、`MediaStore` 10,329,329,331,374,384 | `createTempFile` 447、`mkdirs` 446 | `delete` 93 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellServerModes.kt:69` | `filesDir` 69,353,491,635,752,768,896,1046 | `mkdirs` 753 | `deleteRecursively` 364,1084 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellUtils.kt:169` | `createTempFile` 217 | `copyTo` 269,273,289、`createTempFile` 217、`mkdir` 218、`mkdirs` 169,216,250、`outputStream` 269,273、`renameTo` 230,231,232、`writeText` 170 | `delete` 218,277、`deleteRecursively` 227,236 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:1211` | `cacheDir` 1587,1594、`filesDir` 1211,1225,1266 | — | `deleteRecursively` 1603 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MultiWebArtworkStorage.kt:22` | `createTempFile` 36 | `copyTo` 27、`createTempFile` 36、`mkdirs` 22、`outputStream` 39、`renameTo` 45 | `delete` 48 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/OfflinePackDraftViewModel.kt:42` | `cacheDir` 42 | — | `deleteRecursively` 77 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:548` | `cacheDir` 556,585、`createTempFile` 557,586、`filesDir` 2522,2714,3530、`MediaStore` 548,550,553,592,596 | `createTempFile` 557,586、`mkdirs` 556,585、`writeText` 2638,2667,2808,2839,2979,3004 | `delete` 2630,2651,2801,2820,2972,2988 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/BgmStorage.kt:41` | `filesDir` 41 | `copyTo` 170,209,389、`FileOutputStream` 169,208,388、`mkdirs` 43,406、`writeText` 347,425 | `delete` 196,317,319,321 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/DownloadArtifact.kt:8` | `DIRECTORY_DOWNLOADS` 43、`MediaStore` 8,41,42,43,44,46,52、`noBackupFilesDir` 37 | `openOutputStream` 49、`RandomAccessFile` 37 | `delete` 56 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/DownloadHelper.kt:253` | `DIRECTORY_DOWNLOADS` 253,255,399,401、`filesDir` 399、`getExternalFilesDir` 399、`getExternalStoragePublicDirectory` 401 | `copyTo` 321、`createFile` 383、`createNewFile` 411、`mkdirs` 404、`openOutputStream` 376,385、`outputStream` 413 | `delete` 389,415 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/DownloadSavePrompter.kt:13` | `ACTION_CREATE_DOCUMENT` 13,96 | — | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/Extensions.kt:82` | `cacheDir` 82,87、`externalCacheDir` 82,88 | — | `clearCache` 85、`delete` 187、`deleteRecursively` 87,88,187 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt:159` | `filesDir` 159 | `FileOutputStream` 174、`mkdirs` 160 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/HtmlStorage.kt:26` | `cacheDir` 105、`filesDir` 119、`getExternalFilesDir` 128 | `copyTo` 30,58,142、`mkdirs` 26,56,79,122,141、`outputStream` 29、`writeText` 81 | `deleteRecursively` 95,97,107 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/IconLibraryStorage.kt:92` | `filesDir` 119 | `mkdirs` 120、`startWrite` 92 | `delete` 107,110 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/IconStorage.kt:39` | `filesDir` 121,129,140,154 | `FileOutputStream` 39,62、`mkdirs` 123 | `delete` 94,146、`deleteRecursively` 155 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/MediaSaver.kt:8` | `DIRECTORY_MOVIES` 307,360、`DIRECTORY_MUSIC` 311,361、`DIRECTORY_PICTURES` 303,359、`getExternalStoragePublicDirectory` 359,360,361、`MediaStore` 8,302,306,310,316,317,318,320,334,386,387,388,392,393,396,399,402 | `mkdirs` 366、`openOutputStream` 328、`outputStream` 381 | `delete` 342 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/MediaStorage.kt:33` | `filesDir` 33,69,75 | `copyTo` 40、`FileOutputStream` 113,198、`mkdirs` 38,70,76、`outputStream` 40 | `delete` 49,56,149,150,159,166、`deleteRecursively` 385,386 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/NetworkTrustStorage.kt:99` | `filesDir` 223 | `mkdirs` 223、`writeBytes` 99 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/SafeZip.kt:66` | — | `copyTo` 66,150、`FileOutputStream` 150、`mkdirs` 145,149 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/SplashStorage.kt:46` | `filesDir` 158,166,185,214 | `copyTo` 47、`FileOutputStream` 46,82、`mkdirs` 160 | `delete` 54,95,121,191、`deleteRecursively` 215 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/ZipProjectImporter.kt:121` | `cacheDir` 121,333,333,334 | `FileOutputStream` 162、`mkdirs` 123,159,161 | `deleteRecursively` 122,182,185,191,336 |
| `libraries/webtoapp/upstream/scripts/build_material_symbols.py:54` | — | `mkdir` 54、`write_text` 56 | — |
| `libraries/webtoapp/upstream/scripts/check_signing_migration.py:110` | — | `TemporaryDirectory` 110 | — |
| `libraries/webtoapp/upstream/scripts/generate_shell_strings.py:428` | — | `mkdir` 508、`write_text` 428 | — |
| `libraries/webtoapp/upstream/scripts/prepare_godot_wasm.py:118` | — | `TemporaryDirectory` 118、`write_text` 121 | — |

</details>

## 3. 制度性与根因诊断

1. **目录所有权和删除权分离。** `CONTEXT.md` 的单一状态所有者在业务层已有体现。跨域清理却直接解释文件年龄、后缀与目录名，绕过上传租约、工作台结果、子进程和任务终态。尤其同一宿主 cacheDir 可装下不同进程的命名空间。系统可能回收缓存，应用仍须保证主动清理不越权，并向消费者明确报告已丢失的副本。
2. **逻辑账面和实际占用分离。** 上传占用按活跃记录计、下载以任务状态为准、阅读按历史增量推算、日志按条数缓冲。一个删除失败就可能出现已扣账仍占空间，重复覆盖又可能造成账面高于真实值。缓存命中失效、停止写入、解除引用、物理删除是四个不同条件。
3. **普通退出有清理，异常退出缺少独立证据。** 进程死亡不会执行 finally。单进程锁不证明其他写入者退出，文件名和 wall clock 不能证明任务已死。需要让原 owner 在提交前记住仍由谁负责回收，不能新增第二套任务、聊天或恢复事实。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F24-01` | P1 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt:55–109`、`apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:165–172` | 手动缓存清理可删除仍在租期内的附件和子进程文件，部分失败仍显示已清理。 | 目录年龄代替所有者确认 | 高 | 需兼容设计 |
| `F24-02` | P1 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:284–341`、`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1181–1200` | 重建对账可能把合法 .tmp 后缀附件当临时旁车，过期删除失败也可能漏计。 | 内容身份与对账提交 | 中 | 需兼容设计 |
| `F24-03` | P1 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2504–2528`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2640–2647`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2752–2786` | 分片删除失败后任务仍可能消失，完成后也可能失去分片索引。 | 清理回执与任务提交脱钩 | 高 | 需兼容设计 |
| `F24-04` | P1 | `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:674–697`、`libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:740–774` | 读取缓存写满时驱逐循环可能无进展，删除失败仍能冲减字节。 | 配额算法缺终止和差量 | 中 | 需兼容设计 |
| `F24-05` | P2 | `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:456–539`、`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:413–426` | 长运行或连续保留崩溃证据时，应用日志持续追加，未见持久字节上限。 | 以重启代替轮转 | 中 | 需兼容设计 |
| `F24-06` | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt:406–430`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordedSpeechProvider.kt:58–94`、`apps/android/src/main/java/com/kiyori/ui/speech/TtsWorkbenchViewModel.kt:150–155` | 语音及剪辑暂存骤停后缺少可证明安全的定向回收，单件预算无法约束并存副本。 | 暂存生命周期与峰值 | 中 | 需兼容设计 |
| `F24-07` | P2 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:687–702`、`apps/android/src/main/java/com/kiyori/platform/storage/TemporaryDirectoryCleaner.kt:14–39` | 共享根清理抛错会阻断内部根，异步扫描也未区分本次启动的新文件。 | 两根共用一次成功判定 | 中 | 需兼容设计 |

### 证据链、反证与适用条件

**F24-01**　`KiyoriCacheSweeper.sweepEntry` 对新目录仍递归到旧子项，只有文件自身距现在 0 至不足 5 分钟才保留，未来时间也不满足。假设上传完成 6 分钟、文件未再修改、用户确认清理，`external_http_uploads` 不在两个保护名中，即使未过 30 分钟、甚至已取得 2 小时租约也可能被删除。`apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:357–375` 中的租约检查只保护自身清理，挡不住外部遍历。读取或清理遇到空枚举、删除 false 时计零，没有失败回执。measure 纳入近期文件和 WebView，freed 不含 Chromium 实际释放，不应承诺两数相等。反证是该操作需用户确认，已拒跟随子链接，已晋升至 F 的聊天附件也不在遍历范围。

**F24-02**　`apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:409–415` 接受 1–15 位 ASCII 字母数字扩展。handleUpload 按 UUID 加后缀落盘，真实旁车临时名在 `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:256–274` 是 UUID.meta.json.tmp。ensureReconciledLocked 却排除并清理全部以 .tmp 结尾的文件，合法 UUID.tmp 即使有新鲜旁车也可能被清。另在枚举前置 reconciled，listFiles 为空按无记录处理。第 309–312 行删除失败仍跳过数据，在本进程不占预约额度。正常 pruneExpiredLocked 则会在删除失败后保留计费。`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1235–1237`、`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1567–1569` 已有异常释放，未认定持久附件泄漏。直接复制过程中死亡时无旁车文件的完整性待验，不能凭存在就晋升。

**F24-03**　mergeCompletedTask 在副本发布后清空 segments，随后才按 original 删除。deleteMergedTaskSegments 遇 delete=false 仅告警。对未完成任务，clearTaskFiles 还捕获 HLS 目录删除异常而只记日志，deleteTaskArtifacts 看不到这些错误就会移除任务、写回状态并释放不再用的目录授权。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:3003–3037` 的 normalizeRestoredTasks 能重排仍有记录的任务，不能由此找回已丢的索引。单次残留上界取当时确实写入但未删除的分片总量，若全量 B 已合并且原片都未删除，同卷可能并存约 2B。已完成任务跳过旧分片名是有意防止名称复用误删，应保留。没有现场证据表明所有写回都早于删除或每次都会残留。

**F24-04**　`libraries/reader/app/src/main/java/io/legado/app/help/CacheManager.kt:58–67` 的 ByteArray 路径进入 ACache，字符串路径可能走 Room。`libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:29–42` 默认限制 50,000,000 字节。第 90–95、233–237 行先写最终文件再逐次累加新长度，没有减旧长度。空候选时若 valueSize 大于上限，循环条件恒真而 removeNext 返回零。即使业务无超大单件，重复覆盖或 `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:716–719` 单独删除未冲账也会造成漂移。候选删除失败时第 765–770 行仍返回原长度。此为算法级反例，未证明正式书源会触发超大单件。`libraries/reader/app/src/main/java/io/legado/app/help/DirectLinkUpload.kt:86–95` 还用 cacheDir=false 持有规则，禁止以清空 ACache 解决。

**F24-05**　`apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:41–43` 的 12,000 和 24,000 字符、2,048 条缓冲限制与 `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:263` 的尾读限制均不限制 FileWriter 追加。若实写平均 1 KiB/s，一昼夜约 84.4 MiB，仅作量纲示例。无未解决崩溃时冷启动重置，未解决或查询失败时明确保留。不能将报告条数当日志配额，也不能粗暴覆盖未解决证据。

**F24-06**　每次 UUID 路径不同，成功退出有 finally，部分 delete 返回值未检查。骤停只剩通用手扫或系统回收的可能，不能保证定期释放或识别是否仍在使用。一次录音与 WAV 并存约可接近 50 MiB，另有工作台中间件；没有证据表明这些上限会同时打满。导出引擎跨进程停止确认复用 05-F，本文工单只做独立分析与语音临时目录准入和清退。

**F24-07**　`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:514–515` 首帧后投递 launchCleanOnExitCleanup，两个 cleanDirectory 相加共用 try。首根不存在可返回 0，只有抛错才短路。根链接拒绝、遍历异常传播与 .nomedia 保留是有效保护。`apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:57–58` 的 writeMcpResultToFile 等写入者可在同一路径分配，若新会话先写后扫，清理器没有当前代际证明。实际重叠须测，不据此要求移动历史公共目录。

## 5. 分阶段打磨与重构方案

### Phase 1（低风险快赢）

- **24-A，F24-01。** 独占 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt`、`apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt`、`apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriDataCleanupTest.kt`。由清理页汇总，业务目录只委托原 owner。把根遍历改成明确注册的可再生条目，起步排除未登记、活跃、未来时间、授权中和其他进程全部根。`sweep(approved, now): SweepResult` 分列确认删除的逻辑字节、跳过、失败、未知。测量与清理复用资格判定，调用 Chromium API 另报状态。失败时用现有 outcome 返回部分失败。可独立关闭新删除分支，保留只读测量与原 WebView 委托，不重开全盘递归。
- **24-B，F24-02。** 独占 `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt`、`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt`、`apps/android/src/test/java/com/kiyori/integration/http/Wave7WebBridgeHardeningTest.kt`。由原 store 区分 UUID 数据、旧合法名、精确旁车和本代未提交文件。新增 `reconcile(now): Occupancy`，枚举完整才提交快照；删除失败仍占额并标记不可消费，目录不可核算则明确拒绝新预约。新数据先独立暂存，同卷完整提交后才发回 ID。旧无旁车保留原字节并报告身份待核，不能猜完整或自动删除。回滚仅撤新写法，保留兼容读取与失败占额。
- **24-C，F24-04。** 独占 `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt`、拟新增 `libraries/reader/app/src/test/java/io/legado/app/utils/ACacheQuotaTest.kt`。在同一缓存目录串行初始化与更新，Long 计数；按实际编码大小先拒绝超大条目，覆盖只收差额，排除当前目标，最多尝试候选集一轮。仅实际删除才扣减；无进展重算一次后显式失败，旧值保持。磁盘 key、TTL 前缀、规则文件语义不变。先合入终止条件，再接差量逻辑，回退差量时保留停止条件。

### Phase 2（核心治本）

- **24-D，F24-03。** 独占 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt`、`apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserDownloadCleanupTest.kt`。BrowserDownloadManager 在发布前用现有任务 ID 关联清理责任，`removeParts(snapshot): RemovalReceipt` 返回已删、确认不存在、身份变化、待重试。未完成任务清理失败保留记录及必要授权，显式重试时只处理本代剩余项。已发布成功不降为失败，清空索引前把待清记录作为同 owner 的私有旁车持久化。每次重新验证卷、父目录、创建身份及当前引用，旧格式缺证据只报告。先读兼容再写旁车，回滚保留旁车和原任务文件，禁止由旧名重建删除目标。
- **24-E，F24-06。** 独占拟新增 `apps/android/src/main/java/com/kiyori/platform/storage/TemporaryStorageBudget.kt`、拟新增 `apps/android/src/test/java/com/kiyori/platform/storage/TemporaryStorageBudgetTest.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordedSpeechProvider.kt`、`apps/android/src/main/java/com/kiyori/ui/speech/TtsWorkbenchViewModel.kt`。提供无业务状态的 `reserve(volume, owner, generation, peakBytes): Reservation` 和 `finish(reservation, terminalProof)`。任务状态仍在各自 owner。按卷串行记账，跨进程用同卷受控锁协调预约，不以主进程本地锁替代。先投影额度与路径身份，再启用新代清理。语音租约覆盖消费和导出，分析任务需等待远端终态或 05-F 的死亡证据。回退时停止新预约和清退，保留活动记录等待原 owner 结算，不动 05-F 的客户端、服务或导出文件。
- **24-F，F24-07。** 独占 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt`、`apps/android/src/main/java/com/kiyori/platform/storage/TemporaryDirectoryCleaner.kt`、`apps/android/src/test/java/com/kiyori/platform/storage/TemporaryDirectoryCleanerTest.kt`。本专题内不与其他工单交叉；该 Application 文件跨专题须等 05-D 等所有者完成后串行交接，不能并行编辑。两个根独立返回 `RootCleanupResult`，逐根传播异常，汇总不得报告全成功。复用 24-E 身份凭据，仅处理启动前已封口且可证明无消费者的旧代。旧绝对路径和脚本公开路径保持，未登记文件跳过并记待核，不用时间戳推断。回滚停用有疑义根的自动删除并显式记录，另一根独立执行。

**全应用治理规则。** 先按物理卷合并别名并区分可释放缓存、暂存预约、已发布、恢复中、外部授权和未知六类。对可控临时写入，令 V 为当前卷可用量，H 为该卷保留余量，Q 为领域临时预算，D 为该域实占，R 为全卷未落盘预约，r 为本域未落盘预约。只允许新增峰值增量 B 满足 `B ≤ min(V−H−R, Q−D−r)`，使用防溢出减法和分块续约，落盘时同步冲减预约，取消仅释放未写部分。H、Q 由设备分档测量后评审，不能把播放器常量或单次音频上限硬套全应用。SAF、远端或不可量卷按既有后端明确报告结果，不虚构容量。旧业务上限保持，短缺优先裁本域可再生、过期且未租用副本，再按最近使用顺序有限次回收。仍不足时写入前明确失败，保留原文、原片和进度。

### Phase 3（长尾清债）

- **24-G，F24-05。** 独占 `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt`、拟新增 `apps/android/src/main/java/com/kiyori/platform/logging/ApplicationLogRetention.kt`、拟新增 `apps/android/src/test/java/com/kiyori/platform/logging/ApplicationLogRetentionTest.kt`。在 drainPendingLogsSync 已脱敏后按 UTF-8 切批，保留活动文件名和迁移器；同一受管锁内串行追加、快照、轮转与重置。先以测试参数 4 MiB × 4 验证边界，现场确定生产值。未解决崩溃或状态不明时钉住已有证据，活动日志另计，不能轮转时明确报告容量失败并统计未写数量，禁止递归写日志。回滚仅停轮转，快照仍能按顺序读取已产生的分段。
- 24-E 先运行只读核算，再分别验证语音、媒体 owner；待第 8 章核验后才批准扩面。附表中无所有权证明的残件、历史版本目录及共享卷只计数，不做一次性清库。新增接入另立工单，避免在本轮批量改动固定上游。

## 6. 兼容性、风险与红线核对表

| 核对项 | 必须保留与回滚边界 |
| --- | --- |
| 身份与开发栈 | 原生 Kotlin、Compose 和 Android Rust/JNI；自有应用及辅助 APK 固定 0.1.0 / 1。应用 ID com.kiyori，namespace com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/`、AIDL/JNI、协议名、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` 不变。 |
| 单一事实与隔离 | KiyoriPaths 只算路径，KiyoriExportPreferences 与 KiyoriArtifactStoragePolicy 各管原设置，BrowserDownloadManager 只管内部下载，系统任务交系统，播放器、音乐、语音、工作台、浏览器 profile 各自确认释放。:reader 不反依赖 :app。:nightmare 保留 MainActivity、HarnessViewModel、原执行器与命名空间。:webtoapp:shell 不引入宿主。libraries/terminal 仅查父仓，配套进程各清自己的 bucket。 |
| 硬保护清单 | 共享及旧回收站全部内容，用户显式目标、Pictures、Download、SAF、会话工作区、AI 与 Office 产物、HLS 离线包、续传原片、模型和图库、图片与文档草稿、用户授权仍有效的分享、书架和阅读源、已接收附件、密文账号与授权均不得进入通用 GC。应用专属目录也可能持有用户成品。 |
| 恢复及维护 | 原备份、恢复日志、回滚副本、损坏配置原文、未解决崩溃、.pending、审计原文、事务锁及活跃指针默认保护。恢复或重启屏障未解除时拒绝清退。Room、SQLite、ObjectBox 及 UID 备份不作临时文件，不升库、不改历史持久格式。回滚停调度和新写入，保留原件、旁车和待清证据。 |
| 离线与工程材料 | Office、Ubuntu、FFmpeg、ONNX、Mihomo 等离线能力完整保留，不改强联网。`apps/android/libs/office-runtime-arm64`、本地 AAR、`local.properties`、`work/`、`.venv`、依赖、rootfs、原始许可证和 `docs/TODO/history/` 排除。新克隆缺构建输入不判缺陷。根双语 README 不动，若未来确需修改先记录读者、理由、来源、排版与双语核对。 |

## 7. 防退化制度与自动化守卫设计

- **写入清单门禁。** 将本章前的 R/S 索引作为核对材料，后续对新增或变更的持久写点用 Kotlin PSI、Java AST 或 CI 文本差量筛出，跟踪 File 父路径、别名、环境目录、JNI 传入路径、脚本桥。要求明确 owner、卷、用途、保留策略、失败回执、重启对账入口与测试；未知动态目标需人工复核，不能自动归入可删除。对用户成品和恢复证据允许明确“不自动到期”。拒绝新增根递归删除、按通配后缀删公开目录、无凭据越权操作和未检查删除结果。
- **24-A/B/F。** 假时钟覆盖 299、300、301 秒、回拨、未来时间，30 分钟与 2 小时边界。模拟枚举拒绝、删除 false、路径换代和父目录替换，根与每一级子路径均 NOFOLLOW，必要时持目录句柄相对操作，无法证明身份就跳过。连续两次回收没有重复扣账。回收站、凭据、恢复目录预置哨兵，摘要和数量必须原样。
- **24-C/D。** 用可注入的文件操作和有界步骤断言，覆盖单件超过上限、空候选、重复同 key 覆盖、删除拒绝、部分 HLS 失败。验证循环次数不超过候选数加一次重算。下载在发布前、清空索引前、删除后未确认三处故障注入，重建后仍可续传或重试清退，已完成不倒退，旧路径被复用时零删除。
- **24-E/G。** JVM 模拟同卷双预约、进程失联、空间骤降、锁冲突与未知大小，任何活跃或终态不明文件零删除。跨进程通过独立设备夹具验证。日志验证多字节边界、单批超过段长、并发快照、未解决锁定和轮转失败，不记录原始路径、账号或敏感负载。统计只留域、结果、逻辑字节、残件数与年龄区间，删除成功的逻辑长度和卷可用空间变化分开报告。

## 8. 后续实测与 `verification_pending` 清单

下列均为后续授权环境的建议，未执行。新测试类须先由对应工单落地。所有故障仅用合成数据、可抛弃实例及隔离目录，禁止在用户设备清空应用、共享卷或真实日志。

| 验证编号 | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| `V24-01` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.app.ai.shell.KiyoriDataCleanupTest'`；手动清理时并行保持上传、阅读与打包交接。 | 超 5 分钟仍租用文件及未知根不变。失败明确，WebView 不重复统计。 |
| `V24-02` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.integration.http.Wave7WebBridgeHardeningTest'`；新建 store 重读正常 .tmp 附件、未完成旁车与删除失败记录。 | 合法附件在期限内可用，孤立旁车精确识别，未删数据计费，枚举失败可重查，64 项及 128 MiB 边界无超收。 |
| `V24-03` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.runtime.browser.browser.BrowserDownloadCleanupTest'`；叠加旧 tempPath、HLS 和目标名复用场景。 | 失败保留回执与必要授权，重试幂等。成功结果、用户同名文件、可续片及离线包无误删。 |
| `V24-04` | verification_pending | `.\gradlew.bat :reader:testDebugUnitTest --tests 'io.legado.app.utils.ACacheQuotaTest'`；小额夹具重复覆盖并注入删除失败。 | 步数有界，覆盖按差量，拒绝超额仍保留旧值，重扫后账实相等，不触碰持久规则。 |
| `V24-05` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.platform.logging.ApplicationLogRetentionTest' --tests 'com.kiyori.platform.logging.KiyoriPackageLogFilesTest'`；连续崩溃保留及导出。 | 活动段受限，钉住证据单计且不丢，扩展轮转不变，快照顺序可复核，失败可见。 |
| `V24-06` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.platform.storage.TemporaryStorageBudgetTest'`；并行 PCM、WAV、分段合成及分析暂存，模拟写入失败、取消和远端终态未知。 | 分块预约不超额，取消不提前清除在用文件，确认终止后重复回收无新增扣账，未发布失败不丢原件。 |
| `V24-07` | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests 'com.kiyori.platform.storage.TemporaryDirectoryCleanerTest' --tests 'com.kiyori.runtime.tools.builtin.standard.LocalFileRecycleBinTest'`；首根异常、并发新代、链接及回收记录缺损。 | 次根仍执行，保留 .nomedia 和新代，链接目标与全部手动回收证据不变。 |
| `V24-08` | verification_pending | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，隔离调试实例以 `adb shell df -k /data /sdcard` 和 `adb shell run-as com.kiyori du -sk cache files no_backup` 记录前后总量；在测试夹具控制的阶段终止并重启写入进程，覆盖低空间、双进程、WebView 与卷离线。 | 分别记录峰值、两轮后残留、未确认数量和受保护文件摘要；仅已授权且确认失去引用的夹具被清，空间不足显式失败，后台恢复完成前零删除。设备不支持 run-as 时保留待验，禁止提权或以构建通过代替。 |

### 可核验源码摘录

#### F24-01 · KiyoriCacheSweeper.sweepEntry

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt:91-93`

```kotlin
        if (isRecent(entry, nowMillis)) return 0L
        val length = entry.length()
        return if (entry.delete()) length else 0L
```

普通文件通过时间筛选即尝试删除。返回零同时表示近期跳过或删除失败，不能据此确认清理全部完成。

#### F24-01 · WebChatUploadQuotaStore.pruneExpiredLocked

`apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:370-373`

```kotlin
            val expired = entry.value.createdAt < cutoff || entry.value.expiresAtMs <= now
            if (expired && !isAttachmentLeasedLocked(entry.key)) {
                val deleted = runCatching { file.delete() }.getOrDefault(false)
                if (deleted || !file.exists()) {
```

上传仓库自身还核对租约与删除回执。手动清理若遍历到同一文件，应以该所有者确认可回收为前提。

#### F24-02 · ensureReconciledLocked 的临时文件分支

`apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:332-334`

```kotlin
        allFiles.filter { it.isFile && (it.name.endsWith(META_SUFFIX) || it.name.endsWith(".tmp")) }.forEach { extra ->
            if (extra.name.endsWith(".tmp")) {
                runCatching { extra.delete() }
```

重建时按后缀选择删除对象，普通上传件也可能以 .tmp 结尾。应以旁车完整命名和数据身份区分两者。

#### F24-02 · ensureReconciledLocked 的过期分支

`apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:309-312`

```kotlin
            if (createdAt < cutoff || expiresAt <= now) {
                runCatching { file.delete() }
                runCatching { sidecarFileFor(id).delete() }
                continue
```

删除失败时仍跳过该项。重新计费前需确认文件已不存在，否则保留占用及重试依据。

#### F24-03 · mergeCompletedTask

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2510-2513`

```kotlin
                current.segments.clear()
                current.musicProcessing = false
                current.status = BrowserDownloadStatus.COMPLETED
                current.completedAt = System.currentTimeMillis()
```

完成状态与清空分片表在同次变更中，清理原分片发生在第 2528 行。验收须保持已发布成品可用。

#### F24-03 · deleteMergedTaskSegments

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2642-2645`

```kotlin
            val partFile = File(segment.tempPath)
            if (partFile.exists() && !partFile.delete()) {
                AppLogger.w(DOWNLOAD_SUPPORT_TAG, "Unable to remove merged download part index=${segment.index}")
            }
```

存在但未删除时仅告警。需能辨别仍归原任务的残片，禁止用复用后的路径直接补删。

#### F24-04 · ACacheManager.put

`libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:688-691`

```kotlin
                while (curCacheSize + valueSize > sizeLimit) {
                    val freedSize = removeNext()
                    curCacheSize = cacheSize.addAndGet(-freedSize)
                }
```

循环依赖实际释放量推进。候选耗尽时第 742–743 行返回零，超限条件仍成立时必须有终止分支。

#### F24-04 · ACacheManager.removeNext

`libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:765-770`

```kotlin
                    fileSize = calculateSize(mostLongUsedFile)
                    if (mostLongUsedFile.delete()) {
                        lastUsageDates.remove(mostLongUsedFile)
                    }
                }
                return fileSize
```

删除前取长度，失败时依然返回该长度。验收应以真实释放量冲减，不能改动阅读原件。

#### F24-05 · KiyoriLogger.drainPendingLogsSync

`apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:522-526`

```kotlin
            if (appBuffer.isNotEmpty()) {
                try {
                    withApplicationLogLock(file) {
                        FileWriter(file, true).use { writer -> writer.write(appBuffer.toString()) }
                    }
```

应用日志在文件锁内追加，锁只约束并发。持续写入的磁盘上限需单独验证，不能由待写队列容量推得。

#### F24-06 · renderCompositeFrameToPng

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt:428-430`

```kotlin
            targetFile
        } finally {
            runCatching { sessionDir.deleteRecursively() }
```

合成目标和临时目录不同，正常退出经过 finally。骤停可能跳过该分支，后续检查须确认原任务停止并保护目标文件。

#### F24-06 · RecordedSpeechProvider.startRecognition

`apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordedSpeechProvider.kt:93-95`

```kotlin
            } finally {
                pcm?.delete()
                volume.value = 0f
```

录音清理也依赖退出路径，未检查删除布尔值。应分别核验正常结束、删除失败和进程骤停的存量。

#### F24-07 · KiyoriApplication.launchCleanOnExitCleanup

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:691-696`

```kotlin
                val deletedFiles =
                    cleanDirectory(File(KiyoriPaths.cleanOnExitPathSdcard()), preserveRootNoMedia = true) +
                        cleanDirectory(
                            KiyoriPaths.cleanOnExitInternalDir(applicationContext),
                            preserveRootNoMedia = false
                        )
```

两个调用按顺序求和，首个抛错会跳过内部根。应独立报告两根结果并保留共享根标记。

#### F24-07 · TemporaryDirectoryCleaner.visitFile

`apps/android/src/main/java/com/kiyori/platform/storage/TemporaryDirectoryCleaner.kt:25-29`

```kotlin
                val preserveMarker = preserveRootNoMedia && file.parent == root &&
                    file.fileName.toString() == ".nomedia" && attrs.isRegularFile
                if (!preserveMarker) {
                    Files.delete(file)
                    deletedFiles++
```

这里判断根标记，没有按启动批次筛选。只有本轮新文件先落盘且实际被遍历时才有误删风险。
