---
id: "50"
wave: 10
title: "面向后续主开发机实施期的《无冲突可执行工单总集》"
category: "全仓审计汇总与实施交接"
scope: ["work/full-audit-2026-12-26/reports", "10-重构与演进方案", ".github/workflows", "ci", "apps", "libraries", "buildSrc", "crates", "extensions", "tools", "docs"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-c-docs-standard", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 2
verification_pending_items: 8
---

# 50 面向后续主开发机实施期的《无冲突可执行工单总集》

**从 W001 开始。** 先在两条技术流程恢复全新工作区的检查顺序。W002 同期只读取证。本文完成的是静态审计与工单分配，所有实施、构建、远端与现场验收均为 `verification_pending`。

[阶段与依赖](#start) · [工单卡](#cards) · [G → 主单](#groups) · [旧图与治理项](#prior) · [唯一写集](#locks) · [硬限制](#limits) · [命令与守卫](#commands) · [交付核验](#validation)

## 1. 审计目标、范围、前置基线与扫描方法

把 01–45 的 P0/P1 交给可以直接领取的维护单，承接 [46 主库](46_synthesis_dedup_and_conflict_resolution.md)、[47 排期](47_synthesis_priority_roadmap_and_roi_matrix.md) 与 [48 仲裁](48_synthesis_redlines_and_compatibility_audit.md)。用原 F、V 串联 49 的证据矩阵，本文只持施工分配，不另建验证状态源。每个 W 是同一责任方的文件集合，可以拆成有序提交。每个 G 恰好一个主单，所有协作者只在自己的文件内落地。没有新产品功能、对外发布或 Git 写入授权。

- 在 F 盘同名结构读取两库 AGENTS、产品 CONTEXT、报告库语义与目录、`docs/doc-src/dev-core/QUALITY_VALIDATION.md` 及 `docs/doc-src/dev-core/android_validation.md`。逐篇读盘，分开解析第 4 章优先级、第 5 章原单、6–7 章限制与第 8 章 V。由 46 主表回连原 F，检查原位置列明确写出的首行号是否在当前文件内。范围只验首坐标，逐处符号和因果以原专题及下文直接复核为准。
- 对照五个归档目录的 report.md、report.json 与所列 work/blueprint.md 原稿，旧 ID 以 JSON 为准。A 的进程和 UI、B 的架构与日志、C 的文档、D 的控件与窗口、E 的性能包体各有前置复核，旧证据不自动继承。本篇新增文件级互斥、发布先后和阻断归属，不复算历史收益。正式批号可查报告库 `_catalog` 同名 JSON。

| 旧图 | 归档正文与条目 | 原稿 | 全部 / 高优 |
| --- | --- | --- | --- |
| A | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.json) | [施工图](../../20261226-blueprint-a-subprocesses/blueprint.md) | 13 / 10 |
| B | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.json) | [施工图](../../20261226-blueprint-b-arch-deadcode/blueprint.md) | 5 / 4 |
| C | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.json) | [施工图](../../20261226-blueprint-c-docs/blueprint.md) | 2 / 2 |
| D | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.json) | [施工图](../../20261226-blueprint-d-ui-gaps/blueprint.md) | 4 / 2 |
| E | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.json) | [施工图](../../20261226-blueprint-e-perf-apk/blueprint.md) | 3 / 2 |

源码根为 Kiyori，除报告库链接外所有文件采用该根下正斜杠相对路径。静态读取用 PowerShell、rg，未执行仓库脚本、下载、构建、测试或设备操作。terminal 只审父仓边界，忽略项、本机依赖与子模块实体缺失不据此定缺陷。交接到不同 SHA 先核差异和真实物理路径，禁止直接沿用旧行号或文件锁。

## 2. 现状量化画像与热点分布

01–45 原始 375 条，P0/P1/P2 为 1/201/173，原 V 共 388。46 的 371 组中取 P0/P1 共 201 组，关联 202 个高优 F。G121 合两条 P1，G019 和 G020 各带一个 P2 别名，故可回查 204 个原键。其他 P2 不因本表缺位视为消除。另有 A–E 高优 20 条、46–48 自身 P1 共 10 条，均另列。第 4、8 章只计本篇治理发现和独立验收。

对高优位置列中反引号内可解析的 `path:line` 逐处计数，334 个首坐标涉及 249 个文件，当前静态存在且未越行。重复锚点按出现次数计入，单独文字补述的行号不重复计入。下表右侧为实施许可上限，含测试、配置与合规生成产物。两侧口径不同，定位行不自动产生写权。

| 产品根范围 | 定位文件 | 首坐标 | 现有 | 现有生成物 | 拟增 | 拟生成 |
| --- | --- | --- | --- | --- | --- | --- |
| apps/android | 154 | 212 | 286 | 8 | 146 | 1 |
| apps/web-chat | 3 | 6 | 5 | 0 | 3 | 0 |
| apps/codex-runtime | 1 | 1 | 2 | 0 | 1 | 0 |
| apps/antigravity-runtime | 2 | 3 | 4 | 0 | 1 | 0 |
| libraries/reader | 24 | 25 | 83 | 0 | 25 | 0 |
| libraries/webtoapp/upstream | 19 | 20 | 0 | 0 | 0 | 0 |
| libraries/webtoapp | 3 | 3 | 8 | 2 | 18 | 0 |
| libraries/nightmare | 1 | 1 | 6 | 0 | 1 | 0 |
| libraries | 11 | 16 | 20 | 0 | 4 | 0 |
| tools | 3 | 8 | 16 | 0 | 8 | 0 |
| buildSrc | 3 | 4 | 1 | 3 | 15 | 0 |
| ci | 6 | 7 | 22 | 0 | 30 | 0 |
| .github | 2 | 8 | 2 | 0 | 0 | 0 |
| config | 0 | 0 | 0 | 0 | 2 | 0 |
| extensions | 6 | 6 | 14 | 12 | 0 | 0 |
| docs | 7 | 8 | 40 | 0 | 0 | 0 |
| crates | 3 | 5 | 5 | 0 | 0 | 0 |
| 其他及根配置 | 1 | 1 | 2 | 0 | 0 | 0 |
| 合计 | 249 | 334 | 516 | 25 | 254 | 1 |

**Top 热点。** 以下按同一路径的显式首坐标计。符号归属与文件锁分开，热点不代表耗时。

| 源码抽样 | 首坐标次数 | 唯一写手 | 共同结算点 |
| --- | --- | --- | --- |
| `tools/android/select_targeted_tests.py:86` | 6 | W003 | select 与真实消费者 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:538` | 6 | W022 | 静默与恢复副本 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4161` | 5 | W027 | 事务与旧代封口 |
| `.github/workflows/pr-check.yml:115` | 5 | W001 | 路径、执行与判定 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:88` | 4 | W043 | 服务终态与客户端确认 |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:3260` | 4 | W042 | 焦点、悬浮交接与歌曲进度 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:111` | 4 | W020 | 持久化、停止与草稿 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2504` | 4 | W032 | 发布与删片 |

91 张主责卡共 796 条唯一规范文件路径。对已存在条目逐项检查叶文件，未出现的路径限拟增或拟生成。将反斜杠换正斜杠、按不区分大小写比较，重复 0。词法唯一只对当前快照负责， junction、硬链接、生成输出与多工作区共享目录须在开发机再验。以下 G 和 V 链接以稳定键为准，可在[总索引](../00_MASTER_INDEX.md)进入原文。

## 3. 制度性与根因诊断

1. 领域单把“观察到问题的文件”“产生该文件的来源”和“获准写入的文件”放在同一列。`tools/webtoapp/configure_build.py:63,95,185` 还会写任务和两份 Gradle 脚本。只检查手工补丁可能漏掉下一次再生的覆盖。W008 一起管理生成源和五个输出，W028 专管有界适配。
2. 互斥文件只能防覆盖，无法证明发布安全。`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:113,213,251` 已有进程内锁与写入口。`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:786,811,319` 的 attachBaseContext 取语言早于 onCreate 内恢复。单独验任一方仍不知道早期读端是否静默，需按提交接口、逐入口接入、联合确认三步交付。
3. 原测试粒度比文件分配更细。`tools/android/select_targeted_tests.py:12–16,148–163` 的 MODULES 只有 app、reader、webtoapp，main 打印候选即返回。`tools/webtoapp/test_integration.py:10` 是顶层 import integration。即使测试真实存在，按错误目录收集也会失去覆盖。交付必须把命令、实际选中、执行结果与同一候选绑定。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F50-01 | P1 | `.github/workflows/pr-check.yml:36,63,127`、`.github/workflows/android-build.yml:112,123,136` | 共享工作流若把准备、选路、验收一次上齐，首单失去可独立判定的冷检出结果 | 未隔离初次准入与后续门禁 | 中 | 需兼容设计 |
| F50-02 | P1 | `tools/webtoapp/configure_build.py:63,95,185`、`tools/webtoapp/integration.py:77,79,104,128` | 静态路径锁可能绕开再生来源或将固定输入误领为维护面 | 缺生成链唯一持有人 | 中 | 需兼容设计 |
| F50-03 | P1 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:251,497`、`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:319,811` | 将协调器交付视为静默验收会漏首读，反向等待整单又可能互相阻塞 | 缺分步交接和启用条件 | 高 | 需兼容设计 |
| F50-04 | P2 | `tools/android/select_targeted_tests.py:150–163`、`tools/webtoapp/test_integration.py:10` | 同名测试命令与实际发现集未绑定，可能将建议或空跑记为结果 | 收集口径 | 低 | 否 |
| F50-05 | P2 | `apps/android/build.gradle.kts:1617–1622`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91,1402` | 同一构建文件跨阶段修改会使原处理器对照失去可重建性 | 缺冻结样本和撤回单元 | 中 | 需兼容设计 |

**F50-01。** G345 的直接阻断已由 F44-01 计 P0。本条关注施工顺序。check_submodule 在 `ci/script/check_formal_readiness.py:96–106` 能验证 URL 和 gitlink，却不能提供文件。266 行需要 TerminalManager，302–319 行另需 SSHFileConnectionManager。W001 的首个提交只准备受信固定对象并保留两处断言。验证后才接其他策略，禁止用候选自改的策略作证。

**F50-02。** 原始来源有哈希和登记，防止无意覆盖，但不能推导出日常修改许可。构建生成器由 W008 负责，适配源由 W028 负责，两者共享的构建物化必须串行。任何需要改固定补丁或业务语义超出合同的分支在本计划停线，其他无关项可以推进。

**F50-03。** withExclusiveMaintenance 保护本进程路径。跨进程还必须覆盖首次访问、禁止新开、等待旧写退出以及重新启动的恢复决议。W022 先交协议，不立即启用替换。W023 和各领域回传真实入口证据后，W022 分别复验 R09、R10。S3 若改首读，重跑相同反例，不反向依赖下一阶段。

## 5. 分阶段打磨与重构方案

<a id="start"></a>

### 三期、六个阶段与放行条件

| 阶段 | 领取顺序 | 联合验收与停线点 |
| --- | --- | --- |
| Phase 1 · Stage 0 恢复准入 | W001 首提交。W002 仅复核历史两项 | M0 两条流程冷树正反例、固定对象、远端结果分开确认。缺任一不放行，V47-01 |
| Phase 1 · Stage 1 反馈与隔离 | M0 后 W003，随后 W004–W019 和 W002 的已证修正 | M1 消费者齐、测试与正式目录隔离、代理和凭据拒绝可证。V47-02 至 V47-04 |
| Phase 2 · Stage 2 事务和结果 | M1 后 W020、W021 各自验回合。W022–W040 按协议和领域分批 | M2 回执无假成功、所有写者静默、旧代与未决可解释、恢复不跨代。V47-05 至 V47-07 |
| Phase 2 · Stage 3 运行时与生命周期 | M2 后 W041–W071。重验 W023、W028 的运行时部分 | M3 迟到、死亡、取消、首窗和资源释放各有证据，JNI 真包可用。V47-08 |
| Phase 3 · Stage 4 交互闭环 | M3 后 W072–W087。先外观与反馈，再窗口与页面 | M4 真实来源、预测返回、IME、读屏、语言与恢复逐页签收。V47-08 |
| Phase 3 · Stage 5 成本与长期治理 | M4 后 W088–W091，前期持有人串行收差量 | M5 相同输入、套件、版本、ABI 和签名策略对照，无收益撤试验。V47-07 至 V47-09 |

**按入口和交付分开判定。** 表中前置是开始该卡所需的接口或已冻结输入。S1 及以后同时要求上一个 M 对本分支通过。可提前准备隔离夹具，不能越门启用。跨阶段持有人在后续节点只交当前阶段所需的补丁，不能把整张卡关单当成下游开工条件。全局里程碑须所有适用分支通过，缺证分支保持待验。

1. W001 的顺序修正 → M0 → W003 → R03–R06。W001 先按本单的冷树专测与受信预检核验，完整 C 在受信输入就绪后执行。W001 后续吸收守卫、R8 与结果汇总独立提交，不用这些提交为首次准入背书。W013 开工前停止向既有受保护目录物化。W019 先校现状，行为变化后由该写手同步权威入口。
2. W022 协议草案 → W023 及 W010 等所有首读入口接入 → R09 真实静默 → R10 整批预检。W024、W026、W027、W034 的关闭和兼容证明并入分域恢复演练 → M2。W011 在 S1 做路由，S2 接 W027 的代际封口。W022 后继只改自己的协议实现。
3. W023 冷启变动重放 R09/R10。W065 公共测试先行 → W066–W069 → W071 回调清单 → W008 补工坊规则 → S5 真包对照。W024 的原 kapt 37 基准 → 独立迁移验收 → W090 类型化任务 → W024 仅 Room 处理器试验。每个箭头都指向一个新提交或验收节点。
4. 表中显式前置仅指较小编号。协作栏是签收与文件委托，互验双方可以同批签收，禁止把它自动转成双向开发依赖。文件卡中步骤按叙述顺序提交。每次仅切一个受测变量，有生产语义差异先停切换。

<a id="cards"></a>

### 标准工单卡

工单由下表、同号文件表和第 7 章命令行共同构成。按 W 键检索可一次取齐。责任方是该行领域维护人。锁数是写入上限，测试和拟增项均计入。所有卡默认执行 R48-01 至 R48-10，右列另点名高风险条款。每卡先用下列负例建立失败夹具，最小修改后复测。全卡状态均为 `verification_pending`。

#### S0 恢复准入

| 工单 | 阶段 | 前置工单 | 唯一主责与锁数 | 改造切口、目标接口与顺序 | 守卫、验收与回滚 | 重点 R48 条款 |
| --- | --- | --- | --- | --- | --- | --- |
| W001 | S0 | 无 | CI 与准备 · R01 · 13 | 先以受信基准核路径、精确 URL 和候选 gitlink，再在各自的原工作树准备固定对象，复核实体与对象后调完整 readiness。首提交只修顺序，保留 PR 双父与 ARCH014。M0 后再接 W005、W013、W014、W015、W071 的结果，由 canDistribute 按原事件决定制品范围 | 空树正例两流程均到硬断言。缺对象、URL 漂移、来源未验、任一报告过期或失败均拒绝。撤接线同时停发，保持源断言 | R48-09 |
| W002 | S0 | 无 | 旧 B · 日志与桥 · 8 | 与 W001 并行仅查 P0-LOG、P0-JS，分别追 onConsoleMessage、getModelsListInternal 和动态注册。已证残差等 M0 后按字段白名单改输出。S1 接 W012 的取消与跳转规则，弹窗销毁另测 | 两套合成标记均不进入诊断，未找到调用不能记安全。撤新增字段，停受影响交付，不恢复原文 | R48-02、R48-03、R48-05、R48-09 |

#### S1 反馈与隔离

| 工单 | 阶段 | 前置工单 | 唯一主责与锁数 | 改造切口、目标接口与顺序 | 守卫、验收与回滚 | 重点 R48 条款 |
| --- | --- | --- | --- | --- | --- | --- |
| W003 | S1 | W001 | 选测 · R02 · 6 | targets_for 返回模块、类和理由并集。补工具箱两跳、阅读宿主、协议两配套、Nightmare 与工具自测。删除及新增同查，显式类失效提升到本模块全量 | 正反路径逐一比独立预期，空集和遗漏不准缩选。撤映射，补跑所有受影响套件 | R48-04、R48-09 |
| W004 | S1 | W003 | 账号 · R03 · 4 | clearLocalSession 先关权益使用，分开本机落盘、远端退出与呈现。重启只认安全存储确认 | 注入清除失败不得显示成功，远端失败也不重开权益。撤展示接线，维持会话隔离 | R48-02、R48-03、R48-06 |
| W005 | S1 | W003 | 示例交付 · R04 · 5 | plan_outputs 在写前冻结正式清单，测试只在独立空目的根物化。normal、test、额外包含逐一对照提交内容与包内集合，同步 ci 说明 | 交替两轮正式目录字节不受测试影响。越界停包，撤缓存和测试物化，不从主目录补件 | R48-05、R48-07、R48-09 |
| W006 | S1 | W003 | 播放器设置 · R05 · 2 | 弹幕秘密只在当前输入会话存活，从可恢复状态排除，离场清空，原已保存值仍委托加密存储 | 旋转及进程重建不回填合成草稿，已保存身份不丢。撤界面接线，保留禁止保存断言 | R48-02、R48-06 |
| W007 | S1 | W003 | 阅读传输 · R06 · 8 | 先对照阅读来源，统一平台证书和主机校验，再把 ReaderProxyBridge 结果分成已决与未决，两个 Cronet 适配器发起前拒未决 | 合法代理与显式规则保序，异常无直连，隔离正反样本与设备一致。暂停问题来源，不恢复宽松校验 | R48-03、R48-04 |
| W008 | S1 | W003 | 工坊构建（01-B/D） · 14 | 生成源先注入解释器，generate 不碰执行期 Project。原生输出按 expectedAbis 一一核名，proto 和模板只同步本轮独占目录。S3 为 W071 补 consumer 接线和 Node 回调规则 | 配置缓存第二轮复用，重命名无残影，重复或缺 ABI 拒绝，独立壳四 ABI 分验。按生成源与对应产物成对撤 | R48-04、R48-05、R48-07 |
| W009 | S1 | W003 | 下载测试 · 1 | Round2DownloadVerificationTest 分离两台夹具，确认客户端读阻塞后退第一段，retryDelay 闸门命中再取消 | 取消后无追加请求，另留默认真时钟回归。未抵达阶段判失败，撤夹具切换不延长超时掩盖 | R48-03 |
| W010 | S1 | W003 | 诊断字段 · 6 | MemoryDocumentsProvider 的两条链路及阅读解析、模型配置只交类别和错误码，拒绝把异常原文交给下游 | 文档 ID 与配置标记不出现，故障分类仍可区分。撤新格式字段并保留拒绝。MNN 接 W066 | R48-03、R48-05、R48-09 |
| W011 | S1 | W003 | 网络路由 · 9 | 在计划推理和题库 builder 应用 AI_SERVICES，requiredRoutedBuilder 仅委托已有 manager，未装配不缓存。Mihomo 探活改用单调截止，保留显式直连规则 | 缺决策、取消与系统候选分别取样，墙钟跳变不延长探活。撤缓存优化，失败保持可见。本单独写题库向量入口，S2 为 W027 接按代封口 | R48-02、R48-03 |
| W012 | S1 | W003 | 网络凭据 · 14 | OutboundCredentialPolicy 逐跳查域、授权和 Cookie，有副作用的请求禁重放。Call.await 取消时关闭未交付响应，下载移动前复查取消。清单查询由 W002 同步接入 | 跨目标无多余头，取消前后各只关闭一次。撤资源复用与适配，停不安全转发 | R48-02、R48-03 |
| W013 | S1 | W003 | 依赖准备 · 3 | 从受信记录取摘要，验证归档成员和目标根后才向全新隔离区展开。禁止在已有受保护根调用清空逻辑 | 摘要不符、链接、来源不明与半准备都不改原件。撤物化候选，输入未验证则拒绝 | R48-07、R48-09 |
| W014 | S1 | W003 | CI 路由与制品 · 10 | 以可信基准比较语义增量，launcher 正反路径覆盖，Node 实测清单与必需集合对账。审计结果交 W001 的 check_gate_results，只有原允许事件和对象可分发 | 新增、删除、同数替换、手工构建缺审计及外来 PR 逐个反例。撤路由收窄，保留拒发 | R48-05、R48-09 |
| W015 | S1 | W003 | Lint 维护 · 15 | 先按可信旧树比较实例多重集和坐标，安全项与静态持有按具体生命周期逐条出证，Nightmare 只收紧自有资源翻译豁免。S5 已证条目才减基线，所有摘要调整均须独立复审 | 净数相等也拦新增，生成项只交源维护，UID 与旧候选无删权。撤误报规则，保持旧门槛，不重录覆盖 | R48-02、R48-05、R48-07、R48-09 |
| W016 | S1 | W003 | 扩展发送 · 36 | 逐包实现 projectFailure 的最小字段，写请求禁自动重发。QQBot 用 decodeSendReceipt 区分确认、拒绝与未知。正式产物交 W005 核清单 | 无效成功体不记送达，超时不再投递，合成标记不出包。撤对应源码与分发物，停危险写入口 | R48-03、R48-05、R48-07 |
| W017 | S1 | W003 | 网页卡片 · 2 | CustomXmlRenderer 统一交 SafeHtmlCard 的受限渲染边界，保留合法文本、链接和原消息身份 | 用本地允许与拒绝夹具核所有入口，拒项无额外导航。撤呈现候选，保持拒绝 | R48-03、R48-05 |
| W018 | S1 | W003 | 备份排除 · 6 | 按用途同时约束两代系统备份规则与 BackupEntryPolicy，旧 AnimeSync 迁移只委托凭据 owner。原始快照交 W022 | 两种系统模式及旧迁移均不带设备凭据，普通可迁数据仍完整。撤筛选候选，未证不得导出 | R48-03、R48-06 |
| W019 | S1 | W003 | 文档 C 与 45 · 37 | 依次复核目录同步、迁移和权限，按真实层级、清理、端点与失败语义修订。对照 settings 的 18 项与示例脚本，校同号和完成态，目录由源生成 | 逐入口用可见标签和所有者互证，双向链接与结构检查全过。撤本次段落及目录差异，不改历史和根 README | R48-08 |

#### S2 事务和结果

