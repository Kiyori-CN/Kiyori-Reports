---
id: "30"
wave: 6
title: "共享浏览器、WebView 安全与生命周期、下载器与广告拦截审计"
category: "包体瘦身、R8 收缩与三大核心业务域深度打磨"
scope: ["**/src/main/**", "apps/android/src/compatibility", "apps/android/src/test", "libraries/reader/app", "libraries/webtoapp/upstream/app"]
kiyori_head: "dea7eaf4fc44d36b76078ce55f704d2ed20ec3ac"
reports_head: "7836cea5c594eda3c1b6e283ca54e457912efe05"
related_existing_batches: ["20261226-wave0-deadcode-arch-docs", "20261226-blueprint-b-arch-deadcode-log"]
audit_date: "2026-12-26"
auditor_model: "gpt-6.3-astra"
reasoning_effort: "high"
status: "completed"
summary_counts:
  p0: 0
  p1: 3
  p2: 4
verification_pending_items: 8
---

# 30 共享浏览器、WebView 安全与生命周期、下载器与广告拦截审计

## 1. 审计目标、范围、前置基线与扫描方法

核心判据是视图退役后谁还能使用它、下载停止与成品提交谁先取得决定权。优先修正三处边界，即关闭标签后的广告回调、下载合并期间的停止以及工作区预览退役。没有足够证据认定紧急阻断、实际泄漏量或安全事件。本文仅作防御性配置与可靠性核对，不新增产品能力。

- 依据产品 `AGENTS.md`、`CONTEXT.md:39–49`、`docs/doc-src/contracts/browser.md:3–26`、`docs/doc-src/contracts/browser.md:166–186`、`docs/doc-src/contracts/browser.md:218–224`、`docs/doc-src/contracts/media_downloads.md:21–55` 与 `docs/doc-src/contracts/webtoapp_packaging.md:55–75`。遵守报告库 `AGENTS.md`、`CONTEXT.md` 的本地交接边界。路径默认相对产品仓，标明报告库的路径相对报告仓。使用本轮索引的双 main 基线，completed 仅指静态审计。
- 题表未指定专属前置批次。另查报告库 `04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs/report.md:237–239` 及 `work/20261226-wave0-arch-deadcode-docs/plan.md:1806–1808`，原方案已保留会话释放权。`10-重构与演进方案/2026-12-26_blueprint-b-arch-deadcode-log/report.md:42–44` 及 `work/20261226-blueprint-b-arch-deadcode/blueprint.md:231` 已分类日志。本篇不重复拆类与日志计数。
- 本轮报告库 `work/full-audit-2026-12-26/reports/24_disk_cache_temp_files_and_storage_quota.md:1124`、同文件 1144 行的 F24-03 / 24-D 管分片清理回执与授权。`work/full-audit-2026-12-26/reports/25_okhttp_pooling_and_proxy_consistency.md:163–178` 的任务池、逐跳请求身份和 V25-03 保持原归属。本篇只补发布前停止裁决、回调归属、视图释放与过滤状态。第 16 篇 WebToApp 页面任务、第 17 篇 DSL 同步桥、第 18 篇内存事件转发不重计。
- 只读 `git grep -l '^' HEAD -- '*.kt' '*.java'` 确定有内容的跟踪文件，以 `git grep -n -o` 分符号统计，按路径去重，再用 rg 与 PowerShell 读取定义、调用和既有测试。全树 8,508 文件，其中路径含 `/src/main/` 的 5,801 文件进主表。其余 2,707 文件单看来源，工作区兼容接线另列。没有扫描子模块内部、未跟踪生成物或 APK 内运行代码。未执行构建、测试、脚本、Lint、联网或设备操作。

## 2. 现状量化画像与热点分布

### 生产源码分布

每格为文件数 / 文本命中数。构造只计单词边界 `WebView(`。销毁只计接收者为 webView、currentWebView、mWebView 的直接或安全调用 `destroy()`。渲染列计 `override fun onRenderProcessGone(`，含业务回调。桥列对应 `@JavascriptInterface`、`addJavascriptInterface(`、`removeJavascriptInterface(`。

