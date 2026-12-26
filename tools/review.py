"""Kiyori Reports CLI. All input files are chosen explicitly by a local operator."""

from __future__ import annotations

from contextlib import nullcontext
from pathlib import Path
import argparse
import json
import sys
import zipfile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from archive_store import ROOT, STATUSES, confined, read_catalog, read_json, require
from standard import MAX_BYTES, PROFILES, decode
from service import Service, TOOLS, EVENTS, IssueSearch, describe
import curation
import handoff
import locations
import library


def load(path):
    if str(path) == "-":
        return decode(sys.stdin.buffer.read(MAX_BYTES + 1))
    return decode(curation.safe_input(Path(path)))


def config(root, mode="read", names="standard", repo=None):
    require(mode in ("read", "submit"), "客户端配置仅生成只读或投稿模式")
    entry = confined(root, "tools/mcp_server.py")
    require(entry.is_file(), "MCP 入口不可用")
    flags = ["-I", "-B", "-X", "utf8", str(entry), "--mode", mode, "--names", names]
    if repo is not None:
        flags += ["--repo", str(Path(repo).absolute())]
    return {"mcpServers": {"kiyori-reports-" + mode: {"command": sys.executable, "args": flags}}}


def parser():
    ap = argparse.ArgumentParser(description="Kiyori 报告库 · 入库、查询、定位与交接")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name, desc):
        return sub.add_parser(name, help=desc, description=desc)

    def page(p):
        p.add_argument("--limit", type=int, default=20)
        p.add_argument("--offset", type=int, default=0)

    def source(p):
        p.add_argument("--repo", type=Path, help="本地 Kiyori 仓库根路径，默认取资料库同级目录")

    def live(p):
        source(p)
        p.add_argument("--live", action="store_true", help="依据当前本地工作区重新计算定位，不保存")

    def key(p):
        p.add_argument("uid", help="优先使用 完整批次/原编号")

    def preview(p):
        p.add_argument("--dry-run", action="store_true", help="模拟完整校验，不产生正式更新")

    p = cmd("spec", "查看项目约定或指定 JSON Schema")
    p.add_argument("document", nargs="?", default="overview")
    p = cmd("guide", "查看共享协作指南")
    p.add_argument("page", nargs="?", default="start")
    p = cmd("template", "取得单一标准模板")
    p.add_argument("profile", choices=PROFILES)
    p = cmd("tools", "查看各工具参数、能力级别与约束")
    p.add_argument("name", nargs="?", choices=TOOLS)
    for name, desc in [("validate", "预检报告 JSON"), ("submit", "投递到待审队列")]:
        p = cmd(name, desc)
        p.add_argument("file", help="输入 JSON 路径或 - 表示标准输入")
    p = cmd("queue", "列出待审提交")
    p.add_argument("--all", action="store_true")
    p = cmd("pending", "核对单次待审原文")
    p.add_argument("batch")
    for kind in ("approve", "reject"):
        p = cmd(kind, "审批并发布指定提交" if kind == "approve" else "保留原提交并说明退回原因")
        p.add_argument("batch")
        p.add_argument("--digest", required=True)
        p.add_argument("--reviewer", help="可选的审核工具或维护者代号")
        if kind == "reject":
            p.add_argument("--reason", required=True)
        preview(p)
    p = cmd("find", "按编号、词组、文件、声明或状态检索记录")
    p.add_argument("q", nargs="?", default="")
    for name in IssueSearch.model_fields:
        if name == "line":
            p.add_argument("--line", type=int, help="配合 --file 反查指定行")
        elif name == "basis":
            p.add_argument("--basis", choices=("reported", "snapshot", "either"), default="either")
        elif name not in {"q", "offset", "limit"}:
            p.add_argument("--" + ("regression-risk" if name == "regressionRisk" else name), dest=name)
    page(p)
    p = cmd("reports", "列出批次或全文检索报告")
    p.add_argument("q", nargs="?", default="")
    for key_ in ("category", "kind", "profile"):
        p.add_argument("--" + key_)
    page(p)
    p = cmd("read", "按批次阅读目录或原文行范围")
    p.add_argument("batch")
    p.add_argument("--document")
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--lines", type=int, default=60)
    for name, desc in [
        ("show", "获取完整问题详情与修改版本"),
        ("history", "查看复核及处理历史"),
        ("related", "查看双向关联与同文件候选"),
        ("resolve", "逐段核对原始位置与历史快照或当前源码"),
        ("brief", "返回开发摘要与验收条件"),
    ]:
        p = cmd(name, desc)
        key(p)
        if name == "show":
            p.add_argument("--excerpt", type=int, default=3200)
        if name in ("resolve", "brief"):
            live(p)
    p = cmd("pack", "生成可携带的本地开发交接包，默认不复制附件")
    p.add_argument("uid", nargs="+")
    p.add_argument("--include-files", action="store_true")
    live(p)
    p = cmd("capture", "采集已跟踪的源码区间及摘要")
    source(p)
    p.add_argument("path")
    p.add_argument("startLine", type=int)
    p.add_argument("endLine", type=int)
    p.add_argument("--repository", choices=("Kiyori", "libraries/terminal"), default="Kiyori")
    p.add_argument("--role", default="related_logic")
    p.add_argument("--symbol")
    p = cmd("refresh", "重新核对所有可解析位置并发布本地快照")
    source(p)
    preview(p)
    for kind, desc in [
        ("review", "独立复核"),
        ("relate", "添加正式关联"),
        ("attach", "登记脱敏补充证据"),
        ("withdraw", "追加撤回依据"),
    ]:
        p = cmd(kind, desc)
        p.add_argument("file", help="事件数据对象 JSON，无需外层 data")
        p.add_argument("--revision", required=True)
        if kind == "attach":
            p.add_argument("--attachment", type=Path, help="本地维护者主动选择的脱敏文件")
        preview(p)
    p = cmd("status", "按预期版本与状态记录处理决定")
    key(p)
    p.add_argument("--from", required=True, dest="previous", choices=STATUSES)
    p.add_argument("--to", required=True, choices=STATUSES)
    p.add_argument("--revision", required=True)
    p.add_argument("--note", required=True)
    for name in ("proof", "task", "commit"):
        p.add_argument("--" + name, default="")
    preview(p)
    p = cmd("call", "以 JSON 对象调用指定操作")
    p.add_argument("name", choices=TOOLS)
    p.add_argument("--input", help="输入参数 JSON 文件，或 - 从标准输入读取")
    source(p)
    p = cmd("config", "打印独立 stdio 配置片段，不写客户端设置")
    p.add_argument("--mode", choices=("read", "submit"), default="read")
    p.add_argument("--names", choices=("standard", "portable"), default="standard")
    source(p)
    return ap