| 工单 | 阶段 | 前置工单 | 唯一主责与锁数 | 改造切口、目标接口与顺序 | 守卫、验收与回滚 | 重点 R48 条款 |
| --- | --- | --- | --- | --- | --- | --- |
| W020 | S2 | W004 | 对话提交 · R07 · 6 | persistFinal 返回已确认消息，通知、朗读和 UI 共用同一快照。stop 按轮拒旧，草稿 checkpoint 按会话绑定提交代 | 最终写失败不报完成，朗读失败不重写，跨停止窗口不误清其他草稿。撤发布接线，未知保持待核 | R48-02、R48-03、R48-06 |
| W021 | S2 | W017 | 网页回执 · R08 · 6 | settleSend 锁会话、派发代和请求，先分未发与未决。decodeEvent 校真实 chatId，finishUpload 核尝试代和附件身份，组件只读结果 | 首帧前断开只发一次，换窗后旧拒绝不影响新会话，错附件不就绪。撤渲染，不清未决 | R48-02、R48-03 |
| W022 | S2 | W018 | 恢复协调 · R09→R10 · 15 | 先交 admitStorage 与单调截止，维护意图置恢复集外。W023 接线复核全入口后才验 R09。R10 用 prepareRollback 对账全部副本再动原件。映射失效、快照排除及领域静默分批演练 | 两次签收。新开被拒且旧写全退，末件损坏时完好原件零改动。停新写、排空，留 journal 和原代，已验同卷副本方可恢复 | R48-02、R48-03、R48-06、R48-07 |
| W023 | S2 | W022 | 启动与外观（48-E） · 19 | 接 W022 的协议提交，在 Provider 首读前判身份与恢复决定。S3 再由主偏好发布完整 revision，readConfirmedUtilityAppearance 仅给确认投影，故障窗口不唤主进程 | 缺镜像、无窗口、未恢复和冷热故障窗口分别测，旧代不覆盖。先撤消费者、再撤发布优化，保留恢复屏障 | R48-02、R48-04、R48-06 |
| W024 | S2 | W003 | 主库与 Gradle（21-B） · 5 | 构建集成人持有宿主脚本，先只启原 kapt 导出与 room.schemaLocation，冻结 37。再逐边修父子引用与默认值。S5 才收 01-F 试验，独立提交 | 新建、历史逐边、同版重开及 identity hash 分别核。先撤处理器实验，旧读端不得强开已升级库 | R48-05、R48-06 |
| W025 | S2 | W003 | 阅读持久化 · 13 | 逐手工迁移边取旧样。书籍元数据与章节替换单事务，导入先验完整批次和旧源结构，失败不发布半册 | 中途失败与取消原书可重开，空输入与非法项可辨。撤入口后用已验副本恢复，不清库 | R48-04、R48-06 |
| W026 | S2 | W022 | 记忆对象库 · 13 | MemoryRepository 按修订只更新许可字段，检索冻结模型，重开使旧句柄失效。记忆与拍题只存小引用，旧 prompt 单次安全接管后再移除 | 切模型、重开、晚写、超大编辑均不串代。停旧句柄，保留模型与 UID 备份，撤编辑和检索补丁 | R48-02、R48-06 |
| W027 | S2 | W011、W022 | 题库双库 · 8 | 在 W011 原路由入口补封口，接维护协议。catalog 与 study_state 同代记录关闭、替换和跨库改名，向量及检索拒旧，工具排除活动测试交集 | 半代失败成对恢复，暂停可续，FTS 与保密不退化。停维护、留日记，拒跨代拼库 | R48-02、R48-03、R48-06 |
| W028 | S2 | W003 | 工坊 48-C · 11 | 按第六章逐案审查，先事务与离线准入，S3 处理 requestId、前台提升、锁和响应归还，S4 验窗口回执。A、05-G、16-E、17-K、T34-09 涉及同一适配器也归本单审查。adapt_source 只做合同内单锚替换，其余仅交失败夹具并冻结 | 同一宿主及独立壳分别验。缺锚、多锚、越界或效果不确定立即停该分支，撤对应变换和测试，保留源锁 | R48-03、R48-04、R48-05、R48-07 |
| W029 | S2 | W020 | 外部引擎账本 · 10 | ExternalEngineTurnRunner 对齐首次登记、终态交接和重启恢复。按命令身份绑定消息目标与持久回执，停止不新发 | 终态后关库重开仍可解释，旧回复不覆盖新绑定。撤交接调用，保留原始账本和未决状态 | R48-02、R48-03、R48-06 |
| W030 | S2 | W020 | 编队与分支 · 9 | SubagentRuntimeCoordinator 在续发时冻结当前预算，appendOrchestrationAudit 显式标注断点，分支按消息归属截取。W020 接普通入口 | 偏好变更首轮有效，追加失败不假造事件，同时间戳分支互不串。撤投影和分支改动，禁重放工具 | R48-02、R48-03、R48-06 |
| W031 | S2 | W003 | 缓存清理 · 8 | KiyoriDataCleanup 逐件核租约，上传账本分载荷和旁车，阅读 ACache 按实际删除推进，失败向页面分项返回 | 在用文件不删，部分失败不报全清，驱逐失败无空转。停清理，保留未知件和索引 | R48-02、R48-06、R48-07 |
| W032 | S2 | W031 | 浏览器下载 · 4 | BrowserDownloadManager 先仲裁发布与停止终态，再按删片确认更新索引。系统任务与内部任务分开 | 单片、多片、HLS、SAF 与撤权各只一次终态，删失败可追。撤删除逻辑，保留记录 | R48-02、R48-03、R48-07 |
| W033 | S2 | W003 | 文件回收 · 2 | LocalFileRecycleBin 先核原件、载荷与恢复清单关联，结果未确认保留元数据，沿原手动清空入口 | 移动失败、核验失败和中断后原件或载荷可定位。停清理，保留恢复清单 | R48-02、R48-06、R48-07 |
| W034 | S2 | W022 | 剪辑事务 · 4 | MediaStudioWorkspace 统一修订比较和整计划提交，取消也交原工作区唯一收尾。持久化先接维护屏障 | 同项目错修订、混合操作和首调度取消均无部分发布。停写，按已验 v2 同代备份恢复 | R48-02、R48-03、R48-06 |
| W035 | S2 | W003 | 图片草稿 · 6 | ImageDraftStore 比较操作代与修订，区分旧草稿和本次自动保存。S3 恢复 Activity 的这次入口与返回身份 | 迟到写不能复活已删草稿，重建后丢弃范围一致，返回一次。撤 UI 后撤新写路径，不动已有作品 | R48-02、R48-06 |
| W036 | S2 | W003 | 工作流编辑 · 6 | WorkflowScheduler 严格消费完整日期与时区，编辑恢复标记节点身份、已保存修订和未提交改动 | 尾随字符、越界日期拒绝。重建不自动提交、不复制任务。撤 UI 及解析改动，停歧义调度 | R48-02、R48-06 |
| W037 | S2 | W003 | 天气并发 · 17 | WeatherRepository 冻结 EnvPreferences 配置代并在写缓存前复核。搜索区分部分成功、错误与无匹配 | 改配置后迟到回应不覆盖，混合失败保留可用结果且提示缺项。撤展示和缓存改动，保持原凭据托管 | R48-02、R48-03、R48-06 |
| W038 | S2 | W003 | 压缩密码库 · 3 | 把写入回执和后续刷新分开。Vault UI 只认 owner 的实际写入结果，显示字段不含机密 | 写成功后刷新失败不得诱导二次写，写失败不报成功。撤状态投影，禁复制秘密 | R48-02、R48-03、R48-06 |
| W039 | S2 | W030 | 包管理与对话读取 · 28 | 导入区分提交与刷新。History 由 W030 提供同源读取结果，详情按成员区分失败和空，编队复制仅取已读取正文 | 导入成功后刷新失败不重导，切成员后迟到正文不复制。撤反馈接线，保留明确失败 | R48-02、R48-03 |
| W040 | S2 | W003 | 配套身份 · 3 | AntigravityIdentityStore 按身份串行读写，协调器区分缺失与读失败，账户变更不复用旧租约 | 模拟同身份并发和持久化失败，不产生假新身份。撤接线，保留原存储，不向宿主复制凭据 | R48-02、R48-03、R48-06 |

#### S3 运行时与生命周期

| 工单 | 阶段 | 前置工单 | 唯一主责与锁数 | 改造切口、目标接口与顺序 | 守卫、验收与回滚 | 重点 R48 条款 |
| --- | --- | --- | --- | --- | --- | --- |
| W041 | S3 | W023 | 播放连接 · 4 | PlayerRuntimeConnection 先登记代次和解绑句柄再采样网络，断开按代归还，不由迟到回调重启服务 | 断开早于初值、连接被替换和死亡后绑定守恒。撤采样优化，排空当前代 | R48-02、R48-05 |
| W042 | S3 | W041 | 播放会话与 D2 · 11 | PlayerSession 先按窗口租约确认在途接收，再按歌曲 ID 记进度，发声前独占焦点。S4 接宿主字体、反馈及浮窗外观 | 迟到 attach、A/B 两歌换位、失焦和全屏回归均不串写或双响。停发声，先撤浮窗再撤策略 | R48-02、R48-05 |
| W043 | S3 | W023 | FFmpeg 服务 · 5 | 服务保留算法单次决议。client 按 request 与 binder 代区分回调失败和整代死亡，确认停止才向 W044 释放目录 | 活连接单请求失败不清邻项，真死亡统一终结。撤握手前排空，未知目录隔离 | R48-02、R48-05、R48-07 |
| W044 | S3 | W034、W043 | 导出发布 · 2 | MediaExportEngine 在发布点前验证探测结果，取消只申请停止，归还依据 W043 的确认 | 异常容器、缺流、取消不报成功，不删仍租用文件。撤发布补丁，保留暂存 | R48-03、R48-07 |
| W045 | S3 | W040 | 配套进程 · 7 | encodeDirListing 对转义后编码与包络累计预算，超限沿原错误码拒绝。监督器只在确认退出后允许下一代 | 多字节、长目录、进程迟退及服务撤销都不丢条目或重叠启动。撤两端相同协议实现，不混装 | R48-02、R48-04、R48-05 |
| W046 | S3 | W041 | 音乐来源 · 2 | MusicSourceClient 以是否已交付区分未发与未决，分片缺失不自动重发有副作用请求 | 远端已完成但回复丢失时仅一次请求。冻结未决，撤重试策略改动 | R48-02、R48-03 |
| W047 | S3 | W023 | 分享与录音授权 · 5 | 发端校验完整 chooser、授权、阅读选段与预算。录音授权返回校验配置版本和活跃界面 | 超限转写保留全文并明确提示，阅读不越原 1500 字符，撤权或过期不启动。撤入口接线 | R48-02、R48-04、R48-05 |
| W048 | S3 | W045 | 双引擎连接 · 6 | awaitOpen 持有一次性交接槽，把绑定、descriptor、relay 与半构造适配器纳入同一截止决议 | 冷暖复用、迟到、构造失败和取消逐项校计数，旧 finally 不碰新通道。停新准入并排空后整体撤 | R48-02、R48-03、R48-05 |
| W049 | S3 | W023 | 阅读朗读 · 5 | AudioPlayService 对称持锁，媒体键与角色切换在主线程外等库和服务。续播重新查身份、焦点与书籍 | 慢 DAO、无书、旧回调不得重播，停止后租约归零。先撤接收端再撤调度 | R48-02、R48-04 |
| W050 | S3 | W023 | TTS · 4 | QueuedTtsPlayback 区分暂停、恢复和终结。中转服务依请求配置和实际前台类型处理超时 | 空 Intent、暂停与超时交叠只终结一次。停止中转后撤队列改动，保留原配置 | R48-02、R48-05 |
| W051 | S3 | W047 | 采集准入 · 8 | AI 和投屏逐个确认提升后取用麦克风或授权，复核 E1 的前台同步等待。RecordingShutdown 先等任务退出再唯一关流 | 拒绝、VAD、中止和重建不早录、不双关。撤服务接线，先停采集并保留拒绝 | R48-02、R48-03、R48-05 |
| W052 | S3 | W020、W030 | 聊天可见期 · 5 | KiyoriAppShell 下发只读可见资格，AIChatScreen 在交互且 STARTED 时确认队首 ID。审计投影随面板停采，不暂停账本 | 滑动预览和后台不出队，重显不重复，原始审计不停。撤展示订阅，不加第二提示队列 | R48-02、R48-03 |
| W053 | S3 | W023 | 文档引擎 · 5 | DocumentWorkspace 切换前核引擎所属，DocumentPrintAdapter 异步分页并令取消参与终态仲裁 | 慢目标、切文档、旋转和取消恰一回调，不提前解忙。排空打印撤适配，不另建引擎 | R48-02、R48-07 |
| W054 | S3 | W023 | 插件网页桥 · 2 | ToolPkgComposeDslWebView 将同步决策与异步通知分开，消息按视图代处理，杜绝跨线程互等 | 本地插件四种决策、积压、反向通知与销毁均不死等。撤异步派发，不改权限语义 | R48-02、R48-03 |
| W055 | S3 | W025 | 阅读准备 · A · 23 | 先复核 RA1 首读与 overlay 次序，SettingsWriter.awaitThrough(ticket) 确认成功才重启。七页输入在 IO 有界读取再交活跃界面 | 空流、迟到、写失败不重启或覆盖，服务与 Provider 不重复迁移。撤调度优化，保留原格式与拒绝 | R48-02、R48-04、R48-06 |
| W056 | S3 | W023 | 附件池 · 3 | MediaPoolManager 缩短锁区并限全读，preparePreview 按 ID、类型、加载代核对 IO 和解码返回 | 热命中、取消和移除交错不发布旧件。撤缓存优化，保留活跃文件 | R48-02、R48-07 |
| W057 | S3 | W035 | 图像预算 · 13 | ImageBitmapLimiter 先核像素再采样，合成按同时存活峰值限额，识别入口复核方向和实际解码。W012 接文件工具，W051 接服务入口 | 大图、方向、透明和取消样本守预算，无静默降质。撤解码优化，拒超额，不动生成模型 | R48-02、R48-07 |
| W058 | S3 | W055 | 阅读头像 · 5 | CastAvatarCache.sizeOf 以实际分配字节计费，按显示边界预采样，只断开缓存引用 | 64 头像切书、复用、解码失败不回收活图。出现持续颠簸撤预热 | R48-02、R48-04 |
| W059 | S3 | W023 | 脚本图像 · 3 | JsEngine 以真实底图去重计费，句柄分别借还，重置前等编码结束 | 别名裁切、反向释放、编码取消无提前回收。停新借用、排空后撤计费改动 | R48-02、R48-05 |
| W060 | S3 | W023 | 共享浏览器 · 6 | StandardBrowserSessionTools 仅向存活且同修订的视图发布，预览退役解除引用并终结文件选择器 | 挂起后换页、同 ID 重建与晚回执无串页。先撤预览再撤发布，不另起 WebSession | R48-02、R48-03 |
| W061 | S3 | W023 | 性能记录 · 3 | PerformanceMonitor 按封口结果返回记录，服务只管用户租约与窗口，按旧 stop 身份确认 | 慢建档、撤权和服务重建不产生虚假完成。停录制、留未决证据，撤展示改动 | R48-02、R48-06 |
| W062 | S3 | W023 | 控屏资源 · 5 | VirtualDisplayRegistry 等实体释放才回槽，HostedShowerSession 与 PhoneAgent 核输入法恢复和 controlEpoch | 释放失败与晚回复不复用旧屏，不越代输入。停止新准入，排空后撤注册表变更 | R48-02、R48-05 |
| W063 | S3 | W012 | 番剧来源 · 6 | AnimeRuleEngine 隔离每次解析状态，按单源限计算预算，页面验证回调携来源与操作代 | 并发来源、旧回调、超限与取消均不污染新结果。撤界面改动并停问题来源 | R48-02、R48-03 |
| W064 | S3 | W023 | Rust 桥 · 9 | 按每个导出核异常边界，编码和数组写回区分失败与空值。独立提交校对 usage 与 JNI 上限文档 | 正常、空值、写回失败与挂起异常结果可辨，ABI 不变。差异撤桥与对应样例，停候选 | R48-03、R48-05 |
| W065 | S3 | W023 | C++ 公共借用 · 5 | 先交 scoped_jni 获取、立即检查和一次归还契约及主机反例，终态夹具在各库接入后统一重放 | 部分取得和提前返回均归还，未确认异常不能继续。撤消费补丁后再撤头文件 | R48-05 |
| W066 | S3 | W065 | 推理回调 · 4 | LlamaSession.withActiveCall 计在途并排空后单次释放，MNN dispatchToken 保留回调首错与主动停止差异，Kotlin 侧由 W010 合入 | 并发取消、重入、异常与正常停均只结束一次。停会话排空，成对撤 JNI 和宿主 | R48-03、R48-05 |
| W067 | S3 | W065 | QuickJS · 3 | withOpenHandle 覆盖实际调用与 jobs，关闭先拒新任务，VM 排空才 destroy，首错可见 | 执行器内关闭不自等，异常后无重复销毁。排空并整体撤引擎接线 | R48-03、R48-05 |
| W068 | S3 | W065 | 张量边界 · 5 | checkedElements 和 checkedImageLayout 先核类型、容量、步长与乘积，映射成功才访问，保留长度查询 | 边界值、映射失败与旧模型读写均无误报成功。撤布局改动，暂停未证路径 | R48-05 |
| W069 | S3 | W065 | 动画资源 · 4 | 视图按代持有登记，串行初始化、渲染与销毁，查询不创建，旧代销毁确认才交接 | GL 上下文丢失、重建与迟到销毁无跨代。停绘制后撤绑定 | R48-02、R48-05 |
| W070 | S3 | W023 | 生图 · A · 10 | NA1 仅在既有适配面复核诊断单次认领。NA2 从准备页到日志用同一语言投影，原执行器及命名空间只读 | 重建与退出无漏领、重领或错语。超出适配面即停，撤嵌入层差异 | R48-02、R48-04、R48-05 |
| W071 | S3 | W064、W066、W067、W068、W069 | 收缩集成 · 7 | check_class 补实例、接口、字段与构造器清单，按缺口补精确 consumer。W008 负责工坊 Node 回调和反射规则，S5 分开做 Nightly 与 Release 复验 | onToken、onOutput、getter 与旧记录回读都存活。撤收窄，未证不发，禁止泛增 keep | R48-04、R48-05、R48-07 |

#### S4 交互闭环

| 工单 | 阶段 | 前置工单 | 唯一主责与锁数 | 改造切口、目标接口与顺序 | 守卫、验收与回滚 | 重点 R48 条款 |
| --- | --- | --- | --- | --- | --- | --- |
| W072 | S4 | W023、W042 | 反馈与阅读桥 · A · 8 | canEmitHaptic 复用已应用总控与活动资格。阅读桥投影减弱值和触感交集，不读宿主存储。S4 给 W073 一次确认快照 | 关闭反馈仍完成原操作，减弱位移不破坏返回。按宿主撤回调，保留协议 | R48-02、R48-04 |
| W073 | S4 | W072 | 外观根 · A · 18 | 复核 XA1 的只读根、完整指纹与 Context 包装，再按 XA2、RA2 统一实时门槛与正文弹层采样，保留传统弹层。W023 持发布，W070、W075 接模块端 | 同包不同根和失效指纹不得混读，关闭采样不增长，旧高段逐机核验。先撤采样再撤解析，不写偏好 | R48-02、R48-04 |
| W074 | S4 | W073 | 阅读交互 · A · 18 | RA3 按第六章四项合并。PlayerProgressSlider 公开范围、调整和受限状态。shelfProjection 以当前 Pager 与组 ID 派生 | 仅可用动作可调整，分组与门禁不串，字号扩大仍可达。撤布局和缓存，保留原回调 | R48-02、R48-04 |
| W075 | S4 | W028、W073 | 工坊入口 · A · 17 | 重核 WA1 真实 tag 与 WA2 首发，再处理 WA4/WA5 五项。workshopText 用原始语言解析本地资源，取消构建与返回分开。上游需求只交 W028 | 加载不冒充空项目，切语、回调、构建、签名与向导逐个验。撤自有适配和词条，不改壳 | R48-02、R48-04 |
| W076 | S4 | W073 | D 控件复核 · 2 | G01-01 先复跑 Dsh 既有滑杆断言，仅有残差才改设置页。九项交叉只补验收记录，无跨单写权 | 另一个未授权控件应被拒。无残差零产品差异，误判撤新增规则 | R48-02 |
| W077 | S4 | W023 | 救援呈现 · 3 | DataRecoveryViewModel 以来源、查询代和失败类型投影，Activity 接线交 W023 | 重试时旧结果不夺新提示，未完成恢复不可放开。撤展示，不触碰存储屏障 | R48-02、R48-06 |
| W078 | S4 | W073 | Shell 路由 · 14 | KiyoriSheetNavigator 只让栈顶详情消费。AppContent 保留页受前台资格约束，Shell 同步最小路由与来源，W052 接壳文件 | 进入帧、预测取消、重建与旧链接每次只退一层，后台零消费。撤导航投影，保留旧路由 | R48-02、R48-05 |
| W079 | S4 | W078 | 窗口与输入 · 12 | 按导航已消费高度算 IME 差量。W052 接主聊天。脚本末行和符号栏共同避让，抽屉按安全区。实测 Agent 装饰宽度与浏览器末排 | 横屏、挖孔、RTL、硬软键盘不双扣不遮挡。逐窗口撤边距策略 | R48-02 |
| W080 | S4 | W078 | 文件双栏 · 2 | FileManagerDualPane 将活动栏和目标提示都映射到逻辑侧，原会话与选择身份保持 | RTL 双向拖动、窄屏换栏时目标提示与实际一致。撤提示映射，不改会话 | R48-02 |
| W081 | S4 | W053、W078 | 文档工具 · 2 | DocumentOfficeChrome 六操作按实测宽度流式排布，颜色具名、笔宽只公开一次当前值，测试交 W084 汇集 | 大字短高逐项触达，读屏值与引擎一致。撤布局与语义改动，不改变文档 | R48-02、R48-07 |
| W082 | S4 | W027、W073 | 题库呈现 · 6 | 复算三组文本对比，实测五动作触控边界。outlineRows 在同一列表按 occurrenceId 生成可见行并保持定位 | 短高可滚到末项，触控不重叠，跳题与原序一致。撤虚拟化和布局，不写练习状态 | R48-02、R48-06 |
| W083 | S4 | W034、W073 | 剪辑时间轴 · 4 | 绘制和手势共用时间映射，横屏先留轨道操作高度。staticTargets 随轨道修订，播放头实时参与最近点决议 | 正反方向同点命中，等距取早，缩放与编辑后无陈旧吸附。撤缓存，不改工程协议 | R48-02、R48-06 |
| W084 | S4 | W078 | 可访问性 · 13 | ConversationWorkbench 补名称与勾选，变更页拆热区与缩放语义。InteractionAccessibilityTest 汇收 W081 断言 | 逐项读屏、最小 48dp、焦点与单击次数可核。误判撤过宽规则，保留有效语义 | R48-02 |
| W085 | S4 | W073 | 消息绘制 · 7 | ChatBubbleMaterial 成对计算前景背景。Markdown 缓存键包含正文、子节点、类型、字号、字距和样式 | 同长度换文、动态壁纸、放大、选区与朗读分别正确。先撤缓存加速，保留失效条件 | R48-02 |
| W086 | S4 | W073 | 设置选择器 · 2 | ThemeSettingsChatTab 为本次选择保存最小目标与请求身份，回调验证后才交偏好所有者 | 重建或换目标后迟到结果无写入。撤恢复接线，已保存配置原样保留 | R48-02、R48-06 |
| W087 | S4 | W073 | 本地化 · 37 | 首启按键核语言，五套差集分批审批。题库、剪辑、图片键和 plural 按语义分片，阅读导出用自身 Context。W075 单接工坊 | 限定符、参数、复数、读屏和切语核准，未审词条不得复制默认值填平。按键与调用成对撤 | R48-02、R48-04、R48-08 |

#### S5 成本与长期治理

