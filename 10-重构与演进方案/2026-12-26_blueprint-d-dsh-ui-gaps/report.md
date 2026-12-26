# 施工图 D｜dsh-Go UI 遗漏全量改造蓝图（与施工图 A 去重）

对 20261226-wave0-dsh-ui-gaps 的 92 项 UI 遗漏完成与施工图 A 的精确去重（排除 A 独占的 15 项），将剩余 77 项按 Wave D1–D4 编排为互斥实施蓝图与自动化契约测试清单。

## 观察范围与基线

- 界面和交互评审 · 20261226-blueprint-d-dsh-ui-gaps
- 2026-12-26T15:25:00\+08:00
- Antigravity · Gemini · local
- 68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净
- 20261226-wave0-dsh-ui-gaps 去重后剩余 77 项 UI 遗漏
- 设计系统底座、主壳底栏、LiquidGlass 预览、独立播放器、悬浮窗、AI 对话、浏览器、文件、设置与工具箱子页

## 未检查的范围

- 施工图 A 已独占覆盖的 15 项子进程启动与跨进程桥接缺口
- 主仓源码修改、真机像素对比与高刷交互验收

## 用户与 Agent 场景

- 280dp 窄屏与 2.0x 大字号
- 跨入口全局主题一致性
- 7 语种本地化与按压焦点反馈

## 推荐处理顺序

- D1-CORE
- D2-OVERLAY
- D3-MAIN-FLOWS
- D4-SUBMODULES

## 去重边界与施工图索引

施工图 D 完整逐项施工表保存至 work/20261226-blueprint-d-ui-gaps/blueprint.md（UTF-8 SHA-256: 54a011b0aa04a1a01c6d2e6fe848da455cc91f1fee8ee3ec7e576a70364329eb）。与施工图 A 明确划分边界：施工图 A 负责 G07-01, N01-01, N01-02, N01-03, N01-04, R01-01, R01-02, R01-03, R02-01, W01-01, W01-02, W01-04, W03-02, W04-01, W06-01；施工图 D 负责其余 77 项，分 Wave D1–D4 串行落地。

## 审查记录

### D1-CORE · P1 · Wave D1 · 设计系统与主壳底座 P1 补齐

design/theme 与 app/shell · 体验 · 重大 · 已确认依据 · 成本高 · 回归风险中

**影响对象**　用户、开发者

**场景**　在 280dp 窄屏、2.0x 大字号、深浅色与多语种环境下操作 design/theme 与 app/shell 页面及弹层。

**操作步骤**　1. 对照 blueprint.md 本波次逐文件清单与目标组件签名  
　2. 分模块修改后运行定向 Compose 契约单测

**当前行为**　去重施工图 A 后，本波次仍有 14 项未对齐 dsh-Go/LiquidGlass/资源化/按压反馈的 UI 缺口，代表项：G01-01\(20 域守卫已命中玻璃设置滑杆，整文件豁免仍会漏检\)；G02-01\(玻璃滑杆沿用原生控件，透明度读数越高底色越浓\)；G02-02\(预览底栏的标称横向占位超过窄屏\)；G02-03\(预览采样与减少透明效果分支不一致\)。

**预期行为**　全量接入 KiyoriDshControls / KiyoriDshLayoutKit / KiyoriPressable 与全局主题包，满足 7 语种、280dp 窄屏、2.0x 大字号与暗色对比度门禁。

**影响**　影响跨页面视觉一致性、窄屏可读性、多语言完整性与触控/键盘反馈统一性。

**证据**　源码 · 聚合 14 条已核实源码定位。 · 主仓 main · 68fc7760 · 静态核验 · apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt

**位置**　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt:22-54 · test  
　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt:56-79 · test  
　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt:82-89 · test  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:49-50 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:724-734 · related\_logic

**修改建议**　按 blueprint.md 中 Wave D1 · 设计系统与主壳底座 顺序实施，与施工图 A 保持零文件重叠，并同步扩展契约测试守卫。

**验收标准**　Wave D1 · 设计系统与主壳底座 对应 14 项缺口全部闭合  
　KiyoriDshControlsTest、KiyoriBottomBarLayoutTest 与 7 语种本地化测试通过

**未验证**　尚未修改生产代码，真机渲染、暗色对比度与高刷手感保持 verification\_pending。

