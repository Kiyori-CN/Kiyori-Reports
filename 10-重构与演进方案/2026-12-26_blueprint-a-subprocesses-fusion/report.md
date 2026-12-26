# 施工图 A · 阅读、图片生成、应用工坊冷启动与跨进程外观融合

从首个消费者反推准备时点，按四阶段拆分 13 组实施与验收单元。阅读先保护构造期读取，生成先取证，工坊区分入口与真实首批。外观由宿主设计层提供只读资源和不可分割的渲染结果。

## 观察范围与基线

- 架构评审 · 20261226-blueprint-a-subprocesses-fusion
- 2026-12-26T14:50:00\+08:00
- Codex · gpt-6.3-astra · local
- 68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净
- 复核 Wave 2.1、2.2A 的 A01–A06、A08、A10、B05、B12 以及三个工具的 23 项 P1/P2。
- 同目录 blueprint.md 给出逐步方案、调用点、测试与独立撤回条件。

## 未检查的范围

- 未改产品、上游快照、打包模板或资料库目录。未执行 Gradle、运行时基准、设备、发布与入库。
- Wave 2.2B/C 与 Wave 3.2A 的其他服务、APK 布局及进程归属调整另案。

## 用户与 Agent 场景

- 宿主冷启与再次进入、升级与后台抢先唤醒
- 诊断与语言切换、数据库首发、跨进程广播和同 ID 替换

## 推荐处理顺序

- RA1
- RA2
- RA3
- NA1
- NA2
- NA3
- WA1
- WA2
- WA3
- WA4
- WA5
- XA1
- XA2

## 交付边界

本批次为实施提案。先通过各阶段单测及生成源对照，再串行构建，并按同源对照记录设备分位数。各项验收均为目标。

## 不变量

阅读库只消费纯接口。图片生成保留原 MainActivity、HarnessViewModel、执行器和命名空间。工坊独立模板不链接宿主。包名、版本、Schema 和跨进程键保持。

## 审查记录

### RA1 · P1 · 阅读配置首读和组件准入分开交付

:reader · 优化 · 重大 · 设计建议 · 成本高 · 回归风险高

**影响对象**　开发者、Agent

**场景**　工具箱书架、升级和媒体服务并发冷启

**操作步骤**　1. 工具箱书架、升级和媒体服务并发冷启  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　App 首读等待 DataStore。attach 在 Intent 之前取语言，CacheBookService、HttpReadAloudService 等在构造期已要网关。

**预期行为**　慢首读不丢写、不重入 Koin、不重复迁移。受控书架路径 Main 不等首值，前台通知及时。

**影响**　服务抢跑或 Provider 早到可造成未安装读取与死锁。

**证据**　源码 · App 首读等待 DataStore。attach 在 Intent 之前取语言，CacheBookService、HttpReadAloudService 等在构造期已要网关。 · main@68fc7760 静态复核 · Wave 0 · A01  
　设计评审 · 在隔离 appCtx 上共享一代首读。保留 overlay 及原配置发布次序。只有构造期和外部入口全部闭合才启用私有书架准备页。 · blueprint.md · Phase 1

**位置**　libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:51-74 · cause  
　libraries/reader/app/src/main/java/io/legado/app/App.kt:101-145 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/App.kt:178-197 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/embedded/LegadoReaderRuntime.kt:15-26 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:234-309 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt:61-68 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/help/config/AppConfigStore.kt:77-81 · related\_logic  
　libraries/reader/app/src/main/AndroidManifest.xml:114-134 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/base/BaseComposeActivity.kt:58-90 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/api/ReaderProvider.kt:84-115 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/service/CacheBookService.kt:62-63 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/service/HttpReadAloudService.kt:130-135 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/base/BaseActivity.kt:68-70 · related\_logic

**修改建议**　在隔离 appCtx 上共享一代首读。保留 overlay 及原配置发布次序。只有构造期和外部入口全部闭合才启用私有书架准备页。

**验收标准**　慢首读不丢写、不重入 Koin、不重复迁移。受控书架路径 Main 不等首值，前台通知及时。

