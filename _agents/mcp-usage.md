# 本地 MCP 接入与权限

服务入口是 [tools/mcp_server.py](../tools/mcp_server.py)。客户端通过标准输入输出启动子进程。进程随输入结束退出，无常驻服务、端口、远程网关或自动注册。分析源文件和读取报告属于不同权限，默认不绑定源码目录。

## 哪些客户端能用

| 客户端具备的能力 | 建议做法 |
| --- | --- |
| 能启动本地 stdio 工具 | 从以下命令生成配置片段。核对解释器、参数和权限后按实际客户端设置接入 |
| 仅有本地文件访问或终端 | 读 [快速开始](START_HERE.md)，使用 [命令行](../docs/maintenance.md)。结果与本地 MCP 由相同逻辑生成 |
| 网页端已有获准连接电脑的桥接能力 | 先确认桥接端支持的协议、可见数据和用户授权，检查工具列表，再调用公开的只读入口 |
| 无法连接本机 | 使用获准提供的模板和脱敏材料，输出 JSON 交给维护者。不要把凭据、私人日志或源码副本粘贴到网页 |

Codex、Antigravity 和网页端 Gemini 都可按上述能力选路径。浏览器页面无法凭一段本地命令自行获得进程权限。这里未对任一第三方客户端做注册、联网联调或账号认证。

## 生成配置片段

在报告库根目录执行。默认指向运行此命令的解释器与本库实际位置，命令只打印 JSON。将片段中对应条目合并到支持该结构的客户端，核对客户端的实际配置格式，无须覆盖其他服务。

~~~powershell
python -B -X utf8 tools/review.py config
python -B -X utf8 tools/review.py config --mode submit --names portable
python -B -X utf8 tools/review.py config --repo "D:\10_Project\Kiyori"
~~~

`--names portable` 仅改变对外名称，例如 `reports_get_spec` 对应 `reports.get_spec`。对仅允许字母、数字和下划线的调用环境可选这一方式。`--repo` 是**额外选择**，须由本机操作者指定可信的绝对路径。启用后允许获取已跟踪源码区间的哈希与即时定位，工具参数不能切换仓库。迁移后重新生成配置。

以下示意展示了一种仅允许读取的本机入口。实际以本库当前路径与可用解释器为准。

~~~json
{
  "mcpServers": {
    "kiyori-reports-read": {
      "command": "D:\\01_Environment\\Toolchains\\Python\\current\\python.exe",
      "args": ["-I", "-B", "-X", "utf8", "D:\\10_Project\\Kiyori-Reports\\tools\\mcp_server.py", "--mode", "read"]
    }
  }
}
~~~

不要把该入口粘贴成远程 URL。通过其他服务转发本地数据前，核对是否有外发授权，报告内容可能涉及未公开功能。没有合适的受限连接时使用只读文件工作流。

## 能力表

| 启动模式 | 可用操作 | 写入范围 |
| --- | --- | --- |
| `read`，默认 | 读取规范、模板、批次、问题、复核和交接摘要，模拟预检。已绑定源码时支持定位摘要 | 无资料库写入 |
| `submit` | 上述操作及 `reports.submit` | 待审报告与写入期间的短时锁。不能查看整个队列、审批或登记状态 |
| `maintain` | 额外开放队列、审批、退回、复核、文字证据、关联、撤回和状态登记 | 需显式 `--mode maintain --allow-maintenance`。仅限受信本地会话，不生成此模式的客户端配置 |

这些是单个 MCP 子进程的能力限制。操作系统权限、外部桥接身份与对方已拥有的通用终端权限需另外控制。不要同时向受限会话开放任意本地命令或任意文件写入。MCP 没有“执行脚本”“下载网页”“读取任意路径”“删除原件”“上传二进制”“写入客户端设置”等工具。

## 一次可复核的调用

1. 取 `tools/list` 并确认模式。先调用 `reports.get_spec`，参数 `{}`，查看允许的操作和模板。规范可传 `{"document":"report"}`。使用 `reports.get_guide` 加 `{"page":"start"}` 阅读与文件版相同的快速入口。`guides` 列出可选的固定页面名。
2. 用 `reports.get_template`，参数 `{"profile":"ui-ux"}`。替换示例字段。用 `issues.search` 查询 `{"file":"FunctionalPrompts.kt","limit":5}`，按返回的 `nextOffset` 翻页。要查同一文件的某一行，可传 `{"file":"FunctionalPrompts.kt","line":1015,"basis":"reported"}`。改成 `snapshot` 可只查最新保存的定位。
3. 用 `issues.get`、`issues.history`、`issues.related`，参数 `{"uid":"20261218-full/GROUP-07"}`。`issues.resolve_location` 可加 `"live":true`，前提为已绑定源码。`issues.handoff` 返回交接与验收文本。
4. 将报告对象放在 `report` 字段内调用 `reports.validate`。处理错误和警告后，在已获授权的投稿会话调用 `reports.submit`。资料维护另走 [审批步骤](report-submission.md)。
5. 读响应 `content[0].text` 中的 JSON，检查 `isError`。批次号与摘要要同时保留。协议错误、业务拒绝和待审未通过需分开处理。所有参数约束见 [完整工具表](../_specs/tools-v1.json)。

## 协议与故障定位

本地实现按 [MCP stdio](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)、[初始化流程](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) 与 [工具调用](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) 的 2025-11-25 版本核对。消息为一行一条的 UTF-8 JSON-RPC。客户端先 `initialize`，随后 `notifications/initialized`，再列出和调用工具。仅提供同步 tools。单条请求包括封装最多 2,000,000 字节。

- 启动后没有文字提示是预期行为。标准输出只传协议消息。若进程退出，先检查同一解释器下的 [依赖版本](../requirements.txt) 和绝对路径。
- 无投稿或维护工具时，先确认本轮是否确有授权，再检查启动模式。预检成功不赋予写权限。
- 遇到摘要冲突，请读最新队列内容再决定。遇到版本冲突，先重新读取记录。遇到锁和索引异常，按 [恢复说明](../docs/maintenance.md) 核对。
- 传给客户端的文字会尝试遮蔽常见凭据及机器路径。检测有遗漏与误判风险，仍须在入库与外发前人工核查。
