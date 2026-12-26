# Route 3 · Kiyori 全仓 UI 遗漏与跨进程玻璃审计

静态审计共 92 条，按 40 个工单分配。主底栏短名、预览宽度、阅读与聊天的玻璃参数、工坊采样层及共享行反馈存在差异。初稿记录 20 域守卫命中玻璃设置 Slider。已补查 RTL、外部入口标签和深层表单，设备观感待验。

## 观察范围与基线

- 界面和交互评审 · 20261226-wave0-dsh-ui-gaps
- 2026-12-26T14:15:00\+08:00
- Codex · gpt-6.3-astra · local
- 68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净
- 主壳、20 域及其三处例外、兼容目录、服务与外部 Activity
- 阅读、应用工坊、图片生成的桥接与适配输入，工具箱各目录及共享设计系统
- 独立 Gradle 模块 :reader、:webtoapp、:nightmare 及 :app 的 :crash、:repair、播放器界面和 :player 服务边界、服务悬浮窗与外部入口。
- KiyoriDshLayoutKit、KiyoriPressable、LiquidGlass 与深层弹窗、BottomSheet、表单。按浅色和深色、280dp、2.0×、RTL、无障碍、硬编码文案核查源码与验收条件。

## 未检查的范围

- 未运行产品构建、测试、模拟器、设备、远端服务或第三方下载内容
- 未改原版内核，未展开 terminal 独立子模块、二进制和运行时生成 UI

## 推荐处理顺序

- G03-01
- G02-02
- R01-01
- W01-01
- P01-01
- N01-01
- G05-01
- A02-01
- S03-01
- P02-02
- G01-01
- G02-01
- G03-02
- R01-02
- W01-02
- W02-01
- W02-02
- P01-02
- A01-01
- A03-01
- B01-01
- T01-01
- T02-01
- T03-02
- F01-01
- G06-01
- W06-01
- G02-03
- G02-04
- G04-01
- G04-02
- R02-01
- R02-02
- R02-04
- R02-05
- R02-06
- R01-03
- W01-03
- W03-01
- W03-02
- W04-01
- W05-01
- N01-02
- N01-03
- P02-01
- P03-01
- P03-03
- G05-02
- A01-02
- A02-02
- A02-03
- A03-02
- B01-02
- B02-01
- B02-02
- D01-01
- D01-02
- D02-01
- V01-01
- V01-02
- S01-01
- S01-02
- S02-01
- S02-02
- S04-01
- T02-02
- T03-01
- T04-01
- T04-02
- T04-03
- X01-01
- X01-02
- X02-01
- F01-02
- G07-01
- B03-01
- B03-02
- S05-01
- D01-03
- W01-04
- N01-04
- G05-03
- B01-03
- G05-04
- R02-03
- P03-02
- A01-03
- A02-04
- T04-04
- X02-02
- P03-04
- R02-07

## 静态判定口径

以 ADR 0010、Kiyori 领域合同、dsh-Go da15c4d81 打磨规范为依据。945 个受守卫约束的已跟踪 Kotlin 文件按原正则逐行复算，唯一命中为 KiyoriLiquidGlassSettingsPage.kt 第 725 行。confirmed 仅确认源码事实。标称尺寸不等于最终热区。

## 适配边界

工坊排除被替换的上游副本。图片生成以 ui\_adaptation.py 和宿主为准。阅读正文固定实色菜单、视频底色、独占滑杆和动态画布按各自契约保留。工单编号取记录 ID 最后一段前的部分。

## 续跑与证据界限

复用初稿 80 条，补充 12 条。按提交对象核对文件及行段摘要，未重跑全仓扫描。原 945 文件与命中数来自初稿。补核仅确认定位、静态分支和标称约束。三路工单按写入路径归属，引用文件可以重叠。

## 跨页对照

共享浮层由 LiquidGlass.kt L92–100、121–148 与 167–175 控制。主底栏 L465–478 传全局配置，预览强制启用，聊天另有独立开关和增量，阅读自行解码，工坊经宿主桥。图片生成已接外观快照，未据此认定各面板效果相同。崩溃与救援保留轻量路径。

## 方向、文案和辅助技术

AndroidManifest.xml L113 声明 supportsRtl。七个配置语种见 locales\_config.xml，强制 RTL 单独检验 N01-04、W01-04、D01-03，不推定已提供 RTL 语种翻译。G05-03 区分命令与选中项。T04-01 保留有据可查的原生字段例外。

## 审查记录

### G01-01 · P1 · 20 域守卫已命中玻璃设置滑杆，整文件豁免仍会漏检

设计系统 · 测试记录 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　开发者

**场景**　开发验证 → 玻璃效果

**操作步骤**　1. 定位 开发验证 → 玻璃效果  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　守卫只查 main 下 20 根的六种紧邻左括号调用，整文件排除三处。玻璃页直接导入 Material3 Slider，第 725 行符合原正则且不在豁免内。

**预期行为**　用 Slider、限定名、换行、别名和 ChatGroupScope.Card 正负夹具验证，玻璃页改后原范围为零，三处仅放行原用途

**影响**　历史绿色记录不能证明当前源码仍满足断言，壳和兼容目录也没有这道检查。

**证据**　源码 · 守卫只查 main 下 20 根的六种紧邻左括号调用，整文件排除三处。玻璃页直接导入 Material3 Slider，第 725 行符合原正则且不在豁免内。 · main 68fc7760d · 只读源码 · KiyoriDshControlsTest.kt L22、KiyoriDshControlsTest.kt L56、KiyoriDshControlsTest.kt L82  
　源码 · 弹窗与表单另有 main 根检查，兼容目录在该根之外。拍题、状态字段与插件渲染器有独立例外。 · main 68fc7760d · 只读源码 · KiyoriDialogAndFieldContractTest.kt L13–24、37–53、65–81

**位置**　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt:22-54 · test  
　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt:56-79 · test  
　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDshControlsTest.kt:82-89 · test  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:49-50 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:724-734 · related\_logic  
　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogAndFieldContractTest.kt:13-24 · test  
　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogAndFieldContractTest.kt:37-53 · test  
　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogAndFieldContractTest.kt:65-81 · test

**修改建议**　保留零回退断言，按符号和调用用途缩小白名单，增补壳层、兼容及独立库分层检查，区分导入别名与领域 Card 类型。

**验收标准**　用 Slider、限定名、换行、别名和 ChatGroupScope.Card 正负夹具验证，玻璃页改后原范围为零，三处仅放行原用途

**未验证**　verification\_pending · 只复算原扫描表达式，未运行 Gradle 测试。

**界面与交互**　页面 · 守卫与豁免  
　路径 · 开发验证 → 玻璃效果  
　原状态 · 守卫只查 main 下 20 根的六种紧邻左括号调用，整文件排除三处。玻璃页直接导入 Material3 Slider，第 725 行符合原正则且不在豁免内。  
　目标状态 · 保留零回退断言，按符号和调用用途缩小白名单，增补壳层、兼容及独立库分层检查，区分导入别名与领域 Card 类型。  
　主题 · unknown

### G02-01 · P1 · 玻璃滑杆沿用原生控件，透明度读数越高底色越浓

设计系统 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　设置 → 界面定制 → 玻璃效果

**操作步骤**　1. 定位 设置 → 界面定制 → 玻璃效果  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　Slider 直接配色。标题写“透明度”，值原样进入 opacityPercent，实时分支用正向 alpha，微霜分支也是正向加偏置并钳位。

**预期行为**　0、42、70 三档断言文案语义及 tint 单调性，四滑杆全部走共享实现

**影响**　增大读数会加浓底色，与字面方向冲突。

**证据**　源码 · Slider 直接配色。标题写“透明度”，值原样进入 opacityPercent，实时分支用正向 alpha，微霜分支也是正向加偏置并钳位。 · main 68fc7760d · 只读源码 · KiyoriLiquidGlassSettingsPage.kt L164、KiyoriLiquidGlassSettingsPage.kt L683、LiquidGlass.kt L175

**位置**　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:164-238 · cause  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:683-735 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:175-185 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:206-210 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:243-266 · related\_logic

**修改建议**　改 KiyoriSlider 并标不透明度或底色强度，保留范围和既有存储值。

**验收标准**　0、42、70 三档断言文案语义及 tint 单调性，四滑杆全部走共享实现

**未验证**　verification\_pending · 尚未执行 0、42、70 三档断言文案语义及 tint 单调性，四滑杆全部走共享实现

**界面与交互**　页面 · 玻璃设置  
　路径 · 设置 → 界面定制 → 玻璃效果  
　原状态 · Slider 直接配色。标题写“透明度”，值原样进入 opacityPercent，实时分支用正向 alpha，微霜分支也是正向加偏置并钳位。  
　目标状态 · 改 KiyoriSlider 并标不透明度或底色强度，保留范围和既有存储值。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 0、42、70 三档断言文案语义及 tint 单调性，四滑杆全部走共享实现  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G02-02 · P1 · 预览底栏的标称横向占位超过窄屏

设计系统 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　玻璃效果 → 拖动预览

**操作步骤**　1. 定位 玻璃效果 → 拖动预览  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　页面左右各 16，预览行左右各 18，间距 10，加号 58，胶囊内边共 16，三槽 64、56、56。按标称尺寸合计 328dp，280dp 差 48dp。

**预期行为**　280、320、360dp 测三槽中心距和图标完整性，拖动不改变槽位

**影响**　紧约束下末槽或图标间距可能被压缩，预览难以代表真实底栏。

**证据**　源码 · 页面左右各 16，预览行左右各 18，间距 10，加号 58，胶囊内边共 16，三槽 64、56、56。按标称尺寸合计 328dp，280dp 差 48dp。 · main 68fc7760d · 只读源码 · KiyoriLiquidGlassSettingsPage.kt L123、KiyoriLiquidGlassSettingsPage.kt L518

**位置**　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:123-138 · cause  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:518-580 · cause

**修改建议**　依实际宽度分配等权槽，按 KiyoriFloatingCapsuleBottomBar 的测量原则保留独立加号。

**验收标准**　280、320、360dp 测三槽中心距和图标完整性，拖动不改变槽位

**未验证**　verification\_pending · 尚未执行 280、320、360dp 测三槽中心距和图标完整性，拖动不改变槽位

**界面与交互**　页面 · 玻璃设置  
　路径 · 玻璃效果 → 拖动预览  
　原状态 · 页面左右各 16，预览行左右各 18，间距 10，加号 58，胶囊内边共 16，三槽 64、56、56。按标称尺寸合计 328dp，280dp 差 48dp。  
　目标状态 · 依实际宽度分配等权槽，按 KiyoriFloatingCapsuleBottomBar 的测量原则保留独立加号。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 280、320、360dp 测三槽中心距和图标完整性，拖动不改变槽位  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G02-03 · P2 · 预览采样与减少透明效果分支不一致

设计系统 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　玻璃效果 → 省电或减少透明效果

**操作步骤**　1. 定位 玻璃效果 → 省电或减少透明效果  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　预览只按 API 创建并挂载采样层。标题与圆键只检查 enabled，减少透明时修饰符原样返回，此分支未进入关闭态背景。

**预期行为**　组合 API 32/33、省电策略开关及减少透明，检查层创建次数与顶栏背景，禁用实时效果仍能辨认

**影响**　可能白做采样，顶栏文字下也可能缺少承托。

**证据**　源码 · 预览只按 API 创建并挂载采样层。标题与圆键只检查 enabled，减少透明时修饰符原样返回，此分支未进入关闭态背景。 · main 68fc7760d · 只读源码 · KiyoriLiquidGlassSettingsPage.kt L135、KiyoriLiquidGlassSettingsPage.kt L339、KiyoriLiquidGlassSettingsPage.kt L393

**位置**　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:135-152 · cause  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:339-353 · cause  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:393-430 · cause  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:465-485 · cause  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:526-538 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:92-99 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:167-175 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemeCustomizationSection.kt:359-392 · related\_logic

**修改建议**　用 rememberShouldRenderRealtimeLiquidGlass 控制采样，分开处理预览强制展示与实际顶栏的实体背景。

**验收标准**　组合 API 32/33、省电策略开关及减少透明，检查层创建次数与顶栏背景，禁用实时效果仍能辨认

**未验证**　verification\_pending · 尚未执行 组合 API 32/33、省电策略开关及减少透明，检查层创建次数与顶栏背景，禁用实时效果仍能辨认

**界面与交互**　页面 · 玻璃设置  
　路径 · 玻璃效果 → 省电或减少透明效果  
　原状态 · 预览只按 API 创建并挂载采样层。标题与圆键只检查 enabled，减少透明时修饰符原样返回，此分支未进入关闭态背景。  
　目标状态 · 用 rememberShouldRenderRealtimeLiquidGlass 控制采样，分开处理预览强制展示与实际顶栏的实体背景。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 组合 API 32/33、省电策略开关及减少透明，检查层创建次数与顶栏背景，禁用实时效果仍能辨认  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G02-04 · P2 · 玻璃预设与双开关缺少明确选择语义

设计系统 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　玻璃效果 → 预设、景深与色散

**操作步骤**　1. 定位 玻璃效果 → 预设、景深与色散  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　预设用 clickable 加 RadioButton 角色，选择仅变色和字重，标签取 labelZh。两等宽卡各放图标、单行省略标题和独立开关。

**预期行为**　切预设只有一个语义选中项，自定义值不误选。280dp 双开关各有可见名称和独立状态

**影响**　小宽度下标题可用空间不足，读屏难区分选择和控制对象。

**证据**　源码 · 预设用 clickable 加 RadioButton 角色，选择仅变色和字重，标签取 labelZh。两等宽卡各放图标、单行省略标题和独立开关。 · main 68fc7760d · 只读源码 · KiyoriLiquidGlassSettingsPage.kt L240、KiyoriLiquidGlassSettingsPage.kt L613、KiyoriLiquidGlassSettingsPage.kt L747

**位置**　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:240-273 · cause  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:613-676 · cause  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:747-780 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:876-902 · related\_logic

**修改建议**　复用 KiyoriCapsuleChip 的 selectable 与 48dp 外槽，窄屏改全宽 KiyoriSettingsSwitchRow，预设按 ID 取资源。

**验收标准**　切预设只有一个语义选中项，自定义值不误选。280dp 双开关各有可见名称和独立状态

**未验证**　verification\_pending · 尚未执行 切预设只有一个语义选中项，自定义值不误选。280dp 双开关各有可见名称和独立状态

**界面与交互**　页面 · 玻璃设置  
　路径 · 玻璃效果 → 预设、景深与色散  
　原状态 · 预设用 clickable 加 RadioButton 角色，选择仅变色和字重，标签取 labelZh。两等宽卡各放图标、单行省略标题和独立开关。  
　目标状态 · 复用 KiyoriCapsuleChip 的 selectable 与 48dp 外槽，窄屏改全宽 KiyoriSettingsSwitchRow，预设按 ID 取资源。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 切预设只有一个语义选中项，自定义值不误选。280dp 双开关各有可见名称和独立状态  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G03-01 · P1 · 五槽主底栏的读屏名走资源，短标题固定中文

主壳 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　软件首页 → 五个主目的地

**操作步骤**　1. 定位 软件首页 → 五个主目的地  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　五个 shortLabel 固定中文，描述走 stringResource。280dp 无侧 inset 时默认槽宽为 \(280−28−10−8\)/5 = 46.8dp，标签单行省略，图标取剩余高度。

**预期行为**　五项在七语种同义，280dp 下槽位互斥且至少 48dp，2× 下逐项可定位并切换

**影响**　其他语言看读可能不一致，大字号下图标和文字争高。46.8 是布局预算，触摸扩展待测。

**证据**　源码 · 五个 shortLabel 固定中文，描述走 stringResource。280dp 无侧 inset 时默认槽宽为 \(280−28−10−8\)/5 = 46.8dp，标签单行省略，图标取剩余高度。 · main 68fc7760d · 只读源码 · KiyoriPrimaryNavigation.kt L57、KiyoriPrimaryNavigation.kt L274、KiyoriBottomBar.kt L309

**位置**　apps/android/src/main/java/com/kiyori/app/shell/KiyoriPrimaryNavigation.kt:57-99 · cause  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriPrimaryNavigation.kt:274-294 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:309-338 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:442-452 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:612-620 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:660-670 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:693-718 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:736-778 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriChromeGeometry.kt:21-25 · related\_logic  
　apps/android/src/main/res/values-en/strings.xml:5970-5974 · related\_logic

**修改建议**　以资源区分短名与全名，紧凑时缩减外边距和间距，按实际测量分配高度并同步 clearance。

**验收标准**　五项在七语种同义，280dp 下槽位互斥且至少 48dp，2× 下逐项可定位并切换

**未验证**　verification\_pending · 尚未执行 五项在七语种同义，280dp 下槽位互斥且至少 48dp，2× 下逐项可定位并切换

**界面与交互**　页面 · 导航与首页  
　路径 · 软件首页 → 五个主目的地  
　原状态 · 五个 shortLabel 固定中文，描述走 stringResource。280dp 无侧 inset 时默认槽宽为 \(280−28−10−8\)/5 = 46.8dp，标签单行省略，图标取剩余高度。  
　目标状态 · 以资源区分短名与全名，紧凑时缩减外边距和间距，按实际测量分配高度并同步 clearance。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 五项在七语种同义，280dp 下槽位互斥且至少 48dp，2× 下逐项可定位并切换  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G03-02 · P1 · 首页模式切换与两枚浮钮将视觉高度作为交互布局

主壳 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　首页 → 搜索或 AI → 天气与窗口

**操作步骤**　1. 定位 首页 → 搜索或 AI → 天气与窗口  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　分段高 38dp 再内缩 3dp，选项填满内部并单行省略。天气高 42dp，窗口 42dp 方形。浅色卡底与分段直写色值。玻璃分支已有内容色。

**预期行为**　测选项上下缘、天气长按及窗口计数，回归首页横滑、隐藏 AI 层与焦点，浅深主题均检查

**影响**　字号变大时标签容易受限，相邻控件的实际命中边界待核。

**证据**　源码 · 分段高 38dp 再内缩 3dp，选项填满内部并单行省略。天气高 42dp，窗口 42dp 方形。浅色卡底与分段直写色值。玻璃分支已有内容色。 · main 68fc7760d · 只读源码 · KiyoriSoftwareHome.kt L467、KiyoriSoftwareHome.kt L636、KiyoriSoftwareHome.kt L700

**位置**　apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:467-472 · cause  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:636-651 · cause  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:700-739 · cause  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:901-939 · cause  
　apps/android/src/main/java/com/kiyori/app/shell/KiyoriSoftwareHome.kt:973-1016 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt:325-342 · related\_logic

**修改建议**　按 KiyoriSegmentedPill 与 KiyoriGlassIconButton 分离视觉和 48dp 触区，用主题中性色保留不透明卡底。

**验收标准**　测选项上下缘、天气长按及窗口计数，回归首页横滑、隐藏 AI 层与焦点，浅深主题均检查

**未验证**　verification\_pending · 尚未执行 测选项上下缘、天气长按及窗口计数，回归首页横滑、隐藏 AI 层与焦点，浅深主题均检查

**界面与交互**　页面 · 导航与首页  
　路径 · 首页 → 搜索或 AI → 天气与窗口  
　原状态 · 分段高 38dp 再内缩 3dp，选项填满内部并单行省略。天气高 42dp，窗口 42dp 方形。浅色卡底与分段直写色值。玻璃分支已有内容色。  
　目标状态 · 按 KiyoriSegmentedPill 与 KiyoriGlassIconButton 分离视觉和 48dp 触区，用主题中性色保留不透明卡底。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 测选项上下缘、天气长按及窗口计数，回归首页横滑、隐藏 AI 层与焦点，浅深主题均检查  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G04-01 · P2 · 快捷项管理器仍用原生开关和普通点击行

主壳 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　负一屏 → 管理快捷工具、设置图标颜色

**操作步骤**　1. 定位 负一屏 → 管理快捷工具、设置图标颜色  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　打开行用 clickable，右侧 Switch，与菜单并列。颜色抽屉已用统一壳，内部仍直接 HorizontalDivider\(\) 并写死中文选项。

**预期行为**　点击开关不打开工具，拖动取消不闪，保存中不重复提交，颜色选中只播一次

**影响**　按压、分隔及翻译随入口变化。

**证据**　源码 · 打开行用 clickable，右侧 Switch，与菜单并列。颜色抽屉已用统一壳，内部仍直接 HorizontalDivider\(\) 并写死中文选项。 · main 68fc7760d · 只读源码 · KiyoriMinusOneQuickToolsPage.kt L226、KiyoriMinusOnePage.kt L479、KiyoriMinusOnePage.kt L581

**位置**　apps/android/src/main/java/com/kiyori/app/shell/KiyoriMinusOneQuickToolsPage.kt:226-249 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt:479-495 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriMinusOnePage.kt:581-605 · cause

**修改建议**　用 kiyoriTactileClickable、KiyoriSwitch、KiyoriListDivider，保留打开、固定、更多三个目标。

**验收标准**　点击开关不打开工具，拖动取消不闪，保存中不重复提交，颜色选中只播一次

**未验证**　verification\_pending · 尚未执行 点击开关不打开工具，拖动取消不闪，保存中不重复提交，颜色选中只播一次

**界面与交互**　页面 · 负一屏与文件入口  
　路径 · 负一屏 → 管理快捷工具、设置图标颜色  
　原状态 · 打开行用 clickable，右侧 Switch，与菜单并列。颜色抽屉已用统一壳，内部仍直接 HorizontalDivider\(\) 并写死中文选项。  
　目标状态 · 用 kiyoriTactileClickable、KiyoriSwitch、KiyoriListDivider，保留打开、固定、更多三个目标。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 点击开关不打开工具，拖动取消不闪，保存中不重复提交，颜色选中只播一次  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G04-02 · P2 · 文件首页分组的显示开关绕开共享控件

主壳 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　文件首页 → 管理条目

**操作步骤**　1. 定位 文件首页 → 管理条目  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　Switch 直接写 hidden 集合，禁用绑定 dragging。附近使用默认分隔，显示描述和移动菜单为中文。

**预期行为**　拖动禁用切换，操作一次只更新对应分组，长路径不挤掉菜单

**影响**　相同置顶管理场景的状态和反馈缺少共同约束。

**证据**　源码 · Switch 直接写 hidden 集合，禁用绑定 dragging。附近使用默认分隔，显示描述和移动菜单为中文。 · main 68fc7760d · 只读源码 · KiyoriFileHomeManager.kt L128、KiyoriFileHomeManager.kt L160

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomeManager.kt:128-148 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileHomeManager.kt:160-167 · cause

**修改建议**　用 KiyoriSwitch 和 KiyoriListDivider，保留拖拽门控、原偏好更新与独立菜单。

**验收标准**　拖动禁用切换，操作一次只更新对应分组，长路径不挤掉菜单

**未验证**　verification\_pending · 尚未执行 拖动禁用切换，操作一次只更新对应分组，长路径不挤掉菜单

**界面与交互**　页面 · 负一屏与文件入口  
　路径 · 文件首页 → 管理条目  
　原状态 · Switch 直接写 hidden 集合，禁用绑定 dragging。附近使用默认分隔，显示描述和移动菜单为中文。  
　目标状态 · 用 KiyoriSwitch 和 KiyoriListDivider，保留拖拽门控、原偏好更新与独立菜单。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 拖动禁用切换，操作一次只更新对应分组，长路径不挤掉菜单  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R01-01 · P1 · 阅读端把宿主 61–70 截为 60

阅读 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　设置玻璃强度 → 进入阅读或接收新外观

**操作步骤**　1. 定位 设置玻璃强度 → 进入阅读或接收新外观  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　主协议范围 0–70，默认 42/18/16/20。阅读 accept 仍按 0–60 和 22/14/20/26 解码。完整快照也会丢高段，旧默认问题仅在缺字段时触发。

