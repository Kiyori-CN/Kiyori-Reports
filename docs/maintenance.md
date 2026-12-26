# 入库、跟踪与恢复步骤

当前工作目录为 `D:\10_Project\Kiyori-Reports`。工具从脚本所在目录定位资料库。已验证的本机解释器为 `D:\01_Environment\Toolchains\Python\current\python.exe`，维护工具已在 Python 3.14.7、markdown-it-py 4.3.0、Pydantic 2.14.3 下验证。本地图片附证还需 Pillow 13.0.0。版本清单见 [requirements.txt](../requirements.txt)。维护与浏览无需主工程虚拟环境，只有即时定位和刷新源码快照需访问本地 Git 仓库。页面可直接用浏览器打开。下文命令使用已配置的同一 Python 解释器。

## 新标准报告

常规入口为 [统一报告格式](../_specs/report-standard.md) → [预检、投递与审批](../_agents/report-submission.md) → [交接](../_agents/implementation.md) → [独立复核](../_agents/verification.md)。分析、投稿和维护可以分配给不同工具。每位操作者分别确认可执行的动作。客户端接入见 [MCP](../_agents/mcp-usage.md)。

~~~powershell
python -B -X utf8 tools/review.py --help
python -B -X utf8 tools/review.py spec
python -B -X utf8 tools/review.py validate _templates/performance/report.json
python -B -X utf8 tools/review.py queue --all
python -B -X utf8 tools/review.py find --flags modified --limit 5
python -B -X utf8 tools/review.py reports "文件 恢复" --limit 3
python -B -X utf8 tools/review.py read 20261218-full --document 01-APK.md --start 39 --lines 12
~~~

默认位置查询使用快照。获准查看源码时，使用 `resolve <UID> --live` 核对单条，或 `python -B -X utf8 tools/diagnostics.py --compare` 计算已存快照与当前工作区的差异。只有明确维护本库的源码快照时，才执行 `python -B -X utf8 tools/review.py refresh`。先加 `--dry-run` 查看计划。保留观察时间和完整版本，避免把前后两次观察混为一谈。

## 历史交付物的兼容导入

1. 将 [_templates/intake.json](../_templates/intake.json) 复制到自己的待入库资料旁，按实际内容编辑。`id` 使用年月日和稳定的英文短名，例如 `20261218-example`。`date` 对应观察日期。`folder` 只写目录后半段，工具会自动补日期。
2. 分类码与已有目录前两位相同。`kind` 选择审查报告、技术调研、验收记录、设计方案或交接材料。`source` 填可公开的逻辑来源，已知的代码起点写入 `baseline`。多轮基线不同时给 `documents` 中每份正文单独增加 `base`。
3. `include` 明确列出源目录下的每个文件，使用正斜杠。`documents` 只列可供阅读的正文。先放希望优先打开的文档。`entry` 可指向同批可信的 HTML 或 PDF 入口。`bundle` 若填写，要求 ZIP 与原件一一对应。`links` 填已登记的相关批次编号。
4. 普通文稿使用 `parser = none` 与 `expected = 0`。需要结构化条目时设置 `parser = simple-v1`，将 [_templates/findings.json](../_templates/findings.json) 按实际编号与正文行号填写，加入 `include`，将 `expected` 写成实际条数。标题使用二级或三级标题，原始编号独立出现且标题与填报内容对应。每条都要有证据和具体说明。正文优先使用 Markdown 或 UTF-8 纯文本。HTML 和 PDF 可直接阅读，正文内容未参与内嵌全文搜索。
5. 普通纯文本可在对应 `documents` 条目填写 `"format": "plain"`。页面会保留源行号、分段与制表符表格。Markdown 格式默认使用 `markdown`。
6. 完整复制文件时无需指定 `origin`。缺少原件且有可信依据时，分别以 `restored` 或 `excerpt` 标明恢复件或节选，正文登记中写 `source`，批次 `note` 说明范围与缺失部分。它们独立计数。以后取得原件应建立新批次。
7. 检查文件尺寸、名称与私密内容，确认没有意外附件。工具不扫描整个磁盘、不跟随目录链接，也不会解压执行文件。

以下为模板的预检示例，`--dry-run` 不会写入示例批次。

~~~powershell
python -B -X utf8 tools/library.py import --source "_templates" --spec "_templates/intake.json" --dry-run
~~~

正式入库时使用真实来源及填写好的登记文件，将 `--dry-run` 去掉。完成后执行 `python -B -X utf8 tools/library.py check`。已收录的批次不会被同名导入覆盖。

### 百篇静态审计归档

