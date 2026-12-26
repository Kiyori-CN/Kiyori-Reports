---
id: "41"
wave: 9
title: "7 个 C/C++ 原生库、JNI 边界安全与 16 KB 对齐审计"
category: "Android 原生层与构建合规"
scope: ["libraries/dragonbones", "libraries/fbx", "libraries/llama", "libraries/mmd", "libraries/mnn", "libraries/quickjs", "libraries/shower", "tools/shell_identity_launcher", "tools/anima/android_generation_jni.cpp", "apps/android", "buildSrc", "tools/android"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-perf-startup-apk", "20261226-blueprint-e-perf-apk-security"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 4
verification_pending_items: 10
---

# 41 7 个 C/C++ 原生库、JNI 边界安全与 16 KB 对齐审计

## 1. 审计目标、范围、前置基线与扫描方法

优先修正两条能从代码直接追到的错误路径。llama 与 MNN 的流式回调异常可沿正常完成分支返回，宿主即便校验成功标志也无法辨别。DragonBones 的旧视图排队销毁后立即让出单实例名额，原生全局对象实际销毁晚于让出名额。两者均有局部保护，尚无本轮现场故障率。以下以运行稳定性、资源回收和原生交付一致性为目标，不增加业务能力。

导航 · [分母与逐库核对](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [实测](#8-后续实测与-verification_pending-清单)

- 基线取报告库 `work/full-audit-2026-12-26/00_MASTER_INDEX.md:5`，按 `work/full-audit-2026-12-26/00_PROGRESS_LEDGER.md:7–12` 执行。已读双方 AGENTS、产品 CONTEXT 的所有权、代际、兼容和原生构建约定。产品 `docs/doc-src/contracts/ai_execution.md:77–78、130–131、292–293` 约束脚本错误信封、模型能力、取消和生成结果。`docs/doc-src/contracts/accessibility_automation.md:80–81、114` 约束 Shower 会话与显示隔离。`docs/doc-src/dev-core/BUILDING.md:222–226、547–559` 和 `docs/doc-src/dev-core/android_validation.md:47` 约束上游来源、APK、ELF 与符号闭合。
- 既有报告库 `work/20261226-wave0-perf-apk/plan.md:21–26` 规定工单隔离和兼容边界，`work/20261226-blueprint-e-perf-apk/blueprint.md:24–30、56` 已列 aapt2、包体和 R8。`work/full-audit-2026-12-26/reports/26_apk_size_assets_native_and_ondemand_audit.md:60、71、107、166` 管输入、JAR 与生成物台账，`work/full-audit-2026-12-26/reports/27_r8_proguard_keep_rules_and_dead_deps.md:23、45–46` 管收缩与回调保名，`work/full-audit-2026-12-26/reports/40_rust_crates_safety_clippy_and_ffi_audit.md:49、179` 管 Rust 导出。这里新增 C++ 调用退出路径、可借用期、产物检查覆盖面。复用其证据，不重估瘦身、重开 aapt2 或复计 Rust JNI。
- 在 F 盘两库上只用 PowerShell、rg 读文本。按 `settings.gradle.kts:27–34、44–51` 映射目录，先列非忽略文件，筛 c、cc、cpp、cxx、h、hpp、hh、hxx、inl 和 Java/Kotlin，再逆查 Gradle、CMake 的目标、源清单和目标外桥接文件。按 `Java_`、`JNIEXPORT`、`external fun` 对齐类与方法，跟进 JNI 调用前后、异常出口、循环、线程附着、持有与销毁、Kotlin 消费者。上游下载内容、二进制内部、被忽略输入和子模块工作树未纳入源码分母。无构建、运行脚本、测试、设备、网络或二进制解析。completed 仅表示本篇静态复核完成。

## 2. 现状量化画像与热点分布

### 2.1 八个目录的统计

C 系列列含头文件，括号内为 cpp。K/J 是 kt 与 java 文件合计。桥列分别为本目录产品 JNI 实现 cpp 数、去编译分支后的 Java_* 数、Kotlin 声明数。后两列只计这些产品桥文件内 `->` 直接调用，借用限 GetStringChars、GetStringUTFChars 和 Get*ArrayElements 及对应 Release，异常列为 ExceptionCheck / ExceptionClear。

| 目录 | 全文件 | C 系列（cpp） | K/J | 桥 / 入口 / 声明 | 借 / 还 | 查 / 清 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `libraries/dragonbones` | 118 | 111（34） | 3 | 1 / 17 / 17 | 8 / 8 | 0 / 0 |
| `libraries/fbx` | 9 | 1（1） | 4 | 1 / 9 / 9 | 1 / 1 | 0 / 0 |
| `libraries/llama` | 8 | 1（1） | 3 | 1 / 13 / 12 | 1 / 1 | 2 / 2 |
| `libraries/mmd` | 77 | 38（19） | 4 | 2 / 21 / 21 | 2 / 2 | 0 / 0 |
| `libraries/mnn` | 21 | 4（4） | 10 | 3 / 49 / 49 | 29 / 30 | 3 / 3 |
| `libraries/quickjs` | 12 | 2（2） | 4 | 1 / 6 / 6 | 7 / 12 | 6 / 6 |
| `libraries/shower` | 18 | 0（0） | 14 | 0 / 0 / 0 | 0 / 0 | 0 / 0 |
| `tools/shell_identity_launcher` | 4 | 1（1） | 0 | 0 / 0 / 0 | 0 / 0 | 0 / 0 |
| 合计 | 267 | 158（62） | 42 | 9 / 115 / 114 | 48 / 54 | 11 / 11 |

- 9 文件文本 7,008 行，10 个含 JNIEXPORT 的 cpp 共 129 处。`libraries/llama/src/main/cpp/llama_jni_stub.cpp:197、368、653–667、1382` 有两组各 13 个入口，`libraries/llama/CMakeLists.txt:29` 置 OPERIT_HAS_LLAMA_CPP=1。`libraries/mnn/CMakeLists.txt:70–76` 排除不同包名的 `libraries/mnn/src/main/cpp/mnnportraitnative.cpp:18–23、55–75`，故为 129 − 13 − 1。该历史文件正常路径有 1 对借还，使用调用方长度与 21 通道、栈数组，若将来恢复需重审乘积、实际数组容量、分配和转换，不记为现行路径。QuickJS 的另一份 cpp 属于 `libraries/quickjs/src/test/cpp/CMakeLists.txt:20–28` 的宿主回归。
- 入口差额来自 `libraries/llama/src/main/cpp/llama_jni_stub.cpp:336、872` 的 nativeSetToolCallGrammar，`libraries/llama/src/main/java/com/ai/assistance/llama/LlamaNative.kt:64–81` 有 clear、parse 和 onToken，未见同名 set 声明。留作兼容核查，不能凭名称扫描增删协议。`libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxNative.kt:11–31` 为 @JvmStatic，`libraries/fbx/src/main/cpp/fbx_jni.cpp:897–915` 的第二参数写作未使用的 jobject。不可仅凭 C++ 形参别名推断 Java 描述符改变。以上均为源码对应关系，实际动态导出待验。
- 目录外增量不并入表。`libraries/mnn/anima.cmake:40–54` 并入 28 份 tools/anima cpp，`tools/anima/android_generation_jni.cpp:67–98、188–197` 另有 6 个入口，对应 `apps/android/src/main/java/com/kiyori/platform/anima/AnimaGenerationBridge.kt:14–23`。因而六个 wrapper 的自有及同编桥预期 121 个 Java_* 名称对应 120 个声明。`libraries/mnn/build.gradle.kts:62` 接入预编译 `libraries/mnn/src/main/jniLibs/arm64-v8a/libsherpa-mnn-jni.so`，宿主 `apps/android/src/main/java/com/k2fsa/sherpa/mnn/OnlineRecognizer.kt:126–146`、`apps/android/src/main/java/com/k2fsa/sherpa/mnn/OnlineStream.kt:28–35`、`apps/android/src/main/java/com/k2fsa/sherpa/mnn/Vad.kt:46–88` 分别有 9、3、11 项 external，另计 23 项。从 Kotlin 仅知加载和释放入口，无法断言内部注册方式、线程、借还、strip 或对齐。
- 借还差 6 处有明确分支解释。`libraries/mnn/src/main/cpp/mnnnetnative.cpp:348–359、390` 在矩阵长度失败和正常出口各归还一次。`libraries/quickjs/src/main/cpp/quickjs_jni.cpp:787–803、821–842` 的 2 个和 3 个字符串分别有失败、正常出口。这里未据此判重复释放，也未用计数证明异常路径闭合。9 文件可见 DeleteLocalRef 34 处、NewGlobalRef / DeleteGlobalRef 4 / 9 处、PushLocalFrame 0 处。附着 / 分离仅 MNN 3 / 4、QuickJS 1 / 1，MNN 音频分配失败有独立分离出口。无直接 Critical 借用命中。按词数无法推断引用表峰值。

### 2.2 逐库证据与现有保护

1. **MNN**。最大桥 `libraries/mnn/src/main/cpp/mnnllmnative.cpp:160–208`（1,392 行，21 入口）在历史循环清理 pair、role、content，两类引用也会释放，但连续查类、查方法、调用、字符串转换之间没有逐次中止。其余 19 / 9 入口来自 Net 与 Module。带上游版权头的 `libraries/mnn/src/main/cpp/mnnnetnative.cpp:1–7、58–86、122–130` 中两个名字循环只还 UTF 字符，第三个还删除 jname。`libraries/mnn/src/main/cpp/mnnmodulennative.cpp:31–40` 也逐项删引用。`libraries/mnn/src/main/cpp/mnnnetnative.cpp:27–37` 按数组实长把借用缓冲传给 createFromBuffer 后归还，需按固定上游版本确认其复制约定，不能假定借用在返回后仍有效。前两处只证明引用随当次列表增长，返回 VM 会释放，未测到溢出。`libraries/mnn/src/main/cpp/mnnllmnative.cpp:78–150、1330–1367` 的音频表有锁，复制 holder 后锁外调用，替换时删除旧全局引用，复制裸 jobject 没有延长引用生命。并行替换是否发生待验。`tools/anima/android_generation_jni.cpp:18–56、92–98、150–157、179–185` 有 shared_ptr、running、数组上限、Region 检查和首错保护，连续两次 GetMethodID 后才统一判断，observer 继续限原线程使用。
2. **llama**。`libraries/llama/src/main/cpp/llama_jni_stub.cpp:36–41、973–988、1153–1168、1335–1349`（1,382 行）对齐两组历史数组长度，逐项删除字符串，token 转 UTF-16 后删除局部引用，回调类是每次执行固定一份。GetStringUTFChars 返回值到 std::string 之间缺失败分支，提示字节转 int32_t 再加 8 需先验范围。回调就地执行，无自建工作线程附着逻辑。会话和终态另见 F41-01/02。
3. **FBX**。`libraries/fbx/src/main/cpp/fbx_jni.cpp:881–891、935–971、1001–1052`（1,053 行）在加载与几何失败分支删除 session，纹理索引、空内容、Java 数组分配有检查。两个 Region 写后立即返回，未继续普通 JNI 调用。需要防止长度窄化、C++ 异常越过边界、字符串获取失败被当作空动画。`libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt:87–88、406、512–521、729–733` 通过 GL 队列释放、清零并校验八浮点步幅，直接缓冲区字节乘法仍需预检。
4. **QuickJS**。`libraries/quickjs/src/main/cpp/quickjs_jni.cpp:256–263、289–332、582–644`（869 行）将宿主异常取出后转错误，局部引用正常清理，持有 JavaVM 和 host 全局引用。析构仅在 GetEnv 成功时删除。正常回调路径末尾按 attached 分离。需要仅在 JNI_EDETACHED 时附着，并保障 C++ 异常路径和字符串失败也终结。`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt:13–42、136–139` 明确脚本结果为非空信封，HostBridge.onCall 可空，二者不可混同。
5. **DragonBones**。`libraries/dragonbones/cpp/JniBridge.cpp:318–343、530–547、554–570`（683 行）三段数组均按长度复制，按 JNI_ABORT 还，两个文本缓冲补终止符后才判 empty，不能据此确认原文有数据。动画名称逐项删局部引用，但分配和 SetObjectArrayElement 失败未逐项中断。`libraries/dragonbones/cpp/dragonBones/parser/JSONDataParser.cpp:2007–2014、2038–2039` 消费终止字符串，保留终止符并在复制前检查真实长度。`libraries/dragonbones/src/main/java/com/dragonbones/JniBridge.kt:10–35` 保持原有静态接口与可空数组。
6. **MMD**。`libraries/mmd/src/main/cpp/android/MmdInspectorBridge.cpp:44–70、329–341、392–402` 输出固定 8 / 6 项，`libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdInspector.kt:34–35、47–48、72–73` 校验下限。`libraries/mmd/src/main/cpp/android/MmdRendererBridge.cpp:17–31、60–70、95–107、132–137` 由 unique_ptr 管 Viewer，锁管错误文本。`libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdGlSurfaceView.kt:44–97、225–242` 队列串行、销毁清零、传 appContext.assets，`libraries/mmd/src/main/cpp/android/AndroidAssetSupport.cpp:10–11、28–35` 只借用 AAssetManager 指针。FBX 与 MMD 均无按元素创建 Java 对象的回调循环或跨线程复用 JNIEnv 的直接证据。
7. **Shower 与 launcher**。`libraries/shower/build.gradle.kts:7–25` 为 :showerclient 开 AIDL。`libraries/shower/src/main/java/com/ai/assistance/showerclient/ui/ShowerNativeMirrorView.kt:36–57、73–84` 按 epoch 绑定 Surface，销毁时取消任务并请求 detach。`libraries/shower/src/main/java/com/ai/assistance/showerclient/ShowerServerManager.kt:25–26、162` 接入 `libraries/shower/src/main/assets/shower-server.jar`。目录内无 CMake 和 JNI，未展开 JAR，不能推断其内部原生内容。`tools/shell_identity_launcher/native-lib.cpp:18–59、62–74、153–159、182–192` 为独立 main，按系统页大小留终止位，正常及失败出口释放缓冲和文件描述符，保留身份校验与非零退出。建议在 sysconf 有符号值转容量前确认有效并保留错误，未发现需要添加 JNI 接口的理由。

### 2.3 构建合同与成品分界

`gradle.properties:37–38` 声明 NDK 30.0.16248370、CMake 4.5.1。8 份 CMakeLists 含 1 份宿主测试，7 个 Android 入口共 9 处 max-page-size=16384，含 MNN 的条件目标。六个带原生编译的库均限定 arm64-v8a，五个 Gradle 入口显式传 flexible page sizes。该计数只证实配置存在。

| 模块、来源与目标 | Gradle / CMake 证据 | 编译、链接及验收分界 |
| --- | --- | --- |
| DragonBones 本地 69 份 dragonBones、35 份 rapidjson、1 份 thirdParty、4 份 opengl、2 份桥文件 | `libraries/dragonbones/build.gradle.kts:11–24、46–48`，`libraries/dragonbones/CMakeLists.txt:6–23、45` | GLOB 编入引擎及 OpenGL 到 dragonbones_native，显式 flexible 与页参数。目录数含头文件，不能推为编译单元数 |
| FBX 适配层与外取 ufbx.c | `libraries/fbx/build.gradle.kts:19–28、41–43`，`libraries/fbx/CMakeLists.txt:7–21、44` | 默认修订 5955c5c0，FbxWrapper，C++17、c++_static、flexible、页参数 |
| llama.cpp 与适配层 | `libraries/llama/build.gradle.kts:19–29、42–44`，`libraries/llama/CMakeLists.txt:7–29、35–44` | 固定修订 885c5bbe，LlamaWrapper 链接 llama、llama-common。C++17、c++_static、关闭模拟 TLS、flexible。只有 wrapper 显式页参数，实际 ggml 等依赖按最终构建图核对 |
| MMD 本地 android 4 份、Saba 34 份与外取 Saba、Bullet | `libraries/mmd/build.gradle.kts:19–28、41–43`，`libraries/mmd/CMakeLists.txt:7–17、27–44、45–82、108` | 默认 Saba 29b8efa8，Bullet 63c4d67e。关闭默认共享库，MmdWrapper 单配页参数。C++17、c++_static、关闭模拟 TLS、flexible |
| MNN、KleidiAI、Anima、本机预编译输入 | `libraries/mnn/build.gradle.kts:22–36、62、77–79`，`libraries/mnn/CMakeLists.txt:7–23、63–76、90–95、118–124`，`libraries/mnn/anima.cmake:32–54` | MNN ea44a3eb、KleidiAI v1.16.0，C++17、c++_static、关闭模拟 TLS、flexible，启用共享构建。MNNWrapper、MNN 及存在时的 llm 各配页参数。Anima 源单独 -O2、-fno-fast-math、-ffp-contract=off。预编译 Sherpa 不继承 |
| QuickJS 适配层与外取引擎 | `libraries/quickjs/build.gradle.kts:10–22、36–38`，`libraries/quickjs/src/main/cpp/CMakeLists.txt:8–38、43–63、71–87` | 28335104，quickjsjni 共编五份 C 文件，生成头强制包含。C11/C++17、NDEBUG、-O3、-fwrapv、-funsigned-char 也配置给 Debug。无显式 Gradle flexible，已有链接页参数，不能据此判失败 |
| Shower、shell launcher | `tools/shell_identity_launcher/CMakeLists.txt:15–27`，`apps/android/build.gradle.kts:1313–1328、1387–1389`，`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildShellIdentityLauncherTask.kt:114–122` | Shower 不参与本地 CMake。launcher 独立 CMake 和产品 Gradle 两路均配 -O2、禁异常/RTTI、页参数及 --strip-all，正式路径直接编译 PIE 进 assets |

除上述 QuickJS、Anima、launcher，未在此组本地目标配置看到明确 -O 级别。六库本地目标未见统一 -fvisibility=hidden、VISIBILITY_PRESET 或显式链接 strip。上游私有选项、NDK 选项和 AGP 实际剥离状态待查。`apps/android/build.gradle.kts:639–654、1071` 的 useLegacyPackaging=true、受保护 keepDebugSymbols 与单一 libc++_shared.so 检查并存。静态 STL 不计为额外共享库供应者。ZIP 检查按最终条目压缩方法区分，压缩后解包加载的库仍须满足 ELF 页合同。

## 3. 制度性与根因诊断

| 根因 | 已具备的机制 | 缺少的约束 |
| --- | --- | --- |
| 原生把完成、用户停流、回调出错压成同一布尔值 | `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ProviderGenerationTerminalPolicy.kt:7–9` 先判取消、再判失败 | 生成内部要留首个失败原因，退出时由原有 Boolean 或异常通道唯一结算。清异常必须有错误接收方 |
| 验证句柄时刻与使用终点分离 | MNN 已有 activeCalls，QuickJS 已有单线程执行器，GL 已有 queueEvent | 检查后必须持有至最后一次访问。关闭先停止接受、请求中断，再排空和一次销毁，回调重入不能等待自身 |
| 桥接层把 Java 元素数当作原生容量，复制完成后才交接资源 | MNN 部分输出比较 elementSize，MMD 摘要固定长度，Anima 有上限和 Region 检查 | 两侧同时核对类型、元素数、字节数、步长、可写性。借用需作用域归还，转移所有权需在输出完整发布后生效 |
| 构建目标、APK 条目与运行时契约分开维护 | `tools/android/audit_android.py:221–246、409–440、485` 已验 ELF、C++ 闭合、特定 JNI 和 ZIP | 为独立 executable、预编译、六个 wrapper 区分证据，显式保存预期导出、动态依赖和签后条目身份。防止把构建选项当作成品验收 |

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F41-01` | P1 | `libraries/llama/src/main/cpp/llama_jni_stub.cpp:1335–1349、1379`，`libraries/mnn/src/main/cpp/mnnllmnative.cpp:680–693、807、915–928、1042` | token 回调异常与普通停止共用成功出口，可能把部分输出记为完成 | 终态丢失 | 高 | 需兼容设计 |
| `F41-02` | P1 | `libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt:67–79、176–186`，`libraries/llama/src/main/cpp/llama_jni_stub.cpp:788–812` | 取指针后退出锁，释放没有等待已进入的调用 | 会话借用期 | 高 | 需兼容设计 |
| `F41-03` | P1 | `libraries/quickjs/src/main/cpp/quickjs_jni.cpp:765–770、787–803、821–842`，`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt:115–133` | 输入获取失败后可能继续普通 JNI，关闭也未覆盖全部在途执行 | 首错传播与 VM 生命周期 | 高 | 需兼容设计 |
| `F41-04` | P1 | `libraries/mnn/src/main/cpp/mnnnetnative.cpp:215–240、345–392、402–449`，`libraries/mnn/src/main/cpp/mnnmodulennative.cpp:240–250、272–282` | 输入容量和锁图结果未形成双向检查，写映射为空也能返回成功 | 缓冲区与状态合同 | 中 | 需兼容设计 |
| `F41-05` | P1 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:41–56、179–187`，`libraries/dragonbones/cpp/JniBridge.cpp:63–69、366–372` | 排队销毁与单实例登记释放分离，旧操作可能影响新代际 | GL 所有权 | 高 | 需兼容设计 |
| `F41-06` | P2 | `libraries/mnn/src/main/cpp/mnnnetnative.cpp:58–86、112–158`，`libraries/mnn/src/main/cpp/mnnmodulennative.cpp:157–184` | 局部引用、回调输出副本与 VARP 的失败回收责任不完整 | 循环与交接 | 中 | 需兼容设计 |
| `F41-07` | P2 | `libraries/fbx/src/main/cpp/fbx_jni.cpp:881–891、1001–1017`，`libraries/mmd/src/main/cpp/android/MmdRendererBridge.cpp:60–70、239–251` | 获取失败与合法空值同形，预览可在失败后继续更新 | 可空语义 | 中 | 需兼容设计 |
| `F41-08` | P2 | `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildShellIdentityLauncherTask.kt:164–187`，`tools/android/audit_android.py:416–422` | launcher 任务只核 LOAD 对齐下限，签后 lib 扫描未覆盖 asset | 16 KB 验收范围 | 中 | 需兼容设计 |
| `F41-09` | P2 | `tools/android/audit_android.py:46–51、308–313、433–440`，`libraries/llama/src/main/cpp/llama_jni_stub.cpp:872` | 缺六库完整导出与剥离前后比较依据，整体收紧可见性会触及受检 C++ 符号 | 构建与 ABI 治理 | 中 | 需兼容设计 |

### 4.1 优先整改的证据与反证

- **F41-01**。llama 的 jdelta 失败分支 clear 之后继续，CallBooleanMethod 抛错则 clear、break，最终 JNI_TRUE。MNN 两套 CallbackStream 同时用 shouldStop 表示结束标记、消费者停止和异常，`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt:237–249、259–271` 还把 Exception 记录后折成 false。`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmNative.kt:199–214` 规定 false 仅要求停止，不能把全部 false 强制判为异常。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/LlamaProvider.kt:274–303` 与 `apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/MNNProvider.kt:708–739` 都在成功校验后处理缓冲，取消有独立标志。现有检查应保留。风险限未被标记取消且失败原因丢失的调用，未断言发生工具误执行。
- **F41-02**。`libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt:60–64、89–95、152–172` 对 countTokens 与 cancel 持锁，对模板、采样与生成只复制地址。`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/LlamaProvider.kt:78–89、363–367` 的 sessionLock 保护 session 引用，未覆盖 275 行同步生成。原生销毁会依次释放 sampler、ctx、model 和对象本身。与 `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt:94–116、394–422` 的 finally 计数及等待对照，缺的是在途借用。尚无并发时序证据，不把所有释放判为错误。
- **F41-03**。`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/KiyoriQuickJsEngine.kt:21–29、42–63、75–85、118–121` 已单线程执行，关闭先中断并排队清定时器，显著缩小重叠窗口。清理放在 runCatching 后仍直接 close，`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt:65–81、96–99` 只在调用前检查 closed。`libraries/quickjs/src/main/cpp/quickjs_jni.cpp:337、361、471、733–734、770` 的锁只保护 VM 方法。另有独立的确定性契约缺口，前一次 GetStringUTFChars 失败挂起异常时，当前代码仍尝试下一次获取及构造 Java 错误字符串。
- **F41-04**。`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNNetInstance.kt:101–118、140–169` 和 `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNModule.kt:101–113` 直接转交数组。`libraries/mnn/src/main/cpp/mnnnetnative.cpp:263–284、329–342` 对读取大小有保护，写入未对称使用 elementSize。`libraries/mnn/src/main/cpp/mnnmodulennative.cpp:299–319` 读取查 info 和映射，写入只按 dataSize，空映射跳过复制后仍返回真。`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNImageProcess.kt:60–61、105–121、133–146` 默认四元素归一化数组、构造九元矩阵，但配置可改。Bitmap 路径只接受两种格式，未按 getInfo、lockPixels、convert 结果逐步决定后续动作，传递的 stride 为 0。范围内未找到宿主 main 对 MNNNetInstance、MNNImageProcess 或 MNNModule. 的直接使用。列 P1 依据是仍参与产品编译的公开原生边界缺少写入前置条件，实际调用频率和现场影响未知。
- **F41-05**。`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:50–56、81、154–156、179–187` 有单视图弱引用守卫，load 与 destroy 进 GL 队列，构造期 init 和清弱引用在队列外。`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesController.kt:57–59、91–94` 更换时会销毁旧视图。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/control/DragonBonesAvatarController.kt:75–88` 直接读动画时长，原生 `libraries/dragonbones/cpp/JniBridge.cpp:554–570` 读同一 armature。getInstance 还会按需创建，销毁和纯查询不应隐式重建。是否实际重叠要看排队和视图重建时序。

### 4.2 长尾的判定限度

F41-06 的 `libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNNetInstance.kt:190–193、200–226、252–265` 按 names.size 分配输出，对常规等长调用有保护。原生长度不足只报错，回调 new 的 host Tensor 与解释器借出的 Tensor 被同类型包装，未见副本专用释放。Session 释放清零不会更新存量 Tensor 的地址。`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNModule.kt:135–151、192–202` 在 Variable 创建后能释放，C++ new VARP 到发布成功之间还需临时所有权。F41-07 中 `libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdNative.kt:41–48` 允许显式清空路径/动画，必须保留。F41-08/09 仅判检查覆盖差距。`tools/shell_identity_launcher/CMakeLists.txt:15` 目标名为 kiyori_shell_exec，`tools/shell_identity_launcher/build_android.bat:28、57–65` 手工入口固定另一套 CMake 路径且查找 operit_shell_exec，`tools/shell_identity_launcher/push_android.bat:56` 同名消费。未见 OUTPUT_NAME 映射。产品 Gradle 明设 operit_shell_exec，不据此判正式包缺件。

## 5. 分阶段打磨与重构方案

下表是后续独占写集。标“新增”的文件均为提议，未创建。其他引用一律只读。独立回滚每个 PR，跨项依赖按编号说明串行集成。首轮不改发布参数、不改 native 方法、JNI 参数类型、返回类型或类名。

### Phase 1（低风险快赢）

| 工单与发现 | 独占文件 | 实施与可验收益 |
| --- | --- | --- |
| A 原生资源约束，供 F41-01/03–07 共用 | 新增 `libraries/native_support/include/kiyori/scoped_jni.hpp`、`libraries/native_support/test/scoped_jni_test.cpp`、`libraries/native_support/test/CMakeLists.txt` | 纯头文件，无全局可变状态，由后续桥文件显式相对包含。定义不可复制 ScopedUtf、LocalRef<T>、ScopedElements<T,Mode>、AttachedEnv，区分未获取与已持有，析构 noexcept。只读用 JNI_ABORT，可写只在确认为输出后结束写入，避免把 JNI_ABORT 当作对直接内存的回滚。先提交失败分支与成功一次归还的宿主假对象测试 |
| B 成品审计，F41-08/09 | `tools/android/audit_android.py`，新增 `tools/android/test/test_cpp_delivery.py`、`tools/android/test/cpp_jni_contract.json` | 抽出可复用只读 ELF 头与 LOAD 检查，签后遍历原生库及明确列出的 launcher asset。记录每项 APK 路径、压缩方法、ABI、LOAD、所需动态符号、导出差异。保留现有签名及模式校验。新增源声明和回调契约清单先观察，再以核准成品设门禁 |
| C 手工与正式 launcher 一致性，F41-08 | `tools/shell_identity_launcher/CMakeLists.txt`、`tools/shell_identity_launcher/build_android.bat`、`tools/shell_identity_launcher/native-lib.cpp`、`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildShellIdentityLauncherTask.kt`，新增 `buildSrc/src/test/kotlin/com/kiyori/buildlogic/tasks/ShellLauncherElfTest.kt` | 保留 CMake 目标 kiyori_shell_exec，显式 OUTPUT_NAME operit_shell_exec，手工入口读取现有版本属性。补 sysconf 返回检查和 LOAD 表范围、幂次、同余判定。共享任务也用于 `apps/android/build.gradle.kts:1341–1349` 的另一 launcher，测试隔离两条输出路径，不改变身份、参数、分发或权限 |

### Phase 2（核心治本）

| 工单与发现 | 独占文件 | 目标接口与实施顺序 |
| --- | --- | --- |
| D llama，F41-01/02 | `libraries/llama/src/main/cpp/llama_jni_stub.cpp`、`libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt`、`apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/LlamaProvider.kt` | 依赖 A。Session 私有 withActiveCall，锁内验证与计数，finally 归还。生成、采样、模板与模型访问按原会话互斥，cancel 独立且只借活句柄。release 标 closing，拒绝新工作，取消后由最后一个在途调用或空闲关闭者原子取走并一次释放。Provider 锁内摘除引用，锁外释放，回调重入不自等。原生分开正常停、取消、分配失败和回调异常，异常挂起则清理后立即返回，让原异常传回。提示大小检查后再转换 |
| E MNN 流与音频，F41-01/06 | `libraries/mnn/src/main/cpp/mnnllmnative.cpp`、`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNLlmSession.kt` | 依赖 A。两个生成分支共用内部 dispatchToken 和 StreamExit，先检测结尾与普通停流，独立记录首错。Kotlin 回调异常保存到本次调用，返回停止并在 JNI 返回后重抛原异常，取消类型不转换。移除打印 Throwable 全文的路径。用附着守卫处理 GetEnv，分离前完成线程本地清理。音频替换先准备新引用，锁内切换并让读取者以 NewLocalRef 持有旧对象，锁外回调。回调退场后回收旧引用，release 或回调重入不得互等 |
| F QuickJS，F41-03 | `libraries/quickjs/src/main/cpp/quickjs_jni.cpp`、`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt`、`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/KiyoriQuickJsEngine.kt` | 依赖 A。runtime.withOpenHandle 覆盖 eval、call、jobs 至实际返回，Engine 关闭先拒接新任务、可独立中断，再让 VM 所在线程排空并一次 destroy，不能在执行器内部 submit 后等待自己。清定时器失败仍在 finally 做回收并显式报告首错。ScopedUtf 顺序获取即检，挂起时不再创建信封。脚本异常保留原有信封，HostBridge 返回 null 与获取失败分离。host 全局引用在已附着线程删除 |
| G MNN 张量，F41-04/06 | `libraries/mnn/src/main/cpp/mnnnetnative.cpp`、`libraries/mnn/src/main/cpp/mnnmodulennative.cpp`、`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNNetInstance.kt`、`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNModule.kt`、`libraries/mnn/src/main/java/com/ai/assistance/mnn/MNNImageProcess.kt` | 依赖 A。checkedElements 与 checkedImageLayout 先比较类型、布局、容量、步长、乘积，再借用。保留读取传 null 查询长度语义。模型缓冲若由解释器长期借用，改由原 Net owner 持有副本至销毁，若已内部复制则不再复刻。输入按完整张量合同检查，确需部分填充须先有既存调用证据。空映射或转换错误返回原失败通道，void 写入以可诊断异常结束。Bitmap 仅成功锁定才构造释放守卫。Session 关闭后拒绝借出旧 Tensor，reshape 后使三类缓存失效，检查原生复制结果。名字逐项 RAII，输出副本由所属 session 统一持有并在释放时清理，禁止删除解释器借出的 Tensor。VARP 先用 unique_ptr 暂持，SetLongArrayRegion 成功才交给 Variable，失败全部归还 |
| H DragonBones，F41-05 | `libraries/dragonbones/cpp/JniBridge.cpp`、`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt`、`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesController.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/control/DragonBonesAvatarController.kt` | 依赖 A。保留单视图，视图持有创建代次，init、装载、绘制、销毁串行，旧代销毁确认后才交接，GL 上下文已消失时明确结束代次并按资源类型清理。查询只借用仍有效对象，销毁与只读查询不调用创建式 getInstance。同步时长查询与销毁共用短锁，避免主线程等待 GL。临时缓冲逐一验长、复制、加终止符，整体成功后再替换，失败通知原 owner，不把旧模型标为新模型 |

### Phase 3（长尾清债）

| 工单与发现 | 独占文件 | 实施与收益 |
| --- | --- | --- |
| I 预览，F41-07 | `libraries/fbx/src/main/cpp/fbx_jni.cpp`、`libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt`、`libraries/mmd/src/main/cpp/android/MmdInspectorBridge.cpp`、`libraries/mmd/src/main/cpp/android/MmdRendererBridge.cpp` | 依赖 A。readOptionalString 用结果状态区分显式无值、有效值和转换失败。失败即退，保持原异常。FBX 用 unique_ptr 托管创建中对象，长度先验 jsize 和 Kotlin 字节数上限，成功才交接。MMD 确认资产管理器获取成功后才更新，保留 appContext 和 GL 队列所有权。固定摘要顺序不变 |
| J 共编边界，F41-06/09 | `tools/anima/android_generation_jni.cpp` | 使用既有 failure 语义，分步检查 observerClass 和两个 method ID，若已有异常，不二次 FindClass 或继续回调。审查输出大小到 jsize 的转换，保留共享任务、取消及三项 C++ 动态导出 |
| K 集成验证，F41-01–09 | 新增 `apps/android/src/androidTest/java/com/kiyori/platform/CppBridgeContractTest.kt`、`apps/android/src/test/java/com/kiyori/platform/CppTerminalContractTest.kt` | 串行合并 D–J 后接线。先锁定本地终态和清理断言，再跑第 8 章的设备与实包矩阵。新增 CI 入口由 44 统一接线，本工单不写共享 workflow、根 Gradle 或规则文件 |

优化参数的变动另设前提。B 拿到实际导出/依赖、未剥离调试旁件和可复现时延基线后，才可在单一自有 wrapper 试验目标私有可见性。优先比较 FBX 的受控构建，保留 JNIEXPORT 和跨 DSO 必需符号。无实证收益或符号差异未解释则维持原配置。不得批量覆盖上游、Anima、预编译或受保护的 PIE。

## 6. 兼容性、风险与红线核对表

| 白名单与合同 | 保留与回滚 |
| --- | --- |
| `com.kiyori`、`com.ai.assistance.operit`、`com.ai.assistance.operit.terminal`，自有 APK 0.1.0 / 1、自有库 0.1.0 | 保持原生 Android、签名、版本、类名、`apps/android/src/compatibility/`、AIDL、JNI 描述符、native 协议、onToken、onAudioData、onCall 和 observer 回调。含 nativeSetToolCallGrammar 与六项 Anima JNI。任一 ABI、回调或异常投影变化，整组撤回对应桥与 Kotlin 改动 |
| 唯一 owner 与进程 | 只在原 Session、运行时和 GL 视图内维护在途借用，不另设模型、屏幕或任务真相。Shower 保留 `IShowerSession` 事务、epoch 和原有显式预览处理，断开时不转主屏。`:reader` 不反依赖 `:app`，`:nightmare` 原版 MainActivity、HarnessViewModel、执行器和命名空间不变。`:webtoapp:shell` 独立，`libraries/terminal` 仅父仓引用。出现重复完成、跨代操作、等待未退出或线程错位即回滚对应整单 |
| 固定输入、动态符号、离线能力 | `assets/operit_shell_exec`、`libraries/shower/src/main/assets/shower-server.jar`、`libraries/mnn/src/main/jniLibs/arm64-v8a/libsherpa-mnn-jni.so`、`apps/android/libs/office-runtime-arm64`、`local.properties`、`work/`、Office / Ubuntu / FFmpeg / ONNX / Mihomo、原有模板、上游源锁和许可证保留。保留单一共享 C++ 供应者及 keepDebugSymbols 白名单。若原生导入不闭合、证据散列不符或页验收失败，阻止交付并恢复前一核准构建输入，重建重验，禁止修补签后字节 |
| 持久化、历史与文档 | 不动 ObjectBox 版本、UID 备份、持久格式、恢复记录、偏好、历史路由、`.operit/config.json`、`BuildConfig.OPERIT_MARKET_COMPAT_VERSION`、`docs/TODO/history/` 与许可语义。无数据迁移。根 `README.md` 和 `README.en.md` 默认不改，例外先做五项说明和双语复核。回滚保留所有审计与现场证据，不清用户数据或静默换用其他引擎 |

## 7. 防退化制度与自动化守卫设计

1. **先保留首错，再决定归属。** 在现有编译数据库上为自有 JNI 桥设计 Clang 控制流规则。每个可能失败的 FindClass、GetMethodID、New*、Get*Elements、Call*Method、Region 指令到下一次普通 JNI 或业务副作用前，必须证明成功或立即退出。返回 VM 前的最后一次写入可直接传播异常。挂起时只执行规范允许的清理，禁止再次分配、回调或覆盖原异常。只有协议明确需要转换时才取出 Throwable、清除并投递到同一调用的显式错误通道。附着工作线程先记录失败并让调用线程观察，严禁在分离时丢弃错误或记录原始敏感文本。
2. **借还按路径建账。** 每次成功获取绑定原数组、地址、释放模式及所属线程，验证每条退出边恰好归还一次，含异常展开。Get*Region 无配对归还。局部引用按循环迭代检查 DeleteLocalRef 或等效 RAII，函数级常量引用按 VM 返回清理。全局引用必须覆盖注册、替换、失败、关闭和在途读者。每线程只用自己的 JNIEnv，只分离本次附着的线程。跨 JNI 导出处理 C++ 异常时优先让资源析构，保留已有 Java 异常，无挂起异常才走原失败约定。纯 C++ 失败只传脱敏原因。
3. **长度与生命周期联测。** JVM 夹具记录进入、关闭、取消、退出、一次释放、发布顺序，约束 closing 后无新借用、active 大于零不销毁、重入不自等。输入/输出分别验证空值合法性、实际容量、步长、类型、jsize 转换和乘法上限。通过假对象测试正常、取消、分配失败和回调异常，验证没有成功误报。JNI 层保留独立校验，不依赖 Kotlin 已经构造好数组。
4. **导出与页面分开判。** B 的清单按 ABI、目标、class、静态性、方法、描述符、源修订、动态或静态注册方式关联。构建后从字节码提取描述符并比较最终导出和回调，复用 27 的 R8 结果。`tools/android/audit_android.py:258–277、308–313` 只计真实可见的动态定义，必须保留 generateHaremHighResolutionImage、refineHaremTiledFlow、decodeHaremTiles 三项的唯一匹配。分别记录构建命令的有效优化级别、可见性、strip 前后 .dynsym/.symtab/.debug_*、Build ID 与受保护字节。没有可见性参数命中不等同导出过多。
5. **打包检查不可互代。** 对最终 arm64-v8a 每个 .so、按路径识别的独立原生资产检查 ELF64、机器类型、程序头在界内、至少一个 PT_LOAD、p_filesz ≤ p_memsz、文件范围有效、p_align 为不小于 0x4000 的二次幂、虚拟地址与文件偏移按 16 KB 同余，并核对其自身声明对齐。ZIP 对可直接映射的未压缩 .so 核对数据起点和 zipalign，压缩条目记录解包路径。launcher 作为提取后执行的资产比较解压字节与生成物，不把它强制冒充可 mmap 的 .so。每一项保留来源、签名、校验版本与失败原因，不再以单一 allElf16KB 覆盖未检查对象。

## 8. 后续实测与 `verification_pending` 清单

以下命令均未执行。仅在获准的完整开发环境串行运行，先准备受管工具链、固定输入、离线样例和可信证书。A、B、C、K 所列新增测试须先落地。设备类和方法名均为提案。`<APK>`、`<ELF>` 等由对应变体的实际路径替换，记录退出码、构建身份及脱敏计数，不覆盖历史旁件。

| 单元 | 状态 | 关联 | 建议命令与现场 | 验收判据 |
| --- | --- | --- | --- | --- |
| V41-01 | verification_pending | F41-01/02 | `.\gradlew.bat :app:testDebugUnitTest --tests "*CppTerminalContractTest" --no-daemon --console=plain`，随后 `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#streamTerminal` | llama、MNN 文本及结构化流区分正常结束、普通停止、显式取消、回调失败，首错可见，取消仍是取消，失败不发布工具或成功终态 |
| V41-02 | verification_pending | F41-02/03 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#handleLifetime` | 用可控同步点记录模板、生成、脚本、jobs、中断、关闭、重入的进入退出顺序。关闭后无新借用，最后退出后只销毁一次，无死锁，VM 在线程有效期内删除全局引用 |
| V41-03 | verification_pending | F41-01/03/06/07 | `cmake -S libraries/native_support/test -B <独立宿主测试目录>`，再 `cmake --build <独立宿主测试目录>`、`ctest --test-dir <独立宿主测试目录> --output-on-failure` | 假 JNI 环境逐个替代分配、获取、调用与转换返回。失败后普通 JNI 调用数为零，作用域释放守恒，挂起异常原样返回或被明确接收，线程附着计数平衡 |
| V41-04 | verification_pending | F41-04/06 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#tensorAndImage` | 合法模型、位图、映射读写与原基线一致。契约拒绝分支由假后端验证，拒绝时零写入，三类 reshape 缓存一致，Bitmap 成功锁定与解锁等数，回调副本和 VARP 归零 |
| V41-05 | verification_pending | F41-05/07 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#rendererLifecycle` | 已授权本地 DragonBones、FBX、MMD 样例切换、暂停及重建，旧回调不影响新代，时长读取和销毁互斥，显式清空仍可用，摘要 8 / 6 与顶点步幅保持一致 |
| V41-06 | verification_pending | F41-01/03/06/09 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.platform.CppBridgeContractTest#callbackRefs`，使用已启用 CheckJNI 的测试环境 | 覆盖 QuickJS 主机错误信封、MNN 音频替换、历史遍历、Anima 进度与失败回调。无 CheckJNI 告警、局部引用无随迭代增长趋势，不复用过期全局引用，敏感内容不入日志。设备不具备对应运行时则该项仍待验 |
| V41-07 | verification_pending | F41-08 | `.\gradlew.bat :buildSrc:test --tests "*ShellLauncherElfTest" --no-daemon --console=plain`，再 `.\gradlew.bat :app:buildShellIdentityLauncher --no-daemon --console=plain`，`llvm-readelf -lW build/android/app/generated/shellIdentityLauncherAssets/operit_shell_exec` | 正式与手工产物名字对齐，程序头、同余、范围均通过。两项共用任务的输出和约束不串用。正式资产解压后摘要等于生成物，不执行身份切换 |
| V41-08 | verification_pending | F41-08/09 | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，再 `.\.venv\Scripts\python.exe -B tools/android/audit_android.py build/android/app/outputs/apk/debug/app-debug.apk --expected-certificate-sha256 <可信摘要> --report <新路径>`，补跑 `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/android/test -p test_cpp_delivery.py` | 审计规则正反夹具、签名、身份、单共享 C++ 供应者、依赖闭合、ZIP 及全部 LOAD 合格。预编译 Sherpa、传递库、六库、资产各有记录，无缺项被当作通过 |
| V41-09 | verification_pending | F41-09 | 获准的本机签名环境运行 `.\gradlew.bat :app:assembleRelease --no-daemon --console=plain`，在构建树 `rg --hidden --no-ignore -n -g compile_commands.json -g build.ninja -e visibility -e strip -e NDEBUG -e "-O[0-3szg]" -e max-page-size .cxx/android`，对每份编译及打包样本运行 `llvm-readelf -W -S -d -n --dyn-syms <ELF>` 和 `javap -s -p <对应类文件>` | 记录真实生效选项及大小，不外推调试配置。逐项核定 120 个同编声明、1 个额外兼容名称、23 个预编译声明的绑定方式和三项 Anima C++ 合同。保留可回溯未剥离符号，Debug 与 Release 分别验收，不用 Debug 身份检查替 Release 背书 |
| V41-10 | verification_pending | F41-05/08/09 | 对每一正式候选运行 `apksigner verify --verbose --print-certs <APK>`、`zipalign -c -P 16 -v 4 <APK>`、`llvm-readelf -lW <ELF>`。分别在已授权 4 KB 与 16 KB 环境用 `adb shell getconf PAGE_SIZE` 确认页大小，随后在对应设备回归已安装同一摘要的候选 | 证书与独立可信摘要一致，压缩方式、解包与 ELF 验收各自成立。两类设备原生库装载、模型与脚本正常退出、预览释放、Shower 按本屏 epoch 解绑均符合原合同。无真实样本或设备时不宣称 16 KB 兼容已完成 |

### 可核验源码摘录

#### F41-01 · LlamaNative.nativeGenerateStream 回调失败

`libraries/llama/src/main/cpp/llama_jni_stub.cpp:1340-1345`

```cpp
                const jboolean keepGoing = env->CallBooleanMethod(callback, midOnToken, jdelta);
                env->DeleteLocalRef(jdelta);
                if (env->ExceptionCheck()) {
                    env->ExceptionClear();
                    LOGE("Java callback threw exception; stopping generation");
                    break;
```

调用后即删除本地字符串引用。这里清异常并退出循环，1347-1349 的主动停止同样跳出，1379 返回真。应分别核对调用失败、主动停止和取消。

#### F41-01 · MNNLlmNative.nativeGenerateStream 的 shouldStop

`libraries/mnn/src/main/cpp/mnnllmnative.cpp:680-685`

```cpp
                        if (env->ExceptionCheck()) {
                            env->ExceptionDescribe();
                            env->ExceptionClear();
                            mContext->shouldStop = true;
                        } else if (!shouldContinue) {
                            mContext->shouldStop = true;
```

两条分支都写停止标志，806-807 的成功出口没有在此区分原因。保留回调返回 false 的正常停止语义以及 696-698 的按需 detach。

#### F41-02 · LlamaSession.generateStream 指针借出

`libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt:69-74`

```kotlin
        synchronized(lock) {
            checkValid()
            ptr = sessionPtr
        }

        return LlamaNative.nativeGenerateStream(
```

锁内只读会话地址，实际调用在锁外。释放必须等所有已借出的使用者退出，包括异常和取消。

#### F41-02 · LlamaSession.release 清零与销毁

`libraries/llama/src/main/java/com/ai/assistance/llama/LlamaSession.kt:180-185`

```kotlin
            released = true
            ptr = sessionPtr
            sessionPtr = 0L
        }
        if (ptr != 0L) {
            LlamaNative.nativeReleaseSession(ptr)
```

清零阻止后续借用，已取到的局部地址仍可能使用。核对同一代际只释放一次。

#### F41-02 · nativeReleaseSession 的最终释放

`libraries/llama/src/main/cpp/llama_jni_stub.cpp:807-812`

```cpp
    if (session->model) {
        llama_model_free(session->model);
        session->model = nullptr;
    }

    delete session;
```

795-805 已处理采样器、上下文和模板。这里释放模型与会话对象，排空判据要覆盖整次使用。

#### F41-03 · QuickJsNativeBridge.nativeEvaluate 获取顺序

`libraries/quickjs/src/main/cpp/quickjs_jni.cpp:787-791`

```cpp
    const char* script_chars = env->GetStringUTFChars(script, nullptr);
    const char* file_name_chars = env->GetStringUTFChars(file_name, nullptr);
    if (script_chars == nullptr || file_name_chars == nullptr) {
        if (script_chars != nullptr) {
            env->ReleaseStringUTFChars(script, script_chars);
```

首项获取失败时仍尝试第二次获取。790-797 会按非空归还并构造错误字符串，800-803 正常归还两项。首个挂起异常应中断普通 JNI 操作。

#### F41-03 · QuickJsNativeRuntime.close

`libraries/quickjs/src/main/java/com/ai/assistance/operit/core/tools/javascript/QuickJsNativeRuntime.kt:123-128`

```kotlin
    override fun close() {
        synchronized(lifecycleLock) {
            if (closed.compareAndSet(false, true)) {
                QuickJsNativeBridge.nativeDestroy(handle)
            }
        }
```

与 131-133 的调用前检查对照，单次销毁并未单独证明已进入的求值已结束。引擎单线程队列是另一个保护条件。

#### F41-03 · QuickJsNativeBridge.nativeDestroy

`libraries/quickjs/src/main/cpp/quickjs_jni.cpp:767-771`

```cpp
    jclass,
    jlong handle
) {
    delete FromHandle(handle);
}
```

销毁实际释放句柄所指对象，调用端应当在销毁前完成在途执行仲裁，保留现有桥签名。

#### F41-04 · MNNNetNative.nativeSetInputFloatData

`libraries/mnn/src/main/cpp/mnnnetnative.cpp:233-238`

```cpp
    jfloat *data  = env->GetFloatArrayElements(data_, NULL);
    auto dataSize = env->GetArrayLength(data_);

    for (int i = 0; i < dataSize; ++i) {
        tensor->host<float>()[i] = data[i];
    }
```

复制次数取自 Java 数组，240 归还数组。写前需由张量所有者校验宿主地址和元素容量，不能借用读取端检查。

#### F41-04 · MNNModuleNative.nativeSetVarFloatData

`libraries/mnn/src/main/cpp/mnnmodulennative.cpp:245-250`

```cpp
        if (ptr) {
            memcpy(ptr, data, dataSize * sizeof(float));
        }
        
        env->ReleaseFloatArrayElements(jdata, data, JNI_ABORT);
        return JNI_TRUE;
```

244 取映射，空映射可跳过复制后归还数组并返回真。只有映射有效且容量匹配、写入完成才可报告成功。

#### F41-05 · DragonBonesView.destroy

`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:181-186`

```kotlin
        queueEvent {
            JniBridge.onDestroy()
            onRenderEnd?.invoke()
        }
        if (activeInstance?.get() == this) {
            activeInstance?.clear()
```

GL 队列负责真正销毁，弱引用在队列之外清除。核对新视图登记时旧任务是否已经结束。

#### F41-05 · JniBridge.onDestroy

`libraries/dragonbones/cpp/JniBridge.cpp:368-372`

```cpp
    auto* currentInstance = getInstance();
    if (currentInstance) {
        delete currentInstance;
        instance = nullptr;
    }
```

63-69 的全局 getInstance 会按需创建。此处释放执行当下取得的实例，须验证旧视图的排队任务不能销毁新实例。

#### F41-06 · AfterCallBack 的 host Tensor

`libraries/mnn/src/main/cpp/mnnnetnative.cpp:141-143`

```cpp
                auto outputTensorUser = new MNN::Tensor(ntensor, MNN::Tensor::TENSORFLOW);
                ntensor->copyToHostTensor(outputTensorUser);
                tensoraddrs[i] = (long)outputTensorUser;
```

新分配的是副本。154-156 归还地址数组不等同于释放每个副本，须区分副本与解释器借出的张量，检查中途失败如何回收。

#### F41-06 · module->onForward 后输出 VARP 交接

`libraries/mnn/src/main/cpp/mnnmodulennative.cpp:177-181`

```cpp
            for (auto& var : outputs) {
                VARP* varPtr = new VARP(var);
                outputPtrs.push_back(reinterpret_cast<jlong>(varPtr));
            }
            env->SetLongArrayRegion(joutputPtrs, 0, outputPtrs.size(), outputPtrs.data());
```

逐个分配先于数组发布。检查部分构造和发布失败时的临时所有权，只有成功交给调用方的项才由其释放。

#### F41-06 · MNNModuleNative.nativeReleaseVar

`libraries/mnn/src/main/cpp/mnnmodulennative.cpp:368-370`

```cpp
    try {
        VARP* var = reinterpret_cast<VARP*>(varPtr);
        delete var;
```

成功包装后有明确的释放入口。该入口不能证明发布失败的未接收项已被回收，也不能用于删除借用张量。

#### F41-07 · FBX JStringToStdString

`libraries/fbx/src/main/cpp/fbx_jni.cpp:886-890`

```cpp
    const char *raw = env->GetStringUTFChars(value, nullptr);
    std::string result = raw ? raw : "";
    if (raw) {
        env->ReleaseStringUTFChars(value, raw);
    }
```

正常获取后会归还，失败则折成空串。1001-1003 按空串传空指针并更新预览，需与显式清空分开。

#### F41-07 · MMD JStringToString

`libraries/mmd/src/main/cpp/android/MmdRendererBridge.cpp:64-69`

```cpp
    const char* chars = env->GetStringUTFChars(value, nullptr);
    if (chars == nullptr) {
        return "";
    }
    std::string result(chars);
    env->ReleaseStringUTFChars(value, chars);
```

60-63 的空参数与获取失败都返回空串，成功时有归还。核对 239-248 的模型路径更新仅接收合法输入。

#### F41-08 · BuildShellIdentityLauncherTask 的 loadAlignments

`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/BuildShellIdentityLauncherTask.kt:185-187`

```kotlin
        check(loadAlignments.isNotEmpty() && loadAlignments.all { alignment -> alignment >= 0x4000L }) {
            "$label PT_LOAD alignment must be at least 0x4000: $loadAlignments"
        }
```

该条件检查非空与对齐下限，无法独立证明每个 LOAD 的文件偏移与虚址同余。

#### F41-08 · audit_android 的 libraries 范围

`tools/android/audit_android.py:416-418`

```python
        libraries = [name for name in names if name.startswith("lib/") and name.endswith(".so")]
        if not libraries or any(len(name.split("/")) != 3 or name.split("/")[1] != "arm64-v8a" for name in libraries):
            raise ValueError("APK must contain only ARM64 native libraries")
```

421-422 只对该集合逐项检查 ELF。资产目录中的可执行文件需单列取证，不能据此宣称已在 16 KB 设备验收。

#### F41-09 · verify_anima_tiled_exports

`tools/android/audit_android.py:310-313`

```python
    for name in ANIMA_TILED_FUNCTIONS:
        prefix = f"_ZN6kiyori5anima{len(name)}{name}E"
        if sum(symbol.startswith(prefix) for symbol in symbols) != 1:
            raise ValueError(f"APK is missing or duplicates Anima tiled native function: {name}")
```

现有门禁按 C++ 符号前缀查唯一实现。可见性调整前后都须保留此约束，不得直接全局隐藏。

#### F41-09 · LlamaNative.nativeSetToolCallGrammar

`libraries/llama/src/main/cpp/llama_jni_stub.cpp:871-874`

```cpp
extern "C" JNIEXPORT jboolean JNICALL
Java_com_ai_assistance_llama_LlamaNative_nativeSetToolCallGrammar(
        JNIEnv * env,
        jclass clazz,
```

这是六库导出核对的一个实际桥入口。与 `tools/android/audit_android.py:433-440` 的专项检查范围对照，源码声明不能代替剥离前后实物对照，也不据此改动 JNI 或第三方实现。