**未验证**　verification\_pending · 工具箱书架、升级和媒体服务并发冷启。需实施后单测、构建和设备对照。

### RA2 · P1 · 恢复玻璃高段并按正文弹层需求采样

:reader · 优化 · 重大 · 设计建议 · 成本高 · 回归风险中

**影响对象**　开发者、Agent

**场景**　宿主发送 70，正文只显示固定菜单

**操作步骤**　1. 宿主发送 70，正文只显示固定菜单  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　协议上限 70，阅读解码上限 60。菜单固定实色，路由仍录制正文。

**预期行为**　61 和 70 原值保留，缺省为 42/18/16/20。普通正文不挂菜单采样层。

**影响**　解码偏差可见，提前拆源会影响朗读分配和配乐。

**证据**　源码 · 协议上限 70，阅读解码上限 60。菜单固定实色，路由仍录制正文。 · main@68fc7760 静态复核 · Wave 0 · R01-01 R02-01  
　设计评审 · 从 ReaderHostAppearance 取缺省值，按 RoleCast 和 BgmScene 是否可见以及效果模式挂源，第四阶段补齐实时门控。 · blueprint.md · Phase 1

**位置**　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:115-123 · cause  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:252-264 · cause  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:288-301 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt:120-153 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:170-178 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:271-280 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:194-205 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:164-178 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:214-221 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:727-735 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:829-844 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:867-875 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBar.kt:91-92 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBar.kt:194-205 · related\_logic  
　docs/doc-src/contracts/legado\_md3\_reading.md:89-96 · contract  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookScreen.kt:506-525 · related\_logic

**修改建议**　从 ReaderHostAppearance 取缺省值，按 RoleCast 和 BgmScene 是否可见以及效果模式挂源，第四阶段补齐实时门控。

**验收标准**　61 和 70 原值保留，缺省为 42/18/16/20。普通正文不挂菜单采样层。

**未验证**　verification\_pending · 宿主发送 70，正文只显示固定菜单。需实施后单测、构建和设备对照。

### RA3 · P2 · 阅读大字、字段和独立触控

:reader · 优化 · 一般 · 设计建议 · 成本中 · 回归风险中

**影响对象**　开发者、Agent

**场景**　窄屏切换样式、作者检索、质量筛选

**操作步骤**　1. 窄屏切换样式、作者检索、质量筛选  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　样式默认等分，作者与来源高度不一，筛选直接使用填充字段。内部聊天入口有独立分支。

**预期行为**　大字四项可达，长短按互斥，筛选值原样传递，嵌入聊天仍交宿主。

**影响**　误改独立分支无法改善宿主聊天。

**证据**　源码 · 样式默认等分，作者与来源高度不一，筛选直接使用填充字段。内部聊天入口有独立分支。 · main@68fc7760 静态复核 · Wave 0 · R02-02 R02-04 R02-05 R02-06  
　设计评审 · 测量后滚动，按 48dp 分配点击，保留筛选事件与遮罩。仅在独立聊天支路改回底部按钮。 · blueprint.md · Phase 1

**位置**　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt:57-86 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt:52-76 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt:143-176 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoHeaderComponents.kt:694-715 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt:33-33 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt:868-903 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt:449-478 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/SmallPlainButton.kt:17-37 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:786-813 · related\_logic

**修改建议**　测量后滚动，按 48dp 分配点击，保留筛选事件与遮罩。仅在独立聊天支路改回底部按钮。

**验收标准**　大字四项可达，长短按互斥，筛选值原样传递，嵌入聊天仍交宿主。

**未验证**　verification\_pending · 窄屏切换样式、作者检索、质量筛选。需实施后单测、构建和设备对照。

### NA1 · P1 · 将退出诊断交给准备任务，VM 只认领一次

:nightmare · 优化 · 重大 · 设计建议 · 成本高 · 回归风险高

**影响对象**　开发者、Agent

**场景**　长 trace、旋转、准备失败后重试

