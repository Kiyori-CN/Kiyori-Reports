---
id: "62"
wave: 12
title: "多模态附件、引用与请求绑定"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/", "apps/android/src/compatibility/java/com/ai/assistance/operit/", "apps/android/src/test/", "apps/android/src/androidTest/", "crates/kiyori_core/src/assistant/responses_request.rs", "docs/doc-src/contracts/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261218-full", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 3
verification_pending_items: 9
---

# 62 多模态附件、引用与请求绑定

正文与附件可以一起冻结，却仍然冻结了错误的对象。外部分享在选定目标后逐个复制，文件可能落在另一份草稿，成功提示还会计入被拒项。即使草稿正确，直接媒体准备失败也可能只剩文件说明。最先应查清三件事，谁接受了哪一项，哪些字节实际进入请求，历史展示能否忠实解释那次提交。

[基线](#base62) · [分母](#counts62) · [链路](#chain62) · [发现](#find62) · [实施](#orders62) · [红线](#limits62) · [守卫](#guards62) · [待验](#test62)

<a id="base62"></a>

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 与 YAML 对应。产品工作树干净，报告库交接目录已有在制材料。仅静态查阅两库 AGENTS、CONTEXT、[总索引](../00_MASTER_INDEX.md)、正式契约和下列源码。范围起于 Android 对话选择来源，止于用户消息、请求编码和历史卡片。第 61 篇负责归档容器，本篇不推断导入格式、恢复结果或永久保存能力。搜索结果卡片、生成图片回执、凭据、真实附件、外部服务与设备均未检查。

- 判据取自 `docs/doc-src/contracts/ai_interaction.md:8-17,148` 的提交前复核、取消和悬浮采集，`docs/doc-src/contracts/ai_execution.md:101-135,408-410,583,663-665` 的直接媒体、历史说明、引用和压缩冻结，`docs/doc-src/contracts/unified_accounts_and_engines.md:58,106,163` 的配套限制与追问，`docs/doc-src/contracts/extensions_workspace.md:280` 的工作区职责。未把工具直接读取的 20 MiB、选择暂存的 64 MiB、Codex 的图片限额混作统一上限。
- `20261218-full` 原件 `01-综合审查/2026-12-18_全产品只读审查/03-Chat.md` 的 CHAT-01/02/04/05/11/13 及同目录 `04-Group.md` 的 GROUP-01/02 是旧观察。当前已见按会话列表、发送前复制、普通文件绑定、队列存附件和分页引用，详见第 3 章。增量集中于绕开显式目标的其他入口、并发完成次序和准备失败。旧图 B 原件 `10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:649-651,749` 与 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:611-613,708` 记录输入组件参数。图 E 归档 `10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:5-19` 限于性能包体与健壮性，交接 `work/20261226-blueprint-e-perf-apk/blueprint.md:48` 记录截图清理空捕获。二者均不证明附件已进入请求。
- 按 [46](46_synthesis_dedup_and_conflict_resolution.md)、[48](48_synthesis_redlines_and_compatibility_audit.md)、[50](50_synthesis_execution_work_orders.md) 核对。F17-05/G129/W056 为预览读池锁，F24-01/G185/W031 为清理租约，F43-03/G336/W021 为 Web 上传 ID，均不重复立单。F19-04/G146/W020 管进程回收，F28-01/G213 与 F28-03/G215 同属 W020 管最终提交与停止。本篇只处理本轮受理前后媒体绑定。F15-01/G113、F15-02/G114 的 W052 仍拥有提示与审计可见期；F07-01/G050、F14-02/G106 的 W085 保留绘制边界。F12-02 的成员读空与历史引用分页是不同入口。

<a id="counts62"></a>

## 2. 现状量化画像与热点分布

在产品根用 `git ls-files 'apps/android/src/main/*.kt'` 计分母。用下式分别替换 main 为 compatibility、test、androidTest，按 `-l` 数文件、`-n` 数匹配行，含声明、导入、注释，同一行一次。用 rg 沿调用点补查未直引符号的类。文件级命中只用于定位，未逐行审遍所有匹配文件。

```powershell
git grep -l -E '\b(AttachmentDelegate|AttachmentInfo|FileBindingService|MediaLinkBuilder|MediaLinkParser|MediaLinkScanner|ReferenceManager|WorkspaceAttachmentProcessor)\b' HEAD -- 'apps/android/src/main/*.kt'
```

| Android 源集 | Kotlin 文件 | 命中文件 | 未命中 | 命中行 | 手核热点 |
| --- | ---: | ---: | ---: | ---: | --- |
| main | 2433 | 48 | 2385 | 220 | 选择、草稿、队列、宿主、工作区、模型、Web 读端 |
| compatibility | 215 | 5 | 210 | 23 | AttachmentInfo、EnhancedAIService、OpenAI、Claude、悬浮服务，只读 |
| test | 1183 | 18 | 1165 | 88 | 复制上限、转义、解析顺序、历史投影 |
| androidTest | 60 | 5 | 55 | 26 | 资源模板与链接结构 |
| 合计 | 3891 | 76 | 3815 | 357 | 未覆盖其他源集、动态插件、实际模型识别结果 |

八个指定符号均核。真正负责写消息的是 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:154-163,272-344`。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt:95-136,186` 处理补丁与差异，`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:390-408` 委托补丁操作，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3307,3553` 调用生成差异。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ReferenceManager.kt:15-23` 提取 Markdown 的 HTTP(S) 标题和地址，本次 Android Kotlin 检索仅命中对象声明。两者都不能证明消息附件或历史来源已绑定。

<a id="chain62"></a>

## 3. 制度性与根因诊断

### 选择、身份与取消

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/AttachmentInfo.kt:9-15` 只有路径、名称、MIME、大小、内联内容。会话属于外层列表。`apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:173-180,299-300` 切换两份投影，`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:254-305,318-353` 用锁管理会话映射、未绑定初稿和预期列表比较。未传目标时使用写入瞬间的活动 ID，列表锁只保证单次操作原子。

| 来源 | 写入与去重证据 | 切换、拒收与后续语义 |
| --- | --- | --- |
| 选择器图片、文件、音视频 | `apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentSelector.kt:129-155,389-415,596-601` 遍历系统回调的 file/content；`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2267-2301` 每项独立 launch、捕获目标、计数 | `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:149-164,529-601,643-701` 每次建独立副本，空文件拒收，超 64 MiB 写出前拒绝，异常或收到取消时清理未交接副本。已切走但仍有效的 A 可收到自己的结果。阻塞复制期间没有逐块协程检查，不能由 catch 推断已及时停止 |
| 批量已有对象与拍照 | 同一委托 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:360-439,1008-1012` 批量按路径保留首次，逐项 append 只分配显示名，replace 先剔同路径再置尾，移除按路径 | 不同路径的同名同内容也可共存，第二项取 _2；不按名称或内容摘要去重。`apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentSelector.kt:591` 进入工作台，`apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt:181-214,227` 选择或建立对话、切本地 Core、清单后批加 JPEG。不能从委托的 handleTakenPhoto 推定它是该入口 |
| 外部分享、长粘贴 | `apps/android/src/main/java/com/kiyori/feature/chat/components/SharedFileTargetDialog.kt:232-238,250-261` 取消只清等待，确认先清再交 VM。`apps/android/src/main/java/com/kiyori/feature/chat/components/PastedTextAttachment.kt:19-31` 仅长插入与剪贴板匹配才转文件 | 分享正文定向，文件逐个无目标。粘贴另建 UTF-8 文本文件，失败回填正文，详 F62-01。文本引擎绕开转换 |
| 包、工作区 @、自动目录变更 | `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:704-750,753-819,910-990` 包按名称、条目按规范相对路径替换。超过 1 MiB 显式标省略，普通文件内容按 32000 码元有界。目录另列条目 | 环境与根参与读取，未参与工作区条目路径键。自动变更由 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:245-261` 消费，再由 `apps/android/src/main/java/com/kiyori/runtime/workspace/WorkspaceAttachmentProcessor.kt:7-34,48-53` 格式化初始结构、变化和省略数，不经过 @ 去重 |
| 截屏、通知、位置、时间、记忆目录 | `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:1080-1091,1131-1145,1182-1192,1220-1228,1262-1270` 以 captureId 追加内联内容。截屏这里是文本 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:868-885,903-940` 检查采集结果并在发送前复核窗口、聊天、正文。该检查在 append 之后，不能回滚已经加入的项。只用假采集器验证 |

### 引用来源与冻结点

- 历史对话的来源 ID 和收件草稿 ID 分开。`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2320-2346` 解析标题，调用 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3183-3252`，默认每页 128，按时间倒序取实体并 hydrate，仅保留非空用户/助手，清理思考，转义小于号，省略条数与头尾共同计入 16000 个 UTF-16 码元。读失败向外传；空结果单独提示。`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:844-866` 复核目标再按 conversation_ref 加来源 ID 替换。A→B 后返回会被挡；A→B→A 与同源并行返回只比 ID，未见读取代际，列 V62-08 边界，不断言实际覆盖。旧列表构造器 197-251 不是这条分页链的落点。
- 单条回复由 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:219-238` 使用角色、时间戳与最多 100 的预览参数构造 reply_to。行内附件另有 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2355-2367` 和 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:445-465` 生成自闭合标记。`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:391-396` 传入 onInsert，但 `apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentChip.kt:46-56,89,142` 只见移除点击，不能推断主界面可触发插入。
- `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2509-2550,2577-2617` 在插件前后比较正文、附件、回复和选择，合并发送排除附件与回复。队列 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/PendingMessageQueueStore.kt:33-50` 复制列表，`apps/android/src/main/java/com/kiyori/platform/services/core/ConversationSubmitCoordinator.kt:59-71,96-100` 附件不走纯文本 steer。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:141-157,1112-1127,1479-1528` 冻结后按受理回执比较清除。冻结的是描述列表，不保证文件仍存在或已经编码。

### 模型、写入与读回

| 路径 | 判据与反证 |
| --- | --- |
| 宿主、角色与多模型 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1235-1256,1473-1485,1844-1874,1901-1912,1970-1976,2090-2104,2253-2256` 受理后执行，按覆盖配置或 CHAT 读能力，模型索引继续传递。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:799-814,3483-3514` 区分套餐服务、指定配置与默认服务，传递本轮媒体能力。用户消息用 finalMessageContent，只有允许写用户消息才调用 addMessageToChat。群聊 686-703 用 CHAT 构造共享输入，`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1715-1755` 先核群轮所有权、写入再比对消费。成员复用 persistedGroupInput，不能把一次构造理解为每个模型都已接收 |
| 有序链接 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkBuilder.kt:6-17` 只生成图音视三类资源模板。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkScanner.kt:6-26,40-45,79-85` 识别完整闭合或自闭合及 file。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt:28-47,70-88,103-113` 排除错误 ID 和缺文件名的 file，按类型加池 ID 保留首次。该顺序起于成文标记，不恢复选择时序 |
| 云端和本地 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelMediaInputCapabilities.kt:25-47` 取开关和协议交集。受保护的 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:1074-1140`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:610-647` 均按统一标签次序写媒体，剩余正文后放，不保证文字与媒体交错原位。Responses 另见 `crates/kiyori_core/src/assistant/responses_request.rs:315-320,365-399`。受保护的 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/ClaudeProvider.kt:870-900` 仅图，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/LlamaProvider.kt:159-160` 拒媒体。MNN 见 F62-04 |
| 配套 | `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt:608-616,695-703,1098-1107` 与 `apps/android/src/main/java/com/kiyori/capability/engines/ResolveTurnPlan.kt:293-297` 将 Antigravity、DSH 的不支持附件交能力判定；Codex 要求视觉模型。`apps/android/src/main/java/com/kiyori/platform/engines/CodexImageInput.kt:16-18,167-201` 限 1–4 件、逐件原始 12 MiB、暂存根与实际长度、最长边 32768、编码 URL 合计 3 MiB。任一 require 失败整组抛出，`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1183-1228,1230-1256` 明示拒绝，只有 Hosted 受理才清匹配项。BuiltInPlan 留在宿主 |
| 历史 | `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:447-462,628-674` 按历史轮次分别裁剪。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:656-660,982-990` 及 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt:51-70` 保护非空当前输入对应的末尾 USER，历史失效项用说明副本，助手或工具链接标来源。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt:49-59` 不写回原记录。UI 和 Web 用户读端另行拆图、媒体、正文与回复，不能反推 wire 顺序 |

<a id="find62"></a>

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F62-01 | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2145-2163,2665-2728`、`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:332-351,502-526,575-601,786-800` | 分享可能把附件落到其他会话并虚报全部收取，工作区同名条目可能被异步覆盖 | 部分写入口未传目标，完成无逐项回执 | 高 | 需守草稿身份和取消 |
| F62-02 | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:933-948,963-978`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:784-790,844-859` | 工作区读取失败可被写成空文件正文或空目录，替换上次有效引用 | 仅看载荷类型，未判断工具成功 | 中 | 需守工具结果来源 |
| F62-03 | P1 | `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:275-333`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1238-1256,1862-1874` | 直接模式入池失败仍可提交仅有说明的附件，混合批次只含部分媒体 | 异常被折回普通标记 | 高 | 需守唯一受理与零静默替代 |
| F62-04 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:284-297,377-454,660-678` | 预检通过后临时文件写失败或视频无有效产物仍可继续本地推理 | 预处理缺失被替换为空串 | 中 | 保留离线与既有模型能力 |
| F62-05 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentSelector.kt:129-155,389-415`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2267-2300`、`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:389-404,566-587` | 同批文件的下标和同名后缀随复制完成顺序改变 | 入口分发后未保留回调次序 | 中 | 否，保留重复选择 |
| F62-06 | P2 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt:549-563`、`apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt:818-832`、`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2101-2109` | 合法 file 链接在三个用户消息读端被标为 Video，文件名消失 | 非图片被二分为音频和视频 | 低 | 只修读端，不改历史及 Web 协议 |
| F62-07 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt:70-84,103-109`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:611-639` | 可用性验证与编码间失效的池项可被略过 | 重读使用可空过滤，未核对完整集合 | 中 | 兼容源只读 |

### 分支判定与可复核反例

1. **F62-01。** 分享 A 的两项中，第一项成功、第二项超限。委托在 594-601 向用户提示单项失败，结束后上层仍按 uris.size 报 2，全部失败也可能预填检查文件。A→B 在 delay 或复制间发生时，文件无 targetChatId，正文仍 setDraftForChat(A)，异常收尾却取当前 ID。新建分支 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2580-2621` 还以首个新 ID 识别结果，存在并发新建条件。工作区在该文件 1837-1852 取 A 根，2152-2159 返回时才检查可见词；若 B 也有同一相对路径，先替换 B 再看见同名词，旧 A 内容得以保留。包 2131-2140 有相同事后判断。`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2140-2174` 与 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:604-640` 显示粘贴成功无目标，失败把旧输入回写到当时编辑器。`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2377-2393` 截屏按原会话发布进度，实际采集调用未传目标，委托中采集分支也在显式文件路径检查之前返回。错投需要异步切换；没有证据表明用户已把这些对象发送出去。
2. **F62-02。** 在元数据成功和读取之间使合成文件消失。标准工具返回 success=false 和 StringResultData，安全转换变 null 后 orEmpty，外层仍包装标题并 replace。目录将 null 和空集合一起显示为 (empty)。这与真实空目录、超过 1 MiB 的明确省略不同；原有有效芯片也可能被覆盖。应在构造标记前校验成功与正确载荷，同时验证目标仍在绑定该工作区。
3. **F62-03。** 令 A 可解码，B 的伪图片头无法解析尺寸。`apps/android/src/main/java/com/kiyori/platform/util/ImagePoolManager.kt:230-264` 返回 error。音视频 `apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:16-17,318-352` 超 20 MiB 会先尝试已有压缩，失败才拒收。三个分支都将异常转换为普通 attachment，Provider 只检查 link，无法知道原来还需要 B。图成功另有说明、音视频成功仅有链接。普通路径受理时先消费匹配正文，附件也可在准备完成前清掉；群聊即使先构造也会得到已缩减的内容。限于明确启用且实际进入直接分支，未把普通文件描述或明确关闭直传后的工具使用推断为传送了媒体。捕获 Exception 还会覆盖挂起点抛出的取消，后续是否继续取决于协程状态。
4. **F62-04。** MNN 先取实际 isVisual/isAudio 与开关的交集。可用图在写临时文件失败时被替换成空，音频预处理失败改用原路径。仅视觉的视频若抽帧失败，parts 为空，joinToString 仍成功。若同时允许音轨，则须区分没有音轨与处理错误，不能宣称所有视频都应有两项。正常返回后已有 finally 清理 753-756，改抛错时还须覆盖尚未交给外层的临时文件。
5. **F62-05。** `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:1097-1098` 与 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:504-505` 逐项交给同一 VM。系统返回 [慢 A、快 B]，两项均叫 p.jpg。若 B 先拿到锁则 B 获原名与首位，A 为 p_2.jpg。忙碌计数不能保序。此处只比较系统返回序列，未假设系统保留点击顺序。发送与显示可以一致，用户按“第一张”提问仍可能混淆。
6. **F62-06。** `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParserTagOrderTest.kt:23-34,42-49` 已有含文件名的协议夹具，extractMediaLinkTags 只排除图。三个读端条件均是 audio 否则 video。两个 Android 读端另在 740-741 和 1006-1007 前插媒体与工作区，图片单列；分组显示不证明请求重排。当前普通文件写 paired attachment，未在该选择器找到直接生成 file 链接的路径，故限于收到此种合法消息的条件，未判普通 PDF 一律误标。
7. **F62-07。** 预检通过后，若并发入池导致旧 ID 在 `apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:524-536` 被移出，二次提取 mapNotNull 可能返回更短的列表。Gemini 对缺项 continue，兼容 OpenAI 1097-1125 也可继续，Claude 879-891 只迭代剩余图片。若在首次预检前失效，require 会阻断；若仍在池中但无法满足传输限制，106-108 会抛错。风险限于两次读取之间，无并发概率实测。Web 读端 `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2081-2099` 也用 extractImageLinks，不能直接全局改成抛错。

<a id="orders62"></a>

## 5. 分阶段打磨与重构方案

以下均为拟议内部变更。按文件独占，现有 W 负责人在原分支合入对应文件，其他卡仅提供接口约束和断言。所有测试文件均拟建。每阶段只有前置通过才转交，失败撤本阶段调用方再撤实现，不反向恢复已受理请求。

### 第一阶段 · 先让原草稿持有准备结果

- **62-A，AttachmentDelegate 维护人，F62-01/02/05 → V62-01/02/03/04/08。** 独占 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt`、`apps/android/src/test/java/com/kiyori/platform/services/core/AttachmentPreparationTest.kt`。内部拆成 prepare 与 publish，返回 Added、Rejected 或 Stale，取消重抛。操作持有目标、原草稿修订、序号、来源键和本次暂存所有权；切换、删除、重复刷新只淘汰自己的旧操作。明确目标不得退回 active。工作区先校验 success、载荷、根、环境和词仍有效，合法空值才可发布；失败不替换。保留旧签名供未迁移入口，锁内仅比较和替换，锁外释放自有未交接副本。回撤先停新发布，不清共享目录。
- **62-B，W052 输入维护人，F62-01/05 → V62-01/02/04。** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/AttachmentDispatchOrderTest.kt`。只读复用 `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:997-1009` 的创建回执与 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1047-1075` 的草稿版本。普通回调在启动 IO 前按会话登记顺序，串行消费或等较早序号终结后发布，拒项释放序号。分享复用计数，新增数只取 Added，全拒不生成检查文件文案，独立分享文字按原目标保留，finally 仅结束原任务。粘贴回写前比较原版本，不覆盖后续编辑。回滚同时撤 VM 和屏幕接线，保持现有提示通道。
- **62-C，悬浮窗口维护人，F62-01 → V62-02。** 独占 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt`、`apps/android/src/test/java/com/kiyori/feature/floating/FloatingAttachmentOwnershipTest.kt`。采集先取结果，在现有窗口与草稿复核后一次交给 A；失败、取消不发布，已存在附件不动。回滚只撤采集交接，不改悬浮服务身份。

### 第二阶段 · 将媒体准备纳入本轮提交

- **62-D，W020 普通回合维护人，F62-03 → V62-05/09。** W020 仅在 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` 合入本轮媒体准备结果的传递与受理条件，和 63-D 的 W020 接线同一负责人、同一变更。62-D 独有拟建夹具仅 `apps/android/src/test/java/com/kiyori/runtime/chat/DirectAttachmentAdmissionTest.kt`。以下按 [63 第 5 章](63_persona_prompt_activation.md) 给出接口差量和联验条件，其他文件均不进入 62-D 写集。
  - **取样与协调仅交 63-C。** `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt` 由 63-C 集成，`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt` 对 62 全篇只读。沿用 W052 的冻结提交，先固定 chatId、正文、回复、有序附件、选择修订及单卡或群意图，在任何历史修复、压缩或准备挂起点后都不得改读当前编辑器。实际授权及删除仍实时核验。
  - **组装仅交 63-D。** `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt` 由 63-D 集成。以本次人设与模型配置决定应直传的项，在消费工作区变化前预备有序媒体。异常返回明确失败，取消传播；成功只向本轮交接已准备对象，构造消息不再入池。原池持有数据，不建全局当前附件表。
  - **普通路径。** 63-C 核准单卡和选择修订，63-D 按同一配置准备媒体，W020 在 tryAdmit 前核准备完整性、目标和提交资格。准备失败走 Rejected，正文、附件、回复不消费，工作区变化不取走。受理竞争失败只释放自有未交接项。受理后仅比较消费原稿，挂起期间的新编辑保留。
  - **群聊路径。** 63-C 先核群与有序名册、取得本轮 owner，再用原群输入配置准备一次共享附件。准备失败在内部改绑和写消息前退出，释放本轮槽，保留草稿。成功后仅由 63-C 等待 bindForGroupTurn 确认预期绑定及任务归属，再复核 owner、写一条用户消息并比较消费，成员只读共享输入。当前异步改绑见 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1314-1334,1690-1695`、`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1709-1731`、`apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:316-320`。内部回调只排除发起者自身，外部改绑或清空仍取消旧轮。绑定未确认不得规划，已写消息保留，不因后续失败再次发送。
  - **回滚。** 先停新增交接、排空在途并核对回执。由 63-D 先撤媒体组装差量，W020 再撤本次传递与准备条件，63-C 最后撤本次冻结接线；涉及 63-C 的绑定适配时由其成对撤协调和绑定接线。以同批兼容版本切换，期间不开放半接线请求。保留既有外部取消、提交保护及已确认历史，未知状态不重试。
- **62-E，MNN 维护人，F62-04 → V62-06。** 独占 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MnnAttachmentPreparationTest.kt`。临时产物一创建就记入原 requestTempFiles，图片/媒体落盘失败、必需转换失败或视频零产物停止推理，异常保留类别，取消不改写。合法纯视觉保留首帧，纯音频保留音轨。回滚保留 finally，不改 FFmpeg、MNN 或 native 入口。
- **62-F，媒体解析维护人，F62-07 → V62-07。** 独占 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MediaRequestCompletenessTest.kt`。迁移 G 的 Web 只读提取到显式预览方法后，原提取签名保留，供编码使用时对有效标签逐项取值或失败，不再 mapNotNull。Gemini 编码前核对有序键集合。兼容 OpenAI/Claude 只运行调用契约回归，若外部消费语义不能证明兼容则冻结共享变更，仅保留 Gemini 局部严格校验。先退编码接线，最后退预览分离。共享解析方法也供 62-G 使用，须与其先导迁移原子合入。

### 第三阶段 · 仅修展示，重新合验

- **62-G，用户消息展示维护人，F62-06/07 → V62-07/08。** W085 合入 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt`；W031 合入 `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt`。本卡另独占拟建纯映射 `apps/android/src/main/java/com/kiyori/runtime/chat/UserMediaDisplay.kt`、`apps/android/src/test/java/com/kiyori/runtime/chat/UserMediaDisplayTest.kt`。先交付 Web 预览方法调用与 62-F 同批审核，再统一按 tag.type 穷举映射，file 保留解码一次的名称，类型未知仅显示通用文件，不推断视频或新增资产访问。对照既有消息与相同 wire，回退只撤映射与显示，若回退预览分离先撤 F 的严格调用。无数据库写入。

<a id="limits62"></a>

## 6. 兼容性、风险与红线核对表

| 检查面 | 实施限制与止损 |
| --- | --- |
| R48-01、04、05 身份与隔离 | 固定自有 0.1.0/1、命名空间、安装身份、历史路由、compatibility、AIDL/JNI、协议和序列化顺序。reader 不反依赖 app，Nightmare 原命名空间与执行器、独立 webtoapp:shell、WebToApp 上游及来源锁、terminal 父仓引用均不写。触及即停 |
| R48-02、03 状态 | AttachmentDelegate 唯一写列表，原 ChatComposerDrafts 管正文，现有协调器受理，池管媒体，展示不回写。取消传播，未知提交不再 POST、不换模型、不补传；旧代只释放自己的准备项 |
| R48-06、07 历史与离线 | 不改 Room、ObjectBox 版本及 UID 备份、偏好、存储根、历史标签、离线输入和许可。旧记录只读投影，缺池项不按路径重读或联网。不得扩大清理范围，忽略的本机输入缺失不列发现 |
| R48-08 至 10 证据与交付 | README 双语、历史验收、来源与许可证保留。仅合成 ID、字节和假服务，记录数量、类型、序号、失败类别，不输出原文、路径、凭据。静态审查不代替实机、发布、远端验证，未授权不运行 |

<a id="guards62"></a>

## 7. 防退化制度与自动化守卫设计

1. 输入守卫在现有单测调度器用两道可控屏障分别停在复制后和发布前。对照正常 A、A→B、A→B→A、删除 A、移除再选、同名不同字节与同字节重选。记录虚拟来源序号和返回枚举，要求原序已收列表等于可见列表及冻结列表，计数等于新增项。反例为快 B 抢走首项名称、拒收计成功或任一旧任务结束后清空新稿。
2. 请求守卫让假池在第 n 次访问失效，假转换器按必需分量返回无产物，假传输层计数。对直接模式逐项比较有序去重标签与真实编码段，不比较全部文字的排列。准备失败时传输或本地推理调用数为零，普通受理与送达分别断言。成功和取消均检查自有副本余额，禁止把已交接项当垃圾。
3. 读回守卫对同一不可变记录并排做历史投影、两种 Android 样式和 Web 投影，核对 file 名称、过期说明、来源角色、前后原始内容相等。另设普通 paired 文件及未闭合 link 为负对照。解析夹具不代表端到端提交，变更相关消费者后单独核验对应入口。

<a id="test62"></a>

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。每项前提为另行获准、产品根固定工具链与本机依赖齐备、使用隔离合成样本。拟建类当前不存在，须先落地，筛选零用例或缺输入均保留待验。命令仅供后续授权人员使用。

| 单元 | 状态 | 关联、执行前提和建议命令 | 样本与通过、失败标准 |
| --- | --- | --- | --- |
| V62-01 | verification_pending | F62-01，62-A/B，拟建假分享入口与阻塞流，`.\gradlew.bat :app:testDebugUnitTest --tests "*AttachmentDispatchOrderTest"` | 2 项中 1 项 64 MiB 加 1 字节、全拒、切 B、取消、新建竞争。通过为只报实收、原目标正确且全部拒绝无自动检查文案，失败为报全收、跨会话或残留忙态 |
| V62-02 | verification_pending | F62-01，62-A/B/C，拟建假采集和文本写入，`.\gradlew.bat :app:testDebugUnitTest --tests "*FloatingAttachmentOwnershipTest" --tests "*AttachmentDispatchOrderTest" --tests "*PastedTextAttachmentTest"` | 两根同名路径、粘贴后编辑、采集第二步取消。通过为旧任务不改 B、不覆盖新编辑、未提交不残留，失败为异源替换或误删 |
| V62-03 | verification_pending | F62-02，62-A，拟建工具替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*AttachmentPreparationTest" --tests "*AttachmentMarkupCodecTest"` | 真空目录、元数据后文件消失、拒读、1 MiB 两侧、32000 边界代理对。通过为合法空和明确省略可辨、失败保留上一版，失败为拒读显示为空或破坏字符 |
| V62-04 | verification_pending | F62-05，62-A/B，拟建受控调度，`.\gradlew.bat :app:testDebugUnitTest --tests "*AttachmentDispatchOrderTest" --tests "*AttachmentPreparationTest"` | 同名不同字节、同内容不同副本、同路径批加两次，逆序完成加中间取消。通过为按回调序分配名称、批加同路径仅一次、取消不阻塞；静默按字节合并或倒序为失败 |
| V62-05 | verification_pending | F62-03，62-D/W020 与 63-C、63-D 接齐后，拟建假池、受理器及第 63 篇两项夹具，联验 V63-01/06/11，`.\gradlew.bat :app:testDebugUnitTest --tests "*DirectAttachmentAdmissionTest" --tests "*GroupPersonaAdmissionTest" --tests "*PersonaRequestProjectionTest"` | 普通单卡、同群和 G1→G2，新稿与同卡改版交错。一图正常一图无尺寸、超 20 MiB 压缩成功及失败，暂停在改绑回调前后并注入外部清空。通过为原版输入只准备一次、失败零改绑零写入零派发且不消费，成功内部回调不自取消、确认后仅一条用户输入，外部清空阻断后继。只发描述、未确认先规划、误清新稿或已写再发均失败 |
| V62-06 | verification_pending | F62-04，62-E，拟建本地模型与 FFmpeg 替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*MnnAttachmentPreparationTest"` | 视觉模型首帧成功、落盘失败、零帧、音轨失败。通过为有效输入才调用模型、临时项按归属释放，失败为空媒体继续推理或错误沿用原音频 |
| V62-07 | verification_pending | F62-07，62-F/G，拟建可控失效池，`.\gradlew.bat :app:testDebugUnitTest --tests "*MediaRequestCompletenessTest" --tests "*MediaLinkParserTagOrderTest" --tests "*MediaLinkBoundaryTest"` | 音图视频交错、重复 ID、校验前后分别失效。通过为 Gemini 与兼容读取均保持首次序或明确失败，预览仍允许过期；漏段继续提交或预览抛错为失败 |
| V62-08 | verification_pending | F62-06 与 F62-01 反证，62-A/G，拟建用户读端及分页来源夹具，`.\gradlew.bat :app:testDebugUnitTest --tests "*UserMediaDisplayTest" --tests "*AttachmentPreparationTest" --tests "*ConversationInputProjectionTest"` | 合法 file 与普通 PDF、同标题异来源、129 条分页、16000 上限、读取中换会话及切回。通过为 file 不作视频、来源独立、同源只保留有效版、历史原文不变，失败为误标、跨草稿或旧代覆盖 |
| V62-09 | verification_pending | F62-03 对照，62-D/W020 与 63-C、63-D 合验，既有 Robolectric 与拟建路由替身，`.\gradlew.bat :app:testDebugUnitTest --tests "*CodexImageInputTest" --tests "*DirectAttachmentAdmissionTest"` | Codex 4/5 件、单件 12 MiB 与多 1 字节、编码后 3 MiB 两侧、最长边 32768/32769、Antigravity 文本路径、两种模型能力。通过为支持项保序、拒绝整组不消费、无换路，失败为部分发送或超限仍通过 |

### 可核验源码摘录

#### F62-01 · ChatViewModel.handleSharedFiles

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2695-2697`

```kotlin
                    attachmentDelegate.handleAttachment(filePath)
                    delay(100) // Small delay between files
                }
