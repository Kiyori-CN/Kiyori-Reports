---
id: "46"
wave: 10
title: "跨报告去重、冲突仲裁与全局 Finding 总库"
category: "全仓汇总与实施治理"
scope: ["work/full-audit-2026-12-26/reports/", "10-重构与演进方案/2026-12-26_blueprint-*", "work/20261226-blueprint-*", "_catalog", "_tracking", ".github/workflows", "ci/script", "apps/android", "libraries/webtoapp", "crates/kiyori_core", "docs/doc-src/contracts"]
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
  p2: 1
verification_pending_items: 6
---

# 46 跨报告去重、冲突仲裁与全局 Finding 总库

**结论。** 375 条专项原始记录归入 371 个主组，分级为 P0 一组、P1 两百组、P2 一百七十组。先解除 [G345 的全新 CI 检出阻断](#波次九)，同步保留 [旧施工图 B 的两个 P0](#旧施工图逐项对账) 待复核。主组是责任和验收边界，组内仍有多个必须兑现的条件。本文页首只计第 4 章四项综合治理发现，禁止把组数、旧条目及本篇计数直接相加。

[方法与口径](#1-审计目标范围前置基线与扫描方法) · [分母与索引](#2-现状量化画像与热点分布) · [合并证明](#四组合并的必要条件) · [交叉仲裁](#共享对象的独立结算) · [旧施工图](#旧施工图逐项对账) · [治理发现](#4-发现清单findings) · [落地](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [待验](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

以两库 main 的页首 SHA 为边界。本机使用 `F:\Project` 同名目录。以下产品路径相对 Kiyori，`work/`、`10-重构与演进方案/`、`_catalog/`、`_tracking/` 和本轮报告路径相对 Kiyori-Reports。已对照两库 `AGENTS.md`、双方 `CONTEXT.md`、报告库 `_specs/report-standard.md` 与产品 `docs/doc-src/contracts/` 内平台存储、产品壳、网络代理、执行、浏览器、阅读、工坊、扩展、工作台及 Rust 边界。`completed` 仅指静态交接。未修改产品、运行仓库脚本、构建、测试、联网或提交，未进入终端子模块。缺少忽略的本地构建输入不作为缺陷。

1. 用 PowerShell 逐份读取 `work/full-audit-2026-12-26/reports/` 的 45 份原文，共 3,079,954 字节。取第 4 章首列为 F、次列为明确优先级的七列表格行，转义竖线保留。只在第 8 章取验证单元，复算 388 个。对照根因、工单、反证、守卫和验证条款，避免把正文引用与同文件改动当成另一条发现。
2. 取第 3 列显式 `路径:起始行`，按完整路径关联跨篇候选，另按状态来源、生成链、调用链和验收动作回查异名项。以原发现为不可拆的归属单元。只有同一对象、同一触发链上的同一失败、同一修复责任和可由同一组断言封口时才合并。更广的入口或分支保留逐项验收。能独立失败且需要另一处纠正的只加交叉引用。
3. 核对五份归档正文与其 `report.json`、五份 `work` 原稿及同目录 JSON，共 20 份 1,593,375 字节。以归档 JSON 的 `batch/id`、`priority` 为历史身份，按 `_tracking/events.json` 取状态，参照 `_tracking/review-log.json` 和导出视图，不以定位校验或本篇静态复核覆盖历史决定。以 Get-FileHash 对旧条目所列文件逐一做字节同一性核对，另抽检关键源码符号。
4. 已有 A–E 的启动与外观、架构与日志、文档、UI、性能与包体继续使用原身份。本篇增量是给所有新发现确定主组、旧案保留范围和跨篇唯一写手。界面等早期 Wave 0 子项仅用于追溯，不对旧批次另造新编号。本文是本地交接件，不改冻结报告及资料库处理状态。

## 2. 现状量化画像与热点分布

| 计数层 | P0 | P1 | P2 | 数量与复算 |
| --- | ---: | ---: | ---: | --- |
| 专项原始发现 | 1 | 201 | 173 | 375 个不同 F，七列完整 |
| 去重后主组 | 1 | 200 | 170 | 367 个单项组和 4 个双项组 |
| 压缩 | 0 | 1 | 3 | 4 项，占原数 1.07% |
| 旧 A–E | 2 | 18 | 7 | 独立核对 27 项，不参与上两层减法 |
| 本文治理发现 | 0 | 3 | 1 | 另有 6 项验证，不冲抵原 388 项 |

**核对等式。** 367 + 4 × 2 = 375，367 + 4 = 371。每组取成员最高级。G019、G020 各含 P1 和 P2，G121 含两个 P1，G315 含两个 P2。无人工提降级，旧分级不向新组传播。主库第三列展开按顿号切开后，缺号、未知号、重复主归属均为零。每篇有多少 F 与本篇起组数的差，正是挂在更早主组的来源数。原始分级、位置、难度和红线保留在下列链接对应第 4 章。

### 分布与热点

以下按首个显式证据路径分桶，一条 F 只算一次。文件数为不同首锚路径数。首锚以外的次级路径另行联查。

| 首锚目录 | 文件数 | F 数 | P0 | P1 | P2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| apps | 181 | 240 | 0 | 135 | 105 |
| libraries | 65 | 75 | 0 | 37 | 38 |
| docs | 15 | 19 | 0 | 8 | 11 |
| tools | 7 | 13 | 0 | 6 | 7 |
| .github | 3 | 7 | 1 | 4 | 2 |
| ci | 6 | 6 | 0 | 3 | 3 |
| crates | 4 | 5 | 0 | 2 | 3 |
| extensions | 5 | 5 | 0 | 3 | 2 |
| buildSrc | 4 | 4 | 0 | 3 | 1 |
| build.gradle.kts | 1 | 1 | 0 | 0 | 1 |

若纳入位置列全部显式路径，得到 426 个不同文件，其中 64 个跨专题出现，均可在产品仓定位。该集合不包括只在方案段提及的拟改文件，因此不能直接用作写锁清单。首锚最密集的是 `apps/android/build.gradle.kts:1618` 所在文件（7 条），其次为 `.github/workflows/pr-check.yml:63`、`tools/android/select_targeted_tests.py:141`、`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1958` 所在文件（各 5 条）。按出现次数拆文件会把同一事务分开，也会漏掉只在生成脚本或接口上的冲突。

### 逐篇入口

[01–05](#波次一) · [06–10](#波次二) · [11–15](#波次三) · [16–20](#波次四) · [21–25](#波次五) · [26–30](#波次六) · [31–35](#波次七) · [36–40](#波次八) · [41–45](#波次九)

| 报告与原文 | 第 4 章记录行 | F | P0/P1/P2 | V | 本篇起组 | 转入更早组 |
| --- | --- | ---: | --- | ---: | ---: | --- |
| [01 Gradle 构建速度、KAPT→KSP 与 18 模块依赖目录治理](../reports/01_gradle_build_kapt_dependency.md) | 103–111 | 9 | 0/3/6 | 10 | 9 | — |
| [02 单测二阶提速与定向选测补盲](../reports/02_unit_test_parallelism_and_mapping.md) | 165–173 | 9 | 0/5/4 | 8 | 9 | — |
| [03 全进程冷启提速与 ContentProvider/Startup 深扫（增量深挖）](../reports/03_multiprocess_cold_start_and_init.md) | 132–139 | 8 | 0/4/4 | 10 | 8 | — |
| [04 跨进程视觉/转场/任务栈融合补盲（增量深挖）](../reports/04_cross_process_fusion_and_chrome_sync.md) | 86–92 | 7 | 0/4/3 | 8 | 6 | G020 |
| [05 多进程 IPC 健壮性、跨进程存储竞态与进程死亡恢复](../reports/05_multiprocess_ipc_storage_and_leases.md) | 106–116 | 11 | 0/7/4 | 11 | 10 | G019 |
| [06 dsh-Go UI 规范长尾盲区复核（增量深挖）](../reports/06_dsh_go_ui_coverage_gaps.md) | 84–90 | 7 | 0/2/5 | 7 | 7 | — |
| [07 Design Token 收口、LiquidGlass 性能/一致性与对比度审计](../reports/07_design_tokens_liquidglass_and_contrast.md) | 91–96 | 6 | 0/2/4 | 6 | 6 | — |
| [08 Android 15/16 Edge-to-Edge、窗口 Insets 与废弃系统 API 清查](../reports/08_edge_to_edge_insets_and_deprecated_apis.md) | 100–107 | 8 | 0/4/4 | 8 | 8 | — |
| [09 预测性返回（Predictive Back）与全仓 Back 仲裁审计](../reports/09_predictive_back_and_back_arbitration.md) | 109–115 | 7 | 0/4/3 | 8 | 7 | — |
| [10 大屏/平板/折叠屏/横屏、280dp 窄屏、2.0× 大字号与 RTL 布局审计](../reports/10_adaptive_layout_foldable_font_and_rtl.md) | 78–87 | 10 | 0/8/2 | 10 | 10 | — |
| [11 无障碍（TalkBack / 语义树 / 48dp 触控热区）全仓审计](../reports/11_accessibility_talkback_and_touch_targets.md) | 86–93 | 8 | 0/4/4 | 8 | 8 | — |
| [12 全应用空态、加载态、错误态、离线态与权限拒绝 UX 统一](../reports/12_error_empty_loading_and_permission_ux.md) | 100–107 | 8 | 0/4/4 | 8 | 8 | — |
| [13 音频焦点、MediaSession、触感反馈与减弱动效体系审计](../reports/13_audio_focus_mediasession_haptics_and_motion.md) | 105–112 | 8 | 0/5/3 | 9 | 8 | — |
| [14 Compose 重组热点、状态稳定性与列表虚拟化深度审计（增量深挖）](../reports/14_compose_recomposition_and_stability.md) | 571–578 | 8 | 0/4/4 | 9 | 8 | — |
| [15 Compose 后台 Flow 采集泄漏（collectAsState → collectAsStateWithLifecycle）审计](../reports/15_compose_lifecycle_flow_collection.md) | 86–91 | 6 | 0/2/4 | 8 | 6 | — |
| [16 结构化并发、CancellationException 吞噬与裸 Scope 清债](../reports/16_structured_concurrency_and_cancellation.md) | 90–95 | 6 | 0/3/3 | 7 | 6 | — |
| [17 主线程 I/O、runBlocking、锁竞争与 ANR 风险全仓审计（增量深挖）](../reports/17_main_thread_io_runblocking_and_anr.md) | 196–205 | 10 | 0/6/4 | 10 | 10 | — |
| [18 内存泄漏、BitmapFactory 无界解码与 onTrimMemory 治理](../reports/18_memory_leaks_bitmaps_and_trim_memory.md) | 209–216 | 8 | 0/4/4 | 6 | 8 | — |
| [19 配置变更、深浅色切换与后台杀进程状态恢复审计](../reports/19_process_death_and_state_restoration.md) | 106–114 | 9 | 0/6/3 | 10 | 9 | — |
| [20 后台功耗、WakeLock/前台服务（Android 14–16）与动态广播合规](../reports/20_battery_wakelock_fgs_and_broadcast_compliance.md) | 165–173 | 9 | 0/6/3 | 9 | 9 | — |
| [21 Room 数据库（`:app`/`:reader`/`:webtoapp`）索引、查询与全链迁移审计](../reports/21_room_schema_indices_and_migrations.md) | 139–146 | 8 | 0/5/3 | 8 | 8 | — |
| [22 ObjectBox（记忆/向量）与题库双 SQLite 引擎性能与并发审计](../reports/22_objectbox_and_questionbank_sqlite_audit.md) | 67–75 | 9 | 0/6/3 | 9 | 9 | — |
| [23 备份/恢复协议、崩溃自愈与敏感凭据隔离复审](../reports/23_backup_restore_recovery_and_cred_isolation.md) | 99–105 | 7 | 0/5/2 | 7 | 7 | — |
| [24 磁盘缓存、临时产物、回收站与存储膨胀治理审计](../reports/24_disk_cache_temp_files_and_storage_quota.md) | 1110–1116 | 7 | 0/4/3 | 8 | 7 | — |
| [25 OkHttpClient 泛滥收口、连接泄漏与网络代理一致性审计](../reports/25_okhttp_pooling_and_proxy_consistency.md) | 189–195 | 7 | 0/5/2 | 7 | 7 | — |
| [26 静态资产去重、转 WebP 与按需交付深度评估（增量深挖）](../reports/26_apk_size_assets_native_and_ondemand_audit.md) | 102–108 | 7 | 0/2/5 | 7 | 7 | — |
| [27 全仓 R8/ProGuard Keep 精简与死依赖/传递依赖审计（增量深挖）](../reports/27_r8_proguard_keep_rules_and_dead_deps.md) | 123–129 | 7 | 0/3/4 | 8 | 7 | — |
| [28 AI 对话执行链路、流提交、中断恢复与多引擎融合审计](../reports/28_ai_chat_execution_streaming_and_engines_audit.md) | 91–96 | 6 | 0/3/3 | 7 | 6 | — |
| [29 子智能体编队、对话项目/计划模式与完整审计链路体检](../reports/29_subagent_workspace_plan_and_audit_trail.md) | 77–82 | 6 | 0/3/3 | 6 | 6 | — |
| [30 共享浏览器、WebView 安全与生命周期、下载器与广告拦截审计](../reports/30_browser_webview_downloader_and_adblock_audit.md) | 81–87 | 7 | 0/3/4 | 8 | 7 | — |
| [31 播放器、小窗、音乐、剪辑与图片编辑工作台边缘态审计](../reports/31_media_player_music_editor_and_studio_audit.md) | 76–85 | 10 | 0/8/2 | 10 | 10 | — |
| [32 文件管理、文档工作台、题库、天气、语音与性能监控审计](../reports/32_files_docs_qbank_weather_stt_perfmon_audit.md) | 74–84 | 11 | 0/7/4 | 11 | 11 | — |
| [33 账号中心、权益门禁、AI 控屏与番剧/哔哩哔哩模块审计](../reports/33_accounts_entitlements_screen_control_anime_audit.md) | 68–76 | 9 | 0/5/4 | 10 | 9 | — |
| [34 空安全崩溃隐患、日期 Locale 与单调时钟陷阱全仓审计（增量深挖）](../reports/34_null_safety_exceptions_and_date_locale_audit.md) | 5058–5066 | 9 | 0/5/4 | 9 | 9 | — |
| [35 Android 安全边界、组件暴露、TLS/PendingIntent 与裸日志审计（增量深挖）](../reports/35_security_components_crypto_and_log_redaction.md) | 105–112 | 8 | 0/3/5 | 8 | 8 | — |
| [36 7 语种真·国际化闭环与全仓硬编码中文抽取方案](../reports/36_i18n_hardcoded_strings_and_locale_parity.md) | 606–613 | 8 | 0/5/3 | 8 | 8 | — |
| [37 apps/android/lint-baseline.xml 全量告警分级清零路线](../reports/37_lint_baseline_702_triage_and_burn_down.md) | 110–118 | 9 | 0/5/4 | 10 | 9 | — |
| [38 资源/资产/测试夹具与长尾死代码安全盘点（增量深挖）](../reports/38_dead_code_dead_pages_and_junk_files_triage.md) | 105–110 | 6 | 0/1/5 | 7 | 6 | — |
| [39 剩余 177 条长尾架构违例与 Top 30 巨石文件同包拆分（增量深挖）](../reports/39_architecture_boundaries_and_monolith_splitting.md) | 72–79 | 8 | 0/5/3 | 10 | 8 | — |
| [40 Rust 四个 Crate 的工程安全、JNI 可靠性与性能审计](../reports/40_rust_crates_safety_clippy_and_ffi_audit.md) | 138–145 | 8 | 0/2/6 | 8 | 8 | — |
| [41 7 个 C/C++ 原生库、JNI 边界安全与 16 KB 对齐审计](../reports/41_cpp_native_libs_jni_and_16kb_audit.md) | 95–103 | 9 | 0/5/4 | 10 | 9 | — |
| [42 内置 JS/TS 扩展包（`extensions/` 与 `assets/packages/`）专项审计](../reports/42_extensions_js_ts_ecosystem_audit.md) | 161–167 | 7 | 0/4/3 | 8 | 7 | — |
| [43 WebChat 前端与 Codex/Antigravity 配套运行时审计](../reports/43_webchat_and_companion_runtimes_audit.md) | 71–82 | 12 | 0/7/5 | 12 | 11 | G121 |
| [44 CI/脚本制度、质量门禁完整性与防退化契约测试蓝图](../reports/44_ci_governance_and_contract_guard_blueprint.md) | 91–100 | 10 | 1/5/4 | 10 | 10 | — |
| [45 领域契约与用户指南深度内容漂移核查（增量深挖）](../reports/45_markdown_docs_drift_and_todo_governance.md) | 137–154 | 18 | 0/8/10 | 12 | 17 | G315 |

### 四组合并的必要条件

| 组 | 同一动作和证据 | 不允许在合并时丢失的分支 | 责任与验收并集 |
| --- | --- | --- | --- |
| 合并 G019 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811` 的语言读取早于第 319 行主恢复。`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:362` 的 getCurrentLanguage 在第 371 行同步等待，镜像命中时不走这条等待路径 | 同一未命中读与回写链。仅移走同步等待仍有旧代回写，仅限制写者仍可能恢复前早读。主进程恢复阻断、无窗口服务准入、普通子进程镜像缺失各列子用例 | 03-D 主控接入，05-D 提供维护约束，主偏好 owner 唯一发布。原 03 启动矩阵与 V05-08 同过，不宣称已有数据损坏 |
| 合并 G020 | `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:16–21` 的两条 collectAsState 同时引入故障依赖与浅色初值。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:49` 和 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:80` 消费同一主题 | 两个窗口各验冷启、预热、热切、故障、系统栏。保留普通浮窗的正常订阅。语言与外观投影须同修订，不得用默认值掩盖无效投影 | 03-E 吸收 04-F，接 G019 只读接口，V03-08 与 V04-07 并验。启动镜像仍单归 G019 |
| 合并 G121 | `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:366–371,418,447,460` 的 openTurnSession 在开通与交付间存在所有权空档。两篇都要求一次移交和失败清理 | 双引擎分别验绑定、同步打开、超时、迟到、取消、失联。Antigravity 另验跨调度返回与适配器构造抛错。Codex 的 `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:209–248` 同受交接规则约束，分别留结果 | 43-G 吸收 16-D 的交接实现，V16-02、V43-09 均通过才收口。只设截止不能终止既发 Binder，不能盲目重开。身份比对另归 G340 |
| 合并 G315 | `docs/doc-src/contracts/android_rust_runtime_boundary.md:49–50` 与 `crates/kiyori_core/src/assistant/usage.rs:88–95,550` 冲突。merge_fields 按 COUNTS、DETAILS 重建，对未知 attribution 已有剔除断言 | `crates/kiyori_core/src/assistant/responses.rs:140–144` 流端限制与 `crates/kiyori_runtime_jni/src/lib.rs:26–38` 的 JNI 入参约束分验。45 补全限制归属，不再改同一段 | PR40-B 唯一修订。V40-03、V45-09 中的 usage 断言合跑，保留各自其他测试。禁止为迎合旧文字增加持久字段 |

### 主库读法

正文用证据文件末名方便扫读，同名文件按 F 返回原篇位置列消歧。单项行的末列给唯一处理入口和收口条件，同组其他文件按原工单联动。多项行只在最早篇所在波次登记一次。组名连续，组号不表示优先顺序。后续各表只引用 G，不重发主归属。

### 波次一

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G001 | P1 | F01-01 | `GenerateShellStringsTask.kt` · generate() 在执行期访问 project.rootProject，配置缓存存在明确不兼容调用，适配器会再生成 | 构建逻辑注入根路径并同步适配生成器 |
| G002 | P1 | F01-02 | `SyncNativeExecutableJniLibsTask.kt` · 同一输入树若有多个同 ABI 同名候选，会按遍历顺序覆盖，缺个别 ABI 也没有逐项检查 | 原生同步任务逐 ABI 校验候选唯一性 |
| G003 | P1 | F01-03 | `GenerateWebToAppProtoTask.kt` · 删除或改名输入后，旧 Java 或壳资产有机会留在生成目录，影响增量与全新构建一致性 | 工坊生成任务声明并对账输出集 |
| G004 | P2 | F01-04 | `build.gradle.kts` · 无 --tests 且存在调试测试任务时，配置期查找任务并扫描测试源码，非测试请求也可能付费 | 阅读分池按实际测试请求延迟扫描 |
| G005 | P2 | F01-05 | `build.gradle.kts` · preBuild 直接依赖 release 模板，可能扩大到不消费资产的编译请求 | 工坊仅向消费模板的任务挂依赖 |
| G006 | P2 | F01-06 | `build.gradle.kts` · Room 与 ObjectBox 共用 KAPT，metadata 注释仍讲 2.8.4。仅拆 Room 仍要生成 KAPT stub，收益未知 | 宿主构建保留 ObjectBox 处理器，分测 Room |
| G007 | P2 | F01-07 | `build.gradle.kts` · 43 条字面异版跨嵌入库和独立壳，缺少按最终消费图的例外清单 | 版本目录按最终消费图列例外 |
| G008 | P2 | F01-08 | `build.gradle.kts` · 脚本闭包捕获辅助函数与常量，Debug 包有多个收尾读取者，配置缓存序列化及重复 I/O 待测 | 宿主 Variant 实测缓存及收尾读次数 |
| G009 | P2 | F01-09 | `build.gradle.kts` · 应用和库重复 finalizeDsl，脚本与检查器对模块深度和配置位置的假设不一致 | 根构建约定统一模块发现与检查口径 |
| G010 | P1 | F02-01 | `select_targeted_tests.py` · 工具箱前缀命中后漏掉同模块直调及两跳界面测试 | 选测器补工具箱两跳消费者 |
| G011 | P1 | F02-02 | `select_targeted_tests.py` · 阅读设计映射不含主应用的版本与外观接收回归 | 选测器补阅读到宿主反向测试边 |
| G012 | P1 | F02-03 | `select_targeted_tests.py` · 共享运行时契约只选宿主，两个配套运行时的直接消费者都缺席 | 选测器加入两个配套模块 |
| G013 | P1 | F02-04 | `select_targeted_tests.py` · 图片生成上游语言资源只选宿主，模块自己的本地化断言不执行 | 选测器补上游语言直达模块用例 |
| G014 | P1 | F02-05 | `Round2DownloadVerificationTest.kt` · 定时取消缺少阶段证明，可能在进入退避前即通过 | 下载测试以到达退避为取消前提 |
| G015 | P2 | F02-06 | `AppConfigStore.kt` · 25 套共享同类生命周期障碍，直接解隔离有旧状态风险 | 阅读夹具先复原共享状态再放池 |
| G016 | P2 | F02-07 | `build.gradle.kts` · 只认文件词法，缺少可审计的例外与助手传递规则 | 阅读分池覆盖助手间接污染 |
| G017 | P2 | F02-08 | `VirtualDisplayRegistryAndResolverTest.kt` · runTest 内仍有真实 IO 和固定等待，UI 另有轮询 | 异步测试以信号替换固定等待 |
| G018 | P2 | F02-09 | `build.gradle.kts` · 任一任务的 --tests 都关闭阅读分池，用定向命令无法证实热池安全 | 阅读 Gradle 分池用无过滤复测 |
| G019 | P1 | F03-01、F05-08 | `KiyoriApplication.kt` · attach 早于恢复读取语言，镜像未命中时多进程同步读库并回写，可发布旧值 | 偏好发布归主进程，启动准入先恢复、禁子进程回写。同一镜像未命中链，同时验无窗口进程准入 |
| G020 | P1 | F03-02、F04-05 | `KiyoriUtilityTheme.kt` · 崩溃和救援窗口先以浅色组合再订阅宿主偏好，受故障源牵连且热切可能不同步 | 诊断入口只读已确认的同版投影。同一窗口取值替换，同时验故障隔离和冷热首帧 |
| G021 | P1 | F03-03 | `FFmpegRuntimeService.kt` · 服务绑定和首提交两次执行保留算法，Binder 还同步建文件及写入器 | FFmpeg 服务将保留算法收为一次，分测首提交 |
| G022 | P1 | F03-04 | `PlayerRuntimeService.kt` · 首次采样阻塞 ready 且采样抛错时已注册回调可能失去可释放引用 | 播放网络观察先保释放句柄再采样 |
| G023 | P2 | F03-05 | `CrashProcessIdentity.kt` · 低 API 在 attach 依赖尚未就绪的 applicationContext，普通路径重复身份解析 | 宿主 attach 在旧 API 复用已确认身份 |
| G024 | P2 | F03-06 | `WorkspaceDocumentsProvider.kt` · 无 SAF 访问也可能建目录和提前加载诊断开关，创建结果未核实 | SAF 提供方推迟到首个真实请求 |
| G025 | P2 | F03-07 | `KiyoriTtsBridgeProvider.kt` · TTS 首次 call 在方法分派前进入完整初始化，与首屏共用锁 | TTS 服务先判方法再进必要初始化 |
| G026 | P2 | F03-08 | `build.gradle.kts` · 仅去 Work 根，缺逐变体追溯所有 SDK 自动入口的守卫 | 清单守卫逐变体解释自动入口 |
| G027 | P1 | F04-01 | `ImageEditorActivity.kt` · 进程重建时已消费的 EDIT 可恢复文档却失去向调用方返回的入口 | 图片编辑入口恢复本次返回身份 |
| G028 | P1 | F04-02 | `PlayerActivity.kt` · 旧全屏窗 finishing 后可按当前展示态关闭后继全屏会话 | 全屏关闭按当前窗口租约比较 |
| G029 | P1 | F04-03 | `KiyoriTheme.kt` · 多窗口热切或编辑页冷入时，尚未齐备或过时的设置可能获得更高发布序号 | 主题发布按完整设置修订拒旧 |
| G030 | P1 | F04-04 | `PlayerActivity.kt` · 独立全屏根缺少宿主禁用触感和减弱动效投影，两个播放根也无宿主字体来源 | 播放根消费宿主已确认外观偏好 |
| G031 | P2 | F04-06 | `AndroidManifest.xml` · 日间启动窗为白而全屏画布黑。小窗恢复与旧 VIEW 转发共用同一 Activity，改变启动色影响两者 | 播放器入口分测恢复与旧 VIEW |
| G032 | P2 | F04-07 | `CrashReportActivity.kt` · 报告交接完成和播放器真正恢复是两个结果，跨任务返回若只看报告已解决会误判 | 崩溃交接与会话恢复分别留回执 |
| G033 | P1 | F05-01 | `DataMaintenanceCoordinator.kt` · 主设置和修复进程可各持局部维护锁，替换同名库时其他 owner 仍可能开着文件 | 维护协调器证明所有进程静默后换库 |
| G034 | P1 | F05-02 | `PlayerRuntimeConnection.kt` · 非预期失联先清 isBound，未对称解绑。旧死亡通知也可能落到新代 | 播放连接按代对称解绑 |
| G035 | P1 | F05-03 | `FFmpegRuntimeClient.kt` · 超过 2.5 秒未确认停止仍撤销导出目录，可能与在途原生读写交错 | FFmpeg 确认停止后再撤目录 |
| G036 | P1 | F05-04 | `SandboxFilesystemContract.kt` · 两个配套服务最多 2,000 项目录列表可形成超大单笔字符串回复 | 配套文件服务按编码字节限制批次 |
| G037 | P1 | F05-05 | `MusicSourceClient.kt` · 热会话传输或回复错误会重新初始化并再发原操作，存在重复外部请求窗口 | 音乐来源按提交边界禁盲重放 |
| G038 | P1 | F05-06 | `SpeechToTextScreen.kt` · 转写全文直接交给 chooser，阅读选段也先传后截，长文本可能使交接失败 | 分享方交接前校验容量与授权 |
| G039 | P1 | F05-07 | `FFmpegRuntimeService.kt` · 存活 Binder 的终态发送失败仅记日志，等待者无独立完成证据。普通 RemoteException 也会按进程死亡清整代 | FFmpeg 客户端区分单次终态与整代死亡 |
| G040 | P2 | F05-09 | `NodeServiceClient.kt` · 重启等待可能消费旧连接已完成的 deferred，接着过早重发启动 | Node 重启等新连接确认 |
| G041 | P2 | F05-10 | `PerformanceMonitorService.kt` · 覆盖层变更排队，调用方立即读取旧状态停服。旧异步停止也可能终止新 startId | 性能服务按 startId 结算覆盖层 |
| G042 | P2 | F05-11 | `MpvPlayerEngine.kt` · 轨道、章节完整聚合进 onFileLoaded，未见总帧上限，异常媒体可能丢加载回执 | 播放器桥按整帧核算轨道与章节 |

[回逐篇入口](#逐篇入口)

### 波次二

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G043 | P1 | F06-01 | `DataRecoveryViewModel.kt` · 新查询为空、失败或正在运行时可保留上次结果，表头未标来源，可能误导救援判断 | 救援查询显示代际、来源及失败 |
| G044 | P1 | F06-02 | `FileManagerArchivePasswordVaultUi.kt` · 保存或单删成功后若重读异常，界面分别宣称未覆盖、原记录保留 | 密码库分开写入与刷新回执 |
| G045 | P2 | F06-03 | `FileManagerArchiveUi.kt` · 解锁、密码箱、子确认可同时存在，历史清空也在模态抽屉外另挂确认。背景焦点与退场待验 | 归档界面串行模态焦点与返回 |
| G046 | P2 | F06-04 | `ToolPkgDesktopWidgetConfigActivity.kt` · 枚举前已满足无组件提示条件，保存失败直接结束为取消，缺少失败说明 | 桌面组件配置区分枚举、失败与取消 |
| G047 | P2 | F06-05 | `KiyoriPermissionDisclosure.kt` · 首启组头按适用项、行按全目录，设置筛选后组头仍朗读整组统计，没有标明统计范围 | 权限目录统一可见项统计和朗读 |
| G048 | P2 | F06-06 | `MusicDiscoveryUi.kt` · 两处首载主要用色块表达，阅读占位未见显式减弱动效分支 | 音乐与阅读占位具名并响应减弱偏好 |
| G049 | P2 | F06-07 | `FileManagerChrome.kt` · 三个刷新入口对忙态的表达不同，选择条另有仅 40dp 最低布局的取消入口 | 文件工具栏统一忙态与取消热区 |
| G050 | P1 | F07-01 | `BubbleAiMessageComposable.kt` · 减少透明时背景可能被清空，兄弟正文继续继承祖先色，深浅壁纸下存在可读性风险 | 消息气泡成对核验实际前景与背景 |
| G051 | P1 | F07-02 | `QuestionBankSharedUi.kt` · 暗色对错字母、浅色错误题号共三组低于 4.5 | 题库配色复算三组文本对比 |
| G052 | P2 | F07-03 | `AppScaffold.kt` · 内容采样被明确关闭后仍创建内容源并与背景合并，实际成本待测 | 宿主脚手架关闭采样时不建闲置源 |
| G053 | P2 | F07-04 | `WtaTokens.kt` · 工坊声称严格对齐，卡与控件仍为 16/12dp，宿主两者均 14dp | 工坊设计层核对宿主语义令牌 |
| G054 | P2 | F07-05 | `MusicDiscoveryUi.kt` · 歌单卡剪裁、容器和封面重复写 14dp，圆角维护可分叉 | 歌单卡复用圆角来源 |
| G055 | P2 | F07-06 | `VirtualDisplayOverlay.kt` · 两个独立浮窗取系统深浅，用户强制相反主题时与宿主有分歧条件 | 浮窗消费已确认主题 |
| G056 | P1 | F08-01 | `ReaderHostAiChatActivity.kt` · 回跳聊天固定窗口，经典输入缺外层 IME，收键盘时底部也可能与系统导航重合 | 阅读回跳窗口统一承担底部避让 |
| G057 | P1 | F08-02 | `AIChatScreen.kt` · 已留导航高度后 Agent 再平移完整 IME，三键下可能空出一个导航高度 | Agent 输入区扣除已消费导航高度 |
| G058 | P1 | F08-03 | `WebSessionUserscriptEditor.kt` · IME 出现后符号行变成底部操作，当前容器只避顶部 | 脚本编辑器让底部符号行可见 |
| G059 | P1 | F08-04 | `KiyoriDraggableBottomDrawer.kt` · 独立抽屉、主胶囊和分体栏的默认横向几何未并入挖孔，可能影响两端操作 | 抽屉与栏位核对横向安全区 |
| G060 | P2 | F08-05 | `ReadBookController.kt` · R 及以上仍在 controller 后重写旧位掩码，菜单切换时可能重置图标或可见性 | 阅读控制器按 API 单路写系统栏 |
| G061 | P2 | F08-06 | `UIDebuggerViewModel.kt` · 内部尺寸代替实际原点，旋转、分屏、隐藏栏时可能高亮错位，另有悬浮拖拽和虚拟屏同源假设 | 调试器按真实窗口原点映射 |
| G062 | P2 | F08-07 | `DocumentWorkbenchHost.kt` · 窗口颜色写入缺少按系统和窗口类型分层的验收，无法由赋值推断最终背景 | 各窗口区分背景绘制和系统合成 |
| G063 | P2 | F08-08 | `ScreenCaptureActivity.kt` · 旧结果通道 onCreate 无重建区分，回调内延迟工作与旧 Activity 生命周期脱节，需防重复请求和陈旧回执 | 投屏入口用请求身份拒绝旧回执 |
| G064 | P1 | F09-01 | `KiyoriSheetNavigator.kt` · 从搜索结果进详情的退场帧，旧 Browse 仍有机会先清查询 | 详情切换仅栈顶消费返回 |
| G065 | P1 | F09-02 | `AppContent.kt` · 前一页仍能退网页或请求退路由，个别设置页也只看脏态 | 壳路由只使前台处理器生效 |
| G066 | P2 | F09-03 | `MainActivity.kt` · 两套确认计时、提示及不同退出范围 | 主壳单独持有根退出计时 |
| G067 | P1 | F09-04 | `PageKeyEvents.kt` · 旧回执可能被解释成允许回退，迟到回执可能落到新请求 | 工坊页面回执绑定本次请求 |
| G068 | P2 | F09-05 | `BookshelfScreen.kt` · 取消路径在原作用域内做挂起恢复，提交后的取消也可能试图反向动画 | 书架分开取消恢复和提交后清理 |
| G069 | P1 | F09-06 | `ShellWebViewNavigation.kt` · 同一进程不同窗口可能共享退出确认时间或历史步进防重 | 工坊网页壳按窗口隔离计时与步进 |
| G070 | P2 | F09-07 | `BottomWebViewDialog.kt` · 两个独立窗口的分层处理只显式接键盘事件，手势等价性缺证据 | 网页对话框逐层核验手势与实体键 |
| G071 | P1 | F10-01 | `AgentChatInputSection.kt` · 280dp 排队态的模型胶囊无法同时容下固定装饰与名称 | 输入区实测模型名与装饰分配 |
| G072 | P1 | F10-02 | `FileManagerDualPane.kt` · RTL 时首项在右，语义仍称左栏，同步提示与视觉位置可能相反 | 文件双栏按逻辑侧统一提示 |
| G073 | P1 | F10-03 | `DocumentOfficeChrome.kt` · 段落六命令在窄屏分配不足，尾端增加缩进最易受压 | 文档段落六操作均可达 |
| G074 | P1 | F10-04 | `QuestionBankPracticeScreen.kt` · 错题非提交态五项缺少独立 48dp 宽度，已藏、翻题单行承压 | 题库五项分别核对触控矩形 |
| G075 | P1 | F10-05 | `QuestionBankPracticeScreen.kt` · 横屏大字号下，滑动设置与勘误入口可能落在正文可见区外 | 题库短高下保证末项滚达 |
| G076 | P1 | F10-06 | `WebSessionBrowserTopBar.kt` · 搜索引擎三列单行，短高或软键盘下末排缺少滚达路径 | 浏览器搜索选择器容纳键盘和末排 |
| G077 | P1 | F10-07 | `StudioTimelineView.kt` · RTL 条件下片段、针与刻度、拖动的方向可能不一致 | 剪辑时间轴统一绘制与手势方向 |
| G078 | P1 | F10-08 | `MediaStudioScreen.kt` · 横屏宽分支剩余高度小，工具条可能挤尽轨道视口 | 剪辑横屏保留轨道操作高度 |
| G079 | P2 | F10-09 | `FileManagerFittedText.kt` · 窄栏长时间、大小、只读元数据的实际字宽与缩后可读性未闭环 | 文件元数据按真实字宽验收 |
| G080 | P2 | F10-10 | `FileManagerDualPane.kt` · 展开窗口按整块区域平分或按比例分配，未显式排除中间分离带 | 双栏按折叠遮挡区分配 |

[回逐篇入口](#逐篇入口)

### 波次三

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G081 | P1 | F11-01 | `ConversationWorkbench.kt` · 目录操作与移除路径没有独立名称，选择项目时勾号只传达视觉状态 | 项目工作台具名并公开勾选状态 |
| G082 | P1 | F11-02 | `ConversationChangesTab.kt` · 两个缩放按钮缺名，复位只显示百分比，变更跳转按钮彼此过近 | 变更页分离操作热区与缩放语义 |
| G083 | P1 | F11-03 | `PlayerProgressSlider.kt` · 三处播放页共用绘图及拖动，没有可调节范围与动作 | 播放器提供范围与调整动作 |
| G084 | P1 | F11-04 | `DocumentOfficeChrome.kt` · 六种颜色和四档笔宽仅靠图形区分，色块缺名、笔宽预设状态可能重叠 | 文档工具公开颜色与唯一笔宽状态 |
| G085 | P2 | F11-05 | `MarkdownBlock.kt` · 复制图标自身可点且空名，布局约 24dp，入口可达性待验 | 消息复制入口具名并验收热区 |
| G086 | P2 | F11-06 | `KiyoriThemeCustomizationSection.kt` · 有色相与度数，浅色和深色同名，缺少可调节动作 | 主题编辑器区分深浅通道与可调动作 |
| G087 | P2 | F11-07 | `VirtualDisplayHeaderControl.kt` · 行点击与子开关各持操作，可能分成无开关状态的文字和无名开关 | 虚拟屏开关合并语义与动作 |
| G088 | P2 | F11-08 | `ChatHistoryProjectDrawer.kt` · 项目展开、置顶与当前项提示只在图形层，分区标题缺跳转标记 | 历史抽屉公开展开与标题层级 |
| G089 | P1 | F12-01 | `PackageManagerScreen.kt` · 导入与导入后重读共用失败弹窗，可能将已写入说成失败，英文异常和堆栈可直接进入可复制详情 | 包管理区分导入、刷新与脱敏详情 |
| G090 | P1 | F12-02 | `ChatHistoryManager.kt` · 切成员读消息或审计失败被当成空列表，当前会话已有的重试提示在外部视角失效 | 历史切成员区分读取失败和真空 |
| G091 | P1 | F12-03 | `ConversationSquadTab.kt` · 编队事件正文读取失败或仍在等待时可将摘要按“复制正文”复制 | 编队复制动作只提交已读正文 |
| G092 | P1 | F12-04 | `OpenMeteoProvider.kt` · 在线异常随本地命中不同变成无匹配或无标识的部分结果，影响同名城市选择 | 天气搜索区分部分成功和无匹配 |
| G093 | P2 | F12-05 | `PackageManagerScreen.kt` · 首次目录快照失败静默结束等待，脚本列表可能引导用户修改筛选或认为没有包 | 包目录明确首载失败 |
| G094 | P2 | F12-06 | `SpeechToTextScreen.kt` · 麦克风被拒后只给关闭，若系统不再弹窗，继续点录音仍走同一请求 | 录音页按权限结果分流 |
| G095 | P2 | F12-07 | `FileManagerCategoryScreen.kt` · 复制或移动选目录失败仍报零个文件夹，同路径不能就地重读 | 目录选择保留原路径下重试 |
| G096 | P2 | F12-08 | `BubbleConfigViewModel.kt` · 两处气泡目录加载异常均清空样式，管理页甚至显示没有样式 | 气泡目录保留错误态 |
| G097 | P1 | F13-01 | `PlayerSession.kt` · 视频加载准入未检查焦点，小窗看到播放态后才申请，全屏缺显式拔耳机保护，存在短时发声或误恢复窗口 | PlayerSession 在发声前统一焦点准入 |
| G098 | P1 | F13-02 | `AudioPlayService.kt` · 焦点拒绝早退前已取锁，手动续播缺重新申请，临时恢复标志无清除路径 | 阅读有声书服务对称释放锁并校验续播 |
| G099 | P1 | F13-03 | `QueuedTtsPlayback.kt` · 系统暂停可能既不完成当前句也不更新手动暂停态，后续排队请求可能等候 | TTS 队列明确暂停与终结 |
| G100 | P1 | F13-04 | `WebSessionBrowserHost.kt` · 宿主选文和两个悬浮指示器直接走 View，关闭应用触感后仍可调用 | 宿主反馈入口服从总开关 |
| G101 | P1 | F13-05 | `KiyoriReaderChrome.kt` · 阅读收到偏好仍未把总控传到本地反馈与导航位移，独立选择振动偏好不能替代总控 | 阅读桥投影宿主总控 |
| G102 | P2 | F13-06 | `KiyoriMotion.kt` · 配置不变时系统动画倍率可能沿用旧值，影响显式减弱分支 | 动效策略监听倍率失效 |
| G103 | P2 | F13-07 | `WaveVisualizer.kt` · 波形与加载圆点启动独立循环，应用内减弱后仍可能保留装饰运动 | 装饰循环跟随减弱设置 |
| G104 | P2 | F13-08 | `TtsAudioPreview.kt` · 两种试听的焦点与拔耳机策略不同，离页释放不能覆盖在页路由突变 | 试听入口核对焦点及路由变更 |
| G105 | P1 | F14-01 | `BookshelfScreen.kt` · 无键派生闭包捕获首次普通 uiState 和旧 Pager，可能取错搜索分组、编辑摘要和回顶目标 | 书架派生值随状态与 Pager 更新 |
| G106 | P1 | F14-02 | `CanvasMarkdownNodeRenderer.kt` · 布局按内容长度等输入复用，等长变化或样式变化可能沿用旧布局与语义文本 | Markdown 布局键含内容与样式 |
| G107 | P1 | F14-03 | `StudioTimelineView.kt` · 播放头变化触发全轨吸附点去重排序，拖动回调还需核对新旧输入 | 时间轴按轨道修订缓存吸附点 |
| G108 | P1 | F14-04 | `QuestionBankLibraryTab.kt` · 单卡展开全量题号，长题集进入视口时产生与总题量相关的组合和测量 | 题库卡片只组合可见题号 |
| G109 | P2 | F14-05 | `MessageDisplay.kt` · 倒序头插或筛选后序号变更会重置旧行身份，同时有全量中间集合 | 消息列表保持稳定行身份 |
| G110 | P2 | F14-06 | `FileManagerCopyUi.kt` · 按进度物化索引表，结束后多次扫描并在 any 内建集合 | 文件复制界面增量投影进度 |
| G111 | P2 | F14-07 | `UpstreamModelPickerSheet.kt` · 未启用只看选中时，勾选仍可使非空查询重算，行按位置 | 模型选择器限定过滤依赖与行键 |
| G112 | P2 | F14-08 | `CanvasMarkdownNodeRenderer.kt` · 列表节点布局缓存未命中时重复构造固定 Regex | Markdown 列表复用固定表达式 |
| G113 | P1 | F15-01 | `AIChatScreen.kt` · 主页面隐藏后计时器仍可确认提示，队首有提前出队风险 | 聊天可见期才能确认提示 |
| G114 | P1 | F15-02 | `ChatViewModel.kt` · 审计标题观察常驻，详情增量任务只看面板和对话，隐藏期间仍可能读库、聚合 | 聊天审计聚合随面板可见性停采 |
| G115 | P2 | F15-03 | `CustomEmojiViewModel.kt` · 分类流被自身长期订阅，切换目标可在设置不可见时触发初始化 | 表情分类仅按活跃需求观察 |
| G116 | P2 | F15-04 | `UnifiedMarketScreen.kt` · 邻页列表和安装进度观察在非活动页仍可能存活 | 市场分页限制非活动订阅 |
| G117 | P2 | F15-05 | `AppNavigation.kt` · STATS 页三条观察采用两种停止策略，宿主停止后统计和健康查询仍可被失效通知唤起 | 统计页统一生命周期门槛 |
| G118 | P2 | F15-06 | `ReaderAudioDownloadSheet.kt` · 下载面板仍打开时，进度变化可能带动后台列表重查 | 阅读下载面板停显时停止重查 |

[回逐篇入口](#逐篇入口)

### 波次四

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G119 | P1 | F16-01 | `OpenAISttProvider.kt` · stopRecordingInternal 吞掉等待端取消，可能与尚未退出的录音任务并发关闭流。stopRecognition 还能将取消投影为 ERROR | 录音提供方先等任务退出再唯一关流 |
| G120 | P1 | F16-02 | `NodeServiceClient.kt` · 启动中外部取消可跳过 pending 清理，未取得端口时又用 GlobalScope 异步发无身份停止，可能停止下一次预览 | Node 启动取消只回收原请求 |
| G121 | P1 | F16-03、F43-09 | `AntigravityRuntimeConnector.kt` · 配套同步开通越过绑定时限，获准后取消、迟到或包装失败可失去通道接管者 | 宿主连接器按申请一次移交，迟到与半构造均关闭。同一开通交接，双引擎各验截止，Antigravity 加验适配构造 |
| G122 | P2 | F16-04 | `SearchViewModel.kt` · 搜索范围在独立 IO 协程中登记，清理 ViewModel 后旧提交仍可排到新提交之后 | 搜索偏好按最新提交生效 |
| G123 | P2 | F16-05 | `DispatchersMonitor.kt` · 三个独立探针共用普通根 Job，单个未处理失败能取消同组，超时未撤销落选任务 | 探针隔离失败并取消落选任务 |
| G124 | P2 | F16-06 | `WebViewActivity.kt` · 窗口计时和插件加载脱离组合，旧任务可能在窗口或表面失效后继续持有引用和回写 | 工坊任务随窗口与表面释放 |
| G125 | P1 | F17-01 | `DocumentPrintAdapter.kt` · 打印入口与系统回调同步读写、分页、逐页等引擎 | 打印适配器异步分页并响应取消 |
| G126 | P1 | F17-02 | `ToolPkgComposeDslWebView.kt` · 导航等单线程任务，反向调用主线程时可能互等至超时 | 工具网页桥拆除跨线程同步环 |
| G127 | P1 | F17-03 | `ReadAloud.kt` · 重选朗读管线可能等 Binder 或多轮 Room 查询 | 朗读切换在主线程外等服务与库 |
| G128 | P1 | F17-04 | `ReplaceRuleScreen.kt` · 七个界面接收文件后同步读至 EOF | 阅读导入将七处读取移出界面 |
| G129 | P1 | F17-05 | `AttachmentViewerDialog.kt` · 打开音视频附件在主线程取池锁，热命中触碰文件时间，冷命中全读后才限流 | 附件池限制全读并缩短锁内路径 |
| G130 | P1 | F17-06 | `ContextExtensions.kt` · 重启前主线程轮询等待，超时与写入失败无法辨识 | 重启入口等待明确持久化结果 |
| G131 | P2 | F17-07 | `ToolPkgDesktopWidgetHost.kt` · 配置点击同步 commit，结束后有条件同步刷新 | 组件配置异步确认提交后刷新 |
| G132 | P2 | F17-08 | `KiyoriNetworkProxyManager.kt` · 预热未完成时页面可能抢占构造或等锁 | 代理管理器串行异步预热 |
| G133 | P2 | F17-09 | `ConversationDetailsScreen.kt` · 可见事件组装 JSON，展开重新解析美化 | 审计详情按需解析并复用结果 |
| G134 | P2 | F17-10 | `CreateHtmlAppScreen.kt` · 编辑点击同步探测、取样与读取文本，失败可打开空编辑内容 | 工坊编辑异步读且保留失败 |
| G135 | P1 | F18-01 | `CharacterGroupCardManager.kt` · 小图展示、头像合成和彩码处理可先分配完整源图，多张或多候选并存 | 合成入口按目标像素采样 |
| G136 | P1 | F18-02 | `CastAvatarCache.kt` · 两个 LRU 预算实际按条目，头像全解后中裁，胶囊底图采样上限有偏差 | 头像缓存按存活字节计费 |
| G137 | P1 | F18-03 | `JsNativeInterfaceDelegates.kt` · 读入或创建图前缺少本地像素总账，完整裁切可能共用对象，按单 ID 回收会影响其他消费者 | 脚本图像句柄按真实底图核算与释放 |
| G138 | P2 | F18-04 | `BitmapUtils.kt` · assets 同变量二次打开，第二条流无确定性关闭 | 资源解码逐流关闭 |
| G139 | P2 | F18-05 | `ShizukuAuthorizer.kt` · 结果未回时页面闭包留在共享等待列表，离场后仍可能提交过期配置 | Shizuku 授权撤销离场回调 |
| G140 | P2 | F18-06 | `KiyoriApplication.kt` · 主进程仅显式清两个池，前台较低等级和可重建预览未形成分级路径 | 宿主按内存压力分档清池 |
| G141 | P2 | F18-07 | `WebToAppRuntime.kt` · 嵌入委托可见 attach 和 onCreate，未见应用级内存事件等价转发，非 WebView 页面可能漏清理 | 工坊接线转发应用内存事件 |
| G142 | P1 | F18-08 | `StandardFileSystemTools.kt` · 文件 OCR、高质量 URI 和选图扫码能在内容分析前解完整图，扫码还持有整份编码字节 | 文件识别入口先限像素再解码 |
| G143 | P1 | F19-01 | `PlayerDanmakuSettingsUi.kt` · 未提交 AppSecret 可能进入恢复状态 | 弹幕设置排除未提交秘密 |
| G144 | P1 | F19-02 | `ThemeSettingsChatTab.kt` · 系统选择器返回时可能丢失 AI 气泡、全局头像或字体的真实目标，回调若复投可写错偏好 | 外观选择器恢复目标身份 |
| G145 | P1 | F19-03 | `KiyoriApp.kt` · Shell 已恢复，但 AI 深层条目及工具来源可能断开，Back 或子页恢复缺少依据 | Shell 保存深层路由与来源 |
| G146 | P1 | F19-04 | `MessageProcessingDelegate.kt` · 未发送的多对话输入只保留在内存，进程回收后无法从该映射找回 | 对话草稿按会话隔离恢复 |
| G147 | P1 | F19-05 | `WorkflowDetailScreen.kt` · 节点参数与编辑入口随组合销毁，重载已保存节点无法还原未提交修改 | 工作流区分未提交编辑与已存节点 |
| G148 | P1 | F19-06 | `EditMemoryDialog.kt` · 正文、提问和追问按长度占用保存预算，恢复时编辑入口还可能缺席 | 记忆编辑限制保存体积并恢复入口 |
| G149 | P2 | F19-07 | `FileManagerSessionStore.kt` · 最后一个租用者离开到新宿主接入之间存在会话中断窗口，双栏位置与过滤可能回到默认 | 文件会话区分重建与末次离场 |
| G150 | P2 | F19-08 | `ChatHistorySelector.kt` · 最近对话引擎筛选重置，原列表位置可能投向其他记录 | 历史筛选与列表锚点共同恢复 |
| G151 | P2 | F19-09 | `HomeScreen.kt` · 工坊搜索框可能恢复为展开，但查询已重置 | 工坊搜索态与查询共同恢复 |
| G152 | P1 | F20-01 | `KiyoriTtsRelayForegroundService.kt` · dataSync 中转缺超时回调，空 Intent 恢复未绑定已确认配置 | TTS 中转按类型超时并校验启动配置 |
| G153 | P1 | F20-02 | `AgentService.kt` · 工坊 Agent 与构建服务的 dataSync 缺超时退出，提升被拒仍继续，空闲绑定可持续占用预算 | 工坊服务按提升结果和预算停服 |
| G154 | P1 | F20-03 | `AIForegroundService.kt` · 麦克风提升返回失败后仍可走到识别，两次类型组合不同 | AI 服务仅在麦克风提升确认后录音 |
| G155 | P1 | F20-04 | `ScreenCaptureActivity.kt` · 提升失败只记错，等待超时仍尝试获取投屏 | 投屏入口等提升成功再取授权 |
| G156 | P1 | F20-05 | `BackgroundRunService.kt` · 提升被拒仍可能重排唤醒，WebSocket 通知停止与既有闹钟清理不同步 | 后台运行服务按终止结果撤销唤醒 |
| G157 | P1 | F20-06 | `AgentService.kt` · 旧回合 finally 无条件释放服务共享锁，可提前结束新任务保护 | 工坊 Agent 按回合释放锁 |
| G158 | P2 | F20-07 | `BluetoothSessionManager.kt` · 取消发现异常可跳过反注册，非导出接收特权发端待验 | 蓝牙发现确保注销并验收发送方 |
| G159 | P2 | F20-08 | `BookSourceCheckService.kt` · 无参锁的 finally 先发布通知，通知异常可中断放锁和停服 | 书源检查隔离通知与锁清理 |
| G160 | P2 | F20-09 | `ReaderDesign.kt` · 注册成功前提交已注册位，失败可能失去后续观察或错误注销 | 阅读设计监听按注册结果记账 |

[回逐篇入口](#逐篇入口)

### 波次五

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G161 | P1 | F21-01 | `AppDatabase.kt` · 新关联表先指向旧项目表再删除旧父表，外键启用时存在级联清空关联的条件风险 | 主库迁移先证明父子引用保全 |
| G162 | P1 | F21-02 | `AppDatabase.kt` · 主库无导出快照，5 条边共 10 处空捕获，难以区分重复列和真实失败，旧列 SQL 默认值缺对照 | 主库逐边校验 schema、默认值与异常 |
| G163 | P1 | F21-03 | `AppDatabase.kt` · 早期回退授权、16 缺边，现有测试从 50 开始且漏生产手工边 | 阅读库复演早期版本与所有手工边 |
| G164 | P1 | F21-04 | `BookController.kt` · 删除旧目录、插入新目录分开提交，写入失败可留下空目录或错配的书籍元数据 | 阅读目录与书籍元数据单事务 |
| G165 | P1 | F21-05 | `MainViewModel.kt` · 分类解绑后删分类失败可丢失原归属，普通类注解未提供原子性 | 工坊分类解绑与删除同事务 |
| G166 | P2 | F21-06 | `ConversationAuditRepository.kt` · 分支逐事件再逐引用读元数据，项目级联逐成员和后代复查 | 审计仓库批量读取且保持分支边界 |
| G167 | P2 | F21-07 | `BookshelfManageScreenViewModel.kt` · 可见书逐本读取再分两次做章节计数 | 书架聚合章节计数 |
| G168 | P2 | F21-08 | `MessageDao.kt` · 部分聚合排序只对齐前缀，缺目标数据分布和执行计划证据 | 消息 DAO 据查询计划决定索引 |
| G169 | P1 | F22-01 | `MemoryRepository.kt` · 只为更新索引路径写回整条旧文档，可能撤销后来的归档 | 记忆仓库限字段、带修订更新 |
| G170 | P1 | F22-02 | `MemoryRepository.kt` · 等待期间换同维模型，查询向量和索引可能来自不同模型 | 记忆检索冻结模型身份 |
| G171 | P1 | F22-03 | `ObjectBox.kt` · 已构造的仓库保留关闭前的五个 Box，正常回滚后仍可能调用旧句柄 | 对象库重开后禁止使用旧句柄 |
| G172 | P1 | F22-04 | `QuestionBankDatabase.kt` · 改名间进程退出后可能新建空库，后续替换还会删掉旧备份 | 题库替换按代际日志恢复 |
| G173 | P1 | F22-05 | `QuestionBankDatabase.kt` · 两种改名在相反方向留下跨库半提交窗口 | 题库跨库改名共同确认 |
| G174 | P1 | F22-06 | `QuestionBankWorkspace.kt` · 维护返回后取消清理仍可能同步矩阵、覆盖指针和清理旧代 | 题库向量维护以代际封口 |
| G175 | P2 | F22-07 | `QuestionBankDatabase.kt` · 同数量错位或游标前缺洞会被判为就绪或反复待建 | 题库 FTS 对账实际行身份 |
| G176 | P2 | F22-08 | `MemoryRepository.kt` · 全候选、全清单与锁内长操作推高堆和等待成本 | 记忆查询分批并缩短持锁 |
| G177 | P2 | F22-09 | `QuestionBankDatabase.kt` · 获取中途失败、脱附失败或终态同步失败时资源所有权不清 | 题库维护逐阶段归还资源 |
| G178 | P1 | F23-01 | `EnvPreferences.kt` · 已保存的天气 Key 具备进入系统迁移和默认公开快照的条件，旧 HTTP 令牌另有迁移前窗口 | 备份策略按凭据用途排除并兼顾旧迁移 |
| G179 | P1 | F23-02 | `RoomDatabaseRestoreManager.kt` · 主库换入后映射失效无共同成功条件，旧本机绑定可能仍通过代际检查 | 主库恢复同时验证本机映射失效 |
| G180 | P1 | F23-03 | `DataMaintenanceCoordinator.kt` · 自愈先用副本覆盖再验摘要，坏副本可能破坏仍完好的原代 | 自愈在覆盖前验证副本 |
| G181 | P1 | F23-04 | `AnimeRepository.kt` · 资料与工程写入只有域内锁，同进程恢复后旧内存仍可能覆盖新文件 | 恢复协调器封住域内旧代写入 |
| G182 | P1 | F23-05 | `RawSnapshotBackupManager.kt` · 题库双库采集、关闭缺少成功确认，单文件体检难以识别混代 | 题库冻结两库同代并确认关闭 |
| G183 | P2 | F23-06 | `AnimeSync.kt` · 本机加密凭据可进入三个系统规则覆盖范围和原始快照，换机可用性及本机覆盖待验 | 系统迁移与本机快照分别验证密文边界 |
| G184 | P2 | F23-07 | `RawSnapshotBackupManager.kt` · 解包计数并非可应用条目数，模型开关和控制文件未纳入统一受理计划 | 恢复计划先核可应用条目 |
| G185 | P1 | F24-01 | `KiyoriDataCleanup.kt` · 手动缓存清理可删除仍在租期内的附件和子进程文件，部分失败仍显示已清理 | 清理器只删无租约对象并报告部分失败 |
| G186 | P1 | F24-02 | `WebChatUploadQuotaStore.kt` · 重建对账可能把合法 .tmp 后缀附件当临时旁车，过期删除失败也可能漏计 | 上传账本依身份区分附件与旁车 |
| G187 | P1 | F24-03 | `BrowserDownloadSupport.kt` · 分片删除失败后任务仍可能消失，完成后也可能失去分片索引 | 下载器确认删片再移除索引 |
| G188 | P1 | F24-04 | `ACache.kt` · 读取缓存写满时驱逐循环可能无进展，删除失败仍能冲减字节 | 阅读缓存按实际回收推进驱逐 |
| G189 | P2 | F24-05 | `KiyoriLogger.kt` · 长运行或连续保留崩溃证据时，应用日志持续追加，未见持久字节上限 | 日志按字节轮转并保留恢复证据 |
| G190 | P2 | F24-06 | `MediaSmartAnalyzer.kt` · 语音及剪辑暂存骤停后缺少可证明安全的定向回收，单件预算无法约束并存副本 | 媒体暂存按任务租约与总量回收 |
| G191 | P2 | F24-07 | `KiyoriApplication.kt` · 共享根清理抛错会阻断内部根，异步扫描也未区分本次启动的新文件 | 启动清理隔离目录故障及新文件 |
| G192 | P1 | F25-01 | `ChatGptPlanTransport.kt` · 计划推理与题库向量请求在构造链上缺模块路由，内嵌规则可能未落实 | 代理管理器覆盖计划推理和题库请求 |
| G193 | P1 | F25-02 | `OidcSignatures.kt` · 初始化失败或桥查询无结果可能变为默认网络决策 | 代理桥区分缺决策与合法直连 |
| G194 | P1 | F25-03 | `StandardHttpTools.kt` · 自定义凭据与跳转策略分散，缺统一逐跳约束 | HTTP 工具逐跳校验凭据适用范围 |
| G195 | P1 | F25-04 | `FaviconFetcher.kt` · 上游 5 文件 7 处非成功响应未明确释放，可能占用连接 | 上游消费点逐个关闭非成功响应 |
| G196 | P1 | F25-05 | `OkHttpUtils.kt` · 回调交付竞态或阻塞读缺取消衔接，可能延迟回收、继续传输 | 网络适配层衔接取消与关闭 |
| G197 | P2 | F25-06 | `StandardHttpTools.kt` · 三个操作级 Builder 重建默认池与调度器，实际成本待测 | HTTP 工具实测同策略连接池复用 |
| G198 | P2 | F25-07 | `HttpHelper.kt` · 代理派生客户端按输入驻留，无显式容量上限 | 阅读客户端限定派生池驻留 |

[回逐篇入口](#逐篇入口)

### 波次六

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G199 | P1 | F26-01 | `SampleSharedPackManager.kt` · 新摘要触发先删旧再下载，断网可能失去原有可用包。无清单时任一文件即可被当作缓存 | 共享包管理器核验新代再替换 |
| G200 | P1 | F26-02 | `SampleProjectExtractor.kt` · 子文件复制失败可能仍写版本并返回成功，冻结版本下前端旧缓存还可能掩盖资源更新 | 示例解包核对完整性和资源修订 |
| G201 | P2 | F26-03 | `source-patches.json` · 三语言完全相同的锁文件逐路径装配，存在单份存储、本地恢复三路径的候选。直接少发路径会丢失依赖锁 | 工坊按原三路径验证本地还原 |
| G202 | P2 | F26-04 | `WebSessionSearchEngine.kt` · 找到 10 张通过资源 ID 读取的优先试验图，合计 56,206 B。格式或包内净差未经验证 | 搜索图标逐图做视觉与签后净差对照 |
| G203 | P2 | F26-05 | `CustomEmojiRepository.kt` · 同表情双分类、双目录 toon 纹理不能按摘要直接消除。表情转码还影响新副本后缀 | 表情与原生纹理按消费者保留路径 |
| G204 | P2 | F26-06 | `build.gradle.kts` · 源码、生成物、壳、传递依赖和配套包分属不同装配面，目录榜会漏算 native 或重复记账 | 包审计分装配面归因 |
| G205 | P2 | F26-07 | `build.gradle.kts` · 构建注释约 125.6 MiB，七项合计 141,346,210 B，约 134.8 MiB。引用注释可能错误估算可外置容量 | 构建容量按同身份实包重算 |
| G206 | P1 | F27-01 | `quickjs_jni.cpp` · 按名回调和 Pair 访问器不在现有 DEX 清单内。优化后若丢失，可能阻断脚本创建、流式生成或历史处理 | 宿主收缩审计按名回调和访问器 |
| G207 | P1 | F27-02 | `node_bridge.cpp` · 工坊源码进入宿主，独立壳回调规则不随之传递，存在 Node 输出中断风险 | 工坊宿主单验 Node 回调存活 |
| G208 | P1 | F27-03 | `Converters.kt` · 持久化字段依赖 Gson 反射，宿主缺少对应显式字段规则。跨收缩构建可能将旧值视作缺省 | 宿主保护反射字段并回读旧记录 |
| G209 | P2 | F27-04 | `proguard-rules.pro` · 双星抑制覆盖直接用到的库，影响缺类诊断。未证实缺失 | 收缩诊断逐项缩小抑制范围 |
| G210 | P2 | F27-05 | `proguard-rules.pro` · 旧名称、局部反射与跨库规则混合，难判断真实保留原因 | 规则维护追溯实际保留原因 |
| G211 | P2 | F27-06 | `libs.versions.toml` · 同一 implementation 内 bundle 已含 coroutines-android 又单列一次，增加维护成本 | 版本目录去除同配置重复声明 |
| G212 | P2 | F27-07 | `build.gradle.kts` · 小库与宿主有缺少直接消费证据的声明，另有代码靠传递图获得类型。只看导入会误删或掩盖隐式依赖 | 依赖按消费图证明后才调整 |
| G213 | P1 | F28-01 | `MessageProcessingDelegate.kt` · 普通最终消息写失败后仍可发完成通知且最终消息回执为空 | 普通回合持久化确认后发布完成 |
| G214 | P1 | F28-02 | `ExternalEngineTurnRunner.kt` · 外部回合的目标登记时机与终态待交付队列均未闭合，冲突保护和重启恢复受限 | 外部回合登记与终态交接可恢复 |
| G215 | P1 | F28-03 | `MessageProcessingDelegate.kt` · 取消超时放行后旧执行器仍可能改新轮状态、清审批，未知取消可显示空闲 | 聊天取消按轮拒旧并保留未知 |
| G216 | P2 | F28-04 | `ExternalEngineTurnRunner.kt` · 新轮无用量事件时可将前轮计数写给新消息并刷新旧样本时间 | 外部用量绑定本轮事件 |
| G217 | P2 | F28-05 | `OpenAIProvider.kt` · 重复工具参数帧被投影丢弃后仍推进估算及回调 | 模型事件去重与估算同一判断 |
| G218 | P2 | F28-06 | `ConversationExecution.kt` · 契约中的一次性确认测试覆盖另一条写入路径，不能为实际点选和分支背书 | 执行确认测试覆盖真实点选与分支 |
| G219 | P1 | F29-01 | `SubagentRuntimeCoordinator.kt` · 用户直接续聊在预算变更后可能整轮沿用旧步数、Token、超时与循环限制 | 子智能体续聊重取本轮冻结预算 |
| G220 | P1 | F29-02 | `SubagentRuntimeCoordinator.kt` · 编排事件写失败被折为空值，父链可能未呈现记录中断 | 编排器显式报告审计断点 |
| G221 | P1 | F29-03 | `ConversationAuditRepository.kt` · 晚修订旧消息可能把分支点之后其他消息的事件与正文带进分支 | 审计分支以消息边界筛事件 |
| G222 | P2 | F29-04 | `ConversationPlanStore.kt` · 同一暂停目标采纳全完成清单时，推断的完成状态覆盖暂停 | 计划仓库保留显式暂停 |
| G223 | P2 | F29-05 | `NativePlanModePlugin.kt` · 离开组合取消保存或启动等待，重入同一卡片可能一直显示忙碌 | 计划卡片清理取消等待 |
| G224 | P2 | F29-06 | `ConversationChangesTab.kt` · 工作区切换后若确认框仍在组合，旧文件选择可能与新工作区配对 | 工作区确认绑定原目录身份 |
| G225 | P1 | F30-01 | `BrowserWebViewSupport.kt` · 关闭后旧元素规则结果仍可能通过字段校验，访问已销毁的 WebView | 浏览器规则发布前确认视图存活 |
| G226 | P1 | F30-02 | `BrowserDownloadSupport.kt` · 合并期间仍能请求停止，后续发布可直接写完成 | 下载发布与停止单点仲裁 |
| G227 | P1 | F30-03 | `WebViewHandler.kt` · 渲染退出时底层直接销毁，上层预览引用及选择器未同步失效，可能再操作退役视图 | 预览 owner 退役引用并结算选择器 |
| G228 | P2 | F30-04 | `BrowserWebViewSupport.kt` · 弹窗解析器渲染退出先调用通用销毁，再由 finish 再次停止和销毁 | 弹窗解析器统一一次销毁 |
| G229 | P2 | F30-05 | `WebViewConfig.kt` · 临时窗口交接后，正常转发、无有效 transport 和超时缺少明确释放 | 令牌页临时窗口逐出口释放 |
| G230 | P2 | F30-06 | `BrowserWebViewSupport.kt` · 动态页面可持续保留已移除的 Hiker 命中节点，直到规则重装或文档退出 | 浏览器规则清理失联节点 |
| G231 | P2 | F30-07 | `BrowserWebViewSupport.kt` · Profile 绑定以后的配置和挂接失败缺少统一的发布前回收 | 浏览器发布前失败释放 Profile 绑定 |

[回逐篇入口](#逐篇入口)

### 波次七

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G232 | P1 | F31-01 | `PlayerSession.kt` · 小窗正在连接时恢复全屏可丢失原生回执的接收对象 | 播放会话保留在途连接回执接收者 |
| G233 | P1 | F31-02 | `PlayerSession.kt` · 视频抢占正在解析的新曲时，旧曲位置可写入新曲快照 | 音乐快照按歌曲身份写进度 |
| G234 | P1 | F31-03 | `MediaAiCopilotEngine.kt` · 混合计划先提交同步部分，异步结果可覆盖人工编辑或被误报为已执行 | 剪辑协同以修订确认整份计划 |
| G235 | P1 | F31-04 | `MediaStudioWorkspace.kt` · 调度前取消可留下永久活跃状态和未完成的工具等待者，发布附近也可能丢失真实结果 | 剪辑工作区取消也要唯一终结 |
| G236 | P1 | F31-05 | `MediaExportEngine.kt` · 探测缺失仍发布为成功，成品验证可能只剩非空 | 媒体导出发布前核验探测结果 |
| G237 | P2 | F31-06 | `StudioPreviewStage.kt` · 稳定工程的播放循环和预览选择重复创建完整时间轴 | 预览按工程修订复用时间轴 |
| G238 | P1 | F31-07 | `ImageEditorViewModel.kt` · 丢弃已自动保存的编辑时可能还原失败，重建后还可能误删已有草稿 | 图片编辑区分已有草稿与本次自动保存 |
| G239 | P1 | F31-08 | `ImageDraftStore.kt` · 第二实例基于旧内容生成更大序号，仍可覆盖先完成的修改 | 草稿存储按原代际比较后提交 |
| G240 | P1 | F31-09 | `ImageRenderPlan.kt` · 隐私图层按一个附加缓冲估算，实际遮罩、整图数组及模糊块可同时存活 | 图像渲染按峰值同时存活核算 |
| G241 | P2 | F31-10 | `RealSrRunner.kt` · 超分倍率超限前可能已全图解码，多实例还可在模型租约外并行拆分与合成 | 超分先限尺寸并约束并发峰值 |
| G242 | P2 | F32-01 | `FileManagerViewModel.kt` · SAF 目录在浏览成功后可显示新建可用，明确拒绝发生在提交链 | 文件入口按真实 SAF 写能力投影 |
| G243 | P1 | F32-02 | `LocalFileRecycleBin.kt` · 异常后无法确认 payload 是否存在时也可能先删恢复清单，失去原路径 | 回收站保留未确认载荷的恢复清单 |
| G244 | P1 | F32-03 | `DocumentWorkspace.kt` · 切换期间取消等待旧引擎关闭，可先解除 busy，原文档仍被选中而引擎已关闭 | 文档切换确认引擎归属后解忙 |
| G245 | P2 | F32-04 | `DocumentNovelTypesetting.kt` · 同段多个偏差行各触发 12 次整段测量，窄屏改字号可能放大同步排版成本 | 小说排版复用段落测量 |
| G246 | P1 | F32-05 | `StandardQuestionBankTools.kt` · 复盘只看所读会话，讲题参考材料也未统一排除活动测试交集 | 题库工具统一排除活动测试交集 |
| G247 | P1 | F32-06 | `QuestionBankWorkspace.kt` · 并发检索可倒序发布，旧成功或错误覆盖最新结果、忙态 | 题库检索只接收最新代 |
| G248 | P1 | F32-07 | `WeatherRepository.kt` · 配置成组写、分键读，跨更新可能混用两次配置。AI 晚回可再填已清查询缓存 | 天气仓库按同版配置读写缓存 |
| G249 | P1 | F32-08 | `SpeechToTextScreen.kt` · 权限往返仅比对 ID，同 ID 编辑后可能按未确认的新配置启动 | 语音授权返回时复核配置修订 |
| G250 | P2 | F32-09 | `SpeechToTextViewModel.kt` · 取消中仍算 busy，结束、预览与进度回调可能覆盖取消展示 | 转写任务拒绝取消后的旧投影 |
| G251 | P1 | F32-10 | `PerformanceMonitor.kt` · 自动封口失败后错误会被已保存提示覆盖，记录实际可能仍中断 | 性能记录以封口结果为准 |
| G252 | P2 | F32-11 | `PerformanceMonitor.kt` · 主线程逐点重算窗口，周期只减探针耗时，追加和聚合时间叠加 | 性能监控按实际周期增量聚合 |
| G253 | P1 | F33-01 | `KiyoriAccountRepository.kt` · 删除失败仍发布已退出，且异常跳过后续远端注销，重启可能再读旧记录 | 账号仓库分列本机清除与远端注销 |
| G254 | P2 | F33-02 | `BilibiliLoginController.kt` · 只在三秒等待前校验截止，临界处可能多发一次轮询并受理迟到结果 | 登录轮询收发两端复验截止 |
| G255 | P2 | F33-03 | `NativeScreenControlPlugin.kt` · 启动读、乐观写及取消未共用提交条件，菜单或提示词可能与持久偏好不同步 | 控屏插件串行确认偏好提交 |
| G256 | P1 | F33-04 | `VirtualDisplayRegistry.kt` · 自动驱逐及回收丢弃释放布尔回执，三屏登记不能证明三屏实体已收敛 | 虚拟屏注册表确认实体释放 |
| G257 | P1 | F33-05 | `HostedShowerSession.kt` · 输入法恢复未获确认仍进入普通待命流程，可能过早开放复用 | 控屏会话确认输入法恢复再复用 |
| G258 | P1 | F33-06 | `AnimeRuleEngine.kt` · 选集验证完成后调用搜索解析器，可能覆盖搜索列表且不恢复线路 | 番剧规则按操作隔离解析结果 |
| G259 | P1 | F33-07 | `AnimeRuleEngine.kt` · 动态模式仅做语法编译，匹配整段正文缺独立计算预算，复杂规则可能拖慢同批来源 | 番剧规则约束单源计算预算 |
| G260 | P2 | F33-08 | `BangumiApi.kt` · 两端对 HTTP 限流提示不一致，未消费等待指示，手动重试可能再次立即请求 | 来源服务统一限流等待语义 |
| G261 | P2 | F33-09 | `KiyoriAccountRepository.kt` · 网络异常按 verified 非空发布离线有效，刷新过程中到期的票据可能暂时显示有效 | 权益仓库在发布时复核有效期 |
| G262 | P1 | F34-01 | `WorkflowScheduler.kt` · 排程可接受错误日期或忽略尾部，保存成功不保证排程受理 | 工作流严格解析完整日期 |
| G263 | P1 | F34-02 | `DataMaintenanceCoordinator.kt` · 墙钟回拨延长禁止写入窗口，前拨可能提前中止 | 维护协调器以单调时钟限定排空 |
| G264 | P1 | F34-03 | `KiyoriMihomoRuntime.kt` · 核心探活可提前报错并停进程，或远超预算 | 代理核心以单调时钟计探活 |
| G265 | P1 | F34-04 | `ImportBookshelfUseCase.kt` · 书架项类型延迟失败可能留下部分写入，部分非法项会跳过后报成功 | 书架导入先验证整批输入 |
| G266 | P1 | F34-05 | `ImportOldData.kt` · 旧书源缺内层分隔符可中断整批转换，恢复路径亦复用 | 旧书源转换逐项校验结构 |
| G267 | P2 | F34-06 | `FileAssociationActivity.kt` · 树目录和输出流空值落入泛化错误，目录失效与写入失败混淆 | 文件关联按失败阶段报错 |
| G268 | P2 | F34-07 | `DoubaoAsrClient.kt` · 同一凭据下回拨可使网页参数负龄命中 | 语音参数缓存拒负龄命中 |
| G269 | P2 | F34-08 | `Debug.kt` · 把耗时当日期，受时区偏移、整小时回绕和调时影响 | 调试耗时按时长显示 |
| G270 | P2 | F34-09 | `ProjectFileManager.kt` · 文件面板和工具共用可变格式器，跨线程并发及区域切换有条件风险 | 文件格式器隔离线程与区域 |
| G271 | P1 | F35-01 | `HttpHelper.kt` · 阅读共享客户端没有保留平台证书及主机名校验默认值，TLS 一致性需优先修复 | 阅读客户端恢复平台信任与主机名验证 |
| G272 | P1 | F35-02 | `MemoryDocumentsProvider.kt` · 文档标识重复进入系统日志和应用日志，重命名带显示名 | 记忆提供方两条日志链均去标识 |
| G273 | P1 | F35-03 | `UmdReader.java` · 书籍元数据、模型配置可在解析或配置时原样输出 | 阅读解析与模型配置限诊断字段 |
| G274 | P2 | F35-04 | `ContextExtensions.kt` · 四个通知帮助函数按版本统一决定可变性，缺少调用用途区分 | 通知按具体用途限制可变性 |
| G275 | P2 | F35-05 | `KiyoriMainIntentDecoder.kt` · 分享单项、列表和旧系统读取缺少统一的类型及 URI 适用性契约，单项另记录完整 URI | 分享解码统一类型、URI 与脱敏 |
| G276 | P2 | F35-06 | `build.gradle.kts` · 启动图标检查不足以解释各来源导出变化，容易误删系统设置入口或漏审合并差异 | 清单审查按变体追溯导出来源 |
| G277 | P2 | F35-07 | `network_security_config.xml` · 基础策略允许明文，仅靠 XML 不能区别环回、用户来源与受控服务 | 网络策略逐用途核验明文例外 |
| G278 | P2 | F35-08 | `build.gradle.kts` · 变体名称不足以判断签名身份，可能混淆配套权限、模板与导出签名 | 签名审计核实成品证书和权限配对 |

[回逐篇入口](#逐篇入口)

### 波次八

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G279 | P1 | F36-01 | `strings_onboarding_redesign.xml` · 115 个首启键均无非中文文本，影响选择、授权和跳过 | 首启资源逐键核语言覆盖 |
| G280 | P1 | F36-02 | `strings_subagent.xml` · 常规缺口扣除旧 17 键后仍有 757 键跨五语缺失，含审批结果与工具操作 | 多语资源按审批等语义补齐 |
| G281 | P1 | F36-03 | `QuestionBankManageSubPages.kt` · 题库暂停和取消清除、剪辑与图片编辑控制直接显示中文 | 题库、剪辑、图片控制使用本地化资源 |
| G282 | P1 | F36-04 | `BuildApkScreen.kt` · 工坊本地替换页把构建取消与后台继续写死在中文分支 | 工坊替换页补取消与后台提示 |
| G283 | P1 | F36-05 | `BookExportScreen.kt` · 导出筛选、插图与选项在已切换的阅读 Context 下仍固定中文 | 阅读导出按实际 Context 取资源 |
| G284 | P2 | F36-06 | `ImageGenerationPickers.kt` · 已有多语资源未覆盖安装模型选择器的空态与忙碌说明 | 模型选择器补空忙提示 |
| G285 | P2 | F36-07 | `strings.xml` · 普通格式串在数量为 1 时仍使用复数 | 英文数量按真实计数选形态 |
| G286 | P2 | F36-08 | `WorkflowListScreen.kt` · 双按钮同排会挤占选择数量宽度，长语种读不全待实测 | 工作流操作行验长语种可读性 |
| G287 | P1 | F37-01 | `pr-check.yml` · 基线校验和新增 error 已有约束，新增 warning 缺逐实例拒绝条件 | Lint 准入比较候选新增实例 |
| G288 | P1 | F37-02 | `normalize_lint_baseline.py` · 457 条落在重复签名中，迁移和等量换点可能掩盖遗漏 | 基线归一保留重复次数及坐标证据 |
| G289 | P1 | F37-03 | `network_security_config.xml` · 边界类记录需重建用途及控制证据，旧坐标不足以签批 | 安全诊断逐项说明用途与控制 |
| G290 | P1 | F37-04 | `UIDebuggerViewModel.kt` · 57 条静态引用和 Context 提示不能套用统一泄漏结论 | 静态持有逐项证明生命周期 |
| G291 | P1 | F37-05 | `lint.xml` · 上游翻译豁免覆盖同模块自有资源，宿主检查根未涵盖该模块 | 翻译豁免按来源收紧 |
| G292 | P2 | F37-06 | `ToolPkgComposeDslGeneratedRenderers.kt.tpl` · 直接改产物易反弹，滚动读取迁移后仍需复测 | 模板修复后重生成并测滚动 |
| G293 | P2 | F37-07 | `strings.xml` · 数量、排版和协议标记需要不同验收 | 语言维护分开验收数量、排版与协议 |
| G294 | P2 | F37-08 | `ToolPkgDesktopWidgetHost.kt` · 自动应用 KTX 或删判断可能改写提交结果与平台行为 | 平台适配逐调用保留结果语义 |
| G295 | P2 | F37-09 | `UIAutomationProgressOverlay.kt` · 内部尺寸、跨环境路径和存储语义不能以字符串替换统一消除 | 平台告警按环境和坐标分别验收 |
| G296 | P1 | F38-01 | `select_targeted_tests.py` · 24 份工具测试改动会得到 ci/test 发现建议，未包含被改的本目录套件。仅照建议运行可能漏掉模型格式和数值回归 | 工具选测器发现被改套件 |
| G297 | P2 | F38-02 | `audit_integration.py` · 阅读 156 份无直接键和 Binding 命中的资源仍受来源保留边界约束，按无引用删会危及导入审计 | 阅读资源删除先过来源审计 |
| G298 | P2 | F38-03 | `integration.py` · 工坊主库、壳、上游 debug 同名资源跨阶段复用，12 份上游测试资源也不能据锁推断已在宿主执行 | 工坊资源按装配面追溯用途 |
| G299 | P2 | F38-04 | `codex_protocol_fixtures.json` · 样本与内联场景并存，未见文件重放关系，未来锁更新可能与快照脱节 | 协议夹具绑定真实重放者 |
| G300 | P2 | F38-05 | `check_ubuntu_rootfs_asset.py` · 两个独立 CLI 与三个设备探针缺少逐项外部入口证据，误删和自动误跑均有代价 | 脚本维护登记外部入口与执行范围 |
| G301 | P2 | F38-06 | `CustomEmojiRepository.kt` · 105 份零文件名命中资产跨目录枚举、模板、原生路径与授权说明，无法用名称表给出安全删除许可 | 资产维护按动态消费者及授权保留 |
| G302 | P1 | F39-01 | `ConversationRoute.kt` · 能力层与运行时类型相互牵引，照搬投影会改公开签名或重启已停用全局额度写入 | 能力层先冻结公开类型与额度职责 |
| G303 | P1 | F39-02 | `CodexEngineAdapter.kt` · 结算绑定具体处理器，装饰或替换后可能不再执行清理 | 引擎以明确结算接口收尾 |
| G304 | P1 | F39-03 | `RawSnapshotBackupManager.kt` · 题库维护与恢复耦合，六处摘要变化不能由批量换锁证明兼容 | 恢复边界先证明行为再更新导入锁 |
| G305 | P1 | F39-04 | `EnvironmentVariablesScreen.kt` · 设置页跨域了解部分提交和实例键，粗拆易丢草稿或新建第二实例 | 环境设置仅拆投影，保留提交 owner |
| G306 | P1 | F39-05 | `QuestionBankDatabase.kt` · 超长文件混合投影、事务与完成发布，按行拆分可能跨越确认点 | 题库按事务与发布边界拆分 |
| G307 | P2 | F39-06 | `AccountWeb.kt` · 移动期导入、旧首页符号和实际消费者不一致，可能为过检恢复旧实现 | 架构检查以现行消费者核旧符号 |
| G308 | P2 | F39-07 | `KiyoriBrowserTheme.kt` · 渲染槽与旧配色绑定，独立误报遮住真冲突，其他集合还出现同数异项 | 渲染槽逐条核配色依赖与锁差异 |
| G309 | P2 | F39-08 | `build.gradle.kts` · 把所有超长文件纳入同一整改指标会诱发改写上游输入和兼容门面 | 文件治理区分上游、生成与自有 |
| G310 | P1 | F40-01 | `lib.rs` · 三个搜索生命周期导出及 HTTP 分类无捕获，新增可展开失败可能跨到非展开 ABI | Rust 导出入口逐个验证异常边界 |
| G311 | P1 | F40-02 | `lib.rs` · 搜索错误重入带 expect 的编码器，搜索及分词写回在捕获外，异常尾部可能仅返默认值 | JNI 写回与编码失败保持可辨 |
| G312 | P2 | F40-03 | `model_profile.rs` · 九个固定正则构造依赖 expect，初始化失败会污染后续访问 | 模型正则初始化显式校验 |
| G313 | P2 | F40-04 | `lib.rs` · 两个固定排除构造和一个已证明队列条件使用 expect | 搜索分开验证固定配置与队列不变量 |
| G314 | P2 | F40-05 | `NativeCodeSearch.kt` · success=true 后缺 blocks 会产出空列表，坏元素可被跳过，数值有默认值 | 搜索桥严格解码成功载荷 |
| G315 | P2 | F40-06、F45-13 | `android_rust_runtime_boundary.md` · usage 契约把未知扩展保留和 4 MiB 限制误归为通用合并行为 | Rust 契约维护按字段投影和阶段限制修订。同两行与同一组 usage 样例 |
| G316 | P2 | F40-07 | `committed.rs` · 完整前缀快照与整批搜索输出引入可避免的中间容器和字符串 | Rust 按峰值验证减少中间分配 |
| G317 | P2 | F40-08 | `pr-check.yml` · 现有定向 cargo test 未显式选两 JNI 包的本地测试，build 与宿主 Java 覆盖不同路径 | Rust CI 显式选择两 JNI 测试包 |

[回逐篇入口](#逐篇入口)

### 波次九

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G318 | P1 | F41-01 | `llama_jni_stub.cpp` · token 回调异常与普通停止共用成功出口，可能把部分输出记为完成 | 推理桥分开回调异常与主动停止 |
| G319 | P1 | F41-02 | `LlamaSession.kt` · 取指针后退出锁，释放没有等待已进入的调用 | 会话回收等待在途租约 |
| G320 | P1 | F41-03 | `quickjs_jni.cpp` · 输入获取失败后可能继续普通 JNI，关闭也未覆盖全部在途执行 | 脚本桥按异常和在途调用收尾 |
| G321 | P1 | F41-04 | `mnnnetnative.cpp` · 输入容量和锁图结果未形成双向检查，写映射为空也能返回成功 | 推理桥核容量及映射成功 |
| G322 | P1 | F41-05 | `DragonBonesView.kt` · 排队销毁与单实例登记释放分离，旧操作可能影响新代际 | 动画实例按代释放登记 |
| G323 | P2 | F41-06 | `mnnnetnative.cpp` · 局部引用、回调输出副本与 VARP 的失败回收责任不完整 | 推理桥失败路径逐项归还引用 |
| G324 | P2 | F41-07 | `fbx_jni.cpp` · 获取失败与合法空值同形，预览可在失败后继续更新 | 预览桥区分失败与合法空值 |
| G325 | P2 | F41-08 | `BuildShellIdentityLauncherTask.kt` · launcher 任务只核 LOAD 对齐下限，签后 lib 扫描未覆盖 asset | 产物审计覆盖资产内 launcher |
| G326 | P2 | F41-09 | `audit_android.py` · 缺六库完整导出与剥离前后比较依据，整体收紧可见性会触及受检 C++ 符号 | 原生符号逐库比较剥离前后 |
| G327 | P1 | F42-01 | `sync_example_packages.py` · 测试和普通打包写正式目录，后继构建可能消费额外项 | 扩展同步隔离测试输出与正式目录 |
| G328 | P1 | F42-02 | `xai_draw.ts` · 响应正文经异常流入日志或工具失败结果 | 绘图扩展限错误输出字段 |
| G329 | P1 | F42-03 | `qqbot_openapi.ts` · 无效 2xx 回执仍投影发送成功 | 消息扩展按协议确认成功 |
| G330 | P1 | F42-04 | `nanobanana_draw.ts` · 部分提交请求隐式继承连接恢复，响应丢失时缺明确提交边界 | 绘图提交显式界定重试边界 |
| G331 | P2 | F42-05 | `sync_example_packages.py` · 命中缓存后不复核输出内容，TS 到 JS 的显式 CI 差异检查不完整 | 扩展生成校验缓存内容与 CI 差异 |
| G332 | P2 | F42-06 | `deep-search-plugin.ts` · Hook 类型扩宽后再断言，解析和删除异常被同一分支吞没 | 搜索扩展按宿主类型分流错误 |
| G333 | P2 | F42-07 | `code_runner.ts` · 运行器、宿主协议和完成回调耦合，拆分容易破坏自包含函数或结果 | 运行器拆分前锁定自包含与回调 |
| G334 | P1 | F43-01 | `chatApi.ts` · POST 已发、首帧前普通网络异常可显示“未发送”，用户可能误重发 | 网页聊天区分未提交和受理未知 |
| G335 | P1 | F43-02 | `ChatViewModel.ts` · 切走后原会话拒绝帧可能丢失，队列停在 submitting | 请求按会话结算拒绝帧 |
| G336 | P1 | F43-03 | `chatApi.ts` · 缺 ID 的上传回包可能进入 ready，随正文受理被清掉 | 上传回包校验身份后才就绪 |
| G337 | P1 | F43-04 | `CustomXmlRenderer.tsx` · HTML 卡片直接交给原生 HTML 解析，脱离其他消息的文本编码约束 | 网页卡片统一内容渲染约束 |
| G338 | P2 | F43-05 | `index.html` · 键盘仅收缩可见视口时，底栏和弹层存在遮挡风险 | 网页视口验证键盘下操作可达 |
| G339 | P2 | F43-06 | `vite.config.ts` · 产物分组后全量同步，现行步骤缺首屏及 APK 增量预算 | 网页构建按首屏和签包分别计量 |
| G340 | P2 | F43-07 | `RuntimeConnector.kt` · 通道回包未完整比对申请 ID、epoch 后再交付 | 连接器交付前校验 ID 与 epoch |
| G341 | P1 | F43-08 | `ProcessSupervisor.kt` · 进程退出未确认时可能已经释放准入或启动 GC | 配套监督器确认退出后放行 |
| G342 | P2 | F43-10 | `build.gradle.kts` · 协议常量重复，成品校验对 CLI、辅助程序与 Bash 覆盖不齐 | 配套包核对协议常量和签后输入 |
| G343 | P2 | F43-11 | `StdioPump.kt` · stderr 整行读取后才截断，空行也不消耗环形字节预算 | 标准流按读取字节和行数限量 |
| G344 | P1 | F43-12 | `AntigravityIdentityStore.kt` · 身份读错被视作首次初始化，多实例锁与租约外读取不能保证同一代际 | 配套身份存储串行读写并区分失败 |
| G345 | P0 | F44-01 | `pr-check.yml` · 标准全新 runner 上两条技术流程的强制检查都先消费尚未检出的终端源码，正常候选被拦 | CI 先准备固定终端输入再执行强制检查 |
| G346 | P1 | F44-02 | `prepare_android_dependencies.py` · 归档摘要未锁，按根重建会覆盖同根预置输入。后续失败时原输入可能已丢失 | 依赖准备先核摘要，分区暂存后替换 |
| G347 | P1 | F44-03 | `pr_check.py` · 两个实际参与 APK 的 launcher 源码未触发 PR full，主分支路径也不对称 | CI 选择器对齐 launcher 事件 |
| G348 | P1 | F44-04 | `android-build.yml` · 默认手动 app Debug 不进审计和导出步骤，但成功后可进入上传步骤 | 手工构建先审计成功再允许上传 |
| G349 | P1 | F44-05 | `pr-check.yml` · 当前摘要、锁、资源报告并未构成可信的新增违例与语义回归统一守卫 | 门禁由可信基准判断新增与语义变化 |
| G350 | P1 | F44-06 | `pr-check.yml` · 两套手列 Node 清单不同，修改测试文件本身不一定选中对应测试 | Node 选测以同份清单证明覆盖 |
| G351 | P2 | F44-07 | `audit_android.py` · 同包图像运行时重复核验，另有已被通用发现覆盖的 Python 模块重复调用 | 审计入口按覆盖等价性减重 |
| G352 | P2 | F44-08 | `check_repo_hygiene.py` · 空白检查的非零状态依赖诊断行解析。未解析到时有漏报可能，文件计数混合跳过项 | 卫生检查保留非零状态及跳过口径 |
| G353 | P2 | F44-09 | `check_ubuntu_install_contract.py` · 仅做语法检查时仍输出迁移、恢复等行为通过 | 安装契约报告标明实际证据层 |
| G354 | P2 | F44-10 | `close-title-only-issues.yml` · 列表快照到关闭之间未重读，刚补充的信息可能未被计入，部分写入后也难重试 | 议题自动化写前重读并逐项留结果 |
| G355 | P1 | F45-01 | `artifact_storage.md` · 默认工作区与产物根被写成互不影响，可能误判后续文件位置 | 产物契约复核目录联动 |
| G356 | P1 | F45-02 | `product_shell.md` · 旧项目快捷入口、空项目与迁移条件仍被当作默认值 | 产品壳契约按实际迁移条件修订 |
| G357 | P1 | F45-03 | `getting_started.md` · 子智能体只读承诺失效，旧审批与资料流程仍在指导执行 | 入门指南核对权限和审批 |
| G358 | P1 | F45-04 | `product_shell.md` · 按十二入口查权限、账号、配置与存储会走错层级 | 设置指南按当前层级定位 |
| G359 | P1 | F45-05 | `kiyori_account.md` · 错误地把有效票据列为当前本地图片运算前提 | 账号契约区分本地操作与准入 |
| G360 | P1 | F45-06 | `toolbox.md` · 两个 AI 检索包被描述成可点击且付费前提示的独立页面 | 工具指南核实实际入口与提示 |
| G361 | P1 | F45-07 | `extensions.md` · 误称清理只影响应用日志，可能损失所选来源的诊断证据 | 扩展指南说明清理范围 |
| G362 | P1 | F45-08 | `deepseek_web_search.md` · 误称 DeepSeek 只能发往官方，漏写端点配置及失败语义 | 搜索契约记录端点与失败语义 |
| G363 | P2 | F45-09 | `toolbox.md` · 工具布局、默认分组、显示名和兼容路由混用 | 工具指南分开布局与兼容入口 |
| G364 | P2 | F45-10 | `kiyori_iconography.md` · 搜索及动作尺寸、图标角色数和媒体组件调用链过期 | 图标规范按真实组件核尺寸 |
| G365 | P2 | F45-11 | `kiyori_product_shell_and_navigation.md` · 把旧包和已迁移的 Anima 工作台列作现行实现位置 | 导航规范改为现行工作台入口 |
| G366 | P2 | F45-12 | `memory_candidate_scoring_formula.md` · 公式无法重算检索关键词贡献 | 记忆公式以样例复算贡献 |
| G367 | P2 | F45-14 | `music_player.md` · 旧播放器测试包无法命中当前用例 | 音乐指南验证测试可命中 |
| G368 | P2 | F45-15 | `browser_plugin_platform.md` · 浏览器插件现行编译依赖版本写旧 | 浏览器契约从实际依赖同步版本 |
| G369 | P2 | F45-16 | `kiyori_product_shell_and_navigation.md` · 天气出口、数据来源和相机动作仍按旧壳说明 | 导航规范核对天气与相机出口 |
| G370 | P2 | F45-17 | `webtoapp_packaging.md` · 打包桥阈值单位、英文工具名有误 | 工坊契约校准阈值及工具名 |
| G371 | P2 | F45-18 | `image_processing.md` · 图像编辑布局缺失两栏和输入法条件 | 编辑指南明确双栏及键盘条件 |

[回逐篇入口](#逐篇入口)

### 共享对象的独立结算

下表的组号只作边与先后关系。相同验收场景可复用一次录制或测试运行，各断言仍分开。相同包体字节、时间区间、改动行和基线消减不能重复申领。

| 交叉组 | 不合并的理由 | 写入顺序与收益口径 |
| --- | --- | --- |
| G033、G180、G263 | 跨进程准入、坏副本先覆盖、等待时钟分别是进入、恢复和等待三道条件 | 同一维护协调器先冻结与排空，再验副本再覆盖。分别注入持租、坏副本、调时，只计一次换代保护 |
| G028、G097、G232、G233 | 旧窗误关、焦点准入、连接中的回执、抢占时歌曲位置错配可各自失败 | PlayerSession 独写，按会话身份、接管、音频、快照顺序验证。全屏恢复一次可复用轨迹，不能用听到声音替代曲目核对 |
| G146、G213、G215、G306 | 未发送草稿、最终持久化确认、过期执行器和文件拆分分属编辑、提交、取消、结构 | MessageProcessingDelegate 先固定提交和代际，再拆投影。验草稿重建、写失败、旧回调三组，挪代码无独立性能收益 |
| G172、G173、G182、G304、G306 | 目录替换、跨库改名、双库备份、依赖方向、超长文件并非同一故障 | QuestionBankDatabase 先保证本地事务与换代，再由恢复端验同代，最后拆职责。导入中断、改名中断、错代快照和架构差异分别断言 |
| G287、G327、G345、G349、G350 | 新 Lint 实例准入、扩展目录污染、终端检出、可信比较和 Node 选测分别有独立故障输入 | 44 持有工作流，先 G345，再接各领域规则。42 独占同步器，37 独占诊断语义。CI 总墙钟按同一次运行统计 |
| G203、G301 | 两处表情与纹理路径相同，前者论证压缩和分类，后者核动态保留及授权 | 先证明路径与消费者仍可用，才按包内唯一条目算净差。保留名单无直接瘦身收益 |
| G277、G289 | 明文策略的适用边界与 Lint 中其他权限、导出诊断不同 | 策略按端点用途复核，基线维护者按实例验收，再核诊断差异，不能把删除 XML 警告视为通路验证 |
| G285、G293 | 英文第 23 行数量形式共用一次修订，其他语言、排版和协议标记有独立语义 | 36 修资源并验 0、1、2，37 对实际诊断逐项销账，重复位置只扣一次 |
| G166、G221 | 审计分支查询成本与分支可见性分界不同 | 先以晚修订样例锁定归属，再批量读元数据。SQL 次数与跨界事件数各计各的 |
| G121、G340、G341 | 超时回收、回包身份认证、子进程退出证明确认三个不同阶段 | 同一连接器先验 ID/epoch，按申请移交或清理，再核监督器释放。拒收不等于退出 |
| G040、G120 | 工坊 Node 重连复用旧 deferred 与已发请求的取消清理是两条时序 | 客户端两项共用同一代际设计，重连与迟到 stop 各有反例 |
| G063、G155 | 同一投屏入口既有重建后旧回执，又有服务提升未确认 | Activity 按请求身份接回执，服务按提升结果准入。一次授权矩阵分别断言两处拒绝 |
| G131、G294 | 组件同步提交的耗时和自动 KTX 改写的提交结果语义不同 | 17 负责异步确认，37 用原布尔结果和平台分支核迁移。一次提交链一次计时 |
| G187、G226 | 下载分片清理失败与合并时停止竞态可单独发生 | 下载 owner 先仲裁终态再删片，分别断言停止无误报、失败仍可追踪 |
| G006、G162、G211、G212 | 处理器切换、迁移对照、重复声明、传递消费缺失面对不同产物 | schema 基线先于处理器，目录去重与删库分批。不能把依赖声明数折算为包体收益 |
| G061、G295、G055 | 调试坐标转换与平台警告的路径、存储建议不同，浮窗主题又是另一个验收面 | 调试器验原点和旋转，Lint 逐点记录平台适用性，主题只按宿主投影核验 |
| G010、G011、G012、G013、G296 | 同为选测器漏选，分别是工具箱、阅读、共享运行时、图片生成和工具目录，单补一个前缀仍会漏其余 | 一个选测器写手，五对变化路径与期望测试集。减少重复运行按测试身份求并集，不能按映射条数相加 |

### 旧施工图逐项对账

以下前缀对应页首数组顺序，完整 UID 为正式批次 ID 加斜杠和原 ID。只追踪归档 JSON 的 27 项，保留旧优先级与处理状态。旧观察 SHA 为 `68fc7760d3534b1aef3dce568ac951cba609ddd8`。下表的同字节比例按每个 UID 内 `locations[].path` 去重后逐个比对 `fileSha256`，跨 UID 重新计数。171 个 UID 与路径组合中 108 个相同，63 个不同，0 个缺路径。相同只能证明整文件字节相同，变化也不能证明已修。独立旧案不折算进 G，部分重复只指定重合动作，保留余项原 UID。

| 批 | 正式批次 ID | 归档与工作原稿 | P0/P1/P2 |
| --- | --- | --- | --- |
| A | 20261226-blueprint-a-subprocesses-fusion | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.json) · [原稿](../../20261226-blueprint-a-subprocesses/blueprint.md) | 0/10/3 |
| B | 20261226-blueprint-b-arch-deadcode-log | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.json) · [原稿](../../20261226-blueprint-b-arch-deadcode/blueprint.md) | 2/2/1 |
| C | 20261226-blueprint-c-docs-standard | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.json) · [原稿](../../20261226-blueprint-c-docs/blueprint.md) | 0/2/0 |
| D | 20261226-blueprint-d-dsh-ui-gaps | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.json) · [原稿](../../20261226-blueprint-d-ui-gaps/blueprint.md) | 0/2/2 |
| E | 20261226-blueprint-e-perf-apk-security | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.json) · [原稿](../../20261226-blueprint-e-perf-apk/blueprint.md) | 0/2/1 |

| 批 | report.json 原 ID | priority | 已有状态 | 同字节文件 | 主关联及独立余项 |
| --- | --- | --- | --- | --- | --- |
| A | RA1 | P1 | 待复核 | 0/10 | 独立。阅读首读与组件准入另验。`libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:51–54` 的 init 仍有 runBlocking，G015 是测试隔离，G019 是宿主语言 |
| A | RA2 | P1 | 待复核 | 7/9 | 独立。阅读玻璃高段和正文采样不由 G052 的宿主采样修复代替 |
| A | RA3 | P2 | 待复核 | 6/7 | 独立。样式、作者、筛选、内部聊天四个子项与 D4 重合，A 执行 |
| A | NA1 | P1 | 待复核 | 0/5 | 独立。图片生成退出诊断单次认领，按更新后的准备逻辑重走。G032 处理播放交接 |
| A | NA2 | P1 | 待复核 | 4/12 | 独立。准备页到日志的语言与窗口范围重核。G013 补选测，G284 仅补模型选择器空忙文案 |
| A | NA3 | P2 | 待复核 | 3/3 | 独立。设置行稳定键和方向须按原分类和稳定 ID 验收 |
| A | WA1 | P1 | 待复核 | 0/8 | 独立。按真实入口验语言来源与时序，G282 修单页中文字符串 |
| A | WA2 | P1 | 待复核 | 0/2 | 独立。重核数据库首发与加载，G151 管搜索框恢复，同页不同触发 |
| A | WA3 | P2 | 待复核 | 0/8 | 部分重复。Node 取消后的无身份停止只交 G120，重连另验 G040。日志初始化与端口等待留旧案 |
| A | WA4 | P1 | 待复核 | 8/8 | 独立。首页采样与项目动作由 A 写，D4 重合项只验。G151 不负责首页布局 |
| A | WA5 | P1 | 待复核 | 20/20 | 独立。构建动作、签名、向导与聊天顶栏由 A 写，D4 补验。G282 同构建页只做语言 |
| A | XA1 | P1 | 待复核 | 0/10 | 独立。只读根、指纹与包装目录需重核，G029 的发布顺序不能证明根正确 |
| A | XA2 | P1 | 待复核 | 17/18 | 独立。实时玻璃门槛与传统弹层保留，G055 专管两个浮窗，G101 管阅读反馈投影 |
| B | P0-LOG | P0 | 待复核 | 5/5 | 独立旧 P0。网页、模型、传输、MCP 的自由文本最小化。与 G272、G273 不同输出源，和 G229 仅共享网页配置文件 |
| B | P0-JS | P0 | 待复核 | 2/2 | 独立旧 P0。脚本和桥接打印保留，调用可达待核，G328 是扩展异常回传 |
| B | B-ARCH | P1 | 待复核 | 5/5 | 独立。旧 478 条消费边按实际导入重放，G302、G303 补公开类型与结算职责，不能回填旧预计净减 |
| B | B-LOCK | P1 | 待复核 | 4/4 | 独立。旧 44 与 29 的锁项按集合核，G304、G307、G308 是换代、旧符号及渲染依赖的差异审查 |
| B | B-DEAD | P2 | 待复核 | 5/5 | 独立。49 项仅旧候选，129 项保留。G297、G298、G300、G301 是新保留、脚本与消费者核对，无批删授权 |
| C | C-DRIFT | P1 | 待复核 | 3/3 | 独立。模块与脚本示例归 C，G009 校构建假设，G315 修协议，两者均不代替旧文档 |
| C | C-INDEX | P1 | 待复核 | 4/5 | 独立。目录、同号、完成态另核，G349 校 CI 比较，45 审正文事实 |
| D | D1-CORE | P1 | 待复核 | 1/2 | 独立。滑杆已有后续改动记录，先测残差再派工。G050 的气泡对比和 G052 的宿主采样另验 |
| D | D2-OVERLAY | P1 | 待复核 | 4/4 | 独立。播放器外部主题与 G030 的字体、触感及动效同根窗口，合并写入，独立断言。G031 另验启动窗 |
| D | D3-MAIN-FLOWS | P2 | 待复核 | 2/2 | 独立。输入采样与组件对齐，同页 G057 看 IME、G071 看拥挤、G113 看提示出队，不能互证 |
| D | D4-SUBMODULES | P2 | 待复核 | 3/3 | 部分重复。九个实际 UI 子项交 A，余项保留 D。G056 管回跳窗口避让，不能用顶栏配色验证替代 |
| E | E1-PERF | P1 | 待复核 | 0/3 | 独立。前台同步等待、省电监听、壳重组按新源码重测。G154 是麦克风准入，G052 是关闭采样路径 |
| E | E2-APK-R8 | P1 | 待复核 | 1/4 | 独立。历史空隙收益冻结，图标保留规则单核。G204 按装配归账、G210 核其他规则来源、G325 补资产内 launcher |
| E | E3-ROB-SEC | P2 | 待复核 | 4/4 | 独立。旧工具热点逐路径核。G119 为录音取消，G276 为变体导出差异，均不能用旧词频销账 |

**旧 P0 的现行证据。** `apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:148–149` 的 onConsoleMessage 调 AppLogger，`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:309,449–451` 的 getModelsListInternal 仍拼接响应前 200 字符。`apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogRedactor.kt:80,129,147` 已分设 redact、redactStructuredFields 和 redactUrl，不能由此推出自由文本全部无敏。先把调用点收成允许字段，用合成标记核系统日志、应用日志、失败详情与关闭诊断路径。旧 17 点是历史定位口径，不宣称本轮观察到实际泄露。

`apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt:45,78,87` 的 getApiKeysScript 仍含 console.log，`apps/android/src/main/java/com/kiyori/feature/token/webview/DeepseekJsInterface.kt:16–18` 的 onKeysReceived 仍有调试日志。静态检索 `apps/android/src` 下 Kotlin 对两个类型的直接引用只命中定义文件。不能据此推断已有生产调用，也不能排除动态接线。清打印与证明可达性分开，不删除桥接、不放宽注册、不输出真实数据。两条旧 P0 按历史最高优先级进入前置复核，严禁改写为本轮新 P0。

**A 与 D 的交叉。** `work/20261226-blueprint-d-ui-gaps/blueprint.md:5,12,78–87` 的 15 项排除与 77 项实施是归档分界。与 `work/20261226-blueprint-a-subprocesses/blueprint.md:146–149,487–493,534–541,734` 对照仍有 10 个相交符号。G01-01 在 A 只是预检，D 负责核对 `docs/TODO/android_focus/index.md:11` 的已有滑杆记录。R02-02、R02-04、R02-05、R02-06 归 RA3，W01-03 归 WA4，W02-01、W02-02、W03-01、W05-01 归 WA5。九项 A 单写，D 验收。这里的旧 UI 子号与三位主组号是不同命名空间，不能再从 371 中扣 9。

## 3. 制度性与根因诊断

`AGENTS.md:9–13` 保护身份、兼容与唯一状态。`CONTEXT.md:43` 起的领域表明确主会话、仓库与 UI 各自职责。现有各篇的独占承诺只在本篇内成立，交付给同一开发树后，章节编号不能代替真实文件路径、原始输入、提交点和回滚权。应先判断哪一层有权改变事实，再决定哪项可以并行。

- **状态与提交。** 冷启和救援都触及偏好，单写镜像和只读故障窗口有先后。恢复前不能把并发读当成提速。`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:345–347,353–358,371–375` 既有保存路径也有读时写回，不能只删一处 apply。连接超时只能停止本地等待，已获准但未移交的资源仍要有清理人。成功、失败、已取消、结果未知独立核验，不能把未知重放成新请求。
- **拆分与职责。** `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt:1958,4091,4161` 同时承载 applyAnswerInsideTransaction 和 importExternalMedicalCatalogSqlite。先锁定事务、替换前后代和回执，再移纯映射。库使用权、工具保密判断和 UI 搜索代际不能随着行数拆成三个新状态源。`apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:2637` 的 persistStreamingSnapshot 仍由当前写者确认，拆投影不得使完成提前。
- **时钟与缓存。** `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt:251,271–272` 的 withExclusiveMaintenance 用墙钟排空，`apps/android/src/main/java/com/kiyori/runtime/api/speech/DoubaoAsrClient.kt:96–107` 的 readCachedParams 只排除超龄，回拨可得到负龄。进程内预算用注入的单调时钟，同次启动的缓存同时验来源身份、代际与有效期。保留维护协调器第 608 行 updatedAtMs 的持久时间语义。凭据绝对到期、用户日程、历史记录仍按协议时间，重启后不能复用单调刻度。G248 的天气还需同配置快照，G261 的有效票据需发布时重验。禁止用统一 TTL 或全局清空替代这些判断。
- **证据与收益。** 对每个候选记输入 SHA、变体、样本、设备、比较组、验收断言与反例。`docs/TODO/android_focus/index.md:8–13` 记录阅读隔离 148→42 套，228.93/229.11 秒是主应用 Gradle 任务，后续 Debug 样本 547,202,106 字节且空隙为零。旧 587,469,119 字节样本中的 27,500,562 字节空隙不得再记未来收益。包差既不等于空隙差，也不能归给单一压缩方案。记录中已有部分通过证据，远端、现场及本轮重新构建均未确认。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F46-01 | P1 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811`、`apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:19` | 03-D、05-D 的发布文件及 03-E、04-F 的窗口消费文件各被跨篇重复认领，分支可各自通过却组合出不同修订 | 入口与发布者的跨篇写权未收束 | 中 | 需兼容设计 |
| F46-02 | P1 | `libraries/webtoapp/README.md:10–14`、`tools/webtoapp/integration.py:76–100` | 多篇把诊断定位路径同时列作施工入口，直接照单写会混淆上游、补丁与生成责任 | 缺少生成来源反查与准入 | 中 | 需兼容设计 |
| F46-03 | P1 | `apps/android/build.gradle.kts:1617–1622`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91,1402–1404` | 处理器实验与主库证据生成竞争同一配置，若同时切换会缺少原生成器参照，迁移与生成差异无法归因 | 跨专题基线未设前置 | 高 | 需兼容设计 |
| F46-04 | P2 | `docs/TODO/android_focus/index.md:8–13`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:724` | 历史收益、旧 UI 子项与当前实施范围不一，沿用旧批数量会重复派单和夸大收益 | 缺候选身份与子项对账 | 低 | 否 |

**第一项。** 03 第 178–179 行、04 第 127 行和 05 第 150 行在各自工单中把相关文件标成独占。当前偏好镜像命中时可走快路径，普通浮窗也有正当订阅需求。把所有入口都切成同一个进程单例会破坏隔离。以主偏好所有者输出一次确认的语言与外观修订，故障入口只接收读模型。无可证明的冷进程取值及缺失处理时保持该切换待验。此项跟踪跨工单授权冲突，运行时风险仍只归 G019、G020。

**第二项。** 09-E、20-F、21-E、T25-A、26-D 所列工坊上游路径只授予定位意义。`tools/webtoapp/integration.py:79–100` 的 audit 校验固定 revision、原摘要、理由、候选摘要和实际树。已有受审补丁能力不能授权直接修改 `upstream/` 或重写 `upstream.json`。优先用已有嵌入接口或有界生成适配。确需原始补丁时由维护者确认正式补丁流程与审查，未确认即冻结该分支。仅改摘要、修改临时生成目录、略过 audit 一律拒绝。对 16 的 Node 启动及工坊窗口等同源文件同样生效。

**第三项。** `gradle/libs.versions.toml:50` 为 Room 2.8.5。主库用 CURRENT_SCHEMA_VERSION 37，exportSchema 关闭，Room 与 ObjectBox 同用 kapt。01 的副本比较仍有价值，但不足以替代 21-B 的可重复基准。先在原 kapt 上固定 37，再审迁移，再决定 01-F 的隔离比较。`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:774,1434` 有 CASCADE 定义和注册，单看注册不能证明外键开启时 30→31 关联保全。禁止从新处理器结果倒造旧快照。

**第四项。** 第 724 行已调用 KiyoriSlider，`apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt:12` 有现存测试类。该反证只能关闭“仍用原滑杆”的推断。整文件豁免是否存在、其余控件是否受保护仍要实测。`apps/android/proguard-rules.pro:119–120` 仍有两条图标广泛保留规则，历史空隙消失不能替它们结案。旧状态通过资料库正式处理流程变更。

## 5. 分阶段打磨与重构方案

本节只给后续实施安排。下面为跨报告合单后的唯一文件锁，覆盖原稿相冲突的独占承诺。每行可有顺序提交，成员间不并写。其他专题若需要同一文件，应提交给该行写手集成并补断言。新增测试与输出路径均为拟议。先完成无冲突的项，不因单项现场缺失中止其余工作。

### Phase 1（低风险快赢）

| 单及前置 | 独占文件清单 | 实施、收益与回退 |
| --- | --- | --- |
| 46-A 由 44 维护者执行 G345，所有远端技术验收前置 | `.github/workflows/pr-check.yml`、`.github/workflows/android-build.yml`、`ci/test/test_formal_readiness.py`、拟增 `ci/test/test_workflow_execution.py` | 先验证父仓 gitlink 和允许来源，再按固定引用准备输入，然后完整 readiness。保留只读权限、变更范围与失败汇总。其他门禁由此写手排队。失败时回退顺序补丁并保持候选阻断，不能绕过检查 |
| 46-B 由 40 维护者收 G315 | `docs/doc-src/contracts/android_rust_runtime_boundary.md`、`crates/kiyori_core/src/assistant/usage.rs` 的测试区、`tools/android/test/jni_runtime/com/kiyori/platform/ai/KiyoriResponsesCore.java` | 对比通用、流式、JNI 三层限制后修文字，45 只审阅。若历史回放不一致，撤回文字与同批样例，单独复核协议，不改生产投影 |
| 46-C 由旧 B 维护者复核两个旧 P0 | `apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt`、`apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt`、`apps/android/src/main/java/com/kiyori/feature/token/webview/DeepseekJsInterface.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt`、`apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt` | 仅限原输出点收为最小字段，G229 在该写手下后续独立验窗口。保留错误码和拒绝语义。失败时阻断交付并撤回有问题的新增字段，禁止恢复原文输出作为调试办法 |

**为何 G345 保持 P0。** `.github/workflows/pr-check.yml:36,63,127,235` 与 `.github/workflows/android-build.yml:112,123,136` 两处都在关闭子模块自动检出后先运行完整检查，晚于它才初始化终端。`ci/script/check_formal_readiness.py:96–106` 的 check_submodule 核 URL 与 gitlink，不能提供实体文件。第 266–275、302–319 行两项缺输入都会记错，第 409–419 行汇总失败。第 171 行可选检查和已有预置夹具均不足以反证。全新工作区是明确失败前提，非全新机器可能已有文件。这里判定的是静态依赖顺序，不宣称观察到某次远端失败。本机没有终端实体仅作为父仓审计限制。不得手改子模块或把两项强制检查降为可选。

### Phase 2（核心治本）

| 单及前置 | 独占文件清单 | 实施、收益与回退 |
| --- | --- | --- |
| 46-D 由 03-D 和 03-E 的同一启动维护者收 G019、G020 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt`、`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt`、`apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt`、拟增 `apps/android/src/androidTest/java/com/kiyori/feature/recovery/RecoveryPresentationTest.kt` | 05-D 先给静默和失败语义，主偏好实现拟议 readConfirmedUtilityAppearance()，再接两个窗口。04-F 改做热切验收。先回退窗口再退投影，不解锁失败恢复，不改原偏好格式 |
| 46-E 由 43-G 收 G121 并接 G340 | `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt`、`apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt`、`apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt`、拟增 `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeOpenGuard.kt`、`apps/android/src/test/java/com/kiyori/platform/engines/RuntimeOpenGuardTest.kt`、`apps/android/src/test/java/com/kiyori/platform/engines/antigravity/AntigravityChannelHandoffTest.kt` | 16-D 给出构造失败反例。拟议 awaitOpen(deadline, onLateResult) 将移交、取消、超时互斥，分别确认 descriptor、binding、relay 归还。旧连接被关或重复终止即整组撤回，停新准入后排空，保留 AIDL |
| 46-F 由 21-B 执行，01-F 后置隔离 | `apps/android/build.gradle.kts`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt`、拟增 `apps/android/schemas/com.ai.assistance.operit.data.db.AppDatabase/37.json` | 同一写手依次提交原 kapt 导出、外键迁移证明和隔离处理器实验。01 只交实验补丁及对照记录。只有结构、identity hash、原库重开与 UID 不变才讨论收益。差异即撤实验，保持原 kapt，迁移故障回到未写副本，不对受影响实库强降级 |

### Phase 3（长尾清债）

| 单及前置 | 独占文件清单 | 实施、收益与回退 |
| --- | --- | --- |
| 46-G 工坊维护者，取得来源判定后 | `tools/webtoapp/integration.py`、`tools/webtoapp/configure_build.py`，仅经正式受审补丁时含 `libraries/webtoapp/source-patches.json` | 逐个登记原始路径、宿主或模板消费面、适配入口和实际产物。有界适配优先，超界时冻结等待维护者确认。宿主和独立壳分别生成验证，失败撤同批适配及登记，绝不靠重写源锁通过 |
| 46-H 测试基础设施维护者 | `tools/android/select_targeted_tests.py`、拟增 `tools/android/test/test_audit_selection_coverage.py` | 为五类变更分别给正反例，扩选集合逐项保留模块。验证前不缩减全量准入。发现遗漏即撤缩选规则并标出受影响验收 |
| 46-I 由 D 的控件维护者复核旧案 | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt` | 先跑旧断言，再以另一个未许可控件的负样本证明范围。无残差不改产品，存在残差才修精确位置。误报时撤宽泛规则，保留原控件门禁 |

**交给 47–50。** 47 取主库 G 和分级，按前置、影响范围与可归因增量排期，旧 P0 两行并列复核，不把 46-A 再计一单。48 优先看上游写权、旧 UI 九项、兼容与迁移三类冲突，以本篇锁表做否决检查。49 取原 388 个 V 的并集，按“命令、样本身份、前置、断言、证据层”关联 G，保留本文六项跨域核验。50 用 G 反查原文第 5 章，把上述写手作为冲突点唯一入口。未列路径在开工前按物理文件另行展开，禁止由首锚或同包关系推定可并行。

## 6. 兼容性、风险与红线核对表

| 约束 | 裁决 | 阻断和回滚 |
| --- | --- | --- |
| 身份和平台 | 原生 Kotlin/Compose 与既有 Rust/JNI，自有应用与辅助 APK 固定 0.1.0/1。保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal | 合并清单、签名或跨包身份不符即停。撤本次接线，不恢复退役平台 |
| 删依赖与兼容 | `libraries/reader/gradle/libs.versions.toml:284` 及 `libraries/reader/app/build.gradle.kts:199,305` 的同配置重复声明可做对照实验。反射、序列化、R8、资源、JNI、AIDL、传递消费者无证明前保留 | 不动 `apps/android/src/compatibility/` 门面、历史路由、`.operit/config.json`、BuildConfig.OPERIT_MARKET_COMPAT_VERSION、原生协议。缺反例或旧资料回读失败即恢复声明与保留规则 |
| 持久化与单一所有者 | Room 格式、ObjectBox 版本和 UID 备份不动。偏好、PlayerSession、QuestionBankWorkspace、浏览器及代理归原 owner。UI、工具和跨进程端仅读投影或委托 | 失败显式上报，禁止静默替代。恢复先确认静默和副本完整，未知代保留证据，不做破坏性重建 |
| 进程与上游 | :reader 不反向依赖 :app。:nightmare 保留原版 MainActivity、HarnessViewModel、执行器与命名空间。:webtoapp:shell 独立，终端只审父仓固定引用 | 独立壳出现宿主符号、脚本模板来源失配、终端混改均撤该批适配 |
| 资源与恢复 | Office、Ubuntu、FFmpeg、ONNX、Mihomo 等离线能力及 `apps/android/libs/office-runtime-arm64`、`local.properties`、`work/` 恢复证据均保留 | 不按无直接引用、同摘要或后缀删除，不改为强联网。任何丢路径、授权或离线能力均恢复原装配 |
| 文档 | 默认不改根 `README.md`、`README.en.md`。例外需专项记录目标读者、变更理由、权威来源、排版验证、双语核对，检查两种语言和宽窄屏 | 不改 `docs/TODO/history/`、许可证原文与历史观察语义。退回越界改稿，不用构建通过替代现场验收 |

## 7. 防退化制度与自动化守卫设计

1. **交接表自检。** 只解析原报告第 4 章七列表格与本文 G 行第三列。断言每个 F 正好一次、来源标题号匹配、组连续、取最高级、无跨库旧 ID。再按五份 JSON 对照历史 UID、priority 与事件状态。反例含同数异项、重复归属、错列、跨批同名、状态误写。此项放在交接审校，不把报告库变成产品 CI 的依赖。
2. **工作流顺序和写锁。** 46-A 的测试分别遍历 PR、push、手工路径，校验父仓身份、固定子模块准备、强制消费、产物审核、上传的实际条件和先后，缺必需输入必须失败。工单表先把生成物反查到源、将路径统一为仓库相对路径并检查大小写别名，再按可并行阶段检测写集交集。跨阶段重用同一写手，旧 SHA 失效时重算。无来源授权的上游写入直接拒绝。
3. **提交与时钟。** 46-D/E 的 JVM 夹具使用可控时钟、伪 Binder 和资源计数，枚举绑定前取消、获准后取消、双重关闭、迟到、误代、两次冷启和镜像缺失。只允许一位所有者，一次发布或一次释放。G263、G268 使用前后拨、边界相等、重启和换凭据用例，验证预算与持久时间互不替换。
4. **兼容与证据台账。** 46-F 比对原处理器生成的 schema、升级后表结构、键集及 ObjectBox 模型摘要。46-G 用源锁漂移、错误 revision、仅改摘要、壳混入宿主作负样本。46-H 为每个路径保存期望消费者集合。复用运行按候选身份、环境和断言逐项关联，禁止用命令相同或 Lint 总数不变标成通过。

## 8. 后续实测与 `verification_pending` 清单

以下是在授权开发机补齐输入、夹具和候选后才执行的建议。产品命令从产品根运行，表内引号按 PowerShell。未执行任何一项，拟建用例不可用或零命中均保留待验。设备仅使用隔离合成数据和已授权环境。各专题原 V 的其他断言继续保留。

| 编号 | 状态 | 建议命令与现场 | 成功判据 |
| --- | --- | --- | --- |
| V46-01 | verification_pending | `.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`，后者拟建。获授权后分别查 PR 和 Build 的 `gh run view $runId --json event,headSha,conclusion,jobs` | G345 全新工作区准备后才消费。错误引用、缺任一必需文件、准备失败均阻断，正常候选不因时序失败。无对应远端运行不销账 |
| V46-02 | verification_pending | `.\gradlew.bat :app:connectedDebugAndroidTest`，含拟增 RecoveryPresentationTest。按 V03-08、V04-07、V05-08 分别走冷主进程、预热、偏好故障、切换和旋转 | G019、G020 先恢复，镜像唯一发布，救援窗口无宿主直接订阅，普通浮窗不退化，未执行恢复时不自动换库 |
| V46-03 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*AntigravityChannelHandoffTest" --tests "*RuntimeOpenGuardTest" --tests "*MaintenanceLeaseClockTest" --tests "*DoubaoAsrClientTest"`，前三项按原工单补建 | G121 双引擎按阶段留证，G340 身份不符不得交付。迟到与构造失败关闭恰一次，禁重发。G263、G268 另验墙钟跳变、负龄与来源切换 |
| V46-04 | verification_pending | `.\gradlew.bat :app:kaptDebugKotlin :app:compileDebugKotlin`，再 `.\gradlew.bat :app:connectedDebugAndroidTest`，按 V21-01、V21-02 和 V01-07 分别保留原处理器及隔离候选资料 | 先取得原 37，再分验外键开启及关闭的 30→31 关联、旧库重开、DAO、identity hash、ObjectBox UID 与备份。任一不等停试验 |
| V46-05 | verification_pending | `.\gradlew.bat :webtoapp:prepareWebToApp :webtoapp:shell:assembleRelease`，另跑 `.\gradlew.bat :app:testDebugUnitTest --tests "*KiyoriDshControlsTest"`，随后串行 `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain` | 工坊固定来源和适配差异可审，独立壳无宿主接入。A/D 九项只有一份改动，分别留 UI 结果。以同变体实际签包重算差异。两条旧 P0 另用合成标记核日志及桥接可达性，未覆盖的路径不得销账 |
| V46-06 | verification_pending | `cargo test --locked -p kiyori_core usage`，按 V40-03 补 JNI，另跑 `.\.venv\Scripts\python.exe -B -m unittest tools.android.test.test_audit_selection_coverage`（拟建）。正式投稿后由报告库维护者在报告库运行 `python -B -X utf8 tools/library.py check` | G315 三层协议证据一致，五类选测样例均含直达及约定消费者。按第 7 章重放归属、锁和 UID 差异反例。资料库检查只证明正式资料完整，不能替代本地交接表和产品验收 |

### 可核验源码摘录

#### F46-01 · KiyoriApplication 的语言配置

`apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811-813`

```kotlin
            val code = LocaleUtils.getCurrentLanguage(base)
            val locale = LocaleUtils.getLocaleForLanguageCode(code, base)
            val config = LocaleUtils.createLocaleOverrideConfiguration(locale)
```

语言在附加上下文时读出，后面的恢复决议无法撤销这次读取。[03 第 178 行](03_multiprocess_cold_start_and_init.md) 与 [05 第 150 行](05_multiprocess_ipc_storage_and_leases.md) 的交集按 [50 第 172–173 行](50_synthesis_execution_work_orders.md) 分开，W022 给出准入条件，W023 唯一接入并发布同版投影。

#### F46-01 · KiyoriUtilityTheme

`apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:18-21`

```kotlin
    val preferencesManager = remember(context) { UserPreferencesManager.getInstance(context) }
    val useSystemTheme by preferencesManager.useSystemTheme.collectAsState(initial = false)
    val themeMode by
        preferencesManager.themeMode.collectAsState(initial = UserPreferencesManager.THEME_MODE_LIGHT)
```

故障窗口消费两条带初值的宿主流，初值相同也不能证明订阅已隔离。[03 第 179 行](03_multiprocess_cold_start_and_init.md) 与 [04 第 127 行](04_cross_process_fusion_and_chrome_sync.md) 的窗口交接同归 W023，按 [本篇第 682 行](46_synthesis_dedup_and_conflict_resolution.md) 分验冷启、热切与偏好故障，保留普通浮窗订阅。

#### F46-02 · audit 的上游对账

`tools/webtoapp/integration.py:96-100`

```python
    actual = entries(UPSTREAM)
    if lock["revision"] != REVISION or actual != expected:
        changed = sorted(k for k in actual.keys() | expected.keys()
                          if actual.get(k) != expected.get(k))
        raise ValueError(f"Unreviewed upstream source change: {changed[:12]}")
```

登记集与实际树、固定修订均须相符。[本篇第 690 行](46_synthesis_dedup_and_conflict_resolution.md) 的条件性登记不构成本轮授权，按 [48 第 206、226 行](48_synthesis_redlines_and_compatibility_audit.md) 与 [50 第 178、860 行](50_synthesis_execution_work_orders.md) 收归 W028，五单的 24 条上游定位仅取证，来源锁和补丁登记只读。

#### F46-03 · kapt 的两个处理器

`apps/android/build.gradle.kts:1618-1622`

```kotlin
    kapt(libs.room.compiler) // 使用kapt代替ksp

    // ObjectBox
    implementation(libs.objectbox.kotlin)
    kapt(libs.objectbox.processor)
```

两个处理器共享当前配置。[01 第 150、158 行](01_gradle_build_kapt_dependency.md) 的隔离试验须等 [21 第 176 行](21_room_schema_indices_and_migrations.md) 先冻结原处理器证据，按 [50 第 174、255 行](50_synthesis_execution_work_orders.md) 由 W024 持脚本、W090 交实验差异，ObjectBox 版本、UID 和备份不动。

#### F46-03 · AppDatabase 的 exportSchema

`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90-91`

```kotlin
    version = AppDatabase.CURRENT_SCHEMA_VERSION,
    exportSchema = false
```

同文件第 1402 行定义版本 37，注解当前关闭导出。按 [48 第 209 行](48_synthesis_redlines_and_compatibility_audit.md) 先取原 kapt 的结构与旧库重开结果，缺这一组对照时不能把差异归给新处理器。

#### F46-04 · KiyoriSlider 的设置页调用

`apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:724-729`

```kotlin
            KiyoriSlider(
                value = value.coerceIn(valueRange.start, valueRange.endInclusive),
                onValueChange = onValueChange,
                valueRange = valueRange,
                accentColor = scheme.primary,
                inactiveTrackColor = scheme.primary.copy(alpha = 0.16f),
```

共用滑杆已在用，不能沿用早期数量重新派发整页替换。[50 第 234–236、1228 行](50_synthesis_execution_work_orders.md) 将 A/D 九项与 W076 的残差复验分开，测试和包体收益另据产品 docs/TODO/android_focus/index.md 第 8–13 行按样本复核。

补正第 592、608 行。按每个 UID 与路径的全部定位取非空文件摘要，171 组中 109 同、4 异、58 缺摘要，缺摘要不能计异。A/NA2 的 tools/nightmare_mobile/ui_adaptation.py 首条缺摘要，后两条均命中，故为 5/12，另 7 条未定，详见 [96 的逐项复算](96_integrated_findings_register.md#旧图逐项复算)。
