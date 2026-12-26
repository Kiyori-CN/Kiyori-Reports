---
id: "33"
wave: 7
title: "账号中心、权益门禁、AI 控屏与番剧/哔哩哔哩模块审计"
category: "剩余产品业务域深度体检与健壮性/安全审计"
scope: ["apps/android/src/main/java/com/kiyori/platform/accounts/kiyori", "apps/android/src/main/java/com/kiyori/capability/entitlement", "apps/android/src/main/java/com/kiyori/integration/ai/github", "apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/GitHubAuthPreferences.kt", "apps/android/src/main/java/com/kiyori/platform/accounts/bilibili", "apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol", "apps/android/src/main/java/com/kiyori/runtime/tools/agent", "libraries/shower/src/main/java/com/ai/assistance/showerclient", "apps/android/src/main/java/com/kiyori/feature/anime", "apps/android/src/main/java/com/kiyori/platform/bilibili", "apps/android/src/main/java/com/kiyori/feature/bilibili"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: []
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 4
verification_pending_items: 10
---

# 33 账号中心、权益门禁、AI 控屏与番剧/哔哩哔哩模块审计

## 1. 审计目标、范围、前置基线与扫描方法

优先修正三类会把失败当成完成的路径。退出要区分内存失效和磁盘清除，小窗回收要区分登记移除和底层释放，站点验证要回到原搜索或选集操作。另查二维码截止、开关代际、正则预算、限流和离线状态。只审现有 Android 行为，未提出新产品功能。

以 `F:\Project` 双仓 `main` 和总索引所列双 HEAD 为准。已读双方 `AGENTS.md`、产品 `CONTEXT.md`、报告库入口及本篇引用契约。第 33 题未指定 20261226 专属批次或施工图。对照同轮报告库 `work/full-audit-2026-12-26/reports/23_backup_restore_recovery_and_cred_isolation.md:102–104` 的 F23-04、06 和 `work/full-audit-2026-12-26/reports/25_okhttp_pooling_and_proxy_consistency.md:201` 的 F25-03，排除番剧恢复期间的写入互斥、同步密文备份及跨源认证头策略。本篇仅跟踪正常运行时的身份、会话、解析和业务失败；不占用第 23、25 篇的 `AnimeRepository.kt`、`AnimeSync.kt`、`AnimeNetwork.kt` 改动。

通过 PowerShell 静态读取及 `rg --files -g '*.kt'`、`rg -n`、`rg -c` 建立文件分母，再沿调用者、返回值消费者和测试断言复核。下文路径默认相对源码库。样本仅含源码与文档，不读取真实凭据、抓包或用户资料。无构建、测试、Lint、脚本、网络或设备操作。`completed` 只表示静态审计完成。

## 2. 现状量化画像与热点分布

表内分母为目录递归 Kotlin 文件数，命中为匹配行数，含注释和声明，不等于调用次数。各域独立计量，哔哩账号 5 文件与番剧账号单文件分别在两组复用，不跨组累加。

| 模块与范围 | 指标 | 文件数（命中／分母） | 命中数 |
| --- | --- | --- | --- |
| `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori` 与 `apps/android/src/main/java/com/kiyori/capability/entitlement` | 显式 `enforcedLocally = false` 初始化 | 1/4 | 1，内置描述符 1 个，强制项 0 个 |
| `apps/android/src/main/java/com/kiyori/integration/ai/github` 及 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/GitHubAuthPreferences.kt` | `withLock {` | 2/6 | 12，账号会话 10，设备登录会话 2 |
| `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili` | `withLock {` | 1/5 | 7，集中于账号仓库 |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeBangumiAccount.kt` | `withLock {` | 1/1 | 4，刷新、登录、退出、持会话操作 |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol` 与 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session` | `controlEpoch`，另查 `reserveSlot(` | 6/14，2/14 | 46，其中托管会话 18、协调器 13；预留 4 行含 1 个声明、3 个调用 |
| `apps/android/src/main/java/com/kiyori/feature/anime` | `Regex(detect`、`setOf(403, 429, 503)`、`matchesCaptchaResponse(` | 1/39 | 2 + 2 + 4，其中匹配器 1 声明、3 调用 |
| `apps/android/src/main/java/com/kiyori/platform/bilibili`、`apps/android/src/main/java/com/kiyori/feature/bilibili` 与 `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili` | `retryOnConnectionFailure(false)`、`-352, -412`、HTTP 412/429 联合判断、`Retry-After` | 2/29 | 2 + 2 + 1 + 0，最后一项为源码字面量 |

**账号与权益热点。** `docs/doc-src/contracts/kiyori_account.md:22–28` 规定当前阶段放行。`apps/android/src/main/java/com/kiyori/capability/entitlement/KiyoriEntitlementContract.kt:43–60` 的 `KiyoriEntitlementCatalog` 仅内置 `toolbox.model`。`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:465–486` 的 `requireEntitlement` 先验格式，未强制则直接允许，强制路径才查模块、可信时间、公钥及 `gate === active`。`apps/android/src/main/AndroidManifest.xml:499–501` 非导出，`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriEntitlementProvider.kt:25–43` 的 `call` 还查同 UID、方法和模块，1,500 ms 只包围需强制的查询。展示锁定与实际准入具有不同语义，不据此判定绕过。

- `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountSecurity.kt:137–170` 的 `KiyoriTicketVerifier.verify` 核对签名、主体、设备、公钥指纹、签发与生效时间、同授权 revision 不回退、1–32 个模块。客户端协议期限 1–604,800 秒，服务端默认四小时来自契约，未核实部署。`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:515–531` 的 `currentSessionLocked` 在轮换时复核用户和设备，`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:548–590` 以请求开始的单调时间和启动计数校准，壁钟回拨容差 120,000 ms。
- `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/GitHubAuthPreferences.kt:89–120` 委托会话，`apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubAccountSession.kt:199–269` 的 `claim/commit/refresh/logout` 互斥，消费回调前匹配入口及状态，刷新拒绝旧代及身份变化，401 只标当前代。`apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubAccountSession.kt:44` 的网页尝试期限为 10 分钟。`apps/android/src/main/java/com/kiyori/integration/ai/github/GitHubDeviceLogin.kt:57–93` 在等待后及提交前复核期限，`SlowDown` 至少加 5 秒。与 `docs/doc-src/contracts/github_account.md:37–50` 相符。
- `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountRepository.kt:35–57` 的 `login/refresh` 在验证后检查取消，刷新核 UID，仅明确退出才失效。`apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountRepository.kt:115–148` 对失效记录拒绝转游客，`persistLocked` 在不可取消区先写目录与活动指针再发布。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeBangumiAccount.kt:111–148` 的 `login/logout` 关闭自动写入，`refresh` 传播取消，身份只作投影；`apps/android/src/main/java/com/kiyori/feature/anime/AnimeAutomaticSync.kt:34–39` 在 `withSession` 内复读开关，`apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:210–211` 执行预览前重校 profile ID。符合 `docs/doc-src/contracts/kazumi_anime.md:265–267`，无依据要求四类账号共用一套登录状态。

**控屏热点。** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:74–111` 注册 RUN、WINDOW、OBSERVE、ACT 四项。`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/ScreenControlTools.kt:367–407` 的 `executeObserve` 仅显式请求截图，小窗核对活动任务、句柄与物理屏，单步观察限 4 MiB、5 秒并在 finally 归还租约；`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/ScreenControlTools.kt:437–484` 可能返回语义摘要或图片链接，主屏另走页面与截图工具，不能把小窗限额套给主屏。`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:254–270` 将收尾摘要脱敏并限 120。`docs/doc-src/contracts/accessibility_automation.md:18` 和 `docs/doc-src/contracts/accessibility_automation.md:140` 分别界定模型输入与诊断留存，未证明日志含明文。

- `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:69–88`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:281–299` 定义三屏、闲置 300,000 ms、每 30,000 ms 扫描，按 uptime 计算。仅已收起且不忙的精确快照可领回收权。默认收起倒计时 3 秒，自动销毁 2 秒，保持打开取消倒计时。调度、休眠和释放耗时使五分钟无法作为墙钟完成保证。
- `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/ControlArbiter.kt:26–78` 的 `epochCounter` 从 1 开始，`isEpochCurrent` 同查 AI 所有权。`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PhoneAutomationCoordinator.kt:343–366` 的 `requestHandoff` 等待确认并比较代次，`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PhoneAutomationCoordinator.kt:239–255` 的 `commitOutcomeOnce` 持锁提交。`apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt:1508–1509` 传入 `stepEpoch`。预览另用 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PhoneAutomationCoordinator.kt:530–554` 的 `previewEpoch`，不可当成控制权。`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PhoneAutomationCoordinator.kt:28–29` 限制保留 24 个已结束会话、每快照 60 步。

**番剧与 B 站热点。** `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt:67–105` 的 `update/importRules` 先持久化再发布，资料 16 MiB、规则 500 条；`apps/android/src/main/java/com/kiyori/feature/anime/AnimeModels.kt:195–207`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeModels.kt:236–237` 从 `AnimeRule.parse` 委托校验，导入文件 4 MiB。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:142` 的来源并发信号量为 12，`apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:19–20` 常规解析并行度为 CPU 数减一再钳至 2–4。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:126–142` 的 `execute` 将错误片段限至 512 KiB，成功体 8 MiB，`apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:352–359` 两个客户端调用均限 25 秒。`apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApi.kt:28–32` 和 `apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiApi.kt:23–26` 默认禁连接重试、禁重定向、20 秒，登录及内容响应上限分别为 256 KiB 和 4 MiB。此处只审宿主原生 API，不外推脚本或所有 CDN。

## 3. 制度性与根因诊断

1. **状态提交的依据不统一。** 内存可见、磁盘确认、远端状态是三个事实。账号退出将清除异常与退出成功投影混在一起，票据刷新异常沿用了上次校验结果。扫码在等待前看截止时间，插件在写入前先发布意图。对照 GitHub 已有的提交前代际检查，缺的是由原 owner 在最后一次挂起之后复核。
2. **业务终态与资源可复用性是两个条件。** 仲裁器有代次、精确句柄和一次性业务结果，自动驱逐回调却只返回 Unit，待命逻辑也未消费 IME 恢复失败。`docs/doc-src/contracts/accessibility_automation.md:94–107` 的退出回执要求应覆盖自动路径。
3. **解析和错误传递丢失必要信息。** 验证异常不带操作类型，UI 只能按搜索解释。网络字节数、调度并发已受限，单次动态匹配的计算量未单列。限流消息只剩展示文本，调用者无法利用等待时间。维护这些事实的组件应分别为规则引擎、请求发起页与 API 适配器。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F33-01` | P1 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:329–347` 的 `logout/clearLocalSession` | 删除失败仍发布已退出，且异常跳过后续远端注销；重启可能再读旧记录 | 持久化确认与状态发布分离 | 中 | 需兼容设计 |
| `F33-02` | P2 | `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliLoginController.kt:67–100` 的 `generateQr/poll` | 只在三秒等待前校验截止，临界处可能多发一次轮询并受理迟到结果 | 超时检查位置 | 低 | 否 |
| `F33-03` | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:114–158` 的 `onApplicationReady/setEnabled` | 启动读、乐观写及取消未共用提交条件，菜单或提示词可能与持久偏好不同步 | 派生缓存代际 | 中 | 否 |
| `F33-04` | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:191–224` 的 `reserveSlot`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:857–910` 的 `reapIdleDisplays` | 自动驱逐及回收丢弃释放布尔回执，三屏登记不能证明三屏实体已收敛 | 容量结算缺少释放确认 | 高 | 需兼容设计 |
| `F33-05` | P1 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:1109–1124` 的 `releaseLocked`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt:918–948` 的运行收尾 | 输入法恢复未获确认仍进入普通待命流程，可能过早开放复用 | 释放结果未约束可用性 | 中 | 需兼容设计 |
| `F33-06` | P1 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:289–306` 的 `chapters`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:782–789` 与 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt:419–425` 的验证完成回调 | 选集验证完成后调用搜索解析器，可能覆盖搜索列表且不恢复线路 | 续办上下文丢失 | 中 | 否 |
| `F33-07` | P1 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:160–165` 的 `validateAnimeRule` 与 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:220–235` 的 `matchesCaptchaResponse` | 动态模式仅做语法编译，匹配整段正文缺独立计算预算，复杂规则可能拖慢同批来源 | 资源上限不完整 | 高 | 需兼容设计 |
| `F33-08` | P2 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiApi.kt:142–173` 的 `get`、`apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApi.kt:89–103` 的 `request` | 两端对 HTTP 限流提示不一致，未消费等待指示，手动重试可能再次立即请求 | 限流分类及等待语义 | 中 | 否 |
| `F33-09` | P2 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:489–512` 的 `refreshEntitlementLocked` | 网络异常按 verified 非空发布离线有效，刷新过程中到期的票据可能暂时显示有效 | 失败分支未重验本地状态 | 低 | 否 |

**F33-01。** `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountSecurity.kt:100–103` 的 `EncryptedKiyoriAccount.clear` 删除后检查主文件与备份文件。检查失败会抛异常。内存 `gate/cache/verified` 已清空，这是重要保护，但 finally 仍执行 `render("signed_out")`。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSection.kt:179–194` 的 `perform` 将普通异常映射为网络错误，无法说明本机清除未确认。`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:604–622` 的 `loadLocked` 在新进程读取同源记录并按原验证链检查，仅在文件仍可读且校验通过时可能重新投影。改密也调用同一清理函数，但 `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:322–326` 先收到服务端成功，不能由此推断旧线上会话依然可用。

**F33-02、03。** `docs/doc-src/contracts/bilibili_account.md:35–37` 规定最多三分钟。`apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliLoginController.kt:43–65` 的暂停保留原挑战，`apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliLoginController.kt:108–121` 以 generation 拦截失效发布，无法替代截止时间检查。服务端仍可返回已过期。插件 `enabledGeneration` 只在普通异常回读前比较，等待锁时取消或读回期间换代均可能失配。`apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt:289–300` 从页面协程保存，`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/InputMenuTogglePluginRegistry.kt:127–145` 用同步缓存展示；`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:191` 和 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:209` 的提示钩子也读缓存。`apps/android/src/main/java/com/kiyori/data/preferences/DisplayPreferencesManager.kt:226–228` 缺值默认 true 是现有策略。未证明开关差异能直接触发系统操作。

**F33-04。** 满额选取非忙且无活跃任务的最久闲置项，计入正在打开的预留，按精确句柄排斥重入。三个调用点 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:202–211`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:684–687`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:803–806` 均未向 `reserveSlot` 返还是否已释放。抛异常会关闭预留，但返回 false 和抛异常行为不同。闲置回收由 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:508–513` 的 `claimClosing` 先移除条目，调用返回即追加到 reclaimedIds，生产扫描未使用该列表。`libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerSessionClient.kt:691–709` 的 `releaseDisplay` 先清本地句柄再请求释放，异常可返回 false。无句柄时再次调用可直接返回 true，不能用作旧屏已释放的证明。反证是 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:540–562` 的 `destroyAllDisplaysWithReport` 已区分成功和失败。无法静态断定服务端泄漏、实际超过三屏或用户已收到错误成功提示。

**F33-05。** `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:1057–1069` 的 `revoke` 会核 IME 恢复和撤销代次；`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:1101–1106` 用锁共享终止释放结果。风险只在保留小窗且恢复失败时。`PhoneAgent` 记录 FAILED 后仍调用 `onVirtualTaskFinished`，`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:254–299` 清空 activeRunId；`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:53` 的 `isBusy` 仅依赖该字段。`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:135–154` 复用时会核实存活和交接代次，交接也可能失败，不能宣称用户键盘必然异常。需把恢复未确认与可供复用分开，保留 `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PhoneAutomationCoordinator.kt:294–297` 的 `finishRunCleanup` 归还运行租约。

**F33-06。** `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:237–249` 和 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:289–300` 的搜索与选集在异常带 `cfMitigated` 或状态为 403、429、503 且证据匹配时才转验证，其余明确抛原错误。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:28–29` 的 `AnimeCaptchaRequired` 只含规则与请求。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:585–589`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt:115–135` 正常应写 roads，验证后两个回调只写搜索结果。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeUtilityPages.kt:475–483`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeUtilityPages.kt:512–514` 通过共享窗口显式读取同页 HTML 并清理原窗口；`apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:260–275` 的 API 搜索分支期望 JSON，不能默认验证页 HTML 就是有效 API 数据。另有 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:431–438` 的历史恢复需复核集数与名称。无证据支持对所有 403 自动重试或切源。

**F33-07。** 动态检测类型 3 的保存校验与执行分别编译，运行时额外加忽略大小写和跨行选项。`apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:250–253` 的 `ensureActive` 发生在进入解析前，无法强制停止已开始的同步匹配。`apps/android/src/main/java/com/kiyori/feature/anime/AnimePlayback.kt:168–173` 的 `AnimeBrowserResolver.html` 直接取同页内容，两个验证回调在 IO 调度器调用 `parseSearch`，这条路径没有复用 HTTP 的 8 MiB 检查和常规解析并行度。此为正则耗时及资源竞争的条件风险，无实测耗时、无可利用性结论。不能把语法合法、调度线程或网络超时视为单次匹配上限。

**F33-08、09。** 登录 API 对 HTTP 412/429 给专门提示，内容 API 用通用 HTTP 错误，二者对业务码 -352/-412 都明确失败。`apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiPager.kt:46–75` 的 `loadMore/retry/load` 已在错误时停止自动加载、保留原列表与原页，风险集中在后续显式请求，未发现该路径自动重试循环。权益方面，`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:241–247` 的 `refreshLocalState` 可纠正过期；`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSection.kt:263–273` 仅 FULL/DETAIL 在 STARTED 且有离线期限时每 15 秒复查。`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:212–226` 的 `evaluateEntitlement` 基于展示投影，实际强制门禁另行核时，不把短时错显判为越权。

## 5. 分阶段打磨与重构方案

以下为后续开发建议。每个文件只归一张工单，测试随同一工单提交。标注“拟建”的文件及接口未在当前基线实现。多条发现共用同一个 owner 时合并工单，以免并发修改。先跑已存在的反证夹具，再提交能复现失败分支的测试，最后变更实现。

### Phase 1（低风险快赢）

| 工单 | 独占文件 | 接口、实施顺序与收益 |
| --- | --- | --- |
| T33-A / F33-02 | `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliLoginController.kt`、`apps/android/src/test/java/com/kiyori/platform/accounts/bilibili/BilibiliLoginControllerTest.kt` | 注入单调时钟，以原 180 秒截止计算剩余时间。`poll` 在 delay 后及结果交给 login 前复查期限、取消与本代，过期清除该轮挑战。明确确认后已开始的原子存储仍由账号 owner 完成。避免临界多询。 |
| T33-B / F33-03 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt`、`apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPluginTest.kt` | 在插件内统一 `publishConfirmed(generation, enabled)`，启动读和写后回读都在发布时验代，串行写前拒绝已被替代的意图。取消应传播，禁止把未提交意图当作确认值。让缓存随原偏好更新，保留缺值默认策略，避免菜单与提示词相互矛盾。 |

### Phase 2（核心治本）

| 工单 | 独占文件 | 接口、实施顺序与收益 |
| --- | --- | --- |
| T33-C / F33-01、09 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt`、`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountSecurity.kt`、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSection.kt`、拟建 `apps/android/src/test/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountTransitionTest.kt` | 由同一仓库拆清 `clearLocalSession(): ClearResult` 的 Cleared 与 StorageFailure。先关 gate，清除未确认时保持本进程无凭据且显式报本机存储异常，不渲染清除成功。主动退出时独立执行原定注销并区分结果，避免吞取消；不保存待重发凭据。原加密存储可先原子提交无会话记录再清旧文件，需证明旧读者不会将其作为会话，失败时保留错误，禁止承诺断电后必然清空。刷新 IOException 时按当前 cache 和 verified 调用 `localEntitlementError` 后再投影，过期或缺钥清失效投影，保留仍有效票据。 |
| T33-D / F33-04、05 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/agent/PhoneAutomationCoordinatorTest.kt` | 将 `onEvict/onReclaim` 改为返回已有 `ReleaseResult`，按原句柄、runId 和服务代次在注册表里结算。锁内认领，锁外释放，回锁核原身份。只以已确认释放归还名额，未确认时保留不可操作的原占位并拒绝新开，直到原服务明确消亡或已有通道确认清理。避免锁跨 Binder 或盲目二次释放。`onVirtualTaskFinished` 接收清理结果，IME 未恢复不进普通待命，保留显式关闭能力，运行租约在独立 finally 结束。保持业务终态只写一次。 |
| T33-E / F33-06、07 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimePlayback.kt`、`apps/android/src/test/java/com/kiyori/feature/anime/AnimeRuleEngineTest.kt`、拟建 `apps/android/src/test/java/com/kiyori/feature/anime/AnimeChallengeResumeTest.kt` | 先令 `AnimeCaptchaRequired` 携带仅内存的 Search 或 Chapters(source) 类型，发起页保存原操作代次。`resumeVerified` 按类型调用原解析器，校验当前条目、规则、代次、返回格式和线路后再发布；不合格式明确失败，不自动重放或启动播放。将正常和验证页解析统一纳入既有并行度，读取验证页时在传回前限制大小，禁止截断伪造成功。再由 `validateAnimeRule` 和执行端共用 `compileDetector`。先用内置和获准的脱敏兼容夹具核对模式长度、语法子集及最大输入，超预算时保留原规则并明确报告。优先选有确定复杂度上界的兼容匹配子集；无法证明上界的旧规则须单列兼容审议，不能仅包一层协程超时或静默改写表达式。 |

### Phase 3（长尾清债）

| 工单 | 独占文件 | 接口、实施顺序与收益 |
| --- | --- | --- |
| T33-F / F33-08 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiApi.kt`、`apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApi.kt`、拟建 `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliRequestCooldown.kt`、`apps/android/src/test/java/com/kiyori/platform/bilibili/BangumiTest.kt`、`apps/android/src/test/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApiTest.kt` | 共享纯函数 `parseRetryAfter(value, wallNow)`，分别由原 API owner 保存本次限流截止，按服务端范围隔离登录与内容，对明确 HTTP 429 尊重合法等待值，支持秒数和 HTTP 日期，检查负值、溢出与过期。等待内同范围调用沿原错误出口明确提示，期限到达后仍须原调用方显式发起。缺失指示只报告，412 或业务限制不得自动推定等待期。无需保管 Cookie 或新建网络运行时。 |

## 6. 兼容性、风险与红线核对表

| 核对项 | 白名单与边界 | 回滚与停止条件 |
| --- | --- | --- |
| 账号和权益 | Kiyori Server 持有绑定与授权，主进程仓库持票，图片进程仅查询。保留 `KiyoriEntitlementProvider`、`KiyoriModuleId.TOOLBOX_MODEL`、`enforcedLocally = false`、原票据格式与时钟校验。GitHub 兼容入口、Bilibili 目录与当前 UID、`AnimeSyncCredentials` 及加密材料边界不迁移 | A/B/C 独立撤销代码。新旧读者对空记录语义不一致即停止 C 的存储变更，保留明确失败。不得恢复已退出凭据、复制私钥或撤销用户成功切换。 |
| 控屏与隐私 | `ControlArbiter` 独占控制代次，协调器持运行结果，注册表持名额，Shower 持底层显示。保留旧协议、IME 能力协商、系统授权和精确屏绑定。无截图、节点正文、输入内容、验证码、Cookie、原始响应进入审计 | D 整单回退。先停止新开并确认旧任务及屏幕结算，不能把未确认占位改成空闲，不以重启共享服务、切主屏或重复派发代替确认。 |
| 规则与网络 | `AnimeRepository` 独占资料；保留 schema 1、历史规则、API/XPath、正常来源、用户手动验证、共享 Browser Runtime、`APP_SERVICES` 和原下载/播放器所有权。禁静默切源、直连、降为游客或重试验证 | E、F 按单撤回。规则兼容失败保持原 JSON、来源次序和历史，不批量删规则；过期响应不重放，临时等待状态不落盘。 |
| 受保护基础设施 | Android Kotlin/Compose 与现有 Rust/JNI；版本 `0.1.0 / 1`，应用 ID `com.kiyori`，namespace `com.ai.assistance.operit` 与 `com.ai.assistance.operit.terminal`。保留 `apps/android/src/compatibility/`、AIDL/JNI、native 协议、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`、ObjectBox 版本及 UID 备份 | 工单不得改变稳定标识、数据库和兼容层。`:reader` 不反依赖 `:app`，`:nightmare` 保留原版 MainActivity、HarnessViewModel、执行器及命名空间，`:webtoapp:shell` 保持独立，`libraries/terminal` 仅核父仓边界。 |
| 构建输入与证据 | 保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo 离线能力及 `apps/android/libs/office-runtime-arm64`、AAR、`local.properties`、`work/`。不改根 README、`docs/TODO/history/` 及许可证 | 新克隆缺本地输入时记录待验，禁止据此删依赖、替换为联网方案或改写历史实测记录。 |

## 7. 防退化制度与自动化守卫设计

将下列纯 JVM 断言纳入对应工单，CI 按表中独占文件触发第 8 节同号测试组。首轮基线仅作锚点，不能把已有测试数量当作覆盖率。

- **账号。** `apps/android/src/test/java/com/kiyori/platform/accounts/kiyori/KiyoriTicketVerifierTest.kt:21–46` 已有有效期、设备及修订号断言。C 另用可控时钟和失败存储，模拟删除未确认、新进程重读与刷新跨到期点；断言无凭据投影、清除错误可辨、未过期离线仍可用。`apps/android/src/test/java/com/kiyori/integration/ai/github/GitHubAccountSessionTest.kt:113–143`、`apps/android/src/test/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountTest.kt:51–94`、`apps/android/src/test/java/com/kiyori/feature/anime/AnimeBangumiAccountTest.kt:129` 保留跨代拒绝、取消与失败投影测试，禁止日志快照包含凭据。
- **时间与开关。** `apps/android/src/test/java/com/kiyori/platform/accounts/bilibili/BilibiliLoginControllerTest.kt:12–49` 有切换、恢复和服务端过期三项，A 增加等待跨截止及迟到确认。B 在 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPluginTest.kt:104` 的四工具契约外加入启动读延迟、等待写锁取消、失败回读与新写交错，断言最终偏好与上屏、提示钩子一致。
- **控屏。** `apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt:71`、`apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt:166` 覆盖预留与回收中的排斥，`apps/android/src/test/java/com/kiyori/runtime/tools/agent/PhoneAutomationCoordinatorTest.kt:268` 覆盖交接后旧代失效。D 用确定次序的假回执分别返回成功、false、异常及迟到确认，断言按唯一实体去重后占用加新开预留不超过 3，失败不进已释放列表、旧确认不释放新会话、IME 未恢复不待命。抓取测试日志只检查合成标记是否消失，不记录画面。
- **规则。** `apps/android/src/test/java/com/kiyori/feature/anime/AnimeRuleEngineTest.kt:122–127` 已覆盖搜索 403 验证，`apps/android/src/test/java/com/kiyori/feature/anime/AnimeRuleEngineTest.kt:312` 覆盖非法配置。E 以合成静态内容覆盖搜索和选集两列、挑战头和正文两种证据、无证据错误、迟到返回与格式不符。用计数型假匹配器验证超预算输入不会进入执行器，常规与验证页共用并发限制；耗时单列设备验收。
- **限流。** `apps/android/src/test/java/com/kiyori/platform/bilibili/BangumiTest.kt:78–102` 的旧搜索和同页重试、`apps/android/src/test/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApiTest.kt:62` 的错误脱敏保留。F 用内存响应与虚拟时钟统计等待前后请求次数。对 429、412、业务码、畸形等待值、取消逐一断言，禁止新自动请求、跨服务连带阻塞和原始响应外泄。

## 8. 后续实测与 `verification_pending` 清单

下列命令均为建议，需在具备授权和完整本地输入的源码根目录串行执行。带“拟建”测试须先随对应工单落地。JVM 只使用本地替身；设备项用已经隔离的测试机、合成数据和本地夹具，禁止连接生产账号及真实第三方站点。设备命令只定位或启动采样，仍须完成同行操作与判据。

| 编号 | 状态 | 建议命令 | 操作与验收判据 |
| --- | --- | --- | --- |
| V33-01 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriAccountTransitionTest" --tests "*KiyoriTicketVerifierTest" --tests "*KiyoriEntitlementCatalogTest"` | C 拟建转换测试。清除异常不报成功，重读结果可辨；跨截止网络失败不显示有效，未到期正常。有效模块现行准入策略不变。 |
| V33-02 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*GitHubAccountSessionTest" --tests "*BilibiliAccountTest" --tests "*AnimeBangumiAccountTest"` | 原三类身份夹具。迟到提交不能恢复旧账号，保存失败保留原记录，网络失败不伪造连接。 |
| V33-03 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*BilibiliLoginControllerTest"` | A 扩展夹具。截止前不足 3 秒、等待后到点和后台恢复三组不再发过期请求，旧结果不提交。 |
| V33-04 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*NativeScreenControlPluginTest"` | B 扩展夹具。启动慢读、取消、连续相反写入后，菜单与提示跟随已确认偏好，四项工具契约不变。 |
| V33-05 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*VirtualDisplayRegistryAndResolverTest" --tests "*PhoneAutomationCoordinatorTest" --tests "*ScreenControlHardeningRegressionTest"` | D 扩展夹具。299,999 ms 不回收，300,000 ms 仅收起空闲可认领；释放未确认不补位，旧 epoch 不可提交，任务租约最终释放。 |
| V33-06 | verification_pending | `adb shell dumpsys display` | Android 12+ 具备 IME 协商能力的隔离设备，仅核对合成显示数量。三屏满额、撤销、保持、收起后持续唤醒跨下一轮扫描、模拟释放未确认再恢复；对照登记与实体数量，核对键盘恢复或标明失败且禁止复用。禁止保存完整转储。 |
| V33-07 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*AnimeChallengeResumeTest" --tests "*AnimeRuleEngineTest"` | E 拟建续办测试。两个页面的搜索只更新搜索、选集只更新线路，旧代和普通拒绝不恢复；超限明确失败，合法历史规则输出一致。 |
| V33-08 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*BangumiTest" --tests "*BilibiliAccountApiTest"` | F 扩展夹具。明确等待期间不重复发包，其他服务不受影响，期满无自动重试，手动重试同页，错误无明文。 |
| V33-09 | verification_pending | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 完整本地输入就绪后核对 `build/android/app/outputs/apk/debug/app-debug.apk`，确认编译及受保护标识不变。另在隔离机用合成账号重复退出失败与冷启动，确认无误报；构建成功不代替设备检查。 |
| V33-10 | verification_pending | `adb shell dumpsys gfxinfo com.kiyori framestats` | 设备离线加载普通及预算边界的获准规则夹具，分别测单来源、12 来源、验证回调与取消。结合本地采样器检查主线程无正文解码或动态匹配，记录匹配耗时分位数、取消后占用和帧时，不以帧统计单独证明计算上界。 |

### 可核验源码摘录

#### F33-01 · clearLocalSession

`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:342-346`

```kotlin
        try {
            store.clear()
        } finally {
            render("signed_out")
        }
```

本地清除抛错仍会发布退出态，异常返回也会截断上层注销流程。应分别核对持久清除回执与重启读回，界面变化不能证明删除成功。

#### F33-02 · poll 的截止检查

`apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliLoginController.kt:78-82`

```kotlin
        while (System.nanoTime() < qrDeadlineNanos) {
            delay(3_000)
            val result = repository.pollQr(challenge.key)
            currentCoroutineContext().ensureActive()
            when (result.status) {
```

进入循环后再等待三秒，协程仍活动并不证明挑战仍有效。验收应把跨过期限的等待与迟到响应分开覆盖。

#### F33-03 · onApplicationReady 的首次读取

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:117-120`

```kotlin
        scope.launch(Dispatchers.IO) {
            runCatching {
                enabledCache = DisplayPreferencesManager.getInstance(appCtx).enableScreenControlPlugin.first()
            }
```

首次读取直接写缓存。让它晚于新开关写入返回，检验菜单是否仍与最近确认值一致。

#### F33-03 · setEnabled 的乐观发布

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:138-141`

```kotlin
        val generation = enabledGeneration.incrementAndGet()
        enabledCache = enabled
        notifyStateChanged()
        return writeMutex.withLock {
```

代次和通知先于互斥区。在等锁期间取消也应收敛到有效值，保留更新代的选择。

#### F33-04 · reserveSlot 的驱逐结算

`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:215-218`

```kotlin
        try {
            onEvict(victim)
            removeEntry(victim.agentId, victim.sessionHandle)
            return slot
```

回调正常返回就移除登记并交出名额。第 193 行的 Unit 回调无法表达释放返回 false，异常清理分支不能覆盖这种情况。

#### F33-04 · ensureReaperRunningLocked 的回收回调

`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:907-910`

```kotlin
                reapIdleDisplays { victim ->
                    runCatching { VirtualDisplayOverlay.hide(victim.agentId, cancelAutomation = false) }
                    releaseUnderlyingDisplay(victim.agentId, expectedSessionHandle = victim.sessionHandle)
                }
```

第 860 行的 onReclaim 同样只接收 Unit。应按原句柄核对底层释放结果，再决定回收计数。

#### F33-05 · releaseLocked 的恢复判定

`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:1117-1120`

```kotlin
            if (!restored && imeEpoch == epoch) {
                return ReleaseResult(CleanupState.FAILED, "未能确认小窗已恢复本地键盘。")
            }
            imeEpoch = 0L
```

相同代次恢复未获确认时会明确报告 FAILED。后续复用判断应消费这个结果。

#### F33-05 · PhoneAgent 的 onVirtualTaskFinished 调用

`apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt:939-944`

```kotlin
                    VirtualDisplayRegistry.onVirtualTaskFinished(
                        context = context,
                        agentId = agentId,
                        runId = runId,
                        success = completionVerified,
                        summary = finishSummary,
```

保留显示分支传入业务核验结果。第 925–932 行虽记录清理状态，验收还需检查失败时是否仍可普通复用。

#### F33-06 · chapters 的 AnimeCaptchaRequired

`apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:294-297`

```kotlin
            if (e.cfMitigated || (e.code in setOf(403, 429, 503) && kotlinx.coroutines.withContext(animeRuleParsingDispatcher) {
                    matchesCaptchaResponse(rule, e.bodySnippet)
                })) {
                throw AnimeCaptchaRequired(rule, request)
```

选集请求也能发出验证要求。恢复时应保留原线路和来源，验证结束本身不能确定原操作。

#### F33-06 · AnimeScreen 的 AnimeVerificationDialog

`apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:782-785`

```kotlin
    captcha?.let { request -> AnimeVerificationDialog(request,{ captcha = null }) { html ->
        run("读取验证结果") {
            val verified = withContext(Dispatchers.IO) { engine().parseSearch(request.rule,html,request.request).map { it.copy(ruleKey = request.rule.key) } }
            sourceItems = sourceItems.orEmpty().filterNot { it.ruleKey == request.rule.key } + verified
```

该回调解析搜索并改写来源列表。选集验证样本必须只恢复原选集，搜索列表保持不变。

#### F33-06 · AnimeSourcePage 的 AnimeVerificationDialog

`apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt:420-423`

```kotlin
        AnimeVerificationDialog(request, { captcha = null }) { html ->
            run("读取来源验证结果") {
                results = withContext(Dispatchers.IO) { engine.parseSearch(rule, html, request.request).map { it.copy(ruleKey = rule.key) }.distinctBy { it.source } }
                loadedSearch = submitted to revision
```

另一入口也发布搜索结果和已加载标记，两个入口均需覆盖搜索、选集和已失效请求。

#### F33-07 · matchesCaptchaResponse

`apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:226-229`

```kotlin
            val matched = if (detect.isNotEmpty()) when (captcha.optInt("captchaDetectType", 1)) {
                2 -> raw.contains(detect)
                3 -> Regex(detect, setOf(RegexOption.IGNORE_CASE, RegexOption.DOT_MATCHES_ALL)).containsMatchIn(raw)
                else -> xpath(root, detect, queries).isNotEmpty()
```

类型 3 将整段 raw 交给同步匹配。第 164 行能编译表达式并不能证明计算预算受控，耗时仍待测。

#### F33-08 · BangumiApi.get 的 HTTP 分支

`apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiApi.kt:157-160`

```kotlin
                override fun onResponse(call: Call, response: Response) {
                    val result = runCatching { response.use {
                        if (!it.isSuccessful) throw BangumiException("哔哩哔哩请求失败（HTTP ${it.code}）")
                        val source = it.body.source()
```

非成功响应直接报告 HTTP 状态。测试应分开核对服务端等待提示与业务码，不能据此推定存在自动重试。

#### F33-08 · BilibiliAccountApi.request 的 HTTP 分支

`apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliAccountApi.kt:91-93`

```kotlin
                            if (!it.isSuccessful) throw BilibiliAccountException(
                                if (it.code == 412 || it.code == 429) "哔哩哔哩暂时限制了请求，请稍后再试" else "登录服务请求失败（HTTP ${it.code}）",
                            )
```

登录侧有专门提示，但该分支没有计算下次允许时间。验证时区分 429 的合法等待值与没有等待依据的 412。

#### F33-09 · refreshEntitlementLocked

`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:509-512`

```kotlin
        } catch (error: IOException) {
            render(if (verified != null) "active_offline" else "network_error")
            throw error
        }
```

网络异常分支只按已验对象是否存在发布离线状态。用刷新期间跨过期限的样本核对展示，实际强制门禁另验。