| 工单 | 阶段 | 前置工单 | 唯一主责与锁数 | 改造切口、目标接口与顺序 | 守卫、验收与回滚 | 重点 R48 条款 |
| --- | --- | --- | --- | --- | --- | --- |
| W088 | S5 | W024、W048、W029 | 能力接口 · 16 | 先冻结 FrozenInferenceInput 与额度投影只读形状，再把 CodexEngineAdapter 的结算改为显式端口。W022 持 LocalEngineLinkStore，W029 持装配 | 额度读取不清连接，结算失败可辨且不重发。按消费者到端口撤回，不创第二 owner | R48-02、R48-03、R48-05 |
| W089 | S5 | W022、W024、W027、W088 | 架构边界 · B · 12 | 先复核 B 两组消费与导入边。恢复与题库只在原持有人处拆投影。环境提交仍归原 coordinator，W078 接页面。独立验行为后才核差量 | 并发答题、暂停和部分提交不变，旧锁不批更。撤投影或规则，保留原行为、基线和旧证据 | R48-02、R48-06、R48-08 |
| W090 | S5 | W024、W025、W071 | 构建实验 · 16 | 先锁阅读套件身份和 XML 再延迟分类，原脚本交 W025。01-F 类型化任务和 Room 处理器分开，两次宿主接线只交 W024 | 同环境冷热配对，测试类、schema、UID 或产物不等价先撤实验。保留原 kapt 与分池入口 | R48-04、R48-05、R48-06 |
| W091 | S5 | W015、W071、W089 | 离线终包 · E · 7 | 复核 E2 的图标规则与当前包摘要。E1 的服务、采样、壳重组由 W051、W073、W052 供同机证据。按来源生成保留清单，核 16 KiB 两层 | 不结转旧空隙，能力、签名、资源、加载或回读不等价即撤试验。保留原资产与锁，无删除权 | R48-05、R48-07 |

<a id="groups"></a>

### 全部优先组的唯一主单映射

每行一个 46 主组。原 F 列只放 P0/P1，P2 别名在协作列标明。原位置沿用原文的多段坐标。协作方只接接口、断言或自己的文件，不对主单文件取得附加写权。以主单键查第 7 章同号行得到完整 V 集，合并组保留双重验收。

#### Wave 1

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G001 | P1 | W008 | F01-01 | 构建逻辑注入根路径并同步适配生成器 | W014 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateShellStringsTask.kt:34`、`tools/webtoapp/configure_build.py:61` |
| G002 | P1 | W008 | F01-02 | 原生同步任务逐 ABI 校验候选唯一性 | W014 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:38`、`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:58` |
| G003 | P1 | W008 | F01-03 | 工坊生成任务声明并对账输出集 | 无 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt:23`、`libraries/webtoapp/shell/build.gradle.kts:336` |
| G010 | P1 | W003 | F02-01 | 选测器补工具箱两跳消费者 | W014 | `tools/android/select_targeted_tests.py:86` android_tests |
| G011 | P1 | W003 | F02-02 | 选测器补阅读到宿主反向测试边 | W025 | `tools/android/select_targeted_tests.py:32` RELATED |
| G012 | P1 | W003 | F02-03 | 选测器加入两个配套模块 | W045 | `tools/android/select_targeted_tests.py:132` select |
| G013 | P1 | W003 | F02-04 | 选测器补上游语言直达模块用例 | W070 | `tools/android/select_targeted_tests.py:121` select |
| G014 | P1 | W009 | F02-05 | 下载测试以到达退避为取消前提 | 无 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt:172` retryFuture |
| G019 | P1 | W023 | F03-01 | 偏好发布归主进程，启动准入先恢复、禁子进程回写。同一镜像未命中链，同时验无窗口进程准入 | W022、W010、P2 F05-08 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811`。`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:362` |
| G020 | P1 | W023 | F03-02 | 诊断入口只读已确认的同版投影。同一窗口取值替换，同时验故障隔离和冷热首帧 | W077、P2 F04-05 | `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:18`。`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:570` |
| G021 | P1 | W043 | F03-03 | FFmpeg 服务将保留算法收为一次，分测首提交 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:88`。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:799` |
| G022 | P1 | W041 | F03-04 | 播放网络观察先保释放句柄再采样 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:335`。`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt:179` |
| G027 | P1 | W035 | F04-01 | 图片编辑入口恢复本次返回身份 | W078 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:42`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:388`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:842` |
| G028 | P1 | W042 | F04-02 | 全屏关闭按当前窗口租约比较 | W041 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:156`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:3260` |
| G029 | P1 | W023 | F04-03 | 主题发布按完整设置修订拒旧 | W073 | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:64`、`apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:278`、`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:351` |
| G030 | P1 | W042 | F04-04 | 播放根消费宿主已确认外观偏好 | W023、W072 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:86`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:248`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerControls.kt:662` |
| G033 | P1 | W022 | F05-01 | 维护协调器证明所有进程静默后换库 | W023、W010、W024、W026、W027、W034 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:109–121`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:538–546` |
| G034 | P1 | W041 | F05-02 | 播放连接按代对称解绑 | W042 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:109–111`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:650–664` |
| G035 | P1 | W043 | F05-03 | FFmpeg 确认停止后再撤目录 | W044 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:220–233`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:265–268` |
| G036 | P1 | W045 | F05-04 | 配套文件服务按编码字节限制批次 | 无 | `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:24–25`、`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:38–57` |
| G037 | P1 | W046 | F05-05 | 音乐来源按提交边界禁盲重放 | 无 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:281–304` |
| G038 | P1 | W047 | F05-06 | 分享方交接前校验容量与授权 | W055 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:673–681`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderHost.kt:36` |
| G039 | P1 | W043 | F05-07 | FFmpeg 客户端区分单次终态与整代死亡 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:631–654`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:777–788`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:210–220` |

#### Wave 2

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G043 | P1 | W077 | F06-01 | 救援查询显示代际、来源及失败 | W023 | `apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt:48`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:253` |
| G044 | P1 | W038 | F06-02 | 密码库分开写入与刷新回执 | 无 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:520`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:550` |
| G050 | P1 | W085 | F07-01 | 消息气泡成对核验实际前景与背景 | W073 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:650`、`apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:169` |
| G051 | P1 | W082 | F07-02 | 题库配色复算三组文本对比 | W087 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:756`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1222` |
| G056 | P1 | W079 | F08-01 | 阅读回跳窗口统一承担底部避让 | W052 | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:412` ReaderHostAiChatContent |
| G057 | P1 | W079 | F08-02 | Agent 输入区扣除已消费导航高度 | W052 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1110` imeTranslationYPxProvider |
| G058 | P1 | W079 | F08-03 | 脚本编辑器让底部符号行可见 | 无 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt:226` WebSessionUserscriptEditorPage |
| G059 | P1 | W079 | F08-04 | 抽屉与栏位核对横向安全区 | 无 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawer.kt:383`、`apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:311` |
| G064 | P1 | W078 | F09-01 | 详情切换仅栈顶消费返回 | W060 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt:69–84`、`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:366–368` |
| G065 | P1 | W078 | F09-02 | 壳路由只使前台处理器生效 | W052 | `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:624–639`、`apps/android/src/main/java/com/kiyori/feature/help/screens/HelpScreen.kt:99–105` |
| G067 | P1 | W028 | F09-04 | 工坊页面回执绑定本次请求 | W075 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PageKeyEvents.kt:126–145`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivityInit.kt:232–252` |
| G069 | P1 | W028 | F09-06 | 工坊网页壳按窗口隔离计时与步进 | W075 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewNavigation.kt:7–56` |
| G071 | P1 | W079 | F10-01 | 输入区实测模型名与装饰分配 | 无 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:803` AgentChatInputSection |
| G072 | P1 | W080 | F10-02 | 文件双栏按逻辑侧统一提示 | 无 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:80` FileManagerDualPane |
| G073 | P1 | W081 | F10-03 | 文档段落六操作均可达 | W084 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:739` DocumentOfficeToolsDrawer |
| G074 | P1 | W082 | F10-04 | 题库五项分别核对触控矩形 | W087 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1016` PracticeBottomActionBar |
| G075 | P1 | W082 | F10-05 | 题库短高下保证末项滚达 | W087 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1266` PracticeComfortDialog |
| G076 | P1 | W079 | F10-06 | 浏览器搜索选择器容纳键盘和末排 | 无 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt:1095` SearchEnginePanel |
| G077 | P1 | W083 | F10-07 | 剪辑时间轴统一绘制与手势方向 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:480` StudioTimelineView |
| G078 | P1 | W083 | F10-08 | 剪辑横屏保留轨道操作高度 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:564` MediaStudioScreen |

#### Wave 3

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G081 | P1 | W084 | F11-01 | 项目工作台具名并公开勾选状态 | W030 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:1377` WorkbenchProjectFolderRow、2305 行 WorkbenchProjectPickerSheet |
| G082 | P1 | W084 | F11-02 | 变更页分离操作热区与缩放语义 | W030 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1802` UnifiedDiffViewer |
| G083 | P1 | W074 | F11-03 | 播放器提供范围与调整动作 | 无 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/PlayerProgressSlider.kt:59` PlayerProgressSlider |
| G084 | P1 | W081 | F11-04 | 文档工具公开颜色与唯一笔宽状态 | W084 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1166` DocumentOfficeToolsDrawer |
| G089 | P1 | W039 | F12-01 | 包管理区分导入、刷新与脱敏详情 | 无 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:512`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2593` |
| G090 | P1 | W039 | F12-02 | 历史切成员区分读取失败和真空 | 无 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3174`、`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:458` |
| G091 | P1 | W039 | F12-03 | 编队复制动作只提交已读正文 | 无 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1548` |
| G092 | P1 | W037 | F12-04 | 天气搜索区分部分成功和无匹配 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:135`、`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:405` |
| G097 | P1 | W042 | F13-01 | PlayerSession 在发声前统一焦点准入 | W041 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:2570`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:176` |
| G098 | P1 | W049 | F13-02 | 阅读有声书服务对称释放锁并校验续播 | 无 | `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:252`、309、610、626、752 行 |
| G099 | P1 | W050 | F13-03 | TTS 队列明确暂停与终结 | W051 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:317–345` |
| G100 | P1 | W072 | F13-04 | 宿主反馈入口服从总开关 | 无 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:943`、`apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt:156` |
| G101 | P1 | W072 | F13-05 | 阅读桥投影宿主总控 | W023 | `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:40`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:902` |
| G105 | P1 | W074 | F14-01 | 书架派生值随状态与 Pager 更新 | 无 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:449` BookshelfScreen、548 editStickySummary |
| G106 | P1 | W085 | F14-02 | Markdown 布局键含内容与样式 | 无 | `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:825` UnifiedCanvasRenderer |
| G107 | P1 | W083 | F14-03 | 时间轴按轨道修订缓存吸附点 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:187` StudioTimelineView |
| G108 | P1 | W082 | F14-04 | 题库卡片只组合可见题号 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:1418` CollectionOutlineView、1685 OutlineSlotGroupSection |
| G113 | P1 | W052 | F15-01 | 聊天可见期才能确认提示 | W078 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:926`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatToastHost.kt:56–60` |
| G114 | P1 | W052 | F15-02 | 聊天审计聚合随面板可见性停采 | W030 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:527–536`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:3685–3692` |

#### Wave 4

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G119 | P1 | W051 | F16-01 | 录音提供方先等任务退出再唯一关流 | W047 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:452–498`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:436–466` |
| G120 | P1 | W028 | F16-02 | Node 启动取消只回收原请求 | W075 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:148–158`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:162–189` |
| G121 | P1 | W048 | F16-03、F43-09 | 宿主连接器按申请一次移交，迟到与半构造均关闭。同一开通交接，双引擎各验截止，Antigravity 加验适配构造 | W045 | `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:418–462`、`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt:142–150`。`apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:209–248`、`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:380–462,502–506` |
| G125 | P1 | W053 | F17-01 | 打印适配器异步分页并响应取消 | 无 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:53,90,190,213,257,309` |
| G126 | P1 | W054 | F17-02 | 工具网页桥拆除跨线程同步环 | 无 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:152,690,1698` |
| G127 | P1 | W049 | F17-03 | 朗读切换在主线程外等服务与库 | 无 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:91,111,143,185` |
| G128 | P1 | W055 | F17-04 | 阅读导入将七处读取移出界面 | 无 | `libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleScreen.kt:152–156` |
| G129 | P1 | W056 | F17-05 | 附件池限制全读并缩短锁内路径 | W023 | `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt:105–115`、`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:465–488,520–521` |
| G130 | P1 | W055 | F17-06 | 重启入口等待明确持久化结果 | W025 | `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:254–268` |
| G135 | P1 | W057 | F18-01 | 合成入口按目标像素采样 | W035 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:313–338、398、418–430`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:417、439–475、1590`、`apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt:517–521` |
| G136 | P1 | W058 | F18-02 | 头像缓存按存活字节计费 | 无 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAvatarCache.kt:29、40–42、68–80`、`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt:127–153` |
| G137 | P1 | W059 | F18-03 | 脚本图像句柄按真实底图核算与释放 | 无 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1096–1159、1214–1217`、`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:88、1643–1644、3370–3371` |
| G142 | P1 | W057 | F18-08 | 文件识别入口先限像素再解码 | W012、W051 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:523–528、570`、`apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt:184–205`、`libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt:22–25` |
| G143 | P1 | W006 | F19-01 | 弹幕设置排除未提交秘密 | 无 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt:238` |
| G144 | P1 | W086 | F19-02 | 外观选择器恢复目标身份 | 无 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:226` |
| G145 | P1 | W078 | F19-03 | Shell 保存深层路由与来源 | W052 | `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:305` |
| G146 | P1 | W020 | F19-04 | 对话草稿按会话隔离恢复 | W052 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:111` |
| G147 | P1 | W036 | F19-05 | 工作流区分未提交编辑与已存节点 | 无 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:785` |
| G148 | P1 | W026 | F19-06 | 记忆编辑限制保存体积并恢复入口 | W022 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt:93`、`apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt:57` |
| G152 | P1 | W050 | F20-01 | TTS 中转按类型超时并校验启动配置 | 无 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt:53–75` |
| G153 | P1 | W028 | F20-02 | 工坊服务按提升结果和预算停服 | W008 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:89–110`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt:40–54` |
| G154 | P1 | W051 | F20-03 | AI 服务仅在麦克风提升确认后录音 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1660–1677` |
| G155 | P1 | W051 | F20-04 | 投屏入口等提升成功再取授权 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:52–70`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt:90–98` |
| G156 | P1 | W028 | F20-05 | 后台运行服务按终止结果撤销唤醒 | 无 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/background/BackgroundRunService.kt:265–285`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt:280–295`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt:343–354` |
| G157 | P1 | W028 | F20-06 | 工坊 Agent 按回合释放锁 | 无 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:173–184`、399–410 行 |

#### Wave 5

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G161 | P1 | W024 | F21-01 | 主库迁移先证明父子引用保全 | W022 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:770–810` MIGRATION_30_31 |
| G162 | P1 | W024 | F21-02 | 主库逐边校验 schema、默认值与异常 | W022 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91、165–219、1345–1356、1389–1399` exportSchema、旧 ALTER |
| G163 | P1 | W025 | F21-03 | 阅读库复演早期版本与所有手工边 | 无 | `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:130–133` appDb、`libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt:19–43` migrateAll |
| G164 | P1 | W025 | F21-04 | 阅读目录与书籍元数据单事务 | 无 | `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt:154–185` refreshToc、`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:1838–1855` upToc、`libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt:275–286` refreshChapterList |
| G165 | P1 | W028 | F21-05 | 工坊分类解绑与删除同事务 | W075 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:1532–1546` deleteCategory、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt:157–161` deleteCategoryWithCleanup |
| G169 | P1 | W026 | F22-01 | 记忆仓库限字段、带修订更新 | 无 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:668–670` `rebuildDocumentChunkIndex` |
| G170 | P1 | W026 | F22-02 | 记忆检索冻结模型身份 | 无 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2135–2143` `runSearchMemoriesWithDebug` |
| G171 | P1 | W026 | F22-03 | 对象库重开后禁止使用旧句柄 | W022 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:59–63` `closeAll`，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:138–145` `store` |
| G172 | P1 | W027 | F22-04 | 题库替换按代际日志恢复 | W022 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4161–4172` `importExternalMedicalCatalogSqlite` |
| G173 | P1 | W027 | F22-05 | 题库跨库改名共同确认 | W022 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3381–3421` `renameFolder`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3654–3677` `renameOrMoveCollection` |
| G174 | P1 | W027 | F22-06 | 题库向量维护以代际封口 | W011 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2291–2300` `closeActiveInstanceForMaintenance`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:376–395` `buildIndex` |
| G178 | P1 | W018 | F23-01 | 备份策略按凭据用途排除并兼顾旧迁移 | W022 | `apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt:51–60`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:347–355` |
| G179 | P1 | W022 | F23-02 | 主库恢复同时验证本机映射失效 | W018、W024 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:459–463`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:616–633` |
| G180 | P1 | W022 | F23-03 | 自愈在覆盖前验证副本 | W023 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:563–578`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:1180–1193` |
| G181 | P1 | W022 | F23-04 | 恢复协调器封住域内旧代写入 | W023、W026、W027、W034 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt:75–90`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioPersistence.kt:116–169` |
| G182 | P1 | W027 | F23-05 | 题库冻结两库同代并确认关闭 | W022 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:214–235`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:54–63` |
| G185 | P1 | W031 | F24-01 | 清理器只删无租约对象并报告部分失败 | 无 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt:55–109`、`apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:165–172` |
| G186 | P1 | W031 | F24-02 | 上传账本依身份区分附件与旁车 | 无 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:284–341`、`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1181–1200` |
| G187 | P1 | W032 | F24-03 | 下载器确认删片再移除索引 | W031 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2504–2528`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2640–2647`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2752–2786` |
| G188 | P1 | W031 | F24-04 | 阅读缓存按实际回收推进驱逐 | 无 | `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:674–697`、`libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:740–774` |
| G192 | P1 | W011 | F25-01 | 代理管理器覆盖计划推理和题库请求 | W027 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt:54`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:79` |
| G193 | P1 | W007 | F25-02 | 代理桥区分缺决策与合法直连 | 无 | `apps/android/src/main/java/com/kiyori/platform/accounts/secure/OidcSignatures.kt:45`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderProxyBridge.kt:204–207` |
| G194 | P1 | W012 | F25-03 | HTTP 工具逐跳校验凭据适用范围 | W002 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:95–101`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:405`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:112` |
| G195 | P1 | W028 | F25-04 | 上游消费点逐个关闭非成功响应 | 无 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt:89–92` |
| G196 | P1 | W012 | F25-05 | 网络适配层衔接取消与关闭 | W002、W007 | `libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt:65–77`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3922` |

#### Wave 6

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G199 | P1 | W028 | F26-01 | 共享包管理器核验新代再替换 | W008 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt:50–104`，ensurePack |
| G200 | P1 | W028 | F26-02 | 示例解包核对完整性和资源修订 | W008 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:53–76`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt:65–89`，extractSampleProject |
| G206 | P1 | W071 | F27-01 | 宿主收缩审计按名回调和访问器 | W066、W067 | `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:299`、`libraries/llama/src/main/cpp/llama_jni_stub.cpp:1156`、`libraries/mnn/src/main/cpp/mnnllmnative.cpp:183` |
| G207 | P1 | W071 | F27-02 | 工坊宿主单验 Node 回调存活 | W008 | `libraries/webtoapp/upstream/app/src/main/cpp/node_bridge.cpp:125`、`libraries/webtoapp/build.gradle.kts:34` |
| G208 | P1 | W071 | F27-03 | 宿主保护反射字段并回读旧记录 | W008 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/converter/Converters.kt:201`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/WebApp.kt:265` |
| G213 | P1 | W020 | F28-01 | 普通回合持久化确认后发布完成 | W029 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2821–2853、3365–3393` |
| G214 | P1 | W029 | F28-02 | 外部回合登记与终态交接可恢复 | W020 | `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:639–669`、`apps/android/src/main/java/com/kiyori/data/engines/EngineEntities.kt:68–69` |
| G215 | P1 | W020 | F28-03 | 聊天取消按轮拒旧并保留未知 | W029 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:924–962、1395–1412`、`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1337–1375、1470–1474` |
| G219 | P1 | W030 | F29-01 | 子智能体续聊重取本轮冻结预算 | W020 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:967、1003、1038–1043` onExternalTurnAdmitted、monitorExternalTurn、launchExternalTurnLifecycle |
| G220 | P1 | W030 | F29-02 | 编排器显式报告审计断点 | W020 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:878–924、2193–2206` appendOrchestrationAudit、settleTurnOutcome |
| G221 | P1 | W030 | F29-03 | 审计分支以消息边界筛事件 | W039 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1438–1456` inheritAuditForBranch、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt:150–157` getLastSequenceAtMessageTimestamp |
| G225 | P1 | W060 | F30-01 | 浏览器规则发布前确认视图存活 | 无 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3457–3484`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:4392–4421` |
| G226 | P1 | W032 | F30-02 | 下载发布与停止单点仲裁 | W031 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2475–2513`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadFiles.java:60–86` |
| G227 | P1 | W060 | F30-03 | 预览 owner 退役引用并结算选择器 | 无 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt:225`、`apps/android/src/main/java/com/kiyori/platform/util/WebViewRenderProcessSupport.kt:32–40`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:899–921` |

#### Wave 7

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G232 | P1 | W042 | F31-01 | 播放会话保留在途连接回执接收者 | W041 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1311` |
| G233 | P1 | W042 | F31-02 | 音乐快照按歌曲身份写进度 | 无 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1067` |
| G234 | P1 | W034 | F31-03 | 剪辑协同以修订确认整份计划 | W022 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:302` |
| G235 | P1 | W034 | F31-04 | 剪辑工作区取消也要唯一终结 | W044 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2379` |
| G236 | P1 | W044 | F31-05 | 媒体导出发布前核验探测结果 | W043 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:277` |
| G238 | P1 | W035 | F31-07 | 图片编辑区分已有草稿与本次自动保存 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:1682` |
| G239 | P1 | W035 | F31-08 | 草稿存储按原代际比较后提交 | 无 | `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt:249` |
| G240 | P1 | W057 | F31-09 | 图像渲染按峰值同时存活核算 | 无 | `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderPlan.kt:183` |
| G243 | P1 | W033 | F32-02 | 回收站保留未确认载荷的恢复清单 | 无 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:33–53` recycle |
| G244 | P1 | W053 | F32-03 | 文档切换确认引擎归属后解忙 | 无 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:704–734` open，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:957–975` cancelLoading、closeOffice |
| G246 | P1 | W027 | F32-05 | 题库工具统一排除活动测试交集 | W022 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:879–918` get_practice_session，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt:38–90` streamStudyAnswer |
| G247 | P1 | W027 | F32-06 | 题库检索只接收最新代 | W011 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:988–1055` executeSearch |
| G248 | P1 | W037 | F32-07 | 天气仓库按同版配置读写缓存 | W019 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:62–65` qweatherProvider，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/QWeatherProvider.kt:67–80` requireCredentials，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:633–651` fetchBundleForAi |
| G249 | P1 | W047 | F32-08 | 语音授权返回时复核配置修订 | W051 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:201–205` permission，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:787–796` 申请入口 |
| G251 | P1 | W061 | F32-10 | 性能记录以封口结果为准 | W023 | `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:256–266` closeWriter，`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:301–311` 样本上限分支 |
| G253 | P1 | W004 | F33-01 | 账号仓库分列本机清除与远端注销 | 无 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:329–347` 的 `logout/clearLocalSession` |
| G256 | P1 | W062 | F33-04 | 虚拟屏注册表确认实体释放 | 无 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:191–224` 的 `reserveSlot`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:857–910` 的 `reapIdleDisplays` |
| G257 | P1 | W062 | F33-05 | 控屏会话确认输入法恢复再复用 | 无 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:1109–1124` 的 `releaseLocked`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt:918–948` 的运行收尾 |
| G258 | P1 | W063 | F33-06 | 番剧规则按操作隔离解析结果 | 无 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:289–306` 的 `chapters`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:782–789` 与 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt:419–425` 的验证完成回调 |
| G259 | P1 | W063 | F33-07 | 番剧规则约束单源计算预算 | 无 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:160–165` 的 `validateAnimeRule` 与 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:220–235` 的 `matchesCaptchaResponse` |
| G262 | P1 | W036 | F34-01 | 工作流严格解析完整日期 | 无 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:310` parseDateTime |
| G263 | P1 | W022 | F34-02 | 维护协调器以单调时钟限定排空 | W023 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:271` withExclusiveMaintenance |
| G264 | P1 | W011 | F34-03 | 代理核心以单调时钟计探活 | 无 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:895` launchMihomoProcess |
| G265 | P1 | W025 | F34-04 | 书架导入先验证整批输入 | 无 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt:74` importByJson |
| G266 | P1 | W025 | F34-05 | 旧书源转换逐项校验结构 | 无 | `libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt:334` toNewUrl |
| G271 | P1 | W007 | F35-01 | 阅读客户端恢复平台信任与主机名验证 | 无 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:73–96` |
| G272 | P1 | W010 | F35-02 | 记忆提供方两条日志链均去标识 | W023 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:334–335,495` |
| G273 | P1 | W010 | F35-03 | 阅读解析与模型配置限诊断字段 | W066 | `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java:130,134`、`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt:326–328` |

