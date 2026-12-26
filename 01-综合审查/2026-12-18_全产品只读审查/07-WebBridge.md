# 07　网页聊天与 Android 之间的状态、附件和终态

固定提交 `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`。按普通使用场景做可靠性审阅。没有启动 HTTP 服务、读取用户附件、操作真实数据库或发送请求。

## 先保留哪些已有保证

服务端已在解析上传体前预留配额，在消费上传前取得租约，正式消息采用独立回执。浏览器在没有收到终态时会报告结果未知。现有测试覆盖“另一轮先结束仍能读自己的最终消息”和“上传缓存过期不影响租约内文件，持久副本仍可用于历史”。本轮要补的是不同阶段之间的责任交接。见 `apps/android/src/test/java/com/kiyori/integration/http/Round3AuditVerificationTest.kt:421-440,561-594` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1074-1083,1195-1206,1225-1265` · `apps/web-chat/src/ui/features/chat/util/chatApi.ts:521-541`。

## 用户从网页操作时，手机在做什么

### BRIDGE-01 · P1 · 静态确认 · 关闭“切换聊天时同步角色卡”，服务端仍会激活绑定角色

**影响** 用户明确想保持当前角色，切到其他聊天却可能改变手机与网页共用的角色，影响提示词、模型选择和后续回答。无绑定聊天还可能被解析到默认角色。

**证据** 网页开关只控制 `syncActivePromptForChat` 是否额外发一次角色更新。正常加载会话仍会调用选择接口，未传开关。服务端 `switchAppChatContext` 的同步参数缺省为真，即使本来就是当前会话，也会执行 `activateForChatBinding`。该操作绑定到 MAIN 核心使用的活动角色管理器。

**建议** 让会话选择与角色同步成为一次具名意图，显式传入是否同步。保留旧调用者的默认兼容语义。服务端只有在选择成功且仍属原请求时才提交角色更新，客户端不再另发竞态写入。产品若希望网页独立选角色，需先单独决定与手机联动的规则。

**验收** 手机角色 A，网页开关关闭后选择绑定 B 的聊天，角色仍 A。打开时选择 B，角色仅切换一次。再测无绑定、群聊、快速 A→B→C 和角色刷新失败。开关文案与最终状态一致。

**位置** `apps/web-chat/src/ui/features/chat/components/ChatHistorySelector.tsx:1382-1405` · `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:822-845,1057-1075,1388-1408` · `apps/web-chat/src/ui/features/chat/util/chatApi.ts:209-213` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:131-138,741-758,2608-2636` · `apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt:53-68`

### BRIDGE-02 · P1 · 条件风险 · 手动更新记忆和总结只读手机当前聊天，网页没有提交操作对象

**影响** 网页还在显示 A，手机已切至 B。此时点“手动更新记忆”或总结可能处理 B，网页只收到成功布尔值。若核心正忙或没有内容，网页也可能收到相同的响应。

**证据** 两个页面动作只发送 POST，无 `chatId`。桥取 MAIN 核心，调用无返回值的手动方法后立即回 `success=true` 及当前聊天 ID。实际逻辑可因已有任务直接返回，也会在新协程里才读当前会话。网页不核对返回目标，只清错误。ID 错配需要有另一处改变了选择，过早报告成功则是接口本身的事实。

**建议** 从点击时固定 `chatId`，有记忆空间与角色影响时一并解析。服务器拒绝不一致或无法操作的对象。区分“已受理”“正在处理”“无需处理”“已完成”“失败”，以任务身份更新进度。新接口兼容既有调用，用户看到明确的目标名。

**验收** 网页 A、手机 B 和两个网页并存，交错切换并触发两个动作。请求和完成都属于 A 或明确拒绝。无消息、忙、摘要被取消、写入失败时不得显示已完成。

**位置** `apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx:144,284-285` · `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1793-1821` · `apps/web-chat/src/ui/features/chat/util/chatApi.ts:356-362` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:131-145,585-604` · `apps/android/src/main/java/com/kiyori/integration/http/bridge/WebChatActionBridge.kt:5-15` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1843-1856,1984-1999`

### BRIDGE-03 · P2 · 条件风险 · 建聊后切换结果被忽略，选择接口的三秒超时不等于选择已停止

**影响** 网页可能看到“切换失败”，几秒后手机又自己切换。新建成功但未选中时，网页仍把它当作当前会话，容易诱发用户重复创建。

