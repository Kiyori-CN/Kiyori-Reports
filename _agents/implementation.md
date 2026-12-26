# 从报告接手正式开发

以下流程帮助实施者核对当前事实。查阅报告本身不会授权修改产品或切换分支。

## 读取最少的必要材料

~~~powershell
python -B -X utf8 tools/review.py find --file FunctionalPrompts.kt
python -B -X utf8 tools/review.py find --file FunctionalPrompts.kt --line 1015 --basis reported
python -B -X utf8 tools/review.py show 20261218-full/GROUP-07
python -B -X utf8 tools/review.py history 20261218-full/GROUP-07
python -B -X utf8 tools/review.py related 20261218-full/GROUP-07
python -B -X utf8 tools/review.py resolve 20261218-full/GROUP-07 --live
~~~

按文件和行号反查时，`reported` 匹配原报告的范围，`snapshot` 只匹配已保存的成功比对，默认 `either` 两者都查。每条的 `matchedLocations` 列出前八个命中，`rangeCount` 给出总数。

同一短编号可能有多个候选。完整 UID 和原始报告摘要能帮助确认取材对象。先查冲突、替代、依赖和相近场景，再由当前代码决定修复范围。`reported` 和 `checked` 分别表示作者原位置与核对结果。出现内容变化、候选冲突、路径缺失或缺少基线时，不按旧行号直接改写文件。

## 按任务取交接材料

- 在浏览器中展开记录，点“交接摘要”获得便于复制的离线说明。单条 JSON 是当前阅读副本，包含快照和可用字段。
- 只读 Agent 可使用 `issues.handoff` 得到 Markdown 摘要和验收清单。`issues.get` 返回完整条目与原文节选。更长内容用 `reports.get` 指定已登记的文件名和起始行。
- 需要本地文件包且有写入授权时使用下列命令。按需在 `pack` 后传多个完整编号。默认使用保存的快照，不复制图片和文本附件。

~~~powershell
python -B -X utf8 tools/review.py pack 20261218-full/GROUP-07 20261218-full/PLAN-01 --live
~~~

结果位于 `work/handoffs/<时间与摘要>/`。从 `README.md` 进入，按序号阅读每个目录下的 `brief.md`、`excerpt.txt`、`finding.json`、`locations.json`、`related.json`、`history.json` 和 `acceptance.md`。`manifest.json` 记录内容校验值。确需本地证据副本时才添加 `--include-files`，先检查隐私和授权。交接包不执行脚本、不外发文件。

## 实施前确认

1. 当前工程是否仍有这个入口，现有测试、协议和状态所有者是什么。
2. 原报告有哪些结论已被其他改动影响，哪些仅在指定条件下成立。
3. 哪些位置有相同文本但语境已变。请重新阅读调用方、错误传播、取消与清理路径。
4. 用户授权的修改边界、兼容约束、验证方法和回滚点是什么。
5. 实施后保存实际测试结果、制品身份与未覆盖场景。按 [复核流程](verification.md) 追加证据，状态登记另行处理。

给执行 Agent 的指示可这样写。

> 先只读核对我指定的完整 UID、原文和最新复核。检查当前调用链、相反证据、并发改动和验证要求。根据用户授权范围决定下一步。报告里提出的改法需独立判断。若已授权正式修改，按当前项目规则修复根因并交付可复核结果，保留待验项。