#### Wave 8

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G279 | P1 | W087 | F36-01 | 首启资源逐键核语言覆盖 | 无 | `apps/android/src/main/res/values/strings_onboarding_redesign.xml:116–124` |
| G280 | P1 | W087 | F36-02 | 多语资源按审批等语义补齐 | 无 | `apps/android/src/main/res/values/strings_subagent.xml:116` |
| G281 | P1 | W087 | F36-03 | 题库、剪辑、图片控制使用本地化资源 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:261–270` |
| G282 | P1 | W075 | F36-04 | 工坊替换页补取消与后台提示 | W028 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:914–931` |
| G283 | P1 | W087 | F36-05 | 阅读导出按实际 Context 取资源 | 无 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt:445,508,513,1012` |
| G287 | P1 | W015 | F37-01 | Lint 准入比较候选新增实例 | W001、W005 | `.github/workflows/pr-check.yml:115`、`ci/README.md:163` |
| G288 | P1 | W015 | F37-02 | 基线归一保留重复次数及坐标证据 | W001 | `ci/script/normalize_lint_baseline.py:30`、`apps/android/lint-baseline.xml:4903` |
| G289 | P1 | W015 | F37-03 | 安全诊断逐项说明用途与控制 | W012、W059、W060 | `apps/android/src/main/res/xml/network_security_config.xml:4`、`apps/android/src/main/AndroidManifest.xml:626` |
| G290 | P1 | W015 | F37-04 | 静态持有逐项证明生命周期 | W026、W030、W039、W052、W057、W077 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:54`、`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:42` |
| G291 | P1 | W015 | F37-05 | 翻译豁免按来源收紧 | W070、W087 | `libraries/nightmare/lint.xml:7`、`ci/script/check_localizations.py:17` |
| G296 | P1 | W003 | F38-01 | 工具选测器发现被改套件 | 无 | `tools/android/select_targeted_tests.py:110–119`、`tools/android/select_targeted_tests.py:141–144` |
| G302 | P1 | W088 | F39-01 | 能力层先冻结公开类型与额度职责 | W022、W029 | `apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt:46` 的 BuiltInPlan.profile，`apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:561` 的 readCodexRateLimits |
| G303 | P1 | W088 | F39-02 | 引擎以明确结算接口收尾 | W029、W048 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1873` 的 ConversationTools 转型，`apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:152` 的 onRunSettled |
| G304 | P1 | W089 | F39-03 | 恢复边界先证明行为再更新导入锁 | W022、W024 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:545` 的 closeActiveInstanceForMaintenance，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1402` 的 CURRENT_SCHEMA_VERSION |
| G305 | P1 | W089 | F39-04 | 环境设置仅拆投影，保留提交 owner | W078、W026 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:290` 的 commitDualStoreEnvironmentEdits，`apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:132` 的 viewModel |
| G306 | P1 | W089 | F39-05 | 题库按事务与发布边界拆分 | W020、W027、W087 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1958` 的 applyAnswerInsideTransaction，`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2637` 的 persistStreamingSnapshot |
| G310 | P1 | W064 | F40-01 | Rust 导出入口逐个验证异常边界 | 无 | `crates/kiyori_search_jni/src/lib.rs:23`、`crates/kiyori_runtime_jni/src/lib.rs:309` |
| G311 | P1 | W064 | F40-02 | JNI 写回与编码失败保持可辨 | 无 | `crates/kiyori_search_jni/src/lib.rs:195`、`crates/kiyori_runtime_jni/src/anima.rs:29`、`crates/kiyori_runtime_jni/src/lib.rs:201` |

#### Wave 9

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G318 | P1 | W066 | F41-01 | 推理桥分开回调异常与主动停止 | W010、W065 | `libraries/llama/src/main/cpp/llama_jni_stub.cpp:1335–1349、1379`，`libraries/mnn/src/main/cpp/mnnllmnative.cpp:680–693、807、915–928、1042` |
| G319 | P1 | W066 | F41-02 | 会话回收等待在途租约 | W065 | `libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt:67–79、176–186`，`libraries/llama/src/main/cpp/llama_jni_stub.cpp:788–812` |
| G320 | P1 | W067 | F41-03 | 脚本桥按异常和在途调用收尾 | W065 | `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:765–770、787–803、821–842`，`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt:115–133` |
| G321 | P1 | W068 | F41-04 | 推理桥核容量及映射成功 | W065 | `libraries/mnn/src/main/cpp/mnnnetnative.cpp:215–240、345–392、402–449`，`libraries/mnn/src/main/cpp/mnnmodulennative.cpp:240–250、272–282` |
| G322 | P1 | W069 | F41-05 | 动画实例按代释放登记 | W065 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:41–56、179–187`，`libraries/dragonbones/cpp/JniBridge.cpp:63–69、366–372` |
| G327 | P1 | W005 | F42-01 | 扩展同步隔离测试输出与正式目录 | W001、W016 | `tools/example_packages/sync_example_packages.py:852`、`.github/workflows/pr-check.yml:342` |
| G328 | P1 | W016 | F42-02 | 绘图扩展限错误输出字段 | W005 | `extensions/xai_draw.ts:718`、`extensions/github/src/github/api.ts:78` |
| G329 | P1 | W016 | F42-03 | 消息扩展按协议确认成功 | W005 | `extensions/qqbot/src/shared/qqbot_openapi.ts:24–30`、`extensions/qqbot/src/shared/qqbot_runtime.ts:444` |
| G330 | P1 | W016 | F42-04 | 绘图提交显式界定重试边界 | W005 | `extensions/nanobanana_draw.ts:44–49`、`extensions/remote_kiyori/src/packages/remote_kiyori.ts:365–373` |
| G334 | P1 | W021 | F43-01 | 网页聊天区分未提交和受理未知 | W020 | `apps/web-chat/src/ui/features/chat/util/chatApi.ts:452–465,589`、`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1449–1479` |
| G335 | P1 | W021 | F43-02 | 请求按会话结算拒绝帧 | W020 | `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1352–1364,1398–1436,2078–2117` |
| G336 | P1 | W021 | F43-03 | 上传回包校验身份后才就绪 | W031 | `apps/web-chat/src/ui/features/chat/util/chatApi.ts:61–85,427–438`、`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1671–1696,1854–1866,1901–1917` |
| G337 | P1 | W017 | F43-04 | 网页卡片统一内容渲染约束 | 无 | `apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx:354–361,387–388` |
| G341 | P1 | W045 | F43-08 | 配套监督器确认退出后放行 | W048 | `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:153–203`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:596–615` |
| G344 | P1 | W040 | F43-12 | 配套身份存储串行读写并区分失败 | W048 | `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt:28–56,96–111`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:304–325` |
| G345 | P0 | W001 | F44-01 | CI 先准备固定终端输入再执行强制检查 | W014 | `.github/workflows/pr-check.yml:36,63,127,235`、`.github/workflows/android-build.yml:112,123,136` |
| G346 | P1 | W013 | F44-02 | 依赖准备先核摘要，分区暂存后替换 | W001 | `ci/script/prepare_android_dependencies.py:19–28,102–110,141–159`、`ci/script/download_android_dependencies.sh:19,32–40` |
| G347 | P1 | W014 | F44-03 | CI 选择器对齐 launcher 事件 | W001 | `ci/script/pr_check.py:42–98`、`apps/android/build.gradle.kts:1313–1325,1340–1349` |
| G348 | P1 | W014 | F44-04 | 手工构建先审计成功再允许上传 | W001 | `.github/workflows/android-build.yml:9–16,318–341,374–384` |
| G349 | P1 | W014 | F44-05 | 门禁由可信基准判断新增与语义变化 | W001、W015 | `.github/workflows/pr-check.yml:69–71,112–115,137–144`、`ci/script/check_localizations.py:393–431` |
| G350 | P1 | W014 | F44-06 | Node 选测以同份清单证明覆盖 | W001、W005 | `.github/workflows/pr-check.yml:298–342`、`.github/workflows/android-build.yml:251–281`、`package.json:17–19` |
| G355 | P1 | W019 | F45-01 | 产物契约复核目录联动 | W033 | `docs/doc-src/contracts/artifact_storage.md:14` |
| G356 | P1 | W019 | F45-02 | 产品壳契约按实际迁移条件修订 | W078 | `docs/doc-src/contracts/product_shell.md:113` |
| G357 | P1 | W019 | F45-03 | 入门指南核对权限和审批 | W030 | `docs/user-guide/getting_started.md:228` |
| G358 | P1 | W019 | F45-04 | 设置指南按当前层级定位 | W078 | `docs/doc-src/contracts/product_shell.md:142` |
| G359 | P1 | W019 | F45-05 | 账号契约区分本地操作与准入 | W004 | `docs/user-guide/kiyori_account.md:21` |
| G360 | P1 | W019 | F45-06 | 工具指南核实实际入口与提示 | W037 | `docs/user-guide/toolbox.md:270` |
| G361 | P1 | W019 | F45-07 | 扩展指南说明清理范围 | W005 | `docs/user-guide/extensions.md:27` |
| G362 | P1 | W019 | F45-08 | 搜索契约记录端点与失败语义 | W011 | `docs/doc-src/architecture/deepseek_web_search.md:31` |

<a id="prior"></a>

### 五份旧图与汇总治理的单独移交

旧图的级别取归档值，状态全部为待复核。先重定位、重放旧反例，仅已证残差可进入本表锁内改动。超出已列文件的部分只能提交证据，另案重审。这里的历史数量与目标不计入当前完成量。

| 原 ID | 原级别 | 归属 | 批次 | 独立签收条件与协作 |
| --- | --- | --- | --- | --- |
| RA1 | P1 | W055 | A | 受控书架入口与早期 Provider 分测，慢首读、overlay 和前台时限均需验证。W023 接宿主 |
| RA2 | P1 | W073 | A | 重放高段 61、70 与缺省参数，正文只在需要弹层时采样。阅读反馈交 W072 |
| NA1 | P1 | W070 | A | 退出诊断准备只认领一次，空结果也计一次，原 VM 与执行器保留 |
| NA2 | P1 | W070 | A | 准备页、抽屉、设备、日志按同一来源验语言与窗口，失败不重建 |
| WA1 | P1 | W075 | A | 真实入口分别测带快照、无快照与预览。适配由 W028 评审，ms、id 单验 |
| WA2 | P1 | W075 | A | 验证数据库首发和 0、299、300 ms 加载边界，部分重排不丢隐藏项。受限 VM 交 W028 判定 |
| WA4 | P1 | W075 | A | 首页浮层和底栏同源，末项可触，动作不重复，D 只验 W01-03 |
| WA5 | P1 | W075 | A | 构建、签名、向导与聊天同时验禁用、关闭次数和独立壳。W028 收适配需求，D 补验 |
| XA1 | P1 | W073 | A | 三进程对照只读根和指纹，旧代不发布。宿主与两入口交 W023、W070、W075 |
| XA2 | P1 | W073 | A | 实测省电和减少透明效果，注销后无叠加，传统弹层保留。关闭场景与 D1 分开 |
| P0-LOG | P0 | W002 | B | S0 单独复核网页、模型、传输、MCP。系统、队列、文件和导出做合成标记检查。旧 17 点不外推 |
| P0-JS | P0 | W002 | B | S0 独立核脚本及桥接打印和真实注册。未见静态调用不能推定不可达或已泄露 |
| B-ARCH | P1 | W089 | B | 重建历史 478 条消费边与装配角色，按实际路径逐条定责。W088 供额度和结算证据，无批量迁移权 |
| B-LOCK | P1 | W089 | B | 旧 44 与 29 的计数和目标多重集单独查，177 仅为旧预计值。未证明等价不得刷新锁 |
| C-DRIFT | P1 | W019 | C | settings 项目与脚本入口为准，检查器反例覆盖路径缺失和模块漂移 |
| C-INDEX | P1 | W019 | C | 重算目录完整性、重复编号与完成态。先核入链，需改名或迁移另立清单 |
| D1-CORE | P1 | W076 | D | 重跑旧控件和滑杆。已有修复不重复派发 |
| D2-OVERLAY | P1 | W042 | D | 播放器外部入口和浮窗在七语、窄屏、大字、暗色独立签收，Manifest 仅 W015 持有 |
| E1-PERF | P1 | W051 | E | 服务同步等待重测，W073 核省电监听，W052 核壳重组。三条证据独立，不拿麦克风结果替代 |
| E2-APK-R8 | P1 | W091 | E | W071 核图标反射和差异规则，W014 核终包。历史空隙不结转，不依据旧包提前删依赖 |