```

循环调用没有传入已选 chatId。必须在委托写入时仍绑定该目标，循环中的等待不能承担同步责任。

#### F62-01 · AttachmentDelegate.updateListForChatLocked

`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:336-339`

```kotlin
        val effectiveChatId = targetChatId ?: activeDraftChatId
        val current = when {
            effectiveChatId == activeDraftChatId -> _attachments.value
            effectiveChatId != null -> attachmentsByChatId[effectiveChatId].orEmpty()
```

省略目标就按活动草稿定位。用于同步的当前编辑合理，异步完成需要原目标。

#### F62-01 · ChatViewModel.handleSharedFiles 成功提示

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2720-2722`

```kotlin
                AppLogger.d(TAG, "Successfully processed shared files")
                uiStateDelegate.showToast(context.getString(R.string.chat_added_files_count, uris.size))
            } catch (e: Exception) {
```

这里显示传入数量。单项失败若仅在委托内提示，仍会进入这条成功路径。

#### F62-02 · AttachmentDelegate.buildWorkspaceFileMentionContent

`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:940-943`

```kotlin
        val content = (result.result as? FileContentData)?.content.orEmpty()
        val boundedContent = boundWorkspaceMentionContent(content)
        return buildString {
            appendLine("Selected workspace file: $relativePath")
```

错误载荷类型在这里变为空字符串。构造标题前应区分有效文件正文和工具失败。

#### F62-02 · AttachmentDelegate.buildWorkspaceDirectoryMentionContent

`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:975-978`

```kotlin
            appendLine("Directory entries:")
            if (listing == null || listing.entries.isEmpty()) {
                appendLine("(empty)")
            } else {
```

无有效列表与成功的空目录用同一行显示。只允许后者作为空目录进入消息。

#### F62-03 · AIMessageManager.buildUserMessageContent 的图片分支

`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:294-298`

```kotlin
                        "${MediaLinkBuilder.image(context, imageId)} ${renderAttachmentTag(attachment, attachedContent)}"
                    } catch (e: Exception) {
                        AppLogger.e(TAG, "添加图片到池失败: ${attachment.filePath}", e)
                        // 失败时回退到普通附件格式
                        renderAttachmentTag(attachment)
```

正常图同时产生链接与说明，异常仅剩普通附件。直接输入缺失时不能靠文字标签通过。

#### F62-03 · AIMessageManager.buildUserMessageContent 的音频分支

`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:305-309`

```kotlin
                        val audioId = MediaPoolManager.addMedia(attachment.filePath, attachment.mimeType)
                        if (audioId == "error") {
                            throw IllegalStateException("addMedia returned error")
                        }
                        MediaLinkBuilder.audio(context, audioId)
```

错误哨兵在此转为异常，紧接的 310-312 又生成描述。验证必须检查最终编码段和传输次数。

#### F62-04 · MNNProvider.preprocessMultimodalText 的图片替换

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:413-416`

```kotlin
            } else {
                val path = imagePathFor(id)
                if (path == null) "" else "<img>$path</img>"
            }
