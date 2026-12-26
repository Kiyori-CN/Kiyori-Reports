---
id: "42"
wave: 9
title: "内置 JS/TS 扩展包（`extensions/` 与 `assets/packages/`）专项审计"
category: "JS/TS 扩展生态与 Android 资产交付"
scope: ["extensions", "apps/android/src/main/assets/packages", "tools/example_packages", "apps/android/src/main/assets/js", "apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg", "buildSrc", "ci", ".github/workflows"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-c-docs-standard", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 4
  p2: 3
verification_pending_items: 8
---

# 42 内置 JS/TS 扩展包（`extensions/` 与 `assets/packages/`）专项审计

**结论**　正式目录的 40 对 JS 逐字节相等，未检出退役控屏脚本或清单外演示资产。54 对根 TS/JS 的静态接口相符，重编译一致性仍待验。优先隔离测试同步，堵住响应正文进入诊断、发送回执误报和写请求沿用默认连接恢复策略的路径。没有直接证据认定已发包混入演示、线上重复提交或发生敏感数据泄露。

导航　[范围](#1-审计目标范围前置基线与扫描方法) · [逐件核对](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [边界](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [待验](#8-后续实测与-verification_pending-清单)

## 1. 审计目标、范围、前置基线与扫描方法

- 仅静态读取上述 main 基线。PowerShell 按相对路径枚举、以文件原始字节的可逆编码作区分大小写的精确比较，以 UTF-8 文本核对行数和符号。用 rg 检查扩展、清单、打包器、宿主桥、CI 和测试。未执行仓库脚本、安装、构建、Lint、单测、设备或网络操作。版本、权限、产品行为不扩面。终端仅看父仓调用，不审独立子模块。
- 规则来自 `AGENTS.md:55–59`、`CONTEXT.md:64–65`、`CONTEXT.md:99–104`、`CONTEXT.md:141–144`、`docs/doc-src/contracts/extensions_workspace.md:102–125`、`docs/doc-src/contracts/accessibility_automation.md:78`、`extensions/README.md:51–56` 和 `docs/TODO/formal_development_readiness/02_reproducible_development.md:51–54`。正式入口由清单判定，运行中启停另由 registry 持有。
- 已有基线覆盖范围（以下为报告库路径）　`work/20261226-blueprint-b-arch-deadcode/blueprint.md:85–87` 审查 WebView 脚本打印，`work/20261226-blueprint-c-docs/blueprint.md:26` 管脚本指南样例，`work/20261226-blueprint-e-perf-apk/blueprint.md:24–41` 管包体和宿主治理。本轮沿用其边界，核对各扩展的生产选择、发送确认和异常数据流。
- `work/full-audit-2026-12-26/reports/26_apk_size_assets_native_and_ondemand_audit.md:72`、同篇第 96 行已闭合资产体积与生成源，`work/full-audit-2026-12-26/reports/38_dead_code_dead_pages_and_junk_files_triage.md:89–91` 已识别样例和夹具。本文补逐件来源、测试与生产混写条件、类型和协议检查。未入白名单不等于无用，不重复申报体积、临时文件或死代码收益。
- 分母分三层。根目录全部 TS/JS、正式目录全部条目逐件比对。嵌套 TS 按所属目录和用途分组，目录入选不保证每个文件均被执行。ToolPkg 仅查 manifest、入口和代表 dist 调用链，未展开未生成归档，未对嵌套第三方 JS 逐句审计。禁止依据时间戳、缺少忽略产物或二进制推断过期。

## 2. 现状量化画像与热点分布

### 从清单到宿主

`tools/example_packages/packages_whitelist.txt:1–54` 的 54 个唯一条目分成 40 个普通 JS 和 14 个容器。根目录 54 个 TS 全有同名 JS，58 个 JS 中 36 个有根 TS 且正式入选，18 个有根 TS 但不入选，余 4 个均入选。正式目录 40 个文件合计 1,307,468 B，多余、缺少、字节不同各 0。三份直接维护源的 `extensions/media_studio.js:237–238`、`extensions/question_bank.js:391–392`、`extensions/web_packager.js:273–274` 分别委托原 Tools.System 能力。三份 JS 中上述 HTTP 客户端、catch 和 console.warn/error 调用各 0，不混入 TS 计数。

`extensions/tsconfig.json:3–15`、`extensions/tsconfig.json:26–34` 按根 *.ts 和类型目录输出同目录 ES2020 JS。普通脚本的 `tools/example_packages/sync_example_packages.py:158–196` 判断同名 TS 后按输入签名预编译，`tools/example_packages/sync_example_packages.py:310–323` 检查同名子项目。特例 `package.json:14–15`、`extensions/github/build.js:58–81` 从 `extensions/github/src/index.ts:1` 提取 banner，经 esbuild 打成单一 CJS。目录容器则由 `apps/android/build.gradle.kts:424–429`、`apps/android/build.gradle.kts:1380–1386` 为各 Variant 注册，`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateBundledToolPkgAssetsTask.kt:119–137` 跳过普通 JS、校验目录入口，第 190 行写生成目录。普通 JS 仍来自主 assets，`apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:1304–1318` 的 scanAssetPackages 按资产列表分流。扫描、注册和启用是不同事件。

### 逐件对应与漂移判定

每行以相同文件名连接 `extensions/` 与 `apps/android/src/main/assets/packages/`。白名单列是 `tools/example_packages/packages_whitelist.txt` 行号。S 表示根 TS 和 JS 首个 METADATA 块（仅折叠 CRLF）及显式 exports.名称 赋值序列相等，T 为没有 METADATA 的桥测试，仅导出相等，G 为 GitHub 子项目入口与 bundle 同样两项相等，J 为原生 JS 源，无 TS 比较。S/T/G 均待重编，不能由签名证明函数体等价。末列“同”指 JS 与 Android 同名文件原始字节相等，“无”表示按清单预期不入选。

| 源文件 | extensions 下的 JS | 白名单行 | TS 静态核对 | JS 字节 | 正式资产 |
| --- | --- | ---: | --- | ---: | --- |
| `extensions/12306.ts` | `12306.js` | 1 | S | 52239 | 同 |
| `extensions/ai_chat.ts` | `ai_chat.js` | — | S | 16015 | 无 |
| `extensions/arxiv_search.ts` | `arxiv_search.js` | 2 | S | 13401 | 同 |
| `extensions/automatic_baidu_map_assistant.ts` | `automatic_baidu_map_assistant.js` | — | S | 28443 | 无 |
| `extensions/automatic_bilibili_assistant.ts` | `automatic_bilibili_assistant.js` | — | S | 36973 | 无 |
| `extensions/automatic_xiaohongshu_assistant.ts` | `automatic_xiaohongshu_assistant.js` | — | S | 49250 | 无 |
| `extensions/baidu_map.ts` | `baidu_map.js` | — | S | 45784 | 无 |
| `extensions/beeimg_image_uploader.ts` | `beeimg_image_uploader.js` | — | S | 7112 | 无 |
| `extensions/bilibili_tools.ts` | `bilibili_tools.js` | — | S | 29946 | 无 |
| `extensions/brave_search.ts` | `brave_search.js` | 3 | S | 35861 | 同 |
| `extensions/browser_development.ts` | `browser_development.js` | 35 | S | 6813 | 同 |
| `extensions/browser.ts` | `browser.js` | 34 | S | 24649 | 同 |
| `extensions/code_runner.ts` | `code_runner.js` | 4 | S | 186727 | 同 |
| `extensions/crossref_search.ts` | `crossref_search.js` | 5 | S | 17384 | 同 |
| `extensions/daily_life.ts` | `daily_life.js` | 6 | S | 72333 | 同 |
| `extensions/douyin_download.ts` | `douyin_download.js` | — | S | 12570 | 无 |
| `extensions/duckduckgo_search.ts` | `duckduckgo_search.js` | 7 | S | 12540 | 同 |
| `extensions/extended_chat.ts` | `extended_chat.js` | 14 | S | 28645 | 同 |
| `extensions/extended_file_tools.ts` | `extended_file_tools.js` | 10 | S | 12124 | 同 |
| `extensions/extended_http_tools.ts` | `extended_http_tools.js` | 9 | S | 10350 | 同 |
| `extensions/extended_memory_tools.ts` | `extended_memory_tools.js` | 8 | S | 32039 | 同 |
| `extensions/ffmpeg.ts` | `ffmpeg.js` | 11 | S | 9039 | 同 |
| `extensions/file_converter.ts` | `file_converter.js` | 12 | S | 15246 | 同 |
| `extensions/github/src/index.ts` | `github.js` | 13 | G | 54775 | 同 |
| `extensions/hex_editor.ts` | `hex_editor.js` | — | S | 17539 | 无 |
| `extensions/java_bridge.ts` | `java_bridge.js` | — | T | 10561 | 无 |
| `extensions/jmcomic.ts` | `jmcomic.js` | — | S | 36242 | 无 |
| `extensions/kiyori_editor.ts` | `kiyori_editor.js` | 33 | S | 144659 | 同 |
| `extensions/media_studio.js` | `media_studio.js` | 52 | J | 23804 | 同 |
| `extensions/minimax_draw.ts` | `minimax_draw.js` | 16 | S | 29221 | 同 |
| `extensions/music.ts` | `music.js` | 23 | S | 27941 | 同 |
| `extensions/nanobanana_draw.ts` | `nanobanana_draw.js` | 15 | S | 28888 | 同 |
| `extensions/network_test.ts` | `network_test.js` | — | S | 30307 | 无 |
| `extensions/openai_draw.ts` | `openai_draw.js` | 29 | S | 26025 | 同 |
| `extensions/openalex_search.ts` | `openalex_search.js` | 32 | S | 10857 | 同 |
| `extensions/pdf_vision_parser.ts` | `pdf_vision_parser.js` | — | S | 23303 | 无 |
| `extensions/pubmed_search.ts` | `pubmed_search.js` | 38 | S | 12264 | 同 |
| `extensions/qq_intelligent.ts` | `qq_intelligent.js` | — | S | 16337 | 无 |
| `extensions/question_bank.js` | `question_bank.js` | 53 | J | 33951 | 同 |
| `extensions/quick_start.ts` | `quick_start.js` | — | S | 22960 | 无 |
| `extensions/qweather.ts` | `qweather.js` | 18 | S | 13467 | 同 |
| `extensions/qwen_draw.ts` | `qwen_draw.js` | 17 | S | 26390 | 同 |
| `extensions/reader.ts` | `reader.js` | — | S | 28052 | 无 |
| `extensions/semantic_scholar_search.ts` | `semantic_scholar_search.js` | 49 | S | 8397 | 同 |
| `extensions/serpapi_search.ts` | `serpapi_search.js` | 19 | S | 21081 | 同 |
| `extensions/siliconflow_draw.ts` | `siliconflow_draw.js` | 20 | S | 31882 | 同 |
| `extensions/super_admin.ts` | `super_admin.js` | 21 | S | 28591 | 同 |
| `extensions/system_tools.ts` | `system_tools.js` | 22 | S | 45551 | 同 |
| `extensions/tasker.ts` | `tasker.js` | — | S | 2686 | 无 |
| `extensions/tavily_search.ts` | `tavily_search.js` | 24 | S | 23565 | 同 |
| `extensions/time.ts` | `time.js` | 25 | S | 18210 | 同 |
| `extensions/various_search.ts` | `various_search.js` | 26 | S | 41558 | 同 |
| `extensions/vflow_trigger.ts` | `vflow_trigger.js` | — | S | 2099 | 无 |
| `extensions/web_packager.js` | `web_packager.js` | 54 | J | 37391 | 同 |
| `extensions/workflow.ts` | `workflow.js` | 27 | S | 23282 | 同 |
| `extensions/xai_draw.ts` | `xai_draw.js` | 28 | S | 43880 | 同 |
| `extensions/zhipu_draw.ts` | `zhipu_draw.js` | 39 | S | 8737 | 同 |
| `extensions/zhipu_search.ts` | `zhipu_search.js` | 40 | S | 13711 | 同 |

54 对中 53 对 S、1 对 T，导出序列不一致 0。另按 function 名称顺序（计入泛型声明）复核，根目录 53 对直接一致，唯一差项是 `extensions/code_runner.ts:380` 的 declare function require，仅类型声明，擦除后序列一致。G 的 bundle 还含其他模块，不能按 index 单文件内部函数数判错。没有足够证据把任一项列为确定未重编，V42-01 覆盖所有 S/T/G。

### 退役名、示例与装配边界

- 顶层 26 个 manifest 目录，正式的 14 个均存在 dist/main.js。按白名单顺序为 openai_web_search、deepseek_web_search、context_limiter_c、windows_control、linux_ssh、deepsearching、message_insert、apktool、remote_kiyori、worldbook、qqbot、thinking_guidance、bilibili_toolkit、office_suite。其余 12 个为 custom_ai_provider、debug_msg_dump、desktop_widget_demo、dino_runner、sidebar_account_book、sidebar_bing_action、sidebar_model_sites、sidebar_opencode、sidebar_sillytavern、subagent、template_try、toolpkg_wasm_demo。github 为普通 bundle，types 为声明目录。
- `extensions/desktop_widget_demo/manifest.json:3–5`、`extensions/toolpkg_wasm_demo/manifest.json:3–5` 具有真实示例入口。后者在 `.github/workflows/pr-check.yml:337–340` 做 pack 测试。普通演示 `extensions/quick_start.ts:105`、`extensions/java_bridge.ts:1–9` 和网络测试 `extensions/network_test.ts:173` 都不在正式目录。例外是测试同步会改变现场，见 F42-01。
- 对 extensions、正式资产、tools/example_packages、ci 与工作流检索完整 `automatic_ui_base`、`automatic_ui_subagent` 均零命中。近名 `extensions/subagent/manifest.json:3` 是 com.kiyori.subagent_bundle，`extensions/automatic_xiaohongshu_assistant.ts:247` 直接用 Tools.UI，不能按前缀判失效依赖。历史清单 `docs/TODO/builtin_script_plugin_standardization/index.md:125` 与退役说明 `docs/doc-src/contracts/accessibility_automation.md:78` 均不装配脚本。
- `apps/android/src/main/java/com/kiyori/runtime/extensions/plugins/screencontrol/NativeScreenControlPlugin.kt:29` 明示接替。旧名仍见 `apps/android/src/main/java/com/kiyori/runtime/extensions/toolpkg/PackageManager.kt:91–108` 的退役名单、同文件第 1793–1815 行偏好清理与旧 base 文件处理、第 2619 行导入拒绝，以及 `apps/android/src/main/java/com/kiyori/feature/chat/components/part/PhoneAutomationResultCard.kt:114–125` 历史结果识别。两名均有偏好治理，不能由这段文件清理推导两种外部旧文件已全部消失。动态拼接与设备外部安装保留 V42-03。

### TS 风险候选量化

rg 枚举 227 份 .ts，先剥离 27 份 .d.ts 和 3 份 worldbook/tests，余 197 份实现候选。A、G、C 共 143 份属生产入选来源范围，B、D 共 54 份未入选。按原文跨行、区分大小写、非重叠匹配，数字为“文件数/命中数”。词元按单词边界，as string 允许中间空白，String 后要求左括号。catch 只计块语法（含绑定与无绑定，不计 Promise.catch），裸为无绑定，空为花括号内仅空白。console 仅 warn 或 error 调用。过滤名列统计标识符含 redact、sanitiz 或 mask 的调用形文本，忽略大小写，含声明。未剔除注释、字符串、嵌入式脚本，不作为 AST 违规率或脱敏覆盖率。

| 组别 | 文件/物理行 | any | unknown | as string | String 调用 | catch | 裸 | 空 | console | 过滤名 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A 正式根 TS | 36/24762 | 15/227 | 24/196 | 3/3 | 26/312 | 33/157 | 7/11 | 0/0 | 31/88 | 13/79 |
| G github 子项目 | 13/1415 | 12/75 | 0/0 | 0/0 | 7/24 | 3/5 | 0/0 | 0/0 | 0/0 | 0/0 |
| C 白名单容器 | 94/34216 | 10/46 | 42/336 | 1/7 | 33/238 | 38/146 | 5/7 | 0/0 | 24/44 | 7/27 |
| B 非入选根 TS | 18/11255 | 15/203 | 7/25 | 1/1 | 12/70 | 17/100 | 1/3 | 0/0 | 16/56 | 1/3 |
| D 其他子目录实现 | 36/6602 | 3/16 | 13/65 | 0/0 | 16/92 | 14/31 | 1/1 | 1/1 | 3/9 | 2/3 |
| 声明 | 27/11434 | 12/90 | 8/45 | 1/1 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| 测试 | 3/474 | 0/0 | 1/4 | 0/0 | 3/24 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |

- A/G/C 合计 60,393 行，any 348、unknown 532、as string 10、String 574、catch 308（裸 18、纯空 0）、console 132。A 中 `extensions/code_runner.ts:2962` 所在文件 96 个 any，`extensions/daily_life.ts:1550–1552` 所在文件 53 个，合计 149/227。声明和外部 JSON 需要分离看，`extensions/nanobanana_draw.ts:409–428` 对 JSON 使用 unknown 后先判类型，和 `extensions/qwen_draw.ts:425` 一样已有 typeof，断言冗余但未见把未检查的 getEnv 强转。另一个根命中 `extensions/code_runner.ts:2840` 是联合类型初始化。C 的 7 个集中在 deepsearching。
- `extensions/kiyori_editor.ts:2303` 所在文件 3,830 行、29 个 catch 中 5 个裸。第 2320、2384 行是解析探测，第 2461 行涉及 HJSON 多格式，不能与删除失败合并处理。C 的 `extensions/windows_control/src/packages/windows_control.ts:886` 注明后续统一未知提交，不应回显正文。唯一纯空在非生产 `extensions/debug_msg_dump/src/main.ts:6–7`。反例 `extensions/nanobanana_draw.ts:323` 的 sanitizeFileName 只处理文件名。捕获了 error 参数或存在过滤名都不能证明脱敏。
- 生产来源按行数前五为 kiyori_editor 3,830、code_runner 3,036、`extensions/worldbook/src/ui/worldbook_manager/index.ui.ts:1` 2,020、`extensions/windows_control/src/packages/windows_control.ts:1` 1,672、daily_life 1,629。长文件按交付协议分治，不按行数做功能裁剪。

### HTTP 超时和错误判据

限定上述 197 份实现中的直接构造或调用，未将浏览器、上传下载、动态 toolCall、拼接 URL 或其他网络桥折算为 OkHttp。每格为文件数/处数，三项超时按 connect、read、write 合计，末列含 .isSuccessful、.statusCode、.status_code 或 .code 字段候选，存在同名非 HTTP 用途。

| 范围 | OkHttp.newBuilder | 三项超时方法 | 显式 retryOnConnectionFailure(false) | OkHttp.newClient | Tools.Net.http 或 httpGet/Post | 状态字段候选 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 18/18 | 18/54 | 11/11 | 0/0 | 0/0 | 20/108 |
| G | 1/1 | 1/3 | 0/0 | 0/0 | 0/0 | 1/2 |
| C | 0/0 | 0/0 | 0/0 | 0/0 | 4/4 | 12/51 |
| B | 3/3 | 3/9 | 0/0 | 4/4 | 0/0 | 7/51 |
| D | 1/1 | 1/3 | 0/0 | 0/0 | 3/3 | 4/16 |

- 23 个 builder 均见三项配置，4 个 newClient 在非生产 bilibili_tools、douyin_download、jmcomic、network_test。直接 Tools.Net 调用中 D 的 3 个为 httpGet，C 的 4 个为 http，全部给连接和读取，只有 `extensions/windows_control/src/packages/windows_control.ts:860–872` 同时给写入与禁恢复。其余为 `extensions/message_insert/src/shared.ts:873–896`（GET，检查非 2xx、空正文与解析）、`extensions/qqbot/src/shared/qqbot_openapi.ts:41–57`、`extensions/remote_kiyori/src/packages/remote_kiyori.ts:365–379`。另见 `extensions/extended_http_tools.ts:64–86` 直接 toolCall，沿用宿主默认值，大正文写失败保留状态与预览，见同文件第 99–120 行。
- `extensions/types/okhttp.d.ts:115–139` 规定毫秒，`apps/android/src/main/assets/js/OkHttp3.js:17–23`、同文件第 100–112 行将毫秒向上取整为至少一秒，默认连接/读/写 10/30/30 秒。直接 http_request 在 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardHttpTools.kt:234–249` 缺参取 15/20/15。阶段超时并非任务总截止时间，未显式设置也不能判无超时。

## 3. 制度性与根因诊断

1. **同一目录承担三种职责。** 正式 JS 由同步器复制，容器由 Gradle 在构建目录生成，本地同步和测试却仍把目录归档写到主 assets。旧审计器要求源码树中存在归档，直接与可复现开发合同冲突。只检查必要项存在，无法证明未多带示例。
2. **来源新鲜度和副本相等是两次证明。** `ci/test/test_toolpkg_sync.py:85–107` 与 `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/BuiltInPackageMetadataContractTest.kt:70–83` 已校验来源 JS 与资产，但两份一起旧也可能通过。缓存把输入签名当作输出仍然正确的充分条件，重编后工作流也只点名一部分文件。
3. **失败从业务层进入同一 catch。** 解析失败被变为空对象，HTTP 成功被当作提交确认，原始错误对象又被当作用户消息与日志。外部回执不可控，应该保留失败阶段、必要关联 ID、原始业务终态，同时独立约束可写入诊断的字段。参照 `extensions/12306.ts:702–714` 的固定 code/stage 与唯一完成点。
4. **宿主已有类型在适配层被抹去。** `extensions/types/toolpkg.d.ts:481–496` 与同文件第 627–634 行给定 Hook 负载，`extensions/types/index.d.ts:275` 给定 getEnv 可空语义。根配置允许隐式 any，泛化包装器把兼容输入、内部运算与宿主回调混在一起，单靠 tsc 成功无法落实 AGENTS 的约束。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F42-01` | P1 | `tools/example_packages/sync_example_packages.py:852`、`.github/workflows/pr-check.yml:342` | 测试和普通打包写正式目录，后继构建可能消费额外项 | 生成目录与清单校验分离 | 中 | 需兼容设计 |
| `F42-02` | P1 | `extensions/xai_draw.ts:718`、`extensions/github/src/github/api.ts:78` | 响应正文经异常流入日志或工具失败结果 | 诊断缺少字段约束 | 中 | 需兼容设计 |
| `F42-03` | P1 | `extensions/qqbot/src/shared/qqbot_openapi.ts:24–30`、`extensions/qqbot/src/shared/qqbot_runtime.ts:444` | 无效 2xx 回执仍投影发送成功 | 传输和业务判据混用 | 中 | 需兼容设计 |
| `F42-04` | P1 | `extensions/nanobanana_draw.ts:44–49`、`extensions/remote_kiyori/src/packages/remote_kiyori.ts:365–373` | 部分提交请求隐式继承连接恢复，响应丢失时缺明确提交边界 | 缺少按操作核对的请求策略 | 中 | 需兼容设计 |
| `F42-05` | P2 | `tools/example_packages/sync_example_packages.py:185–196`、`tools/example_packages/sync_example_packages.py:1011–1033` | 命中缓存后不复核输出内容，TS 到 JS 的显式 CI 差异检查不完整 | 增量构建证据不足 | 中 | 否 |
| `F42-06` | P2 | `extensions/deepsearching/src/plugin/deep-search-plugin.ts:45–50`、`extensions/kiyori_editor.ts:2424–2435` | Hook 类型扩宽后再断言，解析和删除异常被同一分支吞没 | 适配边界不清 | 中 | 需兼容设计 |
| `F42-07` | P2 | `extensions/code_runner.ts:2948–2984`、`extensions/daily_life.ts:1550–1583` | 运行器、宿主协议和完成回调耦合，拆分容易破坏自包含函数或结果 | 入口和执行责任未分离 | 高 | 需兼容设计 |

### P1 证据与反证

**F42-01**　`tools/example_packages/sync_example_packages.py:365–382` 的 _collect_all_example_items 收集根 JS 和 manifest 目录，本基线候选 58+26，较生产清单多 18+12。第 929–938 行选择 test 或普通清单，第 998–1033 行在同一 packages_dir 删计划外输出、复制 JS、打包容器。即使 normal 模式也有归档写回。第 1042 行的 no-hot-reload 仅影响设备步骤。`ci/script/pr_check.py:30–38` 与第 75–76 行把清单变更同时送入两个检查，`ci/test/test_pr_check.py:175–179` 已断言。候选作业 `.github/workflows/pr-check.yml:298–304`、第 337–345 行先做测试同步，第 519–534、556 行再执行含 assembleDebug 的完整检查。前序成功、两个条件都成立时共享工作区可能带入未入选 JS，并出现同名归档双来源。没有观察到实际构建结果。独立 Android 工作流 `.github/workflows/android-build.yml:281` 明确由 Gradle 生成，当前目录也干净，故不推断发布污染。

`tools/example_packages/audit_packages.py:47` 的退役名表只列 google_search.js，第 564–569 行对每个目录要求存在主树归档，第 575–593 行核 APK 用期待项和特定退役名，未校验完整集合相等。在当前只含 40 JS 的干净目录，这一归档存在性条件和 Gradle 合同不一致。不要以补交 14 个归档来消除误报。

**F42-02**　`extensions/xai_draw.ts:433–440` 有 sanitizeDiagnosticText，但视频创建第 718、726 行直接拼 response.content，第 982–988 行打印错误对象、回传 message 和 stack。实际副本 `apps/android/src/main/assets/packages/xai_draw.js:674`、第 908 行同在。`extensions/github/src/github/api.ts:75–81` 将非成功正文装进 Error，`extensions/github/src/utils/wrap.ts:18–24` 输出错误正文和堆栈，`apps/android/src/main/assets/packages/github.js:339–340` 可见拼接。`extensions/nanobanana_draw.ts:403–425` 和第 717–723 行同类，`extensions/code_runner.ts:2976–2984` 及 `extensions/daily_life.ts:1576–1583` 另有宿主异常直出。脚本层未形成强制过滤边界，最终是否落盘取决于宿主和实际内容。已有 `ci/test/test_toolpkg_sync.py:204–220` 保护 super_admin 与 file_converter，不能用其覆盖其他入口。保留授权的业务输出，避免把用户显式请求的 stdout/stderr 等同于可原样写日志的诊断。

**F42-03**　`extensions/qqbot/src/packages/qqbot.ts:316–317` 导出私聊、群聊两个工具。`extensions/qqbot/src/shared/qqbot_openapi.ts:24–30` 解析失败回空对象，requestJson 在第 50–58 行仅据 2xx 给 success，openApiRequest 在第 105–118 行透传。`extensions/qqbot/src/shared/qqbot_runtime.ts:435–451`、第 474–490 行直接取 response.success，故“传输 2xx、非预期 JSON”分支仍会成功且 error 为空。对应 `extensions/qqbot/dist/shared/qqbot_openapi.js:38–42` 与 `extensions/qqbot/dist/shared/qqbot_runtime.js:387`、第 417 行相同。`extensions/qqbot/src/shared/qqbot_auto_reply.ts:835–865` 也依赖该位。反证是 token 与 gateway 在 openapi 源第 87、124 行另验必要字段。具体哪些空响应由接口允许须按各端点合同核实，不能全局把空体当失败，也不能声称消息已经丢失。

**F42-04**　A 的 18 个 builder 中 11 个显式禁恢复，其余七个均有绘图 POST，见 `extensions/minimax_draw.ts:495`、`extensions/openai_draw.ts:448`、`extensions/qwen_draw.ts:407`、`extensions/siliconflow_draw.ts:406`、`extensions/zhipu_draw.ts:155`、`extensions/xai_draw.ts:708`、`extensions/nanobanana_draw.ts:398`。另有 `extensions/github/src/github/api.ts:54–75` 的混合读写客户端、`extensions/remote_kiyori/src/packages/remote_kiyori.ts:528–560` 的远端请求与 QQBot 发送。桥默认 true 传至宿主，允许底层连接恢复。它和脚本显式再次 POST 是两个机制，不能据此推断一定重放。已有 `tools/example_packages/http_bridge.test.mjs:14–36` 覆盖选项和单次桥提交，`extensions/nanobanana_draw.ts:516–524` 在查询失败和等待超时时保留任务 ID，`extensions/windows_control/src/packages/windows_control.ts:872–886` 已按写请求禁恢复。应保留这些语义，优先约束无幂等保证的写入。

### P2 证据与反证

- **F42-05**　`tools/example_packages/sync_example_packages.py:100–129` 使用内容签名，已有正向缓存能力。根签名覆盖 TS、声明和 tsconfig，未含根锁文件和实际编译器身份。第 277–281 行 _compute_plan_signature 对 copy 只签来源，第 1015、1026 行仅看目标存在及旧计划签名，目标被独立改写可命中 skip。`.github/workflows/pr-check.yml:305–311` 和第 322–332 行、`.github/workflows/android-build.yml:253–274` 显式点名五个学术 JS、kiyori_editor 和 github。根 36 个正式 TS 仅 6 个在这两段根产物差异清单，余 30 个仍可能受后续 JVM/行为测试间接保护，不能推断完全未检查。
- **F42-06**　`extensions/deepsearching/src/plugin/deep-search-plugin.ts:93–104`、第 133、162–165、220–224、250–252 行混用 Hook 与 unknown 联合、Record、断言和 String，甚至将取消句柄 as any。编译后 `extensions/deepsearching/dist/plugin/deep-search-plugin.js:82–90` 仍有全事件序列化和强转。`extensions/kiyori_editor.ts:2409–2438` 的 delete_duplicate_external_js_package_files 把读、解析和删除包在“不可解析”同一 catch，删除失败也无诊断。旧调用形状和非包文件跳过均有价值，需拆分阶段。
- **F42-07**　`extensions/code_runner.ts:394–402` 已校验终端会话、退出码，第 1558、2910、2948 行把 webappSmokeRuntime 整个函数转成字符串交给 Node。外提依赖会改变该闭包。第 3016–3036 行共 21 个 exports；`extensions/daily_life.ts:1610–1629` 共 20 个。二者都在业务 try 内 complete、catch 内再 complete，回调若抛出会进入第二次尝试。宿主 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExecutionScriptBuilder.kt:524–540`、第 587–600 行已有 completed 门闩和序列化失败处理，`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:3138–3147` 也查 future。故只报告包装层耦合，不宣称双重执行。

## 5. 分阶段打磨与重构方案

以下为未来工单，未改任何产品文件。按责任拆分，甲至辛互斥。每个根脚本工单独占指定 `extensions/<名>.ts`、`extensions/<名>.js` 和 `apps/android/src/main/assets/packages/<名>.js` 三件，产物通过正式链生成。容器工单独占所列 src 及相对同名 dist/*.js，禁止把 .toolpkg 提交入树。新增测试文件均为建议路径。基线、选择规则与生成器只由甲、乙维护，其余工单不改工作流或共用声明。

### Phase 1 低风险快赢

- **甲 · 同步隔离与缓存（F42-01、05）**　独占 `tools/example_packages/sync_example_packages.py`、`ci/test/test_toolpkg_sync.py`、`ci/README.md`。建议 `plan_outputs(mode, plans, root) -> SyncLayout` 将正式 copy 限定白名单 JS，normal 的本地 pack 和 test、额外 include 均导向独立构建暂存区，热重载从本次选定目录读取，保留设备显式开关。分区状态和删除范围，绝不清理用户目录。缺清单、缺必需来源、目的名冲突在写前失败。缓存签名纳入锁文件、实际编译器版本、所需产物摘要，命中仍核对目标字节和完整性，异常先报差异，避免静默覆盖。收益为测试不改主资产，缓存失效可定位。
- **乙 · 产物验收（F42-01、05）**　独占 `tools/example_packages/audit_packages.py`、`tools/example_packages/test_audit_packages.py`、`.github/workflows/pr-check.yml`、`.github/workflows/android-build.yml`。甲接口就绪后接线。建议 `audit_inventory(whitelist, source_assets, generated_assets, apk)` 分层验证，源码层只需 JS，归档层只查指定生成目录或 APK，输入未提供就报告未验，不从主树补归档。重编输出与提交前快照比较，在同步前报差；完整作业在主树未污染条件下组装。收益为消除归档误报并阻断测试混装。
- **丙 · 编辑器清理（F42-06）**　独占 kiyori_editor 三件与 `tools/example_packages/kiyori_editor.test.mjs`。将解析候选、读失败、已确认重复项的删除失败拆成三个有标签结果，仅成功项进入 removedPaths。固定事件名、受限原因码、操作阶段和计数替代原始路径。保留 HJSON 和旧包识别，未确认同包绝不删除，清理失败不伪报已清除。

### Phase 2 核心治本

- **丁 · 写请求与绘图失败（F42-02、04）**　独占 minimax_draw、openai_draw、qwen_draw、siliconflow_draw、zhipu_draw、xai_draw、nanobanana_draw 三件组，另含 `extensions/github/src/github/api.ts`、`extensions/github/src/utils/wrap.ts`、`extensions/github/src/index.ts`、`extensions/github.js`、`apps/android/src/main/assets/packages/github.js`、`extensions/remote_kiyori/src/packages/remote_kiyori.ts` 及对应 dist、拟增 `tools/example_packages/write_request_policy.test.mjs`。按操作区分提交、查询，写入且无服务端幂等保证时给 builder 显式 false 或 Tools.Net 对应字段，保留原超时、代理、授权与既有轮询。建议每个独立包内部实现相同私有签名 `projectFailure(stage, status, cause): SafeFailure`，只选固定阶段、状态码、分类和必要任务关联，保留原 message/error_stack 键的安全值，未知提交明确提示核对原任务。不增加自动重试、改端点或暴露凭据。用同一测试断言各包行为，不增加全局脚本依赖。
- **戊 · QQBot 发送确认（F42-02、03、04）**　独占 `extensions/qqbot/src/shared/qqbot_openapi.ts`、`extensions/qqbot/src/shared/qqbot_runtime.ts`、`extensions/qqbot/src/shared/qqbot_auto_reply.ts` 及对应 dist、拟增 `tools/example_packages/qqbot_send_contract.test.mjs`。新增包内 `decodeSendReceipt(status, content): SendOutcome`，分别表示已确认、明确拒绝、提交未知。先核对当前端点允许的空成功及必要字段；遇不合约 2xx 不推定送达，保留 httpStatus、原 success 和必要回执字段，未知单独说明。仅发送路径消费此判据，token、gateway、本地服务保留各自要求。显式禁发送恢复，检查写超时单位，禁止把未知直接放回复发队列。现有发送授权、服务生命周期和记录 owner 不动。
- **己 · Hook 类型（F42-06）**　独占 `extensions/deepsearching/src/plugin/deep-search-plugin.ts` 及对应 dist、拟增 `tools/example_packages/deepsearching_hook_contract.test.mjs`。入口按 ToolPkg 事件类型直接消费 eventPayload，旧形状只在一个兼容适配器中接收 unknown 并按字段守卫，字符串缺省用空值分支，取消句柄按 Java 代理实际契约收窄并保留 finally 注销。日志仅保留事件种类和结果，清除整包序列化。收益为声明漂移能由定向类型检查发现。

### Phase 3 长尾清债

- **庚 · 运行器（F42-02、07）**　独占 code_runner 三件、`tools/example_packages/code_runner_runners.test.mjs`、`tools/example_packages/code_runner_python.test.mjs`。先在原 IIFE 内分离终端结果解码（第 394–487 行）、工作区和环境（第 488–650 行）、语言执行（第 652–1557 行）、烟测（第 1558–2960 行）、入口投影。采用 `wrap<P,R>(run: (p: P) => Promise<R>)`，业务结果先映射，catch 不打印原错误，唯一 complete 在 try/catch 之后。保留 SourceOutput、退出码双命名、超时、独立输出流、旧 data 和 21 个导出。webappSmokeRuntime 及依赖留在同一可序列化函数，禁止提取到外部闭包或隐式 require。先锁定回归样本再按内部函数组拆解，避免改变构建器。
- **辛 · 生活工具（F42-02、07）**　独占 daily_life 三件与 `tools/example_packages/builtin_reliability.test.mjs`。保留 `extensions/daily_life.ts:408` 的 dailyLife 单入口，分出日期/状态、设备控制、天气、提醒/分享及终态映射。第 426–446 行的异构宿主值先做结构判别，第 889–909 行依旧委托 weather_service。建议 `daily_wrap<P,R>(run, params, successMessage, failMessage)` 用明确的 boolean、原结构结果、普通数据分支并在分支外提交一次；错误走安全分类。保留 20 个名字和时间戳、部分天气失败、手电筒未知态、编辑页仅已打开。不得引入第二个天气缓存或接管发送。
- 甲乙先合，后续工单仅再生成本工单对应产物，跨包生成差异先停审。庚辛的敏感错误收敛是各自第一笔提交，可提前独立评审，结构调整随后进行。脚本拆分默认保持单文件发布，待有独立复现和等价测试证据后再考虑源码物理拆分。

## 6. 兼容性、风险与红线核对表

| 不变量 | 白名单与检查点 | 回滚边界 |
| --- | --- | --- |
| 产品与平台 | 自有应用与辅助 APK 维持 0.1.0/1，库 0.1.0，内置生产包 1.0.0 与 API/schema、第三方版本和 BuildConfig.OPERIT_MARKET_COMPAT_VERSION 分开。原生 Android、Compose、Rust/JNI 路线不变 | 按原提交成组恢复源、JS、资产，不改版本号 |
| 状态与授权 | PackageManager、ToolPkgManager、SkillManager、MCPManager 各管原 registry。WeatherRepository、原消息/工作流、网络、EnvPreferences、终端与权限 owner 不变。保留 UI_CONTROLLER、原调试器、日志历史、NativeScreenControlPlugin | 恢复旧适配器和兼容读法，不重发未知提交，不重置启停或账户 |
| 身份与存储 | 保留 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、`apps/android/src/compatibility/`、AIDL/JNI、native 协议、ToolPkg ID、MCP、`.operit/config.json`、历史路由、数据库格式、ObjectBox 版本和 UID 备份。旧名识别、清偏好和拒导入必须保留 | 不引入迁移，无需降库。恢复对应构建与包快照，禁重装旧控屏包 |
| 进程、模块、离线 | :reader 不反依 :app，:nightmare 原 MainActivity、HarnessViewModel、执行器和 namespace 不动，:webtoapp:shell 独立，libraries/terminal 只看 gitlink。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、local.properties 和 work 恢复证据 | 只切回已核对清单、生成器与同代产物，禁删离线依赖、改联网或清空设备目录 |
| 资产与文档 | 保护三份 JS 源、GitHub 子项目、未入选示例、测试夹具、14 个正式容器和版本化 facade。根 README 双语文件不改，若另案需五项说明和双语核对；许可证和 docs/TODO/history 原义不动 | 保留历史，禁止从旧同步目录整树拷回。混装、协议漂移、敏感标记外泄均停止交付并复核，不关闭守卫放行 |

## 7. 防退化制度与自动化守卫设计

1. **构建前后双向差集**　甲乙先记录提交状态中的源与复制件，再在隔离工作区执行锁定工具链。按每个同名 TS、bundle、JS 源和 manifest 分类，缺项、多项、重名、大小写冲突、归档重复项或非预期嵌套项都列出精确路径。验证 test 不改变主资产，normal 不写回容器。缓存夹具覆盖只改目的文件、只改根 JS、丢失输出、只改锁文件和第二次无变化。现有 JVM 退役断言 `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/BuiltInPackageMetadataContractTest.kt:20–25` 直接点名 subagent，乙在 Python 全集守卫补 base 与两种退役引用。保留 `apps/android/src/test/java/com/kiyori/runtime/extensions/toolpkg/PhoneAutomationRetirementTest.kt:20–22` 的双名偏好夹具。
2. **类型和异常**　乙在既有 CI 步骤内复用锁定的 TypeScript 编译器 API，按项目解析 Hook 类型、返回 string 或 undefined 的宿主符号、as 断言、String 转换与 catch。只拦新增的已知类型扩宽、未收窄断言、直接输出异常对象/stack/响应和无诊断业务 catch。外部 JSON、Java 代理、合约探测或清理须有路径、符号、原因和复核测试，避免对声明、示例、生成件重复计债。历史词频仅作导航。
3. **离线行为夹具**　丁戊用虚构值捕获桥请求、console、失败对象与完成次数；校验阶段超时换算、提交禁恢复、丢响应后无第二次请求、成功体和错误体分离、任务 ID 保留。异步 Hook 的取消和迟到回调不得覆盖新调用。庚辛冻结 METADATA、状态工具、参数、导出与结果样本，并在独立上下文验证序列化函数仅依赖约定输入。任何守卫失败只输出路径、阶段、类别和计数。

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。命令面向获授权、依赖齐备且隔离的开发副本，在产品仓根串行运行，Python 为项目虚拟环境。新测例和同步隔离改造先落地再运行对应项。禁用真实账号、发送、设备热重载和实网。当前数目只作本基线断言，后续按已审清单求集合。

| 编号与状态 | 关联 | 建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V42-01 verification_pending | F42-05 | `node node_modules/typescript/bin/tsc -p extensions/tsconfig.json --pretty false`，`npm run build:examples:github`，`git diff --exit-code -- extensions apps/android/src/main/assets/packages` | 先保存提交快照，重编 54 对根 TS、1 个 GitHub bundle 与快照逐字节核对，核对 3 个直接 JS 未改，40 对正式副本无差。另查缺失及额外文件，不靠 diff 检查未跟踪输出 |
| V42-02 verification_pending | F42-01、05 | `python -B -m unittest ci.test.test_toolpkg_sync ci.test.test_pr_check`，`python -B -m unittest discover -s tools/example_packages -p test_audit_packages.py` | 模拟 normal/test 两种计划、输出被改、缺项、缓存冷暖与锁变化；测试区与正式区隔离，主目录无额外归档或示例，双作业条件仍受覆盖 |
| V42-03 verification_pending | F42-01 | `./gradlew.bat :app:testDebugUnitTest --tests "*BuiltInPackageMetadataContractTest" --tests "*PhoneAutomationRetirementTest" --no-daemon`，`./gradlew.bat :app:assembleDebug --no-daemon --console=plain`，`python -B tools/example_packages/audit_packages.py --apk build/android/app/outputs/apk/debug/app-debug.apk` | 乙改造后核 40 个普通 JS 和 14 个生成归档，无多项、重名或退役名。升级夹具清两名偏好、拒导入并保留无关包。另在获授权测试设备离线核验注册、启停与历史卡片，记录外部目录状态，不能用 APK 代替现场 |
| V42-04 verification_pending | F42-02、04 | `node --test tools/example_packages/http_bridge.test.mjs tools/example_packages/write_request_policy.test.mjs tools/example_packages/remote_kiyori.test.mjs` | 断言普通、流式、multipart 参数和单位；模拟读写超时、非成功正文、丢回执，写请求一次、无自动重送，原业务 ID 可查、日志和错误结果无合成敏感标记或原堆栈 |
| V42-05 verification_pending | F42-03、04 | `node node_modules/typescript/bin/tsc -p extensions/qqbot/tsconfig.json`，`node --test tools/example_packages/qqbot_send_contract.test.mjs` | 群与私聊、自动回复均覆盖有效回执、允许空体、无效体、明确拒绝及未知态；不虚报成功、不擅自补发，不改变 token、gateway 和本地控制判据 |
| V42-06 verification_pending | F42-06 | `node node_modules/typescript/bin/tsc -p extensions/deepsearching/tsconfig.json`，`node --test tools/example_packages/deepsearching_hook_contract.test.mjs tools/example_packages/kiyori_editor.test.mjs` | 校验 Hook 标准与兼容形状、缺省字符串、取消注销和迟到结果。非包跳过，读取与删除失败可区分且不暴露路径，HJSON 可读 |
| V42-07 verification_pending | F42-02、07 | `node --test tools/example_packages/code_runner_runners.test.mjs tools/example_packages/code_runner_python.test.mjs tools/example_packages/terminal_timeout.test.mjs` | 用模拟终端对齐 21 个导出、旧 data、stdout/stderr、退出码、超时和会话；新增独立烟测函数字符串验证、完成回调抛错只尝试一次，诊断无原始异常 |
| V42-08 verification_pending | F42-02、07 | `node --test tools/example_packages/builtin_reliability.test.mjs tools/example_packages/qweather.test.mjs` | 20 个导出不变，日期、手电筒未知态、天气部分失败、编辑待确认与完成异常均按原协议交付，唯一 weather_service、唯一完成点、无重复业务操作 |

### 可核验源码摘录

#### F42-01 · main 的 packages_dir

`tools/example_packages/sync_example_packages.py:851-853`

```python
    examples_dir = repo_root / "extensions"
    packages_dir = repo_root / "apps/android" / "src" / "main" / "assets" / "packages"
    default_whitelist_file = tools_dir / "packages_whitelist.txt"
```

同步目标直接指向主 assets。第 1011、1021、1032 行在此目录分别拼目标、复制普通 JS 和写归档。

#### F42-01 · main 的 sync_mode

`tools/example_packages/sync_example_packages.py:929-934`

```python
    if sync_mode == "test":
        whitelist = _collect_all_example_items(examples_dir)
    elif args.whitelist:
        whitelist = _read_whitelist_file(Path(args.whitelist))
    elif default_whitelist_file.exists():
        whitelist = _read_whitelist_file(default_whitelist_file)
```

测试模式走全量收集，普通模式可用指定或默认名单。`.github/workflows/pr-check.yml:341-343` 只在条件满足时触发测试同步，不能由此判断某个 APK 已混入额外项。

#### F42-01 · GenerateBundledToolPkgAssetsTask 的 manifestCandidates

`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateBundledToolPkgAssetsTask.kt:121-126`

```kotlin
            if (manifestCandidates.isEmpty()) {
                check(normalized.endsWith(".js", ignoreCase = true)) {
                    "Bundled ToolPkg has no manifest: $item"
                }
                return@forEach
            }
```

缺清单的普通 JS 被跳过，Gradle 的容器生成与主 assets 是两条路径。验收时分别比对，不能把生成的容器补写进主目录。

#### F42-02 · createVideoTask 的失败分支

`extensions/xai_draw.ts:716-719`

```typescript
        const response = await request.build().execute();
        if (!response.isSuccessful()) {
            throw new Error(`xAI 视频创建任务失败: ${response.statusCode} - ${response.content}`);
        }
```

非成功响应正文已进入异常文本。`extensions/xai_draw.js:674-674` 为生成 JS，`apps/android/src/main/assets/packages/xai_draw.js:674-674` 为打包输入，同一表达式仅摘 TS 源。

#### F42-02 · draw_video_wrapper 的诊断出口

`extensions/xai_draw.ts:982-987`

```typescript
        } catch (error) {
            console.error("draw_video 执行失败:", error);
            complete({
                success: false,
                message: `xAI 视频生成失败: ${getErrorMessage(error)}`,
                error_stack: getErrorStack(error)
```

包装层同时传递错误对象、消息与栈。用合成占位文本检查诊断边界，是否写入持久日志仍取决于宿主。

#### F42-03 · parseResponseJson 的解析异常

`extensions/qqbot/src/shared/qqbot_openapi.ts:29-31`

```typescript
    } catch (_error) {
        return {};
    }
```

解析异常被折合为空对象。下游要按端点要求区分空响应与必须具有业务字段的回执。

#### F42-03 · requestJson 的 success

`extensions/qqbot/src/shared/qqbot_openapi.ts:52-57`

```typescript
    return {
        success: statusCode >= 200 && statusCode < 300,
        statusCode,
        contentType: asText(response?.contentType),
        body: content,
        json: parseResponseJson(content)
```

success 单看 HTTP 范围，json 的值不参与这个判定。`extensions/qqbot/dist/shared/qqbot_openapi.js:38-42` 是目录包编译结果。

#### F42-03 · qqbot_send_c2c_message 的返回对象

`extensions/qqbot/src/shared/qqbot_runtime.ts:443-446`

```typescript
        return {
            success: response.success,
            packageVersion: PACKAGE_VERSION,
            scene: "c2c",
```

私聊发送直接沿用该位。这里仅证明状态传递，实际送达和接口允许的空体语义仍待核。

#### F42-04 · nanobananaDraw 的 client

`extensions/nanobanana_draw.ts:44-48`

```typescript
    const client = OkHttp.newBuilder()
        .connectTimeout(HTTP_TIMEOUT_MS)
        .readTimeout(HTTP_TIMEOUT_MS)
        .writeTimeout(HTTP_TIMEOUT_MS)
        .build();
```

三项超时均有设置，builder 未显式关闭连接恢复。该实例用于同文件第 395–400 行的 POST。

#### F42-04 · OkHttp3 桥的 retryOnConnectionFailure

`apps/android/src/main/assets/js/OkHttp3.js:22-24`

```javascript
            followRedirects: true,
            retryOnConnectionFailure: true,
            interceptors: []
```

此处是宿主桥的默认配置，第 107–109 行继续向宿主传值。只证明选项启用，不能推断请求实际再次提交。

#### F42-05 · _compute_plan_signature 的 copy 输入

`tools/example_packages/sync_example_packages.py:277-279`

```python
def _compute_plan_signature(repo_root: Path, plan: SyncPlanItem) -> str:
    if plan.mode == "copy":
        return _compute_paths_signature(repo_root, [plan.source])
```

复制签名只取来源。保持输入不动、单独改变目标内容，才能区分输入命中与输出完整。

#### F42-05 · main 的 SKIP-COPY 分支

`tools/example_packages/sync_example_packages.py:1014-1017`

```python
        if plan.mode == "copy":
            if not args.dry_run and dest.is_file() and output_state.get(plan.destination_name) == plan_signature:
                print(f"SKIP-COPY: {plan.source} -> {dest}")
                continue
```

目标存在且旧签名相同即跳过，第 1026–1028 行打包也有对应条件。应分别核验编译输出、复制件和容器。

#### F42-06 · onInputMenuToggle 的入参

`extensions/deepsearching/src/plugin/deep-search-plugin.ts:250-252`

```typescript
export function onInputMenuToggle(input: ToolPkg.InputMenuToggleHookEvent | unknown): ToolPkg.InputMenuToggleDefinitionResult[] {
  const payload = normalizePayload(input);
  const action = String((payload.action as string | undefined) ?? "").toLowerCase();
```

与 unknown 联合后不再保留事件字段约束，第 45–50 行通过断言解释形状。保留兼容输入的同时应显式校验旧形状。

#### F42-06 · delete_duplicate_external_js_package_files 的删除分支

`extensions/kiyori_editor.ts:2431-2435`

```typescript
      await Tools.Files.deleteFile(candidatePath, false, "android");
      removedPaths.push(candidatePath);
    } catch {
      // Ignore files that cannot be parsed as sandbox packages.
    }
```

读取和解析从第 2424 行起处于同一 try，删除失败也进入这里。非包跳过与删除错误应分别验收。

#### F42-07 · webapp_smoke 的 webappSmokeRuntime

`extensions/code_runner.ts:2948-2951`

```typescript
    const script = "(" + webappSmokeRuntime.toString() + ")(" + JSON.stringify({ ...params, frames, logPath }) + ");";
    let result: { ok: boolean; framesRun: number; stderrPreview?: string } | undefined;
    const execution = await runNodeAtRoot(script, "", root, stdout => {
      const parsed = JSON.parse(stdout);
```

运行器以函数文本传给 Node，外提辅助逻辑时需保持此函数可独立执行。

#### F42-07 · wrap 的 complete

`extensions/code_runner.ts:2974-2979`

```typescript
          data: result,
        });
      } catch (error: any) {
        console.error("code_runner tool failed", error);
        complete({
          success: false,
```

成功回调仍处于业务 try，若回调抛出可进入失败回调。`extensions/daily_life.ts:1570-1583` 的 daily_wrap 也有该形状。

#### F42-07 · emitSerializedResult 的 completed 门闩

`apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsExecutionScriptBuilder.kt:525-530`

```kotlin
                    var state = getCallState(callId);
                    if (!state || state.completed) {
                        return;
                    }
                    state.completed = true;
                    NativeInterface.setCallResult(callId, resultText);
```

宿主在写结果之前置 completed，同一调用再次进入会被拦住。包装层尝试次数和宿主实际完成次数应分开核对。