**预期行为**　用 0/42/60/61/70、缺字段与乱序修订做跨库对拍，启动和广播得到相同结果

**影响**　同一外观在两个进程得到不同参数。

**证据**　源码 · 主协议范围 0–70，默认 42/18/16/20。阅读 accept 仍按 0–60 和 22/14/20/26 解码。完整快照也会丢高段，旧默认问题仅在缺字段时触发。 · main 68fc7760d · 只读源码 · ReaderDesign.kt L115、ReaderDesign.kt L252、ReaderDesign.kt L288

**位置**　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:115-123 · cause  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:252-264 · cause  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderDesign.kt:288-301 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt:120-153 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:170-178 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriCrossProcessAppearance.kt:271-280 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/KiyoriApplication.kt:194-205 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:164-178 · related\_logic

**修改建议**　保持 Intent 键和 revision 规则，按 ReaderHostAppearance 统一默认值和范围，不反依赖 app。

**验收标准**　用 0/42/60/61/70、缺字段与乱序修订做跨库对拍，启动和广播得到相同结果

**未验证**　verification\_pending · 尚未执行 用 0/42/60/61/70、缺字段与乱序修订做跨库对拍，启动和广播得到相同结果

**界面与交互**　页面 · 外观协议与采样  
　路径 · 设置玻璃强度 → 进入阅读或接收新外观  
　原状态 · 主协议范围 0–70，默认 42/18/16/20。阅读 accept 仍按 0–60 和 22/14/20/26 解码。完整快照也会丢高段，旧默认问题仅在缺字段时触发。  
　目标状态 · 保持 Intent 键和 revision 规则，按 ReaderHostAppearance 统一默认值和范围，不反依赖 app。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 用 0/42/60/61/70、缺字段与乱序修订做跨库对拍，启动和广播得到相同结果  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R01-02 · P1 · 阅读顶栏与悬浮按钮没有使用省电标志

阅读 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　阅读 → 书架、设置及悬浮操作

**操作步骤**　1. 定位 阅读 → 书架、设置及悬浮操作  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　标志已解码。阅读自绘顶栏仅查开关、减少透明、API 与 backdrop，直接 drawBackdrop。设置及首页还按本地条件采样。宿主底栏消费端另有省电检查。

**预期行为**　模拟 API 32/33、运行中省电切换、策略关闭、减少透明，检查采样与绘制计数，退出后无监听残留

**影响**　省电开启时顶栏可继续模糊，底栏即使停止实时绘制仍可能采样。

**证据**　源码 · 标志已解码。阅读自绘顶栏仅查开关、减少透明、API 与 backdrop，直接 drawBackdrop。设置及首页还按本地条件采样。宿主底栏消费端另有省电检查。 · main 68fc7760d · 只读源码 · ReaderDesign.kt L179、KiyoriReaderChrome.kt L30、AppTheme.kt L31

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

**修改建议**　经 ReaderChrome 提供统一实时判定，生产者和消费者同门控，沿用现有微霜或普通按钮样式。

**验收标准**　模拟 API 32/33、运行中省电切换、策略关闭、减少透明，检查采样与绘制计数，退出后无监听残留

**未验证**　verification\_pending · 尚未执行 模拟 API 32/33、运行中省电切换、策略关闭、减少透明，检查采样与绘制计数，退出后无监听残留

**界面与交互**　页面 · 外观协议与采样  
　路径 · 阅读 → 书架、设置及悬浮操作  
　原状态 · 标志已解码。阅读自绘顶栏仅查开关、减少透明、API 与 backdrop，直接 drawBackdrop。设置及首页还按本地条件采样。宿主底栏消费端另有省电检查。  
　目标状态 · 经 ReaderChrome 提供统一实时判定，生产者和消费者同门控，沿用现有微霜或普通按钮样式。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 模拟 API 32/33、运行中省电切换、策略关闭、减少透明，检查采样与绘制计数，退出后无监听残留  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R02-01 · P2 · 正文固定菜单仍挂载通用采样层

阅读 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　阅读正文 → 开关菜单与投屏面板

**操作步骤**　1. 定位 阅读正文 → 开关菜单与投屏面板  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　菜单已通过 fixedReaderChrome 关闭旧玻璃，路由仍创建 menuBackdrop 并在正文挂 layerBackdrop。CastSheetVisuals 也接收该层。

**预期行为**　普通翻页和菜单不采样，投屏面板按需接入，关闭后释放且旧阅读偏好保持

**影响**　无消费者时可能多录制正文，不能直接删除投屏所需源。

**证据**　源码 · 菜单已通过 fixedReaderChrome 关闭旧玻璃，路由仍创建 menuBackdrop 并在正文挂 layerBackdrop。CastSheetVisuals 也接收该层。 · main 68fc7760d · 只读源码 · ReadBookRouteScreen.kt L214、ReadBookRouteScreen.kt L727、ReadBookRouteScreen.kt L829

**位置**　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:214-221 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:727-735 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:829-844 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookRouteScreen.kt:867-875 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBar.kt:91-92 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/ReadBookMenuBar.kt:194-205 · related\_logic  
　docs/doc-src/contracts/legado\_md3\_reading.md:89-96 · contract

**修改建议**　保留实色主菜单，以投屏等实际消费者与效果策略共同决定挂载。

**验收标准**　普通翻页和菜单不采样，投屏面板按需接入，关闭后释放且旧阅读偏好保持

**未验证**　verification\_pending · 尚未执行 普通翻页和菜单不采样，投屏面板按需接入，关闭后释放且旧阅读偏好保持

**界面与交互**　页面 · 正文与管理页  
　路径 · 阅读正文 → 开关菜单与投屏面板  
　原状态 · 菜单已通过 fixedReaderChrome 关闭旧玻璃，路由仍创建 menuBackdrop 并在正文挂 layerBackdrop。CastSheetVisuals 也接收该层。  
　目标状态 · 保留实色主菜单，以投屏等实际消费者与效果策略共同决定挂载。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 普通翻页和菜单不采样，投屏面板按需接入，关闭后释放且旧阅读偏好保持  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R02-02 · P2 · 正文样式四选项未启用已有滚动能力

阅读 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　正文菜单 → 样式

**操作步骤**　1. 定位 正文菜单 → 样式  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　四标题两侧留 16dp，调用未传 scrollable，默认等权，最小高度 32dp、单行省略。

**预期行为**　大字与长译文下选中项自动可见，信息与更多子路由返回恢复原页

**影响**　长译名在 280dp 可能难以区分。

**证据**　源码 · 四标题两侧留 16dp，调用未传 scrollable，默认等权，最小高度 32dp、单行省略。 · main 68fc7760d · 只读源码 · ReadStyleSheet.kt L57、CardTabRow.kt L52、CardTabRow.kt L143

**位置**　libraries/reader/app/src/main/java/io/legado/app/ui/book/read/sheet/ReadStyleSheet.kt:57-86 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt:52-76 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/tabRow/CardTabRow.kt:143-176 · cause

**修改建议**　按实际文字宽度启用 CardTabRow 已有滚动分支，参照 KiyoriFilterStrip 保留 48dp 交互槽。

**验收标准**　大字与长译文下选中项自动可见，信息与更多子路由返回恢复原页

**未验证**　verification\_pending · 尚未执行 大字与长译文下选中项自动可见，信息与更多子路由返回恢复原页

**界面与交互**　页面 · 正文与管理页  
　路径 · 正文菜单 → 样式  
　原状态 · 四标题两侧留 16dp，调用未传 scrollable，默认等权，最小高度 32dp、单行省略。  
　目标状态 · 按实际文字宽度启用 CardTabRow 已有滚动分支，参照 KiyoriFilterStrip 保留 48dp 交互槽。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 大字与长译文下选中项自动可见，信息与更多子路由返回恢复原页  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R02-03 · P3 · 书源分组仍裁为旧 12dp

阅读 · 体验 · 轻微 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　阅读 → 书源管理 → 分组筛选

**操作步骤**　1. 定位 阅读 → 书源管理 → 分组筛选  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　GroupFilterItem 已有 48dp 和 RadioButton 语义，裁形固定 12dp，阅读控制卡令牌为 14dp。

**预期行为**　比较不同角倍率下分组和发现行的轮廓，复测选中与清除

**影响**　嵌入筛选无法随宿主圆角调整。

**证据**　源码 · GroupFilterItem 已有 48dp 和 RadioButton 语义，裁形固定 12dp，阅读控制卡令牌为 14dp。 · main 68fc7760d · 只读源码 · BookSourceScreen.kt L975、BookSourceScreen.kt L1006、ReaderMistChrome.kt L24

**位置**　libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt:975-986 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/source/manage/BookSourceScreen.kt:1006-1028 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/theme/ReaderMistChrome.kt:24-26 · related\_logic

**修改建议**　沿用 ReaderMistDimensions.controlCardRadius 和阅读缩放函数，保持现有单选语义。

**验收标准**　比较不同角倍率下分组和发现行的轮廓，复测选中与清除

**未验证**　verification\_pending · 尚未执行 比较不同角倍率下分组和发现行的轮廓，复测选中与清除

**界面与交互**　页面 · 正文与管理页  
　路径 · 阅读 → 书源管理 → 分组筛选  
　原状态 · GroupFilterItem 已有 48dp 和 RadioButton 语义，裁形固定 12dp，阅读控制卡令牌为 14dp。  
　目标状态 · 沿用 ReaderMistDimensions.controlCardRadius 和阅读缩放函数，保持现有单选语义。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 比较不同角倍率下分组和发现行的轮廓，复测选中与清除  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R02-04 · P2 · 书籍详情的作者与来源紧邻且没有统一热区

阅读 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　书籍详情 → 作者或来源

**操作步骤**　1. 定位 书籍详情 → 作者或来源  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　作者把短按与长按挂在文本上，下面来源 Box 只声明 32dp 最小高度。

**预期行为**　分别点两行交界与长按作者，回调互斥，锁定态不泄露被遮信息

**影响**　相邻文字操作可能竞争隐式扩展区。

**证据**　源码 · 作者把短按与长按挂在文本上，下面来源 Box 只声明 32dp 最小高度。 · main 68fc7760d · 只读源码 · BookInfoHeaderComponents.kt L694

**位置**　libraries/reader/app/src/main/java/io/legado/app/ui/book/info/BookInfoHeaderComponents.kt:694-715 · cause

**修改建议**　保留动态色和私密遮罩，按 KiyoriListRow 的目标间距为两行独立留位，补长按说明。

**验收标准**　分别点两行交界与长按作者，回调互斥，锁定态不泄露被遮信息

**未验证**　verification\_pending · 尚未执行 分别点两行交界与长按作者，回调互斥，锁定态不泄露被遮信息

**界面与交互**　页面 · 正文与管理页  
　路径 · 书籍详情 → 作者或来源  
　原状态 · 作者把短按与长按挂在文本上，下面来源 Box 只声明 32dp 最小高度。  
　目标状态 · 保留动态色和私密遮罩，按 KiyoriListRow 的目标间距为两行独立留位，补长按说明。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 分别点两行交界与长按作者，回调互斥，锁定态不泄露被遮信息  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R02-05 · P2 · 内容质量筛选仍用三块原生填充输入框

阅读 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　阅读 → 搜索 → 内容质量

**操作步骤**　1. 定位 阅读 → 搜索 → 内容质量  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　章节、关键词、跳过字数均为 Material3 TextField，有标签和说明，未采用阅读晨雾字段层级。

**预期行为**　逐项输入后滚动、切换键盘和启动任务，说明与禁用状态完整可达

**影响**　深层表单的容器和焦点反馈与搜索入口分离。

**证据**　源码 · 章节、关键词、跳过字数均为 Material3 TextField，有标签和说明，未采用阅读晨雾字段层级。 · main 68fc7760d · 只读源码 · SearchScreen.kt L33、SearchScreen.kt L868

**位置**　libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt:33-33 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/book/search/SearchScreen.kt:868-903 · cause

**修改建议**　用阅读本地字段封装对齐 KiyoriOutlinedTextField 的形状、颜色与辅助文本，保留 SearchIntent。

**验收标准**　逐项输入后滚动、切换键盘和启动任务，说明与禁用状态完整可达

**未验证**　verification\_pending · 尚未执行 逐项输入后滚动、切换键盘和启动任务，说明与禁用状态完整可达

**界面与交互**　页面 · 正文与管理页  
　路径 · 阅读 → 搜索 → 内容质量  
　原状态 · 章节、关键词、跳过字数均为 Material3 TextField，有标签和说明，未采用阅读晨雾字段层级。  
　目标状态 · 用阅读本地字段封装对齐 KiyoriOutlinedTextField 的形状、颜色与辅助文本，保留 SearchIntent。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 逐项输入后滚动、切换键盘和启动任务，说明与禁用状态完整可达  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R02-06 · P2 · 内部聊天回到底部按钮关闭了最小尺寸约束

阅读 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　阅读内部 AI 会话 → 上翻消息

**操作步骤**　1. 定位 阅读内部 AI 会话 → 上翻消息  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　SmallPlainButton 接受 36dp 外框且关闭 SeriesButton 最小交互尺寸约束，已有资源描述。

**预期行为**　分别验证内部与宿主入口，滚动后单击只触发一次追尾，流式更新不抢焦点

**影响**　内部实现如被使用，图标目标可能偏小。宿主聊天另有入口。

**证据**　源码 · SmallPlainButton 接受 36dp 外框且关闭 SeriesButton 最小交互尺寸约束，已有资源描述。 · main 68fc7760d · 只读源码 · AiChatScreen.kt L449、SmallPlainButton.kt L17

**位置**　libraries/reader/app/src/main/java/io/legado/app/ui/ai/chat/AiChatScreen.kt:449-478 · cause  
　libraries/reader/app/src/main/java/io/legado/app/ui/widget/components/button/series/SmallPlainButton.kt:17-37 · cause

**修改建议**　按 KiyoriGlassIconButton 保留 36dp 视觉与 48dp 外槽，先确认嵌入路由可达性。

**验收标准**　分别验证内部与宿主入口，滚动后单击只触发一次追尾，流式更新不抢焦点

**未验证**　verification\_pending · 尚未执行 分别验证内部与宿主入口，滚动后单击只触发一次追尾，流式更新不抢焦点

**界面与交互**　页面 · 正文与管理页  
　路径 · 阅读内部 AI 会话 → 上翻消息  
　原状态 · SmallPlainButton 接受 36dp 外框且关闭 SeriesButton 最小交互尺寸约束，已有资源描述。  
　目标状态 · 按 KiyoriGlassIconButton 保留 36dp 视觉与 48dp 外槽，先确认嵌入路由可达性。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 分别验证内部与宿主入口，滚动后单击只触发一次追尾，流式更新不抢焦点  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R01-03 · P2 · 旧书源弹层用系统夜间标志选择玻璃色

阅读 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　阅读 → 传统底部窗口

**操作步骤**　1. 定位 阅读 → 传统底部窗口  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　styleLegacySheet 从 resources.uiMode 推导深浅并用默认 mist，Compose 主题按宿主快照解析，传统拉柄高度占位 28dp。

**预期行为**　亮系统深应用和反向各开一次旧窗口，检查背景、拉柄触区与返回

**影响**　强制深色与系统相反时可能异色，需核对窗口 Context 是否已覆盖。

**证据**　源码 · styleLegacySheet 从 resources.uiMode 推导深浅并用默认 mist，Compose 主题按宿主快照解析，传统拉柄高度占位 28dp。 · main 68fc7760d · 只读源码 · KiyoriReaderChrome.kt L30、KiyoriReaderChrome.kt L62、KiyoriReaderChrome.kt L88

**位置**　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:30-45 · cause  
　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:62-85 · cause  
　apps/android/src/main/java/com/kiyori/integration/reading/KiyoriReaderChrome.kt:88-110 · cause  
　libraries/reader/app/src/main/java/io/legado/app/base/BaseBottomSheetDialogFragment.kt:31-36 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt:131-136 · related\_logic  
　libraries/reader/app/src/main/java/io/legado/app/ui/theme/AppTheme.kt:232-234 · related\_logic

**修改建议**　从同一 appearanceResolver 取实际极性与 sheet 角色，保留 BottomSheetBehavior 和脚本接口。

**验收标准**　亮系统深应用和反向各开一次旧窗口，检查背景、拉柄触区与返回

**未验证**　verification\_pending · 尚未执行 亮系统深应用和反向各开一次旧窗口，检查背景、拉柄触区与返回

**界面与交互**　页面 · 传统窗口  
　路径 · 阅读 → 传统底部窗口  
　原状态 · styleLegacySheet 从 resources.uiMode 推导深浅并用默认 mist，Compose 主题按宿主快照解析，传统拉柄高度占位 28dp。  
　目标状态 · 从同一 appearanceResolver 取实际极性与 sheet 角色，保留 BottomSheetBehavior 和脚本接口。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 亮系统深应用和反向各开一次旧窗口，检查背景、拉柄触区与返回  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W01-01 · P1 · 新建项目按钮不在首页的正文采样范围内

应用工坊 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊 → 项目 → 新建项目

**操作步骤**　1. 定位 工坊 → 项目 → 新建项目  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　ExtendedFab 在 Scaffold 独立槽中固定垫底 80dp。FloatingBackdropBox 只包内容和 overlay 内的底栏。该 FAB 取不到这个兄弟层。

**预期行为**　滚动项目页时两者取得同一非空采样源，省电均停止采样，非项目页不显示新建

**影响**　没有其他提供者时只走微霜，滚动时底栏与新建按钮材质分离。

**证据**　源码 · ExtendedFab 在 Scaffold 独立槽中固定垫底 80dp。FloatingBackdropBox 只包内容和 overlay 内的底栏。该 FAB 取不到这个兄弟层。 · main 68fc7760d · 只读源码 · HomeScreen.kt L441、HomeScreen.kt L580、WtaScaffold.kt L68

**位置**　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:441-474 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:580-590 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt:68-113 · cause  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:281-302 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:364-376 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt:501-518 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:172-185 · related\_logic

**修改建议**　把按钮与底栏并置到 WebToAppDesign.FloatingBackdropBox 的 overlay，按实测底栏高度留位，不把消费者录入自身。

**验收标准**　滚动项目页时两者取得同一非空采样源，省电均停止采样，非项目页不显示新建

**未验证**　verification\_pending · 尚未执行 滚动项目页时两者取得同一非空采样源，省电均停止采样，非项目页不显示新建

**界面与交互**　页面 · 首页与宿主桥  
　路径 · 工坊 → 项目 → 新建项目  
　原状态 · ExtendedFab 在 Scaffold 独立槽中固定垫底 80dp。FloatingBackdropBox 只包内容和 overlay 内的底栏。该 FAB 取不到这个兄弟层。  
　目标状态 · 把按钮与底栏并置到 WebToAppDesign.FloatingBackdropBox 的 overlay，按实测底栏高度留位，不把消费者录入自身。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 滚动项目页时两者取得同一非空采样源，省电均停止采样，非项目页不显示新建  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W01-02 · P1 · 工坊首页底部安全区可能消费两次

应用工坊 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊 → 首页 → 三键导航

**操作步骤**　1. 定位 工坊 → 首页 → 三键导航  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　WtaScreen 在内容 Box 应用 Scaffold padding 后传零，未同时消费 inset。内容内宿主胶囊默认又加 navigationBars。

**预期行为**　注入 0/24/48dp 底栏，量胶囊离安全区底边差值恒定，横屏侧栏和 IME 不重复留白

**影响**　若外层 padding 包含底部系统栏会抬高整条底栏，固定 FAB 偏移也随之失配。

**证据**　源码 · WtaScreen 在内容 Box 应用 Scaffold padding 后传零，未同时消费 inset。内容内宿主胶囊默认又加 navigationBars。 · main 68fc7760d · 只读源码 · WtaScaffold.kt L71、HomeScreen.kt L369、HomeScreen.kt L579

**位置**　libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt:71-114 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:369-389 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:579-589 · cause  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:294-302 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:309-329 · related\_logic

**修改建议**　明确 Scaffold 与 overlay 的唯一 inset 所有者，在实加 padding 处消费，区分带 bottomBar 的子页。

**验收标准**　注入 0/24/48dp 底栏，量胶囊离安全区底边差值恒定，横屏侧栏和 IME 不重复留白

**未验证**　verification\_pending · 尚未执行 注入 0/24/48dp 底栏，量胶囊离安全区底边差值恒定，横屏侧栏和 IME 不重复留白

**界面与交互**　页面 · 首页与宿主桥  
　路径 · 工坊 → 首页 → 三键导航  
　原状态 · WtaScreen 在内容 Box 应用 Scaffold padding 后传零，未同时消费 inset。内容内宿主胶囊默认又加 navigationBars。  
　目标状态 · 明确 Scaffold 与 overlay 的唯一 inset 所有者，在实加 padding 处消费，区分带 bottomBar 的子页。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 注入 0/24/48dp 底栏，量胶囊离安全区底边差值恒定，横屏侧栏和 IME 不重复留白  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W01-03 · P2 · 工坊项目操作抽屉四项等宽且单行

应用工坊 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊 → 项目操作

**操作步骤**　1. 定位 工坊 → 项目操作  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　抽屉左右各 20dp，四按钮共用一排，间隔 8dp，文字单行省略。预览、打包、AI 协助及搜索清除说明直写中文。

**预期行为**　七语种验证四项全名与顺序，点击预览、编辑分别保持对应项目，搜索清空后焦点可用

**影响**　280dp 每项最多 54dp，减内边距后仅 42dp，长标题难辨。

**证据**　源码 · 抽屉左右各 20dp，四按钮共用一排，间隔 8dp，文字单行省略。预览、打包、AI 协助及搜索清除说明直写中文。 · main 68fc7760d · 只读源码 · HomeScreen.kt L1991、HomeScreen.kt L2025、HomeScreen.kt L2059

**位置**　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1991-2006 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:2025-2047 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:2059-2078 · cause  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:253-276 · related\_logic

**修改建议**　用 KiyoriActionIconStrip 的分组原则，窄屏两列或列表，标签和搜索说明走模块资源。

**验收标准**　七语种验证四项全名与顺序，点击预览、编辑分别保持对应项目，搜索清空后焦点可用

**未验证**　verification\_pending · 尚未执行 七语种验证四项全名与顺序，点击预览、编辑分别保持对应项目，搜索清空后焦点可用

**界面与交互**　页面 · 首页与宿主桥  
　路径 · 工坊 → 项目操作  
　原状态 · 抽屉左右各 20dp，四按钮共用一排，间隔 8dp，文字单行省略。预览、打包、AI 协助及搜索清除说明直写中文。  
　目标状态 · 用 KiyoriActionIconStrip 的分组原则，窄屏两列或列表，标签和搜索说明走模块资源。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 七语种验证四项全名与顺序，点击预览、编辑分别保持对应项目，搜索清空后焦点可用  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W02-01 · P1 · 构建主操作只获得其他按钮排完后的剩余宽度

应用工坊 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊 → 构建与应用导出 → 目标已安装

**操作步骤**　1. 定位 工坊 → 构建与应用导出 → 目标已安装  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　实色底栏已有导航避让和半 dp 线，AAB 与打开在前，构建或安装为 weight\(1f\) 单行省略。签名摘要与状态按钮含中文。

**预期行为**　已安装与未安装、构建失败、取消中、可安装逐态测量，主操作完整且不可双击

**影响**　重新构建或安装等不同状态可能难以读全。

**证据**　源码 · 实色底栏已有导航避让和半 dp 线，AAB 与打开在前，构建或安装为 weight\(1f\) 单行省略。签名摘要与状态按钮含中文。 · main 68fc7760d · 只读源码 · BuildApkScreen.kt L428、BuildApkScreen.kt L468、BuildApkScreen.kt L623

**位置**　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:428-435 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:468-545 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:623-631 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:750-761 · cause  
　docs/doc-src/contracts/webtoapp\_packaging.md:13-21 · related\_logic