| 模块 | 文件分母 | 构造 | 销毁 | 渲染 | 桥注解 | 注册 | 移除 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| apps/android | 2457 | 8 / 11 | 8 / 11 | 5 / 6 | 8 / 132 | 4 / 9 | 1 / 1 |
| libraries/reader | 2083 | 5 / 6 | 3 / 3 | 7 / 9 | 9 / 119 | 5 / 16 | 0 / 0 |
| libraries/webtoapp | 880 | 7 / 10 | 3 / 8 | 4 / 4 | 16 / 229 | 12 / 31 | 6 / 17 |
| 其他 main | 381 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 合计 | 5801 | 20 / 27 | 14 / 22 | 16 / 19 | 33 / 480 | 21 / 56 | 7 / 18 |

构造 27 处扣除 3 个子类父构造（`apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/ParentInterceptingWebView.kt:13`、`libraries/reader/app/src/main/java/io/legado/app/ui/rss/read/VisibleWebView.kt:22`、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WtaWebView.kt:12`）和 `libraries/reader/app/src/main/java/io/legado/app/ui/rss/source/edit/RssSourceEditContract.kt:15` 的枚举项后，直接构造站点为 23 处（应用 10、阅读 4、打包 9）。派生类实例化另算，例见 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:890`、同文件 933、1104 行三次 ParentInterceptingWebView。接收者为 view、wv 或隐式接收者的释放不进表，如 `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:111–114` 和 `apps/android/src/main/java/com/kiyori/platform/util/WebViewRenderProcessSupport.kt:34–36`。宿主共享客户端 `RenderProcessSafeWebViewClient(` 在 main 有 11 文件 14 处含声明。以上分布不能相减估泄漏、渲染处理率或桥可达率。

| 模块 | allowFileAccess | allowContentAccess | 两种跨 file 脚本配置合计 |
| --- | --- | --- | --- |
| apps/android | 9 / 12 | 9 / 12 | 3 / 6 |
| libraries/reader | 0 / 0 | 2 / 2 | 0 / 0 |
| libraries/webtoapp | 11 / 16 | 9 / 9 | 6 / 12 |
| 其他 main | 0 / 0 | 0 / 0 | 0 / 0 |
| 合计 | 20 / 28 | 20 / 23 | 9 / 18 |

