"""Read report formats without executing embedded content. Historical assertions stay historical."""

import csv
from datetime import datetime
import io
import json
import re
from archive_store import STATUSES, require, location


def reader_path(batch, number, doc):
    if doc["path"].lower().endswith((".html", ".pdf")):
        return f"{location(batch)}/{doc['path']}"
    return f"read/{batch['id']}-{number:02}.html"


def lines(files, name):
    return files[name].decode("utf-8-sig").splitlines()


def legacy_reviews(docs, files):
    rows = {}
    for n in (2, 3):
        f = docs[n]["path"]
        inside = False
        count = 0
        for i, line in enumerate(lines(files, f), 1):
            if line.startswith("## "):
                inside = line.startswith("## 2. ")
            if not inside or not re.match(r"^\| (?:F\d{2}|R2-\d{2}) ", line):
                continue
            cells = [v.strip() for v in line.strip("|").split("|")]
            key = cells[0].split()[0]
            require(key not in rows, f"复核行重复 {key}")
            rows[key] = dict(document=f, line=i, assessment=cells[-2], detail=cells[-1])
            count += 1
        require(count == (32 if n == 2 else 24), f"复核数量变化 {f}")
    return rows


def field_observations(mode, docs, data):
    """Keep only explicit identifiers and preserve the source's own severity language."""
    for doc in docs:
        name = doc["path"]
        for n, text in enumerate(lines(data, name), 1):
            row = dict(document=name, line=n)
            if mode == "numbered-tests":
                m = re.fullmatch(r"### (B\d+|D-\d{2}) · (P\d) · (.+)", text)
                if m:
                    yield dict(
                        row,
                        id=m[1],
                        priority=m[2],
                        title=m[3],
                        evidence="原作者黑盒测试",
                        topic="子智能体系统测试" if m[1][0] == "B" else "开发工具链第三轮",
                    )
            elif mode == "ffmpeg-tests":
                m = re.fullmatch(r"🐛 (BUG-\d+)【([^】]+)】(.+)", text)
                if m:
                    yield dict(
                        row,
                        id=m[1],
                        priority=m[2],
                        title=m[3],
                        evidence="原作者复测",
                        topic="FFmpeg 双环境测试",
                    )
            elif mode == "bili-tests":
                m = re.fullmatch(r"### (P\d-\d+)：(.+)", text)
                if m:
                    yield dict(
                        row,
                        id=m[1],
                        priority=m[1].split("-")[0],
                        title=m[2],
                        evidence="原作者测试",
                        topic="Bilibili 工具",
                    )
            elif mode == "office-tests":
                m = re.fullmatch(r"### .*?\b([DN]\d+(?:/D\d+)?)｜(.+)", text)
                if m:
                    for code in m[1].split("/"):
                        yield dict(
                            row,
                            id=code,
                            title=m[2],
                            evidence="原作者复测" if code.startswith("D") else "原报告附项",
                            topic="办公套件回归" if code.startswith("D") else "办公套件复测附项",
                        )
            elif mode == "toolchain-early":
                if name == docs[0]["path"]:
                    m = re.fullmatch(r"### (F\d+)\(([^)]+)\)(.+)", text)
                    if not m:
                        continue
                    follow = docs[1]["path"]
                    refs = [
                        (i, line)
                        for i, line in enumerate(lines(data, follow), 1)
                        if line.startswith("| " + m[1] + " | ")
                    ]
                    require(len(refs) == 1, f"{m[1]} 第二轮复核数量异常")
                    index, details = refs[0]
                    cells = details.split("|")
                    require(len(cells) == 6, f"{m[1]} 第二轮表格变化")
                    result = dict(
                        document=follow,
                        line=index,
                        assessment=cells[3].strip().replace("**", ""),
                        detail=cells[4].strip(),
                    )
                    yield dict(
                        row,
                        id=m[1],
                        priority=m[2],
                        title=m[3],
                        evidence="首轮留存节选",
                        topic="开发工具链首轮",
                        historical=result,
                    )
                else:
                    m = re.fullmatch(r"### (N\d+) (.+)", text)
                    if m:
                        yield dict(row, id=m[1], title=m[2], evidence="第二轮恢复件", topic="开发工具链复测")