**操作步骤**　1. 长 trace、旋转、准备失败后重试  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　加载页之后的 VM 仍同步取证。pending 带清理和已读副作用，refreshModels 也影响线索。

**预期行为**　Main 调用 pending 为零，正常无报告也只读一次，旧 Intent 不重放。

**影响**　乱序会吞掉异常证据，错误重放可重新执行操作。

**证据**　源码 · 加载页之后的 VM 仍同步取证。pending 带清理和已读副作用，refreshModels 也影响线索。 · main@68fc7760 静态复核 · Wave 0 · A02  
　设计评审 · 保留原 VM 构造方式，用进程级准备结果跨旋转，诊断 IO 完成后方可构造，构造成功才确认交付。 · blueprint.md · Phase 2

**位置**　libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/CrashReport.kt:277-318 · cause  
　libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/HarnessViewModel.kt:9865-9869 · related\_logic  
　tools/nightmare\_mobile/ui\_adaptation.py:274-282 · related\_logic  
　tools/nightmare\_mobile/ui\_adaptation.py:112-137 · related\_logic  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt:16-36 · related\_logic  
　libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/MainActivity.kt:255-273 · related\_logic

**修改建议**　保留原 VM 构造方式，用进程级准备结果跨旋转，诊断 IO 完成后方可构造，构造成功才确认交付。

**验收标准**　Main 调用 pending 为零，正常无报告也只读一次，旧 Intent 不重放。

**未验证**　verification\_pending · 长 trace、旋转、准备失败后重试。需实施后单测、构建和设备对照。

### NA2 · P1 · 模块语言覆盖准备、抽屉、设备和日志

:nightmare · 优化 · 重大 · 设计建议 · 成本高 · 回归风险高

**影响对象**　开发者、Agent

**场景**　独立语言与宿主不同，快速切换并遇写失败

**操作步骤**　1. 独立语言与宿主不同，快速切换并遇写失败  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　生成适配固定浅色窗口。偏好同步 commit，部分文字位于宿主 Chrome。

**预期行为**　主线程无语言 commit，失败不重建，八组资源键与格式一致，宿主语言不变。

**影响**　提交失败也可能改变进程内偏好读值，跨窗口会泄露未确认选择。

**证据**　源码 · 生成适配固定浅色窗口。偏好同步 commit，部分文字位于宿主 Chrome。 · main@68fc7760 静态复核 · Wave 0 · B05 A10 N01-01 N01-03  
　设计评审 · 单写者 IO 提交，确认值驱动模块 Resources。按昼夜配起始色，保留原语言选项和导出布尔组合。 · blueprint.md · Phase 2

**位置**　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareLocales.kt:14-25 · cause  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt:43-59 · related\_logic  
　tools/nightmare\_mobile/integration.py:198-202 · related\_logic  
　libraries/nightmare/upstream/app/src/main/java/com/abrah/nightmare/ui/SettingsScreen.kt:1096-1104 · related\_logic  
　tools/nightmare\_mobile/ui\_adaptation.py:38-42 · cause  
　libraries/nightmare/upstream/app/src/main/res/values/themes.xml:6-9 · related\_logic  
　libraries/nightmare/upstream/app/src/main/res/values/colors.xml:5-5 · related\_logic  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationStartup.kt:30-61 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:248-268 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:347-372 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:592-612 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:638-652 · cause  
　docs/doc-src/architecture/nightmare\_mobile.md:73-74 · contract  
　docs/doc-src/architecture/nightmare\_mobile.md:93-94 · contract  
　tools/nightmare\_mobile/ui\_adaptation.py:210-219 · related\_logic  
　tools/nightmare\_mobile/ui\_adaptation.py:639-649 · related\_logic  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:221-254 · cause  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:389-401 · cause  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationDesign.kt:69-88 · related\_logic

**修改建议**　单写者 IO 提交，确认值驱动模块 Resources。按昼夜配起始色，保留原语言选项和导出布尔组合。

**验收标准**　主线程无语言 commit，失败不重建，八组资源键与格式一致，宿主语言不变。