按属性赋值、命名参数及对应 set 调用统计。跨 file 列合并 allowFileAccessFromFileURLs 与 allowUniversalAccessFromFileURLs，各 9 处。含配置转交与关闭值，未赋值不推断运行默认值。按注解数前三是 `apps/android/src/main/java/com/kiyori/runtime/tools/javascript/JsEngine.kt:1671–1693` 的 JsToolCallInterface 所在文件 107、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/extension/ChromeExtensionRuntime.kt:244` 所在文件 79、`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/NativeBridge.kt:617` 所在文件 74。不能把引擎注解直接算成浏览器已注册接口。

### 关键路径与已有防线

| 范围 | 核对结果与反证 |
| --- | --- |
| 会话和多标签 | `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:201–221` 的 sessions、activeSessionId、getSharedInstance 持有唯一运行时。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:2510–2545` 先拒重复 ID，注册、排序、激活、导航并关联展示面。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionBrowserHost.kt:735–747` 在 app 和后台锚点之间交接同一视图。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:4376–4458` 删除登记、拆脚本与扩展、撤销选择器和对话框、清缩略图、销毁，最后无痕标签结束才退役 Profile，`apps/android/src/main/java/com/kiyori/runtime/browser/browser/WebSessionProfile.kt:284` 的 resolveSessionAfterClose 决定邻页。关闭展示面与关闭会话须分开。 |
| 渲染器 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:1273–1314` 的正式标签记录退出、取消待决交互、关闭该会话、提示并返回 true，既有策略不自动重放导航。`libraries/reader/app/src/main/java/io/legado/app/help/http/WebViewRenderProcessGuard.kt:11–15` 明确保留 UI 释放权，`libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/WebViewContainerCompose.kt:67` 有 destroy。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/core/webview/WebViewManager.kt:3064–3085` 转交业务回调，另在 3095–3105 行管理临时视图。回调数量不代表每个页面已恢复。 |
| 文件与导航 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:279–284` 关闭两类本地访问及两类跨 file 能力。1086、3940–3941、4062–4074 行按当前页面、顶层受理结果与目标方案切换本地访问。`apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt:179–180` 工作区默认关闭，`apps/android/src/main/java/com/kiyori/ui/common/composedsl/ToolPkgComposeDslWebView.kt:2272–2274` 按 props 单独配置。`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/components/announcement/AnnouncementTemplates.kt:170–175` 全关，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/shell/ShellWebViewConfig.kt:306–307` 按本地项目，`libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/codepreview/HtmlPreviewActivity.kt:337–350` 的本地预览显式打开。保持各自内容契约，不能把预览配置复制到共享浏览器。 |
| 来源与桥 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:480–494` 六次注册，另有 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPageDiagnosticSupport.kt:9–10`。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserCredentialSupport.kt:19–45` 核对文档、普通 Profile、页面设置和规范化来源。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserPageExecutionSupport.kt:103–121` 选区动作核对文档。`apps/android/src/main/java/com/kiyori/runtime/browser/userscript/runtime/WebSessionUserscriptManager.kt:1548–1561` 传入平台来源及框架信息。应用文档标记、页面自报地址和平台来源三者证明力不同。`apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt:103–137` 的两个桥方法及 169 行注册需按工作区单独验收，293–311 行的请求方法、回环主机和端口校验只约束资源代理。 |
| 规则与过滤 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserAdBlockStore.kt:296–330` 读 volatile matcher，1269–1282 行更新版本与 matcher。`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:350–360` 按 ruleRevision 去重重投影。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserAdBlockPolicy.kt:435–436` 排除主框架，`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:1102–1129` 分离网络决策和计数。3512–3542 行按 96 行定义的 64 Ki 字符目标分 CSS 块并分流 Hiker，仍整批编码。网络拦截、元素样式和 HLS 过滤互不等价。 |
| HTTP 断点 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:490–497` 的 BrowserDownloadManager.getInstance 管内部任务。2292–2322 行要求可分段、已知长度和可用验证器，有旧字节时比较前后资格、总长和验证器。2051–2106 行拒超长片，跳过等长片，续写从实际长度算起。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadTransport.kt:53–66` 优先强 ETag，其次 Last-Modified。628–676 行校验 206、起止与总长，显式不符拒绝，缺少回显标签时允许依赖 If-Range 响应语义。因此不能声称每片都有内容级证明，也不应一律拒绝合规的无回显响应。 |
| HLS | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadM3u8Runtime.kt:44` 只准离线包启用过滤，143–149 行先过滤媒体清单再改写。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadM3u8AdPolicy.kt:6–23` 保留主清单，媒体交 BrowserHlsVod 按分组时长筛选，最长并列保留，启发式效果仍待验。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadM3u8Runtime.kt:150–205` 有界 worker 领取资源、检查组取消与最小长度、整包复核再写清单，失败只清自身创建对象。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2175–2204` 先以不覆盖原语发布目录再合并清单，失败分支尝试回收目录。进程中断不能等同于捕获异常。 |

## 3. 制度性与根因诊断

1. **登记状态和对象字段寿命不同。** `apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt:277` 的 ioScope 随运行时存在，424–425 行的待处理键随单个会话存在。关闭从会话表移除记录后，旧闭包仍能读取旧字段。`docs/doc-src/contracts/browser.md:44` 为控制台明确了视图、会话、文档共同核对的先例，可复用于元素过滤。页面未换文档也可能已关闭。
2. **视图的物理释放与上层退役缺少统一顺序。** 通用客户端会自行移除并销毁视图，工作区另由 Compose 持有引用。弹窗有两套临时视图处理方式。初始化阶段先获得真实对象，直到发布才由注册表接管，期间异常需要明确的回收责任。不能要求所有模块都采用同一个 destroy 回调。
3. **网络取消和本地发布分属两个时序。** `docs/doc-src/contracts/media_downloads.md:31–37` 已规定停止优先级。控制器知道停止意图，文件系统知道最终可见性，两者缺少同一任务代际的提交裁决。`docs/doc-src/contracts/media_downloads.md:52` 已声明跨目录、清单与 JSON 的非原子性。治理应先确定谁有提交权，再处理失败清理。
4. **过滤工作有两种寿命。** 规则快照随订阅修订，元素引用随 DOM 增删。只看规则缓存大小或样式分块无法约束长页面中的历史节点引用。需要分别测试页面退出和页面持续运行。