两个旧 P0 的局部反证分别是现存脱敏层与调用可达性未决。复核 `apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:148–149` 的 onConsoleMessage、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:449–451` 的自由文本、`apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt:45,78,87` 与 `apps/android/src/main/java/com/kiyori/feature/token/webview/DeepseekJsInterface.kt:16–18`。不取真实账户或日志，不删兼容桥。W002 复测 V46-05 的独立旧案部分。

| 汇总治理键 | 级别 | 主责 | 联签条件 |
| --- | --- | --- | --- |
| F46-01 | P1 | W023 | 启动与偏好发布同写，窗口冷热各验 V46-02 |
| F46-02 | P1 | W028 | W008 持构建生成源，受限适配与独立壳 V46-05 |
| F46-03 | P1 | W024 | W090 后接，V46-04 原 kapt 固证 |
| F47-01 | P1 | W001 | W003 执行证明，V47-01、V47-02 |
| F47-02 | P1 | W022 | W023 早期准入，联合演练 V47-06 |
| F47-03 | P1 | W024 | 样本先于试验，W090 对照 V47-07 |
| F48-01 | P1 | W028 | 五个写集替换，V48-01 |
| F48-02 | P1 | W075 | W074 与 W075 分接 A 的四项和五项，D 只验 V48-02 |
| F48-03 | P1 | W022 | 接 W023 的全部首读证据才允许启用，V48-03 |
| F48-04 | P1 | W024 | 原导出、修复、实验分开，V48-04 |

49 的守卫建设沿 44-F、44-H 归 W014，44-G 与工作流归 W001。02、37、39 依次归 W003、W015、W089。新增三份证据测试在 W001 逐文件列明，绝不由 49 再领同名文件。F50-01 至 F50-05 的实施归属依次为 W001、W008 联 W028、W022 联 W023、W003、W024。

<a id="locks"></a>

### 唯一文件写权表

每行一个规范路径。现有生成物仅允许通过已审来源再生并核对最小差异。拟生成仅由原处理器生成。拟增是建议位置，已有同名实体时停止覆盖并由本人重新定位。现有文件中的兼容接口、第三方原文、历史证据与授权边界仍受第 6 章约束。原文的目录、缩写、序号、首锚与临时构建输出均不能额外授权。下表之外只读，发现缺路径时冻结该切口，按同一仲裁和无环检查重新签发，不扩大本表。

#### S0 归属

| 工单 | 性质 | 产品根相对路径 | 限定用途 |
| --- | --- | --- | --- |
| W001 | 现有 | `.github/workflows/pr-check.yml` | 受信准备及后继门禁接线 |
| W001 | 现有 | `.github/workflows/android-build.yml` | 受信准备及后继门禁接线 |
| W001 | 拟增 | `ci/test/test_workflow_execution.py` | 仅该卡夹具、反例及断言 |
| W001 | 现有 | `ci/script/check_formal_readiness.py` | 守卫实现及策略输入 |
| W001 | 现有 | `ci/test/test_formal_readiness.py` | 仅该卡夹具、反例及断言 |
| W001 | 拟增 | `ci/script/check_gate_results.py` | 守卫实现及策略输入 |
| W001 | 拟增 | `ci/test/test_gate_results.py` | 仅该卡夹具、反例及断言 |
| W001 | 拟增 | `config/ci/required-evidence.toml` | 守卫实现及策略输入 |
| W001 | 现有 | `ci/test/test_pr_check.py` | 仅该卡夹具、反例及断言 |
| W001 | 拟增 | `ci/test/test_evidence_matrix.py` | 仅该卡夹具、反例及断言 |
| W001 | 拟增 | `ci/test/test_evidence_identity.py` | 仅该卡夹具、反例及断言 |
| W001 | 拟增 | `ci/test/test_evidence_replay.py` | 仅该卡夹具、反例及断言 |
| W001 | 现有 | `docs/TODO/android_focus/index.md` | 当前专项总计划及证据索引，保留历史 |
| W002 | 现有 | `apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt` | 卡内行为与调用点 |
| W002 | 现有 | `apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt` | 卡内行为与调用点 |
| W002 | 现有 | `apps/android/src/main/java/com/kiyori/feature/token/webview/DeepseekJsInterface.kt` | 卡内行为与调用点 |
| W002 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt` | W002 字段收口，后接 W012 出站策略 |
| W002 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt` | 卡内行为与调用点 |
| W002 | 现有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt` | 卡内行为与调用点 |
| W002 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/token/webview/TokenPopupLifetimeTest.kt` | 仅该卡夹具、反例及断言 |
| W002 | 拟增 | `ci/test/test_legacy_log_fields.py` | 仅该卡夹具、反例及断言 |

#### S1 归属

| 工单 | 性质 | 产品根相对路径 | 限定用途 |
| --- | --- | --- | --- |
| W003 | 现有 | `tools/android/select_targeted_tests.py` | 输出带理由的消费者建议，不执行测试 |
| W003 | 现有 | `ci/test/test_select_targeted_tests.py` | 映射正反样本及空集断言 |
| W003 | 现有 | `tools/android/README.md` | 权威说明或专项事实同步 |
| W003 | 拟增 | `tools/android/tool_test_targets.py` | 工具自测模块与发现目录映射 |
| W003 | 拟增 | `ci/test/test_tool_test_targets.py` | 工具测试发现反例 |
| W003 | 拟增 | `tools/android/test/test_audit_selection_coverage.py` | 仅该卡夹具、反例及断言 |
| W004 | 现有 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt` | 卡内行为与调用点 |
| W004 | 现有 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountSecurity.kt` | 卡内行为与调用点 |
| W004 | 现有 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSection.kt` | 卡内行为与调用点 |
| W004 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountTransitionTest.kt` | 仅该卡夹具、反例及断言 |
| W005 | 现有 | `tools/example_packages/sync_example_packages.py` | 示例交付 · R04 |
| W005 | 现有 | `ci/test/test_toolpkg_sync.py` | 仅该卡夹具、反例及断言 |
| W005 | 现有 | `ci/README.md` | 权威说明或专项事实同步 |
| W005 | 现有 | `tools/example_packages/audit_packages.py` | 示例交付 · R04 |
| W005 | 现有 | `tools/example_packages/test_audit_packages.py` | 仅该卡夹具、反例及断言 |
| W006 | 现有 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt` | 卡内行为与调用点 |
| W006 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/player/DanmakuInputRestorationTest.kt` | 仅该卡夹具、反例及断言 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/http/SSLHelper.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetHelper.kt` | 卡内行为与调用点 |
| W007 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/http/ReaderTransportPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderProxyBridge.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetInterceptor.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetCoroutineInterceptor.kt` | 卡内行为与调用点 |
| W008 | 现有 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt` | 卡内行为与调用点 |
| W008 | 拟增 | `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTaskTest.kt` | 仅该卡夹具、反例及断言 |
| W008 | 现有 | `tools/webtoapp/configure_build.py` | 工坊构建 · 01-B/D |
| W008 | 现有生成物 | `libraries/webtoapp/build.gradle.kts` | 构建适配再生比对 |
| W008 | 现有生成物 | `libraries/webtoapp/shell/build.gradle.kts` | 构建适配再生比对 |
| W008 | 拟增 | `ci/test/test_webtoapp_build_adapter.py` | 仅该卡夹具、反例及断言 |
| W008 | 拟增 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncShellTemplateTask.kt` | 卡内行为与调用点 |
| W008 | 拟增 | `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/SyncShellTemplateTaskTest.kt` | 仅该卡夹具、反例及断言 |
| W008 | 拟增 | `libraries/webtoapp/consumer-rules.pro` | 精确回调和反射规则 |
| W008 | 现有生成物 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateShellStringsTask.kt` | 构建适配再生比对 |
| W008 | 现有生成物 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt` | 构建适配再生比对 |
| W008 | 现有生成物 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildMuslBridgeTask.kt` | 构建适配再生比对 |
| W008 | 拟增 | `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/GenerateShellStringsTaskTest.kt` | 仅该卡夹具、反例及断言 |
| W008 | 拟增 | `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTaskTest.kt` | 仅该卡夹具、反例及断言 |
| W009 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt` | 仅该卡夹具、反例及断言 |
| W010 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt` | 仅兼容实现内部，冻结接口 |
| W010 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/logging/DocumentLogContractTest.kt` | 仅该卡夹具、反例及断言 |
| W010 | 现有 | `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java` | 卡内行为与调用点 |
| W010 | 现有 | `libraries/reader/modules/book/src/main/java/me/ag2s/epublib/epub/NCXDocumentV3.java` | 卡内行为与调用点 |
| W010 | 现有 | `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt` | W010 脱敏，后接 W066 首错传播 |
| W010 | 拟增 | `ci/test/test_android_log_payload_policy.py` | 仅该卡夹具、反例及断言 |
| W011 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt` | 卡内行为与调用点 |
| W011 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt` | W011 路由，后接 W027 代际封口 |
| W011 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/network/ServiceRouteAssemblyTest.kt` | 仅该卡夹具、反例及断言 |
| W011 | 拟增 | `apps/android/src/main/java/com/kiyori/platform/network/RequiredNetworkRoute.kt` | 卡内行为与调用点 |
| W011 | 现有 | `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptCatalogClient.kt` | 卡内行为与调用点 |
| W011 | 现有 | `apps/android/src/main/java/com/kiyori/platform/accounts/chatgpt/ChatGptLoginTransport.kt` | 卡内行为与调用点 |
| W011 | 现有 | `apps/android/src/main/java/com/kiyori/platform/accounts/secure/OidcSignatures.kt` | 卡内行为与调用点 |
| W011 | 现有 | `apps/android/src/main/java/com/kiyori/platform/engines/CodexImageGeneration.kt` | 卡内行为与调用点 |
| W011 | 现有 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt` | 卡内行为与调用点 |
| W012 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt` | 卡内行为与调用点 |
| W012 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/http/ResponseHandoffTest.kt` | 仅该卡夹具、反例及断言 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/platform/network/OutboundCredentialPolicy.kt` | 卡内行为与调用点 |
| W012 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/network/RedirectCredentialScopeTest.kt` | 仅该卡夹具、反例及断言 |
| W012 | 拟增 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ToolHttpTransport.kt` | 卡内行为与调用点 |
| W012 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ToolHttpTransportTest.kt` | 仅该卡夹具、反例及断言 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt` | 卡内行为与调用点 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceListFetcher.kt` | 卡内行为与调用点 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt` | 卡内行为与调用点 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt` | 卡内行为与调用点 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt` | 卡内行为与调用点 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt` | 卡内行为与调用点 |
| W012 | 拟增 | `ci/script/check_okhttp_ownership.py` | 守卫实现及策略输入 |
| W012 | 拟增 | `ci/tests/test_okhttp_ownership.py` | 仅该卡夹具、反例及断言 |
| W013 | 现有 | `ci/script/prepare_android_dependencies.py` | 守卫实现及策略输入 |
| W013 | 现有 | `ci/script/download_android_dependencies.sh` | 守卫实现及策略输入 |
| W013 | 现有 | `ci/test/test_android_dependencies.py` | 仅该卡夹具、反例及断言 |
| W014 | 现有 | `ci/script/check_repo_hygiene.py` | 守卫实现及策略输入 |
| W014 | 现有 | `ci/test/test_repo_hygiene.py` | 仅该卡夹具、反例及断言 |
| W014 | 现有 | `ci/script/pr_check.py` | 守卫实现及策略输入 |
| W014 | 拟增 | `ci/test/test_route_coverage.py` | 仅该卡夹具、反例及断言 |
| W014 | 拟增 | `config/ci/routes.toml` | 守卫实现及策略输入 |
| W014 | 拟增 | `ci/contract/GuardSuite.java` | 守卫实现及策略输入 |
| W014 | 拟增 | `ci/contract/GuardCases.java` | 仅该卡夹具、反例及断言 |
| W014 | 拟增 | `ci/script/collect_contract_facts.py` | 守卫实现及策略输入 |
| W014 | 拟增 | `ci/test/test_contract_facts.py` | 仅该卡夹具、反例及断言 |
| W014 | 现有 | `tools/android/audit_android.py` | CI 路由与制品 |
| W015 | 现有 | `ci/script/normalize_lint_baseline.py` | 守卫实现及策略输入 |
| W015 | 现有 | `ci/test/test_normalize_lint_baseline.py` | 仅该卡夹具、反例及断言 |
| W015 | 现有 | `apps/android/lint-baseline.xml` | 只减已证实例，与摘要同审 |
| W015 | 拟增 | `ci/script/check_lint_delta.py` | 守卫实现及策略输入 |
| W015 | 拟增 | `ci/test/test_check_lint_delta.py` | 仅该卡夹具、反例及断言 |
| W015 | 现有 | `libraries/nightmare/lint.xml` | 限定资源、身份或规则核验 |
| W015 | 拟增 | `ci/test/test_nightmare_owned_resources.py` | 仅该卡夹具、反例及断言 |
| W015 | 现有 | `apps/android/src/main/AndroidManifest.xml` | 限定资源、身份或规则核验 |
| W015 | 现有 | `apps/android/src/main/res/xml/network_security_config.xml` | 限定资源、身份或规则核验 |
| W015 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt` | 卡内行为与调用点 |
| W015 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/VirtualDisplayManager.kt` | 卡内行为与调用点 |
| W015 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt` | 卡内行为与调用点 |
| W015 | 拟增 | `ci/test/test_audit_retention_contract.py` | 仅该卡夹具、反例及断言 |
| W015 | 现有 | `ci/script/check_localizations.py` | 守卫实现及策略输入 |
| W015 | 现有 | `ci/test/test_localizations.py` | 仅该卡夹具、反例及断言 |
| W016 | 现有 | `extensions/github/src/github/api.ts` | 扩展发送 |
| W016 | 现有 | `extensions/github/src/utils/wrap.ts` | 扩展发送 |
| W016 | 现有 | `extensions/github/src/index.ts` | 扩展发送 |
| W016 | 现有生成物 | `extensions/github.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `apps/android/src/main/assets/packages/github.js` | 正式分发链再生比对 |
| W016 | 现有 | `extensions/remote_kiyori/src/packages/remote_kiyori.ts` | 扩展发送 |
| W016 | 拟增 | `tools/example_packages/write_request_policy.test.mjs` | 仅该卡夹具、反例及断言 |
| W016 | 现有 | `extensions/qqbot/src/shared/qqbot_openapi.ts` | 扩展发送 |
| W016 | 现有 | `extensions/qqbot/src/shared/qqbot_runtime.ts` | 扩展发送 |
| W016 | 现有 | `extensions/qqbot/src/shared/qqbot_auto_reply.ts` | 扩展发送 |
| W016 | 拟增 | `tools/example_packages/qqbot_send_contract.test.mjs` | 仅该卡夹具、反例及断言 |
| W016 | 现有 | `extensions/minimax_draw.ts` | 扩展发送 |
| W016 | 现有生成物 | `extensions/minimax_draw.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `apps/android/src/main/assets/packages/minimax_draw.js` | 正式分发链再生比对 |
| W016 | 现有 | `extensions/openai_draw.ts` | 扩展发送 |
| W016 | 现有生成物 | `extensions/openai_draw.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `apps/android/src/main/assets/packages/openai_draw.js` | 正式分发链再生比对 |
| W016 | 现有 | `extensions/qwen_draw.ts` | 扩展发送 |
| W016 | 现有生成物 | `extensions/qwen_draw.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `apps/android/src/main/assets/packages/qwen_draw.js` | 正式分发链再生比对 |
| W016 | 现有 | `extensions/siliconflow_draw.ts` | 扩展发送 |
| W016 | 现有生成物 | `extensions/siliconflow_draw.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `apps/android/src/main/assets/packages/siliconflow_draw.js` | 正式分发链再生比对 |
| W016 | 现有 | `extensions/zhipu_draw.ts` | 扩展发送 |
| W016 | 现有生成物 | `extensions/zhipu_draw.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `apps/android/src/main/assets/packages/zhipu_draw.js` | 正式分发链再生比对 |
| W016 | 现有 | `extensions/xai_draw.ts` | 扩展发送 |
| W016 | 现有生成物 | `extensions/xai_draw.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `apps/android/src/main/assets/packages/xai_draw.js` | 正式分发链再生比对 |
| W016 | 现有 | `extensions/nanobanana_draw.ts` | 扩展发送 |
| W016 | 现有生成物 | `extensions/nanobanana_draw.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `apps/android/src/main/assets/packages/nanobanana_draw.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `extensions/remote_kiyori/dist/packages/remote_kiyori.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `extensions/qqbot/dist/shared/qqbot_openapi.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `extensions/qqbot/dist/shared/qqbot_runtime.js` | 正式分发链再生比对 |
| W016 | 现有生成物 | `extensions/qqbot/dist/shared/qqbot_auto_reply.js` | 正式分发链再生比对 |
| W017 | 现有 | `apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx` | 网页卡片 |
| W017 | 拟增 | `apps/web-chat/src/ui/features/chat/components/part/SafeHtmlCard.tsx` | 网页卡片 |
| W018 | 现有 | `apps/android/src/main/res/xml/backup_rules.xml` | 限定资源、身份或规则核验 |
| W018 | 现有 | `apps/android/src/main/res/xml/data_extraction_rules.xml` | 限定资源、身份或规则核验 |
| W018 | 拟增 | `apps/android/src/main/java/com/kiyori/data/backup/BackupEntryPolicy.kt` | 卡内行为与调用点 |
| W018 | 拟增 | `apps/android/src/test/java/com/kiyori/data/backup/BackupEntryPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W018 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt` | 卡内行为与调用点 |
| W018 | 现有 | `apps/android/src/test/java/com/kiyori/feature/anime/AnimeSyncCredentialsTest.kt` | 仅该卡夹具、反例及断言 |
| W019 | 现有 | `docs/doc-src/architecture/deepseek_web_search.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/architecture/kiyori_file_manager.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/architecture/openai_hosted_web_search.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/accessibility_automation.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/artifact_storage.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/bilibili_account.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/bilibili_bangumi.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/extensions_workspace.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/github_account.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/kazumi_anime.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/platform_storage.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/product_shell.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/speech_transcription.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/toolbox_workbench.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/unified_accounts_and_engines.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/bilibili_bangumi.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/bilibili_library.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/extensions.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/files_and_workspaces.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/getting_started.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/kazumi_anime.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/kiyori_account.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/network_and_media.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/privacy_and_data.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/text_to_speech.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/toolbox.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/user-guide/video_player.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/dev-core/REPOSITORY_LAYOUT.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/SCRIPT_DEV_GUIDE.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/CATALOG.md` | 仅按正式源再生，禁手编 |
| W019 | 现有 | `ci/script/check_documentation.py` | 守卫实现及策略输入 |
| W019 | 现有 | `docs/TODO/ui_style_unification/01_full_inventory.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/TODO/ui_style_unification/01_material_design_plan.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/TODO/enterprise_product_audit/index.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/TODO/catalog.md` | 仅按正式源再生，禁手编 |
| W019 | 现有 | `ci/test/test_documentation.py` | 仅该卡夹具、反例及断言 |

#### S2 归属

| 工单 | 性质 | 产品根相对路径 | 限定用途 |
| --- | --- | --- | --- |
| W020 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | 卡内行为与调用点 |
| W020 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt` | 卡内行为与调用点 |
| W020 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/TurnPublicationPort.kt` | 卡内行为与调用点 |
| W020 | 现有 | `apps/android/src/test/java/com/kiyori/platform/services/core/MessageProcessingDelegateTest.kt` | 仅该卡夹具、反例及断言 |
| W020 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/ChatDraftProtectionTest.kt` | 仅该卡夹具、反例及断言 |
| W020 | 拟增 | `apps/android/src/main/java/com/kiyori/platform/services/core/ChatDraftCheckpoint.kt` | 卡内行为与调用点 |
| W021 | 现有 | `apps/web-chat/src/ui/features/chat/util/chatApi.ts` | 网页回执 · R08 |
| W021 | 现有 | `apps/web-chat/src/ui/features/chat/util/chatTypes.ts` | 网页回执 · R08 |
| W021 | 现有 | `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts` | 网页回执 · R08 |
| W021 | 现有 | `apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx` | 网页回执 · R08 |
| W021 | 拟增 | `apps/web-chat/scripts/check-turn.mjs` | 网页回执 · R08 |
| W021 | 拟增 | `apps/web-chat/src/ui/features/chat/util/turnState.ts` | 网页回执 · R08 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt` | 卡内行为与调用点 |
| W022 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt` | 仅兼容实现内部，冻结接口 |
| W022 | 拟增 | `apps/android/src/main/java/com/kiyori/data/backup/ProcessMaintenanceLease.kt` | 卡内行为与调用点 |
| W022 | 拟增 | `apps/android/src/main/java/com/kiyori/data/backup/RestoreCommitProtocol.kt` | 卡内行为与调用点 |
| W022 | 拟增 | `apps/android/src/test/java/com/kiyori/data/backup/RestoreCommitProtocolTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt` | 卡内行为与调用点 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt` | 卡内行为与调用点 |
| W022 | 现有 | `apps/android/src/test/java/com/kiyori/data/backup/BackupCompatibilityAndAtomicityTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 拟增 | `apps/android/src/test/java/com/kiyori/data/backup/DomainCaptureTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 拟增 | `apps/android/src/test/java/com/kiyori/data/backup/RawRestorePlanTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt` | 卡内行为与调用点 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt` | 卡内行为与调用点 |
| W022 | 拟增 | `apps/android/src/test/java/com/kiyori/data/backup/OwnerMaintenanceTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt` | 卡内行为与调用点 |
| W022 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/data/backup/BackupRestoreContractTest.kt` | 仅该卡夹具、反例及断言 |
| W023 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt` | 仅兼容实现内部，冻结接口 |
| W023 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/provider/ProviderColdEntryTest.kt` | 仅该卡夹具、反例及断言 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashProcessIdentity.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/GlobalExceptionHandler.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt` | 卡内行为与调用点 |
| W023 | 现有 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt` | 卡内行为与调用点 |
| W023 | 拟增 | `apps/android/src/test/java/com/kiyori/app/ProcessStartupPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt` | 仅兼容实现内部，冻结接口 |
| W023 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt` | 仅兼容实现内部，冻结接口 |
| W023 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/feature/recovery/RecoveryPresentationTest.kt` | 仅该卡夹具、反例及断言 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationAppearance.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/integration/reading/ReaderLauncher.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppLauncher.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/test/java/com/kiyori/design/theme/KiyoriGlobalAppearanceEngineTest.kt` | 仅该卡夹具、反例及断言 |
| W024 | 现有 | `apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt` | 仅该卡夹具、反例及断言 |
| W024 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/data/db/AppRoomChainTest.kt` | 仅该卡夹具、反例及断言 |
| W024 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt` | 仅兼容实现内部，冻结接口 |
| W024 | 现有 | `apps/android/build.gradle.kts` | 仅注册、变体与处理器接线 |
| W024 | 拟生成 | `apps/android/schemas/com.ai.assistance.operit.data.db.AppDatabase/37.json` | 原 kapt 的 37 对照，禁手编 |
| W025 | 现有 | `libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt` | 仅该卡夹具、反例及断言 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/DatabaseMigrations.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/build.gradle.kts` | 仅注册、变体与处理器接线 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt` | 卡内行为与调用点 |
| W025 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/ChapterReplaceTransactionTest.kt` | 仅该卡夹具、反例及断言 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/storage/Restore.kt` | 卡内行为与调用点 |
| W026 | 现有 | `apps/android/src/test/java/com/kiyori/data/model/MemoryRepositoryCompatibilityTest.kt` | 仅该卡夹具、反例及断言 |
| W026 | 现有 | `apps/android/src/test/java/com/kiyori/data/repository/MemoryRepositoryHardeningTest.kt` | 仅该卡夹具、反例及断言 |
| W026 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt` | 仅兼容实现内部，冻结接口 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt` | 卡内行为与调用点 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt` | 卡内行为与调用点 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/vector/VectorIndexManager.kt` | 卡内行为与调用点 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt` | 卡内行为与调用点 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt` | 卡内行为与调用点 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt` | 卡内行为与调用点 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt` | 卡内行为与调用点 |
| W026 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/knowledge/MemoryEditRestoreTest.kt` | 仅该卡夹具、反例及断言 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt` | 卡内行为与调用点 |
| W026 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/camera/PhotoDraftBudgetTest.kt` | 仅该卡夹具、反例及断言 |
| W027 | 现有 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt` | 仅该卡夹具、反例及断言 |
| W027 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt` | 卡内行为与调用点 |
| W027 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSqlite.kt` | 卡内行为与调用点 |
| W027 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt` | 卡内行为与调用点 |
| W027 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/PersistenceBoundaryContractTest.kt` | 仅该卡夹具、反例及断言 |
| W027 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt` | 卡内行为与调用点 |
| W027 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt` | 卡内行为与调用点 |
| W027 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankSearchGenerationTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 现有 | `tools/webtoapp/integration.py` | 仅 48-C 合同内有界适配 |
| W028 | 现有 | `tools/webtoapp/test_integration.py` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/NodeBindingEpoch.kt` | 卡内行为与调用点 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/WebBackOwnershipTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/PreviewCancellation.kt` | 卡内行为与调用点 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/PreviewCancellationTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/ForegroundLeaseContractTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/CategoryTransactionTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/core/sample/SampleDeliveryContractTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/main/java/com/webtoapp/core/sample/SampleContentVerifier.kt` | 卡内行为与调用点 |
| W028 | 现有 | `docs/doc-src/contracts/webtoapp_packaging.md` | 权威说明或专项事实同步 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/PendingInteractionStore.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/test/java/com/kiyori/platform/services/core/ExternalEngineTurnRunnerTest.kt` | 仅该卡夹具、反例及断言 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/EngineDao.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/EngineRunRepository.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/RunJournal.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/DeliveryRecovery.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/test/java/com/kiyori/data/engines/MessageTargetOwnershipTest.kt` | 仅该卡夹具、反例及断言 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt` | 卡内行为与调用点 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt` | 卡内行为与调用点 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentPermissionBridge.kt` | 卡内行为与调用点 |
| W030 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt` | 仅该卡夹具、反例及断言 |
| W030 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentAuditDeliveryTest.kt` | 仅该卡夹具、反例及断言 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt` | 卡内行为与调用点 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` | 卡内行为与调用点 |
| W030 | 拟增 | `apps/android/src/test/java/com/kiyori/data/audit/ConversationBranchSelectionTest.kt` | 仅该卡夹具、反例及断言 |
| W030 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt` | 仅兼容实现内部，冻结接口 |
| W031 | 现有 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt` | 卡内行为与调用点 |
| W031 | 现有 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt` | 卡内行为与调用点 |
| W031 | 现有 | `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriDataCleanupTest.kt` | 仅该卡夹具、反例及断言 |
| W031 | 现有 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt` | 卡内行为与调用点 |
| W031 | 现有 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt` | 卡内行为与调用点 |
| W031 | 现有 | `apps/android/src/test/java/com/kiyori/integration/http/Wave7WebBridgeHardeningTest.kt` | 仅该卡夹具、反例及断言 |
| W031 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt` | 卡内行为与调用点 |
| W031 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/utils/ACacheQuotaTest.kt` | 仅该卡夹具、反例及断言 |
| W032 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt` | 卡内行为与调用点 |
| W032 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadFiles.java` | 卡内行为与调用点 |
| W032 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserDownloadPublicationTest.kt` | 仅该卡夹具、反例及断言 |
| W032 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserDownloadCleanupTest.kt` | 仅该卡夹具、反例及断言 |
| W033 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt` | 卡内行为与调用点 |
| W033 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBinTest.kt` | 仅该卡夹具、反例及断言 |
| W034 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt` | 卡内行为与调用点 |
| W034 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt` | 卡内行为与调用点 |
| W034 | 现有 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspaceAndToolsTest.kt` | 仅该卡夹具、反例及断言 |
| W034 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioPersistence.kt` | 卡内行为与调用点 |
| W035 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt` | 卡内行为与调用点 |
| W035 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt` | 卡内行为与调用点 |
| W035 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt` | 卡内行为与调用点 |
| W035 | 现有 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorDeepRegressionTest.kt` | 仅该卡夹具、反例及断言 |
| W035 | 现有 | `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt` | 卡内行为与调用点 |
| W035 | 现有 | `apps/android/src/test/java/com/kiyori/data/imageprocessing/ImageDraftStoreAndFaultTest.kt` | 仅该卡夹具、反例及断言 |
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt` | 受信准备及后继门禁接线 |
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt` | 受信准备及后继门禁接线 |
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt` | 卡内行为与调用点 |
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt` | 受信准备及后继门禁接线 |
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt` | 受信准备及后继门禁接线 |
| W036 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/workflows/NodeEditRestorationTest.kt` | 仅该卡夹具、反例及断言 |
| W037 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt` | 卡内行为与调用点 |
| W037 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherConfigStore.kt` | 卡内行为与调用点 |
| W037 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/QWeatherProvider.kt` | 卡内行为与调用点 |
| W037 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt` | 卡内行为与调用点 |
| W037 | 现有 | `apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherEngineTest.kt` | 仅该卡夹具、反例及断言 |
| W037 | 现有 | `apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherNetworkRegressionTest.kt` | 仅该卡夹具、反例及断言 |
| W037 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt` | 卡内行为与调用点 |
| W037 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCityManageScreen.kt` | 卡内行为与调用点 |
| W037 | 现有 | `apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherCityPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W037 | 现有 | `apps/android/src/test/java/com/kiyori/feature/toolbox/weather/WeatherUiRobolectricTest.kt` | 仅该卡夹具、反例及断言 |
| W037 | 拟增 | `apps/android/src/main/res/values/strings_ux12_e.xml` | 限定资源、身份或规则核验 |
| W037 | 拟增 | `apps/android/src/main/res/values-en/strings_ux12_e.xml` | 限定资源、身份或规则核验 |
| W037 | 拟增 | `apps/android/src/main/res/values-es/strings_ux12_e.xml` | 限定资源、身份或规则核验 |
| W037 | 拟增 | `apps/android/src/main/res/values-id/strings_ux12_e.xml` | 限定资源、身份或规则核验 |
| W037 | 拟增 | `apps/android/src/main/res/values-ko/strings_ux12_e.xml` | 限定资源、身份或规则核验 |
| W037 | 拟增 | `apps/android/src/main/res/values-ms/strings_ux12_e.xml` | 限定资源、身份或规则核验 |
| W037 | 拟增 | `apps/android/src/main/res/values-pt-rBR/strings_ux12_e.xml` | 限定资源、身份或规则核验 |
| W038 | 现有 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt` | 卡内行为与调用点 |
| W038 | 现有 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt` | 卡内行为与调用点 |
| W038 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/files/components/ArchiveVaultPresentationTest.kt` | 仅该卡夹具、反例及断言 |
| W039 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt` | 卡内行为与调用点 |
| W039 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/details/SquadPayloadStateTest.kt` | 仅该卡夹具、反例及断言 |
| W039 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` | 卡内行为与调用点 |
| W039 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt` | 卡内行为与调用点 |
| W039 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/extensions/screens/PackageImportFeedbackTest.kt` | 仅该卡夹具、反例及断言 |
| W039 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt` | 卡内行为与调用点 |
| W039 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/details/ConversationDetailsTest.kt` | 仅该卡夹具、反例及断言 |
| W039 | 拟增 | `apps/android/src/main/res/values/strings_ux12_a.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values/strings_ux12_c.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values/strings_ux12_d.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-en/strings_ux12_a.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-en/strings_ux12_c.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-en/strings_ux12_d.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-es/strings_ux12_a.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-es/strings_ux12_c.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-es/strings_ux12_d.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-id/strings_ux12_a.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-id/strings_ux12_c.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-id/strings_ux12_d.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-ko/strings_ux12_a.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-ko/strings_ux12_c.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-ko/strings_ux12_d.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-ms/strings_ux12_a.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-ms/strings_ux12_c.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-ms/strings_ux12_d.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-pt-rBR/strings_ux12_a.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-pt-rBR/strings_ux12_c.xml` | 限定资源、身份或规则核验 |
| W039 | 拟增 | `apps/android/src/main/res/values-pt-rBR/strings_ux12_d.xml` | 限定资源、身份或规则核验 |
| W040 | 现有 | `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt` | 卡内行为与调用点 |
| W040 | 现有 | `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityCoordinator.kt` | 卡内行为与调用点 |
| W040 | 拟增 | `apps/antigravity-runtime/src/test/java/com/kiyori/antigravityruntime/LeaseIdentityTest.kt` | 仅该卡夹具、反例及断言 |

