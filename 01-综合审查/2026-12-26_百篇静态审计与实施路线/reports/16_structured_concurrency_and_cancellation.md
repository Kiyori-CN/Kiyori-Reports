---
id: "16"
wave: 4
title: "结构化并发、CancellationException 吞噬与裸 Scope 清债"
category: "协程、ANR、内存、状态恢复与后台功耗"
scope: ["**/src/main/**/*.kt", "**/src/main/**/*.java", "docs/doc-src/contracts", "tools/webtoapp/integration.py"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: []
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 3
verification_pending_items: 7
---

# 16 结构化并发、CancellationException 吞噬与裸 Scope 清债

[扫描](#1-审计目标范围前置基线与扫描方法) · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [验证](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

优先处理三处取消后仍有真实资源在途的边界。录音必须等写入者退出，预览停止要认准原请求，配套引擎必须在通道交接失败时有人收尾。没有足以判为 P0 的现场或无条件阻断证据。

- 采用本轮总索引双 main 基线，按双方 `AGENTS.md`、源码 `CONTEXT.md` 高频不变量第 6、8 条和领域契约复核。16 未指定前置批次。对照本轮 05 的 F05-03/07/09、12 的 F12-01 至 08 和 15 的 F15-01 至 06，排除 FFmpeg 停止确认、Node 重连、错误展示及页面可见性采集。本文处理 Node 已发启动的取消及旧停止命令，不重复计算重连。窗口对象驻留成本归 18，后台耗电归 20。
- 只读 `rg --files -g '**/src/main/**/*.kt' -g '**/src/main/**/*.java'`，对每个文件全文以 PowerShell/.NET 正则计数，按首个 `/src/main` 前的物理路径分组。查看 `settings.gradle.kts:43–60` 的 projectDir 以及 `tools/webtoapp/integration.py:20–35` 的替换清单。上游、构建逻辑、独立工具均入物理分母，包含同名上游与本地版本，不推算 APK 实际编入量。排除测试、compatibility、其他源集、生成产物和未展开的 terminal gitlink。测试文件仅作契约参照。
- 以下 E/T 匹配 Kotlin `catch(变量: Exception)` / `Throwable`，允许空白、换行及 kotlin 或 java.lang 限定。J 匹配 Java 单一宽类型含可选 final。R 匹配单词 runCatching 后接可选单行类型实参及左花括号或圆括号。S 匹配单词 CoroutineScope 后接左圆括号，G 限 GlobalScope.launch/async 调用，不计 import。C 是显式 CancellationException catch，含限定名。词法检索保留注释和字符串，不展开别名、多重捕获、自定义同名包装或隐式作用域。
- 二次分层用 `suspend fun` 同文件共现、显式取消分支、调度器及 Job 参数、挂起调用邻接作候选。逐链查找真实等待点、捕获后的同步语句、下一次可取消点、父任务及交接前后清理者。全量数字只描述匹配，人工深入核对下列热点，未对每个匹配做控制流证明。未运行构建、测试、脚本或设备操作。

## 2. 现状量化画像与热点分布

K/J 文件为 Kotlin/Java 分母，其余各列均为命中文件数/出现次数，0 表示 0/0。不同列文件可重叠。

| src/main 前缀 | K/J 文件 | E | T | R | S | G | C | J 宽捕获 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android | 2433/24 | 679/2678 | 109/222 | 471/1785 | 102/114 | 0 | 364/971 | 1/1 |
| apps/antigravity-runtime | 10/0 | 3/6 | 2/5 | 8/25 | 2/2 | 0 | 1/1 | 0 |
| apps/codex-runtime | 8/0 | 1/1 | 4/7 | 5/17 | 3/3 | 0 | 0 | 0 |
| buildSrc | 22/1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| extensions/apktool/runtime_helper | 0/8 | 0 | 0 | 0 | 0 | 0 | 0 | 2/2 |
| libraries/agent-runtime-contract | 7/0 | 0 | 2/2 | 4/20 | 0 | 0 | 0 | 0 |
| libraries/dragonbones | 3/0 | 1/1 | 0 | 0 | 0 | 0 | 0 | 0 |
| libraries/fbx | 4/0 | 0 | 0 | 2/2 | 0 | 0 | 0 | 0 |
| libraries/llama | 3/0 | 0 | 0 | 1/2 | 0 | 0 | 0 | 0 |
| libraries/mmd | 4/0 | 0 | 1/1 | 0 | 0 | 0 | 0 | 0 |
| libraries/mnn | 10/0 | 1/2 | 0 | 0 | 0 | 0 | 0 | 0 |
| libraries/nightmare | 16/0 | 4/9 | 0 | 4/8 | 0 | 0 | 1/1 | 0 |
| libraries/nightmare/foxlet/foxlet | 19/0 | 1/2 | 4/5 | 0 | 1/2 | 0 | 2/3 | 0 |
| libraries/nightmare/upstream/app | 216/0 | 29/90 | 19/52 | 77/267 | 4/4 | 0 | 5/8 | 0 |
| libraries/quickjs | 4/0 | 0 | 0 | 1/2 | 0 | 0 | 0 | 0 |
| libraries/reader/app | 1961/10 | 159/331 | 52/89 | 274/764 | 27/31 | 0 | 60/110 | 1/1 |
| libraries/reader/modules/book | 0/78 | 0 | 0 | 0 | 0 | 0 | 0 | 9/11 |
| libraries/reader/modules/rhino | 35/0 | 2/2 | 0 | 0 | 0 | 0 | 1/1 | 0 |
| libraries/scene/upstream/app | 1/3 | 1/3 | 0 | 0 | 0 | 0 | 0 | 3/8 |
| libraries/shower | 10/4 | 7/54 | 1/1 | 2/7 | 3/6 | 0 | 2/17 | 0 |
| libraries/webtoapp | 32/0 | 7/12 | 4/12 | 8/28 | 4/4 | 0 | 2/3 | 0 |
| libraries/webtoapp/upstream/app | 843/0 | 339/1728 | 27/54 | 155/405 | 29/30 | 1/1 | 27/38 | 0 |
| libraries/webtoapp/upstream/shell | 5/0 | 4/19 | 0 | 1/1 | 0 | 0 | 0 | 0 |
| tools/ffmpegkit_native_build/overlay/android-8.1-lts/android/ffmpeg-kit-android-lib | 0/1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tools/shower/app | 4/23 | 0 | 0 | 0 | 0 | 0 | 0 | 13/121 |
| 合计 | 5650/152 | 1238/4938 | 225/450 | 1013/3333 | 175/196 | 1/1 | 465/1153 | 29/144 |

**捕获取样。** E+T+R 共 8,721 处。1,205 文件含 6,686 个 `suspend fun` 匹配，其中 719 文件还含 4,615 处 E/T/R，414 文件未出现字面 CancellationException。该交集既含同步解析，也漏掉只有 launch 的 UI 文件。38 文件的 392 个宽 catch 第一条语句已是 `if (e is CancellationException) throw e` 同变量模式。33 文件的 52 个 runCatching 开头紧接 withTimeout、withContext、delay 或点调用 await/join/first。两集合不作净减法，后者也可能取集合首项。

**作用域分流。** 196 处 S 中，146 文件的 155 处以 SupervisorJob 起首或在简单加法右端显式传入它。23 文件的 27 处仅传 Dispatchers 或 CoroutineDispatchers 的单项，其中 20 文件的 24 处紧跟 launch/async，另外三处为 RuntimeCheckActivity、OpenAISttProvider、DeepgramSttProvider 的字段。其余 14 处需看变量和上下文，不能全称独立根。另搜 MainScope() 得 7 处，未混入 S。

| 热点与定位 | 复核结果 |
| --- | --- |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewManager.kt:297`，`WebViewManager` | E/T/R 为 69/0/34，文件内 suspend fun 为零，不能由 103 次命中推出 103 个吞取消点。 |
| `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:240`，`HarnessViewModel` | 23/8/53，与两处 suspend fun 共存。保留上游类与执行器，未以行数判错。 |
| `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:281`，`hydrateMessages` 所在文件 | 62/1/3，117 个 suspend fun。成员读取呈现已由 12 处理。 |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:283`，`executeThreadCompaction` | S 为 6，局部作用域在同文件 421、537、640、886、968 行可见取消，1009 行的字段另见 1871 行取消。频次不能证明孤儿。 |

## 3. 制度性与根因诊断

1. 取消信号和操作结果是两件事。Job 已取消时 catch 后仍可同步写状态、关闭文件、发送停止请求，下一次可取消挂起或跨调度器的 withContext 返回仍可能抛取消。下层主动抛出的 CancellationException 也可能发生在活跃的调用者内，单看 ensureActive 会漏掉。只有本层明确拥有的超时才允许解释为业务超时。
2. 资源在交接瞬间最容易无人负责。发出停止不代表写端已退出，服务接受通道不代表外层已接到句柄。缺少取得、移交、放弃三条路径的配对检查。按 `docs/doc-src/contracts/ai_execution.md:225–231` 保留领取事务、原账本及审计分别有界收尾、原异常与未知提交状态，不可把取消改写成未提交，也不可为补偿重发。
3. 多个独立子任务放在普通 Job 下会相互影响，独立启动又会绕开父生命周期。应按一个失败是否必须使整组失效选择边界。SupervisorJob 不能处理未捕获异常，也不能消除两个并发写请求的乱序。
4. 反证包括 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardSystemOperationTools.kt:2144–2146` 的 readBluetooth 在 catch 内重抛，`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:115–134` 的 checkOne 在失败后检查父 Job 并单列校验超时。后者仍需区分嵌套取消来源。同步日志、同一次清理中的多项尽力 close 也不宜自动改写。
5. `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/RuntimeCheckActivity.kt:67–69` 的 onDestroy 已 cancel，55 行仍可能把取消画成失败，不计永久泄漏。`libraries/reader/app/src/main/java/io/legado/app/service/VideoPlayService.kt:223–224` 的 onDestroy 取消 MainScope。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:2780–2796` 的 onCleared 有意把带代际草稿、等待任务和释放租约移交到 UI 之外，改成已失效的 viewModelScope 会漏清理。未据此断定所有 IO 都能及时退出。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F16-01` | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:452–498`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:436–466` | stopRecordingInternal 吞掉等待端取消，可能与尚未退出的录音任务并发关闭流。stopRecognition 还能将取消投影为 ERROR。 | 退出确认及资源移交 | 高 | 需兼容设计 |
| `F16-02` | P1 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:148–158`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:162–189` | 启动中外部取消可跳过 pending 清理，未取得端口时又用 GlobalScope 异步发无身份停止，可能停止下一次预览。 | 取消者没有持有请求身份 | 高 | 需兼容设计 |
| `F16-03` | P1 | `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:418–462`、`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt:142–150` | 冷启动通道已获准但返回途中取消或包装失败，外层可能没有句柄执行关闭。绑定取消也可能被折叠为绑定失败。 | 跨调度器资源接管 | 高 | 需兼容设计 |
| `F16-04` | P2 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchViewModel.kt:108`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchViewModel.kt:954–964` | 搜索范围在独立 IO 协程中登记，清理 ViewModel 后旧提交仍可排到新提交之后。 | 提交前乱序 | 低 | 否 |
| `F16-05` | P2 | `libraries/reader/app/src/main/java/io/legado/app/help/DispatchersMonitor.kt:34–57` | 三个独立探针共用普通根 Job，单个未处理失败能取消同组，超时未撤销落选任务。 | 独立观察缺少隔离及回收 | 中 | 否 |
| `F16-06` | P2 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:2152–2157`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:4106–4123` | 窗口计时和插件加载脱离组合，旧任务可能在窗口或表面失效后继续持有引用和回写。 | 页面子任务未绑定宿主 | 中 | 需兼容设计 |

### F16-01 录音停止、取消和释放

`apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechServiceFactory.kt:74–88` 对 OPENAI_STT 和 DEEPGRAM_STT 分别构造上述 provider。范围限实时录音路径，未将工作台独立 transcribePcm 或所有语音服务列为受影响。

- `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:197–199` 将 recordingJob 放入 provider 自有 scope，251–252 行检查 isActive 后进入阻塞 read，294 行 VAD 又启动停止任务。Deepgram 对应 `apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:247–254` 与 278 行。二者 shutdown 分别在 387、371 行取消根，录音与停止有关联，不能按独立探针处理。
- 两处 stopRecordingInternal 均先清空 recordingJob，随后 cancel 和 join。join 在目标被取消且正常退出时可以正常返回，抛取消的关键是**等待者自身被取消**。若写端仍在 read，空 catch 后的 stop、release、close 及修整 WAV 与读写端退出失去先后保证。取消并不强制中断原生 read。
- `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:336–372` 与 `apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:320–356` 在 stopRecognition 中将等待或转写阶段的 Exception 转为 ERROR 和 false。正常删除在成功转写后，且内部已取走 outputFile，异常退出存在临时文件未回收窗口。
- 外层 `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:350–355` 有取消专用释放，381–395 行 releaseRecognition 只看是否抛出，未使用服务返回的 Boolean。下层返回 false 时，这一层的取消处理可能没有机会接到信号。此处不推断用户必然收到错误或已发音频可撤回，遵循 `docs/doc-src/contracts/speech_transcription.md:42–46`。

### F16-02 旧预览退出与新预览启动

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:2783` 调用 startServer，2859–2862 行在 onDispose 调用 stopServer。客户端 122–124 行注册独立 deferred，142 行发出启动。148 行 withTimeoutOrNull 只把本层超时转成 null。外层取消时可以跳过 150–154 行的移除与定向停止。断连和回包在该文件 78–83、253、259 行也会清理，因此是无回包且连接未断时的待处理项滞留风险，未证明无限增长。

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:59–74` 在 IO 中启动，162–168 行宽捕获可先写 Error 再返回 -1，跨调度器返回仍可能传播取消，不能推断必然启动备用预览。172–190 行 port 尚未取得时全局启动停止任务，finally 立即发布 Stopped。客户端 161–175 行已有带 REQUEST_ID 的取消方法，但 177–189 行 stopServer 消息没有该值。若旧清理晚于下一次启动，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeService.kt:354–359` 的 stopServerForRequest 仅在两个非空 ID 不等时拒绝。另查 NodeRuntime 124–137 行成功后的端口回调也调用通用停止。问题可在 Binder 全程健康时出现，与 05 的 restartEngine 旧 deferred 条件无关。

### F16-03 配套服务返回通道的取消窗口

`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:502–506` 的 bindSessionService 把 15 秒超时与外部取消一起变 null，确有 releaseSession。380–381 行可映射为 ANTIGRAVITY_BIND_FAILED。跨调度器返回时父取消仍可胜出，不能声称所有调用者都会见到错误码。

更重要的是 371 行 withContext(IO) 内，418 行 openTurn 远端已接受，439–458 行在本地构造 transport 和 LiveAntigravityChannel。若有调度切换，结果在返回原 dispatcher 前被取消丢弃，块内 catch 无法接住返回调度的取消。即使同调度器，构造中途失败时 459–462 行也只显式释放 binding 与 relay。正常句柄 67–76 行有 CAS 防重、关闭管道和终止指定通道，但适配器只在拿到句柄后才能登记 onCloseTransport。检查 `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:700` 的赋值以及 1338–1346 行的 session?.close，外层 finally 不能关闭从未收到的对象。服务端死亡通知、实现内部回收或调用恰在 IO 可缩小影响，实际占用待测。保留 `docs/doc-src/contracts/unified_accounts_and_engines.md:98–101` 的签名、代际和租约检查。

### F16-04 至 F16-06 的触发条件

- **04** SearchViewModel 有六处 persistSearchScope 调用，436–440 行 onCleared 只结束搜索和质量检查等任务。938–950 行会回读偏好。`libraries/reader/app/src/main/java/io/legado/app/data/repository/SettingsRepository.kt:112–115` 将字符串直接交给 `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:94` 的 putString，168–176 行按到达顺序登记 pending 并排队。若 A 后选 B，而两个 IO launch 先执行 B，串行落盘仍可能留下 A。独立 scope 空闲时并不证明 ViewModel 永久存活。
- **05** `libraries/reader/app/src/main/java/io/legado/app/App.kt:237` 初始化 DispatchersMonitor，仅 recordLog 开启才启动 IO、Default、Main 三个循环。普通根 Job 下 probe 或日志的非取消异常如未处理可连带取消另两组，甚至进入未捕获异常处理器。再次 init 的 cancelChildren 不能复活已失败根。select 中 onTimeout 只结束选择，排队的 launch 不会自动取消，持续阻塞时可能重复排入。无现场崩溃证据。
- **06** `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:1687` 的 WebViewScreen 在 1949 行已进入 LaunchedEffect，却在 TIMED 分支另建 MainScope，未保存 Job。非正分钟配置走 30 分钟延时，旧闭包一直引用 activity。1642 行 onDestroy 未持有此任务。另一路在创建表面后独立 IO 等 awaitLoaded，切 Main 后按捕获引用更新，缺少当前 surface 身份确认。下游可能拒绝更新，未断言一定影响新页面。

## 5. 分阶段打磨与重构方案

以下仅为后续 PR 设计。各工单独占列出的文件，所有新文件均标为拟增，测试类与相应工单一同交付。Phase 1 可独立合入，Phase 2 的三项 P1 优先排期，不依赖 Phase 1 全部验收。每项回退以整单为单位，不重放历史操作。

### Phase 1（低风险快赢）

- **16-A / F16-04** 仅改 `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchViewModel.kt`、`libraries/reader/app/src/main/java/io/legado/app/data/repository/SettingsRepository.kt`，拟增 `libraries/reader/app/src/test/java/io/legado/app/ui/book/search/SearchScopeOrderTest.kt`。在仓库提供非挂起的 `fun submitSearchScope(raw: String)`，委托现有 AppConfigStore.putString，仅同步登记不可变快照。移除该 VM 的 preferenceWriteScope，保留临时范围不持久化语义，实际磁盘写仍走 `libraries/reader/app/src/main/java/io/legado/app/help/config/SettingsWriter.kt:36–49`。收益是按意图顺序受理，页面退出不丢最后一次已受理写。若出现主线程磁盘访问或临时范围被保存，撤销该接口和接线，保留原键值。
- **16-B / F16-05** 仅改 `libraries/reader/app/src/main/java/io/legado/app/help/DispatchersMonitor.kt`，拟增 `libraries/reader/app/src/test/java/io/legado/app/help/DispatchersMonitorTest.kt`。进程 owner 保留一个可替换的监测组 Job，重新初始化先停旧组。组内 supervisorScope 管三个独立循环，每路捕获并脱敏上报自身普通失败后退出，父取消继续传播。单路仅一个在途探针，超时撤销并等待回收或跳过下一轮，不能在阻塞队列堆积。停用记录时整组取消。若新组无法停止或仍有排队增长，回退该组实现，保持现有开关和采样周期。

### Phase 2（核心治本）

- **16-C / F16-01** 仅改 `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt`，拟增 `apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordingShutdown.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/speech/RecordingShutdownTest.kt`。在 provider 内共用按录音代际关闭的 `suspend fun finishCapture(generation: Long, discard: Boolean): File?`。只允许一条收尾路径取得该代句柄，先请求停止采集并唤醒 read，再等待写端退出，最后才 close/release。取消、VAD、手动停止和 shutdown 汇合同一完成信号，避免自等待。仅必要的退出协调采用有界 NonCancellable，超时明确保留原代清理责任、禁止复用未退出资源，不能当作已停。转写仍可取消，临时文件在所有权转移前后各自 finally 按身份清理。取消完成清理后重抛，普通失败沿原接口，仅活动代可发布。若出现丢失已确认正文、重复释放或新旧任务共写，整单回退并保留测试证据，不重传音频。
- **16-D / F16-03** 仅改 `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt`、`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt`，拟增 `apps/android/src/test/java/com/kiyori/platform/engines/antigravity/AntigravityChannelHandoffTest.kt`。bindSessionService 用本地 withTimeoutOrNull 和未移交即解绑的 finally，保留显式拒绝码。冷启动由调度切换外层持有一次性待交接槽，IO 内从获准起登记 channelId、hostEpoch 和部分资源，成功交给适配器后清槽。适配器同步构造 wire 与 LiveAcpSession 也须有失败关闭路径。只对本次已接收的通道通过现有 stopTurn/closeTurn 收尾，未确认接受时不创建第二轮。暖连接沿原锁、身份比对和 idle 过期规则，旧 finally 不触碰新连接。若误关暖连接或重复终止，整体回退，不改 AIDL。
- **16-E / F16-02、06** WebToApp 适配层单一 PR。唯一修改 `tools/webtoapp/integration.py`、`tools/webtoapp/test_integration.py`，拟增 `libraries/webtoapp/src/main/java/com/webtoapp/embedded/PreviewCancellation.kt`、`libraries/webtoapp/src/test/java/com/webtoapp/embedded/PreviewCancellationTest.kt`。因 05-G 也计划修改 integration.py，须由同一维护者顺序合并 05-G 后再接本单，或合并到同一文件所有者下执行，禁止并发写。按 `tools/webtoapp/integration.py:104` 与 `tools/webtoapp/integration.py:128` 的 replace_once、adapt_source 约束对 F16-02/06 所列上游输入定点适配，锚点漂移即失败。上游原件、生成文件均不直接编辑。
  - 由 NodeRuntime 持本次启动身份，客户端发包前关联 requestId，待处理表在 finally 按键与 deferred 身份移除。区分尚未发送、在途、已接受和已移交。仅在有本次请求时由原 owner 定向终止，端口回调亦绑定相同身份。取消不得进入 V8 重启、错误或预览替代分支。复用 MSG_STOP_SERVER 与 REQUEST_ID，旧取消不清新代 lastServerUrl。停止命令发出与实际停止确认分开，若无法确认保持未知，不重启。退出清理交给已有运行时所有者跟踪，不能委托已离开的页面重启任务。
  - WebViewScreen 中将亮屏延时置于以窗口、项目和模式为键的 LaunchedEffect，处置时仅释放本代持有的标志。插件载入跟随 surface 创建与释放，切主线程时核对当前表面实例、代际和任务活性。收益为停止旧任务且不影响新预览。若来源校验、模板独立性或新会话存活失败，回退本单适配和辅助类，保留 05-G 的已验收变化。

### Phase 3（长尾清债）

**16-F / 全部发现** 仅拟增 `ci/script/check_coroutine_ownership.py`、`ci/test/test_coroutine_ownership.py`。按第 7 节做只读增量检查，先以变更文件试运行，稳定后由既有 CI 所有者单独排接线。优先复核 414 个同文件候选中的真实挂起和剩余 MainScope、变量上下文。回退只撤本检查门禁并保留失败样本，不批量改写存量源码。

## 6. 兼容性、风险与红线核对表

| 边界 | 白名单与验收限制 |
| --- | --- |
| 产品、平台 | 原生 Kotlin/Compose、现有 Android Rust/JNI、自有 APK 0.1.0 / 1 均保持。不增加功能、静默回退或版本变更。 |
| 唯一事实 | 录音服务、WebToApp 运行时、配套服务租约、阅读 AppConfigStore 仍各自持有事实。Job 及交接槽仅控制寿命，不建第二份业务状态。 |
| 身份、兼容层 | 保留 `com.kiyori`、`com.ai.assistance.operit`、`com.ai.assistance.operit.terminal`、`apps/android/src/compatibility/`、AIDL/JNI 和 native 协议、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`。 |
| 持久化 | 不变更 Room、ObjectBox 版本和 UID 备份、偏好键、备份格式。撤回代码不删除历史数据、恢复资料或已提交操作。 |
| 进程、来源 | :reader 不依赖 :app，:nightmare 的 MainActivity、HarnessViewModel、执行器与命名空间原样保留。:webtoapp:shell 不引入宿主。遵守 `docs/doc-src/contracts/webtoapp_packaging.md:5–9`，不绕过 upstream.json、source-patches.json 或来源哈希校验。terminal 只审父仓边界。 |
| 输入、文档 | 保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、AAR、local.properties 和 work 历史证据。新克隆缺失输入不判产品故障。根双语 README 不改，若另立改动须五项说明与双语核对。历史 TODO、许可证语义不改。 |

## 7. 防退化制度与自动化守卫设计

1. 静态规则按文件、符号、调用种类和所属 owner 定位增量，剔除字符串、注释、生成副本和测试夹具。新增 GlobalScope 直接报错。新建 CoroutineScope、MainScope、外部传入 Job 或脱离原 Job 的 launch 必须关联父 Job 或清理入口。只识别可证明的创建和释放，跨文件委托列为待审，不能靠同文件出现 cancel 或 SupervisorJob 放行。
2. 给 suspend、launch、async、inline runCatching 内的挂起调用标记候选。优先检查 await/join/withContext/可取消桥后接捕获、getOrNull、getOrDefault、fold、返回 false 与状态写入。认可先行 catch 重抛、同变量分支重抛及本层超时。ensureActive 只作为父取消保护证据。自定义 Result、局部非挂起解析、已提交收尾及跨函数控制流留人工复核，禁止批量插入 throw。
3. JVM 夹具以可控 deferred 和测试调度器分别卡住受理前、受理后、返回调度、清理中四个窗口。核对一次关闭、零重复提交、只写当前代、父取消可达。双任务测试同时覆盖独立失败隔离与同一事务整组失败，避免把所有 coroutineScope 改为 supervisorScope。超时只证明未等到结果。
4. 例外登记应附具体符号、进程或任务所有者、最长寿命或终止条件、清理者和对应测试。不得豁免整个 upstream 或按文件命名批量放行。记录匿名计数，禁止写入音频、工作区路径、认证信息或消息正文。

## 8. 后续实测与 `verification_pending` 清单

下列命令供具备工具链、依赖及必要设备的后续开发环境串行使用。新增类和规则须先实施，再核对过滤器确有测试执行。静态完成不代表运行验收。

| 验证单元 | 状态 | 建议命令与条件 | 验收判据 |
| --- | --- | --- | --- |
| V16-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*RecordingShutdownTest" --tests "*SpeechInteractionManagerTest"`，阻塞读、VAD、手动停止、取消上传交错 | F16-01 每代只关闭一次，写端退出前不关闭流，取消不置 ERROR、不发新音频，超时仍有清理者。 |
| V16-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*AntigravityChannelHandoffTest" --tests "*AntigravityBindingTest"`，同调度器及跨调度器分别取消 | F16-03 本地超时与父取消分开，获准后未交接的通道、描述符、绑定和 relay 均有一次清理，已移交或新代连接不被误关。 |
| V16-03 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*SearchScopeOrderTest" --tests "*DispatchersMonitorTest"`，按 `libraries/reader/app/build.gradle.kts:145–147` 的显式过滤路径核对两类均被选中 | F16-04 快速 A→B、退出再建后最终 B，临时范围不落盘。F16-05 单探针失败其他两路继续，父取消全部退出，连续超时每路至多一个在途。 |
| V16-04 | verification_pending | `.venv/Scripts/python.exe -B -m unittest tools.webtoapp.test_integration`，随后 `./gradlew.bat :webtoapp:testDebugUnitTest --tests "*PreviewCancellationTest"` | F16-02/06 来源和替换次数正确。取消、无回包、旧停止晚于新启动均不残留 pending，不误停新代。窗口退出后无迟到清标志或旧表面投递。 |
| V16-05 | verification_pending | `.venv/Scripts/python.exe -B -m unittest ci.test.test_coroutine_ownership`，加入同步解析、同变量重抛、嵌套超时、已提交收尾和变量 Job 夹具 | 16-F 能区分确定违规、需复核及受保护路径。被取消的普通返回、缺失清理及 GlobalScope 样例被定位，兼容层不被改写。 |
| V16-06 | verification_pending | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain` 后在授权设备使用受控录音和同签名配套服务，`adb shell dumpsys audio`、`adb shell dumpsys activity services com.kiyori` | F16-01/03 在读阻塞、转写中断和冷启动取消下，录音资源最终释放，无残留租约，新轮可独立工作。结合测试版脱敏计数核验，单看 dumpsys 不判通过。 |
| V16-07 | verification_pending | 设备交错打开两个受控工坊预览、重复 Back 与配置重建，执行 `adb shell input keyevent KEYCODE_BACK`、`adb shell dumpsys activity activities` | F16-02/06 旧代延时、迟到回包、无端口关闭不影响当前预览，窗口释放后关联任务归零。单独验证原壳模板不依赖宿主。 |

### 可核验源码摘录

#### F16-01 · OpenAISttProvider.stopRecordingInternal

`apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:457-461`

```kotlin
                job.cancel()
                job.join()
            }
        } catch (_: Exception) {
        }
