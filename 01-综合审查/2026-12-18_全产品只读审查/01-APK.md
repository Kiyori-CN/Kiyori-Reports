# 01　安装包从哪里长出来

> Kiyori · 2026-12-18，Asia/Shanghai。源码索引固定在 `4ea5240df`。本节直接读取两个已有文件，未构建、签名、安装或改写它们。实包未绑定本轮源码。1 MiB = 1,048,576 字节。

## 先做一次不牺牲离线功能的对照

如果我只是想让朋友装上试用，最先遇到的是「这个包到底是哪一版」「为何下载这么大」。**先校准身份，再比较相同输入的打包成本。** 这比直接决定删掉哪项功能更有把握。

| 读取的本地样本 | 结果 |
| --- | --- |
| `build/android/app/outputs/apk/debug/app-debug.apk` | 2026-12-18 01:34:32，587,559,835 B，560.34 MiB，14,312 条 |
| Debug SHA-256 | `a74bb0197508616c7a992c2680abcef2f7ded5e089097be728f323b7eb96c680` |
| `build/android/app/outputs/apk/nightly/app-nightly.apk` | 2026-12-12 18:03:59，477,149,267 B，455.05 MiB，14,290 条 |
| Nightly SHA-256 | `eba402276e19748ea8c7d89d4995904cd84521ec61483180452d310c7bd1d3e6` |

两者差 105.30 MiB，来源日期、编译与变体不同。这里没有 `app-nightly-r8.apk`，不能据此声称 R8 让包缩小了 105 MiB。仅对同名、解压长度、CRC 和 SHA-256 均一致的 11,941 个条目比较，Debug 多占 15,471,331 B（14.75 MiB）。另有 36,340,113 B（34.66 MiB）条目间占位。**两项合计解释差额中的 49.41 MiB**，互不重叠。其余约 55.88 MiB 包含不同的内容、DEX、条目头和签名等。扣掉这两项得到的 510.93 MiB 只是算术对照，实际重打包结果、分发网络压缩、安装占用与启动速度需分开量。

### 文件长度对账

| 范围 | Debug 打包字节 | Debug 解压 MiB | Nightly 打包字节 |
| --- | ---: | ---: | ---: |
| lib | 196,870,796 | 464.36 | 176,066,930 |
| assets | 180,221,701 | 220.04 | 177,181,205 |
| classes*.dex | 152,385,600 | 399.43 | 102,694,801 |
| resources.arsc | 6,565,848 | 6.26 | 6,187,132 |
| res | 5,756,616 | 8.34 | 5,738,423 |
| 其他有效条目 | 6,109,406 | 14.01 | 6,107,000 |
| 有效载荷小计 | 547,909,967 | — | 473,975,491 |
| 本地条目头含 extra | 1,540,376 | — | 1,455,621 |
| 非目录项占位 | 36,340,113 | — | 0 |
| 签名块结构长度 | 4,096 | — | 36,864 |
| 中央目录至文件末尾 | 1,765,283 | — | 1,681,291 |
| 文件总长 | **587,559,835** | — | **477,149,267** |

结构检查只是对账，不授予证书或可安装性结论。详见 [原始分组及前 160 项](evidence/apk.json)、[相同内容压缩差异](evidence/apk_compare.json)、[Debug DEX 包分布](evidence/dex_detail.json)。阅读 JSON 时 `stored` 表示在 ZIP 中实际占用的载荷长度，包括已压缩条目，`method` 才是压缩方法。

## 可以排进开发计划的问题

### APK-01 · P1 · 实测 · Debug 原位覆盖后同目录留下不对应的校验和与构建说明

**影响** 用户核验下载时报摘要不一致。接手的开发者若只抄旁车，会把旧提交、旧体积当成此次交付。开发期版本号固定，误认成本尤其高。

**证据** 实包摘要见上。旁边的 `app-debug.apk.sha256` 与 `build-info.json` 同指 `ca7d18132ed21dd05df2daaa470930b4e33dfb901093a7784229c982a951f711`、565,487,342 B，后者记录 `52eff8e50`、12 月 13 日 15:04。导出器有两次哈希防并发变化，但写出后下次普通构建可只替换 APK。现有收尾任务没有让旧旁车自动失效。此现象不能用来判断是哪个人在何时执行了什么命令，也不证明 APK 损坏。