#### S3 归属

| 工单 | 性质 | 产品根相对路径 | 限定用途 |
| --- | --- | --- | --- |
| W041 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt` | 仅兼容实现内部，冻结接口 |
| W041 | 现有 | `apps/android/src/androidTest/java/com/kiyori/runtime/player/runtime/PlayerRuntimeServiceAndroidTest.kt` | 仅该卡夹具、反例及断言 |
| W041 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt` | 仅兼容实现内部，冻结接口 |
| W041 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt` | 仅兼容实现内部，冻结接口 |
| W042 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` | 卡内行为与调用点 |
| W042 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt` | 卡内行为与调用点 |
| W042 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt` | 仅兼容实现内部，冻结接口 |
| W042 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W042 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt` | 仅兼容实现内部，冻结接口 |
| W042 | 现有 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt` | 卡内行为与调用点 |
| W042 | 拟增 | `apps/android/src/main/res/values/player_overlay_status.xml` | 限定资源、身份或规则核验 |
| W042 | 拟增 | `apps/android/src/main/res/values-en/player_overlay_status.xml` | 限定资源、身份或规则核验 |
| W042 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicPlaybackPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W042 | 现有 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt` | 卡内行为与调用点 |
| W042 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/player/VideoAudioFocusPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W043 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt` | 仅兼容实现内部，冻结接口 |
| W043 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeProtocol.kt` | 仅兼容实现内部，冻结接口 |
| W043 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeProtocolTest.kt` | 仅该卡夹具、反例及断言 |
| W043 | 现有 | `apps/android/src/androidTest/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeServiceAndroidTest.kt` | 仅该卡夹具、反例及断言 |
| W043 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt` | 仅兼容实现内部，冻结接口 |
| W044 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt` | 卡内行为与调用点 |
| W044 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaPublicationTest.kt` | 仅该卡夹具、反例及断言 |
| W045 | 现有 | `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt` | 卡内行为与调用点 |
| W045 | 现有 | `apps/android/src/test/java/com/kiyori/integration/ai/engines/SandboxFilesystemEngineTest.kt` | 仅该卡夹具、反例及断言 |
| W045 | 现有 | `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt` | 卡内行为与调用点 |
| W045 | 现有 | `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexRuntimeService.kt` | 卡内行为与调用点 |
| W045 | 拟增 | `apps/codex-runtime/src/test/java/com/kiyori/codexruntime/ProcessSupervisorTest.kt` | 仅该卡夹具、反例及断言 |
| W045 | 现有 | `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt` | 卡内行为与调用点 |
| W045 | 现有 | `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityService.kt` | 卡内行为与调用点 |
| W046 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt` | 卡内行为与调用点 |
| W046 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicSourceProtocolTest.kt` | 仅该卡夹具、反例及断言 |
| W047 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt` | 卡内行为与调用点 |
| W047 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderHost.kt` | 卡内行为与调用点 |
| W047 | 现有 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModelTest.kt` | 仅该卡夹具、反例及断言 |
| W047 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt` | 卡内行为与调用点 |
| W047 | 现有 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextBackConfirmationTest.kt` | 仅该卡夹具、反例及断言 |
| W048 | 现有 | `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt` | 卡内行为与调用点 |
| W048 | 现有 | `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt` | 卡内行为与调用点 |
| W048 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt` | 卡内行为与调用点 |
| W048 | 拟增 | `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeOpenGuard.kt` | 卡内行为与调用点 |
| W048 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/engines/RuntimeOpenGuardTest.kt` | 仅该卡夹具、反例及断言 |
| W048 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/engines/antigravity/AntigravityChannelHandoffTest.kt` | 仅该卡夹具、反例及断言 |
| W049 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt` | 卡内行为与调用点 |
| W049 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt` | 卡内行为与调用点 |
| W049 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudDelegate.kt` | 卡内行为与调用点 |
| W049 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/receiver/MediaButtonReceiver.kt` | 卡内行为与调用点 |
| W049 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/service/AudioPlayFocusPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W050 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt` | 卡内行为与调用点 |
| W050 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt` | 卡内行为与调用点 |
| W050 | 现有 | `apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt` | 卡内行为与调用点 |
| W050 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/QueuedTtsPlaybackTest.kt` | 仅该卡夹具、反例及断言 |
| W051 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt` | 卡内行为与调用点 |
| W051 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt` | 卡内行为与调用点 |
| W051 | 拟增 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordingShutdown.kt` | 卡内行为与调用点 |
| W051 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/speech/RecordingShutdownTest.kt` | 仅该卡夹具、反例及断言 |
| W051 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt` | 仅兼容实现内部，冻结接口 |
| W051 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt` | 仅兼容实现内部，冻结接口 |
| W051 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt` | 仅兼容实现内部，冻结接口 |
| W051 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/ForegroundAdmissionContractTest.kt` | 仅该卡夹具、反例及断言 |
| W052 | 现有 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | 卡内行为与调用点 |
| W052 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | 卡内行为与调用点 |
| W052 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | 卡内行为与调用点 |
| W052 | 拟增 | `ci/test/test_compose_flow_lifecycle.py` | 仅该卡夹具、反例及断言 |
| W052 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/AuditPresentationLeaseTest.kt` | 仅该卡夹具、反例及断言 |
| W053 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt` | 卡内行为与调用点 |
| W053 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt` | 卡内行为与调用点 |
| W053 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt` | 卡内行为与调用点 |
| W053 | 现有 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt` | 仅该卡夹具、反例及断言 |
| W053 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentPrintCancellationTest.kt` | 仅该卡夹具、反例及断言 |
| W054 | 现有 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt` | 卡内行为与调用点 |
| W054 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/common/composedsl/WebDecisionDispatchTest.kt` | 仅该卡夹具、反例及断言 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/dict/rule/DictRuleScreen.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/highlightTagRule/HighlightTagRuleScreen.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/rule/TxtRuleScreen.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/manage/RssSourceScreen.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleScreen.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoicePoolScreen.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectScreen.kt` | 卡内行为与调用点 |
| W055 | 拟增 | `libraries/reader/app/src/main/java/io/legado/app/utils/ReaderImportText.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/config/SettingsWriter.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/OtherConfigViewModel.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/OtherConfigRouteScreen.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/utils/RegexExtensions.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/App.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/embedded/LegadoReaderRuntime.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/AndroidManifest.xml` | 限定资源、身份或规则核验 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/base/BaseComposeActivity.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/base/BaseActivity.kt` | 卡内行为与调用点 |
| W055 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/config/ReaderWriteBarrierTest.kt` | 仅该卡夹具、反例及断言 |
| W056 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt` | 卡内行为与调用点 |
| W056 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/components/attachments/AttachmentPreviewDispatchTest.kt` | 仅该卡夹具、反例及断言 |
| W056 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/ImageBitmapLimiter.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/sections/ThemeSettingsCoreSections.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt` | 仅兼容实现内部，冻结接口 |
| W057 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt` | 卡内行为与调用点 |
| W057 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/utils/QRCodeUtils.kt` | 卡内行为与调用点 |
| W057 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/utils/ConvertExtensions.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderPlan.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderEngine.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/test/java/com/kiyori/data/imageprocessing/ImageRenderEnginePixelTest.kt` | 仅该卡夹具、反例及断言 |
| W057 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/util/ImageDecodeBudgetTest.kt` | 仅该卡夹具、反例及断言 |
| W058 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt` | 卡内行为与调用点 |
| W058 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAvatarCache.kt` | 卡内行为与调用点 |
| W058 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt` | 卡内行为与调用点 |
| W058 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastRenderOptions.kt` | 卡内行为与调用点 |
| W058 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/cast/ReaderBitmapOwnershipTest.kt` | 仅该卡夹具、反例及断言 |
| W059 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt` | 卡内行为与调用点 |
| W059 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt` | 卡内行为与调用点 |
| W059 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/javascript/JsBitmapLeaseTest.kt` | 仅该卡夹具、反例及断言 |
| W060 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt` | 卡内行为与调用点 |
| W060 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt` | 卡内行为与调用点 |
| W060 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserViewOwnershipTest.kt` | 仅该卡夹具、反例及断言 |
| W060 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt` | 卡内行为与调用点 |
| W060 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt` | 仅兼容实现内部，冻结接口 |
| W060 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/webview/WorkspacePreviewLifetimeTest.kt` | 仅该卡夹具、反例及断言 |
| W061 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt` | 卡内行为与调用点 |
| W061 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/performance/monitor/PerformanceMonitorLifecycleTest.kt` | 仅该卡夹具、反例及断言 |
| W061 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt` | 卡内行为与调用点 |
| W062 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt` | 卡内行为与调用点 |
| W062 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt` | 卡内行为与调用点 |
| W062 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt` | 卡内行为与调用点 |
| W062 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt` | 仅该卡夹具、反例及断言 |
| W062 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/tools/agent/PhoneAutomationCoordinatorTest.kt` | 仅该卡夹具、反例及断言 |
| W063 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt` | 卡内行为与调用点 |
| W063 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt` | 卡内行为与调用点 |
| W063 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt` | 卡内行为与调用点 |
| W063 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimePlayback.kt` | 卡内行为与调用点 |
| W063 | 现有 | `apps/android/src/test/java/com/kiyori/feature/anime/AnimeRuleEngineTest.kt` | 仅该卡夹具、反例及断言 |
| W063 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/anime/AnimeChallengeResumeTest.kt` | 仅该卡夹具、反例及断言 |
| W064 | 现有 | `docs/doc-src/contracts/android_rust_runtime_boundary.md` | 权威说明或专项事实同步 |
| W064 | 现有 | `crates/kiyori_core/src/assistant/usage.rs` | Rust 桥 |
| W064 | 现有 | `tools/android/test/jni_runtime/com/kiyori/platform/ai/KiyoriResponsesCore.java` | 仅该卡夹具、反例及断言 |
| W064 | 现有 | `crates/kiyori_search_jni/src/lib.rs` | Rust 桥 |
| W064 | 现有 | `tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java` | 仅该卡夹具、反例及断言 |
| W064 | 现有 | `crates/kiyori_runtime_jni/src/lib.rs` | Rust 桥 |
| W064 | 现有 | `crates/kiyori_runtime_jni/src/anima.rs` | Rust 桥 |
| W064 | 现有 | `tools/android/test/jni_runtime/com/kiyori/platform/anima/AnimaTokenizerBridge.java` | 仅该卡夹具、反例及断言 |
| W064 | 现有 | `crates/kiyori_runtime_jni/src/committed.rs` | Rust 桥 |
| W065 | 拟增 | `libraries/native_support/include/kiyori/scoped_jni.hpp` | C++ 公共借用 |
| W065 | 拟增 | `libraries/native_support/test/scoped_jni_test.cpp` | 仅该卡夹具、反例及断言 |
| W065 | 拟增 | `libraries/native_support/test/CMakeLists.txt` | 仅该卡夹具、反例及断言 |
| W065 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/platform/CppBridgeContractTest.kt` | 仅该卡夹具、反例及断言 |
| W065 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/CppTerminalContractTest.kt` | 仅该卡夹具、反例及断言 |
| W066 | 现有 | `libraries/llama/src/main/cpp/llama_jni_stub.cpp` | 卡内行为与调用点 |
| W066 | 现有 | `libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt` | 卡内行为与调用点 |
| W066 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/LlamaProvider.kt` | 卡内行为与调用点 |
| W066 | 现有 | `libraries/mnn/src/main/cpp/mnnllmnative.cpp` | 卡内行为与调用点 |
| W067 | 现有 | `libraries/quickjs/src/main/cpp/quickjs_jni.cpp` | 卡内行为与调用点 |
| W067 | 现有 | `libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt` | 卡内行为与调用点 |
| W067 | 现有 | `libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/KiyoriQuickJsEngine.kt` | 卡内行为与调用点 |
| W068 | 现有 | `libraries/mnn/src/main/cpp/mnnnetnative.cpp` | 卡内行为与调用点 |
| W068 | 现有 | `libraries/mnn/src/main/cpp/mnnmodulennative.cpp` | 卡内行为与调用点 |
| W068 | 现有 | `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNNetInstance.kt` | 卡内行为与调用点 |
| W068 | 现有 | `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNModule.kt` | 卡内行为与调用点 |
| W068 | 现有 | `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNImageProcess.kt` | 卡内行为与调用点 |
| W069 | 现有 | `libraries/dragonbones/cpp/JniBridge.cpp` | 动画资源 |
| W069 | 现有 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt` | 卡内行为与调用点 |
| W069 | 现有 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesController.kt` | 卡内行为与调用点 |
| W069 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/control/DragonBonesAvatarController.kt` | 卡内行为与调用点 |
| W070 | 现有 | `tools/nightmare_mobile/ui_adaptation.py` | 生图 · A |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt` | 卡内行为与调用点 |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareLocales.kt` | 卡内行为与调用点 |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt` | 卡内行为与调用点 |
| W070 | 现有 | `tools/nightmare_mobile/integration.py` | 生图 · A |
| W070 | 现有 | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt` | 卡内行为与调用点 |
| W070 | 现有 | `docs/doc-src/architecture/nightmare_mobile.md` | 权威说明或专项事实同步 |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt` | 卡内行为与调用点 |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationDesign.kt` | 卡内行为与调用点 |
| W070 | 拟增 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/DiagnosticClaimTest.kt` | 仅该卡夹具、反例及断言 |
| W071 | 现有 | `ci/script/check_android_r8.py` | 守卫实现及策略输入 |
| W071 | 现有 | `ci/test/test_android_r8.py` | 仅该卡夹具、反例及断言 |
| W071 | 现有 | `libraries/quickjs/build.gradle.kts` | 仅注册、变体与处理器接线 |
| W071 | 拟增 | `libraries/quickjs/consumer-rules.pro` | 精确回调和反射规则 |
| W071 | 现有 | `libraries/llama/consumer-rules.pro` | 精确回调和反射规则 |
| W071 | 现有 | `libraries/mnn/consumer-rules.pro` | 精确回调和反射规则 |
| W071 | 现有 | `apps/android/proguard-rules.pro` | 精确回调和反射规则 |

#### S4 归属

| 工单 | 性质 | 产品根相对路径 | 限定用途 |
| --- | --- | --- | --- |
| W072 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt` | 卡内行为与调用点 |
| W072 | 现有 | `apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt` | 卡内行为与调用点 |
| W072 | 现有 | `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt` | 卡内行为与调用点 |
| W072 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt` | 卡内行为与调用点 |
| W072 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt` | 卡内行为与调用点 |
| W072 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt` | 卡内行为与调用点 |
| W072 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserHapticPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W072 | 拟增 | `apps/android/src/test/java/com/kiyori/integration/reading/ReaderFeedbackPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W073 | 现有 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppContext.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeComponents.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppScaffold.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/topbar/TopBarLiquidGlass.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppFloatingActionButton.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/ReaderSettingsPage.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainScreen.kt` | 卡内行为与调用点 |
| W073 | 现有 | `apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/base/BaseBottomSheetDialogFragment.kt` | 卡内行为与调用点 |
| W073 | 现有 | `apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt` | 卡内行为与调用点 |
| W073 | 现有 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt` | 卡内行为与调用点 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBar.kt` | 卡内行为与调用点 |
| W073 | 现有 | `docs/doc-src/contracts/legado_md3_reading.md` | 权威说明或专项事实同步 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt` | 卡内行为与调用点 |
| W073 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/ReaderLayerPlanTest.kt` | 仅该卡夹具、反例及断言 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoHeaderComponents.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/SmallPlainButton.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/PlayerProgressSlider.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/audio/AudioPlayScreen.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/video/VideoPlayerScreen.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/player/ReadAloudPlayerScreen.kt` | 卡内行为与调用点 |
| W074 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/widget/ReaderInteractionAccessibilityTest.kt` | 仅该卡夹具、反例及断言 |
| W074 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/main/bookshelf/ShelfProjectionTest.kt` | 仅该卡夹具、反例及断言 |
| W074 | 拟增 | `libraries/reader/app/src/main/res/values/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W074 | 拟增 | `libraries/reader/app/src/main/res/values-zh-rCN/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W074 | 拟增 | `libraries/reader/app/src/main/res/values-zh-rHK/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W074 | 拟增 | `libraries/reader/app/src/main/res/values-zh-rTW/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W075 | 现有 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt` | 卡内行为与调用点 |
| W075 | 现有 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt` | 卡内行为与调用点 |
| W075 | 现有 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt` | 卡内行为与调用点 |
| W075 | 现有 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt` | 卡内行为与调用点 |
| W075 | 现有 | `apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt` | 卡内行为与调用点 |
| W075 | 现有 | `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostAiChatActivity.kt` | 卡内行为与调用点 |
| W075 | 现有 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt` | 卡内行为与调用点 |
| W075 | 拟增 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WorkshopCopy.kt` | 卡内行为与调用点 |
| W075 | 拟增 | `libraries/webtoapp/src/main/res/values/kiyori_workshop_actions.xml` | 限定资源、身份或规则核验 |
| W075 | 拟增 | `libraries/webtoapp/src/main/res/values-zh/kiyori_workshop_actions.xml` | 限定资源、身份或规则核验 |
| W075 | 拟增 | `libraries/webtoapp/src/main/res/values-es/kiyori_workshop_actions.xml` | 限定资源、身份或规则核验 |
| W075 | 拟增 | `libraries/webtoapp/src/main/res/values-id/kiyori_workshop_actions.xml` | 限定资源、身份或规则核验 |
| W075 | 拟增 | `libraries/webtoapp/src/main/res/values-ko/kiyori_workshop_actions.xml` | 限定资源、身份或规则核验 |
| W075 | 拟增 | `libraries/webtoapp/src/main/res/values-ms/kiyori_workshop_actions.xml` | 限定资源、身份或规则核验 |
| W075 | 拟增 | `libraries/webtoapp/src/main/res/values-pt/kiyori_workshop_actions.xml` | 限定资源、身份或规则核验 |
| W075 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/WorkshopCopyTest.kt` | 仅该卡夹具、反例及断言 |
| W075 | 现有 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/PluginManagerScreen.kt` | 卡内行为与调用点 |
| W076 | 现有 | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt` | 仅该卡夹具、反例及断言 |
| W076 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt` | 卡内行为与调用点 |
| W077 | 现有 | `apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt` | 卡内行为与调用点 |
| W077 | 拟增 | `apps/android/src/test/java/com/kiyori/app/CrashTaskContractTest.kt` | 仅该卡夹具、反例及断言 |
| W077 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/recovery/RecoveryResultProjectionTest.kt` | 仅该卡夹具、反例及断言 |
| W078 | 现有 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt` | 卡内行为与调用点 |
| W078 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriSheetBackOwnershipTest.kt` | 仅该卡夹具、反例及断言 |
| W078 | 现有 | `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt` | 卡内行为与调用点 |
| W078 | 现有 | `apps/android/src/main/java/com/kiyori/feature/help/screens/HelpScreen.kt` | 卡内行为与调用点 |
| W078 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt` | 卡内行为与调用点 |
| W078 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt` | 卡内行为与调用点 |
| W078 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/LayoutAdjustmentSettingsScreen.kt` | 卡内行为与调用点 |
| W078 | 拟增 | `apps/android/src/test/java/com/kiyori/app/ai/components/RetainedRouteBackTest.kt` | 仅该卡夹具、反例及断言 |
| W078 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt` | 仅兼容实现内部，冻结接口 |
| W078 | 现有 | `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt` | 卡内行为与调用点 |
| W078 | 拟增 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriShellBackInput.kt` | 卡内行为与调用点 |
| W078 | 拟增 | `apps/android/src/test/java/com/kiyori/app/shell/KiyoriShellBackInputTest.kt` | 仅该卡夹具、反例及断言 |
| W078 | 现有 | `apps/android/src/main/java/com/kiyori/app/ai/navigation/AppNavigationModels.kt` | 卡内行为与调用点 |
| W078 | 拟增 | `apps/android/src/test/java/com/kiyori/app/ai/navigation/RouteRestoreContractTest.kt` | 仅该卡夹具、反例及断言 |
| W079 | 现有 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt` | 卡内行为与调用点 |
| W079 | 现有 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt` | 卡内行为与调用点 |
| W079 | 现有 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawer.kt` | 卡内行为与调用点 |
| W079 | 现有 | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriBottomBarLayoutTest.kt` | 仅该卡夹具、反例及断言 |
| W079 | 现有 | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawerPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W079 | 现有 | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt` | 卡内行为与调用点 |
| W079 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/screens/AiChatImePolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W079 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/screens/ChatWindowInsetsContractTest.kt` | 仅该卡夹具、反例及断言 |
| W079 | 现有 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt` | 卡内行为与调用点 |
| W079 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt` | 卡内行为与调用点 |
| W079 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A3Test.kt` | 仅该卡夹具、反例及断言 |
| W079 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A4Test.kt` | 仅该卡夹具、反例及断言 |
| W080 | 现有 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt` | 卡内行为与调用点 |
| W080 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A6Test.kt` | 仅该卡夹具、反例及断言 |
| W081 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` | 卡内行为与调用点 |
| W081 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A1Test.kt` | 仅该卡夹具、反例及断言 |
| W082 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt` | 卡内行为与调用点 |
| W082 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt` | 卡内行为与调用点 |
| W082 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt` | 卡内行为与调用点 |
| W082 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QbContrastTest.kt` | 仅该卡夹具、反例及断言 |
| W082 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A2Test.kt` | 仅该卡夹具、反例及断言 |
| W082 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/ui/OutlineProjectionTest.kt` | 仅该卡夹具、反例及断言 |
| W083 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt` | 卡内行为与调用点 |
| W083 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt` | 卡内行为与调用点 |
| W083 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A7Test.kt` | 仅该卡夹具、反例及断言 |
| W083 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/TimelineSnapProjectionTest.kt` | 仅该卡夹具、反例及断言 |
| W084 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt` | 卡内行为与调用点 |
| W084 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | 卡内行为与调用点 |
| W084 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/InteractionAccessibilityTest.kt` | 仅该卡夹具、反例及断言 |
| W084 | 拟增 | `ci/script/check_compose_accessibility.py` | 守卫实现及策略输入 |
| W084 | 拟增 | `ci/test/test_compose_accessibility.py` | 仅该卡夹具、反例及断言 |
| W084 | 拟增 | `apps/android/src/main/res/values/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W084 | 拟增 | `apps/android/src/main/res/values-en/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W084 | 拟增 | `apps/android/src/main/res/values-es/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W084 | 拟增 | `apps/android/src/main/res/values-id/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W084 | 拟增 | `apps/android/src/main/res/values-ko/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W084 | 拟增 | `apps/android/src/main/res/values-ms/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W084 | 拟增 | `apps/android/src/main/res/values-pt-rBR/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W084 | 拟增 | `apps/android/src/main/res/values-pt/strings_accessibility.xml` | 限定资源、身份或规则核验 |
| W085 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt` | 卡内行为与调用点 |
| W085 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt` | 卡内行为与调用点 |
| W085 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt` | 卡内行为与调用点 |
| W085 | 拟增 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/ChatBubbleMaterial.kt` | 卡内行为与调用点 |
| W085 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/components/style/ChatBubbleMaterialTest.kt` | 仅该卡夹具、反例及断言 |
| W085 | 现有 | `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt` | 卡内行为与调用点 |
| W085 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/common/markdown/MarkdownLayoutInputTest.kt` | 仅该卡夹具、反例及断言 |
| W086 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt` | 卡内行为与调用点 |
| W086 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/settings/ThemePickerRequestTest.kt` | 仅该卡夹具、反例及断言 |
| W087 | 现有 | `apps/android/src/main/res/values/strings_onboarding_redesign.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-en/strings_onboarding_redesign.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-es/strings_onboarding_redesign.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-id/strings_onboarding_redesign.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-ko/strings_onboarding_redesign.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-ms/strings_onboarding_redesign.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-pt-rBR/strings_onboarding_redesign.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/OnboardingLocaleContractTest.kt` | 仅该卡夹具、反例及断言 |
| W087 | 拟增 | `apps/android/src/main/res/values-es/strings_locale_parity.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-id/strings_locale_parity.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-ko/strings_locale_parity.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-ms/strings_locale_parity.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-pt-rBR/strings_locale_parity.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/test/java/com/kiyori/app/LocaleCoverageTest.kt` | 仅该卡夹具、反例及断言 |
| W087 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt` | 卡内行为与调用点 |
| W087 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioInspectorPanels.kt` | 卡内行为与调用点 |
| W087 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorToolPanels.kt` | 卡内行为与调用点 |
| W087 | 拟增 | `apps/android/src/main/res/values/strings_toolbox_editor_actions.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-en/strings_toolbox_editor_actions.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-es/strings_toolbox_editor_actions.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-id/strings_toolbox_editor_actions.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-ko/strings_toolbox_editor_actions.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-ms/strings_toolbox_editor_actions.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `apps/android/src/main/res/values-pt-rBR/strings_toolbox_editor_actions.xml` | 限定资源、身份或规则核验 |
| W087 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt` | 卡内行为与调用点 |
| W087 | 拟增 | `libraries/reader/app/src/main/res/values/kiyori_book_export.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `libraries/reader/app/src/main/res/values-zh/kiyori_book_export.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `libraries/reader/app/src/main/res/values-es/kiyori_book_export.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `libraries/reader/app/src/main/res/values-id/kiyori_book_export.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `libraries/reader/app/src/main/res/values-ko/kiyori_book_export.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `libraries/reader/app/src/main/res/values-ms/kiyori_book_export.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `libraries/reader/app/src/main/res/values-pt/kiyori_book_export.xml` | 限定资源、身份或规则核验 |
| W087 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/export/BookExportCopyTest.kt` | 仅该卡夹具、反例及断言 |
| W087 | 现有 | `tools/localization/check_strings.py` | 本地化 |
| W087 | 现有 | `tools/localization/count_ui_strings.py` | 本地化 |
| W087 | 拟增 | `tools/localization/test_locale_contract.py` | 仅该卡夹具、反例及断言 |
| W087 | 拟增 | `tools/localization/locale_exceptions.json` | 本地化 |