## 4. 发现清单（Findings）

| Finding ID | 严重度 | 位置（`path:line`） | 现象与影响 | 根因归类 | 修复难度 | 是否触及红线 |
| --- | --- | --- | --- | --- | --- | --- |
| `F30-01` | P1 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3457–3484`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:4392–4421` | 关闭后旧元素规则结果仍可能通过字段校验，访问已销毁的 WebView。 | 缺少存活实例复核 | 中 | 否 |
| `F30-02` | P1 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2475–2513`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadFiles.java:60–86` | 合并期间仍能请求停止，后续发布可直接写完成。 | 停止与发布缺少共同裁决点 | 高 | 需兼容设计 |
| `F30-03` | P1 | `apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt:225`、`apps/android/src/main/java/com/kiyori/platform/util/WebViewRenderProcessSupport.kt:32–40`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:899–921` | 渲染退出时底层直接销毁，上层预览引用及选择器未同步失效，可能再操作退役视图。 | 预览生命周期所有权分散 | 中 | 需兼容设计 |
| `F30-04` | P2 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3786–3792`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3910–3918` | 弹窗解析器渲染退出先调用通用销毁，再由 finish 再次停止和销毁。 | 两条释放路径 | 低 | 否 |
| `F30-05` | P2 | `apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:101–145` | 临时窗口交接后，正常转发、无有效 transport 和超时缺少明确释放。 | 临时视图未绑定终态 | 中 | 需兼容设计 |
| `F30-06` | P2 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3585`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3669–3717` | 动态页面可持续保留已移除的 Hiker 命中节点，直到规则重装或文档退出。 | DOM 引用未随节点退役 | 中 | 否 |
| `F30-07` | P2 | `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:123–176`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:2527–2539` | Profile 绑定以后的配置和挂接失败缺少统一的发布前回收。 | 创建过程只局部保护 | 中 | 需兼容设计 |

### 关键路径复核

**F30-01。** injectBrowserAdBlockElementRules 在后台生成结果，再向主线程投递。3469–3475 行校验 pending、文档标记、URL 和规则修订，阻止多种过期结果。但 closeSession 只移除登记并清理视图，没有同步撤销该 pending 键。若页面参数均未变化且先关闭再回投，闭包持有的旧对象仍符合条件。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3551–3556` 会先改元素日志再请求执行脚本，3725–3732 行未等执行回执便写 applied。可证明缺一个身份条件，无法由此断言必现崩溃。关闭后零写入和触发执行成功须分开断言。

**F30-02。** `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:443–483` 保留删除高于取消、取消高于暂停、暂停高于系统挂起的顺序。1696–1719 行在调度锁中记意图，之后取消 transport 和 job。1777–1798 行删除还设 pendingDeletionIds 并等待 worker。1861–1878 行按 job 身份结算未启动任务。这些保护覆盖队列与传输。实际空窗在合并的最后一次 ensureActive 之后。路径目标可能经多片 Files.copy 再 commit，SAF 路径在同文件 2590–2601 行同步 copyTo。其间 UI 在 3628–3632 行仍按 DOWNLOADING 投影可取消。若停止先登记而同步复制继续完成，2505–2513 行能写 COMPLETED，455–457 行又保护终态。不能倒置已发布结果来修复，也不能把后到的仅删记录升级为删成品。

**F30-03。** `apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:296–307`、366–375 行分别 remember 工作区和命令预览 handler。400–414、708–732 行按钮使用活动引用。正常 onRelease 在 911–921、955–965 行清空对应引用再释放。`apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt:377–415` 管文件选择，703–718 行在结果返回时清空。通用渲染退出处理只认识 view，没有同步退役这些引用的回调。若组合继续存活，按钮或 update 可能接触旧对象。另需注意 315–328 行的 loadPreviewUrlWithLease 固定向 webViewHandler 绑定，而 934、950 行命令预览使用 commandPreviewHandler。仅在对应请求需要工作区绑定时才影响资源一致性，不能据此推断越权。保留分角色与逐视图边界。

**P2 的反证。** F30-04 已有 settled 与 2 秒超时，但第一次通用销毁发生在 settled 之前。F30-05 的父视图在 `apps/android/src/main/java/com/kiyori/feature/token/TokenConfigWebViewScreen.kt:139`、283 行创建和释放，临时对象是另一个实例，渲染异常时继承通用处理。F30-06 仅在 Hiker 规则非空才观察，销毁时 disconnect 并 clear，长期保留量依赖替换频率。F30-07 绑定异常已经 destroy，风险限定在其后到登记前的异常。`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:555–574` 对解析器构建失败已有拒绝路径，3774–3776 行先分配再绑定也要纳入回收检查。

## 5. 分阶段打磨与重构方案

按文件划分四张工单。共用同一文件的发现留在同一张工单内顺序落地，避免并行改写。某阶段只推进该工单的指定步骤。下列 Test 中带“拟建”的为后续目标，不代表已有覆盖。

### Phase 1（低风险快赢）

- **30-A，F30-01、04、06、07。** 独占 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt`、`apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/StandardBrowserSessionTools.kt`、`apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserViewOwnershipTest.kt`（拟建）。先为元素回投增加 `sessionById(session.id) === session`、视图身份与原有文档及修订校验，先验后改日志。关闭先废止 pending，再清视图，按会话持有和取消准备 Job，不取消全局 scope。解析器改为唯一 `finish(reason)`，先抢 settled 并撤计时，再由该路径或通用处理器之一释放，禁止先销毁再调用 stopLoading。降低迟到发布与二次释放。
- **30-B，F30-05。** 独占 `apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt`、`apps/android/src/test/java/com/kiyori/feature/token/webview/TokenPopupLifetimeTest.kt`（拟建）。先确认交接对象有效才创建临时窗口，将转发完成、父视图退出、渲染终止和超时送进 `releaseOnce(reason)`。转发动作先确认父实例仍有效，保持原外部调度与站内转发语义。施工图 B 的日志变更先串行合入，禁止复制 Console 日志。