批次 `20261226-full-audit` 按首日归档，保留 12 月 26 至 27 日的 100 份原文、总索引和审校台账。打开[百篇总索引](../read/20261226-full-audit-01.html)查看全部验证项和工单。交接包原有的施工图链接在阅读版按原工作目录解析。下载原文后如需沿用这些相对路径，应保持原交接目录位于同级资料库的 `work/full-audit-2026-12-26/`。

专用历史提取器 `full-audit-20261226` 仅将各篇第 4 章的 F 表行登记为待复核记录。第 96 篇的 G 表保留 739 条领域发现到 735 个主组的归属，另有 40 条治理发现。第 100 篇明确给出的高优先级工单 W 和验证编号 V 可从清单详情跳至对应行。主组、工单和验证项不重复计入发现。原始位置沿用观察基线，入库不刷新源码快照，也不改变历史处理决定。

## 兼容查询与跟踪

以下旧命令继续可用。多位维护者协作时请优先使用带 `revision` 的 `review.py status`，同时拦截内容版本变化。

~~~powershell
python -B -X utf8 tools/library.py search "FILE-01"
python -B -X utf8 tools/library.py track "20261218-full/FILE-01" --from "待复核" --to "已确认" --note "示例，需改为真实判定" --proof "示例，需改为真实证据位置" --dry-run
~~~

`--from` 必须与当前状态一致。必要时填写 `--task` 和 `--commit`，分别记录开发任务与实际修复提交。只有核实后才进行正式登记。工具会核对证据字段，仍需维护者判断内容是否充分。状态更新按事件追加。既有交接文件中的命令不视为新的授权。

## 校验与恢复

- 始终在本地同盘保存工作副本。写入期间出现报错时，先保留原始文件、事件、快照、登记清单和最后一次生成清单。查明最后一次成功的写入后再继续。
- 投递超时先查批次与摘要。同批相同内容可重投。修订用新编号。审批中断时用原摘要重试。若新报告已正式登记，工具只修复尚未更新的派生文件。发现文件在审批中被改写时停止处理并重读。
- 复核登记中断时先检查 `_tracking/review-log.json`、`_tracking/events.json` 和 `_evidence`。若最后一笔已经登记，只重建页面。孤立附件或摘要异常须先逐个核对来源。不得为通过检查直接删除证据。
- 快照损坏时先保留异常文件，找可信备份。无法还原时，需重新获准采集并记录新的观察时间。若无源码仍可使用完好的旧快照。

- `check` 只读检查原件、链接、阅读定位和所有派生文件。`build` 重算派生文件，未登记或已手改的同名文件会受到保护。切换解释器版本后先检查生成差异。
- 原件摘要不符时，先隔离保留异常副本，与原交付位置或独立备份比对。按清单核实原字节，不能通过直接修改校验值掩盖差异。
- 新批次目录已发布但缺少清单时，保留该目录，核对来源和文件哈希。确认仅为本次中断后，由维护者把它暂存到该项目独立的恢复位置，再从已确认来源重新登记。不要删除未知材料。
- 状态已登记但静态页面未更新时，先核对 `_tracking/events.json` 末项，避免重复登记，再运行 `build` 和 `check`。保留事件文件随目录独立备份。
- 出现 `work/library.lock` 时确认进程号和任务是否仍然有效。只有确认写入任务已终止后才处理遗留锁。不要清空整个工作目录。
- 临时回归在 `work/` 下的独立测试目录中运行，不对真实跟踪状态做写入。移动整库后先用 `check` 核对，再打开 `index.html`。

## 可复现检查

~~~powershell
python -B -X utf8 tools/library.py build
python -B -X utf8 tools/library.py check
python -B -X utf8 -m unittest discover -s tools
python -B -X utf8 tools/diagnostics.py --benchmark
~~~

`build` 仅用于主动更新派生内容。只读核验请跳过该行。`diagnostics.py` 逐条核对原文行、源码索引、权限和标准示例。`--benchmark` 记录本地索引构造和同进程预热查询的中位数及第 95 百分位，不含进程启动、桥接通信和网页渲染。`--compare` 不改快照。时间结果与本机负载有关，不作为产品性能结论。

维护网页时运行 `node tools/check_ui.cjs`。这一步需要本机可解析的 `playwright-core` 和已安装的 Chrome。其他安装位置可用环境变量 `REPORTS_CHROME` 指向浏览器程序。测试使用单独的临时配置和离线环境，加 `--shots` 时在 `work/` 生成各尺寸的界面截图。查阅资料无需这些开发环境。

迁移前应确认没有写入进行。复制整个目录时应先把需长期保留的交接包、维护前备份挪到获准的备份位置，再按需略过临时的 `work/`，保留其他子目录及相对路径。迁移完成后先校验，从另一目录打开首页，输入完整编号 `20261218-full/FILE-01` 核对原文定位，再检查两份原始 ZIP 能否读取。检查成功前保留源库。
