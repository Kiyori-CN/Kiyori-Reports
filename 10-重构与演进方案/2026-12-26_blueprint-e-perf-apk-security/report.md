# 施工图 E｜全仓性能/ANR/重组、APK 瘦身/16KB/R8 与高危健壮性清债

汇总并细化 Wave 0 专题 B（12 项性能/ANR/重组）与专题 C（APK 空洞、16KB aapt2、重复资源与 Nightly R8），叠加实时核验发现的 proguard-rules.pro 图标通配过宽 Keep、SandboxFileSystemTools 等 Top 崩溃热点与 AndroidManifest.xml 导出组件审计，形成 Batch E1–E3 施工图。

## 观察范围与基线

- 性能与包体分析 · 20261226-blueprint-e-perf-apk-security
- 2026-12-26T15:25:00\+08:00
- Antigravity · Gemini · local
- 68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净
- Wave 0 专题 B（B01–B12）全仓主线程阻塞与 Compose 重组热点（排除施工图 A 负责的专题 A）
- Wave 0 专题 C（C01–C05）APK 体积、ZIP 空洞、16 KB aapt2 与 apps/android/proguard-rules.pro R8 Keep 规则
- 生产源码 Top \!\! / .getOrThrow\(\) / 空 catch 热点与 AndroidManifest.xml 导出组件最小暴露核查

## 未检查的范围

- 施工图 A 已覆盖的 :reader / :nightmare / :webtoapp 启动链路
- 删减离线运行时能力或变更包名/版本号/Schema
- 真机帧率、ANR 压测、实包瘦身与 Release R8 实际构建验收

## 用户与 Agent 场景

- AI 前台服务与 LiquidGlass 运行期开销
- Release R8 与 16 KB 对齐治理
- 核心工具空安全与导出组件最小暴露

## 推荐处理顺序

- E1-PERF
- E2-APK-R8
- E3-ROB-SEC

## 交付边界与施工图索引

施工图 E 完整施工正文保存至 work/20261226-blueprint-e-perf-apk/blueprint.md（UTF-8 SHA-256: 4452d8ed5bc39d891cef68f0d70ff336f67e362d821f189b739560b5158f8787）。按 Batch E1（性能/ANR/重组）→ Batch E2（APK/16KB/R8）→ Batch E3（高危崩溃与 Manifest 安全）推进，所有离线运行时能力严格保留。

## 审查记录

### E1-PERF · P1 · AI 前台服务同步等待、LiquidGlass 多点省电监听与高频组合热点

AIForegroundService、LiquidGlass 与主壳/聊天热路径 · 风险 · 重大 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　用户、开发者

**场景**　启动 AI 前台服务、切换省电模式或高频滑动/流式对话。

**操作步骤**　1. 按 blueprint.md Batch E1 逐项替换同步偏好读取与宽状态订阅  
　2. 补充单进程监听唯一性与微基准回归测试

**当前行为**　复用 20261226-wave0-perf-startup-apk 已核实的 B01–B12 全部 12 项定位，主线程存在同步等待偏好、多控件重复注册省电广播及壳/负一屏/聊天宽状态订阅。

**预期行为**　主线程同步偏好/IO 归零，LiquidGlass 省电监听按进程收敛为唯一观察者，高频状态与列表订阅做窄字段切片。

**影响**　直接降低主线程 ANR 风险、减少滑动与流式聊天帧率抖动，并降低跨进程广播接收器冗余开销。

**证据**　源码 · 聚合 Wave 0 专题 B 共 12 项已验证源码定位。 · 主仓 main · 68fc7760 · 静态核验 · apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:981-1004 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/api/chat/AIForegroundService.kt:1106-1112 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:54-99 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:129-146 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriAppShell.kt:703-728 · cause

**修改建议**　优先修复 B01 与 B08，再顺次治理 B02–B04、B06/B07/B09 与 B10–B12。

**验收标准**　AIForegroundService 主线程同步读取归零  
　LiquidGlass 每进程最多注册 1 个省电监听  
　定向单测与基准回归全通

**未验证**　尚未修改代码，真机 ANR/帧率验证保留 verification\_pending。

### E2-APK-R8 · P1 · APK 空洞、aapt2 16 KiB 同余与 proguard-rules.pro 过宽图标通配 Keep

apps/android 构建打包与 R8 配置 · 风险 · 重大 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者

**场景**　增量 Debug 打包、Android 15\+ 16 KB 设备运行及 Release R8 收缩实验。

**操作步骤**　1. 核查 apps/android/proguard-rules.pro:119-120 的实际反射需求  
　2. 按 Batch E2 推进 aapt2 16 KiB 核验与 Nightly R8 配对实验