### Phase 2（核心治本）

- **30-C，F30-03。** 独占 `apps/android/src/main/java/com/kiyori/feature/chat/webview/WebViewHandler.kt`、`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt`、`apps/android/src/test/java/com/kiyori/feature/chat/webview/WorkspacePreviewLifetimeTest.kt`（拟建）。兼容目录先审查调用契约，保持包名及原对外接口。内部引入 `retire(view, generation, reason)`，由当前预览 owner 比较实例，清活动引用、导航按钮、当前租约并单次结算未决选择器。渲染退出、Compose 释放共用一次性退役，过期 update 禁止重挂，显式提示失败，用户重开才创建。主、命令、单文件预览各向实际绑定的 handler 交接，允许的内容类别按现有契约核对，不放宽来源。降低旧回调误投。
- **30-D，F30-02。** 独占 `apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt`、`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadFiles.java`、`apps/android/src/test/java/com/kiyori/runtime/browser/browser/BrowserDownloadPublicationTest.kt`（拟建）。和 24-D 修改同一个 manager 文件，待 24-D 合入后串行接续，或纳入同一 PR 的独立提交，清理回执逻辑只归 24-D。由现有 ActiveControl 在 schedulerLock 顺序内实施 `tryBeginCommit(taskId, job)`，校验 job 身份、停止意图及待删标记。多片复制可取消，最终不覆盖移动前裁决，单片移动同样裁决。SAF 在首次外部可见创建前裁决，失败只清本次创建对象并反馈。HLS 在资源目录首次发布前裁决，清单和目录沿用同一提交权。不可撤销阶段 UI 不再投影可暂停或取消，已到达的过期操作明确告知当前状态。锁内不做 IO，发布失败保留原错误，已完成事件只发一次。保留原删除授权范围与 join。避免对网络已停、本地仍在写的任务给出矛盾结果。
- **30-A 续。** 为创建及弹窗初始化建立 `prepare → attach → register` 明确交接，登记前异常按已取得的资源倒序撤销脚本、扩展和视图，每步独立清理并保留原错误。登记后只走原 closeSession，不能误清其他标签仍用的 Profile。

### Phase 3（长尾清债）

