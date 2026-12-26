# 施工图 B｜日志脱敏、依赖边界与静态终审

核对 52 行日志初筛及关联调用，主路径 17 个风险位点。728 条架构诊断中主计划预计减 551 条，余 177 条须独立核验。174 项待核对象判定 45 可删、129 必留，另有原 4 项稳删。仅交付施工图与报告。

## 观察范围与基线

- 架构评审 · 20261226-blueprint-b-arch-deadcode-log
- 2026-12-26T14:50:00\+08:00
- Codex · gpt-6.3-astra · local
- 68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净
- 原 52 个位置及关联格式化、脚本和桥接
- 原 001–728 诊断与 ownership 方向
- S001–004、V001–174 的逐项源码和引用对照

## 未检查的范围

- 主工程写入、构建、设备与实网
- 跨仓修改、归档和提交

## 用户与 Agent 场景

- 令牌配置、模型服务诊断
- 同域组件复用、跨域装配
- 未使用声明与动态入口保护

## 推荐处理顺序

- P0-LOG
- P0-JS
- B-ARCH
- B-LOCK
- B-DEAD

## 交付边界与附件校验

施工图 B 独立工作包。blueprint.md 的 UTF-8 文件 SHA-256 为 38a02823b014c9c528faa99edd90b9cb55748e527c6eb095876abf179c24c054。下文同步施工要点和逐项清单，位置采用产品仓相对路径。数字均指 2026-12-26 指定提交。投递和审批由总控另行处理。

## 日志隔离与回归断言 · 1

1.1 统计与边界  
　  
　\*\*17 个主路径输出位点\*\*。按传出未约束网页文本、请求路径或端点、响应正文或服务端描述的日志表达式去重。WebView 4、模型目录 10、传输 2、MCP 1。一次日志包含多个字段仍计一次，复用格式器按产生明文的表达式计一次。只说明可传出敏感内容，未证实线上泄漏。另计未找到调用或注册的脚本 12 个数据打印点与桥接 3 个，异常消息、配置名、会话关联及固定值单独治理，不叠加到 17。仅看 52 行会漏掉多行调用。  
　  
　K/app/ai/screens/AiScreens.kt:1481 → K/feature/token/TokenConfigWebViewScreen.kt:139 → webview/WebViewConfig.kt:148–153。K/platform/util/AppLogger.kt:41,55–59 转发给 K/platform/logging/KiyoriLogger.kt:159–169,187–197,208–217，消息经 KiyoriLogRedactor.kt:80–122 模式替换。KiyoriLogTextFormatter.kt:62–67,101–105 会取异常消息，KiyoriLogger.kt:251–257,420–421,506–515 在系统和文件路径再次处理。无标签自由文本并无全覆盖保证。redactUrl:147–158 留路径，URI 解析失败会走文本规则。HttpLogSanitizer.kt:7–45 隐去路径内容、查询值、片段与请求头值，仍展示主机、参数名和头名。  
　  
　\*\*调用证据补充\*\*。K/feature/settings/sections/ModelApiSettingsSection.kt:582 和 K/runtime/api/chat/llmprovider/GeminiProvider.kt:1981 调 ModelListFetcher.getModelsList。268、285 的入口到 309 的内部请求，353 走条件 URL 构造，215–216 进入 extractBaseUrl，245 与 250 互斥。AIServiceFactory.kt:300–310 将追踪工厂装入共享 HTTP 客户端。K/feature/startup/screens/PluginLoadingScreen.kt:864–879 构造并启动 MCPStarter，MCPStarter.kt:158–179,278–286,418 区分远程服务。17 是静态输出点数，一次操作不触发所有分支。  
　  
　1.2 主路径逐行替换  
　  
　以下代码按旧行整条语句替换，编号对应测试。常量诊断不拼接用户数据。测试先用不匹配已知规则的 fixtureZebra947，再用合成的 Cookie、Authorization、跨行 JSON、片段及编码路径。捕获系统日志、写入队列、文件、包诊断及导出后的解码文本，逐条使用 assertFalse\(output.contains\(marker\)\)。不要用生产数据。  
　  
　K/feature/token/webview/WebViewConfig.kt  
　  
　  
　// L01 149–152  
　AppLogger.d\("WebViewConsole", "level=$\{consoleMessage.messageLevel\(\)\} line=$\{consoleMessage.lineNumber\(\)\}"\)  
　// L02 183  
　AppLogger.d\("WebViewJS", "alert"\)  
　// L03 194  
　AppLogger.d\("WebViewJS", "confirm"\)  
　// L04 206  
　AppLogger.d\("WebViewJS", "prompt"\)  
　  
　  
　保留 153、184–185、195–196、207–208。分别断言 assertEquals\("level=WARNING line=7", msg\) 和 assertEquals\(listOf\("alert","confirm","prompt"\), events\)。把标记分别放入 message、sourceId 和 defaultValue。四个回调仍返回 true，alert 和 confirm 调用一次 confirm\(\)，prompt 仍回传原默认值。  
　  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt。原 192–205 只替换传入密钥与指定参数名，前四处甚至未传密钥。431–434 的错误摘要也须处理，LlmLogPrivacy.kt:62–92,161–187,237–250 仍可带 providerMessage、type 和 code，截断不消除原文。只改本地日志，不改 API URL、错误返回、请求、解析、关闭或重试。  
　  
　  
　// L05 124  
　AppLogger.d\(TAG, "model url start provider=$apiProviderType"\)  
　// L06 188  
　AppLogger.d\(TAG, "model url ready"\)  
　// L07 245  
　AppLogger.d\(TAG, "model base versioned"\)  
　// L08 250  
　AppLogger.d\(TAG, "model base unversioned"\)  
　// L09 318  
　AppLogger.d\(TAG, "model list start provider=$\{apiProviderType.name\}"\)  
　// L10 356  
　AppLogger.d\(TAG, "model list attempt=$\{retryCount \+ 1\}/$\{maxRetries \+ 1\}"\)  
　// L11 374–377  
　AppLogger.d\(TAG, "model auth configured"\)  
　// L12 423  
　AppLogger.d\(TAG, "model request dispatch"\)  
　// L13 431–434  
　AppLogger.e\(TAG, "model failure status=$responseCode chars=$\{errorBody.length\}"\)  
　// L14 449–452  
　AppLogger.d\(TAG, "model response chars=$\{responseBody.length\}"\)  
　  
　  
　删除 90–103、192–205 中仅用于上述日志的 sanitizeUrlForLog 和 API\_KEY\_LOG\_MASK、SENSITIVE\_QUERY\_PARAMETER\_NAMES 声明，勿删相邻业务常量。L05–12 每个位置都喂带 userinfo、路径、未知查询键及 fragment 的合成端点，断言 assertFalse\(msg.contains\("://"\)\)、重试计数不变、原请求 URL 仍逐字相同。L13–14 用 403 JSON 错误、非 JSON 错误和 200 合法模型目录，分别断言 assertEquals\("model failure status=403 chars=$\{body.length\}", msg\)、assertEquals\("model response chars=$\{body.length\}", msg\)，原模型 ID 仍正确解析。回归 ModelListFetcherQueryTest。  
　  
　K/runtime/api/chat/llmprovider/AIServiceFactory.kt。50–67 有开关，95–100 才发射，310 装配开启工厂。L15 为 136、222 共用描述。L16 的 241–245 关联值处理保留。  
　  
　  
　// L15 132  
　return "$\{request.method\} bodyBytes=$bodyBytes"  
　// L16 246  
　log\("responseHeadersEnd", "code=$\{response.code\}"\)  
　  
　  
　用自定义路径、含标记的 HTTP reason phrase，断言 assertEquals\("GET bodyBytes=-1", details\)（无 body）、assertEquals\("code=200", responseDetails\)，静默工厂不发射。原 80–92 请求前缀、DNS/连接地址是另一类关联数据，诊断收敛时仅保留 attempt、stream、耗时与阶段，移除 141、145、151、175、190、205、210 中的主机、地址串，保留连接状态写入。  
　  
　K/data/mcp/plugins/MCPStarter.kt 284–286，删除 safeEndpoint 局部量，保留 tokenState 的两种固定值。  
　  
　  
　// L17 286  
　AppLogger.d\(TAG, "remote start auth=$tokenState headerCount=$\{headers?.size ?: 0\}"\)  
　  
　  
　断言 assertEquals\("remote start auth=\<configured\> headerCount=1", msg\)，空值对应 \<none\> 与 0。用路径、头名、头值、pluginId 分别注入标记，断言连接参数原样传给原服务。  
　  
　1.3 未接通的脚本与桥接  
　  
　K/feature/token/webview/JsScripts.kt 与同目录 DeepseekJsInterface.kt。对工厂名、五个方法名和桥接类的全文交叉检索未见产品调用或注册。保留 V174 与 @JavascriptInterface 入口，禁止测试真实凭据。下面每行均为独立打印位点。脚本测试直接取五个工厂返回值，逐项断言 assertFalse\(js.contains\("console."\)\)，受控 JS 环境 mock console、fetch、Android 与两个 storage，不接网络。  
　  
　位置 · 数据 · 替换与断言  
　  
　J01 · 38 · 页面信息 · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J02 · 100 · 响应头集合 · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J03 · 104 · 正文前缀 · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J04 · 107 · 已解析响应对象 · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J05 · 170 · trackingId · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J06 · 208 · 删除响应 · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J07 · 227 · Cookie · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J08 · 231 · 本地键名集合 · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J09 · 236 · 本地键名与长度 · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J10 · 245 · 会话键名集合 · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J11 · 250 · 会话键名与长度 · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　J12 · 277 · 请求 URL · 整行删除。注入标记到该字段，assertEquals\(0, consoleCalls.size\)  
　  
　其他日志行 11, 48, 63, 78, 83, 87, 99, 121, 132, 137, 147, 150, 154, 159, 190, 204, 212, 224, 240, 254, 293, 296, 298, 307, 310 也逐行删除，包括异常对象、状态和计数。合并改写时 223–256 整段只承担枚举打印，可直接去掉，保留 257 的返回。75–85 和 187–191 均整体改成下方 JS，绝不保留、尝试或复述原固定值。151、155、160、213 的异常回传分别改为固定错误码，保留 148 与 209 的业务回调。  
　  
　  
　if \(\!token\) \{ Android.onError\("AUTH\_REQUIRED"\); return; \}  
　// 各自替换原位置  
　Android.onError\("KEY\_DELIVERY\_FAILED"\); // 151  
　Android.onError\("INVALID\_RESPONSE"\);    // 155  
　Android.onError\("KEY\_FETCH\_FAILED"\);    // 160  
　Android.onError\("KEY\_DELETE\_FAILED"\);   // 213  
　  
　  
　无凭据断言 assertEquals\(0, fetchCalls\)、assertEquals\(0, storageWrites\) 和 assertEquals\(listOf\("AUTH\_REQUIRED"\), errors\)。有合成凭据时只核对成功回调、无任何打印，失败也不带原始异常。静态断言生成物不存在固定 token 赋值。移除固定值后按凭据归属流程评估失效处置，不运行令牌脚本或对外发请求。  
　  
　  
　// DeepseekJsInterface.kt D01 18、D02 29、D03 51，分别替换  
　AppLogger.d\(TAG, "keys received"\)  
　AppLogger.d\(TAG, "key created"\)  
　AppLogger.e\(TAG, "bridge failure"\)  
　// 21、32、43、54 各自替换  
　AppLogger.e\(TAG, "bridge callback failed type=$\{e.javaClass.simpleName\}"\)  
　  
　  
　用合成 JSON、单个 key、错误字符串及带 cause 的异常，逐个断言消息等于对应固定事件或仅带异常类名，assertNull\(capturedThrowable\)，原回调参数与次数不变。40 只有布尔值，可保留。  
　  
　1.4 异常路径与关联字段  
　  
　异常是否包含输入取决于异常实现和分支。这里不推断异常一定含密钥。按表中行号替换日志调用，不改原 catch 结果、取消传播和业务错误返回。每行用含 marker 的 message、cause 和 suppressed 测试，断言 assertNull\(capturedThrowable\)、assertFalse\(msg.contains\(marker\)\) 和事件名。控制台、发送及存储成功路径也要测。  
　  
　源文件与旧行 · 整行替换草案  
　  
　apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/BrowserCredentialVault.kt:269 · AppLogger.e\(TAG, "operation BrowserCredentialVault failed type=$\{error.javaClass.simpleName\}"\)  
　K/data/preferences/ExternalHttpApiPreferences.kt:273 · AppLogger.e\(TAG, "operation ExternalHttpApiPreferences failed type=$\{e.javaClass.simpleName\}"\)  
　K/feature/settings/screens/ExternalHttpChatSettingsScreen.kt:902 · AppLogger.e\("ExternalHttpChatSettings", "operation ExternalHttpChatSettingsScreen failed type=$\{error.javaClass.simpleName\}"\)  
　K/feature/settings/screens/ModelConfigScreen.kt:170 · AppLogger.e\(MODEL\_CONFIG\_LOG\_TAG, "operation ModelConfigScreen failed type=$\{error.javaClass.simpleName\}"\)  
　K/feature/settings/sections/AdvancedSettingsSection.kt:168 · AppLogger.e\("AdvancedSettingsSection", "operation AdvancedSettingsSection failed type=$\{e.javaClass.simpleName\}"\)

## 日志隔离与回归断言 · 2

