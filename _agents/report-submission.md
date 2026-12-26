# 报告预检、投稿与审批

分析者负责提交证据，维护者负责审核。只读模式下可以预检，不会发布。所有路径以报告库为根。若操作未获授权，到相应的只读阶段为止。

## 分析者

1. 选择 [协作页](../index.html#desk) 的一个模板。按 [报告标准](../_specs/report-standard.md) 填写完整内容。用 UTF-8 JSON 文件保存到本轮获准使用的位置。移除 `example` 并彻底替换示例编号、路径、证据和作者。
2. 先运行预检，逐项读警告和相似候选。若同一现象已有报告，可新增独立复核或提交新批次建立关系。
3. 获准后投递。返回的 `digest` 是内容的稳定摘要，`pending` 表示等待审核。保留原始输入，等待维护者确认。

~~~powershell
python -B -X utf8 tools/review.py validate report.json
python -B -X utf8 tools/review.py submit report.json
~~~

使用 MCP 时，两个操作分别为 `reports.validate`、`reports.submit`。都传 `{"report": 报告对象}`，避免把 JSON 二次编码为字符串。用 `reports.get_template` 取回的是示例本体。同一批次同一规范化内容可重试，同一编号内容改变会被拒绝。已退回的稿件保留原记录，修订用新编号。

## 维护者

以下为 PowerShell 操作形式。用实际批次替换示例。先核对待审原文，确认来源、日期、证据、反证、风险和预期分类。摘要只锁定内容，不证明身份或结论正确。

~~~powershell
python -B -X utf8 tools/review.py queue
$batch = "20261218-review-example"
$pending = python -B -X utf8 tools/review.py pending $batch | ConvertFrom-Json
$pending.report | ConvertTo-Json -Depth 40
$stamp = $pending.digest
python -B -X utf8 tools/review.py approve $batch --digest $stamp --reviewer "审核代号" --dry-run
~~~

正式决定只能选其一。通过审核且获准后使用下列命令。

~~~powershell
python -B -X utf8 tools/review.py approve $batch --digest $stamp --reviewer "审核代号"
python -B -X utf8 tools/library.py check
~~~

需要退回时，用实际原因执行下列形式。

~~~powershell
python -B -X utf8 tools/review.py reject $batch --digest $stamp --reason "请补充测量方法和制品身份"
python -B -X utf8 tools/review.py queue --all
~~~

MCP 维护工具 `reports.inbox`、`reports.pending`、`reports.import` 和 `reports.reject` 操作的是同一队列。`reports.import` 只接受已提交的批次及摘要，不能读取任意目录。若文件在审核中发生变化，重新获取内容核对，不自动替换旧摘要。

## 入库后的事实来源

- `_inbox/<批次>.json` 保存规范化收件对象、时间和摘要。`_inbox/decisions/` 保留通过或退回的时间、批次、摘要和理由。`--reviewer` 可填写实际审核工具或人员代号，第三方身份不会自动推断。若在正式登记后、回执落盘前中断，同摘要重试会留下 `recovered` 标记和补登时间。
- 正式批次含标准化 `report.json` 与生成的 `report.md`。`_catalog/<批次>.json` 分别记录每个文件的字节数和 SHA-256。正文位置从渲染后的真实行号得到。
- 新记录初始状态为待复核。需要即时源码位置时用 `resolve --live`。获准维护位置快照时使用 `refresh`。入库不运行主工程代码。