#### S5 归属

| 工单 | 性质 | 产品根相对路径 | 限定用途 |
| --- | --- | --- | --- |
| W088 | 拟增 | `apps/android/src/main/java/com/kiyori/capability/engines/RuntimeInputs.kt` | 卡内行为与调用点 |
| W088 | 拟增 | `apps/android/src/main/java/com/kiyori/capability/engines/FrozenInferenceInput.kt` | 卡内行为与调用点 |
| W088 | 拟增 | `apps/android/src/main/java/com/kiyori/capability/engines/QuotaProjection.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AccountInferenceProfile.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/capability/engines/RuntimeArchitecture.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/CodexQuotaRepository.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexQuotaReducer.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/platform/engines/EncryptedQuotaStore.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/ManagedCodexLogin.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/AntigravityAccountOwner.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt` | 卡内行为与调用点 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/ui/engines/AntigravitySettings.kt` | 卡内行为与调用点 |
| W088 | 现有 | `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/antigravity/AntigravityQuota.kt` | 卡内行为与调用点 |
| W088 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/engines/codex/EngineSettlementTest.kt` | 仅该卡夹具、反例及断言 |
| W089 | 拟增 | `apps/android/src/main/java/com/kiyori/integration/ai/settings/MemorySettingsSlots.kt` | 卡内行为与调用点 |
| W089 | 拟增 | `apps/android/src/main/java/com/kiyori/ui/components/MemoryLabels.kt` | 卡内行为与调用点 |
| W089 | 拟增 | `apps/android/src/main/java/com/kiyori/integration/ai/settings/EnvironmentEdits.kt` | 卡内行为与调用点 |
| W089 | 拟增 | `apps/android/src/main/java/com/kiyori/ui/components/settings/environment/EnvironmentGroups.kt` | 卡内行为与调用点 |
| W089 | 拟增 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionManagementProjection.kt` | 卡内行为与调用点 |
| W089 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/EnvironmentEditorCoordinator.kt` | 卡内行为与调用点 |
| W089 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageEnvironmentVariablesPolicy.kt` | 卡内行为与调用点 |
| W089 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankModels.kt` | 卡内行为与调用点 |
| W089 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankParsers.kt` | 卡内行为与调用点 |
| W089 | 现有 | `ci/script/check_architecture_boundaries.py` | 守卫实现及策略输入 |
| W089 | 现有 | `ci/test/test_architecture_boundaries.py` | 仅该卡夹具、反例及断言 |
| W089 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/extensions/screens/EnvironmentCommitProjectionTest.kt` | 仅该卡夹具、反例及断言 |
| W090 | 拟增 | `tools/android/summarize_unit_test_timings.py` | 按任务与套件身份提取配对时长 |
| W090 | 拟增 | `ci/test/test_summarize_unit_test_timings.py` | 按任务和套件核时长反例 |
| W090 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/support/ReaderMainDispatcherRule.kt` | 仅该卡夹具、反例及断言 |
| W090 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/support/ReaderPoolOrderTest.kt` | 仅该卡夹具、反例及断言 |
| W090 | 拟增 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/CollectReaderTestPatternsTask.kt` | 阅读测试延迟分类任务，保留现有任务及 XML 身份 |
| W090 | 拟增 | `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/CollectReaderTestPatternsTaskTest.kt` | 仅该卡夹具、反例及断言 |
| W090 | 拟增 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifyPlayerNativeInputsTask.kt` | 卡内行为与调用点 |
| W090 | 拟增 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifyDebugPlayerRuntimePackagingTask.kt` | 卡内行为与调用点 |
| W090 | 拟增 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/VerifyDebugScriptProxyRuntimePackagingTask.kt` | 卡内行为与调用点 |
| W090 | 拟增 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/InvalidateStaleDebugSidecarsTask.kt` | 卡内行为与调用点 |
| W090 | 拟增 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SanitizeDependencyJarTask.kt` | 卡内行为与调用点 |
| W090 | 拟增 | `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/PlayerPackagingTest.kt` | 仅该卡夹具、反例及断言 |
| W090 | 拟增 | `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/SanitizeDependencyJarTaskTest.kt` | 仅该卡夹具、反例及断言 |
| W090 | 拟增 | `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/DebugSidecarsTest.kt` | 仅该卡夹具、反例及断言 |
| W090 | 现有 | `gradle/libs.versions.toml` | 构建实验 |
| W090 | 现有 | `build.gradle.kts` | 仅注册、变体与处理器接线 |
| W091 | 拟增 | `tools/android/check_asset_inventory.py` | 离线终包 · E |
| W091 | 拟增 | `ci/test/test_asset_inventory.py` | 仅该卡夹具、反例及断言 |
| W091 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/BundledEmojiAssetContractTest.kt` | 仅该卡夹具、反例及断言 |
| W091 | 拟增 | `ci/script/check_resource_retention.py` | 守卫实现及策略输入 |
| W091 | 拟增 | `ci/test/test_resource_retention.py` | 仅该卡夹具、反例及断言 |
| W091 | 拟增 | `ci/script/check_asset_removal.py` | 守卫实现及策略输入 |
| W091 | 拟增 | `ci/test/test_asset_removal.py` | 仅该卡夹具、反例及断言 |

<a id="limits"></a>

## 6. 兼容性、风险与红线核对表

| 条款 | 全卡白名单与不可跨越的边界 | 停止与回滚 |
| --- | --- | --- |
| R48-01 | 自有 APK 0.1.0 / 1、自有库 0.1.0，应用 ID com.kiyori 与既有变体后缀、辅助身份、独立壳 com.webtoapp 保持。Kotlin/Compose 与现有 Rust/JNI 分工，不恢复 Flutter 或批量迁移业务 | 撤身份或打包改动，以提交与摘要识别候选 |
| R48-02 | Shell 持导航和来源，只有当前前台层接收返回和权限交接。UI、AI、适配器只投影。PlayerSession 持播放和租约，Browser Runtime、下载、AnimeRepository、WeatherRepository、PerformanceMonitor 各自唯一 | 迟到代只能归还自己资源，重复发布即撤消费者 |
| R48-03 | 未决结果禁止视作未发，禁止盲重放、换端点、换模型、回退直连、假成功或补造审计。已知 Responses ID 只续同一 response，合法显式直连保留。取消清理后传播，错误只留最小字段 | 冻结副作用，保留原始账本和拒绝结果 |
| R48-04 | reader 不依赖 app。Nightmare 保留 com.abrah.nightmare、原 MainActivity、HarnessViewModel、执行器、存储与 Foxlet。webtoapp:shell 独立。libraries/terminal 仅父仓固定引用 | 停止越界接线，子模块另审。生成差异按来源整批撤 |
| R48-05 | 冻结 com.ai.assistance.operit、com.ai.assistance.operit.terminal、apps/android/src/compatibility/ 的历史身份、Java/AIDL/JNI、Parcelable 顺序、native 协议、旧路由、ToolPkg/MCP、.operit/config.json 与 BuildConfig.OPERIT_MARKET_COMPAT_VERSION 既值 1.12.2+2 | 仅允许表内实现维护。签名、回调、旧记录或注册面改变即撤两端，不混装 |
| R48-06 | AppDatabase 原 kapt 先导出 schema 37。ObjectBox 5.4.2、apps/android/objectbox-models/default.json 及 default.json.bak 的 ID 与 UID 原样保留。题库双库同次恢复，保留 FTS5/FTS4、暂停、保密与草稿。记忆、会话、项目、工具权限仍归各原仓库 | 阻止新开，排空写者，保留日记和未决副本。禁清库、强降级和跨代拼接 |
| R48-07 | Office、Ubuntu、FFmpeg、ONNX、Mihomo、许可及离线输入完整保留。禁止删 apps/android/libs/office-runtime-arm64、本机 AAR、local.properties、.venv、模型、依赖和 work/ 恢复证据。共享回收手动进行，不扫 Download/Operit | 不强制联网。链接或租约不明、绝对路径越界、来源未核即停清理 |
| R48-08 | 冻结根 README.md、README.en.md、docs/TODO/history/、许可证、协议夹具和署名。另案需先记目标读者、变更理由、权威来源、排版验证和双语核对，事后核宽窄与两语。正式源生成目录 | 撤本批增量，保留历史事实与未验收状态 |
| R48-09 | 技术流程只读，persist-credentials 为 false。可信基准核策略、路径、URL、精确对象与事件，候选只供事实。外来 PR 不获受信令牌、签名或制品权限，不借受信事件执行未核候选。真实 issue 写、设备、远端、发布各自授权 | 缺证、旧证和跳过均不能成功，撤门禁则停对应发布 |
| R48-10 | A/D 九项归 A。B 的 49 项撤旧删除许可，129 项保留。C/45 同源，E 不结转空隙。26-E 的两张表情不分配写权。按完整路径与生成来源单写 | 撤回按真实提交依赖逆序，不覆盖用户改动或改历史结论 |

文件窗口复用 FileManagerSessionStore，最后租约才释放。DocumentWorkspace 不另开打印引擎。QuestionBankWorkspace 不由工具越权写进度。MediaStudioWorkspace 保持 schema v2、原子备份和唯一导出事务。图片编辑不接管生成作品。配套凭据各归自身，过期 controlEpoch 不得操作。SubagentRepository 仍持谱系，ConversationWorkspaceRepository 持项目绑定与计划，删除项目记录不得扩展为删除磁盘目录。

### 强制替换原写集

**下列 24 处只列来源证据，撤销 09-E、20-F、21-E、T25-A、26-D 原直接写集。** 不分配任何 upstream 原件、`libraries/webtoapp/upstream.json` 或 `libraries/webtoapp/source-patches.json` 的写权，既有补丁登记也不授权本轮改写。W028 先按下列顺序评审许可，实施按所标阶段。只可在明确属于合同的嵌入适配中使用 adapt_source 和 replace_once，锁摘要、精确相对路径、唯一锚点、变换后消费面与独立壳逐项核验。架构、上游业务逻辑或协议超界就只交负例并暂停。只有另获正式受审补丁与新清单后才能继续。禁止用适配器任意重写来规避审批。

| 被替换单 | 分支和阶段 | 来源路径，全部只读 |
| --- | --- | --- |
| 09-E | S4 窗口回执与计时，Gecko 归属不明不切换 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PageKeyEvents.kt` |
| 09-E | S4 窗口回执与计时，Gecko 归属不明不切换 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt` |
| 09-E | S4 窗口回执与计时，Gecko 归属不明不切换 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivityInit.kt` |
| 09-E | S4 窗口回执与计时，Gecko 归属不明不切换 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivity.kt` |
| 09-E | S4 窗口回执与计时，Gecko 归属不明不切换 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewNavigation.kt` |
| 09-E | S4 窗口回执与计时，Gecko 归属不明不切换 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/engine/ScriptPopupHost.kt` |
| 20-F | S3 服务提升、预算与锁，既有四处登记重新审 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/AgentViewModel.kt` |
| 20-F | S3 服务提升、预算与锁，既有四处登记重新审 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt` |
| 20-F | S3 服务提升、预算与锁，既有四处登记重新审 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt` |
| 20-F | S3 服务提升、预算与锁，既有四处登记重新审 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt` |
| 20-F | S3 服务提升、预算与锁，既有四处登记重新审 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/background/BackgroundRunService.kt` |
| 20-F | S3 服务提升、预算与锁，既有四处登记重新审 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt` |
| 20-F | S3 服务提升、预算与锁，既有四处登记重新审 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt` |
| 21-E | S2 分类事务三层整体审，缺合法入口不切换 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/dao/WebAppDao.kt` |
| 21-E | S2 分类事务三层整体审，缺合法入口不切换 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt` |
| 21-E | S2 分类事务三层整体审，缺合法入口不切换 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt` |
| T25-A | S3 七个响应关闭点，覆盖提前返回 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt` |
| T25-A | S3 七个响应关闭点，覆盖提前返回 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/UrlMetadataFetcher.kt` |
| T25-A | S3 七个响应关闭点，覆盖提前返回 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/OnlineMusicApi.kt` |
| T25-A | S3 七个响应关闭点，覆盖提前返回 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/bgm/OnlineMusicDownloader.kt` |
| T25-A | S3 七个响应关闭点，覆盖提前返回 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ExtensionFileManager.kt` |
| 26-D | S2 共享包与示例离线完整性，旧登记不外推 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt` |
| 26-D | S2 共享包与示例离线完整性，旧登记不外推 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt` |
| 26-D | S2 共享包与示例离线完整性，旧登记不外推 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt` |

**A 与 D 的签收拆分。** R02-02、R02-04、R02-05、R02-06 由 A/RA3 的 W074 处理。W01-03 由 A/WA4 的 W075 处理。W02-01、W02-02、W03-01、W05-01 由 A/WA5 的 W075 处理。D 只交单击、换行、语义和窄屏验收，不写这九项。G01-01 在 A 只预检，D 的 W076 先核已有修正。旧 UI 号与三位 G、W 键分开。

**特别限用。** 历史 587,469,119 字节与后续 547,202,106 字节 Debug 是不同样本，旧 27,500,562 空隙不能当净收益。阅读 148 套到 42 套按 `docs/TODO/android_focus/index.md:8–13` 旧记录复核，任务耗时不能当套件排名。Nightly 与 Release 分样本，签名、ABI、资源、ZIP 对齐和 ELF LOAD 分列。W015 对旧 Lint XML 的 57 条静态引用按实例核构造、解绑和生命周期。六条 SetJavaScriptEnabled 与两条 ExportedReceiver 各核实际用途、调用方和拒绝样本，失效路径只追账，未获写权的实现只给复核结论。W089 也只在已列文件内拆分，旧 B 批量导入和锁摘要不在写集内。

<a id="commands"></a>

## 7. 防退化制度与自动化守卫设计

### 建设顺序与结果判定

- W001 在 M0 后接 44-G 的 verify(plan, observations, base_policy)。W014 的 44-F 以基准及候选路径、删除和重命名推导必需集，44-H 只采事实，JVM 规则判定不依赖宿主。W003 比真实消费者集合。W015 用 (模块、规则、相对路径、消息、坐标) 及重复次数复核基线。W089 对包边和装配角色做正反样本，禁止用修改后的摘要给自己放行。
- 49 的三份新增测试归同一 44-G 持有人。test_evidence_matrix 校验原 F/V、候选和任务集合不漏项。test_evidence_identity 区分 SHA、变体、模块、样本、签名与设备。test_evidence_replay 复用旧结果、空集合、跳过、缺报告或错摘要必须失败。按命令、输入、前置、判据与证据层全相同才共享执行记录，原 V 分别结算。守卫本身失效就暂停对应交付。
- 文件冲突守卫读取第 5 章三种表头。校验 G 主列集合、原 F 关联和等级与 46 一致，旧图按批号和 ID 单独比较。使用仓库根解析路径，拒绝上跳、绝对路径、大小写近名、链接越界、共享实物冲突和未登记生成差异。每行路径只允许一个 W。边集为显式前置加阶段入口，跨阶段续交用单独的提交节点。按入度为零逐个移除，余节点即拒绝。反例为重锁、缺 G、漏 P1 别名、生成源更换、两节点互等。
- 以下均为获准主开发机的 PowerShell 命令。以产品根为当前目录，按 toolchains.json、签名与固定输入准备 .venv、JDK、SDK、NDK、Node、Rust 及模块输入。运行前按当前任务读取正式准备索引与五项清单。每轮保存实际起点 $baseSha，候选提交存在时再设 $candidateSha，按两条流程分别取 $runId。$trustedCertificate 来自可信签名策略，$freshReport 为核实不存在的本轮输出路径。不得将这些变量替换成候选自行宣称的摘要。未授权现场、未安装依赖、未实现夹具、未生成提交或未收齐报告均继续标待验。
- 先打印建议，再执行独立命令。每行命令分别运行并检查退出码，Gradle 串行，遇超时先等原任务，不能覆盖输出。表中位置路径只演示一条具体输入，整卡另用 `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py --base $baseSha` 取工作树差异，不可与位置路径同传。仅打印的内容必须人工核对，不直接求值。当前只识别三个 Android 模块，未知路径、无目标和建议缺失均按下表及原 V 独立补测。

### 命令字典

同一代码的多行按顺序执行，表内每条是独立命令。新增测试和专用入口以对应卡先落地为前置。带设备的验证只在授权隔离环境以合成数据进行，原 V 的故障、样本、复现与判据仍然必需。

| 代码 | 执行条件和目标 | 实际命令 |
| --- | --- | --- |
| A | 宿主 JVM。断言实际 XML 套件、失败与跳过 | `.\gradlew.bat :app:testDebugUnitTest --no-daemon --console=plain` |
| B | buildSrc 行为与任务契约 | `.\gradlew.bat :buildSrc:test --no-daemon --console=plain` |
| C | 项目 .venv 与原 CI 自测。拟增测试要核实际发现 | `.\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p "test_*.py"` |
| D | W019 先核本轮实际起点。仅需再生时先在隔离树运行 --write-catalogs，拒绝表外差异 | `.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --base $baseSha` |
| E | W005 后才可跑新增清单用例。在隔离测试目录核正常与测试白名单 | `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/example_packages -p test_audit_packages.py` |
| E | 接上一步，核同一候选 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_toolpkg_sync ci.test.test_pr_check` |
| F | W065 主机夹具先落地。JNI 调用组还要 I 和 V41 指定设备案例 | `cmake -S libraries/native_support/test -B build/tooling/kiyori-jni-test` |
| F | 接上一步，核同一候选 | `cmake --build build/tooling/kiyori-jni-test --config Debug` |
| F | 接上一步，核同一候选 | `ctest --test-dir build/tooling/kiyori-jni-test -C Debug --output-on-failure --no-tests=error` |
| G | 本地化夹具就绪后执行，提交比较须已有获准的候选 SHA | `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/localization -p test_locale_contract.py` |
| G | 接上一步，核同一候选 | `.\.venv\Scripts\python.exe -B ci/script/check_localizations.py --base $baseSha --candidate $candidateSha` |
| H | 已备网页依赖。构建前隔离临时输出，不同步正式资产 | `npm --prefix apps/web-chat run typecheck` |
| H | 接上一步，核同一候选 | `npm --prefix apps/web-chat run build` |
| I | 授权测试设备和合成数据。连接测试独立核首读、回滚、主机与原生回调 | `.\gradlew.bat :app:connectedDebugAndroidTest --no-daemon --console=plain` |
| J | 阅读升级设备及兼容旧样本，仅在独立副本执行 | `.\gradlew.bat :reader:connectedDebugAndroidTest --no-daemon --console=plain` |
| K | 原 kapt 试验前冻结输出，后续对照另建候选 | `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin --no-daemon --console=plain` |
| L | 基本 Lint 与归一检查，基线变更另走 V37 的隔离输出 | `.\.venv\Scripts\python.exe -B ci/script/normalize_lint_baseline.py --check` |
| L | 接上一步，核同一候选 | `.\gradlew.bat :app:lintDebug --no-daemon --console=plain` |
| N | 仅已锁离线依赖和 mock，另按 V42 与 V44 逐项对发现集 | `node --test tools/compose_dsl/toolpkg_api_runtime.test.mjs tools/example_packages/qweather.test.mjs ci/test/music_source_bridge.test.cjs` |
| N | 接上一步，核同一候选 | `npm run test:toolpkg:types` |
| O | V25-07 拟建路径是复数 tests，不能依赖 C 收集 | `.\.venv\Scripts\python.exe -B -m unittest discover -s ci/tests -p test_okhttp_ownership.py` |
| P | 配套模块分别检查，真机另需同签名身份 | `.\gradlew.bat :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest --no-daemon --console=plain` |
| P | 接上一步，核同一候选 | `.\gradlew.bat :codex-runtime:assembleDebug :antigravity-runtime:assembleDebug --no-daemon --console=plain` |
| Q | 获准 Nightly 与对应证书、apkanalyzer。映射与 APK 同一次生成 | `.\gradlew.bat :app:assembleNightly "-Pkiyori.nightly.r8=true" --no-daemon --console=plain` |
| Q | 接上一步，核同一候选 | `.\.venv\Scripts\python.exe -B ci/script/check_android_r8.py --apk build/android/app/outputs/apk/nightly/app-nightly-r8.apk --mapping build/android/app/outputs/mapping/nightly/mapping.txt --apkanalyzer (Get-Command apkanalyzer.bat).Source` |
| R | 阅读 JVM 和原隔离任务，比较实际报告身份 | `.\gradlew.bat :reader:testDebugUnitTest --no-daemon --console=plain` |
| S | W003 新夹具建立后另行发现工具单测 | `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/android/test -p test_audit_selection_coverage.py` |
| T | 网页回合脚本落地后，逐个离线正反例 | `node apps/web-chat/scripts/check-turn.mjs --case interruption` |
| T | 接上一步，核同一候选 | `node apps/web-chat/scripts/check-turn.mjs --case ownership` |
| T | 接上一步，核同一候选 | `node apps/web-chat/scripts/check-turn.mjs --case upload` |
| U | V16-04 改用顶层模块可发现的起始目录 | `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/webtoapp -p test_integration.py` |
| V | 44-H 拟建后按正式 JDK 验纯 JVM 决议与事实采集 | `java ci/contract/GuardSuite.java --self-test` |
| V | 接上一步，核同一候选 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_contract_facts ci.test.test_gate_results` |
| W | 受信工坊输入已核，生成目录串行物化，独立壳另验 | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest --no-daemon --console=plain` |
| W | 接上一步，核同一候选 | `.\gradlew.bat :webtoapp:shell:assembleDebug --no-daemon --console=plain` |
| X | 按既有工具链激活主机测试，DLL 与 Java 用同一候选 | `. .\tools\android\activate.ps1 -HostTests` |
| X | 接上一步，核同一候选 | `cargo test --locked --workspace --features kiyori_core/anima-tokenizer` |
| X | 接上一步，核同一候选 | `cargo +1.100.0 build --locked -p kiyori_search_jni -p kiyori_runtime_jni` |
| X | 接上一步，核同一候选 | `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java target/debug/kiyori_search_jni.dll` |
| X | 接上一步，核同一候选 | `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/ai/KiyoriResponsesCore.java target/debug/kiyori_runtime_jni.dll` |
| X | 接上一步，核同一候选 | `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/memory/KiyoriMemoryCore.java target/debug/kiyori_runtime_jni.dll` |
| X | 接上一步，核同一候选 | `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/anima/AnimaTokenizerBridge.java target/debug/kiyori_runtime_jni.dll` |
| Y | 生图自有适配。需固定输入，原执行器不混改 | `.\gradlew.bat :nightmare:testDebugUnitTest :nightmare:lintDebug --no-daemon --console=plain` |
| Z | 基准与候选同一规则对照，正式 main 条件另验 | `.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --repository . --phase m03 --json` |
| Z | 接上一步，核同一候选 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_architecture_boundaries` |
| 扩展 | W016 正式源编译和测试，只在隔离候选核对生成差异 | `node node_modules/typescript/bin/tsc -p extensions/qqbot/tsconfig.json` |
| 扩展 | 接上一步，核同一候选 | `node node_modules/typescript/bin/tsc -p extensions/remote_kiyori/tsconfig.json` |
| 扩展 | 接上一步，核同一候选 | `npm run build:examples:github` |
| 扩展 | 接上一步，核同一候选 | `node --test tools/example_packages/http_bridge.test.mjs tools/example_packages/write_request_policy.test.mjs tools/example_packages/remote_kiyori.test.mjs tools/example_packages/qqbot_send_contract.test.mjs` |
| 冷树 | 按完整受信准备后的原工作树核查，各取一条同 SHA 的获准远端记录 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution` |
| 冷树 | 接上一步，核同一候选 | `.\.venv\Scripts\python.exe -B ci/script/check_formal_readiness.py --repository .` |
| 冷树 | 接上一步，核同一候选 | `gh run view $runId --json event,headSha,conclusion,jobs` |
| 终包 | 获准开发收尾，最后串行 Debug。只取实际产物和新报告 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` |
| 终包 | 接上一步，核同一候选 | `Get-FileHash -Algorithm SHA256 build/android/app/outputs/apk/debug/app-debug.apk` |
| 终包 | 接上一步，核同一候选 | `.\.venv\Scripts\python.exe -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 $trustedCertificate --report $freshReport` |

**首轮执行边界。** W001 的冷树专测在模拟工作树及获准隔离环境先执行，再由受信准备后的原工作树跑硬检查与 C，已有远端记录才进行只读核验。远端记录不可用不阻止本地补测，不能据此宣称 M0 完成。W002 的 S0 步骤和 A、C 验证分开，先只读，实施及其验证均待 M0。单元夹具须核实际 XML 或测试运行器计数，构建通过不能代替原 V 的迁移、运行时和设备判据。

**命令修正与补充。** V16-04 用 U 的指定发现目录，V25-07 用 O 的复数 tests 目录。01-D 与 27-E 共用 W008 的 test_webtoapp_build_adapter.py。W008 另按 V01-02 重复两次 `.\gradlew.bat :webtoapp:shell:generateShellStrings --configuration-cache --configuration-cache-problems=fail --rerun-tasks`，再检查全部 ABI。W017 在 H 后用 `npm --prefix apps/web-chat run preview -- --host 127.0.0.1` 只验本地内容。W065 先跑公共主机测试，后与库维护人执行 I，未接入前不得宣称通过。W019 新增或移动文档才在隔离树用 `.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --write-catalogs` 核差异。W071 按 V27-04 另跑 `.\gradlew.bat :webtoapp:shell:assembleRelease --no-daemon --console=plain`，授权与输入不全保留待验。

### 按单执行与回查原 V

每个代码都要展开成命令字典中的实际执行，禁止把 selector 的输出或零测试当通过。每条原 V 的专项步骤仍按对应报告第 8 章逐项核验，入口以本表和 49 修正版优先。仅列本批适用 V，其他原 V 留在 49。涉及配套、真实设备或远端的结果分栏留证。生产轮次按 AGENTS 另以终包收尾。

#### S0 验证

| 工单 | 可执行 selector 位置路径模式 | 独立执行代码 | 原 V 与联合验收 |
| --- | --- | --- | --- |
| W001 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py .github/workflows/pr-check.yml` | 冷树 → C | V44-01、V44-04、V46-01、V47-01、V48-07 |
| W002 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt` | A → C | V30-04、V35-02、V35-03、V46-05 |

#### S1 验证

| 工单 | 可执行 selector 位置路径模式 | 独立执行代码 | 原 V 与联合验收 |
| --- | --- | --- | --- |
| W003 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/android/select_targeted_tests.py` | C → S | V02-02、V02-03、V02-04、V38-01、V38-02、V47-02 |
| W004 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt` | A | V33-01、V47-04 |
| W005 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/example_packages/sync_example_packages.py` | C → E → N → A | V42-02、V42-03、V47-03、V48-07 |
| W006 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt` | A | V19-01、V19-02、V47-04 |
| W007 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt` | R | V35-01、V25-02、V47-04 |
| W008 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt` | C → B → W → U | V01-01、V01-02、V01-03、V01-04、V27-04、V48-08 |
| W009 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt` | A | V02-05 |
| W010 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt` | C → A → R | V35-02、V35-03 |
| W011 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt` | A | V25-01、V25-02、V34-03 |
| W012 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt` | A → R → O | V25-03、V25-05、V25-07 |
| W013 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/prepare_android_dependencies.py` | C | V44-02、V48-07 |
| W014 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/check_repo_hygiene.py` | C → N → V | V44-03、V44-04、V44-05、V44-06、V47-01、V47-02、V48-07 |
| W015 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/normalize_lint_baseline.py` | C → A → L → Y | V37-01、V37-02、V37-03、V37-04、V37-05、V37-06、V37-08、V48-05 |
| W016 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py extensions/github/src/github/api.ts` | 扩展 → N | V42-04、V42-05、V42-07、V42-08 |
| W017 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx` | H | V43-04 |
| W018 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/res/xml/backup_rules.xml` | A | V23-01、V47-04 |
| W019 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/check_documentation.py` | C → D | V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12、V48-10 |

