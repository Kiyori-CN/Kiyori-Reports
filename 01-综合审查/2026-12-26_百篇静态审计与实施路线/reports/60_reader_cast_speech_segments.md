---
id: "60"
wave: 11
title: "多角色朗读、分段音轨与试听缓存"
category: "阅读器内容与会话一致性"
scope: ["libraries/reader/app/src/main/java/io/legado/app/", "libraries/reader/app/src/test/", "libraries/reader/app/src/androidTest/", "libraries/reader/app/build.gradle.kts", "apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/SpeechServiceProfilesPreferences.kt", "docs/doc-src/contracts/legado_md3_reading.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 8
  p2: 3
verification_pending_items: 12
---

# 60 多角色朗读、分段音轨与试听缓存

优先把“这句由谁读、读到原文哪里、已有文件能否直接播”作为同一条播放计划的验收条件。当前可以从代码推得两个反例。把句中两字换成音效后，剩余语音的第三字可能被标成删掉的第一字。某章最后一句合成失败后，目录仍能亮起该章下载图标。两者都能在不连接任何真实语音服务的条件下设计回归。

[范围](#scope) · [链路](#chain) · [诊断](#cause) · [发现](#facts) · [施工](#plan) · [红线](#limits) · [守卫](#guards) · [待验](#verify) · [源码](#evidence)

<a id="scope"></a>

## 1. 审计目标、范围、前置基线与扫描方法

在两库 main 上按上述 HEAD 核查。产品工作树初查干净，报告库已有本轮未跟踪交接目录。只读两库 AGENTS、CONTEXT、报告入口、[总索引](../00_MASTER_INDEX.md)、[46](46_synthesis_dedup_and_conflict_resolution.md)、[48](48_synthesis_redlines_and_compatibility_audit.md) 与 [50](50_synthesis_execution_work_orders.md)。本轮只做静态文本审计，未执行构建、测试、设备操作、项目脚本或联网，未生成、提取或试听任何音频。等级表示静态影响，命中数不代表实际失败率。

- 以产品根 `git ls-files libraries/reader/app/src/main/java/io/legado/app/ libraries/reader/app/src/test/java/io/legado/app/` 限定跟踪文件，路径匹配 `/readaloud/.+\.kt$`，按精确目录分组。生产 119 个、JVM 测试 47 个，均纳入文件索引。再用 `rg -n` 追踪 `buildSpeechPlan`、`speechText`、`playbackCursor`、`sourceKeyForCue`、`ReadAloudAudioStore`、`VoiceAudition` 与音轨回调，人工核对下表列出的执行分支。目录外服务、模型、用例、DAO、桥及测试另查，不混入 119/47。未逐行穷举所有提供方、导入导出 UI、设备编解码或音质。
- `CONTEXT.md:69,136-149` 与 `docs/doc-src/contracts/legado_md3_reading.md:14-21,56-64,160-175` 划分职责。书籍、分配和播放队列归阅读进程，宿主拥有语音服务配置。阅读里的声音池、某角色的 voiceId、宿主 profileId、安卓系统引擎名是不同身份。阅读有声书 AudioPlayService、系统中转和聊天播报各有消费者，不据名字合并。
- 对照 `10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:61-81,105-108` 和 `work/20261226-blueprint-a-subprocesses/blueprint.md:79-85,109-110`。首读、服务构造与外观门控归 A/RA1，沿用 W055 的启动次序。检索 2026-12-26 三批 Wave 0、A–E 和现有本地专题的同名类与路径，未将 TalkBack 朗读、配色和进程成本当作语音结果。仅 A 作为直接关联批次。
- 旧主单继续持有 F13-02/G098、F17-03/G127 的焦点、锁与引擎切换（W049），F17-04/G128 的导入及 HTTP 朗读服务文件（W055），F13-03/G099、F20-01/G152 的宿主队列与前台中转（W050），F18-02/G136 的头像（W058），F24-04/G188 的 ACache（W031）。F03-07/G025 的 Provider 首次初始化和 F02-06/G015 的夹具隔离作为前提。第 24 篇枚举的下载区写点在此核对实际可播性。第 51 篇分页、55 正文缓存及 56 远端进度各自保留，未重计。

<a id="chain"></a>

## 2. 现状量化画像与热点分布

| 精确目录后缀（生产 / JVM 文件数） | 代表入口与已有保护 | 审计深度 |
| --- | --- | --- |
| help/readaloud/cast 25 / 14，segment 3 / 3，resolve 1 / 1 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/segment/RuleBasedSpeechSegmenter.kt:185-218` 保留段内起止与章节起点，仅连并相邻同角色、来源、情绪的片段 | 追到规则、覆盖、命中删除和按角色补音色。AI 内容质量不评 |
| help/readaloud/playback 20 / 9，effect 2 / 0，speech 2 / 1 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/HttpTtsAudioSynthesizer.kt:150-159` 区分音色、情绪、源速和修订，保留旧默认离线键 | 四引擎分派、两类播放缓存与下载区、两条附属轨。未把未命名测试推作零覆盖 |
| domain/model/readaloud 14 / 6，feature/reader/core/readaloud 2 / 2 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt:27-34,64-86,97-111,122-142` 对正文区间校验、排序、防重叠，标题零跨度并取旁白 | 核正向定位、反向 seek、空队列和标题偏移 |
| service/readaloud 2 / 4，feature/readaloud 3 / 0，ui/book/readaloud 45 / 7 | `libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt:84-104,182-209` 换书章升代，准备返回检查代际，界面活跃且同书时让出落库 | 核会话、改配置、试听。悬窗和电池设置只作入口索引 |
| 目录外，另计 | `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:449-504,539-598` 与 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:414-483,633-744,885-1042,1331-1389` | 同一章节比较实时、段间续播、预下载及手动下载，另查系统直读和宿主 Profile |

**分析到选角。** `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/PrepareChapterSpeechPlanUseCase.kt:34-78` 决定解析版本，做本地解析、可选细化后交计划。 `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/AnalyzeChapterSpeechUseCase.kt:26-51` 以书、章、内容摘要及解析版本命中 Success/Partial，否则重新分段。 `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/BuildSpeechPlanUseCase.kt:52-147` 将首选、备选和人物表现交给覆盖层。 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastSpeechOverlay.kt:52-87,107-157,177-216` 读角色标记、段级效果和正则，规则音色优先。 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastVoicePicker.kt:17-35` 已选且存在则保持，缺项才按池内使用次数补选并同步绑定。另一路 `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastRuleStore.kt:247-277,303-305` 固定项取其 ID，未指定项可随机取启用成员。两次独立准备可能选不同成员，比较下载与播放先固定成员，不能强行让不同音色共键。

**路由和落盘。** `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/SpeechVoiceRouter.kt:17-50` 先过滤禁用、不可用、排除和执行器不支持项，再按顺序取可执行项或既有默认。 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:906-1008,1056-1117,1212-1278,1639-1719` 先裁减当前句、去标记，再按系统、统一语音、云、HTTP 合成。系统键含音色修订，云键含情绪、人物版本与角色类型，HTTP 非默认键含源属性。文件缓存与按书永久下载同名，流式另走 SimpleCache。音高、变速和会话级效果在播放端另施加。失败占位不等于有效离线合成。

**进度与播放状态。** `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloudSessionStore.kt:10-44` 只发布进程内状态、播放摘要、计时和跟随。 `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:792-811,865-890,1146-1161` 用位置投影摘要、同步 BGM、更新书会话。 `libraries/reader/app/src/main/java/io/legado/app/service/TTSReadAloudService.kt:403-415,791-816,913-918,968-988` 保存还原表，以话语身份和会话拒绝旧回调、去重推进。文件播放则用媒体位置估算，不能把直读保护外推给文件或附属轨。

<a id="cause"></a>

## 3. 制度性与根因诊断

1. **后端选择早于实际计划。** 多角色开关、正则生效、流式选项和本句能执行的引擎分别判断。队列空只表示走普通段落，仍有默认引擎。显示层的 `cue.voice` 又先于实际路由，可能留下计划名。应以本代最终路由统一决定播放方式和显示来源。
2. **三套位置混用。** 原文 UTF-16 位置、删除标记或音效词后的可读字符、媒体时间各有单位。当前队列按连续文字计算结束，重排取进入句子时的游标，文件进度从媒体时间启动后按墙钟递增。已有代理对边界、准备代际和页起点保护仍应保留，另需同一份可逆位置映射。
3. **文件、清单与消费者的成功条件不同。** 键值可能漏掉有效配置，持久下载和流缓存的命中域不同，句级失败被过滤后仍可提交章记录。为每个结果明确输入、完成条件和使用者，避免拿非零长度或有行当作完整证明。
4. **资源生命周期未随语义变化。** 切换播放项会取消部分任务，音效 Handler 和试听组合仍可持有旧参数。BGM 还把用户暂停与场景停播分别处理。应以已有所有者的实际播放代、当前项和试听请求作为核验条件，不能靠缩短延迟或额外播放器解决。

<a id="facts"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F60-01` | P1 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:67-108,134-160` getReadAloudClass、findCoordinatorHttpSeed，`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:606-639` buildSpeechPlan，`libraries/reader/app/src/main/java/io/legado/app/service/TTSReadAloudService.kt:462-477` systemVoiceForCue，`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:438-439,1609-1619,1716-1719,1743-1759,1787-1798` | 系统默认、关闭多角色，独立正则指定非系统音色，计划可选到但直读会过滤。另在统一语音默认、无计划、开流式时可能把占位源作为 HTTP 查询而失败 | 后端探测只看绑定或已有 cue，未覆盖正则和无 cue 默认。路由器只在可用后端集合内保护 | 高 | W049、W055 合并，禁止静默换源 |
| `F60-02` | P1 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastSplitter.kt:78-95,100-122` split，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastSpeechOverlay.kt:125-130` speechFor，`libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt:122-139` from，`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:1997-2022` resolveReadAloudMediaSeek | 一句中部音效代替文字，尾部高亮、跳转和进度提前，甚至选中下一句 | 删除命中后两段拼为一条，仅保留首点与缩短长度，连续区间校验无法还原中间缺口 | 高 | 不改正文、数据库和单句请求数 |
| `F60-03` | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudCastDelegate.kt:580-594` refreshAloudCast，`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:452-458,585-597,874-887,968-1012,1119-1125,1402-1419` castAnchorPosition | 听到长句中间再改角色，旧句被停止后可能从句首或上次跳转点重读，手动脱离跟随也被恢复 | nearest 匹配有保护，但句内偏移取入口游标，实时更新只写 currentProgress。内部重排复用新会话入口 | 中 | 保留暂停、跟随和手动定位契约 |
| `F60-04` | P1 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:222-234,1978-2016,2025-2039` upPlayPos，`libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt:193-222` updateProgress | 文件语音变速、缓冲时，文字与 BGM 场景可提前或滞后，后台窄写可能保存偏移值 | 起点读播放器，循环用原时长等分 delay，变速只更新播放参数，缓冲分支未暂停该循环。正常跳转取消任务能防跨队列，不能校正本句 | 中 | W055 持文件，56 持远端 |
| `F60-05` | P1 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:137-152,360-361,1597-1605,1676-1692,1829-1834` sourceKeyForCue，`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:184-198` synthesizeToAudioFile | 宿主同 ID 同名改语速、音调或清洗规则后，同句可继续命中旧音频。相反仅改播放倍速再建服务却可失去离线命中 | 统一语音键只用引擎 ID 与显示名，总键混入服务初始全局语速。音色修订保护仅部分引擎具备 | 高 | 兼容设计，保持旧离线数据与桥协议 |
| `F60-06` | P1 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:345-351,438-439,461-480,1331-1364,1493-1538,1829-1832` createDataSourceFactory，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:88-93` downloadedFile | 纯 HTTP 开流式，已下载完整章节，流缓存冷时仍可能访问合成源，离线无法直接使用已有文件 | 文件分支先取下载，流式和段间流式复播直接装流源。同名请求键不会让 SimpleCache 自动读取按书目录 | 中 | 不能丢离线能力或改变代理 |
| `F60-07` | P1 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:670-723` downloadChapterAudio，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:124-142` record、delete，`libraries/reader/app/src/main/java/io/legado/app/data/dao/ReadAloudAudioDownloadDao.kt:22-37`，`libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/TocViewModel.kt:501-550` | 单句超时或全失败仍可能亮章标。重下失败可覆盖旧清单。同书同标题同句复用文件，删任一章可破坏另一章 | 过滤 null 后无条件 upsert，目录只看行，删除只看本行。失败计数与进度原子更新不验证剩余引用 | 高 | 保留旧表、原路径，禁按章盲删 |
| `F60-08` | P1 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:756-786,871-883,1219-1229,1839-1879,1882-1898` withSpeakFileLock、commitSpeakPart，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:89-111` saveFrom | 三路同键在首个任务失败或取消时可并写同一 part，系统下载也可绕开锁。复制中断留下正式名非空片段，再次被当成有效下载 | 锁释放方无条件摘表，未计等待者。缓存改名失败和永久下载均可直接复制到可读路径，长度检查不足 | 高 | W055 合并，保全在用音频 |
| `F60-09` | P2 | `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:728-730,750-751,774-788,865-870`，`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1952-1975` resumeReadAloud，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudBgmPlayer.kt:114-124,150-168,207-230,251-258,279-285` | 保留媒体项暂停后继续，正文能播而配乐仍暂停。淡出途中切到无场景时，待接手的曲目还可能起播 | 普通恢复不走 play 的 BGM resume。同场景只调音量，空场景 stop 在 player 为空时早退，未取消准备中的切换 | 中 | 不动焦点和后台策略 |
| `F60-10` | P2 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:189-218,279-285,515-524,2084-2100` scheduleCueSounds，`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:831-858` takeCueSounds，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudEffectPlayer.kt:35-54,67-83` | 前一项音效已排到下一帧，跳转后可能用新媒体时长触发旧音效。返回同一对象可能反而被去重 | 变声预排有代际，音效 Handler、媒体消息与 prepareAsync 只有路径或释放状态，未随访问作废 | 中 | 保留音效串及单次语义 |
| `F60-11` | P2 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoiceAudition.kt:28-44,60-65` synthesize，`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/VoiceAuditionButton.kt:90-129,135-169` rememberVoiceAuditionController，`libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectScreen.kt:330-335` | 变声草稿或角色选择在合成中变化，迟到结果仍能按旧参数播放。不同按钮试听同一音色可写同一文件 | busy、播放器与释放仅约束单组合实例，输出仅按音色 id 的 hashCode 命名，未检查新参数或读者 | 中 | 维持试听不打断正文，不建全局语音配置 |

### 4.1 可复核的分支与反例

- **F60-01、05、06。** 关闭多角色且没有正则时，计划为空是正常分支。统一语音明确选择时生成 Long.MIN_VALUE 的协调占位源，文件路径无 cue 时识别统一语音，流路径却构造 HTTP 默认音色并查真实表。开关默认关闭，见 `libraries/reader/app/src/main/java/io/legado/app/domain/model/settings/ReadAloudSettings.kt:72`，用户可在 `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/player/ReadAloudPlayerViewModel.kt:160` 修改。纯 HTTP 有真实源时另测 F60-06，必须固定音色、情绪、标题、原句和起点，排除半句重新合成导致的合理未命中。
- **F60-05 的两端。** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/SpeechServiceProfilesPreferences.kt:236-254` 可更新原配置。 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsBridgeProvider.kt:69-91,118-151` 列摘要时包含可变字段，按 profileHint 委托合成。 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderTtsBridge.kt:54-84,108-147` 列表和文件合成独立，现有摘要未证明涵盖清洗规则等全部修订。仅把显示名换成音色 ID 仍不够。HTTP 默认音色保留旧键有明确测试，不能一刀切换键。
- **F60-02、03、04。** `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/RegexCastSplitterTest.kt:53-62` 要求“前面爆炸后面”变为一个“前面后面”。章起点为 0 时，“后”的发声下标是 2，原文下标是 4，当前 cue 却结束于 4。另用无标记、无音效、全章唯一长句隔离 F60-03，入口偏移 0，位置已到 20，重排仍从 0 截取。F60-04 用恒速假时钟，无缓冲时 10 秒原时长的 100 字句在 2 倍速经过 2 秒后，媒体约在第 40 字，原循环约在第 20 字。这里是可控模型中的推算，真实字时长并不均匀。
- **F60-07、08。** `libraries/reader/app/src/main/java/io/legado/app/data/entities/ReadAloudAudioDownload.kt:13-29` 保存逗号清单，空列表的句数为零。删除入口见 `libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/TocViewModel.kt:915-916`。同书两章同标题重复句可自然同名，不需假设摘要碰撞。锁反例取 A 已持锁、B 已等待、A 失败退出并移除映射、C 新建锁，B 与 C 均未见成品。正常 A 成功后 B 会再查命中，故不能断言每次重复合成。流复制每块检查取消、提交前检查活性，保护不覆盖直接复制到正式路径。 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:553-562,597-609` 也已用任务身份防大部分过期收尾，不能替代句级提交检查。
- **F60-09 至 11。** `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudBgmPlayer.kt:78-137,194-203` 会取消上次查询、处理音量、释放作用域。暂停恢复反例须保留原播放项且未翻页，空列表调用 playNextParagraph 会重新走 super.play。变声预排在 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:297-329` 校验 pitchGeneration，独立音效消息没有同等检查。试听端 `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/casting/CastRoleEditing.kt:239-262,342-351` 可切换绑定，`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/VoiceAuditionButton.kt:187-200,255-267` 两个入口共用实现，实际状态按组合实例创建。试听本来允许与正文并行，独立目录不命中正文缓存。风险限于试听之间以及同一按钮参数变化，不主张强制暂停正文。

<a id="plan"></a>

## 5. 分阶段打磨与重构方案

先提交可执行反例，再按以下互斥写集实施。表中每行第一项为唯一持有人。已有 W 的文件只由该 W 合并，跨卡传递输入与验收条件。没有授权的兼容设计保留待验，禁止靠删旧数据取得绿灯。

### 5.1 第一阶段，固定播放计划和坐标

| 持有人与追踪 | 独占写集 | 实施及回滚 |
| --- | --- | --- |
| 60-A 播放计划，F60-01、02，V60-01、02 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastSplitter.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastSpeechOverlay.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudSpeechModels.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt`、`libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/SpeechVoiceRouter.kt` | 在临时 Part→SpeechPlanItem→cue 上传保留区间和尾哨兵，合成位置映回原文，删区内 seek 前推到下一可读字符，尾端按既有章尾规则。用语义端点检查非重叠，保留标题零跨度。按一次解析的可执行候选返回实际路由，普通段也传默认引擎。撤消费者后撤运行时字段，持久模型不变 |
| W049 选型，F60-01、03，V60-01、03 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudDelegate.kt` | 在 F17-03 的后台准备中判定有效规则与所需引擎。无明确命中保留既有默认，独立规则走能执行该项的服务。避免再次随机选池。旧实例仍由原类停止，确认后才交接。无法执行明确报告，撤换类接线前排空旧请求 |
| 60-B 朗读服务，F60-01 至 04、09、10，V60-01 至 04、09、10 | `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt`、`libraries/reader/app/src/main/java/io/legado/app/service/TTSReadAloudService.kt` | 准备返回在一处核书、章、generation 后安装队列。以已消费语义位置计算句内偏移，组合标记和音效映射，手动起播才恢复跟随。区分当前句结束、主动跳转和暂停重排，新角色在句界采用，不按旧下标索引新队列。摘要投影实际声线。第三阶段统一发送暂停、恢复、作废到两条附属轨。错页或重复推进时冻结旧回调，成组撤回计划消费者 |
| 60-C 朗读进度接点，承接 F56-02、06，V60-12 | `libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt` | 按 [56 的交接](56_reader_webdav_progress.md) 在 uploadProgress 冻结原书、章节、位置、时间和会话代，交 56-A/B 的可写判定。只有原请求被确认且同一书籍代仍有效，才委托 56-D/W025 接收窄回执。读失败保持未确认。保留 193-223 的活跃页让写和本地窄写，回滚先停止在途回执，不反写远端 |

### 5.2 第二阶段，保证离线文件能被相同输入消费

| 持有人与追踪 | 独占写集 | 实施及回滚 |
| --- | --- | --- |
| W055 HTTP 服务，F60-01、02、04 至 10，V60-01、02、04 至 10 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt` | 在 RA1 后分步合入。① 同一不可变句输入供实时、间隔恢复、预合成和下载，先验本书精确下载命中，再决定是否用流源；空队列按实际默认路由。② 用播放器有效位置按已裁尾段映回原文，缓冲冻结，换项取消旧采样。③ 锁登记含持有者与等待者，最后一人退出才移除，系统下载走同一路，独立临时文件仅经同卷完整提交可读。④ 每次切项作废 Handler、消息和旧预备音效。先断新发布、等任务退出，再逆序撤各步，保留已确认成品 |
| 60-D 下载区，F60-07、08，V60-07、08 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt` | 由 store 在同书串行区接收预期句及每句结果。全套有效才替换清单，失败不覆盖上次完整版本。按旧行与其他行的引用差集回收，重名只删最后引用且无租约的文件，删除失败保留待核记录。暂存验证长度和成功关闭后再发布，旧行仅能验证现有文件，不能反推缺失句总数。回滚停写、留原表和原文件，不以清库恢复 |
| 60-E 阅读桥消费，F60-05，V60-05 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderTtsBridge.kt` | 仅经现有接口投影已公开的非敏感合成字段，交 W055 比较有效参数。由宿主原 owner 确认能否提供覆盖全配置的兼容修订，缺证不宣称完整失效。保留旧键及可核对旧下载，无资格自动匹配的历史项保留并明确状态，不能静默联网重做或把旧音当新配置。回滚先撤新读端，不改桥方法或历史文件名 |

**F60-05 放行条件。** 同一服务内只改变全局播放倍率，合成身份应保持；重建服务也须复用。源级合成倍率、声线和影响输出的清洗配置变化应区分。旧文件无修订证据时不能由文件名推断其配置，须由既有持有人先交兼容读写与回退样本。若摘要不足，保持此项待验，本单不改 Provider 或受保护偏好实现。

### 5.3 第三阶段，核对配乐、音效和试听交替

| 持有人与追踪 | 独占写集 | 实施及回滚 |
| --- | --- | --- |
| 60-F 附属轨，F60-09、10，V60-09、10 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudBgmPlayer.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudEffectPlayer.kt` | BGM 以正文已播放、配置允许、非标题和当前场景共同决定是否起播。无场景先作废切换，再处理空 player，淡出旧资源由原任务 finally 释放。音效按访问代和项校验 ready、异步完成和起播，重复事件一次，跳转后的新访问单独判定。撤销前取消任务并释放各自实例，不动正文 |
| 60-G 试听，F60-11，V60-11 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoiceAudition.kt`、`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/VoiceAuditionButton.kt` | 每次请求独占输出，组合以音色、文本、效果与草稿值生成当前请求身份。替换时取消旧任务，合成返回及播放器回调都校验，finally 只结束本次 busy。释放后只回收自己的无读者文件。撤回时先停试听，保留正文、草稿和下载 |

**夹具写集。** 各持有人只写下列拟增文件，均尚不存在。60-A 持 `libraries/reader/app/src/test/java/io/legado/app/domain/model/readaloud/CastRouteAndOffsetTest.kt`，60-B 持 `libraries/reader/app/src/test/java/io/legado/app/service/CastRefreshPositionTest.kt`，60-C 持 `libraries/reader/app/src/test/java/io/legado/app/service/readaloud/ReadAloudDavReceiptTest.kt`，W055 持 `libraries/reader/app/src/test/java/io/legado/app/service/ReadAloudMediaInputTest.kt`，60-D 持 `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/AudioDownloadCommitTest.kt`，60-E 持 `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderProfileIdentityTest.kt`，60-F 持 `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/ReadAloudAuxTrackTest.kt`，60-G 持 `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/VoiceAuditionRequestTest.kt`。既有测试只作为回归入口。W058 头像、W074 播放页和 W025 的 ReadBook 不在新写集。

<a id="limits"></a>

## 6. 兼容性、风险与红线核对表

| 约束 | 实施边界和拒收条件 |
| --- | --- |
| R48-01、04、05 | 自有应用 0.1.0/1、库 0.1.0，com.kiyori、com.ai.assistance.operit 命名空间、旧路由、兼容层、AIDL/JNI、协议和服务身份冻结。reader 不反依赖 app。Nightmare 原执行器与命名空间、webtoapp:shell 独立及上游来源锁不碰，terminal 仅父仓引用 |
| R48-02、03 | 书会话持位置，服务持播放，SessionStore 投影进程状态，AudioStore 持下载，试听仅持本次资源。既有明确备选按原顺序；不可用、取消、未知结果不静默换源、不补发、不伪造成功。拒收旧代覆盖和第二份宿主配置 |
| R48-06、07 | Room 表、偏好、文件名兼容读取、ObjectBox 版本和 UID 及备份保持。原书、离线音频、旧清单和许可保全。来源不明、在读、失配或写失败均保留原件。忽略的本机输入缺失不算产品缺陷 |
| R48-08 至 10 | 双语 README、历史证据、许可署名不改，按原工单持有人串行合并。无真实书、配置值、密钥、路径样本或外发日志。验证未授权不得执行，构建结果不代替现场 |

<a id="guards"></a>

## 7. 防退化制度与自动化守卫设计

- 将参数矩阵输入同一纯函数，结果只比较匿名路由、合成请求次数、原文区间和命中来源。正例有可用角色、已下载整句、同参数跨服务。反例放入无 cue 占位源、被禁用分组、同名不同配置与句中删字。对每个保留字符断言 `seek(storedOf(i)) == i`，标题不参与正文二分，代理对不拆，删除区另断言前推。
- 采用受控调度器和可暂停的合成替身，分别挂起锁申请、写完前、清单确认前、播放器准备回调、远端回执。输出仅为序号、时钟、匿名身份及成功标志。用事务前后清单和读者数核对旧章不丢、临时文件不曝光、同键活跃写者最多一个、上一代结束不清当前 busy。延迟时间本身不算证明。
- 现有 `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStoreProgressTest.kt:21-78` 验原子进度，`libraries/reader/app/src/test/java/io/legado/app/service/HttpReadAloudParagraphResumeTest.kt:148-205` 验暂停和续播，`libraries/reader/app/src/test/java/io/legado/app/service/ReadAloudMediaSeekServiceTest.kt:92-142` 验计时与暂停跳转。对 reader 的 test 和 androidTest 用 `rg -l 'ReadAloudAudioStore|VoiceAudition|ReadAloudBgmPlayer|ReadAloudEffectPlayer|castAnchorPosition|md5SpeakFileName|sourceKeyForCue|withSpeakFileLock|soundedCue'` 仅命中上述进度测试和 `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/HttpTtsAudioSynthesizerTest.kt`，仅计文本直接命中，不能排除间接覆盖。
- `libraries/reader/app/build.gradle.kts:144-176` 保留显式过滤与隔离机制。新增用例先定向运行，恢复 Main、Koin、播放器替身、全局设置及临时目录，排空回调再交还测试池。后续在原 CI 所有者批准后接入对应模块，零命中、失配或样本缺失不得算成功。

<a id="verify"></a>

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。共同前提为另获授权，在产品根具备既有工具链、本机合法离线输入和第 5 章对应拟建夹具。用合成文字、假 DAO、假媒体时钟和文件状态替身，不访问真实凭据或语音源。命令均须实际命中相应用例。设备项另需授权隔离机和对应构建，按场景记录脱敏状态转换；命令本身不能证明真实设备时序。

| 验证 | 状态 | 前提与建议命令 | 样本和通过、失败判据 |
| --- | --- | --- | --- |
| V60-01 | verification_pending | F60-01，60-A/B、W049、W055 接齐后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*CastRouteAndOffsetTest" --tests "*SpeechVoiceRouterTest"` | 系统默认、独立正则指定云音色，另测停用分组及统一语音空计划开流式。应仅执行选定有效路由，显示一致，查询占位源或误用旁白即失败 |
| V60-02 | verification_pending | F60-02，60-A/B、W055 完成映射后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*CastRouteAndOffsetTest" --tests "*RegexCastSplitterTest" --tests "*ReadAloudMediaSeekTest"` | 用 4.1 六字例、双命中、标题及代理对。单句只请求一次，第三个发声字符回到原文 4，正反向一致。落入已删字、错句或拆代理对即失败 |
| V60-03 | verification_pending | F60-03，60-B、W049 完成后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*CastRefreshPositionTest" --tests "*ReadAloudMediaSeekServiceTest"` | 唯一长句与重复句，读到 20 后改音色、增长标记并分别暂停或脱离跟随。当前句不被从头重放，下一句用新配置。抢页、误恢复或重读即失败 |
| V60-04 | verification_pending | F60-04，W055 与 60-B 假时钟就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudMediaInputTest" --tests "*HttpReadAloudParagraphResumeTest"` | 100 字 10 秒、半句起播、0.5 倍和 2 倍速、缓冲及前后跳。稳定采样按实际媒体位置换算，误差至多一次采样对应字符。冻结期增长或迟到旧采样更新新句即失败 |
| V60-05 | verification_pending | F60-05，60-E 与 W055 兼容读端就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderProfileIdentityTest" --tests "*HttpTtsAudioCacheKeyTest"` | 同配置仅改播放倍速重建服务仍命中，同 ID 名称改合成参数不能误认旧声。覆盖默认 HTTP 旧键。旧件被删、未经识别命中或静默重做即失败，缺修订证据保持待验 |
| V60-06 | verification_pending | F60-06，W055 双分支替身就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudMediaInputTest"` | 冷流缓存、已有同键完整下载，开关流式并跨段间隔。初播与续播均不请求源；改文本后不得错用旧件。重复访问或跨句命中即失败 |
| V60-07 | verification_pending | F60-07，60-D 与 W055 假库接齐后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*AudioDownloadCommitTest" --tests "*ReadAloudAudioStoreProgressTest"` | 首次全失败、最后一句超时、重下失败、两章共一句。新残章无完整标志，旧清单保全，删首章次章仍可读。假完成或引用丢失即失败 |
| V60-08 | verification_pending | F60-08，60-D 与 W055 写入屏障就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*AudioDownloadCommitTest" --tests "*ReadAloudMediaInputTest"` | A 取消、B 等待、C 在移锁窗口进入，另测系统下载与实时同键、复制中断。只一写者，可见文件只为旧完整或新完整。半件、串写、旧任务删新临时件即失败 |
| V60-09 | verification_pending | F60-09，60-B/F、W055 后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudAuxTrackTest" --tests "*HttpReadAloudParagraphResumeTest"` | 配乐开且同场景带媒体项暂停恢复，再测空列表、关配乐、标题和淡出中切静音。该播时一条、该停时零条，失声或旧曲迟起失败 |
| V60-10 | verification_pending | F60-10，60-B/F、W055 后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudAuxTrackTest" --tests "*ReadAloudMediaInputTest"` | 在下一帧、媒体消息及准备回调前三次分别跳转。旧访问零次，当前正常命中一次，同一访问重复回调不再触发。迟响、重响或新访问被旧去重吞掉即失败 |
| V60-11 | verification_pending | F60-11，60-G 请求替身后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*VoiceAuditionRequestTest"` | 两按钮同音色异文，旧请求最后返回，期间换声、改草稿或退出。只有各自有效请求可交播放器，正文队列、暂停态、计时及 BGM 不变。共享可写文件或旧状态回灌即失败 |
| V60-12 | verification_pending | 接 F56-02、06 的 V56-02、06，60-C、56-A/B/D 与 W025 就绪后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReadAloudDavReceiptTest" --tests "*ReadAloudBookSessionTest"` | 同书旧进度上传期间前进、换书、删后同键重建及远端读失败。仅可写且同一代确认时一次窄回执，正常本地位置保留。错误覆盖、失败仍写或回执落新书即失败。本项不另计 F |

<a id="evidence"></a>

### 可核验源码摘录

#### F60-01 · ReadAloud.findCoordinatorHttpSeed

`libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:140-143`

```kotlin
        if (!settings.useMultiSpeaker) return null
        return runCatching {
            val bookUrl = (bookSession.book ?: ReadBook.book)?.bookUrl ?: return@runCatching null
            val (httpVoices, systemRoutes) = runBlocking {
```

开关关闭即不探测文件后端。这里核对独立正则所需能力，等待方式归 F17-03。

#### F60-01 · BaseReadAloudService.buildSpeechPlan

`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:638-639`

```kotlin
        val regexOn = runCatching { RegexCastRuleStore.hasRulesFor(bookUrl) }.getOrDefault(false)
        if (!multiSpeakerOn && !regexOn) return emptyList()
```

计划层允许正则独立生效。必须再看实际命中和所选音色，不能仅凭存在规则就换引擎。

#### F60-02 · RegexCastSplitter.split

`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastSplitter.kt:117-122`

```kotlin
            } else {
                hit.effect.soundPath?.let { pending += it to hit.start }
            }
        }
        append(cursor, raw.length)
        close()
```

音效命中保留路径与起点，后续文字接回原块。应在此保留拼接前后的原文区间。

#### F60-02 · ReadAloudPlaybackQueue.from

`libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt:125-128`

```kotlin
                    text = segment.text,
                    chapterStart = segment.chapterPosition,
                    chapterEnd = segment.chapterPosition + segment.text.length,
                    paragraphIndex = segment.paragraphIndex,
```

这里仍假定原文连续。删除句中词后，应以原文映射确定终点。

#### F60-03 · BaseReadAloudService.castAnchorPosition

`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:1005-1009`

```kotlin
        if (bestStart < 0) return null
        val offset = (playbackCursor?.offset ?: 0).coerceIn(0, cue.text.length)
        // 进度正好落在标记中间就当这句还没开口，整句重来
        if (CastMarkers.markerRanges(cue.text).any { it.first < offset && offset < it.second }) {
            return spoken.storedOf(bestStart)
```

即使唯一匹配成功，偏移仍来自游标。以无标记长句核对实时已读位置和入句偏移的差异。

#### F60-04 · HttpReadAloudService.upPlayPos

`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1992-1996`

```kotlin
            val sleep = exoPlayer.duration / speakTextLength
            val start = httpReadAloudParagraphOffset(
                contentList[nowSpeak].length, startOffset,
                exoPlayer.currentPosition, exoPlayer.duration,
            )
```

起始估算已有媒体位置，后续 sleep 取原时长等分。变速及缓冲应继续采样媒体位置。

#### F60-05 · HttpReadAloudService.sourceKeyForCue

`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1677-1681`

```kotlin
            ReadAloudVoice.ENGINE_SYSTEM ->
                "system:${routedVoice.id}:${routedVoice.revision}:${routedVoice.engineId}:${routedVoice.speakerId}"

            ReadAloudVoice.ENGINE_KIYORI ->
                "kiyori:${routedVoice.engineId}:${routedVoice.displayName}"
```

系统分支显式带音色修订。统一语音只带 ID 和展示名，不能区分同名配置内部更新。

#### F60-05 · KiyoriTtsRelayEngine.synthesizeToAudioFile

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:189-190`

```kotlin
            val rate = (rateOverride ?: profile.speechRate).coerceIn(0.4f, 3.0f)
            val pitch = (pitchOverride ?: profile.pitch).coerceIn(0.4f, 2.5f)
```

宿主实际采用配置中的合成参数。不能将这里的倍率和阅读播放器的全局变速混在一起。

#### F60-06 · HttpReadAloudService.downloadAndPlayAudiosStream

`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1355-1360`

```kotlin
                    val dataSourceFactory = createDataSourceFactory(
                        synthesis.httpTts, speakText, synthesis.voice, synthesis.emotion
                    )
                    val downloader = createDownloader(dataSourceFactory, fileName)
                    downloaderChannel.send(downloader)
                    val mediaSource = createMediaSource(dataSourceFactory, fileName)
```

这里直接派发流下载器。相同输入已有完整本书文件时，验收须同时核对下载器和播放器均未访问远源。

#### F60-07 · HttpReadAloudService.downloadChapterAudio

`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:685-690`

```kotlin
            }.awaitAll().filterNotNull().let(files::addAll)
            base = end
        }
        ReadAloudAudioStore.record(bookUrl, chapterIndex, prepared.chapterTitle, files)
        ReadAloudAudioStore.updateProgress {
            it.copy(chapterDone = chapterDone, failed = audioDownloadFailed.get())
```

失败句从列表消失，记录仍提交。失败计数不能替目录判断完整性。

#### F60-07 · ReadAloudAudioStore.delete

`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:138-142`

```kotlin
        val row = appDb.readAloudAudioDownloadDao.getOne(bookUrl, chapterIndex) ?: return 0
        val dir = dirOf(bookUrl)
        row.fileNames.forEach { File(dir, "$it.mp3").delete() }
        appDb.readAloudAudioDownloadDao.delete(bookUrl, chapterIndex)
        return row.sentenceCount
```

删除依据单章文件名，返回清单句数。同书另一章仍引用时不得回收共享文件。

#### F60-08 · HttpReadAloudService.withSpeakFileLock

`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:877-882`

```kotlin
        val mutex = speakFileLocks.getOrPut(fileName) { Mutex() }
        return try {
            mutex.withLock { block() }
        } finally {
            speakFileLocks.remove(fileName, mutex)
        }
```

身份比较能避免误删不同锁，不能证明同一把锁没有等待者。需让第三个并发请求进入这一窗口。

#### F60-08 · ReadAloudAudioStore.saveFrom

`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:107-111`

```kotlin
        if (!source.isFile || source.length() <= 0L) return null
        return runCatching {
            source.copyTo(target, overwrite = true)
            target
        }.getOrNull()
```

直接复制进目标名，失败返回空。还应验证复制中途及重试时能否看到不完整的目标。

#### F60-09 · HttpReadAloudService.resumeReadAloud

`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1970-1974`

```kotlin
                playNextParagraph()
            } else {
                exoPlayer.play()
                upPlayPos()
            }