30-A 对 Hiker 元素在移出文档时复查 isConnected，仅当样式仍是本轮写入值才还原并删除追踪，保留同批移动和页面自行修改；回插再按现有选择器判定。页面侧脚本完成回执通过同一身份校验后才标记 applied，失败清理本代 pending 并报告，不自动重试。30-B、C、D 分别补退出交错、预览角色和三类发布目标回归。各单只写上述独占文件，不改第三方打包器、阅读器、下载传输协议或规则语法。

## 6. 兼容性、风险与红线核对表

| 项目 | 白名单、回滚及阻断条件 |
| --- | --- |
| 唯一所有者 | 共享实例独占会话和 Profile，BrowserAdBlockStore 独占规则，BrowserDownloadManager 独占内部任务，Android 系统任务、PlayerSession、工作区租约沿原 owner。UI 和 AI 不另建副本。出现自动导航、隐式降级或普通与无痕混用即阻断。 |
| 模块与版本 | 原生 Kotlin / Compose 与既有 Rust、JNI 保持。自有 APK 固定 0.1.0 / 1。保护 com.kiyori、com.ai.assistance.operit、com.ai.assistance.operit.terminal、apps/android/src/compatibility/、Java/AIDL、JNI 签名与 native 协议、历史路由、.operit/config.json、BuildConfig.OPERIT_MARKET_COMPAT_VERSION。30-C 只改内部接线，兼容审查未过不得落盘。 |
| 隔离 | :reader 不反依赖 :app。:nightmare 保留原 MainActivity、HarnessViewModel、执行器与命名空间。:webtoapp:shell 独立且不引入宿主。libraries/terminal 仅父仓引用。不将其他 Profile、模块的本地访问开关或桥注册复制到共享会话。 |
| 数据与能力 | 不变更任务 JSON、断点格式、规则 schema、编译缓存契约、数据库格式、ObjectBox 版本与 UID 备份。保留 NativeNoReplaceCommit、SAF 授权、旧 HLS 包、Office、Ubuntu、FFmpeg、ONNX、Mihomo。保护 apps/android/libs/office-runtime-arm64、local.properties、work/ 证据。新克隆缺少本地输入不算缺陷。 |
| 回滚 | A 按提交撤回节点策略、初始化和回投调整，保留单次释放与过期回调断言；B 转发行为变化则撤回临时窗调整；C 预览或选择器不兼容则整组撤回接线；D 停止新派发，待已裁决提交结算，再整体回退控制器和文件发布实现。禁止重放已发布任务、按旧名删除或用普通 rename 替代。 |
| 文档 | 本文只写交接草稿，不改根 README.md / README.en.md。若另议修改需目标读者、变更理由、权威来源、排版验证、双语核对五项说明。保留 docs/TODO/history/ 与许可证语义。 |

## 7. 防退化制度与自动化守卫设计

- 30-A 用可控队列把准备、切页、同 ID 新实例、关闭和主线程回投排列，断言退役对象日志写入及 evaluate 次数为零。构造每步注入普通初始化失败，确认成功挂接与逆序撤销一一对应。弹窗以超时、成功、渲染退出任意先后组合，计时器清零且只销毁一次。
- 30-B/C 在 JVM 状态测试里给每个临时窗和选择器记录完成次数。加入静态差异核查，新增 WebView 及派生类工厂须列明释放者、渲染处理去向、文档身份和手动恢复方式。新增桥注册、文件访问或跨 file 参数变化须附角色、允许来源、主框架判据、失效路径与对应测试。检查 Kotlin 属性、Java setter、配置转交和继承的 client，按模块维护例外。不能只数注解，不能把 Reader 的委托释放判错。
- 30-D 用闩锁把 worker 固定在复制中、提交裁决前后和通知前。每个 job 至多一个终态，停止先获准则不可发布，提交先获准则不得伪报取消。删除不扩大授权，失败不吞错。HTTP 验证器、分段回滚、HLS 偏移与最小覆盖长度沿用原测试，新增任务间取消隔离。
- 守卫失败只输出聚合次数、匿名角色、状态与阶段。严禁保留真实 URL、页面正文、文件路径、账号、桥载荷或租约材料。跨版本 WebView 结果分组，不用文本命中数替代现场证据。

## 8. 后续实测与 `verification_pending` 清单