**界面与交互**　页面 · 主壳五槽底栏、LiquidGlass 预览与共享列表行  
　路径 · 软件首页 / 设置 → 界面定制 → 液态玻璃 / 共享设置页  
　原状态 · 主底栏硬编码中文短名且 280dp 窄屏拥挤，LiquidGlass 预览超宽，共享列表与设置行缺少统一按压/焦点反馈。  
　目标状态 · 7 语种资源化底栏短名与窄屏自适应，LiquidGlass 预览响应式不溢出，全量接入 KiyoriPressable。  
　主题 · both

### D2-OVERLAY · P1 · Wave D2 · 独立播放器、悬浮窗与外部入口主题统一

feature/player、feature/floating 与外部入口 · 体验 · 重大 · 已确认依据 · 成本高 · 回归风险中

**影响对象**　用户、开发者

**场景**　在 280dp 窄屏、2.0x 大字号、深浅色与多语种环境下操作 feature/player、feature/floating 与外部入口 页面及弹层。

**操作步骤**　1. 对照 blueprint.md 本波次逐文件清单与目标组件签名  
　2. 分模块修改后运行定向 Compose 契约单测

**当前行为**　去重施工图 A 后，本波次仍有 14 项未对齐 dsh-Go/LiquidGlass/资源化/按压反馈的 UI 缺口，代表项：P01-01\(独立播放器根只继承环境主题\)；P01-02\(小窗按窗口比例主动缩小触摸目标\)；P02-01\(悬浮根缺少明确的默认前景色\)；P02-02\(全屏语音的容器与消息色绕开主题包\)。

**预期行为**　全量接入 KiyoriDshControls / KiyoriDshLayoutKit / KiyoriPressable 与全局主题包，满足 7 语种、280dp 窄屏、2.0x 大字号与暗色对比度门禁。

**影响**　影响跨页面视觉一致性、窄屏可读性、多语言完整性与触控/键盘反馈统一性。

**证据**　源码 · 聚合 14 条已核实源码定位。 · 主仓 main · 68fc7760 · 静态核验 · apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:85-111 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:10-19 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:359-375 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:514-518 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:82-94 · cause

**修改建议**　按 blueprint.md 中 Wave D2 · 播放器、悬浮窗与外部/诊断入口 顺序实施，与施工图 A 保持零文件重叠，并同步扩展契约测试守卫。

**验收标准**　Wave D2 · 播放器、悬浮窗与外部/诊断入口 对应 14 项缺口全部闭合  
　KiyoriDshControlsTest、KiyoriBottomBarLayoutTest 与 7 语种本地化测试通过

**未验证**　尚未修改生产代码，真机渲染、暗色对比度与高刷手感保持 verification\_pending。

**界面与交互**　页面 · 独立播放器、悬浮窗与外部诊断入口  
　路径 · 工具箱/外部打开 → 播放器 / 悬浮聊天与语音 / 崩溃与外部入口  
　原状态 · 独立播放器根未注入全局解析主题，悬浮语音/消息颜色绕开主题包。  
　目标状态 · 全入口共享 KiyoriTheme 与主题包色板及暗色高对比度。  
　主题 · both

### D3-MAIN-FLOWS · P2 · Wave D3 · AI 对话、浏览器、文件与深层设置窄屏及组件对齐

feature/chat、browser、files、settings · 体验 · 一般 · 已确认依据 · 成本高 · 回归风险中

**影响对象**　用户、开发者

**场景**　在 280dp 窄屏、2.0x 大字号、深浅色与多语种环境下操作 feature/chat、browser、files、settings 页面及弹层。

**操作步骤**　1. 对照 blueprint.md 本波次逐文件清单与目标组件签名  
　2. 分模块修改后运行定向 Compose 契约单测

**当前行为**　去重施工图 A 后，本波次仍有 23 项未对齐 dsh-Go/LiquidGlass/资源化/按压反馈的 UI 缺口，代表项：A01-01\(输入与消息采样计划未排除省电和减少透明\)；A01-02\(外部分享选择器叠加两层大边距\)；A01-03\(全屏输入仍自组标题和默认分隔\)；A02-01\(变更页未绑定时两个操作都固定单行\)。

**预期行为**　全量接入 KiyoriDshControls / KiyoriDshLayoutKit / KiyoriPressable 与全局主题包，满足 7 语种、280dp 窄屏、2.0x 大字号与暗色对比度门禁。

**影响**　影响跨页面视觉一致性、窄屏可读性、多语言完整性与触控/键盘反馈统一性。

