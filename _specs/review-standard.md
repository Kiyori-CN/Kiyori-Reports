# 复核、关联与状态

## 三份记录各自解决什么问题

| 资料 | 内容 | 对处理状态的影响 |
| --- | --- | --- |
| 原文自带的后续判断 | 同一历史批次后续文稿中的结论，保留行号与原话 | 按历史语境显示 |
| `_tracking/review-log.json` | 独立复核、证据及正式关系，按顺序追加并可声明撤回 | 只更新对应事实及可见的复核记录 |
| `_tracking/events.json` | 处理决定、前置和目标状态、时间、说明、依据、任务与提交 | 按顺序计算当前状态 |

参见 [状态定义](../CONTEXT.md)。写之前先看 `issues.get` 返回的 `record.revision`、`record.status` 和完整 UID。版本由持久记录计算，单独刷新定位快照不改变它。独立事件的前一项摘要和内容共同生成新事件 ID，便于发现中间事件的错序与误改。摘要链不提供身份认证或防止有权限的人重写整份文件。

## 一条独立复核

[Review Schema](schemas/review-v1.schema.json) 规定复核内容。下列 JSON 是格式示例，不代表实际判断。

~~~json
{
  "uid": "20261218-full/GROUP-07",
  "reviewer": {"client": "复核者代号", "access": "local"},
  "verdict": "inconclusive",
  "baseline": {"worktree": "unknown"},
  "evidence": {"method": "document", "observation": "填写实有材料与观察结果"},
  "note": "说明支持或反对原判断的理由",
  "pending": ["填写仍需完成的实验"]
}
~~~

`supports` 表示支持，`disputes` 表示有相反依据，`inconclusive` 表示尚无定论，`resolved` 表示在新版本观察到解决，`regressed` 表示观察到回归。后两者需有可核验的客观依据。证据覆盖范围始终由维护者判断。

## 追加与纠正

以下 CLI 都接收数据本体文件，`--revision` 使用刚取得的版本。对应的 MCP 操作将数据放在 `data`，并在外层提供 `revision` 与可选的 `dryRun`。

| 命令 | MCP 操作 | 数据要求 |
| --- | --- | --- |
| `review` | `issues.add_review` | 上方的复核对象 |
| `attach` | `issues.attach_evidence` | [证据对象](evidence-standard.md)。文件路径只允许明确的本地 CLI 参数 |
| `relate` | `issues.relate` | `uid`、`reviewer` 加上 [关系字段](schemas/relation-v1.schema.json) 中的 `target`、`type`、`reason` |
| `withdraw` | `issues.withdraw` | `uid`、`reviewer`、所撤回的 `eventId`、`reason`。必须对应同一条记录的有效事件 |

撤回会保留历史，在当前视图中停止采用原条目。不能撤回另一记录的事件、已撤回事件或撤回操作本身。正文固有的关系使用新批次或新的反证说明。状态决定需通过后一条有原因的状态事件纠正。

## 更新处理状态

`issues.update_status` 接收 `uid`、`revision`、`previous`、`to`、`note` 和可选的 `proof`、`task`、`commit`、`dryRun`。CLI 对应 `status`。目标与前置状态必须不同。需要重开时回到“待复核”。在相同状态下继续增加证据，请走独立复核或附证。

“已修复待验证”“已验证解决”“已失效”强制提供 `proof`。证据不足时不得将构建、静态推断、文件消失或候选相似度变成验收结论。遇到并发变化时停止以旧版本提交，重新查看当前判断和事件后再决定。操作演示见 [独立复核](../_agents/verification.md)。
