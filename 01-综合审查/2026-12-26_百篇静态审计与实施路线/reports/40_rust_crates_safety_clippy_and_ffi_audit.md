---
id: "40"
wave: 8
title: "Rust 四个 Crate 的工程安全、JNI 可靠性与性能审计"
category: "Rust 原生层与跨语言契约"
scope: ["Cargo.toml", "crates/kiyori_core", "crates/kiyori_search", "crates/kiyori_runtime_jni", "crates/kiyori_search_jni", "apps/android/src/main/java/com/kiyori/platform", "apps/android/src/main/java/com/kiyori/runtime", "tools/android/test", "docs/doc-src/contracts/android_rust_runtime_boundary.md"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 2
  p2: 6
verification_pending_items: 8
---

# 40 Rust 四个 Crate 的工程安全、JNI 可靠性与性能审计

## 1. 审计目标、范围、前置基线与扫描方法

先补齐导出函数的失败处理，再把可预期的构造错误移出 panic 路径。生产直接调用 `unwrap` 为零，13 个 `expect` 中有 11 个属于固定规则的初始化。22 个导出中 18 个有某种捕获，仅 15 个将业务动作和适用的结果构造都放在捕获内。没有从静态证据确认线上崩溃或性能降幅。

- 本轮对照产品 `AGENTS.md:7–11`、`CONTEXT.md:22–35`、`docs/doc-src/decisions/0009_android_focus_and_flutter_retirement.md:10–12` 和 `docs/doc-src/contracts/android_rust_runtime_boundary.md:8–26`。不迁业务、不改变产品行为、不运行项目或报告库命令。completed 只表示静态报告交付。
- 第 40 项没有指定专属前置施工图。相邻批次按报告库 `_catalog/20261226-wave0-perf-startup-apk.json:3`、`_catalog/20261226-blueprint-e-perf-apk-security.json:3` 定位。`05-性能与包体优化/2026-12-26_wave0-perf-startup-apk/report.md:667` 已覆盖旧包 ELF，`10-重构与演进方案/2026-12-26_blueprint-e-perf-apk-security/report.md:12` 已覆盖 R8 和对齐。交接包 `work/20261226-wave0-perf-apk/plan.md:459` 与 `work/20261226-blueprint-e-perf-apk/blueprint.md:5` 要求保留 JNI。这里新增逐导出包络、panic 分类、原生引用、协议回包与内存路径证据，不重算旧包。
- 对源仓执行只读文本枚举 `rg --files --hidden -g '*.rs' -g '!**/.git/**'` 并与 crates 清单交叉，33 个 Rust 文件均在四个成员内。另读根与四份成员 Cargo 清单、工具链、Android Gradle 原生任务、两个工作流、宿主夹具与 Kotlin 声明和消费者。终端仅限父仓 gitlink，未展开第三方源码、生成代码与宏展开。缺失的本地构建输入未记缺陷。
- 用 PowerShell 按物理行和每行匹配次数汇总，交叉检索 `rg -o '\.(unwrap|expect)\(' crates -g '*.rs'`，复核换行、注释、字符串及其他同名词，排除 `unwrap_or*`、`unwrap_err`。逐文件核实 21 个 `cfg(test)` 均挂在文件末尾测试模块，16 个内联，5 个指向独立 tests.rs。另分离 Cargo 集成测试和 feature 限定 CLI。未执行 Cargo、Clippy、测试、构建或设备采样。

## 2. 现状量化画像与热点分布

### 2.1 文件与调用分母

表中每个 U/E 为直接 unwrap / expect 次数，生产行含注释空行。clone 是生产区直接 `.clone()` 词法数，不能折算成分配次数。

| 成员 | rs 文件 | 总行 / 生产行 | 生产 U/E | cfg(test) U/E | 集成 U/E | 示例 U/E | clone | 导出 / 有捕获 / unsafe 块 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| kiyori_core | 27 | 9782 / 5621 | 0/9 | 436/0 | 16/0 | 1/0 | 38 | 0/0/0 |
| kiyori_search | 2 | 1109 / 496 | 0/3 | 33/0 | 0/0 | 0/0 | 0 | 0/0/0 |
| kiyori_runtime_jni | 3 | 735 / 604 | 0/0 | 36/0 | 0/0 | 0/0 | 0 | 17/16/1 |
| kiyori_search_jni | 1 | 334 / 308 | 0/1 | 0/0 | 0/0 | 0/0 | 0 | 5/2/1 |
| 合计 | 33 | 11960 / 7029 | 0/13 | 505/0 | 16/0 | 1/0 | 38 | 22/18/2 |

- U 总数 522。外置测试 `crates/kiyori_core/src/assistant/responses.rs:625`、`crates/kiyori_core/src/assistant/responses_request.rs:631`、`crates/kiyori_core/src/assistant/responses_tools.rs:511`、`crates/kiyori_core/src/transport/sse.rs:224` 和 `crates/kiyori_search/src/lib.rs:497` 对应 77、15、39、9、33 次。内联共 332 次，其中 `crates/kiyori_core/src/assistant/committed_responses.rs:320`、`crates/kiyori_core/src/assistant/execution_projection.rs:519` 各 73、60 次，`crates/kiyori_runtime_jni/src/committed.rs:228` 有 36 次。保留测试断言。
- `crates/kiyori_core/tests/responses_recovery.rs:11` 的 session 等共 16 次。`crates/kiyori_core/examples/anima_tokenize.rs:36` 的 main 对自产 tokens_json 再解析有 1 次，可改为逐条 Result 收集并在打开输出前向 main 传播错误。示例由 `crates/kiyori_core/Cargo.toml:14–16` 限定，不计入 JNI。
- workspace `Cargo.toml:2–14` 指定 resolver 3、版本 0.1.0、edition 2024 和最低 Rust 1.99。`crates/kiyori_core/Cargo.toml:18–23` 使用 arbitrary_precision、关闭默认特性的 regex 和可选 onig tokenizer。`crates/kiyori_runtime_jni/Cargo.toml:8–15` 开启 anima-tokenizer。`crates/kiyori_search/Cargo.toml:8–12` 是 globset、grep 与 ignore。`crates/kiyori_search_jni/Cargo.toml:8–16` 连接搜索、serde DTO。两个 cdylib 均锁 jni 0.21.1、cesu8 1.1.0。
- `Cargo.toml:16–26` 设 release panic=unwind、z、fat LTO、单 codegen unit、strip symbols，搜索算法包单独优化 s。`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildRustJniTask.kt:114–146` 传 --locked、--release、目标 linker、16 KB、ICF、压缩重定位和 NDK CC/CXX/AR，所示 flags 未覆盖 panic。没有实测外部环境覆盖、产物或目标 cfg。unwind 仅覆盖可展开的 Rust panic，越过非 unwind ABI 可能终止进程，OOM abort、双重 panic、外部运行库终止不在保障内。

### 2.2 生产 panic 表达式逐点复核

前九项为 LazyLock 首次初始化时 Regex::new 返回 Err 的条件。字面量固定，未确认当前模式失败，普通模型名或正文不参与构造。若初始化 panic，后继访问同一 LazyLock 也可能 panic。下表的“规则错误”指内部可区分的构造失败，由原 JNI 失败通道报错，绝不把失败当成未命中。

| 生产位置 | 符号与条件 | 无损处置 |
| --- | --- | --- |
| `crates/kiyori_core/src/assistant/model_profile.rs:97` | URL 结构规则编译失败 | 沿 complete_endpoint、official_endpoint 上传规则错误，不默认认定官方或兼容 |
| `crates/kiyori_core/src/assistant/model_profile.rs:101` | DEEPSEEK 规则编译失败 | resolve 与 deepseek_output_limit 共用 Result，不能丢掉限额 |
| `crates/kiyori_core/src/assistant/model_profile.rs:105` | GPT6_CONSTRAINED 编译失败 | resolve 与 is_gpt6_constrained_family 同时失败，不能放开采样 |
| `crates/kiyori_core/src/assistant/model_profile.rs:108` | DATE_SUFFIX 编译失败 | 家族解析提前报错，不能改写缓存命名空间 |
| `crates/kiyori_core/src/assistant/model_profile.rs:111` | NON_REASONING 编译失败 | 停止能力编译，不能推测推理支持 |
| `crates/kiyori_core/src/assistant/model_profile.rs:114` | FOUR_LEVEL 编译失败 | 保留档位表和值域，失败不改选别档 |
| `crates/kiyori_core/src/assistant/responses_request.rs:21` | META_BOUNDARY 编译失败 | metadata_ranges 在创建迭代器前返回错误，禁止原样发出未清理正文 |
| `crates/kiyori_core/src/assistant/responses_request.rs:27` | PROVIDER 编译失败 | 先取得规则再区分来源，保留其他 provider 标签 |
| `crates/kiyori_core/src/assistant/responses_request.rs:33` | THINK 编译失败 | append_plain_reasoning 上传错误，不发布半份历史 |
| `crates/kiyori_search/src/lib.rs:227` | exclude_globs 内固定 Glob 构造失败 | 六个目录各两条规则，任一失败终止搜索，禁止跳过排除项 |
| `crates/kiyori_search/src/lib.rs:230` | GlobSetBuilder.build 失败 | 缓存完整 Result，调用处第 83 行用 ? 传播，不以空集合扫描 |
| `crates/kiyori_search/src/lib.rs:354` | search_reader 队首为空 | 第 350、353 行证明长度等于正窗口且中间无修改，当前不可达。用 ok_or(...)? 明确维持不变量及旧缓冲复用 |
| `crates/kiyori_search_jni/src/lib.rs:103` | encode 内 DTO 序列化返回 Err | 现只有 String、整数、Vec，普通数据未见失败分支。改为 Result，回报序列化失败时禁止再调用同一编码器 |

另有 `crates/kiyori_runtime_jni/src/lib.rs:205` 和 `crates/kiyori_runtime_jni/src/anima.rs:39` 两个 unreachable!，外层已匹配成功分支，逻辑上不可达，改成一次穷尽匹配即可。生产文本未见直接 panic!、assert!、todo!、unimplemented!。没有据此推断隐式索引、依赖和宏绝不 panic。抽核 `crates/kiyori_core/src/assistant/model_request.rs:86–115` 在取值前验证 1 至 5 与映射长度，`crates/kiyori_core/src/assistant/responses_tools.rs:126–137` 在递增前限制到 i64::MAX，`crates/kiyori_core/src/assistant/responses_request.rs:492–509` 使用非重叠匹配的 UTF-8 边界。URL 的捕获组 1–3 和 PROVIDER、THINK 的组 1 须随模式一起验证，避免改动捕获组后索引失效。

### 2.3 全部 extern "system" 入口与 JVM 声明

下表的 Kotlin 字母后数字为对应文件行号。A = `apps/android/src/main/java/com/kiyori/platform/ai/KiyoriResponsesCore.kt:13–53`，M = `apps/android/src/main/java/com/kiyori/platform/memory/KiyoriMemoryCore.kt:11–12`，T = `apps/android/src/main/java/com/kiyori/platform/anima/AnimaTokenizerBridge.kt:33`，S = `apps/android/src/main/java/com/kiyori/platform/search/KiyoriNativeSearch.kt:13–63`。22 项均为 @JvmStatic，逐项对照类名、参数顺序、返回类型与 JClass。String、Array<String>、Long、Int、Boolean、Unit 分别对应 JString/jstring、JObjectArray、jlong、jint、jboolean、()。静态符号同 `tools/android/audit_android.py:26–45` 的 17+5 项，仍需验产物。

- **R** 共 15 项。`crates/kiyori_runtime_jni/src/lib.rs:132–155` 的 run_json、write_json 经第 182–196 行 run_operation、jni_call 捕获读、算法及 new_string，三项会话直接用 jni_call。异常检查、分配错误消息、throw_new 和默认返回在 catch 外。普通错误沿原码抛 IllegalStateException，panic 映射 RESPONSES_JNI_PANIC，原 JVM 异常优先。返回类型默认值为 null、0 或 ()。字符串写失败映射 RESPONSES_JNI_INVALID_STRING，超过 16 MiB 映射 RESPONSES_REQUEST_LIMIT。
- **A** 仅 `crates/kiyori_runtime_jni/src/anima.rs:14–44` 捕获读、构建、编码与 tokens_json，new_string、异常检查和抛出在外。失败保留 pending，否则抛 IllegalStateException，成功路径写字符串出错只返 null。
- **S** 两项共用 `crates/kiyori_search_jni/src/lib.rs:170–206` 捕获信号查找、读取、搜索和首次 encode。panic 后再次 encode、检查 pending、new_string 在外。普通 Err 输出空 blocks 与 0 文件数，必须用 success 判别。pending 或检查失败直接返 null，new_string 错也返 null。无捕获的四项均无字符串参数。
- **Tn** 为 `crates/kiyori_runtime_jni/src/lib.rs:214–241` 拒绝 null、负长度、读失败和无效代理项，先按 UTF-16 单元 n 限制，超限为 REQUEST_LIMIT，其余为 INVALID_STRING。Ki、Mi 为 1024 与 1048576 的倍数。**J** 还要求 T16 Mi 后按 UTF-8 字节 ≤16 MiB。**Q** 对应 `crates/kiyori_search_jni/src/lib.rs:209–307`，路径及文件模式各 65536 单元，字符串与数组及元素逐一拒绝 null，每模式预检 1048576 单元，总数 ≤1024，累积 UTF-8 ≤1 MiB 后才跳过空白，空路径和全空模式失败。两个整数在第 189–190 行沿旧语义负值归零，正向上限由算法验证。

| 位置 | 完整导出符号 | Kotlin | 捕获与输入 | 返回语义或错误映射 |
| --- | --- | --- | --- | --- |
| `crates/kiyori_runtime_jni/src/anima.rs:7` | `Java_com_kiyori_platform_anima_AnimaTokenizerBridge_nativeTokenize` | T33 | A，T16 Mi、T8 Mi、T16 Ki | 读错归 ANIMA_JNI_INVALID_STRING，核心 ANIMA_*，panic 为 ANIMA_JNI_PANIC |
| `crates/kiyori_runtime_jni/src/committed.rs:189` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_openCommittedStream` | A47 | R，T4096 | 核心另验 4096 字节，注册表/会话数/编号错误抛异常并返 0 |
| `crates/kiyori_runtime_jni/src/committed.rs:201` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_committedStreamAction` | A50 | R，会话锁内 J + 动作 + 写回 | 已关闭先拒绝，回执/操作/协议错沿原码，普通 Err 撤销候选 |
| `crates/kiyori_runtime_jni/src/committed.rs:220` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_closeCommittedStream` | A53 | R，只有句柄 | 幂等移除，锁中毒报错，void |
| `crates/kiyori_runtime_jni/src/lib.rs:15` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_projectUsage` | A25 | R，J | MODEL_USAGE_INVALID_JSON，计数不足为 usage:null |
| `crates/kiyori_runtime_jni/src/lib.rs:26` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_observeUsage` | A28 | R，双 J | MODEL_USAGE_INVALID_JSON 或 INVALID_SNAPSHOT，两个输入先各验单元再验字节 |
| `crates/kiyori_runtime_jni/src/lib.rs:43` | `Java_com_kiyori_platform_memory_KiyoriMemoryCore_planDocument` | M11 | R，J 原文 | MEMORY_DOCUMENT_EMPTY / LIMIT，返回 UTF-16 半开区间 |
| `crates/kiyori_runtime_jni/src/lib.rs:54` | `Java_com_kiyori_platform_memory_KiyoriMemoryCore_projectGraph` | M12 | R，J | MEMORY_GRAPH_*，version=1，非法 ID 或非有限值失败 |
| `crates/kiyori_runtime_jni/src/lib.rs:65` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_classifyCancellationReceipt` | A44 | R，J | RESPONSES_CANCEL_INVALID_RECEIPT，confirmed 仅投影确认 |
| `crates/kiyori_runtime_jni/src/lib.rs:87` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_coordinateToolInvocation` | A41 | R，J | ToolInvocationError 转字符串，无实际执行授权 |
| `crates/kiyori_runtime_jni/src/lib.rs:101` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_compileRequest` | A13 | R，J + 布尔 | RequestCompileError 原码，失败不发布请求 |
| `crates/kiyori_runtime_jni/src/lib.rs:115` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_compileModelRequest` | A16 | R，T16 Mi + T64 Ki | 配置与请求各在核心验字节，CompileError 原码 |
| `crates/kiyori_runtime_jni/src/lib.rs:158` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_resolveModelProfile` | A22 | R，T64 Ki | 核心另验 64 KiB，MODEL_REQUEST_INVALID_PROFILE |
| `crates/kiyori_runtime_jni/src/lib.rs:171` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_applyRequestFeatures` | A19 | R，J | RequestCompileError 原码，保留旧入口 |
| `crates/kiyori_runtime_jni/src/lib.rs:245` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_compileToolDiscovery` | A35 | R，J + 布尔 | 非数组 INVALID_FIELD，编译错误原码 |
| `crates/kiyori_runtime_jni/src/lib.rs:267` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_compilePromptCacheKey` | A38 | R，J | 字段错 INVALID_FIELD，key 可选，禁止伪造摘要 |
| `crates/kiyori_runtime_jni/src/lib.rs:309` | `Java_com_kiyori_platform_ai_KiyoriResponsesCore_classifyHttpFailure` | A32 | 无，整数与布尔，无文本 | u16 越界为 0，0 失败、1 对应重试、2 POST 未知或 GET 过期 |
| `crates/kiyori_search_jni/src/lib.rs:23` | `Java_com_kiyori_platform_search_KiyoriNativeSearch_openSearchCancellation` | S49 | 无，无业务入参 | checked_add 溢出返 0，Kotlin check 拒绝 |
| `crates/kiyori_search_jni/src/lib.rs:37` | `Java_com_kiyori_platform_search_KiyoriNativeSearch_cancelSearch` | S50 | 无，只有句柄 | 有效则置位，过期无操作，void |
| `crates/kiyori_search_jni/src/lib.rs:48` | `Java_com_kiyori_platform_search_KiyoriNativeSearch_closeSearchCancellation` | S51 | 无，只有句柄 | 移除并取消，过期无操作，void |
| `crates/kiyori_search_jni/src/lib.rs:108` | `Java_com_kiyori_platform_search_KiyoriNativeSearch_searchJson` | S13 | S，Q，无句柄 | 普通失败编码 success=false，panic 走固定错误文案 |
| `crates/kiyori_search_jni/src/lib.rs:133` | `Java_com_kiyori_platform_search_KiyoriNativeSearch_searchCancellableJson` | S54 | S，先校验句柄再 Q | 已关闭或已取消优先，错误无部分 blocks |

### 2.4 unsafe 逐块与所有权

| 块 | 被允许的操作与成立条件 | 生命周期与退出证明 |
| --- | --- | --- |
| `crates/kiyori_runtime_jni/src/lib.rs:222–227` read_string | 从当前调用的 JNIEnv 取原始表，仅解引用查 GetStringLength，函数缺失用 ? 失败。source 已在第 215 行判空，类型依赖 JVM 正确绑定，不接受任意地址 | JString 按引用借入，仅在当前线程及本次 native frame 调用，不保存指针。第 234–241 行 JavaStr 在作用域内借字节，转为 owned 后释放借用。第 153 行 into_raw 返回局部引用交 JVM |
| `crates/kiyori_search_jni/src/lib.rs:225–230` read_java_string | 同一 JNI 表操作，第 220 行判空，第 227–228 行检查函数槽。数组元素的 JString 类型还依赖 Kotlin/Java 的 String[] 描述符 | 第 273–286 行逐元素 with_local_frame(4)，仅转出的 Rust String 离开子帧，正常和 Result 错误路径由帧管理。第 205 行结果局部引用交 JVM，不把元素或 env 放入注册表 |

两处依赖 JVM 提供同线程有效 env、函数表和合法对象，判空本身不能证明对象类型。没有原始堆指针所有权转移。另 22 个 `#[unsafe(no_mangle)]` 属导出属性，要求唯一符号和描述符匹配，独立于上表两块。Java 字符串使用 modified UTF-8，经 cesu8::from_java_cesu8 严格解码。网络字节 `crates/kiyori_core/src/transport/sse.rs:112–130` 用 from_utf8 拒错并仅首行去一个 BOM。文件内容与系统路径 `crates/kiyori_search/src/lib.rs:308`、`crates/kiyori_search/src/lib.rs:387` 则为 lossy 展示/匹配，不能据此声称所有文件字节严格验证，也不能将返回文本用作授权依据。

会话 `crates/kiyori_runtime_jni/src/committed.rs:16–50` 是最多 128 个正数单调句柄，先移出表再等待单会话锁。`crates/kiyori_runtime_jni/src/committed.rs:99–117` 在全局锁外持有 Arc 和单会话锁，普通 Err 调 abandon，panic 可能使锁中毒，不能等同于普通错误清理。Kotlin `apps/android/src/main/java/com/kiyori/platform/ai/KiyoriCommittedResponsesStream.kt:12–40` 同步 0/1/2/5/4，close 先清零。3 仍是兼容操作。搜索仅共享 `crates/kiyori_search/src/lib.rs:16–32` 的 Arc<AtomicBool>，Relaxed 只传取消位，扫描不借注册表锁。Kotlin `apps/android/src/main/java/com/kiyori/platform/search/KiyoriNativeSearch.kt:31–46` 的取消回调仅发信号，finally 在 JNI 退出后释放。

### 2.5 分配与一致性热点

| 排查顺序 | 静态证据及放大因素 | 既有保护和不可直接推论 |
| --- | --- | --- |
| 1 流提交 | `crates/kiyori_core/src/assistant/execution_projection.rs:76` 复制投影容器，第 285–300 行构造完整 snapshot、克隆变化 item。`crates/kiyori_runtime_jni/src/committed.rs:127–132` 每次 prepare 包含 messageState，第 185 行再转 String。若每步等量增长，连续 n 帧需要传送前缀总和，可能为二次增长 | 第 42 行的 Arc 共享未变 item，315 行 CountingWriter 只计单项，不能将 11 次显式 clone 说成 11 次全量深拷贝。操作 5 在第 176 行只返空对象，不改变恢复协议 |
| 2 搜索 | `crates/kiyori_search/src/lib.rs:35–39` 限单行 8 MiB、上下文 4096 行、结果 10000 文件。`crates/kiyori_search/src/lib.rs:405` 每块预览基准 4000 字符，含溢出标记时另有少量字符。基准乘积 4000 万字符，另计路径、转义、摘要。第 433 行逐展示行 format!，JNI 又建 WireBlock 集合、整串及 Java 字符串 | `crates/kiyori_search/src/lib.rs:92–129` 复用读取缓冲并淘汰大容量，353–356 行复用预览。WireBlock 移动各 String，collect 不必然再分配。常见调用 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeSearchTools.kt:35` 默认 100，`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/CodeContextSearch.kt:36` 传 30。乘积不代表常态或峰值字节 |
| 3 分词 | `crates/kiyori_runtime_jni/src/anima.rs:20–25` 每次读取两个模型和提示。`crates/kiyori_core/src/anima.rs:21–28` 先校验，再交 Tokenizer::from_bytes，模型上限 16/8 MiB，提示 16 KiB。第 117 行校验本身已解析 Value | `apps/android/src/main/java/com/kiyori/platform/anima/AnimaTokenizerBridge.kt:11–28` 要求调用方 lease、摘要和范围，双端限制 512、ID 和有限权重。无当前 Nightmare 热路径证据，禁止常驻第二个模型缓存 |
| 4 记忆与请求 | `crates/kiyori_core/src/memory.rs:178–222` 图输入从整棵 Value 再建有序集合和向量。`crates/kiyori_core/src/assistant/responses_request.rs:216` plain 路径克隆源消息。编译大对象后的字符串还须通过 JNI 写出 | `crates/kiyori_core/src/memory.rs:16–67` 文档上限 200 万 UTF-16 单元，1800/160 滚动区间。Kotlin `apps/android/src/main/java/com/kiyori/platform/memory/KiyoriMemoryCore.kt:18–41` 按原文 substring、图版本 1。无必要替换分块、键排序或持久化 |

## 3. 制度性与根因诊断

1. 异常保障由各函数自行选择。相同 ABI 同时存在通用 jni_call、局部 catch、无捕获三个模式。release 的 unwind 配置与导出清单只能分别保证展开策略和符号存在，不能约束最后一步字符串分配、panic 载荷析构或二次编码。搜索注册表对 PoisonError 直接取内部值，流注册表明确拒绝，两条生命周期的错误语义也未统一说明。
2. 初始化被设计成永远成功，调用方拿到 bool、Option 或静态引用后没有表达规则构造失败的通路。静态正则和 glob 的不变量与运行期队列不变量混在同一种 expect 中。工具链包含 Clippy，但两个工作流的 Rust 验证段没有见到生产专用 lint 门禁，测试断言噪声容易遮盖新增生产调用。
3. 跨语言有三个独立事实需要对齐。声明与符号一致、成功 DTO 的必填字段严格解码、失败能被原调用方观察，前者不能保证后两者。用量的文字合同也已落后于共享实现和单测。大对象性能治理目前重点是单项限制和重复使用缓冲，对完整 JNI 往返的分配没有同等证据。
4. 下述 P1 是未封闭的原生失败路径及明确的映射缺口。无已发生事故、可达概率或设备损失的直接证据。其他项按不变量维护、协议质量和分配成本列为 P2。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F40-01 | P1 | `crates/kiyori_search_jni/src/lib.rs:23`、`crates/kiyori_runtime_jni/src/lib.rs:309` | 三个搜索生命周期导出及 HTTP 分类无捕获，新增可展开失败可能跨到非展开 ABI | 导出缺少统一保护 | 中 | 需兼容设计 |
| F40-02 | P1 | `crates/kiyori_search_jni/src/lib.rs:195`、`crates/kiyori_runtime_jni/src/anima.rs:29`、`crates/kiyori_runtime_jni/src/lib.rs:201` | 搜索错误重入带 expect 的编码器，搜索及分词写回在捕获外，异常尾部可能仅返默认值 | 错误出口自己还可失败 | 中 | 需兼容设计 |
| F40-03 | P2 | `crates/kiyori_core/src/assistant/model_profile.rs:97`、`crates/kiyori_core/src/assistant/responses_request.rs:21` | 九个固定正则构造依赖 expect，初始化失败会污染后续访问 | 缺可失败初始化契约 | 中 | 需兼容设计 |
| F40-04 | P2 | `crates/kiyori_search/src/lib.rs:227`、`crates/kiyori_search/src/lib.rs:354` | 两个固定排除构造和一个已证明队列条件使用 expect | 规则错误与算法不变量未分层 | 低 | 否 |
| F40-05 | P2 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearch.kt:53–73` | success=true 后缺 blocks 会产出空列表，坏元素可被跳过，数值有默认值 | 成功 DTO 的解码约束偏松 | 中 | 需兼容设计 |
| F40-06 | P2 | `docs/doc-src/contracts/android_rust_runtime_boundary.md:49–50`、`crates/kiyori_core/src/assistant/usage.rs:77–117` | 合同称保留最新未知扩展，实际按字段表重建，误导重放及内存验收 | 文档与测试漂移 | 低 | 需兼容设计 |
| F40-07 | P2 | `crates/kiyori_runtime_jni/src/committed.rs:129`、`crates/kiyori_search_jni/src/lib.rs:83` | 完整前缀快照与整批搜索输出引入可避免的中间容器和字符串 | 缺整包分配基线 | 高 | 需兼容设计 |
| F40-08 | P2 | `.github/workflows/pr-check.yml:483–501`、`.github/workflows/android-build.yml:215–228` | 现有定向 cargo test 未显式选两 JNI 包的本地测试，build 与宿主 Java 覆盖不同路径 | 测试目标和生产 lint 未分层 | 低 | 否 |

**F40-01 的实际边界。** `crates/kiyori_search_jni/src/lib.rs:17–55` 的 cancellations 用 PoisonError::into_inner，open 先插入再更新 last_id，cancel 和 close 原来允许 stale handle 无操作。没有看到锁中毒导致错误编号的实证。未来若在持锁操作中展开，不能假定中间状态可直接继续使用。HTTP 分类 `crates/kiyori_core/src/assistant/responses_execution.rs:19–34` 目前只有纯 match，独立看风险低。其 Kotlin 消费者 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIResponsesHttpFailurePolicy.kt:25–38` 将 2 分别解释为未知提交与过期，补保护时不能把内部失败转成重试授权。

**F40-02 的实际边界。** 首次 encode 本身在 catch 内，panic 后第 196 行使用同一个函数且不再受该 catch 保护。DTO 基础类型减少了今天返回编码错误的可能性，但失败处理依赖自己成功的结构仍然存在。Anima 的 null 未必代表异常丢失，JVM 通常已持有异常。需区分已有异常、无 pending 的 JNI Err、检查本身失败。通用 jni_call 虽已捕获写入，仍忽略 throw_new 的 Result，且错误分支未在原 catch 内。应在可恢复情形明确保留或建立 Java 异常，不能承诺 JVM 已无法建立异常时仍有可靠文本。

**F40-05 至 F40-08 的反证。** 当前 Rust WireResponse 无缺字段分支，成功空数组是合法零命中。`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearchTest.kt:14–24` 验证正常路径映射。用量 `crates/kiyori_core/src/assistant/usage.rs:407–411` 和第 537–550 行明确期望删除未知字段及 attribution。`crates/kiyori_core/src/assistant/responses.rs:140–144` 只在流合并后核 4 MiB，普通 `observeUsage` 受 JNI 16 MiB 约束，不能混为一谈。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/OpenAIUsageObservation.kt:14–21` 仅在解码完整后换快照。性能改造先验证热点，恢复操作 5 已避开重复全量回包。CI 已有四个实际 Java/JNI 入口夹具，缺项是两包内 4+1 个 Rust 测试在所查步骤未被选中，不能说全仓没有测试。

## 5. 分阶段打磨与重构方案

以下工单按文件独占。涉及同一文件的多条发现合并给一个 owner。独立提交与顺序列在同一行，全部属于后续方案。

### Phase 1（低风险快赢）

- **PR40-A，F40-08，构建维护者。** 独占 `.github/workflows/pr-check.yml`、`.github/workflows/android-build.yml`、`ci/test/test_pr_check.py`、`crates/kiyori_core/examples/anima_tokenize.rs`。两个流程增加 JNI 包测试及生产库分域 lint，工具示例用 Result 收集并保留每条原来的业务错误。先记录基线再逐项归零，CI 文本行为测试断言包选择和 host JNI 命令仍在。回滚可独立撤掉新增步骤，不取消旧测试。
- **PR40-B，F40-06，协议维护者。** 独占 `docs/doc-src/contracts/android_rust_runtime_boundary.md`、`crates/kiyori_core/src/assistant/usage.rs`、`tools/android/test/jni_runtime/com/kiyori/platform/ai/KiyoriResponsesCore.java`。先补 merge_response_usage 和实际 observeUsage 的对照断言，核对历史重放与 `docs/doc-src/contracts/ai_execution.md:194–197` 后，将正文的未知顶层及 details 字段改述为按当前白名单投影，保留已知嵌套计数对象，区分 4 MiB 流限制和普通 JNI 上限。只动测试区及文字。若历史消费者有其他依赖，冻结文字修订并单独走兼容审阅，不恢复无界元数据。
- **PR40-C，F40-04，搜索算法维护者。** 独占 `crates/kiyori_search/src/lib.rs`、`crates/kiyori_search/src/tests.rs`。令 exclude_globs 返回 `Result<&'static GlobSet, &'static str>`，LazyLock 内存储 Result，返回 as_ref 后映射错误。窗口按第 2.2 节处理。用固定规则、满窗、零窗、邻接匹配、排除同名普通文件等夹具守住输出。单独回滚算法提交，无需变更 JNI。
- **PR40-D，F40-05，文件工具维护者。** 独占 `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearch.kt`、`apps/android/src/test/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearchTest.kt`。抽出内部 `decodeSearchResult(output: String, target: CodeSearchTarget): NativeCodeSearchResult`。保留失败路径的展示路径替换，成功路径一次性验证整包、原始 JSON 类型、非负文件数、正行号及命中数、Int 可表达范围，拒绝字段缺失与跳过坏块。合法空结果照常返回。先比对兼容夹具，必要时单独撤销解码改动。

### Phase 2（核心治本）

- **PR40-E，F40-01/02/07，搜索 JNI 维护者。** 独占 `crates/kiyori_search_jni/src/lib.rs`、`tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java`。在库内写 `guard_search<T: Default>(env, action) -> T`，三项生命周期及两项搜索全覆盖。注册表锁中毒显式报错，过期信号仍幂等，编号永不复用。保留搜索内部 catch 以返回已有失败 JSON，encode 改 Result，panic 路径用预先逐字节验证的常量失败 JSON，无递归编码。将 new_string 和常规错误映射放在外层 catch 内。序列化自身失败走受保护的 Java 异常路径。仅在 V40-07 证实需要时，以借用块切片的 Serialize 适配直接写出既有 camelCase 字段，取消中间收集且不改变顺序、结果上限和错误文本。将性能改动与异常改动分提交，便于先撤销前者。
- **PR40-F，F40-01/02，协议 JNI 维护者。** 独占 `crates/kiyori_runtime_jni/src/lib.rs`、`crates/kiyori_runtime_jni/src/anima.rs`、`tools/android/test/jni_runtime/com/kiyori/platform/anima/AnimaTokenizerBridge.java`。扩展原有 jni_call 为带静态 panic 码的内部通用入口，HTTP 分类置于同一保护内，合法的 0/1/2 不变。Anima 保留自有错误及读写限额，成功写回也用 Result。一次 match 拆出正常、业务错误、panic，避免 unreachable!。不改变 committed.rs 调用签名。
- **E/F 共用验收规则，各自在独占文件实现。** 先查 pending，已有异常原样交还。无 pending 才尝试基于静态脱敏码 throw_new，检查返回值，禁止在失败后循环构造错误。异常检查本身失败时不再盲调 JNI。最后一层只做防二次展开的最小受保护处理并返回 ABI 要求的占位值，不能将占位解释为业务成功。对非标准 panic payload 的析构也纳入边界审阅，不记录载荷。分开验证并按各自 .so 与同版宿主成组撤回，不能混装。
- **PR40-G，F40-03，模型协议维护者。** 独占 `crates/kiyori_core/src/assistant/model_profile.rs`、`crates/kiyori_core/src/assistant/responses_request.rs`、`crates/kiyori_core/src/assistant/responses_request/tests.rs`、`crates/kiyori_core/src/assistant/request_compiler.rs`、`crates/kiyori_core/src/assistant/responses_features.rs`。每规则保留惰性，缓存 `Result<Regex, RuleInitError>`，内部访问器返回 `Result<&'static Regex, RuleInitError>`。逐层把 resolve、deepseek_output_limit、is_gpt6_constrained_family、metadata_ranges、strip_metadata_in_place 的失败传播到 compile、apply_json、resolve_responses_json。Option 的业务缺失仍在 Result 内层。内部错误与非法用户字段分离，边界维持旧初始化 panic 对外的 RESPONSES_JNI_PANIC 兼容码，已有合法输入的输出逐字节不变。同步测试调用端，不能让测试中的旧 bool 断言失效。整组撤回防止部分规则分叉。

### Phase 3（长尾清债）

- **PR40-H，F40-07，提交会话维护者。** 独占 `crates/kiyori_core/src/assistant/execution_projection.rs`、`crates/kiyori_runtime_jni/src/committed.rs`、`crates/kiyori_core/tests/responses_recovery.rs`。先测量再决定是否合入。可增加只借用已选投影的 `write_snapshot_json(&self, out: &mut String) -> Result<(), Error>` 或等价的借用序列化视图，将 0/3/4 的字段原序写入有界缓冲，消除中间 Value 树。保留原 snapshot 作测试对照，禁止二次业务状态、增量替换完整快照、改变序号或缩短回执确认链条。保持 5 空对象及原 JNI 限额、同锁写出。若无实测改善或字节不一致，撤回序列化提交，只留回归夹具。

## 6. 兼容性、风险与红线核对表

| 白名单与所有权 | 不可变化的约束 | 停止及回滚 |
| --- | --- | --- |
| 第 2.3 节 22 个 Java_*，两个 cdylib，`apps/android/src/compatibility/` 与 AIDL | com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、0.1.0 / 1 与自有库 0.1.0 原样保留。同步 searchJson、操作 3 和旧请求入口均有兼容价值 | 缺符号、描述符、ABI、16 KB 或旧宿主差异即撤回对应库及配套宿主 |
| Room writer、原工具账本 CAS、HTTP 与原权限 owner | `crates/kiyori_core/src/assistant/committed_responses.rs:224–252` 确认后才发布。`crates/kiyori_core/src/assistant/tool_invocation.rs:476–505` 只校验协调。禁止复投、伪造回执或把 EOF、取消、未知提交视作成功 | 写后回包失败关闭句柄，从已提交原事件重建，不回滚真实副作用，不重试 POST |
| 搜索、记忆、tokenizer 与平台 owner | 路径授权、Linux 映射和取消归 Kotlin，保留 .operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION、ObjectBox 版本、UID 备份、向量与历史格式。模型 lease 仍属调用方 | 路径、行号、UTF-16 区间、数值、摘要或代际偏差即停。无数据迁移，不清库，不以零结果掩盖失败 |
| 模块、离线与资料 | :reader 不反依赖 :app。:nightmare 保留原 MainActivity、HarnessViewModel、执行器和命名空间。:webtoapp:shell 独立。libraries/terminal 不混改。保留 Office、Ubuntu、FFmpeg、ONNX、Mihomo、`apps/android/libs/office-runtime-arm64`、local.properties 与 work/ 恢复证据 | 禁止删除或强制联网，禁止改历史、许可证及根 README 双语文件。无跨平台或业务迁移，越界变更不纳入工单 |

## 7. 防退化制度与自动化守卫设计

1. **生产与测试门禁分开。** `rust-toolchain.toml:2–5` 含 clippy，CI minimal 工具链还应显式确认组件可用。仅对 --lib --all-features --no-deps 检查 unwrap_used、expect_used、panic、unreachable。整改前按完整符号和原因冻结 13+2 处，拒绝新增，清零后升为 deny。不给整个 crate 设 allow。保留 `crates/kiyori_search_jni/src/lib.rs:158`、`crates/kiyori_search_jni/src/lib.rs:242` 的参数数目例外，不能为 lint 改 JNI 签名。
2. **双向清单。** 在 PR40-A 的 CI 测试对四个 Kotlin 类、Rust 导出、APK 符号清单做集合差与参数类型序列比对，允许多行声明和 private 修饰符。新符号必须同时带错误策略与夹具。对两个 unsafe 位置只准查 GetStringLength，新增原始解引用须提供 SAFETY、空值、作用域和释放审阅。文本只作初筛，最终由实际 Java 绑定和产物验收。
3. **捕获必须覆盖真实返回。** 逐入口核到最外层 guard，不能仅统计 catch_unwind 词频。只在 cfg(test) 内向纯 Rust 闭包注入读取、编码、写回、异常转换失败，断言不泄漏部分结果、失败分支不再次调用同一序列化器。复用 `crates/kiyori_runtime_jni/src/committed.rs:236–263` 的模拟输出失败，不要求制造真实 OOM。保留 `tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java:27–58` 的异步取消、关闭及过期编号和第 94–101 行空值/代理项断言。
4. **跨语言金样。** Java -Xcheck:jni 与 Kotlin 分别检验严格字符串、有效 NUL 和补充平面字符、状态码、JSON 必填与 null/缺失区别。回放逐帧对比确认前后 messageState、usage、工具候选与错误码。性能测试只记录类型、字节、次数和时长，禁止正文、路径、凭据或模型数据落日志。

## 8. 后续实测与 `verification_pending` 清单

以下均为未来获准环境的建议命令，本轮未执行。V40-02 至 V40-05 使用同一份 V40-02 生成的 Windows 宿主库。验证失败保留状态，禁止把宿主结果外推至设备。

| 编号 | 状态 | 关联 | 建议命令及条件 | 验收 |
| --- | --- | --- | --- | --- |
| V40-01 | verification_pending | F40-03/04/08 | `cargo +1.100.0 clippy --locked --workspace --all-features --lib --no-deps -- -D clippy::unwrap_used -D clippy::expect_used -D clippy::panic -D clippy::unreachable`，另跑 `cargo +1.100.0 test --locked --workspace --all-features` | 首轮区分词法基线与实际诊断，整改后生产目标无上述违规，四包和恢复集成测试均入列，含两 JNI 包原有五项用例 |
| V40-02 | verification_pending | F40-01/02/04 | `cargo +1.100.0 build --locked -p kiyori_search_jni -p kiyori_runtime_jni` 后 `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java target/debug/kiyori_search_jni.dll` | 两入口同形，错误无部分块，取消先于输入读取，陈旧编号无影响，非法代理项和空元素拒绝，无 JNI 警告 |
| V40-03 | verification_pending | F40-01/02/03/06 | `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/ai/KiyoriResponsesCore.java target/debug/kiyori_runtime_jni.dll` | HTTP 双表及原编译错误一致，NUL 和补充字符无损，已确认状态、未知扩展、缺失和零计数分别符合审阅后的合同，回执失败不发布 |
| V40-04 | verification_pending | F40-02 | `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/memory/KiyoriMemoryCore.java target/debug/kiyori_runtime_jni.dll` | 图 v1、区间、超限及非法文本结果稳定，Kotlin 子串可按偏移读取，无跨代理切分 |
| V40-05 | verification_pending | F40-02/07 | `java --enable-native-access=ALL-UNNAMED -Xcheck:jni tools/android/test/jni_runtime/com/kiyori/platform/anima/AnimaTokenizerBridge.java target/debug/kiyori_runtime_jni.dll`，另在已有受权模型 lease 下核对原夹具 | 原拒绝码、pending 优先、无异常裸 null 防线通过。有效模型另验 ID、权重、EOS 和峰值，缺模型保留待验 |
| V40-06 | verification_pending | F40-05/06 | `./gradlew.bat :app:testDebugUnitTest --tests "*NativeCodeSearchTest" --tests "*KiyoriNativeSearchTest" --tests "*KiyoriCommittedResponsesStreamTest" --tests "*KiyoriMemoryCoreTest" --no-daemon --console=plain` | 合法空包通过、缺字段及部分坏块整包失败，展示路径不泄漏宿主路径，已关闭会话无复用，快照提交顺序及内存图映射一致 |
| V40-07 | verification_pending | F40-07 | `cargo +1.100.0 test --locked --release -p kiyori_core --test responses_recovery`，同设备同数据分别采集基线与候选的 Android Studio Memory Profiler 原生分配及 `adb shell dumpsys meminfo com.kiyori` | 固定长流和搜索语料分别测量预热后至少五轮，比较峰值、分配次数、累计字节和尾耗时。输出字节、摘要、取消与重放完全一致，分配或峰值改善超出基线波动，耗时不退化才合入 |
| V40-08 | verification_pending | F40-01/02/08 | `./gradlew.bat :app:buildNativeRipgrep :app:buildNativeRuntime :app:assembleDebug --no-daemon --console=plain`，复核有效编译参数和目标 panic cfg，再按 `tools/android/README.md:92–98` 用 `.\.venv\Scripts\python.exe -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 <独立可信证书摘要> --report <新报告路径>` | 实际 release 原生库为 unwind，22 导出与四类绑定无差异，16 KB 和 APK 身份通过。ARM64 设备另验正常调用、取消、会话关闭和写后恢复，无终止、重复发布或静默回退 |

### 可核验源码摘录

#### F40-01 · openSearchCancellation 的句柄分配

`crates/kiyori_search_jni/src/lib.rs:27-32`

```rust
    let mut registry = cancellations();
    let Some(id) = registry.last_id.checked_add(1) else {
        return 0;
    };
    registry.active.insert(id, SearchCancellation::default());
    registry.last_id = id;
```

入口直接取注册表并分配句柄，编号耗尽已有零值分支。复核 23–34 行完整导出时要将显式溢出处理与可展开异常边界分别验收。

#### F40-01 · cancelSearch 的条件置位

`crates/kiyori_search_jni/src/lib.rs:42-44`

```rust
    if let Some(cancellation) = cancellations().active.get(&handle) {
        cancellation.cancel();
    }
```

找不到旧句柄时无操作。补齐导出保护后仍须保持这条幂等路径。

#### F40-01 · closeSearchCancellation 的移除次序

`crates/kiyori_search_jni/src/lib.rs:53-55`

```rust
    if let Some(cancellation) = cancellations().active.remove(&handle) {
        cancellation.cancel();
    }
```

此处先移除再取消，关闭与取消有不同副作用。验收重复关闭不会重新注册或取消其他搜索。

#### F40-01 · classifyHttpFailure 的提交分类

`crates/kiyori_runtime_jni/src/lib.rs:325-329`

```rust
        match classify_submission(status) {
            SubmissionAction::Fail => 0,
            SubmissionAction::RetryExplicitRejection => 1,
            SubmissionAction::SubmissionUnknown => 2,
        }
```

309–331 行的直接整数映射没有包入 jni_call。保护边界不得将提交未知转换为可重发，片段不证明当前分类会发生 panic。

#### F40-02 · search_json 的捕获后路径

`crates/kiyori_search_jni/src/lib.rs:195-199`

```rust
    .unwrap_or_else(|_| {
        encode(Err(
            "native search panicked; no partial result was returned".into(),
        ))
    });
```

捕获后的错误仍回到 encode。发生构造错误时应能单独终止，不再依赖同一失败点。

#### F40-02 · encode 的序列化假设

`crates/kiyori_search_jni/src/lib.rs:101-103`

```rust
    };
    // DTO 只有 String/整数/Vec；JSON 序列化没有自定义可失败分支。
    serde_json::to_string(&response).expect("search DTO is JSON serializable")
```

现有 DTO 限于简单字段，未确认普通输入能触发异常。若编码本身失败，错误通道须避免再次触发 expect。

#### F40-02 · nativeTokenize 的 JNI 字符串写回

`crates/kiyori_runtime_jni/src/anima.rs:28-32`

```rust
    match result {
        Ok(Ok(output)) => env
            .new_string(output)
            .map(|value| value.into_raw())
            .unwrap_or(std::ptr::null_mut()),
```

成功分支在上方捕获结束后创建 JVM 字符串。验收分开观察返回指针与已有 JVM 异常，不能把空指针解释为空分词。

#### F40-02 · jni_call 的异常尾部

`crates/kiyori_runtime_jni/src/lib.rs:207-209`

```rust
                let _ = env.throw_new("java/lang/IllegalStateException", message);
            }
            T::default()
```

已有待处理异常时须保留原异常。新建异常的结果被忽略，验收需覆盖失败后只留下默认返回值的条件。

#### F40-03 · URL 的 LazyLock 初始化

`crates/kiyori_core/src/assistant/model_profile.rs:95-98`

```rust
static URL: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"^([A-Za-z][A-Za-z0-9+.-]*)://([^/?#]*)([^?#]*)(\?[^#]*)?(#.*)?$")
        .expect("URL structure")
});
```

固定规则在首次使用时编译。应区分规则构造失败与输入未命中，普通网址不会改变这里的模式。

#### F40-03 · META_BOUNDARY 的固定模式

`crates/kiyori_core/src/assistant/responses_request.rs:19-22`

```rust
static META_BOUNDARY: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"(?s)<[Mm][Ee][Tt][Aa](?:>|[^A-Za-z0-9_>][^>]*>)|</[Mm][Ee][Tt][Aa]>")
        .expect("constant metadata regex")
});
```

请求清理同样依赖延迟初始化。初始化失败要停止构造请求，不能改用未经清理的正文。

#### F40-04 · exclude_globs 的两级构造

`crates/kiyori_search/src/lib.rs:225-230`

```rust
        for directory in EXCLUDED_DIRECTORIES {
            for pattern in [format!("{directory}/**"), format!("**/{directory}/**")] {
                builder.add(Glob::new(&pattern).expect("constant exclude glob"));
            }
        }
        builder.build().expect("constant exclude globset")
```

单个模式和整个集合各有一次构造断言。验收任一失败均保留原排除语义，拒绝启动缺项的搜索。

#### F40-04 · search_reader 的非空窗口

`crates/kiyori_search/src/lib.rs:350-355`

```rust
            let need_ring = context_lines > 0;
            if need_output || need_ring {
                // 窗口已满时复用淘汰行的容量。旧预览已在上方按序处理，可以安全覆盖。
                let mut preview = if need_ring && previous.len() == context_lines {
                    let (_, mut preview) = previous.pop_front().expect("context window is full");
                    preview.clear();
```

正窗口且长度已满时才弹出队首，这个前提排除了当前分支的空队列。保留旧缓冲复用并验证零窗口。

#### F40-05 · NativeCodeSearch.search 的 blocks 读取

`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/search/NativeCodeSearch.kt:58-62`

```kotlin
        val matches = buildList {
            val blocks = json.optJSONArray("blocks") ?: return@buildList
            for (index in 0 until blocks.length()) {
                val block = blocks.optJSONObject(index) ?: continue
                add(CodeSearchMatch(
```

上方 success 已经通过。缺少数组会返回空集合，坏元素被跳过，验收要区分合法零命中与结构损坏。

#### F40-06 · merge_fields 的字段表

`crates/kiyori_core/src/assistant/usage.rs:88-93`

```rust
fn merge_fields(previous: &Value, update: &Value) -> Value {
    let mut merged = serde_json::Map::new();
    for &key in COUNTS {
        if let Some(value) = latest(previous, update, key) {
            merged.insert(key.into(), value.clone());
        }
```

合并从空映射开始，先投影 COUNTS，后续 95–117 行再按 DETAILS 构造。对照 docs/doc-src/contracts/android_rust_runtime_boundary.md 第 49–50 行，未知顶层扩展没有按原描述保留。

#### F40-06 · cumulative_observation_is_pure_bounded_to_protocol_fields_and_rejects_bad_snapshots

`crates/kiyori_core/src/assistant/usage.rs:408-412`

```rust
        let previous = json!({"input_tokens":100,"input_tokens_details":{"cached_tokens":80}});
        let original = previous.clone();
        let update = json!({"input_tokens_details":{"cached_tokens":null,"ignored":"private"},"unknown":"private"});
        assert_eq!(merge_usage(&previous, &update), original);
        assert_eq!(previous, original);
```

现有测试明确期待带未知字段的更新仍等于原快照。此处是测试源码，尚无本轮运行证据。

#### F40-07 · apply_action 的 messageState 构造

`crates/kiyori_runtime_jni/src/committed.rs:127-132`

```rust
            let identity = stream.prepare(payload).map_err(|error| error.to_string())?;
            let mut value = identity_json(identity);
            value["messageState"] = stream
                .pending_projection()
                .map_err(|error| error.to_string())?
                .snapshot();
```

准备动作把候选投影快照并入返回对象。后续测量应固定相同前缀增长序列，验证确认前后的状态边界。

#### F40-07 · encode 的 WireBlock 物化

`crates/kiyori_search_jni/src/lib.rs:88-93`

```rust
                    first_match_line: block.first_match_line,
                    line_content: block.line_content,
                    match_context: block.match_context,
                    match_count: block.match_count,
                })
                .collect(),
```

成功结果在序列化前收集为容器。字段按值转移，不能据此推断每个字符串都发生深拷贝，峰值仍需实测。

#### F40-08 · pr-check 的 test 与 build 包选择

`.github/workflows/pr-check.yml:488-491`

```yaml
          cargo +1.100.0 test --locked -p kiyori_search -p kiyori_core --features kiyori_core/anima-tokenizer
          cargo +1.100.0 build --locked -p kiyori_search_jni -p kiyori_runtime_jni
          java --enable-native-access=ALL-UNNAMED -Xcheck:jni \
            tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java \
```

完整 Android 分支在此选择两个算法包测试，两个 JNI 包执行构建后进入 Java 校验。验收需独立确认 JNI 自身测试目标。

#### F40-08 · android-build 的 Verify shared Rust core and host JNI

`.github/workflows/android-build.yml:215-218`

```yaml
          cargo +1.100.0 test --locked -p kiyori_search -p kiyori_core --features kiyori_core/anima-tokenizer
          cargo +1.100.0 build --locked -p kiyori_search_jni -p kiyori_runtime_jni
          java --enable-native-access=ALL-UNNAMED -Xcheck:jni \
            tools/android/test/jni_search/com/kiyori/platform/search/KiyoriNativeSearch.java \
```

构建流水线也按两组包分工。核对两份工作流均显式覆盖所需测试，并保留宿主 Java 检查与构建。
