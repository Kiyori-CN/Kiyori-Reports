---
id: "96"
wave: 15
title: "百篇审计的增量归并与冲突裁决"
category: "跨域可靠性与百篇总验收"
scope: ["work/full-audit-2026-12-26/reports/", "10-重构与演进方案/2026-12-26_blueprint-*", "work/20261226-blueprint-*", "_catalog/", "_tracking/", "apps/android/", "libraries/reader/", "crates/kiyori_search/", "tools/nightmare_mobile/", "docs/doc-src/contracts/", ".github/workflows/", "ci/script/"]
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

# 96 百篇审计的增量归并与冲突裁决

**739 条领域发现对应 735 个主组，P0 / P1 / P2 为 1 / 433 / 301。** 第 46 篇的 371 组全部保留，后 45 篇新增 364 组。13 对新旧或新新发现有重合的第 4 章源码行，但都能构造一边成立、另一边仍失败的情形。单写同一文件、复用一次取数、复用一轮运行都不自动合并验收。

**历史修正。** A–E 仍有 27 个独立身份。按全部定位重算 171 个 UID 与文件组合，109 同、4 异、58 缺文件摘要。缺摘要项保留未定。唯一当期领域 P0 仍是 G345。页首两条 P2 只核交接方法。

[逐篇入口](#逐篇入口) · [完整主组](#主组总表) · [合并证明](#四组保留理由) · [交叉裁决](#十三对物理交点) · [既有文件归属](#与既有写集相交的文件) · [旧图](#旧图逐项复算) · [本篇发现](#4-发现清单findings) · [待验](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

交付根 `F:\Project\Kiyori-Reports\work\full-audit-2026-12-26`。产品根 `F:\Project\Kiyori`。两库 main 的 SHA 如页首。报告库未跟踪的交接目录独立于正式目录。已核双方 AGENTS、产品 CONTEXT、[总索引](../00_MASTER_INDEX.md)、[46](46_synthesis_dedup_and_conflict_resolution.md)、[48](48_synthesis_redlines_and_compatibility_audit.md) 和 [50](50_synthesis_execution_work_orders.md)。按产品 `docs/doc-src/contracts/legado_md3_reading.md:14-21`、`docs/doc-src/contracts/ai_execution.md:434-440` 分辨跨进程投影和工具展示名、协议名。源码静态可见的控制流和报告的整改设想分列。未运行脚本、构建、测试、设备或远端工作流，未读取子模块内容。完成状态仅指静态审计。

1. PowerShell 以 UTF-8 读 01–45、51–95 共 90 篇、5,370,744 字节，按二级标题限定第 4、8 章。第 4 章只收七列、首格去代码标记后为本篇完整 F、次格为 P 级的行，拆列保留转义竖线。V 取第 8 章首格开头的完整 V，兼容同格状态，不收标题、示例、其他篇引用或附录。表号前两位决定来源。所有行号均从含 YAML 第一行的物理行 1 算起。
2. 每个 F 取位置列内显式路径及其紧随的数字段，兼容连接号、逗号和顿号，独立文字中的裸行号不反推。1,385 次路径出现，展开 2,202 个区间，785 条不同路径，118 条跨篇出现。按同路径闭区间相交、来源篇不同、无序 F 对去重得 28 对，旧 15、增量 13。另扫附录各 F 的独占定位行，709 文件、1,434 段、6,387 行次，跨篇相交 15 对，含增量 3 对。摘录抽取范围不同，不能相互代替。未将这些数解释为可写文件数或实测覆盖。
3. 以第 46 篇五列表第三格拆出旧 F 到 G 的唯一映射，再依新篇号与原行序检查对象、触发和失败、能修正该失败的责任点、可封口的断言。四者一致才归入一个主组，保留所有附加分支。仅共用路径、回调、现象、方案或上位约束时，以单侧修复后的残余失败为反证。反向追到调用者、异名接口、来源和最终观察者，不能只靠位置查重。组级取成员最严重等级，未调整任一 F。无明确同根证据者独立保留。
4. 用第 50 篇的 796 个明确写入路径反查增量位置，区分负责验收的主单和实际改文件的人。再对照正式五份 JSON、原稿、工作 JSON、登记清单与处理状态。历史条目不改号、不回灌。综合篇 46–50 与 96 单列。后续 97–100 无领域输入权。

## 2. 现状量化画像与热点分布

| 分账 | F | 原 P0/P1/P2 | 主组 | 组 P0/P1/P2 | V | 减少 |
| --- | ---: | --- | ---: | --- | ---: | --- |
| 01–45 | 375 | 1/201/173 | 371 | 1/200/170 | 388 | 4 |
| 51–95 | 364 | 0/233/131 | 364 | 0/233/131 | 423 | 接旧 0，新内合并 0 |
| 领域合计 | 739 | 1/434/304 | 735 | 1/433/301 | 811 | 4 |

731 单项组加 4 双项组覆盖 739 个原号。P0/P1 共 434 组，原高优先级 435 条，另有两条 P2 随 G019、G020 同验。旧 91 张 W 只覆盖原 201 个高优先级主组的主责，不能据此前推新 233 组已排期。V 均保留原身份。以下按每个 F 首个显式路径分桶，路径数也仅计首锚。附录最密集的 `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt` 有 20 段，既含写回又含检索，不能按热度替代分级。

| 首锚目录或根文件 | 首锚文件 | F | P0/P1/P2 |
| --- | --- | --- | --- |
| apps | 324 | 492 | 0/287/205 |
| libraries | 120 | 173 | 0/108/65 |
| docs | 15 | 19 | 0/8/11 |
| extensions | 14 | 15 | 0/10/5 |
| tools | 9 | 15 | 0/7/8 |
| .github | 3 | 7 | 1/4/2 |
| crates | 4 | 7 | 0/4/3 |
| ci | 6 | 6 | 0/3/3 |
| buildSrc | 4 | 4 | 0/3/1 |
| build.gradle.kts | 1 | 1 | 0/0/1 |

### 逐篇入口

本篇起组按每组最早成员归属，转入更早组列标出对应 G。原编号末两位与首行加偏移可定位连续表；有空行时按编号检索。主表的文件末名只供速查，完整路径和范围以链接中的该 F 第三格为准。

| 报告与原文 | 第 4 章记录行 | F | P0/P1/P2 | V | 本篇起组 | 转入更早组 |
| --- | --- | --- | --- | --- | --- | --- |
| [01 Gradle 构建速度、KAPT→KSP 与 18 模块依赖目录治理](01_gradle_build_kapt_dependency.md) | 103–111 | 9 | 0/3/6 | 10 | 9 | — |
| [02 单测二阶提速与定向选测补盲](02_unit_test_parallelism_and_mapping.md) | 165–173 | 9 | 0/5/4 | 8 | 9 | — |
| [03 全进程冷启提速与 ContentProvider/Startup 深扫（增量深挖）](03_multiprocess_cold_start_and_init.md) | 132–139 | 8 | 0/4/4 | 10 | 8 | — |
| [04 跨进程视觉/转场/任务栈融合补盲（增量深挖）](04_cross_process_fusion_and_chrome_sync.md) | 86–92 | 7 | 0/4/3 | 8 | 6 | G020 |
| [05 多进程 IPC 健壮性、跨进程存储竞态与进程死亡恢复](05_multiprocess_ipc_storage_and_leases.md) | 106–116 | 11 | 0/7/4 | 11 | 10 | G019 |
| [06 dsh-Go UI 规范长尾盲区复核（增量深挖）](06_dsh_go_ui_coverage_gaps.md) | 84–90 | 7 | 0/2/5 | 7 | 7 | — |
| [07 Design Token 收口、LiquidGlass 性能/一致性与对比度审计](07_design_tokens_liquidglass_and_contrast.md) | 91–96 | 6 | 0/2/4 | 6 | 6 | — |
| [08 Android 15/16 Edge-to-Edge、窗口 Insets 与废弃系统 API 清查](08_edge_to_edge_insets_and_deprecated_apis.md) | 100–107 | 8 | 0/4/4 | 8 | 8 | — |
| [09 预测性返回（Predictive Back）与全仓 Back 仲裁审计](09_predictive_back_and_back_arbitration.md) | 109–115 | 7 | 0/4/3 | 8 | 7 | — |
| [10 大屏/平板/折叠屏/横屏、280dp 窄屏、2.0× 大字号与 RTL 布局审计](10_adaptive_layout_foldable_font_and_rtl.md) | 78–87 | 10 | 0/8/2 | 10 | 10 | — |
| [11 无障碍（TalkBack / 语义树 / 48dp 触控热区）全仓审计](11_accessibility_talkback_and_touch_targets.md) | 86–93 | 8 | 0/4/4 | 8 | 8 | — |
| [12 全应用空态、加载态、错误态、离线态与权限拒绝 UX 统一](12_error_empty_loading_and_permission_ux.md) | 100–107 | 8 | 0/4/4 | 8 | 8 | — |
| [13 音频焦点、MediaSession、触感反馈与减弱动效体系审计](13_audio_focus_mediasession_haptics_and_motion.md) | 105–112 | 8 | 0/5/3 | 9 | 8 | — |
| [14 Compose 重组热点、状态稳定性与列表虚拟化深度审计（增量深挖）](14_compose_recomposition_and_stability.md) | 571–578 | 8 | 0/4/4 | 9 | 8 | — |
| [15 Compose 后台 Flow 采集泄漏（collectAsState → collectAsStateWithLifecycle）审计](15_compose_lifecycle_flow_collection.md) | 86–91 | 6 | 0/2/4 | 8 | 6 | — |
| [16 结构化并发、CancellationException 吞噬与裸 Scope 清债](16_structured_concurrency_and_cancellation.md) | 90–95 | 6 | 0/3/3 | 7 | 6 | — |
| [17 主线程 I/O、runBlocking、锁竞争与 ANR 风险全仓审计（增量深挖）](17_main_thread_io_runblocking_and_anr.md) | 196–205 | 10 | 0/6/4 | 10 | 10 | — |
| [18 内存泄漏、BitmapFactory 无界解码与 onTrimMemory 治理](18_memory_leaks_bitmaps_and_trim_memory.md) | 209–216 | 8 | 0/4/4 | 6 | 8 | — |
| [19 配置变更、深浅色切换与后台杀进程状态恢复审计](19_process_death_and_state_restoration.md) | 106–114 | 9 | 0/6/3 | 10 | 9 | — |
| [20 后台功耗、WakeLock/前台服务（Android 14–16）与动态广播合规](20_battery_wakelock_fgs_and_broadcast_compliance.md) | 165–173 | 9 | 0/6/3 | 9 | 9 | — |
| [21 Room 数据库（`:app`/`:reader`/`:webtoapp`）索引、查询与全链迁移审计](21_room_schema_indices_and_migrations.md) | 139–146 | 8 | 0/5/3 | 8 | 8 | — |
| [22 ObjectBox（记忆/向量）与题库双 SQLite 引擎性能与并发审计](22_objectbox_and_questionbank_sqlite_audit.md) | 67–75 | 9 | 0/6/3 | 9 | 9 | — |
| [23 备份/恢复协议、崩溃自愈与敏感凭据隔离复审](23_backup_restore_recovery_and_cred_isolation.md) | 99–105 | 7 | 0/5/2 | 7 | 7 | — |
| [24 磁盘缓存、临时产物、回收站与存储膨胀治理审计](24_disk_cache_temp_files_and_storage_quota.md) | 1110–1116 | 7 | 0/4/3 | 8 | 7 | — |
| [25 OkHttpClient 泛滥收口、连接泄漏与网络代理一致性审计](25_okhttp_pooling_and_proxy_consistency.md) | 189–195 | 7 | 0/5/2 | 7 | 7 | — |
| [26 静态资产去重、转 WebP 与按需交付深度评估（增量深挖）](26_apk_size_assets_native_and_ondemand_audit.md) | 102–108 | 7 | 0/2/5 | 7 | 7 | — |
| [27 全仓 R8/ProGuard Keep 精简与死依赖/传递依赖审计（增量深挖）](27_r8_proguard_keep_rules_and_dead_deps.md) | 123–129 | 7 | 0/3/4 | 8 | 7 | — |
| [28 AI 对话执行链路、流提交、中断恢复与多引擎融合审计](28_ai_chat_execution_streaming_and_engines_audit.md) | 91–96 | 6 | 0/3/3 | 7 | 6 | — |
| [29 子智能体编队、对话项目/计划模式与完整审计链路体检](29_subagent_workspace_plan_and_audit_trail.md) | 77–82 | 6 | 0/3/3 | 6 | 6 | — |
| [30 共享浏览器、WebView 安全与生命周期、下载器与广告拦截审计](30_browser_webview_downloader_and_adblock_audit.md) | 81–87 | 7 | 0/3/4 | 8 | 7 | — |
| [31 播放器、小窗、音乐、剪辑与图片编辑工作台边缘态审计](31_media_player_music_editor_and_studio_audit.md) | 76–85 | 10 | 0/8/2 | 10 | 10 | — |
| [32 文件管理、文档工作台、题库、天气、语音与性能监控审计](32_files_docs_qbank_weather_stt_perfmon_audit.md) | 74–84 | 11 | 0/7/4 | 11 | 11 | — |
| [33 账号中心、权益门禁、AI 控屏与番剧/哔哩哔哩模块审计](33_accounts_entitlements_screen_control_anime_audit.md) | 68–76 | 9 | 0/5/4 | 10 | 9 | — |
| [34 空安全崩溃隐患、日期 Locale 与单调时钟陷阱全仓审计（增量深挖）](34_null_safety_exceptions_and_date_locale_audit.md) | 5058–5066 | 9 | 0/5/4 | 9 | 9 | — |
| [35 Android 安全边界、组件暴露、TLS/PendingIntent 与裸日志审计（增量深挖）](35_security_components_crypto_and_log_redaction.md) | 105–112 | 8 | 0/3/5 | 8 | 8 | — |
| [36 7 语种真·国际化闭环与全仓硬编码中文抽取方案](36_i18n_hardcoded_strings_and_locale_parity.md) | 606–613 | 8 | 0/5/3 | 8 | 8 | — |
| [37 apps/android/lint-baseline.xml 全量告警分级清零路线](37_lint_baseline_702_triage_and_burn_down.md) | 110–118 | 9 | 0/5/4 | 10 | 9 | — |
| [38 资源/资产/测试夹具与长尾死代码安全盘点（增量深挖）](38_dead_code_dead_pages_and_junk_files_triage.md) | 105–110 | 6 | 0/1/5 | 7 | 6 | — |
| [39 剩余 177 条长尾架构违例与 Top 30 巨石文件同包拆分（增量深挖）](39_architecture_boundaries_and_monolith_splitting.md) | 72–79 | 8 | 0/5/3 | 10 | 8 | — |
| [40 Rust 四个 Crate 的工程安全、JNI 可靠性与性能审计](40_rust_crates_safety_clippy_and_ffi_audit.md) | 138–145 | 8 | 0/2/6 | 8 | 8 | — |
| [41 7 个 C/C++ 原生库、JNI 边界安全与 16 KB 对齐审计](41_cpp_native_libs_jni_and_16kb_audit.md) | 95–103 | 9 | 0/5/4 | 10 | 9 | — |
| [42 内置 JS/TS 扩展包（`extensions/` 与 `assets/packages/`）专项审计](42_extensions_js_ts_ecosystem_audit.md) | 161–167 | 7 | 0/4/3 | 8 | 7 | — |
| [43 WebChat 前端与 Codex/Antigravity 配套运行时审计](43_webchat_and_companion_runtimes_audit.md) | 71–82 | 12 | 0/7/5 | 12 | 11 | G121 |
| [44 CI/脚本制度、质量门禁完整性与防退化契约测试蓝图](44_ci_governance_and_contract_guard_blueprint.md) | 91–100 | 10 | 1/5/4 | 10 | 10 | — |
| [45 领域契约与用户指南深度内容漂移核查（增量深挖）](45_markdown_docs_drift_and_todo_governance.md) | 137–154 | 18 | 0/8/10 | 12 | 17 | G315 |
| [51 阅读分页、字符边界与语义位置回读](51_reader_pagination_semantic_offsets.md) | 102–108 | 7 | 0/4/3 | 8 | 7 | — |
| [52 阅读翻页手势、仿真卷页与取消结算](52_reader_page_turn_state.md) | 80–83 | 4 | 0/2/2 | 6 | 4 | — |
| [53 本地书籍多格式导入、章节寻址与重开](53_reader_local_import_formats.md) | 87–97 | 11 | 0/9/2 | 11 | 11 | — |
| [54 书源解析、链式规则与分页去重](54_reader_rule_extraction.md) | 94–101 | 8 | 0/6/2 | 9 | 8 | — |
| [55 离线章节队列、公平调度与缓存对账](55_reader_offline_queue.md) | 103–112 | 10 | 0/7/3 | 11 | 10 | — |
| [56 WebDAV 阅读进度、多端冲突与同步回执](56_reader_webdav_progress.md) | 74–83 | 10 | 0/7/3 | 11 | 10 | — |
| [57 订阅源更新、文章去重与已读收藏一致性](57_reader_rss_subscriptions.md) | 87–97 | 11 | 0/9/2 | 12 | 11 | — |
| [58 漫画跨章加载、双页布局与阅读位置](58_reader_manga_session.md) | 90–99 | 10 | 0/8/2 | 11 | 10 | — |
| [59 漫画翻译图层、坐标变换与模型可用性](59_reader_manga_translation.md) | 83–90 | 8 | 0/6/2 | 9 | 8 | — |
| [60 多角色朗读、分段音轨与试听缓存](60_reader_cast_speech_segments.md) | 71–81 | 11 | 0/8/3 | 12 | 11 | — |
| [61 对话归档、回收站与历史还原](61_chat_archive_lifecycle.md) | 80–87 | 8 | 0/6/2 | 8 | 8 | — |
| [62 多模态附件、引用与请求绑定](62_multimodal_attachment_binding.md) | 95–101 | 7 | 0/4/3 | 9 | 7 | — |
| [63 人设、群聊与提示词激活](63_persona_prompt_activation.md) | 85–94 | 10 | 0/7/3 | 12 | 10 | — |
| [64 推理请求并发、限流与配置换代](64_provider_quota_scheduling.md) | 90–97 | 8 | 0/4/4 | 10 | 8 | — |
| [65 令牌计量、费用与统计对账](65_usage_cost_reconciliation.md) | 107–114 | 8 | 0/5/3 | 10 | 8 | — |
| [66 托管搜索引用、来源与证据卡片](66_hosted_search_provenance.md) | 75–82 | 8 | 0/5/3 | 10 | 8 | — |
| [67 长期记忆自动保存、重建与增量确认](67_memory_rebuild_autosave.md) | 72–82 | 11 | 0/9/2 | 12 | 11 | — |
| [68 记忆检索评分、知识切片与分页稳定性](68_memory_retrieval_ranking.md) | 89–96 | 8 | 0/5/3 | 10 | 8 | — |
| [69 工具调用登记、同意与结果投递](69_tool_invocation_ledger.md) | 91–95 | 5 | 0/2/3 | 8 | 5 | — |
| [70 长对话摘要、裁剪与上下文重放](70_conversation_compaction.md) | 78–85 | 8 | 0/5/3 | 10 | 8 | — |
| [71 工作流依赖、失败传播与定时触发](71_workflow_dag_schedule.md) | 93–100 | 8 | 0/7/1 | 9 | 8 | — |
| [72 工具包发现、注册与热重载](72_toolpkg_registry_reload.md) | 72–79 | 8 | 0/6/2 | 9 | 8 | — |
| [73 扩展钩子次序、预算与界面回执](73_toolpkg_hook_delivery.md) | 90–97 | 8 | 0/6/2 | 10 | 8 | — |
| [74 MCP 部署状态、共享连接与工具目录](74_mcp_session_state.md) | 68–74 | 7 | 0/5/2 | 7 | 7 | — |
| [75 扩展市场下载、安装标识与本地状态](75_market_install_consistency.md) | 78–84 | 7 | 0/6/1 | 8 | 7 | — |
| [76 工作区文本编辑、差异复核与撤销](76_workspace_editor_integrity.md) | 57–65 | 9 | 0/6/3 | 10 | 9 | — |
| [77 浏览器用户脚本的更新、启停与同步](77_userscript_lifecycle.md) | 75–80 | 6 | 0/3/3 | 6 | 6 | — |
| [78 浏览器书签导入、目录合并与回读](78_browser_bookmarks_merge.md) | 89–93 | 5 | 0/1/4 | 7 | 5 | — |
| [79 办公扩展工具协议与文件往返](79_office_extension_contract.md) | 73–82 | 10 | 0/7/3 | 11 | 10 | — |
| [80 外部对话任务、排队与流式回执](80_external_chat_job_settlement.md) | 84–89 | 6 | 0/4/2 | 8 | 6 | — |
| [81 本地生图模型、断点传输与安装确认](81_local_model_transfer.md) | 72–81 | 10 | 0/5/5 | 11 | 10 | — |
| [82 Anima 画布、原生推理与资源复用](82_anima_canvas_runtime.md) | 77–80 | 4 | 0/1/3 | 7 | 4 | — |
| [83 虚拟形象多后端渲染与情绪状态](83_avatar_renderer_lifecycle.md) | 70–77 | 8 | 0/5/3 | 9 | 8 | — |
| [84 本地音乐扫描、歌单与备份往返](84_music_library_roundtrip.md) | 84–90 | 7 | 0/4/3 | 8 | 7 | — |
| [85 字幕、弹幕时间轴与轨道切换](85_player_timed_text.md) | 65–69 | 5 | 0/3/2 | 7 | 5 | — |
| [86 哔哩哔哩列表、分集与收藏对账](86_bili_catalog_consistency.md) | 64–71 | 8 | 0/3/5 | 10 | 8 | — |
| [87 宿主语音合成队列、流式音频与中转](87_speech_queue_and_relay.md) | 75–86 | 12 | 0/8/4 | 12 | 12 | — |
| [88 悬浮对话模式切换与语音转写交接](88_floating_voice_handoff.md) | 83–88 | 6 | 0/4/2 | 8 | 6 | — |
| [89 代理配置切换、VPN 生命周期与进程回收](89_vpn_reconfiguration.md) | 79–85 | 7 | 0/6/1 | 8 | 7 | — |
| [90 文档批注、印刷坐标与编辑草稿](90_document_ink_print.md) | 63–72 | 10 | 0/6/4 | 11 | 10 | — |
| [91 文件文本窗口、分段替换与原件保护](91_file_text_write_semantics.md) | 64–72 | 9 | 0/6/3 | 10 | 9 | — |
| [92 代码检索、结果续页与跨端上下文](92_search_result_continuation.md) | 76–83 | 8 | 0/4/4 | 10 | 8 | — |
| [93 引导权限、设置检索与来源恢复](93_settings_onboarding_recovery.md) | 66–71 | 6 | 0/1/5 | 6 | 6 | — |
| [94 长对话自有列表、窗口分页与滚动锚点](94_chat_lazy_layout_anchor.md) | 83–91 | 9 | 0/4/5 | 11 | 9 | — |
| [95 可视化回答、结构化渲染与回放](95_visual_answer_projection.md) | 94–103 | 10 | 0/4/6 | 11 | 10 | — |

### 治理分账

| 治理入口 | 原行 | F | P0/P1/P2 | V |
| --- | --- | --- | --- | --- |
| [46 跨报告去重、冲突仲裁与全局 Finding 总库](46_synthesis_dedup_and_conflict_resolution.md) | 651–654 | 4 | 0/3/1 | 6 |
| [47 全局 ROI 优先级矩阵与分阶段打磨总排期图](47_synthesis_priority_roadmap_and_roi_matrix.md) | 192–196 | 5 | 0/3/2 | 9 |
| [48 全方案红线、状态所有权与兼容性红队总复核](48_synthesis_redlines_and_compatibility_audit.md) | 153–159 | 7 | 0/4/3 | 10 |
| [49 防退化自动化守卫与最小验证命令总矩阵](49_synthesis_automated_guards_and_test_matrix.md) | 81–85 | 5 | 0/3/2 | 8 |
| [50 面向后续主开发机实施期的《无冲突可执行工单总集》](50_synthesis_execution_work_orders.md) | 97–101 | 5 | 0/3/2 | 8 |
| 96 本文 | 第 4 章 | 2 | 0/0/2 | 4 |

46–50 合计 26 F（0/16/10）、41 V。加本篇后 28 F（0/16/12）、45 V。第 46 篇的四条直接取证另见其文末，G 行没有治理 F。跨篇验收可共享同一候选下的原始观测，仅逐 V 判定结果。

### 主组总表

前 371 行沿用第 46 篇对象及处理口径，附原发现根因，前置原主单或原报告责任人。增量第四格给来源定位与根因，第五格给本组责任和独立判据。两位篇号指该篇第 5 章对应 F 的维护者承担验收，W 编号只约束相应物理文件，具体交叉文件见后表。主责不产生额外写权。已被第 48 篇否决的写入全部按其替代范围执行。每个 F 仅在下表第三列登记一次。

| 主组 | 级别 | 主归属 F | 对象与问题 | 唯一责任与收口或合并依据 |
| --- | --- | --- | --- | --- |
| G001 | P1 | F01-01 | `GenerateShellStringsTask.kt` · generate() 在执行期访问 project.rootProject，配置缓存存在明确不兼容调用，适配器会再生成。任务依赖未注入 | W008 · 构建逻辑注入根路径并同步适配生成器 |
| G002 | P1 | F01-02 | `SyncNativeExecutableJniLibsTask.kt` · 同一输入树若有多个同 ABI 同名候选，会按遍历顺序覆盖，缺个别 ABI 也没有逐项检查。输入范围和产物唯一性 | W008 · 原生同步任务逐 ABI 校验候选唯一性 |
| G003 | P1 | F01-03 | `GenerateWebToAppProtoTask.kt` · 删除或改名输入后，旧 Java 或壳资产有机会留在生成目录，影响增量与全新构建一致性。输出目录缺少镜像语义 | W008 · 工坊生成任务声明并对账输出集 |
| G004 | P2 | F01-04 | `build.gradle.kts` · 无 --tests 且存在调试测试任务时，配置期查找任务并扫描测试源码，非测试请求也可能付费。测试分类耦合配置 | 01 维护者 · 阅读分池按实际测试请求延迟扫描 |
| G005 | P2 | F01-05 | `build.gradle.kts` · preBuild 直接依赖 release 模板，可能扩大到不消费资产的编译请求。制品生产与消费接线过宽 | 01 维护者 · 工坊仅向消费模板的任务挂依赖 |
| G006 | P2 | F01-06 | `build.gradle.kts` · Room 与 ObjectBox 共用 KAPT，metadata 注释仍讲 2.8.4。仅拆 Room 仍要生成 KAPT stub，收益未知。缺少按处理器验收 | 01 维护者 · 宿主构建保留 ObjectBox 处理器，分测 Room |
| G007 | P2 | F01-07 | `build.gradle.kts` · 43 条字面异版跨嵌入库和独立壳，缺少按最终消费图的例外清单。版本归属与图核验 | 01 维护者 · 版本目录按最终消费图列例外 |
| G008 | P2 | F01-08 | `build.gradle.kts` · 脚本闭包捕获辅助函数与常量，Debug 包有多个收尾读取者，配置缓存序列化及重复 I/O 待测。任务类型和输入边界 | 01 维护者 · 宿主 Variant 实测缓存及收尾读次数 |
| G009 | P2 | F01-09 | `build.gradle.kts` · 应用和库重复 finalizeDsl，脚本与检查器对模块深度和配置位置的假设不一致。Convention Plugin 与守卫缺口 | 01 维护者 · 根构建约定统一模块发现与检查口径 |
| G010 | P1 | F02-01 | `select_targeted_tests.py` · 工具箱前缀命中后漏掉同模块直调及两跳界面测试。名称与消费关系不一致 | W003 · 选测器补工具箱两跳消费者 |
| G011 | P1 | F02-02 | `select_targeted_tests.py` · 阅读设计映射不含主应用的版本与外观接收回归。目标缺模块维度 | W003 · 选测器补阅读到宿主反向测试边 |
| G012 | P1 | F02-03 | `select_targeted_tests.py` · 共享运行时契约只选宿主，两个配套运行时的直接消费者都缺席。未注册共享输入反向边 | W003 · 选测器加入两个配套模块 |
| G013 | P1 | F02-04 | `select_targeted_tests.py` · 图片生成上游语言资源只选宿主，模块自己的本地化断言不执行。生成资源缺来源映射 | W003 · 选测器补上游语言直达模块用例 |
| G014 | P1 | F02-05 | `Round2DownloadVerificationTest.kt` · 定时取消缺少阶段证明，可能在进入退避前即通过。用经过时间代替状态 | W009 · 下载测试以到达退避为取消前提 |
| G015 | P2 | F02-06 | `AppConfigStore.kt` · 25 套共享同类生命周期障碍，直接解隔离有旧状态风险。常驻收集器超出夹具寿命 | 02 维护者 · 阅读夹具先复原共享状态再放池 |
| G016 | P2 | F02-07 | `build.gradle.kts` · 只认文件词法，缺少可审计的例外与助手传递规则。粒度与清理证据脱节 | 02 维护者 · 阅读分池覆盖助手间接污染 |
| G017 | P2 | F02-08 | `VirtualDisplayRegistryAndResolverTest.kt` · runTest 内仍有真实 IO 和固定等待，UI 另有轮询。混用多个时钟 | 02 维护者 · 异步测试以信号替换固定等待 |
| G018 | P2 | F02-09 | `build.gradle.kts` · 任一任务的 --tests 都关闭阅读分池，用定向命令无法证实热池安全。任务过滤与测量口径耦合 | 02 维护者 · 阅读 Gradle 分池用无过滤复测 |
| G019 | P1 | F03-01、F05-08 | `KiyoriApplication.kt` · attach 早于恢复读取语言，镜像未命中时多进程同步读库并回写，可发布旧值。恢复次序与进程准入、读路径有写副作用 | W023 · 偏好发布归主进程，启动准入先恢复、禁子进程回写。同一镜像未命中链，同时验无窗口进程准入 |
| G020 | P1 | F03-02、F04-05 | `KiyoriUtilityTheme.kt` · 崩溃和救援窗口先以浅色组合再订阅宿主偏好，受故障源牵连且热切可能不同步。故障隔离、救援窗口取值边界不清 | W023 · 诊断入口只读已确认的同版投影。同一窗口取值替换，同时验故障隔离和冷热首帧 |
| G021 | P1 | F03-03 | `FFmpegRuntimeService.kt` · 服务绑定和首提交两次执行保留算法，Binder 还同步建文件及写入器。首次受理与维护耦合 | W043 · FFmpeg 服务将保留算法收为一次，分测首提交 |
| G022 | P1 | F03-04 | `PlayerRuntimeService.kt` · 首次采样阻塞 ready 且采样抛错时已注册回调可能失去可释放引用。注册与释放次序 | W041 · 播放网络观察先保释放句柄再采样 |
| G023 | P2 | F03-05 | `CrashProcessIdentity.kt` · 低 API 在 attach 依赖尚未就绪的 applicationContext，普通路径重复身份解析。上下文时点与重复探测 | 03 维护者 · 宿主 attach 在旧 API 复用已确认身份 |
| G024 | P2 | F03-06 | `WorkspaceDocumentsProvider.kt` · 无 SAF 访问也可能建目录和提前加载诊断开关，创建结果未核实。组件安装副作用 | 03 维护者 · SAF 提供方推迟到首个真实请求 |
| G025 | P2 | F03-07 | `KiyoriTtsBridgeProvider.kt` · TTS 首次 call 在方法分派前进入完整初始化，与首屏共用锁。非 Activity 首次请求放大 | 03 维护者 · TTS 服务先判方法再进必要初始化 |
| G026 | P2 | F03-08 | `build.gradle.kts` · 仅去 Work 根，缺逐变体追溯所有 SDK 自动入口的守卫。合并证据不足 | 03 维护者 · 清单守卫逐变体解释自动入口 |
| G027 | P1 | F04-01 | `ImageEditorActivity.kt` · 进程重建时已消费的 EDIT 可恢复文档却失去向调用方返回的入口。请求去重与活动文档关联脱节 | W035 · 图片编辑入口恢复本次返回身份 |
| G028 | P1 | F04-02 | `PlayerActivity.kt` · 旧全屏窗 finishing 后可按当前展示态关闭后继全屏会话。窗口生命周期无代际 | W042 · 全屏关闭按当前窗口租约比较 |
| G029 | P1 | F04-03 | `KiyoriTheme.kt` · 多窗口热切或编辑页冷入时，尚未齐备或过时的设置可能获得更高发布序号。发布前缺少统一输入与新鲜度校验 | W023 · 主题发布按完整设置修订拒旧 |
| G030 | P1 | F04-04 | `PlayerActivity.kt` · 独立全屏根缺少宿主禁用触感和减弱动效投影，两个播放根也无宿主字体来源。误将组合继承视为进程共享 | W042 · 播放根消费宿主已确认外观偏好 |
| G031 | P2 | F04-06 | `AndroidManifest.xml` · 日间启动窗为白而全屏画布黑。小窗恢复与旧 VIEW 转发共用同一 Activity，改变启动色影响两者。启动主题复用与转场验收缺口 | 04 维护者 · 播放器入口分测恢复与旧 VIEW |
| G032 | P2 | F04-07 | `CrashReportActivity.kt` · 报告交接完成和播放器真正恢复是两个结果，跨任务返回若只看报告已解决会误判。缺少任务与业务双重验收 | 04 维护者 · 崩溃交接与会话恢复分别留回执 |
| G033 | P1 | F05-01 | `DataMaintenanceCoordinator.kt` · 主设置和修复进程可各持局部维护锁，替换同名库时其他 owner 仍可能开着文件。排他范围 | W022 · 维护协调器证明所有进程静默后换库 |
| G034 | P1 | F05-02 | `PlayerRuntimeConnection.kt` · 非预期失联先清 isBound，未对称解绑。旧死亡通知也可能落到新代。连接身份 | W041 · 播放连接按代对称解绑 |
| G035 | P1 | F05-03 | `FFmpegRuntimeClient.kt` · 超过 2.5 秒未确认停止仍撤销导出目录，可能与在途原生读写交错。取消与释放 | W043 · FFmpeg 确认停止后再撤目录 |
| G036 | P1 | F05-04 | `SandboxFilesystemContract.kt` · 两个配套服务最多 2,000 项目录列表可形成超大单笔字符串回复。聚合字节预算 | W045 · 配套文件服务按编码字节限制批次 |
| G037 | P1 | F05-05 | `MusicSourceClient.kt` · 热会话传输或回复错误会重新初始化并再发原操作，存在重复外部请求窗口。结果未知重放 | W046 · 音乐来源按提交边界禁盲重放 |
| G038 | P1 | F05-06 | `SpeechToTextScreen.kt` · 转写全文直接交给 chooser，阅读选段也先传后截，长文本可能使交接失败。Intent 发端预算 | W047 · 分享方交接前校验容量与授权 |
| G039 | P1 | F05-07 | `FFmpegRuntimeService.kt` · 存活 Binder 的终态发送失败仅记日志，等待者无独立完成证据。普通 RemoteException 也会按进程死亡清整代。终态传输与死亡混淆 | W043 · FFmpeg 客户端区分单次终态与整代死亡 |
| G040 | P2 | F05-09 | `NodeServiceClient.kt` · 重启等待可能消费旧连接已完成的 deferred，接着过早重发启动。重连代际 | 05 维护者 · Node 重启等新连接确认 |
| G041 | P2 | F05-10 | `PerformanceMonitorService.kt` · 覆盖层变更排队，调用方立即读取旧状态停服。旧异步停止也可能终止新 startId。命令与状态不同步 | 05 维护者 · 性能服务按 startId 结算覆盖层 |
| G042 | P2 | F05-11 | `MpvPlayerEngine.kt` · 轨道、章节完整聚合进 onFileLoaded，未见总帧上限，异常媒体可能丢加载回执。负载边界 | 05 维护者 · 播放器桥按整帧核算轨道与章节 |
| G043 | P1 | F06-01 | `DataRecoveryViewModel.kt` · 新查询为空、失败或正在运行时可保留上次结果，表头未标来源，可能误导救援判断。结果与提交缺少关联 | W077 · 救援查询显示代际、来源及失败 |
| G044 | P1 | F06-02 | `FileManagerArchivePasswordVaultUi.kt` · 保存或单删成功后若重读异常，界面分别宣称未覆盖、原记录保留。写入终态和展示刷新混用 | W038 · 密码库分开写入与刷新回执 |
| G045 | P2 | F06-03 | `FileManagerArchiveUi.kt` · 解锁、密码箱、子确认可同时存在，历史清空也在模态抽屉外另挂确认。背景焦点与退场待验。多个独立显示条件 | 06 维护者 · 归档界面串行模态焦点与返回 |
| G046 | P2 | F06-04 | `ToolPkgDesktopWidgetConfigActivity.kt` · 枚举前已满足无组件提示条件，保存失败直接结束为取消，缺少失败说明。空、等待、失败混淆 | 06 维护者 · 桌面组件配置区分枚举、失败与取消 |
| G047 | P2 | F06-05 | `KiyoriPermissionDisclosure.kt` · 首启组头按适用项、行按全目录，设置筛选后组头仍朗读整组统计，没有标明统计范围。展示集合不同 | 06 维护者 · 权限目录统一可见项统计和朗读 |
| G048 | P2 | F06-06 | `MusicDiscoveryUi.kt` · 两处首载主要用色块表达，阅读占位未见显式减弱动效分支。加载状态缺少独立说明 | 06 维护者 · 音乐与阅读占位具名并响应减弱偏好 |
| G049 | P2 | F06-07 | `FileManagerChrome.kt` · 三个刷新入口对忙态的表达不同，选择条另有仅 40dp 最低布局的取消入口。动作可用性与布局分散 | 06 维护者 · 文件工具栏统一忙态与取消热区 |
| G050 | P1 | F07-01 | `BubbleAiMessageComposable.kt` · 减少透明时背景可能被清空，兄弟正文继续继承祖先色，深浅壁纸下存在可读性风险。画面分支晚于容器填色决策 | W085 · 消息气泡成对核验实际前景与背景 |
| G051 | P1 | F07-02 | `QuestionBankSharedUi.kt` · 暗色对错字母、浅色错误题号共三组低于 4.5。状态色同时充当底和字 | W082 · 题库配色复算三组文本对比 |
| G052 | P2 | F07-03 | `AppScaffold.kt` · 内容采样被明确关闭后仍创建内容源并与背景合并，实际成本待测。创建条件与挂载条件不同 | 07 维护者 · 宿主脚手架关闭采样时不建闲置源 |
| G053 | P2 | F07-04 | `WtaTokens.kt` · 工坊声称严格对齐，卡与控件仍为 16/12dp，宿主两者均 14dp。名称复用未核值 | 07 维护者 · 工坊设计层核对宿主语义令牌 |
| G054 | P2 | F07-05 | `MusicDiscoveryUi.kt` · 歌单卡剪裁、容器和封面重复写 14dp，圆角维护可分叉。内容轮廓与通用卡边界混合 | 07 维护者 · 歌单卡复用圆角来源 |
| G055 | P2 | F07-06 | `VirtualDisplayOverlay.kt` · 两个独立浮窗取系统深浅，用户强制相反主题时与宿主有分歧条件。窗口根自行选主题 | 07 维护者 · 浮窗消费已确认主题 |
| G056 | P1 | F08-01 | `ReaderHostAiChatActivity.kt` · 回跳聊天固定窗口，经典输入缺外层 IME，收键盘时底部也可能与系统导航重合。复用页面遗漏宿主策略 | W079 · 阅读回跳窗口统一承担底部避让 |
| G057 | P1 | F08-02 | `AIChatScreen.kt` · 已留导航高度后 Agent 再平移完整 IME，三键下可能空出一个导航高度。绝对量混用剩余量 | W079 · Agent 输入区扣除已消费导航高度 |
| G058 | P1 | F08-03 | `WebSessionUserscriptEditor.kt` · IME 出现后符号行变成底部操作，当前容器只避顶部。覆盖页与正文边界不同 | W079 · 脚本编辑器让底部符号行可见 |
| G059 | P1 | F08-04 | `KiyoriDraggableBottomDrawer.kt` · 独立抽屉、主胶囊和分体栏的默认横向几何未并入挖孔，可能影响两端操作。共享组件默认边不完整 | W079 · 抽屉与栏位核对横向安全区 |
| G060 | P2 | F08-05 | `ReadBookController.kt` · R 及以上仍在 controller 后重写旧位掩码，菜单切换时可能重置图标或可见性。兼容分支非互斥 | 08 维护者 · 阅读控制器按 API 单路写系统栏 |
| G061 | P2 | F08-06 | `UIDebuggerViewModel.kt` · 内部尺寸代替实际原点，旋转、分屏、隐藏栏时可能高亮错位，另有悬浮拖拽和虚拟屏同源假设。坐标系混用 | 08 维护者 · 调试器按真实窗口原点映射 |
| G062 | P2 | F08-07 | `DocumentWorkbenchHost.kt` · 窗口颜色写入缺少按系统和窗口类型分层的验收，无法由赋值推断最终背景。平台契约变化 | 08 维护者 · 各窗口区分背景绘制和系统合成 |
| G063 | P2 | F08-08 | `ScreenCaptureActivity.kt` · 旧结果通道 onCreate 无重建区分，回调内延迟工作与旧 Activity 生命周期脱节，需防重复请求和陈旧回执。授权生命周期 | 08 维护者 · 投屏入口用请求身份拒绝旧回执 |
| G064 | P1 | F09-01 | `KiyoriSheetNavigator.kt` · 从搜索结果进详情的退场帧，旧 Browse 仍有机会先清查询。拦截表缺少当前子路由资格 | W078 · 详情切换仅栈顶消费返回 |
| G065 | P1 | F09-02 | `AppContent.kt` · 前一页仍能退网页或请求退路由，个别设置页也只看脏态。组合与前台权限未逐条绑定 | W078 · 壳路由只使前台处理器生效 |
| G066 | P2 | F09-03 | `MainActivity.kt` · 两套确认计时、提示及不同退出范围。兼容入口与 Shell 重复持有退出判定 | 09 维护者 · 主壳单独持有根退出计时 |
| G067 | P1 | F09-04 | `PageKeyEvents.kt` · 旧回执可能被解释成允许回退，迟到回执可能落到新请求。异步消费结果缺窗口与请求身份 | W028 · 工坊页面回执绑定本次请求 |
| G068 | P2 | F09-05 | `BookshelfScreen.kt` · 取消路径在原作用域内做挂起恢复，提交后的取消也可能试图反向动画。手势与提交后动画共用异常边界 | 09 维护者 · 书架分开取消恢复和提交后清理 |
| G069 | P1 | F09-06 | `ShellWebViewNavigation.kt` · 同一进程不同窗口可能共享退出确认时间或历史步进防重。进程级计时与窗口生命周期错位 | W028 · 工坊网页壳按窗口隔离计时与步进 |
| G070 | P2 | F09-07 | `BottomWebViewDialog.kt` · 两个独立窗口的分层处理只显式接键盘事件，手势等价性缺证据。输入覆盖与窗口契约缺口 | 09 维护者 · 网页对话框逐层核验手势与实体键 |
| G071 | P1 | F10-01 | `AgentChatInputSection.kt` · 280dp 排队态的模型胶囊无法同时容下固定装饰与名称。先分配操作组 | W079 · 输入区实测模型名与装饰分配 |
| G072 | P1 | F10-02 | `FileManagerDualPane.kt` · RTL 时首项在右，语义仍称左栏，同步提示与视觉位置可能相反。物理身份混用逻辑顺序 | W080 · 文件双栏按逻辑侧统一提示 |
| G073 | P1 | F10-03 | `DocumentOfficeChrome.kt` · 段落六命令在窄屏分配不足，尾端增加缩进最易受压。纵向滚动不解决横向排布 | W081 · 文档段落六操作均可达 |
| G074 | P1 | F10-04 | `QuestionBankPracticeScreen.kt` · 错题非提交态五项缺少独立 48dp 宽度，已藏、翻题单行承压。分支插槽未参与预算 | W082 · 题库五项分别核对触控矩形 |
| G075 | P1 | F10-05 | `QuestionBankPracticeScreen.kt` · 横屏大字号下，滑动设置与勘误入口可能落在正文可见区外。独立弹窗无滚动正文 | W082 · 题库短高下保证末项滚达 |
| G076 | P1 | F10-06 | `WebSessionBrowserTopBar.kt` · 搜索引擎三列单行，短高或软键盘下末排缺少滚达路径。覆盖层不继承历史区避让 | W079 · 浏览器搜索选择器容纳键盘和末排 |
| G077 | P1 | F10-07 | `StudioTimelineView.kt` · RTL 条件下片段、针与刻度、拖动的方向可能不一致。相对偏移与物理 x 混用 | W083 · 剪辑时间轴统一绘制与手势方向 |
| G078 | P1 | F10-08 | `MediaStudioScreen.kt` · 横屏宽分支剩余高度小，工具条可能挤尽轨道视口。等比切高缺少内容下限 | W083 · 剪辑横屏保留轨道操作高度 |
| G079 | P2 | F10-09 | `FileManagerFittedText.kt` · 窄栏长时间、大小、只读元数据的实际字宽与缩后可读性未闭环。单次比例推算 | 10 维护者 · 文件元数据按真实字宽验收 |
| G080 | P2 | F10-10 | `FileManagerDualPane.kt` · 展开窗口按整块区域平分或按比例分配，未显式排除中间分离带。缺少局部可用区域输入 | 10 维护者 · 双栏按折叠遮挡区分配 |
| G081 | P1 | F11-01 | `ConversationWorkbench.kt` · 目录操作与移除路径没有独立名称，选择项目时勾号只传达视觉状态。业务分支与名称分离 | W084 · 项目工作台具名并公开勾选状态 |
| G082 | P1 | F11-02 | `ConversationChangesTab.kt` · 两个缩放按钮缺名，复位只显示百分比，变更跳转按钮彼此过近。紧凑工具栏未分离视觉与操作 | W084 · 变更页分离操作热区与缩放语义 |
| G083 | P1 | F11-03 | `PlayerProgressSlider.kt` · 三处播放页共用绘图及拖动，没有可调节范围与动作。纯指针输入 | W074 · 播放器提供范围与调整动作 |
| G084 | P1 | F11-04 | `DocumentOfficeChrome.kt` · 六种颜色和四档笔宽仅靠图形区分，色块缺名、笔宽预设状态可能重叠。自绘选择器缺少选项契约 | W081 · 文档工具公开颜色与唯一笔宽状态 |
| G085 | P2 | F11-05 | `MarkdownBlock.kt` · 复制图标自身可点且空名，布局约 24dp，入口可达性待验。把装饰图标直接用作动作 | 11 维护者 · 消息复制入口具名并验收热区 |
| G086 | P2 | F11-06 | `KiyoriThemeCustomizationSection.kt` · 有色相与度数，浅色和深色同名，缺少可调节动作。描述替代了可执行性 | 11 维护者 · 主题编辑器区分深浅通道与可调动作 |
| G087 | P2 | F11-07 | `VirtualDisplayHeaderControl.kt` · 行点击与子开关各持操作，可能分成无开关状态的文字和无名开关。重复可交互节点 | 11 维护者 · 虚拟屏开关合并语义与动作 |
| G088 | P2 | F11-08 | `ChatHistoryProjectDrawer.kt` · 项目展开、置顶与当前项提示只在图形层，分区标题缺跳转标记。组合状态和导航结构缺失 | 11 维护者 · 历史抽屉公开展开与标题层级 |
| G089 | P1 | F12-01 | `PackageManagerScreen.kt` · 导入与导入后重读共用失败弹窗，可能将已写入说成失败，英文异常和堆栈可直接进入可复制详情。用字符串表达多阶段提交结果 | W039 · 包管理区分导入、刷新与脱敏详情 |
| G090 | P1 | F12-02 | `ChatHistoryManager.kt` · 切成员读消息或审计失败被当成空列表，当前会话已有的重试提示在外部视角失效。仓库与 UI 先后抹去失败 | W039 · 历史切成员区分读取失败和真空 |
| G091 | P1 | F12-03 | `ConversationSquadTab.kt` · 编队事件正文读取失败或仍在等待时可将摘要按“复制正文”复制。忽略载荷可用性与来源 | W039 · 编队复制动作只提交已读正文 |
| G092 | P1 | F12-04 | `OpenMeteoProvider.kt` · 在线异常随本地命中不同变成无匹配或无标识的部分结果，影响同名城市选择。来源状态在解析与合并时丢失 | W037 · 天气搜索区分部分成功和无匹配 |
| G093 | P2 | F12-05 | `PackageManagerScreen.kt` · 首次目录快照失败静默结束等待，脚本列表可能引导用户修改筛选或认为没有包。首次读取屏蔽失败，快照未就绪等同于空 | 12 维护者 · 包目录明确首载失败 |
| G094 | P2 | F12-06 | `SpeechToTextScreen.kt` · 麦克风被拒后只给关闭，若系统不再弹窗，继续点录音仍走同一请求。缺少拒绝原因对应的管理动作 | 12 维护者 · 录音页按权限结果分流 |
| G095 | P2 | F12-07 | `FileManagerCategoryScreen.kt` · 复制或移动选目录失败仍报零个文件夹，同路径不能就地重读。键只有路径，数量未受成功条件保护 | 12 维护者 · 目录选择保留原路径下重试 |
| G096 | P2 | F12-08 | `BubbleConfigViewModel.kt` · 两处气泡目录加载异常均清空样式，管理页甚至显示没有样式。读取契约未区分错误与内置项 | 12 维护者 · 气泡目录保留错误态 |
| G097 | P1 | F13-01 | `PlayerSession.kt` · 视频加载准入未检查焦点，小窗看到播放态后才申请，全屏缺显式拔耳机保护，存在短时发声或误恢复窗口。许可晚于意图 | W042 · PlayerSession 在发声前统一焦点准入 |
| G098 | P1 | F13-02 | `AudioPlayService.kt` · 焦点拒绝早退前已取锁，手动续播缺重新申请，临时恢复标志无清除路径。焦点生命周期分裂 | W049 · 阅读有声书服务对称释放锁并校验续播 |
| G099 | P1 | F13-03 | `QueuedTtsPlayback.kt` · 系统暂停可能既不完成当前句也不更新手动暂停态，后续排队请求可能等候。引擎与任务终态缺映射 | W050 · TTS 队列明确暂停与终结 |
| G100 | P1 | F13-04 | `WebSessionBrowserHost.kt` · 宿主选文和两个悬浮指示器直接走 View，关闭应用触感后仍可调用。总控覆盖缺口 | W072 · 宿主反馈入口服从总开关 |
| G101 | P1 | F13-05 | `KiyoriReaderChrome.kt` · 阅读收到偏好仍未把总控传到本地反馈与导航位移，独立选择振动偏好不能替代总控。桥接只传外观对象 | W072 · 阅读桥投影宿主总控 |
| G102 | P2 | F13-06 | `KiyoriMotion.kt` · 配置不变时系统动画倍率可能沿用旧值，影响显式减弱分支。缺失设置变化订阅 | 13 维护者 · 动效策略监听倍率失效 |
| G103 | P2 | F13-07 | `WaveVisualizer.kt` · 波形与加载圆点启动独立循环，应用内减弱后仍可能保留装饰运动。子组件遗漏减弱条件 | 13 维护者 · 装饰循环跟随减弱设置 |
| G104 | P2 | F13-08 | `TtsAudioPreview.kt` · 两种试听的焦点与拔耳机策略不同，离页释放不能覆盖在页路由突变。输出适配器策略分散 | 13 维护者 · 试听入口核对焦点及路由变更 |
| G105 | P1 | F14-01 | `BookshelfScreen.kt` · 无键派生闭包捕获首次普通 uiState 和旧 Pager，可能取错搜索分组、编辑摘要和回顶目标。快照与可观察状态混用 | W074 · 书架派生值随状态与 Pager 更新 |
| G106 | P1 | F14-02 | `CanvasMarkdownNodeRenderer.kt` · 布局按内容长度等输入复用，等长变化或样式变化可能沿用旧布局与语义文本。布局缓存输入不完整 | W085 · Markdown 布局键含内容与样式 |
| G107 | P1 | F14-03 | `StudioTimelineView.kt` · 播放头变化触发全轨吸附点去重排序，拖动回调还需核对新旧输入。动态标量与工程几何耦合 | W083 · 时间轴按轨道修订缓存吸附点 |
| G108 | P1 | F14-04 | `QuestionBankLibraryTab.kt` · 单卡展开全量题号，长题集进入视口时产生与总题量相关的组合和测量。虚拟化粒度过粗 | W082 · 题库卡片只组合可见题号 |
| G109 | P2 | F14-05 | `MessageDisplay.kt` · 倒序头插或筛选后序号变更会重置旧行身份，同时有全量中间集合。以展示位置代替来源身份 | 14 维护者 · 消息列表保持稳定行身份 |
| G110 | P2 | F14-06 | `FileManagerCopyUi.kt` · 按进度物化索引表，结束后多次扫描并在 any 内建集合。投影重复分配 | 14 维护者 · 文件复制界面增量投影进度 |
| G111 | P2 | F14-07 | `UpstreamModelPickerSheet.kt` · 未启用只看选中时，勾选仍可使非空查询重算，行按位置。筛选依赖过宽 | 14 维护者 · 模型选择器限定过滤依赖与行键 |
| G112 | P2 | F14-08 | `CanvasMarkdownNodeRenderer.kt` · 列表节点布局缓存未命中时重复构造固定 Regex。模式生命周期短 | 14 维护者 · Markdown 列表复用固定表达式 |
| G113 | P1 | F15-01 | `AIChatScreen.kt` · 主页面隐藏后计时器仍可确认提示，队首有提前出队风险。确认事件缺少可见条件 | W052 · 聊天可见期才能确认提示 |
| G114 | P1 | F15-02 | `ChatViewModel.kt` · 审计标题观察常驻，详情增量任务只看面板和对话，隐藏期间仍可能读库、聚合。UI 投影上游与宿主脱节 | W052 · 聊天审计聚合随面板可见性停采 |
| G115 | P2 | F15-03 | `CustomEmojiViewModel.kt` · 分类流被自身长期订阅，切换目标可在设置不可见时触发初始化。选择校正与初始化耦合 | 15 维护者 · 表情分类仅按活跃需求观察 |
| G116 | P2 | F15-04 | `UnifiedMarketScreen.kt` · 邻页列表和安装进度观察在非活动页仍可能存活。Pager 预组合与展示未分开 | 15 维护者 · 市场分页限制非活动订阅 |
| G117 | P2 | F15-05 | `AppNavigation.kt` · STATS 页三条观察采用两种停止策略，宿主停止后统计和健康查询仍可被失效通知唤起。同一路由消费策略分散 | 15 维护者 · 统计页统一生命周期门槛 |
| G118 | P2 | F15-06 | `ReaderAudioDownloadSheet.kt` · 下载面板仍打开时，进度变化可能带动后台列表重查。UI 查询未绑定生命周期 | 15 维护者 · 阅读下载面板停显时停止重查 |
| G119 | P1 | F16-01 | `OpenAISttProvider.kt` · stopRecordingInternal 吞掉等待端取消，可能与尚未退出的录音任务并发关闭流。stopRecognition 还能将取消投影为 ERROR。退出确认及资源移交 | W051 · 录音提供方先等任务退出再唯一关流 |
| G120 | P1 | F16-02 | `NodeServiceClient.kt` · 启动中外部取消可跳过 pending 清理，未取得端口时又用 GlobalScope 异步发无身份停止，可能停止下一次预览。取消者没有持有请求身份 | W028 · Node 启动取消只回收原请求 |
| G121 | P1 | F16-03、F43-09 | `AntigravityRuntimeConnector.kt` · 配套同步开通越过绑定时限，获准后取消、迟到或包装失败可失去通道接管者。跨调度器资源接管、缺少分阶段截止与移交仲裁 | W048 · 宿主连接器按申请一次移交，迟到与半构造均关闭。同一开通交接，双引擎各验截止，Antigravity 加验适配构造 |
| G122 | P2 | F16-04 | `SearchViewModel.kt` · 搜索范围在独立 IO 协程中登记，清理 ViewModel 后旧提交仍可排到新提交之后。提交前乱序 | 16 维护者 · 搜索偏好按最新提交生效 |
| G123 | P2 | F16-05 | `DispatchersMonitor.kt` · 三个独立探针共用普通根 Job，单个未处理失败能取消同组，超时未撤销落选任务。独立观察缺少隔离及回收 | 16 维护者 · 探针隔离失败并取消落选任务 |
| G124 | P2 | F16-06 | `WebViewActivity.kt` · 窗口计时和插件加载脱离组合，旧任务可能在窗口或表面失效后继续持有引用和回写。页面子任务未绑定宿主 | 16 维护者 · 工坊任务随窗口与表面释放 |
| G125 | P1 | F17-01 | `DocumentPrintAdapter.kt` · 打印入口与系统回调同步读写、分页、逐页等引擎。异步回调同步化 | W053 · 打印适配器异步分页并响应取消 |
| G126 | P1 | F17-02 | `ToolPkgComposeDslWebView.kt` · 导航等单线程任务，反向调用主线程时可能互等至超时。双向同步桥 | W054 · 工具网页桥拆除跨线程同步环 |
| G127 | P1 | F17-03 | `ReadAloud.kt` · 重选朗读管线可能等 Binder 或多轮 Room 查询。决策与读取混合 | W049 · 朗读切换在主线程外等服务与库 |
| G128 | P1 | F17-04 | `ReplaceRuleScreen.kt` · 七个界面接收文件后同步读至 EOF。导入回调边界 | W055 · 阅读导入将七处读取移出界面 |
| G129 | P1 | F17-05 | `AttachmentViewerDialog.kt` · 打开音视频附件在主线程取池锁，热命中触碰文件时间，冷命中全读后才限流。预览只把末端写盘切到 IO | W056 · 附件池限制全读并缩短锁内路径 |
| G130 | P1 | F17-06 | `ContextExtensions.kt` · 重启前主线程轮询等待，超时与写入失败无法辨识。无提交回执 | W055 · 重启入口等待明确持久化结果 |
| G131 | P2 | F17-07 | `ToolPkgDesktopWidgetHost.kt` · 配置点击同步 commit，结束后有条件同步刷新。持久化和刷新时序 | 17 维护者 · 组件配置异步确认提交后刷新 |
| G132 | P2 | F17-08 | `KiyoriNetworkProxyManager.kt` · 预热未完成时页面可能抢占构造或等锁。单例冷初始化 | 17 维护者 · 代理管理器串行异步预热 |
| G133 | P2 | F17-09 | `ConversationDetailsScreen.kt` · 可见事件组装 JSON，展开重新解析美化。同步显示投影 | 17 维护者 · 审计详情按需解析并复用结果 |
| G134 | P2 | F17-10 | `CreateHtmlAppScreen.kt` · 编辑点击同步探测、取样与读取文本，失败可打开空编辑内容。编辑输入调度 | 17 维护者 · 工坊编辑异步读且保留失败 |
| G135 | P1 | F18-01 | `CharacterGroupCardManager.kt` · 小图展示、头像合成和彩码处理可先分配完整源图，多张或多候选并存。缺按用途预解码计划 | W057 · 合成入口按目标像素采样 |
| G136 | P1 | F18-02 | `CastAvatarCache.kt` · 两个 LRU 预算实际按条目，头像全解后中裁，胶囊底图采样上限有偏差。容量单位与负载不一致 | W058 · 头像缓存按存活字节计费 |
| G137 | P1 | F18-03 | `JsNativeInterfaceDelegates.kt` · 读入或创建图前缺少本地像素总账，完整裁切可能共用对象，按单 ID 回收会影响其他消费者。句柄与像素所有权错位 | W059 · 脚本图像句柄按真实底图核算与释放 |
| G138 | P2 | F18-04 | `BitmapUtils.kt` · assets 同变量二次打开，第二条流无确定性关闭。作用域与资源错配 | 18 维护者 · 资源解码逐流关闭 |
| G139 | P2 | F18-05 | `ShizukuAuthorizer.kt` · 结果未回时页面闭包留在共享等待列表，离场后仍可能提交过期配置。请求共享缺订阅者撤销 | 18 维护者 · Shizuku 授权撤销离场回调 |
| G140 | P2 | F18-06 | `KiyoriApplication.kt` · 主进程仅显式清两个池，前台较低等级和可重建预览未形成分级路径。缓存分散 | 18 维护者 · 宿主按内存压力分档清池 |
| G141 | P2 | F18-07 | `WebToAppRuntime.kt` · 嵌入委托可见 attach 和 onCreate，未见应用级内存事件等价转发，非 WebView 页面可能漏清理。嵌入生命周期覆盖不足 | 18 维护者 · 工坊接线转发应用内存事件 |
| G142 | P1 | F18-08 | `StandardFileSystemTools.kt` · 文件 OCR、高质量 URI 和选图扫码能在内容分析前解完整图，扫码还持有整份编码字节。外部输入没有与识别任务匹配的硬边界 | W057 · 文件识别入口先限像素再解码 |
| G143 | P1 | F19-01 | `PlayerDanmakuSettingsUi.kt` · 未提交 AppSecret 可能进入恢复状态。敏感输入与展示开关共用保存方式 | W006 · 弹幕设置排除未提交秘密 |
| G144 | P1 | F19-02 | `ThemeSettingsChatTab.kt` · 系统选择器返回时可能丢失 AI 气泡、全局头像或字体的真实目标，回调若复投可写错偏好。回调与发起目标寿命不同 | W086 · 外观选择器恢复目标身份 |
| G145 | P1 | F19-03 | `KiyoriApp.kt` · Shell 已恢复，但 AI 深层条目及工具来源可能断开，Back 或子页恢复缺少依据。路由身份与外壳分开保存 | W078 · Shell 保存深层路由与来源 |
| G146 | P1 | F19-04 | `MessageProcessingDelegate.kt` · 未发送的多对话输入只保留在内存，进程回收后无法从该映射找回。未提交草稿与已提交执行记录寿命不同 | W020 · 对话草稿按会话隔离恢复 |
| G147 | P1 | F19-05 | `WorkflowDetailScreen.kt` · 节点参数与编辑入口随组合销毁，重载已保存节点无法还原未提交修改。多字段编辑缺少会话所有者 | W036 · 工作流区分未提交编辑与已存节点 |
| G148 | P1 | F19-06 | `EditMemoryDialog.kt` · 正文、提问和追问按长度占用保存预算，恢复时编辑入口还可能缺席。载荷无界，外层身份与内层文本分离 | W026 · 记忆编辑限制保存体积并恢复入口 |
| G149 | P2 | F19-07 | `FileManagerSessionStore.kt` · 最后一个租用者离开到新宿主接入之间存在会话中断窗口，双栏位置与过滤可能回到默认。租约生命周期跟随组合 | 19 维护者 · 文件会话区分重建与末次离场 |
| G150 | P2 | F19-08 | `ChatHistorySelector.kt` · 最近对话引擎筛选重置，原列表位置可能投向其他记录。列表、条件、查询存活范围不同 | 19 维护者 · 历史筛选与列表锚点共同恢复 |
| G151 | P2 | F19-09 | `HomeScreen.kt` · 工坊搜索框可能恢复为展开，但查询已重置。视图保存与 VM 初始状态错位 | 19 维护者 · 工坊搜索态与查询共同恢复 |
| G152 | P1 | F20-01 | `KiyoriTtsRelayForegroundService.kt` · dataSync 中转缺超时回调，空 Intent 恢复未绑定已确认配置。恢复与退出契约 | W050 · TTS 中转按类型超时并校验启动配置 |
| G153 | P1 | F20-02 | `AgentService.kt` · 工坊 Agent 与构建服务的 dataSync 缺超时退出，提升被拒仍继续，空闲绑定可持续占用预算。started 与 bound 生命周期 | W028 · 工坊服务按提升结果和预算停服 |
| G154 | P1 | F20-03 | `AIForegroundService.kt` · 麦克风提升返回失败后仍可走到识别，两次类型组合不同。准入结果丢失 | W051 · AI 服务仅在麦克风提升确认后录音 |
| G155 | P1 | F20-04 | `ScreenCaptureActivity.kt` · 提升失败只记错，等待超时仍尝试获取投屏。以时间代替就绪 | W051 · 投屏入口等提升成功再取授权 |
| G156 | P1 | F20-05 | `BackgroundRunService.kt` · 提升被拒仍可能重排唤醒，WebSocket 通知停止与既有闹钟清理不同步。重启资格过早提交 | W028 · 后台运行服务按终止结果撤销唤醒 |
| G157 | P1 | F20-06 | `AgentService.kt` · 旧回合 finally 无条件释放服务共享锁，可提前结束新任务保护。锁无回合身份 | W028 · 工坊 Agent 按回合释放锁 |
| G158 | P2 | F20-07 | `BluetoothSessionManager.kt` · 取消发现异常可跳过反注册，非导出接收特权发端待验。清理缺隔离 | 20 维护者 · 蓝牙发现确保注销并验收发送方 |
| G159 | P2 | F20-08 | `BookSourceCheckService.kt` · 无参锁的 finally 先发布通知，通知异常可中断放锁和停服。清理次序 | 20 维护者 · 书源检查隔离通知与锁清理 |
| G160 | P2 | F20-09 | `ReaderDesign.kt` · 注册成功前提交已注册位，失败可能失去后续观察或错误注销。状态先于系统确认 | 20 维护者 · 阅读设计监听按注册结果记账 |
| G161 | P1 | F21-01 | `AppDatabase.kt` · 新关联表先指向旧项目表再删除旧父表，外键启用时存在级联清空关联的条件风险。重建顺序与数据断言 | W024 · 主库迁移先证明父子引用保全 |
| G162 | P1 | F21-02 | `AppDatabase.kt` · 主库无导出快照，5 条边共 10 处空捕获，难以区分重复列和真实失败，旧列 SQL 默认值缺对照。迁移可验证性 | W024 · 主库逐边校验 schema、默认值与异常 |
| G163 | P1 | F21-03 | `AppDatabase.kt` · 早期回退授权、16 缺边，现有测试从 50 开始且漏生产手工边。支持矩阵与测试接线 | W025 · 阅读库复演早期版本与所有手工边 |
| G164 | P1 | F21-04 | `BookController.kt` · 删除旧目录、插入新目录分开提交，写入失败可留下空目录或错配的书籍元数据。多入口绕过事务 | W025 · 阅读目录与书籍元数据单事务 |
| G165 | P1 | F21-05 | `MainViewModel.kt` · 分类解绑后删分类失败可丢失原归属，普通类注解未提供原子性。事务所有权 | W028 · 工坊分类解绑与删除同事务 |
| G166 | P2 | F21-06 | `ConversationAuditRepository.kt` · 分支逐事件再逐引用读元数据，项目级联逐成员和后代复查。读放大 | 21 维护者 · 审计仓库批量读取且保持分支边界 |
| G167 | P2 | F21-07 | `BookshelfManageScreenViewModel.kt` · 可见书逐本读取再分两次做章节计数。聚合粒度 | 21 维护者 · 书架聚合章节计数 |
| G168 | P2 | F21-08 | `MessageDao.kt` · 部分聚合排序只对齐前缀，缺目标数据分布和执行计划证据。索引准入 | 21 维护者 · 消息 DAO 据查询计划决定索引 |
| G169 | P1 | F22-01 | `MemoryRepository.kt` · 只为更新索引路径写回整条旧文档，可能撤销后来的归档。派生写越过事实版本校验 | W026 · 记忆仓库限字段、带修订更新 |
| G170 | P1 | F22-02 | `MemoryRepository.kt` · 等待期间换同维模型，查询向量和索引可能来自不同模型。查询与发布未冻结同一身份 | W026 · 记忆检索冻结模型身份 |
| G171 | P1 | F22-03 | `ObjectBox.kt` · 已构造的仓库保留关闭前的五个 Box，正常回滚后仍可能调用旧句柄。缺少存储代次与租约 | W026 · 对象库重开后禁止使用旧句柄 |
| G172 | P1 | F22-04 | `QuestionBankDatabase.kt` · 改名间进程退出后可能新建空库，后续替换还会删掉旧备份。文件切换缺启动判据 | W027 · 题库替换按代际日志恢复 |
| G173 | P1 | F22-05 | `QuestionBankDatabase.kt` · 两种改名在相反方向留下跨库半提交窗口。多连接缺共同提交协议 | W027 · 题库跨库改名共同确认 |
| G174 | P1 | F22-06 | `QuestionBankWorkspace.kt` · 维护返回后取消清理仍可能同步矩阵、覆盖指针和清理旧代。维护屏障未等待向量写者 | W027 · 题库向量维护以代际封口 |
| G175 | P2 | F22-07 | `QuestionBankDatabase.kt` · 同数量错位或游标前缺洞会被判为就绪或反复待建。完成判据缺逐题覆盖证明 | 22 维护者 · 题库 FTS 对账实际行身份 |
| G176 | P2 | F22-08 | `MemoryRepository.kt` · 全候选、全清单与锁内长操作推高堆和等待成本。局部分窗缺全链预算 | 22 维护者 · 记忆查询分批并缩短持锁 |
| G177 | P2 | F22-09 | `QuestionBankDatabase.kt` · 获取中途失败、脱附失败或终态同步失败时资源所有权不清。异常路径未成对释放 | 22 维护者 · 题库维护逐阶段归还资源 |
| G178 | P1 | F23-01 | `EnvPreferences.kt` · 已保存的天气 Key 具备进入系统迁移和默认公开快照的条件，旧 HTTP 令牌另有迁移前窗口。敏感文件策略分裂 | W018 · 备份策略按凭据用途排除并兼顾旧迁移 |
| G179 | P1 | F23-02 | `RoomDatabaseRestoreManager.kt` · 主库换入后映射失效无共同成功条件，旧本机绑定可能仍通过代际检查。提交边界 | W022 · 主库恢复同时验证本机映射失效 |
| G180 | P1 | F23-03 | `DataMaintenanceCoordinator.kt` · 自愈先用副本覆盖再验摘要，坏副本可能破坏仍完好的原代。回滚证据使用顺序 | W022 · 自愈在覆盖前验证副本 |
| G181 | P1 | F23-04 | `AnimeRepository.kt` · 资料与工程写入只有域内锁，同进程恢复后旧内存仍可能覆盖新文件。维护准入 | W022 · 恢复协调器封住域内旧代写入 |
| G182 | P1 | F23-05 | `RawSnapshotBackupManager.kt` · 题库双库采集、关闭缺少成功确认，单文件体检难以识别混代。采集和关闭协议 | W027 · 题库冻结两库同代并确认关闭 |
| G183 | P2 | F23-06 | `AnimeSync.kt` · 本机加密凭据可进入三个系统规则覆盖范围和原始快照，换机可用性及本机覆盖待验。密文存放边界 | 23 维护者 · 系统迁移与本机快照分别验证密文边界 |
| G184 | P2 | F23-07 | `RawSnapshotBackupManager.kt` · 解包计数并非可应用条目数，模型开关和控制文件未纳入统一受理计划。清单语义 | 23 维护者 · 恢复计划先核可应用条目 |
| G185 | P1 | F24-01 | `KiyoriDataCleanup.kt` · 手动缓存清理可删除仍在租期内的附件和子进程文件，部分失败仍显示已清理。目录年龄代替所有者确认 | W031 · 清理器只删无租约对象并报告部分失败 |
| G186 | P1 | F24-02 | `WebChatUploadQuotaStore.kt` · 重建对账可能把合法 .tmp 后缀附件当临时旁车，过期删除失败也可能漏计。内容身份与对账提交 | W031 · 上传账本依身份区分附件与旁车 |
| G187 | P1 | F24-03 | `BrowserDownloadSupport.kt` · 分片删除失败后任务仍可能消失，完成后也可能失去分片索引。清理回执与任务提交脱钩 | W032 · 下载器确认删片再移除索引 |
| G188 | P1 | F24-04 | `ACache.kt` · 读取缓存写满时驱逐循环可能无进展，删除失败仍能冲减字节。配额算法缺终止和差量 | W031 · 阅读缓存按实际回收推进驱逐 |
| G189 | P2 | F24-05 | `KiyoriLogger.kt` · 长运行或连续保留崩溃证据时，应用日志持续追加，未见持久字节上限。以重启代替轮转 | 24 维护者 · 日志按字节轮转并保留恢复证据 |
| G190 | P2 | F24-06 | `MediaSmartAnalyzer.kt` · 语音及剪辑暂存骤停后缺少可证明安全的定向回收，单件预算无法约束并存副本。暂存生命周期与峰值 | 24 维护者 · 媒体暂存按任务租约与总量回收 |
| G191 | P2 | F24-07 | `KiyoriApplication.kt` · 共享根清理抛错会阻断内部根，异步扫描也未区分本次启动的新文件。两根共用一次成功判定 | 24 维护者 · 启动清理隔离目录故障及新文件 |
| G192 | P1 | F25-01 | `ChatGptPlanTransport.kt` · 计划推理与题库向量请求在构造链上缺模块路由，内嵌规则可能未落实。特化客户端未继承路由 | W011 · 代理管理器覆盖计划推理和题库请求 |
| G193 | P1 | F25-02 | `OidcSignatures.kt` · 初始化失败或桥查询无结果可能变为默认网络决策。错误与显式策略混合 | W007 · 代理桥区分缺决策与合法直连 |
| G194 | P1 | F25-03 | `StandardHttpTools.kt` · 自定义凭据与跳转策略分散，缺统一逐跳约束。认证字段分类不一致 | W012 · HTTP 工具逐跳校验凭据适用范围 |
| G195 | P1 | F25-04 | `FaviconFetcher.kt` · 上游 5 文件 7 处非成功响应未明确释放，可能占用连接。成功路径才消费正文 | W028 · 上游消费点逐个关闭非成功响应 |
| G196 | P1 | F25-05 | `OkHttpUtils.kt` · 回调交付竞态或阻塞读缺取消衔接，可能延迟回收、继续传输。缺少贯穿正文的生命周期约束 | W012 · 网络适配层衔接取消与关闭 |
| G197 | P2 | F25-06 | `StandardHttpTools.kt` · 三个操作级 Builder 重建默认池与调度器，实际成本待测。传输资源与请求配置耦合 | 25 维护者 · HTTP 工具实测同策略连接池复用 |
| G198 | P2 | F25-07 | `HttpHelper.kt` · 代理派生客户端按输入驻留，无显式容量上限。缓存与凭据生命周期脱节 | 25 维护者 · 阅读客户端限定派生池驻留 |
| G199 | P1 | F26-01 | `SampleSharedPackManager.kt` · 新摘要触发先删旧再下载，断网可能失去原有可用包。无清单时任一文件即可被当作缓存。下载、校验、发布共用正式目录 | W028 · 共享包管理器核验新代再替换 |
| G200 | P1 | F26-02 | `SampleProjectExtractor.kt` · 子文件复制失败可能仍写版本并返回成功，冻结版本下前端旧缓存还可能掩盖资源更新。成功条件未绑定内容完整性 | W028 · 示例解包核对完整性和资源修订 |
| G201 | P2 | F26-03 | `source-patches.json` · 三语言完全相同的锁文件逐路径装配，存在单份存储、本地恢复三路径的候选。直接少发路径会丢失依赖锁。生成端沿用全树，缺少显式映射 | 26 维护者 · 工坊按原三路径验证本地还原 |
| G202 | P2 | F26-04 | `WebSessionSearchEngine.kt` · 找到 10 张通过资源 ID 读取的优先试验图，合计 56,206 B。格式或包内净差未经验证。缺少逐图、逐变体准入证据 | 26 维护者 · 搜索图标逐图做视觉与签后净差对照 |
| G203 | P2 | F26-05 | `CustomEmojiRepository.kt` · 同表情双分类、双目录 toon 纹理不能按摘要直接消除。表情转码还影响新副本后缀。名称、分类和内容混合计量 | 26 维护者 · 表情与原生纹理按消费者保留路径 |
| G204 | P2 | F26-06 | `build.gradle.kts` · 源码、生成物、壳、传递依赖和配套包分属不同装配面，目录榜会漏算 native 或重复记账。缺少跨阶段路径与消费者对账 | 26 维护者 · 包审计分装配面归因 |
| G205 | P2 | F26-07 | `build.gradle.kts` · 构建注释约 125.6 MiB，七项合计 141,346,210 B，约 134.8 MiB。引用注释可能错误估算可外置容量。重复维护静态容量数字 | 26 维护者 · 构建容量按同身份实包重算 |
| G206 | P1 | F27-01 | `quickjs_jni.cpp` · 按名回调和 Pair 访问器不在现有 DEX 清单内。优化后若丢失，可能阻断脚本创建、流式生成或历史处理。只从声明侧审查 JNI | W071 · 宿主收缩审计按名回调和访问器 |
| G207 | P1 | F27-02 | `node_bridge.cpp` · 工坊源码进入宿主，独立壳回调规则不随之传递，存在 Node 输出中断风险。上游应用规则与嵌入边界脱节 | W071 · 工坊宿主单验 Node 回调存活 |
| G208 | P1 | F27-03 | `Converters.kt` · 持久化字段依赖 Gson 反射，宿主缺少对应显式字段规则。跨收缩构建可能将旧值视作缺省。存储键稳定性未随构建验收 | W071 · 宿主保护反射字段并回读旧记录 |
| G209 | P2 | F27-04 | `proguard-rules.pro` · 双星抑制覆盖直接用到的库，影响缺类诊断。未证实缺失。可选分支缺少按类依据 | 27 维护者 · 收缩诊断逐项缩小抑制范围 |
| G210 | P2 | F27-05 | `proguard-rules.pro` · 旧名称、局部反射与跨库规则混合，难判断真实保留原因。规则未随包迁移和 consumer 合并复核 | 27 维护者 · 规则维护追溯实际保留原因 |
| G211 | P2 | F27-06 | `libs.versions.toml` · 同一 implementation 内 bundle 已含 coroutines-android 又单列一次，增加维护成本。bundle 展开缺重复检测 | 27 维护者 · 版本目录去除同配置重复声明 |
| G212 | P2 | F27-07 | `build.gradle.kts` · 小库与宿主有缺少直接消费证据的声明，另有代码靠传递图获得类型。只看导入会误删或掩盖隐式依赖。缺少逐变体消费证明 | 27 维护者 · 依赖按消费图证明后才调整 |
| G213 | P1 | F28-01 | `MessageProcessingDelegate.kt` · 普通最终消息写失败后仍可发完成通知且最终消息回执为空。完成先于写入确认 | W020 · 普通回合持久化确认后发布完成 |
| G214 | P1 | F28-02 | `ExternalEngineTurnRunner.kt` · 外部回合的目标登记时机与终态待交付队列均未闭合，冲突保护和重启恢复受限。持久状态前提缺失 | W029 · 外部回合登记与终态交接可恢复 |
| G215 | P1 | F28-03 | `MessageProcessingDelegate.kt` · 取消超时放行后旧执行器仍可能改新轮状态、清审批，未知取消可显示空闲。清理及发布未统一按代际仲裁 | W020 · 聊天取消按轮拒旧并保留未知 |
| G216 | P2 | F28-04 | `ExternalEngineTurnRunner.kt` · 新轮无用量事件时可将前轮计数写给新消息并刷新旧样本时间。展示数据充当本轮观测 | 28 维护者 · 外部用量绑定本轮事件 |
| G217 | P2 | F28-05 | `OpenAIProvider.kt` · 重复工具参数帧被投影丢弃后仍推进估算及回调。重复确认仅覆盖投影内部 | 28 维护者 · 模型事件去重与估算同一判断 |
| G218 | P2 | F28-06 | `ConversationExecution.kt` · 契约中的一次性确认测试覆盖另一条写入路径，不能为实际点选和分支背书。声明、测试与入口分离 | 28 维护者 · 执行确认测试覆盖真实点选与分支 |
| G219 | P1 | F29-01 | `SubagentRuntimeCoordinator.kt` · 用户直接续聊在预算变更后可能整轮沿用旧步数、Token、超时与循环限制。准入快照时序 | W030 · 子智能体续聊重取本轮冻结预算 |
| G220 | P1 | F29-02 | `SubagentRuntimeCoordinator.kt` · 编排事件写失败被折为空值，父链可能未呈现记录中断。审计异常未交回 owner | W030 · 编排器显式报告审计断点 |
| G221 | P1 | F29-03 | `ConversationAuditRepository.kt` · 晚修订旧消息可能把分支点之后其他消息的事件与正文带进分支。消息时序与事件序号混用 | W030 · 审计分支以消息边界筛事件 |
| G222 | P2 | F29-04 | `ConversationPlanStore.kt` · 同一暂停目标采纳全完成清单时，推断的完成状态覆盖暂停。推断值冒充显式状态 | 29 维护者 · 计划仓库保留显式暂停 |
| G223 | P2 | F29-05 | `NativePlanModePlugin.kt` · 离开组合取消保存或启动等待，重入同一卡片可能一直显示忙碌。暂态缓存寿命超过操作 | 29 维护者 · 计划卡片清理取消等待 |
| G224 | P2 | F29-06 | `ConversationChangesTab.kt` · 工作区切换后若确认框仍在组合，旧文件选择可能与新工作区配对。待确认对象缺绑定身份 | 29 维护者 · 工作区确认绑定原目录身份 |
| G225 | P1 | F30-01 | `BrowserWebViewSupport.kt` · 关闭后旧元素规则结果仍可能通过字段校验，访问已销毁的 WebView。缺少存活实例复核 | W060 · 浏览器规则发布前确认视图存活 |
| G226 | P1 | F30-02 | `BrowserDownloadSupport.kt` · 合并期间仍能请求停止，后续发布可直接写完成。停止与发布缺少共同裁决点 | W032 · 下载发布与停止单点仲裁 |
| G227 | P1 | F30-03 | `WebViewHandler.kt` · 渲染退出时底层直接销毁，上层预览引用及选择器未同步失效，可能再操作退役视图。预览生命周期所有权分散 | W060 · 预览 owner 退役引用并结算选择器 |
| G228 | P2 | F30-04 | `BrowserWebViewSupport.kt` · 弹窗解析器渲染退出先调用通用销毁，再由 finish 再次停止和销毁。两条释放路径 | 30 维护者 · 弹窗解析器统一一次销毁 |
| G229 | P2 | F30-05 | `WebViewConfig.kt` · 临时窗口交接后，正常转发、无有效 transport 和超时缺少明确释放。临时视图未绑定终态 | 30 维护者 · 令牌页临时窗口逐出口释放 |
| G230 | P2 | F30-06 | `BrowserWebViewSupport.kt` · 动态页面可持续保留已移除的 Hiker 命中节点，直到规则重装或文档退出。DOM 引用未随节点退役 | 30 维护者 · 浏览器规则清理失联节点 |
| G231 | P2 | F30-07 | `BrowserWebViewSupport.kt` · Profile 绑定以后的配置和挂接失败缺少统一的发布前回收。创建过程只局部保护 | 30 维护者 · 浏览器发布前失败释放 Profile 绑定 |
| G232 | P1 | F31-01 | `PlayerSession.kt` · 小窗正在连接时恢复全屏可丢失原生回执的接收对象。反向租约前置条件缺失 | W042 · 播放会话保留在途连接回执接收者 |
| G233 | P1 | F31-02 | `PlayerSession.kt` · 视频抢占正在解析的新曲时，旧曲位置可写入新曲快照。播放位置未绑定加载身份 | W042 · 音乐快照按歌曲身份写进度 |
| G234 | P1 | F31-03 | `MediaAiCopilotEngine.kt` · 混合计划先提交同步部分，异步结果可覆盖人工编辑或被误报为已执行。事务范围与成功判定不同步 | W034 · 剪辑协同以修订确认整份计划 |
| G235 | P1 | F31-04 | `MediaStudioWorkspace.kt` · 调度前取消可留下永久活跃状态和未完成的工具等待者，发布附近也可能丢失真实结果。作业终态归属 | W034 · 剪辑工作区取消也要唯一终结 |
| G236 | P1 | F31-05 | `MediaExportEngine.kt` · 探测缺失仍发布为成功，成品验证可能只剩非空。复核失败被转成成功摘要 | W044 · 媒体导出发布前核验探测结果 |
| G237 | P2 | F31-06 | `StudioPreviewStage.kt` · 稳定工程的播放循环和预览选择重复创建完整时间轴。只缓存部分调用方 | 31 维护者 · 预览按工程修订复用时间轴 |
| G238 | P1 | F31-07 | `ImageEditorViewModel.kt` · 丢弃已自动保存的编辑时可能还原失败，重建后还可能误删已有草稿。基线来源与撤销写入不匹配 | W035 · 图片编辑区分已有草稿与本次自动保存 |
| G239 | P1 | F31-08 | `ImageDraftStore.kt` · 第二实例基于旧内容生成更大序号，仍可覆盖先完成的修改。缺少预期前版比较 | W035 · 草稿存储按原代际比较后提交 |
| G240 | P1 | F31-09 | `ImageRenderPlan.kt` · 隐私图层按一个附加缓冲估算，实际遮罩、整图数组及模糊块可同时存活。按功能开关估算内存 | W057 · 图像渲染按峰值同时存活核算 |
| G241 | P2 | F31-10 | `RealSrRunner.kt` · 超分倍率超限前可能已全图解码，多实例还可在模型租约外并行拆分与合成。校验和资源准入次序 | 31 维护者 · 超分先限尺寸并约束并发峰值 |
| G242 | P2 | F32-01 | `FileManagerViewModel.kt` · SAF 目录在浏览成功后可显示新建可用，明确拒绝发生在提交链。浏览与严格新建能力分开判断 | 32 维护者 · 文件入口按真实 SAF 写能力投影 |
| G243 | P1 | F32-02 | `LocalFileRecycleBin.kt` · 异常后无法确认 payload 是否存在时也可能先删恢复清单，失去原路径。未知被当作不存在 | W033 · 回收站保留未确认载荷的恢复清单 |
| G244 | P1 | F32-03 | `DocumentWorkspace.kt` · 切换期间取消等待旧引擎关闭，可先解除 busy，原文档仍被选中而引擎已关闭。关闭等待未覆盖切换前段 | W053 · 文档切换确认引擎归属后解忙 |
| G245 | P2 | F32-04 | `DocumentNovelTypesetting.kt` · 同段多个偏差行各触发 12 次整段测量，窄屏改字号可能放大同步排版成本。段内重复测量 | 32 维护者 · 小说排版复用段落测量 |
| G246 | P1 | F32-05 | `StandardQuestionBankTools.kt` · 复盘只看所读会话，讲题参考材料也未统一排除活动测试交集。敏感题目缺统一输出投影 | W027 · 题库工具统一排除活动测试交集 |
| G247 | P1 | F32-06 | `QuestionBankWorkspace.kt` · 并发检索可倒序发布，旧成功或错误覆盖最新结果、忙态。无查询代际及取消所有者 | W027 · 题库检索只接收最新代 |
| G248 | P1 | F32-07 | `WeatherRepository.kt` · 配置成组写、分键读，跨更新可能混用两次配置。AI 晚回可再填已清查询缓存。请求快照和发布代际断开 | W037 · 天气仓库按同版配置读写缓存 |
| G249 | P1 | F32-08 | `SpeechToTextScreen.kt` · 权限往返仅比对 ID，同 ID 编辑后可能按未确认的新配置启动。授权与任务输入未绑定 | W047 · 语音授权返回时复核配置修订 |
| G250 | P2 | F32-09 | `SpeechToTextViewModel.kt` · 取消中仍算 busy，结束、预览与进度回调可能覆盖取消展示。状态写缺阶段门禁 | 32 维护者 · 转写任务拒绝取消后的旧投影 |
| G251 | P1 | F32-10 | `PerformanceMonitor.kt` · 自动封口失败后错误会被已保存提示覆盖，记录实际可能仍中断。终态无返回值 | W061 · 性能记录以封口结果为准 |
| G252 | P2 | F32-11 | `PerformanceMonitor.kt` · 主线程逐点重算窗口，周期只减探针耗时，追加和聚合时间叠加。成本与采样时钟口径不一致 | 32 维护者 · 性能监控按实际周期增量聚合 |
| G253 | P1 | F33-01 | `KiyoriAccountRepository.kt` · 删除失败仍发布已退出，且异常跳过后续远端注销，重启可能再读旧记录。持久化确认与状态发布分离 | W004 · 账号仓库分列本机清除与远端注销 |
| G254 | P2 | F33-02 | `BilibiliLoginController.kt` · 只在三秒等待前校验截止，临界处可能多发一次轮询并受理迟到结果。超时检查位置 | 33 维护者 · 登录轮询收发两端复验截止 |
| G255 | P2 | F33-03 | `NativeScreenControlPlugin.kt` · 启动读、乐观写及取消未共用提交条件，菜单或提示词可能与持久偏好不同步。派生缓存代际 | 33 维护者 · 控屏插件串行确认偏好提交 |
| G256 | P1 | F33-04 | `VirtualDisplayRegistry.kt` · 自动驱逐及回收丢弃释放布尔回执，三屏登记不能证明三屏实体已收敛。容量结算缺少释放确认 | W062 · 虚拟屏注册表确认实体释放 |
| G257 | P1 | F33-05 | `HostedShowerSession.kt` · 输入法恢复未获确认仍进入普通待命流程，可能过早开放复用。释放结果未约束可用性 | W062 · 控屏会话确认输入法恢复再复用 |
| G258 | P1 | F33-06 | `AnimeRuleEngine.kt` · 选集验证完成后调用搜索解析器，可能覆盖搜索列表且不恢复线路。续办上下文丢失 | W063 · 番剧规则按操作隔离解析结果 |
| G259 | P1 | F33-07 | `AnimeRuleEngine.kt` · 动态模式仅做语法编译，匹配整段正文缺独立计算预算，复杂规则可能拖慢同批来源。资源上限不完整 | W063 · 番剧规则约束单源计算预算 |
| G260 | P2 | F33-08 | `BangumiApi.kt` · 两端对 HTTP 限流提示不一致，未消费等待指示，手动重试可能再次立即请求。限流分类及等待语义 | 33 维护者 · 来源服务统一限流等待语义 |
| G261 | P2 | F33-09 | `KiyoriAccountRepository.kt` · 网络异常按 verified 非空发布离线有效，刷新过程中到期的票据可能暂时显示有效。失败分支未重验本地状态 | 33 维护者 · 权益仓库在发布时复核有效期 |
| G262 | P1 | F34-01 | `WorkflowScheduler.kt` · 排程可接受错误日期或忽略尾部，保存成功不保证排程受理。持久时间语法与状态分离 | W036 · 工作流严格解析完整日期 |
| G263 | P1 | F34-02 | `DataMaintenanceCoordinator.kt` · 墙钟回拨延长禁止写入窗口，前拨可能提前中止。租约等待计时 | W022 · 维护协调器以单调时钟限定排空 |
| G264 | P1 | F34-03 | `KiyoriMihomoRuntime.kt` · 核心探活可提前报错并停进程，或远超预算。就绪轮询计时 | W011 · 代理核心以单调时钟计探活 |
| G265 | P1 | F34-04 | `ImportBookshelfUseCase.kt` · 书架项类型延迟失败可能留下部分写入，部分非法项会跳过后报成功。泛型擦除与提交边界 | W025 · 书架导入先验证整批输入 |
| G266 | P1 | F34-05 | `ImportOldData.kt` · 旧书源缺内层分隔符可中断整批转换，恢复路径亦复用。嵌套分段越界 | W025 · 旧书源转换逐项校验结构 |
| G267 | P2 | F34-06 | `FileAssociationActivity.kt` · 树目录和输出流空值落入泛化错误，目录失效与写入失败混淆。平台可空值与错误路由 | 34 维护者 · 文件关联按失败阶段报错 |
| G268 | P2 | F34-07 | `DoubaoAsrClient.kt` · 同一凭据下回拨可使网页参数负龄命中。进程内 TTL | 34 维护者 · 语音参数缓存拒负龄命中 |
| G269 | P2 | F34-08 | `Debug.kt` · 把耗时当日期，受时区偏移、整小时回绕和调时影响。诊断计时与显示混用 | 34 维护者 · 调试耗时按时长显示 |
| G270 | P2 | F34-09 | `ProjectFileManager.kt` · 文件面板和工具共用可变格式器，跨线程并发及区域切换有条件风险。共享对象生命周期 | 34 维护者 · 文件格式器隔离线程与区域 |
| G271 | P1 | F35-01 | `HttpHelper.kt` · 阅读共享客户端没有保留平台证书及主机名校验默认值，TLS 一致性需优先修复。兼容配置进入通用构造 | W007 · 阅读客户端恢复平台信任与主机名验证 |
| G272 | P1 | F35-02 | `MemoryDocumentsProvider.kt` · 文档标识重复进入系统日志和应用日志，重命名带显示名。兼容层按对象记录上下文 | W010 · 记忆提供方两条日志链均去标识 |
| G273 | P1 | F35-03 | `UmdReader.java` · 书籍元数据、模型配置可在解析或配置时原样输出。独立库没有输入字段白名单 | W010 · 阅读解析与模型配置限诊断字段 |
| G274 | P2 | F35-04 | `ContextExtensions.kt` · 四个通知帮助函数按版本统一决定可变性，缺少调用用途区分。工厂策略粒度 | 35 维护者 · 通知按具体用途限制可变性 |
| G275 | P2 | F35-05 | `KiyoriMainIntentDecoder.kt` · 分享单项、列表和旧系统读取缺少统一的类型及 URI 适用性契约，单项另记录完整 URI。解码与消费分散 | 35 维护者 · 分享解码统一类型、URI 与脱敏 |
| G276 | P2 | F35-06 | `build.gradle.kts` · 启动图标检查不足以解释各来源导出变化，容易误删系统设置入口或漏审合并差异。守卫维度不足 | 35 维护者 · 清单审查按变体追溯导出来源 |
| G277 | P2 | F35-07 | `network_security_config.xml` · 基础策略允许明文，仅靠 XML 不能区别环回、用户来源与受控服务。网络例外范围未按职责核对 | 35 维护者 · 网络策略逐用途核验明文例外 |
| G278 | P2 | F35-08 | `build.gradle.kts` · 变体名称不足以判断签名身份，可能混淆配套权限、模板与导出签名。构建身份缺少成对断言 | 35 维护者 · 签名审计核实成品证书和权限配对 |
| G279 | P1 | F36-01 | `strings_onboarding_redesign.xml` · 115 个首启键均无非中文文本，影响选择、授权和跳过。不可译政策过宽 | W087 · 首启资源逐键核语言覆盖 |
| G280 | P1 | F36-02 | `strings_subagent.xml` · 常规缺口扣除旧 17 键后仍有 757 键跨五语缺失，含审批结果与工具操作。分片缺少统一键表 | W087 · 多语资源按审批等语义补齐 |
| G281 | P1 | F36-03 | `QuestionBankManageSubPages.kt` · 题库暂停和取消清除、剪辑与图片编辑控制直接显示中文。展示层绕开资源 | W087 · 题库、剪辑、图片控制使用本地化资源 |
| G282 | P1 | F36-04 | `BuildApkScreen.kt` · 工坊本地替换页把构建取消与后台继续写死在中文分支。上游词典检查与实际编译页脱节 | W075 · 工坊替换页补取消与后台提示 |
| G283 | P1 | F36-05 | `BookExportScreen.kt` · 导出筛选、插图与选项在已切换的阅读 Context 下仍固定中文。自定义控件和标签遗漏 | W087 · 阅读导出按实际 Context 取资源 |
| G284 | P2 | F36-06 | `ImageGenerationPickers.kt` · 已有多语资源未覆盖安装模型选择器的空态与忙碌说明。本地与第三方豁免未隔离 | 36 维护者 · 模型选择器补空忙提示 |
| G285 | P2 | F36-07 | `strings.xml` · 普通格式串在数量为 1 时仍使用复数。缺按数量语义分流的复审 | 36 维护者 · 英文数量按真实计数选形态 |
| G286 | P2 | F36-08 | `WorkflowListScreen.kt` · 双按钮同排会挤占选择数量宽度，长语种读不全待实测。缺真实译文宽度约束 | 36 维护者 · 工作流操作行验长语种可读性 |
| G287 | P1 | F37-01 | `pr-check.yml` · 基线校验和新增 error 已有约束，新增 warning 缺逐实例拒绝条件。准入标准 | W015 · Lint 准入比较候选新增实例 |
| G288 | P1 | F37-02 | `normalize_lint_baseline.py` · 457 条落在重复签名中，迁移和等量换点可能掩盖遗漏。诊断身份 | W015 · 基线归一保留重复次数及坐标证据 |
| G289 | P1 | F37-03 | `network_security_config.xml` · 边界类记录需重建用途及控制证据，旧坐标不足以签批。外部契约 | W015 · 安全诊断逐项说明用途与控制 |
| G290 | P1 | F37-04 | `UIDebuggerViewModel.kt` · 57 条静态引用和 Context 提示不能套用统一泄漏结论。生命周期 | W015 · 静态持有逐项证明生命周期 |
| G291 | P1 | F37-05 | `lint.xml` · 上游翻译豁免覆盖同模块自有资源，宿主检查根未涵盖该模块。例外范围 | W015 · 翻译豁免按来源收紧 |
| G292 | P2 | F37-06 | `ToolPkgComposeDslGeneratedRenderers.kt.tpl` · 直接改产物易反弹，滚动读取迁移后仍需复测。生成链与呈现 | 37 维护者 · 模板修复后重生成并测滚动 |
| G293 | P2 | F37-07 | `strings.xml` · 数量、排版和协议标记需要不同验收。资源语义 | 37 维护者 · 语言维护分开验收数量、排版与协议 |
| G294 | P2 | F37-08 | `ToolPkgDesktopWidgetHost.kt` · 自动应用 KTX 或删判断可能改写提交结果与平台行为。机械替换 | 37 维护者 · 平台适配逐调用保留结果语义 |
| G295 | P2 | F37-09 | `UIAutomationProgressOverlay.kt` · 内部尺寸、跨环境路径和存储语义不能以字符串替换统一消除。平台边界 | 37 维护者 · 平台告警按环境和坐标分别验收 |
| G296 | P1 | F38-01 | `select_targeted_tests.py` · 24 份工具测试改动会得到 ci/test 发现建议，未包含被改的本目录套件。仅照建议运行可能漏掉模型格式和数值回归。选测缺发现根 | W003 · 工具选测器发现被改套件 |
| G297 | P2 | F38-02 | `audit_integration.py` · 阅读 156 份无直接键和 Binding 命中的资源仍受来源保留边界约束，按无引用删会危及导入审计。来源契约未进入清理判断 | 38 维护者 · 阅读资源删除先过来源审计 |
| G298 | P2 | F38-03 | `integration.py` · 工坊主库、壳、上游 debug 同名资源跨阶段复用，12 份上游测试资源也不能据锁推断已在宿主执行。生成与验证范围混同 | 38 维护者 · 工坊资源按装配面追溯用途 |
| G299 | P2 | F38-04 | `codex_protocol_fixtures.json` · 样本与内联场景并存，未见文件重放关系，未来锁更新可能与快照脱节。版本对齐未绑定夹具用途 | 38 维护者 · 协议夹具绑定真实重放者 |
| G300 | P2 | F38-05 | `check_ubuntu_rootfs_asset.py` · 两个独立 CLI 与三个设备探针缺少逐项外部入口证据，误删和自动误跑均有代价。手工入口仅有局部说明 | 38 维护者 · 脚本维护登记外部入口与执行范围 |
| G301 | P2 | F38-06 | `CustomEmojiRepository.kt` · 105 份零文件名命中资产跨目录枚举、模板、原生路径与授权说明，无法用名称表给出安全删除许可。缺按用途分类的清理检查 | 38 维护者 · 资产维护按动态消费者及授权保留 |
| G302 | P1 | F39-01 | `ConversationRoute.kt` · 能力层与运行时类型相互牵引，照搬投影会改公开签名或重启已停用全局额度写入。ABI 与运行态混用 | W088 · 能力层先冻结公开类型与额度职责 |
| G303 | P1 | F39-02 | `CodexEngineAdapter.kt` · 结算绑定具体处理器，装饰或替换后可能不再执行清理。生命周期命令缺少明确契约 | W088 · 引擎以明确结算接口收尾 |
| G304 | P1 | F39-03 | `RawSnapshotBackupManager.kt` · 题库维护与恢复耦合，六处摘要变化不能由批量换锁证明兼容。数据维护证据不足 | W089 · 恢复边界先证明行为再更新导入锁 |
| G305 | P1 | F39-04 | `EnvironmentVariablesScreen.kt` · 设置页跨域了解部分提交和实例键，粗拆易丢草稿或新建第二实例。编辑会话和显示协议未分离 | W089 · 环境设置仅拆投影，保留提交 owner |
| G306 | P1 | F39-05 | `QuestionBankDatabase.kt` · 超长文件混合投影、事务与完成发布，按行拆分可能跨越确认点。缺少锁和提交边界验收 | W089 · 题库按事务与发布边界拆分 |
| G307 | P2 | F39-06 | `AccountWeb.kt` · 移动期导入、旧首页符号和实际消费者不一致，可能为过检恢复旧实现。快照漂移 | 39 维护者 · 架构检查以现行消费者核旧符号 |
| G308 | P2 | F39-07 | `KiyoriBrowserTheme.kt` · 渲染槽与旧配色绑定，独立误报遮住真冲突，其他集合还出现同数异项。校验粒度 | 39 维护者 · 渲染槽逐条核配色依赖与锁差异 |
| G309 | P2 | F39-08 | `build.gradle.kts` · 把所有超长文件纳入同一整改指标会诱发改写上游输入和兼容门面。来源准入缺位 | 39 维护者 · 文件治理区分上游、生成与自有 |
| G310 | P1 | F40-01 | `lib.rs` · 三个搜索生命周期导出及 HTTP 分类无捕获，新增可展开失败可能跨到非展开 ABI。导出缺少统一保护 | W064 · Rust 导出入口逐个验证异常边界 |
| G311 | P1 | F40-02 | `lib.rs` · 搜索错误重入带 expect 的编码器，搜索及分词写回在捕获外，异常尾部可能仅返默认值。错误出口自己还可失败 | W064 · JNI 写回与编码失败保持可辨 |
| G312 | P2 | F40-03 | `model_profile.rs` · 九个固定正则构造依赖 expect，初始化失败会污染后续访问。缺可失败初始化契约 | 40 维护者 · 模型正则初始化显式校验 |
| G313 | P2 | F40-04 | `lib.rs` · 两个固定排除构造和一个已证明队列条件使用 expect。规则错误与算法不变量未分层 | 40 维护者 · 搜索分开验证固定配置与队列不变量 |
| G314 | P2 | F40-05 | `NativeCodeSearch.kt` · success=true 后缺 blocks 会产出空列表，坏元素可被跳过，数值有默认值。成功 DTO 的解码约束偏松 | 40 维护者 · 搜索桥严格解码成功载荷 |
| G315 | P2 | F40-06、F45-13 | `android_rust_runtime_boundary.md` · usage 契约把未知扩展保留和 4 MiB 限制误归为通用合并行为。文档与测试漂移、协议阶段混淆 | 40 维护者 · Rust 契约维护按字段投影和阶段限制修订。同两行与同一组 usage 样例 |
| G316 | P2 | F40-07 | `committed.rs` · 完整前缀快照与整批搜索输出引入可避免的中间容器和字符串。缺整包分配基线 | 40 维护者 · Rust 按峰值验证减少中间分配 |
| G317 | P2 | F40-08 | `pr-check.yml` · 现有定向 cargo test 未显式选两 JNI 包的本地测试，build 与宿主 Java 覆盖不同路径。测试目标和生产 lint 未分层 | 40 维护者 · Rust CI 显式选择两 JNI 测试包 |
| G318 | P1 | F41-01 | `llama_jni_stub.cpp` · token 回调异常与普通停止共用成功出口，可能把部分输出记为完成。终态丢失 | W066 · 推理桥分开回调异常与主动停止 |
| G319 | P1 | F41-02 | `LlamaSession.kt` · 取指针后退出锁，释放没有等待已进入的调用。会话借用期 | W066 · 会话回收等待在途租约 |
| G320 | P1 | F41-03 | `quickjs_jni.cpp` · 输入获取失败后可能继续普通 JNI，关闭也未覆盖全部在途执行。首错传播与 VM 生命周期 | W067 · 脚本桥按异常和在途调用收尾 |
| G321 | P1 | F41-04 | `mnnnetnative.cpp` · 输入容量和锁图结果未形成双向检查，写映射为空也能返回成功。缓冲区与状态合同 | W068 · 推理桥核容量及映射成功 |
| G322 | P1 | F41-05 | `DragonBonesView.kt` · 排队销毁与单实例登记释放分离，旧操作可能影响新代际。GL 所有权 | W069 · 动画实例按代释放登记 |
| G323 | P2 | F41-06 | `mnnnetnative.cpp` · 局部引用、回调输出副本与 VARP 的失败回收责任不完整。循环与交接 | 41 维护者 · 推理桥失败路径逐项归还引用 |
| G324 | P2 | F41-07 | `fbx_jni.cpp` · 获取失败与合法空值同形，预览可在失败后继续更新。可空语义 | 41 维护者 · 预览桥区分失败与合法空值 |
| G325 | P2 | F41-08 | `BuildShellIdentityLauncherTask.kt` · launcher 任务只核 LOAD 对齐下限，签后 lib 扫描未覆盖 asset。16 KB 验收范围 | 41 维护者 · 产物审计覆盖资产内 launcher |
| G326 | P2 | F41-09 | `audit_android.py` · 缺六库完整导出与剥离前后比较依据，整体收紧可见性会触及受检 C++ 符号。构建与 ABI 治理 | 41 维护者 · 原生符号逐库比较剥离前后 |
| G327 | P1 | F42-01 | `sync_example_packages.py` · 测试和普通打包写正式目录，后继构建可能消费额外项。生成目录与清单校验分离 | W005 · 扩展同步隔离测试输出与正式目录 |
| G328 | P1 | F42-02 | `xai_draw.ts` · 响应正文经异常流入日志或工具失败结果。诊断缺少字段约束 | W016 · 绘图扩展限错误输出字段 |
| G329 | P1 | F42-03 | `qqbot_openapi.ts` · 无效 2xx 回执仍投影发送成功。传输和业务判据混用 | W016 · 消息扩展按协议确认成功 |
| G330 | P1 | F42-04 | `nanobanana_draw.ts` · 部分提交请求隐式继承连接恢复，响应丢失时缺明确提交边界。缺少按操作核对的请求策略 | W016 · 绘图提交显式界定重试边界 |
| G331 | P2 | F42-05 | `sync_example_packages.py` · 命中缓存后不复核输出内容，TS 到 JS 的显式 CI 差异检查不完整。增量构建证据不足 | 42 维护者 · 扩展生成校验缓存内容与 CI 差异 |
| G332 | P2 | F42-06 | `deep-search-plugin.ts` · Hook 类型扩宽后再断言，解析和删除异常被同一分支吞没。适配边界不清 | 42 维护者 · 搜索扩展按宿主类型分流错误 |
| G333 | P2 | F42-07 | `code_runner.ts` · 运行器、宿主协议和完成回调耦合，拆分容易破坏自包含函数或结果。入口和执行责任未分离 | 42 维护者 · 运行器拆分前锁定自包含与回调 |
| G334 | P1 | F43-01 | `chatApi.ts` · POST 已发、首帧前普通网络异常可显示“未发送”，用户可能误重发。传输异常代替受理回执 | W021 · 网页聊天区分未提交和受理未知 |
| G335 | P1 | F43-02 | `ChatViewModel.ts` · 切走后原会话拒绝帧可能丢失，队列停在 submitting。显示筛选早于业务结算 | W021 · 请求按会话结算拒绝帧 |
| G336 | P1 | F43-03 | `chatApi.ts` · 缺 ID 的上传回包可能进入 ready，随正文受理被清掉。类型断言取代有效性证明 | W021 · 上传回包校验身份后才就绪 |
| G337 | P1 | F43-04 | `CustomXmlRenderer.tsx` · HTML 卡片直接交给原生 HTML 解析，脱离其他消息的文本编码约束。展示上下文缺少独立净化 | W017 · 网页卡片统一内容渲染约束 |
| G338 | P2 | F43-05 | `index.html` · 键盘仅收缩可见视口时，底栏和弹层存在遮挡风险。布局高度与可见范围分离 | 43 维护者 · 网页视口验证键盘下操作可达 |
| G339 | P2 | F43-06 | `vite.config.ts` · 产物分组后全量同步，现行步骤缺首屏及 APK 增量预算。构建成功与交付体积混用 | 43 维护者 · 网页构建按首屏和签包分别计量 |
| G340 | P2 | F43-07 | `RuntimeConnector.kt` · 通道回包未完整比对申请 ID、epoch 后再交付。握手与通道关联缺少共用断言 | 43 维护者 · 连接器交付前校验 ID 与 epoch |
| G341 | P1 | F43-08 | `ProcessSupervisor.kt` · 进程退出未确认时可能已经释放准入或启动 GC。撤销请求与资源终态混用 | W045 · 配套监督器确认退出后放行 |
| G342 | P2 | F43-10 | `build.gradle.kts` · 协议常量重复，成品校验对 CLI、辅助程序与 Bash 覆盖不齐。锁、接线、APK 缺少统一对账 | 43 维护者 · 配套包核对协议常量和签后输入 |
| G343 | P2 | F43-11 | `StdioPump.kt` · stderr 整行读取后才截断，空行也不消耗环形字节预算。限额施加过晚且缺条数维度 | 43 维护者 · 标准流按读取字节和行数限量 |
| G344 | P1 | F43-12 | `AntigravityIdentityStore.kt` · 身份读错被视作首次初始化，多实例锁与租约外读取不能保证同一代际。凭据元数据缺进程内串行边界 | W040 · 配套身份存储串行读写并区分失败 |
| G345 | P0 | F44-01 | `pr-check.yml` · 标准全新 runner 上两条技术流程的强制检查都先消费尚未检出的终端源码，正常候选被拦。前置条件倒置 | W001 · CI 先准备固定终端输入再执行强制检查 |
| G346 | P1 | F44-02 | `prepare_android_dependencies.py` · 归档摘要未锁，按根重建会覆盖同根预置输入。后续失败时原输入可能已丢失。制品身份与写入范围 | W013 · 依赖准备先核摘要，分区暂存后替换 |
| G347 | P1 | F44-03 | `pr_check.py` · 两个实际参与 APK 的 launcher 源码未触发 PR full，主分支路径也不对称。生产者与触发脱节 | W014 · CI 选择器对齐 launcher 事件 |
| G348 | P1 | F44-04 | `android-build.yml` · 默认手动 app Debug 不进审计和导出步骤，但成功后可进入上传步骤。任务别名未归并 | W014 · 手工构建先审计成功再允许上传 |
| G349 | P1 | F44-05 | `pr-check.yml` · 当前摘要、锁、资源报告并未构成可信的新增违例与语义回归统一守卫。规则与基准耦合 | W014 · 门禁由可信基准判断新增与语义变化 |
| G350 | P1 | F44-06 | `pr-check.yml` · 两套手列 Node 清单不同，修改测试文件本身不一定选中对应测试。发现与触发脱节 | W014 · Node 选测以同份清单证明覆盖 |
| G351 | P2 | F44-07 | `audit_android.py` · 同包图像运行时重复核验，另有已被通用发现覆盖的 Python 模块重复调用。证据生产与复用 | 44 维护者 · 审计入口按覆盖等价性减重 |
| G352 | P2 | F44-08 | `check_repo_hygiene.py` · 空白检查的非零状态依赖诊断行解析。未解析到时有漏报可能，文件计数混合跳过项。退出状态与计量 | 44 维护者 · 卫生检查保留非零状态及跳过口径 |
| G353 | P2 | F44-09 | `check_ubuntu_install_contract.py` · 仅做语法检查时仍输出迁移、恢复等行为通过。手动证据不分级 | 44 维护者 · 安装契约报告标明实际证据层 |
| G354 | P2 | F44-10 | `close-title-only-issues.yml` · 列表快照到关闭之间未重读，刚补充的信息可能未被计入，部分写入后也难重试。工单状态并发 | 44 维护者 · 议题自动化写前重读并逐项留结果 |
| G355 | P1 | F45-01 | `artifact_storage.md` · 默认工作区与产物根被写成互不影响，可能误判后续文件位置。跨偏好写入遗漏 | W019 · 产物契约复核目录联动 |
| G356 | P1 | F45-02 | `product_shell.md` · 旧项目快捷入口、空项目与迁移条件仍被当作默认值。历史投影 | W019 · 产品壳契约按实际迁移条件修订 |
| G357 | P1 | F45-03 | `getting_started.md` · 子智能体只读承诺失效，旧审批与资料流程仍在指导执行。执行模型更替 | W019 · 入门指南核对权限和审批 |
| G358 | P1 | F45-04 | `product_shell.md` · 按十二入口查权限、账号、配置与存储会走错层级。兼容表误用 | W019 · 设置指南按当前层级定位 |
| G359 | P1 | F45-05 | `kiyori_account.md` · 错误地把有效票据列为当前本地图片运算前提。忽略开关 | W019 · 账号契约区分本地操作与准入 |
| G360 | P1 | F45-06 | `toolbox.md` · 两个 AI 检索包被描述成可点击且付费前提示的独立页面。注册与界面混淆 | W019 · 工具指南核实实际入口与提示 |
| G361 | P1 | F45-07 | `extensions.md` · 误称清理只影响应用日志，可能损失所选来源的诊断证据。清理作用域过期 | W019 · 扩展指南说明清理范围 |
| G362 | P1 | F45-08 | `deepseek_web_search.md` · 误称 DeepSeek 只能发往官方，漏写端点配置及失败语义。信任边界缺项 | W019 · 搜索契约记录端点与失败语义 |
| G363 | P2 | F45-09 | `toolbox.md` · 工具布局、默认分组、显示名和兼容路由混用。目录投影分层不清 | 45 维护者 · 工具指南分开布局与兼容入口 |
| G364 | P2 | F45-10 | `kiyori_iconography.md` · 搜索及动作尺寸、图标角色数和媒体组件调用链过期。共享组件演进 | 45 维护者 · 图标规范按真实组件核尺寸 |
| G365 | P2 | F45-11 | `kiyori_product_shell_and_navigation.md` · 把旧包和已迁移的 Anima 工作台列作现行实现位置。包名迁移 | 45 维护者 · 导航规范改为现行工作台入口 |
| G366 | P2 | F45-12 | `memory_candidate_scoring_formula.md` · 公式无法重算检索关键词贡献。遗漏排序因子 | 45 维护者 · 记忆公式以样例复算贡献 |
| G367 | P2 | F45-14 | `music_player.md` · 旧播放器测试包无法命中当前用例。测试限定名迁移 | 45 维护者 · 音乐指南验证测试可命中 |
| G368 | P2 | F45-15 | `browser_plugin_platform.md` · 浏览器插件现行编译依赖版本写旧。版本记录未分期 | 45 维护者 · 浏览器契约从实际依赖同步版本 |
| G369 | P2 | F45-16 | `kiyori_product_shell_and_navigation.md` · 天气出口、数据来源和相机动作仍按旧壳说明。首页接线变化 | 45 维护者 · 导航规范核对天气与相机出口 |
| G370 | P2 | F45-17 | `webtoapp_packaging.md` · 打包桥阈值单位、英文工具名有误。字符串和字节混淆 | 45 维护者 · 工坊契约校准阈值及工具名 |
| G371 | P2 | F45-18 | `image_processing.md` · 图像编辑布局缺失两栏和输入法条件。分支覆盖不足 | 45 维护者 · 编辑指南明确双栏及键盘条件 |
| G372 | P1 | F51-01 | `SearchContentRepository.kt:263` · 把检索串的命中序号当成另一份文本的稳定身份 | 51 维护者（涉及 W072） · 检索命中回映净化后的目标区间 |
| G373 | P1 | F51-02 | `ReaderTitleSegmentation.kt:10` · 切段未保留原字符串合法边界与来源区间 | 51 维护者（涉及 W072） · 切段保留原串边界与映射 |
| G374 | P2 | F51-03 | `ReaderCanvasSurface.kt:3153` · 一个按区间相交，一个只查元素起点 | 51 维护者 · 按覆盖区间核跨段高亮 |
| G375 | P1 | F51-04 | `ReaderCanvasSurface.kt:1270` · 可显示的选区被当成能由单一正文锚点表示的选区 | 51 维护者（涉及 W072） · 跨正文锚点拒绝有损保存 |
| G376 | P1 | F51-05 | `RelocateMarkingTargetUseCase.kt:12` · 重定位的唯一性使用非重叠枚举 | 51 维护者 · 重叠候选也计入歧义 |
| G377 | P2 | F51-06 | `ReadBookController.kt:1277` · 标题定位被压成正文位置 0 | 51 维护者（涉及 W072） · 区分标题与正文首字 |
| G378 | P2 | F51-07 | `ReadBookController.kt:1277` · 将同章存在页等同于目标就绪 | 51 维护者（涉及 W072） · 目标页排版完成才落位 |
| G379 | P1 | F52-01 | `ReaderCanvasSurface.kt:350` · 中断只终止 Job，待提交只核页号 | 52 维护者 · 提交时校验手势与原窗 |
| G380 | P1 | F52-02 | `ReaderCanvasSurface.kt:543` · 捕获时未冻结原窗，结算时反取新起点 | 52 维护者 · 相对冻结起点结算 |
| G381 | P2 | F52-03 | `ReaderCanvasSurface.kt:638` · 长驻收集器直接调用旧模式闭包 | 52 维护者 · 切模式重取手势处理器 |
| G382 | P2 | F52-04 | `ReaderCanvasSurface.kt:638` · 把业务可翻等同于双页可绘 | 52 维护者 · 先验双页素材再进入卷页 |
| G383 | P1 | F53-01 | `BookHelp.kt:254` · 负差值仍逆序搬移，未核实际读写量，写失败后继续发布 | 53 维护者 · 收缩顺向搬移并核字节数 |
| G384 | P1 | F53-02 | `LocalBook.kt:420` · 完整条目名被压平，目标直接打开，复制先于入库 | 53 维护者 · 解包按完整条目核目标与暂存 |
| G385 | P1 | F53-03 | `ImportBookViewModel.kt:193` · 以文件名代替主键，目标可用即允许迁移 | 53 维护者 · 以书籍身份确认迁移占用 |
| G386 | P1 | F53-04 | `TextFile.kt:376` · 恰好耗尽时仍保留旧缓冲余量 | 53 维护者 · 边界耗尽清余量 |
| G387 | P1 | F53-05 | `TextFile.kt:118` · 窗口交点当成覆盖，available 当总长，单次读取当完成 | 53 维护者 · 读取循环核全窗覆盖 |
| G388 | P1 | F53-06 | `KF8Book.kt:119` · 强制要求下一位置，未区分末章 | 53 维护者 · 末章允许合法文件末端 |
| G389 | P1 | F53-07 | `EpubFile.kt:127` · 用下一文件的片段 ID 裁剪当前资源 | 53 维护者 · 片段仅裁所属资源 |
| G390 | P1 | F53-08 | `LocalBook.kt:185` · 异常被转成可保存的正文字符串 | 53 维护者 · 拒绝将解析错误写入 EPUB 缓存 |
| G391 | P1 | F53-09 | `UmdFile.kt:17` · 解析对象只按 URL 复用，没有随明确重导失效 | 53 维护者 · 重导前释放旧解析实例 |
| G392 | P2 | F53-10 | `KF6Book.kt:77` · 建末节以此前匹配到分页为前提 | 53 维护者 · 单节也形成可读尾段 |
| G393 | P2 | F53-11 | `ReadBookLoadDelegate.kt:217` · 探测和解析未限定使用期，长寿命对象缺确定释放点 | 53 维护者 · 探测失败与换书均释放流 |
| G394 | P1 | F54-01 | `AnalyzeRule.kt:210` · NativeObject 已按模式分发单段，LinkedTreeMap 也有直接读键入口，但两者只取 first。普通路径才逐段执行 | 54 维护者 · 三类对象逐段求值 |
| G395 | P1 | F54-02 | `BookChapterList.kt:74` · 请求地址被同时当成响应地址。首页和并发分支已分别传参，逐页去重无法纠正错误基址 | 54 维护者 · 逐页采纳实际响应基址 |
| G396 | P1 | F54-03 | `BookContent.kt:77` · 页内地址去重没有预置首页，下一章比较只在单链，限制并发数不限制页的归属 | 54 维护者 · 以首页和章界约束后继页 |
| G397 | P1 | F54-04 | `BookContent.kt:165` · needSave 只控制后段正文保存，标题持久化早于全文替换和验空，写前无紧邻的取消检查 | 54 维护者 · 全文验收后按意愿提交标题 |
| G398 | P1 | F54-05 | `BookChapterList.kt:287` · 回填只认文件名，未核书章键。直接替换 variable 不刷新已初始化的 variableMap | 54 维护者 · 按章键恢复并刷新派生变量 |
| G399 | P1 | F54-06 | `BookContent.kt:121` · 每页解析器不同，指向同一章节。按序 await 只保证输出次序，不能倒转已发生的写入 | 54 维护者 · 隔离各页写入再顺序归并 |
| G400 | P2 | F54-07 | `BookSourceCheckRepository.kt:122` · 目录为空保护发生在过滤前，抽样在正文开关前，空样本未进入目录错误分类 | 54 维护者 · 过滤后先判可抽样数 |
| G401 | P2 | F54-08 | `BookSourceCheckRepository.kt:133` · 分组文字兼任控制流，两个“为空”标签均不属于失效筛选。是否必须具备搜索能力还需按原配置区分 | 54 维护者 · 按原因判失效并尊重搜索开关 |
| G402 | P2 | F55-01 | `CacheBook.kt:326` · 网关不传回受理结果，选中数被当受理数 | 55 维护者 · 只按网关回执计受理 |
| G403 | P2 | F55-02 | `CacheBookService.kt:268` · 按准入进展登记，未在接收点冻结位置 | 55 维护者（涉及 W055） · 接收时冻结书与章位置 |
| G404 | P1 | F55-03 | `CacheBookService.kt:237` · 默认代次未登记，暂停清除在途标志，写后才判代 | 55 维护者（涉及 W055） · 登记首代并封住迟到写 |
| G405 | P1 | F55-04 | `CacheBookModel.kt:290` · 仅整书解冻区分来源，章暂停无条件清除 | 55 维护者 · 分开保留用户暂停 |
| G406 | P1 | F55-05 | `CacheBookModel.kt:356` · 书级布尔值无法表达多个退避章，摘书条件不完整 | 55 维护者 · 逐章计退避并重算存活 |
| G407 | P1 | F55-06 | `CacheBookModel.kt:394` · 章号代替本次执行身份，预占到挂任务之间存在窗口 | 55 维护者 · 按执行身份原子挂接 |
| G408 | P1 | F55-07 | `BookCacheManageViewModel.kt:670` · 可见、可读与已保留使用不同判据，弱检查提前短路 | 55 维护者 · 按离线正文与显式图片实物判齐 |
| G409 | P1 | F55-08 | `BookCacheManageViewModel.kt:798` · 解除排队与实际写者退出缺共同确认 | 55 维护者 · 写者退出再撤缓存 |
| G410 | P1 | F55-09 | `BookCacheMaintenanceRepository.kt:62` · 名称差集过宽，删除未经过既有文件占用关口 | 55 维护者 · 限定所属文件并核占用 |
| G411 | P2 | F55-10 | `CacheBookModel.kt:188` · 加载被当可发章，显示快照参与存活判断 | 55 维护者（涉及 W055） · 区分加载与可发章状态 |
| G412 | P1 | F56-01 | `ReadBookViewModel.kt:1162` · 以本地 Book 代替远端查询结果 | 56 维护者（涉及 W072） · 以远端值判进度 |
| G413 | P1 | F56-02 | `AppWebDav.kt:428` · 空值同时代表无记录、故障和无较新候选 | 56 维护者（涉及 W025） · 分列无记录、故障与旧进度 |
| G414 | P1 | F56-03 | `AppWebDav.kt:111` · 配置锁未覆盖消费，成功缓存与现行授权分离 | 56 维护者 · 消费前重核授权修订 |
| G415 | P1 | F56-04 | `AppWebDav.kt:410` · 文件名充当实体身份，正文缺少落地校验 | 56 维护者 · 回读正文与书籍身份 |
| G416 | P1 | F56-05 | `ReadBookLoadDelegate.kt:305` · 点击、异步结果和提交未共用一次书籍身份 | 56 维护者（涉及 W025） · 跨等待复核当前书与选择 |
| G417 | P1 | F56-06 | `ReadBookLoadDelegate.kt:328` · 不同入口未统一窄写和条件更新 | 56 维护者 · 限定进度字段和旧版本 |
| G418 | P1 | F56-07 | `WebDav.kt:410` · 没有将读取的远端版本带到写入条件 | 56 维护者 · 提交带远端前置条件 |
| G419 | P2 | F56-08 | `WebDav.kt:267` · 跨时钟用本机记账值过滤服务器时间 | 56 维护者 · 同源时间或版本比较 |
| G420 | P2 | F56-09 | `WebDav.kt:316` · 未配置、初始化、写入和确认共用不一致的布尔判断 | 56 维护者 · 分别回执初始化与落盘 |
| G421 | P2 | F56-10 | `WebDav.kt:245` · 已解码显示名与编码后路径段相比较 | 56 维护者 · 以同一编码层比较路径段 |
| G422 | P1 | F57-01 | `RssSourceImportViewModel.kt:146` · 编辑只换 sources 槽位，originals 仍按旧下标。状态和勾选未按新目标核准 | 57 维护者 · 编辑后按来源重建配对与勾选 |
| G423 | P1 | F57-02 | `RssSourceEditRepository.kt:22` · 多表写入无外层事务，未先判目标占用 | 57 维护者 · 改键前查占用并单事务更新 |
| G424 | P1 | F57-03 | `RssParserByRule.kt:39` · 来源身份、请求页与响应页混用，默认解析只取原文，条目缺有效键检查 | 57 维护者 · 按响应页解析并验条目键 |
| G425 | P1 | F57-04 | `RssArticlesViewModel.kt:62` · 双端命中替代全页三元键判断，首屏看规则配置，续页看结果 | 57 维护者 · 全页按三元键去重 |
| G426 | P1 | F57-05 | `RssSortViewModel.kt:54` · 页面实例含词，库中的分类固定为“搜索”，订阅与清旧均未区分词 | 57 维护者 · 搜索词隔离查询与清旧 |
| G427 | P1 | F57-06 | `RssArticlesViewModel.kt:53` · 页号、order 和游标是共享可变字段，无批次核验，写入和清旧分开 | 57 维护者 · 按批次原子提交并清旧 |
| G428 | P1 | F57-07 | `RssSortViewModel.kt:95` · 普通点击只填三字段，冲突 IGNORE，未记录来源时按查看页借用 | 57 维护者 · 点击按现有键更新指定字段 |
| G429 | P2 | F57-08 | `RssArticle.kt:36` · 实体相等仅比主键，整个列表直接交给 Compose 状态，展示值变化可被结构相等过滤 | 57 维护者 · 以展示投影比较内容变更 |
| G430 | P1 | F57-09 | `ReadRssViewModel.kt:117` · 路由缺 sort，优先用星标重建整行，没有按字段限定回写 | 57 维护者 · 按真实分类窄写 |
| G431 | P1 | F57-10 | `ReadRssViewModel.kt:188` · 单次查找的可变快照长期驻留，内容写用整行 REPLACE，编辑不核影响行数 | 57 维护者 · 按受影响行与版本拒旧 |
| G432 | P2 | F57-11 | `RssFavoritesViewModel.kt:44` · 写入按逗号拆分，菜单与筛选按整串比较 | 57 维护者 · 拆分与筛选共用标签边界 |
| G433 | P1 | F58-01 | `MangaReaderDataRepository.kt:62` · 无键和指定键未命中共用 Elvis 分支 | 58 维护者 · 指定键未命中即停止绑定 |
| G434 | P1 | F58-02 | `MangaReaderDataRepository.kt:70` · 文件探测套用目录，丢弃流只取成功位 | 58 维护者 · 按文件类型验证实际可读 |
| G435 | P2 | F58-03 | `LocalMangaLoader.kt:58` · 磁盘根按书键，删除责任按实例 | 58 维护者 · 同书缓存按占用退租 |
| G436 | P1 | F58-04 | `MangaReaderViewModel.kt:1215` · 请求目标兼作可提交值 | 58 维护者 · 以确认页提交进度 |
| G437 | P1 | F58-05 | `MangaReaderViewModel.kt:264` · 刷新误用失败重试，驻留与内容失效脱节 | 58 维护者 · 刷新显式废止旧内容 |
| G438 | P1 | F58-06 | `MangaReaderScreen.kt:1218` · 无请求时首槽覆盖已确认焦点 | 58 维护者 · 无导航请求保留已确认页 |
| G439 | P1 | F58-07 | `MangaPageSpread.kt:53` · 两个展示目标共用同一 item，定位总取首个 | 58 维护者 · 同组两页分别定位 |
| G440 | P2 | F58-08 | `MangaReaderViewModel.kt:343` · 用设置值和列表邻接猜测实测槽位 | 58 维护者 · 按实际槽位转换阅读位置 |
| G441 | P1 | F58-09 | `MangaChapterPageLoader.kt:36` · 卷名有合法终态，导航只承认可见原图 | 58 维护者 · 卷名遵循自身终态 |
| G442 | P1 | F58-10 | `DefaultMangaReaderSession.kt:57` · 清理排在可失败操作之后，未先排空加载 | 58 维护者 · 先排空加载再保证清理 |
| G443 | P1 | F59-01 | `MangaTranslationRepository.kt:506` · 外层识别来源变更但量字 copy 保留版本。内层仅凭版本提前返回。全 AI 排版走更早的分支，也要检查无新形状时是否保留旧值。 | 59 维护者 · 换源废止旧布局几何 |
| G444 | P1 | F59-02 | `MangaTranslationRepository.kt:347` · 只有 AI 识别将来源入分析键，最终键未补该维度。几何文件虽分来源，原始 OCR 分组已消费容器，贴图也未核计划内容。 | 59 维护者 · OCR 与贴图键含源修订 |
| G445 | P1 | F59-03 | `MangaTranslationRepository.kt:283` · 引擎多次取 live provider，云身份与实际配置分读。最终检查重用旧 models，持续变更即使拒绝整页也晚于分段写入，来回切换更难识别。 | 59 维护者 · 冻结模型配置到分段提交 |
| G446 | P1 | F59-04 | `MainNavGraph.kt:716` · 只清发起者的映射，重绑遇已检查页会跳过。删除返回值也未逐项核实。进程重建后重查可避开内存残留。 | 59 维护者（涉及 W074） · 广播清理并复核磁盘和驻留页 |
| G447 | P1 | F59-05 | `MangaTranslationViewModel.kt:96` · 草稿按整表替换，异步读取只比书名。Map 加法重写旧值不移动重复键，takeLast 按迭代位置裁切，值优先不足以保护旧项。 | 59 维护者 · 草稿按修订合入并保护新近项 |
| G448 | P1 | F59-06 | `MangaTranslationRepository.kt:585` · generation 保护 UI，ensureActive 保护部分步骤。术语按带写入 book.json，早于整页提交且没有绑定本页起始的人工词表修订。 | 59 维护者 · 整页确认后按词表修订写回 |
| G449 | P2 | F59-07 | `MangaLocalEngine.kt:46` · 具体故障继承 IllegalStateException，外层泛捕获覆盖内层分类。纯 OCR 分支会抛出，AI 现有测试明确允许无提示图继续，故仅认定诊断与契约缺口。 | 59 维护者 · 区分 OCR 错误与可选提示 |
| G450 | P2 | F59-08 | `MangaPageComposer.kt:14` · 布局检查采用四边就近取整，绘制把布局和擦除合并为同一列表，统一调用左上截断的 pageRect。实际可见性取决于差分内容。 | 59 维护者 · 绘制与擦除统一边界取整 |
| G451 | P1 | F60-01 | `ReadAloud.kt:67` · 后端探测只看绑定或已有 cue，未覆盖正则和无 cue 默认。路由器只在可用后端集合内保护 | 60 维护者（涉及 W049/W055） · 按有效音色与无提示默认选后端 |
| G452 | P1 | F60-02 | `RegexCastSplitter.kt:78` · 删除命中后两段拼为一条，仅保留首点与缩短长度，连续区间校验无法还原中间缺口 | 60 维护者 · 每段保留原文映射 |
| G453 | P1 | F60-03 | `ReadAloudCastDelegate.kt:580` · nearest 匹配有保护，但句内偏移取入口游标，实时更新只写 currentProgress。内部重排复用新会话入口 | 60 维护者 · 句内定位跟随实时偏移 |
| G454 | P1 | F60-04 | `HttpReadAloudService.kt:222` · 起点读播放器，循环用原时长等分 delay，变速只更新播放参数，缓冲分支未暂停该循环。正常跳转取消任务能防跨队列，不能校正本句 | 60 维护者（涉及 W055） · 按播放时钟校正变速与缓冲 |
| G455 | P1 | F60-05 | `HttpReadAloudService.kt:137` · 统一语音键只用引擎 ID 与显示名，总键混入服务初始全局语速。音色修订保护仅部分引擎具备 | 60 维护者（涉及 W055） · 缓存只认有效合成配置 |
| G456 | P1 | F60-06 | `HttpReadAloudService.kt:345` · 文件分支先取下载，流式和段间流式复播直接装流源。同名请求键不会让 SimpleCache 自动读取按书目录 | 60 维护者（涉及 W055） · 流式复播核本地可用项 |
| G457 | P1 | F60-07 | `HttpReadAloudService.kt:670` · 过滤 null 后无条件 upsert，目录只看行，删除只看本行。失败计数与进度原子更新不验证剩余引用 | 60 维护者（涉及 W055） · 逐段核下载实体与共享引用 |
| G458 | P1 | F60-08 | `HttpReadAloudService.kt:756` · 锁释放方无条件摘表，未计等待者。缓存改名失败和永久下载均可直接复制到可读路径，长度检查不足 | 60 维护者（涉及 W055） · 等待者退出才摘锁并完整发布 |
| G459 | P2 | F60-09 | `BaseReadAloudService.kt:728` · 普通恢复不走 play 的 BGM resume。同场景只调音量，空场景 stop 在 player 为空时早退，未取消准备中的切换 | 60 维护者（涉及 W055） · 恢复时对账背景音状态 |
| G460 | P2 | F60-10 | `HttpReadAloudService.kt:189` · 变声预排有代际，音效 Handler、媒体消息与 prepareAsync 只有路径或释放状态，未随访问作废 | 60 维护者（涉及 W055） · 音效和媒体消息同代提交 |
| G461 | P2 | F60-11 | `VoiceAudition.kt:28` · busy、播放器与释放仅约束单组合实例，输出仅按音色 id 的 hashCode 命名，未检查新参数或读者 | 60 维护者（涉及 W055） · 按试听请求隔离产物与输出 |
| G462 | P1 | F61-01 | `ChatHistoryManager.kt:402` · 批内集合只能挡住已知 ID，保存和失败删除都未证明本次新建所有权 | 61 维护者（涉及 W030） · 按本次新建证明回收 |
| G463 | P1 | F61-02 | `ChatHistoryManager.kt:429` · 每 ID 互斥锁不提供回滚。局部清空有事务，整体替换无同一事务 | 61 维护者（涉及 W030） · 还原在同一事务封口 |
| G464 | P1 | F61-03 | `ChatHistoryManager.kt:1030` · 进程内分配器只观察显式值，非唯一时间键被当成单条身份 | 61 维护者（涉及 W030） · 校验旧时间冲突与单条定位 |
| G465 | P1 | F61-04 | `ChatViewModel.kt:1011` · 快照逐项传裸 ID，标准树删除复核锁及存在性，未带归档前提 | 61 维护者（涉及 W030/W052） · 删除前复核归档资格 |
| G466 | P1 | F61-05 | `ChatViewModel.kt:983` · runCatching 结果未消费，数量对只表达成功与根锁定，丢掉 D 的阶段信息。未认定父任务取消一定失效 | 61 维护者（涉及 W052） · 保留逐项删除阶段 |
| G467 | P2 | F61-06 | `ChatHistorySettingsScreen.kt:664` · edit 外以投影预判。启动存在性检查能清无效 ID，不能找回被误清的 B，原正文仍在 | 61 维护者（涉及 W030） · 在偏好提交内复核当前选择 |
| G468 | P1 | F61-07 | `ChatHistoryManager.kt:317` · 最终文件名只精确到秒，失败按路径删除，ZIP 内去重不保护外层 | 61 维护者（涉及 W030） · 独占创建导出候选 |
| G469 | P2 | F61-08 | `ChatBackupSettingsScreen.kt:997` · 已提交计数只在正常返回可见，统计刷新和提交共用 catch。全跳过原本单独按 total=0 判断 | 61 维护者（涉及 W030） · 分报持久化与刷新结果 |
| G470 | P1 | F62-01 | `ChatViewModel.kt:2145` · 部分写入口未传目标，完成无逐项回执 | 62 维护者（涉及 W052） · 入口冻结附件目标并逐件确认 |
| G471 | P1 | F62-02 | `AttachmentDelegate.kt:933` · 仅看载荷类型，未判断工具成功 | 62 维护者（涉及 W012） · 工具成功才接纳附件 |
| G472 | P1 | F62-03 | `AIMessageManager.kt:275` · 异常被折回普通标记 | 62 维护者（涉及 W020） · 失败保持不可发送状态 |
| G473 | P1 | F62-04 | `MNNProvider.kt:284` · 预处理缺失被替换为空串 | 62 维护者 · 预处理错误阻止空串发送 |
| G474 | P2 | F62-05 | `AttachmentSelector.kt:129` · 入口分发后未保留回调次序 | 62 维护者（涉及 W052） · 按选择序列合并回调 |
| G475 | P2 | F62-06 | `UserMessageComposable.kt:549` · 非图片被二分为音频和视频 | 62 维护者（涉及 W031/W085） · 按真实媒体类型展示 |
| G476 | P2 | F62-07 | `MediaLinkParser.kt:70` · 重读使用可空过滤，未核对完整集合 | 62 维护者 · 发送前核全量引用 |
| G477 | P1 | F63-01 | `MessageCoordinationDelegate.kt:176` · 内部提交复用外部破坏性变更 | 63 维护者 · 分离内部绑定提交和外部切换 |
| G478 | P1 | F63-02 | `ModelPromptsSettingsScreen.kt:2928` · 群不可用和未选择群共用落点 | 63 维护者（涉及 W057） · 群不可用时拒绝错误落点 |
| G479 | P1 | F63-03 | `CharacterCardManager.kt:162` · 单项投影未验证目录成员 | 63 维护者 · 校验激活项仍在目录 |
| G480 | P1 | F63-04 | `PromptActivationCoordinator.kt:15` · 未消费激活结果，后续动作缺资格校验 | 63 维护者（涉及 W031/W052） · 消费激活结果并重核资格 |
| G481 | P1 | F63-05 | `CharacterCardManager.kt:806` · 历史显示名被当作唯一身份 | 63 维护者（涉及 W057） · 历史名称冲突时禁止猜测 |
| G482 | P1 | F63-06 | `MessageCoordinationDelegate.kt:1398` · 持有角色 ID，未持有同版请求输入 | 63 维护者 · 准入冻结同版角色输入 |
| G483 | P1 | F63-07 | `CharacterCardManager.kt:495` · 跨存储清理缺少一致读取和写前确认 | 63 维护者 · 清理前核跨库绑定 |
| G484 | P2 | F63-08 | `CharacterGroupCardManager.kt:105` · 创建附带激活绕过统一协调器 | 63 维护者（涉及 W057） · 创建后走统一激活 |
| G485 | P2 | F63-09 | `ModelPromptsTagComponents.kt:376` · 更新与按 ID 读取均缺存在性约束 | 63 维护者 · 按 ID 验存在及更新行数 |
| G486 | P2 | F63-10 | `CharacterCardManager.kt:1315` · CHAT 把空值与缺键合并，VOICE 已区分 | 63 维护者 · 区分显式空与缺配置 |
| G487 | P1 | F64-01 | `RateLimitedAIService.kt:59` · 两个挂起点各自提交。取得标记只能防多还信号量，不能把时间戳移到实际放行时 | 64 维护者 · 额度按实际放行时刻结算 |
| G488 | P1 | F64-02 | `RateLimiterRegistry.kt:8` · compute 只保证单次替换，旧引用与历史仍分离。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestConcurrencyRegistry.kt:14-26` 为同一交接需处理的旧并发旁证 | 64 维护者 · 换代交还旧并发与时间历史 |
| G489 | P1 | F64-03 | `MultiServiceManager.kt:114` · 再按身份读盘。异常归还能保护租约，却无法识别成功读出的异版参数 | 64 维护者 · 租约携同版参数 |
| G490 | P1 | F64-04 | `ModelConfigModelBindingCoordinator.kt:117` · 写者锁与服务锁不同。异常补偿仅在写失败后启动，未隔离读者。固定角色卡另有写入步骤，未证明全部路由可达 | 64 维护者 · 读写隔离模型绑定提交 |
| G491 | P2 | F64-05 | `ApiKeyProvider.kt:42` · `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt:485-490` 按构造创建实例，互斥只在实例内，DataStore 写时位置已算完。随机模式无此推进要求 | 64 维护者 · 同源轮换一次推进 |
| G492 | P2 | F64-06 | `AdvancedSettingsSection.kt:199` · 只筛数字，未区分空串与非空溢出。防抖和保存锁都接收已归零的状态 | 64 维护者 · 拒绝越界数字转成零额度 |
| G493 | P2 | F64-07 | `RateLimitedAIService.kt:59` · 外层只见流，内部另有尝试循环。现有文案未界定计数单位，尚无证据承诺服务端逐次限额 | 64 维护者 · 分别计逻辑请求与内部尝试 |
| G494 | P2 | F64-08 | `ModelConfigScreen.kt:533` · 两处直接建原服务。禁止重试或 finally 释放无法共享调度。功能测试还有委托增强服务的分支，不能整页重复包裹 | 64 维护者 · 补直建服务准入且不重复限流 |
| G495 | P1 | F65-01 | `ToolPkgJsAiProviderService.kt:658` · 兼容 getter、新三桶与示例总数混用。上限裁剪不能恢复来源 | 65 维护者 · 分列兼容总量与分桶来源 |
| G496 | P1 | F65-02 | `ToolPkgJsAiProviderService.kt:60` · 非法字段被裁整并只标缓存 INVALID，覆盖按非空判断。推理未核输出上界，合并后也未复核 | 65 维护者 · 核合法值、推理上界和覆盖 |
| G497 | P1 | F65-03 | `MessageDao.kt:353` · 两条查询按正数替代覆盖。DTO 已失去来源，后端合法的 0 无法靠 UI 猜回 | 65 维护者 · 保留零值覆盖语义 |
| G498 | P1 | F65-04 | `ApiPreferences.kt:1046` · 仅用有量键驱动已知模型和行，请求数只读取一次。事务内已写请求不能使页面自动同步 | 65 维护者 · 请求变化也驱动统计投影 |
| G499 | P2 | F65-05 | `ApiPreferences.kt:110` · 清理前缀漏 provider_cache_metric_prompt_，单模型清理正确。未见生产调用此聚合 getter，不能报当前页面必崩 | 65 维护者 · 对齐批量与单项清理键 |
| G500 | P1 | F65-06 | `TokenUsageStatisticsScreen.kt:788` · 协程重复读可变 selectedModel，模式和三价分次挂起，内存先发。数字校验不保护目标身份 | 65 维护者 · 冻结计价对象并整体提交 |
| G501 | P2 | F65-07 | `TokenUsageStatisticsScreen.kt:147` · 读取把缺值与零合并，remember 只保护当前组合，模型和趋势没有历史价格输入。重估是现状，不能标作历史实付 | 65 维护者 · 区分零价、缺值与当前重估 |
| G502 | P2 | F65-08 | `UsagePresentation.kt:65` · 窗口只参与合并资格，未参与数值资格。生产仅检到定义，直接调用见测试，限契约风险 | 65 维护者 · 窗口外值不参与当窗展示 |
| G503 | P1 | F66-01 | `OpenAIHostedWebSearchResponseParser.kt:178` · 覆盖率分母丢失原动作粒度，missing 索引指向原 output | 66 维护者 · 逐动作核来源覆盖 |
| G504 | P1 | F66-02 | `OpenAIHostedWebSearchResponseParser.kt:159` · 诊断 URL 越过证据模式边界，去重只保护已重合的 URL | 66 维护者 · 诊断地址不入证据 |
| G505 | P2 | F66-03 | `OpenAIHostedWebSearchEvidence.kt:177` · 校验引用表但只要求派生答案为字符串，未按真实区间比对。标准写端有生成逻辑，未证实常态损坏 | 66 维护者 · 还原比对答案区间 |
| G506 | P2 | F66-04 | `OpenAIHostedWebSearchResponseParser.kt:576` · 转换早于类型核验，范围检查未核 UTF-16 边界。发生率未知 | 66 维护者 · 按原数值和合法字符界校验 |
| G507 | P2 | F66-05 | `DeepSeekWebSearchResponseParser.kt:11` · 接入端收到 request 却未传上限，还原仅核自洽，未核请求约束 | 66 维护者 · 执行与还原同守请求上限 |
| G508 | P1 | F66-06 | `ToolExecutionLimits.kt:6` · 先统一保存预览再识别证据，末级仅保 XML 闭合，未保证内部 JSON 原子性 | 66 维护者 · 预览裁剪先保结构 |
| G509 | P1 | F66-07 | `ToolExecutionManager.kt:148` · 协议工具名与目标工具名用于同一字段，精确匹配在外层名上失效 | 66 维护者 · 目标选投影且协议名保留 |
| G510 | P1 | F66-08 | `ConversationService.kt:800` · 历史做调用闭合和文件工具特判，缺少同一搜索投影 | 66 维护者 · 重放也按搜索投影核验 |
| G511 | P1 | F67-01 | `MemoryAutoSaveScheduler.kt:249` · Room 查询下界代替提示词实际覆盖，最新触发还是墙钟时间 | 67 维护者 · 以提示词实际覆盖推进游标 |
| G512 | P1 | F67-02 | `MemoryLibrary.kt:650` · 局部 runCatching 转 null，缺少写入结果 | 67 维护者（涉及 W026） · 持久化失败不确认记忆 |
| G513 | P1 | F67-03 | `MemoryGovernanceStore.kt:169` · 发布在写前，失败只记日志，替换失败直接写原件 | 67 维护者 · 替换成功再发布治理状态 |
| G514 | P1 | F67-04 | `MemoryGovernanceStore.kt:153` · 同一截断规则用于待办和历史 | 67 维护者 · 待办与历史分开保留 |
| G515 | P1 | F67-05 | `MemoryRepository.kt:4159` · 查 PENDING、写事实与标记分离，按 ID 无条件转态且未验返回 | 67 维护者（涉及 W026） · 按提案状态领取并核影响行 |
| G516 | P1 | F67-06 | `ChatMemoryRebuildManager.kt:93` · 冻结了对象和空间却只检查协程存活，未核来源仍有效 | 67 维护者 · 回写前重核来源与空间 |
| G517 | P1 | F67-07 | `ChatHistoryManager.kt:3164` · 先由缓存过滤勾选项，再用计划数覆盖勾选数。即使已有严格读，未进入计划的 ID 也不会调用它 | 67 维护者（涉及 W030） · 以勾选身份全集逐个结算 |
| G518 | P1 | F67-08 | `MemoryScreen.kt:328` · 删除只处理绑定、偏好和对象库，治理文件位于独立目录 | 67 维护者（涉及 W023/W026） · 删空间同步核治理文件 |
| G519 | P1 | F67-09 | `MemoryAutoSaveScheduler.kt:50` · 分组保护从标处理之后才开始，外层 finally 只复位标记 | 67 维护者 · 标记处理中也覆盖异常清理 |
| G520 | P2 | F67-10 | `MemoryAutoSaveCandidateRepository.kt:36` · 仅单批去重，候选、提案和事件键不一致 | 67 维护者（涉及 W026） · 跨批按稳定来源去重 |
| G521 | P2 | F67-11 | `MemoryViewModel.kt:1099` · 内存优先于已改偏好，轮末还能覆盖新设置 | 67 维护者（涉及 W026） · 轮末写回对照设置代际 |
| G522 | P1 | F68-01 | `MemoryRepository.kt:2175` · 历史约束只落在关系展示，传播仍用当前边 | 68 维护者（涉及 W026） · 图传播沿历史时点筛边 |
| G523 | P1 | F68-02 | `MemoryRepository.kt:1045` · 只复核结果 ID，未复核贡献源 | 68 维护者（涉及 W026） · 复核每个贡献源 |
| G524 | P1 | F68-03 | `MemoryRepository.kt:1937` · 两支采用不同参考时刻 | 68 维护者（涉及 W026） · 两支共享查询时点 |
| G525 | P1 | F68-04 | `MemoryRepository.kt:814` · 忽略大小写匹配却按原字符串去重 | 68 维护者（涉及 W026） · 去重与匹配统一大小写 |
| G526 | P1 | F68-05 | `MemoryRepository.kt:294` · 拆词为空与主动浏览共用返首块路径 | 68 维护者（涉及 W026） · 无有效词不伪装浏览 |
| G527 | P2 | F68-06 | `MemoryRetrievalScorer.kt:66` · 确定性排序晚于按名次计分 | 68 维护者（涉及 W026） · 先定同分次序再评分 |
| G528 | P2 | F68-07 | `MemoryQueryCursors.kt:29` · 记录了标题语言但比较器未消费它 | 68 维护者（涉及 W026） · 按记录的标题语言比较 |
| G529 | P2 | F68-08 | `MemoryQueryCursors.kt:66` · 未发布对象计入淘汰容量 | 68 维护者（涉及 W026） · 未发布游标不挤占可见容量 |
| G530 | P1 | F69-01 | `ToolExecutionManager.kt:1061` · INSPECT 白名单之外与 CLAIM 余项统一降成 success=false，丢失未决类别 | 69 维护者 · 区分未决、拒绝和业务失败 |
| G531 | P1 | F69-02 | `ToolExecutionManager.kt:1433` · 只看聚合是否结束和异常类型，未逐段使用已进入执行器、已提交的证据 | 69 维护者（涉及 W030） · 按进入、交账、审计分段定态 |
| G532 | P2 | F69-03 | `ToolExecutionManager.kt:908` · 发布结果数与执行器实际进入次数混用，只有超额拒绝专门排除 | 69 维护者 · 只以真实进入计执行 |
| G533 | P2 | F69-04 | `ToolExecutionManager.kt:966` · 提前完成分支跳过审计，复用事件不读取结果 success | 69 维护者 · 拒绝与复用均保留真实结果审计 |
| G534 | P2 | F69-05 | `ToolExecutionManager.kt:1067` · 领取的异常收尾只在单项 executeTool 内，批次登记到领取之间无对应收尾 | 69 维护者 · 批次登记至领取间也要收尾 |
| G535 | P1 | F70-01 | `ChatHistoryManager.kt:4229` · 切片左界开区间与累计摘要语义冲突 | 70 维护者（涉及 W030） · 累计摘要覆盖左边界 |
| G536 | P1 | F70-02 | `MessageCoordinationDelegate.kt:565` · 门禁使用容错展示读端 | 70 维护者（涉及 W030） · 提交后严格读成功才续发 |
| G537 | P1 | F70-03 | `MessageCoordinationDelegate.kt:68` · 区间快照不代表完整重试输入，未触发计划时也未消费 | 70 维护者 · 重试按完整输入消费快照 |
| G538 | P1 | F70-04 | `MessageCoordinationDelegate.kt:2611` · 三个调用点之一省略可空上下文 | 70 维护者 · 三入口统一传递上下文 |
| G539 | P2 | F70-05 | `ConversationService.kt:253` · 用第二阶段的变化判断两阶段最终来源 | 70 维护者 · 按两阶段全链判来源 |
| G540 | P2 | F70-06 | `ConversationInputProjection.kt:15` · 文本包含判断充当本轮已注入标记 | 70 维护者 · 本轮以显式注入事实去重 |
| G541 | P1 | F70-07 | `CodexEngineAdapter.kt:325` · 监听有效期宽于操作，旧事件可直接确认 | 70 维护者（涉及 W088） · 确认仅消费本次监听事件 |
| G542 | P2 | F70-08 | `CodexEventReducer.kt:188` · 旧事件无 ID，仅向后按两步距离抑制 | 70 维护者（涉及 W029） · 旧事件按可证明身份去重 |
| G543 | P1 | F71-01 | `WorkflowExecutor.kt:426` · 逆向依赖闭包同时充当执行许可，删去唯一触发边又将空集放行 | 71 维护者 · 依触发源核可执行分支 |
| G544 | P1 | F71-02 | `WorkflowExecutor.kt:144` · 节点状态与本地化文案相互转换 | 71 维护者 · 状态与本地化展示分离 |
| G545 | P1 | F71-03 | `WorkflowRepository.kt:76` · 检查与占用分锁，清理以 isActive 代替实际离场 | 71 维护者（涉及 W036） · 登记互斥至实际退出 |
| G546 | P1 | F71-04 | `WorkflowRepository.kt:288` · 定义与统计共用文件，读改写缺共同串行边界 | 71 维护者（涉及 W036） · 按修订更新统计并保留删除 |
| G547 | P1 | F71-05 | `WorkflowExecutor.kt:103` · 执行数据直接进入两条诊断路径 | 71 维护者（涉及 W036） · 诊断只存必要阶段 |
| G548 | P1 | F71-06 | `ScheduleConfigDialog.kt:97` · 表单、预览、入队缺共同的可执行计划 | 71 维护者（涉及 W036） · 表单和入队共用合法计划 |
| G549 | P1 | F71-07 | `WorkflowSchedulerInitializer.kt:28` · 没有把计划身份与在途请求对账 | 71 维护者（涉及 W036） · 启动对账有效在途计划 |
| G550 | P2 | F71-08 | `WorkflowExecutor.kt:515` · 常规返回和取消使用不同结算路径 | 71 维护者（涉及 W036） · 取消也结算当轮状态 |
| G551 | P1 | F72-01 | `PackageManager.kt:1189` · 候选内、跨候选和依赖键的等价规则分离 | 72 维护者（涉及 W039） · 三处统一包名等价规则 |
| G552 | P1 | F72-02 | `ToolPkgLoadOrder.kt:41` · 启用另写实体查找逻辑 | 72 维护者（涉及 W039） · 启用复用虚拟依赖解析 |
| G553 | P1 | F72-03 | `PackageManager.kt:1326` · 当前可运行集合被当作用户意愿 | 72 维护者（涉及 W039） · 暂不可用时保留启用意愿 |
| G554 | P1 | F72-04 | `PackageManager.kt:3993` · 删除未共用依赖准入和代际失效 | 72 维护者（涉及 W039） · 删除先核反向依赖再失效 |
| G555 | P1 | F72-05 | `PackageManager.kt:989` · 写锁内逐表替换，读端无统一视图 | 72 维护者（涉及 W039） · 读者只见同代完整表 |
| G556 | P1 | F72-06 | `PackageManager.kt:1875` · 扫描未按来源变更撤销投影 | 72 维护者（涉及 W039） · 重扫后撤销已失效脚本 |
| G557 | P2 | F72-07 | `PackageManager.kt:537` · 快照与登记分离，广播缺少提交后错误边界 | 72 维护者（涉及 W039） · 快照订阅无缝并隔离通知异常 |
| G558 | P2 | F72-08 | `PackageManager.kt:1262` · 成功和失败共用内容缓存 | 72 维护者（涉及 W039） · 失败缓存允许明确重查 |
| G559 | P1 | F73-01 | `ToolPkgChatInputHookBridge.kt:136` · 内层最终 ALLOW 携带 text，外层只认 REPLACE | 73 维护者 · 传递内层改写后的最终文本 |
| G560 | P1 | F73-02 | `ToolPkgChatInputHookBridge.kt:80` · 错误文案代替超时来源，执行返回缺截止复核 | 73 维护者 · 以结构化截止结果分类 |
| G561 | P1 | F73-03 | `ChatRuntimeHookRegistry.kt:53` · 外层协程计时未下传到同步等待，内循环无取消检查 | 73 维护者（涉及 W059） · 把取消与预算传到底层等待 |
| G562 | P1 | F73-04 | `ToolPkgCommonBridgePlugin.kt:225` · 用消费进度决定补发，用主线程转交中间值，清理排在可取消等待之后 | 73 维护者（涉及 W059） · 流按投递序号闭合并保证释放 |
| G563 | P1 | F73-05 | `ChatViewHookPluginRegistry.kt:54` · 加锁在异步任务内，重放与实时事件没有共同的序号检查 | 73 维护者 · 实时和重放按序拒旧 |
| G564 | P2 | F73-06 | `ToolPkgToolLifecycleBridge.kt:31` · 只存事件和载荷，出队才取订阅者 | 73 维护者 · 限定积压并按事件时订阅投递 |
| G565 | P1 | F73-07 | `ToolPkgComposeDslScreen.kt:1815` · 文本队列只听 settled，编辑失败也完成 Unit | 73 维护者 · 编辑确认后才继续保存 |
| G566 | P2 | F73-08 | `ToolPkgChatMessageMenuItemBridge.kt:151` · 用户态映射最后写入宿主身份键，实际容器和脚本路径仍单独绑定 | 73 维护者 · 宿主身份键禁止被扩展覆盖 |
| G567 | P1 | F74-01 | `MCPStarter.kt:519` · 把部署前身份用到部署后，保存没有原值条件 | 74 维护者（涉及 W002） · 部署后按已提交配置发布 |
| G568 | P1 | F74-02 | `MCPStarter.kt:731` · 桥登记键由文案导出，执行键来自持久 ID | 74 维护者（涉及 W002） · 桥按稳定登记键解析 |
| G569 | P1 | F74-03 | `MCPStarter.kt:616` · 新鲜度只控制是否发起发现，发布再读只比指纹 | 74 维护者（涉及 W002） · 过期清单重新验证后才发 |
| G570 | P1 | F74-04 | `PackageManager.kt:4079` · 激活仅开头检查登记，末尾逐项追加，绕开配置发布检查和集合替换 | 74 维护者（涉及 W039） · 按当前配置原子替换 MCP 集合 |
| G571 | P1 | F74-05 | `MCPToolExecutor.kt:283` · 两次取连接，提交未持有同代资格 | 74 维护者 · 连接与执行同代交接 |
| G572 | P2 | F74-06 | `MCPRepository.kt:389` · 直接用返回名写独立状态，未与安装成员及删除顺序核对 | 74 维护者 · 刷新核安装成员与撤销次序 |
| G573 | P2 | F74-07 | `MCPSharedSession.kt:30` · 双检只判断非空，未复核终端生命周期 | 74 维护者（涉及 W002） · 终端仍存活才复用桥 |
| G574 | P1 | F75-01 | `MarketStatsApiService.kt:713` · UI、默认版本和标记没有共用同一选择 | 75 维护者 · 元数据、安装与标记同版 |
| G575 | P1 | F75-02 | `SkillRepository.kt:112` · 缓存键、仓库目标和统计未绑定选中版本 | 75 维护者 · 缓存与统计均绑定目标版本 |
| G576 | P1 | F75-03 | `ArtifactLocalInstallSupport.kt:172` · 冲突分类放行，ToolPkg 缺旧内容条件 | 75 维护者（涉及 W039） · 先验归属和旧内容再更新 |
| G577 | P1 | F75-04 | `MarketInstallMarker.kt:61` · 压平来源，未校对目标集合和内容 | 75 维护者 · 逐根回读完整清单 |
| G578 | P1 | F75-05 | `MarketEntryInstallController.kt:97` · 未将领域提交与收尾分开传递 | 75 维护者 · 安装提交与通知收尾分报 |
| G579 | P1 | F75-06 | `UnifiedMarketBrowseViewModel.kt:269` · 进度共享，结果失效和读取代际不完整 | 75 维护者 · 按页面和版本拒绝旧结果 |
| G580 | P2 | F75-07 | `ArtifactLocalInstallSupport.kt:181` · 资源交接跨越可取消边界 | 75 维护者 · 取消也确认暂存文件归还 |
| G581 | P1 | F76-01 | `WorkspaceManager.kt:479` · 刷新跳过脏标签，本地还跳过非递增时间。传给工具的只有路径、正文与环境，内存相等不能验证磁盘 A | 76 维护者（涉及 W060） · 保存前核编辑基线 |
| G582 | P1 | F76-02 | `EditorDocument.kt:410` · 预编辑无历史，提交才从已变的 buffer 取前像。finish 只清区、通知选区与重绘，未走正文发布 | 76 维护者 · 预编辑单独保留撤销前像 |
| G583 | P1 | F76-03 | `ConversationChangesTab.kt:1289` · 按钮防重入不冻结编辑，Applied 未比当前草稿，后续重读只替换 loaded | 76 维护者（涉及 W084） · 保存回执只清对应草稿 |
| G584 | P1 | F76-04 | `ConversationChangesTab.kt:533` · 返回和切文件有保护，撤销只看 saving，先清 inspectingFile 再询问 | 76 维护者（涉及 W084） · 离开详情先确认未存内容 |
| G585 | P1 | F76-05 | `WorkspaceChangesEngine.kt:433` · 前置摘要有用，后置未比较目标。摘要来自返回字符串重编码，BOM 标志固定 false，不能证明原字节 | 76 维护者 · 复核落地字节和编码 |
| G586 | P1 | F76-06 | `WorkspaceBackupManager.kt:707` · 路径检查哈希形状，写工具检查 success，未比对象及写后字节。整批 980-988 已验对象，单文件未复用 | 76 维护者 · 核基线对象与还原后摘要 |
| G587 | P2 | F76-07 | `EditorDiffDecorations.kt:286` · 全量替换先记录末尾偏移，再单独应用实际选区，命令后像未同步 | 76 维护者 · 重做恢复命令最终选区 |
| G588 | P2 | F76-08 | `WorkspaceChangesEngine.kt:168` · 失败与合法空值合并，外层错误横幅收不到异常，日志无助于本次复核 | 76 维护者 · 快照读错保留失败态 |
| G589 | P2 | F76-09 | `WorkspaceChangesEngine.kt:323` · Git 及本地读端剥 BOM，比较折叠 CRLF，空行数组丢弃字节差异；末尾换行仍可能产生空尾行 | 76 维护者（涉及 W084） · 差异保留 BOM 和实际换行 |
| G590 | P1 | F77-01 | `UserscriptRepository.kt:374` · 检查响应直接充当安装正文，暂存校验只证明字节一致 | 77 维护者 · 分开查版本与取正文 |
| G591 | P2 | F77-02 | `WebSessionUserscriptManager.kt:2671` · 新基线匹配时无条件复用同 ID 的旧状态 | 77 维护者（涉及 W012） · 基线换代重新判启用 |
| G592 | P1 | F77-03 | `UserscriptBootstrapScript.kt:194` · 接收只通知，读取闭包未同步 | 77 维护者 · 监听回调前同步读视图 |
| G593 | P1 | F77-04 | `UserscriptRepository.kt:447` · 逐次存取互斥，读取、提交、通知入队与卸载未共同排序 | 77 维护者（涉及 W012） · 串行存取、通知与卸载 |
| G594 | P2 | F77-05 | `UserscriptTabStateStore.kt:6` · 清理仅按 sessionId，缺删除项目维度 | 77 维护者 · 删除项目清理所属标签状态 |
| G595 | P2 | F77-06 | `WebSessionUserscriptUiStateStore.kt:166` · 写入未核对发起检查的修订及当前检查轮次 | 77 维护者 · 检查结果绑定脚本修订 |
| G596 | P1 | F78-01 | `WebSessionBookmarkPolicy.kt:479` · 目标按 updatedAt 倒序破平局，写回时刷新同一字段。有效结构仅验证身份与拓扑 | 78 维护者 · 同序候选按稳定键决胜 |
| G597 | P2 | F78-02 | `WebSessionBookmarkPolicy.kt:480` · 目标按存量原文分组，导入按规范地址查找。存储结构验证不要求 URL 已规范化 | 78 维护者 · 旧地址与导入共用规范化 |
| G598 | P2 | F78-03 | `BrowserBookmarkFiles.kt:68` · 请求空间冻结、防双击及 edit 的不可取消区均未覆盖这段交接 | 78 维护者 · 导入提交后保留结果交接 |
| G599 | P2 | F78-04 | `WebSessionBookmarkSheet.kt:260` · 搜索投影按全空间，备份按当前树。冻结正确但入口未标明作用范围 | 78 维护者 · 区分全局搜索与当前树导出 |
| G600 | P2 | F78-05 | `WebSessionBookmarkDialogs.kt:459` · 共用对话框先 trim，严格 UTF-8 计数只能看到裁剪后文本。自动预填上限不约束手动输入 | 78 维护者 · 原始输入先核字节预算 |
| G601 | P1 | F79-01 | `tools.json:1111` · 目标冲突许可与源身份校验分离，原子替换无法纠正目标选错 | 79 维护者 · 先验目标不占源 |
| G602 | P1 | F79-02 | `runtime.ts:483` · 逐件提交，正常返回才汇总，异常没有带回进度 | 79 维护者 · 逐件保留已发布清单 |
| G603 | P1 | F79-03 | `budget.py:33` · 先截内容再截结构，第二层只序列化 data，丢了第一层指针 | 79 维护者 · 二次裁剪保留全文引用 |
| G604 | P1 | F79-04 | `edit.py:349` · 只重编绘图 ID 和关系，正文书签随深复制进入同一命名空间 | 79 维护者 · 合并时重映射书签与引用 |
| G605 | P1 | F79-05 | `xlsx_reader.py:93` · reader 已限行，转文本未携带覆盖范围，统一差异计算只比较前缀 | 79 维护者 · 比较前确认已读范围 |
| G606 | P2 | F79-06 | `validate.py:49` · XML 校验按值前缀判断，未区分 t=str 与 t=e | 79 维护者 · 按单元类型核公式缓存 |
| G607 | P2 | F79-07 | `edit.py:35` · 写端可递归定位，普通读取只遍历顶层 | 79 维护者 · 成组对象读写同路径 |
| G608 | P2 | F79-08 | `pdf_reader.py:128` · 读库下标被直接投影，图像缺原页关联 | 79 维护者 · 块与图片统一到原页 |
| G609 | P1 | F79-09 | `commands.json:1714` · 空选择与未提供参数按相同真值处理 | 79 维护者 · 空选择禁止当全选 |
| G610 | P1 | F79-10 | `tools.json:4995` · 页数上限仅在未指定范围时参与选择 | 79 维护者 · 显式范围同守页数限制 |
| G611 | P1 | F80-01 | `ExternalChatAsyncJobStore.kt:352` · 唤醒只消费特定补写返回的编号，其他提交也会清空待写表 | 80 维护者 · 每次补写均唤醒对应任务 |
| G612 | P1 | F80-02 | `ExternalChatHttpServer.kt:309` · 仅正常返回才 recordResult，服务生命周期短于进程内记录 | 80 维护者 · 取消前后都保留执行终态 |
| G613 | P1 | F80-03 | `ExternalChatHttpServer.kt:80` · 释放仅在协程体内部，竞争失败方直接退出 | 80 维护者 · 未启动也能归还回调租约 |
| G614 | P1 | F80-04 | `StandardChatManagerTool.kt:1637` · 工具未保留迟到受理观察者，session 在取流后才移交 | 80 维护者 · 迟到受理保留观察与移交 |
| G615 | P2 | F80-05 | `ExternalChatHttpServer.kt:428` · 自身超时进入统一取消分支 | 80 维护者 · 区分本地截止与上游撤销 |
| G616 | P2 | F80-06 | `ExternalChatAsyncJobStore.kt:179` · 手动入队未校验候选集合，适配器未消费重排失败 | 80 维护者 · 重排按同一容量验收 |
| G617 | P1 | F81-01 | `CustomModels.kt:830` · 重试清空和替换旧代共用正式路径，单文件 part 无法保护旧集合 | 81 维护者 · 整套校验后再替换旧代 |
| G618 | P1 | F81-02 | `CustomModels.kt:1745` · 返回临时对象、删除输入和发布成功都缺少相同的登记确认 | 81 维护者 · 登记成功再释放导入源 |
| G619 | P1 | F81-03 | `ModelInstaller.kt:348` · 偏移只绑定目标路径与长度，未绑定内容版本。可解析错起点虽被挡，未知起点不拒绝 | 81 维护者 · 断点绑定内容版本 |
| G620 | P1 | F81-04 | `ModelInstaller.kt:535` · 正常 EOF 仅跳出内层循环，未扣重试额度；速度监视只在写入后运行 | 81 维护者 · 空读消耗重试预算 |
| G621 | P1 | F81-05 | `ModelStorage.kt:79` · 生效根先于首项预检，两个同步提交均未消费布尔值；普通失败清恢复标志 | 81 维护者 · 预检和确认后切根 |
| G622 | P2 | F81-06 | `ModelInstaller.kt:142` · 缺少满片待确认分支，预检与实际可续字节采用不同状态 | 81 维护者 · 满片复核并按可续量计空间 |
| G623 | P2 | F81-07 | `LocalImageModelStore.kt:27` · 完成回执依赖全表和所有缓存重读，刷新失败落在导入异常分支 | 81 维护者 · 区分导入确认与刷新失败 |
| G624 | P2 | F81-08 | `LocalImageImportService.kt:35` · 观察回调虽有 revision，通知取消无会话身份，退出只用初始 startId | 81 维护者 · 按会话与启动号停止 |
| G625 | P2 | F81-09 | `AnimaModelRepository.kt:164` · 仓库按清单全有或全无预检，存储层按文件摘要复用。独立 installExtraSteps 不经过这一总量门槛 | 81 维护者 · 按已验文件分项复用 |
| G626 | P2 | F81-10 | `LocalImageModelStore.kt:27` · 正常 finally 与固定 ID 重试保护均在，缺少重启后随机事务的归属核对 | 81 维护者 · 重启按事务身份核暂存归属 |
| G627 | P1 | F82-01 | `ui_adaptation.py:922` · 记录身份在可能失败的快照之后才分配，末端无轮次检查 | 82 维护者（涉及 W070） · 快照前建立记录身份 |
| G628 | P2 | F82-02 | `HarnessViewModel.kt:8928` · 阶段取末次匹配未标范围，单条测试不能验证多轮 | 82 维护者 · 分轮聚合阶段事实 |
| G629 | P2 | F82-03 | `LocalImageFlexibleManifest.kt:61` · 只验证声明之间一致，未核运行档固定约束。当前 Nightmare 不消费该包 | 82 维护者 · 按固定运行档复核包 |
| G630 | P2 | F82-04 | `anima_flexible_pipeline.hpp:105` · 源字节与单缓冲上限均未约束同时存活的工作区 | 82 维护者 · 约束同时驻留峰值 |
| G631 | P1 | F83-01 | `AvatarRepository.kt:632` · 仅按单 ID 判断共享目录可删与否 | 83 维护者 · 按共享目录与租约确认替换 |
| G632 | P1 | F83-02 | `AvatarConfigPersistence.kt:25` · 局部解码失败仍可写回剩余集合 | 83 维护者 · 解码不全时禁止覆盖 |
| G633 | P1 | F83-03 | `GltfSurfaceView.kt:172` · 提交资格未随新选择立即失效 | 83 维护者 · 挂载前重核最新选择 |
| G634 | P1 | F83-04 | `KiyoriAssistantExperienceSettingsPages.kt:112` · 换模时视图和控制器借用期不一致 | 83 维护者（涉及 W069） · 换模重新绑定视图与借用者 |
| G635 | P2 | F83-05 | `FbxGlSurfaceView.kt:453` · 异步发现未核请求，加载错误未交回 | 83 维护者 · 按加载请求转交事件 |
| G636 | P2 | F83-06 | `FloatingFullscreenScreen.kt:317` · 事件与播放实例都按名称辨认 | 83 维护者 · 按消息序号与播放实例结算 |
| G637 | P2 | F83-07 | `Mp4Renderer.kt:57` · 组合存活期宽于可见期，实例收尾相互牵连 | 83 维护者 · 不可见停播且独立收尾 |
| G638 | P1 | F83-08 | `FloatingFullscreenModeViewModel.kt:976` · 诊断源保留正文与解析键 | 83 维护者 · 调试记录不含正文和解析键 |
| G639 | P1 | F84-01 | `MusicWorkspace.kt:277` · 调用方用旧集合尾项推测新目标，分两次写 | 84 维护者 · 创建回执携目标再写 |
| G640 | P2 | F84-02 | `MusicLocalLibrary.kt:22` · 本地 id 在路径与 URI 间分裂 | 84 维护者 · 统一路径与 URI 的歌曲身份 |
| G641 | P2 | F84-03 | `MusicLocalLibraryUi.kt:113` · 上层只按地址复用且不区分读取结果 | 84 维护者 · 区分同址换源与读错 |
| G642 | P2 | F84-04 | `MusicPlaylistDuplicates.kt:22` · 相似文本直接转默认移除集 | 84 维护者 · 相似候选须确认才移除 |
| G643 | P1 | F84-05 | `MusicListBackup.kt:79` · 解码将可选字段缺失与已损坏混同 | 84 维护者 · 区分缺字段与损坏字段 |
| G644 | P1 | F84-06 | `MusicBackupSettings.kt:94` · 写锁只覆盖提交，缺预览目标版本 | 84 维护者 · 按预览目标版本合并 |
| G645 | P1 | F84-07 | `MusicWorkspace.kt:214` · 原子文件只保护一次落盘，调用者提前确认 | 84 维护者 · 落盘成功后再报告 |
| G646 | P1 | F85-01 | `PlayerSession.kt:485` · 持续读瞬时布尔值，缺最后确认落点标识 | 85 维护者（涉及 W042） · 按确认落点重置弹幕时钟 |
| G647 | P1 | F85-02 | `PlayerSession.kt:1771` · 在线任务序号未涵盖其他字幕操作 | 85 维护者（涉及 W042） · 轨道操作共享一条代际 |
| G648 | P2 | F85-03 | `PlayerSession.kt:149` · 意图、已确认值与新加载初值混用 | 85 维护者（涉及 W042） · 区分加载初值与用户确认 |
| G649 | P1 | F85-04 | `PlayerDanmakuShieldSync.kt:8` · 读端限制键数，写端只限显示文本 | 85 维护者 · 写入也限制偏好键数 |
| G650 | P2 | F85-05 | `PlayerCompanions.kt:82` · 查询结果写回了非查询字段 | 85 维护者 · 查询只更新查询字段 |
| G651 | P1 | F86-01 | `BiliLibraryModels.kt:109` · UGC 展平后只比 page，丢失投稿边界 | 86 维护者 · 合集以投稿和页号共定位 |
| G652 | P1 | F86-02 | `BiliDetailContent.kt:55` · 位置当身份，详情访问与数据更新共享一个重置条件 | 86 维护者 · 分集以稳定键保留选择 |
| G653 | P1 | F86-03 | `BiliLibraryScreen.kt:53` · 列表换代没有一并撤销导航快照 | 86 维护者 · 换代撤销旧导航快照 |
| G654 | P2 | F86-04 | `BiliLibraryModels.kt:101` · 把过滤结果视作终页，续页完全依赖滚动 | 86 维护者 · 过滤空页继续按协议翻页 |
| G655 | P2 | F86-05 | `BiliLibraryApi.kt:7` · 成功刷新与后续页共享缺值合并策略，关区只用提示字符串表达 | 86 维护者 · 刷新与追加分别判空和关闭 |
| G656 | P2 | F86-06 | `BiliCinemaScreen.kt:86` · 条件任务只跟随 active、version，账号键仅控制结果列表 | 86 维护者 · 条件加载绑定账户 |
| G657 | P2 | F86-07 | `BiliLibraryApi.kt:53` · 请求、前进比较和记录键使用的服务标识不一致 | 86 维护者 · 服务标识贯穿推进和记录 |
| G658 | P2 | F86-08 | `BiliHubScreen.kt:121` · 列表所有者的生命期短于五栏模块；Pager 额外布局一页不保证保活全部访问页 | 86 维护者 · 跨栏以模块持有列表位置 |
| G659 | P1 | F87-01 | `ChatViewModel.kt:4131` · 将暂停当作结束生产 | 87 维护者（涉及 W052） · 暂停保留待生产句 |
| G660 | P1 | F87-02 | `QueuedTtsPlayback.kt:176` · 仅 false 分支停播，异常经 await 跳出，队列继续 | 87 维护者（涉及 W050/W052） · 异常也终止本批余句 |
| G661 | P1 | F87-03 | `DocumentNarrationPlayer.kt:79` · 本地导航代无法仲裁共享输出 | 87 维护者（涉及 W052） · 输出租约防止旧方停新音 |
| G662 | P2 | F87-04 | `QueuedTtsPlayback.kt:95` · 单句一次完成未隔离跨代扣减 | 87 维护者（涉及 W050） · 只扣本代未结句数 |
| G663 | P2 | F87-05 | `TtsSegmenter.kt:37` · 长度仅决定可以切出，返回整个缓冲 | 87 维护者 · 按上限实际切分长句 |
| G664 | P2 | F87-06 | `HttpVoiceProvider.kt:267` · 16 KiB 限单次缓冲，绕开非流式累计限制 | 87 维护者 · 流式累计核总量 |
| G665 | P1 | F87-07 | `OpenAIRealtimeVoiceProvider.kt:172` · 两层 done 竞争同一个成功句柄 | 87 维护者 · 整次响应确认后才成功 |
| G666 | P2 | F87-08 | `TtsDocumentInput.kt:53` · 使用 nextToken，仅消费 TEXT | 87 维护者 · 读取合法转义与字符数据 |
| G667 | P1 | F87-09 | `KiyoriTtsRelayPreferences.kt:19` · 未指定与未命中共用 current | 87 维护者 · 显式目标失效拒发 |
| G668 | P1 | F87-10 | `KiyoriHttpTtsRelayServer.kt:42` · 客户端不属于监听 Job，缺同代检查与在途上限 | 87 维护者 · 限制在途并按代撤客户端 |
| G669 | P1 | F87-11 | `KiyoriHttpTtsRelayServer.kt:249` · 目标格式压成一个布尔值，弱签名和未知扩展名当作 MPEG | 87 维护者 · 按目标容器核真实格式 |
| G670 | P1 | F87-12 | `KiyoriTtsRelayEngine.kt:277` · 探测、已投递与失败未分开，未验完整度和 start 返回值 | 87 维护者 · 完整探测并确认播放受理 |
| G671 | P1 | F88-01 | `FloatingFullscreenScreen.kt:451` · 选择绑定过晚且未传至受理入口。62-C、83-C、88-B → V88-01/02 | 88 维护者 · 从录音到受理绑定同一目标 |
| G672 | P1 | F88-02 | `FloatingFullscreenModeViewModel.kt:818` · 调用返回代替受理结果。62-C、88-B → V88-02/03 | 88 维护者 · 按受理状态结算文本 |
| G673 | P1 | F88-03 | `FloatingFullscreenModeViewModel.kt:211` · 挂起续体无用户意图修订，取消无目标轮次。62-C、88-B → V88-04/08 | 88 维护者 · 等待后复核用户意图 |
| G674 | P1 | F88-04 | `FloatingFullscreenModeViewModel.kt:128` · 服务快照绕过全屏帧准入。88-A、62-C → V88-05/08 | 88 维护者 · 尾音窗统一拒绝失格终帧 |
| G675 | P2 | F88-05 | `SpeechInteractionManager.kt:63` · 窗口身份不能区别同实例两次录音。88-A、62-C → V88-06 | 88 维护者 · 按录音轮次接受结果 |
| G676 | P2 | F88-06 | `FloatingWindowManager.kt:681` · 以组合释放代替模式失效。83-C、62-C、88-C → V88-07/08 | 88 维护者 · 模式失效立即撤销提交权 |
| G677 | P1 | F89-01 | `KiyoriNetworkProxyManager.kt:460` · 先创建等待对象，读配置却在结果处理外 | 89 维护者 · 配置读错也唤醒等待者 |
| G678 | P1 | F89-02 | `KiyoriNetworkProxyManager.kt:557` · 会话退出依赖存储成功 | 89 维护者 · 退出独立于配置写入 |
| G679 | P1 | F89-03 | `KiyoriNetworkProxyManager.kt:959` · 资源释放缺阶段终态 | 89 维护者 · 取消也发布释放结果 |
| G680 | P1 | F89-04 | `KiyoriNetworkProxyManager.kt:921` · 旧引用的 finally 晚于交接 | 89 维护者 · 旧资源仅按本代归还 |
| G681 | P1 | F89-05 | `KiyoriNetworkProxyManager.kt:1986` · 重置另走顺序调用 | 89 维护者 · 重置逐阶段确认清理 |
| G682 | P2 | F89-06 | `KiyoriNetworkProxyManager.kt:564` · 代际校验仅约束释放 | 89 维护者 · 拒绝旧故障消耗新额度 |
| G683 | P1 | F89-07 | `KiyoriMihomoRuntime.kt:721` · 停止请求和退出回执混合 | 89 维护者（涉及 W011） · 确认核心退出后才宣告停止 |
| G684 | P1 | F90-01 | `DocumentWorkspace.kt:2156` · 保存基线被当作源字节。持久授权且同格式的 content URI 可直接返回，问题明确限定走私有快照的 TXT，含编码重建风险 | 90 维护者（涉及 W053） · 分开另存基线和原件 |
| G685 | P1 | F90-02 | `DocumentWorkspace.kt:283` · 序号只裁决哪次完成，没有回读。参照文本 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextDraft.kt:25-51` 的提交后核验。只查主文件，未走与文本同等的 AtomicFile 恢复语义。外显异常已有失败保护 | 90 维护者（涉及 W053） · 回读批注与可恢复副本 |
| G686 | P1 | F90-03 | `DocumentPdfReader.kt:187` · firstVisibleItemIndex 属布局坐标。图层缩放不重排列表，`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:919-936` 提字也消费旧页，复验同页无法发现页号推导错误 | 90 维护者（涉及 W053） · 按变换后可见页定位 |
| G687 | P1 | F90-04 | `DocumentPdfReader.kt:88` · PDF 枚举全部页，未沿用笔画索引上限。64 MiB 输入限额不约束页数（`apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:638-647`），200 页仅限制 PDF 导出。Office 有独立上限（`apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeNativeBackend.kt:39-51`） | 90 维护者 · 统一页数与笔画可存范围 |
| G688 | P2 | F90-05 | `DocumentInk.kt:54` · 只测离散橡皮点对笔画线段，归一平面欧距忽略纵横比。单点分支还缺少画笔半径，正常同页密集采样已有保护 | 90 维护者（涉及 W053） · 纸面尺度核连续擦除轨迹 |
| G689 | P1 | F90-06 | `DocumentPrintAdapter.kt:154` · 区间过滤与回执分开推导。Office 非空列表能逐页回报。PDF 90–105 行始终输出整份并回报全部，不能据此断言系统最终多打 | 90 维护者（涉及 W053） · 回报实际交付页集合 |
| G690 | P2 | F90-07 | `DocumentPrintAdapter.kt:51` · 存储分片被当作段落。小 TXT 在 `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt:661-668` 无分隔拼接，大文件返回只读索引。异步搬移不能消除插入字符 | 90 维护者（涉及 W053） · 存储分片不注入换行 |
| G691 | P1 | F90-08 | `DocumentWorkspace.kt:1530` · 直接以最终扩展名创建候选，正常 finally 会清理，进程中止无法保证。重新出具票据只核路径、长度并按现值算摘要，跳过生成后的格式核验 | 90 维护者（涉及 W053） · 半成品隔离至导出确认 |
| G692 | P2 | F90-09 | `DocumentWorkspace.kt:1653` · opened 只能区分是否进入写入窗口，清理异常与真正无法核对共用出口。文本交付已有独立残留提示 | 90 维护者（涉及 W053） · 分列目标确认与私有清理 |
| G693 | P2 | F90-10 | `DocumentOfficeReader.kt:588` · 无效坐标只跳过采样，未结束当前连续路径。纸框 clipRect 无法移除两端都在纸内的连线 | 90 维护者 · 离纸即结束连续笔迹 |
| G694 | P1 | F91-01 | `StandardFileSystemTools.kt:829` · 仅写端严格。编辑首读和复核都按原字节严格校验，合法 U+FFFD 和 BOM 不能误拒 | 91 维护者（涉及 W012） · 编辑前严格解码原件 |
| G695 | P1 | F91-02 | `StandardFileSystemTools.kt:115` · 每个子操作重新解析 fs。整次操作只取一个 provider，失效即终止 | 91 维护者（涉及 W012） · 整次操作绑定同一提供者 |
| G696 | P1 | F91-03 | `StandardFileSystemTools.kt:3317` · create_only、expected_content 仅普通暂存消费。绑定真实目标、复核原文、限定仅新建，有条件请求无法实现时明确拒绝 | 91 维护者（涉及 W012） · 所有分支核原件条件 |
| G697 | P1 | F91-04 | `SandboxFileSystemTools.kt:334` · getOrNull 混淆查询失败与缺失，只读 content，再走普通 w。创建前校验入参和查询，禁止把截断流用于仅新建 | 91 维护者（涉及 W045） · 区分查询失败与新建 |
| G698 | P1 | F91-05 | `FileBindingService.kt:165` · 拆行后丢失分隔符再统一拼接。保留原始区间和分隔符，仅重建命中范围 | 91 维护者 · 只重建命中区间保留分隔符 |
| G699 | P1 | F91-06 | `LocalStagedTextWrite.kt:37` · 暂存后只比 fileKey、size 和 mtime。提交前再比完整原字节。已知最后复核至提交间的竞态不计入此项 | 91 维护者 · 写前复比旧字节 |
| G700 | P2 | F91-07 | `SandboxFileSystemTools.kt:249` · 直接传 1 基起点且用 lines() 全切。统一按窗口计算行号、默认范围及截断，兼容类不改 | 91 维护者 · 统一公开行号与窗口坐标 |
| G701 | P2 | F91-08 | `FileTextWindow.kt:98` · 只检查多行及预算，未辨别无法解释的短缺。保留已约定真空行还原，其他矛盾报错 | 91 维护者 · 拒绝无法解释的短读 |
| G702 | P2 | F91-09 | `FileToolResponsePolicy.kt:13` · 把调用返回当最终观测。按提交阶段区分失败和未确认，获准时回读同目标，摘要仍标拟写内容 | 91 维护者（涉及 W012） · 按写入阶段和回读证据结算 |
| G703 | P1 | F92-01 | `lib.rs:273` · 换行规则分歧 | 92 维护者 · 搜索和回读共用分行规则 |
| G704 | P1 | F92-02 | `lib.rs:333` · 预算未为首命中留位 | 92 维护者 · 预留首个命中展示预算 |
| G705 | P1 | F92-03 | `CodeContextSearch.kt:99` · 未核窗口与原命中集合 | 92 维护者 · 扩读不丢原命中集合 |
| G706 | P2 | F92-04 | `CodeContextSearch.kt:40` · 位置相同即先到者胜 | 92 维护者 · 同位置按有效扩读更新 |
| G707 | P1 | F92-05 | `CodeContextSearch.kt:127` · 合并顺序替代选择顺序，元数据局部更新 | 92 维护者 · 保留选择顺序并重算元数据 |
| G708 | P2 | F92-06 | `CodeContextSearch.kt:127` · 缺省与无效混同，宽松整数转换 | 92 维护者 · 显式选择先严格校验 |
| G709 | P2 | F92-07 | `CodeContextSearch.kt:66` · UTF-16 切片不保代理对 | 92 维护者（涉及 W064） · 在合法字符边界切片 |
| G710 | P2 | F92-08 | `SystemToolPrompts.kt:243` · 文件上限、命中行与文本组混用 | 92 维护者 · 分列文件、命中行与组上限 |
| G711 | P2 | F93-01 | `KiyoriOnboardingScreen.kt:195` · 首次清洗未比较落盘原值 | 93 维护者 · 勾选清洗后对照持久原值 |
| G712 | P2 | F93-02 | `KiyoriOnboardingScreen.kt:267` · 两处均承担提交 | 93 维护者 · 完成事件单点写入 |
| G713 | P1 | F93-03 | `KiyoriPermissionsSettingsPage.kt:145` · 两个不同键的协程独立发布 | 93 维护者 · 读取和返回使用同一代际 |
| G714 | P2 | F93-04 | `AgentGeneralSettingsScreens.kt:193` · 按 Context 缓存且读错按开启处理 | 93 维护者 · 重入重核授权和开关 |
| G715 | P2 | F93-05 | `KiyoriSettingsSearchPage.kt:95` · 失败只赋错误文字，未撤销就绪状态 | 93 维护者 · 失败撤下就绪并可重试 |
| G716 | P2 | F93-06 | `KiyoriAppShell.kt:268` · 搜索状态保存键比一次搜索活得久 | 93 维护者（涉及 W052） · 搜索状态只随本次入口恢复 |
| G717 | P1 | F94-01 | `ChatHistoryManager.kt:4306` · 读取异常在控制器前变成正常值 | 94 维护者（涉及 W030） · 窗口与两侧旗标同次确认 |
| G718 | P2 | F94-02 | `ChatDisplayWindowPaging.kt:81` · 将临时批尾当历史尽头 | 94 维护者 · 按真实末端决定停止 |
| G719 | P1 | F94-03 | `MessageEntity.kt:19` · 时间范围游标和单值点击目标不能表达多行 | 94 维护者 · 同时间组整取并按行定位 |
| G720 | P2 | F94-04 | `ChatArea.kt:733` · 只冻结跟随，未重建行内相对位移 | 94 维护者 · 翻页保留共同锚点位移 |
| G721 | P1 | F94-05 | `ChatArea.kt:413` · 重试无结束回执，待跳转状态缺少操作身份 | 94 维护者 · 定位等待按操作显式结束 |
| G722 | P1 | F94-06 | `FloatingChatWindowScreen.kt:756` · 长寿命闭包持有初始布尔值，自动效果没有错误门禁 | 94 维护者 · 跟随读取最新意愿与失败态 |
| G723 | P2 | F94-07 | `FloatingChatWindowScreen.kt:733` · 动态渲染序号入键，视口寿命宽于选择 | 94 维护者（涉及 W052） · 行键与视口按稳定选择维护 |
| G724 | P2 | F94-08 | `README.md:5` · 迁移时事实缺少现行入口核对 | 94 维护者 · 按真实调用图校订入口 |
| G725 | P2 | F94-09 | `ChatScrollNavigator.kt:378` · 状态重建、effect 重启及普通表清理使用三种判据 | 94 维护者 · 中段变更同步重算导航 |
| G726 | P1 | F95-01 | `ChatMessageDisplayConfig.kt:86` · 把未读当作缺少偏好。收到 false 后的撤下不能证明从未创建 | 95 维护者 · 已确认偏好才准入回放 |
| G727 | P1 | F95-02 | `NativeVisualAnswerPlugin.kt:86` · 缓存先发布，锁外等待取消无清理，锁内取消直接抛出，成功只返回 Unit，普通失败回读前判代也不能防回读期间换代 | 95 维护者 · 缓存发布绑定实际偏好提交 |
| G728 | P1 | F95-03 | `VisualAnswerTextExtractor.kt:45` · 分段已记录 isClosed，消费只看语言和 Ready，两个清理入口各自折叠失败 | 95 维护者 · 闭合状态贯穿清理与渲染 |
| G729 | P2 | F95-04 | `VisualAnswerTextExtractor.kt:48` · 字面保护允许两种围栏，却在 CodeFence 丢弃开符种类。完整信息串比较只能保护附带说明的例子 | 95 维护者 · 核围栏种类和完整信息串 |
| G730 | P1 | F95-05 | `VisualAnswerSpec.kt:339` · 先压缩标签，非严格递增时又丢弃整组数值。全表导出只解决行数 | 95 维护者 · 保持数字坐标和可辨精度 |
| G731 | P2 | F95-06 | `VisualAnswerSpec.kt:423` · 内部计算默认范围直接印成量程。行列非空不能保证有观测值 | 95 维护者 · 空观测不报量程 |
| G732 | P2 | F95-07 | `VisualAnswerSpec.kt:645` · 只保留列名和行值，推荐标志仅用于颜色和无描述星标，结论可为空 | 95 维护者 · 非视觉输出也保留推荐项 |
| G733 | P2 | F95-08 | `NativeVisualChartsAndLabs.kt:1283` · 复位用容差，参数快照用精确相等。解析允许小数，运算无提前舍入 | 95 维护者 · 按有效参数一致判复位 |
| G734 | P2 | F95-09 | `VisualAnswerSession.kt:9` · 键无卡片类别，body 只在首次构造使用。`apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualTimelineModel.kt:12-14` 要求时长数与任务数相等，当前副本可能触发前置条件失败 | 95 维护者 · 卡片种类和正文均入身份 |
| G735 | P2 | F95-10 | `NativeVisualAnswerPlugin.kt:233` · 片段没有和声明校验共用引用完整性断言。解析器拒绝悬空边是有效保护 | 95 维护者 · 结构片段也核图引用闭合 |

[返回逐篇入口](#逐篇入口)

## 3. 制度性与根因诊断

### 四组保留理由

| 主组及 46 原行 | 同一失败为何应同修 | 不得消失的分支与反证 |
| --- | --- | --- |
| 保留 G019，154 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:811` 在 319 行恢复决议前读取语言，`apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt:362-371` 镜像未中可阻塞与回写。两端指向同一次镜像发布，W022 提供准入，W023 接管读写 | 命中已有短路。未命中分冷主进程、无窗口服务、普通子进程，既验等待也验旧代不回写。保留 03 启动矩阵和 V05-08，P2 仍为 P2 |
| 保留 G020，155 | `apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:16-21` 两条带初值的订阅同时造成首帧漂移与故障依赖，同一次救援投影替换由 W023 处理 | 崩溃与数据恢复两个窗口均验冷启、热切、故障和系统栏，普通浮窗继续订阅。V03-08、V04-07 分判，G019 成功也不能证明订阅已撤 |
| 保留 G121，277 | `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt:418-462` 开通成功至适配器接管缺唯一交付。W048 用同一次移交仲裁覆盖两个入口 | `apps/android/src/main/java/com/kiyori/platform/engines/RuntimeConnector.kt:209-248` 的另一引擎也验绑定、同步开通、迟到、取消和失联，Antigravity 再验返回调度与包装抛错。V16-02、V43-09 各自留证。身份另归 G340 |
| 保留 G315，499 | `docs/doc-src/contracts/android_rust_runtime_boundary.md:49-50` 的 usage 归属与 `crates/kiyori_core/src/assistant/usage.rs:88-95,550` 已有投影相悖，同一段文字、同一字段断言归 PR40-B | 未知字段已有剔除反证。另分验 `crates/kiyori_core/src/assistant/responses.rs:140-144` 流限制与 `crates/kiyori_runtime_jni/src/lib.rs:26-38` 输入限制，V40-03 与 V45-09 的余项均留。65 的计量来源和覆盖错误独立 |

### 十三对物理交点

每一行均裁定分组。首列括号内为报告原 F 所在行，文件短名按两篇位置列共同路径解析。第三列分别给出可以独立失败的观察与共享施工边界。

| 两个独立主组 | 共同位置 | 因果裁决与交接 |
| --- | --- | --- |
| F12-02（101）/G090 与 F67-07（78）/G517 | `ChatHistoryManager.kt:3174` | G090/W039 的成员详情另有审计失败，67-D 的重建在调用前先过滤勾选项。即使 W030/61A 的严格读总成功，缓存外的 B 仍可能从总数丢失；保留分母也不能恢复成员侧重试 |
| F17-03（198）/G127 与 F60-01（71）/G451 | `ReadAloud.kt:91,143` | W049 移走绑定和 DAO 等待只能改善主线程。关多角色且正则指定非系统音色时仍会选错后端，另验无提示默认，60-A 交路由规则 |
| F53-08（94）/G390 与 F55-07（109）/G408 | `BookHelp.kt:883-901` | 本地 EPUB 解析异常变正文后可回存。独立造空正文或仅有在线图，网络书下载仍可能跳章。53-A 收保存边界，55 核离线实体与显式保留，不凭缓存存在推成功 |
| F63-06（90）/G482 与 F80-04（87）/G614 | `MessageCoordinationDelegate.kt:1490-1505` | 同卡内容变化可让一次正常受理读到异版角色。冻结卡片后外部超时仍可迟到受理。63-C 管准入输入，80 管等待者与流移交，超时不重发 |
| F66-07（81）/G509 与 F69-02（92）/G531 | `ToolExecutionManager.kt:1487-1499` | 目标投影正确时仍可在交账后审计抛错。只改模型端内容不能复原执行阶段，69-A 保留交账前后两种失败，66 仅交投影 |
| F66-07（81）/G509 与 F69-03（93）/G532 | `ToolExecutionManager.kt:1046-1052` | 复用的结果也可触发发布而没有新执行。按真实进入计数不改变代理名下错误正文，69-A 与原护栏核进入次数 |
| F66-07（81）/G509 与 F69-04（94）/G533 | `ToolExecutionManager.kt:1494-1511` | 拒绝早退可缺结果审计，复用业务失败仍须传递失败类型。补审计不能替代按目标选搜索投影，69-A 分验首次与复用 |
| F72-06（77）/G556 与 F74-04（71）/G570 | `AIToolHandler.kt:349-374` | 普通脚本重扫发布后未重做已登记集合差，MCP 在加载中禁用后仍可逐项注册。即使前者每次撤旧，后者仍能复活旧名。两种来源分别验代际，PackageManager 只交 W039 |
| F17-01（196）/G125 与 F90-06（68）/G689 | `DocumentPrintAdapter.kt:213,309` | 打印全程放在后台仍可把单页回报为全部。W053 分验主线程和取消、TXT 子集、Office 空交集及有交集回执 |
| F17-01（196）/G125 与 F90-07（69）/G690 | `DocumentPrintAdapter.kt:53,257` | 长行按存储分块拼接会人为插入空行，主线程耗时与排版文本可独立失败。W053 分验有无编辑缓冲和跨片长行 |
| F60-05（75）/G455 与 F87-09（83）/G667 | `KiyoriTtsRelayEngine.kt:184-198` | 离线命中可完全绕过中转，显示名未变而有效参数已变。强制未命中后显式配置失效又可能落向当前项。W055 核缓存，87-G 核显式目标 |
| F60-05（75）/G455 与 F87-11（85）/G669 | `KiyoriTtsRelayEngine.kt:192-198` | 即使每次全新合成，偏好布尔值也不足以证明 WAV 或 MPEG 容器。87-G 核实际容器，W055 核同名配置和只改播放倍速的反例 |
| F40-04（141）/G313 与 F92-02（77）/G704 | `crates/kiyori_search/src/lib.rs:354` | 353 行正容量且满队时才弹出队首。即使 expect 永不失败，长前文仍可先耗尽展示预算。PR40-C 同写，分别断言队列不变量与首命中可见，固定排除构造保留原验收 |
### 异名链与反证

- **四路历史消费。** [12](12_error_empty_loading_and_permission_ux.md) 第 136 行拟议严格全读仍保留旧兼容入口。[61](61_chat_archive_lifecycle.md) 第 95 行承接 W030，[67](67_memory_rebuild_autosave.md) 第 104、112 行还要按持久身份逐个规划。F70-02（79 行）另走 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4220-4225`，低估历史后影响续发，交 63-C。F94-01（83 行）消费 4322–4325、4364–4367、4436–4439 等不同范围及两侧存在性查询。4373–4385 与 4404–4420 已有严格读，不能据此宣布全窗成功。按 94 第 112–113 行，W030 统一数据端，63-C 接窗口控制，失败保留原窗与旗标。合法空、异常、取消、迟到、勾选缺项必须分别验。
- **附录交点补差。** 摘录增量三对中，17/60 与 17/90 已列。另有 F21-08（146 行）和 F94-03（85 行）同取 `MessageEntity.kt:19`，21 核执行计划和索引前缀，94 核同毫秒跨页和单行选择。即使索引命中，独用时间的开区间仍能漏同刻行。F61-03 的导入分配也不能改掉旧库存量，三方保留。反之，G121 的交付空档横跨开通和包装，附录物理无交点仍同组。
- **回调与身份。** G099 的系统暂停缺结算映射，F87-01 是手动暂停停止供给，F87-02 是异常时后句仍播，F87-04 是上一代扣减。W050 与 W052 分文件处理，每次只注入一种中断。G322 归还原生实例后，F83-04 仍可在同型换模时丢失控制器借用；W069 与 83-C 分验。F83-06 的同名动作序号与 F88-06 的离场提交资格可分别在模式不变和完全不播动作时重现，62-C 统一浮窗 VM。
- **同一操作的不同提交点。** G224 先防切工作区后误用旧目标，F76-05 在目标正确时仍需回读字节，F76-06 另验已损坏的归档对象，F91-06 核同长同时间的竞争写。G132 管预热与主线程，F89-01 即使预热无阻塞，配置读错仍可让等待者悬置。G217 的事件去重、G315 的字段文档与 F65-01/02 的计量覆盖同样不能互为证据。
- **原阻断不变。** F44-01（91 行）归 G345/W001。`.github/workflows/pr-check.yml:36,63,127`、`.github/workflows/android-build.yml:112,123,136` 与 `ci/script/check_formal_readiness.py:266-275,302-319` 的强制消费先于固定终端输入就绪。父仓 gitlink 存在不能代替子模块实体。保留可信来源、固定对象和缺件阻断，只调整准备次序。远端结果待验。

### 与既有写集相交的文件

新位置列有 112 个不同 F 接触 47 条旧锁，涉及 30 张 W。下表按物理文件列出 [50](50_synthesis_execution_work_orders.md) 锁表行。仅触及证据时无需修改，确需改同一文件时沿用原持有人，测试与生成来源另核。下表仅为交接索引，不改变 G 表主归属。

| 原持有人 | 50 行 | 唯一文件 | 关联增量 |
| --- | --- | --- | --- |
| W002 | 584 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt` | F74-01、F74-02、F74-03、F74-07 |
| W011 | 646 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt` | F89-07 |
| W012 | 655 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt` | F77-02、F77-04 |
| W012 | 656 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt` | F62-02、F91-01、F91-02、F91-03、F91-09 |
| W020 | 775 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | F62-03 |
| W023 | 807 | `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt` | F67-08 |
| W025 | 833 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt` | F56-02、F56-05 |
| W026 | 841 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt` | F67-08 |
| W026 | 842 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt` | F67-10 |
| W026 | 843 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt` | F67-02、F67-05、F68-01、F68-02、F68-03、F68-04、F68-05、F68-06、F68-07 |
| W026 | 845 | `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt` | F67-11 |
| W026 | 846 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt` | F68-05、F68-07、F68-08 |
| W026 | 848 | `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt` | F67-08 |
| W029 | 871 | `apps/android/src/main/java/com/kiyori/platform/services/core/ExternalEngineTurnRunner.kt` | F70-08 |
| W030 | 886 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt` | F61-01、F69-02 |
| W030 | 887 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` | F61-01、F61-02、F61-03、F61-04、F61-06、F61-07、F61-08、F67-07、F70-01、F70-02、F94-01 |
| W031 | 894 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt` | F62-06、F63-04 |
| W036 | 914 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt` | F71-06、F71-07 |
| W036 | 915 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt` | F71-06 |
| W036 | 916 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt` | F71-03、F71-04、F71-05、F71-08 |
| W039 | 942 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` | F72-01、F72-02、F72-03、F72-04、F72-05、F72-06、F72-07、F72-08、F74-04、F75-03 |
| W042 | 980 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` | F85-01、F85-02、F85-03 |
| W045 | 998 | `libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/SandboxFilesystemContract.kt` | F91-04 |
| W049 | 1019 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt` | F60-01 |
| W050 | 1023 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt` | F87-02、F87-04 |
| W052 | 1035 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | F93-06 |
| W052 | 1036 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | F94-07 |
| W052 | 1037 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | F61-04、F61-05、F62-01、F62-05、F63-04、F87-01、F87-02、F87-03 |
| W053 | 1040 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt` | F90-03 |
| W053 | 1041 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt` | F90-06、F90-07 |
| W053 | 1042 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt` | F90-01、F90-02、F90-05、F90-08、F90-09 |
| W055 | 1053 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/VoiceEffectScreen.kt` | F60-11 |
| W055 | 1066 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt` | F55-02、F55-03、F55-10 |
| W055 | 1067 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt` | F60-01、F60-04、F60-05、F60-06、F60-07、F60-08、F60-09、F60-10 |
| W057 | 1074 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt` | F63-08 |
| W057 | 1075 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt` | F63-02、F63-05 |
| W059 | 1092 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt` | F73-03、F73-04 |
| W060 | 1098 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt` | F76-01 |
| W064 | 1117 | `crates/kiyori_search_jni/src/lib.rs` | F92-07 |
| W069 | 1141 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt` | F83-04 |
| W070 | 1144 | `tools/nightmare_mobile/ui_adaptation.py` | F82-01 |
| W072 | 1171 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt` | F51-01、F51-02、F51-04、F51-06、F51-07、F56-01 |
| W074 | 1198 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt` | F59-04 |
| W084 | 1273 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | F76-03、F76-04、F76-09 |
| W085 | 1286 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt` | F62-06 |
| W085 | 1287 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt` | F62-06 |
| W088 | 1347 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt` | F70-07 |

### 旧图逐项复算

| 批 | 归档编号 | 正式及工作入口 | 旧 P0/P1/P2 |
| --- | --- | --- | --- |
| A | 20261226-blueprint-a-subprocesses-fusion | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.json) · [原稿](../../20261226-blueprint-a-subprocesses/blueprint.md) | 0/10/3 |
| B | 20261226-blueprint-b-arch-deadcode-log | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.json) · [原稿](../../20261226-blueprint-b-arch-deadcode/blueprint.md) | 2/2/1 |
| C | 20261226-blueprint-c-docs-standard | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.json) · [原稿](../../20261226-blueprint-c-docs/blueprint.md) | 0/2/0 |
| D | 20261226-blueprint-d-dsh-ui-gaps | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.json) · [原稿](../../20261226-blueprint-d-ui-gaps/blueprint.md) | 0/2/2 |
| E | 20261226-blueprint-e-perf-apk-security | [正文](../../../10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md) · [JSON](../../../10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.json) · [原稿](../../20261226-blueprint-e-perf-apk/blueprint.md) | 0/2/1 |

每行以批次前缀加原 ID 还原正式 UID。五份归档及工作 JSON 按 ID、优先级核对，`_tracking/issues.csv` 中 27 项均待复核。历史 P0/P1/P2 为 2/18/7，按旧观察 `68fc7760d3534b1aef3dce568ac951cba609ddd8` 的记录比对当前产品工作树。该提交本地无法解析，缺历史文件摘要时保留未定。下列三数按同一 UID 内各路径的非空 `fileSha256` 集合计算，未使用片段摘要代替文件摘要。缺路径另报，本次为零。

| 原身份 | 级别 | 同/异/未定 | 旧结论或方案 | 当前裁决与增量边界 |
| --- | --- | --- | --- | --- |
| A/RA1 | P1 | 0/0/10 | 阅读配置首读和组件准入分开交付 | W055 核构造期准入，55 队列受理和 60 后端选择各自独立 |
| A/RA2 | P1 | 7/1/1 | 恢复玻璃高段并按正文弹层需求采样 | W073 验阅读正文与弹层采样，52 的页窗状态不提供绘制成本证据 |
| A/RA3 | P2 | 6/0/1 | 阅读大字、字段和独立触控 | W074 收四个重合控件，51 的命中定位与大字热区分验 |
| A/NA1 | P1 | 0/0/5 | 将退出诊断交给准备任务，VM 只认领一次 | W070 核退出诊断认领，81 导入登记与 82 轮次摘要另验 |
| A/NA2 | P1 | 5/0/7 | 模块语言覆盖准备、抽屉、设备和日志 | W070 核准备页至日志的语言。适配文件与 82 共用，轮次身份单验 |
| A/NA3 | P2 | 3/0/0 | 设置目录用稳定键和共享行 | 按稳定键核设置行，83 的虚拟形象挂载不覆盖生成设置 |
| A/WA1 | P1 | 0/0/8 | 按真实入口仲裁工坊语言 | W075 复验真实入口语言，93 只管宿主引导与设置入口 |
| A/WA2 | P1 | 0/0/2 | 从数据库首发投影项目页 | W075 核项目数据库首发，75 的市场安装标记不能证明首屏载入 |
| A/WA3 | P2 | 0/0/8 | 分离日志初始化和 Node 会话停止 | 旧日志初始化留原案，停止交 G120，重连 G040，74 终端桥不接 Node |
| A/WA4 | P1 | 8/0/0 | 首页浮层同源并统一项目动作 | W075 收首页项目动作，D4 只验。勿将 77 的浏览器脚本归入工坊 |
| A/WA5 | P1 | 20/0/0 | 构建、签名、预览和弹层使用宿主插槽 | W075 收构建、签名和弹层交叉项，G282 语言另验，75 不改工坊 |
| A/XA1 | P1 | 0/0/10 | 按宿主只读根和完整指纹解析外观 | W073 按来源根和指纹核外观，G029 只排顺序，93 偏好时序另核 |
| A/XA2 | P1 | 17/1/0 | 统一实时玻璃门控与传统弹层 | W073 核采样与传统窗口，88 的退场资格与实时玻璃无互证 |
| B/P0-LOG | P0 | 5/0/0 | 网页与模型服务的 17 个输出位置仍可携带自由文本 | W002 只核原记录的输出源，另验 71 工作流和 83 形象日志，禁收原文 |
| B/P0-JS | P0 | 2/0/0 | 脚本和桥接保留独立的数据打印路径 | W002 只用合成标记核可达性，73 的预算和消息键不构成输出证明 |
| B/B-ARCH | P1 | 5/0/0 | 四组 478 条直接依赖可以按消费职责隔离 | 旧导入边按当前消费者重算，G302、303 不替代 64 租约切换 |
| B/B-LOCK | P1 | 4/0/0 | 44 条旧计数已失效，另有 29 条可隔离的装配与呈现引用 | 44 与 29 两集分别对照，G304、307、308 的锁变更不自动闭合旧案 |
| B/B-DEAD | P2 | 5/0/0 | 178 项分为 49 项可删与 129 项必留 | 49 候选重核、129 保留，81 暂存和旧数据禁止按后缀清理 |
| C/C-DRIFT | P1 | 3/0/0 | 模块清单与示例脚本相对现行仓库存在事实漂移 | 示例与模块清单留文档主责，94 的直接调用入口变更单验 |
| C/C-INDEX | P1 | 4/1/0 | 目录索引缺漏、同专项重复编号与完成态状态冲突 | 按正式源再生目录，旧同号和完成状态独验，不能据 94 的单处订正销账 |
| D/D1-CORE | P1 | 1/1/0 | Wave D1 · 设计系统与主壳底座 P1 补齐 | W076 先复测滑杆残差，93 引导开关写入次数单验 |
| D/D2-OVERLAY | P1 | 4/0/0 | Wave D2 · 独立播放器、悬浮窗与外部入口主题统一 | 播放器外观与 G030 协同，85 字幕切换与 88 录音不由主题验收 |
| D/D3-MAIN-FLOWS | P2 | 2/0/0 | Wave D3 · AI 对话、浏览器、文件与深层设置窄屏及组件对齐 | 输入组件对齐另核，62 附件身份和 94 阅读位置有独立反例 |
| D/D4-SUBMODULES | P2 | 3/0/0 | Wave D4 · 工具箱、影音与子模块剩余纯 UI 遗漏收口 | 阅读四项、工坊五项交 A，D 只补验并保留其余项，另一项只核前置 |
| E/E1-PERF | P1 | 0/0/3 | AI 前台服务同步等待、LiquidGlass 多点省电监听与高频组合热点 | 前台同步和监听成本须同候选量，88 语音接管与 89 停核不计入旧收益 |
| E/E2-APK-R8 | P1 | 1/0/3 | APK 空洞、aapt2 16 KiB 同余与 proguard-rules.pro 过宽图标通配 Keep | 历史空隙按零可结转，图标规则另核。81 离线模型不纳入可删资产 |
| E/E3-ROB-SEC | P2 | 4/0/0 | 核心生产工具高频 !!/.getOrThrow()/空 catch 及导出组件最小暴露核查 | 原工具路径与导出面分别复核，91 写后确认、92 命中可见性不能由异常词频推断 |

**对第 46 篇 592、608 行的修正。** 171 个组合实际为 109 同、4 异、58 无文件摘要。A/NA2 的正式 JSON 第 703–708 行只有定位，795–802、805–812 行给出同一个文件摘要，与当前 `tools/nightmare_mobile/ui_adaptation.py` 相同，故为 5 同、0 异、7 未定。只保留第一处定位将得到旧数 4/12。四个确有差异的组合对应两个文件，A/RA2、A/XA2、D/D1-CORE 共指 `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt`，C/C-INDEX 指 `docs/CATALOG.md`。文件相等不能证明旧诊断仍可触发，文件变化也不能证明已修复。原件与处理状态保留。

## 4. 发现清单（Findings）

| 编号 | 等级 | 产品定位与触发 | 影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F96-01 | P2 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3171-3174,4364-4367,4373-4385`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:91-101,120-125`。交接按“严格读已提供”整批销项时 | 同一数据端可反复派单，缓存外勾选项与原窗保留又会漏验。现有升序严格读不覆盖这两种状态 | 把共享接口提供、消费路径和业务断言当同一验收单位 | 低 | R48-02/03/06，保持旧 API 与数据 |
| F96-02 | P2 | `tools/nightmare_mobile/ui_adaptation.py:210-219,639-649`、`apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:724-729`。沿用 46 第 592、608 行按首条定位统计时 | 旧案中无摘要的组合被当成已变，且 NA2 漏记一个相同文件。可错误安排重核或清债次序，现有的源行定位无法补足文件摘要 | 在合并同一路径全部证据前丢弃后续记录，再用二值判断表达三种证据状态 | 低 | R48-04/08/10，历史原件与上游冻结 |

两个问题限于资料交接。F96-01 描述按单一接口结果签收的条件性漏验，既有 F12-02、F67-07、F70-02 和 F94-01 仍各归原组。F96-02 的数量差是可复算事实，未据此判断运行行为。

## 5. 分阶段打磨与重构方案

**第一阶段，冻结来源。** 只在交接副本执行。96-A 先从领域表生成 `(F,来源行,等级,主组,责任,断言)`，再接 50 的文件锁。96-B 按 `(批次,ID,产品路径)` 收集全部定位与摘要，保留首条为空的样本。两张单均不改产品、旧篇正文、正式批次或事件库。

| 单与唯一负责人 | 独占的拟建交接文件，相对报告库根 | 交付和反向撤回 |
| --- | --- | --- |
| 96-A 总表维护者，F96-01 → V96-01、02 | `work/full-audit-2026-12-26/review/group-assertions.tsv` | 每个 F 恰一主组，每个组保留多条断言。按 W030/61A 的唯一数据端分发只读契约。撤回时先撤受影响的签收结果，再退回本篇映射，原 V 不变 |
| 96-B 旧案复核者，F96-02 → V96-03、04 | `work/full-audit-2026-12-26/review/legacy-file-evidence.tsv` | 每个 UID 路径记录全部源行、摘要集合、当前摘要及判定。发现矛盾即隔离该行，撤本次汇总并恢复待核，不能回填旧件或新增处置决定 |

**第二阶段，串行交接。** A 以 `accept(G) = all(requiredAssertions(G))` 汇总，缺任一结果即保持待验。W030/61A 是 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` 唯一写手。W039 的 12-D 只交成员视角差量，67-D 只交勾选覆盖判据，70-B、94-A 将发送与显示的控制差量交 63-C。严格取数不得全局改旧接口；先接合成夹具，再逐个启用。先撤消费，再撤新增读路。B 取每一路径摘要非空集合 H，空集为未定，多个不同值为冲突，单值才允许和当前整文件比对。路径不存在单列。W070 不因 NA2 增改任何适配或上游文件。

**第三阶段，差异回放。** A 先验重排顺序和同总量异成员，再以原题对应 V 逐条验实际消费者；B 用首空尾有、全空、同路径跨 UID 及真实异文件样本复算。两表由后续汇总只读消费。执行者记录两库候选、命中数、失败与撤回范围，任何 SHA 变化先重算对应行，禁止跨候选复用成功结论。

## 6. 兼容性、风险与红线核对表

| 条款 | 强制裁决及停止条件 |
| --- | --- |
| R48-01/02/03 | 自有 APK 0.1.0/1，库 0.1.0，身份、Kotlin/Compose 与既有 Rust/JNI 分工固定。Shell、播放器、浏览器、仓储各自唯一。旧代只能退自己的资源，未知不能盲重放或静默换源。出现双写先停新入口 |
| R48-04/05 | reader 不逆依赖 app，Nightmare 的原入口、HarnessViewModel、执行器、存储和命名空间冻结，终端仅核父仓。webtoapp:shell 独立，09-E、20-F、21-E、T25-A、26-D 的 24 条上游路径只读，48-C/W028 只收合同内适配，锁和补丁登记不写。历史路由、com.ai.assistance.operit、兼容入口、AIDL/JNI、Parcelable、ToolPkg/MCP、市场与存储协议均保留。越权即拒绝 |
| R48-06/07 | W024 在 W090 前冻结原 kapt 的 Room 37，ObjectBox 5.4.2、模型 ID、UID 和备份不动。恢复先静默与同代验证，旧库、题库双库、档案与恢复日记保留。离线 Office、Ubuntu、FFmpeg、ONNX、Mihomo、模型与本机忽略输入保留，缺失不推定缺陷。无归属证明不得清理 |
| R48-08/09/10 | 冻结 README 双语、许可证、署名、历史证据。CI 可信策略与候选事实分开，跳过不算成功。A/D 九项只交 A。B 的 49 项不沿用删除许可，129 保留。26-E 两张试验图不赋写权。生成物追来源，变体和样本分验。越界即撤本轮差量 |

## 7. 防退化制度与自动化守卫设计

1. 96-A 导入器仅接受原七列领域行和主表五列行。以 F 多重集作双向差，强制编号连续、组级等于成员最高级、旧 375 条映射逐键相同，禁止治理 F、历史 UID 和二次主归属。把一条 F 换成已有同等级 F 时总数仍相等，必须拒收。
2. 先按真实仓库路径折叠大小写与别名，再反查生成来源。证据表多次出现允许，写权清单一文件只留一个持有人。举例把 W039 误作聊天仓库第二写手应失败；它作为成员验收方出现则通过。运行记录按候选、环境、样本和断言关联，合跑不抹原 V。
3. 96-B 按 UID 分桶，先聚合作证再去重；同一文件跨 UID 只复用当次哈希读取。交换定位顺序不改变判定。合成冲突哈希、缺文件、无摘要必须分别可见，任何类目漂移都停止出具历史收益。两张守卫只用于本地交接，产品 CI 不依赖报告库。

## 8. 后续实测与 `verification_pending` 清单

下列为授权后的独立复演建议。资料命令从交接根运行，产品命令从产品根运行，使用合成数据和同 SHA 候选。拟建表格、夹具未提供时保留待验。静态复算没有替代该轮验收。

| 编号 | 状态 | 前提、命令和样本 | 通过与失败 |
| --- | --- | --- | --- |
| V96-01 | verification_pending | 96-A，报告归档及拟建表齐备。`Import-Csv .\review\group-assertions.tsv -Delimiter ([char]9)` 后按 F、G 分组，对比 `rg -n '^\x7c G[0-9]{3} \x7c P[012] ' reports/96_integrated_findings_register.md`。副本分别注入同数换号、降级、治理编号、重复写手 | 原 739→735、旧映射不变、双项 4、等级及 811 个 V 完整。任一污染样本获准或主单丢失即失败 |
| V96-02 | verification_pending | 96-A，授权 Android 工具链、现有测试与拟建 ChatWindowRead94Test 等原单夹具齐全后，`.\gradlew.bat :app:testDebugUnitTest --tests "*ConversationDetailsTest" --tests "*ChatWindowRead94Test" --tests "*CompactionSendBoundaryTest"`，另依 67-D 用拟建用例执行 `.\gradlew.bat :app:testDebugUnitTest --tests "*MemoryRebuild67Test.readFailure"` 复跑勾选 A/B、B 缓存缺项及异常。真空、读错、迟到逐个注入 | 成员显示可重试，勾选总数不降，压缩读错不发，窗口与边界保持，合法空独立通过。零命中、取消被吞或只证严格接口返回均失败 |
| V96-03 | verification_pending | 96-B，正式批次只读可用。`(Get-Content -Raw -Encoding UTF8 ..\..\10-重构与演进方案\2026-12-26_blueprint-a-subprocesses-fusion\report.json \| ConvertFrom-Json).findings` 以 NA2 的三个定位对照 `Get-FileHash -Algorithm SHA256 tools/nightmare_mobile/ui_adaptation.py`（后者在产品根）。在只读副本排列首空、尾空与冲突样本 | 正式三处只计一个相同文件，NA2 为 5/0/7。换序改判、冲突仍记同或未定记异均失败 |
| V96-04 | verification_pending | 96-B，拟建表就绪，`Import-Csv .\review\legacy-file-evidence.tsv -Delimiter ([char]9)` 后按 UID 与路径复核，产品根执行 `Get-FileHash apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt,docs/CATALOG.md`，另在内存副本置空摘要并模拟路径缺失 | 固定基线 27 UID、171 个组合、109/4/58，四异只占两条路径。缺路径单报，状态均待复核。误折跨 UID、覆盖历史、将变化等同已修均失败 |

### 可核验源码摘录

#### F96-01 · loadChatMessages 的普通异常路径

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:3171-3174`

```kotlin
            } catch (e: Exception) {
                if (e is CancellationException) throw e
                AppLogger.e(TAG, "加载聊天消息失败", e)
                emptyList()
```

取消继续抛出，普通失败返回空列表。严格全读可以保住异常，但无法恢复未进入读取的 ID，成员审计仍需独立验收。

#### F96-01 · ChatMemoryRebuildManager 的 selectedHistories

`apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt:91-95`

```kotlin
            _progress.value = Progress(status = Status.PREPARING, totalChats = chatIds.size)
            val historyManager = ChatHistoryManager.getInstance(application)
            val selectedHistories = historyManager.chatHistoriesFlow.first()
                .filter { it.id in chatIds }
            require(selectedHistories.isNotEmpty()) { "No selected chat history found" }
```

起始分母是勾选项，随后只要求交集非空。第 122 行改按计划数计总量，应同时验证一项存在、一项不在缓存的组合。

#### F96-01 · getMessagesForChatWindowAsc 的结果交接

`apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4363-4367`

```kotlin
                hydrateMessages(chatId, messageEntities)
            } catch (e: Exception) {
                if (e is CancellationException) throw e
                AppLogger.e(TAG, "按时间窗口加载聊天消息失败", e)
                emptyList()
```

范围加载在自己的捕获分支中返回空，独立于第 3174 行。显示窗口须验异常时保留原窗与两侧旗标，不能用重建成功代验。

#### F96-02 · ui_adaptation 对 NodePalette 的宿主适配

`tools/nightmare_mobile/ui_adaptation.py:212-215`

```python
        text = once(text, anchor, """    val hostChrome = com.abrah.nightmare.embedded.ImageGenerationDesign.chrome
    if (hostChrome != null) {
        hostChrome.Sheet(onDismiss = onDismiss, overlay = {}, onMenu = null) {
            val screen = androidx.compose.ui.platform.LocalConfiguration.current.screenHeightDp
```

这是 A/NA2 第二个同路径定位中的实际适配分支。后两条定位提供相同文件摘要，首条缺失不能否定它们。该分支不能证明准备页到日志已经切换语言。

#### F96-02 · KiyoriSlider 的值与事件

`apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:724-727`

```kotlin
            KiyoriSlider(
                value = value.coerceIn(valueRange.start, valueRange.endInclusive),
                onValueChange = onValueChange,
                valueRange = valueRange,
```

三个历史 UID 指向此文件，当前调用共用滑杆。三个文件摘要差异只涉及同一个产品路径，W076 先复验残差，不按三次改动累计收益。