```

等待者自身取消时，join 的取消异常也会落入空捕获。验收要让写端阻塞在读取中，确认后续关闭发生在写端退出之后。

#### F16-01 · DeepgramSttProvider.stopRecordingInternal

`apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:441-445`

```kotlin
                job.cancel()
                job.join()
            }
        } catch (_: Exception) {
        }
```

第二个实时录音实现也吞掉等待异常。仅取消目标 Job 时 join 可正常返回，须另测停止方被取消。

#### F16-02 · NodeServiceClient.pendingStartRequests

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:148-151`

```kotlin
        val result = withTimeoutOrNull(NodeServiceProtocol.START_REPLY_TIMEOUT_MS) { deferred.await() }
        if (result == null) {
            pendingStartRequests.remove(requestId)
            cancelStartRequest(requestId)
```

本层超时走按请求取消，外部取消可直接从 await 抛出。用连接仍在且无回包的样本核对待处理项清理，上游仅为定位依据。

#### F16-02 · NodeRuntime.stopServer

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:177-181`

```kotlin
            } else {
                @OptIn(kotlinx.coroutines.DelicateCoroutinesApi::class)
                GlobalScope.launch(Dispatchers.IO) {
                    NodeServiceClient.stopServer(context)
                }
```

未取得端口的分支另起全局停止，调用处只传 context。延迟旧停止并切换预览，验收下一代保持运行，按 R48-04 保护上游及来源锁。

#### F16-03 · AntigravityRuntimeConnector.openTurnSession

`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:459-462`

```kotlin
        } catch (e: Throwable) {
            binding.releaseSession()
            relay.close()
            kotlin.Result.failure(e)
```

构造期间抛错时此处显式回收 binding 与 relay，未列出已接受的 channel。另测调度返回途中取消，不能假定该 catch 覆盖返回交接。

#### F16-03 · AntigravityEngineAdapter 的 openTurnSession 调用

`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt:142-147`

```kotlin
        val channel = warm?.channel ?: accountOwner.connector.openTurnSession(
            bindingScopeKey = plan.bindingId.value,
            expectedRegistrationId = funding.registration.value,
            expectedGrantEpoch = funding.grantEpoch,
            policyRevision = plan.policyRevision,
        ).getOrThrow()
```

只有冷启动路径等待新句柄。应在返回前取消与返回后包装失败两点分别核对本轮通道恰好关闭一次，暖通道不受影响。

#### F16-04 · SearchViewModel.preferenceWriteScope

`libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchViewModel.kt:106-108`

```kotlin
    private val searchScope = SearchScope("")
    private val searchScopeReady = CompletableDeferred<Unit>()
    private val preferenceWriteScope = CoroutineScope(Dispatchers.IO + SupervisorJob())
```

独立 SupervisorJob 不随搜索任务自动取消。此处证明作用域来源，不能单凭字段判断对象泄漏。

#### F16-04 · SearchViewModel.persistSearchScope

`libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchViewModel.kt:957-962`

```kotlin
        val scopeRaw = persistedSearchScopeRaw
        preferenceWriteScope.launch {
            localPreferencesRepository.updatePreference(
                LocalPreferencesKeys.SEARCH_SCOPE,
                scopeRaw
            )
```

快照在启动前取得，登记却在独立任务内。先选甲后选乙，再使乙先登记，最终持久值应仍为乙。

#### F16-05 · DispatchersMonitor.scope

`libraries/reader/app/src/main/java/io/legado/app/help/DispatchersMonitor.kt:34-37`

```kotlin
    private val scope = CoroutineScope(dispatcher)

    fun init() {
        scope.coroutineContext.cancelChildren()
```

监测根按 dispatcher 建立，再初始化时只取消子任务。应分别核对普通失败后的同伴存活与重启时根任务可用。

#### F16-05 · DispatchersMonitor.monitor

`libraries/reader/app/src/main/java/io/legado/app/help/DispatchersMonitor.kt:50-55`

```kotlin
                launch {
                    withContext(dispatcher) {
                        delay(3000)
                    }
                }.onJoin {}
                onTimeout(5000) {
```

选择超时结束本次等待，未自动取消 onJoin 对应的探针。连续阻塞时应检查每路在途任务数，不能只统计日志次数。

#### F16-06 · WebViewScreen 的 MainScope

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:2154-2157`

```kotlin
                        kotlinx.coroutines.MainScope().launch {
                            kotlinx.coroutines.delay(timeoutMs)
                            activity.window.clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                        }
```

延时持有窗口引用，任务脱离原组合。切换亮屏模式后旧计时不得清除新代标志，仅用上游原文核对宿主行为。

#### F16-06 · WebViewScreen 的 updatePluginPayloads

`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:4115-4120`

```kotlin
                                        val payloads = store.resolveForInjection(ids)
                                        kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.Main) {
                                            if (previewWebView != null) {
                                                webViewManager.updatePluginPayloads(previewWebView, payloads)
                                            } else {
                                                previewGecko?.setPluginPayloads(payloads, enabled = true)
```

切回主线程后按捕获的表面分支更新。应在载入期间替换表面，再核对旧任务未写回，不能据此认定下游必然接受更新。
