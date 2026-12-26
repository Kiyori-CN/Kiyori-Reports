---
id: "13"
wave: 3
title: "音频焦点、MediaSession、触感反馈与减弱动效体系审计"
category: "无障碍、体验一致性、Compose 性能与生命周期采集"
scope: ["apps/android/src/main", "apps/android/src/compatibility", "libraries/reader", "libraries/nightmare", "libraries/webtoapp", "apps", "libraries"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-d-dsh-ui-gaps"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 3
verification_pending_items: 9
---

# 13 音频焦点、MediaSession、触感反馈与减弱动效体系审计

## 1. 审计目标、范围、前置基线与扫描方法

**先修三个时序。** 视频要在获准后才能发出第一条解除暂停的命令，阅读有声书应在用户暂停时取消临时恢复资格，语音队列应在系统终止播放时让当前句得到明确结局。三条链分别由原播放会话、有声书服务与语音队列持有。没有设备证据表明一定发生外放、并播或卡死。

按双方 `AGENTS.md`、产品 `CONTEXT.md` 的唯一所有者、异步代际和失败可见约束，只用 PowerShell 与 rg 静态读取。音乐以 `docs/doc-src/architecture/music_player.md:242–245` 现行暂停规则为准，390 行早期设计提到的临时恢复不覆盖当前规则。小窗按 `docs/doc-src/dev-core/PLAYER_ARCHITECTURE.md:110–112`，试听按 `docs/doc-src/contracts/speech_synthesis.md:50–52`，录音按 `docs/doc-src/contracts/speech_transcription.md:13–19`，动效按 `docs/doc-src/architecture/kiyori_motion_system.md:14–15`、37–39 行。没有构建、测试、Lint、联网、脚本执行或设备操作。

**增量界线。** 对照报告库 `work/20261226-wave0-ui-audit/plan.md:74`、293–297 行，`work/20261226-blueprint-a-subprocesses/blueprint.md:489`、639 行及 `work/20261226-blueprint-d-ui-gaps/blueprint.md`，沿用共用交互组件、工坊桥与接收端分工。已核对本轮 `work/full-audit-2026-12-26/reports/04_cross_process_fusion_and_chrome_sync.md:102`、`work/full-audit-2026-12-26/reports/06_dsh_go_ui_coverage_gaps.md:89` 和 `work/full-audit-2026-12-26/reports/07_design_tokens_liquidglass_and_contrast.md:80`。播放器窗口主题注入归 F04-04，阅读骨架与音乐加载说明归 F06-06，材质与颜色令牌归 07。这里追踪焦点回调、桥收到字段之后的实际消费、View 越过 Compose 以及子组件独立时钟，不重报以上项目。

## 2. 现状量化画像与热点分布

### 2.1 按物理源码目录统计

`rg --files apps libraries -g '*.kt' -g '*.java'` 保留路径段 `src/main/` 或 `src/compatibility/`，共 5,958 文件。按文件用 `rg -c` 计命中行，一行多次只记一次。上游目录按原件盘点，生成时替换、过滤与实际 APK 可达性未计。`settings.gradle.kts:43–60` 用于核对模块名，终端仅有 gitlink，壳复用上游输入，不重复虚算文件。另检 Android 两目录外的同类非测试 Kotlin/Java 焦点、动效与反馈模式，未取到新增候选。

A 为下列动效候选。K 为 `KiyoriMotion.`，R 为下列减弱相关词，I 为循环或帧时钟。H 为 `.performHapticFeedback(`，L 为 `LocalHapticFeedback.current`。每格为文件数/行数，末两列均按文件差集。K、R 可以命中注释、声明或参数，L 不能证明最外层有总控，I 含等待首帧。零值记 0。

| 物理范围 | 分母 | A | K | R | I | H | L | A 同文件无 K 和 R | I 同文件无 R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android 主 | 2458 | 251/793 | 144/517 | 172/1011 | 39/101 | 36/101 | 38/52 | 89 | 13 |
| apps/android 兼容 | 217 | 4/7 | 1/3 | 1/5 | 0 | 0 | 0 | 3 | 0 |
| reader/app | 1974 | 149/663 | 2/3 | 1/2 | 14/32 | 20/34 | 19/20 | 147 | 14 |
| nightmare/src | 16 | 1/2 | 0 | 0 | 1/2 | 0 | 0 | 1 | 1 |
| nightmare/upstream | 216 | 13/23 | 0 | 0 | 5/8 | 0 | 0 | 13 | 5 |
| webtoapp/src | 32 | 3/15 | 1/2 | 2/8 | 0 | 1/1 | 1/1 | 1 | 0 |
| webtoapp/upstream | 848 | 98/406 | 0 | 0 | 15/30 | 6/11 | 3/3 | 98 | 15 |
| 其余含 reader/modules 113、nightmare/foxlet 19、运行时及其他库 65 | 197 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 合计 | 5958 | 519/1909 | 148/525 | 176/1026 | 74/173 | 63/147 | 61/76 | 352 | 48 |

复核表达式顺序为 A、R、I。检索不解析 AST，无法穷尽包装器、反射、CSS、脚本、原生绘制与第三方库。补查 `res/anim*` 下 anim、animator 及其限定符 XML，阅读 7 份、工坊上游 4 份，未计入 Compose 统计。

```text
\b(?:animate[A-Za-z]*AsState|animateContentSize|animateItem|animateTo|animateDecay|animate|AnimatedContent|AnimatedVisibility|Crossfade|rememberInfiniteTransition|infiniteRepeatable|updateTransition|Animatable|tween|spring|rememberTransition|AnimatedVectorDrawable|ValueAnimator|ObjectAnimator|AnimatorSet|withFrameNanos|withFrameMillis|animateScrollToItem|animateScrollTo|animateColor|animateFloat|animateDp)\s*(?:<[^>]+>)?\s*(?:\(|\{)|\b(?:ValueAnimator|ObjectAnimator)\.
\b(?:rememberKiyoriReducedMotion|LocalKiyoriReducedMotion|isSystemReducedMotion|reducedMotion|reduceMotion|ANIMATOR_DURATION_SCALE|areAnimatorsEnabled|LocalMotionDurationScale|MotionDurationScale)\b
(?:rememberInfiniteTransition|infiniteRepeatable|withFrameNanos|withFrameMillis)\s*(?:\(|\{)
```

- A 热点前三为 `libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeColorSchemeOverride.kt:195` 的 transition.animateColor（53 行，含同一包装器被各色槽调用）、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppWebViewCards.kt:101` 的 AnimatedVisibility 等（49 行，上游）、`apps/android/src/main/java/com/kiyori/feature/floating/ui/ball/SiriBall.kt:120`（32 行）。SiriBall 在 131、172、182 行有明确分支，10 行 I 命中不能判作违规。
- 主应用 A 中 142 文件同见 K、162 同见 R、89 两者皆无。阅读 K 三行均是注释，例如 `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:901` 后实为 slideIntoContainer + tween，`libraries/reader/app/src/main/java/io/legado/app/ui/main/ModalOverlaySceneStrategy.kt:38` 也只是对齐说明。工坊 K 两行是 `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaMotion.kt:41`、48 行注释，其本地规格通过 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:256–267` 接收 enabled 与 hapticsEnabled，不能按宿主类名判失败。
- I 反例包括 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt:23–24` 的两次帧等待与 `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt:50` 的内容时钟。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt:398`、495 行属于时间轴同步。减弱装饰动画不能停视频、弹幕、剪辑音轨或录音采集。
- 主应用 H 的 36 文件中 33 同见 L。余下三份为浏览器桥接 JS 一行、浏览器宿主 View 两行、拍题浮标一行。还有一份同见 L 的设置页直接调用 View。H 热点 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:308` 等 8 行是时间轴交互反馈。阅读 20 份中 19 份同见 L，另有 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2010` 的 anchor；`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1295` 还检查局部选择偏好。
- 三处 `LocalHapticFeedback provides` 仅见 `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:291`、`apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:193`、`apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:189`。工坊上游 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaInternal.kt:26` 先检查 animSettings.hapticsEnabled，又有 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/NativeBridge.kt:639` 等 4 个原生振动调用及 2 行示例。网页 API 与宿主触控分开，禁止把 6 行当成 6 次总控绕行。

### 2.2 音频所有者与回调次序

同一分母内显式 `.requestAudioFocus(` 共 3 行，宿主兼容服务各 1，阅读共享帮助类 1。`ACTION_AUDIO_BECOMING_NOISY` 或 `setHandleAudioBecomingNoisy` 共 10 行，宿主兼容 4、主源码 1、阅读 5（含显式 false）。主应用 `ExoPlayer.Builder(` 共 10 文件 14 行，其中剪辑一文件 5 行，另 2 文件明确委托 Media3 管焦点。主应用 `.startRecording(` 8 行，`apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechAudioInput.kt:70` 等语音路径 7 行，性能监控的同名入口剔除。框架代管和系统 TTS 服务内部行为不在显式调用计数内。

| 发声或采集端 | 准入与系统控制 | LOSS、TRANSIENT、DUCK 与 GAIN | 耳机断开和释放 |
| --- | --- | --- | --- |
| 音乐及听视频，PlayerSession + MusicPlaybackService | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/MusicPlaybackService.kt:93–117` 先前台，再验请求并申请 MEDIA/MUSIC GAIN，成功才 ready。75–83 行平台 MediaSession 回调委托当前会话 | 63–73 行设置 willPauseWhenDucked，三种丢失均 abandon 并暂停当前音乐，GAIN 不自动续播 | 53、87 行 noisy 暂停。125–136 行按投影停服或释放，207–209 行注销、放焦、释放 Session |
| 全屏和浏览器内原生视频，PlayerSession | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:2564–2571` 音频独有许可，视频依据运行态、Surface 和租约，2589 行转发初始暂停位 | 未找到全屏或 BROWSER_ONLY 单独的应用层抢占、降音或恢复回调。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:145–152` 仅在持有全屏且非配置变化等条件下通知退后台 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerModels.kt:812–815` 后台策略显式排除转小窗。没有见到该路径独立 noisy 接收器 |
| 视频小窗，PlayerFloatingService 复用原会话 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:125–145` 前台、授权、请求与 Activity 代际通过后交接。151–181 行观察未暂停再申请 MEDIA/MOVIE GAIN，拒绝则暂停和提示。通知 120–121 行直接转发 | 96–106 行 duck 也暂停，非 GAIN 放焦并复核 ownsFloating，不因 GAIN 续播。168–172 行锁屏保护 | 79、115 行 noisy；183–185 行暂停放焦，345–348 行销毁清理，离开小窗 156–160 行停服 |
| 队列 TTS 和本地试听 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:291–306` 用 SPEECH，按通话选择 MEDIA 或 VOICE_COMMUNICATION，焦点传 true。`apps/android/src/main/java/com/kiyori/ui/speech/TtsAudioPreview.kt:34` 用 MEDIA + true | 两条委托 Media3，不能照搬音乐的暂停与恢复语义。`gradle/libs.versions.toml:34` 锁 1.11.1，通信 usage 与自动处理组合要单独验证 | 队列 294 行 noisy 开，279–286 行 shutdown 释放；试听未见显式开启，51–55 行后台、失选暂停，销毁释放 |
| 其他播报 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/VitsVoiceProvider.kt:475` 构建 AudioTrack、509 行 play；`apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:485–494` 使用 MediaPlayer + ASSISTANT。`apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:155–168` 另有 MediaPlayer 试听 | 以上没有同等显式申请或 duck 策略，音频属性不能证明焦点申请。`apps/android/src/main/java/com/kiyori/runtime/api/voice/AccessibilityVoiceProvider.kt:162` 向系统 TTS 委派 | Vits 548–552 行 stop/release，Relay 162–168 行有代际和释放。未见共用 noisy 回调 |
| 主动录音与唤醒 | `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:198` 通过 captureOperations 取得采集权。`apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechVoiceCallAudioPolicy.kt:25–42` 保存、切换、恢复通信模式 | 采集权不授予播放焦点。`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:622–633` 根据耳机、TTS、尾音窗和回声过滤识别结果，未承诺静音其他播放器 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechAudioInput.kt:70–71` 确认开始，101 行清理。被动唤醒 `apps/android/src/main/java/com/kiyori/runtime/api/speech/PersonalWakeListener.kt:91` 不能每次采样先抢音乐焦点 |
| 内置网页和网页阅读 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:266` 要求用户手势，3012 行切换路径可调用 onPause。`apps/android/src/main/java/com/kiyori/feature/browser/BrowserReaderScreen.kt:196` 则由系统 TTS 朗读 | WebView 的实际申请与降音待测，`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:2278` 单独的标签静音 API 不能证明全局互斥 | 网页由 WebView 管，阅读 TTS 169–174 行退出 stop/shutdown，未见统一 noisy。按 `docs/doc-src/architecture/music_player.md:409` 不注入脚本强停页面 |
| 阅读有声书与朗读 | `libraries/reader/app/src/main/java/io/legado/app/help/MediaHelp.kt:40–56` 使用 Compat GAIN，保留 ignoreAudioFocus。`libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:538–552` 和 `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:227` 各自绑定 MediaSessionCompat，另有 `libraries/reader/app/src/main/java/io/legado/app/service/VideoPlayService.kt:111` | 两音频服务在 603–634、1572–1603 行均为 LOSS 暂停、TRANSIENT 暂停保留恢复意图、DUCK 分支只记日志、GAIN 按标记恢复，系统自动降音待测 | 有声书 591–597 行 noisy 暂停、752 行旧 API 释放，朗读 296 行 noisy、1298 行按请求释放。`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/VoiceAuditionButton.kt:138–140` 试听两个开关显式 false，不能推及整套朗读服务 |

### 2.3 同时请求时的互斥矩阵

行代表已在运行的一方，列代表新动作。**换**为同一 PlayerSession 切换，**焦**为原方收到系统失焦回调才暂停，**外**为框架、网页或独立引擎行为，**采**为只有采集或回声控制证据，**内**为本域已有操作。表格描述能证明的最强约束，不预测最终扬声器输出。

| 已运行 / 新动作 | 音乐 | 原生全屏 | 小窗 | TTS | 录音 | 网页音频 |
| --- | --- | --- | --- | --- | --- | --- |
| 音乐 | 内 | 换 | 换，须视频 | 焦或外 | 采 | 焦或外 |
| 原生全屏 | 换 | 内 | 换 | 外 | 采 | 外 |
| 小窗 | 换 | 换 | 内 | 焦或外 | 采 | 焦或外 |
| TTS | 外 | 外 | 外 | 内限同队列 | 采 | 外 |
| 录音 | 采 | 采 | 采 | 采 | 内限同采集管理器 | 采 |
| 网页音频 | 外 | 外 | 外 | 外 | 采 | 外 |

音乐转视频 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1067–1074` 暂停并保存位置，视频转听音 794–810 行改为 AUDIO_ONLY 后重新申请，返回 835–839 行撤销音乐许可。`apps/android/src/main/java/com/kiyori/runtime/player/MusicSystemProjection.kt:40–56` 用当前来源、解析态和错误收窄可执行命令，`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/MusicPlaybackService.kt:147–165` 更新 PlaybackState、元数据和通知。`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:372` 拒绝过期快照改写音乐许可，3090 行阻止暂停后 EOF 切歌。不要为视频小窗或网页另造锁屏会话。网页交给原生播放以后按目标列判断。

## 3. 制度性与根因诊断

1. **发布状态和获得发声许可的先后关系不统一。** 音乐由请求号与许可先行，小窗在消费状态时补申请，阅读又区分初播与恢复。同一个“播放中”标签可能代表已获准、仅提交命令或准备完成。控制投影和真正准入应分别验证。
2. **中断没有贯穿到任务终态。** 系统令播放器暂停时，句子等待、用户暂停、暂时抑制与取消并不等价。只看 isPlaying 无法判定应恢复、结束还是保留待播。采集 owner、通信路由和网页手势也各自只覆盖一部分。
3. **输入到达与实际生效之间缺少断言。** 外观桥、CompositionLocal、View 和子动画分属不同层。读取令牌的文件数无法回答长按是否触发、子循环是否退出。应对禁用后的实际调用和生存期做断言，避免按符号命中率硬改隔离模块。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F13-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:2570`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:176` | 视频加载准入未检查焦点，小窗看到播放态后才申请，全屏缺显式拔耳机保护，存在短时发声或误恢复窗口 | 许可晚于意图 | 高 | 需兼容设计 |
| F13-02 | P1 | `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:252`、309、610、626、752 行 | 焦点拒绝早退前已取锁，手动续播缺重新申请，临时恢复标志无清除路径 | 焦点生命周期分裂 | 中 | 需兼容设计 |
| F13-03 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:317–345` | 系统暂停可能既不完成当前句也不更新手动暂停态，后续排队请求可能等候 | 引擎与任务终态缺映射 | 中 | 否 |
| F13-04 | P1 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:943`、`apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt:156` | 宿主选文和两个悬浮指示器直接走 View，关闭应用触感后仍可调用 | 总控覆盖缺口 | 中 | 否 |
| F13-05 | P1 | `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:40`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:902` | 阅读收到偏好仍未把总控传到本地反馈与导航位移，独立选择振动偏好不能替代总控 | 桥接只传外观对象 | 中 | 需兼容设计 |
| F13-06 | P2 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriMotion.kt:193`、`apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:180` | 配置不变时系统动画倍率可能沿用旧值，影响显式减弱分支 | 缺失设置变化订阅 | 中 | 否 |
| F13-07 | P2 | `apps/android/src/main/java/com/kiyori/ui/common/WaveVisualizer.kt:73`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/window/components/ChatIndicators.kt:17` | 波形与加载圆点启动独立循环，应用内减弱后仍可能保留装饰运动 | 子组件遗漏减弱条件 | 低 | 否 |
| F13-08 | P2 | `apps/android/src/main/java/com/kiyori/ui/speech/TtsAudioPreview.kt:34`、`apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:155` | 两种试听的焦点与拔耳机策略不同，离页释放不能覆盖在页路由突变 | 输出适配器策略分散 | 中 | 否 |

**F13-01。** 小窗 TOGGLE → `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1560` → 1583 行先发 setPaused，再写状态，收集器之后才读到未暂停。拒绝时 179 行的暂停有效，但无法证明先前命令未生效。相同 load 内迟到的 paused=false 快照在 373 行可覆盖视频暂停位，174 行的条件还允许重新申请。应以同一请求代际的暂停意图限制恢复。禁锁屏、撤权、退后台和原 Surface 交接保护均须保留。

**F13-02。** `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:246–254` 在可选锁启用时先 acquire，拒绝分支直接 return，本次分支没有释放，销毁 216–227 行另有清理。媒体键 onPlay → resume → 321 行 play；暂停 295 行只在 isPlaying 为真时执行，缓冲期 playWhenReady 可能仍在。127 行初始化的恢复标志仅在 626 行置 true，GAIN 和人工暂停都不清除。若临时丢失→用户暂停或拔线→迟到 GAIN，服务可能恢复。是否实际收到该 GAIN 待测。对照 `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:780` 显式消费恢复意图，1298 行用原 Compat 请求放焦；不能仅凭两种 API 名称断言实际泄漏。

**F13-03。** `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:185` 串行等 play 返回，317 行回调只更新发声状态等，327、331 行分别处理自然结束和错误，256 行 stop 可主动完成 false，267、274 行由手工 pause/resume 写 paused。若 noisy 或永久失焦只使 playWhenReady 变 false，没有结束、错误或主动停止，345 行等待不会由这次回调完成。不要将缓冲或短暂抑制误判为整句结束，更不能重发合成请求。

**F13-04。** `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPageExecutionSupport.kt:136–140` 已核对 documentToken，宿主 942 行检查活动 WebView 与前台状态，945 行使用 FLAG_IGNORE_VIEW_SETTING。该标志只涉及 View 设置，不证明可以越过系统偏好。2486 行浏览器最小化浮标和拍题浮标同样直接调用。`apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriInterfaceCustomizationSection.kt:245–248` 只在主动开启时给一次反馈，单独列为有条件例外，关闭动作不得反馈。

**F13-05。** `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:283–284` 解包两个字段，`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:189–190` 映射至配置，`apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:40–43` 只提供 LocalKiyoriResolvedAppearance。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:758` 的 selectVibrator 仍需保留。先固定已到达且值为禁用的输入，再独立检查宿主提供者、阅读局部偏好与非 Compose 锚点，避免把发送延迟算入本项。

**F13-06 至 F13-08。** 主主题 `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:207` 以 context、configuration 记忆系统值，288 行与应用设置相或；系统倍率独变并非显式键，Compose 运行时可能自行停帧，不能推断必然可见。`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/WaveVisualizerSection.kt:76` 消费减弱，223 行对加载覆盖层分支，120 行子 WaveVisualizer 仍自建 6 个 infiniteRepeatable。试听、附件和背景也不能混同。`apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AudioAttachmentPlayer.kt:33` 取 autoPlay，`apps/android/src/main/java/com/kiyori/design/theme/AppBackgroundLayer.kt:83` 音量按设置可为 0 或 1。本项先处理两个明确试听入口，其他来源只做回归对照，禁止给静音画面逐个申请焦点。

## 5. 分阶段打磨与重构方案

各行独占所列文件。第 7 节拟新增的测试文件沿对应工单归属，不交叉写入。跨报告共享文件须与 04 的外观变更串行合并，复用其到达的快照。预期收益均为行为约束，未估算耗时或电量。

| 阶段 / 工单 | 独占文件 | 变更与预期收益 | 回滚单位 |
| --- | --- | --- | --- |
| Phase 1 低风险快赢 A · F13-04 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt`、`apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt` | 在原长按、选文回调读取既有已应用配置，抽出局部 `canEmitHaptic(enabled, active)`，不再强制忽略 View 设置。禁用时只跳过反馈，保留手势结果、令牌校验与关闭操作 | 按两宿主分别回退回调 |
| Phase 1 B · F13-07 | `apps/android/src/main/java/com/kiyori/ui/common/WaveVisualizer.kt`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/window/components/ChatIndicators.kt`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt` | 在创建 transition 前检查统一减弱值，减弱时静态圆点、波形可直接反映真实电平，保留点击与说话状态。第三处 288 行 indicator 同法。目标为装饰循环零实例 | 逐组件回退，不动采集 |
| Phase 2 核心治本 C · F13-01 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt` | 在 PlayerSession 内按 requestId、loadCommandId、递增意图号管理原生视频发声许可，`beforeVideoResume(requestId, revision)` 统一覆盖初播、续播、切集及听音返回。先保留暂停并完成前台条件，再申请，获准且仍属当前会话才解暂停。小窗只报告前台资格与展示错误，移除重复请求。LOSS、DUCK、noisy、拒绝、关闭、跨模式及运行时死亡先撤销代际再暂停放焦，迟到快照不能重新申请。与音乐准入互斥，不动 AIDL | 会话与小窗成对回退，保留旧服务标识 |
| Phase 2 D · F13-02 | `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt` | 共用 `startOrResume(reason)`，显式恢复重新检查授权，临时 GAIN 仅消费一次同代资格，手动暂停、noisy、LOSS、切书、停止清零；缓冲中也清播放意图。按原请求配对 abandon，拒绝前不取锁，异步准备后再验代际，失败复用服务可见错误出口。保留 ignoreAudioFocus | 仅回退有声书服务，保留进度与设置 |
| Phase 2 E · F13-03 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt` | 在原 listener 分辨 playWhenReady 变化原因与 suppression，永久失焦或拔线按当前代停止并取消待播，显式手动暂停保留队列。经原 stop 与 finally 只结算一次，旧监听不能终止新句。先核定锁版通信 usage 支持条件，若不支持则明确失败交给既有错误通道 | 按队列恢复原处理，保留零重试 |
| Phase 2 F · F13-05 | `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt` | 阅读桥在已解析内容树提供本地只读减弱值与受控 LocalHapticFeedback，View 选择锚点用同次已确认快照与 selectVibrator 取交集。阅读导航在减弱时去掉位移，保留目标栈和 Back。复用已传字段，不回读宿主存储 | 桥、导航、View 一组回退，协议字段不删 |
| Phase 2 G · F13-06 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriMotion.kt`、`apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt`、`apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt` | 统一 `rememberSystemReducedMotion()`，按进程共享只读系统设置观察，首订阅注册后重读，最后离开注销，前台恢复重读。总值始终为应用值或系统零倍率。工坊走已有 rememberKiyoriReducedMotion，F 使用同一宿主解析结果 | 三文件一起回退，检查 observer 数归零 |
| Phase 3 长尾清债 H · F13-08 | `apps/android/src/main/java/com/kiyori/ui/speech/TtsAudioPreview.kt`、`apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt` | 本地 Exo 显式处理 noisy，Relay 复用预览代际，在 Play 前申请并核验焦点，拒绝、失焦、拔线、替换、完成和销毁配对清理。禁自动重播，不另起常驻服务 | 以每个试听入口回退，保留文件清理 |

## 6. 兼容性、风险与红线核对表

| 保护项 | 保留与回滚条件 |
| --- | --- |
| 状态所有权 | 原生视频和音乐共用 PlayerSession，MusicPlaybackService 只持音乐系统集成，:player 保留运行时。语音队列、WebSession、阅读服务、MediaStudioWorkspace 各管本域。不得建立跨进程全局播放真值或替用户恢复播放。重复会话、焦点反复申请、失焦后重播均阻断相应工单 |
| 进程与来源 | :reader 不依赖 :app，:nightmare 的 MainActivity、HarnessViewModel、执行器与命名空间保持，:webtoapp:shell 独立。`libraries/nightmare/build.gradle.kts:13` 和 `libraries/webtoapp/build.gradle.kts:15` 载入上游，保留原件与来源锁。终端仅审父仓边界 |
| 兼容白名单 | `apps/android/src/compatibility/` 中 Java、AIDL、注册类名、`apps/android/src/main/AndroidManifest.xml:370`、504、515 行服务身份、JNI、native 协议、路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` 均保留。小窗仅改内部时序。命名空间 com.ai.assistance.operit 与 com.ai.assistance.operit.terminal、应用 ID com.kiyori、版本 0.1.0 / 1 不变 |
| 数据与依赖 | 不迁移队列、播放历史、数据库、偏好、备份或 UID，不升级 ObjectBox，不改离线 Office、Ubuntu、FFmpeg、ONNX、Mihomo 等能力。保留 `apps/android/libs/office-runtime-arm64`、`local.properties`、AAR 和 `work/`，克隆缺输入不能判缺陷。沿用原生 Kotlin/Compose 和 Android Rust/JNI |
| 资料与范围 | 不改双语根 README、`docs/TODO/history/` 或许可证原文。无新产品功能，无静默直连、降级、重试或吞错。仅交接草稿，不入库、不提交。若回退，撤回对应工单实现及未通过的验证声明，保留测试用例与原始证据 |

## 7. 防退化制度与自动化守卫设计

建议在下列测试目录新增对应纯策略夹具，再用设备补系统回调。已有 `apps/android/src/test/java/com/kiyori/runtime/player/MusicSystemProjectionTest.kt:72` 检查视频不展示音乐命令，`apps/android/src/test/java/com/kiyori/runtime/api/voice/QueuedTtsPlaybackTest.kt:14` 检查主动停止，`apps/android/src/test/java/com/kiyori/design/theme/KiyoriMotionTest.kt:12` 检查 snap。三者不能替代焦点乱序、系统停止或运行中切换倍率。

| 工单 / 拟新增文件 | 失败即阻断的断言 |
| --- | --- |
| C · `apps/android/src/test/java/com/kiyori/runtime/player/VideoAudioFocusPolicyTest.kt` | 假音频管理器记录 FGS 就绪、request、grant、unpause、abandon 的顺序，枚举拒绝、重复 GAIN、同 load 旧快照、Surface 交接和迟到 EOF。无授权解除暂停次数为零，同一许可只释放一次 |
| D · `libraries/reader/app/src/test/java/io/legado/app/service/AudioPlayFocusPolicyTest.kt` | TRANSIENT → noisy 或手动暂停 → GAIN 不恢复；重复 GAIN 最多一次，拒绝不取锁，旧准备完成不得改新书；ignore 分支不抢焦点 |
| E、H · `apps/android/src/test/java/com/kiyori/runtime/api/voice/TtsInterruptionPolicyTest.kt`、`apps/android/src/test/java/com/kiyori/ui/speech/TtsPreviewRouteTest.kt` | 分别测试停句与试听，拔线、永久失焦与用户暂停有不同结果；不会将缓冲误判为成功，不留下等待中的旧请求，不重复合成，不跨代释放 |
| A、F · `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserHapticPolicyTest.kt`、`apps/android/src/test/java/com/kiyori/integration/reading/ReaderFeedbackPolicyTest.kt` | 假反馈计数器分别覆盖令牌失效、前后台、应用关闭、选择关闭和重新启用。关闭时零调用，开启后一次有效长按只反馈一次，事件仍到原 owner |
| B、G · `apps/android/src/test/java/com/kiyori/ui/common/WaveMotionPolicyTest.kt`、`apps/android/src/test/java/com/kiyori/design/theme/SystemMotionPolicyTest.kt` | 四组系统与应用开关真值表，运行中换值无需重建 Activity；禁用后循环数为零，最后一个订阅离开观察器归零，语音电平仍可更新 |

增量 CI 可用 Kotlin PSI 区分调用、声明、注释与嵌入 JS。对新增直接 View 触感、未标注播放策略的可听引擎、缺约束的装饰循环要求所在函数或传入参数有可测试门控。例外表按文件、符号、原因和负责人记录设置主动开启、网页能力、真实媒体时钟、一次性帧等待。上游仅检查本地适配结果。新增命中不能用全目录豁免或纯词频直接定罪。

## 8. 后续实测与 `verification_pending` 清单

以下均未执行，测试类包含第 7 节拟新增项，须先落地再按项目现行过滤配置跑。设备检查限开发环境已授权样机，用无个人信息的本地音源和测试页面，只记录代际、事件类型、计数与顺序。

| ID | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| V13-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*VideoAudioFocusPolicyTest" --tests "*MusicSystemProjectionTest" --tests "*MusicPlaybackPolicyTest" --no-daemon` | 初播、切歌、返回视频均先获准后解除暂停；旧请求、撤销后的 EOF 和快照不重启播放 |
| V13-02 | verification_pending | `adb shell dumpsys audio`、`adb shell dumpsys media_session`、`adb shell dumpsys activity services com.kiyori`，在 Android 15+ 和较低支持版本测音乐→全屏→小窗→听视频→返回，含锁屏、系统媒体键、来电、短提示、有线和蓝牙断开 | 同一原生会话无重叠发声，音乐 Session 仅在对应模式活动，位置、动作与实际暂停一致。拒焦、LOSS、TRANSIENT、DUCK、noisy 后无越权续播，结束无残留焦点 |
| V13-03 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*AudioPlayFocusPolicyTest" --no-daemon`，配合 `adb shell dumpsys power` 与 `adb shell dumpsys audio` 检查有声书拒焦、临时失焦后手停或拔线、缓冲中暂停 | 锁和焦点回到操作前基线，人工中断后 GAIN 不恢复，临时恢复仅一次，保留忽略设置 |
| V13-04 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*QueuedTtsPlaybackTest" --tests "*TtsInterruptionPolicyTest" --tests "*TtsPreviewRouteTest" --no-daemon`，再用 `adb shell dumpsys audio` 测两种 usage、两种试听、插拔与通话切换 | 通信配置可用或明确报错；被系统终止的请求结算一次，后续显式播放可用，无断线外放、重复合成或跨代误停 |
| V13-05 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*SpeechInteractionManagerTest" --no-daemon`，配合 `adb shell dumpsys audio` 交叉跑网页手势播放、网页阅读、主动录音、半双工播报、被动唤醒、附件与静音背景 | 分别记录 WebView 和系统语音服务是否申请焦点，采集退出恢复原路由，失效识别帧不提交，静音背景不抢占，未将网页自动暂停当作通过前提 |
| V13-06 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*BrowserHapticPolicyTest" --tests "*ReaderFeedbackPolicyTest" --tests "*KiyoriReaderChromeTest" --no-daemon`，在已同步配置下选文、长按两浮标、切书与返回 | 主应用和阅读禁用均零调用，局部关闭优先，主动开启仅一次，操作和选择语义保持 |
| V13-07 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*KiyoriMotionTest" --tests "*WaveMotionPolicyTest" --tests "*SystemMotionPolicyTest" --no-daemon` | 四组配置满足逻辑或，重订阅不累积，不能把真实音量或播放时钟当成装饰循环关闭 |
| V13-08 | verification_pending | `adb shell settings get global animator_duration_scale`，经设置界面在当前窗口切换并恢复原值，配合 `adb shell dumpsys gfxinfo com.kiyori framestats` 在 60/120 Hz 观察主应用、阅读、生成和工坊 | 无需重建即切换；禁用时波形装饰、导航位移与加载点循环消失，恢复无双重循环。按进程分取跟踪，帧统计单独不能证明偏好生效 |
| V13-09 | verification_pending | 输入齐备后 `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，配合 `adb shell dumpsys package com.kiyori` 对照现有验证设备、生成适配来源与组件 | 构建与实包组件、版本、进程和非导出边界独立核对，阅读无反向依赖，独立壳无宿主混入。不能代替 V13-02 至 V13-08 的现场证据 |

### 可核验源码摘录

#### F13-01 · PlayerSession.startPendingMediaLoad 的 ready

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:2566-2571`

```kotlin
            snapshot.runtimeState.acceptsCommands() &&
                snapshot.surfaceLease.nativeState == PlayerNativeSurfaceState.DETACHED &&
                musicPlaybackGate.allowed
        } else {
            snapshot.runtimeState == PlayerRuntimeState.ACTIVE &&
                snapshot.surfaceLease.nativeState == PlayerNativeSurfaceState.ATTACHED && activeSurfaceLease != null
```

纯音频条件含播放门，视频分支核验运行态和表面租约。这里只能证明两条准入路径不同，首帧是否已经发声须同步焦点与原生输出观测。

#### F13-01 · PlayerSession.setPaused

`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1582-1585`

```kotlin
        if (!_state.value.hasMedia || !_state.value.runtimeState.acceptsCommands()) return
        if (runtimeConnection.setPaused(paused) != null) {
            _state.value = _state.value.copy(paused = paused)
            if(!applyingRemoteControl) localControls.tryEmit(false)
```

先投递运行时命令，再修改暂停状态。检验时以命令先后为准，单看小窗最终暂停会漏掉中间窗口。

#### F13-01 · PlayerFloatingService 的 hasAudioFocus

`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:174-179`

```kotlin
                                if (lastPaused != state.paused || !state.paused && !hasAudioFocus) {
                                    if (!state.paused && !hasAudioFocus) {
                                        hasAudioFocus = audio.requestAudioFocus(audioFocus) == android.media.AudioManager.AUDIOFOCUS_REQUEST_GRANTED
                                        if (!hasAudioFocus) {
                                            lastPaused = null
                                            player.setPaused(true)
```

小窗观察到未暂停才申请，拒绝后已有暂停动作。迟到的状态快照不可再次恢复已被用户取消的播放。

#### F13-02 · AudioPlayService.play

`libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:247-254`

```kotlin
        if (useWakeLock) {
            wakeLock.acquire()
            wifiLock?.acquire()
        }
        upAudioPlayNotification()
        if (!requestFocus()) {
            return
        }
```

开启锁时申请早于焦点检查。拒绝后应核对当次取得的锁是否已配对释放，销毁时的统一释放另验。

#### F13-02 · AudioPlayService.onAudioFocusChange 的临时丢失

`libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:623-628`

```kotlin
            AudioManager.AUDIOFOCUS_LOSS_TRANSIENT -> {
                AppLog.put("音频焦点暂时丢失并会很快再次获得,暂停播放")
                if (!pause) {
                    needResumeOnAudioFocusGain = true
                    pause(false)
                }
```

临时丢失时仅在原本未暂停的分支设置恢复意图。主动暂停、拔线和停止应撤销这次意图。

#### F13-02 · AudioPlayService 的 AUDIOFOCUS_GAIN

`libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:609-612`

```kotlin
            AudioManager.AUDIOFOCUS_GAIN -> {
                if (needResumeOnAudioFocusGain) {
                    AppLog.put("音频焦点获得,继续播放")
                    resume()
```

获得焦点直接按标志调用续播。验收需要在暂失、手动暂停和迟到获得焦点之间核对实际播放命令。

#### F13-03 · QueuedTtsPlayback.onIsPlayingChanged

`apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:317-320`

```kotlin
            override fun onIsPlayingChanged(isPlaying: Boolean) {
                speaking.value = isPlaying
                refreshPendingState()
                if (isPlaying && !started && isCurrent(request)) {
```

回调先更新发声投影，只有开始播放条件命中才进入启动分支。失去发声状态还可能源于缓冲，不能一律结算。

#### F13-03 · QueuedTtsPlayback.play 等待 done

`apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:342-345`

```kotlin
            engine.setMediaSource(source)
            engine.playWhenReady = !paused
            engine.prepare()
            return done.await() && isCurrent(request)
```

引擎准备后等待该句完成。系统暂停若只有播放状态改变，须逐项核对结束、错误、主动停止三条完成路径与后续队列。

#### F13-04 · WebSessionBrowserHost.performTextSelectionHaptic

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:941-946`

```kotlin
    fun performTextSelectionHaptic(webView: WebView) {
        if (activeWebView !== webView || !appPresentationActive) return
        activeWebView?.performHapticFeedback(
            HapticFeedbackConstants.LONG_PRESS,
            HapticFeedbackConstants.FLAG_IGNORE_VIEW_SETTING
        )
```

活动页面和前台条件已经存在。View 标志不能说明系统会振动，应用总控关闭时应在调用前截断。

#### F13-04 · WebSessionBrowserHost.showIndicatorCloseAction

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:2484-2486`

```kotlin
    private fun showIndicatorCloseAction() {
        applyIndicatorCloseEvent(BrowserMinimizedIndicatorCloseEvent.LONG_PRESS_RECOGNIZED)
        indicatorView?.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS)
```

长按先改变关闭交互状态，然后直接请求反馈。关闭触感时仍应保留前一个动作。

#### F13-04 · PhotoQuestionFloatingService 的 onLongPress

`apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt:154-157`

```kotlin
                        onLongPress = {
                            applyCloseEvent(BrowserMinimizedIndicatorCloseEvent.LONG_PRESS_RECOGNIZED)
                            indicator?.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS)
                        },
```

拍题浮标的长按也单独调用 View。与浏览器浮标各自验证，不能用一处通过代表另一处。

#### F13-05 · ReaderDesign 中的 reduceMotion 与 hapticsEnabled

`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:283-284`

```kotlin
            reduceMotion = intent.getBooleanExtra("kiyori.appearance.reduceMotion", false),
            hapticsEnabled = intent.getBooleanExtra("kiyori.appearance.hapticsEnabled", true),
```

阅读侧已有两个字段，验证应先确认传入明确的禁用值，以免与缺少参数时的默认值混淆。

#### F13-05 · KiyoriReaderChrome.ProvideHostAppearance

`apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:39-43`

```kotlin
        if (resolved != null) {
            androidx.compose.runtime.CompositionLocalProvider(
                com.kiyori.design.theme.LocalKiyoriResolvedAppearance provides resolved,
                content = content,
            )
```

解析成功后此处向内容树提供外观对象。检查消费端是否另行接收减弱动效和触感条件，保持阅读库独立。

#### F13-05 · MainActivity 的 slideIntoContainer

`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:902-906`

```kotlin
                                    (slideIntoContainer(
                                        towards = AnimatedContentTransitionScope.SlideDirection.Start,
                                        animationSpec = tween(
                                            durationMillis = NAV_SLIDE_DURATION_MILLIS,
                                            easing = KIYORI_EMPHASIZED_DECELERATE_EASING
```

这是实际执行位移的导航分支。前面的无过渡分支需分别覆盖，不能据此认定每次导航均会移动。

#### F13-06 · rememberKiyoriReducedMotion

`apps/android/src/main/java/com/kiyori/design/theme/KiyoriMotion.kt:190-193`

```kotlin
    val override = LocalKiyoriReducedMotion.current
    if (override) return true
    val context = LocalContext.current
    return remember(context) { KiyoriMotion.isSystemReducedMotion(context) }
```

局部强制减弱会立即生效。其余情况记忆键只有上下文，需在同一页面仅改变系统倍率后核对。

#### F13-06 · KiyoriTheme 的 systemReducedMotion

`apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:205-207`

```kotlin
    val configuration = LocalConfiguration.current
    val languageCode = remember(context, configuration) { LocaleUtils.getPreferredLanguageCode(context) }
    val systemReducedMotion = remember(context, configuration) { KiyoriMotion.isSystemReducedMotion(context) }
```

主主题还依赖 Configuration。测试时固定配置，区分系统倍率独变与配置刷新带来的重新计算。

#### F13-06 · KiyoriImageGenerationChrome 的 ProvideKiyoriReducedMotion

`apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:180-183`

```kotlin
        val systemReducedMotion = remember(context) { com.kiyori.design.theme.KiyoriMotion.isSystemReducedMotion(context) }
        val defaultHapticFeedback = androidx.compose.ui.platform.LocalHapticFeedback.current
        val effectiveHapticFeedback = if (config.hapticsEnabled) defaultHapticFeedback else NightmareNoOpHapticFeedback
        com.kiyori.design.theme.ProvideKiyoriReducedMotion(config.reduceMotion || systemReducedMotion) {
```

宿主适配处合并应用值与记忆的系统值。应分别检查两个来源，保留原执行器边界。

#### F13-07 · WaveVisualizer 的 pulseAnimation

`apps/android/src/main/java/com/kiyori/ui/common/WaveVisualizer.kt:73-78`

```kotlin
    val infiniteTransition = rememberInfiniteTransition(label = "wave_animation")
    val pulseAnimation by infiniteTransition.animateFloat(
        initialValue = 0.94f,
        targetValue = 1.06f,
        animationSpec = infiniteRepeatable(
            animation = tween(1800, easing = FastOutSlowInEasing),
```

组件创建无限循环。减弱时检验装饰循环是否停止，同时保留真实音量变化。

#### F13-07 · LoadingDotsIndicator

`apps/android/src/main/java/com/kiyori/feature/floating/ui/window/components/ChatIndicators.kt:15-17`

```kotlin
@Composable
fun LoadingDotsIndicator(textColor: Color) {
        val infiniteTransition = rememberInfiniteTransition(label = "dots")
```

加载点在组件入口创建过渡。需直接覆盖该组件的显示分支，检查减弱后仍有加载提示。

#### F13-08 · TtsAudioPreview 的 setAudioAttributes

`apps/android/src/main/java/com/kiyori/ui/speech/TtsAudioPreview.kt:32-35`

```kotlin
    val player = remember(artifact.file, lifecycle) {
        ExoPlayer.Builder(context).build().apply {
            setAudioAttributes(AudioAttributes.Builder().setContentType(C.AUDIO_CONTENT_TYPE_SPEECH).setUsage(C.USAGE_MEDIA).build(), true)
            setMediaItem(MediaItem.fromUri(android.net.Uri.fromFile(artifact.file))); prepare()
```

本地试听使用语音内容和媒体用途，将自动焦点处理交给 Media3。拔线行为需另测。

#### F13-08 · TtsRelayViewModel 的 MediaPlayer

`apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:154-158`

```kotlin
                val prepared = withContext(Dispatchers.IO) {
                    val mp = MediaPlayer()
                    localPlayer = mp
                    mp.setDataSource(result.file.absolutePath)
                    mp.prepare()
```

转发试听在 IO 上绑定数据并准备播放器。此段只说明准备过程，不能用它证明已取得焦点。

#### F13-08 · TtsRelayViewModel 的 prepared.start

`apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:184-188`

```kotlin
                    mediaPlayer = prepared
                    activePreviewFile = outFile
                    handedOffToPlayer = true
                    localPlayer = null
                    prepared.start()
```

交接成功后调用播放。代际检查与销毁释放各有作用，仍需测留在页面时焦点被拒或耳机断开的分支。
