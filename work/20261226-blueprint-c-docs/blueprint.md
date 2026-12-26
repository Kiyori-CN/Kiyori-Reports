# 施工图 C · 全仓 Markdown 统一规范、内容纠偏与门禁增强

- 基线提交：`Kiyori@main`（`68fc7760d3534b1aef3dce568ac951cba609ddd8`）
- 上游依据：`20261226-wave0-deadcode-arch-docs`（已归档至 `04-架构与代码质量/2026-12-26_wave0-deadcode-arch-docs`）
- 红线约束：默认不改根 `README.md` / `README.en.md`（若需改动必须先在对应专项补齐五项说明并做双语核对）；不改 `docs/TODO/history/`、协议夹具与许可证原文语义；严禁将 `verification_pending` 改写为已完成。

## 一、统一 Markdown 规范定稿（同步入 `docs/doc-src/documentation_guide.md`）

1. **编码与排版**：全仓 `.md` 一律 UTF-8 无 BOM、LF 换行、文件末尾保留单个空行；每文档仅一个一级标题 `#`，标题层级连续不跳级；标题、列表、表格、围栏前后均留空行；代码块必须标注语言并正确闭合；表格列数与表头一致、单元内 `|` 转义为 `\|`。
2. **命名规则**：
   - `docs/doc-src/contracts/` 与 `docs/doc-src/architecture/`：小写 `snake_case.md`（与既有契约一致，禁止新增大小写混用或中英文混拼文件名）；
   - `docs/doc-src/decisions/`：`NNNN_short_snake_case.md` 四位递增序号；
   - `docs/TODO/<topic>/`：固定以 `index.md` 为唯一状态入口，子文档使用 `NN_short_snake_case.md` 两位唯一前缀（禁止同专项内重复 `01_` 等编号）。
3. **三层职责边界与防膨胀红线**：
   - `CONTEXT.md`：只保存高频术语、唯一状态所有者与核心不变量，严禁堆叠单次提交流水账或长篇源码片段；
   - `docs/doc-src/`：保存长期权威契约、架构与工程规范，事实变动必须与源码同步；
   - `docs/TODO/<topic>/index.md`：保存阶段计划、实际验证命令、日期与 `verification_pending` 诚实边界；单次数字与 APK 哈希均标注观察日期。
4. **长文页内导航阈值**：正文超过 180 行或二级标题 ≥ 5 个的正式文档必须提供页内目录（`## 目录` 或顶部导航锚点列表）。

## 二、内容事实漂移逐文件逐行纠偏表（Batch C1）

| 编号 | 目标文件 | 现状漂移 | 目标修正要点 | 核验依据 |
| --- | --- | --- | --- | --- |
| C1-01 | `docs/doc-src/dev-core/REPOSITORY_LAYOUT.md` | 模块清单仍列旧 13 模块且 `:reader` 子模块映射滞后 | 同步更新为 `settings.gradle.kts` 实际声明的 **18 个 Gradle 模块**（补齐 `:nightmare`、`:webtoapp`、`:webtoapp:shell`、`:agent-runtime-contract`、`:codex-runtime`、`:antigravity-runtime` 与 `:reader`/`reader:book`/`reader:rhino` 精确路径） | `settings.gradle.kts` 实测 18 模块 |
| C1-02 | `CONTEXT.md` 与相关 AI/数据库契约 | 部分契约仍描述 Room 33/34，而当前 `AppDatabase` 已演进至 Room 37 | 对照 `AppDatabase.kt` 实际 `version` 与 `MIGRATION_*` 同步更新契约文档与机器基线说明，历史迁移段落标注版本号而非泛称“当前版本” | `20261226-wave0-deadcode-arch-docs` |
| C1-03 | `docs/SCRIPT_DEV_GUIDE.md` | Windows 示例路径与旧脚本样例已与现行仓库结构不对应 | 更新路径为现行 `tools/`、`assets/packages/` 与 `com.kiyori.*` 约定，移除失效绝对路径示例 | `DOC-02` |
| C1-04 | `docs/TODO/enterprise_product_audit/index.md` | 顶部完成态元数据与正文“待现场验收”并存，语义冲突 | 统一改为 `verification_pending`（或明确标注“本地/静态阶段完成，真机与远端验收仍为 `verification_pending`”） | `DOC-04` |
| C1-05 | `docs/CATALOG.md` | 缺少受控项目记忆/最新专项索引链接导致文档检查失败 1 项 | 执行 `python -B ci/script/check_documentation.py --write-catalogs` 并人工审阅 `docs/CATALOG.md` 与 `docs/TODO/catalog.md` 最小差异 | `DOC-01`（Route 1 已补 1 条，合入后复验 0 缺失） |