```

有媒体项时直接恢复 ExoPlayer，未经过重新起播的配乐恢复调用。分别验证有项、无项两条分支。

#### F60-09 · ReadAloudBgmPlayer.stop

`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudBgmPlayer.kt:279-283`

```kotlin
    private fun stop() {
        val media = player ?: return
        currentPath = null
        player = null
        fadeJob?.cancel()
```

换曲期间 player 可为空，此时取消淡出任务之前已经返回。空场景也须使待起播任务失效。

#### F60-10 · HttpReadAloudService.scheduleCueSounds

`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:208-212`

```kotlin
                    exoPlayer.createMessage { _, _ -> readAloudEffect.play(path) }
                        .setType(SOUND_MESSAGE_TYPE)
                        .setLooper(Looper.getMainLooper())
                        .setPosition(exoPlayer.currentMediaItemIndex, target)
                        .setDeleteAfterDelivery(true)
```

取的是排程时的当前媒体项。投递一次仍需确认原访问有效，特别是外层 post 到达前已经跳转的情况。

#### F60-11 · VoiceAudition.synthesize

`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoiceAudition.kt:30-33`

```kotlin
        val koin = GlobalContext.get()
        val voice = koin.get<ReadAloudVoiceGateway>().getVoice(voiceId) ?: return null
        val output = File(File(context.cacheDir, "voice_audition"), "${voice.id.hashCode()}.audio")
        val success = when (voice.engineType) {
```

同一音色不同文本写同一路径。每次都会重新合成，风险在并发写读和晚到播放，单凭此处不能认定存在旧文本缓存命中。

#### F60-11 · rememberVoiceAuditionController

`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/VoiceAuditionButton.kt:161-164`

```kotlin
                    runCatching {
                        exo.setMediaItem(MediaItem.fromUri(file.absolutePath))
                        exo.playbackParameters = VoiceEffectAudio.parameters(preset, 1f)
                        exo.prepare()
```

合成返回后按旧调用捕获的预设施加参数。验收应在同一组合仍存活时改草稿，核对过期结果未入播放器。