**未验证**　verification\_pending · 独立语言与宿主不同，快速切换并遇写失败。需实施后单测、构建和设备对照。

### NA3 · P2 · 设置目录用稳定键和共享行

:nightmare · 优化 · 一般 · 设计建议 · 成本中 · 回归风险中

**影响对象**　开发者、Agent

**场景**　可选性能分类消失或 RTL 返回

**操作步骤**　1. 可选性能分类消失或 RTL 返回  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　手写点击行和固定左右箭头与现有分类状态并存。

**预期行为**　移除分类无越界，返回只退一层，草稿保留。

**影响**　按索引复用可能把草稿交给其他分类。

**证据**　源码 · 手写点击行和固定左右箭头与现有分类状态并存。 · main@68fc7760 静态复核 · Wave 0 · N01-02 N01-04  
　设计评审 · 保留选中键、页面 Back 及 SaveableStateProvider，替换行分隔和局部返回图标。 · blueprint.md · Phase 2

**位置**　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:527-574 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:579-588 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:674-679 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:501-517 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:550-559 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:579-589 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt:319-329 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:110-115 · related\_logic

**修改建议**　保留选中键、页面 Back 及 SaveableStateProvider，替换行分隔和局部返回图标。

**验收标准**　移除分类无越界，返回只退一层，草稿保留。

**未验证**　verification\_pending · 可选性能分类消失或 RTL 返回。需实施后单测、构建和设备对照。

### WA1 · P1 · 按真实入口仲裁工坊语言

:webtoapp · 优化 · 重大 · 设计建议 · 成本高 · 回归风险高

**影响对象**　开发者、Agent

**场景**　宿主语言与工坊保存值相反，快捷方式先起

**操作步骤**　1. 宿主语言与工坊保存值相反，快捷方式先起  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　应用委托同步取语言早于首页，首页与组合又重复应用。枚举没有 ms/id。

**预期行为**　带快照首页同步等待为零，无快照与预览语言保持原义。ms/id 全量翻译独立待验。

**影响**　错误推断入口会闪中文或改变桌面快捷方式行为。

**证据**　源码 · 应用委托同步取语言早于首页，首页与组合又重复应用。枚举没有 ms/id。 · main@68fc7760 静态复核 · Wave 0 · A03 A10  
　设计评审 · 只在主工作台分支预读，首个文字消费者按入口接入。以有效代际串行去重语言和引导写入。 · blueprint.md · Phase 3

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/HostLanguage.kt:20-38 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/i18n/LanguageManager.kt:61-96 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/WebToAppApplication.kt:90-106 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt:53-59 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt:94-105 · related\_logic  
　tools/webtoapp/integration.py:153-157 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppLauncher.kt:11-18 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/MainActivity.kt:196-205 · entry  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:219-238 · related\_logic  
　apps/android/src/main/res/xml/locales\_config.xml:2-10 · related\_logic

**修改建议**　只在主工作台分支预读，首个文字消费者按入口接入。以有效代际串行去重语言和引导写入。

**验收标准**　带快照首页同步等待为零，无快照与预览语言保持原义。ms/id 全量翻译独立待验。

**未验证**　verification\_pending · 宿主语言与工坊保存值相反，快捷方式先起。需实施后单测、构建和设备对照。

### WA2 · P1 · 从数据库首发投影项目页

:webtoapp · 优化 · 重大 · 设计建议 · 成本高 · 回归风险高

**影响对象**　开发者、Agent

**场景**　从空查询快速输入再清空

**操作步骤**　1. 从空查询快速输入再清空  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　两层空列表无法区分加载，摘要首个空查询也要防抖。手动排序另读全量快照。

**预期行为**　虚拟时间 0/299/300 ms 判定通过，无假空态，部分可见重排保留隐藏项。

**影响**　丢失全集会写错自定义顺序。

