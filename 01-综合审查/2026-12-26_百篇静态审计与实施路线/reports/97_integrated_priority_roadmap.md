---
id: "97"
wave: 15
title: "跨域优先级、投入与分期验收"
category: "跨域可靠性与百篇总验收"
scope: ["work/full-audit-2026-12-26/reports/", "work/20261226-blueprint-*", "10-重构与演进方案/2026-12-26_blueprint-*", ".github/workflows/", "ci/script/", "apps/android/", "libraries/reader/", "docs/doc-src/contracts/"]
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
  p2: 3
verification_pending_items: 6
---

# 97 跨域优先级、投入与分期验收

**先让两条 CI 在全新检出上完成真正的硬检查，再恢复准确选测。** 90 个代表中，输入改写、语音目标、文件编辑和聊天导出新进前十。恢复停写、传输信任、敏感草稿、打包隔离虽移出前十，仍是对应交付的必过条件。Stage 2 集中 47 个代表，其中 22 个高难，先派存储和聊天仓储持有人。

[十项次序](#top) · [90 项复算](#matrix) · [分期](#stages) · [待验](#verify) · [总索引](../00_MASTER_INDEX.md)

## 1. 审计目标、范围、前置基线与扫描方法

本机根 `F:\Project`。产品路径从 Kiyori 起算，报告路径从 Kiyori-Reports 起算。按两仓 AGENTS、产品 CONTEXT 和页首 main 对象，只以 PowerShell、rg、Git 读文本与父仓 gitlink。未运行脚本、构建、测试、Lint、设备或远端。completed 仅指本报告静态审计。

以 [46](46_synthesis_dedup_and_conflict_resolution.md) 的 G、[47](47_synthesis_priority_roadmap_and_roi_matrix.md) 的代表与权重、[49](49_synthesis_automated_guards_and_test_matrix.md) 的命令纠偏、[50](50_synthesis_execution_work_orders.md) 的路径表为起点。[48](48_synthesis_redlines_and_compatibility_audit.md) 的限制和 [96](96_integrated_findings_register.md) 的归组及补证裁决优先。本文 R 均属 97，引用旧位次明写 47:R。R 指取单先后，G 指同根问题，原 T 和 W 持有实现边界。没有为待交综合篇预分配文件。

<a id="top"></a>

### 全局 Top 10 的取单顺序

| 顺位 | 动作标题 | 原 ID | 分 | 阶段 | 主要收益 | 准入与验收 |
| --- | --- | --- | ---: | --- | --- | --- |
| R01 | 先核并准备终端固定输入 | F44-01 · G345 | 24 | Stage 0 | PR 与 Build 得以在原树硬检 | 47:R01，W001 / 44-A，无前置。缺任一文件仍拒，V44-01 |
| R02 | 选到协议的两配套消费者 | F02-03 · G012 | 18 | Stage 1 | 跨模块失败可反馈 | 47:R02，R01 后 W003 / 02-A。G010–013 与 G296 同批分判，核宿主、两配套及工具自测真实命中，V02-02 至 04、V38-01 至 02 |
| R03 | 发送采用钩子最终改写 | F73-01 · G559 | 21 | Stage 1 | 避免把旧草稿交给模型 | 新入，R02 后 73-A 只接改写。普通、排队各一次，阻断零次，V73-01。共用预算留 S3 |
| R04 | 本机清除确认后才报退出 | F33-01 · G253 | 19 | Stage 1 | 身份与重启读数一致 | 47:R03，R02 后 W004 / T33-C。先关权益，分验本机失败和远端失败，V33-01 |
| R05 | 显式语音目标失效拒发 | F87-09 · G667 | 19 | Stage 1 | 避免本地文本改投其他引擎 | 新入，R02 后 87-G 独测解析，缺目标零创建，合法别名保留，V87-09。离线另核 V60-05 |
| R06 | 补丁按原始字节验证可编辑性 | F91-01 · G694 | 19 | Stage 1 | 防跨工具写回损坏 | 新入，R02 后 91-A 供严格读，W012 唯一接入。合法 BOM 保留，坏序列零写，V91-01、06 |
| R07 | 本地最终提交后发完成 | F28-01 · G213 | 19 | Stage 2 | 消息与回执一致 | 47:R07，R04 后 W020 / 28-D。写失败无成功空回执，朗读失败不重写，V28-01 |
| R08 | 网页派发后断连保留未知 | F43-01 · G334 | 19 | Stage 2 | 避免首帧前误重发 | 47:R08，W017 后 W021 / 43-D，与 R07 核同一请求结果。断连仅一次提交，拒绝单列，V43-01 |
| R09 | 同秒导出独占新文件 | F61-07 · G468 | 19 | Stage 2 | 防取消误删最后备份 | 新入，R07 后 W030 / 61A。并发成功各自可读，失败不动旧件，V61-07 |
| R10 | 恢复先核齐全部来源 | F23-03 · G180 | 19 | Stage 2 | 保住完好原代 | 47:R10，W018→W022 提供协议→各入口接入→G033 静默后，W022 / 23-C、F 预检。末件坏也零覆盖，V05-01、V23-03 至 04 |

### 冷启动准入的反证

`.github/workflows/pr-check.yml:36,63,127,235` 和 `.github/workflows/android-build.yml:112,123,136` 都先禁子模块自动检出，随后检查，再初始化。`ci/script/check_formal_readiness.py:266-275,302-319,409-419` 对 TerminalManager.kt 与 SSHFileConnectionManager.kt 缺失记错并返回 1。已有本地检出可掩盖顺序。父仓仅核到 `160000`、`libraries/terminal`、`5bbe6bd5ecf55c0101cbfd595a78ae1ea6579dcb`。干净原树先用独立受信清单核路径、精确 URL、候选对象与权限，准备并复核实体后运行完整检查。PR 保留双父及 ARCH014，不能用别的 clone、跳过或未核候选自证。无权限仍挡，远端结果待验。

## 2. 现状量化画像与热点分布

直接读取 `work/full-audit-2026-12-26/reports/` 中 01–45、51–95 全部正文共 5,370,744 字节、720 个二级章。按章分段，第四章只收本篇首格 F、次格级别的七列行，忽略包裹反引号，按非转义竖线切列。第八章按首格 V 前缀计，兼容同格状态。每篇四数与 YAML 逐一比，附录、31 的对照表和交叉引用排除。下表难度全取第六列。原级 1/434/304，难度低中高 118/431/190。46 的 375 个旧映射逐条等于 96 的旧段，新增 364 个原号独立。按组取最高等级，G019、020、121、315 四对外均单项，得 735 组 1/433/301。811 个 V 不折叠。旧 46–50 的 26 F、41 V 与 96 的 2 F、4 V、本文页首各单列。

| 范围 | 原 F | P1 | 高难 | V | 投入热点和复核条件 |
| --- | ---: | ---: | ---: | ---: | --- |
| 01–45 | 375 | 201 | 83 | 388 | 唯一 P0 在 44，先备 CI，再排恢复与原生 |
| 51–55 | 40 | 28 | 12 | 45 | 本地正文与离线实体，53 的异常不可固化，55 仍须验证实体完整 |
| 56–60 | 50 | 38 | 22 | 55 | 最高高难数。同步和朗读均需跨来源重开，优先保旧件 |
| 61–65 | 41 | 26 | 12 | 49 | 导出、附件、请求计量分开确认，W030 集成历史仓储 |
| 66–70 | 40 | 26 | 12 | 50 | 工具未决和记忆落库，重建勾选分母与检索分页分判 |
| 71–75 | 38 | 30 | 14 | 43 | 调度与启用代际，扫描成功不证明执行器已撤 |
| 76–80 | 36 | 21 | 9 | 42 | 文件提交与外部受理，保留部分完成和未知 |
| 81–85 | 34 | 18 | 8 | 42 | 模型集合、档案和媒体清单，先核离线旧代 |
| 86–90 | 43 | 27 | 12 | 49 | 固定语音目标、VPN 停止及笔迹发布均需真实确认 |
| 91–95 | 42 | 19 | 6 | 48 | 文本原件、历史窗口、首帧配置分别验异常与迟到 |

<a id="matrix"></a>

### 评分依据与读表方法

每篇抽一个能独立决定是否放行的代表，旧 45 保留 47 的原号和档位以隔离新增影响。新增优先选写入、隐私、显式选择或主结果，兼顾可定位的正反分支。每个代表只得一次分。只比较这 90 项，余下 649 个 F 不推定低分。每行最后列的 L 是对应原报告从 YAML 首行数起的物理行，可回到具体路径、影响、根因、原难度。第七列给出接触对象、受损事实和成立条件。原单指该篇第 5 章责任人，共享文件仍由 W 持有。

- U 为 0 工程内部、1 间接、2 领域操作、3 关键主链或跨入口结果。B 为 0 无直接构建作用、1 单套件或变体、2 共享检查或生成、3 跨模块选路或共用环境产物。业务链即便跨端也不给构建分。
- S 为 1 维护、2 错果或漏验、3 隐私、持久数据、重复提交、重要服务或硬阻断。C 为原行低 1、中 2、高 3。Q 为 2 配置、顺序或分支可直证，1 还依赖外部条件或调度。Q 不代表复现。譬如 73 的双路会把原草稿提交，91 的条件写可能永久损坏原件，两者 S3。62 的引用变空仅证明展示被替换，S2。
- `3U + 4B + 4S − 2C + Q`。73 得 9+0+12−2+2＝21，91 成本多一档得 19。只作专家排序，未估人天、金额、线上概率或收益。首排指开始安排代表项的证据或差量，末批指该专题余项裁决窗口。共享写集按原卡阶段接入，跨期复验不倒置前置。

| 篇 | 数量(P0/P1/P2/V) | 评分原号 | UBSCQ | 分 | 首排→末批 | 责任与范围 | 主组与原行 |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| 01 | 0/3/6/10 | F01-01 | 02222 | 14 | S1→S5 | W008 · 壳任务执行期直读Project，适配再生共享任务会挡配置缓存 | G001 · L103 |
| 02 | 0/5/4/8 | F02-03 | 03222 | 18 | S1→S5 | W003 · 契约反向表只列宿主，跨模块选路明确漏两配套 | G012 · L167 |
| 03 | 0/4/4/10 | F03-01 | 30331 | 16 | S2→S4 | W023 · 首启语言读早于恢复，镜像未中才可能把旧代写回 | G019 · L132 |
| 04 | 0/4/3/8 | F04-02 | 20331 | 13 | S3→S4 | W042 · 全屏结束看当前展示，旧窗迟退可夺新会话 | G028 · L87 |
| 05 | 0/7/4/11 | F05-01 | 30332 | 17 | S2→S3 | W022 · 双进程各执本地锁，同名库替换没有全域排他证明 | G033 · L106 |
| 06 | 0/2/5/7 | F06-01 | 20222 | 12 | S4→S4 | W077 · 救援查询失败分支保留上次结果，空与旧易混 | G043 · L84 |
| 07 | 0/2/4/6 | F07-02 | 20212 | 14 | S4→S4 | W082 · 题库三组静态配色对比不足，影响辨认正误 | G051 · L92 |
| 08 | 0/4/4/8 | F08-01 | 20221 | 11 | S4→S4 | W079 · 阅读回跳窗口少一层输入适配，遮挡视键盘和导航模式 | G056 · L100 |
| 09 | 0/4/3/8 | F09-02 | 30221 | 14 | S4→S4 | W078 · 多栈返回按组合判权，驻留后台页可抢退 | G065 · L110 |
| 10 | 0/8/2/10 | F10-01 | 20222 | 12 | S4→S4 | W079 · 聊天280dp排队态装饰与名称固定宽度冲突 | G071 · L78 |
| 11 | 0/4/4/8 | F11-03 | 20222 | 12 | S4→S4 | W074 · 播放滑杆仅绘制拖动，三处缺可调动作 | G083 · L88 |
| 12 | 0/4/4/8 | F12-01 | 20331 | 13 | S2→S4 | W039 · 导入写后重读异常共用弹窗，异常详情可能含私密信息 | G089 · L100 |
| 13 | 0/5/3/9 | F13-01 | 20331 | 13 | S3→S4 | W042 · 视频先加载后申请焦点，小窗切换有误发声窗口 | G097 · L105 |
| 14 | 0/4/4/9 | F14-02 | 20222 | 12 | S4→S5 | W085 · 消息布局按长度复用，等长替换不使缓存键失效 | G106 · L572 |
| 15 | 0/2/4/8 | F15-01 | 20221 | 11 | S3→S4 | W052 · 对话提示在隐藏时到时可提前出队 | G113 · L86 |
| 16 | 0/3/3/7 | F16-02 | 20331 | 13 | S2→S3 | W028 · 预览端口未认领即取消，迟到停止可中断后继 | G120 · L91 |
| 17 | 0/6/4/10 | F17-01 | 20231 | 9 | S3→S5 | W053 · 打印系统回调同步等分页，阻塞程度依文档引擎 | G125 · L196 |
| 18 | 0/4/4/6 | F18-01 | 20221 | 11 | S3→S5 | W057 · 头像先分配整图，内存影响取决于尺寸和并发 | G135 · L209 |
| 19 | 0/6/3/10 | F19-01 | 20312 | 18 | S1→S4 | W006 · 弹幕未交秘密直接进入可恢复状态，增存副本 | G143 · L106 |
| 20 | 0/6/3/9 | F20-03 | 30331 | 16 | S3→S3 | W051 · 录音前台提升失败后仍可识别，依系统拒绝条件 | G154 · L167 |
| 21 | 0/5/3/8 | F21-01 | 30331 | 16 | S2→S5 | W024 · 主库关联先建再删父表，外键启用时可级联丢失 | G161 · L139 |
| 22 | 0/6/3/9 | F22-04 | 30331 | 16 | S2→S5 | W027 · 题库双库改名间若退出，重启可新建空库 | G172 · L70 |
| 23 | 0/5/2/7 | F23-03 | 30322 | 19 | S2→S2 | W022 · 恢复链先覆盖后验摘要，坏副本可毁原代 | G180 · L101 |
| 24 | 0/4/3/8 | F24-01 | 20331 | 13 | S2→S5 | W031 · 手动清缓存若遇在租附件，年龄检查无法保件 | G185 · L1110 |
| 25 | 0/5/2/7 | F25-01 | 20321 | 15 | S1→S5 | W011 · 计划和向量请求缺模块路由，受内嵌代理规则影响 | G192 · L189 |
| 26 | 0/2/5/7 | F26-01 | 20331 | 13 | S2→S5 | W028 · 工坊包先删旧再下载，断网易丢离线能力 | G199 · L102 |
| 27 | 0/3/4/8 | F27-01 | 11221 | 12 | S3→S5 | W071 · 收缩变体的回调清单缺项，能否按名找到依优化结果 | G206 · L123 |
| 28 | 0/3/3/7 | F28-01 | 30322 | 19 | S2→S3 | W020 · 普通回合最终写失败仍发完成，持久记录和通知分裂 | G213 · L91 |
| 29 | 0/3/3/6 | F29-01 | 20331 | 13 | S2→S4 | W030 · 成员续聊遇限制变化可沿用旧预算，多耗受控资源 | G219 · L77 |
| 30 | 0/3/4/8 | F30-01 | 20222 | 12 | S3→S4 | W060 · 浏览器关闭没有同步作废结果校验，旧回调仍可入场 | G225 · L81 |
| 31 | 0/8/2/10 | F31-07 | 20331 | 13 | S2→S4 | W035 · 编辑丢弃与自动保存重叠，重建可删旧草稿 | G238 · L82 |
| 32 | 0/7/4/11 | F32-02 | 20321 | 15 | S2→S4 | W033 · 回收载荷若无法确认，先删清单可失恢复路径 | G243 · L75 |
| 33 | 0/5/4/10 | F33-01 | 30322 | 19 | S1→S3 | W004 · 退出清除异常仍发布成功，持久身份未确认 | G253 · L68 |
| 34 | 0/5/4/9 | F34-02 | 20321 | 15 | S2→S3 | W022 · 维护计时吃墙钟，跳时可过早结束阻写等待 | G263 · L5059 |
| 35 | 0/3/5/8 | F35-01 | 30332 | 17 | S1→S3 | W007 · 阅读共享客户端构造覆盖平台信任默认，跨来源传输受影响 | G271 · L105 |
| 36 | 0/5/3/8 | F36-01 | 30222 | 15 | S4→S5 | W087 · 首启115键无异语文案，授权选择缺可读说明 | G279 · L606 |
| 37 | 0/5/4/10 | F37-01 | 02222 | 14 | S1→S5 | W015 · 共享Lint准入查错误，新增警告缺逐实例阻断 | G287 · L110 |
| 38 | 0/1/5/7 | F38-04 | 01112 | 8 | S5→S5 | 38 原单 · 单套夹具和内联样本并存，静态未见回放绑定 | G299 · L108 |
| 39 | 0/5/3/10 | F39-05 | 11231 | 10 | S5→S5 | W089 · 题库拆分牵动单套事务回归，越过确认点依实际切法 | G306 · L76 |
| 40 | 0/2/6/8 | F40-01 | 20321 | 15 | S3→S5 | W064 · 搜索导出未包展开失败，若触发可中断原生调用 | G310 · L138 |
| 41 | 0/5/4/10 | F41-02 | 20331 | 13 | S3→S5 | W066 · 推理取指针后解锁，释放竞态下在途句柄可失效 | G319 · L96 |
| 42 | 0/4/3/8 | F42-01 | 03222 | 18 | S1→S3 | W005 · 测试与正式生成共目录，后继打包共用载荷可多项 | G327 · L161 |
| 43 | 0/7/5/12 | F43-01 | 30322 | 19 | S2→S4 | W021 · 网页提交首帧前异常映射未发送，诱发重复提交 | G334 · L71 |
| 44 | 1/5/4/10 | F44-01 | 03312 | 24 | S0→S5 | W001 · 两流程硬检早于准备，干净工作树必缺终端输入 | G345 · L91 |
| 45 | 0/8/10/12 | F45-03 | 20222 | 12 | S1→S5 | W019 · 编队说明仍承诺只读，与现行授权分工冲突 | G357 · L139 |
| 51 | 0/4/3/8 | F51-05 | 20212 | 14 | S4→S4 | 51 原单 · 重定位只枚举非重叠项，歧义选择会漏候选 | G376 · L106 |
| 52 | 0/2/2/6 | F52-01 | 20221 | 11 | S3→S4 | 52 原单 · 翻页动画被重排中断可残留待提交方向 | G379 · L80 |
| 53 | 0/9/2/11 | F53-01 | 20332 | 14 | S2→S3 | 53 原单 · 本地短章负差仍逆搬，后文存在覆盖路径 | G383 · L87 |
| 54 | 0/6/2/9 | F54-04 | 20322 | 16 | S2→S3 | 54 原单 · 解析检查关闭保存仍先改标题，污染持久章节 | G397 · L97 |
| 55 | 0/7/3/11 | F55-07 | 20222 | 12 | S2→S3 | 55 原单 · 下载以弱缓存短路，空文件也能被跳过 | G408 · L109 |
| 56 | 0/7/3/11 | F56-01 | 20222 | 12 | S2→S4 | 56 原单 / W072 · 主动拉取确认回送本地位置，远端选择失效 | G412 · L74 |
| 57 | 0/9/2/12 | F57-01 | 20322 | 16 | S2→S4 | 57 原单 · 订阅改址仍按旧下标保留状态，能改他源配置 | G422 · L87 |
| 58 | 0/8/2/11 | F58-01 | 20312 | 18 | S2→S3 | 58 原单 · 漫画显式缺键也落最近书，可能写错进度 | G433 · L90 |
| 59 | 0/6/2/9 | F59-05 | 20321 | 15 | S2→S4 | 59 原单 · 翻译词表快照若落后自动学习，整表可误删词 | G447 · L87 |
| 60 | 0/8/3/12 | F60-01 | 20232 | 10 | S3→S4 | 60 原单 / W049、W055 · 朗读直读过滤独立规则音色，已有选择无法兑现 | G451 · L71 |
| 61 | 0/6/2/8 | F61-07 | 30322 | 19 | S2→S2 | 61 原单 61A→W030 · 全局导出外层秒级同名直接打开，失败清理可删旧备份 | G468 · L86 |
| 62 | 0/4/3/9 | F62-02 | 20222 | 12 | S2→S3 | 62 原单 62-A / W012 · 引用只看载荷并补空，拒读可替换有效展示 | G471 · L96 |
| 63 | 0/7/3/12 | F63-02 | 30222 | 15 | S2→S3 | 63 原单 63-C / W057 · 普通发送空群和无群同路，可选错目标角色 | G478 · L86 |
| 64 | 0/4/4/10 | F64-01 | 30231 | 12 | S2→S3 | 64 原单 · 多服务排队先吃分钟额，跨窗挤占取决于并发 | G487 · L90 |
| 65 | 0/5/3/10 | F65-01 | 30232 | 13 | S2→S3 | 65 原单 · 请求计量混用总数与分桶，正读取量下少计或重计 | G495 · L107 |
| 66 | 0/5/3/10 | F66-01 | 20222 | 12 | S2→S3 | 66 原单 · 搜索双查询按输出与动作分算，有效卡被拒 | G503 · L75 |
| 67 | 0/9/2/12 | F67-02 | 20322 | 16 | S2→S3 | 67 原单 67-B / W026 · 记忆实体创建异常转空，未落库也可清队 | G512 · L73 |
| 68 | 0/5/3/10 | F68-01 | 20222 | 12 | S2→S3 | 68 原单 / W026 · 历史检索传播仍取现边，晚建关系改变分页 | G522 · L89 |
| 69 | 0/2/3/8 | F69-01 | 30332 | 17 | S2→S3 | 69 原单 · 工具执行未决降为失败反馈，持久调用可被误闭合 | G530 · L91 |
| 70 | 0/5/3/10 | F70-02 | 30222 | 15 | S2→S3 | 70 原单 70-B / W030、63-C · 发送阈值用容错空读，门槛可被低估放行 | G536 · L79 |
| 71 | 0/7/1/9 | F71-01 | 20332 | 14 | S2→S3 | 71 原单 / 调度归W036 · 工作流逆闭包放行非选分支，工具可有额外副作用 | G543 · L93 |
| 72 | 0/6/2/9 | F72-03 | 20331 | 13 | S2→S3 | 72 原单 / W039 · 扩展扫描暂败时会用可运行集覆盖已启偏好 | G553 · L74 |
| 73 | 0/6/2/10 | F73-01 | 30312 | 21 | S1→S3 | 73 原单 73-A · 普通和排队发送只消费外层替换，原草稿可误交 | G559 · L90 |
| 74 | 0/5/2/7 | F74-04 | 20331 | 13 | S2→S3 | 74 原单 / W039 · MCP加载间若禁用，旧工具仍可登记并供调用 | G570 · L71 |
| 75 | 0/6/1/8 | F75-01 | 20322 | 16 | S2→S3 | 75 原单 · 市场默认项与标记选择分离，可能写入另版包 | G574 · L78 |
| 76 | 0/6/3/10 | F76-01 | 20331 | 13 | S2→S3 | 76 原单 / W060仅核 · 工作区编辑若并发外改，后端无条件写可覆盖他版 | G581 · L57 |
| 77 | 0/3/3/6 | F77-01 | 20321 | 15 | S2→S3 | 77 原单 · 用户脚本若仅返回头部，确认后可替换可用正文 | G590 · L75 |
| 78 | 0/1/4/7 | F78-01 | 20322 | 16 | S2→S4 | 78 原单 · 书签回写时间参与同序打破平局，重导可改错条目 | G596 · L89 |
| 79 | 0/7/3/11 | F79-02 | 20331 | 13 | S2→S3 | 79 原单 · 文档多件回搬逐件发布，中断后可能遗留半批 | G602 · L74 |
| 80 | 0/4/2/8 | F80-04 | 30331 | 16 | S2→S3 | 80 原单 · 外部发送等待若超时，受理迟到缺观察可重复处理 | G614 · L87 |
| 81 | 0/5/5/11 | F81-01 | 20331 | 13 | S2→S3 | 81 原单 · 模型同名正式路径解包，失败时可丢旧目录 | G617 · L72 |
| 82 | 0/1/3/7 | F82-01 | 20321 | 15 | S2→S3 | 82 原单 / W070仅核 · 生图快照出错可串任务归档，影响所选导出内容 | G627 · L77 |
| 83 | 0/5/3/9 | F83-08 | 20312 | 18 | S1→S3 | 83 原单 83-F · 形象推断直接记录回复原文，通用过滤难保隐私 | G638 · L77 |
| 84 | 0/4/3/8 | F84-05 | 20312 | 18 | S2→S3 | 84 原单 · 曲库解码把错型当缺失，少项仍能提交 | G643 · L88 |
| 85 | 0/3/2/7 | F85-04 | 20322 | 16 | S3→S4 | 85 原单 · 弹幕账本写不管键数，删除历史可使重读失败 | G649 · L68 |
| 86 | 0/3/5/10 | F86-03 | 20221 | 11 | S3→S4 | 86 原单 · 视频切账号后返回快照若未撤销，可回旧详情 | G653 · L66 |
| 87 | 0/8/4/12 | F87-09 | 30322 | 19 | S1→S3 | 87 原单 87-G · 显式语音目标未命中仍取当前项，跨入口文本可改投 | G667 · L83 |
| 88 | 0/4/2/8 | F88-01 | 30331 | 16 | S2→S3 | 88 原单 · 录音到提交间换会话，迟绑定可把语音交错对象 | G671 · L83 |
| 89 | 0/6/1/8 | F89-07 | 30331 | 16 | S1→S3 | 89 原单 / W011 · 共享代理未确认退出若复用目录，可能双代占用 | G683 · L85 |
| 90 | 0/6/4/11 | F90-02 | 20321 | 15 | S2→S3 | 90 原单 / W053 · 笔迹写后无回读，平台未发布仍准离开可丢编辑 | G685 · L64 |
| 91 | 0/6/3/10 | F91-01 | 30322 | 19 | S1→S2 | 91 原单 91-A / W012 · 文件补丁首读容错改字节，跨工作区写回可损原件 | G694 · L64 |
| 92 | 0/4/4/10 | F92-01 | 20222 | 12 | S3→S4 | 92 原单 · 文件检索和行读取对单CR计行不同，位置互错 | G703 · L76 |
| 93 | 0/1/5/6 | F93-03 | 20221 | 11 | S4→S4 | 93 原单 · 设置返回双协程逆序可把权限读数改旧 | G713 · L68 |
| 94 | 0/4/5/11 | F94-01 | 30222 | 15 | S2→S4 | 94 原单 / W030、63-C · 历史消息范围读异常变空窗，同时丢双边界 | G717 · L83 |
| 95 | 0/4/6/11 | F95-01 | 20221 | 11 | S3→S4 | 95 原单 · 回答卡偏好未读先允挂载，实际创建依调度 | G726 · L94 |

### 入围、并列与敏感性

先定席位，再按依赖取单。以分降序、B 降序、篇号升序打破并列。原始前十依次是 44（24）、73（21）、23、28、33、43、61、87、91（同为 19）、02（18）。18 分档依次为 02、42、19、58、83、84。02 与 42 同为 B3，同分同杠杆才按较小篇号。下一档 05、35、69 各 17。十席不含双计主组。取单时 S0 先行，S1 先取 W003，余下就绪项沿用分序。S2 先走 W020、W021，W020 交付后可开 W030，W022 在等待齐套静默证明时同步交协议。第 1 章假定常规回执先于全域静默就绪。如果静默先齐，按同分篇号提早取 23，无须等待 61。没有 R09→R10 的新依赖。

| 旧席 | 本次决定 | 仍须保留的硬条件 |
| --- | --- | --- |
| 47:R01、02、03、07、08、10 | 对应 R01、02、04、07、08、10 | 账号先于本地完成，网页先验卡片，恢复预检先验停写 |
| 47:R04、05 | 同分让位，W005 / 42 甲和 W006 / 19-A 仍在 M1 前 | V42-02、03 交替生成不污染正式载荷，V19-02 重建不回填合成草稿 |
| 47:R06 | 17 分，W007 仍在 M1 前 | V35-01 平台信任与主机规则、代理及 Cronet 逐路通过，不恢复宽松校验 |
| 47:R09 | 17 分，W022 / 05-D 先于 G180 | V05-01 首次打开与在途写均静默才能替换，保留两次签收 |
| 新增四席 | R03、05、06、09 占用四席，无单项互相替代关系 | 其余 18 分项中 83-F 在 S1 与 W010 核日志，58-A、84-A 在 S2 首批验错书零写、坏字段整批拒，V83-09、V58-01、V84-05 |

只变 B 权重至 5，44 得 27，02 与 42 均得 21，按 B 先于 73，19 分档末位 91 移出。降到 3，44 与 73 同 21，44 仍先取，02 降到 15，19 篇以 18 分入围，W003 仍为公共前置。单独把 87 的 Q 降为 1 时变 18，02 与 42 占最后两席。若新基线消除 G345，先保留冷检复验，再移出施工排名，由 42 顺补。没有一处改变原 P 级。

### 旧图和治理分账

分别核 `10-重构与演进方案/2026-12-26_blueprint-*/report.md` 与 `work/20261226-blueprint-*/blueprint.md` 的实施条件，两侧 report.json 的 13/5/2/4/3 个 ID 逐组同序。旧 A–E 的 2/18/7 不计收益与领域 P0。沿用 96 的 171 个 UID 与路径组合，109 同、4 异、58 无摘要。缺摘要保持待核。

| 旧图 | 此次排法 |
| --- | --- |
| A 与 D | RA1 交 W055 核构造期，NA2 只按实际差异复验。九项同写归 A，D 交验收，G01-01 只预检。W076 复核共用滑杆，三个定位不计三次收益 |
| B | S0 的 W002 仅只读追 P0-LOG、P0-JS 的控制台、模型列表与动态登记，未证可达保持未定。M0 后才给已证残差派脱敏。B-DEAD 的 49 个候选逐件查消费者与恢复用途，不沿用删除许可 |
| C | C-DRIFT 由 W019 同步权威事实，C-INDEX 后验目录和链接，不重写历史时间戳 |
| E | E1 只比同入口重复配对，E2 经 W071 后到 W091，E3 补现有风险断言。`docs/TODO/android_focus/index.md:8-13` 的 42 套隔离池与零空隙记录已使旧假设失效，不能结转历史包体差额 |

## 3. 制度性与根因诊断

**交付阶段会把同一功能拆成多个可观察结果。** 复核 50 的 91 张 W 卡第三列，110 条已列前置均指向较早卡。唯一文件表 796 行、796 条不同路径。96 的旧表交点 47 行涉及 30 个 W。代表项中 16 个新增 F 命中该交点表，60 同时涉及 W049 和 W055。这里只算显式位置，不能据此给其余路径自动授权。W036 仅管 Android 工作流编辑、仓储和调度配合，CI 两条工作流由 W001 持有。

1. **输入改写与持久完成。** `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:136-156` 在替换后更新内层 current，阻断和消费已有短路。`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookRegistry.kt:116-134` 只在 REPLACE 分支取新文本。若仅测桥返回的 text，会漏掉外层继续带旧草稿。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2821-2853,3365-3393` 的写入确认即使修好，也只能证明给定回合完成。三处按同一合成提交标识留独立断言，73 的预算修复不挤占输入纠偏首批。
2. **显示成功与可逆编辑。** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:829-859,3388-3420` 已在补丁入口挡明确失败，文本探测后 readText 成功仍不足以证明字节可逆。`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:933-948,963-978` 还可把失败载荷投成空。若只验失败状态，第二类会漏。反之，禁止合法空文件或禁所有替换字符又会误挡正例。W012 将严格读限于条件编辑，62-A 单验事实可见。
3. **离线命中与引擎选择。** `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1597-1605,1676-1692` 的统一语音项只取 ID 与显示名，其他引擎已有修订维度。`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:126-157,184-204` 显式目标缺失和无指定都可到 current，再创建服务。递归检查能挡特定系统配置，不能证明选择正确。若把热缓存当廉价回归样本，会缺失引擎选择现场。96 已分 G455 与 G667，本篇再规定两批证据的投入与失效时点，不另立业务缺陷。

## 4. 发现清单（Findings）

以下只计交接方案的条件性风险。97-A 至 C 是验收分工，运行时改造全部并回原卡。

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F97-01 | P2 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:151-156`、`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookRegistry.kt:116-134` | S1 若用桥内结果直接放行 S2 发送，实际投递错误仍能通过完成验收 | 输入、受理、持久完成缺跨阶段同样本对照 | 低 | R48-02/03/05，保留钩子协议 |
| F97-02 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:829-841,3399-3420`、`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:933-948` | S1 严格编辑与 S2 引用共用一个“读取通过”结论，可漏坏字节覆盖或误清引用 | 同一输入的读权限和编辑资格没有分别核销 | 低 | R48-02/06，保留旧读接口 |
| F97-03 | P2 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1676-1684`、`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:137-146,198-204` | S3 只重放热样本会掩盖 S1 目标解析回归，冷样本也不能证明旧件可复用 | 缓存状态未进入复验成本与失效条件 | 中 | R48-03/04/07，保护离线件与桥 |

<a id="stages"></a>

## 5. 分阶段打磨与重构方案

### 三期六阶段的投入与退出

首排按代表低/中/高列出。只为安排复核席位。共 9/50/31，阶段间不能用档位相加换算工时。S2 的 22 个高难先分离存储、聊天、阅读、工作流责任人，单一共享路径排队。各专项其余 P1 在首排之前认领，凡涉及身份、写入、权限、隐私均在对应入口放行前验收。其余 P2 按末批及原号处理，若为硬前置则随前置提前。

| 期与里程碑 | 首排低/中/高 | 负责人、前置与工作 | 退出、未通过时的处理 |
| --- | --- | --- | --- |
| 一 · Stage 0 · M0 | 1/0/0 | W001 仅接两条流程顺序。W002 旧 B 只读并行 | 两条冷原树的正确对象通过、缺件拒绝。撤新接线同时停交付，不能撤掉硬检 |
| 一 · Stage 1 · M1 | 3/9/2 | M0→W003→W004–019 按原卡。并入 R03、05、06 与 83-F，先验证固定目标、原文、凭据、产物隔离。W011 只取 89 的退出判据 | 每个受影响模块有真实结果，W017 卡片准入、W018 排除规则先证。失效撤本次消费并恢复全量选测，冻结受影响输出 |
| 二 · Stage 2 · M2 | 2/23/22 | M1 后 W020–040。W018→W022 协议→W023 和 W010 首读接入→G033→G180。W024、026、027、034 分域关闭与重开另证。W020→W030→W039。71-A 先验未选分支零调用 | 旧代不得回写，备份和文件无覆盖，未知不得重发。停副作用、排空并保留日记，整批可证才用同卷匹配副本，未证不降级 |
| 二 · Stage 3 · M3 | 0/10/6 | M2 后 W041–071。W025→W055 核离线，W023→W059，W039 与 72-C、W059 共用截止接好再验 73-A/B 的超时；W053 核打印与笔迹 | 设备复核迟到、取消、缓存两态与进程重开，原生在途归零。撤消费者后撤共享接线，停错误路由，重验受影响静默条件 |
| 三 · Stage 4 · M4 | 2/8/0 | M3 后 W072–087。W023、W042→W072→W073→W078，W053 与 W078 后 W081。51 选择、93 权限、94 窗口、95 可见期分别回查 | 来源返回、280dp、2.0 倍字体、RTL、七语与 TalkBack 逐格留证。撤新投影，保留原状态，不让后台页接管 |
| 三 · Stage 5 · M5 | 1/0/1 | M4 后 W088–091。W024 原 kapt 的 Room 37 基准和迁移样本、W025、W071 先于 W090。W015、071、089 先于 W091 | 同候选、同池、同变体核回归与收益。撤处理器实验和收缩候选，留原模型、旧包与全部既有证据。无同口径对照不报收益 |

S0 只交 W001 的准备结果，后续 W005、013、014、015、071 报告由其在各自完成后接收。W022 的协议提供与静默签收也各设节点。节点按阶段、同阶段提供顺序、复验轮次递增，旧证据过期建新复验节点，禁止画回原提供节点。W002 继续只读直到 M0 后另核残差。M0–M5 均为未来条件，本次均未签收。

### 互斥工单与回退点

三期依次为先固定失败样本、按原所有者接入、重算失效证据。下表每行只列与本篇判据有关的精确路径。所有改动均属未来原工单，97 只交验收差量，每个文件仅由列出的一个持有人动笔，已有测试只按原归属扩展。拟建项本轮未创建。路径变动先重查 50、96 和对应专项第 5 章。

| 单与唯一签收人 | 一期样本与前置 | 二期接入与文件持有人 | 三期退出与回退 |
| --- | --- | --- | --- |
| 97-A · 73-A 输入维护人，F97-01 → V97-01、02 | W003 后由 73-A 拟建 `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookInput73Test.kt`，同一轮甲改乙，取直发、排队、消费三条轨迹 | 73-A 独写 `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt`，有有效变化才交 REPLACE，保留 notice。W020 只在 `apps/android/src/test/java/com/kiyori/platform/services/core/MessageProcessingDelegateTest.kt` 补写失败断言。W052 的 `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:2308-2337,2530-2576` 只核两入口 | W039、72-C、W059 接入预算后重跑阻断和取消。撤本次桥增量，停止错误投递，未决不重发 |
| 97-B · W012 文件工具维护人，F97-02 → V97-03、04 | W003 后 91-A 拟建 `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/TextOriginGuardTest.kt`，62-A 拟建 `apps/android/src/test/java/com/kiyori/platform/services/core/AttachmentPreparationTest.kt`。同一合成原件分别给两条链 | 91-A 在 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt` 提供严格读，W012 在 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt` 接首读和提交前复核。62-A 在 `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt` 先验成功和类型再发布 | 重验空、坏、取消和等属性外改。先撤消费端再撤助手接线，停未证条件写，保留竞争版与上次有效引用 |
| 97-C · 87-G 语音维护人，F97-03 → V97-05、06 | R02 后 87-G 扩展 `apps/android/src/test/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngineTest.kt`，60-E 拟建 `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderProfileIdentityTest.kt`。先区分无指定和指定失效 | 87-G 在 `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt` 先决目标再建引擎。W025 后 60-E 仅在 `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderTtsBridge.kt` 投影已公开字段，W055 独写 `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt` 的复用判定 | 保留历史键和离线件。缺完整修订证据不放行复用。先撤新读端，停止无法确认目标的调用，不回退到当前项 |

## 6. 兼容性、风险与红线核对表

| 范围 | 冻结与否决条件 |
| --- | --- |
| 身份与单一状态 | 自有 APK 0.1.0/1、库 0.1.0，com.kiyori、com.ai.assistance.operit、终端命名空间、变体、市场兼容值、历史路由与存储保持。Shell、权限、账号、播放、下载、写入沿用原 owner。UI 只消费，未知不补发、不改模型、不静默直连 |
| 协议与恢复 | Java 兼容入口、AIDL/JNI、native、ToolPkg/MCP、偏好、`.operit/config.json`、旧库及备份、ObjectBox 版本、模型和 UID 备份冻结。`docs/doc-src/contracts/platform_storage.md:12` 的恢复边界先验。禁止清库或降级。`docs/doc-src/contracts/ai_execution.md:434-440` 的协议保留 |
| 模块隔离 | 按 `docs/doc-src/contracts/legado_md3_reading.md:14-21` 保持 reader 不依赖 app。Nightmare 保持 com.abrah.nightmare、原 MainActivity、HarnessViewModel、执行器和存储。webtoapp:shell 独立。terminal 只核父引用 |
| 受保护来源 | 按 `docs/doc-src/contracts/webtoapp_packaging.md:5-10`，09-E、20-F、21-E、T25-A、26-D 共 24 条上游路径只作证据。上游目录、upstream.json、source-patches.json、来源与依赖锁只读。仅 W028 / 48-C 可在契约内评估 `tools/webtoapp/integration.py` 和 `tools/webtoapp/test_integration.py`，超出即停，拒绝手改生成物 |
| 输入与历史 | 保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo 离线能力、许可和署名。本机忽略输入缺失只记环境待备。README.md 与 README.en.md 默认冻结，另案先记读者、理由、权威来源、排版验证、双语核对。历史材料、日志恢复证据和旧交付不可覆盖 |
| 授权 | 合成样本，不读真实日志、令牌和正文。按 `docs/doc-src/contracts/network_proxy.md:7-14` 区分合法显式路由和异常。签名、上传、服务、设备与远端另行授权，验证通过不自动触发分发 |

## 7. 防退化制度与自动化守卫设计

建议在原测试入口及交接复核中执行以下判定，不新增产品能力。

1. 维护者按 `F → G → 主责 / 唯一文件持有人 → 前置节点 → 原 V` 记录。保留候选、环境、输入分类、断言、实际命中、证据与撤回点。扫描时若 739 个原号有空组或多组、811 个 V 有漏项、等级与成员最高值不符、代表 C 不等于原难度、回算分或榜单不符，拒绝交接。以 G019 两原号各留断言为正例，将 G455 和 G667 并成一次验收为反例。
2. 先将共享路径、别名和生成来源折回实际文件，取并行写集交集。若非空，交原持有人合单或排先后。将协议提供和签收拆开，按前置数归零出队，每条边只扣一次。未入队者逐一查缺失或环。W022 全单先等 W023 全单是反例。评分变化只重排已就绪项。
3. 97-A 按输入代和提交身份比较 `outerText == acceptedText`，同时要求改写后的两者等于乙。只用合成枚举记账，不采集实际文本。阻断、消费时受理次数为零，受理后落盘失败完成次数也为零。预算或任一来源入口变化，两个断言都失效。
4. 97-B 以 `success && expectedPayload && sameRevision` 判可显示，以 `strictDecode && originalBytesMatch && sameTarget` 判条件写。成功空文本前者可真，容错展示不推出后者。工具公共读端变更时同时重跑两组，单改引用格式不替代原件测试。
5. 97-C 记录缓存命中位、目标类别和假引擎创建数。命中时零创建不能推出缺失目标被拒。显式失效必须另跑冷样本，命中与未命中均不允许静默重制。配置、键、解析或清洗规则改动时两系复验。分开记录通过、失败、受阻、跳过与未运行，任何结果不得凭旧 XML 代签。

<a id="verify"></a>

## 8. 后续实测与 `verification_pending` 清单

后续仅在获准的产品根、同一候选、可信工具链及离线依赖已备时串行执行。拟建类或新增断言须先落地并核发现数，未建、零命中、跳过或报告不属本轮均不得通过。这里只验治理差量，原 811 项、49 的纠偏、设备及远端结果继续独立记录。reader 和 app 分次执行，定向过滤不证明全量分池。

| 编号 | 状态 | 前提与建议命令 | 样本、通过与失败 |
| --- | --- | --- | --- |
| V97-01 | verification_pending | F97-01 / 97-A，73-A 拟建内外桥联测及普通、排队替身后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookInput73Test.replace*" --tests "*ChatInputHookSubmissionTest"` | 甲改乙后允许，外层和两入口分别只收乙一次。block、consume 零提交。只见桥内乙、外层回甲或二次受理均失败 |
| V97-02 | verification_pending | F97-01 / 97-A，W020 已扩展，73-A/B 共用截止接齐，拟建失败样本后，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*HookInput73Test.failure*" --tests "*PendingQueueSubmissionTest" --tests "*MessageProcessingDelegateTest"` | 同标识分测阻断、父取消、已受理后最终写失败、朗读失败。取消传播，未落库不完成，已落库不重写。若混同取消和超时、再发或空成功即失败 |
| V97-03 | verification_pending | F97-02 / 97-B，91-A 拟建并由 W012 接线，隔离本地目录，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*TextOriginGuardTest.origin*" --tests "*TextOriginGuardTest.concurrent*" --tests "*LocalStagedTextWriteTest"` | 合法 BOM 与 U+FFFD 保留，首 512 字节后坏序列或等长等时竞争版零提交，稳定合法版恰一次。损坏原件、误拒或残留本次暂存即失败 |
| V97-04 | verification_pending | F97-02 / 97-B，62-A 拟建并配同一文件样本和目录工具替身，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "com.kiyori.platform.services.core.AttachmentPreparationTest" --tests "com.kiyori.platform.services.core.AttachmentMarkupCodecTest"` | 成功空文件和空目录可辨。已有有效引用后注入拒读、返回错误类型和迟到响应，旧引用不变。两类须分别有本轮 XML 且命中预期方法。后缀误中 MnnAttachmentPreparationTest 或仅另一类通过均不得代签。误报空、清旧或由展示成功推准写即失败 |
| V97-05 | verification_pending | F97-03 / 97-C，87-G 扩展现有类及假的工厂计数，使用隔离空缓存，`.\gradlew.bat --offline :app:testDebugUnitTest --tests "*KiyoriTtsRelayEngineTest"` | 无指定用原默认，有效别名命中目标，固定 ID 已删或过期前缀零创建。取当前项代替、误拒合法默认或缺少冷样本均失败 |
| V97-06 | verification_pending | F97-03 / 97-C，W055 和 60-E 已有兼容读端、拟建修订样本，`.\gradlew.bat --offline :reader:testDebugUnitTest --tests "*ReaderProfileIdentityTest" --tests "*HttpTtsAudioCacheKeyTest"` | 同 ID 同名改合成参数不复用旧声，仅改播放倍率重建仍命中，默认 HTTP 历史键可读。删除旧件、无提示重制或以热命中代替 V97-05 均失败。缺修订来源保持待验 |

### 可核验源码摘录

#### F97-01 · dispatchChatInputHooks 的提交返回

`apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt:151-156`

```kotlin
            if (current.eventName == ChatInputEvents.SUBMIT_REQUESTED) {
                ChatInputHookResult(
                    action = ChatInputSubmitActions.ALLOW,
                    text = current.text,
                    noticeMessage = timeoutNoticeMessage
                )
```

返回携带当前文本，但动作是 ALLOW。97-A 要在外层另验实际受理的文本和次数。

#### F97-01 · dispatchSubmitRequested 的替换分支

`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/ChatInputHookRegistry.kt:116-121`

```kotlin
            when (result.action.trim().lowercase()) {
                ChatInputSubmitActions.BLOCK -> return result.copy(action = ChatInputSubmitActions.BLOCK)
                ChatInputSubmitActions.CONSUME -> return result.copy(action = ChatInputSubmitActions.CONSUME)
                ChatInputSubmitActions.REPLACE -> {
                    val replacement = result.text ?: current.text
                    current =
```

两个短路分支已有保护，只有替换动作进入更新。外层通过后仍须单验持久完成。

#### F97-02 · readFileFull 的文本成功条件

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt:830-835`

```kotlin
            if (FileUtils.isTextLike(file)) {
                val content = file.readText()
                return ToolResult(
                    toolName = tool.name,
                    success = true,
                    result =
```

文本探测后读取成功不证明可按原字节回写。条件编辑需要独立的原件与提交前检查。

#### F97-02 · 工作区引用的 FileContentData 投影

`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:940-942`

```kotlin
        val content = (result.result as? FileContentData)?.content.orEmpty()
        val boundedContent = boundWorkspaceMentionContent(content)
        return buildString {
```

载荷转换失败也会得到空串。验收必须把真实空内容与失败保留旧版分开。

#### F97-03 · sourceKeyForCue 的统一语音键

`libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:1676-1681`

```kotlin
        return when (routedVoice.engineType) {
            ReadAloudVoice.ENGINE_SYSTEM ->
                "system:${routedVoice.id}:${routedVoice.revision}:${routedVoice.engineId}:${routedVoice.speakerId}"

            ReadAloudVoice.ENGINE_KIYORI ->
                "kiyori:${routedVoice.engineId}:${routedVoice.displayName}"
```

系统项含修订，统一语音分支只拼引擎与显示名。改合成参数与只改播放速度需要成对验。

#### F97-03 · resolveProfile 的固定目标与当前项

`apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt:142-146`

```kotlin
            relayConfig.relayProfileId.isNotBlank() -> snapshot.profiles.firstOrNull {
                it.id == relayConfig.relayProfileId
            }
            else -> null
        } ?: snapshot.current
```

指定 ID 查空与无指定可同落当前项。用未命中样本验缺失固定目标时零引擎创建，热样本不能代签。
