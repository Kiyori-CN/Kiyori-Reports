---
id: "36"
wave: 8
title: "7 语种真·国际化闭环与全仓硬编码中文抽取方案"
category: "国际化闭环、Lint/死代码/架构长尾与 Rust 原生层"
scope: ["**/*.kt", "apps/android", "libraries/nightmare", "libraries/reader", "libraries/webtoapp", "tools/localization", "tools/nightmare_mobile", "tools/webtoapp"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-dsh-ui-gaps", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-a-subprocesses-fusion"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 3
verification_pending_items: 8
---

# 36 7 语种真·国际化闭环与全仓硬编码中文抽取方案

## 1. 审计目标、范围、前置基线与扫描方法

优先解决会影响用户选择的文字。首启权限页同一个按钮随状态在两组资源间切换，其中一组被全部排除在翻译之外。另有 774 个常规键缺相同五种译文。两组须分开排期。即便补齐它们，直接写在 Kotlin 里的按钮、独立进程使用的语言环境、工坊的内联词典仍须分别核验。本轮只交静态证据，不改变产品、权限、语言选项或运行时。

**增量边界。** 以下路径以报告库为根。`work/20261226-wave0-ui-audit/plan.md:165,319–321` 已列共享组件 G06-01、生成模块 N01。`work/20261226-blueprint-d-ui-gaps/blueprint.md:5–6,23,69,108` 承接 17 键、文件大小过滤、七语和窄屏标准。`work/20261226-blueprint-a-subprocesses/blueprint.md:257–276,381,530` 已处理图片生成启动、抽屉、语言提交以及工坊语言准入和 ms/id 缺口。17 键仅在基数中出现，新增缺口单列。既有适配器、初启时序、日志及文件过滤不重新派单。

同轮 `work/full-audit-2026-12-26/reports/02_unit_test_parallelism_and_mapping.md:168` 已管测试映射，`work/full-audit-2026-12-26/reports/06_dsh_go_ui_coverage_gaps.md:98` 管组件状态，`work/full-audit-2026-12-26/reports/11_accessibility_talkback_and_touch_targets.md:105–119` 管语义与热区，`work/full-audit-2026-12-26/reports/34_null_safety_exceptions_and_date_locale_audit.md:146` 管时间格式。此处只做文字来源、分母、格式和长文案约束。下文除明确说明外均为产品仓相对路径。

**静态口径。** 按总索引基线用 PowerShell、rg 读文本。未运行项目脚本、Lint、构建、测试、设备或网络，未读取缺失的终端内部。`settings.gradle.kts:26–60` 确定项目映射。`apps/android/src/main/res/xml/locales_config.xml:2–10`、`apps/android/src/main/java/com/kiyori/platform/util/LocaleUtils.kt:18–30,64–83` 确定 zh、en、ko、es、ms、id、pt-BR。system 是选择策略，in 与 pt 是历史别名。`apps/android/build.gradle.kts:615–629,1189–1205` 加入兼容源、禁语言拆分、保留 id/in、pt/pt-rBR 和 ru 等限定，保留一种语言的资源不等于在设置加一个选项。

- 文件全集用 `rg --files --path-separator / -g '*.kt'`。对 `rg -n --path-separator / -g '*.kt' '[一-鿿]' .` 按文件和行去重。H 为 U+4E00–9FFF 行，C 为去前导空白后以 `//`、`/*` 或 `*` 开头的行，L 为排除 C 后同一行双引号对内含该区字符的行，允许反斜杠转义。日文汉字、样例和内联注释可能入列，扩展汉字、Unicode 转义、多行文本及间接引用可能漏掉。C 也会误收星号开头的表达式。
- A 取 L 内直接紧接 `Text/BasicText/stringResource/setText/setTitle/setMessage/setContentTitle/setContentText/showSnackbar/showToast` 调用起始（允许 `text =`）、`Toast.makeText` 的第二实参或 `contentDescription/stateDescription/errorDescription =` 的字面量。B 在余行找 `title/label/text/message/subtitle/description/hint/placeholder/confirmText/dismissText/buttonText/emptyText/positiveText/negativeText/errorMessage/supportingText/actionLabel =` 紧接字面量。名称以单词边界开头，区分大小写。一行多处只记一次，A 优先。额外用相同规则补扫阅读 main 的 `AppText`，仅记录 A/B 之外的行，记为 **R**。完整文件与行清单见第 2 章末。
- XML 按实际根读取全部 `values*/*.xml` 顶层节点，用大小写敏感的（模块、限定符、资源类型、name）分组。统计 `string` 时隔离默认 `translatable="false"`，另算 `plurals` 和阅读 `string-array`。同名数组与字符串不覆盖。直接引用数仅计宿主 main/java、compatibility 下 kt/java 的 `R.string.键名` 文本，含可能的注释、外部 R，不能证明运行频率，也不能据零引用删除资源。所有比例为源码静态口径，不推断 APK 最终资源表。

## 2. 现状量化画像与热点分布

### 2.1 Kotlin 文案从哪里进入界面

每行互斥。文件列为总文件数，L 文件和候选文件分列。候选指 A 或 B。宿主 main 扣掉 7 个资产模板。辅助项按路径先于测试分桶，包括 buildSrc 及其测试、tools、scene 上游、模板。其他库含阅读 book/rhino、辅助 APK 与桥接库。工坊替换表见 `tools/webtoapp/integration.py:22–42,258–265,293–296`，排除 19 个上游被替换文件及 4 个 fdroid 文件，计入 12 个 google 适配文件。独立壳只列其自身源码，共用上游输入不重复计。候选池保留生成前输入，生成脚本内插的 Kotlin 不在 kt 文件分母。

| 范围 | 文件 | H 行 | C 行 | L 文件 | L 行 | A 行 | B 行 | 候选文件 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| apps/android main | 2426 | 37652 | 15517 | 921 | 21245 | 2307 | 3122 | 362 |
| apps/android compatibility | 215 | 2913 | 1970 | 44 | 709 | 19 | 39 | 8 |
| nightmare 本地 | 16 | 182 | 51 | 8 | 131 | 26 | 0 | 3 |
| nightmare upstream/app | 216 | 6 | 3 | 2 | 3 | 0 | 0 | 0 |
| nightmare foxlet | 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| reader app main | 1961 | 14925 | 12197 | 350 | 2253 | 14 | 300 | 59 |
| reader app comic | 12 | 45 | 43 | 0 | 0 | 0 | 0 | 0 |
| webtoapp 本地 | 32 | 411 | 110 | 11 | 301 | 48 | 75 | 3 |
| webtoapp upstream/app 剩余 | 831 | 1624 | 219 | 117 | 1248 | 0 | 2 | 1 |
| 其他库与辅助 APK | 98 | 437 | 341 | 10 | 94 | 0 | 13 | 3 |
| **候选池小计** | **5826** | **58195** | **30451** | **1463** | **25984** | **2414** | **3551** | **439** |
| 测试源集 | 2406 | 10465 | 2698 | 712 | 7181 | 121 | 286 | 129 |
| 辅助项 | 58 | 66 | 47 | 8 | 19 | 0 | 0 | 0 |
| 工坊 Strings 与 A–E 词典 | 6 | 7190 | 0 | 5 | 7170 | 0 | 0 | 0 |
| 工坊替换和 fdroid | 23 | 29 | 0 | 1 | 29 | 0 | 0 | 0 |
| 工坊独立 upstream/shell | 5 | 18 | 0 | 4 | 18 | 0 | 0 | 0 |
| **全仓** | **8324** | **75963** | **33196** | **2193** | **40401** | **2535** | **3837** | **568** |

候选池 A 共 282 个文件。按完整路径用 PowerShell `Sort-Object File` 排序，再按行号取 A、B 各自序列第 50、150、250…项。A 的 24/24 可见展示表达式，包括 `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt:317` 同行操作名和按钮，须只改展示。B 的 36 个样本中 6 个连续样本（2450–2950）为工具描述，其余 30 个保留复查，含搜索词、示例和图表。此为系统抽样，目录聚集，不能据以外推准确率。`apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPromptsInternal.kt:3050–3057` 的 ToolPrompt 与 `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt:369` 的 ToolParameterSchema 是反证。两文件 B 合计 519+85=604，先整体隔离复核。5965 行减这两文件得 5361 行待分流，另有 R 8 行、5 文件（净增 2 文件）。均非唯一键数。L 中另有 20019 行未命中 A/B，不能据此放行所有自定义控件。

| 热点目录（宿主以 apps/android/src/main/java/com/kiyori/ 为根） | 文件 | L 行 | A | B | 候选文件 |
| --- | ---: | ---: | ---: | ---: | ---: |
| app | 96 | 2351 | 274 | 696 | 41 |
| runtime（含上述两文件） | 677 | 4114 | 41 | 711 | 29 |
| feature/files | 67 | 1159 | 296 | 94 | 27 |
| feature/documents | 97 | 1887 | 298 | 91 | 34 |
| feature/toolbox/screens/questionbank | 18 | 1200 | 197 | 191 | 8 |
| feature/browser | 54 | 786 | 79 | 239 | 27 |
| feature/chat | 240 | 1120 | 78 | 201 | 31 |
| feature/settings | 86 | 659 | 41 | 236 | 20 |
| feature/anime | 39 | 835 | 239 | 7 | 19 |
| feature/toolbox/screens/ffmpegtoolbox | 19 | 802 | 129 | 87 | 8 |
| feature/toolbox/screens/imageprocessing | 7 | 476 | 101 | 39 | 5 |
| feature/player | 24 | 412 | 64 | 76 | 12 |
| feature/toolbox/screens/performance | 8 | 295 | 48 | 89 | 6 |
| integration | 82 | 546 | 31 | 41 | 13 |
| libraries/reader/app/src/main/java/io/legado/app/ui | 804 | 863 | 13 | 283 | 47 |

直接抽取例包括 `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:94,147,157` 的 QbImportSubPage（全文件 A/B 为 63/58），`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioInspectorPanels.kt:351,365,511` 的 EditInspector（68/32），`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorToolPanels.kt:354,439,476` 的 CropGeometryPanel（66/19）。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt:562,787` 亦有 46/56 行，先逐项区分用户可见标签、节点名和规则值。`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:108,156,165` 的救援导入、导出是展示文字，但须在兼容边界内单独审查，不能随目录替换。

### 2.2 源集、语言与有效键

| 来源 | values 默认 | 其他限定与本地覆盖 | 实际解析边界 |
| --- | --- | --- | --- |
| :app，apps/android/src/main/res（156 份 values XML） | 中文 8609 string，剔 138 剩 8471 | en 8492 条中 8471 可翻译。es、id、ko、ms 各 7718 条中 7697。pt 1567，pt-rBR 7205 中 7184。night、night-v27、night-v29、v27、v29 没有字符串 | pt-BR 先查巴西后查通用，覆盖 7697。其余目标无匹配时按 Android 资源配置查找，单一目标 locale 且无其他覆盖时落默认中文，不假定转英文 |
| :nightmare，libraries/nightmare/src/main/res（18 XML） | 英文 18 | zh、ru、es、id、ko、ms、pt 各 18，v31 无字符串 | 自有资源七语均有来源，英语取默认，巴葡取 pt。独立语言由模块设置确定 |
| :nightmare，libraries/nightmare/upstream/app/src/main/res（5 XML） | 英文 1388 | zh、ru 各 1387，均只差 app_name。各目录另有 9 个复数键 | 生成时各减 7 个支持入口，预计 1381/1380/1380。没有 es、id、ko、ms、pt 专属上游资源，未匹配时取英文默认，不能用本地 18/18 代表整个模块 |
| :reader，libraries/reader/app/src/main/res（37 XML） | 英文为主，4206，剔 13 剩 4193 | zh 4，zh-rCN 4190、zh-rTW 3074、zh-rHK 3070，后三者各含 1 个默认排除键。night 无字符串 | CN 的 4189 加通用 4 覆盖 4193。TW 3073 已含这 4 个，HK 3069 可补 4。无 en、es、id、ko、ms、pt 目录，英语用默认，另外五语也只能依赖默认或系统匹配。数组另计 |
| :webtoapp，libraries/webtoapp/upstream/app/src/main/res（4 XML） | 1 个不可译 app_name | 本地 main 未见 values 文字，生成输入无语言目录 | 文字主源是 Kotlin 词典。壳和宿主不可互换计数 |

**宿主。** pt 与 pt-rBR 交集 1054，通用独有 513，巴西独有 6130。交集 210 个值文本不同，按地区优先，不应用通用副本覆盖。例如 `apps/android/src/main/res/values-pt/kiyori_account.xml:44` 对应 `apps/android/src/main/res/values/kiyori_account.xml:43`。五语归并后覆盖的集合完全一致，7697/8471（90.86%），每语少 774 个，3870 个空单元。缺键中 761 个默认值含汉字，另 13 个含名称、格式或单位等需审。732 个键有 899 次直接引用。扣 G06 的 17 个后，757 个增量键、3785 个单元、715 个有引用的键。单查 strings.xml 只能看到其中 92 个缺键，其余 682 个在 15 份文件。按首个缺键定位如下。

| 默认文件与首个缺键行 | 缺键 | 含汉字 | 有直接引用 |
| --- | ---: | ---: | ---: |
| `apps/android/src/main/res/values/strings_assistant_workspace.xml:3` | 130 | 130 | 121 |
| `apps/android/src/main/res/values/strings_settings_reimagined.xml:3` | 125 | 125 | 108 |
| `apps/android/src/main/res/values/strings_toolbox_manager.xml:2` | 122 | 122 | 121 |
| `apps/android/src/main/res/values/strings.xml:4396` | 92 | 92 | 85 |
| `apps/android/src/main/res/values/ki_voice_tts.xml:2` | 92 | 85 | 88 |
| `apps/android/src/main/res/values/ki_toolbox.xml:2` | 48 | 47 | 48 |
| `apps/android/src/main/res/values/strings_subagent.xml:88` | 38 | 38 | 38 |
| `apps/android/src/main/res/values/ki_voice_profiles.xml:2` | 25 | 24 | 25 |
| `apps/android/src/main/res/values/ki_sherpa_model.xml:2` | 24 | 23 | 24 |
| `apps/android/src/main/res/values/strings_dsh_components.xml:3` | 17 | 17 | 17 |
| `apps/android/src/main/res/values/execution_timeline.xml:3` | 17 | 17 | 16 |
| `apps/android/src/main/res/values/strings_smoke.xml:2` | 15 | 15 | 13 |
| `apps/android/src/main/res/values/ki_display_tasks.xml:2` | 14 | 11 | 14 |
| `apps/android/src/main/res/values/strings_toolbox_refactor.xml:3` | 13 | 13 | 12 |
| `apps/android/src/main/res/values/ki_studio.xml:3` | 1 | 1 | 1 |
| `apps/android/src/main/res/values/kiyori_engines.xml:189` | 1 | 1 | 1 |

**排除键反查。** 138 个默认不可译键全部含汉字。115 个独占 `apps/android/src/main/res/values/strings_onboarding_redesign.xml:4–124`，115 个均有引用，共 120 次。另 2 个是 `apps/android/src/main/res/values/strings_legal_documents.xml:4,32` 的协议与隐私正文。余 21 个在 `apps/android/src/main/res/values/strings.xml:535,6224–6257`，六种非中文实际都提供了这些键，含 `apps/android/src/main/res/values-en/strings.xml:6729,6748`。故按全部 string 原始分母，英语缺 117，其他五语各缺 891。不要把 115×6=690 个首启单元混入常规缺口或用“不可译”豁免用户操作。

**生成与进程反证。**

- `libraries/nightmare/build.gradle.kts:9–11,54–65,73` 追加生成目录。`tools/nightmare_mobile/integration.py:132–141,265–276` 加 nightmare_ 前缀，`tools/nightmare_mobile/ui_adaptation.py:12–37` 移除支持条目并调整格式，原七条见 `libraries/nightmare/upstream/app/src/main/res/values/strings.xml:1269–1275`。`libraries/nightmare/lint.xml:3–7` 是第三方豁免，作用域会同时盖住本地漏译。`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareLocales.kt:11–25` 和 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt:43–58` 确认使用独立 tags，不能把相同 APK 当成相同 Context。
- `libraries/reader/app/build.gradle.kts:66–72` 只给 comic 加 Kotlin 和资产。`libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderLocale.kt:16–45` 优先取宿主快照，未提供时才读阅读配置。显式 zh-HK 也转繁体台湾，HK 目录计数不等于该入口会选 HK。英文实例见 `libraries/reader/app/src/main/res/values/strings.xml:7–11`，通用补项见 `libraries/reader/app/src/main/res/values-zh/embedded_strings.xml:3–6`。另有 string-array 默认 75（含 1 不可译）、CN 33、TW 18、HK 13，`libraries/reader/app/src/main/res/values/array_values.xml` 占 22，先区分显示数组与存储值，不能用条数差当漏译。
- `libraries/webtoapp/build.gradle.kts:11–18,34–41,49` 和 `tools/webtoapp/integration.py:248–296` 生成代码与重命名资源。`libraries/webtoapp/upstream/app/src/main/res/values/strings.xml:3–9` 明示内联词典。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/Strings.kt:44–56` 委托 A–E，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsA.kt:9–20` 展示一组。A–E 的 `when (Strings.lang)` 分别为 1006、547、547、607、1377，共 4084 处，十种枚举的箭头文本各 4084 次（聚合计数不证明逐块或译义正确）。宿主七语中 zh/en/ko/es/pt 有对应分支，pt 不区分巴西。`apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppLauncher.kt:15` 传 tag，`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:219–237` 对 ms、id/in 走 ENGLISH。不要与 `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/LanguageManager.kt:24–38` 的 fromCode 未匹配取 CHINESE 混淆。`libraries/webtoapp/shell/build.gradle.kts:106,194,477–484` 独立模板过滤 zh/en/ar，不能用它推导宿主或加入宿主资源。

### 2.3 格式、数量与长标签

对 XML InnerText 跳过 `%%`，匹配 `%(?:(\d+)\$)?[-#+ 0,(<]*\d*(?:\.\d+)?([sd])`。显式位置保留，隐式按普通序列编号。比较（位置、类型、出现次数）多重集，再看出现顺序。本轮仅覆盖小写 s/d 子集，未实现完整 Formatter 的 `<` 复用、日期、浮点与其他类型，未推断动态实参或译义。对每个目标与默认的共有可译 string 取任一侧命中。

| 对照 | 含 s/d 的键对 | 有编号顺序变化 | 位置类型多重集差异 |
| --- | ---: | ---: | ---: |
| app en | 1213 | 4 | 0 |
| app es、ko 各 | 1102 | 4 | 0 |
| app id、ms、合并 pt-BR 各 | 1102 | 5 | 0 |
| nightmare 本地各非默认组 | 1 | 0 | 0 |
| nightmare 上游 zh、ru 各，剔生成排除项 | 270 | 0 | 0 |
| reader zh-rCN | 347 | 0 | 0 |
| reader zh-rHK、zh-rTW 各 | 234 | 0 | 0 |

宿主共 6723 个可比键对、27 次顺序变化。五语各有 111 个格式键缺失，无法参与比较。`apps/android/src/main/res/values/strings.xml:3619` 的 missing_card_entry_action_message 是 %1$s 后 %2$d，`apps/android/src/main/res/values-en/strings.xml:3367` 先 %2$d 后 %1$s。`apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatHistorySettingsScreen.kt:515–519` 仍传 displayName、stat.chatCount，顺序正确。额外 21 个不可译但有译文的键中，`apps/android/src/main/res/values-ko/strings.xml:5879` 把总页数放在当前页前，也保留了 1d、2d、3s。`libraries/nightmare/upstream/app/src/main/res/values/strings.xml:237` 的“30% slower”会被宽正则匹配成 s，生成适配器已设 formatted=false。不要报告为运行时异常。

`apps/android/lint-baseline.xml:2190–2216` 起共 86 个 PluralsCandidate，均指英文 strings.xml。按名字回查当前 values-en 全部 string，14 个已不在集合，72 个仍在，69 个有直接引用，另外 3 个 api_key_pool_keys_count、api_key_pool_large_hint、file_count 需查间接使用。基线旧行号如 chat_model_count 从 28 变 23。14 个离开当前集合的名字为 `chats_assigned_to_character, chats_group_updated, chats_unbound_from_card, current_chats, file_dialog_delete_multiple, file_manager_items_selected, files_selected, free_usage_counter, free_usage_later_tip, free_usage_wait_days, gemini_network_timeout_retry, workspace_changes_more, workspace_hours_ago, workspace_minutes_ago`。不能推定已修或直接重置基线。

- 已有保护。app 七组各 21 个复数键，中文/英文各 42 项，西语/巴葡各 63，韩语/印尼语/马来语各 21，共 273 项，逐键各数量分支 s/d 序列与默认一致。`apps/android/src/main/res/values-en/strings.xml:5985` 和 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:962–963` 已示范。Nightmare 英文 `libraries/nightmare/upstream/app/src/main/res/values/strings.xml:480–490` 的单数可省略数值，俄语 one 还涵盖 21，`tools/nightmare_mobile/ui_adaptation.py:17–23` 已针对三个分享键补参数。允许有理由的省参，不要求所有语言机械复制英文。
- 需分流。`apps/android/src/main/res/values-en/strings.xml:203,205` 工作流操作是真数量，`apps/android/src/main/res/values-en/strings.xml:5272` 是流水线步骤编号，3265 行有会话与消息两个独立计数，一个 quantity 无法支配两个名词。现有纯数字占位检查三者都可能通过。
- 长语种以实际字符串预筛。`apps/android/src/main/res/values/strings.xml:1118,3502` 的全选与取消合计 4 字符。`apps/android/src/main/res/values-es/strings.xml:1233,2725` 合计 24，`apps/android/src/main/res/values-pt-rBR/strings.xml:827,2522` 合计 23。长度不等同像素。`apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:428–447` 横向内距各 16dp，两个无权重按钮先占宽，计数拿剩余空间。280dp 上界仅余 248dp 给整组，父容器还可能收窄。按钮有最小高度，允许增高，未证实截断。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:1399–1430` 已有全宽、最小高度和居中多行，是反例。

### 2.4 逐行抽取索引

按第 1 章口径，A、B 中保留待剔除的工具描述和兼容点以便复核。R 为阅读 AppText 增量。下表共 441 个文件，行号对应同一基线，空列为“—”。逐行派单前复查实际消费点、同一行多个字面量与来源约束。此表是调查范围，不授权批量替换。

| 仓库相对路径 | A 行号 | B 行号 | R 行号 |
| --- | --- | --- | --- |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt` | — | 119,128,135,207,247,316 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerExperienceSettings.kt` | — | 128,135,142,149,156,182,189,196,203,210,311,316,321,326 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/PlayerFloatingService.kt` | 180,311,322,373 | 238 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt` | — | 736,746,1065 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/BrowserCredentialVault.kt` | — | 267 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt` | 861 | 780,802,849 | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt` | 60,98,99,107,109,110 | — | — |
| `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt` | 108,156,165,185,210,217,224,248 | 137,139,192,195,203,265,266,267,268,312,345 | — |
| `apps/android/src/main/java/com/kiyori/app/KiyoriApp.kt` | 747,778 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/navigation/AccountWeb.kt` | 110,118 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/navigation/DeviceCodeActions.kt` | 55,59,60 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/navigation/LoginBrowserPicker.kt` | 96,99,108,121,122,126 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/AntigravityAccountPage.kt` | 212,214,217,225,243,334,409,416,469,496,511,514 | 66,154,180,253,262,289,292,346,355,372,424,426 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/CodexAccountsPage.kt` | 434,482 | 200,207,238,239,277,305,316,320,321,329,330,450,451,472,520,552,559,577,609,610,620,621,631,641,642,655,660,669,670,683 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/CodexSettingsPage.kt` | 219,315,325,332,338,358,526,527,532,925,1029,1031,1045,1055,1080,1098,1107 | 278,295,368,372,378,392,400,410,412,424,434,444,460,462,473,483,489,499,501,507,513,565,566,581,617,618,635,646,647,673,674,690,691,709,710,727,728,904,914,1020,1022,1071,1073,1122 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/ConnectedServicePages.kt` | 361,544 | 123,163,255,392,402,410,573,619,628,629,639,649 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/DshRuntimePage.kt` | — | 96,108,112,117,123,140,143,148 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/FileSizeFilterSheet.kt` | 41,45,60 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAdBlockSettingsPage.kt` | 840,845,1257,1363,1372,1588,1598,1607,1649,1675,1704,1736,1744,1785,1790 | 265,266,269,270,281,282,293,294,315,316,319,320,332,343,344,360,374,375,380,409,429,456,495,509,510,515,541,542,545,546,586,601,602,645,691,692,859,860,863,883,889,891,895,902,909,911,929,930,933,939,941,945,947,951,953,1017,1030,1039,1076,1299,1316,1321,1328,1333,1339,1346,1384,1463,1641,1667,1695,1696,1726 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt` | 885 | 541,551,711,712,721,740,741,749,753,754,763,764,773,774,796,797,1013,1018,1026 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBilibiliAccountSection.kt` | 306,307,308,422,455,478,486,488,494,495,499,500,510,519,520,548 | 248,249,258,354,355,356,357 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBrowserPasswordManagerPage.kt` | 483,486,538,592,604,635,640 | 115,122,123,126,127,149,206,212,265,266,272,363,380,447,452,493,565 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBrowserSettingsPage.kt` | 577,590,591,617,1300,1301,1303 | 150,151,155,156,160,161,165,166,170,171,177,178,182,183,187,188,192,193,198,199,206,207,211,212,217,218,223,224,231,232,236,237,241,242,248,249,253,254,262,263,267,268,272,273,277,278,282,283,289,290,294,295,301,302,306,307,311,312,317,318,917,923,929,930,1071,1077,1081,1082,1096,1106,1163,1170,1171,1175,1176,1183,1184,1193,1194,1197,1288,1311,1320 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBrowserTextSizePage.kt` | 175,209 | 68,74,75,82,83,127,134,224 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDoubaoAccountSection.kt` | 297,313,342 | 175,207,216,230,266,281,286,316,322,328,350,351,352,353 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriDownloadSettingsPage.kt` | — | 105,106,110,111,115,116,121,122,127,128,133,134,141,148,149,153,154,158,159,164,165,171,172,176,177,182,183,190,191,195,196,201,202,208,209,213,214,314,504,505,517,527,549,559,568,592,600,601,606,607 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomeManager.kt` | 92,102,103,124,139,143,148,155,165,167,188,189,192,193,209,210,211,212,249,250,278,302,310,325 | 242,304 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomePage.kt` | 389,390,539,773,774,786,788,883,884,1029,1035 | 383,459,465,477,490,505,550,633,644,655,666,677,690,702,710,721,731,802,855,898 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagementPage.kt` | 191,209 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt` | 450,462,472,479,485,495,501,503,504,505,507,521 | 473 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileSearchPage.kt` | 180,239,243,295,314,315,410,411,414,415,416 | — | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt` | 310,489,496,588,622,627 | 154,161,168,175,186,187,188,189,190,191,192,193,197,198,199,200,201,202,203,204,205,206,207,208,209,302,354,582 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMoreFeaturesSettingsPage.kt` | — | 75,76,80,81,87,88,94,95,101,102,110,111,115,116,122,123,129,130,138,139,143,144,170,171,177,178,185,186,190,191 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxyComponents.kt` | 119,158,248,257,262,267,273,428 | 492 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt` | 562,570,585,609,616,623,687,1027,1059,1113,1172,1238,1250,1309,1368,1377,1382,1441,1459,1587,1607,1752,1760,1767,1782,1789,1827,1830,1840,1851,1855,1879,1885,1894,1928,1929,1958,1959,1986,1987,2072,2081,2100,2117,2628,2785 | 787,794,805,812,833,834,861,872,886,908,909,912,928,929,956,957,1012,1021,1022,1150,1151,1160,1161,1230,1247,1294,1302,1354,1355,1430,1431,1438,1449,1450,1494,1544,1545,1574,1575,1582,1600,1622,1671,1844,1898,1913,1932,1946,1962,1975,1990,2008,2579,2587,2595,2603 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriPlayerSettingsPage.kt` | 923,1015,1260,1267,1268,1276,1279 | 214,215,246,247,280,281,323,324,345,346,367,368,407,414,428,435,442,563,564,739,807,808,809,916,1053,1054,1095,1096,1099,1100,1107,1108,1115,1131,1138,1155,1156,1159,1166,1182,1189,1205,1206,1214,1215,1218,1219,1225,1247,1248,1597,1603 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriRuntimePage.kt` | — | 143,146,172,175,182,193,279,283 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsHomePage.kt` | 882 | 205,213,221,268,275,302,310,317,324,338,345,352,359,401,547,592,680,711,742,752,758,766,770,771,781,782,790,791,800,801 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchCatalog.kt` | — | 99,109,119,129,147,149,167,169,209,269,277,279,287,289,297,299,307,309,317,319,327,329,339 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsSearchPage.kt` | 164,172,185,215,242 | 230,231 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSettingsUi.kt` | 412 | 393,406,508,522 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriStoragePathsPage.kt` | 356,367,389,495,600,653 | 157,169,170,173,183,193,204,205,208,217,228,229,232,248,249,252,253,262,268,269,278,284,297,330,337,342,396,420,470,479,512,517 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriVoiceCenterSettingsPage.kt` | 287 | 78,81,82,88,89,98,101,102,108,109,118,121,122,128,129 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/MinusOneQuickToolsPreferenceState.kt` | 71 | 41,59 | — |
| `apps/android/src/main/java/com/kiyori/app/ai/shell/ProductAccountUi.kt` | 122,123,131,136 | 155 | — |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt` | 175,177,321,879 | — | — |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriDataCleanupPage.kt` | 370,394,419,421 | 233,255,268,273,282,287,298,326,331,358,364 | — |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriHistoryDrawerHost.kt` | 145,146 | — | — |
| `apps/android/src/main/java/com/kiyori/app/shell/KiyoriMinusOneQuickToolsPage.kt` | 120,127,138,164,189,196,197,201,202,239,245,246,247,248,249,250,253,254 | 131 | — |
| `apps/android/src/main/java/com/kiyori/data/engines/ConversationChoiceWriter.kt` | — | 100,123,151 | — |
| `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageLibrary.kt` | — | 54,64,83,97,114,127 | — |
| `apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePack.kt` | — | 508,602,685,770,839 | — |
| `apps/android/src/main/java/com/kiyori/feature/about/screens/KiyoriOpenSourceLicensesPage.kt` | 233,325,415,420,433,437,505,512 | 207,213,220,237,245,285,307,308,392 | — |
| `apps/android/src/main/java/com/kiyori/feature/about/screens/OpenSourceLicenses.kt` | 433 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/agreement/screens/KiyoriAgreementScreen.kt` | 450,699,712 | 490,606,616 | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeCastContent.kt` | 27,31,32 | 36 | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeCollectionPage.kt` | 49,73,74,75,76 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeDetail.kt` | 84,123,126,136,143,151,162,165,195,228,230,242 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeDetailActions.kt` | 42,48,52 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeEpisodeContent.kt` | 51,57,58,84 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeImageSearch.kt` | 53,62,64,74,76,82 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeLibraryPages.kt` | 77,78,108,109,110,111,131,137,138,142,145,146,147,152,153,154,155,162,164,167,186,188,189,192 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeMinePage.kt` | 94,95,104,130,166,167,205,206,216,221,222,225,226,228,229,232,233,234,236,237,238 | 161 | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeProxyBridge.kt` | 267,341,366,391,393,397 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRuleEditor.kt` | 71,77,96,106,120,121,130,138,143 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeRulesPage.kt` | 79,85,169,224,232,237,242,255 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt` | 577,708,712,780,781,966,970 | 507,570,575 | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSearchUi.kt` | 69,76,79,83,84 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSourcePage.kt` | 165,170,175,200,201,252,263,267,287,312,330,376,417 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeStoragePage.kt` | 20,21,22,23,27,28,29,32,33,34,49,50,55 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSync.kt` | 303,310,311,312,313,317,318,329,341,342,346,348,349,350,352,359,362,365,366,367,368,371,372,373,374,386,387,388,393,394 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeSyncplayContent.kt` | 26,31,33,34,35,36,38,41,42 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeUtilityPages.kt` | 135,136,143,149,155,156,158,165,178,183,184,198,202,206,212,213,227,242,243,244,245,250,251,252,254,268,276,295,337,343,344,346,350,357,358,362,370,384,412,425,439,440,441,442,443,450,451,452,510,514,524 | 503 | — |
| `apps/android/src/main/java/com/kiyori/feature/anime/AnimeWatchContent.kt` | 108,147,148,221,257,261,264,279,281,328 | 151 | — |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliCommentsScreen.kt` | 119,125,153,179 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt` | 152,154,171,185,200,207,220,225,239,248,252,257,260,270,271,278,287,295,296,298,307 | 168,169,284,332 | — |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliFeedScreen.kt` | 135,136,138,139 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliLibraryScreen.kt` | 198,199,214,215,236,254,260,268,295 | 243,293 | — |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliPartSheet.kt` | 74,82,83,84 | 75,96 | — |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliSharedUi.kt` | 123,210 | 156 | — |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/BiliVideoCard.kt` | 86,130 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/bilibili/bangumi/BangumiScreen.kt` | 200,204,233,234,254 | 252 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/AddBrowserDownloadDialog.kt` | 209,253,293,294,308,309,322,413 | 148,324,325,331,332,357 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserConsoleSheet.kt` | 227,330,478,500,511,525 | 148,152,208,214,220,265,272,274,400,434,558 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserImageModeSheet.kt` | — | 39,49,50 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserPageTools.kt` | 306 | 287,342,348 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserSelectedTextTranslationDialog.kt` | 57,62,64,68,97 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserToolboxDrawer.kt` | — | 145 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationSettingsSheet.kt` | 96,181,190,217,227,237,313,333,358,359,372,378,383,411 | 89,112,113,288,335 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationUi.kt` | 311,315 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkDialogs.kt` | 128,136,156,168,178,194,242,455,624 | 245,316,627 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBookmarkSheet.kt` | 438,1011,1200,1224,1234,1239,1247,1310,1633 | 208,418,425,426,1005,1016,1075,1100,1253,1259,1313,1359,1510,1794,1796,1800,1802,1806,1807,1816,1824,1829,1834,1843 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserDiagnosticSheet.kt` | 346,604 | 274,280,287,298,382,388,394,401 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserImageViewer.kt` | — | 300,312,349,380 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserScreen.kt` | 819 | 1346,1366 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserSiteSettingsSheet.kt` | 648 | 91,92,97,98,104,105,110,111,116,117,123,124,129,130,135,136,141,142,147,148,154,155,160,161,166,167,172,173,179,180,185,186,191,192,282,283,375,462,499,530,536,543,554,587,614,620 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionBrowserTopBar.kt` | 283,289 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionDownloadDrawer.kt` | 303 | 366,511,550,558,649,650,691,835,1167 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionDownloadDrawerDialogs.kt` | 154,903 | 145,268,277,286,295,304,313,325,332,337,342,351,364,370,376,382,388,394,402,410,418,426,437,443,452,453,629,717,731,797,906 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionHistoryDialogs.kt` | — | 331 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionHistorySheet.kt` | 994,1451 | 531,565,985,1066,1074,1125,1244,1529 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionMediaCandidateSheet.kt` | 546,832 | 196,219,220,307,314,339,347,485,499,507,515,624,625,651,718,731,744,756,767,788,835 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionNetworkLogSheet.kt` | — | 555,605,613,826,832,833,839 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionPageSourceEditor.kt` | 443 | 435,822,840 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/WebSessionWebElementOverlays.kt` | 641,751,1020,1048,1078,1214,1219 | 139,163,187,577,593,619,625,634,644,648,707,713,725,731,737,743,830,837,850,855,861,1006,1023,1031,1032,1087,1104,1117,1124,1127,1142,1147,1148,1249,1252 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/appshell/KiyoriBrowserHome.kt` | 222,227 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserBottomBar.kt` | — | 125,132,139,225,251 | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserMenuDrawer.kt` | 432,450 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/browser/chrome/WebSessionBrowserTabOverview.kt` | — | 263,270,290 | — |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoCameraChrome.kt` | 411,414,417,494,496,525,636,694,698 | 577 | — |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoImageEditors.kt` | 177,302,304,311 | 285 | — |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoQuestionFloatingService.kt` | 98,101,103,116,128,255,281,285,323 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchScreen.kt` | 234,235,236,237,241,242,247,248,273,334,336,360,361,369,508,510,534,538,546,549,552,557,611,635,658 | 426,427 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatArea.kt` | — | 2375,2376,2381,2382,2387,2388,2393,2394 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistoryProjectDrawer.kt` | — | 1468,1592 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelector.kt` | — | 1347 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatHistorySelectorComponents.kt` | — | 823 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsLedgerComponents.kt` | — | 133,174,273,309,333,340,441,455,555,594,640 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/ChatStatisticsSheet.kt` | 994,1077,1080,1234,1264,1371,2051 | 304,307,310,319,427,436,446,524,550,566,582,613,954,1030,1045,1094,1208,1215,1246,1253,1382,1429,1438,1442,1451,1529,1908,1964,1989,2018,2103,2142,2151,2161,2262 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/LinkPreviewDialog.kt` | 331 | 252 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/PhoneAutomationChatCards.kt` | 439,685,699,1278,1291 | 169,673,889,930,1262,1333 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentSettingsSheet.kt` | — | 644,711,1046 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt` | 411,510,525 | 399,489,494 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/VirtualDisplayHeaderControl.kt` | 520,743,746,764,769,975,1075,1182,1797,1816,2328,2343 | 260,463,909,959,1010,1016,1056,1128,1156,1258,1266,1307,1737,1780,1837,1849,1856,1882,1890,1911,1926,1927,1935,1936,1952,1959,1979,2253 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/engine/EngineApprovalSheet.kt` | 178,209,245,388,389,398 | 165,196,377 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/PhoneAutomationResultCard.kt` | 1025 | 825,908,915,965 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/part/TraceTimelineDrawer.kt` | — | 372 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/EngineSlashCommands.kt` | — | 49,50,60,61,71,72,81,82,100,101,111,112 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt` | 940 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualCardRenderer.kt` | — | 719,844,866 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/components/visual/NativeVisualChartsAndLabs.kt` | — | 434,1029,1243,1312,1326,1340,1355,1365,1380,1390,1408,1743,1777,1786,1802,1810,2028,2041,2057,2058,2059 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/CodexWorkbenchRuntimeCard.kt` | 141,298 | 187,202,214 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt` | 436,446,1347 | 409,1601 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt` | 635 | 1693,1966,1967,1975,1983,1991 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt` | 413,422,843,847,962,1142,1156,1220,1225,1230,1605,1675,1682 | 395,400,440,452,482,488,493,597,602,627,657,830,1200,1277,1282 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt` | — | 913,932,1160,1258,1362,1365,1454 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/EnginePatchReview.kt` | 222 | 160 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceTextEditor.kt` | 74,78,104 | 58,64 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt` | 2196,2304,3047 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/viewmodel/ChatViewModel.kt` | 866,895,2345 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceFileSelector.kt` | — | 252 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceSetup.kt` | 835,836 | 481,508,519,531,532,540,541,549,550,565,571,604,605,615,652,767 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/CodeEditor.kt` | — | 254 | — |
| `apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/editor/KiyoriCodeEditorStudio.kt` | 362,596,672,681,699,747,759,775,778,850,866 | 538,751,789,835 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentAiPanel.kt` | 137,160,162,163,177,181,191,193,197,217,221,222,224,232,236,237,239,242,258,267,287,290,293,298 | 141,144,214,269 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentArchiveReader.kt` | — | 124 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentHomeScreen.kt` | — | 39 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentLibraryDrawers.kt` | 60,64,83,96 | 68 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentLibraryScreen.kt` | 186,214,220,279,281,282,283,284,285 | 174 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentModel.kt` | — | 111 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelControls.kt` | 93,108,201,208,211,237,252,253,276,283,284,285,330,331,342,343,345,359,367,381,384,422,432,435,452,464,466,471,485,486,487 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelImageCanvas.kt` | 83,84 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelInfo.kt` | 152 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelPresetEditor.kt` | 87,90,99,100,101,115,120,122,124,126,134,142,143,144,149,158,161,164,171,204,205 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStorage.kt` | — | 26 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStyleDrawer.kt` | 81,87,97,100,126,127,128,131,132,138,149,151,159,190,191,193,195,198 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeCharacterTools.kt` | 81,160,193,259,274,322 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt` | 696,769,933,1107,1109,1117,1207,1227,1229 | 183,191,831,833,835,841,843,851,853,857,859,861,863,865,888,1017,1021,1065,1069 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeHyperlinkDialog.kt` | 31,42,43,51,82 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeImageDrawer.kt` | 85 | 55,56 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReadModeDrawer.kt` | 85,86,87 | 43,44,61,62,72,73 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeReader.kt` | 199,206,215,217,233,237,255,263,269,273,275,282,284,289,290,295,297,1809,1810,1949,2021,2036,2068,2070,2077 | 2106 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeTableDialog.kt` | 50,101,140,165,183,184 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeTextImportUi.kt` | 20,23,25,31,33,36,37,40,43 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeTextIndex.kt` | — | 324,347,574,670 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeVisualReader.kt` | 62,88,100,109,142,152 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPageOutputsDialog.kt` | 23,25,26,39,40,46,48,49,50,51 | 30 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentPreview.kt` | — | 128,145,191,223 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentSearchScreen.kt` | 32,52 | 28 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentSettingsScreen.kt` | 55,106,108,109,110,111,112,113,131,133,134,141,142,153,161,164,168,169 | 46 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentTextCanvas.kt` | 83,146,519,680,693,695 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentTopBar.kt` | 79 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerDrawers.kt` | 266,478,520,548,738,778,801,819,839,902,905,909,922,924,989,999,1038,1056,1074,1078,1092 | 104,190,355,362,369,378,385,392,399,408,415,422,429,439,446,453,460,554,939 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerNavigation.kt` | 76,113,118,124 | 90 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerScreen.kt` | 516,518,523,524,529,530,533,540,541,760,1146,1147,1156,1157,1200,1202,1209,1214,1215,1418,1425,1431,1599,1610,1652,1723,1726,1728,1737,1743,1752,1753,1758 | 1293,1311,1496,1682,1700 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWindowsScreen.kt` | 159,165,166,168,169,170,171,173,174,175,177,178,181,182,183,184,185,186,187,188 | 85,86,102,103,106 | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkbenchHost.kt` | 262,296,297 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/documents/DocumentWorkspace.kt` | — | 565,573,817,964,1671,1821,1860,1932,1999,2036,2039,2349 | — |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/EngineToolConnectionPage.kt` | 123,160 | 104,105,110,132 | — |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PackageManagerScreen.kt` | 916,933,1010,1024,1598 | 911,928,941,1434,1448,1449,1474,1475,1562 | — |
| `apps/android/src/main/java/com/kiyori/feature/extensions/screens/PluginTabContent.kt` | — | 275 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerCategoryScreen.kt` | 258,260,295,324,325,360,379,382,384,392,393,394,497,714 | 317,330,334,335,339,340,689 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerContentHost.kt` | 78,79 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerImageViewer.kt` | 222 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/FileManagerScreen.kt` | 708,709,730,742,743,745,749,766,767,809,819,853,918,920,925,952,963,1012,1018,1028,1043,1044,1090,1091,1097,1424,1432,1460,1463,1471,1506,1513,1514,1534,1537 | 384,774 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/FileOpenWithDialog.kt` | 77,83,84,92,101,103,104,105,106,114 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileContextMenu.kt` | 241,242 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileListItem.kt` | 330 | 486 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerActionsUi.kt` | 61,63,68,74,75,137,141,143,145,206,208,210,229,231,234,237,251,295,296,327 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchivePasswordVaultUi.kt` | 222,233,242,334,426,439,759,813,818,983,993,999,1004,1020,1064,1076,1137,1138,1201,1231,1232,1235,1245,1246,1292,1309,1326,1327,1353,1368,1385,1386,1447 | 253,323,539,540,541,571,572,573,1148,1214,1220,1253 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerArchiveUi.kt` | 62,63,78,81,98,114,132,138,140 | 67,68,100 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerBrowseDrawers.kt` | 100,106,111,131,140,147,149,161,163,215,217,218,226 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCategoryChrome.kt` | 95,97,99,182,194,217,218,222 | 111,112,190 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerChrome.kt` | 243,454,474,483,492,501,573,660,661,662,756,867,869,871,879,883,890,997,1000 | 104,425,435,445,455,475,484,493,502,516,530,544,554,574,981,982,1051,1084 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerCopyUi.kt` | 62,63,78,119,149,174,177,179,191,209,235,255,262,283 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDirectoryError.kt` | 121,122,128,140 | 65,66,70,71,75,76,80,81 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerDualPane.kt` | 283,284,286 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHiddenDrawer.kt` | 64,66,93,96,102,103 | 39 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerHistoryDrawer.kt` | 39,41,42,56,58,63,64,65,66,94,100,101,104,106,107,108,109,112,113,122,136,142,143,144,145,146,153,154,155,156,159,160,161,162 | 84,85 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerNetworkDialog.kt` | 102,103,107,108,110,111,116,117,120,122,123 | 80,84 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerRenameDialog.kt` | 28,33 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerSmartSelectionDrawer.kt` | 137,146,215,223,256,264,277,309 | 84,124,164,165,188 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerStorageManagement.kt` | 115,129,130,131,132,133,137,143,145,158,159,225,294,308,349,350,369,421,427 | 183,328 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerToolboxDrawer.kt` | — | 32,40,48,56,63,71,86,100 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/KiyoriFileManagerMinimizedIndicator.kt` | 58 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/NewFolderDialog.kt` | 49 | 54,55 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/RuntimeSandboxStorageSheet.kt` | 159,162,298,381,396,537,700,740,750 | 144,184,375,376,390,391,404,422,428,442,494,529,540,546,575,621,644 | — |
| `apps/android/src/main/java/com/kiyori/feature/files/components/SearchDialogs.kt` | 70,72,87,89,93,103,105,112,113,116,117,123,128,185,203,258,259 | 77 | — |
| `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt` | — | 669 | — |
| `apps/android/src/main/java/com/kiyori/feature/github/GitHubDeviceLoginDialog.kt` | 83,86,132,133 | 139 | — |
| `apps/android/src/main/java/com/kiyori/feature/github/GitHubLoginWebViewDialog.kt` | 101,102,103,117,119,147,153,154,166,172,176,200,201,406,455,462 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerControls.kt` | 452,473,478,678,829 | 209,279,378,387,388,437,604 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerDanmakuSettingsUi.kt` | 178,185,186,191,193,245,255,273,286,381,402,403,404 | 251,253,266,268,280,282,322,335,365 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerDiagnosticsPanel.kt` | 80,102,146 | 109 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerExperienceSettingsContent.kt` | 327,334,335,343,346,522 | 257,258,266,267,306,307,317,318,386,436,437,450,451,458,459,484,500,501 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingProgress.kt` | 57 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt` | 140 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerFrameInterpolationPanel.kt` | 366 | 150,151,281,282,289,290,297,298,311,351,358,450,474,479,490 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerListeningNavigation.kt` | 18,30,35 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerPanels.kt` | 231,265,270,282,283,292,293,359,365,387,431,562,564,566,601,602,603,606,607,608,609,610,611,612,616,618 | 137,192,193,199,322,328,334,335,340 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerScreen.kt` | 448,455,461 | 313 | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerSpeedPanel.kt` | 53,56 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/player/PlayerVisualPresets.kt` | — | 55,58,72,75,89,92,107,110,124,127,141,144,158,161,175,178 | — |
| `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt` | 367 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostFilesActivity.kt` | 50,94 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/scanner/KiyoriCodeScannerPage.kt` | 116,200,228,239,252,283,321 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentGeneralSettingsScreens.kt` | 329 | 91,153,245,249,250,261,302 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/AgentPersonalizationScreen.kt` | — | 183,260,261,270,302,372 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatAppearanceSettingsScreens.kt` | — | 261,402,407 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ChatBackupSettingsScreen.kt` | 1103,1373 | 1127 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ContextSummarySettingsScreen.kt` | — | 1053,1058,1064 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/EnvironmentVariablesScreen.kt` | 302,390,408,456,549 | 349,358,428,432,433,448,580,595,599,600 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/MemorySettingsScreen.kt` | 363,511,514,540,578 | 269,273,274,281,282,325,327,338,348,376,386,410,421,431,441,451,461,471,481,490,495,496,567,617,618,619,620 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ModelConfigScreen.kt` | 413 | 373,380 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ScreenControlSettingsScreen.kt` | — | 247,251,252,261,262,271,272,282,285,286,306,307,317,319,329,347,360,373,374,427,482,483,494,497,506,507,523,524,525,564,569,617 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/SubagentSettingsScreen.kt` | — | 41 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TagMarketBilingualData.kt` | — | 215,227 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsComponents.kt` | — | 184,239,298,319,440,484,641,667 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/TokenUsageStatisticsScreen.kt` | — | 538,1153,1171,1220 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/ToolPermissionSettingsScreen.kt` | — | 348,353,354,362,434,447,448,449 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriAppearanceCenterPage.kt` | 1030,1244 | 497,498,501,710,711,712,713,738,739,740,741,773,780,781,907,946,1005,1033,1069,1097,1111,1121,1134,1137,1146,1166,1168,1169 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriInterfaceCustomizationSection.kt` | 592 | 123,127,128,138,157,174,191,195,196,204,205,211,212,220,225,226,232,233,241,242,255,277,298,299 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt` | — | 142,149,165,184,203,222,246,260,296,303,334,355,372,591,629 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt` | 979,1158,1159,1291,1420 | 190,209,215,216,323,350,351,361,362,376,377,390,391,405,440,441,897,927,1401,1498,1505 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemePacksSection.kt` | 464,469,618,638,648,659,696,706,718,731 | 225,289,295,328,329,344,345,372,373,440,448,450,454,591,594,735 | — |
| `apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeStudioSheet.kt` | 456,499,500,511,529,530,806,864,879 | 577,578,589,590,611,630,650,662,681,710,721,741,760,896,897,898,899,971 | — |
| `apps/android/src/main/java/com/kiyori/feature/token/TokenConfigWebViewScreen.kt` | 467 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt` | — | 66,69,75,78,84,87,93,96,102,105,111,114,303,310,317 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicBackupSettings.kt` | 96,99,101,102,103,116,118,120,121,133 | 58,64,71,73,86,88,110,112,132 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDesktopLyricButton.kt` | — | 112 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDesktopLyricSettings.kt` | 68 | 51 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt` | 260,271,282,293,296,361,372,378,453,494,503 | 486,487 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDownloads.kt` | 219,220,223 | 162,201,215 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDrawers.kt` | 154,276,424,427,430,491,500,659 | 245,328,472,554,555 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicListToolbar.kt` | 32,35,46,65 | 50 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicLocalMatchControl.kt` | 33,69,71,81,82,84,94,103,105,106 | 63,65,98,100 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicNavigationDrawer.kt` | — | 53,59,65,73,78,83,88,93 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlaybackUi.kt` | 633,1126,1136,1146,1203,1216,1242,1490,1497,1503,1558,1596,1598,1600,1625,1627,1643,1645 | 1127,1137,1147,1190,1236,1237,1459,1509,1614,1615,1616 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerPage.kt` | 370,372,398,441,476,478,526,529,588,594,753,756,760,762,780,783,846,849,850,851,852,853,854,855,856,859,920 | 789,790,791,799,801,826 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerSettingsDrawer.kt` | 141,167 | 178,181 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicSearchUi.kt` | 128,248,345 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicSettingsPage.kt` | 224,228 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicSourceSettings.kt` | 149,152,154,160,167,169,172,174,176,179,180,183,184,193 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/music/VideoListeningLyrics.kt` | 26,32,46 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/RuntimePerformanceScreen.kt` | 199,215 | 269 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/apppermissions/AppPermissionsScreen.kt` | 400,517,579 | 202,354,574,575,753,808 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaProjectCompiler.kt` | — | 469,509 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt` | — | 2075,2140,2183,2252 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt` | 370,441,465,478,485,493,501,537,550,1058,1066,1084,1099,1109,1116,1123 | 833,835,836,847,849,850,871,873,895,929,931,932,934,977,978,979,992,994,1104 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioExportSheet.kt` | 166,210,225,249,267,288,310,336,353,457,466,480,531,539,548,557,569,577,585 | 196,201,228,234,240,428,434 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioHubView.kt` | 155,224,318,324,457,461,643,647,652,657 | 145,200,206,252,298,340,341,377,379,380,391,392,393,405,406,407,436,613,623,632 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioInspectorPanels.kt` | 318,365,453,475,511,515,549,553,687,692,697,702,725,827,834,844,845,873,878,883,886,890,916,930,933,962,986,1013,1070,1126,1131,1137,1143,1216,1217,1263,1295,1297,1350,1354,1359,1362,1365,1371,1408,1431,1439,1453,1490,1541,1542,1550,1575,1631,1643,1658,1676,1699,1804,1813,1830,1837,1843,1844,1861,1865,1887,1920 | 297,371,432,489,588,603,618,648,659,708,757,768,783,794,805,816,897,943,949,955,1026,1037,1049,1058,1202,1282,1318,1724,1997,2063,2065,2066 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt` | 617,826,833,840,1215 | 612 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt` | 268,296,322,334,337,340,368,462,518,640,727 | 273,327 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/htmlpackager/HtmlPackagerScreen.kt` | — | 384,385,386,387 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorCanvasStage.kt` | 461,517,671,693,748 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorExportSheet.kt` | 217,224,244,245,255,286,306,322,344 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorToolPanels.kt` | 439,448,457,476,489,556,566,579,582,588,641,737,775,894,925,937,1023,1102,1106,1145,1166,1168,1169,1250,1335,1353,1358,1377,1394,1395,1439,1441,1471,1478,1483,1485,1566,1596,1623,1632,1653,1654,1680,1681,1701,1711,1715,1721,1739,1751,1756,1793,1796,1814,1821,1822,1825,1856,1860,1864,1873,1877,1881,1908,1977,2127 | 196,480,495,502,848,1008,1009,1034,1044,1083,1274,1733,1757,1840,1841,1999,2001,2101,2103 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt` | 492,997,998,1002,1003,1006,1007,1033,1034,1037,1038,1207,1293,1430,1432,1434,1803,1805,1806,1809,1824 | 1047,1048,1049,1050,1063,1064,1065,1066,1078,1079,1080,1489,1495,1542,1550,1558,1569,1578,1587 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt` | — | 1831 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleRecords.kt` | — | 103,217 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleScreen.kt` | 321,527,542,548,681,740,773,862,919,1374,1377,1384,1391 | 84,360,365,431,478,728,736,737,820,825,830,843,894,1006,1024,1025,1037,1038,1125,1135,1259,1302,1317,1324 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogcatExportHelper.kt` | — | 123 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/MonitorAppGameTab.kt` | 206,231,313,386,623,725,764 | 192,198,214,316,333,422,435,467,474,479,507,543,547,556,565,579,586,593,600,627,731,747,753 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/MonitorOverviewTab.kt` | — | 104,117,132,144,181,192,196,237,243,254,262,267,278,287,309,315,320,327,333,338,344,352,356,366,371,377,387,448 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/MonitorRecordsTab.kt` | 288,539,548,554,564,610,631,636,641,649,672 | 228,236,252,264,355,357,358,384,385,386,512,687,691,719,723,731,737,745,751,761,766,778,840,843 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceCharts.kt` | — | 281,481,545,698,704,769,856 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorScreen.kt` | 187,200,275,276,502,542,557,577,592,634,635,651,653,684,690,723,725,740,772,789,820,824 | 176,613,619,693,700,710,795 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorService.kt` | 572,684,690,696,824,830,836,842 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/processlimit/ProcessLimitRemoverScreen.kt` | 155 | 185,186 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankParsers.kt` | — | 1210,1257 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt` | — | 167,1481 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt` | 218,224,285,291,298,398,462,474,475,492,493,701,716,724,735,1283,1286,1578,1584,1591,1598,1605,1682,1783,1788,1791,1893,1912,2029,2035,2044,2119,2125,2134,2253,2257,2276,2298,2300,2317,2357,2362,2378,2390,2406,2413,2414,2453 | 157,171,177,250,410,450,451,452,453,546,556,566,576,586,895,908,925,1217,1322,1488,1496,1550,1551,1552,1614,1770,1819,1828,1868,1924,1925,1926,1939,1959,1963,1964,1980,2020,2021,2067,2068,2159,2160,2161,2172,2173,2174,2185,2186,2187,2236,2397 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt` | 147,157,239,240,249,261,270,291,298,378,387,397,405,421,446,452,458,470,502,505,516,725,731,738,801,809,816,823,830,1018,1056,1063,1072,1093,1133,1142,1147,1171,1183,1334,1342,1349,1357,1391,1406,1414,1420,1426,1432,1441,1450,1457,1464,1497,1512,1525,1530,1536,1549,1572,1576,1584,1591 | 103,189,509,520,548,549,550,583,592,593,596,597,602,616,617,624,625,630,647,648,651,652,657,671,672,681,682,770,779,780,795,796,839,840,843,844,854,855,863,864,872,873,884,885,886,897,898,899,910,911,912,923,924,925,1220,1234,1288,1625 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt` | 466,471,479,531,536,560,625,629,632,704,772,788,831,834,835,836,837,964,1029,1032,1067,1087,1093,1114,1129,1137 | 190,258,259,262,263,275,276,285,286,299,300,303,304,317,318,321,322,335,336,339,340,520,521,552,643,663,664,675,727,728,798,800,812,813,814,852,853,854,866,867,868,881,882,883,896,897,898,1144 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt` | 220,322,785,786,846,926,936,947,957,963,976,1031,1040,1085,1096,1158,1268,1272,1292,1317,1318,1335,1418,1425,1452,1480,1489,1503,1543 | 610,616,802,810,879,896,1184,1366,1529 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSearchTab.kt` | 146,166,185,203,380,670,697,707 | 101,139,260,395,396,417,449,569,602,609,619,635,652 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt` | 574,641,665,704,938,948,966,974,981,987,989,990,998,1007,1014,1021,1030,1034,1050,1053,1141,1201,1204 | 1110,1111,1112,1156,1175,1185,1195 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/sqlviewer/SqlViewerScreen.kt` | 151,172,239,251,277,351,416,429,431,462,471,500,544 | 242,243,378,464,468,469,523,524,525 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/sqlviewer/SqlViewerViewModel.kt` | — | 180,236 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/texttospeech/TtsWorkbenchScreen.kt` | 255,256,279,315,349,355,357,375,382,471,473,543,568,596,620,660,664,673,674,714,720,737,751,765,804,809 | 174,193,194,326,400,401,402,409,410,411,412,418,419,420 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/tooltester/ToolTesterScreen.kt` | 129 | 122 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerScreen.kt` | 118,129,141,162,193,206 | — | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt` | — | 167 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/MetNorwayProvider.kt` | — | 73,258 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt` | — | 188,316 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/QWeatherProvider.kt` | — | 77,361,368,379,392,443,461,470,477,490 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/WeatherProvider.kt` | — | 71 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherAppScreen.kt` | 339,361,406,416,420,709,713,800,806,903,911,914,921,924,930 | 455,657,664,672,782,789,820 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCharts.kt` | — | 123,458 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCityManageScreen.kt` | 167,191,241,368,567 | 170,235,256,389,420 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherDetailCards.kt` | 656,838,850,859,1088 | 141,198,214,263,463,501,594,623,667,702,749,767,812,820,852,944,1051 | — |
| `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherSettingsScreen.kt` | 140,223,224,277,278,303,324,330 | 143,157,204,210,371,386,389,395,401,411,414,419,424,430,440,455,456,457 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/KiyoriGitHubAccountSection.kt` | 237,240,254,407,408,409,410 | 181,291,306,317,318,329,330,343,347,348,356,375,376,406 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/accounts/UsagePresentation.kt` | — | 79 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/AntigravityConnectionPlugin.kt` | — | 18 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/CodexConnectionPlugin.kt` | — | 19 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/ConversationTools.kt` | — | 650,812,912,1795,1891,2172,2217,2242,2329,2520,2586,2891,3198 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/engines/ModelDirectory.kt` | — | 101,181,204,273,359 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt` | — | 908 | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionDisclosure.kt` | 381 | — | — |
| `apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt` | 669,678 | 568,593,608,621 | — |
| `apps/android/src/main/java/com/kiyori/integration/imagegeneration/ImageGenerationWorkflowMenu.kt` | 54,62,74,80,84,94,101,117 | — | — |
| `apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt` | 291,319,371,527,562,572,586,596,601,620,622 | 272 | — |
| `apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt` | 269 | — | — |
| `apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostFilesActivity.kt` | 122 | — | — |
| `apps/android/src/main/java/com/kiyori/platform/accounts/bilibili/BilibiliLoginController.kt` | — | 56,76,84,86,91,100,106 | — |
| `apps/android/src/main/java/com/kiyori/platform/accounts/doubao/DoubaoAccountRepository.kt` | — | 51 | — |
| `apps/android/src/main/java/com/kiyori/platform/network/KiyoriMihomoRuntime.kt` | — | 70,77 | — |
| `apps/android/src/main/java/com/kiyori/runtime/anima/AnimaModelTransferService.kt` | 140 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SherpaSttModels.kt` | — | 257,417,554 | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/speech/SpeechHttpTranscription.kt` | — | 61 | — |
| `apps/android/src/main/java/com/kiyori/runtime/api/voice/relay/KiyoriTtsRelayForegroundService.kt` | 108,109 | 89 | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserCredentialSupport.kt` | 55,63 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt` | — | 2730,2760 | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPluginCenter.kt` | — | 233 | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserSessionRecoverySupport.kt` | — | 279,285,294 | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt` | 1638,1645,2194,2210,2341,2355,2359,2364,2371,2375,2381,2393,2396,2660,2755,4319 | 2038 | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt` | 1050,1203,1221,1227,1234,1283,1317,1344,1363,1402,1760,1765,1771,1776,2373 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/browser/presentation/BrowserPresentationCoordinator.kt` | 296 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPrompts.kt` | — | 87,92,94,95,96,97,98,99,100,101,102,103,104,109,111,279,281,282,287,290,291,295,301,307,313,319,326,328,329,330,331,336,339,340,341,346,349,350,351,352,357,359,360,361,366,368,369,370,375,377,378,379,380,381,382,387,389,390,391,392,393,394,395,400,402,403,404,405,406,411,413,414,415,416,417,418,419,450,452,453,454,455,456,457,458 | — |
| `apps/android/src/main/java/com/kiyori/runtime/config/SystemToolPromptsInternal.kt` | — | 3052,3058,3065,3068,3069,3070,3071,3072,3095,3101,3109,3115,3121,3127,3135,3141,3147,3154,3162,3168,3174,3180,3187,3193,3200,3206,3213,3219,3225,3231,3237,3243,3249,3255,3262,3268,3274,3280,3286,3292,3299,3304,3309,3314,3320,3327,3333,3340,3345,3348,3349,3350,3351,3352,3353,3358,3363,3368,3371,3372,3377,3380,3381,3382,3383,3388,3391,3392,3393,3398,3401,3406,3409,3414,3417,3418,3423,3426,3427,3432,3435,3440,3445,3448,3449,3454,3457,3458,3463,3466,3471,3474,3475,3480,3483,3488,3491,3492,3493,3498,3501,3502,3503,3508,3511,3512,3513,3514,3515,3516,3517,3518,3523,3526,3527,3528,3529,3530,3535,3538,3539,3540,3545,3548,3549,3550,3555,3561,3568,3574,3580,3586,3592,3598,3605,3611,3618,3624,3630,3636,3642,3648,3654,3660,3666,3672,3679,3690,3692,3703,3710,3715,3721,3722,3727,3742,3744,3749,3751,3752,3757,3759,3760,3761,3762,3763,3768,3770,3775,3777,3778,3783,3785,3786,3791,3793,3798,3800,3801,3812,3818,3824,3830,3836,3842,3848,3854,3867,3872,3878,3884,3890,3896,3902,3910,3916,3923,3929,3935,3941,3947,3953,3959,3966,3972,3978,3984,3990,3996,4002,4009,4015,4022,4028,4035,4041,4048,4054,4067,4073,4079,4086,4093,4099,4106,4111,4117,4123,4129,4136,4142,4148,4154,4160,4166,4173,4179,4185,4191,4198,4204,4211,4217,4224,4230,4236,4243,4249,4256,4262,4268,4274,4280,4286,4292,4298,4304,4310,4316,4323,4328,4334,4340,4346,4353,4359,4365,4371,4377,4390,4396,4402,4408,4416,4422,4428,4435,4441,4447,4453,4460,4467,4473,4479,4485,4498,4504,4511,4518,4525,4531,4537,4543,4550,4556,4562,4568,4575,4581,4587,4593,4599,4605,4612,4619,4625,4631,4637,4643,4649,4656,4663,4670,4676,4682,4689,4695,4701,4708,4713,4719,4725,4732,4738,4744,4751,4765,4771,4778,4784,4790,4797,4802,4808,4814,4821,4827,4835,4840,4846,4852,4858,4864,4870,4876,4882,4888,4894,4900,4906,4912,4918,4924,4930,4936,4942,4948,4954,4960,4966,4973,4979,4985,4992,4998,5005,5010,5016,5022,5028,5034,5040,5046,5052,5058,5064,5070,5076,5082,5088,5094,5100,5106,5112,5118,5124,5130,5136,5154,5160,5166,5172,5178,5184,5191,5197,5203,5209,5215,5221,5227,5233,5239,5245,5251,5257,5263,5269,5275,5281,5287,5293,5299,5305,5311,5317,5323,5341,5347,5353,5359,5365,5371,5377,5383,5389,5395,5401,5407,5413,5419,5425,5431,5437,5443,5449,5456,5462,5469,5474,5480,5487,5493,5499,5505,5513,5519,5525,5539,5544,5550,5556,5562,5570,5576,5582,5590,5596,5603,5609,5616,5622,5630,5636,5644,5650,5656,5662,5669,5676,5682,5689,5695,5702,5710,5716,5722,5729,5736,5744,5750,5757,5763,5769,5776,5782,5789,5796,5804,5809,5814,5819,5824,5833,5842,5851,5860,5870,5880,5892,5897,5906,5915,5926,5938,5953,5964,5979,5985,5992,5998,6006,6012,6019,6025,6031,6037,6043,6049 | — |
| `apps/android/src/main/java/com/kiyori/runtime/engines/codex/HostCallBudget.kt` | — | 137,149,160,181,200,211,225 | — |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/ScreenControlToolSchemas.kt` | — | 53,58,64,70,76,82,88,109,114,120,126,144,166 | — |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/ScreenControlTools.kt` | — | 326,334,340,346 | — |
| `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/subagent/SubagentToolSchemas.kt` | — | 106,158,201,228,247,261 | — |
| `apps/android/src/main/java/com/kiyori/runtime/imagegeneration/LocalImageImportService.kt` | 83 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicDesktopLyrics.kt` | 66,173 | — | — |
| `apps/android/src/main/java/com/kiyori/runtime/player/MusicWorkspace.kt` | — | 820,825,838,846,863 | — |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerModels.kt` | — | 31,36,155,161,167 | — |
| `apps/android/src/main/java/com/kiyori/runtime/player/PlayerSession.kt` | 698 | 2289 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/BackgroundAppTaskManager.kt` | — | 460 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/PhoneAgent.kt` | — | 384,581,593,688,1262,1302,1455,1517,1533,1534,1539,1617,1623,1625,1668,1681,1682,1701,1703,1783,1784,1809,1822,1966,1967,1972 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/HostedShowerSession.kt` | — | 145,151,174,193,215,262,280,289,296,306,342,361,408,429,435,463,510,518,543,551 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PhoneActionPolicy.kt` | — | 68,76,82 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PhoneAutomationCoordinator.kt` | — | 525 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/agent/session/PrimaryAccessibilitySession.kt` | — | 148,181 | — |
| `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/ToolPkgBilibiliBridge.kt` | — | 503 | — |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/AutomationControlBar.kt` | 329,354 | 366,375,386,395,417,428 | — |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/UIAutomationProgressOverlay.kt` | 1123 | 900,995,1084 | — |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/UIOperationOverlay.kt` | — | 676 | — |
| `apps/android/src/main/java/com/kiyori/ui/common/displays/VirtualDisplayChrome.kt` | 316,363,988,1239 | 449,500,533,541,550,559,621,622,636,637,945,1005,1012,1020,1029,1037,1045,1055,1190,1220,1497 | — |
| `apps/android/src/main/java/com/kiyori/ui/components/KiyoriEntitlementUi.kt` | 264,285 | 236,237 | — |
| `apps/android/src/main/java/com/kiyori/ui/engines/AntigravitySettings.kt` | 106,220,270 | — | — |
| `apps/android/src/main/java/com/kiyori/ui/engines/CodexPermissionDrawer.kt` | 118 | — | — |
| `apps/android/src/main/java/com/kiyori/ui/engines/ConversationToolsPanel.kt` | 253,274,314,370,378 | 218 | — |
| `apps/android/src/main/java/com/kiyori/ui/engines/EngineModelPanel.kt` | 400,437,926,1352,1353 | 118,220,238,354,411,562,574,603,680,741,785,807,823,829,970,1006,1081,1110,1120,1130,1159,1202,1240,1272,1316 | — |
| `apps/android/src/main/java/com/kiyori/ui/engines/MessageArtifactDeliveryStrip.kt` | 80,85,110 | — | — |
| `apps/android/src/main/java/com/kiyori/ui/engines/RuntimeModelSheet.kt` | 419,476 | — | — |
| `apps/android/src/main/java/com/kiyori/ui/media/OriginalImageView.kt` | 69 | — | — |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/AntigravitySandboxStorage.kt` | — | 84,85,92,93,100,101 | — |
| `apps/antigravity-runtime/src/main/java/com/kiyori/antigravityruntime/RuntimeCheckActivity.kt` | — | 34 | — |
| `apps/codex-runtime/src/main/java/com/kiyori/codexruntime/CodexSandboxStorage.kt` | — | 79,80,87,88,95,96 | — |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt` | 233,245,262,278,289,313,316,324,325,328,344,366,391,393,400 | — | — |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationPickers.kt` | 41,52,54,56,93,130,136 | — | — |
| `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt` | 41,50,57,60 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/base/BaseRuleViewModel.kt` | — | 216,217,224 | — |
| `libraries/reader/app/src/main/java/io/legado/app/domain/usecase/CheckBookContentQualityUseCase.kt` | — | 66,78 | — |
| `libraries/reader/app/src/main/java/io/legado/app/embedded/DocumentReadActivity.kt` | 61 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/feature/onboarding/OnboardingScreen.kt` | — | 211,217 | 325 |
| `libraries/reader/app/src/main/java/io/legado/app/feature/settings/manga/MangaConfigScreen.kt` | — | 76 | — |
| `libraries/reader/app/src/main/java/io/legado/app/help/readaloud/cast/AiCastProgress.kt` | — | 84 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/Debug.kt` | — | 271 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/EpubFile.kt` | — | 323 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/LocalBook.kt` | — | 163 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/PdfFile.kt` | — | 184 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/localBook/TextFile.kt` | — | 241,419,443 | — |
| `libraries/reader/app/src/main/java/io/legado/app/model/webBook/RelatedBooks.kt` | — | 45 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/about/AboutScreen.kt` | — | 38,39,40,42,45,50 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt` | — | 793 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiThinkingCard.kt` | — | 183 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/association/OpenUrlConfirmDialog.kt` | — | 69 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/cache/manage/BookCacheManageScreen.kt` | 199,539 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/changesource/ChangeSourceMigrationOptionsSheet.kt` | — | 83 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt` | 371,399,1089 | 345,426,431,456,533,576,582,614,630,632,633,637,638,643,644,649,650,655,657,658,662,663,668,669,674,675,696,700,719,725,761,765,784,795,851,859,874,875,876,881,922,923,930,931,947,953,1001,1006,1012,1018,1082,1278,1321,1408,1425,1436,1453,1460,1471,1485 | 445,508,513,1034 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/group/GroupEditSheet.kt` | — | 222 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/import/remote/RemoteBookScreen.kt` | — | 143,275,291,303,328,361,506,524,533,565 | 145 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoDialogs.kt` | — | 196 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoHeaderComponents.kt` | — | 365 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoReadRecordSheet.kt` | — | 160 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoSheets.kt` | — | 190,204 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/info/edit/BookInfoEditScreen.kt` | — | 388,401,423 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreen.kt` | — | 682,701,717,724,733,748,792,803,804,1071,1096,1106,1116,1126,1136,1146,1158,1433,1471,1533,1599,1639,1644,1649,1655,1694,1720,1732 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ChangeChapterSourceSheet.kt` | — | 82,90,98,106 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/GlobalThemePage.kt` | 410 | 153,161,172,286,337,415 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/HighlightRuleEditSheet.kt` | — | 791 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadAloudConfigContent.kt` | — | 256,257,268,269 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadAloudScreen.kt` | 163,170 | 143 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderBookSheet.kt` | — | 724,732,749,1144 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readRecord/component/ReadRecordCharts.kt` | — | — | 70 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/MultiRoleRuleScreen.kt` | — | 31,35,37,38,50,72 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cloudtts/CloudTtsScreen.kt` | 1445,1456 | 1382,1388 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/searchContent/SearchContentScreen.kt` | — | 328,381,392,398,439,486 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/book/source/debug/BookSourceDebugScreen.kt` | 79 | 73 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/ConfigNavScreen.kt` | — | 67,69,70,75,76,91,99,107,113,114,120,123,128,129,135,140,141,146,147,152,153,159,162,167,168,173,194 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/ai/AiConfigScreen.kt` | — | 74,79,81,82,88,89,102,104,105,110,148 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/backupConfig/BackupConfigScreen.kt` | — | 150,215 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/coverConfig/CoverConfigScreen.kt` | — | 66,69,109,172,235 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/downloadCacheConfig/DownloadCacheConfigScreen.kt` | — | 58,61,63,79,80,88,127,158 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/labConfig/LabConfigScreen.kt` | — | 60,63 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/otherConfig/OtherConfigScreen.kt` | — | 29,32,37,38,63,107,110,142,175,176,181,183,240,245 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/privateConfig/PrivateConfigScreen.kt` | — | 36,39,78,147 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/readConfig/ReadConfigScreen.kt` | — | 25,28,88,116,131,189,199,202,244 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/themeConfig/ThemeConfigScreen.kt` | — | 24,25,53 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/config/translation/TranslationConfigScreen.kt` | — | 38,41,58,70 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt` | — | 364,365 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt` | — | 1371 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/main/my/MyScreen.kt` | — | 128,131,137,143,148,149,155,160,169,175,181,187,192,195,201,206,207,219,226,227 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/replace/edit/ReplaceEditScreen.kt` | — | — | 384 |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/RssReadRouteScreen.kt` | — | 580,581,582,587 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/debug/RssSourceDebugScreen.kt` | — | 72,158,176 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/manage/RssSourceScreen.kt` | — | 296 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/rss/subscription/RuleSubScreen.kt` | — | 264 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/CompactSearchField.kt` | 97 | — | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/book/SearchBookItem.kt` | — | 220 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/changeSource/ChangeSourceSheet.kt` | — | 261,269,277,285,422,445,580 | — |
| `libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/log/AppLogSheet.kt` | 83 | 107,111 | — |
| `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt` | 154,374,415,417,451,465,516,597,612,860,877,923,931,960,993,1031,1033,1037,1228,1236,1238,1240,1258,1259,1335,1349,1357,1365,1451 | 138,144,429,684,724,787,792,844,914,915,941,942,980,983,1150,1183,1190,1265,1271 | — |
| `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt` | 397,455,571,787,935,958,986,1100,1125,1266,1272,1313,1353,1461,1472,1481,1906 | 446,669,919,1045,1491,1497,1503,1575,1576,1582,1583,1589,1590,1601,1609,1610,1616,1617,1628,1629,1635,1636,1642,1643,1649,1650,1656,1657,1668,1669,1675,1676,1682,1683,1719,1720,1729,1730,1737,1738,1745,1746,1758,1767,1768,1775,1776,1782,1783,1811,1830,1835,1845,1876,1901 | — |
| `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/PluginManagerScreen.kt` | 297,306 | 162 | — |
| `libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/errorpage/ErrorPageManager.kt` | — | 69,70 | — |

## 3. 制度性与根因诊断

**验收范围由文件名决定。** `tools/localization/check_strings.py:48–68,73–91` 仅在宿主寻找 strings.xml，且只枚举 string。`tools/localization/count_ui_strings.py:281–286,388–396` 有词法处理能力，但 main 固定指向当前不存在的 `apps/android/src/main/java/com/ai/assistance/operit`，目录不存在会打印错误并 return。`apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriApplicationSettingsLocalizationTest.kt:13–32,141–152,309–345` 确实检查七语、参数与重复键，也明确分开 pt 和 pt-rBR，但针对选定文件与键。检查器的覆盖边界与用户能打开的页面不一致。没有据此推定 CI 实际运行或通过。

**状态与翻译责任没有一一对应。** `CONTEXT.md:57–59,69,72–74` 给出工具箱、工坊、阅读、图片处理、剪辑和题库的唯一 owner。页面调用 owner 是正确的，直接在回调旁写中文却绕开了资源解析。`docs/doc-src/contracts/product_shell.md:247,256–258` 要求协议修订、勾选意图和实际授权分开。把授权动作与法律原文同样标为不可译，用户就无法凭按钮判断操作。`docs/doc-src/contracts/legado_md3_reading.md:109`、`docs/doc-src/contracts/webtoapp_packaging.md:26–31` 限制语言应用方式，不能用进程外偏好读取解决视觉问题。`docs/doc-src/contracts/toolbox_workbench.md:62–67` 保留图片生成的独立进程和执行边界。

**格式契约比键存在更细。** 文案需要同时知道数据的语义、参数类型、数量选择器、允许省略的参数和可用宽度。`docs/doc-src/architecture/material_design_system.md:68–71,144` 要求保留字体缩放和测量可用宽度。`apps/android/src/test/java/com/kiyori/integration/ai/onboarding/KiyoriStartupExperienceSurfaceTest.kt:12–22` 对中文卡片字数有约束，不能把 16 字符门槛照搬给其他语言。每个模板的真实用户动作应与一份可校验的文案契约绑定。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F36-01 | P1 | `apps/android/src/main/res/values/strings_onboarding_redesign.xml:116–124` | 115 个首启键均无非中文文本，影响选择、授权和跳过 | 不可译政策过宽 | 中 | 需兼容设计 |
| F36-02 | P1 | `apps/android/src/main/res/values/strings_subagent.xml:116` | 常规缺口扣除旧 17 键后仍有 757 键跨五语缺失，含审批结果与工具操作 | 分片缺少统一键表 | 中 | 否 |
| F36-03 | P1 | `apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:261–270` | 题库暂停和取消清除、剪辑与图片编辑控制直接显示中文 | 展示层绕开资源 | 中 | 否 |
| F36-04 | P1 | `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:914–931` | 工坊本地替换页把构建取消与后台继续写死在中文分支 | 上游词典检查与实际编译页脱节 | 高 | 需兼容设计 |
| F36-05 | P1 | `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt:445,508,513,1012` | 导出筛选、插图与选项在已切换的阅读 Context 下仍固定中文 | 自定义控件和标签遗漏 | 中 | 需兼容设计 |
| F36-06 | P2 | `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationPickers.kt:46–56` | 已有多语资源未覆盖安装模型选择器的空态与忙碌说明 | 本地与第三方豁免未隔离 | 低 | 需兼容设计 |
| F36-07 | P2 | `apps/android/src/main/res/values-en/strings.xml:23,203,205` | 普通格式串在数量为 1 时仍使用复数 | 缺按数量语义分流的复审 | 中 | 否 |
| F36-08 | P2 | `apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:428–447` | 双按钮同排会挤占选择数量宽度，长语种读不全待实测 | 缺真实译文宽度约束 | 中 | 否 |

- **F36-01**。`apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:1910,1960,1983,2040–2066,2091–2098` 的 KiyoriPermissionAuthorizationPage 在选中时用 onb_p6_cta，在继续时用 kiyori_onboarding_permissions_continue，未选时用 onb_p6_cta_zero。第一、三项只能取中文，中间一项却有六种翻译。虽同样走 stringResource，状态变化仍会改变语言。仅补展示，不动 canContinue、onAuthorize、onStopAuthorization 与 onFinish，不将选择写成授权完成。协议正文由独立评审处理。
- **F36-02**。`apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:447,634,656` 使用 subagent_approval_expired，`apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxGroupManager.kt:237` 的 DropdownMenuItem 使用 ktm_up，`apps/android/src/main/java/com/kiyori/feature/settings/components/UpstreamModelPickerSheet.kt:242` 传两个集合大小给 assistant_ws_matches。三处已经资源化，问题发生在目标限定目录。只扫 Text 字面量完全看不到，修译文也不能重算审批状态或交换过滤前后的计数。
- **F36-03**。QbIndexOptimizationSubPage 分别委托 pauseBackgroundFtsIndex 和 cancelBackgroundFtsIndex，后一项包含清进度含义，不能复用模糊的关闭键。`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:252` 已用 FlowRow，改善空间但不产生翻译。EditInspector 的时间码继续由 formatTimecodeMs 生成，数量与时间码作为不同入参。CropGeometryPanel 不改画板单位、比例或导出值。
- **F36-04**。BuildApkContent 的 dismissButton 实际调用 WebToAppBuildSessionManager.cancelBuild，confirmButton 才是 onBack，按组件槽位自动套“确认/取消”会误导。同模块 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/PluginManagerScreen.kt:119,199,600` 会用 Strings，说明可复用的词典确实存在。`libraries/webtoapp/upstream/app/src/test/java/com/webtoapp/core/i18n/StringsKtTranslationParityTest.kt:10–49,270–287` 测的是十语分支，未查替换页。当前库 `libraries/webtoapp/build.gradle.kts:34–42` 仅见 main 生成目录接线，不可把上游 test 文件存在当成本模块已执行。
- **F36-05**。BookExportScreen 同时有 `AppText`、label 与普通控件，R 增量 4 行，ExportConfigHeroCard 的导出插图仍由 state.settings.exportPictureFile 控制。`libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt:719,784,1436,1460` 还包含 Charset、JS 和章节范围示例。翻译解释文字，不改示例表达式、变量、导出目录或编码，尤其不能借宿主 R 解决阅读的默认英文覆盖。
- **F36-06 至 08**。InstalledModelPicker 的 ifBlank 也是 A/B 漏点，`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationPickers.kt:61,85` 中模型名取数据、另一选择器已有资源，不能对文件全替换。`apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:92,225–234,368–369,435` 的 selectedCount 来自选择集，允许单个计数。`apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt:1584,1768` 的 ModelSelectorItem 与 `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:1127,1384` 的 AgentModelSelectorDrawer 共用 chat_model_count。数量校正要同步这两个调用。布局风险在 `0 < selectedCount < totalCount` 时最明显，不推断全部状态都受影响。

## 5. 分阶段打磨与重构方案

下面用集合精确展开文件。`A` 为 `apps/android/src/main/res`，`S` 为 `apps/android/src/main/java/com/kiyori`，`T` 为 `apps/android/src/test/java/com/kiyori`。`H` = {values,values-en,values-es,values-id,values-ko,values-ms,values-pt-rBR}，`H5` = {values-es,values-id,values-ko,values-ms,values-pt-rBR}。`M` = {values,values-zh,values-es,values-id,values-ko,values-ms,values-pt}，英文默认。新文件名和接口均为提案。工单之间文件互斥，已归 A/D 的旧界面仅引用其成果，跨专题同文件由第 46 篇合并排队。每单带所属资源与调用点一起回退。

### Phase 1 低风险快赢

1. **36-A / 01** 独占 `A/H/strings_onboarding_redesign.xml`、`T/integration/ai/onboarding/OnboardingLocaleContractTest.kt`。在同一提交仅给 115 个 UI 键移除 false 并补 690 个对应单元。保留 16 张卡片与字段关系，首轮评审按选择、授权中、继续、已完成、回顾逐态看按钮原文。不要更改 strings_legal_documents.xml 或同意版本。对 21 个已翻译却标 false 的键由 36-G 独占主文件复核。
2. **36-B / 02** 独占 `A/H5/strings_locale_parity.xml` 和 `T/app/LocaleCoverageTest.kt`。差集算法取默认可译键减有效 es 键，断言与 id、ko、ms、合并 pt-BR 差集相等，再去掉 strings_dsh_components.xml 的 17 个键。以 Subagent、工具移动、模型选择起步，逐批消化 757 个键；入库前再减已由其他工单新增的键。名称或单位经内容责任人签字可记录同文，不自动复制中文。新增分片每个限定符同名键唯一，不改原默认文件，不给 pt 与 pt-BR 双写。
3. **36-C / 06** 独占 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationPickers.kt`、`libraries/nightmare/src/main/res/{values,values-zh,values-ru,values-es,values-id,values-ko,values-ms,values-pt}/kiyori_picker.xml` 和 `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/PickerLocaleContractTest.kt`。以模块 Context 解析 `kiyori_picker_empty`、`kiyori_picker_busy`，已安装数量传 Int，label 非空原样显示。与原上游生成键分离。

### Phase 2 核心治本

4. **36-D / 03** 独占 `S/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt`、`S/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioInspectorPanels.kt`、`S/feature/toolbox/screens/imageprocessing/EditorToolPanels.kt` 与 `A/H/strings_toolbox_editor_actions.xml`。先核对已有语义等价键，再按操作抽 `qb_fts_pause`、`qb_fts_cancel_clear`、`editor_crop_apply`。`@Composable fun keyframeLabel(count: Int, timecode: String): String` 使用 pluralStringResource，计数既作选择器又传格式参数。导入双按钮复用同页可换行策略。只向 workspace、vm 委托原回调。
5. **36-E / 04** 独占 `libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/{BuildApkScreen,HomeScreen,PluginManagerScreen}.kt`、`libraries/webtoapp/src/main/java/com/webtoapp/embedded/WorkshopCopy.kt`、`libraries/webtoapp/src/main/res/M/kiyori_workshop_actions.xml`、`libraries/webtoapp/src/test/java/com/webtoapp/embedded/WorkshopCopyTest.kt`。先复用动作等价的 Strings，词典缺语言或语义时以施工图 A 准入的原始 tag 解析自有完整七语资源。建议纯解析接口 `fun workshopText(context: Context, hostTag: String, @StringRes id: Int, vararg args: Any): String`，不持久化、不另设语言流。Compose 读取现有入口重组信号和配置，不能以已折叠为 ENGLISH 的枚举为唯一缓存键。保留 cancelBuild 与 onBack 的区别。上游其他 4084 处不在此单承诺范围。
6. **36-F / 05** 独占 `libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt`、`libraries/reader/app/src/main/res/M/kiyori_book_export.xml`、`libraries/reader/app/src/test/java/io/legado/app/ui/book/export/BookExportCopyTest.kt`。在 BookExportScreen 和 ExportConfigHeroCard 边界调用模块 stringResource 与 pluralStringResource。`fun exportCountLabel(resources: Resources, count: Int): String` 在需要非 Compose 解析时仅收阅读侧已配置资源。变量和导出参数只读，禁止持久化译文。
7. **36-G / 07、08** 独占 `A/H/strings.xml`、`S/feature/workflows/screens/WorkflowListScreen.kt`、`S/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt`、`S/feature/chat/components/style/input/agent/AgentChatInputSection.kt` 与 `T/feature/workflows/screens/WorkflowCountCopyTest.kt`。一次迁移三键共 21 个定义、四处直接消费点，改用 `pluralStringResource(R.plurals.workflow_selected_count, selectedCount, selectedCount)` 等。先排除动态资源外部消费者，有稳定依赖则先保留旧名并为新 plural 取不同名。检查 21 个有翻译的 false 标志并只改元数据。WorkflowSelectionBar 用实际文本宽度与按钮内距判断能否同排，不够则状态独占一行、两个动作流式排布。保留最小 48dp、点击顺序和完整读屏语义。

### Phase 3 长尾清债

8. **36-H / 横向守卫** 独占 `tools/localization/check_strings.py`、`tools/localization/count_ui_strings.py`、拟新增 `tools/localization/test_locale_contract.py` 与 `tools/localization/locale_exceptions.json`，按第 7 章接入。不借机改 02 专项测试选择器。未派单的逐行索引按完整路径去除 A–G、施工图与相邻专项锁定文件，再按目录和状态 owner 分割，单文件只归一个工单。先审可撤销性低的救援与授权，再审其余设置及低频提示。阅读英文正文与工坊上游词典按输入版本单独核价与审核，第三方缺译保持显式欠账，不新增选项或静默替代。

## 6. 兼容性、风险与红线核对表

| 核对项 | 白名单、约束与回滚 |
| --- | --- |
| 文字与数据 | `apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/provider/QWeatherProvider.kt:53` 的和风天气、`apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:178` 的哔哩哔哩可保留专名。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBilibiliAccountSection.kt:422` 的登录动作仍须译。白名单限定符号、用途和字面量，不放行整个文件。模型标签、用户内容、脚本、协议值、匹配词和测试夹具不纳入展示键 |
| 注释和测试 | 整行注释、测试源、模板和词典分支只在各自语境豁免。日志或异常若最终被展示，界面按原状态生成可读提示，不改原诊断数据，不把失败映成成功 |
| 语言和业务状态 | 宿主 LocaleUtils、阅读 ReaderLocale、生成 NightmareLocales、工坊现有准入快照分别负责。只做展示投影，不跨进程读宿主 DataStore，不新增全局 Locale 或包级语言写，不变更授权、审批、导出、构建状态或协议版本 |
| 稳定边界 | 固定 0.1.0 / 1，原生 Kotlin/Compose 与 Android Rust/JNI。com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、src/compatibility、AIDL、JNI、历史路由、数据库、ObjectBox 版本及 UID 备份、.operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION 全保留。无持久化迁移 |
| 独立域 | reader 不反依赖 app。nightmare 保留 MainActivity、HarnessViewModel、原执行器、命名空间及第三方来源。webtoapp:shell 独立，terminal 仅父仓 gitlink。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、office-runtime-arm64、local.properties、work 恢复证据和许可证。未触及 README 双语文件、docs/TODO/history 或上游锁 |
| 撤回 | 同一 PR 内资源与调用原子撤回。拆批时先退消费者再撤无引用新增键，恢复旧标记、复数类型和既有映射。词典或配置测试失败阻止合并，不能改为吞异常、写死英文或清空偏好。白名单逐项还原历史记录，不停用整个模块检查 |

## 7. 防退化制度与自动化守卫设计

- **输入清单。** `discover_sources(module, variant)` 返回源集、真实替换表、生成前后映射与限定符。不存在目录、发现零文件或零键必须失败，不能把路径漂移当改善。对 XML 节点做命名空间和类型区分，检测重复、孤立限定键、误设 false、缺 other、数组项及别名。pt-BR 检查有序覆盖，id/in 做身份归一但保留重复冲突。第三方以版本及前缀隔离，生成后再比对缩减项与有效资源。
- **变更行守卫。** 以 Kotlin PSI 或 Android Lint UAST 检查 Compose、Android View、无障碍、通知、Toast、AppText、自定义按钮与对话框。追一跳局部常量和模板，条件、ifBlank、拼接、跨行均纳入。A 类新命中逐个评审，B 类必须给消费点。白名单字段为相对路径、符号、字面量指纹、类别、理由、owner、到期日。无调用、文本变化或到期均重新审，禁止只按中文子串或目录放行。
- **格式与数量。** `signature(key, locale, quantity)` 解析 Formatter 显式编号、隐式编号、复用、百分号、换行、精度和转换类型。新多参数要求显式位置。按索引比较类型和次数，再用不同哨兵实参实际格式化。one 分支省数必须逐键登记。用 0/1/2/11/21/101 和适用的大数覆盖语言数量规则。双计数拆为两个数量短语并按外层模板排序，或采用语义等价的中性计数句。步骤编号和品牌单独说明。原 86 条逐键记录处置，不整体刷新 Lint 基线。
- **验收区别。** 五语分别与英语值完全相同的可译宿主键为 es 241、id 286、ko 182、ms 244、pt-BR 181。仅供人工复核术语和误复制。测试工坊内联十语与本地七语时分别检查实际加载源，不能凭目录或测试文件存在宣称通过。新增展示键要求七语有来源，存量缺口分 owner 按基线只减不增。

## 8. 后续实测与 `verification_pending` 清单

以下 8 项全部未执行。命令在具备原工程输入的产品仓环境按需串行运行。新检查与新测试在对应 PR 落地后才可调用。所有设备步骤用受控样本，避开实际授权、删除、真实构建取消与对外分享。

| 编号 | 状态 | 建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V36-01 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*OnboardingLocaleContractTest" --tests "*KiyoriStartupExperienceSurfaceTest"` | 七语 115 键逐一覆盖，六组共 690 单元新增；未选、选中、授权中、继续、停止、回顾语义正确，协议正文与同意版本未动 |
| V36-02 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*LocaleCoverageTest" --tests "*KiyoriApplicationSettingsLocalizationTest"` | 合并目录后每语可核算，增量 757 键逐项有译文或审批记录，G06 独立跟踪，pt 513 个补项不回退，旧别名不丢失 |
| V36-03 | verification_pending | `./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，再在专用设备 `adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p com.kiyori` | 核实 Debug APK，安装在隔离测试设备后逐语切换，题库暂停与清除可区分，剪辑时间码与画板数值一致，重建后活动状态不变 |
| V36-04 | verification_pending | `./gradlew.bat :webtoapp:prepareWebToApp :webtoapp:testDebugUnitTest --tests "*WorkshopCopyTest"` | 核对生成目录只有一个替换页，原标签 ms/id/in 与 pt-BR 映射可追溯。构建离开弹窗两动作分别只触发假回调一次，独立壳无宿主依赖 |
| V36-05 | verification_pending | `./gradlew.bat :reader:testDebugUnitTest --tests "*EmbeddedReaderLocaleTest" --tests "*BookExportCopyTest"` | 检查七语、系统、zh-HK 与 zh-TW，导出筛选和插图译文随阅读 Context 更新，导出表达式、文件名规则、应用语言不变 |
| V36-06 | verification_pending | `./gradlew.bat :nightmare:prepareNightmare :nightmare:testDebugUnitTest --tests "*NightmareLocaleTest" --tests "*PickerLocaleContractTest"` | 核实前缀、支持键剔除与俄语数量适配，生成模块和宿主设置相反时空态、忙碌、数量均用模块语言，模型名称不变 |
| V36-07 | verification_pending | `./gradlew.bat :app:testDebugUnitTest --tests "*WorkflowCountCopyTest"`，再 `./gradlew.bat :app:lintDebug`，`python -B -m unittest discover -s tools/localization -p test_locale_contract.py` | 基线遮蔽项由独立测试覆盖。真实数量、步骤编号、双计数分类正确，合法重排通过，删参、类型交换、错误复用、空扫描和过期豁免均能被拦截 |
| V36-08 | verification_pending | `adb shell wm size`、`adb shell wm density`、`adb shell settings get system font_scale`，在测试设备调整窗口和字号后 `adb exec-out screencap -p > workflow-locale.png` | 记录实际窗口 dp，280/320/360dp × 1.0/1.3/2.0 倍 × 七语，重点 es、pt-BR、ms，部分选中时计数与双按钮完整且顺序正确，首启和导入动作无裁切、目标至少 48dp，TalkBack 名称完整。截图仅留本地，恢复设备设置 |

### 可核验源码摘录

#### F36-01 · onb_p6_cta 与 onb_p6_cta_zero

`apps/android/src/main/res/values/strings_onboarding_redesign.xml:119-122`

```xml
    <string name="onb_p6_cta" translatable="false">开始授权所选 %1$d 项</string>
    <string name="onb_p6_cta_zero" translatable="false">直接开始使用</string>
    <string name="onb_p6_cta_replay" translatable="false">完成回顾，返回设置</string>
    <string name="onb_p6_secondary" translatable="false">暂不开启，直接进入</string>
```

有选择、零选择、回顾和跳过四个动作均标为不可译。补齐时保留选中数的整型占位与授权、跳过的不同含义。

#### F36-02 · subagent_approval_expired

`apps/android/src/main/res/values/strings_subagent.xml:116-116`

```xml
    <string name="subagent_approval_expired">该审批请求已过期或已处理</string>
```

默认键已有中文，逐限定目录同名检索另命中 values-en，不能据此判定其他五语也已覆盖。此例说明键表核对方式，缺口总量沿用正文分母。

#### F36-02 · subagent_approval_expired 的 Toast 消费点

`apps/android/src/main/java/com/kiyori/feature/chat/components/SubagentUiComponents.kt:445-449`

```kotlin
                                            Toast.makeText(
                                                context,
                                                context.getString(R.string.subagent_approval_expired),
                                                Toast.LENGTH_SHORT,
                                            ).show()
```

界面从资源取审批过期提示。验收须在缺译的限定语言触发该分支，审批的有效期和处理结果保持原义。

#### F36-03 · QbIndexOptimizationSubPage 暂停按钮

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:259-261`

```kotlin
                                        Icon(Icons.Outlined.Pause, null, modifier = Modifier.size(16.dp))
                                        Spacer(Modifier.width(4.dp))
                                        Text("暂停构建")
```

暂停图标旁的标题直接使用中文字面量。要与下面的清除动作分键，保留可继续构建的语义。

#### F36-03 · QbIndexOptimizationSubPage 清除按钮

`apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:268-270`

```kotlin
                                        colors = ButtonDefaults.outlinedButtonColors(contentColor = MaterialTheme.colorScheme.error),
                                    ) {
                                        Text("取消并清除进度")
```

该按钮对应同文件 264 行 cancelBackgroundFtsIndex。译文要说明清除进度，不能仅写成关闭。

#### F36-04 · BuildApkContent 的 cancelBuild

`libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:918-923`

```kotlin
                    onClick = {
                        showLeaveDuringBuildDialog = false
                        WebToAppBuildSessionManager.cancelBuild(webApp.id)
                    },
                    colors = ButtonDefaults.textButtonColors(contentColor = MaterialTheme.colorScheme.error),
                ) { Text("取消构建") }
```

此分支关闭提示并取消构建。翻译按真实操作绑定，保留本地替换页与上游源码的边界。

#### F36-04 · BuildApkContent 的 onBack

`libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:927-931`

```kotlin
                    onClick = {
                        showLeaveDuringBuildDialog = false
                        onBack()
                    },
                ) { Text("后台继续并返回") }
```

此处只离开当前页，不能和取消动作交换文案。验收同时检查构建会话仍由原管理器持有。

#### F36-05 · BookExportScreen 的 onlyCachedFilter

`libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt:511-513`

```kotlin
                            selected = onlyCachedFilter,
                            onClick = { onlyCachedFilter = true },
                            label = { AppText("仅已缓存 (${state.exportableBookCount})") },
```

筛选开关和数量由阅读模块提供，标签直接拼接中文。验收切换阅读语言后只变显示，计数仍取可导出集合。

#### F36-05 · ExportConfigHeroCard 的 exportPictureFile

`libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt:1010-1014`

```kotlin
                if (!state.isEpubFormat) {
                    ToggleOptionChip(
                        label = "导出插图",
                        checked = state.settings.exportPictureFile,
                        onToggle = onToggleExportPictures,
```

非 EPUB 分支使用中文标签和既有导出开关。阅读侧资源应保留显示条件与回调，不引入宿主依赖。

#### F36-06 · InstalledModelPicker 的 busy 与 installed.isEmpty

`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationPickers.kt:54-57`

```kotlin
            if (busy) Text("任务进行中，完成或停止后可切换", Modifier.padding(horizontal = 16.dp, vertical = 6.dp),
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (installed.isEmpty()) Text("暂无已安装的模型，请从左抽屉的模型页下载或导入。",
                Modifier.padding(16.dp), style = MaterialTheme.typography.bodyMedium)
```

忙碌和空列表分别控制两段固定提示。只核本地嵌入界面的翻译覆盖，模型来源和执行器不变。

#### F36-07 · workflow_confirm_delete_selected_workflows_message 与 workflow_selected_count

`apps/android/src/main/res/values-en/strings.xml:203-205`

```xml
    <string name="workflow_confirm_delete_selected_workflows_message">Are you sure you want to delete the selected %1$d workflows? This action cannot be undone.</string>
    <string name="workflow_delete_selected_with_count">Delete Selected (%1$d)</string>
    <string name="workflow_selected_count">Selected %1$d workflows</string>
```

删除说明和选中状态都直接附加 workflows。以 1 和 2 分别检查数量语法与数字，括号数量按钮不用强加名词。

#### F36-08 · WorkflowSelectionBar 的 workflow_selected_count

`apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:434-438`

```kotlin
            Text(
                text = stringResource(R.string.workflow_selected_count, selectedCount),
                style = KiyoriTextStyles.tabular(MaterialTheme.typography.labelLarge),
                modifier = Modifier.weight(1f)
            )
```

选择数量的文本占同排剩余宽度。是否截断须用真实译文、窄宽度和大字号测量。

#### F36-08 · WorkflowSelectionBar 的 onSelectAll

`apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:439-442`

```kotlin
            if (selectedCount < totalCount) {
                TextButton(onClick = onSelectAll, modifier = Modifier.heightIn(min = 48.dp)) {
                    Text(stringResource(R.string.select_all_current_list))
                }
```

未全选时显示全选，另见 444–447 行在已选数大于零时显示清空。取部分选择才能同时覆盖两个按钮。