def outline(rec, data):
    docs = rec["documents"]
    mode = rec["parser"]
    if mode == "review-v1":
        from forms import extract_standard

        yield from extract_standard(rec, data)
        return
    if mode == "none":
        return
    if mode == "full-audit-20261226":
        from full_audit import observations

        yield from observations(rec, data)
        return
    if mode in {"numbered-tests", "ffmpeg-tests", "office-tests", "bili-tests", "toolchain-early"}:
        yield from field_observations(mode, docs, data)
    elif mode == "simple-v1":
        for row in json.loads(data["findings.json"].decode("utf-8-sig")):
            require(
                isinstance(row, dict)
                and set(row)
                <= {"id", "document", "line", "title", "priority", "evidence", "topic", "details"},
                "findings.json 字段错误",
            )
            yield row
    elif mode == "product-v1":
        source = json.loads(data["issues.json"].decode("utf-8-sig"))
        require(source["base"] == rec["baseline"], "审查基线不一致")
        for item in source["items"]:
            topics = source["groups"]
            require(0 <= item["group"] < len(topics), "缺失分组")
            group = topics[item["group"]]
            require(item["id"] in group[2].split(), f"分组索引错误 {item['id']}")
            yield dict(
                id=item["id"],
                document=item["file"],
                line=item["line"],
                title=item["title"],
                priority=item["p"],
                evidence=item["evidence"],
                topic=group[0],
                details=item["fields"],
                locations=item["locations"],
                embedded="index.html#" + item["id"],
            )
    elif mode == "performance-20261211":
        file = docs[0]["path"]
        table = list(csv.DictReader(io.StringIO(data["findings.csv"].decode("utf-8-sig"))))
        anchors = dict(
            (code, anchor)
            for anchor, code in re.findall(
                r'<h3 id="([^"]+)">([DO]\d\d) /', data[rec["entry"]].decode("utf-8-sig")
            )
        )
        offsets = {
            line.split()[1]: i
            for i, line in enumerate(lines(data, file), 1)
            if re.match(r"^### [DO]\d\d /", line)
        }
        require(set(offsets) == set(anchors) == {i["id"] for i in table}, "性能报告定位异常")
        for src in table:
            k = src["id"]
            yield dict(
                id=k,
                document=file,
                line=offsets[k],
                title=src["title"],
                priority=src["priority"],
                evidence="沿用原文",
                topic="生命周期与缺陷" if k.startswith("D") else "优化实验",
                embedded=rec["entry"] + "#" + anchors[k],
            )
    elif mode == "enterprise-20261211":
        reviews = legacy_reviews(docs, data)
        for doc in docs[1:]:
            f = doc["path"]
            raw = lines(data, f)
            table = {}
            for line in raw:
                if re.match(r"^\| (?:F\d\d|R[23]-\d\d) \| P", line):
                    cells = [v.strip() for v in line.strip("|").split("|")]
                    table[cells[0]] = cells
            for i, line in enumerate(raw, 1):
                m = re.match(r"^### (F\d\d|R[23]-\d\d)：(.+)$", line)
                if not m:
                    continue
                k, title = m.groups()
                row = table.pop(k)
                first = k.startswith("F")
                yield dict(
                    id=k,
                    title=title,
                    document=f,
                    line=i,
                    priority=row[1],
                    evidence=row[2 if first else 3],
                    topic=doc["title"],
                    details={"原表摘要": row[3 if first else 2], "原表关联": row[4]},
                    historical=reviews.pop(k, None),
                )
            require(not table, f"{f} 缺少编号正文")
        require(not reviews, "复核意见缺少来源")
    elif mode == "webtoapp-20261211":
        f = docs[0]["path"]
        raw = lines(data, f)
        for i, line in enumerate(raw, 1):
            m = re.match(r"^### 7\.\d+ (P-\d\d)：(.+)$", line)
            if m:
                evidence = re.search(r"\*\*等级 ([A-Z +]+)", raw[i + 1])
                yield dict(
                    id=m[1],
                    title=m[2],
                    document=f,
                    line=i,
                    priority="未分级",
                    evidence=evidence[1].strip() if evidence else "沿用原文",
                    topic="网页打包与重构",
                )