**修改建议**　用 KiyoriPrimaryButton 同规格主行，窄屏将 AAB 和打开移入次行或操作抽屉，签名状态独立资源化。

**验收标准**　已安装与未安装、构建失败、取消中、可安装逐态测量，主操作完整且不可双击

**未验证**　verification\_pending · 尚未执行 已安装与未安装、构建失败、取消中、可安装逐态测量，主操作完整且不可双击

**界面与交互**　页面 · 导出与签名  
　路径 · 工坊 → 构建与应用导出 → 目标已安装  
　原状态 · 实色底栏已有导航避让和半 dp 线，AAB 与打开在前，构建或安装为 weight\(1f\) 单行省略。签名摘要与状态按钮含中文。  
　目标状态 · 用 KiyoriPrimaryButton 同规格主行，窄屏将 AAB 和打开移入次行或操作抽屉，签名状态独立资源化。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 已安装与未安装、构建失败、取消中、可安装逐态测量，主操作完整且不可双击  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W02-02 · P1 · 三组签名显隐按钮没有名称且导入两字段联动

应用工坊 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊 → 项目 APK 配置 → 自定义签名

**操作步骤**　1. 定位 工坊 → 项目 APK 配置 → 自定义签名  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　导入、导出、创建密钥库的显隐 Icon 均传 null，IconButton 没有补名字。导入的库口令与可选密钥口令共同读取 passwordVisible。

**预期行为**　仅用虚拟输入验证三个入口均能按名称定位，切换一栏不改变另一栏，关闭重开回到遮蔽，语义不包含输入值

**影响**　用户难判断按钮的作用对象和当前状态，切换一个字段会同时显示另一个。

**证据**　源码 · 导入、导出、创建密钥库的显隐 Icon 均传 null，IconButton 没有补名字。导入的库口令与可选密钥口令共同读取 passwordVisible。 · main 68fc7760d · 只读源码 · CreateAppApkSection.kt L374、CreateAppApkSection.kt L633、CreateAppApkSection.kt L804

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:374-376 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:633-651 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:804-844 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:939-955 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppApkSection.kt:1247-1265 · cause

**修改建议**　采用本地化显示或隐藏动作与明确作用域，字段独立显隐，沿用 WtaAlertDialog 和原校验。

**验收标准**　仅用虚拟输入验证三个入口均能按名称定位，切换一栏不改变另一栏，关闭重开回到遮蔽，语义不包含输入值

**未验证**　verification\_pending · 尚未执行 仅用虚拟输入验证三个入口均能按名称定位，切换一栏不改变另一栏，关闭重开回到遮蔽，语义不包含输入值

**界面与交互**　页面 · 导出与签名  
　路径 · 工坊 → 项目 APK 配置 → 自定义签名  
　原状态 · 导入、导出、创建密钥库的显隐 Icon 均传 null，IconButton 没有补名字。导入的库口令与可选密钥口令共同读取 passwordVisible。  
　目标状态 · 采用本地化显示或隐藏动作与明确作用域，字段独立显隐，沿用 WtaAlertDialog 和原校验。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 仅用虚拟输入验证三个入口均能按名称定位，切换一栏不改变另一栏，关闭重开回到遮蔽，语义不包含输入值  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W03-01 · P2 · 网页向导保存条仍用高投影双按钮

应用工坊 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊 → 创建网页应用 → 预览或保存

**操作步骤**　1. 定位 工坊 → 创建网页应用 → 预览或保存  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　CreateAppBottomBar 采用 3dp 色调、6dp 阴影与两个等权原生按钮，仅显式导航栏留位。

**预期行为**　预览保存中、可保存、键盘打开时主次动作可见，返回先收键盘，内容底部只补一次

**影响**　长译名与输入法同屏时，底部可编辑空间、主次层级待核。

**证据**　源码 · CreateAppBottomBar 采用 3dp 色调、6dp 阴影与两个等权原生按钮，仅显式导航栏留位。 · main 68fc7760d · 只读源码 · CreateAppScreen.kt L252、CreateAppScreen.kt L854、WtaCreateFlowScaffold.kt L39

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppScreen.kt:252-285 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateAppScreen.kt:854-901 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/create/WtaCreateFlowScaffold.kt:39-58 · related\_logic

**修改建议**　按 KiyoriSurfaceTokens 的零色调与发丝线实现 Wta 底栏，按宽度换行，沿用现有忙碌状态。

**验收标准**　预览保存中、可保存、键盘打开时主次动作可见，返回先收键盘，内容底部只补一次

**未验证**　verification\_pending · 尚未执行 预览保存中、可保存、键盘打开时主次动作可见，返回先收键盘，内容底部只补一次

**界面与交互**　页面 · 向导与预览  
　路径 · 工坊 → 创建网页应用 → 预览或保存  
　原状态 · CreateAppBottomBar 采用 3dp 色调、6dp 阴影与两个等权原生按钮，仅显式导航栏留位。  
　目标状态 · 按 KiyoriSurfaceTokens 的零色调与发丝线实现 Wta 底栏，按宽度换行，沿用现有忙碌状态。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 预览保存中、可保存、键盘打开时主次动作可见，返回先收键盘，内容底部只补一次  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W03-02 · P2 · 两种预览绕过工坊已安装的紧凑顶栏

应用工坊 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊 → 离线包预览或 HTML 预览

**操作步骤**　1. 定位 工坊 → 离线包预览或 HTML 预览  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　两处独立 Scaffold 直接置 TopAppBar，HTML 标题下单行 URL 与源码、刷新、工具动作竞争宽度。WtaTopBar 在宿主已安装时有专门分支。

**预期行为**　验证两层网页返回、缺件提示、刷新及窄屏工具菜单，不改预览进程和地址

**影响**　预览间导航样式不同，长 URL 的可读空间不稳定。

**证据**　源码 · 两处独立 Scaffold 直接置 TopAppBar，HTML 标题下单行 URL 与源码、刷新、工具动作竞争宽度。WtaTopBar 在宿主已安装时有专门分支。 · main 68fc7760d · 只读源码 · OfflinePackPreviewScreen.kt L54、HtmlPreviewActivity.kt L109、CreateOfflinePackScreen.kt L55

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/OfflinePackPreviewScreen.kt:54-85 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/codepreview/HtmlPreviewActivity.kt:109-144 · cause  
　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/screens/CreateOfflinePackScreen.kt:55-60 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/design/WtaScaffold.kt:174-187 · related\_logic

**修改建议**　复用 WtaTopBar 到 CompactTopBar 的桥；保留离线 WebView 优先返回与保存，HTML 次操作可折叠。

**验收标准**　验证两层网页返回、缺件提示、刷新及窄屏工具菜单，不改预览进程和地址

**未验证**　verification\_pending · 尚未执行 验证两层网页返回、缺件提示、刷新及窄屏工具菜单，不改预览进程和地址

**界面与交互**　页面 · 向导与预览  
　路径 · 工坊 → 离线包预览或 HTML 预览  
　原状态 · 两处独立 Scaffold 直接置 TopAppBar，HTML 标题下单行 URL 与源码、刷新、工具动作竞争宽度。WtaTopBar 在宿主已安装时有专门分支。  
　目标状态 · 复用 WtaTopBar 到 CompactTopBar 的桥；保留离线 WebView 优先返回与保存，HTML 次操作可折叠。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 验证两层网页返回、缺件提示、刷新及窄屏工具菜单，不改预览进程和地址  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W04-01 · P2 · 六处子面板仍直接构造 Material 底部弹层

应用工坊 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊 → Agent 面板、图库设置、插件或长按菜单

**操作步骤**　1. 定位 工坊 → Agent 面板、图库设置、插件或长按菜单  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　四文件分别有 1、1、2、2 个直接调用，插件详情固定 480dp，AgentPanel 有单独的 dismissEnabled 三向门控。

**预期行为**　逐个实例验证标题、可用高度、锁定时 Back/外点/拖动均不关闭，独立壳不依赖宿主

**影响**　面板几何、拖拽与返回分散，直接替换可能破坏锁定态。

**证据**　源码 · 四文件分别有 1、1、2、2 个直接调用，插件详情固定 480dp，AgentPanel 有单独的 dismissEnabled 三向门控。 · main 68fc7760d · 只读源码 · AgentPanel.kt L60、CreateGalleryAppScreen.kt L424、PluginSurface.kt L347

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/agent/components/AgentPanel.kt:60-90 · cause  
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

**修改建议**　工作台内接 WebToAppDesign.ModalBottomDrawer；先补齐关闭门控契约，隔离或独立导出壳保留自有实现。

**验收标准**　逐个实例验证标题、可用高度、锁定时 Back/外点/拖动均不关闭，独立壳不依赖宿主

**未验证**　verification\_pending · 尚未执行 逐个实例验证标题、可用高度、锁定时 Back/外点/拖动均不关闭，独立壳不依赖宿主

**界面与交互**　页面 · 子面板  
　路径 · 工坊 → Agent 面板、图库设置、插件或长按菜单  
　原状态 · 四文件分别有 1、1、2、2 个直接调用，插件详情固定 480dp，AgentPanel 有单独的 dismissEnabled 三向门控。  
　目标状态 · 工作台内接 WebToAppDesign.ModalBottomDrawer；先补齐关闭门控契约，隔离或独立导出壳保留自有实现。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 逐个实例验证标题、可用高度、锁定时 Back/外点/拖动均不关闭，独立壳不依赖宿主  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W05-01 · P2 · 工坊与阅读带回的 AI 顶栏使用不同底色

跨入口 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊或阅读 → 宿主 AI 会话

**操作步骤**　1. 定位 工坊或阅读 → 宿主 AI 会话  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　工坊以 surface 作常态与滚动底色，阅读用 mist.chromeFill。两处 TopAppBar 都有独立菜单和限宽 180dp 的会话副标题，已考虑安全区。

**预期行为**　两入口分别测试长标题、抽屉、键盘与返回来源，顶栏不重复占用状态栏

**影响**　从不同工具进入同一 AI 界面时顶栏层级和标题预算不同。

**证据**　源码 · 工坊以 surface 作常态与滚动底色，阅读用 mist.chromeFill。两处 TopAppBar 都有独立菜单和限宽 180dp 的会话副标题，已考虑安全区。 · main 68fc7760d · 只读源码 · WebToAppHostAiChatActivity.kt L240、WebToAppHostAiChatActivity.kt L259、ReaderHostAiChatActivity.kt L261

**位置**　apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostAiChatActivity.kt:240-241 · cause  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/WebToAppHostAiChatActivity.kt:259-326 · cause  
　apps/android/src/main/java/com/kiyori/feature/reading/ReaderHostAiChatActivity.kt:261-320 · cause

**修改建议**　统一调用 KiyoriCompactTopBar 的导航及标题槽，保留各自抽屉、系统栏与 IME 所有者。

**验收标准**　两入口分别测试长标题、抽屉、键盘与返回来源，顶栏不重复占用状态栏

**未验证**　verification\_pending · 尚未执行 两入口分别测试长标题、抽屉、键盘与返回来源，顶栏不重复占用状态栏

**界面与交互**　页面 · AI 桥顶栏  
　路径 · 工坊或阅读 → 宿主 AI 会话  
　原状态 · 工坊以 surface 作常态与滚动底色，阅读用 mist.chromeFill。两处 TopAppBar 都有独立菜单和限宽 180dp 的会话副标题，已考虑安全区。  
　目标状态 · 统一调用 KiyoriCompactTopBar 的导航及标题槽，保留各自抽屉、系统栏与 IME 所有者。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 两入口分别测试长标题、抽屉、键盘与返回来源，顶栏不重复占用状态栏  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### N01-01 · P1 · 图片生成独立语言没有覆盖抽屉和设备面板

图片生成 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　图片生成 → 导航、搜索、设备信息

**操作步骤**　1. 定位 图片生成 → 导航、搜索、设备信息  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　主题与 ModalSideDrawer 已接入。抽屉标题、三项快捷入口、搜索清除、菜单描述、设备状态和关闭说明仍直接用中文。

**预期行为**　仅切换图片生成语言，确认导航、清除、状态与关闭说明同步，宿主语言不变

**影响**　切换 Nightmare 独立语言时壳与内容可能显示不同语言。

**证据**　源码 · 主题与 ModalSideDrawer 已接入。抽屉标题、三项快捷入口、搜索清除、菜单描述、设备状态和关闭说明仍直接用中文。 · main 68fc7760d · 只读源码 · KiyoriImageGenerationChrome.kt L248、KiyoriImageGenerationChrome.kt L347、KiyoriImageGenerationChrome.kt L592

**位置**　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:248-268 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:347-372 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:592-612 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:638-652 · cause  
　docs/doc-src/architecture/nightmare\_mobile.md:73-74 · contract  
　docs/doc-src/architecture/nightmare\_mobile.md:93-94 · contract  
　tools/nightmare\_mobile/ui\_adaptation.py:210-219 · related\_logic  
　tools/nightmare\_mobile/ui\_adaptation.py:639-649 · related\_logic

**修改建议**　从 Nightmare 当前语言 Context 解析资源，经现有 Chrome 接口传递，保留快捷入口计数和导航互斥。

**验收标准**　仅切换图片生成语言，确认导航、清除、状态与关闭说明同步，宿主语言不变

**未验证**　verification\_pending · 尚未执行 仅切换图片生成语言，确认导航、清除、状态与关闭说明同步，宿主语言不变

**界面与交互**　页面 · 宿主壳  
　路径 · 图片生成 → 导航、搜索、设备信息  
　原状态 · 主题与 ModalSideDrawer 已接入。抽屉标题、三项快捷入口、搜索清除、菜单描述、设备状态和关闭说明仍直接用中文。  
　目标状态 · 从 Nightmare 当前语言 Context 解析资源，经现有 Chrome 接口传递，保留快捷入口计数和导航互斥。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 仅切换图片生成语言，确认导航、清除、状态与关闭说明同步，宿主语言不变  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### N01-02 · P2 · 设置目录绕过共享行反馈和发丝线

图片生成 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　图片生成 → 设置分类

**操作步骤**　1. 定位 图片生成 → 设置分类  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　五项中文说明与分类键手工映射。56dp Row 用 clickable，HorizontalDivider 只设色和缩进，设备分隔同样未传粗细。

**预期行为**　四类及五类配置分别验证标签、按压取消、减弱动效、返回分类后状态保持

**影响**　目录按压和分组线与宿主设置不同。

**证据**　源码 · 五项中文说明与分类键手工映射。56dp Row 用 clickable，HorizontalDivider 只设色和缩进，设备分隔同样未传粗细。 · main 68fc7760d · 只读源码 · KiyoriImageGenerationChrome.kt L527、KiyoriImageGenerationChrome.kt L579、KiyoriImageGenerationChrome.kt L674

**位置**　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:527-574 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:579-588 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:674-679 · cause

**修改建议**　使用 KiyoriSettingsNavRow 及 KiyoriSettingsRowDivider，键和 SaveableStateProvider 保持原样。

**验收标准**　四类及五类配置分别验证标签、按压取消、减弱动效、返回分类后状态保持

**未验证**　verification\_pending · 尚未执行 四类及五类配置分别验证标签、按压取消、减弱动效、返回分类后状态保持

**界面与交互**　页面 · 宿主壳  
　路径 · 图片生成 → 设置分类  
　原状态 · 五项中文说明与分类键手工映射。56dp Row 用 clickable，HorizontalDivider 只设色和缩进，设备分隔同样未传粗细。  
　目标状态 · 使用 KiyoriSettingsNavRow 及 KiyoriSettingsRowDivider，键和 SaveableStateProvider 保持原样。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 四类及五类配置分别验证标签、按压取消、减弱动效、返回分类后状态保持  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### N01-03 · P2 · 日志导出说明未跟随模块语言

图片生成 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　图片生成 → 日志 → 导出完整记录

**操作步骤**　1. 定位 图片生成 → 日志 → 导出完整记录  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　已有 NightmareAlertDialog 和滚动容器，错误筛选、重载、导出范围提醒、四种操作和关闭为中文字面量。

**预期行为**　空、错误筛选、加载和导出对话框的语义快照含四个不同名称，不实际外发

**影响**　用户在非中文模式下难以区分保存与分享范围。

**证据**　源码 · 已有 NightmareAlertDialog 和滚动容器，错误筛选、重载、导出范围提醒、四种操作和关闭为中文字面量。 · main 68fc7760d · 只读源码 · GenerationLogScreen.kt L221、GenerationLogScreen.kt L389、ImageGenerationDesign.kt L69

**位置**　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:221-254 · cause  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/GenerationLogScreen.kt:389-401 · cause  
　libraries/nightmare/src/main/java/com/abrah/nightmare/embedded/ImageGenerationDesign.kt:69-88 · related\_logic

**修改建议**　保留日志数据、脱敏与分享流程，沿用原弹窗桥，给不同动作提供本地化标题和范围说明。

**验收标准**　空、错误筛选、加载和导出对话框的语义快照含四个不同名称，不实际外发

**未验证**　verification\_pending · 尚未执行 空、错误筛选、加载和导出对话框的语义快照含四个不同名称，不实际外发

**界面与交互**　页面 · 宿主壳  
　路径 · 图片生成 → 日志 → 导出完整记录  
　原状态 · 已有 NightmareAlertDialog 和滚动容器，错误筛选、重载、导出范围提醒、四种操作和关闭为中文字面量。  
　目标状态 · 保留日志数据、脱敏与分享流程，沿用原弹窗桥，给不同动作提供本地化标题和范围说明。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 空、错误筛选、加载和导出对话框的语义快照含四个不同名称，不实际外发  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### P01-01 · P1 · 独立播放器根只继承环境主题

播放与悬浮 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　独立播放 → 请求小窗权限

**操作步骤**　1. 定位 独立播放 → 请求小窗权限  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　setContent 直接进入 KiyoriBrowserTheme，未在此根注入 resolved，缺值取外层 MaterialTheme。授权提示单独使用 AlertDialog 和中文文案。:player 声明挂在 PlayerRuntimeService。

**预期行为**　冷启播放与应用内播放分别检查强制深浅、权限返回和更换请求，旧请求不继续

**影响**　独立提示可能不跟随自定义主题，不能把服务隔离误判为播放器 UI 单独进程。

**证据**　源码 · setContent 直接进入 KiyoriBrowserTheme，未在此根注入 resolved，缺值取外层 MaterialTheme。授权提示单独使用 AlertDialog 和中文文案。:player 声明挂在 PlayerRuntimeService。 · main 68fc7760d · 只读源码 · PlayerActivity.kt L85、KiyoriBrowserTheme.kt L10、AndroidManifest.xml L359

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/player/PlayerActivity.kt:85-111 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriBrowserTheme.kt:10-19 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:359-375 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:514-518 · related\_logic

**修改建议**　在 Activity 根应用现有 KiyoriTheme，保留继承型浏览器主题，改 KiyoriAlertDialog，保持 requestId 校验和暗色视频层。

**验收标准**　冷启播放与应用内播放分别检查强制深浅、权限返回和更换请求，旧请求不继续

**未验证**　verification\_pending · 尚未执行 冷启播放与应用内播放分别检查强制深浅、权限返回和更换请求，旧请求不继续

**界面与交互**　页面 · 播放窗口  
　路径 · 独立播放 → 请求小窗权限  
　原状态 · setContent 直接进入 KiyoriBrowserTheme，未在此根注入 resolved，缺值取外层 MaterialTheme。授权提示单独使用 AlertDialog 和中文文案。:player 声明挂在 PlayerRuntimeService。  
　目标状态 · 在 Activity 根应用现有 KiyoriTheme，保留继承型浏览器主题，改 KiyoriAlertDialog，保持 requestId 校验和暗色视频层。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 冷启播放与应用内播放分别检查强制深浅、权限返回和更换请求，旧请求不继续  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### P01-02 · P1 · 小窗按窗口比例主动缩小触摸目标

播放与悬浮 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　播放 → 视频小窗 → 缩小并显示控制

**操作步骤**　1. 定位 播放 → 视频小窗 → 缩小并显示控制  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　目标边长为 48×min\(宽/360,高/202.5\)，并重设 minimumTouchTargetSize。以 280×158dp 代入约 37.3dp。已有移动缩放语义，但控制名为固定中文。

**预期行为**　给定尺寸验证目标互不覆盖，拖动、快进、下一集和恢复可达，核实实际允许的最小窗口

**影响**　紧凑窗口可用空间不足，盲目放大还会抢进度或缩放柄。

**证据**　源码 · 目标边长为 48×min\(宽/360,高/202.5\)，并重设 minimumTouchTargetSize。以 280×158dp 代入约 37.3dp。已有移动缩放语义，但控制名为固定中文。 · main 68fc7760d · 只读源码 · PlayerFloatingWindow.kt L82、PlayerFloatingWindow.kt L103、PlayerFloatingWindow.kt L116

**位置**　apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:82-94 · cause  
　apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:103-105 · cause  
　apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:116-141 · cause  
　apps/android/src/main/java/com/kiyori/feature/player/PlayerFloatingWindow.kt:177-199 · cause  
　apps/android/src/main/java/com/kiyori/feature/player/PlayerChrome.kt:278-286 · related\_logic

**修改建议**　按宽高分档保留关闭、还原、暂停的独立 48dp 槽，次操作进可访问菜单并资源化。

**验收标准**　给定尺寸验证目标互不覆盖，拖动、快进、下一集和恢复可达，核实实际允许的最小窗口

**未验证**　verification\_pending · 尚未执行 给定尺寸验证目标互不覆盖，拖动、快进、下一集和恢复可达，核实实际允许的最小窗口

**界面与交互**　页面 · 播放窗口  
　路径 · 播放 → 视频小窗 → 缩小并显示控制  
　原状态 · 目标边长为 48×min\(宽/360,高/202.5\)，并重设 minimumTouchTargetSize。以 280×158dp 代入约 37.3dp。已有移动缩放语义，但控制名为固定中文。  
　目标状态 · 按宽高分档保留关闭、还原、暂停的独立 48dp 槽，次操作进可访问菜单并资源化。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 给定尺寸验证目标互不覆盖，拖动、快进、下一集和恢复可达，核实实际允许的最小窗口  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### P02-01 · P2 · 悬浮根缺少明确的默认前景色

播放与悬浮 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　悬浮聊天 → 主窗口及状态指示

**操作步骤**　1. 定位 悬浮聊天 → 主窗口及状态指示  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　两棵 ComposeView 传色板和字体，FloatingWindowTheme 只包 MaterialTheme，未像主主题显式提供 LocalContentColor。指示器另用 8dp Card。

**预期行为**　用深色快照在两个根挂无显色文本及图标探针，检查继承值和实际对比，显式媒体色不变

**影响**　依赖隐式前景的 Box 子树需检查，内层 Surface 或显式 tint 可消除风险，未证实黑字。

**证据**　源码 · 两棵 ComposeView 传色板和字体，FloatingWindowTheme 只包 MaterialTheme，未像主主题显式提供 LocalContentColor。指示器另用 8dp Card。 · main 68fc7760d · 只读源码 · FloatingWindowTheme.kt L16、FloatingWindowManager.kt L171、FloatingWindowManager.kt L367

**位置**　apps/android/src/main/java/com/kiyori/feature/floating/FloatingWindowTheme.kt:16-31 · cause  
　apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:171-183 · cause  
　apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:367-395 · cause  
　apps/android/src/main/java/com/kiyori/platform/services/floating/FloatingWindowManager.kt:402-418 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriTheme.kt:36-48 · related\_logic

**修改建议**　在服务主题投影 onBackground，卡面局部指定 onSurface 或对应容器色，沿用回调快照。

**验收标准**　用深色快照在两个根挂无显色文本及图标探针，检查继承值和实际对比，显式媒体色不变