**证据** 建聊分支请求设为当前时调用切换函数但忽略布尔结果。切换先调用异步 `core.switchChat`，每 40 ms 看一次当前 ID，最多等 3 秒。委托有自己的互斥、比较后写入和最长 5 秒的投影等待。外层等待超时并未撤销已在服务作用域启动的选择。已成功建聊时重复调用会创建新的记录。

**建议** 复用委托可等待的切换结果，关联请求身份。区分“已创建，但未选中”“正在确认选择”“选择失败”。即使选择失败也要保留已建 ID，用户可以只重试选择。角色激活带上仍有效的条件。

**验收** 在两秒、四秒和真正失败时完成底层选择，核对两端选择与返回字段。快速选三次时旧请求不得覆盖最后意图。已创建记录任何情况下最多一条。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:522-547,741-758,2608-2636,3130` · `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:457-471` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1106-1155` · `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1120-1135,1267-1299`

### BRIDGE-04 · P1 · 条件风险 · 网页删除绕过会话释放流程，锁定后代还可能先停止父会话

**影响** 一棵子智能体会话树中有锁定后代，删除最终被拒绝时，父聊天的输出却已经停了。网页只得到服务器错误，用户不知道应先处理锁定。若没有活跃发送但有手动摘要，删除前也可能漏掉摘要收尾。

**证据** `canDeleteChatHistory` 只检查目标本身。网页只在 MAIN 核心 `activeStreamingChatIds` 包含目标时准备取消，然后直接调用仓储删除。真正的后代锁检查在仓储内较晚进行，返回假被映射为 500。常规委托另有准备、移开当前选择和成功释放会话。常规路径也存在先检查父记录、后检查后代的次序，单纯改用委托不充分。仓储已有事务内二次校验，不应移除。

**建议** 统一删除命令，先给出树级不可删除原因，再以同一会话所有者隔离新提交，停止整轮编排、摘要和涉及的子会话，最后事务重验。允许锁状态改变导致的并发失败，明确告诉调用者是否已停止任务。成功后统一释放服务和统计订阅。

**验收** 锁父、锁孙、无锁、有摘要无流、双窗口重叠和事务提交前锁变化。初始不允许删除时不取消任务。冲突给可理解的错误，成功时无孤立子聊天、无滞留服务，迟到回调不复活已删消息。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:763-792` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2707-2768` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1367-1386` · `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:107-110,163,408-411,549-550` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:492-502`

## 附件从临时上传变成历史数据

### BRIDGE-05 · P1 · 静态确认 · 发送受理前已复制持久文件，忙、拒绝和半途失败缺少回收

**影响** 明确没有被受理的发送也能留下长期文件副本。用户在空间紧张时反复重试，临时上传配额看起来正常，应用数据仍可能增长。此项影响使用后占用，与 APK 下载体积是不同指标。

**证据** 取得租约后，桥先把文件复制到 `filesDir/webchat_turn_attachments`，再等待 `submitUserMessage`。Busy 与 Rejected 返回时只归还租约。复制每项用新 UUID，动手写文件后才登记成功项，异常没有本批文件清单回收。配额只合计上传缓存和预留。合成算例为同一份 10 MiB 文件五次完成复制却均未受理，累计创建约 50 MiB 的副本，未测现场增长或后续系统清理。

**建议** 给每次提交建立临时归属和清单，失败可定向回收本次创建且未被引用的文件。正式交给持久历史时再确认归属。仅凭连接断开或受理超时不能删除已可能被历史引用的文件。异常恢复先校验引用关系，记录残留字节数和最后清理结果。

**验收** 逐项注入拒绝、第二个文件拷贝失败、写中断、同步落盘失败和进程恢复。明确未受理的孤立副本归零，已有历史打开正常。合法重用同一附件时，一个失败请求不能删掉另一个成功请求的内容。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1195-1214,1221-1261,1451-1454` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:147-179,186-196,198-225` · `apps/android/src/test/java/com/kiyori/integration/http/Round3AuditVerificationTest.kt:561-594`

### BRIDGE-06 · P2 · 静态确认 · 中文文件名会被清成扩展名，浏览器临时重命名也不会抵达历史

