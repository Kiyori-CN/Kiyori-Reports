---
id: "52"
wave: 11
title: "阅读翻页手势、仿真卷页与取消结算"
category: "阅读器交互与渲染"
scope: ["libraries/reader/app/src/main/java/io/legado/app/feature/reader/", "libraries/reader/app/src/main/java/io/legado/app/ui/book/read/", "libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt", "libraries/reader/app/src/test/java/io/legado/app/feature/reader/", "libraries/reader/app/src/androidTest/java/io/legado/app/feature/reader/"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-blueprint-a-subprocesses-fusion", "20261226-blueprint-d-dsh-ui-gaps"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 2
  p2: 2
verification_pending_items: 6
---

# 52 阅读翻页手势、仿真卷页与取消结算

同一次翻页有两个可以提交的时刻，动画自然结束和下一指按下。正常情况下，两者共用一份待提交方向，先消费的一方会清空它。需要优先堵住的缺口发生在这两个时刻之前。重排可能只停掉动画，拖动中的自动翻页可能先把当前页推进，之后旧手势仍可作用于新窗口。

导航　[范围](#1-审计目标范围前置基线与扫描方法) · [量化](#2-现状量化画像与热点分布) · [根因](#3-制度性与根因诊断) · [发现](#4-发现清单findings) · [工单](#5-分阶段打磨与重构方案) · [红线](#6-兼容性风险与红线核对表) · [守卫](#7-防退化制度与自动化守卫设计) · [实测](#8-后续实测与-verification_pending-清单) · [摘录](#可核验源码摘录)

## 1. 审计目标、范围、前置基线与扫描方法

两库 main 的 HEAD 与页首一致。按 `CONTEXT.md:69,136-143`、`docs/doc-src/contracts/legado_md3_reading.md:8-24,89-96,164`，正文页和进度属同 APK 独立阅读进程，画布负责手势和转场。用合成三页 A、B、C 指代页表相邻项。验收单位是从捕获到终止的一次操作。有效操作最多一次调用翻页宿主，取消或失效为零次，宿主拒绝时不得把动画终点当作已移动。

- 以 `git ls-files` 对 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/` 下的 `core/transition/**/*.kt`（含直属文件）、`components` 和 `platform` 下的 googlecurl、ioscurl 两树及 ReaderCanvasSurface、ReaderPageNavigator、ReaderGestureSettingsPolicy 三文件取并集。test、androidTest 用同一目录规则和对应 Test 后缀。两份 curl 的 LICENSE.txt 仅作为来源边界，不计 Kotlin。另对 main 搜 `ReaderCanvasSurface(`、`completeComposePageTurn`、`composePageTurns`、`PageAnimChanged`，上溯入口并追踪回调。控制器、路由、设置页和模型是旁证，未加到 36 份分母。
- 旧批 `04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md:261-263` 点名画布体量，建议手势留宿主。核对 `work/20261226-blueprint-a-subprocesses/blueprint.md:129,173,181` 的 R02-01 背景采样和 `work/20261226-blueprint-d-ui-gaps/blueprint.md:78-80` 的样式交互。按 [48](48_synthesis_redlines_and_compatibility_audit.md) F48-02 的 A 单写、D 补验执行。其余 B/C/E 图未命中上述画布或路由、控制器文件名。此次不拆大文件，不改采样或样式设置。
- 对照 [46](46_synthesis_dedup_and_conflict_resolution.md) 与 [50](50_synthesis_execution_work_orders.md)。F09-05/G068 是书架 Back，F13-05/G101/W072 是反馈与位移总控，F14-01/G105/W074 是书架派生，14 的 V14-09 已列翻页帧采样，F18-02/G136/W058 涉及头像和底图缓存。此处补的是正文操作归属和绘制终止。51 的文本偏移、系统返回、触感与缓存预算均不计入本题。
- 只读查符号、逐行核分支和历史报告。未运行脚本、构建、测试、设备或网络。没有设备帧、发生率、内存曲线和耗时结论，completed 只表静态交付完成。

## 2. 现状量化画像与热点分布

| 热点 | main Kotlin 文件 | JVM / 设备测试文件 | 检查深度 |
| --- | ---: | ---: | --- |
| core/transition 直属 | 6 | 9 / 0 | 方向、时长、提交、回滚、滚动、自动和图层，含 ReaderPageTransition.kt 279 行 |
| Google 几何、栈与绘制器 | 3 | 1 / 1 | 72、136、79 行，核双页准备、就绪、端点和关闭 |
| iOS 算法、栈、操作与绘制器 | 24 | 3 / 1 | 21 个算法文件加栈、操作、绘制器。重点核识别、松手、帧等待与 391 行 EGL 适配，未逐顶点验证网格 |
| 画布、导航与手势设置 | 3 | 2 / 0 | 3,931、292、28 行。重点核身份、热路径窗口、输入分派、快照和边界 |
| 合计 | 36 | 15 / 2 | 对两组测试分别用 `rg '@Test\b'` 计 128 / 3 个匹配行。未换算运行用例、通过率或覆盖率 |

真实入口只有一处生产调用。全 main 命中画布声明和调用各一次。`libraries/reader/app/src/main/java/io/legado/app/ui/main/MainNavGraph.kt:967-976,1050-1054` 用两个 ViewModel 记住控制器。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:181-186,626-641,674-688,701-711,735-752,770-774` 取会话窗口，短空窗保留上一可读窗，排版错误独立，尺寸传回控制器，页码前后回调和外部 Flow 送入画布。设置入口 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReaderMoreActionsSheet.kt:455-476` 允许选择九种模式与沿用默认。实际模式由 `libraries/reader/app/src/main/java/io/legado/app/model/ReadBook.kt:1859-1861` 和 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderPageTransition.kt:6-29` 解析。

| 后端和输入 | 真实结算位置 | 已有保护及边界 |
| --- | --- | --- |
| 覆盖 0、滑动 1、淡入 4、视差 8 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:573-635,1540-1556,1704-1795` | 共用位移或透明度，动画完毕由 finishPageTurn 提交。淡入传 0 速度和 0.1 进度阈值，不读末次方向 |
| 仿真 2 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:546-556,668-677,1393-1409,1680-1703,2308-2312,2398-2429` | 角点揭开与匀速收尾分开，反向交换底页和揭示页。几何退化已有同两页绘制，缺邻页在更早处返回 |
| iOS 6 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/components/ioscurl/IosCurlTurn.kt:50-68,85-112,123-162,175-190` | 手动识别必须 Ended 且方向相符。自动点翻走 automatic，预热与收尾最多各等 30 个帧时钟信号，动画本身不写页码 |
| Google 7 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:198,610-635,1660-1679` 和 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/components/googlecurl/GoogleCurlPageStack.kt:51-56,72-101,104-133` | 等待上限也是 30 个帧信号，无目标时画当前页并通知就绪。ready 只解除等待，不提交。帧时钟停摆时没有墙钟上限 |
| 无动画 5 与滚动 3 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:567-572,678-707,720-749,1500-1538` | NONE 同步消费后复位。滚动无动画只跳过点击插值，仍算保留一行的步距。滚动惯性每帧取新窗，可合法多次跨页，不能按一次分页限制 |

检索 test 与 androidTest 未见 `ReaderCanvasSurface(` 或 `completeComposePageTurn(` 直接调用。`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/transition/ReaderPageTransitionTest.kt:58-62,115-149,235-252` 已测忙态、锁向、反向和取消。`libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigatorTest.kt:136-152,363-425` 已测窗口回声、连续返回、占位和业务邻章。`libraries/reader/app/src/test/java/io/legado/app/feature/reader/components/ioscurl/IosCurlTurnTest.kt:112-178` 覆盖冷启动、密度、第二指和端点。未发现这些单测组合验证同一画布重排后下一指的回调次数。未据此排除从整应用间接进入的测试。

## 3. 制度性与根因诊断

### 操作身份和绘制身份的差别

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/model/ReaderPage.kt:5,358-370` 的页号只含章号和章内页序，尺寸及 layoutRevision 另存。`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:947-975,1813-1827` 允许时间、朗读等仅改视觉 revision，同几何替换会继承布局代。快照键已经同时含两代和尺寸（`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:2466-2479,2492-2504`）。待提交方向只绑页号，拖动到松手才取该号。这使旧手势不能准确回答它最初在翻哪一页。

### 正常链、取消和连续输入

1. `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/gesture/ReaderGestureSettingsPolicy.kt:5-7,16-19,27` 用原始像素正值或平台阈值，拖选另算。画布 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1021-1055,1177-1205,1315-1343,1379-1418` 在 DOWN 先结上次已决定的翻页，达到阈值再仲裁书签、滚动和横翻。iOS 另由 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ioscurl/gesture/CurlPan.kt:181-238` 判定，识别前的异指会失败。
2. `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderPageTransition.kt:104-126,179-224` 从捕获点计算位移，锁定方向，反拖到原点以上只能钳回零。除淡入与 iOS 外，末个非零横向增量优先于进度与速度。反拖时不改翻另一页，短距离同向可提交属现有语义。画布 1181-1182、1447-1465、1540-1559 对被消费或丢指取消。若循环用 break 正常退出且仍在拖动，finally 和其后 release 都可能请求取消收尾，后者先停前 Job，二者均不挂提交方向。不能据两处调用判作双提交。
3. `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:517-542,557-573,591-595,1033-1049` 在调用宿主前清方向和起点，正常收尾与再按中断只能先到先消费。正常收尾的 null 返回清位移，返回不同页时保留末帧待组合。窗口优先级见 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:47-53`，允许同页重包。画布 852-880 清回声。已提交帧由 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderPageTransition.kt:76-86,132-140` 在目标或第三页出现后释放。这些保护均不能撤销已经交给宿主的进度。
4. `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/navigation/ReaderPageNavigator.kt:84-93,106-110,123-128` 把邻页和业务邻章分开。无二者时点按直接报边界，拖动不可用时不结算。控制器 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:2935-3001,3007-3012,3027-3054,3059-3094` 再按**当下**页表取相邻项，流式未齐时限制跨章，已到目标章不重复推进。缺邻页可请求装载或发占位，当前占位不能靠越界分支串向更远章。真实页才走 1189-1202 的进度、预取及朗读联动，不能用占位页位置覆盖上一章末尾。

### 绘制与资源所有者

- `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:378-386,2337-2361,2516-2571` 用会话图层，重绘代替换时清三项访问序缓存。未就绪不入池。三项只限池内条目，另有临时图片、输出和图层。2544 的 runCatching 会把捕获异常折为 null，Google 和 iOS 栈对 null 还会直接取图。外层显式重抛取消不能证明内层总是传播。并入同一画布清理，禁止取消后再取图。未实证平台取图一定抛出取消。
- `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/googlecurl/GoogleCurlRenderer.kt:26-40,59-78` 端点直接画对应位图，关闭仅断引用和 shader。栈第 72 行离开组合关闭。`libraries/reader/app/src/main/java/io/legado/app/feature/reader/components/ioscurl/IosCurlPageStack.kt:58-63,76-117,131-156,197-208` 释放上传时临时副本，不回收还可能被 Canvas 使用的输出。后端 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/platform/ioscurl/IosCurlRenderer.kt:113-115,150-167,343-387` 在 finally 尝试恢复原 EGL 绑定，关闭时清纹理、程序、surface、context 及回读引用。共享 display 不归每页独占。恢复和销毁的布尔结果未逐个断言，不能推出泄漏，也不能宣称真机释放成功。若方向未清，栈仍在组合时，onDispose 尚无机会执行。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| F52-01 | P1 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:350-374,517-530,557-558,861-879,1031-1049` | 已决定提交后同页号重排，动画被取消，下一次普通按下仍能提交旧方向。取消分支也可能残留位移 | 中断只终止 Job，待提交只核页号 | 中 | 需兼容设计 |
| F52-02 | P1 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:543-558,899-925,953-965,1021-1031,1083-1087,1379-1392,1540-1556` | 手动横拖尚未松手，自动翻页先换窗，旧手势可继续在新页上提交，跳过刚显示的页 | 捕获时未冻结原窗，结算时反取新起点 | 高 | 需兼容设计 |
| F52-03 | P2 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:638-665,720-749,789-799,815-831` | 同一画布内切换动画后，按键仍可能按旧模式走滚动步距、整页或旧卷页等待 | 长驻收集器直接调用旧模式闭包 | 低 | 否 |
| F52-04 | P2 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:638-647,1602-1609,1680-1704,2308-2312` | 业务有邻章但当前仅一页占位，仿真拖动使整层失去纸页和消息，直到撤销或换窗 | 把业务可翻等同于双页可绘 | 低 | 否 |

**F52-01 · 取消后下一指。** 以 A 为第 0 页，点 NEXT 已经填入 pending，结束帧之前拖动分屏边界。路由的 onSizeChanged 到 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:773-812,1344-1349,1418-1438,1821-1825` 可令新布局仍在第 0 页。条件是画布仍在组合、未切模式、期间没有中间的不同页号。365-373 的清理只停 pageMotionJob 并复位 iOS，873 又因同号不清 pending。下一指即使准备长按，1039 仍先走 completePendingTurn，宿主按新页表推进并可能记录进度。若是取消回弹，pending 方向已为 null，不误交，仍需归零过渡层。切模式已有较完整清理，页号改变已有保护，正常动画完成后也不再挂方向。修复须把布局失效与允许新按下加速结算分开，见 52-A/B、V52-01/02。

**F52-02 · 持续拖动与外部推进。** 菜单关闭且开启自动阅读，停在章中 A，横拖 NEXT 后保持按下跨过自动计时终点。路由 748-749、771 的暂停输入是菜单可见，交互通知接 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1997-1999,3308-3314` 的息屏计时。画布 917 只挡滚动运动，924 或 962 能先请求 B。若 B 已组合且尺寸和模式相同，pointerInput 不重启，横拖的 pending 起点尚未设置，873 的页号保护无从生效。再同向移动并松手，558 才把 B 写成起点，结算可再请求 C。这里是两个来源各发一次，不能推断同一回调被执行两遍。若首个自动请求遭拒或页尺寸变化，序列不一定成立。按键和语义动作的 802、817 也只看运动 Job，手持拖动时不一定有 Job。应把手势身份定在接管时，外部窗获胜后旧事件只可清理，见 52-A/B、V52-01/03。

**F52-03 · 按键切模式。** `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:402-403,2808-2841,2886-2909,3271-3281` 证明非菜单状态的 PAGE_DOWN 可经 keyPage 向同一 SharedFlow 发信号，条件是页表非空且 tryEmit 成功。切换选择走 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookViewModel.kt:1621-1623` 与控制器 2553-2555 重载内容。路由仍显示有效窗时并无按模式重建控制器的要求。外部 collector 只以 Flow 为键。已有速度、窗口、滚动无动画开关现读和模式退出清理，均未更新 dispatchTapAction 捕获的 transitionMode。由 SCROLL 切 NONE 后仍可能走 720 的步距与偏移，画面却进入分页分支。反向切换可能直接整页前进。新建画布或重新订阅后不存在这条旧闭包路径。用单一订阅现读整段分派，见 52-B、V52-04。

**F52-04 · 先有可读占位，后有可折邻页。** `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:1300-1307,2998-3001,3101-3122` 在当前章输入尚未取得时能发布只含 current 的非空窗。选一本已有目录、仍有下一章的书，此时可以满足 canTurnNext。即使已有常规邻章补位（1166-1187），占位自身也不外扩。仿真栈缺任一面直接返回，且 `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderViewportLayerPolicy.kt:4-9` 仅在滚动绘制固定背景。自动阅读关闭、没有覆盖层时，若停留至少一帧，根容器颜色仍在，消息和纸面不在。Google、iOS 在相同条件下保留当前内容，2406 的几何退化保护在此处尚不可达。若页表为空，宿主 2936 会拒绝，不能据此声称会跳章。只修展示分支，保留能交给宿主的合法边界，见 52-B/C、V52-05/06。

## 5. 分阶段打磨与重构方案

以下是建议写集，未动产品。52-A、52-B、52-C 的文件互斥，后序只消费前序接口。

| 阶段 / 唯一责任人 | 对应 | 独占写集与交付 | 回退 |
| --- | --- | --- | --- |
| Phase 1 · 52-A 阅读转场策略维护者 | F52-01、F52-02 → V52-01 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/core/transition/ReaderPageTransition.kt` 增加内部纯判定。拟增 `libraries/reader/app/src/test/java/io/legado/app/feature/reader/core/transition/ReaderTurnWindowTest.kt`。先将旧正常路径和负例固定，无新协程或存储 | 若改变原锁向、逐页时长或已提交帧释放，撤判定和对应新测，保留原测试 |
| Phase 2 · 52-B 阅读画布维护者 | F52-01 至 F52-04 → V52-02 至 V52-06 | `libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt` 为唯一生产集成文件。拟增 `libraries/reader/app/src/test/java/io/legado/app/feature/reader/ReaderTurnInterruptionTest.kt`、`libraries/reader/app/src/test/java/io/legado/app/feature/reader/ReaderTurnDispatchTest.kt`。依次合入失效、外部输入、单页展示三小步，各自运行定向用例 | 按展示、输入、失效逆序撤对应增量。终止在途画布再复测，不提交补偿翻页、不重写进度 |
| Phase 3 · 52-C 阅读绘制验证维护者 | F52-04、F52-01 → V52-05/06 | 拟增 `libraries/reader/app/src/test/java/io/legado/app/feature/reader/ReaderTurnStackTest.kt`。仅扩充 `libraries/reader/app/src/androidTest/java/io/legado/app/feature/reader/platform/googlecurl/GoogleCurlRendererDeviceTest.kt` 与 `libraries/reader/app/src/androidTest/java/io/legado/app/feature/reader/platform/ioscurl/IosCurlRendererDeviceTest.kt`，核反复准备、关闭及重建 | 隔离不可靠的新夹具，保留失败证据。实机出错退 52-B 对应增量，不能删旧断言换通过 |

### 交接接口与操作顺序

- 52-A 只比较值。建议 `sameOrigin(token, window, mode)` 核当前 id、layoutRevision、宽高、占位身份与模式。令 token 含每次接管递增的本地序号、原页、方向以及捕获时的目标身份。已有真实目标要求仍为同向同页且布局相符。原先缺页或为占位时，允许同一预期相邻章装载，章内流式尾页仅允许对应页就绪，继续交宿主决定能否移动。改变时间、电量或装饰 revision 不失效。不要把整窗引用相等作为条件。
- 52-B 仍由画布持有一个活动操作。新 DOWN 先对上一笔**已决定提交且同代**的操作执行 `takeForCommit(sequence, currentPageWindow())`，先摘除再回调。新手势用同步返回窗作起点。横拖接管时以 downWindow 核对现窗，按键或点翻以分派时的窗建同型操作。失效时先作废序号、清方向，再停运动和揭开 Job、复位 iOS 与就绪位、偏移、转场，令旧帧和旧 finally 按序号无操作。一次失效拖动直到抬手都不能重领，不能转成 tap。保留正常反向回弹和已提交末帧到达前的保留。未释放的 break 只走一次取消收尾，滚动跨页另走原折算。
- 自动操作已换窗则它的结果有效，禁止旧拖动继续提交。外部按键和语义动作共用现有忙态判定并覆盖已接管的手动横拖，不添加排队、重放或第二个订阅。用 `rememberUpdatedState` 持有含模式决策的最新分派函数，collector 收到事件才取函数。仅更新回调中的速度或 Flow 引用不足以修复。
- 双页齐备才进入 SimulationPageStack，缺页期间保留当前 ReaderPageCanvas 和同一动作，目标就绪后按身份重验。不得生成假页、改成另一动画或改业务 canTurn。捕获代码在协程取消时重抛 CancellationException，旧序号不得再发准备或发布位图。保留两种现有 renderer 的释放接口和已记录图层所有权，不加静默重试。
- W072 独占 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt`、W073 独占 `libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt`，本篇均只读。F51-06/07 的 51-E 持有 ReaderPageNavigator.kt 与 ReaderPageNavigatorTest.kt，52 仅提供边界样例并消费导航结果。W025 持有 ReadBook.kt。若 51-F 与本篇均需控制器配合，W072 合并 G060、G101 和两篇接口请求，重定位后单次接线。若需在宿主副作用前验证尚未回到 Compose 的页表变动，只向 W072 提交同一身份判据，涉及回调签名由 W073 配合原单一次接入，不再建写者。画布侧只能验证可见窗口和同步返回窗，不能宣称覆盖尚未发布的宿主内部修改。

## 6. 兼容性、风险与红线核对表

| 约束 | 本题落实及停止条件 |
| --- | --- |
| R48-01、02、03 | 维持自有 APK 0.1.0 / 1 和库 0.1.0。画布拥有瞬态，控制器与 ReadBook 持原页表、章节及进度。拒绝、取消和已交付分列。旧操作回写或重复提交即退 |
| R48-04、05 | 阅读禁止反依赖 app。保留 `com.kiyori`、历史 namespace、路由、兼容层、AIDL/JNI、协议及各 PageAnim 编号与像素阈值。Nightmare 原执行器和身份、WebToApp 上游与来源锁、独立 shell、终端 gitlink 不在写集 |
| R48-06、07、08 | 不改数据库、偏好、历史书签及备份，不动 ObjectBox 5.4.2、UID 与备份。离线书、许可、署名、双语 README、历史材料及两份 curl 许可证原样保留。忽略的本机输入不作缺陷 |
| R48-09、10 | 只用合成页号和计数，禁止输出真实正文、书名和路径。旧图与同名写集按完整路径重核，来源需复核的阅读文件仅作本地适配设计。设备与后续实施按授权另行验证，缺用例或缺现场保持待验 |

## 7. 防退化制度与自动化守卫设计

采用 `libraries/reader/app/build.gradle.kts:190-195` 已有 Robolectric、协程测试与 Compose JUnit4。参考 `libraries/reader/app/src/test/java/io/legado/app/feature/settings/manga/MangaConfigScreenTest.kt:34` 建可控帧钟。夹具注入同一外部 Flow、合成页窗和记录型前后翻回调，分别模拟同步返回、延后回声、null 拒绝、另一次发布。按帧记输入来源、原页与目标、序号、授权结果、回调次数、最终画面。只在测试内保留计数。

| 守卫 | 正例 | 必须能拦下的反例 |
| --- | --- | --- |
| 52-A 身份 | 装饰重包仍可提交，A→B→C 两笔各一次，外部跳 D 优先 | 仅凭同页号放行尺寸变化、占位变正文或目标替换。注入旧序号的结束通知能清掉下一笔也失败 |
| 52-B 时序 | 同向正常松手后立刻按下，只提交前笔一次。反拖或竞争取消回原页，无动画不依赖后继帧 | 取消后空白区 DOWN 写进度。A 上的手势在自动到 B 后又请求 C。切模式按键继续旧步距。失效后重领 |
| 52-C 可见性与资源 | 单面显示当前页、双面端点颜色正确。重建后两种 renderer 均可再次绘制并释放 | 截到纯底色或旧目标、把图层仍使用的图提前回收、未恢复进入前 EGL 绑定。捕获取消后仍二次取图也失败 |

将 V52-01 至 05 纳入阅读 JVM 回归清单，画布或任一卷页栈变动需覆盖对应异名套件。F02-07/09 的分池规则仍生效，定向成功后独立运行无过滤任务核对类名和 XML。不要合并带过滤的其他任务。设备渲染器验证独立列证，不能用 JVM 截图替代。

## 8. 后续实测与 `verification_pending` 清单

从产品根运行的候选入口见 `settings.gradle.kts:35,52-54`。J 需要具备工程规定的 JDK、Android SDK 和本地依赖，新增类须由相应工单先建，当前不存在。D 另需已授权的 Android 设备、有效 AndroidJUnit4 runner、GLES2 和可读回画面。以下均未执行，零发现测试、被跳过、缺环境或未到指定阶段都不通过验收。

| 验证单元 | 状态 | 前提、样本与建议命令 | 通过与失败判据 |
| --- | --- | --- | --- |
| V52-01 | verification_pending | F52-01/02 · 52-A。J，拟建 ReaderTurnWindowTest。800×1200 的 A/B/C，原页装饰重包、布局代加一、目标换章与同章占位转实页。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnWindowTest" --tests "*ReaderPageNavigatorTest" --tests "*ReaderCommittedTurnPolicyTest"` | 合法重包与预期邻章交接放行，旧布局、异目标和过期序号拒绝。反例放行或合法回声被挡即失败 |
| V52-02 | verification_pending | F52-01 · 52-B。J，拟建 ReaderTurnInterruptionTest。覆盖、滑动、视差、淡入、三种卷页在首帧、半程、结束前分别插入同号变宽、变高、仅布局代变化、切模式与新 DOWN。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnInterruptionTest" --tests "*ReaderPageTransitionTest"` | 同代中断或自然结束各一次，失效或取消零次，末帧到达后位移清零。空按推进、旧方向挂起或回闪失败 |
| V52-03 | verification_pending | F52-02 · 52-B。J，拟建 ReaderTurnInterruptionTest。自动阅读普通与墨水屏各在长拖中到点，另测外部按键、语义动作和被消费的 MOVE。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnInterruptionTest" --tests "*ReaderAutoPagePolicyTest" --tests "*IosCurlTurnTest"` | 自动 A→B 后旧 UP 无回调，反向拖回和被截取消不前进。重新按下独立翻 C 才可达。旧 UP 到 C、双重取消启动或误触点击失败 |
| V52-04 | verification_pending | F52-03 · 52-B。J，拟建 ReaderTurnDispatchTest。固定 Flow 先滚动后无动画，再切 Google、iOS、覆盖和滚动，逐次注入前后按键。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnDispatchTest" --tests "*ReaderGestureSettingsPolicyTest" --tests "*ReaderScrollStateTest"` | 仅一订阅。NONE 同步一次，滚动按保留行步距，忙时无额外提交。旧等待、方向错、单键重复或卷页误作滚动失败 |
| V52-05 | verification_pending | F52-04 · 52-B/C。J，拟建 ReaderTurnStackTest。合成首章、中章、末章和仅含当前占位窗，邻页延迟或拒绝，双向拖动停帧及回弹。运行 `.\gradlew.bat :reader:testDebugUnitTest --tests "*ReaderTurnStackTest" --tests "*PageCurlGeometryTest" --tests "*GoogleCurlGeometryTest"` | 无业务邻章且无邻页时零提交，有邻章无页时纸面仍可见，拒绝不写进度，真实目标按原方向显示一次。露底、越章或错误边界失败 |
| V52-06 | verification_pending | F52-01/04 · 52-B/C。J+D，先独立运行 `.\gradlew.bat :reader:testDebugUnitTest --no-daemon`，再 `.\gradlew.bat :reader:connectedDebugAndroidTest --no-daemon`。核现有 GoogleCurlRendererDeviceTest、IosCurlRendererDeviceTest 与拟增重复关闭断言。320×480、480×320 正反各 20 轮，另在授权阅读界面冷捕获时变尺寸和离页 | 全量中拟建四类均有本轮结果。设备端点和取消色块正确、恢复 EGL、重入可用，画布退出不再取图或提交。任一缺报、旧帧复现、残留绑定或额外回调均失败 |

### 可核验源码摘录

#### F52-01 · DisposableEffect 的布局清理

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:371-372`

```kotlin
            if (!wasScrollMode) pageMotionJob?.cancel()
            if (!wasScrollMode) iosCurl.reset()
```

尺寸或布局代变化时这个分支取消分页动画。与模式切换清理相比，此处没有撤销已挂起的翻页意图。

#### F52-01 · completePendingTurn

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:517-520`

```kotlin
    fun completePendingTurn(): ReaderPageWindow? {
        val direction = pendingTurn.takeIf { pendingTurnOrigin == currentPageWindow().current?.id }
        pendingTurn = null
        pendingTurnOrigin = null
```

先取再清保护正常单次消费，判断只比较当前页号。同页号换几何时应在消费前拒绝旧意图。

#### F52-01 · awaitEachGesture

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:1038-1039`

```kotlin
                val turnOriginId = pendingTurnOrigin
                val turnedWindow = completePendingTurn()
```

新 DOWN 也能取走待提交方向。用没有后续位移的第一次按下即可观测旧意图是否遗留。

#### F52-02 · 自动翻页的 latestNextPage

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:958-963`

```kotlin
                    if (!canTurn(ReaderTurnDirection.NEXT)) {
                        latestAutoPageStop()
                        break
                    }
                    latestNextPage()
                    autoRevealPx = 0f
```

普通屏分页自动揭示达到页高时直接调用宿主。只有确实换到 B 且画布仍保留原手势，才适用后续时序。

#### F52-02 · settlePageTurn

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:557-558`

```kotlin
        pendingTurn = transition.direction.takeIf { decision.commit }
        pendingTurnOrigin = currentPageWindow().current?.id
```

这里才从实时窗口取起点。若拖动起于 A、此时已在 B，后续仅核这个字段就不能排除旧手势。

#### F52-03 · externalPageTurns

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:815-819`

```kotlin
    LaunchedEffect(externalPageTurns) {
        externalPageTurns.collect { direction ->
            if (!ReaderProgrammaticTurnPolicy.shouldAccept(pageMotionJob?.isActive == true)) {
                return@collect
            }
```

订阅键只有外部事件流，已有忙态检查。同一订阅持续存在时，必须另行保证调用的是最新分派逻辑。

#### F52-03 · dispatchTapAction

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:792-794`

```kotlin
            ReaderTapAction.NEXT_PAGE -> if (transitionMode == ReaderTransitionMode.SCROLL) {
                tapScrollPage(ReaderTurnDirection.NEXT)
            } else tapPageTurn(ReaderTurnDirection.NEXT)
```

收集器调用的局部函数读取组合入参。切换后以一条 NEXT 对照保留行步距和整页回调，能辨别是否仍在走旧分支。

#### F52-04 · publishLoadingReaderWindow

`libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookController.kt:3112-3115`

```kotlin
        val page = ReadBook.msg?.let(::readerMessagePage)
            ?: placeholderReaderPage(ReadBook.durChapterIndex)
            ?: return
        updateReaderPageWindow(ReaderPageWindow(current = page))
```

占位构造成功即可发出没有邻页的当前窗。业务是否有相邻章节由另一个入口提供。

#### F52-04 · SimulationPageStack

`libraries/reader/app/src/main/java/io/legado/app/feature/reader/ReaderCanvasSurface.kt:2309-2311`

```kotlin
    val basePage = if (direction == ReaderTurnDirection.NEXT) pages.current else pages.previous
    val revealPage = if (direction == ReaderTurnDirection.NEXT) pages.next else pages.current
    if (basePage == null || revealPage == null) return
```

两向缺目标都会在创建绘制节点前退出。目标未到时应让已有当前页继续显示，不提前改变可翻判断。
