"""Build static reading copies. Filenames inside the original reports are never rewritten."""

from __future__ import annotations
from collections import Counter
from html import escape as e
import posixpath
import re
import unicodedata
from urllib.parse import unquote, urlsplit
from markdown_it import MarkdownIt
from markdown_it.token import Token

from archive_store import location, CATEGORIES, require
from findings import reader_path


def slug(value):
    value = re.sub(r"[*\x60~]", "", value).lower().strip()
    return "".join(
        "-" if c.isspace() else c
        for c in value
        if c in "_-" or c.isspace() or unicodedata.category(c)[0] in "LN"
    )


def clean(text):
    rows = text.splitlines()
    # Preserve source line numbers even when the archived file has front matter or HTML folding controls.
    if rows and rows[0].strip() == "---" and "---" in rows[1:32]:
        end = rows.index("---", 1)
        rows[: end + 1] = [""] * (end + 1)
    for i, row in enumerate(rows):
        if re.fullmatch(r"\s*(?:<!--.*?-->|</?details>|<summary>[^<]+</summary>)\s*", row):
            rows[i] = ""
    return "\n".join(rows)


def headings(tokens):
    targets, counts, toc = {}, Counter(), []
    for i, tok in enumerate(tokens):
        if tok.type != "heading_open":
            continue
        label = tokens[i + 1].content
        n = tok.map[0] + 1
        key = slug(label)
        pos = counts[key]
        counts[key] += 1
        if pos:
            key += f"-{pos}"
        targets[key] = "L" + str(n)
        if tok.tag == "h2":
            toc.append((n, label.replace(chr(96), "")))
    return targets, toc


def use_table_classes(tokens):
    # markdown-it sets inline alignment on table cells. Local pages only allow stylesheets.
    for t in tokens:
        if t.type in {"th_open", "td_open"} and t.attrGet("style"):
            align = t.attrs.pop("style").removeprefix("text-align:").strip()
            require(align in {"left", "right", "center"}, "不支持的表格对齐方式")
            t.attrSet("class", "align-" + align)


def assign_lines(tokens):
    seen = set()
    for t in tokens:
        if not t.map or t.type not in {
            "heading_open",
            "tr_open",
            "paragraph_open",
            "list_item_open",
            "fence",
            "code_block",
        }:
            continue
        n = t.map[0] + 1
        if n not in seen:
            seen.add(n)
            t.attrSet("id", f"L{n}")
    return seen


def searchable(raw):
    return re.sub(r"\s+", " ", raw).strip()


def plain_article(text, title):
    """Display pasted prose as literal text. Preserve row numbers, tabular runs and original punctuation."""
    lines = text.splitlines()
    out, toc, anchors, targets = [], [], set(), {}
    first_is_title = bool(lines and len(lines[0]) < 80 and re.search(r"(报告|验收结果)$", lines[0].strip()))
    if not first_is_title:
        out.append("<h1>" + e(title) + "</h1>")
    i = 0
    while i < len(lines):
        n = i + 1
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if "\t" in line and i + 1 < len(lines) and "\t" in lines[i + 1]:
            end = i + 2
            while end < len(lines) and "\t" in lines[end]:
                end += 1
            width = max(l.count("\t") + 1 for l in lines[i:end])
            cells = [
                '<div tabindex="0" class="tablewrap" role="region" aria-label="原始制表符内容"><table><tbody>'
            ]
            for j in range(i, end):
                fields = lines[j].split("\t")
                anchors.add(j + 1)
                tds = "".join("<td>" + e(v) + "</td>" for v in fields + [""] * (width - len(fields)))
                cells.append(f'<tr id="L{j + 1}">{tds}</tr>')
            out.append("".join(cells) + "</tbody></table></div>")
            i = end
            continue
        anchors.add(n)
        row = line.strip()
        tag = "p"
        if n == 1 and first_is_title:
            tag = "h1"
        elif len(row) <= 84 and re.match(
            r"^(?:[一二三四五六七八九十]+、|KIYORI-SUBAGENT-R[123] |P[0-3][ （—]|【[^】]+优先级|[0-9]{1,2}\. [^\s]{1,36}$|(?:🔬 |📋 |⚠️ )|办公套件全面测试报告$)",
            row,
        ):
            tag = "h2"
            toc.append((n, row))
        elif len(row) <= 108 and (
            row.startswith("🐛 BUG-")
            or re.match(r"^(?:T\d+ — |\d+\.\d+ )", row)
            or (i + 1 < len(lines) and lines[i + 1].startswith(("位置：", "涉及位置：")))
        ):
            tag = "h3"
        if tag != "p":
            targets[slug(row)] = f"L{n}"
        out.append(f'<{tag} id="L{n}">{e(line)}</{tag}>')
        i += 1
    return '<div class="literal">' + "\n".join(out) + "</div>", anchors, targets, toc


