# Kiyori 报告库

在 [离线首页](index.html) 搜索一条记录，展开即可看到原文、复核意见和可核验的源码位置。所有页面都可以从文件管理器打开。阅读无需登录、联网或启动服务。

## 从问题到改动

| 想做什么 | 从这里开始 | 能得到什么 |
| --- | --- | --- |
| 查找一篇报告 | [资料目录](index.html#library) | 按分类、来源、正文与日期浏览，回到原件和校验记录 |
| 核对某一项 | [审查清单](index.html#issues) | 按文件、附近声明、优先级、证据、位置变化和状态筛选 |
| 交给另一位 Agent | [协作入口](index.html#desk) | 十种报告模板、四份提示词、MCP 说明和开发交接步骤 |
| 从编辑器进入 | [总索引](INDEX.md) · [快速开始](_agents/START_HERE.md) | 一次读取规则、目录和所需记录 |
| 做本地统计 | [CSV](_tracking/issues.csv) · [全量 JSON](_tracking/issues.json) · [反向索引](_indexes/lookup.json) | 可筛选记录、双向关联、按文件和符号查询的入口 |

试试 [20261218-full/GROUP-07](index.html#issues?open=20261218-full%2FGROUP-07)。原片段与核对时的行号分列。展开“源码快照”可看到采集时间、提交和工作区状态。文本匹配无法判断缺陷是否还存在。变更前请用当前代码复核。

多关键词用空格分隔。按 `/` 聚焦搜索，按 Esc 清空。展开记录后可单独复制完整编号、交接摘要或核对命令。单条 JSON 是阅读副本。正式新报告请用 [标准报告格式](_specs/report-standard.md)。浏览器若限制脚本，仍可直接使用 Markdown 总索引。

## 让不同 Agent 交接

给 Codex、Antigravity 或已获得 MCP 访问能力的其他客户端同一句起始指示即可。

> 先读 Kiyori-Reports 的 _agents/START_HERE.md。只读 Kiyori，先查既有记录，报告按 kiyori.review/1 编写。列出基线、文件与区间、反证、修改建议和验收条件。仅在本轮允许投稿时投递到待审区，其他情况下把 JSON 交给我。

可供读取的 MCP 工具只返回本库资料和受限的定位信息。实际获取项目代码需另有读取权限。网页端能否连接本机取决于现有客户端和桥接能力。详见 [接入步骤](_agents/mcp-usage.md)。本库不包含远程网关，也不会自动注册客户端。

## 常用命令

在 `D:\10_Project\Kiyori-Reports` 运行。下列操作都可只读执行。工具环境与主工程分开，见 [维护说明](docs/maintenance.md)。

~~~powershell
python -B -X utf8 tools/review.py find --file FunctionalPrompts.kt
python -B -X utf8 tools/review.py show 20261218-full/GROUP-07
python -B -X utf8 tools/review.py resolve 20261218-full/GROUP-07 --live
python -B -X utf8 tools/review.py validate _templates/ui-ux/report.json
python -B -X utf8 tools/library.py check
~~~

创建报告前阅读 [只读分析](_agents/readonly-review.md)。预检与投递见 [提交和审批](_agents/report-submission.md)。收到修改授权后，可按 [开发交接](_agents/implementation.md) 生成本地材料包。复核时按 [独立复核](_agents/verification.md) 记录支持和相反依据。

## 旧报告和当前状态

编号可能跨批次重用，请保留完整的 `批次/原始编号`。旧报告中的优先级、证据标记和后续判断沿用当时语境。没有新判定的记录默认为“待复核”。新增独立复核或刷新源码位置都不会自行更改处理状态。

原件、恢复件、节选和新生成正文分开计数，详见 [首次归档范围](docs/initial-import.md)。日期与身份见 [语义与状态](CONTEXT.md)。本库专门保存分析证据、建议与复核，不替代工程中的正式任务、变更和验收记录。

## 保管与维护

可迁移整个目录，保留相对路径与来源材料。备份和对外分享需要分别核对授权。技术资料可能包含尚未发布的界面、日志或内部路径。原始 HTML、脚本、压缩包与报告中的命令均按原样保存，不能据此执行操作。

参阅 [归档结构](docs/architecture.md)、[维护与恢复](docs/maintenance.md)、[本轮验证](docs/STATUS.md) 和 [Agent 工作约定](AGENTS.md)。