**建议** 保持同一变体单路径合同。在分发与展示构建信息的读取端统一校验实际文件名、字节和 SHA-256，任一不符显示「安装包已更新，请重新核验」，禁止引用旧 Git 信息。写端在新的产物成功落定后更新或标记旧记录失效，将 JSON 作为最后提交点。写入期间的读者也必须验证摘要。Git 身份最好在构建输入冻结时记录，分离核验时的仓库状态。

**验收** 构建 A 并核验，再原位写入 B 且不导出。旧描述不可继续展示。分别在摘要替换前、替换后和 JSON 替换后模拟中断或换包。重验 B 后两个旁车与 B 一致，失败不得删除用户 APK 或制造第二份包。已有测试第 106 行情形会再跑导出，需补中间窗口。

**位置** `tools/android/export_android.py:79-90,110-135` · `apps/android/build.gradle.kts:1115-1121` · `ci/test/test_android_export.py:97-115,144-154` · `docs/doc-src/dev-core/android_validation.md:13-18`

### APK-02 · P1 · 实测 · ZIP 内 34.66 MiB 占位被计入文件长度

**影响** 用这个样本评估产品新增资源，会把构建产生的空闲区也归因于功能。若直接传原文件，用户仍需处理这些字节。

**证据** 从中央目录取各 `header_offset`，读取本地头中文件名长度与 extra，检查此批无 descriptor 标志，累加实际压缩长度后求与下一头之间的差。97 段间隙可完整解析为 630 个无名、零载荷的本地头及 extra，未归类剩余 0 B。最大一段起点 562,499,583，长 8,362,486 B，在 `resources.arsc` 前，不能把它算作资源表变大。Nightly 样本无此类空隙。仓库现有模式核验已区分条目载荷和文件长度，但两者相减还混有必要元数据。

**建议** 报表加 `gapBytes`、`headerBytes`、`signingBlockBytes` 三列。做相同提交、同一 Debug 配置、相同内容的独立输出目录全新打包与增量打包对照，记录哪些输入导致空洞变大。若复现，交付流程独立生成完整包，日常开发保留增量构建。不要在已签名文件上就地剪字节。增量写入是待验证的原因。

**验收** 每次对账总和严格等于文件长度。不同构建的有效条目路径和解压摘要逐项核对，允许已解释的构建元数据差异。再检测签名、16 KB 对齐、冷启动和安装耗时。若干净包没有减小，撤销该优化假说，保留测量列。

**位置** `tools/android/check_android_mode.py:8-23` · `tools/android/audit_android.py:458-463,481` · [97 段偏移在 gapDetails](evidence/apk.json)

### APK-03 · P2 · 优化实验 · 相同原生库与资源有 14.75 MiB 的压缩差额

**影响** 大头可在保留功能时独立试验。更强的压缩可能延长打包和安装解压时间，按渠道决定是否值得。

**证据** 同载荷 lib 59 项差 12,469,383 B，assets 1,442 项差 3,001,948 B，其他两类相同条目净差 0。`liblo-native-code.so` 一项差 5,911,668 B，Mihomo 差 1,714,560 B，ONNX 差 1,087,138 B，`subfont.ttf` 差 560,243 B。两份包的这些解压内容逐一同哈希。SHA 一致只证明这部分内容相同，未推定压缩器的具体参数。

**建议** 在现有 Nightly 验证通道对同版本输入冻结原生字节，分别测默认打包与经过验证的分发打包。维护 mmap 资产的 STORE 列表、子进程可执行输入哈希与现有装载方式。优先测大条目和压缩耗时。ZIP 内已压缩的 rootfs、ToolPkg 单独测跳过外层 DEFLATE 的 CPU 收益。

**验收** 回填按条目差额、构建墙钟、安装耗时、首次开文档和首次联网耗时。校验 ARM64、JNI、播放器、Office 与签名。以完整 APK 新实测净差为准，任何一项兼容失败就恢复原打包规则。

**位置** `apps/android/build.gradle.kts:622-640,1141-1148` · `docs/doc-src/dev-core/BUILDING.md:86-91,547-555` · [解压摘要与净差](evidence/apk_compare.json)

