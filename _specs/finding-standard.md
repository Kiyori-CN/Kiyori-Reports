# 问题分级与关联

用一个能够单独复核、实施和验收的观察作为一条记录。完整的字段定义见 [Finding Schema](schemas/finding-v1.schema.json)。

## 如何定位

局部 `id` 以英文字母开头，随后可使用字母、数字、下划线和连字符，最多 49 位。批内按不区分大小写查重。完整 UID 为 `批次/id`，例如 `20261218-full/GROUP-07`。目录和行号可变化，已引用的 UID 不重用。

`module` 写实际功能或状态所有者，`title` 直接说明场景和结果。`kind` 取 `bug`、`risk`、`ux`、`improvement`、`research` 或 `test`。`audience` 可多选 `user`、`agent`、`developer`、`operator`。同一问题的用户观察和 Agent 输出可分开写入 `evidence`。

## 四个独立判断

| 维度 | 可选值 | 选择依据 |
| --- | --- | --- |
| 实施优先级 `priority` | P0、P1、P2、P3、未分级 | P0 代表需立即核实的阻断，P1 代表主要路径，P2 代表局部影响，P3 代表一般改进。依据当前任务排序 |
| 影响严重度 `severity` | critical、major、moderate、minor、informational、unknown | 描述成真后的影响范围、损失与可恢复性。无法判断时写 unknown |
| 结论把握 `confidence` | confirmed、conditional、hypothesis、proposal | 有证据支持的事实、条件成立的风险、待验证假设、待取舍的方案 |
| 实施成本 `effort` 与回归风险 `regressionRisk` | low、medium、high、unknown | 分开判断涉及的模块、需迁移的数据与回归范围 |

新格式把成本和回归风险分别存储。严重度不能自动推出优先级。`confirmed` 需要至少一条超出推断、设计或单独用户反馈的可复核依据。`conditional` 与 `hypothesis` 需写 `pending`。未提供这些判断的历史文献继续显示原标记，不把旧 P1 自动转换为某种严重度。

## 内容与验收

- `scenario` 描述谁在什么条件下完成什么事。`steps` 提供尽可能小的复现过程。
- `actual` 记录真实观察，`expected` 说明期望结果和依据，`impact` 说明受影响对象及范围。
- `evidence` 至少一条。`locations` 按 [源码定位规则](location-standard.md) 记录。没有源码位置时填 `locationLimit`，说明原因和下一步。
- `cause` 描述已追踪的根因。未确认时用 `assumptions` 和 `pending` 保留假设、反例和核实路径。
- `recommendation` 说明最小修改范围与取舍，`avoid` 可列出会引入重复状态或破坏兼容性的做法。
- `acceptance` 至少给出一项可观察的成功条件。必要时覆盖错误、并发、撤销、字体和设备差异。未验证项不得写成通过。
- 具体 `ui`、`metrics` 字段见 [证据规范](evidence-standard.md)。

## 正式关系与相似提示

`relations` 中每条使用 `target` 完整 UID、`type` 和 `reason`。关系由本条指向目标，在两端显示来源与方向。入库会检查对象存在、自引用和重复关系。

| 类型 | 从本条指向目标的含义 |
| --- | --- |
| `duplicate`、`root_cause` | 重复记录、共享根因 |
| `depends_on`、`causes` | 依赖目标、可引发目标问题 |
| `reviews`、`supersedes` | 复核目标、替代目标的旧结论 |
| `regression`、`conflicts`、`related` | 目标曾解决后再次出现、与目标结论冲突、其他有依据的关联 |

候选基于标题片段、路径、同一文件的声明和主题计算。分数只用于本地检索排序，不能换算成缺陷概率。每条最多显示四条。近似算法会漏掉跨语言改写或不同文件中的共同根因。正式关联只来自报告明确记录或追加的带依据事件。
