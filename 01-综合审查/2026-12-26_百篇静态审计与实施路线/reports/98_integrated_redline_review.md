---
id: "98"
wave: 15
title: "增量方案红线复核及百篇实施约束"
category: "跨域可靠性与百篇总验收"
scope: ["work/full-audit-2026-12-26/reports/", "work/20261226-blueprint-*", "apps/android/", "libraries/", "tools/", "crates/", "extensions/", "docs/doc-src/", ".github/workflows/", "ci/"]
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
  p2: 4
verification_pending_items: 5
---

# 98 增量方案红线复核及百篇实施约束

**给第 100 篇的结论**　保留第 50 篇原 W 的逐文件边界，四处 W036 用途按 Android 工作流纠正，五张上游单继续撤写。新增方案 700 个完整路径中，42 个被多篇提及，77 个命中旧文件表，交集 14 个。逐项查下方“增量文件裁决”，不可直接把 700 减 77 当作新增写集。给第 99 篇保留原验证键，补齐同包定位、同名冲突与实际执行证据。

[逐篇复核](#逐篇复核) · [旧篇交点](#旧篇交点) · [补测定位](#补测定位) · [增量文件裁决](#增量文件裁决) · [交接工单](#5-分阶段打磨与重构方案) · [验收](#8-后续实测与-verification_pending-清单) · [源码](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

两仓 main 同头部，产品工作树干净，报告库有本轮未跟踪交接包。产品 13,587 条 git ls-files 记录，终端仅父仓 gitlink。只读 PowerShell 文本、rg 和 Git，未运行项目或报告工具、构建、测试、Lint、联网、安装、提交或推送。本篇只交派发限制，所有文件责任均指将来获准后的唯一接收方。没有批准产品变更、清理、升级或新增功能。

按[总索引](../00_MASTER_INDEX.md)及 [46](46_synthesis_dedup_and_conflict_resolution.md) 136–565 的 371 组、[47](47_synthesis_priority_roadmap_and_roi_matrix.md) 106–150 的分期、[48](48_synthesis_redlines_and_compatibility_audit.md) 153–213、223–232 的否决条件、[49](49_synthesis_automated_guards_and_test_matrix.md) 29–34、939–947 的验证口径和[50](50_synthesis_execution_work_orders.md) 558–1389、1392–1440 的唯一写表逐项复核。[96](96_integrated_findings_register.md) 40–43、177–911、953–1006 的 739 F → 735 组及 112 F 涉及旧 47 文件、30 单是位置交点。本文改查施工章节，原组及优先级均不变。P2 未列入 50 的仍是候选。

1. 在报告库根 `work/full-audit-2026-12-26/reports/` 逐篇按二级标题截取第 5、6 章。动作语义按文件列、委托句和后续强制更正判断。留存说明、协作、回滚、测试及反证路径以便复查。表中“篇.行”回查逐篇表同名文件，行号均为原文 1 起算，@ 后为第 50 篇文件表行。旧篇附录追加不移动原章节。
2. 取产品根 apps、libraries、tools、crates、extensions、buildSrc、config、docs、ci、.github、gradle 下带扩展名的完整路径，去行号、折叠分隔符，按 Git 真实大小写核对源集和模块，同名异目录不合并。每篇每路径一次；在行号列仍保留重复位置。51–95 对照完整路径得 786 对、700 个不同路径。51/52 的短名导航器与其测试归 51-E，52 的画布归 52-B。64:128 的三个消息短名回交 63-C/D，93 的词条与测试回交 36-A。这些短名不重复加进 786。
3. 01–45 另展开 01 的 T/U/B/C，02 的 R/T，10 编号，11/12 限定符，25 序号，36 的 S/T/A/H/H5/M，42 的十组三件，45 的 D 文件键，补 06、13 第 7 章及 14、34 同包。39 的 5.2 只取源列，5.3 不配写权，5.4 取首源作保守交点，先按行内性质否决上游与只读项。37 的类别、未命名单元、目录和生成 dist 范围不展开成授权。多目标短名缺精确路径不推测，重新裁决前冻结。对照 50 的 796 个唯一路径，原 516 现有、25 现有生成、254 拟增、1 拟生成分开处理。
4. 加入零散别名后旧侧显式检索集 1,154 个不同路径，含证据与提案。137 个跨旧篇，113 个命中旧 W，余 24 个冻结或撤销。旧侧显式集与新 700 交 88，其中 67 也命中旧 W。另有 10 个增量提及路径仅经 50 命中旧 W。此为逐文件排查的索引范围，未声称所有历史目录、反射消费者、同包无名设计都有可执行清单。每次施工仍须重核候选树、生成输入和未跟踪文件。

## 2. 现状量化画像与热点分布

| 51–95 分母 | 文件 | 处置 |
| --- | ---: | --- |
| apps/android | 461 | 先按源集和完整包名分组，兼容入口单独检查 |
| libraries/reader | 200 | 阅读源集内合并，不引入 app |
| libraries 其余 | 14 | Nightmare 8，DragonBones 3，MMD 2，FBX 1 |
| extensions | 12 | 办公 11、类型声明 1，镜像只再生 |
| tools、crates、docs | 13 | 工具 8、Rust 3、契约 2，同名按上下文区分 |
| 总计 | 700 | 已跟踪 494，其中 42 复现、452 单篇。206 条未跟踪且本地未见，均是单篇完整路径 |

206 项含 Android 测试源集 189、市场资源 8、自有主源 Kotlin 7、办公测试 2。旧表 77 条分属 38 单，含两条原拟建。全表有 21 条纯只读、21 条只把本次样本交原单核验，另标 13 条旧 W 待补登，后者为本次明确转交既有 W 的增补建议，含现有测试脚本；其他无 W 文件仍逐条待签，不能按减法授予批量权限。按篇号去重后，ChatHistoryDelegate、AIMessageManager、ChatViewModel、ToolResponseBudget、ConversationMarkupManager 和 ConversationInputProjection 各涉及 6 篇。前两者分别有 8 处和 7 处引用，其余四者各 6 处。高频只反映交接数量。

### 逐篇复核

90/90 行。第 4 列先列本篇检索文件数，再列相交 W，含仅读引用；G 范围依据 96 主表逐键回联。判定按篇内最需先处理的条件归类，75 串行、6 候选、4 限用、5 撤销。撤销仅指明示的旧切口，其余按行内条件和第 6 章办理。每行仍需原 F/V 的全部判据。

| 编号 | 报告及原节行段 | 原工单 · 主组 | 文件数 · 旧 W | 判定 | 条件、强制调整及验收点 |
| --- | --- | --- | --- | --- | --- |
| 01 | [01_gradle_build_kapt_dependency.md](01_gradle_build_kapt_dependency.md) §5 132-167 / §6 168-177 | A–G · G001–G009 | 46 · W001 W005 W008 W024 W025 W090 | 串行 | W008 先核生成任务及五个输出，W024 原 kapt 对照后才排 W090，F 不改 ObjectBox。 |
| 02 | [02_unit_test_parallelism_and_mapping.md](02_unit_test_parallelism_and_mapping.md) §5 195-217 / §6 218-229 | 02-A–H · G010–G018 | 26 · W003 W009 W025 W035 W062 W090 | 串行 | R/T 按第二章展开，选测器交 W003，阅读 Gradle 交 W025，CI 接线交 W001，漏套或零执行即停止。 |
| 03 | [03_multiprocess_cold_start_and_init.md](03_multiprocess_cold_start_and_init.md) §5 166-186 / §6 187-197 | 03-A–H · G019–G026 | 29 · W010 W019 W023 W024 W041 W043 | 串行 | W023 统一 Application 早期分流，隔离 UID 与普通子进程分验，恢复拒绝不得打开偏好。 |
| 04 | [04_cross_process_fusion_and_chrome_sync.md](04_cross_process_fusion_and_chrome_sync.md) §5 110-131 / §6 132-144 | 04-A–G · G020、G027–G032 | 27 · W015 W023 W035 W042 W077 | 串行 | W023 发同代外观，W042 只接播放投影，故障救援不得唤回主进程取默认值。 |
| 05 | [05_multiprocess_ipc_storage_and_leases.md](05_multiprocess_ipc_storage_and_leases.md) §5 134-161 / §6 162-171 | 05-A–I · G019、G033–G042 | 25 · W022 W023 W028 W041 W043 W044 W045 W046 W047 W061 | 串行 | W022/023 先静默后换代，连接死亡只归还本租约，W041 的播放器交接另验。 |
| 06 | [06_dsh_go_ui_coverage_gaps.md](06_dsh_go_ui_coverage_gaps.md) §5 106-119 / §6 120-129 | A–G · G043–G049 | 25 · W019 W023 W038 W077 W080 | 串行 | B 并 93-A，E 并 17，权限分组、冷读失败和旧快照各验。第 7 章测试按下表拆。 |
| 07 | [07_design_tokens_liquidglass_and_contrast.md](07_design_tokens_liquidglass_and_contrast.md) §5 107-119 / §6 120-128 | A–F · G050–G055 | 17 · W073 W082 W085 | 串行 | W085 统一消息气泡，W073 阅读投影，A 图共用脚手架先行，窄屏对比不改变回调。 |
| 08 | [08_edge_to_edge_insets_and_deprecated_apis.md](08_edge_to_edge_insets_and_deprecated_apis.md) §5 117-146 / §6 147-156 | A–I · G056–G063 | 26 · W015 W051 W052 W055 W070 W072 W079 W089 | 串行 | W052 持聊天窗口、W072 持阅读控制，核 IME 与已消费边距，Nightmare 仅自有适配。 |
| 09 | [09_predictive_back_and_back_arbitration.md](09_predictive_back_and_back_arbitration.md) §5 131-164 / §6 165-174 | A–G · G064–G070 | 37 · W008 W019 W024 W025 W028 W052 W074 W078 W089 W090 | 撤销 | E 六处上游撤写。W028 核来源和可用回执，Gecko 请求归属不明阻断，其他窗口分验。 |
| 10 | [10_adaptive_layout_foldable_font_and_rtl.md](10_adaptive_layout_foldable_font_and_rtl.md) §5 110-124 / §6 125-134 | A1–A8 · G071–G080 | 19 · W079 W080 W081 W082 W083 | 串行 | W079/080/081/082/083 按文件接管，A5、A8 测试另挂起，折痕观测先保留双边界。 |
| 11 | [11_accessibility_talkback_and_touch_targets.md](11_accessibility_talkback_and_touch_targets.md) §5 110-126 / §6 127-136 | R、A–I · G081–G088 | 29 · W074 W081 W084 | 串行 | R 的两模块资源分给 W084、W074，抽屉接 61C，虚拟屏语义与 18 生命周期同批。 |
| 12 | [12_error_empty_loading_and_permission_ux.md](12_error_empty_loading_and_permission_ux.md) §5 124-143 / §6 144-153 | A–G · G089–G096 | 71 · W030 W037 W039 W047 | 串行 | D 的数据端交 W030/61A，详情由 W039 收。C 包导入交 W039，按副作用是否提交区分失败。 |
| 13 | [13_audio_focus_mediasession_haptics_and_motion.md](13_audio_focus_mediasession_haptics_and_motion.md) §5 126-140 / §6 141-150 | A–H · G097–G104 | 29 · W012 W023 W042 W049 W050 W070 W072 | 串行 | W042 持视频焦点，W050 持队列，与 87 分验失焦、手动暂停和代际。动效测试分开。 |
| 14 | [14_compose_recomposition_and_stability.md](14_compose_recomposition_and_stability.md) §5 591-616 / §6 617-627 | A–H · G105–G112 | 18 · W074 W082 W083 W085 | 串行 | G 先固定来源再接 94-B，D 交 W085，时间轴与 10-A7 共文件。只测重排不代表窗口恢复。 |
| 15 | [15_compose_lifecycle_flow_collection.md](15_compose_lifecycle_flow_collection.md) §5 104-136 / §6 137-148 | 15A–F · G113–G118 | 11 · W052 | 串行 | W052 控聊天可见期。一次性提示、安装或服务任务不套可重建 UI 的停收规则。 |
| 16 | [16_structured_concurrency_and_cancellation.md](16_structured_concurrency_and_cancellation.md) §5 124-144 / §6 145-155 | 16-A–F · G119–G124 | 19 · W028 W048 W051 W055 | 串行 | W048/051/055 查任务作用域与取消传播，工坊生成接 W028，停止后不允许迟到发布。 |
| 17 | [17_main_thread_io_runblocking_and_anr.md](17_main_thread_io_runblocking_and_anr.md) §5 230-259 / §6 260-268 | A–K · G125–G134 | 36 · W024 W028 W039 W049 W053 W054 W055 W056 | 串行 | W053 打印与 90 同候选，I 的代理初始化交 89-A，禁止因移线程更改提交次序。 |
| 18 | [18_memory_leaks_bitmaps_and_trim_memory.md](18_memory_leaks_bitmaps_and_trim_memory.md) §5 228-247 / §6 248-256 | 18A–I · G135–G142 | 32 · W012 W023 W051 W055 W056 W057 W058 W059 W082 | 串行 | W057 解码上限与 63-B 合入，W059 管 JS 租约，缓存和应用 trim 先验证唯一转发。 |
| 19 | [19_process_death_and_state_restoration.md](19_process_death_and_state_restoration.md) §5 140-162 / §6 163-172 | 19-A–J · G143–G151 | 28 · W006 W020 W026 W036 W052 W075 W078 W086 | 串行 | W036 保持节点编辑恢复，W052 只接会话状态，61C 接历史选择，恢复不得自动提交。 |
| 20 | [20_battery_wakelock_fgs_and_broadcast_compliance.md](20_battery_wakelock_fgs_and_broadcast_compliance.md) §5 192-216 / §6 217-228 | A–G · G152–G160 | 21 · W028 W050 W051 W072 | 撤销 | F 七处上游撤写。W028 核服务提升及停止，旧回合不能释放新锁，实际 FGS 另验。 |
| 21 | [21_room_schema_indices_and_migrations.md](21_room_schema_indices_and_migrations.md) §5 164-186 / §6 187-197 | A–H · G161–G168 | 31 · W024 W025 W028 W030 | 撤销 | E 三处上游撤写，分类解绑与删除同一事务仅作判据。W024 在 W090 前留 schema 37。 |
| 22 | [22_objectbox_and_questionbank_sqlite_audit.md](22_objectbox_and_questionbank_sqlite_audit.md) §5 97-119 / §6 120-128 | A–F · G169–G177 | 15 · W011 W019 W026 W027 | 串行 | W026 控对象租约及记忆写，W027 题库双库同代。不得动 UID 或以重建替代历史恢复。 |
| 23 | [23_backup_restore_recovery_and_cred_isolation.md](23_backup_restore_recovery_and_cred_isolation.md) §5 119-145 / §6 146-155 | 23-A–H · G178–G184 | 26 · W018 W019 W022 W026 W027 W034 | 串行 | W022 排他与原日记、W018 同步、W034 导出分责，停写失败保留现场，凭据不进包。 |
| 24 | [24_disk_cache_temp_files_and_storage_quota.md](24_disk_cache_temp_files_and_storage_quota.md) §5 1134-1154 / §6 1155-1164 | 24-A–G · G185–G191 | 21 · W023 W031 W032 | 串行 | W031 管 Web 上传租期。先查持有、链接、根目录与可再生性，不能按后缀删目录。 |
| 25 | [25_okhttp_pooling_and_proxy_consistency.md](25_okhttp_pooling_and_proxy_consistency.md) §5 205-232 / §6 233-242 | T25-A–I · G192–G198 | 35 · W002 W007 W011 W012 W028 | 撤销 | A 五处上游撤写，七个关闭点仍验。W011 网络与 W012 文件消费分别核取消、代理。 |
| 26 | [26_apk_size_assets_native_and_ondemand_audit.md](26_apk_size_assets_native_and_ondemand_audit.md) §5 130-158 / §6 159-168 | 26-A–E · G199–G205 | 13 · W024 W028 W091 | 撤销 | D 三处上游撤写。E 两图仅另案隔离对照，W091 不据样本删除或强制在线。 |
| 27 | [27_r8_proguard_keep_rules_and_dead_deps.md](27_r8_proguard_keep_rules_and_dead_deps.md) §5 145-171 / §6 172-180 | A–H · G206–G212 | 24 · W008 W024 W025 W071 | 串行 | W008/024/025 各收构建配置。原生 ABI、反射与兼容签名须按变体验，P2 未列不改。 |
| 28 | [28_ai_chat_execution_streaming_and_engines_audit.md](28_ai_chat_execution_streaming_and_engines_audit.md) §5 123-143 / §6 144-152 | 28-A–E · G213–G218 | 21 · W019 W020 W029 | 串行 | W020 收终态、W029 引擎装配，28-A 持集成夹具。先 Room 确认再发投影，未知不重试。 |
| 29 | [29_subagent_workspace_plan_and_audit_trail.md](29_subagent_workspace_plan_and_audit_trail.md) §5 100-118 / §6 119-129 | 29A–E · G219–G224 | 15 · W020 W024 W030 W084 | 串行 | W030 接成员协调与审计，W084 接变更页。69 只提交进入次数断言，审批等待单验。 |
| 30 | [30_browser_webview_downloader_and_adblock_audit.md](30_browser_webview_downloader_and_adblock_audit.md) §5 99-117 / §6 118-128 | 30-A–D · G225–G231 | 11 · W002 W032 W060 | 串行 | W032 管下载，W060 管工作区，浏览器仍为共享实例。脚本重载与书签不接管会话。 |
| 31 | [31_media_player_music_editor_and_studio_audit.md](31_media_player_music_editor_and_studio_audit.md) §5 135-156 / §6 157-168 | 31-A–G · G232–G241 | 24 · W034 W035 W042 W044 W057 | 串行 | W042 持播放及 Surface，W034/035 持草稿与导出，音乐和字幕按会话代联验。 |
| 32 | [32_files_docs_qbank_weather_stt_perfmon_audit.md](32_files_docs_qbank_weather_stt_perfmon_audit.md) §5 114-142 / §6 143-152 | A–J · G242–G252 | 26 · W027 W033 W037 W047 W053 W061 | 串行 | W053 只由文档负责人持有，W027/037 分别验题库与天气。STT 失败保留原文。 |
| 33 | [33_accounts_entitlements_screen_control_anime_audit.md](33_accounts_entitlements_screen_control_anime_audit.md) §5 92-116 / §6 117-126 | T33-A–F · G253–G261 | 24 · W004 W062 W063 | 串行 | T33-F 的 BangumiApi 仍为原候选，86 仅读。账号、权益与控屏禁止跨代借权。 |
| 34 | [34_null_safety_exceptions_and_date_locale_audit.md](34_null_safety_exceptions_and_date_locale_audit.md) §5 5101-5118 / §6 5119-5130 | T34-01–09 · G262–G270 | 23 · W011 W022 W025 W028 W036 | 串行 | 01 并 W036，03 并 W011，09 只交 W028 评审。同包测试按声明推导，见补表。 |
| 35 | [35_security_components_crypto_and_log_redaction.md](35_security_components_crypto_and_log_redaction.md) §5 125-139 / §6 140-149 | 01–08 · G271–G278 | 23 · W007 W010 W015 W055 W078 | 串行 | W010 合旧 B 日志，W015 收清单断言。仅合成样本验证脱敏与拒绝，保留原组件协议。 |
| 36 | [36_i18n_hardcoded_strings_and_locale_parity.md](36_i18n_hardcoded_strings_and_locale_parity.md) §5 622-642 / §6 643-653 | 36-A–H · G279–G286 | 70 · W075 W079 W087 | 串行 | A 及测试交 W087 供 93 取证，E 交 W075，G 的输入条从 W079 取差量裁决，未列资源冻结。 |
| 37 | [37_lint_baseline_702_triage_and_burn_down.md](37_lint_baseline_702_triage_and_burn_down.md) §5 137-184 / §6 185-195 | G、B 至 K 各行 · G287–G295 | 43 · W001 W005 W015 W024 W051 W079 W085 | 限用 | W015 先核实例，旧 XML 路径、示例与数字仅作证。不得批量删基线或覆盖 74、91、92。 |
| 38 | [38_dead_code_dead_pages_and_junk_files_triage.md](38_dead_code_dead_pages_and_junk_files_triage.md) §5 142-160 / §6 161-170 | 38-A–E · G296–G301 | 12 · W003 W091 | 限用 | W003/091 只收守卫和分类证据。B 的旧 49 项另核，新增可直接删为零。 |
| 39 | [39_architecture_boundaries_and_monolith_splitting.md](39_architecture_boundaries_and_monolith_splitting.md) §5 89-359 / §6 360-370 | 5.1、5.4 · G302–G309 | 97 · W012 W020 W022 W023 W026 W027 W029 W030 W031 W032 W039 W048 W052 W057 W060 W072 W078 W079 W087 W088 W089 | 限用 | W088/089 按列名拆。A5r 与契约快照不能批量转写，M 表的来源设计不派发。 |
| 40 | [40_rust_crates_safety_clippy_and_ffi_audit.md](40_rust_crates_safety_clippy_and_ffi_audit.md) §5 153-174 / §6 175-183 | PR40-A–H · G310–G317 | 25 · W001 W064 | 串行 | PR40-C 与 92 同写 Rust 实现和测试，D 保留 Kotlin 入口，W064 单持 JNI 契约。 |
| 41 | [41_cpp_native_libs_jni_and_16kb_audit.md](41_cpp_native_libs_jni_and_16kb_audit.md) §5 117-148 / §6 149-157 | A–K · G318–G326 | 36 · W010 W014 W024 W065 W066 W067 W068 W069 | 串行 | H 转 W069 接 83-C，I 保留 FBX 边界，ABI、ZIP、ELF 分证，不改 native 描述符。 |
| 42 | [42_extensions_js_ts_ecosystem_audit.md](42_extensions_js_ts_ecosystem_audit.md) §5 187-208 / §6 209-218 | 甲至辛 · G327–G333 | 54 · W001 W005 W016 | 串行 | W005 持同步器及镜像规则，79-D 只交本源及编译差异。正式与测试目的根分离。 |
| 43 | [43_webchat_and_companion_runtimes_audit.md](43_webchat_and_companion_runtimes_audit.md) §5 112-133 / §6 134-143 | 43-A–I · G121、G334–G344 | 36 · W017 W021 W040 W045 W048 | 串行 | W017/021/040 分配套端核原身份和协议。设备与服务结果分验，独立构建输入不替换。 |
| 44 | [44_ci_governance_and_contract_guard_blueprint.md](44_ci_governance_and_contract_guard_blueprint.md) §5 149-178 / §6 179-188 | 44-A–I · G345–G354 | 28 · W001 W003 W005 W013 W014 | 串行 | W001 核可信触发、终端准备和上传授权，W003 接选测器，禁止候选自证。 |
| 45 | [45_markdown_docs_drift_and_todo_governance.md](45_markdown_docs_drift_and_todo_governance.md) §5 329-348 / §6 349-359 | PR45-A–F、PR40 · G315、G355–G371 | 41 · W019 W028 W064 | 串行 | D 号回查权威文档，W019 与 C 合，Rust 边界归 W064。双语 README 和历史冻结。 |
| 51 | [51_reader_pagination_semantic_offsets.md](51_reader_pagination_semantic_offsets.md) §5 148-183 / §6 184-195 | 51-A–F · G372–G378 | 15 · W072 | 串行 | W072 接 F 与待定位，E 的导航器由 52 只读，原文不一致拒绝伪命中。 |
| 52 | [52_reader_page_turn_state.md](52_reader_page_turn_state.md) §5 93-110 / §6 111-119 | 52-A–C · G379–G382 | 10 · W072 W073 | 串行 | 画布独占手势，W072/073 控控制器和路由。换窗中断、双页及两渲染器分验。 |
| 53 | [53_reader_local_import_formats.md](53_reader_local_import_formats.md) §5 127-159 / §6 160-168 | 53-A–F · G383–G393 | 31 · W010 W025 | 串行 | A 独持 BookHelp，F 持装载，W025 只合原书库。原件未确认前禁刷新缓存。 |
| 54 | [54_reader_rule_extraction.md](54_reader_rule_extraction.md) §5 123-151 / §6 152-162 | 54-A–D · G394–G401 | 8 · — | 候选 | 四个规则读端分验链式处理、目录和分页闭合。解析失败不得冒充缺页或空正文。 |
| 55 | [55_reader_offline_queue.md](55_reader_offline_queue.md) §5 118-137 / §6 138-146 | 55-A–F · G402–G411 | 28 · W025 W055 | 串行 | C 由 W055 收，文件提交交 53-A，书架委托 W025。停后旧下载不得补交。 |
| 56 | [56_reader_webdav_progress.md](56_reader_webdav_progress.md) §5 101-133 / §6 134-142 | 56-A–D · G412–G421 | 25 · W025 W055 W072 W073 | 串行 | 进度确认与 DAV 配置同代，正文、漫画、朗读分别交 53-F、58-A、60-C，ETag 未明不覆盖。 |
| 57 | [57_reader_rss_subscriptions.md](57_reader_rss_subscriptions.md) §5 110-149 / §6 150-160 | 57-A–G · G422–G432 | 31 · W074 | 串行 | 主路由只交 W074。播放器进度只读对照，DAO 余下调用未清前不收窄整行更新。 |
| 58 | [58_reader_manga_session.md](58_reader_manga_session.md) §5 103-124 / §6 125-135 | 58-A–E · G433–G442 | 20 · — | 串行 | A 接 56 进度，BookHelp 仅读。显式书源不匹配即停，视口与章节按本代提交。 |
| 59 | [59_reader_manga_translation.md](59_reader_manga_translation.md) §5 94-117 / §6 118-127 | 59-A–E · G443–G450 | 19 · — | 候选 | 几何和结果版本同验，云配置与公开协议只读，过期任务不能覆盖人工编辑。 |
| 60 | [60_reader_cast_speech_segments.md](60_reader_cast_speech_segments.md) §5 93-126 / §6 127-137 | 60-A–G · G451–G461 | 25 · W049 W055 | 串行 | 选型交 W049，HTTP 和相应夹具交 W055。快照、区段、缓存与中转分别确认。 |
| 61 | [61_chat_archive_lifecycle.md](61_chat_archive_lifecycle.md) §5 89-119 / §6 120-129 | 61A–D · G462–G469 | 16 · W030 W052 | 串行 | W030 持导入、删除与计数，W052 持 VM，61C 合旧抽屉，内部删除透传只交 63-C。 |
| 62 | [62_multimodal_attachment_binding.md](62_multimodal_attachment_binding.md) §5 115-141 / §6 142-152 | 62-A–G · G470–G476 | 23 · W020 W031 W052 W085 | 串行 | 普通路径交 W020，群与历史只交 63-C，装配只交 63-D。准备失败零派发，通配不得代证。 |
| 63 | [63_persona_prompt_activation.md](63_persona_prompt_activation.md) §5 118-159 / §6 160-169 | 63-A–D · G477–G486 | 21 · W020 W030 W031 W052 W057 | 串行 | W057/W031/W052 仅各自入口。C 等待改绑，D 核最终请求的同代人设，兼容服务冻结。 |
| 64 | [64_provider_quota_scheduling.md](64_provider_quota_scheduling.md) §5 99-129 / §6 130-141 | 64-A–F · G487–G494 | 17 · — | 串行 | A 持限流装饰器，65 仅读计费语义。取消和排队分验，不创建第二套调度器。 |
| 65 | [65_usage_cost_reconciliation.md](65_usage_cost_reconciliation.md) §5 118-147 / §6 148-158 | 65A–D · G495–G502 | 13 · — | 串行 | 65A 持 ToolPkg 计量，73 交断言；历史价格缺省和零价分列，ApiPreferences 不写。 |
| 66 | [66_hosted_search_provenance.md](66_hosted_search_provenance.md) §5 84-105 / §6 106-114 | 66-A–C · G503–G510 | 16 · W015 | 串行 | C 持预算与标记，执行交 69-A，历史交 63-D，UI 差量给 W015。压缩后仍核工具对应。 |
| 67 | [67_memory_rebuild_autosave.md](67_memory_rebuild_autosave.md) §5 86-115 / §6 116-125 | 67-A–D · G511–G521 | 15 · W023 W026 W030 | 串行 | W026 收持久化，61D 接分母，63-C 核触发。缓存外勾选仍须对账，不重派严格读。 |
| 68 | [68_memory_retrieval_ranking.md](68_memory_retrieval_ranking.md) §5 100-121 / §6 122-131 | 68-A–C · G522–G529 | 7 · W026 | 串行 | W026 统一合仓储和查询，评分与游标分测。不得为排序更改持久向量身份。 |
| 69 | [69_tool_invocation_ledger.md](69_tool_invocation_ledger.md) §5 109-137 / §6 138-146 | 69-A–E · G530–G534 | 15 · W030 | 串行 | 69-A 持执行账本，66-C 经配对接口交付，W030 核实际进入。拒绝与复用不加执行次数。 |
| 70 | [70_conversation_compaction.md](70_conversation_compaction.md) §5 87-106 / §6 107-115 | 70-A–E · G535–G542 | 19 · W022 W029 W030 W088 | 串行 | A/B/C 自持测试，生产分别交 61A、63-C、63-D。D 持输入投影，W088 只收手动接线。 |
| 71 | [71_workflow_dag_schedule.md](71_workflow_dag_schedule.md) §5 108-143 / §6 144-152 | 71-A–E · G543–G550 | 12 · W036 | 串行 | W036 原六文件仅前三项接本次生产差量。D 负责执行，E 依赖对账；拒绝错误重复计划。 |
| 72 | [72_toolpkg_registry_reload.md](72_toolpkg_registry_reload.md) §5 97-120 / §6 121-129 | 72-A–E · G551–G558 | 12 · W039 W088 | 串行 | C 持门面快照，W039/088 只合各自入口。撤旧与发布同代，保留原能力解析。 |
| 73 | [73_toolpkg_hook_delivery.md](73_toolpkg_hook_delivery.md) §5 99-126 / §6 127-136 | 73-A–G · G559–G566 | 29 · W039 W052 W054 W059 | 串行 | 共用截止交 72-C、W039、W059、W054 等。取消向上传递，旧钩子不发布或重发。 |
| 74 | [74_mcp_session_state.md](74_mcp_session_state.md) §5 92-111 / §6 112-120 | 74-A–D · G567–G573 | 14 · W002 W039 | 串行 | A 与 37 的部署路径合审，W002 负责启动，W039 负责注册。旧 MCP 会话不得复活。 |
| 75 | [75_market_install_consistency.md](75_market_install_consistency.md) §5 86-106 / §6 107-116 | 75-A–G · G574–G580 | 30 · W019 W039 | 串行 | W039 独持包管理，W019 收契约。下载与安装部分成功分列，刷新失败不再次安装。 |
| 76 | [76_workspace_editor_integrity.md](76_workspace_editor_integrity.md) §5 69-87 / §6 88-96 | 76-A–E · G581–G589 | 16 · W019 W060 W084 | 串行 | D 只维护兼容备份内部，W060 保留 WorkspaceManager，W084 消费差量。摘要不符禁恢复。 |
| 77 | [77_userscript_lifecycle.md](77_userscript_lifecycle.md) §5 91-119 / §6 120-128 | 77-A–E · G590–G595 | 13 · W012 | 串行 | W012 合脚本运行时，页签销毁先撤订阅，旧标签不能写到新会话。 |
| 78 | [78_browser_bookmarks_merge.md](78_browser_bookmarks_merge.md) §5 101-116 / §6 117-125 | 78-A–C · G596–G600 | 7 · — | 候选 | 抽屉定位不授旧 W，按书签存储、传输、页面三方分工。导入歧义保留原件。 |
| 79 | [79_office_extension_contract.md](79_office_extension_contract.md) §5 92-115 / §6 116-125 | 79-A–I · G601–G610 | 15 · — | 串行 | D 源和镜像同批，W005 收打包断言。部分交付、页码和原件分别回读，不自动重搬。 |
| 80 | [80_external_chat_job_settlement.md](80_external_chat_job_settlement.md) §5 91-118 / §6 119-128 | 80-A–C · G611–G616 | 6 · — | 候选 | 异步任务、HTTP 和聊天工具分开，63-C 准入只联验。客户端超时不等于未提交。 |
| 81 | [81_local_model_transfer.md](81_local_model_transfer.md) §5 83-113 / §6 114-122 | 81-A–G · G617–G626 | 17 · W023 W070 | 限用 | A–C 仅三项隔离测试，W023/W070 收原样断言。D–G 限自有文件，原版修订另审。 |
| 82 | [82_anima_canvas_runtime.md](82_anima_canvas_runtime.md) §5 82-100 / §6 101-108 | 82-A–D · G627–G630 | 12 · W028 W070 | 串行 | W070 只合允许适配，缺少测试写权须补。C/D 限旧画布与独立原生工具，禁接回原执行器。 |
| 83 | [83_avatar_renderer_lifecycle.md](83_avatar_renderer_lifecycle.md) §5 79-98 / §6 99-107 | 83-A–F · G631–G638 | 34 · W069 | 串行 | W069 统一龙骨绑定，D 持 MmdRenderer，E 交动作，浮窗页面与 88 合。回调按模型代核。 |
| 84 | [84_music_library_roundtrip.md](84_music_library_roundtrip.md) §5 92-114 / §6 115-123 | 84-A–D · G639–G645 | 16 · — | 候选 | 音乐库同一写者核重复项、备份与再导入，元数据不接管 PlayerSession。 |
| 85 | [85_player_timed_text.md](85_player_timed_text.md) §5 71-94 / §6 95-103 | 85-A–D · G646–G650 | 14 · W006 W018 W042 | 串行 | W042 合播放、W006 合设置，W018 只接拒写断言。时间轴、轨道和同步各验。 |
| 86 | [86_bili_catalog_consistency.md](86_bili_catalog_consistency.md) §5 73-103 / §6 104-113 | 86-A–D · G651–G658 | 17 · — | 候选 | 五栏只由原控制器持有，签名缓存只读。页签切换不得复活旧列表或改账号。 |
| 87 | [87_speech_queue_and_relay.md](87_speech_queue_and_relay.md) §5 97-126 / §6 127-135 | 87-B–H · G659–G670 | 23 · W050 W052 | 串行 | B 持共享服务与文档朗读，W050 持队列，W052 持聊天 VM，语音管理器交 88-A。 |
| 88 | [88_floating_voice_handoff.md](88_floating_voice_handoff.md) §5 104-136 / §6 137-147 | 88-A–C · G671–G676 | 12 · W052 | 串行 | A 接 87 播放交接，62-C 处理全屏 VM，83-C 处理页面。只取消同代通话与回合。 |
| 89 | [89_vpn_reconfiguration.md](89_vpn_reconfiguration.md) §5 87-112 / §6 113-122 | 89-A–C · G677–G683 | 8 · W011 | 串行 | A 合 17-I 的 manager，W011 合退核与 34 计时。退出未证即阻新核与目录清理。 |
| 90 | [90_document_ink_print.md](90_document_ink_print.md) §5 74-99 / §6 100-108 | 90-A–D · G684–G693 | 17 · W053 | 串行 | W053 原五项接工作台及打印。批注和导出另核页范围、空交集、取消与旧草稿。 |
| 91 | [91_file_text_write_semantics.md](91_file_text_write_semantics.md) §5 80-102 / §6 103-111 | 91-A–G · G694–G702 | 16 · W012 | 串行 | W012 接标准文件引擎，SAF 路径与 37 合审。未证明原件可恢复禁止截断。 |
| 92 | [92_search_result_continuation.md](92_search_result_continuation.md) §5 96-116 / §6 117-125 | 92-A/B · G703–G710 | 17 · W012 W064 | 串行 | PR40-C 持算法，D 持原桥接测试，W064 仅读联验。B 仅改提示与声明注释，续页按文件。 |
| 93 | [93_settings_onboarding_recovery.md](93_settings_onboarding_recovery.md) §5 85-115 / §6 116-125 | 93-A–D · G711–G716 | 11 · W052 | 串行 | 06-B 收权限刷新，C 合 D 图首启，W052 持设置恢复。未读到选择不得写默认值。 |
| 94 | [94_chat_lazy_layout_anchor.md](94_chat_lazy_layout_anchor.md) §5 105-125 / §6 126-135 | 94-A–D · G717–G725 | 20 · W030 W031 W052 | 串行 | A 交 W030/63-C，B 接 14-G 来源，61C 接正文容器，S002 只复核。异步过期保留旧窗。 |
| 95 | [95_visual_answer_projection.md](95_visual_answer_projection.md) §5 109-131 / §6 132-142 | 95-A–F · G726–G735 | 24 · W015 W085 | 串行 | 卡片测量交 94-B，W085/015 和 63-D/66-C/70-D 只核断言。回放不改原消息和工具协议。 |

### 旧篇交点

137 行，每个文件一行。已有 W 保留且仅其负责人串行集成，余篇只交差量或反例。无 W 的冻结项不得因两个方案都提及而自行开工。涉及 37 的旧基线提示只取证，涉及 39 的架构拆分不额外授权。24 个撤销的来源文件另以 50:1413–1436 全表为准，下表只出现其中重复提及者。

| 产品根路径 | 旧篇.行 | 归属或否决 |
| --- | --- | --- |
| `.github/workflows/android-build.yml` | 40.159、42.194、44.157 | W001@567 |
| `.github/workflows/pr-check.yml` | 1.140、37.141、40.159、42.194、44.157 | W001@566 |
| `apps/android/build.gradle.kts` | 1.150、3.173、9.145、9.147、17.240、21.176、26.137、27.170、37.151、37.177、41.127 | W024@824 |
| `apps/android/src/androidTest/java/com/kiyori/runtime/ffmpeg/runtime/FFmpegRuntimeServiceAndroidTest.kt` | 3.180、5.152 | W043@994 |
| `apps/android/src/androidTest/java/com/kiyori/runtime/player/runtime/PlayerRuntimeServiceAndroidTest.kt` | 3.172、5.151 | W041@977 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt` | 18.238、20.204、37.177 | W051@1031 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt` | 28.129、39.335 | 冻结，缺旧 W |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt` | 3.180、5.152 | W043@991 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt` | 4.123、13.134 | W042@984 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/system/ScreenCaptureActivity.kt` | 8.144、20.205 | W051@1032 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt` | 5.150、23.137、39.127 | W022@788 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/ObjectBox.kt` | 22.104、23.136 | W026@841 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt` | 3.174、35.131 | W010@632 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt` | 3.179、4.127 | W023@811 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt` | 9.147、35.135 | W078@1240 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt` | 3.179、4.127、6.112 | W023@812 |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt` | 6.116、17.239 | 冻结，缺旧 W |
| `apps/android/src/main/AndroidManifest.xml` | 4.128、37.152、37.177、37.182 | W015@681 |
| `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt` | 9.147、19.152 | W078@1241 |
| `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt` | 3.178、5.150、18.241、24.1146 | W023@804 |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | 9.147、15.123 | W052@1035 |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt` | 24.1138、39.150、39.151、39.152 | W031@891 |
| `apps/android/src/main/java/com/kiyori/app/theme/KiyoriTheme.kt` | 4.122、13.138 | W023@814 |
| `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt` | 21.182、29.113 | W030@886 |
| `apps/android/src/main/java/com/kiyori/data/backup/DataMaintenanceCoordinator.kt` | 5.150、23.134、34.5107 | W022@787 |
| `apps/android/src/main/java/com/kiyori/data/engines/RunDeliveryCoordinator.kt` | 28.134、39.165 | W029@876 |
| `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt` | 3.178、4.122、5.150 | W023@807 |
| `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` | 12.136、29.113、39.332 | W030@887 |
| `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt` | 22.108、39.339 | W026@843 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt` | 10.119、37.175、37.176、36.637 | W079@1255 |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt` | 37.176、36.637 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/VirtualDisplayHeaderControl.kt` | 11.120、18.236 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | 11.118、29.107 | W084@1273 |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt` | 12.136、17.257 | W039@945 |
| `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | 8.132、15.123 | W052@1036 |
| `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | 15.123、19.161、39.341 | W052@1037 |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` | 10.116、11.122 | W081@1260 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt` | 6.118、10.121 | W080@1258 |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerToolboxDrawer.kt` | 6.118、39.172、39.173 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt` | 6.118、19.160 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/feature/files/viewmodel/FileManagerViewModel.kt` | 19.160、32.122 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt` | 19.155、39.177 | W026@848 |
| `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt` | 19.155、22.108 | W026@845 |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt` | 4.123、31.146 | W042@985 |
| `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt` | 8.132、39.182、39.183 | W079@1251 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt` | 9.140、39.192、39.193、39.194、39.195、39.196、39.197、39.198、39.199、39.200、39.201、39.202、39.203、39.204、39.205、39.206、39.207 | W078@1237 |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt` | 9.140、39.208、39.209 | W078@1236 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt` | 6.117、7.114 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaExportEngine.kt` | 5.152、31.141 | W044@996 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt` | 23.138、31.147 | W034@904 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt` | 10.122、14.608 | W083@1269 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt` | 4.117、31.150 | W035@908 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt` | 22.109、23.136、32.131、39.331 | W027@853 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt` | 22.110、25.215 | W011@639 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt` | 22.110、23.136、32.132 | W027@855 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt` | 7.113、14.609 | W082@1264 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt` | 39.211、39.212、39.213、39.214、39.215、39.216、39.217、36.634 | W087@1308 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt` | 7.113、10.117 | W082@1263 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt` | 7.113、18.241 | W082@1262 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextScreen.kt` | 5.144、12.141、32.134 | W047@1007 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModel.kt` | 12.141、32.124 | W047@1010 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerViewModel.kt` | 8.134、37.172 | W015@683 |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt` | 12.137、32.133 | W037@923 |
| `apps/android/src/main/java/com/kiyori/feature/widgets/ToolPkgDesktopWidgetHost.kt` | 17.239、37.181 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt` | 37.176、36.637 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt` | 28.134、39.105 | W029@879 |
| `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt` | 8.143、13.138 | W070@1149 |
| `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt` | 4.122、39.218 | W023@818 |
| `apps/android/src/main/java/com/kiyori/integration/reading/ReaderLauncher.kt` | 4.122、39.219 | W023@817 |
| `apps/android/src/main/java/com/kiyori/platform/engines/antigravity/AntigravityRuntimeConnector.kt` | 16.136、43.127、39.225、39.226、39.227 | W048@1013 |
| `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt` | 23.134、39.223、39.224 | W022@792 |
| `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | 19.153、28.135、29.111、39.349 | W020@775 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt` | 24.1144、30.111、39.346 | W032@898 |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt` | 30.105、39.338 | W060@1094 |
| `apps/android/src/main/java/com/kiyori/runtime/engines/acp/AntigravityEngineAdapter.kt` | 16.136、39.231 | W048@1014 |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` | 12.135、17.239、39.342 | W039@942 |
| `apps/android/src/main/java/com/kiyori/runtime/performance/monitor/PerformanceMonitor.kt` | 5.159、32.135 | W061@1100 |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` | 4.121、13.134、31.146 | W042@980 |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicy.kt` | 4.121、31.146 | W042@981 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/VirtualDisplayManager.kt` | 8.142、37.172 | W015@684 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt` | 18.238、39.343、25.224 | W012@656 |
| `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardWebVisitTool.kt` | 13.133、25.224 | W012@658 |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt` | 7.118、8.134 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt` | 14.607、37.182 | W085@1290 |
| `apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt` | 18.237、39.235 | W057@1076 |
| `apps/android/src/main/java/com/kiyori/ui/engines/EngineModelPanel.kt` | 28.142、39.236、39.237 | 冻结，缺旧 W |
| `apps/android/src/main/java/com/kiyori/ui/speech/TtsRelayViewModel.kt` | 13.139、20.203 | W050@1025 |
| `apps/android/src/main/res/values-en/strings.xml` | 37.182、36.637 | 冻结，缺旧 W |
| `apps/android/src/main/res/values-id/strings.xml` | 37.176、36.637 | 冻结，缺旧 W |
| `apps/android/src/main/res/values-pt-rBR/strings.xml` | 37.182、36.637 | 冻结，缺旧 W |
| `apps/android/src/main/res/xml/network_security_config.xml` | 35.137、37.153 | W015@682 |
| `apps/android/src/test/java/com/kiyori/data/agent/AgentProjectTest.kt` | 21.170、29.106 | W024@821 |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorDeepRegressionTest.kt` | 4.117、31.150、2.214 | W035@911 |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt` | 22.103、32.131 | W027@852 |
| `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/speechtotext/SpeechToTextViewModelTest.kt` | 5.144、12.141、32.124 | W047@1009 |
| `apps/android/src/test/java/com/kiyori/runtime/performance/monitor/PerformanceMonitorLifecycleTest.kt` | 5.159、32.135 | W061@1101 |
| `apps/android/src/test/java/com/kiyori/runtime/player/PlayerSurfaceLeasePolicyTest.kt` | 4.121、31.146 | W042@983 |
| `apps/android/src/test/java/com/kiyori/runtime/tools/agent/VirtualDisplayRegistryAndResolverTest.kt` | 33.108、2.208 | W062@1106 |
| `apps/codex-runtime/build.gradle.kts` | 27.169、43.132 | 冻结，缺旧 W |
| `ci/README.md` | 1.140、37.141、42.193、44.177 | W005@604 |
| `ci/script/check_architecture_boundaries.py` | 8.145、9.163 | W089@1361 |
| `ci/test/test_pr_check.py` | 40.159、44.177 | W001@574 |
| `ci/test/test_select_targeted_tests.py` | 2.201、38.148 | W003@593 |
| `ci/test/test_webtoapp_build_adapter.py` | 1.148、27.162 | W008@622 |
| `docs/doc-src/architecture/kiyori_file_manager.md` | 6.118、45.338 | W019@734 |
| `docs/doc-src/contracts/android_rust_runtime_boundary.md` | 40.160、45.341 | W064@1114 |
| `docs/doc-src/contracts/product_shell.md` | 9.163、45.338 | W019@745 |
| `docs/doc-src/contracts/toolbox_workbench.md` | 22.118、45.337 | W019@747 |
| `docs/doc-src/contracts/unified_accounts_and_engines.md` | 23.144、28.142、45.338 | W019@748 |
| `docs/doc-src/contracts/webtoapp_packaging.md` | 9.157、25.213、45.340 | W028@870 |
| `gradle/libs.versions.toml` | 1.142、9.145 | W090@1378 |
| `libraries/fbx/build.gradle.kts` | 1.164、1.166、27.169 | 冻结，缺旧 W |
| `libraries/llama/build.gradle.kts` | 1.164、1.166、27.169 | 冻结，缺旧 W |
| `libraries/mmd/build.gradle.kts` | 1.164、1.166、27.169 | 冻结，缺旧 W |
| `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt` | 35.132、41.134 | W010@636 |
| `libraries/nightmare/build.gradle.kts` | 1.142、9.145、37.177 | 冻结，缺旧 W |
| `libraries/reader/app/build.gradle.kts` | 1.149、2.207、9.145、21.171、27.154 | W025@829 |
| `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt` | 13.137、20.199 | W072@1169 |
| `libraries/reader/app/src/main/java/io/legado/app/help/config/SettingsWriter.kt` | 16.130、17.250 | W055@1055 |
| `libraries/reader/app/src/main/java/io/legado/app/help/http/HttpHelper.kt` | 35.133、25.230 | W007@609 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt` | 8.133、13.137、39.348 | W072@1171 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt` | 9.141、14.606 | W074@1199 |
| `libraries/reader/app/src/main/java/io/legado/app/utils/ContextExtensions.kt` | 8.142、17.250、35.134 | W055@1056 |
| `libraries/reader/gradle/libs.versions.toml` | 1.149、9.145 | 冻结，缺旧 W |
| `libraries/webtoapp/build.gradle.kts` | 1.148、9.145、27.162 | W008@620 |
| `libraries/webtoapp/shell/build.gradle.kts` | 1.148、1.152、9.145 | W008@621 |
| `libraries/webtoapp/source-patches.json` | 9.153、20.206、21.178、25.213、26.147 | 撤销，只读 |
| `libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt` | 3.178、18.242 | W023@808 |
| `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt` | 19.148、36.635 | W075@1216 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt` | 20.206、39.330 | 撤销，只读 |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt` | 9.153、39.334 | 撤销，只读 |
| `tools/android/audit_android.py` | 41.126、44.177 | W014@673 |
| `tools/android/README.md` | 2.201、38.148 | W003@594 |
| `tools/android/select_targeted_tests.py` | 2.201、38.148、44.177 | W003@592 |
| `tools/webtoapp/configure_build.py` | 1.148、27.162 | W008@619 |
| `tools/webtoapp/integration.py` | 5.158、16.137、17.258、20.206、26.147、26.152、26.153、34.5115 | W028@860 |
| `tools/webtoapp/test_integration.py` | 16.137、17.258、26.147 | W028@861 |

### 补测定位

下表 49 行限 06、10、13、14、34 的 Kotlin 首文件同包及 36 的命名测试，含仅读对照。“缺”表示当前无跟踪实体。未列 W 的现有对照也不得直接修改。14 的 `ui/main/bookshelf` 是包内目录，只替换源集 `src/main/`。34:5103 先取生产文件声明包，再用 5143–5151 过滤名，T34-07 复用已有类。09 的首文件为 Python，没有 Kotlin 同包可推，另列下方。06-C 只保留 50:939 的 `apps/android/src/test/java/com/kiyori/feature/files/components/ArchiveVaultPresentationTest.kt`。

| 篇.行 | 产品根测试路径 | 跟踪 | 旧表裁决 |
| --- | --- | --- | --- |
| 36.629 | `apps/android/src/test/java/com/kiyori/app/LocaleCoverageTest.kt` | 缺 | W087@1307 |
| 34.5107 | `apps/android/src/test/java/com/kiyori/data/backup/MaintenanceLeaseClockTest.kt` | 缺 | W022 待补登 |
| 13.153 | `apps/android/src/test/java/com/kiyori/design/theme/KiyoriMotionTest.kt` | 有 | 候选，旧表未列 |
| 13.161 | `apps/android/src/test/java/com/kiyori/design/theme/SystemMotionPolicyTest.kt` | 缺 | 候选，旧表未列 |
| 14.613 | `apps/android/src/test/java/com/kiyori/feature/chat/components/LocatorEntryProjectionTest.kt` | 缺 | 候选，旧表未列 |
| 6.138 | `apps/android/src/test/java/com/kiyori/feature/files/ArchiveVaultPresentationTest.kt` | 缺 | 撤旧名，改见 W038@939 |
| 14.599 | `apps/android/src/test/java/com/kiyori/feature/files/components/TransferProjectionTest.kt` | 缺 | 候选，旧表未列 |
| 6.142 | `apps/android/src/test/java/com/kiyori/feature/files/FileRefreshPresentationTest.kt` | 缺 | 候选，旧表未列 |
| 6.139 | `apps/android/src/test/java/com/kiyori/feature/files/HistoryConfirmationTest.kt` | 缺 | 候选，旧表未列 |
| 14.613 | `apps/android/src/test/java/com/kiyori/feature/floating/ui/fullscreen/components/FloatingMessageKeyTest.kt` | 缺 | 候选，旧表未列 |
| 6.136 | `apps/android/src/test/java/com/kiyori/feature/recovery/RecoveryResultProjectionTest.kt` | 缺 | W077@1231 |
| 14.600 | `apps/android/src/test/java/com/kiyori/feature/settings/components/ModelPickerProjectionTest.kt` | 缺 | 候选，旧表未列 |
| 6.141 | `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicDiscoveryLoadingTest.kt` | 缺 | 候选，旧表未列 |
| 14.608 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/TimelineSnapProjectionTest.kt` | 缺 | W083@1271 |
| 14.609 | `apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/ui/OutlineProjectionTest.kt` | 缺 | W082@1267 |
| 6.140 | `apps/android/src/test/java/com/kiyori/feature/widgets/WidgetPickerPresentationTest.kt` | 缺 | 候选，旧表未列 |
| 36.637 | `apps/android/src/test/java/com/kiyori/feature/workflows/screens/WorkflowCountCopyTest.kt` | 缺 | 候选，旧表未列 |
| 36.628 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/OnboardingLocaleContractTest.kt` | 缺 | W087@1301 |
| 6.137 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/PermissionGroupPresentationTest.kt` | 缺 | 候选，旧表未列 |
| 13.160 | `apps/android/src/test/java/com/kiyori/integration/reading/ReaderFeedbackPolicyTest.kt` | 缺 | W072@1173 |
| 34.5108 | `apps/android/src/test/java/com/kiyori/platform/network/MihomoReadinessClockTest.kt` | 缺 | W011 待补登 |
| 34.5109 | `apps/android/src/test/java/com/kiyori/runtime/api/speech/DoubaoAsrClientTest.kt` | 有 | 候选，旧表未列 |
| 13.153 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/QueuedTtsPlaybackTest.kt` | 有 | W050@1026 |
| 13.159 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/TtsInterruptionPolicyTest.kt` | 缺 | 候选，旧表未列 |
| 13.160 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserHapticPolicyTest.kt` | 缺 | W072@1172 |
| 13.153 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicSystemProjectionTest.kt` | 有 | 候选，旧表未列 |
| 13.157 | `apps/android/src/test/java/com/kiyori/runtime/player/VideoAudioFocusPolicyTest.kt` | 缺 | W042@990 |
| 34.5110 | `apps/android/src/test/java/com/kiyori/runtime/workflows/WorkflowSpecificTimeContractTest.kt` | 缺 | W036 待补登 |
| 14.607 | `apps/android/src/test/java/com/kiyori/ui/common/markdown/MarkdownLayoutInputTest.kt` | 缺 | W085@1291 |
| 13.161 | `apps/android/src/test/java/com/kiyori/ui/common/WaveMotionPolicyTest.kt` | 缺 | 候选，旧表未列 |
| 10.116 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A1Test.kt` | 缺 | W081@1261 |
| 10.117 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A2Test.kt` | 缺 | W082@1266 |
| 10.118 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A3Test.kt` | 缺 | W079@1256 |
| 10.119 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A4Test.kt` | 缺 | W079@1257 |
| 10.120 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A5Test.kt` | 缺 | 候选，旧表未列 |
| 10.121 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A6Test.kt` | 缺 | W080@1259 |
| 10.122 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A7Test.kt` | 缺 | W083@1270 |
| 10.123 | `apps/android/src/test/java/com/kiyori/ui/components/Adaptive10A8Test.kt` | 缺 | 候选，旧表未列 |
| 13.159 | `apps/android/src/test/java/com/kiyori/ui/speech/TtsPreviewRouteTest.kt` | 缺 | 候选，旧表未列 |
| 36.630 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/PickerLocaleContractTest.kt` | 缺 | 候选，旧表未列 |
| 34.5111 | `libraries/reader/app/src/test/java/io/legado/app/domain/usecase/ImportBookshelfShapeTest.kt` | 缺 | W025 待补登 |
| 34.5112 | `libraries/reader/app/src/test/java/io/legado/app/help/storage/LegacySourceParsingTest.kt` | 缺 | W025 待补登 |
| 34.5114 | `libraries/reader/app/src/test/java/io/legado/app/model/ReaderDebugElapsedTest.kt` | 缺 | 候选，旧表未列 |
| 13.158 | `libraries/reader/app/src/test/java/io/legado/app/service/AudioPlayFocusPolicyTest.kt` | 缺 | W049@1022 |
| 34.5113 | `libraries/reader/app/src/test/java/io/legado/app/ui/association/FileAssociationFailureTest.kt` | 缺 | 候选，旧表未列 |
| 36.636 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/export/BookExportCopyTest.kt` | 缺 | W087@1326 |
| 14.606 | `libraries/reader/app/src/test/java/io/legado/app/ui/main/bookshelf/ShelfProjectionTest.kt` | 缺 | W074@1205 |
| 6.141 | `libraries/reader/app/src/test/java/io/legado/app/ui/main/homepage/ModuleSkeletonPolicyTest.kt` | 缺 | 候选，旧表未列 |
| 36.635 | `libraries/webtoapp/src/test/java/com/webtoapp/embedded/WorkshopCopyTest.kt` | 缺 | W075@1225 |

- 10:112、143、155–156 中 J(8) 对 V10-09，J(5) 与 J(6)、J(7) 对 V10-10。A5、A8 不在旧表，不能因其余六个存在拟建项而放行。13:153 的两个未列老测试只读，159、161 的四个新名须先定文件。14 的 A、B、G 共四个测试无旧锁。
- 18:270–275 中 V18-01、03、04 交 W058@1090、W057@1085、W059@1093。PermissionObserverLifetimeTest、MemoryPressurePolicyTest、EmbeddedTrimDispatchTest 只有意向，分别由 18C/H/I 先落实 app、app、webtoapp 自有测试路径。18:259 上游 NoUnboundedBitmapDecodeTest 仅读。T34-09 的 ProjectFileTimeTest 先核可否在自有 webtoapp 测试层验证；W028 不得生成补丁或改上游来让测试可跑。
- 11-R 的 8+4 个资源限定符归 W084/W074。12:126 的 6×7 只分配 a/c/d/e 共 28 个，b/f 的 14 个及 142 的阅读五处仍待核。36 的 70 个显式目标有 50 个旧 W；其余为 C 的自有选择器、8 个资源及测试和 G 的两个页面、7 个 strings.xml 及测试。G 中已有 W079 的 AgentChatInputSection 只交原单。95:120 对默认 strings.xml 只取含义。
- 42:189、195、199、205–206 的十个根脚本各按 TS、JS、资产三件复核。容器源码、dist、正式与测试包按真实生成图串行，不明输出不派发。79-D 的单一 runtime.js 只从同目录 runtime.ts 同批生成。新增类型说明 92-B 不复制运行时。

### 增量文件裁决

700 行按产品根路径排序。复为 42 个多篇路径，单为 658 个单篇路径。有/缺为当前 Git 跟踪。第 5 列是 77 个旧 W 精确命中，空白占位“—”表示未命中；第 6 列为唯一接收方或取证限制。跨篇时其他编号只交本篇明确差量与独立验收。仅验不增加本次改动。串表示后列提案交给前列持有人。标待补登的路径不在 50，需 100 另列审批，未批准仍冻结。其他无旧 W 编号只提名原分工，缺文件先核拟建源码、生成来源及同包冲突。每行对应逐篇表里的单及其原 V，样本不合并。

| 类别 | 产品根路径 | 增量篇.行 | 旧篇.行 | 旧 W@行 | 裁决 |
| --- | --- | --- | --- | --- | --- |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/data/repository/MemoryQueryReadContractTest.kt` | 68.106 | — | — | 68-A |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/data/repository/UsageStorage65Test.kt` | 65.128 | — | — | 65B |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/feature/chat/components/ChatViewport94Test.kt` | 94.117 | — | — | 94-B |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/feature/chat/details/WorkspaceEditorSessionAndroidTest.kt` | 76.85 | — | — | 76-E |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/feature/chat/webview/workspace/editor/WorkspaceEditorInputAndroidTest.kt` | 76.76 | — | — | 76-B |
| 单 · 有 | `apps/android/src/androidTest/java/com/kiyori/feature/documents/DocumentPageExportAndroidTest.kt` | 90.84 | — | — | 90-B |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/feature/floating/FloatingViewport94Test.kt` | 94.123 | — | — | 94-C |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/feature/floating/FloatingVoiceHostTest.kt` | 88.112 | — | — | 88-C |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/platform/services/core/PersonaSwitchRequestTest.kt` | 63.154 | — | — | 63-D |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/api/voice/relay/RelayOutput87Test.kt` | 87.124 | — | — | 87-G |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/api/voice/TtsImport87Test.kt` | 87.118 | — | — | 87-F |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarBindingTest.kt` | 83.89 | — | — | 83-C |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarEmotionPrivacyTest.kt` | 83.84 | — | — | 83-F |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarErrorTest.kt` | 83.91 | — | — | 83-D |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarLifecycleTest.kt` | 83.88 | — | — | 83-B |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarMotionTest.kt` | 83.95 | — | — | 83-E |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarStorageTest.kt` | 83.83 | — | — | 83-A |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarVisibilityTest.kt` | 83.95 | — | — | 83-E |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptStorageSyncTest.kt` | 77.99 | — | — | 77-C |
| 单 · 缺 | `apps/android/src/androidTest/java/com/kiyori/runtime/player/PlayerTimedTextAndroidTest.kt` | 85.78 | — | — | 85-B |
| 单 · 有 | `apps/android/src/androidTest/java/com/kiyori/runtime/workflows/WorkflowExecutorAndroidTest.kt` | 71.129 | — | — | 71-A |
| 复 · 有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt` | 69.136、92.114 | — | — | 只读 |
| 单 · 有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/dao/MessageDao.kt` | 61.102 | — | — | 只读 |
| 单 · 有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt` | 74.98 | — | — | 只读 |
| 单 · 有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/AITool.kt` | 69.136 | — | — | 只读 |
| 单 · 有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt` | 65.139 | — | — | 只读 |
| 单 · 有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt` | 76.81 | — | — | 76-D |
| 单 · 有 | `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt` | 76.86 | 30.110 | W060@1098 | W060 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt` | 93.111 | — | — | 93-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | 93.112 | 9.147、15.123 | W052@1035 | W052 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelRepository.kt` | 81.110 | — | — | 81-G |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/anima/AnimaModelStore.kt` | 81.110 | — | — | 81-G |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/audit/ConversationAuditRepository.kt` | 61.95 | 21.182、29.113 | W030@886 | W030 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/backup/BackupDirectoryStats.kt` | 61.112 | — | — | 只读 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/collects/ModelPricingDefaultsCollect.kt` | 65.139 | — | — | 只读 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/collects/ScrapedModelPricingRowsCollect.kt` | 65.139 | — | — | 只读 |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt` | 81.85、82.94 | — | — | 82-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt` | 81.104 | — | — | 81-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt` | 81.102 | — | — | 81-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/mcp/MCPRepository.kt` | 74.103 | — | — | 74-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPBridgeClient.kt` | 74.105 | — | — | 74-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPDeployer.kt` | 74.98 | 37.173 | — | 74-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/McpDeploymentInput.kt` | 74.98 | — | — | 只读 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPSharedSession.kt` | 74.110 | — | — | 74-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt` | 74.99 | — | W002@584 | W002 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/preferences/ActivePromptManager.kt` | 63.127 | — | — | 63-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterCardManager.kt` | 63.126 | — | — | 63-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/preferences/CharacterGroupCardManager.kt` | 63.128 | 18.237 | W057@1074 | W057 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigManager.kt` | 64.124 | — | — | 64-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/preferences/ModelConfigModelBindingCoordinator.kt` | 64.123 | — | — | 64-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/preferences/PromptActivationCoordinator.kt` | 63.127 | — | — | 63-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/preferences/PromptTagManager.kt` | 63.126 | — | — | 63-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/preferences/UserPreferencesManager.kt` | 67.111 | 3.178、4.122、5.150 | W023@807 | W023 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/repository/AvatarConfigPersistence.kt` | 83.83 | — | — | 83-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt` | 83.83 | — | — | 83-A |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt` | 61.95、63.147、67.112、70.93、94.112 | 12.136、29.113、39.332 | W030@887 | W030 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt` | 67.96 | — | — | 67-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryAutoSaveCandidateRepository.kt` | 67.110 | 22.104 | W026@842 | W026 |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRepository.kt` | 67.110、68.114 | 22.108、39.339 | W026@843 | W026 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/repository/MemoryRetrievalScorer.kt` | 68.107 | — | — | 68-B |
| 单 · 缺 | `apps/android/src/main/java/com/kiyori/data/repository/UsageReadProjection65.kt` | 65.128 | — | — | 65B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/repository/WorkflowRepository.kt` | 71.118 | 34.5110 | W036@916 | W036 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/data/skill/SkillRepository.kt` | 75.94 | — | — | 75-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt` | 85.82 | 23.128 | W018@731 | W018 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCinemaScreen.kt` | 86.82 | — | — | 86-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt` | 86.81 | — | — | 86-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliHubScreen.kt` | 86.82 | — | — | 86-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt` | 86.81 | — | — | 86-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliResourceScreen.kt` | 86.81 | — | — | 86-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/browser/BrowserBookmarkFiles.kt` | 78.108 | — | — | 78-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt` | 78.109 | — | — | 78-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt` | 78.109 | — | — | 78-C |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt` | 94.117、95.127 | — | — | 94-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatAutoFollowController.kt` | 94.117 | — | — | 94-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt` | 61.97 | 11.124 | — | 61C 串 11 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt` | 61.97 | 19.161 | — | 61C 串 19 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatMessageDisplayConfig.kt` | 95.115 | — | — | 95-A |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScreenContent.kt` | 61.97、94.119 | — | — | 61C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatScrollNavigator.kt` | 94.119 | 14.613 | — | 14-G |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/lazy/README.md` | 94.124 | — | — | 94-D |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/part/CustomXmlRenderer.kt` | 66.100、95.127 | 37.174、37.175 | W015@685 | W015 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/ScrollToBottomButton.kt` | 94.123 | — | — | 94-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt` | 95.127 | 7.116 | W085@1285 | W085 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt` | 62.138 | 7.116 | W085@1286 | W085 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/style/cursor/UserMessageComposable.kt` | 62.138 | 7.116 | W085@1287 | W085 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt` | 95.122 | — | — | 95-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/VisualAnswerSession.kt` | 95.126 | — | — | 95-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | 76.86 | 11.118、29.107 | W084@1273 | W084 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceChangesEngine.kt` | 76.80 | — | — | 76-C |
| 单 · 缺 | `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceEditSession.kt` | 76.85 | — | — | 76-E |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | 62.122、63.143、73.125、94.119 | 8.132、15.123 | W052@1036 | W052 |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | 61.96、62.122、63.143、87.106、88.133、94.119 | 15.123、19.161、39.341 | W052@1037 | W052 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt` | 76.76 | — | — | 76-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/EditorDocument.kt` | 76.76 | — | — | 76-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorState.kt` | 76.75 | — | — | 76-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInk.kt` | 90.85 | — | — | 90-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkLayer.kt` | 90.85 | — | — | 90-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentInkPdf.kt` | 90.86 | — | — | 90-D |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNarrationPlayer.kt` | 87.105、88.133 | — | — | 87-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt` | 90.85 | — | — | 90-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPdfReader.kt` | 90.84 | — | — | 90-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPrintAdapter.kt` | 90.82 | 17.246 | W053@1041 | W053 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt` | 90.82 | 17.246 | W053@1040 | W053 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt` | 90.82 | 32.130 | W053@1042 | W053 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/documents/ReaderDocumentSource.kt` | 90.83 | — | — | 90-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/ArtifactLocalInstallSupport.kt` | 75.93 | — | — | 75-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketBrowseEntryMappers.kt` | 75.104 | — | — | 75-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketDownloadFiles.kt` | 75.93 | — | — | 75-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketEntryInstallController.kt` | 75.98 | — | — | 75-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallMarker.kt` | 75.99 | — | — | 75-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketInstallStateStore.kt` | 75.104 | — | — | 75-F |
| 单 · 缺 | `apps/android/src/main/java/com/kiyori/feature/extensions/market/MarketSelectionRules.kt` | 75.92 | — | — | 75-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt` | 75.104 | — | — | 75-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/market/viewmodel/UnifiedMarketDetailViewModel.kt` | 75.104 | — | — | 75-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt` | 75.100 | 12.135 | W039@943 | W039 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketDetailEntryScreen.kt` | 75.104 | — | — | 75-F |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt` | 83.89、88.114 | — | — | 83-C |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt` | 62.123、83.96、88.113 | — | — | 62-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt` | 83.84 | — | — | 83-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt` | 94.123 | — | — | 94-C |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/floating/voice/SpeechInteractionManager.kt` | 87.109、88.110 | — | — | 88-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/knowledge/viewmodel/MemoryViewModel.kt` | 67.110 | 19.155、22.108 | W026@845 | W026 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuLayer.kt` | 85.77 | — | — | 85-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt` | 85.81、85.85 | 19.146 | W006@607 | W006 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt` | 93.94 | — | — | 93-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt` | 61.98 | — | — | 61D |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt` | 61.98、67.112 | — | — | 61D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/FunctionalConfigScreen.kt` | 64.126 | — | — | 64-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelPromptsSettingsScreen.kt` | 63.128 | 18.237 | W057@1075 | W057 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt` | 65.136、65.140 | — | — | 65C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/settings/sections/AdvancedSettingsSection.kt` | 64.125 | — | — | 64-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt` | 84.100 | — | — | 84-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDrawers.kt` | 84.99 | — | — | 84-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalLibraryUi.kt` | 84.101 | — | — | 84-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt` | 84.100 | — | — | 84-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt` | 84.100 | — | — | 84-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/workflows/components/ScheduleConfigDialog.kt` | 71.117 | 34.5110 | W036@915 | W036 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt` | 71.119 | 19.154 | W036@917 | W036 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/feature/workflows/viewmodel/WorkflowViewModel.kt` | 71.120 | 19.154 | W036@918 | W036 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/integration/ai/accounts/UsagePresentation.kt` | 65.142 | — | — | 65D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt` | 72.114 | 39.347 | W088@1348 | W088 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/integration/ai/engines/EngineAssembly.kt` | 70.105 | 28.134、39.105 | W029@879 | W029 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt` | 93.102 | — | — | 93-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt` | 93.93 | 6.113 | — | 06-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/integration/http/bridge/WebChatManagementBridge.kt` | 63.130 | — | — | 63-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatAsyncJobStore.kt` | 80.97 | — | — | 80-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/integration/http/ExternalChatHttpServer.kt` | 80.98 | — | — | 80-B |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/integration/http/WebChatHttpBridge.kt` | 62.138、63.129、94.112 | 24.1139 | W031@894 | W031 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt` | 81.85 | 4.122、39.218 | W023@818 | W023 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BangumiApi.kt` | 86.102 | 33.115 | — | T33-F 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliComments.kt` | 86.80 | — | — | 86-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliCommentsController.kt` | 86.80 | — | — | 86-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryApi.kt` | 86.79 | — | — | 86-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryController.kt` | 86.80 | — | — | 86-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliLibraryModels.kt` | 86.79 | — | — | 86-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/bilibili/BiliVideoSearchController.kt` | 86.80 | — | — | 86-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/engines/LocalEngineLinkStore.kt` | 70.105 | 23.134、39.223、39.224 | W022@792 | W022 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt` | 89.98、89.109 | 34.5108 | W011@646 | W011 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/network/KiyoriNetworkProxyManager.kt` | 89.95 | 17.256 | — | 89-A 串 17-I |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/platform/services/ChatServiceCore.kt` | 62.131、88.124、88.126 | — | — | 只读 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt` | 62.121 | — | — | 62-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/services/core/ChatDisplayWindowPaging.kt` | 94.111 | — | — | 94-A |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/platform/services/core/ChatHistoryDelegate.kt` | 61.104、62.122、62.128、62.131、63.142、70.94、88.126、94.113 | — | — | 63-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/services/core/CurrentChatWindowController.kt` | 94.113 | — | — | 只读 |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageCoordinationDelegate.kt` | 62.128、62.131、63.142、67.112、70.94、88.126 | — | — | 63-C |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt` | 62.122、62.127、63.153 | 19.153、28.135、29.111、39.349 | W020@775 | W020 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/util/TextBoundaries.kt` | 92.102 | — | — | 只读 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/platform/util/TtsSegmenter.kt` | 87.115 | — | — | 87-C |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt` | 66.104、69.136、70.100、79.94、92.115、95.128 | — | — | 70-D |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt` | 66.97、69.136、70.89、79.94、92.115、95.128 | — | — | 66-C |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationService.kt` | 63.154、66.104、70.99、95.128 | — | — | 63-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/FileBindingService.kt` | 91.93 | — | — | 91-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManager.kt` | 64.122 | — | — | 64-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycle.kt` | 69.116 | — | — | 69-B |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionManager.kt` | 66.99、69.115、69.134、92.115 | — | — | 69-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublication.kt` | 69.117 | — | — | 69-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/ChatMemoryRebuildManager.kt` | 67.97 | — | — | 67-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryAutoSaveScheduler.kt` | 67.94 | — | — | 67-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/library/MemoryLibrary.kt` | 67.95 | — | — | 67-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProvider.kt` | 64.124 | — | — | 64-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchEvidence.kt` | 66.93 | — | — | 66-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchResponseParser.kt` | 66.93 | — | — | 66-B |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/GeminiProvider.kt` | 62.134、66.104 | — | — | 62-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MediaLinkParser.kt` | 62.134 | — | — | 62-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt` | 62.133 | — | — | 62-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelConfigConnectionTester.kt` | 64.117、64.126 | — | — | 64-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchEvidence.kt` | 66.90 | — | — | 66-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParser.kt` | 66.90 | — | — | 66-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderRequestContext.kt` | 70.95 | — | — | 只读 |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimitedAIService.kt` | 64.121、65.144 | — | — | 64-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RateLimiterRegistry.kt` | 64.121 | — | — | 64-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/RequestConcurrencyRegistry.kt` | 64.121 | — | — | 64-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/SlidingWindowRateLimiter.kt` | 64.121 | — | — | 64-A |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgJsAiProviderService.kt` | 65.124、73.125 | — | — | 65A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt` | 87.117 | — | — | 87-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/QueuedTtsPlayback.kt` | 87.107 | 13.136 | W050@1023 | W050 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriHttpTtsRelayServer.kt` | 87.125 | — | — | 87-H |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt` | 87.124 | — | — | 87-G |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayService.kt` | 87.124 | — | — | 87-G |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsDocumentInput.kt` | 87.118 | — | — | 87-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/TtsStreamingAudio.kt` | 87.116 | — | — | 87-D |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/api/voice/VoiceServiceFactory.kt` | 87.105、88.133 | — | — | 87-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/common/factory/AvatarRendererFactory.kt` | 83.91 | — | — | 83-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/common/state/AvatarState.kt` | 83.95 | — | — | 只读 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/common/view/AvatarView.kt` | 83.91 | — | — | 83-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/control/DragonBonesAvatarController.kt` | 83.90 | 41.137 | W069@1143 | W069 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarRendererFactoryImpl.kt` | 83.91 | — | — | 83-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/view/FbxRenderer.kt` | 83.91 | — | — | 83-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfRenderer.kt` | 83.91 | — | — | 83-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt` | 83.88 | — | — | 83-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/control/MmdAvatarController.kt` | 83.95 | — | — | 83-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/view/MmdRenderer.kt` | 83.91、83.95 | — | — | 83-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/control/Mp4AvatarController.kt` | 83.95 | — | — | 83-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/view/Mp4Renderer.kt` | 83.95 | — | — | 83-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/control/WebPAvatarController.kt` | 83.95 | — | — | 83-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/view/WebPRenderer.kt` | 83.95 | — | — | 83-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionHistoryStore.kt` | 78.107 | — | — | 78-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt` | 77.99 | — | — | 77-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStore.kt` | 77.100 | — | — | 77-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt` | 77.102 | 25.223 | W012@655 | W012 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/storage/UserscriptRepository.kt` | 77.97 | — | — | 77-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStore.kt` | 77.101 | — | — | 77-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptMetadataParser.kt` | 77.97 | — | — | 77-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/browser/userscript/UserscriptPageStatusPolicy.kt` | 77.98 | — | — | 77-B |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/chat/AIMessageManager.kt` | 62.129、63.154、63.158、66.104、70.99、73.125、95.128 | — | — | 63-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/chat/hooks/ChatRuntimeHookRegistry.kt` | 73.109 | — | — | 73-B |
| 单 · 缺 | `apps/android/src/main/java/com/kiyori/runtime/chat/UserMediaDisplay.kt` | 62.138 | — | — | 62-G |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt` | 92.103 | 37.173 | — | 92-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexCompactionCoordinator.kt` | 70.104 | — | — | 70-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEngineAdapter.kt` | 70.105 | 39.232 | W088@1347 | W088 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/engines/codex/CodexEventReducer.kt` | 70.104 | — | — | 70-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/chatview/ChatViewHookPluginRegistry.kt` | 73.115 | — | — | 73-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/lifecycle/AppLifecycleHookPluginRegistry.kt` | 73.115 | — | — | 73-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt` | 69.130 | 29.111 | W030@881 | W030 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt` | 69.118 | — | — | 69-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolbox/ToolboxPlugin.kt` | 73.115 | — | — | 73-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatInputHookBridge.kt` | 73.105 | — | — | 73-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt` | 73.123 | — | — | 73-G |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatRuntimeHookBridge.kt` | 73.109 | — | — | 73-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgChatViewHookBridge.kt` | 73.115 | — | — | 73-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgCommonBridgePlugin.kt` | 73.113 | — | — | 73-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgHookExecutionBudget.kt` | 73.105 | — | — | 73-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgPromptHookBridge.kt` | 73.105 | — | — | 73-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgSummaryHookBridge.kt` | 73.105 | — | — | 73-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/toolpkg/ToolPkgToolLifecycleBridge.kt` | 73.117 | — | — | 73-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/NativeVisualAnswerPlugin.kt` | 95.116 | — | — | 95-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerSpec.kt` | 95.121 | — | — | 95-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerTextExtractor.kt` | 95.120 | — | — | 95-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualDataTable.kt` | 95.121 | — | — | 95-D |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt` | 72.109、73.125、74.104、75.100 | 12.135、17.239、39.342 | W039@942 | W039 |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt` | 72.108、73.125 | — | — | 72-C |
| 单 · 缺 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgCandidateIdentity.kt` | 72.103 | — | — | 72-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrder.kt` | 72.104 | — | — | 72-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManager.kt` | 72.118 | — | — | 72-D |
| 单 · 缺 | `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgRegistrySnapshot.kt` | 72.108 | — | — | 72-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt` | 81.108 | — | — | 81-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicListBackup.kt` | 84.98 | — | — | 84-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalLibrary.kt` | 84.99 | — | — | 84-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicLocalMetadata.kt` | 84.101 | — | — | 84-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicPlaylistDuplicates.kt` | 84.99 | — | — | 84-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt` | 84.100、84.109 | — | — | 84-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerCompanions.kt` | 85.83 | — | — | 85-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerDanmakuShieldSync.kt` | 85.80 | — | — | 85-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerModels.kt` | 85.77 | — | — | 85-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` | 85.79 | 4.121、13.134、31.146 | W042@980 | W042 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSettingsStore.kt` | 85.80 | — | — | 85-C |
| 单 · 缺 | `apps/android/src/main/java/com/kiyori/runtime/player/PlayerTimedTextPolicy.kt` | 85.78 | — | — | 85-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt` | 91.88 | — | — | 91-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileTextWindow.kt` | 91.94 | — | — | 91-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/FileToolResponsePolicy.kt` | 91.95 | — | — | 91-G |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LinuxFileSystemTools.kt` | 91.87 | — | — | 91-B |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/LocalStagedTextWrite.kt` | 91.86 | — | — | 91-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursors.kt` | 68.108 | — | — | 68-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt` | 68.116 | 22.108 | W026@846 | W026 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SafFileSystemTools.kt` | 91.88 | 37.181 | — | 91-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt` | 91.89 | 39.233 | — | 91-D 串 39-BOX |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt` | 92.102 | — | — | 92-A |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearch.kt` | 92.114 | 40.162 | — | PR40-D 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardChatManagerTool.kt` | 80.99 | — | — | 80-C |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardFileSystemTools.kt` | 91.99、92.114 | 18.238、39.343、25.224 | W012@656 | W012 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt` | 73.125 | 18.240 | W059@1092 | W059 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/mcp/MCPToolExecutor.kt` | 74.105 | — | — | 74-C |
| 复 · 有 | `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt` | 66.97、69.136、70.89、79.94、92.115、95.128 | — | — | 66-C |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowExecutor.kt` | 71.132 | — | — | 71-D |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt` | 71.116 | 34.5110、34.5117 | W036@914 | W036 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowSchedulerInitializer.kt` | 71.134 | — | — | 71-E |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ComposeDslTextInputSync.kt` | 73.121 | — | — | 73-F |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt` | 73.121 | 39.337 | — | 73-F 串 39-M18 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt` | 73.125 | 17.247 | W054@1045 | W054 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/ui/common/markdown/CanvasMarkdownNodeRenderer.kt` | 95.127 | 14.607、37.182 | W085@1290 | W085 仅验 |
| 单 · 有 | `apps/android/src/main/java/com/kiyori/ui/components/ManagedDragonBonesView.kt` | 83.89 | — | — | 83-C |
| 单 · 缺 | `apps/android/src/main/res/values-en/strings_market_install_75.xml` | 75.105 | — | — | 75-G |
| 单 · 缺 | `apps/android/src/main/res/values-es/strings_market_install_75.xml` | 75.105 | — | — | 75-G |
| 单 · 缺 | `apps/android/src/main/res/values-id/strings_market_install_75.xml` | 75.105 | — | — | 75-G |
| 单 · 缺 | `apps/android/src/main/res/values-ko/strings_market_install_75.xml` | 75.105 | — | — | 75-G |
| 单 · 缺 | `apps/android/src/main/res/values-ms/strings_market_install_75.xml` | 75.105 | — | — | 75-G |
| 单 · 缺 | `apps/android/src/main/res/values-pt-rBR/strings_market_install_75.xml` | 75.105 | — | — | 75-G |
| 单 · 缺 | `apps/android/src/main/res/values-pt/strings_market_install_75.xml` | 75.105 | — | — | 75-G |
| 单 · 缺 | `apps/android/src/main/res/values/strings_market_install_75.xml` | 75.105 | — | — | 75-G |
| 单 · 有 | `apps/android/src/main/res/values/strings.xml` | 95.120 | 36.637 | — | 只读 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/app/ai/shell/SettingsHistoryReadStateTest.kt` | 93.111 | — | — | 93-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/app/shell/SettingsSearchEntryStateTest.kt` | 93.112 | — | — | W052 待补登 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/anima/AnimaExtraResumeTest.kt` | 81.110 | — | — | 81-G |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageFlexibleCanvasTest.kt` | 82.94 | — | — | 82-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageImportRecoveryTest.kt` | 81.102 | — | — | 81-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageLibraryReceiptTest.kt` | 81.104 | — | — | 81-E |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/mcp/McpCatalogPublicationTest.kt` | 74.103 | — | — | 74-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/mcp/McpRuntimeStatusTest.kt` | 74.103 | — | — | 74-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/mcp/plugins/McpDeploymentLifecycleTest.kt` | 74.98 | — | — | 74-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/mcp/plugins/McpSharedSessionLifecycleTest.kt` | 74.110 | — | — | 74-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/preferences/ModelBindingReadIsolationTest.kt` | 64.123 | — | — | 64-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/preferences/PersonaCatalogConsistencyTest.kt` | 63.126 | — | — | 63-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/preferences/PromptActivationOutcomeTest.kt` | 63.127 | — | — | 63-B |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/data/repository/AvatarConfigPersistenceTest.kt` | 83.83 | — | — | 83-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/repository/ChatArchiveCommit61Test.kt` | 61.95 | — | — | W030 待补登 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/repository/ChatArchiveDeletion61Test.kt` | 61.95 | — | — | W030 待补登 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/repository/ChatExportCollision61Test.kt` | 61.95 | — | — | W030 待补登 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/repository/CompactionSliceChainTest.kt` | 70.93 | — | — | 70-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/repository/MemoryGovernance67Test.kt` | 67.96 | — | — | 67-C |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/data/repository/MemoryRetrievalScorerTest.kt` | 68.107 | — | — | 68-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/repository/UsageReadProjection65Test.kt` | 65.128 | — | — | 65B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/repository/WorkflowRunAdmissionTest.kt` | 71.130 | — | — | 71-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/data/repository/WorkflowRunRecordTest.kt` | 71.130 | — | — | 71-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/bilibili/BiliCatalogSessionTest.kt` | 86.82 | — | — | 86-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/browser/BookmarkImportTransferTest.kt` | 78.108 | — | — | 78-B |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/browser/BrowserModalUiTest.kt` | 78.109 | — | — | 78-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/chat/ArchivedBatchResult61Test.kt` | 61.96 | — | — | W052 待补登 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/chat/AttachmentDispatchOrderTest.kt` | 62.122 | — | — | W052 待补登 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/chat/components/ChatWiring94Test.kt` | 94.124 | — | — | 94-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/chat/components/lazy/LazyLayoutPrefetchStateTest.kt` | 94.124 | — | — | 94-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerDataTest.kt` | 95.121 | — | — | 95-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualAnswerInteractionTest.kt` | 95.122 | — | — | 95-E |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/chat/components/visual/VisualDataIntegrityTest.kt` | 95.126 | — | — | 95-F |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/chat/components/VisualPreferenceReadinessTest.kt` | 95.115 | — | — | 95-A |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceChangesParserTest.kt` | 76.80 | — | — | 76-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceSnapshotProofTest.kt` | 76.81 | — | — | 76-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/chat/details/WorkspaceTextProjectionTest.kt` | 76.80 | — | — | 76-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/chat/viewmodel/SpeechQueue87Test.kt` | 87.106 | — | — | W052 待补登 |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/editor/EditorIncrementalLayoutTest.kt` | 76.76 | — | — | 76-B |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/chat/webview/workspace/WorkspaceEditorStateTest.kt` | 76.75 | — | — | 76-A |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkDrawingTest.kt` | 90.85 | — | — | 90-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkRetentionTest.kt` | 90.86 | — | — | 90-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentInkTest.kt` | 90.85 | — | — | 90-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentPdfViewportTest.kt` | 90.84 | — | — | 90-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentPrintCancellationTest.kt` | 90.82 | — | W053@1044 | W053 |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt` | 90.82 | 32.130 | W053@1043 | W053 |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/documents/ReaderDocumentStoreTest.kt` | 90.83 | — | — | 90-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketArtifactAttemptTest.kt` | 75.93 | — | — | 75-B |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketBrowseLoadingTest.kt` | 75.104 | — | — | 75-F |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketCrossPageTest.kt` | 75.104 | — | — | 75-F |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketDownloadHandoffTest.kt` | 75.93 | — | — | 75-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketInstallProjectionTest.kt` | 75.99 | — | — | 75-E |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketInstallReceiptTest.kt` | 75.98 | — | — | 75-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketRepoSourceTest.kt` | 75.94 | — | — | 75-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/extensions/market/MarketSelectionTest.kt` | 75.92 | — | — | 75-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/floating/FloatingAttachmentOwnershipTest.kt` | 62.123 | — | — | 62-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/floating/FloatingVoiceHandoffTest.kt` | 88.111 | — | — | 88-B |
| 复 · 有 | `apps/android/src/test/java/com/kiyori/feature/floating/voice/SpeechInteractionManagerTest.kt` | 87.109、88.110 | — | — | 88-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/settings/screens/AgentNotificationVisibilityTest.kt` | 93.94 | — | — | 93-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/settings/screens/ChatImportOutcome61Test.kt` | 61.98 | — | — | 61D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/settings/screens/UsagePricing65Test.kt` | 65.136 | — | — | 65C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/settings/sections/RequestQueueInputTest.kt` | 64.125 | — | — | 64-E |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/toolbox/music/MusicLocalTagRefreshTest.kt` | 84.101 | — | — | 84-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/feature/workflows/NodeEditRestorationTest.kt` | 71.121 | 19.154 | W036@919 | W036 仅验 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/integration/ai/accounts/QuotaWindow65Test.kt` | 65.142 | — | — | 65D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriStartupExperienceSurfaceTest.kt` | 93.102 | — | — | 93-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/OnboardingChoiceRecoveryTest.kt` | 93.102 | — | — | 93-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/integration/ai/onboarding/PermissionSnapshotRefreshTest.kt` | 93.93 | — | — | 06-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/integration/http/ExternalSettlementTest.kt` | 80.98 | — | — | 80-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/integration/http/ExternalSseLifecycleTest.kt` | 80.98 | — | — | 80-B |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliBrowseTest.kt` | 86.82 | — | — | 86-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliCommentsTest.kt` | 86.80 | — | — | 86-B |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliLibraryTest.kt` | 86.79 | — | — | 86-A |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/platform/bilibili/BiliVideoSearchTest.kt` | 86.80 | — | — | 86-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/network/MihomoReadinessClockTest.kt` | 89.98 | 34.5108 | — | W011 待补登 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/network/MihomoRetirementTest.kt` | 89.98 | — | — | W011 待补登 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/network/ProxyReadinessSettlementTest.kt` | 89.96 | — | — | 89-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/network/ProxyRecoveryGenerationTest.kt` | 89.96 | — | — | 89-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/network/VpnLifecycleSettlementTest.kt` | 89.97 | — | — | 89-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/network/VpnTunReplacementTest.kt` | 89.97 | — | — | 89-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/services/core/AttachmentPreparationTest.kt` | 62.121 | — | — | 62-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/services/core/ChatPaging94Test.kt` | 94.111 | — | — | 94-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/services/core/ChatWindowRead94Test.kt` | 94.111 | — | — | 94-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/services/core/CompactionSendBoundaryTest.kt` | 70.94 | — | — | 70-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/platform/services/core/GroupPersonaAdmissionTest.kt` | 63.142 | — | — | 63-C |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/platform/util/TtsSegmenterTest.kt` | 87.115 | — | — | 87-C |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjectionTest.kt` | 70.100 | — | — | 70-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/HostedSearchDeliveryTest.kt` | 66.97 | — | — | 66-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/HostedSearchReplayTest.kt` | 66.97 | — | — | 66-C |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/MultiServiceManagerConfigRefreshTest.kt` | 64.122 | — | — | 64-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/PatchBytePreservationTest.kt` | 91.93 | — | — | 91-E |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/PersonaRequestProjectionTest.kt` | 63.154 | — | — | 63-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/SummaryPromptPipelineTest.kt` | 70.99 | — | — | 70-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolDeliveryBudgetTest.kt` | 69.118 | — | — | 69-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolExecutionLifecycleTest.kt` | 69.116 | — | — | 69-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolLedgerDeliveryTest.kt` | 69.119 | — | — | 69-E |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/enhance/ToolResultPublicationTest.kt` | 69.117 | — | — | 69-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryExtraction67Test.kt` | 67.95 | — | — | 67-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryQueue67Test.kt` | 67.94 | — | — | 67-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/library/MemoryRebuild67Test.kt` | 67.97 | — | — | 67-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ConfigAdmissionTest.kt` | 64.121 | — | — | 64-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/DeepSeekWebSearchCardinalityTest.kt` | 66.93 | — | — | 66-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/InferenceAdmissionBoundaryTest.kt` | 64.126 | — | — | 64-F |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MediaRequestCompletenessTest.kt` | 62.134 | — | — | 62-F |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/MnnAttachmentPreparationTest.kt` | 62.133 | — | — | 62-E |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchIntegrityTest.kt` | 66.90 | — | — | 66-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RotationPositionTest.kt` | 64.124 | — | — | 64-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/RustResponsesRoomToolIntegrationTest.kt` | 69.136 | 28.129 | — | 28-A 仅验 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ToolPkgUsageFold65Test.kt` | 65.124 | — | — | 65A |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/QueuedTtsPlaybackTest.kt` | 87.107 | 13.153 | W050@1026 | W050 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/RealtimeTerminal87Test.kt` | 87.117 | — | — | 87-E |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayEngineTest.kt` | 87.124 | — | — | 87-G |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/relay/RelayLifetime87Test.kt` | 87.125 | — | — | 87-H |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/SpeechClient87Test.kt` | 87.105 | — | — | 87-B |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/api/voice/TtsStreamingAudioTest.kt` | 87.116 | — | — | 87-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserLibraryTransactionTest.kt` | 78.107 | — | — | 78-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/runtime/UserscriptTabStateStoreTest.kt` | 77.100 | — | — | 77-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/storage/UserscriptUpdateSourceTest.kt` | 77.97 | — | — | 77-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/storage/UserscriptValueCommitTest.kt` | 77.97 | — | — | 77-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/ui/WebSessionUserscriptUiStateStoreTest.kt` | 77.101 | — | — | 77-E |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/browser/userscript/UserscriptPageStatusPolicyTest.kt` | 77.98 | — | — | 77-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/chat/DirectAttachmentAdmissionTest.kt` | 62.127 | — | — | 62-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/chat/UserMediaDisplayTest.kt` | 62.138 | — | — | 62-G |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/engines/codex/CodexCompactionReceiptTest.kt` | 70.104 | — | — | 70-E |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookClock73Test.kt` | 73.109 | — | — | 73-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookDialog73Test.kt` | 73.123 | — | — | 73-G |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookInput73Test.kt` | 73.105 | — | — | 73-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookLifecycle73Test.kt` | 73.117 | — | — | 73-E |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookReplay73Test.kt` | 73.115 | — | — | 73-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/toolpkg/HookReply73Test.kt` | 73.113 | — | — | 73-C |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/ChatContentIntegrityTest.kt` | 95.120 | — | — | 95-C |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualAnswerEngineTest.kt` | 95.116 | — | — | 95-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/extensions/plugins/visualanswer/VisualPreferenceCommitTest.kt` | 95.116 | — | — | 95-B |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PackageManagerRefreshLifecycleContractTest.kt` | 72.119 | — | — | 72-E |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgCandidateIdentityTest.kt` | 72.103 | — | — | 72-A |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgLoadOrderTest.kt` | 72.104 | — | — | 72-B |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgManagerTest.kt` | 72.118 | — | — | 72-D |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/ToolPkgRegistryLifecycleTest.kt` | 72.119 | — | — | 72-E |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/imagegeneration/LocalImageTransferLifecycleTest.kt` | 81.108 | — | — | 81-F |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicBackupPreviewTest.kt` | 84.100 | — | — | 84-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicLibraryCommitTest.kt` | 84.100 | — | — | 84-C |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicListBackupTest.kt` | 84.98 | — | — | 84-A |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicLocalLibraryTest.kt` | 84.99 | — | — | 84-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/player/MusicPlaylistDuplicatesTest.kt` | 84.99 | — | — | 84-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/player/PlayerCompanionSearchTest.kt` | 85.83 | — | — | 85-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/player/PlayerDanmakuClockTest.kt` | 85.77 | — | — | 85-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/player/PlayerShieldLedgerTest.kt` | 85.80 | — | — | 85-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/player/PlayerTrackIntentTest.kt` | 85.78 | — | — | 85-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/CompositeFileBindingTest.kt` | 91.87 | — | — | 91-B |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ExternalTurnReceiptTest.kt` | 80.99 | — | — | 80-C |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/MemoryQueryCursorsTest.kt` | 68.108 | — | — | 68-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/NonLocalWriteGuardTest.kt` | 91.88 | — | — | 91-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/ProviderWindowIntegrityTest.kt` | 91.94 | — | — | 91-F |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/SandboxTextContractTest.kt` | 91.89 | — | — | 91-D |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchToolsTest.kt` | 92.102、92.108 | — | — | 92-A |
| 单 · 有 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearchTest.kt` | 92.114 | 40.162 | — | PR40-D 仅验 |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/TextOriginGuardTest.kt` | 91.86 | — | — | 91-A |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/TextReceiptIntegrityTest.kt` | 91.95 | — | — | 91-G |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/tools/mcp/McpSessionLifecycleTest.kt` | 74.105 | — | — | 74-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/runtime/workflows/WorkflowPlanReconciliationTest.kt` | 71.131 | — | — | 71-C |
| 单 · 缺 | `apps/android/src/test/java/com/kiyori/ui/common/composedsl/ComposeEdit73Test.kt` | 73.121 | — | — | 73-F |
| 单 · 有 | `crates/kiyori_search_jni/src/lib.rs` | 92.114 | 40.166 | W064@1117 | W064 仅验 |
| 单 · 有 | `crates/kiyori_search/src/lib.rs` | 92.107 | 40.161 | — | PR40-C |
| 单 · 有 | `crates/kiyori_search/src/tests.rs` | 92.107 | 40.161 | — | PR40-C |
| 单 · 有 | `docs/doc-src/contracts/android_rust_runtime_boundary.md` | 92.114 | 40.160、45.341 | W064@1114 | W064 仅验 |
| 复 · 有 | `docs/doc-src/contracts/extensions_workspace.md` | 75.105、76.86 | 45.336 | W019@741 | W019 |
| 单 · 有 | `extensions/office_suite/dist/shared/runtime.js` | 79.104 | — | — | 79-D 仅再生 |
| 单 · 有 | `extensions/office_suite/resources/runtime/kiyori_office/office.py` | 79.110 | — | — | 79-G |
| 单 · 有 | `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py` | 79.106 | — | — | 79-F |
| 单 · 有 | `extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py` | 79.105 | — | — | 79-E |
| 单 · 有 | `extensions/office_suite/resources/runtime/kiyori_office/paths.py` | 79.103 | — | — | 79-C |
| 单 · 有 | `extensions/office_suite/resources/runtime/kiyori_office/protocol.py` | 79.99 | — | — | 79-B |
| 单 · 有 | `extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py` | 79.105 | — | — | 79-E |
| 单 · 有 | `extensions/office_suite/resources/runtime/kiyori_office/readers/pptx_reader.py` | 79.112 | — | — | 79-I |
| 单 · 缺 | `extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py` | 79.98 | — | — | 79-A |
| 单 · 有 | `extensions/office_suite/resources/runtime/kiyori_office/validate.py` | 79.111 | — | — | 79-H |
| 单 · 有 | `extensions/office_suite/src/shared/runtime.ts` | 79.104 | — | — | 79-D |
| 单 · 有 | `extensions/types/files.d.ts` | 92.103 | — | — | 92-B |
| 单 · 有 | `libraries/dragonbones/cpp/JniBridge.cpp` | 83.90 | 41.137 | W069@1140 | W069 |
| 单 · 有 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesController.kt` | 83.90 | 41.137 | W069@1142 | W069 |
| 单 · 有 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt` | 83.90 | 41.137 | W069@1141 | W069 |
| 单 · 有 | `libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt` | 83.91 | 41.143 | — | 41-I 仅验 |
| 单 · 有 | `libraries/mmd/src/main/cpp/Saba/Viewer/Viewer.cpp` | 83.95 | — | — | 只读 |
| 单 · 有 | `libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdGlSurfaceView.kt` | 83.95 | — | — | 83-E |
| 单 · 有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt` | 82.88 | — | — | 82-A |
| 单 · 有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogSummary.kt` | 82.93 | — | — | 82-B |
| 单 · 有 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt` | 81.85 | — | W070@1147 | W070 仅验 |
| 单 · 有 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/GenerationLogStoreTest.kt` | 82.88 | — | — | 82-A |
| 单 · 缺 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/GenerationLogSummaryTest.kt` | 82.93 | — | — | 82-B |
| 单 · 缺 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ModelDeliveryReceiptTest.kt` | 81.89 | — | — | 81-A |
| 单 · 缺 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ModelMoveReceiptTest.kt` | 81.96 | — | — | 81-C |
| 单 · 缺 | `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/ModelTransferBoundaryTest.kt` | 81.94 | — | — | 81-B |
| 单 · 有 | `libraries/reader/app/build.gradle.kts` | 53.158 | 1.149、2.207、9.145、21.171、27.154 | W025@829 | W025 |
| 单 · 有 | `libraries/reader/app/src/androidTest/java/io/legado/app/feature/reader/platform/googlecurl/GoogleCurlRendererDeviceTest.kt` | 52.101 | — | — | 52-C |
| 单 · 有 | `libraries/reader/app/src/androidTest/java/io/legado/app/feature/reader/platform/ioscurl/IosCurlRendererDeviceTest.kt` | 52.101 | — | — | 52-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/api/controller/BookController.kt` | 56.132 | 21.177 | W025@831 | W025 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/App.kt` | 56.132 | 18.239 | W055@1061 | W055 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt` | 56.130 | — | — | 56-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssArticleDao.kt` | 57.121 | — | — | 57-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssReadRecordDao.kt` | 57.122 | — | — | 57-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssSourceDao.kt` | 57.119 | — | — | 57-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/dao/RssStarDao.kt` | 57.124 | — | — | 57-G |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheCleanupRepository.kt` | 55.129 | — | — | 55-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookCacheMaintenanceRepository.kt` | 55.128 | — | — | 55-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookImportRepository.kt` | 53.136 | — | — | 53-B |
| 复 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookRepository.kt` | 53.158、55.136、56.132 | 21.177、21.183 | W025@830 | W025 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/BookSourceCheckRepository.kt` | 54.132 | — | — | 54-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/CacheBookDownloadRepository.kt` | 55.127 | — | — | 55-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/DefaultMangaReaderSession.kt` | 58.111 | — | — | 58-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/MangaLocalEngine.kt` | 59.104 | — | — | 59-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/LocalMangaLoader.kt` | 58.110 | — | — | 58-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaChapterPageLoader.kt` | 58.110 | — | — | 58-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderActionRepository.kt` | 58.110 | — | — | 58-B |
| 复 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/MangaReaderDataRepository.kt` | 56.132、58.109 | — | — | 58-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcr.kt` | 59.102 | — | — | 59-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrConfigRepository.kt` | 59.106 | — | — | 只读 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrProtocol.kt` | 59.106 | — | — | 只读 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaPageComposer.kt` | 59.101 | — | — | 59-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationImages.kt` | 59.101 | — | — | 59-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt` | 59.100、59.110 | — | — | 59-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssArticleRepository.kt` | 57.121 | — | — | 57-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssFavoriteRepository.kt` | 57.124 | — | — | 57-G |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssReadRecordRepository.kt` | 57.122 | — | — | 57-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceEditRepository.kt` | 57.119 | — | — | 57-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/RssSourceImporter.kt` | 57.118 | — | — | 57-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/SearchContentRepository.kt` | 51.163 | — | — | 51-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/data/repository/WebDavReadingProgressRepository.kt` | 56.128 | — | — | 56-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/di/appModule.kt` | 59.102 | — | — | 59-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/gateway/MangaReaderDataGateway.kt` | 58.109 | — | — | 58-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/gateway/MangaTranslationGateway.kt` | 59.100 | — | — | 59-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/gateway/ReadingProgressGateway.kt` | 56.128 | — | — | 56-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/CacheMaintenanceRules.kt` | 55.128 | — | — | 55-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaReaderSessionModels.kt` | 58.111 | — | — | 58-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/manga/MangaTranslation.kt` | 59.110 | — | — | 只读 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudPlaybackQueue.kt` | 60.101 | — | — | 60-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/ReadAloudSpeechModels.kt` | 60.101 | — | — | 60-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/model/readaloud/SpeechVoiceRouter.kt` | 60.101 | — | — | 60-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/BatchCacheDownloadUseCase.kt` | 55.127 | — | — | 55-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/CacheBookChaptersUseCase.kt` | 55.127 | — | — | 55-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/ChangeBookSourceUseCase.kt` | 55.129 | — | — | 55-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/DeleteBooksUseCase.kt` | 55.129 | — | — | 55-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/GetReadingProgressUseCase.kt` | 56.128 | — | — | 56-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCase.kt` | 51.156 | — | — | 51-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/UploadReadingProgressUseCase.kt` | 56.128 | — | — | 56-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderTtsBridge.kt` | 60.112 | — | — | 60-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaGlossarySheet.kt` | 59.103 | — | — | 59-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationContract.kt` | 59.103 | — | — | 59-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/manga/translation/MangaTranslationViewModel.kt` | 59.103 | — | — | 59-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt` | 51.165 | — | — | 51-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcher.kt` | 51.163 | — | — | 51-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelection.kt` | 51.164 | — | — | 51-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentation.kt` | 51.157 | — | — | 51-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderPageTransition.kt` | 52.99 | — | — | 52-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt` | 52.100 | 39.345 | — | 52-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/feature/rss/source/RssSourceImportViewModel.kt` | 57.118 | — | — | 57-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/help/AppWebDav.kt` | 56.128 | — | — | 56-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/help/book/BookExtensions.kt` | 53.136 | — | — | 53-B |
| 复 · 有 | `libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt` | 53.135、55.135、56.132、58.115 | — | — | 53-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/CastSpeechOverlay.kt` | 60.101 | — | — | 60-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/RegexCastSplitter.kt` | 60.101 | — | — | 60-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/VoiceAudition.kt` | 60.121 | — | — | 60-G |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudAudioStore.kt` | 60.111 | — | — | 60-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudBgmPlayer.kt` | 60.120 | — | — | 60-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/playback/ReadAloudEffectPlayer.kt` | 60.120 | — | — | 60-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF6Book.kt` | 53.147 | — | — | 53-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/lib/mobi/KF8Book.kt` | 53.147 | — | — | 53-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDav.kt` | 56.121、56.127 | — | — | 56-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/lib/webdav/WebDavFile.kt` | 56.121、56.127 | — | — | 56-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeRule.kt` | 54.129 | — | — | 54-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadQueue.kt` | 55.124 | — | — | 55-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadRepository.kt` | 55.128 | — | — | 55-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/CacheDownloadStateStore.kt` | 55.124 | — | — | 55-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/cache/ExplicitCacheBookFifo.kt` | 55.125 | — | — | 55-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBook.kt` | 55.125 | — | — | 55-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/CacheBookModel.kt` | 55.124 | — | — | 55-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt` | 53.148 | — | — | 53-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt` | 53.136 | — | — | 53-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBookImportPlanner.kt` | 53.136 | — | — | 53-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/MobiFile.kt` | 53.154 | — | — | 53-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt` | 53.154 | — | — | 53-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt` | 53.146 | — | — | 53-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/localBook/UmdFile.kt` | 53.154 | — | — | 53-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadAloud.kt` | 60.102 | 17.248 | W049@1019 | W049 |
| 复 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt` | 53.158、55.136、56.132 | 21.177 | W025@833 | W025 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/rss/Rss.kt` | 57.120 | — | — | 57-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserByRule.kt` | 57.120 | — | — | 57-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/rss/RssParserDefault.kt` | 57.120 | — | — | 57-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/VideoPlay.kt` | 57.145 | — | — | 只读 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookChapterList.kt` | 54.130 | — | — | 54-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/model/webBook/BookContent.kt` | 54.131 | — | — | 54-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt` | 60.103 | — | — | 60-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt` | 55.126 | — | W055@1066 | W055 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt` | 60.110 | — | W055@1067 | W055 |
| 复 · 有 | `libraries/reader/app/src/main/java/io/legado/app/service/readaloud/ReadAloudBookSession.kt` | 56.132、60.104 | — | — | 60-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/service/TTSReadAloudService.kt` | 60.103 | — | — | 60-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageViewModel.kt` | 55.127 | — | — | 55-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/import/local/ImportBookViewModel.kt` | 53.136 | — | — | 53-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaPageSpread.kt` | 58.113 | — | — | 58-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderContract.kt` | 58.112 | — | — | 58-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderInteraction.kt` | 58.113 | — | — | 58-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt` | 58.113 | — | — | 58-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt` | 58.112 | — | — | 58-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAloudDelegate.kt` | 60.102 | 17.248 | W049@1020 | W049 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookContract.kt` | 56.129 | — | — | 56-C |
| 复 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt` | 51.171、52.109、56.132 | 8.133、13.137、39.348 | W072@1171 | W072 |
| 复 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookLoadDelegate.kt` | 53.154、56.132 | — | — | 53-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt` | 52.109 | — | W073@1187 | W073 仅验 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt` | 56.132 | — | W073@1190 | W073 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt` | 56.129 | — | — | 56-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadContentEditDelegate.kt` | 53.135 | — | — | 53-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadingProgressSyncDelegate.kt` | 56.129 | — | — | 56-C |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ContentEditSheet.kt` | 53.135 | — | — | 53-A |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt` | 55.136 | 34.5111 | W025@836 | W025 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt` | 57.143 | — | W074@1198 | W074 |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesCompose.kt` | 57.122 | — | — | 57-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssArticlesViewModel.kt` | 57.121 | — | — | 57-D |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortRouteScreen.kt` | 57.122 | — | — | 57-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/article/RssSortViewModel.kt` | 57.122 | — | — | 57-E |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesScreen.kt` | 57.124 | — | — | 57-G |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/favorites/RssFavoritesViewModel.kt` | 57.124 | — | — | 57-G |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/ReadRssViewModel.kt` | 57.123 | — | — | 57-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadRouteScreen.kt` | 57.123 | — | — | 57-F |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/edit/RssSourceEditViewModel.kt` | 57.119 | — | — | 57-B |
| 单 · 有 | `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/VoiceAuditionButton.kt` | 60.121 | — | — | 60-G |
| 单 · 有 | `libraries/reader/app/src/main/res/values/strings.xml` | 51.175 | — | — | 只读 |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/data/dao/ProgressDavCommitTest.kt` | 56.130 | — | — | 56-D |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/DefaultMangaReaderSessionTest.kt` | 58.111 | — | — | 58-C |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/engine/UnavailableMangaLocalEngineTest.kt` | 59.104 | — | — | 59-E |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/LocalMangaLoaderTest.kt` | 58.110 | — | — | 58-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/MangaChapterRefreshTest.kt` | 58.110 | — | — | 58-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/MangaReaderOpenTest.kt` | 58.109 | — | — | 58-A |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaCloudOcrTest.kt` | 59.102 | — | — | 59-C |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaPageComposerTest.kt` | 59.101 | — | — | 59-B |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationImagesTest.kt` | 59.101 | — | — | 59-B |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepositoryTest.kt` | 59.100 | — | — | 59-A |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/RssOriginTransactionTest.kt` | 57.119 | — | — | 57-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/RssPageCommitTest.kt` | 57.121 | — | — | 57-D |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/SearchContentRepositoryTest.kt` | 51.163 | — | — | 51-C |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/data/repository/SourceCheckSampleTest.kt` | 54.132 | — | — | 54-D |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/domain/model/readaloud/CastRouteAndOffsetTest.kt` | 60.123 | — | — | 60-A |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/domain/usecase/RelocateMarkingTargetUseCaseTest.kt` | 51.156 | — | — | 51-A |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/embedded/ReaderProfileIdentityTest.kt` | 60.123 | — | — | 60-E |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/feature/manga/translation/MangaTranslationViewModelTest.kt` | 59.103 | 2.207 | — | 59-D 串 02-D |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigatorTest.kt` | 51.165 | — | — | 51-E |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSearchMatcherTest.kt` | 51.163 | — | — | 51-C |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/selection/ReaderSelectionTest.kt` | 51.164 | — | — | 51-D |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/source/ReaderTitleSegmentationTest.kt` | 51.157 | — | — | 51-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/transition/ReaderTurnWindowTest.kt` | 52.99 | — | — | 52-A |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/ReaderTurnDispatchTest.kt` | 52.100 | — | — | 52-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/ReaderTurnInterruptionTest.kt` | 52.100 | — | — | 52-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/feature/reader/ReaderTurnStackTest.kt` | 52.101 | — | — | 52-C |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/feature/rss/source/RssImportTargetTest.kt` | 57.118 | — | — | 57-A |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/help/ProgressDavDecisionTest.kt` | 56.128 | — | — | 56-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/AudioDownloadCommitTest.kt` | 60.123 | — | — | 60-D |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/help/readaloud/playback/ReadAloudAuxTrackTest.kt` | 60.123 | — | — | 60-F |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/lib/webdav/ProgressDavResponseTest.kt` | 56.127 | — | — | 56-A |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/analyzeRule/RuleChainParityTest.kt` | 54.129 | — | — | 54-A |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheBookModelResumeTest.kt` | 55.124 | — | — | 55-A |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheBookMutationTest.kt` | 55.129 | — | — | 55-F |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheChapterAttemptTest.kt` | 55.124 | — | — | 55-A |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheCoordinatorOrderTest.kt` | 55.125 | — | — | 55-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheDispatchReceiptTest.kt` | 55.127 | — | — | 55-D |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/CacheOfflineReadbackTest.kt` | 55.128 | — | — | 55-E |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/ArchiveImportCommitTest.kt` | 53.136 | — | — | 53-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/EpubCacheFailureTest.kt` | 53.135 | — | — | 53-A |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/EpubCrossResourceTest.kt` | 53.148 | — | — | 53-E |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/Kf6SectionMapTest.kt` | 53.147 | — | — | 53-D |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/Kf8LastSectionTest.kt` | 53.147 | — | — | 53-D |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalFormatRevisionTest.kt` | 53.154 | — | — | 53-F |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalInputLifetimeTest.kt` | 53.154 | — | — | 53-F |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/LocalRebindIdentityTest.kt` | 53.136 | — | — | 53-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/TxtSourceCommitTest.kt` | 53.135 | — | — | 53-A |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/TxtSplitBoundsTest.kt` | 53.146 | — | — | 53-C |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/localBook/TxtWindowReadTest.kt` | 53.146 | — | — | 53-C |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/rss/RssAddressTest.kt` | 57.120 | — | — | 57-C |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/webBook/ContentPageCommitTest.kt` | 54.131 | — | — | 54-C |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/model/webBook/TocPageIdentityTest.kt` | 54.130 | — | — | 54-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/service/CacheBookCommandTest.kt` | 55.126 | — | — | W055 待补登 |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/service/CastRefreshPositionTest.kt` | 60.123 | — | — | 60-B |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/service/readaloud/ReadAloudDavReceiptTest.kt` | 60.123 | — | — | 60-C |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/service/ReadAloudMediaInputTest.kt` | 60.123 | — | — | W055 待补登 |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/cache/manage/CacheMaintenanceRulesTest.kt` | 55.128 | — | — | 55-E |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaPositionCommitTest.kt` | 58.112 | — | — | 58-D |
| 单 · 有 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaReaderInteractionTest.kt` | 58.113 | — | — | 58-E |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/manga/MangaViewportCommitTest.kt` | 58.113 | — | — | 58-E |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReaderDavMenuTest.kt` | 56.129 | — | — | 56-C |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/ui/book/read/ReaderSearchWindowTest.kt` | 51.171 | — | — | W072 待补登 |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/ui/rss/article/RssReadProjectionTest.kt` | 57.122 | — | — | 57-E |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/ui/rss/favorites/RssFavoriteCommitTest.kt` | 57.124 | — | — | 57-G |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/ui/rss/read/RssDetailIdentityTest.kt` | 57.123 | — | — | 57-F |
| 单 · 缺 | `libraries/reader/app/src/test/java/io/legado/app/ui/widget/components/VoiceAuditionRequestTest.kt` | 60.123 | — | — | 60-G |
| 单 · 有 | `libraries/reader/modules/book/src/main/java/me/ag2s/umdlib/umd/UmdReader.java` | 53.158 | 35.132 | W010@634 | W010 仅验 |
| 单 · 缺 | `tools/example_packages/office_roundtrip.test.mjs` | 79.98 | — | — | 79-A |
| 单 · 有 | `tools/local_image_generation/native/anima_flexible_cache_test.cpp` | 82.98 | — | — | 82-D |
| 单 · 有 | `tools/local_image_generation/native/anima_flexible_cache.hpp` | 82.98 | — | — | 82-D |
| 单 · 有 | `tools/local_image_generation/native/anima_flexible_pipeline.hpp` | 82.98 | — | — | 82-D |
| 单 · 有 | `tools/nightmare_mobile/integration.py` | 81.85 | — | W070@1148 | W070 仅验 |
| 单 · 有 | `tools/nightmare_mobile/test_integration.py` | 82.89 | — | — | W070 待补登 |
| 复 · 有 | `tools/nightmare_mobile/ui_adaptation.py` | 81.85、82.89 | — | W070@1144 | W070 |
| 单 · 有 | `tools/webtoapp/test_integration.py` | 82.84 | 16.137、17.258、26.147 | W028@861 | W028 仅验 |

## 3. 制度性与根因诊断

**先核数据入口，再核消费结果。** 12:136、61:95–104、67:112、70:93–95、94:112–119 共同限制 W030/61A。原严格升序读在 `apps/android/src/main/java/com/kiyori/data/repository/ChatHistoryManager.kt:4373-4385`。W039 只合成员详情与重试，67-D 另验未在缓存的已选项，70-A 验摘要首行，94-A 验整组同戳、双向边界与失败后原窗不变。不得以数据库一条成功代签四种结果。39:332、357 提到的旧数据单维护意见统一进 W030，不另发。

**冻结、受理、发布分开验。** 62:127–132 的普通回合与 63:142–158 协作。W052 冻结会话、选择修订、回复和有序附件，63-C 唯一持协调及历史委托，63-D 持请求组装。W020 在 `apps/android/src/main/java/com/kiyori/platform/services/core/MessageProcessingDelegate.kt:1047-1075` 所在文件合两篇差量，只接准备完成的普通输入。群聊由 63-C 先占槽核名册，准备成功才等待绑定，回读后写一次。拒绝、权限变化或取消均不得误清新稿。已确认事实保留，未知绝不重发。62-D 只自持拟建 DirectAttachmentAdmissionTest，联验 V62-05/09 与 V63-01/06/11，原 EnhancedAIService 只读。

**编辑责任和新案接线有不同范围。** 50:186、444、914–919、1573 对照 34:5110、5117 和 71:112–133。W003 后只交 W036。914 是调度日期、时区和受理，915 是配置显示、编辑与往返，916 为仓储，917 是编辑恢复入口，918 是修订与未提交状态，919 为原拟建节点恢复测试。纠正 914、915、917、918 的 CI 用途文字，CI 只交 W001。71 仅向 916 → 914 → 915 → 916 交仓储、计划、表单和确认差量，后三个路径不新增改。71-C 的计划对账不替代 T34-01 的全串日期、旧形状和歧义时区反例。应用内工作流不得改托管工作流权限。

**旧图继续用原件追溯。** 相对报告库 work，以下旧案只提供证据，不迁移处理状态。

| 原工作稿与行 | 交叉裁决 |
| --- | --- |
| 20261226-blueprint-a-subprocesses/blueprint.md 146–149、487–493、534–541、734 和 20261226-blueprint-d-ui-gaps/blueprint.md 5、78–87 | R02-02、04、05、06 给 A/RA3、W074；W01-03 给 WA4，W02-01、02、W03-01、W05-01 给 WA5，工坊均 W075。D 只验单击、换行、语义、窄屏。G01-01 归 D/W076，A 只预检。D 的 S04-01 接 93-C。 |
| 20261226-blueprint-b-arch-deadcode/blueprint.md 243、2553–2566、2632 | 原 129 保留，49 撤除删除许可。S002 交 94-B，V052 留折痕双边界。B591 交 91-D 串行复核，39 的 M18 接 73-F、M26 只向 52-B 交断言；不改锁摘要，不把导入处理并入功能改动。 |
| 20261226-blueprint-c-docs/blueprint.md 20–46 | C 和 PR45 各条按权威源归并，W019 持扩展合同，D30 交 PR40-B/W064。94-D 仅自有列表局部 README 及断言，保留来源和旧 ABI，禁止修改根双语 README。 |
| 20261226-blueprint-e-perf-apk/blueprint.md 7–54 | 同步复测运行时、收缩、ABI 和日志。旧 Debug 样本、Nightly、Release 不互作净收益，26-E 两图仅另案对照，不得作为清理写单。 |

## 4. 发现清单（Findings）

本篇只计四项交接缺口。旧 F 的产品行为和严重度不重复记账，未观察到实际重复施工或误报通过。

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F98-01 | P2 | `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:520-526,550-554` | 06:138 与 50:939 将同一拟建测试列入不同包。并取两个目录会分离保存后读取失败和删除回执，按短类名不能分辨 | 目录改写缺撤销记录 | 低 | R48-02/10，W038 单写 |
| F98-02 | P2 | `apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:164-168,300-311`、`apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:895-899` | 34:5103 按首文件同包定位，W036、W011 只有生产锁。71-C 对账和 89:98 的退核用例通过仍不能证明日期解析、时钟跳变。四个错误用途还会把工作流派入 CI | 生产入口与断言归属混列 | 低 | R48-03/09/10，拒绝重排和直连 |
| F98-03 | P2 | `apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:933-942`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:436-441` | 62:121、133 拟建类后缀嵌套。169、170、174 的通配在只落地 MNN 一类时也可能非零，真实空文件与读取失败、过期草稿仍漏验 | 把选中数当预期类身份 | 低 | R48-02/03，禁止假成功 |
| F98-04 | P2 | `tools/nightmare_mobile/integration.py:171-174`、`tools/nightmare_mobile/ui_adaptation.py:924-931,940-946`、`tools/nightmare_mobile/test_integration.py:88-90,102-102` | 82:89 交 W070 的现有测试不在 50:1144–1153，W028@861 同名但对象不同。只跑旧断言不能覆盖新开档次序，按尾名派单可能越模块 | 生成源、适配测试与输出没有一并登记 | 低 | R48-04/10，原版与输出只读 |

## 5. 分阶段打磨与重构方案

以下均为拟建交接表，相对报告库根。四单只写各自一份文件，不修改产品、旧报告、台账或正式目录。100 负责合并派发，99 只消费验收条件。未获实施授权时停在建议记录。

| 单、唯一负责人、对应键 | 唯一拟建文件 | 一期固定输入 | 二期串行修正 | 三期验收与撤回 |
| --- | --- | --- | --- | --- |
| 98-A 文件治理，F98-01 → V98-01 | `work/full-audit-2026-12-26/review/vault-test-path.tsv` | 绑定 F06-02/G044、V06-02/03、旧名与 W038@939 | 旧名状态置撤销，目标保持拟建，补回两个独立回执 | 回放保存成功后读错及单删一次。双名命中撤新签收，保留两断言 |
| 98-B 调度治理，F98-02 → V98-02/03 | `work/full-audit-2026-12-26/review/owner-purpose.tsv` | 绑定 F34-01/G262、03/G264，另含 F71-06/G548 与 89 的退出证据 | 明列 W036 六用途与 W011 两类时钟证据，向 100 分别申请补测路径，不能覆盖 71/89 自有测试 | 日期与退出分别回放，任一错派撤该增量，保留原 W 边界，绝不重发工作 |
| 98-C 证据治理，F98-03 → V98-04 | `work/full-audit-2026-12-26/review/attachment-classes.tsv` | 固定 F62-02/G471、04/G473 各自源集、完整类名与用例 | 按 V62-03/04/08、06 分列期望集，联验保留其他依赖类 | 用单类缺失负例验证，误收撤该批结果，类和样本不跨借 |
| 98-D 适配治理，F98-04 → V98-05 | `work/full-audit-2026-12-26/review/nightmare-adaptation.tsv` | 绑定 F82-01/G627、W070 与精确测试路径、原始输入摘要 | 先补登记现有脚本，再由 W070 统一合适配差量与顺序断言，82-A 只接存储端 | 两次生成对照及失败样本独立签收。失败先撤调用，再撤适配增量与登记，原日志、锁和旧稿保留 |

接口建议 `resolve(path, source, requestedAction, oldW, assertion) → readOnly / delegate / pending / reject`。按保护对象、生成入口、既有精确锁、单一候选依次裁决。相同提交内先接口后消费者，验收逐原 V；失败暂停发放、撤受影响签收，再按真实依赖逆序撤当次差量，不修改历史数据或覆盖用户改动。

## 6. 兼容性、风险与红线核对表

| 约束 | 可接收范围与强制停止条件 |
| --- | --- |
| R48-01/05 | `apps/android/build.gradle.kts:459-459,498-507,580-580` 的 com.ai.assistance.operit、com.kiyori 和变体后缀保留，自有 APK 0.1.0/1、自有库 0.1.0，市场值 1.12.2+2 单列。辅助身份、com.ai.assistance.operit.terminal、历史路由、Java/AIDL/JNI、回调、Parcelable 顺序、ToolPkg/MCP、.operit/config.json、既有存储协议冻结。兼容 Kotlin 仅保身份做已列内部维护，如 76-D，不能改注册或描述符。 |
| R48-02/03 | 既有 Shell、权限、文件会话、PlayerSession、浏览器、下载、天气、账号、记忆、工具各自单一所有者。旧代只退自有资源，未知提交不重放，已知 Responses ID 只续原响应。禁止伪造完成、静默换模型、直连或回退，取消清理后传播，敏感信息入库前脱敏。 |
| R48-04 | 48-C/W028 撤 09-E、20-F、21-E、T25-A、26-D 各 6/7/3/5/3，共 24。仅 `tools/webtoapp/integration.py` 和 `tools/webtoapp/test_integration.py` 收合同允许的嵌入适配与校验。上游、upstream.json、source-patches.json 均冻结，已登记五处不外推。业务或协议超界另审。W008 只按生成源再生，独立 shell 保留 com.webtoapp、不依赖宿主。 |
| R48-04 延伸 | reader 不依赖 app。Nightmare 的 com.abrah.nightmare、MainActivity、HarnessViewModel、原执行器、Foxlet、存储、原始快照、来源锁、生成 Kotlin 和构建输出都不手写。W070 仅自有适配与获准集成，禁以生成替换绕过上游审查。终端只核父仓。 |
| R48-06 | `apps/android/build.gradle.kts:1618-1622`、`apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90-91,1402-1404`。W024/21-B 先由原 kapt 导出 schema 37 并验新建、逐边升级、同版重开，独立候选才评 Room KSP。ObjectBox 5.4.2、模型 ID、UID 与 default.json.bak 不动。题库双库同代，保留 FTS、暂停、草稿和保密。恢复先静默、同卷暂存和回读，失败保留日记、旧件和未决副本。 |
| R48-07/08 | 保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、模型、AAR、local.properties、.venv、离线能力、许可、署名、协议夹具、本地 work 恢复记录及 docs/TODO/history。忽略输入缺失只阻相应验收。根 README 双语另案先记录读者、理由、权威来源、排版和双语核对。 |
| R48-09/10 | 候选不自证，可信策略检查事件、来源和精确对象。技术流程只读，禁持久凭据。设备、签名、受限输入、远端、真实服务及发布分别授权。旧图无删除许可，未核路径和生成来源一律停写。 |

## 7. 防退化制度与自动化守卫设计

1. 由 98-A 以仓库、候选、规范路径和动作建键，记录撤销名。对 700 项逐一核旧 W，42 个重复路径只留一个持有人或明确只读。拒绝未核别名、同一文件两写者、同一旧键不同目标、目录授权及保护对象写入。例：W038 下唯一 components 路径可候审，两个目录同时列入必拒。
2. 98-B 对应用内调度与 CI 分表校验路径前缀和任务用途。允许 W036 只收 Android 工作流，拒绝 CI 用途或 71 新增后三文件。W011 时间样本按开始、预算、最后探测与退出同代检查；清理样本通过不补探活缺证。
3. 98-C 以候选、模块、变体、完整类名、方法、样本及原 V 联合取证。预期用例集合须非空且逐一执行成功，旧 XML、跳过、仅编译、其他类同尾命中均拒绝。98-D 检查生成源、相对目录、确切脚本及结果摘要，拒绝同名跨模块、来源漂移和二次生成不同。
4. 99 保留 388+423 个领域原 V 的状态及各治理验证，合跑只复用同候选同环境记录。100 仅在明确路径、旧锁、前置样本和回滚点齐备后提出施工。人员、候选、许可或来源变更均先重新核对，本地交接表不得成为产品 CI 的运行依赖。

## 8. 后续实测与 `verification_pending` 清单

仅供后续授权的开发机。命令从产品根执行，先核 HEAD、原 W 审批、可用 JDK/SDK、模块依赖、指定输入与隔离夹具。拟建测试尚不存在。命令均未执行，实际完整类名须与获准源码声明一致。缺输入、无权运行或无新鲜执行记录保持待验。

| 单元 | 状态 | 前提、命令与样本 | 通过与失败标准 |
| --- | --- | --- | --- |
| V98-01 | verification_pending | F98-01，W038 核准拟建类且旧目录未建。先 `git ls-files "*ArchiveVaultPresentationTest.kt"`，候选入索引后只应一条。再 `.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.feature.files.components.ArchiveVaultPresentationTest" --no-daemon`。假保存后读错、单删、忙时返回 | 仅新包执行，写入与刷新分辨、单删一次、忙时不重交。双包、误称回滚、泄漏合成敏感字段或缺 V06-03 的独立模态证据均不签 |
| V98-02 | verification_pending | F98-02，W036 补登 T34-01 且 71-C 拟建类就绪。`.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.runtime.workflows.WorkflowSpecificTimeContractTest" --tests "com.kiyori.runtime.workflows.WorkflowPlanReconciliationTest" --no-daemon`。四种旧形状、尾随、日期越界、夏令时歧义、相同计划 | 合法往返一致，歧义保留原值并拒绝，相同计划无重排。改 CI、误判禁用、重复受理或缺任一套均失败 |
| V98-03 | verification_pending | F98-02，W011 补登两套拟建类，使用假时钟、假进程、探针对照。`.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.platform.network.MihomoReadinessClockTest" --tests "com.kiyori.platform.network.MihomoRetirementTest" --no-daemon`。前后调钟、TUN 未绪、迟到退出 | 预算后不再发起探测，未证退出不启新核，迟到只结算自身。空跑、跨代清理或仅测退核均失败 |
| V98-04 | verification_pending | F98-03，62-A/E 拟建两个类，假工具和本地模型替身。`.\gradlew.bat :app:testDebugUnitTest --tests "com.kiyori.platform.services.core.AttachmentPreparationTest" --tests "com.kiyori.runtime.api.chat.llmprovider.MnnAttachmentPreparationTest" --no-daemon`。真空文件、读取失败、切会话、视频无帧及有效首帧，另给收集器一份只有 MNN 类的合成清单 | 两类预期方法各有实跑，失败不替换旧稿，必需媒体缺失不推理。单类清单必须拒收，任一缺类、误放或跨稿即失败 |
| V98-05 | verification_pending | F98-04，W070 已补登现有脚本，新增断言尚未实现。隔离本地完整锁定来源、仓库虚拟环境就绪。`.\.venv\Scripts\python.exe -B -m unittest discover -s tools/nightmare_mobile -p test_integration.py`。连续两次生成、旧轮已封口后新轮参数异常、取消、health | 测试来自正确模块，原始来源不动，两次结果一致，新轮先开档且失败不污染旧轮，取消等待后再封口，health 不建档。漏断言、错模块或手改输出即失败。设备和存储另验 V82-02/07 |

### 可核验源码摘录

#### F98-01 · vault.save 后再读取

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:520-523`

```kotlin
                            withContext(Dispatchers.IO) { vault.save(updated) }
                            records = withContext(Dispatchers.IO) { vault.read() }
                            editing = null
                            feedback.show("密码已加密保存")
```

保存已执行而后续读取可另行失败。W038 拟建的唯一测试要覆盖这个切点，不能用同名的历史确认测试或另一个包的结果代交。

#### F98-01 · vault.delete 后再读取

`apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt:550-553`

```kotlin
                            withContext(Dispatchers.IO) { vault.delete(record.id) }
                            records = withContext(Dispatchers.IO) { vault.read() }
                            revealedIds = revealedIds - record.id
                            selectedIds = selectedIds - record.id
```

删除后的显示状态单独更新。V06-02 验写入次数和错误语义，V06-03 另验模态层。两条不能因共用类被同时勾销。

#### F98-02 · enqueueUniqueWork 的受理目标

`apps/android/src/main/java/com/kiyori/runtime/workflows/WorkflowScheduler.kt:164-168`

```kotlin
        workManager.enqueueUniqueWork(
            getWorkName(workflowId),
            ExistingWorkPolicy.REPLACE,
            workRequest
        )
```

这里操作的是 WorkManager 的工作名和替换策略，支持把 W036 的调度路径与 CI 入口分离。能发出请求不证明已接受或可重复执行。

#### F98-02 · launchMihomoProcess 的探活窗口

`apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt:895-899`

```kotlin
            val deadline = System.currentTimeMillis() + READINESS_TIMEOUT_MILLIS
            var controllerReady = false
            while (System.currentTimeMillis() < deadline && process.isAlive) {
                if (controllerVersionIsReady(active) && (tunSession == null || controllerTunIsReady(active))) {
                    controllerReady = true
```

时钟与进程存活共同影响就绪判定，还需控制器和可选 TUN。退核证明无法覆盖调时反例，T34-03 的测试单独待登。

#### F98-03 · 工作区文件提及的内容读取

`apps/android/src/main/java/com/kiyori/platform/services/core/AttachmentDelegate.kt:940-942`

```kotlin
        val content = (result.result as? FileContentData)?.content.orEmpty()
        val boundedContent = boundWorkspaceMentionContent(content)
        return buildString {
```

这里只取载荷并为空值提供空内容。必须独立验证真实空文件与读取失败的区别，此断言属于 62-A。

#### F98-03 · MNN 视频首帧入列

`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:436-441`

```kotlin
                if (caps.isVisual && allowVision) {
                    val frame = extractVideoFrame(file)
                    if (frame != null) {
                        tempFiles.add(frame)
                        parts.add("<img>${frame.absolutePath}</img>")
                    }
```

视频首帧有效才入列，属于另一条预处理路径。62-E 的该测试即使全过，也不能证明 62-A 的工作区读取或草稿发布。

#### F98-04 · Nightmare 的 adapt 调用

`tools/nightmare_mobile/integration.py:171-174`

```python
        if p.suffix == ".kt":
            t = adapt(relative, data.decode("utf-8").replace("\r\n", "\n"))
            t = re.sub(r"(?<!android\.)\bR\.(\w+)\.(\w+)",
                       lambda m: "R." + m[1] + "." + mapping.get((m[1], m[2]), m[2]), t)
```

适配器先接原 Kotlin 文本，再做资源映射。新增校验跟随自有适配链，不能手改来源或生成副本。

#### F98-04 · generationLogs.begin 的参数求值

`tools/nightmare_mobile/ui_adaptation.py:924-928`

```python
        try {
            if (label != "health") generationLogs.begin(label, canvas.workflow.toJson(nodeTypes),
                quickModelRows.filter { it.selected }.joinToString("\\n") {
                    "${it.spec.id} · ${it.spec.label} · " + com.abrah.nightmare.embedded.installedModelDetails(it)
                }, com.abrah.nightmare.embedded.GenerationLogStore.environment(getApplication()))
```

这里是适配器内生成的 Kotlin 片段。非健康探测任务在调用前求值，顺序验收必须覆盖前一轮已结束、这一轮求值失败的样本。

#### F98-04 · 适配夹具的顺序断言

`tools/nightmare_mobile/test_integration.py:88-90`

```python
        backend = sources['java/com/abrah/nightmare/BackendProcess.kt']
        self.assertLess(backend.index('GenerationLogStore.get(it).append("后端", line)'), backend.index('output.addFirst(line)'))
        self.assertLess(owner.index('generationLogs.append("应用", text, error = bad)'), owner.index('log.add(0, LogLine'))
```

现有测试已检查两个日志事件的次序。它与工坊同名脚本分属两个模块，补充开档、采样收尾的断言须先把本文件补入 W070。

#### F98-04 · resourceSampling 的收尾

`tools/nightmare_mobile/ui_adaptation.py:940-944`

```python
                    resourceSampling?.cancel()
                    resourceSampling?.join()
                }
                if (label != "health") generationLogs.end(
                    if (cancelled || (label == "batch" && cancelBatch)) "已取消"
```

原顺序包含取消、等待、按条件封口，适配核验不得删去其中任一步。设备端持久化及故障回放仍用 82-A 的独立证据。