**影响** “税表.pdf”和“发票.pdf”都会显示为 `.pdf`。预览层可能将第二项临时改为另一个名字，正式用户消息又来自服务器原记录。用户很难向 Agent 指明要读哪一份。底层文件使用不同 UUID，未据此判定发生覆盖。

**证据** 上传入口将非 ASCII 字母、数字和 `._-` 的字符替换成下划线后去掉首尾下划线。`AttachmentInfo.fileName` 与上传响应都使用该结果。浏览器仅对本地数组中重名的 `file_name` 做修改，实际请求只发 ID。最终消息用服务端租约内的附件信息。

**建议** 显示名与磁盘文件名分开。存储使用不透明标识和受控后缀，显示名在不包含路径和控制字符的前提下保留 Unicode。重名序号在服务端确定或在一次发送内按稳定顺序生成，界面、工具描述和历史共用。

**验收** 中文、日文、emoji、复合扩展名、无扩展名、同名不同内容和两个仅中文部分不同的文件。比对选择、上传返回、发送预览、历史和重新打开时的显示与身份。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1106-1134,1145-1152,1274-1281,2933-2937` · `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:277-320,1171-1176,1438-1440` · `apps/android/src/compatibility/java/com/ai/assistance/operit/integrations/http/WebChatModels.kt:397-406,681-688`

### BRIDGE-07 · P2 · 条件风险 · 上传过期对用户不可见，重建缓存索引还会改变文件类型

**影响** 用户上传图片，花较长时间写提示，点击发送才知道附件已过期。进程重建后即使文件还在，也可能以通用二进制类型交付，影响后续按类型展示或处理。

**证据** 生效的共享上传存储使用默认上传期限 30 分钟，消费租约默认 2 小时。桥另有未使用的两小时同名上传期限，容易误读。过期在清理查询时判断。重建索引根据文件名恢复名称和 ID，类型固定 `application/octet-stream`。浏览器上传对象没有到期时间，发送失败前又清空了选择。若消费前文件已经消失，复制函数会把旧附件记录原样带回。

**建议** 只保留一个期限来源，响应提供可供界面提示的到期信息。发送前校验，过期只要求重选对应项并保留正文。重建持久必要的原始显示名、类型和大小，无法读取时明确失败。不可将消失的源文件当作已完成持久交接。

**验收** 使用可控时钟测试期限前后、领取租约后跨期限、进程重启和复制前源文件消失。验证预览和工具获取的 MIME 保持一致，过期提示能定位到具体文件。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:46-52,112-139,155-161,198-225,241-256,263-274` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1196-1205,3136-3141` · `apps/web-chat/src/ui/features/chat/util/chatTypes.ts:226-231` · `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1460-1468`

## 流式终态与性能

### BRIDGE-08 · P1 · 条件风险 · 客户端在受理返回前关闭，迟到的已受理回合可能无人接管

**影响** 网页刚提交就关闭、停止或切换连接，手机端仍可能产生回答或执行任务。用户依据“已停止”重试时，原任务可能仍在。

**证据** SSE 将绑定轮次初始设为 0，直接 `await` 异步提交，取得 Accepted 才写入 ID。关闭和取消只在轮次大于零时发出对应取消。提交对象是独立的 `CompletableDeferred`，实际准备由服务作用域启动。等待者被取消时，没有看到在此入口另外观察迟到回执的逻辑。若核心先完成且成功绑定，则已有精确取消保护。

**建议** 服务持有一个请求身份，提交前登记断连意图。若等待方先离开，仍消费一次最终受理结果。仅对属于该请求的 Accepted 回执执行约定的停止或脱离。让客户端清楚知晓断开连接与确认停止的差别。

**验收** 暂停受理返回，先关闭响应输入，随后依次返回 Accepted、Busy、Rejected。仅本请求已受理的任务才可能被停止，另一个请求不受影响。重复关闭幂等，副本由第 05 项的归属机制决定去留。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1216-1237,1264-1265,1422-1433,1457-1467` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:420-477,481-505` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:18-58`

### BRIDGE-09 · P1 · 静态确认 · 等待超时被当成已向客户端交付终态，后台任务并未据此结束

**影响** 准备时间超过 10 秒，网页收到错误，用户可能重试，服务端当前回合却仍有机会生成。另一个方向，用户取消后的 `Idle` 若到达正常收尾分支，也可能被包装成完成事件。实际能否走该分支取决于流的结束方式。

