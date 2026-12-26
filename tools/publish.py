"""Deterministic offline article, navigation and tracking exports."""

from html import escape as esc
from html.parser import HTMLParser
import json
import posixpath
import re
from urllib.parse import urlsplit, unquote, parse_qs
from markdown_it import MarkdownIt

from archive_store import CATEGORIES, KINDS, STATUSES, confined, json_bytes, location, require
from findings import reader_path, csv_export, collect
from readers import render_readers, use_table_classes
import forms
import curation
import indexing


def encoded(value):
    return (value.rstrip() + "\n").encode("utf-8")


def summary(rec, contents):
    folder = location(rec)
    key = rec["id"]
    docs = []
    for n, source in enumerate(rec["documents"], 1):
        page = reader_path(rec, n, source)
        docs.append(dict(source, page=page, original=folder + "/" + source["path"], text=contents[page]))
    excerpts = sum(d.get("origin") == "excerpt" for d in docs)
    restored = sum(d.get("origin") == "restored" for d in docs)
    generated = sum(d.get("origin") == "generated" for d in docs)
    extra = {}
    if rec["parser"] == "review-v1":
        extra = {"format": "kiyori.review/1", "report": folder + "/report.json"}
    return dict(
        id=key,
        title=rec["title"],
        category=rec["category"],
        kind=rec["kind"],
        date=rec["date"],
        directory=folder,
        source=rec["source"],
        sourceHead=rec.get("sourceHead", ""),
        tags=rec["tags"],
        summary=rec["summary"],
        note=rec.get("note", ""),
        baseline=rec.get("baseline", ""),
        expected=rec["expected"],
        files=len(rec["files"]),
        originals=len(rec["files"]) - excerpts - restored - generated,
        generated=generated,
        **extra,
        excerpts=excerpts,
        restored=restored,
        documents=docs,
        links=rec.get("links", []),
        entry=folder + "/" + rec["entry"] if rec.get("entry") else docs[0]["page"],
        bundle=folder + "/" + rec["bundle"] if rec.get("bundle") else "",
        nativeIndex=folder + "/index.html" if rec["parser"] == "product-v1" else "",
        receipt="_catalog/" + key + ".json",
    )


def compact(batches):
    return [
        dict(b, documents=[{k: v for k, v in d.items() if k != "text"} for d in b["documents"]])
        for b in batches
    ]


def index_text(batches, stats):
    def cell(value):
        return str(value).replace("|", r"\|").replace("\n", " ").replace("[", r"\[").replace("]", r"\]")

    def target(path):
        # CommonMark needs angle brackets around destinations with spaces or unbalanced parentheses.
        return "<" + path + ">" if re.search(r"[\s()]", path) else path

    result = [
        "# Kiyori 报告总索引",
        "",
        "[离线首页](index.html) · [使用说明](README.md) · [问题表格](_tracking/issues.csv) · [审查记录](_tracking/issues.json) · [批次数据](catalog.json)",
        "",
        f"共 {stats['batches']} 批、{stats['documents']} 份正文、{stats['originals']} 个原始文件、{stats['restored']} 个恢复件与 {stats['excerpts']} 份节选，收录 {stats['issues']} 条原始编号和 {stats['reviews']} 条后续复核。",
        "",
        "原件按当时日期与证据解读。历史优先级不代表当前缺陷，交接材料不授予任何执行权限。此页由工具生成。",
        "",
        "## 分类导航",
        "",
        "| 分类 | 批次 | 正文 | 审查条目 |",
        "| --- | ---: | ---: | ---: |",
    ]
    for code, label in CATEGORIES.items():
        bs = [b for b in batches if b["category"] == code]
        result.append(
            f"| [{code}　{label}](index.html#library?category={code}) | {len(bs)} | {sum(len(b['documents']) for b in bs)} | {sum(b['expected'] for b in bs)} |"
        )
    result.extend(["", "## 按日期阅读", ""])
    for b in batches:
        actions = [f"[阅读]({target(b['entry'])})", f"[校验清单]({b['receipt']})"]
        if b.get("report"):
            actions.append(f"[结构化报告]({target(b['report'])})")
        if b["bundle"]:
            actions.append(f"[原始 ZIP]({target(b['bundle'])})")
        if b["expected"]:
            actions.append(f"[{b['expected']} 条审查记录](index.html#issues?batch={b['id']})")
        if b["nativeIndex"]:
            actions.append(f"[原版索引]({target(b['nativeIndex'])})")
        safe = forms.literal if b.get("report") else cell
        result.extend(
            [
                f"### {b['date']} · {safe(b['title'])}",
                "",
                " · ".join(actions),
                "",
                f"{b['kind']}，归入{CATEGORIES[b['category']]}。编号 "
                + chr(96)
                + b["id"]
                + chr(96)
                + "。"
                + (safe(b["summary"]) if b.get("report") else b["summary"]),
                "",
            ]
        )
        if b["note"]:
            result.extend([safe(b["note"]) if b.get("report") else b["note"], ""])
        for d in b["documents"]:
            base = d.get("base") or b["baseline"]
            label = {"excerpt": "节选", "restored": "恢复件", "generated": "生成正文"}.get(
                d.get("origin"), "原件"
            )
            result.append(
                f"- [{cell(d['title'])}]({target(d['page'])}) · [{label}]({target(d['original'])})"
                + (" · " + chr(96) + base + chr(96) if base else "")
            )
        result.append("")
    return encoded("\n".join(result))