**未验证**　verification\_pending · 尚未执行 用深色快照在两个根挂无显色文本及图标探针，检查继承值和实际对比，显式媒体色不变

**界面与交互**　页面 · 服务窗口  
　路径 · 悬浮聊天 → 主窗口及状态指示  
　原状态 · 两棵 ComposeView 传色板和字体，FloatingWindowTheme 只包 MaterialTheme，未像主主题显式提供 LocalContentColor。指示器另用 8dp Card。  
　目标状态 · 在服务主题投影 onBackground，卡面局部指定 onSurface 或对应容器色，沿用回调快照。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 用深色快照在两个根挂无显色文本及图标探针，检查继承值和实际对比，显式媒体色不变  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### P02-02 · P2 · 全屏语音的容器与消息色绕开主题包

播放与悬浮 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　悬浮 → 全屏语音和消息

**操作步骤**　1. 定位 悬浮 → 全屏语音和消息  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　各自按 surface 亮度分支，并手写底、弱文、AI 和系统消息颜色。

**预期行为**　对浅、深、反色背景包检查消息、芯片和底栏成对前景，录音相位仍可辨

**影响**　同一主题包的中性阶在浮窗断开。

**证据**　源码 · 各自按 surface 亮度分支，并手写底、弱文、AI 和系统消息颜色。 · main 68fc7760d · 只读源码 · FloatingFullscreenScreen.kt L369、FloatingFullscreenScreen.kt L397、GlassyChip.kt L40

**位置**　apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:369-373 · cause  
　apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/screen/FloatingFullscreenScreen.kt:397-414 · cause  
　apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/GlassyChip.kt:40-49 · cause  
　apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/GlassyChip.kt:68-74 · cause  
　apps/android/src/main/java/com/kiyori/feature/floating/ui/fullscreen/components/MessageDisplay.kt:81-90 · cause

**修改建议**　用 resolveKiyoriIsDarkSurface、晨雾层及语义色投影，保留波形、粒子和相位动画。

**验收标准**　对浅、深、反色背景包检查消息、芯片和底栏成对前景，录音相位仍可辨

**未验证**　verification\_pending · 尚未执行 对浅、深、反色背景包检查消息、芯片和底栏成对前景，录音相位仍可辨

**界面与交互**　页面 · 服务窗口  
　路径 · 悬浮 → 全屏语音和消息  
　原状态 · 各自按 surface 亮度分支，并手写底、弱文、AI 和系统消息颜色。  
　目标状态 · 用 resolveKiyoriIsDarkSurface、晨雾层及语义色投影，保留波形、粒子和相位动画。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 对浅、深、反色背景包检查消息、芯片和底栏成对前景，录音相位仍可辨  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### P03-01 · P2 · 崩溃窗口只跟随深浅两档

诊断与外部 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　崩溃诊断 → 重启或返回

**操作步骤**　1. 定位 崩溃诊断 → 重启或返回  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　工具主题读取明暗模式并用固定字形、形状。诊断页为单行 TopAppBar 和标准恢复按钮，已有滚动与宽屏字体分流。

**预期行为**　模拟加载、缺失、失败、就绪及播放器来源，2× 可重试、返回，恢复中不重复触发

**影响**　大字下标题易省略，诊断窗口与主界面层级分离。

**证据**　源码 · 工具主题读取明暗模式并用固定字形、形状。诊断页为单行 TopAppBar 和标准恢复按钮，已有滚动与宽屏字体分流。 · main 68fc7760d · 只读源码 · CrashReportScreen.kt L126、CrashReportScreen.kt L178、KiyoriUtilityTheme.kt L16

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportScreen.kt:126-145 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportScreen.kt:178-213 · cause  
　apps/android/src/main/java/com/kiyori/ui/common/KiyoriUtilityTheme.kt:16-35 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/error/CrashReportActivity.kt:45-73 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:467-474 · related\_logic

**修改建议**　沿用轻量依赖，静态令牌配 KiyoriPrimaryButton 和可增高标题，避免为崩溃路径加载完整主题包。

**验收标准**　模拟加载、缺失、失败、就绪及播放器来源，2× 可重试、返回，恢复中不重复触发

**未验证**　verification\_pending · 尚未执行 模拟加载、缺失、失败、就绪及播放器来源，2× 可重试、返回，恢复中不重复触发

**界面与交互**　页面 · 崩溃与救援  
　路径 · 崩溃诊断 → 重启或返回  
　原状态 · 工具主题读取明暗模式并用固定字形、形状。诊断页为单行 TopAppBar 和标准恢复按钮，已有滚动与宽屏字体分流。  
　目标状态 · 沿用轻量依赖，静态令牌配 KiyoriPrimaryButton 和可增高标题，避免为崩溃路径加载完整主题包。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 模拟加载、缺失、失败、就绪及播放器来源，2× 可重试、返回，恢复中不重复触发  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### P03-02 · P3 · 救援页保留实色默认顶栏与独立卡片

诊断与外部 · 体验 · 轻微 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　数据救援 → 查询结果

**操作步骤**　1. 定位 数据救援 → 查询结果  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　TopAppBar 固定 surface，RecoverySection 自组 Card，标题与结果行数直写中文。

**预期行为**　空数据和长结果下标题、操作与表格可达，不执行真实数据恢复

**影响**　恢复路径视觉与翻译覆盖不一致。

**证据**　源码 · TopAppBar 固定 surface，RecoverySection 自组 Card，标题与结果行数直写中文。 · main 68fc7760d · 只读源码 · DataRecoveryActivity.kt L103、DataRecoveryActivity.kt L322

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:103-120 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/recovery/DataRecoveryActivity.kt:322-346 · cause

**修改建议**　采用轻量 KiyoriFloatingTopBar 布局与 KiyoriGlassCard 静态层，保持表格双向滚动。

**验收标准**　空数据和长结果下标题、操作与表格可达，不执行真实数据恢复

**未验证**　verification\_pending · 尚未执行 空数据和长结果下标题、操作与表格可达，不执行真实数据恢复

**界面与交互**　页面 · 崩溃与救援  
　路径 · 数据救援 → 查询结果  
　原状态 · TopAppBar 固定 surface，RecoverySection 自组 Card，标题与结果行数直写中文。  
　目标状态 · 采用轻量 KiyoriFloatingTopBar 布局与 KiyoriGlassCard 静态层，保持表格双向滚动。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 空数据和长结果下标题、操作与表格可达，不执行真实数据恢复  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### P03-03 · P2 · 桌面组件选择缺少共享列表按压与横向安全区声明

诊断与外部 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　桌面组件 → 选择组件

**操作步骤**　1. 定位 桌面组件 → 选择组件  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　顶栏仅传 statusBars，列表 Card 上直接 clickable，点击更新 selectedKey 并立即回调。

**预期行为**　侧切口下取消完整，空列表可退出，键盘选择一次只回传一个组件

**影响**　侧切口与键盘焦点表现待验，行触感与设置列表不同。

**证据**　源码 · 顶栏仅传 statusBars，列表 Card 上直接 clickable，点击更新 selectedKey 并立即回调。 · main 68fc7760d · 只读源码 · ToolPkgDesktopWidgetConfigActivity.kt L125、ToolPkgDesktopWidgetConfigActivity.kt L176

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:125-141 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/widget/ToolPkgDesktopWidgetConfigActivity.kt:176-202 · cause

**修改建议**　采用 safeDrawing 顶部及横向边和 KiyoriListRow，保留取消与选择结果回传。

**验收标准**　侧切口下取消完整，空列表可退出，键盘选择一次只回传一个组件

**未验证**　verification\_pending · 尚未执行 侧切口下取消完整，空列表可退出，键盘选择一次只回传一个组件

**界面与交互**　页面 · 崩溃与救援  
　路径 · 桌面组件 → 选择组件  
　原状态 · 顶栏仅传 statusBars，列表 Card 上直接 clickable，点击更新 selectedKey 并立即回调。  
　目标状态 · 采用 safeDrawing 顶部及横向边和 KiyoriListRow，保留取消与选择结果回传。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 侧切口下取消完整，空列表可退出，键盘选择一次只回传一个组件  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G05-01 · P1 · 两个共享行只有普通点击反馈

设计系统 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　共享列表与设置 → 点击或按住后滚动

**操作步骤**　1. 定位 共享列表与设置 → 点击或按住后滚动  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　KiyoriListRow 创建交互源只传给 clickable 与 ripple，KiyoriSettingsNavRow 也直接 clickable。两者未在此处使用滚动延迟、按压缩放和焦点环。

**预期行为**　按下、滚动接管、键盘聚焦、禁用和减少动效分别断言，尾部开关不触发行导航

**影响**　页面即使改用共享行也不一定获得统一触感，外层另有反馈时还需防止双重缩放。

**证据**　源码 · KiyoriListRow 创建交互源只传给 clickable 与 ripple，KiyoriSettingsNavRow 也直接 clickable。两者未在此处使用滚动延迟、按压缩放和焦点环。 · main 68fc7760d · 只读源码 · KiyoriDshLayoutKit.kt L580、KiyoriDshLayoutKit.kt L662、KiyoriSettingsControls.kt L233

**位置**　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt:580-627 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt:662-718 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt:233-275 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt:109-121 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt:215-249 · related\_logic

**修改建议**　按行轮廓使用 kiyoriTactileClickable 或同源按压实现，非交互行不加语义，尾控件独立。

**验收标准**　按下、滚动接管、键盘聚焦、禁用和减少动效分别断言，尾部开关不触发行导航

**未验证**　verification\_pending · 尚未执行 按下、滚动接管、键盘聚焦、禁用和减少动效分别断言，尾部开关不触发行导航

**界面与交互**　页面 · 点击反馈与弹层  
　路径 · 共享列表与设置 → 点击或按住后滚动  
　原状态 · KiyoriListRow 创建交互源只传给 clickable 与 ripple，KiyoriSettingsNavRow 也直接 clickable。两者未在此处使用滚动延迟、按压缩放和焦点环。  
　目标状态 · 按行轮廓使用 kiyoriTactileClickable 或同源按压实现，非交互行不加语义，尾控件独立。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 按下、滚动接管、键盘聚焦、禁用和减少动效分别断言，尾部开关不触发行导航  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G05-02 · P2 · 共享弹层关闭槽仍按 44dp 排版

设计系统 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　弹层标题 → 关闭

**操作步骤**　1. 定位 弹层标题 → 关闭  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　外 Box 44dp 并 clickable，内部圆 32dp；已有关闭说明。玻璃图标按钮外槽为 48dp。

**预期行为**　带多动作标题测关闭槽四角、相邻点击、RTL 和长标题，关闭只触发一次

**影响**　紧邻 actions 时可能依赖隐式热区扩展。

**证据**　源码 · 外 Box 44dp 并 clickable，内部圆 32dp；已有关闭说明。玻璃图标按钮外槽为 48dp。 · main 68fc7760d · 只读源码 · KiyoriDshControls.kt L1020、KiyoriDshControls.kt L1108、KiyoriDshPrimitives.kt L326

**位置**　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:1020-1062 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:1108-1115 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt:326-342 · related\_logic

**修改建议**　保持圆形视觉，将外槽对齐 48dp，校准标题末端留白。

**验收标准**　带多动作标题测关闭槽四角、相邻点击、RTL 和长标题，关闭只触发一次

**未验证**　verification\_pending · 尚未执行 带多动作标题测关闭槽四角、相邻点击、RTL 和长标题，关闭只触发一次

**界面与交互**　页面 · 点击反馈与弹层  
　路径 · 弹层标题 → 关闭  
　原状态 · 外 Box 44dp 并 clickable，内部圆 32dp；已有关闭说明。玻璃图标按钮外槽为 48dp。  
　目标状态 · 保持圆形视觉，将外槽对齐 48dp，校准标题末端留白。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 带多动作标题测关闭槽四角、相邻点击、RTL 和长标题，关闭只触发一次  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### A01-01 · P1 · 输入与消息采样计划未排除省电和减少透明

AI 对话 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　AI 对话 → 开启输入框或气泡玻璃

**操作步骤**　1. 定位 AI 对话 → 开启输入框或气泡玻璃  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　计划接收 API 能力、私有开关、样式和遮挡，不接收省电或减少透明。绘制端会在上述模式停用实时效果。

**预期行为**　两聊天样式逐项切换省电、减少透明、遮挡和水波纹，检查两层创建与释放，无自采样

**影响**　可在消费端已停止实时绘制时继续记录背景和聊天视口，帧耗未测。

**证据**　源码 · 计划接收 API 能力、私有开关、样式和遮挡，不接收省电或减少透明。绘制端会在上述模式停用实时效果。 · main 68fc7760d · 只读源码 · AIChatScreen.kt L1132、AIChatScreen.kt L1207、AIChatScreen.kt L1267

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1132-1168 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1207-1209 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:1267-1271 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:3088-3139 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:217-235 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:248-268 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:167-185 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:273-295 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:270-295 · related\_logic

**修改建议**　在 remember 外按聊天独立启用语义计算实时资格，纳入采样记忆键与纯函数。Modifier.liquidGlass 会强制 enabled，不能直接套用主壳总开关。分开核对 WaterGlass 门控与遮挡。

**验收标准**　两聊天样式逐项切换省电、减少透明、遮挡和水波纹，检查两层创建与释放，无自采样

**未验证**　verification\_pending · 尚未执行 两聊天样式逐项切换省电、减少透明、遮挡和水波纹，检查两层创建与释放，无自采样

**界面与交互**　页面 · 对话 采样与输入  
　路径 · AI 对话 → 开启输入框或气泡玻璃  
　原状态 · 计划接收 API 能力、私有开关、样式和遮挡，不接收省电或减少透明。绘制端会在上述模式停用实时效果。  
　目标状态 · 在 remember 外按聊天独立启用语义计算实时资格，纳入采样记忆键与纯函数。Modifier.liquidGlass 会强制 enabled，不能直接套用主壳总开关。分开核对 WaterGlass 门控与遮挡。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 两聊天样式逐项切换省电、减少透明、遮挡和水波纹，检查两层创建与释放，无自采样  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### A01-02 · P2 · 外部分享选择器叠加两层大边距

AI 对话 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　分享文字或文件 → 选择会话

**操作步骤**　1. 定位 分享文字或文件 → 选择会话  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　默认平台 Dialog 内外各加 24dp 水平边距，Surface 色调高度 6dp，另套带 16dp 内边的玻璃卡。已有滚动和高度上限。

**预期行为**　分别分享文字、单文件、多文件，取消不发送，选目标只消费一次，长名称可辨

**影响**　窄屏可用正文宽度进一步收缩，长会话名难辨。

**证据**　源码 · 默认平台 Dialog 内外各加 24dp 水平边距，Surface 色调高度 6dp，另套带 16dp 内边的玻璃卡。已有滚动和高度上限。 · main 68fc7760d · 只读源码 · SharedFileTargetDialog.kt L55、SharedFileTargetDialog.kt L97、SharedFileTargetDialog.kt L249

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/components/SharedFileTargetDialog.kt:55-90 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/components/SharedFileTargetDialog.kt:97-124 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/components/SharedFileTargetDialog.kt:249-276 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/screens/AIChatScreen.kt:565-572 · related\_logic  
　apps/android/src/main/java/com/kiyori/app/startup/KiyoriMainIntentDecoder.kt:125-132 · related\_logic

**修改建议**　用 KiyoriModalBottomDrawer 配 KiyoriListRow 或等宽受控弹窗，保留取消与消费队列。

**验收标准**　分别分享文字、单文件、多文件，取消不发送，选目标只消费一次，长名称可辨

**未验证**　verification\_pending · 尚未执行 分别分享文字、单文件、多文件，取消不发送，选目标只消费一次，长名称可辨

**界面与交互**　页面 · 对话 采样与输入  
　路径 · 分享文字或文件 → 选择会话  
　原状态 · 默认平台 Dialog 内外各加 24dp 水平边距，Surface 色调高度 6dp，另套带 16dp 内边的玻璃卡。已有滚动和高度上限。  
　目标状态 · 用 KiyoriModalBottomDrawer 配 KiyoriListRow 或等宽受控弹窗，保留取消与消费队列。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 分别分享文字、单文件、多文件，取消不发送，选目标只消费一次，长名称可辨  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### A01-03 · P3 · 全屏输入仍自组标题和默认分隔

AI 对话 · 体验 · 轻微 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　AI 对话 → 全屏编辑

**操作步骤**　1. 定位 AI 对话 → 全屏编辑  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　已处理 systemBars 与 IME，标题用手排 Row，HorizontalDivider 未定厚度，TextField 透明且有提及变换。

**预期行为**　输入法开合、提及选区、保存和关闭各回写一次，底边无额外空带

**影响**　编辑页面边界切换时标题和分隔线不同。

**证据**　源码 · 已处理 systemBars 与 IME，标题用手排 Row，HorizontalDivider 未定厚度，TextField 透明且有提及变换。 · main 68fc7760d · 只读源码 · FullscreenInputDialog.kt L51、FullscreenInputDialog.kt L110

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/components/FullscreenInputDialog.kt:51-94 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/components/FullscreenInputDialog.kt:110-134 · cause

**修改建议**　用 KiyoriCompactTopBar 与共享发丝线，保留透明编辑器、选区和提及变换。

**验收标准**　输入法开合、提及选区、保存和关闭各回写一次，底边无额外空带

**未验证**　verification\_pending · 尚未执行 输入法开合、提及选区、保存和关闭各回写一次，底边无额外空带

**界面与交互**　页面 · 对话 采样与输入  
　路径 · AI 对话 → 全屏编辑  
　原状态 · 已处理 systemBars 与 IME，标题用手排 Row，HorizontalDivider 未定厚度，TextField 透明且有提及变换。  
　目标状态 · 用 KiyoriCompactTopBar 与共享发丝线，保留透明编辑器、选区和提及变换。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 输入法开合、提及选区、保存和关闭各回写一次，底边无额外空带  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### A02-01 · P2 · 变更页未绑定时两个操作都固定单行

AI 对话 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　对话详情 → 变更 → 未绑定目录

**操作步骤**　1. 定位 对话详情 → 变更 → 未绑定目录  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　两个回调同时可用时等权排列，两个中文目录动作均设单行省略，已有 busy 门控。

**预期行为**　两个回调齐全和各缺一个都可用，默认路径失败后可再次选择

**影响**　放大后可能无法读出默认和其他目录的差异。

**证据**　源码 · 两个回调同时可用时等权排列，两个中文目录动作均设单行省略，已有 busy 门控。 · main 68fc7760d · 只读源码 · ConversationChangesTab.kt L408

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationChangesTab.kt:408-447 · cause

**修改建议**　空态按 KiyoriEmptyState 突出主操作，次操作窄屏下移，保留失败提示。

**验收标准**　两个回调齐全和各缺一个都可用，默认路径失败后可再次选择

**未验证**　verification\_pending · 尚未执行 两个回调齐全和各缺一个都可用，默认路径失败后可再次选择

**界面与交互**　页面 · 对话 详情五页签  
　路径 · 对话详情 → 变更 → 未绑定目录  
　原状态 · 两个回调同时可用时等权排列，两个中文目录动作均设单行省略，已有 busy 门控。  
　目标状态 · 空态按 KiyoriEmptyState 突出主操作，次操作窄屏下移，保留失败提示。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 两个回调齐全和各缺一个都可用，默认路径失败后可再次选择  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### A02-02 · P2 · 活跃编队摘要把三个指标挤在单行

AI 对话 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　对话详情 → 编队 → 有活跃任务

**操作步骤**　1. 定位 对话详情 → 编队 → 有活跃任务  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　图标、权重标题列、中止按钮和设置同排；并发、深度、事件数共用一行省略。

**预期行为**　0 与多成员、长数字、最大字号下指标分别可读，打开设置不触发中止

**影响**　活跃时可供读数的宽度更小，误将统计与危险操作混为一组。

**证据**　源码 · 图标、权重标题列、中止按钮和设置同排；并发、深度、事件数共用一行省略。 · main 68fc7760d · 只读源码 · ConversationSquadTab.kt L371

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationSquadTab.kt:371-426 · cause

**修改建议**　用 KiyoriCompactMetricBar 或换行 HeroStat 把指标移出标题行，保留二次确认。

**验收标准**　0 与多成员、长数字、最大字号下指标分别可读，打开设置不触发中止

**未验证**　verification\_pending · 尚未执行 0 与多成员、长数字、最大字号下指标分别可读，打开设置不触发中止

**界面与交互**　页面 · 对话 详情五页签  
　路径 · 对话详情 → 编队 → 有活跃任务  
　原状态 · 图标、权重标题列、中止按钮和设置同排；并发、深度、事件数共用一行省略。  
　目标状态 · 用 KiyoriCompactMetricBar 或换行 HeroStat 把指标移出标题行，保留二次确认。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 0 与多成员、长数字、最大字号下指标分别可读，打开设置不触发中止  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### A02-03 · P2 · 消息和审计工具条线宽及筛选资源未收口

AI 对话 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　对话详情 → 消息或审计

**操作步骤**　1. 定位 对话详情 → 消息或审计  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　基础筛选走资源，压缩、分支、钩子、备注、系统直接中文。工具条及 Tab 分隔仅调颜色。五页签本身已有测宽和滚动。

**预期行为**　带所有事件类别切七语种，筛选计数和成员切换正确，五页签大字仍能滚动

**影响**　同一筛选行可能混用语言，分隔层级与卡片不同。

**证据**　源码 · 基础筛选走资源，压缩、分支、钩子、备注、系统直接中文。工具条及 Tab 分隔仅调颜色。五页签本身已有测宽和滚动。 · main 68fc7760d · 只读源码 · ConversationDetailsScreen.kt L170、ConversationDetailsScreen.kt L1085、ConversationDetailsScreen.kt L1238

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:170-180 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:1085-1104 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationDetailsScreen.kt:1238-1248 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationMessages.kt:245-273 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceComponents.kt:526-554 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/details/WorkspaceComponents.kt:582-604 · related\_logic

**修改建议**　保留现有横向筛选、搜索和成员作用域，按 KiyoriListDivider 统一线宽，资源化所有类别。

**验收标准**　带所有事件类别切七语种，筛选计数和成员切换正确，五页签大字仍能滚动

**未验证**　verification\_pending · 尚未执行 带所有事件类别切七语种，筛选计数和成员切换正确，五页签大字仍能滚动

**界面与交互**　页面 · 对话 详情五页签  
　路径 · 对话详情 → 消息或审计  
　原状态 · 基础筛选走资源，压缩、分支、钩子、备注、系统直接中文。工具条及 Tab 分隔仅调颜色。五页签本身已有测宽和滚动。  
　目标状态 · 保留现有横向筛选、搜索和成员作用域，按 KiyoriListDivider 统一线宽，资源化所有类别。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 带所有事件类别切七语种，筛选计数和成员切换正确，五页签大字仍能滚动  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### A02-04 · P3 · 工作台重命名只有字段已统一

AI 对话 · 体验 · 轻微 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　对话详情 → 工作台 → 修改标题

**操作步骤**　1. 定位 对话详情 → 工作台 → 修改标题  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　弹窗和字段已经使用共享封装，保存仍使用实心 Button，取消用 TextButton。

**预期行为**　空白不可保存，相同标题不写入，忙态不能重复确认

**影响**　相同确认动作与其他对话框权重及忙态表现有差异。

**证据**　源码 · 弹窗和字段已经使用共享封装，保存仍使用实心 Button，取消用 TextButton。 · main 68fc7760d · 只读源码 · ConversationWorkbench.kt L396、KiyoriAlertDialog.kt L103

**位置**　apps/android/src/main/java/com/kiyori/feature/chat/details/ConversationWorkbench.kt:396-431 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriAlertDialog.kt:103-133 · related\_logic

**修改建议**　接 KiyoriDialogConfirmButton 与 KiyoriDialogDismissButton，保留去空格和 busy。

