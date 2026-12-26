---
id: "82"
wave: 14
title: "Anima 画布、原生推理与资源复用"
category: "离线媒体、模型与跨设备数据"
scope: ["apps/android/src/main/java/com/kiyori/data/anima/", "apps/android/src/main/java/com/kiyori/data/imagegeneration/", "apps/android/src/main/java/com/kiyori/platform/anima/", "apps/android/src/main/java/com/kiyori/integration/anima/", "apps/android/src/test/java/com/kiyori/data/", "libraries/mnn/anima.cmake", "libraries/nightmare/", "tools/nightmare_mobile/", "tools/anima/", "tools/local_image_generation/native/", "tools/local_image_generation/qnn/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261027-anima", "20261112-nightmare", "20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 1
  p2: 3
verification_pending_items: 7
---

# 82 Anima 画布、原生推理与资源复用

优先隔离**诊断初始化失败后的任务记录**。新一轮即使未建档，仍可能把资源、工作流与终态写进上一轮。其次应分清批量运行的阶段读数。旧 Flexible 验证器和独立原生工具各有一处边界需要补强，二者都不能用来推断当前工作台发生了推理错误。

## 1. 审计目标、范围、前置基线与扫描方法

两个 main 与页首提交一致。静态读双方 AGENTS、产品 CONTEXT 和 `docs/doc-src/architecture/nightmare_mobile.md:3-22,103-163`，以其入口与旧数据条款解释 `docs/doc-src/architecture/anima_local_generation.md:11-49` 及 `docs/doc-src/architecture/anima_qnn_flexible_canvas.md:330-354,381-388` 的历史口径。运行命令只列作后续验收，未执行脚本、构建、测试、模型、设备操作或网络访问。completed 仅指这次静态审计。

1. 用 `git ls-files tools/anima tools/local_image_generation/native tools/local_image_generation/qnn` 定分母，按文件尾缀和测试命名分类。从 `libraries/mnn/CMakeLists.txt:124` 追至 `libraries/mnn/anima.cmake:40-54`，逐一核对源表与行数。用 `rg -n 'AnimaGenerationBridge\.|AnimaTokenizerBridge\.|validateForGeneration\(' apps/android/src/main` 核直接调用，对固定上游含特殊字符的 Kotlin 文本用 `rg -a -n`。追生成脚本中的插入位置，不读取构建残留冒充现行输入。
2. 正式批次 `09-技术调研与竞品分析/2026-10-27_本地图片生成参考研究/reference_research.md:28-45,86-92` 给出旧设备、预设与任务边界，`09-技术调研与竞品分析/2026-11-12_Nightmare源码研究/01_source_and_architecture.md:9-22,41-45` 固定后续交接。旧图 A 的 `work/20261226-blueprint-a-subprocesses/blueprint.md:208-212,290-312` 覆盖退出诊断认领与语言，B 的 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:2595-2596,2714-2719` 保留独立工具和测试消费者。C、D、E 未给本题的图签名、工作区或任务分档另立写权。无旧图性能数字结转。
3. 对照 [46 去重表](46_synthesis_dedup_and_conflict_resolution.md)、[48 强制约束](48_synthesis_redlines_and_compatibility_audit.md) 与 [50 逐路径分工](50_synthesis_execution_work_orders.md)。F38-01/G296/W003 已管选测，F40-02/G311/W064 持有 Rust 异常出口和 `tools/android/test/jni_runtime/com/kiyori/platform/anima/AnimaTokenizerBridge.java` 测试替身。F41-06/G323 与 F41-09/G326 已含共编 observer 检查、释放与导出比对，沿 41-J 及 W065 的回调夹具验证。F45-11/G365 已管旧入口文档。W023 持启动器，W070 持适配源。24 的日志盘点与 34 的语法命中未裁决任务归属。以上均不重计。
4. 81 持两个模型库、下载、导入事务、交付与存储。本题只在旧清单校验函数和画布测试提出签名约束，交 81 “拒绝前不发布”断言。未取真实工作流、模型、凭据、生成作品或日志。目录命中仅证明材料存在，未核驱动二进制、私有包内容、现场误差、峰值或延迟。

## 2. 现状量化画像与热点分布

| 层次 | 分母与静态覆盖 | 应分开判断的热点 |
| --- | --- | --- |
| 共编和工程工具 | `tools/anima/` 225 文件，70 cpp、31 h、115 py、另 9 项。70 cpp 中 28 份共编共 3,573 行，余 42 份含 13 个 `_test.cpp`、20 个 `_probe.cpp`。115 py 中 33 个 `test_*.py` | 共编清单全数核名，重点追 JNI、两条生成管线、后端缓存和分块。其余按调用、测试对照检索，未逐算子复算 |
| 旧独立运行档 | `tools/local_image_generation/native/` 41 文件，13 hpp、10 cpp、2 c、11 py、另 5 项。9 个 C/C++ 测试、2 个 cpp 探针、2 个 Python 测试 | 逐层对比画布、请求、DiT、VAE、图缓存、QNN/HMX 生命周期与现有宿主夹具。独立构建源不能证明 APK 正在运行它 |
| 制作与验证 | `tools/local_image_generation/qnn/` 65 文件，56 py 含 11 个测试，余 9 项。三目录合计 331 文件 | 追打包器、图审计、模型合同测试和来源锁消费。整个实验目录及设备探针只作反证或测试参考，不能把探针当生产调用。未逐份复审转换算法 |
| Android 请求与诊断 | 定向检查 `AnimaGenerationRequestTest` 3、`LocalImageFlexibleCanvasTest` 4、`GenerationLogStoreTest` 10，共 17 个 @Test 声明，另查上游分辨率、执行器及适配测试 | 前两组分别覆盖修订和噪声、尺寸和回读。全包用例缺显式输入会跳过。第三组可覆盖顺序任务、终态写失败，尚缺 begin 调用之前抛错与多轮读数互串 |

**现行入口。** `apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxCatalog.kt:460` 及 `apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:314,1129` 直接打开工作台。旧路由 `apps/android/src/main/java/com/kiyori/integration/anima/AnimaGenerationRoute.kt:63-74` 保存 launched 并接回结果，`apps/android/src/main/java/com/kiyori/integration/imagegeneration/NightmareLauncher.kt:10-26` 核 API 31、显式 MainActivity 与外观。模块接线见 `apps/android/build.gradle.kts:1495`、`libraries/nightmare/build.gradle.kts:9-13,25,54-75`。旧请求没有在此转发。

- 可变 DiT 每轴 512–2048、步长 64，共 25 个格点。固定模型按自己的表取值。见 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ModelCatalog.kt:1246-1275` 和 `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Fused.kt:2194-2213`。例如旧 Flexible 可接收 520×776，按现行可变 DiT 的 ditSnap 函数得到 512×768。仅说明函数合同差异，正常控件原本提供格点值。
- `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Graph.kt:953-974` 取类型、版本、排序参数及输入地址，排除批量范围。`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/Executor.kt:2956-2973,3045-3075,3128-3142` 按驻留句柄、图片、视频或张量逐类淘汰，再以生效参数及输出端口取缓存。纯本地预览未问后端时保留未知驻留，后端不可达有显式失败，副作用节点不读缓存。不能拿同尺寸、同模型名或同一草稿替代命中证明。
- `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:9697-9703,9757-9823` 先取得 RunLock，取消时中止在途请求再取消 Job，静默超过门槛的 DiT 才走停机分支。原 finally 清 breadcrumb、释放锁、收束日志；`tools/nightmare_mobile/ui_adaptation.py:939-948` 在 busy 解除前以不可取消上下文取消并等待资源采样。锁释放与采样退出是两个时点。不得用旁车锁住执行器。

**兼容路径和实验边界。**

| 路径 | 已有约束及反证 |
| --- | --- |
| 旧请求、分词和 JNI | `apps/android/src/main/java/com/kiyori/data/anima/AnimaGenerationRequest.kt:15-27,32-51` 区分历史读取与计算，阻止旧修订和 Harem 禁缓存，噪声按 16 通道 latent 分配。`apps/android/src/main/java/com/kiyori/platform/anima/AnimaTokenizerBridge.kt:17-29` 核两路各 1–512 和有限权重，Harem 还要过 `tools/anima/harem_generation_pipeline.cpp:18-30` 的 T5 ≤256 与 EOS 校验。通用编码成功不代表 Harem 接受。主源直接调用检索仅见 `apps/android/src/main/java/com/kiyori/data/anima/AnimaDiagnostics.kt:74` 调请求校验，未见两个桥的点调用 |
| 共编任务 | `apps/android/src/main/java/com/kiyori/platform/anima/AnimaGenerationBridge.kt:6-26` 六个 external 对应 `tools/anima/android_generation_jni.cpp:68-98,103-107,128-148,164-197`。单注册、used 原子认领、running 时拒绝释放、守卫退出复位、最终取消检查早于返回数组。JNI 构造 HaremAssets 后才进入管线，`tools/anima/harem_assets.cpp:27-40` 已读图描述，不能把预取消解释为零文件访问 |
| 共编 512 与 Harem | `tools/anima/generation_pipeline.cpp:12-22,44-75` 只接 8/12 步、65,536 个噪声值，开启缓存时源上限 512 MiB 和 20 张图；`tools/anima/neuron_backend.cpp:68-81,138-154` 固定前缀按块索引复用。Harem 五桶见 `tools/anima/harem_assets.cpp:14-25`，每桶 16,128 latent 点、258,048 个噪声值。四图源按请求受限，失败置不可复用，见 `tools/anima/neuron_harem_backend.cpp:35-64`。两路均先释放去噪资源再解码，Harem 见 `tools/anima/harem_generation_pipeline.cpp:63-90` |
| 分块与全局预测 | `tools/anima/harem_tiling.cpp:13-38,48-55,114-149` 要求偶数格点、重建计划核对、最多 64 块、端点覆盖且权重正。高分辨率函数虽同编，`tools/anima/harem_generation_pipeline.cpp:92-151` 未见上述 JNI 选择。另一套 `tools/local_image_generation/native/anima_native_tiles.hpp:42-64` 区分 NCHW/NCTHW，固定全局尺寸 1024–4096、8 对齐、≤4,194,304 像素，128 latent 解码块。`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModel.kt:68-78,151-156` 要求匹配编译尺寸，拒绝旧局部 DiT 推理 |
| Flexible 画布 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageCanvas.kt:12-27,30-36` 与 `tools/local_image_generation/native/anima_flexible_engine.hpp:18-26,65-104,150-157,201-219` 均支持两轴 8–2048、8 对齐。65,536 个尺寸组合，每轴按 16 向上取整，奇数 latent 循环补齐，回写裁掉仅用于补齐的格点。1920×1080、1080×1920 都是 8,160 token，末批 480，RoPE 按双轴重建。注意力接完整有效序列，32 格 VAE 核心区使用 halo 和掩码，见 `tools/local_image_generation/native/anima_flexible_vae.hpp:63-94` |
| 缓存与回收 | `tools/local_image_generation/native/anima_flexible_request.hpp:17-38` 的提示词、两组 ID、权重位模式均入键，`tools/local_image_generation/native/localdream_anima_flexible.patch:32-51` 使用该键。仅凭局部补丁无法确认外部缓存目录隔离。图缓存按阶段实例和图名复用，借用者用 shared_ptr 延长实际存活，见 `tools/local_image_generation/native/anima_flexible_cache.hpp:27-53,66-74`。QNN 先释放 context 再释放系统描述，关闭前校验在用数与清理错误，见 `tools/local_image_generation/native/anima_flexible_qnn.hpp:35-44,159-174`。HMX 关闭后句柄归零，失败不重试，见 `tools/local_image_generation/native/anima_flexible_hmx.hpp:35-41` |

## 3. 制度性与根因诊断

**任务身份晚于可能失败的操作。** `tools/nightmare_mobile/ui_adaptation.py:922-936,943-946,960-965` 在 begin 实参中求工作流、模型详情、环境。若求值抛 Exception，先报告错误，执行照常，此时 begin 未入队。资源协程、实际工作流和 end 仍按非 health 任务处理。`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt:69-95,103-113,131-135,262-266` 的 active 在 begin 的队列动作中切换或在删除时重置，end 仅清 running。若 A 已完成且未删，B 环境读取失败，B 的事件可追加到 A，摘要又取最后终态。首次任务失败时也可能只形成环境记录。与 begin 已入队、磁盘落盘失败区分，后者已切换 active。风险限诊断、所选记录导出及删除保护，未发现作品文件或执行结果因此串写。已有测试见 `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/GenerationLogStoreTest.kt:132-167`，两个 begin 正常入队与磁盘失败均无法构造这个前置窗口。

**单次阶段名不足以代表一批。** `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:8882,8928-8951,8966-8968` 一次 batch 下重复 runWorkflow。摘要在 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogSummary.kt:17-45,47-55` 逐键覆盖阶段与尺寸，资源则另行统计。首轮采样、VAE 都成功，次轮只到采样就取消时，摘要可同时显示次轮采样与首轮 VAE。原始事件仍在，无法据此判断两次推理实际耗时或把两个阶段直接相加。

**清单自洽不等于调用签名匹配。** `tools/local_image_generation/qnn/package_flexible_model.py:22-44,75-86` 和 `tools/local_image_generation/qnn/audit_flexible_graphs.py:84-102` 给出制品侧图绑定。旧导入 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageModelStore.kt:156-163,180-187` 在原子发布前验证。172 张图为 56 个块图、59 个辅助图、36 个文本图、21 个 VAE 图，另加 4 个组件、172 份 metadata 和 1 份主清单，共 349 个必需文件名。若同一版本制作时图名或轴序一起漂移，绑定、元数据及各自摘要仍可一致。例如 aux-input 应由原生打开 anima_aux_input 并接收 [1,512,68]，两个描述若同时写成 [1,68,512]，逐项相等仍成立。实际二进制若随之变化，原生 bind 会拒绝。不能宣称已实际运行错误张量。DSP 摘要在 Kotlin 只核格式，独立档初始化才对照 accepted_kernel，不能将导入声明当设备验收。

**缓存上限没有覆盖同时存活的工作区。** `tools/local_image_generation/native/anima_flexible_pipeline.hpp:99-127,133-155,159-170` 默认 off，bounded/adaptive 启动检查 2 GiB，新增图检查 1 GiB 加两倍图文件字节。bounded 拒绝驻留后仍按既有策略流式打开。释放去噪缓存后 VAE 启动时，check 只查活动状态和 QNN 健康，未按当前画布重新核可用内存。图缓存候选最多 3 + 28 + 56 = 87 项，低于 QNN 同时 96 个上下文的硬限，见 `tools/local_image_generation/native/anima_flexible_cache.hpp:58-64` 和 `tools/local_image_generation/native/anima_flexible_qnn.hpp:159-162`。只数上下文也推不出内存余量。注入检查点抛错能验证析构，无法证明此适配层读到了真实取消信号。

- 2048 方图下，`tools/local_image_generation/native/anima_flexible_engine.hpp:107-115,124-141,170-175` 中 hidden、attended、三份 QKV 的 FP32 数据合计 5 × 16,384 × 2,048 × 4 = 640 MiB。每个条件另有 28 × 2 × 16 × 512 × 128 × 4 = 224 MiB 文本 KV。CFG 双条件串行共用大工作区，已知这部分合计 1,088 MiB，尚未包含 RoPE、图、临时块等。
- `tools/local_image_generation/native/anima_flexible_vae.hpp:10-17,47-54,75-80` 最后三级残差在 96 通道全分辨率上读源并新建目标，每份 96 × 2048² × 2 = 768 MiB，同时至少 1,536 MiB。不能把先前的 DiT 全部叠加进去。HMX 的 `tools/local_image_generation/native/anima_flexible_hmx.hpp:50-55` 还持有可复用输出容器，缩小 size 不能证明 capacity 已释放。另核 `tools/local_image_generation/qnn/flexible_canvas.py:44-73` 的候选容量公式及 `tools/local_image_generation/qnn/test_flexible_canvas.py:12-28` 的对齐枚举。两者指向容量与理论完整分数矩阵，未说明实际分配完整分数矩阵。上述工作区数字均为指定形状下数组净字节，不代表 PSS、DSP 内存、实测峰值或已发生 OOM。

## 4. 发现清单（Findings）

| 编号 | 等级 | 证据与触发 | 影响 | 根因 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F82-01 | P1 | `tools/nightmare_mobile/ui_adaptation.py:922-936,939-946` adapt_diagnostics 求值失败，`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt:89-94,103-113,131-135` 仍向 active 追加 | 前一档案可混入下一任务细节和终态，当前任务未获运行中删除保护。用户若主动导出上一任务，所选边界可能失真 | 记录身份在可能失败的快照之后才分配，末端无轮次检查 | 中 | R48-02、03、04、06。只动自有旁车与既有适配面 |
| F82-02 | P2 | `libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:8928-8954` 批次重复执行，`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogSummary.kt:27-44` accept 同键覆盖 | 后轮取消时可拼出来自不同轮次的阶段时间与尺寸，影响缓存、速度及画布判断 | 阶段取末次匹配未标范围，单条测试不能验证多轮 | 低 | R48-02、04、06。原事件与原任务终态不动 |
| F82-03 | P2 | `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt:61-89` validate 对照同包描述，`tools/local_image_generation/native/anima_flexible_pipeline.hpp:181-188` 按 key 另取图名，`tools/local_image_generation/native/anima_flexible_qnn.hpp:203-206,247-259` 独立绑定 | 同步漂移的旧包可能通过导入验证，但独立执行档不接受其图名或形状 | 只验证声明之间一致，未核运行档固定约束。当前 Nightmare 不消费该包 | 中 | R48-03、05、06、07。限新导入，不重写旧包 |
| F82-04 | P2 | `tools/local_image_generation/native/anima_flexible_pipeline.hpp:105-123,146-155,167-170` 缓存准入与 VAE 切换，`tools/local_image_generation/native/anima_flexible_vae.hpp:47-54,75-80` 新建整图特征 | 独立工具低可用内存或运行中承压时，可能到大额分配才失败；对现行 APK 无此归因 | 源字节与单缓冲上限均未约束同时存活的工作区 | 中 | R48-02、03、07。不得自动换尺寸、模型、精度或后端 |

## 5. 分阶段打磨与重构方案

对下列拟改路径先检索 50 的逐文件 W 表，再逐篇检索 51–80 第 5 章的完整路径及文件名，未见除 W070 外的新锁。测试同名按路径区分，W028 的 `tools/webtoapp/test_integration.py` 不在本单。先后顺序按以下三阶段，禁并写。实施前如主控新增持有人，合入该唯一持有人并保留分项验收。

### 第一阶段　先固定任务边界与回归夹具

- **82-A，生图诊断维护者，F82-01 → V82-01、02、07**。独占 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt`、`libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/GenerationLogStoreTest.kt`。拆成内部顺序操作 `openRecord(label) → attachSnapshot(id, frozen) → finishRecord(id, status)`。先取得 ID 并在同一 writer 排入切档、置 running、写任务头，再求易失败快照，快照失败只在本档记脱敏错误并保持可结束。结束校验匹配且未结束，终态写入失败仍在 finally 解本档删除保护。既有 begin 调用兼容，读写格式、路径和时间口径保持。不得用全局“最后一条”猜归属。无法创建队列项时明确报错并隔离此次诊断，禁止复用上一档，实际生成仍由原执行器处理。
- **W070 既有持有人，F82-01 → V82-01、02、07**。只交 `tools/nightmare_mobile/ui_adaptation.py` 的差量，先打开记录再求实参，沿用原回调和采样取消后 join 次序，finally 只结束本次记录。未建档的非任务事件单独归环境记录，不能附在已封口任务。保持 health 不建生成任务的规则。将 `tools/nightmare_mobile/test_integration.py` 断言交同一持有人，与旧图 A 同次集成，核生成顺序、异常支路、重复生成与来源不变。不得改上游或手编生成文件。回滚先撤适配调用，再撤 82-A 增量，保留原 JSONL 和失败标记。

### 第二阶段　修正读数归属与旧包校验

- **82-B，诊断摘要维护者，F82-02 → V82-03**。独占 `libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogSummary.kt` 与拟增 `libraries/nightmare/src/test/java/com/abrah/nightmare/embedded/GenerationLogSummaryTest.kt`。按事件顺序记录各阶段命中次数与最后值，明确“该阶段最近一次记录”的范围。无可靠轮次标识时不推断同轮、不累加或补零。单次兼容旧键，重复与中断时分别核采样、解码、输出尺寸及耗时。只撤读端投影即可回滚。
- **82-C，旧画布合同维护者，F82-03 → V82-04、05**。独占 `apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt` 和 `apps/android/src/test/java/com/kiyori/data/imagegeneration/LocalImageFlexibleCanvasTest.kt`。沿用 graphKeys 和 v1，按图族映射固定图名，在原逐维检查前拒绝空 IO、输入超过 32、输出超过 16、rank 不在 1–8 及不满足原生字节上界的形状。先对 aux-input 的 patches、out_hidden 核实际轴序，再用已核定的 v1 签名对照图族，不能靠包内期望自行生成验收基准。历史兼容样本未对齐时暂停收紧该族。只将新导入拒绝应早于发布的断言交 81，不持有 ModelStore。回滚撤新增校验，保留现有原生拒绝、不迁移数据。

### 第三阶段　独立原生工具按阶段检查资源

- **82-D，独立原生工具维护者，F82-04 → V82-05、06**。独占 `tools/local_image_generation/native/anima_flexible_pipeline.hpp`、`tools/local_image_generation/native/anima_flexible_cache.hpp`、`tools/local_image_generation/native/anima_flexible_cache_test.cpp`。给现有预算算法增加纯函数，输入为已核画布、CFG 分支数、阶段和可用字节，按有界乘加求阶段必需缓冲下界。去噪前扣未分配工作区再算可驻留源上限，避免将已分配的字节再扣一次。VAE 开始前复读可用值，既有 1 GiB 余量作为待校准策略，先用注入值比对，再按受权现场决定是否采用。off 同样核工作区。明确不足则在大分配前返回原错误通道，保留正常关闭与异常 cleanup。此下界只能拒绝确定不足，无法批准总内存安全。若无法保持旧工具合同，撤独立工具这组三文件，不重启旧 worker。
- **只读对照**。V82-05 的旧请求与现行 Executor 断言沿既有夹具核对，W064 的 Java 替身不持有 Kotlin 文件。V82-06 只在可用、已授权的独立验证环境复核，V82-07 在当前工作台验收；不得为取样把旧组件挂回工作台。

## 6. 兼容性、风险与红线核对表

| 约束 | 必须保持 | 停止及回滚条件 |
| --- | --- | --- |
| R48-01、02、04、05 | 自有 APK 0.1.0/1、库 0.1.0，com.kiyori、com.ai.assistance.operit、历史路由与 AIDL/JNI/协议原样。Nightmare 的 com.abrah.nightmare、原 MainActivity、HarnessViewModel、执行器、存储、Foxlet、锁文件保持 | 出现第二执行器、签名或描述符变化、直接改上游就撤整组接线。reader 不依赖 app，webtoapp:shell 独立，WebToApp 上游与来源锁只读，terminal 仅核父仓 |
| R48-03、06、07 | 旧预设、模型、作品、诊断、格式、不可执行旧修订及明确错误保留。ObjectBox 版本与 UID 备份不动，数据与模型保留原路径、租约、离线能力和许可 | 记录错归、默换后端或修改既有数据即停。未排空不回收，不恢复历史工作台，不以缺私有依赖开缺陷 |
| R48-08、09、10 | 中英 README、署名、历史证据和来源锁只读。独立验收需留候选提交、脱敏样本编号、环境、选择与实收结果 | 无授权、输入或可核证据则保留待验。不得因旧验证报告或本机缓存宣称通过，不导出原始提示词或用户材料 |

## 7. 防退化制度与自动化守卫设计

1. 在既有适配测试对照生成前后来源清单和调用顺序。观察 `open(A), end(A), open(B), snapshotError(B), sample(B), cancel(B), end(B)`，以档案 ID、序号、终态数与删除保护判定。再让 A 的终态迟到，不能更改 B。现有 `tools/nightmare_mobile/test_integration.py:77-102` 只证明插入与 join 等锚点，补运行夹具后再认行为。
2. 用合成后端事件喂摘要，两轮数值刻意不同，第二轮在 VAE 前中止，过滤页面仍须得到同一口径。只看终态成功或测试日志包含一个耗时都不足。原任务与工作流数据不得作为测试夹具。
3. 将固定图名、端口、轴序和字节上界与制品描述分开作为双向判据。正例覆盖同 token 数横竖图，反例覆盖同元素转轴和同名同错描述。`tools/local_image_generation/qnn/test_flexible_package_contract.py:51-75` 的轻量 fixture 适合测组件集合，不能当完整 IO 签名。
4. 记录检查点序号、活跃图数、借用数、可用内存读数和申请字节。分别测源预算不足、工作区不足、设备释放失败。借用未还时 clear 允许 map 归零但对象继续存活。正常退出全部归零；任何失败均不得发布成功。保留 `tools/local_image_generation/native/anima_flexible_vae_test.cpp:73-101` 注入取消的测试边界。

## 8. 后续实测与 `verification_pending` 清单

以下命令均待另外授权后在产品根执行。Windows 测试使用受管工具链及现有固定输入，禁止临时换版本。每项留存实际执行数与跳过数，空跑、缺输入和缺采样不计通过。

| 编号 | 状态 | 关联与前提 | 建议命令 | 样本与通过、失败判据 |
| --- | --- | --- | --- | --- |
| V82-01 | verification_pending | F82-01、82-A、W070。已有完整锁定来源和仓库虚拟环境，增量断言尚不存在 | `.\.venv\Scripts\python.exe -B -m unittest discover -s tools/nightmare_mobile -p test_integration.py` | 原始来源和重复生成保持一致，开档早于工作流与环境求值，取消后先 join 再封口。直接改原执行器、漏清理或顺序倒置均失败 |
| V82-02 | verification_pending | F82-01、82-A、W070。Nightmare 宿主测试可用，新增快照失败与迟返夹具尚不存在 | `.\gradlew.bat :nightmare:testDebugUnitTest --tests "*GenerationLogStoreTest" --no-daemon` | A 完成后 B 环境读取失败、取消，另测首轮失败、终态盘满、删除并重开。A 字节不变、B 单独建档、运行中不能删除、封口后可清才通过。串档或删除保护提前解除均失败。锁的实际时序另查 V82-01 与 V82-07，不由存储测试代证 |
| V82-03 | verification_pending | F82-02、82-B。需拟增摘要测试，现有日志套件同跑 | `.\gradlew.bat :nightmare:testDebugUnitTest --tests "*GenerationLogSummaryTest" --tests "*GenerationLogStoreTest" --no-daemon` | 两轮采样 11/23 秒，只有首轮 VAE 5 秒，末轮取消。保留各自范围和真实终态，单次原键仍可读。将 23 和 5 称为同一轮或把未执行当零均失败 |
| V82-04 | verification_pending | F82-03、82-C。已有 Robolectric，拟增同错元数据夹具尚不存在。全包样本须授权，环境变量指向专用副本 | `.\gradlew.bat :app:testDebugUnitTest --tests "*LocalImageFlexibleCanvasTest" "-Pkiyori.anima.testArchive=$env:ANIMA_TEST_ARCHIVE" --no-daemon` | 172 图有效包可取得及释放租约，错图名、rank 0/9、端口缺失、转轴和字节越界在发布前拒绝。误拒正常档或异常档被发布均失败。无包时去掉属性，仅运行合成部分，完整项仍待验 |
| V82-05 | verification_pending | F82-03、F82-04，82-C、82-D 的隔离对照。需可生成原版测试源及完整 Android 宿主输入 | `.\gradlew.bat :app:testDebugUnitTest --tests "*AnimaGenerationRequestTest" --tests "*AnimaHaremDirectoryTest" :nightmare:testDebugUnitTest --tests "*ResolutionTest" --tests "*ExecutorTest" --no-daemon` | 核 Harem 五桶噪声长度、旧修订可读但拒启、DiT 网格与后端重启缓存淘汰。混用两套尺寸域、失效句柄仍复用即失败。JNI CheckJNI 由 V41-06 另验 |
| V82-06 | verification_pending | F82-04、82-D。需 Windows 的 WSL、g++、Torch 与两个全新输出目录，预算注入用例尚不存在 | `.\.venv\Scripts\python.exe -B tools/local_image_generation/native/verify_tiles.py --wsl-distribution $env:WSL_DISTRO_NAME --output build/audit82-tiles`；`.\.venv\Scripts\python.exe -B tools/local_image_generation/native/verify_flexible_engine.py --wsl-distribution $env:WSL_DISTRO_NAME --output build/audit82-engine` | 宿主按工作区加余量少 1 字节、相等、超 1 字节及阶段间骤降测门槛，核 8×8、窄图、尾批、最大画布、取消检查点归还与缓存清空。大分配早于明确不足判定或残留借用即失败。 |
| V82-07 | verification_pending | F82-01、F82-02，82-A、82-B 与 W070。已授权测试机、专用离线模型和合成工作流，已安装对应候选 APK，允许本机观测 | `adb shell dumpsys meminfo com.kiyori:nightmare`，在既有工作台手动执行样本，前后比对自有诊断的会话序号、任务状态及采样时点 | 当前工作台独立观测横竖方三轮、取消后重入，原锁可重获、资源采样停止、日志不跨轮才通过；无法重入或旧档被追加即失败。仅有 PSS 或宿主几何通过不得签认 DSP 峰值与设备推理 |

### 可核验源码摘录

#### F82-01 · adapt_diagnostics 在 begin 前取得环境

`tools/nightmare_mobile/ui_adaptation.py:925-929`

```python
            if (label != "health") generationLogs.begin(label, canvas.workflow.toJson(nodeTypes),
                quickModelRows.filter { it.selected }.joinToString("\\n") {
                    "${it.spec.id} · ${it.spec.label} · " + com.abrah.nightmare.embedded.installedModelDetails(it)
                }, com.abrah.nightmare.embedded.GenerationLogStore.environment(getApplication()))
        } catch (error: Exception) {
```

这是适配源生成 Kotlin 的原始文本。若最后一个实参抛错，begin 没有入队，catch 仍允许本轮继续。

#### F82-01 · adapt_diagnostics 的 resourceSampling

`tools/nightmare_mobile/ui_adaptation.py:933-936`

```python
        runJob = viewModelScope.launch {
            val resourceSampling = if (label != "health") launch(Dispatchers.IO) {
                com.abrah.nightmare.embedded.sampleGenerationResources(getApplication(), generationLogs)
            } else null""")
```

资源采样仅排除 health。需把快照异常与采样启动组合验证。

#### F82-01 · GenerationLogStore.write 与 append

`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt:89-94`

```kotlin
        file(active).appendText(entry.toString() + "\n", Charsets.UTF_8)
    }

    fun append(source: String, message: String, node: String = "", error: Boolean = false) {
        if (message.isBlank()) return
        submit { write(source, message, node, error) }
```

writer 保序，但落盘使用当前 active。上一任务未删除且本次未切档时，存在沿用旧 ID 的条件。

#### F82-01 · GenerationLogStore.end

`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogStore.kt:131-135`

```kotlin
    fun end(status: String, detail: String?) = submit {
        // 磁盘写满也不能把已结束的任务永远标成“正在运行”而阻止用户清理。
        try { write("终态", "$status${detail?.let { " · $it" }.orEmpty()}", error = status == "失败") }
        finally { running = false }
    }
```

终态写入失败仍解除运行保护。应在保留这一特性的同时核对终态属于本次操作。

#### F82-02 · HarnessViewModel.runBatch

`libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:8928-8933`

```kotlin
        for ((i, overrides) in combos.withIndex()) {
            if (cancelBatch) {
                say("batch: stopped after $done of ${combos.size}", bad = true)
                break
            }
            batchProgress = (i + 1) to combos.size
```

原执行器循环处理组合并可在轮间中止。这里仅证明一批有多轮，固定上游只读。

#### F82-02 · GenerationLogSummary.accept

`libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogSummary.kt:38-42`

```kotlin
        if (entry.source == "后端") {
            patterns.forEach { (label, regex) -> regex.find(entry.message)?.let { facts[label] = "${it.groupValues[1]} 秒" } }
            Regex("Upscaling completed in (\\d+) ms: (\\d+x\\d+) -> (\\d+x\\d+)").find(entry.message)?.let {
                facts["超分阶段"] = "${it.groupValues[1]} ms · ${it.groupValues[2]} → ${it.groupValues[3]}（后端中间尺寸）"
            }
```

同一阶段后写覆盖前值，其他阶段各自保留上一次命中。要用后轮中止的批次检验显示范围。

#### F82-03 · LocalImageFlexibleManifest.validate 图名

`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt:70-74`

```kotlin
            val info = json("$key-metadata.json").getJSONObject("info")
            valid(info.getInt("backendId") == 6 && info.getInt("numGraphs") == 1 &&
                info.getString("buildId").startsWith("v2.51.0.260929"))
            val graph = info.getJSONArray("graphs").getJSONObject(0).getJSONObject("info")
            valid(graph.getString("graphName") == binding.getString("graph"))
```

图名在两份描述间比较，未在此核对图族要求。同步改错应和只改一端一样被发现。

#### F82-03 · LocalImageFlexibleManifest.validate 轴序

`apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalImageFlexibleManifest.kt:84-88`

```kotlin
                    val dimensions = tensor.getJSONArray("dimensions")
                    val wanted = expected.getJSONArray(tensorName)
                    valid(dimensions.length() == wanted.length())
                    for (dimension in 0 until dimensions.length()) valid(dimensions.getInt(dimension) > 0 &&
                        dimensions.getInt(dimension) == wanted.getInt(dimension))
```

两边轴序相同且为正只能证明自洽。验收还需与执行端接口对应。

#### F82-03 · Dit.predict 的 aux-input

`tools/local_image_generation/native/anima_flexible_engine.hpp:177-181`

```cpp
      auto graph = open_("aux-input");
      for (size_t begin = 0; begin < c.tokens; begin += 512) {
        check_(); patches(c, latent, begin, patch.data());
        graph->execute({{"patches", {patch.data(), {1, 512, 68}}}}, {{"out_hidden", {tile.data(), {1, 512, 2048}}}});
        if (!graph->validatesOutputs()) finite(tile.data(), tile.size());
```

独立执行档要求 patches 的轴为 1、512、68。测试应包含元素数量相同而轴序不同的描述。

#### F82-04 · PipelineAnimaFlexible.beginDenoise

`tools/local_image_generation/native/anima_flexible_pipeline.hpp:113-118`

```cpp
      cache_ = std::make_unique<kiyori::anima_qnn::flexible::PhaseGraphCache>(uncachedGraphs(),
          [this](const std::string &name) { return std::filesystem::file_size(model_dir_ + "/" + name + ".bin"); },
          [this](uint64_t bytes) {
            check();
            // 文件预算无法约束vendor/DSP内部副本；每次新增前还保留至少1GiB系统可用内存。
            return availableMemory() >= (1ULL << 30) + bytes * 2;
```

此处判断的是新增驻留图字节和系统余量，不能据此判断解码阶段是否仍有足够空间。

#### F82-04 · Vae.local

`tools/local_image_generation/native/anima_flexible_vae.hpp:75-79`

```cpp
  Feature local(const Feature &source, const std::string &name, size_t channels, size_t halo, size_t scale) {
    check_();
    const size_t side = 32 + 2 * halo, output_side = side * scale;
    Feature result(channels, source.height * scale, source.width * scale);
    std::vector<float> input(source.channels * side * side), mask(side * side), output(channels * output_side * output_side);
```

输入特征仍在借用时已申请目标和临时数组。预算基准要按同阶段同时存活的缓冲核算。

#### F82-04 · PipelineAnimaFlexible.check

`tools/local_image_generation/native/anima_flexible_pipeline.hpp:167-170`

```cpp
  void check() const {
    if (!active_ || !runtime_) throw std::runtime_error("ANIMA_FLEXIBLE_REQUEST_INACTIVE");
    runtime_->healthy();
  }
```

这里核验生命周期与运行时健康。既有检查点的异常夹具并未证明运行时已实现按画布预检内存。