GUIDES = {
    "README.md": ("使用说明", "read/guide.html"),
    "docs/initial-import.md": ("首次归档范围", "read/sources.html"),
    "docs/maintenance.md": ("入库、跟踪与恢复", "read/maintenance.html"),
    "docs/architecture.md": ("目录结构与设计", "read/architecture.html"),
    "CONTEXT.md": ("资料与状态定义", "read/terms.html"),
    "AGENTS.md": ("Agent 维护约定", "read/agent-guide.html"),
    "_agents/START_HERE.md": ("跨工具快速开始", "read/start.html"),
    "_agents/readonly-review.md": ("只读分析", "read/analysis.html"),
    "_agents/report-submission.md": ("预检与提交", "read/submission.html"),
    "_agents/implementation.md": ("开发交接", "read/implementation.html"),
    "_agents/verification.md": ("独立复核", "read/verification.html"),
    "_agents/mcp-usage.md": ("本地 MCP", "read/mcp.html"),
    "_specs/report-standard.md": ("报告格式", "read/reports.html"),
    "_specs/finding-standard.md": ("问题与关联", "read/findings.html"),
    "_specs/evidence-standard.md": ("证据与附件", "read/evidence.html"),
    "_specs/location-standard.md": ("源码定位", "read/locations.html"),
    "_specs/review-standard.md": ("复核与状态", "read/reviews.html"),
    "docs/STATUS.md": ("维护与验证记录", "read/status.html"),
}


def guides(root, shell):
    active = {name: values for name, values in GUIDES.items() if confined(root, name).is_file()}
    require("README.md" in active, "缺少资料库使用说明")
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    for source, (title, path) in active.items():
        raw = confined(root, source).read_text(encoding="utf-8-sig")
        tree = md.parse(raw)
        use_table_classes(tree)
        headers = []
        for i, tok in enumerate(tree):
            if tok.type == "heading_open" and tok.tag == "h2":
                anchor = "section-" + str(len(headers) + 1)
                tok.attrSet("id", anchor)
                headers.append((anchor, tree[i + 1].content))
        for tok in tree:
            for node in tok.children or []:
                if node.type != "link_open":
                    continue
                url = node.attrGet("href")
                if url.startswith(("#", "https://", "http://")):
                    continue
                pieces = urlsplit(url)
                target = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(pieces.path)))
                dest = active[target][1] if target in active else target
                node.attrSet("href", "../" + dest + ("#" + pieces.fragment if pieces.fragment else ""))
        body = (
            md.renderer.render(tree, md.options, {})
            .replace("<table>", '<div class="tablewrap"><table>')
            .replace("</table>", "</table></div>")
        )
        nav = "".join('<a href="#' + key + '">' + esc(label) + "</a>" for key, label in headers)
        nav += '<h3>快速入口</h3><a href="../index.html">资料目录</a><a href="../index.html#issues">审查清单</a><a href="../index.html#desk">Agent 协作</a>'
        for prefix, heading in (("_agents/", "协作流程"), ("_specs/", "数据规范"), ("", "资料库维护")):
            links = "".join(
                '<a href="../'
                + dest
                + '"'
                + (' aria-current="page"' if name == source else "")
                + ">"
                + label
                + "</a>"
                for name, (label, dest) in active.items()
                if name.startswith(prefix) and (prefix or not name.startswith("_"))
            )
            if links:
                nav += "<h3>" + heading + "</h3>" + links
        page = (
            shell.replace("@@TITLE@@", title)
            .replace("@@TAG@@", "使用说明")
            .replace("@@INDEX@@", "../index.html")
        )
        page = (
            page.replace("返回本批资料", "返回资料目录")
            .replace("@@LABEL@@", "Kiyori Reports")
            .replace("@@DATE@@", "离线版")
        )
        page = page.replace("@@ORIGINAL@@", "../" + source).replace(
            "@@ISSUES@@", '<a href="../index.html#issues">审查清单</a>'
        )
        page = page.replace("@@NAV@@", nav).replace("<br>代码基线　<code>@@BASE@@</code>", "")
        page = page.replace("@@NOTE@@", "阅读不需要服务器。维护命令请在资料库根目录运行。")
        yield path, encoded(page.replace("@@ARTICLE@@", body))