均未执行。命令供具备原构建输入的后续开发环境串行使用。拟建套件须先随对应工单实现。设备步骤只用隔离调试实例、合成页面与本地测试数据。

| 编号 | 状态 | 建议命令与场景 | 验收判据 |
| --- | --- | --- | --- |
| V30-01 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserViewOwnershipTest"`（拟建），挂起规则准备后关闭、换页、切修订、同 ID 新建 | 旧实例零日志及脚本写入，在世后台标签仍能应用最新规则，执行失败不写 applied。 |
| V30-02 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserDownloadPublicationTest" --tests "*BrowserDownloadRuntimePolicyTest"`（首套拟建），覆盖单片、多片、SAF、HLS 及未启动取消 | 停止先行无成品，提交先行无假取消，每代一次结算。并行任务不受影响，删除范围不变。 |
| V30-03 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*WorkspacePreviewLifetimeTest"`（拟建），切换预览、模拟渲染退出与选择器迟到 | 三类预览只绑定自身 handler，回调至多一次，旧按钮和 update 不再接触退役实例。 |
| V30-04 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*TokenPopupLifetimeTest" --tests "*BrowserViewOwnershipTest"`（拟建），两种弹窗及创建失败逐步检查 | 临时视图恰释放一次，计时及挂接无遗留，父标签原转发语义和普通、无痕隔离不变。 |
| V30-05 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserDownloadTransportTest" --tests "*BrowserDownloadM3u8RuntimeTest"`，本地夹具含验证器变更、缺回显、短片、重复范围与中断 | 变更不拼旧片，缺回显仍查区间与总长，短片无成包，组取消可收敛。保留过滤后原偏移与初始化上下文。 |
| V30-06 | verification_pending | `.\gradlew.bat :app:testDebugUnitTest --tests "*BrowserAdBlockPolicyTest" --tests "*BrowserAdBlockStartupContractTest" --tests "*BrowserAdBlockCompiledCacheTest"`，补同内容更新与旧缓存样本 | 主框架不拦截，例外规则保持，一致内容不推进修订，失效缓存由权威规则恢复。 |
| V30-07 | verification_pending | `.\gradlew.bat :app:assembleDebug --no-daemon --console=plain`，在预装测试版本的设备用 `adb shell dumpsys webviewupdate` 记录 provider，并走多标签、宿主移交、本地与远程切换、受控退出回调 | 活动视图唯一，最后无痕页才退役 Profile，失效页有明确提示且不自动重放。按角色验证桥来源、框架和访问开关，打包与阅读独立验收。 |
| V30-08 | verification_pending | `adb shell dumpsys meminfo com.kiyori`，在空闲、动态替换节点、连续开闭 30 轮后取聚合值，另用调试夹具记录渲染器 DOM 持有数 | 比较相同存活节点规模，移除节点不随轮次累积，回插和网页自改样式正确。主进程内存不能单独证明渲染器释放，缺渲染证据保持待验。 |

### 可核验源码摘录

#### F30-01 · injectBrowserAdBlockElementRules 的主线程回投条件

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3469-3473`

```kotlin
                    session.pendingAdBlockDocumentToken != documentToken ||
                        session.pendingAdBlockRuleRevision != ruleRevision ||
                        session.credentialDocumentToken != documentToken ||
                        session.currentUrl != pageUrl ||
                        adBlockStore.current.ruleRevision != ruleRevision
```

五项比对能拒绝文档或规则已变的回投。若关闭后旧对象仍保留这些值，还要在发布前核对登记中的会话实例和视图。

#### F30-01 · closeSession 的注销顺序

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:4392-4395`

```kotlin
    StandardBrowserSessionTools.sessions.remove(sessionId)
    removeSessionOrder(sessionId)

    runOnMainSync<Unit> {
```

注销先于主线程清理。把旧回投分别卡在注销和清理之后，两种顺序都不得修改日志、执行脚本或标记应用成功。