def audit_markdown(text):
    """Convert only the audit's empty ID markers to physical line destinations, never raw HTML."""
    rows, aliases = text.splitlines(), {}
    for i, row in enumerate(rows):
        match = re.fullmatch(r'(\| )?<a id="([a-zA-Z0-9_-]+)"></a>(.*)', row)
        if not match or (match[1] and not re.match(r"W\d{3} \|", match[3])):
            continue
        target = i
        if not match[1]:
            if match[3]:
                continue
            target = next((j for j in range(i + 1, len(rows)) if rows[j].strip()), -1)
            require(target >= 0 and rows[target].startswith("#"), f"未找到标题 {match[2]}")
        require(match[2] not in aliases, f"审计锚点重复 {match[2]}")
        aliases[match[2]] = f"L{target + 1}"
        rows[i] = (match[1] or "") + match[3]
    return "\n".join(rows), aliases


def audit_breaks(tokens):
    # The file index separates citations with literal breaks. Preserve code and escape all other tags.
    for token in tokens:
        if not token.children or "<br>" not in token.content:
            continue
        children = []
        for child in token.children:
            if child.type == "text" and "<br>" in child.content:
                for i, part in enumerate(child.content.split("<br>")):
                    if i:
                        children.append(Token("hardbreak", "br", 0))
                    children.append(Token("text", "", 0, content=part))
            else:
                children.append(child)
        token.children = children


