---
id: "100"
wave: 15
title: "百篇实施总工单与最终交接"
category: "跨域可靠性与百篇总验收"
scope: ["work/full-audit-2026-12-26/reports/", "work/20261226-blueprint-*", "10-重构与演进方案/", ".github/workflows/", "ci/", "apps/", "libraries/", "buildSrc/", "crates/", "extensions/", "tools/", "docs/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-c-docs-standard", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-27"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 0
  p2: 2
verification_pending_items: 4
---

# 100 百篇实施总工单与最终交接

**获准后先领 W001。** 两条工作流都要在原检出树先备齐固定终端输入再硬检。W002 同时只核两宗旧案。冷检出未过，停止下游启用。136 张卡及 1,429 条文件锁都是实施建议，尚未改动产品，所有验证均为 `verification_pending`。

[路线](#start) · [工单卡](#cards) · [434 组](#groups) · [旧图与治理](#prior) · [唯一文件锁](#locks) · [红线](#limits) · [命令与逐单联验](#commands) · [本篇核验](#validation)

## 1. 审计目标、范围、前置基线与扫描方法

产品根 `F:\Project\Kiyori`、报告库根 `F:\Project\Kiyori-Reports`，均为 main，基线见页首。对照两库 AGENTS、产品 CONTEXT、[总索引](../00_MASTER_INDEX.md)、产品 `docs/doc-src/contracts/webtoapp_packaging.md:5-15`、`docs/doc-src/architecture/nightmare_mobile.md:10-15`、`docs/doc-src/contracts/legado_md3_reading.md:14-21`、`docs/doc-src/dev-core/QUALITY_VALIDATION.md:7-12`。只用 PowerShell、rg 和只读 Git 解析原件、查符号和比表，不进入 terminal 实体，不读本机私有输入。未运行仓库脚本、构建、测试、Lint、设备、安装或网络操作，未提交或推送。

1. 按二级标题取 01–99 第 4、8 章，按非转义竖线切列，取本篇首格 F 和 V，兼容反引号及状态同格。按正文物理行保留来源。对照 [46](46_synthesis_dedup_and_conflict_resolution.md) 主组、[47](47_synthesis_priority_roadmap_and_roi_matrix.md) 阶段、[48](48_synthesis_redlines_and_compatibility_audit.md) 禁区、[49](49_synthesis_automated_guards_and_test_matrix.md) 样本、[50](50_synthesis_execution_work_orders.md) 卡片与锁。A–E 以 [50 的原件入口](50_synthesis_execution_work_orders.md) 和 [96](96_integrated_findings_register.md) 的逐案校正对读。旧图的路径、等级和历史数字一律不作当前运行证据。
2. 对 90 篇领域第 5 章提取明示完整路径，反查 [98](98_integrated_redline_review.md) 第 57–146、154–290、298–346、359–1058 行的条件、旧交集、补测和增量裁决。由 96 的 G 回原 F，再核 [97](97_integrated_priority_roadmap.md) 的排序和 [99 的逐 V](99_integrated_verification_matrix.md#route)。07 等缺完整展开的目录、模糊简称和未点名用例不自动转为文件。换 SHA 先重建基线与路径表，已有文件按 Git 真实大小写核，再查链接实址与本地未跟踪项。
3. 卡片定义开工依赖，G 表定义签收人，文件表定义唯一改动人，验证表定义测试范围。主单不得代改他人文件。全部 W 是施工责任编号，不改变产品状态所有权。只解决现有行为中的失败和证据缺口，不新增功能。

## 2. 现状量化画像与热点分布

| 复核面 | 静态分母与结果 | 领取含义 |
| --- | --- | --- |
| 产品 | 13,587 条已跟踪记录，含父仓 gitlink。未量测运行耗时、故障率或线上可达性 | 未跟踪的工具依赖、受保护输入和子模块缺件不单列缺陷 |
| 领域 | 01–45 与 51–95 共 739 F、811 V。735 G 中 1 P0、433 P1、301 P2 | 435 个原高优 F 对应 434 个高优 G，沿用 201，新增 233。G121 合两高优，G019、G020 各保留一个 P2，G315 是 P2 组 |
| 旧案与治理 | A–E 共 27，单交 20 高优。46–50 共 16 高优，96–99 无高优。01–99 共 777 F、873 V。本篇只计两条治理 P2，百篇共 779 F（1/450/328）、877 V | P0-LOG、P0-JS 保留旧级，当前领域唯一 P0 是 G345 |
| 增量文件 | 98 的 786 个篇路径对归为 700 路径，已跟踪 494，未见 206，42 跨篇。77 命中 38 个旧 W | 沿用 77 中含 16 条本轮仅验。另 21 只读、5 仅验不立锁，597 新登记含 13 条交旧 W。96 的 47 条交点按 F 位置计，不能混加 |
| 施工容量 | 原 796 + 597 + 24 个净补测 + 12 个明定前提 = 1,429。现有 908、拟增 494、现有生成物 26、拟生成 1 | 49 个补测定位中原有锁、撤名、已有只读和与 89 重合的时钟用例均不重计。锁数是上限，不要求一次全改 |
| 热点 | 增量路径中宿主 461、阅读 200、其余库 14、扩展 12、工具等 13。ChatHistoryDelegate 涉 6 篇 8 处，AIMessageManager 涉 6 篇 7 处。98 第 49 行的热点按独立篇号计，前者为 61/62/63/70/88/94，后者为 62/63/66/70/73/95 | W104 分段集成 63-C/D。W030 的存储变动先串联再复验。首领卡数 S0–S5 分别 2、22、53、37、18、4，与 97 代表数分开 |

## 3. 制度性与根因诊断

**撤回也会跨文件。** `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt:28-42` 读取后遍历启用项。`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:536-558` 会拒绝不存在、禁用、无调度触发的工作流，再调用调度器。这个保护没有证明已有等价计划安全。周期分支 `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:116-123` 使用 REPLACE。撤启动补丁时旧调用可能重新进入调度。F71-07 管重排，F98-02 管分工，本篇要求连撤回候选也独立复测。

**文件锁只保串行。** `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:317-326` 中写入前后检查取消，异常按路径清理。第 3171–3174、4364–4367 行异常可映为空，4373–4385 行已有严格读取。F61-07 的输出独占、F96-01 的各调用者签收均保留。后继补丁和局部撤回会改变同一文件，前一候选的同名测试不能证明最后一次文件组合。缺少独立样本时只停该分支，不撤其他已确认事实。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F100-01 | P2 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt:36-40`、`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:116-120` | 若按卡号只退启动接线，原启动路径仍可提交替换。等价任务可能被再次受理，未观察到真实重复执行 | 撤回边界缺原调用者的反向验收 | 中 | R48-02/03，停可疑调度，禁重放 |
| F100-02 | P2 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:317-326,4373-4385` | 若 W030 后续合并或撤回只复测最后一条差量，旧导出结果可能被用于另一树，独占件与原窗无共同可验版本 | 串行写者缺跨提交的旧分支重验 | 低 | R48-06/10，保历史与导出副本 |

## 5. 分阶段打磨与重构方案

<a id="start"></a>

### 三期放行顺序

| 阶段 | 提供与接入 | 退出、停线及撤回 |
| --- | --- | --- |
| 一期 S0 | W001 先核受信路径、固定对象和权限，再让 PR、Build 各在原树硬检。W002 只读 | M0 两树正反例和获准远端记录分别通过。撤接线则停交付 |
| 一期 S1 | W003 供消费者清单后，先交 W114 改写、W128 目标识别、W132 严格读及 W012 接入、W124 脱敏。W011 与 W130 先验退核条件 | M1 真实发现非零，失效目标、未确认字节、越权凭据均拒。后段预算、播放和退出另验，不能提前宣告整卡通过 |
| 二期 S2 | W020→W030→W039。W018→W022 供协议→W023、W010 与各首读者接入→G033→G180。W024、W026、W027、W034 各供关闭和重开证明 | M2 未静默或末件坏均零替换。保日记和匹配副本，未知回执不重试，未选工作流分支零调用 |
| 二期 S3 | W025→W055。W039、W113、W059 提供共用截止，再重验 W114。W065 主机夹具→W066–W069 对应库→W071 查回调 | M3 验冷暖、迟到、取消、进程死亡、资源归还、设备 JNI。首读差异重跑 M2，先撤消费者 |
| 三期 S4 | W023、W042→W072→W073→W078。W053 与 W078 后接 W081。W092、W134 复核选区、权限和实际页面 | M4 真机逐入口验窄屏、横屏、字号、读屏、IME、返回、语言和恢复。撤展示不重置业务 |
| 三期 S5 | W024 原 kapt 37 冻结，独立迁移验收后再由 W090 接任务，最后 W024 仅试 Room 处理器。W015、W071、W089→W091 | M5 同候选、签名、输入、变体、ABI 和离线集对照。无收益或兼容差异撤试验，末轮串行核包 |

每卡阶段是第一个可领取节点，上一里程碑通过且表列前置已交可用接口才能接入。先供契约与夹具，后合消费端，最后共同回验。后继签收绝不倒挂为提供者的开工条件。跨阶段旧 W 只在对应阶段合该次差量，未验分支不启用。97:R 为本轮顺位，47:R 只是旧路线引用。

### 前十项反查

| 顺位 | 主组与原发现 | 领取、交接与单独判据 |
| --- | --- | --- |
| 97:R01 | F44-01 · G345 | W001 · 先核并准备终端固定输入。47:R01，W001 / 44-A，无前置。缺任一文件仍拒，V44-01 |
| 97:R02 | F02-03 · G012 | W003 · 选到协议的两配套消费者。47:R02，R01 后 W003 / 02-A。G010–013 与 G296 同批分判，核宿主、两配套及工具自测真实命中，V02-02 至 04、V38-01 至 02 |
| 97:R03 | F73-01 · G559 | W114 · 发送采用钩子最终改写。新入，R02 后 73-A 只接改写。普通、排队各一次，阻断零次，V73-01。共用预算留 S3 |
| 97:R04 | F33-01 · G253 | W004 · 本机清除确认后才报退出。47:R03，R02 后 W004 / T33-C。先关权益，分验本机失败和远端失败，V33-01 |
| 97:R05 | F87-09 · G667 | W128 · 显式语音目标失效拒发。新入，R02 后 87-G 独测解析，缺目标零创建，合法别名保留，V87-09。离线另核 V60-05 |
| 97:R06 | F91-01 · G694 | W012 · 补丁按原始字节验证可编辑性。新入，R02 后 91-A 供严格读，W012 唯一接入。合法 BOM 保留，坏序列零写，V91-01、06 |
| 97:R07 | F28-01 · G213 | W020 · 本地最终提交后发完成。47:R07，R04 后 W020 / 28-D。写失败无成功空回执，朗读失败不重写，V28-01 |
| 97:R08 | F43-01 · G334 | W021 · 网页派发后断连保留未知。47:R08，W017 后 W021 / 43-D，与 R07 核同一请求结果。断连仅一次提交，拒绝单列，V43-01 |
| 97:R09 | F61-07 · G468 | W030 · 同秒导出独占新文件。新入，R07 后 W030 / 61A。并发成功各自可读，失败不动旧件，V61-07 |
| 97:R10 | F23-03 · G180 | W022 · 恢复先核齐全部来源。47:R10，W018→W022 提供协议→各入口接入→G033 静默后，W022 / 23-C、F 预检。末件坏也零覆盖，V05-01、V23-03 至 04 |

**F100-01 → W036、W112 → V100-01、03。** W112 先备 71-C 的固定时钟。W036 依 50 原表 916→914→915→916 分次合互斥、调度、表单和最终确认。W112 在统一入口可用后只接 71-E。内部决议为 `same → keep, changed && confirmed → submitOnce, unknown → stop`，不扩充 Worker 参数或 cron。失效先停候选，保对账约束，逐一核旧入口才可撤下游。50 第 914、915、917、918 行 CI 用途误标，见 [原篇勘误](50_synthesis_execution_work_orders.md) 及下表 W036。917–919 只保旧职责，71 不增写。CI 工作流只归 W001。

**F100-02 → W030、W135 → V100-02、03。** W030 先在 61A 的输出夹具证明 `createdHere && !committed` 才可清理，再供同代严格读。W039 验成员、W108 核全选集、W111 验压缩后续发、W135 验原窗，各自回传 V12-02、V67-07、V70-03、V94-02。每次合并或撤回均以新候选重验 V61-07 与受影响读取，不覆盖其他已合入差量。W001 只收脱敏回执，W003、W028、W070 用 V100-04 验目录隔离。

<a id="cards"></a>

### 标准工单卡

W001–W091 延用 50 原卡，W092–W136 依次签收 51–95，明确交旧 W 的按 G 表及逐文件表办理。新卡内 A/B 等是原篇的有序步骤，无额外写手。卡中数字含测试、条件候选与生成路径。所有卡同时受 R48-01 至 R48-10 和 98 条件限制，末列只突出要点。

| 工单 | 阶段 | 前置工单 | 唯一主责与锁数 | 改造切口、目标接口与顺序 | 守卫、验收与回滚 | 重点 R48 条款 |
| --- | --- | --- | --- | --- | --- | --- |
| W001 | S0 | 无 | CI 与准备 · 47:R01 · 13 | 先以受信基准核路径、精确 URL 和候选 gitlink，再在各自的原工作树准备固定对象，复核实体与对象后调完整 readiness。首提交只修顺序，保留 PR 双父与 ARCH014。M0 后再接 W005、W013、W014、W015、W071 的结果，由 canDistribute 按原事件决定制品范围 | 空树正例两流程均到硬断言。缺对象、URL 漂移、来源未验、任一报告过期或失败均拒绝。撤接线同时停发，保持源断言 | R48-09 |
| W002 | S0 | 无 | 旧 B · 日志与桥 · 8 | 与 W001 并行仅查 P0-LOG、P0-JS，分别追 onConsoleMessage、getModelsListInternal 和动态注册。已证残差等 M0 后按字段白名单改输出。S1 接 W012 的取消与跳转规则，弹窗销毁另测 | 两套合成标记均不进入诊断，未找到调用不能记安全。撤新增字段，停受影响交付，不恢复原文 | R48-02、R48-03、R48-05、R48-09 |
| W003 | S1 | W001 | 选测 · 47:R02 · 6 | targets_for 返回模块、类和理由并集。补工具箱两跳、阅读宿主、协议两配套、Nightmare 与工具自测。删除及新增同查，显式类失效提升到本模块全量 | 正反路径逐一比独立预期，空集和遗漏不准缩选。撤映射，补跑所有受影响套件 | R48-04、R48-09 |
| W004 | S1 | W003 | 账号 · 47:R03 · 4 | clearLocalSession 先关权益使用，分开本机落盘、远端退出与呈现。重启只认安全存储确认 | 注入清除失败不得显示成功，远端失败也不重开权益。撤展示接线，维持会话隔离 | R48-02、R48-03、R48-06 |
| W005 | S1 | W003 | 示例交付 · 47:R04 · 5 | plan_outputs 在写前冻结正式清单，测试只在独立空目的根物化。normal、test、额外包含逐一对照提交内容与包内集合，同步 ci 说明 | 交替两轮正式目录字节不受测试影响。越界停包，撤缓存和测试物化，不从主目录补件 | R48-05、R48-07、R48-09 |
| W006 | S1 | W003 | 播放器设置 · 47:R05 · 2 | 弹幕秘密只在当前输入会话存活，从可恢复状态排除，离场清空，原已保存值仍委托加密存储 | 旋转及进程重建不回填合成草稿，已保存身份不丢。撤界面接线，保留禁止保存断言 | R48-02、R48-06 |
| W007 | S1 | W003 | 阅读传输 · 47:R06 · 9 | 先对照阅读来源，统一平台证书和主机校验，再把 ReaderProxyBridge 结果分成已决与未决，两个 Cronet 适配器发起前拒未决 | 合法代理与显式规则保序，异常无直连，隔离正反样本与设备一致。暂停问题来源，不恢复宽松校验 | R48-03、R48-04 |
| W008 | S1 | W003 | 工坊构建（01-B/D） · 14 | 生成源先注入解释器，generate 不碰执行期 Project。原生输出按 expectedAbis 一一核名，proto 和模板只同步本轮独占目录。S3 为 W071 补 consumer 接线和 Node 回调规则 | 配置缓存第二轮复用，重命名无残影，重复或缺 ABI 拒绝，独立壳四 ABI 分验。按生成源与对应产物成对撤 | R48-04、R48-05、R48-07 |
| W009 | S1 | W003 | 下载测试 · 1 | Round2DownloadVerificationTest 分离两台夹具，确认客户端读阻塞后退第一段，retryDelay 闸门命中再取消 | 取消后无追加请求，另留默认真时钟回归。未抵达阶段判失败，撤夹具切换不延长超时掩盖 | R48-03 |
| W010 | S1 | W003 | 诊断字段 · 6 | MemoryDocumentsProvider 的两条链路及阅读解析、模型配置只交类别和错误码，拒绝把异常原文交给下游 | 文档 ID 与配置标记不出现，故障分类仍可区分。撤新格式字段并保留拒绝。MNN 接 W066 | R48-03、R48-05、R48-09 |
| W011 | S1 | W003 | 网络路由 · 11 | 在计划推理和题库 builder 应用 AI_SERVICES，requiredRoutedBuilder 仅委托已有 manager，未装配不缓存。Mihomo 探活改用单调截止，保留显式直连规则。34 探活与 89 退核分开取证，未证退出不得复用 | 缺决策、取消与系统候选分别取样，墙钟跳变不延长探活。撤缓存优化，失败保持可见。本单独写题库向量入口，S2 为 W027 接按代封口 | R48-02、R48-03 |
| W012 | S1 | W003、W132 | 网络凭据 · 14 | OutboundCredentialPolicy 逐跳查域、授权和 Cookie，有副作用的请求禁重放。Call.await 取消时关闭未交付响应，下载移动前复查取消。清单查询由 W002 同步接入。W132 交严格字节读才接 91 首读和复比，附件资格另验 | 跨目标无多余头，取消前后各只关闭一次。撤资源复用与适配，停不安全转发 | R48-02、R48-03 |
| W013 | S1 | W003 | 依赖准备 · 3 | 从受信记录取摘要，验证归档成员和目标根后才向全新隔离区展开。禁止在已有受保护根调用清空逻辑 | 摘要不符、链接、来源不明与半准备都不改原件。撤物化候选，输入未验证则拒绝 | R48-07、R48-09 |
| W014 | S1 | W003 | CI 路由与制品 · 10 | 以可信基准比较语义增量，launcher 正反路径覆盖，Node 实测清单与必需集合对账。审计结果交 W001 的 check_gate_results，只有原允许事件和对象可分发 | 新增、删除、同数替换、手工构建缺审计及外来 PR 逐个反例。撤路由收窄，保留拒发 | R48-05、R48-09 |
| W015 | S1 | W003 | Lint 维护 · 15 | 先按可信旧树比较实例多重集和坐标，安全项与静态持有按具体生命周期逐条出证，Nightmare 只收紧自有资源翻译豁免。S5 已证条目才减基线，所有摘要调整均须独立复审 | 净数相等也拦新增，生成项只交源维护，UID 与旧候选无删权。撤误报规则，保持旧门槛，不重录覆盖 | R48-02、R48-05、R48-07、R48-09 |
| W016 | S1 | W003 | 扩展发送 · 36 | 逐包实现 projectFailure 的最小字段，写请求禁自动重发。QQBot 用 decodeSendReceipt 区分确认、拒绝与未知。正式产物交 W005 核清单 | 无效成功体不记送达，超时不再投递，合成标记不出包。撤对应源码与分发物，停危险写入口 | R48-03、R48-05、R48-07 |
| W017 | S1 | W003 | 网页卡片 · 2 | CustomXmlRenderer 统一交 SafeHtmlCard 的受限渲染边界，保留合法文本、链接和原消息身份 | 用本地允许与拒绝夹具核所有入口，拒项无额外导航。撤呈现候选，保持拒绝 | R48-03、R48-05 |
| W018 | S1 | W003 | 备份排除 · 6 | 按用途同时约束两代系统备份规则与 BackupEntryPolicy，旧 AnimeSync 迁移只委托凭据 owner。原始快照交 W022 | 两种系统模式及旧迁移均不带设备凭据，普通可迁数据仍完整。撤筛选候选，未证不得导出 | R48-03、R48-06 |
| W019 | S1 | W003 | 文档 C 与 45 · 37 | 依次复核目录同步、迁移和权限，按真实层级、清理、端点与失败语义修订。对照 settings 的 18 项与示例脚本，校同号和完成态，目录由源生成 | 逐入口用可见标签和所有者互证，双向链接与结构检查全过。撤本次段落及目录差异，不改历史和根 README | R48-08 |
| W020 | S2 | W004 | 对话提交 · 47:R07 · 6 | persistFinal 返回已确认消息，通知、朗读和 UI 共用同一快照。stop 按轮拒旧，草稿 checkpoint 按会话绑定提交代 | 最终写失败不报完成，朗读失败不重写，跨停止窗口不误清其他草稿。撤发布接线，未知保持待核 | R48-02、R48-03、R48-06 |
| W021 | S2 | W017 | 网页回执 · 47:R08 · 6 | settleSend 锁会话、派发代和请求，先分未发与未决。decodeEvent 校真实 chatId，finishUpload 核尝试代和附件身份，组件只读结果 | 首帧前断开只发一次，换窗后旧拒绝不影响新会话，错附件不就绪。撤渲染，不清未决 | R48-02、R48-03 |
| W022 | S2 | W018 | 恢复协调 · 47:R09→47:R10 · 16 | 先交 admitStorage 与单调截止，维护意图置恢复集外。W023 接线复核全入口后才验 47:R09。47:R10 用 prepareRollback 对账全部副本再动原件。映射失效、快照排除及领域静默分批演练 | 两次签收。新开被拒且旧写全退，末件损坏时完好原件零改动。停新写、排空，留 journal 和原代，已验同卷副本方可恢复 | R48-02、R48-03、R48-06、R48-07 |
| W023 | S2 | W022 | 启动与外观（48-E） · 21 | 接 W022 的协议提交，在 Provider 首读前判身份与恢复决定。S3 再由主偏好发布完整 revision，readConfirmedUtilityAppearance 仅给确认投影，故障窗口不唤主进程。18I 仅验工坊嵌入派发，不扩大初始化 | 缺镜像、无窗口、未恢复和冷热故障窗口分别测，旧代不覆盖。先撤消费者、再撤发布优化，保留恢复屏障 | R48-02、R48-04、R48-06 |
| W024 | S2 | W003 | 主库与 Gradle（21-B） · 5 | 构建集成人持有宿主脚本，先只启原 kapt 导出与 room.schemaLocation，冻结 37。再逐边修父子引用与默认值。S5 才收 01-F 试验，独立提交 | 新建、历史逐边、同版重开及 identity hash 分别核。先撤处理器实验，旧读端不得强开已升级库 | R48-05、R48-06 |
| W025 | S2 | W003 | 阅读持久化 · 16 | 逐手工迁移边取旧样。书籍元数据与章节替换单事务，导入先验完整批次和旧源结构，失败不发布半册 | 中途失败与取消原书可重开，空输入与非法项可辨。撤入口后用已验副本恢复，不清库 | R48-04、R48-06 |
| W026 | S2 | W022 | 记忆对象库 · 13 | MemoryRepository 按修订只更新许可字段，检索冻结模型，重开使旧句柄失效。记忆与拍题只存小引用，旧 prompt 单次安全接管后再移除 | 切模型、重开、晚写、超大编辑均不串代。停旧句柄，保留模型与 UID 备份，撤编辑和检索补丁 | R48-02、R48-06 |
| W027 | S2 | W011、W022 | 题库双库 · 8 | 在 W011 原路由入口补封口，接维护协议。catalog 与 study_state 同代记录关闭、替换和跨库改名，向量及检索拒旧，工具排除活动测试交集 | 半代失败成对恢复，暂停可续，FTS 与保密不退化。停维护、留日记，拒跨代拼库 | R48-02、R48-03、R48-06 |
| W028 | S2 | W003 | 工坊 48-C · 12 | 按第六章逐案审查，先事务与离线准入，S3 处理 requestId、前台提升、锁和响应归还，S4 验窗口回执。A、05-G、16-E、17-K、T34-09 涉及同一适配器也归本单审查。adapt_source 只做合同内单锚替换，其余仅交失败夹具并冻结。5 单 24 处仅读，不能改上游 | 同一宿主及独立壳分别验。缺锚、多锚、越界或效果不确定立即停该分支，撤对应变换和测试，保留源锁 | R48-03、R48-04、R48-05、R48-07 |
| W029 | S2 | W020 | 外部引擎账本 · 10 | ExternalEngineTurnRunner 对齐首次登记、终态交接和重启恢复。按命令身份绑定消息目标与持久回执，停止不新发 | 终态后关库重开仍可解释，旧回复不覆盖新绑定。撤交接调用，保留原始账本和未决状态 | R48-02、R48-03、R48-06 |
| W030 | S2 | W020 | 编队与分支 · 12 | SubagentRuntimeCoordinator 在续发时冻结当前预算，appendOrchestrationAudit 显式标注断点，分支按消息归属截取。W020 接普通入口。先核 61A 同秒独占导出，再交严格读取给 W039、W108、W111、W135。每次合并回验 V100-02 | 偏好变更首轮有效，追加失败不假造事件，同时间戳分支互不串。撤投影和分支改动，禁重放工具 | R48-02、R48-03、R48-06 |
| W031 | S2 | W003 | 缓存清理 · 8 | KiyoriDataCleanup 逐件核租约，上传账本分载荷和旁车，阅读 ACache 按实际删除推进，失败向页面分项返回 | 在用文件不删，部分失败不报全清，驱逐失败无空转。停清理，保留未知件和索引 | R48-02、R48-06、R48-07 |
| W032 | S2 | W031 | 浏览器下载 · 4 | BrowserDownloadManager 先仲裁发布与停止终态，再按删片确认更新索引。系统任务与内部任务分开 | 单片、多片、HLS、SAF 与撤权各只一次终态，删失败可追。撤删除逻辑，保留记录 | R48-02、R48-03、R48-07 |
| W033 | S2 | W003 | 文件回收 · 2 | LocalFileRecycleBin 先核原件、载荷与恢复清单关联，结果未确认保留元数据，沿原手动清空入口 | 移动失败、核验失败和中断后原件或载荷可定位。停清理，保留恢复清单 | R48-02、R48-06、R48-07 |
| W034 | S2 | W022 | 剪辑事务 · 4 | MediaStudioWorkspace 统一修订比较和整计划提交，取消也交原工作区唯一收尾。持久化先接维护屏障 | 同项目错修订、混合操作和首调度取消均无部分发布。停写，按已验 v2 同代备份恢复 | R48-02、R48-03、R48-06 |
| W035 | S2 | W003 | 图片草稿 · 6 | ImageDraftStore 比较操作代与修订，区分旧草稿和本次自动保存。S3 恢复 Activity 的这次入口与返回身份 | 迟到写不能复活已删草稿，重建后丢弃范围一致，返回一次。撤 UI 后撤新写路径，不动已有作品 | R48-02、R48-06 |
| W036 | S2 | W003 | 工作流编辑 · 7 | WorkflowScheduler 严格消费完整日期与时区，编辑恢复标记节点身份、已保存修订和未提交改动。71 的互斥、统计和对账先在仓储→调度→表单依次接入，W112 仅在统一入口就绪后接启动，回验 V100-01 | 尾随字符、越界日期拒绝。重建不自动提交、不复制任务。撤 UI 及解析改动，停歧义调度 | R48-02、R48-06 |
| W037 | S2 | W003 | 天气并发 · 17 | WeatherRepository 冻结 EnvPreferences 配置代并在写缓存前复核。搜索区分部分成功、错误与无匹配 | 改配置后迟到回应不覆盖，混合失败保留可用结果且提示缺项。撤展示和缓存改动，保持原凭据托管 | R48-02、R48-03、R48-06 |
| W038 | S2 | W003 | 压缩密码库 · 4 | 把写入回执和后续刷新分开。Vault UI 只认 owner 的实际写入结果，显示字段不含机密 | 写成功后刷新失败不得诱导二次写，写失败不报成功。撤状态投影，禁复制秘密。只建 components 包测试，06-C 的两类断言在此合入 | R48-02、R48-03、R48-06 |
| W039 | S2 | W030 | 包管理与对话读取 · 28 | 导入区分提交与刷新。History 由 W030 提供同源读取结果，详情按成员区分失败和空，编队复制仅取已读取正文 | 导入成功后刷新失败不重导，切成员后迟到正文不复制。撤反馈接线，保留明确失败 | R48-02、R48-03 |
| W040 | S2 | W003 | 配套身份 · 3 | AntigravityIdentityStore 按身份串行读写，协调器区分缺失与读失败，账户变更不复用旧租约 | 模拟同身份并发和持久化失败，不产生假新身份。撤接线，保留原存储，不向宿主复制凭据 | R48-02、R48-03、R48-06 |
| W041 | S3 | W023 | 播放连接 · 4 | PlayerRuntimeConnection 先登记代次和解绑句柄再采样网络，断开按代归还，不由迟到回调重启服务 | 断开早于初值、连接被替换和死亡后绑定守恒。撤采样优化，排空当前代 | R48-02、R48-05 |
| W042 | S3 | W041 | 播放会话与 D2 · 11 | PlayerSession 先按窗口租约确认在途接收，再按歌曲 ID 记进度，发声前独占焦点。S4 接宿主字体、反馈及浮窗外观 | 迟到 attach、A/B 两歌换位、失焦和全屏回归均不串写或双响。停发声，先撤浮窗再撤策略 | R48-02、R48-05 |
| W043 | S3 | W023 | FFmpeg 服务 · 5 | 服务保留算法单次决议。client 按 request 与 binder 代区分回调失败和整代死亡，确认停止才向 W044 释放目录 | 活连接单请求失败不清邻项，真死亡统一终结。撤握手前排空，未知目录隔离 | R48-02、R48-05、R48-07 |
| W044 | S3 | W034、W043 | 导出发布 · 2 | MediaExportEngine 在发布点前验证探测结果，取消只申请停止，归还依据 W043 的确认 | 异常容器、缺流、取消不报成功，不删仍租用文件。撤发布补丁，保留暂存 | R48-03、R48-07 |
| W045 | S3 | W040 | 配套进程 · 7 | encodeDirListing 对转义后编码与包络累计预算，超限沿原错误码拒绝。监督器只在确认退出后允许下一代 | 多字节、长目录、进程迟退及服务撤销都不丢条目或重叠启动。撤两端相同协议实现，不混装 | R48-02、R48-04、R48-05 |
| W046 | S3 | W041 | 音乐来源 · 2 | MusicSourceClient 以是否已交付区分未发与未决，分片缺失不自动重发有副作用请求 | 远端已完成但回复丢失时仅一次请求。冻结未决，撤重试策略改动 | R48-02、R48-03 |
| W047 | S3 | W023 | 分享与录音授权 · 5 | 发端校验完整 chooser、授权、阅读选段与预算。录音授权返回校验配置版本和活跃界面 | 超限转写保留全文并明确提示，阅读不越原 1500 字符，撤权或过期不启动。撤入口接线 | R48-02、R48-04、R48-05 |
| W048 | S3 | W045 | 双引擎连接 · 6 | awaitOpen 持有一次性交接槽，把绑定、descriptor、relay 与半构造适配器纳入同一截止决议 | 冷暖复用、迟到、构造失败和取消逐项校计数，旧 finally 不碰新通道。停新准入并排空后整体撤 | R48-02、R48-03、R48-05 |
| W049 | S3 | W023 | 阅读朗读 · 5 | AudioPlayService 对称持锁，媒体键与角色切换在主线程外等库和服务。续播重新查身份、焦点与书籍 | 慢 DAO、无书、旧回调不得重播，停止后租约归零。先撤接收端再撤调度 | R48-02、R48-04 |
| W050 | S3 | W023 | TTS · 6 | QueuedTtsPlayback 区分暂停、恢复和终结。中转服务依请求配置和实际前台类型处理超时。先落 13-E 中断测试，13-H 试听为后验。V13-04 缺一不整签 | 空 Intent、暂停与超时交叠只终结一次。停止中转后撤队列改动，保留原配置 | R48-02、R48-05 |
| W051 | S3 | W047 | 采集准入 · 10 | AI 和投屏逐个确认提升后取用麦克风或授权，复核 E1 的前台同步等待。RecordingShutdown 先等任务退出再唯一关流 | 拒绝、VAD、中止和重建不早录、不双关。撤服务接线，先停采集并保留拒绝 | R48-02、R48-03、R48-05 |
| W052 | S3 | W020、W030 | 聊天可见期 · 9 | KiyoriAppShell 下发只读可见资格，AIChatScreen 在交互且 STARTED 时确认队首 ID。审计投影随面板停采，不暂停账本。62、63 先冻结有序输入和目标，聊天状态仍由原 VM 单写，S2 只交接口断言，S3 接 UI | 滑动预览和后台不出队，重显不重复，原始审计不停。撤展示订阅，不加第二提示队列 | R48-02、R48-03 |
| W053 | S3 | W023 | 文档引擎 · 5 | DocumentWorkspace 切换前核引擎所属，DocumentPrintAdapter 异步分页并令取消参与终态仲裁 | 慢目标、切文档、旋转和取消恰一回调，不提前解忙。排空打印撤适配，不另建引擎 | R48-02、R48-07 |
| W054 | S3 | W023 | 插件网页桥 · 2 | ToolPkgComposeDslWebView 将同步决策与异步通知分开，消息按视图代处理，杜绝跨线程互等 | 本地插件四种决策、积压、反向通知与销毁均不死等。撤异步派发，不改权限语义 | R48-02、R48-03 |
| W055 | S3 | W025 | 阅读准备 · A · 26 | 先复核 RA1 首读与 overlay 次序，SettingsWriter.awaitThrough(ticket) 确认成功才重启。七页输入在 IO 有界读取再交活跃界面 | 空流、迟到、写失败不重启或覆盖，服务与 Provider 不重复迁移。撤调度优化，保留原格式与拒绝 | R48-02、R48-04、R48-06 |
| W056 | S3 | W023 | 附件池 · 3 | MediaPoolManager 缩短锁区并限全读，preparePreview 按 ID、类型、加载代核对 IO 和解码返回 | 热命中、取消和移除交错不发布旧件。撤缓存优化，保留活跃文件 | R48-02、R48-07 |
| W057 | S3 | W035 | 图像预算 · 13 | ImageBitmapLimiter 先核像素再采样，合成按同时存活峰值限额，识别入口复核方向和实际解码。W012 接文件工具，W051 接服务入口 | 大图、方向、透明和取消样本守预算，无静默降质。撤解码优化，拒超额，不动生成模型 | R48-02、R48-07 |
| W058 | S3 | W055 | 阅读头像 · 5 | CastAvatarCache.sizeOf 以实际分配字节计费，按显示边界预采样，只断开缓存引用 | 64 头像切书、复用、解码失败不回收活图。出现持续颠簸撤预热 | R48-02、R48-04 |
| W059 | S3 | W023 | 脚本图像 · 3 | JsEngine 以真实底图去重计费，句柄分别借还，重置前等编码结束 | 别名裁切、反向释放、编码取消无提前回收。停新借用、排空后撤计费改动 | R48-02、R48-05 |
| W060 | S3 | W023 | 共享浏览器 · 6 | StandardBrowserSessionTools 仅向存活且同修订的视图发布，预览退役解除引用并终结文件选择器 | 挂起后换页、同 ID 重建与晚回执无串页。先撤预览再撤发布，不另起 WebSession | R48-02、R48-03 |
| W061 | S3 | W023 | 性能记录 · 3 | PerformanceMonitor 按封口结果返回记录，服务只管用户租约与窗口，按旧 stop 身份确认 | 慢建档、撤权和服务重建不产生虚假完成。停录制、留未决证据，撤展示改动 | R48-02、R48-06 |
| W062 | S3 | W023 | 控屏资源 · 5 | VirtualDisplayRegistry 等实体释放才回槽，HostedShowerSession 与 PhoneAgent 核输入法恢复和 controlEpoch | 释放失败与晚回复不复用旧屏，不越代输入。停止新准入，排空后撤注册表变更 | R48-02、R48-05 |
| W063 | S3 | W012 | 番剧来源 · 6 | AnimeRuleEngine 隔离每次解析状态，按单源限计算预算，页面验证回调携来源与操作代 | 并发来源、旧回调、超限与取消均不污染新结果。撤界面改动并停问题来源 | R48-02、R48-03 |
| W064 | S3 | W023 | Rust 桥 · 11 | 按每个导出核异常边界，编码和数组写回区分失败与空值。独立提交校对 usage 与 JNI 上限文档。PR40-C 串接 92 的分行与首命中保留 | 正常、空值、写回失败与挂起异常结果可辨，ABI 不变。差异撤桥与对应样例，停候选 | R48-03、R48-05 |
| W065 | S3 | W023 | C++ 公共借用 · 5 | 先交 scoped_jni 获取、立即检查和一次归还契约及主机反例，终态夹具在各库接入后统一重放。先验 V41-03，W066 至 W069 接入后再收 A、I | 部分取得和提前返回均归还，未确认异常不能继续。撤消费补丁后再撤头文件 | R48-05 |
| W066 | S3 | W065 | 推理回调 · 4 | LlamaSession.withActiveCall 计在途并排空后单次释放，MNN dispatchToken 保留回调首错与主动停止差异，Kotlin 侧由 W010 合入 | 并发取消、重入、异常与正常停均只结束一次。停会话排空，成对撤 JNI 和宿主 | R48-03、R48-05 |
| W067 | S3 | W065 | QuickJS · 3 | withOpenHandle 覆盖实际调用与 jobs，关闭先拒新任务，VM 排空才 destroy，首错可见 | 执行器内关闭不自等，异常后无重复销毁。排空并整体撤引擎接线 | R48-03、R48-05 |
| W068 | S3 | W065 | 张量边界 · 5 | checkedElements 和 checkedImageLayout 先核类型、容量、步长与乘积，映射成功才访问，保留长度查询 | 边界值、映射失败与旧模型读写均无误报成功。撤布局改动，暂停未证路径 | R48-05 |
| W069 | S3 | W065 | 动画资源 · 4 | 视图按代持有登记，串行初始化、渲染与销毁，查询不创建，旧代销毁确认才交接 | GL 上下文丢失、重建与迟到销毁无跨代。停绘制后撤绑定 | R48-02、R48-05 |
| W070 | S3 | W023 | 生图 · A · 12 | NA1 仅在既有适配面复核诊断单次认领。NA2 从准备页到日志用同一语言投影，原执行器及命名空间只读。仅接 W123 的开档次序与异常边，按目录重跑集成断言 | 重建与退出无漏领、重领或错语。超出适配面即停，撤嵌入层差异 | R48-02、R48-04、R48-05 |
| W071 | S3 | W064、W066、W067、W068、W069 | 收缩集成 · 9 | check_class 补实例、接口、字段与构造器清单，按缺口补精确 consumer。W008 负责工坊 Node 回调和反射规则，S5 分开做 Nightly 与 Release 复验。27-C 持依赖例外与反例，W091 复验 | onToken、onOutput、getter 与旧记录回读都存活。撤收窄，未证不发，禁止泛增 keep | R48-04、R48-05、R48-07 |
| W072 | S4 | W023、W042 | 反馈与阅读桥 · A · 11 | canEmitHaptic 复用已应用总控与活动资格。阅读桥投影减弱值和触感交集，不读宿主存储。S4 给 W073 一次确认快照 | 关闭反馈仍完成原操作，减弱位移不破坏返回。按宿主撤回调，保留协议 | R48-02、R48-04 |
| W073 | S4 | W072 | 外观根 · A · 18 | 复核 XA1 的只读根、完整指纹与 Context 包装，再按 XA2、RA2 统一实时门槛与正文弹层采样，保留传统弹层。W023 持发布，W070、W075 接模块端 | 同包不同根和失效指纹不得混读，关闭采样不增长，旧高段逐机核验。先撤采样再撤解析，不写偏好 | R48-02、R48-04 |
| W074 | S4 | W073 | 阅读交互 · A · 20 | RA3 按第六章四项合并。PlayerProgressSlider 公开范围、调整和受限状态。shelfProjection 以当前 Pager 与组 ID 派生 | 仅可用动作可调整，分组与门禁不串，字号扩大仍可达。撤布局和缓存，保留原回调 | R48-02、R48-04 |
| W075 | S4 | W028、W073 | 工坊入口 · A · 17 | 重核 WA1 真实 tag 与 WA2 首发，再处理 WA4/WA5 五项。workshopText 用原始语言解析本地资源，取消构建与返回分开。上游需求只交 W028 | 加载不冒充空项目，切语、回调、构建、签名与向导逐个验。撤自有适配和词条，不改壳 | R48-02、R48-04 |
| W076 | S4 | W073 | D 控件复核 · 4 | G01-01 先复跑 Dsh 既有滑杆断言，仅有残差才改设置页。九项交叉只补验收记录，无跨单写权 | 另一个未授权控件应被拒。无残差零产品差异，误判撤新增规则 | R48-02 |
| W077 | S4 | W023 | 救援呈现 · 3 | DataRecoveryViewModel 以来源、查询代和失败类型投影，Activity 接线交 W023 | 重试时旧结果不夺新提示，未完成恢复不可放开。撤展示，不触碰存储屏障 | R48-02、R48-06 |
| W078 | S4 | W073 | Shell 路由 · 14 | KiyoriSheetNavigator 只让栈顶详情消费。AppContent 保留页受前台资格约束，Shell 同步最小路由与来源，W052 接壳文件 | 进入帧、预测取消、重建与旧链接每次只退一层，后台零消费。撤导航投影，保留旧路由 | R48-02、R48-05 |
| W079 | S4 | W078 | 窗口与输入 · 13 | 按导航已消费高度算 IME 差量。W052 接主聊天。脚本末行和符号栏共同避让，抽屉按安全区。实测 Agent 装饰宽度与浏览器末排 | 横屏、挖孔、RTL、硬软键盘不双扣不遮挡。逐窗口撤边距策略 | R48-02 |
| W080 | S4 | W078 | 文件双栏 · 5 | FileManagerDualPane 将活动栏和目标提示都映射到逻辑侧，原会话与选择身份保持 | RTL 双向拖动、窄屏换栏时目标提示与实际一致。撤提示映射，不改会话 | R48-02 |
| W081 | S4 | W053、W078 | 文档工具 · 2 | DocumentOfficeChrome 六操作按实测宽度流式排布，颜色具名、笔宽只公开一次当前值，测试交 W084 汇集 | 大字短高逐项触达，读屏值与引擎一致。撤布局与语义改动，不改变文档 | R48-02、R48-07 |
| W082 | S4 | W027、W073 | 题库呈现 · 6 | 复算三组文本对比，实测五动作触控边界。outlineRows 在同一列表按 occurrenceId 生成可见行并保持定位 | 短高可滚到末项，触控不重叠，跳题与原序一致。撤虚拟化和布局，不写练习状态 | R48-02、R48-06 |
| W083 | S4 | W034、W073 | 剪辑时间轴 · 4 | 绘制和手势共用时间映射，横屏先留轨道操作高度。staticTargets 随轨道修订，播放头实时参与最近点决议 | 正反方向同点命中，等距取早，缩放与编辑后无陈旧吸附。撤缓存，不改工程协议 | R48-02、R48-06 |
| W084 | S4 | W078 | 可访问性 · 13 | ConversationWorkbench 补名称与勾选，变更页拆热区与缩放语义。InteractionAccessibilityTest 汇收 W081 断言 | 逐项读屏、最小 48dp、焦点与单击次数可核。误判撤过宽规则，保留有效语义 | R48-02 |
| W085 | S4 | W073 | 消息绘制 · 10 | ChatBubbleMaterial 成对计算前景背景。Markdown 缓存键包含正文、子节点、类型、字号、字距和样式。14-G 收 94 的导航差量 | 同长度换文、动态壁纸、放大、选区与朗读分别正确。先撤缓存加速，保留失效条件 | R48-02 |
| W086 | S4 | W073 | 设置选择器 · 3 | ThemeSettingsChatTab 为本次选择保存最小目标与请求身份，回调验证后才交偏好所有者 | 重建或换目标后迟到结果无写入。撤恢复接线，已保存配置原样保留 | R48-02、R48-06 |
| W087 | S4 | W073 | 本地化 · 38 | 首启按键核语言，五套差集分批审批。题库、剪辑、图片键和 plural 按语义分片，阅读导出用自身 Context。W075 单接工坊 | 限定符、参数、复数、读屏和切语核准，未审词条不得复制默认值填平。按键与调用成对撤 | R48-02、R48-04、R48-08 |
| W088 | S5 | W024、W048、W029 | 能力接口 · 16 | 先冻结 FrozenInferenceInput 与额度投影只读形状，再把 CodexEngineAdapter 的结算改为显式端口。W022 持 LocalEngineLinkStore，W029 持装配 | 额度读取不清连接，结算失败可辨且不重发。按消费者到端口撤回，不创第二 owner | R48-02、R48-03、R48-05 |
| W089 | S5 | W022、W024、W027、W088 | 架构边界 · B · 12 | 先复核 B 两组消费与导入边。恢复与题库只在原持有人处拆投影。环境提交仍归原 coordinator，W078 接页面。独立验行为后才核差量 | 并发答题、暂停和部分提交不变，旧锁不批更。撤投影或规则，保留原行为、基线和旧证据 | R48-02、R48-06、R48-08 |
| W090 | S5 | W024、W025、W071 | 构建实验 · 16 | 先锁阅读套件身份和 XML 再延迟分类，原脚本交 W025。01-F 类型化任务和 Room 处理器分开，两次宿主接线只交 W024 | 同环境冷热配对，测试类、schema、UID 或产物不等价先撤实验。保留原 kapt 与分池入口 | R48-04、R48-05、R48-06 |
| W091 | S5 | W015、W071、W089 | 离线终包 · E · 10 | 复核 E2 的图标规则与当前包摘要。E1 的服务、采样、壳重组由 W051、W073、W052 供同机证据。按来源生成保留清单，核 16 KiB 两层。补 26-E 路径断言、38-B 输入手册及文本自测。V26-06 仅盘点启用时验 | 不结转旧空隙，能力、签名、资源、加载或回读不等价即撤试验。保留原资产与锁，无删除权 | R48-05、R48-07 |
| W092 | S4 | W072 | 阅读选区 · 51 · 12 | 净化文本同时输出原串偏移，切题与搜索复用。重定位逐合法边界枚举，最高分并列即停 | 跨锚点拒写，重叠同分不自动选。撤映射和新定位，旧标记原样留存 | R48-04、R48-06 |
| W093 | S3 | W055 | 翻页提交 · 52 · 8 | 冻结手势起点、原窗和待提交帧，重排先废票，再由 W072、W073 接显示 | 中断不翻页，完成只推进一页。退绘制再退判定，清待提交方向 | R48-02、R48-04 |
| W094 | S2 | W025 | 本地书源 · 53 · 27 | 按书键与完整条目建暂存。缩短顺移、增长逆移，验全长再换源，释放旧解析器 | 短读、末章、跨资源锚和失败重导分别重开，错即停发布保原书 | R48-04、R48-06 |
| W095 | S2 | W025 | 书源解析 · 54 · 8 | 各对象逐段解释，按响应基址束缚续页。隔离变量后顺序归并，全文通过才提交标题 | 关闭保存、跨章跳转不污染原章，撤归并和提交改动 | R48-03、R48-04 |
| W096 | S2 | W094 | 离线缓存 · 55 · 22 | 登记章任务身份和暂停孔，正文、显式图片按实件确认。清理前停止领取并排空 | 空文件不命中，迟到不覆盖，撤任务接线，保离线件和未决项 | R48-02、R48-04、R48-07 |
| W097 | S2 | W025 | 进度同步 · 56 · 15 | 区分远端缺项、失败、旧版，按书键和授权修订确认选择，带条件回写再回读 | 拉取不得反向覆盖，换书拒旧，撤界面后撤传输，留已确认位置 | R48-03、R48-04、R48-06 |
| W098 | S2 | W025 | 订阅事务 · 57 · 29 | 按来源重建导入选择。改键先验占用再原子提交，按三元键去重并收紧已读更新 | 插入冲突或换页不串源，保留旧列表，逆撤状态与解析 | R48-02、R48-04、R48-06 |
| W099 | S2 | W097 | 漫画会话 · 58 · 19 | 缺显式键即拒，卷和双页分开定位，确认页驱动进度，重载先排空旧任务 | 坏卷不改最近书，失败刷新不写旧页，撤自动提交保确认位置 | R48-02、R48-04、R48-06 |
| W100 | S2 | W099 | 漫画翻译 · 59 · 16 | 冻结源、模型和词表版本再 OCR，贴图核同代，清理同时撤屏幕与磁盘引用 | 并发学习后旧草稿不删新增词，停回写再撤缓存接线 | R48-02、R48-04、R48-07 |
| W101 | S3 | W049、W055、W128 | 朗读与试音 · 60 · 21 | 冻结音色和原文区间，播放时钟校正变速。合成键含修订，关末个等待者再摘锁 | 热冷双跑、离线复播核字节，错即停播撤消费端，原缓存不删 | R48-02、R48-04、R48-07 |
| W102 | S2 | W030 | 归档交付 · 61 · 6 | 61A 的仓储差量交 W030，MessageDao 只读，夹具按文件表。先锁归档资格、事务还原，再按新建证明收导出 | 同秒并发各自可读，异常只收本次新件，撤批量调用留逐项回执 | R48-02、R48-06 |
| W103 | S2 | W020、W132 | 附件准备 · 62 · 12 | 入口冻结附件和目标，逐件核工具成功、读取与转换。群与模型接线只消费已确认载荷 | 拒读保原展示，失败不空发，逆撤调用端与准备器，未知不重发 | R48-02、R48-03 |
| W104 | S2 | W020、W030 | 角色切换 · 63 · 14 | 区分内部绑定与外部切换。激活复核目录和群资格，按同版快照准入，清理查跨库引用 | 空群、同名歧义均不猜，撤清理与接线，保原绑定 | R48-02、R48-03、R48-06 |
| W105 | S2 | W020 | 模型调度 · 64 · 17 | 排队只预约并发，在真实放行窗口扣额，租约持同代模型配置，退出还回原代 | 跨窗与取消无双扣，先关准入排空再撤调度，保配置 | R48-02、R48-03 |
| W106 | S2 | W105 | 用量计价 · 65 · 9 | 总量和分桶分源校验，覆盖含零，冻结计价对象再同批发布，读端订阅请求变动 | 零价、推理越界、跨窗独验，撤投影与本批归并，保旧账 | R48-02、R48-05、R48-06 |
| W107 | S2 | W020 | 托管搜索 · 66 · 10 | 按动作关联证据，先保结构再裁预览。投影按目标选择，重放共用同一检查 | 双查询无误拒，诊断地址不充证据。撤消费变更，不改协议名 | R48-03、R48-05 |
| W108 | S2 | W026、W030 | 记忆写入 · 67 · 8 | 只对提示覆盖段推进游标，按提案状态领取，复核空间和来源，持久确认后才清队 | 勾选集超缓存仍逐项结算，异常不丢行，停调度保治理原件 | R48-02、R48-06 |
| W109 | S2 | W026 | 记忆读取 · 68 · 5 | 图与文本取同一查询时点，逐贡献源验可见，统一规范化，分页不改变边集 | 晚建边不可穿越，空词不转浏览。退消费端保 UID 与旧行 | R48-02、R48-06 |
| W110 | S2 | W030 | 工具结果 · 69 · 8 | 按执行、Room 交账、审计拆定态，先区分未决与拒绝，再给展示及重放投影 | 中断不补结果、不二次执行。停受影响批次，原日志和账本保留 | R48-03、R48-05、R48-06 |
| W111 | S2 | W029、W030、W104 | 摘要续发 · 70 · 8 | 核摘要左边界与当前监听身份，严格读成功才准续发，重试按整份输入快照消费 | 空读和迟到回执不放行，撤三个入口的消费者，保历史和关联键 | R48-02、R48-03、R48-06 |
| W112 | S2 | W036 | 工作流执行 · 71 · 6 | 先扩活动图夹具再接执行器，分业务结果和诊断。W036 供互斥与有效计划对账后才接初始化 | 未选分支零调用，重启不重排等价任务。停新触发并排空，不重放 | R48-02、R48-03、R48-06 |
| W113 | S2 | W039 | 工具包目录 · 72 · 10 | 统一名称比较和虚拟依赖，完整同代目录一次发布，移除前核反依赖，重扫撤失效脚本 | 暂败保启用意愿，旧调用不得重获资格。撤新读端再撤目录接线 | R48-02、R48-05、R48-06 |
| W114 | S1 | W003 | 钩子契约 · 73 · 22 | S1 仅交 73-A 最终替换给外层。S3 W039、W113、W059 共用单调截止交齐再接取消、重放及编辑确认 | 普通和排队各收一次改写，阻断零投递。撤消费者再撤截止，保 JS 协议 | R48-02、R48-03、R48-05 |
| W115 | S2 | W039 | MCP 会话 · 74 · 10 | 按稳定登记键和当前提交配置复核，原子替换目录，连接与调用按同代交接 | 禁用后迟到不登记，撤旧租约后才退接线，禁止复用失权连接 | R48-02、R48-03、R48-05 |
| W116 | S2 | W039 | 市场安装 · 75 · 27 | 版本、标记和缓存共用选择。先验旧件归属和各根清单，再分报安装与通知 | 通知失败不得重装，切页不串版，暂停新安装，保留已确认目录 | R48-02、R48-05、R48-07 |
| W117 | S2 | W132 | 工作区编辑 · 76 · 13 | 冻结基线和撤销前像，保存先核原件再回读落地字节，只清同代草稿，离页验未存 | 并发外改拒覆盖，坏归档拒恢复。撤 UI 接入保草稿和原件 | R48-02、R48-03、R48-06 |
| W118 | S2 | W012 | 用户脚本 · 77 · 12 | 拆版本检查与完整正文验证。按修订串行提交，更新同步视图后再通知，卸载撤资格 | 仅头部不可替换，旧通知不可发布。停新安装保原版 | R48-02、R48-03、R48-05 |
| W119 | S2 | W003 | 书签导入 · 78 · 7 | 同序候选只按稳定键决胜，导入计划逐项核实写差量，回写时间退出比较 | 重复导入仍命中原条，拒绝歧义批，撤排序保原档 | R48-02、R48-06 |
| W120 | S2 | W003 | 办公回搬 · 79 · 12 | 先核源和目标别名，逐件记已发布，保全文引用。合并重映书签和引用，范围显式验限 | 中断按实件交接，空选不全选。停后续回搬保输入和已交件 | R48-03、R48-05、R48-07 |
| W121 | S2 | W020 | 外部回合 · 80 · 6 | 补写绑定唤醒对象，取消或未启动也收回租约，超时保留原受理观察者 | 迟到可交接且零重发，停消费者，保留未知状态与原回执 | R48-02、R48-03 |
| W122 | S2 | W003 | 模型交付 · 81 · 12 | Nightmare 三单仅造隔离夹具交原维护方。自有导入分验目录、登记、切根与断点身份 | 空读耗尽即停，旧件与部分搬移保留。撤接线不改原执行器或存储 | R48-04、R48-07 |
| W123 | S2 | W003 | 生图诊断 · 82 · 9 | 先供会话记录身份，W070 在求值前接开档，取消 join 后封口。旧画布签名另核 | 异常归本次，后任务不续旧档。撤适配后撤记录变动，保原日志 | R48-02、R48-04、R48-07 |
| W124 | S1 | W003 | 形象生命周期 · 83 · 26 | S1 先去诊断正文与解析键。S3 接 W069 借用证据，按选择修订和共享目录验换模 | 不完整解码零覆盖，同型切换重绑，先退挂载再退存储，禁恢复明文 | R48-02、R48-05、R48-07 |
| W125 | S2 | W003 | 曲库提交 · 84 · 16 | 创建回执携目标，按预览版本合并，分缺字段与坏字段，落盘确认后报告 | 坏记录不缩表，重开可读，撤导入端保原库与本地源 | R48-02、R48-06、R48-07 |
| W126 | S3 | W042 | 轨道与弹幕 · 85 · 11 | 轨道操作共用代际，时钟跟确认落点，偏好写入同守键数上限 | 迟到选择不改轨，边界删除可重读。停新请求退投影，保账本 | R48-02、R48-06 |
| W127 | S3 | W042 | 视频目录 · 86 · 16 | 投稿与页联合定位，分集按稳定键，账号换代撤销旧导航快照 | 切账号返回不见旧详情，撤消费端保原账号和播放器 | R48-02、R48-06 |
| W128 | S1 | W003 | 语音目标 · 87 · 17 | S1 先分默认、固定 ID 与合法别名。S3 W050 同验暂停、尾句、租约和传输容器 | 固定目标失效零创建，坏流不报完成，先撤回环再撤解析，禁改投 | R48-02、R48-03、R48-07 |
| W129 | S2 | W020、W103、W128 | 语音交接 · 88 · 4 | 从录音到受理冻结会话身份，等待后复核意愿，尾音窗口统一终帧资格 | 离场拒旧，未受理保文本。撤浮层消费者，再退请求边界 | R48-02、R48-03 |
| W130 | S1 | W011 | 代理退出 · 89 · 5 | S1 先核退出证明，S3 将异常、取消也纳入唤醒和释放结果，核心退出后才能复用目录 | 配置失败无悬等，旧代只还本代，无法确认即禁新开，保现有显式路由 | R48-02、R48-03 |
| W131 | S2 | W003 | 文档写回 · 90 · 12 | 先分另存基线和原件，笔迹做可恢复回读。S3 经 W053 统一可见页与导出回执 | 半件不发布，写错不离开，撤显示接线，保未确认副本 | R48-02、R48-06、R48-07 |
| W132 | S1 | W003 | 文本编辑 · 91 · 15 | S1 91-A 提供严格字节读，W012 单接。S2 绑定提供者，暂存前后都复比原件 | 合法 BOM 与分隔符不变，坏字节或同长竞争零覆盖。停条件写保原件 | R48-03、R48-06 |
| W133 | S3 | W064、W132 | 检索回读 · 92 · 4 | 检索与回读统一行界，先留首命中预算，扩读维持选择顺序和命中元数据 | 单 CR 与长首行反查一致。先撤投影再撤算法，JNI 描述符不动 | R48-03、R48-05 |
| W134 | S4 | W078 | 权限呈现 · 93 · 10 | 连接、刷新和返回共用请求代，一次发布权限与能力，首启和设置复用已有来源。06-B 单写权限文件 | 逆序返回不覆新，撤页面接线，保集中权限流程 | R48-02、R48-05 |
| W135 | S2 | W030、W104 | 历史窗口 · 94 · 12 | 同时间组整取，按行定位。窗口与双边界同步提交，跟随重读最新意愿，失败结束等待 | 失败保原窗，快速切换拒旧，撤调用与投影，保历史和选择 | R48-02、R48-06 |
| W136 | S3 | W020 | 回答卡片 · 95 · 14 | 确认偏好后才挂载，提交后更新缓存。字面与未闭合状态贯穿投影，保数字精度 | 失败写不换代，未闭合不执行，撤显示端保原消息和审计 | R48-02、R48-03、R48-05 |

<a id="groups"></a>

### 逐组签收

同一行的 V 是取样入口。旧组沿 50 同单同篇的用例池核全部分支，新组按原文 V 明提 F 取回，95 按其第 5 章对应。第 7 章另列整单联验。位置列是证据，不直接赋权。协作列含证据相交或提供接口的持有人，仅在锁表所准许的文件和用途上接入。

| 主组 | 级别 | 主单 | 原 F | 改造与签收重点 | 协作或别名 | 原始定位，只读 |
| --- | --- | --- | --- | --- | --- | --- |
| G001 | P1 | W008 | F01-01 | 构建逻辑注入根路径并同步适配生成器。验 V01-01、V01-02、V01-03、V01-04 | W014 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateShellStringsTask.kt:34`、`tools/webtoapp/configure_build.py:61` |
| G002 | P1 | W008 | F01-02 | 原生同步任务逐 ABI 校验候选唯一性。验 V01-01、V01-02、V01-03、V01-04 | W014 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:38`、`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/SyncNativeExecutableJniLibsTask.kt:58` |
| G003 | P1 | W008 | F01-03 | 工坊生成任务声明并对账输出集。验 V01-01、V01-02、V01-03、V01-04 | 无 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt:23`、`libraries/webtoapp/shell/build.gradle.kts:336` |
| G010 | P1 | W003 | F02-01 | 选测器补工具箱两跳消费者。验 V02-02、V02-03、V02-04 | W014 | `tools/android/select_targeted_tests.py:86` android_tests |
| G011 | P1 | W003 | F02-02 | 选测器补阅读到宿主反向测试边。验 V02-02、V02-03、V02-04 | W025 | `tools/android/select_targeted_tests.py:32` RELATED |
| G012 | P1 | W003 | F02-03 | 选测器加入两个配套模块。验 V02-02、V02-03、V02-04 | W045 | `tools/android/select_targeted_tests.py:132` select |
| G013 | P1 | W003 | F02-04 | 选测器补上游语言直达模块用例。验 V02-02、V02-03、V02-04 | W070 | `tools/android/select_targeted_tests.py:121` select |
| G014 | P1 | W009 | F02-05 | 下载测试以到达退避为取消前提。验 V02-05 | 无 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt:172` retryFuture |
| G019 | P1 | W023 | F03-01 | 偏好发布归主进程，启动准入先恢复、禁子进程回写。同一镜像未命中链，同时验无窗口进程准入。验 V03-04、V03-05、V03-08、V03-09、V03-10、V05-01、V05-08 | W022、W010、P2 F05-08 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811`；`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:362`。`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:786–811`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:362–375` |
| G020 | P1 | W023 | F03-02 | 诊断入口只读已确认的同版投影。同一窗口取值替换，同时验故障隔离和冷热首帧。验 V03-04、V03-05、V03-08、V03-09、V03-10、V04-04、V04-06、V04-07 | W077、P2 F04-05 | `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:18`；`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:570`。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:49`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:80`、`apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:19` |
| G021 | P1 | W043 | F03-03 | FFmpeg 服务将保留算法收为一次，分测首提交。验 V03-07、V03-10 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:88`；`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:799` |
| G022 | P1 | W041 | F03-04 | 播放网络观察先保释放句柄再采样。验 V03-06、V03-09、V03-10 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt:335`；`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt:179` |
| G027 | P1 | W035 | F04-01 | 图片编辑入口恢复本次返回身份。验 V04-02 | W078 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:42`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:388`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:842` |
| G028 | P1 | W042 | F04-02 | 全屏关闭按当前窗口租约比较。验 V04-03、V04-05、V04-08 | W041 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:156`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:3260` |
| G029 | P1 | W023 | F04-03 | 主题发布按完整设置修订拒旧。验 V04-04、V04-06、V04-07 | W073 | `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:64`、`apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt:278`、`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:351` |
| G030 | P1 | W042 | F04-04 | 播放根消费宿主已确认外观偏好。验 V04-03、V04-05、V04-08 | W023、W072 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:86`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:248`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerControls.kt:662` |
| G033 | P1 | W022 | F05-01 | 维护协调器证明所有进程静默后换库。验 V05-01 | W023、W010、W024、W026、W027、W034 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:109–121`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:538–546` |
| G034 | P1 | W041 | F05-02 | 播放连接按代对称解绑。验 V05-02 | W042 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:109–111`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt:650–664` |
| G035 | P1 | W043 | F05-03 | FFmpeg 确认停止后再撤目录。验 V05-03、V05-07 | W044 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:220–233`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:265–268` |
| G036 | P1 | W045 | F05-04 | 配套文件服务按编码字节限制批次。验 V05-04 | 无 | `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:24–25`、`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:38–57` |
| G037 | P1 | W046 | F05-05 | 音乐来源按提交边界禁盲重放。验 V05-05 | 无 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt:281–304` |
| G038 | P1 | W047 | F05-06 | 分享方交接前校验容量与授权。验 V05-06 | W055 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:673–681`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderHost.kt:36` |
| G039 | P1 | W043 | F05-07 | FFmpeg 客户端区分单次终态与整代死亡。验 V05-03、V05-07 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:631–654`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:777–788`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeClient.kt:210–220` |
| G043 | P1 | W077 | F06-01 | 救援查询显示代际、来源及失败。验 V06-01 | W023 | `apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt:48`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:253` |
| G044 | P1 | W038 | F06-02 | 密码库分开写入与刷新回执。验 V06-02 | 无 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:520`、`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:550` |
| G050 | P1 | W085 | F07-01 | 消息气泡成对核验实际前景与背景。验 V07-01 | W073 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:650`、`apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:169` |
| G051 | P1 | W082 | F07-02 | 题库配色复算三组文本对比。验 V07-02 | W087 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:756`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1222` |
| G056 | P1 | W079 | F08-01 | 阅读回跳窗口统一承担底部避让。验 V08-01、V08-02、V08-03、V08-04 | W052 | `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:412` ReaderHostAiChatContent |
| G057 | P1 | W079 | F08-02 | Agent 输入区扣除已消费导航高度。验 V08-01、V08-02、V08-03、V08-04 | W052 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1110` imeTranslationYPxProvider |
| G058 | P1 | W079 | F08-03 | 脚本编辑器让底部符号行可见。验 V08-01、V08-02、V08-03、V08-04 | 无 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt:226` WebSessionUserscriptEditorPage |
| G059 | P1 | W079 | F08-04 | 抽屉与栏位核对横向安全区。验 V08-01、V08-02、V08-03、V08-04 | 无 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriDraggableBottomDrawer.kt:383`、`apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:311` |
| G064 | P1 | W078 | F09-01 | 详情切换仅栈顶消费返回。验 V09-03、V09-04、V09-05 | W060 | `apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt:69–84`、`apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt:366–368` |
| G065 | P1 | W078 | F09-02 | 壳路由只使前台处理器生效。验 V09-03、V09-04、V09-05 | W052 | `apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:624–639`、`apps/android/src/main/java/com/kiyori/feature/help/screens/HelpScreen.kt:99–105` |
| G067 | P1 | W028 | F09-04 | 工坊页面回执绑定本次请求。验 V09-07、V09-08 | W075 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/PageKeyEvents.kt:126–145`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivityInit.kt:232–252` |
| G069 | P1 | W028 | F09-06 | 工坊网页壳按窗口隔离计时与步进。验 V09-07、V09-08 | W075 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewNavigation.kt:7–56` |
| G071 | P1 | W079 | F10-01 | 输入区实测模型名与装饰分配。验 V10-01、V10-06 | 无 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:803` AgentChatInputSection |
| G072 | P1 | W080 | F10-02 | 文件双栏按逻辑侧统一提示。验 V10-02、V10-10 | 无 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt:80` FileManagerDualPane |
| G073 | P1 | W081 | F10-03 | 文档段落六操作均可达。验 V10-03 | W084 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:739` DocumentOfficeToolsDrawer |
| G074 | P1 | W082 | F10-04 | 题库五项分别核对触控矩形。验 V10-04、V10-05 | W087 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1016` PracticeBottomActionBar |
| G075 | P1 | W082 | F10-05 | 题库短高下保证末项滚达。验 V10-04、V10-05 | W087 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt:1266` PracticeComfortDialog |
| G076 | P1 | W079 | F10-06 | 浏览器搜索选择器容纳键盘和末排。验 V10-01、V10-06 | 无 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt:1095` SearchEnginePanel |
| G077 | P1 | W083 | F10-07 | 剪辑时间轴统一绘制与手势方向。验 V10-07、V10-08 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:480` StudioTimelineView |
| G078 | P1 | W083 | F10-08 | 剪辑横屏保留轨道操作高度。验 V10-07、V10-08 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:564` MediaStudioScreen |
| G081 | P1 | W084 | F11-01 | 项目工作台具名并公开勾选状态。验 V11-01、V11-02、V11-04、V11-07、V11-08 | W030 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:1377` WorkbenchProjectFolderRow、2305 行 WorkbenchProjectPickerSheet |
| G082 | P1 | W084 | F11-02 | 变更页分离操作热区与缩放语义。验 V11-01、V11-02、V11-04、V11-07、V11-08 | W030 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1802` UnifiedDiffViewer |
| G083 | P1 | W074 | F11-03 | 播放器提供范围与调整动作。验 V11-03、V11-08 | 无 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/player/PlayerProgressSlider.kt:59` PlayerProgressSlider |
| G084 | P1 | W081 | F11-04 | 文档工具公开颜色与唯一笔宽状态。验 V11-04、V11-08 | W084 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1166` DocumentOfficeToolsDrawer |
| G089 | P1 | W039 | F12-01 | 包管理区分导入、刷新与脱敏详情。验 V12-01、V12-02、V12-03、V12-05 | 无 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt:512`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2593` |
| G090 | P1 | W039 | F12-02 | 历史切成员区分读取失败和真空。验 V12-01、V12-02、V12-03、V12-05 | 无 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3174`、`apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:458` |
| G091 | P1 | W039 | F12-03 | 编队复制动作只提交已读正文。验 V12-01、V12-02、V12-03、V12-05 | 无 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:1548` |
| G092 | P1 | W037 | F12-04 | 天气搜索区分部分成功和无匹配。验 V12-04 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:135`、`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:405` |
| G097 | P1 | W042 | F13-01 | PlayerSession 在发声前统一焦点准入。验 V13-01、V13-02 | W041 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:2570`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt:176` |
| G098 | P1 | W049 | F13-02 | 阅读有声书服务对称释放锁并校验续播。验 V13-03 | 无 | `libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt:252`、309、610、626、752 行 |
| G099 | P1 | W050 | F13-03 | TTS 队列明确暂停与终结。验 V13-04 | W051 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:317–345` |
| G100 | P1 | W072 | F13-04 | 宿主反馈入口服从总开关。验 V13-06、V13-08 | 无 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:943`、`apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt:156` |
| G101 | P1 | W072 | F13-05 | 阅读桥投影宿主总控。验 V13-06、V13-08 | W023 | `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:40`、`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt:902` |
| G105 | P1 | W074 | F14-01 | 书架派生值随状态与 Pager 更新。验 V14-02、V14-09 | 无 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt:449` BookshelfScreen、548 editStickySummary |
| G106 | P1 | W085 | F14-02 | Markdown 布局键含内容与样式。验 V14-03、V14-09 | 无 | `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:825` UnifiedCanvasRenderer |
| G107 | P1 | W083 | F14-03 | 时间轴按轨道修订缓存吸附点。验 V14-04、V14-09 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt:187` StudioTimelineView |
| G108 | P1 | W082 | F14-04 | 题库卡片只组合可见题号。验 V14-05、V14-09 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt:1418` CollectionOutlineView、1685 OutlineSlotGroupSection |
| G113 | P1 | W052 | F15-01 | 聊天可见期才能确认提示。验 V15-01、V15-02、V15-05、V15-06、V15-08 | W078 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:926`、`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatToastHost.kt:56–60` |
| G114 | P1 | W052 | F15-02 | 聊天审计聚合随面板可见性停采。验 V15-01、V15-02、V15-05、V15-06、V15-08 | W030 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:527–536`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:3685–3692` |
| G119 | P1 | W051 | F16-01 | 录音提供方先等任务退出再唯一关流。验 V16-01、V16-06 | W047 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:452–498`、`apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:436–466` |
| G120 | P1 | W028 | F16-02 | Node 启动取消只回收原请求。验 V16-04、V16-07 | W075 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:148–158`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:162–189` |
| G121 | P1 | W048 | F16-03、F43-09 | 宿主连接器按申请一次移交，迟到与半构造均关闭。同一开通交接，双引擎各验截止，Antigravity 加验适配构造。验 V16-02、V16-06、V43-09 | W045 | `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:418–462`、`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt:142–150`。`apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:209–248`、`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:380–462,502–506` |
| G125 | P1 | W053 | F17-01 | 打印适配器异步分页并响应取消。验 V17-02 | 无 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:53,90,190,213,257,309` |
| G126 | P1 | W054 | F17-02 | 工具网页桥拆除跨线程同步环。验 V17-03 | 无 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:152,690,1698` |
| G127 | P1 | W049 | F17-03 | 朗读切换在主线程外等服务与库。验 V17-04 | 无 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:91,111,143,185` |
| G128 | P1 | W055 | F17-04 | 阅读导入将七处读取移出界面。验 V17-05、V17-07 | 无 | `libraries/reader/app/src/main/java/io/legado/app/ui/replace/ReplaceRuleScreen.kt:152–156` |
| G129 | P1 | W056 | F17-05 | 附件池限制全读并缩短锁内路径。验 V17-06 | W023 | `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt:105–115`、`apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt:465–488,520–521` |
| G130 | P1 | W055 | F17-06 | 重启入口等待明确持久化结果。验 V17-05、V17-07 | W025 | `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt:254–268` |
| G135 | P1 | W057 | F18-01 | 合成入口按目标像素采样。验 V18-03 | W035 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt:313–338、398、418–430`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:417、439–475、1590`、`apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt:517–521` |
| G136 | P1 | W058 | F18-02 | 头像缓存按存活字节计费。验 V18-01 | 无 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastAvatarCache.kt:29、40–42、68–80`、`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastCapsuleStyleStore.kt:127–153` |
| G137 | P1 | W059 | F18-03 | 脚本图像句柄按真实底图核算与释放。验 V18-04 | 无 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt:1096–1159、1214–1217`、`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:88、1643–1644、3370–3371` |
| G142 | P1 | W057 | F18-08 | 文件识别入口先限像素再解码。验 V18-03 | W012、W051 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:523–528、570`、`apps/android/src/compatibility/java/com/ai/assistance/operit/util/OCRUtils.kt:184–205`、`libraries/reader/app/src/main/java/io/legado/app/ui/qrcode/QrCodeActivity.kt:22–25` |
| G143 | P1 | W006 | F19-01 | 弹幕设置排除未提交秘密。验 V19-01、V19-02 | 无 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt:238` |
| G144 | P1 | W086 | F19-02 | 外观选择器恢复目标身份。验 V19-03 | 无 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt:226` |
| G145 | P1 | W078 | F19-03 | Shell 保存深层路由与来源。验 V19-04 | W052 | `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt:305` |
| G146 | P1 | W020 | F19-04 | 对话草稿按会话隔离恢复。验 V19-05 | W052 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:111` |
| G147 | P1 | W036 | F19-05 | 工作流区分未提交编辑与已存节点。验 V19-06 | 无 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:785` |
| G148 | P1 | W026 | F19-06 | 记忆编辑限制保存体积并恢复入口。验 V19-07 | W022 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/dialogs/EditMemoryDialog.kt:93`、`apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchViewModel.kt:57` |
| G152 | P1 | W050 | F20-01 | TTS 中转按类型超时并校验启动配置。验 V20-02、V20-03、V20-04 | 无 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt:53–75` |
| G153 | P1 | W028 | F20-02 | 工坊服务按提升结果和预算停服。验 V20-01、V20-03、V20-04、V20-05、V20-06 | W008 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:89–110`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuildService.kt:40–54` |
| G154 | P1 | W051 | F20-03 | AI 服务仅在麦克风提升确认后录音。验 V20-01、V20-02、V20-03、V20-04、V20-09 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1660–1677` |
| G155 | P1 | W051 | F20-04 | 投屏入口等提升成功再取授权。验 V20-01、V20-02、V20-03、V20-04、V20-09 | 无 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt:52–70`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt:90–98` |
| G156 | P1 | W028 | F20-05 | 后台运行服务按终止结果撤销唤醒。验 V20-01、V20-03、V20-04、V20-05、V20-06 | 无 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/background/BackgroundRunService.kt:265–285`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationPollingService.kt:280–295`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/notification/NotificationWebSocketService.kt:343–354` |
| G157 | P1 | W028 | F20-06 | 工坊 Agent 按回合释放锁。验 V20-01、V20-03、V20-04、V20-05、V20-06 | 无 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/agent/runtime/AgentService.kt:173–184`、399–410 行 |
| G161 | P1 | W024 | F21-01 | 主库迁移先证明父子引用保全。验 V21-01、V21-02 | W022 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:770–810` MIGRATION_30_31 |
| G162 | P1 | W024 | F21-02 | 主库逐边校验 schema、默认值与异常。验 V21-01、V21-02 | W022 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91、165–219、1345–1356、1389–1399` exportSchema、旧 ALTER |
| G163 | P1 | W025 | F21-03 | 阅读库复演早期版本与所有手工边。验 V21-03、V21-04 | 无 | `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:130–133` appDb、`libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt:19–43` migrateAll |
| G164 | P1 | W025 | F21-04 | 阅读目录与书籍元数据单事务。验 V21-03、V21-04 | 无 | `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt:154–185` refreshToc、`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:1838–1855` upToc、`libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt:275–286` refreshChapterList |
| G165 | P1 | W028 | F21-05 | 工坊分类解绑与删除同事务。验 V21-05 | W075 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:1532–1546` deleteCategory、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/repository/WebAppRepository.kt:157–161` deleteCategoryWithCleanup |
| G169 | P1 | W026 | F22-01 | 记忆仓库限字段、带修订更新。验 V22-01、V22-02、V22-03 | 无 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:668–670` `rebuildDocumentChunkIndex` |
| G170 | P1 | W026 | F22-02 | 记忆检索冻结模型身份。验 V22-01、V22-02、V22-03 | 无 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2135–2143` `runSearchMemoriesWithDebug` |
| G171 | P1 | W026 | F22-03 | 对象库重开后禁止使用旧句柄。验 V22-01、V22-02、V22-03 | W022 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:59–63` `closeAll`，`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:138–145` `store` |
| G172 | P1 | W027 | F22-04 | 题库替换按代际日志恢复。验 V22-04、V22-05、V22-06 | W022 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:4161–4172` `importExternalMedicalCatalogSqlite` |
| G173 | P1 | W027 | F22-05 | 题库跨库改名共同确认。验 V22-04、V22-05、V22-06 | W022 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3381–3421` `renameFolder`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:3654–3677` `renameOrMoveCollection` |
| G174 | P1 | W027 | F22-06 | 题库向量维护以代际封口。验 V22-04、V22-05、V22-06 | W011 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:2291–2300` `closeActiveInstanceForMaintenance`，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:376–395` `buildIndex` |
| G178 | P1 | W018 | F23-01 | 备份策略按凭据用途排除并兼顾旧迁移。验 V23-01 | W022 | `apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt:51–60`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:347–355` |
| G179 | P1 | W022 | F23-02 | 主库恢复同时验证本机映射失效。验 V23-02、V23-03、V23-04、V23-05、V23-06、V23-07 | W018、W024 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt:459–463`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:616–633` |
| G180 | P1 | W022 | F23-03 | 自愈在覆盖前验证副本。验 V23-02、V23-03、V23-04、V23-05、V23-06、V23-07 | W023 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:563–578`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:1180–1193` |
| G181 | P1 | W022 | F23-04 | 恢复协调器封住域内旧代写入。验 V23-02、V23-03、V23-04、V23-05、V23-06、V23-07 | W023、W026、W027、W034 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt:75–90`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioPersistence.kt:116–169` |
| G182 | P1 | W027 | F23-05 | 题库冻结两库同代并确认关闭。验 V23-06 | W022 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:214–235`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:54–63` |
| G185 | P1 | W031 | F24-01 | 清理器只删无租约对象并报告部分失败。验 V24-01、V24-02、V24-04 | 无 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt:55–109`、`apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt:165–172` |
| G186 | P1 | W031 | F24-02 | 上传账本依身份区分附件与旁车。验 V24-01、V24-02、V24-04 | 无 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt:284–341`、`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:1181–1200` |
| G187 | P1 | W032 | F24-03 | 下载器确认删片再移除索引。验 V24-03 | W031 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2504–2528`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2640–2647`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2752–2786` |
| G188 | P1 | W031 | F24-04 | 阅读缓存按实际回收推进驱逐。验 V24-01、V24-02、V24-04 | 无 | `libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:674–697`、`libraries/reader/app/src/main/java/io/legado/app/utils/ACache.kt:740–774` |
| G192 | P1 | W011 | F25-01 | 代理管理器覆盖计划推理和题库请求。验 V25-01、V25-02 | W027 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt:54`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt:79` |
| G193 | P1 | W007 | F25-02 | 代理桥区分缺决策与合法直连。验 V25-02 | 无 | `apps/android/src/main/java/com/kiyori/platform/accounts/secure/OidcSignatures.kt:45`、`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderProxyBridge.kt:204–207` |
| G194 | P1 | W012 | F25-03 | HTTP 工具逐跳校验凭据适用范围。验 V25-03、V25-05、V25-07 | W002 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:95–101`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:405`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt:112` |
| G195 | P1 | W028 | F25-04 | 上游消费点逐个关闭非成功响应。验 V25-04 | 无 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/util/FaviconFetcher.kt:89–92` |
| G196 | P1 | W012 | F25-05 | 网络适配层衔接取消与关闭。验 V25-03、V25-05、V25-07 | W002、W007 | `libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt:65–77`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3922` |
| G199 | P1 | W028 | F26-01 | 共享包管理器核验新代再替换。验 V26-01、V26-02 | W008 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleSharedPackManager.kt:50–104`，ensurePack |
| G200 | P1 | W028 | F26-02 | 示例解包核对完整性和资源修订。验 V26-01、V26-02 | W008 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/sample/SampleProjectExtractor.kt:53–76`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/frontend/SampleProjectManager.kt:65–89`，extractSampleProject |
| G206 | P1 | W071 | F27-01 | 宿主收缩审计按名回调和访问器。验 V27-01、V27-02、V27-03、V27-04、V27-05、V27-08 | W066、W067 | `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:299`、`libraries/llama/src/main/cpp/llama_jni_stub.cpp:1156`、`libraries/mnn/src/main/cpp/mnnllmnative.cpp:183` |
| G207 | P1 | W071 | F27-02 | 工坊宿主单验 Node 回调存活。验 V27-01、V27-02、V27-03、V27-04、V27-05、V27-08 | W008 | `libraries/webtoapp/upstream/app/src/main/cpp/node_bridge.cpp:125`、`libraries/webtoapp/build.gradle.kts:34` |
| G208 | P1 | W071 | F27-03 | 宿主保护反射字段并回读旧记录。验 V27-01、V27-02、V27-03、V27-04、V27-05、V27-08 | W008 | `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/converter/Converters.kt:201`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/WebApp.kt:265` |
| G213 | P1 | W020 | F28-01 | 普通回合持久化确认后发布完成。验 V28-01、V28-03、V28-07 | W029 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2821–2853、3365–3393` |
| G214 | P1 | W029 | F28-02 | 外部回合登记与终态交接可恢复。验 V28-02、V28-03、V28-07 | W020 | `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:639–669`、`apps/android/src/main/java/com/kiyori/data/engines/EngineEntities.kt:68–69` |
| G215 | P1 | W020 | F28-03 | 聊天取消按轮拒旧并保留未知。验 V28-01、V28-03、V28-07 | W029 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:924–962、1395–1412`、`apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt:1337–1375、1470–1474` |
| G219 | P1 | W030 | F29-01 | 子智能体续聊重取本轮冻结预算。验 V29-01、V29-02、V29-03 | W020 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:967、1003、1038–1043` onExternalTurnAdmitted、monitorExternalTurn、launchExternalTurnLifecycle |
| G220 | P1 | W030 | F29-02 | 编排器显式报告审计断点。验 V29-01、V29-02、V29-03 | W020 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt:878–924、2193–2206` appendOrchestrationAudit、settleTurnOutcome |
| G221 | P1 | W030 | F29-03 | 审计分支以消息边界筛事件。验 V29-01、V29-02、V29-03 | W039 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1438–1456` inheritAuditForBranch、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt:150–157` getLastSequenceAtMessageTimestamp |
| G225 | P1 | W060 | F30-01 | 浏览器规则发布前确认视图存活。验 V30-01、V30-03、V30-07、V30-08 | 无 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3457–3484`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:4392–4421` |
| G226 | P1 | W032 | F30-02 | 下载发布与停止单点仲裁。验 V30-02、V30-05 | W031 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2475–2513`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadFiles.java:60–86` |
| G227 | P1 | W060 | F30-03 | 预览 owner 退役引用并结算选择器。验 V30-01、V30-03、V30-07、V30-08 | 无 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt:225`、`apps/android/src/main/java/com/kiyori/platform/util/WebViewRenderProcessSupport.kt:32–40`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:899–921` |
| G232 | P1 | W042 | F31-01 | 播放会话保留在途连接回执接收者。验 V31-01、V31-02 | W041 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1311` |
| G233 | P1 | W042 | F31-02 | 音乐快照按歌曲身份写进度。验 V31-01、V31-02 | 无 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1067` |
| G234 | P1 | W034 | F31-03 | 剪辑协同以修订确认整份计划。验 V31-03、V31-04 | W022 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaAiCopilotEngine.kt:302` |
| G235 | P1 | W034 | F31-04 | 剪辑工作区取消也要唯一终结。验 V31-03、V31-04 | W044 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:2379` |
| G236 | P1 | W044 | F31-05 | 媒体导出发布前核验探测结果。验 V31-04、V31-05 | W043 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt:277` |
| G238 | P1 | W035 | F31-07 | 图片编辑区分已有草稿与本次自动保存。验 V31-07、V31-08 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt:1682` |
| G239 | P1 | W035 | F31-08 | 草稿存储按原代际比较后提交。验 V31-07、V31-08 | 无 | `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageDraftStore.kt:249` |
| G240 | P1 | W057 | F31-09 | 图像渲染按峰值同时存活核算。验 V31-09 | 无 | `apps/android/src/main/java/com/kiyori/data/imageprocessing/ImageRenderPlan.kt:183` |
| G243 | P1 | W033 | F32-02 | 回收站保留未确认载荷的恢复清单。验 V32-02 | 无 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt:33–53` recycle |
| G244 | P1 | W053 | F32-03 | 文档切换确认引擎归属后解忙。验 V32-03 | 无 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:704–734` open，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:957–975` cancelLoading、closeOffice |
| G246 | P1 | W027 | F32-05 | 题库工具统一排除活动测试交集。验 V32-05、V32-06 | W022 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardQuestionBankTools.kt:879–918` get_practice_session，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankAiEngine.kt:38–90` streamStudyAnswer |
| G247 | P1 | W027 | F32-06 | 题库检索只接收最新代。验 V32-05、V32-06 | W011 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:988–1055` executeSearch |
| G248 | P1 | W037 | F32-07 | 天气仓库按同版配置读写缓存。验 V32-07 | W019 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:62–65` qweatherProvider，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/QWeatherProvider.kt:67–80` requireCredentials，`apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:633–651` fetchBundleForAi |
| G249 | P1 | W047 | F32-08 | 语音授权返回时复核配置修订。验 V32-08 | W051 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:201–205` permission，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt:787–796` 申请入口 |
| G251 | P1 | W061 | F32-10 | 性能记录以封口结果为准。验 V32-10、V32-11 | W023 | `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:256–266` closeWriter，`apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt:301–311` 样本上限分支 |
| G253 | P1 | W004 | F33-01 | 账号仓库分列本机清除与远端注销。验 V33-01 | 无 | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:329–347` 的 `logout/clearLocalSession` |
| G256 | P1 | W062 | F33-04 | 虚拟屏注册表确认实体释放。验 V33-05、V33-06 | 无 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:191–224` 的 `reserveSlot`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt:857–910` 的 `reapIdleDisplays` |
| G257 | P1 | W062 | F33-05 | 控屏会话确认输入法恢复再复用。验 V33-05、V33-06 | 无 | `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt:1109–1124` 的 `releaseLocked`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt:918–948` 的运行收尾 |
| G258 | P1 | W063 | F33-06 | 番剧规则按操作隔离解析结果。验 V33-07 | 无 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:289–306` 的 `chapters`、`apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:782–789` 与 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt:419–425` 的验证完成回调 |
| G259 | P1 | W063 | F33-07 | 番剧规则约束单源计算预算。验 V33-07 | 无 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:160–165` 的 `validateAnimeRule` 与 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt:220–235` 的 `matchesCaptchaResponse` |
| G262 | P1 | W036 | F34-01 | 工作流严格解析完整日期。验 V34-01 | 无 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:310` parseDateTime |
| G263 | P1 | W022 | F34-02 | 维护协调器以单调时钟限定排空。验 V34-02 | W023 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:271` withExclusiveMaintenance |
| G264 | P1 | W011 | F34-03 | 代理核心以单调时钟计探活。验 V34-03 | 无 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:895` launchMihomoProcess |
| G265 | P1 | W025 | F34-04 | 书架导入先验证整批输入。验 V34-04、V34-05 | 无 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt:74` importByJson |
| G266 | P1 | W025 | F34-05 | 旧书源转换逐项校验结构。验 V34-04、V34-05 | 无 | `libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt:334` toNewUrl |
| G271 | P1 | W007 | F35-01 | 阅读客户端恢复平台信任与主机名验证。验 V35-01 | 无 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:73–96` |
| G272 | P1 | W010 | F35-02 | 记忆提供方两条日志链均去标识。验 V35-02、V35-03 | W023 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt:334–335,495` |
| G273 | P1 | W010 | F35-03 | 阅读解析与模型配置限诊断字段。验 V35-02、V35-03 | W066 | `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java:130,134`、`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt:326–328` |
| G279 | P1 | W087 | F36-01 | 首启资源逐键核语言覆盖。验 V36-01、V36-02、V36-03、V36-05、V36-08 | 无 | `apps/android/src/main/res/values/strings_onboarding_redesign.xml:116–124` |
| G280 | P1 | W087 | F36-02 | 多语资源按审批等语义补齐。验 V36-01、V36-02、V36-03、V36-05、V36-08 | 无 | `apps/android/src/main/res/values/strings_subagent.xml:116` |
| G281 | P1 | W087 | F36-03 | 题库、剪辑、图片控制使用本地化资源。验 V36-01、V36-02、V36-03、V36-05、V36-08 | 无 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:261–270` |
| G282 | P1 | W075 | F36-04 | 工坊替换页补取消与后台提示。验 V36-04、V36-08 | W028 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:914–931` |
| G283 | P1 | W087 | F36-05 | 阅读导出按实际 Context 取资源。验 V36-01、V36-02、V36-03、V36-05、V36-08 | 无 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt:445,508,513,1012` |
| G287 | P1 | W015 | F37-01 | Lint 准入比较候选新增实例。验 V37-01、V37-02、V37-03、V37-04、V37-05、V37-06、V37-08 | W001、W005 | `.github/workflows/pr-check.yml:115`、`ci/README.md:163` |
| G288 | P1 | W015 | F37-02 | 基线归一保留重复次数及坐标证据。验 V37-01、V37-02、V37-03、V37-04、V37-05、V37-06、V37-08 | W001 | `ci/script/normalize_lint_baseline.py:30`、`apps/android/lint-baseline.xml:4903` |
| G289 | P1 | W015 | F37-03 | 安全诊断逐项说明用途与控制。验 V37-01、V37-02、V37-03、V37-04、V37-05、V37-06、V37-08 | W012、W059、W060 | `apps/android/src/main/res/xml/network_security_config.xml:4`、`apps/android/src/main/AndroidManifest.xml:626` |
| G290 | P1 | W015 | F37-04 | 静态持有逐项证明生命周期。验 V37-01、V37-02、V37-03、V37-04、V37-05、V37-06、V37-08 | W026、W030、W039、W052、W057、W077 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt:54`、`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:42` |
| G291 | P1 | W015 | F37-05 | 翻译豁免按来源收紧。验 V37-01、V37-02、V37-03、V37-04、V37-05、V37-06、V37-08 | W070、W087 | `libraries/nightmare/lint.xml:7`、`ci/script/check_localizations.py:17` |
| G296 | P1 | W003 | F38-01 | 工具选测器发现被改套件。验 V38-01、V38-02 | 无 | `tools/android/select_targeted_tests.py:110–119`、`tools/android/select_targeted_tests.py:141–144` |
| G302 | P1 | W088 | F39-01 | 能力层先冻结公开类型与额度职责。验 V39-01、V39-02、V39-03、V39-08、V39-10 | W022、W029 | `apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt:46` 的 BuiltInPlan.profile，`apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt:561` 的 readCodexRateLimits |
| G303 | P1 | W088 | F39-02 | 引擎以明确结算接口收尾。验 V39-01、V39-02、V39-03、V39-08、V39-10 | W029、W048 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:1873` 的 ConversationTools 转型，`apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt:152` 的 onRunSettled |
| G304 | P1 | W089 | F39-03 | 恢复边界先证明行为再更新导入锁。验 V39-01、V39-02、V39-04、V39-05、V39-06、V39-08、V39-09、V39-10 | W022、W024 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:545` 的 closeActiveInstanceForMaintenance，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1402` 的 CURRENT_SCHEMA_VERSION |
| G305 | P1 | W089 | F39-04 | 环境设置仅拆投影，保留提交 owner。验 V39-01、V39-02、V39-04、V39-05、V39-06、V39-08、V39-09、V39-10 | W078、W026 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt:290` 的 commitDualStoreEnvironmentEdits，`apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt:132` 的 viewModel |
| G306 | P1 | W089 | F39-05 | 题库按事务与发布边界拆分。验 V39-01、V39-02、V39-04、V39-05、V39-06、V39-08、V39-09、V39-10 | W020、W027、W087 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1958` 的 applyAnswerInsideTransaction，`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2637` 的 persistStreamingSnapshot |
| G310 | P1 | W064 | F40-01 | Rust 导出入口逐个验证异常边界。验 V40-02、V40-03、V40-04、V40-05、V40-08 | 无 | `crates/kiyori_search_jni/src/lib.rs:23`、`crates/kiyori_runtime_jni/src/lib.rs:309` |
| G311 | P1 | W064 | F40-02 | JNI 写回与编码失败保持可辨。验 V40-02、V40-03、V40-04、V40-05、V40-08 | 无 | `crates/kiyori_search_jni/src/lib.rs:195`、`crates/kiyori_runtime_jni/src/anima.rs:29`、`crates/kiyori_runtime_jni/src/lib.rs:201` |
| G318 | P1 | W066 | F41-01 | 推理桥分开回调异常与主动停止。验 V41-01、V41-02、V41-03 | W010、W065 | `libraries/llama/src/main/cpp/llama_jni_stub.cpp:1335–1349、1379`，`libraries/mnn/src/main/cpp/mnnllmnative.cpp:680–693、807、915–928、1042` |
| G319 | P1 | W066 | F41-02 | 会话回收等待在途租约。验 V41-01、V41-02、V41-03 | W065 | `libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt:67–79、176–186`，`libraries/llama/src/main/cpp/llama_jni_stub.cpp:788–812` |
| G320 | P1 | W067 | F41-03 | 脚本桥按异常和在途调用收尾。验 V41-02、V41-03、V41-06 | W065 | `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:765–770、787–803、821–842`，`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt:115–133` |
| G321 | P1 | W068 | F41-04 | 推理桥核容量及映射成功。验 V41-04 | W065 | `libraries/mnn/src/main/cpp/mnnnetnative.cpp:215–240、345–392、402–449`，`libraries/mnn/src/main/cpp/mnnmodulennative.cpp:240–250、272–282` |
| G322 | P1 | W069 | F41-05 | 动画实例按代释放登记。验 V41-05、V41-10 | W065 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:41–56、179–187`，`libraries/dragonbones/cpp/JniBridge.cpp:63–69、366–372` |
| G327 | P1 | W005 | F42-01 | 扩展同步隔离测试输出与正式目录。验 V42-02、V42-03 | W001、W016 | `tools/example_packages/sync_example_packages.py:852`、`.github/workflows/pr-check.yml:342` |
| G328 | P1 | W016 | F42-02 | 绘图扩展限错误输出字段。验 V42-04、V42-05、V42-07、V42-08 | W005 | `extensions/xai_draw.ts:718`、`extensions/github/src/github/api.ts:78` |
| G329 | P1 | W016 | F42-03 | 消息扩展按协议确认成功。验 V42-04、V42-05、V42-07、V42-08 | W005 | `extensions/qqbot/src/shared/qqbot_openapi.ts:24–30`、`extensions/qqbot/src/shared/qqbot_runtime.ts:444` |
| G330 | P1 | W016 | F42-04 | 绘图提交显式界定重试边界。验 V42-04、V42-05、V42-07、V42-08 | W005 | `extensions/nanobanana_draw.ts:44–49`、`extensions/remote_kiyori/src/packages/remote_kiyori.ts:365–373` |
| G334 | P1 | W021 | F43-01 | 网页聊天区分未提交和受理未知。验 V43-01、V43-02、V43-03 | W020 | `apps/web-chat/src/ui/features/chat/util/chatApi.ts:452–465,589`、`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1449–1479` |
| G335 | P1 | W021 | F43-02 | 请求按会话结算拒绝帧。验 V43-01、V43-02、V43-03 | W020 | `apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1352–1364,1398–1436,2078–2117` |
| G336 | P1 | W021 | F43-03 | 上传回包校验身份后才就绪。验 V43-01、V43-02、V43-03 | W031 | `apps/web-chat/src/ui/features/chat/util/chatApi.ts:61–85,427–438`、`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1671–1696,1854–1866,1901–1917` |
| G337 | P1 | W017 | F43-04 | 网页卡片统一内容渲染约束。验 V43-04 | 无 | `apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx:354–361,387–388` |
| G341 | P1 | W045 | F43-08 | 配套监督器确认退出后放行。验 V43-08 | W048 | `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/ProcessSupervisor.kt:153–203`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:596–615` |
| G344 | P1 | W040 | F43-12 | 配套身份存储串行读写并区分失败。验 V43-12 | W048 | `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt:28–56,96–111`、`apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySessionService.kt:304–325` |
| G345 | P0 | W001 | F44-01 | CI 先准备固定终端输入再执行强制检查。验 V44-01、V44-04 | W014 | `.github/workflows/pr-check.yml:36,63,127,235`、`.github/workflows/android-build.yml:112,123,136` |
| G346 | P1 | W013 | F44-02 | 依赖准备先核摘要，分区暂存后替换。验 V44-02 | W001 | `ci/script/prepare_android_dependencies.py:19–28,102–110,141–159`、`ci/script/download_android_dependencies.sh:19,32–40` |
| G347 | P1 | W014 | F44-03 | CI 选择器对齐 launcher 事件。验 V44-03、V44-04、V44-05、V44-06 | W001 | `ci/script/pr_check.py:42–98`、`apps/android/build.gradle.kts:1313–1325,1340–1349` |
| G348 | P1 | W014 | F44-04 | 手工构建先审计成功再允许上传。验 V44-03、V44-04、V44-05、V44-06 | W001 | `.github/workflows/android-build.yml:9–16,318–341,374–384` |
| G349 | P1 | W014 | F44-05 | 门禁由可信基准判断新增与语义变化。验 V44-03、V44-04、V44-05、V44-06 | W001、W015 | `.github/workflows/pr-check.yml:69–71,112–115,137–144`、`ci/script/check_localizations.py:393–431` |
| G350 | P1 | W014 | F44-06 | Node 选测以同份清单证明覆盖。验 V44-03、V44-04、V44-05、V44-06 | W001、W005 | `.github/workflows/pr-check.yml:298–342`、`.github/workflows/android-build.yml:251–281`、`package.json:17–19` |
| G355 | P1 | W019 | F45-01 | 产物契约复核目录联动。验 V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12 | W033 | `docs/doc-src/contracts/artifact_storage.md:14` |
| G356 | P1 | W019 | F45-02 | 产品壳契约按实际迁移条件修订。验 V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12 | W078 | `docs/doc-src/contracts/product_shell.md:113` |
| G357 | P1 | W019 | F45-03 | 入门指南核对权限和审批。验 V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12 | W030 | `docs/user-guide/getting_started.md:228` |
| G358 | P1 | W019 | F45-04 | 设置指南按当前层级定位。验 V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12 | W078 | `docs/doc-src/contracts/product_shell.md:142` |
| G359 | P1 | W019 | F45-05 | 账号契约区分本地操作与准入。验 V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12 | W004 | `docs/user-guide/kiyori_account.md:21` |
| G360 | P1 | W019 | F45-06 | 工具指南核实实际入口与提示。验 V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12 | W037 | `docs/user-guide/toolbox.md:270` |
| G361 | P1 | W019 | F45-07 | 扩展指南说明清理范围。验 V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12 | W005 | `docs/user-guide/extensions.md:27` |
| G362 | P1 | W019 | F45-08 | 搜索契约记录端点与失败语义。验 V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12 | W011 | `docs/doc-src/architecture/deepseek_web_search.md:31` |
| G372 | P1 | W092 | F51-01 | 检索命中回映净化后的目标区间。验 V51-01、V51-08 | W072 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt:263-278,292-307` searchChapter，`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcher.kt:30-43,72-96` find，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1256-1279` resolveSearchNavigation |
| G373 | P1 | W092 | F51-02 | 切段保留原串边界与映射。验 V51-02 | W072 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentation.kt:10-36` blocks 与 split，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1253-1276` searchTitle |
| G375 | P1 | W092 | F51-04 | 跨正文锚点拒绝有损保存。验 V51-04 | W072、W093 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1270-1291` 选区拖动，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:619-635,2103-2110,2135-2146` composeSelectionBookmark |
| G376 | P1 | W092 | F51-05 | 重叠候选也计入歧义。验 V51-05 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCase.kt:12-30` locate，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookmarkNavigateDelegate.kt:71-80,100-108` |
| G379 | P1 | W093 | F52-01 | 提交时校验手势与原窗。验 V52-01、V52-02、V52-06 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:350-374,517-530,557-558,861-879,1031-1049` |
| G380 | P1 | W093 | F52-02 | 相对冻结起点结算。验 V52-03 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:543-558,899-925,953-965,1021-1031,1083-1087,1379-1392,1540-1556` |
| G383 | P1 | W094 | F53-01 | 收缩顺向搬移并核字节数。验 V53-01 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:254-264,287-345` saveToLocalTxt |
| G384 | P1 | W094 | F53-02 | 解包按完整条目核目标与暂存。验 V53-02 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:420-439,586-621` importArchiveFile、saveBookFile |
| G385 | P1 | W094 | F53-03 | 以书籍身份确认迁移占用。验 V53-03 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/import/local/ImportBookViewModel.kt:193-204,613-626` uiState、`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt:36-51` findAndRebind |
| G386 | P1 | W094 | F53-04 | 边界耗尽清余量。验 V53-04 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:376-399,403-453` analyze |
| G387 | P1 | W094 | F53-05 | 读取循环核全窗覆盖。验 V53-05 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt:118-152` getContent |
| G388 | P1 | W094 | F53-06 | 末章允许合法文件末端。验 V53-06 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF8Book.kt:119-135` getTextByHref、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:250-273` getContentKF8 |
| G389 | P1 | W094 | F53-07 | 片段仅裁所属资源。验 V53-07 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:127-161,411-417` getContent、parseMenu |
| G390 | P1 | W094 | F53-08 | 拒绝将解析错误写入 EPUB 缓存。验 V53-08 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:185-217` getContent、`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:883-901` getContent |
| G391 | P1 | W094 | F53-09 | 重导前释放旧解析实例。验 V53-09 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt:17-24,53-59` getUFile、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt:33-40,68-76` getPFile、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt:36-45,87-100` getEFile、`libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt:40-47,88-94` getMFile |
| G394 | P1 | W095 | F54-01 | 三类对象逐段求值。验 V54-01、V54-02 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:210-238,314-335,553-562` getStringList、getString |
| G395 | P1 | W095 | F54-02 | 逐页采纳实际响应基址。验 V54-03 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:74-92,113-117,196-212,232-238` analyzeChapterList |
| G396 | P1 | W095 | F54-03 | 以首页和章界约束后继页。验 V54-05 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:77-98,119-142,252-263` analyzeContent |
| G397 | P1 | W095 | F54-04 | 全文验收后按意愿提交标题。验 V54-06 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:165-195,204-209` 标题提交，`libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt:222-231` checkBook |
| G398 | P1 | W095 | F54-05 | 按章键恢复并刷新派生变量。验 V54-04 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt:287-300` preserveChapterMetadata，`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookChapter.kt:30-34,67-79,168-171` getFileName |
| G399 | P1 | W095 | F54-06 | 隔离各页写入再顺序归并。验 V54-07 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt:121-145,226-234` 并发解析，`libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt:801-806` put |
| G404 | P1 | W096 | F55-03 | 登记首代并封住迟到写。验 V55-03、V55-11 | W055 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:237-261,285-312,365-411` flushPendingAdmissionsIntoModels、isCurrent；`libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt:503-512` pauseAllFromService |
| G405 | P1 | W096 | F55-04 | 分开保留用户暂停。验 V55-04 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:290-321,445-462` addRequest、pauseDownload |
| G406 | P1 | W096 | F55-05 | 逐章计退避并重算存活。验 V55-05 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:356-417,565-597,645-654` onPreError、onFinally |
| G407 | P1 | W096 | F55-06 | 按执行身份原子挂接。验 V55-06 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt:394-403,655-664,758-767,792-821` onCancel、downloadAwait |
| G408 | P1 | W096 | F55-07 | 按离线正文与显式图片实物判齐。验 V55-07 | W094 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:670-714` isChapterFullyCached；`libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt:371-379,768-792,883-903` hasContent、getContent |
| G409 | P1 | W096 | F55-08 | 写者退出再撤缓存。验 V55-08 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt:798-808` deleteBookCache；`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ChangeBookSourceUseCase.kt:102-119` changeTo；`libraries/reader/app/src/main/java/io/legado/app/domain/usecase/DeleteBooksUseCase.kt:13-25` execute |
| G410 | P1 | W096 | F55-09 | 限定所属文件并核占用。验 V55-09 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt:62-90,193-228` deleteOrphanedChapters |
| G412 | P1 | W097 | F56-01 | 以远端值判进度。验 V56-01 | W072 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1162-1166,1005-1006` MenuGetProgress，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2664-2668` SyncBookProgress |
| G413 | P1 | W097 | F56-02 | 分列无记录、故障与旧进度。验 V56-02 | W025、W099 | `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:428-446` getBookProgress，`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:878-893` syncProgress，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:228-245` syncOrUpload |
| G414 | P1 | W097 | F56-03 | 消费前重核授权修订。验 V56-03 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:111-163,173-180,394-400,428-432` upConfig 与 ensureConfigured |
| G415 | P1 | W097 | F56-04 | 回读正文与书籍身份。验 V56-04 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:410-416,457-475` getProgressFileName 与 downloadAllBookProgress，`libraries/reader/app/src/main/java/io/legado/app/data/entities/BookProgress.kt:3-19` |
| G416 | P1 | W097 | F56-05 | 跨等待复核当前书与选择。验 V56-05 | W025、W094 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:305-320` syncBookProgress，`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1127-1134,1778-1781`，`libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:743-756,844-852` |
| G417 | P1 | W097 | F56-06 | 限定进度字段和旧版本。验 V56-06、V56-11 | W094 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt:328-332` uploadBookProgress，`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:457-475`，`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:857-858,914-915` |
| G418 | P1 | W097 | F56-07 | 提交带远端前置条件。验 V56-07 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt:410-427` upload，`libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt:369-407` 两个重载 |
| G422 | P1 | W098 | F57-01 | 编辑后按来源重建配对与勾选。验 V57-01 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt:146-154,175-203,237-253` saveEdit、confirm |
| G423 | P1 | W098 | F57-02 | 改键前查占用并单事务更新。验 V57-02 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceEditRepository.kt:22-33` save，`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:31-32`、`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt:41-42` updateOrigin |
| G424 | P1 | W098 | F57-03 | 按响应页解析并验条目键。验 V57-03、V57-04 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt:39-48,57-66,124-130` parseXML、getItem，`libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserDefault.kt:41-46,89-97` |
| G425 | P1 | W098 | F57-04 | 全页按三元键去重。验 V57-05 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt:62-73,90-97,118-149` loadMoreSuccess，`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssArticleRepository.kt:12-23` |
| G426 | P1 | W098 | F57-05 | 搜索词隔离查询与清旧。验 V57-06 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt:54-59` loadSorts，`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt:111-124`，`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt:20-36` |
| G427 | P1 | W098 | F57-06 | 按批次原子提交并清旧。验 V57-07 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt:53-87,99-115,140-149` loadArticles、loadMore，`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssArticleRepository.kt:17-32` |
| G428 | P1 | W098 | F57-07 | 点击按现有键更新指定字段。验 V57-08 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt:95-103` read，`libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortRouteScreen.kt:139-163` onOpenReadRecord |
| G430 | P1 | W098 | F57-09 | 按真实分类窄写。验 V57-10 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt:117-135,188-199` initData、loadContent，`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt:14-18,29-30` |
| G431 | P1 | W098 | F57-10 | 按受影响行与版本拒旧。验 V57-11 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt:188-199,228-261`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/RssFavoriteRepository.kt:13-20`，`libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt:25-38` |
| G433 | P1 | W099 | F58-01 | 指定键未命中即停止绑定。验 V58-01 | W097 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:62-72,120-141` openBook，`libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt:827-828` lastReadBook |
| G434 | P1 | W099 | F58-02 | 按文件类型验证实际可读。验 V58-02 | W094 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:70-72,266-269` localBookExists，`libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt:93-116` getBookInputStream，`libraries/reader/app/src/main/java/io/legado/app/utils/UriExtensions.kt:223-237` inputStream |
| G436 | P1 | W099 | F58-04 | 以确认页提交进度。验 V58-04、V58-11 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1215-1224` openRelativeChapter，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:204-219,309-317` moveTo、chapterLoaded，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt:176-185` persistProgress |
| G437 | P1 | W099 | F58-05 | 刷新显式废止旧内容。验 V58-05 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:264-272,730-739` RefreshChapter，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderActionRepository.kt:129-134` invalidateChapter，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:278-289,330-340` retryChapter，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt:29-32` load |
| G438 | P1 | W099 | F58-06 | 无导航请求保留已确认页。验 V58-06 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:1218-1254` HorizontalMangaPager，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1299-1315` updateVisibleItem |
| G439 | P1 | W099 | F58-07 | 同组两页分别定位。验 V58-07 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt:53-66` buildMangaSpreads，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:1226-1242` requestPageStep，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:1272-1279` HorizontalMangaPager |
| G441 | P1 | W099 | F58-09 | 卷名遵循自身终态。验 V58-09 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt:36-46` load，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:489-497,1264-1285,1313-1315` updateVisibleItem，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt:855-863,1262-1264,1566-1568` |
| G442 | P1 | W099 | F58-10 | 先排空加载再保证清理。验 V58-10 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt:57-74,405-414,432-446` shutdown，`libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt:784-786` onCleared |
| G443 | P1 | W100 | F59-01 | 换源废止旧布局几何。验 V59-01 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:506-520` recompose，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaAiCrops.kt:54-59,109-109`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPageComposer.kt:54-70` prepare |
| G444 | P1 | W100 | F59-02 | OCR 与贴图键含源修订。验 V59-02 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:347-368,445-452,573-581,677-682,931-945` analysisKey、renderKey、prepareOverlays |
| G445 | P1 | W100 | F59-03 | 冻结模型配置到分段提交。验 V59-03 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:283-298,327-332,351-351,472-479,964-969` engine，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt:56-59` |
| G446 | P1 | W100 | F59-04 | 广播清理并复核磁盘和驻留页。验 V59-04 | W074 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:716-723`，`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationGlobalSettingsContent.kt:24-41`，`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt:155-179,302-325`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:1105-1137` |
| G447 | P1 | W100 | F59-05 | 草稿按修订合入并保护新近项。验 V59-05 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt:96-100,136-149`，`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaGlossarySheet.kt:41-53,101-108`，`libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:276-280,1096-1102` |
| G448 | P1 | W100 | F59-06 | 整页确认后按词表修订写回。验 V59-06 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt:585-609,612-625,472-480,1096-1102` mergeTerms，`libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt:378-409` |
| G451 | P1 | W101 | F60-01 | 按有效音色与无提示默认选后端。验 V60-01 | W049、W055 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt:67-108,134-160` getReadAloudClass、findCoordinatorHttpSeed，`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:606-639` buildSpeechPlan，`libraries/reader/app/src/main/java/io/legado/app/service/TTSReadAloudService.kt:462-477` systemVoiceForCue，`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:438-439,1609-1619,1716-1719,1743-1759,1787-1798` |
| G452 | P1 | W101 | F60-02 | 每段保留原文映射。验 V60-02 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastSplitter.kt:78-95,100-122` split，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastSpeechOverlay.kt:125-130` speechFor，`libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt:122-139` from，`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:1997-2022` resolveReadAloudMediaSeek |
| G453 | P1 | W101 | F60-03 | 句内定位跟随实时偏移。验 V60-03 | 篇内串行 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudCastDelegate.kt:580-594` refreshAloudCast，`libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt:452-458,585-597,874-887,968-1012,1119-1125,1402-1419` castAnchorPosition |
| G454 | P1 | W101 | F60-04 | 按播放时钟校正变速与缓冲。验 V60-04 | W055 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:222-234,1978-2016,2025-2039` upPlayPos，`libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt:193-222` updateProgress |
| G455 | P1 | W101 | F60-05 | 缓存只认有效合成配置。验 V60-05 | W055、W128 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:137-152,360-361,1597-1605,1676-1692,1829-1834` sourceKeyForCue，`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:184-198` synthesizeToAudioFile |
| G456 | P1 | W101 | F60-06 | 流式复播核本地可用项。验 V60-06 | W055 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:345-351,438-439,461-480,1331-1364,1493-1538,1829-1832` createDataSourceFactory，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:88-93` downloadedFile |
| G457 | P1 | W101 | F60-07 | 逐段核下载实体与共享引用。验 V60-07 | W055 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:670-723` downloadChapterAudio，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:124-142` record、delete，`libraries/reader/app/src/main/java/io/legado/app/data/dao/ReadAloudAudioDownloadDao.kt:22-37`，`libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/TocViewModel.kt:501-550` |
| G458 | P1 | W101 | F60-08 | 等待者退出才摘锁并完整发布。验 V60-08 | W055 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:756-786,871-883,1219-1229,1839-1879,1882-1898` withSpeakFileLock、commitSpeakPart，`libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt:89-111` saveFrom |
| G462 | P1 | W030 | F61-01 | 按本次新建证明回收。验 V61-01 | W102 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:402-425,850-855,4012-4032` consumeImportedChat；`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:957-964` importPortableAudit |
| G463 | P1 | W030 | F61-02 | 还原在同一事务封口。验 V61-02 | W102 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:429-437,965-1023,1030-1036` saveChatHistoryInternal；`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:288-294` deleteAllMessagesForChat |
| G464 | P1 | W030 | F61-03 | 校验旧时间冲突与单条定位。验 V61-03 | W102 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:1030-1035,1492-1537,4058-4073` saveArchivedChat、deleteMessage；`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:317-325` deleteMessageByTimestamp |
| G465 | P1 | W052 | F61-04 | 删除前复核归档资格。验 V61-04 | W030、W102 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1011-1023` clearArchivedChatsAwait；`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:2737-2749,2755-2777` deleteChatHistory |
| G466 | P1 | W052 | F61-05 | 保留逐项删除阶段。验 V61-05 | W102 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:983-991,1011-1023` deleteChatHistoryAwait；`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt:2816-2828` onClearArchived |
| G468 | P1 | W030 | F61-07 | 独占创建导出候选。验 V61-07 | W102 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:317-329,3754-3765,3798-3843,3860-3869` writeExportFile、exportChatHistoriesToDownloadsInternal |
| G470 | P1 | W103 | F62-01 | 入口冻结附件目标并逐件确认。验 V62-01、V62-02、V62-08 | W052 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:2145-2163,2665-2728`、`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:332-351,502-526,575-601,786-800` |
| G471 | P1 | W103 | F62-02 | 工具成功才接纳附件。验 V62-03 | W012 | `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:933-948,963-978`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:784-790,844-859` |
| G472 | P1 | W103 | F62-03 | 失败保持不可发送状态。验 V62-05、V62-09 | W020、W104 | `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:275-333`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1238-1256,1862-1874` |
| G473 | P1 | W103 | F62-04 | 预处理错误阻止空串发送。验 V62-06 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:284-297,377-454,660-678` |
| G477 | P1 | W104 | F63-01 | 分离内部绑定提交和外部切换。验 V63-01、V63-11、V63-12 | 篇内串行 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:176-198,497,1314-1342,1690-1695`、`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:122-138,1709-1731`、`apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt:303-320` |
| G478 | P1 | W104 | F63-02 | 群不可用时拒绝错误落点。验 V63-02 | W057 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:2928-2945`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1297-1307,1364-1373,1390-1397`、`apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt:70-74` |
| G479 | P1 | W104 | F63-03 | 校验激活项仍在目录。验 V63-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:162-188,327-382`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1770-1776,1858-1882,2036-2041` |
| G480 | P1 | W104 | F63-04 | 消费激活结果并重核资格。验 V63-04 | W031、W052 | `apps/android/src/main/java/com/kiyori/data/preferences/PromptActivationCoordinator.kt:15-33`、`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:1045-1059,1077-1103`、`apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt:2756-2765` |
| G481 | P1 | W104 | F63-05 | 历史名称冲突时禁止猜测。验 V63-05 | W057 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:806-809`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:662-675,960-998`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt:680-706,781-793` |
| G482 | P1 | W104 | F63-06 | 准入冻结同版角色输入。验 V63-06 | 篇内串行 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:1398-1434,1490-1505,2290-2293`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:682-691,725-734`、`apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:420-429` |
| G483 | P1 | W104 | F63-07 | 清理前核跨库绑定。验 V63-07 | 篇内串行 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt:495-501,1300-1313`、`apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt:149-158` |
| G487 | P1 | W105 | F64-01 | 额度按实际放行时刻结算。验 V64-01、V64-02、V64-10 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt:59-74` limitedStream、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/SlidingWindowRateLimiter.kt:17-41` tryAcquire |
| G488 | P1 | W105 | F64-02 | 换代交还旧并发与时间历史。验 V64-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimiterRegistry.kt:8-17` getOrCreate、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:426-457` createServiceFromConfig |
| G489 | P1 | W105 | F64-03 | 租约携同版参数。验 V64-04 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:114-134,167-180` createLease、`apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt:852-867` getModelParametersForConfig |
| G490 | P1 | W105 | F64-04 | 读写隔离模型绑定提交。验 V64-05 | 篇内串行 | `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigModelBindingCoordinator.kt:117-155,197-220,320-322` reconcileAndPersist、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt:183-199,402-416` getOrCreateServiceForFunctionLocked |
| G495 | P1 | W106 | F65-01 | 分列兼容总量与分桶来源。验 V65-01、V65-10 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:658-685` applyUsage，`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:311-317,353-361` computeCostAndSavingsCny，`extensions/custom_ai_provider/src/main.ts:267-289` mergeUsage |
| G496 | P1 | W106 | F65-02 | 核合法值、推理上界和覆盖。验 V65-02 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt:60-74,91-107,639-655,679-685` readCount/applyUsage，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderUsageSnapshot.kt:139-145,174-177` |
| G497 | P1 | W106 | F65-03 | 保留零值覆盖语义。验 V65-03、V65-09 | 篇内串行 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt:353-384` getAiUsageRecordsSince，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatDao.kt:385-405` getTopChatsByTokenUsage，`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:364-372,457-463,1341-1352` |
| G498 | P1 | W106 | F65-04 | 请求变化也驱动统计投影。验 V65-04 | 篇内串行 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1046-1066,1229-1246`，`apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:163-168,188-196,239-243,319-322,353-361` |
| G500 | P1 | W106 | F65-06 | 冻结计价对象并整体提交。验 V65-06 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt:788-789,858-880,979-1007` 定价保存，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt:1181-1197,1277-1302` |
| G503 | P1 | W107 | F66-01 | 逐动作核来源覆盖。验 V66-01 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:178-194,430-438,456-483`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:576-606` |
| G504 | P1 | W107 | F66-02 | 诊断地址不入证据。验 V66-02 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt:159-175,223-253,448-453`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt:375-389` |
| G508 | P1 | W107 | F66-06 | 预览裁剪先保结构。验 V66-06 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/tools/ToolExecutionLimits.kt:6-11`、`apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt:29-53,67-68`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:260-299,410-415,433-446` |
| G509 | P1 | W107 | F66-07 | 目标选投影且协议名保留。验 V66-07 | W110 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:148-151,190-215,1046-1052,1483-1513`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt:144-170` |
| G510 | P1 | W107 | F66-08 | 重放也按搜索投影核验。验 V66-08 | W103、W104 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:800-820,894-909,971-978`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt:471-489,906-925` |
| G511 | P1 | W108 | F67-01 | 以提示词实际覆盖推进游标。验 V67-01 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:249-261,298-319`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:43-46,153-173,922-927`，自动批次有超过 10 条有效历史 |
| G512 | P1 | W108 | F67-02 | 持久化失败不确认记忆。验 V67-02 | W026 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:650-668,683-689`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:3110-3117,3150-3162`，直接新增模式下独立实体创建抛错 |
| G513 | P1 | W108 | F67-03 | 替换成功再发布治理状态。验 V67-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:169-172,207-220,275-314`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:310-319`，持续写失败或已损坏文件后再写 |
| G514 | P1 | W108 | F67-04 | 待办与历史分开保留。验 V67-04 | 篇内串行 | `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:153-172,319-321`，已有 200 条待定再入不同第 201 条 |
| G515 | P1 | W108 | F67-05 | 按提案状态领取并核影响行。验 V67-05 | W026 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:4159-4160,4190-4228,4247-4252,4270-4276`、`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:181-209`，批准读取后另一调用拒绝或删除使提案过期 |
| G516 | P1 | W108 | F67-06 | 回写前重核来源与空间。验 V67-06 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:93-107,127-161`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt:348-350,388-408`，后窗在前窗等待期间被删除、修改或空间失效 |
| G517 | P1 | W108 | F67-07 | 以勾选身份全集逐个结算。验 V67-07 | W030 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3164-3175`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:91-112,120-125,171-185`，A 正常，B 读取抛错或勾选项不在缓存 |
| G518 | P1 | W108 | F67-08 | 删空间同步核治理文件。验 V67-08 | W023、W026 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt:328-333`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:467-490`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt:46-56`、`apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt:323-335`，删除有提案的非默认空间 |
| G519 | P1 | W108 | F67-09 | 标记处理中也覆盖异常清理。验 V67-09 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt:50-60,72-102,215-218`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/memory/MemoryLibraryPlugin.kt:37-42`，取得服务、仓库或标处理抛异常 |
| G522 | P1 | W109 | F68-01 | 图传播沿历史时点筛边。验 V68-01、V68-10 | W026 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:2175-2198`、`crates/kiyori_core/src/memory.rs:144-167`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt:97-106` |
| G523 | P1 | W109 | F68-02 | 复核每个贡献源。验 V68-02 | W026 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1045-1057,2176-2197,2217-2224` |
| G524 | P1 | W109 | F68-03 | 两支共享查询时点。验 V68-03 | W026 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:1937-1949,1999-2005,2227-2236`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryResultProjection.kt:65-66,95-96` |
| G525 | P1 | W109 | F68-04 | 去重与匹配统一大小写。验 V68-04 | W026 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:814-824,2430-2457,2466-2475`、`apps/android/src/main/java/com/kiyori/data/repository/MemoryLexicalTerm.kt:60-75` |
| G526 | P1 | W109 | F68-05 | 无有效词不伪装浏览。验 V68-05 | W026 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt:294-300,2403-2411`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt:341-343,358-372,455-464` |
| G530 | P1 | W110 | F69-01 | 区分未决、拒绝和业务失败。验 V69-02、V69-07、V69-08 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1061-1065,1373-1387,1589-1608,1634-1656` resultForLedger、prepareToolLedgerClaim，`apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:2907-2923,2955-2966` |
| G531 | P1 | W110 | F69-02 | 按进入、交账、审计分段定态。验 V69-03 | W030 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt:1433-1450,1487-1499,1514-1538,1619-1631` executeTool、failToolLedger，`apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt:1808-1815` |
| G535 | P1 | W111 | F70-01 | 累计摘要覆盖左边界。验 V70-01、V70-02、V70-10 | W030、W104 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4229-4242,4251-4273`、`apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt:812-819` |
| G536 | P1 | W111 | F70-02 | 提交后严格读成功才续发。验 V70-03 | W030、W104 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:565-569,716-744,2904-2913`、`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4220-4225` |
| G537 | P1 | W111 | F70-03 | 重试按完整输入消费快照。验 V70-04 | W104 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:68-86,1572-1599,2868-2873`、`apps/android/src/main/java/com/kiyori/runtime/chat/ConversationCompactionContract.kt:217-242` |
| G538 | P1 | W111 | F70-04 | 三入口统一传递上下文。验 V70-05 | W104 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:2611-2620,2864-2866,3127-3129`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt:362-369,439-454` |
| G541 | P1 | W111 | F70-07 | 确认仅消费本次监听事件。验 V70-08 | W088 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt:325-359,400-412`、`apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexCompactionCoordinator.kt:126-145` |
| G543 | P1 | W112 | F71-01 | 依触发源核可执行分支。验 V71-01、V71-02 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:426-445,769-798,818-831` |
| G544 | P1 | W112 | F71-02 | 状态与本地化展示分离。验 V71-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:144-170,831-836,885-887,1211-1229` |
| G545 | P1 | W112 | F71-03 | 登记互斥至实际退出。验 V71-04 | W036 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:76-115,424-429,451-463,790-803` |
| G546 | P1 | W112 | F71-04 | 按修订更新统计并保留删除。验 V71-05 | W036 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:288-308,321-342,475-485,503-524` |
| G547 | P1 | W112 | F71-05 | 诊断只存必要阶段。验 V71-06 | W036 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt:103-105,1231-1252`、`apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt:146-158,364-366,440-441` |
| G548 | P1 | W112 | F71-06 | 表单和入队共用合法计划。验 V71-07 | W036 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt:97-108,455-462`、`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:201-237,331-375` |
| G549 | P1 | W112 | F71-07 | 启动对账有效在途计划。验 V71-08 | W036 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt:28-43`、`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:116-120,164-168,221-225,260-264` |
| G551 | P1 | W113 | F72-01 | 三处统一包名等价规则。验 V72-01 | W039 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1189-1239,1953-1988`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:56-82` |
| G552 | P1 | W113 | F72-02 | 启用复用虚拟依赖解析。验 V72-02 | W039 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt:41-48,107-116,194-195`、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3188-3199,3236-3252,3334-3339` |
| G553 | P1 | W113 | F72-03 | 暂不可用时保留启用意愿。验 V72-03 | W039 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1326-1339,1873-1883,465-471` |
| G554 | P1 | W113 | F72-04 | 删除先核反向依赖再失效。验 V72-04、V72-09 | W039 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:3993-3996,4150-4224` |
| G555 | P1 | W113 | F72-05 | 读者只见同代完整表。验 V72-05 | W039 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:989-1006,1413-1421,3775-3799` |
| G556 | P1 | W113 | F72-06 | 重扫后撤销已失效脚本。验 V72-06 | W039 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1875-1884,3642-3658,3944-3950`、`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:319-341,349-374` |
| G559 | P1 | W114 | F73-01 | 传递内层改写后的最终文本。验 V73-01 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:136-156` dispatchChatInputHooks，`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookRegistry.kt:116-134` dispatchSubmitRequested |
| G560 | P1 | W114 | F73-02 | 以结构化截止结果分类。验 V73-02、V73-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:80-134`、`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookExecutionBudget.kt:56-73` logTimeoutIfPresent，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgPromptHookBridge.kt:176-208,229-230` |
| G561 | P1 | W114 | F73-03 | 把取消与预算传到底层等待。验 V73-04 | W059 | `apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt:53-70` dispatch，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatRuntimeHookBridge.kt:49-70` onEvent，`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:943-946,1072-1079` |
| G562 | P1 | W114 | F73-04 | 流按投递序号闭合并保证释放。验 V73-05、V73-06 | W059 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt:225-235,300-348` createStreamingExecution，`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:2899-2909` |
| G563 | P1 | W114 | F73-05 | 实时和重放按序拒旧。验 V73-07 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt:54-100` dispatchAsync，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatViewHookBridge.kt:96-133` replayOpenViews，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/lifecycle/AppLifecycleHookPluginRegistry.kt:76-96,126-138` |
| G565 | P1 | W114 | F73-07 | 编辑确认后才继续保存。验 V73-09 | 篇内串行 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:1815-1826,1861-1876,1896-1919` dispatchTextInputAction，`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSync.kt:125-139` |
| G567 | P1 | W115 | F74-01 | 部署后按已提交配置发布。验 V74-01 | W002 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:519-521,553-558,688-729`、`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt:200-220,451-459` |
| G568 | P1 | W115 | F74-02 | 桥按稳定登记键解析。验 V74-02 | W002 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:731-755,788-788`、`apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:845-865` |
| G569 | P1 | W115 | F74-03 | 过期清单重新验证后才发。验 V74-03 | W002 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:616-642,832-863`、`apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt:854-865,937-950` |
| G570 | P1 | W115 | F74-04 | 按当前配置原子替换 MCP 集合。验 V74-04 | W039 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:4079-4117`、`apps/android/src/main/java/com/kiyori/runtime/tools/AIToolHandler.kt:349-374` |
| G571 | P1 | W115 | F74-05 | 连接与执行同代交接。验 V74-05 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt:283-304,321-330,402-417,560-586`、`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt:492-516` |
| G574 | P1 | W116 | F75-01 | 元数据、安装与标记同版。验 V75-01 | 篇内串行 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt:713-720,759-762` artifactProjectFromEntry、`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:36-46,182-197` installArtifactEntry |
| G575 | P1 | W116 | F75-02 | 缓存与统计均绑定目标版本。验 V75-02 | 篇内串行 | `apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt:112-122` importSkillFromGitHubRepoDetailed、`apps/android/src/main/java/com/kiyori/platform/util/SkillRepoZipPoolManager.kt:77-85` getOrDownloadZip、`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:212-221` trackEntryAssetDownload |
| G576 | P1 | W116 | F75-03 | 先验归属和旧内容再更新。验 V75-03 | W039 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt:172-203` installArtifactProjectVersion、`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:2740-2744,2805-2816,2828-2849` installOrUpdateToolPkgArtifact |
| G577 | P1 | W116 | F75-04 | 逐根回读完整清单。验 V75-04 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt:61-77,121-151` resolveMarketLocalInstallStates、`apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:64-75,109-115` |
| G578 | P1 | W116 | F75-05 | 安装提交与通知收尾分报。验 V75-05、V75-08 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt:97-121,140-150,187-199`、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt:149-166` installEntry |
| G579 | P1 | W116 | F75-06 | 按页面和版本拒绝旧结果。验 V75-06 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt:269-273,434-438`、`apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt:83-95,169-178` refreshLocalInstallStates |
| G581 | P1 | W117 | F76-01 | 保存前核编辑基线。验 V76-01 | W060 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:479-497,544-562` saveFile，`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorState.kt:60-79` save |
| G582 | P1 | W117 | F76-02 | 预编辑单独保留撤销前像。验 V76-02 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt:410-439,714-755` setComposingText，`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt:2614-2644` commitText |
| G583 | P1 | W117 | F76-03 | 保存回执只清对应草稿。验 V76-03、V76-10 | W084 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:1289-1296,1427-1464,1534-1540` FileDiffAndEditDialog |
| G584 | P1 | W117 | F76-04 | 离开详情先确认未存内容。验 V76-04 | W084 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:533-560,1289-1296,1420-1421` onRequestRevert |
| G585 | P1 | W117 | F76-05 | 复核落地字节和编码。验 V76-05 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt:433-456,694-707` saveEditedFileVerified |
| G586 | P1 | W117 | F76-06 | 核基线对象与还原后摘要。验 V76-06 | 篇内串行 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt:707-715,1076-1084,1256-1259,1275-1310` revertFileToSessionBaseline |
| G590 | P1 | W118 | F77-01 | 分开查版本与取正文。验 V77-01 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:374-390,255-262` checkForUpdate、install |
| G592 | P1 | W118 | F77-03 | 监听回调前同步读视图。验 V77-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt:194-202,338-338,952-966` dispatchHostEvent、getValue |
| G593 | P1 | W118 | F77-04 | 串行存取、通知与卸载。验 V77-04 | W012 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt:447-459,784-818` deleteUserscript、persistValue；`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:2094-2097,2114-2117` |
| G596 | P1 | W119 | F78-01 | 同序候选按稳定键决胜。验 V78-01、V78-03、V78-07 | 篇内串行 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/WebSessionBookmarkPolicy.kt:479-482,503-516` mergeBookmarks，`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt:385-393` decodeBookmarkCollection |
| G601 | P1 | W120 | F79-01 | 先验目标不占源。验 V79-01 | 篇内串行 | `extensions/office_suite/spec/tools.json:1111-1126`、`extensions/office_suite/src/shared/runtime.ts:829-846`、`extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:27-41,179-185`、`extensions/office_suite/resources/runtime/kiyori_office/paths.py:141-154,220-226` |
| G602 | P1 | W120 | F79-02 | 逐件保留已发布清单。验 V79-02 | 篇内串行 | `extensions/office_suite/src/shared/runtime.ts:483-521,903-911`、`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:251-268` |
| G603 | P1 | W120 | F79-03 | 二次裁剪保留全文引用。验 V79-03 | 篇内串行 | `extensions/office_suite/resources/runtime/kiyori_office/budget.py:33-45`、`extensions/office_suite/resources/runtime/kiyori_office/office.py:166-185,277-292`、`extensions/office_suite/resources/runtime/kiyori_office/protocol.py:230-249,317-329` |
| G604 | P1 | W120 | F79-04 | 合并时重映射书签与引用。验 V79-04 | 篇内串行 | `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:349-373,388-401`、`extensions/office_suite/resources/runtime/kiyori_office/validate.py:292-310` |
| G605 | P1 | W120 | F79-05 | 比较前确认已读范围。验 V79-05 | 篇内串行 | `extensions/office_suite/resources/runtime/kiyori_office/readers/xlsx_reader.py:93-105,136-161`、`extensions/office_suite/resources/runtime/kiyori_office/office.py:115-121,179-185,201-223,260-288,295-306` |
| G609 | P1 | W120 | F79-09 | 空选择禁止当全选。验 V79-09 | 篇内串行 | `extensions/office_suite/resources/runtime/kiyori_office/schemas/commands.json:1714-1730`、`extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py:170-179,198-211`、`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:333-354` |
| G610 | P1 | W120 | F79-10 | 显式范围同守页数限制。验 V79-10 | 篇内串行 | `extensions/office_suite/spec/tools.json:4995-5002`、`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:678-690,706-718`、`extensions/office_suite/src/shared/runtime.ts:917-936` |
| G611 | P1 | W121 | F80-01 | 每次补写均唤醒对应任务。验 V80-01、V80-07、V80-08 | 篇内串行 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:352-366,426-450,458-466`、`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:325-337,671-699` |
| G612 | P1 | W121 | F80-02 | 取消前后都保留执行终态。验 V80-02 | 篇内串行 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:309-342`、`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:56-73,474-479,498-532,617-626` |
| G613 | P1 | W121 | F80-03 | 未启动也能归还回调租约。验 V80-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:80-89,591-615`、`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt:393-399` |
| G614 | P1 | W121 | F80-04 | 迟到受理保留观察与移交。验 V80-04 | W104 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt:1637-1662,1694-1724,1752-1755`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:770-775,832-840,1480-1510`、`apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt:398-414,506-511,534-545` |
| G617 | P1 | W122 | F81-01 | 整套校验后再替换旧代。验 V81-01 | 篇内串行 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:830-849,916-919,1673-1682,1718-1721` |
| G618 | P1 | W122 | F81-02 | 登记成功再释放导入源。验 V81-02 | 篇内串行 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt:1745-1757,1813-1822`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:1696-1708,4970-4974` |
| G619 | P1 | W122 | F81-03 | 断点绑定内容版本。验 V81-03 | 篇内串行 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:348-381,415-416,507-528,547-551,600-602,629-636` |
| G620 | P1 | W122 | F81-04 | 空读消耗重试预算。验 V81-04 | 篇内串行 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelInstaller.kt:535-550,557-565,574-586,604-612` |
| G621 | P1 | W122 | F81-05 | 预检和确认后切根。验 V81-05 | 篇内串行 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelStorage.kt:79-82,98-100,187-201`、`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:4004-4015,4020-4041` |
| G627 | P1 | W123 | F82-01 | 快照前建立记录身份。验 V82-01、V82-02、V82-07 | W070 | `tools/nightmare_mobile/ui_adaptation.py:922-936,939-946` adapt_diagnostics 求值失败，`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt:89-94,103-113,131-135` 仍向 active 追加 |
| G631 | P1 | W124 | F83-01 | 按共享目录与租约确认替换。验 V83-01 | 篇内串行 | `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:632-639,690-718,1081-1105,1119-1129` 同目录多类型删除或同名 ZIP 导入 |
| G632 | P1 | W124 | F83-02 | 解码不全时禁止覆盖。验 V83-02 | 篇内串行 | `apps/android/src/main/java/com/kiyori/data/repository/AvatarConfigPersistence.kt:25-42,49-73` 与 `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:586-624,1149-1169` 异常或部分可读后加载 |
| G633 | P1 | W124 | F83-03 | 挂载前重核最新选择。验 V83-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt:172-180,261-275,371-425` 同 View 的 A → B → A |
| G634 | P1 | W124 | F83-04 | 换模重新绑定视图与借用者。验 V83-04 | W069 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt:112-118,178,209-215`、`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:267-278,319-351` 同型换模 |
| G638 | P1 | W124 | F83-08 | 调试记录不含正文和解析键。验 V83-09 | W103 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:976-986`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt:61-76` 推断已完成回复 |
| G639 | P1 | W125 | F84-01 | 创建回执携目标再写。验 V84-01、V84-08 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:277-284`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:766-778`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt:1631-1641` |
| G643 | P1 | W125 | F84-05 | 区分缺字段与损坏字段。验 V84-05 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt:79-91,102-111`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:94-112` |
| G644 | P1 | W125 | F84-06 | 按预览目标版本合并。验 V84-06 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt:94-110`、`apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:228-246`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardMusicLibraryTools.kt:282-299` |
| G645 | P1 | W125 | F84-07 | 落盘成功后再报告。验 V84-07 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt:214-226,291-321`、`apps/android/src/main/java/com/kiyori/runtime/player/MusicLibraryStore.kt:26-32`、`apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt:675-677,804-808` |
| G646 | P1 | W126 | F85-01 | 按确认落点重置弹幕时钟。验 V85-01、V85-06 | W042 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:485-517,535-578,1632-1645`、`apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt:46-54`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuClock.kt:19-34` |
| G647 | P1 | W126 | F85-02 | 轨道操作共享一条代际。验 V85-02 | W042 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:1771-1789,1806-1819,1823-1854`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt:489-493` |
| G649 | P1 | W126 | F85-04 | 写入也限制偏好键数。验 V85-04、V85-07 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt:8-23`、`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSettingsStore.kt:300-321` |
| G651 | P1 | W127 | F86-01 | 合集以投稿和页号共定位。验 V86-01、V86-10 | 篇内串行 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt:109-123,146-150` biliUgcParts、biliSelectedPart；`apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt:109-116` detail |
| G652 | P1 | W127 | F86-02 | 分集以稳定键保留选择。验 V86-02 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt:55-67,87-106,314-316` partIndex、automaticallyPlayedPart；`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliResourceScreen.kt:36-42,64-68` stateKey；`apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:111-113,172-176` detailStateKey |
| G653 | P1 | W127 | F86-03 | 换代撤销旧导航快照。验 V86-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt:53-57,67,121-141,148-152,166-176` searchReturnTarget、back |
| G659 | P1 | W128 | F87-01 | 暂停保留待生产句。验 V87-01 | W052 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4131-4148,4227-4260` pauseSpeaking、resumeSpeaking，`apps/android/src/main/java/com/kiyori/runtime/api/voice/BoundedSpeechPrefetch.kt:35-51` |
| G660 | P1 | W128 | F87-02 | 异常也终止本批余句。验 V87-02 | W050、W052 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt:176-195` failRequest 调用，`apps/android/src/main/java/com/kiyori/runtime/api/voice/BoundedSpeechPrefetch.kt:43-49`，`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4183-4204` |
| G661 | P1 | W128 | F87-03 | 输出租约防止旧方停新音。验 V87-03 | W052 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt:79,127-131,145-151,268-289` requestStop，`apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt:4018-4023,4143-4148,4214-4216` |
| G665 | P1 | W128 | F87-07 | 整次响应确认后才成功。验 V87-07 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt:172-178,213-218,248-264,304-310,339-350` requestAudio |
| G667 | P1 | W128 | F87-09 | 显式目标失效拒发。验 V87-09 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayPreferences.kt:19-26`，`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:126-157,184-204` resolveProfile |
| G668 | P1 | W128 | F87-10 | 限制在途并按代撤客户端。验 V87-10 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:42-46,68-82,95-125,251-270` acceptLoop、handleSynthesize |
| G669 | P1 | W128 | F87-11 | 按目标容器核真实格式。验 V87-11 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt:249-265,292-298`，`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:192-198,212-233,452-486` detectAudioMime |
| G670 | P1 | W128 | F87-12 | 完整探测并确认播放受理。验 V87-12 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:277-292,328-357` tryStreamWavPcm16，`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt:159-199` onSynthesizeText |
| G671 | P1 | W129 | F88-01 | 从录音到受理绑定同一目标。验 V88-01、V88-02 | W103、W124 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:451-466`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:125-142,255-266,861-887`、`apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:687-703` |
| G672 | P1 | W129 | F88-02 | 按受理状态结算文本。验 V88-03 | W103、W104 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:818-849,860-865,884-899`、`apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt:867-890,1128-1139` |
| G673 | P1 | W129 | F88-03 | 等待后复核用户意图。验 V88-04、V88-08 | W103 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:211-252,492-504,524-538,585-596`、`apps/android/src/compatibility/java/com/ai/assistance/operit/services/FloatingChatService.kt:706-711` |
| G674 | P1 | W129 | F88-04 | 尾音窗统一拒绝失格终帧。验 V88-05 | W103 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:128-141,620-641`、`apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt:245-260,358-374,453-464` |
| G677 | P1 | W130 | F89-01 | 配置读错也唤醒等待者。验 V89-01 | 篇内串行 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:460-473,491-505,830-834` |
| G678 | P1 | W130 | F89-02 | 退出独立于配置写入。验 V89-02、V89-08 | 篇内串行 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:557-584,855-864,895-911`、`apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyConfigStore.kt:119-150` |
| G679 | P1 | W130 | F89-03 | 取消也发布释放结果。验 V89-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:959-974,1070-1086,2004-2006`、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSystemVpnSettings.kt:59-62` |
| G680 | P1 | W130 | F89-04 | 旧资源仅按本代归还。验 V89-04 | 篇内串行 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:921-954`、`apps/android/src/main/java/com/kiyori/platform/network/KiyoriSystemVpnService.kt:79-81,128-134` |
| G681 | P1 | W130 | F89-05 | 重置逐阶段确认清理。验 V89-05 | 篇内串行 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt:1986-1993,2415-2441` |
| G683 | P1 | W130 | F89-07 | 确认核心退出后才宣告停止。验 V89-07 | W011 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:721-734,1563-1568,1585-1606,1633-1639` |
| G684 | P1 | W131 | F90-01 | 分开另存基线和原件。验 V90-01、V90-11 | W053 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:2156-2164,2269-2273` restoreDraft、`apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt:54-83` prepareReaderDocument |
| G685 | P1 | W131 | F90-02 | 回读批注与可恢复副本。验 V90-02 | W053 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:283-286,1414-1419,1502-1524` persistDocumentInk |
| G686 | P1 | W131 | F90-03 | 按变换后可见页定位。验 V90-03 | W053 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt:187-202,288-295`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt:815-826,965` |
| G687 | P1 | W131 | F90-04 | 统一页数与笔画可存范围。验 V90-04 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt:88-96,297-318`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt:56-68,93-104`、`apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt:13-15` |
| G689 | P1 | W131 | F90-06 | 回报实际交付页集合。验 V90-06 | W053 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt:154-165,210-214,288-310,319-320` 两个 onWrite |
| G691 | P1 | W131 | F90-08 | 半成品隔离至导出确认。验 V90-08 | W053 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:1530-1546,1574-1580,1604-1627,1632` prepareRetainedPageOutput |
| G694 | P1 | W012 | F91-01 | 编辑前严格解码原件。验 V91-01、V91-10 | W132 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:829-840,3388-3420` readFileFull，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:37-41,45-60` writeLocalTextStaged |
| G695 | P1 | W132 | F91-02 | 整次操作绑定同一提供者。验 V91-02 | W012 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:115-133,3247-3256,3390-3397,3558-3569` applyFileInternal，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:38-39,124-125,347-348,603-605` fs |
| G696 | P1 | W132 | F91-03 | 所有分支核原件条件。验 V91-03 | W012 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:3317-3320,3563-3567,1212-1215`，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt:892-906,973-989`，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt:582-586,603-605`，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt:962-978,1023-1044` writeFile |
| G697 | P1 | W132 | F91-04 | 区分查询失败与新建。验 V91-04 | W045 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:334-354,689` handleCreateFile，`libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt:317-323,462-470` openWritableFd |
| G698 | P1 | W132 | F91-05 | 只重建命中区间保留分隔符。验 V91-05 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt:165-169,296-297,327-336,368-369` applyFuzzyOperations |
| G699 | P1 | W132 | F91-06 | 写前复比旧字节。验 V91-06 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt:37-42,51-61,70-79` writeLocalTextStaged，`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWriteTest.kt:38-47` |
| G703 | P1 | W133 | F92-01 | 搜索和回读共用分行规则。验 V92-01、V92-09 | W064、W132 | `crates/kiyori_search/src/lib.rs:273-284,306-309`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt:69-83` |
| G704 | P1 | W133 | F92-02 | 预留首个命中展示预算。验 V92-02 | W064 | `crates/kiyori_search/src/lib.rs:333-345,348-366,404-405,428-449`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:1907-1924` |
| G705 | P1 | W133 | F92-03 | 扩读不丢原命中集合。验 V92-03、V92-10 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:99-108,181-183,270-288`、`apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt:1910-1939` |
| G707 | P1 | W133 | F92-05 | 保留选择顺序并重算元数据。验 V92-05 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:127-139,177-208,237-266` |
| G713 | P1 | W134 | F93-03 | 读取和返回使用同一代际。验 V93-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:145-202,206-218,223-231,331-338` |
| G717 | P1 | W135 | F94-01 | 窗口与两侧旗标同次确认。验 V94-01、V94-02 | W030、W104 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4306-4326,4350-4368,4422-4440,4467-4541`，`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:154-188,515-541,624-646` |
| G719 | P1 | W135 | F94-03 | 同时间组整取并按行定位。验 V94-04 | W085 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt:19-27`，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ChatContentDao.kt:151-152,179-180,216-217`，`apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt:674-680,990` |
| G721 | P1 | W135 | F94-05 | 定位等待按操作显式结束。验 V94-07、V94-08 | W104 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt:413-417,431-433,446-476,1000-1014,1038-1058`，`apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt:521-524,685-705` |
| G722 | P1 | W135 | F94-06 | 跟随读取最新意愿与失败态。验 V94-09 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt:756-773,822-835,920-933`，`apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt:170-208,217-229` |
| G726 | P1 | W136 | F95-01 | 已确认偏好才准入回放。验 V95-01 | 篇内串行 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt:86-88,128-143` rememberChatMessageDisplayConfig，`apps/android/src/main/java/com/kiyori/data/preferences/DisplayPreferencesManager.kt:264-268`，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:113-121,200-213` |
| G727 | P1 | W136 | F95-02 | 缓存发布绑定实际偏好提交。验 V95-02 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt:86-99,103-125,138-160,186-192,287-299` setEnabled、setDensity，`apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentPersonalizationScreen.kt:86,313-325,341-354` |
| G728 | P1 | W136 | F95-03 | 闭合状态贯穿清理与渲染。验 V95-03 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt:45-55,107-125,136-141,231-236` visibleReply，`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt:145-149,179-198` |
| G730 | P1 | W136 | F95-05 | 保持数字坐标和可辨精度。验 V95-05 | 篇内串行 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt:339-365,379-385,817-827` parseLine，`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt:24-27` |

<a id="prior"></a>

### A–E 原编号交接

只对原件和当前候选做分别可重现的比较。缺摘要留未知，NA2 对照 96 的补充定位，不从第一条空值推算已变化。历史签收条件照 50，另附本轮联合验收入口。旧案如无残差只交证据。

| 原 ID | 原级别 | 归属 | 批次 | 独立签收条件与协作 | 联验 |
| --- | --- | --- | --- | --- | --- |
| RA1 | P1 | W055 | A | 受控书架入口与早期 Provider 分测，慢首读、overlay 和前台时限均需验证。W023 接宿主 | V47-08 |
| RA2 | P1 | W073 | A | 重放高段 61、70 与缺省参数，正文只在需要弹层时采样。阅读反馈交 W072 | V50-06 |
| NA1 | P1 | W070 | A | 退出诊断准备只认领一次，空结果也计一次，原 VM 与执行器保留 | V98-05 |
| NA2 | P1 | W070 | A | 准备页、抽屉、设备、日志按同一来源验语言与窗口，失败不重建 | V50-06 |
| WA1 | P1 | W075 | A | 真实入口分别测带快照、无快照与预览。适配由 W028 评审，ms、id 单验 | V48-02 |
| WA2 | P1 | W075 | A | 验证数据库首发和 0、299、300 ms 加载边界，部分重排不丢隐藏项。受限 VM 交 W028 判定 | V48-02 |
| WA4 | P1 | W075 | A | 首页浮层和底栏同源，末项可触，动作不重复，D 只验 W01-03 | V48-02 |
| WA5 | P1 | W075 | A | 构建、签名、向导与聊天同时验禁用、关闭次数和独立壳。W028 收适配需求，D 补验 | V48-02 |
| XA1 | P1 | W073 | A | 三进程对照只读根和指纹，旧代不发布。宿主与两入口交 W023、W070、W075 | V46-02 |
| XA2 | P1 | W073 | A | 实测省电和减少透明效果，注销后无叠加，传统弹层保留。关闭场景与 D1 分开 | V50-06 |
| P0-LOG | P0 | W002 | B | S0 单独复核网页、模型、传输、MCP。系统、队列、文件和导出做合成标记检查。旧 17 点不外推 | V46-05 |
| P0-JS | P0 | W002 | B | S0 独立核脚本及桥接打印和真实注册。未见静态调用不能推定不可达或已泄露 | V46-05 |
| B-ARCH | P1 | W089 | B | 重建历史 478 条消费边与装配角色，按实际路径逐条定责。W088 供额度和结算证据，无批量迁移权 | V47-09 |
| B-LOCK | P1 | W089 | B | 旧 44 与 29 的计数和目标多重集单独查，177 仅为旧预计值。未证明等价不得刷新锁 | V47-09 |
| C-DRIFT | P1 | W019 | C | settings 项目与脚本入口为准，检查器反例覆盖路径缺失和模块漂移 | V48-10 |
| C-INDEX | P1 | W019 | C | 重算目录完整性、重复编号与完成态。先核入链，需改名或迁移另立清单 | V48-10 |
| D1-CORE | P1 | W076 | D | 重跑旧控件和滑杆。已有修复不重复派发 | V48-02 |
| D2-OVERLAY | P1 | W042 | D | 播放器外部入口和浮窗在七语、窄屏、大字、暗色独立签收，Manifest 仅 W015 持有 | V50-06 |
| E1-PERF | P1 | W051 | E | 服务同步等待重测，W073 核省电监听，W052 核壳重组。三条证据独立，不拿麦克风结果替代 | V47-08 |
| E2-APK-R8 | P1 | W091 | E | W071 核图标反射和差异规则，W014 核终包。历史空隙不结转，不依据旧包提前删依赖 | V50-08 |

### 治理发现逐条交接

以下治理项不进 G。96 至 99、100 均无 P0/P1，保持 P2。96-A/B、97-A/B/C、98-A 至 D、99-A/B/C 只交各自分工的证据，报告库交接副本与产品改动隔离。V96-01、03、04 核映射与摘要，V97-01 至 06 核改写、严格读、冷热语音，V98-01 至 05 分别验目录、日期、时钟、双类、生成适配，V99 和本篇原行见第 7 章。

| 原 F | 级别 | 主责 | 实施界限与交接 | 独立验证 |
| --- | --- | --- | --- | --- |
| F46-01 | P1 | W023 | 同一语言镜像的首读和无窗口发布统一提交，恢复窗独验 | V46-02 |
| F46-02 | P1 | W028 | 仅受限适配，W008 交构建来源，工坊独立壳验证 | V46-05 |
| F46-03 | P1 | W024 | 原处理器先存 37 和重开样本，再交 W090 | V46-04 |
| F47-01 | P1 | W001 | 先硬检，后取 W003 真实命中，候选不决定必跑集 | V47-01、V47-02 |
| F47-02 | P1 | W022 | W023 接首读、排空旧写才可预检 | V47-06 |
| F47-03 | P1 | W024 | 处理器和迁移分别取候选，原基准不覆盖 | V47-07 |
| F48-01 | P1 | W028 | 24 路径撤权，锚点与来源双验 | V48-01 |
| F48-02 | P1 | W075 | W074 取阅读四项，工坊五项留此单，D 验不写 | V48-02 |
| F48-03 | P1 | W022 | W023 提供入口清单，全进程未静默零替换 | V48-03 |
| F48-04 | P1 | W024 | 原 kapt 37、逐边修复、单变量 KSP 严格分开 | V48-04 |
| F49-01 | P1 | W001 | 44-G 按断言分行，题库六个 V 共命令也要六套样本 | V49-01、V49-02 |
| F49-02 | P1 | W003 | reader 无过滤与定向分轮，W001 复核两池身份 | V49-03 |
| F49-03 | P1 | W001 | 经 W014 核制品、签名与映射同代，错配报告拒收 | V49-04 |
| F50-01 | P1 | W001 | 准备提交先验两树，后续门禁分步接 | V50-01 |
| F50-02 | P1 | W008 | 按生成来源物化，W028 收适配，不手改生成件 | V50-03 |
| F50-03 | P1 | W022 | 先供维护协议，W023 首读接入后再审替换 | V50-04 |

### 跨篇物理交点

增量 42 路逐一签收。篇.行是正式报告第 5 章位置。只读项不入新锁。触及同一文件时，后继交差量及失败样本，前列持有人逐件合入。原篇若指向另一写手，按 98 的裁决收窄。

| 文件 | 唯一接收或限制 | 交付位置 | 串行顺序与边界 |
| --- | --- | --- | --- |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt` | 只读 | 69.136、92.114 | 只读 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt` | W123 | 81.85、82.94 | 82-C 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` | W030 | 61.95、63.147、67.112、70.93、94.112 | W030 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt` | W026 | 67.110、68.114 | W026 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt` | W135 | 94.117、95.127 | 94-B 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt` | W102 | 61.97、94.119 | 61C 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt` | W015 | 66.100、95.127 | W015 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | W052 | 62.122、63.143、73.125、94.119 | W052 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | W052 | 61.96、62.122、63.143、87.106、88.133、94.119 | W052 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt` | W128 | 87.105、88.133 | 87-B 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt` | W124 | 83.89、88.114 | 83-C 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt` | W103 | 62.123、83.96、88.113 | 62-C 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt` | W129 | 87.109、88.110 | 88-A 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt` | W102 | 61.98、67.112 | 61D 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt` | W031 | 62.138、63.129、94.112 | W031 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt` | 只读 | 62.131、88.124、88.126 | 只读 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt` | W104 | 61.104、62.122、62.128、62.131、63.142、70.94、88.126、94.113 | 63-C 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt` | W104 | 62.128、62.131、63.142、67.112、70.94、88.126 | 63-C 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | W020 | 62.122、62.127、63.153 | W020 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt` | W111 | 66.104、69.136、70.100、79.94、92.115、95.128 | 70-D 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt` | W107 | 66.97、69.136、70.89、79.94、92.115、95.128 | 66-C 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt` | W104 | 63.154、66.104、70.99、95.128 | 63-D 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt` | W110 | 66.99、69.115、69.134、92.115 | 69-A 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt` | W103 | 62.134、66.104 | 62-F 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt` | W105 | 64.121、65.144 | 64-A 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt` | W106 | 65.124、73.125 | 65A 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt` | W128 | 87.105、88.133 | 87-B 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt` | W104 | 62.129、63.154、63.158、66.104、70.99、73.125、95.128 | 63-D 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` | W039 | 72.109、73.125、74.104、75.100 | W039 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt` | W113 | 72.108、73.125 | 72-C 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt` | W012 | 91.99、92.114 | W012 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt` | W107 | 66.97、69.136、70.89、79.94、92.115、95.128 | 66-C 先核主契约，其他按列示来源逐个补验 |
| `apps/android/src/test/java/com/kiyori/feature/floating/voice/SpeechInteractionManagerTest.kt` | W129 | 87.109、88.110 | 88-A 先核主契约，其他按列示来源逐个补验 |
| `docs/doc-src/contracts/extensions_workspace.md` | W019 | 75.105、76.86 | W019 先核主契约，其他按列示来源逐个补验 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt` | W025 | 53.158、55.136、56.132 | W025 先核主契约，其他按列示来源逐个补验 |
| `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt` | W099 | 56.132、58.109 | 58-A 先核主契约，其他按列示来源逐个补验 |
| `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt` | W094 | 53.135、55.135、56.132、58.115 | 53-A 先核主契约，其他按列示来源逐个补验 |
| `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt` | W025 | 53.158、55.136、56.132 | W025 先核主契约，其他按列示来源逐个补验 |
| `libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt` | W101 | 56.132、60.104 | 60-C 先核主契约，其他按列示来源逐个补验 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt` | W072 | 51.171、52.109、56.132 | W072 先核主契约，其他按列示来源逐个补验 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt` | W094 | 53.154、56.132 | 53-F 先核主契约，其他按列示来源逐个补验 |
| `tools/nightmare_mobile/ui_adaptation.py` | W070 | 81.85、82.89 | W070 先核主契约，其他按列示来源逐个补验 |

**交接细则。** W052 冻结输入，W103 只交已核附件，62-D 自持直发测试。W104 的 63-C 持协调和历史委托，63-D 持请求组装，群入口占槽、核名册、准备、绑定、回读，W020 只接准备完成的普通输入。63-D 在 W107、W111、W136 等交断言后逐次复核，未接通的分支不签。W110 持执行器，W107 持标记和预算，W111 持输入投影，W120、W133 仅交相关消费断言。W094 合 BookHelp 与加载，W025 管书库，W099 管漫画读，W101 管朗读会话，W072 只在自己的控制器里合阅读选择与转场。

**条件项。** 98 第 154–290 行的 137 条旧交点保持 113 条原锁和 24 条冻结或撤销。第 298–346 行的 49 个定位中，已有 KiyoriMotionTest、MusicSystemProjectionTest、DoubaoAsrClientTest 作为对照只读，新增断言需重审，撤掉旧包 ArchiveVaultPresentationTest。命名测试若仅由 P2 触发，在锁表预留一个候选接收人，原行为未获准前不启动。下表同理只作模板核对，未进文件锁的路径不可改。12-B/F 两组宿主资源、12-G 阅读资源及五个源测、36-C/G 两组模板都不能凭现有高优卡提前写入。

| 仅候选的切口 | 真实路径或拟议落点 | 启动条件与保护 |
| --- | --- | --- |
| 12-B | `apps/android/src/main/res/values/strings_ux12_b.xml` | 原 P2 启动、如无同义键才提审 |
| 12-F | `apps/android/src/main/res/values/strings_ux12_f.xml` | 原 P2 启动、如无同义键才提审 |
| 36-G | `apps/android/src/main/res/values/strings.xml` | 数量词与可达性单审，既有冻结仍有效 |
| 12-B | `apps/android/src/main/res/values-en/strings_ux12_b.xml` | 原 P2 启动、如无同义键才提审 |
| 12-F | `apps/android/src/main/res/values-en/strings_ux12_f.xml` | 原 P2 启动、如无同义键才提审 |
| 36-G | `apps/android/src/main/res/values-en/strings.xml` | 数量词与可达性单审，既有冻结仍有效 |
| 12-B | `apps/android/src/main/res/values-es/strings_ux12_b.xml` | 原 P2 启动、如无同义键才提审 |
| 12-F | `apps/android/src/main/res/values-es/strings_ux12_f.xml` | 原 P2 启动、如无同义键才提审 |
| 36-G | `apps/android/src/main/res/values-es/strings.xml` | 数量词与可达性单审，既有冻结仍有效 |
| 12-B | `apps/android/src/main/res/values-id/strings_ux12_b.xml` | 原 P2 启动、如无同义键才提审 |
| 12-F | `apps/android/src/main/res/values-id/strings_ux12_f.xml` | 原 P2 启动、如无同义键才提审 |
| 36-G | `apps/android/src/main/res/values-id/strings.xml` | 数量词与可达性单审，既有冻结仍有效 |
| 12-B | `apps/android/src/main/res/values-ko/strings_ux12_b.xml` | 原 P2 启动、如无同义键才提审 |
| 12-F | `apps/android/src/main/res/values-ko/strings_ux12_f.xml` | 原 P2 启动、如无同义键才提审 |
| 36-G | `apps/android/src/main/res/values-ko/strings.xml` | 数量词与可达性单审，既有冻结仍有效 |
| 12-B | `apps/android/src/main/res/values-ms/strings_ux12_b.xml` | 原 P2 启动、如无同义键才提审 |
| 12-F | `apps/android/src/main/res/values-ms/strings_ux12_f.xml` | 原 P2 启动、如无同义键才提审 |
| 36-G | `apps/android/src/main/res/values-ms/strings.xml` | 数量词与可达性单审，既有冻结仍有效 |
| 12-B | `apps/android/src/main/res/values-pt-rBR/strings_ux12_b.xml` | 原 P2 启动、如无同义键才提审 |
| 12-F | `apps/android/src/main/res/values-pt-rBR/strings_ux12_f.xml` | 原 P2 启动、如无同义键才提审 |
| 36-G | `apps/android/src/main/res/values-pt-rBR/strings.xml` | 数量词与可达性单审，既有冻结仍有效 |
| 12-G | `libraries/reader/app/src/main/res/values/strings_bubble_read.xml` | 保原主题与管理页，限阅读侧 |
| 12-G | `libraries/reader/app/src/main/res/values-zh/strings_bubble_read.xml` | 保原主题与管理页，限阅读侧 |
| 12-G | `libraries/reader/app/src/main/res/values-zh-rCN/strings_bubble_read.xml` | 保原主题与管理页，限阅读侧 |
| 12-G | `libraries/reader/app/src/main/res/values-zh-rHK/strings_bubble_read.xml` | 保原主题与管理页，限阅读侧 |
| 12-G | `libraries/reader/app/src/main/res/values-zh-rTW/strings_bubble_read.xml` | 保原主题与管理页，限阅读侧 |
| 12-G | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/BubbleStyleSheet.kt` | 只核模块内气泡读取，原稿和样式不丢 |
| 12-G | `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigContract.kt` | 只核模块内气泡读取，原稿和样式不丢 |
| 12-G | `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigScreen.kt` | 只核模块内气泡读取，原稿和样式不丢 |
| 12-G | `libraries/reader/app/src/main/java/io/legado/app/ui/config/bubble/BubbleConfigViewModel.kt` | 只核模块内气泡读取，原稿和样式不丢 |
| 12-G | `libraries/reader/app/src/test/java/io/legado/app/ui/config/bubble/BubbleReadStateTest.kt` | 只核模块内气泡读取，原稿和样式不丢 |
| 36-C | `libraries/nightmare/src/main/res/values/kiyori_picker.xml` | 自有选择器文案，禁改上游与生成资源 |
| 36-C | `libraries/nightmare/src/main/res/values-zh/kiyori_picker.xml` | 自有选择器文案，禁改上游与生成资源 |
| 36-C | `libraries/nightmare/src/main/res/values-ru/kiyori_picker.xml` | 自有选择器文案，禁改上游与生成资源 |
| 36-C | `libraries/nightmare/src/main/res/values-es/kiyori_picker.xml` | 自有选择器文案，禁改上游与生成资源 |
| 36-C | `libraries/nightmare/src/main/res/values-id/kiyori_picker.xml` | 自有选择器文案，禁改上游与生成资源 |
| 36-C | `libraries/nightmare/src/main/res/values-ko/kiyori_picker.xml` | 自有选择器文案，禁改上游与生成资源 |
| 36-C | `libraries/nightmare/src/main/res/values-ms/kiyori_picker.xml` | 自有选择器文案，禁改上游与生成资源 |
| 36-C | `libraries/nightmare/src/main/res/values-pt/kiyori_picker.xml` | 自有选择器文案，禁改上游与生成资源 |
| 36-C | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationPickers.kt` | 自有选择器，W070 仅预留断言 |
| 36-G | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt` | 保持 98 冻结 |
| 36-G | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt` | 保持 98 冻结，AgentChatInputSection 只交 W079 |

<a id="locks"></a>

### 唯一文件写权表

这是获准后按文件受领的上限。现有生成物只能从审过的同代源再生比对，拟生成只由原处理器导出，拟增先核实路径仍空且包与过滤器一致。兼容实现只维护原行为，不得改变身份或协议。所有纯 P2 只随原案或明确跨单验收触发。任何未列源码、上游、锁、模板、其他目录、外部工具或历史清单都不因测试需要获得写权。候选实际路径重叠、上游变化或超界，停该切口并重新核准。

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
| W002 | 现有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt` | 卡内行为与调用点。74.99 W002 |
| W002 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/token/webview/TokenPopupLifetimeTest.kt` | 仅该卡夹具、反例及断言 |
| W002 | 拟增 | `ci/test/test_legacy_log_fields.py` | 仅该卡夹具、反例及断言 |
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
| W006 | 现有 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt` | 卡内行为与调用点。85.81、85.85 W006 |
| W006 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/player/DanmakuInputRestorationTest.kt` | 仅该卡夹具、反例及断言 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/http/SSLHelper.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetHelper.kt` | 卡内行为与调用点 |
| W007 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/http/ReaderTransportPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderProxyBridge.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetInterceptor.kt` | 卡内行为与调用点 |
| W007 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetCoroutineInterceptor.kt` | 卡内行为与调用点 |
| W007 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/http/ProxyClientLifetimeTest.kt` | T25-H 仅在客户端寿命分支启用 |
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
| W010 | 现有 | `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java` | 卡内行为与调用点。53.158 W010 仅验 |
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
| W011 | 现有 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt` | 卡内行为与调用点。89.98、89.109 W011 |
| W011 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/network/MihomoReadinessClockTest.kt` | W011 待补登 · 89.98 · 该单夹具和独立断言 |
| W011 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/network/MihomoRetirementTest.kt` | W011 待补登 · 89.98 · 该单夹具和独立断言 |
| W012 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt` | 卡内行为与调用点 |
| W012 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/http/ResponseHandoffTest.kt` | 仅该卡夹具、反例及断言 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/platform/network/OutboundCredentialPolicy.kt` | 卡内行为与调用点 |
| W012 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/network/RedirectCredentialScopeTest.kt` | 仅该卡夹具、反例及断言 |
| W012 | 拟增 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/ToolHttpTransport.kt` | 卡内行为与调用点 |
| W012 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ToolHttpTransportTest.kt` | 仅该卡夹具、反例及断言 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeNetwork.kt` | 卡内行为与调用点 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceListFetcher.kt` | 卡内行为与调用点 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt` | 卡内行为与调用点。77.102 W012 |
| W012 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt` | 卡内行为与调用点。91.99、92.114 W012 |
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
| W015 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt` | 卡内行为与调用点。66.100、95.127 W015 |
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
| W018 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt` | 卡内行为与调用点。85.82 W018 仅验 |
| W018 | 现有 | `apps/android/src/test/java/com/kiyori/feature/anime/AnimeSyncCredentialsTest.kt` | 仅该卡夹具、反例及断言 |
| W019 | 现有 | `docs/doc-src/architecture/deepseek_web_search.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/architecture/kiyori_file_manager.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/architecture/kiyori_product_shell_and_navigation.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/architecture/openai_hosted_web_search.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/accessibility_automation.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/artifact_storage.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/bilibili_account.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/bilibili_bangumi.md` | 权威说明或专项事实同步 |
| W019 | 现有 | `docs/doc-src/contracts/extensions_workspace.md` | 权威说明或专项事实同步。75.105、76.86 W019 |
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
| W020 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | 卡内行为与调用点。62.122、62.127、63.153 W020 |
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
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt` | 卡内行为与调用点。70.105 W022 仅验 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseRestoreManager.kt` | 卡内行为与调用点 |
| W022 | 现有 | `apps/android/src/test/java/com/kiyori/data/backup/BackupCompatibilityAndAtomicityTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 拟增 | `apps/android/src/test/java/com/kiyori/data/backup/DomainCaptureTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 拟增 | `apps/android/src/test/java/com/kiyori/data/backup/RawRestorePlanTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRepository.kt` | 卡内行为与调用点 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupPreferences.kt` | 卡内行为与调用点 |
| W022 | 拟增 | `apps/android/src/test/java/com/kiyori/data/backup/OwnerMaintenanceTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 现有 | `apps/android/src/main/java/com/kiyori/data/backup/RoomDatabaseBackupManager.kt` | 卡内行为与调用点 |
| W022 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/data/backup/BackupRestoreContractTest.kt` | 仅该卡夹具、反例及断言 |
| W022 | 拟增 | `apps/android/src/test/java/com/kiyori/data/backup/MaintenanceLeaseClockTest.kt` | 34.5107 补测，随原 V 启用，P2 仅候选 |
| W023 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt` | 仅兼容实现内部，冻结接口 |
| W023 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/provider/ProviderColdEntryTest.kt` | 仅该卡夹具、反例及断言 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/crash/CrashProcessIdentity.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/GlobalExceptionHandler.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt` | 卡内行为与调用点。67.111 W023 |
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
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt` | 卡内行为与调用点。81.85 W023 仅验 |
| W023 | 现有 | `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppLauncher.kt` | 卡内行为与调用点 |
| W023 | 现有 | `apps/android/src/test/java/com/kiyori/design/theme/KiyoriGlobalAppearanceEngineTest.kt` | 仅该卡夹具、反例及断言 |
| W023 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/lifecycle/MemoryPressurePolicyTest.kt` | 18H 仅拟建 trim 级别与冷初始化反例 |
| W023 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/EmbeddedTrimDispatchTest.kt` | 18I 仅拟建自有委托重入断言 |
| W024 | 现有 | `apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt` | 仅该卡夹具、反例及断言 |
| W024 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/data/db/AppRoomChainTest.kt` | 仅该卡夹具、反例及断言 |
| W024 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt` | 仅兼容实现内部，冻结接口 |
| W024 | 现有 | `apps/android/build.gradle.kts` | 仅注册、变体与处理器接线 |
| W024 | 拟生成 | `apps/android/schemas/com.ai.assistance.operit.data.db.AppDatabase/37.json` | 原 kapt 的 37 对照，禁手编 |
| W025 | 现有 | `libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt` | 仅该卡夹具、反例及断言 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/DatabaseMigrations.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/build.gradle.kts` | 仅注册、变体与处理器接线。53.158 W025 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt` | 卡内行为与调用点。53.158、55.136、56.132 W025 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt` | 卡内行为与调用点。56.132 W025 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt` | 卡内行为与调用点。53.158、55.136、56.132 W025 |
| W025 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/ChapterReplaceTransactionTest.kt` | 仅该卡夹具、反例及断言 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ImportBookshelfUseCase.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt` | 卡内行为与调用点。55.136 W025 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/storage/ImportOldData.kt` | 卡内行为与调用点 |
| W025 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/storage/Restore.kt` | 卡内行为与调用点 |
| W025 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/domain/usecase/ImportBookshelfShapeTest.kt` | 34.5111 补测，随原 V 启用，P2 仅候选 |
| W025 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/storage/LegacySourceParsingTest.kt` | 34.5112 补测，随原 V 启用，P2 仅候选 |
| W025 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/association/FileAssociationFailureTest.kt` | 34.5113 补测，随原 V 启用，P2 仅候选 |
| W026 | 现有 | `apps/android/src/test/java/com/kiyori/data/model/MemoryRepositoryCompatibilityTest.kt` | 仅该卡夹具、反例及断言 |
| W026 | 现有 | `apps/android/src/test/java/com/kiyori/data/repository/MemoryRepositoryHardeningTest.kt` | 仅该卡夹具、反例及断言 |
| W026 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt` | 仅兼容实现内部，冻结接口 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt` | 卡内行为与调用点。67.110 W026 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt` | 卡内行为与调用点。67.110、68.114 W026 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/vector/VectorIndexManager.kt` | 卡内行为与调用点 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt` | 卡内行为与调用点。67.110 W026 |
| W026 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt` | 卡内行为与调用点。68.116 W026 |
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
| W028 | 现有 | `tools/webtoapp/test_integration.py` | 仅该卡夹具、反例及断言。82.84 W028 仅验 |
| W028 | 拟增 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/NodeBindingEpoch.kt` | 卡内行为与调用点 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/WebBackOwnershipTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/main/java/com/webtoapp/embedded/PreviewCancellation.kt` | 卡内行为与调用点 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/PreviewCancellationTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/ForegroundLeaseContractTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/CategoryTransactionTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/core/sample/SampleDeliveryContractTest.kt` | 仅该卡夹具、反例及断言 |
| W028 | 拟增 | `libraries/webtoapp/src/main/java/com/webtoapp/core/sample/SampleContentVerifier.kt` | 卡内行为与调用点 |
| W028 | 现有 | `docs/doc-src/contracts/webtoapp_packaging.md` | 权威说明或专项事实同步 |
| W028 | 拟增 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/ProjectFileTimeTest.kt` | T34-09 自有层可验时才建，无法观察则挂起 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/PendingInteractionStore.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/test/java/com/kiyori/platform/services/core/ExternalEngineTurnRunnerTest.kt` | 仅该卡夹具、反例及断言 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/EngineDao.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/EngineRunRepository.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/RunJournal.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/data/engines/DeliveryRecovery.kt` | 卡内行为与调用点 |
| W029 | 现有 | `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt` | 卡内行为与调用点。70.105 W029 仅验 |
| W029 | 现有 | `apps/android/src/test/java/com/kiyori/data/engines/MessageTargetOwnershipTest.kt` | 仅该卡夹具、反例及断言 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt` | 卡内行为与调用点。69.130 W030 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/NativeSubagentPlugin.kt` | 卡内行为与调用点 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentPermissionBridge.kt` | 卡内行为与调用点 |
| W030 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentCoordinatorTest.kt` | 仅该卡夹具、反例及断言 |
| W030 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentAuditDeliveryTest.kt` | 仅该卡夹具、反例及断言 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt` | 卡内行为与调用点。61.95 W030 |
| W030 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` | 卡内行为与调用点。61.95、63.147、67.112、70.93、94.112 W030 |
| W030 | 拟增 | `apps/android/src/test/java/com/kiyori/data/audit/ConversationBranchSelectionTest.kt` | 仅该卡夹具、反例及断言 |
| W030 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/ConversationAuditDao.kt` | 仅兼容实现内部，冻结接口 |
| W030 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/ChatArchiveCommit61Test.kt` | W030 待补登 · 61.95 · 该单夹具和独立断言 |
| W030 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/ChatArchiveDeletion61Test.kt` | W030 待补登 · 61.95 · 该单夹具和独立断言 |
| W030 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/ChatExportCollision61Test.kt` | W030 待补登 · 61.95 · 该单夹具和独立断言 |
| W031 | 现有 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt` | 卡内行为与调用点 |
| W031 | 现有 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt` | 卡内行为与调用点 |
| W031 | 现有 | `apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriDataCleanupTest.kt` | 仅该卡夹具、反例及断言 |
| W031 | 现有 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatUploadQuotaStore.kt` | 卡内行为与调用点 |
| W031 | 现有 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt` | 卡内行为与调用点。62.138、63.129、94.112 W031 |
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
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt` | 调度日期、时区及受理判定。71.116 W036 |
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt` | 日期配置的展示、编辑和往返。71.117 W036 |
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt` | 保存、排程和原调用点，原说明无此误标。71.118 W036 |
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt` | 节点编辑身份及恢复入口。71.119 W036 仅验 |
| W036 | 现有 | `apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt` | 编辑修订、未提交状态与恢复。71.120 W036 仅验 |
| W036 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/workflows/NodeEditRestorationTest.kt` | 原拟建恢复反例与断言。71.121 W036 仅验 |
| W036 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/workflows/WorkflowSpecificTimeContractTest.kt` | 34.5110 补测，随原 V 启用，P2 仅候选 |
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
| W038 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/files/HistoryConfirmationTest.kt` | 6.139 补测，随原 V 启用，P2 仅候选 |
| W039 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt` | 卡内行为与调用点 |
| W039 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/details/SquadPayloadStateTest.kt` | 仅该卡夹具、反例及断言 |
| W039 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` | 卡内行为与调用点。72.109、73.125、74.104、75.100 W039 |
| W039 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt` | 卡内行为与调用点。75.100 W039 |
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
| W041 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt` | 仅兼容实现内部，冻结接口 |
| W041 | 现有 | `apps/android/src/androidTest/java/com/kiyori/runtime/player/runtime/PlayerRuntimeServiceAndroidTest.kt` | 仅该卡夹具、反例及断言 |
| W041 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeConnection.kt` | 仅兼容实现内部，冻结接口 |
| W041 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt` | 仅兼容实现内部，冻结接口 |
| W042 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` | 卡内行为与调用点。85.79 W042 |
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
| W049 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt` | 卡内行为与调用点。60.102 W049 |
| W049 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudDelegate.kt` | 卡内行为与调用点。60.102 W049 |
| W049 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/receiver/MediaButtonReceiver.kt` | 卡内行为与调用点 |
| W049 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/service/AudioPlayFocusPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W050 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt` | 卡内行为与调用点。87.107 W050 |
| W050 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt` | 卡内行为与调用点 |
| W050 | 现有 | `apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt` | 卡内行为与调用点 |
| W050 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/QueuedTtsPlaybackTest.kt` | 仅该卡夹具、反例及断言。87.107 W050 |
| W050 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/TtsInterruptionPolicyTest.kt` | 13.159 补测，随原 V 启用，P2 仅候选 |
| W050 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/speech/TtsPreviewRouteTest.kt` | 13.159 补测，随原 V 启用，P2 仅候选 |
| W051 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt` | 卡内行为与调用点 |
| W051 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt` | 卡内行为与调用点 |
| W051 | 拟增 | `apps/android/src/main/java/com/kiyori/runtime/api/speech/RecordingShutdown.kt` | 卡内行为与调用点 |
| W051 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/speech/RecordingShutdownTest.kt` | 仅该卡夹具、反例及断言 |
| W051 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt` | 仅兼容实现内部，冻结接口 |
| W051 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt` | 仅兼容实现内部，冻结接口 |
| W051 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureService.kt` | 仅兼容实现内部，冻结接口 |
| W051 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/ForegroundAdmissionContractTest.kt` | 仅该卡夹具、反例及断言 |
| W051 | 拟增 | `apps/android/src/test/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureResultContractTest.kt` | 08-H 仅在重建与授权结果后验触发，不改兼容入口 |
| W051 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/system/PermissionObserverLifetimeTest.kt` | 18C 仅拟建订阅撤销与迟到反例 |
| W052 | 现有 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | 卡内行为与调用点。93.112 W052 |
| W052 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | 卡内行为与调用点。62.122、63.143、73.125、94.119 W052 |
| W052 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | 卡内行为与调用点。61.96、62.122、63.143、87.106、88.133、94.119 W052 |
| W052 | 拟增 | `ci/test/test_compose_flow_lifecycle.py` | 仅该卡夹具、反例及断言 |
| W052 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/AuditPresentationLeaseTest.kt` | 仅该卡夹具、反例及断言 |
| W052 | 拟增 | `apps/android/src/test/java/com/kiyori/app/shell/SettingsSearchEntryStateTest.kt` | W052 待补登 · 93.112 · 该单夹具和独立断言 |
| W052 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/ArchivedBatchResult61Test.kt` | W052 待补登 · 61.96 · 该单夹具和独立断言 |
| W052 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/AttachmentDispatchOrderTest.kt` | W052 待补登 · 62.122 · 该单夹具和独立断言 |
| W052 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/viewmodel/SpeechQueue87Test.kt` | W052 待补登 · 87.106 · 该单夹具和独立断言 |
| W053 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt` | 卡内行为与调用点。90.82 W053 |
| W053 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt` | 卡内行为与调用点。90.82 W053 |
| W053 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt` | 卡内行为与调用点。90.82 W053 |
| W053 | 现有 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt` | 仅该卡夹具、反例及断言。90.82 W053 |
| W053 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentPrintCancellationTest.kt` | 仅该卡夹具、反例及断言。90.82 W053 |
| W054 | 现有 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt` | 卡内行为与调用点。73.125 W054 |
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
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/App.kt` | 卡内行为与调用点。56.132 W055 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/embedded/LegadoReaderRuntime.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/AndroidManifest.xml` | 限定资源、身份或规则核验 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/base/BaseComposeActivity.kt` | 卡内行为与调用点 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt` | 卡内行为与调用点。55.126 W055 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt` | 卡内行为与调用点。60.110 W055 |
| W055 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/base/BaseActivity.kt` | 卡内行为与调用点 |
| W055 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/config/ReaderWriteBarrierTest.kt` | 仅该卡夹具、反例及断言 |
| W055 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/service/CacheBookCommandTest.kt` | W055 待补登 · 55.126 · 该单夹具和独立断言 |
| W055 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/service/ReadAloudMediaInputTest.kt` | W055 待补登 · 60.123 · 该单夹具和独立断言 |
| W055 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/ReaderDebugElapsedTest.kt` | 34.5114 补测，随原 V 启用，P2 仅候选 |
| W056 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt` | 卡内行为与调用点 |
| W056 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/components/attachments/AttachmentPreviewDispatchTest.kt` | 仅该卡夹具、反例及断言 |
| W056 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/MediaPoolManager.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/ImageBitmapLimiter.kt` | 卡内行为与调用点 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt` | 卡内行为与调用点。63.128 W057 |
| W057 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt` | 卡内行为与调用点。63.128 W057 |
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
| W059 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt` | 卡内行为与调用点。73.125 W059 |
| W059 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/javascript/JsBitmapLeaseTest.kt` | 仅该卡夹具、反例及断言 |
| W060 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt` | 卡内行为与调用点 |
| W060 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt` | 卡内行为与调用点 |
| W060 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserViewOwnershipTest.kt` | 仅该卡夹具、反例及断言 |
| W060 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt` | 卡内行为与调用点 |
| W060 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt` | 仅兼容实现内部，冻结接口。76.86 W060 |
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
| W064 | 现有 | `docs/doc-src/contracts/android_rust_runtime_boundary.md` | 权威说明或专项事实同步。92.114 W064 仅验 |
| W064 | 现有 | `crates/kiyori_core/src/assistant/usage.rs` | Rust 桥 |
| W064 | 现有 | `tools/android/test/jni_runtime/com/kiyori/platform/ai/KiyoriResponsesCore.java` | 仅该卡夹具、反例及断言 |
| W064 | 现有 | `crates/kiyori_search_jni/src/lib.rs` | Rust 桥。92.114 W064 仅验 |
| W064 | 现有 | `tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java` | 仅该卡夹具、反例及断言 |
| W064 | 现有 | `crates/kiyori_runtime_jni/src/lib.rs` | Rust 桥 |
| W064 | 现有 | `crates/kiyori_runtime_jni/src/anima.rs` | Rust 桥 |
| W064 | 现有 | `tools/android/test/jni_runtime/com/kiyori/platform/anima/AnimaTokenizerBridge.java` | 仅该卡夹具、反例及断言 |
| W064 | 现有 | `crates/kiyori_runtime_jni/src/committed.rs` | Rust 桥 |
| W064 | 现有 | `crates/kiyori_search/src/lib.rs` | PR40-C · 92.107 · 限原单明确差量，纯 P2 须另启 |
| W064 | 现有 | `crates/kiyori_search/src/tests.rs` | PR40-C · 92.107 · 限原单明确差量，纯 P2 须另启 |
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
| W069 | 现有 | `libraries/dragonbones/cpp/JniBridge.cpp` | 动画资源。83.90 W069 |
| W069 | 现有 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt` | 卡内行为与调用点。83.90 W069 |
| W069 | 现有 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesController.kt` | 卡内行为与调用点。83.90 W069 |
| W069 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/control/DragonBonesAvatarController.kt` | 卡内行为与调用点。83.90 W069 |
| W070 | 现有 | `tools/nightmare_mobile/ui_adaptation.py` | 生图 · A。81.85、82.89 W070 |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt` | 卡内行为与调用点 |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareLocales.kt` | 卡内行为与调用点 |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt` | 卡内行为与调用点。81.85 W070 仅验 |
| W070 | 现有 | `tools/nightmare_mobile/integration.py` | 生图 · A。81.85 W070 仅验 |
| W070 | 现有 | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt` | 卡内行为与调用点 |
| W070 | 现有 | `docs/doc-src/architecture/nightmare_mobile.md` | 权威说明或专项事实同步 |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt` | 卡内行为与调用点 |
| W070 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationDesign.kt` | 卡内行为与调用点 |
| W070 | 拟增 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/DiagnosticClaimTest.kt` | 仅该卡夹具、反例及断言 |
| W070 | 现有 | `tools/nightmare_mobile/test_integration.py` | W070 待补登 · 82.89 · 限原单明确差量，纯 P2 须另启 |
| W070 | 拟增 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/PickerLocaleContractTest.kt` | 36.630 补测，随原 V 启用，P2 仅候选 |
| W071 | 现有 | `ci/script/check_android_r8.py` | 守卫实现及策略输入 |
| W071 | 现有 | `ci/test/test_android_r8.py` | 仅该卡夹具、反例及断言 |
| W071 | 现有 | `libraries/quickjs/build.gradle.kts` | 仅注册、变体与处理器接线 |
| W071 | 拟增 | `libraries/quickjs/consumer-rules.pro` | 精确回调和反射规则 |
| W071 | 现有 | `libraries/llama/consumer-rules.pro` | 精确回调和反射规则 |
| W071 | 现有 | `libraries/mnn/consumer-rules.pro` | 精确回调和反射规则 |
| W071 | 现有 | `apps/android/proguard-rules.pro` | 精确回调和反射规则 |
| W071 | 拟增 | `ci/test/test_android_dependency_usage.py` | 27-C 声明与例外反例，向 W091 交证 |
| W071 | 拟增 | `ci/script/check_android_dependency_usage.py` | 27-C 仅核差量和证据，不扩充例外 |
| W072 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt` | 卡内行为与调用点 |
| W072 | 现有 | `apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt` | 卡内行为与调用点 |
| W072 | 现有 | `apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt` | 卡内行为与调用点 |
| W072 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt` | 卡内行为与调用点 |
| W072 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt` | 卡内行为与调用点 |
| W072 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt` | 卡内行为与调用点。51.171、52.109、56.132 W072 |
| W072 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserHapticPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W072 | 拟增 | `apps/android/src/test/java/com/kiyori/integration/reading/ReaderFeedbackPolicyTest.kt` | 仅该卡夹具、反例及断言 |
| W072 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReaderSearchWindowTest.kt` | W072 待补登 · 51.171 · 该单夹具和独立断言 |
| W072 | 拟增 | `apps/android/src/test/java/com/kiyori/design/theme/SystemMotionPolicyTest.kt` | 13.161 补测，随原 V 启用，P2 仅候选 |
| W072 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/common/WaveMotionPolicyTest.kt` | 13.161 补测，随原 V 启用，P2 仅候选 |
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
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt` | 卡内行为与调用点。52.109 W073 仅验 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBar.kt` | 卡内行为与调用点 |
| W073 | 现有 | `docs/doc-src/contracts/legado_md3_reading.md` | 权威说明或专项事实同步 |
| W073 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt` | 卡内行为与调用点。56.132 W073 |
| W073 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/ReaderLayerPlanTest.kt` | 仅该卡夹具、反例及断言 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoHeaderComponents.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/SmallPlainButton.kt` | 卡内行为与调用点 |
| W074 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt` | 卡内行为与调用点。57.143 W074 |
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
| W074 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/main/homepage/ModuleSkeletonPolicyTest.kt` | 6.141 补测，随原 V 启用，P2 仅候选 |
| W074 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/widget/dialog/BottomWebViewBackTest.kt` | 09-F 阅读侧实际窗口回退，V09-07 条件 |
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
| W076 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicDiscoveryLoadingTest.kt` | 6.141 补测，随原 V 启用，P2 仅候选 |
| W076 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/widgets/WidgetPickerPresentationTest.kt` | 6.140 补测，随原 V 启用，P2 仅候选 |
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
| W079 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A5Test.kt` | 10.120 补测，随原 V 启用，P2 仅候选 |
| W080 | 现有 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt` | 卡内行为与调用点 |
| W080 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A6Test.kt` | 仅该卡夹具、反例及断言 |
| W080 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/files/components/TransferProjectionTest.kt` | 14.599 补测，随原 V 启用，P2 仅候选 |
| W080 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/files/FileRefreshPresentationTest.kt` | 6.142 补测，随原 V 启用，P2 仅候选 |
| W080 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A8Test.kt` | 10.123 补测，随原 V 启用，P2 仅候选 |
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
| W084 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | 卡内行为与调用点。76.86 W084 |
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
| W085 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt` | 卡内行为与调用点。95.127 W085 仅验 |
| W085 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt` | 卡内行为与调用点。62.138 W085 |
| W085 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt` | 卡内行为与调用点。62.138 W085 |
| W085 | 拟增 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/ChatBubbleMaterial.kt` | 卡内行为与调用点 |
| W085 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/components/style/ChatBubbleMaterialTest.kt` | 仅该卡夹具、反例及断言 |
| W085 | 现有 | `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt` | 卡内行为与调用点。95.127 W085 仅验 |
| W085 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/common/markdown/MarkdownLayoutInputTest.kt` | 仅该卡夹具、反例及断言 |
| W085 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt` | 14-G · 94.119 · 限原单明确差量，纯 P2 须另启 |
| W085 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/components/LocatorEntryProjectionTest.kt` | 14.613 补测，随原 V 启用，P2 仅候选 |
| W085 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/floating/ui/fullscreen/components/FloatingMessageKeyTest.kt` | 14.613 补测，随原 V 启用，P2 仅候选 |
| W086 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt` | 卡内行为与调用点 |
| W086 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/settings/ThemePickerRequestTest.kt` | 仅该卡夹具、反例及断言 |
| W086 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/settings/components/ModelPickerProjectionTest.kt` | 14.600 补测，随原 V 启用，P2 仅候选 |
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
| W087 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/workflows/screens/WorkflowCountCopyTest.kt` | 36.637 补测，随原 V 启用，P2 仅候选 |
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
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt` | 卡内行为与调用点。70.105 W088 |
| W088 | 现有 | `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt` | 卡内行为与调用点。72.114 W088 |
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
| W091 | 拟增 | `ci/test/test_mmd_asset_paths.py` | 26-E 仅核 MMD 纹理路径和旧件，图像无写权 |
| W091 | 拟增 | `ci/test/test_manual_verification_inputs.py` | 38-B 手动条目静态核对，不启动设备 |
| W091 | 拟增 | `tools/manual-verification-inputs.md` | 38-B 五行输入、授权、副作用和独立验收 |
| W092 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt` | 51-C · 51.163 · 限原单明确差量，纯 P2 须另启 |
| W092 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCase.kt` | 51-A · 51.156 · 限原单明确差量，纯 P2 须另启 |
| W092 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt` | 51-E · 51.165 · 限原单明确差量，纯 P2 须另启 |
| W092 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcher.kt` | 51-C · 51.163 · 限原单明确差量，纯 P2 须另启 |
| W092 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelection.kt` | 51-D · 51.164 · 限原单明确差量，纯 P2 须另启 |
| W092 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentation.kt` | 51-B · 51.157 · 限原单明确差量，纯 P2 须另启 |
| W092 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/SearchContentRepositoryTest.kt` | 51-C · 51.163 · 该单夹具和独立断言 |
| W092 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCaseTest.kt` | 51-A · 51.156 · 该单夹具和独立断言 |
| W092 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigatorTest.kt` | 51-E · 51.165 · 该单夹具和独立断言 |
| W092 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcherTest.kt` | 51-C · 51.163 · 该单夹具和独立断言 |
| W092 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSelectionTest.kt` | 51-D · 51.164 · 该单夹具和独立断言 |
| W092 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentationTest.kt` | 51-B · 51.157 · 该单夹具和独立断言 |
| W093 | 现有 | `libraries/reader/app/src/androidTest/java/io/legado/app/feature/reader/platform/googlecurl/GoogleCurlRendererDeviceTest.kt` | 52-C · 52.101 · 该单夹具和独立断言 |
| W093 | 现有 | `libraries/reader/app/src/androidTest/java/io/legado/app/feature/reader/platform/ioscurl/IosCurlRendererDeviceTest.kt` | 52-C · 52.101 · 该单夹具和独立断言 |
| W093 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderPageTransition.kt` | 52-A · 52.99 · 限原单明确差量，纯 P2 须另启 |
| W093 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt` | 52-B · 52.100 · 限原单明确差量，纯 P2 须另启 |
| W093 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/transition/ReaderTurnWindowTest.kt` | 52-A · 52.99 · 该单夹具和独立断言 |
| W093 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/ReaderTurnDispatchTest.kt` | 52-B · 52.100 · 该单夹具和独立断言 |
| W093 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/ReaderTurnInterruptionTest.kt` | 52-B · 52.100 · 该单夹具和独立断言 |
| W093 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/ReaderTurnStackTest.kt` | 52-C · 52.101 · 该单夹具和独立断言 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt` | 53-B · 53.136 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/book/BookExtensions.kt` | 53-B · 53.136 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt` | 53-A · 53.135、55.135、56.132、58.115 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF6Book.kt` | 53-D · 53.147 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF8Book.kt` | 53-D · 53.147 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt` | 53-E · 53.148 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt` | 53-B · 53.136 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBookImportPlanner.kt` | 53-B · 53.136 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt` | 53-F · 53.154 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt` | 53-F · 53.154 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt` | 53-C · 53.146 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt` | 53-F · 53.154 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/import/local/ImportBookViewModel.kt` | 53-B · 53.136 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt` | 53-F · 53.154、56.132 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadContentEditDelegate.kt` | 53-A · 53.135 · 限原单明确差量，纯 P2 须另启 |
| W094 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ContentEditSheet.kt` | 53-A · 53.135 · 限原单明确差量，纯 P2 须另启 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/ArchiveImportCommitTest.kt` | 53-B · 53.136 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/EpubCacheFailureTest.kt` | 53-A · 53.135 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/EpubCrossResourceTest.kt` | 53-E · 53.148 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/Kf6SectionMapTest.kt` | 53-D · 53.147 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/Kf8LastSectionTest.kt` | 53-D · 53.147 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalFormatRevisionTest.kt` | 53-F · 53.154 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalInputLifetimeTest.kt` | 53-F · 53.154 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalRebindIdentityTest.kt` | 53-B · 53.136 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/TxtSourceCommitTest.kt` | 53-A · 53.135 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/TxtSplitBoundsTest.kt` | 53-C · 53.146 · 该单夹具和独立断言 |
| W094 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/TxtWindowReadTest.kt` | 53-C · 53.146 · 该单夹具和独立断言 |
| W095 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt` | 54-D · 54.132 · 限原单明确差量，纯 P2 须另启 |
| W095 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt` | 54-A · 54.129 · 限原单明确差量，纯 P2 须另启 |
| W095 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt` | 54-B · 54.130 · 限原单明确差量，纯 P2 须另启 |
| W095 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt` | 54-C · 54.131 · 限原单明确差量，纯 P2 须另启 |
| W095 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/SourceCheckSampleTest.kt` | 54-D · 54.132 · 该单夹具和独立断言 |
| W095 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/analyzeRule/RuleChainParityTest.kt` | 54-A · 54.129 · 该单夹具和独立断言 |
| W095 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/webBook/ContentPageCommitTest.kt` | 54-C · 54.131 · 该单夹具和独立断言 |
| W095 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/webBook/TocPageIdentityTest.kt` | 54-B · 54.130 · 该单夹具和独立断言 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheCleanupRepository.kt` | 55-F · 55.129 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt` | 55-E · 55.128 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/CacheBookDownloadRepository.kt` | 55-D · 55.127 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/CacheMaintenanceRules.kt` | 55-E · 55.128 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/BatchCacheDownloadUseCase.kt` | 55-D · 55.127 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/CacheBookChaptersUseCase.kt` | 55-D · 55.127 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ChangeBookSourceUseCase.kt` | 55-F · 55.129 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/DeleteBooksUseCase.kt` | 55-F · 55.129 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadQueue.kt` | 55-A · 55.124 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadRepository.kt` | 55-E · 55.128 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadStateStore.kt` | 55-A · 55.124 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/ExplicitCacheBookFifo.kt` | 55-B · 55.125 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt` | 55-B · 55.125 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt` | 55-A · 55.124 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt` | 55-D · 55.127 · 限原单明确差量，纯 P2 须另启 |
| W096 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheBookModelResumeTest.kt` | 55-A · 55.124 · 该单夹具和独立断言 |
| W096 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheBookMutationTest.kt` | 55-F · 55.129 · 该单夹具和独立断言 |
| W096 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheChapterAttemptTest.kt` | 55-A · 55.124 · 该单夹具和独立断言 |
| W096 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheCoordinatorOrderTest.kt` | 55-B · 55.125 · 该单夹具和独立断言 |
| W096 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheDispatchReceiptTest.kt` | 55-D · 55.127 · 该单夹具和独立断言 |
| W096 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheOfflineReadbackTest.kt` | 55-E · 55.128 · 该单夹具和独立断言 |
| W096 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/cache/manage/CacheMaintenanceRulesTest.kt` | 55-E · 55.128 · 该单夹具和独立断言 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt` | 56-D · 56.130 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/WebDavReadingProgressRepository.kt` | 56-B · 56.128 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/gateway/ReadingProgressGateway.kt` | 56-B · 56.128 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/GetReadingProgressUseCase.kt` | 56-B · 56.128 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/UploadReadingProgressUseCase.kt` | 56-B · 56.128 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt` | 56-B · 56.128 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt` | 56-A · 56.121、56.127 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDavFile.kt` | 56-A · 56.121、56.127 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookContract.kt` | 56-C · 56.129 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt` | 56-C · 56.129 · 限原单明确差量，纯 P2 须另启 |
| W097 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadingProgressSyncDelegate.kt` | 56-C · 56.129 · 限原单明确差量，纯 P2 须另启 |
| W097 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/data/dao/ProgressDavCommitTest.kt` | 56-D · 56.130 · 该单夹具和独立断言 |
| W097 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/ProgressDavDecisionTest.kt` | 56-B · 56.128 · 该单夹具和独立断言 |
| W097 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/lib/webdav/ProgressDavResponseTest.kt` | 56-A · 56.127 · 该单夹具和独立断言 |
| W097 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReaderDavMenuTest.kt` | 56-C · 56.129 · 该单夹具和独立断言 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt` | 57-D · 57.121 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssReadRecordDao.kt` | 57-E · 57.122 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssSourceDao.kt` | 57-B · 57.119 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt` | 57-G · 57.124 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssArticleRepository.kt` | 57-D · 57.121 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssFavoriteRepository.kt` | 57-G · 57.124 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssReadRecordRepository.kt` | 57-E · 57.122 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceEditRepository.kt` | 57-B · 57.119 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceImporter.kt` | 57-A · 57.118 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt` | 57-A · 57.118 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/rss/Rss.kt` | 57-C · 57.120 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt` | 57-C · 57.120 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserDefault.kt` | 57-C · 57.120 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt` | 57-E · 57.122 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt` | 57-D · 57.121 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortRouteScreen.kt` | 57-E · 57.122 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt` | 57-E · 57.122 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesScreen.kt` | 57-G · 57.124 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesViewModel.kt` | 57-G · 57.124 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt` | 57-F · 57.123 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadRouteScreen.kt` | 57-F · 57.123 · 限原单明确差量，纯 P2 须另启 |
| W098 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/edit/RssSourceEditViewModel.kt` | 57-B · 57.119 · 限原单明确差量，纯 P2 须另启 |
| W098 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/RssOriginTransactionTest.kt` | 57-B · 57.119 · 该单夹具和独立断言 |
| W098 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/RssPageCommitTest.kt` | 57-D · 57.121 · 该单夹具和独立断言 |
| W098 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/feature/rss/source/RssImportTargetTest.kt` | 57-A · 57.118 · 该单夹具和独立断言 |
| W098 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/model/rss/RssAddressTest.kt` | 57-C · 57.120 · 该单夹具和独立断言 |
| W098 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/rss/article/RssReadProjectionTest.kt` | 57-E · 57.122 · 该单夹具和独立断言 |
| W098 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/rss/favorites/RssFavoriteCommitTest.kt` | 57-G · 57.124 · 该单夹具和独立断言 |
| W098 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/rss/read/RssDetailIdentityTest.kt` | 57-F · 57.123 · 该单夹具和独立断言 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt` | 58-C · 58.111 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt` | 58-B · 58.110 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt` | 58-B · 58.110 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderActionRepository.kt` | 58-B · 58.110 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt` | 58-A · 56.132、58.109 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/gateway/MangaReaderDataGateway.kt` | 58-A · 58.109 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaReaderSessionModels.kt` | 58-C · 58.111 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt` | 58-E · 58.113 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderContract.kt` | 58-D · 58.112 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderInteraction.kt` | 58-E · 58.113 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt` | 58-E · 58.113 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt` | 58-D · 58.112 · 限原单明确差量，纯 P2 须另启 |
| W099 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/DefaultMangaReaderSessionTest.kt` | 58-C · 58.111 · 该单夹具和独立断言 |
| W099 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/LocalMangaLoaderTest.kt` | 58-B · 58.110 · 该单夹具和独立断言 |
| W099 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/MangaChapterRefreshTest.kt` | 58-B · 58.110 · 该单夹具和独立断言 |
| W099 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/MangaReaderOpenTest.kt` | 58-A · 58.109 · 该单夹具和独立断言 |
| W099 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaPositionCommitTest.kt` | 58-D · 58.112 · 该单夹具和独立断言 |
| W099 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderInteractionTest.kt` | 58-E · 58.113 · 该单夹具和独立断言 |
| W099 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaViewportCommitTest.kt` | 58-E · 58.113 · 该单夹具和独立断言 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/MangaLocalEngine.kt` | 59-E · 59.104 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt` | 59-C · 59.102 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPageComposer.kt` | 59-B · 59.101 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt` | 59-B · 59.101 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt` | 59-A · 59.100、59.110 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/di/appModule.kt` | 59-C · 59.102 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/gateway/MangaTranslationGateway.kt` | 59-A · 59.100 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaGlossarySheet.kt` | 59-D · 59.103 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationContract.kt` | 59-D · 59.103 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt` | 59-D · 59.103 · 限原单明确差量，纯 P2 须另启 |
| W100 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/engine/UnavailableMangaLocalEngineTest.kt` | 59-E · 59.104 · 该单夹具和独立断言 |
| W100 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrTest.kt` | 59-C · 59.102 · 该单夹具和独立断言 |
| W100 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaPageComposerTest.kt` | 59-B · 59.101 · 该单夹具和独立断言 |
| W100 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationImagesTest.kt` | 59-B · 59.101 · 该单夹具和独立断言 |
| W100 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepositoryTest.kt` | 59-A · 59.100 · 该单夹具和独立断言 |
| W100 | 现有 | `libraries/reader/app/src/test/java/io/legado/app/feature/manga/translation/MangaTranslationViewModelTest.kt` | 59-D 串 02-D · 59.103 · 该单夹具和独立断言 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt` | 60-A · 60.101 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudSpeechModels.kt` | 60-A · 60.101 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/SpeechVoiceRouter.kt` | 60-A · 60.101 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderTtsBridge.kt` | 60-E · 60.112 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastSpeechOverlay.kt` | 60-A · 60.101 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastSplitter.kt` | 60-A · 60.101 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoiceAudition.kt` | 60-G · 60.121 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt` | 60-D · 60.111 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudBgmPlayer.kt` | 60-F · 60.120 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudEffectPlayer.kt` | 60-F · 60.120 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt` | 60-B · 60.103 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt` | 60-C · 56.132、60.104 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/service/TTSReadAloudService.kt` | 60-B · 60.103 · 限原单明确差量，纯 P2 须另启 |
| W101 | 现有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/VoiceAuditionButton.kt` | 60-G · 60.121 · 限原单明确差量，纯 P2 须另启 |
| W101 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/domain/model/readaloud/CastRouteAndOffsetTest.kt` | 60-A · 60.123 · 该单夹具和独立断言 |
| W101 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderProfileIdentityTest.kt` | 60-E · 60.123 · 该单夹具和独立断言 |
| W101 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/AudioDownloadCommitTest.kt` | 60-D · 60.123 · 该单夹具和独立断言 |
| W101 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/ReadAloudAuxTrackTest.kt` | 60-F · 60.123 · 该单夹具和独立断言 |
| W101 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/service/CastRefreshPositionTest.kt` | 60-B · 60.123 · 该单夹具和独立断言 |
| W101 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/service/readaloud/ReadAloudDavReceiptTest.kt` | 60-C · 60.123 · 该单夹具和独立断言 |
| W101 | 拟增 | `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/VoiceAuditionRequestTest.kt` | 60-G · 60.123 · 该单夹具和独立断言 |
| W102 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt` | 61C 串 11 · 61.97 · 限原单明确差量，纯 P2 须另启 |
| W102 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt` | 61C 串 19 · 61.97 · 限原单明确差量，纯 P2 须另启 |
| W102 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt` | 61C · 61.97、94.119 · 限原单明确差量，纯 P2 须另启 |
| W102 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt` | 61D · 61.98 · 限原单明确差量，纯 P2 须另启 |
| W102 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt` | 61D · 61.98、67.112 · 限原单明确差量，纯 P2 须另启 |
| W102 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/settings/screens/ChatImportOutcome61Test.kt` | 61D · 61.98 · 该单夹具和独立断言 |
| W103 | 现有 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt` | 62-C · 62.123、83.96、88.113 · 限原单明确差量，纯 P2 须另启 |
| W103 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt` | 62-A · 62.121 · 限原单明确差量，纯 P2 须另启 |
| W103 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt` | 62-F · 62.134、66.104 · 限原单明确差量，纯 P2 须另启 |
| W103 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt` | 62-F · 62.134 · 限原单明确差量，纯 P2 须另启 |
| W103 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt` | 62-E · 62.133 · 限原单明确差量，纯 P2 须另启 |
| W103 | 拟增 | `apps/android/src/main/java/com/kiyori/runtime/chat/UserMediaDisplay.kt` | 62-G · 62.138 · 限原单明确差量，纯 P2 须另启 |
| W103 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/floating/FloatingAttachmentOwnershipTest.kt` | 62-C · 62.123 · 该单夹具和独立断言 |
| W103 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/services/core/AttachmentPreparationTest.kt` | 62-A · 62.121 · 该单夹具和独立断言 |
| W103 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MediaRequestCompletenessTest.kt` | 62-F · 62.134 · 该单夹具和独立断言 |
| W103 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MnnAttachmentPreparationTest.kt` | 62-E · 62.133 · 该单夹具和独立断言 |
| W103 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/chat/DirectAttachmentAdmissionTest.kt` | 62-D · 62.127 · 该单夹具和独立断言 |
| W103 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/chat/UserMediaDisplayTest.kt` | 62-G · 62.138 · 该单夹具和独立断言 |
| W104 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/platform/services/core/PersonaSwitchRequestTest.kt` | 63-D · 63.154 · 该单夹具和独立断言 |
| W104 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt` | 63-B · 63.127 · 限原单明确差量，纯 P2 须另启 |
| W104 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt` | 63-A · 63.126 · 限原单明确差量，纯 P2 须另启 |
| W104 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/PromptActivationCoordinator.kt` | 63-B · 63.127 · 限原单明确差量，纯 P2 须另启 |
| W104 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt` | 63-A · 63.126 · 限原单明确差量，纯 P2 须另启 |
| W104 | 现有 | `apps/android/src/main/java/com/kiyori/integration/http/bridge/WebChatManagementBridge.kt` | 63-B · 63.130 · 限原单明确差量，纯 P2 须另启 |
| W104 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt` | 63-C · 61.104、62.122、62.128、62.131、63.142、70.94、88.126、94.113 · 限原单明确差量，纯 P2 须另启 |
| W104 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt` | 63-C · 62.128、62.131、63.142、67.112、70.94、88.126 · 限原单明确差量，纯 P2 须另启 |
| W104 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt` | 63-D · 63.154、66.104、70.99、95.128 · 限原单明确差量，纯 P2 须另启 |
| W104 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt` | 63-D · 62.129、63.154、63.158、66.104、70.99、73.125、95.128 · 限原单明确差量，纯 P2 须另启 |
| W104 | 拟增 | `apps/android/src/test/java/com/kiyori/data/preferences/PersonaCatalogConsistencyTest.kt` | 63-A · 63.126 · 该单夹具和独立断言 |
| W104 | 拟增 | `apps/android/src/test/java/com/kiyori/data/preferences/PromptActivationOutcomeTest.kt` | 63-B · 63.127 · 该单夹具和独立断言 |
| W104 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/services/core/GroupPersonaAdmissionTest.kt` | 63-C · 63.142 · 该单夹具和独立断言 |
| W104 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/PersonaRequestProjectionTest.kt` | 63-D · 63.154 · 该单夹具和独立断言 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt` | 64-D · 64.124 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigModelBindingCoordinator.kt` | 64-C · 64.123 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/FunctionalConfigScreen.kt` | 64-F · 64.126 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt` | 64-E · 64.125 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt` | 64-B · 64.122 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProvider.kt` | 64-D · 64.124 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt` | 64-F · 64.117、64.126 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt` | 64-A · 64.121、65.144 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimiterRegistry.kt` | 64-A · 64.121 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestConcurrencyRegistry.kt` | 64-A · 64.121 · 限原单明确差量，纯 P2 须另启 |
| W105 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/SlidingWindowRateLimiter.kt` | 64-A · 64.121 · 限原单明确差量，纯 P2 须另启 |
| W105 | 拟增 | `apps/android/src/test/java/com/kiyori/data/preferences/ModelBindingReadIsolationTest.kt` | 64-C · 64.123 · 该单夹具和独立断言 |
| W105 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/settings/sections/RequestQueueInputTest.kt` | 64-E · 64.125 · 该单夹具和独立断言 |
| W105 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManagerConfigRefreshTest.kt` | 64-B · 64.122 · 该单夹具和独立断言 |
| W105 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ConfigAdmissionTest.kt` | 64-A · 64.121 · 该单夹具和独立断言 |
| W105 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/InferenceAdmissionBoundaryTest.kt` | 64-F · 64.126 · 该单夹具和独立断言 |
| W105 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RotationPositionTest.kt` | 64-D · 64.124 · 该单夹具和独立断言 |
| W106 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/data/repository/UsageStorage65Test.kt` | 65B · 65.128 · 该单夹具和独立断言 |
| W106 | 拟增 | `apps/android/src/main/java/com/kiyori/data/repository/UsageReadProjection65.kt` | 65B · 65.128 · 限原单明确差量，纯 P2 须另启 |
| W106 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt` | 65C · 65.136、65.140 · 限原单明确差量，纯 P2 须另启 |
| W106 | 现有 | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/UsagePresentation.kt` | 65D · 65.142 · 限原单明确差量，纯 P2 须另启 |
| W106 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt` | 65A · 65.124、73.125 · 限原单明确差量，纯 P2 须另启 |
| W106 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/UsageReadProjection65Test.kt` | 65B · 65.128 · 该单夹具和独立断言 |
| W106 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/settings/screens/UsagePricing65Test.kt` | 65C · 65.136 · 该单夹具和独立断言 |
| W106 | 拟增 | `apps/android/src/test/java/com/kiyori/integration/ai/accounts/QuotaWindow65Test.kt` | 65D · 65.142 · 该单夹具和独立断言 |
| W106 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgUsageFold65Test.kt` | 65A · 65.124 · 该单夹具和独立断言 |
| W107 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt` | 66-C · 66.97、69.136、70.89、79.94、92.115、95.128 · 限原单明确差量，纯 P2 须另启 |
| W107 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidence.kt` | 66-B · 66.93 · 限原单明确差量，纯 P2 须另启 |
| W107 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt` | 66-B · 66.93 · 限原单明确差量，纯 P2 须另启 |
| W107 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt` | 66-A · 66.90 · 限原单明确差量，纯 P2 须另启 |
| W107 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt` | 66-A · 66.90 · 限原单明确差量，纯 P2 须另启 |
| W107 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt` | 66-C · 66.97、69.136、70.89、79.94、92.115、95.128 · 限原单明确差量，纯 P2 须另启 |
| W107 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/HostedSearchDeliveryTest.kt` | 66-C · 66.97 · 该单夹具和独立断言 |
| W107 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/HostedSearchReplayTest.kt` | 66-C · 66.97 · 该单夹具和独立断言 |
| W107 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchCardinalityTest.kt` | 66-B · 66.93 · 该单夹具和独立断言 |
| W107 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchIntegrityTest.kt` | 66-A · 66.90 · 该单夹具和独立断言 |
| W108 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt` | 67-C · 67.96 · 限原单明确差量，纯 P2 须另启 |
| W108 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt` | 67-D · 67.97 · 限原单明确差量，纯 P2 须另启 |
| W108 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt` | 67-A · 67.94 · 限原单明确差量，纯 P2 须另启 |
| W108 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt` | 67-B · 67.95 · 限原单明确差量，纯 P2 须另启 |
| W108 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/MemoryGovernance67Test.kt` | 67-C · 67.96 · 该单夹具和独立断言 |
| W108 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryExtraction67Test.kt` | 67-B · 67.95 · 该单夹具和独立断言 |
| W108 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryQueue67Test.kt` | 67-A · 67.94 · 该单夹具和独立断言 |
| W108 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryRebuild67Test.kt` | 67-D · 67.97 · 该单夹具和独立断言 |
| W109 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/data/repository/MemoryQueryReadContractTest.kt` | 68-A · 68.106 · 该单夹具和独立断言 |
| W109 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt` | 68-B · 68.107 · 限原单明确差量，纯 P2 须另启 |
| W109 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt` | 68-C · 68.108 · 限原单明确差量，纯 P2 须另启 |
| W109 | 现有 | `apps/android/src/test/java/com/kiyori/data/repository/MemoryRetrievalScorerTest.kt` | 68-B · 68.107 · 该单夹具和独立断言 |
| W109 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursorsTest.kt` | 68-C · 68.108 · 该单夹具和独立断言 |
| W110 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycle.kt` | 69-B · 69.116 · 限原单明确差量，纯 P2 须另启 |
| W110 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt` | 69-A · 66.99、69.115、69.134、92.115 · 限原单明确差量，纯 P2 须另启 |
| W110 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublication.kt` | 69-C · 69.117 · 限原单明确差量，纯 P2 须另启 |
| W110 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt` | 69-D · 69.118 · 限原单明确差量，纯 P2 须另启 |
| W110 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolDeliveryBudgetTest.kt` | 69-D · 69.118 · 该单夹具和独立断言 |
| W110 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycleTest.kt` | 69-B · 69.116 · 该单夹具和独立断言 |
| W110 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolLedgerDeliveryTest.kt` | 69-E · 69.119 · 该单夹具和独立断言 |
| W110 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublicationTest.kt` | 69-C · 69.117 · 该单夹具和独立断言 |
| W111 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt` | 70-D · 66.104、69.136、70.100、79.94、92.115、95.128 · 限原单明确差量，纯 P2 须另启 |
| W111 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexCompactionCoordinator.kt` | 70-E · 70.104 · 限原单明确差量，纯 P2 须另启 |
| W111 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt` | 70-E · 70.104 · 限原单明确差量，纯 P2 须另启 |
| W111 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/CompactionSliceChainTest.kt` | 70-A · 70.93 · 该单夹具和独立断言 |
| W111 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/services/core/CompactionSendBoundaryTest.kt` | 70-B · 70.94 · 该单夹具和独立断言 |
| W111 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjectionTest.kt` | 70-D · 70.100 · 该单夹具和独立断言 |
| W111 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/SummaryPromptPipelineTest.kt` | 70-C · 70.99 · 该单夹具和独立断言 |
| W111 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexCompactionReceiptTest.kt` | 70-E · 70.104 · 该单夹具和独立断言 |
| W112 | 现有 | `apps/android/src/androidTest/java/com/kiyori/runtime/workflows/WorkflowExecutorAndroidTest.kt` | 71-A · 71.129 · 该单夹具和独立断言 |
| W112 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt` | 71-D · 71.132 · 限原单明确差量，纯 P2 须另启 |
| W112 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt` | 71-E · 71.134 · 限原单明确差量，纯 P2 须另启 |
| W112 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/WorkflowRunAdmissionTest.kt` | 71-B · 71.130 · 该单夹具和独立断言 |
| W112 | 拟增 | `apps/android/src/test/java/com/kiyori/data/repository/WorkflowRunRecordTest.kt` | 71-B · 71.130 · 该单夹具和独立断言 |
| W112 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/workflows/WorkflowPlanReconciliationTest.kt` | 71-C · 71.131 · 该单夹具和独立断言 |
| W113 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt` | 72-C · 72.108、73.125 · 限原单明确差量，纯 P2 须另启 |
| W113 | 拟增 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgCandidateIdentity.kt` | 72-A · 72.103 · 限原单明确差量，纯 P2 须另启 |
| W113 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt` | 72-B · 72.104 · 限原单明确差量，纯 P2 须另启 |
| W113 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt` | 72-D · 72.118 · 限原单明确差量，纯 P2 须另启 |
| W113 | 拟增 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgRegistrySnapshot.kt` | 72-C · 72.108 · 限原单明确差量，纯 P2 须另启 |
| W113 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerRefreshLifecycleContractTest.kt` | 72-E · 72.119 · 该单夹具和独立断言 |
| W113 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgCandidateIdentityTest.kt` | 72-A · 72.103 · 该单夹具和独立断言 |
| W113 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrderTest.kt` | 72-B · 72.104 · 该单夹具和独立断言 |
| W113 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManagerTest.kt` | 72-D · 72.118 · 该单夹具和独立断言 |
| W113 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgRegistryLifecycleTest.kt` | 72-E · 72.119 · 该单夹具和独立断言 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt` | 73-B · 73.109 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt` | 73-D · 73.115 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/lifecycle/AppLifecycleHookPluginRegistry.kt` | 73-D · 73.115 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolbox/ToolboxPlugin.kt` | 73-D · 73.115 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt` | 73-A · 73.105 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt` | 73-G · 73.123 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatRuntimeHookBridge.kt` | 73-B · 73.109 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatViewHookBridge.kt` | 73-D · 73.115 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt` | 73-C · 73.113 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookExecutionBudget.kt` | 73-A · 73.105 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgPromptHookBridge.kt` | 73-A · 73.105 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgSummaryHookBridge.kt` | 73-A · 73.105 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt` | 73-E · 73.117 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSync.kt` | 73-F · 73.121 · 限原单明确差量，纯 P2 须另启 |
| W114 | 现有 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt` | 73-F 串 39-M18 · 73.121 · 限原单明确差量，纯 P2 须另启 |
| W114 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookClock73Test.kt` | 73-B · 73.109 · 该单夹具和独立断言 |
| W114 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookDialog73Test.kt` | 73-G · 73.123 · 该单夹具和独立断言 |
| W114 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookInput73Test.kt` | 73-A · 73.105 · 该单夹具和独立断言 |
| W114 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookLifecycle73Test.kt` | 73-E · 73.117 · 该单夹具和独立断言 |
| W114 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookReplay73Test.kt` | 73-D · 73.115 · 该单夹具和独立断言 |
| W114 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookReply73Test.kt` | 73-C · 73.113 · 该单夹具和独立断言 |
| W114 | 拟增 | `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeEdit73Test.kt` | 73-F · 73.121 · 该单夹具和独立断言 |
| W115 | 现有 | `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt` | 74-B · 74.103 · 限原单明确差量，纯 P2 须另启 |
| W115 | 现有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt` | 74-C · 74.105 · 限原单明确差量，纯 P2 须另启 |
| W115 | 现有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt` | 74-A · 74.98 · 限原单明确差量，纯 P2 须另启 |
| W115 | 现有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPSharedSession.kt` | 74-D · 74.110 · 限原单明确差量，纯 P2 须另启 |
| W115 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt` | 74-C · 74.105 · 限原单明确差量，纯 P2 须另启 |
| W115 | 拟增 | `apps/android/src/test/java/com/kiyori/data/mcp/McpCatalogPublicationTest.kt` | 74-B · 74.103 · 该单夹具和独立断言 |
| W115 | 拟增 | `apps/android/src/test/java/com/kiyori/data/mcp/McpRuntimeStatusTest.kt` | 74-B · 74.103 · 该单夹具和独立断言 |
| W115 | 拟增 | `apps/android/src/test/java/com/kiyori/data/mcp/plugins/McpDeploymentLifecycleTest.kt` | 74-A · 74.98 · 该单夹具和独立断言 |
| W115 | 拟增 | `apps/android/src/test/java/com/kiyori/data/mcp/plugins/McpSharedSessionLifecycleTest.kt` | 74-D · 74.110 · 该单夹具和独立断言 |
| W115 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/mcp/McpSessionLifecycleTest.kt` | 74-C · 74.105 · 该单夹具和独立断言 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt` | 75-C · 75.94 · 限原单明确差量，纯 P2 须另启 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt` | 75-B · 75.93 · 限原单明确差量，纯 P2 须另启 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketBrowseEntryMappers.kt` | 75-F · 75.104 · 限原单明确差量，纯 P2 须另启 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketDownloadFiles.kt` | 75-B · 75.93 · 限原单明确差量，纯 P2 须另启 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt` | 75-D · 75.98 · 限原单明确差量，纯 P2 须另启 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt` | 75-E · 75.99 · 限原单明确差量，纯 P2 须另启 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallStateStore.kt` | 75-F · 75.104 · 限原单明确差量，纯 P2 须另启 |
| W116 | 拟增 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketSelectionRules.kt` | 75-A · 75.92 · 限原单明确差量，纯 P2 须另启 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt` | 75-F · 75.104 · 限原单明确差量，纯 P2 须另启 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt` | 75-F · 75.104 · 限原单明确差量，纯 P2 须另启 |
| W116 | 现有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketDetailEntryScreen.kt` | 75-F · 75.104 · 限原单明确差量，纯 P2 须另启 |
| W116 | 拟增 | `apps/android/src/main/res/values-en/strings_market_install_75.xml` | 75-G · 75.105 · 按已有语言资源合同接入 |
| W116 | 拟增 | `apps/android/src/main/res/values-es/strings_market_install_75.xml` | 75-G · 75.105 · 按已有语言资源合同接入 |
| W116 | 拟增 | `apps/android/src/main/res/values-id/strings_market_install_75.xml` | 75-G · 75.105 · 按已有语言资源合同接入 |
| W116 | 拟增 | `apps/android/src/main/res/values-ko/strings_market_install_75.xml` | 75-G · 75.105 · 按已有语言资源合同接入 |
| W116 | 拟增 | `apps/android/src/main/res/values-ms/strings_market_install_75.xml` | 75-G · 75.105 · 按已有语言资源合同接入 |
| W116 | 拟增 | `apps/android/src/main/res/values-pt-rBR/strings_market_install_75.xml` | 75-G · 75.105 · 按已有语言资源合同接入 |
| W116 | 拟增 | `apps/android/src/main/res/values-pt/strings_market_install_75.xml` | 75-G · 75.105 · 按已有语言资源合同接入 |
| W116 | 拟增 | `apps/android/src/main/res/values/strings_market_install_75.xml` | 75-G · 75.105 · 按已有语言资源合同接入 |
| W116 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketArtifactAttemptTest.kt` | 75-B · 75.93 · 该单夹具和独立断言 |
| W116 | 现有 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketBrowseLoadingTest.kt` | 75-F · 75.104 · 该单夹具和独立断言 |
| W116 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketCrossPageTest.kt` | 75-F · 75.104 · 该单夹具和独立断言 |
| W116 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketDownloadHandoffTest.kt` | 75-B · 75.93 · 该单夹具和独立断言 |
| W116 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketInstallProjectionTest.kt` | 75-E · 75.99 · 该单夹具和独立断言 |
| W116 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketInstallReceiptTest.kt` | 75-D · 75.98 · 该单夹具和独立断言 |
| W116 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketRepoSourceTest.kt` | 75-C · 75.94 · 该单夹具和独立断言 |
| W116 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketSelectionTest.kt` | 75-A · 75.92 · 该单夹具和独立断言 |
| W117 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/feature/chat/details/WorkspaceEditorSessionAndroidTest.kt` | 76-E · 76.85 · 该单夹具和独立断言 |
| W117 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/feature/chat/webview/workspace/editor/WorkspaceEditorInputAndroidTest.kt` | 76-B · 76.76 · 该单夹具和独立断言 |
| W117 | 现有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt` | 76-D · 76.81 · 限原单明确差量，纯 P2 须另启 |
| W117 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt` | 76-C · 76.80 · 限原单明确差量，纯 P2 须另启 |
| W117 | 拟增 | `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceEditSession.kt` | 76-E · 76.85 · 限原单明确差量，纯 P2 须另启 |
| W117 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt` | 76-B · 76.76 · 限原单明确差量，纯 P2 须另启 |
| W117 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt` | 76-B · 76.76 · 限原单明确差量，纯 P2 须另启 |
| W117 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorState.kt` | 76-A · 76.75 · 限原单明确差量，纯 P2 须另启 |
| W117 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceChangesParserTest.kt` | 76-C · 76.80 · 该单夹具和独立断言 |
| W117 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceSnapshotProofTest.kt` | 76-D · 76.81 · 该单夹具和独立断言 |
| W117 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceTextProjectionTest.kt` | 76-C · 76.80 · 该单夹具和独立断言 |
| W117 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/editor/EditorIncrementalLayoutTest.kt` | 76-B · 76.76 · 该单夹具和独立断言 |
| W117 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorStateTest.kt` | 76-A · 76.75 · 该单夹具和独立断言 |
| W118 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptStorageSyncTest.kt` | 77-C · 77.99 · 该单夹具和独立断言 |
| W118 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt` | 77-C · 77.99 · 限原单明确差量，纯 P2 须另启 |
| W118 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStore.kt` | 77-D · 77.100 · 限原单明确差量，纯 P2 须另启 |
| W118 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt` | 77-A · 77.97 · 限原单明确差量，纯 P2 须另启 |
| W118 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStore.kt` | 77-E · 77.101 · 限原单明确差量，纯 P2 须另启 |
| W118 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptMetadataParser.kt` | 77-A · 77.97 · 限原单明确差量，纯 P2 须另启 |
| W118 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptPageStatusPolicy.kt` | 77-B · 77.98 · 限原单明确差量，纯 P2 须另启 |
| W118 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStoreTest.kt` | 77-D · 77.100 · 该单夹具和独立断言 |
| W118 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/storage/UserscriptUpdateSourceTest.kt` | 77-A · 77.97 · 该单夹具和独立断言 |
| W118 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/storage/UserscriptValueCommitTest.kt` | 77-A · 77.97 · 该单夹具和独立断言 |
| W118 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStoreTest.kt` | 77-E · 77.101 · 该单夹具和独立断言 |
| W118 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/UserscriptPageStatusPolicyTest.kt` | 77-B · 77.98 · 该单夹具和独立断言 |
| W119 | 现有 | `apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt` | 78-B · 78.108 · 限原单明确差量，纯 P2 须另启 |
| W119 | 现有 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt` | 78-C · 78.109 · 限原单明确差量，纯 P2 须另启 |
| W119 | 现有 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt` | 78-C · 78.109 · 限原单明确差量，纯 P2 须另启 |
| W119 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt` | 78-A · 78.107 · 限原单明确差量，纯 P2 须另启 |
| W119 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/browser/BookmarkImportTransferTest.kt` | 78-B · 78.108 · 该单夹具和独立断言 |
| W119 | 现有 | `apps/android/src/test/java/com/kiyori/feature/browser/BrowserModalUiTest.kt` | 78-C · 78.109 · 该单夹具和独立断言 |
| W119 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserLibraryTransactionTest.kt` | 78-A · 78.107 · 该单夹具和独立断言 |
| W120 | 现有生成物 | `extensions/office_suite/dist/shared/runtime.js` | 79-D 仅再生 · 79.104 · 同目录 runtime.ts 同批生成，禁止手改 |
| W120 | 现有 | `extensions/office_suite/resources/runtime/kiyori_office/office.py` | 79-G · 79.110 · 限原单明确差量，纯 P2 须另启 |
| W120 | 现有 | `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py` | 79-F · 79.106 · 限原单明确差量，纯 P2 须另启 |
| W120 | 现有 | `extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py` | 79-E · 79.105 · 限原单明确差量，纯 P2 须另启 |
| W120 | 现有 | `extensions/office_suite/resources/runtime/kiyori_office/paths.py` | 79-C · 79.103 · 限原单明确差量，纯 P2 须另启 |
| W120 | 现有 | `extensions/office_suite/resources/runtime/kiyori_office/protocol.py` | 79-B · 79.99 · 限原单明确差量，纯 P2 须另启 |
| W120 | 现有 | `extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py` | 79-E · 79.105 · 限原单明确差量，纯 P2 须另启 |
| W120 | 现有 | `extensions/office_suite/resources/runtime/kiyori_office/readers/pptx_reader.py` | 79-I · 79.112 · 限原单明确差量，纯 P2 须另启 |
| W120 | 拟增 | `extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py` | 79-A · 79.98 · 该单夹具和独立断言 |
| W120 | 现有 | `extensions/office_suite/resources/runtime/kiyori_office/validate.py` | 79-H · 79.111 · 限原单明确差量，纯 P2 须另启 |
| W120 | 现有 | `extensions/office_suite/src/shared/runtime.ts` | 79-D · 79.104 · 限原单明确差量，纯 P2 须另启 |
| W120 | 拟增 | `tools/example_packages/office_roundtrip.test.mjs` | 79-A · 79.98 · 该单夹具和独立断言 |
| W121 | 现有 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt` | 80-A · 80.97 · 限原单明确差量，纯 P2 须另启 |
| W121 | 现有 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt` | 80-B · 80.98 · 限原单明确差量，纯 P2 须另启 |
| W121 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt` | 80-C · 80.99 · 限原单明确差量，纯 P2 须另启 |
| W121 | 拟增 | `apps/android/src/test/java/com/kiyori/integration/http/ExternalSettlementTest.kt` | 80-B · 80.98 · 该单夹具和独立断言 |
| W121 | 拟增 | `apps/android/src/test/java/com/kiyori/integration/http/ExternalSseLifecycleTest.kt` | 80-B · 80.98 · 该单夹具和独立断言 |
| W121 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ExternalTurnReceiptTest.kt` | 80-C · 80.99 · 该单夹具和独立断言 |
| W122 | 现有 | `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt` | 81-G · 81.110 · 限原单明确差量，纯 P2 须另启 |
| W122 | 现有 | `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt` | 81-G · 81.110 · 限原单明确差量，纯 P2 须另启 |
| W122 | 现有 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt` | 81-E · 81.104 · 限原单明确差量，纯 P2 须另启 |
| W122 | 现有 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt` | 81-D · 81.102 · 限原单明确差量，纯 P2 须另启 |
| W122 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt` | 81-F · 81.108 · 限原单明确差量，纯 P2 须另启 |
| W122 | 拟增 | `apps/android/src/test/java/com/kiyori/data/anima/AnimaExtraResumeTest.kt` | 81-G · 81.110 · 该单夹具和独立断言 |
| W122 | 拟增 | `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageImportRecoveryTest.kt` | 81-D · 81.102 · 该单夹具和独立断言 |
| W122 | 拟增 | `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageLibraryReceiptTest.kt` | 81-E · 81.104 · 该单夹具和独立断言 |
| W122 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/imagegeneration/LocalImageTransferLifecycleTest.kt` | 81-F · 81.108 · 该单夹具和独立断言 |
| W122 | 拟增 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ModelDeliveryReceiptTest.kt` | 81-A · 81.89 · 该单夹具和独立断言 |
| W122 | 拟增 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ModelMoveReceiptTest.kt` | 81-C · 81.96 · 该单夹具和独立断言 |
| W122 | 拟增 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ModelTransferBoundaryTest.kt` | 81-B · 81.94 · 该单夹具和独立断言 |
| W123 | 现有 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt` | 82-C · 81.85、82.94 · 限原单明确差量，纯 P2 须另启 |
| W123 | 现有 | `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageFlexibleCanvasTest.kt` | 82-C · 82.94 · 该单夹具和独立断言 |
| W123 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt` | 82-A · 82.88 · 限原单明确差量，纯 P2 须另启 |
| W123 | 现有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogSummary.kt` | 82-B · 82.93 · 限原单明确差量，纯 P2 须另启 |
| W123 | 现有 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/GenerationLogStoreTest.kt` | 82-A · 82.88 · 该单夹具和独立断言 |
| W123 | 拟增 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/GenerationLogSummaryTest.kt` | 82-B · 82.93 · 该单夹具和独立断言 |
| W123 | 现有 | `tools/local_image_generation/native/anima_flexible_cache_test.cpp` | 82-D · 82.98 · 限原单明确差量，纯 P2 须另启 |
| W123 | 现有 | `tools/local_image_generation/native/anima_flexible_cache.hpp` | 82-D · 82.98 · 限原单明确差量，纯 P2 须另启 |
| W123 | 现有 | `tools/local_image_generation/native/anima_flexible_pipeline.hpp` | 82-D · 82.98 · 限原单明确差量，纯 P2 须另启 |
| W124 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarBindingTest.kt` | 83-C · 83.89 · 该单夹具和独立断言 |
| W124 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarEmotionPrivacyTest.kt` | 83-F · 83.84 · 该单夹具和独立断言 |
| W124 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarErrorTest.kt` | 83-D · 83.91 · 该单夹具和独立断言 |
| W124 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarLifecycleTest.kt` | 83-B · 83.88 · 该单夹具和独立断言 |
| W124 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarMotionTest.kt` | 83-E · 83.95 · 该单夹具和独立断言 |
| W124 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarStorageTest.kt` | 83-A · 83.83 · 该单夹具和独立断言 |
| W124 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarVisibilityTest.kt` | 83-E · 83.95 · 该单夹具和独立断言 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/AvatarConfigPersistence.kt` | 83-A · 83.83 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt` | 83-A · 83.83 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt` | 83-C · 83.89、88.114 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt` | 83-F · 83.84 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/common/factory/AvatarRendererFactory.kt` | 83-D · 83.91 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/common/view/AvatarView.kt` | 83-D · 83.91 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarRendererFactoryImpl.kt` | 83-D · 83.91 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/view/FbxRenderer.kt` | 83-D · 83.91 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfRenderer.kt` | 83-D · 83.91 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt` | 83-B · 83.88 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/control/MmdAvatarController.kt` | 83-E · 83.95 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/view/MmdRenderer.kt` | 83-D · 83.91、83.95 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/control/Mp4AvatarController.kt` | 83-E · 83.95 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/view/Mp4Renderer.kt` | 83-E · 83.95 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/control/WebPAvatarController.kt` | 83-E · 83.95 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/view/WebPRenderer.kt` | 83-E · 83.95 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/main/java/com/kiyori/ui/components/ManagedDragonBonesView.kt` | 83-C · 83.89 · 限原单明确差量，纯 P2 须另启 |
| W124 | 现有 | `apps/android/src/test/java/com/kiyori/data/repository/AvatarConfigPersistenceTest.kt` | 83-A · 83.83 · 该单夹具和独立断言 |
| W124 | 现有 | `libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdGlSurfaceView.kt` | 83-E · 83.95 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt` | 84-C · 84.100 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDrawers.kt` | 84-B · 84.99 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt` | 84-D · 84.101 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt` | 84-C · 84.100 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt` | 84-C · 84.100 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt` | 84-A · 84.98 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt` | 84-B · 84.99 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalMetadata.kt` | 84-D · 84.101 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicPlaylistDuplicates.kt` | 84-B · 84.99 · 限原单明确差量，纯 P2 须另启 |
| W125 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt` | 84-C · 84.100、84.109 · 限原单明确差量，纯 P2 须另启 |
| W125 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicLocalTagRefreshTest.kt` | 84-D · 84.101 · 该单夹具和独立断言 |
| W125 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicBackupPreviewTest.kt` | 84-C · 84.100 · 该单夹具和独立断言 |
| W125 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicLibraryCommitTest.kt` | 84-C · 84.100 · 该单夹具和独立断言 |
| W125 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicListBackupTest.kt` | 84-A · 84.98 · 该单夹具和独立断言 |
| W125 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicLocalLibraryTest.kt` | 84-B · 84.99 · 该单夹具和独立断言 |
| W125 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicPlaylistDuplicatesTest.kt` | 84-B · 84.99 · 该单夹具和独立断言 |
| W126 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/player/PlayerTimedTextAndroidTest.kt` | 85-B · 85.78 · 该单夹具和独立断言 |
| W126 | 现有 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt` | 85-A · 85.77 · 限原单明确差量，纯 P2 须另启 |
| W126 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt` | 85-D · 85.83 · 限原单明确差量，纯 P2 须另启 |
| W126 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt` | 85-C · 85.80 · 限原单明确差量，纯 P2 须另启 |
| W126 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerModels.kt` | 85-A · 85.77 · 限原单明确差量，纯 P2 须另启 |
| W126 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSettingsStore.kt` | 85-C · 85.80 · 限原单明确差量，纯 P2 须另启 |
| W126 | 拟增 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerTimedTextPolicy.kt` | 85-B · 85.78 · 限原单明确差量，纯 P2 须另启 |
| W126 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/player/PlayerCompanionSearchTest.kt` | 85-D · 85.83 · 该单夹具和独立断言 |
| W126 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/player/PlayerDanmakuClockTest.kt` | 85-A · 85.77 · 该单夹具和独立断言 |
| W126 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/player/PlayerShieldLedgerTest.kt` | 85-C · 85.80 · 该单夹具和独立断言 |
| W126 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/player/PlayerTrackIntentTest.kt` | 85-B · 85.78 · 该单夹具和独立断言 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt` | 86-D · 86.82 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt` | 86-C · 86.81 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliHubScreen.kt` | 86-D · 86.82 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt` | 86-C · 86.81 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliResourceScreen.kt` | 86-C · 86.81 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliComments.kt` | 86-B · 86.80 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliCommentsController.kt` | 86-B · 86.80 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt` | 86-A · 86.79 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryController.kt` | 86-B · 86.80 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt` | 86-A · 86.79 · 限原单明确差量，纯 P2 须另启 |
| W127 | 现有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliVideoSearchController.kt` | 86-B · 86.80 · 限原单明确差量，纯 P2 须另启 |
| W127 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/bilibili/BiliCatalogSessionTest.kt` | 86-D · 86.82 · 该单夹具和独立断言 |
| W127 | 现有 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliBrowseTest.kt` | 86-D · 86.82 · 该单夹具和独立断言 |
| W127 | 现有 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliCommentsTest.kt` | 86-B · 86.80 · 该单夹具和独立断言 |
| W127 | 现有 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliLibraryTest.kt` | 86-A · 86.79 · 该单夹具和独立断言 |
| W127 | 现有 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliVideoSearchTest.kt` | 86-B · 86.80 · 该单夹具和独立断言 |
| W128 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/api/voice/relay/RelayOutput87Test.kt` | 87-G · 87.124 · 该单夹具和独立断言 |
| W128 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/runtime/api/voice/TtsImport87Test.kt` | 87-F · 87.118 · 该单夹具和独立断言 |
| W128 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt` | 87-B · 87.105、88.133 · 限原单明确差量，纯 P2 须另启 |
| W128 | 现有 | `apps/android/src/main/java/com/kiyori/platform/util/TtsSegmenter.kt` | 87-C · 87.115 · 限原单明确差量，纯 P2 须另启 |
| W128 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt` | 87-E · 87.117 · 限原单明确差量，纯 P2 须另启 |
| W128 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt` | 87-H · 87.125 · 限原单明确差量，纯 P2 须另启 |
| W128 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt` | 87-G · 87.124 · 限原单明确差量，纯 P2 须另启 |
| W128 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt` | 87-G · 87.124 · 限原单明确差量，纯 P2 须另启 |
| W128 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsDocumentInput.kt` | 87-F · 87.118 · 限原单明确差量，纯 P2 须另启 |
| W128 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsStreamingAudio.kt` | 87-D · 87.116 · 限原单明确差量，纯 P2 须另启 |
| W128 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt` | 87-B · 87.105、88.133 · 限原单明确差量，纯 P2 须另启 |
| W128 | 现有 | `apps/android/src/test/java/com/kiyori/platform/util/TtsSegmenterTest.kt` | 87-C · 87.115 · 该单夹具和独立断言 |
| W128 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/RealtimeTerminal87Test.kt` | 87-E · 87.117 · 该单夹具和独立断言 |
| W128 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngineTest.kt` | 87-G · 87.124 · 该单夹具和独立断言 |
| W128 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/relay/RelayLifetime87Test.kt` | 87-H · 87.125 · 该单夹具和独立断言 |
| W128 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/SpeechClient87Test.kt` | 87-B · 87.105 · 该单夹具和独立断言 |
| W128 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/TtsStreamingAudioTest.kt` | 87-D · 87.116 · 该单夹具和独立断言 |
| W129 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/feature/floating/FloatingVoiceHostTest.kt` | 88-C · 88.112 · 该单夹具和独立断言 |
| W129 | 现有 | `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt` | 88-A · 87.109、88.110 · 限原单明确差量，纯 P2 须另启 |
| W129 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/floating/FloatingVoiceHandoffTest.kt` | 88-B · 88.111 · 该单夹具和独立断言 |
| W129 | 现有 | `apps/android/src/test/java/com/kiyori/feature/floating/voice/SpeechInteractionManagerTest.kt` | 88-A · 87.109、88.110 · 该单夹具和独立断言 |
| W130 | 现有 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt` | 89-A 串 17-I · 89.95 · 限原单明确差量，纯 P2 须另启 |
| W130 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/network/ProxyReadinessSettlementTest.kt` | 89-B · 89.96 · 该单夹具和独立断言 |
| W130 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/network/ProxyRecoveryGenerationTest.kt` | 89-B · 89.96 · 该单夹具和独立断言 |
| W130 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/network/VpnLifecycleSettlementTest.kt` | 89-C · 89.97 · 该单夹具和独立断言 |
| W130 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/network/VpnTunReplacementTest.kt` | 89-C · 89.97 · 该单夹具和独立断言 |
| W131 | 现有 | `apps/android/src/androidTest/java/com/kiyori/feature/documents/DocumentPageExportAndroidTest.kt` | 90-B · 90.84 · 该单夹具和独立断言 |
| W131 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt` | 90-C · 90.85 · 限原单明确差量，纯 P2 须另启 |
| W131 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt` | 90-C · 90.85 · 限原单明确差量，纯 P2 须另启 |
| W131 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkPdf.kt` | 90-D · 90.86 · 限原单明确差量，纯 P2 须另启 |
| W131 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt` | 90-C · 90.85 · 限原单明确差量，纯 P2 须另启 |
| W131 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt` | 90-B · 90.84 · 限原单明确差量，纯 P2 须另启 |
| W131 | 现有 | `apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt` | 90-A · 90.83 · 限原单明确差量，纯 P2 须另启 |
| W131 | 现有 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkDrawingTest.kt` | 90-C · 90.85 · 该单夹具和独立断言 |
| W131 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkRetentionTest.kt` | 90-D · 90.86 · 该单夹具和独立断言 |
| W131 | 现有 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkTest.kt` | 90-C · 90.85 · 该单夹具和独立断言 |
| W131 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentPdfViewportTest.kt` | 90-B · 90.84 · 该单夹具和独立断言 |
| W131 | 现有 | `apps/android/src/test/java/com/kiyori/feature/documents/ReaderDocumentStoreTest.kt` | 90-A · 90.83 · 该单夹具和独立断言 |
| W132 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt` | 91-E · 91.93 · 限原单明确差量，纯 P2 须另启 |
| W132 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt` | 91-C · 91.88 · 限原单明确差量，纯 P2 须另启 |
| W132 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt` | 91-F · 91.94 · 限原单明确差量，纯 P2 须另启 |
| W132 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileToolResponsePolicy.kt` | 91-G · 91.95 · 限原单明确差量，纯 P2 须另启 |
| W132 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt` | 91-B · 91.87 · 限原单明确差量，纯 P2 须另启 |
| W132 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt` | 91-A · 91.86 · 限原单明确差量，纯 P2 须另启 |
| W132 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt` | 91-C · 91.88 · 限原单明确差量，纯 P2 须另启 |
| W132 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt` | 91-D 串 39-BOX · 91.89 · 限原单明确差量，纯 P2 须另启 |
| W132 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/PatchBytePreservationTest.kt` | 91-E · 91.93 · 该单夹具和独立断言 |
| W132 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/CompositeFileBindingTest.kt` | 91-B · 91.87 · 该单夹具和独立断言 |
| W132 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/NonLocalWriteGuardTest.kt` | 91-C · 91.88 · 该单夹具和独立断言 |
| W132 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ProviderWindowIntegrityTest.kt` | 91-F · 91.94 · 该单夹具和独立断言 |
| W132 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/SandboxTextContractTest.kt` | 91-D · 91.89 · 该单夹具和独立断言 |
| W132 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/TextOriginGuardTest.kt` | 91-A · 91.86 · 该单夹具和独立断言 |
| W132 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/TextReceiptIntegrityTest.kt` | 91-G · 91.95 · 该单夹具和独立断言 |
| W133 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt` | 92-B · 92.103 · 限原单明确差量，纯 P2 须另启 |
| W133 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt` | 92-A · 92.102 · 限原单明确差量，纯 P2 须另启 |
| W133 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchToolsTest.kt` | 92-A · 92.102、92.108 · 该单夹具和独立断言 |
| W133 | 现有 | `extensions/types/files.d.ts` | 92-B · 92.103 · 限原单明确差量，纯 P2 须另启 |
| W134 | 现有 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt` | 93-D · 93.111 · 限原单明确差量，纯 P2 须另启 |
| W134 | 现有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt` | 93-B · 93.94 · 限原单明确差量，纯 P2 须另启 |
| W134 | 现有 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt` | 93-C · 93.102 · 限原单明确差量，纯 P2 须另启 |
| W134 | 现有 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt` | 06-B · 93.93 · 限原单明确差量，纯 P2 须另启 |
| W134 | 拟增 | `apps/android/src/test/java/com/kiyori/app/ai/shell/SettingsHistoryReadStateTest.kt` | 93-D · 93.111 · 该单夹具和独立断言 |
| W134 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/settings/screens/AgentNotificationVisibilityTest.kt` | 93-B · 93.94 · 该单夹具和独立断言 |
| W134 | 现有 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriStartupExperienceSurfaceTest.kt` | 93-C · 93.102 · 该单夹具和独立断言 |
| W134 | 拟增 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/OnboardingChoiceRecoveryTest.kt` | 93-C · 93.102 · 该单夹具和独立断言 |
| W134 | 拟增 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/PermissionSnapshotRefreshTest.kt` | 06-B · 93.93 · 该单夹具和独立断言 |
| W134 | 拟增 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/PermissionGroupPresentationTest.kt` | 6.137 补测，随原 V 启用，P2 仅候选 |
| W135 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/feature/chat/components/ChatViewport94Test.kt` | 94-B · 94.117 · 该单夹具和独立断言 |
| W135 | 拟增 | `apps/android/src/androidTest/java/com/kiyori/feature/floating/FloatingViewport94Test.kt` | 94-C · 94.123 · 该单夹具和独立断言 |
| W135 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt` | 94-B · 94.117、95.127 · 限原单明确差量，纯 P2 须另启 |
| W135 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatAutoFollowController.kt` | 94-B · 94.117 · 限原单明确差量，纯 P2 须另启 |
| W135 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/README.md` | 94-D · 94.124 · 限原单明确差量，纯 P2 须另启 |
| W135 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt` | 94-C · 94.123 · 限原单明确差量，纯 P2 须另启 |
| W135 | 现有 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt` | 94-C · 94.123 · 限原单明确差量，纯 P2 须另启 |
| W135 | 现有 | `apps/android/src/main/java/com/kiyori/platform/services/core/ChatDisplayWindowPaging.kt` | 94-A · 94.111 · 限原单明确差量，纯 P2 须另启 |
| W135 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatWiring94Test.kt` | 94-D · 94.124 · 该单夹具和独立断言 |
| W135 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchStateTest.kt` | 94-D · 94.124 · 该单夹具和独立断言 |
| W135 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/services/core/ChatPaging94Test.kt` | 94-A · 94.111 · 该单夹具和独立断言 |
| W135 | 拟增 | `apps/android/src/test/java/com/kiyori/platform/services/core/ChatWindowRead94Test.kt` | 94-A · 94.111 · 该单夹具和独立断言 |
| W136 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt` | 95-A · 95.115 · 限原单明确差量，纯 P2 须另启 |
| W136 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt` | 95-E · 95.122 · 限原单明确差量，纯 P2 须另启 |
| W136 | 现有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerSession.kt` | 95-F · 95.126 · 限原单明确差量，纯 P2 须另启 |
| W136 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt` | 95-B · 95.116 · 限原单明确差量，纯 P2 须另启 |
| W136 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt` | 95-D · 95.121 · 限原单明确差量，纯 P2 须另启 |
| W136 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt` | 95-C · 95.120 · 限原单明确差量，纯 P2 须另启 |
| W136 | 现有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt` | 95-D · 95.121 · 限原单明确差量，纯 P2 须另启 |
| W136 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerDataTest.kt` | 95-D · 95.121 · 该单夹具和独立断言 |
| W136 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerInteractionTest.kt` | 95-E · 95.122 · 该单夹具和独立断言 |
| W136 | 现有 | `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualDataIntegrityTest.kt` | 95-F · 95.126 · 该单夹具和独立断言 |
| W136 | 拟增 | `apps/android/src/test/java/com/kiyori/feature/chat/components/VisualPreferenceReadinessTest.kt` | 95-A · 95.115 · 该单夹具和独立断言 |
| W136 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/ChatContentIntegrityTest.kt` | 95-C · 95.120 · 该单夹具和独立断言 |
| W136 | 现有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerEngineTest.kt` | 95-B · 95.116 · 该单夹具和独立断言 |
| W136 | 拟增 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualPreferenceCommitTest.kt` | 95-B · 95.116 · 该单夹具和独立断言 |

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

### 增量硬限制与放行单元

1. 上述 48-C 对五单分别撤 6、7、3、5、3 项。只向 W028 的 `tools/webtoapp/integration.py` 与 `tools/webtoapp/test_integration.py` 交适配及验证。W008 处理构建再生，不能手写输出。阅读保模块独立和原离线资源。W070 只维护自有适配与测试，新增 `tools/nightmare_mobile/test_integration.py` 的**现有文件登记**。82-A 仅收自有记录端，W122 的 81-A/B/C 只验，不改原执行器、上游、来源锁、Foxlet 或生成 Kotlin。health 不建任务档，采样取消后等待结束，不跨轮续写。
2. W024 先只补受审导出入口。当前 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90-91,1402` 的 exportSchema 为 false 且版本为 37，单跑 K 不会凭空得到样本。保 `apps/android/build.gradle.kts:1617-1622` 的 metadata、Room kapt 与 ObjectBox 处理器，先查新建、逐升级边、父子关联、同版重开。任何不符停实验，保旧库、UID、兼容副本和历史恢复证据。W090 不得接管主库构建文件。
3. 计划仅对当前源码生效。维护人先核实际差异、规范根、大小写、符号链接与实体身份。两个别名若落同一对象即停止并重排。新旧消费端不并写，改动不得引入新持久事实、新服务或静默替代。设备和账号权限、签名、提交、远端、发布分别授权。

<a id="commands"></a>

## 7. 防退化制度与自动化守卫设计

### 守卫与失效重验

- W001 仅在 44-F/G、49-A/B/C 依次就绪后收总表契约。产品 CI 用合成夹具，资料核对由交接人读报告侧副本，不让产品脚本依赖外仓。以 `(report, revision, V, ordinal, scenario, assertion, axis)` 关联 F/G、W 和正反判据。实跑另记候选、差异摘要、输入、任务图、方法、缓存、包摘要、签名、安装代和脱敏回执。任意条件变化重新取证。
- 按 [99 逐 V 矩阵](99_integrated_verification_matrix.md#route) 读取 01–98 的 867 条原始行和每个原过滤器。叠加 99 第 74–96 行、[98 的条件](98_integrated_redline_review.md) 和下文纠偏。对照 49 第 203–227 行和 50 第 7 章，不把旧 371 次卡片引用变成独立执行数。每条原命令及夹具仍需授权、输入和工具链就绪。专题旁支无明示 F 时取本篇全 V，再据其第 5、7 章和样本分解。
- 对照 `expected − observed`、`observed − allowed`、重复键、跳过、失败和过期。逐任务保留 XML 或运行器方法清单，零命中、只收集、报表缺失、旧样本或只命中同名类均不得过。V22-04/05/06/07/09 和 V32-05 各核各的故障与重开。V21-08 拆三轮，V37-02 取新输出，V37-03 仅隔离副本。reader 的无过滤、热池与定向三者核任务图，不和其他模块过滤器混跑。
- 以下从产品根执行，使用固定工具链及已有离线输入。基准和候选分别赋给 `$baseSha`、`$candidateSha`，`$runId` 是授权核对的同候选远端记录，`$trustedCertificate` 来自受信签名基准，`$freshReport` 用隔离的新报告路径。原文中的裸 Python 统一为 `.\.venv\Scripts\python.exe`，Gradle 串行，系统设置变更、设备、远端和签名操作需另获授权。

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
| 适配 | W070 独立进程，受审生成链与双轮异常夹具 | `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/nightmare_mobile -p test_integration.py` |
| 适配 | 备齐固定原生输入，另验主任务与全屏终结任务 | `.\gradlew.bat :nightmare:prepareNightmare --offline --rerun-tasks` |
| 办公 | 79-A–D 夹具就绪，隔离办公根 | `node --test tools/example_packages/office_roundtrip.test.mjs` |
| 办公 | 同批 Python 逐场景核对，不写真实文档 | `.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py` |
| 依赖 | W071 提供 27-C 后，W091 共享同候选结果 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_r8 ci.test.test_android_dependency_usage ci.test.test_webtoapp_build_adapter` |
| 资产 | W091 在 26-E 与 38-B 就绪后，三份自测逐一核计数 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_mmd_asset_paths ci.test.test_manual_verification_inputs ci.test.test_asset_removal` |
| 资产 | 仅启用盘点或用其签账时，另核 V26-06 各层 | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_asset_inventory` |
| 密码库 | W038 仅一个新包，拟增类落地后 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.files.components.ArchiveVaultPresentationTest" --no-daemon` |
| 探活 | W011 补 T34-03 与 89 的退核反例 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.platform.network.MihomoReadinessClockTest" --tests "com.kiyori.platform.network.MihomoRetirementTest" --no-daemon` |
| 排程 | T34-01、71-C 均补齐后，每类单计 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.workflows.WorkflowSpecificTimeContractTest" --tests "com.kiyori.runtime.workflows.WorkflowPlanReconciliationTest" --no-daemon` |
| 附件 | 62-A 拟增，另验 V97-04 的 AttachmentMarkupCodecTest | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.platform.services.core.AttachmentPreparationTest" --no-daemon` |
| 附件 | 62-E 拟增，MNN 不得代替上一类 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.api.chat.llmprovider.MnnAttachmentPreparationTest" --no-daemon` |
| 语音 | 13-E 先落中断，13-H 条件补齐后验整行 | `.\gradlew.bat :app:testDebugUnitTest --tests "*QueuedTtsPlaybackTest" --tests "*TtsInterruptionPolicyTest" --tests "*TtsPreviewRouteTest" --rerun-tasks` |
| 折叠 | J(5)、J(6)、J(7) 分轮，按各自原单补齐；J(8) 仅条件触发 | `foreach ($n in 5,6,7) { .\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.ui.components.Adaptive10A${n}Test" --console=plain; if ($LASTEXITCODE) { throw $n } }` |
| 折叠 | V10-09 单独条件 | `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.ui.components.Adaptive10A8Test" --console=plain` |

**首轮执行边界。** W001 的冷树专测在模拟工作树及获准隔离环境先执行，再由受信准备后的原工作树跑硬检查与 C，已有远端记录才进行只读核验。远端记录不可用不阻止本地补测，不能据此宣称 M0 完成。W002 的 S0 步骤和 A、C 验证分开，先只读，实施及其验证均待 M0。单元夹具须核实际 XML 或测试运行器计数，构建通过不能代替原 V 的迁移、运行时和设备判据。

**命令修正与补充。** V16-04 用 U 的指定发现目录，V25-07 用 O 的复数 tests 目录。01-D 与 27-E 共用 W008 的 test_webtoapp_build_adapter.py。W008 另按 V01-02 重复两次 `.\gradlew.bat :webtoapp:shell:generateShellStrings --configuration-cache --configuration-cache-problems=fail --rerun-tasks`，再检查全部 ABI。W017 在 H 后用 `npm --prefix apps/web-chat run preview -- --host 127.0.0.1` 只验本地内容。W065 先跑公共主机测试，后与库维护人执行 I，未接入前不得宣称通过。W019 新增或移动文档才在隔离树用 `.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --write-catalogs` 核差异。W071 按 V27-04 另跑 `.\gradlew.bat :webtoapp:shell:assembleRelease --no-daemon --console=plain`，授权与输入不全保留待验。

### 补项的时点

- W028 的 U 覆盖 V16-04 的导入路径纠偏，再跑 `.\gradlew.bat :webtoapp:testDebugUnitTest --tests "*PreviewCancellationTest"`。V09-07 的阅读、工坊和独立壳分开。W012 的 O 不能由 C 抵消。V25-02 另验 W012 的 ResponseHandoffTest 和 W007 预留的 ProxyClientLifetimeTest。W038 撤销 06 原包名，历史确认另验。W050/G099 当前验停句和中断，后验试听，合计三种过滤与设备缺一不签。
- W048 的 V46-03 另收 W022 时钟证据。W051 授权重建、W056 附件在途和 W023 各内存等级分别回验。W053 在 V90-06/07 另分选页、空交集、取消和长行。W080 取 V10-10 前须 J(5) 由 W079 交，另收 W080、W083 的 J(6)、J(7)，补实物折叠姿态。
- W065 的 F 先核 V41-03 公共头及 CMake，W066 至 W069 按库接入后，才回验 A 的 CppTerminalContractTest 与 I 的 CppBridgeContractTest 逐方法。W069 保 V41-10，V41-07/08/09 不由 Debug 或 F 销项。W071 与 W091 先确认依赖检查为同候选，手册输入、MMD、asset_removal 分收。盘点未触发保留 V26-06 待验，不阻独立核包。
- V62-03/04/08 的短后缀改用“附件”两行，原行其他目标继续执行。V81-11 的 CustomModelsTest、ModelStorageTest、DownloadMirrorTest 和 V82-05 的 ResolutionTest、ExecutorTest 核实际生成输出和声明包，对照主任务、全屏终结任务和命中方法。179 个源文件不代表执行数。V68-06/08、V95-06/08 须实收指定方法，V80-08 五个前缀独立点验。
- W003 对每个实际改动重算建议并与可信必跑集取并集。下表每个 selector 给一个本单路径的最小复现命令。拟增路径须落地后才使用。全单再独立执行 `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py --base $baseSha`，先检查输出，再按字典、原 V 补齐，不能与路径参数混用。旧卡的增量 V 包含共享来源篇的回验池，只收原责任分支，不自动启动 P2。

### 每张工单的建议命令

| 工单 | 可执行 selector 位置路径模式 | 独立执行代码 | 原 V 与联合验收 |
| --- | --- | --- | --- |
| W001 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py .github/workflows/pr-check.yml` | 冷树 → C | V100-03、V44-01、V44-04、V46-01、V47-01、V47-02、V48-07、V49-01、V49-02、V49-04、V49-08、V50-01、V50-02 |
| W002 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt` | A → C | V30-04、V35-02、V35-03、V46-05、V48-05、V74-01、V74-02、V74-03、V74-04、V74-05、V74-06、V74-07、V96-03 |
| W003 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/android/select_targeted_tests.py` | C → S | V02-02、V02-03、V02-04、V100-04、V38-01、V38-02、V47-02、V49-03、V49-05、V50-02、V99-01、V99-06 |
| W004 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt` | A | V33-01、V47-04 |
| W005 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/example_packages/sync_example_packages.py` | C → E → N → A | V42-02、V42-03、V47-03、V48-07 |
| W006 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt` | A | V19-01、V19-02、V47-04、V85-01、V85-02、V85-03、V85-04、V85-05、V85-06、V85-07 |
| W007 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt` | R | V35-01、V25-02、V47-04 |
| W008 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateWebToAppProtoTask.kt` | C → B → W → U | V01-01、V01-02、V01-03、V01-04、V27-04、V48-08、V50-03 |
| W009 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/runtime/browser/browser/Round2DownloadVerificationTest.kt` | A | V02-05 |
| W010 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt` | C → A → R | V35-02、V35-03 |
| W011 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ChatGptPlanTransport.kt` | 探活 → A → R | V25-01、V25-02、V34-03、V89-01、V89-02、V89-03、V89-04、V89-05、V89-06、V89-07、V89-08、V98-03 |
| W012 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/help/http/OkHttpUtils.kt` | A → R → O | V25-02、V25-03、V25-05、V25-07、V77-01、V77-02、V77-03、V77-04、V77-05、V77-06、V91-01、V91-02、V91-03、V91-04、V91-05、V91-06、V91-07、V91-08、V91-09、V91-10、V92-01、V92-02、V92-03、V92-04、V92-05、V92-06、V92-07、V92-08、V92-09、V92-10、V97-03、V97-04 |
| W013 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/prepare_android_dependencies.py` | C | V44-02、V48-07 |
| W014 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/check_repo_hygiene.py` | C → N → V | V44-03、V44-04、V44-05、V44-06、V47-01、V47-02、V48-07 |
| W015 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/normalize_lint_baseline.py` | C → A → L → Y | V37-01、V37-02、V37-03、V37-04、V37-05、V37-06、V37-08、V48-05、V66-01、V66-02、V66-03、V66-04、V66-05、V66-06、V66-07、V66-08、V66-09、V66-10、V95-01、V95-02、V95-03、V95-04、V95-05、V95-06、V95-07、V95-08、V95-09、V95-10、V95-11 |
| W016 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py extensions/github/src/github/api.ts` | 扩展 → N | V42-04、V42-05、V42-07、V42-08 |
| W017 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/web-chat/src/ui/features/chat/components/part/CustomXmlRenderer.tsx` | H | V43-04 |
| W018 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/res/xml/backup_rules.xml` | A | V23-01、V47-04 |
| W019 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/check_documentation.py` | C → D | V45-01、V45-02、V45-03、V45-04、V45-05、V45-06、V45-07、V45-08、V45-11、V45-12、V48-10、V50-08、V75-01、V75-02、V75-03、V75-04、V75-05、V75-06、V75-07、V75-08、V76-01、V76-02、V76-03、V76-04、V76-05、V76-06、V76-07、V76-08、V76-09、V76-10 |
| W020 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | A | V19-05、V28-01、V28-03、V28-07、V47-05、V62-01、V62-02、V62-03、V62-04、V62-05、V62-06、V62-07、V62-08、V62-09、V63-01、V63-02、V63-03、V63-04、V63-05、V63-06、V63-07、V63-08、V63-09、V63-10、V63-11、V63-12、V97-02 |
| W021 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/web-chat/src/ui/features/chat/util/chatApi.ts` | H → T | V43-01、V43-02、V43-03、V47-05 |
| W022 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt` | A → I | V05-01、V23-02、V23-03、V23-04、V23-05、V23-06、V23-07、V34-02、V47-06、V48-03、V48-09、V50-04 |
| W023 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/compatibility/java/com/ai/assistance/operit/provider/WorkspaceDocumentsProvider.kt` | A → I → W | V03-04、V03-05、V03-08、V03-09、V03-10、V04-04、V04-06、V04-07、V05-01、V05-08、V18-05、V18-06、V46-02、V48-03、V50-04、V67-01、V67-02、V67-03、V67-04、V67-05、V67-06、V67-07、V67-08、V67-09、V67-10、V67-11、V67-12 |
| W024 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt` | K → A → I | V21-01、V21-02、V46-04、V47-07、V48-04、V50-05 |
| W025 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt` | R → J | V21-03、V21-04、V34-04、V34-05、V34-06、V53-01、V53-02、V53-03、V53-04、V53-05、V53-06、V53-07、V53-08、V53-09、V53-10、V53-11、V55-01、V55-02、V55-03、V55-04、V55-05、V55-06、V55-07、V55-08、V55-09、V55-10、V55-11、V56-01、V56-02、V56-03、V56-04、V56-05、V56-06、V56-07、V56-08、V56-09、V56-10、V56-11 |
| W026 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/data/model/MemoryRepositoryCompatibilityTest.kt` | A | V19-07、V22-01、V22-02、V22-03、V23-06、V67-01、V67-02、V67-03、V67-04、V67-05、V67-06、V67-07、V67-08、V67-09、V67-10、V67-11、V67-12、V68-01、V68-02、V68-03、V68-04、V68-05、V68-06、V68-07、V68-08、V68-09、V68-10 |
| W027 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt` | A → I | V22-04、V22-05、V22-06、V23-06、V32-05、V32-06、V39-06 |
| W028 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/webtoapp/integration.py` | U → W → C | V09-07、V09-08、V100-04、V16-04、V16-07、V20-01、V20-03、V20-04、V20-05、V20-06、V21-05、V25-04、V26-01、V26-02、V34-09、V46-05、V48-01、V50-03 |
| W029 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt` | A | V28-02、V28-03、V28-07 |
| W030 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt` | A | V100-02、V12-02、V29-01、V29-02、V29-03、V47-05、V61-01、V61-02、V61-03、V61-04、V61-05、V61-06、V61-07、V61-08、V63-01、V63-02、V63-03、V63-04、V63-05、V63-06、V63-07、V63-08、V63-09、V63-10、V63-11、V63-12、V67-01、V67-02、V67-03、V67-04、V67-05、V67-06、V67-07、V67-08、V67-09、V67-10、V67-11、V67-12、V69-01、V69-02、V69-03、V69-04、V69-05、V69-06、V69-07、V69-08、V70-01、V70-02、V70-03、V70-04、V70-05、V70-06、V70-07、V70-08、V70-09、V70-10、V94-01、V94-02、V94-03、V94-04、V94-05、V94-06、V94-07、V94-08、V94-09、V94-10、V94-11、V96-02 |
| W031 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDataCleanup.kt` | A → R | V24-01、V24-02、V24-04、V62-01、V62-02、V62-03、V62-04、V62-05、V62-06、V62-07、V62-08、V62-09、V63-01、V63-02、V63-03、V63-04、V63-05、V63-06、V63-07、V63-08、V63-09、V63-10、V63-11、V63-12、V94-01、V94-02、V94-03、V94-04、V94-05、V94-06、V94-07、V94-08、V94-09、V94-10、V94-11 |
| W032 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt` | A | V24-03、V30-02、V30-05 |
| W033 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalFileRecycleBin.kt` | A | V32-02 |
| W034 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt` | A | V31-03、V31-04、V23-05 |
| W035 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt` | A | V31-07、V31-08、V04-02 |
| W036 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt` | 排程 → A | V100-01、V19-06、V34-01、V71-01、V71-02、V71-03、V71-04、V71-05、V71-06、V71-07、V71-08、V71-09、V98-02 |
| W037 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/preferences/EnvPreferences.kt` | A | V32-07、V12-04 |
| W038 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt` | 密码库 → A | V06-02、V06-03、V98-01 |
| W039 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt` | A | V12-01、V12-02、V12-03、V12-05、V72-01、V72-02、V72-03、V72-04、V72-05、V72-06、V72-07、V72-08、V72-09、V73-01、V73-02、V73-03、V73-04、V73-05、V73-06、V73-07、V73-08、V73-09、V73-10、V74-01、V74-02、V74-03、V74-04、V74-05、V74-06、V74-07、V75-01、V75-02、V75-03、V75-04、V75-05、V75-06、V75-07、V75-08 |
| W040 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravityIdentityStore.kt` | P | V43-12 |
| W041 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerNetworkSnapshot.kt` | A → I | V03-06、V03-09、V03-10、V05-02 |
| W042 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` | A | V04-03、V04-05、V04-08、V13-01、V13-02、V31-01、V31-02、V50-06、V85-01、V85-02、V85-03、V85-04、V85-05、V85-06、V85-07 |
| W043 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt` | A → I | V03-07、V03-10、V05-03、V05-07 |
| W044 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt` | A | V31-04、V31-05、V05-03 |
| W045 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt` | A → P → I | V05-04、V43-08 |
| W046 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/player/MusicSourceClient.kt` | A | V05-05 |
| W047 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt` | A → R | V05-06、V12-06、V32-08 |
| W048 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt` | A → P | V16-02、V16-06、V34-02、V43-09、V46-03 |
| W049 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/service/AudioPlayService.kt` | R | V13-03、V17-04、V60-01、V60-02、V60-03、V60-04、V60-05、V60-06、V60-07、V60-08、V60-09、V60-10、V60-11、V60-12 |
| W050 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt` | A → 语音 | V13-04、V20-02、V20-03、V20-04、V87-01、V87-02、V87-03、V87-04、V87-05、V87-06、V87-07、V87-08、V87-09、V87-10、V87-11、V87-12、V99-05 |
| W051 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt` | A | V08-08、V16-01、V16-06、V18-02、V20-01、V20-02、V20-03、V20-04、V20-09、V47-08 |
| W052 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | A → C | V15-01、V15-02、V15-05、V15-06、V15-08、V61-01、V61-02、V61-03、V61-04、V61-05、V61-06、V61-07、V61-08、V62-01、V62-02、V62-03、V62-04、V62-05、V62-06、V62-07、V62-08、V62-09、V63-01、V63-02、V63-03、V63-04、V63-05、V63-06、V63-07、V63-08、V63-09、V63-10、V63-11、V63-12、V73-01、V73-02、V73-03、V73-04、V73-05、V73-06、V73-07、V73-08、V73-09、V73-10、V87-01、V87-02、V87-03、V87-04、V87-05、V87-06、V87-07、V87-08、V87-09、V87-10、V87-11、V87-12、V88-01、V88-02、V88-03、V88-04、V88-05、V88-06、V88-07、V88-08、V93-01、V93-02、V93-03、V93-04、V93-05、V93-06、V94-01、V94-02、V94-03、V94-04、V94-05、V94-06、V94-07、V94-08、V94-09、V94-10、V94-11 |
| W053 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt` | A | V17-02、V32-03、V90-01、V90-02、V90-03、V90-04、V90-05、V90-06、V90-07、V90-08、V90-09、V90-10、V90-11 |
| W054 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt` | A | V17-03、V73-01、V73-02、V73-03、V73-04、V73-05、V73-06、V73-07、V73-08、V73-09、V73-10 |
| W055 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/ui/dict/rule/DictRuleScreen.kt` | R | V03-09、V03-10、V17-05、V17-07、V34-08、V47-08、V55-01、V55-02、V55-03、V55-04、V55-05、V55-06、V55-07、V55-08、V55-09、V55-10、V55-11、V56-01、V56-02、V56-03、V56-04、V56-05、V56-06、V56-07、V56-08、V56-09、V56-10、V56-11、V60-01、V60-02、V60-03、V60-04、V60-05、V60-06、V60-07、V60-08、V60-09、V60-10、V60-11、V60-12、V97-06 |
| W056 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/components/attachments/AttachmentViewerDialog.kt` | A | V17-06、V18-05 |
| W057 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/util/ImageBitmapLimiter.kt` | A → R | V18-03、V31-09、V63-01、V63-02、V63-03、V63-04、V63-05、V63-06、V63-07、V63-08、V63-09、V63-10、V63-11、V63-12 |
| W058 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/utils/BitmapUtils.kt` | R | V18-01 |
| W059 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsNativeInterfaceDelegates.kt` | A | V18-04、V73-01、V73-02、V73-03、V73-04、V73-05、V73-06、V73-07、V73-08、V73-09、V73-10 |
| W060 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt` | A | V30-01、V30-03、V30-07、V30-08、V76-01、V76-02、V76-03、V76-04、V76-05、V76-06、V76-07、V76-08、V76-09、V76-10 |
| W061 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt` | A | V32-10、V32-11、V05-10 |
| W062 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/VirtualDisplayRegistry.kt` | A | V33-05、V33-06 |
| W063 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEngine.kt` | A | V33-07 |
| W064 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py crates/kiyori_core/src/assistant/usage.rs` | A → X → D | V40-02、V40-03、V40-04、V40-05、V40-08、V46-06、V92-01、V92-02、V92-03、V92-04、V92-05、V92-06、V92-07、V92-08、V92-09、V92-10 |
| W065 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/native_support/include/kiyori/scoped_jni.hpp` | F → A → I | V41-01、V41-02、V41-03、V41-04、V41-05、V41-06 |
| W066 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/llama/src/main/cpp/llama_jni_stub.cpp` | A → F | V41-01、V41-02、V41-03 |
| W067 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/quickjs/src/main/cpp/quickjs_jni.cpp` | A → F | V41-02、V41-03、V41-06 |
| W068 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/mnn/src/main/cpp/mnnnetnative.cpp` | A → F | V41-04 |
| W069 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/dragonbones/cpp/JniBridge.cpp` | A → F | V41-05、V41-10、V83-01、V83-02、V83-03、V83-04、V83-05、V83-06、V83-07、V83-08、V83-09 |
| W070 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/nightmare_mobile/ui_adaptation.py` | 适配 → A → Y | V03-09、V03-10、V100-04、V36-06、V48-08、V50-06、V81-01、V81-02、V81-03、V81-04、V81-05、V81-06、V81-07、V81-08、V81-09、V81-10、V81-11、V82-01、V82-02、V82-03、V82-04、V82-05、V82-06、V82-07、V98-05、V99-03、V99-04 |
| W071 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py ci/script/check_android_r8.py` | A → C → B → 依赖 → W → Q | V27-01、V27-02、V27-03、V27-04、V27-05、V27-08、V48-08 |
| W072 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt` | A → R | V13-06、V13-07、V13-08、V48-02、V50-06、V51-01、V51-02、V51-03、V51-04、V51-05、V51-06、V51-07、V51-08、V52-01、V52-02、V52-03、V52-04、V52-05、V52-06、V56-01、V56-02、V56-03、V56-04、V56-05、V56-06、V56-07、V56-08、V56-09、V56-10、V56-11 |
| W073 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt` | A → R → W | V04-04、V07-03、V07-06、V46-02、V48-02、V50-06、V56-01、V56-02、V56-03、V56-04、V56-05、V56-06、V56-07、V56-08、V56-09、V56-10、V56-11 |
| W074 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt` | R | V06-06、V09-07、V11-03、V11-08、V14-02、V14-09、V48-02、V57-01、V57-02、V57-03、V57-04、V57-05、V57-06、V57-07、V57-08、V57-09、V57-10、V57-11、V57-12 |
| W075 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt` | A → W | V36-04、V36-08、V48-01、V48-02 |
| W076 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt` | A | V06-04、V06-06、V07-06、V48-02 |
| W077 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/recovery/DataRecoveryViewModel.kt` | A → I | V06-01、V04-06、V04-07、V46-02 |
| W078 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/ui/components/KiyoriSheetNavigator.kt` | A | V09-03、V09-04、V09-05、V19-04 |
| W079 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/browser/WebSessionUserscriptEditor.kt` | A → 折叠 | V08-01、V08-02、V08-03、V08-04、V10-01、V10-06、V10-10 |
| W080 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt` | A → 折叠 | V06-07、V10-02、V10-09、V10-10、V14-07 |
| W081 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` | A | V10-03、V11-04、V11-08 |
| W082 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt` | A | V07-02、V10-04、V10-05、V14-05、V14-09 |
| W083 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt` | A → 折叠 | V10-07、V10-08、V10-10、V14-04、V14-09 |
| W084 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt` | A → C | V11-01、V11-02、V11-04、V11-07、V11-08、V76-01、V76-02、V76-03、V76-04、V76-05、V76-06、V76-07、V76-08、V76-09、V76-10 |
| W085 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt` | A | V07-01、V14-03、V14-06、V14-09、V62-01、V62-02、V62-03、V62-04、V62-05、V62-06、V62-07、V62-08、V62-09、V94-01、V94-02、V94-03、V94-04、V94-05、V94-06、V94-07、V94-08、V94-09、V94-10、V94-11 |
| W086 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/settings/screens/theme/ThemeSettingsChatTab.kt` | A | V14-07、V19-03 |
| W087 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/res/values/strings_onboarding_redesign.xml` | A → R → L → G | V36-01、V36-02、V36-03、V36-05、V36-07、V36-08 |
| W088 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/capability/engines/ConversationRoute.kt` | A → Z | V39-01、V39-02、V39-03、V39-08、V39-10、V70-01、V70-02、V70-03、V70-04、V70-05、V70-06、V70-07、V70-08、V70-09、V70-10、V72-01、V72-02、V72-03、V72-04、V72-05、V72-06、V72-07、V72-08、V72-09 |
| W089 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/extensions/screens/EnvironmentEditorCoordinator.kt` | A → C → Z → I | V39-01、V39-02、V39-04、V39-05、V39-06、V39-08、V39-09、V39-10、V47-09、V48-05、V96-04 |
| W090 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py gradle/libs.versions.toml` | C → B → R → K → A | V01-05、V01-06、V01-07、V01-10、V02-01、V02-06、V02-07、V47-07、V47-09 |
| W091 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py tools/android/check_asset_inventory.py` | A → C → 依赖 → 资产 → Q → 终包 | V26-03、V26-05、V26-06、V26-07、V27-01、V27-02、V27-03、V27-08、V38-03、V38-04、V38-06、V47-09、V48-05、V48-06、V49-04、V50-08 |
| W092 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt` | R → J | V51-01、V51-02、V51-03、V51-04、V51-05、V51-06、V51-07、V51-08 |
| W093 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderPageTransition.kt` | R → J | V52-01、V52-02、V52-03、V52-04、V52-05、V52-06 |
| W094 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt` | R → J | V53-01、V53-02、V53-03、V53-04、V53-05、V53-06、V53-07、V53-08、V53-09、V53-10、V53-11、V55-01、V55-02、V55-03、V55-04、V55-05、V55-06、V55-07、V55-08、V55-09、V55-10、V55-11、V56-01、V56-02、V56-03、V56-04、V56-05、V56-06、V56-07、V56-08、V56-09、V56-10、V56-11、V58-01、V58-02、V58-03、V58-04、V58-05、V58-06、V58-07、V58-08、V58-09、V58-10、V58-11 |
| W095 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt` | R | V54-01、V54-02、V54-03、V54-04、V54-05、V54-06、V54-07、V54-08、V54-09 |
| W096 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheCleanupRepository.kt` | R → J | V55-01、V55-02、V55-03、V55-04、V55-05、V55-06、V55-07、V55-08、V55-09、V55-10、V55-11 |
| W097 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt` | R → J | V56-01、V56-02、V56-03、V56-04、V56-05、V56-06、V56-07、V56-08、V56-09、V56-10、V56-11 |
| W098 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt` | R → J | V57-01、V57-02、V57-03、V57-04、V57-05、V57-06、V57-07、V57-08、V57-09、V57-10、V57-11、V57-12 |
| W099 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt` | R → J | V56-01、V56-02、V56-03、V56-04、V56-05、V56-06、V56-07、V56-08、V56-09、V56-10、V56-11、V58-01、V58-02、V58-03、V58-04、V58-05、V58-06、V58-07、V58-08、V58-09、V58-10、V58-11 |
| W100 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/MangaLocalEngine.kt` | R → J | V59-01、V59-02、V59-03、V59-04、V59-05、V59-06、V59-07、V59-08、V59-09 |
| W101 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt` | R → J | V56-01、V56-02、V56-03、V56-04、V56-05、V56-06、V56-07、V56-08、V56-09、V56-10、V56-11、V60-01、V60-02、V60-03、V60-04、V60-05、V60-06、V60-07、V60-08、V60-09、V60-10、V60-11、V60-12、V97-06 |
| W102 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt` | A → I | V61-01、V61-02、V61-03、V61-04、V61-05、V61-06、V61-07、V61-08、V67-01、V67-02、V67-03、V67-04、V67-05、V67-06、V67-07、V67-08、V67-09、V67-10、V67-11、V67-12、V94-01、V94-02、V94-03、V94-04、V94-05、V94-06、V94-07、V94-08、V94-09、V94-10、V94-11 |
| W103 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt` | 附件 → A → I | V62-01、V62-02、V62-03、V62-04、V62-05、V62-06、V62-07、V62-08、V62-09、V66-01、V66-02、V66-03、V66-04、V66-05、V66-06、V66-07、V66-08、V66-09、V66-10、V83-01、V83-02、V83-03、V83-04、V83-05、V83-06、V83-07、V83-08、V83-09、V88-01、V88-02、V88-03、V88-04、V88-05、V88-06、V88-07、V88-08、V97-04、V98-04 |
| W104 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt` | A → I | V61-01、V61-02、V61-03、V61-04、V61-05、V61-06、V61-07、V61-08、V62-01、V62-02、V62-03、V62-04、V62-05、V62-06、V62-07、V62-08、V62-09、V63-01、V63-02、V63-03、V63-04、V63-05、V63-06、V63-07、V63-08、V63-09、V63-10、V63-11、V63-12、V66-01、V66-02、V66-03、V66-04、V66-05、V66-06、V66-07、V66-08、V66-09、V66-10、V67-01、V67-02、V67-03、V67-04、V67-05、V67-06、V67-07、V67-08、V67-09、V67-10、V67-11、V67-12、V70-01、V70-02、V70-03、V70-04、V70-05、V70-06、V70-07、V70-08、V70-09、V70-10、V73-01、V73-02、V73-03、V73-04、V73-05、V73-06、V73-07、V73-08、V73-09、V73-10、V88-01、V88-02、V88-03、V88-04、V88-05、V88-06、V88-07、V88-08、V94-01、V94-02、V94-03、V94-04、V94-05、V94-06、V94-07、V94-08、V94-09、V94-10、V94-11、V95-01、V95-02、V95-03、V95-04、V95-05、V95-06、V95-07、V95-08、V95-09、V95-10、V95-11 |
| W105 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt` | A | V64-01、V64-02、V64-03、V64-04、V64-05、V64-06、V64-07、V64-08、V64-09、V64-10、V65-01、V65-02、V65-03、V65-04、V65-05、V65-06、V65-07、V65-08、V65-09、V65-10 |
| W106 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt` | A → I | V65-01、V65-02、V65-03、V65-04、V65-05、V65-06、V65-07、V65-08、V65-09、V65-10、V73-01、V73-02、V73-03、V73-04、V73-05、V73-06、V73-07、V73-08、V73-09、V73-10 |
| W107 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt` | A | V66-01、V66-02、V66-03、V66-04、V66-05、V66-06、V66-07、V66-08、V66-09、V66-10、V69-01、V69-02、V69-03、V69-04、V69-05、V69-06、V69-07、V69-08、V70-01、V70-02、V70-03、V70-04、V70-05、V70-06、V70-07、V70-08、V70-09、V70-10、V79-01、V79-02、V79-03、V79-04、V79-05、V79-06、V79-07、V79-08、V79-09、V79-10、V79-11、V92-01、V92-02、V92-03、V92-04、V92-05、V92-06、V92-07、V92-08、V92-09、V92-10、V95-01、V95-02、V95-03、V95-04、V95-05、V95-06、V95-07、V95-08、V95-09、V95-10、V95-11 |
| W108 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt` | A → I | V67-01、V67-02、V67-03、V67-04、V67-05、V67-06、V67-07、V67-08、V67-09、V67-10、V67-11、V67-12 |
| W109 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt` | A | V68-01、V68-02、V68-03、V68-04、V68-05、V68-06、V68-07、V68-08、V68-09、V68-10、V99-02 |
| W110 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycle.kt` | A → I | V66-01、V66-02、V66-03、V66-04、V66-05、V66-06、V66-07、V66-08、V66-09、V66-10、V69-01、V69-02、V69-03、V69-04、V69-05、V69-06、V69-07、V69-08、V92-01、V92-02、V92-03、V92-04、V92-05、V92-06、V92-07、V92-08、V92-09、V92-10 |
| W111 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt` | A → P | V66-01、V66-02、V66-03、V66-04、V66-05、V66-06、V66-07、V66-08、V66-09、V66-10、V69-01、V69-02、V69-03、V69-04、V69-05、V69-06、V69-07、V69-08、V70-01、V70-02、V70-03、V70-04、V70-05、V70-06、V70-07、V70-08、V70-09、V70-10、V79-01、V79-02、V79-03、V79-04、V79-05、V79-06、V79-07、V79-08、V79-09、V79-10、V79-11、V92-01、V92-02、V92-03、V92-04、V92-05、V92-06、V92-07、V92-08、V92-09、V92-10、V95-01、V95-02、V95-03、V95-04、V95-05、V95-06、V95-07、V95-08、V95-09、V95-10、V95-11 |
| W112 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt` | A → I | V100-01、V71-01、V71-02、V71-03、V71-04、V71-05、V71-06、V71-07、V71-08、V71-09、V98-02 |
| W113 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt` | A → I | V72-01、V72-02、V72-03、V72-04、V72-05、V72-06、V72-07、V72-08、V72-09、V73-01、V73-02、V73-03、V73-04、V73-05、V73-06、V73-07、V73-08、V73-09、V73-10 |
| W114 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt` | A → I | V73-01、V73-02、V73-03、V73-04、V73-05、V73-06、V73-07、V73-08、V73-09、V73-10、V97-01、V97-02 |
| W115 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt` | A | V74-01、V74-02、V74-03、V74-04、V74-05、V74-06、V74-07 |
| W116 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt` | A → I | V75-01、V75-02、V75-03、V75-04、V75-05、V75-06、V75-07、V75-08 |
| W117 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt` | A → I | V76-01、V76-02、V76-03、V76-04、V76-05、V76-06、V76-07、V76-08、V76-09、V76-10 |
| W118 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt` | A | V77-01、V77-02、V77-03、V77-04、V77-05、V77-06 |
| W119 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt` | A → I | V78-01、V78-02、V78-03、V78-04、V78-05、V78-06、V78-07 |
| W120 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py extensions/office_suite/src/shared/runtime.ts` | 办公 | V79-01、V79-02、V79-03、V79-04、V79-05、V79-06、V79-07、V79-08、V79-09、V79-10、V79-11 |
| W121 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt` | A → I | V80-01、V80-02、V80-03、V80-04、V80-05、V80-06、V80-07、V80-08、V99-02 |
| W122 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt` | A → Y → I | V81-01、V81-02、V81-03、V81-04、V81-05、V81-06、V81-07、V81-08、V81-09、V81-10、V81-11 |
| W123 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt` | A → 适配 → Y → I | V81-01、V81-02、V81-03、V81-04、V81-05、V81-06、V81-07、V81-08、V81-09、V81-10、V81-11、V82-01、V82-02、V82-03、V82-04、V82-05、V82-06、V82-07 |
| W124 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/data/repository/AvatarConfigPersistence.kt` | A → I | V83-01、V83-02、V83-03、V83-04、V83-05、V83-06、V83-07、V83-08、V83-09、V88-01、V88-02、V88-03、V88-04、V88-05、V88-06、V88-07、V88-08 |
| W125 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt` | A → I | V84-01、V84-02、V84-03、V84-04、V84-05、V84-06、V84-07、V84-08 |
| W126 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt` | A → I | V85-01、V85-02、V85-03、V85-04、V85-05、V85-06、V85-07 |
| W127 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt` | A → I | V86-01、V86-02、V86-03、V86-04、V86-05、V86-06、V86-07、V86-08、V86-09、V86-10 |
| W128 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt` | A → I | V87-01、V87-02、V87-03、V87-04、V87-05、V87-06、V87-07、V87-08、V87-09、V87-10、V87-11、V87-12、V88-01、V88-02、V88-03、V88-04、V88-05、V88-06、V88-07、V88-08、V97-05 |
| W129 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt` | A → I | V87-01、V87-02、V87-03、V87-04、V87-05、V87-06、V87-07、V87-08、V87-09、V87-10、V87-11、V87-12、V88-01、V88-02、V88-03、V88-04、V88-05、V88-06、V88-07、V88-08 |
| W130 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt` | A → I | V89-01、V89-02、V89-03、V89-04、V89-05、V89-06、V89-07、V89-08、V98-03 |
| W131 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt` | A → I | V90-01、V90-02、V90-03、V90-04、V90-05、V90-06、V90-07、V90-08、V90-09、V90-10、V90-11 |
| W132 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt` | A | V91-01、V91-02、V91-03、V91-04、V91-05、V91-06、V91-07、V91-08、V91-09、V91-10、V97-03 |
| W133 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt` | A → X → D | V92-01、V92-02、V92-03、V92-04、V92-05、V92-06、V92-07、V92-08、V92-09、V92-10 |
| W134 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt` | A → I | V06-05、V93-01、V93-02、V93-03、V93-04、V93-05、V93-06 |
| W135 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt` | A → I | V100-02、V94-01、V94-02、V94-03、V94-04、V94-05、V94-06、V94-07、V94-08、V94-09、V94-10、V94-11、V95-01、V95-02、V95-03、V95-04、V95-05、V95-06、V95-07、V95-08、V95-09、V95-10、V95-11、V96-02 |
| W136 | `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt` | A → I | V95-01、V95-02、V95-03、V95-04、V95-05、V95-06、V95-07、V95-08、V95-09、V95-10、V95-11、V99-02 |

### 百篇原 V 的最后十行

01–98 由 [99 第 7 章](99_integrated_verification_matrix.md#route) 保存原篇、物理行、选择器、条件与判据。下表只续 [99 第 8 章](99_integrated_verification_matrix.md) 和本篇第 8 章，不把转录行再计一次。行号从 YAML 起算。99 的 TSV 资料命令在交接根执行，表均待建。产品命令按产品根及获准输入执行。凡表中引用其他原 V，均加跑矩阵对应行，不以本列举例取代。

| 来源篇与行 | 验证键 | 前提、样本及命令 | 接入与否决 |
| --- | --- | --- | --- |
| 99 L3216 | V99-01 | F99-01，99-A。获准后备齐正式原篇、96-A 和拟建表，`$targets = Import-Csv .\review\verification-targets.tsv -Delimiter ([char]9)`，`$targets \| Group-Object report,V,ordinal,scenario,assertion,axis`。在副本重排、同数替换、插入旧矩阵行和区间末号 | 与本章原键逐项双向相等，四个双 F 组保留两侧，重复模式按序号独立。漏原键、重复、按范围造新键、跨治理分母或空目标均拒绝 |
| 99 L3217 | V99-02 | F99-01，99-A。68、95 原持有人补齐四个方法后，授权工具链就绪，按 V68-06/08、V95-06/08 原命令分轮，另用 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.integration.http.Round2AuditVerificationTest.R2-08*" --rerun-tasks` 和 V80-08 全命令。结果副本逐次去掉一个指定方法，只保留同类旧测试 | 四个目标各有确切方法及场景，五个大写前缀逐项命中，R2-08 与同方法另一个编号不重复计执行。删一项必须阻断该项。仅类 XML 或旧轮证据仍获准即失败。68 的设备分支仍独立 |
| 99 L3218 | V99-03 | F99-02，99-B。锁与原生输入齐备、可用隔离构建目录，授权后 `.\gradlew.bat :nightmare:prepareNightmare --offline --rerun-tasks`，按 V81-11 和 V82-05 分别执行原过滤器，另运行 `.\gradlew.bat :nightmare:testDebugUnitTest --offline --rerun-tasks`。记录各轮生成、任务和执行清单 | 五个上游候选逐项关联实际输出与声明包，主任务同终结任务的全屏集合互斥，明确过滤轮额外执行情况。上游被改、用 179 个源文件数作执行数、缺一代或借终结任务抵主目标均失败 |
| 99 L3219 | V99-04 | F99-02，99-B。取 V99-03 脱敏结果后 `$outputs = Import-Csv .\review\verification-outputs.tsv -Delimiter ([char]9)`，`$outputs \| Group-Object candidate,run,task,class`。在副本互换准备轮、插入被排除截图类、去掉一个输出、拿 reader 热池 XML 代定向结果 | 同轮且实际来源相符可联结，每个错配独立定位并拒绝。仅路径相同、旧结果或跳过直接变成功均失败，缺实际清单只留待验 |
| 99 L3220 | V99-05 | F99-03，99-C。原 13-E 及 H 所需测试经持有人核准并落地后，授权宿主先 `.\gradlew.bat :app:testDebugUnitTest --tests "*QueuedTtsPlaybackTest" --rerun-tasks`，另按 V13-04 三模式和获准的隔离音频设备操作。用仅含首模式的结果副本复核 | 停句、中断、试听和切路各有结果，正常重播仅一次，旧请求不跨代终止新请求。单模式不得签收另两者。漏试听、误外放、双终结或无设备却销现场项均失败 |
| 99 L3221 | V99-06 | F99-03，99-C。A/B 及当前分单齐备，`$owners = Import-Csv .\review\verification-owners.tsv -Delimiter ([char]9)`，`$owners \| Group-Object W,V,scenario,provider,phase`。复演 W065 先主机后联调、W091 启用与不启用盘点、W080 缺 J(5)、W048 等时钟证据。反例为整单互等、同路径两写手和删去外部前提 | 91 张旧卡的 371 次原引用逐条可回查，补项另记。先决未齐不得进入依赖节点，条件未触发保留未验，后验未完成不得整行销项。产生环、擅改路径、漏条件或把 P2 自动变成开工前置均失败 |
| 100 L2598 | V100-01 | F100-01，W036、W112。拟增 71-C 固定时钟和调用计数替身，隔离候选分为仅提供对账、完成接入、撤初始化接入三份。逐份运行 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "com.kiyori.runtime.workflows.WorkflowPlanReconciliationTest" --no-daemon`，获准隔离设备再核 `adb shell dumpsys jobscheduler com.kiyori` | 两次启动各分等价、变更、查询失败。完整链只受理一次真变更。半接入或回撤版若仍走旧替换路径只能留负例并停放行，不能以 UI 或单测通过结案。无实测 ID 或调用计数不签 |
| 100 L2599 | V100-02 | F100-02，W030 和 W135。先补 61A、94-A 拟建类，合入严格读取前、后及撤读取后各取新套件。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "com.kiyori.data.repository.ChatExportCollision61Test" --tests "com.kiyori.data.repository.ChatHistoryExportContractTest" --tests "com.kiyori.platform.services.core.ChatWindowRead94Test" --no-daemon` | 同秒两次导出、后次中断、已有成功件逐字节不变，七入口读错保窗、真实空可替换。未具备新读端的对照只记录失败，不替代候选。换用前版任一 XML、少一类或漏一个负例均拒绝 |
| 100 L2600 | V100-03 | F100-01、02，W001 仅接总表验收。三份证据自测及新断言均待建，百篇与受审表在交接侧复核，产品根只以等形合成夹具运行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_evidence_matrix ci.test.test_evidence_identity ci.test.test_evidence_replay` | 交接侧正本按第 2 章分母、同候选、同实物、同输入核对。副本逐次换号、移除别名、交换路径持有人、加反向依赖、用同名异包或旧回执顶替。正本键集相等且每个反例被指明才通过。缺表、无用例或仅总数相等均失败 |
| 100 L2601 | V100-04 | F100-01、02 的末轮重放，W003、W070、W028。已核固定来源、受审适配和拟补断言，两个目录各起新进程。`.\.venv\Scripts\python.exe -B -m unittest discover -s tools/nightmare_mobile -p test_integration.py`，再 `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/webtoapp -p test_integration.py` | 分别保留实际目录、类、方法及本次计数。两轮物化相同，单锚漂移、原件变化或生成差异须阻断。再将一次目录结果放错卡，在 V100-03 回放必须拒绝，同名套件不互相覆盖。独立壳与设备另验 |

<a id="validation"></a>

## 8. 后续实测与 `verification_pending` 清单

本章只计四项。所有命令均待实施许可、合法输入和对应拟建夹具。保留每个用例的正反回执、错误原因和真实方法，单独标记未执行环境。


| 验证键 | 状态 | 前置、样本及建议命令 | 通过与否决 |
| --- | --- | --- | --- |
| V100-01 | verification_pending | F100-01，W036、W112。拟增 71-C 固定时钟和调用计数替身，隔离候选分为仅提供对账、完成接入、撤初始化接入三份。逐份运行 `.\gradlew.bat --offline :app:testDebugUnitTest --tests "com.kiyori.runtime.workflows.WorkflowPlanReconciliationTest" --no-daemon`，获准隔离设备再核 `adb shell dumpsys jobscheduler com.kiyori` | 两次启动各分等价、变更、查询失败。完整链只受理一次真变更。半接入或回撤版若仍走旧替换路径只能留负例并停放行，不能以 UI 或单测通过结案。无实测 ID 或调用计数不签 |
| V100-02 | verification_pending | F100-02，W030 和 W135。先补 61A、94-A 拟建类，合入严格读取前、后及撤读取后各取新套件。`.\gradlew.bat --offline :app:testDebugUnitTest --tests "com.kiyori.data.repository.ChatExportCollision61Test" --tests "com.kiyori.data.repository.ChatHistoryExportContractTest" --tests "com.kiyori.platform.services.core.ChatWindowRead94Test" --no-daemon` | 同秒两次导出、后次中断、已有成功件逐字节不变，七入口读错保窗、真实空可替换。未具备新读端的对照只记录失败，不替代候选。换用前版任一 XML、少一类或漏一个负例均拒绝 |
| V100-03 | verification_pending | F100-01、02，W001 仅接总表验收。三份证据自测及新断言均待建，百篇与受审表在交接侧复核，产品根只以等形合成夹具运行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_evidence_matrix ci.test.test_evidence_identity ci.test.test_evidence_replay` | 交接侧正本按第 2 章分母、同候选、同实物、同输入核对。副本逐次换号、移除别名、交换路径持有人、加反向依赖、用同名异包或旧回执顶替。正本键集相等且每个反例被指明才通过。缺表、无用例或仅总数相等均失败 |
| V100-04 | verification_pending | F100-01、02 的末轮重放，W003、W070、W028。已核固定来源、受审适配和拟补断言，两个目录各起新进程。`.\.venv\Scripts\python.exe -B -m unittest discover -s tools/nightmare_mobile -p test_integration.py`，再 `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/webtoapp -p test_integration.py` | 分别保留实际目录、类、方法及本次计数。两轮物化相同，单锚漂移、原件变化或生成差异须阻断。再将一次目录结果放错卡，在 V100-03 回放必须拒绝，同名套件不互相覆盖。独立壳与设备另验 |

只在用户授权形成候选提交后运行 `.\.venv\Scripts\python.exe -B ci/script/check_fresh_clone.py --repository .`，候选树与工作区分别核验。里程碑签收后仍保留未执行项及撤回记录，不以本报告完成状态代替产品结果。

### 可核验源码摘录

#### F100-01 · WorkflowSchedulerInitializer 调用原仓储

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt:36-39`

```kotlin
                    workflows.forEach { workflow ->
                        if (workflow.enabled) {
                            val success = repository.scheduleWorkflow(workflow.id)
                            if (success) {
```

启动端按 enabled 进入仓储，布尔返回参与计数。旧调用仍在时，不能单凭撤掉新的初始化差量确认已停止调度。

#### F100-01 · scheduleIntervalWorkflow 的 REPLACE

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:116-120`

```kotlin
        workManager.enqueueUniquePeriodicWork(
            getWorkName(workflowId),
            ExistingPeriodicWorkPolicy.REPLACE,
            workRequest
        )
```

同名请求有替换语义。W036 先保持对账约束，W112 的接入和撤回都要核实际 WorkInfo，无法确认则停止该候选。

#### F100-02 · writeExportFile 创建输出与取消检查

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:320-323`

```kotlin
            return FileOutputStream(file).use { output ->
                val result = write(output)
                currentCoroutineContext().ensureActive()
                result
```

写入后有取消检查，随后异常路径在第 325–326 行按文件存在性清理。W030 在同文件再接读取差量后重新确认只处理本次新件。

#### F100-02 · loadChatMessagesAscAfterStrict 的时间边界

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4378-4382`

```kotlin
        val messageEntities =
            chatContentDao.getMessagesForChatAfterTimestampExclusiveAsc(
                chatId,
                afterTimestampExclusive,
                limit,
```

同文件的严格升序入口依赖排他时间边界。窗口故障与同秒导出使用不同样本，合入与撤回都要重查两边。