### APK-04 · P2 · 优化实验 · 先量化五套图标字形的保留成本

**影响** 用户看不到的图标族也可能增加下载、安装和类加载准备成本。但插件按名字找图标，粗暴裁剪会减少可选字形并使入口难辨认。

**证据** Debug 50 个 DEX 共 238,314 个类定义、1,516,404 个编码方法条目。直接解析 `class_data_item` 和 `code_item.insns_size × 2`，同一 DEX 内相同代码偏移只计一次。`androidx.compose.material.icons` 包含子包共 11,400 类、12,029,552 指令字节，占所计指令约 10.36%。非镜像的 filled、outlined、rounded、sharp、twotone 各有 2,132 类。后面三族约 7,282,486 指令字节。这里没有计算字符串、调试表和 ZIP 分摊，不能按该值承诺节省。扩展解析器反射 Filled 与 Outlined 两套，已有 keep 规则有实际消费者。

**建议** 只在 `-Pkiyori.nightly.r8=true` 的独立对照中测试。先生成各族保留原因和可达图，核查镜像字形、阅读和 WebToApp 的依赖，保留按名查找的全部公开契约。其余用不到的字形让优化器按可达性裁剪。若未来改为生成注册表，必须先明确第三方插件可请求的名称集合和兼容策略。

**验收** 同 SHA 下标准 Nightly 对照 R8 Nightly，配对 mapping 与 DEX，记录每个包类数、指令量、实包差。以真实 DSL 插件、抽屉及两种输入风格逐一验证常用、长尾、缺失、镜像和同名双风格图标，回测 JNI、序列化和动态资源。Debug 与 Release 的默认开关保持不动。

**位置** `apps/android/build.gradle.kts:547-549,573-585,1563` · `apps/android/proguard-rules.pro:118-120` · `apps/android/src/main/java/com/kiyori/ui/common/icons/MaterialIconNameResolver.kt:12-42` · `apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslScreen.kt:4603` · `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt:1001` · `apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/agent/AgentChatInputSection.kt:2447` · `buildSrc/src/main/kotlin/com/kiyori/buildlogic/NightlyOptimization.kt:4-15` · `docs/doc-src/dev-core/android_validation.md:51-68`

### APK-05 · P2 · 条件风险 · Ubuntu 检查核对了清单存在性，未比对入包清单内容

**影响** 如果实际打入 APK 的 manifest 与子模块源清单错配，打包检查可显示通过，使用者到首次配置终端才看到失败。

**证据** 源输入检查读取并校验源 manifest 和归档。APK 检查确认当前 rootfs 与 manifest 各一份、旧版缺席，只读归档并比较哈希。**本批 Debug 包两者实测完全一致**，清单摘要为 `420bb5bb30d59a24a2ea48618b065fd8c9baacae241cd7a727214ade80f6c1b8`。风险来自回归检查的覆盖范围。

**建议** 将 APK 内清单与源清单逐字节或按已声明的规范化策略比较，再以包内记录核对实际 filename、compressedBytes、sha256、schema、发行与架构。归档摘要以流式读取替代一次申请整个约 51 MiB 的缓冲区。沿用当前子模块锁定值。

**验收** 只改入包清单的一项、重复清单、混入旧归档、归档内容变化、正确样本分别作为五类离线夹具。错误要说清「源清单不符」或「归档不符」。不修改已安装终端。

**位置** `ci/script/check_ubuntu_apk_packaging.py:52-91` · `ci/script/check_ubuntu_rootfs_asset.py:27-45`

### APK-06 · P2 · 设计建议 · 将能延后准备的资源与必须离线可用的能力分清

**影响** 低存储用户、只想聊天的用户和离线工作者需求不同。移除内置资料会改变第一次在无网环境使用的能力，需单独产品决定。

**证据** `apktool.toolpkg` 约 25.71 MiB，内部四个 JAR 分别为 14,175,670、5,141,877、4,462,571、3,156,324 B（内层压缩长度）。Windows 网页导出模板 10.88 MiB，Android WebToApp 壳 7.98 MiB。三者合计约 44.57 MiB。Ubuntu 再加 51.31 MiB。这四项合计 95.88 MiB，表示包内位置总额。Windows ZIP 内的 Flutter DLL 是导出目标文件，导出流程正在使用它。将其认定为宿主残留会误删能力。

