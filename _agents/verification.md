# 独立复核与证据回写

## 先排除版本误差

阅读原始 UID、观察时间、附件和当前状态。先独立记录当前实现、触发条件与反例，再比较旧结论。决定是支持、反对、尚不能下结论、观察到已解决，还是观察到回归。仅看到文件移动或构建成功不足以证明原问题解决。

一条证据需要标明来源、环境、输入、结果和未测范围。`reviewer` 记录实际工具与访问方式。它只说明自报来源，不能据此认证账号。历史意见彼此不一致时可并存，后续再由获得授权的人决定状态。

## 追加独立观察

~~~powershell
$uid = "20261218-full/GROUP-07"
$detail = python -B -X utf8 tools/review.py show $uid | ConvertFrom-Json
$revision = $detail.record.revision
python -B -X utf8 tools/review.py review review.json --revision $revision --dry-run
~~~

`review.json` 使用 [复核对象](../_specs/schemas/review-v1.schema.json)，内容形状见 [复核标准](../_specs/review-standard.md)。正式登记需获准，再去掉 `--dry-run`。有附件时按 [证据标准](../_specs/evidence-standard.md) 另外附证。

## 处理状态需要单独判断

每次写入后重新读取当前 `revision` 与 `status`。下例只模拟状态变更。适用前提为复核确认仍需处理且当前状态允许变更。替换示例里的依据再正式登记。

~~~powershell
$detail = python -B -X utf8 tools/review.py show $uid | ConvertFrom-Json
python -B -X utf8 tools/review.py status $uid --revision $detail.record.revision --from $detail.record.status --to "已确认" --note "填写实际范围与复核依据" --dry-run
~~~

记录版本已变化时先核对同事的新记录。已修复待验证、已验证解决、已失效都要求 `--proof`。可同时填写 `--task` 与 `--commit`。证据变动、决定纠正和撤回均保留独立历史。最后运行 `python -B -X utf8 tools/library.py check`，核对新的版本、事件与页面内容。

## 可复制的复核任务

> 请独立检查指定 UID 在当前实现中的表现，分别列出支持与相反依据。明确验证层次、样本、输入、覆盖范围和未验证事项。未授权登记时只交付复核对象。复核决定与处理状态分开，禁止覆盖原作者的观察。
