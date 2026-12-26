---
id: "31"
wave: 7
title: "播放器、小窗、音乐、剪辑与图片编辑工作台边缘态审计"
category: "剩余产品业务域深度体检与健壮性/安全审计"
scope: ["apps/android/src/main/java/com/kiyori/runtime/player", "apps/android/src/compatibility/java/com/ai/assistance/operit/core/player", "apps/android/src/main/java/com/kiyori/feature/player", "apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime", "apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio", "apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing", "apps/android/src/main/java/com/kiyori/data/imageprocessing", "apps/android/src/main/java/com/kiyori/runtime/imageprocessing"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 8
  p2: 2
verification_pending_items: 10
---

# 31 播放器、小窗、音乐、剪辑与图片编辑工作台边缘态审计

**先保住已有编辑，再收紧发布与交接。** 最值得优先复核的是重建后丢弃草稿可能删除已有文件、异步 AI 分支可能覆盖后续人工修改，以及导出取消后调用方可能等不到结果。本篇完成的是静态取证，未证明用户已经丢失数据、设备已经卡死或实测峰值超限。

## 1. 审计目标、范围、前置基线与扫描方法

按双方 `AGENTS.md`、报告库 `CONTEXT.md` 和源码 `CONTEXT.md:49–51、72–73`，追踪从用户操作到资源交接、异步回执、提交与回收的路径。只评估现有能力。源码根 `F:\Project\Kiyori`，下文代码与文档均相对该根。报告库根 `F:\Project\Kiyori-Reports`，稿件仅在获准的 work 包内。未运行仓库脚本、构建、单测、Lint、设备、联网或 Git 写操作。

**已有基线覆盖范围。** 报告库 `04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md:174` 与 `work/20261226-wave0-arch-deadcode-docs/plan.md:1855、1869、1879、2579、2653、2659` 已索引大型文件和异常处理候选，目录名与批次 ID 顺序不同。报告库 `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:1724–1727` 和 `work/20261226-blueprint-e-perf-apk/blueprint.md:29` 已覆盖 RealSR 二进制与符号，31-G 与 C02 串行且不调整打包。本篇只计可定位的状态变化。源码 `docs/TODO/kiyori_browser_product_completion/23_video_floating_window.md:8` 已记录全屏转小窗等待 ACK，`docs/TODO/media_studio_refinement/index.md:23–27` 有历史本地验证，`docs/doc-src/contracts/image_processing.md:72` 列出既有图片用例。历史结果不代替本次验收。

本轮相邻篇均在报告库 `work/full-audit-2026-12-26/reports/`，以下按其发现编号对接。

| 既有责任 | 本篇增量 |
| --- | --- |
| F04-01、02、04，外部 EDIT 返回、旧全屏宿主销毁和外观 | 只追小窗反向请求时的原生令牌，以及编辑器重建后对草稿文件的操作 |
| F05-02、03、07、11，解绑、原生取消等待、终态传递、回调体积 | 只检主进程发出命令之前及接收结果之后的应用层提交，不重计 2.5 秒等待 |
| F13-01，视频发声准入、耳机和焦点恢复 | 只检切视频保存的音乐位置归属，保持手动恢复 |
| F14-03，吸附排序与手势输入 | 检查双通道预览每帧执行的时间轴求值，排除吸附表 |
| F18-01、06、08，通用解码、内存事件和扫码等入口 | 计算编辑器特定图层同时存活的缓冲与超分锁外分配 |
| F24-06，骤停后的分析与录音暂存 | 检查仍存活的导出任务、占位、探测与正式发布 |

**方法。** 以第 2 节八个互斥目录为分母，用 `rg --files -g '*.kt'` 计文件，以 `rg -n -g '*.kt' '正则' 目录` 逐目录计匹配文件及不同命中行。包含注释和导入，单行多次匹配只计一行。随后定向读取命中函数、调用方、异常出口、反向条件和现存测试。测试及文档不纳入分母。未遍历第三方解码器内部或把关键字数当缺陷数。

## 2. 现状量化画像与热点分布

| 源码目录 | 检索正则 | Kotlin 文件 | 命中文件 | 命中行 |
| --- | --- | ---: | ---: | ---: |
| `apps/android/src/main/java/com/kiyori/runtime/player` | `surfaceLease\|musicPlaybackGate\|musicRevision` | 50 | 3 | 109 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player` | `[Ss]urface\|[Ff]ocus` | 14 | 9 | 191 |
| `apps/android/src/main/java/com/kiyori/feature/player` | `[Ss]urface\|onRestore` | 24 | 10 | 101 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime` | `cancel\|[Pp]robeMedia` | 5 | 3 | 29 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio` | `resolveTimeline\(\|totalDurationMs\|mutateProject\(\|exportJob` | 16 | 11 | 130 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing` | `persistDraftInternal\(\|stampPersistGen\(\|[aA]ssetLease` | 7 | 1 | 36 |
| `apps/android/src/main/java/com/kiyori/data/imageprocessing` | `[Pp]ersistGeneration\|[Mm]emory\(\|[Aa]rray\(\|createBitmap\(` | 8 | 7 | 77 |
| `apps/android/src/main/java/com/kiyori/runtime/imageprocessing` | `[Aa]lpha\|memory\(\|createBitmap\(` | 1 | 1 | 23 |
| 合计 | 各行独立口径，竖线表示正则或 | 125 | 45 | 696 |

**命中最集中的五个文件。** 各目录指标不同，下列排序只帮助选择抽查入口。

1. 105 行，`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:87` 的 musicPlaybackGate 与同文件租约切换。
2. 66 行，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:64` 的 exportJob 与同文件工程修改、时长查询。
3. 62 行，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:443` 的 attachSurface 和远端操作。
4. 36 行，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:304` 的 acquireAssetLease 及保存调用。
5. 35 行，`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderEngine.kt:31` 的 checkMemory 及数组、位图分配。

## 3. 制度性与根因诊断

- `docs/doc-src/dev-core/PLAYER_ARCHITECTURE.md:28、50、92` 和 `docs/doc-src/architecture/music_player.md:240–247` 将播放事实交给 Session。当前 UI 的“无当前 owner”可包含正在 attach，音频展示态也可能同时包含上一曲的运行时和下一曲的解析请求。传输身份检查有效，但切换入口没有统一判定哪项资源可以转交。
- `docs/doc-src/contracts/toolbox_workbench.md:91–108` 要求同一渲染规则、导出复核及整计划回滚。现有锁能保护单次修改，无法让若干独立修改自动成为一次事务。异步开始、原生完成、文件发布、等待者收到结果是四个不同时间点。只在协程体内收尾无法覆盖尚未执行的协程。
- `docs/doc-src/contracts/image_processing.md:37、53、60–68` 分别约束可见文档、峰值、版本与透明图。写入顺序不能证明两个编辑器来自相同版本，保存频次也不能给旧基线更高的修订号。单次堆快照和模型文件锁各有用途，覆盖不到同时运行的图层缓冲、预览和锁外透明图处理。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F31-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1311` | 小窗正在连接时恢复全屏可丢失原生回执的接收对象 | 反向租约前置条件缺失 | 中 | 需兼容设计 |
| F31-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1067` | 视频抢占正在解析的新曲时，旧曲位置可写入新曲快照 | 播放位置未绑定加载身份 | 中 | 否 |
| F31-03 | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:302` | 混合计划先提交同步部分，异步结果可覆盖人工编辑或被误报为已执行 | 事务范围与成功判定不同步 | 高 | 需兼容设计 |
| F31-04 | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2379` | 调度前取消可留下永久活跃状态和未完成的工具等待者，发布附近也可能丢失真实结果 | 作业终态归属 | 高 | 否 |
| F31-05 | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:277` | 探测缺失仍发布为成功，成品验证可能只剩非空 | 复核失败被转成成功摘要 | 中 | 需兼容设计 |
| F31-06 | P2 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt:534` | 稳定工程的播放循环和预览选择重复创建完整时间轴 | 只缓存部分调用方 | 中 | 否 |
| F31-07 | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:1682` | 丢弃已自动保存的编辑时可能还原失败，重建后还可能误删已有草稿 | 基线来源与撤销写入不匹配 | 高 | 需兼容设计 |
| F31-08 | P1 | `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt:249` | 第二实例基于旧内容生成更大序号，仍可覆盖先完成的修改 | 缺少预期前版比较 | 高 | 需兼容设计 |
| F31-09 | P1 | `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderPlan.kt:183` | 隐私图层按一个附加缓冲估算，实际遮罩、整图数组及模糊块可同时存活 | 按功能开关估算内存 | 中 | 否 |
| F31-10 | P2 | `apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:38` | 超分倍率超限前可能已全图解码，多实例还可在模型租约外并行拆分与合成 | 校验和资源准入次序 | 中 | 否 |

### 播放画面与音乐

**F31-01 · attach 已发出，恢复意图先到。** `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingSurfaceView.kt:43–48` 在纹理可用后登记并 attach。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:2453–2506` 调用 beginPendingPlayerSurfaceAttach 并把命令号写入 pendingSurfaceLease。此时 nativeState 为 ATTACHING，currentOwner 仍为空。`apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:60、121–124` 的控制层初始可见，恢复按钮允许 currentOwner 为空。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:251` 的 onRestore 复核展示态后调用 requestFullscreenFromFloating。

若此时恢复，`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1315–1335、3228–3239` 走空 owner 分支，换目标并丢弃旧 pending。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt:58–59、67–80、223–236` 的 preparePlayerSurfaceLease 沿用原生状态，launch 又要求 DETACHED，因此既没有全屏启动号，也没有旧回执的接收对象。远端 `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:491–496` 回传 onSurfaceAttached 后，主进程 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:259–264、2675–2679` 对成功和失败都按 pending 命令号筛选。旧 ACK 无法推进原生状态，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:156–162` 还可能移除小窗。黑屏发生率待测。

反证是正向切换已有 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt:274–276` 的 canRequestPlayerFloatingTransfer，`apps/android/src/test/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicyTest.kt:12–25` 从 FULLSCREEN 出发验证等待。ACTIVE 后再恢复也有完整 detach 分支。另须把同角色换 token 纳入测试，`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt:95–140` 在无 current 且角色相同时允许创建下一代，不能覆盖仍在途的命令。

**F31-02 · 选曲和原生位置来自两次播放。** 设 A 正在 90 秒，用户选网络曲 B 从 0 秒开始。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:873–886` 先暂停 A，更新队列为 resolving 的 B，待 URL 返回才调用 playResolvedMusic。此间打开视频，open/openQueue 在 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1157–1178` 调用 suspendMusicForVideo。1067–1074 行先清解析标志，再仅凭 AUDIO_ONLY 把原生 A 的 positionSeconds 写给 B。2368–2374 行 close 有同型路径。保存时 B 已 suspended，1077–1086 行会保留该错配。940–953 行手动恢复未结束的队列时把保存秒数传回 playMusic。实际听到的位置还取决于曲长及解码端 seek。

焦点许可已有防护。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/MusicPlaybackService.kt:67–72、114–117` 丢焦暂停，取得焦点才确认当前请求，`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1049–1058、2565–2569` 还要求音频加载时画面已分离且许可有效。`apps/android/src/main/java/com/kiyori/runtime/player/MusicSystemProjection.kt:40–49` 已识别 resolving、suspended 与源身份，保存位置未使用同等约束。切换到“听视频”保留独立临时队列，`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:799–806、836–839、1084` 有备份、恢复和拒写保护，不能把该临时条目写为普通音乐。

### 剪辑工程、导出与时间轴

**F31-03 · 计划有两套完成标准。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2230–2244` 将工程 ID 与修订传给 executeInstruction。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:32、54–58、262–313` 限制 40 动作，识别四类异步分析并先分组。同步路径 426–462 行在一个候选工程上逐条验证，失败返回原件；`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspaceAndToolsTest.kt:207–230` 用四个同步动作验证一次撤销。不能把这项保护外推到混合计划。

- 同步部分先提交。随后 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:321–356` 只对比工程 ID，显式 clip_id 查无此项也可落到首片段。纯异步计划不经同步修订检查。异步抛错时已提交的同步内容没有随之撤销。
- `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:1962–1999` 按旧 targetClip 生成分段，再在现工程按 ID 替换。同 ID 剪辑若在分析时改速或裁短，新参数可能被旧副本覆盖。2192–2221 行字幕替换按当前范围过滤，也可能删除等待期间新增的同范围字幕。2507–2563 行 mutateProject 默认记撤销，只有传入 expectedBaseRevision 才检查修订，每个实际更改都可能再入栈。
- 即使切工程提前 break、没有可分析的片段，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:363–385` 也按 asyncActions.size 报告执行数，读取当前工程修订。只含一个无目标动作就可走 succeeded=true。135–145 行上层依此判断是否失败。需在单一提交点决定报告，不可事后调用多次 undo 把并发人工编辑一并撤销。

**F31-04 · 最早与最晚两段取消。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:45、2311–2334、2356–2396` 使用 IO scope，先置 PREPARING 再默认 launch。工具入口另建无父 CompletableDeferred，只有协程体内完成它。2477–2494 行 cancelExport 将活跃作业置 CANCELLING 再 cancel。若取消早于协程首条执行，runExportLifecycle 的 catch 根本不进入，deferred 未结算。结合 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioModels.kt:930–934` 和 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2497–2501`，CANCELLING 仍算 active，重置和再次导出都可能被拒。工具调用方自身超时只会结束等待，不能纠正工作台状态。

晚取消也有窗口。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:68–93、227–253、309–334` 的媒体复制每轮检查取消并同步文件描述符，最后一次检查与移动之间仍可取消；SRT 直接 writeText 后移动。引擎在 IO 上发 COMPLETED，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2416–2454` 已处于 CANCELLING 时拒收进度，普通成功分支只清作业并写成功事件，无法保证重置终态。若取消异常先返回还可能显示 CANCELLED 而成品已存在。该项不依赖 FFmpeg 原生取消超时，单独用 SRT 即可安排交错。

**F31-05 · 校验异常和探测结果为空。** `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:143–159` 为执行和探测分配独立 requestId。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:191–216` 拒绝原生取消、不成功及空文件，随后 verifyExportedMedia 在 277–280 行将探测异常折叠为 null，缺 mediaInformation 直接返回非空摘要。285–305 行有探测信息才检查流，GIF 免音轨必需检查却不拒多余音轨，时长仅用于文案。正常协程随后仍能进入 228–245 行正式发布。摘要虽明示“文件非空”，调用端仍收到成功。若协程确已取消，复制循环的 ensureActive 仍可阻断，不能据此断言取消必定发布。

已有清理值得保留。358–393 行用 createNewFile 拒绝已有目标；254–268 行在不可取消区清理 part、零长占位与会话目录。删除返回值未验，非空成品不会被该路径回收。324–334 行捕获任意异常后使用普通替换移动，不能承诺所有文件系统上都原子；SRT 无媒体探测需求，但其写入也未走 fd.sync。跨进程原生命令停止凭据仍由 F05-03 处理。

**F31-06 · 一个播放循环至少存在三次完整求值的路径。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt:200–205` 记住了一份 resolvedTimeline，activeFrame 与 activeTransition 却按 playheadMs 调项目方法。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioModels.kt:747–765、790–793` 每次查时长、视频或转场均重新 resolve。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt:529–546、569–575` 的正时长、未跳转循环查时长和视频，再经 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:580、681` 两种布局之一回调 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:1636–1639` 查时长作钳制。这条分支在不计算重组时已有 3 次完整求值。若播放头变化且预览重组，再有上述两次。

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaRenderPlan.kt:400–486` 分配跨度、转场和重叠数组，扫描主轨和音频、文字、画中画。仅以每轮 N 个视频且不计曲线开销估算，这三次会构造 3N 个 ClipTimelineSpan。N=500 时为 1,500 个逻辑对象构造点执行，未测 ART 实际分配或帧率。转场有 45% 上限与连续重叠保护，半开区间优先入段和尾部延长必须同源保留。

### 图片编辑、草稿与超分

**F31-07 · 同一“不保存”操作有两种失效方式。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:919` 调 discardDocumentToHub。正常打开草稿会在 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:1590–1597` 设置 openedFromDraftBaseline。1045–1068 行 commitSnapshot 把修订从 r 增到 r+1，1506–1511 行延迟 450 ms 自动保存。若已落盘，1682–1704 行 stampPersistGen 只提高基线的保存代际和时间（350–351 行），`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt:249–255` 优先拒绝低修订。ViewModel 已清内存并忽略 false，仍调用离开回调，重开可见本应丢弃的内容。`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorDeepRegressionTest.kt:593–604` 应用曝光后立即丢弃，未先等 r+1 落盘，也只等内存文档为空。

另一分支是新 ViewModel 从 SavedStateHandle 恢复。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:309–324、855–875` 读盘并 publishNewDocument，初始化 cleanBaselineContentHash，未像 openDraft 一样设置 openedFromDraftBaseline。若用户在下一次明确保存前编辑并选择丢弃，1694–1698 行将空基线当新建，调用 `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt:282–294` 对同 ID 主件、备份、临时件及缩略图执行删除并设墓碑。此路径以真实重建、读盘成功、无后来显式保存且确实选择丢弃为条件。复用同一 ViewModel 的普通旋转不足以证明。不能把缺失来源当成删除授权。

**F31-08 · 版本更大不代表编辑基线更新。** `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt:79–110、216–260` 的共享锁、墓碑、高 schema 拒写与相同版本不同 hash 拒写均有效。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:243、340–351` 的 persistGenSeq 归各自实例。构造两个编辑器同读 r=3、g=5，A 改图层提交 (4,6)，B 在本地旧基线上做两个修改再保存 (5,7)。即便 B 的第一次保存被拒，单看第二次版本也比 A 大。另一路是两者均在修订 4，B 再次保存获得更高 g，同样绕过等版本哈希条件。现有 API 没有携带 B 所见的最后提交前版。1553–1579 行只在 saved 为真时更新成功信息，2789–2793 行 onCleared 还会另启 IO 保存。重复写同一编辑器的最新设置需继续允许，`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorDeepRegressionTest.kt:185–204` 已明确这一点。并发场景需要两个活跃实例编辑同 ID，不推断所有入口都能启动第二窗口。

**F31-09 · 逐个计数仍在使用的工作缓冲。** 以无全局空间调节、单个可见非空隐私遮罩、工作与输出同为 P 像素、ARGB_8888 为例。`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderPlan.kt:173–184` 估计 (1+1)×4P+2×4P=16P 字节。`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderEngine.kt:31–36、1055–1085、1226` 在实色遮挡混合前同时保有目标 Bitmap、遮罩 Bitmap、maskPixels、basePixels、effectPixels 五份，像素与数组载荷合计约 20P。取 4000×3000，预估 192,000,000 B，对照载荷 240,000,000 B，相差约 45.8 MiB。未计行对齐、分配器、复用与运行时优化，不能把该差值直接解释为 Java 堆净增长。

同文件 842–873、896–912 行的模糊分块已有预乘和 halo，最大半径 64 时内部块边长至多 512+2×194=900；八个 FloatArray 仅元素可达 25,920,000 B，另有块输入与整图输出。不能把互不重叠阶段简单相加。`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageFiles.kt:331–335` 按可用堆另留 24 MiB、磁盘留 16 MiB，无法保证覆盖所有 Bitmap 原生分配。实际 OOM 与门槛需真机采样。

**F31-10 · 保留透明通道，前移可确定的拒绝。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorToolPanels.kt:1709` 的入口检查 busy 与文档。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:1960–2012` 冻结文档、校验素材和模型、取素材租约，底图直接用资源，合成图先渲染为 PNG。`apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:37–67、143–146` 先 decode 再查透明像素，之后才验输出倍数。`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageFiles.kt:212–226` 已查输入像素和内存，不能据此断言会解出超限输入。以 `apps/android/src/main/assets/image_processing/models.json:11` 的 4 倍模型和 2000×1500 底图为例，输入 300 万像素可过尺寸检查，但输出 4800 万必超过 `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageGeometry.kt:7–9` 的 3200 万。可在读取像素前拒绝。

透明图在 `apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:75–93、97–136` 把全透明位置的 RGB 填中灰，将 Alpha 写入不透明灰度图，滤波放大后取红通道回写，输出 PNG 并 finally 回收。合并期约有 4I+12O 字节像素载荷（I、O 为输入输出像素），65 行预检 8I+12O 已覆盖这四张理想位图，不能重复归为 F31-09。问题在于 `apps/android/src/main/java/com/kiyori/data/imageprocessing/RealSrModels.kt:122–125` 的锁只包围 run，拆分早于加锁，合并晚于释放。两实例同时开始时各自可先通过内存快照；一个正合并时另一个可进入原生处理。中灰填充对细边视觉的影响、不同设备插值误差以及 `apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:171–185` 的子进程停止均需实测，未断言已丢 Alpha。

## 5. 分阶段打磨与重构方案

按写集分单。一个文件只归一单，跨单功能按下列依赖串行合入。各单同时拥有相应测试，新增类型只作内部实现，不改变入口、协议或数据格式。

### Phase 1（低风险快赢）

- **31-A，F31-05，并为 F31-04 留出提交点。** 只改 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt` 和拟新增 `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaPublicationTest.kt`。将 verifyExportedMedia 收敛为显式失败或已验证结果，原样抛取消，按格式检查流，GIF 禁音频。可用时长仅按对应编译计划及已验证的编码容差核对，不把缺元数据等同零时长。SRT 走同目录写入、sync 和发布，不要求 ffprobe。只在预留归属可确认时删除空目标，清理失败可见。原子移动不可用则明确失败。提供内部 `commitIfCurrent(jobId, move)` 参数接收 D 单的发布仲裁，保留旧调用的源码兼容直至联合合入。目标是探测失败零发布。正常格式误拒或目标被替换时撤该单，保留用户原件。
- **31-B，F31-09。** 只改 `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderPlan.kt`、`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderEngine.kt`、`apps/android/src/test/java/com/kiyori/data/imageprocessing/ImageRenderEnginePixelTest.kt`。让图层算法和估算共享块大小、halo 和模式参数；内部 `estimatePeakBytes(planInputs): Long` 按解码、图层、几何、编码的同时存活集合取最大值。先按五缓冲修正，再将遮罩读取和混合改为可取消的条带，保留预乘、采样原点及块边界。若像素偏差或峰值反升，撤条带改动，保留准确的资源检查。

### Phase 2（核心治本）

- **31-C，F31-01、02。** 独占 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt`、`apps/android/src/test/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicyTest.kt`、`apps/android/src/test/java/com/kiyori/runtime/player/MusicPlaybackPolicyTest.kt`。共用 `canRestoreFullscreen(lease)` 判据，Busy 时保持原 pending 和命令号直到 ACK 或显式失败，按钮同步禁用；换 token 时分离已发送操作与下一个候选，旧 ACK 仅完成旧 owner 的释放。对 suspendMusicForVideo、close、saveMusicSnapshot 在清除 resolving 之前按当前已加载条目标识、加载代际及许可归属选择位置。保留用户给 B 的起点，重复同 URI 也要区分两次播放，不能直接比较队列与重新生成的 requestId。退出仍手动申请焦点。与 04、13 的 Session 工单串行。若出现双展示、重复启动或用户暂停后复播，撤本单，保留原有授权和暂停门禁。
- **31-D，F31-03、04，依赖 A。** 独占 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspaceAndToolsTest.kt`。按以下两个内部步骤串行评审。长时分析和 FFmpeg 不得持有 workspaceLock。
  1. 让分析返回候选变换和结构化原因，按计划顺序在局部候选上运行。显式目标不存在即拒绝，单独智能任务也传预期修订。提交前检查取消与任务代际，唯一一次 `applyBatchTransaction(expectedProjectId, expectedBaseRevision, …)` 在锁内比较基线。任一失败丢弃候选、释放分析临时物，不改正式工程、撤销栈和落盘队列。成功报告只取 MutationOutcome 和实际完成数。若单步撤销或同步四动作回归失败，撤回候选重构。
  2. 统一 UI 与工具启动，先注册含 jobId、generation、结果和终态的任务，再启动，安装 `invokeOnCompletion` 覆盖协程体未执行的取消。由 Workspace 的 `finishOnce(gen, outcome)` 唯一结算状态、作业和等待者。A 单的提交回调在短锁内仲裁取消与最终移动，耗时复制和同步在锁外。取消先赢则不发布，移动先赢则保留真实成品并报告已提交，旧代不能清后继状态。进程仍写入时复用 05-F 的停止确认，不擅删目录。若回调双发或等待者悬挂，按 D 后 A 顺序撤发布改动。
- **31-E，F31-07、08。** 独占 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt`、`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorDeepRegressionTest.kt`、`apps/android/src/test/java/com/kiyori/data/imageprocessing/ImageDraftStoreAndFaultTest.kt`。首次读盘、显式保存和重建统一登记来源及已确认前版。StoreCoordinator 在同一锁内校验 `saveIfCurrent(expectedVersion, document)`，按文档、修订、代际和摘要匹配；保存、离场刷新、丢弃和删除使用同一个会话写序列，拒绝冲突时保留编辑态。丢弃前等本会话在途写结束，已有基线以更高修订恢复其内容，只有能证明为本会话新建且版本未被其他实例接管才删除。不能确认重建前基线时保护磁盘并显式提示，不伪造还原。成功后才释放素材、离场及通知。禁用 force 绕过冲突。若兼容读取、撤销或墓碑回归，撤写入策略并保留主备文件，禁止批量重写。

### Phase 3（长尾清债）

- **31-F，F31-06。** 独占 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioModels.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaRenderPlan.kt`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt`、`apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaProjectCompilerTest.kt`。在不可变 MediaProject 快照内按实例惰性复用同一 ResolvedTimeline，派生字段排除序列化及相等性，确保 copy、撤销、重开和手势中间态重新求值。统一直接 resolve 与 resolveTimeline 入口，避免递归。预览查询只消费该投影，先复用再评估索引。目标是每个被读取的稳定快照仅完整解析一次；若保存字节变化、活动帧偏移或历史快照保留成本过高，撤缓存并保留对照测试。
- **31-G，F31-10。** 独占 `apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt`、`apps/android/src/main/java/com/kiyori/data/imageprocessing/RealSrModels.kt`、`apps/android/src/test/java/com/kiyori/data/imageprocessing/RealSrModelsTest.kt`。入口以 Long 核对方向校正后的目标尺寸和倍率，再 decode。将已有同目录模型锁覆盖透明拆分、运行和合并，拆出 `runUnderLease(…)` 避免嵌套 tryLock，退出和失败均释放；保留原生停止确认、独立进程和透明分支。先消除确定无效的输入解码及同模型目录重叠，再按真机证据决定是否缩减工作集。合成入口此前可能已有一次渲染，若需提前到合成前拒绝，由 E 在其独占文件内调用 G 的校验函数。出现 Alpha 偏差、锁泄漏或正常输入被拒时撤锁范围调整，保留尺寸校验。

## 6. 兼容性、风险与红线核对表

| 约束与白名单 | 实施及回滚边界 |
| --- | --- |
| 未发布原生 Android，版本 0.1.0 / 1，Kotlin、Compose 和既有 Rust/JNI | 不修改版本、语言栈或产品入口。按基线提交及制品摘要识别测试包 |
| `PlayerSession`、`MediaStudioWorkspace`、`ImageEditorViewModel`、`ImageDraftStore` | 状态分别归原 owner。窗口、通知和 AI 只发请求或消费结果。不得新增自动复播、静默改源、静默改格式或降低分辨率 |
| `com.kiyori`、`com.ai.assistance.operit`、`com.ai.assistance.operit.terminal`、`apps/android/src/compatibility/` | 保留 Java、AIDL、JNI、native 协议名和签名。mpv 仍在非导出 `:player`，探测与编码仍在 `:ffmpeg`。主进程只维护请求和交接，回滚无需协议迁移 |
| 音乐快照、剪辑 schema v2、图片主备与墓碑、ObjectBox UID 备份、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` | 不升级 ObjectBox，不改持久化格式和路由。新比较字段仅为进程内派生值。保留未知 schema 与受租素材。回滚只撤代码，绝不对用户文件强行回灌旧副本 |
| `apps/android/libs/office-runtime-arm64`、Office、Ubuntu、FFmpeg、ONNX、Mihomo、RealSR 模型与校验链 | 保留离线能力、已有按需模型策略和原件。新克隆缺少被忽略的 AAR、`local.properties` 或运行时属于验证前提。保留 work 恢复证据 |
| `:reader`、`:nightmare`、`:webtoapp:shell`、`libraries/terminal` | 不反向依赖 app，不改原版 MainActivity、HarnessViewModel、执行器及命名空间，保持独立壳、终端子模块边界 |
| 根 README 双语文件、`docs/TODO/history/`、许可证 | 不改历史与授权语义。若未来确需改 README，先履行目标读者、变更理由、权威来源、排版验证和双语核对五项说明 |

## 7. 防退化制度与自动化守卫设计

1. **租约状态机。** 以纯 JVM 测试枚举两个方向、两种 owner token、成功与失败 ACK、销毁先后、重连后旧代迟到。每步断言最多一份已发送未完成的 attach，ATTACHING 必能按运行时代际、surfaceGeneration、commandId 找回原 pending。未 detach 不得发下一次 attach 或全屏启动号。音乐侧把解析、焦点得失、视频接管和手动恢复交叉，要求保存位置的来源与队列条目相同。
2. **工程与导出。** 用可控调度器和假分析器在每个挂起点取消或插入一次人工修改。记录工程值、修订、Undo/Redo 数、落盘调用与实际执行计数。以挂起前快照和并发人工结果为期望。导出注入阻塞队列、假探测和临时目录，分别在首条指令、末次复制、sync、move 两侧取消，核对工具 await 完成次数、状态、输出字节和非本任务文件摘要。项目内架构检查只允许 Workspace 提交工程，禁止协同引擎在候选构造期间直接修改活跃工程。
3. **性能与像素。** 对同一工程用计数器比较完整解析次数，逐帧比对时间轴、转场、源时间、尾部和音轨。图片测试用两个共享目录的 Store 和独立 ViewModel，把自动保存完成作为屏障，分别模拟重建、丢弃和旧实例 onCleared。用确定尺寸核对估算覆盖同时存活的缓冲。对透明棋盘、半透明渐变、细线和全不透明图独立比对 Alpha，RGB 只在可见像素或指定背景合成后比较，避免误判完全透明像素的隐藏颜色。

## 8. 后续实测与 `verification_pending` 清单

下列十个验证单元均未执行。后续在具备完整本地输入且获准验证的源码根运行，先补上述定向用例。涉及设备时串行执行 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，核对测试包摘要与基线，在专用设备使用合成媒体和可丢弃副本。设备证据仅保存脱敏代际、计数和量测值。

| 编号 | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| V31-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*PlayerSurfaceLeasePolicyTest"`，真机延迟浮窗 attach ACK、恢复全屏、换 token、销毁、断连 | 旧命令始终可结算，未确认时无新启动，完成后恢复只产生一次启动请求，零双挂载 |
| V31-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MusicPlaybackPolicyTest" --tests "*MusicSystemProjectionTest"`，设备交错 A 在 90 秒、B 请求 0 秒、视频接管、丢焦、手动恢复及听视频返回 | B 保存起点仍为 0，A 未复播，拒焦无声，手动授权后才播放，临时视频不写音乐快照 |
| V31-03 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaStudioWorkspaceAndToolsTest"`，同步四项、纯异步、混排、错误 ID、同工程改速、字幕替换与换工程 | 成功仅一次撤销，失败及冲突零额外修改，保留人工结果，已执行数等于实际，回执属于原工程 |
| V31-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaStudioWorkspaceAndToolsTest"`，对 UI 与工具分别挂起首次调度，另以 SRT 和视频阻塞移动前后 | 每个任务恰一终态、等待者结束、可再启动。取消胜出无成品，移动胜出保留并报告真实路径，旧代不影响新代 |
| V31-05 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaPublicationTest" --tests "*MediaProjectCompilerTest"`，设备覆盖 MP4、GIF、纯音频、SRT、异常探测、磁盘不足、已有同名文件 | 有效媒体流符合规格，探测失败不发布，SRT 独立成功；无误删、无静默普通移动，清理失败可诊断 |
| V31-06 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*MediaProjectCompilerTest"`，10、100、500 段曲线与转场工程；真机同设备各三轮 `adb shell dumpsys gfxinfo com.kiyori framestats` 并采 Perfetto | 相同快照完整求值一次，帧与导出参照一致。对照分配、P95 帧时、掉帧率和历史内存，无新增退化再合入 |
| V31-07 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageEditorDeepRegressionTest"`，等待 r+1 确认落盘再丢弃，重建后再次编辑丢弃，另测真正新建 | 已有草稿内容回到被确认的基线且修订单调，来源未知时不删主备，新建仅删本会话，失败不离场 |
| V31-08 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageDraftStoreAndFaultTest" --tests "*ImageEditorDeepRegressionTest"`，同根双实例错序、同修订高代际、删除后迟到写 | A 已提交内容不被旧 B 覆盖，同会话高代际记账可写，墓碑有效，冲突可见，活跃素材仍可读 |
| V31-09 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*ImageRenderEnginePixelTest"`，设备以 12MP 实色、模糊半径 64、拼图及区域解码运行，分阶段采 `adb shell dumpsys meminfo com.kiyori` 与分配轨迹 | 估算覆盖各阶段同时存活载荷，超预算在分配前显式拒绝；像素对照无接缝，退出后无持续增长。区分 Java、原生和图形内存 |
| V31-10 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*RealSrModelsTest" --tests "*ImageRenderEnginePixelTest"`，用已安装本地模型测试两实例、4 倍超限、透明渐变及取消，`adb shell dumpsys meminfo com.kiyori` 并单独采子进程 | 超限底图零源解码，冲突不并行拆分，透明 PNG 尺寸正确，Alpha 对同网格双线性参照误差预设不超过 1 个 8 位灰阶，纯透明与不透明端点正确，取消后子进程、锁、素材租约和临时文件均完成清理 |

### 可核验源码摘录

#### F31-01 · requestFullscreenFromFloating

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1313-1317`

```kotlin
        val snapshot = _state.value
        if (!snapshot.hasMedia || snapshot.presentation != PlayerPresentation.FLOATING_PLAYER) return
        if (snapshot.surfaceLease.currentOwner != null && snapshot.surfaceLease.phase != PlayerSurfaceTransferPhase.FLOATING_ACTIVE) return
        val nextLease =
            when (snapshot.surfaceLease.currentOwner?.role) {
```

当前持有人为空时，阶段限制不生效。要覆盖小窗命令已发、回执尚未到达的时序。

#### F31-01 · requestFullscreenActivityLaunchIfReady

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt:229-232`

```kotlin
    if (state.fullscreenLaunchRequestId != null || state.currentOwner != null) return state
    val targetRole = state.pendingTarget?.role ?: state.transferTarget
    if (targetRole != PlayerSurfaceRole.FULLSCREEN || !state.nativeDetachCompleted) return state
    val requestId = state.activityRequestGeneration + 1L
```

新目标为全屏还要等原生分离。换目标期间须保留旧命令可匹配的回执，直到结算。

#### F31-02 · musicResolveJob

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:874-878`

```kotlin
        if (_state.value.presentation == PlayerPresentation.AUDIO_ONLY) setPaused(true)
        val ticket = ++musicRevision
        musicPlaybackGate.invalidate()
        _music.value = MusicPlaybackState(queue.toList(), index, positionSeconds, repeat, volume, resolving = true)
        musicResolveJob = mainScope.launch {
```

解析启动前队列和起点已经换成新曲，原生播放端此时可能仍指向旧曲。

#### F31-02 · suspendMusicForVideo

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1070-1074`

```kotlin
        _music.value = _music.value.copy(resolving = false)
        if (presentation == PlayerPresentation.AUDIO_ONLY || _state.value.presentation != PlayerPresentation.AUDIO_ONLY) return
        _music.value = _music.value.copy(positionSeconds = _state.value.positionSeconds, suspended = true)
        setPaused(true)
        saveMusicSnapshot()
```

抢占时以展示模式筛选位置来源。验证须辨别同一音频模式下的两次加载。

#### F31-03 · executePlanTransactional

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:302-307`

```kotlin
        val syncReport = if (syncActions.isNotEmpty()) {
            applyPlanSyncDetailed(
                workspace = workspace,
                plan = JSONObject().put("summary", plan.optString("summary")).put("actions", JSONArray(syncActions)),
                expectedProjectId = expectedProjectId,
                expectedBaseRevision = expectedBaseRevision,
```

同步动作单独提交，基线约束在这一段可见。验收要另查异步分析返回时的工程和修订。

#### F31-03 · PlanExecutionReport.executedAsyncCount

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:378-382`

```kotlin
        return PlanExecutionReport(
            succeeded = totalApplied > 0,
            appliedSyncCount = syncReport.appliedSyncCount,
            executedAsyncCount = asyncActions.size,
            rejectedReasons = emptyList(),
```

计数取自异步动作总表。第 324–327 行工程切换提前跳出时，剩余项也会计入。

#### F31-04 · exportBlockingForTool

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2379-2383`

```kotlin
            exportJob = scope.launch {
                try {
                    val res = runExportLifecycle(
                        ctx = ctx,
                        gen = gen,
```

作业先进入准备态，再启动执行体。测试必须能在第一条协程指令之前取消。

#### F31-04 · deferred.completeExceptionally

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2390-2394`

```kotlin
                    deferred.complete(res)
                } catch (err: Throwable) {
                    deferred.completeExceptionally(err)
                }
            }
```

两种完成信号都位于协程体内。未进入执行体时，外部等待者仍需获得确定结果。

#### F31-05 · verifyExportedMedia

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:277-280`

```kotlin
        val probe = runCatching {
            FFmpegRuntimeClient.getInstance(context).probeMedia(stagedFile.absolutePath)
        }.getOrNull()
        val info = probe?.result?.mediaInformation ?: return "已校验文件非空 (${stagedFile.length() / 1024} KB)"
```

探测异常与缺少媒体信息走同一返回路径。应分别验证取消传播、无有效流不发布和正常导出。

#### F31-06 · withFrameMillis 与 latestProject.totalDurationMs

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt:529-534`

```kotlin
        while (isActive && latestIsPlaying) {
            val frameMs = withFrameMillis { it }
            val dt = (frameMs - lastFrameMs).coerceIn(1L, 80L)
            lastFrameMs = frameMs

            val total = latestProject.totalDurationMs
```

播放循环每次取得帧时钟后都读取工程总时长。结合下一段，可定位同一快照上的重复求值。

#### F31-06 · totalDurationMs 与 resolveVideoAt

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioModels.kt:755-759`

```kotlin
    val totalDurationMs: Long
        get() = resolveTimeline().totalDurationMs

    fun resolveVideoAt(playheadMs: Long): ActiveClipFrame? {
        val timeline = resolveTimeline()
```

两个查询各调用一次 resolveTimeline。应在同一稳定工程上计数，并验证新修订重新求值。

#### F31-07 · discardDocumentToHub

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:1693-1698`

```kotlin
                if (currentDocId != null) {
                    if (restoredBaseline != null && restoredBaseline.documentId == currentDocId) {
                        persistDraftInternal(restoredBaseline)
                    } else {
                        draftStore.deleteDraft(currentDocId)
                        draftStore.gcUnusedAssets()
```

恢复分支没有依据持久化返回值决定离场。无匹配基线则删除，重建场景需证明草稿归属。

#### F31-08 · saveDraft

`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt:249-254`

```kotlin
        if (!force && prev != null) {
            if (normalized.revision < prev.revision) return false
            if (normalized.revision == prev.revision) {
                if (normalized.persistGeneration < prev.persistGeneration) return false
                if (normalized.persistGeneration == prev.persistGeneration && incomingHash != prev.contentHash) {
                    return false
```

修订更大即跳过同修订下的比较。检验两个实例读同一前版后，迟交的更大修订是否仍能覆盖先交内容。该门槛也解释 F31-07 的旧基线拒写。

#### F31-09 · ImageRenderPlan.compile

`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderPlan.kt:180-184`

```kotlin
            val hasOffscreenLayer = document.layers.any {
                it.visible && (it is EditorLayer.PrivacyEffectLayer || it is EditorLayer.DrawLayer || it is EditorLayer.LocalAdjustmentLayer)
            }
            val workBuffers = 1L + (if (hasSpatial) 2L else 0L) + (if (hasOffscreenLayer) 1L else 0L)
            val peakBytes = workBytes * workBuffers + outBytes * 2L
```

存在离屏层时工作区只加一份缓冲。以同尺寸、无全局空间调节为对照复算。

#### F31-09 · renderPrivacyEffect

`apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderEngine.kt:1055-1060`

```kotlin
        val maskBitmap = buildMaskBitmap(w, h, layer.regions, layer.inverted, workScale, layer.transform, regionCrop)
        try {
            val maskPixels = IntArray(w * h)
            maskBitmap.getPixels(maskPixels, 0, w, 0, 0, w, h)
            val basePixels = IntArray(w * h)
            targetBitmap.getPixels(basePixels, 0, w, 0, 0, w, h)
```

目标和遮罩之外，两个像素数组已分配。第 1062–1065 行实色遮挡再分配效果数组，峰值仍需设备采样。

#### F31-10 · runWithAlphaPreservation

`apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:37-41`

```kotlin
        files.checkCancelled()
        val sourceBmp = files.decode(input.file, input.size)
        var hasTransparency = false
        try {
            if (sourceBmp.hasAlpha()) {
```

输入解码在透明检查之前，倍率对应的目标尺寸此时尚未校验。

#### F31-10 · RealSrRunner.run

`apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:142-146`

```kotlin
    fun run(input: WorkbenchImage, model: RealSrModel, models: RealSrModels, options: RealSrOptions,
        files: ImageFiles, progress: (String, Float?) -> Unit): ImageProduct = models.withLease(model) { directory ->
        models.verify(model, directory); files.checkCancelled()
        val expected = ImageSize(input.size.width * model.scale, input.size.height * model.scale).checked()
        files.memory(input.size.pixels * 8 + expected.pixels * 8)
```

模型租约和此处的目标检查覆盖标准处理。透明拆分和回写另需双实例并行验收。