**证据** 等待流超时或回执给到空流会共享同一分支，除早期 Error 外用同一超时描述。等待终态 30 秒返回空也发送错误。写完错误就设置 `terminalDelivered=true`，关闭时不会再进入取消分支。这两处没有单独结束活跃回合的调用。终态判定只有空和 Error 是特殊情况，其余走 `assistant_done`。取消清理可给回执 Idle。

**建议** 把“传输已结束”和“任务已结束”拆开。区分从未获得流、主动取消、超时未确认、已完成和已失败。若产品规定超时需停止，则仅取消该回执并确认终止，若允许后台继续，应给出可查询身份和准确文案。避免自动重试。

**验收** 取流 9 秒与 11 秒、终态在 30 秒前后、早期停止、流正常关闭但消息落库失败。逐条核验 SSE 事件、后台活跃状态及界面可见结果，客户端不会将未知误认为完成或安全重发。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1301-1324,1370-1427,1457-1467,3131-3134` · `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:811-815,2541-2549` · `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt:38-51` · `apps/web-chat/src/ui/features/chat/util/chatApi.ts:478-485,521-541`

### BRIDGE-10 · P2 · 静态确认 · 历史分页底层失败仍可能得到正常的空页与“没有更早消息”

**影响** 网页用户看到历史为空或已到尽头，无法判断是没有消息，还是读取暂时失败。发送后自动刷新时还会与 WEB-03 的临时气泡残留相互叠加。

**证据** 桥层已有统一异常响应，但最新、较早和较新三种查询在仓储内把普通错误改为空列表，上层继续按列表大小计算分页标志并返回 HTTP 200。与 EXT-10 是同一类读取契约，建议合并修复。

**建议** 给决定历史窗口的路径使用严格读取。读取失败保留当前已显示窗口和游标，提供本页重试。返回可判别的错误，不将内部异常文本直接显示给用户。

**验收** 分别让空聊天、真实最后一页、消息表读取失败、正文引用损坏触发页面请求。两种有效数据状态与技术错误可以明确区分。失败不改变前后游标，恢复后能加载同一页。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:152-164,825-894` · `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4221-4262,4296-4318` · `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:865-872,982-990,1021-1029`

### BRIDGE-11 · P2 · 优化实验 · 每次接口请求扫描所有已登记资源，过期时逐项反向扫描

**影响** 有大量图片、头像和主题资源的会话长期打开，页面刷新、翻页和读取资源都可能承担额外清理开销。暂未测得实际延迟。

**证据** 路由开始即 `cleanupExpiredEntries`，遍历全部登记项，过期项逐个在反向表执行 `removeIf`，还会访问上传配额。若同时过期 K 项、总量 N，反向扫描量最高可随 K×N 增长。保留代际失效校验很重要，不建议为提速放宽有效性。

**建议** 在登记项保存反向键，按键和值条件删除。将清理频率与每次请求解耦并分批处理，访问时仍即时校验有效性。先测 N=100、1000、5000 和批量过期的耗时，再判断是否需要更复杂的到期索引。清理注册元数据不要删除真实用户文件。

**验收** 并发读取同一资源、触发过期与重新登记，同时测 p50、p95、峰值分配、两个索引数量和过期项残留。功能校验先于性能比较，旧登记失效和新登记可用均须保持。

**位置** `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:147-150,167-168,1499-1517,2671-2693,2855-2869,3140` · `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:192-196,241-256`

## 最小跨端验证表

| 测试 | 服务端关键断言 | 浏览器关键断言 |
| --- | --- | --- |
| 晚到的 Accepted | 只有原请求获归属，取消可等待 | 不重复投递，不把断连当取消确认 |
| 上传完成但会话忙 | 没有未归属的持久副本 | 保留正文和仍有效的附件 |
| 更新角色开关关闭 | 不额外改变手机活动角色 | 页面保持原角色，聊天选择正确 |
| 过期文件与中文重名 | 元数据完整，失效可辨别 | 清楚指向要重选的文件 |
| 锁定子智能体后尝试删除 | 初始拒绝不先取消父任务 | 说明锁定范围，不显示通用服务器错误 |
| 手机与网页分别停在 A、B | 记忆与摘要按显式 ID 处理 | 显示目标和实际执行结果 |

未采样真实网络、磁盘、消息记录或设备行为。上述验收均为后续用例设计。
