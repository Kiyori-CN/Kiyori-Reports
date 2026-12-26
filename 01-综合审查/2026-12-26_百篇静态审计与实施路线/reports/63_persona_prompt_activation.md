---
id: "63"
wave: 12
title: "人设、群聊与提示词激活"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/data/preferences/", "apps/android/src/main/java/com/kiyori/feature/chat/", "apps/android/src/main/java/com/kiyori/feature/settings/", "apps/android/src/main/java/com/kiyori/platform/services/", "apps/android/src/main/java/com/kiyori/runtime/chat/", "apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/", "apps/android/src/main/java/com/kiyori/integration/http/", "apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt", "apps/android/src/test/java/com/kiyori/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261218-full", "20261226-wave0-deadcode-arch-docs", "20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 7
  p2: 3
verification_pending_items: 12
---

# 63 人设、群聊与提示词激活

[发现清单](#4-发现清单findings) · [实施顺序](#5-分阶段打磨与重构方案) · [验证](#8-后续实测与-verification_pending-清单) · [源码](#可核验源码摘录)

最值得先核的是**在原对话里切到另一个群后的第一次发送**。群组编排已占用该对话的任务槽，却让历史层异步修改绑定。如果历史层的变更前回调赶在任务释放前执行，就会取消发起改绑的任务。如果改绑提交成功，第二次发送便能绕过这条路径，所以只测连续群聊会漏掉问题。另一个独立分支是空群，设置页允许保存，发送端可能直接按默认单卡提交。

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 与头部 SHA 一致，产品工作树无本轮修改。只静态检查，未构建、运行测试、启动服务、读取个人数据或调用模型。结论覆盖 Android 内置聊天的角色选择、群编排和提示词构造，到模型服务的调用参数为止。所有设备时序、实际请求和升级效果待验。

契约采用 `docs/doc-src/contracts/ai_interaction.md:12` 的群组优先、默认卡可包含未绑定对话及分组操作范围，`docs/doc-src/contracts/ai_execution.md:616,623,626` 的回执、轻量成员和历史删除约束，`docs/doc-src/contracts/product_shell.md:132` 的分区操作，`docs/doc-src/contracts/unified_accounts_and_engines.md:49` 的角色绑定和外部引擎边界。群聊成员、历史文件夹和子智能体是三类对象，不能共用删除或调度规则。

扫描按 `git ls-files -- 'apps/android/src/*.kt'` 建分母，以 `git grep -l -e CharacterGroupCardManager -e CharacterCardManager -e PromptActivationCoordinator -e PromptVersionManager -e ActivePromptManager -e PromptTagManager -e GroupTurnInput HEAD -- 'apps/android/src/*.kt'` 查候选，按文件去重。再以 `historyWithoutCurrentGroupInput`、`prepareConversationHistory`、`switchActiveCharacterTarget`、`runCommittedDestructiveHistoryMutation` 和 `cancelAndWait` 双向追调用。行号从 1 起，主路径以工作树 UTF-8 行对照 HEAD。检索不覆盖动态反射、导入文件历史分布、真实模型内部行为。

| 前置材料 | 已有保护与本次增量 |
| --- | --- |
| `20261218-full` 的 04 群聊、07 WebBridge 和追踪表 | GROUP-01、03、04、05、06、07 和 BRIDGE-01 登记为已修复待验证。保留冻结输入、受理回执、停止、旧格式和同步开关。活动群的二次读取补给 GROUP-01，不另计 F。考察任务登记后反向取消、接管前空群、删除后仍构造对象及 false 的下游动作。 |
| 报告库 `work/20261226-wave0-arch-deadcode-docs/plan.md:2049`、`work/20261226-blueprint-e-perf-apk/blueprint.md:13` | 前者是大文件清单，后者沿用性能批 B03 的文件选择与解析调度。A–E 检索未发现相同激活链工单。此篇不重做体积清理、导入耗时或市场来源审核。 |
| [46 的归并](46_synthesis_dedup_and_conflict_resolution.md)、[48 的限制](48_synthesis_redlines_and_compatibility_audit.md)、[50 的写集](50_synthesis_execution_work_orders.md) | F18-01/G135/W057 管头像像素，F15-02/G114/W052 管可见期，F19-04/G146、F28-01/G213、F28-03/G215 归 W020，F24-02/G186/W031 管上传。只交接相同文件的差异和断言。24 的文件清单及 34 的异常清单不证明角色绑定有效。 |
| 本批分界 | 61 负责历史归档与还原，62 负责附件和引用，64 负责请求并发和配置，69 负责工具审批。73 插件仅核已有元数据边界，75 市场仅核导入后引用。这里单列角色对象和标签在请求中的一致性，保护原媒体、队列和模型所有者。 |

## 2. 现状量化画像与热点分布

3,891 份 Kotlin 文件全部做上述字面检索。main 2,433 中命中 50，compatibility 215 中命中 2，test 1,183 中命中 3，androidTest 60 中命中 0，共 55。其余 3,836 份没有这七个字串，包含仅使用函数名的调用点和测试。55 份按路径筛选，七个指定文件全部核到相关函数，其他文件按链路阅读，未逐行审完 55 份。main 命中分布为 app 1、data 11、feature 25、integration 3、platform 4、runtime 6。命中数不能替代执行覆盖率。

| 关键文件 | 行数 | 状态与热点 |
| --- | ---: | --- |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt` | 1,352 | 84–108 目录与单卡投影，231–412 创建、更新、删除与激活，415–503 拼接和初始化，632–740、1064–1143 导入导出，1300–1333 清理与迁移 |
| `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt` | 437 | 64–175 群列表、单群、活动 ID，205–244 复制和归一化，313 行后头像仅交叉核对 |
| `apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt` | 237 | 43–80 全量和按 ID 读取，118–158 修改、删除和逐项查询，188–216 旧内置清理 |
| `apps/android/src/main/java/com/kiyori/data/preferences/PromptVersionManager.kt` | 93 | 25–54 注册与回调，58–84 默认匹配与版本写入。全仓 `git grep -n PromptVersionManager HEAD -- '*.kt'` 仅第 9 行声明 |
| `apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt` | 87 | 15–27 群优先投影，31–67 串行激活和名称解析，70–74 单卡消费者所需的默认 ID |
| `apps/android/src/main/java/com/kiyori/data/preferences/PromptActivationCoordinator.kt` | 38 | 15–33 递增请求序号、互斥、取消及部分写入语义 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/GroupTurnInput.kt` | 15 | 6–15 按发送者、时间戳、正文剔除本次已持久化输入 |
| 合计 | 2,259 | 六个偏好管理文件和一个群输入函数，含注释与空行。未把调用方计入行数。 |

### 2.1 从开关追到模型调用

1. `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:605-632,662-690,940-943,1532-1535` 默认两项自动切换关闭，历史默认按文件夹。`apps/android/src/main/java/com/kiyori/feature/chat/components/CharacterSelectorPanel.kt:289-294,314` 上报群或卡的 ID。`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1045-1069,1077-1128` 按开关决定是否同步选聊天，反向同步带当前会话检查。群查 ID，卡查名称，默认卡还能匹配无绑定记录。
2. `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2601-2624` 冻结正文、附件、回复与引擎选择，`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1886-1897` 手动提交明确优先活动卡。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:110-122,638-651,1282-1306,1637-1655,2079-2099` 未把活动人设纳入同一份输入。仅持久化、启用编排的普通 CHAT 且无续聊、跳摘要、显式人物、代理等排除条件才进入群判断，冻结提交特判覆盖参数。非手动定向请求优先显式 ID，再按聊天绑定或既有活动规则解析。
3. `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1390-1458,1479-1506,2290-2318` 读角色模型和记忆覆盖，`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2015-2017,2225-2250` 取角色资料并调用 `AIMessageManager`。`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:524-555` 把角色 ID、群提示、模型和记忆参数交给兼容入口。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:1485-1517,3489-3515` 普通路径选模型快照后准备历史，独立 reviewGate 分支另走固定输入。
4. `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:628-665,669-691,718-752,791-795,827-832` 在有效历史没有 SYSTEM 时按传入 ID 重建人设。代理名称另解，用户资料仍来自单独文档。`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:415-461` 顺次拼设定、VOICE 或 CHAT 补充、去重标签、非空高级文本。标签持久化为集合，不能把导入顺序当作稳定排序契约。历史已有 SYSTEM 时跳过这段追加。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:1589-1628,1660-1669` 在钩子和最终处理之后把 `requestHistory` 交给服务，验收以此处实参为准，不用预览、统计估算或选择器截图代替。
5. `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:2207-2225` 旧自动续聊先核待续身份，携原角色及覆盖参数再入，不会因选择器切卡就无条件改用新 ID。`apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ActivePromptHookMetadata.kt:29-53,60-65` 元数据优先持久群，再看显式卡、绑定名、活动态。群身份与本次说话者 ID 可以不同。沿用这一边界，不以插件展示名判定模型收到的卡。

### 2.2 群聊顺序与首条输入的反证

设置页 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:2689-2699,2835-2838,2894-2895,2934-2944` 排除已选卡，添加或移除后重编号。群管理器 227–244 行滤空、稳定按 `orderIndex` 排序并压成连续下标。旧数据中的重复 ID 未在这一层去重。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:251-270,317-348,1770-1801,1849-1894,2006-2041` 用顺序生成候选，解析优先 ID，名字必须唯一。每轮以计划顺序保留同 ID 首项，再筛 `speak`，跨轮可复用。空轮、全静默、超限和全部非法有独立分支，混合有效与非法时可保留有效项。不能把名册下标当成强制发言次序。

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1736-1759,1870-1894,1914-1959` 先记录用户消息，首个实际提交成员带 `persistedGroupInput`，受理后才清待首发标志；后继成员续聊并保留原输入。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1863-1866,2056-2062` 在组装时剔除当前输入，`apps/android/src/main/java/com/kiyori/platform/services/core/GroupTurnInput.kt:10-14` 用三字段匹配，空输入直接返回，完全相同的多条会一并过滤。默认消息时间戳由 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ChatMessage.kt:10-13` 分配，未证实正常写入会产生重复三元组，故只列验证。每名成员等待自己的终态，超时、失败、取消均有中止保护。

## 3. 制度性与根因诊断

**同一 chatId 下面有不同发起者。** 用户改绑应停止旧执行，已取得编排资格的任务为本轮落绑定却复用了相同入口。外层只看 chatId，无法区分这两个意图。修复需要精确到任务所有者及提交时点，不放宽外部删除的约束。

**一个对象有目录、单项键和历史名称三种证据。** 群和标签引用 ID，旧聊天和旧消息可能只有显示名。字段缺失时构造的展示对象、首个同名匹配与空集合均不足以证明可执行身份。读失败和已删除尤其不能用于同一种永久清理。

**版本含义要分开。** `apps/android/src/main/java/com/kiyori/data/preferences/PromptVersionManager.kt:58-84` 将空白或已知默认视作可更新，以最大版本和内容决定写入，甚至使用版本不等判断。当前没有找到 Kotlin 生产调用，不据此认定用户文本已被覆盖。真实启动为 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:523-527` 异步初始化，设置页 `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:646-647` 亦会进入。`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:465-503,537-554` 仅空目录安装默认卡，清历史内置标签、过滤引用、迁旧字段，再调用 `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardDefaultsMigration.kt:14-24` 对默认卡语音做换行归一及首尾去空白后核两种旧文本摘要。显式空语音保留。卡备份的 schema/version、酒馆元数据和运行时请求修订彼此独立，不能把任一数字充作激活代际。`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:700-737,1119-1143` 按内容复用标签、按映射换 ID，未映射保留原 ID。`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsTagComponents.kt:394-426` 独立标签导入按小写名称更新，命中既有 ID 后，所有绑定卡的后续新请求都会看到新内容。

**旧请求持有 ID，正文存在更晚的读取点。** 切换到另一张卡与改写同一张卡是两条路径。前者已有显式 ID 保护，后者需贯穿模型覆盖、名称、标签正文与最终历史。模型快照、角色更新时间、激活序号都不能单独说明标签集合处于同一版本。权限仍由实时授权方决定，冻结人设不冻结已经撤销的权限。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F63-01 | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:176-198,497,1314-1342,1690-1695`、`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:122-138,1709-1731`、`apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:303-320` | 当前聊天未绑定或绑定另一群，首发时改绑回调可能取消发起编排，绑定仍可能落库 | 内部提交复用外部破坏性变更 | 高 | 需兼容设计 |
| F63-02 | P1 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:2928-2945`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1297-1307,1364-1373,1390-1397`、`apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt:70-74` | 选中空群或群数据缺失，手动普通 CHAT 可能走默认单卡请求，用户看到的目标与实际不同 | 群不可用和未选择群共用落点 | 中 | 需兼容设计 |
| F63-03 | P1 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:162-188,327-382`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1770-1776,1858-1882,2036-2041` | 群引用已删 ID 时仍能构造空设定卡；计划点到它可能以原 ID 和缺省字段发言 | 单项投影未验证目录成员 | 中 | 需兼容设计 |
| F63-04 | P1 | `apps/android/src/main/java/com/kiyori/data/preferences/PromptActivationCoordinator.kt:15-33`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1045-1059,1077-1103`、`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2756-2765` | 旧激活被取代后仍可切聊天或创建聊天，Web 也可能在同步未完成时报告切换成功 | 未消费激活结果，后续动作缺资格校验 | 中 | 需兼容设计 |
| F63-05 | P1 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:806-809`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:662-675,960-998`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:680-706,781-793` | 同名、改名或删除后重生成旧回复，可能用另一张卡的设定、模型和记忆绑定 | 历史显示名被当作唯一身份 | 中 | 需兼容设计 |
| F63-06 | P1 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1398-1434,1490-1505,2290-2293`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:682-691,725-734`、`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:420-429` | 同卡编辑跨过准入，旧模型与记忆覆盖可能搭配新设定；多标签还可跨次读取 | 持有角色 ID，未持有同版请求输入 | 高 | 需兼容设计 |
| F63-07 | P1 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:495-501,1300-1313`、`apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:149-158` | 初始化以过期或不完整的标签清单过滤较新的卡，可能永久删去仍有效的引用 | 跨存储清理缺少一致读取和写前确认 | 中 | 需兼容设计 |
| F63-08 | P2 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:105-117,205-218`、`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:276-285`、`apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt:15-25,34-45` | 新建或复制写入活动键时可让两键并存，群投影优先，隐藏卡仍供单卡消费者读取 | 创建附带激活绕过统一协调器 | 中 | 需兼容设计 |
| F63-09 | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsTagComponents.kt:376-381,405-416`、`apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:55-73,118-146`、`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:420-429,448-452` | 删除后迟到的更新可重新写出无目录标签，旧卡仍可能拼入其正文 | 更新与按 ID 读取均缺存在性约束 | 中 | 需兼容设计 |
| F63-10 | P2 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:1315-1331`、`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardDefaultsMigration.kt:14-24` | 旧补充字段和显式空 CHAT 共存时，迁移会恢复旧内容并删除旧键 | CHAT 把空值与缺键合并，VOICE 已区分 | 低 | 需兼容设计 |

### 4.1 触发条件、反证与处置边界

**F63-01。** `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:625-632,677-690` 与 `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1051-1058` 允许保留当前非空 chatId。取 A 原绑定 G1，选 G2，保持自动切聊天关闭，等待激活成功再手动发普通文本。此处无须快速连点。编排把自身 Job 登在 A 上，发现 G1 与 G2 不同，调用 `updateChatCharacterBinding`。该函数在服务作用域另起协程，先走 `prepareChatForDestructiveMutation`，同一服务已把它接回 `groupJobs.cancelAndWait(A)`。若此时编排仍占槽，取消命中本轮。独立协程可以等清理后继续写绑定，不能将其描述为同一协程等待自身的必然死锁。回调在 1736 行资格检查前或 1740 行用户消息写入后运行，分别核未记录和已记录分支。若原绑定同群则不调用，调度晚于释放也未必取消本轮。`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4591-4604` 已有单聊天写锁，但在回调之后才使用。63-C 处理发起者识别，不能通过关掉外部取消来解决。

**F63-02。** `apps/android/src/main/java/com/kiyori/feature/chat/components/CharacterSelectorPanel.kt:289-294` 可选列表群，保存仅限名称非空、非忙，成员可空。让当前聊天已绑定同一个空群，排除 F63-01。`shouldRunGroupOrchestration` 可为真，只有群对象存在且有非空 ID 时才走接管和 return。否则继续普通发送，手动优先活动，群被 `resolveActiveCardIdForSend` 映为 `default_character`。其余引擎、输入、受理条件仍可能阻止请求。旧 GROUP-03 已保护接管后的异常，本项只改接管之前。群选中后第一次判断和 `resolveTargetGroupForChat` 再次读取之间切到另一群也可换目标，属 GROUP-01 补证。63-C 仅在已经识别为群意图时明确拒绝无效目标，保留语音及显式单卡路径。

**F63-03。** 在 G 的有序名册 [A,B] 中删除 B，群本身仍在。`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:759-767,2870-2873` 仅引导历史管理，名册无法解名时显示 ID。规划前 `getCharacterCard` 缺项仍返回 id=B、展示名默认、设定空的对象，`getOrNull()` 只能识别异常。规划器候选和可接受 ID 仍含 B，成员提交前再次查同一函数也可能成功。这不同于真正的默认卡，后者有自己的 ID 与已保存正文。规划后删除亦需验证。63-A 提供基于同份目录的强类型读取，63-C 在首次写入前和每名提交前校验；失效后只终止剩余工作，不能重放已记录输入。

**F63-04。** 激活修订在获得锁前递增，前一写者可能只写完一个存储便返回 false。开启自动切聊天，快速选 A、B；若 A 正在等主题切换，A 的 false 仍接 `autoSwitchChatForCharacterTarget(A)`，可切至 A 最近聊天或新建。即便返回 true，查最近聊天时也可能被 B 取代。逆向 `stillValid` 只保护聊天触发角色同步。`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:807,2741-2765` 现已读同步开关，但入口序号检查在激活之前。`apps/android/src/main/java/com/kiyori/integration/http/bridge/WebChatManagementBridge.kt:45-58` 更新绑定后也仅先看一次当前聊天。保留已提交的绑定与开关关闭语义。63-B 分别处理绑定结果、激活结果及后续导航资格。

**F63-05。** 两次复制同一张卡可能产生相同后缀名称；历史按名称保存的记录无法指出究竟是哪张。不同群同名也会触及全局首项查找。对旧 AI 消息重生成时优先用消息的角色名查全卡，未把候选限于群成员，查不到时再回落到会话或活动目标。卡改名仅触发管理提示，`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistoryGovernance.kt:54-65` 按群 ID 优先检查缺失，并不能消除同名歧义。`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4791-4794` 有独立名称迁移能力，不表示保存卡便自动迁移所有记录。63-A/C 对有明确历史名但无法唯一定位的调用返回冲突。完全没有历史绑定时仍沿用原默认规则，不批量重命名、删聊天或猜测旧名字。

**F63-06。** 单卡 A 在 t0 绑定模型 M1、记忆 P1、正文 C1、标签 T1。固定覆盖解析后、`ConversationService` 构造新 SYSTEM 之前保存同 ID 的 M2/P2/C2/T2。旧轮可能携 M1/P1 和 C2/T2；仅将选择器改成 B 且 A 未编辑，显式 A ID 的正常路径仍读 A。标签编辑本身不更新卡时间。群计划阶段第 1770 行取一次成员卡，第 1859 行再取，可能使旧名册与更新后的说话者不一致。63-C/D 需以本轮快照决定名称和正文。新一轮从当前状态重新取样。已含 SYSTEM 的历史按原规则保留；未核准的身份变更或删除应在下一次尚未发送的提交前停止。

**F63-07。** 初始化取标签目录 T0。在另一入口创建 T 并把 T 附到卡后，再让清理进入卡的 `dataStore.edit`，新引用不属于 T0，差集直接写回。即使没有并发，逐项读取在只有某一项抛普通异常时也会把该项略过。`apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:47-52` 已提供一次读取的全量流，但当前清理走另一条路径。取消可阻止后续挂起操作，不能断言每次取消都会误删。63-A 应使清理只处理可证明删除的对象，禁止把读取失败当删除确认。

**F63-08。** 激活卡 A 后群活动键为空，创建 G 或复制已有群会先写群键，A 未清。反向在群下创建卡也可能补卡键，群仍优先。`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:99-105,1264-1269,1341-1346` 有直接读卡活动流的保存入口，是否在冲突窗口实际写入另验。正常显式切换会清相反键，创建时缺少这一步。63-A/B 保留既有首次创建时可见目标和群优先次序，统一决定目标，不擅改产品的自动激活策略。

**F63-09。** `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:554-561,726-735,871-877` 有导入、编辑、删除路径。以导入建立名称映射后另一操作先删 T 为条件，旧映射更新只重写键，不恢复目录。列表流不显示 T，但旧卡引用在下次清理前仍按 ID 查正文。没有迟到更新时删除会清字段，缺值为空，不会凭空出现旧正文。63-A 在同一 edit 内拒绝已删 ID 更新，并让请求只能读取有效目录。

**F63-10。** 升级或恢复副本同时有旧 `other_content` 与空 `other_content_chat` 时才触发，只有新键或非空新值不会覆盖。空语音、旧中英文默认语音和自定义卡另有保护。没有历史样本证明混合键的实际数量。63-A 应先保护显式空和原副本，不能运行通用版本更新器去推断旧卡是否由用户编辑。

## 5. 分阶段打磨与重构方案

工单按物理文件互斥。表中列有既有 W 的文件，提交与回滚全部由该 W 原负责人合并，63 只提供列出的差异和断言。未标 W 的文件由本单唯一负责人持有。每一阶段先交测试和反例，再替换调用，最后清除该路径过时的内部写法。后继阶段若要求改动上一阶段文件，由原负责人追加同一工单，不另开写者。

### 5.1 第一阶段，先核身份和历史数据

| 工单与唯一负责人 | 互斥写集 | 交付、回滚与验证 |
| --- | --- | --- |
| 63-A 角色卡与标签维护者 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt`、`apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt`、拟新增 `apps/android/src/test/java/com/kiyori/data/preferences/PersonaCatalogConsistencyTest.kt` | F63-03、05、06、07、08、09、10。补目录强校验、单次标签读取、精确缺键迁移和创建后协调调用。V63-03、05–10。若引用差异不符，停清理、保留原偏好副本，撤新读端后再撤内部接口。 |
| 63-B 激活协调维护者 | `apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt`、`apps/android/src/main/java/com/kiyori/data/preferences/PromptActivationCoordinator.kt`、拟新增 `apps/android/src/test/java/com/kiyori/data/preferences/PromptActivationOutcomeTest.kt` | F63-04、08。激活完成后提供仍可检查的内部修订，兼容原 Boolean 入口。V63-04、08。先回退消费端，再撤修订检查，保留原序列化和取消传播。 |
| 63-B 的 W057 接线，原图像单负责人 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt` | F63-02、03、08。仅接创建与激活结果、无效引用的既有错误通道。V63-02、03、08。头像、导入 IO 同文件串行重定位，只撤本次业务差异。 |
| 63-B 的 W031 接线，原 Web 桥负责人 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt` | F63-04，V63-04。将切换序号和当前聊天条件带入激活并消费结果，保留协议和独立上传租约。回退该调用端。 |
| 63-B 的绑定适配，Web 聊天管理维护者 | `apps/android/src/main/java/com/kiyori/integration/http/bridge/WebChatManagementBridge.kt` | F63-04，V63-04。绑定提交和当前提示词同步分别确认，失效时不重复改绑。回退同步判断，不删除已提交绑定。 |

63-A 在一次卡偏好读取内先查目录再解字段，按 ID 返回 `Present / Missing / ReadFailed`，按名称另有 `Ambiguous`。默认卡必须完成真实初始化；不靠构造同名空对象代替。群先限定候选 ID，唯一名称方可自动解析。旧只有显示名且改名后又被另一卡占用的输入无法仅凭现有数据证明原身份，测试应标明这一兼容上限，禁止猜测迁移。保留原显示读取接口，执行读取显式失败。

标签清理优先改为先在一次卡读取固定候选附着集，再一次读取标签目录，只有确认目录快照完整且写回时该卡的原附着集仍相等才可剔除已确认失效的 ID。并发创建、导入和清理共用现有管理器内的短临界区，统一加锁次序，禁止跨网络、主题、回调持锁；失败则不写。更新标签在原 edit 检查目录，读标签以单次目录投影按原卡记录的 ID 顺序映射，不能改按标签更新时间排序。旧 CHAT 仅在 `!contains(chatKey)` 时迁入；混合键有冲突留原副本，迁移不冒充用户编辑。VOICE 继续走现有摘要白名单。

63-B 在原互斥区内验目录及请求资格。新建对象先完成原数据与绑定写入，再按原可见优先级决定是否需激活；新显式选择已发生则旧创建不再改目标。群在前、卡在后、两者皆空时默认卡的历史读法不变。若写到一半失败，向调用方返回未完成并重新读取两键，不伪造跨库原子性，不覆盖更晚选择。观察者读取和后续点击需区分“查到当前值”和“本次选择仍获准执行后续动作”。

### 5.2 第二阶段，统一群意图和会话提交

| 工单与唯一负责人 | 互斥写集 | 交付、回滚与验证 |
| --- | --- | --- |
| 63-C 消息协调维护者 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt`、`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt`、拟新增 `apps/android/src/test/java/com/kiyori/platform/services/core/GroupPersonaAdmissionTest.kt` | F63-01、02、03、05、06，V63-01、02、03、05、06、11。明确分流、先核名册、等待绑定、拒绝失效身份。回退时排空本轮、成对撤协调与绑定接线，保留用户输入和原外部取消。 |
| 63-C 的 W052 接线，原聊天界面负责人 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | F63-04、06 与 GROUP-01 补证，V63-04、06、11。传本次选择标识并验证后续导航，保留可见期约束。只撤角色接线，不能回退其他草稿改动。 |

将手动输入选择冻结为 `Single(id) / Group(id)` 和原协调器修订，在原 `FrozenComposerSubmission` 增加内部参数。队列按既有执行时点捕获，未定义的旧入口仍依原规则取样一次。`resolveSendTarget` 仅返回 `Single / ReadyGroup / Rejected`，不再以 null 表示已选群不可用。群成员按有序名单核目录和唯一性，显式拒绝空群、无效成员或存储读失败。名单内容与参与者名称发给规划器前取自同一快照，计划后及轮间只复核身份有效性，不能把换名后的另一个人插入旧计划。

63-C 在原 `GroupOrchestrationJobs` 占槽后调用可等待的内部 `bindForGroupTurn(chatId, expectedBinding, target, stillOwner)`。由 `ChatHistoryDelegate` 在原聊天互斥边界核持久绑定、任务资格及老值，委托原 `ChatHistoryManager` 写一次，回读确认后更新已有投影，再准许记录消息。内部提交限定为已经占槽且无冲突执行的该任务，仅排除该任务自身的取消。其他编辑、清空、外部改绑仍经原破坏性钩子，冲突先终止本轮。不能拿着历史锁等待被取消任务结束。若现有锁无法排除其他入口在比较与写入之间修改，交 W030 为 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` 在原 `chatMutex` 内合并预期值比较，63 不写该文件。未确认时不得继续规划或重试。已落消息保留，禁止自动重发。W052 在 false 立即退出，获取最近聊天后以及创建或切换前复核同一选择修订，已过期导航不执行。

### 5.3 第三阶段，核到最终请求与旧回合

| 工单与唯一负责人 | 互斥写集 | 交付、回滚与验证 |
| --- | --- | --- |
| 63-D 的 W020 接线，原回合提交负责人 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | F63-06，V63-06、11、12。回合状态携带 63-C 交付的只读角色输入，首条群输入与成员回执不变。撤单次传递，保留终态提交保护。 |
| 63-D 请求组装维护者 | `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt`、拟新增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/PersonaRequestProjectionTest.kt`、`apps/android/src/androidTest/java/com/kiyori/platform/services/core/PersonaSwitchRequestTest.kt` | F63-06 及全链回归，V63-06、11、12。组装器从请求取值，最终服务边界核合成标志。若透传失败，停止推广并按请求组装、传递、取样的反序撤销，不回退已提交的聊天。 |

63-A 取一次角色对象与一次完整标签投影，验证读取前后同一角色字段未变化，63-C 用它同时生成模型覆盖、记忆绑定、姓名和对应功能的合成文本。可用内部不可变值 `PersonaInput(chatId, turnId, cardId, roleName, function, intro, bindings)`，只存本次内存。对同一群编排保留已核的成员资料并给每次发言独立回执。旧轮继续使用旧资料，删除、权限收紧和任务失效仍需拦截新提交。

兼容 `EnhancedAIService` 只读。候选实现为在 `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:125,524-555` 给本次 `shareRevisable` 的收集作用域附加只读协程上下文元素，沿原 Job 和调度器传给 `ConversationService`，按聊天、回合来源、角色、功能核实。只在调用处使用 `withContext` 不足以覆盖另一个作用域的延迟收集。先以 V63-12 验证上下文跨收集、调度和并行回合的可用性与隔离，再允许接线。若无法可靠透传则阻断该方案，不借助全局当前卡、可变静态表或改兼容类补洞。已有 SYSTEM、估算、独立评审与轻量成员路径分别保留原语义。身份有效性和工具授权由原调用方实时校验，不把快照当授权凭据。

## 6. 兼容性、风险与红线核对表

| 对照 | 必须保持 | 停止条件 |
| --- | --- | --- |
| R48-01、05 | 自有 APK 0.1.0/1、库 0.1.0，com.kiyori 与 com.ai.assistance.operit 命名空间、兼容类、历史路由、Web 请求默认、AIDL/JNI、ToolPkg/MCP、市场兼容值不变 | 需修改兼容文件、协议或外部引擎可见角色字段时停止 |
| R48-02、03 | 活动目标由既有 ActivePromptManager 协调，目录归原偏好管理器，聊天持久化归原仓库，回执归原提交方。单聊未绑定沿用默认，群成员不是子智能体 | 旧代能导航、旧请求改新状态、失败换卡继续、未知结果重发、权限被快照放宽时停止 |
| R48-04、07 | reader 不反依赖 app，Nightmare 原执行器与命名空间、webtoapp:shell 独立和上游来源锁、terminal 父仓引用、离线能力及许可保留 | 触及受保护来源、以本机忽略输入缺失作缺陷或要求运行时联网时停止 |
| R48-06 | 角色、群、标签原键及格式，历史名称和群 ID、Room、ObjectBox 版本和 UID 备份、旧卡数组与封装、原数据副本和恢复记录均保留 | 需要清库、把空值当未配置、把暂时缺失当永久删除或未验重开时拒绝放行 |
| R48-08–10 | 双语 README、历史证据与来源说明冻结。只保留合成断言计数，按既有写锁重定位。本次无权限扩大、无代码交付 | 记录角色原文、私有记忆、凭据或真实会话，改旧证据或出现并行写者时停止 |

## 7. 防退化制度与自动化守卫设计

1. 在原 app 测试源集按管理器、协调器、组装器分层。内存夹具记录 `selected → admitted → bound → planned → submitted → settled` 阶段及匿名序号。用门闩切换提交次序，不依赖休眠。外部删除应取消当前群，内部合法改绑不应取消发起者，同一 chat 结束前不得释放给下一轮，另一 chat 不受影响。
2. 迁移前后对合成偏好比较键集合、非目标字段、引用和重开结果。缺键、空串、纯空白、旧中英文、仅换行变化、自定义、重复运行分格。让读异常和新增绑定落在清理窗口，断言未经确认的删除数为零。卡表更新时间不充作标签版本。
3. 同一输入分别观察选择器、实际成员列表、请求模型和最终 `requestHistory` 的合成标记。测试替身在服务调用入口截获后内存断言，不输出正文。旧轮与下一轮各一次，拒绝为零次，群规划独立计数。保留已有 SYSTEM 和人设缺省正例。将默认角色与错误 ID 拼出的空对象分开断言。
4. 合入时按 50 的规范路径唯一写者检查，保护树零差异。先跑相关已有测试及新增反例，旧实现应在对应断言失败，再验修改。本次审计未运行项目脚本、构建或设备用例。JVM 通过只表示合成逻辑通过，设备与恢复副本须另证。

## 8. 后续实测与 `verification_pending` 清单

下列命令均为未来建议，前提是另行获准在产品根、完整 Android 工具链和本机依赖下执行。63-A/B/C/D 所列五个新增 Test 文件当前均不存在，含这些类的命令须先完成对应工单及夹具。设备测试另需隔离的 Debug 设备、受控本地服务替身、合成资料与可回滚的升级副本。`apps/android/build.gradle.kts:509,1721-1723,1764-1770` 已配置 AndroidJUnitRunner 与测试依赖。

| 单元 | 状态 | 前提、工单与建议命令 | 样本、通过和失败标准 |
| --- | --- | --- | --- |
| V63-01 | verification_pending | F63-01，63-C 接齐服务前置钩子后 `.\gradlew.bat :app:testDebugUnitTest --tests "*GroupPersonaAdmissionTest" --tests "*MessageCoordinationDelegatePureLogicTest"` | A 无绑定、G1→G2、G2→G2；改绑前后各暂停一次。首发绑定确认一次、用户输入一条且本轮不自取消。外部清空反而必须取消。未确认便规划或清空后再投递即失败。 |
| V63-02 | verification_pending | F63-02，63-C/W057 接好选择器后 `.\gradlew.bat :app:testDebugUnitTest --tests "*GroupPersonaAdmissionTest"` | 已绑定空群、缺群、有效群、未绑定默认卡。前两项拒绝且保留输入，模型和规划调用均为零。有效群按计划，单卡照发。出现默认替发即失败。 |
| V63-03 | verification_pending | F63-03，63-A/C 完成目录夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PersonaCatalogConsistencyTest" --tests "*GroupPersonaAdmissionTest"` | A、B 名册，发送前删 B 或 A 完成后删 B。前者无写入，后者保留已完成部分，均无 B 请求。真实默认卡正常。出现已删 ID 的缺省角色即失败。 |
| V63-04 | verification_pending | F63-04，63-B、W052、W031 接入两端后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PromptActivationOutcomeTest"` | 在主题写后和查最近聊天时挂起 A，再选 B；另测 Web 同步开启与关闭各一次。旧代无新建或导航，false 不宣称同步成功，关闭时无激活。迟到切回 A 即失败。 |
| V63-05 | verification_pending | F63-05，63-A/C 具备旧消息夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*GroupPersonaAdmissionTest"` | 复制同名卡、群内唯一群外同名、改名后旧名缺失、无绑定历史。唯一匹配用指定卡，歧义和明确缺失拒绝，无绑定按原默认。首项误选或改历史即失败。 |
| V63-06 | verification_pending | F63-06，63-A/C/D、W020 接齐后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PersonaRequestProjectionTest"` | A 的 M1/P1/C1/T1 受理后同 ID 换为第二版，再切 B。旧轮仅见第一版，新发 A 仅见第二版，新发 B 仅见 B。混版、重复 SYSTEM 或把 VOICE 补充送到 CHAT 即失败。 |
| V63-07 | verification_pending | F63-07，63-A 提供可挂起清理后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PersonaCatalogConsistencyTest"` | 取目录后新建并绑定 T，另注入单项读错及真正旧系统标签。新 T 与无法核实的引用保持，确认删除项按原规则清理，重开一致。部分读取触发永久差集即失败。 |
| V63-08 | verification_pending | F63-08，63-A/B、W057 完成创建接线后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PromptActivationOutcomeTest"` | 卡下建群、群下建卡、复制群及创建中显式换卡。保留原可见优先级，新显式意图胜出。成功后相反键残留、旧创建抢占或失败虚报完成即失败。 |
| V63-09 | verification_pending | F63-09，63-A 提供目录快照后 `.\gradlew.bat :app:testDebugUnitTest --tests "*PersonaCatalogConsistencyTest"` | 读同名导入映射后删 T，再提交更新。过时更新失败、目录和请求均无 T，正常标签改名仍通过 ID 相连。目录无 T 而请求出现 T 即失败。 |
| V63-10 | verification_pending | F63-10，63-A 新例和已有语音夹具就绪后 `.\gradlew.bat :app:testDebugUnitTest --tests "*CharacterCardDefaultsMigrationTest" --tests "*PersonaCatalogConsistencyTest"` | 缺 CHAT、显式空、非空、混合旧键及双语旧语音。只有应迁入的字段改变，第二次运行无差异。恢复空值、覆盖自定义或改模型即失败。 |
| V63-11 | verification_pending | F63-01、02、03、06 与 GROUP-01 补证，63-C 以现有用例作对照 `.\gradlew.bat :app:testDebugUnitTest --tests "*GroupTurnInputTest" --tests "*Wave5GroupAndExternalHardeningTest" --tests "*GroupPersonaAdmissionTest"` | 候选 A、B，计划 B、A、下一轮 B，另测中间停止、空轮、同文异时及超限。首名只收一份当前输入，后继历史保留，停止后零新增。按名册强排、错删异时消息或重复提交即失败。 |
| V63-12 | verification_pending | F63-01 至 10 联验，63-D 和各原 W 落地后 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.services.core.PersonaSwitchRequestTest` | 冷启动旧副本、两聊天交错、单卡换群、同卡编辑、跨作用域后再开新轮。驱动真实发送链至本地替身，分别核绑定、正文标记、模型覆盖和回执。每轮独立、无旧代回写、重开不丢有效引用才通过。上下文丢失、身份错投或未覆盖实际调用均不得放行。 |

### 可核验源码摘录

#### F63-01 · AIChatScreen 的 autoSwitchChatOnCharacterSelect

`apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:629-632`

```kotlin
    var autoSwitchChatOnCharacterSelect by rememberLocal(
        "chat_history_auto_switch_chat_on_character_select",
        false
    )
```

默认关闭。当前聊天有 ID 时，在选择器切群不要求同时切到已绑定该群的另一聊天。

#### F63-01 · orchestrateGroupConversation 的 existingBinding

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1690-1695`

```kotlin
        val existingBinding = chatHistoryDelegate.chatHistories.value
            .firstOrNull { it.id == chatId }
            ?.characterGroupId
        if (existingBinding != group.id) {
            chatHistoryDelegate.updateChatCharacterBinding(chatId, null, group.id)
        }
```

编排已经登记。已有绑定不同或未查到时才发起改绑，同群是必要对照。

#### F63-01 · ChatHistoryDelegate.updateChatCharacterBinding

`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:1714-1716`

```kotlin
        coroutineScope.launch {
            runCommittedDestructiveHistoryMutation(chatId) {
                chatHistoryManager.updateChatCharacterBinding(chatId, characterCardName, characterGroupId)
```

改绑另起协程，经破坏性历史变更分支后才进入仓库。调用返回不足以证明数据库已确认。

#### F63-01 · ChatServiceCore 的 setBeforeDestructiveHistoryMutation

`apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:316-320`

```kotlin
        chatHistoryDelegate.setBeforeDestructiveHistoryMutation { chatId ->
            messageCoordinationDelegate.cancelGroupOrchestrationForDestructiveMutation(chatId)
            messageCoordinationDelegate.cancelSummaryForDestructiveMutation(chatId)
            messageProcessingDelegate.cancelMessageForDestructiveMutation(chatId)
        }
```

历史变更前会尝试停止同一聊天的群任务。任务尚在槽内时可能命中本次改绑的发起者，外部删除仍须保留这一保护。

#### F63-01 · GroupOrchestrationJobs.cancelAndWait

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:177-180`

```kotlin
    fun isCurrent(chatId: String, owner: Job): Boolean = owners[chatId] === owner && owner.isActive
    fun release(chatId: String, owner: Job) { owners.remove(chatId, owner) }
    fun cancel(chatId: String) { owners[chatId]?.cancel() }
    suspend fun cancelAndWait(chatId: String) { owners[chatId]?.cancelAndJoin() }
```

判断当前性和释放可指定 owner，取消则只按 chatId 取槽。复核时要控制回调与任务释放的先后。

#### F63-02 · 群编辑按钮的 enabled

`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:2928-2932`

```kotlin
                    Button(
                        enabled = !busy && nameEditor.text.isNotBlank(),
                        onClick = {
                            val normalizedName = nameEditor.text.trim()
                            if (normalizedName.isBlank()) return@Button
```

保存先检查忙状态与名称。空名单也能走后面的列表映射与保存，故需直接构造已保存的空群。

#### F63-02 · sendMessageInternal 的 orderedMembers

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1306-1310`

```kotlin
            if (targetGroup != null && orderedMembers.isNotEmpty()) {
                if (frozenGroupText.isBlank() && frozenGroupAttachments.isEmpty()) {
                    AppLogger.d(TAG, "群组编排拒绝：输入为空且无附件, chatId=$chatId")
                    submissionDeferred?.complete(
                        ChatTurnSubmissionResult.Rejected(chatId, "Message and attachments are both empty")
```

空输入拒绝在群非空分支里面，空群本身不会进入这个拒绝出口。

#### F63-02 · ActivePromptManager.resolveActiveCardIdForSend

`apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt:70-74`

```kotlin
    suspend fun resolveActiveCardIdForSend(): String {
        return when (val prompt = getActivePrompt()) {
            is ActivePrompt.CharacterCard -> prompt.id
            is ActivePrompt.CharacterGroup -> CharacterCardManager.DEFAULT_CHARACTER_CARD_ID
        }
```

普通单卡消费者遇群会得到默认 ID。只应拦住已选群却无法接管的那条路径。

#### F63-03 · CharacterCardManager.getCharacterCard

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:186-189`

```kotlin
    suspend fun getCharacterCard(id: String): CharacterCard {
        val preferences = dataStore.data.first()
        return getCharacterCardFromPreferences(preferences, id)
    }
```

直接解字段，不检查 ID 是否仍在目录。测试应先删卡再通过保留的群引用读取。

#### F63-03 · getCharacterCardFromPreferences 的缺键值

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:162-166`

```kotlin
        return CharacterCard(
            id = id,
            name = preferences[nameKey] ?: context.getString(R.string.default_character_card),
            description = preferences[descriptionKey] ?: "",
            characterSetting = preferences[characterSettingKey] ?: "",
```

即使名称和设定键均无值，对象也保留传入 ID。它不能证明默认卡或原成员存在。

#### F63-03 · orchestrateGroupConversation 的 memberCard

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1858-1861`

```kotlin
                val member = orderedMembers.firstOrNull { it.characterCardId == plannedMember.id } ?: continue
                val memberCard = runCatching { characterCardManager.getCharacterCard(member.characterCardId) }.getOrNull()
                    ?: continue
                val memberName = memberCard.name
```

计划命中旧名册且查询返回对象时，空值跳过保护不生效。成员提交前应再核目录。

#### F63-04 · PromptActivationCoordinator.activate

`apps/android/src/main/java/com/kiyori/data/preferences/PromptActivationCoordinator.kt:25-30`

```kotlin
                write(checkCurrent)
                checkCurrent()
                true
            } catch (superseded: SupersededActivation) {
                // 可能已有单项写入；调用方不能把 false 当作跨存储回滚或成功。
                false
```

写入后仍可能失去资格。false 已经是明确的非成功结果，不能据此推断已回滚。

#### F63-04 · ChatViewModel.switchActiveCharacterTarget

`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1051-1058`

```kotlin
                is CharacterSelectorTarget.CharacterGroupTarget -> {
                    activePromptManager.setActivePrompt(ActivePrompt.CharacterGroup(target.id))
                }
            }

            if (_autoSwitchChatOnCharacterSelect.value) {
                autoSwitchChatForCharacterTarget(target)
            }
```

群激活后按开关继续自动选聊天。过期时应中止旧目标的导航及创建。

#### F63-04 · WebChatHttpBridge.switchAppChatContext

`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2760-2765`

```kotlin
            activePromptManager.activateForChatBinding(
                characterCardName = chatMeta.characterCardName,
                characterGroupId = chatMeta.characterGroupId
            )
        }
        return true
```

此处是开启同步的分支。调用激活后直接返回 true，检查应区分聊天选择和提示词同步的结果。

#### F63-05 · CharacterCardManager.findCharacterCardByName

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:806-809`

```kotlin
    suspend fun findCharacterCardByName(name: String): CharacterCard? {
        val allCards = getAllCharacterCards()
        return allCards.find { it.name == name }
    }
```

按名称返回第一个对象，集合存在同名项时不检验唯一性。

#### F63-05 · resolveRegenerationRoleCardId

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:666-671`

```kotlin
        val roleName = message.roleName.trim()
        if (roleName.isNotEmpty()) {
            val card = characterCardManager.findCharacterCardByName(roleName)
            if (card != null) {
                return card.id
            }
```

旧消息只要名称找到卡就会返回对应 ID。重生成测试需用两张同名但绑定不同的卡。

#### F63-06 · resolveRoleCardBindings

`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:2290-2293`

```kotlin
    private suspend fun resolveRoleCardBindings(roleCardId: String): RoleCardBindings {
        val roleCard = characterCardManager.getCharacterCardFlow(roleCardId).first()
        return bindingsFromCard(roleCard)
    }
```

模型与记忆确实取自同一对象。后续系统正文是否也用此对象，需要沿请求继续核。

#### F63-06 · ConversationService.prepareConversationHistory 的 introPrompt

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:686-691`

```kotlin
                val introPrompt = activeCard?.let {
                    characterCardManager.combinePrompts(
                        it.id,
                        promptFunctionType = promptFunctionType
                    )
                }.orEmpty()
```

没有既存 SYSTEM 时只向组合函数传角色 ID 和功能，未传先前取得的角色对象。

#### F63-06 · CharacterCardManager.combinePrompts

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:420-424`

```kotlin
        val characterCard = getCharacterCardFlow(characterCardId).first()
        val allTagIds = (characterCard.attachedTagIds + additionalTagIds).distinct()
        val attachedTags = allTagIds.mapNotNull { tagId ->
            try {
                tagManager.getPromptTagFlow(tagId).first()
```

角色和各标签仍分别取流首值。仅换活动卡与更新同一 ID 的正文须分开判断。

#### F63-06 · EnhancedAIService 的 serviceForFunction.sendMessage

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:1660-1664`

```kotlin
                    val responseStream =
                            serviceForFunction.sendMessage(
                                    context = this@EnhancedAIService.context,
                                    chatHistory = requestHistory,
                                    modelParameters = modelParameters,
```

以最终 requestHistory 作为断言位置。此处是兼容入口的只读证据，不能靠预览代替，也不分配改动权。

#### F63-07 · PromptTagManager.getAllTags

`apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:151-156`

```kotlin
        return tagIds.mapNotNull { id ->
            try {
                getPromptTagFlow(id).first()
            } catch (e: Exception) {
                null
            }
```

单项读取异常可被略过。返回列表没有完整性标记，用于删除判断前必须先区分失败。

#### F63-07 · removeDeletedTagReferencesFromCharacterCards

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:1300-1303`

```kotlin
    private suspend fun removeDeletedTagReferencesFromCharacterCards() {
        val validTagIds = tagManager.getAllTags().map { it.id }.toSet()
        dataStore.edit { preferences ->
            val cardIds = preferences[CHARACTER_CARD_LIST]?.toSet() ?: setOf(DEFAULT_CHARACTER_CARD_ID)
```

有效标签先读取，之后才进入卡的编辑事务。可在两步之间插入新建和绑定。

#### F63-07 · removeDeletedTagReferencesFromCharacterCards 的 filtered

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:1306-1310`

```kotlin
                val attached = preferences[attachedKey] ?: return@forEach
                val filtered = attached.filterTo(mutableSetOf()) { it in validTagIds }
                if (filtered.size != attached.size) {
                    preferences[attachedKey] = filtered
                }
```

有效集合与当前卡差异会被写回存储。验证需要重开检查，单看当次界面不够。

#### F63-08 · CharacterGroupCardManager.createCharacterGroupCard

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:111-113`

```kotlin
            if (preferences[ACTIVE_CHARACTER_GROUP_ID].isNullOrBlank()) {
                preferences[ACTIVE_CHARACTER_GROUP_ID] = id
            }
```

仅判断群键就可直接设为活动。已有活动卡时应同时核对可见目标与两键状态。

#### F63-08 · CharacterCardManager.createCharacterCard

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:277-279`

```kotlin
            if (newCard.isDefault || preferences[ACTIVE_CHARACTER_CARD_ID] == null) {
                preferences[ACTIVE_CHARACTER_CARD_ID] = id
            }
```

卡键为空也可能是当前选择了群。新建时要保留群优先规则并避免留下隐藏的活动卡。

#### F63-09 · PromptTagManager.updatePromptTag

`apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:125-129`

```kotlin
        dataStore.edit { preferences ->
            name?.let { preferences[stringPreferencesKey("prompt_tag_${id}_name")] = it }
            description?.let { preferences[stringPreferencesKey("prompt_tag_${id}_description")] = it }
            promptContent?.let { preferences[stringPreferencesKey("prompt_tag_${id}_prompt_content")] = it }
            tagType?.let { preferences[stringPreferencesKey("prompt_tag_${id}_tag_type")] = it.name }
```

进入编辑后直接写所给字段，删除发生在旧映射更新之前时可留下目录外正文。

#### F63-09 · PromptTagManager.getPromptTagFlow

`apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:55-57`

```kotlin
    fun getPromptTagFlow(id: String): Flow<PromptTag> = dataStore.data.map { preferences ->
        getPromptTagFromPreferences(preferences, id)
    }
```

按 ID 投影没有先查列表。验证要比较列表与旧卡实际拼接的内容。

#### F63-10 · migrateLegacyOtherContentToChat 的 chatKey

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:1322-1325`

```kotlin
                val legacyValue = preferences[legacyKey]
                if (!legacyValue.isNullOrBlank() && preferences[chatKey].isNullOrBlank()) {
                    preferences[chatKey] = legacyValue
                }
```

新字段显式为空且旧字段非空时仍会复制。要把混合键副本作为独立升级样本。

#### F63-10 · migrateLegacyOtherContentToChat 的 voiceKey

`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:1327-1330`

```kotlin
                if (!preferences.contains(voiceKey) && cardId == DEFAULT_CHARACTER_CARD_ID) {
                    preferences[voiceKey] = CharacterCardBilingualData.getDefaultOtherContentVoice(context)
                }
                preferences.remove(legacyKey)
```

语音只在默认卡缺键时补齐，末尾移除历史键。该条件可作为保护主动清空意图的对照。