#### S2 验证

| 工单 | 可执行 selector 位置路径模式 | 独立执行代码 | 原 V 与联合验收 |
| --- | --- | --- | --- |
| W020 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | A | V28-01、V28-03、V28-07、V19-05、V47-05 |
| W021 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/web-chat/src/ui/features/chat/util/chatApi.ts` | H → T | V43-01、V43-02、V43-03、V47-05 |
| W022 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt` | A → I | V05-01、V23-02、V23-03、V23-04、V23-05、V23-06、V23-07、V34-02、V47-06、V48-03、V48-09 |
| W023 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt` | A → I → W | V03-04、V03-05、V03-08、V03-09、V03-10、V04-04、V04-06、V04-07、V05-01、V05-08、V46-02、V48-03 |
| W024 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt` | K → A → I | V21-01、V21-02、V46-04、V47-07、V48-04 |
| W025 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt` | R → J | V21-03、V21-04、V34-04、V34-05 |
| W026 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/data/model/MemoryRepositoryCompatibilityTest.kt` | A | V22-01、V22-02、V22-03、V19-07、V23-06 |
| W027 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt` | A → I | V22-04、V22-05、V22-06、V23-06、V32-05、V32-06、V39-06 |
| W028 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/webtoapp/integration.py` | U → W → C | V09-07、V09-08、V16-04、V16-07、V20-01、V20-03、V20-04、V20-05、V20-06、V21-05、V25-04、V26-01、V26-02、V46-05、V48-01 |
| W029 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt` | A | V28-02、V28-03、V28-07 |
| W030 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt` | A | V29-01、V29-02、V29-03、V47-05 |
| W031 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt` | A → R | V24-01、V24-02、V24-04 |
| W032 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt` | A | V24-03、V30-02、V30-05 |
| W033 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt` | A | V32-02 |
| W034 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt` | A | V31-03、V31-04、V23-05 |
| W035 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt` | A | V31-07、V31-08、V04-02 |
| W036 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt` | A | V34-01、V19-06 |
| W037 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt` | A | V32-07、V12-04 |
| W038 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt` | A | V06-02 |
| W039 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt` | A | V12-01、V12-02、V12-03、V12-05 |
| W040 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt` | P | V43-12 |

#### S3 验证

| 工单 | 可执行 selector 位置路径模式 | 独立执行代码 | 原 V 与联合验收 |
| --- | --- | --- | --- |
| W041 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt` | A → I | V03-06、V03-09、V03-10、V05-02 |
| W042 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` | A | V04-03、V04-05、V04-08、V13-01、V13-02、V31-01、V31-02 |
| W043 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt` | A → I | V03-07、V03-10、V05-03、V05-07 |
| W044 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt` | A | V31-04、V31-05、V05-03 |
| W045 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt` | A → P → I | V05-04、V43-08 |
| W046 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt` | A | V05-05 |
| W047 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt` | A → R | V05-06、V32-08 |
| W048 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt` | A → P | V16-02、V16-06、V43-09、V46-03 |
| W049 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt` | R | V13-03、V17-04 |
| W050 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt` | A | V13-04、V20-02、V20-03、V20-04 |
| W051 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt` | A | V16-01、V16-06、V20-01、V20-02、V20-03、V20-04、V20-09、V08-08 |
| W052 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | A → C | V15-01、V15-02、V15-05、V15-06、V15-08 |
| W053 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt` | A | V17-02、V32-03 |
| W054 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt` | A | V17-03 |
| W055 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/ui/dict/rule/DictRuleScreen.kt` | R | V17-05、V17-07、V03-09、V03-10 |
| W056 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt` | A | V17-06、V18-05 |
| W057 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/util/ImageBitmapLimiter.kt` | A → R | V18-03、V31-09 |
| W058 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt` | R | V18-01 |
| W059 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt` | A | V18-04 |
| W060 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt` | A | V30-01、V30-03、V30-07、V30-08 |
| W061 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt` | A | V32-10、V32-11、V05-10 |
| W062 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt` | A | V33-05、V33-06 |
| W063 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt` | A | V33-07 |
| W064 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py crates/kiyori_core/src/assistant/usage.rs` | A → X → D | V40-02、V40-03、V40-04、V40-05、V40-08、V46-06 |
| W065 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/native_support/include/kiyori/scoped_jni.hpp` | F → A → I | V41-01、V41-02、V41-03、V41-04、V41-05、V41-06 |
| W066 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/llama/src/main/cpp/llama_jni_stub.cpp` | A → F | V41-01、V41-02、V41-03 |
| W067 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/quickjs/src/main/cpp/quickjs_jni.cpp` | A → F | V41-02、V41-03、V41-06 |
| W068 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/mnn/src/main/cpp/mnnnetnative.cpp` | A → F | V41-04 |
| W069 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/dragonbones/cpp/JniBridge.cpp` | A → F | V41-05、V41-10 |
| W070 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/nightmare_mobile/ui_adaptation.py` | A → Y | V03-09、V03-10、V48-08 |
| W071 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/check_android_r8.py` | A → C → W → Q | V27-01、V27-02、V27-03、V27-04、V27-05、V27-08、V48-08 |

#### S4 验证

| 工单 | 可执行 selector 位置路径模式 | 独立执行代码 | 原 V 与联合验收 |
| --- | --- | --- | --- |
| W072 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt` | A → R | V13-06、V13-08、V48-02 |
| W073 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt` | A → R → W | V07-03、V07-06、V04-04、V48-02 |
| W074 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt` | R | V11-03、V11-08、V14-02、V14-09、V48-02 |
| W075 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt` | A → W | V36-04、V36-08、V48-01、V48-02 |
| W076 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt` | A | V07-06、V48-02 |
| W077 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt` | A → I | V06-01、V04-06、V04-07、V46-02 |
| W078 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt` | A | V09-03、V09-04、V09-05、V19-04 |
| W079 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt` | A | V08-01、V08-02、V08-03、V08-04、V10-01、V10-06 |
| W080 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt` | A | V10-02、V10-10 |
| W081 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` | A | V10-03、V11-04、V11-08 |
| W082 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt` | A | V07-02、V10-04、V10-05、V14-05、V14-09 |
| W083 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt` | A | V10-07、V10-08、V14-04、V14-09 |
| W084 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt` | A → C | V11-01、V11-02、V11-04、V11-07、V11-08 |
| W085 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt` | A | V07-01、V14-03、V14-09 |
| W086 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt` | A | V19-03 |
| W087 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/res/values/strings_onboarding_redesign.xml` | A → R → L → G | V36-01、V36-02、V36-03、V36-05、V36-08 |

#### S5 验证

| 工单 | 可执行 selector 位置路径模式 | 独立执行代码 | 原 V 与联合验收 |
| --- | --- | --- | --- |
| W088 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt` | A → Z | V39-01、V39-02、V39-03、V39-08、V39-10 |
| W089 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/extensions/screens/EnvironmentEditorCoordinator.kt` | A → C → Z → I | V39-01、V39-02、V39-04、V39-05、V39-06、V39-08、V39-09、V39-10、V48-05 |
| W090 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py gradle/libs.versions.toml` | C → B → R → K → A | V01-05、V01-06、V01-07、V01-10、V02-01、V02-06、V02-07、V47-07、V47-09 |
| W091 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/android/check_asset_inventory.py` | A → C → Q → 终包 | V26-03、V26-05、V26-07、V27-01、V27-02、V27-03、V27-08、V38-03、V38-04、V38-06、V47-09、V48-05、V48-06 |

<a id="validation"></a>

## 8. 后续实测与 `verification_pending` 清单

以下八项只登记本篇跨单验收，不把原 V 的数量累加进来。沿第 7 章执行前置，新增脚本和测试须先经审查落地。远端运行需另有授权且已产生对应记录。

| 验证键 | 状态 | 入口与建议命令 | 判据 |
| --- | --- | --- | --- |
| V50-01 | verification_pending | 冷检出。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`，再执行 `gh run view $runId --json event,headSha,conclusion,jobs` | W001 两条获准流程逐一核候选 SHA、固定终端对象、硬检查。错误引用、缺任一必需文件及未授权来源均阻断，外来 PR 权限无扩大 |
| V50-02 | verification_pending | 映射与写锁。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_evidence_matrix ci.test.test_evidence_identity ci.test.test_evidence_replay`，再执行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_select_targeted_tests ci.test.test_tool_test_targets` | 以第 7 章合成映射反例和真实交接表分别复核，201 主组、202 高优 F、20 旧 ID、10 个汇总 P1 不漏，91 张卡前置无环，796 条路径在开发机实物也互斥。错候选和空执行不通过 |
| V50-03 | verification_pending | 生成与独立壳。`.\.venv\Scripts\python.exe -B -m unittest discover -s tools/webtoapp -p test_integration.py`，再执行 `.\gradlew.bat :buildSrc:test :webtoapp:testDebugUnitTest :webtoapp:shell:assembleDebug --no-daemon` | 五单 24 处和两份来源锁零直接写，锚点漂移拒绝，重复生成一致，壳不携宿主。越界提案冻结，不以构建绿灯销账 |
| V50-04 | verification_pending | 恢复联合验收。`.\gradlew.bat :app:testDebugUnitTest --tests "*RestoreCommitProtocolTest" --tests "*OwnerMaintenanceTest" --no-daemon`，再执行 `.\gradlew.bat :app:connectedDebugAndroidTest --no-daemon` | 合成副本和隔离设备。W022、W023 逐进程测早期访问、撤权、未静默、末件损坏、跨代回写与中断恢复。证据不足零替换，恢复窗不唤起故障 owner |
| V50-05 | verification_pending | 数据库与生成器。`.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin --no-daemon`，再执行 `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest" --no-daemon` | 先取原 kapt 37 基准，核父子引用、旧样本逐边及同版重开。再分别验迁移、类型化任务和单变量处理器，结构、UID、身份与读回不等价则撤实验 |
| V50-06 | verification_pending | 真实运行边界。`.\gradlew.bat :app:testDebugUnitTest :reader:testDebugUnitTest :nightmare:testDebugUnitTest --no-daemon`，再执行 `adb shell dumpsys window displays` | 补齐 V47-08、V48-02 和 V48-09 的授权真机矩阵，280dp、横屏、2.0 倍字号、RTL、读屏、焦点、跨进程返回逐项记录。A 九处单写，D 只补验。合成标记不落日志或恢复态 |
| V50-07 | verification_pending | 多栈与副作用。`node apps/web-chat/scripts/check-turn.mjs --case interruption`，再执行 `.\gradlew.bat :app:testDebugUnitTest :codex-runtime:testDebugUnitTest :antigravity-runtime:testDebugUnitTest --no-daemon` | 另按 X、F、I 与扩展命令逐栈取证。未知不重发，拒绝有提示，终态不重复，JNI 持有归还守恒，真实服务与模型缺失部分独立挂起 |
| V50-08 | verification_pending | 终包与交付。`.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --base $baseSha`，再执行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 按终包检查实物与签名，分别核 Nightly、Release、离线、ABI、ZIP、ELF、白名单和旧数据回读。候选提交存在后再核新鲜克隆，资源与测试收益按同条件配对，不补写历史通过 |

每项返回候选、原 F/V、前置、实际命令、退出状态、有效样本与脱敏摘要。已获准形成候选提交后运行 `.\.venv\Scripts\python.exe -B ci/script/check_fresh_clone.py --repository .`，它只证明提交树。处理状态分别记录已验范围、失败、撤回及缺失现场，不能由本篇静态完成状态推定产品已修复。

### 可核验源码摘录

#### F50-01 · readiness 在原树执行

`.github/workflows/pr-check.yml:60-63`

```yaml
      - name: Check formal development readiness
        id: readiness
        continue-on-error: true
        run: python3 -B ci/script/check_formal_readiness.py --repository "$GITHUB_WORKSPACE"
```

同文件第 36 行关闭子模块检出，第 127 行才准备对象。W001 先在原树验证固定来源并补齐文件，保留检查，再单独接后续门禁。

#### F50-01 · scheduleWorkflow 与 CI 分属两套工作流

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:54-57`

```kotlin
    fun scheduleWorkflow(workflow: Workflow): Boolean {
        // Find the trigger node
        val triggerNode = workflow.nodes.filterIsInstance<TriggerNode>()
            .firstOrNull { it.triggerType == "schedule" }
```

勘误见 [100 号的写锁表](100_integrated_execution_orders.md#locks)。本文第 914、915、917、918 行 W036 的用途误标，依次限定为 Android 调度日期与时区、日期编辑往返、节点编辑身份及恢复、修订与未提交状态恢复。第 916、919 行不改，CI 工作流接线仅属 W001。

#### F50-02 · replace_once 的命中数断言

`tools/webtoapp/integration.py:104-107`

```python
def replace_once(text: str, old: str, new: str, name: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"{name}: expected one patch site, found {text.count(old)}")
    return text.replace(old, new)
```

单锚只能约束一次替换，不能授予上游写权。W028 先核第 77–81 行来源锁，五单 24 路径只读，W008 的构建再生与适配变换分开验证。

#### F50-03 · runStartupRecoveryIfNeeded 读取恢复日记

`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:497-501`

```kotlin
    fun runStartupRecoveryIfNeeded(context: Context): StartupRecoveryResult {
        val dbDir = context.getDatabasePath("app_database").parentFile
        var aggregate: StartupRecoveryResult = StartupRecoveryResult.NoPending
        if (dbDir != null && dbDir.isDirectory) {
            val roomResult = recoverPendingJournalStrict(File(dbDir, ROOM_JOURNAL_FILE_NAME))
```

此处能判断 Room 日记，仍需逐进程证明调用早于首次打开。W022 提供协议、W023 接入首读后再联合回验，缺静默证据不得替换。

#### F50-04 · main 空计划也返回 0

`tools/android/select_targeted_tests.py:159-163`

```python
    if not commands:
        print("No changed paths.", file=sys.stderr)
    for command in commands:
        print(command)
    return 0
```

命令行只打印建议。W003 以目标测试实际发现及执行数验收，两个同名 integration 测试按目录独立收集。

#### F50-05 · Room 编译器仍走 kapt

`apps/android/build.gradle.kts:1617-1618`

```kotlin
    kapt(libs.kotlin.metadata.jvm)
    kapt(libs.room.compiler) // 使用kapt代替ksp
```

Room 编译器与 metadata 同在原处理器配置。W024 先保留这个组合与独立的 ObjectBox 处理器，再限制实验变量。

#### F50-05 · AppDatabase 的 exportSchema 开关

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90-93`

```kotlin
    version = AppDatabase.CURRENT_SCHEMA_VERSION,
    exportSchema = false
)
abstract class AppDatabase : RoomDatabase() {
```

版本常量第 1402 行等于 37，此处尚未开启导出。先用原 kapt 补齐受审导出和回读样本，再分单验证迁移、类型化任务和处理器。
