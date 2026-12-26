# 施工图 C｜全仓 Markdown 统一规范、事实纠偏与门禁增强

基于 20261226-wave0-deadcode-arch-docs 实测基线与 settings.gradle.kts 源码核验，交付全仓 Markdown 统一规范、模块数/Room 版本/旧路径/状态冲突逐文件纠偏表、同目录重复编号治理与 check\_documentation.py 四项自动化门禁增强施工图。

## 观察范围与基线

- 架构评审 · 20261226-blueprint-c-docs-standard
- 2026-12-26T15:25:00\+08:00
- Antigravity · Gemini · local
- 68fc7760d3534b1aef3dce568ac951cba609ddd8 · main · 干净
- 全仓 Git 跟踪 888 份及门禁覆盖 816 份 Markdown 文档规范与索引
- docs/doc-src/dev-core/REPOSITORY\_LAYOUT.md、docs/SCRIPT\_DEV\_GUIDE.md、docs/CATALOG.md 与专项 TODO 状态一致性
- ci/script/check\_documentation.py 自动化门禁增强设计

## 未检查的范围

- 根 README.md 与 README.en.md 正文修改（需另行补齐五项说明与双语核对）
- docs/TODO/history/ 历史证据与许可证原文改写
- 主仓文件实际写入与远端 CI 执行

## 用户与 Agent 场景

- 文档事实纠偏
- 目录索引与命名统一
- 自动化文档检查防退化

## 推荐处理顺序

- C-DRIFT
- C-INDEX

## 交付边界与施工图索引

施工图 C 完整施工正文已保存至 work/20261226-blueprint-c-docs/blueprint.md（UTF-8 SHA-256: 078a5a5cc6022685da11b4f00eed9a1d4bbd40d5954d455d4b737723fa49aa6b）。按 Batch C1（事实漂移纠偏）→ Batch C2（命名与归档映射）→ Batch C3（30 篇长文导航与排版）→ Batch C4（check\_documentation.py 门禁增强）串行实施，每批以 check\_documentation.py 与 check\_formal\_readiness.py 验收。

## 统一规范与门禁增强摘要

明确 UTF-8 无 BOM \+ LF \+ 唯一一级标题 \+ 连续层级 \+ 180 行长文页内目录阈值；强制 docs/doc-src/ 使用小写 snake\_case、docs/TODO/\<topic\>/ 禁止重复数字前缀；在 check\_documentation.py 中新增 settings.gradle.kts 18 模块一致性守卫、重复前缀检查、长文导航检查与 completed/verification\_pending 状态冲突检查。

## 审查记录

### C-DRIFT · P1 · 模块清单与示例脚本相对现行仓库存在事实漂移

docs/doc-src 与 docs/SCRIPT\_DEV\_GUIDE.md · 优化 · 一般 · 已确认依据 · 成本低 · 回归风险低

**影响对象**　开发者、Agent

**场景**　开发者或 Agent 查阅 REPOSITORY\_LAYOUT.md 与 SCRIPT\_DEV\_GUIDE.md 定位模块与脚本路径。

**操作步骤**　1. 对照 settings.gradle.kts 核对 REPOSITORY\_LAYOUT.md 模块列表  
　2. 核对 SCRIPT\_DEV\_GUIDE.md 示例路径与现行目录

**当前行为**　settings.gradle.kts 实际声明 18 个模块（含 :nightmare、:webtoapp、:webtoapp:shell、:agent-runtime-contract、:codex-runtime、:antigravity-runtime 及三个 reader 模块），但 REPOSITORY\_LAYOUT.md 仍停留在旧 13 模块；SCRIPT\_DEV\_GUIDE.md 保留失效 Windows 路径与旧脚本样例。

**预期行为**　权威布局文档、脚本开发指南与真实 Gradle/目录结构逐项一致，且由文档检查器自动防退化。

**影响**　误导开发者与 Agent 在错误路径放置脚本或漏跑新增模块测试。

**证据**　源码 · 实测 18 个 Gradle 模块，与文档旧 13 模块清单不一致。 · 主仓 main · 68fc7760 · 静态核验 · settings.gradle.kts

**位置**　settings.gradle.kts:26-60 · related\_logic  
　docs/doc-src/dev-core/REPOSITORY\_LAYOUT.md:47-72 · related\_logic  
　docs/SCRIPT\_DEV\_GUIDE.md:84-84 · related\_logic  
　docs/SCRIPT\_DEV\_GUIDE.md:166-177 · related\_logic

**修改建议**　按 Batch C1 同步更新 REPOSITORY\_LAYOUT.md、SCRIPT\_DEV\_GUIDE.md 及 Room 版本契约，并在 Batch C4 加入 settings.gradle.kts 模块清单自动核对。

**验收标准**　REPOSITORY\_LAYOUT.md 完整列出 18 个模块  
　check\_documentation.py 通过且新增模块漂移反例测试通过

**未验证**　尚未实施文档修改与门禁单测验证。

### C-INDEX · P1 · 目录索引缺漏、同专项重复编号与完成态状态冲突

docs/CATALOG.md 与 docs/TODO · 优化 · 一般 · 已确认依据 · 成本中 · 回归风险低

**影响对象**　开发者、Agent

**场景**　运行 check\_documentation.py 与巡检专项 TODO 状态入口。

**操作步骤**　1. 核查 docs/CATALOG.md 与 docs/TODO/ui\_style\_unification/ 目录  
　2. 检查 docs/TODO/enterprise\_product\_audit/index.md 状态声明

**当前行为**　docs/CATALOG.md 存在受控记忆链接缺漏（DOC-01），ui\_style\_unification 存在双 01\_ 文件（DOC-03），enterprise\_product\_audit/index.md 完成态元数据与待现场验收并存（DOC-04），另有 30 篇长文待补页内导航。

**预期行为**　目录自动生成 0 缺漏，同专项前缀唯一，状态元数据与未验收边界严格一致，长文具备页内目录。

**影响**　破坏文档可导航性并可能造成未真机验收却被误判为已完成的治理失真。

**证据**　源码 · 结合 Route 4 实跑 check\_documentation.py 确认 1 项目录缺漏及编号/状态冲突。 · 主仓 main · 68fc7760 · 静态核验 · docs/CATALOG.md

**位置**　docs/CATALOG.md:44-47 · related\_logic  
　ci/script/check\_documentation.py:309-317 · related\_logic  
　docs/TODO/ui\_style\_unification/01\_full\_inventory.md:1-1 · related\_logic  
　docs/TODO/ui\_style\_unification/01\_material\_design\_plan.md:1-1 · related\_logic  
　docs/TODO/enterprise\_product\_audit/index.md:2-6 · related\_logic

**修改建议**　按 Batch C2/C3 修正重复前缀、统一 verification\_pending 元数据、补齐 30 篇长文导航并执行 --write-catalogs，随后用 Batch C4 门禁锁死。

**验收标准**　check\_documentation.py 0 错误 0 警告  
　completed 与 verification\_pending 冲突反例测试通过

**未验证**　尚未应用补丁与重跑全量文档门禁。

## 验证边界与剩余风险

- 本批次仅产出施工图与规范方案，未修改主仓任何文档或脚本。
- 根 README.md / README.en.md 暂不纳入自动改动，后续如需修改须严格履行五项说明与双语核对。

## 关联批次

- 20261226-wave0-deadcode-arch-docs