**验收标准**　空白不可保存，相同标题不写入，忙态不能重复确认

**未验证**　verification\_pending · 尚未执行 空白不可保存，相同标题不写入，忙态不能重复确认

**界面与交互**　页面 · 对话 详情五页签  
　路径 · 对话详情 → 工作台 → 修改标题  
　原状态 · 弹窗和字段已经使用共享封装，保存仍使用实心 Button，取消用 TextButton。  
　目标状态 · 接 KiyoriDialogConfirmButton 与 KiyoriDialogDismissButton，保留去空格和 busy。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 空白不可保存，相同标题不写入，忙态不能重复确认  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### A03-01 · P1 · 快捷路径加号没有可读操作名称

AI 对话 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工作区 → 文件 → 添加目录

**操作步骤**　1. 定位 工作区 → 文件 → 添加目录  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　加号发起 addSafLauncher，QuickPathChip 过滤加号文字，图标描述为 null，FilterChip 高度 36dp。

**预期行为**　语义树含唯一添加目录动作，取消选择不新增，书签长按与选中互斥

**影响**　仅图标动作缺失明确名称，普通路径也缺少外部 48dp 槽。

**证据**　源码 · 加号发起 addSafLauncher，QuickPathChip 过滤加号文字，图标描述为 null，FilterChip 高度 36dp。 · main 68fc7760d · 只读源码 · FileManager.kt L992、FileManager.kt L1171

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt:992-1001 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/FileManager.kt:1171-1207 · cause

**修改建议**　加号独立用 KiyoriGlassIconButton 和资源名，路径用 KiyoriCapsuleChip，保留书签长按。

**验收标准**　语义树含唯一添加目录动作，取消选择不新增，书签长按与选中互斥

**未验证**　verification\_pending · 尚未执行 语义树含唯一添加目录动作，取消选择不新增，书签长按与选中互斥

**界面与交互**　页面 · 对话 兼容工作区  
　路径 · 工作区 → 文件 → 添加目录  
　原状态 · 加号发起 addSafLauncher，QuickPathChip 过滤加号文字，图标描述为 null，FilterChip 高度 36dp。  
　目标状态 · 加号独立用 KiyoriGlassIconButton 和资源名，路径用 KiyoriCapsuleChip，保留书签长按。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 语义树含唯一添加目录动作，取消选择不新增，书签长按与选中互斥  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### A03-02 · P2 · 工作区管理仍有四类原生弹窗及命令空卡

AI 对话 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　AI → 已绑定工作区 → 管理

**操作步骤**　1. 定位 AI → 已绑定工作区 → 管理  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　解绑、改名、保存确认、恢复中直接 AlertDialog，改名用 OutlinedTextField，空命令和路径仍用 Card。

**预期行为**　四弹窗分别检查取消、确认、恢复中返回和错误，空命令仅一处提示

**影响**　兼容目录绕过共享弹窗、空态与表单。

**证据**　源码 · 解绑、改名、保存确认、恢复中直接 AlertDialog，改名用 OutlinedTextField，空命令和路径仍用 Card。 · main 68fc7760d · 只读源码 · WorkspaceManager.kt L1243、WorkspaceManager.kt L1279、WorkspaceManager.kt L1366

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:1243-1254 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:1279-1302 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:1366-1376 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:1421-1432 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:1843-1858 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/chat/webview/workspace/WorkspaceManager.kt:1887-1899 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/webview/workspace/WorkspaceScreen.kt:37-48 · related\_logic

**修改建议**　用 KiyoriAlertDialog、KiyoriOutlinedTextField、KiyoriEmptyState 与 KiyoriGlassCard，保留恢复锁。

**验收标准**　四弹窗分别检查取消、确认、恢复中返回和错误，空命令仅一处提示

**未验证**　verification\_pending · 尚未执行 四弹窗分别检查取消、确认、恢复中返回和错误，空命令仅一处提示

**界面与交互**　页面 · 对话 兼容工作区  
　路径 · AI → 已绑定工作区 → 管理  
　原状态 · 解绑、改名、保存确认、恢复中直接 AlertDialog，改名用 OutlinedTextField，空命令和路径仍用 Card。  
　目标状态 · 用 KiyoriAlertDialog、KiyoriOutlinedTextField、KiyoriEmptyState 与 KiyoriGlassCard，保留恢复锁。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 四弹窗分别检查取消、确认、恢复中返回和错误，空命令仅一处提示  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### B01-01 · P1 · 翻译条在语言选择之间只给互换 28dp

浏览与文件 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　浏览器 → 网页翻译

**操作步骤**　1. 定位 浏览器 → 网页翻译  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　同排两个语言锚、28dp 互换、最小高 34dp 的单行翻译按钮与 34dp 图标按钮，表面直接取 surface 并加 7dp 阴影。

**预期行为**　自动识别禁用互换，手动语言可互换，280dp 与 2× 还原、收起和设置不误触

**影响**　窄屏下相邻目标和进度文字争夺宽度。

**证据**　源码 · 同排两个语言锚、28dp 互换、最小高 34dp 的单行翻译按钮与 34dp 图标按钮，表面直接取 surface 并加 7dp 阴影。 · main 68fc7760d · 只读源码 · BrowserTranslationUi.kt L255

**位置**　apps/android/src/main/java/com/kiyori/feature/browser/BrowserTranslationUi.kt:255-294 · cause

**修改建议**　按 KiyoriGlassIconButton 外槽重排，次操作移到第二行或更多，保留进度与还原状态。

**验收标准**　自动识别禁用互换，手动语言可互换，280dp 与 2× 还原、收起和设置不误触

**未验证**　verification\_pending · 尚未执行 自动识别禁用互换，手动语言可互换，280dp 与 2× 还原、收起和设置不误触

**界面与交互**　页面 · 浏览器控件  
　路径 · 浏览器 → 网页翻译  
　原状态 · 同排两个语言锚、28dp 互换、最小高 34dp 的单行翻译按钮与 34dp 图标按钮，表面直接取 surface 并加 7dp 阴影。  
　目标状态 · 按 KiyoriGlassIconButton 外槽重排，次操作移到第二行或更多，保留进度与还原状态。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 自动识别禁用互换，手动语言可互换，280dp 与 2× 还原、收起和设置不误触  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### B01-02 · P2 · 网页字号与拦截开关留在壳层原生控件

浏览与文件 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　设置 → 浏览器 → 网页文字或拦截管理

**操作步骤**　1. 定位 设置 → 浏览器 → 网页文字或拦截管理  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　字号 Slider 自配轨道，订阅和规则行的 Switch 独立重配四色。

**预期行为**　滑动与加减边界一致，结束提交一次，刷新中禁止二次切换

**影响**　共享对比策略、按压尺寸无法随设计系统更新。

**证据**　源码 · 字号 Slider 自配轨道，订阅和规则行的 Switch 独立重配四色。 · main 68fc7760d · 只读源码 · KiyoriBrowserTextSizePage.kt L164、KiyoriAdBlockSettingsPage.kt L1232、KiyoriAdBlockSettingsPage.kt L1526

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriBrowserTextSizePage.kt:164-204 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAdBlockSettingsPage.kt:1232-1245 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAdBlockSettingsPage.kt:1526-1540 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:187-207 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:243-266 · related\_logic

**修改建议**　使用 KiyoriSlider 和 KiyoriSwitch，透传步数、完成回调和刷新禁用。

**验收标准**　滑动与加减边界一致，结束提交一次，刷新中禁止二次切换

**未验证**　verification\_pending · 尚未执行 滑动与加减边界一致，结束提交一次，刷新中禁止二次切换

**界面与交互**　页面 · 浏览器控件  
　路径 · 设置 → 浏览器 → 网页文字或拦截管理  
　原状态 · 字号 Slider 自配轨道，订阅和规则行的 Switch 独立重配四色。  
　目标状态 · 使用 KiyoriSlider 和 KiyoriSwitch，透传步数、完成回调和刷新禁用。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 滑动与加减边界一致，结束提交一次，刷新中禁止二次切换  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### B02-01 · P2 · 文件上下文面板按背景决定投影极性

浏览与文件 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　文件管理 → 上下文菜单

**操作步骤**　1. 定位 文件管理 → 上下文菜单  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　按 background.luminance 设置拉柄和 24/16dp 阴影，自画顶线。主题包可只覆盖 backdropTop，使背景和 surface 分离。

**预期行为**　用相反极性的 background 和 surface 验证拉柄、投影、圆角，返回只关菜单

**影响**　深浅混合主题下手柄与面板边缘可用错色阶。

**证据**　源码 · 按 background.luminance 设置拉柄和 24/16dp 阴影，自画顶线。主题包可只覆盖 backdropTop，使背景和 surface 分离。 · main 68fc7760d · 只读源码 · FileContextMenu.kt L163、KiyoriGlobalAppearance.kt L745、KiyoriSurfaceTokens.kt L47

**位置**　apps/android/src/main/java/com/kiyori/feature/files/components/FileContextMenu.kt:163-210 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt:745-754 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriSurfaceTokens.kt:47-50 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriSurfaceTokens.kt:370-376 · related\_logic

**修改建议**　复用 resolveKiyoriIsDarkSurface 和 bottomSheetShadowElevation，对齐 KiyoriDraggableBottomDrawer，保留遮罩与滚动。

**验收标准**　用相反极性的 background 和 surface 验证拉柄、投影、圆角，返回只关菜单

**未验证**　verification\_pending · 尚未执行 用相反极性的 background 和 surface 验证拉柄、投影、圆角，返回只关菜单

**界面与交互**　页面 · 文件操作  
　路径 · 文件管理 → 上下文菜单  
　原状态 · 按 background.luminance 设置拉柄和 24/16dp 阴影，自画顶线。主题包可只覆盖 backdropTop，使背景和 surface 分离。  
　目标状态 · 复用 resolveKiyoriIsDarkSurface 和 bottomSheetShadowElevation，对齐 KiyoriDraggableBottomDrawer，保留遮罩与滚动。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 用相反极性的 background 和 surface 验证拉柄、投影、圆角，返回只关菜单  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### B02-02 · P2 · 重命名确认没有复用忙态按钮且状态文案固定中文

浏览与文件 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　文件管理 → 重命名

**操作步骤**　1. 定位 文件管理 → 重命名  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　字段已封装并处理 Done，确认仍直接 Button，处理中、关闭及取消是固定中文，unknown 单独禁用确认。

**预期行为**　空值、重复名、运行中、未知结果和正常提交，Done 与按钮行为一致

**影响**　未知结果状态在其他语言下难区分。

**证据**　源码 · 字段已封装并处理 Done，确认仍直接 Button，处理中、关闭及取消是固定中文，unknown 单独禁用确认。 · main 68fc7760d · 只读源码 · FileManagerRenameDialog.kt L32

**位置**　apps/android/src/main/java/com/kiyori/feature/files/components/FileManagerRenameDialog.kt:32-54 · cause

**修改建议**　接 KiyoriDialogConfirmButton，资源化动作，保持未知状态禁止重提。

**验收标准**　空值、重复名、运行中、未知结果和正常提交，Done 与按钮行为一致

**未验证**　verification\_pending · 尚未执行 空值、重复名、运行中、未知结果和正常提交，Done 与按钮行为一致

**界面与交互**　页面 · 文件操作  
　路径 · 文件管理 → 重命名  
　原状态 · 字段已封装并处理 Done，确认仍直接 Button，处理中、关闭及取消是固定中文，unknown 单独禁用确认。  
　目标状态 · 接 KiyoriDialogConfirmButton，资源化动作，保持未知状态禁止重提。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 空值、重复名、运行中、未知结果和正常提交，Done 与按钮行为一致  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### D01-01 · P2 · 小说样式主动降低交互布局下限

文档与音乐 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　文档 → 小说样式或控制面板

**操作步骤**　1. 定位 文档 → 小说样式或控制面板  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　三处将 LocalMinimumInteractiveComponentSize 设为 36dp。样式内有按钮、滑条和 toggleable 行。专用阅读滑条另有 Initial 手势契约。

**预期行为**　相邻按钮边缘无串触，斜向拖动不带动面板，预览取消后恢复原值

**影响**　紧邻操作更依赖系统触摸扩展。

**证据**　源码 · 三处将 LocalMinimumInteractiveComponentSize 设为 36dp。样式内有按钮、滑条和 toggleable 行。专用阅读滑条另有 Initial 手势契约。 · main 68fc7760d · 只读源码 · DocumentNovelStyleDrawer.kt L61、DocumentNovelControls.kt L318、DocumentNovelControls.kt L414

**位置**　apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelStyleDrawer.kt:61-83 · cause  
　apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelControls.kt:318-330 · cause  
　apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelControls.kt:414-429 · cause  
　apps/android/src/main/java/com/kiyori/feature/documents/DocumentReaderSlider.kt:45-76 · related\_logic

**修改建议**　按 KiyoriSettingsSwitchRow 恢复 48dp 外槽，滑条保留触摸独占，不批量替换。

**验收标准**　相邻按钮边缘无串触，斜向拖动不带动面板，预览取消后恢复原值

**未验证**　verification\_pending · 尚未执行 相邻按钮边缘无串触，斜向拖动不带动面板，预览取消后恢复原值

**界面与交互**　页面 · 文档工作台  
　路径 · 文档 → 小说样式或控制面板  
　原状态 · 三处将 LocalMinimumInteractiveComponentSize 设为 36dp。样式内有按钮、滑条和 toggleable 行。专用阅读滑条另有 Initial 手势契约。  
　目标状态 · 按 KiyoriSettingsSwitchRow 恢复 48dp 外槽，滑条保留触摸独占，不批量替换。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 相邻按钮边缘无串触，斜向拖动不带动面板，预览取消后恢复原值  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### D01-02 · P2 · 批注清除与撤销重做紧邻 34dp

文档与音乐 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　文档 → Office → 批注

**操作步骤**　1. 定位 文档 → Office → 批注  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　撤销、重做、清除三个 IconButton 均为 34dp，书签删除指定 36dp。

**预期行为**　三按钮与书签删除的语义边界互斥，左右边缘点击只调用预期动作

**影响**　密集操作里删除与可逆操作不易分开。

**证据**　源码 · 撤销、重做、清除三个 IconButton 均为 34dp，书签删除指定 36dp。 · main 68fc7760d · 只读源码 · DocumentOfficeChrome.kt L1206、DocumentViewerDrawers.kt L799

**位置**　apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1206-1216 · cause  
　apps/android/src/main/java/com/kiyori/feature/documents/DocumentViewerDrawers.kt:799-809 · cause

**修改建议**　参照 KiyoriActionIconStrip 留足独立目标，分离清除与撤销组，长说明可换行。

**验收标准**　三按钮与书签删除的语义边界互斥，左右边缘点击只调用预期动作

**未验证**　verification\_pending · 尚未执行 三按钮与书签删除的语义边界互斥，左右边缘点击只调用预期动作

**界面与交互**　页面 · 文档工作台  
　路径 · 文档 → Office → 批注  
　原状态 · 撤销、重做、清除三个 IconButton 均为 34dp，书签删除指定 36dp。  
　目标状态 · 参照 KiyoriActionIconStrip 留足独立目标，分离清除与撤销组，长说明可换行。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 三按钮与书签删除的语义边界互斥，左右边缘点击只调用预期动作  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### D02-01 · P2 · 搜索类型与榜单动作仍按紧凑视觉尺寸布局

文档与音乐 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　音乐 → 在线搜索、榜单

**操作步骤**　1. 定位 音乐 → 在线搜索、榜单  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　搜索顶栏已统一但 Tab 自绘为高 34dp 的 clickable Box，榜单播放与随机均 36dp。专用进度条有自绘轨道。

**预期行为**　切类型只更新一次，单曲不露随机，多曲播放准确，长名称下两按钮不互盖

**影响**　高字阶和连续点击时易受限，与播放页手感不同。

**证据**　源码 · 搜索顶栏已统一但 Tab 自绘为高 34dp 的 clickable Box，榜单播放与随机均 36dp。专用进度条有自绘轨道。 · main 68fc7760d · 只读源码 · MusicSearchUi.kt L43、MusicDiscoveryUi.kt L746、MusicPlayerSettingsDrawer.kt L253

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicSearchUi.kt:43-83 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicDiscoveryUi.kt:746-766 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/music/MusicPlayerSettingsDrawer.kt:253-277 · related\_logic

**修改建议**　用 KiyoriFilterStrip 的外槽与选择语义，榜单动作按玻璃图标外槽处理，保留进度条例外。

**验收标准**　切类型只更新一次，单曲不露随机，多曲播放准确，长名称下两按钮不互盖

**未验证**　verification\_pending · 尚未执行 切类型只更新一次，单曲不露随机，多曲播放准确，长名称下两按钮不互盖

**界面与交互**　页面 · 音乐浏览  
　路径 · 音乐 → 在线搜索、榜单  
　原状态 · 搜索顶栏已统一但 Tab 自绘为高 34dp 的 clickable Box，榜单播放与随机均 36dp。专用进度条有自绘轨道。  
　目标状态 · 用 KiyoriFilterStrip 的外槽与选择语义，榜单动作按玻璃图标外槽处理，保留进度条例外。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 切类型只更新一次，单曲不露随机，多曲播放准确，长名称下两按钮不互盖  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### V01-01 · P2 · 番剧详情观看入口未采用悬浮材质

影音 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　番剧 → 详情 → 开始观看

**操作步骤**　1. 定位 番剧 → 详情 → 开始观看  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　详情 ExtendedFloatingActionButton 直接展示中文，后续选源已用可拖拽抽屉，列表背景已有采样层。

**预期行为**　开关、省电、选源和选集分别核查，返回先退路线再退抽屉

**影响**　从列表到详情的悬浮操作不消费同一材质策略。

**证据**　源码 · 详情 ExtendedFloatingActionButton 直接展示中文，后续选源已用可拖拽抽屉，列表背景已有采样层。 · main 68fc7760d · 只读源码 · AnimeDetail.kt L187、AnimeScreen.kt L482、AnimeScreen.kt L750

**位置**　apps/android/src/main/java/com/kiyori/feature/anime/AnimeDetail.kt:187-208 · cause  
　apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:482-498 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/anime/AnimeScreen.kt:750-759 · related\_logic

**修改建议**　用 KiyoriLiquidGlassExtendedFab，在详情实际层级确认兄弟采样，保留选源与返回。

**验收标准**　开关、省电、选源和选集分别核查，返回先退路线再退抽屉

**未验证**　verification\_pending · 尚未执行 开关、省电、选源和选集分别核查，返回先退路线再退抽屉

**界面与交互**　页面 · 番剧与哔哩哔哩  
　路径 · 番剧 → 详情 → 开始观看  
　原状态 · 详情 ExtendedFloatingActionButton 直接展示中文，后续选源已用可拖拽抽屉，列表背景已有采样层。  
　目标状态 · 用 KiyoriLiquidGlassExtendedFab，在详情实际层级确认兄弟采样，保留选源与返回。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 开关、省电、选源和选集分别核查，返回先退路线再退抽屉  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### V01-02 · P2 · 视频详情播放下载与字幕层级各自排版

影音 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　哔哩哔哩 → 分集播放与下载

**操作步骤**　1. 定位 哔哩哔哩 → 分集播放与下载  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　播放 Button、下载 FilledTonalButton、批量 OutlinedButton 和字幕前默认分隔并存，加载和限制说明为中文。已有 FlowRow。

**预期行为**　单集、多集、试看、无字幕和重试状态逐项检查，禁用规则不改变

**影响**　跨语言下未登录、试看与下载状态难统一理解。

**证据**　源码 · 播放 Button、下载 FilledTonalButton、批量 OutlinedButton 和字幕前默认分隔并存，加载和限制说明为中文。已有 FlowRow。 · main 68fc7760d · 只读源码 · BiliDetailContent.kt L234

**位置**　apps/android/src/main/java/com/kiyori/feature/bilibili/BiliDetailContent.kt:234-274 · cause

**修改建议**　KiyoriPrimaryButton 承担播放，保留可流动次操作，使用 0.5dp 分隔与资源化状态。

**验收标准**　单集、多集、试看、无字幕和重试状态逐项检查，禁用规则不改变

**未验证**　verification\_pending · 尚未执行 单集、多集、试看、无字幕和重试状态逐项检查，禁用规则不改变

**界面与交互**　页面 · 番剧与哔哩哔哩  
　路径 · 哔哩哔哩 → 分集播放与下载  
　原状态 · 播放 Button、下载 FilledTonalButton、批量 OutlinedButton 和字幕前默认分隔并存，加载和限制说明为中文。已有 FlowRow。  
　目标状态 · KiyoriPrimaryButton 承担播放，保留可流动次操作，使用 0.5dp 分隔与资源化状态。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 单集、多集、试看、无字幕和重试状态逐项检查，禁用规则不改变  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### S01-01 · P2 · 账号找回两处各自实现重置密码开关

深层设置 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　我的账号 → 找回 → 重置密码

**操作步骤**　1. 定位 我的账号 → 找回 → 重置密码  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　两处均为 Row 加原生 Switch，已有读屏名，关掉时分别清除本地草稿。

**预期行为**　点击标签或开关都只翻转一次，关闭清空两字段，忙态不变

**影响**　同一敏感选择的手感与触区容易分化。

**证据**　源码 · 两处均为 Row 加原生 Switch，已有读屏名，关掉时分别清除本地草稿。 · main 68fc7760d · 只读源码 · KiyoriAccountSection.kt L1341、KiyoriAccountSheets.kt L768

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSection.kt:1341-1359 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAccountSheets.kt:768-795 · cause

**修改建议**　改用 KiyoriSettingsSwitchRow，保留各自的字段清空和 busy 禁用。

**验收标准**　点击标签或开关都只翻转一次，关闭清空两字段，忙态不变

**未验证**　verification\_pending · 尚未执行 点击标签或开关都只翻转一次，关闭清空两字段，忙态不变

**界面与交互**　页面 · 账号与代理  
　路径 · 我的账号 → 找回 → 重置密码  
　原状态 · 两处均为 Row 加原生 Switch，已有读屏名，关掉时分别清除本地草稿。  
　目标状态 · 改用 KiyoriSettingsSwitchRow，保留各自的字段清空和 busy 禁用。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 点击标签或开关都只翻转一次，关闭清空两字段，忙态不变  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### S01-02 · P2 · 网络代理筛选条与规则开关未接入共享控件

深层设置 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　设置 → 网络代理 → 日志、分组与自定义规则

**操作步骤**　1. 定位 设置 → 网络代理 → 日志、分组与自定义规则  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　规则 Switch、分组 FilterChip 及日志级别、来源、匹配动作共五处 FilterChip 调用。来源可再次点击清空。

**预期行为**　验证来源全选及二次取消、计数、已选规则与禁用态，仅测试界面回调

**影响**　选择态颜色、触摸和焦点规则由页面重复定义。

**证据**　源码 · 规则 Switch、分组 FilterChip 及日志级别、来源、匹配动作共五处 FilterChip 调用。来源可再次点击清空。 · main 68fc7760d · 只读源码 · KiyoriNetworkProxyComponents.kt L411、KiyoriNetworkProxyComponents.kt L510、KiyoriNetworkProxySettingsPage.kt L1032

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxyComponents.kt:411-431 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxyComponents.kt:510-535 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt:1032-1069 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriNetworkProxySettingsPage.kt:1789-1809 · cause

**修改建议**　KiyoriSwitch 与 KiyoriFilterStrip 分组，允许取消的来源显式处理重复选择，动作短名资源化。

**验收标准**　验证来源全选及二次取消、计数、已选规则与禁用态，仅测试界面回调

**未验证**　verification\_pending · 尚未执行 验证来源全选及二次取消、计数、已选规则与禁用态，仅测试界面回调