**证据**　源码 · 两层空列表无法区分加载，摘要首个空查询也要防抖。手动排序另读全量快照。 · main@68fc7760 静态复核 · Wave 0 · A04  
　设计评审 · 真实首批与分类和排序恢复汇合，空白零等待，非空 300 ms。单状态携带总数、可见列表及请求身份。 · blueprint.md · Phase 3

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:161-183 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:48-55 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:87-93 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:169-176 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:480-482 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1134-1168 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/viewmodel/MainViewModel.kt:137-159 · related\_logic

**修改建议**　真实首批与分类和排序恢复汇合，空白零等待，非空 300 ms。单状态携带总数、可见列表及请求身份。

**验收标准**　虚拟时间 0/299/300 ms 判定通过，无假空态，部分可见重排保留隐藏项。

**未验证**　verification\_pending · 从空查询快速输入再清空。需实施后单测、构建和设备对照。

### WA3 · P2 · 分离日志初始化和 Node 会话停止

:webtoapp · 优化 · 一般 · 设计建议 · 成本中 · 回归风险高

**影响对象**　开发者、Agent

**场景**　日志超额，预览销毁后立即重开

**操作步骤**　1. 日志超额，预览销毁后立即重开  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　日志启动枚举和首写同步。端口释放回调 join，另一支 GlobalScope，普通停止消息没有请求身份。

**预期行为**　Main 日志目录枚举和停止等待均为零，旧租约不释放新端口，未确认不标已停。

**影响**　进程共享目录与端口复用都可能造成跨实例误删或误停。

**证据**　源码 · 日志启动枚举和首写同步。端口释放回调 join，另一支 GlobalScope，普通停止消息没有请求身份。 · main@68fc7760 静态复核 · Wave 0 · A08 B12  
　设计评审 · 按两个独立补丁推进。沿用序列写线程，Node 只定向停止并核对回执与死亡代际。 · blueprint.md · Phase 3

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/logging/AppLogger.kt:87-120 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/logging/AppLogger.kt:525-537 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/LoggingStartup.kt:8-13 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/startup/AppStartupManager.kt:22-32 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/WebToAppApplication.kt:113-135 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:172-191 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:19-19 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:1705-1705 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/webview/WebViewActivity.kt:1842-1842 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeRuntime.kt:124-135 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeServiceClient.kt:177-189 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeService.kt:91-105 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/nodejs/NodeService.kt:354-360 · related\_logic

**修改建议**　按两个独立补丁推进。沿用序列写线程，Node 只定向停止并核对回执与死亡代际。

**验收标准**　Main 日志目录枚举和停止等待均为零，旧租约不释放新端口，未确认不标已停。

**未验证**　verification\_pending · 日志超额，预览销毁后立即重开。需实施后单测、构建和设备对照。

### WA4 · P1 · 首页浮层同源并统一项目动作

:webtoapp · 优化 · 重大 · 设计建议 · 成本高 · 回归风险中

**影响对象**　开发者、Agent

**场景**　大字、横屏与三键导航

**操作步骤**　1. 大字、横屏与三键导航  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　FAB 与正文采样容器为兄弟，外层 padding 后子层仍读导航栏。动作行固定等宽。

**预期行为**　FAB 与底栏同一源且不自录，末项可触，17 处工具调用保持。

**影响**　Inset 重复量与帧耗时需要设备证据。

**证据**　源码 · FAB 与正文采样容器为兄弟，外层 padding 后子层仍读导航栏。动作行固定等宽。 · main@68fc7760 静态复核 · Wave 0 · W01-01 W01-02 W01-03 W01-04  
　设计评审 · 将嵌入 FAB 放入 overlay，实测胶囊占位，首页消费一次 inset，动作按可用宽换行，工具行复用宿主。 · blueprint.md · Phase 3

**位置**　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:441-474 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:580-590 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt:68-113 · cause  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:281-302 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:364-376 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt:501-518 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:172-185 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt:71-114 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:369-389 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:579-589 · cause  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:294-302 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:309-329 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1991-2006 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:2025-2047 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:2059-2078 · cause  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:253-276 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1570-1593 · entry  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1817-1842 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:2135-2170 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:138-150 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:379-389 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt:217-233 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1594-1687 · entry  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1763-1788 · entry