def generate(root, library, history, *, log=None, staged=None, snapshot=None):
    require(library, "至少需要一批资料")
    ui = lambda name: confined(root, "tools/ui/" + name).read_text(encoding="utf8")
    rows = collect(library, history)
    edges = curation.merge(root, rows, log, staged)
    lookup = indexing.enrich(root, library, rows, snapshot)
    shell = ui("read.html")
    outputs, contents, counters = render_readers(library, rows, shell, GUIDES)
    require(not counters["unresolved"], f"存在无法定位的章节链接 {counters['unresolved']}")
    outputs["read/reader.css"] = encoded(ui("reader.css"))
    outputs.update(guides(root, shell))
    outputs.update(forms.assets())
    outputs[indexing.LOOKUP] = json_bytes(lookup)
    outputs["_tracking/relations.json"] = json_bytes(dict(schema=1, relations=edges))
    outputs["_views/library.js"] = encoded(ui("library.js"))
    outputs["_views/library.css"] = encoded(ui("library.css"))
    batches = [summary(library[k][0], contents) for k in sorted(library, reverse=True)]
    stats = dict(
        batches=len(batches),
        documents=sum(len(b["documents"]) for b in batches),
        files=sum(b["files"] for b in batches),
        originals=sum(b["originals"] for b in batches),
        restored=sum(b["restored"] for b in batches),
        excerpts=sum(b["excerpts"] for b in batches),
        issues=len(rows),
        reviews=sum("historical" in r for r in rows.values()),
        generated=sum(b["generated"] for b in batches),
        relations=len(edges),
        source=lookup["source"],
        suggested=sum(len(row["suggested"]) for row in rows.values()),
        independentReviews=sum(len(r["reviews"]) for r in rows.values()),
        changes=len(history["events"]),
        references=counters["reference"],
        categoryCount=len({b["category"] for b in batches}),
    )
    outputs["catalog.json"] = json_bytes(
        dict(schema=1, stats=stats, categories=CATEGORIES, batches=compact(batches))
    )
    outputs["_tracking/issues.json"] = json_bytes(
        dict(schema=1, statuses=STATUSES, items=list(rows.values()))
    )
    outputs["_tracking/issues.csv"] = csv_export(rows)
    outputs["INDEX.md"] = index_text(batches, stats)
    # Full forensic details stay in issues.json. The browser needs only the active revision.
    summaries = []
    for row in rows.values():
        item = {k: v for k, v in row.items() if k not in ("references", "links", "auditLog")}
        if len(row["details"]) < 3:
            raw = library[row["batch"]][1][row["document"]].decode("utf-8-sig").splitlines()
            excerpt = "\n".join(raw[row["line"] : row["endLine"]]).strip()
            item["extract"] = excerpt[:1100] + ("…" if len(excerpt) > 1100 else "")
        summaries.append(item)
    from standard import PROFILES, LINKS, CONFIDENCE

    dataset = dict(
        batches=batches,
        issues=summaries,
        categories=CATEGORIES,
        kinds=KINDS,
        statuses=STATUSES,
        source=lookup["source"],
        locationLabels=lookup["locationLabels"],
        linkLabels=LINKS,
        profiles={k: v[0] for k, v in PROFILES.items()},
        severity=forms.SEVERITY,
        confidence=CONFIDENCE,
        guides={name: page for name, (_, page) in GUIDES.items() if page in outputs},
    )
    inline = (
        json.dumps(dataset, ensure_ascii=False, separators=(",", ":"))
        .replace("<", r"\u003c")
        .replace(">", r"\u003e")
        .replace("&", r"\u0026")
    )
    recent = batches[0]
    caption = f"{len(recent['documents'])} 份正文"
    if recent["nativeIndex"] and recent["documents"][0]["path"] == "00-Overview.md":
        caption = f"{len(recent['documents']) - 1} 份专项与 1 份汇总"
    if recent["expected"]:
        caption += " · " + str(recent["expected"]) + " 条审查记录"
    caption += "。" + recent["summary"]
    params = dict(
        BATCHES=len(batches),
        COUNT=len(rows),
        DOCS=stats["documents"],
        FILES=stats["originals"],
        EXTRA=stats["excerpts"] + stats["restored"],
        DATE=recent["date"].replace("-", "."),
        TITLE=recent["title"],
        INTRO=caption,
        ENTRY=recent["entry"],
        KEY=recent["id"],
    )
    home = re.sub(
        r"@@([A-Z]+)@@", lambda m: esc(str(params[m[1]])) if m[1] != "DATA" else inline, ui("home.html")
    )
    if "read/sources.html" not in outputs:
        home = home.replace('<a href="read/sources.html">来源与收录范围 ↗</a>', "")
    outputs["index.html"] = encoded(home)
    return outputs, stats, batches, rows


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for k, value in attrs:
            if k == "id":
                require(value not in self.ids, f"页面内重复 id {value}")
                self.ids.add(value)
            if k in ("src", "href") and value:
                if value.startswith(("https://", "http://")):
                    require(tag == "a", f"禁止外部依赖 {value}")
                else:
                    self.urls.append(value)


