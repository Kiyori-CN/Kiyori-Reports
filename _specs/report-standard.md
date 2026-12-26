# 统一报告格式

新报告使用 `kiyori.review/1`。原始 JSON 是结构化输入，维护工具生成 Markdown 正文、离线阅读页、清单、CSV 和索引。历史材料按原始格式继续保存，不强制重新誊写或补造结论。

## 先选模板

所有模板带 `example: true`，只用于预检。请使用实际内容替换样本。按需要更换分类码，模板只提供起点。

| 模板 | 默认分类 | 最重要的补充材料 |
| --- | --- | --- |
| [综合审查](../_templates/comprehensive/report.json) | 01 | 专项范围、相互影响、优先顺序与遗漏 |
| [专项源码审查](../_templates/code-review/report.json) | 04 | 入口、调用链、文件区间、所有者和反例 |
| [缺陷调查](../_templates/investigation/report.json) | 07 | 触发时间线、最小复现、根因与排除项 |
| [UI 与交互](../_templates/ui-ux/report.json) | 03 | 页面、导航、显示状态、触控、文案和无障碍 |
| [性能与包体](../_templates/performance/report.json) | 05 | 版本、制品、采样方法、单次原始值和限制 |
| [架构评审](../_templates/architecture/report.json) | 04 | 依赖方向、状态所有权、迁移风险与回滚 |
| [黑盒测试](../_templates/black-box/report.json) | 08 | 输入、输出、环境与不可见的内部条件 |
| [技术调研](../_templates/research/report.json) | 09 | 统一比较条件、来源日期、适用范围和未知项 |
| [独立复核](../_templates/verification/report.json) | 08 | 原始 UID、基线变化、支持和相反证据 |
| [验收记录](../_templates/acceptance/report.json) | 08 | 验收项、实际结果、未测场景和复现材料 |

分类 `02` 产品与功能设计、`06` AI 与 Agent 能力、`10` 重构与演进方案也可选。分类负责归档位置，`profile` 决定报告形态。每个批次选择一个主分类，交叉领域用标签和引用表达。

## 批次字段

| 字段 | 含义与要求 |
| --- | --- |
| `schemaVersion`、`project` | 固定为 `kiyori.review/1` 与 `Kiyori` |
| `batch` | `YYYYMMDD-英文短名`，短名 2–40 位，以小写字母开头，可含小写字母、数字、连字符。跨客户端全库唯一。建议加模块与工具短名 |
| `createdAt` | 含秒与时区的 ISO 8601 时间。批次日期按北京时间换算。未知日期的旧资料走历史导入 |
| `title`、`summary` | 简明标题，最多 180 字。摘要单段不超过 600 字。明确观察对象和主要结论 |
| `profile`、`category` | 模板名与两位分类字符串。用字符串保留前导零 |
| `agent` | `client` 应填实际操作工具，`model` 可省略。`access` 为 `local`、`mcp` 或 `supplied` |
| `baseline` | `worktree` 取 `clean`、`dirty`、`unknown`。可加 `branch`、完整 `commit`、`observation`。无法确定时不要编造提交 |
| `scope`、`exclusions` | 覆盖范围至少一条，排除项可为空数组。单独记录未验证的设备和场景 |
| `scenarios`、`tags` | 可选。用户与 Agent 的任务、入口和关键词 |
| `sections` | 可选正文，每节使用 `heading`、`text`。用于总览、方法、设计权衡和无问题结论 |
| `findings` | 最多 250 条 [记录](finding-standard.md)。零发现时需有 `sections` 说明实际核查 |
| `order`、`related` | 可选。本批次建议顺序使用局部 ID，跨批次相关材料填已有批次号 |
| `limits` | 验证范围与剩余风险数组，可为空。与单条 `pending` 分开 |
| `example` | 仅示例使用。正式稿移除此字段或明确为 false，并替换所有演示内容 |

## 最小的零发现示例

下例展示报告结构。只在有实际调查结果时使用新编号、观察与来源，不能把示例当作真实检查记录。

~~~json
{
  "schemaVersion": "kiyori.review/1",
  "project": "Kiyori",
  "batch": "20261216-sample-document",
  "createdAt": "2026-12-16T10:00:00+08:00",
  "title": "示例 · 某页面文案复核",
  "profile": "research",
  "category": "02",
  "agent": {"client":"示例客户端","access":"supplied"},
  "baseline": {"worktree":"unknown","observation":"仅取得演示稿"},
  "summary": "本示例说明零发现报告需要保留核查依据。",
  "scope": ["给定的两页文字"],
  "exclusions": ["运行界面"],
  "findings": [],
  "sections": [{"heading":"核查范围","text":"仅演示格式，未作产品判断。"}],
  "limits": ["不包含设备验收"],
  "example": true
}
~~~

## 校验与版本

输入为单个 UTF-8 JSON 对象。拒绝重复键、未知字段、非有限数字、活动内容、疑似凭据和不安全路径。单个输入上限 2,000,000 字节，投稿还要留出封装空间，过大按专题拆分。文本数组和数量上限请以 [报告 Schema](schemas/report-v1.schema.json) 为准。

字段模式使用 [JSON Schema 2020-12](https://json-schema.org/draft/2020-12)。结构验证以后还要执行 [预检](../_agents/report-submission.md)，核对跨字段、引用、编号、时间、正文行、文件路径与派生页面。输入通过校验也不表示结论已复现。

模式版本与 Android 产品版本彼此独立。新增可选字段应保留既有字段含义，改变必填项或语义时应新增版本并保留旧版读取与测试。原始材料不因工具升级自动重写。