**修改建议**　将嵌入 FAB 放入 overlay，实测胶囊占位，首页消费一次 inset，动作按可用宽换行，工具行复用宿主。

**验收标准**　FAB 与底栏同一源且不自录，末项可触，17 处工具调用保持。

**未验证**　verification\_pending · 大字、横屏与三键导航。需实施后单测、构建和设备对照。

### WA5 · P1 · 构建、签名、预览和弹层使用宿主插槽

:webtoapp · 优化 · 重大 · 设计建议 · 成本高 · 回归风险中

**影响对象**　开发者、Agent

**场景**　密钥库导入、构建、预览、AI 往返

**操作步骤**　1. 密钥库导入、构建、预览、AI 往返  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　口令共享可见性，主按钮受挤压，六个面板直建弹层，跨工具聊天顶栏不同。

**预期行为**　四字段独立，禁用态无触发，关闭只一次。独立 shell 无宿主引用。

**影响**　直接替换弹层可能绕过禁止关闭或触发双回调。

**证据**　源码 · 口令共享可见性，主按钮受挤压，六个面板直建弹层，跨工具聊天顶栏不同。 · main@68fc7760 静态复核 · Wave 0 · W02-01 W02-02 W03-01 W03-02 W04-01 W05-01 W06-01  
　设计评审 · 适配器精确替换，保持签名流程、原开关触感、三向关闭限制和独立模板，宿主接紧凑栏。 · blueprint.md · Phase 3

**位置**　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:428-435 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:468-545 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:623-631 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:750-761 · cause  
　docs/doc-src/contracts/webtoapp\_packaging.md:13-21 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:374-376 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:633-651 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:804-844 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:939-955 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:1247-1265 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppScreen.kt:252-285 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppScreen.kt:854-901 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/WtaCreateFlowScaffold.kt:39-58 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/OfflinePackPreviewScreen.kt:54-85 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/codepreview/HtmlPreviewActivity.kt:109-144 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateOfflinePackScreen.kt:55-60 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt:174-187 · related\_logic  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/AgentPanel.kt:60-90 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateGalleryAppScreen.kt:424-440 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/plugin/PluginSurface.kt:347-365 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/plugin/PluginSurface.kt:694-703 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/LongPressMenu.kt:44-61 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/LongPressMenu.kt:417-432 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:65-69 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:299-310 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:239-250 · related\_logic  
　tools/webtoapp/integration.py:22-42 · related\_logic  
　tools/webtoapp/integration.py:258-274 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostAiChatActivity.kt:240-241 · cause  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostAiChatActivity.kt:259-326 · cause  
　apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:261-320 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaControls.kt:112-144 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:53-78 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:751-760 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:187-231 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:239-277 · cause

**修改建议**　适配器精确替换，保持签名流程、原开关触感、三向关闭限制和独立模板，宿主接紧凑栏。

**验收标准**　四字段独立，禁用态无触发，关闭只一次。独立 shell 无宿主引用。

**未验证**　verification\_pending · 密钥库导入、构建、预览、AI 往返。需实施后单测、构建和设备对照。

### XA1 · P1 · 按宿主只读根和完整指纹解析外观

宿主设计层与三工具 · 优化 · 重大 · 设计建议 · 成本高 · 回归风险高

**影响对象**　开发者、Agent

**场景**　同 ID 替换、损坏、删除及只换字体

**操作步骤**　1. 同 ID 替换、损坏、删除及只换字体  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　两个进程包装 filesDir。现有查包可走恢复写入，指纹差异用于强制刷新。阅读多个组合回调直接解析。

**预期行为**　用户包组合栈文件操作为零，三进程命中同一有效包，旧代发布和子进程恢复写入为零。

**影响**　根不一致影响取包仍待实证，按 ID 读旧缓存可能复活删除包。

