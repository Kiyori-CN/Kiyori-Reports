---
id: "89"
wave: 14
title: "代理配置切换、VPN 生命周期与进程回收"
category: "离线媒体、模型与跨设备数据"
scope: ["apps/android/src/main/java/com/kiyori/platform/network/", "apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt", "apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSystemVpnSettings.kt", "apps/android/src/main/java/com/kiyori/app/startup/KiyoriSystemVpnTile.kt", "apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt", "apps/android/src/test/java/com/kiyori/platform/network/", "apps/android/src/main/AndroidManifest.xml", "tools/mihomo_runtime/", "tools/mihomo_parent_launcher/", "ci/test/test_application_network_proxy_contract.py", "docs/doc-src/contracts/network_proxy.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-wave0-deadcode-arch-docs", "20261226-wave0-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 6
  p2: 1
verification_pending_items: 8
---

# 89 代理配置切换、VPN 生命周期与进程回收

## 1. 审计目标、范围、前置基线与扫描方法

**用户停止 VPN 后，应用内代理可以继续运行。** 最关键的验收是核清哪一代 VPN 会话仍有效、旧进程是否已退出、当前 WebView 是否已获得对应配置的就绪结果。现有管理器已串行处理主要变更，但个别失败发生在处理区外，取消时还可能出现“会话已释放，阶段仍显示已连接”。本篇有 6 条 P1、1 条 P2，所有动态结果待验证。

两库 main 与页首一致。按两库 `AGENTS.md`、产品 `CONTEXT.md` 和 `docs/doc-src/contracts/network_proxy.md:7-9,52-61,68-75` 审查合法配置变更、显式授权、正常断开、系统撤权、默认网络变化及本进程所持资源。未运行仓库脚本、构建、测试、Lint 或设备命令，未启动真实核心、发起请求、探测或读取用户配置。只读状态下的 completed 仅指本文交付。

### 既有结论与本次增量

- 旧库 `05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:99` 区分宿主与子进程初始化，`work/20261226-wave0-arch-deadcode-docs/plan.md:1877,1968` 记录两个长文件。本轮只查生命周期分支，不据长度提拆分。旧图 A–E 以代理符号检索，E 的 `work/20261226-blueprint-e-perf-apk/blueprint.md:5` 要求保留离线核心。旧 `20261226-wave0-dsh-ui-gaps/S01-02` 在 `03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md:2495-2500` 讨论筛选控件，非启停状态。
- [17](17_main_thread_io_runblocking_and_anr.md) F17-08 → [46](46_synthesis_dedup_and_conflict_resolution.md) G132 是冷构造竞争，原 I 单只提供前置约束。[20](20_battery_wakelock_fgs_and_broadcast_compliance.md) 第 65 行已核服务资格。本篇从前台提升之后查到会话结束，未把资格、首次授权流程或耗时作为发现。
- [25](25_okhttp_pooling_and_proxy_consistency.md) F25-01 至 07 → G192–G198，其中前五分别归 [50](50_synthesis_execution_work_orders.md) W011、W007、W012、W028、W012。请求构造、连接池、跨跳与正文取消均留原单。[34](34_null_safety_exceptions_and_date_locale_audit.md) F34-03 → G264 → W011 专管探活时钟。F89-07 只补停止确认，与时钟、判断是否启动恢复的策略分开。
- 按[总索引](../00_MASTER_INDEX.md)、[48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 10、50 第 156、446、646 行和 34 第 5103、5108、5145 行逐路径核权。已检索 51 至 87 归档全文含第 5 章，未发现本篇拟写路径的新增持有人。后续波次合并前仍须按新 HEAD 重查。

## 2. 现状量化画像与热点分布

用 `git ls-files` 列两棵 platform/network 目录及两棵 tools 子树，按 UTF-8 物理行计数，空行与注释计入。以 `rg -n` 查 startSystemVpn、stopSystemVpn、updateSystemVpnApps、releaseSystemVpnLocked、reconcileEnabledStateLocked、stopLocked 和 generation，再向上下追调用、异常、finally 与观察端。生产包 17 文件，以下前五行覆盖指定的五个核心文件共 4,711 行，另精查存储与策略 2 份，余 10 份不作全量语义审查。包外设置、磁贴、浏览器、清单只取接缝。行数衡量阅读范围。

| 热点与物理行 | 正常路径、证据 | 边界 |
| --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:167-206,707-724,855-1109`，2,718 | 变更锁重读、校验、持久化与协调，网络回调合并，成功后才消费修订 | 同一把锁内仍有独立的配置、会话、就绪与恢复提交点 |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:436-456,721-755,1428-1460,1552-1613`，1,694 | 存活、配置指纹、同一 TUN 引用与可用性共同决定复用，观察者核对 Process 身份 | 主动停止先撤活动引用，后等退出 |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriSystemVpnService.kt:35-81,90-134,187-203`，215 | 持原描述符，建立前后核结束标志，关闭使用原子位，撤权与销毁都交管理器 | 不能替已被替换的旧引用安排 close |
| `apps/android/src/main/java/com/kiyori/platform/network/MihomoProcessLifetime.kt:11-24,31-64`，65 | 临时资源在 IO 内登记，父线程等到进程退出并恢复中断标志 | 父线程等待不代表 runtime 已取得退出回执 |
| `apps/android/src/main/java/com/kiyori/platform/network/NetworkRouteGuard.kt:9-18`，19 | 拒绝过时连接的当前 exchange，保留其他流 | 不管理 Android FD、前台通知或子进程退出 |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyConfigStore.kt:119-152,156-174,188-211`，334 和 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyModels.kt:341-353`，567 | 区分空配置与不可读，写成后发布，应用是否需要内嵌代理另行判定 | 持久偏好与实时授权分开取证 |

`tools/mihomo_runtime/` 跟踪 12 文件，查 `tools/mihomo_runtime/README.md:15-19,40-42,54`、`tools/mihomo_runtime/server_android.go:51-63`、`tools/mihomo_runtime/test_tun_handoff.py:207-208,245-247`，余 9 件不审传输、二进制输入或许可内容。启动器目录 2 件，`tools/mihomo_parent_launcher/native-lib.cpp:75-82,103-120` 与 `tools/mihomo_parent_launcher/LifetimeIntegrationTest.java:18-35` 交叉核对。既有宿主夹具观察核心退出，与 Android 分流重建中的两个原始 FD 属于不同边界。保留既有受控交接和父线程约束。

`apps/android/src/test/java/com/kiyori/platform/network/` 共 13 文件，`rg '@Test'` 命中 93 行。直接检查 `apps/android/src/test/java/com/kiyori/platform/network/KiyoriMihomoRuntimeProcessPolicyTest.kt:68-219`、`apps/android/src/test/java/com/kiyori/platform/network/MihomoProcessLifetimeTest.kt:14-126`、`apps/android/src/test/java/com/kiyori/platform/network/MihomoTemporaryResourceTest.kt:16-61`、`apps/android/src/test/java/com/kiyori/platform/network/NetworkRouteGuardTest.kt:20-69` 的测试名称和相关断言，四文件合计 20 条注解。另见 `apps/android/src/test/java/com/kiyori/platform/network/KiyoriNetworkProxyMatrixTest.kt:22-46` 的外部接管矩阵。13 件中精确搜三个启停与分流入口名均 0 命中，仅说明未见直接命名覆盖。`ci/test/test_application_network_proxy_contract.py:252-297` 有入口与所有权静态断言，全文件 15 个 test_ 定义。保留 `docs/TODO/application_network_proxy/index.md:18-27` 原日期和设备待验结论。

## 3. 制度性与根因诊断

### 首次就绪和重置共用一个结果

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:231-249,450-473,491-505,523-555,830-834` 先建等待对象，再由首个 WebView 触发一次启动。无文件会拿到默认配置，存在但不可读则在进入协调体前抛错。外层只记日志，下一次 schedule 受原子标记限制。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:2628-2659` 会等待并判断导航代际，只有等到异常才能报告失败。F89-01 的窗口是未发生其他成功协调前的悬置。

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt:955-964,1955-1977` 允许用户确认重置。管理器第 1986–1993 行没有启动或完成就绪代际，既有 FAILED 可能在存储重置成功后仍被读到。第 2415–2441 行的清理在 provider 未就绪时直接返回，在已安装且五秒无回调时抛错。普通关闭在第 1015–1029 行用 finally 停核，重置缺这层保障。若有 VPN，前置 release 已尝试停核，故 F89-05 漏停的直接样本限定为应用内单独运行。

### 会话关闭与配置切换的真实调用

- `apps/android/src/main/AndroidManifest.xml:478-489` 和 `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSystemVpnSettings.kt:67-77,91-101` 保留显式授权。服务前台提升后 launch。设置、通知、`apps/android/src/main/java/com/kiyori/app/startup/KiyoriSystemVpnTile.kt:31-36,56` 可转给同一停止入口。管理器第 898–911 行先核来源，主动停止写 APP_ONLY，撤权保留配置。若第 902–904 行失败，服务已被收尾但阶段还留在 STOPPING；第 899 行拒绝空会话上的旧销毁回调，不能指望它修正阶段。第 557–584 行的异常退出观察也会在释放前读配置，读取抛错会中断本次收集，SupervisorJob 不负责自动重建该观察者。F89-02 涵盖这些读取或提交失败，不断言发生设备崩溃。
- `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt:276,411-435,819-824,933-940` 由页面协程操作，`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:707-724,2249-2262` 保存后才协调。若已有有效 VPN，配置更新触发第 2387–2396 行可取消的覆盖等待，页面离开可致第 1070–1073 行释放会话并重抛。常规错误分支会设置 ERROR，取消分支未更新 VPN 阶段。稍后应用模块按第 2004–2006 行可单独运行内嵌核心，设置第 59–62 行和磁贴第 34–35 行把遗留 CONNECTED 与任意 RUNNING 组合。F89-03 判断的是可能错误显示，未推断系统实际仍连接。
- `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSystemVpnSettings.kt:246,319-335` 从对话框作用域更新分流。第 928–930 行在不可取消 IO 内把新会话 B 登记到管理器，从 IO 恢复到已取消的原调度器时可能直接抛取消。第 931–938 行的旧 A 清理尚未进入，外层只对当前 B 调用 release。F89-04 的触发须同时满足调度器切换、登记成功、返回前取消。Android 拒绝建立且引用未变时应保留 A；正常返回有 finally。这里缺确定性 close，不推断永久泄漏或旧路由持续承载流量。

### 网络变化、恢复资格与停止回执

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:173-218,1005-1058,1096-1109,2008-2035` 按实际默认网络和系统代理状态更新修订，启动后和 WebView 回调后再核接管。已观察到的往返变化能保留修订，不能推断所有瞬变都曾送达。外部接管结束可以恢复应用内配置，绝不能以持久化 scope 替代本轮授权。

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:1428-1460,1498-1524` 防旧进程监视器覆盖新实例。管理器第 82–95 行过滤故障种类和上次处理代，第 578 行只用当前代约束 VPN 释放。若已取得 A 的故障事件，等待变更锁期间 B 成功，A 仍会到第 583、596–649 行，可能占用一次额度或在限额处把 B 的就绪改成失败。StateFlow 可合并尚未取出的旧值，F89-06 仅限已取出事件，列 P2。

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:253,721-734,1552-1612,1633-1640` 的两次等待预算各三秒。若第二次等待仍未完成且退出码不可读，调用者收到占位值，仍可清理目录、发布 STOPPED 并继续替换。若正常退出或强制停止及时成功则没有此窗口。F89-07 只证明缺少退出确认，未观测到实际并存或时长。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F89-01 | P1 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:460-473,491-505,830-834` | 首次读取不可读配置时，远程导航可一直等到另一次协调 | 先创建等待对象，读配置却在结果处理外 | 中 | 就绪失败须可见 |
| F89-02 | P1 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:557-584,855-864,895-911`、`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyConfigStore.kt:119-150` | 启动读错可漏服务收尾，停止写错或撤权读错可留 STOPPING，故障读错可中断观察 | 会话退出依赖存储成功 | 高 | 撤权、原配置与取消 |
| F89-03 | P1 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:959-974,1070-1086,2004-2006`、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSystemVpnSettings.kt:59-62` | 保存后协调被取消，已释放 VPN 可能与后来仅应用内运行的核心组合为已连接 | 资源释放缺阶段终态 | 中 | 单一状态所有者 |
| F89-04 | P1 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:921-954`、`apps/android/src/main/java/com/kiyori/platform/network/KiyoriSystemVpnService.kt:79-81,128-134` | 替换在返回调度时取消，旧 Android FD 可缺确定性关闭 | 旧引用的 finally 晚于交接 | 高 | 仅释放已交接资源 |
| F89-05 | P1 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:1986-1993,2415-2441` | 应用内重置清理超时可跳过停核，重置成功仍可能沿用失败就绪结果 | 重置另走顺序调用 | 中 | 显式确认与失败保留 |
| F89-06 | P2 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:564-584,596-649` | 已取出的旧故障晚于新代恢复，可消耗限额或污染新代就绪 | 代际校验仅约束释放 | 中 | 旧代不得发布 |
| F89-07 | P1 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:721-734,1563-1568,1585-1606,1633-1639` | 两次等待后仍未确认退出时可以报告已停、复用运行目录并准许替换 | 停止请求和退出回执混合 | 高 | 唯一进程，旧 W011 独占 |

## 5. 分阶段打磨与重构方案

### Phase 1 固定现有行为与反例

冻结单一目录、进程代、会话对象、前台状态、配置提交和就绪结果的观察顺序。无真实配置，使用内存假存储、计数型会话、可控调度器和假 Process。对现有管理器内的副作用采用同包内部参数注入，保留原单例和生产默认行为。把纯断言与生产文件拆给不同持有人，同文件的几个修正由同一人串行提交。以下均为建议清单。

| 唯一主单与负责人 | 互斥文件 | 交付与回滚 |
| --- | --- | --- |
| 89-A 管理器维护人 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt` | F89-01 至 06 及 F89-07 调用端，V89-01 至 08。原 17-I 的同文件工作由此人串行接收，G132 不在本次实施。按阶段逆序撤调用与内部参数，保留既有授权、配置和故障 |
| 89-B 就绪测试维护人 | 拟建 `apps/android/src/test/java/com/kiyori/platform/network/ProxyReadinessSettlementTest.kt`、`apps/android/src/test/java/com/kiyori/platform/network/ProxyRecoveryGenerationTest.kt` | F89-01、05、06 → V89-01、05、06、08。只写断言，失败保留最小序列，撤候选接口时同步撤相应夹具 |
| 89-C VPN 测试维护人 | 拟建 `apps/android/src/test/java/com/kiyori/platform/network/VpnLifecycleSettlementTest.kt`、`apps/android/src/test/java/com/kiyori/platform/network/VpnTunReplacementTest.kt` | F89-02 至 04 → V89-02 至 04、08。只记录匿名句柄计数。回撤时解除模拟，禁止通过放宽次数使测试变绿 |
| W011 原运行时负责人，89 仅交差量 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt`、建议由 W011 拟建 `apps/android/src/test/java/com/kiyori/platform/network/MihomoRetirementTest.kt` | F89-07 → V89-07、08，复用 W011 先决顺序。未分配第二编辑者。撤回前排空所持旧代；无法确认退出时阻断候选。原 `apps/android/src/test/java/com/kiyori/platform/network/MihomoReadinessClockTest.kt` 依 34 同包规则仍属 W011，未列为新增工作 |

### Phase 2 在原管理器内收束状态

1. **89-A，F89-01、05。** 在变更锁内先取得本次 readinessGeneration，再读配置。复用已有 completeReadinessFailure 和代际校验，在同一入口捕获读错及取消，取消清理后原样抛出。重置开始时明确结束仍在等待的旧代，另开一代；清理覆盖后无论成功与否都在不可取消段请求停核。原失败为主，次级清理失败附加，覆盖清理、停核未确认时不进入删除步骤。仅在原有用户确认且 store.reset 成功后发布默认配置就绪。失败不猜测恢复默认值。
2. **89-A，F89-02、03。** 将启动初读、停止持久化与撤权重读纳入各自 try。先核服务身份，启动未拿到旧配置则只结束本次服务并发布错误。故障收集按事件隔离异常，先保证匹配会话释放，读取失败保持 ERROR、不自动恢复。统一 `release(expectedSession, terminalPhase)`，匹配才撤去引用、串行停核、关闭 Android FD、移除前台，异常亦落可见终态；主动停成功为 IDLE，撤权成功为 PERMISSION_REQUIRED，普通配置协调中断已放弃会话时清除 CONNECTED。处理取消不改成功持久化的配置，不再自行发起 VPN 授权。
3. **89-A，F89-04。** 进入 IO 前先建立覆盖整个交接的 finally。仅在 establish 成功时在同一 IO 块登记新引用和“已移交”标志，已移交则退出保护区时关闭旧 A，失败只释放本次 B。未移交且 A 可用时保留 A；A 已结束则交原撤权路径。任一 close 失败不得阻止另一方收尾。流程内只继续履行已获得的授权。
4. **89-A，F89-06。** 在锁内用 `runtimeGeneration == failedGeneration` 和当前故障类型核准事件，再使匹配就绪失效。若等待时已经替换，直接退出，旧事件不得动新指纹。先记录获准事件，再做可能改变运行时阶段的本轮释放。复用锁内协调函数，避免递归取锁；外部接管和配置变化先复核，真正发起原恢复前才计配额。保留同代一次、五分钟两次规则。

### Phase 3 合入停止回执与联验

W011 接 F89-07。内部以 `Exited(code)` 和 `ExitUnconfirmed` 区分真实结果，保留等待上限。先禁止旧端点复用，未确认时由原运行时保有待回收 Process 身份与代际，禁止新启动、清目录、发布 STOPPED 或触发自动恢复。原退出观察者收到同一对象的迟到退出再结算一次，旧代不能影响新代。审核 `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:946-953,1029-1030` 的失败清理和已有停止回调兼容性，不改变启动器、FD 交接协议或就绪时钟。89-A 只消费明确结果，未确认也须撤去 VPN 连接展示、关闭自己持有的 Android FD、完成服务收尾并使就绪失败。按 W011 先提供兼容内部结果、89-A 接收、89-B/C 联验的顺序合并。

任何一次出现代际串写、授权扩大、未确认即重启或用户数据变化，停止交付。先撤调用端对新结果的依赖，再撤运行时内部改动；测试夹具随对应接口回退，保留失败记录。禁止用删除配置、放开默认路由、重复启动、改测试基线或回滚已提交的用户设置替代代码回退。

## 6. 兼容性、风险与红线核对表

| 约束 | 保持的行为及拒收条件 |
| --- | --- |
| R48-01、05 | 原生 Android，应用及辅助 APK 0.1.0/1、自有库 0.1.0。身份、命名空间、历史路由、兼容入口、AIDL/JNI、服务权限、启动器与协议原样保留 |
| R48-02、03 | 唯一管理器、唯一加密配置、唯一主核心。用户许可和持久 scope 分开；原模块、分流和显式 DIRECT 不变。不自动重建系统 VPN、不重发、不增加静默直连或其他路由能力 |
| R48-04、06 | reader 不反依赖 app。Nightmare 原执行器与命名空间、独立 webtoapp:shell、WebToApp 上游及来源锁只读，terminal 仅核父仓引用。schema 6、既有迁移、历史数据、存储格式、ObjectBox 版本及 UID 备份冻结 |
| R48-07、08 | 保留离线 Mihomo、Office、Ubuntu、FFmpeg、ONNX、许可、双语 README、历史 TODO 和 work 证据。忽略的本地输入缺失不作为发现 |
| R48-09、10 | 不改 CI、生成物、上游和主库，不收集配置、真实地址、包清单或凭据。只按主单汇总，不重复计算原图与跨篇收益 |

## 7. 防退化制度与自动化守卫设计

- 给 89-B/C 的生产委托点接入可控返回屏障，事件只记序号、匿名代号、阶段、结果类别及 close 次数。逐事件断言 `CONNECTED ⇒ 有效的本轮授权会话和匹配的已就绪核心`，普通应用内 RUNNING 不能补足会话。保留已有分流建立遭拒的正例。
- 生成有限序列覆盖先取消、登记后取消、前台服务撤权、同实例重复销毁、故障后新代成功、退出晚于第二次等待。要求每个被取代的资源恰有一次最终关闭，每个就绪等待者拿到对应代的结果。区分未建立、未退出和已退出三类，禁止用最终状态正确掩盖中途错误发布。
- W011 用可控 Process 记录 waitFor 真假与实际退出先后。把“占位码即成功”“旧回调能动新代”“清理失败跳过停核”作为故意错误的对照，任一未被断言拒绝则不准合入。合并前用现有测试选择机制串行接入目标类，零匹配或跳过记未验，不另设 CI 写者。


## 8. 后续实测与 `verification_pending` 清单

以下均为将来获准后的建议。前提是产品根、匹配的本地 Android/JDK 工具链、完整离线依赖和拟建测试均已就位。只用内存假配置、假回调、假 Process 与匿名资源，不访问真实网络、不启真实 VPN、不改任何设备权限或用户设置。V89-01 至 07 的新增类当前均不存在。V89-08 只跑既有纯策略与生命周期夹具。命令均未执行。

| 编号 | 状态 | 前置、工单与命令 | 样本及通过、失败标准 |
| --- | --- | --- | --- |
| V89-01 | verification_pending | F89-01，89-A/B 首读与就绪委托完成后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ProxyReadinessSettlementTest" --no-daemon` | 空存储、不可读及两个同时等待者。前者走默认配置，后者同代均收失败；悬置、重复启动或假成功即失败 |
| V89-02 | verification_pending | F89-02，89-A/C 假存储可定点失败后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*VpnLifecycleSettlementTest" --no-daemon` | 启动初读、停止写入、撤权重读及退出观察读错各一次。服务对应释放，错误可见、观察者可处理下一代。停在过渡态、未捕获异常、旧回调关新会话即失败 |
| V89-03 | verification_pending | F89-03，89-A/C 可阻塞覆盖回调后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*VpnLifecycleSettlementTest" --no-daemon` | 已连接时保存模式，覆盖等待中取消，再模拟应用内运行。保留已保存设置、传播取消、两处投影均未连接。任一复现 CONNECTED 或丢失提交即失败 |
| V89-04 | verification_pending | F89-04，89-A/C 可独立调度 IO 与返回后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*VpnTunReplacementTest" --no-daemon` | 拒绝建立、建立成功、登记 B 后取消、撤权与销毁重合。拒绝时保留有效 A，成功只关 A，取消收回 A/B 各一次。漏关、重复关闭或复活已撤会话即失败 |
| V89-05 | verification_pending | F89-05，89-A/B 已隔离重置副作用后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ProxyReadinessSettlementTest" --no-daemon` | 应用内运行时清理超时、取消及清理成功，另从 FAILED 重置。失败仍请求停核、保留原错，不进入存储删除；成功时新代就绪。沿用旧失败或提前成功即失败 |
| V89-06 | verification_pending | F89-06，89-A/B 有可控锁次序后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*ProxyRecoveryGenerationTest" --no-daemon` | A 故障已取、B 成功后 A 才获锁，分别用空和已满额度。B 就绪、指纹和计数无变；当前代仅按原限额恢复。旧代有副作用或重复同代恢复即失败 |
| V89-07 | verification_pending | F89-07，W011 已提供退出结果夹具后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*MihomoRetirementTest" --no-daemon` | 首次退出、第二次退出、两次超时后迟到退出。未确认阶段禁止清目录、替换和成功发布，迟到退出仅收一次。出现第二活动核心或占位码判成功即失败 |
| V89-08 | verification_pending | F89-02 至 07，89-A/B/C 与 W011 联验，已有类可选时，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*KiyoriMihomoRuntimeProcessPolicyTest" --tests "*MihomoProcessLifetimeTest" --tests "*MihomoTemporaryResourceTest" --tests "*KiyoriNetworkProxyMatrixTest" --no-daemon` | 既有分类、父线程中断、临时资源取消和系统接管矩阵均通过。新增 89-B 夹具另按 V89-06 命令喂合成接管、撤出、重复通知及旧关闭事件，设置不变，应用内按需恢复且不自动重建 TUN。任一退化或漏选即未通过 |

静态材料不能证明设备上的调度次序、厂商回调、FD 实际存活时长或系统进程回收。设备结论仍为 verification_pending，原专项现场清单保持原义。

### 可核验源码摘录

#### F89-01 · startStartupReconciliationIfReady 的单次启动

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:460-464`

```kotlin
        if (!startupReconciliationLaunched.compareAndSet(false, true)) return
        runtimeRecoveryScope.launch {
            try {
                reconcileEnabledState()
            } catch (error: CancellationException) {
```

首轮调度占用一次性标记后才读取配置。读取失败时，记录错误还需让本轮等待者得到失败。

#### F89-01 · reconcileEnabledState 调用前的 currentConfig

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:830-834`

```kotlin
    suspend fun reconcileEnabledState(
        config: KiyoriNetworkProxyConfig? = null,
    ) = mutationMutex.withLock {
        reconcileEnabledStateLocked(config ?: currentConfig())
    }
```

省略参数会先求值 currentConfig，再进入负责结算的函数。配置不可读时必须覆盖这段前置求值。

#### F89-01 · awaitStartupReconciliation

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:491-494`

```kotlin
    internal suspend fun awaitStartupReconciliation() {
        scheduleStartupReconciliation()
        requireNotNull(readinessAttempt).await().getOrThrow()
    }
```

调用者等待已创建的 deferred。未完成与已完成但携带失败有不同的用户表现。

#### F89-02 · startSystemVpn 的 previous

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:860-864`

```kotlin
        val previous = currentConfig()
        mutableSystemVpnPhase.value = KiyoriSystemVpnPhase.STARTING
        try {
            check(previous.enabled)
            val subscription = KiyoriNetworkProxyPolicy.validateEmbeddedStart(previous)
```

配置读取发生在启动异常处理之外。已有前台通知时，异常也须结束本次服务。

#### F89-02 · stopSystemVpn 的 STOPPING

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:900-905`

```kotlin
                mutableSystemVpnPhase.value = KiyoriSystemVpnPhase.STOPPING
                releaseSystemVpnLocked(service)
                val config = if (revoked) currentConfig() else persistConfig {
                    it.copy(scope = KiyoriNetworkProxyScope.APP_ONLY)
                }
                try {
```

主动停止会落盘，撤权只重读。两条路径都在释放之后、协调的 try 之前访问存储。

#### F89-02 · observeUnexpectedRuntimeExit 的配置读取

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:569-574`

```kotlin
                appliedWebViewProxyFingerprint = null
                if (shouldRunEmbeddedProxy(currentConfig())) {
                    // A runtime failure invalidates the previously published WebView endpoint
                    // before recovery starts. Otherwise a new navigation can escape through a
                    // dead mixed port while the recovery coroutine is still coordinating.
                    invalidateReadinessForRuntimeFailure()
```

异常退出时，配置读取同样在本轮 VPN 释放前。不可读时必须仍能释放匹配会话并保留故障观察能力。

#### F89-03 · reconcileEnabledStateLocked 取消分支

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:1070-1074`

```kotlin
        } catch (error: CancellationException) {
            releaseSystemVpnLocked()
            completeReadinessFailure(readinessGeneration, error)
            throw error
        } catch (error: KiyoriNetworkException) {
```

此处释放会话并使就绪失败，随后重抛取消。撤去会话时，还要结束与之匹配的 VPN 连接状态。

#### F89-03 · KiyoriSystemVpnSettings 的 connected 判定

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSystemVpnSettings.kt:59-62`

```kotlin
    val phase by manager.systemVpnPhase.collectAsStateWithLifecycle()
    val core by manager.runtimeState.collectAsStateWithLifecycle()
    val connected = phase == KiyoriSystemVpnPhase.CONNECTED && core.phase == KiyoriMihomoRuntimePhase.RUNNING
    val changing = phase == KiyoriSystemVpnPhase.STARTING || phase == KiyoriSystemVpnPhase.STOPPING
```

界面信任两个已发布的阶段值。应保证只有本轮有效会话的运行状态能与 CONNECTED 配对。

#### F89-04 · updateSystemVpnApps 中替换引用的时点

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:928-933`

```kotlin
                withContext(NonCancellable + Dispatchers.IO) {
                    systemVpnSession = session.service.establish(candidate)
                }
                try {
                    reconcileEnabledStateLocked(candidate)
                    check(systemVpnSession?.available == true)
```

新会话在 IO 上登记，旧会话的清理保护区在返回调度后才进入。应区分尚未建立与已经移交的取消。

#### F89-04 · updateSystemVpnApps 的旧 session.close

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:936-941`

```kotlin
                } finally {
                    session.close()
                }
            } catch (error: Exception) {
                if (systemVpnSession === session) {
                    // Android refused the replacement, so the old TUN and core are still active.
```

该 finally 只保护内层代码。建立遭拒时仍需保留旧会话，已替换时必须确保旧描述符只被关闭一次。

#### F89-05 · reset 的顺序

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:1987-1992`

```kotlin
        mutationMutex.withLock {
            releaseSystemVpnLocked()
            mutableSystemVpnPhase.value = KiyoriSystemVpnPhase.IDLE
            clearWebViewProxy()
            runtime.stop("settings_reset")
            withContext(Dispatchers.IO) { configStore.reset() }
```

无 VPN 会话时第一步不会代为停核。清理覆盖抛错会跳过后两步，成功路径还需要结算就绪状态。

#### F89-05 · clearWebViewProxy 的超时错误

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:2435-2438`

```kotlin
            throw KiyoriNetworkException(
                KiyoriNetworkErrorCode.WEBVIEW_UNSUPPORTED,
                "The installed Android WebView did not complete the proxy clear operation.",
            )
```

清理无回执会明确抛错。停核不能吞掉这项错误，也不能将其转成重置成功。

#### F89-06 · observeUnexpectedRuntimeExit 的代际判断

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:578-583`

```kotlin
                    if (systemVpnSession != null && runtimeState.value.runtimeGeneration == generation) {
                        releaseSystemVpnLocked()
                        mutableSystemVpnPhase.value = KiyoriSystemVpnPhase.ERROR
                    }
                }
                recoverMihomoRuntimeFailure(state)
```

本处按代限制会话释放。恢复调用在条件块外，应验证旧事件无法影响已替换的运行时。

#### F89-06 · recoverMihomoRuntimeFailure 的限额分支

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:618-623`

```kotlin
            completeReadinessFailure(
                recoveryReadinessGeneration,
                KiyoriNetworkException(
                    KiyoriNetworkErrorCode.CORE_START_FAILED,
                    "The embedded Mihomo runtime recovery limit was reached.",
                ),
```

耗尽限额时可以把就绪置为失败。只有仍为当前故障的一代才有权作出这项决定。

#### F89-07 · stopLocked 先撤去 activeRuntime

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:1563-1568`

```kotlin
        val active = activeRuntime
        active?.expectedStop = true
        active?.stopReason = reason
        activeRuntime = null
        var exitCode: Int? = null
        if (active != null) {
```

停止意图会先使活动引用失效，需要保留独立的同代回收责任，直至观察到实际退出。

#### F89-07 · stopProcessBlocking 的第二次 waitFor

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:1634-1639`

```kotlin
        process.destroy()
        if (!process.waitFor(STOP_TIMEOUT_SECONDS, TimeUnit.SECONDS)) {
            process.destroyForcibly()
            process.waitFor(STOP_TIMEOUT_SECONDS, TimeUnit.SECONDS)
        }
        return runCatching { process.exitValue() }.getOrDefault(-1)
```

强制停止后的等待结果未被消费，取不到退出码时会返回占位值。只有确认退出才可完成回收并允许替换。
