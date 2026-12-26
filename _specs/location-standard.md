# 文件、版本与源码定位

报告正文位置和源代码位置是两件事。`document`、`line`、`endLine`、`originalSha256` 标识原始证据。`locations` 指向分析时的代码。重新定位的结果带采集时间和版本，不回填覆盖原文。

## 填写位置

[位置 Schema](schemas/location-v1.schema.json) 使用相对路径与从 1 开始的闭区间。

| 字段 | 约定 |
| --- | --- |
| `repository` | 默认 `Kiyori`。`libraries/terminal` 单独标记并相对子模块根定位，不能混用父仓提交 |
| `path` | 使用正斜杠的项目相对路径。禁止绝对路径、上跳、链接、工作目录、构建目录和私有配置。仅限允许的源码、文档与资源类型 |
| `startLine`、`endLine` | 起止行都在范围内，最多 1,500 行。一个发现最多 64 个区间。跨文件拆为多个对象 |
| `role` | `cause`、`entry`、`related_logic`、`test`、`contract`、`resource`。标记入口、原因或相关位置 |
| `symbol` | 已识别的函数、类、资源名或契约字段。尽可能写限定名，便于人手核对 |
| `source` | `commit` 表示来自指定提交，`workspace` 表示已采集工作区摘要，`reported` 表示只有作者说明 |
| `commit` | 40 或 64 位小写完整对象 ID。主仓提交位置可继承报告基线，子模块必须有自己的版本 |
| `fileSha256`、`snippetSha256` | 文件与区间 SHA-256，成对出现。工作区定位必须具备。摘要不包含原始代码 |
| `leadSha256`、`contextSha256` | 首行和上下文摘要，可加速搜索及区分重复片段 |

## 采集与即时复核

~~~powershell
python -B -X utf8 tools/review.py capture "apps/android/src/main/java/com/kiyori/runtime/config/FunctionalPrompts.kt" 1007 1015 --role related_logic
python -B -X utf8 tools/review.py resolve 20261218-full/GROUP-07
python -B -X utf8 tools/review.py resolve 20261218-full/GROUP-07 --live
~~~

第一条仅示范如何采集**当前文件**的指定区间。若需要复现历史判断，请先读原报告并用第三条核对，再根据当下实际位置采集。执行 `capture` 后，把返回的 `location` 放入发现的 `locations`。保留返回的工作区状态。不要让模型猜测哈希。整个仓库干净也需确认本次所读文件版本。

`--live` 只读本地同级工程。移库后可显式追加 `--repo "D:\10_Project\Kiyori"`。使用 Git 查询已跟踪文件、历史对象和重命名，不切换工作树、不拉取缺失对象。采集完成前再次核对 HEAD 和读取的工作区文件。存在并发变化时整次重试。只读查询不更新保存的快照。

## 比对方法

1. 将 CRLF 统一为 LF。文件摘要保留末尾换行，片段摘要使用各逻辑行之间的 LF，不附额外末尾换行。上下文由前后各三行以一个零字节分隔。
2. 对提交基线，从本地 Git 对象取原区间，核对报告给出的摘要。使用工作区基线时依赖本地采集的摘要。单纯作者说明继续待核对。
3. 路径缺失时先尝试 Git 已识别的改名或唯一相同对象。片段有多个命中时只接受同文件未变的原区间或能由上下文唯一识别的命中。大文件、模糊文本或不完整对象不按邻近行猜测。
4. `nearbySymbol` 通过邻近文本扫描得到，可能是局部变量或其他声明。请把它用作搜索线索。`symbol` 保存作者明确指出的名称。定位结果无法证明函数语义、调用条件或缺陷仍然相同。

| 结果 | 说明 | 处理 |
| --- | --- | --- |
| `exact` | 同一路径同一区间文本一致 | 还需核对调用方及输入条件 |
| `relocated` | 相同片段唯一匹配到另一位置或改名文件 | 先看新范围，再核对上下游 |
| `modified` | 当前文件已找不到相同区间 | 查历史差异，按符号重新追踪 |
| `ambiguous` | 有多个候选，证据不足 | 检查候选行、实际分支和语义 |
| `missing` | 找不到可核验的路径 | 检查重命名、移除或仓库边界 |
| `unverified` | 基线、摘要或读取条件不足 | 说明缺失依据，保留原文线索 |
| `none` | 本条没有可提取源码区间 | 走原文和黑盒复现路径 |

## 历史材料与维护

历史解析只采用原文明确的路径、链接、行段和可审阅的 [旧别名映射](../tools/legacy_paths.py)。有当时未提交内容又没有锚点的报告不会直接按当时 HEAD 定位。旧报告不存在明确代码区间时，仍保留正文行与原始证据。

维护者可先执行 `python -B -X utf8 tools/review.py refresh --dry-run`。获准后去掉 `--dry-run` 更新 `_tracking/source-snapshot.json` 和派生视图。`build` 不读取 Kiyori，也不重算快照。移到没有源码工程的电脑仍可查阅最后一次观察。
