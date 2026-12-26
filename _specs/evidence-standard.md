# 证据、界面与指标

## 记录能复核的事实

每条发现至少提供一项 `evidence`。用 `method` 说明取得方式，`observation` 说明看到什么。`reference` 写脱敏的测试名、报告行、样本编号或资料来源，`environment` 说明版本、配置、设备或访问条件。不要记录原始凭据、账号、会话全文、私有绝对路径或可识别用户的截图。

| 方式 | 可以支持的判断 |
| --- | --- |
| `source`、`document` | 对应版本的实现或契约。源码方式需同时提供定位 |
| `unit`、`integration` | 给定输入下组件行为或边界协作。保留测试选择和结果 |
| `build` | 特定变体编译、打包或生成制品。不能代替设备验收 |
| `device`、`benchmark` | 具体现场或可复算的测量。性能实测至少有一个真实样本 |
| `user` | 用户自己的观察、偏好或反馈，需说明复现条件 |
| `inference`、`design` | 推断、权衡或设计方向。分别列出验证方法与预期体验 |

## 界面与交互

`ui-ux` 报告的每条发现需有 `ui`。至少填写 `page`、`navigation`、`before`、`desired`。可补充窗口 `viewport`、字体倍率 `fontScale`、主题 `theme`、交互 `interaction`、无障碍 `accessibility`、脱敏截图编号 `screenshot`、原文案 `copyBefore` 与建议文案 `copyAfter`。

说明用户怎样进入和退出、如何中断或重试、错误和等待时看到什么。把视觉取舍与功能缺陷分开。文字建议说明使用语境、控件可用宽度、截断及翻译限制。只有源码证据时不要宣称观察到了真机现象。

## 性能、安装包与制品

性能报告每条需要 `metrics` 或具体待测项。每项名称、单位、测量方法与环境分别填写 `name`、`unit`、`method`、`environment`。`samples` 保存单次观察值，`target` 表示目标。未做测量时目标不能标为实测。

涉及制品时建议保存 `variant`、`abi`、`artifactSha256`、`optimization`。安装包总字节、压缩后成员、解压体积与安装占用分列。保留同一构建条件下的对照组。延迟需区分冷启动、热启动、样本量和异常值。估算节省应说明算法与重复计数风险。

## 追加附件

先准备 [文字证据对象](schemas/evidence-v1.schema.json)。对象使用完整 `uid`、`reviewer`、`evidence`、`caption` 及 `role`。角色可选 `before`、`after`、`observation` 或 `validation`。示例仅显示形状。

~~~json
{
  "uid": "20261218-full/GROUP-07",
  "reviewer": {"client": "复核者代号", "access": "local"},
  "evidence": {"method": "document", "observation": "在此填写实际观察与边界"},
  "caption": "在此填写证据说明",
  "role": "observation"
}
~~~

MCP 维护入口仅登记文字。附加文件由本机维护者明确选择，下例只预检。

~~~powershell
$uid = "20261218-full/GROUP-07"
$row = python -B -X utf8 tools/review.py show $uid | ConvertFrom-Json
python -B -X utf8 tools/review.py attach evidence.json --attachment redacted.png --revision $row.record.revision --dry-run
~~~

允许单帧 PNG、JPEG、WebP、UTF-8 TXT 和 JSON。单文件不超过 10,000,000 字节，JSON 另受 2,000,000 字节解析上限。图像最多 2,400 万像素，拒绝检测到的 EXIF。无需原始文件名，存储路径由内容 SHA-256 确定。相同内容可复用。

检查器不能识别所有元数据、像素中的隐私、嵌入内容或间接泄露。先在授权范围内脱敏并人工核对，再提交。撤回仅撤销当前采信，不抹除原始历史，收错敏感数据需先停止共享并由有权限的维护者单独处置。