**证据**　源码 · 聚合 23 条已核实源码定位。 · 主仓 main · 68fc7760 · 静态核验 · apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1132-1168 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1207-1209 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1267-1271 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:3088-3139 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:217-235 · related\_logic

**修改建议**　按 blueprint.md 中 Wave D3 · AI 对话、浏览器、文件管理与深层设置 顺序实施，与施工图 A 保持零文件重叠，并同步扩展契约测试守卫。

**验收标准**　Wave D3 · AI 对话、浏览器、文件管理与深层设置 对应 23 项缺口全部闭合  
　KiyoriDshControlsTest、KiyoriBottomBarLayoutTest 与 7 语种本地化测试通过

**未验证**　尚未修改生产代码，真机渲染、暗色对比度与高刷手感保持 verification\_pending。

**界面与交互**　页面 · AI 对话、浏览器、文件管理与深层设置  
　路径 · AI 首页 / 浏览器 / 文件管理 / 设置深层子页与主题包  
　原状态 · AI 工作区目录操作单行易省略，主题包操作挤在 34dp 缩进行，部分深层弹层未对齐 dsh-Go。  
　目标状态 · 窄屏换行防省略、48dp 触控热区，全部深层弹层对齐 KiyoriDshControls/LayoutKit。  
　主题 · both

### D4-SUBMODULES · P2 · Wave D4 · 工具箱、影音与子模块剩余纯 UI 遗漏收口

feature/toolbox、documents、music 与子模块剩余 UI · 体验 · 一般 · 已确认依据 · 成本高 · 回归风险中

**影响对象**　用户、开发者

**场景**　在 280dp 窄屏、2.0x 大字号、深浅色与多语种环境下操作 feature/toolbox、documents、music 与子模块剩余 UI 页面及弹层。

**操作步骤**　1. 对照 blueprint.md 本波次逐文件清单与目标组件签名  
　2. 分模块修改后运行定向 Compose 契约单测

**当前行为**　去重施工图 A 后，本波次仍有 26 项未对齐 dsh-Go/LiquidGlass/资源化/按压反馈的 UI 缺口，代表项：R02-02\(正文样式四选项未启用已有滚动能力\)；R02-03\(书源分组仍裁为旧 12dp\)；R02-04\(书籍详情的作者与来源紧邻且没有统一热区\)；R02-05\(内容质量筛选仍用三块原生填充输入框\)。

**预期行为**　全量接入 KiyoriDshControls / KiyoriDshLayoutKit / KiyoriPressable 与全局主题包，满足 7 语种、280dp 窄屏、2.0x 大字号与暗色对比度门禁。

**影响**　影响跨页面视觉一致性、窄屏可读性、多语言完整性与触控/键盘反馈统一性。

**证据**　源码 · 聚合 26 条已核实源码定位。 · 主仓 main · 68fc7760 · 静态核验 · libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt

**位置**　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt:57-86 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt:52-76 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt:143-176 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt:975-986 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt:1006-1028 · cause

**修改建议**　按 blueprint.md 中 Wave D4 · 工具箱、文档/音乐/影音、工作流扩展与子模块剩余纯 UI 顺序实施，与施工图 A 保持零文件重叠，并同步扩展契约测试守卫。

**验收标准**　Wave D4 · 工具箱、文档/音乐/影音、工作流扩展与子模块剩余纯 UI 对应 26 项缺口全部闭合  
　KiyoriDshControlsTest、KiyoriBottomBarLayoutTest 与 7 语种本地化测试通过

**未验证**　尚未修改生产代码，真机渲染、暗色对比度与高刷手感保持 verification\_pending。

**界面与交互**　页面 · 工具箱子页、文档/音乐/影音与子模块剩余纯 UI  
　路径 · 工具箱各子页 / 文档 / 音乐 / 影音 / 工作流 / 扩展与子模块剩余纯 UI  
　原状态 · 存在局部手写颜色圆角、旧控件或未接入统一空态/筛选胶囊。  
　目标状态 · 全部收口至 KiyoriDshLayoutKit 与晨雾/液态玻璃 token，并由契约测试锁定零回归。  
　主题 · both

## 验证边界与剩余风险

- 本批次仅输出改造蓝图，未修改任何产品源码。
- 真机视觉观感、LiquidGlass 实时硬件着色器与 TalkBack 朗读保留 verification\_pending。

## 关联批次

- 20261226-wave0-dsh-ui-gaps
- 20261226-blueprint-a-subprocesses-fusion