**界面与交互**　页面 · 账号与代理  
　路径 · 设置 → 网络代理 → 日志、分组与自定义规则  
　原状态 · 规则 Switch、分组 FilterChip 及日志级别、来源、匹配动作共五处 FilterChip 调用。来源可再次点击清空。  
　目标状态 · KiyoriSwitch 与 KiyoriFilterStrip 分组，允许取消的来源显式处理重复选择，动作短名资源化。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 验证来源全选及二次取消、计数、已选规则与禁用态，仅测试界面回调  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### S02-01 · P2 · 三组预设与筛选绕过胶囊选择语义

深层设置 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　设置 → 语音超时、播放器视觉预设、权限状态

**操作步骤**　1. 定位 设置 → 语音超时、播放器视觉预设、权限状态  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　超时在 FlowRow 中用 FilterChip，播放器与权限为可滚行另配颜色，后者还显示动态计数。

**预期行为**　0 秒语义保持为从不，权限计数变化不清除选择，预设切换保留窄屏单列

**影响**　相似互斥选择缺少统一单选反馈。

**证据**　源码 · 超时在 FlowRow 中用 FilterChip，播放器与权限为可滚行另配颜色，后者还显示动态计数。 · main 68fc7760d · 只读源码 · KiyoriAssistantExperienceSettingsPages.kt L832、KiyoriPlayerSettingsPage.kt L813、KiyoriPermissionsSettingsPage.kt L354

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriAssistantExperienceSettingsPages.kt:832-853 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriPlayerSettingsPage.kt:813-843 · cause  
　apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriPermissionsSettingsPage.kt:354-383 · cause

**修改建议**　超时保留换行并使用 KiyoriCapsuleChip，其他两处按 KiyoriFilterStrip 处理。

**验收标准**　0 秒语义保持为从不，权限计数变化不清除选择，预设切换保留窄屏单列

**未验证**　verification\_pending · 尚未执行 0 秒语义保持为从不，权限计数变化不清除选择，预设切换保留窄屏单列

**界面与交互**　页面 · 语音与权限  
　路径 · 设置 → 语音超时、播放器视觉预设、权限状态  
　原状态 · 超时在 FlowRow 中用 FilterChip，播放器与权限为可滚行另配颜色，后者还显示动态计数。  
　目标状态 · 超时保留换行并使用 KiyoriCapsuleChip，其他两处按 KiyoriFilterStrip 处理。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 0 秒语义保持为从不，权限计数变化不清除选择，预设切换保留窄屏单列  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### S02-02 · P2 · 工具权限展开行缺少状态与按压联动

深层设置 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　设置 → 工具权限 → 工具条目

**操作步骤**　1. 定位 设置 → 工具权限 → 工具条目  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　普通 clickable 切换 editing，只用无描述箭头表达展开收起，未在该行提供展开状态说明。

**预期行为**　关闭与展开可听辨，写入锁定不响应，滚动取消无残留高亮

**影响**　读屏用户难获知是否已展开，滚动接管缺少共享反馈。

**证据**　源码 · 普通 clickable 切换 editing，只用无描述箭头表达展开收起，未在该行提供展开状态说明。 · main 68fc7760d · 只读源码 · ToolPermissionSettingsScreen.kt L277  
　源码 · 共享展开行有中文默认说明与箭头描述，用 clickable 切换并已有减弱动效处理。 · main 68fc7760d · 只读源码 · KiyoriSettingsControls.kt L503–559

**位置**　apps/android/src/main/java/com/kiyori/feature/settings/screens/ToolPermissionSettingsScreen.kt:277-311 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt:503-559 · related\_logic

**修改建议**　参考 KiyoriSettingsExpandableRow 的结构，显式传本地化说明。该组件本身仍为普通点击，需由 G05 统一按压与展开状态，工具权限页避免重复朗读。

**验收标准**　关闭与展开可听辨，写入锁定不响应，滚动取消无残留高亮

**未验证**　verification\_pending · 尚未执行 关闭与展开可听辨，写入锁定不响应，滚动取消无残留高亮

**界面与交互**　页面 · 语音与权限  
　路径 · 设置 → 工具权限 → 工具条目  
　原状态 · 普通 clickable 切换 editing，只用无描述箭头表达展开收起，未在该行提供展开状态说明。  
　目标状态 · 参考 KiyoriSettingsExpandableRow 的结构，显式传本地化说明。该组件本身仍为普通点击，需由 G05 统一按压与展开状态，工具权限页避免重复朗读。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 关闭与展开可听辨，写入锁定不响应，滚动取消无残留高亮  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### S03-01 · P1 · 主题包应用与取消挤在缩进后的 34dp 行

深层设置 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　设置 → 界面定制 → 主题包 → 预览

**操作步骤**　1. 定位 设置 → 界面定制 → 主题包 → 预览  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　整行首尾再留 48/8dp，应用、取消预览、预览等四种按钮定高 34dp 并直接使用中文。

**预期行为**　280dp、2×、长译名下预览和提交均可达，取消恢复原包，忙态禁用

**影响**　窄屏大字可能难以同时辨认预览和提交，影响撤销选择。

**证据**　源码 · 整行首尾再留 48/8dp，应用、取消预览、预览等四种按钮定高 34dp 并直接使用中文。 · main 68fc7760d · 只读源码 · KiyoriThemePacksSection.kt L677

**位置**　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriThemePacksSection.kt:677-734 · cause

**修改建议**　按 KiyoriPrimaryButton 和次操作分级，窄屏撤掉前导缩进并换行，触区至少 48dp。

**验收标准**　280dp、2×、长译名下预览和提交均可达，取消恢复原包，忙态禁用

**未验证**　verification\_pending · 尚未执行 280dp、2×、长译名下预览和提交均可达，取消恢复原包，忙态禁用

**界面与交互**　页面 · 主题包操作  
　路径 · 设置 → 界面定制 → 主题包 → 预览  
　原状态 · 整行首尾再留 48/8dp，应用、取消预览、预览等四种按钮定高 34dp 并直接使用中文。  
　目标状态 · 按 KiyoriPrimaryButton 和次操作分级，窄屏撤掉前导缩进并换行，触区至少 48dp。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 280dp、2×、长译名下预览和提交均可达，取消恢复原包，忙态禁用  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### S04-01 · P2 · 引导重看标题和进度缺少大字空间

深层设置 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　首启或设置 → 使用引导

**操作步骤**　1. 定位 首启或设置 → 使用引导  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　顶栏固定 48dp，返回始终占位，标题、重看、进度、跳过均限单行，重看为中文字面量。已有 paneTitle。

**预期行为**　六页逐屏测试首启和重看、返回占位、横滑取消及读屏焦点，不改变同意流程

**影响**　长步骤名与跳过同排时关键信息可能被挤掉。

**证据**　源码 · 顶栏固定 48dp，返回始终占位，标题、重看、进度、跳过均限单行，重看为中文字面量。已有 paneTitle。 · main 68fc7760d · 只读源码 · KiyoriOnboardingScreen.kt L868、KiyoriOnboardingDesign.kt L26

**位置**　apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingScreen.kt:868-946 · cause  
　apps/android/src/main/java/com/kiyori/integration/ai/onboarding/KiyoriOnboardingDesign.kt:26-33 · related\_logic

**修改建议**　按 KiyoriCompactTopBar 的最小高度思路给进度第二行，保留唯一触摸手势入口。

**验收标准**　六页逐屏测试首启和重看、返回占位、横滑取消及读屏焦点，不改变同意流程

**未验证**　verification\_pending · 尚未执行 六页逐屏测试首启和重看、返回占位、横滑取消及读屏焦点，不改变同意流程

**界面与交互**　页面 · 引导与首启  
　路径 · 首启或设置 → 使用引导  
　原状态 · 顶栏固定 48dp，返回始终占位，标题、重看、进度、跳过均限单行，重看为中文字面量。已有 paneTitle。  
　目标状态 · 按 KiyoriCompactTopBar 的最小高度思路给进度第二行，保留唯一触摸手势入口。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 六页逐屏测试首启和重看、返回占位、横滑取消及读屏焦点，不改变同意流程  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### T01-01 · P1 · 题图移除操作直接绑定在 14dp 图标

工具子页 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　题库 → 编辑题目 → 多个题图附件

**操作步骤**　1. 定位 题库 → 编辑题目 → 多个题图附件  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　附件间隔 6dp，关闭 Icon 使用 size\(14.dp\).clickable，所有图片同名“移除图片”，动作按 idx 删除。

**预期行为**　添加三图，按语义和边缘点击中图，仅删除第二项，重排后序号与焦点一致

**影响**　目标小且名称重复，容易选错附件。

**证据**　源码 · 附件间隔 6dp，关闭 Icon 使用 size\(14.dp\).clickable，所有图片同名“移除图片”，动作按 idx 删除。 · main 68fc7760d · 只读源码 · QuestionBankSharedUi.kt L1025

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/questionbank/ui/QuestionBankSharedUi.kt:1025-1058 · cause

**修改建议**　保留图形大小，加 48dp 外部按钮和带序号的资源名，FlowRow 按实宽换行。

**验收标准**　添加三图，按语义和边缘点击中图，仅删除第二项，重排后序号与焦点一致

**未验证**　verification\_pending · 尚未执行 添加三图，按语义和边缘点击中图，仅删除第二项，重排后序号与焦点一致

**界面与交互**　页面 · 题库  
　路径 · 题库 → 编辑题目 → 多个题图附件  
　原状态 · 附件间隔 6dp，关闭 Icon 使用 size\(14.dp\).clickable，所有图片同名“移除图片”，动作按 idx 删除。  
　目标状态 · 保留图形大小，加 48dp 外部按钮和带序号的资源名，FlowRow 按实宽换行。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 添加三图，按语义和边缘点击中图，仅删除第二项，重排后序号与焦点一致  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### T02-01 · P1 · 外部编辑导出最多三个次动作挤在一行

工具子页 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　外部 EDIT 或分享 → 图片编辑 → 导出

**操作步骤**　1. 定位 外部 EDIT 或分享 → 图片编辑 → 导出  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　API 29 起支持回传副本时，另排保存图库、SAF、分享三等份，两侧各 16dp、间隔 8dp。另有指定输出动作。

**预期行为**　回传、内部保存及指定输出三分支下 2× 字号和 IME 可滚达全部操作，点击只派发一次

**影响**　280dp 三槽每个至多约 77dp，图标和内距后长译文可用空间很少。

**证据**　源码 · API 29 起支持回传副本时，另排保存图库、SAF、分享三等份，两侧各 16dp、间隔 8dp。另有指定输出动作。 · main 68fc7760d · 只读源码 · EditorExportSheet.kt L352、ImageEditorActivity.kt L59、ImageEditorScreen.kt L844

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/EditorExportSheet.kt:352-433 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorActivity.kt:59-71 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/imageprocessing/ImageEditorScreen.kt:844-858 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:136-162 · related\_logic

**修改建议**　保留首要返回动作，次操作按 KiyoriListRow 分行或自适应换行，保持 DeferredExportAction 互斥。

**验收标准**　回传、内部保存及指定输出三分支下 2× 字号和 IME 可滚达全部操作，点击只派发一次

**未验证**　verification\_pending · 尚未执行 回传、内部保存及指定输出三分支下 2× 字号和 IME 可滚达全部操作，点击只派发一次

**界面与交互**　页面 · 图片编辑与剪辑  
　路径 · 外部 EDIT 或分享 → 图片编辑 → 导出  
　原状态 · API 29 起支持回传副本时，另排保存图库、SAF、分享三等份，两侧各 16dp、间隔 8dp。另有指定输出动作。  
　目标状态 · 保留首要返回动作，次操作按 KiyoriListRow 分行或自适应换行，保持 DeferredExportAction 互斥。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 回传、内部保存及指定输出三分支下 2× 字号和 IME 可滚达全部操作，点击只派发一次  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### T02-02 · P2 · 剪辑导出页各阶段固定双列并重复默认线

工具子页 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　剪辑 → 导出 → 开始、处理中

**操作步骤**　1. 定位 剪辑 → 导出 → 开始、处理中  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　导出页上下分隔只调色，空闲按 38/62 分配，运行时取消与禁用进度按钮等宽。主编辑页导出已有 48dp。

**预期行为**　空闲、进行中、取消中与失败的可点击集合正确，2× 下取消入口完整

**影响**　处理状态占掉一半操作宽度，易与可执行按钮混淆。

**证据**　源码 · 导出页上下分隔只调色，空闲按 38/62 分配，运行时取消与禁用进度按钮等宽。主编辑页导出已有 48dp。 · main 68fc7760d · 只读源码 · StudioExportSheet.kt L159、StudioExportSheet.kt L515、MediaStudioScreen.kt L539

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioExportSheet.kt:159-179 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/StudioExportSheet.kt:515-559 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/ffmpegtoolbox/studio/ui/MediaStudioScreen.kt:539-556 · cause

**修改建议**　KiyoriPrimaryButton 配状态说明和独立取消，窄屏纵排，使用 outlineWidth。

**验收标准**　空闲、进行中、取消中与失败的可点击集合正确，2× 下取消入口完整

**未验证**　verification\_pending · 尚未执行 空闲、进行中、取消中与失败的可点击集合正确，2× 下取消入口完整

**界面与交互**　页面 · 图片编辑与剪辑  
　路径 · 剪辑 → 导出 → 开始、处理中  
　原状态 · 导出页上下分隔只调色，空闲按 38/62 分配，运行时取消与禁用进度按钮等宽。主编辑页导出已有 48dp。  
　目标状态 · KiyoriPrimaryButton 配状态说明和独立取消，窄屏纵排，使用 outlineWidth。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 空闲、进行中、取消中与失败的可点击集合正确，2× 下取消入口完整  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### T03-01 · P2 · 天气城市和设置各自固定顶栏高度

工具子页 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　天气 → 城市管理或天气设置

**操作步骤**　1. 定位 天气 → 城市管理或天气设置  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　两处保留状态栏、安全区和 IME，另写 56dp 顶行、48dp 返回与中文大标题。设置根已提供内容色。

**预期行为**　侧切口、三键与键盘切换时标题不裁切，顶边仅消费一次，返回恢复天空页

**影响**　长标题大字号时可用高度受限，不能随共享顶栏策略变化。

**证据**　源码 · 两处保留状态栏、安全区和 IME，另写 56dp 顶行、48dp 返回与中文大标题。设置根已提供内容色。 · main 68fc7760d · 只读源码 · WeatherCityManageScreen.kt L143、WeatherSettingsScreen.kt L111

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherCityManageScreen.kt:143-177 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/weather/ui/WeatherSettingsScreen.kt:111-154 · cause

**修改建议**　改 KiyoriCompactTopBar，保留安全区唯一消费和天空页独立配色，抽取标题资源。

**验收标准**　侧切口、三键与键盘切换时标题不裁切，顶边仅消费一次，返回恢复天空页

**未验证**　verification\_pending · 尚未执行 侧切口、三键与键盘切换时标题不裁切，顶边仅消费一次，返回恢复天空页

**界面与交互**　页面 · 天气与监控  
　路径 · 天气 → 城市管理或天气设置  
　原状态 · 两处保留状态栏、安全区和 IME，另写 56dp 顶行、48dp 返回与中文大标题。设置根已提供内容色。  
　目标状态 · 改 KiyoriCompactTopBar，保留安全区唯一消费和天空页独立配色，抽取标题资源。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 侧切口、三键与键盘切换时标题不裁切，顶边仅消费一次，返回恢复天空页  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### T03-02 · P1 · 采样间隔弹窗用非滚动列承载四条长说明

工具子页 · 风险 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　性能监控 → 采样间隔设置

**操作步骤**　1. 定位 性能监控 → 采样间隔设置  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　四个两行以上的候选在 Column 内，锁定时再加提示。Surface 用 clickable 和视觉选中标记，未给出单选语义。通用弹窗将 text 原样转发。

**预期行为**　短屏 2× 能滚到末项并关闭，读屏恰有一个选中项，记录中选择无效

**影响**　短窗口大字时末项可能难触达，读屏不易辨认当前采样值。

**证据**　源码 · 四个两行以上的候选在 Column 内，锁定时再加提示。Surface 用 clickable 和视觉选中标记，未给出单选语义。通用弹窗将 text 原样转发。 · main 68fc7760d · 只读源码 · PerformanceMonitorScreen.kt L806、KiyoriAlertDialog.kt L68

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/performance/PerformanceMonitorScreen.kt:806-861 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriAlertDialog.kt:68-100 · related\_logic

**修改建议**　改为有界可滚列表与 selectableGroup，按 KiyoriChoiceDialog 模式保留说明和记录锁。

**验收标准**　短屏 2× 能滚到末项并关闭，读屏恰有一个选中项，记录中选择无效

**未验证**　verification\_pending · 尚未执行 短屏 2× 能滚到末项并关闭，读屏恰有一个选中项，记录中选择无效

**界面与交互**　页面 · 天气与监控  
　路径 · 性能监控 → 采样间隔设置  
　原状态 · 四个两行以上的候选在 Column 内，锁定时再加提示。Surface 用 clickable 和视觉选中标记，未给出单选语义。通用弹窗将 text 原样转发。  
　目标状态 · 改为有界可滚列表与 selectableGroup，按 KiyoriChoiceDialog 模式保留说明和记录锁。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 短屏 2× 能滚到末项并关闭，读屏恰有一个选中项，记录中选择无效  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### T04-01 · P2 · 拍题追问提示与操作名称固定中文，24dp 为已登记例外

工具子页 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　拍题 → AI 回答 → 继续追问

**操作步骤**　1. 定位 拍题 → AI 回答 → 继续追问  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　追问占位、复制反馈和发送描述直接写中文。24dp 原生字段在 KiyoriDialogAndFieldContractTest 中有明确例外，发送按钮为 48dp。

**预期行为**　空草稿与缺少会话禁发，三行输入、键盘关闭和取消不丢草稿

**影响**　切换语言时提示与读屏动作名仍为中文。未判定例外字段的焦点或外观有缺陷。

**证据**　源码 · 追问占位、复制反馈和发送描述直接写中文。24dp 原生字段在 KiyoriDialogAndFieldContractTest 中有明确例外，发送按钮为 48dp。 · main 68fc7760d · 只读源码 · PhotoWorkbenchScreen.kt L545、KiyoriDialogAndFieldContractTest.kt L70–81

**位置**　apps/android/src/main/java/com/kiyori/feature/camera/PhotoWorkbenchScreen.kt:545-559 · cause  
　apps/android/src/test/java/com/kiyori/ui/components/KiyoriDialogAndFieldContractTest.kt:70-81 · test

**修改建议**　保留已登记的 24dp 胶囊与三行限制，将操作说明、占位与复制反馈改为资源，保持草稿所有权。

**验收标准**　空草稿与缺少会话禁发，三行输入、键盘关闭和取消不丢草稿  
　切换语言验证发送名称与复制反馈，例外只覆盖既有追问字段。

**未验证**　verification\_pending · 尚未执行 空草稿与缺少会话禁发，三行输入、键盘关闭和取消不丢草稿

**界面与交互**　页面 · 拍题与数据工具  
　路径 · 拍题 → AI 回答 → 继续追问  
　原状态 · 追问占位、复制反馈和发送描述直接写中文。24dp 原生字段在 KiyoriDialogAndFieldContractTest 中有明确例外，发送按钮为 48dp。  
　目标状态 · 保留已登记的 24dp 胶囊与三行限制，将操作说明、占位与复制反馈改为资源，保持草稿所有权。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 空草稿与缺少会话禁发，三行输入、键盘关闭和取消不丢草稿  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### T04-02 · P2 · SQL 可访问列表的单元格点击行没有最低高度

工具子页 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　SQL 查看 → 列表 → 单元格

**操作步骤**　1. 定位 SQL 查看 → 列表 → 单元格  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　每行直接 clickable 后只加上下 4dp，值最多两行。底部切换和复制已有 48dp。

**预期行为**　单行、空值和长值分别按键盘及点击选取，打开正确列，分页后仍可读

**影响**　短值密排时相邻选择容易混淆。

**证据**　源码 · 每行直接 clickable 后只加上下 4dp，值最多两行。底部切换和复制已有 48dp。 · main 68fc7760d · 只读源码 · SqlViewerScreen.kt L302、SqlViewerScreen.kt L337

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/sqlviewer/SqlViewerScreen.kt:302-315 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/sqlviewer/SqlViewerScreen.kt:337-362 · cause

**修改建议**　使用 KiyoriListRow 或等价 48dp 交互行，保留完整值弹窗及表格模式。

**验收标准**　单行、空值和长值分别按键盘及点击选取，打开正确列，分页后仍可读

**未验证**　verification\_pending · 尚未执行 单行、空值和长值分别按键盘及点击选取，打开正确列，分页后仍可读

**界面与交互**　页面 · 拍题与数据工具  
　路径 · SQL 查看 → 列表 → 单元格  
　原状态 · 每行直接 clickable 后只加上下 4dp，值最多两行。底部切换和复制已有 48dp。  
　目标状态 · 使用 KiyoriListRow 或等价 48dp 交互行，保留完整值弹窗及表格模式。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 单行、空值和长值分别按键盘及点击选取，打开正确列，分页后仍可读  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### T04-03 · P2 · 日志回到底部按钮缩到 44dp 且缺本地列表采样

工具子页 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　日志控制台 → 实时流 → 上翻列表

**操作步骤**　1. 定位 日志控制台 → 实时流 → 上翻列表  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　已改 KiyoriLiquidGlassFab，但传 size 44dp。该文件未给 FAB 挂列表兄弟采样，导航栏避让已设置。

**预期行为**　超过 12 条且离开末尾才出现，点击追尾，省电释放层，Snackbar 不遮挡

**影响**　目标仍偏紧，若无外层源只呈微霜。

**证据**　源码 · 已改 KiyoriLiquidGlassFab，但传 size 44dp。该文件未给 FAB 挂列表兄弟采样，导航栏避让已设置。 · main 68fc7760d · 只读源码 · LogConsoleScreen.kt L757、KiyoriDshPrimitives.kt L425

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/logcat/LogConsoleScreen.kt:757-788 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshPrimitives.kt:425-454 · related\_logic

**修改建议**　恢复完整外槽，列表与按钮拆为 KiyoriLiquidGlassBackdropBox 两层。

**验收标准**　超过 12 条且离开末尾才出现，点击追尾，省电释放层，Snackbar 不遮挡

**未验证**　verification\_pending · 尚未执行 超过 12 条且离开末尾才出现，点击追尾，省电释放层，Snackbar 不遮挡

**界面与交互**　页面 · 拍题与数据工具  
　路径 · 日志控制台 → 实时流 → 上翻列表  
　原状态 · 已改 KiyoriLiquidGlassFab，但传 size 44dp。该文件未给 FAB 挂列表兄弟采样，导航栏避让已设置。  
　目标状态 · 恢复完整外槽，列表与按钮拆为 KiyoriLiquidGlassBackdropBox 两层。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 超过 12 条且离开末尾才出现，点击追尾，省电释放层，Snackbar 不遮挡  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### T04-04 · P3 · 调试工具在玻璃卡上叠放多个独立 FAB

工具子页 · 体验 · 轻微 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　UI 调试 → 悬浮操作组

**操作步骤**　1. 定位 UI 调试 → 悬浮操作组  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　操作容器指定 24dp，内部分析、监听、最小化使用独立 FloatingActionButton；反馈卡为 16dp。

**预期行为**　最小化回调存在和缺席都检查，监听和分析状态可独立辨别

**影响**　重复高强调底色导致同层动作主次不清。

**证据**　源码 · 操作容器指定 24dp，内部分析、监听、最小化使用独立 FloatingActionButton；反馈卡为 16dp。 · main 68fc7760d · 只读源码 · UIDebuggerComponents.kt L232、UIDebuggerComponents.kt L266、UIDebuggerComponents.kt L296

**位置**　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt:232-249 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt:266-286 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt:296-335 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/screens/uidebugger/UIDebuggerComponents.kt:352-362 · cause