**证据**　源码 · 两个进程包装 filesDir。现有查包可走恢复写入，指纹差异用于强制刷新。阅读多个组合回调直接解析。 · main@68fc7760 静态复核 · Wave 0 · A05 A06  
　设计评审 · 先测规范根相等性，复现后接受限只读目录。按完整输入与本地代际在后台校验，整帧发布。 · blueprint.md · Phase 4

**位置**　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:929-934 · cause  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:794-806 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppContext.kt:23-36 · related\_logic  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/NightmareContext.kt:28-44 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:122-152 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:119-151 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:158-166 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:541-554 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:881-896 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:171-222 · cause  
　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:28-46 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt:70-109 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:537-558 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:740-766 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriThemePackValidator.kt:226-242 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:390-412 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/theme/ThemeComponents.kt:279-286 · related\_logic

**修改建议**　先测规范根相等性，复现后接受限只读目录。按完整输入与本地代际在后台校验，整帧发布。

**验收标准**　用户包组合栈文件操作为零，三进程命中同一有效包，旧代发布和子进程恢复写入为零。

**未验证**　verification\_pending · 同 ID 替换、损坏、删除及只换字体。需实施后单测、构建和设备对照。

### XA2 · P1 · 统一实时玻璃门控与传统弹层

宿主设计层与三工具 · 优化 · 重大 · 设计建议 · 成本高 · 回归风险中

**影响对象**　开发者、Agent

**场景**　省电热切换和强制深色

**操作步骤**　1. 省电热切换和强制深色  
　2. 核对所列源码，执行施工图对应测试和设备矩阵。

**当前行为**　阅读自绘采样和绘制未贯通省电，传统弹层用系统极性。宿主已有实时判定。

**预期行为**　省电与减少透明效果下生产消费同步关闭，退出注销，连续着色无叠加。

**影响**　仅停消费仍有采样成本，只关生产会出现透明无底。

**证据**　源码 · 阅读自绘采样和绘制未贯通省电，传统弹层用系统极性。宿主已有实时判定。 · main@68fc7760 静态复核 · Wave 0 · R01-02 R01-03 R01-01 W01-01  
　设计评审 · 进程内共享监听，ReaderChrome 投影布尔值，传统弹层按同帧角色重着色并保持单拉柄。 · blueprint.md · Phase 4

**位置**　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:179-190 · cause  
　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:30-57 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt:31-45 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppScaffold.kt:71-110 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/topbar/TopBarLiquidGlass.kt:28-56 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/topbar/TopBarLiquidGlass.kt:115-116 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/AppFloatingActionButton.kt:100-113 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/ReaderSettingsPage.kt:235-248 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/ReaderSettingsPage.kt:343-356 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/main/MainScreen.kt:286-293 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/main/MainScreen.kt:546-554 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/main/MainScreen.kt:697-702 · cause  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:115-123 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:288-296 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:92-99 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:167-185 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:114-134 · cause  
　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:30-45 · cause  
　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:62-85 · cause  
　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:88-110 · cause  
　libraries/reader/app/src/main/java/io/legado/app/base/BaseBottomSheetDialogFragment.kt:31-36 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt:131-136 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt:232-234 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:252-264 · cause  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:288-301 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt:120-153 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:170-178 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:271-280 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:194-205 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:164-178 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:441-474 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:580-590 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt:68-113 · cause  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:281-302 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:364-376 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt:501-518 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:172-185 · related\_logic

**修改建议**　进程内共享监听，ReaderChrome 投影布尔值，传统弹层按同帧角色重着色并保持单拉柄。

**验收标准**　省电与减少透明效果下生产消费同步关闭，退出注销，连续着色无叠加。

**未验证**　verification\_pending · 省电热切换和强制深色。需实施后单测、构建和设备对照。

## 验证边界与剩余风险

- 静态复核无法证明设备首帧、进程根目录实际命中、通知时限、翻译完整性与 GPU 成本。verification\_pending。
- 新增入口和只读资源接入分别受调用链闭合与错根复现门槛约束。未声明已修复。

## 关联批次

- 20261226-wave0-perf-startup-apk
- 20261226-wave0-dsh-ui-gaps
