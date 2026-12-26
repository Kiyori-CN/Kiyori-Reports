---
id: "64"
wave: 12
title: "推理请求并发、限流与配置换代"
category: "对话与智能体的数据链"
scope: ["apps/android/src/main/java/com/kiyori/runtime/api/chat/", "apps/android/src/main/java/com/kiyori/data/preferences/", "apps/android/src/main/java/com/kiyori/feature/settings/", "apps/android/src/main/java/com/kiyori/ui/components/settings/", "apps/android/src/main/res/values/strings.xml", "apps/android/src/compatibility/java/com/ai/assistance/operit/", "apps/android/src/test/java/com/kiyori/", "docs/doc-src/contracts/ai_execution.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20260813-web-search", "20261116-operit-decisions", "20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 4
verification_pending_items: 10
---

# 64 推理请求并发、限流与配置换代

同一配置、同一限额下，功能服务和指定模型的服务共享许可。问题出在两个时点。排队者取得分钟名额时，可能离真正开始推理还有一分钟以上。用户重设限额后，老服务仍在工作，新服务却能从空窗口开始。建议先把同配置的在途数和最近一分钟的准入记录放在一起判断，再把一次租约的模型、索引和参数固定在同一版输入上。

导航　[范围](#1-审计目标范围前置基线与扫描方法) · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [实测](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

审计单个 Android 进程内的普通模型配置。区分六种事实，即配置读取、服务租约、排队、获准收集、传输尝试和服务端实际受理。源码可证明前五者之间的控制关系，不能推出第六者。未使用真实标识、凭据、历史原始日志或网络请求。没有执行构建、测试、安装或脚本。`completed` 仅指静态审计完成。

两个仓库 main 的提交见页首。产品工作树检查时无变更，报告库本轮交接目录独立。以 `git ls-files -- 'apps/android/src/**/*.kt'` 为分母，用 `git grep -l -E` 对 HEAD 同路径求文件并集，模式如下。再以 `rg -n` 反查 `createService`、`updateRequestQueueSettings`、`reconcileAndPersist`、`acquireServiceForFunction`、`acquireServiceForConfig`、`sendMessage`、`collect`、`call.execute` 和测试名。只追计数、索引、配置读写与生命周期。未穷举每个协议实现、其他模块、反射调用、跨进程或外部服务额度。

```text
RequestConcurrencyRegistry|SlidingWindowRateLimiter|RateLimiterRegistry|RateLimitedAIService|\bApiKeyProvider\b|MultiApiKeyProvider|ModelConfigModelBindingCoordinator|MultiServiceManager
```

### 与旧结论分界

- `07-专项问题调查/2026-08-13_托管搜索日志分析与复核/08_20260813_readonly_analysis_checkpoint.md:169-189` 已记录热改并发值替换 Semaphore，旧观察只作补证。当前 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchAdmissionController.kt:142-165` 在同一轮同时检查并发和窗口。本文不把旧搜索拓扑套回今天。F64-02 新计普通推理分钟历史丢失，旧并发风险不再分配发现。
- `09-技术调研与竞品分析/2026-11-16_近三版与后续提交对照/04_recent_versions_integration.md:52` 要求核对缓存和租约。本轮验证这些保护的静态分支，再查取到租约时的参数版本。`work/20261226-wave0-arch-deadcode-docs/plan.md:2812-2816`、`work/20261226-blueprint-b-arch-deadcode/blueprint.md:168-174` 和 [50 的 W002](50_synthesis_execution_work_orders.md) 保留日志写域。轮询仅核游标，绝不改变脱敏和诊断约束。A、C、D、E 的进程、文档、界面与性能治理不提供分钟计数依据。
- [25 的 F25-01](25_okhttp_pooling_and_proxy_consistency.md) → G192/W011 接代理。仅补充 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:782-808` 确有条件调用 `acquireServiceForPlan`，与只检索 main 的结论相容。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:141-165` 是临时租约，未计入普通配置。未证明现场进入该分支。
- [28 的 F28-01 至 06](28_ai_chat_execution_streaming_and_engines_audit.md) 对应 [46 的 G213–G218](46_synthesis_dedup_and_conflict_resolution.md)。完成发布、外部回合、取消投影归 W020/W029，重复事件与统计不转成本篇。34 的可空及捕获清单只用作定位。[63 的 F63-06](63_persona_prompt_activation.md) 守人设快照，本篇只守模型配置与准入。第 65 篇负责用量和费用。子智能体回合数、工具审批时间与托管搜索独立限额均排除。

## 2. 现状量化画像与热点分布

3,891 个已跟踪 Kotlin 文件中命中 41 个，main 27、compatibility 3、test 9、androidTest 2。其余 3,850 个未命中该模式，另行反查的调用点不回加。命中含声明、导入、注释及测试字符串。`apps/android/src/main/java/com/kiyori/integration/http/ExternalIntegrationSecurity.kt:31-32,127` 是同名异类，排除。七个指定文件均定位到实际分支。下表按独立口径统计，不跨行加总。

| 热点 | 分母与观察 | 已有保护或缺口 |
| --- | --- | --- |
| 普通服务装配 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:402-457` 单一生产装饰点，两个注册表各有一个生产取用点 | 两项为零直接返回原服务，单独启用任何一项只构造相应限制。键为配置身份，功能类型和模型序号不拆额度 |
| 租约调用 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:224,503,1277,1340,1396,1452,1506` 有 7 个功能租约获取点 | 摘要、标题、翻译和媒体识别共用管理器。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:803-819,1047-1090` 另有按配置、按功能和直接发送后关闭分支 |
| 直接构造 | 普通 main 中 `AIServiceFactory.createService(` 字面调用 5 处，管理器 1、功能测试 1、连接测试 1、池可用性测试 1、模型列表 1 | `apps/android/src/main/java/com/kiyori/feature/settings/sections/ModelApiSettingsSection.kt:555-577` 取列表。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyPoolAvailabilityTester.kt:113-119,192-214` 有独立工作数和 testConnection，按方法名无法认定全是推理。仅另两条可见直接收集进入 F64-08 |
| 调度单测 | 四个限流类名在测试直接命中 2 文件。`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ProviderConfigurationWiringTest.kt:47-66` 测双名额、999/1000 毫秒过界，`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIServiceDelegationTest.kt:25-46` 两限制均空 | 保留窗口边界与事件透传断言。两文件未组合排队、取消和热改。未命中类名不能证明不存在间接覆盖 |
| 租约与传输反证 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManagerConfigRefreshTest.kt:168-397` 定位 8 个测试入口，`apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIProviderAttemptBoundaryTest.kt:159,237,293` 有中断、非重试和可重试组 | 测试源码证明已有断言方向，未执行。轮询更新保持实例不等于多实例轮询已串行 |

## 3. 制度性与根因诊断

### 一次准入先后经过什么

`apps/android/src/main/res/values/strings.xml:6174-6177` 规定正限额超出后等待，零或空不限。`apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt:205-227,252-265` 由同一保存函数处理显式保存和 700 毫秒防抖，`apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:648-659` 成组写两项。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:294-299` 对实例逐个刷新。

管理器按功能或配置和序号缓存。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:183-239,249-263` 每次复核，比较时忽略轮询游标，失效先移除再建。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt:42-80` 先取得委托流，外层收集时才等窗口、等信号量、收集委托，保留原事件通道。抽样 `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:4073-4088,4153-4157,4229-4243`，实际调用藏在流内循环。构造流、取得租约、开始收集和进入传输不可互相代计。

| 路径 | 当前可证结果 | 判断边界 |
| --- | --- | --- |
| 未收集、窗口满时在 delay 取消 | 外层未执行或未新增时间戳，未拿并发许可 | 假定委托按抽样实现惰性发送。满窗只算等待，不增计数 |
| 已获分钟名额，等待并发时取消 | 不多释放信号量，时间戳保留到过期 | 无委托收集，F64-01 只纠正获准时点 |
| 已进委托后正常、失败或取消 | finally 依取得标记归还，窗口无退款 | 已进委托的失败可能已提交，不因缺少响应撤销名额 |
| 服务退役或参数获取失败 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:42-58,167-180,321-398` 以不可取消区和一次关闭保护租约。`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ManagedServiceLeaseState.kt:31-56` 最后一租才可释放 | 服务租约保护对象寿命，不能保证两个注册表随退役一起结算。释放异常有记录，未证明底层资源一定成功关闭 |

### 可证伪的计数推演

1. 设每分钟 2、并发 1。第 0 秒 A 开始，第 1 秒 B 占用第二个分钟名额后等 A。第 62 秒 A 结束，B 开始并迅速结束，第 63、64 秒 C、D 顺次到达。窗口按 0、1 秒清除旧时间，因而允许 C、D。最近一分钟内可以有 B、C、D 三次委托开始。反例是 B 等待不足一个窗口，不能据此推演每次都会超额。若第 2 秒取消 B、第 3 秒 A 结束，C 仍可能等到第 60 秒。两种偏差同源。
2. `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/SlidingWindowRateLimiter.kt:10-41` 使用单调时钟，过期条件含等号，满窗至少等 1 毫秒。默认取时在进入锁之前，抢占后插入顺序可能不同于采样顺序。应在同锁决定放行时取时。未测调度抖动，无墙钟回拨结论。
3. 连续正限额从 3 调到 1，若窗内已有两次，首次新构造取到空队列，旧请求未过期仍可再进一次。并发从 2 调到 1，旧两个许可尚在时新对象亦可再进一个。服务缓存命中、等值刷新都复用注册表，不产生上述替换。切到零时原对象未删除，回到原值还可能沿用未过期历史。两表只见 compute，无按配置退役清理。驻留量依赖历史配置数，未据此声称内存泄漏。
4. `docs/doc-src/contracts/ai_execution.md:392-394,465-471` 保护活跃租约并限制重试。一次获准的 Chat 若遭明确拒绝后成功，可有两次传输尝试。相反，准备失败时可为零。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:3514-3540,3563-3572` 还区分首次提交与同一响应续接。传输调用数也不能代替服务端收到的 POST 数量。

### 两个独立的版本缝隙

`apps/android/src/main/java/com/kiyori/feature/settings/sections/ModelApiSettingsSection.kt:245-268,292` 先让协调器重排绑定，再经回调保存列表，最后刷新。若从 [甲、乙] 调成 [乙、甲]，原选甲的新序号为 1。映射已写、列表未写时，读取 1 与旧列表会选乙，两个序号都在范围内。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/ModelConfigData.kt:359-380,403-409` 的显式替代校验和越界处理均不能识别这组输入。回滚也无法收回已经交出的服务。

即使绑定稳定，管理器仍可在取得服务后读到更新后的采样参数。`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:544-552,1533,1653-1664` 从同一个租约分别取配置和参数，`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:503-508` 也直接消费。应分别在绑定读取和参数派生处处理，单纯加大刷新范围无法消除已经发出的不一致快照。

## 4. 发现清单（Findings）

本篇新增 8 条，P0 为 0、P1 为 4、P2 为 4。前三章列明触发时序，表内给出各自负责的改动与验收入口。P2 中对限额适用范围的疑问先按现有语义验证，不扩展用户合同。

| 编号 | 等级 | 路径、行段和符号 | 触发条件与影响 | 根因及现有保护缺口 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F64-01 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt:59-74` limitedStream、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/SlidingWindowRateLimiter.kt:17-41` tryAcquire | 并发满时排队先消耗分钟名额，取消仍占窗，跨窗后实际开始可能聚集。64-A → V64-01、02 | 两个挂起点各自提交。取得标记只能防多还信号量，不能把时间戳移到实际放行时 | 高 | 单一准入，保留原流和取消传播 |
| F64-02 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimiterRegistry.kt:8-17` getOrCreate、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:426-457` createServiceFromConfig | 正分钟限额变化后，新服务首取即从空窗开始，旧窗仍可能放行。64-A/B → V64-03 | compute 只保证单次替换，旧引用与历史仍分离。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestConcurrencyRegistry.kt:14-26` 为同一交接需处理的旧并发旁证 | 高 | 不抢占旧租约，不因刷新清窗 |
| F64-03 | P1 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:114-134,167-180` createLease、`apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:852-867` getModelParametersForConfig | 取得旧服务与读取参数之间改配置，旧快照携带新采样参数。64-B → V64-04 | 再按身份读盘。异常归还能保护租约，却无法识别成功读出的异版参数 | 低 | 不更改参数协议或租约关闭次数 |
| F64-04 | P1 | `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigModelBindingCoordinator.kt:117-155,197-220,320-322` reconcileAndPersist、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:183-199,402-416` getOrCreateServiceForFunctionLocked | 列表重排中途取得已更新的功能索引和旧列表，可选中其他合法模型。64-C/B → V64-05 | 写者锁与服务锁不同。异常补偿仅在写失败后启动，未隔离读者。固定角色卡另有写入步骤，未证明全部路由可达 | 高 | 不暗换模型，不改兼容映射或持久格式 |
| F64-05 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProvider.kt:42-51,89-105` MultiApiKeyProvider、`apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:426-431,459-462,480-482` updateConfigKeyIndex | 同配置两个实例并行顺序轮询，可读同一位置并写同一下一位置，少推进一次。64-D → V64-06 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt:485-490` 按构造创建实例，互斥只在实例内，DataStore 写时位置已算完。随机模式无此推进要求 | 中 | 不改变候选过滤和授权，不记录内容 |
| F64-06 | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt:199-220,252-265,421-447` buildRequestQueueControlState、`apps/android/src/main/java/com/kiyori/ui/components/settings/SettingsTextField.kt:86-92` BasicTextField | 原值为正，输入超 Int 的数字并停留或保存，解析失败可写成零，解除对应限制。64-E → V64-07 | 只筛数字，未区分空串与非空溢出。防抖和保存锁都接收已归零的状态 | 低 | 保留明确零和空值语义 |
| F64-07 | P2 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt:59-68`、`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:143-146,4153-4157,4229-4243,4581-4585,4702-4710` sendMessage | 已允许的拒绝重试位于同一次收集内，1 次准入可对应多次调用。64-F → V64-08 | 外层只见流，内部另有尝试循环。现有文案未界定计数单位，尚无证据承诺服务端逐次限额 | 中 | 仅锁定语义与测试，不改兼容实现或重试 |
| F64-08 | P2 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelConfigScreen.kt:533-546`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt:80-105,132-150` run、`apps/android/src/main/java/com/kiyori/feature/settings/screens/FunctionalConfigScreen.kt:489-512,558-565,751-755` lazyService | 同配置主动检测可在普通推理已满时另行收集。64-F → V64-09 | 两处直接建原服务。禁止重试或 finally 释放无法共享调度。功能测试还有委托增强服务的分支，不能整页重复包裹 | 中 | 检测范围需按既有合同确认，保留原类型判断和用户主动触发 |

## 5. 分阶段打磨与重构方案

以下全为候选工单。每行只有一名文件维护者，其他工单交接口约束和断言。未列文件只读。各阶段均以人工复核原配置语义为前提，不新增设置、后台请求、传输策略、账户额度或存储。

### 第一阶段　固定准入和快照边界

1. 64-A 在同配置现有注册表内统一保管在途数、分钟历史与等待者。另一注册入口只委托，不再独立发许可。伪码为 `admit(slot) → 在锁内取单调时间、清过期、同时判两限、登记在途和准入时刻 → 返回一次性许可`。条件不足时不登记，锁外等时间或归还信号再复核。保留等待次序，取消移除等待者。发放到恢复之间取消，由同一许可原子撤销尚未交付的预留。进入委托后只减在途，不退款。避免持锁 delay、收集或执行回调。
2. 64-B 从 `managedService.modelConfig` 调既有 `getModelParametersForSnapshot`，保留错误路径释放。功能缓存与指定模型缓存拿到同一配置槽。正限额热改只改阈值，保留未过期历史、在途和队列，调低仅阻止新增，调高唤醒。由当前配置所有者发布有序修订，注册表拒绝旧服务反向覆盖，禁止以最后到达的旧快照为准。两值均零仍保留不限语义，不能用主动中止旧请求来补算从未登记的流。对未跟踪的零限额时期不宣称可追溯。若需接管零到正值的既有在途，先核对原服务类型依赖，未证明前只承诺后续准入。无持有、无等待且历史到期才按对象身份清理，防旧回调误删新槽。
3. 64-B 先同 64-C 定义读接口，再动服务锁。仅配置读者在短区间内获取绑定和配置，退出后才进入服务缓存锁，发布前比对修订。禁止服务锁内等待写者完成刷新，禁止在配置写锁内调用服务刷新。读过期只可在构造和提交前重取，无法确认则可见失败。

### 第二阶段　让修改和读取使用同一版输入

- 64-C 在协调器既有进程互斥范围内提供成对只读快照，所有经该协调器的重排和恢复均参与。读者凭本次操作修订校验，失败只逆序补偿已成功修改且仍为本次值的项，取消时仅在有限不可取消区做必要清理。冲突或补偿失败明确阻断受影响绑定，保留原异常。已有明确替换要求不变。直接写功能映射、已在上层解析的旧自定义序号及进程中断不自动获得跨库事务保证，须另验并在无法辨认时停止发布，不能猜索引或引入第二份持久映射。
- 64-D 让 `ModelConfigManager` 在现有 `editConfigs` 内读取当前候选、调用无副作用的既有选择逻辑并推进顺序位置。删除或失效时拒绝过期操作，不能利用通用更新的缺项分支重建配置。随机分支保持原选择规则；轮询游标独立于服务缓存版本。仅输出合成位置断言，不把选择材料交给日志。
- 64-E 将解析分为明确空值、可表示数字和非空无效输入。双字段任一无效则阻止整组保存，沿现有失败提示反馈，保留上次成功值和编辑文本。防抖订阅要能继续处理下一次改正，手动保存与自动保存共用校验。

### 第三阶段　校准计数范围并做回归

64-F 用隔离假服务分别计收集、尝试、首次提交及续接。先记录现有普通逻辑请求的准入单位，保持合法的明确拒绝重试。若原合同确实要求检测也共享，则仅在两处直接推理收集前借 64-A 的同一许可，用完即还。功能摘要等已通过管理器的分支不得重复收费。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt:137-145` 依赖具体服务类型，不能简单把整对象换成装饰器。若检测本就独立，保留分离并锁定测试。逐次 POST 硬配额未经证实，不能以本审计新增或要求修改受保护协议。

| 单一写者 | 互斥文件清单，含拟新增测试 | 对应验收与回滚 |
| --- | --- | --- |
| 64-A 调度维护者 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestConcurrencyRegistry.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimiterRegistry.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/SlidingWindowRateLimiter.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt`、拟增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ConfigAdmissionTest.kt` | F64-01/02，V64-01 至 03、10。先停新准入并排空，撤消费者后整组退回，禁止同时运转两套计数 |
| 64-B 服务租约维护者 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt`、`apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManagerConfigRefreshTest.kt` | F64-02/03/04，V64-03 至 05、10。撤装配前先待退役租约归零，保留原关闭保护 |
| 64-C 模型绑定维护者 | `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigModelBindingCoordinator.kt`、拟增 `apps/android/src/test/java/com/kiyori/data/preferences/ModelBindingReadIsolationTest.kt` | F64-04，V64-05。先撤 B 依赖，冲突绑定暂停发送，不回写旧整表覆盖用户后续修改 |
| 64-D 模型配置维护者 | `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProvider.kt`、拟增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RotationPositionTest.kt` | F64-05 及 F64-02 的修订发布，V64-03、06。与旧图 B 同文件串行，保留其脱敏调整。撤选择与更新调用对，不倒拨已保存位置 |
| 64-E 高级设置维护者 | `apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt`、拟增 `apps/android/src/test/java/com/kiyori/feature/settings/sections/RequestQueueInputTest.kt` | F64-06，V64-07。撤编辑投影，停止无效提交，不把已有配置批量改成零 |
| 64-F 检测维护者 | 拟增 `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/InferenceAdmissionBoundaryTest.kt`。仅在确认同范围后由同一人接 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/FunctionalConfigScreen.kt` | F64-07/08，V64-08 至 10。先退检测接线，保留协议回归样本，不重放任何未决探测 |

W002 的 `AIServiceFactory.kt`、W011 的路由、W020/W029 的终态、63-C 的 `MessageCoordinationDelegate.kt`、63-D 的 `ConversationService.kt` 和 `AIMessageManager.kt` 均只交断言。若 65 也需触及装饰器或管理器，统一交 64-A/B 串行合并，65 保有统计语义。全组回滚先撤 F 的消费者，B 解除依赖后才撤 A、C、D。E 独立。所有撤回均保留既有未决请求及诊断边界。

## 6. 兼容性、风险与红线核对表

按 [48 的强制约束](48_synthesis_redlines_and_compatibility_audit.md) 逐组核对。目标限于校正已有行为，以下无变更授权。

| 约束 | 本篇边界 | 失败处置 |
| --- | --- | --- |
| R48-01、05 身份与协议 | 自有应用和辅助 APK 固定 0.1.0/1，自有库 0.1.0。包、命名空间、历史路由、兼容源码、AIDL/JNI、插件协议和 Rust 边界冻结 | 签名或类型分派变化撤接线，受保护文件只读 |
| R48-02、03 所有权 | 配置仍由 ModelConfigManager 持久化，功能映射与固定角色卡仍归原管理器，协调器不存副本。服务归租约，额度归同进程配置槽。错误可见，取消继续传播 | 未知提交不重发、不换端点或模型、不静默直连。已知响应只续同一响应，不用新请求探测旧状态 |
| R48-04、07 模块和离线 | reader 不依赖 app，Nightmare 命名空间与执行器原样，webtoapp:shell 独立，WebToApp 上游和来源锁只读，terminal 仅核父仓。离线模型、许可、本机忽略输入保留 | 无本机输入只标未验，不触发下载、不清缓存或补齐资产 |
| R48-06 数据 | 原偏好、索引、备份及恢复路径不变，ObjectBox 5.4.2、模型及 UID 备份冻结。活动计数只存在进程内 | 禁止改库、恢复旧整表、以重启清限额或推断服务端历史 |
| R48-08 至 10 证据与分工 | README 双语、历史证据、来源和许可保留。原 W 优先，测试仅使用合成计数、时间和类别 | 无验证记录不通过。不写请求内容、凭据、实参身份和原始服务错误 |

## 7. 防退化制度与自动化守卫设计

| 守卫及实施位置 | 正例 | 必须拒绝的反例 |
| --- | --- | --- |
| 64-A 在 ConfigAdmissionTest 注入单调时钟与可控唤醒，逐步比对朴素事件表。统计半开区间 `(t−60000,t]`，每次唤醒重读阈值 | 固定正限额下，准入数不超上限，调低后旧记录自然退去。每个成功交付的许可最多关闭一次 | 未开始就记时、满窗定时重复放行、取消归还未获许可、旧引用重置历史 |
| 64-B/C 用可暂停的配置读写替身，在映射写后、列表写前以及参数解析前停住 | 观察到完整旧版或新版，失败可见且工厂未收到不相容组合 | 在序号仍合法时选了另一模型、旧服务带新参数、失败后退役服务复活 |
| 64-D/E 以原子变换次数和保存回调次数作断言，不采集原值 | 两实例顺序推进两步，空串和零如约保存，非法输入修正后继续保存 | 旧索引覆盖新位置，随机模式多写，溢出自动解除限制 |
| 64-F 分离准入、委托开始、尝试、提交与续接五个计数。只让受控替身发出事件 | 明确拒绝重试与未决停止分别命中原分支，检测的原始类型判断保持 | 把重复尝试当新逻辑请求、把续接当新提交、识别不到具体服务、同一次检测双重取许可 |

后续由现有测试任务按变更文件选组，新增测试代码放在第 5 章所属文件内，不增独立 CI 写域。每组留候选提交、固定时序、实际执行数及断言失败点。空匹配、跳过、时间耗尽、非确定结果一律保留待验。仅静态计数不能证明公平性、吞吐、设备资源释放或服务端执行次数。

## 8. 后续实测与 `verification_pending` 清单

下列命令均未执行。共同前提为另行获准的开发机，产品根目录、既有 Android 工具链与依赖齐备。先用纯内存假服务、虚拟时钟、受控协程及合成位置。传输替身须在任何网络 I/O 前截断，禁止连接真实站点、读取用户配置或调用真实模型。拟增文件和新增方法目前不存在。现有测试也需评估隔离后方可单独运行。

| 编号 | 状态 | 前提、映射和建议命令 | 样本与通过标准 | 失败标准 |
| --- | --- | --- | --- | --- |
| V64-01 | verification_pending | F64-01，64-A 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.ConfigAdmissionTest.window*"` | 注入第 3 章 0、1、62、63、64 秒序列，再测 59999/60000 毫秒。按开始计，D 等 B 过期，恰到边界放行 | D 提早进入、到期不醒、等候时占窗 |
| V64-02 | verification_pending | F64-01，64-A 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.ConfigAdmissionTest.cancel*"` | 未收集、等窗、等并发、发放未恢复、进入委托后取消及异常。前四无新增开始，后两归还一次且不退款，下一位可进 | 超还、遗留在途、取消变成功或未开始消耗名额 |
| V64-03 | verification_pending | F64-02，64-A/B/D 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.ConfigAdmissionTest.refresh*"` | 同配置两个管理器、另一个配置作对照。分钟 3→1→3，并发 2→1，等值刷新、旧引用迟到和正→零→正。保留仍有效的已登记历史，禁止交叉阻塞，零期按既有合同放行 | 清窗、同代拆出新预算、旧代反盖、无关配置受限或活跃租约被强停 |
| V64-04 | verification_pending | F64-03，64-B 在现有类拟增暂停读样本 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.enhance.MultiServiceManagerConfigRefreshTest"` | 构造后改变启用位和温度，功能与指定序号各测一次。当前租约参数来自原快照，下一租取新值，派生抛错也还租 | 混版、漏还、重复释放、仅游标变动就重建 |
| V64-05 | verification_pending | F64-04，64-C/B 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.data.preferences.ModelBindingReadIsolationTest"` | 暂停重排，穿插取租、显式替代、取消和补偿失败。只能读成对输入或明确失败，无法辨认时零次派发 | 另一合法模型被选中、补偿覆盖并发修改、锁等待不结束 |
| V64-06 | verification_pending | F64-05，64-D 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.RotationPositionTest"` | 三个合成位置、两个相互独立实例，屏障同时起步。顺序模式连续推进两步，随机模式不写，删除后拒绝 | 重复旧步、复建缺项、随机写游标或输出非计数数据 |
| V64-07 | verification_pending | F64-06，64-E 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.settings.sections.RequestQueueInputTest"` | 两栏分别试空、0、1、Int 上界和上界加一，推进防抖并主动保存。无效时整组零写，修正后保存恢复 | 溢出解除限制、有效值误拒、自动保存中止 |
| V64-08 | verification_pending | F64-07，64-F 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.InferenceAdmissionBoundaryTest.attempt*"` | 内存传输模拟准备失败、允许重试的 429 后成功、提交未知、已知响应续接。每例一次逻辑准入，提交尝试分别为 0、2、1、1，最后一例另有一次续接 | 计数混用、未知重发、续接产生第二次提交 |
| V64-09 | verification_pending | F64-08，64-F 拟增 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.InferenceAdmissionBoundaryTest.probe*"` | 先复核适用范围。普通占满时分别触发原服务检测和已委托分支的替身。同范围等待一次，独立范围须有原合同依据。类型判断、取消、释放一致 | 口径无依据、双重排队、普通计数被清空或失去原类型能力 |
| V64-10 | verification_pending | 64-A/B/F 的 F64-01 至 04、07、08 回归，现有 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.ProviderConfigurationWiringTest" --tests "com.kiyori.runtime.api.chat.llmprovider.RateLimitedAIServiceDelegationTest" --tests "com.kiyori.runtime.api.chat.enhance.ManagedServiceLeaseStateTest" --tests "com.kiyori.runtime.api.chat.llmprovider.ProviderStreamSessionGateTest"` | 原边界、事件通道、旧会话晚清理和末租释放均通过，四类均有实际执行 | 缺类、失去委托事件、重复释放或旧句柄影响新会话 |

### 可核验源码摘录

#### F64-01 · RateLimitedAIService 的 limitedStream

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt:62-66`

```kotlin
                rateLimiter?.acquire()
                concurrencySemaphore?.acquire()
                semaphoreAcquired = true

                delegateStream.collect { chunk ->
```

先取得分钟名额，再等并发许可，最后开始收集。V64-01 在第二个挂起点跨过窗口，单独记下委托首次进入时刻。

#### F64-01 · SlidingWindowRateLimiter.tryAcquire

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/SlidingWindowRateLimiter.kt:25-30`

```kotlin
            if (timestamps.size >= maxRequestsPerMinute) {
                val oldest = timestamps.first()
                (windowMs - (nowMs - oldest)).coerceAtLeast(1L)
            } else {
                timestamps.addLast(nowMs)
                0L
```

成功返回前已插入时间。只有满窗分支不新增记录，后续并发等待的结果不会回到这里重新决定时刻。

#### F64-01 · semaphoreAcquired

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt:69-72`

```kotlin
            } finally {
                // 等待信号量时被取消不能释放从未取得的许可，否则会放大并发额度。
                if (semaphoreAcquired) {
                    concurrencySemaphore?.release()
```

这里已防止等待者凭空归还许可。V64-02 需保留此保护，另验分钟名额。

#### F64-02 · RateLimiterRegistry.getOrCreate

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimiterRegistry.kt:11-15`

```kotlin
        return limiters.compute(key) { _, existing ->
            if (existing == null || existing.maxRequestsPerMinute != maxRequestsPerMinute) {
                SlidingWindowRateLimiter(maxRequestsPerMinute = maxRequestsPerMinute)
            } else {
                existing
```

阈值相同复用，正值改变就创建全新对象。V64-03 应在前一窗口尚有记录时换值。

#### F64-02 · RequestConcurrencyRegistry.getOrCreate

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestConcurrencyRegistry.kt:17-21`

```kotlin
        return semaphores.compute(key) { _, existing ->
            if (existing == null || existing.maxConcurrentRequests != maxConcurrentRequests) {
                Entry(
                    maxConcurrentRequests = maxConcurrentRequests,
                    semaphore = Semaphore(maxConcurrentRequests)
```

并发侧也能构造满额新对象。此段补证旧调查，同一热改验收需数旧持有者，不另记发现。

#### F64-03 · MultiServiceManager.createLease

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:167-171`

```kotlin
    private suspend fun createLease(managedService: ManagedService): ServiceLease {
        try {
            val modelParameters =
                modelConfigManager.getModelParametersForConfig(managedService.modelConfig.id)
            return ServiceLease(
```

参数入口收到配置身份，未直接传入服务持有的快照。V64-04 应在这一步前后改变配置。

#### F64-03 · ModelConfigManager.getModelParametersForConfig

`apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:852-855`

```kotlin
    suspend fun getModelParametersForConfig(configId: String): List<ModelParameter<*>> {
        val config = getModelConfigFlow(configId).first()
        return getModelParametersForSnapshot(config)
    }
```

重新读取后才派生参数。已有快照派生函数可以直接消费服务创建时的配置。

#### F64-04 · reconcileAndPersist

`apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigModelBindingCoordinator.kt:199-204`

```kotlin
                    functionalConfigManager.saveFunctionConfigMappingWithIndex(nextFunctionMapping)
                }
                changedCharacterCards.forEach { (_, updatedCard) ->
                    characterCardManager.updateCharacterCard(updatedCard)
                }
                persistModelConfig()
```

发生序号变更时，映射先于模型列表提交，中间还可能写角色卡。V64-05 在两次写入之间暂停。

#### F64-04 · getOrCreateServiceForFunctionLocked

`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:183-186`

```kotlin
    private suspend fun getOrCreateServiceForFunctionLocked(functionType: FunctionType): ManagedService {
        val configMapping = functionalConfigManager.getConfigMappingForFunction(functionType)
        val config = modelConfigManager.getModelConfigFlow(configMapping.configId).first()
        val cachedService = serviceInstances[functionType]
```

服务锁内先后读取功能映射与配置。验收应比对选出的模型语义，只验证索引合法无法排除跨版组合。

#### F64-05 · MultiApiKeyProvider.getApiKey 的锁

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProvider.kt:47-51`

```kotlin
    private val mutex = Mutex()

    override suspend fun getApiKey(): String {
        return mutex.withLock {
            val config = modelConfigManager.getModelConfig(configId)
```

锁属于实例。仅用一个实例并发调用无法覆盖不同功能缓存分别创建实例的路径。

#### F64-05 · nextIndex

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProvider.kt:102-105`

```kotlin
            if (!isRandomRotation) {
                // 更新并保存下一个索引；随机模式没有可顺序推进的游标。
                val nextIndex = (startIndex + 1) % candidateKeys.size
                modelConfigManager.updateConfigKeyIndex(configId, nextIndex)
```

写入前已算好下一位置，顺序写入同一个值不会增加两步。V64-06 只核位置与更新次数。

#### F64-06 · buildRequestQueueControlState

`apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt:199-203`

```kotlin
    fun buildRequestQueueControlState() =
        RequestQueueControlState(
            requestLimitPerMinute = requestLimitPerMinuteInput.toIntOrNull()?.coerceAtLeast(0) ?: 0,
            maxConcurrentRequests = maxConcurrentRequestsInput.toIntOrNull()?.coerceAtLeast(0) ?: 0
        )
```

两栏都把非空溢出和有意留空处理成同一值。V64-07 从已启用的正值开始，检查保存回调和刷新次数。

#### F64-07 · OpenAIProvider.sendMessage 的重试循环

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:4153-4156`

```kotlin
            while (retryCount <= maxRetries) {
                // 在循环开始时检查是否已被取消
                checkCancellation(context, session)
                val attemptStreamingState = StreamingState()
```

同一次流收集内可建立多个尝试状态。仅在原策略允许的分支测试下一次尝试，取消仍立即传播。

#### F64-07 · call.execute

`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt:4241-4243`

```kotlin
                    responsesSubmissionStarted = true
                    val response = call.execute()
                    val executeElapsedMs = (System.nanoTime() - executeStartNs) / 1_000_000
```

此处能区分进入传输和仅取得外层许可。进入调用无法证明服务端收到数据，V64-08 只在替身内计数。

#### F64-08 · ModelConfigConnectionTester.run

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt:80-84`

```kotlin
        val service =
            AIServiceFactory.createService(
                config = configForTest,
                modelConfigManager = modelConfigManager,
                context = context
```

检测用指定快照直接创建服务。V64-09 需在普通请求占满时核对独立检测路径。

#### F64-08 · ModelConfigConnectionTester.collectResponse

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt:90-93`

```kotlin
            suspend fun collectResponse(history: List<PromptTurn>, tools: List<ToolPrompt>? = null): String {
                val buffer = StringBuilder()
                service.sendMessage(
                    context,
```

多个检测项沿用这个服务发送。断言按实际开始的检测逐一计数，不能只数按钮点击。

#### F64-08 · FunctionalConfigScreen 的 lazyService

`apps/android/src/main/java/com/kiyori/feature/settings/screens/FunctionalConfigScreen.kt:500-503`

```kotlin
                                            val lazyService = lazy {
                                                AIServiceFactory.createService(
                                                    config = configWithSelectedModel,
                                                    modelConfigManager = modelConfigManager,
```

只有取用惰性对象的分支走这条路径。通过增强服务提交的分支需作负对照，不能叠加第二次准入。