```

通过模型能力检查后，图片路径仍可能为空。应终止本轮推理并清理已创建的临时项。

#### F62-04 · MNNProvider.preprocessMultimodalText 的视频产物

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:446-450`

```kotlin
                        tempFiles.add(wav)
                        parts.add("<audio>${wav.absolutePath}</audio>")
                    }
                }
                parts.joinToString("")
```

未收集到帧或音轨时，空列表连接后得到空串。核验只要求该模型和输入实际应有的分量。

#### F62-05 · AttachmentSelectorPanel 的图片回调

`apps/android/src/main/java/com/kiyori/feature/chat/components/AttachmentSelector.kt:133-137`

```kotlin
            coroutineScope.launch {
                uris.forEach { uri ->
                    getAttachmentSource(uri)?.let { path ->
                        onAttachImage(path)
                    }
```

系统结果在这里有明确遍历次序。回调只传路径，未等待下游文件完成。

#### F62-05 · ChatViewModel.handleAttachment

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2268-2272`

```kotlin
    fun handleAttachment(filePath: String) {
        val targetChatId = chatHistoryDelegate.currentChatId.value ?: return
        viewModelScope.launch {
            val counter = pendingAttachmentOpsByChatId.computeIfAbsent(targetChatId) {
                java.util.concurrent.atomic.AtomicInteger(0)
```

每次调用另启协程并登记会话计数。该证据支持会话绑定，不能证明发布顺序。

#### F62-06 · MediaLinkParser.extractMediaLinkTags

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt:112-113`

```kotlin
    fun extractMediaLinkTags(message: String): List<MediaLinkTag> =
        extractAttachmentTags(message).filterNot { it.type == "image" }
```

排除图片后仍包括带文件名的 file。应将它与音视频分别投影。

#### F62-06 · UserMessageComposable 所在文件的 parseMessageContent

`apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt:550-553`

```kotlin
    MediaLinkParser.extractMediaLinkTags(cleanedContent).forEach { tag ->
        val filename = if (tag.type == "audio") "Audio" else "Video"
        val mimeType = if (tag.type == "audio") "audio/*" else "video/*"
        mediaLinkAttachments.add(
```

非音频都被赋视频名称和类型。此处只描述用户消息的读回，不能外推为请求编码错误。

#### F62-06 · WebChatHttpBridge.parseUserMessageContent

`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2102-2106`

```kotlin
            WebMessageAttachment(
                id = "media_pool:${tag.id}",
                fileName = if (tag.type == "audio") "Audio" else "Video",
                mimeType = if (tag.type == "audio") "audio/*" else "video/*",
                fileSize = 0L
```

Web 用户消息投影同样固定了两种类型。修正展示时保留原池 ID 和现有访问限制。

#### F62-07 · MediaLinkParser.extractMediaLinks

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt:104-108`

```kotlin
        extractMediaLinkTags(message).mapNotNull { tag ->
            val media = MediaPoolManager.getMedia(tag.id) ?: return@mapNotNull null
            val limited = requireNotNull(MediaBase64Limiter.limitBase64ForAi(media.base64, media.mimeType)) {
                "Media content cannot be prepared within the input limit; use an explicit smaller clip"
            }
```

查无池项时被过滤，传输限额处理失败则抛错。两种失败都应阻止缺项请求。

#### F62-07 · GeminiProvider.buildPartsArray

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:630-635`

```kotlin
            for (tag in MediaLinkParser.extractAttachmentTags(text)) {
                val (mimeType, base64) = if (tag.type == "image") {
                    val image = imageLinks.firstOrNull { it.id == tag.id } ?: continue
                    image.mimeType to image.base64Data
                } else {
                    val media = mediaLinks.firstOrNull { it.type == tag.type && it.id == tag.id } ?: continue
```

按有序标签寻找编码数据时允许跳过缺项。应在提交前确认全部必需标签都有数据。
