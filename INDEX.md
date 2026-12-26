# Kiyori 报告总索引

[离线首页](index.html) · [使用说明](README.md) · [问题表格](_tracking/issues.csv) · [审查记录](_tracking/issues.json) · [批次数据](catalog.json)

共 54 批、197 份正文、242 个原始文件、1 个恢复件与 3 份节选，收录 1287 条原始编号和 68 条后续复核。

原件按当时日期与证据解读。历史优先级不代表当前缺陷，交接材料不授予任何执行权限。此页由工具生成。

## 分类导航

| 分类 | 批次 | 正文 | 审查条目 |
| --- | ---: | ---: | ---: |
| [01　综合审查](index.html#library?category=01) | 3 | 121 | 1025 |
| [02　产品与功能设计](index.html#library?category=02) | 3 | 4 | 0 |
| [03　UI与交互设计](index.html#library?category=03) | 5 | 9 | 92 |
| [04　架构与代码质量](index.html#library?category=04) | 3 | 4 | 17 |
| [05　性能与包体优化](index.html#library?category=05) | 2 | 2 | 45 |
| [06　AI与Agent能力](index.html#library?category=06) | 7 | 11 | 19 |
| [07　专项问题调查](index.html#library?category=07) | 8 | 15 | 24 |
| [08　测试与验收](index.html#library?category=08) | 10 | 15 | 24 |
| [09　技术调研与竞品分析](index.html#library?category=09) | 7 | 10 | 0 |
| [10　重构与演进方案](index.html#library?category=10) | 6 | 6 | 41 |

## 按日期阅读

### 2026-12-26 · Wave 0 · 三个独立工作区冷启动、Android 运行性能与 Debug APK 字节审计

[阅读](read/20261226-wave0-perf-startup-apk-01.html) · [校验清单](_catalog/20261226-wave0-perf-startup-apk.json) · [结构化报告](05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.json) · [29 条审查记录](index.html#issues?batch=20261226-wave0-perf-startup-apk)

审查报告，归入性能与包体优化。编号 `20261226-wave0-perf-startup-apk`。三条独立进程路径均在宿主重型初始化前返回。优先处理阅读配置同步首读、图片生成 ViewModel 内退出诊断、工坊语言首读与初始搜索防抖、前台服务同步等待。现包 587,469,119 B，23 段 ZIP 填充共 27,500,562 B。外层 90 个 native 库通过静态 16 KB 段检查，私有 gzip 另含符号。Release 未启用 R8。工单与验收见工作交接包 plan.md。

性能与包体分析 · Codex · 结论以观察时的基线和证据为准。

- [Wave 0 · 三个独立工作区冷启动、Android 运行性能与 Debug APK 字节审计](read/20261226-wave0-perf-startup-apk-01.html) · [生成正文](05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md) · `68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净`

### 2026-12-26 · Route 3 · Kiyori 全仓 UI 遗漏与跨进程玻璃审计

[阅读](read/20261226-wave0-dsh-ui-gaps-01.html) · [校验清单](_catalog/20261226-wave0-dsh-ui-gaps.json) · [结构化报告](03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.json) · [92 条审查记录](index.html#issues?batch=20261226-wave0-dsh-ui-gaps)

审查报告，归入UI与交互设计。编号 `20261226-wave0-dsh-ui-gaps`。静态审计共 92 条，按 40 个工单分配。主底栏短名、预览宽度、阅读与聊天的玻璃参数、工坊采样层及共享行反馈存在差异。初稿记录 20 域守卫命中玻璃设置 Slider。已补查 RTL、外部入口标签和深层表单，设备观感待验。

界面和交互评审 · Codex · 结论以观察时的基线和证据为准。

- [Route 3 · Kiyori 全仓 UI 遗漏与跨进程玻璃审计](read/20261226-wave0-dsh-ui-gaps-01.html) · [生成正文](03-UI与交互设计/2026-12-26_wave0-dsh-ui-gaps/report.md) · `68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净`

### 2026-12-26 · Route 4｜Kiyori 依赖边界、代码清理与 Markdown 治理审计

[阅读](read/20261226-wave0-deadcode-arch-docs-01.html) · [校验清单](_catalog/20261226-wave0-deadcode-arch-docs.json) · [结构化报告](04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.json) · [17 条审查记录](index.html#issues?batch=20261226-wave0-deadcode-arch-docs)

审查报告，归入架构与代码质量。编号 `20261226-wave0-deadcode-arch-docs`。同一干净提交实测架构检查失败 728 条，任务对照数 642 少计 86 条，缺少旧明细，不能推断新增回归。618 条直接依赖中天气、设置组件、聊天组件、app.ai 目标合计 478 条。另有 44 条旧边计数和 66 条其他契约诊断。识别 3 个可单独移除的私有函数与 1 个空占位，保护动态入口。8,508 份 Kotlin/Java 中 389 份超过千行。文档门禁仅报完整目录缺一行，另有 Room、模块表与脚本指引漂移。优先隔离日志暴露风险，按 Wave 3/4 分批验证。

架构评审 · Codex · 结论以观察时的基线和证据为准。

- [Route 4｜Kiyori 依赖边界、代码清理与 Markdown 治理审计](read/20261226-wave0-deadcode-arch-docs-01.html) · [生成正文](04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md) · `68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净`

### 2026-12-26 · Kiyori 百篇静态审计与实施路线

[阅读](read/20261226-full-audit-01.html) · [校验清单](_catalog/20261226-full-audit.json) · [779 条审查记录](index.html#issues?batch=20261226-full-audit)

审查报告，归入综合审查。编号 `20261226-full-audit`。90 篇领域审计和 10 篇综合方案，附总索引与审校台账。第 96 篇按主组去重，第 97 至 100 篇给出排期、冲突、验证和工单。

按首日归档，观察跨 2026-12-26 至 27 日。报告库基线 7836cea5c594eda3c1b6e283ca54e457912efe05，交接包当时未跟踪。保留 739 条领域发现（735 个主组）及 40 条治理发现。877 项验证和 136 张工单均为建议，尚未实测或执行。

- [百篇总索引与实施路线](read/20261226-full-audit-01.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/00_MASTER_INDEX.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [01 · Gradle 构建速度、KAPT→KSP 与 18 模块依赖目录治理](read/20261226-full-audit-02.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/01_gradle_build_kapt_dependency.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [02 · 单测二阶提速与定向选测补盲](read/20261226-full-audit-03.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/02_unit_test_parallelism_and_mapping.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [03 · 全进程冷启提速与 ContentProvider/Startup 深扫（增量深挖）](read/20261226-full-audit-04.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/03_multiprocess_cold_start_and_init.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [04 · 跨进程视觉/转场/任务栈融合补盲（增量深挖）](read/20261226-full-audit-05.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/04_cross_process_fusion_and_chrome_sync.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [05 · 多进程 IPC 健壮性、跨进程存储竞态与进程死亡恢复](read/20261226-full-audit-06.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/05_multiprocess_ipc_storage_and_leases.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [06 · dsh-Go UI 规范长尾盲区复核（增量深挖）](read/20261226-full-audit-07.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/06_dsh_go_ui_coverage_gaps.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [07 · Design Token 收口、LiquidGlass 性能/一致性与对比度审计](read/20261226-full-audit-08.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/07_design_tokens_liquidglass_and_contrast.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [08 · Android 15/16 Edge-to-Edge、窗口 Insets 与废弃系统 API 清查](read/20261226-full-audit-09.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/08_edge_to_edge_insets_and_deprecated_apis.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [09 · 预测性返回（Predictive Back）与全仓 Back 仲裁审计](read/20261226-full-audit-10.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/09_predictive_back_and_back_arbitration.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [10 · 大屏/平板/折叠屏/横屏、280dp 窄屏、2.0× 大字号与 RTL 布局审计](read/20261226-full-audit-11.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/10_adaptive_layout_foldable_font_and_rtl.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [11 · 无障碍（TalkBack / 语义树 / 48dp 触控热区）全仓审计](read/20261226-full-audit-12.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/11_accessibility_talkback_and_touch_targets.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [12 · 全应用空态、加载态、错误态、离线态与权限拒绝 UX 统一](read/20261226-full-audit-13.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/12_error_empty_loading_and_permission_ux.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [13 · 音频焦点、MediaSession、触感反馈与减弱动效体系审计](read/20261226-full-audit-14.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/13_audio_focus_mediasession_haptics_and_motion.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [14 · Compose 重组热点、状态稳定性与列表虚拟化深度审计（增量深挖）](read/20261226-full-audit-15.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/14_compose_recomposition_and_stability.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [15 · Compose 后台 Flow 采集泄漏（collectAsState → collectAsStateWithLifecycle）审计](read/20261226-full-audit-16.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/15_compose_lifecycle_flow_collection.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [16 · 结构化并发、CancellationException 吞噬与裸 Scope 清债](read/20261226-full-audit-17.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/16_structured_concurrency_and_cancellation.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [17 · 主线程 I/O、runBlocking、锁竞争与 ANR 风险全仓审计（增量深挖）](read/20261226-full-audit-18.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/17_main_thread_io_runblocking_and_anr.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [18 · 内存泄漏、BitmapFactory 无界解码与 onTrimMemory 治理](read/20261226-full-audit-19.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/18_memory_leaks_bitmaps_and_trim_memory.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [19 · 配置变更、深浅色切换与后台杀进程状态恢复审计](read/20261226-full-audit-20.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/19_process_death_and_state_restoration.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [20 · 后台功耗、WakeLock/前台服务（Android 14–16）与动态广播合规](read/20261226-full-audit-21.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/20_battery_wakelock_fgs_and_broadcast_compliance.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [21 · Room 数据库（`:app`/`:reader`/`:webtoapp`）索引、查询与全链迁移审计](read/20261226-full-audit-22.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/21_room_schema_indices_and_migrations.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [22 · ObjectBox（记忆/向量）与题库双 SQLite 引擎性能与并发审计](read/20261226-full-audit-23.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/22_objectbox_and_questionbank_sqlite_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [23 · 备份/恢复协议、崩溃自愈与敏感凭据隔离复审](read/20261226-full-audit-24.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/23_backup_restore_recovery_and_cred_isolation.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [24 · 磁盘缓存、临时产物、回收站与存储膨胀治理审计](read/20261226-full-audit-25.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/24_disk_cache_temp_files_and_storage_quota.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [25 · OkHttpClient 泛滥收口、连接泄漏与网络代理一致性审计](read/20261226-full-audit-26.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/25_okhttp_pooling_and_proxy_consistency.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [26 · 静态资产去重、转 WebP 与按需交付深度评估（增量深挖）](read/20261226-full-audit-27.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/26_apk_size_assets_native_and_ondemand_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [27 · 全仓 R8/ProGuard Keep 精简与死依赖/传递依赖审计（增量深挖）](read/20261226-full-audit-28.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/27_r8_proguard_keep_rules_and_dead_deps.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [28 · AI 对话执行链路、流提交、中断恢复与多引擎融合审计](read/20261226-full-audit-29.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/28_ai_chat_execution_streaming_and_engines_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [29 · 子智能体编队、对话项目/计划模式与完整审计链路体检](read/20261226-full-audit-30.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/29_subagent_workspace_plan_and_audit_trail.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [30 · 共享浏览器、WebView 安全与生命周期、下载器与广告拦截审计](read/20261226-full-audit-31.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/30_browser_webview_downloader_and_adblock_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [31 · 播放器、小窗、音乐、剪辑与图片编辑工作台边缘态审计](read/20261226-full-audit-32.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/31_media_player_music_editor_and_studio_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [32 · 文件管理、文档工作台、题库、天气、语音与性能监控审计](read/20261226-full-audit-33.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/32_files_docs_qbank_weather_stt_perfmon_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [33 · 账号中心、权益门禁、AI 控屏与番剧/哔哩哔哩模块审计](read/20261226-full-audit-34.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/33_accounts_entitlements_screen_control_anime_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [34 · 空安全崩溃隐患、日期 Locale 与单调时钟陷阱全仓审计（增量深挖）](read/20261226-full-audit-35.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/34_null_safety_exceptions_and_date_locale_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [35 · Android 安全边界、组件暴露、TLS/PendingIntent 与裸日志审计（增量深挖）](read/20261226-full-audit-36.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/35_security_components_crypto_and_log_redaction.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [36 · 7 语种真·国际化闭环与全仓硬编码中文抽取方案](read/20261226-full-audit-37.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/36_i18n_hardcoded_strings_and_locale_parity.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [37 · apps/android/lint-baseline.xml 全量告警分级清零路线](read/20261226-full-audit-38.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/37_lint_baseline_702_triage_and_burn_down.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [38 · 资源/资产/测试夹具与长尾死代码安全盘点（增量深挖）](read/20261226-full-audit-39.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/38_dead_code_dead_pages_and_junk_files_triage.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [39 · 剩余 177 条长尾架构违例与 Top 30 巨石文件同包拆分（增量深挖）](read/20261226-full-audit-40.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/39_architecture_boundaries_and_monolith_splitting.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [40 · Rust 四个 Crate 的工程安全、JNI 可靠性与性能审计](read/20261226-full-audit-41.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/40_rust_crates_safety_clippy_and_ffi_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [41 · 7 个 C/C++ 原生库、JNI 边界安全与 16 KB 对齐审计](read/20261226-full-audit-42.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/41_cpp_native_libs_jni_and_16kb_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [42 · 内置 JS/TS 扩展包（`extensions/` 与 `assets/packages/`）专项审计](read/20261226-full-audit-43.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/42_extensions_js_ts_ecosystem_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [43 · WebChat 前端与 Codex/Antigravity 配套运行时审计](read/20261226-full-audit-44.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/43_webchat_and_companion_runtimes_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [44 · CI/脚本制度、质量门禁完整性与防退化契约测试蓝图](read/20261226-full-audit-45.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/44_ci_governance_and_contract_guard_blueprint.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [45 · 领域契约与用户指南深度内容漂移核查（增量深挖）](read/20261226-full-audit-46.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/45_markdown_docs_drift_and_todo_governance.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [46 · 跨报告去重、冲突仲裁与全局 Finding 总库](read/20261226-full-audit-47.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/46_synthesis_dedup_and_conflict_resolution.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [47 · 全局 ROI 优先级矩阵与分阶段打磨总排期图](read/20261226-full-audit-48.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/47_synthesis_priority_roadmap_and_roi_matrix.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [48 · 全方案红线、状态所有权与兼容性红队总复核](read/20261226-full-audit-49.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/48_synthesis_redlines_and_compatibility_audit.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [49 · 防退化自动化守卫与最小验证命令总矩阵](read/20261226-full-audit-50.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/49_synthesis_automated_guards_and_test_matrix.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [50 · 面向后续主开发机实施期的《无冲突可执行工单总集》](read/20261226-full-audit-51.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/50_synthesis_execution_work_orders.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [51 · 阅读分页、字符边界与语义位置回读](read/20261226-full-audit-52.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/51_reader_pagination_semantic_offsets.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [52 · 阅读翻页手势、仿真卷页与取消结算](read/20261226-full-audit-53.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/52_reader_page_turn_state.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [53 · 本地书籍多格式导入、章节寻址与重开](read/20261226-full-audit-54.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/53_reader_local_import_formats.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [54 · 书源解析、链式规则与分页去重](read/20261226-full-audit-55.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/54_reader_rule_extraction.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [55 · 离线章节队列、公平调度与缓存对账](read/20261226-full-audit-56.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/55_reader_offline_queue.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [56 · WebDAV 阅读进度、多端冲突与同步回执](read/20261226-full-audit-57.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/56_reader_webdav_progress.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [57 · 订阅源更新、文章去重与已读收藏一致性](read/20261226-full-audit-58.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/57_reader_rss_subscriptions.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [58 · 漫画跨章加载、双页布局与阅读位置](read/20261226-full-audit-59.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/58_reader_manga_session.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [59 · 漫画翻译图层、坐标变换与模型可用性](read/20261226-full-audit-60.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/59_reader_manga_translation.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [60 · 多角色朗读、分段音轨与试听缓存](read/20261226-full-audit-61.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/60_reader_cast_speech_segments.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [61 · 对话归档、回收站与历史还原](read/20261226-full-audit-62.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/61_chat_archive_lifecycle.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [62 · 多模态附件、引用与请求绑定](read/20261226-full-audit-63.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/62_multimodal_attachment_binding.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [63 · 人设、群聊与提示词激活](read/20261226-full-audit-64.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/63_persona_prompt_activation.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [64 · 推理请求并发、限流与配置换代](read/20261226-full-audit-65.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/64_provider_quota_scheduling.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [65 · 令牌计量、费用与统计对账](read/20261226-full-audit-66.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/65_usage_cost_reconciliation.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [66 · 托管搜索引用、来源与证据卡片](read/20261226-full-audit-67.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/66_hosted_search_provenance.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [67 · 长期记忆自动保存、重建与增量确认](read/20261226-full-audit-68.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/67_memory_rebuild_autosave.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [68 · 记忆检索评分、知识切片与分页稳定性](read/20261226-full-audit-69.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/68_memory_retrieval_ranking.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [69 · 工具调用登记、同意与结果投递](read/20261226-full-audit-70.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/69_tool_invocation_ledger.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [70 · 长对话摘要、裁剪与上下文重放](read/20261226-full-audit-71.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/70_conversation_compaction.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [71 · 工作流依赖、失败传播与定时触发](read/20261226-full-audit-72.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/71_workflow_dag_schedule.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [72 · 工具包发现、注册与热重载](read/20261226-full-audit-73.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/72_toolpkg_registry_reload.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [73 · 扩展钩子次序、预算与界面回执](read/20261226-full-audit-74.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/73_toolpkg_hook_delivery.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [74 · MCP 部署状态、共享连接与工具目录](read/20261226-full-audit-75.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/74_mcp_session_state.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [75 · 扩展市场下载、安装标识与本地状态](read/20261226-full-audit-76.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/75_market_install_consistency.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [76 · 工作区文本编辑、差异复核与撤销](read/20261226-full-audit-77.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/76_workspace_editor_integrity.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [77 · 浏览器用户脚本的更新、启停与同步](read/20261226-full-audit-78.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/77_userscript_lifecycle.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [78 · 浏览器书签导入、目录合并与回读](read/20261226-full-audit-79.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/78_browser_bookmarks_merge.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [79 · 办公扩展工具协议与文件往返](read/20261226-full-audit-80.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/79_office_extension_contract.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [80 · 外部对话任务、排队与流式回执](read/20261226-full-audit-81.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/80_external_chat_job_settlement.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [81 · 本地生图模型、断点传输与安装确认](read/20261226-full-audit-82.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/81_local_model_transfer.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [82 · Anima 画布、原生推理与资源复用](read/20261226-full-audit-83.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/82_anima_canvas_runtime.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [83 · 虚拟形象多后端渲染与情绪状态](read/20261226-full-audit-84.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/83_avatar_renderer_lifecycle.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [84 · 本地音乐扫描、歌单与备份往返](read/20261226-full-audit-85.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/84_music_library_roundtrip.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [85 · 字幕、弹幕时间轴与轨道切换](read/20261226-full-audit-86.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/85_player_timed_text.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [86 · 哔哩哔哩列表、分集与收藏对账](read/20261226-full-audit-87.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/86_bili_catalog_consistency.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [87 · 宿主语音合成队列、流式音频与中转](read/20261226-full-audit-88.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/87_speech_queue_and_relay.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [88 · 悬浮对话模式切换与语音转写交接](read/20261226-full-audit-89.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/88_floating_voice_handoff.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [89 · 代理配置切换、VPN 生命周期与进程回收](read/20261226-full-audit-90.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/89_vpn_reconfiguration.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [90 · 文档批注、印刷坐标与编辑草稿](read/20261226-full-audit-91.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/90_document_ink_print.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [91 · 文件文本窗口、分段替换与原件保护](read/20261226-full-audit-92.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/91_file_text_write_semantics.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [92 · 代码检索、结果续页与跨端上下文](read/20261226-full-audit-93.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/92_search_result_continuation.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [93 · 引导权限、设置检索与来源恢复](read/20261226-full-audit-94.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/93_settings_onboarding_recovery.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [94 · 长对话自有列表、窗口分页与滚动锚点](read/20261226-full-audit-95.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/94_chat_lazy_layout_anchor.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [95 · 可视化回答、结构化渲染与回放](read/20261226-full-audit-96.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/95_visual_answer_projection.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [96 · 百篇审计的增量归并与冲突裁决](read/20261226-full-audit-97.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/96_integrated_findings_register.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [97 · 跨域优先级、投入与分期验收](read/20261226-full-audit-98.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/97_integrated_priority_roadmap.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [98 · 增量方案红线复核及百篇实施约束](read/20261226-full-audit-99.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/98_integrated_redline_review.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [99 · 百篇证据映射与增量验证矩阵](read/20261226-full-audit-100.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/99_integrated_verification_matrix.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [100 · 百篇实施总工单与最终交接](read/20261226-full-audit-101.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/reports/100_integrated_execution_orders.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`
- [审校台账与交接摘要](read/20261226-full-audit-102.html) · [原件](01-综合审查/2026-12-26_百篇静态审计与实施路线/00_PROGRESS_LEDGER.md) · `dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac`

### 2026-12-26 · 施工图 E｜全仓性能/ANR/重组、APK 瘦身/16KB/R8 与高危健壮性清债

[阅读](read/20261226-blueprint-e-perf-apk-security-01.html) · [校验清单](_catalog/20261226-blueprint-e-perf-apk-security.json) · [结构化报告](10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.json) · [3 条审查记录](index.html#issues?batch=20261226-blueprint-e-perf-apk-security)

审查报告，归入重构与演进方案。编号 `20261226-blueprint-e-perf-apk-security`。汇总并细化 Wave 0 专题 B（12 项性能/ANR/重组）与专题 C（APK 空洞、16KB aapt2、重复资源与 Nightly R8），叠加实时核验发现的 proguard-rules.pro 图标通配过宽 Keep、SandboxFileSystemTools 等 Top 崩溃热点与 AndroidManifest.xml 导出组件审计，形成 Batch E1–E3 施工图。

性能与包体分析 · Antigravity · 结论以观察时的基线和证据为准。

- [施工图 E｜全仓性能/ANR/重组、APK 瘦身/16KB/R8 与高危健壮性清债](read/20261226-blueprint-e-perf-apk-security-01.html) · [生成正文](10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md) · `68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净`

### 2026-12-26 · 施工图 D｜dsh-Go UI 遗漏全量改造蓝图（与施工图 A 去重）

[阅读](read/20261226-blueprint-d-dsh-ui-gaps-01.html) · [校验清单](_catalog/20261226-blueprint-d-dsh-ui-gaps.json) · [结构化报告](10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.json) · [4 条审查记录](index.html#issues?batch=20261226-blueprint-d-dsh-ui-gaps)

审查报告，归入重构与演进方案。编号 `20261226-blueprint-d-dsh-ui-gaps`。对 20261226-wave0-dsh-ui-gaps 的 92 项 UI 遗漏完成与施工图 A 的精确去重（排除 A 独占的 15 项），将剩余 77 项按 Wave D1–D4 编排为互斥实施蓝图与自动化契约测试清单。

界面和交互评审 · Antigravity · 结论以观察时的基线和证据为准。

- [施工图 D｜dsh-Go UI 遗漏全量改造蓝图（与施工图 A 去重）](read/20261226-blueprint-d-dsh-ui-gaps-01.html) · [生成正文](10-重构与演进方案/2026-12-26_blueprint-d-dsh-ui-gaps/report.md) · `68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净`

### 2026-12-26 · 施工图 C｜全仓 Markdown 统一规范、事实纠偏与门禁增强

[阅读](read/20261226-blueprint-c-docs-standard-01.html) · [校验清单](_catalog/20261226-blueprint-c-docs-standard.json) · [结构化报告](10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.json) · [2 条审查记录](index.html#issues?batch=20261226-blueprint-c-docs-standard)

审查报告，归入重构与演进方案。编号 `20261226-blueprint-c-docs-standard`。基于 20261226-wave0-deadcode-arch-docs 实测基线与 settings.gradle.kts 源码核验，交付全仓 Markdown 统一规范、模块数/Room 版本/旧路径/状态冲突逐文件纠偏表、同目录重复编号治理与 check\_documentation.py 四项自动化门禁增强施工图。

架构评审 · Antigravity · 结论以观察时的基线和证据为准。

- [施工图 C｜全仓 Markdown 统一规范、事实纠偏与门禁增强](read/20261226-blueprint-c-docs-standard-01.html) · [生成正文](10-重构与演进方案/2026-12-26_blueprint-c-docs-standard/report.md) · `68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净`

### 2026-12-26 · 施工图 B｜日志脱敏、依赖边界与静态终审

[阅读](read/20261226-blueprint-b-arch-deadcode-log-01.html) · [校验清单](_catalog/20261226-blueprint-b-arch-deadcode-log.json) · [结构化报告](10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.json) · [5 条审查记录](index.html#issues?batch=20261226-blueprint-b-arch-deadcode-log)

审查报告，归入重构与演进方案。编号 `20261226-blueprint-b-arch-deadcode-log`。核对 52 行日志初筛及关联调用，主路径 17 个风险位点。728 条架构诊断中主计划预计减 551 条，余 177 条须独立核验。174 项待核对象判定 45 可删、129 必留，另有原 4 项稳删。仅交付施工图与报告。

架构评审 · Codex · 结论以观察时的基线和证据为准。

- [施工图 B｜日志脱敏、依赖边界与静态终审](read/20261226-blueprint-b-arch-deadcode-log-01.html) · [生成正文](10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md) · `68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净`

### 2026-12-26 · 施工图 A · 阅读、图片生成、应用工坊冷启动与跨进程外观融合

[阅读](read/20261226-blueprint-a-subprocesses-fusion-01.html) · [校验清单](_catalog/20261226-blueprint-a-subprocesses-fusion.json) · [结构化报告](10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.json) · [13 条审查记录](index.html#issues?batch=20261226-blueprint-a-subprocesses-fusion)

审查报告，归入重构与演进方案。编号 `20261226-blueprint-a-subprocesses-fusion`。从首个消费者反推准备时点，按四阶段拆分 13 组实施与验收单元。阅读先保护构造期读取，生成先取证，工坊区分入口与真实首批。外观由宿主设计层提供只读资源和不可分割的渲染结果。

架构评审 · Codex · 结论以观察时的基线和证据为准。

- [施工图 A · 阅读、图片生成、应用工坊冷启动与跨进程外观融合](read/20261226-blueprint-a-subprocesses-fusion-01.html) · [生成正文](10-重构与演进方案/2026-12-26_blueprint-a-subprocesses-fusion/report.md) · `68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净`

### 2026-12-18 · 全产品只读审查

[阅读](01-综合审查/2026-12-18_全产品只读审查/overview.html) · [校验清单](_catalog/20261218-full.json) · [原始 ZIP](01-综合审查/2026-12-18_全产品只读审查/Kiyori-review-20261218.zip) · [172 条审查记录](index.html#issues?batch=20261218-full) · [原版索引](01-综合审查/2026-12-18_全产品只读审查/index.html)

审查报告，归入综合审查。编号 `20261218-full`。从对话、计划和子智能体，到文件移动、备份恢复与题库。含八组优先事项、分项验收方案和合成验证。

14 份专项另附一份汇总。APK 样本与源码基线独立，未进行设备验收。

- [本轮汇总与八组优先事项](read/20261218-full-01.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/00-Overview.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [安装包从哪里长出来](read/20261218-full-02.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/01-APK.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [计划、澄清与开始实施](read/20261218-full-03.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/02-Plan.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [对话草稿、发送队列和历史](read/20261218-full-04.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/03-Chat.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [群聊编排、跨窗口并发与工具进度](read/20261218-full-05.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/04-Group.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [聊天工具、外部调用和 Agent 收到的结果](read/20261218-full-06.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/05-External.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [网页聊天的输入、排队和历史阅读](read/20261218-full-07.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/06-Web.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [网页聊天与 Android 之间的状态、附件和终态](read/20261218-full-08.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/07-WebBridge.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [子智能体的结果归属、历史与预算](read/20261218-full-09.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/08-Subagents.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [子智能体的中止、授权与运行反馈](read/20261218-full-10.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/09-AgentUX.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [文件移动、冲突处理与结果可恢复性](read/20261218-full-11.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/10-Transfers.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [压缩包预览、编辑副本与解压事务](read/20261218-full-12.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/11-Archives.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [数据库备份的可恢复性与维护状态](read/20261218-full-13.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/12-Database.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [应用文件快照、数据范围和多库一致性](read/20261218-full-14.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/13-Snapshots.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`
- [换题库后，原来的笔记、试卷与学习记录还在原处吗](read/20261218-full-15.html) · [原件](01-综合审查/2026-12-18_全产品只读审查/14-Bank.md) · `4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17`

### 2026-12-17 · 虚拟屏自动化测试

[阅读](read/20261217-virtual-screen-01.html) · [校验清单](_catalog/20261217-virtual-screen.json)

验收记录，归入AI与Agent能力。编号 `20261217-virtual-screen`。任务可见性、虚拟屏释放与复用、应用匹配、截图和测试数据残留。

收录 12 月 17 日已有的成文测试。没有读取或改写并行开发的测试输出，也没有在当前设备重放任务。

- [虚拟屏自动化测试报告](read/20261217-virtual-screen-01.html) · [原件](06-AI与Agent能力/2026-12-17_虚拟屏自动化现场测试/虚拟屏自动化测试报告_2026-12-17.md)

### 2026-12-17 · 子智能体 R1–R3 专项复盘

[阅读](read/20261217-subagents-01.html) · [校验清单](_catalog/20261217-subagents.json)

审查报告，归入AI与Agent能力。编号 `20261217-subagents`。重访 T1 至 T16 的观察与判定，核对工具可用性、预算、权限、审批和回合归属。

16 个验收用例的判定保留在原表中。复盘包含历史交接指令，仅供阅读。

- [子智能体 R1–R3 专项复盘](read/20261217-subagents-01.html) · [原件](06-AI与Agent能力/2026-12-17_子智能体R1至R3复盘/Kiyori-Subagent-R1-R3-Gemini-20261217.md) · `130d198b4e72370a53bdea23fcab0dc59906ec8e`

### 2026-12-17 · 子智能体 R1、R2、R3 原始验收

[阅读](read/20261217-subagent-tests-01.html) · [校验清单](_catalog/20261217-subagent-tests.json)

验收记录，归入测试与验收。编号 `20261217-subagent-tests`。逐轮保留 T1 到 T16 的任务、工具返回、预算与权限证据、未能验证的结论。

按本机留存日期归档。含历史用例和当时的会话标识。T 编号代表用例，结果与配套复盘一起看。

- [R1 · 基础操作与权限](read/20261217-subagent-tests-01.html) · [原件](08-测试与验收/2026-12-17_子智能体三轮黑盒验收/R1/已粘贴的文本.txt)
- [R2 · 工作区与并发](read/20261217-subagent-tests-02.html) · [原件](08-测试与验收/2026-12-17_子智能体三轮黑盒验收/R2/已粘贴的文本.txt)
- [R3 · 预算、熔断与续聊](read/20261217-subagent-tests-03.html) · [原件](08-测试与验收/2026-12-17_子智能体三轮黑盒验收/R3/已粘贴的文本.txt)

### 2026-12-17 · 子智能体系统测试与 19 项观察

[阅读](read/20261217-subagent-system-01.html) · [校验清单](_catalog/20261217-subagent-system.json) · [19 条审查记录](index.html#issues?batch=20261217-subagent-system)

验收记录，归入AI与Agent能力。编号 `20261217-subagent-system`。黑盒操作、覆盖矩阵、参数、权限、续聊与预算，保留 B1 至 B19 的原始分级。

与分轮任务书独立。编号代表原作者的观察，按对应版本复核。

- [子智能体系统测试报告](read/20261217-subagent-system-01.html) · [原件](06-AI与Agent能力/2026-12-17_子智能体系统测试/子智能体系统测试报告_20261217.md)

### 2026-12-17 · 联网搜索工具横向评估与 OpenAI 单测

[阅读](read/20261217-search-tools-01.html) · [校验清单](_catalog/20261217-search-tools.json)

技术调研，归入技术调研与竞品分析。编号 `20261217-search-tools`。同一组探针下比较五家工具的调用、来源、延迟和主观评分，再阅读 OpenAI 单测。

原作者在同一时段完成，观察与评分仅对应当时样本。报告中的时事类答案未重新核验。

- [五个联网搜索工具质量评估](read/20261217-search-tools-01.html) · [原件](09-技术调研与竞品分析/2026-12-17_联网搜索工具质量评估/搜索工具质量评估_2026-12-17.md)
- [OpenAI Web Search 单独测试](read/20261217-search-tools-02.html) · [原件](09-技术调研与竞品分析/2026-12-17_联网搜索工具质量评估/OpenAI搜索测试报告_2026-12-17.md)

### 2026-12-17 · 子智能体审计与对话压缩修复交接

[阅读](read/20261217-agent-handoffs-01.html) · [校验清单](_catalog/20261217-agent-handoffs.json)

交接材料，归入AI与Agent能力。编号 `20261217-agent-handoffs`。两份独立交接分别记录审计反馈、抽屉交互、工具协议与上下文压缩。

执行结果均为原交接者当时所述。按留存日期编排，验收与交付需查原任务记录。

- [子智能体审计修复、抽屉交互与验收](read/20261217-agent-handoffs-01.html) · [原件](06-AI与Agent能力/2026-12-17_子智能体与上下文交接/01-子智能体/已粘贴的文本.txt)
- [工具协议与总结生成失败的修复交接](read/20261217-agent-handoffs-02.html) · [原件](06-AI与Agent能力/2026-12-17_子智能体与上下文交接/02-对话压缩/已粘贴的文本.txt)

### 2026-12-16 · DeepSeek 账号登录可行性

[阅读](read/20261216-deepseek-01.html) · [校验清单](_catalog/20261216-deepseek.json)

技术调研，归入技术调研与竞品分析。编号 `20261216-deepseek`。在现有 Android 架构下复用账号能力的可行性、责任归属和接入边界。

按文中观察日期。调研没有启动真实登录验证。

- [DeepSeek 账号登录可行性结论](read/20261216-deepseek-01.html) · [原件](09-技术调研与竞品分析/2026-12-16_DeepSeek账号登录调研/index.md)

### 2026-12-16 · 子智能体功能测试与消息阻塞调查

[阅读](read/20261216-agent-observations-01.html) · [校验清单](_catalog/20261216-agent-observations.json)

验收记录，归入AI与Agent能力。编号 `20261216-agent-observations`。两份独立报告涵盖功能测试、权限、预算可见性与 message_subagent 长时间运行提示。

消息缺陷报告的日期只写至年份，此篇按本机文件日期归档。未验证的根因假设保持原状。

- [子智能体功能测试](read/20261216-agent-observations-01.html) · [原件](06-AI与Agent能力/2026-12-16_子智能体功能与消息阻塞/子智能体功能测试报告.md)
- [message_subagent 持续运行状态复现](read/20261216-agent-observations-02.html) · [原件](06-AI与Agent能力/2026-12-16_子智能体功能与消息阻塞/bug-report-message_subagent.md)

### 2026-12-16 · 子智能体与会话工作区的四批修改交接

[阅读](read/20261216-agent-handoff-01.html) · [校验清单](_catalog/20261216-agent-handoff.json)

交接材料，归入AI与Agent能力。编号 `20261216-agent-handoff`。子对话创建、权限、编队视图、统计与回归验证四组交接说明。

按原附件留存日期归档。历史交接主张的改动及验证范围需与当时实际交付分别核对。

- [子智能体四批修改与验证清单](read/20261216-agent-handoff-01.html) · [原件](06-AI与Agent能力/2026-12-16_子智能体与会话四批交接/已粘贴的文本.txt) · `e0c1b2723`

### 2026-12-15 · 项目开发工具链第 3 轮黑盒测试

[阅读](read/20261215-tools-third-01.html) · [校验清单](_catalog/20261215-tools-third.json) · [9 条审查记录](index.html#issues?batch=20261215-tools-third)

验收记录，归入专项问题调查。编号 `20261215-tools-third`。100 项工具测试，9 条编号建议，另列环境限制及复测试样。

原报告属于黑盒输入。优先级、根因假设与后续处理分开阅读。文件 SHA-256 与源码核验记录吻合。

- [第 3 轮工具链缺陷与修复交接](read/20261215-tools-third-01.html) · [原件](07-专项问题调查/2026-12-15_开发工具链第三轮黑盒测试/Kiyori工具链缺陷修复报告_第3轮_2026-12-15.md)

### 2026-12-15 · 第 3 轮工具链缺陷的源码核验

[阅读](read/20261215-tools-review-01.html) · [校验清单](_catalog/20261215-tools-review.json)

验收记录，归入测试与验收。编号 `20261215-tools-review`。与黑盒报告配套的实际处理结果、修复依据、回归覆盖与验收边界。

按输入报告日期编排。已核对该记录中的输入文件大小和 SHA-256。

- [第 3 轮工具链源码核验与处理结果](read/20261215-tools-review-01.html) · [原件](08-测试与验收/2026-12-15_工具链第三轮修复核验/index.md) · `387b8c6d45bed9103f9ba71481c139c766ed2aba`

### 2026-12-15 · 项目开发工具链前两轮留存

[阅读](read/20261215-tools-early-01.html) · [校验清单](_catalog/20261215-tools-early.json) · [15 条审查记录](index.html#issues?batch=20261215-tools-early)

验收记录，归入专项问题调查。编号 `20261215-tools-early`。第一轮保留 F1 至 F12 的连续段落与部分目录，第二轮保留逐项复测、N1 至 N3 观察及回归结果。

两份源文件未在原位置找到。首轮仅取得 114 行，其中第 211–301 行连续留存。节选保留原行号并显式标出空缺。第二轮从完整读取结果提取，字节数与旧记录一致，缺原件摘要。均单列为恢复材料。

- [第一轮 · 已留存段落与 F1–F12](read/20261215-tools-early-01.html) · [节选](07-专项问题调查/2026-12-15_开发工具链前两轮留存/01_第一轮_留存节选.md)
- [第二轮 · 逐项复测与回归记录](read/20261215-tools-early-02.html) · [恢复件](07-专项问题调查/2026-12-15_开发工具链前两轮留存/02_第二轮_正文恢复件.md)

### 2026-12-14 · AI 核心、设置与多协议深度审计

[阅读](read/20261214-ai-reviews-01.html) · [校验清单](_catalog/20261214-ai-reviews.json)

审查报告，归入AI与Agent能力。编号 `20261214-ai-reviews`。提示词与工具链、AI 助手设置全景、模型请求与协议状态机。保留三篇原作者分析和源码行号。

按附件留存日期归档。原三份报告各出现三次，相同内容按 SHA-256 及字节比对去重。分级与源码定位由原作者给出，未附当时的提交号。

- [AI 核心子系统深度审计](read/20261214-ai-reviews-01.html) · [原件](06-AI与Agent能力/2026-12-14_AI核心设置与对话引擎审计/01-核心子系统/已粘贴的文本.txt)
- [AI 助手设置及相关子页面深度审计](read/20261214-ai-reviews-02.html) · [原件](06-AI与Agent能力/2026-12-14_AI核心设置与对话引擎审计/02-助手设置/已粘贴的文本.txt)
- [AI 对话引擎、状态机与多协议层深度审计](read/20261214-ai-reviews-03.html) · [原件](06-AI与Agent能力/2026-12-14_AI核心设置与对话引擎审计/03-多协议/已粘贴的文本.txt)

### 2026-12-13 · 项目资料对照与可核验交付

[阅读](read/20261213-comparison-01.html) · [校验清单](_catalog/20261213-comparison.json)

交接材料，归入产品与功能设计。编号 `20261213-comparison`。项目资料对照、原文定位和导出流程的历史需求与验收样例。

文件无观察日期，采用本机文件修改日期。历史提示词不代表已实现功能或有效授权。

- [项目资料对照与可核验交付](read/20261213-comparison-01.html) · [原件](02-产品与功能设计/2026-12-13_项目资料对照交接/Kiyori-下一轮开发提示词-项目资料对照与可核验交付.md)

### 2026-12-11 · 网页打包工具重构分析与设计交接

[阅读](read/20261211-webtoapp-01.html) · [校验清单](_catalog/20261211-webtoapp.json) · [14 条审查记录](index.html#issues?batch=20261211-webtoapp)

设计方案，归入重构与演进方案。编号 `20261211-webtoapp`。从项目入口、草稿恢复到构建与导出，保留迁移矩阵、页面设计和验收条件。

P-01 至 P-14 是原始编号。F、R、D 表示报告内部的证据类别。

- [网页打包工具完整重构分析与设计交接报告](read/20261211-webtoapp-01.html) · [原件](10-重构与演进方案/2026-12-11_网页打包重构评估/01_kiyori_refactor_analysis.md) · `5778c180d0d5a9aacc831f682e16b74b45646d3c`

### 2026-12-11 · 性能、安装包瘦身与模块生命周期

[阅读](05-性能与包体优化/2026-12-11_性能包体与生命周期/Kiyori-performance-size-audit-2026-12-11.html) · [校验清单](_catalog/20261211-perf.json) · [原始 ZIP](05-性能与包体优化/2026-12-11_性能包体与生命周期/Kiyori-performance-size-audit-2026-12-11-bundle.zip) · [16 条审查记录](index.html#issues?batch=20261211-perf)

审查报告，归入性能与包体优化。编号 `20261211-perf`。按制品拆分体积成本，记录服务、界面、日志队列和工具生命周期的缺陷路径与优化实验。

保留原始交付清单和两次制品观察。优先级区间沿用当时记录。

- [性能、包体与模块生命周期深度审计](read/20261211-perf-01.html) · [原件](05-性能与包体优化/2026-12-11_性能包体与生命周期/Kiyori-performance-size-audit-2026-12-11.txt) · `628b4a51a3af500116151a70bf41e6ac02e68aff`

### 2026-12-11 · 企业级产品审计与两轮整改复核

[阅读](read/20261211-enterprise-01.html) · [校验清单](_catalog/20261211-enterprise.json) · [74 条审查记录](index.html#issues?batch=20261211-enterprise)

审查报告，归入综合审查。编号 `20261211-enterprise`。从第一轮发现追到第二、三轮复核。包含交付记录、恢复协议与资源生命周期分析。

第一、二轮有后续复核。第三轮基于当时未提交的工作区，不能只按 HEAD 还原。

- [三轮交付记录与复核范围](read/20261211-enterprise-01.html) · [原件](01-综合审查/2026-12-11_企业级产品三轮审计/index.md)
- [第一轮 · 产品全面审计](read/20261211-enterprise-02.html) · [原件](01-综合审查/2026-12-11_企业级产品三轮审计/01_audit_report.md) · `298b3a20c34b390bcba98b07616c50de0a6d1018`
- [第二轮 · 整改复核与回归分析](read/20261211-enterprise-03.html) · [原件](01-综合审查/2026-12-11_企业级产品三轮审计/02_post_remediation_audit.md) · `97b6c0005543c8a43988a7fa2e1207ce8495489b`
- [第三轮 · 恢复协议、交付语义与资源生命周期](read/20261211-enterprise-04.html) · [原件](01-综合审查/2026-12-11_企业级产品三轮审计/03_third_round_audit.md) · `97b6c0005543c8a43988a7fa2e1207ce8495489b + 当时未提交的改动`

### 2026-11-22 · 全应用 UI 与功能统一调研

[阅读](read/20261122-ui-plan-01.html) · [校验清单](_catalog/20261122-ui-plan.json)

交接材料，归入UI与交互设计。编号 `20261122-ui-plan`。含设计系统盘点、全仓不一致热点、统一实施顺序和历史验收建议。

按文中调研日期归档。原文含交接指令，执行前需要重新确认当前任务。

- [全应用 UI 与功能统一调研](read/20261122-ui-plan-01.html) · [原件](03-UI与交互设计/2026-11-22_全应用UI统一调研与交接/ui_unification_prompt.md) · `3b86387c9`

### 2026-11-22 · 全应用 Material 设计与模块覆盖

[阅读](read/20261122-ui-matrix-01.html) · [校验清单](_catalog/20261122-ui-matrix.json)

设计方案，归入UI与交互设计。编号 `20261122-ui-matrix`。设计取舍、系统栏与阅读改版，附模块及入口覆盖、两份原始 CSV 清单。

11 月 10 日至 22 日多次更新，按矩阵末次记载日期归档。静态声明数量不能证明设备验收通过。

- [Material 设计与验收](read/20261122-ui-matrix-01.html) · [原件](03-UI与交互设计/2026-11-22_全应用设计与覆盖矩阵/01_material_design_plan.md) · `ba93f4a33c804cb063c2886cbcb6711fe271c397（11 月 11 日增量）`
- [全应用页面与模块覆盖矩阵](read/20261122-ui-matrix-02.html) · [原件](03-UI与交互设计/2026-11-22_全应用设计与覆盖矩阵/02_module_coverage.md)

### 2026-11-16 · Operit 三个版本及后续 107 项提交对照

[阅读](read/20261116-operit-decisions-01.html) · [校验清单](_catalog/20261116-operit-decisions.json)

技术调研，归入技术调研与竞品分析。编号 `20261116-operit-decisions`。版本差异、已整合事项、兼容性判断及选择依据。

- [近期版本整合与验证](read/20261116-operit-decisions-01.html) · [原件](09-技术调研与竞品分析/2026-11-16_近三版与后续提交对照/04_recent_versions_integration.md) · `81bb35844ca260ad6c2a26214a6949c60e4c2299`
- [正式版本与后续提交的采用决策](read/20261116-operit-decisions-02.html) · [原件](09-技术调研与竞品分析/2026-11-16_近三版与后续提交对照/05_versions_and_commit_decisions.md) · `81bb35844ca260ad6c2a26214a6949c60e4c2299`

### 2026-11-12 · Nightmare Mobile 源码研究与兼容方案

[阅读](read/20261112-nightmare-01.html) · [校验清单](_catalog/20261112-nightmare.json)

技术调研，归入技术调研与竞品分析。编号 `20261112-nightmare`。图片生成引擎的源码边界、宿主接线选择及兼容方案。

原文未单列观察日期，采用对应专项在索引注明的启动日期。

- [源码研究与兼容方案](read/20261112-nightmare-01.html) · [原件](09-技术调研与竞品分析/2026-11-12_Nightmare源码研究/01_source_and_architecture.md)

### 2026-11-03 · 全项目架构与质量审阅

[阅读](read/20261103-quality-01.html) · [校验清单](_catalog/20261103-quality.json)

审查报告，归入架构与代码质量。编号 `20261103-quality`。工程所有权、工具箱完整性、清理与构建检查。原记录跨至 11 月 4 日。

- [全项目架构与质量审阅](read/20261103-quality-01.html) · [原件](04-架构与代码质量/2026-11-03_全项目架构与质量审阅/26_project_quality_20261103.md) · `c0ec15bb53d3e384ea853b84e324f532b6e11ab0`

### 2026-10-27 · 本地图片生成参考研究与实施取舍

[阅读](read/20261027-anima-01.html) · [校验清单](_catalog/20261027-anima.json)

技术调研，归入技术调研与竞品分析。编号 `20261027-anima`。界面功能映射、原生制品选择和历史数据保护。

- [本地图片生成参考研究与实施取舍](read/20261027-anima-01.html) · [原件](09-技术调研与竞品分析/2026-10-27_本地图片生成参考研究/reference_research.md)

### 2026-10-18 · 视频播放器功能对照与小窗验收

[阅读](read/20261018-player-01.html) · [校验清单](_catalog/20261018-player.json)

设计方案，归入产品与功能设计。编号 `20261018-player`。源码对照、原创交互设计、错误审查、悬浮窗和大屏窗口交接。

跨轮记录，分篇按最近观察日期归档。仅保留 Kiyori 的分析和验收文稿。

- [视频播放器功能对照与界面取舍](read/20261018-player-01.html) · [原件](02-产品与功能设计/2026-10-18_播放器对照与小窗验收/22_video_player_experience.md) · `4df86870cd41b0998128f9715a5c5d4ce163052e（初始）`
- [视频自由小窗设计与验收](read/20261018-player-02.html) · [原件](02-产品与功能设计/2026-10-18_播放器对照与小窗验收/23_video_floating_window.md)

### 2026-10-10 · 首次引导与模块数据风险核查

[阅读](read/20261010-onboarding-01.html) · [校验清单](_catalog/20261010-onboarding.json)

审查报告，归入产品与功能设计。编号 `20261010-onboarding`。保存协议正文、使用场景、模块数据范围及当时尚未关闭的核查事项。

原文为工程核查记录，相关适用性以最新复核为准。

- [协议正文与模块数据风险核查](read/20261010-onboarding-01.html) · [原件](02-产品与功能设计/2026-10-10_首次引导与协议风险核查/05_legal_documents_review.md) · `9e8734bc53a34bc2b3ba406b5f2b422d78510016`

### 2026-10-09 · 仓库布局、磁盘清理与命名审计

[阅读](read/20261009-layout-01.html) · [校验清单](_catalog/20261009-layout.json)

审查报告，归入架构与代码质量。编号 `20261009-layout`。两轮盘点中的目录职责、存储归属、清理边界及恢复条件。

- [第一轮 · 目录架构与磁盘清理](read/20261009-layout-01.html) · [原件](04-架构与代码质量/2026-10-09_仓库布局与目录治理/24_repository_layout_and_cleanup.md) · `d8ce128a88ca92b657b1495e3bd0b1ff48e5f942 + 既有改动`
- [第二轮 · 目录与命名整理](read/20261009-layout-02.html) · [原件](04-架构与代码质量/2026-10-09_仓库布局与目录治理/25_repository_naming_and_cleanup.md) · `56137e9600a587db5b1176a85972e0c017e0b6e2，续轮 6984b294e7cf29a99995e7f45b5842fdc132df01`

### 2026-09-19 · Operit 适配矩阵与遗漏复核

[阅读](read/20260919-operit-compare-01.html) · [校验清单](_catalog/20260919-operit-compare.json)

技术调研，归入技术调研与竞品分析。编号 `20260919-operit-compare`。保留 +6 适配清单、v1.12.2 源码对照与对既有版本遗漏项的复查。

- [+6 适配矩阵与额外修正](read/20260919-operit-compare-01.html) · [原件](09-技术调研与竞品分析/2026-09-19_上游版本适配对照/02_plus6_delivery.md) · `934ee7978e05bce1094bae16843d20193edd944a + 当时已有工作`
- [v1.12.2 对照适配与遗漏复核](read/20260919-operit-compare-02.html) · [原件](09-技术调研与竞品分析/2026-09-19_上游版本适配对照/03_v1_12_2_integration.md) · `02a65637d17c579be579ca5d1a693fc034b87bad`

### 2026-09-14 · 上游与插件市场兼容审计

[阅读](read/20260914-market-01.html) · [校验清单](_catalog/20260914-market.json)

审查报告，归入专项问题调查。编号 `20260914-market`。对照上游版本与插件市场证据，记录 AI 与插件接口的复核边界。

原文无观察日期，按本仓该文件的 Git 首次纳入日期归档。基线来自同专项索引。

- [上游与市场兼容审计](read/20260914-market-01.html) · [原件](07-专项问题调查/2026-09-14_上游与市场兼容审计/01_upstream_and_market_audit.md) · `a7e6d0e5`

### 2026-09-14 · API 密钥首次引导静态审查

[阅读](read/20260914-api-onboarding-01.html) · [校验清单](_catalog/20260914-api-onboarding.json)

验收记录，归入测试与验收。编号 `20260914-api-onboarding`。路由、配置保存、首次引导和资源引用的历史检查边界。

原文未单列观察日期，按本仓该文件的 Git 首次纳入日期归档。

- [首次引导静态审查与交付](read/20260914-api-onboarding-01.html) · [原件](08-测试与验收/2026-09-14_API密钥引导静态审查/03_static_review_and_delivery.md)

### 2026-09-11 · Operit 九月修复审计与 Kiyori 根因完善

[阅读](read/20260911-operit-sep-01.html) · [校验清单](_catalog/20260911-operit-sep.json)

审查报告，归入专项问题调查。编号 `20260911-operit-sep`。对照上游修复、采纳范围、设备验收与恢复边界。

- [九月修复审计](read/20260911-operit-sep-01.html) · [原件](07-专项问题调查/2026-09-11_Operit九月修复审计/01_september_bugfix_audit.md) · `934ee7978e05bce1094bae16843d20193edd944a + 既有改动`

### 2026-09-11 · 办公套件测评与修复回归

[阅读](read/20260911-office-01.html) · [校验清单](_catalog/20260911-office.json) · [15 条审查记录](index.html#issues?batch=20260911-office)

验收记录，归入测试与验收。编号 `20260911-office`。办公主包、文档、表格、幻灯片与 PDF 的测试、能力边界、修复复测与遗留观察。

三份不同文稿。复测中的 D 编号沿用其引用的首轮清单，没有假设同批其他两篇就是该基线。N4 记录未覆盖范围。

- [9 月 10 日 · 办公工具逐包自测](read/20260911-office-01.html) · [原件](08-测试与验收/2026-09-11_办公套件测评与回归/01-工具自测/pasted-text.txt)
- [9 月 11 日 · Kiyori 办公套件全面测评](read/20260911-office-02.html) · [原件](08-测试与验收/2026-09-11_办公套件测评与回归/02-整体验证/pasted-text.txt)
- [9 月 11 日 · 办公套件修复回归](read/20260911-office-03.html) · [原件](08-测试与验收/2026-09-11_办公套件测评与回归/03-复测/pasted-text.txt)

### 2026-09-05 · 浏览器重复刷新、触摸回吸与 UA 生效边界

[阅读](read/20260905-browser-gestures-01.html) · [校验清单](_catalog/20260905-browser-gestures.json)

审查报告，归入专项问题调查。编号 `20260905-browser-gestures`。诊断样本范围、触摸冲突、刷新条件、页面标识与验证矩阵。

- [浏览器手势稳定性与 UA 生效](read/20260905-browser-gestures-01.html) · [原件](07-专项问题调查/2026-09-05_浏览器手势与重复刷新/21_browser_gesture_reload_ua_stability.md)

### 2026-09-05 · Bilibili 工具包深度测试

[阅读](read/20260905-bili-01.html) · [校验清单](_catalog/20260905-bili.json) · [4 条审查记录](index.html#issues?batch=20260905-bili)

验收记录，归入测试与验收。编号 `20260905-bili`。下载、解析、弹幕与产物目录的测试矩阵和回归条件。

独立编号从原文提取。单列的 P0 是优先级，保留在正文第三节。

- [Bilibili 工具包深度测试报告](read/20260905-bili-01.html) · [原件](08-测试与验收/2026-09-05_B站工具包测试/pasted-text.txt)

### 2026-09-04 · 代码运行器、终端和 Android Shell 测试

[阅读](read/20260904-terminal-test-01.html) · [校验清单](_catalog/20260904-terminal-test.json)

验收记录，归入测试与验收。编号 `20260904-terminal-test`。保留原测试人写下的环境、实际表现与当时推断。未将相关对话或命令输出一并归档。

旧附件中的报告节选，仅保留原材料第 50–87 行。日期取自当时附件。原作者推测与测试结论需结合对应版本核实。

- [代码运行器、终端和 Android Shell 测试](read/20260904-terminal-test-01.html) · [节选](08-测试与验收/2026-09-04_终端与代码运行器测评节选/原测试段落.txt)

### 2026-08-30 · UI 全量盘点与验收矩阵

[阅读](read/20260830-ui-inventory-01.html) · [校验清单](_catalog/20260830-ui-inventory.json)

审查报告，归入UI与交互设计。编号 `20260830-ui-inventory`。对照文件覆盖域、逐项检查协议与遗漏复查，保留旧版 UI 盘点。

原文明确归档为旧版检查，设备验证在当时仍待完成。

- [八月界面盘点与验收矩阵](read/20260830-ui-inventory-01.html) · [原件](03-UI与交互设计/2026-08-30_全应用界面历史盘点/01_full_inventory.md)

### 2026-08-28 · 浏览器、播放器与代理链路诊断

[阅读](read/20260828-browser-logs-01.html) · [校验清单](_catalog/20260828-browser-logs.json)

审查报告，归入专项问题调查。编号 `20260828-browser-logs`。结合现场时间线、交接标识、Android 16 关闭路径和运行时就绪状态，保存四份复核与验收记录。

以 8 月现场记录日期编排。第三份日期来自所属专项索引。诊断策略的后续变动见原文说明，未复制日志。

- [运行时诊断与菜单优化](read/20260828-browser-logs-01.html) · [原件](07-专项问题调查/2026-08-28_浏览器与播放器交接复核/16_browser_runtime_diagnostics_and_menu_optimization.md)
- [浏览器、播放器与代理交接分析](read/20260828-browser-logs-02.html) · [原件](07-专项问题调查/2026-08-28_浏览器与播放器交接复核/17_log_driven_browser_player_proxy_repair.md) · `d10c451f346eac30e63b24ee3f507897c1de1aa4`
- [Android 16 下的关闭与重复交接](read/20260828-browser-logs-03.html) · [原件](07-专项问题调查/2026-08-28_浏览器与播放器交接复核/18_android16_player_close_and_handoff_repair.md)
- [诊断噪声与运行时就绪复核](read/20260828-browser-logs-04.html) · [原件](07-专项问题调查/2026-08-28_浏览器与播放器交接复核/19_latest_log_runtime_readiness_and_diagnostic_noise.md)

### 2026-08-17 · FFmpeg 调用闪退的现场小结

[阅读](read/20260817-ffmpeg-incident-01.html) · [校验清单](_catalog/20260817-ffmpeg-incident.json)

验收记录，归入测试与验收。编号 `20260817-ffmpeg-incident`。保留原测试人写下的环境、实际表现与当时推断。未将相关对话或命令输出一并归档。

旧附件中的报告节选，仅保留原材料第 27–50 行。日期取自当时附件。原作者推测与测试结论需结合对应版本核实。

- [FFmpeg 调用闪退的现场小结](read/20260817-ffmpeg-incident-01.html) · [节选](08-测试与验收/2026-08-17_FFmpeg闪退记录节选/原测试段落.txt)

### 2026-08-17 · FFmpeg 容器与原生工具测试

[阅读](read/20260817-ffmpeg-01.html) · [校验清单](_catalog/20260817-ffmpeg.json) · [5 条审查记录](index.html#issues?batch=20260817-ffmpeg)

验收记录，归入测试与验收。编号 `20260817-ffmpeg`。Ubuntu、Android 两个环境的编解码能力、转码实验、返回码与实际故障。

包含两份独立测试记录。宿主、编译版本和测试素材不同，不能合并为同一次测量。

- [FFmpeg 全面功能测试](read/20260817-ffmpeg-01.html) · [原件](08-测试与验收/2026-08-17_FFmpeg双环境功能测试/01-双环境/pasted-text.txt)
- [Android 与 Ubuntu 复测及五项问题](read/20260817-ffmpeg-02.html) · [原件](08-测试与验收/2026-08-17_FFmpeg双环境功能测试/02-工具复测/pasted-text.txt)

### 2026-08-16 · 原生依赖 16 KB 对齐审计

[阅读](read/20260816-native-01.html) · [校验清单](_catalog/20260816-native.json)

验收记录，归入测试与验收。编号 `20260816-native`。原生库来源、页对齐、播放器与终端依赖处理的阶段验收。

多期汇编，按文中最近一组标注日期归档。

- [16 KB native 依赖审计与处理](read/20260816-native-01.html) · [原件](08-测试与验收/2026-08-16_原生库16KB对齐审计/02_native_16kb_dependencies.md)

### 2026-08-13 · 托管搜索的可行性与日志分析

[阅读](read/20260813-web-search-01.html) · [校验清单](_catalog/20260813-web-search.json)

审查报告，归入专项问题调查。编号 `20260813-web-search`。从接口约束到运行日志、现场矩阵与第七轮实施取舍，保留四份阶段分析。

8 月 11 日至 13 日四份分析。仅含成文材料，原始运行日志未入库。

- [官方合同与可行性](read/20260813-web-search-01.html) · [原件](07-专项问题调查/2026-08-13_托管搜索日志分析与复核/01_official_contract_and_feasibility.md)
- [日志深度分析](read/20260813-web-search-02.html) · [原件](07-专项问题调查/2026-08-13_托管搜索日志分析与复核/06_log_deep_analysis_20260812.md)
- [优化调查与证据基线](read/20260813-web-search-03.html) · [原件](07-专项问题调查/2026-08-13_托管搜索日志分析与复核/08_20260813_readonly_analysis_checkpoint.md) · `180db686aaeedfa301b3c8a31057ee4940d58649`
- [现场矩阵深度分析与实施计划](read/20260813-web-search-04.html) · [原件](07-专项问题调查/2026-08-13_托管搜索日志分析与复核/10_20260813_field_matrix_deep_analysis_and_revision_7_plan.md)

### 2026-07-29 · 全量 UI 与功能逻辑链路审计

[阅读](read/20260729-ui-audit-01.html) · [校验清单](_catalog/20260729-ui-audit.json)

审查报告，归入UI与交互设计。编号 `20260729-ui-audit`。视觉设计、页面覆盖、功能链路和分阶段验收记录。

档案中的 verification_pending 为当时状态。

- [审计目标与当时结论](read/20260729-ui-audit-01.html) · [原件](03-UI与交互设计/2026-07-29_全量UI与功能链路审计/index.md) · `c036a03e`
- [UI 覆盖矩阵与设计规则](read/20260729-ui-audit-02.html) · [原件](03-UI与交互设计/2026-07-29_全量UI与功能链路审计/01_ui_inventory_and_design.md) · `c036a03e`
- [功能逻辑链路矩阵](read/20260729-ui-audit-03.html) · [原件](03-UI与交互设计/2026-07-29_全量UI与功能链路审计/02_function_chain_inventory.md) · `c036a03e`
- [实施阶段与验证门禁](read/20260729-ui-audit-04.html) · [原件](03-UI与交互设计/2026-07-29_全量UI与功能链路审计/03_implementation_and_validation.md) · `c036a03e`

### 2026-07-24 · 品牌与设备路径残留审计

[阅读](read/20260724-branding-01.html) · [校验清单](_catalog/20260724-branding.json)

验收记录，归入测试与验收。编号 `20260724-branding`。页面品牌、设备存储路径、兼容标识与构建产物核验记录。

按原始构建验收日期，代码起点取自所属专项索引。

- [残留审计与构建验收](read/20260724-branding-01.html) · [原件](08-测试与验收/2026-07-24_品牌与设备路径验收/03_validation.md) · `c1947b1fea58b3ce47a4b0637bdf1c0cec66ba47`

### 2026-07-07 · AI 浏览器播放诊断与时间线

[阅读](read/20260707-player-logs-01.html) · [校验清单](_catalog/20260707-player-logs.json)

审查报告，归入专项问题调查。编号 `20260707-player-logs`。从系统侧事件重建播放会话，区分网络、视频内核与日志缺口。

无完整观察日期，按附件留存日期编排。保留当时假设，不附原始日志。

- [AI Browser 日志深度分析与建议](read/20260707-player-logs-01.html) · [原件](07-专项问题调查/2026-07-07_浏览器与播放时间线/pasted-text.txt)

### 2026-03-17 · MNN 工具调用研究

[阅读](read/20260317-mnn-01.html) · [校验清单](_catalog/20260317-mnn.json)

技术调研，归入技术调研与竞品分析。编号 `20260317-mnn`。本地模型工具调用的能力边界、实现层次与候选方案。

日期取文中更新时间。

- [MNN Tool Call 调研记录](read/20260317-mnn-01.html) · [原件](09-技术调研与竞品分析/2026-03-17_MNN工具调用研究/mnn_toolcall_research.md)
