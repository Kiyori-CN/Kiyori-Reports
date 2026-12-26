---
id: "48"
wave: 10
title: "全方案红线、状态所有权与兼容性红队总复核"
category: "全仓 45 份新报告 + 既有 2026-12-26 施工图总汇聚"
scope: ["work/full-audit-2026-12-26/reports/01..45", "10-重构与演进方案/2026-12-26_blueprint-*", "work/20261226-blueprint-*", "AGENTS.md", "CONTEXT.md", "docs/doc-src/", "apps/", "libraries/", "tools/", "ci/", ".github/workflows/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-c-docs-standard", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 3
verification_pending_items: 10
---

# 48 全方案红线、状态所有权与兼容性红队总复核

**结论。** 45 篇中，5 篇须修订工坊写入范围后再派单。其余限制见逐篇台账。没有证据说明这些建议已经破坏数据或改动上游。旧 A、D 的编号分工不能直接沿用为文件锁。主库迁移、崩溃恢复、外观发布和生成资产必须分别汇入原有责任链。交接给 50 时按第 6 章 R48-01 至 R48-10 签收，缺少依据就暂停涉及的步骤，其余独立检查可继续。

[量化与台账](#inventory) · [旧图复核](#legacy) · [发现](#findings) · [施工范围](#orders) · [强制条款](#rules) · [验收](#pending)

## 1. 审计目标、范围、前置基线与扫描方法

本篇只判定现有打磨提案可否按原文实施。逐项查谁可写、谁能发布、依赖的事实来自哪里、失败如何显现、哪些旧输入必须能继续读。没有新增产品功能、执行修复或授权发布。`completed` 限于静态复核。

- 产品根 `F:\Project\Kiyori`，报告根 `F:\Project\Kiyori-Reports`。正文未标明的路径以产品根为准。`work/full-audit-2026-12-26/`、`work/20261226-blueprint-*`、`10-重构与演进方案/` 和 `_catalog/` 下引用均从报告根解析。两个仓库的 `work/` 用途不同，交接草稿不授予清理产品恢复证据的权限。
- 先按产品 `AGENTS.md:9–13,24–26,38–39,48–59,70–83` 和 `CONTEXT.md:136–166` 核定总约束，再核对 `docs/doc-src/contracts/README.md:5–32` 指向的阅读、工坊、网络、AI、引擎和 Rust 等合同。报告库 `AGENTS.md:9–13` 约束旧件只读和独立交接。没有把旧报告附带的命令视作授权。
- 直接读取 01–45 全部文件，按二级标题分段，抽取第 4 章七列发现、逐条读取第 5 章施工项，并回查第 6–8 章边界、相邻诊断、验收前置和待验标记。按顺序比对 A–E 每份归档 `report.md`、`report.json` 与对应 `work` 原稿的 `blueprint.md`、`report.json`。同号核对标题、建议、位置与原文，证据摘录和位置字段存在差异，未按字节相同处理。旧图负责域内设计，本篇新增跨图交叉核算、上游授权边界与阻断判据。
- 静态 PowerShell 文本读取、内存分组与 `rg` 检索。未运行项目或报告脚本、构建、单测、Lint、联网、设备命令，未读取私有输入。仅核终端父仓引用。未对外部服务、密钥、用户数据或二进制作主动探测。缺失的忽略输入属于新机器环境前置项。其他篇内的路径存在性和效果没有逐一运行验证。
- **判定单位**为篇内最严的一项。合规指既有建议边界可用，仍需原验收。有条件指提案本身允许，但实施前须拿到指定证据。必须修订指原写集或执行方式按字面派发会越界，先替换该条才可排期。对未证实的现状不作违规推断。第 46 篇负责总去重，第 47 篇负责时序，第 49 篇负责验证全集，本篇仅给强制条件。

<a id="inventory"></a>

## 2. 现状量化画像与热点分布

### 2.1 分母、复算口径和保护面

在报告目录按两位编号 01–45 取唯一文件，按第 5 章标题行至第 6 章之前计物理行，含表头、空行与 39 的逐边清单。只统计首列形如 `Fxx-yy` 且第二列为 P0、P1 或 P2 的行，允许编号两侧反引号。待验按各篇 YAML 汇总。前九波的原始计数用于核对是否漏篇，不并入本篇发现。

| 编号 | 文件数 | 源文件字节 | 第 5 章行数 | P0 / P1 / P2 | 原待验 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 01–05 | 5 | 225006 | 130 | 0 / 23 / 21 | 47 |
| 06–10 | 5 | 185441 | 106 | 0 / 20 / 18 | 39 |
| 11–15 | 5 | 290605 | 111 | 0 / 19 / 19 | 42 |
| 16–20 | 5 | 230649 | 119 | 0 / 25 / 17 | 42 |
| 21–25 | 5 | 398972 | 122 | 0 / 25 / 13 | 39 |
| 26–30 | 5 | 181785 | 115 | 0 / 14 / 19 | 36 |
| 31–35 | 5 | 979772 | 109 | 0 / 28 / 19 | 48 |
| 36–40 | 5 | 340988 | 381 | 0 / 18 / 21 | 43 |
| 41–45 | 5 | 246736 | 126 | 1 / 29 / 26 | 52 |
| 合计 | 45 | 3079954 | 1319 | 1 / 201 / 173 | 388 |

产品 `settings.gradle.kts:26–40,43–60` 共 18 个模块映射。下表逐目录执行 `rg --files <目录>` 计可见文件，按精确符号或目录逐项核对。目录文件数不能推为可删除项、可达类数或二进制 ABI 数。

| 模块及保护目录 | 文件数 | 命中与真实定位 | 对交付的约束 |
| --- | ---: | --- | --- |
| `apps/android/src/compatibility/java` | 215 | `apps/android/build.gradle.kts:619–620` 同一目录接入 Java、Kotlin 两类源码 | 两条注册只计一次目录。拒绝按旧包名统一迁移 |
| `apps/android/src/compatibility/aidl` | 16 | `apps/android/build.gradle.kts:621` 与 `apps/android/src/compatibility/aidl/com/ai/assistance/operit/core/ffmpeg/runtime/IFFmpegRuntime.aidl:6–9` 的 3 个有序方法 | 不因主路径代码搜索为空判死 |
| `libraries/agent-runtime-contract/src/main/aidl` | 13 | `libraries/agent-runtime-contract/src/main/aidl/com/kiyori/engine/ipc/IAgentRuntime.aidl:9–20` 先握手再按能力访问，两组追加合同 | 同应用内 IPC 与独立 UID 的配套组件分验 |
| `libraries/nightmare/upstream` | 1010 | `libraries/nightmare/build.gradle.kts:9–13,25` 的 prepareNightmare 与固定 namespace | 只读来源，独立核对生成接线 |
| `libraries/webtoapp/upstream` | 1673 | 5 单 24 个互异 Kotlin 路径，其中 5 个在现有 69 项受审映射内 | 统计对比见 F48-01，命中旧补丁不授权新改动 |
| `apps/android/objectbox-models` | 2 | `apps/android/build.gradle.kts:38–42` 指向现行模型，目录另含 UID 备份 | 两件都保护，即使处理器只显式读取一件 |
| `apps/android/src/main/assets/packages` | 40 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1304–1318` 按资产扫描 | 仅根脚本资产层，目录包另走生成任务 |

### 2.2 逐篇独立复核台账

每行路径给出报告库中实际施工段，字母和原号沿原文。最后一列的两位编号指 R48 对应条款，例如 04 指 R48-04。主结论不等于已实测。

| 篇号 | 工单与审阅段落 | 结论 | 证据、保留项和必要修正 |
| --- | --- | --- | --- |
| 01 | A–G，`work/full-audit-2026-12-26/reports/01_gradle_build_kapt_dependency.md:132–167` | 有条件 | 01-F 只试 Room 同版 KSP，先由 21-B 固定 37 导出，再对照 DAO、身份和生成可见性。保留 ObjectBox KAPT 及 metadata；D 由 configure_build 物化。01、04、06 |
| 02 | 02-A–H，`work/full-audit-2026-12-26/reports/02_unit_test_parallelism_and_mapping.md:195–217` | 合规 | A 的选测仅提示，不能覆盖 CI 必跑项。D/G 按用例身份、跳过及资源清理证明两池等价，隔离基准据 `docs/TODO/android_focus/index.md:8` 用 42 套。09 |
| 03 | 03-A–H，`work/full-audit-2026-12-26/reports/03_multiprocess_cold_start_and_init.md:166–186` | 有条件 | D 的恢复早于首个持久读取，C/G 的 Provider 也进准入表。E 不得为首帧启动故障主进程；H 中目录随权威源生成。02、04、06、08 |
| 04 | 04-A–G，`work/full-audit-2026-12-26/reports/04_cross_process_fusion_and_chrome_sync.md:110–131` | 有条件 | C 仅 PlayerSession 认领全屏，D 的发送者只发确认代，E/F 只读，A 的重启交接不等于已恢复。与 03-E 共一份救援取值。02、03、04 |
| 05 | 05-A–I，`work/full-audit-2026-12-26/reports/05_multiprocess_ipc_storage_and_leases.md:134–161` | 有条件 | D 验存储全入口静默，E/F/G 区分断连、已停和死亡。A/C/I 限载须明确拒绝，B 已派发未确认不得重发。IFFmpegRuntime.submit 的布尔返回不能证明导出完成。02、03、05、06 |
| 06 | A–G，`work/full-audit-2026-12-26/reports/06_dsh_go_ui_coverage_gaps.md:106–119` | 合规 | A 保持救援 SQL 结果归属提交代际，C/D 的确认互斥，E 保存成功才返回 Widget ID，G 不放宽原防重入。与 D 的主题或控件改动同文件合并。02、03、10 |
| 07 | A–F，`work/full-audit-2026-12-26/reports/07_design_tokens_liquidglass_and_contrast.md:107–119` | 有条件 | C 并入 XA2 采样资格，D 保留原有效果路径，F 先判明窗口主题合同。减少透明、缺源、减弱动效不合并为一份可写设置。02、04、10 |
| 08 | A–I，`work/full-audit-2026-12-26/reports/08_edge_to_edge_insets_and_deprecated_apis.md:117–146` | 有条件 | C 同验主壳、题库与阅读 IME 消费，E/F 坐标按实际窗口，H 每次授权只认一次，G 独立壳只验。未证可达不删旧扩展。02、04、05 |
| 09 | A–G，`work/full-audit-2026-12-26/reports/09_predictive_back_and_back_arbitration.md:131–164` | 必须修订 | E 第 153 行的 6 个上游文件只作定位，按 F48-01 重定写集。D 先证 dispatcher 与活动窗口互斥；工坊不得套主壳预测性预览，保留 `docs/doc-src/contracts/webtoapp_packaging.md:32–33` 的回程。02、04 |
| 10 | A1–A8，`work/full-audit-2026-12-26/reports/10_adaptive_layout_foldable_font_and_rtl.md:110–124` | 合规 | A5 仅投影几何，A6 不用交换数据修 RTL，A7 不拿走 MediaStudioWorkspace 手势事务。B/V052 的同文件变动须复核，保留 BoundsPx。02、10 |
| 11 | R、A–I，`work/full-audit-2026-12-26/reports/11_accessibility_talkback_and_touch_targets.md:110–126` | 合规 | D/F 整行开关只有一次分发，E/G 保留调节范围与真实回调，R 按模块建键，I 不为测试扩大公开面。旧 D 的 24dp 例外不推广。02、04 |
| 12 | A–G，`work/full-audit-2026-12-26/reports/12_error_empty_loading_and_permission_ux.md:124–143` | 合规 | A/B 同一事件或路径成功才可复制或确认，D 只重读，E 区分合法空与远端失败，F 从设置返回不自动录音。03、02 |
| 13 | A–H，`work/full-audit-2026-12-26/reports/13_audio_focus_mediasession_haptics_and_motion.md:126–140` | 有条件 | C 由 PlayerSession 仲裁发声，D/E 保留各自服务请求与终止，H 试听不得另建常驻播放器，G 的系统观察按进程共享。02、04、05 |
| 14 | A–H，`work/full-audit-2026-12-26/reports/14_compose_recomposition_and_stability.md:591–616` | 合规 | D 只缓存可失效布局，E/F 不写播放头或题库事实，B/G 必须能区分重复身份，A 不把 UNKNOWN 当完成。02、03 |
| 15 | 15A–F，`work/full-audit-2026-12-26/reports/15_compose_lifecycle_flow_collection.md:104–136` | 合规 | 15A 改工坊手写导航的两处展示观察。B–E 不用订阅数裁撤执行、授权或下载，隐藏页不能确认提示事件。02、04 |
| 16 | 16-A–F，`work/full-audit-2026-12-26/reports/16_structured_concurrency_and_cancellation.md:124–144` | 有条件 | D 未确认受理时不创建第二轮，E 通过 adapt_source 接线并复用 05-G 的代际，取消重抛，停止无回执禁止重启。02、03、04 |
| 17 | A–K，`work/full-audit-2026-12-26/reports/17_main_thread_io_runblocking_and_anr.md:230–259` | 有条件 | D 打印不复制引擎或提前释放 JNI，E 同步决策不得默认放行，H 保留写屏障，K 只向适配器持有人交接口。02、03、04、05 |
| 18 | 18A–I，`work/full-audit-2026-12-26/reports/18_memory_leaks_bitmaps_and_trim_memory.md:228–247` | 有条件 | D/E/F 拒绝越界输入，不隐式缩放脚本坐标或有损导出。H 只修剪已有缓存，I 先证委托缺口，禁止唤醒另一进程。03、04、07 |
| 19 | 19-A–J，`work/full-audit-2026-12-26/reports/19_process_death_and_state_restoration.md:140–162` | 有条件 | A 禁秘密入 Bundle，D 只还原有效路由，E–H 私有检查点须先核实各域留存许可，未获准只保留内存。I 复用 FileManagerSessionStore，J 不存全文检索词。02、03、06 |
| 20 | A–G，`work/full-audit-2026-12-26/reports/20_battery_wakelock_fgs_and_broadcast_compliance.md:192–216` | 必须修订 | F 第 206 行的 7 个上游点先撤默认写权。原前台服务类型、实际任务与超时逐一验，禁止新增拉活。D 与 E 图 B01 由一人管理服务提升。02、04、10 |
| 21 | A–H，`work/full-audit-2026-12-26/reports/21_room_schema_indices_and_migrations.md:164–186` | 必须修订 | E 第 178 行的 3 个上游点须另定受审落点。保留 DAO 原子删除目标。B 只生成可信 37 基线，C 禁破坏性删库，H 只在副本试索引。04、06 |
| 22 | A–F，`work/full-audit-2026-12-26/reports/22_objectbox_and_questionbank_sqlite_audit.md:97–119` | 有条件 | B/C 记忆按 profile 隔离，不改 UID。D/E 的两库和矩阵先审查事务记录、暂停恢复与旧读端，F 不得以单项分数掩盖身份差异。02、06 |
| 23 | 23-A–H，`work/full-audit-2026-12-26/reports/23_backup_restore_recovery_and_cred_isolation.md:119–145` | 有条件 | 系统备份排除与 Raw 清单分别验证，B 保留旧密文和退出空态，C–F 先能读取再切写，恢复不跳过任何未静默库。03、06、07 |
| 24 | 24-A–G，`work/full-audit-2026-12-26/reports/24_disk_cache_temp_files_and_storage_quota.md:1134–1154` | 有条件 | A/B/D 仅清理能证明身份且无消费者的再生件，E 等 05-F 停止证据，G 钉住待解崩溃记录。共享回收站和开发机 work 不在自动清理范围。02、06、07 |
| 25 | T25-A–I，`work/full-audit-2026-12-26/reports/25_okhttp_pooling_and_proxy_consistency.md:205–232` | 必须修订 | A 第 213 行的 5 个上游点改为待审定位。B/F 交接前取消须关闭响应，C–H 只在同路由和身份边界复用，解析失败不选直连。03、04 |
| 26 | 26-A–E，`work/full-audit-2026-12-26/reports/26_apk_size_assets_native_and_ondemand_audit.md:130–158` | 必须修订 | D 第 144–146 行的 3 个上游点撤默认写权，锁文件去重仅做隔离副本实验。C/E 逐图证明等价，38 保护对象原位保留至另审。04、07 |
| 27 | A–H，`work/full-audit-2026-12-26/reports/27_r8_proguard_keep_rules_and_dead_deps.md:145–171` | 有条件 | A 先锁 JNI 回调与反射闭包，E 从 configure_build 生成，F 只按簇试验，H 不用全局 exclude。Nightly 对照不能推断 Release。04、05、07 |
| 28 | 28-A–E，`work/full-audit-2026-12-26/reports/28_ai_chat_execution_streaming_and_engines_audit.md:123–143` | 有条件 | B/C/D 准入、Room 写入及发布权一起验，禁止以时间戳猜测新目标。E 只读原绑定，跨引擎无自动换路。`docs/doc-src/contracts/ai_execution.md:371–384` 已界定单一失败传播。02、03、06 |
| 29 | 29A–E，`work/full-audit-2026-12-26/reports/29_subagent_workspace_plan_and_audit_trail.md:100–118` | 有条件 | A 保留 PAUSED，B 校验绑定，C 先授权再派发且失败不补造事件，D 不重写完整审计，E 保存与派发未知分开。02、03、06 |
| 30 | 30-A–D，`work/full-audit-2026-12-26/reports/30_browser_webview_downloader_and_adblock_audit.md:99–117` | 有条件 | A/B 仅原会话持有主线程 WebView，C 按绑定释放，D 与 24-D 共用 BrowserDownloadManager 的发布终态，取消不等于可删除。02、03、07 |
| 31 | 31-A–G，`work/full-audit-2026-12-26/reports/31_media_player_music_editor_and_studio_audit.md:135–156` | 有条件 | A/D 合验候选变换、探测及导出，C 不在 04、13 外再申焦点，E 保留素材墓碑与修订冲突，G 按原 Alpha 和尺寸拒绝不合格输入。02、03、06 |
| 32 | A–J，`work/full-audit-2026-12-26/reports/32_files_docs_qbank_weather_stt_perfmon_audit.md:114–142` | 有条件 | B 回收未知状态保留物件，D 排空旧引擎再交接，E 保持题库测试保密，G/H 只用本次已确认配置，I 封口失败不能显示已保存，J 仅等价断行。02、03、06 |
| 33 | T33-A–F，`work/full-audit-2026-12-26/reports/33_accounts_entitlements_screen_control_anime_audit.md:92–116` | 有条件 | A/C 保持账号代际与有效本地票据，B/D 先核 controlEpoch 再发布和释放，E 旧规则另审兼容，F 无主动补发。02、03、06 |
| 34 | T34-01–09，`work/full-audit-2026-12-26/reports/34_null_safety_exceptions_and_date_locale_audit.md:5101–5118` | 有条件 | 01 保留旧日历形状与当地语义，02/03/07/08 仅耗时用单调钟，04–06 不补造缺失内容。09 只改受控适配源，原稿已设越权停单。03、04、06 |
| 35 | 01–08，`work/full-audit-2026-12-26/reports/35_security_components_crypto_and_log_redaction.md:125–139` | 有条件 | 01 不为旧源降级验证，02/03 脱敏在先，04/05 保留合法历史通知与分享，06–08 先查真实合并产物、用途和授权，不能据单一清单删除组件。03、05、09 |
| 36 | 36-A–H，`work/full-audit-2026-12-26/reports/36_i18n_hardcoded_strings_and_locale_parity.md:622–642` | 有条件 | A/G 不变更同意版本，C 使用 Nightmare 自有资源，E 按准入前原 tag 投影且不新设语言流，H 不以复制默认文案充译文。02、04、08 |
| 37 | G/T 和 B–K 各职责，`work/full-audit-2026-12-26/reports/37_lint_baseline_702_triage_and_burn_down.md:137–184` | 有条件 | G 独占基线及期望摘要，D 改 DSL 生成源，T 保留上游资源边界，C 不改稳定身份。仅在同环境差集复核后缩减，禁止移入新抑制。04、05、09 |
| 38 | 38-A–E，`work/full-audit-2026-12-26/reports/38_dead_code_dead_pages_and_junk_files_triage.md:142–160` | 合规 | 复算范围明示排除了 B 的 178 项，本篇零稳删不能替 B 背书。A 交 02 接线，C/D/E 不能把来源审计、协议夹具或授权说明视为无用。07、10 |
| 39 | A5r、A7–9、M01–30，`work/full-audit-2026-12-26/reports/39_architecture_boundaries_and_monolith_splitting.md:89–359` | 有条件 | M03/08/10 保留上游提案，M16/25 只读。其余按职责表区分自有、阅读、来源设计。B609/612 是导入候选，不批删符号、不重刷锁换通过。02、04、05、10 |
| 40 | PR40-A–H，`work/full-audit-2026-12-26/reports/40_rust_crates_safety_clippy_and_ffi_audit.md:153–174` | 有条件 | E/F 原异常优先，JNI 占位不能作成功，H 不改变完整回执和序号，B 与 45-D30 合一，A 的 workflow 接线归 44-A。01、05、09 |
| 41 | A–K，`work/full-audit-2026-12-26/reports/41_cpp_native_libs_jni_and_16kb_audit.md:117–148` | 有条件 | A 不把 JNI_ABORT 当作所有缓冲的撤销，D–J 延至真终止释放，B/C 区分 ELF 与包内对齐，K 等真实变体及设备。保留离线和动态导出。05、07 |
| 42 | 甲–辛，`work/full-audit-2026-12-26/reports/42_extensions_js_ts_ecosystem_audit.md:187–208` | 有条件 | 甲乙先隔离测试与生产，丙至辛仅编源再生。保留手写 JS 例外、原 Hook 确定类型和发送授权，未知结果不得复发。03、04、09 |
| 43 | 43-A–I，`work/full-audit-2026-12-26/reports/43_webchat_and_companion_runtimes_audit.md:112–133` | 有条件 | A/C/H 展示和同步不改原消息，D 不重传未知，B/E/F 等进程退出，G 验身份，I 只用获准本地输入，不能发布配套程序或替改 gitlink。02、03、05、09 |
| 44 | 44-A–I，`work/full-audit-2026-12-26/reports/44_ci_governance_and_contract_guard_blueprint.md:149–178` | 有条件 | A/B 冷检出顺序先修，E 全新暂存，G 的上传须受原事件和制品名单限制，I 仅内存夹具。原 F44-01 的 P0 不在本篇重计。07、09 |
| 45 | PR45-A–F、PR40-B，`work/full-audit-2026-12-26/reports/45_markdown_docs_drift_and_todo_governance.md:329–348` | 合规 | 事实按 D 号归权威文档，D30 只交 40，历史命令与当前验收分开。不得据自动扫描改 README、履历、许可或待验状态。08、10 |

**本轮判定合计**为合规 9 篇、有条件 31 篇、必须修订 5 篇。合规仍须执行原篇约束和实际验收，修订的范围仅限已点名的工单。45 篇无明确提案要求递增产品版本、升级 ObjectBox、删除 UID、重新引入跨平台产品栈或将离线核心强改为联网。未看到这类提案不能代替最终差异检查。

<a id="legacy"></a>

### 2.3 旧施工图 A–E 逐组复判

五批 ID 取自报告库 `_catalog/20261226-blueprint-a-subprocesses-fusion.json:3` 至各自同名清单的第 3 行。以下各列引用原件时以报告库为根。归档和原稿目录各读一份 JSON，双方有序编号、标题与 recommendation 字段相符，合计 27 个不同的批内条目。表列结论只影响后续派单，不回写旧件、旧优先级或独立审查记录。

| 图与证据 | 逐项复核 | 判定和强制衔接 |
| --- | --- | --- |
| A，`10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md:50–615`，`10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.json:50–2218` | RA1 首读必须遍历全部入口，RA2 采样不写宿主配置，RA3 先证独立路由。NA1 诊断只交接一次，NA2 语言归模块，NA3 仅呈现。WA1 入口校验，WA2 单次数据库投影，WA3 停止收据，WA4/5 宿主插槽和签名流程。XA1 整帧版本，XA2 共享监听 | 有条件。`work/20261226-blueprint-a-subprocesses/blueprint.md:81–85,212–216,345–347,568–598,658–680` 中私有准备页限替代原启动过程，不加产品入口。NA1 的 U 行号只能经 P 的唯一锚点变换处理，禁止直接换原 VM。与 03–05、07、13、16、36 合并。02、04、10 |
| B，`10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:2857–3010`，`10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.json:155–562` | P0-LOG/P0-JS 固定事件与类型，不复制原文，保留业务失败与取消。B-ARCH 只收接口，B-LOCK 按边核，B-DEAD 重新判 49 项 | 必须修订旧“稳删”执行口径。`work/20261226-blueprint-b-arch-deadcode/blueprint.md:130,295,317,2561–2566` 原文已限定声明和路径，仍不得继承历史许可。并 35、38、39、42。03、05、07、10 |
| C，`10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.md:42–104`，`10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.json:53,146` | C-DRIFT 的 C1 按模块映射、Room 当前版本和现存脚本更新，C-INDEX 的 C2 保历史，C3 导航与 C4 守卫按现行文档再核 | 有条件。`work/20261226-blueprint-c-docs/blueprint.md:24–26,33–37,39–50` 写明历史保护，重复编号优先在活跃索引释义。Room 33/34 属演进节点，禁止全局替成 37。由 45 负责事实、44 接线。08、09 |
| D，`10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md:32–36,38–189`，`10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.json:47,145,243,341` | D1-CORE 约束前景与交互，D2-OVERLAY 不改播放器及救援所有权，D3-MAIN-FLOWS 保留输入、选择及来源，D4-SUBMODULES 缩减交叉写域 | 必须修订“零冲突”。`work/20261226-blueprint-d-ui-gaps/blueprint.md:5,12,78–87` 的编号排除未覆盖 A 正文，见 F48-02。W02-02、W03-01 中的三条 upstream 路径是证据，均无默认写权。与 06–13、36 合并。02、04、10 |
| E，`10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:39–136`，`10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.json:51,133,219` | E1-PERF 的 B01 与 20-D 同单，B05 与 A/NA2 同单，列表只投影。E2-APK-R8 的 C01 重新测量，C02 仅派生副本，C03 分开验资产工具，C04 只在受控 Nightly 对照，C05 保留路径。E3-ROB-SEC 只改已证实的分支 | 有条件。`work/20261226-blueprint-e-perf-apk/blueprint.md:15,20–21,28–32` 的 C01 不得冒充净收益。`docs/TODO/android_focus/index.md:13` 后一 Debug 样本记录空隙为零，未证模板内每个独立工具都已满足要求。并 14、17、20、26、27、34、35、41。03、05、07、09 |

## 3. 制度性与根因诊断

1. **来源、转换、发布三类权限混用。** 上游行号能说明改动目的，不能自动取得对来源、原始摘要、生成物的写权限。受审补丁的实际存在反证了“一切差异都违规”，但校验脚本只验指定来源、理由、哈希与文件集合，不能替维护者批准新用途。相同问题也出现在声明与自动生成 JS、Gradle、DSL 的关系上。
2. **文件划分缺少同一事实的全链条约束。** 外观发送、恢复准入、服务停止与结果回写会跨文件。即使 Git 可无冲突合并，进程存活也不能证明数据已静默，匹配 revision 不能证明一份完整的可用外观，回调返回不能证明副作用未发生。必须记录“谁准入、谁提交、谁清理、缺证时谁拒绝”。
3. **历史基线的用途容易错置。** 旧报告编号、源码行数、设备记录、正式协议与当前候选的验证身份不同。模型 schema、市场兼容号、产品版本不能互相替换。先迁处理器再取对照会失去独立基线，先重刷锁再审查会失去差异。
4. **选测与授权混用。** 受信策略定义必须运行的检查和制品边界。候选可以提供输入和结果，不能自行免测或取得上传、凭据、签名、修改 issue 的权限。脚本中已有的删除范围也不能据此扩展为整机清理许可。

<a id="findings"></a>

## 4. 发现清单（Findings）

以下仅计跨方案治理发现。P1 表示相关步骤在派发或切换前应阻断，P2 表示须在归档、验收或处理候选时纠偏。没有新增紧急生产结论。原 F44-01 属 44 的既有 P0，存量风险不翻录。

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F48-01 | P1 | `libraries/webtoapp/README.md:10–14`、`tools/webtoapp/integration.py:77–106` | 5 单把 24 个固定来源路径列入写集，直接派发将超出日常适配边界 | 来源与补丁审批混用 | 中 | 需兼容设计 |
| F48-02 | P1 | 报告库 `work/20261226-blueprint-a-subprocesses/blueprint.md:146–149,534–541`、`work/20261226-blueprint-d-ui-gaps/blueprint.md:5,78–87` | A 与 D 实有 9 个相同施工项，按旧分界分派可能重复处理同一回调、样式或上游适配 | 只按标题划分责任 | 中 | 需兼容设计 |
| F48-03 | P1 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:319,786–795`、`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:213,251,497` | 首读、排他及救援外观拆给不同工单，单独验收可能在恢复决议前打开被替换存储 | 进程级准入未贯穿交付 | 高 | 需兼容设计 |
| F48-04 | P1 | `apps/android/build.gradle.kts:38–42,1618–1622`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91,1402` | 01-F 与 21-B 同时切换会混淆生成差异与迁移差异，缺独立对照 | 兼容验收次序缺口 | 高 | 需兼容设计 |
| F48-05 | P2 | 报告库 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:2563–2566,2632`、`apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt:412,436–437` | 49 个旧候选混合声明、跟踪文件与机器空叶，38 的增量盘点没有重审它们 | 历史许可外推 | 低 | 需兼容设计 |
| F48-06 | P2 | `apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:296–335`、`apps/android/build.gradle.kts:563–564,588–590` | 26-E 的两张试验图也在 38 的保留目录，格式替换与删件、Nightly 与 Release 不能共用通过结论 | 实验与交付分母不一致 | 中 | 需兼容设计 |
| F48-07 | P2 | `.github/workflows/pr-check.yml:12–13,31–36`、`.github/workflows/android-build.yml:90–91,365–376` | 44-G 与 42、43 组合时，产物验证通过容易被误解为各事件均可上传 | 证据类型与分发授权未分列 | 中 | 需兼容设计 |

### 4.1 F48-01、02 的直接修正

**F48-01。** 对 09、20、21、25、26 各自第 5 章逐行取完整 `libraries/webtoapp/upstream/*.kt` 路径，剥掉模块的 `upstream/` 前缀后按相对名与 `libraries/webtoapp/source-patches.json:2–14` 的 files 键求交。这里只取实际列入写域的文件，递归路径匹配，不把 T34-09 的只读位置、39 的行号索引和旧 D 的 3 个位置混算。

| 原单与行号 | 路径数 | 已有登记 | 修订后的落点和验收重点 |
| --- | ---: | ---: | --- |
| 09-E，第 153–157 行 | 6 | 0 | 窗口回执与计时经受控适配；Gecko 不能证明请求归属时保持协议原状并阻断分支 |
| 20-F，第 206–209 行 | 7 | 4 | 原有 4 个服务补丁仍须复查本次理由，前台类型及回合终止不能因绑定误判 |
| 21-E，第 178 行 | 3 | 0 | DAO、Repository、VM 三处作为一条事务链审核，无法安排合法适配或正式补丁就不切换 |
| T25-A，第 213 行 | 5 | 0 | 7 个响应关闭点分属 5 个文件，所有权交接与提前返回分支须同测 |
| 26-D，第 142–153 行 | 3 | 1 | 现有 SampleProjectExtractor 登记不覆盖另两处，先验原样取回和失败显式化，去重另测 |
| 合计 | 24 | 5 | 其余 19 项尚无对应路径登记，已有 5 项也未证明本次新差异获准 |

`docs/doc-src/contracts/webtoapp_packaging.md:6–9` 描述已审阅安全修复，`libraries/webtoapp/source-patches.json:5–14` 另有参数及 API 兼容先例。`tools/webtoapp/integration.py:79–100` 核 revision、原始摘要、理由及实际文件集合。**不能将校验通过当作新授权，也不能由“安全修复”四字推断历史兼容补丁均非法。** 替代原“独占上游文件”句为“所列原文件仅定位。适配维护者先在既有允许范围内采用 `adapt_source` 与 `replace_once` 唯一锚点变换。超出适配职责则停止该分支，待维护者确认正式受审补丁范围，按路径审原始与结果摘要、固定 revision、理由和见证用例后另立单。宿主与独立壳分别验证，差异及登记成对撤回”。不手改原锁，不靠修改校验器放行。五单原文本已有审核或锁保护，所纠正的是直接派发权。

**F48-02。** 对 A 原稿全篇取独立的“一字母、两位数、连字符、两位数”旧 UI 编号并去重得 25 个。D 第 5 行已排除的 15 个包含在这 25 个内，再与 D 四表首列 77 个编号求交得 10 个。`work/20261226-blueprint-a-subprocesses/blueprint.md:734` 中 G01-01 只是合并前预检，D 第 12 行仍归 D。其余 9 项逐条处理如下。

- R02-02、R02-04、R02-05、R02-06 归 A/RA3。D 第 78、80–82 行补充窄屏与读屏。`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:787` 的 ReaderDesignOwner 分支说明要先区分宿主与独立入口，不能为达标接通隐藏入口。
- W01-03 归 A/WA4。`libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1972,2059` 的 ProjectActionsDrawerContent 和 QuickActionButton 共同处理动作，D 第 83 行只补换行验收。
- W02-01、W02-02、W03-01 与 W05-01 按 A 工坊构建、签名、向导与 AI 宿主交接的同一集成单处理，D 第 84–87 行只补验收。A 第 487–493 行指向适配点，D 多列的配套位置不自动取得写权。`work/full-audit-2026-12-26/reports/06_dsh_go_ui_coverage_gaps.md:29` 中 15 + 77 属归档分界统计，不能外推为 92 张互斥工单。

### 4.2 F48-03、04 的阻断依据

**F48-03。** `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:141–153,319,433,786–795` 有 attachBaseContext、onCreate 和工坊、生图分流，主路径还显式调用 runStartupRecoveryIfNeeded 与 initUserPreferencesManager。`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:109,191,213,251,425,497` 已有进程内写许可、排他和持久日记，`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:427,514` 有 restoreFromBackupUri 与 persistJournal。不能从同进程锁推出其他进程已排空。`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:302,313–334,385–386` 的 latestSnapshot 有初值，状态文件读取 revision 和指纹，applyTo 直接放入 Bundle。单有 revision 或非空对象不能证明冷救援实例读到了有效的完整配置。

03-D/E、04-D/F、05-D、23-C–G 已分别要求只读或先恢复，问题发生在拆单后。**合并条件**为最早访问前确认进程身份和恢复决定，普通子进程只读已确认投影，恢复进程独立可用，未能证明静默的入口拒绝原地替换。故障态不得为取色回唤主进程或写入默认偏好。以恢复决议、偏好提交代、发布代分别取证。后两者不替代数据排他。

**F48-04。** `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91,746,1093,1402,1434–1440` 用 CURRENT_SCHEMA_VERSION 37，含 MIGRATION_30_31 和 MIGRATION_36_37，当前 exportSchema 为 false。`apps/android/build.gradle.kts:1618,1622` 两种处理器同为 KAPT，`gradle/libs.versions.toml:86,297–298` 将 ObjectBox 固定为 5.4.2。01 第 158 行明确保留 ObjectBox；21 第 176 行明确沿 KAPT 导出，单独看均未提升级。**合并条件**为仅增加导出接线拿到未改迁移逻辑的 KAPT 对照，核对新建、旧版逐边升级与同版重开，再独立验迁移修复。单独候选仅换 Room 处理器，以完全相同 schema、样本及工具链比较。不得将差异反写基线，不得凭新建库成功批准历史升级，缺可信历史样本保留待验。

### 4.3 F48-05 至 07 的限用依据

- **F48-05。** 按 B 原稿首列 S001–004、V001–174 中的 CONFIRMED_SAFE_DELETE 分组，D1 的 23 个声明名均能在原文件命中，D2 的占位及两张图共 3 个文件存在，D3 的 V150–172 共 23 个目录当前均未见。命中只是定位；新克隆无空叶不证明已完成清理。`apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt:204,412,436–437` 使用 BoundsPx，LeftPx 只是取 first。B/V052 明确保留 BoundsPx，10-A5 同文件提取观测时需重查消费者。`work/full-audit-2026-12-26/reports/38_dead_code_dead_pages_and_junk_files_triage.md:33–34` 已排除旧集。冻结旧 129 项，49 项重新分类，无删除工单。
- **F48-06。** `work/full-audit-2026-12-26/reports/26_apk_size_assets_native_and_ondemand_audit.md:85,126,157,172` 与 `work/full-audit-2026-12-26/reports/38_dead_code_dead_pages_and_junk_files_triage.md:61,88,140` 对照，`apps/android/src/main/assets/emoji/crying/crying_6.png` 和 `apps/android/src/main/assets/emoji/confused/confused_5.png` 只能在隔离候选中试验。copyBuiltinEmojisFromAssets 枚举目录并按后缀复制，同 stem 双格式可能增加默认条目。38 的保留分类阻止清理，不禁止经过单独批准的无损对照。没有老副本、分类、备份恢复、授权及明显净收益证据就不替换。Nightly 的 nightlyOptimization 和 Release 的两个 false 分开核算。
- **F48-07。** `.github/workflows/pr-check.yml:35–36,60–63,126–127` 和 `.github/workflows/android-build.yml:111–112,122–123,131–137` 显示两处先查 readiness 后准备终端。`ci/script/check_formal_readiness.py:266–275` 已核验 TerminalManager 的标记，缺项有错误分支。这里复核的是顺序，远端实际状态未知。Build 第 364–376 行区分始终收报告与成功才收制品。44-G 的“先审计再上传”须限定为原事件本已允许的对象，PR 的证据输出止于获准范围。`ci/script/prepare_android_dependencies.py:93–109` 有链接检查，reset_output_root 仍可清既有输出根，故复用准备逻辑前必须证明是新建隔离目录。无证据表明当前机器发生误删或实际上传。

<a id="orders"></a>

## 5. 分阶段打磨与重构方案

以下为 50 可吸收的**唯一文件归属建议**。现有工单已有该文件时沿用原单号，将检查项合入，不建立第二写者。本篇无源码变更。列出的检查范围与原篇其余生产改动分开处理，未列出的上游和测试对象无隐含写权。拟增文件均待开发，PR 编号仅供排期。

| 阶段及PR | 独占写入文件 | 合并内容、放行和回滚 |
| --- | --- | --- |
| Phase 1 低风险快赢，48-A，归 44-A/B/G | `.github/workflows/pr-check.yml`、`.github/workflows/android-build.yml`、`ci/script/check_formal_readiness.py`、`ci/test/test_formal_readiness.py`、拟增 `ci/script/check_gate_results.py` | F48-07。先核受信 URL、路径、候选 gitlink 与精确对象，再完整 readiness。定义 `canDistribute(event, artifact, trustedPolicy, verdict)` 受原策略约束，判定失败禁止交付。撤新接线时保持原限制并显式报缺验，不能把必跑项改可选 |
| Phase 1，48-B，归 38-E/39 | 拟增 `ci/test/test_audit_retention_contract.py` | F48-05、06。以合成路径分别覆盖 V052 的近名、旧 D3 不存在、UID 备份、表情新增与同名替代。复用 38-E 的分类结果，预期未知项转人工。误判只撤测试新增分支，不动任何业务文件 |
| Phase 2 核心治本，48-C，归工坊适配维护者 | `tools/webtoapp/integration.py`、`tools/webtoapp/test_integration.py` | F48-01、02。按 09-E、20-F、21-E、T25-A、26-D 的领域顺序逐个审核；同一适配器也接 A 和 05-G、16-E、17-K、T34-09。`adapt_source(relative, text)` 仅接受许可范围，锚点次数不为一即拒绝。逐条跑宿主与壳。撤对应变换与测试，保留原 SHA。正式补丁例外须另案取权，本单不持有 upstream 或其锁 |
| Phase 2，48-D，归 05-D/23 | `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt`、拟增 `apps/android/src/main/java/com/kiyori/data/backup/ProcessMaintenanceLease.kt` | F48-03。提供内部确认接口 `admitStorage(process, operation, epoch)`，返回允许、忙或必须恢复。先交付兼容读端和准入测试，48-E 全入口覆盖前停用新替换。回滚先停止接单、排空写者、处理未决日记，保留兼容读端 |
| Phase 2，48-E，归 03-D/04-D | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt`、`apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt` | F48-03。接 48-D，整合 05-D 的 Application 镜像接线、17-C 和 18H 的入口。唯一偏好实例提供只读确认结果，发布前复核代际。03-E/04-F 消费者独立验收。先撤消费者再撤发布优化，保留恢复拒绝 |
| Phase 2，48-F，归 21-A/B 与 01-F | `apps/android/build.gradle.kts`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt`、拟增 `apps/android/src/androidTest/java/com/kiyori/data/db/AppRoomChainTest.kt`、拟生成 `apps/android/schemas/com.ai.assistance.operit.data.db.AppDatabase/37.json` | F48-04。一个 Gradle 维护人按导出、迁移修复、隔离处理器对照分提交，所有其他 Gradle 接线按文件排队。差异不明先撤处理器实验。已升级副本只用经验证的同代备份恢复，禁止直接降级开库 |
| Phase 3 长尾清债，48-G，归 A/RA3、WA4 | `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt`、`libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt`、`apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt` | F48-02。仅处理 R02-06、W01-03 的可达分支，D 补宽度、语义与单次点击断言，其余七项按 4.1 归并。逐入口撤布局，保留旧回调和来源，不改用户配置 |
| Phase 3，48-H，归 42-甲/乙 | `tools/example_packages/sync_example_packages.py`、`ci/test/test_toolpkg_sync.py` | F48-07。用测试专属目的根做 normal/test 双计划，先比提交快照再同步，主树和正式包无测试输出。失败撤新增缓存命中路径并拒绝发布，不从主资产目录补测试结果 |

阶段间仅 48-D → 48-E 必须先提供接口，再联调启用。48-A 的受信准备是依赖终端的完整 CI 放行前提。48-B 先于任何资产替换裁决，48-C 前不得签发工坊直接写锁。48-F 内各提交保留独立对照。48-H 的产物由 48-A 消费，不能倒置为“已上传即已验”。所有涉及共享文件的外部依赖在当前持有人处串行合并，生产行为切换仍须原单完整验收。

<a id="rules"></a>

## 6. 兼容性、风险与红线核对表

本表为 50 的引用条款。每张工单登记适用编号、唯一写者、前置证据、负例、撤回点和核验状态。遇明确禁止项立即停对应改动；缺少现场证据保留待验，不推定已通过。这里的回滚指撤回候选改动，不给线上增加回退逻辑。

| 条款 | 白名单与源码反证 | 强制处置及回滚界限 |
| --- | --- | --- |
| R48-01 版本身份与原生路线 | `apps/android/build.gradle.kts:459,498–507,580`、`apps/codex-runtime/build.gradle.kts:44–48`、`apps/antigravity-runtime/build.gradle.kts:64–68`、`tools/shower/app/build.gradle.kts:12–17`、`libraries/webtoapp/shell/build.gradle.kts:40–50` | 自有 APK 固定 versionName 0.1.0、versionCode 1，自有库 0.1.0。保持宿主 com.kiyori、既有变体后缀及辅助身份，构建用提交和摘要区分。独立壳仍 com.webtoapp。原生 Kotlin/Compose 与既有 Rust/JNI 分工不变，不重启 Flutter 路线或强迁业务。发现误改先撤版本和打包改动，第三方及 schema 单独审核 |
| R48-02 单 owner 与代际 | `CONTEXT.md:136–140,143,146–149`，`apps/android/src/main/java/com/kiyori/feature/files/FileManagerSessionStore.kt:7–23` 的 acquire/release，`apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt:3191,3242–3260` 的 Surface 租约及全屏确认 | 一个事实只许一个权威写者。Shell 持导航和来源，当前前台层先关弹层再退子栈，后台页不抢 Back，通知权限只走集中授权。文件窗口共享主进程会话，最后一租释放。UI、适配器及 AI 委托能力，不直驱 Activity、VM 或复制设置。旧代只退自己的资源。双发布时停新入口，先撤消费者 |
| R48-03 零静默兜底与提交 | `CONTEXT.md:141–144`、`docs/doc-src/contracts/ai_execution.md:231,434–440`、`docs/doc-src/contracts/network_proxy.md:7,14,24`、`apps/android/src/main/java/com/kiyori/data/repository/ProviderExecutionRepository.kt:28` | 未知不能当未发，禁重 POST、换源、换模型、换端点、隐式直连、伪造成功或工具结果。已知 Responses ID 只续同一 response，合法既有显式直连规则不误杀。取消清理后传播，错误先脱敏。条件不明冻结副作用、保留可核对记录，不引入备用发送者 |
| R48-04 隔离与来源 | `docs/doc-src/contracts/legado_md3_reading.md:14–21`、`docs/doc-src/architecture/nightmare_mobile.md:11–29`、`libraries/nightmare/src/main/AndroidManifest.xml:15–22`、`libraries/webtoapp/build.gradle.kts:11–18`、`tools/webtoapp/configure_build.py:185` | reader 不反依赖 app；nightmare 保留 com.abrah.nightmare、原 MainActivity、HarnessViewModel、执行器、存储和 Foxlet。工坊的独立壳不依赖宿主。09-E、20-F、21-E、T25-A、26-D 执行 4.1 的替代条款，原路径只读。生成目录不得手编，修源后按正式链再生需跟踪的产物，同批回退。terminal 仅父仓 gitlink，子模块另审 |
| R48-05 兼容标识 | `CONTEXT.md:151–166`、`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:326–338`、`apps/android/src/main/java/com/kiyori/platform/search/KiyoriNativeSearch.kt:13,49–51`、`crates/kiyori_search_jni/src/lib.rs:108` | 保护 com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/` Java/Kotlin 与 AIDL，JNI 类名、方法、描述符、回调、native 协议、Parcelable 顺序、历史兼容路由、ToolPkg/MCP、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`。市场值 `1.12.2+2` 不跟产品号。禁止扩注册旧版 Android 入口。差异无兼容证据则撤整组桥与宿主，不混装 |
| R48-06 数据、UID、恢复 | `apps/android/objectbox-models/default.json:2–3`、`apps/android/objectbox-models/default.json.bak:2–3`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:19–31,48–54` | ObjectBox 版本、模型 ID 与 UID 备份原样保护，保留旧数据库、偏好、格式、路径及恢复日记。题库 catalog 与 study_state 分责，按同次操作配对恢复；保留暂停、FTS5/FTS4、草稿与保密。写前确认静默、同卷暂存与兼容读端，拒绝半代、无主库和猜测重放。回滚先排空，再用已验证匹配副本，不清库降级 |
| R48-07 离线、存储与输入 | `AGENTS.md:48–53`、`apps/android/build.gradle.kts:433,450–453,1228–1229`、`CONTEXT.md:157–158,165–166` | Office、Ubuntu、FFmpeg、ONNX、Mihomo 等能力及许可完整离线保留，不强制下载。禁止删除 `apps/android/libs/office-runtime-arm64`、本机 AAR、`local.properties`、`.venv`、依赖、来源锁、模型、终端、`work/` 恢复证据。共享回收手动清理，不扫旧 Operit 目录。只允许持有人处理无租约、可再生且绝对路径受控的产物。遇链接、旧件不明或失败停删保留原件 |
| R48-08 资料与 README | `AGENTS.md:65–68,72–83`、`CONTEXT.md:167` | 默认冻结根 `README.md` 与 `README.en.md`。确需另案先在对应专项写本轮目标读者、变更理由、权威来源、排版验证、双语核对，事后回填宽窄预览、两语能力和限制、链接及结构结果。保留 `docs/TODO/history/`、许可证、协议夹具、署名与待验原义。目录由正式源再生，错误只撤当次增量，不覆盖冻结旧报告 |
| R48-09 CI 授权隔离 | `AGENTS.md:38–39,86–103`、`ci/script/check_formal_readiness.py:98–106,266–275`、`.github/workflows/android-build.yml:364–382` | 可信基准决定必检集、允许的精确来源、事件与制品范围。候选仅提供事实。技术流程保持只读与禁持久化凭据，禁止用候选自证或借受信上下文执行未核输入。模拟 issue 与真实写操作分离。签名、设备、远端、受限组件和发布分别授权。未执行、证据陈旧、无可核结果均不能记成功；撤门禁同时停止对应交付 |
| R48-10 旧图和写锁 | `work/20261226-blueprint-a-subprocesses/blueprint.md:468,487–493,734`、`work/20261226-blueprint-d-ui-gaps/blueprint.md:78–87`、`work/full-audit-2026-12-26/reports/44_ci_governance_and_contract_guard_blueprint.md:177` | A/D 的 9 项归同一施工人，G01-01 仅在 A 预检。B 的 49 项撤旧删除许可，C/45 只在权威入口同步事实，E 的历史收益不结转。按完整规范路径、生成源及发布责任合单；同文件后继先重定位，回滚按依赖倒序，测试失败不能靠改旧证据消除 |

### 6.1 状态归属的具体否决条件

| 场景 | 事实归属和边界 | 即使编译通过也拒绝的行为 |
| --- | --- | --- |
| 浏览器、番剧、下载、播放 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:490` 的 BrowserDownloadManager，WebSession、AnimeRepository、PlayerSession 与唯一 Mihomo 各管本域 | 工具新建下载器、失效 WebView 发布新页面、将系统任务混为内部任务、试听抢正式焦点 |
| 题库、文档、剪辑和图片 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt:117`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt:40`，文档归 DocumentWorkspace，图片处理与生图分离见 `docs/doc-src/contracts/image_processing.md:9,19` | AI 另写练习进度、打印另起引擎、导出未停即删暂存、将图片编辑转到生成模型或触及生成作品 |
| 账号、引擎、控屏 | `docs/doc-src/contracts/unified_accounts_and_engines.md:3–14`、`apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/ControlArbiter.kt:11–15,46–61` | 宿主接管独立配套凭据、跨分区复用会话、过期 controlEpoch 仍可提交动作、额度查询清掉活动连接 |
| 对话、项目、审批与审计 | `docs/doc-src/contracts/ai_execution.md:3,371–384,434–440`、`CONTEXT.md:141–144` | UI 同步生成第二份事件、从预览发起执行、用审计重放工具、未经批准扩大成员能力、把项目记录删除扩展为删除磁盘目录 |

## 7. 防退化制度与自动化守卫设计

1. **文件差异准入。** 由 44 和 38 的既有入口消费候选与受信基准，计算新增、删除、移动两端及生成来源。对每个规范路径构造 `path → owner → generatedBy → ruleIds`。同一文件存在两个写者、路径穿出仓库、来源未明、仅修改导出而无再生依据均阻断。工坊对照 `tools/webtoapp/test_integration.py:24,44,56` 的来源与补丁测试，再验许可范围。明确区分手写 JS、由 TS 生成的 JS 和归档，`tools/example_packages/sync_example_packages.py:158–166` 的邻接 TS 检查只是一项证据。
2. **身份与二进制。** 按实际模块与变体提取 ID、namespace、version、组件、权限、进程、AIDL 有序签名、Parcelable 字段、JNI 描述符、回调和动态导出。缺真实产物记待验。`apps/android/proguard-rules.pro:124–128` 同时有包规则和通用 native 规则，实际 searchJson 在 platform.search，不能单凭某个包规则不匹配断言被删，也不能因有通用规则删除反向回调保护。逐项核对 R8 输出、压缩方式、ZIP 与 ELF 对齐。
3. **JVM 与设备分层。** 先用固定时钟、受控队列和假 owner 排列发起、取消、切代、旧结果、关闭、重开。断言每意图最多一次副作用、每代最多一次终态、旧代写入零、最后一租后释放、未确认不重发。再用多进程设备夹具验证 Provider 首入、持锁进程退出、恢复中断、旧 Binder 迟到和故障进程独立启动。JVM 通过只证明状态机。
4. **持久化与输入。** 对照同一夹具的新建、旧库逐边、整链、备份副本与重开，核列、关联、身份、UID、排除清单和旧路径可读性。注入已取消、未确认、空间不足和未闭合事务，应保留原件且不进入下一次写入。任何缺样本的格子保持未验。合成 marker 必须止于脱敏层，不保存原始正文和真实凭据。
5. **证据绑定。** 将 `baseSha, candidateSha, event, variant, task, ruleId, sampleId, result, artifactDigest` 绑定。候选不得自行修改必跑名单。按事件先验授权再验对象，未生成、空测试集、旧结果、被跳过、不同变体均不得放行。复核人仅保留必要摘要和经脱敏失败分类。38 的删除检查、37 的基线交集和 39 的边锁分别保留原判据，不以 02 选测替代。文档再经人工逐条比对语义、版本和旧证据。

<a id="pending"></a>

## 8. 后续实测与 `verification_pending` 清单

以下十组均未执行。命令只供后续获准的开发环境从产品根串行使用，Python 取项目虚拟环境，预置受审输入。新测试和校验接口随原单交付后再跑，缺脚本、样本、工具链、设备或授权均保留待验。仅用隔离副本与合成数据。实机、授权服务与远端 CI 的原篇验证仍由 49 登记，不随下表自动关闭。

| 编号 | 状态 | 建议命令及前置 | 放行判据 |
| --- | --- | --- | --- |
| V48-01 | verification_pending | F48-01。`.\.venv\Scripts\python.exe -B -m unittest discover -s tools/webtoapp -p test_integration.py`，再 `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:shell:assembleRelease --no-daemon` | 24 项逐项留审阅决定，缺依据及多锚点拒绝，来源锁未漂移。独立壳无宿主类，宿主与模板分别过领域回归，未准入分支仍冻结 |
| V48-02 | verification_pending | F48-02。`.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriDshControlsTest" --no-daemon`，再 `.\gradlew.bat :reader:testDebugUnitTest :webtoapp:testDebugUnitTest --no-daemon` | 复算 25、15、77、10、9 的集合关系，9 项无双写，预检独列。独立与嵌入窗口逐项核 280dp、2.0 倍字、RTL、单次回调、Back 来源及忙态屏障 |
| V48-03 | verification_pending | F48-03。补齐 03-D 和 05-D 夹具后 `.\gradlew.bat :app:testDebugUnitTest --tests "*ProcessStartupPolicyTest"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest` | 覆盖主进程、阅读、工坊、修复、崩溃、Provider 先入与旧代延迟。未静默时替换零，恢复中断保留日记；救援无需启动故障主进程，无默认值冒充已确认 |
| V48-04 | verification_pending | F48-04。`.\gradlew.bat :app:testDebugUnitTest --tests "*AgentProjectTest*"`，再 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.data.db.AppRoomChainTest` | 先 KAPT 37，再迁移修复，再 Room KSP 隔离对照。外键开关、合法关系、身份和 DAO 一致，ObjectBox 版本及 UID 两件零差异，历史不全不放行相应边 |
| V48-05 | verification_pending | F48-05。`.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --phase m03`，补 48-B 后 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_audit_retention_contract` | B 的 23 个声明、3 个文件和 23 个旧空叶按候选树重定，无整文件误删、无扩大目录、无批量改锁，BoundsPx 的真实消费者保持 |
| V48-06 | verification_pending | F48-06。补 26-E 后 `.\gradlew.bat :app:testDebugUnitTest --tests "*BundledEmojiAssetContractTest*"`，再 `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_asset_removal` | 同批对照分类、文件数、像素、MIME、旧备份恢复、授权和净载荷。独立检离线模型与模板。无证明不替换，Debug、Nightly、Release 分开记账 |
| V48-07 | verification_pending | F48-07。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution ci.test.test_android_dependencies ci.test.test_toolpkg_sync ci.test.test_gate_results` | 模拟冷检出、错误 gitlink、缺项、未授权事件、旧报告、测试混装及已有本地输入。全部异常正确阻断，主树输入不改、不上传、不写 issue。真实受信 CI 另验 |
| V48-08 | verification_pending | R48-01、04、05。`cargo +1.100.0 test --locked --workspace --all-features`，再 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，结合 V40-02–04 与 41 的实包验收 | 对应宿主、配套、壳分别核版本身份与生成来源，核 AIDL 旧客户端、JNI 主机与设备回调、16 KB 两层对齐。只生成主 Debug 不足以验配套或发行构建 |
| V48-09 | verification_pending | R48-02、03、06。`.\gradlew.bat :app:testDebugUnitTest --tests "*MessageProcessingDelegateTest" --tests "*MemoryRepositoryCompatibilityTest" --tests "*BackupCompatibilityAndAtomicityTest"`，补齐 43-D 后 `node apps/web-chat/scripts/check-turn.mjs --case interruption` | 未知提交无重发，恢复仅同一响应，停止或切代后不覆盖新状态，工具闭合。再按 22、23、31–33 隔离夹具验双库、导出、控屏及凭据排除，跨域未验证不得整组通过 |
| V48-10 | verification_pending | R48-08、10。`.\.venv\Scripts\python.exe -B ci/script/check_documentation.py --base dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`，若施工起点改变改用实际起点 | 45 的 40 个文件唯一归属，D30 不重复改。根 README 默认零差异，例外五项与双语人工预览齐备。目录只再生，历史、许可证与未验状态不被覆盖。静态检查、现场验收和正式入库各自记账 |

### 可核验源码摘录

#### F48-01 · source-patches.json 的 revision 校验

`tools/webtoapp/integration.py:79-83`

```python
    patch_path = MODULE / "source-patches.json"
    if patch_path.exists():
        patches = json.loads(patch_path.read_text(encoding="utf-8"))
        if patches.get("schema") != 1 or patches.get("revision") != lock["revision"]:
            raise ValueError("Source patches must match the pinned upstream revision")
```

补丁登记绑定上游修订。第 48 篇第 163–172 行的五单 24 处只能作证，登记既有修复不授予新写权。W028 先核适配范围，超界停止。

#### F48-01 · upstreamSha256 与相对路径

`tools/webtoapp/integration.py:88-91`

```python
            if (not isinstance(record, dict) or "upstreamSha256" not in record
                    or not name or name.startswith("/") or ":" in name or "\\" in name or ".." in Path(name).parts
                    or record.get("upstreamSha256") != lock["files"].get(name)
                    or not isinstance(record.get("reason"), str) or not record["reason"].strip()
```

核对源摘要、路径和理由是不同条件。原件、两份来源清单和生成目录都不能作为绕过审批的修改入口。

#### F48-02 · MainRouteAiChat 的 ReaderDesignOwner 分支

`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:786-790`

```kotlin
    entry<MainRouteAiChat> { route ->
        if (io.legado.app.embedded.ReaderDesignOwner.design != null) {
            val chatContext = LocalContext.current
            LaunchedEffect(route) {
                chatContext.startActivity(
```

宿主设计对象在场才走这一交接。第 48 篇第 176–180 行按旧编号求交，A/RA3 负责对应阅读改动，D 分别验可达入口与窄屏，不能为验收打开隐藏入口。

#### F48-02 · ProjectActionsDrawerContent 回调

`libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1971-1976`

```kotlin
@Composable
private fun ProjectActionsDrawerContent(
    summary: WebAppSummary,
    onPreview: () -> Unit,
    onBuildApk: () -> Unit,
    onEditCore: () -> Unit,
```

预览和构建各有回调。A/WA4 与 D 的 W01-03 是同一动作区域，W075 单写，D 分验换行与单击。九项重叠数取自两图，不能仅据这段代码推算。

#### F48-03 · attachBaseContext 的语言首读

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:810-813`

```kotlin
        try {
            val code = LocaleUtils.getCurrentLanguage(base)
            val locale = LocaleUtils.getLocaleForLanguageCode(code, base)
            val config = LocaleUtils.createLocaleOverrideConfiguration(locale)
```

普通路径附加上下文时已读取语言。需在最早访问前判明进程和恢复准入，隔离进程提前返回不证明其余入口全部静默。

#### F48-03 · runStartupRecoveryIfNeeded

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:318-321`

```kotlin
            val startupRecovery =
                com.kiyori.data.backup.RestoreTransactionRecovery.runStartupRecoveryIfNeeded(this)
            if (!startupRecovery.allowsNormalAccess) {
                com.kiyori.platform.logging.KiyoriLogger.e(
```

主路径有恢复决议和拒绝分支。这个保护发生在 onCreate，不能追溯覆盖更早的首读或另一个进程的持久化写者。

#### F48-03 · withSuspendWriteAccess 的 tryLock

`apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:213-217`

```kotlin
    suspend fun <T> withSuspendWriteAccess(operation: String, block: suspend () -> T): T {
        val readLock = rwLock.readLock()
        if (!readLock.tryLock()) {
            assertWritable(operation)
            throw DataMaintenanceInProgressException(
```

进程内写者尝试取得许可，失败进入显式拒绝。替换前还需各自有入口的停写证据，缺证保留恢复日记并拒绝原地切换。

#### F48-04 · AppDatabase.exportSchema

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90-91`

```kotlin
    version = AppDatabase.CURRENT_SCHEMA_VERSION,
    exportSchema = false
```

当前没有开启 Room 结构导出。21-B 先按原处理器留下对照，再检查历史逐边升级和同版重开。

#### F48-04 · CURRENT_SCHEMA_VERSION

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:1401-1404`

```kotlin
        // Room 和备份预检共用版本。两处分别写数字会导致新建库无法从同版本备份恢复。
        const val CURRENT_SCHEMA_VERSION: Int = 37

        internal val ALL_MIGRATIONS: Array<Migration> = arrayOf(
```

主库与备份预检共享 37。不能用新建库通过替代升级副本，也不在本轮修改 schema 号。

#### F48-04 · kapt 的两个处理器

`apps/android/build.gradle.kts:1618-1622`

```kotlin
    kapt(libs.room.compiler) // 使用kapt代替ksp

    // ObjectBox
    implementation(libs.objectbox.kotlin)
    kapt(libs.objectbox.processor)
```

Room 与 ObjectBox 均走 kapt。由 W024 先交原样本，W090 后做 Room 单变量试验，保留 ObjectBox 5.4.2、模型和 UID 备份。

#### F48-05 · rememberSeparatingVerticalFoldBoundsPx 的消费者

`apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt:202-205`

```kotlin
    val viewConfiguration = LocalViewConfiguration.current
    val scope = rememberCoroutineScope()
    val separatingFoldBoundsPx = rememberSeparatingVerticalFoldBoundsPx()
    val visibilityFraction by
```

抽屉直接消费双边界。按旧 B 的 V052 及第 48 篇第 192 行继续保留此分支，10-A5 合并前须重核引用。

#### F48-05 · rememberSeparatingVerticalFoldLeftPx 的投影

`apps/android/src/main/java/com/kiyori/ui/components/KiyoriModalSideDrawer.kt:435-437`

```kotlin
@Composable
internal fun rememberSeparatingVerticalFoldLeftPx(): Int? =
    rememberSeparatingVerticalFoldBoundsPx()?.first
```

单边值仅取第一项。即使一侧包装没有消费者，也不能顺带删去双边界来源。49 个旧候选逐一重新核对，不沿用删除许可。

#### F48-06 · 内置表情按文件过滤

`apps/android/src/main/java/com/kiyori/data/repository/CustomEmojiRepository.kt:308-313`

```kotlin
            categories.forEach { category ->
                val files = context.assets.list("$emojiAssetsDir/$category")
                files?.forEach { fileName ->
                    val extension = fileName.substringAfterLast('.', "")
                    if (extension.lowercase() !in SUPPORTED_EXTENSIONS) {
                        return@forEach
```

目录逐文件枚举并按扩展名选择。保留同名不同后缀的两份可使默认条目增加，26-E 两图仅在另获批准的隔离样本中比较，38 不授予删除权。

#### F48-06 · release 的压缩开关

`apps/android/build.gradle.kts:562-564`

```kotlin
        release {
            isMinifyEnabled = false
            isShrinkResources = false
```

Release 关闭代码与资源收缩。不能将另一变体的优化结果作为这里的默认收益。

#### F48-06 · nightlyOptimization.minifyEnabled

`apps/android/build.gradle.kts:588-590`

```kotlin
        create("nightly") {
            isMinifyEnabled = nightlyOptimization.minifyEnabled
            isShrinkResources = false
```

Nightly 的代码收缩来自独立配置。必须分变体核净字节、离线可用与历史恢复，原图不因试验被替换。

#### F48-07 · PR 工作流 permissions

`.github/workflows/pr-check.yml:12-13`

```yaml
permissions:
  contents: read
```

PR 的内容权限是只读。验证通过不改变令牌范围，也不自动继承其他事件的分发能力。

#### F48-07 · 构建报告的 always 条件

`.github/workflows/android-build.yml:364-367`

```yaml
        if: always()
        uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
        with:
          name: kiyori-reports-${{ github.run_number }}
```

该步允许在失败后保留报告，不能从报告存在推断构建或制品获准。

#### F48-07 · Android 输出的 success 条件

`.github/workflows/android-build.yml:374-378`

```yaml
      - name: Upload successful Android outputs
        if: success()
        uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
        with:
          name: kiyori-${{ github.run_number }}
```

这里单独以成功为前提。44-G 仍须逐事件校验可信来源、候选和许可，跳过、无匹配或未经授权都不得视作已发布。