def validate_simple(rec, files):
    """Tighten new legacy form imports without changing the historical reader."""
    import standard

    data = standard.decode(files["findings.json"])
    require(isinstance(data, list) and data, "findings.json 应至少包含一项")
    ids = set()
    for row in data:
        require(isinstance(row, dict) and isinstance(row.get("id"), str), "编号字段不完整")
        require(row["id"].casefold() not in ids, "编号重复")
        ids.add(row["id"].casefold())
    for row in data:
        require(row.get("document") in files and type(row.get("line")) is int, "文稿或行号无效")
        doc = lines(files, row["document"])
        pos = row["line"]
        require(1 <= pos <= len(doc), "原文行号无效")
        match = re.fullmatch(r"#{2,3}\s+([A-Za-z][A-Za-z0-9_-]{0,48})\s+·\s+(.+?)\s*", doc[pos - 1])
        require(
            match and match[1] == row["id"] and match[2] == row.get("title", "").strip(),
            "原文行号、编号或问题标题不一致",
        )
        require(
            isinstance(row.get("evidence"), str)
            and row["evidence"].strip()
            and isinstance(row.get("details"), dict)
            and row["details"]
            and all(isinstance(v, str) and v.strip() for v in row["details"].values()),
            "需要证据类型和非空详情",
        )


