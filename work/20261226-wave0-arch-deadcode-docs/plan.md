# Route 4｜Wave 3/4 清理、架构与文档工单

2026-12-26 · [报告](report.json) · `20261226-wave0-deadcode-arch-docs` · 主仓 `main@68fc7760d3534b1aef3dce568ac951cba609ddd8`

本次只读评估已结束。以下工单均为后续建议，未改产品、提交、构建或投稿。三张表中的目录是互斥写范围，路径相交或共用同一清单、门禁、目录生成器时必须串行。K/ 代表 `apps/android/src/main/java/com/kiyori/`。附录按相同缩写定位。

## 导航

- [基线与执行约束](#基线与执行约束)
- [验证命令](#验证命令)
- [表一　清理与健壮性](#表一清理与健壮性)
- [表二　依赖清零与同包拆分](#表二依赖清零与同包拆分)
- [表三　Markdown 治理](#表三markdown-治理)
- [统一规范与自动门禁](#统一规范与自动门禁)
- [清理逐项台账](#清理逐项台账)
- [架构复查明细](#架构复查明细)
- [巨石与拆分定位](#巨石与拆分定位)
- [文档证据与漂移复核](#文档证据与漂移复核)
- [健壮性逐行定位](#健壮性逐行定位)

## 基线与执行约束

按父仓相对路径定位，K/ 代表 apps/android/src/main/java/com/kiyori/。所有数量仅适用于 2026-12-26 指定提交。主仓 main 与 origin/main 本地跟踪一致。父仓 gitlink 和终端 checkout 均为 5bbe6bd5ecf55c0101cbfd595a78ae1ea6579dcb。未核实远端。
实际执行 .venv/Scripts/python.exe -B 加以下参数

1. ci/script/check_architecture_boundaries.py 退出 1，Architecture boundaries: FAIL。默认解析 m03，逐条读取错误输出。
2. ci/script/check_documentation.py --repository . 退出 1，文档检查 816 个文件，1 个问题。docs/CATALOG.md:1 目录已过期。
3. ci/script/check_formal_readiness.py --repository . --require-main 退出 0，Formal development readiness: PASS。此结果不能覆盖其他门禁。

无写入模式、无构建、无工作树清理。所有后续实施均须独立获准。单批以实施前 SHA 和原配置为回滚点，若出现新依赖边、API 变化或数据语义差异，撤回该批补丁。不得为退出码改宽规则。

**执行顺序**　Wave 3 先做 C0 日志隔离与 A0 规则测试，再做 C1、C2 的单点清理和 D1、D2 事实纠偏，C3–C6 逐项复核，A1–A3 定义同域方向。Wave 4 依次 A4–A9，根据清零后的依赖图执行 M1–M3。D3–D6 在最后一批路径稳定后收口。每次代码变更同步对应契约，目录生成由同一负责人串行处理。

**回滚与验收**　每批先记录新的起点 SHA、受影响的文件与原始失败集合，用规则、源路径、目标符号和出现次数比较，行号只作定位。门禁尚红时允许报告净消减，禁止新增、换名转移或豁免旧债。若出现新增边、签名变化、缺资源、迁移失败或历史状态丢失，暂停该批，按审阅过的单批补丁反向恢复。数据实验用独立副本和升级前备份，禁止用降版覆盖真实数据库。保留原权责与数据格式，不新增静默回退。所有现场、设备、实网、远端及发布结果仍为 `verification_pending`。

**硬保护**　任何批次禁止将以下条目列入删除或整体搬迁。所有 `src/compatibility/**`、AIDL/JNI、Manifest 组件、反射、序列化、Room、ObjectBox 模型与 UID 备份、稳定包名和公开 JVM/API、原默认助手和命令执行器路由、原番剧和视频路由、办公内部交接、旧输入兼容、`work/`、`local.properties`、`.venv/`、`apps/android/libs/office-runtime-arm64/`、`libraries/terminal`、固定上游与许可原文均保留。可见性由目录和历史偏好另行控制。示例见 ScreenRouteRegistry.kt:142–144、215–218。绝不按扩展名、空目录或忽略规则批删。

## 验证命令

下列代码块仅供获准修改主仓后的操作者使用。命令代号对应三表最后一列。起点取实施者开工时 SHA，不能在改完 README 后重选。G 仅在产品仓修改收尾时串行运行，核对实际 APK 及摘要。Q 仅在已获授权形成候选提交后运行。当前审计只实际执行前述三项门禁和报告预检。

```powershell
$py = '.\.venv\Scripts\python.exe'
$base = git rev-parse HEAD
# B 基线及差异
git status --short --branch
git diff --check
git ls-files --stage libraries/terminal
git -C libraries/terminal rev-parse HEAD
# A 结构计数与正反例
& $py -B ci/script/check_architecture_boundaries.py --repository . --require-main --json
& $py -B -m unittest ci.test.test_architecture_boundaries ci.test.test_architecture_layout
# F 准备合同
& $py -B ci/script/check_formal_readiness.py --repository . --require-main
# T 产品 JVM 回归，分批可用 --tests 精确筛选，完整收口不筛选
.\gradlew.bat :app:testDebugUnitTest --no-daemon --console=plain
# L 资源、Manifest 与打包复核
.\gradlew.bat :app:lintDebug --no-daemon --console=plain
# P 宿主检查和脚本发现
& $py -B -m unittest discover -s ci/test -p 'test_*.py'
# D 文档只读检查和测试
& $py -B ci/script/check_documentation.py --repository . --base $base
& $py -B -m unittest ci.test.test_documentation ci.test.test_markdown_links
# W 仅在将来授权写入、目录变动或标记区刷新时运行
& $py -B ci/script/check_documentation.py --repository . --write-catalogs
git diff -- docs/CATALOG.md docs/TODO/catalog.md
# Q 真实候选树
& $py -B ci/script/check_markdown_links.py --base $base --candidate HEAD
# G 独占构建，不与其他 Gradle 任务并行
.\gradlew.bat :app:assembleDebug --no-daemon --console=plain
Get-FileHash -Algorithm SHA256 build/android/app/outputs/apk/debug/app-debug.apk
```

## 表一　清理与健壮性

| 批次 | 互斥目录或文件 | 前置、动作与边界 | 验证命令及通过条件 |
| --- | --- | --- | --- |
| W3 C0 · LOG-01/02 | K/feature/token/webview、K/platform/logging 及对应测试 | 先用无效哨兵构造页面，核查 TokenConfigWebViewScreen:139 和 HelpScreen:46。控制台、提示框与旧 JS 不输出头集合、正文、默认值和跟踪 ID。离线确认固定值来源。禁止使用真实值或假定已泄漏 | B、T、A、G，逐层检查日志、快照及导出。无哨兵，缺授权明确失败，设备仍待验 |
| W3 C1 · SAFE_DELETE | K/app/ai/shell、K/feature/chat/components、K/feature/demo/components 分三笔 | 重搜名称仍各仅声明且无生成调用。只移除 KiyoriApplicationSettingsPages.kt:404–441、ChatArea.kt:1917–1923、PermissionLevelCard.kt:1254–1267 的函数和注解。禁止整文件删除 | `rg -n 'KiyoriNavigationSettingsPage\|MessageActionMenuDivider\|getPermissionLevelDescription' apps libraries tools ci`，T、A、G。设置和 ChatOverlayLayoutTest 无回归 |
| W3 C2 · SAFE_DELETE | docs/.META/Legacy/TODO | 与 D1 互斥。只移除旧提交 984b91729 引入的 0 字节 .gitkeep，确认目录无其他用途。其余占位不动 | `git ls-files docs/.META`、`rg -n -F 'docs/.META/Legacy/TODO' --hidden -g '!.git'`、B、D。仅此路径消失 |
| W3 C3 · VERIFY_FIRST | K/feature/settings、K/feature/chat、K/app/ai、K/integration、K/data、K/runtime、K/ui 等按台账逐文件独占 | C1 后先判定 ToolResultDetailDialog 与 ToolExecutionInspectorDrawer.kt:84–90 替代关系，复核 SectionHeader 和两个旧设置分区。CompactMessageActionMenuItem 有 ChatOverlayLayoutTest:53–54。测试专用、公有符号与隐式 API 不直接删 | `rg -n -w 'ToolResultDetailDialog\|ChatRequestLimitSection\|SubagentEngineSettingsEntrySection' --hidden -g '!.git'`、A、T、G，复核路由和跨端同名 |
| W3 C4 · VERIFY_FIRST | apps/android/src/main/res、assets，互斥 buildSrc 和变体接线 | 仅两张 ic_kiyori_settings_header_top 图片及四项资产待核。先核对 CSV、资源表、动态标识、生成任务、模板、受控 APK 包装。缺证保留 | `rg -n 'ic_kiyori_settings_header_top_\|desktop_version\|echarts_template' apps ci buildSrc docs`、L、F、G。比较 APK 条目与资源合并记录 |
| W3 C5 · VERIFY_FIRST | tools 各宿主目录、ci/script、test 和本机空叶 | 先审 CLI 文档、动态导入和自动发现。88 个脚本待核，优先追踪 tools/github/commit_ai.py、tools/localization/add_string.py、count_ui_strings.py 的维护者。101 B 根 ONNX、23 个非保护空叶只核来源。不得执行有副作用的脚本 | `rg -n 'commit_ai\|add_string\|count_ui_strings\|internal-cuda-add' tools ci docs .github`、B、P、F。需要外部消费者清单及来源结论 |
| W3 C6 · 鲁棒性 | K/runtime/tools/builtin/standard、K/runtime/api/speech 逐域独占 | C0 后统一非空环境判断，保留失败和取消。区分录音关闭与真正失败，不以计数清零为目标 | T、A、G，空环境、取消、跨环境部分失败与重复关闭有断言 |
| 全程 C7 · KEEP_COMPAT | 白名单、libraries、extensions、既有测试与所有来源锁 | 禁止普通清理。相同配置不代表可合并，TS 包独立寻址，ObjectBox 夹具独立承担历史验证 | B、F、A，gitlink 未变，来源锁、组件、模板和测试发现保持 |

## 表二　依赖清零与同包拆分

任务给出 642 条基线，实跑 728 条，相差 +86。没有前次逐项输入，禁止把差额计作新增或裁掉。以下按 **618 + 44 + 20 + 18 + 28 = 728** 独占分派，详见附录。A1–A5 按目标过滤，A6–A9 按规则归组。所有批次对 `config/architecture/` 与 `ci/script/check_architecture_boundaries.py` 串行写入。每批验收要比较完整诊断集合，行数因移动变化时按符号匹配。

| 批次和本轮诊断数 | 互斥目录 | 前置与修改单元 | 验证命令与退出条件 |
| --- | --- | --- | --- |
| W3 A0 · 0 | ci/script、ci/test、config/architecture | 固定 m03 基线。按 2206–2249 行分开测试 forbidden 优先、allowed、继承消耗、全限定名和 source set 覆盖。用已知反向边作负例 | B、A。先重现实测集，不改判定口径 |
| W3 A1 · 206 | K/feature/toolbox/weather、K/capability、K/integration、K/runtime/tools/builtin/standard | A0 后由天气 owner 制定允许方向。191 条工具箱内边优先按 domain 纯类型、data/provider、UI 细化且保证每文件仅匹配一个 owner。15 条 StandardWeatherTools 通过能力接口与原仓储装配。保留 WeatherRepository、缓存和凭据唯一写入权 | A、T、G。ARCH002 天气目标清零，domain 引用 UI 的负例仍拒绝，人工和工具结果一致 |
| W3 A2 · 95 | K/feature/settings、K/app/ai、K/ui、K/feature/toolbox、K/feature/assistant | A1 后先核 84 条设置内组件消费。AssistantSections、AssistantInlineBanner、AssistantStatusPill 共 56 个目标命中。将无状态参数契约放现有共享层，旧入口维持签名。跨域 11 条用上层组装 | A、T、G。回归设置来源返回、搜索及无匹配页，禁止共享 UI 反向读取设置 |
| W3 A3 · 81 | K/feature/chat、K/ui、K/feature/settings、K/app/ai | A2 后先审 75 条聊天内部依赖，agent/classic 输入区各 17 条全文件诊断。抽取共用展示参数和回调，6 条外域消费不得另建 ViewModel | A、T、G。双风格发送、取消、附加与菜单测试均保持 |
| W4 A4 · 96 | K/app/ai、K/app/shell、所有 app.ai 调用方 | A3 后审 37 条 app.ai 内边及 59 条其他来源。AiScreens 25 条全文件诊断先按账号分组，LocalKiyoriEmbeddedSettingsNavigation 使用只读导航契约和回调，路由 ID 不变 | A、T、G。ARCH001 90 和 ARCH005 6 归零，历史入口、返回顺序、角色不可越权 |
| W4 A5 · 140 | K/ 下余量、引擎 IPC、各 integration，兼容源码只读 | A4 后按附录精确目标分工，ARCH002 78、003 3、004 17、005 42。核对通配 import 与 IPC 生成类型。RawSnapshotBackupManager 反向依赖从原装配点核准稳定接口，不能动兼容身份。无可行隔离时保留阻塞 | A、T、F、G。直接边 618 条全部关闭且无新增继承边 |
| W4 A6 · 44 | config/architecture/inherited-dependency-edges.json | A5 后逐项复核 619–662，确认旧符号消失、依赖转移或已合法后再移除对应旧登记。保留尚存边的精确数量 | A、B。ARCH013 为零，不接受整体重新采样 |
| W4 A7 · 20 | Manifest、config/architecture 持久化与关键哈希、数据迁移测试，受保护实现只读 | ARCH008 1、009 9、009/010 10。核对组件语义、4 个字面量、2 缺失和 7 新增调用、6 个文件哈希。以 34→35→36→37 迁移、旧备份恢复与失败回滚结果决定是否允许逐条换锁 | A、F、T、G。审查每个哈希差异。真实升级未验保持 pending，不得仅为清零刷新 |
| W4 A8 · 18 | K/app/shell、K/app/startup、根装配与对应测试 | 018、020、021、022 各 1，024 为 2，026 为 1，027 为 9，028 为 2。核对首页五个消失符号和三个测试 import，先确认设计替代，再收窄旧移动快照 | A、T、G。返回、分屏、首页天气和浏览器退出回归无新增差异 |
| W4 A9 · 28 | K/design/theme、K/app/theme、K/platform/logging、K/platform/storage | 040 为 5，041 为 3，042 为 11，043 为 2，046 为 3，050 为 4。验证主题 content 具名委托，淘汰过期独立色板断言，日志单入口与备份路径另测。依赖变更先获语义确认 | A、T、F、G。架构脚本最终 0 条，误用主题和存储的负例仍失败，视觉与跨进程另验 |
| W4 M1 · 自有纯函数 | K/runtime/config、K/runtime/browser、K/ui/common、K/runtime/tools | A9 后按 Top 30 的 9、17、18、19、24、27 逐文件做快照。先中英文提示映射、脚本和纯解析，后处理回调。每次只抽一个职责 | A、T、G。JVM 签名、脚本字节、参数顺序、权限传播和取消不变 |
| W4 M2 · 有状态门面 | K/feature/toolbox、K/data/repository、K/feature/chat、K/runtime/extensions、K/integration、K/platform/services | M1 后依次 12、13、20、22、23、28、30。调用端不迁包，门面保留锁与生命周期，先复制输入快照，再抽无状态计算 | A、T、G。事务、恢复、流提交和取消故障回归，未完成的现场独立保留 |
| W4 M3 · 设计冻结 | libraries/webtoapp、libraries/nightmare、libraries/reader、src/compatibility | 其他 Top 30 只给同包设计草案。来源未核或稳定身份受保护时不实施。其余 359 份按附录顺序复核，先确认是否多职责 | B、A、F。来源字节、gitlink 与兼容文件不动，没有代码变更可免构建 |

单点杠杆是审清一个域的合法依赖方向。天气内部 191 条、设置内部 84 条、聊天内部 75 条合计 350 条只是待审上限。相同 owner 仍可能存在层级倒置。若细化规则，必须用互斥路径替换重叠匹配，保留数据层不可依赖呈现、运行时不可驱动界面等负例。直接加 allowed 不能覆盖 forbidden。不得用新增大范围 exception、星号继承或将引用改为全限定名过关。

## 表三　Markdown 治理

| 批次 | 互斥目录或入口 | 前置与交付 | 验证命令与通过条件 |
| --- | --- | --- | --- |
| W3 D1 · 解锁目录 | docs/CATALOG.md、docs/TODO/catalog.md、已标记 TOC | C2 后在内存预览，预期仅完整目录第 45 行后新增项目记忆链接，第二份无差异。若出现额外正文变化先复核 | W、D、B，生成二次无差异，816 基线问题归零 |
| W3 D2 · 事实纠偏 | docs/doc-src/dev-core、contracts、docs/SCRIPT_DEV_GUIDE.md、CONTEXT.md、ci/README.md | 先按 settings 和 Room 源码纠偏，不等待硬改机器锁。修正 Windows 示例路径、5.4 失效示例。将题库性能参数和会话细节迁到现有契约，CONTEXT 留 owner、约束和链接 | `rg -n 'include\(\|project\(' settings.gradle.kts`、D、F，按 18 个映射及 37 复核 |
| W4 D3 · 命名 | docs/TODO/ui_style_unification、kiyori_browser_product_completion、doc-src/decisions | D2 后先冻结已有入口，历史缺号不补，同号按完整名列顺序。没有必须立即改名项。未来经核准统一迁移时先审旧名到新名映射和碰撞 | `rg -n -F '01_full_inventory.md' --hidden -g '!.git'`、D，若移名再 W、Q，所有旧引用有处理记录 |
| W4 D4 · 排版与导航 | docs/doc-src、docs/TODO、tools/adb、配置和源码旁文档 | 按 30 项定位表逐篇检查。排除派生页，优先下载播放器长文、文件管理、插件和架构命令目录。目录只列 H2。协议和来源锁不改 | W、D，宽屏和约 390 px 窄屏点击目录，检查表格与围栏滚动 |
| W4 D5 · 生命周期 | docs/TODO/history、专项 index、docs/TODO/README.md | 先核旧协议 superseded 与 Issue 767 的 DONE 证据。保留原入口，阶段摘要可归档，涉及正文迁移需另审链接。企业审计 pending 留活跃 | D、W、Q，历史日期、哈希、夹具及待验清单与原版逐项相等 |
| W4 D6 · 自动门禁 | ci/script/check_documentation.py、ci/test、.github/workflows、文档规范、两个目录 | D3–D5 稳定后按下述规则加正反例，复用现有 PR 检查，不复制生成器。最终统一刷新 | D、P、W、D、Q、G。工作区和真实候选树均过，CI 另待远端实测 |

## 统一规范与自动门禁

1. **选范围**　沿用 documents、style_managed、来源锁与技能摘要。只对自有内容阻断样式，历史与许可只做允许的导航和来源检查。工作区磁盘库存只报告，不把缓存纳入项目目录。保留上下游原始语义。
2. **名字**　固定 README、CONTEXT、AGENTS、CATALOG、BUILDING 等稳定入口。新主题匹配 `^[a-z][a-z0-9_]*[.]md$`，分步文件 `^[0-9]{2}_[a-z0-9][a-z0-9_]*[.]md$`，ADR 四位单调新增，历史为 YYYY-MM-DD_NN.md。源码镜像、双语指南和上游按精确路径保留。用 casefold 校验各级路径碰撞。只拦新增同号和新命名违规，缺号告警。若必须改名，先列旧路径、新路径、大小写折叠键、锚点和调用者，迁移脚本与文档同批更新。禁止纯大小写迁移。
3. **结构**　UTF-8 无 BOM、LF、末尾换行、单 H1、连续层级、标题和列表前后空行。围栏带语言、闭合长度匹配，表格单行列数一致，单元内管道转义。复用现有 prose_lines、heading_anchors、block_issues、local_reference_issues 和 refresh_toc。显式补最终换行断言。超过 400 行且有多个 H2 的新增文档要求手写导航或唯一 doc-toc 标记对，派生目录除外。存量先提醒，逐项清零。
4. **事实**　给当前契约限定结构化引用范围。通过解析 settings 中的 include 和 projectDir 生成映射对照，Room 当前值只对照 AppDatabase 常量。命令先统一路径分隔符并识别平台、工作目录和生成输入，禁止执行文档命令。类名验证区分文件名、类型、顶层函数和旧提交对照。只对明确声明的现行引用阻断，历史、示意、上游和动态参数保留人工复核。
5. **状态与索引**　目录统一由 catalog_content 产生，TODO 每项目一份 index。区分实施、验证和历史日期。完成态与 verification_pending 同现时要求明确阶段边界，不能自动改状态。根 README.md 与 README.en.md 本轮均不改。后续确需修改时先在专项添加目标读者、变更理由、权威来源、排版验证、双语核对五项非空说明，再按真实起点执行 D，并检查双语、宽窄屏与锚点。
6. **测试与 CI**　ci/test/test_documentation.py 增加同号增量、历史缺号、ADR 复用、末尾换行、手工目录和镜像豁免样例。ci/test/test_markdown_links.py 增加重名标题、夹具、转义管道与移动路径。增加错误模块、过期 Room 当前值、平台示例不一致的负例，验证旧证据可读。沿用 pr-check.yml:117–134 的 base 与候选树接线，生成只在本地显式运行，CI 只读。首轮只给既有项告警，新增明确错误阻断。

## 清理逐项台账

用 git ls-files -z 枚举索引，rg --files --hidden --no-ignore 配合排除规则统计 Markdown，rg -n 复核候选。5,997 份 apps 和 libraries 非测试 Kotlin/Java 文件中按行首匹配类型、页面名及邻接 Composable 的函数，共 15,663 次声明命中。词法分类含 Activity 85、Screen 336、Page 179、ViewModel 153、其他 Compose 候选 5,058，余为 class、object 和 interface。多行声明、嵌套类、字符串示例及重载可漏报或误报。
对跟踪文本做区分大小写的标识符计数，交叉 8,328 kt、180 java、649 xml、39 kts、29 aidl、360 js、274 ts、427 py 及清单、配置、路由、文档。126 个声明在本文件至多一次、外部无命中或仅见测试及文档。额外按文件作用域补入 2 个私有候选并按生产符号补入 3 个适配案例。未发现可稳删的 Activity、Screen 或 ViewModel。保留命令执行器、默认助手、原番剧和视频、办公内部交接等历史路由。
资源按 R.type.name 和 XML 引用初筛 drawable 281、layout 46、raw 10、xml 29，另按文件名复核 assets 784。173 项缺常规资源引用，其中 171 项在阅读库，另有 140 项资产无明确生产文件名命中。模板、上游、枚举目录与 native 动态拼接全部保护。不同模块重名可能掩盖漏用。457 个脚本按文件名和 stem 过滤，190 项进入复核，含 49 项 ci/test/test_*.py 自动发现。其他 JS/TS 入口检查公开 URL、tsconfig、bundle 与命令行。空目录仅统计源码区空叶，不穿越重解析点，排除工具缓存、构建、work、办公输入与子模块。
清单单位为对象或路径，合计 709 项，不代表文件总数。S = SAFE_DELETE 稳删 4，V = VERIFY_FIRST 待核 174，K = KEEP_COMPAT 保留 531。零表示本轮静态未见其他匹配，文档或测试表示未发现普通生产命中。白名单按所在文件保守扩大，优先于任何推断。

C1、C2 是唯一稳删范围。清单的名称级命中行可能落在注解，私有函数按声明行。其他三个保护实例以生成脚本或来源锁为准。未入清单不代表已证明存活。专项检查补充如下。

- 公开工具 `tools/sandboxpackage_dev_install_or_update.js` 由 tools/README.md:34 锁定下载 URL。type_contracts.ts 在 tsconfig.contracts.json:11，MCP 的 index.ts 和 spawn-helper.ts 走 package.json:9、copy-assets.cjs:7–8，toolpkg_hook_runner.js:13 是手动命令入口。保留这些目录职责。
- tools/anima 的数值内核由宿主和 Android 共用，不迁入 CI。ci/script/check_ubuntu_rootfs_asset.py:27 直接消费终端子模块清单。保留该独立校验入口。tools/legado_md3/vendor_library.py 为手工入口，未经授权不运行。根 test/internal-cuda-add.onnx 来源提交 43b4dbe41，核清框架、外部工作目录或根路径约定前保持原位。
- 包声明与目录后缀不一致命中两处。apps/android/src/test/java/com/kiyori/runtime/player/runtime/PlayerMediaResolverLocalHlsTest.kt:1 声明 com.ai.assistance.operit.core.player.runtime，先核对包可见性和全限定测试过滤器，只允许同包归位。libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/segment/SelectObjectNode.kt 属于上游原文，保留 com.abrah.nightmare。
- 同字节配置按 SHA-256 分成 4 组。模型和历史夹具 2 份、独立扩展 tsconfig 分别 20 和 2 份、空 consumer-rules.pro 3 份。最后一组随空文件列出。空模型、图标占位、模板中的 __init__ 与包发布目录分别保留。临时与备份名筛选命中 1 个 .bak、3 个 .gitkeep。扫描只枚举空叶，不把底层空叶的父目录递归列为可删除。
- assets 和脚本中的“零”限于标识符或完整文件名检索，脚本还需排除同 stem 明确入口。正则不解析脚本依赖图、Gradle 生成路径和所有分包规则。CI 中 unittest discover 的文件即使没有显式文件名调用仍要保留。

### SAFE_DELETE 稳删 4

```text
S001 Page K/app/ai/shell/KiyoriApplicationSettingsPages.kt:405 KiyoriNavigationSettingsPage · 私有顶层函数，仅声明，未见字符串或反射入口
S002 Composable K/feature/chat/components/ChatArea.kt:1918 MessageActionMenuDivider · 私有顶层函数，仅声明，未见字符串或反射入口
S003 Composable K/feature/demo/components/PermissionLevelCard.kt:1255 getPermissionLevelDescription · 私有顶层函数，仅声明，未见字符串或反射入口
S004 占位或备份 docs/.META/Legacy/TODO/.gitkeep · 0 字节，单一占位，无路径消费者
```

### VERIFY_FIRST 待二次核实 174

```text
V001 Composable K/app/ai/shell/KiyoriAccountSheets.kt:129 KiyoriConnectedServicesSectionHeader · 文档或测试，核对 API、动态注册与测试契约
V002 Composable K/app/ai/shell/KiyoriBilibiliAccountSection.kt:119 KiyoriBilibiliAccountSummaryCard · 零，核对 API、动态注册与测试契约
V003 Composable K/app/ai/shell/KiyoriDoubaoAccountSection.kt:76 KiyoriDoubaoAccountSummaryCard · 零，核对 API、动态注册与测试契约
V004 class K/capability/engines/ConversationRoute.kt:11 SelectionTimepoint · 零，核对 API、动态注册与测试契约
V005 class K/capability/engines/ConversationRoute.kt:57 PlanModelStepId · 零，核对 API、动态注册与测试契约
V006 class K/capability/engines/DelegatedTask.kt:8 DelegatedTaskState · 零，核对 API、动态注册与测试契约
V007 class K/capability/engines/DelegatedTask.kt:287 GuardedCrossRuntimeCollaborationPort · 文档或测试，核对 API、动态注册与测试契约
V008 class K/capability/engines/EffectiveFeatures.kt:69 EffectiveFeatures · 文档或测试，核对 API、动态注册与测试契约
V009 object K/capability/engines/ToolFailure.kt:71 BraveLlmContextValidator · 文档或测试，核对 API、动态注册与测试契约
V010 object K/data/anima/AnimaGenerationRequest.kt:31 AnimaNoise · 测试，核对 API、动态注册与测试契约
V011 object K/data/anima/AnimaImageExport.kt:19 AnimaImageExport · 文档或测试，核对 API、动态注册与测试契约
V012 class K/data/anima/AnimaResultStore.kt:17 AnimaResultStore · 文档或测试，核对 API、动态注册与测试契约
V013 class K/data/anima/AnimaWorkspacePreset.kt:9 AnimaWorkspacePresets · 文档或测试，核对 API、动态注册与测试契约
V014 class K/data/engines/ConversationChoiceWriter.kt:68 ConversationChoiceWriter · 文档或测试，核对 API、动态注册与测试契约
V015 object K/data/imagegeneration/LocalImageExports.kt:13 LocalImageExports · 测试，核对 API、动态注册与测试契约
V016 class K/data/imagegeneration/LocalImageLogSummary.kt:6 LocalImageLogSummary · 测试，核对 API、动态注册与测试契约
V017 class K/data/imagegeneration/LocalPromptLibrary.kt:16 LocalPromptLibraryStore · 零，核对 API、动态注册与测试契约
V018 Composable K/design/theme/KiyoriPressable.kt:269 KiyoriSeparatedFeedbackTarget · 零，核对 API、动态注册与测试契约
V019 Composable K/design/theme/KiyoriSettingsIconColors.kt:13 resolveSettingsIconColors · 文档或测试，核对 API、动态注册与测试契约
V020 Composable K/feature/chat/components/ChatArea.kt:1871 CompactMessageActionMenuItem · 测试，核对 API、动态注册与测试契约
V021 Composable K/feature/chat/components/ChatStatisticsLedgerComponents.kt:80 StatisticsCompactRow · 零，核对 API、动态注册与测试契约
V022 Composable K/feature/chat/components/engine/EngineActivityPanel.kt:53 EngineActivityPanel · 文档或测试，核对 API、动态注册与测试契约
V023 Composable K/feature/chat/details/WorkspaceComponents.kt:122 WorkspaceHeading · 零，核对 API、动态注册与测试契约
V024 Composable K/feature/chat/details/WorkspaceComponents.kt:202 WorkspaceMetricTile · 零，核对 API、动态注册与测试契约
V025 Composable K/feature/chat/details/WorkspaceComponents.kt:278 WorkspaceDisclosureCard · 零，核对 API、动态注册与测试契约
V026 Composable K/feature/chat/details/WorkspaceComponents.kt:559 WorkspaceFilters · 零，核对 API、动态注册与测试契约
V027 Composable K/feature/chat/details/WorkspaceComponents.kt:707 WorkspaceRow · 零，核对 API、动态注册与测试契约
V028 Composable K/feature/settings/screens/ContextSummarySettingsScreen.kt:969 ChatRequestLimitSection · 文档或测试，仅同文件声明，复核历史描述
V029 Composable K/feature/settings/screens/ContextSummarySettingsScreen.kt:1025 SubagentEngineSettingsEntrySection · 文档或测试，仅同文件声明，复核历史描述
V030 Composable K/feature/settings/screens/TokenUsageStatisticsComponents.kt:88 UsageSegmentedBar · 零，核对 API、动态注册与测试契约
V031 Composable K/feature/toolbox/ToolboxPage.kt:935 ToolboxMenuAction · 零，核对 API、动态注册与测试契约
V032 Composable K/integration/ai/KiyoriBangumiAccountSection.kt:60 KiyoriBangumiAccountSummaryCard · 零，核对 API、动态注册与测试契约
V033 Composable K/integration/ai/KiyoriGitHubAccountSection.kt:73 KiyoriGitHubAccountSummaryCard · 零，核对 API、动态注册与测试契约
V034 object K/integration/ai/accounts/UsagePresentation.kt:72 UsagePresentationBuilder · 文档或测试，核对 API、动态注册与测试契约
V035 object K/integration/ai/engines/ModelDirectory.kt:71 ModelDirectoryBuilder · 文档或测试，核对 API、动态注册与测试契约
V036 object K/platform/browser/KiyoriBrowserNavigationPolicy.kt:6 KiyoriBrowserNavigationPolicy · 测试，核对 API、动态注册与测试契约
V037 class K/platform/engines/dsh/DshGatewayTransport.kt:12 DshMuxSubscribeFrame · 文档或测试，核对 API、动态注册与测试契约
V038 class K/platform/engines/market/ExternalEcosystemMarkets.kt:13 MarketEcosystem · 零，核对 API、动态注册与测试契约
V039 object K/platform/engines/market/ExternalEcosystemMarkets.kt:79 CodexPluginMarketClient · 文档或测试，核对 API、动态注册与测试契约
V040 object K/platform/engines/market/ExternalEcosystemMarkets.kt:234 DshPublicMarketClient · 文档或测试，核对 API、动态注册与测试契约
V041 class K/platform/files/KiyoriFilePickerRequests.kt:6 KiyoriFilePickerRequests · 测试，核对 API、动态注册与测试契约
V042 class K/platform/util/stream/StreamOperators.kt:493 TakeCompletedException · 零，核对 API、动态注册与测试契约
V043 class K/runtime/engines/acp/AcpEngineAdapter.kt:67 AcpEngineAdapter · 文档或测试，核对 API、动态注册与测试契约
V044 class K/runtime/engines/dsh/DshProtocolProfile.kt:45 DshConnectionEpochGuard · 测试，核对 API、动态注册与测试契约
V045 object K/runtime/engines/dsh/DshProtocolProfile.kt:64 DshProtocolProfile · 文档或测试，核对 API、动态注册与测试契约
V046 object K/runtime/tools/system/BundledApkIdentity.kt:7 BundledApkIdentity · 测试，核对 API、动态注册与测试契约
V047 Composable K/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:84 drawOnlyWhenVisible · 零，核对 API、动态注册与测试契约
V048 Composable K/ui/components/KiyoriBottomBar.kt:280 KiyoriActionBarAction · 测试，核对 API、动态注册与测试契约
V049 Composable K/ui/components/KiyoriDshControls.kt:456 KiyoriFloatingTopBar · 文档或测试，核对 API、动态注册与测试契约
V050 Composable K/ui/components/KiyoriDshControls.kt:533 KiyoriSectionHeader · 文档或测试，核对 API、动态注册与测试契约
V051 Composable K/ui/components/KiyoriDshLayoutKit.kt:1347 KiyoriBentoMetricTile · 文档或测试，核对 API、动态注册与测试契约
V052 Composable K/ui/components/KiyoriModalSideDrawer.kt:435 rememberSeparatingVerticalFoldLeftPx · 零，核对 API、动态注册与测试契约
V053 Composable K/ui/engines/RuntimeModelSheet.kt:174 RuntimeContextSummaryBar · 零，核对 API、动态注册与测试契约
V054 Composable K/feature/chat/components/part/ToolResultDisplay.kt:158 ToolResultDetailDialog · 本文件单现，核对其他同名、文档或跨端实现
V055 Composable K/feature/settings/screens/ChatHistorySettingsScreen.kt:2084 SectionHeader · 本文件单现，核对其他同名、文档或跨端实现
V056 drawable apps/android/src/main/res/drawable-nodpi/ic_kiyori_settings_header_top_refresh.png · 仅见盘点记录，验证变体与打包
V057 drawable apps/android/src/main/res/drawable-nodpi/ic_kiyori_settings_header_top_search.png · 仅见盘点记录，验证变体与打包
V058 assets apps/android/src/main/assets/desktop.apk · 测试，需审包和动态加载
V059 assets apps/android/src/main/assets/desktop_version.txt · 测试，需审包和动态加载
V060 assets apps/android/src/main/assets/dragonbones/models/.keep · 零，需审包和动态加载
V061 assets apps/android/src/main/assets/web/echarts_template.html · 零，需审包和动态加载
V062 脚本 ci/script/build_ffmpegkit_native_closure.py · 文档或测试，检查人工 CLI、模块导入与工作流
V063 脚本 ci/script/build_player_native_closure.py · 文档或测试，检查人工 CLI、模块导入与工作流
V064 脚本 ci/script/check_android_r8.py · 文档或测试，检查人工 CLI、模块导入与工作流
V065 脚本 ci/script/check_ubuntu_apk_packaging.py · 文档或测试，检查人工 CLI、模块导入与工作流
V066 脚本 ci/script/check_ubuntu_install_contract.py · 文档或测试，检查人工 CLI、模块导入与工作流
V067 脚本 tools/adb/execute_js.bat · 文档或测试，检查人工 CLI、模块导入与工作流
V068 脚本 tools/adb/execute_js.sh · 文档或测试，检查人工 CLI、模块导入与工作流
V069 脚本 tools/adb/run_sandbox_script.bat · 文档或测试，检查人工 CLI、模块导入与工作流
V070 脚本 tools/adb/run_sandbox_script.sh · 文档或测试，检查人工 CLI、模块导入与工作流
V071 脚本 tools/android/prune_android_history.ps1 · 文档或测试，检查人工 CLI、模块导入与工作流
V072 脚本 tools/android/test/codex/smoke_local_app_server.py · 文档或测试，检查人工 CLI、模块导入与工作流
V073 脚本 tools/anima/build_harem_android_assets.py · 文档或测试，检查人工 CLI、模块导入与工作流
V074 脚本 tools/anima/build_harem_extra_steps_manifest.py · 文档或测试，检查人工 CLI、模块导入与工作流
V075 脚本 tools/anima/export_adapter_onnx.py · 文档或测试，检查人工 CLI、模块导入与工作流
V076 脚本 tools/anima/export_qwen_onnx.py · 文档或测试，检查人工 CLI、模块导入与工作流
V077 脚本 tools/anima/native_attention_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流
V078 脚本 tools/anima/native_dit_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流
V079 脚本 tools/anima/native_engine_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流
V080 脚本 tools/anima/native_flow_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流
V081 脚本 tools/anima/native_runtime_verification.py · 文档或测试，检查人工 CLI、模块导入与工作流
V082 脚本 tools/anima/verify_cpu_pipeline.py · 文档或测试，检查人工 CLI、模块导入与工作流
V083 脚本 tools/anima/verify_execute_probe.py · 文档或测试，检查人工 CLI、模块导入与工作流
V084 脚本 tools/anima/verify_generation_package.py · 文档或测试，检查人工 CLI、模块导入与工作流
V085 脚本 tools/anima/verify_harem_dla.py · 文档或测试，检查人工 CLI、模块导入与工作流
V086 脚本 tools/anima/verify_harem_generation_pipeline.py · 文档或测试，检查人工 CLI、模块导入与工作流
V087 脚本 tools/anima/verify_harem_graph_metadata.py · 文档或测试，检查人工 CLI、模块导入与工作流
V088 脚本 tools/anima/verify_harem_high_resolution.py · 零，检查人工 CLI、模块导入与工作流
V089 脚本 tools/anima/verify_harem_host.py · 文档或测试，检查人工 CLI、模块导入与工作流
V090 脚本 tools/anima/verify_harem_modulations.py · 文档或测试，检查人工 CLI、模块导入与工作流
V091 脚本 tools/anima/verify_harem_sampling.py · 文档或测试，检查人工 CLI、模块导入与工作流
V092 脚本 tools/anima/verify_harem_text_encoder.py · 文档或测试，检查人工 CLI、模块导入与工作流
V093 脚本 tools/anima/verify_harem_text_mnn.py · 文档或测试，检查人工 CLI、模块导入与工作流
V094 脚本 tools/anima/verify_harem_text_weights.py · 文档或测试，检查人工 CLI、模块导入与工作流
V095 脚本 tools/anima/verify_harem_tiled_decode.py · 零，检查人工 CLI、模块导入与工作流
V096 脚本 tools/anima/verify_harem_vae_pipeline.py · 文档或测试，检查人工 CLI、模块导入与工作流
V097 脚本 tools/anima/verify_host_optimization.py · 文档或测试，检查人工 CLI、模块导入与工作流
V098 脚本 tools/anima/verify_mnn_adapter.py · 文档或测试，检查人工 CLI、模块导入与工作流
V099 脚本 tools/anima/verify_mnn_qwen.py · 文档或测试，检查人工 CLI、模块导入与工作流
V100 脚本 tools/anima/verify_mnn_vae.py · 文档或测试，检查人工 CLI、模块导入与工作流
V101 脚本 tools/anima/verify_neuron_compiled_source.py · 文档或测试，检查人工 CLI、模块导入与工作流
V102 脚本 tools/anima/verify_onnx_exact_nearest.py · 文档或测试，检查人工 CLI、模块导入与工作流
V103 脚本 tools/anima/verify_text_storage.py · 文档或测试，检查人工 CLI、模块导入与工作流
V104 脚本 tools/anima/verify_upstream_dit.py · 文档或测试，检查人工 CLI、模块导入与工作流
V105 脚本 tools/browser/console.fixture.mjs · 测试，检查人工 CLI、模块导入与工作流
V106 脚本 tools/browser/text_selection.fixture.mjs · 测试，检查人工 CLI、模块导入与工作流
V107 脚本 tools/browser/translation_document.fixture.mjs · 测试，检查人工 CLI、模块导入与工作流
V108 脚本 tools/browser/viewport_override.fixture.mjs · 文档或测试，检查人工 CLI、模块导入与工作流
V109 脚本 tools/compose_dsl/dump_current_compose_dsl_ui.bat · 文档或测试，检查人工 CLI、模块导入与工作流
V110 脚本 tools/compose_dsl/host_runtime_support.mjs · 文档或测试，检查人工 CLI、模块导入与工作流
V111 脚本 tools/design/color_inventory.py · 文档或测试，检查人工 CLI、模块导入与工作流
V112 脚本 tools/environment/repository_inventory.py · 文档或测试，检查人工 CLI、模块导入与工作流
V113 脚本 tools/environment/sync_submodule_symlinks.py · 文档或测试，检查人工 CLI、模块导入与工作流
V114 脚本 tools/example_packages/bilibili_toolkit.live.mjs · 文档或测试，检查人工 CLI、模块导入与工作流
V115 脚本 tools/example_packages/browser_extension_runtime.fixture.mjs · 文档或测试，检查人工 CLI、模块导入与工作流
V116 脚本 tools/example_packages/code_runner_pty_fixture.py · 测试，检查人工 CLI、模块导入与工作流
V117 脚本 tools/example_packages/railway.live.mjs · 文档或测试，检查人工 CLI、模块导入与工作流
V118 脚本 tools/example_packages/railway_test_support.mjs · 测试，检查人工 CLI、模块导入与工作流
V119 脚本 tools/example_packages/windows_agent_fixture.mjs · 测试，检查人工 CLI、模块导入与工作流
V120 脚本 tools/ffmpegkit_native_build/run_host_openh264_sanitizer_matrix.sh · 文档或测试，检查人工 CLI、模块导入与工作流
V121 脚本 tools/ffmpegkit_native_build/run_host_scheduler_sanitizer.sh · 文档或测试，检查人工 CLI、模块导入与工作流
V122 脚本 tools/github/commit_ai.py · 零，检查人工 CLI、模块导入与工作流
V123 脚本 tools/legado_md3/vendor_library.py · 零，检查人工 CLI、模块导入与工作流
V124 脚本 tools/local_image_generation/native/build_flexible_probe.py · 零，检查人工 CLI、模块导入与工作流
V125 脚本 tools/local_image_generation/native/verify_context_policy.py · 零，检查人工 CLI、模块导入与工作流
V126 脚本 tools/local_image_generation/native/verify_flexible_chain_device.py · 文档或测试，检查人工 CLI、模块导入与工作流
V127 脚本 tools/local_image_generation/native/verify_flexible_engine.py · 零，检查人工 CLI、模块导入与工作流
V128 脚本 tools/local_image_generation/native/verify_flexible_hmx_client.py · 零，检查人工 CLI、模块导入与工作流
V129 脚本 tools/local_image_generation/native/verify_flexible_text.py · 零，检查人工 CLI、模块导入与工作流
V130 脚本 tools/local_image_generation/qnn/build_graphs.py · 文档或测试，检查人工 CLI、模块导入与工作流
V131 脚本 tools/local_image_generation/qnn/compile_attention_probe.py · 文档或测试，检查人工 CLI、模块导入与工作流
V132 脚本 tools/local_image_generation/qnn/export_attention_probe.py · 文档或测试，检查人工 CLI、模块导入与工作流
V133 脚本 tools/local_image_generation/qnn/export_flexible_text_reference.py · 零，检查人工 CLI、模块导入与工作流
V134 脚本 tools/local_image_generation/qnn/vae_spatial_reference.py · 文档或测试，检查人工 CLI、模块导入与工作流
V135 脚本 tools/local_image_generation/qnn/verify_explicit_fp16.py · 文档或测试，检查人工 CLI、模块导入与工作流
V136 脚本 tools/local_image_generation/qnn/verify_flexible_block.py · 文档或测试，检查人工 CLI、模块导入与工作流
V137 脚本 tools/local_image_generation/qnn/verify_flexible_text_accumulation.py · 零，检查人工 CLI、模块导入与工作流
V138 脚本 tools/local_image_generation/qnn/verify_fp16.py · 文档或测试，检查人工 CLI、模块导入与工作流
V139 脚本 tools/local_image_generation/qnn/verify_outer.py · 文档或测试，检查人工 CLI、模块导入与工作流
V140 脚本 tools/localization/add_string.py · 零，检查人工 CLI、模块导入与工作流
V141 脚本 tools/localization/check_strings.py · 文档或测试，检查人工 CLI、模块导入与工作流
V142 脚本 tools/localization/count_ui_strings.py · 零，检查人工 CLI、模块导入与工作流
V143 脚本 tools/localization/search_string.py · 文档或测试，检查人工 CLI、模块导入与工作流
V144 脚本 tools/realsr_runtime/generate_catalog.py · 文档或测试，检查人工 CLI、模块导入与工作流
V145 脚本 tools/search_packages/live_verify.mjs · 文档或测试，检查人工 CLI、模块导入与工作流
V146 脚本 tools/shell_identity_launcher/push_android.bat · 零，检查人工 CLI、模块导入与工作流
V147 脚本 tools/shower/build_server.bat · 文档或测试，检查人工 CLI、模块导入与工作流
V148 脚本 tools/shower/kill_shower_server.bat · 测试，检查人工 CLI、模块导入与工作流
V149 脚本 tools/webtoapp/configure_build.py · 文档或测试，检查人工 CLI、模块导入与工作流
V150 空叶目录 apps/android/src/flutterFoundation/java/com/kiyori/embedding · 本机现场，核对 sourceSets 和使用者
V151 空叶目录 apps/android/src/main/java/com/ai/assistance/operit/core/tools/javascript · 本机现场，核对 sourceSets 和使用者
V152 空叶目录 apps/android/src/main/java/com/ai/assistance/operit/ui/features/chat/components/lazy · 本机现场，核对 sourceSets 和使用者
V153 空叶目录 apps/android/src/main/java/com/ai/assistance/operit/util/stream · 本机现场，核对 sourceSets 和使用者
V154 空叶目录 apps/android/src/main/java/com/kiyori/app/ai/engines · 本机现场，核对 sourceSets 和使用者
V155 空叶目录 apps/android/src/main/java/com/kiyori/app/ai/weather · 本机现场，核对 sourceSets 和使用者
V156 空叶目录 apps/android/src/main/java/com/kiyori/platform/accounts/google · 本机现场，核对 sourceSets 和使用者
V157 空叶目录 apps/android/src/main/java/com/kiyori/platform/accounts/web · 本机现场，核对 sourceSets 和使用者
V158 空叶目录 apps/android/src/test/java/com/ai/assistance/operit/core/tools/javascript · 本机现场，核对 sourceSets 和使用者
V159 空叶目录 apps/android/src/test/java/com/ai/assistance/operit/data/mcp · 本机现场，核对 sourceSets 和使用者
V160 空叶目录 apps/android/src/test/java/com/ai/assistance/operit/integrations/http · 本机现场，核对 sourceSets 和使用者
V161 空叶目录 apps/android/src/test/java/com/ai/assistance/operit/util · 本机现场，核对 sourceSets 和使用者
V162 空叶目录 apps/android/src/test/java/com/kiyori/app/ai/engines · 本机现场，核对 sourceSets 和使用者
V163 空叶目录 apps/android/src/test/java/com/kiyori/app/ai/weather · 本机现场，核对 sourceSets 和使用者
V164 空叶目录 apps/android/src/test/java/com/kiyori/feature/chat/util · 本机现场，核对 sourceSets 和使用者
V165 空叶目录 apps/android/src/test/java/com/kiyori/feature/toolbox/screens/anima · 本机现场，核对 sourceSets 和使用者
V166 空叶目录 apps/android/src/test/java/com/kiyori/integration/anima · 本机现场，核对 sourceSets 和使用者
V167 空叶目录 apps/android/src/test/java/com/kiyori/platform/accounts/github · 本机现场，核对 sourceSets 和使用者
V168 空叶目录 apps/android/src/test/java/com/kiyori/platform/accounts/google · 本机现场，核对 sourceSets 和使用者
V169 空叶目录 apps/android/src/test/java/com/kiyori/platform/util/ripgrep · 本机现场，核对 sourceSets 和使用者
V170 空叶目录 apps/android/src/test/java/com/kiyori/ui/markdown · 本机现场，核对 sourceSets 和使用者
V171 空叶目录 apps/antigravity-runtime/src/main/res/drawable · 本机现场，核对 sourceSets 和使用者
V172 空叶目录 tools/hotbuild · 本机现场，核对 sourceSets 和使用者
V173 模型夹具 test/internal-cuda-add.onnx · 101 B，rg 未见直接消费者，核对根路径及测试发现
V174 脚本工厂 K/feature/token/webview/JsScripts.kt:45 · 无显式调用，架构台账跟踪，先处置日志与固定凭据风险
```

### KEEP_COMPAT 必须保留兼容 531

```text
K001 class K/runtime/engines/codex/ManagedCodexLogin.kt:57 CodexManagedLoginChallenge · 白名单
K002 object libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdInspector.kt:33 MmdInspector · 库公开接口与绑定边界
K003 object libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNImageProcess.kt:10 MNNImageProcess · 库公开接口与绑定边界
K004 Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:1559 PreviewUp · 来源锁
K005 Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:1578 PreviewDown · 来源锁
K006 Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:1602 PreviewEmpty · 来源锁
K007 Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:1617 PreviewSampling · 来源锁
K008 object libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt:141 VideoClipEncodeNode · 来源锁
K009 object libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt:220 VideoFirstFrameNode · 来源锁
K010 object libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt:315 VideoSampleSplitNode · 来源锁
K011 object libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/VideoSplitNodes.kt:386 VideoVaeDecodeNode · 来源锁
K012 Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/Studio.kt:78 ScreenTitle · 来源锁
K013 Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/StudioControls.kt:112 StudioTonalButton · 来源锁
K014 Composable libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/StudioControls.kt:146 dangerTextColors · 来源锁
K015 Composable libraries/reader/app/src/main/java/io/legado/app/core/ui/morph/BookMorphState.kt:303 rememberBookMorphState · 来源锁
K016 class libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/UnavailableMangaModelGateways.kt:37 UnavailableMangaInpaintModelGateway · 来源锁
K017 class libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/engine/UnavailableMangaModelGateways.kt:51 UnavailableMangaVisionModelGateway · 来源锁
K018 object libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/selection/ReaderSelectionCoordinates.kt:13 ReaderSelectionCoordinateMapper · 来源锁
K019 Composable libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt:1200 AiChatEffectHandler · 来源锁
K020 Composable libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoMetadataSections.kt:844 BookInfoKnowledge · 来源锁
K021 Composable libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoMetadataSections.kt:924 BookInfoEvents · 来源锁
K022 Composable libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/SystemMenuPage.kt:651 TinyColorSwatch · 来源锁
K023 interface libraries/reader/app/src/main/java/io/legado/app/ui/book/readRecord/ReadRecordOverviewViewModel.kt:109 ReadRecordOverviewEffect · 来源锁
K024 class libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/rule/TxtTocRuleContract.kt:62 TxtTocRuleRenderState · 来源锁
K025 interface libraries/reader/app/src/main/java/io/legado/app/ui/config/downloadCacheConfig/DownloadCacheConfigContract.kt:35 DownloadCacheConfigEffect · 来源锁
K026 class libraries/reader/app/src/main/java/io/legado/app/ui/dict/rule/DictRuleContract.kt:70 DictRuleRenderState · 来源锁
K027 class libraries/reader/app/src/main/java/io/legado/app/ui/highlightTagRule/HighlightTagRuleContract.kt:65 HighlightTagRuleRenderState · 来源锁
K028 interface libraries/reader/app/src/main/java/io/legado/app/ui/tagGroupRule/TagGroupRuleContract.kt:59 TagGroupRuleEffect · 来源锁
K029 class libraries/reader/app/src/main/java/io/legado/app/ui/tagGroupRule/TagGroupRuleContract.kt:61 TagGroupRuleRenderState · 来源锁
K030 Composable libraries/reader/app/src/main/java/io/legado/app/ui/theme/AdaptivePadding.kt:36 adaptiveVerticalPadding · 来源锁
K031 Composable libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeColorSchemeOverride.kt:181 animateColorSchemeAsState · 来源锁
K032 Composable libraries/reader/app/src/main/java/io/legado/app/ui/util/MiuixUtils.kt:101 AdaptiveTopAppBar · 来源锁
K033 Composable libraries/reader/app/src/main/java/io/legado/app/ui/util/MiuixUtils.kt:150 BlurredBar · 来源锁
K034 Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/checkBox/AppCheckbox.kt:48 AppTriStateCheckbox · 来源锁
K035 class libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/filePicker/FilePickerSheet.kt:16 FilePickerSheetMode · 来源锁
K036 Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/lazylist/LazyList.kt:27 ScrollbarLazyColumn · 来源锁
K037 Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/menuItem/RoundDropdownMenu.kt:124 RoundDropdownMenuLazy · 来源锁
K038 Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/privacy/PrivateLockedContent.kt:234 PrivateMaskTextLines · 来源锁
K039 Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/reader/ReaderMenuPrimitives.kt:84 DefaultReaderMenuTopSurface · 来源锁
K040 Composable libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/reader/ReaderMenuPrimitives.kt:92 DefaultReaderMenuBottomSurface · 来源锁
K041 class libraries/reader/app/src/main/java/io/legado/app/utils/ActivityResultContracts.kt:58 StartActivityContract · 来源锁
K042 class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/crypto/SecureMemory.kt:211 SensitiveData · 来源锁
K043 class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/plugin/PluginModels.kt:575 PluginPayload · 白名单
K044 class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/AiConfig.kt:393 AiSettings · 白名单
K045 class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/AiConfig.kt:406 LrcTask · 白名单
K046 class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/WebApp.kt:137 AnnouncementTriggerMode · 白名单
K047 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/MaterialIconRef.kt:40 MaterialIconBadge · 来源锁
K048 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/MaterialIconRef.kt:54 MaterialIconBadgeRound · 来源锁
K049 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/MaterialIconRef.kt:93 MaterialIconGlyph · 来源锁
K050 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/PreviewPane.kt:132 PreviewTab · 来源锁
K051 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:42 StaggeredAnimatedItem · 来源锁
K052 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:72 breathingFloat · 来源锁
K053 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:93 AnimatedDialogContent · 来源锁
K054 class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:184 RippleAnimState · 来源锁
K055 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/animation/AnimationUtils.kt:189 rememberRippleAnimatable · 来源锁
K056 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/BgmSelector.kt:620 SelectedBgmItem · 来源锁
K057 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:180 EmptyStatePlaceholder · 来源锁
K058 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:197 LoadingPlaceholder · 来源锁
K059 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:205 ErrorPlaceholder · 来源锁
K060 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:220 CardContent · 来源锁
K061 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:231 CardContentWithSpacing · 来源锁
K062 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/CommonUIComponents.kt:326 WarningCard · 来源锁
K063 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/LanguageSelector.kt:509 LanguageSettingsCard · 来源锁
K064 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/Shimmer.kt:104 PostCardSkeletonList · 来源锁
K065 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/VirtualNavigationBar.kt:158 FloatingVirtualNavigationBar · 来源锁
K066 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaControls.kt:265 WtaCheckbox · 来源锁
K067 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaPreviews.kt:39 WtaSettingsPreview · 来源锁
K068 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AboutScreen.kt:2413 otherProjectsLoading · 来源锁
K069 class libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/common/CreateScreenState.kt:3 CreateScreenSection · 来源锁
K070 Composable libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewSplashOverlay.kt:228 ActivationDialog · 来源锁
K071 适配 libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:61 GenerationLogScreen · tools/nightmare_mobile/ui_adaptation.py:659 注入日志页
K072 适配 libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppRuntime.kt:63 WebToAppCompatActivity · tools/webtoapp/integration.py:132 注入别名
K073 适配 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/PermissionConfigScreen.kt:214 PermissionConfigScreen · 上游镜像，保持原文
K074 drawable libraries/reader/app/src/main/res/drawable/bg_chapter_item_divider.xml · 阅读来源与动态资源，保留
K075 drawable libraries/reader/app/src/main/res/drawable/bg_edit.xml · 阅读来源与动态资源，保留
K076 drawable libraries/reader/app/src/main/res/drawable/bg_find_book_group.xml · 阅读来源与动态资源，保留
K077 drawable libraries/reader/app/src/main/res/drawable/bg_gradient_black.xml · 阅读来源与动态资源，保留
K078 drawable libraries/reader/app/src/main/res/drawable/bg_gradient_mask.xml · 阅读来源与动态资源，保留
K079 drawable libraries/reader/app/src/main/res/drawable/bg_gradient_mask_land.xml · 阅读来源与动态资源，保留
K080 drawable libraries/reader/app/src/main/res/drawable/bg_img_border.xml · 阅读来源与动态资源，保留
K081 drawable libraries/reader/app/src/main/res/drawable/bg_item_focused_on_tv.xml · 阅读来源与动态资源，保留
K082 drawable libraries/reader/app/src/main/res/drawable/bg_pause_anim.xml · 阅读来源与动态资源，保留
K083 drawable libraries/reader/app/src/main/res/drawable/bg_play_anim.xml · 阅读来源与动态资源，保留
K084 drawable libraries/reader/app/src/main/res/drawable/bg_prefs_color.xml · 阅读来源与动态资源，保留
K085 drawable libraries/reader/app/src/main/res/drawable/bg_searchview.xml · 阅读来源与动态资源，保留
K086 drawable libraries/reader/app/src/main/res/drawable/bg_shadow_bottom.xml · 阅读来源与动态资源，保留
K087 drawable libraries/reader/app/src/main/res/drawable/bg_shadow_bottom_night.xml · 阅读来源与动态资源，保留
K088 drawable libraries/reader/app/src/main/res/drawable/bg_shadow_top.xml · 阅读来源与动态资源，保留
K089 drawable libraries/reader/app/src/main/res/drawable/bg_shadow_top_night.xml · 阅读来源与动态资源，保留
K090 drawable libraries/reader/app/src/main/res/drawable/bg_surface_variant.xml · 阅读来源与动态资源，保留
K091 drawable libraries/reader/app/src/main/res/drawable/bg_textfield_search.xml · 阅读来源与动态资源，保留
K092 drawable libraries/reader/app/src/main/res/drawable/font_bold.xml · 阅读来源与动态资源，保留
K093 drawable libraries/reader/app/src/main/res/drawable/font_style.xml · 阅读来源与动态资源，保留
K094 drawable libraries/reader/app/src/main/res/drawable/ic_add_online.xml · 阅读来源与动态资源，保留
K095 drawable libraries/reader/app/src/main/res/drawable/ic_align_center.xml · 阅读来源与动态资源，保留
K096 drawable libraries/reader/app/src/main/res/drawable/ic_align_left.xml · 阅读来源与动态资源，保留
K097 drawable libraries/reader/app/src/main/res/drawable/ic_arrange.xml · 阅读来源与动态资源，保留
K098 drawable libraries/reader/app/src/main/res/drawable/ic_arrow_back.xml · 阅读来源与动态资源，保留
K099 drawable libraries/reader/app/src/main/res/drawable/ic_arrow_down.xml · 阅读来源与动态资源，保留
K100 drawable libraries/reader/app/src/main/res/drawable/ic_arrow_drop_down.xml · 阅读来源与动态资源，保留
K101 drawable libraries/reader/app/src/main/res/drawable/ic_arrow_drop_up.xml · 阅读来源与动态资源，保留
K102 drawable libraries/reader/app/src/main/res/drawable/ic_arrow_right.xml · 阅读来源与动态资源，保留
K103 drawable libraries/reader/app/src/main/res/drawable/ic_arrow_up.xml · 阅读来源与动态资源，保留
K104 drawable libraries/reader/app/src/main/res/drawable/ic_auto_page.xml · 阅读来源与动态资源，保留
K105 drawable libraries/reader/app/src/main/res/drawable/ic_backup.xml · 阅读来源与动态资源，保留
K106 drawable libraries/reader/app/src/main/res/drawable/ic_baseline_close.xml · 阅读来源与动态资源，保留
K107 drawable libraries/reader/app/src/main/res/drawable/ic_baseline_sort_24.xml · 阅读来源与动态资源，保留
K108 drawable libraries/reader/app/src/main/res/drawable/ic_book_last.xml · 阅读来源与动态资源，保留
K109 drawable libraries/reader/app/src/main/res/drawable/ic_bottom_books.xml · 阅读来源与动态资源，保留
K110 drawable libraries/reader/app/src/main/res/drawable/ic_bottom_explore.xml · 阅读来源与动态资源，保留
K111 drawable libraries/reader/app/src/main/res/drawable/ic_bottom_person.xml · 阅读来源与动态资源，保留
K112 drawable libraries/reader/app/src/main/res/drawable/ic_bottom_rss_feed.xml · 阅读来源与动态资源，保留
K113 drawable libraries/reader/app/src/main/res/drawable/ic_brightness_auto.xml · 阅读来源与动态资源，保留
K114 drawable libraries/reader/app/src/main/res/drawable/ic_bubble_chart.xml · 阅读来源与动态资源，保留
K115 drawable libraries/reader/app/src/main/res/drawable/ic_bug_report.xml · 阅读来源与动态资源，保留
K116 drawable libraries/reader/app/src/main/res/drawable/ic_cfg_donate.xml · 阅读来源与动态资源，保留
K117 drawable libraries/reader/app/src/main/res/drawable/ic_cfg_replace_enable.xml · 阅读来源与动态资源，保留
K118 drawable libraries/reader/app/src/main/res/drawable/ic_change_source.xml · 阅读来源与动态资源，保留
K119 drawable libraries/reader/app/src/main/res/drawable/ic_chapter.xml · 阅读来源与动态资源，保留
K120 drawable libraries/reader/app/src/main/res/drawable/ic_chapter_list.xml · 阅读来源与动态资源，保留
K121 drawable libraries/reader/app/src/main/res/drawable/ic_check_source.xml · 阅读来源与动态资源，保留
K122 drawable libraries/reader/app/src/main/res/drawable/ic_cn_convert.xml · 阅读来源与动态资源，保留
K123 drawable libraries/reader/app/src/main/res/drawable/ic_code.xml · 阅读来源与动态资源，保留
K124 drawable libraries/reader/app/src/main/res/drawable/ic_create_folder_outline.xml · 阅读来源与动态资源，保留
K125 drawable libraries/reader/app/src/main/res/drawable/ic_cursor_left.xml · 阅读来源与动态资源，保留
K126 drawable libraries/reader/app/src/main/res/drawable/ic_cursor_right.xml · 阅读来源与动态资源，保留
K127 drawable libraries/reader/app/src/main/res/drawable/ic_custom_text.xml · 阅读来源与动态资源，保留
K128 drawable libraries/reader/app/src/main/res/drawable/ic_daytime.xml · 阅读来源与动态资源，保留
K129 drawable libraries/reader/app/src/main/res/drawable/ic_dottedline.xml · 阅读来源与动态资源，保留
K130 drawable libraries/reader/app/src/main/res/drawable/ic_drag_handle.xml · 阅读来源与动态资源，保留
K131 drawable libraries/reader/app/src/main/res/drawable/ic_exchange.xml · 阅读来源与动态资源，保留
K132 drawable libraries/reader/app/src/main/res/drawable/ic_exchange_order.xml · 阅读来源与动态资源，保留
K133 drawable libraries/reader/app/src/main/res/drawable/ic_expand_more.xml · 阅读来源与动态资源，保留
K134 drawable libraries/reader/app/src/main/res/drawable/ic_fast_forward.xml · 阅读来源与动态资源，保留
K135 drawable libraries/reader/app/src/main/res/drawable/ic_fast_rewind.xml · 阅读来源与动态资源，保留
K136 drawable libraries/reader/app/src/main/res/drawable/ic_file.xml · 阅读来源与动态资源，保留
K137 drawable libraries/reader/app/src/main/res/drawable/ic_fill_colors.xml · 阅读来源与动态资源，保留
K138 drawable libraries/reader/app/src/main/res/drawable/ic_filter.xml · 阅读来源与动态资源，保留
K139 drawable libraries/reader/app/src/main/res/drawable/ic_find_replace.xml · 阅读来源与动态资源，保留
K140 drawable libraries/reader/app/src/main/res/drawable/ic_folder.xml · 阅读来源与动态资源，保留
K141 drawable libraries/reader/app/src/main/res/drawable/ic_folder_open.xml · 阅读来源与动态资源，保留
K142 drawable libraries/reader/app/src/main/res/drawable/ic_format_italic.xml · 阅读来源与动态资源，保留
K143 drawable libraries/reader/app/src/main/res/drawable/ic_fullscreen.xml · 阅读来源与动态资源，保留
K144 drawable libraries/reader/app/src/main/res/drawable/ic_github.xml · 阅读来源与动态资源，保留
K145 drawable libraries/reader/app/src/main/res/drawable/ic_groups_fill.xml · 阅读来源与动态资源，保留
K146 drawable libraries/reader/app/src/main/res/drawable/ic_header.xml · 阅读来源与动态资源，保留
K147 drawable libraries/reader/app/src/main/res/drawable/ic_help.xml · 阅读来源与动态资源，保留
K148 drawable libraries/reader/app/src/main/res/drawable/ic_image.xml · 阅读来源与动态资源，保留
K149 drawable libraries/reader/app/src/main/res/drawable/ic_import.xml · 阅读来源与动态资源，保留
K150 drawable libraries/reader/app/src/main/res/drawable/ic_interface_setting.xml · 阅读来源与动态资源，保留
K151 drawable libraries/reader/app/src/main/res/drawable/ic_locate.xml · 阅读来源与动态资源，保留
K152 drawable libraries/reader/app/src/main/res/drawable/ic_lock_outline.xml · 阅读来源与动态资源，保留
K153 drawable libraries/reader/app/src/main/res/drawable/ic_menu.xml · 阅读来源与动态资源，保留
K154 drawable libraries/reader/app/src/main/res/drawable/ic_menu_open.xml · 阅读来源与动态资源，保留
K155 drawable libraries/reader/app/src/main/res/drawable/ic_more_vert.xml · 阅读来源与动态资源，保留
K156 drawable libraries/reader/app/src/main/res/drawable/ic_next.xml · 阅读来源与动态资源，保留
K157 drawable libraries/reader/app/src/main/res/drawable/ic_outline_cloud_24.xml · 阅读来源与动态资源，保留
K158 drawable libraries/reader/app/src/main/res/drawable/ic_padding.xml · 阅读来源与动态资源，保留
K159 drawable libraries/reader/app/src/main/res/drawable/ic_palette.xml · 阅读来源与动态资源，保留
K160 drawable libraries/reader/app/src/main/res/drawable/ic_praise_filled.xml · 阅读来源与动态资源，保留
K161 drawable libraries/reader/app/src/main/res/drawable/ic_previous.xml · 阅读来源与动态资源，保留
K162 drawable libraries/reader/app/src/main/res/drawable/ic_read_aloud.xml · 阅读来源与动态资源，保留
K163 drawable libraries/reader/app/src/main/res/drawable/ic_refresh.xml · 阅读来源与动态资源，保留
K164 drawable libraries/reader/app/src/main/res/drawable/ic_restore.xml · 阅读来源与动态资源，保留
K165 drawable libraries/reader/app/src/main/res/drawable/ic_return.xml · 阅读来源与动态资源，保留
K166 drawable libraries/reader/app/src/main/res/drawable/ic_scan.xml · 阅读来源与动态资源，保留
K167 drawable libraries/reader/app/src/main/res/drawable/ic_scoring.xml · 阅读来源与动态资源，保留
K168 drawable libraries/reader/app/src/main/res/drawable/ic_screen.xml · 阅读来源与动态资源，保留
K169 drawable libraries/reader/app/src/main/res/drawable/ic_search.xml · 阅读来源与动态资源，保留
K170 drawable libraries/reader/app/src/main/res/drawable/ic_segment.xml · 阅读来源与动态资源，保留
K171 drawable libraries/reader/app/src/main/res/drawable/ic_select_all.xml · 阅读来源与动态资源，保留
K172 drawable libraries/reader/app/src/main/res/drawable/ic_select_from.xml · 阅读来源与动态资源，保留
K173 drawable libraries/reader/app/src/main/res/drawable/ic_select_invert.xml · 阅读来源与动态资源，保留
K174 drawable libraries/reader/app/src/main/res/drawable/ic_shadow.xml · 阅读来源与动态资源，保留
K175 drawable libraries/reader/app/src/main/res/drawable/ic_share.xml · 阅读来源与动态资源，保留
K176 drawable libraries/reader/app/src/main/res/drawable/ic_share_layout.xml · 阅读来源与动态资源，保留
K177 drawable libraries/reader/app/src/main/res/drawable/ic_shortcut_books.xml · 阅读来源与动态资源，保留
K178 drawable libraries/reader/app/src/main/res/drawable/ic_shortcut_read_aloud.xml · 阅读来源与动态资源，保留
K179 drawable libraries/reader/app/src/main/res/drawable/ic_shortcut_recent.xml · 阅读来源与动态资源，保留
K180 drawable libraries/reader/app/src/main/res/drawable/ic_sort.xml · 阅读来源与动态资源，保留
K181 drawable libraries/reader/app/src/main/res/drawable/ic_speed.xml · 阅读来源与动态资源，保留
K182 drawable libraries/reader/app/src/main/res/drawable/ic_star.xml · 阅读来源与动态资源，保留
K183 drawable libraries/reader/app/src/main/res/drawable/ic_star_border.xml · 阅读来源与动态资源，保留
K184 drawable libraries/reader/app/src/main/res/drawable/ic_star_fill.xml · 阅读来源与动态资源，保留
K185 drawable libraries/reader/app/src/main/res/drawable/ic_storage_black_24dp.xml · 阅读来源与动态资源，保留
K186 drawable libraries/reader/app/src/main/res/drawable/ic_swap_horiz.xml · 阅读来源与动态资源，保留
K187 drawable libraries/reader/app/src/main/res/drawable/ic_text_weight_0.xml · 阅读来源与动态资源，保留
K188 drawable libraries/reader/app/src/main/res/drawable/ic_text_weight_1.xml · 阅读来源与动态资源，保留
K189 drawable libraries/reader/app/src/main/res/drawable/ic_text_weight_2.xml · 阅读来源与动态资源，保留
K190 drawable libraries/reader/app/src/main/res/drawable/ic_timer_black_24dp.xml · 阅读来源与动态资源，保留
K191 drawable libraries/reader/app/src/main/res/drawable/ic_title_font.xml · 阅读来源与动态资源，保留
K192 drawable libraries/reader/app/src/main/res/drawable/ic_underline.xml · 阅读来源与动态资源，保留
K193 drawable libraries/reader/app/src/main/res/drawable/ic_update.xml · 阅读来源与动态资源，保留
K194 drawable libraries/reader/app/src/main/res/drawable/ic_view_quilt.xml · 阅读来源与动态资源，保留
K195 drawable libraries/reader/app/src/main/res/drawable/ic_visibility_off.xml · 阅读来源与动态资源，保留
K196 drawable libraries/reader/app/src/main/res/drawable/ic_visibility_on.xml · 阅读来源与动态资源，保留
K197 drawable libraries/reader/app/src/main/res/drawable/image_legado.png · 阅读来源与动态资源，保留
K198 drawable libraries/reader/app/src/main/res/drawable/image_rss.jpg · 阅读来源与动态资源，保留
K199 drawable libraries/reader/app/src/main/res/drawable/left_fade.xml · 阅读来源与动态资源，保留
K200 drawable libraries/reader/app/src/main/res/drawable/legado_md3_ic_brightness.xml · 阅读来源与动态资源，保留
K201 drawable libraries/reader/app/src/main/res/drawable/recyclerview_divider_horizontal.xml · 阅读来源与动态资源，保留
K202 drawable libraries/reader/app/src/main/res/drawable/recyclerview_divider_vertical.xml · 阅读来源与动态资源，保留
K203 drawable libraries/reader/app/src/main/res/drawable/rounded_rect.xml · 阅读来源与动态资源，保留
K204 drawable libraries/reader/app/src/main/res/drawable/rounded_top_corners.xml · 阅读来源与动态资源，保留
K205 drawable libraries/reader/app/src/main/res/drawable/selector_common_bg.xml · 阅读来源与动态资源，保留
K206 drawable libraries/reader/app/src/main/res/drawable/selector_fillet_btn_bg.xml · 阅读来源与动态资源，保留
K207 drawable libraries/reader/app/src/main/res/drawable/selector_tv_black.xml · 阅读来源与动态资源，保留
K208 drawable libraries/reader/app/src/main/res/drawable/shape_card_view.xml · 阅读来源与动态资源，保留
K209 drawable libraries/reader/app/src/main/res/drawable/shape_circle.xml · 阅读来源与动态资源，保留
K210 drawable libraries/reader/app/src/main/res/drawable/shape_fillet_btn_press.xml · 阅读来源与动态资源，保留
K211 drawable libraries/reader/app/src/main/res/drawable/shape_pop_checkaddshelf_bg.xml · 阅读来源与动态资源，保留
K212 drawable libraries/reader/app/src/main/res/drawable/shape_radius_10dp.xml · 阅读来源与动态资源，保留
K213 drawable libraries/reader/app/src/main/res/drawable/shape_radius_1dp.xml · 阅读来源与动态资源，保留
K214 drawable libraries/reader/app/src/main/res/drawable/shape_space_divider.xml · 阅读来源与动态资源，保留
K215 drawable libraries/reader/app/src/main/res/drawable/shape_text_cursor.xml · 阅读来源与动态资源，保留
K216 drawable libraries/reader/app/src/main/res/drawable/shape_translucent_card.xml · 阅读来源与动态资源，保留
K217 drawable libraries/reader/app/src/main/res/drawable/tab_right_fade.xml · 阅读来源与动态资源，保留
K218 layout libraries/reader/app/src/main/res/layout/activity_file_manage.xml · 阅读来源与动态资源，保留
K219 layout libraries/reader/app/src/main/res/layout/activity_qrcode_capture.xml · 阅读来源与动态资源，保留
K220 layout libraries/reader/app/src/main/res/layout/activity_translucence.xml · 阅读来源与动态资源，保留
K221 layout libraries/reader/app/src/main/res/layout/dialog_custom_group.xml · 阅读来源与动态资源，保留
K222 layout libraries/reader/app/src/main/res/layout/dialog_wait.xml · 阅读来源与动态资源，保留
K223 layout libraries/reader/app/src/main/res/layout/item_1line_text.xml · 阅读来源与动态资源，保留
K224 layout libraries/reader/app/src/main/res/layout/item_change_source.xml · 阅读来源与动态资源，保留
K225 layout libraries/reader/app/src/main/res/layout/item_file.xml · 阅读来源与动态资源，保留
K226 layout libraries/reader/app/src/main/res/layout/item_icon_preference.xml · 阅读来源与动态资源，保留
K227 layout libraries/reader/app/src/main/res/layout/item_path_picker.xml · 阅读来源与动态资源，保留
K228 layout libraries/reader/app/src/main/res/layout/item_source_import.xml · 阅读来源与动态资源，保留
K229 layout libraries/reader/app/src/main/res/layout/item_text.xml · 阅读来源与动态资源，保留
K230 layout libraries/reader/app/src/main/res/layout/popup_action.xml · 阅读来源与动态资源，保留
K231 layout libraries/reader/app/src/main/res/layout/view_detail_seek_bar.xml · 阅读来源与动态资源，保留
K232 layout libraries/reader/app/src/main/res/layout/view_load_more.xml · 阅读来源与动态资源，保留
K233 layout libraries/reader/app/src/main/res/layout/view_navigation_badge.xml · 阅读来源与动态资源，保留
K234 layout libraries/reader/app/src/main/res/layout/view_simple_counter.xml · 阅读来源与动态资源，保留
K235 layout libraries/reader/app/src/main/res/layout/view_toast.xml · 阅读来源与动态资源，保留
K236 xml libraries/reader/app/src/main/res/xml/about.xml · 阅读来源与动态资源，保留
K237 xml libraries/reader/app/src/main/res/xml/legado_md3_network_security_config.xml · 阅读来源与动态资源，保留
K238 xml libraries/reader/app/src/main/res/xml/pref_config_aloud.xml · 阅读来源与动态资源，保留
K239 xml libraries/reader/app/src/main/res/xml/pref_config_backup.xml · 阅读来源与动态资源，保留
K240 xml libraries/reader/app/src/main/res/xml/pref_config_cover.xml · 阅读来源与动态资源，保留
K241 xml libraries/reader/app/src/main/res/xml/pref_config_other.xml · 阅读来源与动态资源，保留
K242 xml libraries/reader/app/src/main/res/xml/pref_config_read.xml · 阅读来源与动态资源，保留
K243 xml libraries/reader/app/src/main/res/xml/pref_config_theme.xml · 阅读来源与动态资源，保留
K244 xml libraries/reader/app/src/main/res/xml/pref_main.xml · 阅读来源与动态资源，保留
K245 assets apps/android/src/main/assets/emoji/angry/angry_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K246 assets apps/android/src/main/assets/emoji/angry/angry_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K247 assets apps/android/src/main/assets/emoji/angry/angry_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K248 assets apps/android/src/main/assets/emoji/angry/angry_4.gif · CustomEmojiRepository.kt:299,309,324 枚举
K249 assets apps/android/src/main/assets/emoji/angry/angry_5.webp · CustomEmojiRepository.kt:299,309,324 枚举
K250 assets apps/android/src/main/assets/emoji/angry/angry_6.gif · CustomEmojiRepository.kt:299,309,324 枚举
K251 assets apps/android/src/main/assets/emoji/confused/confused_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K252 assets apps/android/src/main/assets/emoji/confused/confused_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K253 assets apps/android/src/main/assets/emoji/confused/confused_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K254 assets apps/android/src/main/assets/emoji/confused/confused_4.webp · CustomEmojiRepository.kt:299,309,324 枚举
K255 assets apps/android/src/main/assets/emoji/confused/confused_5.png · CustomEmojiRepository.kt:299,309,324 枚举
K256 assets apps/android/src/main/assets/emoji/confused/confused_6.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K257 assets apps/android/src/main/assets/emoji/confused/confused_7.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K258 assets apps/android/src/main/assets/emoji/crying/crying_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K259 assets apps/android/src/main/assets/emoji/crying/crying_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K260 assets apps/android/src/main/assets/emoji/crying/crying_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K261 assets apps/android/src/main/assets/emoji/crying/crying_4.webp · CustomEmojiRepository.kt:299,309,324 枚举
K262 assets apps/android/src/main/assets/emoji/crying/crying_5.webp · CustomEmojiRepository.kt:299,309,324 枚举
K263 assets apps/android/src/main/assets/emoji/crying/crying_6.png · CustomEmojiRepository.kt:299,309,324 枚举
K264 assets apps/android/src/main/assets/emoji/happy/happy_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K265 assets apps/android/src/main/assets/emoji/happy/happy_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K266 assets apps/android/src/main/assets/emoji/happy/happy_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K267 assets apps/android/src/main/assets/emoji/happy/happy_4.webp · CustomEmojiRepository.kt:299,309,324 枚举
K268 assets apps/android/src/main/assets/emoji/happy/happy_5.webp · CustomEmojiRepository.kt:299,309,324 枚举
K269 assets apps/android/src/main/assets/emoji/like_you/like_you_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K270 assets apps/android/src/main/assets/emoji/like_you/like_you_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K271 assets apps/android/src/main/assets/emoji/like_you/like_you_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K272 assets apps/android/src/main/assets/emoji/like_you/like_you_4.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K273 assets apps/android/src/main/assets/emoji/like_you/like_you_5.webp · CustomEmojiRepository.kt:299,309,324 枚举
K274 assets apps/android/src/main/assets/emoji/like_you/like_you_6.gif · CustomEmojiRepository.kt:299,309,324 枚举
K275 assets apps/android/src/main/assets/emoji/miss_you/miss_you_1.webp · CustomEmojiRepository.kt:299,309,324 枚举
K276 assets apps/android/src/main/assets/emoji/miss_you/miss_you_2.webp · CustomEmojiRepository.kt:299,309,324 枚举
K277 assets apps/android/src/main/assets/emoji/miss_you/miss_you_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K278 assets apps/android/src/main/assets/emoji/miss_you/miss_you_4.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K279 assets apps/android/src/main/assets/emoji/miss_you/miss_you_5.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K280 assets apps/android/src/main/assets/emoji/miss_you/miss_you_6.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K281 assets apps/android/src/main/assets/emoji/sad/sad_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K282 assets apps/android/src/main/assets/emoji/sad/sad_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K283 assets apps/android/src/main/assets/emoji/sad/sad_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K284 assets apps/android/src/main/assets/emoji/sad/sad_4.webp · CustomEmojiRepository.kt:299,309,324 枚举
K285 assets apps/android/src/main/assets/emoji/sad/sad_5.gif · CustomEmojiRepository.kt:299,309,324 枚举
K286 assets apps/android/src/main/assets/emoji/sad/sad_6.gif · CustomEmojiRepository.kt:299,309,324 枚举
K287 assets apps/android/src/main/assets/emoji/speechless/speechless_1.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K288 assets apps/android/src/main/assets/emoji/speechless/speechless_2.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K289 assets apps/android/src/main/assets/emoji/speechless/speechless_3.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K290 assets apps/android/src/main/assets/emoji/speechless/speechless_4.webp · CustomEmojiRepository.kt:299,309,324 枚举
K291 assets apps/android/src/main/assets/emoji/speechless/speechless_5.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K292 assets apps/android/src/main/assets/emoji/speechless/speechless_6.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K293 assets apps/android/src/main/assets/emoji/surprised/surprised_1.webp · CustomEmojiRepository.kt:299,309,324 枚举
K294 assets apps/android/src/main/assets/emoji/surprised/surprised_2.webp · CustomEmojiRepository.kt:299,309,324 枚举
K295 assets apps/android/src/main/assets/emoji/surprised/surprised_3.gif · CustomEmojiRepository.kt:299,309,324 枚举
K296 assets apps/android/src/main/assets/emoji/surprised/surprised_4.jpg · CustomEmojiRepository.kt:299,309,324 枚举
K297 assets apps/android/src/main/assets/emoji/surprised/surprised_5.gif · CustomEmojiRepository.kt:299,309,324 枚举
K298 assets apps/android/src/main/assets/js/katex.LICENSE.txt · 许可原文
K299 assets apps/android/src/main/assets/js/terser.LICENSE · 许可原文
K300 assets apps/android/src/main/assets/licenses/commonmark.LICENSE.txt · 许可原文
K301 assets apps/android/src/main/assets/licenses/libreofficekit.MPL-2.0.txt · 许可原文
K302 assets apps/android/src/main/assets/templates/android/app/.gitignore · WorkspaceUtils.kt:758 模板目录
K303 assets apps/android/src/main/assets/templates/android/app/src/main/res/xml/backup_rules.xml · WorkspaceUtils.kt:758 模板目录
K304 assets apps/android/src/main/assets/templates/android/app/src/main/res/xml/data_extraction_rules.xml · WorkspaceUtils.kt:758 模板目录
K305 assets apps/android/src/main/assets/templates/flutter/android/.gitignore · WorkspaceUtils.kt:758 模板目录
K306 assets apps/android/src/main/assets/templates/flutter/ios/.gitignore · WorkspaceUtils.kt:758 模板目录
K307 assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/project.pbxproj · WorkspaceUtils.kt:758 模板目录
K308 assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/project.xcworkspace/contents.xcworkspacedata · WorkspaceUtils.kt:758 模板目录
K309 assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist · WorkspaceUtils.kt:758 模板目录
K310 assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/project.xcworkspace/xcshareddata/WorkspaceSettings.xcsettings · WorkspaceUtils.kt:758 模板目录
K311 assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme · WorkspaceUtils.kt:758 模板目录
K312 assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcworkspace/contents.xcworkspacedata · WorkspaceUtils.kt:758 模板目录
K313 assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist · WorkspaceUtils.kt:758 模板目录
K314 assets apps/android/src/main/assets/templates/flutter/ios/Runner.xcworkspace/xcshareddata/WorkspaceSettings.xcsettings · WorkspaceUtils.kt:758 模板目录
K315 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Contents.json · WorkspaceUtils.kt:758 模板目录
K316 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png · WorkspaceUtils.kt:758 模板目录
K317 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-20x20@1x.png · WorkspaceUtils.kt:758 模板目录
K318 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-20x20@2x.png · WorkspaceUtils.kt:758 模板目录
K319 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-20x20@3x.png · WorkspaceUtils.kt:758 模板目录
K320 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-29x29@1x.png · WorkspaceUtils.kt:758 模板目录
K321 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-29x29@2x.png · WorkspaceUtils.kt:758 模板目录
K322 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-29x29@3x.png · WorkspaceUtils.kt:758 模板目录
K323 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-40x40@1x.png · WorkspaceUtils.kt:758 模板目录
K324 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-40x40@2x.png · WorkspaceUtils.kt:758 模板目录
K325 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-40x40@3x.png · WorkspaceUtils.kt:758 模板目录
K326 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-60x60@2x.png · WorkspaceUtils.kt:758 模板目录
K327 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-60x60@3x.png · WorkspaceUtils.kt:758 模板目录
K328 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-76x76@1x.png · WorkspaceUtils.kt:758 模板目录
K329 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-76x76@2x.png · WorkspaceUtils.kt:758 模板目录
K330 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-83.5x83.5@2x.png · WorkspaceUtils.kt:758 模板目录
K331 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/LaunchImage.imageset/Contents.json · WorkspaceUtils.kt:758 模板目录
K332 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/LaunchImage.imageset/LaunchImage@2x.png · WorkspaceUtils.kt:758 模板目录
K333 assets apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/LaunchImage.imageset/LaunchImage@3x.png · WorkspaceUtils.kt:758 模板目录
K334 assets apps/android/src/main/assets/templates/flutter/lib/main.dart · WorkspaceUtils.kt:758 模板目录
K335 assets apps/android/src/main/assets/templates/flutter/linux/.gitignore · WorkspaceUtils.kt:758 模板目录
K336 assets apps/android/src/main/assets/templates/flutter/macos/.gitignore · WorkspaceUtils.kt:758 模板目录
K337 assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcodeproj/project.pbxproj · WorkspaceUtils.kt:758 模板目录
K338 assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist · WorkspaceUtils.kt:758 模板目录
K339 assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme · WorkspaceUtils.kt:758 模板目录
K340 assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcworkspace/contents.xcworkspacedata · WorkspaceUtils.kt:758 模板目录
K341 assets apps/android/src/main/assets/templates/flutter/macos/Runner.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist · WorkspaceUtils.kt:758 模板目录
K342 assets apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/Contents.json · WorkspaceUtils.kt:758 模板目录
K343 assets apps/android/src/main/assets/templates/flutter/test/widget_test.dart · WorkspaceUtils.kt:758 模板目录
K344 assets apps/android/src/main/assets/templates/flutter/windows/.gitignore · WorkspaceUtils.kt:758 模板目录
K345 assets apps/android/src/main/assets/templates/java/src/main/java/com/kiyori/app/Calculator.java · WorkspaceUtils.kt:758 模板目录
K346 assets apps/android/src/main/assets/templates/java/src/main/java/com/kiyori/app/Main.java · WorkspaceUtils.kt:758 模板目录
K347 assets apps/android/src/main/assets/templates/java/src/main/resources/application.properties · WorkspaceUtils.kt:758 模板目录
K348 assets apps/android/src/main/assets/templates/java/src/test/java/com/kiyori/app/CalculatorTest.java · WorkspaceUtils.kt:758 模板目录
K349 assets apps/android/src/main/assets/templates/shared/android-tools/aapt2-arm64-v8a · WorkspaceUtils.kt:758 模板目录
K350 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon01.bmp · Saba 原版 native 资源
K351 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon02.bmp · Saba 原版 native 资源
K352 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon03.bmp · Saba 原版 native 资源
K353 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon04.bmp · Saba 原版 native 资源
K354 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon05.bmp · Saba 原版 native 资源
K355 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon06.bmp · Saba 原版 native 资源
K356 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon07.bmp · Saba 原版 native 资源
K357 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon08.bmp · Saba 原版 native 资源
K358 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon09.bmp · Saba 原版 native 资源
K359 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/mmd/toon10.bmp · Saba 原版 native 资源
K360 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/grid.frag · Saba 原版 native 资源
K361 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/grid.vert · Saba 原版 native 资源
K362 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd.frag · Saba 原版 native 资源
K363 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd.vert · Saba 原版 native 资源
K364 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd_edge.frag · Saba 原版 native 资源
K365 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd_edge.vert · Saba 原版 native 资源
K366 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd_ground_shadow.frag · Saba 原版 native 资源
K367 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/mmd_ground_shadow.vert · Saba 原版 native 资源
K368 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/shadow_shader.frag · Saba 原版 native 资源
K369 assets libraries/mmd/src/main/assets/Saba/Viewer/resource/shader/shadow_shader.vert · Saba 原版 native 资源
K370 assets libraries/mmd/src/main/assets/mmd_common_toon/toon01.bmp · AndroidAssetSupport.cpp:127 动态拼名
K371 assets libraries/mmd/src/main/assets/mmd_common_toon/toon02.bmp · AndroidAssetSupport.cpp:127 动态拼名
K372 assets libraries/mmd/src/main/assets/mmd_common_toon/toon03.bmp · AndroidAssetSupport.cpp:127 动态拼名
K373 assets libraries/mmd/src/main/assets/mmd_common_toon/toon04.bmp · AndroidAssetSupport.cpp:127 动态拼名
K374 assets libraries/mmd/src/main/assets/mmd_common_toon/toon05.bmp · AndroidAssetSupport.cpp:127 动态拼名
K375 assets libraries/mmd/src/main/assets/mmd_common_toon/toon06.bmp · AndroidAssetSupport.cpp:127 动态拼名
K376 assets libraries/mmd/src/main/assets/mmd_common_toon/toon07.bmp · AndroidAssetSupport.cpp:127 动态拼名
K377 assets libraries/mmd/src/main/assets/mmd_common_toon/toon08.bmp · AndroidAssetSupport.cpp:127 动态拼名
K378 assets libraries/mmd/src/main/assets/mmd_common_toon/toon09.bmp · AndroidAssetSupport.cpp:127 动态拼名
K379 assets libraries/mmd/src/main/assets/mmd_common_toon/toon10.bmp · AndroidAssetSupport.cpp:127 动态拼名
K380 assets libraries/webtoapp/src/main/assets/licenses/musl.COPYRIGHT.txt · 许可原文
K381 脚本 ci/script/check_ubuntu_rootfs_asset.py · 独立终端制品校验入口
K382 脚本 ci/test/music_source_bridge.test.cjs · 测试发现或单独执行
K383 脚本 ci/test/test_accessibility_apk_audit.py · pr-check.yml:82 自动发现
K384 脚本 ci/test/test_android_coexistence.py · pr-check.yml:82 自动发现
K385 脚本 ci/test/test_android_dependencies.py · pr-check.yml:82 自动发现
K386 脚本 ci/test/test_android_history.py · pr-check.yml:82 自动发现
K387 脚本 ci/test/test_android_r8.py · pr-check.yml:82 自动发现
K388 脚本 ci/test/test_android_toolchains.py · pr-check.yml:82 自动发现
K389 脚本 ci/test/test_anima_sdk_cache.py · pr-check.yml:82 自动发现
K390 脚本 ci/test/test_anima_toolchain.py · pr-check.yml:82 自动发现
K391 脚本 ci/test/test_architecture_layout.py · pr-check.yml:82 自动发现
K392 脚本 ci/test/test_browser_page_diagnostics.py · pr-check.yml:82 自动发现
K393 脚本 ci/test/test_browser_runtime_ownership.py · pr-check.yml:82 自动发现
K394 脚本 ci/test/test_builtin_accessibility.py · pr-check.yml:82 自动发现
K395 脚本 ci/test/test_cmake_git_source.py · pr-check.yml:82 自动发现
K396 脚本 ci/test/test_compose_dsl_shapes.py · pr-check.yml:82 自动发现
K397 脚本 ci/test/test_conversation_audit_deletion.py · pr-check.yml:82 自动发现
K398 脚本 ci/test/test_conversation_audit_queries.py · pr-check.yml:82 自动发现
K399 脚本 ci/test/test_cross_environment_copy_binary_safety.py · pr-check.yml:82 自动发现
K400 脚本 ci/test/test_data_capability_ownership.py · pr-check.yml:82 自动发现
K401 脚本 ci/test/test_design_inventory_paths.py · pr-check.yml:82 自动发现
K402 脚本 ci/test/test_design_theme_contracts.py · pr-check.yml:82 自动发现
K403 脚本 ci/test/test_documentation.py · pr-check.yml:82 自动发现
K404 脚本 ci/test/test_ffmpeg_runtime.py · pr-check.yml:82 自动发现
K405 脚本 ci/test/test_formal_readiness.py · pr-check.yml:82 自动发现
K406 脚本 ci/test/test_github_forge_publish_asset_preservation.py · pr-check.yml:82 自动发现
K407 脚本 ci/test/test_gradle_jdk_selection.py · pr-check.yml:82 自动发现
K408 脚本 ci/test/test_image_link_xml.py · pr-check.yml:82 自动发现
K409 脚本 ci/test/test_localizations.py · pr-check.yml:82 自动发现
K410 脚本 ci/test/test_markdown_links.py · pr-check.yml:82 自动发现
K411 脚本 ci/test/test_message_processing_dex.py · pr-check.yml:82 自动发现
K412 脚本 ci/test/test_nightmare_adaptation.py · pr-check.yml:82 自动发现
K413 脚本 ci/test/test_normalize_lint_baseline.py · pr-check.yml:82 自动发现
K414 脚本 ci/test/test_office_native_bridge.py · pr-check.yml:82 自动发现
K415 脚本 ci/test/test_office_native_build.py · pr-check.yml:82 自动发现
K416 脚本 ci/test/test_office_native_package.py · pr-check.yml:82 自动发现
K417 脚本 ci/test/test_office_resources.py · pr-check.yml:82 自动发现
K418 脚本 ci/test/test_office_samples.py · pr-check.yml:82 自动发现
K419 脚本 ci/test/test_player_assets.py · pr-check.yml:82 自动发现
K420 脚本 ci/test/test_pr_check.py · pr-check.yml:82 自动发现
K421 脚本 ci/test/test_qnn_sdk_converter.py · pr-check.yml:82 自动发现
K422 脚本 ci/test/test_quickjs_header.py · pr-check.yml:82 自动发现
K423 脚本 ci/test/test_realsr_runtime.py · pr-check.yml:82 自动发现
K424 脚本 ci/test/test_repo_hygiene.py · pr-check.yml:82 自动发现
K425 脚本 ci/test/test_repository_inventory.py · pr-check.yml:82 自动发现
K426 脚本 ci/test/test_shell_presentation_contracts.py · pr-check.yml:82 自动发现
K427 脚本 ci/test/test_shower_build_server.py · pr-check.yml:82 自动发现
K428 脚本 ci/test/test_status_bar_appearance.py · pr-check.yml:82 自动发现
K429 脚本 ci/test/test_toolpkg_debug_paths.py · pr-check.yml:82 自动发现
K430 脚本 ci/test/test_toolpkg_sync.py · pr-check.yml:82 自动发现
K431 脚本 ci/test/test_ubuntu_apk_packaging.py · pr-check.yml:82 自动发现
K432 脚本 tools/anima/test_adapter_reference.py · 测试发现或单独执行
K433 脚本 tools/anima/test_aggregate_quality.py · 测试发现或单独执行
K434 脚本 tools/anima/test_block_reference.py · 测试发现或单独执行
K435 脚本 tools/anima/test_calibrate_dit.py · 测试发现或单独执行
K436 脚本 tools/anima/test_compare_generation.py · 测试发现或单独执行
K437 脚本 tools/anima/test_compilation_cache.py · 测试发现或单独执行
K438 脚本 tools/anima/test_dit_reference.py · 测试发现或单独执行
K439 脚本 tools/anima/test_export_calibrated_dit.py · 测试发现或单独执行
K440 脚本 tools/anima/test_export_graph_fixtures.py · 测试发现或单独执行
K441 脚本 tools/anima/test_harem_text_reference.py · 测试发现或单独执行
K442 脚本 tools/anima/test_hybrid_block.py · 测试发现或单独执行
K443 脚本 tools/anima/test_model_recipe.py · 测试发现或单独执行
K444 脚本 tools/anima/test_onnx_vae_output.py · 测试发现或单独执行
K445 脚本 tools/anima/test_output_layout_repair.py · 测试发现或单独执行
K446 脚本 tools/anima/test_package_contract.py · 测试发现或单独执行
K447 脚本 tools/anima/test_quantization_ablation.py · 测试发现或单独执行
K448 脚本 tools/anima/test_quantized_sampling.py · 测试发现或单独执行
K449 脚本 tools/anima/test_sampling_reference.py · 测试发现或单独执行
K450 脚本 tools/anima/test_split_attention.py · 测试发现或单独执行
K451 脚本 tools/anima/test_turbo_source.py · 测试发现或单独执行
K452 脚本 tools/anima/test_verify_calibrated_dit.py · 测试发现或单独执行
K453 脚本 tools/compose_dsl/java-suspend-lifecycle.test.mjs · 测试发现或单独执行
K454 脚本 tools/compose_dsl/toolpkg_api_runtime.test.mjs · 测试发现或单独执行
K455 脚本 tools/example_packages/bilibili_target.test.mjs · 测试发现或单独执行
K456 脚本 tools/example_packages/browser_development.test.mjs · 测试发现或单独执行
K457 脚本 tools/example_packages/builtin_reliability.test.mjs · 测试发现或单独执行
K458 脚本 tools/example_packages/code_runner_runners.test.mjs · 测试发现或单独执行
K459 脚本 tools/example_packages/http_bridge.test.mjs · 测试发现或单独执行
K460 脚本 tools/example_packages/linux_ssh.test.mjs · 测试发现或单独执行
K461 脚本 tools/example_packages/office_console.test.mjs · 测试发现或单独执行
K462 脚本 tools/example_packages/office_suite.test.mjs · 测试发现或单独执行
K463 脚本 tools/example_packages/qweather.test.mjs · 测试发现或单独执行
K464 脚本 tools/example_packages/railway.test.mjs · 测试发现或单独执行
K465 脚本 tools/example_packages/test_audit_packages.py · 测试发现或单独执行
K466 脚本 tools/example_packages/windows_agent_launcher.test.ps1 · 测试发现或单独执行
K467 脚本 tools/local_image_generation/native/test_build_native.py · 测试发现或单独执行
K468 脚本 tools/local_image_generation/native/test_flexible_runtime_build.py · 测试发现或单独执行
K469 脚本 tools/local_image_generation/qnn/test_constant_free_model.py · 测试发现或单独执行
K470 脚本 tools/local_image_generation/qnn/test_device_attention_probe.py · 测试发现或单独执行
K471 脚本 tools/local_image_generation/qnn/test_export_global_block.py · 测试发现或单独执行
K472 脚本 tools/local_image_generation/qnn/test_flexible_canvas.py · 测试发现或单独执行
K473 脚本 tools/local_image_generation/qnn/test_flexible_package_contract.py · 测试发现或单独执行
K474 脚本 tools/local_image_generation/qnn/test_fp16_math.py · 测试发现或单独执行
K475 脚本 tools/local_image_generation/qnn/test_grouped_query_reindex.py · 测试发现或单独执行
K476 脚本 tools/local_image_generation/qnn/test_half_bmm_reference.py · 测试发现或单独执行
K477 脚本 tools/local_image_generation/qnn/test_hexagon_inputs.py · 测试发现或单独执行
K478 脚本 tools/local_image_generation/qnn/test_vae_local_boundary.py · 测试发现或单独执行
K479 脚本 tools/mihomo_runtime/test_tun_handoff.py · 测试发现或单独执行
K480 脚本 tools/nightmare_mobile/test_audit_apk.py · 测试发现或单独执行
K481 脚本 tools/nightmare_mobile/test_native_build.py · 测试发现或单独执行
K482 脚本 tools/nightmare_mobile/test_package_anima.py · 测试发现或单独执行
K483 空叶目录 apps/android/src/compatibility/aidl/android/view/accessibility · 稳定来源集
K484 空叶目录 apps/android/src/compatibility/aidl/com/ai/assistance/operit/provider · 稳定来源集
K485 空叶目录 apps/android/src/compatibility/java/com/ai/assistance/operit/core/subpack · 稳定来源集
K486 空叶目录 apps/android/src/compatibility/java/com/ai/assistance/operit/util/ripgrep · 稳定来源集
K487 占位或备份 apps/android/objectbox-models/default.json.bak · UID 备份
K488 占位或备份 apps/android/src/main/assets/templates/flutter/ios/Runner/Assets.xcassets/LaunchImage.imageset/LaunchImage.png · 上游、模板或模块构建输入
K489 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_1024.png · 上游、模板或模块构建输入
K490 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_128.png · 上游、模板或模块构建输入
K491 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_16.png · 上游、模板或模块构建输入
K492 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_256.png · 上游、模板或模块构建输入
K493 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_32.png · 上游、模板或模块构建输入
K494 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_512.png · 上游、模板或模块构建输入
K495 占位或备份 apps/android/src/main/assets/templates/flutter/macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_64.png · 上游、模板或模块构建输入
K496 占位或备份 apps/android/src/main/assets/templates/flutter/web/icons/Icon-maskable-192.png · 上游、模板或模块构建输入
K497 占位或备份 apps/android/src/main/assets/templates/flutter/web/icons/Icon-maskable-512.png · 上游、模板或模块构建输入
K498 占位或备份 apps/android/src/main/assets/templates/flutter/windows/runner/resources/app_icon.ico · 上游、模板或模块构建输入
K499 占位或备份 extensions/windows_control/resources/pc_agent/kiyori-pc-agent/data/.gitkeep · 发布包数据或日志目录
K500 占位或备份 extensions/windows_control/resources/pc_agent/kiyori-pc-agent/logs/.gitkeep · 发布包数据或日志目录
K501 占位或备份 libraries/llama/consumer-rules.pro · 上游、模板或模块构建输入
K502 占位或备份 libraries/mmd/consumer-rules.pro · 上游、模板或模块构建输入
K503 占位或备份 libraries/reader/app/src/main/java/io/legado/app/ui/config/labConfig/LabConfig.kt · 上游、模板或模块构建输入
K504 占位或备份 libraries/reader/modules/book/consumer-rules.pro · 上游、模板或模块构建输入
K505 占位或备份 libraries/webtoapp/upstream/app/src/main/assets/sample_projects/python-django-ar/mysite/__init__.py · 上游、模板或模块构建输入
K506 占位或备份 libraries/webtoapp/upstream/app/src/main/assets/sample_projects/python-django-en/mysite/__init__.py · 上游、模板或模块构建输入
K507 占位或备份 libraries/webtoapp/upstream/app/src/main/assets/sample_projects/python-django/mysite/__init__.py · 上游、模板或模块构建输入
K508 同字节配置1 apps/android/objectbox-models/default.json · 模型与历史夹具
K509 同字节配置1 apps/android/src/test/resources/objectbox/model-before-build-layout-move.json · 模型与历史夹具
K510 同字节配置2 extensions/apktool/tsconfig.json · 各包独立编译入口
K511 同字节配置2 extensions/context_limiter_c/tsconfig.json · 各包独立编译入口
K512 同字节配置2 extensions/custom_ai_provider/tsconfig.json · 各包独立编译入口
K513 同字节配置2 extensions/debug_msg_dump/tsconfig.json · 各包独立编译入口
K514 同字节配置2 extensions/deepsearching/tsconfig.json · 各包独立编译入口
K515 同字节配置2 extensions/desktop_widget_demo/tsconfig.json · 各包独立编译入口
K516 同字节配置2 extensions/dino_runner/tsconfig.json · 各包独立编译入口
K517 同字节配置2 extensions/github/tsconfig.json · 各包独立编译入口
K518 同字节配置2 extensions/linux_ssh/tsconfig.json · 各包独立编译入口
K519 同字节配置2 extensions/message_insert/tsconfig.json · 各包独立编译入口
K520 同字节配置2 extensions/qqbot/tsconfig.json · 各包独立编译入口
K521 同字节配置2 extensions/remote_kiyori/tsconfig.json · 各包独立编译入口
K522 同字节配置2 extensions/sidebar_account_book/tsconfig.json · 各包独立编译入口
K523 同字节配置2 extensions/sidebar_bing_action/tsconfig.json · 各包独立编译入口
K524 同字节配置2 extensions/sidebar_model_sites/tsconfig.json · 各包独立编译入口
K525 同字节配置2 extensions/sidebar_opencode/tsconfig.json · 各包独立编译入口
K526 同字节配置2 extensions/sidebar_sillytavern/tsconfig.json · 各包独立编译入口
K527 同字节配置2 extensions/subagent/tsconfig.json · 各包独立编译入口
K528 同字节配置2 extensions/template_try/tsconfig.json · 各包独立编译入口
K529 同字节配置2 extensions/windows_control/tsconfig.json · 各包独立编译入口
K530 同字节配置3 extensions/deepseek_web_search/tsconfig.json · 独立搜索包编译入口
K531 同字节配置3 extensions/openai_web_search/tsconfig.json · 独立搜索包编译入口
```

## 架构复查明细

根 settings 第 26–60 行为真值。当前 18 个 ID 为 app、dragonbones、terminal、mnn、llama、mmd、fbx、showerclient、quickjs、reader、reader:book、reader:rhino、nightmare、webtoapp、webtoapp:shell、agent-runtime-contract、codex-runtime、antigravity-runtime。前缀冒号按 Gradle 语法补齐。进程名如 :ffmpeg 不计作 Gradle 模块。

### 按规则、源和目标汇总

ARCH002 ×460，ARCH001 ×90，ARCH005 ×48，ARCH013 ×44，ARCH004 ×17，ARCH042 ×11，ARCH009/ARCH010 ×10，ARCH009 ×9，ARCH027 ×9，ARCH040 ×5，ARCH050 ×4，ARCH003 ×3，ARCH041 ×3，ARCH046 ×3，ARCH024 ×2，ARCH028 ×2，ARCH043 ×2，ARCH008 ×1，ARCH018 ×1，ARCH020 ×1，ARCH021 ×1，ARCH022 ×1，ARCH026 ×1
直接依赖 618 条，涉及 29 个源规则、135 个文件、281 个目标标识。另有 ARCH013 44 条和其他 66 条。ARCH009/ARCH010 是共用输出标签。按目标互斥切分 A1 天气 206、A2 设置组件 95、A3 聊天组件 81、A4 app.ai 96、A5 其余 140。前三类中 191、84、75 条分别来自本域，先验证 owner 细分是否能消除合计 350 条同域误拦，禁止直接将这些条目视为误报。
单文件首位 WeatherRepository.kt 27，其后 AiScreens.kt 25、QWeatherProvider.kt 24、EnvironmentVariablesScreen.kt 23、WeatherCacheStore.kt 21。共享组件 AssistantSections 20、AssistantInlineBanner 19、AssistantStatusPill 17。
operit-ui--com-kiyori-feature-toolbox ×208，operit-ui--com-kiyori-feature-settings ×143，operit-ui--com-kiyori-feature-chat ×85，operit-ui--com-kiyori-app-ai ×65，operit-core--com-kiyori-runtime-tools ×17，kiyori-integration-operit ×16，operit-ui--com-kiyori-ui ×12，kiyori-data-engines ×7，kiyori-anime ×7，kiyori-platform-engines ×7，kiyori-reader-chrome-integration ×6，kiyori-webtoapp-integration ×6，operit-ui--com-kiyori-feature-files ×5，operit-ui--com-kiyori-feature-knowledge ×5，operit-ui--com-kiyori-feature-extensions ×4，operit-ui--com-kiyori-feature-github ×4，kiyori-data-cleanup-page ×3，kiyori-capability-engines ×3，kiyori-runtime-engines ×3，kiyori-personal-data-projection ×2，kiyori-reader-host-ai-chat ×2，operit-data--com-ai-assistance-operit-data ×1，kiyori-app ×1，operit-ui--com-kiyori-feature-assistant ×1，kiyori-photo-camera-chrome ×1，kiyori-code-scanner ×1，kiyori-nightmare-integration ×1，kiyori-reader-launch-integration ×1，kiyori-platform ×1

目标以前五段为聚类键，短包会包含类名。下面先列所有目标簇，再按规则、源 ownership ID 和目标交叉统计。所有直接边都在 :app，按 Gradle ID 单独汇总会掩盖跨层关系。619–662 行含源 owner、原路径与失配目标。其余为非依赖检查，按核验对象归组，不虚构目标包。

com.kiyori.feature.toolbox.weather ×206，com.kiyori.feature.settings.components ×95，com.kiyori.feature.chat.components ×81，com.kiyori.app.ai.shell ×43，com.kiyori.app.ai.navigation ×28，com.kiyori.feature.settings.screens ×22，com.kiyori.app.ai.components ×21，com.kiyori.feature.extensions.screens ×20，com.kiyori.engine.ipc.antigravity ×12，com.kiyori.feature.toolbox.screens ×8，com.kiyori.runtime.engines.codex ×8，com.ai.assistance.operit.core ×5，com.kiyori.feature.knowledge.screens ×5，com.kiyori.design.theme.LocalLiquidGlassBackdrop ×3，com.kiyori.integration.ai.accounts ×3，com.kiyori.feature.files.components ×2，com.kiyori.platform.accounts.secure ×2，com.kiyori.design.theme.KiyoriSurfaceTokens ×2，com.kiyori.app.ai.PendingChatDraftRequest ×2，com.kiyori.app.ai.PendingChatDraftHandler ×2，com.kiyori.feature.browser.chrome ×2，com.kiyori.engine.ipc.SandboxStorageContract ×2，com.kiyori.feature.knowledge.viewmodel ×2，com.kiyori.engine.ipc.SandboxFilesystemContract ×2，com.kiyori.feature.browser.appshell ×1，com.kiyori.feature.permissions.PermissionLevel ×1，com.kiyori.feature.permissions.ToolPermissionSystem ×1，com.kiyori.feature.toolbox.ToolboxLayoutPreview ×1，com.kiyori.feature.toolbox.ToolboxLibrary ×1，com.kiyori.ui.common.gestures ×1，com.kiyori.runtime.api.chat ×1，com.kiyori.platform.accounts.deepseek ×1，com.kiyori.platform.engines.CompanionRuntimeProbeResult ×1，com.ai.assistance.operit.data ×1，com.kiyori.design.theme.rememberShouldRenderRealtimeLiquidGlass ×1，com.kiyori.design.theme.rememberKiyoriSolidLayerBackdrop ×1，com.kiyori.design.theme.kiyoriTopBarIconPrimary ×1，com.kiyori.feature.documents.DocumentKind ×1，com.kiyori.feature.documents.DocumentWorkspace ×1，com.kiyori.feature.files.openFileInOtherApp ×1，com.kiyori.engine.ipc.SandboxBucketSummary ×1，com.kiyori.engine.ipc.SandboxFileEntry ×1，com.kiyori.design.theme.kiyoriMistBackdrop ×1，com.kiyori.ui.components.KiyoriCapsuleChip ×1，com.kiyori.ui.components.KiyoriSlider ×1，com.kiyori.feature.permissions.ToolPolicySnapshot ×1，com.kiyori.engine.ipc.IAntigravityEvents ×1，com.kiyori.engine.ipc.IAntigravityRuntime ×1，com.kiyori.engine.ipc.SandboxCleanupResult ×1，com.kiyori.engine.ipc.SandboxDirListing ×1，com.kiyori.engine.ipc.SandboxFsOpResult ×1，com.kiyori.engine.ipc.SandboxPathStat ×1，com.kiyori.engine.ipc.SandboxStorageSnapshot ×1，com.ai.assistance.operit.R ×1，com.kiyori.design.theme.kiyoriMistBackdropColors ×1，com.kiyori.design.theme.resolveKiyoriMistBackdropColors ×1，com.kiyori.design.theme.KiyoriResolvedAppearance ×1，com.kiyori.design.theme.LocalKiyoriResolvedAppearance ×1，com.kiyori.integration.imagegeneration.KiyoriImageGenerationAppearance ×1，com.ai.assistance.operit.BuildConfig ×1，com.kiyori.data.engines.WorkspaceRootRepository ×1，com.kiyori.integration.http.ExternalChatRequestBodyReader ×1，com.kiyori.integration.ai.engines ×1，com.kiyori.feature.chat.details ×1

```text
×191 ARCH002 operit-ui--com-kiyori-feature-toolbox → com.kiyori.feature.toolbox.weather
×84 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.settings.components
×75 ARCH002 operit-ui--com-kiyori-feature-chat → com.kiyori.feature.chat.components
×21 ARCH001 operit-ui--com-kiyori-feature-settings → com.kiyori.app.ai.shell
×16 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.extensions.screens
×15 ARCH001 operit-ui--com-kiyori-app-ai → com.kiyori.app.ai.navigation
×15 ARCH002 operit-core--com-kiyori-runtime-tools → com.kiyori.feature.toolbox.weather
×13 ARCH001 operit-ui--com-kiyori-app-ai → com.kiyori.app.ai.shell
×12 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.settings.screens
×9 ARCH001 operit-ui--com-kiyori-app-ai → com.kiyori.app.ai.components
×9 ARCH001 operit-ui--com-kiyori-feature-settings → com.kiyori.app.ai.components
×8 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.settings.screens
×7 ARCH001 operit-ui--com-kiyori-feature-toolbox → com.kiyori.app.ai.shell
×7 ARCH002 operit-ui--com-kiyori-feature-toolbox → com.kiyori.feature.toolbox.screens
×7 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.antigravity
×5 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.settings.components
×5 ARCH002 operit-ui--com-kiyori-feature-knowledge → com.kiyori.feature.knowledge.screens
×4 ARCH005 kiyori-data-engines → com.kiyori.runtime.engines.codex
×4 ARCH001 operit-ui--com-kiyori-feature-github → com.kiyori.app.ai.navigation
×4 ARCH005 kiyori-platform-engines → com.kiyori.runtime.engines.codex
×3 ARCH005 kiyori-data-cleanup-page → com.ai.assistance.operit.core
×3 ARCH001 operit-ui--com-kiyori-feature-chat → com.kiyori.app.ai.navigation
×3 ARCH002 operit-ui--com-kiyori-feature-extensions → com.kiyori.feature.extensions.screens
×3 ARCH002 operit-ui--com-kiyori-feature-toolbox → com.kiyori.feature.settings.components
×3 ARCH002 operit-ui--com-kiyori-ui → com.kiyori.feature.chat.components
×3 ARCH002 operit-ui--com-kiyori-ui → com.kiyori.engine.ipc.antigravity
×3 ARCH001 operit-ui--com-kiyori-ui → com.kiyori.app.ai.navigation
×2 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.engine.ipc.antigravity
×2 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.files.components
×2 ARCH005 kiyori-personal-data-projection → com.ai.assistance.operit.core
×2 ARCH005 kiyori-data-engines → com.kiyori.platform.accounts.secure
×2 ARCH005 kiyori-anime → com.kiyori.app.ai.navigation
×2 ARCH005 kiyori-anime → com.kiyori.design.theme.LocalLiquidGlassBackdrop
×2 ARCH001 operit-ui--com-kiyori-feature-chat → com.kiyori.app.ai.PendingChatDraftRequest
×2 ARCH001 operit-ui--com-kiyori-feature-chat → com.kiyori.app.ai.PendingChatDraftHandler
×2 ARCH002 operit-ui--com-kiyori-feature-files → com.kiyori.feature.browser.chrome
×2 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.knowledge.viewmodel
×2 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.chat.components
×2 ARCH005 kiyori-webtoapp-integration → com.kiyori.app.ai.components
×2 ARCH005 kiyori-webtoapp-integration → com.kiyori.app.ai.shell
×2 ARCH005 kiyori-webtoapp-integration → com.kiyori.feature.settings.screens
×2 ARCH005 kiyori-platform-engines → com.kiyori.integration.ai.accounts
×2 ARCH002 operit-ui--com-kiyori-ui → com.kiyori.feature.settings.components
×1 ARCH002 operit-data--com-ai-assistance-operit-data → com.kiyori.feature.toolbox.screens
×1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.browser.appshell
×1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.extensions.screens
×1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.permissions.PermissionLevel
×1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.permissions.ToolPermissionSystem
×1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.chat.components
×1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.toolbox.ToolboxLayoutPreview
×1 ARCH002 operit-ui--com-kiyori-app-ai → com.kiyori.feature.toolbox.ToolboxLibrary
×1 ARCH004 kiyori-app → com.kiyori.ui.common.gestures
×1 ARCH003 kiyori-capability-engines → com.kiyori.runtime.api.chat
×1 ARCH003 kiyori-capability-engines → com.kiyori.platform.accounts.deepseek
×1 ARCH003 kiyori-capability-engines → com.kiyori.platform.engines.CompanionRuntimeProbeResult
×1 ARCH005 kiyori-data-engines → com.ai.assistance.operit.data
×1 ARCH005 kiyori-anime → com.kiyori.design.theme.rememberShouldRenderRealtimeLiquidGlass
×1 ARCH005 kiyori-anime → com.kiyori.design.theme.rememberKiyoriSolidLayerBackdrop
×1 ARCH005 kiyori-anime → com.kiyori.design.theme.kiyoriTopBarIconPrimary
×1 ARCH002 operit-ui--com-kiyori-feature-assistant → com.kiyori.feature.settings.components
×1 ARCH005 kiyori-photo-camera-chrome → com.kiyori.design.theme.KiyoriSurfaceTokens
×1 ARCH002 operit-ui--com-kiyori-feature-chat → com.kiyori.feature.documents.DocumentKind
×1 ARCH002 operit-ui--com-kiyori-feature-chat → com.kiyori.feature.documents.DocumentWorkspace
×1 ARCH002 operit-ui--com-kiyori-feature-chat → com.kiyori.feature.files.openFileInOtherApp
×1 ARCH001 operit-ui--com-kiyori-feature-extensions → com.kiyori.app.ai.components
×1 ARCH002 operit-ui--com-kiyori-feature-files → com.kiyori.engine.ipc.SandboxBucketSummary
×1 ARCH002 operit-ui--com-kiyori-feature-files → com.kiyori.engine.ipc.SandboxFileEntry
×1 ARCH002 operit-ui--com-kiyori-feature-files → com.kiyori.engine.ipc.SandboxStorageContract
×1 ARCH005 kiyori-reader-host-ai-chat → com.kiyori.design.theme.kiyoriMistBackdrop
×1 ARCH005 kiyori-reader-host-ai-chat → com.kiyori.ui.components.KiyoriCapsuleChip
×1 ARCH005 kiyori-code-scanner → com.kiyori.ui.components.KiyoriSlider
×1 ARCH002 operit-ui--com-kiyori-feature-settings → com.kiyori.feature.permissions.ToolPolicySnapshot
×1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.IAntigravityEvents
×1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.IAntigravityRuntime
×1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxCleanupResult
×1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxDirListing
×1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxFilesystemContract
×1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxFsOpResult
×1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxPathStat
×1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxStorageContract
×1 ARCH004 kiyori-integration-operit → com.kiyori.engine.ipc.SandboxStorageSnapshot
×1 ARCH005 kiyori-nightmare-integration → com.ai.assistance.operit.R
×1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.KiyoriSurfaceTokens
×1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.kiyoriMistBackdropColors
×1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.resolveKiyoriMistBackdropColors
×1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.KiyoriResolvedAppearance
×1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.LocalKiyoriResolvedAppearance
×1 ARCH005 kiyori-reader-chrome-integration → com.kiyori.design.theme.LocalLiquidGlassBackdrop
×1 ARCH005 kiyori-reader-launch-integration → com.kiyori.integration.imagegeneration.KiyoriImageGenerationAppearance
×1 ARCH005 kiyori-platform-engines → com.ai.assistance.operit.BuildConfig
×1 ARCH005 kiyori-platform → com.kiyori.data.engines.WorkspaceRootRepository
×1 ARCH005 kiyori-runtime-engines → com.kiyori.integration.http.ExternalChatRequestBodyReader
×1 ARCH005 kiyori-runtime-engines → com.kiyori.integration.ai.accounts
×1 ARCH005 kiyori-runtime-engines → com.kiyori.integration.ai.engines
×1 ARCH001 operit-core--com-kiyori-runtime-tools → com.kiyori.app.ai.navigation
×1 ARCH002 operit-core--com-kiyori-runtime-tools → com.kiyori.engine.ipc.SandboxFilesystemContract
×1 ARCH002 operit-ui--com-kiyori-ui → com.kiyori.feature.chat.details
```

### 直接边 001–618

前一节的 × 表示计数。以下每行按原输出序号、工单、规则、文件和物理行、目标、源规则列出。长集合和摘要压缩为检查项，按编号在原检查输出复现。

```text
001 A5 ARCH002 apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt:17 → com.kiyori.feature.toolbox.screens.questionbank.QuestionBankWorkspace operit-data--com-ai-assistance-operit-data
002 A5 ARCH002 K/app/ai/navigation/AccountWeb.kt:14 → com.kiyori.feature.browser.appshell.KiyoriBrowserHome operit-ui--com-kiyori-app-ai
003 A4 ARCH001 K/app/ai/screens/AiScreens.kt:32 → com.kiyori.app.ai.shell.AgentSettingsPage operit-ui--com-kiyori-app-ai
004 A4 ARCH001 K/app/ai/screens/AiScreens.kt:35 → com.kiyori.app.ai.shell.ChatGptAccountDetailPage operit-ui--com-kiyori-app-ai
005 A4 ARCH001 K/app/ai/screens/AiScreens.kt:36 → com.kiyori.app.ai.shell.CodexSettingsPage operit-ui--com-kiyori-app-ai
006 A4 ARCH001 K/app/ai/screens/AiScreens.kt:37 → com.kiyori.app.ai.shell.DeepSeekAccountDetailPage operit-ui--com-kiyori-app-ai
007 A4 ARCH001 K/app/ai/screens/AiScreens.kt:39 → com.kiyori.app.ai.shell.DshRuntimePage operit-ui--com-kiyori-app-ai
008 A4 ARCH001 K/app/ai/screens/AiScreens.kt:40 → com.kiyori.app.ai.shell.EngineManagementPage operit-ui--com-kiyori-app-ai
009 A4 ARCH001 K/app/ai/screens/AiScreens.kt:46 → com.kiyori.app.ai.shell.KiyoriRuntimePage operit-ui--com-kiyori-app-ai
010 A4 ARCH001 K/app/ai/screens/AiScreens.kt:53 → com.kiyori.app.ai.shell.KiyoriTerminalSettingsHost operit-ui--com-kiyori-app-ai
011 A4 ARCH001 K/app/ai/screens/AiScreens.kt:54 → com.kiyori.app.ai.shell.KiyoriTerminalSetupHost operit-ui--com-kiyori-app-ai
012 A5 ARCH002 K/app/ai/screens/AiScreens.kt:66 → com.kiyori.feature.extensions.screens.EngineToolConnectionPage operit-ui--com-kiyori-app-ai
013 A5 ARCH002 K/app/ai/screens/AiScreens.kt:79 → com.kiyori.feature.settings.screens.AgentInteractionSettingsScreen operit-ui--com-kiyori-app-ai
014 A5 ARCH002 K/app/ai/screens/AiScreens.kt:80 → com.kiyori.feature.settings.screens.AgentNotificationSettingsScreen operit-ui--com-kiyori-app-ai
015 A5 ARCH002 K/app/ai/screens/AiScreens.kt:81 → com.kiyori.feature.settings.screens.AgentPersonalizationScreen operit-ui--com-kiyori-app-ai
016 A5 ARCH002 K/app/ai/screens/AiScreens.kt:83 → com.kiyori.feature.settings.screens.ChatBackgroundSettingsScreen operit-ui--com-kiyori-app-ai
017 A5 ARCH002 K/app/ai/screens/AiScreens.kt:85 → com.kiyori.feature.settings.screens.ChatChromeSettingsScreen operit-ui--com-kiyori-app-ai
018 A5 ARCH002 K/app/ai/screens/AiScreens.kt:87 → com.kiyori.feature.settings.screens.ChatStyleSettingsScreen operit-ui--com-kiyori-app-ai
019 A5 ARCH002 K/app/ai/screens/AiScreens.kt:89 → com.kiyori.feature.settings.screens.EnvironmentVariablesScreen operit-ui--com-kiyori-app-ai
020 A5 ARCH002 K/app/ai/screens/AiScreens.kt:93 → com.kiyori.feature.settings.screens.GlobalFontSettingsScreen operit-ui--com-kiyori-app-ai
021 A5 ARCH002 K/app/ai/screens/AiScreens.kt:96 → com.kiyori.feature.settings.screens.MemorySettingsScreen operit-ui--com-kiyori-app-ai
022 A5 ARCH002 K/app/ai/screens/AiScreens.kt:100 → com.kiyori.feature.settings.screens.ScreenControlSettingsScreen operit-ui--com-kiyori-app-ai
023 A5 ARCH002 K/app/ai/screens/AiScreens.kt:102 → com.kiyori.feature.settings.screens.SubagentSettingsScreen operit-ui--com-kiyori-app-ai
024 A4 ARCH001 K/app/ai/screens/AiScreens.kt:792 → com.kiyori.app.ai.shell.CodexAccountsPage operit-ui--com-kiyori-app-ai
025 A4 ARCH001 K/app/ai/screens/AiScreens.kt:817 → com.kiyori.app.ai.shell.CodexAccountDetailPage operit-ui--com-kiyori-app-ai
026 A4 ARCH001 K/app/ai/screens/AiScreens.kt:838 → com.kiyori.app.ai.shell.AntigravityAccountPage operit-ui--com-kiyori-app-ai
027 A4 ARCH001 K/app/ai/screens/AiScreens.kt:861 → com.kiyori.app.ai.shell.AntigravityAccountPage operit-ui--com-kiyori-app-ai
028 A4 ARCH001 K/app/ai/shell/AgentSettingsPage.kt:46 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-app-ai
029 A4 ARCH001 K/app/ai/shell/AgentSettingsPage.kt:47 → com.kiyori.app.ai.components.LocalOpenKiyoriGlobalSettingsSearch operit-ui--com-kiyori-app-ai
030 A5 ARCH002 K/app/ai/shell/AgentSettingsPage.kt:55 → com.kiyori.feature.permissions.PermissionLevel operit-ui--com-kiyori-app-ai
031 A5 ARCH002 K/app/ai/shell/AgentSettingsPage.kt:56 → com.kiyori.feature.permissions.ToolPermissionSystem operit-ui--com-kiyori-app-ai
032 A2 ARCH002 K/app/ai/shell/AgentSettingsPage.kt:57 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-app-ai
033 A4 ARCH001 K/app/ai/shell/AntigravityAccountPage.kt:26 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-app-ai
034 A4 ARCH001 K/app/ai/shell/AntigravityAccountPage.kt:27 → com.kiyori.app.ai.navigation.LocalAntigravityOpenedFromChat operit-ui--com-kiyori-app-ai
035 A4 ARCH001 K/app/ai/shell/AntigravityAccountPage.kt:28 → com.kiyori.app.ai.navigation.LoginBrowserPicker operit-ui--com-kiyori-app-ai
036 A4 ARCH001 K/app/ai/shell/AntigravityAccountPage.kt:29 → com.kiyori.app.ai.navigation.copyLoginSecret operit-ui--com-kiyori-app-ai
037 A5 ARCH002 K/app/ai/shell/AntigravityAccountPage.kt:36 → com.kiyori.engine.ipc.antigravity. operit-ui--com-kiyori-app-ai
038 A5 ARCH002 K/app/ai/shell/AntigravityAccountPage.kt:37 → com.kiyori.engine.ipc.antigravity.Result operit-ui--com-kiyori-app-ai
039 A4 ARCH001 K/app/ai/shell/CodexAccountsPage.kt:3 → com.kiyori.app.ai.navigation.LocalAccountWeb operit-ui--com-kiyori-app-ai
040 A4 ARCH001 K/app/ai/shell/CodexAccountsPage.kt:4 → com.kiyori.app.ai.navigation.AccountSite operit-ui--com-kiyori-app-ai
041 A4 ARCH001 K/app/ai/shell/CodexAccountsPage.kt:5 → com.kiyori.app.ai.navigation.DeviceCodeActions operit-ui--com-kiyori-app-ai
042 A4 ARCH001 K/app/ai/shell/CodexAccountsPage.kt:60 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-app-ai
043 A3 ARCH002 K/app/ai/shell/CodexAccountsPage.kt:65 → com.kiyori.feature.chat.components.ChatStatisticsFormatter operit-ui--com-kiyori-app-ai
044 A4 ARCH001 K/app/ai/shell/CodexSettingsPage.kt:61 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-app-ai
045 A4 ARCH001 K/app/ai/shell/ConnectedServicePages.kt:3 → com.kiyori.app.ai.navigation.AccountSite operit-ui--com-kiyori-app-ai
046 A4 ARCH001 K/app/ai/shell/ConnectedServicePages.kt:4 → com.kiyori.app.ai.navigation.LocalAccountWeb operit-ui--com-kiyori-app-ai
047 A4 ARCH001 K/app/ai/shell/ConnectedServicePages.kt:5 → com.kiyori.app.ai.navigation.rememberBrowserChoice operit-ui--com-kiyori-app-ai
048 A4 ARCH001 K/app/ai/shell/ConnectedServicePages.kt:52 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-app-ai
049 A4 ARCH001 K/app/ai/shell/DshRuntimePage.kt:21 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-app-ai
050 A4 ARCH001 K/app/ai/shell/EngineManagementPage.kt:15 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-app-ai
051 A4 ARCH001 K/app/ai/shell/KiyoriAccountSection.kt:6 → com.kiyori.app.ai.navigation.AccountSite operit-ui--com-kiyori-app-ai
052 A4 ARCH001 K/app/ai/shell/KiyoriAccountSection.kt:7 → com.kiyori.app.ai.navigation.LocalAccountWeb operit-ui--com-kiyori-app-ai
053 A5 ARCH002 K/app/ai/shell/KiyoriApplicationSettingsPages.kt:200 → com.kiyori.feature.settings.screens.appearance.KiyoriAppearanceCenterPage operit-ui--com-kiyori-app-ai
054 A2 ARCH002 K/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt:82 → com.kiyori.feature.settings.components.AssistantHeading operit-ui--com-kiyori-app-ai
055 A2 ARCH002 K/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt:83 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-app-ai
056 A2 ARCH002 K/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt:84 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-app-ai
057 A4 ARCH001 K/app/ai/shell/KiyoriBilibiliAccountSection.kt:3 → com.kiyori.app.ai.navigation.LocalAccountWeb operit-ui--com-kiyori-app-ai
058 A4 ARCH001 K/app/ai/shell/KiyoriBilibiliAccountSection.kt:4 → com.kiyori.app.ai.navigation.AccountSite operit-ui--com-kiyori-app-ai
059 A4 ARCH001 K/app/ai/shell/KiyoriDoubaoAccountSection.kt:3 → com.kiyori.app.ai.navigation.LocalAccountWeb operit-ui--com-kiyori-app-ai
060 A4 ARCH001 K/app/ai/shell/KiyoriDoubaoAccountSection.kt:4 → com.kiyori.app.ai.navigation.AccountSite operit-ui--com-kiyori-app-ai
061 A5 ARCH002 K/app/ai/shell/KiyoriFileSearchPage.kt:350 → com.kiyori.feature.files.components.FileManagerArchiveActionOptions operit-ui--com-kiyori-app-ai
062 A4 ARCH001 K/app/ai/shell/KiyoriRuntimePage.kt:50 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-app-ai
063 A5 ARCH002 K/app/ai/shell/KiyoriStoragePathsPage.kt:34 → com.kiyori.feature.files.components.RuntimeSandboxStorageSheet operit-ui--com-kiyori-app-ai
064 A2 ARCH002 K/app/ai/shell/KiyoriToolboxSettingsPage.kt:70 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-app-ai
065 A5 ARCH002 K/app/ai/shell/KiyoriToolboxSettingsPage.kt:74 → com.kiyori.feature.toolbox.ToolboxLayoutPreview operit-ui--com-kiyori-app-ai
066 A5 ARCH002 K/app/ai/shell/KiyoriToolboxSettingsPage.kt:75 → com.kiyori.feature.toolbox.ToolboxLibrary operit-ui--com-kiyori-app-ai
067 A5 ARCH005 K/app/shell/KiyoriDataCleanupPage.kt:54 → com.ai.assistance.operit.core.tools.defaultTool.websession.browser.WebSessionHistoryEntryKey kiyori-data-cleanup-page
068 A5 ARCH005 K/app/shell/KiyoriDataCleanupPage.kt:55 → com.ai.assistance.operit.core.tools.defaultTool.websession.browser.WebSessionSearchRecord kiyori-data-cleanup-page
069 A5 ARCH005 K/app/shell/KiyoriDataCleanupPage.kt:56 → com.ai.assistance.operit.core.tools.defaultTool.websession.browser.entryKey kiyori-data-cleanup-page
070 A5 ARCH004 K/app/shell/KiyoriHomePagerGesture.kt:23 → com.kiyori.ui.common.gestures.AiContentHorizontalGestureOwnership kiyori-app
071 A5 ARCH005 K/app/shell/KiyoriPersonalDataProjection.kt:5 → com.ai.assistance.operit.core.tools.defaultTool.websession.browser.WebSessionHistoryEntryKey kiyori-personal-data-projection
072 A5 ARCH005 K/app/shell/KiyoriPersonalDataProjection.kt:6 → com.ai.assistance.operit.core.tools.defaultTool.websession.browser.entryKey kiyori-personal-data-projection
073 A5 ARCH003 K/capability/engines/ConversationRoute.kt:3 → com.kiyori.runtime.api.chat.llmprovider.AccountInferenceProfile kiyori-capability-engines
074 A5 ARCH003 K/capability/engines/RuntimeArchitecture.kt:3 → com.kiyori.platform.accounts.deepseek.DshSessionCapabilityProbe kiyori-capability-engines
075 A5 ARCH003 K/capability/engines/RuntimeArchitecture.kt:4 → com.kiyori.platform.engines.CompanionRuntimeProbeResult kiyori-capability-engines
076 A5 ARCH005 K/data/engines/ArtifactReceiptRepository.kt:8 → com.kiyori.platform.accounts.secure.AndroidKeystoreRegistrationCipher kiyori-data-engines
077 A5 ARCH005 K/data/engines/ArtifactReceiptRepository.kt:9 → com.kiyori.platform.accounts.secure.RegistrationCipher kiyori-data-engines
078 A5 ARCH005 K/data/engines/CodexQuotaRepository.kt:6 → com.kiyori.runtime.engines.codex.CodexQuotaReducer kiyori-data-engines
079 A5 ARCH005 K/data/engines/CodexQuotaRepository.kt:7 → com.kiyori.runtime.engines.codex.CodexQuotaView kiyori-data-engines
080 A5 ARCH005 K/data/engines/CodexQuotaRepository.kt:8 → com.kiyori.runtime.engines.codex.FullQuotaParseResult kiyori-data-engines
081 A5 ARCH005 K/data/engines/CodexQuotaRepository.kt:9 → com.kiyori.runtime.engines.codex.SparseQuotaUpdate kiyori-data-engines
082 A5 ARCH005 K/data/engines/RunDeliveryCoordinator.kt:5 → com.ai.assistance.operit.data.model.MessageVariantEntity kiyori-data-engines
083 A4 ARCH005 K/feature/anime/AnimeMinePage.kt:3 → com.kiyori.app.ai.navigation.LocalAccountWeb kiyori-anime
084 A4 ARCH005 K/feature/anime/AnimeMinePage.kt:4 → com.kiyori.app.ai.navigation.AccountSite kiyori-anime
085 A5 ARCH005 K/feature/anime/AnimeScreen.kt:481 → com.kiyori.design.theme.rememberShouldRenderRealtimeLiquidGlass kiyori-anime
086 A5 ARCH005 K/feature/anime/AnimeScreen.kt:482 → com.kiyori.design.theme.rememberKiyoriSolidLayerBackdrop kiyori-anime
087 A5 ARCH005 K/feature/anime/AnimeScreen.kt:497 → com.kiyori.design.theme.LocalLiquidGlassBackdrop kiyori-anime
088 A5 ARCH005 K/feature/anime/AnimeScreen.kt:513 → com.kiyori.design.theme.kiyoriTopBarIconPrimary kiyori-anime
089 A5 ARCH005 K/feature/anime/AnimeScreen.kt:756 → com.kiyori.design.theme.LocalLiquidGlassBackdrop kiyori-anime
090 A2 ARCH002 K/feature/assistant/components/AvatarConfigSection.kt:52 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-assistant
091 A5 ARCH005 K/feature/camera/PhotoCameraChrome.kt:113 → com.kiyori.design.theme.KiyoriSurfaceTokens kiyori-photo-camera-chrome
092 A3 ARCH002 K/feature/chat/components/ChatArea.kt:573 → com.kiyori.feature.chat.components.visual.VisualAnswerSessions operit-ui--com-kiyori-feature-chat
093 A3 ARCH002 K/feature/chat/components/ChatArea.kt:780 → com.kiyori.feature.chat.components.visual.LocalVisualSessions operit-ui--com-kiyori-feature-chat
094 A3 ARCH002 K/feature/chat/components/ChatArea.kt:781 → com.kiyori.feature.chat.components.visual.LocalVisualInteractionStart operit-ui--com-kiyori-feature-chat
095 A3 ARCH002 K/feature/chat/components/ChatArea.kt:1263 → com.kiyori.feature.chat.components.visual.LocalMessageOccurrence operit-ui--com-kiyori-feature-chat
096 A4 ARCH001 K/feature/chat/components/ChatStatisticsSheet.kt:846 → com.kiyori.app.ai.navigation.LocalOpenUrlInBrowser.current operit-ui--com-kiyori-feature-chat
097 A5 ARCH002 K/feature/chat/components/LinkPreviewDialog.kt:35 → com.kiyori.feature.documents.DocumentKind operit-ui--com-kiyori-feature-chat
098 A5 ARCH002 K/feature/chat/components/LinkPreviewDialog.kt:36 → com.kiyori.feature.documents.DocumentWorkspace operit-ui--com-kiyori-feature-chat
099 A5 ARCH002 K/feature/chat/components/LinkPreviewDialog.kt:37 → com.kiyori.feature.files.openFileInOtherApp operit-ui--com-kiyori-feature-chat
100 A3 ARCH002 K/feature/chat/components/part/CustomXmlRenderer.kt:42 → com.kiyori.feature.chat.components.visual.VisualSandboxWebViewCard operit-ui--com-kiyori-feature-chat
101 A3 ARCH002 K/feature/chat/components/part/ThinkToolsXmlNodeGrouper.kt:25 → com.kiyori.feature.chat.components.visual.LocalMessageOccurrence operit-ui--com-kiyori-feature-chat
102 A3 ARCH002 K/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:60 → com.kiyori.feature.chat.components.LocalChatMessageDisplayConfig operit-ui--com-kiyori-feature-chat
103 A3 ARCH002 K/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:61 → com.kiyori.feature.chat.components.rememberChatMessageDisplayConfig operit-ui--com-kiyori-feature-chat
104 A3 ARCH002 K/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:62 → com.kiyori.feature.chat.components.visual.LocalCodeBlockVisualRenderer operit-ui--com-kiyori-feature-chat
105 A3 ARCH002 K/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:63 → com.kiyori.feature.chat.components.visual.rememberAiChatVisualBlockRenderer operit-ui--com-kiyori-feature-chat
106 A3 ARCH002 K/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:66 → com.kiyori.feature.chat.components.part.rememberChatTraceGrouper operit-ui--com-kiyori-feature-chat
107 A3 ARCH002 K/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt:196 → com.kiyori.feature.chat.components.openChatLinkSafely operit-ui--com-kiyori-feature-chat
108 A3 ARCH002 K/feature/chat/components/style/cursor/AiMessageComposable.kt:38 → com.kiyori.feature.chat.components.LocalChatMessageDisplayConfig operit-ui--com-kiyori-feature-chat
109 A3 ARCH002 K/feature/chat/components/style/cursor/AiMessageComposable.kt:39 → com.kiyori.feature.chat.components.rememberChatMessageDisplayConfig operit-ui--com-kiyori-feature-chat
110 A3 ARCH002 K/feature/chat/components/style/cursor/AiMessageComposable.kt:40 → com.kiyori.feature.chat.components.visual.LocalCodeBlockVisualRenderer operit-ui--com-kiyori-feature-chat
111 A3 ARCH002 K/feature/chat/components/style/cursor/AiMessageComposable.kt:41 → com.kiyori.feature.chat.components.visual.rememberAiChatVisualBlockRenderer operit-ui--com-kiyori-feature-chat
112 A3 ARCH002 K/feature/chat/components/style/cursor/AiMessageComposable.kt:43 → com.kiyori.feature.chat.components.part.rememberChatTraceGrouper operit-ui--com-kiyori-feature-chat
113 A3 ARCH002 K/feature/chat/components/style/cursor/AiMessageComposable.kt:124 → com.kiyori.feature.chat.components.openChatLinkSafely operit-ui--com-kiyori-feature-chat
114 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:162 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerActionButton operit-ui--com-kiyori-feature-chat
115 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:163 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerAttachmentStrip operit-ui--com-kiyori-feature-chat
116 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:164 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerMetrics operit-ui--com-kiyori-feature-chat
117 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:165 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerPrimaryMode operit-ui--com-kiyori-feature-chat
118 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:166 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerPrimarySendButton operit-ui--com-kiyori-feature-chat
119 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:167 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerReplyBanner operit-ui--com-kiyori-feature-chat
120 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:168 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerSendOptionsMenu operit-ui--com-kiyori-feature-chat
121 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:169 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerStatusBanner operit-ui--com-kiyori-feature-chat
122 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:170 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerStopButton operit-ui--com-kiyori-feature-chat
123 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:171 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerSurface operit-ui--com-kiyori-feature-chat
124 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:172 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerTextFieldZone operit-ui--com-kiyori-feature-chat
125 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:176 → com.kiyori.feature.chat.components.style.input.common.dispatchComposerInTurnFollowUp operit-ui--com-kiyori-feature-chat
126 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:179 → com.kiyori.feature.chat.components.style.input.common.resolveKiyoriComposerMaxLines operit-ui--com-kiyori-feature-chat
127 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:180 → com.kiyori.feature.chat.components.style.input.common.resolveKiyoriComposerPrimaryMode operit-ui--com-kiyori-feature-chat
128 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:182 → com.kiyori.feature.chat.components.style.input.common.shouldShowKiyoriComposerFullscreenButton operit-ui--com-kiyori-feature-chat
129 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:688 → com.kiyori.feature.chat.components.resolveChatInputProgressPresentation operit-ui--com-kiyori-feature-chat
130 A3 ARCH002 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt:695 → com.kiyori.feature.chat.components.ChatInputProgressPresentation operit-ui--com-kiyori-feature-chat
131 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:51 → com.kiyori.feature.chat.components.ChatInputProgressPresentation operit-ui--com-kiyori-feature-chat
132 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:53 → com.kiyori.feature.chat.components.resolveChatInputProgressPresentation operit-ui--com-kiyori-feature-chat
133 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:54 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerActionButton operit-ui--com-kiyori-feature-chat
134 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:55 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerAttachmentStrip operit-ui--com-kiyori-feature-chat
135 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:56 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerMetrics operit-ui--com-kiyori-feature-chat
136 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:57 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerPrimaryMode operit-ui--com-kiyori-feature-chat
137 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:58 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerPrimarySendButton operit-ui--com-kiyori-feature-chat
138 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:59 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerReplyBanner operit-ui--com-kiyori-feature-chat
139 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:60 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerSendOptionsMenu operit-ui--com-kiyori-feature-chat
140 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:61 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerStatusBanner operit-ui--com-kiyori-feature-chat
141 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:62 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerStopButton operit-ui--com-kiyori-feature-chat
142 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:63 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerSurface operit-ui--com-kiyori-feature-chat
143 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:64 → com.kiyori.feature.chat.components.style.input.common.KiyoriComposerTextFieldZone operit-ui--com-kiyori-feature-chat
144 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:67 → com.kiyori.feature.chat.components.style.input.common.dispatchComposerInTurnFollowUp operit-ui--com-kiyori-feature-chat
145 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:70 → com.kiyori.feature.chat.components.style.input.common.resolveKiyoriComposerMaxLines operit-ui--com-kiyori-feature-chat
146 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:71 → com.kiyori.feature.chat.components.style.input.common.resolveKiyoriComposerPrimaryMode operit-ui--com-kiyori-feature-chat
147 A3 ARCH002 K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt:72 → com.kiyori.feature.chat.components.style.input.common.shouldShowKiyoriComposerFullscreenButton operit-ui--com-kiyori-feature-chat
148 A4 ARCH001 K/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt:373 → com.kiyori.app.ai.navigation.LocalOpenCodexSettings.current operit-ui--com-kiyori-feature-chat
149 A3 ARCH002 K/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:110 → com.kiyori.feature.chat.components.AttachmentChip operit-ui--com-kiyori-feature-chat
150 A3 ARCH002 K/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:111 → com.kiyori.feature.chat.components.SimpleLinearProgressIndicator operit-ui--com-kiyori-feature-chat
151 A3 ARCH002 K/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:112 → com.kiyori.feature.chat.components.cleanMessageContentForReplyPreview operit-ui--com-kiyori-feature-chat
152 A4 ARCH001 K/feature/chat/details/CodexWorkbenchRuntimeCard.kt:81 → com.kiyori.app.ai.navigation.LocalOpenCodexSettings.current operit-ui--com-kiyori-feature-chat
153 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:205 → com.kiyori.feature.chat.components.part.rememberChatTraceDrawerHostState operit-ui--com-kiyori-feature-chat
154 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:209 → com.kiyori.feature.chat.components.part.ChatTraceDrawerHostProvider operit-ui--com-kiyori-feature-chat
155 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:255 → com.kiyori.feature.chat.components.part.LocalChatTraceDrawerHost.current operit-ui--com-kiyori-feature-chat
156 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:2248 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus operit-ui--com-kiyori-feature-chat
157 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:2249 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus.QUEUED operit-ui--com-kiyori-feature-chat
158 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:2272 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus.UNCONFIRMED operit-ui--com-kiyori-feature-chat
159 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:2300 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus.REJECTED operit-ui--com-kiyori-feature-chat
160 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:2358 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus.REJECTED operit-ui--com-kiyori-feature-chat
161 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:2396 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus.REJECTED operit-ui--com-kiyori-feature-chat
162 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:2404 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus.REJECTED operit-ui--com-kiyori-feature-chat
163 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:3030 → com.kiyori.feature.chat.components.style.input.common.EngineSlashCommands operit-ui--com-kiyori-feature-chat
164 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:3040 → com.kiyori.feature.chat.components.style.input.common.EngineSlashActionKind.OPEN_MODEL_PANEL operit-ui--com-kiyori-feature-chat
165 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:3043 → com.kiyori.feature.chat.components.style.input.common.EngineSlashActionKind.OPEN_PERMISSION_DRAWER operit-ui--com-kiyori-feature-chat
166 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:3046 → com.kiyori.feature.chat.components.style.input.common.EngineSlashActionKind.OPEN_CONTEXT_STATS operit-ui--com-kiyori-feature-chat
167 A3 ARCH002 K/feature/chat/screens/AIChatScreen.kt:3049 → com.kiyori.feature.chat.components.style.input.common.EngineSlashActionKind.COMPACT_THREAD operit-ui--com-kiyori-feature-chat
168 A4 ARCH001 K/feature/chat/viewmodel/ChatViewModel.kt:819 → com.kiyori.app.ai.PendingChatDraftRequest operit-ui--com-kiyori-feature-chat
169 A4 ARCH001 K/feature/chat/viewmodel/ChatViewModel.kt:822 → com.kiyori.app.ai.PendingChatDraftHandler.clearPendingDraftIfMatches operit-ui--com-kiyori-feature-chat
170 A4 ARCH001 K/feature/chat/viewmodel/ChatViewModel.kt:875 → com.kiyori.app.ai.PendingChatDraftRequest operit-ui--com-kiyori-feature-chat
171 A4 ARCH001 K/feature/chat/viewmodel/ChatViewModel.kt:877 → com.kiyori.app.ai.PendingChatDraftHandler operit-ui--com-kiyori-feature-chat
172 A3 ARCH002 K/feature/chat/viewmodel/ChatViewModel.kt:2003 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus operit-ui--com-kiyori-feature-chat
173 A3 ARCH002 K/feature/chat/viewmodel/ChatViewModel.kt:2004 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus.QUEUED operit-ui--com-kiyori-feature-chat
174 A3 ARCH002 K/feature/chat/viewmodel/PendingMessageQueueStore.kt:5 → com.kiyori.feature.chat.components.style.input.common.PendingQueueItemStatus operit-ui--com-kiyori-feature-chat
175 A3 ARCH002 K/feature/chat/webview/WorkspaceFileSelector.kt:96 → com.kiyori.feature.chat.components.style.input.common.EngineSlashCommand operit-ui--com-kiyori-feature-chat
176 A3 ARCH002 K/feature/chat/webview/WorkspaceFileSelector.kt:122 → com.kiyori.feature.chat.components.style.input.common.EngineSlashCommands.resolveForEngine operit-ui--com-kiyori-feature-chat
177 A5 ARCH002 K/feature/extensions/dialogs/PackageDetailsDialog.kt:33 → com.kiyori.feature.extensions.screens.localizedPackageCategoryLabel operit-ui--com-kiyori-feature-extensions
178 A5 ARCH002 K/feature/extensions/dialogs/PackageDetailsDialog.kt:34 → com.kiyori.feature.extensions.screens.resolveColors operit-ui--com-kiyori-feature-extensions
179 A5 ARCH002 K/feature/extensions/dialogs/PackageDetailsDialog.kt:35 → com.kiyori.feature.extensions.screens.resolvePackageCategoryVisual operit-ui--com-kiyori-feature-extensions
180 A4 ARCH001 K/feature/extensions/screens/EngineToolConnectionPage.kt:21 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-feature-extensions
181 A5 ARCH002 K/feature/files/components/FileManagerToolboxDrawer.kt:8 → com.kiyori.feature.browser.chrome.KiyoriGroupedToolboxDrawer operit-ui--com-kiyori-feature-files
182 A5 ARCH002 K/feature/files/components/FileManagerToolboxDrawer.kt:10 → com.kiyori.feature.browser.chrome.KiyoriToolboxSectionGroup operit-ui--com-kiyori-feature-files
183 A5 ARCH002 K/feature/files/components/RuntimeSandboxStorageSheet.kt:62 → com.kiyori.engine.ipc.SandboxBucketSummary operit-ui--com-kiyori-feature-files
184 A5 ARCH002 K/feature/files/components/RuntimeSandboxStorageSheet.kt:63 → com.kiyori.engine.ipc.SandboxFileEntry operit-ui--com-kiyori-feature-files
185 A5 ARCH002 K/feature/files/components/RuntimeSandboxStorageSheet.kt:64 → com.kiyori.engine.ipc.SandboxStorageContract operit-ui--com-kiyori-feature-files
186 A4 ARCH001 K/feature/github/GitHubDeviceLoginDialog.kt:3 → com.kiyori.app.ai.navigation.AccountSite operit-ui--com-kiyori-feature-github
187 A4 ARCH001 K/feature/github/GitHubDeviceLoginDialog.kt:4 → com.kiyori.app.ai.navigation.LocalAccountWeb operit-ui--com-kiyori-feature-github
188 A4 ARCH001 K/feature/github/GitHubDeviceLoginDialog.kt:5 → com.kiyori.app.ai.navigation.DeviceCodeActions operit-ui--com-kiyori-feature-github
189 A4 ARCH001 K/feature/github/GitHubLoginWebViewDialog.kt:3 → com.kiyori.app.ai.navigation.rememberBrowserChoice operit-ui--com-kiyori-feature-github
190 A5 ARCH002 K/feature/knowledge/screens/MemoryScreen.kt:61 → com.kiyori.feature.knowledge.screens.dialogs.MemoryReviewSheet operit-ui--com-kiyori-feature-knowledge
191 A5 ARCH002 K/feature/knowledge/screens/dialogs/MemoryDialogs.kt:89 → com.kiyori.feature.knowledge.screens.MemoryDetailInspectorContent operit-ui--com-kiyori-feature-knowledge
192 A5 ARCH002 K/feature/knowledge/screens/dialogs/MemoryReviewSheet.kt:81 → com.kiyori.feature.knowledge.screens.memoryCategoryLabel operit-ui--com-kiyori-feature-knowledge
193 A5 ARCH002 K/feature/knowledge/screens/dialogs/MemoryReviewSheet.kt:82 → com.kiyori.feature.knowledge.screens.memoryOriginLabel operit-ui--com-kiyori-feature-knowledge
194 A5 ARCH002 K/feature/knowledge/screens/dialogs/MemoryReviewSheet.kt:83 → com.kiyori.feature.knowledge.screens.memorySourceLabel operit-ui--com-kiyori-feature-knowledge
195 A5 ARCH005 K/feature/reading/ReaderHostAiChatActivity.kt:57 → com.kiyori.design.theme.kiyoriMistBackdrop kiyori-reader-host-ai-chat
196 A5 ARCH005 K/feature/reading/ReaderHostAiChatActivity.kt:69 → com.kiyori.ui.components.KiyoriCapsuleChip kiyori-reader-host-ai-chat
197 A5 ARCH005 K/feature/scanner/KiyoriCodeScannerPage.kt:275 → com.kiyori.ui.components.KiyoriSlider kiyori-code-scanner
198 A4 ARCH001 K/feature/settings/screens/AgentGeneralSettingsScreens.kt:35 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-feature-settings
199 A4 ARCH001 K/feature/settings/screens/AgentGeneralSettingsScreens.kt:36 → com.kiyori.app.ai.components.LocalOpenKiyoriSystemPermissions operit-ui--com-kiyori-feature-settings
200 A4 ARCH001 K/feature/settings/screens/AgentGeneralSettingsScreens.kt:37 → com.kiyori.app.ai.shell.KiyoriHubRowDivider operit-ui--com-kiyori-feature-settings
201 A4 ARCH001 K/feature/settings/screens/AgentGeneralSettingsScreens.kt:38 → com.kiyori.app.ai.shell.KiyoriHubSettingsRow operit-ui--com-kiyori-feature-settings
202 A4 ARCH001 K/feature/settings/screens/AgentGeneralSettingsScreens.kt:39 → com.kiyori.app.ai.shell.KiyoriHubSettingsSection operit-ui--com-kiyori-feature-settings
203 A4 ARCH001 K/feature/settings/screens/AgentGeneralSettingsScreens.kt:40 → com.kiyori.app.ai.shell.KiyoriHubSwitchRow operit-ui--com-kiyori-feature-settings
204 A2 ARCH002 K/feature/settings/screens/AgentGeneralSettingsScreens.kt:48 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
205 A4 ARCH001 K/feature/settings/screens/AgentPersonalizationScreen.kt:43 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-feature-settings
206 A4 ARCH001 K/feature/settings/screens/AgentPersonalizationScreen.kt:44 → com.kiyori.app.ai.shell.KiyoriHubRowDivider operit-ui--com-kiyori-feature-settings
207 A4 ARCH001 K/feature/settings/screens/AgentPersonalizationScreen.kt:45 → com.kiyori.app.ai.shell.KiyoriHubSettingsRow operit-ui--com-kiyori-feature-settings
208 A4 ARCH001 K/feature/settings/screens/AgentPersonalizationScreen.kt:46 → com.kiyori.app.ai.shell.KiyoriHubSettingsSection operit-ui--com-kiyori-feature-settings
209 A4 ARCH001 K/feature/settings/screens/AgentPersonalizationScreen.kt:47 → com.kiyori.app.ai.shell.KiyoriHubSwitchRow operit-ui--com-kiyori-feature-settings
210 A2 ARCH002 K/feature/settings/screens/AgentPersonalizationScreen.kt:58 → com.kiyori.feature.settings.components.KiyoriSettingsChoiceChipsRow operit-ui--com-kiyori-feature-settings
211 A2 ARCH002 K/feature/settings/screens/ArtifactStorageSettingsScreen.kt:40 → com.kiyori.feature.settings.components.AssistantHeading operit-ui--com-kiyori-feature-settings
212 A2 ARCH002 K/feature/settings/screens/ArtifactStorageSettingsScreen.kt:41 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
213 A2 ARCH002 K/feature/settings/screens/ArtifactStorageSettingsScreen.kt:42 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
214 A2 ARCH002 K/feature/settings/screens/ArtifactStorageSettingsScreen.kt:43 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
215 A4 ARCH001 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:33 → com.kiyori.app.ai.shell.KiyoriHubSettingsRow operit-ui--com-kiyori-feature-settings
216 A4 ARCH001 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:34 → com.kiyori.app.ai.shell.KiyoriHubSettingsSection operit-ui--com-kiyori-feature-settings
217 A2 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:46 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
218 A2 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:47 → com.kiyori.feature.settings.components.KiyoriSettingsChoiceChipsRow operit-ui--com-kiyori-feature-settings
219 A5 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:48 → com.kiyori.feature.settings.screens.theme.ThemeSettingsBackgroundTab operit-ui--com-kiyori-feature-settings
220 A5 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:49 → com.kiyori.feature.settings.screens.theme.ThemeSettingsChatTab operit-ui--com-kiyori-feature-settings
221 A5 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:50 → com.kiyori.feature.settings.screens.theme.ThemeSettingsFontTab operit-ui--com-kiyori-feature-settings
222 A5 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:51 → com.kiyori.feature.settings.screens.theme.ThemeSettingsFooter operit-ui--com-kiyori-feature-settings
223 A5 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:52 → com.kiyori.feature.settings.screens.theme.ThemeSettingsInputTab operit-ui--com-kiyori-feature-settings
224 A5 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:53 → com.kiyori.feature.settings.screens.theme.ThemeSettingsInterfaceTab operit-ui--com-kiyori-feature-settings
225 A5 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:54 → com.kiyori.feature.settings.screens.theme.ThemeSettingsSchemesTab operit-ui--com-kiyori-feature-settings
226 A5 ARCH002 K/feature/settings/screens/ChatAppearanceSettingsScreens.kt:55 → com.kiyori.feature.settings.screens.theme.ThemeSettingsShared operit-ui--com-kiyori-feature-settings
227 A2 ARCH002 K/feature/settings/screens/ChatHistorySettingsScreen.kt:69 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
228 A2 ARCH002 K/feature/settings/screens/ChatHistorySettingsScreen.kt:70 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-settings
229 A2 ARCH002 K/feature/settings/screens/ChatHistorySettingsScreen.kt:71 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
230 A2 ARCH002 K/feature/settings/screens/ContextSummarySettingsScreen.kt:85 → com.kiyori.feature.settings.components.AssistantScopeBanner operit-ui--com-kiyori-feature-settings
231 A2 ARCH002 K/feature/settings/screens/ContextSummarySettingsScreen.kt:86 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
232 A2 ARCH002 K/feature/settings/screens/CustomEmojiManagementScreen.kt:49 → com.kiyori.feature.settings.components.AssistantHeading operit-ui--com-kiyori-feature-settings
233 A2 ARCH002 K/feature/settings/screens/CustomEmojiManagementScreen.kt:50 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-settings
234 A2 ARCH002 K/feature/settings/screens/CustomEmojiManagementScreen.kt:51 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-feature-settings
235 A2 ARCH002 K/feature/settings/screens/CustomEmojiManagementScreen.kt:52 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
236 A4 ARCH001 K/feature/settings/screens/EnvironmentVariablesScreen.kt:56 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-feature-settings
237 A4 ARCH001 K/feature/settings/screens/EnvironmentVariablesScreen.kt:57 → com.kiyori.app.ai.components.LocalOpenKiyoriNetworkProxy operit-ui--com-kiyori-feature-settings
238 A4 ARCH001 K/feature/settings/screens/EnvironmentVariablesScreen.kt:58 → com.kiyori.app.ai.shell.KiyoriHubRowDivider operit-ui--com-kiyori-feature-settings
239 A4 ARCH001 K/feature/settings/screens/EnvironmentVariablesScreen.kt:59 → com.kiyori.app.ai.shell.KiyoriHubSettingsRow operit-ui--com-kiyori-feature-settings
240 A4 ARCH001 K/feature/settings/screens/EnvironmentVariablesScreen.kt:60 → com.kiyori.app.ai.shell.KiyoriHubSettingsSection operit-ui--com-kiyori-feature-settings
241 A2 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:64 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-feature-settings
242 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:70 → com.kiyori.feature.extensions.screens.EnvironmentCommitFailureKind operit-ui--com-kiyori-feature-settings
243 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:71 → com.kiyori.feature.extensions.screens.EnvironmentCommitResult operit-ui--com-kiyori-feature-settings
244 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:72 → com.kiyori.feature.extensions.screens.PackageEnvironmentVariableGroup operit-ui--com-kiyori-feature-settings
245 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:73 → com.kiyori.feature.extensions.screens.PackageEnvironmentVariableItem operit-ui--com-kiyori-feature-settings
246 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:74 → com.kiyori.feature.extensions.screens.PackageEnvironmentVariableKey operit-ui--com-kiyori-feature-settings
247 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:75 → com.kiyori.feature.extensions.screens.applyCommittedEditsToBaseline operit-ui--com-kiyori-feature-settings
248 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:76 → com.kiyori.feature.extensions.screens.buildPackageEnvironmentCategories operit-ui--com-kiyori-feature-settings
249 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:77 → com.kiyori.feature.extensions.screens.commitDualStoreEnvironmentEdits operit-ui--com-kiyori-feature-settings
250 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:78 → com.kiyori.feature.extensions.screens.countConfiguredMultiKeys operit-ui--com-kiyori-feature-settings
251 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:79 → com.kiyori.feature.extensions.screens.distinctPackageEnvironmentVariableKeys operit-ui--com-kiyori-feature-settings
252 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:80 → com.kiyori.feature.extensions.screens.filterPackageEnvironmentVariableGroups operit-ui--com-kiyori-feature-settings
253 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:81 → com.kiyori.feature.extensions.screens.initialExpandedPackageNames operit-ui--com-kiyori-feature-settings
254 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:82 → com.kiyori.feature.extensions.screens.normalizePackageEnvironmentCategoryLabel operit-ui--com-kiyori-feature-settings
255 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:83 → com.kiyori.feature.extensions.screens.packageEnvironmentCategoryKey operit-ui--com-kiyori-feature-settings
256 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:84 → com.kiyori.feature.extensions.screens.packageEnvironmentEdits operit-ui--com-kiyori-feature-settings
257 A5 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:85 → com.kiyori.feature.extensions.screens.sortPackageEnvironmentVariableGroups operit-ui--com-kiyori-feature-settings
258 A2 ARCH002 K/feature/settings/screens/EnvironmentVariablesScreen.kt:86 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
259 A2 ARCH002 K/feature/settings/screens/ExternalHttpChatSettingsScreen.kt:91 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
260 A2 ARCH002 K/feature/settings/screens/ExternalHttpChatSettingsScreen.kt:92 → com.kiyori.feature.settings.components.AssistantScopeBanner operit-ui--com-kiyori-feature-settings
261 A2 ARCH002 K/feature/settings/screens/ExternalHttpChatSettingsScreen.kt:93 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
262 A2 ARCH002 K/feature/settings/screens/FunctionalConfigScreen.kt:48 → com.kiyori.feature.settings.components.AssistantHeading operit-ui--com-kiyori-feature-settings
263 A2 ARCH002 K/feature/settings/screens/FunctionalConfigScreen.kt:49 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
264 A2 ARCH002 K/feature/settings/screens/FunctionalConfigScreen.kt:50 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-settings
265 A2 ARCH002 K/feature/settings/screens/FunctionalConfigScreen.kt:51 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-feature-settings
266 A2 ARCH002 K/feature/settings/screens/LanguageSettingsScreen.kt:49 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
267 A2 ARCH002 K/feature/settings/screens/LanguageSettingsScreen.kt:50 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
268 A2 ARCH002 K/feature/settings/screens/LayoutAdjustmentSettingsScreen.kt:38 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
269 A2 ARCH002 K/feature/settings/screens/LayoutAdjustmentSettingsScreen.kt:39 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
270 A2 ARCH002 K/feature/settings/screens/LayoutAdjustmentSettingsScreen.kt:40 → com.kiyori.feature.settings.components.KiyoriSettingsChoiceChipsRow operit-ui--com-kiyori-feature-settings
271 A4 ARCH001 K/feature/settings/screens/MemorySettingsScreen.kt:58 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-feature-settings
272 A4 ARCH001 K/feature/settings/screens/MemorySettingsScreen.kt:59 → com.kiyori.app.ai.shell.KiyoriHubRowDivider operit-ui--com-kiyori-feature-settings
273 A4 ARCH001 K/feature/settings/screens/MemorySettingsScreen.kt:60 → com.kiyori.app.ai.shell.KiyoriHubSettingsRow operit-ui--com-kiyori-feature-settings
274 A4 ARCH001 K/feature/settings/screens/MemorySettingsScreen.kt:61 → com.kiyori.app.ai.shell.KiyoriHubSettingsSection operit-ui--com-kiyori-feature-settings
275 A4 ARCH001 K/feature/settings/screens/MemorySettingsScreen.kt:62 → com.kiyori.app.ai.shell.KiyoriHubSwitchRow operit-ui--com-kiyori-feature-settings
276 A5 ARCH002 K/feature/settings/screens/MemorySettingsScreen.kt:71 → com.kiyori.feature.knowledge.viewmodel.MemoryViewModel operit-ui--com-kiyori-feature-settings
277 A5 ARCH002 K/feature/settings/screens/MemorySettingsScreen.kt:72 → com.kiyori.feature.knowledge.viewmodel.MemoryViewModelFactory operit-ui--com-kiyori-feature-settings
278 A2 ARCH002 K/feature/settings/screens/MemorySettingsScreen.kt:73 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
279 A2 ARCH002 K/feature/settings/screens/MemorySettingsScreen.kt:74 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
280 A2 ARCH002 K/feature/settings/screens/MemorySettingsScreen.kt:75 → com.kiyori.feature.settings.components.KiyoriSettingsChoiceChipsRow operit-ui--com-kiyori-feature-settings
281 A2 ARCH002 K/feature/settings/screens/MnnModelDownloadScreen.kt:33 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-settings
282 A2 ARCH002 K/feature/settings/screens/MnnModelDownloadScreen.kt:34 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-feature-settings
283 A2 ARCH002 K/feature/settings/screens/MnnModelDownloadScreen.kt:35 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
284 A2 ARCH002 K/feature/settings/screens/MnnModelDownloadScreen.kt:36 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
285 A2 ARCH002 K/feature/settings/screens/ModelConfigScreen.kt:55 → com.kiyori.feature.settings.components.AssistantHeading operit-ui--com-kiyori-feature-settings
286 A2 ARCH002 K/feature/settings/screens/ModelConfigScreen.kt:56 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-settings
287 A2 ARCH002 K/feature/settings/screens/ModelConfigScreen.kt:57 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-feature-settings
288 A2 ARCH002 K/feature/settings/screens/ModelConfigScreen.kt:58 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
289 A2 ARCH002 K/feature/settings/screens/ModelConfigScreen.kt:59 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
290 A2 ARCH002 K/feature/settings/screens/ModelPromptsSettingsScreen.kt:82 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-settings
291 A2 ARCH002 K/feature/settings/screens/ModelPromptsSettingsScreen.kt:83 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-feature-settings
292 A2 ARCH002 K/feature/settings/screens/ModelPromptsSettingsScreen.kt:84 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
293 A2 ARCH002 K/feature/settings/screens/PersonaCardGenerationScreen.kt:48 → com.kiyori.feature.settings.components.AssistantHeading operit-ui--com-kiyori-feature-settings
294 A2 ARCH002 K/feature/settings/screens/PersonaCardGenerationScreen.kt:49 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
295 A4 ARCH001 K/feature/settings/screens/ScreenControlSettingsScreen.kt:57 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation operit-ui--com-kiyori-feature-settings
296 A4 ARCH001 K/feature/settings/screens/ScreenControlSettingsScreen.kt:58 → com.kiyori.app.ai.components.LocalOpenKiyoriSystemPermissions operit-ui--com-kiyori-feature-settings
297 A4 ARCH001 K/feature/settings/screens/ScreenControlSettingsScreen.kt:59 → com.kiyori.app.ai.shell.KiyoriHubRowDivider operit-ui--com-kiyori-feature-settings
298 A4 ARCH001 K/feature/settings/screens/ScreenControlSettingsScreen.kt:60 → com.kiyori.app.ai.shell.KiyoriHubSettingsRow operit-ui--com-kiyori-feature-settings
299 A4 ARCH001 K/feature/settings/screens/ScreenControlSettingsScreen.kt:61 → com.kiyori.app.ai.shell.KiyoriHubSettingsSection operit-ui--com-kiyori-feature-settings
300 A4 ARCH001 K/feature/settings/screens/ScreenControlSettingsScreen.kt:62 → com.kiyori.app.ai.shell.KiyoriHubSwitchRow operit-ui--com-kiyori-feature-settings
301 A2 ARCH002 K/feature/settings/screens/ScreenControlSettingsScreen.kt:74 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
302 A2 ARCH002 K/feature/settings/screens/ScreenControlSettingsScreen.kt:75 → com.kiyori.feature.settings.components.KiyoriSettingsChoiceChipsRow operit-ui--com-kiyori-feature-settings
303 A2 ARCH002 K/feature/settings/screens/SpeechToTextSettingsScreen.kt:60 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
304 A3 ARCH002 K/feature/settings/screens/SubagentSettingsScreen.kt:18 → com.kiyori.feature.chat.components.SubagentSettingsContent operit-ui--com-kiyori-feature-settings
305 A2 ARCH002 K/feature/settings/screens/TagMarketScreen.kt:34 → com.kiyori.feature.settings.components.AssistantHeading operit-ui--com-kiyori-feature-settings
306 A2 ARCH002 K/feature/settings/screens/TagMarketScreen.kt:35 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-settings
307 A2 ARCH002 K/feature/settings/screens/TagMarketScreen.kt:36 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-feature-settings
308 A2 ARCH002 K/feature/settings/screens/TagMarketScreen.kt:37 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
309 A2 ARCH002 K/feature/settings/screens/TokenUsageStatisticsScreen.kt:48 → com.kiyori.feature.settings.components.AssistantHeading operit-ui--com-kiyori-feature-settings
310 A2 ARCH002 K/feature/settings/screens/TokenUsageStatisticsScreen.kt:49 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-settings
311 A2 ARCH002 K/feature/settings/screens/TokenUsageStatisticsScreen.kt:50 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-feature-settings
312 A2 ARCH002 K/feature/settings/screens/TokenUsageStatisticsScreen.kt:51 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
313 A4 ARCH001 K/feature/settings/screens/ToolPermissionSettingsScreen.kt:41 → com.kiyori.app.ai.components.LocalOpenKiyoriSystemPermissions operit-ui--com-kiyori-feature-settings
314 A5 ARCH002 K/feature/settings/screens/ToolPermissionSettingsScreen.kt:58 → com.kiyori.feature.permissions.ToolPolicySnapshot operit-ui--com-kiyori-feature-settings
315 A2 ARCH002 K/feature/settings/screens/ToolPermissionSettingsScreen.kt:59 → com.kiyori.feature.settings.components.AssistantHeading operit-ui--com-kiyori-feature-settings
316 A2 ARCH002 K/feature/settings/screens/ToolPermissionSettingsScreen.kt:60 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
317 A2 ARCH002 K/feature/settings/screens/ToolPermissionSettingsScreen.kt:61 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-settings
318 A2 ARCH002 K/feature/settings/screens/ToolPermissionSettingsScreen.kt:62 → com.kiyori.feature.settings.components.AssistantSearch operit-ui--com-kiyori-feature-settings
319 A2 ARCH002 K/feature/settings/screens/ToolPermissionSettingsScreen.kt:63 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
320 A2 ARCH002 K/feature/settings/screens/ToolPermissionSettingsScreen.kt:64 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
321 A2 ARCH002 K/feature/settings/screens/ToolPermissionSettingsScreen.kt:65 → com.kiyori.feature.settings.components.KiyoriSettingsChoiceChipsRow operit-ui--com-kiyori-feature-settings
322 A2 ARCH002 K/feature/settings/screens/TtsEditorPanels.kt:28 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
323 A2 ARCH002 K/feature/settings/screens/TtsSettingsScreen.kt:36 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
324 A2 ARCH002 K/feature/settings/screens/TtsSettingsScreen.kt:37 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
325 A2 ARCH002 K/feature/settings/screens/TtsSettingsScreen.kt:38 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
326 A2 ARCH002 K/feature/settings/screens/UserPreferencesSettingsScreen.kt:74 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
327 A2 ARCH002 K/feature/settings/screens/UserPreferencesSettingsScreen.kt:75 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
328 A2 ARCH002 K/feature/settings/screens/WaifuModeSettingsScreen.kt:54 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
329 A2 ARCH002 K/feature/settings/screens/WaifuModeSettingsScreen.kt:55 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
330 A2 ARCH002 K/feature/settings/screens/backup/BackupSettingsTabs.kt:62 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
331 A2 ARCH002 K/feature/settings/screens/backup/BackupSettingsTabs.kt:63 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
332 A2 ARCH002 K/feature/settings/screens/backup/BackupSettingsTabs.kt:64 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
333 A2 ARCH002 K/feature/settings/screens/theme/ThemeSchemesTab.kt:73 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-feature-settings
334 A2 ARCH002 K/feature/settings/screens/theme/ThemeSchemesTab.kt:74 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
335 A2 ARCH002 K/feature/settings/screens/theme/ThemeSchemesTab.kt:75 → com.kiyori.feature.settings.components.KiyoriSettingsSectionCard operit-ui--com-kiyori-feature-settings
336 A2 ARCH002 K/feature/settings/screens/theme/ThemeSchemesTab.kt:76 → com.kiyori.feature.settings.components.KiyoriSettingsSectionDivider operit-ui--com-kiyori-feature-settings
337 A3 ARCH002 K/feature/settings/screens/theme/ThemeSnapshotPreview.kt:18 → com.kiyori.feature.chat.components.ChatStyle operit-ui--com-kiyori-feature-settings
338 A2 ARCH002 K/feature/settings/sections/AdvancedSettingsSection.kt:49 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
339 A2 ARCH002 K/feature/settings/sections/AdvancedSettingsSection.kt:50 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-settings
340 A2 ARCH002 K/feature/settings/sections/ModelParametersSection.kt:43 → com.kiyori.feature.settings.components.AssistantSections operit-ui--com-kiyori-feature-settings
341 A2 ARCH002 K/feature/toolbox/ToolboxGroupManager.kt:38 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-toolbox
342 A2 ARCH002 K/feature/toolbox/ToolboxLibrary.kt:34 → com.kiyori.feature.settings.components.AssistantNoMatches operit-ui--com-kiyori-feature-toolbox
343 A2 ARCH002 K/feature/toolbox/ToolboxLibrary.kt:35 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-feature-toolbox
344 A4 ARCH001 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:61 → com.kiyori.app.ai.shell.KiyoriSettingsDivider operit-ui--com-kiyori-feature-toolbox
345 A4 ARCH001 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:62 → com.kiyori.app.ai.shell.KiyoriSettingsGroupSection operit-ui--com-kiyori-feature-toolbox
346 A4 ARCH001 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:63 → com.kiyori.app.ai.shell.KiyoriSettingsRow operit-ui--com-kiyori-feature-toolbox
347 A4 ARCH001 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:64 → com.kiyori.app.ai.shell.KiyoriSettingsRowKind operit-ui--com-kiyori-feature-toolbox
348 A4 ARCH001 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:65 → com.kiyori.app.ai.shell.KiyoriSettingsSelection operit-ui--com-kiyori-feature-toolbox
349 A4 ARCH001 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:66 → com.kiyori.app.ai.shell.KiyoriSettingsSelectionOption operit-ui--com-kiyori-feature-toolbox
350 A4 ARCH001 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:67 → com.kiyori.app.ai.shell.KiyoriSettingsSelectionSheet operit-ui--com-kiyori-feature-toolbox
351 A5 ARCH002 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:73 → com.kiyori.feature.toolbox.screens.questionbank.DailyTrendPoint operit-ui--com-kiyori-feature-toolbox
352 A5 ARCH002 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:74 → com.kiyori.feature.toolbox.screens.questionbank.ImportPreviewReport operit-ui--com-kiyori-feature-toolbox
353 A5 ARCH002 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:75 → com.kiyori.feature.toolbox.screens.questionbank.QuestionBankParsers operit-ui--com-kiyori-feature-toolbox
354 A5 ARCH002 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:76 → com.kiyori.feature.toolbox.screens.questionbank.QuestionBankUiState operit-ui--com-kiyori-feature-toolbox
355 A5 ARCH002 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:77 → com.kiyori.feature.toolbox.screens.questionbank.QuestionBankVectorIndex operit-ui--com-kiyori-feature-toolbox
356 A5 ARCH002 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:78 → com.kiyori.feature.toolbox.screens.questionbank.QuestionBankWorkspace operit-ui--com-kiyori-feature-toolbox
357 A5 ARCH002 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt:79 → com.kiyori.feature.toolbox.screens.questionbank.RawQuestionInput operit-ui--com-kiyori-feature-toolbox
358 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:3 → com.kiyori.feature.toolbox.weather.data.provider.MetNorwayProvider operit-ui--com-kiyori-feature-toolbox
359 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:4 → com.kiyori.feature.toolbox.weather.data.provider.OpenMeteoProvider operit-ui--com-kiyori-feature-toolbox
360 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:5 → com.kiyori.feature.toolbox.weather.data.provider.QWeatherProvider operit-ui--com-kiyori-feature-toolbox
361 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:6 → com.kiyori.feature.toolbox.weather.domain.CityWeatherSlotState operit-ui--com-kiyori-feature-toolbox
362 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:7 → com.kiyori.feature.toolbox.weather.domain.WEATHER_AUTO_LOCATION_ID operit-ui--com-kiyori-feature-toolbox
363 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:8 → com.kiyori.feature.toolbox.weather.domain.WEATHER_DISPLAY_STALE_AGE_MILLIS operit-ui--com-kiyori-feature-toolbox
364 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:9 → com.kiyori.feature.toolbox.weather.domain.WEATHER_FRESH_CACHE_MAX_AGE_MILLIS operit-ui--com-kiyori-feature-toolbox
365 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:10 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-ui--com-kiyori-feature-toolbox
366 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:11 → com.kiyori.feature.toolbox.weather.domain.WeatherFailureReason operit-ui--com-kiyori-feature-toolbox
367 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:12 → com.kiyori.feature.toolbox.weather.domain.WeatherHomeSummary operit-ui--com-kiyori-feature-toolbox
368 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:13 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
369 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:14 → com.kiyori.feature.toolbox.weather.domain.WeatherSourceMode operit-ui--com-kiyori-feature-toolbox
370 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCachePolicy.kt:15 → com.kiyori.feature.toolbox.weather.domain.WeatherWorkspaceState operit-ui--com-kiyori-feature-toolbox
371 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:8 → com.kiyori.feature.toolbox.weather.data.provider.doubleOrNull operit-ui--com-kiyori-feature-toolbox
372 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:9 → com.kiyori.feature.toolbox.weather.data.provider.intOrNull operit-ui--com-kiyori-feature-toolbox
373 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:10 → com.kiyori.feature.toolbox.weather.data.provider.stringOrNull operit-ui--com-kiyori-feature-toolbox
374 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:11 → com.kiyori.feature.toolbox.weather.domain.AirPollutant operit-ui--com-kiyori-feature-toolbox
375 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:12 → com.kiyori.feature.toolbox.weather.domain.AirQualityInfo operit-ui--com-kiyori-feature-toolbox
376 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:13 → com.kiyori.feature.toolbox.weather.domain.AlertSeverity operit-ui--com-kiyori-feature-toolbox
377 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:14 → com.kiyori.feature.toolbox.weather.domain.AstroInfo operit-ui--com-kiyori-feature-toolbox
378 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:15 → com.kiyori.feature.toolbox.weather.domain.CurrentWeather operit-ui--com-kiyori-feature-toolbox
379 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:16 → com.kiyori.feature.toolbox.weather.domain.DailyForecastItem operit-ui--com-kiyori-feature-toolbox
380 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:17 → com.kiyori.feature.toolbox.weather.domain.HourlyForecastItem operit-ui--com-kiyori-feature-toolbox
381 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:18 → com.kiyori.feature.toolbox.weather.domain.LifeIndex operit-ui--com-kiyori-feature-toolbox
382 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:19 → com.kiyori.feature.toolbox.weather.domain.MinutelyPoint operit-ui--com-kiyori-feature-toolbox
383 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:20 → com.kiyori.feature.toolbox.weather.domain.WeatherPrecipitation operit-ui--com-kiyori-feature-toolbox
384 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:21 → com.kiyori.feature.toolbox.weather.domain.WEATHER_AUTO_LOCATION_ID operit-ui--com-kiyori-feature-toolbox
385 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:22 → com.kiyori.feature.toolbox.weather.domain.WEATHER_BUNDLE_SCHEMA_VERSION operit-ui--com-kiyori-feature-toolbox
386 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:23 → com.kiyori.feature.toolbox.weather.domain.WeatherAlert operit-ui--com-kiyori-feature-toolbox
387 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:24 → com.kiyori.feature.toolbox.weather.domain.WeatherAttribution operit-ui--com-kiyori-feature-toolbox
388 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:25 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-ui--com-kiyori-feature-toolbox
389 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:26 → com.kiyori.feature.toolbox.weather.domain.WeatherCondition operit-ui--com-kiyori-feature-toolbox
390 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:27 → com.kiyori.feature.toolbox.weather.domain.WeatherHomeSummary operit-ui--com-kiyori-feature-toolbox
391 A1 ARCH002 K/feature/toolbox/weather/data/WeatherCacheStore.kt:28 → com.kiyori.feature.toolbox.weather.domain.isValidWeatherTemperature operit-ui--com-kiyori-feature-toolbox
392 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:9 → com.kiyori.feature.toolbox.weather.data.provider.QWeatherHostPolicy operit-ui--com-kiyori-feature-toolbox
393 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:10 → com.kiyori.feature.toolbox.weather.data.provider.doubleOrNull operit-ui--com-kiyori-feature-toolbox
394 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:11 → com.kiyori.feature.toolbox.weather.data.provider.stringOrNull operit-ui--com-kiyori-feature-toolbox
395 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:12 → com.kiyori.feature.toolbox.weather.domain.PressureUnit operit-ui--com-kiyori-feature-toolbox
396 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:13 → com.kiyori.feature.toolbox.weather.domain.QWeatherCredentialStatus operit-ui--com-kiyori-feature-toolbox
397 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:14 → com.kiyori.feature.toolbox.weather.domain.TemperatureUnit operit-ui--com-kiyori-feature-toolbox
398 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:15 → com.kiyori.feature.toolbox.weather.domain.WEATHER_AUTO_LOCATION_ID operit-ui--com-kiyori-feature-toolbox
399 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:16 → com.kiyori.feature.toolbox.weather.domain.WeatherConfig operit-ui--com-kiyori-feature-toolbox
400 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:17 → com.kiyori.feature.toolbox.weather.domain.WeatherCoordinates operit-ui--com-kiyori-feature-toolbox
401 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:18 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
402 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:19 → com.kiyori.feature.toolbox.weather.domain.WeatherSourceMode operit-ui--com-kiyori-feature-toolbox
403 A1 ARCH002 K/feature/toolbox/weather/data/WeatherConfigStore.kt:20 → com.kiyori.feature.toolbox.weather.domain.WindSpeedUnit operit-ui--com-kiyori-feature-toolbox
404 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:15 → com.kiyori.feature.toolbox.weather.data.provider.QWeatherProvider operit-ui--com-kiyori-feature-toolbox
405 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:16 → com.kiyori.feature.toolbox.weather.data.provider.doubleOrNull operit-ui--com-kiyori-feature-toolbox
406 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:17 → com.kiyori.feature.toolbox.weather.data.provider.stringOrNull operit-ui--com-kiyori-feature-toolbox
407 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:18 → com.kiyori.feature.toolbox.weather.domain.WEATHER_AUTO_LOCATION_ID operit-ui--com-kiyori-feature-toolbox
408 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:19 → com.kiyori.feature.toolbox.weather.domain.WEATHER_LAST_KNOWN_LOCATION_MAX_AGE_MILLIS operit-ui--com-kiyori-feature-toolbox
409 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:20 → com.kiyori.feature.toolbox.weather.domain.WEATHER_STALE_LOCATION_MAX_AGE_MILLIS operit-ui--com-kiyori-feature-toolbox
410 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:21 → com.kiyori.feature.toolbox.weather.domain.WeatherCoordinates operit-ui--com-kiyori-feature-toolbox
411 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:22 → com.kiyori.feature.toolbox.weather.domain.WeatherFailureReason operit-ui--com-kiyori-feature-toolbox
412 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:23 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
413 A1 ARCH002 K/feature/toolbox/weather/data/WeatherLocationResolver.kt:24 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
414 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:5 → com.kiyori.feature.toolbox.weather.data.provider.MetNorwayProvider operit-ui--com-kiyori-feature-toolbox
415 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:6 → com.kiyori.feature.toolbox.weather.data.provider.OpenMeteoProvider operit-ui--com-kiyori-feature-toolbox
416 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:7 → com.kiyori.feature.toolbox.weather.data.provider.QWeatherProvider operit-ui--com-kiyori-feature-toolbox
417 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:8 → com.kiyori.feature.toolbox.weather.data.provider.WeatherProviderException operit-ui--com-kiyori-feature-toolbox
418 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:9 → com.kiyori.feature.toolbox.weather.domain.AirQualityInfo operit-ui--com-kiyori-feature-toolbox
419 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:10 → com.kiyori.feature.toolbox.weather.domain.CityWeatherSlotState operit-ui--com-kiyori-feature-toolbox
420 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:11 → com.kiyori.feature.toolbox.weather.domain.DailyForecastItem operit-ui--com-kiyori-feature-toolbox
421 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:12 → com.kiyori.feature.toolbox.weather.domain.HourlyForecastItem operit-ui--com-kiyori-feature-toolbox
422 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:13 → com.kiyori.feature.toolbox.weather.domain.LifeIndex operit-ui--com-kiyori-feature-toolbox
423 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:14 → com.kiyori.feature.toolbox.weather.domain.MinutelyPrecipitation operit-ui--com-kiyori-feature-toolbox
424 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:15 → com.kiyori.feature.toolbox.weather.domain.PressureUnit operit-ui--com-kiyori-feature-toolbox
425 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:16 → com.kiyori.feature.toolbox.weather.domain.QWeatherConnectivityResult operit-ui--com-kiyori-feature-toolbox
426 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:17 → com.kiyori.feature.toolbox.weather.domain.TemperatureUnit operit-ui--com-kiyori-feature-toolbox
427 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:18 → com.kiyori.feature.toolbox.weather.domain.WEATHER_AUTO_LOCATION_ID operit-ui--com-kiyori-feature-toolbox
428 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:19 → com.kiyori.feature.toolbox.weather.domain.WeatherCityPolicy operit-ui--com-kiyori-feature-toolbox
429 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:20 → com.kiyori.feature.toolbox.weather.domain.WeatherAlert operit-ui--com-kiyori-feature-toolbox
430 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:21 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-ui--com-kiyori-feature-toolbox
431 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:22 → com.kiyori.feature.toolbox.weather.domain.WeatherConfig operit-ui--com-kiyori-feature-toolbox
432 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:23 → com.kiyori.feature.toolbox.weather.domain.WeatherCoordinates operit-ui--com-kiyori-feature-toolbox
433 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:24 → com.kiyori.feature.toolbox.weather.domain.WeatherDiagnostics operit-ui--com-kiyori-feature-toolbox
434 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:25 → com.kiyori.feature.toolbox.weather.domain.WeatherFailureReason operit-ui--com-kiyori-feature-toolbox
435 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:26 → com.kiyori.feature.toolbox.weather.domain.WeatherHomeSummary operit-ui--com-kiyori-feature-toolbox
436 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:27 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
437 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:28 → com.kiyori.feature.toolbox.weather.domain.WeatherSourceMode operit-ui--com-kiyori-feature-toolbox
438 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:29 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
439 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:30 → com.kiyori.feature.toolbox.weather.domain.WeatherWorkspaceState operit-ui--com-kiyori-feature-toolbox
440 A1 ARCH002 K/feature/toolbox/weather/data/WeatherRepository.kt:31 → com.kiyori.feature.toolbox.weather.domain.WindSpeedUnit operit-ui--com-kiyori-feature-toolbox
441 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:5 → com.kiyori.feature.toolbox.weather.data.WeatherHttpClient operit-ui--com-kiyori-feature-toolbox
442 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:6 → com.kiyori.feature.toolbox.weather.domain.CurrentWeather operit-ui--com-kiyori-feature-toolbox
443 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:7 → com.kiyori.feature.toolbox.weather.domain.DailyForecastItem operit-ui--com-kiyori-feature-toolbox
444 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:8 → com.kiyori.feature.toolbox.weather.domain.HourlyForecastItem operit-ui--com-kiyori-feature-toolbox
445 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:9 → com.kiyori.feature.toolbox.weather.domain.WeatherAttribution operit-ui--com-kiyori-feature-toolbox
446 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:10 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-ui--com-kiyori-feature-toolbox
447 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:11 → com.kiyori.feature.toolbox.weather.domain.WeatherCondition operit-ui--com-kiyori-feature-toolbox
448 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:12 → com.kiyori.feature.toolbox.weather.domain.WeatherFailureReason operit-ui--com-kiyori-feature-toolbox
449 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:13 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
450 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:14 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
451 A1 ARCH002 K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt:15 → com.kiyori.feature.toolbox.weather.domain.isValidWeatherTemperature operit-ui--com-kiyori-feature-toolbox
452 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:6 → com.kiyori.feature.toolbox.weather.data.WeatherHttpClient operit-ui--com-kiyori-feature-toolbox
453 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:7 → com.kiyori.feature.toolbox.weather.data.weatherResult operit-ui--com-kiyori-feature-toolbox
454 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:8 → com.kiyori.feature.toolbox.weather.domain.AirPollutant operit-ui--com-kiyori-feature-toolbox
455 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:9 → com.kiyori.feature.toolbox.weather.domain.AirQualityInfo operit-ui--com-kiyori-feature-toolbox
456 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:10 → com.kiyori.feature.toolbox.weather.domain.AstroInfo operit-ui--com-kiyori-feature-toolbox
457 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:11 → com.kiyori.feature.toolbox.weather.domain.CurrentWeather operit-ui--com-kiyori-feature-toolbox
458 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:12 → com.kiyori.feature.toolbox.weather.domain.DailyForecastItem operit-ui--com-kiyori-feature-toolbox
459 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:13 → com.kiyori.feature.toolbox.weather.domain.HourlyForecastItem operit-ui--com-kiyori-feature-toolbox
460 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:14 → com.kiyori.feature.toolbox.weather.domain.WeatherAttribution operit-ui--com-kiyori-feature-toolbox
461 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:15 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-ui--com-kiyori-feature-toolbox
462 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:16 → com.kiyori.feature.toolbox.weather.domain.WeatherCondition operit-ui--com-kiyori-feature-toolbox
463 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:17 → com.kiyori.feature.toolbox.weather.domain.WeatherCoordinates operit-ui--com-kiyori-feature-toolbox
464 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:18 → com.kiyori.feature.toolbox.weather.domain.WeatherFailureReason operit-ui--com-kiyori-feature-toolbox
465 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:19 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
466 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:20 → com.kiyori.feature.toolbox.weather.domain.WeatherTimeline operit-ui--com-kiyori-feature-toolbox
467 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:21 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
468 A1 ARCH002 K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt:22 → com.kiyori.feature.toolbox.weather.domain.isValidWeatherTemperature operit-ui--com-kiyori-feature-toolbox
469 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:6 → com.kiyori.feature.toolbox.weather.data.WeatherHttpClient operit-ui--com-kiyori-feature-toolbox
470 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:7 → com.kiyori.feature.toolbox.weather.data.weatherResult operit-ui--com-kiyori-feature-toolbox
471 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:9 → com.kiyori.feature.toolbox.weather.domain.AirPollutant operit-ui--com-kiyori-feature-toolbox
472 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:10 → com.kiyori.feature.toolbox.weather.domain.AirQualityInfo operit-ui--com-kiyori-feature-toolbox
473 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:11 → com.kiyori.feature.toolbox.weather.domain.AlertSeverity operit-ui--com-kiyori-feature-toolbox
474 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:12 → com.kiyori.feature.toolbox.weather.domain.AstroInfo operit-ui--com-kiyori-feature-toolbox
475 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:13 → com.kiyori.feature.toolbox.weather.domain.CurrentWeather operit-ui--com-kiyori-feature-toolbox
476 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:14 → com.kiyori.feature.toolbox.weather.domain.DailyForecastItem operit-ui--com-kiyori-feature-toolbox
477 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:15 → com.kiyori.feature.toolbox.weather.domain.HourlyForecastItem operit-ui--com-kiyori-feature-toolbox
478 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:16 → com.kiyori.feature.toolbox.weather.domain.LifeIndex operit-ui--com-kiyori-feature-toolbox
479 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:17 → com.kiyori.feature.toolbox.weather.domain.MinutelyPoint operit-ui--com-kiyori-feature-toolbox
480 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:18 → com.kiyori.feature.toolbox.weather.domain.MinutelyPrecipitation operit-ui--com-kiyori-feature-toolbox
481 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:19 → com.kiyori.feature.toolbox.weather.domain.WeatherPrecipitation operit-ui--com-kiyori-feature-toolbox
482 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:20 → com.kiyori.feature.toolbox.weather.domain.QWeatherConnectivityResult operit-ui--com-kiyori-feature-toolbox
483 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:21 → com.kiyori.feature.toolbox.weather.domain.WeatherAlert operit-ui--com-kiyori-feature-toolbox
484 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:22 → com.kiyori.feature.toolbox.weather.domain.WeatherAttribution operit-ui--com-kiyori-feature-toolbox
485 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:23 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-ui--com-kiyori-feature-toolbox
486 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:24 → com.kiyori.feature.toolbox.weather.domain.WeatherCondition operit-ui--com-kiyori-feature-toolbox
487 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:25 → com.kiyori.feature.toolbox.weather.domain.WeatherCoordinates operit-ui--com-kiyori-feature-toolbox
488 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:26 → com.kiyori.feature.toolbox.weather.domain.WeatherFailureReason operit-ui--com-kiyori-feature-toolbox
489 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:27 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
490 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:28 → com.kiyori.feature.toolbox.weather.domain.WeatherTimeline operit-ui--com-kiyori-feature-toolbox
491 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:29 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
492 A1 ARCH002 K/feature/toolbox/weather/data/provider/QWeatherProvider.kt:30 → com.kiyori.feature.toolbox.weather.domain.isValidWeatherTemperature operit-ui--com-kiyori-feature-toolbox
493 A1 ARCH002 K/feature/toolbox/weather/data/provider/WeatherProvider.kt:3 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-ui--com-kiyori-feature-toolbox
494 A1 ARCH002 K/feature/toolbox/weather/data/provider/WeatherProvider.kt:4 → com.kiyori.feature.toolbox.weather.domain.WeatherFailureReason operit-ui--com-kiyori-feature-toolbox
495 A1 ARCH002 K/feature/toolbox/weather/data/provider/WeatherProvider.kt:5 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
496 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:88 → com.kiyori.feature.toolbox.weather.data.WeatherLocationResolver operit-ui--com-kiyori-feature-toolbox
497 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:89 → com.kiyori.feature.toolbox.weather.data.WeatherRepository operit-ui--com-kiyori-feature-toolbox
498 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:90 → com.kiyori.feature.toolbox.weather.domain.CityWeatherSlotState operit-ui--com-kiyori-feature-toolbox
499 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:91 → com.kiyori.feature.toolbox.weather.domain.WEATHER_AUTO_LOCATION_ID operit-ui--com-kiyori-feature-toolbox
500 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:92 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-ui--com-kiyori-feature-toolbox
501 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:93 → com.kiyori.feature.toolbox.weather.domain.WeatherCondition operit-ui--com-kiyori-feature-toolbox
502 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:94 → com.kiyori.feature.toolbox.weather.domain.WeatherFailureReason operit-ui--com-kiyori-feature-toolbox
503 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:95 → com.kiyori.feature.toolbox.weather.domain.WeatherSourceMode operit-ui--com-kiyori-feature-toolbox
504 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:96 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
505 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:97 → com.kiyori.feature.toolbox.weather.domain.WeatherWorkspaceState operit-ui--com-kiyori-feature-toolbox
506 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:436 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
507 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:592 → com.kiyori.feature.toolbox.weather.domain.TemperatureUnit operit-ui--com-kiyori-feature-toolbox
508 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherAppScreen.kt:762 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
509 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCharts.kt:52 → com.kiyori.feature.toolbox.weather.domain.HourlyForecastItem operit-ui--com-kiyori-feature-toolbox
510 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCharts.kt:53 → com.kiyori.feature.toolbox.weather.domain.MinutelyPrecipitation operit-ui--com-kiyori-feature-toolbox
511 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCharts.kt:54 → com.kiyori.feature.toolbox.weather.domain.TemperatureUnit operit-ui--com-kiyori-feature-toolbox
512 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCharts.kt:55 → com.kiyori.feature.toolbox.weather.domain.WeatherPrecipitation operit-ui--com-kiyori-feature-toolbox
513 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCharts.kt:56 → com.kiyori.feature.toolbox.weather.domain.WeatherTimeline operit-ui--com-kiyori-feature-toolbox
514 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCharts.kt:57 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
515 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCharts.kt:58 → com.kiyori.feature.toolbox.weather.domain.WindSpeedUnit operit-ui--com-kiyori-feature-toolbox
516 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:67 → com.kiyori.feature.toolbox.weather.data.WeatherLocationResolver operit-ui--com-kiyori-feature-toolbox
517 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:68 → com.kiyori.feature.toolbox.weather.data.WeatherRepository operit-ui--com-kiyori-feature-toolbox
518 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:69 → com.kiyori.feature.toolbox.weather.domain.CityWeatherSlotState operit-ui--com-kiyori-feature-toolbox
519 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:70 → com.kiyori.feature.toolbox.weather.domain.TemperatureUnit operit-ui--com-kiyori-feature-toolbox
520 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:71 → com.kiyori.feature.toolbox.weather.domain.WEATHER_AUTO_LOCATION_ID operit-ui--com-kiyori-feature-toolbox
521 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:72 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-ui--com-kiyori-feature-toolbox
522 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:73 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
523 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:74 → com.kiyori.feature.toolbox.weather.domain.WeatherWorkspaceState operit-ui--com-kiyori-feature-toolbox
524 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:77 → com.kiyori.feature.toolbox.weather.domain.WeatherCityPolicy operit-ui--com-kiyori-feature-toolbox
525 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherConditionArt.kt:24 → com.kiyori.feature.toolbox.weather.domain.WeatherCondition operit-ui--com-kiyori-feature-toolbox
526 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherConditionArt.kt:25 → com.kiyori.feature.toolbox.weather.domain.WeatherVisualCategory operit-ui--com-kiyori-feature-toolbox
527 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:60 → com.kiyori.feature.toolbox.weather.domain.AirQualityInfo operit-ui--com-kiyori-feature-toolbox
528 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:61 → com.kiyori.feature.toolbox.weather.domain.DailyForecastItem operit-ui--com-kiyori-feature-toolbox
529 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:62 → com.kiyori.feature.toolbox.weather.domain.LifeIndex operit-ui--com-kiyori-feature-toolbox
530 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:63 → com.kiyori.feature.toolbox.weather.domain.PressureUnit operit-ui--com-kiyori-feature-toolbox
531 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:64 → com.kiyori.feature.toolbox.weather.domain.TemperatureUnit operit-ui--com-kiyori-feature-toolbox
532 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:65 → com.kiyori.feature.toolbox.weather.domain.WeatherAlert operit-ui--com-kiyori-feature-toolbox
533 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:66 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-ui--com-kiyori-feature-toolbox
534 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:67 → com.kiyori.feature.toolbox.weather.domain.WeatherTimeline operit-ui--com-kiyori-feature-toolbox
535 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:68 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
536 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherDetailCards.kt:69 → com.kiyori.feature.toolbox.weather.domain.WindSpeedUnit operit-ui--com-kiyori-feature-toolbox
537 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:64 → com.kiyori.feature.toolbox.weather.data.WeatherRepository operit-ui--com-kiyori-feature-toolbox
538 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:65 → com.kiyori.feature.toolbox.weather.data.provider.QWeatherHostPolicy operit-ui--com-kiyori-feature-toolbox
539 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:66 → com.kiyori.feature.toolbox.weather.domain.PressureUnit operit-ui--com-kiyori-feature-toolbox
540 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:67 → com.kiyori.feature.toolbox.weather.domain.QWeatherConnectivityResult operit-ui--com-kiyori-feature-toolbox
541 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:68 → com.kiyori.feature.toolbox.weather.domain.TemperatureUnit operit-ui--com-kiyori-feature-toolbox
542 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:69 → com.kiyori.feature.toolbox.weather.domain.WeatherSourceMode operit-ui--com-kiyori-feature-toolbox
543 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:70 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-ui--com-kiyori-feature-toolbox
544 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:71 → com.kiyori.feature.toolbox.weather.domain.WeatherWorkspaceState operit-ui--com-kiyori-feature-toolbox
545 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:72 → com.kiyori.feature.toolbox.weather.domain.WindSpeedUnit operit-ui--com-kiyori-feature-toolbox
546 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherTheme.kt:5 → com.kiyori.feature.toolbox.weather.domain.AlertSeverity operit-ui--com-kiyori-feature-toolbox
547 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherTheme.kt:6 → com.kiyori.feature.toolbox.weather.domain.WeatherCondition operit-ui--com-kiyori-feature-toolbox
548 A1 ARCH002 K/feature/toolbox/weather/ui/WeatherTheme.kt:7 → com.kiyori.feature.toolbox.weather.domain.WeatherVisualCategory operit-ui--com-kiyori-feature-toolbox
549 A5 ARCH004 K/integration/ai/accounts/AntigravityAccountOwner.kt:20 → com.kiyori.engine.ipc.IAntigravityEvents kiyori-integration-operit
550 A5 ARCH004 K/integration/ai/accounts/AntigravityAccountOwner.kt:21 → com.kiyori.engine.ipc.IAntigravityRuntime kiyori-integration-operit
551 A5 ARCH004 K/integration/ai/accounts/AntigravityAccountOwner.kt:22 → com.kiyori.engine.ipc.antigravity. kiyori-integration-operit
552 A5 ARCH004 K/integration/ai/accounts/AntigravityAccountOwner.kt:23 → com.kiyori.engine.ipc.antigravity.Result kiyori-integration-operit
553 A5 ARCH004 K/integration/ai/accounts/AntigravityAccountOwner.kt:169 → com.kiyori.engine.ipc.antigravity.AntigravityQuota kiyori-integration-operit
554 A5 ARCH004 K/integration/ai/accounts/AntigravityBinding.kt:9 → com.kiyori.engine.ipc.antigravity. kiyori-integration-operit
555 A5 ARCH004 K/integration/ai/accounts/DefaultConnectionDirectory.kt:53 → com.kiyori.engine.ipc.antigravity.Operation.LOGOUT kiyori-integration-operit
556 A5 ARCH004 K/integration/ai/accounts/DefaultConnectionDirectory.kt:61 → com.kiyori.engine.ipc.antigravity.Operation.LOGOUT kiyori-integration-operit
557 A5 ARCH004 K/integration/ai/engines/ModelDirectory.kt:387 → com.kiyori.engine.ipc.antigravity.AntigravityCatalogSnapshot kiyori-integration-operit
558 A5 ARCH004 K/integration/ai/engines/RuntimeSandboxStorageRepository.kt:7 → com.kiyori.engine.ipc.SandboxCleanupResult kiyori-integration-operit
559 A5 ARCH004 K/integration/ai/engines/RuntimeSandboxStorageRepository.kt:8 → com.kiyori.engine.ipc.SandboxDirListing kiyori-integration-operit
560 A5 ARCH004 K/integration/ai/engines/RuntimeSandboxStorageRepository.kt:9 → com.kiyori.engine.ipc.SandboxFilesystemContract kiyori-integration-operit
561 A5 ARCH004 K/integration/ai/engines/RuntimeSandboxStorageRepository.kt:10 → com.kiyori.engine.ipc.SandboxFsOpResult kiyori-integration-operit
562 A5 ARCH004 K/integration/ai/engines/RuntimeSandboxStorageRepository.kt:11 → com.kiyori.engine.ipc.SandboxPathStat kiyori-integration-operit
563 A5 ARCH004 K/integration/ai/engines/RuntimeSandboxStorageRepository.kt:12 → com.kiyori.engine.ipc.SandboxStorageContract kiyori-integration-operit
564 A5 ARCH004 K/integration/ai/engines/RuntimeSandboxStorageRepository.kt:13 → com.kiyori.engine.ipc.SandboxStorageSnapshot kiyori-integration-operit
565 A5 ARCH005 K/integration/imagegeneration/NightmareLauncher.kt:15 → com.ai.assistance.operit.R.string.ks_unsupported kiyori-nightmare-integration
566 A5 ARCH005 K/integration/reading/KiyoriReaderChrome.kt:16 → com.kiyori.design.theme.KiyoriSurfaceTokens kiyori-reader-chrome-integration
567 A5 ARCH005 K/integration/reading/KiyoriReaderChrome.kt:17 → com.kiyori.design.theme.kiyoriMistBackdropColors kiyori-reader-chrome-integration
568 A5 ARCH005 K/integration/reading/KiyoriReaderChrome.kt:18 → com.kiyori.design.theme.resolveKiyoriMistBackdropColors kiyori-reader-chrome-integration
569 A5 ARCH005 K/integration/reading/KiyoriReaderChrome.kt:28 → com.kiyori.design.theme.KiyoriResolvedAppearance kiyori-reader-chrome-integration
570 A5 ARCH005 K/integration/reading/KiyoriReaderChrome.kt:41 → com.kiyori.design.theme.LocalKiyoriResolvedAppearance kiyori-reader-chrome-integration
571 A5 ARCH005 K/integration/reading/KiyoriReaderChrome.kt:54 → com.kiyori.design.theme.LocalLiquidGlassBackdrop kiyori-reader-chrome-integration
572 A5 ARCH005 K/integration/reading/ReaderLauncher.kt:44 → com.kiyori.integration.imagegeneration.KiyoriImageGenerationAppearance.applyTo kiyori-reader-launch-integration
573 A4 ARCH005 K/integration/webtoapp/WebToAppAppearanceActivity.kt:15 → com.kiyori.app.ai.components.KiyoriEmbeddedSettingsNavigation kiyori-webtoapp-integration
574 A4 ARCH005 K/integration/webtoapp/WebToAppAppearanceActivity.kt:16 → com.kiyori.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation kiyori-webtoapp-integration
575 A4 ARCH005 K/integration/webtoapp/WebToAppAppearanceActivity.kt:18 → com.kiyori.app.ai.shell.KiyoriAppearanceSettingsAction kiyori-webtoapp-integration
576 A4 ARCH005 K/integration/webtoapp/WebToAppAppearanceActivity.kt:19 → com.kiyori.app.ai.shell.KiyoriAppearanceSettingsPage kiyori-webtoapp-integration
577 A5 ARCH005 K/integration/webtoapp/WebToAppAppearanceActivity.kt:22 → com.kiyori.feature.settings.screens.GlobalFontSettingsScreen kiyori-webtoapp-integration
578 A5 ARCH005 K/integration/webtoapp/WebToAppAppearanceActivity.kt:23 → com.kiyori.feature.settings.screens.LanguageSettingsScreen kiyori-webtoapp-integration
579 A5 ARCH005 K/platform/engines/EncryptedQuotaStore.kt:7 → com.kiyori.runtime.engines.codex.CodexQuotaView kiyori-platform-engines
580 A5 ARCH005 K/platform/engines/LocalEngineLinkStore.kt:561 → com.kiyori.runtime.engines.codex.CodexRateLimitSnapshot kiyori-platform-engines
581 A5 ARCH005 K/platform/engines/LocalEngineLinkStore.kt:568 → com.kiyori.runtime.engines.codex.CodexRateLimitSnapshot kiyori-platform-engines
582 A5 ARCH005 K/platform/engines/antigravity/AntigravityRuntimeConnector.kt:10 → com.ai.assistance.operit.BuildConfig kiyori-platform-engines
583 A5 ARCH005 K/platform/engines/antigravity/AntigravityRuntimeConnector.kt:21 → com.kiyori.integration.ai.accounts.AntigravityBinding kiyori-platform-engines
584 A5 ARCH005 K/platform/engines/antigravity/AntigravityRuntimeConnector.kt:22 → com.kiyori.integration.ai.accounts.AntigravityInstallation kiyori-platform-engines
585 A5 ARCH005 K/platform/engines/market/ExternalEcosystemMarkets.kt:3 → com.kiyori.runtime.engines.codex.CodexRpcPeer kiyori-platform-engines
586 A5 ARCH005 K/platform/storage/WorkspaceAccessResolver.kt:8 → com.kiyori.data.engines.WorkspaceRootRepository kiyori-platform
587 A5 ARCH005 K/runtime/engines/acp/AcpHostTools.kt:5 → com.kiyori.integration.http.ExternalChatRequestBodyReader kiyori-runtime-engines
588 A5 ARCH005 K/runtime/engines/acp/AntigravityEngineAdapter.kt:19 → com.kiyori.integration.ai.accounts.AntigravityAccountOwner kiyori-runtime-engines
589 A5 ARCH005 K/runtime/engines/codex/CodexEngineAdapter.kt:1873 → com.kiyori.integration.ai.engines.ConversationTools kiyori-runtime-engines
590 A4 ARCH001 K/runtime/tools/SystemAndUiToolRegistrations.kt:67 → com.kiyori.app.ai.navigation.AppRouterGateway.navigate operit-core--com-kiyori-runtime-tools
591 A5 ARCH002 K/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:18 → com.kiyori.engine.ipc.SandboxFilesystemContract operit-core--com-kiyori-runtime-tools
592 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:7 → com.kiyori.feature.toolbox.weather.data.WeatherHttpClient operit-core--com-kiyori-runtime-tools
593 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:8 → com.kiyori.feature.toolbox.weather.data.WeatherRepository operit-core--com-kiyori-runtime-tools
594 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:9 → com.kiyori.feature.toolbox.weather.data.provider.WeatherProviderException operit-core--com-kiyori-runtime-tools
595 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:10 → com.kiyori.feature.toolbox.weather.domain.AirQualityInfo operit-core--com-kiyori-runtime-tools
596 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:11 → com.kiyori.feature.toolbox.weather.domain.CurrentWeather operit-core--com-kiyori-runtime-tools
597 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:12 → com.kiyori.feature.toolbox.weather.domain.DailyForecastItem operit-core--com-kiyori-runtime-tools
598 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:13 → com.kiyori.feature.toolbox.weather.domain.HourlyForecastItem operit-core--com-kiyori-runtime-tools
599 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:14 → com.kiyori.feature.toolbox.weather.domain.LifeIndex operit-core--com-kiyori-runtime-tools
600 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:15 → com.kiyori.feature.toolbox.weather.domain.MinutelyPrecipitation operit-core--com-kiyori-runtime-tools
601 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:16 → com.kiyori.feature.toolbox.weather.domain.WeatherAlert operit-core--com-kiyori-runtime-tools
602 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:17 → com.kiyori.feature.toolbox.weather.domain.WeatherBundle operit-core--com-kiyori-runtime-tools
603 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:18 → com.kiyori.feature.toolbox.weather.domain.WeatherCityPolicy operit-core--com-kiyori-runtime-tools
604 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:19 → com.kiyori.feature.toolbox.weather.domain.WeatherLocation operit-core--com-kiyori-runtime-tools
605 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:20 → com.kiyori.feature.toolbox.weather.domain.WeatherUnits operit-core--com-kiyori-runtime-tools
606 A1 ARCH002 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:401 → com.kiyori.feature.toolbox.weather.domain.WeatherSourceMode.FREE_ONLY operit-core--com-kiyori-runtime-tools
607 A3 ARCH002 K/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:56 → com.kiyori.feature.chat.components.visual.LocalCodeBlockVisualRenderer operit-ui--com-kiyori-ui
608 A3 ARCH002 K/ui/common/markdown/StreamMarkdownRenderer.kt:67 → com.kiyori.feature.chat.components.visual.LocalCodeBlockVisualRenderer operit-ui--com-kiyori-ui
609 A5 ARCH002 K/ui/engines/AntigravitySettings.kt:25 → com.kiyori.engine.ipc.antigravity.AntigravityQuota operit-ui--com-kiyori-ui
610 A3 ARCH002 K/ui/engines/ConversationToolsPanel.kt:39 → com.kiyori.feature.chat.components.engine.EngineApprovalSheet operit-ui--com-kiyori-ui
611 A5 ARCH002 K/ui/engines/ConversationToolsPanel.kt:458 → com.kiyori.feature.chat.details.extractBoundedDiffPreview operit-ui--com-kiyori-ui
612 A5 ARCH002 K/ui/engines/EngineModelPanel.kt:43 → com.kiyori.engine.ipc.antigravity.AntigravityCatalogModel operit-ui--com-kiyori-ui
613 A5 ARCH002 K/ui/engines/EngineModelPanel.kt:44 → com.kiyori.engine.ipc.antigravity.Operation operit-ui--com-kiyori-ui
614 A4 ARCH001 K/ui/engines/EngineModelPanel.kt:262 → com.kiyori.app.ai.navigation.LocalOpenAntigravityAccount.current operit-ui--com-kiyori-ui
615 A4 ARCH001 K/ui/engines/EngineModelPanel.kt:666 → com.kiyori.app.ai.navigation.LocalOpenCodexAccounts.current operit-ui--com-kiyori-ui
616 A4 ARCH001 K/ui/engines/EngineModelPanel.kt:667 → com.kiyori.app.ai.navigation.LocalOpenCodexSettings.current operit-ui--com-kiyori-ui
617 A2 ARCH002 K/ui/speech/SpeechProfileControls.kt:22 → com.kiyori.feature.settings.components.AssistantInlineBanner operit-ui--com-kiyori-ui
618 A2 ARCH002 K/ui/speech/SpeechProfileControls.kt:23 → com.kiyori.feature.settings.components.AssistantStatusPill operit-ui--com-kiyori-ui
```

### 继承计数 619–662

```text
619 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-app-ai', 'K/app/ai/screens/AiScreens.kt', 'com.kiyori.app.ai.shell.KiyoriAiAssistantSettingsAction') expected 1, found 0
620 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-app-ai', 'K/app/ai/screens/AiScreens.kt', 'com.kiyori.app.ai.shell.KiyoriAiAssistantSettingsPage') expected 1, found 0
621 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-app-ai', 'K/app/ai/screens/AiScreens.kt', 'com.kiyori.feature.settings.screens.GlobalDisplaySettingsScreen') expected 1, found 0
622 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-app-ai', 'K/app/ai/screens/AiScreens.kt', 'com.kiyori.feature.settings.screens.ThemeSettingsScreen') expected 1, found 0
623 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-app-ai', 'K/app/ai/shell/KiyoriApplicationSettingsPages.kt', 'com.kiyori.feature.permissions.PermissionLevel') expected 1, found 0
624 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-app-ai', 'K/app/ai/shell/KiyoriApplicationSettingsPages.kt', 'com.kiyori.feature.permissions.ToolPermissionSystem') expected 1, found 0
625 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-bilibili', 'K/feature/bilibili/BiliSharedUi.kt', 'com.kiyori.app.ai.shell.KiyoriFileSearchTopBar') expected 1, found 0
626 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-browser', 'K/feature/browser/BrowserToolboxDrawer.kt', 'com.kiyori.feature.browser.chrome.KiyoriToolboxAction') expected 1, found 0
627 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-browser', 'K/feature/browser/BrowserToolboxDrawer.kt', 'com.kiyori.feature.browser.chrome.KiyoriToolboxDrawer') expected 1, found 0
628 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-chat', 'K/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt', 'com.kiyori.feature.chat.components.part.ThinkToolsXmlNodeGrouper') expected 1, found 0
629 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-chat', 'K/feature/chat/components/style/cursor/AiMessageComposable.kt', 'com.kiyori.feature.chat.components.part.ThinkToolsXmlNodeGrouper') expected 1, found 0
630 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-chat', 'K/feature/chat/components/style/input/agent/AgentChatInputSection.kt', 'com.kiyori.feature.chat.components.AttachmentChip') expected 1, found 0
631 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-chat', 'K/feature/chat/components/style/input/agent/AgentChatInputSection.kt', 'com.kiyori.feature.chat.components.cleanMessageContentForReplyPreview') expected 1, found 0
632 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-chat', 'K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt', 'com.kiyori.feature.chat.components.AttachmentChip') expected 1, found 0
633 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-chat', 'K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt', 'com.kiyori.feature.chat.components.SimpleLinearProgressIndicator') expected 1, found 0
634 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-chat', 'K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt', 'com.kiyori.feature.chat.components.cleanMessageContentForReplyPreview') expected 1, found 0
635 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-extensions', 'K/feature/extensions/screens/PackageManagerScreen.kt', 'com.kiyori.feature.extensions.dialogs.CreateScriptDialog') expected 1, found 0
636 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-extensions', 'K/feature/extensions/screens/artifact/viewmodel/ArtifactMarketViewModel.kt', 'com.kiyori.feature.github.GitHubOAuthCoordinator') expected 1, found 0
637 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-extensions', 'K/feature/extensions/screens/market/viewmodel/RepoMarketPublishViewModel.kt', 'com.kiyori.feature.github.GitHubOAuthCoordinator') expected 1, found 0
638 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-files', 'K/feature/files/components/FileListPane.kt', 'com.kiyori.feature.files.models.FileItem') expected 1, found 0
639 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-files', 'K/feature/files/components/FileListPane.kt', 'com.kiyori.feature.files.models.fileManagerJoinPath') expected 1, found 0
640 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-files', 'K/feature/files/components/FileManagerChrome.kt', 'com.kiyori.feature.browser.chrome.') expected 1, found 0
641 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-files', 'K/feature/files/components/FileManagerChrome.kt', 'com.kiyori.feature.browser.chrome.BrowserBottomBarAction') expected 1, found 0
642 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-files', 'K/feature/files/components/FileManagerChrome.kt', 'com.kiyori.feature.browser.chrome.BrowserBottomBarSlot') expected 1, found 0
643 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-files', 'K/feature/files/components/FileManagerChrome.kt', 'com.kiyori.feature.browser.chrome.WEB_SESSION_BROWSER_BOTTOM_ICON_SIZE_DP') expected 1, found 0
644 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-files', 'K/feature/files/components/FileManagerToolboxDrawer.kt', 'com.kiyori.feature.browser.chrome.KiyoriToolboxDrawer') expected 1, found 0
645 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-knowledge', 'K/feature/knowledge/screens/dialogs/MemoryDialogs.kt', 'com.kiyori.feature.knowledge.screens.memoryCategoryLabel') expected 1, found 0
646 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-knowledge', 'K/feature/knowledge/screens/dialogs/MemoryDialogs.kt', 'com.kiyori.feature.knowledge.screens.memoryKindLabel') expected 1, found 0
647 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-knowledge', 'K/feature/knowledge/screens/dialogs/MemoryDialogs.kt', 'com.kiyori.feature.knowledge.screens.memorySourceLabel') expected 1, found 0
648 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-settings', 'K/feature/settings/screens/ArtifactStorageSettingsScreen.kt', 'com.kiyori.app.ai.shell.KiyoriSettingsGroupSection') expected 1, found 0
649 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-settings', 'K/feature/settings/screens/GlobalDisplaySettingsScreen.kt', 'com.kiyori.feature.settings.components.KiyoriSettingsChoiceChipsRow') expected 1, found 0
650 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-settings', 'K/feature/settings/screens/GlobalDisplaySettingsScreen.kt', 'com.kiyori.feature.settings.components.KiyoriSettingsSectionCard') expected 1, found 0
651 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-settings', 'K/feature/settings/screens/GlobalDisplaySettingsScreen.kt', 'com.kiyori.feature.settings.components.KiyoriSettingsSectionDivider') expected 1, found 0
652 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-settings', 'K/feature/settings/screens/ModelConfigScreen.kt', 'com.kiyori.feature.settings.sections.SettingsSectionHeader') expected 1, found 0
653 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-settings', 'K/feature/settings/screens/ThemeSettingsScreen.kt', 'com.kiyori.feature.settings.screens.theme.ThemeSettingsContent') expected 1, found 0
654 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-settings', 'K/feature/settings/screens/ToolPermissionSettingsScreen.kt', 'com.kiyori.feature.settings.components.KiyoriSettingsSectionCard') expected 1, found 0
655 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-toolbox', 'K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt', 'com.kiyori.app.ai.shell.KiyoriSettingsSelection') expected 1, found 0
656 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-toolbox', 'K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt', 'com.kiyori.app.ai.shell.KiyoriSettingsSelectionOption') expected 1, found 0
657 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-toolbox', 'K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt', 'com.kiyori.app.ai.shell.KiyoriSettingsSelectionSheet') expected 1, found 0
658 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-toolbox', 'K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt', 'com.kiyori.feature.toolbox.screens.questionbank.DailyTrendPoint') expected 1, found 0
659 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-toolbox', 'K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt', 'com.kiyori.feature.toolbox.screens.questionbank.ImportPreviewReport') expected 1, found 0
660 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-toolbox', 'K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt', 'com.kiyori.feature.toolbox.screens.questionbank.QuestionBankParsers') expected 1, found 0
661 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-toolbox', 'K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt', 'com.kiyori.feature.toolbox.screens.questionbank.QuestionBankVectorIndex') expected 1, found 0
662 ARCH013 inherited dependency count differs: ('operit-ui--com-kiyori-feature-toolbox', 'K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt', 'com.kiyori.feature.toolbox.screens.questionbank.RawQuestionInput') expected 1, found 0
```

### 清单与持久化 663–682

```text
663 ARCH008 manifest semantic structure changed: phase=m03 expected [摘要], found [摘要]
664 ARCH009/ARCH010 stable literal count changed: 'const val CURRENT_SCHEMA_VERSION: Int = 34' expected 1, found 0
665 ARCH009/ARCH010 stable literal count changed: '"app_database"' expected 18, found 22
666 ARCH009/ARCH010 stable literal count changed: 'com.operit.' expected 24, found 30
667 ARCH009/ARCH010 stable literal count changed: '"kiyori_home_weather"' expected 1, found 2
668 ARCH009 missing persistence API contract: K/app/ai/weather/KiyoriWeatherRepository.kt getSharedPreferences PREFERENCES_NAME
669 ARCH009 missing persistence API contract: K/feature/settings/screens/GlobalDisplaySettingsScreen.kt getSharedPreferences "floating_chat_prefs"
670 ARCH009 unexpected persistence API contract: apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt SQLiteDatabase.openDatabase qbFile.absolutePath
671 ARCH009 unexpected persistence API contract: K/feature/settings/screens/ScreenControlSettingsScreen.kt getSharedPreferences "floating_chat_prefs"
672 ARCH009 unexpected persistence API contract: K/feature/toolbox/weather/data/WeatherCacheStore.kt getSharedPreferences LEGACY_PREFS_NAME
673 ARCH009 unexpected persistence API contract: K/feature/toolbox/weather/data/WeatherCacheStore.kt getSharedPreferences PREFS_NAME
674 ARCH009 unexpected persistence API contract: K/feature/toolbox/weather/data/WeatherConfigStore.kt getSharedPreferences LEGACY_PREFS_NAME
675 ARCH009 unexpected persistence API contract: K/feature/toolbox/weather/data/WeatherConfigStore.kt getSharedPreferences PREFS_NAME
676 ARCH009 unexpected persistence API contract: K/integration/ai/engines/EngineAssembly.kt getSharedPreferences "terminal_settings"
677 ARCH009/ARCH010 critical contract file changed: apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt expected [摘要], found [摘要]
678 ARCH009/ARCH010 critical contract file changed: apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt expected [摘要], found [摘要]
679 ARCH009/ARCH010 critical contract file changed: apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageVariantEntity.kt expected [摘要], found [摘要]
680 ARCH009/ARCH010 critical contract file changed: apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt expected [摘要], found [摘要]
681 ARCH009/ARCH010 critical contract file changed: K/data/backup/RoomDatabaseBackupManager.kt expected [摘要], found [摘要]
682 ARCH009/ARCH010 critical contract file changed: K/data/backup/RoomDatabaseRestoreManager.kt expected [摘要], found [摘要]
```

### 壳与首页 683–700

```text
683 ARCH018 M-03 Application contains a non-package change: expected [摘要], found [摘要]
684 ARCH020 Kiyori root Composable changed outside the approved move: expected [摘要], found [摘要]
685 ARCH021 Shell state changed outside the approved policy split: expected [摘要], found [摘要]
686 ARCH022 Browser exit presentation consumer set differs: 对照集合见脚本该项
687 ARCH024 App Shell changed outside the approved package-only move: expected [摘要], found [摘要]
688 ARCH024 App Shell project imports differ: 对照集合见脚本该项
689 ARCH026 primary navigation project imports differ: 对照集合见脚本该项
690 ARCH027 Software Home project imports differ: 对照集合见脚本该项
691 ARCH027 Software Home symbol must have one owner: KIYORI_HOME_SEARCH_FRAME_GRADIENT_COLORS found []
692 ARCH027 Software Home symbol must have one owner: KIYORI_HOME_SELECTED_LIGHT_COLOR found []
693 ARCH027 Software Home symbol must have one owner: KIYORI_HOME_SELECTED_DARK_COLOR found []
694 ARCH027 Software Home symbol must have one owner: kiyoriWeatherIcon found []
695 ARCH027 Software Home symbol must have one owner: kiyoriGradientSearchFrame found []
696 ARCH027 Software Home test must import moved symbol exactly once: com.kiyori.app.shell.KIYORI_HOME_SEARCH_FRAME_GRADIENT_COLORS
697 ARCH027 Software Home test must import moved symbol exactly once: com.kiyori.app.shell.KIYORI_HOME_SELECTED_LIGHT_COLOR
698 ARCH027 Software Home test must import moved symbol exactly once: com.kiyori.app.shell.KIYORI_HOME_SELECTED_DARK_COLOR
699 ARCH028 Browser Search source changed: expected [摘要], found [摘要]
700 ARCH028 Browser Search project imports differ: 对照集合见脚本该项
```

### 主题日志与路径 701–728

```text
701 ARCH040 M-05A1 ColorScheme source changed: expected [摘要], found [摘要]
702 ARCH040 M-05A1 import consumers differ for KiyoriBrowserTheme: 对照集合见脚本该项
703 ARCH040 M-05A1 import consumers differ for KiyoriSettingsTheme: 对照集合见脚本该项
704 ARCH040 M-05A1 import consumers differ for LocalKiyoriSettingsColors: 对照集合见脚本该项
705 ARCH040 M-05A1 import consumers differ for resolveKiyoriColorScheme: 对照集合见脚本该项
706 ARCH041 M-05A2 consumer snapshot path missing: K/feature/settings/screens/GlobalDisplaySettingsScreen.kt
707 ARCH041 M-05A2 consumer imports differ: 对照集合见脚本该项
708 ARCH041 M-05A2 qualified reference differs for KiyoriSemanticColors: 对照集合见脚本该项
709 ARCH042 M-05A3 source changed: K/design/theme/KiyoriTypography.kt expected [摘要], found [摘要]
710 ARCH042 M-05A3 source changed: K/design/theme/LiquidGlass.kt expected [摘要], found [摘要]
711 ARCH042 M-05A3 source changed: apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt expected [摘要], found [摘要]
712 ARCH042 M-05A3 app theme host project imports differ: 对照集合见脚本该项
713 ARCH042 M-05A3 app theme host contract differs: preferencesManager.useSystemTheme.collectAsState(initial = false) expected 1, found 0
714 ARCH042 M-05A3 app theme host contract differs: preferencesManager.themeMode.collectAsState( expected 1, found 0
715 ARCH042 M-05A3 app theme host contract differs: initial = UserPreferencesManager.THEME_MODE_LIGHT expected 1, found 0
716 ARCH042 M-05A3 app theme host contract differs: remember(useCustomFont, fontType, systemFontName, customFontPath, fontScale) expected 1, found 0
717 ARCH042 M-05A3 app theme host contract differs: if (useSystemTheme) expected 1, found 0
718 ARCH042 M-05A3 app theme host contract differs: themeMode == UserPreferencesManager.THEME_MODE_DARK expected 1, found 0
719 ARCH042 M-05A3 app theme host contract differs: resolveKiyoriColorScheme(darkTheme) expected 1, found 0
720 ARCH043 M-05B Kiyori logger consumers differ: 对照集合见脚本该项
721 ARCH043 M-05B Kiyori source still uses legacy logger: K/app/ai/shell/KiyoriRuntimePage.kt, apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt, apps/a…
722 ARCH046 M-05E storage source changed: K/platform/storage/KiyoriPaths.kt expected [摘要], found [摘要]
723 ARCH046 M-05E storage source changed: K/platform/storage/KiyoriBackupPaths.kt expected [摘要], found [摘要]
724 ARCH046 M-05E direct Kiyori backup path consumers differ: 对照集合见脚本该项
725 ARCH050 Material theme must use its resolved colors, typography and shared shapes: K/design/theme/KiyoriBrowserTheme.kt
726 ARCH050 theme must render the supplied content: K/design/theme/KiyoriBrowserTheme.kt
727 ARCH050 browser must inherit typography and select colors from parent surface polarity
728 ARCH050 browser must select its neutral dark and light palettes
```

## 巨石与拆分定位

父仓 8,508 份 Kotlin/Java，按 UTF-8 解码后 splitlines 物理行数严格大于 1,000，共 389 份，Kotlin 382、Java 7。apps/android 242、webtoapp 61、reader 59、nightmare 23、tools/shower 4。Top 30 中上游与库文件仅作设计评估，来源锁、稳定绑定和 compatibility 冻结。保留门面、包、签名和生命周期，内部帮助文件按职责命名，纯数据与无状态处理先行。

数字为起始行或辅助定位点，并非可以机械剪切的闭区间。每个斜线分隔的职责建议建同包小文件，保留原声明作委托，Kotlin 顶层 JVM 文件门面、访问级别、默认实参、可组合状态键和 Java 调用入口均不得漂移。数据表按功能和键段切分，长函数先提取无副作用子步骤。库源码先比对逐文件来源锁，自有覆盖层和上游原文分开。M3 不安排对受保护文件的任何改写。

### 第 1 至 10 名

```text
1. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsE.kt [16423 行，来源复核后设计]
   定位 1290 pythonProcessExited / 3874 whatsNewTitle / 5116 russianPlural / 5820 hostsMappingParsedCount / 10323 fileLibraryItemCount / 11216 playStoreAppCount / 12880 appModifierResultCount / 13439 depConfirmClearCache / 14613 downloadFailed / 15005 buildServiceRunning / 15565 pluginImportSuccess / 15929 pluginSelectedCount
   拆分 WebViewExtStrings / PluginStrings / LibraryStrings；保留 StringsE 属性委托，锁定格式占位
2. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsA.kt [13599 行，来源复核后设计]
   定位 2985 njsFrameworkTips / 3560 sourceBundleReadme / 4151 moduleImportFailed / 5218 depProjectCount / 7116 screenAwakeTimeoutValue / 9657 remainingDaysOnLaunchMessage / 11278 remoteActivationFetchCertFailed / 12181 batchImportResult
   拆分 ProjectStrings / ModuleImportStrings / ActivationStrings；StringsA 保留旧键
3. libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt [9922 行，来源复核后设计]
   定位 1487 refreshModels / 8882 runBatch / 9168 runCanvas
   拆分 ModelRefresh / BatchExecution / CanvasExecution；ViewModel 持有 Job、队列和 StateFlow
4. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsD.kt [7670 行，来源复核后设计]
   定位 1696 localMcpBindFailed / 4788 pyFrameworkTip / 5083 goFrameworkTip
   拆分 LocalMcpStrings / FrameworkStrings / BuildTips；保持多语言顺序
5. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsC.kt [7040 行，来源复核后设计]
   定位 279 builtinPluginDescription / 2977 chatEndpointDefaultHint
   拆分 PluginDescriptionStrings / ChatEndpointStrings；按语言表做键集合对照
6. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/StringsB.kt [6932 行，来源复核后设计]
   定位 541 templateImported
   拆分 TemplateImportStrings / TemplateMessages；按模板域拆，保留 StringsB 访问器
7. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewManager.kt [6455 行，来源复核后设计]
   定位 1243 configureWebView / 1981 createWebViewClient / 3603 createWebChromeClient / 4759 injectCompatibilityScripts / 5980 NotificationPolyfillHolder / 6155 PrivateNetworkApiBridgeScriptHolder
   拆分 WebViewConfiguration / ClientCallbacks / ChromeCallbacks / CompatibilityScripts；WebView 和释放权留原类
8. libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/NodeInspector.kt [6105 行，来源复核后设计]
   定位 164 nodeStripOrder / 240 NodeInspector / 1129 hiddenKnob / 1276 NodeInspectorBody / 3464 NodeActionsFooter / 4068 maskTileOver / 4451 DescribeToggle / 4651 BatchDialog / 5212 ImagePicker
   拆分 InspectorBody / NodeActions / BatchDialogContent / ImagePickerContent；选择态与回调上提
9. K/runtime/config/SystemToolPromptsInternal.kt [6057 行，自有]
   定位 9 internalToolCategoriesEn / 3044 internalToolCategoriesCn
   拆分 InternalCategoriesEn / InternalCategoriesCn 再按工具域拆列表；原 object 保持顺序与参数逐项一致
10. libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessOps.kt [5636 行，来源复核后设计]
   定位 149 run / 428 inpaint / 680 diagnoseBlank / 894 loraNode / 1058 swapOp / 1274 ditEdit / 1830 wanVideo / 2681 runRolled / 4158 parseProbe / 4761 jsSmoke / 4886 pluginGraph / 5055 pluginsFromDisk / 5222 aspectProbe
   拆分 InpaintOps / VideoOps / ProbeOps / PluginGraphOps；保留请求分发与取消
```

### 第 11 至 20 名

```text
11. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkBuilder.kt [5495 行，来源复核后设计]
   定位 379 buildApkInternal / 1416 modifyApk / 2705 injectNodeJsNativeLibs / 2882 addPythonAppFilesToAssets / 3401 addHtmlFilesToAssets / 4465 buildWebViewBehaviorBlock
   拆分 ApkModification / NativeInjection / WebAssetWriter；签名、临时目录和提交顺序在 builder
12. K/feature/toolbox/screens/questionbank/QuestionBankDatabase.kt [5097 行，自有]
   定位 128 initCatalogSchema / 275 initStateSchema / 566 browseSavedLibrary / 726 getCollectionOutline / 856 getOccurrenceQuestions / 998 getQuestionsByIds / 1137 searchKeyword / 1566 getPracticeSession / 1958 applyAnswerInsideTransaction / 2817 addQuestionsToCollection / 3106 updateOccurrenceQuestion / 3684 mergeCollections / 3774 createMockExamSession / 3942 getWeakPointsAnalysis / 4091 importExternalMedicalCatalogSqlite / 4549 stepBuildFts4IndexBatch
   拆分 CatalogSchema / StudySchema / PracticeQueries / FtsBatch / CatalogImport；原类持两库连接、ATTACH 和事务
13. K/data/repository/ChatHistoryManager.kt [4827 行，自有]
   定位 114 ChatExportProgress / 386 consumeImportedChat / 477 importOperitChatHistoriesStream / 594 importConversationAuditPackageStream / 1121 resolveAnchoredMessageLocked / 1292 deleteChatGroup / 1406 deleteGroup / 1559 deleteMessageVariant / 1691 updateMessage / 1795 repairAssistantReplayHistory / 2041 commitConversationCompaction / 2431 deleteMessagesFrom / 2806 createSubagentChat / 2929 createNewChat / 3402 createBranch / 3712 exportChatHistoriesToDownloadsInternal / 3875 exportLongTextHistories / 3967 importChatHistoriesFromUri
   拆分 HistoryImport / VariantMutations / ReplayRepair / HistoryExport；锁、Room 写入、分支提交继续归原类
14. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppWebViewCards.kt [4825 行，来源复核后设计]
   定位 211 LongPressMenuStylePreview / 445 AdBlockCard / 674 AdBlockSubscriptionSelectorDialog / 850 CustomRulesSection / 942 BrowserAdvancedConfigCard / 1933 ViewportModeSelector / 2083 selectFlavor / 2231 BrowserToolbarCard / 2315 FullscreenModeCard / 2553 ShareReceiveRows / 2725 LandscapeModeCard / 2938 AwakeModeOption / 3213 ErrorPageConfigCard / 3409 SpecialSettingsCard / 4436 FailoverAdvancedRow / 4588 CustomHtmlEditorRow
   拆分 AdBlockCards / ViewportCards / ToolbarCards / ErrorPageCards；共用表单草稿与保存事件
15. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt [4773 行，来源复核后设计]
   定位 134 isOwnInjectionMarker / 163 onUserInteraction / 535 launchFileChooserIntent / 1009 showPreview / 1687 WebViewScreen / 1862 usesPageEdgeColor
   拆分 FileChooserCoordinator / PreviewContent / WebViewContent；Activity 保持系统注册、结果及生命周期
16. apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/OpenAIProvider.kt [4741 行，KEEP_COMPAT 冻结]
   定位 123 OpenAIChatRequestFeatureCompiler / 601 tryHandleOpenAiImageResponse / 888 createChatRequestObject / 1151 buildMessagesAndCountTokens / 1666 StreamEmitter / 2013 parseXmlToolCalls / 2742 processResponsesStreamingEvent / 3233 processStreamingResponse / 3420 executeResumableResponsesStream / 4073 sendMessage
   拆分 ChatRequestMapping / XmlToolParsing / ResponsesEventDecoding；只供后续独立兼容评审，流会话、取消及 JNI 均不动
17. K/runtime/browser/browser/BrowserPageExecutionSupport.kt [4676 行，自有]
   定位 290 injectBrowserElementInteractionHelper / 1389 browserTextSelectionScript / 2538 playwrightLikeInputRuntimeJs / 3999 resolveElementRect / 4140 runPlaywrightLikeCode
   拆分 InteractionScripts / SelectionScripts / PlaywrightRuntime / RectMapping；原入口注入脚本和校验 WebSession 代际
18. K/ui/common/composedsl/ToolPkgComposeDslScreen.kt [4636 行，自有]
   定位 227 ComposeDslFilePickerMode / 294 parseComposeDslFilePickerRequest / 784 ToolPkgComposeDslPage / 1143 dispatchActionInternal / 1333 render / 1803 dispatchActionInternal / 1922 render / 2258 renderComposeDslAlertDialogNode / 2633 RenderCanvasNode / 3332 applySingleModifierOp / 3595 applyTapGesturesModifierOp / 3679 applyDragGesturesModifierOp
   拆分 DslPickerParsing / DialogNodes / CanvasNodes / ModifierOps；动作分发与权限仍归宿主
19. K/runtime/browser/browser/BrowserWebViewSupport.kt [4485 行，自有]
   定位 256 configureWebView / 1366 createBrowserHostCallbacks / 2764 navigateSessionBackOnMain / 3063 buildBrowserState / 3243 requestSessionThumbnailOnMain / 3544 applyBrowserAdBlockElementRulesOnMain / 3824 resolveTarget / 3927 handleNavigationOverrideOnMain / 4376 closeSession
   拆分 BrowserViewSetup / HostCallbacks / ThumbnailRequests / NavigationOverrides；原会话唯一持有 WebView、关闭和返回
20. K/data/repository/MemoryRepository.kt [4367 行，自有]
   定位 1801 runSearchMemoriesWithDebug / 2393 searchChunksInDocument / 2676 rebuildVectorIndices / 3087 createMemory / 3275 updateMemory / 3490 mergeMemoriesByUuids / 3843 exportMemoriesToJson / 3938 importMemoriesFromJson / 4151 approveProposal
   拆分 MemorySearch / VectorRebuild / MemoryTransfer / ProposalProjection；ObjectBox、索引代际与写序留原仓储
```

### 第 21 至 30 名

```text
21. libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/Strings.kt [4350 行，来源复核后设计]
   定位 337 moduleImportFailed / 421 depProjectCount / 572 screenAwakeTimeoutValue / 776 remainingDaysOnLaunchMessage / 983 batchImportResult / 1142 templateImported / 1725 builtinPluginDescription / 1951 chatEndpointDefaultHint / 2404 localMcpBindFailed / 2713 goFrameworkTip / 3037 pythonProcessExited / 3243 whatsNewTitle / 3402 hostsMappingParsedCount / 3854 fileLibraryItemCount / 3929 playStoreAppCount
   拆分 Strings 保留语言选择与 Context，提取 ModuleLabels / PluginLabels / LibraryLabels 代理；校验与 A–E 键一致
22. K/feature/chat/viewmodel/ChatViewModel.kt [4349 行，自有]
   定位 122 ChatHistoryDisplayMode / 159 logSpeechState / 457 setAutoSwitchChatOnCharacterSelect / 1283 shareMessages / 3283 executeCommandInWorkspace / 3685 startConversationAuditPaging / 4088 speakMessage
   拆分 ChatSharing / WorkspaceCommands / AuditPaging / ChatSpeech；ViewModel 保留 scope 和状态发布
23. K/runtime/extensions/toolpkg/PackageManager.kt [4311 行，自有]
   定位 1185 mergePackageScanCandidateResults / 2335 parseJsPackage / 2597 installOrUpdateStandaloneArtifact / 2740 installOrUpdateToolPkgArtifact / 2914 installDebugToolPkg / 3113 refreshExternalPackagesForDebug / 3323 enablePackage / 3479 validatePackageEnvironment
   拆分 PackageScanMerge / JsMetadataParsing / ArtifactInstall / PackageEnvironment；注册、授权与回滚单点提交
24. K/runtime/tools/builtin/standard/StandardFileSystemTools.kt [4225 行，自有]
   定位 373 handleSpecialFileRead / 756 readFileFull / 883 readFileBinary / 965 readFile / 1079 readFilePart / 1162 writeFile / 1306 writeFileBinary / 1422 deleteFile / 1620 moveFile / 1792 copyFileCrossEnvironment / 1986 copyDirectoryCrossEnvironment / 2111 copyFile / 2327 makeDirectory / 2452 findFiles / 2636 findMatchingFiles / 2742 fileInfo / 2881 zipFiles
   拆分 FileReads / FileWrites / CrossEnvironmentCopy / ArchiveOps；保留路径校验与权限分发
25. apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt [4023 行，KEEP_COMPAT 冻结]
   定位 120 PromptHookToolSchemaCodec / 193 TurnTokenSnapshot / 1209 estimateRequestWindowFromMemory / 1352 sendMessage / 1935 enhanceToolDetection / 2093 buildTruncatedToolRepairSuffix / 2301 processStreamCompletion / 2633 finalizeAssistantResponse / 2709 handleToolInvocation / 2871 processToolResults / 3658 getAvailableToolsForFunction
   拆分 PromptSchemaCodec / RequestBudget / StreamFinalization / ToolResults；仅作独立兼容设计，持久化与终态留在原类
26. libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt [3931 行，来源复核后设计]
   定位 201 ReaderCanvasSurface / 320 canTurn / 543 settlePageTurn / 720 tapScrollPage / 812 showComposeAccessibilityMenu / 2040 ScrollPageStack / 2167 drawScrollPageContent / 2285 SimulationPageStack / 2644 drawCurlFrontShadows / 2813 ReaderPageCanvas / 3059 drawSelectionStylePreview / 3268 drawTextBackground / 3447 drawRoleCast / 3755 drawVisualTip
   拆分 ScrollPages / CurlDrawing / SelectionDrawing / RoleDrawing；翻页手势和无障碍状态留宿主
27. K/runtime/browser/browser/BrowserDownloadSupport.kt [3844 行，自有]
   定位 297 toJson / 811 startHttpDownload / 891 startInlineDownload / 1262 renameDownloadedFile / 1430 mergeM3u8PackageToMp4 / 1923 runHttpTask / 2051 downloadSegment / 2122 runM3u8Task / 2292 configureTaskSegments / 2404 mergeCompletedTask
   拆分 HttpTransfers / SegmentScheduling / M3u8Merge / DownloadNaming；下载任务、重试和完成通知不分叉
28. K/integration/ai/engines/ConversationTools.kt [3684 行，自有]
   定位 205 invoke / 375 handleFsList / 458 handleFsRead / 527 handleFsSearch / 626 handleFsViewImage / 778 handleArtifactView / 850 handleArtifactExport / 1057 handleFsEdit / 1152 handleFsWrite / 1239 commitWorkspaceFileWrite / 1501 handleFsWriteBegin / 1659 handleFsWriteCommit / 1765 handleFsDelete / 1907 executeTerminalCommand / 2234 handleMemorySearch / 2377 handlePlanUpdate / 2484 handleImageGenerate
   拆分 WorkspaceReads / StagedWrites / TerminalCommands / MemoryQueries；保留授权代际、提交锁与审计
29. libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt [3468 行，来源复核后设计]
   定位 127 ReadBookController / 362 previewBrightness / 903 directReaderWindow / 1293 publishDirectReaderPageWindow / 1646 startReaderChapterPagination / 1790 applyDirectReaderPaginationBatch / 1851 onAppThemeChanged / 2123 onMenuItemSelected / 2257 getActionMenuItems / 2467 handleEffect / 2808 onKeyDown / 2935 completeComposePageTurn / 3027 crossComposeChapterBoundary / 3161 centeredReaderMessagePage
   拆分 PageWindow / ChapterPagination / MenuActions / PageTurnEffects；控制器唯一发布窗口和翻页
30. K/platform/services/core/MessageProcessingDelegate.kt [3446 行，自有]
   定位 213 MessageProcessingDelegate / 389 launchConversationTitleGeneration / 496 SendUserMessageTurnState / 795 detachStreamingAiMessage / 899 cancelMessageInternal / 1138 sendUserMessage / 1196 submitUserMessage / 1298 submitExternalEngineTurn / 1444 executeSendUserMessageTurn / 1683 finishSendUserMessageTurn / 1783 prepareSendUserMessageTurn / 1990 prepareAssistantRequest / 2208 submitAssistantResponse / 2382 collectAssistantResponseStream / 2701 completeAssistantResponse / 2870 handleAssistantTurnFailure / 3043 regenerateAiMessageVariant
   拆分 TitleGeneration / SendPreparation / EngineSubmission / StreamCollection / TurnFailure；代际、取消和终态在原委托
```

### 其余 359 份按物理行降序

```text
031 3405 K/runtime/tools/javascript/JsEngine.kt
032 3395 K/ui/common/composedsl/ToolPkgComposeDslGeneratedRenderers.kt
033 3355 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelCatalog.kt
034 3342 K/runtime/player/PlayerSession.kt
035 3326 K/integration/http/WebChatHttpBridge.kt
036 3284 K/platform/services/core/MessageCoordinationDelegate.kt
037 3220 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Executor.kt
038 3151 K/runtime/extensions/plugins/subagent/SubagentRuntimeCoordinator.kt
039 3141 K/feature/chat/screens/AIChatScreen.kt
040 3063 K/runtime/tools/builtin/debugger/DebuggerFileSystemTools.kt
041 3056 K/feature/settings/screens/ModelPromptsSettingsScreen.kt
042 2939 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/adblock/AdBlocker.kt
043 2916 K/app/ai/screens/AiScreens.kt
044 2909 K/app/ai/shell/KiyoriNetworkProxySettingsPage.kt
045 2893 K/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt
046 2886 K/feature/chat/components/ChatHistorySelector.kt
047 2833 K/feature/chat/components/ChatHistoryProjectDrawer.kt
048 2810 K/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt
049 2806 K/feature/chat/webview/workspace/editor/CanvasCodeEditorView.kt
050 2800 apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/ToolResultDataClasses.kt
051 2796 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Fused.kt
052 2771 K/runtime/browser/browser/WebSessionBrowserHost.kt
053 2768 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt
054 2735 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/AxmlRebuilder.kt
055 2729 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/CanvasScreen.kt
056 2718 K/platform/network/KiyoriNetworkProxyManager.kt
057 2696 K/feature/chat/components/ChatStatisticsSheet.kt
058 2657 K/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt
059 2634 K/runtime/tools/builtin/standard/StandardSystemOperationTools.kt
060 2631 K/runtime/browser/browser/BrowserAdBlockStore.kt
061 2613 apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/ClaudeProvider.kt
062 2609 K/feature/chat/components/ChatArea.kt
063 2572 libraries/webtoapp/upstream/app/src/google/java/com/webtoapp/core/engine/GeckoViewEngine.kt
064 2563 K/feature/files/viewmodel/FileManagerViewModel.kt
065 2509 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AboutScreen.kt
066 2495 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/NativeBridge.kt
067 2493 libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderScreen.kt
068 2458 K/feature/toolbox/screens/questionbank/ui/QuestionBankLibraryTab.kt
069 2457 K/runtime/tools/agent/PhoneAgent.kt
070 2426 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateHtmlAppScreen.kt
071 2410 K/feature/chat/details/ConversationWorkbench.kt
072 2388 K/feature/documents/DocumentWorkspace.kt
073 2371 K/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt
074 2366 K/feature/settings/screens/ChatHistorySettingsScreen.kt
075 2351 K/feature/chat/components/VirtualDisplayHeaderControl.kt
076 2344 K/feature/chat/details/ConversationDetailsScreen.kt
077 2342 K/feature/workflows/screens/WorkflowDetailScreen.kt
078 2325 K/ui/common/composedsl/ToolPkgComposeDslWebView.kt
079 2324 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/ai/AiApiClient.kt
080 2321 K/feature/toolbox/screens/questionbank/QuestionBankWorkspace.kt
081 2312 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/AgentViewModel.kt
082 2297 K/feature/chat/details/ConversationChangesTab.kt
083 2286 K/feature/settings/sections/ModelApiSettingsSection.kt
084 2254 K/data/preferences/UserPreferencesManager.kt
085 2232 libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt
086 2220 libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt
087 2202 K/data/audit/ConversationAuditRepository.kt
088 2201 K/runtime/browser/browser/BrowserAdBlockPolicy.kt
089 2197 libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt
090 2196 libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt
091 2191 apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriShellStateTest.kt
092 2180 K/feature/documents/DocumentOfficeReader.kt
093 2177 K/integration/ai/onboarding/KiyoriOnboardingScreen.kt
094 2164 libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoViewModel.kt
095 2151 apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/packTool/ToolPkgParser.kt
096 2149 libraries/reader/app/src/main/java/io/legado/app/service/BaseReadAloudService.kt
097 2139 K/feature/toolbox/screens/imageprocessing/EditorToolPanels.kt
098 2135 K/feature/chat/components/style/input/agent/AgentChatInputSection.kt
099 2128 K/runtime/tools/javascript/JsJavaBridgeDelegates.kt
100 2113 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookContract.kt
101 2097 apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt
102 2083 K/feature/chat/components/visual/NativeVisualChartsAndLabs.kt
103 2079 K/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioInspectorPanels.kt
104 2069 K/platform/services/core/ChatHistoryDelegate.kt
105 2068 K/runtime/tools/builtin/standard/StandardChatManagerTool.kt
106 2043 K/feature/knowledge/viewmodel/MemoryViewModel.kt
107 2033 K/feature/extensions/screens/MCPConfigScreen.kt
108 2024 K/runtime/api/chat/llmprovider/GeminiProvider.kt
109 2024 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionPolyfill.kt
110 2024 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/shell/ShellModeManager.kt
111 2024 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/MultiWebShellMode.kt
112 2022 K/runtime/tools/builtin/standard/StandardWebVisitTool.kt
113 2011 K/runtime/tools/javascript/JsTools.kt
114 2004 K/runtime/tools/builtin/standard/StandardSoftwareSettingsModifyTools.kt
115 2003 K/feature/browser/WebSessionBrowserScreen.kt
116 1948 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CustomModels.kt
117 1945 K/feature/settings/screens/ModelConfigScreen.kt
118 1932 libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfScreen.kt
119 1925 K/runtime/engines/codex/CodexEngineAdapter.kt
120 1921 K/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt
121 1908 apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt
122 1900 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/ActivationCodeCard.kt
123 1881 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt
124 1866 K/feature/browser/WebSessionBookmarkSheet.kt
125 1852 K/app/ai/shell/KiyoriAdBlockSettingsPage.kt
126 1847 K/runtime/api/chat/enhance/ToolExecutionManager.kt
127 1838 K/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt
128 1831 apps/android/src/test/java/com/kiyori/feature/documents/DocumentWorkspaceTest.kt
129 1820 K/feature/settings/components/CharacterCardDialog.kt
130 1819 K/feature/chat/details/ConversationSquadTab.kt
131 1790 K/feature/toolbox/screens/logcat/LogConsoleScreen.kt
132 1787 K/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt
133 1779 K/feature/settings/screens/theme/ThemeSettingsChatTab.kt
134 1777 libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreen.kt
135 1765 K/data/imageprocessing/ImageRenderEngine.kt
136 1760 K/app/shell/KiyoriAppShell.kt
137 1759 K/feature/documents/DocumentViewerScreen.kt
138 1759 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/model/WebApp.kt
139 1757 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ResultsScreen.kt
140 1755 apps/android/src/test/java/com/kiyori/app/ai/shell/KiyoriSettingsPagesTest.kt
141 1751 K/runtime/tools/builtin/standard/SafFileSystemTools.kt
142 1737 K/platform/util/stream/plugins/StreamMarkdownPlugin.kt
143 1729 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt
144 1726 K/ui/common/markdown/CanvasMarkdownNodeRenderer.kt
145 1720 K/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt
146 1705 K/app/ai/shell/KiyoriPlayerSettingsPage.kt
147 1694 K/platform/network/KiyoriMihomoRuntime.kt
148 1680 apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/MpvPlayerEngine.kt
149 1677 K/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt
150 1677 K/ui/common/markdown/StreamMarkdownRenderer.kt
151 1669 libraries/reader/app/src/main/java/io/legado/app/ui/book/readRecord/ReadRecordScreen.kt
152 1669 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AiSettingsScreen.kt
153 1667 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt
154 1666 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/BgmSelector.kt
155 1663 K/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt
156 1662 K/feature/browser/WebSessionHistorySheet.kt
157 1661 K/ui/components/KiyoriDshLayoutKit.kt
158 1659 K/integration/ai/engines/EngineAssembly.kt
159 1656 K/feature/browser/WebSessionUserscriptSheet.kt
160 1652 K/feature/extensions/screens/PackageManagerScreen.kt
161 1649 K/feature/toolbox/music/MusicPlaybackUi.kt
162 1644 K/feature/toolbox/screens/questionbank/ui/QuestionBankPracticeScreen.kt
163 1643 K/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioTimelineView.kt
164 1640 K/feature/files/FileManagerScreen.kt
165 1639 K/app/ai/shell/KiyoriAccountSheets.kt
166 1637 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt
167 1630 K/feature/chat/components/part/CustomXmlRenderer.kt
168 1627 K/runtime/tools/javascript/JsExecutionScriptBuilder.kt
169 1626 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt
170 1625 apps/android/src/compatibility/java/com/ai/assistance/operit/data/preferences/ApiPreferences.kt
171 1611 libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/CanvasScreenshotTest.kt
172 1608 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/backup/DataBackupManager.kt
173 1581 K/platform/services/core/ExternalEngineTurnRunner.kt
174 1566 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt
175 1565 K/feature/workflows/viewmodel/WorkflowViewModel.kt
176 1555 apps/android/src/test/java/com/kiyori/feature/toolbox/screens/questionbank/QuestionBankCoreAndToolsTest.kt
177 1551 K/ui/engines/EngineModelPanel.kt
178 1542 K/feature/chat/components/SubagentUiComponents.kt
179 1542 K/runtime/api/chat/enhance/ConversationService.kt
180 1537 apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt
181 1535 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/JarSigner.kt
182 1528 libraries/reader/app/src/main/java/io/legado/app/ui/book/export/BookExportScreen.kt
183 1520 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateNodeJsAppScreen.kt
184 1519 libraries/reader/app/src/test/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepositoryTest.kt
185 1515 libraries/reader/app/src/main/java/io/legado/app/ui/book/manga/MangaReaderViewModel.kt
186 1512 K/runtime/browser/browser/BrowserToolSupport.kt
187 1507 K/runtime/tools/javascript/JsToolPkgRegistration.kt
188 1506 K/feature/settings/sections/ModelParametersSection.kt
189 1506 K/ui/common/displays/VirtualDisplayChrome.kt
190 1481 libraries/reader/app/src/main/java/io/legado/app/ui/book/video/VideoPlayerScreen.kt
191 1475 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppScreen.kt
192 1474 K/app/ai/shell/KiyoriAccountSection.kt
193 1467 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/HighlightRuleEditSheet.kt
194 1464 K/ui/common/markdown/EnhancedCodeBlock.kt
195 1463 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/MessageBubbles.kt
196 1461 K/feature/files/components/FileManagerArchivePasswordVaultUi.kt
197 1461 libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cloudtts/CloudTtsScreen.kt
198 1460 libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt
199 1459 K/feature/demo/components/PermissionLevelCard.kt
200 1450 K/feature/floating/ui/window/screen/FloatingChatWindowScreen.kt
201 1446 K/feature/settings/screens/ChatBackupSettingsScreen.kt
202 1443 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/BackendProcess.kt
203 1435 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderBookSheet.kt
204 1431 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/npu/WanVideoNode.kt
205 1431 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadAiDelegate.kt
206 1430 libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookshelfViewModel.kt
207 1425 libraries/reader/app/src/main/java/io/legado/app/ui/main/home/HomeScreen.kt
208 1420 K/runtime/api/voice/VitsVoiceProvider.kt
209 1415 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/database/AppDatabase.kt
210 1414 apps/android/src/compatibility/java/com/ai/assistance/operit/data/api/MarketStatsApiService.kt
211 1414 apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt
212 1408 K/feature/knowledge/screens/MemoryLibraryContent.kt
213 1394 K/runtime/chat/AIMessageManager.kt
214 1393 tools/shower/app/src/main/java/com/ai/assistance/shower/SessionManager.java
215 1381 K/feature/chat/components/ChatScrollNavigator.kt
216 1379 K/feature/settings/screens/appearance/KiyoriAppearanceCenterPage.kt
217 1378 K/feature/browser/WebSessionPageSourceEditor.kt
218 1373 K/feature/extensions/screens/ArtifactPublishScreen.kt
219 1370 K/feature/chat/components/PhoneAutomationChatCards.kt
220 1369 K/runtime/tools/builtin/debugger/DebuggerUITools.kt
221 1369 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/floatingwindow/FloatingWindowManager.kt
222 1368 K/runtime/tools/builtin/standard/StandardWorkflowTools.kt
223 1367 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/ModuleMarketScreen.kt
224 1365 K/runtime/tools/javascript/JsJavaBridge.kt
225 1360 K/platform/services/core/AttachmentDelegate.kt
226 1357 K/feature/extensions/market/UnifiedMarketDetailScreen.kt
227 1354 K/feature/settings/screens/TokenUsageStatisticsScreen.kt
228 1352 K/data/preferences/CharacterCardManager.kt
229 1351 apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesSubmissionFaultInjectionTest.kt
230 1348 libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppAgentBridge.kt
231 1345 K/runtime/browser/userscript/runtime/UserscriptBootstrapScript.kt
232 1340 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Backend.kt
233 1339 K/feature/documents/DocumentOfficeChrome.kt
234 1338 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/LongPressMenu.kt
235 1335 libraries/reader/app/src/main/java/io/legado/app/ui/main/MainActivity.kt
236 1334 K/feature/toolbox/screens/apppermissions/AppPermissionsScreen.kt
237 1333 K/feature/settings/screens/ContextSummarySettingsScreen.kt
238 1330 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateFrontendAppScreen.kt
239 1328 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/DownloadBridge.kt
240 1328 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellActivity.kt
241 1327 K/app/ai/shell/KiyoriBrowserSettingsPage.kt
242 1325 K/feature/knowledge/screens/GraphVisualizer.kt
243 1325 libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cloudtts/CloudTtsViewModel.kt
244 1323 K/feature/toolbox/screens/questionbank/QuestionBankParsers.kt
245 1314 K/app/KiyoriApp.kt
246 1313 K/design/theme/KiyoriThemePack.kt
247 1312 apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceBackupManager.kt
248 1310 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/CanvasModel.kt
249 1308 apps/android/src/compatibility/java/com/ai/assistance/operit/core/player/runtime/PlayerRuntimeService.kt
250 1308 libraries/nightmare/upstream/app/src/test/java/com/abrah/nightmare/canvas/CanvasStateTest.kt
251 1305 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateMultiWebAppScreen.kt
252 1302 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/ModelsScreen.kt
253 1298 K/feature/browser/WebSessionDownloadDrawer.kt
254 1298 K/runtime/tools/javascript/JsNativeInterfaceDelegates.kt
255 1298 libraries/reader/app/src/main/java/io/legado/app/data/dao/BookDao.kt
256 1295 K/feature/chat/components/ChatScreenContent.kt
257 1294 K/feature/browser/WebSessionNetworkLogSheet.kt
258 1291 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellGallery.kt
259 1283 K/feature/browser/WebSessionBrowserTopBar.kt
260 1283 K/runtime/tools/agent/session/HostedShowerSession.kt
261 1280 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/AiCastDialogSheet.kt
262 1274 K/runtime/workflows/WorkflowExecutor.kt
263 1272 K/feature/browser/WebSessionWebElementOverlays.kt
264 1272 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/CanvasState.kt
265 1270 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/AppModifierScreen.kt
266 1268 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/OnlineMusicSearchDialog.kt
267 1266 K/feature/extensions/screens/UnifiedMarketScreen.kt
268 1264 K/runtime/tools/builtin/standard/LinuxFileSystemTools.kt
269 1263 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/TypographyTabs.kt
270 1261 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt
271 1260 libraries/reader/app/src/main/java/io/legado/app/ui/widget/image/PhotoView.kt
272 1259 K/ui/components/KiyoriDshControls.kt
273 1259 libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/TocScreen.kt
274 1254 libraries/reader/app/src/main/java/io/legado/app/help/config/ThemePackageManager.kt
275 1247 libraries/reader/app/src/main/java/io/legado/app/data/repository/AiToolRepository.kt
276 1246 K/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt
277 1246 libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/layout/ReaderPaginatorTest.kt
278 1243 libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt
279 1231 K/feature/extensions/dialogs/PackageDetailsDialog.kt
280 1230 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/python/PythonDependencyManager.kt
281 1230 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/LinuxEnvironmentScreen.kt
282 1227 K/feature/settings/screens/appearance/KiyoriThemeStudioSheet.kt
283 1227 tools/shower/app/src/main/java/com/ai/assistance/shower/DisplaySemanticEngine.java
284 1220 apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt
285 1220 K/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt
286 1217 libraries/reader/app/src/main/java/io/legado/app/data/repository/manga/translation/MangaTranslationRepository.kt
287 1216 K/feature/chat/webview/workspace/WorkspaceSetup.kt
288 1216 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/RuntimeDepsScreen.kt
289 1214 K/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt
290 1212 libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt
291 1211 apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/LocalWebServer.kt
292 1211 apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIHostedWebSearchResponseParserTest.kt
293 1209 K/app/ai/shell/KiyoriFileHomePage.kt
294 1209 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/MaskWindow.kt
295 1208 libraries/reader/app/src/main/java/io/legado/app/help/JsExtensions.kt
296 1207 K/feature/extensions/screens/PackageEnvironmentVariablesSheet.kt
297 1206 K/data/repository/AvatarRepository.kt
298 1206 K/feature/documents/DocumentViewerDrawers.kt
299 1206 apps/android/src/test/java/com/kiyori/feature/documents/DocumentOfficeEngineTest.kt
300 1204 K/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt
301 1200 K/platform/services/floating/FloatingWindowManager.kt
302 1200 libraries/reader/app/src/main/java/io/legado/app/help/http/ObsoleteUrlFactory.kt
303 1199 apps/android/src/compatibility/java/com/ai/assistance/operit/provider/MemoryDocumentsProvider.kt
304 1197 libraries/reader/app/src/main/java/io/legado/app/ui/main/homepage/HomepageViewModel.kt
305 1196 K/runtime/browser/userscript/storage/UserscriptRepository.kt
306 1196 apps/android/src/test/java/com/kiyori/feature/anime/AnimeScreenTest.kt
307 1192 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt
308 1189 K/feature/chat/details/WorkspaceChangesEngine.kt
309 1188 libraries/reader/app/src/main/java/io/legado/app/lib/icu4j/CharsetRecog_sbcs.java
310 1187 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellServerModes.kt
311 1186 K/feature/settings/screens/FunctionalConfigScreen.kt
312 1179 K/feature/chat/components/part/PhoneAutomationResultCard.kt
313 1174 K/data/mcp/plugins/MCPStarter.kt
314 1172 K/feature/chat/components/visual/NativeVisualCardRenderer.kt
315 1171 K/app/ai/shell/CodexSettingsPage.kt
316 1171 K/feature/extensions/screens/SkillConfigScreen.kt
317 1169 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/SettingsScreen.kt
318 1168 K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt
319 1158 K/runtime/browser/browser/BrowserAdBlockCompiledCache.kt
320 1155 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreatePhpAppScreen.kt
321 1146 K/ui/common/displays/UIAutomationProgressOverlay.kt
322 1143 libraries/reader/modules/book/src/main/java/me/ag2s/epublib/domain/Relator.java
323 1141 apps/android/src/test/java/com/kiyori/runtime/player/PlayerPolicyTest.kt
324 1141 libraries/reader/app/src/main/java/io/legado/app/ui/book/toc/TocViewModel.kt
325 1140 K/app/ai/shell/KiyoriSettingsHomePage.kt
326 1136 libraries/reader/app/src/main/java/io/legado/app/ui/book/manage/BookshelfManageScreenViewModel.kt
327 1133 K/feature/settings/screens/PersonaCardGenerationScreen.kt
328 1129 K/runtime/tools/builtin/standard/StandardQuestionBankTools.kt
329 1127 K/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt
330 1126 libraries/reader/app/src/main/java/io/legado/app/help/book/BookHelp.kt
331 1121 apps/android/src/compatibility/java/com/ai/assistance/operit/util/WaifuMessageProcessor.kt
332 1111 K/feature/chat/components/style/bubble/BubbleUserMessageComposable.kt
333 1106 K/runtime/tools/builtin/standard/MemoryQueryToolExecutor.kt
334 1105 libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchViewModel.kt
335 1104 libraries/reader/app/src/main/java/io/legado/app/ui/main/bookshelf/BookItem.kt
336 1103 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/gallery/GalleryPlayerScreen.kt
337 1099 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateGoAppScreen.kt
338 1095 K/feature/files/components/FileManagerChrome.kt
339 1094 K/feature/startup/screens/PluginLoadingScreen.kt
340 1094 K/feature/toolbox/screens/ffmpegtoolbox/studio/MediaProjectCompiler.kt
341 1094 K/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioModels.kt
342 1092 K/feature/toolbox/weather/ui/WeatherDetailCards.kt
343 1092 K/platform/network/MihomoConfigSanitizer.kt
344 1092 K/runtime/tools/javascript/JsComposeDslBridge.kt
345 1084 K/app/ai/shell/KiyoriSettingsSearchCatalog.kt
346 1084 tools/shower/app/src/main/java/com/ai/assistance/shower/Main.java
347 1078 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreatePythonAppScreen.kt
348 1077 K/data/preferences/ModelConfigManager.kt
349 1076 K/data/agent/SubagentStore.kt
350 1075 libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/layout/ReaderPaginator.kt
351 1073 K/runtime/api/voice/HttpVoiceProvider.kt
352 1073 libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/AnalyzeUrl.kt
353 1071 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionRuntime.kt
354 1070 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/Workflows.kt
355 1069 libraries/reader/app/src/main/java/io/legado/app/help/config/ReadBookConfig.kt
356 1068 tools/shower/app/src/main/java/com/ai/assistance/shower/InputController.java
357 1065 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/PortManagerScreen.kt
358 1059 K/feature/chat/components/SubagentSettingsSheet.kt
359 1057 K/feature/assistant/components/AvatarConfigSection.kt
360 1055 libraries/reader/app/src/main/java/io/legado/app/model/analyzeRule/QueryTTF.java
361 1054 K/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt
362 1052 K/runtime/config/FunctionalPrompts.kt
363 1049 K/ui/common/markdown/EnhancedTableBlock.kt
364 1047 K/runtime/api/chat/library/MemoryLibrary.kt
365 1045 K/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt
366 1042 libraries/reader/app/src/main/java/io/legado/app/service/TTSReadAloudService.kt
367 1041 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateWordPressAppScreen.kt
368 1040 K/feature/settings/sections/AdvancedSettingsSection.kt
369 1040 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/canvas/WorkflowIo.kt
370 1040 libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt
371 1039 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/PlayStoreScreen.kt
372 1034 libraries/reader/app/src/main/java/io/legado/app/ui/book/readaloud/cast/CastPoolWidgets.kt
373 1032 K/runtime/api/chat/llmprovider/MNNProvider.kt
374 1032 libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Graph.kt
375 1031 K/app/shell/KiyoriSoftwareHome.kt
376 1024 libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/apkbuilder/ApkConfig.kt
377 1023 apps/android/src/compatibility/java/com/ai/assistance/operit/data/mcp/MCPLocalServer.kt
378 1023 K/ui/common/markdown/CanvasMonospaceCodeBlockBody.kt
379 1021 libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBarTitle.kt
380 1020 libraries/reader/app/src/main/java/io/legado/app/ui/main/MainScreen.kt
381 1016 K/feature/settings/screens/ExternalHttpChatSettingsScreen.kt
382 1014 K/runtime/browser/browser/BrowserMediaCandidate.kt
383 1013 K/feature/anime/AnimeScreen.kt
384 1013 libraries/reader/app/src/main/java/io/legado/app/service/ExportBookService.kt
385 1012 K/feature/browser/WebSessionDownloadDrawerDialogs.kt
386 1005 libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoMetadataSections.kt
387 1003 K/runtime/config/SystemToolPrompts.kt
388 1001 K/feature/toolbox/music/MusicPlayerPage.kt
389 1001 K/runtime/extensions/plugins/screencontrol/ScreenControlTools.kt
```

## 文档证据与漂移复核

严格按小写 .md 得 7,060 份，忽略大小写为 7,064 份，另 4 份在 .cxx。小写口径为 Git 跟踪 888、work 恢复区 4,249、.cxx 依赖 1,923。Git 中 docs 588。来源清单豁免 72 份，门禁读 816 份，再扣 132 份技能原文后 684 份参与目录生成输入，其中 16 份模板、许可或夹具不套用正文样式，668 份受管。完整目录跳过自身、专项目录和 123 份历史目录文件，按主题应收 559 行。专项目录核对 103/103。CONTEXT:65 附近题库算法及 84–91 附近对话细节宜下沉到已有契约，以索引保留状态所有者、兼容边界与迁移指针。
668 份未见 BOM、CRLF、缺末尾换行、异常 H1、跳级、围栏、表格、本地链接和常见锚点问题。30 篇超过 400 行无常见导航标识，含生成目录。文件名 3 个大小写混用，中文英文混用 0，162 个含连字符、459 个含下划线、122 个两者兼有，类别可重叠。历史日期、镜像、生态入口优先豁免。ADR 不补号，保留浏览器专项缺号 20，UI 专项 01 冲突按完整名称引用。103 个 index 中 89 个含 verification_pending，按文字命中统计，不等同 89 项均未交付。257 份 TODO 文档含该标记。
全盘小写口径 BOM 0，CRLF 1,074，缺末尾换行 535。对受管范围外只做聚合测量，应用相同语法可能误判上游格式，禁止据此整理缓存、原文或恢复区。长文和路径复核清单见方案。

### 当前需要纠偏的事实

- `docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:47–72` 的 13 个模块缺后加的 5 个。补 `:webtoapp → libraries/webtoapp`、`:webtoapp:shell → libraries/webtoapp/shell`、`:agent-runtime-contract → libraries/agent-runtime-contract`、`:codex-runtime → apps/codex-runtime`、`:antigravity-runtime → apps/antigravity-runtime`。同时标明 reader 映射到 libraries/reader/app，book、rhino 映射到 libraries/reader/modules 下。CONTEXT.md:156 的原九个加阅读三项、ci/README.md:30 的九个均改为权威链接。质量矩阵按 QUALITY_VALIDATION.md:85–86 核对实际任务图。
- `docs/doc-src/contracts/ai_execution.md:630` 把 33 称为当前值。AppDatabase.kt:1402 实际为 37，1438–1440 注册最后三段迁移。config/architecture/stable-identifiers.txt:8 锁 34。unified_accounts_and_engines.md:41–44 已写 37。CONTEXT 中 33、34 是历史迁移叙述，保留发生顺序并补当前指针。
- `docs/SCRIPT_DEV_GUIDE.md:84,154,166,168,175,177,896` 约定 extensions，Windows 三处仍指向 examples。统一到实际生成目录，避免双反斜杠示例混淆。799 行指向不存在的 extensions/various_output.ts，先验证替代示例，无法证明等价时撤掉现有实物断言。
- `docs/CATALOG.md:45` 后应增加 `.agents/project-memory/2026-12-25-test-parallelism-and-dsh-controls-kit.md`。仅此一行，TODO 目录无差异。上述结论来自内存比较 catalog_content 的输出，未改目录。
- 当前名称易误读。ToolboxCatalog 是文件与概念，具体函数为 ToolboxCatalog.kt:328 的 buildToolboxCatalog 和 ToolboxPage.kt:154 的 rememberToolboxCatalog。config/architecture/README.md:416、423–425 有日期的 DocumentLibraryScreen 和 KiyoriMiniAppSettingsPage、KiyoriMiniAppsPage 需标明当时快照。DocumentLibraryScreen.kt:68 现有函数为 DocumentHomeScreen。旧类名不能直接当当前入口，也不删除当日记录。

### 历史与反例

- cross_platform_toolchains.md:114 及 cross_platform_validation.md:42、60、156、160–162 的五种 tools/cross_platform 命令路径均不存在。两文第 3–5 行已有 ADR 0009 历史标记，原样留存。现行入口为 docs/doc-src/dev-core/android_validation.md。正式入口及工具说明中的路径检索对 187 处存在的 Python 示例另作比对，动态参数要看共享解析器，例如 verify_harem_generation_pipeline.py:26–32 通过循环生成参数。
- anima_local_generation.md:14 的 LocalImageGenerationScreen 由第 3–5 行限定为兼容依据。product_shell.md:135 明写旧 GlobalDisplaySettingsScreen 和 ThemeSettingsScreen 已退役，AgentGeneralSettingsScreens.kt:57–60 可核对当前承接。ARCH041 的旧消费快照单独修正。accessibility_automation.md:78、82 是已退役包和路由说明。Flutter 模板和项目 Flutter runner 分开，避免误删用户模板。
- 文件名混用的三个入口为 README.en.md、apps/android/src/main/cpp/streamnative/kmpREADME.md、tools/adb/JS_ADB_README_zh.md。保留双语和上游拼写。连字符与下划线共现的 122 个受管文件属于日期历史。混合分隔符与中文英文混用不等价。全盘中英混名 2 个均在 work，大小写混用 388 个，含连字符 1,201 个，含下划线 3,563 个，两分隔符共现 616 个。物理库存含依赖与恢复文件，禁止机械改名。
- 重命名决策为本轮零强制迁移。ui_style_unification 的 01_full_inventory.md 和 01_material_design_plan.md 保留现名，index 以“盘点、方案、02 覆盖”排序。若维护者以后确认允许消歧，可单独评审 01_full_inventory.md → full_inventory.md，作为持续清单而非编号步骤。先查裸路径、脚本和外部书签。kiyori_browser_product_completion 缺 20 不补。无其他同目录数字下划线序列内部缺号或冲突。
- agreement_version_confirmation/index.md:8–12 已明示 superseded，可归入历史导航并保留替代指针。issue_767_avatar_config_persistence/index.md:29–35 已列回归与 DONE，阶段证据可归档，保留稳定索引。其余 complete 或 completed 候选 api_key_onboarding、user_md_profile、kiyori_browser_ui_refactor、pr_check_redesign、toolpkg_engine_timeout 须先查分项和后续引用。enterprise_product_audit/index.md:2、57 的状态范围不同，严禁整体归档。已存在历史证据不重写。

### 非受管区语法观测

以下全部是信号。逐组按小写 .md 和现有解析函数重算。标题数按 HTML h1 与 ATX 识别；陈旧源码快照、第三方 Markdown 扩展和不同工作目录会影响结果。link 为 check_file 报出的相对目标，other 为 local_reference_issues 的非锚点项，两者可能重叠，不能求和当唯一断链。无任何网络请求。

```text
protected  n ×220，长文无导航 ×23，缺H1 ×103，代码围栏缺少语言 ×135，表格 ×2，标题层级 ×7，多H1 ×3，代码围栏未闭合 ×1，link ×6，other ×23，anchor ×25，CRLF ×37，缺末尾换行 ×138
.cxx  n ×1923，缺H1 ×257，长文无导航 ×62，标题层级 ×137，代码围栏缺少语言 ×922，多H1 ×63，表格 ×477，代码围栏未闭合 ×7，link ×309，other ×589，anchor ×101，CRLF ×6，缺末尾换行 ×78
work  n ×4249，缺H1 ×402，标题层级 ×29，代码围栏缺少语言 ×454，长文无导航 ×193，多H1 ×11，表格 ×15，代码围栏未闭合 ×2，link ×513，other ×551，anchor ×57，CRLF ×1031，缺末尾换行 ×319
```

### 30 篇长文导航复核

```text
2222 docs/TODO/kiyori_browser_product_completion/13_player_online_playback_reliability_and_compatibility.md
2022 docs/doc-src/architecture/browser_plugin_platform.md
1901 docs/TODO/mt_file_manager_replica/index.md
1400 docs/CATALOG.md
1236 K/runtime/tools/javascript/README.md
1196 docs/TODO/ui_style_unification/index.md
1194 docs/TODO/kiyori_architecture_refactor/14_validation_command_catalog.md
1124 docs/doc-src/architecture/anima_local_generation.md
1108 docs/TODO/ai_chat_experience_refinement/index.md
942 docs/TODO/document_workbench/index.md
842 docs/TODO/unified_model_capability_and_resumable_execution/index.md
747 docs/TODO/music_player_migration/index.md
736 docs/TODO/toolbox_refinement/index.md
671 docs/doc-src/contracts/ai_execution.md
660 tools/adb/JS_ADB_README.md
651 docs/TODO/kazumi_anime/index.md
649 docs/doc-src/architecture/music_player.md
626 docs/TODO/document_workbench/02_professional_workbench.md
608 docs/TODO/documentation_system_refinement/index.md
578 docs/TODO/api_provider_configuration_redesign/index.md
574 tools/adb/JS_ADB_README_zh.md
567 docs/TODO/kiyori_browser_product_completion/05_download_center_and_settings.md
563 K/platform/util/stream/README.md
547 docs/TODO/agent_task_and_project_workspace/index.md
530 docs/doc-src/architecture/document_workbench.md
525 docs/TODO/unified_accounts_and_engines/index.md
510 config/architecture/README.md
507 docs/TODO/memory_knowledge_refinement/index.md
445 docs/doc-src/architecture/anima_qnn_flexible_canvas.md
434 docs/doc-src/contracts/extensions_workspace.md
```

### 名称与路径比对候选

以下是定位队列，不能按条数算作已确认错误。第一组从正式说明、入口和工具说明的行内代码匹配常见类型后缀，未找到同名 Kotlin 或 Java 类型、函数、别名声明。可能涉及 SDK、属性、AIDL、文件别名或外部示例。第二组在 684 份目录输入中排除 history，按仓库根相对路径和 Kotlin/Java 文件名比对，含缩写路径、未来方案和旧 TODO。相对目录、生成资产、特定提交必须按原文复核。

```text
ToolboxCatalog ← CONTEXT.md:57, docs/doc-src/contracts/legado_md3_reading.md:60, docs/doc-src/contracts/product_shell.md:70, docs/doc-src/contracts/product_shell.md:112, docs/doc-src/contracts/product_shell.md:197, docs/doc-src/contracts/toolbox_workbench.md:11, docs/doc-src/contracts/toolbox_workbench.md:14
DocumentLibraryScreen ← config/architecture/README.md:416
KiyoriMiniAppSettingsPage ← config/architecture/README.md:424
KiyoriMiniAppsPage ← config/architecture/README.md:424
LocalImageGenerationScreen ← docs/doc-src/architecture/anima_local_generation.md:14
NewTabProvider ← docs/doc-src/architecture/browser_plugin_platform.md:77
JSManager ← docs/doc-src/architecture/browser_plugin_platform.md:134
BrowserPluginPermissionStore ← docs/doc-src/architecture/browser_plugin_platform.md:471
BrowserPluginRuntimeCoordinator ← docs/doc-src/architecture/browser_plugin_platform.md:472, docs/doc-src/architecture/browser_plugin_platform.md:1731
BrowserPluginCatalog ← docs/doc-src/architecture/browser_plugin_platform.md:473
BrowserPluginCenterStateStore ← docs/doc-src/architecture/browser_plugin_platform.md:474
BrowserPluginDraftRepository ← docs/doc-src/architecture/browser_plugin_platform.md:475
OpenPlugin ← docs/doc-src/architecture/browser_plugin_platform.md:559
UninstallPlugin ← docs/doc-src/architecture/browser_plugin_platform.md:563
SessionUiBridge ← docs/doc-src/architecture/chat_runtime_foreground_service_plan.md:115
DocumentPrintAdapter ← docs/doc-src/architecture/document_workbench.md:209
FileProvider ← docs/doc-src/architecture/kiyori_file_manager.md:565, docs/doc-src/contracts/image_processing.md:20, docs/doc-src/contracts/image_processing.md:62
BrowserActivity ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:617
BrowserWindowRepository ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:618
BrowserScreen ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:619
MusicSongPage ← docs/doc-src/architecture/music_player.md:13, docs/doc-src/architecture/music_player.md:101
MediaSession ← docs/doc-src/architecture/music_player.md:242
DownloadManager ← docs/doc-src/architecture/music_player.md:329
MusicLibraryRepository ← docs/doc-src/architecture/music_player.md:354
MusicAccountStore ← docs/doc-src/architecture/music_player.md:355
MusicProviderRegistry ← docs/doc-src/architecture/music_player.md:356
MusicSyncCoordinator ← docs/doc-src/architecture/music_player.md:360
ViewOutlineProvider ← docs/doc-src/contracts/accessibility_automation.md:84
LocalIsCurrentScreen ← docs/doc-src/contracts/bilibili_library.md:20, docs/doc-src/contracts/product_shell.md:185
UserScreen ← docs/doc-src/contracts/bilibili_library.md:134, docs/doc-src/contracts/bilibili_library.md:163
DownloadInfoScreen ← docs/doc-src/contracts/bilibili_library.md:135, docs/doc-src/contracts/bilibili_library.md:164
VideoDownloadScreen ← docs/doc-src/contracts/bilibili_library.md:136, docs/doc-src/contracts/bilibili_library.md:164
AnalysisScreen ← docs/doc-src/contracts/bilibili_library.md:137
DownloadScreen ← docs/doc-src/contracts/bilibili_library.md:138
LikeVideoViewModel ← docs/doc-src/contracts/bilibili_library.md:163
UserFolderScreen ← docs/doc-src/contracts/bilibili_library.md:163
UserPlayHistoryViewModel ← docs/doc-src/contracts/bilibili_library.md:163
BangumiFollowViewModel ← docs/doc-src/contracts/bilibili_library.md:164
BILIBILIWebAPIService ← docs/doc-src/contracts/bilibili_library.md:164
PtySession ← docs/doc-src/contracts/cross_platform_runtime_boundary.md:165
PlanSubmissionCoordinator ← docs/doc-src/contracts/extensions_workspace.md:178
AdmissionController ← docs/doc-src/contracts/extensions_workspace.md:328
AnimeProxyBridge ← docs/doc-src/contracts/kazumi_anime.md:173
ProxyController ← docs/doc-src/contracts/network_proxy.md:12
SetupScreen ← docs/doc-src/contracts/platform_storage.md:255
TerminalManager ← docs/doc-src/contracts/platform_storage.md:255
GlobalDisplaySettingsScreen ← docs/doc-src/contracts/product_shell.md:135
ThemeSettingsScreen ← docs/doc-src/contracts/product_shell.md:135
IAntigravitySession ← docs/doc-src/contracts/unified_accounts_and_engines.md:12, docs/doc-src/contracts/unified_accounts_and_engines.md:100
BackHandler ← docs/doc-src/contracts/webtoapp_packaging.md:33
KiyoriAiCenterPage ← docs/doc-src/decisions/0004_modal_ai_drawer_navigation.md:43
FFprobeSession ← docs/doc-src/dev-core/FFMPEG_ARCHITECTURE.md:335
StrikeHandler ← docs/doc-src/dev-core/android_validation.md:80
ContentProvider ← docs/doc-src/package-dev/android.md:3, docs/doc-src/package-dev/android.md:118
SystemManager ← docs/doc-src/package-dev/android.md:3, docs/doc-src/package-dev/android.md:130
DeviceController ← docs/doc-src/package-dev/android.md:3, docs/doc-src/package-dev/android.md:150
BlockSession ← tools/anima/README.md:592
VpnService ← tools/mihomo_runtime/README.md:40
```

```text
TerminalScrollHandle.kt ← .agents/project-memory/2026-12-13-projects-drawer-and-conversation-inspector-redesign.md:22
apps/android/.../capability/engines/RuntimeWorkspacePromptContract.kt ← .agents/project-memory/2026-12-24-unified-workspace-and-sandbox-storage-governance.md:7
app/build.gradle.kts ← apps/android/src/main/assets/templates/android/README.md:104, apps/android/src/main/assets/templates/android/README.md:120
app/src/main/res/values/strings.xml ← apps/android/src/main/assets/templates/android/README.md:114
app/src/main/java/.../ui/theme/Color.kt ← apps/android/src/main/assets/templates/android/README.md:125
android/setup_android_env.sh ← apps/android/src/main/assets/templates/flutter/README.md:7, apps/android/src/main/assets/templates/flutter/README.md:17, apps/android/src/main/assets/templates/flutter/README.md:25
Java.java ← apps/android/src/main/java/com/kiyori/runtime/tools/javascript/README.md:496, apps/android/src/main/java/com/kiyori/runtime/tools/javascript/README.md:505, apps/android/src/main/java/com/kiyori/runtime/tools/javascript/README.md:564, apps/android/src/main/java/com/kiyori/runtime/tools/javascript/README.md:579, apps/android/src/main/java/com/kiyori/runtime/tools/javascript/README.md:840, apps/android/src/main/java/com/kiyori/runtime/tools/javascript/README.md:840, docs/SCRIPT_DEV_GUIDE.md:593, docs/SCRIPT_DEV_GUIDE.md:596, docs/SCRIPT_DEV_GUIDE.md:599, docs/SCRIPT_DEV_GUIDE.md:617, docs/SCRIPT_DEV_GUIDE.md:617, docs/SCRIPT_DEV_GUIDE.md:622, docs/SCRIPT_DEV_GUIDE.md:623, docs/TOOLPKG_FORMAT_GUIDE.md:1149, docs/TOOLPKG_FORMAT_GUIDE.md:1149, docs/doc-src/dev-core/JAVA_BRIDGE_INTERFACE.md:31, docs/doc-src/dev-core/JAVA_BRIDGE_INTERFACE.md:161, docs/doc-src/dev-core/JAVA_BRIDGE_INTERFACE.md:161, docs/doc-src/dev-core/JAVA_BRIDGE_INTERFACE.md:200, docs/doc-src/dev-core/JAVA_BRIDGE_INTERFACE.md:205
extensions/my_first_script.js ← docs/SCRIPT_DEV_GUIDE.md:168, docs/SCRIPT_DEV_GUIDE.md:177
NativeInterface.java ← docs/SCRIPT_DEV_GUIDE.md:586, docs/SCRIPT_DEV_GUIDE.md:647, docs/SCRIPT_DEV_GUIDE.md:649
extensions/various_output.ts ← docs/SCRIPT_DEV_GUIDE.md:799
extensions/my_script.js ← docs/SCRIPT_DEV_GUIDE.md:917
AgentTaskPanel.kt ← docs/TODO/agent_task_and_project_workspace/index.md:152
apps/android/src/main/java/com/ai/assistance/operit/ui/features/agreement/screens/AgreementScreen.kt ← docs/TODO/agreement_version_confirmation/01_agreement_version_gate.md:32
CreateScriptDialog.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:168, docs/TODO/ui_style_unification/index.md:173, docs/TODO/ui_style_unification/index.md:179
AutoGlmOneClickToolScreen.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:198
AutoGlmToolScreen.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:199
GlobalDisplaySettingsScreen.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:270, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:90, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:238, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:246, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:247, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:255, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:266, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:272, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:338, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:352, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:354, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:415, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:512, docs/TODO/kiyori_settings_information_architecture/index.md:47
ThemeSettingsScreen.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:281, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:338, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:416, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:457, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:512, docs/TODO/kiyori_settings_information_architecture/index.md:47
TerminalScreen.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:295
SetupScreen.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:297, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:93, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:317
SSHConfigScreen.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:298, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:93
TerminalHome.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:299
VirtualKeyboardCustomizationDialog.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:300
CanvasTerminalCompose.kt ← docs/TODO/ai_chat_experience_refinement/01_surface_inventory.md:301
tools/cross_platform/audit_android.py ← docs/TODO/ai_interrupted_turn_recovery/index.md:861, docs/TODO/anima_local_generation/index.md:2406, docs/TODO/kiyori_cross_platform_refactor/04_engineering_delivery.md:9, docs/TODO/kiyori_product_shell/index.md:66, docs/TODO/nightmare_mobile_integration/04_kiyori_ui.md:49, docs/TODO/speech_synthesis_rework/index.md:44, docs/TODO/toolbox_refinement/index.md:221, docs/TODO/toolbox_refinement/index.md:409, docs/TODO/toolbox_refinement/index.md:582, docs/doc-src/dev-core/cross_platform_validation.md:42
apps/flutter/app/android/app/src/main/kotlin/app/operit/AndroidUiAutomation.kt ← docs/TODO/ai_screen_control/01_reliability_and_interaction.md:86
UiServerMain.java ← docs/TODO/ai_screen_control/01_reliability_and_interaction.md:87, docs/TODO/ai_screen_control/index.md:23
ShellUiAutomation.java ← docs/TODO/ai_screen_control/01_reliability_and_interaction.md:87, docs/TODO/ai_screen_control/index.md:23
DisplayInput.java ← docs/TODO/ai_screen_control/01_reliability_and_interaction.md:87
Actuator.kt ← docs/TODO/ai_screen_control/index.md:5
MainScreenDriver.kt ← docs/TODO/ai_screen_control/index.md:5
PrivilegedDisplayCore.kt ← docs/TODO/ai_screen_control/index.md:5
KiyoriPhotoWorkbench.kt ← docs/TODO/android_focus/index.md:640
PromptLibraryRepository.kt ← docs/TODO/anima_local_generation/reference_research.md:11
tools/native_ripgrep/Cargo.toml ← docs/TODO/code_runner_terminal_toolchain/index.md:161
CommandEnvelope.kt ← docs/TODO/code_runner_terminal_toolchain/index.md:354
Document.java ← docs/TODO/document_workbench/02_professional_workbench.md:198
app/lint-baseline.xml ← docs/TODO/documentation_system_refinement/02_lint_baseline_history.md:29
apps/android/build/lint-baseline-current.xml ← docs/TODO/documentation_system_refinement/02_lint_baseline_history.md:42, docs/TODO/documentation_system_refinement/02_lint_baseline_history.md:59, docs/TODO/documentation_system_refinement/02_lint_baseline_history.md:104, docs/TODO/runtime_performance_refinement/index.md:74
OperitApplication.kt ← docs/TODO/documentation_system_refinement/02_lint_baseline_history.md:129, docs/TODO/kiyori_architecture_refactor/04_upstream_sync_strategy.md:157, docs/TODO/kiyori_architecture_refactor/13_architecture_guard_specification.md:533, docs/TODO/kiyori_architecture_refactor/15_m01_application_rename_exact_manifest.md:36
OperitPaths.kt ← docs/TODO/documentation_system_refinement/02_lint_baseline_history.md:135, docs/TODO/kiyori_architecture_refactor/14_validation_command_catalog.md:933, docs/TODO/kiyori_architecture_refactor/14_validation_command_catalog.md:965, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:1184, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:1297
ArchiveUtil.kt ← docs/TODO/enterprise_product_audit/01_audit_report.md:746, docs/TODO/enterprise_product_audit/01_audit_report.md:1043, docs/TODO/enterprise_product_audit/02_post_remediation_audit.md:101, docs/TODO/enterprise_product_audit/index.md:176
apps/android/src/main/java/com/kiyori/platform/util/ArchiveUtil.kt ← docs/TODO/enterprise_product_audit/01_audit_report.md:1043
ExportConfiguredSigningCertificate.java ← docs/TODO/enterprise_product_audit/03_third_round_audit.md:627
tools/cross_platform/activate.ps1 ← docs/TODO/kazumi_anime/index.md:417, docs/TODO/kiyori_product_shell/index.md:65, docs/TODO/music_player_migration/index.md:40
tools/cross_platform/build_android.py ← docs/TODO/kazumi_anime/index.md:418, docs/doc-src/dev-core/cross_platform_validation.md:156
tools/cross_platform/export_android.py ← docs/TODO/kazumi_anime/index.md:508, docs/TODO/kazumi_anime/index.md:550
ThrowableTextFormatter.kt ← docs/TODO/kiyori_architecture_refactor/13_architecture_guard_specification.md:317
OperitActivityLifecycleIntegration.kt ← docs/TODO/kiyori_architecture_refactor/13_architecture_guard_specification.md:350, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:881
KiyoriNotificationPermissionCapability.kt ← docs/TODO/kiyori_architecture_refactor/13_architecture_guard_specification.md:372, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:1039
OperitNotificationPermissionResources.kt ← docs/TODO/kiyori_architecture_refactor/13_architecture_guard_specification.md:377, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:1041
KiyoriShellPages.kt ← docs/TODO/kiyori_architecture_refactor/14_validation_command_catalog.md:290, docs/TODO/kiyori_architecture_refactor/14_validation_command_catalog.md:312, docs/TODO/kiyori_architecture_refactor/14_validation_command_catalog.md:333, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:66, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:527, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:846, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1016, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1152, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1157, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1162, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1178, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1203, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1208, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1231, docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1255, docs/TODO/kiyori_architecture_refactor/index.md:662, docs/TODO/kiyori_browser_product_completion/04_settings_home_and_browser_settings.md:309
KiyoriMainNotificationPermissionCoordinator.kt ← docs/TODO/kiyori_architecture_refactor/14_validation_command_catalog.md:518, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:702, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:1043, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:1054
apps/android/src/main/java/com/kiyori/platform/permission/KiyoriNotificationPermissionCapability.kt ← docs/TODO/kiyori_architecture_refactor/14_validation_command_catalog.md:896, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:1074, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:1089
OperitBackupDirs.kt ← docs/TODO/kiyori_architecture_refactor/14_validation_command_catalog.md:934, docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:1186
apps/android/src/main/java/com/ai/assistance/operit/core/application/OperitApplication.kt ← docs/TODO/kiyori_architecture_refactor/15_m01_application_rename_exact_manifest.md:45
apps/android/src/main/java/com/ai/assistance/operit/core/application/KiyoriApplication.kt ← docs/TODO/kiyori_architecture_refactor/15_m01_application_rename_exact_manifest.md:51, docs/TODO/kiyori_architecture_refactor/17_m02_application_platform_access_manifest.md:117, docs/TODO/kiyori_architecture_refactor/18_m03_application_package_move_manifest.md:84, docs/TODO/kiyori_browser_product_completion/12_player_process_crash_isolation.md:492
OperitHostCompositionLocals.kt ← docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:435
apps/android/src/main/java/com/ai/assistance/operit/ui/main/OperitApp.kt ← docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:478
apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainNotificationPermissionCoordinator.kt ← docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:715
apps/android/src/main/java/com/ai/assistance/operit/ui/main/shell/KiyoriShellPages.kt ← docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1289
apps/android/src/main/java/com/ai/assistance/operit/ui/main/navigation/AppRouteCatalog.kt ← docs/TODO/kiyori_architecture_refactor/19_m04_root_composition_and_shell_manifest.md:1348
apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriCollapsingSettingsPage.kt ← docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:163
apps/android/src/main/java/com/ai/assistance/operit/ui/theme/KiyoriSemanticTheme.kt ← docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:275
apps/android/src/main/java/com/ai/assistance/operit/ui/theme/Theme.kt ← docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:444
apps/android/theme/KiyoriTheme.kt ← docs/TODO/kiyori_architecture_refactor/20_m05_design_and_platform_manifest.md:487
apps/android/build/reports/lint-results-debug.xml ← docs/TODO/kiyori_architecture_refactor/21_quality_debt_and_stage4_readiness_manifest.md:67
Utils.kt ← docs/TODO/kiyori_architecture_refactor/25_repository_naming_and_cleanup.md:86
OperitApp.kt ← docs/TODO/kiyori_architecture_refactor/index.md:505, docs/TODO/kiyori_browser_topbar_search_toolbox_windows/04_self_qa_and_validation.md:51
BrowserWindowRepository.kt ← docs/TODO/kiyori_browser_navigation_and_session_restoration/index.md:1488
BrowserWebViewController.kt ← docs/TODO/kiyori_browser_navigation_and_session_restoration/index.md:1489
SettingsBrowserScreen.kt ← docs/TODO/kiyori_browser_product_completion/04_settings_home_and_browser_settings.md:190
BrowserPreferencesRepository.kt ← docs/TODO/kiyori_browser_product_completion/04_settings_home_and_browser_settings.md:190
KiyoriSettingsPages.kt ← docs/TODO/kiyori_browser_product_completion/04_settings_home_and_browser_settings.md:309
app/shell/KiyoriDataCleanupPage.kt ← docs/TODO/kiyori_browser_product_completion/07_browser_menu_capabilities.md:466
app/shell/KiyoriPersonalDataProjection.kt ← docs/TODO/kiyori_browser_product_completion/07_browser_menu_capabilities.md:470
apps/android/src/main/java/com/ai/assistance/operit/core/player/MpvPlayerEngine.kt ← docs/TODO/kiyori_browser_product_completion/12_player_process_crash_isolation.md:496
apps/android/src/main/java/com/ai/assistance/operit/core/player/PlayerMediaResolver.kt ← docs/TODO/kiyori_browser_product_completion/12_player_process_crash_isolation.md:497
apps/android/src/main/java/com/ai/assistance/operit/util/CrashRecoveryState.kt ← docs/TODO/kiyori_browser_product_completion/12_player_process_crash_isolation.md:508
apps/android/src/main/java/com/android/kiyori/browser/ui/BrowserTopBar.kt ← docs/TODO/kiyori_browser_topbar_search_toolbox_windows/01_source_mapping_and_capability_matrix.md:9
BrowserTopBar.kt ← docs/TODO/kiyori_browser_topbar_search_toolbox_windows/01_source_mapping_and_capability_matrix.md:10, docs/TODO/kiyori_browser_topbar_search_toolbox_windows/01_source_mapping_and_capability_matrix.md:11, docs/TODO/kiyori_browser_topbar_search_toolbox_windows/01_source_mapping_and_capability_matrix.md:12, docs/TODO/kiyori_browser_ui_refactor/01_source_mapping_and_architecture.md:24
WebSessionBrowserSearchScreen.kt ← docs/TODO/kiyori_browser_ui_refactor/01_source_mapping_and_architecture.md:24, docs/TODO/kiyori_browser_ui_refactor/01_source_mapping_and_architecture.md:60
BrowserActivity.kt ← docs/TODO/kiyori_browser_ui_refactor/01_source_mapping_and_architecture.md:25
WebSessionDownloadSheet.kt ← docs/TODO/kiyori_browser_ui_refactor/01_source_mapping_and_architecture.md:63
WebSessionBrowserPlaceholderSheet.kt ← docs/TODO/kiyori_browser_ui_refactor/01_source_mapping_and_architecture.md:70
WebSessionBottomToolbar.kt ← docs/TODO/kiyori_browser_ui_refactor/01_source_mapping_and_architecture.md:79, docs/TODO/kiyori_browser_ui_refactor/index.md:122
WebSessionMenuSheet.kt ← docs/TODO/kiyori_browser_ui_refactor/01_source_mapping_and_architecture.md:79, docs/TODO/kiyori_browser_ui_refactor/index.md:122
WebSessionTabSheet.kt ← docs/TODO/kiyori_browser_ui_refactor/01_source_mapping_and_architecture.md:79, docs/TODO/kiyori_browser_ui_refactor/index.md:122
crates/kiyori_core/src/chat/sse.rs ← docs/TODO/kiyori_cross_platform_refactor/03_r3_evidence.md:317
tools/cross_platform/test/responses_request_parity.json ← docs/TODO/kiyori_cross_platform_refactor/03_r3_evidence.md:445
HomeLandingPage.kt ← docs/TODO/kiyori_product_shell/03_web_search_and_adaptive_layout.md:21
HomeLandingSearch.kt ← docs/TODO/kiyori_product_shell/03_web_search_and_adaptive_layout.md:22, docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:225
HomeMainPager.kt ← docs/TODO/kiyori_product_shell/03_web_search_and_adaptive_layout.md:23
app/lib/ui/settings/settings_screen.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41
app/lib/ui/settings/settings_widgets.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:125
app/lib/ui/remote/agents_page.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:202
app/lib/ui/remote/agent_settings_page.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41
app/lib/ui/settings/personalization_page.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:242
app/lib/ui/features/permission_page.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:231
app/lib/ui/phone/phone_control_screen.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:261
app/lib/ui/engine_settings/subagent_settings_page.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:282
app/lib/ui/settings/appearance/appearance_page.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41
app/lib/ui/settings/interface_page.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41
docs/guide/zh/10-settings.md ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:41
apps/flutter/app/lib/ui/features/settings/screens/SettingsScreen.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:42
apps/flutter/app/lib/ui/features/settings/components/SettingsCategoryList.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:42
apps/flutter/app/lib/ui/features/settings/models/SettingsModels.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:42
apps/flutter/app/lib/ui/features/settings/appearance/AppearanceSettingsPanel.dart ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:42
apps/android/src/main/java/com/kiyori/feature/settings/screens/ThemeSettingsScreen.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:73
apps/android/src/main/java/com/kiyori/feature/settings/screens/GlobalDisplaySettingsScreen.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:82, docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:457
TerminalFontConfigManager.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:93
VirtualKeyboardConfigManager.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:93
KiyoriAgentSettingsPrimitives.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:125
KiyoriAgentPersonalizationPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:240
KiyoriScreenControlSettingsPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:259
KiyoriSubagentSettingsPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:280
KiyoriMemorySettingsPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:292
KiyoriTerminalEnvironmentPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:315
KiyoriEnvironmentVariablesPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:320
KiyoriAgentInteractionSettingsPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:352
KiyoriAgentNotificationSettingsPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:354
apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAgentPersonalizationPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:442
apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriScreenControlSettingsPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:446
apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriSubagentSettingsPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:447
apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMemorySettingsPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:448
apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriTerminalEnvironmentPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:450
apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriEnvironmentVariablesPage.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:451
apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAgentGeneralSettingsPages.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:455
Tab.kt ← docs/TODO/kiyori_settings_information_architecture/01_agent_settings_redesign.md:457
apps/android/src/main/java/com/kiyori/app/ai/weather/KiyoriWeatherModels.kt ← docs/TODO/kiyori_startup_performance/04_runtime_staging_weather_mcp_and_search.md:163
apps/android/src/main/java/com/kiyori/app/ai/weather/KiyoriWeatherRepository.kt ← docs/TODO/kiyori_startup_performance/04_runtime_staging_weather_mcp_and_search.md:164
libraries/terminal/.../OutputProcessor.kt ← docs/TODO/kiyori_terminal_ubuntu_identity_and_setup/01_identity_and_compatibility.md:5
TerminalManager.kt ← docs/TODO/kiyori_ubuntu_26_rootfs_upgrade/index.md:289
MemoryAppBar.kt ← docs/TODO/memory_knowledge_refinement/index.md:367
NavigationDrawer.kt ← docs/TODO/mt_file_manager_replica/index.md:938
tools/cross_platform/select_gradle_jdk.ps1 ← docs/TODO/nightmare_mobile_integration/04_kiyori_ui.md:50
extensions/openai_web_search/src/shared.ts ← docs/TODO/openai_hosted_web_search/11_20260829_optional_probe_and_relay_endpoint_plan.md:48
docs/doc-src/dev-core/ADDING_PACKAGES_AND_TOOLS.md ← docs/TODO/refactor_building_sys/14_documentation_and_cleanup.md:52
docs/doc-src/dev-core/DEBUG_INTERFACES.md ← docs/TODO/refactor_building_sys/14_documentation_and_cleanup.md:53
docs/doc-src/dev-core/DATA_RESCUE_SHELL.md ← docs/TODO/refactor_building_sys/14_documentation_and_cleanup.md:54
Tools.kt ← docs/doc-src/architecture/DEFAULT_TOOLS_ARCH.md:192, docs/doc-src/architecture/DEFAULT_TOOLS_ARCH.md:216
ToolRegistrations.kt ← docs/doc-src/architecture/DEFAULT_TOOLS_ARCH.md:215
config/TipConfigDialog.kt ← docs/doc-src/architecture/document_workbench.md:517
PaddingConfigDialog.kt ← docs/doc-src/architecture/document_workbench.md:517
HomeMinusOnePage.kt ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:437
HomeMinusOneSections.kt ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:437
HomeMinusOneData.kt ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:437
apps/android/src/main/java/com/android/kiyori/app/ui/HomeScreen.kt ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:640
apps/android/src/main/java/com/android/kiyori/app/ui/HomeMainPager.kt ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:641
apps/android/src/main/java/com/android/kiyori/app/ui/HomeNavigation.kt ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:642
apps/android/src/main/java/com/android/kiyori/app/ui/HomeLandingPage.kt ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:643
apps/android/src/main/java/com/android/kiyori/app/ui/HomeLandingSearch.kt ← docs/doc-src/architecture/kiyori_product_shell_and_navigation.md:644
config/defaultSetting.ts ← docs/doc-src/architecture/music_player.md:339
BuildNativeRipgrepTask.kt ← docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:202
Utils2.kt ← docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:202
NewManager.kt ← docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:202
tools/cross_platform/build_windows.py ← docs/doc-src/dev-core/cross_platform_toolchains.md:114, docs/doc-src/dev-core/cross_platform_validation.md:160, docs/doc-src/dev-core/cross_platform_validation.md:162
tools/cross_platform/check_android_mode.py ← docs/doc-src/dev-core/cross_platform_validation.md:60
tools/cross_platform/run_windows_probe.py ← docs/doc-src/dev-core/cross_platform_validation.md:161
LlmSession.kt ← docs/doc-src/research/mnn_toolcall_research.md:104
DragonBonesLoongExample.kt ← libraries/dragonbones/README.md:86
android/README.md ← tools/README.md:16
android/mobile-config.py ← tools/office_native_build/README.md:90
```

## 健壮性逐行定位

主业务 2,440 文件。原文双叹号 382 处、精确 getOrThrow 调用 88 处、仅空白的 Exception catch 49 处。屏蔽注释、字符串和字符字面量后，双叹号 308、getOrThrow 88、空 Exception 82，后者含只有注释的清理块。词法筛选不含插值内代码，不能等价为崩溃数。日志另扫 apps 主与兼容源码，52 行同时匹配日志、敏感关键词及变量特征。MCPStarter:286 输出键名与配置状态，HttpLogSanitizer:38–45 忽略值，不能按关键词定性泄密。风险优先按 LOG-01/02 核实。

### 分域和文件明细

每行依次为双叹号、getOrThrow、去注释后的空 Exception、原文仅空白的 Exception。文件明细为行号，重复表示同行多次，短横线为零。catch 允许任意变量名或下划线，未统计 Throwable 或更具体异常。

```text
runtime/tools  60 / 13 / 10 / 3
runtime/api  8 / 1 / 28 / 28
feature/chat  55 / 2 / 1 / 0
feature/toolbox  33 / 2 / 4 / 0
feature/extensions  10 / 20 / 0 / 0
feature/knowledge  22 / 0 / 1 / 0
platform/util  6 / 3 / 7 / 5
feature/documents  18 / 0 / 2 / 0
integration/ai  12 / 7 / 0 / 0
feature/settings  10 / 8 / 0 / 0
platform/services  3 / 1 / 6 / 6
app/ai  6 / 5 / 4 / 0
runtime/engines  2 / 11 / 0 / 0
ui/common  6 / 0 / 4 / 3
feature/bilibili  11 / 0 / 0 / 0
data/preferences  7 / 0 / 2 / 0
ui/components  3 / 0 / 4 / 0
platform/accounts  3 / 3 / 0 / 0
data/anima  5 / 0 / 0 / 0
feature/anime  4 / 0 / 1 / 0
runtime/browser  2 / 0 / 2 / 1
runtime/player  5 / 0 / 0 / 0
data/imageprocessing  0 / 4 / 0 / 0
feature/github  0 / 4 / 0 / 0
runtime/avatar  0 / 0 / 2 / 2
runtime/extensions  2 / 2 / 0 / 0
design/theme  3 / 0 / 0 / 0
feature/floating  2 / 0 / 0 / 0
platform/network  1 / 1 / 0 / 0
runtime/application  0 / 0 / 1 / 1
runtime/subpack  2 / 0 / 0 / 0
app/KiyoriApp.kt  0 / 1 / 0 / 0
app/theme  1 / 0 / 0 / 0
data/agent  1 / 0 / 0 / 0
data/engines  1 / 0 / 0 / 0
data/imagegeneration  1 / 0 / 0 / 0
data/mcp  0 / 0 / 1 / 0
feature/browser  1 / 0 / 0 / 0
feature/workflows  0 / 0 / 1 / 0
runtime/chat  1 / 0 / 0 / 0
runtime/performance  1 / 0 / 0 / 0
runtime/workflows  0 / 0 / 1 / 0
```

```text
K/app/KiyoriApp.kt  - / 772 / - / -
K/app/ai/components/AppContent.kt  323 / - / - / -
K/app/ai/shell/ConnectedServicePages.kt  - / 485,556,579,599,624 / - / -
K/app/ai/shell/KiyoriAccountSection.kt  - / - / 241,250,257 / -
K/app/ai/shell/KiyoriBilibiliAccountSection.kt  546 / - / - / -
K/app/ai/shell/KiyoriFileHomeManager.kt  306 / - / - / -
K/app/ai/shell/KiyoriFileHomePage.kt  197 / - / - / -
K/app/ai/shell/KiyoriNetworkProxySettingsPage.kt  547,548 / - / - / -
K/app/ai/shell/ProductAccountUi.kt  - / - / 74 / -
K/app/theme/KiyoriTheme.kt  152 / - / - / -
K/data/agent/ConversationTurnStepStore.kt  250 / - / - / -
K/data/anima/AnimaModelStore.kt  117,117,201,201,268 / - / - / -
K/data/engines/CodexQuotaRepository.kt  253 / - / - / -
K/data/imagegeneration/LocalImageWorkspaceStore.kt  26 / - / - / -
K/data/imageprocessing/ImageDraftStore.kt  - / 460,467,539,546 / - / -
K/data/mcp/plugins/MCPBridge.kt  - / - / 138 / -
K/data/preferences/FreeUsagePreferences.kt  - / - / 83,107 / -
K/data/preferences/UserPreferencesManager.kt  1812,1820,1828,1836 / - / - / -
K/data/preferences/WaifuPreferences.kt  242,250,258 / - / - / -
K/design/theme/KiyoriSurfaceTokens.kt  220 / - / - / -
K/design/theme/KiyoriThemePack.kt  975 / - / - / -
K/design/theme/KiyoriThemePackValidator.kt  160 / - / - / -
K/feature/anime/AnimeModels.kt  213 / - / - / -
K/feature/anime/AnimeRuleEngine.kt  - / - / 411 / -
K/feature/anime/AnimeSearchQuery.kt  49,49,55 / - / - / -
K/feature/bilibili/BiliCinemaScreen.kt  148 / - / - / -
K/feature/bilibili/BiliDetailContent.kt  235,238,244,269 / - / - / -
K/feature/bilibili/BiliFeedScreen.kt  118 / - / - / -
K/feature/bilibili/BiliLibraryScreen.kt  178,197,267 / - / - / -
K/feature/bilibili/BiliResourceScreen.kt  69 / - / - / -
K/feature/bilibili/BiliSharedUi.kt  122 / - / - / -
K/feature/browser/WebSessionBrowserTopBar.kt  392 / - / - / -
K/feature/chat/components/ChatHistoryProjectDrawer.kt  886,2117,2319 / - / - / -
K/feature/chat/components/ChatHistorySelector.kt  428,901,1245,1359,1438,1560,1616,1973,1992 / - / - / -
K/feature/chat/components/ChatScreenHeader.kt  156,160,164,164,165,165,188,242,248,327 / - / - / -
K/feature/chat/components/ChatStatisticsSheet.kt  920,920,1087 / - / - / -
K/feature/chat/components/LinkPreviewDialog.kt  - / 128 / - / -
K/feature/chat/components/MessageEditor.kt  495 / - / - / -
K/feature/chat/components/VirtualDisplayHeaderControl.kt  364 / - / - / -
K/feature/chat/components/attachments/AttachmentViewerDialog.kt  259 / - / - / -
K/feature/chat/components/lazy/CacheWindowLogic.kt  373,388,402,452,453 / - / - / -
K/feature/chat/components/lazy/LazyLayoutItemAnimator.kt  257,290,315,371,393 / - / - / -
K/feature/chat/components/lazy/LazyLayoutPrefetchState.kt  862 / - / - / -
K/feature/chat/components/lazy/PrefetchScheduler.android.kt  180 / - / - / -
K/feature/chat/components/part/CustomXmlRenderer.kt  - / - / 1427 / -
K/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt  782,792 / - / - / -
K/feature/chat/details/ConversationChangesTab.kt  1511 / - / - / -
K/feature/chat/details/ConversationWorkbench.kt  242,2066,2286 / - / - / -
K/feature/chat/details/WorkspaceChangesEngine.kt  772 / - / - / -
K/feature/chat/screens/AIChatScreen.kt  2455,2868 / - / - / -
K/feature/chat/webview/WebViewHandler.kt  708,711 / - / - / -
K/feature/chat/webview/WorkspaceFileSelector.kt  116 / - / - / -
K/feature/chat/webview/workspace/WorkspaceScreen.kt  62 / - / - / -
K/feature/chat/webview/workspace/WorkspaceSetup.kt  345 / 330 / - / -
K/feature/chat/webview/workspace/editor/EditorSyntaxHighlighter.kt  234 / - / - / -
K/feature/documents/DocumentMarkdownInline.kt  107,110,114 / - / - / -
K/feature/documents/DocumentNarrationPlayer.kt  151 / - / - / -
K/feature/documents/DocumentNovelControls.kt  92,107,432,435 / - / - / -
K/feature/documents/DocumentNovelLayout.kt  200 / - / - / -
K/feature/documents/DocumentNovelReadingBody.kt  146,147,159 / - / - / -
K/feature/documents/DocumentTextCanvas.kt  464 / - / 140,171 / -
K/feature/documents/DocumentWorkspace.kt  591,865,888,904,924 / - / - / -
K/feature/extensions/screens/ArtifactPublishScreen.kt  - / 253 / - / -
K/feature/extensions/screens/MCPConfigScreen.kt  503,505,514,521,540,564,570 / 1770 / - / -
K/feature/extensions/screens/PackageManagerScreen.kt  1286,1368,1369 / - / - / -
K/feature/extensions/screens/RepoMarketPublishScreen.kt  - / 147 / - / -
K/feature/extensions/screens/artifact/viewmodel/ArtifactMarketViewModel.kt  - / 205,270,428 / - / -
K/feature/extensions/screens/market/viewmodel/RepoMarketPublishViewModel.kt  - / 84,349 / - / -
K/feature/extensions/screens/market/viewmodel/UnifiedMarketAuthorViewModel.kt  - / 48,70 / - / -
K/feature/extensions/screens/market/viewmodel/UnifiedMarketBrowseViewModel.kt  - / 215,243,264,302,338,358 / - / -
K/feature/extensions/screens/market/viewmodel/UnifiedMarketManageViewModel.kt  - / 100,141,155,218 / - / -
K/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt  586 / - / - / -
K/feature/floating/ui/screenocr/screen/FloatingScreenOcrScreen.kt  710 / - / - / -
K/feature/github/GitHubOAuthCoordinator.kt  - / 34,55,57,76 / - / -
K/feature/knowledge/screens/GraphVisualizer.kt  120,121,533,534,543,544,609,610,643,667,670,681,757 / - / - / -
K/feature/knowledge/screens/MemoryScreen.kt  439,470,471,472,473,477,479,491 / - / - / -
K/feature/knowledge/screens/dialogs/MemoryLibrarySettingsSheet.kt  157 / - / - / -
K/feature/knowledge/viewmodel/MemoryViewModel.kt  - / - / 251 / -
K/feature/settings/screens/ArtifactStorageSettingsScreen.kt  - / 106,106,183 / - / -
K/feature/settings/screens/ChatHistorySettingsScreen.kt  502,563,645,781,1677,1735 / - / - / -
K/feature/settings/screens/ModelPromptsSettingsScreen.kt  1822 / 1528,1577 / - / -
K/feature/settings/screens/theme/ThemeSettingsBackgroundTab.kt  298 / - / - / -
K/feature/settings/screens/theme/ThemeSettingsChatTab.kt  279,457 / - / - / -
K/feature/settings/sections/ModelApiSettingsSection.kt  - / 575,612,652 / - / -
K/feature/toolbox/music/MusicPlayerPage.kt  203 / - / - / -
K/feature/toolbox/screens/apppermissions/AppPermissionsScreen.kt  688,934,935 / - / - / -
K/feature/toolbox/screens/ffmpegtoolbox/studio/MediaPreviewEngine.kt  - / - / 85 / -
K/feature/toolbox/screens/ffmpegtoolbox/studio/MediaSmartAnalyzer.kt  105,106 / - / 81 / -
K/feature/toolbox/screens/ffmpegtoolbox/studio/MediaStudioWorkspace.kt  339,366,390 / - / - / -
K/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioInspectorPanels.kt  575,575 / - / - / -
K/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioPreviewStage.kt  1491 / - / - / -
K/feature/toolbox/screens/imageprocessing/EditorExportSheet.kt  294 / - / - / -
K/feature/toolbox/screens/imageprocessing/EditorToolPanels.kt  470,470,577,577,1638 / - / - / -
K/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt  1824,1824 / - / - / -
K/feature/toolbox/screens/imageprocessing/ImageEditorViewModel.kt  2074,2661 / - / - / -
K/feature/toolbox/screens/logcat/LogConsoleRecords.kt  165 / - / - / -
K/feature/toolbox/screens/performance/MonitorAppGameTab.kt  260,760 / - / - / -
K/feature/toolbox/screens/performance/PerformanceCharts.kt  384 / - / - / -
K/feature/toolbox/screens/questionbank/QuestionBankOrdering.kt  374 / - / - / -
K/feature/toolbox/screens/questionbank/QuestionBankVectorIndex.kt  516,518,521,530 / - / - / -
K/feature/toolbox/screens/questionbank/ui/QuestionBankScreen.kt  179 / - / - / -
K/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt  115 / - / 262,294 / -
K/feature/toolbox/weather/data/WeatherRepository.kt  - / 406 / - / -
K/feature/toolbox/weather/data/provider/QWeatherProvider.kt  - / 169 / - / -
K/feature/workflows/components/ScheduleConfigDialog.kt  - / - / 65 / -
K/integration/ai/KiyoriGitHubAccountSection.kt  208 / 297 / - / -
K/integration/ai/engines/ArtifactTransferService.kt  143,152,219 / - / - / -
K/integration/ai/engines/ConversationRouteResolver.kt  102 / 147 / - / -
K/integration/ai/engines/EngineAssembly.kt  - / 985,1391 / - / -
K/integration/ai/engines/ModelDirectory.kt  368 / - / - / -
K/integration/ai/github/GitHubAccountSession.kt  170,170,243,251,251 / - / - / -
K/integration/ai/github/GitHubAccountStore.kt  43 / - / - / -
K/integration/ai/github/GitHubDeviceLogin.kt  - / 60,75,90 / - / -
K/platform/accounts/bilibili/BilibiliAccountStore.kt  108 / - / - / -
K/platform/accounts/chatgpt/ChatGptConnectionOwner.kt  130 / 122,124,126 / - / -
K/platform/accounts/doubao/DoubaoAccountRepository.kt  101 / - / - / -
K/platform/network/KiyoriNetworkProxyManager.kt  716 / 493 / - / -
K/platform/services/core/AttachmentDelegate.kt  - / - / 1096 / 1096
K/platform/services/core/ExternalEngineTurnRunner.kt  - / 905 / - / -
K/platform/services/core/MessageCoordinationDelegate.kt  1775 / - / - / -
K/platform/services/core/MessageProcessingDelegate.kt  2747,2753 / - / - / -
K/platform/services/floating/FloatingWindowManager.kt  - / - / 125,129,753,1084,1088 / 125,129,753,1084,1088
K/platform/util/GithubReleaseUtil.kt  - / - / 166 / 166
K/platform/util/HttpMultiPartDownloader.kt  - / - / 326 / 326
K/platform/util/ImagePoolManager.kt  - / - / 549 / 549
K/platform/util/MediaPoolManager.kt  - / - / 545 / 545
K/platform/util/StreamingJsonXmlConverter.kt  - / - / 160 / 160
K/platform/util/WaifuStreamUpdates.kt  - / 164,175,193 / - / -
K/platform/util/markdown/SmartString.kt  57,63 / - / - / -
K/platform/util/stream/StreamGroup.kt  172,173 / - / - / -
K/platform/util/stream/StreamKmpGraph.kt  - / - / 319 / -
K/platform/util/stream/StreamOperators.kt  135,135 / - / 339 / -
K/runtime/api/chat/llmprovider/ApiKeyPoolAvailabilityTester.kt  - / 205 / - / -
K/runtime/api/chat/llmprovider/DeepseekProvider.kt  284 / - / - / -
K/runtime/api/chat/llmprovider/GeminiProvider.kt  758 / - / - / -
K/runtime/api/chat/llmprovider/KimiProvider.kt  218 / - / - / -
K/runtime/api/chat/llmprovider/RateLimiterRegistry.kt  17 / - / - / -
K/runtime/api/chat/llmprovider/RequestConcurrencyRegistry.kt  26 / - / - / -
K/runtime/api/speech/DeepgramSttProvider.kt  - / - / 372,444,451,455,462,466 / 372,444,451,455,462,466
K/runtime/api/speech/OnnxSileroVad.kt  - / - / 287 / 287
K/runtime/api/speech/OpenAISttProvider.kt  - / - / 388,460,467,471,478,482 / 388,460,467,471,478,482
K/runtime/api/speech/PersonalWakeEnrollment.kt  - / - / 92,96,100 / 92,96,100
K/runtime/api/speech/PersonalWakeListener.kt  - / - / 147,151,155 / 147,151,155
K/runtime/api/speech/SherpaMnnSpeechProvider.kt  540 / - / 236,362,376 / 236,362,376
K/runtime/api/voice/OpenAIRealtimeVoiceProvider.kt  - / - / 536,540 / 536,540
K/runtime/api/voice/VitsVoiceProvider.kt  - / - / 460,549,553,594 / 460,549,553,594
K/runtime/api/voice/relay/KiyoriTtsRelayEngine.kt  383,399 / - / - / -
K/runtime/application/ActivityLifecycleIntegration.kt  - / - / 150 / 150
K/runtime/avatar/impl/mp4/view/Mp4Renderer.kt  - / - / 70 / 70
K/runtime/avatar/impl/webp/view/WebPRenderer.kt  - / - / 146 / 146
K/runtime/browser/browser/BrowserAdBlockStore.kt  2491 / - / - / -
K/runtime/browser/browser/BrowserCookieReader.kt  - / - / 24 / -
K/runtime/browser/browser/WebSessionBrowserHost.kt  - / - / 2473 / 2473
K/runtime/browser/browser/WebSessionBrowserSettingsStore.kt  303 / - / - / -
K/runtime/chat/ConversationToolResultPruner.kt  90 / - / - / -
K/runtime/engines/acp/AcpEngineAdapter.kt  509 / - / - / -
K/runtime/engines/acp/AntigravityEngineAdapter.kt  - / 147 / - / -
K/runtime/engines/codex/CodexEngineAdapter.kt  - / 196,460 / - / -
K/runtime/engines/codex/ManagedCodexLogin.kt  - / 331 / - / -
K/runtime/engines/dsh/DeepSeekHarnessAdapter.kt  156 / 157,163,172,187,199,248,268 / - / -
K/runtime/extensions/plugins/planmode/NativePlanModePlugin.kt  1389 / - / - / -
K/runtime/extensions/plugins/subagent/SubagentToolPolicy.kt  671 / - / - / -
K/runtime/extensions/plugins/toolpkg/ToolPkgChatMessageMenuItemBridge.kt  - / 114 / - / -
K/runtime/extensions/toolpkg/PackageManagerToolPkgFacade.kt  - / 467 / - / -
K/runtime/performance/monitor/PerformanceMonitor.kt  213 / - / - / -
K/runtime/player/MusicSourceClient.kt  264 / - / - / -
K/runtime/player/MusicSourceIpc.kt  97 / - / - / -
K/runtime/player/MusicToolPolicy.kt  105,113 / - / - / -
K/runtime/player/MusicWorkspace.kt  817 / - / - / -
K/runtime/subpack/ExeEditor.kt  133,139 / - / - / -
K/runtime/tools/AIToolHandler.kt  243 / - / - / -
K/runtime/tools/ToolResponseBudget.kt  - / - / 42 / -
K/runtime/tools/agent/PhoneAgent.kt  1578,2298 / - / - / -
K/runtime/tools/agent/ScreenChoice.kt  75,83 / - / - / -
K/runtime/tools/agent/VirtualDisplayManager.kt  - / - / 97 / 97
K/runtime/tools/agent/session/VirtualDisplayAppCatalog.kt  58 / - / - / -
K/runtime/tools/builtin/debugger/DebuggerUITools.kt  1146 / - / - / -
K/runtime/tools/builtin/standard/SafFileSystemTools.kt  370 / - / - / -
K/runtime/tools/builtin/standard/SandboxFileSystemTools.kt  129,132,144,154,158,171,174,231,244,246,257,274,286,288,306,308,321,328,330,343,352,354,365,367,370,383,385,388,659 / 539,543,561,574,593,605,608,610,616,620 / - / -
K/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt  603,617,637 / - / 1242 / -
K/runtime/tools/builtin/standard/StandardCharacterCardSettingsTools.kt  - / 153,170 / - / -
K/runtime/tools/builtin/standard/StandardDeviceInfoToolExecutor.kt  - / - / 77,94 / -
K/runtime/tools/builtin/standard/StandardFileSystemTools.kt  3512,3726 / - / - / -
K/runtime/tools/builtin/standard/StandardMusicLibraryTools.kt  90,93,445,458,464,471 / - / - / -
K/runtime/tools/builtin/standard/StandardSystemOperationTools.kt  229 / - / - / -
K/runtime/tools/builtin/standard/StandardUITools.kt  886 / - / - / -
K/runtime/tools/builtin/standard/StandardWebPackagerTools.kt  - / 203 / - / -
K/runtime/tools/builtin/standard/StandardWorkflowTools.kt  175,308,355,419,430,490,829 / - / - / -
K/runtime/tools/calculator/ExpressionContext.kt  - / - / 294 / -
K/runtime/tools/javascript/JsEmbeddedLibraryLoader.kt  - / - / 14 / -
K/runtime/tools/javascript/JsJavaBridgeDelegates.kt  - / - / 1644 / 1644
K/runtime/tools/system/MediaProjectionCaptureManager.kt  - / - / 85 / 85
K/runtime/tools/system/MediaProjectionHolder.kt  - / - / 20 / -
K/runtime/tools/system/RootAuthorizer.kt  522 / - / - / -
K/runtime/tools/system/ShizukuInstaller.kt  136,200 / - / - / -
K/runtime/workflows/WorkflowScheduler.kt  - / - / 315 / -
K/ui/common/displays/UIAutomationProgressOverlay.kt  - / - / 1058 / 1058
K/ui/common/markdown/CanvasMonospaceCodeBlockBody.kt  114,137,143 / - / - / -
K/ui/common/markdown/MarkdownAudioRenderer.kt  - / - / 77 / 77
K/ui/common/markdown/MarkdownVideoRenderer.kt  - / - / 76 / 76
K/ui/common/markdown/StreamMarkdownRenderer.kt  909,922 / - / - / -
K/ui/common/markdown/XmlRenderPluginRegistry.kt  588 / - / 376 / -
K/ui/components/KiyoriDshLayoutKit.kt  676,694,704 / - / - / -
K/ui/components/ManagedDragonBonesView.kt  - / - / 104,110,115,120 / -
```

### 日志复核点

以下 52 行是 apps 主和兼容源码的单行关键词与变量特征共现，另对内嵌脚本及跨行回调人工复核。精确到行，不保存请求、响应、凭据和原始日志。

- 优先 LOG-01 的 WebViewConfig.kt:148–152、183、194、206，检查控制台、来源 URL、弹窗文本和默认值。AppLogger.kt:41 及 KiyoriLogger.kt:159–161 有统一脱敏，需用无效哨兵验证自由文本。
- LOG-02 的 JsScripts.kt:75–87、100、104、170、208 风险独立。工厂方法未发现明确调用，不能声称已从线上泄漏。历史脚本若保留，先移除固定凭据样式常量及输出，未经授权不得试用。
- MCPSharedSession.kt:48–49、67 和 MCPDeployer.kt:149、293 记录的是终端会话标识，复核生命周期关联风险。MCPStarter.kt:286 仅键名、配置状态和处理后的端点，ClaudeProvider.kt:1805、HttpVoiceProvider.kt:470 走 HttpLogSanitizer，计数、长度和密钥值分开判断。

```text
apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:3031
apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/ClaudeProvider.kt:1805
apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:513
apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/BrowserCredentialVault.kt:269
K/app/ai/shell/AntigravityAccountPage.kt:438
K/data/mcp/plugins/MCPDeployer.kt:149
K/data/mcp/plugins/MCPDeployer.kt:293
K/data/mcp/plugins/MCPSharedSession.kt:49
K/data/mcp/plugins/MCPSharedSession.kt:67
K/data/mcp/plugins/MCPStarter.kt:286
K/data/preferences/ExternalHttpApiPreferences.kt:273
K/data/repository/WorkflowRepository.kt:747
K/feature/settings/screens/ExternalHttpChatSettingsScreen.kt:902
K/feature/settings/screens/ModelConfigScreen.kt:170
K/feature/settings/sections/AdvancedSettingsSection.kt:168
K/feature/token/webview/JsScripts.kt:83
K/feature/token/webview/JsScripts.kt:87
K/feature/token/webview/JsScripts.kt:100
K/feature/token/webview/JsScripts.kt:121
K/feature/token/webview/JsScripts.kt:132
K/feature/token/webview/JsScripts.kt:147
K/feature/token/webview/JsScripts.kt:170
K/feature/token/webview/JsScripts.kt:227
K/feature/token/webview/JsScripts.kt:293
K/feature/token/webview/JsScripts.kt:298
K/feature/token/webview/JsScripts.kt:310
K/feature/toolbox/screens/questionbank/QuestionBankVectorKeyVault.kt:40
K/platform/engines/antigravity/AntigravityRuntimeConnector.kt:167
K/platform/services/core/MessageProcessingDelegate.kt:2742
K/platform/services/core/MessageProcessingDelegate.kt:3221
K/runtime/api/chat/enhance/ConversationService.kt:418
K/runtime/api/chat/enhance/ConversationService.kt:534
K/runtime/api/chat/llmprovider/AIServiceFactory.kt:232
K/runtime/api/chat/llmprovider/AIServiceFactory.kt:246
K/runtime/api/chat/llmprovider/AIServiceFactory.kt:256
K/runtime/api/chat/llmprovider/ApiKeyProvider.kt:56
K/runtime/api/chat/llmprovider/ApiKeyProvider.kt:84
K/runtime/api/chat/llmprovider/ModelListFetcher.kt:318
K/runtime/api/chat/llmprovider/ModelListFetcher.kt:356
K/runtime/api/chat/llmprovider/ModelListFetcher.kt:376
K/runtime/api/chat/llmprovider/ModelListFetcher.kt:423
K/runtime/api/speech/DeepgramSttProvider.kt:542
K/runtime/api/speech/OpenAISttProvider.kt:558
K/runtime/api/voice/HttpVoiceProvider.kt:470
K/runtime/browser/browser/BrowserPageExecutionSupport.kt:4606
K/runtime/browser/browser/BrowserWebViewSupport.kt:1626
K/runtime/browser/browser/WebSessionProfile.kt:254
K/runtime/browser/browser/WebSessionProfile.kt:258
K/runtime/chat/AIMessageManager.kt:1223
K/runtime/tools/builtin/standard/StandardHttpTools.kt:512
K/runtime/tools/builtin/standard/StandardHttpTools.kt:616
K/runtime/tools/system/RootAuthorizer.kt:164
```