**修改建议**　按 KiyoriActionIconStrip 分配统一 48dp 槽，保留监听状态色，卡面归一到形状令牌。

**验收标准**　最小化回调存在和缺席都检查，监听和分析状态可独立辨别

**未验证**　verification\_pending · 尚未执行 最小化回调存在和缺席都检查，监听和分析状态可独立辨别

**界面与交互**　页面 · 拍题与数据工具  
　路径 · UI 调试 → 悬浮操作组  
　原状态 · 操作容器指定 24dp，内部分析、监听、最小化使用独立 FloatingActionButton；反馈卡为 16dp。  
　目标状态 · 按 KiyoriActionIconStrip 分配统一 48dp 槽，保留监听状态色，卡面归一到形状令牌。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 最小化回调存在和缺席都检查，监听和分析状态可独立辨别  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### X01-01 · P2 · 记忆目录内层对话框仍是原生表单

记忆与扩展 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　记忆库 → 目录 → 空间管理

**操作步骤**　1. 定位 记忆库 → 目录 → 空间管理  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　外层已是 KiyoriModalBottomDrawer；创建改名和删除空间直接 AlertDialog，名称和路径仍 OutlinedTextField。

**预期行为**　新增、改名、删除与路径错误各走原回调，Back 只关顶层

**影响**　抽屉进二级弹窗出现两套表单样式。

**证据**　源码 · 外层已是 KiyoriModalBottomDrawer；创建改名和删除空间直接 AlertDialog，名称和路径仍 OutlinedTextField。 · main 68fc7760d · 只读源码 · FolderNavigator.kt L107、FolderNavigator.kt L149、FolderNavigator.kt L607

**位置**　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/memory/screens/FolderNavigator.kt:107-126 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/memory/screens/FolderNavigator.kt:149-166 · cause  
　apps/android/src/compatibility/java/com/ai/assistance/operit/ui/features/memory/screens/FolderNavigator.kt:607-617 · cause  
　apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt:295-305 · related\_logic

**修改建议**　KiyoriAlertDialog 与 KiyoriOutlinedTextField，保留默认空间约束、路径错误和一次性确认。

**验收标准**　新增、改名、删除与路径错误各走原回调，Back 只关顶层

**未验证**　verification\_pending · 尚未执行 新增、改名、删除与路径错误各走原回调，Back 只关顶层

**界面与交互**　页面 · 记忆库  
　路径 · 记忆库 → 目录 → 空间管理  
　原状态 · 外层已是 KiyoriModalBottomDrawer；创建改名和删除空间直接 AlertDialog，名称和路径仍 OutlinedTextField。  
　目标状态 · KiyoriAlertDialog 与 KiyoriOutlinedTextField，保留默认空间约束、路径错误和一次性确认。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 新增、改名、删除与路径错误各走原回调，Back 只关顶层  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### X01-02 · P2 · 图谱与列表浮动操作均绕开玻璃组件

记忆与扩展 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　记忆库 → 列表新增或图谱框选

**操作步骤**　1. 定位 记忆库 → 列表新增或图谱框选  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　图谱按状态堆叠移动、删除、框选和连线四个 FAB，列表为 ExtendedFloatingActionButton；已有导航栏避让。

**预期行为**　列表、框选、空选和连线各态验证，操作不误触节点，删除仍需确认

**影响**　多个同等醒目的入口占据图谱右下角。

**证据**　源码 · 图谱按状态堆叠移动、删除、框选和连线四个 FAB，列表为 ExtendedFloatingActionButton；已有导航栏避让。 · main 68fc7760d · 只读源码 · MemoryScreen.kt L236、MemoryLibraryContent.kt L665

**位置**　apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryScreen.kt:236-282 · cause  
　apps/android/src/main/java/com/kiyori/feature/knowledge/screens/MemoryLibraryContent.kt:665-686 · cause

**修改建议**　列表用 KiyoriLiquidGlassExtendedFab，图谱选中后用动作条分组保留红色危险语义，采样不含控件。

**验收标准**　列表、框选、空选和连线各态验证，操作不误触节点，删除仍需确认

**未验证**　verification\_pending · 尚未执行 列表、框选、空选和连线各态验证，操作不误触节点，删除仍需确认

**界面与交互**　页面 · 记忆库  
　路径 · 记忆库 → 列表新增或图谱框选  
　原状态 · 图谱按状态堆叠移动、删除、框选和连线四个 FAB，列表为 ExtendedFloatingActionButton；已有导航栏避让。  
　目标状态 · 列表用 KiyoriLiquidGlassExtendedFab，图谱选中后用动作条分组保留红色危险语义，采样不含控件。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 列表、框选、空选和连线各态验证，操作不误触节点，删除仍需确认  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### X02-01 · P2 · 发布按钮未跟随市场浮层样式

记忆与扩展 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　扩展市场 → 登录后管理

**操作步骤**　1. 定位 扩展市场 → 登录后管理  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　MarketManageScaffold 在登录后使用普通加号 FloatingActionButton，CustomScaffold 原样转交 FAB 并将内容 inset 设零。

**预期行为**　未登录不显示，登录发布一次，三键和横屏下检查底距及省电状态

**影响**　发布入口未共享玻璃和按压策略，边缘距离还取决于外层。

**证据**　源码 · MarketManageScaffold 在登录后使用普通加号 FloatingActionButton，CustomScaffold 原样转交 FAB 并将内容 inset 设零。 · main 68fc7760d · 只读源码 · MarketManageComponents.kt L62、UnifiedMarketManageScreen.kt L128、CustomScaffold.kt L15

**位置**　apps/android/src/main/java/com/kiyori/feature/extensions/components/MarketManageComponents.kt:62-97 · cause  
　apps/android/src/main/java/com/kiyori/feature/extensions/screens/UnifiedMarketManageScreen.kt:128-139 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/CustomScaffold.kt:15-38 · related\_logic

**修改建议**　用 KiyoriLiquidGlassFab 和页面兄弟采样，外层已消费时不重复加安全区。

**验收标准**　未登录不显示，登录发布一次，三键和横屏下检查底距及省电状态

**未验证**　verification\_pending · 尚未执行 未登录不显示，登录发布一次，三键和横屏下检查底距及省电状态

**界面与交互**　页面 · 扩展市场  
　路径 · 扩展市场 → 登录后管理  
　原状态 · MarketManageScaffold 在登录后使用普通加号 FloatingActionButton，CustomScaffold 原样转交 FAB 并将内容 inset 设零。  
　目标状态 · 用 KiyoriLiquidGlassFab 和页面兄弟采样，外层已消费时不重复加安全区。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 未登录不显示，登录发布一次，三键和横屏下检查底距及省电状态  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### X02-02 · P3 · 脚本编辑器外壳留有旧圆角和固定高度

记忆与扩展 · 体验 · 轻微 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　扩展 → 执行脚本 → 编辑代码

**操作步骤**　1. 定位 扩展 → 执行脚本 → 编辑代码  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　代码区使用 16dp KiyoriGlassCard 包固定 160dp 透明 TextField，参数区已用 KiyoriOutlinedTextField。

**预期行为**　2× 和 IME 下光标可见，执行中不可写，长 prompt 不退化成单行

**影响**　长脚本放大后可见行数少，旧圆角和周边字段不同。

**证据**　源码 · 代码区使用 16dp KiyoriGlassCard 包固定 160dp 透明 TextField，参数区已用 KiyoriOutlinedTextField。 · main 68fc7760d · 只读源码 · ScriptExecutionDialog.kt L117、ScriptExecutionDialog.kt L167

**位置**　apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/ScriptExecutionDialog.kt:117-151 · cause  
　apps/android/src/main/java/com/kiyori/feature/extensions/dialogs/ScriptExecutionDialog.kt:167-188 · cause

**修改建议**　按 KiyoriUiShapes.card 和行数约束调整，保留等宽编辑、执行只读及参数多行。

**验收标准**　2× 和 IME 下光标可见，执行中不可写，长 prompt 不退化成单行

**未验证**　verification\_pending · 尚未执行 2× 和 IME 下光标可见，执行中不可写，长 prompt 不退化成单行

**界面与交互**　页面 · 扩展市场  
　路径 · 扩展 → 执行脚本 → 编辑代码  
　原状态 · 代码区使用 16dp KiyoriGlassCard 包固定 160dp 透明 TextField，参数区已用 KiyoriOutlinedTextField。  
　目标状态 · 按 KiyoriUiShapes.card 和行数约束调整，保留等宽编辑、执行只读及参数多行。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 2× 和 IME 下光标可见，执行中不可写，长 prompt 不退化成单行  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### F01-01 · P1 · 画布节点未给触控回调提供等价语义动作

工作流 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工作流 → 画布 → 打开或长按节点

**操作步骤**　1. 定位 工作流 → 画布 → 打开或长按节点  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　120×80dp 原生 Card 通过两个 pointerInput 分别处理点按长按和拖动，tryAwaitRelease 的结果未参与点击条件，调用者传入节点回调。节点本体无等价点击和长按语义。

**预期行为**　语义点击与长按各触发一次，拖动或取消不触发点击，缩放后对应正确节点

**影响**　辅助技术可能只能读取文字，取消手势也需验证是否误开。

**证据**　源码 · 120×80dp 原生 Card 通过两个 pointerInput 分别处理点按长按和拖动，tryAwaitRelease 的结果未参与点击条件，调用者传入节点回调。节点本体无等价点击和长按语义。 · main 68fc7760d · 只读源码 · DraggableNodeCard.kt L108、DraggableNodeCard.kt L221、DraggableNodeCard.kt L306

**位置**　apps/android/src/main/java/com/kiyori/feature/workflows/components/DraggableNodeCard.kt:108-160 · cause  
　apps/android/src/main/java/com/kiyori/feature/workflows/components/DraggableNodeCard.kt:221-233 · cause  
　apps/android/src/main/java/com/kiyori/feature/workflows/components/DraggableNodeCard.kt:306-316 · cause  
　apps/android/src/main/java/com/kiyori/feature/workflows/components/GridWorkflowCanvas.kt:687-741 · related\_logic

**修改建议**　保留自定义拖动和几何例外，补充命名的语义操作、键盘激活、明确取消路径和同源反馈。

**验收标准**　语义点击与长按各触发一次，拖动或取消不触发点击，缩放后对应正确节点

**未验证**　verification\_pending · 尚未执行 语义点击与长按各触发一次，拖动或取消不触发点击，缩放后对应正确节点

**界面与交互**　页面 · 节点交互  
　路径 · 工作流 → 画布 → 打开或长按节点  
　原状态 · 120×80dp 原生 Card 通过两个 pointerInput 分别处理点按长按和拖动，tryAwaitRelease 的结果未参与点击条件，调用者传入节点回调。节点本体无等价点击和长按语义。  
　目标状态 · 保留自定义拖动和几何例外，补充命名的语义操作、键盘激活、明确取消路径和同源反馈。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 语义点击与长按各触发一次，拖动或取消不触发点击，缩放后对应正确节点  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### F01-02 · P2 · 列表与详情使用两套展开按钮

工作流 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工作流 → 列表与详情 → 展开动作

**操作步骤**　1. 定位 工作流 → 列表与详情 → 展开动作  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　列表已用玻璃 FAB 却在外部旋转整个按钮，详情用原生 FAB 且只转图标。两文件未给此槽布置自己的采样源。

**预期行为**　展开、收起、返回、禁用动效和省电组合下，图标状态与菜单一致且只触发一次

**影响**　相同操作的材质、旋转范围与减弱动效行为不一致。

**证据**　源码 · 列表已用玻璃 FAB 却在外部旋转整个按钮，详情用原生 FAB 且只转图标。两文件未给此槽布置自己的采样源。 · main 68fc7760d · 只读源码 · WorkflowListScreen.kt L95、WorkflowListScreen.kt L170、WorkflowDetailScreen.kt L146

**位置**　apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:95-103 · cause  
　apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowListScreen.kt:170-185 · cause  
　apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:146-155 · cause  
　apps/android/src/main/java/com/kiyori/feature/workflows/screens/WorkflowDetailScreen.kt:236-253 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/CustomScaffold.kt:15-38 · related\_logic

**修改建议**　统一 KiyoriLiquidGlassFab 的图标动画及展开状态，内容采样和 FAB 分层。

**验收标准**　展开、收起、返回、禁用动效和省电组合下，图标状态与菜单一致且只触发一次

**未验证**　verification\_pending · 尚未执行 展开、收起、返回、禁用动效和省电组合下，图标状态与菜单一致且只触发一次

**界面与交互**　页面 · 节点交互  
　路径 · 工作流 → 列表与详情 → 展开动作  
　原状态 · 列表已用玻璃 FAB 却在外部旋转整个按钮，详情用原生 FAB 且只转图标。两文件未给此槽布置自己的采样源。  
　目标状态 · 统一 KiyoriLiquidGlassFab 的图标动画及展开状态，内容采样和 FAB 分层。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 展开、收起、返回、禁用动效和省电组合下，图标状态与菜单一致且只触发一次  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G06-01 · P1 · 17 个共享组件文案键在五个目标语种未见专属翻译

设计系统 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　切换应用语言 → 搜索、日志或安装按钮

**操作步骤**　1. 定位 切换应用语言 → 搜索、日志或安装按钮  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　locales\_config 声明七语种。解析 app 主资源下所有 values 目录的 string，组件默认文件的 17 个键在英语全部有定义，在 ko、es、ms、id、pt-rBR 与 pt 均为零。

**预期行为**　逐个 locale 对拍 17 个键和参数，强制切换后检查搜索、复制、展开与安装状态语义。

**影响**　搜索清除、日志折叠和安装状态即使通过资源读取，非中英文仍可能回到默认中文。

**证据**　源码 · locales\_config 声明七语种。解析 app 主资源下所有 values 目录的 string，组件默认文件的 17 个键在英语全部有定义，在 ko、es、ms、id、pt-rBR 与 pt 均为零。 · main 68fc7760d · 只读源码 · strings\_dsh\_components.xml L3、locales\_config.xml L2

**位置**　apps/android/src/main/res/values/strings\_dsh\_components.xml:3-19 · related\_logic  
　apps/android/src/main/res/values-en/strings\_dsh\_components.xml:3-19 · related\_logic  
　apps/android/src/main/res/xml/locales\_config.xml:2-10 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt:755-774 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt:988-1012 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt:1128-1155 · related\_logic

**修改建议**　沿现有资源补齐五语种，保持名称与格式参数，优先覆盖读屏状态和短标签。

**验收标准**　逐个 locale 对拍 17 个键和参数，强制切换后检查搜索、复制、展开与安装状态语义。

**未验证**　verification\_pending · 逐个 locale 对拍 17 个键和参数，强制切换后检查搜索、复制、展开与安装状态语义。

**界面与交互**　页面 · 七语种共享资源  
　路径 · 切换应用语言 → 搜索、日志或安装按钮  
　原状态 · locales\_config 声明七语种。解析 app 主资源下所有 values 目录的 string，组件默认文件的 17 个键在英语全部有定义，在 ko、es、ms、id、pt-rBR 与 pt 均为零。  
　目标状态 · 沿现有资源补齐五语种，保持名称与格式参数，优先覆盖读屏状态和短标签。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 逐个 locale 对拍 17 个键和参数，强制切换后检查搜索、复制、展开与安装状态语义。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W06-01 · P1 · 签名开关走工坊独立配色，未使用宿主对比策略

应用工坊 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工坊 → 构建 → 独立签名

**操作步骤**　1. 定位 工坊 → 构建 → 独立签名  
　2. 按所列行段核对状态条件和控件，再在隔离测试环境执行验收。

**当前行为**　构建行调用 WtaSwitch。上游 WtaControls 未列入替换集，直接给原生 Switch 配色和触感。宿主 KiyoriSwitch 会检查浅色旋钮与强调色对比并显示勾选。

**预期行为**　用明亮与暗色强调色、禁用和自带图标逐项检查，点行与开关均只变更一次，不修改签名状态所有者。

**影响**　相同主题下开关形态和状态提示不同，简单替换还可能重复触感。

**证据**　源码 · 构建行调用 WtaSwitch。上游 WtaControls 未列入替换集，直接给原生 Switch 配色和触感。宿主 KiyoriSwitch 会检查浅色旋钮与强调色对比并显示勾选。 · main 68fc7760d · 只读源码 · WtaControls.kt L112、WebToAppDesign.kt L53、integration.py L22

**位置**　libraries/webtoapp/upstream/app/src/main/java/com/webtoapp/ui/design/WtaControls.kt:112-144 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:53-78 · cause  
　tools/webtoapp/integration.py:22-42 · cause  
　tools/webtoapp/integration.py:258-274 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/BuildApkScreen.kt:751-760 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:187-231 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:239-277 · cause

**修改建议**　由工坊设计桥为宿主路径提供统一 Switch 插槽，保留原 thumbContent、禁用与单次触感。集中处理其他工坊改造的生成接线。

**验收标准**　用明亮与暗色强调色、禁用和自带图标逐项检查，点行与开关均只变更一次，不修改签名状态所有者。

**未验证**　verification\_pending · 用明亮与暗色强调色、禁用和自带图标逐项检查，点行与开关均只变更一次，不修改签名状态所有者。

**界面与交互**　页面 · 控件适配与上游接线  
　路径 · 工坊 → 构建 → 独立签名  
　原状态 · 构建行调用 WtaSwitch。上游 WtaControls 未列入替换集，直接给原生 Switch 配色和触感。宿主 KiyoriSwitch 会检查浅色旋钮与强调色对比并显示勾选。  
　目标状态 · 由工坊设计桥为宿主路径提供统一 Switch 插槽，保留原 thumbContent、禁用与单次触感。集中处理其他工坊改造的生成接线。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 用明亮与暗色强调色、禁用和自带图标逐项检查，点行与开关均只变更一次，不修改签名状态所有者。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G07-01 · P2 · 聊天玻璃的二次限幅会压平高段设置

设计系统 · 体验 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　玻璃效果 → AI 对话 → 透明输入框

**操作步骤**　1. 定位 玻璃效果 → AI 对话 → 透明输入框  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　全局接受 0–70。输入框叠加 0.06 或 0.10，Modifier.liquidGlass 把和限制在 4–60 后强制启用。以 60、61、70 输入均得到 60，主底栏直接传递全局配置。

**预期行为**　对拍 0、42、50、54、60、61、70 及两种增量，固定选定曲线端点与单调性，分别验证浅深背景的文字对比。

**影响**　同档位下两处传给浮层的参数不同。局部增色可能用于保证可读性，像素差异待测。

**证据**　源码 · 全局接受 0–70。输入框叠加 0.06 或 0.10，Modifier.liquidGlass 把和限制在 4–60 后强制启用。以 60、61、70 输入均得到 60，主底栏直接传递全局配置。 · main 68fc7760d · 只读源码 · LiquidGlass.kt L273–292

**位置**　apps/android/src/main/java/com/kiyori/design/theme/LiquidGlass.kt:273-292 · cause  
　apps/android/src/main/java/com/kiyori/feature/chat/components/style/input/common/KiyoriSharedComposerComponents.kt:260-268 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriGlobalAppearance.kt:121-136 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriBottomBar.kt:465-478 · related\_logic  
　apps/android/src/main/java/com/kiyori/feature/settings/screens/appearance/KiyoriLiquidGlassSettingsPage.kt:164-177 · related\_logic

**修改建议**　把叠加和截断抽为纯函数。先确认聊天对比度意图，再按全局上限归一或明确保留专用曲线，不改独立开关和存储值。

**验收标准**　对拍 0、42、50、54、60、61、70 及两种增量，固定选定曲线端点与单调性，分别验证浅深背景的文字对比。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 透明输入框  
　路径 · 玻璃效果 → AI 对话 → 透明输入框  
　原状态 · 全局接受 0–70。输入框叠加 0.06 或 0.10，Modifier.liquidGlass 把和限制在 4–60 后强制启用。以 60、61、70 输入均得到 60，主底栏直接传递全局配置。  
　目标状态 · 把叠加和截断抽为纯函数。先确认聊天对比度意图，再按全局上限归一或明确保留专用曲线，不改独立开关和存储值。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 对拍 0、42、50、54、60、61、70 及两种增量，固定选定曲线端点与单调性，分别验证浅深背景的文字对比。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### B03-01 · P2 · 大小过滤抽屉的操作和字段提示未随语言切换

浏览与文件 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　文件管理设置 → 过滤小图片或小文档 → 自定义大小

**操作步骤**　1. 定位 文件管理设置 → 过滤小图片或小文档 → 自定义大小  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　抽屉与描边字段已共享，底部仍为原生 TextButton 和 Button。预设、单位说明、非法值提示、两处摘要是中文。测试按中文字面量定位。

**预期行为**　分别验证图片和文档偏好。0、负数、溢出禁用提交，取消零写入，合法 KB 仅换算并提交一次，280dp 加 IME 仍可确认。

**影响**　切语言时输入错误及提交动作仍沿用中文。直接替换文案会牵动现有测试定位。

**证据**　源码 · 抽屉与描边字段已共享，底部仍为原生 TextButton 和 Button。预设、单位说明、非法值提示、两处摘要是中文。测试按中文字面量定位。 · main 68fc7760d · 只读源码 · FileSizeFilterSheet.kt L19–65、KiyoriFileManagerSettingsPage.kt L156–161

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/FileSizeFilterSheet.kt:19-65 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:156-161 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:241-250 · entry  
　apps/android/src/test/java/com/kiyori/app/ai/shell/FileSizeFilterSheetTest.kt:22-52 · test

**修改建议**　保留 KiyoriModalBottomDrawer、KiyoriDrawerScaffold 与单选组，接 KiyoriPrimaryButton 和取消槽，入口与选项共用带参数的资源，测试按当前语言取值。

**验收标准**　分别验证图片和文档偏好。0、负数、溢出禁用提交，取消零写入，合法 KB 仅换算并提交一次，280dp 加 IME 仍可确认。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 自定义大小  
　路径 · 文件管理设置 → 过滤小图片或小文档 → 自定义大小  
　原状态 · 抽屉与描边字段已共享，底部仍为原生 TextButton 和 Button。预设、单位说明、非法值提示、两处摘要是中文。测试按中文字面量定位。  
　目标状态 · 保留 KiyoriModalBottomDrawer、KiyoriDrawerScaffold 与单选组，接 KiyoriPrimaryButton 和取消槽，入口与选项共用带参数的资源，测试按当前语言取值。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 分别验证图片和文档偏好。0、负数、溢出禁用提交，取消零写入，合法 KB 仅换算并提交一次，280dp 加 IME 仍可确认。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### B03-02 · P2 · 四个路径设置行和编辑弹窗保留局部按压与动作样式

浏览与文件 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　文件管理设置 → 启动目录或工作区 → 编辑路径

**操作步骤**　1. 定位 文件管理设置 → 启动目录或工作区 → 编辑路径  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　四项共享 FileSettingsPathRow。行用普通 clickable，尾箭头已自动镜像。编辑弹窗和字段已共享，确认与取消仍为 TextButton，动作与校验提示写在页面中。

**预期行为**　四种入口用长路径和 RTL 验证单次打开、滚动取消、保存错误不关闭及空值规则，沿用 Linux 工作区独立校验。

**影响**　路径较长时需保留整行说明空间，直接换成固定尾值槽会挤压路径。滚动取消和焦点反馈待测。

**证据**　源码 · 四项共享 FileSettingsPathRow。行用普通 clickable，尾箭头已自动镜像。编辑弹窗和字段已共享，确认与取消仍为 TextButton，动作与校验提示写在页面中。 · main 68fc7760d · 只读源码 · KiyoriFileManagerSettingsPage.kt L341–397、KiyoriFileManagerSettingsPage.kt L441–463

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:190-196 · entry  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:341-397 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/KiyoriFileManagerSettingsPage.kt:441-463 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt:215-240 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriAlertDialog.kt:103-133 · related\_logic

