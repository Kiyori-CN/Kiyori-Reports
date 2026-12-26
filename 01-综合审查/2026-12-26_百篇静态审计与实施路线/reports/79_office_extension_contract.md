---
id: "79"
wave: 13
title: "办公扩展工具协议与文件往返"
category: "扩展生态和工作台协作"
scope: ["extensions/office_suite/", "ci/test/test_office_suite_contract.py", "tools/example_packages/office_suite.test.mjs", "tools/example_packages/packages_whitelist.txt", "tools/example_packages/sync_example_packages.py", "docs/doc-src/contracts/extensions_workspace.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20260911-office", "20261226-wave0-deadcode-arch-docs", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 7
  p2: 3
verification_pending_items: 11
---

# 79 办公扩展工具协议与文件往返

## 1. 审计目标、范围、前置基线与扫描方法

首要问题是如何确认写入对象、已交付集合和可恢复全文。调用成功后，读回还要能区分被截掉的行、组合中的文字及用户请求的页。以下十项仅记录可从双 HEAD 静态推出的分支。未打开用户文档，未执行脚本、构建、测试、安装、网络或设备操作。

- 已读两库 `AGENTS.md`、产品 `CONTEXT.md` 和 `docs/doc-src/contracts/extensions_workspace.md:62-100`。ToolPkg 负责编排、搬运和回执，格式由 Python 持有。`docs/doc-src/contracts/toolbox_workbench.md:26` 保留文档内部入口。原生文档引擎、批注、窗口租约交 32、90，F32-03/G244/W053 处理切换，F10-03/G073、F11-04/G084 归 W081。工作图 `work/20261226-blueprint-d-ui-gaps/blueprint.md:89,102` 只涉及原生控件。`work/20261226-blueprint-e-perf-apk/blueprint.md:5` 保护离线输入。
- 报告库 `08-测试与验收/2026-09-11_办公套件测评与回归/02-整体验证/pasted-text.txt` 与同批 `03-复测/pasted-text.txt:17-27,312-324` 分开读，服从 `_catalog/20260911-office.json` 对首轮身份的保留说明。D1–D10 的复测、D11 的建议不复计。N1 文本框边界已有 `extensions/office_suite/resources/runtime/kiyori_office/readers/docx_reader.py:69-87,232-240` 和 `extensions/office_suite/resources/runtime/kiyori_office/office.py:96-99` 的收集与告警反证，不能推导所有转换布局已保真。D2 表格回退仍限定在全空策略，见 `extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:112-186`。N2 不据此要求公开底层输出。历史 `docs/TODO/office_document_suite/index.md:160-165` 不能替本 HEAD 验收。
- `work/20261226-wave0-arch-deadcode-docs/plan.md:796` 已列 Node 测试入口。24 第 579–608 行登记文件操作，42 第 112 行核对分发，F42-01/G327/W005、F42-05/G331 管同步和缓存，72 第 43 行核清单。本文不再给同步、安装、缓存、市场或运行代际定级。[46](46_synthesis_dedup_and_conflict_resolution.md) 的 G 表、[48](48_synthesis_redlines_and_compatibility_audit.md) 的 R48-01 至 10 及 [50](50_synthesis_execution_work_orders.md) 的唯一写权表为施工前提。
- 产品根用 `git ls-files extensions/office_suite` 取分母。PowerShell 只读解析工具、参数及 schema 的 JSON，逐项比较非空 command、TS/JS 的 command 常量与 Python 的 schema 字面量。用 `rg` 定位 register、inputPaths、resolve_output_path、atomic_output、artifact、truncated、in_place、navigation、cached_value 及相邻调用、测试和旧报告。命令全集核名称，业务语义抽取下述真实路径。未证明动态注册结果、每个嵌套参数、第三方引擎输出及宿主文件后端行为。

## 2. 现状量化画像与热点分布

跟踪文件共 93 件。`src` 和 `dist` 各 10，`resources` 64，随包指引 5，另有 manifest、tsconfig、生成器、工具规范各 1。运行时 64 件含 43 个非测试 Python 文件、1 份 schema 和 20 个测试目录文件，其中 19 个文件命中 203 条 `def test_` 声明。目录外 `ci/test/test_office_suite_contract.py` 有 13 条同类声明，`tools/example_packages/office_suite.test.mjs` 有 44 条行首 `test(`。参数化展开、通过率和设备覆盖均未知。

| 包 | 工具条目 | 参数声明次数 | 声明 in_place | 热点及抽查 |
| --- | ---: | ---: | ---: | --- |
| office | 12 | 60 | 1 | 两个空命令为流程建议和随包指引。read、diff、convert、validate、render 共用结果链 |
| docx | 10 | 96 | 5 | 8 个 ops 文件。段落与对象索引、布局、合并后关系和书签 |
| xlsx | 8 | 82 | 6 | 5 个 ops 文件。A1 范围、公式与缓存、打印区、重算和严格校验 |
| pptx | 9 | 106 | 5 | 8 个 ops 文件。稳定 ID、图层、组内文本和尺寸 |
| pdf | 14 | 108 | 7 | 2 个 ops 文件。提取、页范围、旋转、拆分和转图 |
| 合计 | 53 | 452 | 24 | 44 项有非空 inputPaths，35 项声明 output_path，4 项标记 multi，3 项声明 max_chars，各列可交叉 |

读取层 6 个文件含初始化、四格式与表格文本。51 个非空 command 与 `extensions/office_suite/resources/runtime/kiyori_office/schemas/commands.json` 的 51 个顶层键、`extensions/office_suite/src/shared/specs.ts` 和 `extensions/office_suite/dist/shared/specs.js` 各 51 个非空 command、运行时 51 个 schema 字面量按名称比较均无差集。`@register(` 行首仅 50 处，另一项见 `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/__init__.py:18-22`。这项静态比对不能替代 `ci/test/test_office_suite_contract.py:38-64,130-182` 对真实注册、参数名和必选性的检查。

### 从声明到文件

1. `extensions/office_suite/spec/tools.json:6-28,3940-3980` 和 `extensions/office_suite/scripts/generate_tool_sources.py:55-67,143-175,194-212` 生成共享表与五个子包 TS。`extensions/office_suite/tsconfig.json:5-6,32-35` 定向编译至 dist。例 `extensions/office_suite/src/packages/pdf.ts:1125-1139,1147` 从 OFFICE_TOOLS 取 spec 调 safeRunOfficeTool，`extensions/office_suite/src/shared/specs.ts:1006-1009,1077-1081,1272` 列出参数和路径。打包镜像中 `extensions/office_suite/dist/packages/pdf.js:1134-1137,1145`、`extensions/office_suite/dist/shared/specs.js:988,1059` 与 `extensions/office_suite/dist/shared/runtime.js:389,757-765` 有对应导出、命令和发布逻辑。只核对应片段，未执行生成或宣称字节相等。
2. `extensions/office_suite/manifest.json:3-7,16-23,28-90` 默认未启用，入口为 dist，分发声明含 resources 和 skills。`tools/example_packages/packages_whitelist.txt:51`、`tools/example_packages/sync_example_packages.py:474,543-548,1032` 负责打成 ToolPkg。`apps/android/src/main/assets/packages/office_suite.toolpkg` 本机未见，不是另一份手改源。`apps/android/build.gradle.kts:453,1234,1408` 与 `.gitignore:66` 指向独立原生输入 `apps/android/libs/office-runtime-arm64`，本机默认位置缺失不列缺陷，不推定其他覆盖配置、已装插件或 APK 内容。
3. `extensions/office_suite/src/shared/runtime.ts:58-81,300-345,613-688,743-807` 过滤宿主注入字段，解析受管发行目录和目录资源，持任务租约，按槽暂存数组、同名输入及 blocks/elements 图片。环境确认只打开审核页并回 executed=false、completed=false，超时保留占用。`extensions/office_suite/src/shared/runtime.ts:820-900` 把参数写入任务文件，通过本地 hiddenExec 调用固定解释器的 `-m kiyori_office pdf_extract --args-file`，接本次 argsPath。路径值由运行时引用，本文未执行。
4. `extensions/office_suite/resources/runtime/kiyori_office/__main__.py:3-5` → `extensions/office_suite/resources/runtime/kiyori_office/protocol.py:126-144,202-227,279-329,336-340,364-375` → `extensions/office_suite/resources/runtime/kiyori_office/argspec.py:88-108,148-206`。普通命令在租约内校验后分派，成功结果再封装并限额。控制类和直接返回完整信封的分支另计。`extensions/office_suite/src/shared/protocol.ts:71-96,115-124` 解析首尾标记、根类型与固定错误，`extensions/office_suite/src/shared/runtime.ts:895-950` 检查退出码、交付文件和图片链接。格式处理、文件发布、图像注册、人工检视是四个可分离状态。

## 3. 制度性与根因诊断

**原件保护需要同时识别输入和输出。** `extensions/office_suite/src/shared/runtime.ts:190-227,378-408,631-638` 拒绝 Android 原地请求、处理别名并用独立槽搬运，Linux 已有文件直接交给 Python。`extensions/office_suite/resources/runtime/kiyori_office/paths.py:86-128,213-231,246-253` 检查根目录、临时保存、同步再替换，记录字节数和摘要。这些保护解决越界和单件未写完，仍须独立回答最终目标是否就是输入。`extensions/office_suite/resources/runtime/kiyori_office/convert.py:76-104` 另有明确引擎和后缀检查，跨格式转换不能借原地标志绕开它。显式 Linux 目标由 Python 直接落盘，TS 失败回执不能证明磁盘未变化。

**文件集合缺少共同的提交边界。** `extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:235-269` 每页独立写入后才汇总。`extensions/office_suite/src/shared/runtime.ts:457-484,500-521,534-556` 对默认交付或 Android 回搬逐件复制、核大小再移动。已交付列表只在循环正常结束时返回。即使源清单完整，单件大小一致也不能证明整批交付或等长字节一致。`extensions/office_suite/src/shared/runtime.ts:915-936` 的图像注册失败反而保留真实交付列表和已注册页，适合作为局部结果处理的对照。

**各格式的读写单位和范围必须分别核对。**

| 格式 | 真实调用和已有保护 | 往返判据 |
| --- | --- | --- |
| DOCX | `extensions/office_suite/spec/tools.json:1035-1078,1160-1178,1702-1781` → `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:44-75,100-132,190-218,341-392`。段落索引及段内同类对象从 0 起，重复文本默认拒绝，整段保护域和对象。合并重建图片和图表关系，拒绝未知嵌入 | `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/layout.py:45,74-80,113-116` 用 pt 和 cm，`extensions/office_suite/resources/runtime/kiyori_office/readers/docx_reader.py:136-172,174-184` 段落和表格独立编号，节宽高以 twips 读回。1 pt 为 20 twips，表格 preview 仅前五行。关系成功不说明书签唯一 |
| XLSX | `extensions/office_suite/spec/tools.json:1931-1982` → `extensions/office_suite/resources/runtime/kiyori_office/ops_xlsx/__init__.py:34-44` → `extensions/office_suite/resources/runtime/kiyori_office/readers/xlsx_reader.py:110-151`。公式与 data_only 双读。`extensions/office_suite/resources/runtime/kiyori_office/ops_xlsx/write.py:158-205,314-344` 校验写入、设置打印区和适配页，保存不计算 | `extensions/office_suite/resources/runtime/kiyori_office/ops_xlsx/recalc.py:130-152,170-198` 只接受 xlsx，独立目录，先审计再发布。缺缓存保留 null，0 和 false 有效。A1 范围与通用 `extensions/office_suite/spec/tools.json:182-184` 的页码示例不可通用，通用读取对 XLSX 实际转交单元格范围 |
| PPTX | `extensions/office_suite/spec/tools.json:3243-3273,3315-3346` → `extensions/office_suite/resources/runtime/kiyori_office/ops_pptx/edit.py:33-83,92-108,150-178,202-232,293-307`。页和形状索引从 0 起，shape_id 可入组，名称只搜顶层，删除检查动画和连接 | `extensions/office_suite/resources/runtime/kiyori_office/ops_pptx/layout.py:38,145-150,179` 创建用 cm、字号 pt，位置编辑用 EMU。`extensions/office_suite/resources/runtime/kiyori_office/readers/pptx_reader.py:48-65` 按 360000 EMU/cm 换算。`extensions/office_suite/resources/runtime/kiyori_office/ops_pptx/quality.py:37-57` 可递归估算组内边界，旋转仍需看图。导航页 1 对应 slide_index 0 |
| PDF | `extensions/office_suite/spec/tools.json:3970-3979,4207-4222,4977-5002` → `extensions/office_suite/resources/runtime/kiyori_office/schemas/commands.json:1618-1627,1725-1730,2031-2042`。angle 用整数度且须是 90 的倍数，dpi 为 60–400，转图默认 150。输入页码从 1 起 | `extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py:152-211` 负责范围，`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:236-241,307-318,333-354` 拆分和删除会拒绝空集，旋转却归入全页。`extensions/office_suite/resources/runtime/kiyori_office/render.py:58-63,110-128` 预览有页号和剩余页，对照普通转图检查 |

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F79-01 | P1 | `extensions/office_suite/spec/tools.json:1111-1126`、`extensions/office_suite/src/shared/runtime.ts:829-846`、`extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:27-41,179-185`、`extensions/office_suite/resources/runtime/kiyori_office/paths.py:141-154,220-226` | Linux docx_edit 指定与输入相同的 output_path 和 overwrite=true，即使 in_place=false 也能走替换分支，角色仍报 output。若上游允许该组合，原件会被新内容替换 | 目标冲突许可与源身份校验分离，原子替换无法纠正目标选错 | 高 | R48-02/03/06，原件和显式授权 |
| F79-02 | P1 | `extensions/office_suite/src/shared/runtime.ts:483-521,903-911`、`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:251-268` | 多件回搬第 2 件失败，首件已发布，返回只见 Linux 清单。显式 Linux 拆分中途失败也可能留下前几页而无完整清单。整批重做会碰撞已有输出 | 逐件提交，正常返回才汇总，异常没有带回进度 | 高 | R48-03/07，不补发或删已发布件 |
| F79-03 | P1 | `extensions/office_suite/resources/runtime/kiyori_office/budget.py:33-45`、`extensions/office_suite/resources/runtime/kiyori_office/office.py:166-185,277-292`、`extensions/office_suite/resources/runtime/kiyori_office/protocol.py:230-249,317-329` | 长正文先保存全文文本、返回前缀，再因同一限额加元数据超限，顶层路径被换成只含前缀的 JSON。沿唯一显式路径无法取回后缀 | 先截内容再截结构，第二层只序列化 data，丢了第一层指针 | 中 | R48-03/07，不清理旧全文 |
| F79-04 | P1 | `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:349-373,388-401`、`extensions/office_suite/resources/runtime/kiyori_office/validate.py:292-310` | 两份各自合法的 DOCX 正文使用相同书签 ID 或名称，合并可以成功写出，随后严格检查却报重复，内部跳转可能歧义 | 只重编绘图 ID 和关系，正文书签随深复制进入同一命名空间 | 中 | R48-05/06，保留引用语义 |
| F79-05 | P1 | `extensions/office_suite/resources/runtime/kiyori_office/readers/xlsx_reader.py:93-105,136-161`、`extensions/office_suite/resources/runtime/kiyori_office/office.py:115-121,179-185,201-223,260-288,295-306` | 两表同尺寸且仅第 501 行内容不同，默认比较可报 identical=true。短文本读取也可报未截断。CSV 同类入口会丢截行标记 | reader 已限行，转文本未携带覆盖范围，统一差异计算只比较前缀 | 中 | R48-03，禁止假相同 |
| F79-06 | P2 | `extensions/office_suite/resources/runtime/kiyori_office/validate.py:49-76,343-364`、`extensions/office_suite/resources/runtime/kiyori_office/ops_xlsx/recalc.py:83-101` | 已计算的字符串缓存如 `#项目` 被严格校验当作公式错误，可能提示重复重算，重算审计却依据错误类型放行 | XML 校验按值前缀判断，未区分 t=str 与 t=e | 低 | R48-03，不放松真实公式错误 |
| F79-07 | P2 | `extensions/office_suite/resources/runtime/kiyori_office/ops_pptx/edit.py:35-44,108-123,202-222`、`extensions/office_suite/resources/runtime/kiyori_office/readers/pptx_reader.py:113-125`、`extensions/office_suite/resources/runtime/kiyori_office/office.py:122-137,295-304` | 两个可编辑文字框成组后，按子 shape_id 改正文，通用读回和文本比较仍可能只看到页标题，错过修改 | 写端可递归定位，普通读取只遍历顶层 | 中 | R48-02/05，不改层级和 ID |
| F79-08 | P2 | `extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py:128-148,152-167`、`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:90-108,681-709`、`extensions/office_suite/src/shared/runtime.ts:915-935` | 第 2–3 页文字块为 2、3，导航却为 1、2。转图产物没带 page，JS 注册图像时该字段可为空 | 读库下标被直接投影，图像缺原页关联 | 中 | R48-05，保护历史 pages |
| F79-09 | P1 | `extensions/office_suite/resources/runtime/kiyori_office/schemas/commands.json:1714-1730`、`extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py:170-179,198-211`、`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:333-354` | 明传全空白或仅分隔符的范围，旋转请求会扩为全页。明确原地写时可改动所有页面 | 空选择与未提供参数按相同真值处理 | 中 | R48-03/06，不扩写范围 |
| F79-10 | P1 | `extensions/office_suite/spec/tools.json:4995-5002`、`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:678-690,706-718`、`extensions/office_suite/src/shared/runtime.ts:917-936` | 指定第 2–4 页且 max_pages=1，仍会尝试渲染三页。后续限附八图无法限制先前写入与回搬量 | 页数上限仅在未指定范围时参与选择 | 低 | R48-03/07，不靠事后丢图实现限额 |

### 可反驳的条件与范围

- F79-01 的实证链限定在 Linux 同路径，`extensions/office_suite/resources/runtime/kiyori_office/ops_xlsx/write.py:45-69`、`extensions/office_suite/resources/runtime/kiyori_office/ops_pptx/slides.py:43-54`、`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:190-202` 共享目标判定，应同测。正常另存冲突已有 E_PATH_EXISTS。Android 的别名和最终 move 能否替换仍取决于宿主，不宣称已覆盖。F79-02 的正常单件回搬已有临时副本核验，`tools/example_packages/office_suite.test.mjs:214-226,422-435` 覆盖失败和清理。这里关注第二件以后及提交未知。若 move 返回前失联，只有前一件可确认为已发布。
- F79-03 可取 1,200 个普通汉字和 max_chars=1000。第一层写全 1,200 字，data.text 已占 1,000 字，再加键名必越限，外层以 500 字的序列化前缀及 JSON 路径代替。磁盘原 txt 可能仍在。`extensions/office_suite/resources/runtime/kiyori_office/tests/test_daily_office_workflow.py:115-126` 仅验证 JSON 非空和摘要大小，`extensions/office_suite/resources/runtime/kiyori_office/tests/test_paths_and_budget.py:74-82` 验证单层文本，二者均未验证第二层后仍能找到最后一字。这里的度量是 Python 字符与 data 序列化长度，阈值夹在 1,000 与 200,000，不能当作完整信封字节数、模型 token 或 66 的搜索裁剪。
- F79-04 可取无编号、无自定义样式的两段，书签各自成对、ID 同为 1。`extensions/office_suite/resources/runtime/kiyori_office/tests/test_docx.py:155-164` 验正文顺序，`extensions/office_suite/resources/runtime/kiyori_office/tests/test_structured_editing.py:92-105,233-245` 核单文档书签。`extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:392-394` 在写出后调用 outline，不会自动执行 strict。拒绝冲突比猜测重命名及改域引用更符合现有格式边界。
- F79-05 要求相同工作表名和 A1:A501 范围，否则表头本身就会出现差异。`extensions/office_suite/resources/runtime/kiyori_office/readers/tabular.py:22-51` 的行数与截断也在文本化时丢失。`extensions/office_suite/resources/runtime/kiyori_office/readers/xlsx_reader.py:136-139` 已有单次 100,000 格护栏，不应取消。F79-06 限定无同项基线抵消的严格校验，`extensions/office_suite/resources/runtime/kiyori_office/tests/test_review_regressions.py:58-83` 的缺缓存提示和打印区断言要保留。
- F79-07 对照 `extensions/office_suite/resources/runtime/kiyori_office/ops_pptx/slides.py:450-465` 的模板递归和 `extensions/office_suite/resources/runtime/kiyori_office/ops_pptx/edit.py:13-29` 的显式版面报告，不能外推到所有读端，也不要求文本比较覆盖动画。F79-08 受 `extensions/office_suite/resources/runtime/kiyori_office/tests/test_pdf.py:125-135` 的旧 pages=[1,2] 约束，须保留 text/layout 的历史下标和 tables 的 1 基结果。F79-09 不涉及省略范围的合法全页行为。F79-10 不将独立 JPEG 导出与每次最多附八图混同，显式限额是独立判据。

## 5. 分阶段打磨与重构方案

按完整路径先查 50 第 5、6 章，再检索已归档 51–78 第 5 章，以下源、镜像和拟增测试未命中既有写权。施工前在新 HEAD 复查。W005 只接收打包断言并持有同步器。[66](66_hosted_search_provenance.md) 的 66-C 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/ToolResponseBudget.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationMarkupManager.kt`，[70](70_conversation_compaction.md) 的 70-D 独占 `apps/android/src/main/java/com/kiyori/runtime/api/chat/enhance/ConversationInputProjection.kt`，本篇只在 TS 出口留回执断言。每单只有下列文件可写，后文对别单的调用均按接口交接。

### Phase 1　先锁定可判定的结果

- **79-A，办公契约测试维护者，F79-01 至 10 → V79-01 至 11。** 独占拟增 `extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py`、`tools/example_packages/office_roundtrip.test.mjs`。先在临时工作根和内存文件替身记录输入摘要、逐件调用顺序、返回及回读结果。用例匹配第 8 章选择器。旧测试和历史夹具只读。先取得反例，再要求正例同时通过。回滚只撤本单新增用例，缺失对照时停交付。
- **79-B，运行时结果协议维护者，F79-03 → V79-03、11。** 独占 `extensions/office_suite/resources/runtime/kiyori_office/protocol.py`。在 _bound_result 先保留已有 full_output_path。若外层确需完整结构，仍按原格式输出 JSON，在副本中纳入首层原始文本路径和原始总长，必要时由已知字段 text 或 diff 对应的受控暂存全文流式构成完整 JSON。不得将前缀标作全文，不按调用者任意路径回读。无首层全文的纯结构结果沿用现有规则。保存失败要返回已登记错误并保留先前文件。回滚撤该封装，旧文件仍可读。

### Phase 2　控制发布对象和批次

- **79-C，Linux 输出路径维护者，F79-01 → V79-01、11。** 独占 `extensions/office_suite/resources/runtime/kiyori_office/paths.py`。resolve_output_path 在显式与默认分支合流处，比较已解析目标与本次 path、paths、from_path、template_path、image_path、source_path 等实际文件输入。已有文件复核同文件身份，比较失败停止。只有支持原地的单主文档、in_place=true 且目标就是主件才允许替换源，冲突参数拒绝，其他源不得成为目标。overwrite 只放行另存目标。对多件目标在首件落盘前把相同判据交 79-E。回滚撤判据，期间冻结源目标重合的批次，不自动逆写。
- **79-D，ToolPkg 搬运维护者，F79-01/02/08 → V79-01、02、08、11。** 独占 `extensions/office_suite/src/shared/runtime.ts`，唯一配套生成物 `extensions/office_suite/dist/shared/runtime.js` 只按既有 tsc 链同步。stageInput 的 source、aliases 及输入环境保留到交付，目标预检逐件比对，原地与另列目标矛盾须在启动前拒绝。deliverArtifacts 用调用内的进度对象收集 confirmed、当前待确认项和未开始项，move 成功才记 confirmed。失败仍交原 Linux artifacts，在既有 data 内附确认集合、失败阶段与未知项，保持 success=false。不得在消歧时再 move。图像只取产物声明的原页。回滚同步撤源和镜像，保留交付记录。
- **79-E，PDF 操作维护者，F79-02/08/09/10 → V79-02、08、09、10、11。** 独占 `extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py` 和 `extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py`。先区分省略与显式空集，明传空片段、越界、逆序报 E_INPUT_SCHEMA。按 1 基去重保序再比 max_pages，显式范围超出适用限额先报 E_BUDGET_EXCEEDED，不截为成功。转图逐件附 page，导航页由内部下标加一，历史 pages 不改。拆分和转图先验证目标集合，再逐件记录完成事实，中途失败经 OfficeError.data 保留已确认项及未确认项，不改变原错误码。回滚撤两个文件的联合改动，保留已出文件及工作目录。
- **79-F，DOCX 合并维护者，F79-04 → V79-04、11。** 独占 `extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py`。合并前按正文书签 ID、名称和端点核各输入，合并过程中累积已占集合，跨输入冲突或无法配对时在 atomic_save 之前拒绝，复用现有 E_FORMAT_UNSUPPORTED。沿用原样式和关系策略，端点允许跨段落，不能以简单栈排除交错合法区间。回滚撤合并前置校验，保留输入和既有输出。

### Phase 3　让读回结果可复核

- **79-G，通用读取维护者，F79-05 → V79-05、11。** 独占 `extensions/office_suite/resources/runtime/kiyori_office/office.py`。在文本化前取得各工作表或 CSV 的行覆盖标记，返回时 `truncated = row_cut or text_cut`，告警标清已读范围。行截断不得声称全文已保存。_read_any_text 给 diff 交文本与完整性，任一侧未读全时使用 E_BUDGET_EXCEEDED 并标示范围，保留短文档原有结果。回滚撤联动，禁止依赖部分比较作发布依据。
- **79-H，OOXML 校验维护者，F79-06 → V79-06、11。** 独占 `extensions/office_suite/resources/runtime/kiyori_office/validate.py`。_check_xlsx 先判已有 f 的 v 是否缺失，再按单元格类型识别错误。合法 t=str 的井号文本不计错误，损坏或无法解释的类型保留诊断。原 issue code、严格开关、基线扣除和空缓存策略不变。回滚只撤类型判定。
- **79-I，幻灯片读取维护者，F79-07 → V79-07、11。** 独占 `extensions/office_suite/resources/runtime/kiyori_office/readers/pptx_reader.py`。pptx_read_text 按图层顺序遍历容器，组只递归一次，叶节点沿用文本框、表格规则，保留顶层索引和页面分隔。与原有名称查找、shape_id、组坐标、动效完全分离。回滚撤叶节点遍历，不改任何演示文件。

依赖顺序为 A 先行，B 与 C 后由 E 接收，D 用 E 回执完成集成，F 只消费 C，G/H/I 复核 B 的输出。V79-11 联合通过前不发布。失败按相反依赖顺序撤候选代码及本次配套生成物，已提交文件先核身份和历史，禁止以批量删除或重跑恢复现场。

## 6. 兼容性、风险与红线核对表

| 条款 | 必保事实 | 停止与回滚条件 |
| --- | --- | --- |
| R48-01/05 | 自有版本 0.1.0/1，com.kiyori 与 com.ai.assistance.operit 命名空间、历史路由、AIDL/JNI、ToolPkg/MCP、office_console、工具名、错误码及现有信封兼容。包清单和 API 版本独立 | 不改宿主、兼容源码、类型声明或历史注册。新增内部状态限于既有 data 容器，旧读端无法消费即撤联动 |
| R48-02/03 | Python 唯一解释格式，宿主文件所有者决定最终 move，TS 只记录所得回执。保留隐式任务 ID、同任务复用、租约、超时和人工安装确认 | 不重复执行、不静默换引擎、改模型、转 OCR、强制覆盖或推断安装成功。未确认只核对，日志不带原文、参数文件或敏感数据 |
| R48-04/06 | reader 不反依赖 app，Nightmare 原执行器与命名空间不变，webtoapp:shell 独立，WebToApp 上游及来源锁只读，terminal 仅父仓引用 | 不碰数据库、ObjectBox 版本与 UID 备份、旧目录、个人工作区和恢复日记。无迁移，旧件不明就停写，不用清库恢复 |
| R48-07/08 | Office、Ubuntu、FFmpeg、ONNX、Mihomo、字体与许可离线保留。冻结本地依赖、双语 README、历史验收和法律材料 | 不删不移动本机输入，不自动联网安装。旧资料数字不刷新，失配仅撤本次候选 |
| R48-09/10 | 脚本、缓存、构建、设备和真实渲染独立授权。唯一生成链同批核源与对应 dist | 不手编生成物，不更改 CI 信任范围，未验收则停发布。跨单撤回由原写者完成 |

## 7. 防退化制度与自动化守卫设计

1. 79-A 的 JS 替身固定任务 ID、输入环境和目的根，以路径和摘要建立只读初态，逐件记 copy、info、move 顺序。注入复制失败、大小不符、第二次移动返回失败及回执丢失。每项最多提交一次，任何失败均不得显示整批成功。遇未知状态严禁清理已发布文件，核对源、已确认结果和未知集合。静态比稿不证明真实 Android move 原子性。
2. Python 合成夹具从 protocol.run 进，先保存源、旧目标摘要，校验返回后重新打开 ZIP/XML、工作簿或 PDF。摘出页号、书签对、内部链接、公式类型、行边界、形状文字顺序。严格检查和业务语义各作一次断言，禁止只断言 ok、文件存在或包可解压。对长文逐字符比较头尾和总长，对部分行只核已读集合和明确提示。
3. 既有 `ci/test/test_office_suite_contract.py:119-196` 和 `tools/example_packages/office_suite.test.mjs:238-278,286-311,571-616,709-715` 保留原断言。修复前要能以新用例区分异常与正常路径，修复后重跑原入口与新用例。新用例不引用用户路径，不进入正式包写目录。任何历史字段改义、反例未触发或生成镜像不一致都不放行。

## 8. 后续实测与 `verification_pending` 清单

以下均未运行。共同前提为另获执行许可，在隔离产品副本根已有仓库虚拟环境、pytest、相应离线库，按 `docs/TODO/office_document_suite/index.md:252` 令 PYTHONPATH 指向 `extensions/office_suite/resources/runtime`。Node 使用本地既有依赖与同源候选 dist，在文件和终端替身内运行。79-A 两个文件及全部选择器均为拟建，尚不存在。V79-11 使用既有入口。缺前提保持待验，不能按跳过计通过。

| 编号 | 状态 | 对应工单、前提与建议命令 | 样本与通过、失败标准 |
| --- | --- | --- | --- |
| V79-01 | verification_pending | F79-01，79-A/C/D，文件替身及临时工作根。`node --test --test-name-pattern=source_identity tools/example_packages/office_roundtrip.test.mjs`、`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k source_identity` | Linux 同路径、Android 别名、两输入与独立旧目标。无原地声明拒绝改源，明确合法 Linux 原地一次，独立目标按 overwrite。任一误改或未授权 move 失败 |
| V79-02 | verification_pending | F79-02，79-A/D/E，三页合成 PDF。`node --test --test-name-pattern=partial_delivery tools/example_packages/office_roundtrip.test.mjs`、`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k partial_delivery` | 正常三页一一对应。第二页复制失败、移动未知和 Python 写入失败分开注入，保留第一页、明确第二页状态、第三页未发。漏报、重跑或丢源失败 |
| V79-03 | verification_pending | F79-03，79-A/B，临时文本。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k double_budget` | 1000 限额，短文本、1200 字末尾标记、长 diff 与结构结果。短文原样，超限从最终回执可恢复完整对应内容。路径只到前缀、缺末字、保存失败仍称成功均失败 |
| V79-04 | verification_pending | F79-04，79-A/F，python-docx。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k merge_bookmark` | ID 同名异、名同 ID 异、全唯一和交错合法端点。冲突时拒绝且旧目标不变，合法合并可重开、锚点唯一、严格检查通过。错跳或误拒失败 |
| V79-05 | verification_pending | F79-05，79-A/G，openpyxl 与 CSV。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k row_coverage` | 同名表 499、500、501 行，差异只在最后一行。完整范围给正确比较，部分范围明确截行且不得判相同。漏行未标或取消格数护栏失败 |
| V79-06 | verification_pending | F79-06，79-A/H，受控 XML 工作簿。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k formula_result_type` | 公式返回井号字符串、数值 0、错误型缓存和缺失缓存。前二者通过，后二者 strict 拒绝，缺值读回 null。任一误判或擅自重算失败 |
| V79-07 | verification_pending | F79-07，79-A/I，python-pptx。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k grouped_text` | 两层组内文字框和表格，组外同文。按子 ID 改字再读，图层顺序匹配、比较命中、原组和 EMU 保持。缺字、多次计入或改动动效失败 |
| V79-08 | verification_pending | F79-08，79-A/D/E，三页标号 PDF 和图片池替身。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k page_identity`、`node --test --test-name-pattern=page_identity tools/example_packages/office_roundtrip.test.mjs` | text/layout 选 2–3 保留 pages=[1,2]，导航及对应图片标 2、3，tables 保留 1 基。注册失败仍交文件并报未完成审阅。错页、缺页号或伪成功失败 |
| V79-09 | verification_pending | F79-09，79-A/E，pypdf。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k empty_selection` | 省略范围按原规则，选第 2 页仅旋转该页 90 度。空白、分隔符、逆序、越界须在写前失败。意外扩大、误改输入或旧目标失败 |
| V79-10 | verification_pending | F79-10，79-A/E，渲染器计数替身。`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests/test_office_roundtrip.py -k image_limit` | 第 2–4 页上限 1 应拒绝且零次渲染。上限 3 应按序三次。省略范围按原默认规则，已导出图与最多八张附图独立统计。多写或静默少写失败 |
| V79-11 | verification_pending | 全部工单联合，原有依赖及可用的合成文件设备环境。`.\.venv\Scripts\python.exe -B -m unittest discover -s ci\test -p test_office_suite_contract.py`、`node --test tools/example_packages/office_suite.test.mjs`、`.\.venv\Scripts\python.exe -B -m pytest -q extensions/office_suite/resources/runtime/kiyori_office/tests` | 既有断言全保留后，另在授权离线设备从文档内部打开已装同源包，四格式各做另存、读回、校验、预览。核源摘要、打印区、图表、页序与字体。设备未验保留待验，任一误覆盖、失真未报或结构与图像不符即失败 |

### 可核验源码摘录

#### F79-01 · _prepare 收取两个独立开关

`extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:30-33`

```python
    source = resolve_path(args.get("path"), args=args, field="path", must_exist=True)
    in_place = bool(args.get("in_place"))
    output = resolve_output_path(
        args.get("output_path") or (str(source) if in_place else None),
```

明确给出的目标优先。调用端即便没有声明原地写，也必须在已解析输入与目标的交点检查身份。

#### F79-01 · resolve_output_path 的冲突条件

`extensions/office_suite/resources/runtime/kiyori_office/paths.py:145-148`

```python
    if in_place:
        return target
    if target.exists() and not overwrite:
        raise OfficeError(
```

非原地只在未授权覆盖时进入冲突分支。另存覆盖许可须与主件原地许可分开核对。

#### F79-02 · deliverArtifacts 的返回时点

`extensions/office_suite/src/shared/runtime.ts:517-521`

```typescript
      throw error;
    }
    delivered.push({ ...item, path: destination, env: outputEnv });
  }
  return delivered;
```

异常重新抛出，已移动项只在局部列表中。第二件失败时要保留第一件的交付事实。

#### F79-02 · runPreparedOfficeTool 的失败回执

`extensions/office_suite/src/shared/runtime.ts:907-910`

```typescript
    } catch (error) {
      // 交付失败时仍保留真实 Linux 产物及任务目录，便于修复权限后搬运，避免重新生成。
      return { ...toFailure(command, error), artifacts,
        data: { ...data, work_dir: taskDir, task_id: taskId, delivery_status: "failed" } };
```

被调用方抛错时赋值未完成，此处仍有原始 Linux 清单。保留该清单并补充可核对的目标状态。

#### F79-03 · office_read 的首层全文路径

`extensions/office_suite/resources/runtime/kiyori_office/office.py:181-185`

```python
    return {
        "data": data,
        "truncated": budget["truncated"],
        "full_output_path": budget["full_output_path"],
        "warnings": warnings,
```

首层全文指针在 data 外面。再次限额时须核对该地址仍可从最终信封找到。

#### F79-03 · _bound_result 重新保存结构

`extensions/office_suite/resources/runtime/kiyori_office/protocol.py:239-244`

```python
    target = task_dir(resolve_task_id(args)) / "out" / (result["command"] + "-full.json")
    atomic_write_text(target, serialized)
    result["data"] = {
        "text": serialized[:max(0, limit - 500)],
        "navigation": {"full_output_path": str(target), "env": "linux", "format": "json"},
        "total_chars": len(serialized),
```

serialized 在第 234 行仅由 data 编码，可能已经只含正文前缀。第 248 行顶层改指 JSON，核验须读回文本末尾。

#### F79-04 · docx_merge 深复制后的 ID 处理

`extensions/office_suite/resources/runtime/kiyori_office/ops_docx/edit.py:357-361`

```python
            cloned = copy_module.deepcopy(element)
            for node in cloned.iter():
                if node.tag == qn('wp:docPr'):
                    node.set('id', str(drawing_id))
                    drawing_id += 1
```

绘图节点重编 ID。相邻分支仅处理受限结构、样式和来源关系，书签 ID 和名称会随原节点复制。

#### F79-04 · _check_docx_bookmarks 重复判定

`extensions/office_suite/resources/runtime/kiyori_office/validate.py:297-300`

```python
            if node.tag == namespace + 'bookmarkStart':
                identity, name = node.get(namespace + 'id'), node.get(namespace + 'name')
                if identity in ids or name in names:
                    issues.append(_issue('BOOKMARK_DUPLICATE', '重复书签 id 或名称：%s / %s' % (identity, name), location))
```

ID 或名称任一重复即有问题。应在合并发布前核对两份合法文档的联合集合。

#### F79-05 · xlsx_read 返回行覆盖标记

`extensions/office_suite/resources/runtime/kiyori_office/readers/xlsx_reader.py:157-160`

```python
                "range": resolved_range,
                "rows": rows,
                "row_count": len(rows),
                "truncated": max_row > last_row,
```

范围字符串可覆盖全部 501 行，rows 只含前 500 行。读取或比较都需要携带这项事实。

#### F79-05 · _read_any_text 的工作簿分支

`extensions/office_suite/resources/runtime/kiyori_office/office.py:299-302`

```python
    if file_format == "xlsx":
        return _xlsx_to_text(xlsx_read(path))
    if file_format == "pptx":
        return pptx_read_text(path)
```

调用使用默认 max_rows，文本化后未返回覆盖信息。两份前缀一致时不可据此发布完整相同结论。

#### F79-06 · _check_xlsx 的错误判定

`extensions/office_suite/resources/runtime/kiyori_office/validate.py:348-353`

```python
            value = cell.find("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v")
            text = value.text if value is not None else None
            if text is None:
                error_cells.append("%s!%s" % (entry, cell.get("r")))
            elif str(text).startswith("#"):
                error_cells.append("%s!%s=%s" % (entry, cell.get("r"), text))
```

井号开头的字符串缓存也进入错误集合。应核对 XML 的错误类型并保持缺失缓存告警。

#### F79-07 · pptx_read_text 的遍历范围

`extensions/office_suite/resources/runtime/kiyori_office/readers/pptx_reader.py:117-122`

```python
    for slide_index, slide in enumerate(presentation.slides):
        blocks.append("## Slide %d" % (slide_index + 1))
        for shape in slide.shapes:
            if shape.has_text_frame and shape.text_frame.text.strip():
                blocks.append(shape.text_frame.text)
            if shape.has_table:
```

仅访问顶层，组自身没有文字框时会漏掉子框。成组、改字、读回与解组四个阶段都要检查。

#### F79-08 · _normalize_pages 转为内部下标

`extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py:165-167`

```python
        if value - 1 not in normalized:
            normalized.append(value - 1)
    return normalized
```

列表以零为起点供底层索引。文本模式的 pages 有历史测试，用户导航应单独换算。

#### F79-08 · pdf_extract_command 直接转为导航

`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:101-105`

```python
        "data": {
            **result,
            "text": budget["value"],
            "navigation": [{"page": page} for page in result["pages"]],
            "work_dir": str(directory),
```

此处使用内部下标，和第 1 页对应的 chunks.page=1 不同。核对导航可按显示页重新提取同页。

#### F79-09 · parse_page_range 忽略空片段

`extensions/office_suite/resources/runtime/kiyori_office/readers/pdf_reader.py:175-179`

```python
    pages: List[int] = []
    for chunk in str(text).split(","):
        piece = chunk.strip()
        if not piece:
            continue
```

显式范围若没有有效片段会产生空表。应在进入文件操作前与省略参数区分。

#### F79-09 · pdf_rotate_command 选择全页

`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:336-340`

```python
    angle = int(args.get("angle") or 0)
    if angle % 90 != 0:
        raise OfficeError("E_INPUT_SCHEMA", "angle 必须是 90 的倍数", detail=str(angle))
    pages = parse_page_range(args.get("range"), info["pages"]) or list(range(1, info["pages"] + 1))
    task_id, directory, output = _prepare_output(args, source.name)
```

空表与省略都触发全页列表。角度满足条件也不能替代选择范围校验。

#### F79-10 · pdf_to_images_command 使用 max_pages 的分支

`extensions/office_suite/resources/runtime/kiyori_office/ops_pdf/ops.py:678-681`

```python
    pages = parse_page_range(args.get("range"), info["pages"]) or list(
        range(1, min(info["pages"], int(args.get("max_pages") or 8)) + 1)
    )
    dpi = int(args.get("dpi") or 150)
```

指定非空页序时右侧表达式不参与求值。页限判断须在创建目标和逐页转图之前完成。