**当前行为**　apps/android/proguard-rules.pro:119-120 包含 -keep class androidx.compose.material.icons.filled.\*\* \{ \*; \} 与 outlined.\*\* \{ \*; \}；Wave 0 C01/C03 同步确认 27.5 MB ZIP 空洞与内置 arm64 aapt2 两段 LOAD 不满足 16 KiB 同余。

**预期行为**　打包保持 0 增量空洞与全量 16 KB 对齐；Release R8 实验前收窄过宽 Keep 规则并建立防反射误裁白名单。

**影响**　直接决定 Release 包体积压缩上限及 Android 15\+ 16 KB 页设备兼容性。

**证据**　源码 · 实测发现两条 material.icons 通配 keep 规则，结合 Wave 0 C01/C03 数据汇总。 · 主仓 main · 68fc7760 · 静态核验 · apps/android/proguard-rules.pro:119

**位置**　apps/android/proguard-rules.pro:115-126 · related\_logic  
　apps/android/build.gradle.kts:559-577 · related\_logic  
　tools/android/audit\_android.py:409-424 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/chat/webview/WorkspaceUtils.kt:158-174 · entry  
　apps/android/build.gradle.kts:637-654 · related\_logic

**修改建议**　在不删减任何离线运行时前提下，先根治 aapt2 16 KiB 同余并配对验证收窄图标通配 Keep 规则后的 Release 减包效果。

**验收标准**　arm64 aapt2 不同余 LOAD 段 2→0  
　check\_android\_mode.py --max-gap-bytes 与 16 KB 审计通过  
　Nightly R8 实验形成实测前后包体对比

**未验证**　尚未执行 Nightly R8 实包构建与 16 KB 设备验收。

### E3-ROB-SEC · P2 · 核心生产工具高频 \!\!/.getOrThrow\(\)/空 catch 及导出组件最小暴露核查

runtime 工具链与 AndroidManifest.xml · 风险 · 一般 · 已确认依据 · 成本中 · 回归风险中

**影响对象**　开发者、Agent

**场景**　异常工具入参、语音转写异常及跨应用显式/隐式 Intent 唤醒。

**操作步骤**　1. 按 Batch E3 优先改造 SandboxFileSystemTools 与两个 STT 提供方  
　2. 核验 ReaderHostTtsSettingsActivity 与外部广播接收器的真实调用方与权限约束

**当前行为**　实时扫描 apps/android/src/main/java 确认 Top 热点（SandboxFileSystemTools 29 处 \!\! \+ 10 处 getOrThrow\(\)、JsTools 20 处 \!\!、DeepSeekHarnessAdapter 7 处 getOrThrow\(\)、两个 STT 提供方各 6 处空 catch）；AndroidManifest.xml L323/L628/L684 声明 exported="true"。

**预期行为**　核心工具与引擎适配器消除不安全强解包并保留 CancellationException 透传；仅对确需外部调用的组件保留 exported="true" 并做严格 Intent 校验。

**影响**　降低异常输入或边界状态下的线上 NPE/崩溃及未授权组件暴露面。

**证据**　源码 · 实测扫描生产源码强解包/空捕获与 Manifest exported="true" 声明。 · 主仓 main · 68fc7760 · 静态核验 · apps/android/src/main/AndroidManifest.xml:323

**位置**　apps/android/src/main/AndroidManifest.xml:319-327 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:625-635 · related\_logic  
　apps/android/src/main/java/com/kiyori/runtime/tools/builtin/standard/SandboxFileSystemTools.kt:124-158 · related\_logic  
　apps/android/src/main/java/com/kiyori/runtime/api/speech/DeepgramSttProvider.kt:436-467 · related\_logic  
　apps/android/src/main/java/com/kiyori/runtime/api/speech/OpenAISttProvider.kt:370-490 · related\_logic

**修改建议**　逐模块替换为显式安全分支与脱敏错误返回，并补充边界单测与 Manifest 导出契约守卫。

**验收标准**　Top 热点不安全 \!\!/.getOrThrow\(\)/空 catch 显著下降且保留取消传播  
　Manifest 导出组件清单有明确契约与权限守卫

**未验证**　尚未应用安全与健壮性补丁，未运行回归单测与设备验证。

## 验证边界与剩余风险

- 本批次仅产出施工图，未修改任何源码、构建脚本或 Manifest。
- 所有真机性能、R8 实包减重与外部 Intent 安全验收均保留 verification\_pending。

## 关联批次

- 20261226-wave0-perf-startup-apk
- 20261226-wave0-deadcode-arch-docs
- 20261226-blueprint-a-subprocesses-fusion