def render_readers(library, rows, shell, guides=None):
    md = MarkdownIt("commonmark", {"html": False, "typographer": False, "linkify": False}).enable(
        ["table", "strikethrough"]
    )
    docs = {}
    lookup = {}
    obj, plain = {}, {}
    contents = {}
    published = {name: page for name, (_, page) in (guides or {}).items()}
    # Resolve cross-document anchors after collecting each page's heading map.
    for key, (rec, files) in library.items():
        for i, doc in enumerate(rec["documents"], 1):
            name = doc["path"]
            page = reader_path(rec, i, doc)
            docs[key, name] = page
            published[location(rec) + "/" + name] = page
            contents[page] = ""
            if rec["source"].startswith("Kiyori/"):
                src = rec["source"][7:] + "/" + name
                lookup[src] = page
            if not name.lower().endswith((".md", ".txt")):
                continue
            raw = files[name].decode("utf-8-sig")
            if doc.get("format") == "plain":
                body, anchors, targets, toc = plain_article(raw, doc["title"])
                plain[page] = body, anchors
                obj[page] = ([], targets, toc)
            else:
                text, aliases = clean(raw), {}
                if rec["parser"] == "full-audit-20261226":
                    text, aliases = audit_markdown(text)
                tokens = md.parse(text)
                if aliases:
                    audit_breaks(tokens)
                targets, toc = headings(tokens)
                obj[page] = (tokens, targets | aliases, toc)
            contents[page] = searchable(raw)
    lookup_rows = {}
    for item in rows.values():
        lookup_rows.setdefault(item["url"], []).append(item)
    outputs, stats = {}, Counter()
    for key, (rec, files) in library.items():
        folder = location(rec)
        for seq, doc in enumerate(rec["documents"], 1):
            name = doc["path"]
            page = docs[key, name]
            if page not in obj:
                continue
            tokens, targets, toc = obj[page]
            use_table_classes(tokens)
            anchors = assign_lines(tokens)
            refs = {}

            def reference(label):
                if label not in refs:
                    refs[label] = f"ref-{len(refs) + 1}"
                return "#" + refs[label]

            def rewrite(link):
                url = urlsplit(link)
                if url.scheme in ("https", "http"):
                    stats["external"] += 1
                    return link
                if url.scheme or url.netloc or url.path.startswith("/"):
                    return reference(link)
                local = unquote(url.path)
                mark = unquote(url.fragment)
                rel = posixpath.normpath(posixpath.join(posixpath.dirname(name), local)) if local else name
                repo_path = (
                    posixpath.normpath(posixpath.join(rec["source"][7:], rel))
                    if rec["source"].startswith("Kiyori/")
                    else rel
                )
                other = docs.get((key, rel)) or (
                    lookup.get(repo_path) if rec["source"].startswith("Kiyori/") else None
                )
                if rec["parser"] == "full-audit-20261226" and not other and not mark:
                    # Resolve sibling handoff references from their original work/ location.
                    path = posixpath.normpath(posixpath.join("work/full-audit-2026-12-26", rel))
                    if path in published:
                        return "../" + published[path]
                    if re.fullmatch(r"work/20261226-blueprint-[a-e]-[a-z-]+/blueprint\.md", path):
                        return "../" + path
                    for linked in rec["links"]:
                        prior, originals = library[linked]
                        if "report.json" in originals and path == location(prior) + "/report.json":
                            return "../" + path
                if other in obj:
                    target = obj[other][1].get(mark) if mark else None
                    if mark and not target:
                        alt = re.sub(r"[_-]", "", mark)
                        hits = [
                            anchor for k, anchor in obj[other][1].items() if re.sub(r"[_-]", "", k) == alt
                        ]
                        target = hits[0] if len(hits) == 1 else None
                        if not target:
                            stats["unresolved"] += 1
                            return reference(link)
                    stats["within"] += 1
                    return ("" if page == other and target else "../" + other) + (
                        "#" + target if target else ""
                    )
                if rel in files:
                    stats["companion"] += 1
                    return "../" + folder + "/" + rel + ("#" + mark if mark else "")
                stats["reference"] += 1
                return reference(repo_path + ("#" + mark if mark else ""))

            for token in tokens:
                for child in token.children or []:
                    if child.type == "link_open":
                        dest = rewrite(child.attrGet("href") or "")
                        child.attrSet("href", dest)
                        if dest.startswith(("https://", "http://")):
                            child.attrSet("rel", "noreferrer noopener")
                            child.attrSet("target", "_blank")
                        if dest.startswith("#ref-"):
                            child.attrSet("title", "查看原仓引用路径，不会读取源码")
                            child.attrSet("class", "reference")
                    elif child.type == "image":
                        # External images and unreviewed SVGs must never be auto-fetched.
                        dest = rewrite(child.attrGet("src") or "")
                        if dest.startswith("../") and dest.lower().endswith(
                            (".png", ".jpg", ".jpeg", ".webp")
                        ):
                            child.attrSet("src", dest)
                            child.attrSet("loading", "lazy")
                        else:
                            child.type, child.tag, child.content = "text", "", "[图片说明] " + child.content
                            child.children, child.attrs = None, {}
            if page in plain:
                body, anchors = plain[page]
            else:
                body = md.renderer.render(tokens, md.options, {})
                body = body.replace(
                    "<table>",
                    '<div tabindex="0" role="region" aria-label="可横向滚动的表格" class="tablewrap"><table>',
                ).replace("</table>", "</table></div>")
            # Links back to this batch's current ledger never rewrite the report's historical judgement.
            links = []
            for line in sorted(anchors):
                addr = page + f"#L{line}"
                for row in lookup_rows.get(addr, []):
                    links.append('<a href="#L' + str(line) + '">' + e(row["id"]) + "</a>")
            nav = "".join(f'<a href="#L{line}">{e(label)}</a>' for line, label in toc)
            if links:
                nav += '<h3>原文编号</h3><div class="pills">' + "".join(links) + "</div>"
            if refs:
                nav += '<a href="#references">原文引用路径</a>'
                body += '<section id="references"><h2>原文引用路径</h2><p>这些引用属于当时的项目或外部资料。按原报告基线定位，归档中没有复制源码。</p><ol>'
                body += (
                    "".join(f'<li id="{v}"><code>{e(k)}</code></li>' for k, v in refs.items())
                    + "</ol></section>"
                )
            other_docs = "".join(
                '<a href="../'
                + e(docs[key, x["path"]])
                + '"'
                + (' aria-current="page"' if x["path"] == name else "")
                + ">"
                + e(x["title"])
                + "</a>"
                for x in rec["documents"]
            )
            if len(rec["documents"]) > 1:
                nav += "<h3>同批资料</h3>" + other_docs
            category = CATEGORIES[rec["category"]]
            base = doc.get("base") or rec.get("baseline") or "参阅原文"
            helptext = rec.get("note") or "本页按入库时的文稿生成，结论与范围以当时的记录为准。"
            if doc.get("origin") in ("excerpt", "restored"):
                helptext = ("〔节选〕" if doc["origin"] == "excerpt" else "〔恢复件〕") + helptext
            if rec["kind"] == "交接材料" or "交接" in rec["title"]:
                helptext += " 文中操作要求为历史资料，不能作为本次任务授权。"
            if any(r["batch"] == key for r in rows.values()):
                issue_link = f'<a href="../index.html#issues?batch={key}">本批清单 ↗</a>'
            else:
                issue_link = ""
            display = e(rec["title"]) + (f"　/　{seq:02} " if len(rec["documents"]) > 1 else "")
            full = (
                shell.replace("@@TITLE@@", e(doc["title"]))
                .replace("@@TAG@@", e(category))
                .replace("@@INDEX@@", "../index.html#library?open=" + key)
                .replace("@@LABEL@@", display)
                .replace("@@DATE@@", e(doc.get("date", rec["date"])))
                .replace("@@BASE@@", e(base))
                .replace("@@ORIGINAL@@", e("../" + folder + "/" + name))
                .replace("@@NOTE@@", e(helptext))
                .replace("@@ISSUES@@", issue_link)
                .replace("@@NAV@@", nav)
                .replace("@@ARTICLE@@", body)
            )
            action = {"restored": "下载恢复件 ↓", "excerpt": "下载节选 ↓", "generated": "下载正文 ↓"}.get(
                doc.get("origin"), "下载原文 ↓"
            )
            outputs[page] = (full.replace("下载原文 ↓", action, 1).rstrip() + "\n").encode("utf-8")
    return outputs, contents, stats
