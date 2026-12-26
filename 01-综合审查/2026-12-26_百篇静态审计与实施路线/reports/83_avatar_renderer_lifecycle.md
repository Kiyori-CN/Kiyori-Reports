---
id: "83"
wave: 14
title: "虚拟形象多后端渲染与情绪状态"
category: "离线媒体、模型与跨设备数据"
scope: ["apps/android/src/main/java/com/kiyori/runtime/avatar/", "apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt", "apps/android/src/main/java/com/kiyori/data/repository/AvatarConfigPersistence.kt", "apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt", "apps/android/src/main/java/com/kiyori/feature/assistant/", "apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt", "apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/", "apps/android/src/main/java/com/kiyori/ui/components/ManagedDragonBonesView.kt", "apps/android/src/main/java/com/kiyori/platform/logging/", "libraries/dragonbones/", "libraries/fbx/", "libraries/mmd/", "apps/android/src/test/java/com/kiyori/data/repository/AvatarConfigPersistenceTest.kt"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-blueprint-b-arch-deadcode-log", "20261226-wave0-deadcode-arch-docs", "20261226-wave0-perf-startup-apk"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 5
  p2: 3
verification_pending_items: 9
---

# 83 虚拟形象多后端渲染与情绪状态

[后端对照](#2-现状量化画像与热点分布) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [原码](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

先保护本地模型和映射，再确保用户最后一次选择决定下一帧。最直接的数据风险是同一文件夹能登记两个模型，删除确认却只点名其中一个。最容易漏验的渲染情形是已有 A 时切到加载较慢的 B，随后又选 A。即使渲染器已经有代次检查，最后一次选择仍可能丢失。

两库 main 与页首 SHA 一致。按两库 `AGENTS.md`、`CONTEXT.md:136-149,151-166` 和 `docs/doc-src/contracts/product_shell.md:133` 核对单一状态所有者、异步发布、隐私以及助手形象设置。只读 `git ls-files` 枚举产品树，`rg -n` 追 `createModel/createController/createRenderer/AvatarView`、各视图的 attach、pause、detach、release、模型更新与动作完成。再从设置选择器、语音请求向下反查，覆盖同类型复用、跨类型退场、关闭预览和加载失败。未运行项目、构建、测试、设备或网络，completed 只代表静态交付。

- 旧图 A–E 按上述路径、类名和 dragonbones 目录筛查。B 图 1444-1448 是设置组件依赖，2645 的 V060 明确保留占位。wave0 架构报告 385 和性能报告 146、270、686、2205 仅作目录及打包背景。`libraries/dragonbones/README.md:3,17-21` 可定位资产，实际 Android 视图以 `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:30-33,56-75` 的 GLSurfaceView 和 JNI 为准。保留资产、来源与许可，未复算包体。
- [18](18_memory_leaks_bitmaps_and_trim_memory.md) 第 86、101 行列了 WebP 静态解码与 FBX 纹理，[24](24_disk_cache_temp_files_and_storage_quota.md) 第 218、431 行列了目录操作，[34](34_null_safety_exceptions_and_date_locale_audit.md) 第 1785-1786 行列了反序列化点。F24-01/G185/W031 的手动缓存清理、F18-02/G136/W058 的阅读头像缓存均不负责形象目录。F35-02/03 对应 G272/273、W010 的提供方和模型配置日志，本篇只追新定位的情绪输入端。
- [41](41_cpp_native_libs_jni_and_16kb_audit.md) F41-05 → [46](46_synthesis_dedup_and_conflict_resolution.md) G322 → [50](50_synthesis_execution_work_orders.md) W069 已管原生单例销毁和查询。F41-07/G324 是预览桥空值、失败和资源交接，属 P2，50 未给独立 W。JNI 局部引用、异常和数组管理沿用原裁决。本文只另计可独立成立的宿主绑定、动作与错误投递等问题。按 [48](48_synthesis_redlines_and_compatibility_audit.md) R48-01 至 R48-10 核对，逐拟改文件查 50 和 51 起已归档篇第 5 章，交集见第 5 章。

## 2. 现状量化画像与热点分布

`git ls-files 'apps/android/src/main/java/com/kiyori/runtime/avatar/*'` 得 35 个 Kotlin 文件，共用层 13、实现层 22（工厂 3、六套模型/控制器/渲染器 18、glTF Surface 1）。加指定仓库、配置解码和情绪管理 3 个，核心检索 38/38。下表覆盖全部 6 种类型。扩展追踪两个 AvatarView 生产调用点、库层和日志出口，不把整棵宿主或第三方引擎算作逐行审计。对 `apps/android/src/test` 和 `apps/android/src/androidTest` 的 Kotlin 文件查 `runtime.avatar`、上述三类名、AvatarPreviewSection 和四个底层 View/Compose 名，仅命中 `apps/android/src/test/java/com/kiyori/data/repository/AvatarConfigPersistenceTest.kt:12-44,47-62,64-99` 的三项解码测试，未命中切换或释放用例。反射、黑盒间接测试和设备行为不在这个计数内。

### 从模型到视图

`apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:518-556,586-629,648-688` 由单例的六个扫描委托生成配置，切换可直接 A → B，中间没有强制发布 null。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarModelFactoryImpl.kt:18-31,146-303` 按实际配置创建六型，102 行仅默认示例 FBX 为空。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarControllerFactoryImpl.kt:24-75` 和 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarRendererFactoryImpl.kt:25-117` 各有六条分支。`apps/android/src/main/java/com/kiyori/runtime/avatar/common/view/AvatarView.kt:25-40` 只调用返回的渲染函数。没有对所有模型强制重建，故下表的复用风险以同一组合位置、同一后端、视图仍挂载为前提。

| 后端及模型输入 | 控制器与视图的真实更新 | 后台、旧帧及终止边界 |
| --- | --- | --- |
| DragonBones，`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/model/DragonBonesAvatarModel.kt:15-35` 三条资产路径 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/control/DragonBonesAvatarController.kt:36-88,115-146,220-222` 无模型键，委托库控制器排命令、写变换和查时长。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/view/DragonBonesRenderer.kt:29-43` 经 `apps/android/src/main/java/com/kiyori/ui/components/ManagedDragonBonesView.kt:58-95,128-134` 根据名称启动基础和随机层 | `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:148-175,267-305,319-353` 稳定 View，换模型清名和队列、入 GL，取名和消费命令分离，离场经控制器销毁。这里未订阅宿主暂停，连续绘制及每 16 ms 消费在保留组合时需要实测。构造有单活限制，不能并建第二个 View |
| FBX，`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/model/FbxAvatarModel.kt:7-20` 模型文件与声明动作 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/control/FbxAvatarController.kt:51-94,129-143,229-230` 记住模型、接收名称和时长、累加 nonce。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/view/FbxRenderer.kt:55-76,86-128` 刷新模型路径、动作、相机和发现监听器 | `libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt:315-342,382-422,424-460,729-737` GL 线程正常换模先退旧会话，新建失败多处销毁临时句柄，绘制先清屏，无时长时继续按经过时间采样。暂停不等于释放，86-90 行 detach 排队 release。迟到名称与旧像素分开验 |
| glTF，`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/model/GltfAvatarModel.kt:7-23` GLB 或 JSON | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/control/GltfAvatarController.kt:55-95,120-144,229-230` 维护发现结果与 nonce。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfRenderer.kt:53-74,84-127` 传入路径、动作、相机。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt:306-367,399-429` GLB 在 posted 加载内直接读，JSON 另起准备线程 | 同文件 226-275 暂停移除帧回调，detach 清 pending，仍需核实外部 ModelViewer 的释放责任。准备期间可继续绘旧模型。早期路径错误与准备失败只报错，加载体 catch 才销毁并清元数据。没有据此断言引擎泄漏 |
| MMD，`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/model/MmdAvatarModel.kt:7-36` 模型与动作文件 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/control/MmdAvatarController.kt:55-114,198-199` 按帧数估时，先置空再写动作。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/view/MmdRenderer.kt:55-76,86-116` 更新模型、动作、初始旋转和镜头 | `libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdGlSurfaceView.kt:43-53,77-100,155-186,224-244,254-290` GL 队列暂停、恢复、detach 销毁，重建重放请求。`libraries/mmd/src/main/cpp/Saba/Viewer/Viewer.cpp:332-350,522-525` 新模型可能先尝试旧动作，同名同循环已应用会直接返回，不能假定每次调用都重播 |
| MP4，`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/model/Mp4AvatarModel.kt:7-39` 路径由文件名及情绪表决定 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/control/Mp4AvatarController.kt:87-118,148-158,209-221` 有时长估计、结束回调和 nonce。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/view/Mp4Renderer.kt:43-87,89-127` 按 ID 持有静音播放器，按路径、循环、nonce 装载，更新能换 Player | 空路径停播清项，重置明确保留内容。新帧迟到或错误时要核旧画面。退出移除监听、stop、清项、release，但前三个播放器清理操作在同一 try 内，前序异常可跳过 release。无宿主 pause 订阅 |
| WebP，`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/model/WebPAvatarModel.kt:18-60` 文件和情绪映射 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/control/WebPAvatarController.kt:58-88,120-130,180-200` 有 nonce 与名称校验。`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/view/WebPRenderer.kt:59-117,119-166` 路径变化重新记忆 drawable，按 nonce 等重新解码，ImageView 会设新图 | 动图注册单次回调，退出注销并停止，异常清图。`apps/android/build.gradle.kts:500` 最低 API 26，26–27 静态以及 28+ 非动图没有动画结束回调。随宿主停留的组合未显式暂停该动图 |

### 两个入口与情绪链

`apps/android/src/main/java/com/kiyori/feature/assistant/components/AvatarConfigSection.kt:105-109,873-883,953-979` 选择、重命名和确认删除传单个 ID。`apps/android/src/main/java/com/kiyori/feature/assistant/viewmodel/AssistantConfigViewModel.kt:54-90,130-132,289-296` 合并四流后整份替换 UI，确实能清空模型。`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt:112-118,178,209-215` 在固定预览项外按模型给控制器加 key，折叠退出内容后控制器仍可留在外层。`apps/android/src/main/java/com/kiyori/feature/assistant/components/AvatarPreviewSection.kt:57-94,96-129` 首次仅装映射，编辑后预览变化项，并提供错误出口。

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:157-186,187-216,293-350,581-589` 角色卡和群组选择影响头像 URI，动画模型独立来自形象仓库。不能将换聊天卡推断成必换动画模型。`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:954-993,996-1039` 跳过首个已完成快照，思考或流中用持续 THINKING，完成消息按键去重再生成 sequence。`apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt:17-33,40-77` 取最后一个 mood 并规范化，内建映射优先，再按关键词推断。全屏先尝试触发名，再走情绪，单次时长可空。`apps/android/src/main/java/com/kiyori/runtime/avatar/common/control/AvatarController.kt:45-64` 不保证有时长。

## 3. 制度性与根因诊断

1. **配置身份和文件夹所有权不同。** `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:161-174,283-299,320-336,632-639` 按类型与路径识别来源。含 .webp 和 .mp4 的一个合法目录产生两个 ID。选择其中一个删除时只保护其 isBuiltIn，按目录递归删，按单个 ID 删登记。即使另一个处于当前播放，716-718 行也不会重选它。ZIP 的同名目标直接覆盖，单文件导入 911-923 的独立目录保护不能推广。另有独立读损坏路径，坏根、缺项和真正没有配置被压成列表后立刻重写，磁盘扫描只能还原文件，不能重建别名和映射。
2. **请求与加载开始使用不同的代次边界。** glTF 在 A 已提交、B 已排队或准备中时再次收到 A，会因 A 等于 current 直接返回。排队 B 没清，准备中 B 的 generation 没变，仍可进 loadModel。B 提交后若无新 update，可与选择 A 长期不符。B → C 已开始加载可淘汰旧结果是有效反证。暂时 detach 只清 pending，再 attach 时仍须核旧线程。FBX 的不同风险是 GL 线程把 A 的 info 投到主线程，执行时读取可能已换给 B 的监听器。B 随后加载成功可纠正，失败时则没有这次纠正。
3. **控制器、视图、原生对象不是同一个寿命。** 设置页 DragonBones 模型改变使控制器重建，视图仍可能复用。`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:283-303,319-351` 以 view 绑定，以 view 加 controller 消费，以 view 释放。新控制器没有被 setView，新控制器取名时走 `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesController.kt:67-86` 空视图分支，旧侧回调又在检查 continuation 前写名单。全屏则复用无键控制器，新模型无实例设置时 311-315 行跳过变换，可能沿用旧值。两种情况即便 GL 队列完全串行仍成立。
4. **成功、失败与完成缺少共同的接收者。** 三种 3D 渲染器按路径换错误状态，只有 factory 装错误监听，旧闭包可能向不再展示的状态写入。六条工厂分支都传空 onError，预览的现有错误出口只直接接到不支持类型。FBX、MMD、glTF 初次加载仍有本地文字，不能一概称为无提示。语音侧去重只管消息入队，控制器或开关变化会重跑旧 sequence。估时回到 IDLE 仅写控制器。WebP 静帧无结束通知，MMD 连续同名可因 StateFlow 合并两次赋值而被去重逻辑过滤。两者都不能用伪造固定时长纠正。
5. **停止与离场是两种操作。** 三个 3D factory 创建时直接 resume，观察器可处理后续事件，但在宿主已暂停时才挂载的情况另验。静音 MP4 仍设置 playWhenReady，WebP 有独立动图，DragonBones 还有随机命令。实际后台是否可见应看对应窗口，悬浮窗可能在主 Activity 后台仍可见。日志方面 `apps/android/src/main/java/com/kiyori/platform/util/AppLogger.kt:41` 经 `apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogger.kt:159-163,405-433` 先脱敏再交文件队列与系统日志。`apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogRedactor.kt:80-122` 替换特定模式，普通回复文本未被整体删除。日志开关、队列丢弃和系统采集影响最终留存，未读取任何真实记录。

## 4. 发现清单（Findings）

| 编号 | 等级 | 证据与触发 | 影响与已有保护 | 根因及修复入口 | 难度 | 红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F83-01` | P1 | `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:632-639,690-718,1081-1105,1119-1129` 同目录多类型删除或同名 ZIP 导入 | 删除一个 ID 可移除另一个模型实体，覆盖同名文件还可让同一路径继续展示旧帧。单 ID 确认和内置判断不足 | 仓库核共享目录、活跃使用和目标冲突，先暂存后结算。83-A → V83-01 | 高 | R48-02、06、07 |
| `F83-02` | P1 | `apps/android/src/main/java/com/kiyori/data/repository/AvatarConfigPersistence.kt:25-42,49-73` 与 `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:586-624,1149-1169` 异常或部分可读后加载 | 有效同级能读，自动写回可能永久丢掉异常记录及只在偏好里的映射 | 解码质量随读取结果交仓库，异常不得当空集提交。83-A → V83-02 | 中 | R48-03、06 |
| `F83-03` | P1 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt:172-180,261-275,371-425` 同 View 的 A → B → A | 旧 B 仍能提交模型、动画名和相机，准备失败也可能留下旧 A 帧。已有代次只在开始加载时递增 | 接受新选择即废止旧任务，提交绑定当前目标与挂载。83-B → V83-03 | 高 | R48-02、07 |
| `F83-04` | P1 | `apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt:112-118,178,209-215`、`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:267-278,319-351` 同型换模 | 设置侧控制器可失去视图和名单，全屏侧无设置时可沿用变换。清命令不重绑 | 区分视图所有权与控制器借用，交接只认当前绑定。83-C 与 W069 → V83-04 | 高 | R48-02、05 |
| `F83-05` | P2 | `libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt:453-460`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/view/FbxRenderer.kt:55-61,88-128`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarRendererFactoryImpl.kt:25-117` 监听换代或后端报错 | 旧发现可写给新 FBX 控制器，三种 3D 更新后的错误可能写入旧状态，预览回调收不到已支持后端错误 | 以实际请求限定监听和错误传递，保留本地提示。83-D → V83-05 | 中 | R48-02、03、05 |
| `F83-06` | P2 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:317-350`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:969-993,1019-1030`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/control/MmdAvatarController.kt:101-114` 换控制器或连续同名 | 同一 playOnce 在重启 effect 时重播，新 sequence 同名反可被合并。名称核对也无法区别旧结束通知 | 以消息序号消费一次，以播放 nonce 归还一次。83-E 与 62-C → V83-06、V83-07 | 中 | R48-02、05 |
| `F83-07` | P2 | `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/view/Mp4Renderer.kt:57-87,109-127`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/view/WebPRenderer.kt:79-118,139-147` 保留组合时暂停、换片或释放异常 | 有离场清理但不保证后台停播。播放器重置保留旧内容，前置异常可阻断释放。后台耗电和残帧时长待测 | 以宿主可见性决定运行，以实例独立收尾。83-E → V83-08 | 中 | R48-02、03 |
| `F83-08` | P1 | `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt:976-986`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt:61-76` 推断已完成回复 | 正文及解析键流入调试日志，通用凭据过滤不保证消除自由文本 | 源头只保留必要类别，沿用日志所有者。83-F → V83-09 | 低 | R48-03、08 |

## 5. 分阶段打磨与重构方案

### 第一阶段 · 保护已有资料与消息

- **83-A，形象仓库维护人，F83-01/02 → V83-01/02。** 独占 `apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt`、`apps/android/src/main/java/com/kiyori/data/repository/AvatarConfigPersistence.kt`、既有 `apps/android/src/test/java/com/kiyori/data/repository/AvatarConfigPersistenceTest.kt`、拟建 `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarStorageTest.kt`。第一提交区分 Absent、Complete、Partial、Unreadable。保留既有有效项读取及无效序号，不记录原文。异常时冻结该键的全量改写，所有保存入口复核读版本，沿原失败通道报告，不用空数组替换。第二提交在仓库串行化导入、刷新、删除和映射保存，取得完整来源快照，核目录在授权根内、非链接、无共享和未归还的渲染使用。当前模型先请求原宿主退场确认，无确认不删。由 83-D 在 AvatarView 接入仓库的使用登记，按视图代收回，必须等后端释放确认才结束最后一次使用。在此接口接通前，处于使用状态的目录只允许中止删除。共享或归属不明保留全部并明确失败。ZIP 同目录只暂存一次，异源重名不得覆盖，先验完整性，再按已有单件命名约束分配空目标。删除独占目录先同卷移存，确认偏好及选择提交后清理，失败恢复匹配原件，部分状态阻断继续操作。保留原路径、旧 ID、偏好键、历史 JSON 与用户映射，不批量迁移。回退先停写，恢复同次目录与偏好，未核对前不清暂存。
- **83-F，情绪解析维护人，F83-08 → V83-09。** 独占 `apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt` 和拟建 `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarEmotionPrivacyTest.kt`。去掉正文、原始触发键和可关联摘要输出，确有诊断需要仅记是否匹配内建类别。保留末标签、关键词次序、去标签接口和返回值。W010 只接日志断言。回退时撤新增诊断，保持原文输出关闭。

### 第二阶段 · 使挂载、加载和错误一致

- **83-B，glTF 视图维护人，F83-03 → V83-03。** 独占 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt` 和拟建 `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarLifecycleTest.kt`。用 desired 与 committed 分开记请求和实际模型。相同未变请求不重启。目标变更先递增代次和清 pending，再看是否可继续用已提交 A。post 和准备成功、失败均核 view、代次、目标及有效尺寸，detach 先作废，重新挂载仅按仍有效选择恢复。旧线程不可写共享最终文件，`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt:451-469,621-626` 的准备目录按本次临时任务隔离，仅清自己的无引用暂存。新目标未就绪时遮断旧帧，失败明确清当前投影，不能让错误更新旧控制器。确认 Filament 所有者的释放行为后才清借用缓冲，避免重复销毁。回退先停调帧、排空准备并保留原源文件。
- **83-C，形象宿主维护人，F83-04 → V83-04。** 独占 `apps/android/src/main/java/com/kiyori/ui/components/ManagedDragonBonesView.kt`、`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt` 和拟建 `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarBindingTest.kt`。全屏以模型身份隔离控制器，空设置按已存在的设置页默认值初始化，映射和变换完成再接动作。随机层与手势都绑定当前 controller 和模型，停用或离场取消。该文件的 F83-06 消费接线也由 83-C 合入，后续悬浮模式专题只交断言。严禁简单地以模型 key 重建单活 View。
- **既有 W069 只接 83-C 的绑定差量。** `libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt`、`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesController.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/dragonbones/control/DragonBonesAvatarController.kt` 和 `libraries/dragonbones/cpp/JniBridge.cpp` 仍全部归 W069。由 View 生命周期持有唯一原生实例，旧控制器解除借用时不得走现有会 destroy 的 setView(null)。换绑先作废旧回调、队列和触摸代理，再将同一 View 交给新控制器，绑定完成后才装载和取名。回调先核 view、绑定代、模型代和有效请求再写名单。真正离场只由已登记的持有人串行销毁，保留单实例和 JNI 查询保护。暂停不能把可能等待 GL 的父类暂停操作排给同一 GL 线程自等。若交接失败，停止该视图并显示原失败入口，按宿主、绑定、原生依赖逆序撤回，保持 W069 的销毁保护。
- **83-D，渲染工厂维护人，F83-05 → V83-05。** 独占 `apps/android/src/main/java/com/kiyori/runtime/avatar/common/factory/AvatarRendererFactory.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/common/view/AvatarView.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarRendererFactoryImpl.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/view/FbxRenderer.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfRenderer.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/view/MmdRenderer.kt` 与拟建 `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarErrorTest.kt`。内部工厂传入带当前模型身份的 onError，错误只在匹配请求上送一次，沿预览已有通用文案，原始路径和异常不入日志。三端优先按模型身份隔离 AndroidView，注册监听和释放覆盖同一实例，旧监听置空且已排队消息也校验身份。FBX 每个实例只接一个模型的发现结果，不在 A 的实例上挂 B 的监听；同一模型重组不重复加载。`libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt` 保留给 41-I/G324，本单不写。glTF 复用路径即使上层换 View 仍由 83-B 保证。全屏接到错误由 83-C 显示已有失败文案，禁止另选模型。回退先断开回调、停旧实例，再成组撤工厂接线。

### 第三阶段 · 动作消费与释放

- **83-E，形象播放维护人，F83-06/07 → V83-06/07/08。** `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/view/MmdRenderer.kt` 的动作接线只交 83-D 合入。本单独占 `apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/control/MmdAvatarController.kt`、`libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdGlSurfaceView.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/control/Mp4AvatarController.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/control/WebPAvatarController.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/view/Mp4Renderer.kt`、`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/view/WebPRenderer.kt`、拟建 `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarMotionTest.kt` 与 `apps/android/src/androidTest/java/com/kiyori/runtime/avatar/AvatarVisibilityTest.kt`。首先复用 `apps/android/src/main/java/com/kiyori/runtime/avatar/common/state/AvatarState.kt:13-19` 的 nonce，每次 MMD 请求单次更新，以同一 GL 队列内一次受检操作执行必要的清动作再播放。因 `libraries/mmd/src/main/cpp/Saba/Viewer/Viewer.cpp:346-350,538-559` 也会去重，单改 Kotlin 比较不足。仅复用既有显式清空语义，清空失败不得伪报已播放，不改 JNI 描述符。MP4 绑定媒体项和请求序号，WebP 回调捕获所属 drawable 及序号，循环、过期和已完成事件不再回闲置。静帧沿用静态显示，无动画结束时不捏造时长。
- **复用 62-C 与 83-C 的持有边界。** [62](62_multimodal_attachment_binding.md) 第 5 章 62-C 独占 `apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/viewmodel/FloatingFullscreenModeViewModel.kt`，只接 `consumeIfCurrent(sequence, binding)` 与完成判据。由原 VM 记录一次请求是否已消费，持续状态可再投，跨模型、停用或旧会话不得重新领取单次请求。83-C 在控制器就绪后领取，替代旧 effect 直接重放，回闲置需匹配当前序号与绑定，估时及真实结束只允许首个有效完成。无时长也不可重复领取。保留原触发优先级，处理取消时不写新代。
- 83-E 另将 MP4 播放器纳入装载键，新模型首帧前清旧内容。按实际窗口可见、宿主可运行且已挂载驱动现有播放，暂停冻结，恢复只接续同代，API 26–27 保持静帧。解绑 PlayerView 和监听后，独立 finally 保证 release 一次，停止、清项失败也报告。WebP 先撤回调再停本次图。83-D 负责三种 3D 初始态和生命周期观察，83-C 配合 W069 停命令与绘制，汇总验收交 83-E。回退先拒绝新动作，清退设备资源，再撤播放、宿主和 VM 增量，不能恢复过期命令。

## 6. 兼容性、风险与红线核对表

| 约束 | 维持与停止条件 |
| --- | --- |
| R48-01、05 身份与协议 | 自有 APK 0.1.0/1、库 0.1.0、com.kiyori、com.ai.assistance.operit namespace、历史路由、兼容入口、AIDL/JNI 名称、参数、空值、回调和协议不变。禁止新增原生接口或以重建绕过单实例 |
| R48-02、03 状态 | 仓库决定选择，宿主决定挂载，VM 持请求，控制器持动作，视图管理本实例资源。任何旧回调可写新代、无法明确显示失败、需要另选模型或重复播放即停合入 |
| R48-04、06、07 数据与来源 | 保留设置键、模型 ID、目录、历史记录、ObjectBox 版本及 UID 备份、离线模型、许可和本机输入。reader 不依赖 app，Nightmare 执行器及命名空间不动，webtoapp:shell 保持独立，上游与来源锁只读，terminal 只认父仓引用 |
| R48-08 至 10 交付 | 双语 README、历史证据、旧批次、受保护兼容文件、CI 和签名均冻结。不以机器缺少模型、本地 AAR 或受限工具推断缺陷。后续只在授权环境按唯一持有人顺序提交，现有 W 的范围不转让 |

## 7. 防退化制度与自动化守卫设计

在第 5 章各持有人自己的测试中记录匿名序号、事件类别、是否可见和资源计数，禁记正文、路径、原生指针或真实用户样本。以下为拟建断言，未接入 CI。

| 检查 | 正例 | 应拦截的反例 |
| --- | --- | --- |
| 83-A 存储前后清单 | 独占且已退租的目录只影响确认项，完整配置往返一致 | 多类型同源仍删、坏根被重写、操作中断后目录与偏好来自两次提交 |
| 83-B/C/D 带闸门的假准备器和主线程队列 | A → B 只发布 B，A → B → A 只保留 A，真实离场销毁一次 | 按加载开始发号、旧回调取最新监听器、借用者更换就销毁单例、仅刷新错误状态却不换监听 |
| 83-E 事件顺序 | 一次请求最多接受一次，一次有效完成最多复位一次。两次同名请求有不同 nonce | 重组或开关重播、旧完成覆盖新动作、结束和估时各回闲置一次、后台窗不可见仍提交帧 |
| 83-F 日志 | 合成文本与内建标签处理结果维持原义 | 普通合成正文或自定义键出现在任一调试出口，即使通用脱敏器已运行也失败 |

## 8. 后续实测与 `verification_pending` 清单

以下命令均从产品根执行，须另获验证授权和可用 Android 工具链。设备项使用 `apps/android/build.gradle.kts:509` 的 AndroidJUnitRunner，测试类位于第 5 章拟建文件，当前均不存在。须使用隔离测试数据和获许可离线模型，未具备前提不得报告通过。

| 编号 | 状态 | 追溯与前提 | 建议命令 | 样本、通过与失败 |
| --- | --- | --- | --- | --- |
| V83-01 | verification_pending | F83-01 / 83-A，拟建，隔离设备存储 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarStorageTest` | 独占、共用 WebP/MP4、同名 ZIP、使用中和中断各一次。通过为独占按确认提交，其余无越界写且冲突明示。兄弟文件消失、旧内容被覆盖或返回假成功均失败 |
| V83-02 | verification_pending | F83-02 / 83-A，已有三例，待补仓库写入替身 | `.\gradlew.bat :app:testDebugUnitTest --tests com.kiyori.data.repository.AvatarConfigPersistenceTest` | 合法旧记录、缺项、混合数组、坏根及真正空配置。有效项读回且异常原文未变、正常写可用才通过，异常刷新后覆盖或错误冻结正常保存均失败 |
| V83-03 | verification_pending | F83-03 / 83-B，拟建，有 Filament 的设备 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarLifecycleTest` | A 为 GLB，B 为延迟 JSON，分别阻塞 post 和准备完成；再试 B 失败、重挂及正常 A → B。最终视图、动画名单、帧标签都属最后目标且无旧写才通过，旧 B 发布或失败仍示前模即失败 |
| V83-04 | verification_pending | F83-04 / 83-C 与 W069，拟建，单活库和两份不同动作表 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarBindingTest` | 不延迟销毁时设置同型换模、全屏有设置转无设置、预览折叠和双宿主竞争。当前控制器独享名单和变换，真实离场一次退登记，拒绝第二实例有明确反馈才通过。错绑或抢占即失败，另保留 V41-05 |
| V83-05 | verification_pending | F83-05 / 83-D，拟建，六型可用且可控回调队列 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarErrorTest` | 初次和换模后分别注入后端错误，再放行旧 FBX 发现结果。当前错误一次可见、重组无重复、旧名称不写入才通过，空回调、错误错投或原始路径外显均失败 |
| V83-06 | verification_pending | F83-06 / 83-E、83-C、62-C，拟建，虚拟消息序列 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarMotionTest#consumeOnce` | 首快照、思考、末标签、无标签、单次完成后换模及停启。持续动作可恢复，单次同序号不复播才通过。旧请求重领或新消息被旧完成复位即失败 |
| V83-07 | verification_pending | F83-06 / 83-E 与 83-D，拟建，MMD、MP4、动静 WebP | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarMotionTest#sameNameRestart` | 连发两次同名，第一回调延迟、估时和结束交换次序。第二次从头播放且仅本代可完成，静帧不伪造时长才通过。缺第二次起播、重复复位或旧回调抢先清空均失败 |
| V83-08 | verification_pending | F83-07 / 83-E 与 83-C/D，拟建，API 26–27 和 28+，具备所需 ABI | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarVisibilityTest` | 六型各试前后台、已暂停时挂载、仍可见悬浮窗、跨类型退场、MP4 换片失败及 stop 抛错。不可见稳定后无新增帧，可见窗正常，释放每实例一次才通过。旧帧被当新片、后台继续提交或 release 缺失均失败 |
| V83-09 | verification_pending | F83-08 / 83-F，拟建，仅合成输入与隔离日志捕获 | `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.kiyori.runtime.avatar.AvatarEmotionPrivacyTest` | 多标签、自定义触发和普通文本启停文件日志。推断结果相同且调试出口无合成原文或触发键才通过，任一命中即失败。禁止读取历史真实日志 |

### 可核验源码摘录

#### F83-01 · scanUserAvatarDirectory

`apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:634-638`

```kotlin
        return modelFolders.flatMap { folder ->
            delegates.values.flatMap { delegate ->
                val isBuiltIn = isPathFromAssets(folder.path)
                delegate.scanDirectory(folder, isBuiltIn)
            }
```

每个目录会经过全部委托。同一授权目录同时含 WebP 和 MP4 时，应按共享来源处理。

#### F83-01 · deleteAvatar 的实体范围

`apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:702-705`

```kotlin
        val modelDir = File(folderPath)

        val deletionSucceeded = if (modelDir.exists()) {
            modelDir.deleteRecursively()
```

递归删除以目录为单位，而 712–718 行只移除目标 ID。删除前必须确认该目录独占且没有活跃使用。

#### F83-01 · importAvatarFromZip 的目标目录

`apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:1122-1125`

```kotlin
                    val sourceDir = File(sourcePath)
                    if (sourceDir.exists()) {
                        val targetDir = File(userAvatarDir, sourceDir.name)
                        sourceDir.copyRecursively(targetDir, true)
```

同名目录允许覆盖。重复导入需先确定目录归属，不能靠后续重新扫描恢复被替换的文件。

#### F83-02 · loadConfigsFromPrefs 的异常返回

`apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:1160-1164`

```kotlin
            result.configs
        } catch (e: Exception) {
            AppLogger.e(TAG, "Error parsing avatar configs from JSON", e)
            emptyList()
        }
```

失败返回与未保存配置同形。验收应检查失败后原偏好仍可恢复。

#### F83-02 · loadAvatars 的刷新写回

`apps/android/src/main/java/com/kiyori/data/repository/AvatarRepository.kt:618-623`

```kotlin
        val finalConfigs =
            (mergedFromDisk + preservedPrefs)
                .distinctBy { config -> avatarSourceKey(config) ?: "id:${config.id}" }

        _configs.value = finalConfigs
        saveConfigsToPrefs(finalConfigs)
```

合并与去重后直接写回，部分有效的解码结果也经过这里。只有读入完整时才可替换完整列表。

#### F83-03 · GltfSurfaceView.setModelPath

`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt:172-176`

```kotlin
    fun setModelPath(path: String) {
        val normalizedPath = path.trim()
        if (normalizedPath.isEmpty() || normalizedPath == currentModelPath || normalizedPath == pendingModelPath) {
            return
        }
```

A 已显示且 B 待完成时再选 A，提前返回没有撤掉 B。此时即使最终目标不需重载，旧请求也应失效。

#### F83-03 · beginModelLoad 的准备结果检查

`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/gltf/view/GltfSurfaceView.kt:410-414`

```kotlin
                val prepared = runCatching { prepareGltfModelForLoad(sourceFile) }
                post {
                    if (generation != modelLoadGeneration || !isAttachedToWindow) {
                        return@post
                    }
```

检查能屏蔽已被下一次加载超越的任务。第 400 行才递增代次，因此还要覆盖只改变选择、未开始新加载的情况。

#### F83-04 · KiyoriAvatarSettingsPage 的控制器键

`apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt:114-117`

```kotlin
        uiState.currentAvatarModel?.let { model ->
            // createController 是 @Composable 且各实现内部以 remember(model) 复用控制器；
            // 以模型作为 key 明确归属，避免重组时错误复用其它模型的渲染资源。
            key(model) { avatarControllerFactory.createController(model) }
```

模型改变能换掉控制器。固定预览项不在这一层 key 内，需另核同一个 View 的控制器绑定。

#### F83-04 · DragonBonesViewCompose 绑定与消费

`libraries/dragonbones/src/main/java/com/dragonbones/DragonBonesView.kt:319-323`

```kotlin
        LaunchedEffect(viewInstance) { controller.setView(viewInstance) }

        // This robust, single-instance effect handles the command queue processing.
        // It's decoupled from recomposition and safe from race conditions.
        LaunchedEffect(viewInstance, controller) {
```

绑定只依赖视图，命令消费另依赖控制器。旧控制器退借、新控制器取名与真实离场销毁应分别验证。

#### F83-05 · FbxRenderer 的 update

`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/fbx/view/FbxRenderer.kt:114-119`

```kotlin
            update = { view ->
                surfaceViewState.value = view
                view.setOnAnimationsDiscoveredListener { animationNames, durationMillisByName ->
                    fbxController.updateAnimationMetadata(
                        discoveredAnimations = animationNames,
                        durationMillisByName = durationMillisByName
```

复用时重新设置发现监听器。旧任务投递的名称若到达新控制器，可能改写该模型的可选动作。

#### F83-05 · FBX 的 loadPreviewAssets

`libraries/fbx/src/main/java/com/ai/assistance/fbx/FbxGlSurfaceView.kt:455-460`

```kotlin
        currentModelPath = modelPath
        requestedModelPath = modelPath
        textureSlots = loadTextureSlots(handle, info)
        mainHandler.post {
            onAnimationsDiscoveredListener?.invoke(info.animationNames, info.animationDurationMillisByName)
        }
```

投递的任务捕获本次 info，回调执行时才取监听器。将旧消息延后到下一次绑定，名单和时长都不得跨代。

#### F83-05 · AvatarRendererFactoryImpl.createRenderer 的 MP4 分支

`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/factory/AvatarRendererFactoryImpl.kt:61-66`

```kotlin
                        Mp4Renderer(
                            modifier = modifier,
                            model = mp4Model,
                            controller = controller,
                            onError = { }
                        )
```

支持类型成功建出渲染器也可能在后续加载时失败。空回调不能通知原预览入口，另外五个分支同验。

#### F83-06 · FloatingFullscreenScreen 的动作效果键

`apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:317-321`

```kotlin
    LaunchedEffect(voiceAvatarController, isVoiceAvatarEnabled, viewModel.voiceAvatarMotionRequest.sequence) {
        val controller = voiceAvatarController ?: return@LaunchedEffect
        if (!isVoiceAvatarEnabled) {
            return@LaunchedEffect
        }
```

即使序号不变，换控制器或重新启用仍会启动这段效果。只应重建持续状态，不应重复领取已消费的单次请求。

#### F83-06 · MmdAvatarController.playAnimation

`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mmd/control/MmdAvatarController.kt:106-111`

```kotlin
        _state.value = _state.value.copy(
            currentAnimation = null,
            isLooping = false
        )
        _state.value = _state.value.copy(
            currentAnimation = animationName,
```

两次紧邻写入之间的空值可能未被收集。同名重播要由明确序号驱动，不能依赖看到中间帧。

#### F83-06 · MmdGlSurfaceView 内的 setAnimationState

`libraries/mmd/src/main/java/com/ai/assistance/mmd/MmdGlSurfaceView.kt:169-173`

```kotlin
        if (requestedAnimationName == normalizedAnimationName &&
            requestedAnimationLooping == isLooping
        ) {
            return
        }
```

同名同循环直接返回。即使 Kotlin 侧发起重播，还需核原生同值去重是否使它失效。

#### F83-07 · Mp4Renderer 的 onDispose

`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/mp4/view/Mp4Renderer.kt:65-70`

```kotlin
        onDispose {
            try {
                exoPlayer.stop()
                exoPlayer.clearMediaItems()
                exoPlayer.release()
            } catch (_: Exception) {
```

前序 stop 或清项抛错会绕过 release。暂停和离场应分别验证，清理失败仍要尝试释放。

#### F83-07 · WebPRenderer 的动图启动

`apps/android/src/main/java/com/kiyori/runtime/avatar/impl/webp/view/WebPRenderer.kt:115-117`

```kotlin
                        drawable.registerAnimationCallback(animationCallback)
                    }
                    drawable.start()
```

动画解码后直接启动。第 139–147 行的清理以 effect 退出为界，保留组合时应验证实际可见性。

#### F83-08 · AvatarEmotionManager.analyzeEmotion

`apps/android/src/main/java/com/kiyori/feature/floating/ui/pet/AvatarEmotionManager.kt:61-62`

```kotlin
    fun analyzeEmotion(text: String): AvatarEmotion {
        AppLogger.d("AvatarEmotionManager", "分析情感 - 原始文本: $text")
```

解析开始前就把输入交给调试日志。只用合成内容核对输出最小化，不能推定现场已落盘。