**建议** 先在设置和工具详情呈现「已内置」「需准备」「可清理的数据」及准确空间。只做体积优化时保留现行离线包。若批准另一种供给方式，优先研究低频、已有独立版本和安装入口的内容；对含可执行代码的工具、桌面模板和本地运行时先评估分发合同，不能用通用下载器自动拉取并执行。每项应支持显式准备、来源校验、中断继续、空间预检、离线导入及可逆清理，实际任务禁止隐式改用其他工具。

**验收** 空间不足、飞行模式、断点恢复、摘要错误、升级、旧任务持有资源、用户主动移除后重新进入分别测试。Agent 只获得可用性和准备动作，不能把未就绪回答成任务成功。统计首包、首次使用总流量、安装后净占用三种结果。未改变离线承诺前，保留原打包项。

**位置** `tools/example_packages/packages_whitelist.txt:38-45` · `buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/GenerateBundledToolPkgAssetsTask.kt:143-174,190-206` · `apps/android/build.gradle.kts:424-430,1311-1322` · `apps/android/src/main/java/com/kiyori/feature/chat/components/ExportDialogs.kt:749-765,806-817` · `libraries/webtoapp/build.gradle.kts:72` · `ci/script/check_ubuntu_apk_packaging.py:63-84`

## 容易误判的体积来源

| 现象 | 复核结果与处理 |
| --- | --- |
| 同名或相似的 FFmpeg 库 | 播放与剪辑有各自的符号、命名与编解码能力要求。先读 `apps/android/build.gradle.kts:959-1058`，不要通过删除名字相似的 SO 做瘦身。 |
| 超分工具带有压缩的运行时 | 三个独立执行文件加 `assets/image_processing/` 约 16.69 MiB。私有依赖在运行时校验后展开。`buildSrc/src/main/kotlin/com/kiyori/buildlogic/tasks/PrepareRealSrRuntimeTask.kt:51-82`、`apps/android/src/main/java/com/kiyori/runtime/imageprocessing/RealSrRunner.kt:142-160,188-210`、`apps/android/src/main/java/com/kiyori/data/imageprocessing/RealSrModels.kt:122-126` 显示它有独立装载目录和全局文件锁，不等同于可合并的共享库副本。 |
| OCR 和 ONNX 在多个模块重复声明 | Debug 包只有一份 `libonnxruntime.so`。宿主与阅读同时用到。见 `apps/android/build.gradle.kts:1447-1451,1536-1537` 和 `libraries/reader/app/build.gradle.kts:225-229`。需按最终包以及实际模型能力判断。 |
| POI schema、字体、许可证等大量小文件 | 用长度和 CRC 初筛，之后对候选内容做 SHA-256。Debug 共 157 组相同内容，即使每组仅留压缩长度最小的一份，载荷最多少 984,176 B（0.94 MiB），且忽略了路径、归属和消费者。不能据此删许可证或名称不同的 schema。 |
| 又出现了语音资源 | `apps/android/build.gradle.kts:1145-1156` 已定义 Sherpa 双语模型的条件打包。不要把历史模型大小第二次列为当前节省。 |

## 复核契约

- 所有读取使用本机现有文件，在同次分析首尾核对 SHA-256 和文件状态。偏移账、重复摘要和 DEX 解析入口分别见 [apk_facts.py](evidence/apk_facts.py) 与 [apk_compare.py](evidence/apk_compare.py)。从仓库根用项目 Python 的 `-B` 参数执行，输出到终端，不解包到磁盘。后者刻意拒绝替换后的样本。
- `dex_detail.json` 使用相同的 `dex_counts` 算法，将分组从前 3 段展开到前 6 段。包统计按描述符归属，包含第三方与生成代码，方法计数含抽象或无指令体条目。对照版本中调试信息或内联可能改变结果。
- 建议开发记录使用同一提交、同一工具链、同一变体配对。记录 APK SHA、按路径的解压摘要、压缩长度、结构开销、安装前后磁盘变化、第一次与再次进入耗时，缺一项就只报告已测维度。
