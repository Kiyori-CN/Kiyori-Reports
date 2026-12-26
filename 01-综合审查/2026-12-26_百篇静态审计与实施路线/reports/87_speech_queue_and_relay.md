---
id: "87"
wave: 14
title: "宿主语音合成队列、流式音频与中转"
category: "离线媒体、模型与跨设备数据"
scope: ["apps/android/src/main/java/com/kiyori/runtime/api/voice/", "apps/android/src/main/java/com/kiyori/platform/util/TtsSegmenter.kt", "apps/android/src/main/java/com/kiyori/feature/chat/", "apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt", "apps/android/src/main/java/com/kiyori/ui/speech/", "apps/android/src/test/java/com/kiyori/runtime/api/voice/", "docs/doc-src/contracts/speech_synthesis.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261211-perf"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 8
  p2: 4
verification_pending_items: 12
---

# 87 宿主语音合成队列、流式音频与中转

**先验证一条四句消息。** 第一句播放时按暂停，前三句已经提交，第四句还在调用方。当前暂停会取消补交第四句的任务，继续按钮只恢复引擎。即使队列严格按序播放，用户也可能听不到消息末尾。另一个优先检查点是跨客户端接管。旧文档的失败清理可能停止刚接管的聊天语音。

[范围](#scope) · [调用链](#calls) · [发现](#findings) · [工单](#plan) · [验证](#verify)

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

- 两库 main 与表头一致，产品工作区干净。遵循两库 `AGENTS.md`、产品 `CONTEXT.md:136-149` 和 `docs/doc-src/contracts/speech_synthesis.md:9-13,21-54`。按 `docs/doc-src/contracts/ai_interaction.md:146-147` 区分整条消息预取与流式自动朗读。仅用 Git 只读清单、rg 和 PowerShell UTF-8 文本定位，未执行脚本、构建、测试、Lint、网络或设备操作。
- 在产品根按 `git ls-files 'apps/android/src/main/java/com/kiyori/runtime/api/voice/*.kt'` 取含 relay 的 28 文件，平行 test 树 6 文件。检索声明、enqueueSentence、enqueueReadingSentence、synthesizeToAudioFile、stop、onClosed 和文件发布点，向外追踪到 UI、消息回调、共享工厂和文档控制器。全查 6 个指定对象和 4 种中转来源，按调用分支抽核实现。未逐一核对每个厂商的音色、计费及真实服务状态，未审 STT、浏览器独立朗读、阅读分角或媒体焦点政策。
- 复核正式批次 `20261211-perf/D04`（报告库 `05-性能与包体优化/2026-12-11_性能包体与生命周期/Kiyori-performance-size-audit-2026-12-11.txt:313-323`）。现 `apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:135-155` 已有试听代、独立临时文件和 IO 准备，旧项仅作对照。检索三批 Wave 0、施工图 A–E，`work/20261226-blueprint-a-subprocesses/blueprint.md:110,709` 涉阅读服务和路由，不作队列依据。
- 核过总索引及 [46](46_synthesis_dedup_and_conflict_resolution.md)、[48](48_synthesis_redlines_and_compatibility_audit.md)、[50](50_synthesis_execution_work_orders.md)。F03-07/G025 保留首次调用，F13-03/G099 与 F20-01/G152 留 W050 处理系统暂停及前台超时，F13-08/G104 留试听焦点，F24-06/G190 留骤停暂存，25 的连接池与代理另验。[60](60_reader_cast_speech_segments.md) 的 F60-05 处理同 ID 修订的缓存复用，本篇只查未命中明确配置时本次实际路由。没有挪用 37 的 Lint 存量。

<a id="calls"></a>

## 2. 现状量化画像与热点分布

| 边界与分母 | 静态行为和反证 | 未覆盖的转换 |
| --- | --- | --- |
| 宿主 voice 目录 22 个直接文件、relay 6 个。6 个类声明 QueuedSpeechService | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedSpeechService.kt:12-32` 约定句柄对应真实结束。`apps/android/src/main/java/com/kiyori/runtime/api/voice/HttpVoiceProvider.kt:104,241-249`、`apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialVoiceProvider.kt:52-59,73-80`、`apps/android/src/main/java/com/kiyori/runtime/api/voice/DoubaoWebVoiceProvider.kt:36-42,60-65` 直接建同型队列。另有 `apps/android/src/main/java/com/kiyori/runtime/api/voice/MiniMaxVoiceProvider.kt:105-128`、`apps/android/src/main/java/com/kiyori/runtime/api/voice/MimoVoiceProvider.kt:113-136` 经 HTTP 委托及 `apps/android/src/main/java/com/kiyori/runtime/api/voice/VitsVoiceProvider.kt:188-189,213-246,321-341` 的独立两级队列 | VITS 有单槽播放缓冲，不套用公共队列计数推导。工厂在 `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt:68-82,101-106` 将普通 OpenAI 交 Official，Realtime 单列，不能按文档举例认定两者都不排队 |
| 预取 1 个整条消息调用处，文档另有窗口 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt:338,794-826` 连接朗读和控制。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2402-2435` 逐块回调，仅首块打断。`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:629,4088-4099,4128-4155` 每次另启 Job，只按引擎能力选择预取。文档 HTTP 在 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt:105-139` 也先投至多三句 | 三句是每个调用的窗口。自动朗读多次回调可有多个 Job，当前单字段只记录最近者。FIFO 只保证实际提交顺序，无法证明不同 Job 的提交先后 |
| 公共队列 1 个调度循环、1 个播放循环 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:44-45,70-84,115-198` 并发默认 3，夹至 1–4，prepared 容量 4，先启动再发送。每次按队头 await，准备逆序完成仍顺播。`apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:317-353` 播放器禁隐式重试，开始通知仅一次，finally 卸监听 | requests 不限长，准备许可只保住执行中的合成，并不限制已收文本和返回的流。不能把 4 当全部在途上限，更无实测内存结论 |
| 文件工作台 4 种后缀、2 种成品 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsDocumentInput.kt:20-55,83-104` 拷贝限 25 MiB，PDF 权限与 500 页，DOCX 正文 16 MiB，文本严格解码。`apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsAudioFiles.kt:9-29,32-38` 最多 50,000 UTF-16 单元，默认切 400，避代理对。非尾段最短 201，故最多 248 个非尾段加尾段，低于 400 段 | `apps/android/src/main/java/com/kiyori/ui/speech/TtsWorkbenchViewModel.kt:46-108,112-140,143-168` 独立 profile、非空段串行、24 kHz 单声道 PCM16、单段 32 MiB 和合计 256 MiB、完整 WAV 或 MP3 后主线程改名发布。SAF 固定文件，取消不主动换掉上次成功结果。未验外部写端或实际解码 |
| 语音目录测试 6 文件、24 个 @Test | `apps/android/src/test/java/com/kiyori/runtime/api/voice/BoundedSpeechPrefetchTest.kt:20-98` 5，`apps/android/src/test/java/com/kiyori/runtime/api/voice/QueuedTtsPlaybackTest.kt:14-35` 1，`apps/android/src/test/java/com/kiyori/runtime/api/voice/TtsStreamingAudioTest.kt:18-35` 1，`apps/android/src/test/java/com/kiyori/runtime/api/voice/HttpTtsRateParameterTest.kt:8-31` 3，`apps/android/src/test/java/com/kiyori/runtime/api/voice/TtsSynthesisContractTest.kt:13-81` 10，`apps/android/src/test/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngineTest.kt:13-69` 4 | 当前 stop 用例先等旧请求收尾才提新句，标准 WAV 测精确载荷，模板测试只验 JSON。未见下文的跨代交错、格式回读和拒收矩阵。以上为源码注解数 |

### 2.1 流确认的有效保护

`apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialTtsAudioStream.kt:12-34` 对火山要求码 20000000，对阿里要求 stop，均须非空且限制解码后总量。`apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialVoiceProvider.kt:172-204,228-255` 对普通 HTTP 累计字节，流分支逐行限长，遇完成即停读。[DONE] 提前结束仍须经过 finish，不能把普通 EOF 写成成功。解析器能拒绝完成后再喂帧，但外层已 break，不能声称验证了后续帧。讯飞核状态 2 和非空。豆包网页在 `apps/android/src/main/java/com/kiyori/runtime/api/voice/DoubaoWebVoiceProvider.kt:98,113-129` 累积 AAC，核 finish、正常关闭码和非空。上述保护均不能替另一协议确认终态。

### 2.2 中转四个实际调用点

| 来源 | 调用实参 | 输出与所有权 |
| --- | --- | --- |
| 系统 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:139-158` 请求 voice 或已装载 voice，系统 rate、pitch 除 100 后显式传，拒自递归 | 原格式文件再解码投递 PCM，未省略调速参数 |
| HTTP | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:150-192,245-270` 可传 profile 或 voice、速率、音高，速率大于 4 另作映射，拒自递归 | 三个合成分支共用 handleSynthesize，只有 mp3 置 preferMp3 |
| 内置阅读 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:126-151` 仅在 Bundle 有键时取 rate、pitch，传 profileId，两个布尔量均 false | 返回 URI、MIME 与实际配置 ID。此处不推断 reader 每次都传倍率，桥消费仍归 60-E |
| 试听 | `apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt:144-152` 传非空固定 ID，未传 rate、pitch，两个布尔量均 false | 试听自行管理文件。不能把强制 WAV 套到这三个非 HTTP 调用 |

四路均在 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:180-212` 按本次配置清洗，缺省才取 profile 倍率，夹至 0.4–3.0 和 0.4–2.5，经工厂创建独立引擎、限时初始化与合成、finally shutdown。与聊天、文档共用单例的区别见 `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt:113-145`。

## 3. 制度性与根因诊断

1. **引擎持有已入队语句，调用方持有未提交余文。** 取消调用方会丢余文，异常退出也不会自动撤销引擎独立作用域中的已提交句。自动朗读每次新 Job 又清暂停标志。需要在同一播放代下处理新块、暂停、补交与失败。
2. **句柄结算和当前代状态是两个判据。** 旧句必须完成一次，但不能再扣新代计数，也不能重新取最新单例执行旧清理。队列入口、并发准备、已就绪音频和 HTTP 客户端各自占用资源，单个信号量覆盖不了这些阶段。
3. **音频数据、协议完成、格式验证与接收确认各有失败条件。** 收到字节不能替代请求确认，格式猜测不能证明可播放，开始回调也无法证明末块已接收。工作台已有分段与原子发布，优先让薄弱路径满足相同的完整性判据，保留不同出口的编码约定。

<a id="findings"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F87-01 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4131-4148,4227-4260` pauseSpeaking、resumeSpeaking，`apps/android/src/main/java/com/kiyori/runtime/api/voice/BoundedSpeechPrefetch.kt:35-51` | 手动暂停后仅能恢复已提交窗口，剩余句无人再投。若 pause 返回 false，生产者也已取消 | 将暂停当作结束生产 | 中 | W052 收口，保留 G099 |
| F87-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:176-195` failRequest 调用，`apps/android/src/main/java/com/kiyori/runtime/api/voice/BoundedSpeechPrefetch.kt:43-49`，`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4183-4204` | 首句准备或播放抛普通异常，界面提示失败后同批后句仍可出声 | 仅 false 分支停播，异常经 await 跳出，队列继续 | 中 | 不重发，不停新代 |
| F87-03 | P1 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt:79,127-131,145-151,268-289` requestStop，`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4018-4023,4143-4148,4214-4216` | 聊天打断文档，旧文档收到 false 后反过来停止聊天。换配置后重新取服务也可能停错实例 | 本地导航代无法仲裁共享输出 | 高 | 唯一服务，88 交接 |
| F87-04 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:95-112,125-128,210-224,242-262` completeRequest、stop | 旧句已被调度器取走，停播归零后新句入队，旧句迟到结算可把新句准备期标空闲 | 单句一次完成未隔离跨代扣减 | 中 | W050 合并 |
| F87-05 | P2 | `apps/android/src/main/java/com/kiyori/platform/util/TtsSegmenter.kt:37-53,56-77,100-115` splitAdaptive，`apps/android/src/main/java/com/kiyori/runtime/api/voice/OfficialVoiceProvider.kt:86-90` | 清洗后 1,025 个连续无标点汉字可整串入队，官方引擎直接拒绝 | 长度仅决定可以切出，返回整个缓冲 | 低 | 保留原文及小数规则 |
| F87-06 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/HttpVoiceProvider.kt:267-269,471-482,675`，`apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsStreamingAudio.kt:17-34` readAt | 文档启用直接流式播放且解码器持续前读时，临时文件可越过单段 32 MiB | 16 KiB 限单次缓冲，绕开非流式累计限制 | 中 | 保留回读和一次请求 |
| F87-07 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:172-178,213-218,248-264,304-310,339-350` requestAudio | 非空音频子事件先结束，后续整次响应失败或提前关闭已无法推翻交付 | 两层 done 竞争同一个成功句柄 | 中 | 保留两组事件别名 |
| F87-08 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsDocumentInput.kt:53-81,95-97` read，`apps/android/src/main/java/com/kiyori/ui/speech/TtsWorkbenchViewModel.kt:42-45` | DOCX 正文含合法转义字符或 CDATA，分词器分开发令牌时仅普通文字留下，仍能通过非空检查 | 使用 nextToken，仅消费 TEXT | 低 | 保留声明拒绝及限额 |
| F87-09 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayPreferences.kt:19-26`，`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:126-157,184-204` resolveProfile | 明确指定的 ID 已删除，当前配置有效时可用另一引擎处理文本，固定本地配置可能变成网络合成 | 未指定与未命中共用 current | 中 | 不修改历史偏好或协议 |
| F87-10 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:42-46,68-82,95-125,251-270` acceptLoop、handleSynthesize | 旧监听退出可清新监听状态，已接入的旧客户端独立继续合成。慢客户端并存会各自整文件读入 | 客户端不属于监听 Job，缺同代检查与在途上限 | 高 | 仅服务端请求，不重计 G152 |
| F87-11 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:249-265,292-298`，`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:192-198,212-233,452-486` detectAudioMime | 请求 WAV 可原样得到压缩音频。AAC 等也可能被视作 MP3，跳过所需转码 | 目标格式压成一个布尔值，弱签名和未知扩展名当作 MPEG | 高 | 兼容模板与原格式出口 |
| F87-12 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:277-292,328-357` tryStreamWavPcm16，`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:159-199` onSynthesizeText | 声明长于实载的 WAV 可交付前缀。首块后异常可能从头重解，拒收后仍走 done | 探测、已投递与失败未分开，未验完整度和 start 返回值 | 高 | 保持 Android 回调契约 |

### 4.1 可控时序及判断边界

- **01–03。** 固定四句、窗口三，第一句未结束时暂停。若已全部提交则不能复现丢尾。用普通异常替换首句 false，可区分引擎返回失败和抛错。跨端另取同一个 HTTP 实例，文档句柄在聊天 interrupt 后才恢复执行，文档的 check(false) 进入 requestStop，等待中的旧 stop 只与本控制器串行。浮窗 `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:506-515,547-556` 已有自身身份锁，文档和聊天并不通过此锁。
- **04–06。** 调度器取 A、挂在主线程登记前，主线程 stop 并登记 B，随后 A 见代已变走第 153 行 false，从 B 的 1 扣至 0。B 尚未发声才观察到空闲。消费方 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:475-485` 还核本地任务集合，不据此断言界面必然提前结束。长句例限整条消息，工作台已分段。直接流式播放的反例须启用文档流式且无响应处理链，`apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsStreamingAudio.kt:57-61` 已在关闭时先关网络再删文件，缺口在活跃期间。
- **07–09。** Realtime 第 214 行跳过完成后消息，故先来 audio.done 再来失败响应，与反向顺序结果不同。各兼容服务实际发帧次序待验。DOCX 取左右有字的转义与 CDATA，只有解析器独立上报时触发，禁止放开文档声明。配置反例取无 hint、固定 ID 已不存在且 current 有效，或已删除的带前缀系统 voice。空配置跟随当前属合法行为，保留 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:92-119` 的默认名称语义。
- **10–12。** 旧 accept 阻塞，stop 关闭监听后新 start 已令 running 为真，旧循环退出的 compareAndSet 可能改掉新值。监听积压参数 32 不限制已接入的合成。客户端断开不保证被立即察觉，不能据此声称已取消计费。格式例分别用真实 MP3 请求 WAV、ADTS 头的 AAC 请求 MP3，后者也能通过高位掩码。系统路径声明 8 字节、实际仅 4 字节仍可进入 onFormat。已交付后抛错被 getOrDefault(false) 变成再试 MediaCodec，能否重放取决于解码器。audioAvailable 非成功会置停止位，本地接着调用 done，Android 最终怎样分派需实机确认。

<a id="plan"></a>

## 5. 分阶段打磨与重构方案

按完整路径先查 50，再查已归档 51 起各篇第 5 章。每行一个写者。W052 已有 F15-02/G114、61B、62-B、63-C，原持有人增量合并；W050 保持 W023 前置。各新增测试类尚不存在。先用隔离夹具锁定失败序列，再交接消费者，最后验实际媒体。

### 5.1 第一阶段，保住消息尾部和当前播放代

| 持有人与对应关系 | 独占文件 | 实施和撤回 |
| --- | --- | --- |
| 87-B 共享服务持有人，F87-02/03 → V87-02/03 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt`，拟增 `apps/android/src/test/java/com/kiyori/runtime/api/voice/SpeechClient87Test.kt` | 在现有 serviceOwner 旁给当前播放签发仅内存票据，绑定实例、调用方和播放代，reset 作废。串行执行接管、授权提交与 stopIfCurrent，交接先撤旧提交权、等原服务停稳再放新提交，不能持锁等整句结束。文档启动时捕获，pause、resume、异常、shutdown 只用原票。不同客户端无接管资格则走现有明确失败。撤回前排空所有使用者，再移除票据 |
| W052 聊天 VM，F87-01/02/03 → V87-01/02/03 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt`，拟增 `apps/android/src/test/java/com/kiyori/feature/chat/viewmodel/SpeechQueue87Test.kt` | 按消息代串行接收自动块，保持块次序与原逐句策略，仅独占整条使用窗口。对未提交的自动块按本代设字符和条数上限，满时按原失败通道结束本次朗读，不阻塞消息持久化、不静默丢块。暂停先封补交、成功后留生产 Job，拒绝则解除等待。恢复成功放行，stop 或接管才取消。false、普通异常统一按票停止并只提示一次，取消原样传播。窗口已提交句的失效要与 W050 同步。撤回仅撤语音调用差量 |
| W050 队列持有人，F87-02/04 → V87-02/04 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/voice/QueuedTtsPlaybackTest.kt` | 失败在播放循环取下一句前作废同批余句，保留原异常给首个句柄。主线程按代登记未完成请求，切代先摘旧集合再唤醒句柄，旧回执只释放自身。停止、发送失败与未交付都走同一结算，不用全局归零修补。撤回前等旧准备任务关闭，保留 G099 的焦点分支 |

给 88 的 `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt` 和 `apps/android/src/test/java/com/kiyori/feature/floating/voice/SpeechInteractionManagerTest.kt` 仅交接 F87-03/V87-03 的票据核对和迟到停止断言。沿用其本地身份校验，提交前后核共享播放代，切勿持两个锁等待彼此。接线未齐不放行跨客户端场景。

### 5.2 第二阶段，约束输入与流完成

| 持有人与对应关系 | 独占文件 | 实施和撤回 |
| --- | --- | --- |
| 87-C 分段，F87-05 → V87-05 | `apps/android/src/main/java/com/kiyori/platform/util/TtsSegmenter.kt`、`apps/android/src/test/java/com/kiyori/platform/util/TtsSegmenterTest.kt` | 只在整段 splitAdaptive 限定本次候选前缀，沿用首句 50、后句 96 的阈值与软硬标点，保留下一字符判小数，硬截避开代理对，余文继续。撤切点，不改调用协议 |
| 87-D 流文件，F87-06 → V87-06 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsStreamingAudio.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/voice/TtsStreamingAudioTest.kt` | 已知超长先拒，未知长度按实际新字节累计，每次写盘前校验，越界抛 IO 失败并由 Audio 原持有人关闭。回读不计新量，不二发。撤回前关在读响应 |
| 87-E 响应，F87-07 → V87-07 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt`，拟增 `apps/android/src/test/java/com/kiyori/runtime/api/voice/RealtimeTerminal87Test.kt` | 抽出同文件内部事件归约。音频 done 只封数据，整次 completed 且非空完整 PCM 才放行，失败、提前关闭、解析错误及取消各终结一次。兼容站点若仅发子事件须先取得终态契约和夹具，证据不足不静默接受。撤回先取消在途 socket |
| 87-F 导入，F87-08 → V87-08 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsDocumentInput.kt`，拟增 `apps/android/src/androidTest/java/com/kiyori/runtime/api/voice/TtsImport87Test.kt` | 在原 t 内消费 TEXT、CDSECT 和可确认的内建或数字引用，统一经 LimitedTextWriter。未解析或不支持的引用明确失败，维持 DOCDECL 拒绝。撤解析分支，不重写原文件 |

### 5.3 第三阶段，核准中转目标和输出

| 持有人与对应关系 | 独占文件 | 实施和撤回 |
| --- | --- | --- |
| 87-G 引擎与系统出口，F87-09/11/12 → V87-09/11/12 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngineTest.kt`，拟增 `apps/android/src/androidTest/java/com/kiyori/runtime/api/voice/relay/RelayOutput87Test.kt` | 先分默认、固定 ID、显式别名。固定目标缺失直接失败，合法别名保持原顺序。内部区分原格式、WAV、MP3，保留原函数签名，按可验证编码决定直送或委托原 FFmpeg 同目录暂存、成功后交付，失败收回本次所有暂存。WAV 探测只在未交付且确属其他格式时转 MediaCodec，核声明长度、完整帧、实际读取和正样本。核 start、逐块不超过正的 maxBufferSize、拒收即终止，按系统协议区分主动 stop、error 和必需的收尾，不重复 start 或把失败当成功。先撤 HTTP 消费者再撤内部解析及编码 |
| 87-H 回环服务，F87-10/11 → V87-10/11 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt`，拟增 `apps/android/src/test/java/com/kiyori/runtime/api/voice/relay/RelayLifetime87Test.kt` | start 冻结当前监听对象与已确认配置，旧 finally 仅在对象仍一致时改状态。每代管理客户端子任务和套接字，接入时有界准入，超额明确拒绝，单连接失败隔离。stop 先摘本代、关监听和本代连接，取消本代任务，传播取消，阻塞写另有到期关闭。交给 87-G 明确格式，最终按实际长度分块写，响应已开始不得再补第二个错误头。撤回先停接入，等清理完成再退接线 |

## 6. 兼容性、风险与红线核对表

| 约束 | 拒绝条件 |
| --- | --- |
| R48-01/04/05 | 冻结 0.1.0/1、应用身份、命名空间、历史路由、兼容层、组件、AIDL/JNI、语音名、回环接口和桥方法。reader 不依赖 app，Nightmare 原执行器、命名空间、WebToApp 上游与来源锁、独立 shell 不动，terminal 仅父仓引用 |
| R48-02/03 | 保留唯一 profile、工厂、FFmpeg 和各自播放持有人。禁止静默替换引擎、重投、改焦点策略或把中转四路共用同一聊天实例。未确认目标不得发送 |
| R48-06/07 | 旧存储、ObjectBox 版本及 UID 备份不变，保留离线引擎、模型和许可。只收回本次确属自己且无读者的暂存，不清旧缓存或 SAF 原件。本机忽略输入缺失不计问题 |
| R48-08/09/10 | 双语 README、历史证据和既有测试保留。日志和夹具不含真实正文、账号、端点凭据。按单写者合并，缺兼容证据停止对应变更 |

## 7. 防退化制度与自动化守卫设计

- 在上列夹具用可控 Deferred 控制“已取走、已登记、准备完成、开始、结束”五个点，不用 sleep 排竞态。按匿名代和句序号记录提交、起播、结束、释放序列。逆序完成须顺播，任一失败后的同批开始数为零，旧代回执不能改变新代集合。自动块连发时只保留一个有序提交者，检查慢消费者下不会无限创建已提交句柄。
- 数据层用内存响应和私有临时文件，按有效字节累计并回读容器，独立解码后核帧数。平台终态、文件发布、系统回调接收、HTTP 完整写出分别断言，不拿 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:235-248` 的合成成功日志证明客户端收到了音频。
- 回环用假监听器、虚拟时钟和可阻塞输出流。持满约定上限再加一，验拒绝、释放后再接入、慢端退出、旧代晚退。真实系统回调和编解码另用获准设备。没有选中用例、只有编译结果或缺负例均保持待验。

<a id="verify"></a>

## 8. 后续实测与 `verification_pending` 清单

下列命令均未运行。共同前提为后续获准验证、产品根具备固定工具链与本地输入、对应工单及新增断言已落地。单测串行，用假服务、无真实账户或外部请求。设备项需获准专机、匹配构建、隔离样本和平台解码器。

| 编号 | 状态 | 条件、对应工单与建议命令 | 样本与判据 |
| --- | --- | --- | --- |
| V87-01 | verification_pending | F87-01，W052 新夹具 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechQueue87Test"` | 四句首句中暂停、恢复，拒绝暂停和暂停时自动块到达。成功暂停不新增提交，恢复按序各一次，拒绝不丢尾，自动块超额可见失败。少句、错序或重播即失败 |
| V87-02 | verification_pending | F87-02，W052、W050、87-B 接齐 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechQueue87Test" --tests "*BoundedSpeechPrefetchTest" --tests "*QueuedTtsPlaybackTest"` | 首句 false、抛错、主动取消、正常逆序准备。前两者后句零起播，取消不提示普通失败，正常顺播。任一旧句越界失败 |
| V87-03 | verification_pending | F87-03，87-B、W052 和 88 合并后 `.\gradlew.bat :app:testDebugUnitTest --tests "*SpeechClient87Test" --tests "*SpeechInteractionManagerTest"` | 文档 A 被聊天 B 接管、浮窗旧 stop 迟到、重置后再清理。B 不受影响，当前票据 stop 有效。误停、旧提交或死锁失败 |
| V87-04 | verification_pending | F87-04，W050 补交错点后 `.\gradlew.bat :app:testDebugUnitTest --tests "*QueuedTtsPlaybackTest"` | A 已取未登记，停后 B 立即入队，A 才结算。B 就绪前保持 pending，B 完成后转空，句柄各结一次。提前空闲失败 |
| V87-05 | verification_pending | F87-05，87-C 补测后 `.\gradlew.bat :app:testDebugUnitTest --tests "*TtsSegmenterTest" --tests "*TtsSynthesisContractTest"` | 无标点 1,025 字、边界代理对、小数及末标点。全部片段合法，顺序重组无丢字，工作台原测试仍成立。超平台限制失败 |
| V87-06 | verification_pending | F87-06，87-D 补流后 `.\gradlew.bat :app:testDebugUnitTest --tests "*TtsStreamingAudioTest"` | 已知及未知长度，限值、加一字节、回读及停播。等限成功，越限不追加，关闭清文件且请求一次。重发或多写失败 |
| V87-07 | verification_pending | F87-07，87-E 新事件夹具 `.\gradlew.bat :app:testDebugUnitTest --tests "*RealtimeTerminal87Test" --tests "*TtsSynthesisContractTest"` | 两种别名后接完成、失败、EOF 和空数据，另跑火山、阿里完成与缺帧。仅符合各自终态且有音频时交付一次。提前出文件失败 |
| V87-08 | verification_pending | F87-08，87-F 新设备夹具 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.api.voice.TtsImport87Test` | 普通字、转义与 CDATA 混排，制表、换行、声明及超长。合法文本逐字保留，声明和超限明确失败。漏字却提示导入成功即失败 |
| V87-09 | verification_pending | F87-09，87-G 提取解析并补测 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriTtsRelayEngineTest"` | 无指定、有效别名、缺失固定 ID、过期前缀 voice、默认系统名。仅合法目标命中，缺失时零引擎创建，误用当前配置即失败 |
| V87-10 | verification_pending | F87-10，87-H 新客户端夹具 `.\gradlew.bat :app:testDebugUnitTest --tests "*RelayLifetime87Test"` | 旧代阻塞写期间重启、断开单端及满额。旧代资源归零，新代仍可接入，单端失败不取消同代其他端。跨代清状态、额外合成或重复响应头失败 |
| V87-11 | verification_pending | F87-11，87-G/H 接齐且有离线 FFmpeg，设备 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.api.voice.relay.RelayOutput87Test` | WAV、MP3、AAC 交叉请求两格式，另取未知文件及转码失败。实际编码、模板和 MIME 匹配，失败无成品，非 HTTP 原格式不变。只换后缀失败 |
| V87-12 | verification_pending | F87-12，87-G 补 JVM 和设备回调 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriTtsRelayEngineTest"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.api.voice.relay.RelayOutput87Test` | 标准 PCM、短载荷、非整帧、start 拒绝、小缓冲、中途拒收及 stop。正常逐字节一致，失败无第二次开始、无越限且终态区分取消。前缀报成功或重复解码即失败 |

### 可核验源码摘录

#### F87-01 · pauseSpeaking

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4232-4235`

```kotlin
                speechPlaybackJob?.cancel()
                speechPlaybackJob = null
                logSpeechState("pauseSpeaking.cancelPlaybackJob")
                val success = ensureActiveVoiceService()?.pause() == true
```

暂停先撤销了正在等待首句回执的调用方。引擎即使保住前三句也无法自行补交余文。

#### F87-01 · BoundedSpeechPrefetch.run

`apps/android/src/main/java/com/kiyori/runtime/api/voice/BoundedSpeechPrefetch.kt:47-50`

```kotlin
            if (next < count) {
                beforeSubmit(next)
                pending.addLast(submit(next))
                next++
```

补交发生在前一回执返回后。测试须留至少一句在窗口外。

#### F87-02 · QueuedTtsPlayback 播放循环

`apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:190-195`

```kotlin
                } catch (failure: Exception) {
                    failRequest(task.request, failure)
                } finally {
                    readyAudio?.let { audio ->
                        withContext(NonCancellable + Dispatchers.IO) { audio.close() }
                    }
```

普通异常完成本句并清理音频，循环没有在此撤销后句。要核对同批下一句是否仍能开始。

#### F87-02 · speakMessage 异常分支

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4200-4203`

```kotlin
            } catch (e: Exception) {
                logSpeechState("speakMessage.exception", "type=${e::class.java.simpleName} message=${e.message}")
                AppLogger.e(TAG, "朗读消息失败", e)
                uiStateDelegate.showToast(context.getString(R.string.chat_speak_message_failed, e.message ?: "Unknown error"))
```

异常直接进入提示分支，跳过 played 为 false 时的停播。收尾需要核准本次播放代。

#### F87-03 · DocumentNarrationController.requestStop

`apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt:283-287`

```kotlin
    private fun requestStop() {
        val previous = stopping
        stopping = scope.launch {
            // 连续切章时，新 stop 必须包含之前尚未完成的 stop；否则旧停止会打断新播放。
            try { previous?.join(); voice().stop() }
```

这里只等待本控制器前次停止，执行时又取服务。迟到清理只能作用于原会话。

#### F87-03 · VoiceServiceFactory.getInstance

`apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt:140-145`

```kotlin
    fun getInstance(context: Context): VoiceService {
        try {
            return serviceOwner.get(
                readConfiguration = { readConfiguration(context.applicationContext) },
                create = { configuration -> createVoiceService(context.applicationContext, configuration) },
            )
```

调用方共用原工厂的 serviceOwner。核准当前服务身份还要识别同一实例上的接管。

#### F87-04 · completeRequest

`apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:99-104`

```kotlin
    private fun completeRequest(request: Request, played: Boolean) {
        if (request.completion.complete(played)) {
            val remaining = activeRequestCount.decrementAndGet().coerceAtLeast(0)
            if (remaining == 0) activeRequestCount.set(0)
            refreshPendingState()
        }
```

以句柄完成为扣减条件，未判断其是否属于当前计数集合。

#### F87-04 · QueuedTtsPlayback.stop

`apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:257-261`

```kotlin
        player?.stop()
        player?.clearMediaItems()
        speaking.value = false
        activeRequestCount.set(0)
        pendingOrPlaying.value = false
```

停止直接归零，需让未完成的旧调度在新请求入队之后才返回以复核。

#### F87-05 · nextAdaptiveSegmentEnd

`apps/android/src/main/java/com/kiyori/platform/util/TtsSegmenter.kt:52-53`

```kotlin
            if (buffer.length >= MAX_SEGMENT_LENGTH) return buffer.length
            return -1
```

首句找不到标点时返回全部缓冲长度。用整条长消息验证实际切出长度。

#### F87-06 · TtsStreamingAudio.readAt

`apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsStreamingAudio.kt:27-31`

```kotlin
        while (position >= length && !ended) {
            val received = input.read(buffer)
            if (received < 0) ended = true
            else if (received > 0) { disk.seek(length); disk.write(buffer, 0, received); length += received }
        }
```

新字节先追加再增长长度，未核累计上限。回退到已写区间时不应重复计费或扣预算。

#### F87-07 · OpenAIRealtimeVoiceProvider.requestAudio

`apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:248-252`

```kotlin
                    "response.output_audio.done", "response.audio.done" -> {
                        completeAudioResponse(deferred, audioBuffer)
                        webSocket.close(1000, "audio_complete")
                    }
                    "response.done" -> {
```

音频子事件直接完成结果并关连接。应在同一会话内对照后到的响应状态。

#### F87-07 · completeAudioResponse

`apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:343-346`

```kotlin
        if (deferred.isCompleted) return
        val audioBytes = synchronized(audioBuffer) { audioBuffer.toByteArray() }
        if (audioBytes.isNotEmpty()) {
            deferred.complete(audioBytes)
```

非空即可完成句柄，迟到的失败无法改写这个结果。

#### F87-08 · TtsDocumentInput.read

`apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsDocumentInput.kt:71-74`

```kotlin
                            XmlPullParser.TEXT -> if (inText) writer.append(parser.text)
                            XmlPullParser.END_TAG -> when (parser.name) {
                                "t" -> inText = false
                                "p" -> writer.append('\n')
```

正文只在 TEXT 下追加。结合第 78 行的令牌读取方式，需单验被分离的字符事件。

#### F87-09 · KiyoriTtsRelayEngine.resolveProfile

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:142-146`

```kotlin
            relayConfig.relayProfileId.isNotBlank() -> snapshot.profiles.firstOrNull {
                it.id == relayConfig.relayProfileId
            }
            else -> null
        } ?: snapshot.current
```

固定 ID 查无结果会与未指定一样选当前项。此处完全不涉及旧缓存读取。

#### F87-10 · KiyoriHttpTtsRelayServer.acceptLoop

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:112-117`

```kotlin
            scope.launch {
                handleClient(context, client)
            }
        }
        if (running.compareAndSet(true, false)) {
            KiyoriTtsRelayEngine.updateHttpServerState(false, boundPort, null)
```

客户端挂在共享 scope 下，循环退出也只看共享布尔量。旧代清理不能改变新监听状态。

#### F87-10 · KiyoriHttpTtsRelayServer.stop

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:95-102`

```kotlin
    @Synchronized
    fun stop() {
        running.set(false)
        runCatching { serverSocket?.close() }
        serverSocket = null
        acceptJob?.cancel()
        acceptJob = null
        KiyoriTtsRelayEngine.updateHttpServerState(false, boundPort, null)
```

停止关闭监听并取消 acceptJob，未登记已接入连接。核查旧连接关闭和新代存活须分开。

#### F87-11 · handleSynthesize 的 wantMp3

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:249-251`

```kotlin
        val relayConfig = KiyoriTtsRelayPreferences(context).getConfig()
        val wantMp3 = (format?.lowercase(Locale.ROOT) ?: relayConfig.defaultFormat) == "mp3"
        val tempFile = File(context.cacheDir, "http-tts-${UUID.randomUUID()}.${if (wantMp3) "mp3" else "audio"}")
```

WAV 请求只有布尔量为假的信息。与其余原格式调用分离后再做输出验证。

#### F87-11 · detectAudioMime 的缺省判断

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:480-485`

```kotlin
        return when (file.extension.lowercase()) {
            "wav" -> "audio/wav"
            "mp3" -> "audio/mpeg"
            "ogg", "opus" -> "audio/ogg"
            "m4a", "aac" -> "audio/mp4"
            else -> "audio/mpeg"
```

临时 .audio 文件在未命中头判断时会被当作 MPEG。必须独立回读验证目标编码。

#### F87-12 · tryStreamWavPcm16

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:328-331`

```kotlin
                        "data" -> {
                            dataOffset = raf.filePointer
                            dataSize = chunkSize.coerceAtMost(raf.length() - dataOffset)
                            break
```

声明字节数被剩余长度截小。非空前缀不能替代真实完整性检查。

#### F87-12 · onSynthesizeText 的 onFormat

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:167-171`

```kotlin
                    onFormat = { sampleRate, channels ->
                        if (!stopRequested.get()) {
                            callback.start(sampleRate, AudioFormat.ENCODING_PCM_16BIT, channels)
                            callbackStarted = true
                        }
```

调用 start 后直接置已启动标志，未核接收结果。拒收不得进入数据投递。

#### F87-12 · onSynthesizeText 的终态

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:189-193`

```kotlin
                if (!callbackStarted && !stopRequested.get()) {
                    callback.error(TextToSpeech.ERROR_OUTPUT)
                } else {
                    callback.done()
                }
```

已停止时也进入 done 路径。核对系统所需收尾及错误标志，不能仅靠调用次数判断外部是否收到成功。
