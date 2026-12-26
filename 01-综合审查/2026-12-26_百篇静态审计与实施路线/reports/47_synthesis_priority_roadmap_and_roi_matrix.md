---
id: "47"
wave: 10
title: "全局 ROI 优先级矩阵与分阶段打磨总排期图"
category: "重构与演进方案"
scope: ["work/full-audit-2026-12-26/reports/01..45", "10-重构与演进方案", "work/20261226-blueprint-*", ".github/workflows", "ci", "tools", "apps/android", "apps/web-chat", "libraries/reader", "settings.gradle.kts", "docs"]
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
verification_pending_items: 9
---

# 47 全局 ROI 优先级矩阵与分阶段打磨总排期图

**第一笔改动只修全新运行器的输入顺序。** 当前两条技术流程都先检查、后准备终端源码。随后补齐选测，再收紧账号、产物、隐私与数据提交边界。包体和耗时从新候选重新测起。以下只排现有能力的修复与验证。

[先看十项](#top10) · [45 项矩阵](#matrix) · [旧图承接](#prior) · [六阶段排期](#stages) · [写入分工](#locks) · [验收](#verify)

<a id="top10"></a>

## 1. 审计目标、范围、前置基线与扫描方法

### 唯一 Top 10 高 ROI 施工项

下表是可直接引用的取单顺序。先后表示资源冲突时的优先权。只有第 5 章的箭头表示硬依赖。每行只记一个可独立判定的结果，其他报告的交叉引用、测试数量和旧施工图都不再加分。R09、R10 共用一组文件，按两个验收点串行实施。

| 顺位 | 动作标题 | 原 ID | 分 | 阶段 | 主要收益 | 准入与验收 |
| --- | --- | --- | ---: | --- | --- | --- |
| R01 | 在 readiness 前准备受信终端引用 | F44-01 | 24 | Stage 0 | 恢复两条技术流程在全新工作区执行硬检查的能力 | 路径、URL、固定对象先核准。PR 与 Android Build 均在原工作区先就绪，缺输入仍失败，V44-01 |
| R02 | 让选测覆盖真实消费者和工具自测 | F02-03 主，F02-01、F02-02、F02-04、F38-01 | 18 | Stage 1 | 后续各单可更快获得相关失败反馈，降低漏测风险 | R01 先行。协议变更包含宿主和两个运行时，工具测试命中所属套件，V02-02 至 V02-04，另对照 V38-01、V38-02 |
| R03 | 本机清除确认后才显示退出成功 | F33-01 | 19 | Stage 1 | 防止清除失败后界面误导用户 | 先封闭权益使用，再注入清除异常。区分本机和远端结果，重启复读可解释，V33-01 |
| R04 | 隔离扩展测试输出与正式白名单 | F42-01 | 18 | Stage 1 | 避免一次测试改变下一份应用的有效载荷 | 冻结正式清单。普通、测试、额外包含交替，正式目录和包内清单无越界，V42-02、V42-03 |
| R05 | 阻止弹幕凭据草稿进入可恢复状态 | F19-01 | 18 | Stage 1 | 减少设备重建时敏感输入的额外副本 | 仅用合成标记。旋转、重建后草稿不回填，已保存凭据归原加密存储，V19-02 |
| R06 | 统一阅读客户端的平台证书与主机校验 | F35-01 | 17 | Stage 1 | 统一阅读传输的信任边界 | 保留代理和源兼容清单。隔离正反样本、适配器及设备 Cronet 结果一致，失败可见，V35-01 |
| R07 | 确认最终消息已写入再发布回合完成 | F28-01 | 19 | Stage 2 | 避免聊天记录、通知和回执互相矛盾 | 普通持久回合先区分服务端结束与本地提交。失败无成功空回执，朗读异常不重写，V28-01 |
| R08 | 将 Web 消息派发后的未决结果保留为未知 | F43-01 | 19 | Stage 2 | 减少断连后的误重发 | 固定请求与会话身份。首帧前断连只发一次，明确拒绝和未知分开，V43-01 |
| R09 | 数据替换前证明所有进程已停止写入 | F05-01 | 17 | Stage 2 | 保护同名库和原代文件，给恢复建立共同前提 | 明确 Provider 首次打开点。并发仅一方准入，未静默零替换，旧进程不能回写，V05-01 |
| R10 | 全量预检回滚来源后再恢复文件 | F23-03 | 19 | Stage 2 | 保护仍完好的原件，避免错误自愈 | R09 后接入。末份副本损坏也不改任一完好原件，证据不足保留恢复屏障，V23-03、V23-04 |

### 读盘范围和计量单位

本机根为 `F:\Project`。除明确标注报告库外，下文路径相对产品仓 Kiyori。双仓 main 基线见页首及报告库 `work/full-audit-2026-12-26/00_MASTER_INDEX.md:5`。本轮限 PowerShell 静态读文本、JSON、文件元数据与 rg 检索。未运行仓库工具、构建、测试、Lint、联网或设备操作。completed 仅表示交接报告完成。

1. 从报告库 `work/full-audit-2026-12-26/reports/` 逐份读 01 至 45 的 Markdown，核对首页、八章结构、发现和验证表，再按冲突回查基线、实施、反证与撤回。第 4 章只收首格本篇 F 加两位序号、第二格 P0/P1/P2 的行，去掉包裹反引号。第 8 章按首格本篇 V 编号计一次，允许同格附状态。01 状态由章节统领，逐行搜状态词会漏十项。31 的跨篇对照表不进入分母。逐篇四个数与 YAML 相符。
2. 逐批读 `10-重构与演进方案/2026-12-26_blueprint-*/report.md` 和同目录 `report.json`，与 `work/20261226-blueprint-*/blueprint.md`、同目录 `report.json` 核对原号和范围。五组正式与原稿 findings.id 序列逐组一致。旧源树 `68fc7760d3534b1aef3dce568ac951cba609ddd8` 与本次不同。旧提案只提供遗漏范围、兼容约束和待复核假设。
3. 对照双仓 AGENTS、产品 CONTEXT、`ci/README.md:9–20`、`docs/doc-src/contracts/platform_storage.md:12`、`docs/doc-src/contracts/ai_execution.md:3–6`、`docs/doc-src/contracts/network_proxy.md:7–11`、`docs/doc-src/contracts/android_rust_runtime_boundary.md:68–72` 等。回查工作流、选择器、Gradle、存储、Android 和 Web 的重点代码。当前无终端子仓实现，仅核父边界。缺忽略输入不作为缺陷。
4. 稳定索引是本轮原 F、V 号和旧批次完整 UID。46 可在原号之上提供别名，48 的兼容结论约束准入，49 承接命令，50 承接写集。本文不假定它们已有结果。下文的分是排队用的顺序指标，不能折算资金、人天、故障概率或已节省的时间。

## 2. 现状量化画像与热点分布

### 45 篇专项复算

共 3,079,954 字节，360 个规定的二级章节。原始 375 行按修复难度为低 64、中 228、高 83。仅 F44-01 为 P0。下表 V 是验收单元，重复命令可以复用执行证据，断言分别核销。

| 波与篇号 | P0 | P1 | P2 | 原始行 | 高难 | V |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · 01–05 | 0 | 23 | 21 | 44 | 11 | 47 |
| 2 · 06–10 | 0 | 20 | 18 | 38 | 5 | 39 |
| 3 · 11–15 | 0 | 19 | 19 | 38 | 4 | 42 |
| 4 · 16–20 | 0 | 25 | 17 | 42 | 13 | 42 |
| 5 · 21–25 | 0 | 25 | 13 | 38 | 14 | 39 |
| 6 · 26–30 | 0 | 14 | 19 | 33 | 8 | 36 |
| 7 · 31–35 | 0 | 28 | 19 | 47 | 11 | 48 |
| 8 · 36–40 | 0 | 18 | 21 | 39 | 7 | 43 |
| 9 · 41–45 | 1 | 29 | 26 | 56 | 10 | 52 |
| 合计 | 1 | 201 | 173 | 375 | 83 | 388 |

### 从位置列估计冲突面

在上述 F 行的第三格，仅抽取反引号紧接 `([\w.\-]+(?:/[\w.\-]+)+):[0-9]` 的第一捕获组，每次出现都计数。相同路径随后去重，按产品根逐一验证文件存在。此法排除无目录的根文件、未带行号的补充位置、同一反引号内的后续行号。引用密度帮助排查冲突，真正独占范围还须从第 5 章的写集补齐，特别是新增测试、生成源和 CI 接线。

| 产品根 | 不同文件 | 位置命中 | 产品根 | 不同文件 | 位置命中 |
| --- | ---: | ---: | --- | ---: | ---: |
| apps | 261 | 403 | libraries | 101 | 136 |
| tools | 11 | 23 | docs | 15 | 19 |
| .github | 3 | 12 | crates | 8 | 12 |
| ci | 10 | 11 | extensions | 10 | 10 |
| buildSrc | 4 | 5 | gradle | 1 | 1 |

424 个文件共 632 次命中，64 个路径至少见于两篇。最密集的 `apps/android/build.gradle.kts` 为 12 次、6 篇，`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt` 为 9 次、3 篇，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt` 为 8 次、3 篇。对照 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt` 也有 8 次，却只来自 30。以篇数和真正写集判断互斥，可避免人为串行整个浏览器专题。

<a id="matrix"></a>

### 全局 ROI 矩阵与复算法

每篇选一个优先决策点，分数只适用于该行原号。38 的最高优先改动已并入 R02，单列余下夹具代表项。既有落地或无当前增量证据的部分不给分。五位依次为 U 用户体感、B 构建反馈杠杆、S 稳定性与合规风险、C 改造成本、Q 置信度。

- U 从 0 到 3 依次为工程内部、间接影响、特定领域直接操作、跨入口或关键主链的身份、数据、发送、首启等结果。
- B 从 0 到 3 依次为无直接作用、单套件或变体、共享检查或生成任务、跨模块选路或后续候选共用的产物与执行环境。
- S 从 1 到 3 依次为维护性、错误结果或漏验、可能涉及隐私、持久数据、重复提交、重要服务失效或硬阻断。S 高不能自行升级源严重度。
- C 按代表行第六格低、中、高对应 1、2、3。Q 为 2 表示调用顺序、配置或分支可直接定位，1 表示影响还取决于调度、引擎、设备或外部输入。两档均需实测。
- 建议权重为 `3U + 4B + 4S − 2C + Q`。让跨模块验证和不可逆后果略高于单点体验，成本只折减一次。例如 02 的 03222 得 0＋12＋8−4＋2＝18。分是可复算的专家判断，权重和分档不来自线上样本。
- 45 个代表项按分降序取前十，边界为 17，下一档为 16。再按 Stage 升序、前置已满足优先，每次从可取项中按分降序、B 降序、篇号升序取一个。R01 硬阻断，R02 是本排期统一选测的起点，R09 解锁 R10。因此 19 分不一定先于 17 分。若运行器输入已由新基线修好，则转仅验证并移出施工队列，重算十席。若 05 的 Q 在复核后下调一档，它仍是 23 的必经前置，需随依赖保留，不能为凑十项绕开。
- 数量依次为 P0/P1/P2/V。阶段列为代表项首排与该专题末批处理窗口，等值表示同阶段。多阶段专题的其余 P1 先在首排分派，按第 5 章领域依赖验收。剩余 P2 在末批前逐项裁决。不能用代表项通过替代整篇通过。

| 篇 | 数量 | 评分原号 | UBSCQ | 分 | 首排→末批 | 责任与范围 |
| --- | --- | --- | --- | ---: | --- | --- |
| 01 | 0/3/6/10 | F01-01 | 02222 | 14 | S1→S5 | 构建组·壳任务去除执行期 Project 读取。同阶段核生成物增删和 ABI，后测 KSP |
| 02 | 0/5/4/8 | F02-03 | 03222 | 18 | S1→S5 | 测试组·共享契约补配套消费者。先修错误选路和取消夹具，后动分池 |
| 03 | 0/4/4/10 | F03-01 | 30331 | 16 | S3→S4 | 启动组·主恢复前语言首读。主进程与救援隔离后测冷启 |
| 04 | 0/4/3/8 | F04-02 | 20331 | 13 | S3→S4 | 播放组·旧全屏不得结束新会话。再接发布指纹、触感与启动窗 |
| 05 | 0/7/4/11 | F05-01 | 30332 | 17 | S2→S3 | 存储组·跨进程阻写与静默证明。再收紧连接、终态及长文本 |
| 06 | 0/2/5/7 | F06-01 | 20222 | 12 | S4→S4 | 救援界面组·查询结果随请求失效。同查密码箱、弹层与忙态 |
| 07 | 0/2/4/6 | F07-02 | 20212 | 14 | S4→S4 | 设计组·题库对错色对比。先定前景背景成对语义再测采样 |
| 08 | 0/4/4/8 | F08-01 | 20221 | 11 | S4→S4 | 窗口组·阅读回跳的 IME。再验抽屉、系统栏与旧标志 |
| 09 | 0/4/3/8 | F09-02 | 30221 | 14 | S4→S4 | Shell 组·只让当前可见页消费 Back。再验脚本、工坊壳、取消 |
| 10 | 0/8/2/10 | F10-01 | 20222 | 12 | S4→S4 | 布局组·窄屏聊天模型胶囊。文档、题库、浏览器和时间轴同验 |
| 11 | 0/4/4/8 | F11-03 | 20222 | 12 | S4→S4 | 无障碍组·播放器滑杆可调。验名称、焦点、状态及触控边界 |
| 12 | 0/4/4/8 | F12-01 | 20331 | 13 | S4→S4 | 领域界面组·区分导入与重读。审计、天气、权限与空态逐项核对 |
| 13 | 0/5/3/9 | F13-01 | 20331 | 13 | S3→S4 | 媒体组·焦点先于发声。队列、拔耳机、触感和减弱动效分验 |
| 14 | 0/4/4/9 | F14-02 | 20222 | 12 | S4→S5 | 渲染组·等长正文仍刷新布局。分组、时间轴、题号和列表后测 |
| 15 | 0/2/4/8 | F15-01 | 20221 | 11 | S3→S4 | 聊天界面组·隐藏计时不能消费提示。统计、市场等按真实生命周期 |
| 16 | 0/3/3/7 | F16-02 | 20331 | 13 | S3→S3 | 工坊组·取消与端口认领同代。录音、配套连接与探针各归原作用域 |
| 17 | 0/6/4/10 | F17-01 | 20231 | 9 | S3→S5 | 文档组·打印回调等待和取消。再查工具、朗读、导入与附件 |
| 18 | 0/4/4/6 | F18-01 | 20221 | 11 | S3→S5 | 图像组·采样先于分配。核内存预算、句柄共享和可重建池 |
| 19 | 0/6/3/10 | F19-01 | 20312 | 18 | S1→S4 | 播放设置组·敏感草稿不入保存状态。后验路由、编辑和租用 |
| 20 | 0/6/3/9 | F20-03 | 30331 | 16 | S3→S3 | 服务组·麦克风提升失败即停。投屏、TTS、工坊、锁和广播分验 |
| 21 | 0/5/3/8 | F21-01 | 30331 | 16 | S2→S5 | Room 组·先验项目关联再改迁移。覆盖三库事务和查询计划 |
| 22 | 0/6/3/9 | F22-04 | 30331 | 16 | S2→S5 | 题库组·双库换名恢复同代。再核 ObjectBox 句柄、向量与 FTS |
| 23 | 0/5/2/7 | F23-03 | 30322 | 19 | S2→S2 | 备份组·覆盖前验回滚来源。全量接线还需凭据排除和各库关闭 |
| 24 | 0/4/3/8 | F24-01 | 20331 | 13 | S2→S5 | 缓存组·在用文件不可回收。对账、驱逐和日志上限另验 |
| 25 | 0/5/2/7 | F25-01 | 20321 | 15 | S1→S5 | 网络组·两个特化客户端继承路由。跳转、关闭、取消后再评池化 |
| 26 | 0/2/5/7 | F26-01 | 20331 | 13 | S2→S5 | 离线资产组·验新包后切换并保留旧包。包内差额另测 |
| 27 | 0/3/4/8 | F27-01 | 11221 | 12 | S3→S5 | 收缩组·QuickJS 按名回调先入证据。Node、Gson 保真后再精简 |
| 28 | 0/3/3/7 | F28-01 | 30322 | 19 | S2→S3 | 对话组·最终消息确认后完成。外部回合、取消与计量分验 |
| 29 | 0/3/3/6 | F29-01 | 20331 | 13 | S2→S4 | 编队组·续聊重读执行限制。再验分支正文、审计落盘与计划 |
| 30 | 0/3/4/8 | F30-01 | 20222 | 12 | S3→S4 | 浏览器组·销毁先失效旧回调。合并发布、弹窗和渲染退出各验 |
| 31 | 0/8/2/10 | F31-07 | 20331 | 13 | S2→S4 | 工作台组·草稿丢弃保护。小窗、媒体导出、渲染和超分后验 |
| 32 | 0/7/4/11 | F32-02 | 20321 | 15 | S2→S4 | 文件组·回收清单保留。文档、题库保密、语音、天气与监控分派 |
| 33 | 0/5/4/10 | F33-01 | 30322 | 19 | S1→S3 | 账号组·清除异常不可显示已退出。控屏、番剧与轮询独立验 |
| 34 | 0/5/4/9 | F34-02 | 20321 | 15 | S2→S3 | 平台组·维护等待按经过时间。再验探活、排程、书架导入和格式 |
| 35 | 0/3/5/8 | F35-01 | 30332 | 17 | S1→S3 | 阅读网络组·恢复平台验证。日志按来源去敏，清单、通知与签名单验 |
| 36 | 0/5/3/8 | F36-01 | 30222 | 15 | S4→S5 | 本地化组·首启授权和跳过可理解。七语及模块资源逐层闭合 |
| 37 | 0/5/4/10 | F37-01 | 02222 | 14 | S1→S5 | Lint 组·新增警告按实例比。先阻净新增再分类型清理 |
| 38 | 0/1/5/7 | F38-04 | 01112 | 8 | S5→S5 | 夹具组·静态样本与协议回放核对。仅索引长尾，选测已并 R02 |
| 39 | 0/5/3/10 | F39-05 | 11231 | 10 | S5→S5 | 架构组·题库确认点稳定后同包拆。逐边复核旧锁与兼容门面 |
| 40 | 0/2/6/8 | F40-01 | 20321 | 15 | S3→S5 | Rust 组·导出失败边界。再验编码、捕获外写回、解析与 CI |
| 41 | 0/5/4/10 | F41-02 | 20331 | 13 | S3→S5 | 原生组·等待在途调用归零。再核回调、映射与 16 KiB |
| 42 | 0/4/3/8 | F42-01 | 03222 | 18 | S1→S3 | 扩展组·测试与正式输出隔离。异常脱敏、回执和缓存逐项闭合 |
| 43 | 0/7/5/12 | F43-01 | 30322 | 19 | S2→S4 | Web 组·首帧前断连保留未知。上传、渲染及配套身份分验 |
| 44 | 1/5/4/10 | F44-01 | 03312 | 24 | S0→S5 | CI 组·先修两流程顺序。再核归档、触发、审计、证据和流程长尾 |
| 45 | 0/8/10/12 | F45-03 | 20222 | 12 | S1→S5 | 文档组·先纠正权限和执行承诺。领域同步纠偏，最后核目录和历史边界 |

<a id="prior"></a>

### A–E 的 27 个旧 ID 逐项交接

以下 A 至 E 依次对应 YAML 的五个正式批次。以字母替换成完整批次名再加斜杠与原号即可查 UID，表中多项按列内顺序对应。每项先核旧假设在新树是否仍成立，若已修，只补证据。13＋5＋2＋4＋3 条不加入 375 行。

| 批次与报告库证据 | 正式原号 | 承接与排期裁决 |
| --- | --- | --- |
| A，`10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:50–168` | RA1、RA2、RA3 | S3 由 03 核构造前配置首读与组件准入，S4 由 07 核正文采样，10/11 核大字和独立触控。不能提前异步化首读 |
| A，`work/20261226-blueprint-a-subprocesses/blueprint.md:208–342` | NA1、NA2、NA3 | S3 由 03 核退出诊断单次认领，S4 由 36 核独立语言、06 核设置稳定键。保持原执行路径 |
| A，`10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:283–507` | WA1、WA2、WA3、WA4、WA5 | S3 分别交 03/36 入口语言、21/03 数据库真实首发、16/05 日志初始化与 Node 停止。S4 分别交 06/09 浮层动作、08/10 宿主插槽。工坊来源限制见第 6 章 |
| A，`work/20261226-blueprint-a-subprocesses/blueprint.md:566–751` | XA1、XA2 | S3 由 04/05 固定只读指纹，S4 由 07/13 合并实时玻璃和反馈门控。D 不另建外观发布者 |
| B，`10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:2857–2918`、`work/20261226-blueprint-b-arch-deadcode/blueprint.md:13–21,85–87` | P0-LOG、P0-JS | S0 独立复核历史高优先级。前者追主通路与每个输出介质，后者先找调用或注册再审离线桥。S1 归日志维护者，35、42 只纳入各自新增源。旧稿 17 与 12＋3 均不作当前命中或已泄漏计数 |
| B，`work/20261226-blueprint-b-arch-deadcode/blueprint.md:245–278,2553–2769` | B-ARCH、B-LOCK、B-DEAD | S1 冻结现有拒绝结果。S5 由 39 按消费职责核边、按集合核锁，38 复查外部入口与保留事由。旧 551 预减、177 余量与 49 删除候选均无本轮兑现凭据，禁止按表批删 |
| C，`10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.md:42–103`、`work/20261226-blueprint-c-docs/blueprint.md:26,46–52` | C-DRIFT、C-INDEX | S1 由 45 先校正模块与脚本事实，44 留验证入口。S5 由文档组核目录和状态冲突，保留历史原文 |
| D，`10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md:38,76,114,152`、`work/20261226-blueprint-d-ui-gaps/blueprint.md:105–110` | D1-CORE、D2-OVERLAY、D3-MAIN-FLOWS、D4-SUBMODULES | S4 依次交 07/11 共享语义与控件、04/13 外部与播放器窗口、08–12 主流程、06/36 工具和语言。旧 14＋14＋23＋26 已排除 A 那 15 项，不能再拿旧 92 项相加 |
| E，`10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:39,72,105`、`work/20261226-blueprint-e-perf-apk/blueprint.md:24–41,50–57` | E1-PERF、E2-APK-R8、E3-ROB-SEC | E1 先按 20 审服务，再交 17/14/07 验等待和重组。E2 交 26/27/41，先保离线和 ABI，再于 S5 对照体积。E3 于 S1 交 35 核边界，S2–3 交 34 核解析与时钟。命中运算符不等于崩溃 |

## 3. 制度性与根因诊断

### 执行顺序与证据

`.github/workflows/pr-check.yml:36,63,127,199,235` 先关闭子模块检出，readiness 完成后才初始化，最终又按原 outcome 汇总。`.github/workflows/android-build.yml:112,123,136` 有同一顺序。`ci/script/check_formal_readiness.py:266–275,315–319,409–411` 的 check_generated_native_inputs 与 check_ssh_secret_transport 对两份源码缺失记错。反证是 `ci/script/check_fresh_clone.py:29–40` 会检出精确对象，但只在临时副本生效。由此可静态推出全新 runner 的前置冲突，远端是否启用、实际结果仍未验。治理问题是每个消费者没有把“哪棵工作树、哪个对象、什么时候准备好”作为可断言条件。F44-01 归原篇，本文只裁决排期。

`settings.gradle.kts:26–40,43–60` 可展开 18 个项目，`docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:47–63` 仍列 13 个。`tools/android/select_targeted_tests.py:12–16,26–33,81–87,110–132,161–163` 的 MODULES 只列三个入口，android_tests 以同名或 RELATED 取类，其他库通常进 app，select 最后只打印命令。反证是 `.github/workflows/pr-check.yml:535–549` 另有条件性配套测试。项目数、选测范围、实际执行、有效断言是四种不同证据。新增任务须有消费关系，不能把 18 个模块都强塞给同一个 Gradle 测试任务。

### 状态提交和历史收益

- `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt:329–346` 在 clearLocalSession 的 finally 显示 signed_out，尽管先清内存，磁盘失败仍需独立结果。`apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt:234–241` 的 DanmakuServiceSettings 对 secret 使用 rememberSaveable，已提交的加密存储无法保证草稿没进状态。`libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt:73–96` 的 okHttpClient 既有模块代理也显式配置额外校验器，两者须分别验证。
- `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2783–2794,2821–2853,3365–3393` 的写入先于 publishFinalAssistantMessage，取消会重抛，普通异常可被记录后返回。上层 shouldNotifyTurnComplete 不能由服务端结束独自决定。`apps/web-chat/src/ui/features/chat/util/chatApi.ts:452–465` 在取首个响应前就派发 POST，`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts:1449–1479` 已有 unknown 分支，但其他错误可落入 rejected。两个修复分别负责本地确认、远端受理不明，不能共用一个完成标记。
- `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:109–121,534–578` 既有进程内锁和 recoverPendingJournalStrict，现有 restoreAction 后才核目标。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:538–546,1176–1193` 已主动关库，回滚同样先复制后核验。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:54–66` 的 close 用 runCatching 后清引用，无法证明关闭成功。排他权和副本正确性需要两组独立反例。
- B 旧线抽检中，`apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:148–153` 的 onConsoleMessage 仍把自由文本交给 AppLogger。反查同一宿主主源码根下 `apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt:6–8,45,167,220,263` 五个工厂及 `apps/android/src/main/java/com/kiyori/feature/token/webview/DeepseekJsInterface.kt:7,13`，类名及工厂名只命中定义文件。范围不含动态注册或其他生成源。前者值得优先核输出，后者保持待证，不删桥、不推断线上泄漏。
- `libraries/reader/app/build.gradle.kts:144–175` 已有无显式过滤时的互补分池。`docs/TODO/android_focus/index.md:5–13` 记载阅读隔离 148→42 套、主应用任务 228.93/229.11 秒。前者为既往改变，后者为任务时长，禁止当逐套排名或与进程启停墙钟相减。报告库 `work/full-audit-2026-12-26/reports/26_apk_size_assets_native_and_ondemand_audit.md:27–30` 的历史 587,469,119 B 含 27,500,562 B 空隙，后一个 Debug 样本 547,202,106 B、空隙 0 B。首批净收益栏保持未测，不能要求本次再省同一空隙。

## 4. 发现清单（Findings）

本章五条仅指跨专题排期和取证风险。它们没有增加新的产品 P0，禁止与原始缺陷或旧批次相加后宣称独立缺陷数。

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F47-01 | P1 | `.github/workflows/pr-check.yml:63,235`、`tools/android/select_targeted_tests.py:161–163` | 若先铺开守卫，原工作树不可执行或建议命令未执行也可能被当作覆盖 | 缺候选、工作树和结果的联合准入 | 中 | 需兼容设计 |
| F47-02 | P1 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:113,570–575`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:538–545,1181–1186` | 05 与 23 若分抢同一文件，可能仅修静默或仅修副本，漏掉联合恢复条件 | 没有共同写手和两次独立验收 | 高 | 需兼容设计 |
| F47-03 | P1 | `apps/android/build.gradle.kts:1617–1622`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91,1402` | 同时改迁移、处理器和测试依据将失去旧实现比较基准 | 生成链与数据基线未分期 | 高 | 需兼容设计 |
| F47-04 | P2 | `docs/TODO/android_focus/index.md:7–13`、`libraries/reader/app/build.gradle.kts:146–148` | 重用历史 APK 空隙或不同测试入口的耗时，会误排提速与瘦身 | 缺同条件配对的收益记录 | 低 | 否 |
| F47-05 | P2 | `settings.gradle.kts:35–40`、`docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:47–63` | 按旧模块清单估计施工面，会漏分独立壳和运行时验收责任 | 项目、生成源和事实文档未共同变更 | 中 | 需兼容设计 |

**F47-01。** 第一关用同一个合并候选与各自运行环境校验固定引用。第二关把 select 的建议与最终任务、同 SHA 新报告联结。故障注入必须分别打断输入、路由、执行和结果采集，任何一层缺失都不准显示验证完成。已有 outcome 汇总必须保留。

**F47-02。** 即使 R09 通过，一个错误来源仍可破坏原件。即使 R10 通过，活跃写手仍可改回旧内容。恢复组须按“阻新开、等关闭、核全体来源、暂存与复验、切换、恢复确认”顺序验收。R09 不承诺数据可恢复，R10 不承诺连接已关闭。联合门只判整条链是否放行，不再计第三份收益。

**F47-03。** CURRENT_SCHEMA_VERSION 为 37，exportSchema 为 false。主库与 ObjectBox 共用 kapt。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:770–783,807–811` 还显示 MIGRATION_30_31 重建关联在父表替换前发生，需按生产外键条件验证。21-B 先在原 kapt 固定 schema 37 和旧库关系证据，随后核迁移，01-F 最后在隔离环境作单变量试验。不能用候选处理器自己生成的快照给自身背书。

<a id="stages"></a>

## 5. 分阶段打磨与重构方案

### 三期六阶段

Phase 1 为 Stage 0–1，先恢复检查并隔离小范围错误。Phase 2 为 Stage 2–3，解决存储提交、代际和在途资源问题。Phase 3 为 Stage 4–5，完成设备体验与可测的成本治理。S 表示 Stage，M 表示验收里程碑。阶段按证据交接，不指定虚构日期。现场不足时可准备无依赖夹具和独立修复，但阻断对应合入或发布，不把未完成门槛改写成完成。

| 阶段 | 主责与施工次序 | 里程碑与证据 | 停线与回滚 |
| --- | --- | --- | --- |
| Stage 0 · 恢复准入 | CI 负责人先做 R01。并行只读取证 B 两旧线、记录候选、版本、环境、样本、归档摘要来源和未就绪项。按 F44-02 暂停在既有受保护目录物化 | M0 为两条全新工作区均通过输入顺序正反例，远端逐条核实，其他既有拒绝原因单列。V47-01 | 引用不受信、对象不符或检查缺席即停。撤工作流变更，保持原失败可见，不跳过 readiness |
| Stage 1 · 反馈与隔离 | 测试负责人先 R02，随后账号、扩展、播放设置、阅读网络各领 R03–06。CI 同步归档预检、路径和产物审计，01 修生成输入，37 冻结增量，45 先改高风险事实。日志、隐私、路由优先核 F35-02/03、F42-02、F23-01、F25-01 至 03、F43-04 | M1 为改动到消费者有正反例，测试与正式输出互斥，合成标记不进约定输出，异常不会放开权限或静默直连。系统备份规则先验，原始快照接入留给同一恢复写手。V47-02、03、04 | 误选、正式目录变化、接纳不可信输入或已证隐私风险仍开放，停受影响链。回到最后可证明安全的候选，保留拒绝和诊断，禁回宽松策略 |
| Stage 2 · 事务和结果 | 对话与 Web 分别 R07、R08。恢复组先 R09，再 R10。21-B 原 kapt 固证、22 双库、23 排除策略可并行准备，静默后分域演练再合流。29、31 草稿、32 回收与测试保密、34 等待时钟、24 在用清理、26 离线完整性分别核结果 | M2 为存储替换前全员确认，单故障和中途退出后可解释原代或新代，迁移关联不丢，未确认提交不重复发送，旧版离线输入仍可读。V47-05、06、07 | 任一旧写回、半提交、来源不明、成功空回执或副本不符即停。停写、保留日志与原代，先用独立副本验证兼容恢复。未决事务未清不得降读端 |
| Stage 3 · 启动、生命周期与运行时 | 平台负责人先 03/05 确定首读和 IPC 代际，再 04/13/16/20/30/31/33 处理窗口、焦点、取消和回收。15 控隐藏订阅，17/18 收主线程与内存。40/41 守 JNI 生命周期，27 先补回调清单，42/43 关扩展和配套会话 | M3 为进程死亡、取消、迟到回调、服务提升失败均无越代写入，释放次数与认领对应，离线与原生回调在真实构建可用。主线程和内存结论另附现场数据。V47-08 | 旧实例覆盖、重复清理、未确认即释放、首窗不可用或 ABI 变化，整组撤调用方与适配补丁，保留稳定签名和失败状态 |
| Stage 4 · 体验闭环 | Shell 与设计组先 04/07/13 确认外观和反馈，再 08/09/19 定窗口、返回、恢复，06/10/11/12/14/36 按页面合批。15、29–32、43 的呈现随所属页面验收 | M4 为真实来源返回、键盘、焦点、受限动效、语言、错误与恢复矩阵一致，语义与业务结果同源。V47-08 | 背景页消费、不可达控件、密码回填、错译权限或旧值冒充新结果即停。逐页面撤展示层，保留已证业务边界 |
| Stage 5 · 成本和长期治理 | 构建组按 21-B→01-F 顺序隔离试验，02 再测分池。26/27/40/41 在完整包上逐变量验证。14/17/18/21/22/24/25 测余下热点。37–39 先清真实新增再议旧锁和清理。44/45 复核流程及文档 | M5 为同口径收益复验、无保护集合丢失、无未审新增，所有原 F/V 均有去向。无收益的试验记为撤回，现场未验仍单列。V47-07、08、09 | 签名、ABI、资源、旧库、套件身份或行为不等价即停对应试验。收益未超波动撤优化，回到同条件对照组，禁止重录基线抹平差异 |

### 无环依赖与关键路径

下图为候选合入所需的先后关系。并列分支可先在不相交的写集准备。每个 M 只对所列分支给出通过、失败、待验三种结果，全阶段验收取全部必需结果的交集。

```text
R01 → M0 → R02 → {R03,R04,R05,R06,输入与证据检查} → M1
M1 → {R07,R08,编队与领域写入确认}                       → M2
M1 → R09 → R10 → 分域恢复演练                           → M2
M1 → {21-B 原 kapt 37,22 双库关闭,23 规则} → 分域恢复演练
M2 → {首读与 IPC → 代际与生命周期,JNI 生命周期 → 回调清单} → M3
M3 → 外观与反馈 → 窗口与来源 → 页面矩阵                 → M4
M4 → {01-F 隔离试验,收缩与包体验证,长尾复核}             → M5
```

结构上的关键路径是 R01 → R02 → M1 → R09 → R10 → 分域恢复演练 → M2 → 首读与 IPC → M3 → 窗口与页面验收 → M4 → 终包复验 → M5。未给工期，无法推算哪条分支实际耗时最长。比如 21-B 是恢复演练和 01-F 的共同前置，禁止先换处理器再倒推原快照。R07 和 R08 在同一组回执样本上独立验证，互不等待。R09 先查早期 Provider 打开点，这只依赖当前源码，不等 S3 冷启动优化。S3 若变更首次访问顺序，必须重跑 R09 的证明，作为 S3 的验收项，不能形成反向开发依赖。

<a id="locks"></a>

### 交给 50 的独占文件与串行边界

下列每行是一组唯一写手。文件按产品根展开，新增路径仅为提案。源篇同名工单折入该行，禁止两份并行补丁。每组先交失败夹具，再交最小修复。未列的扩展写集重新检查路径与生成物归属，不能凭引用列直接开写。

| 组与责任 | 独占路径 | 要点与撤回单位 |
| --- | --- | --- |
| CI，R01 / 44-A | `.github/workflows/pr-check.yml`、`.github/workflows/android-build.yml`、拟增 `ci/test/test_workflow_execution.py` | 只接受信引用核验、主工作树准备与原检查，首次补丁不捎带调速。M0 后同一人依次接 44、42、37、40 的验证结果。按接线提交撤回 |
| 准备，44-B | `ci/script/check_formal_readiness.py`、`ci/test/test_formal_readiness.py` | 拟以 verify_terminal_ref 返回固定引用，校验基准来自受信策略。与 CI 组串行启用，撤回保留原硬检查 |
| 选测，R02 / 02-A ＋ 38 | `tools/android/select_targeted_tests.py`、`ci/test/test_select_targeted_tests.py`、`tools/android/README.md` | targets_for 取模块、测试与原因的集合并集，工具自测走所属目录。撤回映射后显式跑完整受影响套件 |
| 账号，R03 / T33-C | `apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountRepository.kt`、`apps/android/src/main/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountSecurity.kt`、`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSection.kt`、拟增 `apps/android/src/test/java/com/kiyori/platform/accounts/kiyori/KiyoriAccountTransitionTest.kt` | clearLocalSession 返回清除确认或存储失败。撤展示接线不得重新开放未确认会话 |
| 扩展，R04 / 42 甲 | `tools/example_packages/sync_example_packages.py`、`ci/test/test_toolpkg_sync.py`、`ci/README.md` | plan_outputs 在写前区分模式与目录。撤回测试物化接线，原白名单和受信产物不变 |
| 播放设置，R05 / 19-A | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt`、拟增 `apps/android/src/test/java/com/kiyori/feature/player/DanmakuInputRestorationTest.kt` | 临时输入限会话，离场清空。撤界面改动仍保留不保存凭据的断言 |
| 阅读传输，R06 / 35 | `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/http/SSLHelper.kt`、`libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt`、`libraries/reader/app/src/main/java/io/legado/app/lib/cronet/CronetHelper.kt`、拟增 `libraries/reader/app/src/test/java/io/legado/app/help/http/ReaderTransportPolicyTest.kt` | 阅读来源审查后由原维护者统一平台验证，25 只交路由断言。兼容失败停发，禁止恢复宽松校验 |
| 对话，R07 / 28-D | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt`、`apps/android/src/main/java/com/kiyori/platform/services/core/ChatTurnSubmission.kt`、`apps/android/src/main/java/com/kiyori/platform/services/core/TurnPublicationPort.kt`、`apps/android/src/test/java/com/kiyori/platform/services/core/MessageProcessingDelegateTest.kt` | persistFinal 返回已确认消息，消费同一快照。19 草稿、39 拆分后接。撤整个发布接线，禁止补发或写回不安全投影 |
| Web，R08 / 43-D | `apps/web-chat/src/ui/features/chat/util/chatApi.ts`、`apps/web-chat/src/ui/features/chat/util/chatTypes.ts`、`apps/web-chat/src/ui/features/chat/viewmodel/ChatViewModel.ts`、`apps/web-chat/src/ui/features/chat/components/ChatScreenContent.tsx`、拟增 `apps/web-chat/scripts/check-turn.mjs`、`apps/web-chat/src/ui/features/chat/util/turnState.ts` | settleSend 以真实会话和派发代际决议，当前窗口只管展示。撤渲染改动仍保留未决事实 |
| 存储，R09 → R10 / 05-D ＋ 23-C、F | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt`、拟增 `apps/android/src/main/java/com/kiyori/data/backup/ProcessMaintenanceLease.kt`、`apps/android/src/main/java/com/kiyori/data/backup/RestoreCommitProtocol.kt`、`apps/android/src/test/java/com/kiyori/data/backup/RestoreCommitProtocolTest.kt` | 同组两次提交。先阻止新开并等待已有租约退出，超时明确忙。再由 prepareRollback 检查整批、优先保留已匹配原件。23 的设备映射、备份排除、34 时钟与 39 拆分在同一写手下顺接。先停新写，保留兼容读取与未决日志 |

**其余共享文件排队。** `apps/android/build.gradle.kts` 归构建集成人，21-B 固定基准后才能轮到 01-F，26/27/35/44 各交清单和断言。`libraries/reader/app/build.gradle.kts` 由同一阅读构建维护者先核 02 身份再接 01-E 和 27。启动组独写 `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt` 和 `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt`，先交 R09 的入口屏障，再接 03/04/05 的语言与外观发布，18/24 最后接清理。05-D 与启动组以租约接口交付，启动接线未验时 R09 不通过。

题库组独写 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt`，22 先证明关闭和恢复，再交 23 快照，39 最后拆。播放器组独写 `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt`，04/31 的会话认领先于 13 焦点。下载组独写 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt`，30 先明确发布终态，24 再回收分片。文档界面组一次合并 10/11 对 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` 的布局和语义。以上分组只允许写集不交叉的源码工作并行，正式验证、生成目录物化和最终构建串行。

**基准与文档专单。** 21-B 由主库维护者独写 `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt` 与拟增 `apps/android/schemas/com.ai.assistance.operit.data.db.AppDatabase/37.json`，构建集成人同期负责原 kapt 的 room.schemaLocation 接线。原状快照审定后才能修迁移。01-F 的类型化任务和处理器试验再拆两次提交，任一生成差异先撤试验，保留基准。文档组独写 `docs/doc-src/dev-core/REPOSITORY_LAYOUT.md`，从 settings 还原 18 个项目与实际目录。核对新增或移动文档时按维护规范先用 `.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --write-catalogs`，再用 `.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --base $baseSha` 核本轮实际起点。目录差异不符只撤本次生成改动，保留原资料。

**长尾归属规则。** 对 01–45 每一原 F 建一行，先认领上表与第 2 章的特例，其余默认归本篇原工单及矩阵末批。P0 只进 S0，P1 在首排先审风险，涉及整包交付、身份、凭据、权限和用户数据的结果必须在对应入口启用前通过，不允许拖到美化批。P2 若为硬前置随前置提前，余项按同阶段原 F 号升序处理。跨主题同一修复只认一个主单，其他 F 保留别名和独立断言。旧 27 项分开记录已证、仍待证、已由新单承接或禁止实施的理由。没有证据不得写“已修”。

## 6. 兼容性、风险与红线核对表

| 维度 | 不改动项和准入条件 | 失败处置 |
| --- | --- | --- |
| 产品和身份 | `apps/android/build.gradle.kts:459,498,503–504` 的 namespace `com.ai.assistance.operit`、应用 ID `com.kiyori`、版本 0.1.0 / 1。自有辅助 APK 同样冻结，自有库 0.1.0。保留 `com.ai.assistance.operit.terminal` | 以提交、包摘要和证书识别。身份变化不接收 |
| 状态和隔离 | 原生 Kotlin/Compose 与现有 Rust/JNI 保持边界。Shell 管来源，存储、播放、下载、账号、模型和工具各有唯一 owner。适配器和 AI 只委托。阅读不依赖 app，nightmare 原 MainActivity、HarnessViewModel、执行器、命名空间保持，独立 shell 不混宿主，终端仅父仓固定 gitlink | 撤销重复状态、越代写回和静默回退的候选，失败必须明确展示 |
| 受保护接口 | `apps/android/src/compatibility/` 的 Java/AIDL、JNI 签名、native 协议、数据库和偏好格式、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION` 完整保留。ObjectBox 不升级，模型和 UID 备份均保留 | 内部修复须先有读写兼容样本。迁移前保留可靠副本，不用降版本覆盖数据 |
| 工坊来源 | `docs/doc-src/contracts/webtoapp_packaging.md:5–10,19,57–61` 只规定已审安全补丁及生成适配。09-E、20-F、21-E、T25-A、26-D 涉及的 `libraries/webtoapp/upstream/`、`libraries/webtoapp/upstream.json`、`libraries/webtoapp/source-patches.json` 和上游依赖锁均不授直接写权 | 首选现有边界内有界适配。无合规入口则停该单交维护者确认正式受审补丁与适用范围，逐文件核固定 revision、原始和结果摘要、理由、许可、生成差异及撤回。仅补登记或改锁不放行，普通行为优化不得冒充安全修复 |
| 处理器和离线资产 | 21-B 保持原 kapt、原模型与旧库样本，先固定 schema 37，再允许 01-F 隔离比较。Office、Ubuntu、FFmpeg、ONNX、Mihomo 继续离线可用。保护 `apps/android/libs/office-runtime-arm64`、`local.properties`、`work/` 及本机依赖 | 保留基准处理器和原件，逐变体重验。缺本机输入记环境待备，禁止删除或强制改联网 |
| 文档和历史 | 根 `README.md`、`README.en.md` 默认不改。如另有必要，按 `AGENTS.md:70–77` 先记录目标读者、变更理由、权威来源、排版验证、双语核对，再核两种语言。保留 `docs/TODO/history/`、许可证及历史证据语义 | 事实变更同步正式契约和专项状态，不能改旧材料替代验收 |

## 7. 防退化制度与自动化守卫设计

由 49 归并以下断言，50 将对应验证号挂到独占写集。可在现有 CI 测试中增加纯函数和合成夹具，避免增加运行时依赖。所有拟增路径为后续工单建议，本轮没创建这些文件。

| 对应发现 | 建议落点与输入 | 应拒绝的反例及正例 |
| --- | --- | --- |
| 守卫 F47-01 | 44-A 的 `ci/test/test_workflow_execution.py` 以事件、工作树、候选 SHA、任务序列核先后。44-G 拟建 `ci/script/check_gate_results.py` 比计划、实际结果和报告摘要 | 临时 clone 代替原树、任务只打印、旧 XML、必跑项跳过、无测试却绿灯均拒绝。合法不适用要有规则来源 |
| 守卫 F47-02 | 恢复组纯 JVM 表驱动测试枚举未关闭、超时、原件匹配、坏副本、旧记录、重入与跨代。另在隔离设备测真实进程。注入前后记录文件摘要及 owner、代际、结果，不记正文 | 任一租约未结束就替换、末件坏仍改前件、旧 owner 再发布、失败清除 journal 均拒绝。原件已匹配则保留。整批可证才准恢复 |
| 守卫 F47-03 | 21-B 保存受审的原 kapt schema 37、表、默认值、外键与关联样本，01-F 在另一隔离输出生成候选。核实现唯一、Room identity、全部升级边、ObjectBox 模型和 UID | 候选自换快照、只比表名、关系缺失、处理器双写均拒绝。若原 kapt 已失败，先分离修复并锁定差异，再排实验 |
| 守卫 F47-04 | 按源 F、候选、变体、设备、工具链、输入摘要、缓存、worker 和 daemon 策略绑定测量。计时依 V01-10 预热后至少五对交错样本，记录配对差中位数和范围 | 失败轮、覆盖缩水、不同口径不得报收益。先测同版重复波动，再判是否稳定超出。APK 只认同配置签后总字节差，明细解释变化，不重复加总 |
| 守卫 F47-05 | 在 `ci/test/test_select_targeted_tests.py` 与 44-F 拟建 `ci/test/test_route_coverage.py` 交叉检查模块、路径、生成源和文档。37 按 Lint 规则、路径、位置上下文及重复次数比较，39 保留原架构拒绝项 | 只按文件前缀、同数换边、改锁消警、直接修改上游或生成物均拒绝。确认例外须有责任方、理由及复查条件 |

**排期校验。** 实施清单至少保留原 F、主单、别名、阶段、前置集合、独占文件、原 V、候选 SHA、证据位置、结论、回退点。先核原 F 与 V 对应的 375、388 个唯一键均有去向，历史 UID 分表。对每个阶段将目录和生成目标展开到文件，统一分隔符并按目标文件系统核大小写，求任意两个并行写集的交集，非空则合单或增加先后边。按前驱数为零逐次出队，残留节点表示有环或缺前置。合并别名后再次检查自环。一份执行记录可以满足多个不同断言，同一收益只挂一个主单。未执行、跳过、受阻、失败、通过分开保存。

<a id="verify"></a>

## 8. 后续实测与 `verification_pending` 清单

以下均为主开发机后续建议。使用产品仓根目录、项目 `.venv` 及受信输入，按表中次序逐条串行。标为拟增的夹具或测试方法须先落地并确认能被发现。命令是各阶段代表入口，完整断言仍逐项追踪源 V，不能用这 9 行冲销 388 项。仅在获准的隔离环境和合成数据上操作，不提交、不推送。设备、远端及真实服务证据分列。

| 编号 | 状态 | 适用范围与建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V47-01 | verification_pending | M0。先 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`（后者拟增），再在准备好的 main 基准执行 `.\.venv\Scripts\python.exe -B ci/script/check_formal_readiness.py --repository . --require-main`。形成候选后另跑 `.\.venv\Scripts\python.exe -B ci/script/check_fresh_clone.py --repository .` | 冷工作区按正确引用准备后两份输入可读，缺任一仍拒绝。授权后对照两条实际运行的事件与候选树，PR 不套 main 限制，临时 clone 不替原树 |
| V47-02 | verification_pending | M1。先 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_select_targeted_tests ci.test.test_pr_check`，再 `.\.venv\Scripts\python.exe -B tools/android/select_targeted_tests.py libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxStorageContract.kt tools/example_packages/test_audit_packages.py`，审查输出后分别执行，扩展至 V38-01、02 | 宿主、两配套运行时和工具自身均入计划，回报同候选真实用例。整体验证仍覆盖删除、重命名、资源与六模块映射 |
| V47-03 | verification_pending | M1。执行 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_dependencies ci.test.test_toolpkg_sync`，随后 `.\gradlew.bat :app:testDebugUnitTest --tests "*BuiltInPackageMetadataContractTest"` | 在隔离根核验旧输入未覆盖、失败不污染正式目录，正式包内只含预期资源，缓存命中也核清单 |
| V47-04 | verification_pending | M1。拟增夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriAccountTransitionTest" --tests "*DanmakuInputRestorationTest" --tests "*DocumentLogContractTest"`，随后 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTransportPolicyTest"` | 本机清除失败可见，凭据草稿和日志中无合成标记。阅读受信样本通过、校验失败不直连。另依 B 复核两旧通路、系统与文件输出，缺调用证据单列。设备 Cronet 另验 |
| V47-05 | verification_pending | M2。扩展 `.\gradlew.bat :app:testDebugUnitTest --tests "*MessageProcessingDelegateTest"`，随后 `npm --prefix apps/web-chat run typecheck` 和拟增 `node apps/web-chat/scripts/check-turn.mjs --case interruption` | 注入最终写失败、首帧前断连与明确拒绝。没有空成功、二次 POST 或越会话结算。区分写入完成与后续朗读失败 |
| V47-06 | verification_pending | M2。补齐恢复测试后 `.\gradlew.bat :app:testDebugUnitTest --tests "*RestoreCommitProtocolTest" --tests "*RawRestorePlanTest"`，再于隔离设备 `.\gradlew.bat :app:connectedDebugAndroidTest`，逐项核 V05-01、V23-01 至 V23-05 | R09 未静默零替换，R10 坏副本零破坏，系统和原始导出均排除敏感项。恢复后数据库、WAL、绑定和题库双库同代，无法确认保留证据 |
| V47-07 | verification_pending | M2 固证，M5 对照。先 `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin --info`，再 `.\gradlew.bat :app:testDebugUnitTest --tests "*AgentProjectTest*" --tests "*ObjectBoxModelIdentityTest"`。拟增设备链测试后 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest` | 原 kapt 的 37 结构、30→31 关联、36 条迁移边及旧起点复核，先锁证据再测候选。生成物唯一，UID 不变。基准缺失或旧库未证则 01-F 不启动 |
| V47-08 | verification_pending | M3、M4。先 `.\gradlew.bat :reader:testDebugUnitTest --no-daemon --console=plain`，再 `.\gradlew.bat :app:testDebugUnitTest --no-daemon --console=plain`、`.\gradlew.bat :app:connectedDebugAndroidTest`。获准设备上用 `adb shell dumpsys activity services com.kiyori` 对照生命周期和本地 Perfetto 轨迹 | 无过滤核两池用例身份、无交集与跳过原因。按 03–20、30–33、36、40–43 原 V 验进程、JNI、焦点、帧、内存、功耗与回调。API 34–36、280dp、横竖屏、折叠、2.0×、RTL、七语与 TalkBack 矩阵逐格留证 |
| V47-09 | verification_pending | M5。依次 `.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --phase m03`、`.\.venv\Scripts\python.exe -B ci/script/normalize_lint_baseline.py --check`、`.\gradlew.bat :app:lintDebug`，按 V01-10 测量，最后串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，再 `.\.venv\Scripts\python.exe -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 $expectedCert` | 证书摘要由独立受信基准提供。核架构和 Lint 差集、同变体总字节、包身份、签名、16 KiB、完整离线资产和原生回调。收缩构建另按 27 的 V 表验证。Debug 通过不能替代收缩、设备、文档或远端验收 |

交接时由 49 将命令展开为同 SHA、同输入、同断言的证据组，50 先锁写集和依赖再派工。复核发现原号失效时保留映射与失效原因，重新评分。任何尚未取得现场证据的条目继续保持 `verification_pending`。

### 可核验源码摘录

#### F47-01 · select 的调用者只打印命令

`tools/android/select_targeted_tests.py:159-163`

```python
    if not commands:
        print("No changed paths.", file=sys.stderr)
    for command in commands:
        print(command)
    return 0
```

这里空计划也能返回零，打印出的命令尚未产生测试结果。W003 留计划，W001 收同一候选工作树实际运行的命中与结论。

#### F47-02 · restoreAction 与原代摘要

`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:570-575`

```kotlin
                        restoreAction(backup, target)
                        if (!target.isFile) {
                            allRestored = false
                            lastErr = IOException("Restored target missing after copy: ${target.absolutePath}")
                        } else if (entry.originalSha256 != null && sha256Hex(target) != entry.originalSha256) {
                            allRestored = false
```

目标在写入后才被核对。W022 须先取得跨进程静默证明，再对整批回滚来源预检。任一副本不可信时不能以试写代替验证。

#### F47-03 · Room 与 ObjectBox 的 kapt 处理器

`apps/android/build.gradle.kts:1618-1622`

```kotlin
    kapt(libs.room.compiler) // 使用kapt代替ksp

    // ObjectBox
    implementation(libs.objectbox.kotlin)
    kapt(libs.objectbox.processor)
```

两处理器共享原链。21-B 先用旧链固定 Room 37 结构和升级样本，再评 01-F 的隔离候选，不更改 ObjectBox 模型与 UID 备份。

#### F47-04 · readerHasCliTestFilter 改变隔离分池

`libraries/reader/app/build.gradle.kts:145-148`

```kotlin
    val debugTestTask = tasks.findByName("testDebugUnitTest") as? Test
    if (debugTestTask != null && !readerHasCliTestFilter) {
        val isolatedPatterns = collectReaderIsolatedTestPatterns()
        if (isolatedPatterns.isNotEmpty()) {
```

只有未带命令行过滤时才收集隔离模式。比较耗时须固定入口、用例与分池，包体另以同配置签后实包为准。

#### F47-05 · include 的独立壳与配套模块

`settings.gradle.kts:35-40`

```kotlin
include(":reader", ":reader:book", ":reader:rhino")
include(":nightmare")
include(":webtoapp", ":webtoapp:shell")
include(":agent-runtime-contract")
include(":codex-runtime")
include(":antigravity-runtime")
```

声明同时覆盖阅读子模块、独立壳、运行时契约和两套配套消费者。按逻辑工程逐个查依赖和选路，不能用目录名代替模块清单。