#### F30-02 · stopTaskForUser 的活动任务分支

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:1703-1706`

```kotlin
                val status = browserDownloadStoppedStatus(task.status, action) ?: return
                if (active != null) {
                    active.markStop(action)
                    active to null
```

活动任务由控制器记录停止意图。验收要让意图与最后一次可撤销的发布决定竞争，不能只看传输是否已取消。

#### F30-02 · mutateTask 写入 COMPLETED

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserDownloadSupport.kt:2509-2513`

```kotlin
                current.musicLyricLocation = lyricLocation
                current.segments.clear()
                current.musicProcessing = false
                current.status = BrowserDownloadStatus.COMPLETED
                current.completedAt = System.currentTimeMillis()
```

合并成功后这里清空分片并写完成。分别验证停止先赢和发布先赢，两者都只产生一次终态，迟到的停止不得倒置已发布结果。

#### F30-03 · handleWebViewRenderProcessGone 处置视图

`apps/android/src/main/java/com/kiyori/platform/util/WebViewRenderProcessSupport.kt:32-36`

```kotlin
    view ?: return true
    try {
        (view.parent as? ViewGroup)?.removeView(view)
        view.stopLoading()
        view.destroy()
```

通用处理器取得视图后直接尝试销毁。预览仍在组合中时还需验证活动引用同步失效，旧选择器回调不得交给新视图。

#### F30-03 · WorkspaceManager 的 onRelease 身份比较

`apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:911-916`

```kotlin
                                    onRelease = { view ->
                                        if (workspaceWebView === view) {
                                            workspaceWebView = null
                                        }
                                        if (webViewHandler.currentWebView === view) {
                                            webViewHandler.currentWebView = null
```

正常释放会检查两处实例身份。这里仅用作只读对照，渲染退出发生在正常释放之前时也要保护新实例，兼容文件仍冻结。

#### F30-04 · BrowserPopupTargetResolver.onRenderProcessGone

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3790-3792`

```kotlin
                        val handled = handleWebViewRenderProcessGone(view, detail, WEBVIEW_SUPPORT_TAG)
                        finish()
                        return handled
```

先进入上方通用销毁，再调用解析器收尾。两步使用同一视图时应由唯一持有人决定释放。

#### F30-04 · BrowserPopupTargetResolver.finish

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3914-3917`

```kotlin
        settled = true
        StandardBrowserSessionTools.mainHandler.removeCallbacks(timeoutRunnable)
        webView.stopLoading()
        webView.destroy()
```

settled 只能挡住重复进入 finish。验收合计首次通用处置和本地处置的调用次数，已销毁实例不再接收 stopLoading。

#### F30-05 · WebViewConfig.onCreateWindow 的 transport 交接

`apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:142-145`

```kotlin
                            val transport = resultMsg?.obj as? WebView.WebViewTransport
                            transport?.webView = newWebView
                            resultMsg?.sendToTarget()
                            return true
```

临时对象创建后，transport 为空也能返回 true。分别核对无效交接、正常转发与父窗口先退出，未移交对象和已完成转发对象都要有明确的释放者。

#### F30-06 · hideElement 保存原始样式

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:3673-3677`

```javascript
                changedElements.set(element, {
                    value: element.style.getPropertyValue("display"),
                    priority: element.style.getPropertyPriority("display")
                });
                element.style.setProperty("display", "none", "important");
```

元素本身是 Map 的键。对照同文件 3585、3686–3696、3698–3717 行，反复替换命中节点后应能释放移除节点，同时保留对在树节点的样式恢复能力。

#### F30-07 · createSessionOnMain 的 Profile 绑定保护

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:125-130`

```kotlin
    try {
        profileManager.bindProfileBeforeConfiguration(webView, profile)
    } catch (error: Exception) {
        webView.destroy()
        throw error
    }
```

绑定自身失败已有回收和异常传播。故障注入应放在绑定成功以后，保持先隔离再配置的顺序。

#### F30-07 · createSessionOnMain 挂接扩展与用户脚本

`apps/android/src/main/java/com/kiyori/runtime/browser/browser/BrowserWebViewSupport.kt:147-150`

```kotlin
    recordBrowserWebViewRuntimeSnapshot(session)
    extensionRuntime.attach(session.id, session.webView, session.profile == WebSessionProfile.NORMAL)
    userscriptManager.attachSession(
        sessionId = session.id,
```

这些步骤处于前一保护段之外，调用者在同文件 2538 行才登记会话。后一步失败应反向撤销已取得的资源，不能留下半挂接的会话。