def verify_links(root, outputs, batches, rows, library):
    payloads = {location(r) + "/" + p: data for r, fs in library.values() for p, data in fs.items()}
    anchors, urls = {}, []
    for name, b in outputs.items():
        if name.endswith(".html"):
            engine = Links()
            engine.feed(b.decode("utf8"))
            engine.close()
            anchors[name] = engine.ids
            urls.extend((name, url) for url in engine.urls)
    # The editor/Agent index is a separate entry point. Check its relative destinations as well.
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    for token in md.parse(outputs["INDEX.md"].decode("utf8")):
        for child in token.children or []:
            if child.type == "link_open":
                urls.append(("INDEX.md", child.attrGet("href")))
    for b in batches:
        urls.extend(
            ("index.html", b[f]) for f in ("entry", "bundle", "receipt", "nativeIndex", "report") if b.get(f)
        )
        for d in b["documents"]:
            urls.extend([("index.html", d["page"]), ("index.html", d["original"])])
        # Some original landing pages resolve anchors with their own JS after loading.
        if b["nativeIndex"]:
            if b["nativeIndex"] in payloads:
                data = re.search(
                    r'<script id="data" type="application/json">(.*?)</script>',
                    payloads[b["nativeIndex"]].decode("utf8"),
                    re.S,
                )
                require(data is not None, "原版索引缺少数据")
                anchors[b["nativeIndex"]] = set(json.loads(data[1])["items"])
    for row in rows.values():
        urls.append(("index.html", row["url"]))
        urls.extend(("index.html", dest) for dest in row.get("auditLinks", {}).values())
        if "native" in row:
            urls.append(("index.html", row["native"]))
        if "historical" in row:
            urls.append(("index.html", row["historical"]["url"]))
    receipts = {b["receipt"] for b in batches}
    seen = set()
    # Follow links from the original HTML entry points. Non-published source templates stay inert.
    queue = list(urls)
    for base, href in queue:
        u = urlsplit(href)
        require(not u.scheme and not u.netloc and not u.path.startswith(("/", "\\")), f"拒绝意外跳转 {href}")
        target = (
            posixpath.normpath(posixpath.join(posixpath.dirname(base), unquote(u.path))) if u.path else base
        )
        if target not in outputs and target not in seen:
            p = confined(root, target)
            require(p.is_file() or target in payloads or target in receipts, f"文件不存在 {base} → {href}")
            if target in payloads and target.lower().endswith(".html"):
                parser = Links()
                parser.feed(payloads[target].decode("utf-8-sig"))
                parser.close()
                anchors.setdefault(target, set()).update(parser.ids)
                queue.extend((target, src) for src in parser.urls)
            seen.add(target)
        if u.fragment and target in anchors:
            frag = unquote(u.fragment)
            if target == "index.html" and frag.split("?")[0] in ("issues", "library", "desk"):
                mode, _, args = u.fragment.partition("?")
                params = parse_qs(args)
                for arg, allowed in (
                    ("batch", library),
                    ("open", rows if mode == "issues" else library),
                    ("category", CATEGORIES),
                ):
                    require(all(v in allowed for v in params.get(arg, [])), f"无效的首页定位 {href}")
                continue
            require(frag in anchors[target], f"锚点不存在 {base} → {href}")
    return len(queue)