**修改建议**　保留路径占满正文的布局，采用 KiyoriListRow 的标题结构或同轮廓 kiyoriTactileClickable，接 KiyoriDialogConfirmButton 与 KiyoriDialogDismissButton，文案走资源。

**验收标准**　四种入口用长路径和 RTL 验证单次打开、滚动取消、保存错误不关闭及空值规则，沿用 Linux 工作区独立校验。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 编辑路径  
　路径 · 文件管理设置 → 启动目录或工作区 → 编辑路径  
　原状态 · 四项共享 FileSettingsPathRow。行用普通 clickable，尾箭头已自动镜像。编辑弹窗和字段已共享，确认与取消仍为 TextButton，动作与校验提示写在页面中。  
　目标状态 · 保留路径占满正文的布局，采用 KiyoriListRow 的标题结构或同轮廓 kiyoriTactileClickable，接 KiyoriDialogConfirmButton 与 KiyoriDialogDismissButton，文案走资源。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 四种入口用长路径和 RTL 验证单次打开、滚动取消、保存错误不关闭及空值规则，沿用 Linux 工作区独立校验。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### S05-01 · P2 · Codex 两个编辑抽屉和配置预览的动作规格分散

深层设置 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　Codex 设置 → 补充指令、默认工作区路径和配置预览

**操作步骤**　1. 定位 Codex 设置 → 补充指令、默认工作区路径和配置预览  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　三个抽屉已用统一外壳。两个编辑器的主次按钮等权，最低 46dp，预览复制按钮最低 44dp。标题、校验和复制状态直接写中文。

**预期行为**　280dp、2.0× 加 IME 验证清空、跟随默认和保存。保持 2000 与 512 限制、路径判断、去空格与禁用规则，复制只用模拟数据。

**影响**　长译名与窄窗下动作布局需要复测，最低布局值本身不能确定触控面积。

**证据**　源码 · 三个抽屉已用统一外壳。两个编辑器的主次按钮等权，最低 46dp，预览复制按钮最低 44dp。标题、校验和复制状态直接写中文。 · main 68fc7760d · 只读源码 · CodexSettingsPage.kt L1012–1057、CodexSettingsPage.kt L1062–1109、CodexSettingsPage.kt L1114–1162

**位置**　apps/android/src/main/java/com/kiyori/app/ai/shell/CodexSettingsPage.kt:1012-1057 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/CodexSettingsPage.kt:1062-1109 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/CodexSettingsPage.kt:1114-1162 · cause  
　apps/android/src/main/java/com/kiyori/app/ai/shell/CodexSettingsPage.kt:1164-1170 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:1124-1143 · related\_logic

**修改建议**　复用 KiyoriSheetActionRow 的排版与 KiyoriPrimaryButton，按可用宽度换行。保留 KiyoriOutlinedTextField、等宽预览和复制状态，操作文案资源化。

**验收标准**　280dp、2.0× 加 IME 验证清空、跟随默认和保存。保持 2000 与 512 限制、路径判断、去空格与禁用规则，复制只用模拟数据。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 补充指令、默认工作区路径和配置预览  
　路径 · Codex 设置 → 补充指令、默认工作区路径和配置预览  
　原状态 · 三个抽屉已用统一外壳。两个编辑器的主次按钮等权，最低 46dp，预览复制按钮最低 44dp。标题、校验和复制状态直接写中文。  
　目标状态 · 复用 KiyoriSheetActionRow 的排版与 KiyoriPrimaryButton，按可用宽度换行。保留 KiyoriOutlinedTextField、等宽预览和复制状态，操作文案资源化。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 280dp、2.0× 加 IME 验证清空、跟随默认和保存。保持 2000 与 512 限制、路径判断、去空格与禁用规则，复制只用模拟数据。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### D01-03 · P2 · Office 子栏返回与阅读设置前进箭头固定物理方向

文档与音乐 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　文档 → Office 格式子栏或小说设置 → 返回与下钻

**操作步骤**　1. 定位 文档 → Office 格式子栏或小说设置 → 返回与下钻  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　应用声明支持 RTL。三处返回格式传 ChevronLeft 给 40dp 的 SecondaryIconButton，列表及小说分组使用 ChevronRight。缩进和撤销另有 AutoMirrored 实现。

**预期行为**　在 LTR、RTL 逐项进入并返回原分组，断言图标方向、语义顺序、独立 48dp 槽和原命令参数。

**影响**　强制 RTL 下，导航方向可能与自动镜像的同页操作不一致。分组标题还用作回调参数。

**证据**　源码 · 应用声明支持 RTL。三处返回格式传 ChevronLeft 给 40dp 的 SecondaryIconButton，列表及小说分组使用 ChevronRight。缩进和撤销另有 AutoMirrored 实现。 · main 68fc7760d · 只读源码 · DocumentOfficeChrome.kt L228–231、249–252、284–287、421–430、1318–1329，DocumentNovelControls.kt L329–342

**位置**　apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:228-231 · cause  
　apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:249-252 · cause  
　apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:284-287 · cause  
　apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:421-430 · cause  
　apps/android/src/main/java/com/kiyori/feature/documents/DocumentOfficeChrome.kt:1318-1329 · cause  
　apps/android/src/main/java/com/kiyori/feature/documents/DocumentNovelControls.kt:329-342 · cause  
　apps/android/src/main/AndroidManifest.xml:110-115 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt:719-725 · related\_logic

**修改建议**　逻辑导航采用 AutoMirrored，按 KiyoriGlassIconButton 外槽与 KiyoriListRow 处理。分离分组显示名与原回调值，勿反转文档坐标与翻页偏好。

**验收标准**　在 LTR、RTL 逐项进入并返回原分组，断言图标方向、语义顺序、独立 48dp 槽和原命令参数。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 返回与下钻  
　路径 · 文档 → Office 格式子栏或小说设置 → 返回与下钻  
　原状态 · 应用声明支持 RTL。三处返回格式传 ChevronLeft 给 40dp 的 SecondaryIconButton，列表及小说分组使用 ChevronRight。缩进和撤销另有 AutoMirrored 实现。  
　目标状态 · 逻辑导航采用 AutoMirrored，按 KiyoriGlassIconButton 外槽与 KiyoriListRow 处理。分离分组显示名与原回调值，勿反转文档坐标与翻页偏好。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 在 LTR、RTL 逐项进入并返回原分组，断言图标方向、语义顺序、独立 48dp 槽和原命令参数。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### W01-04 · P2 · 工坊工具行保留普通点击与固定右箭头

应用工坊 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　应用工坊 → 工具入口 → AI 协作打包

**操作步骤**　1. 定位 应用工坊 → 工具入口 → AI 协作打包  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　HomeScreen 内有 17 处 KiyoriToolRow 调用。双行布局最低 56dp，仅徽章经设计桥，行用 clickable，尾图标 ChevronRight。AI 创作卡也固定朝右。

**预期行为**　对 17 个调用点核对原回调，长译文和 RTL 检查双行至少 64dp、滚动取消、键盘聚焦及一次激活。

**影响**　与共享导航行的高度及 RTL 表达不同。17 是静态调用数，并非同时可见行数。

**证据**　源码 · HomeScreen 内有 17 处 KiyoriToolRow 调用。双行布局最低 56dp，仅徽章经设计桥，行用 clickable，尾图标 ChevronRight。AI 创作卡也固定朝右。 · main 68fc7760d · 只读源码 · HomeScreen.kt L1817–1842、HomeScreen.kt L2135–2170

**位置**　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1570-1593 · entry  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1817-1842 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:2135-2170 · cause  
　libraries/webtoapp/src/main/java/com/webtoapp/embedded/WebToAppDesign.kt:138-150 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/webtoapp/KiyoriWebToAppChrome.kt:379-389 · related\_logic  
　apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt:217-233 · related\_logic  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1594-1687 · entry  
　libraries/webtoapp/src/main/java/com/webtoapp/ui/screens/HomeScreen.kt:1763-1788 · entry

**修改建议**　由 W06 单独维护 WebToAppChrome 行插槽，宿主委托 KiyoriSettingsNavRow 或 KiyoriListRow。W01 只接入调用、镜像前进箭头并资源化标签。

**验收标准**　对 17 个调用点核对原回调，长译文和 RTL 检查双行至少 64dp、滚动取消、键盘聚焦及一次激活。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · AI 协作打包  
　路径 · 应用工坊 → 工具入口 → AI 协作打包  
　原状态 · HomeScreen 内有 17 处 KiyoriToolRow 调用。双行布局最低 56dp，仅徽章经设计桥，行用 clickable，尾图标 ChevronRight。AI 创作卡也固定朝右。  
　目标状态 · 由 W06 单独维护 WebToAppChrome 行插槽，宿主委托 KiyoriSettingsNavRow 或 KiyoriListRow。W01 只接入调用、镜像前进箭头并资源化标签。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 对 17 个调用点核对原回调，长译文和 RTL 检查双行至少 64dp、滚动取消、键盘聚焦及一次激活。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### N01-04 · P2 · 设置分类的进入与局部返回未采用镜像导航图标

图片生成 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　图片生成 → 设置分类 → 全部设置

**操作步骤**　1. 定位 图片生成 → 设置分类 → 全部设置  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　分类末尾固定 ChevronRight，page 为空时返回按钮固定 ChevronLeft。常规返回另经 page.back 和 BackHandler，分类按稳定键保存。

**预期行为**　注入有、无 page 两个环境，LTR 和 RTL 下进入与返回方向互反。动态移除性能分类不串页，返回仅触发一次。

**影响**　强制 RTL 时两种层级导航缺乏统一方向约束。局部返回只在没有页面导航上下文时显示。

**证据**　源码 · 分类末尾固定 ChevronRight，page 为空时返回按钮固定 ChevronLeft。常规返回另经 page.back 和 BackHandler，分类按稳定键保存。 · main 68fc7760d · 只读源码 · KiyoriImageGenerationChrome.kt L550–559、KiyoriImageGenerationChrome.kt L579–589

**位置**　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:501-517 · related\_logic  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:550-559 · cause  
　apps/android/src/main/java/com/kiyori/integration/imagegeneration/KiyoriImageGenerationChrome.kt:579-589 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/settings/KiyoriSettingsControls.kt:319-329 · related\_logic  
　apps/android/src/main/AndroidManifest.xml:110-115 · related\_logic

**修改建议**　分类接带 AutoMirrored 箭头的 KiyoriSettingsNavRow，局部返回用 AutoMirrored.ArrowBack，资源化带分类名的标签，保留原返回分派。

**验收标准**　注入有、无 page 两个环境，LTR 和 RTL 下进入与返回方向互反。动态移除性能分类不串页，返回仅触发一次。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 全部设置  
　路径 · 图片生成 → 设置分类 → 全部设置  
　原状态 · 分类末尾固定 ChevronRight，page 为空时返回按钮固定 ChevronLeft。常规返回另经 page.back 和 BackHandler，分类按稳定键保存。  
　目标状态 · 分类接带 AutoMirrored 箭头的 KiyoriSettingsNavRow，局部返回用 AutoMirrored.ArrowBack，资源化带分类名的标签，保留原返回分派。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 注入有、无 page 两个环境，LTR 和 RTL 下进入与返回方向互反。动态移除性能分类不串页，返回仅触发一次。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### P03-04 · P3 · 两个 Tasker 配置入口和语音引擎的系统标签写死

诊断与外部 · 体验 · 轻微 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　外部入口 → Tasker 配置列表或系统文字转语音引擎选择

**操作步骤**　1. 定位 外部入口 → Tasker 配置列表或系统文字转语音引擎选择  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　两个导出配置 Activity 的 android:label 分别为 AI Agent Action 和 Kiyori Workflow，导出的 TTS 服务标签为 Kiyori 语音引擎，均用字面量。

**预期行为**　校验合并清单只改变标签引用，按 locale 读取三项资源，外部宿主显示与重载另验。

**影响**　系统或第三方读取应用标签时拿到固定语言。实际展示取决于外部宿主。

**证据**　源码 · 两个导出配置 Activity 的 android:label 分别为 AI Agent Action 和 Kiyori Workflow，导出的 TTS 服务标签为 Kiyori 语音引擎，均用字面量。 · main 68fc7760d · 只读源码 · AndroidManifest.xml L538–546、AndroidManifest.xml L692–700、AndroidManifest.xml L762–773

**位置**　apps/android/src/main/AndroidManifest.xml:538-546 · cause  
　apps/android/src/main/AndroidManifest.xml:692-700 · cause  
　apps/android/src/main/AndroidManifest.xml:762-773 · cause

**修改建议**　仅将三处 label 指向字符串资源，保留产品名、组件、导出标志、过滤器和服务元数据。

**验收标准**　校验合并清单只改变标签引用，按 locale 读取三项资源，外部宿主显示与重载另验。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · Tasker 配置列表或系统文字转语音引擎选择  
　路径 · 外部入口 → Tasker 配置列表或系统文字转语音引擎选择  
　原状态 · 两个导出配置 Activity 的 android:label 分别为 AI Agent Action 和 Kiyori Workflow，导出的 TTS 服务标签为 Kiyori 语音引擎，均用字面量。  
　目标状态 · 仅将三处 label 指向字符串资源，保留产品名、组件、导出标志、过滤器和服务元数据。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 校验合并清单只改变标签引用，按 locale 读取三项资源，外部宿主显示与重载另验。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### R02-07 · P3 · 文档交接失败提示未使用阅读资源

阅读 · 体验 · 轻微 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　文档工作台 → 交给阅读 → 只读文档打开失败

**操作步骤**　1. 定位 文档工作台 → 交给阅读 → 只读文档打开失败  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　非导出 DocumentReadActivity 捕获普通异常时以中文 Toast 提示，取消异常继续抛出。外部 ReaderImportActivity 对无效输入使用独立字符串资源。

**预期行为**　模拟普通失败、取消与成功。仅普通失败显示一次对应语言提示，不泄露 URI 或正文，外部导入提示不变。

**影响**　阅读语言变化时交接错误仍为中文，不能与外部导入参数无效混为同一错误。

**证据**　源码 · 非导出 DocumentReadActivity 捕获普通异常时以中文 Toast 提示，取消异常继续抛出。外部 ReaderImportActivity 对无效输入使用独立字符串资源。 · main 68fc7760d · 只读源码 · DocumentReadActivity.kt L38–64

**位置**　libraries/reader/app/src/main/java/io/legado/app/embedded/DocumentReadActivity.kt:38-64 · cause  
　libraries/reader/app/src/main/java/io/legado/app/embedded/ReaderImportActivity.kt:16-28 · related\_logic  
　libraries/reader/app/src/main/AndroidManifest.xml:29-35 · entry  
　libraries/reader/app/src/main/AndroidManifest.xml:132-132 · entry

**修改建议**　在阅读模块增加独立错误资源，沿用 Toast 与 finish，保留取消传播、只读授权、任务栈及脱敏日志。

**验收标准**　模拟普通失败、取消与成功。仅普通失败显示一次对应语言提示，不泄露 URI 或正文，外部导入提示不变。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 只读文档打开失败  
　路径 · 文档工作台 → 交给阅读 → 只读文档打开失败  
　原状态 · 非导出 DocumentReadActivity 捕获普通异常时以中文 Toast 提示，取消异常继续抛出。外部 ReaderImportActivity 对无效输入使用独立字符串资源。  
　目标状态 · 在阅读模块增加独立错误资源，沿用 Toast 与 finish，保留取消传播、只读授权、任务栈及脱敏日志。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 模拟普通失败、取消与成功。仅普通失败显示一次对应语言提示，不泄露 URI 或正文，外部导入提示不变。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G05-03 · P2 · 抽屉动作行的选中状态只影响装饰与字重

设计系统 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　工具箱 → 工具操作抽屉 → 固定与取消固定

**操作步骤**　1. 定位 工具箱 → 工具操作抽屉 → 固定与取消固定  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　KiyoriSheetActionRow 用普通 clickable 和 Button 角色，selected 只影响字重与无描述勾选，带 trailing 时不画勾。工具箱传入 favorite、inAiDrawer，部分标题已有动作提示。

**预期行为**　以普通命令、已固定、未固定、带尾槽及保存中为夹具，检查状态仅播一次、取消不触发及双行至少 64dp。

**影响**　读屏可以读到动作标签，但共享行没有提供独立选择状态。普通执行命令不应统一播报未选中。

**证据**　源码 · KiyoriSheetActionRow 用普通 clickable 和 Button 角色，selected 只影响字重与无描述勾选，带 trailing 时不画勾。工具箱传入 favorite、inAiDrawer，部分标题已有动作提示。 · main 68fc7760d · 只读源码 · KiyoriDshControls.kt L1124–1157、KiyoriDshControls.kt L1185–1224

**位置**　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:1124-1157 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:1185-1224 · cause  
　apps/android/src/main/java/com/kiyori/feature/toolbox/ToolboxPage.kt:687-727 · entry  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt:215-260 · related\_logic

**修改建议**　区分命令和有状态选项，只为后者加本地化状态或选中语义，复用同源按压与焦点环。保留现有动作名、禁用门控与尾控件。

**验收标准**　以普通命令、已固定、未固定、带尾槽及保存中为夹具，检查状态仅播一次、取消不触发及双行至少 64dp。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 固定与取消固定  
　路径 · 工具箱 → 工具操作抽屉 → 固定与取消固定  
　原状态 · KiyoriSheetActionRow 用普通 clickable 和 Button 角色，selected 只影响字重与无描述勾选，带 trailing 时不画勾。工具箱传入 favorite、inAiDrawer，部分标题已有动作提示。  
　目标状态 · 区分命令和有状态选项，只为后者加本地化状态或选中语义，复用同源按压与焦点环。保留现有动作名、禁用门控与尾控件。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 以普通命令、已固定、未固定、带尾槽及保存中为夹具，检查状态仅播一次、取消不触发及双行至少 64dp。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### B01-03 · P2 · 浏览器媒体候选动作抽屉仍指定两处 16dp 卡片

浏览与文件 · 体验 · 一般 · 已确认依据 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　浏览器 → 媒体候选 → 操作抽屉

**操作步骤**　1. 定位 浏览器 → 媒体候选 → 操作抽屉  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　BrowserMediaCandidateActionDialog 已用 KiyoriModalBottomDrawer 和 KiyoriSheetActionRow。两处卡片指定 16dp，播放、边下边播和悬浮小窗播放等动作直接写中文，分隔已用标准宽度。

**预期行为**　核对音频和视频、可播与仅可下载、支持与不支持小窗的动作集合，280dp 大字能到达末项且只触发一次。

**影响**　外壳统一后内部圆角与语言仍不一致，候选就绪状态会改变可用操作。

**证据**　源码 · BrowserMediaCandidateActionDialog 已用 KiyoriModalBottomDrawer 和 KiyoriSheetActionRow。两处卡片指定 16dp，播放、边下边播和悬浮小窗播放等动作直接写中文，分隔已用标准宽度。 · main 68fc7760d · 只读源码 · WebSessionMediaCandidateSheet.kt L634–663、WebSessionMediaCandidateSheet.kt L701–773

**位置**　apps/android/src/main/java/com/kiyori/feature/browser/WebSessionMediaCandidateSheet.kt:634-663 · cause  
　apps/android/src/main/java/com/kiyori/feature/browser/WebSessionMediaCandidateSheet.kt:701-773 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshControls.kt:120-126 · related\_logic

**修改建议**　摘要卡采用 KiyoriUiShapes.card，动作组采用 groupCard，动作文本按资源解析，保留现有抽屉、动作行与发丝线。

**验收标准**　核对音频和视频、可播与仅可下载、支持与不支持小窗的动作集合，280dp 大字能到达末项且只触发一次。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 操作抽屉  
　路径 · 浏览器 → 媒体候选 → 操作抽屉  
　原状态 · BrowserMediaCandidateActionDialog 已用 KiyoriModalBottomDrawer 和 KiyoriSheetActionRow。两处卡片指定 16dp，播放、边下边播和悬浮小窗播放等动作直接写中文，分隔已用标准宽度。  
　目标状态 · 摘要卡采用 KiyoriUiShapes.card，动作组采用 groupCard，动作文本按资源解析，保留现有抽屉、动作行与发丝线。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 核对音频和视频、可播与仅可下载、支持与不支持小窗的动作集合，280dp 大字能到达末项且只触发一次。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

### G05-04 · P2 · 概览卡页脚有独立点击源但没有对应缩放反馈

设计系统 · 体验 · 一般 · 条件成立 · 成本未知 · 回归风险未知

**影响对象**　用户、开发者

**场景**　共享概览卡 → 分别激活标题和页脚

**操作步骤**　1. 定位 共享概览卡 → 分别激活标题和页脚  
　2. 在隔离夹具中按验收条件切换配置，记录布局、语义和回调。

**当前行为**　KiyoriDshOverviewCard 将 headInteraction 的 kiyoriPressScale 放在整张卡上。页脚 footerInteraction 只连接 clickable 和 ripple。页脚已有 48dp 可点击布局。

**预期行为**　四种回调组合分别验证有无点击语义、焦点环、滚动取消、减弱动效和回调互斥。

**影响**　头部按压可影响整卡，页脚却不驱动相同反馈。是否在具体页面出现取决于双回调配置。

**证据**　源码 · KiyoriDshOverviewCard 将 headInteraction 的 kiyoriPressScale 放在整张卡上。页脚 footerInteraction 只连接 clickable 和 ripple。页脚已有 48dp 可点击布局。 · main 68fc7760d · 只读源码 · KiyoriDshLayoutKit.kt L275–300、KiyoriDshLayoutKit.kt L360–383

**位置**　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt:275-300 · cause  
　apps/android/src/main/java/com/kiyori/ui/components/KiyoriDshLayoutKit.kt:360-383 · cause  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriMotion.kt:204-229 · related\_logic  
　apps/android/src/main/java/com/kiyori/design/theme/KiyoriPressable.kt:215-260 · related\_logic

**修改建议**　对头部和页脚分别绑定各自的交互源及轮廓，使用 kiyoriTactileClickable 或同源焦点与缩放，去掉重复整卡缩放。

**验收标准**　四种回调组合分别验证有无点击语义、焦点环、滚动取消、减弱动效和回调互斥。

**未验证**　verification\_pending · 未执行场景验收、真机渲染与交互检查。

**界面与交互**　页面 · 分别激活标题和页脚  
　路径 · 共享概览卡 → 分别激活标题和页脚  
　原状态 · KiyoriDshOverviewCard 将 headInteraction 的 kiyoriPressScale 放在整张卡上。页脚 footerInteraction 只连接 clickable 和 ripple。页脚已有 48dp 可点击布局。  
　目标状态 · 对头部和页脚分别绑定各自的交互源及轮廓，使用 kiyoriTactileClickable 或同源焦点与缩放，去掉重复整卡缩放。  
　窗口 · 待测 280dp、360dp、600dp 与横屏短窗  
　字体倍率 · 待测 1.0 / 1.3 / 2.0  
　主题 · both  
　交互 · 待验 四种回调组合分别验证有无点击语义、焦点环、滚动取消、减弱动效和回调互斥。  
　无障碍 · verification\_pending · TalkBack 名称、角色、状态与焦点顺序，键盘、触控边界

## 验证边界与剩余风险

- verification\_pending · 280dp、2.0×、浅深及对比主题、API 32/33、三键与手势、IME、TalkBack、七语种和进程切换均未现场执行。
- 扫描以 Git 跟踪输入为准。文本级命中用于定位，不推断所有调用已在运行，也不推断实际能耗、读屏结果或像素。
- createdAt 沿用初稿观察时间。agent.model 为初稿自报标识，续跑未独立核验，不代表续跑模型。
- verification\_pending · 真机渲染与交互、强制 RTL、实际触控边界和外部宿主展示均未执行。每个文件对应报告内证据，并非对未列页面的无遗漏保证。