K/feature/toolbox/screens/questionbank/QuestionBankVectorKeyVault.kt:40 · KiyoriLogger.e\(TAG, "operation QuestionBankVectorKeyVault failed type=$\{e.javaClass.simpleName\}"\)  
　K/platform/services/core/MessageProcessingDelegate.kt:2742 · AppLogger.w\(TAG, "operation MessageProcessingDelegate failed type=$\{it.javaClass.simpleName\}"\)  
　K/platform/services/core/MessageProcessingDelegate.kt:3221 · AppLogger.w\(TAG, "operation MessageProcessingDelegate failed type=$\{it.javaClass.simpleName\}"\)  
　K/runtime/api/speech/DeepgramSttProvider.kt:542 · AppLogger.e\(TAG, "operation DeepgramSttProvider failed type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/speech/OpenAISttProvider.kt:558 · AppLogger.e\(TAG, "operation OpenAISttProvider failed type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/browser/browser/BrowserPageExecutionSupport.kt:4606 · AppLogger.w\(EXECUTION\_SUPPORT\_TAG, "operation BrowserPageExecutionSupport failed type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/browser/browser/WebSessionProfile.kt:254 · AppLogger.w\(TAG, "operation WebSessionProfile failed type=$\{error.javaClass.simpleName\}"\)  
　K/runtime/browser/browser/WebSessionProfile.kt:258 · AppLogger.w\(TAG, "operation WebSessionProfile failed type=$\{error.javaClass.simpleName\}"\)  
　K/runtime/tools/builtin/standard/StandardHttpTools.kt:512 · AppLogger.e\(TAG, "operation StandardHttpTools failed type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/tools/builtin/standard/StandardHttpTools.kt:616 · AppLogger.e\(TAG, "operation StandardHttpTools failed type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/tools/system/RootAuthorizer.kt:164 · AppLogger.e\(TAG, "operation RootAuthorizer failed type=$\{e.javaClass.simpleName\}"\)  
　K/feature/token/webview/WebViewConfig.kt:127 · AppLogger.e\("WebViewConfig", "WebViewConfig failure type=$\{e.javaClass.simpleName\}"\)  
　K/feature/token/TokenConfigWebViewScreen.kt:115 · AppLogger.e\("TokenConfigWebView", "TokenConfigWebViewScreen failure type=$\{failure.javaClass.simpleName\}"\)  
　K/feature/token/TokenConfigWebViewScreen.kt:124 · AppLogger.e\("TokenConfigWebView", "TokenConfigWebViewScreen failure type=$\{failure.javaClass.simpleName\}"\)  
　K/feature/token/TokenConfigWebViewScreen.kt:152 · AppLogger.e\("TokenConfigWebView", "TokenConfigWebViewScreen failure type=$\{failure.javaClass.simpleName\}"\)  
　K/feature/token/TokenConfigWebViewScreen.kt:209 · AppLogger.e\("TokenConfigWebView", "TokenConfigWebViewScreen failure type=$\{e.javaClass.simpleName\}"\)  
　K/feature/token/TokenConfigWebViewScreen.kt:343 · AppLogger.e\("TokenConfigWebView", "TokenConfigWebViewScreen failure type=$\{failure.javaClass.simpleName\}"\)  
　K/feature/token/TokenConfigWebViewScreen.kt:428 · AppLogger.e\("TokenConfigWebView", "TokenConfigWebViewScreen failure type=$\{failure.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/AIServiceFactory.kt:407 · AppLogger.e\("AIServiceFactory", "AIServiceFactory failure type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt:254 · AppLogger.e\(TAG, "ModelListFetcher failure type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt:490 · AppLogger.e\(TAG, "ModelListFetcher failure type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt:499 · AppLogger.e\(TAG, "ModelListFetcher failure type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt:511 · AppLogger.e\(TAG, "ModelListFetcher failure type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt:520 · AppLogger.e\(TAG, "ModelListFetcher failure type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt:525 · AppLogger.e\(TAG, "ModelListFetcher failure type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt:572 · AppLogger.e\(TAG, "ModelListFetcher failure type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt:639 · AppLogger.e\(TAG, "ModelListFetcher failure type=$\{e.javaClass.simpleName\}"\)  
　K/runtime/api/chat/llmprovider/ModelListFetcher.kt:720 · AppLogger.e\(TAG, "ModelListFetcher failure type=$\{e.javaClass.simpleName\}"\)  
　  
　另将 K/data/mcp/plugins/MCPDeployer.kt:149,293 及 MCPSharedSession.kt:49,67 的日志第二实参依次改为 "deployment closed"、"deployment started"、"session created"、"session cleared"。K/data/repository/WorkflowRepository.kt:747 改为 AppLogger.w\(TAG, "workflow rate limited"\)，737 同步去掉名称与 action。K/runtime/api/chat/llmprovider/ApiKeyProvider.kt:56,70,80,84,99 删除 Config $\{config.name\}:  前缀，保留统计与固定原因。逐一断言用户配置名、action 和终端 sessionId 不出现在记录中，原选择结果不变。ClaudeProvider.kt:1805、HttpVoiceProvider.kt:470 测试 assertEquals\("X-Fixture: \[omitted\]", HttpLogSanitizer.headersForLog\(headers\)\)，有自定义敏感头名时在调用处仅输出 request.headers.size。不改兼容层身份。  
　  
　\*\*必须联动的现有测试\*\*。apps/android/src/test/java/com/kiyori/runtime/api/chat/llmprovider/ApiKeyProviderLogPrivacyTest.kt:55–73 的两个 verify 当前要求输出配置名。保留选择值、索引更新和无额外交互断言，改成以下精确值。静态 mock 仅在同一线程内验证调用，切到 IO 调度器的路径应测提取出的纯格式函数或受控写入端。  
　  
　  
　logger.verify \{ AppLogger.d\("ApiKeyProvider", "Found 2 enabled keys out of 2 total keys"\) \}  
　logger.verify \{ AppLogger.d\("ApiKeyProvider", "selectedKeyIndex=1/2"\) \}  
　logger.verifyNoMoreInteractions\(\)  
　  
　  
　桥接异常分支 DeepseekJsInterface.kt:22,33,44 还会将异常转为回调文本。它们不计入日志数。回调层禁止再次打印这些参数，避免改变原有回调内容契约。另加一条回归，先让业务回调抛带标记的异常，再断言错误通知次数仍为一次、日志不带标记。  
　  
　1.5 Route 4 初筛对账  
　  
　按原表顺序。E 表示异常路径，M 表示元数据，N 表示非日志，H 表示已有专门处理。后续把参数化断言放在 apps/android/src/test/java/com/kiyori/platform/logging/BlueprintLogPrivacyTest.kt，复用 AppLogger 静态 mock，在 JVM 侧测原始调用参数与格式化结果，文件与 WebChromeClient 回调另做受控 Android 验收。  
　  
　序号 · 位置 · 结论  
　  
　01 · apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/EnhancedAIService.kt:3031 · M 用量比例  
　02 · apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/llmprovider/ClaudeProvider.kt:1805 · H 头值已省略  
　03 · apps/android/src/compatibility/java/com/ai/assistance/operit/core/ffmpeg/runtime/FFmpegRuntimeService.kt:513 · M FFmpeg Long 会话号  
　04 · apps/android/src/compatibility/java/com/ai/assistance/operit/core/tools/defaultTool/websession/browser/BrowserCredentialVault.kt:269 · E 保险库失败  
　05 · K/app/ai/shell/AntigravityAccountPage.kt:438 · N 授权弹窗  
　06 · K/data/mcp/plugins/MCPDeployer.kt:149 · M 终端会话  
　07 · K/data/mcp/plugins/MCPDeployer.kt:293 · M 部署会话  
　08 · K/data/mcp/plugins/MCPSharedSession.kt:49 · M 共享会话  
　09 · K/data/mcp/plugins/MCPSharedSession.kt:67 · M 清理引用  
　10 · K/data/mcp/plugins/MCPStarter.kt:286 · L17 路径残留，令牌仅状态  
　11 · K/data/preferences/ExternalHttpApiPreferences.kt:273 · E 解密失败  
　12 · K/data/repository/WorkflowRepository.kt:747 · M action  
　13 · K/feature/settings/screens/ExternalHttpChatSettingsScreen.kt:902 · E 重置失败  
　14 · K/feature/settings/screens/ModelConfigScreen.kt:170 · E 自定义头 JSON  
　15 · K/feature/settings/sections/AdvancedSettingsSection.kt:168 · E 保存失败  
　16 · K/feature/token/webview/JsScripts.kt:83 · E 脚本异常  
　17 · K/feature/token/webview/JsScripts.kt:87 · M 长度  
　18 · K/feature/token/webview/JsScripts.kt:100 · J02 响应头  
　19 · K/feature/token/webview/JsScripts.kt:121 · M 数量  
　20 · K/feature/token/webview/JsScripts.kt:132 · M 数量  
　21 · K/feature/token/webview/JsScripts.kt:147 · M 数量  
　22 · K/feature/token/webview/JsScripts.kt:170 · J05 跟踪 ID  
　23 · K/feature/token/webview/JsScripts.kt:227 · J07 Cookie  
　24 · K/feature/token/webview/JsScripts.kt:293 · M 长度  
　25 · K/feature/token/webview/JsScripts.kt:298 · E 脚本异常  
　26 · K/feature/token/webview/JsScripts.kt:310 · E 脚本异常  
　27 · K/feature/toolbox/screens/questionbank/QuestionBankVectorKeyVault.kt:40 · E 解密失败  
　28 · K/platform/engines/antigravity/AntigravityRuntimeConnector.kt:167 · N 调用参数  
　29 · K/platform/services/core/MessageProcessingDelegate.kt:2742 · E 统计失败

## 日志隔离与回归断言 · 3

30 · K/platform/services/core/MessageProcessingDelegate.kt:3221 · E 统计失败  
　31 · K/runtime/api/chat/enhance/ConversationService.kt:418 · M 用量  
　32 · K/runtime/api/chat/enhance/ConversationService.kt:534 · M 用量  
　33 · K/runtime/api/chat/llmprovider/AIServiceFactory.kt:232 · M 字节数  
　34 · K/runtime/api/chat/llmprovider/AIServiceFactory.kt:246 · L16 状态文本  
　35 · K/runtime/api/chat/llmprovider/AIServiceFactory.kt:256 · M 字节数  
　36 · K/runtime/api/chat/llmprovider/ApiKeyProvider.kt:56 · M 配置名和数量  
　37 · K/runtime/api/chat/llmprovider/ApiKeyProvider.kt:84 · M 配置名与池状态  
　38 · K/runtime/api/chat/llmprovider/ModelListFetcher.kt:318 · L09 仅部分遮蔽  
　39 · K/runtime/api/chat/llmprovider/ModelListFetcher.kt:356 · L10 仅部分遮蔽  
　40 · K/runtime/api/chat/llmprovider/ModelListFetcher.kt:376 · L11 仅部分遮蔽  
　41 · K/runtime/api/chat/llmprovider/ModelListFetcher.kt:423 · L12 仅部分遮蔽  
　42 · K/runtime/api/speech/DeepgramSttProvider.kt:542 · E WAV 文件头  
　43 · K/runtime/api/speech/OpenAISttProvider.kt:558 · E WAV 文件头  
　44 · K/runtime/api/voice/HttpVoiceProvider.kt:470 · H 头值已省略  
　45 · K/runtime/browser/browser/BrowserPageExecutionSupport.kt:4606 · E 直接取异常消息  
　46 · K/runtime/browser/browser/BrowserWebViewSupport.kt:1626 · N 清理诊断  
　47 · K/runtime/browser/browser/WebSessionProfile.kt:254 · E Cookie 刷新  
　48 · K/runtime/browser/browser/WebSessionProfile.kt:258 · E Cookie 清除  
　49 · K/runtime/chat/AIMessageManager.kt:1223 · M 用量  
　50 · K/runtime/tools/builtin/standard/StandardHttpTools.kt:512 · E Cookie 解析  
　51 · K/runtime/tools/builtin/standard/StandardHttpTools.kt:616 · E Cookie 管理  
　52 · K/runtime/tools/system/RootAuthorizer.kt:164 · E 初始化  
　  
　实施后串行运行 .\\gradlew.bat :app:testDebugUnitTest --tests "\*BlueprintLogPrivacyTest" --tests "\*ModelListFetcherQueryTest" --tests "\*LogPrivacyTest\*" --no-daemon --console=plain。捕获端必须先用未修版本合成标记验证测试能失败。新日志不得用异常全文、截短响应或拼接 URL 取代原输出。

## 批次、接口与条件门禁 · 1

2.1 目标与计数方法  
　  
　\*\*主计划预期净减 551，余 177\*\*。四组 478，另有 29 条跨模块契约与呈现依赖，44 条失效登记。这里计检查器输出条数。相同包名下合理的单向依赖可以继续存在，实际删除 import 数不能用该数字代替。未实施，不能将预计值视为 PASS。顺序特意先清掉已失效的登记，避免新 owner 掩盖老差异。  
　  
　批次 · 本批减项 · 累计剩余 · 改动与最低验收  
　  
　A0 · 0 · 728 · 冻结诊断多重集，A、N  
　A6 · 44 · 684 · 只删已失效的精确登记，A、N  
　A1 · 206 · 478 · 天气原语与能力边界，A、N、T Weather  
　A2 · 95 · 383 · 共享设置原语，A、T KiyoriSettings  
　A3 · 81 · 302 · 聊天呈现、队列、跨域槽，A、N、T Composer 和 Pending  
　A4 · 96 · 206 · 账号导航、设置壳和工具路由，A、N、T AccountWeb 和 KiyoriSettings  
　A5i · 16 · 190 · 仅 IPC 装配层，A、N、T Antigravity 和 RuntimeSandboxStorage  
　A5u · 13 · 177 · 阅读 6、番剧 5、拍照 1、扫码 1，A、N、T KiyoriReaderChrome  
　A5r · 另有 111 · 66 · 余下直接边逐簇隔离，禁止放宽整层。A、N、T 对应功能  
　A7 · 另有 20 · 46 · 数据与清单合同，A、F、迁移与恢复现场  
　A8 · 另有 18 · 28 · 壳与首页行为，A、N、T Home 和 Browser  
　A9 · 另有 28 · 0 · 主题、日志与存储，A、N、F、T Theme 和 Log  
　  
　\*\*预计值如何分解\*\*。主计划中 206 条需要改变调用位置、依赖类型或删除对应导入，301 条仍保留业务依赖，靠职责细分与精确准入消除误拦，44 条仅纠正失效登记。若不接受角色细分，不可承诺净减 551。没有将 301 条宣称为已移除的源码耦合。  
　  
　主批 · 改接线 · 保持语义并细化规则 · 台账 · 小计  
　  
　A1 · 21 · 185 · 0 · 206  
　A2 · 95 · 0 · 0 · 95  
　A3 · 8 · 73 · 0 · 81  
　A4 · 82 · 14 · 0 · 96  
　A5i · 0 · 16 · 0 · 16  
　A5u · 0 · 13 · 0 · 13  
　A6 · 0 · 0 · 44 · 44  
　  
　\*\*只读验证强度\*\*。已在内存对 618 条旧诊断做目标替换和根匹配投影。以路径选择原角色，按逐行表改目标，同包直接调用及布尔替代去掉原边，551、554 先展开，保留规则组只按文件叠加指定符号。核对 507 条旧诊断的目标能通过拟议方向，111 条仍拒绝。负例用 QWeatherProvider → WeatherRepository、ChatViewModel → PendingChatDraftHandler、ModelDirectory → IAntigravityRuntime、AiScreens → 未登记 shell 页、扫码页 → 未登记控件，五条均被拒。该投影只覆盖旧诊断，不能检测候选代码中新引入的边、构建失败、快照或未迁移的 inherited 键。真正的净消减必须看候选树 A 和 N。A3 的 8 条改接线包含域内两处 Markdown 渲染槽导入。A4 保留的 14 条包括 13 个页面引用和一个公开请求类型。  
　  
　首张批次表的后四行是完整 728 的条件上限，须分别满足领域验收。指令仅供实施者。T 的示例过滤词替换为本批列出的词，多个词重复 --tests。全收口加 G。每个 Gradle 调用串行。  
　  
　  
　A  
　.\\.venv\\Scripts\\python.exe -B ci/script/check\_architecture\_boundaries.py --phase m03  
　N  
　.\\.venv\\Scripts\\python.exe -B -m unittest discover -s ci/test -p test\_architecture\_boundaries.py  
　T  
　.\\gradlew.bat :app:testDebugUnitTest --tests "\*Weather\*" --no-daemon --console=plain  
　F  
　.\\.venv\\Scripts\\python.exe -B ci/script/check\_formal\_readiness.py --repository . --require-main  
　G  
　.\\gradlew.bat :app:assembleDebug --no-daemon --console=plain  
　  
　  
　用 Route 4 的 001–618 回放 ci/script/check\_architecture\_boundaries.py:1219–1254 的 source\_dependency\_edges，对照路径、行、符号、owner 与 dependency\_rule。每条命中，含 import、别名、全限定表达式。检查器对 foo.\* 只截到末点。1198–1217,2161–2199 是精确文件优先，其次最长目录，同优先级冲突。2200–2249 先拒绝、再查允许根，按 owner/path/import 消耗 inherited 计数。allowed 为空没有正向限制。A 必须按规则、源、目标、次数比较，行号只定位。不得改为全限定名过关。正例仍进同一装配点，负例必须被原规则捕获。  
　  
　\*\*TOML 施工约定\*\*。所有下文“窄角色”均在 config/architecture/package-ownership.toml 按具体文件追加 \[\[ownership\]\]，已有精确记录只改原项。id 用批次小写和文件相对 K 的路径小写以短横连接，保留业务 owner、sync\_zone、phase 和 forbid\_inherited\_runtime。禁止改父规则或 exception。仅对职责已经拆开的文件用非空正向根限定同域依赖。原角色禁止的 app 与 feature 仍默认拒绝。若允许其下某个叶符号，必须在该精确角色去掉相冲突的祖先 forbidden，同时从 allowed 删除该祖先下所有宽根（特别是 com.kiyori.app.ai），只加入本文指名的叶符号。其他原禁根保留。对原本合法的非业务根取现有最小必需子集。新增文件不得继承整层特权。原有冻结边只对仍被拒绝且语义原封未动的同文件依赖逐项换 owner 键，次数原样。已消失或合法的逐项注销，不增加额度。每批同步 N 的重复 owner、同层反向、FQN 与继承超额反例。下列示范只针对该叶文件。  
　  
　  
　\[\[ownership\]\]  
　id = "a1-weather-ui-weatherconditionart"  
　path = "apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherConditionArt.kt"  
　owner = "weather-presentation"  
　sync\_zone = "B"  
　phase = "current"  
　allowed\_import\_roots = \[  
　    "com.kiyori.design.theme.rememberKiyoriReducedMotion",  
　    "com.kiyori.feature.toolbox.weather.domain.WeatherCondition",  
　    "com.kiyori.feature.toolbox.weather.domain.WeatherVisualCategory",  
　\]  
　forbidden\_import\_roots = \["com.kiyori.app", "com.kiyori.runtime", "com.kiyori.data", "com.kiyori.feature.toolbox.weather.data"\]  
　forbid\_inherited\_runtime = false  
　  
　  
　只在待迁移实现具备明确用途时留兼容委托。检查 config/architecture/inherited-runtime-\{sources,symbols\}.txt 的原路径和名字，测试中按源码路径读文件的断言也要指向实际实现。旧路径仍有用途时保留登记。对 M-05A 主题消费清单按新旧文件逐项核对，尤其检查器 414、459、471 与 ci/test/test\_architecture\_boundaries.py:2381。新路径若引入额外诊断则本批未达标。  
　  
　2.2 A6 先收 44 条计数差  
　  
　config/architecture/inherited-dependency-edges.json 逐键对过原计数。40 项源文件存在但对应目标计数为 0，4 项源路径已不存在。按下表删除相应对象，勿动其他登记。不改 TOML，无新 Kotlin 接口。例外测试应再注入一次旧引用并确认拒绝。  
　  
　号 · owner · 旧源 · 冻结 import · 原次数 → 实际 · 原因  
　  
　619 · operit-ui--com-kiyori-app-ai · K/app/ai/screens/AiScreens.kt · com.kiyori.app.ai.shell.KiyoriAiAssistantSettingsAction · 1 → 0 · 目标已无  
　620 · operit-ui--com-kiyori-app-ai · K/app/ai/screens/AiScreens.kt · com.kiyori.app.ai.shell.KiyoriAiAssistantSettingsPage · 1 → 0 · 目标已无  
　621 · operit-ui--com-kiyori-app-ai · K/app/ai/screens/AiScreens.kt · com.kiyori.feature.settings.screens.GlobalDisplaySettingsScreen · 1 → 0 · 目标已无  
　622 · operit-ui--com-kiyori-app-ai · K/app/ai/screens/AiScreens.kt · com.kiyori.feature.settings.screens.ThemeSettingsScreen · 1 → 0 · 目标已无  
　623 · operit-ui--com-kiyori-app-ai · K/app/ai/shell/KiyoriApplicationSettingsPages.kt · com.kiyori.feature.permissions.PermissionLevel · 1 → 0 · 目标已无  
　624 · operit-ui--com-kiyori-app-ai · K/app/ai/shell/KiyoriApplicationSettingsPages.kt · com.kiyori.feature.permissions.ToolPermissionSystem · 1 → 0 · 目标已无  
　625 · operit-ui--com-kiyori-feature-bilibili · K/feature/bilibili/BiliSharedUi.kt · com.kiyori.app.ai.shell.KiyoriFileSearchTopBar · 1 → 0 · 目标已无  
　626 · operit-ui--com-kiyori-feature-browser · K/feature/browser/BrowserToolboxDrawer.kt · com.kiyori.feature.browser.chrome.KiyoriToolboxAction · 1 → 0 · 目标已无  
　627 · operit-ui--com-kiyori-feature-browser · K/feature/browser/BrowserToolboxDrawer.kt · com.kiyori.feature.browser.chrome.KiyoriToolboxDrawer · 1 → 0 · 目标已无  
　628 · operit-ui--com-kiyori-feature-chat · K/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt · com.kiyori.feature.chat.components.part.ThinkToolsXmlNodeGrouper · 1 → 0 · 目标已无  
　629 · operit-ui--com-kiyori-feature-chat · K/feature/chat/components/style/cursor/AiMessageComposable.kt · com.kiyori.feature.chat.components.part.ThinkToolsXmlNodeGrouper · 1 → 0 · 目标已无  
　630 · operit-ui--com-kiyori-feature-chat · K/feature/chat/components/style/input/agent/AgentChatInputSection.kt · com.kiyori.feature.chat.components.AttachmentChip · 1 → 0 · 目标已无  
　631 · operit-ui--com-kiyori-feature-chat · K/feature/chat/components/style/input/agent/AgentChatInputSection.kt · com.kiyori.feature.chat.components.cleanMessageContentForReplyPreview · 1 → 0 · 目标已无  
　632 · operit-ui--com-kiyori-feature-chat · K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt · com.kiyori.feature.chat.components.AttachmentChip · 1 → 0 · 目标已无  
　633 · operit-ui--com-kiyori-feature-chat · K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt · com.kiyori.feature.chat.components.SimpleLinearProgressIndicator · 1 → 0 · 目标已无  
　634 · operit-ui--com-kiyori-feature-chat · K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt · com.kiyori.feature.chat.components.cleanMessageContentForReplyPreview · 1 → 0 · 目标已无  
　635 · operit-ui--com-kiyori-feature-extensions · K/feature/extensions/screens/PackageManagerScreen.kt · com.kiyori.feature.extensions.dialogs.CreateScriptDialog · 1 → 0 · 目标已无  
　636 · operit-ui--com-kiyori-feature-extensions · K/feature/extensions/screens/artifact/viewmodel/ArtifactMarketViewModel.kt · com.kiyori.feature.github.GitHubOAuthCoordinator · 1 → 0 · 目标已无  
　637 · operit-ui--com-kiyori-feature-extensions · K/feature/extensions/screens/market/viewmodel/RepoMarketPublishViewModel.kt · com.kiyori.feature.github.GitHubOAuthCoordinator · 1 → 0 · 目标已无  
　638 · operit-ui--com-kiyori-feature-files · K/feature/files/components/FileListPane.kt · com.kiyori.feature.files.models.FileItem · 1 → 0 · 目标已无  
　639 · operit-ui--com-kiyori-feature-files · K/feature/files/components/FileListPane.kt · com.kiyori.feature.files.models.fileManagerJoinPath · 1 → 0 · 目标已无

## 批次、接口与条件门禁 · 2

640 · operit-ui--com-kiyori-feature-files · K/feature/files/components/FileManagerChrome.kt · com.kiyori.feature.browser.chrome. · 1 → 0 · 目标已无  
　641 · operit-ui--com-kiyori-feature-files · K/feature/files/components/FileManagerChrome.kt · com.kiyori.feature.browser.chrome.BrowserBottomBarAction · 1 → 0 · 目标已无  
　642 · operit-ui--com-kiyori-feature-files · K/feature/files/components/FileManagerChrome.kt · com.kiyori.feature.browser.chrome.BrowserBottomBarSlot · 1 → 0 · 目标已无  
　643 · operit-ui--com-kiyori-feature-files · K/feature/files/components/FileManagerChrome.kt · com.kiyori.feature.browser.chrome.WEB\_SESSION\_BROWSER\_BOTTOM\_ICON\_SIZE\_DP · 1 → 0 · 目标已无  
　644 · operit-ui--com-kiyori-feature-files · K/feature/files/components/FileManagerToolboxDrawer.kt · com.kiyori.feature.browser.chrome.KiyoriToolboxDrawer · 1 → 0 · 目标已无  
　645 · operit-ui--com-kiyori-feature-knowledge · K/feature/knowledge/screens/dialogs/MemoryDialogs.kt · com.kiyori.feature.knowledge.screens.memoryCategoryLabel · 1 → 0 · 目标已无  
　646 · operit-ui--com-kiyori-feature-knowledge · K/feature/knowledge/screens/dialogs/MemoryDialogs.kt · com.kiyori.feature.knowledge.screens.memoryKindLabel · 1 → 0 · 目标已无  
　647 · operit-ui--com-kiyori-feature-knowledge · K/feature/knowledge/screens/dialogs/MemoryDialogs.kt · com.kiyori.feature.knowledge.screens.memorySourceLabel · 1 → 0 · 目标已无  
　648 · operit-ui--com-kiyori-feature-settings · K/feature/settings/screens/ArtifactStorageSettingsScreen.kt · com.kiyori.app.ai.shell.KiyoriSettingsGroupSection · 1 → 0 · 目标已无  
　649 · operit-ui--com-kiyori-feature-settings · K/feature/settings/screens/GlobalDisplaySettingsScreen.kt · com.kiyori.feature.settings.components.KiyoriSettingsChoiceChipsRow · 1 → 0 · 旧路径已无  
　650 · operit-ui--com-kiyori-feature-settings · K/feature/settings/screens/GlobalDisplaySettingsScreen.kt · com.kiyori.feature.settings.components.KiyoriSettingsSectionCard · 1 → 0 · 旧路径已无  
　651 · operit-ui--com-kiyori-feature-settings · K/feature/settings/screens/GlobalDisplaySettingsScreen.kt · com.kiyori.feature.settings.components.KiyoriSettingsSectionDivider · 1 → 0 · 旧路径已无  
　652 · operit-ui--com-kiyori-feature-settings · K/feature/settings/screens/ModelConfigScreen.kt · com.kiyori.feature.settings.sections.SettingsSectionHeader · 1 → 0 · 目标已无  
　653 · operit-ui--com-kiyori-feature-settings · K/feature/settings/screens/ThemeSettingsScreen.kt · com.kiyori.feature.settings.screens.theme.ThemeSettingsContent · 1 → 0 · 旧路径已无  
　654 · operit-ui--com-kiyori-feature-settings · K/feature/settings/screens/ToolPermissionSettingsScreen.kt · com.kiyori.feature.settings.components.KiyoriSettingsSectionCard · 1 → 0 · 目标已无  
　655 · operit-ui--com-kiyori-feature-toolbox · K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt · com.kiyori.app.ai.shell.KiyoriSettingsSelection · 1 → 0 · 目标已无  
　656 · operit-ui--com-kiyori-feature-toolbox · K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt · com.kiyori.app.ai.shell.KiyoriSettingsSelectionOption · 1 → 0 · 目标已无  
　657 · operit-ui--com-kiyori-feature-toolbox · K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt · com.kiyori.app.ai.shell.KiyoriSettingsSelectionSheet · 1 → 0 · 目标已无  
　658 · operit-ui--com-kiyori-feature-toolbox · K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt · com.kiyori.feature.toolbox.screens.questionbank.DailyTrendPoint · 1 → 0 · 目标已无  
　659 · operit-ui--com-kiyori-feature-toolbox · K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt · com.kiyori.feature.toolbox.screens.questionbank.ImportPreviewReport · 1 → 0 · 目标已无  
　660 · operit-ui--com-kiyori-feature-toolbox · K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt · com.kiyori.feature.toolbox.screens.questionbank.QuestionBankParsers · 1 → 0 · 目标已无  
　661 · operit-ui--com-kiyori-feature-toolbox · K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt · com.kiyori.feature.toolbox.screens.questionbank.QuestionBankVectorIndex · 1 → 0 · 目标已无  
　662 · operit-ui--com-kiyori-feature-toolbox · K/feature/toolbox/screens/questionbank/ui/QuestionBankManageTab.kt · com.kiyori.feature.toolbox.screens.questionbank.RawQuestionInput · 1 → 0 · 目标已无  
　  
　2.3 A1 天气 206  
　  
　K/feature/toolbox/weather/ 下 191 条中，185 条在数据和呈现正常方向保留导入，6 条 UI 到实现改走界面端口。另 15 条工具依赖移到装配层。禁止让旧 runtime 工具读取 feature 状态，禁止复制缓存。天气文件没有旧 inherited 记录。细分 domain、data 的网络叶、provider、仓储、ui。WeatherHttpClient.kt:36,146 仅持有传输与取消安全结果，不得反向导入 provider。provider 只许该文件两个符号与 domain。data 上层可装配 provider 和 domain，UI 仅 domain、下列端口及原设计控件。非天气工具箱不获此权限。domain 用非空自身根、禁 android/androidx、app、data、runtime、ui 和天气 data/ui。domain → UI 与 provider → WeatherRepository 为 N 反例。  
　  
　新增 K/feature/toolbox/weather/domain/WeatherWorkspacePort.kt，在 K/integration/ai/weather/RepositoryWorkspacePort.kt 新建 internal class RepositoryWorkspacePort\(private val owner: WeatherRepository\) : WeatherWorkspacePort。属性直接 get\(\) = owner.workspaceState，其余同名方法逐一用相同位置参数转给 owner，不新增协程或缓存。override 不再写默认值。保留 data/WeatherRepository.kt:55 的原签名及 JVM 默认参数桥。新增只读三项直接转委托 WeatherLocationResolver.kt:374,396 与 data/provider/WeatherProvider.kt:55。UI 的 496、516 用 offlineCities/searchOfflineCities，538 用 normalizeAndValidateHost。WeatherAppScreen.kt:828 在内层函数，显式向下传列表，保留 take\(8\) 与城市页 take\(18\)。WeatherAppScreen.kt:122 只在入口通过装配函数取实例，WeatherCityManageScreen.kt:89、WeatherSettingsScreen.kt:88 改参数。K/app/shell/KiyoriSoftwareHome.kt:360 沿用同一实例。  
　  
　  
　package com.kiyori.feature.toolbox.weather.domain  
　  
　import kotlinx.coroutines.flow.StateFlow  
　  
　interface WeatherWorkspacePort \{  
　    val workspaceState: StateFlow\<WeatherWorkspaceState\>  
　    val offlineCities: List\<WeatherLocation\>  
　    fun searchOfflineCities\(query: String\): List\<WeatherLocation\>  
　    fun normalizeAndValidateHost\(rawHost: String?\): String?  
　    fun recordPermissionResult\(granted: Boolean\)  
　    fun ensureHydrated\(\)  
　    fun refreshPrimary\(force: Boolean = false\)  
　    fun refreshSlot\(slotId: String, force: Boolean = false\)  
　    fun selectActiveSlot\(slotId: String\)  
　    fun addAndSelectCity\(city: WeatherLocation\): String  
　    suspend fun searchCities\(query: String, adminFilter: String? = null\): List\<WeatherLocation\>  
　    fun removeCity\(slotId: String\)  
　    fun moveSavedCity\(fromIndex: Int, toIndex: Int\)  
　    fun setUseAutoLocation\(enabled: Boolean\)  
　    fun setSourceMode\(mode: WeatherSourceMode\)  
　    fun setTemperatureUnit\(unit: TemperatureUnit\)  
　    fun setPressureUnit\(unit: PressureUnit\)  
　    fun setWindSpeedUnit\(unit: WindSpeedUnit\)  
　    fun saveQWeatherConfig\(apiHost: String, apiKey: String?, defaultCity: String\)  
　    fun clearQWeatherConfig\(\)  
　    suspend fun testQWeatherConnection\(overrideHost: String? = null, overrideKey: String? = null\): QWeatherConnectivityResult  
　\}  
　  
　  
　工具侧让 K/runtime/tools/builtin/standard/StandardWeatherTools.kt:37–77 保持 Context 构造及 execute\(AITool\) 返回类型。K/runtime/tools/MediaAndToolboxToolRegistrations.kt:76–80 不改。新增下列两个文件，能力返回已编译的结果而非仓储。采用现有 kiyori-integration-operit 的装配方向，新增子包规则进一步限定只能接天气 data/domain、必要工具模型与端口。装配函数不得依赖工具实现。  
　  
　  
　// K/capability/weather/WeatherToolPort.kt  
　package com.kiyori.capability.weather  
　  
　import com.ai.assistance.operit.data.model.AITool  
　import com.ai.assistance.operit.data.model.ToolResult  
　  
　internal fun interface WeatherToolPort \{  
　    suspend fun execute\(tool: AITool\): ToolResult  
　\}  
　  
　  
　  
　// K/integration/ai/weather/WeatherBindings.kt  
　package com.kiyori.integration.ai.weather  
　  
　import android.content.Context  
　import com.kiyori.feature.toolbox.weather.data.WeatherRepository  
　import com.kiyori.feature.toolbox.weather.domain.WeatherWorkspacePort  
　import com.kiyori.capability.weather.WeatherToolPort

## 批次、接口与条件门禁 · 3

internal fun weatherWorkspace\(context: Context\): WeatherWorkspacePort =  
　    RepositoryWorkspacePort\(WeatherRepository.getInstance\(context.applicationContext\)\)  
　internal fun weatherTool\(context: Context\): WeatherToolPort =  
　    RepositoryWeatherTool\(context.applicationContext\)  
　  
　  
　为消除包间环，落地时把端口文件和 requireWeatherInteger\(key: String, raw: Any?, range: IntRange\): Int 的纯实现一起放入 K/capability/weather/WeatherToolPort.kt（包 com.kiyori.capability.weather）。给该包单独 owner，精确允许 AITool 与 ToolResult，禁止 runtime、feature、app、integration。新装配文件显式导入 com.kiyori.capability.weather.requireWeatherInteger。原工具文件保留整数校验委托供 WeatherToolRegressionTest.kt:15,32–35。K/integration/ai/weather/RepositoryWeatherTool.kt 实现 internal class RepositoryWeatherTool\(context: Context\) : WeatherToolPort，接收 38–542 的执行、分派与序列化，40 改 override，543 起私有 JSON 扩展随实现走。原工具仅 private val delegate = weatherTool\(context\) 和 suspend fun execute\(tool: AITool\): ToolResult = delegate.execute\(tool\)。工具 7–20、401 的天气符号只出现在新适配器。断言 16384 边界、30 秒超时、取消透传、schema 2、FREE\_ONLY、城市排序和明文凭据不出结果。  
　  
　2.4 A2 设置组件 95  
　  
　把 K/feature/settings/components/AssistantWorkspace.kt 七个 internal 原语与 KiyoriSettingsSectionPrimitives.kt 的卡、分隔、选择行原样下沉至 K/ui/components/settings/workspace/ 同名文件（com.kiyori.ui.components.settings.workspace）。保留资源、Focus、滚动居中、LocalKiyoriSettingsColors、无障碍和减弱动效。RadioRow 与 ColorChip 不在这批，不顺手搬。新包由已有 ui/\*\* 覆盖，\*\*无须改 TOML\*\*。原签名仅在仍有同包调用或二进制需求时作薄委托。下列均为声明草案，函数体取现有实现，导入沿用原文件，缺省值也属于合同。  
　  
　  
　// AssistantWorkspace.kt:85  
　@Composable  
　internal fun AssistantSections\(  
　    titles: List\<String\>,  
　    selected: Int,  
　    modifier: Modifier = Modifier,  
　    enabled: Boolean = true,  
　    onSelect: \(Int\) -\> Unit,  
　\): Unit  
　  
　// AssistantWorkspace.kt:241  
　@Composable  
　internal fun AssistantSearch\(  
　    query: String,  
　    placeholder: String,  
　    modifier: Modifier = Modifier,  
　    enabled: Boolean = true,  
　    onChange: \(String\) -\> Unit,  
　\): Unit  
　  
　// AssistantWorkspace.kt:270  
　@Composable  
　internal fun AssistantHeading\(  
　    title: String,  
　    detail: String? = null,  
　    modifier: Modifier = Modifier,  
　    emphasized: Boolean = false,  
　\): Unit  
　  
　// AssistantWorkspace.kt:296  
　@Composable  
　internal fun AssistantNoMatches\(  
　    modifier: Modifier = Modifier,  
　    title: String = stringResource\(R.string.assistant\_ws\_nothing\),  
　    description: String = stringResource\(R.string.assistant\_ws\_nothing\_hint\),  
　    onReset: \(\) -\> Unit,  
　\): Unit  
　  
　// AssistantWorkspace.kt:327  
　@Composable  
　internal fun AssistantStatusPill\(  
　    text: String,  
　    tone: KiyoriSemanticTone? = null,  
　    showDot: Boolean = false,  
　    modifier: Modifier = Modifier,  
　\): Unit  
　  
　// AssistantWorkspace.kt:367  
　@Composable  
　internal fun AssistantScopeBanner\(  
　    title: String,  
　    subtitle: String? = null,  
　    icon: ImageVector,  
　    iconTone: KiyoriSemanticTone,  
　    modifier: Modifier = Modifier,  
　    trailing: \(@Composable \(\) -\> Unit\)? = null,  
　\): Unit  
　  
　// AssistantWorkspace.kt:422  
　@Composable  
　internal fun AssistantInlineBanner\(  
　    message: String,  
　    modifier: Modifier = Modifier,  
　    isError: Boolean = false,  
　    tone: KiyoriSemanticTone? = null,  
　    icon: ImageVector = if \(isError \|\| tone == KiyoriSemanticTone.RED\) Icons.Outlined.ErrorOutline else Icons.Outlined.Info,  
　    actionLabel: String? = null,  
　    onAction: \(\(\) -\> Unit\)? = null,  
　\): Unit  
　  
　  
　  
　// KiyoriSettingsSectionPrimitives.kt:62  
　@Composable  
　internal fun KiyoriSettingsSectionCard\(  
　    title: String = "",  
　    subtitle: String = "",  
　    icon: ImageVector? = null,  
　    iconTone: KiyoriSemanticTone = KiyoriSemanticTone.BLUE,  
　    trailingHeader: \(@Composable \(\) -\> Unit\)? = null,  
　    footerNote: String = "",  
　    modifier: Modifier = Modifier,  
　    content: @Composable ColumnScope.\(\) -\> Unit,  
　\): Unit  
　  
　// KiyoriSettingsSectionPrimitives.kt:117  
　@Composable  
　internal fun KiyoriSettingsSectionDivider\(  
　    insetStart: Boolean = true,  
　\): Unit  
　  
　// KiyoriSettingsSectionPrimitives.kt:184  
　@OptIn\(ExperimentalLayoutApi::class\)  
　@Composable  
　internal fun \<T\> KiyoriSettingsChoiceChipsRow\(  
　    title: String,  
　    description: String = "",  
　    options: List\<Pair\<T, String\>\>,  
　    selected: T,  
　    onSelect: \(T\) -\> Unit,  
　    enabled: Boolean = true,  
　    modifier: Modifier = Modifier,  
　\): Unit  
　  
　  
　逐边表 A2 全部换根，原名称和 alias 不变。84 条设置内部，11 条跨域。不要重置查询词、选中索引或将 ViewModel 传入新层。KiyoriSettingsLayoutRegressionTest.kt:26 改读共享实现，复核 KiyoriSettingsDesignContractTest、搜索无结果与清除回调。正例涵盖空集合、溢出横滑与禁用，反例为 UI 直接读取设置仓储。  
　  
　2.5 A3 聊天组件 81  
　  
　75 条同域按文件定向。先把 PendingMessageQueuePanel.kt:45–50 枚举单独放同包 PendingQueueItemStatus.kt，保持包和枚举顺序；EngineSlashCommands.kt:5–22,34–41,139,158 本身是纯命令解析。两文件各有独立精确角色，前者只允许本身，后者仅 EngineId，拒绝 Android、Compose、app 和 UI 实现。ViewModel、Store、文件选择器只指向这几个纯类型与解析器。保留 PendingMessageQueueStore.kt:26–33 的锁和 StateFlow。禁止以同目录为由准许导入面板。  
　  
　  
　package com.kiyori.feature.chat.components.style.input.common  
　  
　enum class PendingQueueItemStatus \{ QUEUED, SUBMITTING, REJECTED, UNCONFIRMED \}  
　enum class EngineSlashActionKind \{ OPEN\_MODEL\_PANEL, OPEN\_PERMISSION\_DRAWER, OPEN\_CONTEXT\_STATS, COMPACT\_THREAD \}  
　data class EngineSlashCommand\(  
　    val id: String, val source: EngineId, val command: String, val aliases: List\<String\>,  
　    val title: String, val description: String, val action: EngineSlashActionKind,  
　    val enabled: Boolean = true, val disabledReason: String? = null,  
　\)  
　object EngineSlashCommands \{  
　    fun resolveForEngine\(engineId: EngineId, query: String, canCompact: Boolean,  
　        isGenerating: Boolean, isBound: Boolean\): List\<EngineSlashCommand\>  
　    fun isValidSlashTrigger\(text: String, slashIndex: Int\): Boolean  
　    fun consumeSlashToken\(text: String, cursorOffset: Int\): Pair\<String, Int\>  
　\}  
　  
　  
　对 agent/classic 分别 17 行，K/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:93–119 目前同时依赖 EngineAssembly、数据对象和 UI。先把 962 起编排移到同包独立 ComposerFollowUp.kt，保留签名，原源文件保留有需要的委托。限定只有编排调用单次 submitCoordinator，底层按钮只收回调。将 110–112 的芯片、进度、清理函数视作聊天域叶子，若原文件也依赖输入区，先把叶实现拆入原包 ComposerPreviewPrimitives.kt，不得建立反向调用。给 agent、classic 各自精确角色，只允许下表标出的 common 符号和根层进度类型；bubble/cursor 只消费渲染、展示配置、链接和 trace。ChatArea、part、screens 可指向指定 visual 或 trace 叶。禁止 visual 反向引用页面。保留既有聊天 API，无需把含业务对象的组件放到全局 ui。关键签名如下。  
　  
　  
　// KiyoriSharedComposerComponents.kt:151  
　fun resolveKiyoriComposerPrimaryMode\(  
　    isProcessing: Boolean,  
　    hasDraftOrAttachments: Boolean,  
　\): KiyoriComposerPrimaryMode  
　  
　// KiyoriSharedComposerComponents.kt:166  
　fun resolveKiyoriComposerMaxLines\(  
　    imeVisible: Boolean,  
　    fontScale: Float,  
　\): Int  
　  
　// KiyoriSharedComposerComponents.kt:187  
　fun shouldShowKiyoriComposerFullscreenButton\(  
　    text: String,  
　    measuredLineCount: Int = 1,  
　\): Boolean  
　  
　// KiyoriSharedComposerComponents.kt:205  
　@Composable  
　fun KiyoriComposerSurface\(  
　    chatInputTransparent: Boolean,  
　    chatInputFloating: Boolean,  
　    chatInputLiquidGlass: Boolean,  
　    chatInputWaterGlass: Boolean,  
　    hasBackgroundImage: Boolean,  
　    modifier: Modifier = Modifier,  
　    content: @Composable ColumnScope.\(\) -\> Unit,  
　\): Unit  
　  
　// KiyoriSharedComposerComponents.kt:308  
　@Composable  
　fun KiyoriComposerReplyBanner\(  
　    replyToMessage: ChatMessage?,  
　    onClearReply: \(\(\) -\> Unit\)?,  
　    modifier: Modifier = Modifier,  
　\): Unit  
　  
　// KiyoriSharedComposerComponents.kt:377  
　@Composable  
　fun KiyoriComposerAttachmentStrip\(  
　    attachments: List\<AttachmentInfo\>,  
　    onRemoveAttachment: \(String\) -\> Unit,  
　    onInsertAttachment: \(AttachmentInfo\) -\> Unit,  
　    modifier: Modifier = Modifier,  
　\): Unit  
　  
　// KiyoriSharedComposerComponents.kt:405  
　@Composable  
　fun KiyoriComposerStatusBanner\(  
　    showProcessingStatus: Boolean,  
　    processingMessage: String,  
　    processingColor: Color,  
　    determinateProgress: Float?,  
　    showLinearProgress: Boolean = false,

## 批次、接口与条件门禁 · 4

tokenLimitWarningMessage: String? = null,  
　    modifier: Modifier = Modifier,  
　\): Unit  
　  
　// KiyoriSharedComposerComponents.kt:484  
　@Composable  
　fun KiyoriComposerTextFieldZone\(  
　    value: TextFieldValue,  
　    onValueChange: \(TextFieldValue\) -\> Unit,  
　    placeholderText: String,  
　    enabled: Boolean,  
　    maxLines: Int,  
　    enableEnterToSend: Boolean,  
　    onEnterSubmit: \(\) -\> Unit,  
　    onPreviewKeyEvent: \(KeyEvent\) -\> Boolean,  
　    focusRequester: FocusRequester,  
　    visualTransformation: VisualTransformation,  
　    showFullscreenButton: Boolean,  
　    onOpenFullscreen: \(\) -\> Unit,  
　    onTextLayout: \(TextLayoutResult\) -\> Unit,  
　    modifier: Modifier = Modifier,  
　\): Unit  
　  
　// KiyoriSharedComposerComponents.kt:579  
　@Composable  
　fun KiyoriComposerActionButton\(  
　    icon: ImageVector,  
　    contentDescription: String,  
　    onClick: \(\) -\> Unit,  
　    modifier: Modifier = Modifier,  
　    enabled: Boolean = true,  
　    active: Boolean = false,  
　    rotationDegrees: Float = 0f,  
　    badgeColor: Color? = null,  
　    containerColor: Color? = null,  
　    contentColor: Color? = null,  
　    showBorder: Boolean = true,  
　    iconSize: Dp = KiyoriComposerMetrics.IconSize,  
　    touchTargetSize: Dp = KiyoriComposerMetrics.MinTouchTarget,  
　    testTag: String? = null,  
　\): Unit  
　  
　// KiyoriSharedComposerComponents.kt:689  
　@Composable  
　fun KiyoriComposerStopButton\(  
　    onStop: \(\) -\> Unit,  
　    modifier: Modifier = Modifier,  
　\): Unit  
　  
　// KiyoriSharedComposerComponents.kt:717  
　@OptIn\(ExperimentalFoundationApi::class\)  
　@Composable  
　fun KiyoriComposerPrimarySendButton\(  
　    mode: KiyoriComposerPrimaryMode,  
　    isOverTokenLimit: Boolean = false,  
　    enabled: Boolean = true,  
　    showProcessingProgress: Boolean = false,  
　    processingColor: Color = MaterialTheme.colorScheme.primary,  
　    determinateProgress: Float? = null,  
　    onClick: \(\) -\> Unit,  
　    onLongPressSendOptions: \(\(\) -\> Unit\)? = null,  
　    modifier: Modifier = Modifier,  
　\): Unit  
　  
　// KiyoriSharedComposerComponents.kt:877  
　@Composable  
　fun KiyoriComposerSendOptionsMenu\(  
　    expanded: Boolean,  
　    onDismiss: \(\) -\> Unit,  
　    hasText: Boolean,  
　    onSendNow: \(\) -\> Unit,  
　    onQueueMessage: \(\) -\> Unit,  
　    onOpenFullscreen: \(\) -\> Unit,  
　    onClearDraft: \(\) -\> Unit,  
　\): Unit  
　  
　// KiyoriSharedComposerComponents.kt:962  
　internal fun dispatchComposerInTurnFollowUp\(  
　    context: Context,  
　    scope: CoroutineScope,  
　    activeChatId: String?,  
　    execution: ConversationExecution?,  
　    userMessageText: String,  
　    attachments: List\<AttachmentInfo\>,  
　    currentChatIdProvider: \(\) -\> String?,  
　    currentMessageTextProvider: \(\) -\> String,  
　    onUserMessageChange: \(TextFieldValue\) -\> Unit,  
　    onQueueMessage: \(\) -\> Unit,  
　    onShowToast: \(String\) -\> Unit,  
　\): Unit  
　  
　  
　跨域 6 条按以下五个切口实施。  
　  
　1. K/ui/chat/QuotaLabels.kt 抽 ChatStatisticsFormatter.kt:119,138 两个纯函数，旧 object 调用它们。CodexAccountsPage.kt:103–104 改用 QuotaLabels。  
　2. K/integration/ai/settings/SubagentSettingsContent.kt 接收 SubagentSettingsSheet.kt:124 的有状态内容及其私有辅助，保留原 API 入口转发。现有 ApiPreferences 和 ModelConfigManager 只在原内容的一份实现获取，抽屉与设置共用一层滚动。禁止下沉到无状态控件包。  
　3. ThemeSnapshotPreview.kt:18,50 去掉 ChatStyle，直接传 bubble = bubble。ThemeSettingsPreviewComponents.kt:66,81,142,236 自身去除 ChatStyle import，把参数改为 bubble: Boolean，判定改为 bubble 和 \!bubble。ThemeSettingsChatTab.kt:1116 用 bubble = previewChatStyle == ChatStyle.BUBBLE。原 enum 留在 ChatArea，清掉预览实现旧冻结键。  
　4. K/ui/common/markdown/CodeBlockVisualSlot.kt 定义唯一 Local 和渲染接口。NativeVisualCardRenderer.kt:95–107 旧接口继承新接口并 override Render，老 Local 转委托，provider、两处 Markdown 与 bubble/cursor 收敛到同一对象。注意 ProvidableCompositionLocal 泛型不变性，不能把新泛型强转旧泛型。若旧公开类型必须原样保留，使用旧 provider 在边界提供只读渲染函数适配，禁止双向同步。  
　5. K/ui/engines/EngineApprovalSheet.kt 承接旧文件的原实现和私有呈现依赖。ConversationToolsPanel.kt:39,403 去 import，直接同包调用。旧公开函数以原入参转发。审批键 sessionInstanceId、hostEpoch、rpcId、requestDigest 和 submitted 防重保留。  
　  
　  
　// com.kiyori.ui.chat  
　internal object QuotaLabels \{  
　    fun formatQuotaWindowTitle\(windowDurationMins: Long?, isPrimary: Boolean = true\): String  
　    fun formatQuotaPercent\(percent: Double?\): String?  
　\}  
　// com.kiyori.ui.common.markdown  
　fun interface CodeBlockVisualRenderer \{  
　    @Composable fun Render\(index: Int, language: String, rawJson: String,  
　        isClosed: Boolean, enableDialogs: Boolean, modifier: Modifier\)  
　\}  
　val LocalCodeBlockVisualRenderer = compositionLocalOf\<CodeBlockVisualRenderer?\> \{ null \}  
　  
　  
　  
　// SubagentSettingsSheet.kt:124  
　@Composable  
　fun SubagentSettingsContent\(  
　    modifier: Modifier = Modifier,  
　    contentPadding: PaddingValues = PaddingValues\(horizontal = 16.dp, vertical = 12.dp\),  
　    initialAnchor: KiyoriSettingsAnchor? = null,  
　\): Unit  
　  
　  
　  
　// EngineApprovalSheet.kt:70  
　@Composable  
　fun EngineApprovalSheet\(  
　    request: PendingRequestRef?,  
　    queueIndex: Int = 1,  
　    queueTotal: Int = 1,  
　    onDismiss: \(\) -\> Unit,  
　    onDecide: \(PendingRequestRef, UserDecision\) -\> Unit,  
　    onSubmitAnswer: \(\(PendingRequestRef, InteractionAnswer\) -\> Unit\)? = null,  
　\): Unit  
　  
　  
　验收 ComposerSubmissionRaceTest、PendingMessageQueueStoreTest、PendingQueueSubmissionTest、AiHeaderAndComposerRefactorTest。双风格空草稿录音、有草稿发送、处理中停止或排队、确认未达、拒绝后恢复、斜杠命令不吞 URL、重复审批与链接拦截均须保留。新 ui 和 integration.ai 文件沿用原角色，仅域内叶子按 2.1 加窄角色。  
　  
　2.6 A4 app.ai 96  
　  
　按目标独占分成 shell 43、navigation 28、components 21、草稿 4。37 条来自 app.ai 自身，59 条是外部消费者。禁止新增全局路由状态。具体落点如下。  
　  
　\*\*壳层\*\*。K/app/ai/screens/AiScreens.kt:135 持有 sealed Screen。保留 32–54 对具体页面的 9 个导入，792、817、838、861 的 4 个 FQN 收为 3 个显式导入。仅此装配文件建立窄角色，列出这 12 个页面叶符号，禁止壳反向依赖 Screen，禁止扩大 app.ai 根。在本批仍保留 A5r 的 12 个 feature 诊断。660、688 的 AgentSettingsPage 分支、959、999 的 KiyoriRuntimePage 分支都须测，保留两个 Antigravity 入口的不同返回路径。  
　  
　K/app/ai/shell/KiyoriSettingsUi.kt:78–224,327–541,542–833 的选项数据、尺寸、组、行、选择弹层、Hub 行和其私有辅助移至 K/ui/components/settings/hub/KiyoriSettingsUi.kt，包 com.kiyori.ui.components.settings.hub。以声明边界为准，224 和 327 表示函数声明位置。旧包同名内部类型用 typealias 连接新数据类型，旧调用需要的转发不得再创建另一份状态。28 条消费换根。  
　  
　  
　internal enum class KiyoriSettingsRowKind \{ NAVIGATION, TOGGLE \}  
　internal data class KiyoriSettingsSelectionOption\(  
　    val label: String, val description: String? = null, val selected: Boolean, val onSelect: \(\) -\> Unit,  
　\)  
　internal data class KiyoriSettingsSelection\(  
　    val title: String, val currentValue: String, val options: List\<KiyoriSettingsSelectionOption\>,  
　\)  
　  
　  
　  
　// KiyoriSettingsUi.kt:104  
　@Composable  
　internal fun KiyoriSettingsGroupSection\(  
　    title: String,  
　    description: String,  
　    modifier: Modifier = Modifier,  
　    content: @Composable ColumnScope.\(\) -\> Unit,  
　\): Unit  
　  
　// KiyoriSettingsUi.kt:119  
　@Composable  
　internal fun KiyoriSettingsRow\(  
　    title: String,  
　    description: String,  
　    kind: KiyoriSettingsRowKind,  
　    icon: ImageVector? = null,  
　    iconTone: KiyoriSemanticTone = KiyoriSemanticTone.BLUE,  
　    value: String? = null,  
　    checked: Boolean = false,  
　    enabled: Boolean = true,  
　    onClick: \(\) -\> Unit,  
　\): Unit  
　  
　// KiyoriSettingsUi.kt:224  
　@Composable  
　internal fun KiyoriSettingsDivider\(\): Unit  
　  
　// KiyoriSettingsUi.kt:327  
　@Composable  
　internal fun KiyoriSettingsSelectionSheet\(  
　    selection: KiyoriSettingsSelection,  
　    onDismiss: \(\) -\> Unit,  
　    onSelect: \(KiyoriSettingsSelectionOption\) -\> Unit,  
　    searchable: Boolean = false,  
　\): Unit  
　  
　// KiyoriSettingsUi.kt:552  
　@Composable  
　internal fun KiyoriHubSettingsSection\(  
　    title: String? = null,  
　    footer: String? = null,  
　    modifier: Modifier = Modifier,  
　    content: @Composable ColumnScope.\(\) -\> Unit,  
　\): Unit  
　  
　// KiyoriSettingsUi.kt:570  
　@Composable  
　internal fun KiyoriHubLineIcon\(  
　    imageVector: ImageVector,  
　    danger: Boolean = false,  
　    enabled: Boolean = true,  
　\): Unit  
　  
　// KiyoriSettingsUi.kt:587  
　@Composable  
　internal fun KiyoriHubSettingsRow\(  
　    title: String,

## 批次、接口与条件门禁 · 5

subtitle: String? = null,  
　    icon: ImageVector? = null,  
　    iconTone: KiyoriSemanticTone = KiyoriSemanticTone.BLUE,  
　    tinted: Boolean = true,  
　    value: String? = null,  
　    valueTone: KiyoriSemanticTone? = null,  
　    danger: Boolean = false,  
　    enabled: Boolean = true,  
　    chevron: Boolean = true,  
　    highlighted: Boolean = false,  
　    leadingContent: \(@Composable \(\) -\> Unit\)? = null,  
　    contour: KiyoriFeedbackContour? = null,  
　    trailing: \(@Composable \(\) -\> Unit\)? = null,  
　    modifier: Modifier = Modifier,  
　    onClick: \(\(\) -\> Unit\)? = null,  
　\): Unit  
　  
　// KiyoriSettingsUi.kt:733  
　@Composable  
　internal fun KiyoriHubSwitchRow\(  
　    title: String,  
　    checked: Boolean,  
　    onCheckedChange: \(Boolean\) -\> Unit,  
　    subtitle: String? = null,  
　    icon: ImageVector? = null,  
　    iconTone: KiyoriSemanticTone = KiyoriSemanticTone.BLUE,  
　    tinted: Boolean = false,  
　    enabled: Boolean = true,  
　    highlighted: Boolean = false,  
　    contour: KiyoriFeedbackContour? = null,  
　    modifier: Modifier = Modifier,  
　\): Unit  
　  
　// KiyoriSettingsUi.kt:828  
　@Composable  
　internal fun KiyoriHubRowDivider\(hasLeadingIcon: Boolean = true\): Unit  
　  
　  
　\*\*嵌入与外观\*\*。K/app/ai/components/AppContent.kt:110–120 的 21 条目标在 K/ui/components/settings/EmbeddedSettingsNavigation.kt 创建唯一一组 Local，旧内部类型以 typealias 指向新类，旧只读属性引用同一实例，保留无宿主行为。WebToAppAppearanceActivity.kt:15–19,47–63 删两条外观壳 import，改调 K/integration/ai/settings/WebAppearanceEntry.kt。该装配入口直接调用 KiyoriAppearanceCenterPage.kt:180，按 KiyoriApplicationSettingsPages.kt:194–210 传参并禁止聊天入口（showChatAppearanceLink = false、onOpenChatAppearance = \{\}），导航仍由主进程持有。webtoapp 精确记录只补该入口，禁止打开 data、runtime。22–23 两条 feature 边在 A5r 处理。  
　  
　  
　// com.kiyori.ui.components.settings  
　internal data class KiyoriEmbeddedSettingsNavigation\(  
　    val icon: KiyoriSettingsNavigationIcon, val onClick: \(\) -\> Unit,  
　\)  
　internal val LocalKiyoriEmbeddedSettingsNavigation =  
　    compositionLocalOf\<KiyoriEmbeddedSettingsNavigation\> \{  
　        error\("Kiyori embedded settings navigation is not available"\)  
　    \}  
　internal val LocalOpenKiyoriNetworkProxy = compositionLocalOf\<\(\) -\> Unit\> \{ \{\} \}  
　internal val LocalOpenKiyoriSystemPermissions = compositionLocalOf\<\(\) -\> Unit\> \{ \{\} \}  
　internal val LocalOpenKiyoriGlobalSettingsSearch = compositionLocalOf\<\(String\) -\> Unit\> \{ \{\} \}  
　// com.kiyori.integration.ai.settings  
　@Composable internal fun WebAppearanceEntry\(  
　    onOpenGlobalFont: \(\) -\> Unit, onOpenLanguage: \(\) -\> Unit, modifier: Modifier = Modifier,  
　\): Unit  
　  
　  
　\*\*导航\*\*。K/app/ai/navigation/AiHostCompositionLocals.kt:19–27 的五个 Local 移入 K/ui/components/navigation/AiHostActions.kt，旧 public val 保留同类型 getter。K/integration/ai/KiyoriBangumiAccountSection.kt:3–4,180,183 也换到新 AccountSite 与 LocalAccountWeb，这是非报错消费者，不加消减数。K/app/KiyoriApp.kt:37 可继续沿用旧 Local getter，避免额外变更根层 import。仅上层提供，保留原 null 分支。AccountWeb.kt:18–37 的封闭站点集与 forUrl 移到 K/ui/components/accounts/AccountSite.kt。保留私有构造和等值检查，portal 仍只接受 KiyoriAccountRepository 的 originUrl，禁止为复用开放任意 URL。AccountWeb 40–74 实现下方打开接口，页签、最后站点、resume、close 只留该类。76 的 Local 改为只暴露接口，K/app/KiyoriApp.kt:331,983,1305 仍提供同一实例。DeviceCodeActions.kt:17 和 LoginBrowserPicker.kt:21–78 及 LoginBrowser 类型整体下沉到 K/ui/components/accounts/，保留敏感剪贴板标记、明确包、HTTPS 校验和先选后建请求。旧同包调用补 import，AccountWebTest 继续校验白名单。调用者若需原 web 的更多操作，留在装配层，禁止扩展页面能力。  
　  
　  
　// com.kiyori.ui.components.navigation  
　val LocalOpenUrlInBrowser = compositionLocalOf\<\(\(String\) -\> Unit\)?\> \{ null \}  
　internal val LocalOpenCodexAccounts = compositionLocalOf\<\(\(\) -\> Unit\)?\> \{ null \}  
　val LocalOpenCodexSettings = compositionLocalOf\<\(\(\) -\> Unit\)?\> \{ null \}  
　internal val LocalOpenAntigravityAccount = compositionLocalOf\<\(\(\) -\> Unit\)?\> \{ null \}  
　internal val LocalAntigravityOpenedFromChat = compositionLocalOf \{ false \}  
　// com.kiyori.ui.components.accounts  
　internal fun interface AccountSiteOpener \{ fun open\(site: AccountSite\) \}  
　internal val LocalAccountWeb = staticCompositionLocalOf\<AccountSiteOpener?\> \{ null \}  
　internal fun Context.copyLoginSecret\(label: String, value: String\): Boolean  
　@Composable internal fun rememberBrowserChoice\(\): \(\(LoginBrowser\) -\> Unit\) -\> Unit  
　  
　  
　  
　// DeviceCodeActions.kt:17  
　@Composable  
　internal fun DeviceCodeActions\(  
　    code: String,  
　    site: AccountSite,  
　    validity: String,  
　    enabled: Boolean,  
　    onOpen: \(String\) -\> Unit,  
　\): Unit  
　  
　  
　  
　// LoginBrowserPicker.kt:78  
　@Composable  
　internal fun LoginBrowserPicker\(  
　    onDismiss: \(\) -\> Unit,  
　    onSelect: \(LoginBrowser\) -\> Unit,  
　    onCopyLink: \(\(\) -\> Unit\)? = null,  
　\): Unit  
　  
　  
　\*\*工具与草稿\*\*。K/runtime/tools/SystemAndUiToolRegistrations.kt:66–71 只需 environment\_setup。K/integration/ai/navigation/EnvironmentSetup.kt 提供具体委托。复用 AppNavigationModels.kt:173–198 的唯一安装与清除机制，沿用 SCRIPT、Main.immediate、confirmation\_required 和 executed=false。ChatViewModel.kt:819,822,875,877 保留公开 overload 的原 request 类型和 JVM 描述符。819 对应的精确角色只允许 PendingChatDraftRequest 这一不可变入参，不能访问 Handler。875 换窄值对象，822、877 换注入命令端口。无需让 ViewModel 持有第二个可变请求。AIChatScreen.kt:589 旧调用不变。  
　  
　  
　// K/integration/ai/navigation/EnvironmentSetup.kt  
　internal fun openEnvironmentSetup\(category: String, components: String\) =  
　    AppRouterGateway.navigate\("native.environment\_setup",  
　        mapOf\("category" to category, "components" to components\)\)  
　// K/capability/chat/DraftPort.kt  
　internal data class DraftInput\(val requestId: String, val source: String, val text: String\)  
　internal interface DraftPort \{  
　    fun claim\(request: DraftInput\): Boolean  
　    fun release\(requestId: String\)  
　    fun clearPendingDraftIfMatches\(requestId: String\): Boolean  
　\}  
　// K/integration/ai/navigation/DraftBindings.kt  
　internal object DraftBindings : DraftPort \{  
　    override fun claim\(request: DraftInput\): Boolean =  
　        PendingChatDraftHandler.claim\(PendingChatDraftRequest\(request.requestId, request.source, request.text\)\)  
　    override fun release\(requestId: String\) = PendingChatDraftHandler.release\(requestId\)  
　    override fun clearPendingDraftIfMatches\(requestId: String\): Boolean =  
　        PendingChatDraftHandler.clearPendingDraftIfMatches\(requestId\)  
　\}  
　  
　  
　DraftPort 文件单列纯能力角色，仅自身包。用 ViewModel 内部构造接端口，原构造由 DraftBindings 委托。原 K/app/ai/PendingChatDraftHandler.kt:12–32,45–53 按数据相等及 requestId 判定。保持空稿、并发 claim、请求被替换、写入失败和 finally release 行为（878、893、903）。断言同一请求只提交一次，旧任务不能清空后来请求。额外覆盖 KiyoriSettingsCrossHostReturnTest、KiyoriSettingsRouterLifecycleTest。  
　  
　\*\*路径型测试联动\*\*。将下列断言按实际职责迁移。若新旧文件各保留部分职责，分别读取并逐一检查。不得连接两个文本伪造消费关系。T/ 是 apps/android/src/test/java/com/kiyori/。  
　  
　旧路径引用 · 迁移动作  
　  
　T/app/ai/shell/KiyoriSettingsLayoutRegressionTest.kt:25–27 · Prompts 调用检查留在原页，AssistantSections 的布局断言读共享 workspace 文件  
　T/app/ai/shell/KiyoriSettingsSelectionSheetContractTest.kt:12,25 · 读新 hub 文件，保留 LazyColumn、weight、独立滚动和主题断言  
　T/feature/settings/KiyoriSettingsDesignContractTest.kt:34–43 · 分组和行的源码断言读新 hub 实现  
　T/ui/components/KiyoriBottomDrawerMigrationContractTest.kt:42、T/app/ai/shell/KiyoriSettingsPagesTest.kt:406、T/app/ai/shell/KiyoriSettingsRebuildTest.kt:471 · 逐项切换抽屉、页面和重建相关实现位置  
　ci/test/test\_application\_network\_proxy\_contract.py:248、ci/test/test\_architecture\_boundaries.py:2324,2369,2381 · 按保留或移动的实际符号维护消费断言，旧外观约束不能删除  
　T/app/ai/navigation/AccountWebTest.kt:15,34–38 · 引入新 AccountSite，保留站点白名单和附加 state 的拒绝断言  
　  
　追加 .\\.venv\\Scripts\\python.exe -B -m unittest discover -s ci/test -p test\_application\_network\_proxy\_contract.py，T 增加 \*KiyoriBottomDrawerMigrationContractTest\*。  
　  
　2.7 A5i 与 A5u，再消 29

## 批次、接口与条件门禁 · 6

\*\*A5i\*\*。libraries/agent-runtime-contract/src/main/java/com/kiyori/engine/ipc/ 的 antigravity/AntigravityAccount.kt:6–43、AntigravitySessionParcels.kt、AntigravityQuota.kt 及 SandboxStorageContract.kt:19,191–238 定义传输合同。保留 AIDL、包和 parcel 原貌。只给 549–564 的五个 integration 文件精确角色。继承 kiyori-integration-operit 原允许根的必要子集，额外仅允许对应合同类型。保留原父角色以满足检查器 10407–10420。按以下清单将通配改显式，严禁开放 engine.ipc 根。通配在原检查器中各是一条，展开后每个新 import 都必须合法。  
　  
　- AntigravityAccountOwner.kt:20–23,169 仅 IAntigravityEvents、IAntigravityRuntime 与 antigravity 下 Operation、LoginInput、Step、Result、Check、Report、AntigravityCatalogSnapshot、AntigravityQuota。Result 保留显式名称，去重复。Binder 死亡、解绑和凭据仍由原实例处理。  
　- AntigravityBinding.kt:9 仅 COMPONENT、SERVICE、CHECK\_ACTIVITY、BIND\_ACTION、PERMISSION、AntigravitySessionContract。检查 30–60 的签名、权限和 exported 条件不变。  
　- DefaultConnectionDirectory.kt:53,61 收成单个 Operation 导入，只对 LOGOUT 执行旧动作。ModelDirectory.kt:387 仅 AntigravityCatalogSnapshot。  
　- RuntimeSandboxStorageRepository.kt:7–13 只允许表中七项。不得把 binder 类型扩至 UI。新增 K/integration/ai/engines/SandboxOverviewReader.kt 给消费者只读投影，现有仓储 63、69 实现。保持流的释放、写入授权、远端身份与取消语义。  
　  
　  
　package com.kiyori.integration.ai.engines  
　import com.kiyori.capability.engines.EngineId  
　  
　internal interface SandboxOverviewReader \{  
　    suspend fun inspectAll\(\): List\<RuntimeSandboxOverview\>  
　    suspend fun inspect\(engineId: EngineId\): RuntimeSandboxOverview  
　\}  
　  
　  
　N 负例是任一其他 integration 文件导入 IAntigravityRuntime、任一 UI 直调 binder。回归 AntigravityBindingTest、AntigravityIntegrationTest、RuntimeSandboxStorageAndWorkspaceContractTest。AIDL 生成物只通过编译和互操作确认。  
　  
　\*\*A5u\*\*。085–089、091、197、566–571 是共享 theme 或 ui 控件，保留源 import，已有精确角色只增表中符号；目录角色 anime、scanner 新设精确文件项，不改目录。089 与 087 共用一个 Local。只读外观，不读取偏好或仓储。设计值继续由 K/design/theme 提供，禁止复制第二组外观或跨功能实例。此批无新业务 API。若用共同呈现槽，目标 K/ui/components/ResolvedAppearanceContent.kt 的签名为 @Composable internal fun ResolvedAppearanceContent\(content: @Composable \(KiyoriResolvedAppearance?\) -\> Unit\): Unit，实现仅 content\(LocalKiyoriResolvedAppearance.current\)。不为一处属性新造持有者。N 必须拒绝阅读 chrome 引用 app、数据或新未登记控件。KiyoriReaderChromeTest 加亮暗、透明与低动效快照。  
　  
　2.8 余下条件批次  
　  
　\*\*A5r · 111 条\*\*。以下按表中源文件落实。每个分支先补旧行为断言再替换，接口缺少兼容证明时不开放 TOML，不把债移给新文件。  
　  
　- AiScreens.kt 的 12 个跨域页以 K/integration/ai/settings/AiSettingsDestinations.kt 组装，参数沿用页面实际签名。旧 sealed Screen 与 routeId 不动。AccountWeb.kt:14 的浏览器内容在 K/integration/ai/accounts/AccountBrowserLayer.kt 组装，保留 KiyoriBrowserHome 的现有退出合同。权限、文件工具、沙盒和工具箱预览沿相同的明确回调边界接入，浏览器 session 不能复制。WebToApp 的字体、语言入口只让 WebAppearanceEntry 调原页面。装配层沿既有 integration.ai 允许方向。  
　- EnvironmentVariablesScreen.kt 的 16 个环境编辑目标拆为 K/integration/ai/settings/EnvironmentEdits.kt 中的双存储提交与 K/ui/components/settings/environment/EnvironmentGroups.kt 的纯投影。保留失败类型、失败后基线与展开项。主题 8 个 Tab/Shared/Footer、题库 7 个同域数据操作按 A1 同样分出呈现和操作端口。扩展分类 3 项移到 ui/components，记忆详情与分类文案先分离再消除 dialogs 双向引用。设置不新建第二个 MemoryViewModel，权限沿已有 owner。  
　- ConversationRoute.kt:3,46 不引入运行时类型，先在原装配层转换 AccountInferenceProfile，保留已有请求冻结语义。RuntimeArchitecture.kt:3–4,157,240 接收下方不可变投影。WorkspaceAccessResolver.kt:8,53 改收 WorkspaceBoundaryReader，WorkspaceRootRepository.kt:84,86,173,215 实现，不得绕过最具体挂载或 SSH 指纹校验。AcpHostTools.kt:5,106,109 依赖有界读取合同，保持 Content-Length 拒绝规则。CodexEngineAdapter.kt:1873 把 stagedWrites 清理与 onRunSettled 合并为宿主提供的完成回调，分别隔离失败。Antigravity 连接与锁留原 owner。  
　- ArtifactReceiptRepository 注入密文读写，Quota 的快照与归约区分，platform 只能接值。RunDeliveryCoordinator 经映射接收不可变变体投影，绝不移动 MessageVariantEntity。RawSnapshotBackupManager.kt:17 为保护区，001 不允许直接删 import 或改兼容源。先在题库 owner 形成独立备份合同、验证存量备份，再单独评审兼容接线。工具路径与数据库锁未通过前保留失败。其余 UI、IPC 与运行时见逐边表，原声明不动时先切消费端，再对窄角色写反例。  
　  
　  
　// K/capability/engines/RuntimeInputs.kt  
　internal data class CompanionProbeInput\(  
　    val state: RuntimeInstallState, val hasIssue: Boolean, val cliVersion: String?,  
　\)  
　internal data class DshProbeInput\(  
　    val hostPaired: Boolean, val accountSignedIn: Boolean,  
　    val sessionProtocolSupported: Boolean, val sessionTransportVerified: Boolean, val modelCount: Int,  
　\)  
　internal interface WorkspaceBoundaryReader \{  
　    fun getRoot\(rootKey: String\): WorkspaceRootRecord?  
　    fun getMount\(rootKey: String, environmentKey: String\): WorkspaceRootMount?  
　    fun findMostSpecificBoundaryFor\(rootKey: String, environmentKey: String, relativePath: String\): WorkspaceRootRecord?  
　    fun verifyRemoteHostFingerprint\(rootKey: String, environmentKey: String, currentFingerprint: String\): Boolean  
　\}  
　// K/runtime/engines/acp/BoundedBodyReader.kt  
　internal interface BoundedBodyReader \{  
　    fun parseContentLengthHeader\(rawHeader: String?\): Long?  
　    fun readBytes\(inputStream: java.io.InputStream, contentLength: Long, maxBytes: Int\): ByteArray  
　\}  
　  
　  
　A5r 的推理投影字段以 K/runtime/api/chat/llmprovider/AccountInferenceProfile.kt:18–29 为准，禁止复制临时凭据、模型配置或 toTransientModelView 方法。保留原运行时数据类。新文件 K/capability/engines/FrozenInferenceInput.kt 与 RuntimeInputs 同角色，不增加 TOML 运行时准入。  
　  
　  
　package com.kiyori.capability.engines  
　  
　import com.kiyori.capability.accounts.ConnectionId  
　  
　internal data class FrozenInferenceInput\(  
　    val bindingId: BindingId, val connectionId: ConnectionId, val grantEpoch: Long,  
　    val modelSlug: String, val displayName: String, val effortId: String?,  
　    val supportsVision: Boolean, val supportsTools: Boolean, val supportsWebSearch: Boolean,  
　    val officialEndpoint: String,  
　\)  
　  
　  
　先在现有装配点逐字段等值转换。BindingId、ConnectionId 使用原类型的显式 import，grantEpoch、真实端点和冻结模型身份禁止重新查默认值。未闭合公开签名与序列化兼容前不把此项计入净减。  
　  
　\*\*A7 · 20 条\*\*。663 对照 apps/android/src/main/AndroidManifest.xml 与检查器 2256–2366 逐项核组件、进程、导出、权限、provider authorities。664–667 核字面量身份，668–676 对照 1956–2041 的 API 多重集，核天气 LEGACY\_PREFS\_NAME、新 prefs、屏控与终端设置的真实持有者。677–682 六个文件逐个审差异，用旧库副本验证 34→35→36→37、旧备份读取、损坏恢复和事务回滚。无新 Kotlin 包或 TOML 变更。只更新验证通过的单一锁项。  
　  
　\*\*A8 · 18 条\*\*。按 683–700 明细，回放检查器 2623、2722、3056、3149、3365、3618、3738、3958 的方法。Application、KiyoriApp、ShellState、AppShell 继续各自负责启动、装配、状态、呈现。K/app/shell/KiyoriSoftwareHome.kt:104–107,360 已消费天气投影，失效的私有颜色与图标契约以现行视觉回归替换，禁止为测试恢复第二套状态。负例是重复持有者和重复消费退出事件。无新增包或 TOML。  
　  
　\*\*A9 · 28 条\*\*。K/design/theme/KiyoriBrowserTheme.kt:11–18 使用 resolved 色板与形状、继承字体且 content = content。检查器 1422–1570 应允许此具名调用并拒绝丢失 content；旧独立中性色断言改成继承宿主断言须先获视觉合同确认。KiyoriTypography.kt、LiquidGlass.kt、根主题偏好及消费集合逐项核对。检查器 9216–9322 的日志消费和遗留调用走 KiyoriLogger，保留兼容 AppLogger 的静态 mock。K/platform/storage/KiyoriPaths.kt 与 KiyoriBackupPaths.kt 保留原路径和历史恢复测试。无 TOML 宽限。清单中的集合摘要取自 Route 4，不能当作候选哈希。  
　  
　663–728 合同定位  
　  
　  
　663 ARCH008 manifest semantic structure changed: phase=m03 expected \[摘要\], found \[摘要\]  
　664 ARCH009/ARCH010 stable literal count changed: 'const val CURRENT\_SCHEMA\_VERSION: Int = 34' expected 1, found 0  
　665 ARCH009/ARCH010 stable literal count changed: '"app\_database"' expected 18, found 22  
　666 ARCH009/ARCH010 stable literal count changed: 'com.operit.' expected 24, found 30  
　667 ARCH009/ARCH010 stable literal count changed: '"kiyori\_home\_weather"' expected 1, found 2  
　668 ARCH009 missing persistence API contract: K/app/ai/weather/KiyoriWeatherRepository.kt getSharedPreferences PREFERENCES\_NAME  
　669 ARCH009 missing persistence API contract: K/feature/settings/screens/GlobalDisplaySettingsScreen.kt getSharedPreferences "floating\_chat\_prefs"  
　670 ARCH009 unexpected persistence API contract: apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt SQLiteDatabase.openDatabase qbFile.absolutePath  
　671 ARCH009 unexpected persistence API contract: K/feature/settings/screens/ScreenControlSettingsScreen.kt getSharedPreferences "floating\_chat\_prefs"  
　672 ARCH009 unexpected persistence API contract: K/feature/toolbox/weather/data/WeatherCacheStore.kt getSharedPreferences LEGACY\_PREFS\_NAME

## 批次、接口与条件门禁 · 7

673 ARCH009 unexpected persistence API contract: K/feature/toolbox/weather/data/WeatherCacheStore.kt getSharedPreferences PREFS\_NAME  
　674 ARCH009 unexpected persistence API contract: K/feature/toolbox/weather/data/WeatherConfigStore.kt getSharedPreferences LEGACY\_PREFS\_NAME  
　675 ARCH009 unexpected persistence API contract: K/feature/toolbox/weather/data/WeatherConfigStore.kt getSharedPreferences PREFS\_NAME  
　676 ARCH009 unexpected persistence API contract: K/integration/ai/engines/EngineAssembly.kt getSharedPreferences "terminal\_settings"  
　677 ARCH009/ARCH010 critical contract file changed: apps/android/src/compatibility/java/com/ai/assistance/operit/data/db/AppDatabase.kt expected \[摘要\], found \[摘要\]  
　678 ARCH009/ARCH010 critical contract file changed: apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageEntity.kt expected \[摘要\], found \[摘要\]  
　679 ARCH009/ARCH010 critical contract file changed: apps/android/src/compatibility/java/com/ai/assistance/operit/data/model/MessageVariantEntity.kt expected \[摘要\], found \[摘要\]  
　680 ARCH009/ARCH010 critical contract file changed: apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt expected \[摘要\], found \[摘要\]  
　681 ARCH009/ARCH010 critical contract file changed: K/data/backup/RoomDatabaseBackupManager.kt expected \[摘要\], found \[摘要\]  
　682 ARCH009/ARCH010 critical contract file changed: K/data/backup/RoomDatabaseRestoreManager.kt expected \[摘要\], found \[摘要\]  
　683 ARCH018 M-03 Application contains a non-package change: expected \[摘要\], found \[摘要\]  
　684 ARCH020 Kiyori root Composable changed outside the approved move: expected \[摘要\], found \[摘要\]  
　685 ARCH021 Shell state changed outside the approved policy split: expected \[摘要\], found \[摘要\]  
　686 ARCH022 Browser exit presentation consumer set differs: 对照集合见脚本该项  
　687 ARCH024 App Shell changed outside the approved package-only move: expected \[摘要\], found \[摘要\]  
　688 ARCH024 App Shell project imports differ: 对照集合见脚本该项  
　689 ARCH026 primary navigation project imports differ: 对照集合见脚本该项  
　690 ARCH027 Software Home project imports differ: 对照集合见脚本该项  
　691 ARCH027 Software Home symbol must have one owner: KIYORI\_HOME\_SEARCH\_FRAME\_GRADIENT\_COLORS found \[\]  
　692 ARCH027 Software Home symbol must have one owner: KIYORI\_HOME\_SELECTED\_LIGHT\_COLOR found \[\]  
　693 ARCH027 Software Home symbol must have one owner: KIYORI\_HOME\_SELECTED\_DARK\_COLOR found \[\]  
　694 ARCH027 Software Home symbol must have one owner: kiyoriWeatherIcon found \[\]  
　695 ARCH027 Software Home symbol must have one owner: kiyoriGradientSearchFrame found \[\]  
　696 ARCH027 Software Home test must import moved symbol exactly once: com.kiyori.app.shell.KIYORI\_HOME\_SEARCH\_FRAME\_GRADIENT\_COLORS  
　697 ARCH027 Software Home test must import moved symbol exactly once: com.kiyori.app.shell.KIYORI\_HOME\_SELECTED\_LIGHT\_COLOR  
　698 ARCH027 Software Home test must import moved symbol exactly once: com.kiyori.app.shell.KIYORI\_HOME\_SELECTED\_DARK\_COLOR  
　699 ARCH028 Browser Search source changed: expected \[摘要\], found \[摘要\]  
　700 ARCH028 Browser Search project imports differ: 对照集合见脚本该项  
　701 ARCH040 M-05A1 ColorScheme source changed: expected \[摘要\], found \[摘要\]  
　702 ARCH040 M-05A1 import consumers differ for KiyoriBrowserTheme: 对照集合见脚本该项  
　703 ARCH040 M-05A1 import consumers differ for KiyoriSettingsTheme: 对照集合见脚本该项  
　704 ARCH040 M-05A1 import consumers differ for LocalKiyoriSettingsColors: 对照集合见脚本该项  
　705 ARCH040 M-05A1 import consumers differ for resolveKiyoriColorScheme: 对照集合见脚本该项  
　706 ARCH041 M-05A2 consumer snapshot path missing: K/feature/settings/screens/GlobalDisplaySettingsScreen.kt  
　707 ARCH041 M-05A2 consumer imports differ: 对照集合见脚本该项  
　708 ARCH041 M-05A2 qualified reference differs for KiyoriSemanticColors: 对照集合见脚本该项  
　709 ARCH042 M-05A3 source changed: K/design/theme/KiyoriTypography.kt expected \[摘要\], found \[摘要\]  
　710 ARCH042 M-05A3 source changed: K/design/theme/LiquidGlass.kt expected \[摘要\], found \[摘要\]  
　711 ARCH042 M-05A3 source changed: apps/android/src/compatibility/java/com/ai/assistance/operit/ui/main/MainActivity.kt expected \[摘要\], found \[摘要\]  
　712 ARCH042 M-05A3 app theme host project imports differ: 对照集合见脚本该项  
　713 ARCH042 M-05A3 app theme host contract differs: preferencesManager.useSystemTheme.collectAsState\(initial = false\) expected 1, found 0  
　714 ARCH042 M-05A3 app theme host contract differs: preferencesManager.themeMode.collectAsState\( expected 1, found 0  
　715 ARCH042 M-05A3 app theme host contract differs: initial = UserPreferencesManager.THEME\_MODE\_LIGHT expected 1, found 0  
　716 ARCH042 M-05A3 app theme host contract differs: remember\(useCustomFont, fontType, systemFontName, customFontPath, fontScale\) expected 1, found 0  
　717 ARCH042 M-05A3 app theme host contract differs: if \(useSystemTheme\) expected 1, found 0  
　718 ARCH042 M-05A3 app theme host contract differs: themeMode == UserPreferencesManager.THEME\_MODE\_DARK expected 1, found 0  
　719 ARCH042 M-05A3 app theme host contract differs: resolveKiyoriColorScheme\(darkTheme\) expected 1, found 0  
　720 ARCH043 M-05B Kiyori logger consumers differ: 对照集合见脚本该项  
　721 ARCH043 M-05B Kiyori source still uses legacy logger: K/app/ai/shell/KiyoriRuntimePage.kt, apps/android/src/main/java/com/kiyori/data/repository/memory/MemoryGovernanceStore.kt, apps/a…  
　722 ARCH046 M-05E storage source changed: K/platform/storage/KiyoriPaths.kt expected \[摘要\], found \[摘要\]  
　723 ARCH046 M-05E storage source changed: K/platform/storage/KiyoriBackupPaths.kt expected \[摘要\], found \[摘要\]  
　724 ARCH046 M-05E direct Kiyori backup path consumers differ: 对照集合见脚本该项  
　725 ARCH050 Material theme must use its resolved colors, typography and shared shapes: K/design/theme/KiyoriBrowserTheme.kt  
　726 ARCH050 theme must render the supplied content: K/design/theme/KiyoriBrowserTheme.kt  
　727 ARCH050 browser must inherit typography and select colors from parent surface polarity  
　728 ARCH050 browser must select its neutral dark and light palettes

## 逐边索引 · 1

原号可回指 plan.md。表内 k. 展开为 com.kiyori.，o. 为 com.ai.assistance.operit.。源文件以小标题固定，行列取原物理行。新位置为符号时替换导入或对应表达式，保留 alias 与限定成员；“定向”指按 2.1 给该文件所在职责精确授权，禁止平移整目录。“装配”表示调用边移到指名文件，仅能传不可变值与回调。A5r 是受条件限制的设计，不进入 551。  
　  
　A1 逐行清单  
　  
　  
　\*\*K/feature/toolbox/weather/data/WeatherCachePolicy.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　358 · ARCH002 · 3 · k.feature.toolbox.weather.data.provider.MetNorwayProvider · 定向保留 · provider  
　359 · ARCH002 · 4 · k.feature.toolbox.weather.data.provider.OpenMeteoProvider · 定向保留 · provider  
　360 · ARCH002 · 5 · k.feature.toolbox.weather.data.provider.QWeatherProvider · 定向保留 · provider  
　361 · ARCH002 · 6 · k.feature.toolbox.weather.domain.CityWeatherSlotState · 定向保留 · domain  
　362 · ARCH002 · 7 · k.feature.toolbox.weather.domain.WEATHER\_AUTO\_LOCATION\_ID · 定向保留 · domain  
　363 · ARCH002 · 8 · k.feature.toolbox.weather.domain.WEATHER\_DISPLAY\_STALE\_AGE\_MILLIS · 定向保留 · domain  
　364 · ARCH002 · 9 · k.feature.toolbox.weather.domain.WEATHER\_FRESH\_CACHE\_MAX\_AGE\_MILLIS · 定向保留 · domain  
　365 · ARCH002 · 10 · k.feature.toolbox.weather.domain.WeatherBundle · 定向保留 · domain  
　366 · ARCH002 · 11 · k.feature.toolbox.weather.domain.WeatherFailureReason · 定向保留 · domain  
　367 · ARCH002 · 12 · k.feature.toolbox.weather.domain.WeatherHomeSummary · 定向保留 · domain  
　368 · ARCH002 · 13 · k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　369 · ARCH002 · 14 · k.feature.toolbox.weather.domain.WeatherSourceMode · 定向保留 · domain  
　370 · ARCH002 · 15 · k.feature.toolbox.weather.domain.WeatherWorkspaceState · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/data/WeatherCacheStore.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　371 · ARCH002 · 8 · k.feature.toolbox.weather.data.provider.doubleOrNull · 定向保留 · provider  
　372 · ARCH002 · 9 · k.feature.toolbox.weather.data.provider.intOrNull · 定向保留 · provider  
　373 · ARCH002 · 10 · k.feature.toolbox.weather.data.provider.stringOrNull · 定向保留 · provider  
　374 · ARCH002 · 11 · k.feature.toolbox.weather.domain.AirPollutant · 定向保留 · domain  
　375 · ARCH002 · 12 · k.feature.toolbox.weather.domain.AirQualityInfo · 定向保留 · domain  
　376 · ARCH002 · 13 · k.feature.toolbox.weather.domain.AlertSeverity · 定向保留 · domain  
　377 · ARCH002 · 14 · k.feature.toolbox.weather.domain.AstroInfo · 定向保留 · domain  
　378 · ARCH002 · 15 · k.feature.toolbox.weather.domain.CurrentWeather · 定向保留 · domain  
　379 · ARCH002 · 16 · k.feature.toolbox.weather.domain.DailyForecastItem · 定向保留 · domain  
　380 · ARCH002 · 17 · k.feature.toolbox.weather.domain.HourlyForecastItem · 定向保留 · domain  
　381 · ARCH002 · 18 · k.feature.toolbox.weather.domain.LifeIndex · 定向保留 · domain  
　382 · ARCH002 · 19 · k.feature.toolbox.weather.domain.MinutelyPoint · 定向保留 · domain  
　383 · ARCH002 · 20 · k.feature.toolbox.weather.domain.WeatherPrecipitation · 定向保留 · domain  
　384 · ARCH002 · 21 · k.feature.toolbox.weather.domain.WEATHER\_AUTO\_LOCATION\_ID · 定向保留 · domain  
　385 · ARCH002 · 22 · k.feature.toolbox.weather.domain.WEATHER\_BUNDLE\_SCHEMA\_VERSION · 定向保留 · domain  
　386 · ARCH002 · 23 · k.feature.toolbox.weather.domain.WeatherAlert · 定向保留 · domain  
　387 · ARCH002 · 24 · k.feature.toolbox.weather.domain.WeatherAttribution · 定向保留 · domain  
　388 · ARCH002 · 25 · k.feature.toolbox.weather.domain.WeatherBundle · 定向保留 · domain  
　389 · ARCH002 · 26 · k.feature.toolbox.weather.domain.WeatherCondition · 定向保留 · domain  
　390 · ARCH002 · 27 · k.feature.toolbox.weather.domain.WeatherHomeSummary · 定向保留 · domain  
　391 · ARCH002 · 28 · k.feature.toolbox.weather.domain.isValidWeatherTemperature · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/data/WeatherConfigStore.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　392 · ARCH002 · 9 · k.feature.toolbox.weather.data.provider.QWeatherHostPolicy · 定向保留 · provider  
　393 · ARCH002 · 10 · k.feature.toolbox.weather.data.provider.doubleOrNull · 定向保留 · provider  
　394 · ARCH002 · 11 · k.feature.toolbox.weather.data.provider.stringOrNull · 定向保留 · provider  
　395 · ARCH002 · 12 · k.feature.toolbox.weather.domain.PressureUnit · 定向保留 · domain  
　396 · ARCH002 · 13 · k.feature.toolbox.weather.domain.QWeatherCredentialStatus · 定向保留 · domain  
　397 · ARCH002 · 14 · k.feature.toolbox.weather.domain.TemperatureUnit · 定向保留 · domain  
　398 · ARCH002 · 15 · k.feature.toolbox.weather.domain.WEATHER\_AUTO\_LOCATION\_ID · 定向保留 · domain  
　399 · ARCH002 · 16 · k.feature.toolbox.weather.domain.WeatherConfig · 定向保留 · domain  
　400 · ARCH002 · 17 · k.feature.toolbox.weather.domain.WeatherCoordinates · 定向保留 · domain  
　401 · ARCH002 · 18 · k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　402 · ARCH002 · 19 · k.feature.toolbox.weather.domain.WeatherSourceMode · 定向保留 · domain  
　403 · ARCH002 · 20 · k.feature.toolbox.weather.domain.WindSpeedUnit · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/data/WeatherLocationResolver.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　404 · ARCH002 · 15 · k.feature.toolbox.weather.data.provider.QWeatherProvider · 定向保留 · provider  
　405 · ARCH002 · 16 · k.feature.toolbox.weather.data.provider.doubleOrNull · 定向保留 · provider  
　406 · ARCH002 · 17 · k.feature.toolbox.weather.data.provider.stringOrNull · 定向保留 · provider  
　407 · ARCH002 · 18 · k.feature.toolbox.weather.domain.WEATHER\_AUTO\_LOCATION\_ID · 定向保留 · domain  
　408 · ARCH002 · 19 · k.feature.toolbox.weather.domain.WEATHER\_LAST\_KNOWN\_LOCATION\_MAX\_AGE\_MILLIS · 定向保留 · domain  
　409 · ARCH002 · 20 · k.feature.toolbox.weather.domain.WEATHER\_STALE\_LOCATION\_MAX\_AGE\_MILLIS · 定向保留 · domain  
　410 · ARCH002 · 21 · k.feature.toolbox.weather.domain.WeatherCoordinates · 定向保留 · domain  
　411 · ARCH002 · 22 · k.feature.toolbox.weather.domain.WeatherFailureReason · 定向保留 · domain  
　412 · ARCH002 · 23 · k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　413 · ARCH002 · 24 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/data/WeatherRepository.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　414 · ARCH002 · 5 · k.feature.toolbox.weather.data.provider.MetNorwayProvider · 定向保留 · provider  
　415 · ARCH002 · 6 · k.feature.toolbox.weather.data.provider.OpenMeteoProvider · 定向保留 · provider  
　416 · ARCH002 · 7 · k.feature.toolbox.weather.data.provider.QWeatherProvider · 定向保留 · provider  
　417 · ARCH002 · 8 · k.feature.toolbox.weather.data.provider.WeatherProviderException · 定向保留 · provider  
　418 · ARCH002 · 9 · k.feature.toolbox.weather.domain.AirQualityInfo · 定向保留 · domain  
　419 · ARCH002 · 10 · k.feature.toolbox.weather.domain.CityWeatherSlotState · 定向保留 · domain  
　420 · ARCH002 · 11 · k.feature.toolbox.weather.domain.DailyForecastItem · 定向保留 · domain  
　421 · ARCH002 · 12 · k.feature.toolbox.weather.domain.HourlyForecastItem · 定向保留 · domain  
　422 · ARCH002 · 13 · k.feature.toolbox.weather.domain.LifeIndex · 定向保留 · domain  
　423 · ARCH002 · 14 · k.feature.toolbox.weather.domain.MinutelyPrecipitation · 定向保留 · domain  
　424 · ARCH002 · 15 · k.feature.toolbox.weather.domain.PressureUnit · 定向保留 · domain  
　425 · ARCH002 · 16 · k.feature.toolbox.weather.domain.QWeatherConnectivityResult · 定向保留 · domain  
　426 · ARCH002 · 17 · k.feature.toolbox.weather.domain.TemperatureUnit · 定向保留 · domain  
　427 · ARCH002 · 18 · k.feature.toolbox.weather.domain.WEATHER\_AUTO\_LOCATION\_ID · 定向保留 · domain  
　428 · ARCH002 · 19 · k.feature.toolbox.weather.domain.WeatherCityPolicy · 定向保留 · domain  
　429 · ARCH002 · 20 · k.feature.toolbox.weather.domain.WeatherAlert · 定向保留 · domain  
　430 · ARCH002 · 21 · k.feature.toolbox.weather.domain.WeatherBundle · 定向保留 · domain  
　431 · ARCH002 · 22 · k.feature.toolbox.weather.domain.WeatherConfig · 定向保留 · domain

## 逐边索引 · 2

432 · ARCH002 · 23 · k.feature.toolbox.weather.domain.WeatherCoordinates · 定向保留 · domain  
　433 · ARCH002 · 24 · k.feature.toolbox.weather.domain.WeatherDiagnostics · 定向保留 · domain  
　434 · ARCH002 · 25 · k.feature.toolbox.weather.domain.WeatherFailureReason · 定向保留 · domain  
　435 · ARCH002 · 26 · k.feature.toolbox.weather.domain.WeatherHomeSummary · 定向保留 · domain  
　436 · ARCH002 · 27 · k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　437 · ARCH002 · 28 · k.feature.toolbox.weather.domain.WeatherSourceMode · 定向保留 · domain  
　438 · ARCH002 · 29 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　439 · ARCH002 · 30 · k.feature.toolbox.weather.domain.WeatherWorkspaceState · 定向保留 · domain  
　440 · ARCH002 · 31 · k.feature.toolbox.weather.domain.WindSpeedUnit · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/data/provider/MetNorwayProvider.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　441 · ARCH002 · 5 · k.feature.toolbox.weather.data.WeatherHttpClient · 定向保留 · 传输叶  
　442 · ARCH002 · 6 · k.feature.toolbox.weather.domain.CurrentWeather · 定向保留 · domain  
　443 · ARCH002 · 7 · k.feature.toolbox.weather.domain.DailyForecastItem · 定向保留 · domain  
　444 · ARCH002 · 8 · k.feature.toolbox.weather.domain.HourlyForecastItem · 定向保留 · domain  
　445 · ARCH002 · 9 · k.feature.toolbox.weather.domain.WeatherAttribution · 定向保留 · domain  
　446 · ARCH002 · 10 · k.feature.toolbox.weather.domain.WeatherBundle · 定向保留 · domain  
　447 · ARCH002 · 11 · k.feature.toolbox.weather.domain.WeatherCondition · 定向保留 · domain  
　448 · ARCH002 · 12 · k.feature.toolbox.weather.domain.WeatherFailureReason · 定向保留 · domain  
　449 · ARCH002 · 13 · k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　450 · ARCH002 · 14 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　451 · ARCH002 · 15 · k.feature.toolbox.weather.domain.isValidWeatherTemperature · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/data/provider/OpenMeteoProvider.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　452 · ARCH002 · 6 · k.feature.toolbox.weather.data.WeatherHttpClient · 定向保留 · 传输叶  
　453 · ARCH002 · 7 · k.feature.toolbox.weather.data.weatherResult · 定向保留 · 传输叶  
　454 · ARCH002 · 8 · k.feature.toolbox.weather.domain.AirPollutant · 定向保留 · domain  
　455 · ARCH002 · 9 · k.feature.toolbox.weather.domain.AirQualityInfo · 定向保留 · domain  
　456 · ARCH002 · 10 · k.feature.toolbox.weather.domain.AstroInfo · 定向保留 · domain  
　457 · ARCH002 · 11 · k.feature.toolbox.weather.domain.CurrentWeather · 定向保留 · domain  
　458 · ARCH002 · 12 · k.feature.toolbox.weather.domain.DailyForecastItem · 定向保留 · domain  
　459 · ARCH002 · 13 · k.feature.toolbox.weather.domain.HourlyForecastItem · 定向保留 · domain  
　460 · ARCH002 · 14 · k.feature.toolbox.weather.domain.WeatherAttribution · 定向保留 · domain  
　461 · ARCH002 · 15 · k.feature.toolbox.weather.domain.WeatherBundle · 定向保留 · domain  
　462 · ARCH002 · 16 · k.feature.toolbox.weather.domain.WeatherCondition · 定向保留 · domain  
　463 · ARCH002 · 17 · k.feature.toolbox.weather.domain.WeatherCoordinates · 定向保留 · domain  
　464 · ARCH002 · 18 · k.feature.toolbox.weather.domain.WeatherFailureReason · 定向保留 · domain  
　465 · ARCH002 · 19 · k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　466 · ARCH002 · 20 · k.feature.toolbox.weather.domain.WeatherTimeline · 定向保留 · domain  
　467 · ARCH002 · 21 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　468 · ARCH002 · 22 · k.feature.toolbox.weather.domain.isValidWeatherTemperature · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/data/provider/QWeatherProvider.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　469 · ARCH002 · 6 · k.feature.toolbox.weather.data.WeatherHttpClient · 定向保留 · 传输叶  
　470 · ARCH002 · 7 · k.feature.toolbox.weather.data.weatherResult · 定向保留 · 传输叶  
　471 · ARCH002 · 9 · k.feature.toolbox.weather.domain.AirPollutant · 定向保留 · domain  
　472 · ARCH002 · 10 · k.feature.toolbox.weather.domain.AirQualityInfo · 定向保留 · domain  
　473 · ARCH002 · 11 · k.feature.toolbox.weather.domain.AlertSeverity · 定向保留 · domain  
　474 · ARCH002 · 12 · k.feature.toolbox.weather.domain.AstroInfo · 定向保留 · domain  
　475 · ARCH002 · 13 · k.feature.toolbox.weather.domain.CurrentWeather · 定向保留 · domain  
　476 · ARCH002 · 14 · k.feature.toolbox.weather.domain.DailyForecastItem · 定向保留 · domain  
　477 · ARCH002 · 15 · k.feature.toolbox.weather.domain.HourlyForecastItem · 定向保留 · domain  
　478 · ARCH002 · 16 · k.feature.toolbox.weather.domain.LifeIndex · 定向保留 · domain  
　479 · ARCH002 · 17 · k.feature.toolbox.weather.domain.MinutelyPoint · 定向保留 · domain  
　480 · ARCH002 · 18 · k.feature.toolbox.weather.domain.MinutelyPrecipitation · 定向保留 · domain  
　481 · ARCH002 · 19 · k.feature.toolbox.weather.domain.WeatherPrecipitation · 定向保留 · domain  
　482 · ARCH002 · 20 · k.feature.toolbox.weather.domain.QWeatherConnectivityResult · 定向保留 · domain  
　483 · ARCH002 · 21 · k.feature.toolbox.weather.domain.WeatherAlert · 定向保留 · domain  
　484 · ARCH002 · 22 · k.feature.toolbox.weather.domain.WeatherAttribution · 定向保留 · domain  
　485 · ARCH002 · 23 · k.feature.toolbox.weather.domain.WeatherBundle · 定向保留 · domain  
　486 · ARCH002 · 24 · k.feature.toolbox.weather.domain.WeatherCondition · 定向保留 · domain  
　487 · ARCH002 · 25 · k.feature.toolbox.weather.domain.WeatherCoordinates · 定向保留 · domain  
　488 · ARCH002 · 26 · k.feature.toolbox.weather.domain.WeatherFailureReason · 定向保留 · domain  
　489 · ARCH002 · 27 · k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　490 · ARCH002 · 28 · k.feature.toolbox.weather.domain.WeatherTimeline · 定向保留 · domain  
　491 · ARCH002 · 29 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　492 · ARCH002 · 30 · k.feature.toolbox.weather.domain.isValidWeatherTemperature · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/data/provider/WeatherProvider.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　493 · ARCH002 · 3 · k.feature.toolbox.weather.domain.WeatherBundle · 定向保留 · domain  
　494 · ARCH002 · 4 · k.feature.toolbox.weather.domain.WeatherFailureReason · 定向保留 · domain  
　495 · ARCH002 · 5 · k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/ui/WeatherAppScreen.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　496 · ARCH002 · 88 · k.feature.toolbox.weather.data.WeatherLocationResolver · k.feature.toolbox.weather.domain.WeatherWorkspacePort  
　497 · ARCH002 · 89 · k.feature.toolbox.weather.data.WeatherRepository · k.feature.toolbox.weather.domain.WeatherWorkspacePort \+ k.integration.ai.weather.weatherWorkspace  
　498 · ARCH002 · 90 · k.feature.toolbox.weather.domain.CityWeatherSlotState · 定向保留 · domain  
　499 · ARCH002 · 91 · k.feature.toolbox.weather.domain.WEATHER\_AUTO\_LOCATION\_ID · 定向保留 · domain  
　500 · ARCH002 · 92 · k.feature.toolbox.weather.domain.WeatherBundle · 定向保留 · domain  
　501 · ARCH002 · 93 · k.feature.toolbox.weather.domain.WeatherCondition · 定向保留 · domain  
　502 · ARCH002 · 94 · k.feature.toolbox.weather.domain.WeatherFailureReason · 定向保留 · domain  
　503 · ARCH002 · 95 · k.feature.toolbox.weather.domain.WeatherSourceMode · 定向保留 · domain  
　504 · ARCH002 · 96 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　505 · ARCH002 · 97 · k.feature.toolbox.weather.domain.WeatherWorkspaceState · 定向保留 · domain  
　506 · ARCH002 · 436 · FQN k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　507 · ARCH002 · 592 · FQN k.feature.toolbox.weather.domain.TemperatureUnit · 定向保留 · domain  
　508 · ARCH002 · 762 · FQN k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain

## 逐边索引 · 3

\*\*K/feature/toolbox/weather/ui/WeatherCharts.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　509 · ARCH002 · 52 · k.feature.toolbox.weather.domain.HourlyForecastItem · 定向保留 · domain  
　510 · ARCH002 · 53 · k.feature.toolbox.weather.domain.MinutelyPrecipitation · 定向保留 · domain  
　511 · ARCH002 · 54 · k.feature.toolbox.weather.domain.TemperatureUnit · 定向保留 · domain  
　512 · ARCH002 · 55 · k.feature.toolbox.weather.domain.WeatherPrecipitation · 定向保留 · domain  
　513 · ARCH002 · 56 · k.feature.toolbox.weather.domain.WeatherTimeline · 定向保留 · domain  
　514 · ARCH002 · 57 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　515 · ARCH002 · 58 · k.feature.toolbox.weather.domain.WindSpeedUnit · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/ui/WeatherCityManageScreen.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　516 · ARCH002 · 67 · k.feature.toolbox.weather.data.WeatherLocationResolver · k.feature.toolbox.weather.domain.WeatherWorkspacePort  
　517 · ARCH002 · 68 · k.feature.toolbox.weather.data.WeatherRepository · k.feature.toolbox.weather.domain.WeatherWorkspacePort  
　518 · ARCH002 · 69 · k.feature.toolbox.weather.domain.CityWeatherSlotState · 定向保留 · domain  
　519 · ARCH002 · 70 · k.feature.toolbox.weather.domain.TemperatureUnit · 定向保留 · domain  
　520 · ARCH002 · 71 · k.feature.toolbox.weather.domain.WEATHER\_AUTO\_LOCATION\_ID · 定向保留 · domain  
　521 · ARCH002 · 72 · k.feature.toolbox.weather.domain.WeatherLocation · 定向保留 · domain  
　522 · ARCH002 · 73 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　523 · ARCH002 · 74 · k.feature.toolbox.weather.domain.WeatherWorkspaceState · 定向保留 · domain  
　524 · ARCH002 · 77 · k.feature.toolbox.weather.domain.WeatherCityPolicy · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/ui/WeatherConditionArt.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　525 · ARCH002 · 24 · k.feature.toolbox.weather.domain.WeatherCondition · 定向保留 · domain  
　526 · ARCH002 · 25 · k.feature.toolbox.weather.domain.WeatherVisualCategory · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/ui/WeatherDetailCards.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　527 · ARCH002 · 60 · k.feature.toolbox.weather.domain.AirQualityInfo · 定向保留 · domain  
　528 · ARCH002 · 61 · k.feature.toolbox.weather.domain.DailyForecastItem · 定向保留 · domain  
　529 · ARCH002 · 62 · k.feature.toolbox.weather.domain.LifeIndex · 定向保留 · domain  
　530 · ARCH002 · 63 · k.feature.toolbox.weather.domain.PressureUnit · 定向保留 · domain  
　531 · ARCH002 · 64 · k.feature.toolbox.weather.domain.TemperatureUnit · 定向保留 · domain  
　532 · ARCH002 · 65 · k.feature.toolbox.weather.domain.WeatherAlert · 定向保留 · domain  
　533 · ARCH002 · 66 · k.feature.toolbox.weather.domain.WeatherBundle · 定向保留 · domain  
　534 · ARCH002 · 67 · k.feature.toolbox.weather.domain.WeatherTimeline · 定向保留 · domain  
　535 · ARCH002 · 68 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　536 · ARCH002 · 69 · k.feature.toolbox.weather.domain.WindSpeedUnit · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/ui/WeatherSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　537 · ARCH002 · 64 · k.feature.toolbox.weather.data.WeatherRepository · k.feature.toolbox.weather.domain.WeatherWorkspacePort  
　538 · ARCH002 · 65 · k.feature.toolbox.weather.data.provider.QWeatherHostPolicy · k.feature.toolbox.weather.domain.WeatherWorkspacePort  
　539 · ARCH002 · 66 · k.feature.toolbox.weather.domain.PressureUnit · 定向保留 · domain  
　540 · ARCH002 · 67 · k.feature.toolbox.weather.domain.QWeatherConnectivityResult · 定向保留 · domain  
　541 · ARCH002 · 68 · k.feature.toolbox.weather.domain.TemperatureUnit · 定向保留 · domain  
　542 · ARCH002 · 69 · k.feature.toolbox.weather.domain.WeatherSourceMode · 定向保留 · domain  
　543 · ARCH002 · 70 · k.feature.toolbox.weather.domain.WeatherUnits · 定向保留 · domain  
　544 · ARCH002 · 71 · k.feature.toolbox.weather.domain.WeatherWorkspaceState · 定向保留 · domain  
　545 · ARCH002 · 72 · k.feature.toolbox.weather.domain.WindSpeedUnit · 定向保留 · domain  
　  
　\*\*K/feature/toolbox/weather/ui/WeatherTheme.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　546 · ARCH002 · 5 · k.feature.toolbox.weather.domain.AlertSeverity · 定向保留 · domain  
　547 · ARCH002 · 6 · k.feature.toolbox.weather.domain.WeatherCondition · 定向保留 · domain  
　548 · ARCH002 · 7 · k.feature.toolbox.weather.domain.WeatherVisualCategory · 定向保留 · domain  
　  
　\*\*K/runtime/tools/builtin/standard/StandardWeatherTools.kt\*\* · operit-core--com-kiyori-runtime-tools  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　592 · ARCH002 · 7 · k.feature.toolbox.weather.data.WeatherHttpClient · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　593 · ARCH002 · 8 · k.feature.toolbox.weather.data.WeatherRepository · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　594 · ARCH002 · 9 · k.feature.toolbox.weather.data.provider.WeatherProviderException · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　595 · ARCH002 · 10 · k.feature.toolbox.weather.domain.AirQualityInfo · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　596 · ARCH002 · 11 · k.feature.toolbox.weather.domain.CurrentWeather · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　597 · ARCH002 · 12 · k.feature.toolbox.weather.domain.DailyForecastItem · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　598 · ARCH002 · 13 · k.feature.toolbox.weather.domain.HourlyForecastItem · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　599 · ARCH002 · 14 · k.feature.toolbox.weather.domain.LifeIndex · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　600 · ARCH002 · 15 · k.feature.toolbox.weather.domain.MinutelyPrecipitation · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　601 · ARCH002 · 16 · k.feature.toolbox.weather.domain.WeatherAlert · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　602 · ARCH002 · 17 · k.feature.toolbox.weather.domain.WeatherBundle · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　603 · ARCH002 · 18 · k.feature.toolbox.weather.domain.WeatherCityPolicy · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　604 · ARCH002 · 19 · k.feature.toolbox.weather.domain.WeatherLocation · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　605 · ARCH002 · 20 · k.feature.toolbox.weather.domain.WeatherUnits · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　606 · ARCH002 · 401 · FQN k.feature.toolbox.weather.domain.WeatherSourceMode.FREE\_ONLY · 转入 k.integration.ai.weather.RepositoryWeatherTool  
　  
　A2 逐行清单  
　  
　  
　\*\*K/app/ai/shell/AgentSettingsPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　032 · ARCH002 · 57 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　  
　\*\*K/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　054 · ARCH002 · 82 · k.feature.settings.components.AssistantHeading · k.ui.components.settings.workspace.AssistantHeading  
　055 · ARCH002 · 83 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　056 · ARCH002 · 84 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/app/ai/shell/KiyoriToolboxSettingsPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　064 · ARCH002 · 70 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/assistant/components/AvatarConfigSection.kt\*\* · operit-ui--com-kiyori-feature-assistant  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号

## 逐边索引 · 4

090 · ARCH002 · 52 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　  
　\*\*K/feature/settings/screens/AgentGeneralSettingsScreens.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　204 · ARCH002 · 48 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　  
　\*\*K/feature/settings/screens/AgentPersonalizationScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　210 · ARCH002 · 58 · k.feature.settings.components.KiyoriSettingsChoiceChipsRow · k.ui.components.settings.workspace.KiyoriSettingsChoiceChipsRow  
　  
　\*\*K/feature/settings/screens/ArtifactStorageSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　211 · ARCH002 · 40 · k.feature.settings.components.AssistantHeading · k.ui.components.settings.workspace.AssistantHeading  
　212 · ARCH002 · 41 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　213 · ARCH002 · 42 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　214 · ARCH002 · 43 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/settings/screens/ChatAppearanceSettingsScreens.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　217 · ARCH002 · 46 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　218 · ARCH002 · 47 · k.feature.settings.components.KiyoriSettingsChoiceChipsRow · k.ui.components.settings.workspace.KiyoriSettingsChoiceChipsRow  
　  
　\*\*K/feature/settings/screens/ChatHistorySettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　227 · ARCH002 · 69 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　228 · ARCH002 · 70 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　229 · ARCH002 · 71 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　  
　\*\*K/feature/settings/screens/ContextSummarySettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　230 · ARCH002 · 85 · k.feature.settings.components.AssistantScopeBanner · k.ui.components.settings.workspace.AssistantScopeBanner  
　231 · ARCH002 · 86 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　  
　\*\*K/feature/settings/screens/CustomEmojiManagementScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　232 · ARCH002 · 49 · k.feature.settings.components.AssistantHeading · k.ui.components.settings.workspace.AssistantHeading  
　233 · ARCH002 · 50 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　234 · ARCH002 · 51 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　235 · ARCH002 · 52 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/settings/screens/EnvironmentVariablesScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　241 · ARCH002 · 64 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　258 · ARCH002 · 86 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　  
　\*\*K/feature/settings/screens/ExternalHttpChatSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　259 · ARCH002 · 91 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　260 · ARCH002 · 92 · k.feature.settings.components.AssistantScopeBanner · k.ui.components.settings.workspace.AssistantScopeBanner  
　261 · ARCH002 · 93 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　  
　\*\*K/feature/settings/screens/FunctionalConfigScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　262 · ARCH002 · 48 · k.feature.settings.components.AssistantHeading · k.ui.components.settings.workspace.AssistantHeading  
　263 · ARCH002 · 49 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　264 · ARCH002 · 50 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　265 · ARCH002 · 51 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　  
　\*\*K/feature/settings/screens/LanguageSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　266 · ARCH002 · 49 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　267 · ARCH002 · 50 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/settings/screens/LayoutAdjustmentSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　268 · ARCH002 · 38 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　269 · ARCH002 · 39 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　270 · ARCH002 · 40 · k.feature.settings.components.KiyoriSettingsChoiceChipsRow · k.ui.components.settings.workspace.KiyoriSettingsChoiceChipsRow  
　  
　\*\*K/feature/settings/screens/MemorySettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　278 · ARCH002 · 73 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　279 · ARCH002 · 74 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　280 · ARCH002 · 75 · k.feature.settings.components.KiyoriSettingsChoiceChipsRow · k.ui.components.settings.workspace.KiyoriSettingsChoiceChipsRow  
　  
　\*\*K/feature/settings/screens/MnnModelDownloadScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　281 · ARCH002 · 33 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　282 · ARCH002 · 34 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　283 · ARCH002 · 35 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　284 · ARCH002 · 36 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/settings/screens/ModelConfigScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　285 · ARCH002 · 55 · k.feature.settings.components.AssistantHeading · k.ui.components.settings.workspace.AssistantHeading  
　286 · ARCH002 · 56 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　287 · ARCH002 · 57 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　288 · ARCH002 · 58 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections

## 逐边索引 · 5

289 · ARCH002 · 59 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/settings/screens/ModelPromptsSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　290 · ARCH002 · 82 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　291 · ARCH002 · 83 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　292 · ARCH002 · 84 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　  
　\*\*K/feature/settings/screens/PersonaCardGenerationScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　293 · ARCH002 · 48 · k.feature.settings.components.AssistantHeading · k.ui.components.settings.workspace.AssistantHeading  
　294 · ARCH002 · 49 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　  
　\*\*K/feature/settings/screens/ScreenControlSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　301 · ARCH002 · 74 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　302 · ARCH002 · 75 · k.feature.settings.components.KiyoriSettingsChoiceChipsRow · k.ui.components.settings.workspace.KiyoriSettingsChoiceChipsRow  
　  
　\*\*K/feature/settings/screens/SpeechToTextSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　303 · ARCH002 · 60 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　  
　\*\*K/feature/settings/screens/TagMarketScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　305 · ARCH002 · 34 · k.feature.settings.components.AssistantHeading · k.ui.components.settings.workspace.AssistantHeading  
　306 · ARCH002 · 35 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　307 · ARCH002 · 36 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　308 · ARCH002 · 37 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　  
　\*\*K/feature/settings/screens/TokenUsageStatisticsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　309 · ARCH002 · 48 · k.feature.settings.components.AssistantHeading · k.ui.components.settings.workspace.AssistantHeading  
　310 · ARCH002 · 49 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　311 · ARCH002 · 50 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　312 · ARCH002 · 51 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　  
　\*\*K/feature/settings/screens/ToolPermissionSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　315 · ARCH002 · 59 · k.feature.settings.components.AssistantHeading · k.ui.components.settings.workspace.AssistantHeading  
　316 · ARCH002 · 60 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　317 · ARCH002 · 61 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　318 · ARCH002 · 62 · k.feature.settings.components.AssistantSearch · k.ui.components.settings.workspace.AssistantSearch  
　319 · ARCH002 · 63 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　320 · ARCH002 · 64 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　321 · ARCH002 · 65 · k.feature.settings.components.KiyoriSettingsChoiceChipsRow · k.ui.components.settings.workspace.KiyoriSettingsChoiceChipsRow  
　  
　\*\*K/feature/settings/screens/TtsEditorPanels.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　322 · ARCH002 · 28 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　  
　\*\*K/feature/settings/screens/TtsSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　323 · ARCH002 · 36 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　324 · ARCH002 · 37 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　325 · ARCH002 · 38 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/settings/screens/UserPreferencesSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　326 · ARCH002 · 74 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　327 · ARCH002 · 75 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/settings/screens/WaifuModeSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　328 · ARCH002 · 54 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　329 · ARCH002 · 55 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　  
　\*\*K/feature/settings/screens/backup/BackupSettingsTabs.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　330 · ARCH002 · 62 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　331 · ARCH002 · 63 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　332 · ARCH002 · 64 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/settings/screens/theme/ThemeSchemesTab.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　333 · ARCH002 · 73 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　334 · ARCH002 · 74 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　335 · ARCH002 · 75 · k.feature.settings.components.KiyoriSettingsSectionCard · k.ui.components.settings.workspace.KiyoriSettingsSectionCard  
　336 · ARCH002 · 76 · k.feature.settings.components.KiyoriSettingsSectionDivider · k.ui.components.settings.workspace.KiyoriSettingsSectionDivider  
　  
　\*\*K/feature/settings/sections/AdvancedSettingsSection.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　338 · ARCH002 · 49 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　339 · ARCH002 · 50 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/settings/sections/ModelParametersSection.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　340 · ARCH002 · 43 · k.feature.settings.components.AssistantSections · k.ui.components.settings.workspace.AssistantSections  
　  
　\*\*K/feature/toolbox/ToolboxGroupManager.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号

## 逐边索引 · 6

341 · ARCH002 · 38 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/feature/toolbox/ToolboxLibrary.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　342 · ARCH002 · 34 · k.feature.settings.components.AssistantNoMatches · k.ui.components.settings.workspace.AssistantNoMatches  
　343 · ARCH002 · 35 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　\*\*K/ui/speech/SpeechProfileControls.kt\*\* · operit-ui--com-kiyori-ui  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　617 · ARCH002 · 22 · k.feature.settings.components.AssistantInlineBanner · k.ui.components.settings.workspace.AssistantInlineBanner  
　618 · ARCH002 · 23 · k.feature.settings.components.AssistantStatusPill · k.ui.components.settings.workspace.AssistantStatusPill  
　  
　A3 逐行清单  
　  
　  
　\*\*K/app/ai/shell/CodexAccountsPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　043 · ARCH002 · 65 · k.feature.chat.components.ChatStatisticsFormatter · k.ui.chat.QuotaLabels  
　  
　\*\*K/feature/chat/components/ChatArea.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　092 · ARCH002 · 573 · FQN k.feature.chat.components.visual.VisualAnswerSessions · 定向保留 · 聊天呈现叶  
　093 · ARCH002 · 780 · FQN k.feature.chat.components.visual.LocalVisualSessions · 定向保留 · 聊天呈现叶  
　094 · ARCH002 · 781 · FQN k.feature.chat.components.visual.LocalVisualInteractionStart · 定向保留 · 聊天呈现叶  
　095 · ARCH002 · 1263 · FQN k.feature.chat.components.visual.LocalMessageOccurrence · 定向保留 · 聊天呈现叶  
　  
　\*\*K/feature/chat/components/part/CustomXmlRenderer.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　100 · ARCH002 · 42 · k.feature.chat.components.visual.VisualSandboxWebViewCard · 定向保留 · 聊天呈现叶  
　  
　\*\*K/feature/chat/components/part/ThinkToolsXmlNodeGrouper.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　101 · ARCH002 · 25 · k.feature.chat.components.visual.LocalMessageOccurrence · 定向保留 · 聊天呈现叶  
　  
　\*\*K/feature/chat/components/style/bubble/BubbleAiMessageComposable.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　102 · ARCH002 · 60 · k.feature.chat.components.LocalChatMessageDisplayConfig · 定向保留 · 聊天呈现叶  
　103 · ARCH002 · 61 · k.feature.chat.components.rememberChatMessageDisplayConfig · 定向保留 · 聊天呈现叶  
　104 · ARCH002 · 62 · k.feature.chat.components.visual.LocalCodeBlockVisualRenderer · k.ui.common.markdown.LocalCodeBlockVisualRenderer  
　105 · ARCH002 · 63 · k.feature.chat.components.visual.rememberAiChatVisualBlockRenderer · 定向保留 · 聊天呈现叶  
　106 · ARCH002 · 66 · k.feature.chat.components.part.rememberChatTraceGrouper · 定向保留 · 聊天呈现叶  
　107 · ARCH002 · 196 · FQN k.feature.chat.components.openChatLinkSafely · 定向保留 · 聊天呈现叶  
　  
　\*\*K/feature/chat/components/style/cursor/AiMessageComposable.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　108 · ARCH002 · 38 · k.feature.chat.components.LocalChatMessageDisplayConfig · 定向保留 · 聊天呈现叶  
　109 · ARCH002 · 39 · k.feature.chat.components.rememberChatMessageDisplayConfig · 定向保留 · 聊天呈现叶  
　110 · ARCH002 · 40 · k.feature.chat.components.visual.LocalCodeBlockVisualRenderer · k.ui.common.markdown.LocalCodeBlockVisualRenderer  
　111 · ARCH002 · 41 · k.feature.chat.components.visual.rememberAiChatVisualBlockRenderer · 定向保留 · 聊天呈现叶  
　112 · ARCH002 · 43 · k.feature.chat.components.part.rememberChatTraceGrouper · 定向保留 · 聊天呈现叶  
　113 · ARCH002 · 124 · FQN k.feature.chat.components.openChatLinkSafely · 定向保留 · 聊天呈现叶  
　  
　\*\*K/feature/chat/components/style/input/agent/AgentChatInputSection.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　114 · ARCH002 · 162 · k.feature.chat.components.style.input.common.KiyoriComposerActionButton · 定向保留 · 聊天呈现叶  
　115 · ARCH002 · 163 · k.feature.chat.components.style.input.common.KiyoriComposerAttachmentStrip · 定向保留 · 聊天呈现叶  
　116 · ARCH002 · 164 · k.feature.chat.components.style.input.common.KiyoriComposerMetrics · 定向保留 · 聊天呈现叶  
　117 · ARCH002 · 165 · k.feature.chat.components.style.input.common.KiyoriComposerPrimaryMode · 定向保留 · 聊天呈现叶  
　118 · ARCH002 · 166 · k.feature.chat.components.style.input.common.KiyoriComposerPrimarySendButton · 定向保留 · 聊天呈现叶  
　119 · ARCH002 · 167 · k.feature.chat.components.style.input.common.KiyoriComposerReplyBanner · 定向保留 · 聊天呈现叶  
　120 · ARCH002 · 168 · k.feature.chat.components.style.input.common.KiyoriComposerSendOptionsMenu · 定向保留 · 聊天呈现叶  
　121 · ARCH002 · 169 · k.feature.chat.components.style.input.common.KiyoriComposerStatusBanner · 定向保留 · 聊天呈现叶  
　122 · ARCH002 · 170 · k.feature.chat.components.style.input.common.KiyoriComposerStopButton · 定向保留 · 聊天呈现叶  
　123 · ARCH002 · 171 · k.feature.chat.components.style.input.common.KiyoriComposerSurface · 定向保留 · 聊天呈现叶  
　124 · ARCH002 · 172 · k.feature.chat.components.style.input.common.KiyoriComposerTextFieldZone · 定向保留 · 聊天呈现叶  
　125 · ARCH002 · 176 · k.feature.chat.components.style.input.common.dispatchComposerInTurnFollowUp · 定向保留 · 编排  
　126 · ARCH002 · 179 · k.feature.chat.components.style.input.common.resolveKiyoriComposerMaxLines · 定向保留 · 聊天呈现叶  
　127 · ARCH002 · 180 · k.feature.chat.components.style.input.common.resolveKiyoriComposerPrimaryMode · 定向保留 · 聊天呈现叶  
　128 · ARCH002 · 182 · k.feature.chat.components.style.input.common.shouldShowKiyoriComposerFullscreenButton · 定向保留 · 聊天呈现叶  
　129 · ARCH002 · 688 · FQN k.feature.chat.components.resolveChatInputProgressPresentation · 定向保留 · 聊天呈现叶  
　130 · ARCH002 · 695 · FQN k.feature.chat.components.ChatInputProgressPresentation · 定向保留 · 聊天呈现叶  
　  
　\*\*K/feature/chat/components/style/input/classic/ClassicChatInputSection.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　131 · ARCH002 · 51 · k.feature.chat.components.ChatInputProgressPresentation · 定向保留 · 聊天呈现叶  
　132 · ARCH002 · 53 · k.feature.chat.components.resolveChatInputProgressPresentation · 定向保留 · 聊天呈现叶  
　133 · ARCH002 · 54 · k.feature.chat.components.style.input.common.KiyoriComposerActionButton · 定向保留 · 聊天呈现叶  
　134 · ARCH002 · 55 · k.feature.chat.components.style.input.common.KiyoriComposerAttachmentStrip · 定向保留 · 聊天呈现叶  
　135 · ARCH002 · 56 · k.feature.chat.components.style.input.common.KiyoriComposerMetrics · 定向保留 · 聊天呈现叶  
　136 · ARCH002 · 57 · k.feature.chat.components.style.input.common.KiyoriComposerPrimaryMode · 定向保留 · 聊天呈现叶  
　137 · ARCH002 · 58 · k.feature.chat.components.style.input.common.KiyoriComposerPrimarySendButton · 定向保留 · 聊天呈现叶  
　138 · ARCH002 · 59 · k.feature.chat.components.style.input.common.KiyoriComposerReplyBanner · 定向保留 · 聊天呈现叶  
　139 · ARCH002 · 60 · k.feature.chat.components.style.input.common.KiyoriComposerSendOptionsMenu · 定向保留 · 聊天呈现叶  
　140 · ARCH002 · 61 · k.feature.chat.components.style.input.common.KiyoriComposerStatusBanner · 定向保留 · 聊天呈现叶  
　141 · ARCH002 · 62 · k.feature.chat.components.style.input.common.KiyoriComposerStopButton · 定向保留 · 聊天呈现叶  
　142 · ARCH002 · 63 · k.feature.chat.components.style.input.common.KiyoriComposerSurface · 定向保留 · 聊天呈现叶  
　143 · ARCH002 · 64 · k.feature.chat.components.style.input.common.KiyoriComposerTextFieldZone · 定向保留 · 聊天呈现叶  
　144 · ARCH002 · 67 · k.feature.chat.components.style.input.common.dispatchComposerInTurnFollowUp · 定向保留 · 编排  
　145 · ARCH002 · 70 · k.feature.chat.components.style.input.common.resolveKiyoriComposerMaxLines · 定向保留 · 聊天呈现叶  
　146 · ARCH002 · 71 · k.feature.chat.components.style.input.common.resolveKiyoriComposerPrimaryMode · 定向保留 · 聊天呈现叶  
　147 · ARCH002 · 72 · k.feature.chat.components.style.input.common.shouldShowKiyoriComposerFullscreenButton · 定向保留 · 聊天呈现叶

## 逐边索引 · 7

\*\*K/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　149 · ARCH002 · 110 · k.feature.chat.components.AttachmentChip · 定向保留 · 聊天呈现叶  
　150 · ARCH002 · 111 · k.feature.chat.components.SimpleLinearProgressIndicator · 定向保留 · 聊天呈现叶  
　151 · ARCH002 · 112 · k.feature.chat.components.cleanMessageContentForReplyPreview · 定向保留 · 聊天呈现叶  
　  
　\*\*K/feature/chat/screens/AIChatScreen.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　153 · ARCH002 · 205 · FQN k.feature.chat.components.part.rememberChatTraceDrawerHostState · 定向保留 · 聊天呈现叶  
　154 · ARCH002 · 209 · FQN k.feature.chat.components.part.ChatTraceDrawerHostProvider · 定向保留 · 聊天呈现叶  
　155 · ARCH002 · 255 · FQN k.feature.chat.components.part.LocalChatTraceDrawerHost.current · 定向保留 · 聊天呈现叶  
　156 · ARCH002 · 2248 · FQN k.feature.chat.components.style.input.common.PendingQueueItemStatus · 定向保留 · 纯合同  
　157 · ARCH002 · 2249 · FQN k.feature.chat.components.style.input.common.PendingQueueItemStatus.QUEUED · 定向保留 · 纯合同  
　158 · ARCH002 · 2272 · FQN k.feature.chat.components.style.input.common.PendingQueueItemStatus.UNCONFIRMED · 定向保留 · 纯合同  
　159 · ARCH002 · 2300 · FQN k.feature.chat.components.style.input.common.PendingQueueItemStatus.REJECTED · 定向保留 · 纯合同  
　160 · ARCH002 · 2358 · FQN k.feature.chat.components.style.input.common.PendingQueueItemStatus.REJECTED · 定向保留 · 纯合同  
　161 · ARCH002 · 2396 · FQN k.feature.chat.components.style.input.common.PendingQueueItemStatus.REJECTED · 定向保留 · 纯合同  
　162 · ARCH002 · 2404 · FQN k.feature.chat.components.style.input.common.PendingQueueItemStatus.REJECTED · 定向保留 · 纯合同  
　163 · ARCH002 · 3030 · FQN k.feature.chat.components.style.input.common.EngineSlashCommands · 定向保留 · 纯合同  
　164 · ARCH002 · 3040 · FQN k.feature.chat.components.style.input.common.EngineSlashActionKind.OPEN\_MODEL\_PANEL · 定向保留 · 纯合同  
　165 · ARCH002 · 3043 · FQN k.feature.chat.components.style.input.common.EngineSlashActionKind.OPEN\_PERMISSION\_DRAWER · 定向保留 · 纯合同  
　166 · ARCH002 · 3046 · FQN k.feature.chat.components.style.input.common.EngineSlashActionKind.OPEN\_CONTEXT\_STATS · 定向保留 · 纯合同  
　167 · ARCH002 · 3049 · FQN k.feature.chat.components.style.input.common.EngineSlashActionKind.COMPACT\_THREAD · 定向保留 · 纯合同  
　  
　\*\*K/feature/chat/viewmodel/ChatViewModel.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　172 · ARCH002 · 2003 · FQN k.feature.chat.components.style.input.common.PendingQueueItemStatus · 定向保留 · 纯合同  
　173 · ARCH002 · 2004 · FQN k.feature.chat.components.style.input.common.PendingQueueItemStatus.QUEUED · 定向保留 · 纯合同  
　  
　\*\*K/feature/chat/viewmodel/PendingMessageQueueStore.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　174 · ARCH002 · 5 · k.feature.chat.components.style.input.common.PendingQueueItemStatus · 定向保留 · 纯合同  
　  
　\*\*K/feature/chat/webview/WorkspaceFileSelector.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　175 · ARCH002 · 96 · FQN k.feature.chat.components.style.input.common.EngineSlashCommand · 定向保留 · 纯合同  
　176 · ARCH002 · 122 · FQN k.feature.chat.components.style.input.common.EngineSlashCommands.resolveForEngine · 定向保留 · 纯合同  
　  
　\*\*K/feature/settings/screens/SubagentSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　304 · ARCH002 · 18 · k.feature.chat.components.SubagentSettingsContent · k.integration.ai.settings.SubagentSettingsContent  
　  
　\*\*K/feature/settings/screens/theme/ThemeSnapshotPreview.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　337 · ARCH002 · 18 · k.feature.chat.components.ChatStyle · 删除，改传 bubble  
　  
　\*\*K/ui/common/markdown/CanvasMarkdownNodeRenderer.kt\*\* · operit-ui--com-kiyori-ui  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　607 · ARCH002 · 56 · k.feature.chat.components.visual.LocalCodeBlockVisualRenderer · k.ui.common.markdown.LocalCodeBlockVisualRenderer  
　  
　\*\*K/ui/common/markdown/StreamMarkdownRenderer.kt\*\* · operit-ui--com-kiyori-ui  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　608 · ARCH002 · 67 · k.feature.chat.components.visual.LocalCodeBlockVisualRenderer · k.ui.common.markdown.LocalCodeBlockVisualRenderer  
　  
　\*\*K/ui/engines/ConversationToolsPanel.kt\*\* · operit-ui--com-kiyori-ui  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　610 · ARCH002 · 39 · k.feature.chat.components.engine.EngineApprovalSheet · 同包 k.ui.engines.EngineApprovalSheet  
　  
　A4 逐行清单  
　  
　  
　\*\*K/app/ai/screens/AiScreens.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　003 · ARCH001 · 32 · k.app.ai.shell.AgentSettingsPage · 定向保留 · 仅 Screen 页面装配  
　004 · ARCH001 · 35 · k.app.ai.shell.ChatGptAccountDetailPage · 定向保留 · 仅 Screen 页面装配  
　005 · ARCH001 · 36 · k.app.ai.shell.CodexSettingsPage · 定向保留 · 仅 Screen 页面装配  
　006 · ARCH001 · 37 · k.app.ai.shell.DeepSeekAccountDetailPage · 定向保留 · 仅 Screen 页面装配  
　007 · ARCH001 · 39 · k.app.ai.shell.DshRuntimePage · 定向保留 · 仅 Screen 页面装配  
　008 · ARCH001 · 40 · k.app.ai.shell.EngineManagementPage · 定向保留 · 仅 Screen 页面装配  
　009 · ARCH001 · 46 · k.app.ai.shell.KiyoriRuntimePage · 定向保留 · 仅 Screen 页面装配  
　010 · ARCH001 · 53 · k.app.ai.shell.KiyoriTerminalSettingsHost · 定向保留 · 仅 Screen 页面装配  
　011 · ARCH001 · 54 · k.app.ai.shell.KiyoriTerminalSetupHost · 定向保留 · 仅 Screen 页面装配  
　024 · ARCH001 · 792 · FQN k.app.ai.shell.CodexAccountsPage · 定向保留 · 仅 Screen 页面装配  
　025 · ARCH001 · 817 · FQN k.app.ai.shell.CodexAccountDetailPage · 定向保留 · 仅 Screen 页面装配  
　026 · ARCH001 · 838 · FQN k.app.ai.shell.AntigravityAccountPage · 定向保留 · 仅 Screen 页面装配  
　027 · ARCH001 · 861 · FQN k.app.ai.shell.AntigravityAccountPage · 定向保留 · 仅 Screen 页面装配  
　  
　\*\*K/app/ai/shell/AgentSettingsPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　028 · ARCH001 · 46 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　029 · ARCH001 · 47 · k.app.ai.components.LocalOpenKiyoriGlobalSettingsSearch · k.ui.components.settings.LocalOpenKiyoriGlobalSettingsSearch  
　  
　\*\*K/app/ai/shell/AntigravityAccountPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　033 · ARCH001 · 26 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　034 · ARCH001 · 27 · k.app.ai.navigation.LocalAntigravityOpenedFromChat · k.ui.components.navigation.LocalAntigravityOpenedFromChat  
　035 · ARCH001 · 28 · k.app.ai.navigation.LoginBrowserPicker · k.ui.components.accounts.LoginBrowserPicker  
　036 · ARCH001 · 29 · k.app.ai.navigation.copyLoginSecret · k.ui.components.accounts.copyLoginSecret  
　  
　\*\*K/app/ai/shell/CodexAccountsPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　039 · ARCH001 · 3 · k.app.ai.navigation.LocalAccountWeb · k.ui.components.accounts.LocalAccountWeb  
　040 · ARCH001 · 4 · k.app.ai.navigation.AccountSite · k.ui.components.accounts.AccountSite  
　041 · ARCH001 · 5 · k.app.ai.navigation.DeviceCodeActions · k.ui.components.accounts.DeviceCodeActions  
　042 · ARCH001 · 60 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　  
　\*\*K/app/ai/shell/CodexSettingsPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　044 · ARCH001 · 61 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　  
　\*\*K/app/ai/shell/ConnectedServicePages.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　045 · ARCH001 · 3 · k.app.ai.navigation.AccountSite · k.ui.components.accounts.AccountSite  
　046 · ARCH001 · 4 · k.app.ai.navigation.LocalAccountWeb · k.ui.components.accounts.LocalAccountWeb

## 逐边索引 · 8

047 · ARCH001 · 5 · k.app.ai.navigation.rememberBrowserChoice · k.ui.components.accounts.rememberBrowserChoice  
　048 · ARCH001 · 52 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　  
　\*\*K/app/ai/shell/DshRuntimePage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　049 · ARCH001 · 21 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　  
　\*\*K/app/ai/shell/EngineManagementPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　050 · ARCH001 · 15 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　  
　\*\*K/app/ai/shell/KiyoriAccountSection.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　051 · ARCH001 · 6 · k.app.ai.navigation.AccountSite · k.ui.components.accounts.AccountSite  
　052 · ARCH001 · 7 · k.app.ai.navigation.LocalAccountWeb · k.ui.components.accounts.LocalAccountWeb  
　  
　\*\*K/app/ai/shell/KiyoriBilibiliAccountSection.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　057 · ARCH001 · 3 · k.app.ai.navigation.LocalAccountWeb · k.ui.components.accounts.LocalAccountWeb  
　058 · ARCH001 · 4 · k.app.ai.navigation.AccountSite · k.ui.components.accounts.AccountSite  
　  
　\*\*K/app/ai/shell/KiyoriDoubaoAccountSection.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　059 · ARCH001 · 3 · k.app.ai.navigation.LocalAccountWeb · k.ui.components.accounts.LocalAccountWeb  
　060 · ARCH001 · 4 · k.app.ai.navigation.AccountSite · k.ui.components.accounts.AccountSite  
　  
　\*\*K/app/ai/shell/KiyoriRuntimePage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　062 · ARCH001 · 50 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　  
　\*\*K/feature/anime/AnimeMinePage.kt\*\* · kiyori-anime  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　083 · ARCH005 · 3 · k.app.ai.navigation.LocalAccountWeb · k.ui.components.accounts.LocalAccountWeb  
　084 · ARCH005 · 4 · k.app.ai.navigation.AccountSite · k.ui.components.accounts.AccountSite  
　  
　\*\*K/feature/chat/components/ChatStatisticsSheet.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　096 · ARCH001 · 846 · FQN k.app.ai.navigation.LocalOpenUrlInBrowser.current · k.ui.components.navigation.LocalOpenUrlInBrowser.current  
　  
　\*\*K/feature/chat/components/style/input/classic/ClassicChatSettingsBar.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　148 · ARCH001 · 373 · FQN k.app.ai.navigation.LocalOpenCodexSettings.current · k.ui.components.navigation.LocalOpenCodexSettings.current  
　  
　\*\*K/feature/chat/details/CodexWorkbenchRuntimeCard.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　152 · ARCH001 · 81 · FQN k.app.ai.navigation.LocalOpenCodexSettings.current · k.ui.components.navigation.LocalOpenCodexSettings.current  
　  
　\*\*K/feature/chat/viewmodel/ChatViewModel.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　168 · ARCH001 · 819 · FQN k.app.ai.PendingChatDraftRequest · 保留公开签名 · 仅 request 值类型  
　169 · ARCH001 · 822 · FQN k.app.ai.PendingChatDraftHandler.clearPendingDraftIfMatches · DraftPort.clearPendingDraftIfMatches  
　170 · ARCH001 · 875 · FQN k.app.ai.PendingChatDraftRequest · k.capability.chat.DraftInput  
　171 · ARCH001 · 877 · FQN k.app.ai.PendingChatDraftHandler · 注入 k.capability.chat.DraftPort  
　  
　\*\*K/feature/extensions/screens/EngineToolConnectionPage.kt\*\* · operit-ui--com-kiyori-feature-extensions  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　180 · ARCH001 · 21 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　  
　\*\*K/feature/github/GitHubDeviceLoginDialog.kt\*\* · operit-ui--com-kiyori-feature-github  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　186 · ARCH001 · 3 · k.app.ai.navigation.AccountSite · k.ui.components.accounts.AccountSite  
　187 · ARCH001 · 4 · k.app.ai.navigation.LocalAccountWeb · k.ui.components.accounts.LocalAccountWeb  
　188 · ARCH001 · 5 · k.app.ai.navigation.DeviceCodeActions · k.ui.components.accounts.DeviceCodeActions  
　  
　\*\*K/feature/github/GitHubLoginWebViewDialog.kt\*\* · operit-ui--com-kiyori-feature-github  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　189 · ARCH001 · 3 · k.app.ai.navigation.rememberBrowserChoice · k.ui.components.accounts.rememberBrowserChoice  
　  
　\*\*K/feature/settings/screens/AgentGeneralSettingsScreens.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　198 · ARCH001 · 35 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　199 · ARCH001 · 36 · k.app.ai.components.LocalOpenKiyoriSystemPermissions · k.ui.components.settings.LocalOpenKiyoriSystemPermissions  
　200 · ARCH001 · 37 · k.app.ai.shell.KiyoriHubRowDivider · k.ui.components.settings.hub.KiyoriHubRowDivider  
　201 · ARCH001 · 38 · k.app.ai.shell.KiyoriHubSettingsRow · k.ui.components.settings.hub.KiyoriHubSettingsRow  
　202 · ARCH001 · 39 · k.app.ai.shell.KiyoriHubSettingsSection · k.ui.components.settings.hub.KiyoriHubSettingsSection  
　203 · ARCH001 · 40 · k.app.ai.shell.KiyoriHubSwitchRow · k.ui.components.settings.hub.KiyoriHubSwitchRow  
　  
　\*\*K/feature/settings/screens/AgentPersonalizationScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　205 · ARCH001 · 43 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　206 · ARCH001 · 44 · k.app.ai.shell.KiyoriHubRowDivider · k.ui.components.settings.hub.KiyoriHubRowDivider  
　207 · ARCH001 · 45 · k.app.ai.shell.KiyoriHubSettingsRow · k.ui.components.settings.hub.KiyoriHubSettingsRow  
　208 · ARCH001 · 46 · k.app.ai.shell.KiyoriHubSettingsSection · k.ui.components.settings.hub.KiyoriHubSettingsSection  
　209 · ARCH001 · 47 · k.app.ai.shell.KiyoriHubSwitchRow · k.ui.components.settings.hub.KiyoriHubSwitchRow  
　  
　\*\*K/feature/settings/screens/ChatAppearanceSettingsScreens.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　215 · ARCH001 · 33 · k.app.ai.shell.KiyoriHubSettingsRow · k.ui.components.settings.hub.KiyoriHubSettingsRow  
　216 · ARCH001 · 34 · k.app.ai.shell.KiyoriHubSettingsSection · k.ui.components.settings.hub.KiyoriHubSettingsSection  
　  
　\*\*K/feature/settings/screens/EnvironmentVariablesScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　236 · ARCH001 · 56 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　237 · ARCH001 · 57 · k.app.ai.components.LocalOpenKiyoriNetworkProxy · k.ui.components.settings.LocalOpenKiyoriNetworkProxy  
　238 · ARCH001 · 58 · k.app.ai.shell.KiyoriHubRowDivider · k.ui.components.settings.hub.KiyoriHubRowDivider  
　239 · ARCH001 · 59 · k.app.ai.shell.KiyoriHubSettingsRow · k.ui.components.settings.hub.KiyoriHubSettingsRow  
　240 · ARCH001 · 60 · k.app.ai.shell.KiyoriHubSettingsSection · k.ui.components.settings.hub.KiyoriHubSettingsSection  
　  
　\*\*K/feature/settings/screens/MemorySettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　271 · ARCH001 · 58 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　272 · ARCH001 · 59 · k.app.ai.shell.KiyoriHubRowDivider · k.ui.components.settings.hub.KiyoriHubRowDivider  
　273 · ARCH001 · 60 · k.app.ai.shell.KiyoriHubSettingsRow · k.ui.components.settings.hub.KiyoriHubSettingsRow

## 逐边索引 · 9

274 · ARCH001 · 61 · k.app.ai.shell.KiyoriHubSettingsSection · k.ui.components.settings.hub.KiyoriHubSettingsSection  
　275 · ARCH001 · 62 · k.app.ai.shell.KiyoriHubSwitchRow · k.ui.components.settings.hub.KiyoriHubSwitchRow  
　  
　\*\*K/feature/settings/screens/ScreenControlSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　295 · ARCH001 · 57 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　296 · ARCH001 · 58 · k.app.ai.components.LocalOpenKiyoriSystemPermissions · k.ui.components.settings.LocalOpenKiyoriSystemPermissions  
　297 · ARCH001 · 59 · k.app.ai.shell.KiyoriHubRowDivider · k.ui.components.settings.hub.KiyoriHubRowDivider  
　298 · ARCH001 · 60 · k.app.ai.shell.KiyoriHubSettingsRow · k.ui.components.settings.hub.KiyoriHubSettingsRow  
　299 · ARCH001 · 61 · k.app.ai.shell.KiyoriHubSettingsSection · k.ui.components.settings.hub.KiyoriHubSettingsSection  
　300 · ARCH001 · 62 · k.app.ai.shell.KiyoriHubSwitchRow · k.ui.components.settings.hub.KiyoriHubSwitchRow  
　  
　\*\*K/feature/settings/screens/ToolPermissionSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　313 · ARCH001 · 41 · k.app.ai.components.LocalOpenKiyoriSystemPermissions · k.ui.components.settings.LocalOpenKiyoriSystemPermissions  
　  
　\*\*K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　344 · ARCH001 · 61 · k.app.ai.shell.KiyoriSettingsDivider · k.ui.components.settings.hub.KiyoriSettingsDivider  
　345 · ARCH001 · 62 · k.app.ai.shell.KiyoriSettingsGroupSection · k.ui.components.settings.hub.KiyoriSettingsGroupSection  
　346 · ARCH001 · 63 · k.app.ai.shell.KiyoriSettingsRow · k.ui.components.settings.hub.KiyoriSettingsRow  
　347 · ARCH001 · 64 · k.app.ai.shell.KiyoriSettingsRowKind · k.ui.components.settings.hub.KiyoriSettingsRowKind  
　348 · ARCH001 · 65 · k.app.ai.shell.KiyoriSettingsSelection · k.ui.components.settings.hub.KiyoriSettingsSelection  
　349 · ARCH001 · 66 · k.app.ai.shell.KiyoriSettingsSelectionOption · k.ui.components.settings.hub.KiyoriSettingsSelectionOption  
　350 · ARCH001 · 67 · k.app.ai.shell.KiyoriSettingsSelectionSheet · k.ui.components.settings.hub.KiyoriSettingsSelectionSheet  
　  
　\*\*K/integration/webtoapp/WebToAppAppearanceActivity.kt\*\* · kiyori-webtoapp-integration  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　573 · ARCH005 · 15 · k.app.ai.components.KiyoriEmbeddedSettingsNavigation · k.ui.components.settings.KiyoriEmbeddedSettingsNavigation  
　574 · ARCH005 · 16 · k.app.ai.components.LocalKiyoriEmbeddedSettingsNavigation · k.ui.components.settings.LocalKiyoriEmbeddedSettingsNavigation  
　575 · ARCH005 · 18 · k.app.ai.shell.KiyoriAppearanceSettingsAction · k.integration.ai.settings.WebAppearanceEntry  
　576 · ARCH005 · 19 · k.app.ai.shell.KiyoriAppearanceSettingsPage · k.integration.ai.settings.WebAppearanceEntry  
　  
　\*\*K/runtime/tools/SystemAndUiToolRegistrations.kt\*\* · operit-core--com-kiyori-runtime-tools  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　590 · ARCH001 · 67 · FQN k.app.ai.navigation.AppRouterGateway.navigate · k.integration.ai.navigation.openEnvironmentSetup  
　  
　\*\*K/ui/engines/EngineModelPanel.kt\*\* · operit-ui--com-kiyori-ui  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　614 · ARCH001 · 262 · FQN k.app.ai.navigation.LocalOpenAntigravityAccount.current · k.ui.components.navigation.LocalOpenAntigravityAccount.current  
　615 · ARCH001 · 666 · FQN k.app.ai.navigation.LocalOpenCodexAccounts.current · k.ui.components.navigation.LocalOpenCodexAccounts.current  
　616 · ARCH001 · 667 · FQN k.app.ai.navigation.LocalOpenCodexSettings.current · k.ui.components.navigation.LocalOpenCodexSettings.current  
　  
　A5i 逐行清单  
　  
　  
　\*\*K/integration/ai/accounts/AntigravityAccountOwner.kt\*\* · kiyori-integration-operit  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　549 · ARCH004 · 20 · k.engine.ipc.IAntigravityEvents · 精确 IPC 合同 · 保留  
　550 · ARCH004 · 21 · k.engine.ipc.IAntigravityRuntime · 精确 IPC 合同 · 保留  
　551 · ARCH004 · 22 · k.engine.ipc.antigravity.\* · 按 2.7 展开显式合同  
　552 · ARCH004 · 23 · k.engine.ipc.antigravity.Result · 精确 IPC 合同 · 保留  
　553 · ARCH004 · 169 · FQN k.engine.ipc.antigravity.AntigravityQuota · 精确 IPC 合同 · 保留  
　  
　\*\*K/integration/ai/accounts/AntigravityBinding.kt\*\* · kiyori-integration-operit  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　554 · ARCH004 · 9 · k.engine.ipc.antigravity.\* · 按 2.7 展开显式合同  
　  
　\*\*K/integration/ai/accounts/DefaultConnectionDirectory.kt\*\* · kiyori-integration-operit  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　555 · ARCH004 · 53 · FQN k.engine.ipc.antigravity.Operation.LOGOUT · 精确 IPC 合同 · 保留  
　556 · ARCH004 · 61 · FQN k.engine.ipc.antigravity.Operation.LOGOUT · 精确 IPC 合同 · 保留  
　  
　\*\*K/integration/ai/engines/ModelDirectory.kt\*\* · kiyori-integration-operit  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　557 · ARCH004 · 387 · FQN k.engine.ipc.antigravity.AntigravityCatalogSnapshot · 精确 IPC 合同 · 保留  
　  
　\*\*K/integration/ai/engines/RuntimeSandboxStorageRepository.kt\*\* · kiyori-integration-operit  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　558 · ARCH004 · 7 · k.engine.ipc.SandboxCleanupResult · 精确 IPC 合同 · 保留  
　559 · ARCH004 · 8 · k.engine.ipc.SandboxDirListing · 精确 IPC 合同 · 保留  
　560 · ARCH004 · 9 · k.engine.ipc.SandboxFilesystemContract · 精确 IPC 合同 · 保留  
　561 · ARCH004 · 10 · k.engine.ipc.SandboxFsOpResult · 精确 IPC 合同 · 保留  
　562 · ARCH004 · 11 · k.engine.ipc.SandboxPathStat · 精确 IPC 合同 · 保留  
　563 · ARCH004 · 12 · k.engine.ipc.SandboxStorageContract · 精确 IPC 合同 · 保留  
　564 · ARCH004 · 13 · k.engine.ipc.SandboxStorageSnapshot · 精确 IPC 合同 · 保留  
　  
　A5u 逐行清单  
　  
　  
　\*\*K/feature/anime/AnimeScreen.kt\*\* · kiyori-anime  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　085 · ARCH005 · 481 · FQN k.design.theme.rememberShouldRenderRealtimeLiquidGlass · 精确外观消费 · 保留  
　086 · ARCH005 · 482 · FQN k.design.theme.rememberKiyoriSolidLayerBackdrop · 精确外观消费 · 保留  
　087 · ARCH005 · 497 · FQN k.design.theme.LocalLiquidGlassBackdrop · 精确外观消费 · 保留  
　088 · ARCH005 · 513 · FQN k.design.theme.kiyoriTopBarIconPrimary · 精确外观消费 · 保留  
　089 · ARCH005 · 756 · FQN k.design.theme.LocalLiquidGlassBackdrop · 精确外观消费 · 保留  
　  
　\*\*K/feature/camera/PhotoCameraChrome.kt\*\* · kiyori-photo-camera-chrome  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　091 · ARCH005 · 113 · k.design.theme.KiyoriSurfaceTokens · 精确外观消费 · 保留  
　  
　\*\*K/feature/scanner/KiyoriCodeScannerPage.kt\*\* · kiyori-code-scanner  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　197 · ARCH005 · 275 · FQN k.ui.components.KiyoriSlider · 精确外观消费 · 保留  
　  
　\*\*K/integration/reading/KiyoriReaderChrome.kt\*\* · kiyori-reader-chrome-integration  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　566 · ARCH005 · 16 · k.design.theme.KiyoriSurfaceTokens · 精确外观消费 · 保留  
　567 · ARCH005 · 17 · k.design.theme.kiyoriMistBackdropColors · 精确外观消费 · 保留  
　568 · ARCH005 · 18 · k.design.theme.resolveKiyoriMistBackdropColors · 精确外观消费 · 保留  
　569 · ARCH005 · 28 · FQN k.design.theme.KiyoriResolvedAppearance · 精确外观消费 · 保留  
　570 · ARCH005 · 41 · FQN k.design.theme.LocalKiyoriResolvedAppearance · 精确外观消费 · 保留  
　571 · ARCH005 · 54 · FQN k.design.theme.LocalLiquidGlassBackdrop · 精确外观消费 · 保留  
　  
　A5r 逐行清单  
　  
　  
　\*\*apps/android/src/compatibility/java/com/ai/assistance/operit/data/backup/RawSnapshotBackupManager.kt\*\* · operit-data--com-ai-assistance-operit-data  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　001 · ARCH002 · 17 · k.feature.toolbox.screens.questionbank.QuestionBankWorkspace · 保护区，待独立备份契约  
　  
　\*\*K/app/ai/navigation/AccountWeb.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　002 · ARCH002 · 14 · k.feature.browser.appshell.KiyoriBrowserHome · k.integration.ai.accounts.AccountBrowserLayer 装配  
　  
　\*\*K/app/ai/screens/AiScreens.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号

## 逐边索引 · 10

012 · ARCH002 · 66 · k.feature.extensions.screens.EngineToolConnectionPage · k.integration.ai.settings.AiSettingsDestinations 装配  
　013 · ARCH002 · 79 · k.feature.settings.screens.AgentInteractionSettingsScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　014 · ARCH002 · 80 · k.feature.settings.screens.AgentNotificationSettingsScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　015 · ARCH002 · 81 · k.feature.settings.screens.AgentPersonalizationScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　016 · ARCH002 · 83 · k.feature.settings.screens.ChatBackgroundSettingsScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　017 · ARCH002 · 85 · k.feature.settings.screens.ChatChromeSettingsScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　018 · ARCH002 · 87 · k.feature.settings.screens.ChatStyleSettingsScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　019 · ARCH002 · 89 · k.feature.settings.screens.EnvironmentVariablesScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　020 · ARCH002 · 93 · k.feature.settings.screens.GlobalFontSettingsScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　021 · ARCH002 · 96 · k.feature.settings.screens.MemorySettingsScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　022 · ARCH002 · 100 · k.feature.settings.screens.ScreenControlSettingsScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　023 · ARCH002 · 102 · k.feature.settings.screens.SubagentSettingsScreen · k.integration.ai.settings.AiSettingsDestinations 装配  
　  
　\*\*K/app/ai/shell/AgentSettingsPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　030 · ARCH002 · 55 · k.feature.permissions.PermissionLevel · 权限 owner 输出状态及动作，禁止 UI 持有授权  
　031 · ARCH002 · 56 · k.feature.permissions.ToolPermissionSystem · 权限 owner 输出状态及动作，禁止 UI 持有授权  
　  
　\*\*K/app/ai/shell/AntigravityAccountPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　037 · ARCH002 · 36 · k.engine.ipc.antigravity.\* · 装配层映射为登录步骤状态，去除直接 IPC  
　038 · ARCH002 · 37 · k.engine.ipc.antigravity.Result · 装配层映射为登录步骤状态，去除直接 IPC  
　  
　\*\*K/app/ai/shell/KiyoriApplicationSettingsPages.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　053 · ARCH002 · 200 · FQN k.feature.settings.screens.appearance.KiyoriAppearanceCenterPage · k.integration.ai 装配 KiyoriAppearanceCenterPage，消费端只接槽或回调  
　  
　\*\*K/app/ai/shell/KiyoriFileSearchPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　061 · ARCH002 · 350 · FQN k.feature.files.components.FileManagerArchiveActionOptions · k.integration.ai 装配 FileManagerArchiveActionOptions，消费端只接槽或回调  
　  
　\*\*K/app/ai/shell/KiyoriStoragePathsPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　063 · ARCH002 · 34 · k.feature.files.components.RuntimeSandboxStorageSheet · k.integration.ai 装配 RuntimeSandboxStorageSheet，消费端只接槽或回调  
　  
　\*\*K/app/ai/shell/KiyoriToolboxSettingsPage.kt\*\* · operit-ui--com-kiyori-app-ai  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　065 · ARCH002 · 74 · k.feature.toolbox.ToolboxLayoutPreview · k.integration.ai 装配 ToolboxLayoutPreview，消费端只接槽或回调  
　066 · ARCH002 · 75 · k.feature.toolbox.ToolboxLibrary · k.integration.ai 装配 ToolboxLibrary，消费端只接槽或回调  
　  
　\*\*K/app/shell/KiyoriDataCleanupPage.kt\*\* · kiyori-data-cleanup-page  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　067 · ARCH005 · 54 · o.core.tools.defaultTool.websession.browser.WebSessionHistoryEntryKey · 浏览器 owner 投影历史键与条目，保留清理身份  
　068 · ARCH005 · 55 · o.core.tools.defaultTool.websession.browser.WebSessionSearchRecord · 浏览器 owner 投影历史键与条目，保留清理身份  
　069 · ARCH005 · 56 · o.core.tools.defaultTool.websession.browser.entryKey · 浏览器 owner 投影历史键与条目，保留清理身份  
　  
　\*\*K/app/shell/KiyoriHomePagerGesture.kt\*\* · kiyori-app  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　070 · ARCH004 · 23 · k.ui.common.gestures.AiContentHorizontalGestureOwnership · 宿主注入手势占用回调  
　  
　\*\*K/app/shell/KiyoriPersonalDataProjection.kt\*\* · kiyori-personal-data-projection  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　071 · ARCH005 · 5 · o.core.tools.defaultTool.websession.browser.WebSessionHistoryEntryKey · 浏览器 owner 投影历史键与条目，保留清理身份  
　072 · ARCH005 · 6 · o.core.tools.defaultTool.websession.browser.entryKey · 浏览器 owner 投影历史键与条目，保留清理身份  
　  
　\*\*K/capability/engines/ConversationRoute.kt\*\* · kiyori-capability-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　073 · ARCH003 · 3 · k.runtime.api.chat.llmprovider.AccountInferenceProfile · 能力层冻结请求投影  
　  
　\*\*K/capability/engines/RuntimeArchitecture.kt\*\* · kiyori-capability-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　074 · ARCH003 · 3 · k.platform.accounts.deepseek.DshSessionCapabilityProbe · k.capability.engines.DshProbeInput  
　075 · ARCH003 · 4 · k.platform.engines.CompanionRuntimeProbeResult · k.capability.engines.CompanionProbeInput  
　  
　\*\*K/data/engines/ArtifactReceiptRepository.kt\*\* · kiyori-data-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　076 · ARCH005 · 8 · k.platform.accounts.secure.AndroidKeystoreRegistrationCipher · 由装配方注入 AndroidKeystoreRegistrationCipher 的只读值或命令  
　077 · ARCH005 · 9 · k.platform.accounts.secure.RegistrationCipher · 由装配方注入 RegistrationCipher 的只读值或命令  
　  
　\*\*K/data/engines/CodexQuotaRepository.kt\*\* · kiyori-data-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　078 · ARCH005 · 6 · k.runtime.engines.codex.CodexQuotaReducer · 能力快照，归约与 RPC 留原运行时  
　079 · ARCH005 · 7 · k.runtime.engines.codex.CodexQuotaView · 能力快照，归约与 RPC 留原运行时  
　080 · ARCH005 · 8 · k.runtime.engines.codex.FullQuotaParseResult · 能力快照，归约与 RPC 留原运行时  
　081 · ARCH005 · 9 · k.runtime.engines.codex.SparseQuotaUpdate · 能力快照，归约与 RPC 留原运行时  
　  
　\*\*K/data/engines/RunDeliveryCoordinator.kt\*\* · kiyori-data-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　082 · ARCH005 · 5 · o.data.model.MessageVariantEntity · Room owner 给出变体投影  
　  
　\*\*K/feature/chat/components/LinkPreviewDialog.kt\*\* · operit-ui--com-kiyori-feature-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　097 · ARCH002 · 35 · k.feature.documents.DocumentKind · k.integration.ai 装配 DocumentKind，消费端只接槽或回调  
　098 · ARCH002 · 36 · k.feature.documents.DocumentWorkspace · k.integration.ai 装配 DocumentWorkspace，消费端只接槽或回调  
　099 · ARCH002 · 37 · k.feature.files.openFileInOtherApp · k.integration.ai 装配 openFileInOtherApp，消费端只接槽或回调  
　  
　\*\*K/feature/extensions/dialogs/PackageDetailsDialog.kt\*\* · operit-ui--com-kiyori-feature-extensions  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　177 · ARCH002 · 33 · k.feature.extensions.screens.localizedPackageCategoryLabel · k.ui.components.extensions.localizedPackageCategoryLabel  
　178 · ARCH002 · 34 · k.feature.extensions.screens.resolveColors · k.ui.components.extensions.resolveColors  
　179 · ARCH002 · 35 · k.feature.extensions.screens.resolvePackageCategoryVisual · k.ui.components.extensions.resolvePackageCategoryVisual  
　  
　\*\*K/feature/files/components/FileManagerToolboxDrawer.kt\*\* · operit-ui--com-kiyori-feature-files  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　181 · ARCH002 · 8 · k.feature.browser.chrome.KiyoriGroupedToolboxDrawer · k.integration.ai 装配 KiyoriGroupedToolboxDrawer，消费端只接槽或回调  
　182 · ARCH002 · 10 · k.feature.browser.chrome.KiyoriToolboxSectionGroup · k.integration.ai 装配 KiyoriToolboxSectionGroup，消费端只接槽或回调  
　  
　\*\*K/feature/files/components/RuntimeSandboxStorageSheet.kt\*\* · operit-ui--com-kiyori-feature-files  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　183 · ARCH002 · 62 · k.engine.ipc.SandboxBucketSummary · integration.ai.engines 映射 DTO 或传入命令  
　184 · ARCH002 · 63 · k.engine.ipc.SandboxFileEntry · integration.ai.engines 映射 DTO 或传入命令  
　185 · ARCH002 · 64 · k.engine.ipc.SandboxStorageContract · integration.ai.engines 映射 DTO 或传入命令  
　  
　\*\*K/feature/knowledge/screens/MemoryScreen.kt\*\* · operit-ui--com-kiyori-feature-knowledge  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　190 · ARCH002 · 61 · k.feature.knowledge.screens.dialogs.MemoryReviewSheet · Memory 宿主注入数据及动作，纯标签下沉 ui.components

## 逐边索引 · 11

\*\*K/feature/knowledge/screens/dialogs/MemoryDialogs.kt\*\* · operit-ui--com-kiyori-feature-knowledge  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　191 · ARCH002 · 89 · FQN k.feature.knowledge.screens.MemoryDetailInspectorContent · Memory 宿主注入数据及动作，纯标签下沉 ui.components  
　  
　\*\*K/feature/knowledge/screens/dialogs/MemoryReviewSheet.kt\*\* · operit-ui--com-kiyori-feature-knowledge  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　192 · ARCH002 · 81 · k.feature.knowledge.screens.memoryCategoryLabel · Memory 宿主注入数据及动作，纯标签下沉 ui.components  
　193 · ARCH002 · 82 · k.feature.knowledge.screens.memoryOriginLabel · Memory 宿主注入数据及动作，纯标签下沉 ui.components  
　194 · ARCH002 · 83 · k.feature.knowledge.screens.memorySourceLabel · Memory 宿主注入数据及动作，纯标签下沉 ui.components  
　  
　\*\*K/feature/reading/ReaderHostAiChatActivity.kt\*\* · kiyori-reader-host-ai-chat  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　195 · ARCH005 · 57 · k.design.theme.kiyoriMistBackdrop · 由装配方注入 kiyoriMistBackdrop 的只读值或命令  
　196 · ARCH005 · 69 · k.ui.components.KiyoriCapsuleChip · 由装配方注入 KiyoriCapsuleChip 的只读值或命令  
　  
　\*\*K/feature/settings/screens/ChatAppearanceSettingsScreens.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　219 · ARCH002 · 48 · k.feature.settings.screens.theme.ThemeSettingsBackgroundTab · 同域主题装配叶，禁反向读页面  
　220 · ARCH002 · 49 · k.feature.settings.screens.theme.ThemeSettingsChatTab · 同域主题装配叶，禁反向读页面  
　221 · ARCH002 · 50 · k.feature.settings.screens.theme.ThemeSettingsFontTab · 同域主题装配叶，禁反向读页面  
　222 · ARCH002 · 51 · k.feature.settings.screens.theme.ThemeSettingsFooter · 同域主题装配叶，禁反向读页面  
　223 · ARCH002 · 52 · k.feature.settings.screens.theme.ThemeSettingsInputTab · 同域主题装配叶，禁反向读页面  
　224 · ARCH002 · 53 · k.feature.settings.screens.theme.ThemeSettingsInterfaceTab · 同域主题装配叶，禁反向读页面  
　225 · ARCH002 · 54 · k.feature.settings.screens.theme.ThemeSettingsSchemesTab · 同域主题装配叶，禁反向读页面  
　226 · ARCH002 · 55 · k.feature.settings.screens.theme.ThemeSettingsShared · 同域主题装配叶，禁反向读页面  
　  
　\*\*K/feature/settings/screens/EnvironmentVariablesScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　242 · ARCH002 · 70 · k.feature.extensions.screens.EnvironmentCommitFailureKind · k.integration.ai.settings.EnvironmentCommitFailureKind  
　243 · ARCH002 · 71 · k.feature.extensions.screens.EnvironmentCommitResult · k.integration.ai.settings.EnvironmentCommitResult  
　244 · ARCH002 · 72 · k.feature.extensions.screens.PackageEnvironmentVariableGroup · k.ui.components.settings.environment.PackageEnvironmentVariableGroup  
　245 · ARCH002 · 73 · k.feature.extensions.screens.PackageEnvironmentVariableItem · k.ui.components.settings.environment.PackageEnvironmentVariableItem  
　246 · ARCH002 · 74 · k.feature.extensions.screens.PackageEnvironmentVariableKey · k.ui.components.settings.environment.PackageEnvironmentVariableKey  
　247 · ARCH002 · 75 · k.feature.extensions.screens.applyCommittedEditsToBaseline · k.integration.ai.settings.applyCommittedEditsToBaseline  
　248 · ARCH002 · 76 · k.feature.extensions.screens.buildPackageEnvironmentCategories · k.ui.components.settings.environment.buildPackageEnvironmentCategories  
　249 · ARCH002 · 77 · k.feature.extensions.screens.commitDualStoreEnvironmentEdits · k.integration.ai.settings.commitDualStoreEnvironmentEdits  
　250 · ARCH002 · 78 · k.feature.extensions.screens.countConfiguredMultiKeys · k.ui.components.settings.environment.countConfiguredMultiKeys  
　251 · ARCH002 · 79 · k.feature.extensions.screens.distinctPackageEnvironmentVariableKeys · k.ui.components.settings.environment.distinctPackageEnvironmentVariableKeys  
　252 · ARCH002 · 80 · k.feature.extensions.screens.filterPackageEnvironmentVariableGroups · k.ui.components.settings.environment.filterPackageEnvironmentVariableGroups  
　253 · ARCH002 · 81 · k.feature.extensions.screens.initialExpandedPackageNames · k.ui.components.settings.environment.initialExpandedPackageNames  
　254 · ARCH002 · 82 · k.feature.extensions.screens.normalizePackageEnvironmentCategoryLabel · k.ui.components.settings.environment.normalizePackageEnvironmentCategoryLabel  
　255 · ARCH002 · 83 · k.feature.extensions.screens.packageEnvironmentCategoryKey · k.ui.components.settings.environment.packageEnvironmentCategoryKey  
　256 · ARCH002 · 84 · k.feature.extensions.screens.packageEnvironmentEdits · k.ui.components.settings.environment.packageEnvironmentEdits  
　257 · ARCH002 · 85 · k.feature.extensions.screens.sortPackageEnvironmentVariableGroups · k.ui.components.settings.environment.sortPackageEnvironmentVariableGroups  
　  
　\*\*K/feature/settings/screens/MemorySettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　276 · ARCH002 · 71 · k.feature.knowledge.viewmodel.MemoryViewModel · Memory 宿主注入数据及动作，纯标签下沉 ui.components  
　277 · ARCH002 · 72 · k.feature.knowledge.viewmodel.MemoryViewModelFactory · Memory 宿主注入数据及动作，纯标签下沉 ui.components  
　  
　\*\*K/feature/settings/screens/ToolPermissionSettingsScreen.kt\*\* · operit-ui--com-kiyori-feature-settings  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　314 · ARCH002 · 58 · k.feature.permissions.ToolPolicySnapshot · 权限 owner 输出状态及动作，禁止 UI 持有授权  
　  
　\*\*K/feature/toolbox/screens/questionbank/ui/QuestionBankManageSubPages.kt\*\* · operit-ui--com-kiyori-feature-toolbox  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　351 · ARCH002 · 73 · k.feature.toolbox.screens.questionbank.DailyTrendPoint · 题库 UI 投影与操作回调  
　352 · ARCH002 · 74 · k.feature.toolbox.screens.questionbank.ImportPreviewReport · 题库 UI 投影与操作回调  
　353 · ARCH002 · 75 · k.feature.toolbox.screens.questionbank.QuestionBankParsers · 题库 UI 投影与操作回调  
　354 · ARCH002 · 76 · k.feature.toolbox.screens.questionbank.QuestionBankUiState · 题库 UI 投影与操作回调  
　355 · ARCH002 · 77 · k.feature.toolbox.screens.questionbank.QuestionBankVectorIndex · 题库 UI 投影与操作回调  
　356 · ARCH002 · 78 · k.feature.toolbox.screens.questionbank.QuestionBankWorkspace · 题库 UI 投影与操作回调  
　357 · ARCH002 · 79 · k.feature.toolbox.screens.questionbank.RawQuestionInput · 题库 UI 投影与操作回调  
　  
　\*\*K/integration/imagegeneration/NightmareLauncher.kt\*\* · kiyori-nightmare-integration  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　565 · ARCH005 · 15 · FQN o.R.string.ks\_unsupported · 传入本地化消息  
　  
　\*\*K/integration/reading/ReaderLauncher.kt\*\* · kiyori-reader-launch-integration  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　572 · ARCH005 · 44 · FQN k.integration.imagegeneration.KiyoriImageGenerationAppearance.applyTo · 宿主提供外观应用回调  
　  
　\*\*K/integration/webtoapp/WebToAppAppearanceActivity.kt\*\* · kiyori-webtoapp-integration  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　577 · ARCH005 · 22 · k.feature.settings.screens.GlobalFontSettingsScreen · k.integration.ai.settings.WebAppearanceEntry 装配  
　578 · ARCH005 · 23 · k.feature.settings.screens.LanguageSettingsScreen · k.integration.ai.settings.WebAppearanceEntry 装配  
　  
　\*\*K/platform/engines/EncryptedQuotaStore.kt\*\* · kiyori-platform-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　579 · ARCH005 · 7 · k.runtime.engines.codex.CodexQuotaView · 能力快照，归约与 RPC 留原运行时  
　  
　\*\*K/platform/engines/LocalEngineLinkStore.kt\*\* · kiyori-platform-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　580 · ARCH005 · 561 · FQN k.runtime.engines.codex.CodexRateLimitSnapshot · 能力快照，归约与 RPC 留原运行时  
　581 · ARCH005 · 568 · FQN k.runtime.engines.codex.CodexRateLimitSnapshot · 能力快照，归约与 RPC 留原运行时  
　  
　\*\*K/platform/engines/antigravity/AntigravityRuntimeConnector.kt\*\* · kiyori-platform-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　582 · ARCH005 · 10 · o.BuildConfig · 由宿主传构建标识  
　583 · ARCH005 · 21 · k.integration.ai.accounts.AntigravityBinding · 由装配方注入 AntigravityBinding 的只读值或命令  
　584 · ARCH005 · 22 · k.integration.ai.accounts.AntigravityInstallation · 由装配方注入 AntigravityInstallation 的只读值或命令  
　  
　\*\*K/platform/engines/market/ExternalEcosystemMarkets.kt\*\* · kiyori-platform-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号

## 逐边索引 · 12

585 · ARCH005 · 3 · k.runtime.engines.codex.CodexRpcPeer · 能力快照，归约与 RPC 留原运行时  
　  
　\*\*K/platform/storage/WorkspaceAccessResolver.kt\*\* · kiyori-platform  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　586 · ARCH005 · 8 · k.data.engines.WorkspaceRootRepository · k.capability.engines.WorkspaceBoundaryReader  
　  
　\*\*K/runtime/engines/acp/AcpHostTools.kt\*\* · kiyori-runtime-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　587 · ARCH005 · 5 · k.integration.http.ExternalChatRequestBodyReader · k.runtime.engines.acp.BoundedBodyReader  
　  
　\*\*K/runtime/engines/acp/AntigravityEngineAdapter.kt\*\* · kiyori-runtime-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　588 · ARCH005 · 19 · k.integration.ai.accounts.AntigravityAccountOwner · 由装配方注入 AntigravityAccountOwner 的只读值或命令  
　  
　\*\*K/runtime/engines/codex/CodexEngineAdapter.kt\*\* · kiyori-runtime-engines  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　589 · ARCH005 · 1873 · FQN k.integration.ai.engines.ConversationTools · 注入完成回调  
　  
　\*\*K/runtime/tools/builtin/standard/SandboxFileSystemTools.kt\*\* · operit-core--com-kiyori-runtime-tools  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　591 · ARCH002 · 18 · k.engine.ipc.SandboxFilesystemContract · integration.ai.engines 映射 DTO 或传入命令  
　  
　\*\*K/ui/engines/AntigravitySettings.kt\*\* · operit-ui--com-kiyori-ui  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　609 · ARCH002 · 25 · k.engine.ipc.antigravity.AntigravityQuota · integration.ai.engines 映射 DTO 或传入命令  
　  
　\*\*K/ui/engines/ConversationToolsPanel.kt\*\* · operit-ui--com-kiyori-ui  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　611 · ARCH002 · 458 · FQN k.feature.chat.details.extractBoundedDiffPreview · k.integration.ai 装配 extractBoundedDiffPreview，消费端只接槽或回调  
　  
　\*\*K/ui/engines/EngineModelPanel.kt\*\* · operit-ui--com-kiyori-ui  
　  
　号 · 规则 · 行 · 原符号 · 处置或新符号  
　  
　612 · ARCH002 · 43 · k.engine.ipc.antigravity.AntigravityCatalogModel · integration.ai.engines 映射 DTO 或传入命令  
　613 · ARCH002 · 44 · k.engine.ipc.antigravity.Operation · integration.ai.engines 映射 DTO 或传入命令

## 静态终审与保护证据 · 1

\*\*V 组 45 可删、129 必留\*\*。可删含 20 个 Kotlin 声明、2 张 PNG、23 个本机空叶。原 S 组再加 3 个私有函数和 1 个占位文件。178 项合计 49 可删、129 必留。真正触及版本库的可删项为 26 个对象，空目录不形成 Git 差异。没有给 Activity、整页、ViewModel 或兼容路由开删除许可。  
　  
　3.1 证据与操作  
　  
　T/ 指 apps/android/src/test/java/com/kiyori/。用 git ls-files -z 限定主仓跟踪文本，以编号构造精确词集合，rg -n -P --hidden --no-ignore -f - 批量匹配后按词和原文件分流。标识符边界为 \(?\<\!\\w\)名称\(?\!\\w\)，对删除候选另核片段、文件外同名、反射字符串、注解、类型和声明体。脚本取文件名和 stem，目录还查 source set 后缀及包名，表中目录只计项目完整路径，desktop.apk 排除通用词 desktop。图片查文件名与无后缀资源 ID，并核查 getIdentifier、R.drawable、XML 变体与前缀拼接。脚本工厂另查五方法名。无定向文件外引用不代表任意动态输入均不可达。  
　  
　表中七段数是\*\*文件外匹配行\*\*，依次为 Kotlin/Java、XML 含 Manifest、Gradle 与配置、JS/TS 含内置脚本、其他含 AIDL/JNI/规则/序列化清单、CI 与测试、说明及盘点。文档和测试优先归类，词相同也会统计，最终按最后一列判别。检查的是跟踪源码，不反编译二进制或读取私有目录。保留 public 契约、文件内明确的兼容入口、序列化 owner、独立 CLI 和仍承担测试合同的声明。必留表示本次不可删除，不能据此声称有线上调用。脚本行号指可执行入口、模块起点或被测试方法，未执行脚本。  
　  
　- D1 在本轮 SHA 对行，同文件倒序。对删除段用检查器 source\_code\_mask 核对括号与声明边界，删除后只移除不再使用的 import。按文件核 inherited-dependency-edges.json 是否恰有对应失效键，保留仍有消费的符号与测试。回归 .\\gradlew.bat :app:testDebugUnitTest --no-daemon --console=plain 与 A，核对无新诊断。Kotlin 整文件、邻接 helpers、同名 Web 端均不在删除范围。  
　- D2 仅表中精确路径。移除资源前复查 rg -n 'ic\_kiyori\_settings\_header\_top\_\(refresh\|search\)' apps libraries ci tools，验收 .\\gradlew.bat :app:processDebugResources --no-daemon --console=plain 和设置顶栏扫描、搜索、刷新。占位只核 git diff。历史盘点不改写。  
　- D3 本机逐项解析绝对路径，确认仍在主仓、无 junction 或链接、含隐藏项在内仍为空、无跟踪文件与 gitlink，才可用 Path.rmdir\(\) 单级移除。若状态改变立即停止该行，禁止递归或上溯。若需恢复仅重建同名空叶。  
　- 强制保护 src/compatibility/\*\*、AIDL/JNI、Manifest 组件、反射/序列化、Room、ObjectBox 与 UID 备份、历史路由、work/、local.properties、office-runtime-arm64、libraries/terminal。未审计项不外推。不因删除候选所在文件还有其他入口而清掉整文件。  
　  
　3.2 原稳删项  
　  
　原号 · 精确定位 · 外部行数 · 终审 · 依据与动作  
　  
　S001 · K/app/ai/shell/KiyoriApplicationSettingsPages.kt:404–441 KiyoriNavigationSettingsPage · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　S002 · K/feature/chat/components/ChatArea.kt:1917–1923 MessageActionMenuDivider · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　S003 · K/feature/demo/components/PermissionLevelCard.kt:1253–1267 getPermissionLevelDescription · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　S004 · docs/.META/Legacy/TODO/.gitkeep · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D2，0 B 单文件。只移除该 .gitkeep，不删父目录或历史记录，无测试改动。  
　  
　3.3 Kotlin 声明  
　  
　原号 · 精确定位 · 外部行数 · 终审 · 依据与动作  
　  
　V001 · K/app/ai/shell/KiyoriAccountSheets.kt:129–151 KiyoriConnectedServicesSectionHeader · 0/0/0/0/0/0/1 · \[CONFIRMED\_SAFE\_DELETE\] · 旧说明 docs/TODO/account\_center\_redesign/index.md:49 非调用，实际 KiyoriApplicationSettingsPages.kt:374–391 已按 Row 组装。D1，只删此声明和附属注解，无测试需删。  
　V002 · K/app/ai/shell/KiyoriBilibiliAccountSection.kt:118–161 KiyoriBilibiliAccountSummaryCard · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · 同文件 71 的 Row 与 165 的详情页保留，真入口 KiyoriApplicationSettingsPages.kt:387。D1，只删此声明和附属注解，无测试需删。  
　V003 · K/app/ai/shell/KiyoriDoubaoAccountSection.kt:76–114 KiyoriDoubaoAccountSummaryCard · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · 保留 KiyoriApplicationSettingsPages.kt:374 的 Row。D1，只删此声明和附属注解，无测试需删。  
　V004 · K/capability/engines/ConversationRoute.kt:11 SelectionTimepoint · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 公开选择时点枚举，6–14 定义新会话、下轮选择与实际执行三种语义，保留 API。  
　V005 · K/capability/engines/ConversationRoute.kt:57 PlanModelStepId · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 公开执行步骤身份，57 起以 RunId 与 stepOrdinal 标识计划步骤，保留值类型。  
　V006 · K/capability/engines/DelegatedTask.kt:8 DelegatedTaskState · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 公开委派状态，5–18 明示区别于邮箱投递，保留枚举契约。  
　V007 · K/capability/engines/DelegatedTask.kt:287 GuardedCrossRuntimeCollaborationPort · 0/0/0/0/0/1/1 · \[CONFIRMED\_KEEP\] · T/capability/engines/DelegationBoundaryTest.kt:121 直接使用该符号，删除会破坏现有测试。  
　V008 · K/capability/engines/EffectiveFeatures.kt:69 EffectiveFeatures · 0/0/0/0/0/3/2 · \[CONFIRMED\_KEEP\] · T/capability/engines/ProductionRegistrationMatrixTest.kt:96 直接使用该符号，删除会破坏现有测试。  
　V009 · K/capability/engines/ToolFailure.kt:71 BraveLlmContextValidator · 0/0/0/0/0/7/2 · \[CONFIRMED\_KEEP\] · T/integration/ai/engines/ToolContextIsolationTest.kt:77 直接使用该符号，删除会破坏现有测试。  
　V010 · K/data/anima/AnimaGenerationRequest.kt:31 AnimaNoise · 0/0/0/0/0/6/0 · \[CONFIRMED\_KEEP\] · T/data/anima/AnimaGenerationRequestTest.kt:25 直接使用该符号，删除会破坏现有测试。  
　V011 · K/data/anima/AnimaImageExport.kt:19 AnimaImageExport · 0/0/0/0/0/6/1 · \[CONFIRMED\_KEEP\] · T/data/anima/AnimaImageExportTest.kt:29 直接使用该符号，删除会破坏现有测试。  
　V012 · K/data/anima/AnimaResultStore.kt:17 AnimaResultStore · 0/0/0/0/0/12/4 · \[CONFIRMED\_KEEP\] · T/data/anima/AnimaResultStoreTest.kt:22 直接使用该符号，删除会破坏现有测试。  
　V013 · K/data/anima/AnimaWorkspacePreset.kt:9 AnimaWorkspacePresets · 0/0/0/0/0/4/1 · \[CONFIRMED\_KEEP\] · T/data/anima/AnimaWorkspacePresetTest.kt:21 直接使用该符号，删除会破坏现有测试。  
　V014 · K/data/engines/ConversationChoiceWriter.kt:68 ConversationChoiceWriter · 0/0/0/0/0/2/2 · \[CONFIRMED\_KEEP\] · T/integration/ai/engines/ModelDirectoryIdentityTest.kt:183 直接使用该符号，删除会破坏现有测试。  
　V015 · K/data/imagegeneration/LocalImageExports.kt:13 LocalImageExports · 0/0/0/0/0/5/0 · \[CONFIRMED\_KEEP\] · T/data/imagegeneration/LocalImageExportsTest.kt:35 直接使用该符号，删除会破坏现有测试。  
　V016 · K/data/imagegeneration/LocalImageLogSummary.kt:6 LocalImageLogSummary · 0/0/0/0/0/3/0 · \[CONFIRMED\_KEEP\] · T/data/imagegeneration/LocalImageLogSummaryTest.kt:22 直接使用该符号，删除会破坏现有测试。  
　V017 · K/data/imagegeneration/LocalPromptLibrary.kt:16 LocalPromptLibraryStore · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 18–34 使用 AtomicFile、读取 schema 1、授权写入与内置词库。持久化与序列化保护。  
　V018 · K/design/theme/KiyoriPressable.kt:269 KiyoriSeparatedFeedbackTarget · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 266–270 定义可复用触控与视觉反馈分离 API，公开 Compose 签名。  
　V019 · K/design/theme/KiyoriSettingsIconColors.kt:13–17 resolveSettingsIconColors · 0/0/0/0/0/0/1 · \[CONFIRMED\_SAFE\_DELETE\] · 仅文档提到旧名，保留 8 行 resolveKiyoriSettingsIconColors。D1，只删此声明和附属注解，无测试需删。  
　V020 · K/feature/chat/components/ChatArea.kt:1871 CompactMessageActionMenuItem · 0/0/0/0/0/2/0 · \[CONFIRMED\_KEEP\] · T/feature/chat/components/ChatOverlayLayoutTest.kt:53 直接使用该符号，删除会破坏现有测试。  
　V021 · K/feature/chat/components/ChatStatisticsLedgerComponents.kt:80–104 StatisticsCompactRow · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　V022 · K/feature/chat/components/engine/EngineActivityPanel.kt:53 EngineActivityPanel · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 50–55 公开 EngineActivitySnapshot 面板与审批提示合同。 docs/TODO/unified\_accounts\_and\_engines/index.md:470。  
　V023 · K/feature/chat/details/WorkspaceComponents.kt:122–144 WorkspaceHeading · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　V024 · K/feature/chat/details/WorkspaceComponents.kt:201–275 WorkspaceMetricTile · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　V025 · K/feature/chat/details/WorkspaceComponents.kt:277–351 WorkspaceDisclosureCard · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　V026 · K/feature/chat/details/WorkspaceComponents.kt:559–580 WorkspaceFilters · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　V027 · K/feature/chat/details/WorkspaceComponents.kt:706–778 WorkspaceRow · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　V028 · K/feature/settings/screens/ContextSummarySettingsScreen.kt:968–1022 ChatRequestLimitSection · 0/0/0/0/0/0/2 · \[CONFIRMED\_SAFE\_DELETE\] · 01\_agent\_settings\_redesign.md:220,445 记录迁移，保留 ApiPreferences。D1，只删此声明和附属注解，无测试需删。  
　V029 · K/feature/settings/screens/ContextSummarySettingsScreen.kt:1024–1075 SubagentEngineSettingsEntrySection · 0/0/0/0/0/0/2 · \[CONFIRMED\_SAFE\_DELETE\] · 01\_agent\_settings\_redesign.md:289,445 明示去旧入口，保留导航目的地。D1，只删此声明和附属注解，无测试需删。

## 静态终审与保护证据 · 2

V030 · K/feature/settings/screens/TokenUsageStatisticsComponents.kt:87–136 UsageSegmentedBar · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　V031 · K/feature/toolbox/ToolboxPage.kt:935–951 ToolboxMenuAction · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　V032 · K/integration/ai/KiyoriBangumiAccountSection.kt:60 KiyoriBangumiAccountSummaryCard · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 59 的 KDoc 明示兼容入口，60–61 单卡投影。  
　V033 · K/integration/ai/KiyoriGitHubAccountSection.kt:73 KiyoriGitHubAccountSummaryCard · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 72 的 KDoc 明示兼容入口，73–74 单卡投影。  
　V034 · K/integration/ai/accounts/UsagePresentation.kt:72 UsagePresentationBuilder · 0/0/0/0/0/2/3 · \[CONFIRMED\_KEEP\] · T/integration/ai/engines/ModelDirectoryIdentityTest.kt:242 直接使用该符号，删除会破坏现有测试。  
　V035 · K/integration/ai/engines/ModelDirectory.kt:71 ModelDirectoryBuilder · 0/0/0/0/0/11/2 · \[CONFIRMED\_KEEP\] · T/integration/ai/accounts/AntigravityIntegrationTest.kt:62 直接使用该符号，删除会破坏现有测试。  
　V036 · K/platform/browser/KiyoriBrowserNavigationPolicy.kt:6 KiyoriBrowserNavigationPolicy · 0/0/0/0/0/7/0 · \[CONFIRMED\_KEEP\] · T/platform/browser/KiyoriBrowserNavigationPolicyTest.kt:9 直接使用该符号，删除会破坏现有测试。  
　V037 · K/platform/engines/dsh/DshGatewayTransport.kt:12 DshMuxSubscribeFrame · 0/0/0/0/0/2/1 · \[CONFIRMED\_KEEP\] · T/integration/ai/engines/RuntimeArchitectureAndWiringTest.kt:216 直接使用该符号，删除会破坏现有测试。  
　V038 · K/platform/engines/market/ExternalEcosystemMarkets.kt:13 MarketEcosystem · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 13–17 公开 KIYORI/CODEX/DSH 枚举，保留原 JVM 类型与常量。  
　V039 · K/platform/engines/market/ExternalEcosystemMarkets.kt:79 CodexPluginMarketClient · 0/0/0/0/0/4/2 · \[CONFIRMED\_KEEP\] · T/platform/engines/market/ExternalEcosystemMarketsTest.kt:130 直接使用该符号，删除会破坏现有测试。  
　V040 · K/platform/engines/market/ExternalEcosystemMarkets.kt:234 DshPublicMarketClient · 0/0/0/0/0/1/2 · \[CONFIRMED\_KEEP\] · T/platform/engines/market/ExternalEcosystemMarketsTest.kt:165 直接使用该符号，删除会破坏现有测试。  
　V041 · K/platform/files/KiyoriFilePickerRequests.kt:6 KiyoriFilePickerRequests · 0/0/0/0/0/7/0 · \[CONFIRMED\_KEEP\] · T/platform/files/KiyoriFilePickerRequestsTest.kt:8 直接使用该符号，删除会破坏现有测试。  
　V042 · K/platform/util/stream/StreamOperators.kt:492–493 TakeCompletedException · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · 只移除这一独立私有异常，不动 NoValue、TimeoutException 或 splitByString。D1，只删此声明和附属注解，无测试需删。  
　V043 · K/runtime/engines/acp/AcpEngineAdapter.kt:67 AcpEngineAdapter · 0/0/0/0/0/2/9 · \[CONFIRMED\_KEEP\] · T/runtime/engines/acp/AcpTranscriptTest.kt:189 直接使用该符号，删除会破坏现有测试。  
　V044 · K/runtime/engines/dsh/DshProtocolProfile.kt:45 DshConnectionEpochGuard · 0/0/0/0/0/1/0 · \[CONFIRMED\_KEEP\] · T/runtime/engines/dsh/DshProtocolProfileTest.kt:70 直接使用该符号，删除会破坏现有测试。  
　V045 · K/runtime/engines/dsh/DshProtocolProfile.kt:64 DshProtocolProfile · 0/0/0/0/0/5/3 · \[CONFIRMED\_KEEP\] · T/runtime/engines/dsh/DshProtocolProfileTest.kt:24 直接使用该符号，删除会破坏现有测试。  
　V046 · K/runtime/tools/system/BundledApkIdentity.kt:7 BundledApkIdentity · 0/0/0/0/0/6/0 · \[CONFIRMED\_KEEP\] · T/runtime/tools/system/BundledApkIdentityTest.kt:20 直接使用该符号，删除会破坏现有测试。  
　V047 · K/ui/common/markdown/CanvasMarkdownNodeRenderer.kt:72–112 drawOnlyWhenVisible · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · 含 72 起专属 KDoc，不碰其余 Markdown 渲染。D1，只删此声明和附属注解，无测试需删。  
　V048 · K/ui/components/KiyoriBottomBar.kt:280 KiyoriActionBarAction · 0/0/0/0/0/2/0 · \[CONFIRMED\_KEEP\] · 源码测试直接要求 FileManagerChrome 使用此 action。是约束引用，不能把字符串断言说成生产调用，另复核测试与实现偏差。 T/feature/files/FileManagerDateAndHapticsTest.kt:137。  
　V049 · K/ui/components/KiyoriDshControls.kt:456 KiyoriFloatingTopBar · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 453–457 顶栏公开复用 API，保留原签名。 .agents/project-memory/2026-12-25-test-parallelism-and-dsh-controls-kit.md:11。  
　V050 · K/ui/components/KiyoriDshControls.kt:533 KiyoriSectionHeader · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 530–534 外置分组标题公开 API，保留原签名。 .agents/project-memory/2026-12-25-test-parallelism-and-dsh-controls-kit.md:11。  
　V051 · K/ui/components/KiyoriDshLayoutKit.kt:1347 KiyoriBentoMetricTile · 0/0/0/0/0/1/2 · \[CONFIRMED\_KEEP\] · T/ui/components/KiyoriDshLayoutKitTest.kt:410 直接使用该符号，删除会破坏现有测试。  
　V052 · K/ui/components/KiyoriModalSideDrawer.kt:435–437 rememberSeparatingVerticalFoldLeftPx · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · 保留 rememberSeparatingVerticalFoldBoundsPx。D1，只删此声明和附属注解，无测试需删。  
　V053 · K/ui/engines/RuntimeModelSheet.kt:174–229 RuntimeContextSummaryBar · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D1，只删此声明和附属注解，无测试需删。  
　V054 · K/feature/chat/components/part/ToolResultDisplay.kt:156–285 ToolResultDetailDialog · 1/0/0/3/0/0/2 · \[CONFIRMED\_SAFE\_DELETE\] · ToolExecutionInspectorDrawer.kt:84 明示替代。这里只做 UI 的 JSON 展示，不含持久化模型。apps/web-chat 下 ToolResultDisplay.tsx:129、DialogComponents.tsx:180 保留。D1，只删此声明和附属注解，无测试需删。  
　V055 · K/feature/settings/screens/ChatHistorySettingsScreen.kt:2083–2117 SectionHeader · 32/0/0/0/1/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · 文件私有。inherited-runtime-symbols.txt:3346 为 settings.components，当前为 settings.screens，异文件同名均不动。D1，只删此声明和附属注解，无测试需删。  
　  
　3.4 资源和资产  
　  
　原号 · 精确定位 · 外部行数 · 终审 · 依据与动作  
　  
　V056 · apps/android/src/main/res/drawable-nodpi/ic\_kiyori\_settings\_header\_top\_refresh.png · 0/0/0/0/0/0/3 · \[CONFIRMED\_SAFE\_DELETE\] · D2，整份 PNG（6598 B）。docs/TODO/icon\_color\_refinement/icon\_inventory.csv:4241 是旧盘点。KiyoriSettingsHomePage.kt:558 用 scan。无同步测试删除。  
　V057 · apps/android/src/main/res/drawable-nodpi/ic\_kiyori\_settings\_header\_top\_search.png · 0/0/0/0/0/0/3 · \[CONFIRMED\_SAFE\_DELETE\] · D2，整份 PNG（6331 B）。docs/TODO/icon\_color\_refinement/icon\_inventory.csv:4242 是旧盘点。KiyoriSettingsHomePage.kt:558 用 scan。无同步测试删除。  
　V058 · apps/android/src/main/assets/desktop.apk · 0/0/0/0/0/1/0 · \[CONFIRMED\_KEEP\] · ci/test/test\_android\_export.py:71 创建同名 APK 夹具。测试自己构造文件，不能证明真实包已加载。固定二进制发布输入，保留配对身份。  
　V059 · apps/android/src/main/assets/desktop\_version.txt · 0/0/0/0/0/2/0 · \[CONFIRMED\_KEEP\] · ci/test/test\_formal\_readiness.py:61、ci/test/test\_android\_export.py:72 使用同路径及文件名，保留与 APK 配对的版本输入。  
　V060 · apps/android/src/main/assets/dragonbones/models/.keep · 0/0/0/0/0/0/7 · \[CONFIRMED\_KEEP\] · libraries/dragonbones/README.md:17,28–30 定义模型放置目录与 android\_asset URL。零字节占位维持该目录。  
　V061 · apps/android/src/main/assets/web/echarts\_template.html · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 模板 21、27 有独立页面初始化。K/integration/http/WebChatHttpBridge.kt:2855–2874 可按传入 assetPath 打开资产。无直接名称命中，按动态模板入口保留，不声称观察到该路径调用。  
　  
　3.5 构建、宿主工具与脚本  
　  
　原号 · 精确定位 · 外部行数 · 终审 · 依据与动作  
　  
　V062 · ci/script/build\_ffmpegkit\_native\_closure.py:1040 · 0/0/0/0/0/2/4 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/dev-core/BUILDING.md:376。  
　V063 · ci/script/build\_player\_native\_closure.py:1419 · 0/0/0/0/0/2/6 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/kiyori\_architecture\_refactor/24\_repository\_layout\_and\_cleanup.md:137。  
　V064 · ci/script/check\_android\_r8.py:224 · 0/0/0/0/0/1/3 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/ai\_interrupted\_turn\_recovery/index.md:244。  
　V065 · ci/script/check\_ubuntu\_apk\_packaging.py:182 · 0/0/0/0/0/2/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。测试/CI 引用 ci/test/test\_ubuntu\_apk\_packaging.py:13。  
　V066 · ci/script/check\_ubuntu\_install\_contract.py:268 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/kiyori\_ubuntu\_26\_rootfs\_upgrade/index.md:286。  
　V067 · tools/adb/execute\_js.bat:1 · 0/0/0/0/0/0/57 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。操作或历史记录 docs/SCRIPT\_DEV\_GUIDE.md:166。  
　V068 · tools/adb/execute\_js.sh:1 · 0/0/0/0/0/0/38 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。操作或历史记录 docs/SCRIPT\_DEV\_GUIDE.md:168。  
　V069 · tools/adb/run\_sandbox\_script.bat:1 · 0/0/0/0/0/0/25 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。操作或历史记录 docs/SCRIPT\_DEV\_GUIDE.md:175。

## 静态终审与保护证据 · 3

V070 · tools/adb/run\_sandbox\_script.sh:1 · 0/0/0/0/0/0/20 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。操作或历史记录 docs/SCRIPT\_DEV\_GUIDE.md:177。  
　V071 · tools/android/prune\_android\_history.ps1:1 · 0/0/0/0/0/1/2 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。测试/CI 引用 ci/test/test\_android\_history.py:11。  
　V072 · tools/android/test/codex/smoke\_local\_app\_server.py:191 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/unified\_accounts\_and\_engines/index.md:392。  
　V073 · tools/anima/build\_harem\_android\_assets.py:149 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:431。  
　V074 · tools/anima/build\_harem\_extra\_steps\_manifest.py:48 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/anima/README.md:17。  
　V075 · tools/anima/export\_adapter\_onnx.py:154 · 0/0/0/0/0/0/3 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/anima\_local\_generation/index.md:3346。  
　V076 · tools/anima/export\_qwen\_onnx.py:155 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/anima/README.md:718。  
　V077 · tools/anima/native\_attention\_verification.py:119 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/anima/README.md:670。  
　V078 · tools/anima/native\_dit\_verification.py:104 · 0/0/0/0/0/0/3 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/anima\_local\_generation/index.md:2911。  
　V079 · tools/anima/native\_engine\_verification.py:52 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/anima\_local\_generation/index.md:3005。  
　V080 · tools/anima/native\_flow\_verification.py:113 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/anima/README.md:572。  
　V081 · tools/anima/native\_runtime\_verification.py:121 · 0/0/0/0/0/0/5 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/anima\_local\_generation/index.md:1772。  
　V082 · tools/anima/verify\_cpu\_pipeline.py:114 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/anima/README.md:794。  
　V083 · tools/anima/verify\_execute\_probe.py:115 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/anima\_local\_generation/index.md:3878。  
　V084 · tools/anima/verify\_generation\_package.py:88 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/anima\_local\_generation/index.md:3379。  
　V085 · tools/anima/verify\_harem\_dla.py:64 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:925。  
　V086 · tools/anima/verify\_harem\_generation\_pipeline.py:232 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:589。  
　V087 · tools/anima/verify\_harem\_graph\_metadata.py:136 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:588。  
　V088 · tools/anima/verify\_harem\_high\_resolution.py:168 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V089 · tools/anima/verify\_harem\_host.py:161 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:845。  
　V090 · tools/anima/verify\_harem\_modulations.py:99 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:880。  
　V091 · tools/anima/verify\_harem\_sampling.py:154 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:813。  
　V092 · tools/anima/verify\_harem\_text\_encoder.py:165 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:703。  
　V093 · tools/anima/verify\_harem\_text\_mnn.py:226 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:654。  
　V094 · tools/anima/verify\_harem\_text\_weights.py:123 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:680。  
　V095 · tools/anima/verify\_harem\_tiled\_decode.py:109 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V096 · tools/anima/verify\_harem\_vae\_pipeline.py:135 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:782。  
　V097 · tools/anima/verify\_host\_optimization.py:51 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:908。  
　V098 · tools/anima/verify\_mnn\_adapter.py:146 · 0/0/0/0/0/0/3 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/anima\_local\_generation/index.md:3364。  
　V099 · tools/anima/verify\_mnn\_qwen.py:154 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/anima/README.md:719。  
　V100 · tools/anima/verify\_mnn\_vae.py:170 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/anima\_local\_generation/index.md:3270。  
　V101 · tools/anima/verify\_neuron\_compiled\_source.py:102 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_local\_generation.md:616。  
　V102 · tools/anima/verify\_onnx\_exact\_nearest.py:65 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/anima/README.md:692。  
　V103 · tools/anima/verify\_text\_storage.py:210 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/anima/README.md:106。  
　V104 · tools/anima/verify\_upstream\_dit.py:106 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/anima/README.md:282。  
　V105 · tools/browser/console.fixture.mjs:1 · 0/0/0/0/0/1/0 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。测试/CI 引用 T/feature/browser/BrowserConsoleScriptTest.kt:38。  
　V106 · tools/browser/text\_selection.fixture.mjs:1 · 0/0/0/0/0/1/0 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。测试/CI 引用 T/runtime/browser/browser/BrowserTextSelectionTest.kt:16。  
　V107 · tools/browser/translation\_document.fixture.mjs:1 · 0/0/0/0/0/1/0 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。测试/CI 引用 T/feature/browser/BrowserTranslationDocumentTest.kt:11。  
　V108 · tools/browser/viewport\_override.fixture.mjs:1 · 0/0/0/0/0/2/1 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。测试/CI 引用 T/runtime/browser/browser/BrowserDisplaySettingsPolicyTest.kt:42。  
　V109 · tools/compose\_dsl/dump\_current\_compose\_dsl\_ui.bat:1 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。操作或历史记录 tools/compose\_dsl/COMPOSE\_DSL\_DEBUG\_README.md:5。  
　V110 · tools/compose\_dsl/host\_runtime\_support.mjs:1 · 0/0/0/0/0/2/2 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。测试/CI 引用 ci/test/test\_pr\_check.py:30。  
　V111 · tools/design/color\_inventory.py:108 · 0/0/0/0/0/4/7 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/icon\_color\_refinement/index.md:87。  
　V112 · tools/environment/repository\_inventory.py:87 · 0/0/0/0/0/2/4 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。测试/CI 引用 ci/test/test\_repository\_inventory.py:10。  
　V113 · tools/environment/sync\_submodule\_symlinks.py:327 · 0/0/0/0/0/0/3 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/dev-core/BUILDING.md:195。  
　V114 · tools/example\_packages/bilibili\_toolkit.live.mjs:1 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。操作或历史记录 docs/TODO/bilibili\_toolkit/index.md:401。  
　V115 · tools/example\_packages/browser\_extension\_runtime.fixture.mjs:1 · 0/0/0/0/0/2/1 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。测试/CI 引用 T/runtime/browser/extension/BrowserExtensionBootstrapTest.kt:21。  
　V116 · tools/example\_packages/code\_runner\_pty\_fixture.py:1 · 0/0/0/0/0/1/0 · \[CONFIRMED\_KEEP\] · PTY 夹具，测试进程按路径启动。测试/CI 引用 tools/example\_packages/code\_runner\_python.test.mjs:12。  
　V117 · tools/example\_packages/railway.live.mjs:1 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。操作或历史记录 docs/doc-src/contracts/extensions\_workspace.md:173。

## 静态终审与保护证据 · 4

V118 · tools/example\_packages/railway\_test\_support.mjs:1 · 0/0/0/0/0/1/0 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。测试/CI 引用 tools/example\_packages/railway.test.mjs:3。  
　V119 · tools/example\_packages/windows\_agent\_fixture.mjs:1 · 0/0/0/0/0/1/0 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。测试/CI 引用 tools/example\_packages/windows\_control.test.mjs:11。  
　V120 · tools/ffmpegkit\_native\_build/run\_host\_openh264\_sanitizer\_matrix.sh:1 · 0/0/0/0/0/1/1 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。测试/CI 引用 ci/test/test\_android\_dependencies.py:1174。  
　V121 · tools/ffmpegkit\_native\_build/run\_host\_scheduler\_sanitizer.sh:1 · 0/0/0/0/0/0/4 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。操作或历史记录 docs/TODO/kiyori\_architecture\_refactor/25\_repository\_naming\_and\_cleanup.md:168。  
　V122 · tools/github/commit\_ai.py:344 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V123 · tools/legado\_md3/vendor\_library.py:121 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V124 · tools/local\_image\_generation/native/build\_flexible\_probe.py:118 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V125 · tools/local\_image\_generation/native/verify\_context\_policy.py:59 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V126 · tools/local\_image\_generation/native/verify\_flexible\_chain\_device.py:248 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/anima\_local\_generation/index.md:415。  
　V127 · tools/local\_image\_generation/native/verify\_flexible\_engine.py:83 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V128 · tools/local\_image\_generation/native/verify\_flexible\_hmx\_client.py:69 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V129 · tools/local\_image\_generation/native/verify\_flexible\_text.py:48 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V130 · tools/local\_image\_generation/qnn/build\_graphs.py:74 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/local\_image\_generation/README.md:184。  
　V131 · tools/local\_image\_generation/qnn/compile\_attention\_probe.py:150 · 0/0/0/0/0/0/2 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_qnn\_flexible\_canvas.md:443。  
　V132 · tools/local\_image\_generation/qnn/export\_attention\_probe.py:133 · 0/0/0/0/0/0/3 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_qnn\_flexible\_canvas.md:442。  
　V133 · tools/local\_image\_generation/qnn/export\_flexible\_text\_reference.py:44 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V134 · tools/local\_image\_generation/qnn/vae\_spatial\_reference.py:8,28,41 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 分段参考实现，保留 decode\_spatial\_reference。操作或历史记录 tools/local\_image\_generation/README.md:223。  
　V135 · tools/local\_image\_generation/qnn/verify\_explicit\_fp16.py:102 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/local\_image\_generation/README.md:158。  
　V136 · tools/local\_image\_generation/qnn/verify\_flexible\_block.py:115 · 0/0/0/0/0/0/3 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/doc-src/architecture/anima\_qnn\_flexible\_canvas.md:442。  
　V137 · tools/local\_image\_generation/qnn/verify\_flexible\_text\_accumulation.py:131 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V138 · tools/local\_image\_generation/qnn/verify\_fp16.py:98 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/local\_image\_generation/README.md:156。  
　V139 · tools/local\_image\_generation/qnn/verify\_outer.py:49 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/local\_image\_generation/README.md:137。  
　V140 · tools/localization/add\_string.py:116 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V141 · tools/localization/check\_strings.py:187 · 0/0/0/0/0/1/3 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。测试/CI 引用 ci/test/test\_pr\_check.py:57。  
　V142 · tools/localization/count\_ui\_strings.py:399 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 独立 \_\_main\_\_ 命令入口，零外部调用也保留。  
　V143 · tools/localization/search\_string.py:89 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/README.md:41。  
　V144 · tools/realsr\_runtime/generate\_catalog.py:53 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 tools/realsr\_runtime/README.md:15。  
　V145 · tools/search\_packages/live\_verify.mjs:1 · 0/0/0/0/0/0/1 · \[CONFIRMED\_KEEP\] · 模块或诊断脚本入口。操作或历史记录 tools/README.md:30。  
　V146 · tools/shell\_identity\_launcher/push\_android.bat:43,93 · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · 手动设备部署和 app\_process 启动入口，未执行。  
　V147 · tools/shower/build\_server.bat:1 · 0/0/0/0/0/2/7 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。测试/CI 引用 ci/test/test\_shower\_build\_server.py:12。  
　V148 · tools/shower/kill\_shower\_server.bat:1 · 0/0/0/0/0/1/0 · \[CONFIRMED\_KEEP\] · 独立命令或夹具入口。测试/CI 引用 ci/test/test\_android\_coexistence.py:56。  
　V149 · tools/webtoapp/configure\_build.py:189 · 0/0/0/0/0/0/3 · \[CONFIRMED\_KEEP\] · 有独立 \_\_main\_\_ 入口。操作或历史记录 docs/TODO/webtoapp\_integration/01\_kiyori\_refactor\_analysis.md:653。  
　  
　3.6 本机空叶及最后两项  
　  
　原号 · 精确定位 · 外部行数 · 终审 · 依据与动作  
　  
　V150 · apps/android/src/flutterFoundation/java/com/kiyori/embedding · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V151 · apps/android/src/main/java/com/ai/assistance/operit/core/tools/javascript · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。bilibili\_host\_runtime\_support.mjs:79 在 libraries/quickjs，保留。  
　V152 · apps/android/src/main/java/com/ai/assistance/operit/ui/features/chat/components/lazy · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V153 · apps/android/src/main/java/com/ai/assistance/operit/util/stream · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V154 · apps/android/src/main/java/com/kiyori/app/ai/engines · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V155 · apps/android/src/main/java/com/kiyori/app/ai/weather · 0/0/0/0/3/0/4 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。persistence-api-calls.txt:72 等记录的是已失效文件路径，保留历史记录。  
　V156 · apps/android/src/main/java/com/kiyori/platform/accounts/google · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V157 · apps/android/src/main/java/com/kiyori/platform/accounts/web · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V158 · apps/android/src/test/java/com/ai/assistance/operit/core/tools/javascript · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V159 · apps/android/src/test/java/com/ai/assistance/operit/data/mcp · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V160 · apps/android/src/test/java/com/ai/assistance/operit/integrations/http · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V161 · apps/android/src/test/java/com/ai/assistance/operit/util · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V162 · apps/android/src/test/java/com/kiyori/app/ai/engines · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V163 · apps/android/src/test/java/com/kiyori/app/ai/weather · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V164 · apps/android/src/test/java/com/kiyori/feature/chat/util · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V165 · apps/android/src/test/java/com/kiyori/feature/toolbox/screens/anima · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V166 · apps/android/src/test/java/com/kiyori/integration/anima · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V167 · apps/android/src/test/java/com/kiyori/platform/accounts/github · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V168 · apps/android/src/test/java/com/kiyori/platform/accounts/google · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。

## 静态终审与保护证据 · 5

V169 · apps/android/src/test/java/com/kiyori/platform/util/ripgrep · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V170 · apps/android/src/test/java/com/kiyori/ui/markdown · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V171 · apps/antigravity-runtime/src/main/res/drawable · 0/0/0/0/0/0/0 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。  
　V172 · tools/hotbuild · 0/0/0/0/0/0/8 · \[CONFIRMED\_SAFE\_DELETE\] · D3，仅空叶。无跟踪子项、无测试改动。历史 docs/TODO/kiyori\_architecture\_refactor/index.md:482 提及旧子模块，当前 git ls-files --stage 无该 gitlink，禁止碰实际子模块。  
　V173 · test/internal-cuda-add.onnx · 0/0/0/0/0/0/0 · \[CONFIRMED\_KEEP\] · git log -1 -- test/internal-cuda-add.onnx 指向 43b4dbe41。101 字节二进制含图名 internal\_cuda\_add\_test 和 Add。保护独立模型夹具，未找到显式调用或自动发现证据。  
　V174 · K/feature/token/webview/JsScripts.kt:45 · 0/0/0/0/3/0/0 · \[CONFIRMED\_KEEP\] · config/architecture/inherited-runtime-sources.txt:753、inherited-runtime-symbols.txt:3466、inherited-dependency-edges.json:7142。工厂为公开入口，五方法无外部直接命中。只按 P0 移除输出和固定值。

## 审查记录

### P0-LOG · P0 · 网页与模型服务的 17 个输出位置仍可携带自由文本

WebView、模型目录、HTTP 传输与 MCP · 风险 · 重大 · 条件成立 · 成本中 · 回归风险高

**影响对象**　开发者、Agent

**场景**　访问令牌配置网页或发送模型目录请求，查看日志与包诊断。

**操作步骤**　1. 检出报告基线后，对照 Route 4 原号与源码区间。  
　2. 按对应章节的复核方法与负例检查输出。

**当前行为**　WebView 4 处、模型目录 10 处、传输描述 2 处、MCP 1 处。成功响应的前 200 字符被写入日志，错误摘要仍可含服务端消息。单独的头值省略不覆盖这些字段。

**预期行为**　捕获系统、队列、文件及导出内容，合成标记无命中且原始回调和业务请求无变化。

**影响**　网页或服务端输入有机会进入系统和文件诊断。未证实发生真实凭据泄漏。

**证据**　源码 · WebView 4 处、模型目录 10 处、传输描述 2 处、MCP 1 处。成功响应的前 200 字符被写入日志，错误摘要仍可含服务端消息。单独的头值省略不覆盖这些字段。 · 主仓 main · 68fc7760 · 本地静态核对 · apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:148

**位置**　apps/android/src/main/java/com/kiyori/feature/token/webview/WebViewConfig.kt:148-208 · related\_logic  
　apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/ModelListFetcher.kt:426-452 · related\_logic  
　apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt:130-136 · related\_logic  
　apps/android/src/main/java/com/kiyori/runtime/api/chat/llmprovider/AIServiceFactory.kt:240-247 · related\_logic  
　apps/android/src/main/java/com/kiyori/data/mcp/plugins/MCPStarter.kt:279-286 · related\_logic  
　apps/android/src/main/java/com/kiyori/platform/logging/KiyoriLogRedactor.kt:147-159 · related\_logic

**修改建议**　按 L01–L17 改成有界的事件、计数、布尔或状态码。异常仅传类型。

**验收标准**　捕获系统、队列、文件及导出内容，合成标记无命中且原始回调和业务请求无变化。

**未验证**　尚未应用补丁，未执行构建、运行时及设备验收。

### P0-JS · P0 · 脚本和桥接保留独立的数据打印路径

令牌脚本与 JavascriptInterface · 风险 · 重大 · 条件成立 · 成本中 · 回归风险高

**影响对象**　开发者、Agent

**场景**　访问令牌配置网页或发送模型目录请求，查看日志与包诊断。

**操作步骤**　1. 检出报告基线后，对照 Route 4 原号与源码区间。  
　2. 按对应章节的复核方法与负例检查输出。

**当前行为**　12 处脚本数据输出和 3 处桥接原文打印，两个脚本分支包含固定值。未见产品调用或注册。

**预期行为**　合成输入下控制台调用为零，无授权时不执行请求、不写存储。

**影响**　重新接通会使响应、Cookie、标识或 key 进入控制台或应用日志。

**证据**　源码 · 12 处脚本数据输出和 3 处桥接原文打印，两个脚本分支包含固定值。未见产品调用或注册。 · 主仓 main · 68fc7760 · 本地静态核对 · apps/android/src/main/java/com/kiyori/feature/token/webview/DeepseekJsInterface.kt:15

**位置**　apps/android/src/main/java/com/kiyori/feature/token/webview/DeepseekJsInterface.kt:15-55 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt:75-109 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt:167-214 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/token/webview/JsScripts.kt:220-277 · related\_logic

**修改建议**　保留工厂与兼容方法，移除打印、固定值及异常原文传递。

**验收标准**　合成输入下控制台调用为零，无授权时不执行请求、不写存储。

**未验证**　尚未应用补丁，未执行构建、运行时及设备验收。

### B-ARCH · P1 · 四组 478 条直接依赖可以按消费职责隔离

天气、设置、聊天与 app.ai · 优化 · 重大 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、Agent

**场景**　在锁定提交按 m03 审阅依赖门禁并划分实施批次。

**操作步骤**　1. 检出报告基线后，对照 Route 4 原号与源码区间。  
　2. 按对应章节的复核方法与负例检查输出。

**当前行为**　按原编号复核 618 条直接边。主组逐项为 206、95、81、96。主计划净减 551 的组成是改接线 206、精确规则 301、失效登记 44。检查器禁止优先，精确路径优先，没有整层放行的必要。

**预期行为**　四组目标净减 478 且无新边，反向边仍失败，公开契约及唯一状态归属不变。

**影响**　仅添加宽根无法处理禁止祖先，换 owner 还可能留下旧记录。

**证据**　源码 · 按原编号复核 618 条直接边。主组逐项为 206、95、81、96。主计划净减 551 的组成是改接线 206、精确规则 301、失效登记 44。检查器禁止优先，精确路径优先，没有整层放行的必要。 · 主仓 main · 68fc7760 · 本地静态核对 · ci/script/check\_architecture\_boundaries.py:2177

**位置**　ci/script/check\_architecture\_boundaries.py:2177-2249 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/toolbox/weather/data/WeatherRepository.kt:55-75 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/components/AssistantWorkspace.kt:84-93 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:962-981 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/ai/components/AppContent.kt:110-120 · related\_logic

**修改建议**　按 A1–A4 抽共享原语与端口，仅对同域叶符号设定精确方向。

**验收标准**　四组目标净减 478 且无新边，反向边仍失败，公开契约及唯一状态归属不变。

**未验证**　尚未应用补丁，未执行构建、运行时及设备验收。

### B-LOCK · P1 · 44 条旧计数已失效，另有 29 条可隔离的装配与呈现引用

架构台账与正反例 · 优化 · 重大 · 已确认依据 · 成本高 · 回归风险高

**影响对象**　开发者、Agent

**场景**　在锁定提交按 m03 审阅依赖门禁并划分实施批次。

**操作步骤**　1. 检出报告基线后，对照 Route 4 原号与源码区间。  
　2. 按对应章节的复核方法与负例检查输出。

**当前行为**　619–662 中 40 项源仍在但目标未使用，4 项原路径已无。另核实 16 条 IPC 装配和 13 条设计或控件消费。

**预期行为**　计数与目标多重集均一致，预计主计划减 551 条，余 177 条单独核验。

**影响**　整表重采样可能掩盖新增违规和持久化漂移。

**证据**　源码 · 619–662 中 40 项源仍在但目标未使用，4 项原路径已无。另核实 16 条 IPC 装配和 13 条设计或控件消费。 · 主仓 main · 68fc7760 · 本地静态核对 · ci/script/check\_architecture\_boundaries.py:2240

**位置**　ci/script/check\_architecture\_boundaries.py:2240-2253 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/ai/accounts/AntigravityAccountOwner.kt:20-26 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/ai/engines/RuntimeSandboxStorageRepository.kt:7-13 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:11-19 · related\_logic

**修改建议**　先逐键注销，再审 A5i 和 A5u。保留 111 条其余直接边和 66 条其他合同的独立验收。

**验收标准**　计数与目标多重集均一致，预计主计划减 551 条，余 177 条单独核验。

**未验证**　尚未应用补丁，未执行构建、运行时及设备验收。

### B-DEAD · P2 · 178 项分为 49 项可删与 129 项必留

静态可达性与删除边界 · 优化 · 一般 · 已确认依据 · 成本中 · 回归风险高

**影响对象**　开发者、Agent

**场景**　清理零生产命中候选，检查公开契约、测试和动态入口。

**操作步骤**　1. 检出报告基线后，对照 Route 4 原号与源码区间。  
　2. 按对应章节的复核方法与负例检查输出。

**当前行为**　V 组 45 可删含 20 个声明、2 张资源、23 个空叶。S 组 4 项复核通过。含测试、公开 API、兼容、资产或手动入口的 129 项保留。

**预期行为**　178 个原始编号各出现一次，无白名单对象被删，确认无测试需删除。

**影响**　只数生产引用会误删外部入口，也会把同名 Web 组件、历史盘点误当成 Android 调用。

**证据**　源码 · V 组 45 可删含 20 个声明、2 张资源、23 个空叶。S 组 4 项复核通过。含测试、公开 API、兼容、资产或手动入口的 129 项保留。 · 主仓 main · 68fc7760 · 本地静态核对 · apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolExecutionInspectorDrawer.kt:83

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolExecutionInspectorDrawer.kt:83-86 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/chat/components/part/ToolResultDisplay.kt:156-285 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/ai/KiyoriBangumiAccountSection.kt:59-64 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/ContextSummarySettingsScreen.kt:968-1075 · related\_logic  
　apps/android/src/main/java/com/kiyori/data/imagegeneration/LocalPromptLibrary.kt:16-35 · related\_logic

**修改建议**　严格按 D1–D3 操作，保留名单以外不得扩删。

**验收标准**　178 个原始编号各出现一次，无白名单对象被删，确认无测试需删除。

**未验证**　尚未应用补丁，未执行构建、运行时及设备验收。

## 验证边界与剩余风险

- 仅静态核验，不证明发生泄漏或存在运行调用。
- 预计净减基于原诊断集，未在候选树运行门禁。
- 单元、构建、迁移和设备验证均为 verification\_pending。

## 关联批次

- 20261226-wave0-deadcode-arch-docs
