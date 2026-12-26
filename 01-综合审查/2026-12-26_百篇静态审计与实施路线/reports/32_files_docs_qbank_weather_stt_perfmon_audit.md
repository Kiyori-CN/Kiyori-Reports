---
id: "32"
wave: 7
title: "文件管理、文档工作台、题库、天气、语音与性能监控审计"
category: "剩余产品业务域深度体检与健壮性/安全审计"
scope: ["apps/android/src/main/java/com/kiyori/feature/files", "apps/android/src/main/java/com/kiyori/feature/documents", "apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank", "apps/android/src/main/java/com/kiyori/feature/toolbox/weather", "apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext", "apps/android/src/main/java/com/kiyori/runtime/api/speech", "apps/android/src/main/java/com/kiyori/runtime/performance/monitor", "apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance", "apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard", "apps/android/src/compatibility", "apps/android/src/test"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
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

# 32 文件管理、文档工作台、题库、天气、语音与性能监控审计

## 1. 审计目标、范围、前置基线与扫描方法

优先保住可恢复的文件、已确认的任务输入、测试期间的保密范围和监控记录的真实终态。六个工作台沿现有入口追到实际读写、关闭或输出点。仅交付静态审计，不加功能。建议先看[发现清单](#4-发现清单findings)，再按[互斥工单](#5-分阶段打磨与重构方案)分配负责人。

以报告库 `work/full-audit-2026-12-26/00_MASTER_INDEX.md:5` 的双 HEAD 和 `work/full-audit-2026-12-26/00_PROGRESS_LEDGER.md:9–13` 为边界。在 F 盘按双方 AGENTS、产品 CONTEXT 和各域契约，只读使用 PowerShell 与 rg。主体为下表八个互斥目录，补查标准工具、兼容偏好、包脚本、Manifest、测试与契约，补查文件不计入目录分母。未读取个人库或凭据，未运行工程、测试、设备、外网或报告脚本。completed 仅指本文静态交付。

已有基线与增量如下。

- 报告库 `04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md:66–67` 和 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:368–370` 已划分天气依赖与 UI 端口。本篇核查运行时取值、路由与发布，保留端口方向，不沿用历史扫描数字。
- 检索同轮 `work/full-audit-2026-12-26/reports/` 的 01–25 篇并补查 26–30，按类名与中文域名核对发现。排除 F05-10 的停服时序、F06-02/03 的密码箱与叠层、F10-02/10 的左右布局、F12-04 的城市搜索错误、F16-01 的独立录音提供方停止、F17-01 的打印、F18-05 的授权闭包。
- F22-04 至 F22-09 已审双库替换、跨库改名、维护屏障、FTS 覆盖、矩阵清单及异常释放。F23-05 与 F25-01 分别审备份、网络代理。这里仅跟踪题目离开存储后的保密投影、检索任务归属与计算成本。F26-07 的语音模型包体另计。

## 2. 现状量化画像与热点分布

按目录递归 `rg --files -g "*.kt" -g "*.java"`，同样过滤条件用 `rg -c "^"` 汇总含空行的物理行数，`rg --count-matches "\bfun\s+"` 统计文本命中。fun 可包含注释或匿名函数，Java 无须命中。物理行与词频只用于选取阅读热点，不能推算故障率、耗时和内存。

| 模块与完整目录 | 文件数 | 物理行 | 命中文件 | fun 次数 | 目录最大文件与复核锚点 |
| --- | ---: | ---: | ---: | ---: | --- |
| 文件 `apps/android/src/main/java/com/kiyori/feature/files` | 67 | 16,350 | 64 | 461 | `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:1447` swapPanes，2,563 行 |
| 文档 `apps/android/src/main/java/com/kiyori/feature/documents` | 104 | 25,532 | 97 | 901 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:587` open，2,388 行 |
| 题库 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank` | 18 | 21,164 | 18 | 477 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1137` searchKeyword，5,097 行 |
| 天气 `apps/android/src/main/java/com/kiyori/feature/toolbox/weather` | 23 | 9,751 | 23 | 249 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherDetailCards.kt:79` WeatherAlertsBannerCard，1,092 行，路由核心 `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:330` fetchWeatherByRouting |
| 语音前台 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext` | 3 | 1,181 | 3 | 16 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:141` SpeechToTextScreen，990 行 |
| 共享语音运行时 `apps/android/src/main/java/com/kiyori/runtime/api/speech` | 27 | 6,315 | 27 | 232 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt:167` 模型核对，749 行，含共享链分母 |
| 监控运行时 `apps/android/src/main/java/com/kiyori/runtime/performance/monitor` | 5 | 2,340 | 5 | 84 | `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceProbe.kt:90` sample，660 行 |
| 监控前台 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance` | 8 | 5,204 | 8 | 76 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:119` onStartCommand，928 行 |
| 合计 | 255 | 87,837 | 245 | 2,496 | 按目录去重 |

**文件与文档。** `apps/android/src/main/java/com/kiyori/feature/files/FileManagerSessionStore.kt:12–22` 的 acquire/release 在末次归还时才释放 store。`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:1447–1467` 交换窗格时取消目录旧读、递增版本并搬移归档会话、选择锚点与滚动位置。`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:73–74` 和 `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerArchiveSession.kt:155–181` 对归档读取与预览复核指纹。`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:1911–1912`、`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:2456`、`apps/android/src/main/java/com/kiyori/feature/files/models/FileManagerTransferState.kt:101–105` 分别拒绝虚拟新建、改名和不支持的传输环境。另一栏路径虽在 `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:454–456` 被捕获，仍经 `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:2150` 复查，不能据此推断归档可写。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:145–154` 在一次映射内固定本地 provider，拒绝 SSH。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedLocalFileBridge.kt:23–46` 拒绝根与虚拟树，经 PRootMountMapping 映射并检查符号链接，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ManagedLocalFileBridge.kt:57–72` 区分源、目的环境，复用严格引擎。终端子模块仅见父仓接线。对应 `docs/doc-src/architecture/kiyori_file_manager.md:553–559`、`docs/doc-src/architecture/kiyori_file_manager.md:653–656`、`docs/doc-src/architecture/kiyori_file_manager.md:690`。

`docs/doc-src/architecture/document_engine_integration.md:48–66` 与 `docs/doc-src/architecture/document_workbench.md:203–217` 要求一个活动引擎、独占副本、真实关闭。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeRuntime.kt:18–25` 是单线程和进程级初始化入口，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeInitialization.kt:85–99` 持锁初始化，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeEngine.kt:37` 串行操作。首页预热与打开时并行预热都取同一工厂，不能按工厂调用数推论多实例。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:978–983` 还禁止直接停放已编辑 Office。长文 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelTextBlock.kt:29–58` 以 2,048 字符及 128 段作分块阈值，保留原坐标，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelReadingBody.kt:85–128` 缓存分块、后台简繁转换，TextMeasurer 缓存 8 项。

**题库与天气。** `docs/doc-src/contracts/toolbox_workbench.md:81–84` 约束唯一工作区、异步导航、向量索引及工具保密。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1145–1149` 锁内关键词上限 100，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1214–1220` 与 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1254–1258` 两类 FTS 的候选上限为 max(80, 5×limit)。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1270–1300` 选择答案字段时即使 FTS 已足仍可进入包含匹配，LIMIT 约束输出，扫描行数待测。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1315–1332` 分 400 个 ID 过滤。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:441–481` 重新验证空间、维度与矩阵头，Top-K 上限 200，按 1 MB 目标和每块最多 1,024 行分块，逐块检查取消。已有取消检查要由调用者发出取消才有效。

按 `docs/TODO/kiyori_home_ui_refresh/02_weather_and_browser_windows.md:34–36` 和 `docs/TODO/kiyori_home_ui_refresh/02_weather_and_browser_windows.md:50–53` 检查天气来源。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherLocationResolver.kt:80–123` 依次看新鲜系统位置、实时、历史、IP。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherLocationResolver.kt:198–298` 实际顺序为可用和风、系统 Geocoder、BigDataCloud、IP 提示、60 km 离线、35 km 旧缓存，再显示通用标签。文件第 60 行注释将前两级顺序写反，取实际分支为准。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:230–234` 与 `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:593–597` 只在路由允许时传和风。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:337–389` 显式仅和风与智能已配置时不会因请求失败换免费源，免费链先 Open-Meteo 再 MET Norway，取消直接传播。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/WeatherProvider.kt:51–74` 规范化后整串限定官方子域并重建 HTTPS，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherHttpClient.kt:43–51` 走 APP_SERVICES、现代 TLS、关闭重定向，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/QWeatherProvider.kt:431` 以专用请求头传 Key。未见需放宽主机限制的理由。

**语音与监控。** `docs/doc-src/contracts/speech_transcription.md:11–18`、`docs/doc-src/contracts/speech_transcription.md:42–46` 区分结束录音和取消。`apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechAudioInput.kt:70–102` 非阻塞取样，单次缓冲 1,600 个 short，PCM 上限 25 MiB，finally 释放效果器与麦克风。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:75–100` 以显式 profile 建服务，流缓冲 8，`apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechServiceFactory.kt:60–66` 走参数重载，`apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechServiceFactory.kt:97–115` 本地租约只释放一次。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:154–165` 结束置停止信号，取消撤销 Job。`apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt:241–260` 限制发送积压、检查最终文本并结束连接。已发音频无法撤回。

`docs/doc-src/contracts/performance_monitor.md:20–41` 和 `docs/doc-src/contracts/performance_monitor.md:58–69` 定义采样与记录。`apps/android/src/main/AndroidManifest.xml:170–174` 的服务非导出、specialUse。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorActivity.kt:21–22` 随前台增减预览。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:112–145` 注册服务代际并前台化，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:183–208` 在撤销悬浮授权时只撤悬浮，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt:445–455` 按令牌释放。`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:94–125` 过滤旧代释放，`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:269–279` 按预览、记录、悬浮三者任一且未暂停决定是否保留一个采样任务。`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceRecords.kt:33–39` 创建前检查 2,000 份与 512 MiB，非逐点硬配额。

## 3. 制度性与根因诊断

- **准入时刻不同。** SAF 已能浏览，严格新建能力另判。语音任务启动后已冻结，申请麦克风到真正启动之间的配置却只比较 ID。应在各域实际提交处复核与用户确认一致的输入。
- **中间步骤没有独立终态。** 回收站需要区分确认缺失与无法读取。Office 旧引擎关闭、新引擎打开是两次独立等待。监控最后一个采样点、流同步、改名成功也各有结果。用一个布尔值覆盖多个阶段会造成界面与磁盘不一致。
- **跨入口缺少同一判定。** 题库对活动测试的判定分散在会话装配、工具和讲题上下文。天气配置写入有锁，取值与请求返回跨越多次调用。沿用 `CONTEXT.md` 的唯一所有权和异步发布约束，应在原 owner 内形成一次判定，避免各入口重建事实。
- **有界仍需度量。** 检索候选有界并不能保证旧查询及时让位。长文按段校正与监控滑窗均已有上限，端到端性能还受失效频率、主线程分配和写入耗时影响。静态分析不声称已出现掉帧、OOM、越权或真实数据损失。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F32-01` | P2 | `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:328–330` canCreateHere，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NoReplaceCreateTool.kt:27–31` executeNoReplaceCreateTool | SAF 目录在浏览成功后可显示新建可用，明确拒绝发生在提交链 | 浏览与严格新建能力分开判断 | 低 | 需兼容设计 |
| `F32-02` | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:33–53` recycle | 异常后无法确认 payload 是否存在时也可能先删恢复清单，失去原路径 | 未知被当作不存在 | 中 | 需兼容设计 |
| `F32-03` | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:704–734` open，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:957–975` cancelLoading、closeOffice | 切换期间取消等待旧引擎关闭，可先解除 busy，原文档仍被选中而引擎已关闭 | 关闭等待未覆盖切换前段 | 高 | 需兼容设计 |
| `F32-04` | P2 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelTypesetting.kt:119–155` documentNovelJustifiedText | 同段多个偏差行各触发 12 次整段测量，窄屏改字号可能放大同步排版成本 | 段内重复测量 | 中 | 否 |
| `F32-05` | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:879–918` get_practice_session，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt:38–90` streamStudyAnswer | 复盘只看所读会话，讲题参考材料也未统一排除活动测试交集 | 敏感题目缺统一输出投影 | 高 | 需兼容设计 |
| `F32-06` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:988–1055` executeSearch | 并发检索可倒序发布，旧成功或错误覆盖最新结果、忙态 | 无查询代际及取消所有者 | 中 | 否 |
| `F32-07` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:62–65` qweatherProvider，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/QWeatherProvider.kt:67–80` requireCredentials，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:633–651` fetchBundleForAi | 配置成组写、分键读，跨更新可能混用两次配置。AI 晚回可再填已清查询缓存 | 请求快照和发布代际断开 | 中 | 需兼容设计 |
| `F32-08` | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:201–205` permission，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:787–796` 申请入口 | 权限往返仅比对 ID，同 ID 编辑后可能按未确认的新配置启动 | 授权与任务输入未绑定 | 中 | 需兼容设计 |
| `F32-09` | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:94–106` pcmFlow，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:120–124` 普通 PCM，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:161–165` cancel | 取消中仍算 busy，结束、预览与进度回调可能覆盖取消展示 | 状态写缺阶段门禁 | 低 | 否 |
| `F32-10` | P1 | `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:256–266` closeWriter，`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:301–311` 样本上限分支 | 自动封口失败后错误会被已保存提示覆盖，记录实际可能仍中断 | 终态无返回值 | 中 | 需兼容设计 |
| `F32-11` | P2 | `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:279–313` reconcile，`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:332–346` computeLiveStats | 主线程逐点重算窗口，周期只减探针耗时，追加和聚合时间叠加 | 成本与采样时钟口径不一致 | 中 | 否 |

### 文件写入与交接

**F32-01。** `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:330–344` 尝试持久化读写授权，失败有提示。`apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:395–402` 用 repo 环境标识书签。`apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt:620–623` 将 canCreateHere 传到 `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt:543–545`。它只排除忙、加载、错误、回收与归档。`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:1910–1930` 发送 no_replace，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:2328` 和 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3135` 的严格分支经本地映射拒绝 SAF，直接 SAF 分支 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:737` 也传非 Android 后端。故影响限于无效操作与迟到说明。不能用普通创建接口替代。

**F32-02。** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:23–32` 先核指纹、同步 record.properties 再移动。移动后复核异常原本携带保留位置，但外层用 `!Files.exists` 决定清理。Java NIO 在无法确定存在性时也可返回 false。若访问抖动后目录又可写，删除清单可能成功，删除带 payload 的目录会失败。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:57–76` 可显示破损目录，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:106–113` 恢复仍需原记录。条件性损失是原路径和恢复能力，未证实删除了内容。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:156–174` 的原同卷选择及旧专属目录继续有效。`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBinTest.kt:102` 和 `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBinTest.kt:151` 已覆盖复核失败、清单损坏，需再区分“探测未知”。

**F32-03。** `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt:262` 由 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:178` 提供取消按钮。切换 A 到 B 时，先在第 706 行等待关闭 A，再停放 A、选中 B，直至第 723 行才标记 B 已开始原生打开。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeEngine.kt:417–448` 的 close 在独立作用域完成。如果取消打断 A 的 join，异常分支只在 B 已启动时保护关闭。cancelLoading 等待的是读取任务，故旧 close 仍可运行。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:590–594` 对同源直接返回，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt:131–141` 对非 READY 显示失败，有可见提示。不能据此断言两个引擎同时开写。`apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt:394–433` 已测主动关闭和新引擎打开中取消，待补 A 关闭中取消。

**F32-04。** `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelTypesetting.kt:75–109` 已按字素簇和真实字距校正，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelTypesetting.kt:122–150` 对每个有 spacing 的行线性查段，再对偏差行二分。某块有 m 个偏差行时执行 12m 次候选 measure 调用，不能换算为相同次数的原生重排。`apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelReadingBody.kt:118–130` 每块记忆依赖样式、宽度等，朗读高亮与排版分开。只优化缓存失效时的额外开销。

### 题库与天气

**F32-05。** `apps/android/src/main/assets/packages/question_bank.js:427` 复用原工具。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:312–333`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:344–359`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:374–390` 分别在搜题、取题、抽题处应用活动测试保护。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1688–1747` 对当前未交测试隐藏答案，对完成卷使用冻结快照。这是正确的本卷语义，不能推出该卷每道题均未出现在另一活动测试中。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:907–918` 复盘逐项只使用 testActive，未用 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:2222–2230` 的活动测试集合。另一路 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1495–1513` 传入绑定题和检索开关，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt:48–56` 取含解答的候选，加入最多 6 份参考，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt:88–90` 组装已有解答，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt:118–125` 提交模型。活动测试与历史卷或讲题参考存在交集时需在最终投影前判定。未观察真实调用与内容，不能推断已经发生用户资料外发。归档不改交卷状态，沿用现行活动集合定义，不擅自扩大归档策略。

**F32-06。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSearchTab.kt:134–161` 按钮受 loading 限制，输入法 Search 路径没有相同条件。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:124` 用 IO 作用域，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:995–1019` 每次独立启动，关键词取 40，语义先取 50 再过滤取 40。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1029–1055` 混合分支可等待网络，成功与失败均直接更新。再次提交或提交空查询时旧结果仍可能发布，旧取消还会进 runCatching 的错误提示。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1067` 已有另一类导航代际，可借鉴但不能与搜索共用计数。查询越慢，交错窗口越长，规模本身不能证明超时。

**F32-07。** `apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt:25–39` 单键读取和 `apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt:50–60` 批量写均同步，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherConfigStore.kt:53–64` 读取 Host、Key、默认城市却分三次，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherConfigStore.kt:74–86` 更新用同一次提交。并发更新可能夹在两次取值之间，影响同一官方域内的配置一致性，未发现白名单失效。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:249–254` 普通槽位提交前检查取消，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:545–555` 路由重置会撤销槽位任务并清查询缓存。AI 请求在独立调用者作用域完成后直接 put。`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherCachePolicy.kt:38–56` 已核城市、来源、新鲜度及预报长度，不同来源会被过滤。剩余风险限同来源重配置、切回原来源等旧结果回填；无须更换既有免费备源策略。

### 语音与监控

**F32-08。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:153–165` 保存等待中的 profile ID，权限回调再取当时的 profile 与 language。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/SpeechServiceProfilesPreferences.kt:284–299` 同 ID 更新可改变配置与 updatedAt。只有等待中发生同 ID 修改并被界面观测才会错配。当前页、busy、ID 检查和 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:390–396` 任务期禁切语言都有效。风险在发起授权与准入之间，不指称已启动任务会热换供应商。不要把待授权配置或密钥写入 saved state。

**F32-09。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:43` 的 busy 包含 CANCELLING。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:99` 录音流完成直接赋 TRANSCRIBING，第 105 行仅凭 busy 写临时文本，第 121 行与第 124 行也缺取消后的状态门禁。`apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt:187–206` 从结果帧同步调用预览。若 UI 取消与末次回调交错，可能短暂显示识别中。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:127–147` 最终正文前有 ensureActive 且清理后归 IDLE，`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModelTest.kt:72–89` 已测迟返正文，故只计展示质量。

**F32-10。** `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceRecords.kt:455` 限 3,600 点，`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceRecords.kt:125–151` 同步、关流、原子改名，失败仍释放 activeId。`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:256–266` 捕获异常报告错误后返回 Unit，调用点随后无条件设置已封口保存。即使错误先被观察，最终状态也有歧义。`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceRecords.kt:158–172` 仍能标识 pending，不应改名或清除它来消除提示。手动结束与服务释放共用 closeWriter，需同测。

**F32-11。** `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:39` 使用 Main.immediate，而 `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceProbe.kt:90–92`、`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceProbe.kt:296–300` 的 IO 计时仅覆盖探针。`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:378` 窗口上限 180 点，每次展开帧、过滤、数超过 16.67 ms 的帧，六组 map 最多产生 1,080 个读数位置。`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/SceneMetricParser.kt:394–402` 还会过滤与计算最小、均值、最大。现行等待 max(100 ms, 间隔 − 探针耗时) 不含追加与聚合，易产生额外漂移。实际成本、帧量、时钟偏差均待测。

## 5. 分阶段打磨与重构方案

下列 A–J 每行独占列出的产品和测试文件，建议接口仅为内部草案。并行前按路径与 05、22、25 及施工图 B 排队，特别是题库数据库和天气装配。每单先补失败夹具再改实现。未列路径只读。相同文件的两个问题合并在一个工单内，避免不同分支同时改 owner。

### Phase 1（低风险快赢）

| 工单 | 精确写集 | 操作、预期收益与回滚 |
| --- | --- | --- |
| A · F32-01 | `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt`、`apps/android/src/test/java/com/kiyori/feature/files/FileManagerStorageManagementTest.kt` | 在 ViewModel 增加内部 createUnavailableReason(location)，按钮、打开弹窗、冻结位置提交共用。对 repo 和虚拟环境明确给出不可用原因，保留沙盒既有能力，Linux 动态检查仍在桥。减少无效提交。若可用目录被误禁，撤 UI 前置判断，严格后端不变。 |
| B · F32-02 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBinTest.kt` | 用 readAttributes + NOFOLLOW_LINKS 判定 PRESENT、ABSENT、UNKNOWN，仅明确 NoSuchFileException 才按现有流程清空记录。未知时附带保留位置与原异常，禁止再次移动。回滚保留清单与 payload，不自动扫删，旧格式不迁移。 |
| C · F32-09 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModelTest.kt` | 以任务局部 stopSignal 或独立不可复用令牌识别当前回调，统一 updateIfActive(token, allowedPhases) 原子更新。CANCELLING 只准清理与退出，终稿仍在主线程提交。减少取消闪回。回滚仅撤展示优化，保留取消、清理与提交检查。 |

### Phase 2（核心治本）

| 工单 | 精确写集 | 操作、预期收益与回滚 |
| --- | --- | --- |
| D · F32-03 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt`、`apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt` | 区分读取、旧引擎交接和新引擎打开。旧 close 一旦发起，在不可取消的最小边界内等到真实结果，再决定是否发布 B。取消时将安全关闭的 A 按原窗口语义停放并保留快照，清除活动引用，不自动重开。关闭失败阻止交接并保留原恢复证据。回滚先排空原生作业，保留同一引擎与副本。 |
| E · F32-05 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt` | 在既有数据库锁内提供 projectForStudyOutput(items) 一次取得候选与活动测试交集，沿用题目和位置身份，结果仅在此次输出使用。工具复盘、搜题、抽题与讲题绑定题、检索候选、关联引用统一应用；混合卷逐题遮蔽，保留本卷更严限制。可关联历史参考一并检查，不确定时中止该次敏感输出并提示。禁止持锁发网络，发送前复核活动范围。减少遗漏且避免复制整库状态。回滚保留严格拒绝与原快照，不能重放未确认输出。 |
| F · F32-06 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSearchGenerationTest.kt`（拟新增） | 仅 Workspace 串行分配 searchEpoch 和保存 searchJob。冻结词、字段、题型、请求模式，空提交也撤销旧代。成功、错误和 loading 同时核代，取消向上传播。关键词不可抢占时仍拦截迟到结果。先测 LIKE 与锁持有时间，本单不改索引。回滚先取消并等待已发检索，不移除旧代拒发。 |
| G · F32-07 | `apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherConfigStore.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/QWeatherProvider.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherEngineTest.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherNetworkRegressionTest.kt` | 在 EnvPreferences 同一同步区读取指定键组并保留现有查找次序。由 ConfigStore 产生一次性私有快照，Provider 接收取快照函数，含连通测试的未覆盖字段。仓储内路由重置、城市删除与 AI put 在同一序列校验代际，过期显式结束，不自动补发。保持原公开接口和白名单。回滚丢弃在途结果并清内存派生缓存，不回写凭据，不恢复过期任务。 |
| H · F32-08 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextBackConfirmationTest.kt` | 用仅内存待授权请求绑定原 profile、语言与当前页面，回调检查完整相等、有效配置、未保存中、模型可用和空闲，消费一次。变化时提示重新主动开始，离场清引用。不得把对象交给 rememberSaveable。回滚撤回待办申请，保留显式开始和权限校验。 |
| I · F32-10、F32-11 | `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt`、`apps/android/src/test/java/com/kiyori/runtime/performance/monitor/PerformanceMonitorLifecycleTest.kt` | 先令 closeWriter 返回 NoWriter、Sealed 或 Interrupted，所有退出点一次发布保留原因的终态，已封口才宣告保存。再将同一不可变窗口的六组统计改为单遍累积，帧不展开中间列表。用单调钟按轮扣除探针、追加、聚合，保留至少 100 ms 休息，不追赶补点。回滚先排空 sampler、同步 writer，性能改动可独立撤销，封口失败仍可见。 |

### Phase 3（长尾清债）

| 工单 | 精确写集 | 操作、预期收益与回滚 |
| --- | --- | --- |
| J · F32-04 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelTypesetting.kt`、`apps/android/src/test/java/com/kiyori/feature/documents/DocumentNovelTypesettingTest.kt` | 用有序段游标取代重复 indexOfFirst。用夹具计量每段偏差与 measure 调用，先证明断行等价，再对重复候选复用该次测量结果。保留字素、末字规则与校正精度，不引入全书缓存。收益以测量与帧数据判定。任一换行或源偏移漂移就撤回该算法。 |

## 6. 兼容性、风险与红线核对表

| 对象 | 白名单、风险与回滚边界 |
| --- | --- |
| 状态与数据 | FileManagerSessionStore 和 FileManagerViewModel 持会话与窗格，FileManagerPreferences 持偏好，历史只读。DocumentWorkspace 独占窗口与引擎，QuestionBankWorkspace 与原双库管理题库。保留目录指纹、旧回收根、归档密码箱、原文件、草稿、导出未知态、题目 ID 和建卷快照。撤代码不改库格式。 |
| 服务与权限 | WeatherRepository、EnvPreferences、SpeechServiceProfilesPreferences、SpeechToTextViewModel、PerformanceMonitor 各自持有原事实。工具与界面仅委托。保留免费源既有顺序、官方域白名单、显式权限、Root/Shizuku 原 owner、配置冻结、缺测、JSONL 与 pending。禁止跨源静默重试、主动外发、日志记录敏感内容及重启记录。 |
| 标识与进程 | 保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/` Java/AIDL、JNI、native 协议、历史路由、`.operit/config.json` 与 BuildConfig.OPERIT_MARKET_COMPAT_VERSION。:reader 不依赖 :app，:nightmare 原 MainActivity、HarnessViewModel、执行器及命名空间不动，:webtoapp:shell 独立，`libraries/terminal` 仅审父仓边界。 |
| 交付与恢复 | 保持原生 Kotlin/Compose 与既有 Android Rust/JNI，自有应用、辅助 APK 固定 0.1.0 / 1。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo 及 `apps/android/libs/office-runtime-arm64`、本地 AAR、local.properties、work/ 恢复证据。忽略输入缺失不计缺陷。ObjectBox 版本与 UID 备份不动。 |
| 文档 | 本轮只写审计草稿。根 README.md 与 README.en.md 默认不改，确需另改先记录目标读者、变更理由、权威来源、排版验证、双语核对。保留 docs/TODO/history/、许可证及历史 verification_pending 原义。 |

## 7. 防退化制度与自动化守卫设计

- A/B 使用本地临时目录和模拟能力矩阵。交换左右栏后用冻结目标提交，断言 archive、recycle、repo 不调用严格创建。用可注入的属性读取器使移动后首次探测为未知、后续可访问，断言从未调用清单删除。显式不存在分支才允许清理。
- D/J 在 JVM 调度器分别阻塞旧 close 和新 open，记录 busy、活动身份、引擎状态与快照存活序列。用 Robolectric 重放长中文、组合字符、emoji、跨段缩进和小数宽度，对比原文到显示偏移、行尾和翻页连续性。仅在同设备同输入比较排版成本。
- E/F 用合成卷和本地模型替身捕捉最终投影，不记录正文。活动测试与其他卷交集的标准答案、解析、考点及对错派生字段不得出现在受限输出。对照题仍遵守原模式。按 A 慢、B 快、A 迟错、空提交顺序断言只有当前代能发布。加入含答案字段的短词计划与实际候选计数。
- G 用屏障切换两组虚构配置，拦截器只比较成对标签，不打印请求。拒绝非官方 Host 和跳转，取消不能启动备源。路由清理后旧 AI 请求不得回填。新增架构检查阻止 provider 反向依赖仓储，保留原代理。
- H/C 用假权限回执与流式服务区分待授权、录音、结束、取消和自然完成。断言同 ID 配置变化零启动，取消后预览不再更新，不得重复追加正文，麦克风、租约及临时目录退出一次。
- I 注入单调时钟、假探针与可失败 writer。枚举三类租约、暂停、过期令牌与样本上限。断言最多一名采样者，末租约释放后无新采样，封口失败无成功提示。比较滑窗溢出、空值和非有限值下的新旧统计，性能回归单独依赖设备证据。
- 上述断言随工单接入现有测试入口。任何失败阻断相应改动，零匹配不算通过。设备验收单列，不将单测或构建结果替代现场。

## 8. 后续实测与 `verification_pending` 清单

仅供后续获准环境在源码根目录串行执行。以下命令均未运行。测试扩展随第 5 节工单提交，使用合成资料、离线替身或隔离测试设备，禁止复用个人数据。性能跟踪只采调度与帧统计，同机同输入同间隔重复记录中位和 P95，未建立基线前不承诺收益。

| 编号 | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| V32-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*FileManagerStorageManagementTest" --tests "*FileManagerArchivePaneTest" --tests "*FileManagerTransferPolicyTest"`。另在隔离设备经应用图标进入文件管理，交换窗格、撤销 SAF、切本地与远程 Linux | A。归档、回收、SAF 无误写，失权有说明。Linux 仅本地普通路径可映射，状态不串栏。 |
| V32-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*LocalFileRecycleBinTest"`，移动后注入读取异常，再模拟恢复冲突 | B。探测未知保留原路径记录及内容，已有目标不覆盖，不触发永久删除。 |
| V32-03 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*DocumentWorkspaceTest"`，补齐旧 close 交错，另在具备受保护输入的设备轮换 DOCX、XLSX、PPTX 与文本 | D。关闭完成前不解锁，失败保副本，取消后不把 CLOSED 显示为活动可编辑，始终单引擎。 |
| V32-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*DocumentNovelTypesettingTest"`，设备重复窄屏改字号和翻页，`adb shell dumpsys gfxinfo com.kiyori framestats` | J。偏移与段界不漂移，记录 measure 次数、帧分布与内存，优化无收益或尾延迟恶化则不合入。 |
| V32-05 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankCoreAndToolsTest"`，合成同题跨会话、不同位置与讲题参考交集 | E。工具 JSON 及模型替身输入均按当前活动范围保护，交卷后依原规则释放，旧卷快照不改写。 |
| V32-06 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*QuestionBankSearchGenerationTest" --tests "*QuestionBankCoreAndToolsTest"`，分档合成大库，FTS5、FTS4、短词、混合模式和输入法重提 | F。迟到请求不写结果、错误或忙态。记录锁等待、候选数、峰值堆及取消到退出时间，结果顺序符合当前模式。 |
| V32-07 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*WeatherNetworkRegressionTest" --tests "*WeatherCachePolicyTest"`，仅模拟服务，切换配置、来源、城市及定位缺测 | G。无混代、无跨源错误复用，拒绝非法主机和跳转。四级位置、六级名称次序符合代码，已配和风失败不隐式转免费。 |
| V32-08 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*SpeechToTextBackConfirmationTest"`，延迟授权、同 ID 编辑、离场和重新进入 | H。配置已变或旧回执均零启动，稳定输入仅启动一次，凭据不进入保存状态。 |
| V32-09 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*SpeechToTextViewModelTest"`，流式尾帧与取消交错，另在隔离设备验证麦克风被占用与返回 | C。取消至 IDLE 无识别态回跳，失败及取消正文不变，自然完成追加一次，可再次取得麦克风。 |
| V32-10 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*PerformanceMonitorLifecycleTest"`，模拟 3,600 点、同步或改名失败，`adb shell dumpsys activity services com.kiyori` 核对设备租约 | I。失败保留中断提示及可用原件，成功才报保存，撤悬浮不影响记录，无租约时服务退出且无采样。 |
| V32-11 | verification_pending | `adb shell perfetto -o /data/misc/perfetto-traces/kiyori32.pftrace -t 30s sched freq gfx view`，同机对比空闲、预览、记录、悬浮和暂停，另用 `adb shell dumpsys meminfo com.kiyori` | I。窗口满 180 点后对比调度、分配、相邻时间戳偏差与 P95，结果等价，暂停不补点，主线程开销不回退。 |

### 可核验源码摘录

#### F32-01 · FileManagerViewModel.canCreateHere

`apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt:328-330`

```kotlin
    val canCreateHere: Boolean get() = !isWriting && !isLoading && error == null && !isRecycleBin && !isBrowsingArchive
    val canPasteHere: Boolean get() = canCreateHere && fileManagerSupportsManagedFiles(currentEnvironment) &&
        fileManagerSupportsManagedFiles(clipboardSourceEnvironment) && clipboardFiles.isNotEmpty()
```

新建门槛检查当前 UI 状态，紧邻的粘贴还检查环境。应对同一浏览位置分别验证严格新建与粘贴。

#### F32-01 · executeNoReplaceCreateTool

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/NoReplaceCreateTool.kt:28-31`

```kotlin
    if ((parameter("create_mode") != "no_replace" && !textCopy) || backendEnvironment != "android" ||
        !environment.equals("android", true) || path.startsWith("content:", true)) {
        return result(false, "此位置尚不支持不覆盖新建", FileCopyErrorCode.UNSUPPORTED)
    }
```

提交端明确拒绝非 Android 后端或 content 路径。入口提示应与此保持一致，不能转用允许覆盖的创建操作。

#### F32-02 · LocalFileRecycleBin.recycle

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:45-48`

```kotlin
        } catch (failure: Exception) {
            // 只有确认 payload 未产生才允许清理空记录，不删除状态不明的用户内容。
            if (!Files.exists(entry.resolve("payload"), NOFOLLOW_LINKS)) {
                try { Files.deleteIfExists(entry.resolve("record.properties")); Files.delete(entry) }
```

存在性未知时 exists 也可能为 false。此分支先删路径记录，验收需证明只有确认 payload 不存在时才清理。

#### F32-03 · DocumentWorkspace.open 交接顺序

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:705-708`

```kotlin
                    checkWindowCapacity(resuming = resumed != null, incoming = loaded)
                    closeOffice()
                    ensureActive()
                    parkCurrent()
```

切换前先关旧引擎，随后检查取消并停放旧文档。要在旧 close 尚未完成时触发取消。

#### F32-03 · DocumentWorkspace.open 取消分支

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:731-734`

```kotlin
            } catch (cancelled: CancellationException) {
                // Engine 的 native 作业属于进程 scope；取消读取不能当作它已退出或直接删副本。
                if (officeOpenStarted) withContext(NonCancellable) {
                    try { closeOffice() }
```

这里以新文档是否已启动打开作为保护条件。旧关闭等待被打断的场景须单独观察。

#### F32-03 · DocumentWorkspace.cancelLoading

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:959-963`

```kotlin
        val cancelled = loadJob
        generation++; cancelled?.cancel(); loadJob = null
        scope.launch {
            cancelled?.join()
            busy = false
```

等待的是被取消的加载任务。判定可继续操作还需比对旧引擎实际关闭状态。

#### F32-04 · documentNovelJustifiedText

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelTypesetting.kt:148-150`

```kotlin
            repeat(12) {
                spacing.value = (low + high) / 2f
                val candidate = measurer.measure(buildParagraph(), style, constraints = Constraints(maxWidth = width))
```

每个偏差行在二分中调用整段测量 12 次。统计调用数时要区分缓存命中与实际塑形成本。

#### F32-05 · get_practice_session 的 testActive

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:879-882`

```kotlin
                val testActive = session.mode == PracticeMode.TEST && session.status == "active"
                val filteredItems = when (filter) {
                    "wrong" -> if (testActive) emptyList() else session.items.filter { it.isCorrect == 0 }
                    "unanswered" -> session.items.filter { it.answeredAt == null }
```

这里的活动判断取自正在复盘的会话。应另设历史卷与另一份活动测试共享题目的场景。

#### F32-05 · get_practice_session 的 serializeQuestion

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:908-911`

```kotlin
                                val q = if (testActive) {
                                    slot.question.copy(answer = null, normalizedAnswer = null, point = null, explanation = null)
                                } else slot.question
                                serializeQuestion(q)
```

当前活动卷已有字段遮挡。复核重点是非活动卷中相同题目是否也受保护。

#### F32-05 · streamStudyAnswer 组装参考

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt:88-90`

```kotlin
                    if (!q.answer.isNullOrBlank()) appendLine("标准答案：${q.answer}")
                    if (!q.point.isNullOrBlank()) appendLine("考点还原：${q.point}")
                    if (!q.explanation.isNullOrBlank()) appendLine("标准解析：${q.explanation.take(800)}")
```

非空答案、考点和解析进入参考文本。须在最终投影前检查活动测试交集，这几行不能证明已有真实数据外发。

#### F32-06 · QuestionBankWorkspace.executeSearch 提交

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:991-996`

```kotlin
        if (q.isEmpty()) {
            _state.update { it.copy(searchResults = emptyList(), searchLastQuery = "") }
            return
        }
        scope.launch {
            _state.update { it.copy(searchLoading = true, searchQuery = q) }
```

空查询只更新结果和末次查询，非空会再启动协程。需要覆盖慢请求之后清空查询。

#### F32-06 · QuestionBankWorkspace.executeSearch 发布

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:1045-1050`

```kotlin
                _state.update {
                    it.copy(
                        searchLoading = false,
                        searchResults = results,
                        searchLastQuery = q,
                        searchUsedMode = st.searchMode,
```

成功路径直接回写结果与忙态。受控倒序返回时，只有最新一轮可发布，旧错误也应受相同约束。

#### F32-07 · WeatherRepository.qweatherProvider

`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:62-65`

```kotlin
    private val qweatherProvider = QWeatherProvider(
        rawHostProvider = { configStore.readQWeatherHost() },
        rawKeyProvider = { configStore.readQWeatherApiKey() },
    )
```

地址和凭据由两个独立读取函数提供。交错更新用合成配置对核验，不输出凭据。

#### F32-07 · WeatherRepository.fetchBundleForAi

`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:648-651`

```kotlin
            dailyDays = dailyDays,
        )
        aiQueryCache.put(bundle)
        return bundle
```

网络完成后直接放入 AI 查询缓存。清空后让同来源旧请求迟到，核对是否重新写入。

#### F32-08 · SpeechToTextScreen 权限申请

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:794-797`

```kotlin
                                    } else {
                                        pendingPermissionProfile = selected.id
                                        permission.launch(Manifest.permission.RECORD_AUDIO)
                                    }
```

待授权信息在此只保存所选 ID，需测相同 ID 在系统弹窗期间发生编辑。

#### F32-08 · SpeechToTextScreen 权限回调

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:201-204`

```kotlin
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val requestedProfile = pendingPermissionProfile
        pendingPermissionProfile = null
        if (granted && currentScreen && profile?.id == requestedProfile && !state.busy) profile?.let { model.start(it, language) }
```

当前页、ID 和 busy 均受检查。仍需核对回调时配置与语言是否对应发起授权的版本。

#### F32-09 · SpeechToTextViewModel.cancel

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:161-164`

```kotlin
    fun cancel() {
        if (!mutableState.value.busy) return
        mutableState.update { it.copy(phase = TranscriptionPhase.CANCELLING) }
        task?.cancel()
```

先置取消中，再取消任务。此时仍符合第 43 行的 busy 定义。

#### F32-09 · SpeechToTextViewModel 实时预览

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt:102-106`

```kotlin
                            engine.transcribePcmStream(pcmFlow, language) { partial ->
                                // 仅用于实时预览区展示，严禁写入最终正文 state.text。
                                mutableState.update { current ->
                                    if (current.busy) current.copy(interimText = partial) else current
                                }
```

迟到的预览只判断 busy，可能继续改写临时文本。最终正文的取消检查应独立验收。

#### F32-10 · PerformanceMonitor.closeWriter

`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:261-265`

```kotlin
                withContext(Dispatchers.IO + NonCancellable) { closing.finish() }
            } catch (error: Exception) {
                KiyoriLogger.e("PerformanceMonitor", "记录封口失败，保留中断文件", error)
                reportError("记录封口失败；原始中断文件已保留")
            }
```

封口异常已报告，但调用点未收到成功与失败的区分。应保留中断文件及可见失败。

#### F32-10 · PerformanceMonitor.reconcile 自动封口

`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:306-310`

```kotlin
                            recordStartedMs = null,
                            paused = true,
                            running = false,
                            error = "已达到 ${PerformanceRecords.MAX_SAMPLES} 个样本上限，记录已自动封口保存",
                        )
```

达到样本上限并调用 closeWriter 后无条件设置保存提示。失败夹具需核最终可见状态。

#### F32-11 · PerformanceMonitor.computeLiveStats

`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:332-335`

```kotlin
    private fun computeLiveStats(history: List<MonitorSample>): LiveSessionStats {
        if (history.isEmpty()) return LiveSessionStats()
        val allFrames = history.flatMap { it.frameTimesMs }.filter { it > 0.0 && it.isFinite() }
        val janks = allFrames.count { it > 16.67 }
```

每个窗口都会展开、过滤帧值并计数。用不同帧量复测聚合耗时，不能从窗口长度推定卡顿。

#### F32-11 · PerformanceMonitor.reconcile 周期间隔

`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:311-313`

```kotlin
                        break
                    }
                    delay((config.intervalMs - sample.samplingMs).coerceAtLeast(100))
```

等待时仅扣除探针耗时，保留 100 ms 下限。慢追加和慢聚合分别注入，按实际采样起点间隔判断漂移。
