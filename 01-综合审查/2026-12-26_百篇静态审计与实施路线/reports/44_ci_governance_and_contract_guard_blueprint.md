---
id: "44"
wave: 9
title: "CI/脚本制度、质量门禁完整性与防退化契约测试蓝图"
category: "工程治理与质量保障"
scope: [".github/workflows", "ci/script", "ci/test", "tools", "config/architecture", "apps/android", "libraries", "buildSrc", "settings.gradle.kts", "toolchains.json"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-b-arch-deadcode-log", "20261226-blueprint-c-docs-standard", "20261226-blueprint-d-dsh-ui-gaps", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 1
  p1: 5
  p2: 4
verification_pending_items: 10
---

# 44 CI/脚本制度、质量门禁完整性与防退化契约测试蓝图

## 1. 审计目标、范围、前置基线与扫描方法

**首先纠正冷检出的顺序。** 两份技术流水线都在准备终端子模块之前运行强制读取其源码的 readiness。即使只改文档，标准全新 runner 也会走到这个矛盾。优先恢复既有检查的可执行性，再增加质量断言。这里评估工作流定义，远端是否启用、是否受分支保护、实际运行结果均未确认。

按总索引提供的两库 main 快照，读取双方 `AGENTS.md`、产品 `CONTEXT.md`、`ci/README.md:9–20,90–135`、`docs/doc-src/dev-core/QUALITY_VALIDATION.md:3–13,79–121`、`docs/TODO/formal_development_readiness/03_ci_and_security_gates.md:3–17,29–40`、`docs/doc-src/dev-core/REPOSITORY_LAYOUT.md:122–131,184–188` 及相关运行时契约。只用 PowerShell 文本读取、rg 枚举检索。逐行还原三份 YAML，沿事件、输入、路径分类、步骤条件、脚本返回、归并及上传追踪。脚本按入口、导入与消费者交叉查，工具全量盘点路径并深读关键调用点。未逐行审查所有实验工具、外部依赖或终端实现，未执行仓内命令、访问网络或改代码。绝不把新机上未物化的构建输入列为产品缺陷。

| 前置材料，路径相对报告库 | 已有范围 | 本篇增量 |
| --- | --- | --- |
| `work/20261226-blueprint-a-subprocesses/blueprint.md:726–730`、`work/20261226-blueprint-d-ui-gaps/blueprint.md:105–110` | 子进程阶段验收、控件、语言、焦点 | 让进程表、主题样本与失败用例在候选树上有确定的执行者 |
| `work/20261226-blueprint-b-arch-deadcode/blueprint.md:243,278–286`、`work/20261226-blueprint-c-docs/blueprint.md:46–52` | 逐边清债、日志、文档四类规则 | 审查规则上游与结果消费，保留旧检查，规则本身仍归原单 |
| `work/20261226-blueprint-e-perf-apk/blueprint.md:54–57` | 定向测试、包体与实包核验 | 比较手动和推送的实际步骤，区分上传、签名核对、导出和设备验收 |
| 本轮 02、03、07、11、21 及 36–40 各第 7 章，41–43 第 5 章 | 选测映射、进程、对比度、语义、迁移、资源、Lint、保留理由、架构、Rust/JNI、扩展、配套组件 | 不重算领域债务，不改领域实现。只统一选路、输入就绪、必跑证据及单一写入方。45 负责文档事实，49 合成全仓命令矩阵 |

## 2. 现状量化画像与热点分布

### 2.1 事件和执行边界

`rg --files --hidden` 在三处目标根下枚举到 3 个工作流、25 个脚本和 648 个工具文件。行数按文本行计。步骤以 YAML 六空格的 `- name:` 为准，非命令条数。三份各一个 job，无跨 job 的 `needs`。下表的必跑指事件已命中且前置成功时流程要求，不能推断 GitHub 强制合并策略。

| 工作流 | 行数 / 步骤 | 触发与权限 | 按定义承担的检查 |
| --- | ---: | --- | --- |
| `.github/workflows/pr-check.yml:3–36,46–58` | 580 / 40 | 对 main 的 opened、synchronize、reopened、edited、ready_for_review，无 paths 过滤。按 PR 取消旧运行，contents 只读 | 同一合并候选，完整历史。单状态 Candidate checks，240 分钟上限，不上传包 |
| `.github/workflows/android-build.yml:3–112` | 385 / 31 | main push 按第 30–84 行 55 条路径筛选，或手工五个任务选项。按事件、ref、任务取消旧运行，contents 只读 | 单提交浅检出，构建与审计，240 分钟。push 固定 app Debug，手工 JVM 和 Lint 均默认关 |
| `.github/workflows/close-title-only-issues.yml:3–32,36–56` | 57 / 1 | issues.opened 或手工，唯一 issues 写权限 | 选择单 issue 或分页取所有打开项，排除 PR、非空正文和已有评论，依次标记、评论、关闭。没有技术门禁职责 |

**PR 快检。** `ci/script/pr_check.py:219–249` 核对合并提交恰有两个有序父提交，比较 base 到 candidate，禁重命名折叠且包含删除。第 108–134 行输出十个布尔域，docs、ci 两个仅作摘要，八个进入工作流条件。第 264–291 行只展示前 100 个路径，分类用全量。`.github/workflows/pr-check.yml:60–149,195–247` 九个步骤允许收集失败后继续，最终 `always()` 读原始 outcome。八个固定项含 plan、readiness、architecture、fresh-clone、gate-tests、hygiene、lint-baseline、markdown，另有 localization 和 yaml 两个条件项。任一应跑项非 success 即失败，不能把九个 continue-on-error 计成软门禁。plan 自身失败会导致后续默认步骤跳过。

**PR 慢检。** `ci/script/pr_check.py:159–202` 使 full 优先于 JVM，JVM 优先于资源，web、toolpkg 独立叠加。`.github/workflows/pr-check.yml:249–345,347–402,423–462,483–580` 中 full 会带入 Web、MCP 和扩展示例检查，测试包同步另受 toolpkg 控制。纯翻译只要命中资源分支就用 AAPT2 编译整个宿主 res，无 link。默认 strings 走 JVM。JVM 明列 nightmare、app 两项单测和 app Lint，full 固定三项模块单测、app Debug、app Lint、buildSrc 测试，再按三段 diff 增选 reader、Codex、Antigravity。仅宿主 androidTest 路径使两项测试编译任务加入，无设备执行。Gradle 入口与 `settings.gradle.kts:26–60` 的 18 个项目映射口径不同，不能对每个项目假定存在相同测试任务。

**Android Build。** `.github/workflows/android-build.yml:204–281,293–385` 重建 Rust/JNI、桥、Web 和部分示例，Gradle 前准备集成输入，push 或手动勾选才在构建成功且未取消时跑四模块 JVM、单模块 Lint。报告上传用 always，缺文件仅 warn。产物上传用 success，空集 error，保留 14 天。两条工作流的 Gradle 或准备步骤均引用平台提供的 github.token，见 PR 第 507、525 行与 Build 第 298 行。仅保留只读、最小步骤范围，不把“无需私有签名”误写为“没有运行凭证”。

### 2.2 脚本与工具全量边界

25 份脚本共 19,982 行。按到达方式互斥分组，省略表中共同路径 `ci/script/`，每组列全文件名。拟定责任角色用于划分变更，未推断实际账号或远端审批配置。

| 数量 | 入口或依赖 | 调用与责任 |
| ---: | --- | --- |
| 6 | `pr_check.py`、`check_repo_hygiene.py`、`normalize_lint_baseline.py`、`check_markdown_links.py`、`check_documentation.py`、`check_localizations.py` | 仅 PR 直接执行。CI 编排、仓库卫生、37、C/45、36 分别持有 |
| 5 | `check_formal_readiness.py`、`check_architecture_boundaries.py`、`check_fresh_clone.py`、`download_android_dependencies.sh`、`prepare_android_dependencies.py` | 两条技术流程直接执行，前三个强制，后两个按档位和缓存。工程准备、39、构建输入维护者负责 |
| 4 | `check_builtin_accessibility.py`、`check_output.py`、`markdown_structure.py`、`prepare_mpv_player_dependency.py` | 依次经架构、诊断、文档、Android 依赖导入。最后一个也出现在 push.paths，不能据此算直接执行 |
| 5 | `check_android_r8.py`、`check_message_processing_dex.py`、`check_ubuntu_apk_packaging.py`、`check_ubuntu_install_contract.py`、`check_ubuntu_rootfs_asset.py` | 两 YAML 未直调这些专项 CLI。收缩、终端交付维护者分别保留，测试脚本实现不证明目标 APK、安装或映射已验 |
| 5 | `build_player_native_closure.py`、`audit_player_native_closure.py`、`build_ffmpegkit_native_closure.py`、`audit_ffmpegkit_native_closure.py`、`fetch_player_native_source.py` | 播放器原生维护者负责独立构建、取源和审计。`ci/script/prepare_mpv_player_dependency.py:391–425,868–903` 区分候选审计与普通物化所需的已审 AAR |

热点为 `ci/script/check_architecture_boundaries.py:11290–11361` 所在文件 11,425 行，40 个注册检查，另有条件 M-01。`ci/script/check_formal_readiness.py:403–413` 11 项直接调用。`ci/test/test_pr_check.py:28–235` 计 23 个 test_ 方法，其中 21 个分类、2 个候选。`ci/test` 共 58 文件，57 个 `test_*.py`，另一个 `ci/test/music_source_bridge.test.cjs` 不会被 Python discover 收录。PR 第 82–102 行同一步还有 12 条针对 tools 的 Python discover 和两组 C++ 宿主编译执行。前一命令失败可能使该步骤后半未运行。

工具量化按 `tools/` 下 27 个一级目录与两个根文件分组。两列命中是把每个实际路径转正斜杠后在整份 YAML 中查完整路径子串，每个文件每份 YAML 最多一次。包括路径条件，排除目录通配、脚本间接调用和命令里的分拆路径，**不可换算成测试覆盖率**。

| 工具目录或根文件 | 文件 | PR 命中 | Build 命中 | 边界 |
| --- | ---: | ---: | ---: | --- |
| anima、local_image_generation | 225 + 108 | 5 | 1 | 含数值宿主探针与按文件名发现的测试，非整目录执行 |
| android | 23 | 8 | 7 | 包括四个宿主 Java 入口，选择器自身只生成命令 |
| example_packages、compose_dsl、mcp_bridge | 41 + 13 + 9 | 17 | 12 | MCP 由 npm 间接选中 |
| nightmare_mobile、webtoapp、realsr_runtime、mihomo_runtime | 12 + 4 + 11 + 12 | 6 | 6 | 准备、成品和链路回归用途不同 |
| shower、ffmpegkit_native_build、office_native_build、player_native_build | 69 + 43 + 18 + 3 | 0 | 0 | 独立工程、构建锁与打包依赖沿消费者查 |
| adb、browser、cmake、design、environment、github、legado_md3、localization | 8 + 4 + 1 + 3 + 2 + 3 + 16 + 5 | 0 | 0 | 清单、夹具、环境或人工入口 |
| mihomo_parent_launcher、scene、search_packages、shell_identity_launcher、toolpkg、README.md、sandboxpackage_dev_install_or_update.js | 2 + 1 + 1 + 5 + 4 + 1 + 1 | 0 | 0 | 含两个 Gradle 原生输入、开发安装稳定入口与实网工具 |
| 合计 | 648 | 36 | 26 | `tools/README.md:11–34` 标注副作用，未被直接点名不构成删除依据 |

## 3. 制度性与根因诊断

1. **输入没有在消费者之前声明就绪条件。** `.gitmodules:1–3` 只给地址和路径，索引模式只能证明 gitlink 存在。主工作树、临时克隆和 Markdown 所需的两棵树是三个不同的输入。类似地，下载、归档检验、物化和依赖消费者之间缺少统一的作用域边界。
2. **构建图与路径表分别维护。** `ci/script/pr_check.py:15–104`、`.github/workflows/android-build.yml:29–84` 和 `.github/workflows/pr-check.yml:535–549` 三次选择。`tools/android/select_targeted_tests.py:13–23,91–145` 又有独立的本地建议映射，它没有负责 CI。现有分类单测只断言布尔值时，无法发现下游没任务、未选择测试文件或没有新报告。
3. **缺少从可信规则到最终证据的独立比对。** 当前候选内的脚本、锁和测试往往一起变化。`ci/script/check_output.py:72–102` 只把 errors 折成失败，notes 和 warnings 服务诊断。`ci/script/check_architecture_boundaries.py:11233–11246,11405–11421` 则按阶段输出完整错误并非零退出。必须保留这类强合同，同时把领域治理目标单独转成可核对的增量限制。上传成功、文件存在、脚本零退出分别不足以证明这些限制成立。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F44-01 | P0 | `.github/workflows/pr-check.yml:36,63,127,235`、`.github/workflows/android-build.yml:112,123,136` | 标准全新 runner 上两条技术流程的强制检查都先消费尚未检出的终端源码，正常候选被拦 | 前置条件倒置 | 低 | 需兼容设计 |
| F44-02 | P1 | `ci/script/prepare_android_dependencies.py:19–28,102–110,141–159`、`ci/script/download_android_dependencies.sh:19,32–40` | 归档摘要未锁，按根重建会覆盖同根预置输入。后续失败时原输入可能已丢失 | 制品身份与写入范围 | 高 | 需兼容设计 |
| F44-03 | P1 | `ci/script/pr_check.py:42–98`、`apps/android/build.gradle.kts:1313–1325,1340–1349` | 两个实际参与 APK 的 launcher 源码未触发 PR full，主分支路径也不对称 | 生产者与触发脱节 | 中 | 需兼容设计 |
| F44-04 | P1 | `.github/workflows/android-build.yml:9–16,318–341,374–384` | 默认手动 app Debug 不进审计和导出步骤，但成功后可进入上传步骤 | 任务别名未归并 | 低 | 否 |
| F44-05 | P1 | `.github/workflows/pr-check.yml:69–71,112–115,137–144`、`ci/script/check_localizations.py:393–431` | 当前摘要、锁、资源报告并未构成可信的新增违例与语义回归统一守卫 | 规则与基准耦合 | 高 | 需兼容设计 |
| F44-06 | P1 | `.github/workflows/pr-check.yml:298–342`、`.github/workflows/android-build.yml:251–281`、`package.json:17–19` | 两套手列 Node 清单不同，修改测试文件本身不一定选中对应测试 | 发现与触发脱节 | 中 | 否 |
| F44-07 | P2 | `tools/android/audit_android.py:296–305,427,462`、`.github/workflows/pr-check.yml:566–569` | 同包图像运行时重复核验，另有已被通用发现覆盖的 Python 模块重复调用 | 证据生产与复用 | 低 | 否 |
| F44-08 | P2 | `ci/script/check_repo_hygiene.py:37–64,175–205` | 空白检查的非零状态依赖诊断行解析。未解析到时有漏报可能，文件计数混合跳过项 | 退出状态与计量 | 低 | 否 |
| F44-09 | P2 | `ci/script/check_ubuntu_install_contract.py:200,247–265` | 仅做语法检查时仍输出迁移、恢复等行为通过 | 手动证据不分级 | 低 | 需兼容设计 |
| F44-10 | P2 | `.github/workflows/close-title-only-issues.yml:19–56` | 列表快照到关闭之间未重读，刚补充的信息可能未被计入，部分写入后也难重试 | 工单状态并发 | 中 | 否 |

### 4.1 阻断链和上游依赖

**F44-01。** 两次 checkout 均显式 `submodules: false`，此后只有 Python 环境以及 PR 计划步骤。`ci/script/check_formal_readiness.py:96–106` 的 `check_submodule` 只读 URL 和暂存项，未初始化。第 266–275 行 `check_generated_native_inputs` 对 TerminalManager.kt 缺失记错，第 302–319 行 `check_ssh_secret_transport` 对 SSHFileConnectionManager.kt 缺失也记错，第 409–419 行汇总返回 1。对照第 171 行，OutputProcessor 采用可选存在检查，不能据此把前两项也视为可选。`ci/test/test_formal_readiness.py:179,355` 的临时夹具已准备源码，不能发现 runner 顺序错误。

PR 即使继续执行，`ci/script/check_fresh_clone.py:29–41` 只在临时 clone 初始化，`.github/workflows/pr-check.yml:126–130,409–411` 才准备原工作区，均不会重算 readiness。第 199、221、235、245–246 行按原失败结果拒绝。Android Build 没有该步骤的继续开关，正常顺序下到不了后续初始化。这是对工作流和父仓脚本的确定性推演，与当前机器缺文件无关。若未来改成预置工作区或检查已拆层，需按新输入重评。`ci/script/check_architecture_boundaries.py:2448–2457` 的 ARCH014 在提供 base 时还会独立拒绝 terminal 差异，路径能选 full 不代表允许更新 gitlink。

**F44-02。** `.github/workflows/pr-check.yml:423–462` 和 `.github/workflows/android-build.yml:175–192` 用 OS 与下载、准备脚本摘要构成缓存键，命中跳过下载，仍执行准备。下载只检查非空。JVM 一包、full 四包，`ci/README.md:135–137` 也明确未锁这些归档的内容。反证是 `ci/script/prepare_android_dependencies.py:29–80,93–100` 有大小、路径、成员与链接检查，`ci/script/prepare_mpv_player_dependency.py:868–903` 对两份已存在 AAR 核验结构、摘要及相应尺寸。这些保护没有给四个外层归档建立身份。

`extract_archive` 在各包校验后逐一调用 `reset_output_root`。libs 的根正是 `apps/android/libs`，包含 `apps/android/build.gradle.kts:451–453,1228–1235` 默认办公输入。若有人先供给该目录再运行准备，根重建会一并移除，归档未必补回。后两个 materialize 实际要求文件已经存在。第 225–235 行甚至在解包后才检查 full 的 NDK 参数。风险限定于已有输入复用或中途失败，未断言现有归档缺件或真实发生损失。`docs/TODO/refactor_building_sys/03_external_artifact_manifest.md:53–64` 已有取证计划，只补缓存与事务边界，不另造未知摘要。

### 4.2 从路径到最终任务的反例

**F44-03。** 下表是假定单路径变动、两技术流程已启用且 F44-01 已修的静态预期。快检均保留。“无”指没有对应 Android 慢检或未命中 push 路径。人工抽查 10 个真实输入断点，其中 8 个 PR 与 push 选择不同或共同漏掉，另两行为对照。不是随机抽样或全库漏检率。

| 路径 | PR 分类 | main push | 实际消费方或反证 |
| --- | --- | --- | --- |
| `tools/shell_identity_launcher/native-lib.cpp` | 无 | 无 | `apps/android/build.gradle.kts:1319,1387` 生成 asset。readiness 第 249–255 行有标记检查 |
| `tools/mihomo_parent_launcher/native-lib.cpp` | 无 | 有 | `apps/android/build.gradle.kts:1344,1405` 进入 jniLibs |
| `tools/ffmpegkit_native_build/closure_manifest.json` | 无 | 无 | `ci/script/prepare_mpv_player_dependency.py:47–48,885–898` 的 FFmpeg 输出合同 |
| `tools/office_native_build/source_lock.json` | full | 无 | `apps/android/src/main/cpp/office/CMakeLists.txt:2–5` 与 Gradle 共用 |
| `tools/realsr_runtime/source.properties` | full | 无 | `apps/android/build.gradle.kts:1355–1356` 读取运行时锁 |
| `apps/codex-runtime/build.gradle.kts` | full | 无 | `.github/workflows/pr-check.yml:539–543` 追加独立测试和构建 |
| `apps/antigravity-runtime/build.gradle.kts` | full | 无 | `.github/workflows/pr-check.yml:544–549` 限制为宿主协议测试 |
| `libraries/agent-runtime-contract/src/main/aidl/com/kiyori/engine/ipc/RuntimeHello.aidl` | full | 无 | PR 两组配套任务共享的协议依赖 |
| `tools/mcp_bridge/package-lock.json` | full | 有 | `.github/workflows/pr-check.yml:275–288` 核已提交 bridge 资产 |
| `libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt` | full | 有 | PR 第 535–538 行追加阅读任务 |

`ci/test/test_pr_check.py:73` 用协议库下的 `src/main/AndroidManifest.xml` 做分类样本。本次该文件不在枚举中。它作为合成前缀用例成立，却不能证明实际输入存在，故上表选现存 AIDL。另有两个边界。其一，`ci/test/test_pr_check.py:69–76` 断言 AcpConnection.kt 命中 full，但 `.github/workflows/pr-check.yml:539–549` 的 ACP 目录只进 Antigravity 那段条件，不能把 full 视作两组件都测了。其二，`tools/shower/app/build.gradle.kts:12–17` 有独立身份，readiness 第 91–93 行检查版本，既不是 `libraries/shower` 也不在根聚合内，独立 JAR 验证另见 `docs/doc-src/dev-core/QUALITY_VALIDATION.md:91–100`。两者应明确登记所需行为，不主张每个工具变动都构建宿主。

**F44-04。** `.github/workflows/android-build.yml:302–316` 手工原样传入任务。第 321 行匹配 push 或无前缀的 `assembleDebug`，两个 Debug 选择只有一个能走审计；默认带前缀的那个会漏掉四个审计调用及导出。上传匹配 APK、旁车、AAB 的并集，APK 单独存在也可满足非空要求。第 325–329 行的定向工具测试也受同一条件限制。反证是 push 明确命中，PR full 第 558–573 行独立核包。`tools/android/export_android.py:155–179` 书面区分 signature 未验与元数据通过，导出不能代替 `tools/android/audit_android.py:482–485` 的签名与对齐验证。其他三个变体不能借用 Debug 结论。

### 4.3 规则效果与诊断可信度

**F44-05。** 现有保护并不薄弱。`ci/script/check_architecture_boundaries.py:2416–2428,11290–11319` 验证兼容关键文件摘要、归属、Manifest 和持久化调用；`ci/test/test_architecture_layout.py:74–99` 已有重复次数和兼容源集反例。`ci/script/normalize_lint_baseline.py:23,152–154` 校验审阅摘要。缺口在于 PR 调用的是候选脚本和候选锁，未见来自受信基准的独立校验去区分“正常修订”与“规则及期望同时放宽”。平台外部是否已有此控制待核。不能据此推断已出现违规。

`ci/script/check_localizations.py:17–26,244–327,364–431` 按宿主资源快照拒绝重复、额外键、类型、占位符、登记等新增或触碰错误；缺译数、与中文相同数、非中文值中汉字数只是 notes。单独改 Kotlin 界面文本不触发该域。`ci/script/check_builtin_accessibility.py:21–48` 的 ARCH045 核服务身份与能力声明，不证明可操作节点有标签。`ci/script/check_formal_readiness.py:68–93,348–375` 核主应用、桌面标记、Shower 及工作流平台字符串。`apps/codex-runtime/build.gradle.kts:44–48` 与 `apps/antigravity-runtime/build.gradle.kts:64–68` 已符合冻结版本，但这两份不在该函数的读取清单。第 7 章补的重点是端到端有证据的零新增规则，不重设历史计数。

**F44-06。** `tools` 以 `test_*.py`、`*.test.mjs`、`*.test.cjs` 列出 53、29、1 个文件。对 30 个 Node 文件，只统计命令显式路径及 `package.json:17` 和 `tools/mcp_bridge/package.json:13–14` 两条确定的间接调用，不把测试内 import 计成单独执行。PR 最大路径可见 18 个入口（示例 14、DSL 3、MCP 1），Build 12 个（8、3、1）。与 `docs/doc-src/dev-core/QUALITY_VALIDATION.md:35–45` 的维护矩阵对比，未显式选中的分别有 12、18 个；该矩阵只在全面维护时适用，差异本身不等于失败。实质例子是 `tools/compose_dsl/toolpkg_api_runtime.test.mjs:8,26–58` 检查生产 Kotlin 投影。改此文件会触发 toolpkg，却不在 PR 第 321 行的三项列表。改 `tools/example_packages/qweather.test.mjs` 则连 toolpkg 都不触发。根 `test:toolpkg:types` 与 `ci/test/music_source_bridge.test.cjs` 亦未在两 YAML 显式出现。此前 42 的分发内容与缓存问题仍由原工单处理。

**F44-07。** `tools/android/audit_android.py:427,462,486–490` 已调用并保留 imageProcessingRuntime，子进程入口是 `tools/realsr_runtime/audit_apk.py:20–26,68–75`。两流程又分别在 `.github/workflows/pr-check.yml:568–569`、`.github/workflows/android-build.yml:335–336` 传相同 APK 生成独立报告。第二次有单独证据价值，可校验摘要后从第一次结果导出。PR 第 82 行的发现模式也已包含 `ci/test/test_anima_native_build.py`，第 530 行再点名；两次环境和阶段不同，先核结果等价再合并，不能直接删断言或预估节省秒数。

**F44-08。** `whitespace_errors` 容许 Git 返回 2 以便解析 `路径:行: 消息`。若输出格式或位置不同且无行匹配，空列表继续交给 report。正常 Git 格式能处理，未观测到真实漏报。第 67–108 行另有 HEAD 与脏树拒绝，不能以此代替失败状态。第 111–115 行非 UTF-8 跳过文本扫描，第 183–205 行链接拒绝、非文件跳过，末尾却按候选路径总量写 Checked。`ci/test/test_repo_hygiene.py:28–59` 已覆盖脏工作区，应补解析和分母反例。删除由路由和 `ci/script/check_markdown_links.py:329–357` 的双树差分负责，卫生脚本刻意剔除删除不算遗漏。

**F44-09。** `ci/script/check_ubuntu_install_contract.py:247–265` 的 shell 语法检查必跑，行为 harness 仅在未跳过时执行，最后两条 passed 描述没有条件。这里只确认独立 CLI 的输出错误，两份 YAML 未直调该命令，不外推为实际 CI 绿灯。

**F44-10。** `.github/workflows/close-title-only-issues.yml:19–32` 正确排除 PR 和已有内容，后续三次写入没有新的资格核对。倘若列表过期或用户在途中补充信息，关闭决定仍基于原快照。若评论成功而关闭失败，手动再跑可能因已评论而跳过。仅为条件性竞争，未操作真实工单。

## 5. 分阶段打磨与重构方案

下列均为后续建议。每个文件只有一个写入方，新增路径均为提案。CI 维护者先合最小冷启动修正，再在同一文件责任下串行接线。各校验器可以独立开发，未实现的入口不得提前注册成已通过。

### Phase 1　先恢复执行并校准证据

| 后续工单与责任 | 独占文件 | 接口、顺序及收益 |
| --- | --- | --- |
| 44-A，CI 集成人员，01、03–07 | `.github/workflows/pr-check.yml`、`.github/workflows/android-build.yml`，新增 `ci/test/test_workflow_execution.py` | 首个补丁仅纠正两条链的输入顺序。随后由同一人归并 Debug 任务、使用路由输出、收慢检结果。用事件夹具证明“就绪先于消费、审计先于交付” |
| 44-B，工程准备，01、05 | `ci/script/check_formal_readiness.py`、`ci/test/test_formal_readiness.py` | 抽出 `verify_terminal_ref(root, expected_url, expected_path) -> PinnedRef`，限定路径、URL、160000 模式及候选对象。完整 main 默认仍强制两份文件。补辅助 APK 版本、SDK 安装有效命令与工具链身份差异测试 |
| 44-C，仓库卫生，08 | `ci/script/check_repo_hygiene.py`、`ci/test/test_repo_hygiene.py` | `parse_diff_check(status, stdout, stderr) -> list[Diagnostic]` 对非零无诊断仍给阻断错误。分列枚举、文本、结构化、跳过与错误数量，未知编码按受管文本类型拒绝或二进制显式分类 |
| 44-D，终端边界维护者，09 | `ci/script/check_ubuntu_install_contract.py`，新增 `ci/test/test_ubuntu_install_evidence.py` | `summarize(syntax, harness)` 区分通过、失败、未执行。仅语法模式允许本地单独使用，要求行为证据的消费者拒绝 skipped |

**01 最小修正。** 先在受信准备步骤校验固定路径、URL、候选 gitlink 和策略，再在原工作树只读准备该精确引用，验证到位后运行完整 readiness。没有可信输入时明确失败，禁止跳过文件断言。受信校验不得只靠 PR 自己修改的 URL 常量。PR 继续核两父与 ARCH014；Markdown 只补 base/candidate 对应对象，Gradle 确实需要的递归内容按原受信策略准备。fresh-clone 保持独立空目录。不要直接对任意候选递归检出或增加写权限。44-B 未落地前，44-A 可先按基准仓既有固定引用做等价前检，正式切换后只保留一个校验实现。

### Phase 2　让任务随真实输入变化

| 后续工单与责任 | 独占文件 | 接口、顺序及收益 |
| --- | --- | --- |
| 44-E，构建输入，02 | `ci/script/prepare_android_dependencies.py`、`ci/script/download_android_dependencies.sh`、`ci/test/test_android_dependencies.py`，按既有制品计划登记唯一清单位置 | `preflight(profile, archives, reviewed_manifest, ndk) -> VerifiedInputs` 先验参数、全部锁与归档，缓存键纳入清单摘要，命中也验。`stage(inputs, fresh_root)` 只写全新受控暂存，所有输出及 AAR 验完才向隔离构建工作区发布。已有根、链接、非所属目录拒绝替换。办公使用受保护独立输入或既有属性显式指定，保留默认路径 |
| 44-F，路由维护者，03、06 | `ci/script/pr_check.py`，新增 `ci/test/test_route_coverage.py`、`config/ci/routes.toml` | `plan(events, old_paths, new_paths) -> ScopePlan` 保留旧输出，增加 reader、codex、antigravity、shower、offline_node 和必验 ID。统一记录输入、消费者、PR/push 差异理由、构建层与单测 ID。推送过滤由该表投影，44-A 负责提交 YAML，测试对比投影。未映射的新生产输入拒绝并交 owner 认领 |
| 44-G，证据维护者，04–07 | 新增 `ci/script/check_gate_results.py`、`ci/test/test_gate_results.py`、`config/ci/required-evidence.toml` | `verify(plan, observations, base_policy) -> Verdict` 核验 SHA、任务、报告新鲜度、总数和跳过项。`emit_image_report(audit, apk_digest, fresh_path)` 限定新文件。两种 Debug 路径都先验签、模式、审计、旁车，再上传 |
| 44-H，契约测试维护者，05 | 新增 `ci/contract/GuardSuite.java`、`ci/contract/GuardCases.java`、`ci/script/collect_contract_facts.py`、`ci/test/test_contract_facts.py` | 只做领域事实的适配和纯 JVM 判定。用同一组基准和候选事实启动，约束见第 7 章。无新 Gradle 插件，无宿主依赖 |

### Phase 3　收敛重复调用与边缘命令

**44-I，自动化维护者，10。** 独占 `.github/workflows/close-title-only-issues.yml` 与拟增 `ci/test/test_issue_workflow.py`。在内存夹具中测试同一 issue 串行、写前重读、写后重新确认仍只有本次机器人说明、部分完成时人工复核。任一人工评论、正文、关闭状态或身份不明时停止后续写入。保留平台可能发生最后一刻变化的剩余风险，不申请额外权限。

**共享文件冲突表。** 37-G、40-A、42-乙对技术 YAML 的占用合并进 44-A 唯一串行队列，顺序为冷检出修复、Debug 条件、37 的 Lint 差分、40 的 JNI/Clippy、42 的示例验收、44-F/G/H 输出接线。各领域只交步骤合同和验收样本，若已有文件锁先交还再排队，不并行改。同理，`ci/test/test_pr_check.py` 归 40-A，`ci/README.md` 归 37-G 整合，`tools/android/audit_android.py` 归 41-B，`tools/android/select_targeted_tests.py` 归 02，未在 44 重开。平台组将阶段证据与执行说明交 45 的文档单。仅结果等价的探针才合并，验收前保留原调用。

## 6. 兼容性、风险与红线核对表

| 范围 | 只读白名单与强制约束 | 回滚和拒绝条件 |
| --- | --- | --- |
| 平台与身份 | 原生 Kotlin/Compose + 既有 Android Rust/JNI。自有应用与辅助 APK 冻结 0.1.0/1，`apps/android/build.gradle.kts:503–504`。库版本保持 0.1.0。`com.kiyori`、`com.ai.assistance.operit`、`com.ai.assistance.operit.terminal` 与已有变体身份分开核 | 拒绝通过改版本、自动降级工具链或恢复退役产品规避失败。撤回新增解析器，旧冻结断言保留 |
| 状态与进程 | `KiyoriShellState`、`PlayerSession`、网络、数据库、偏好仅由原 owner 持有。`:reader` 禁反向依赖 app，`:nightmare` 原 MainActivity、HarnessViewModel、执行器及命名空间不动，`:webtoapp:shell` 不混宿主。`docs/doc-src/contracts/webtoapp_packaging.md:15–21` 明确同 UID 边界 | 未知进程不得套主进程权限。规则不一致时保留旧强门禁，撤新适配，不能改产品初始化迎合测试 |
| 互操作与存储 | `apps/android/src/compatibility/java`、`apps/android/src/compatibility/aidl`、JNI 签名、native 协议、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`、Room 持久格式、ObjectBox 版本和 UID 备份全部保留 | 拒绝自动重录锁、以清库修测试、引入静默回退。仅回退检查及经审差量，不碰用户数据 |
| 子模块与离线输入 | `libraries/terminal` 仅父仓固定引用，维护独立。Office、Ubuntu、FFmpeg、ONNX、Mihomo、本地 `apps/android/libs/office-runtime-arm64`、`local.properties`、`work/` 恢复证据受保护。外部组件许可和配套账号边界不动 | 不启用强制联网，不将私有程序、日志或凭据放进 CI。暂存失败停止发布，保留上次有效输入，不能静默复用当次旧结果 |
| 文档、平台设置与交付 | 根 README 两语默认不改。若另有依据，须按目标读者、变更理由、权威来源、排版验证、双语核对五项办理。不改历史 TODO 与许可证原义 | 不修改 Actions 开关、合并规则、权限、真实 issue、签名或发布。撤装新规则仍须显式列出缺验项，已证实的冷启动阻断不得以放宽断言处理 |

## 7. 防退化制度与自动化守卫设计

### 7.1 统一候选证据

- **受信基准。** 固定 `base_sha/head_sha/candidate_sha` 与事件。PR 从已验证第一父的策略取得最小必验集，在独立受信上下文校核配置差分。候选只在无写权限、无私有凭据的工作区运行。候选改动工作流、规则、测试、例外或基准时，受信侧另核路径、删除、启用范围、预期用例与授权评审。平台必须能提供独立校核与必需状态才可宣称强制合并；未配置时明确标记需要独立复核，不以同一份可编辑 YAML 自证。
- **事实与结果。** `Plan(ruleId, owner, reason, inputs, commands, required, expectedSuites)` 只由路由产生。`Observation(ruleId, candidate, runId, inputDigest, toolchain, status, examined, skipped, violations, reportDigest)` 由实际步骤提供。把准备、执行、报告解析分开。required 项缺失、重复、取消、过期、范围缩小、应有测试全跳过、预期用例未发现、SHA 不符或结果不可读均拒绝。零命中必须能证明分母非空或有合法无关路径判定。无设备授权时独立标待验，绝不伪造通过。
- **失败传播。** 保留 PR 现行八固定两条件汇总。新增一次慢检结果汇总，按 plan 逐项消费单测 XML、Lint 及审计 JSON。PR 只给脱敏摘要，不上传 APK。Build 将 Debug 的审计、同一 SHA-256 的 APK、旁车完整性与成功结果放在上传之前。失败不得通过报告上传或 `continue-on-error` 冲抵。`ci/README.md:106` 要求阅读全量合并两个 XML 目录，定向只取普通任务目录。与 02 的类名、方法、分池去重规则共用。
- **白名单。** 每条以规则、模块、相对路径、符号、输入指纹和允许次数为键，带理由、状态 owner、审阅人、来源提交、失效日期。基准与候选作多重集差，新增一条同时消掉一条也须拒绝新增。逾期、空泛目录、星号、无消费者、扩大次数和同轮自批一律不通过。原生稳定身份和法定归属另作永久精确保护，不随临时豁免到期删除。新启发式先对既有对照样本只报告，确定性正反样本通过再转必验，既有硬检查全程保留。

### 7.2 快速纯 JVM 与领域守卫

44-H 拟在 `ci/contract` 放无 Android、Gradle、Robolectric 和外部依赖的 Java 源文件模式入口。受信适配器读取上一节的领域事实并输出 UTF-8 定长列 TSV，字段含 schema、规则、源路径、符号、证据来源、输入指纹和参数。文本字段用无换行编码，拒绝未知版本、重复 ID、缺列、非法数值及不全输入。`GuardSuite.evaluate(base, candidate, exceptions) -> List<Violation>` 只做确定性比较。`GuardCases` 提供正反对照，自测与真实候选各跑一次。JDK 取 `toolchains.json:33–38` 的固定版本，PR 当前第 354–359 行只在 Android 两档按主版本准备 JDK，接入时应将所需 JDK 校验前移并复用，不让资源、文档候选因未装 SDK 而无法做静态检查。JVM 用时、准备耗时和命中数分开记录，不声称已加速。

| 规则及领域 owner | 取事实、校核方法 | 最小反例与阻断线 |
| --- | --- | --- |
| ARCH，39 与 B | `ci/script/check_architecture_boundaries.py:11290–11361` 继续全量。39 提供 owner 到目标、引用类别、次数及列举分母。JVM 检查唯一归属和受信多重集。兼容引用有独立稳定 ID | 加一条 reader→app 或将旧引用替换成另一个禁目标，即使总数持平也失败。注释、只改行号应通过。零新增不抵消旧硬错误 |
| TEXT，36-H | `ci/script/check_localizations.py:364–390` 保留宿主 XML 差分。36-H 按生产源集、七语与生成映射提供资源事实；Kotlin PSI/UAST 追 Text、Toast、contentDescription 等展示点和一跳常量，Python 文本预筛只定位。确定性事实交 JVM 比较 | 新增 `Text("保存")`、插值中固定中文、展示常量间接进入按钮、新增自有可译键缺一路均拒绝。已资源化显示和受保护协议字面量正确放行；动态未决项交人工，不统计为零 |
| PROC，03 | `apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:141–160,314–327,794–803` 对照 attach、provider、onCreate 顺序，消费 03 输出的进程名、UID 类别、阶段、初始化 owner、调用次数。按实际包名展开，相同前缀不可混用 | 隔离 UID 读取宿主偏好、reader 创建第二个宿主 DB、nightmare 再建代理、未知进程沿主路径或恢复通过前读取正常数据均失败。保留各自合法桥。`apps/android/src/test/java/com/kiyori/app/KiyoriIsolatedProcessPolicyTest.kt:15–31` 是补充 Robolectric 证据 |
| ROOM，21 | `apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt:90–91,1402–1454,1520` 当前 37，关闭导出，取真正注册数组及探针。`libraries/reader/app/src/main/java/io/legado/app/data/AppDatabase.kt:131–140` 为 133；`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/data/database/AppDatabase.kt:22–23,1352–1395` 为 47。按限定类、支持起点和生成后的实际 builder 建图 | 主库 1→37 的 36 条相邻边须恰一次，移除 36→37 注册即拒绝。阅读自动边及已知重叠单审，打包允许跳边，禁新增 destructive 或空夹具。`libraries/reader/app/src/androidTest/java/io/legado/app/MigrationTest.kt:19–21,31–42` 的空数组不能充当全链证据。图通不证明 SQL 保数据 |
| A11Y，11-I | `apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt:22–63` 负责控件来源，11 的 `check_compose_accessibility.py` 提供动作角色、名称来源、合并父节点与尺寸事实。JVM 比较每个动作可辨识性，实际触摸另验 | 无名独立点击、吞掉唯一语义、可证最终有效热区不足 48dp 时拒绝。装饰图标已有同一操作父标签可过。仅图标尺寸不足不能判定热区失败 |
| COLOR，07 | 生产角色取自 `docs/doc-src/architecture/material_design_system.md:24–32` 对应主题与实际绘制组合，`apps/android/src/test/java/com/kiyori/design/theme/KiyoriColorAccessibilityTest.kt:14–45` 有阈值。明暗、状态、容器、前景和透明叠加逐对导出，JVM 对 sRGB 分量归一化后线性化，按 0.2126、0.7152、0.0722 求亮度，比较 (亮值+0.05)/(暗值+0.05) | 普通正文 4.499、功能图标或关键边界 2.999 拒绝，4.5 和 3.0 本身通过。不能先四舍五入。动态背景、玻璃与实际系统高对比度交截图和设备复核 |
| 交付，37、38、40–43 | 候选 Lint 只减、资源移除证据、两 JNI 行为测试、native 对齐、生成资产、配套协议按各原单提供 ID；文档 C/45 的结构与链接沿原入口。`docs/doc-src/contracts/android_rust_runtime_boundary.md:152` 的跨语言夹具保留 | 删除受保护资产、扩大 suppression、空测试列表、仅编译未执行却报绿、包与审计摘要不一致都拒绝。手动实网、设备、发行与私有程序分开登记 |

**交给 49。** 按“事件、输入匹配原因、候选身份、规则 ID、领域 owner、前置、命令、证据类型、必跑条件、跳过理由、负样本、状态”合并。F44-01 是远端技术链先决条件。44-F 只负责 CI 选择，02 本地定向建议不能覆盖必验集。39 架构和 37 Lint 锁只存一份。03、07、11、21、36 的事实输出未实现前分别保留人工或领域验证，不能把拟定 GuardSuite 算现有测试。40–43 的额外构建共用一次串行构建结果，并核实精确变体和摘要。另列授权与现场条件，不合并成“自动通过”。

## 8. 后续实测与 `verification_pending` 清单

以下均未执行。命令由后续获准开发人员从产品根在固定环境运行，Python 使用项目虚拟环境。拟增测试须在对应工单交付后执行。Gradle 串行，临时夹具不得指向工作区真实输入。远端只读查询仅限以后获得授权时，不触发新运行或写操作。

| 编号 | 状态 | 对应发现与建议命令 | 验收判据 |
| --- | --- | --- | --- |
| V44-01 | verification_pending | F44-01。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_formal_readiness ci.test.test_workflow_execution`。有授权后 `gh run view $runId --json event,headSha,conclusion,jobs` 分别核两条流程 | 冷检出先验固定引用再准备源码，完整 readiness 成功才继续。两必需文件分别缺失、错误引用、准备失败都阻断。PR 仍可收失败摘要，Build 不交付。查实际 required check 与候选 SHA，若无运行保留待验 |
| V44-02 | verification_pending | F44-02。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_dependencies` | 在隔离新根用合成一包、四包对照缓存命中和未命中，摘要不符、最后一包坏、NDK 缺项、已有受保护目录和链接全部先拒绝。原文件逐字不变。真实归档锁须独立核准后才验消费 |
| V44-03 | verification_pending | F44-03。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_pr_check ci.test.test_route_coverage` | 第 4 章十个现存样本、改名、删除、混合、未知输入、共用构建脚本均回放，核 PR、push、最终 Gradle 任务及登记差异。保留合成前缀测试 |
| V44-04 | verification_pending | F44-04。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_workflow_execution ci.test.test_android_export ci.test.test_android_audit`。获准完整 Debug 构建并经原审计导出后 `.\.venv\Scripts\python.exe -B tools/android/export_android.py --verify` | push 与两个 Debug 名称同验签、审计、旁车，缺任何一项禁止上传。其余三个任务不伪报 Debug 验收，真实分发另授权 |
| V44-05 | verification_pending | F44-05。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_contract_facts ci.test.test_gate_results ci.test.test_architecture_layout ci.test.test_localizations`，`java ci/contract/GuardSuite.java --self-test`，`.\.venv\Scripts\python.exe -B ci/script/check_architecture_boundaries.py --repository . --phase m03 --json` | 第 7 章每组正反样本得到准确规则 ID。篡改基准、减少分母或跳过必验不得绿。原架构检查全量结论单列。真实迁移按 V21-02/03，设备语义按 11、主题按 07 独立复核 |
| V44-06 | verification_pending | F44-06。依已锁离线测试依赖 `node --test tools/compose_dsl/toolpkg_api_runtime.test.mjs tools/example_packages/qweather.test.mjs ci/test/music_source_bridge.test.cjs`，`npm run test:toolpkg:types` | 对照全部 30 个工具 Node 入口和额外音乐桥，逐个具备触发归属或明确排除理由。新增、删除测试及空发现回放，未启动 live 工具 |
| V44-07 | verification_pending | F44-07。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_android_audit ci.test.test_anima_native_build ci.test.test_gate_results` | 同摘要同工具输入只生产一次图像结果，独立报告和嵌套结果逐字段等价，变更 APK 或缺字段必须失败。两阶段 Python 测试仅在输入与覆盖确证相同时归并 |
| V44-08 | verification_pending | F44-08。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_repo_hygiene` | 模拟 Git 0、2、其他错误与无可解析行，状态 2 永不变绿。另验脏树、二进制、受管编码错误、坏 JSON/XML 和候选计数守恒 |
| V44-09 | verification_pending | F44-09。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_ubuntu_install_evidence`。在独立授权的终端输入与 Bash 环境 `.\.venv\Scripts\python.exe -B ci/script/check_ubuntu_install_contract.py --repository . --skip-execution`，另次去掉跳过参数 | 语法、跳过、执行失败、完整通过四种结果可区分。跳过模式不出现行为通过，需行为证据时明确拒绝 |
| V44-10 | verification_pending | F44-10。`.\.venv\Scripts\python.exe -B -m unittest ci.test.test_issue_workflow` | 仅模拟 API，覆盖打开与分页、PR、正文补充、人工评论、部分成功、重试、并发。状态冲突停止写入，无真实工单操作 |

### 可核验源码摘录

#### F44-01 · PR 检出策略

`.github/workflows/pr-check.yml:33-36`

```yaml
          ref: ${{ github.sha }}
          fetch-depth: 0
          persist-credentials: false
          submodules: false
```

取候选完整历史只覆盖父仓。全新工作区仍缺终端文件，不能以 gitlink 存在代替检出。

#### F44-01 · PR 的 readiness 步骤

`.github/workflows/pr-check.yml:60-63`

```yaml
      - name: Check formal development readiness
        id: readiness
        continue-on-error: true
        run: python3 -B ci/script/check_formal_readiness.py --repository "$GITHUB_WORKSPACE"
```

第 63 行直接检查当前工作区。允许继续只为汇集诊断，计划步骤未提前准备子模块。

#### F44-01 · PR 的 Markdown 准备

`.github/workflows/pr-check.yml:125-127`

```yaml
          set -euo pipefail
          git submodule sync -- libraries/terminal
          git submodule update --init --depth 1 libraries/terminal
```

第一次初始化位于后续文档检查。即使这里成功，也不能回写第 63 行的原始结果。

#### F44-01 · Android Build 检出策略

`.github/workflows/android-build.yml:109-112`

```yaml
          ref: ${{ github.sha }}
          fetch-depth: 1
          persist-credentials: false
          submodules: false
```

浅检出同样关闭子模块，适用于命中的 push 和手工任务。

#### F44-01 · Android Build 的 readiness 步骤

`.github/workflows/android-build.yml:122-123`

```yaml
      - name: Check formal development readiness
        run: python3 -B ci/script/check_formal_readiness.py --repository "$GITHUB_WORKSPACE"
```

普通 run 步骤没有继续开关，必须先返回零。下游的任务选项不会改变此前提。

#### F44-01 · Android Build 初始化顺序

`.github/workflows/android-build.yml:134-137`

```yaml
          set -euo pipefail
          git submodule sync -- libraries/terminal
          git submodule update --init --recursive --depth 1 libraries/terminal
          git submodule status -- libraries/terminal
```

主工作区的初始化排在检查之后。两条流程均应先物化候选锁定的版本，保留文档双树所需的额外准备。

#### F44-01 · check_generated_native_inputs 的 required_markers

`ci/script/check_formal_readiness.py:266-269`

```python
        root / "libraries/terminal/src/main/java/com/ai/assistance/operit/terminal/TerminalManager.kt": (
            "installSudoShim",
            "Files.deleteIfExists(sudoFile.toPath())",
            "#!/system/bin/sh",
```

父仓把终端管理器列入必读输入。这里只核对父仓声明，未检查子模块实现。

#### F44-01 · required_markers 的缺失分支

`ci/script/check_formal_readiness.py:272-276`

```python
    for path, markers in required_markers.items():
        if not path.is_file():
            errors.append(f"required generated-native input is missing: {path.relative_to(root)}")
            continue
        text = path.read_text(encoding="utf-8")
```

不存在即累积错误，存在才读取并继续核标记。仅验证 URL 或暂存项不能满足这个检查。

#### F44-01 · check_ssh_secret_transport 的另一个必要文件

`ci/script/check_formal_readiness.py:313-318`

```python
        / "terminal"
        / "utils"
        / "SSHFileConnectionManager.kt"
    )
    if not path.is_file():
        errors.append(f"required SSH transport owner is missing: {path.relative_to(root)}")
```

路径从第 304–305 行的根与 libraries/terminal 开始。该文件也必须存在，与第 171 行可选的终端显示检查不同。

#### F44-01 · main 对两项检查的调度

`ci/script/check_formal_readiness.py:409-413`

```python
    check_generated_native_inputs(root, errors)
    check_native_source_pins(root, errors)
    check_ssh_secret_transport(root, errors)
    check_ci_android_toolchain(root, errors)
    check_retired_platforms(root, errors)
```

两个检查都写同一 errors，无需传入 require-main，也不以变更涉及终端为前提。

#### F44-01 · main 的退出值

`ci/script/check_formal_readiness.py:415-419`

```python
    if errors:
        print("Formal development readiness: FAIL", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
```

任一错误令 readiness 非零。推论以干净、未预置子模块的工作区为前提，与本机权限和远端运行记录无关。

#### F44-01 · PR 汇总读取原结果

`.github/workflows/pr-check.yml:198-200`

```yaml
          PLAN_OUTCOME: ${{ steps.plan.outcome }}
          READINESS_OUTCOME: ${{ steps.readiness.outcome }}
          ARCHITECTURE_OUTCOME: ${{ steps.architecture.outcome }}
```

汇总读取 outcome，继续执行不能把原失败改成 success。

#### F44-01 · check_stage 的判据

`.github/workflows/pr-check.yml:221-224`

```yaml
            if [[ "$required" == "true" && "$outcome" != "success" ]]; then
              echo "Required fast check failed: $name ($outcome)" >&2
              failures=$((failures + 1))
            fi
```

必跑项只接受 success，其他值均计入 failures。

#### F44-01 · PR 指定必跑项

`.github/workflows/pr-check.yml:234-236`

```yaml
          check_stage candidate true "$PLAN_OUTCOME"
          check_stage readiness true "$READINESS_OUTCOME"
          check_stage architecture true "$ARCHITECTURE_OUTCOME"
```

readiness 明列 true。第 245–246 行对正失败数退出 1，文档候选也受这一关约束。这里不推断远端分支保护。

#### F44-02 · download 的落盘检查

`ci/script/download_android_dependencies.sh:31-32`

```bash
    --output "$destination/$file_name"
  test -s "$destination/$file_name"
```

完成条件包含文件非空，不能据此区分同名不同内容。下载与缓存命中都需对照同一已审归档身份。

#### F44-02 · PROFILE_ARCHIVES 与共享根

`ci/script/prepare_android_dependencies.py:19-24`

```python
PROFILE_ARCHIVES = {
    "jvm": ("libs.zip",),
    "full": ("libs.zip", "models.zip", "subpack.zip", "jniLibs.zip"),
}
ARCHIVE_ROOTS = {
    "libs.zip": "apps/android/libs",
```

两档均使用 libs.zip，输出根覆盖整个 libs。真实包是否含齐预置输入要另核。

#### F44-02 · extract_archive 的写入时点

`ci/script/prepare_android_dependencies.py:148-153`

```python
            validate_archive(stream, allowed_root)
        except ValueError as error:
            raise ValueError(f"invalid Android dependency archive {archive}: {error}") from error
        reset_output_root(repository, allowed_root)
        outputs: set[Path] = set()
        for info in stream.infolist():
```

单包结构验证确实先行，但同一次准备尚未全部完成就重建输出根。后包失败应保持原输入可用。

#### F44-02 · reset_output_root 的作用范围

`ci/script/prepare_android_dependencies.py:105-109`

```python
    if output_root.exists():
        if not output_root.is_dir():
            raise ValueError(f"Android dependency output root is not a directory: {allowed_root}")
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True)
```

已有目录整根重建，影响范围超过清单内单个文件。应以隔离夹具核实无关文件、固定办公输入及失败回滚，不能操作真实预置目录。

#### F44-03 · classify_paths 的 full 判定

`ci/script/pr_check.py:169-173`

```python
    android_full = any(
        path_matches(path, ANDROID_FULL_PATTERNS)
        or any(path == root or path.startswith(f"{root}/") for root in ANDROID_MODULE_ROOTS)
        for path in normalized_paths
    )
```

交叉检查第 42–98 行两个集合，均不含下列两个 launcher 根。单改源文件时需核最终任务，不能从其他目录的匹配推断覆盖。

#### F44-03 · buildShellIdentityLauncher 输入

`apps/android/build.gradle.kts:1317-1321`

```kotlin
        sourceFile.set(
            rootProject.layout.projectDirectory.file(
                "tools/shell_identity_launcher/native-lib.cpp"
            )
        )
```

此路径为实际构建输入，变更应引出对应产物核验。readiness 只查标记。

#### F44-03 · buildMihomoParentDeathLauncher 输入

`apps/android/build.gradle.kts:1342-1345`

```kotlin
        description = "Builds the arm64 launcher that terminates Mihomo with the Kiyori process."
        sourceFile.set(
            rootProject.layout.projectDirectory.file("tools/mihomo_parent_launcher/native-lib.cpp")
        )
```

这里使用 parent_launcher，PR 第 82 行匹配的 mihomo_runtime 是另一个目录。Android Build 的 push.paths 第 80 行反而显式包括前者。

#### F44-04 · gradle_task 的两个 Debug 选项

`.github/workflows/android-build.yml:9-13`

```yaml
        default: ':app:assembleDebug'
        type: choice
        options:
          - ':app:assembleDebug'
          - assembleDebug
```

默认手工任务带模块前缀。两个选项都要单独验明产物、签名、审计与导出。

#### F44-04 · Audit and export 的条件

`.github/workflows/android-build.yml:318-321`

```yaml
      - name: Audit and export complete Debug APK
        if: >-
          steps.gradle-build.outcome == 'success' &&
          (github.event_name == 'push' || inputs.gradle_task == 'assembleDebug')
```

push 或不带前缀的手工任务可命中。仅默认任务成功不满足此条件。

#### F44-04 · Upload successful Android outputs

`.github/workflows/android-build.yml:374-376`

```yaml
      - name: Upload successful Android outputs
        if: success()
        uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
```

上传只要求成功，第 380–384 行以匹配集合非空为条件。跳过审计而其余步骤成功时，单独的 APK 也可命中。

#### F44-05 · PR 的 lint-baseline 调用

`.github/workflows/pr-check.yml:112-115`

```yaml
      - name: Check Android lint baseline
        id: lint-baseline
        continue-on-error: true
        run: python3 ci/script/normalize_lint_baseline.py --check
```

工作区内执行候选检查器，未在此步骤传入基准版本。是否另有外部审核需独立核实。

#### F44-05 · normalize_lint_baseline 的摘要比较

`ci/script/normalize_lint_baseline.py:151-155`

```python
        actual_sha256 = hashlib.sha256(candidate.encode("utf-8")).hexdigest()
        if actual_sha256 != EXPECTED_SHA256:
            print(
                f"{args.path}: checksum changed from {EXPECTED_SHA256} "
                f"to {actual_sha256}; review the baseline diff and update its recorded checksum"
```

已有摘要检验能截住与记录不符的更改。规则和期望值同步修订时，还需由可信基准或审批记录核准。

#### F44-05 · quality_notes 的语种计数

`ci/script/check_localizations.py:408-412`

```python
    return [
        f"Languages: {len(snapshot.entries)}; missing translations: {missing_total}; identical to zh: {untranslated_total}.",
        f"Non-zh values containing Han characters: {han_total}.",
        f"Existing localization diagnostic(s) outside this candidate: {existing_issue_count}.",
    ]
```

缺译、同文及汉字数进入说明。含汉字本身不能判定错译。

#### F44-05 · Localization 的报告通道

`ci/script/check_localizations.py:428-432`

```python
    return report(
        "Localization",
        errors,
        notes=quality_notes(candidate, existing_count),
    )
```

第 423–427 行独立构造 blocking 诊断。语义样本与新增违规应分别验收，不能把 notes 数当阻断数。

#### F44-06 · PR 的手列 Node 测试

`.github/workflows/pr-check.yml:333-336`

```yaml
          node --test tools/example_packages/windows_control.test.mjs
          node --test tools/example_packages/sidebar_account_book_runtime.test.mjs
          node --test tools/example_packages/windows_headless_runtime.test.mjs
          node --test tools/example_packages/ai_tool_feedback.test.mjs tools/example_packages/code_runner_python.test.mjs tools/example_packages/terminal_input.test.mjs tools/example_packages/terminal_timeout.test.mjs
```

该分支显式点名 Windows 控制和四个示例测试，对照 Build 相邻清单可见执行集合不同。

#### F44-06 · Build 示例测试末段

`.github/workflows/android-build.yml:275-279`

```yaml
          node --test tools/example_packages/kiyori_editor.test.mjs tools/example_packages/remote_kiyori.test.mjs
          node node_modules/typescript/bin/tsc extensions/music.ts extensions/types/index.d.ts --target es2020 --module commonjs --strict --skipLibCheck --noEmit --pretty false
          node --test tools/example_packages/music.test.mjs
          node --test tools/example_packages/sidebar_account_book_runtime.test.mjs
          node --test tools/example_packages/windows_headless_runtime.test.mjs
```

按第 251–281 行整段核实，两条流程共享若干样本，但未共同点名前述全部测试。维护矩阵与每次必跑集需分开定义。

#### F44-06 · PR 的 DSL 选择

`.github/workflows/pr-check.yml:320-322`

```yaml
          git diff --exit-code -- extensions/deepseek_web_search/dist
          node --test tools/compose_dsl/module_resolution.test.mjs tools/compose_dsl/toolbox_workbenches.test.mjs tools/compose_dsl/toolbox_plugin_forms.test.mjs
          npm run build:examples:github
```

此处列三项，未列 toolpkg_api_runtime.test.mjs。修改该测试应核对计划和实际运行清单两端。

#### F44-06 · 独立的 test:toolpkg:types

`package.json:17-19`

```json
    "test:examples:academic": "node --test ./tools/example_packages/academic_packages.test.mjs",
    "test:toolpkg:types": "tsc -p tools/compose_dsl/tsconfig.contracts.json --pretty false",
    "prepare:runtime-tests": "node tools/example_packages/prepare_runtime_test_dependencies.mjs",
```

调用学术示例测试不会自动执行独立的类型合同。需要按变更域给每个必跑项匹配实际命令和产出。

#### F44-07 · verify_image_process_runtime 的子审计

`tools/android/audit_android.py:299-303`

```python
    verifier = Path(__file__).resolve().parents[1] / "realsr_runtime/audit_apk.py"
    result = json.loads(execute([sys.executable, "-B", verifier, apk]))
    if (result.get("sha256") != sha256(apk) or result.get("isolatedElfCount") != 13 or
            result.get("modelPresets") != 30 or result.get("modelWeightsBundled") is not False or
            any(result.get(key) is not True for key in ("allElf16KB", "cppClosureVerified", "runtimeAssetsChecksumVerified"))):
```

父审计已对同包调用图像运行时审计，并核对包摘要与内容条件。第 427、462 行把结果写回总报告。

#### F44-07 · PR 对同一 APK 的两次入口

`.github/workflows/pr-check.yml:566-569`

```yaml
          python3 -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk \
            --expected-certificate-sha256 "$signer_sha" --report build/reports/android/apk-audit.json
          python3 -B tools/realsr_runtime/audit_apk.py build/android/app/outputs/apk/debug/app-debug.apk \
            --report build/reports/android/image-processing-audit.json
```

同一包又单独生成图像报告，Build 第 333–336 行同样处理。复用时保留独立报告与所有判据，包或工具版本变化就重验。

#### F44-07 · PR 的 Python 发现入口

`.github/workflows/pr-check.yml:81-82`

```yaml
        run: |
          python3 -B -m unittest discover -s ci/test -p 'test_*.py'
```

发现模式覆盖 test_anima_native_build.py。覆盖文件名不能证明不同解释器下结果等价。

#### F44-07 · PR 后段显式测试

`.github/workflows/pr-check.yml:530-530`

```yaml
          .venv/bin/python -B -m unittest ci.test.test_anima_native_build
```

核对虚拟环境、输入、执行阶段及产出后才能决定能否共享证据。这里不估算耗时。

#### F44-08 · whitespace_errors 的退出码

`ci/script/check_repo_hygiene.py:43-46`

```python
    )
    if result.returncode not in {0, 2}:
        raise subprocess.CalledProcessError(
            result.returncode,
```

状态 2 进入解析。若诊断格式无法解析，仍应保留非零失败事实。

#### F44-08 · whitespace_errors 的记录入口

`ci/script/check_repo_hygiene.py:52-56`

```python
    diagnostics: list[Diagnostic] = []
    for line in result.stdout.splitlines():
        match = DIFF_CHECK_RE.match(line)
        if match:
            diagnostics.append(
```

只有匹配 stdout 的行才加入诊断，第 64 行直接返回。正常格式能报错，需补无匹配和部分匹配样本。

#### F44-08 · 卫生检查的候选分母

`ci/script/check_repo_hygiene.py:202-205`

```python
    return report(
        "Repository hygiene",
        errors,
        notes=[f"Checked {len(files)} added or modified candidate file(s)."],
```

第 192–193 行跳过非文件，文本还可能跳过非 UTF-8。摘要仍使用候选总数，实际检查量应逐类记录。

#### F44-09 · skip_execution 的行为边界

`ci/script/check_ubuntu_install_contract.py:247-252`

```python
    syntax = run_shell(shell + ["-n"], install_function)
    if syntax.returncode != 0:
        sys.stderr.write(output_text(syntax))
        raise SystemExit("generated installUbuntu function failed shell syntax validation")
    if not args.skip_execution:
        result = run_shell(shell, harness(install_function))
```

语法检查始终执行，行为夹具只在未跳过时执行。两种模式应有独立结果。

#### F44-09 · 安装合同最终输出

`ci/script/check_ubuntu_install_contract.py:262-265`

```python
    print("Ubuntu install contract: PASS")
    print("- generated installUbuntu shell syntax: valid")
    print("- legacy marker migration, staged upgrade, idempotent reuse, corrupt archive and health-failure restore: passed")
    return 0
```

行为通过文字在条件之外。只做语法检查时应标为未执行，不能据此推断终端现场或远端 CI 通过。

#### F44-10 · issues 的资格判断

`.github/workflows/close-title-only-issues.yml:28-33`

```yaml
            for (const issue of issues) {
              const bodyIsEmpty = issue.body === null || issue.body.trim() === "";
              const hasNoComments = issue.comments === 0;

              if (issue.pull_request || !bodyIsEmpty || !hasNoComments) {
                continue;
```

在事件或分页快照上排除了 PR、有正文与已有评论的条目。后续编辑需要写前重新核对。

#### F44-10 · createComment 的独立写入

`.github/workflows/close-title-only-issues.yml:43-46`

```yaml
              await github.rest.issues.createComment({
                owner: context.repo.owner,
                repo: context.repo.repo,
                issue_number: issue.number,
```

第 36 行加标后再发评论。若评论成功而关闭失败，下轮已有评论可能阻止继续，恢复要区分自动记录和用户新信息。

#### F44-10 · issues.update 的关闭目标

`.github/workflows/close-title-only-issues.yml:50-55`

```yaml
              await github.rest.issues.update({
                owner: context.repo.owner,
                repo: context.repo.repo,
                issue_number: issue.number,
                state: "closed",
                state_reason: "not_planned",
```

第 36–56 行未见重新读取，状态变化时应停止后续关闭。复核只限静态顺序，未操作真实工单。