ACTIONS = {
    "spec": "reports.get_spec",
    "guide": "reports.get_guide",
    "template": "reports.get_template",
    "validate": "reports.validate",
    "submit": "reports.submit",
    "queue": "reports.inbox",
    "pending": "reports.pending",
    "approve": "reports.import",
    "reject": "reports.reject",
    "find": "issues.search",
    "reports": "reports.search",
    "read": "reports.get",
    "show": "issues.get",
    "history": "issues.history",
    "related": "issues.related",
    "resolve": "issues.resolve_location",
    "brief": "issues.handoff",
    "capture": "reports.capture_location",
    "review": "issues.add_review",
    "relate": "issues.relate",
    "attach": "issues.attach_evidence",
    "withdraw": "issues.withdraw",
    "status": "issues.update_status",
}


def run(root, args):
    cmd = args.cmd
    fields = {k: v for k, v in vars(args).items() if k not in ("cmd", "repo", "attachment") and v is not None}
    repo = getattr(args, "repo", None)
    if cmd == "config":
        return config(root, args.mode, args.names, repo)
    if cmd == "tools":
        if args.name:
            return describe(args.name, TOOLS[args.name])
        return {k: {"mode": v.mode, "use": v.description} for k, v in TOOLS.items()}
    if repo is None:
        repo = root.parent / "Kiyori"
    if cmd == "refresh":
        with nullcontext() if args.dry_run else library.locked(root):
            return locations.refresh(
                root,
                read_catalog(root),
                read_json(confined(root, library.LEDGER)),
                repo,
                dry_run=args.dry_run,
            )
    if cmd == "pack":
        return handoff.export(
            Service(root).catalog(), args.uid, repo if args.live else None, args.include_files
        )
    if cmd == "call":
        action = args.name
        fields = load(args.input) if args.input else {}
    else:
        action = ACTIONS[cmd]
        if cmd == "queue":
            fields = {"includeClosed": args.all}
        if cmd in ("submit", "validate"):
            fields = {"report": load(args.file)}
        if action in EVENTS:
            fields["data"] = load(fields.pop("file"))
        if "dry_run" in fields:
            fields["dryRun"] = fields.pop("dry_run")
    service = Service(
        root,
        mode=TOOLS[action].mode,
        repo=repo if cmd in ("capture", "call") or getattr(args, "live", False) else None,
    )
    return service.call(action, fields, attachment=getattr(args, "attachment", None))


def main():
    a = parser().parse_args()
    try:
        value = run(ROOT, a)
        print(json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2))
    except (ValueError, KeyError, IndexError, OSError, TypeError, zipfile.BadZipFile, OverflowError) as err:
        sys.exit("未执行完成 · " + str(err))


if __name__ == "__main__":
    main()