def extract(rec, files):
    by_name = {d["path"]: (d, reader_path(rec, i, d)) for i, d in enumerate(rec["documents"], 1)}
    text = {p: lines(files, p) for p in by_name if p.lower().endswith((".md", ".txt"))}
    out = {}
    for src in outline(rec, files):
        k = src["id"]
        require(isinstance(k, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,48}", k), f"无效编号 {k}")
        uid = rec["id"] + "/" + k
        require(uid not in out and src["document"] in text, f"编号重复或正文不存在 {uid}")
        name, pos = src["document"], src["line"]
        doc, page = by_name[name]
        require(
            type(pos) is int
            and 0 < pos <= len(text[name])
            and re.search(r"(?<![A-Za-z0-9_-])" + re.escape(k) + r"(?![A-Za-z0-9_-])", text[name][pos - 1]),
            f"编号与原文行号不对应 {uid}",
        )
        require(isinstance(src["title"], str) and src["title"].strip(), f"标题缺失 {uid}")
        row = dict(
            uid=uid,
            batch=rec["id"],
            date=doc.get("date", rec["date"]),
            title=src["title"],
            priority=src.get("priority", "未分级"),
            evidence=src.get("evidence", "沿用原文"),
            topic=src.get("topic", doc["title"]),
            baseline=doc.get("base", rec.get("baseline", "")),
            id=k,
            document=name,
            chapter=doc["title"],
            line=pos,
            url=page + f"#L{pos}",
            original=location(rec) + "/" + name,
            details=src.get("details", {}),
            locations=src.get("locations", []),
            status=STATUSES[0],
            changes=[],
        )
        require(
            re.fullmatch(r"未分级|致命|高|中|低|提示|P[0-3](?:–P[0-3])?", row["priority"]),
            f"未知优先级 {uid}",
        )
        require(
            isinstance(row["details"], dict) and all(isinstance(s, str) for s in row["details"].values()),
            f"无效详情 {uid}",
        )
        if "reviewData" in src:
            row.update(src["reviewData"])
        if src.get("embedded"):
            row["native"] = location(rec) + "/" + src["embedded"]
        if src.get("historical"):
            rev = src["historical"]
            row["historical"] = dict(rev, url=by_name[rev["document"]][1] + f"#L{rev['line']}")
        out[uid] = row
    require(rec["expected"] == len(out), f"{rec['id']} 预期 {rec['expected']} 项，实际 {len(out)} 项")
    return out


def collect(library, history):
    require(
        isinstance(history, dict)
        and set(history) == {"schema", "events"}
        and history["schema"] == 1
        and isinstance(history["events"], list),
        "跟踪记录结构不正确",
    )
    all_rows = {}
    for key in sorted(library, reverse=True):
        all_rows.update(extract(*library[key]))
    for index, ev in enumerate(history["events"], 1):
        require(
            isinstance(ev, dict)
            and set(ev) == {"uid", "at", "from", "to", "note", "proof", "commit", "task"}
            and all(isinstance(x, str) for x in ev.values()),
            f"第 {index} 个状态事件字段无效",
        )
        uid = ev["uid"]
        require(uid in all_rows, f"跟踪记录引用了不存在的编号 {uid}")
        row = all_rows[uid]
        require(
            row["status"] == ev["from"] and ev["to"] in STATUSES and ev["note"].strip(),
            f"{uid} 前置状态不符、目标状态无效或缺少说明",
        )
        stamp = datetime.fromisoformat(ev["at"])
        require(
            stamp.utcoffset() is not None
            and (not row["changes"] or stamp >= datetime.fromisoformat(row["changes"][-1]["at"])),
            f"{uid} 时间缺少时区或顺序错误",
        )
        require(not ev["commit"] or re.fullmatch(r"[0-9a-f]{7,40}", ev["commit"]), f"{uid} 非法修复提交")
        if ev["to"] in ("已验证解决", "已修复待验证", "已失效"):
            require(ev["proof"].strip(), f"{uid} 需要可复核依据")
        row["status"] = ev["to"]
        row["changes"].append(ev)
    return all_rows


def csv_export(items):
    s = io.StringIO(newline="")
    writer = csv.writer(s, lineterminator="\r\n")
    writer.writerow(
        "资料库编号,原始编号,日期,分类,原优先级,原证据,当前复核状态,原报告,题名,历史复核,最近说明,依据,修复提交,任务,正文路径,原文行,阅读定位,代码基线,代码位置,原文末行,来源工具,严重度,证据把握,定位结果,源码与行号,引用符号,复核记录,关联项,原文SHA256".split(
            ","
        )
    )

    def safe(v):
        return "'" + v if isinstance(v, str) and v.lstrip()[:1] in ("=", "@", "-", "+") else v

    for r in items.values():
        last = r["changes"][-1] if r["changes"] else {}
        writer.writerow(
            [
                safe(c)
                for c in [
                    r["uid"],
                    r["id"],
                    r["date"],
                    r["topic"],
                    r["priority"],
                    r["evidence"],
                    r["status"],
                    r["chapter"],
                    r["title"],
                    r.get("historical", {}).get("assessment", ""),
                    last.get("note", ""),
                    last.get("proof", ""),
                    last.get("commit", ""),
                    last.get("task", ""),
                    r["original"],
                    r["line"],
                    r["url"],
                    r["baseline"],
                    " | ".join(r["locations"]),
                    r.get("endLine"),
                    r.get("agent"),
                    r.get("severity"),
                    r.get("confidence"),
                    " | ".join(r.get("flags", [])),
                    " | ".join(
                        (
                            c.get("repository", "Kiyori")
                            + "/"
                            + c.get("nowPath", c["path"])
                            + ":"
                            + str(c.get("start", c["lo"]))
                            + "-"
                            + str(c.get("end", c["hi"]))
                            + " ("
                            + c["status"]
                            + ")"
                        )
                        for c in r.get("code", [])
                    ),
                    " | ".join(
                        sorted(
                            {
                                c.get("symbol") or c.get("nearby")
                                for c in r.get("code", [])
                                if c.get("symbol") or c.get("nearby")
                            }
                        )
                    ),
                    len(r.get("reviews", [])),
                    " | ".join(a["other"] for a in r.get("relations", [])),
                    r.get("originalSha256"),
                ]
            ]
        )
    return s.getvalue().encode("utf-8-sig")