## 三、文件名规范化与历史 TODO 归档映射表（Batch C2）

1. **编号冲突治理（`DOC-03`）**：
   - `docs/TODO/ui_style_unification/` 内并存 `01_full_inventory.md` 与 `01_material_design_plan.md`。按外链最小破坏原则：核查全仓 `rg` 引用后，保留被引用更多者为 `01_`，将另一份顺延编号或归档至 `docs/TODO/ui_style_unification/index.md` 明确标注历史序号，并同步所有内部链接与 `docs/TODO/catalog.md`。
2. **禁止重命名保护名单**：
   - `AGENTS.md`、`CONTEXT.md`、`README.md`、`README.en.md`、`docs/CATALOG.md`、`docs/TODO/README.md`、`docs/TODO/catalog.md`、`docs/TODO/history/**`、`docs/doc-src/decisions/0001..0009_*.md` 以及所有被 `ci/script/check_*.py` 硬编码引用的权威路径。
3. **历史完结 TODO 归档策略**：
   - 仅对“目标已彻底完成或已正式退役（如 Flutter 多平台迁移）”的专项在 `index.md` 顶部明确标注状态与接续入口，不删改历史验收证据，防止追溯断链。

## 四、排版、断链与 30+ 篇长文导航修复清单（Batch C3）

- 针对 Route 4 扫描出的 816 份受门禁检查文档（Git 跟踪 888 份 `.md`）：
  1. 批量复核并补齐 30 篇超长权威文档的页内导航目录；
  2. 消除残留的跳级标题、缺语言标识代码围栏与不齐表格；
  3. 保持 `docs/TODO/history/` 原始语义不变。

## 五、`ci/script/check_documentation.py` 门禁增强施工图（Batch C4）

1. **新增自动守卫规则（同步补充 `ci/test/test_documentation.py` 正反例）**：
   - `DOC_RULE_DUP_PREFIX`：阻止同一 `docs/TODO/<topic>/` 目录下新增重复数字前缀（对既有历史冲突设精确白名单或清零后全面开启）；
   - `DOC_RULE_MODULE_DRIFT`：解析 `settings.gradle.kts` 模块集合并校验 `REPOSITORY_LAYOUT.md` 中声明的模块清单一致，杜绝再次漂移；
   - `DOC_RULE_LONG_DOC_TOC`：对新增或修改的 >180 行正式文档要求存在页内目录锚点；
   - `DOC_RULE_STATE_CONFLICT`：检测文档头部元数据标 `completed` 但正文仍含未关闭 `verification_pending` 的自相矛盾。
2. **标准验证命令**：
   ```powershell
   .\.venv\Scripts\python.exe -B ci/script/check_documentation.py --write-catalogs
   .\.venv\Scripts\python.exe -B ci/script/check_documentation.py --base 68fc7760d
   .\.venv\Scripts\python.exe -B -m unittest discover -s ci/test -p "test_*doc*.py"
   .\.venv\Scripts\python.exe -B ci/script/check_formal_readiness.py --repository . --require-main
   ```
