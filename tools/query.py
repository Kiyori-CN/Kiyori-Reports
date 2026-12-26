"""Versioned, read-only queries. Resolve content exclusively from the verified library."""

from __future__ import annotations

import json
from pathlib import Path
from collections import defaultdict
from archive_store import confined, digest, read_json, require, unlinked, validate_meta, location
from indexing import fold, LOOKUP
from standard import token, decode
import locations

ISSUES = "_tracking/issues.json"
MANIFEST = "_views/generated.json"
CATALOG = "catalog.json"


def window(items, offset, limit):
    part = items[offset : offset + limit]
    more = offset + len(part)
    return dict(total=len(items), offset=offset, nextOffset=more if more < len(items) else None, items=part)


def summary(row):
    return {
        k: row[k]
        for k in (
            "uid",
            "title",
            "date",
            "topic",
            "priority",
            "status",
            "evidence",
            "confidence",
            "severity",
            "flags",
            "agent",
            "url",
        )
    }


def report_summary(b):
    return {
        k: b[k] for k in ("id", "title", "category", "date", "kind", "summary", "tags", "entry", "expected")
    }


def signature(p):
    try:
        st = p.stat()
        return (st.st_size, st.st_mtime_ns, st.st_ino)
    except FileNotFoundError:
        return None


def contains(text, words):
    return all(word in text for word in words)


def locate_excerpt(text, terms):
    if not terms:
        return text[:200]
    val = fold(text)
    at = min((val.index(term) for term in terms if term in val), default=0)
    return text[max(0, at - 64) : at + 145]


class Catalog:
    """The publish manifest is the last file replaced by a completed write.

    Readers reuse checked data in one process. Reads abort on a concurrent publish, a
    modified derived file, or an interrupted event write. Nothing is persisted here.
    """

    def __init__(self, root):
        self.root = Path(root).absolute()
        self.lock = confined(root, "work/library.lock")
        self.guard = {}
        self.files = {}
        self.texts = {}
        self.doc_words = {}
        self.corpus = {}
        self.stamp = confined(root, MANIFEST)
        self.revision = signature(self.stamp)
        require(self.revision, "请先生成索引")
        self.manifest = read_json(self.stamp)
        self.verify_current()
        self.receipts = {}
        directory = confined(root, "_catalog")
        self.guard[directory] = signature(directory)
        for p in directory.glob("*.json"):
            unlinked(p)
            self.guard[p] = signature(p)
            rec = read_json(p)
            validate_meta(rec)
            require(rec["id"] == p.stem, "登记清单的批次键不匹配")
            self.receipts[rec["id"]] = rec
        self.catalog = self.derived(CATALOG)
        self.batches = {b["id"]: b for b in self.catalog["batches"]}
        self.issues = self.derived(ISSUES)
        self.rows = {r["uid"]: r for r in self.issues["items"]}
        self.lookup = self.derived(LOOKUP)
        self.index = self.lookup["index"]
        source = {"batches": token(self.receipts)}
        self.snapshot = None
        for name, rel, initial in [
            ("snapshot", locations.SNAPSHOT, None),
            ("events", "_tracking/events.json", None),
            ("reviews", "_tracking/review-log.json", {"schema": 1, "entries": []}),
        ]:
            p = confined(root, rel)
            self.guard[p] = signature(p)
            item = read_json(p) if p.exists() else initial
            source[name] = token(item)
            if name == "snapshot":
                self.snapshot = item
        require(
            source == self.manifest.get("inputs") and set(self.batches) == set(self.receipts),
            "登记或跟踪记录有更新，请运行 library.py check 并核对生成内容",
        )
        self.verify_current()

    def current(self):
        if self.lock.exists() or signature(self.stamp) != self.revision:
            return False
        return all(signature(p) == v for p, v in self.guard.items())

    def verify_current(self):
        require(self.current(), "索引写入中或已有变化，请稍后重读")

    def derived(self, rel):
        p = confined(self.root, rel)
        self.guard[p] = signature(p)
        raw = p.read_bytes()
        require(digest(raw) == self.manifest["files"].get(rel), "索引内容有变化，请先运行 library.py check")
        return json.loads(raw)

    def payload(self, batch, name):
        rec = self.receipts[batch]
        require(name in rec["files"], "批次不存在该文件")
        key = batch, name
        if key not in self.files:
            p = confined(self.root, location(rec) + "/" + name)
            self.guard[p] = signature(p)
            info = rec["files"][name]
            require(p.stat().st_size == info["bytes"], "原件长度有变化")
            data = p.read_bytes()
            require(digest(data) == info, "原件校验失败，暂停读取")
            self.files[key] = data
        return self.files[key]

    def lines(self, batch, name):
        key = batch, name
        if key not in self.texts:
            require(name.lower().endswith((".md", ".txt")), "只支持阅读已登记的文本正文")
            self.texts[key] = self.payload(batch, name).decode("utf-8-sig").splitlines()
        return self.texts[key]

    def pick(self, uid):
        if uid in self.rows:
            return self.rows[uid]
        keys = [key for key, r in self.rows.items() if fold(r["id"]) == fold(uid) or fold(key) == fold(uid)]
        require(keys, "没有找到这个编号，请先检索")
        require(len(keys) == 1, "短编号有多条记录，请指定完整编号。候选包括 " + "、".join(keys[:15]))
        return self.rows[keys[0]]

    def excerpt(self, row):
        start, end = row["line"], row["endLine"]
        text = self.lines(row["batch"], row["document"])
        return "\n".join(text[start - 1 : end])

    def details(self, uid, excerpt=3200):
        row = self.pick(uid)
        text = self.excerpt(row)
        result = {
            "record": row,
            "excerpt": text[:excerpt],
            "truncated": len(text) > excerpt,
            "snapshot": self.lookup["source"],
            "batch": report_summary(self.batches[row["batch"]]),
        }
        if row["format"] == "review-v1":
            data = decode(self.payload(row["batch"], "report.json"))
            result["finding"] = next(f for f in data["findings"] if f["id"] == row["id"])
        return result

    def lineage(self, uid):
        row = self.pick(uid)
        return dict(
            uid=row["uid"],
            status=row["status"],
            revision=row["revision"],
            historical=row.get("historical"),
            changes=row["changes"],
            log=row["auditLog"],
        )

    def related(self, uid):
        row = self.pick(uid)
        known = {row["uid"], *[rel["other"] for rel in row["relations"]]}
        matches = defaultdict(set)
        for c in row["code"]:
            prefix = c["repository"] + "/" if "repository" in c else ""
            for path in {prefix + c["path"], prefix + c.get("nowPath", c["path"])}:
                for key in self.index["file"].get(path, []):
                    if key not in known:
                        matches[key].add(path)
        return dict(
            uid=row["uid"],
            relations=[dict(d, title=self.rows[d["other"]]["title"]) for d in row["relations"]],
            suggestions=[dict(d, title=self.rows[d["uid"]]["title"]) for d in row["suggested"]],
            sharedFiles=[
                dict(uid=k, title=self.rows[k]["title"], paths=sorted(matches[k]))
                for k in sorted(matches, key=lambda u: (-len(matches[u]), u))[:25]
            ],
            totalShared=len(matches),
            note="候选按文本和位置重合排序，不能据此认定重复或共同根因。",
        )

    def references(self, uid, repo=None):
        row = self.pick(uid)
        rec = self.receipts[row["batch"]]
        files = {row["document"]: self.payload(row["batch"], row["document"])}
        refs = locations.refs_for(rec, files, row)
        if repo is not None:
            data = locations.snapshot_of(repo, {row["uid"]: refs})
        else:
            data = self.snapshot or {"observedAt": None, "repositories": {}, "rows": {}}
        saved = data["rows"].get(row["uid"])
        matches = saved and saved["fingerprint"] == token(refs)
        values = saved["locations"] if matches else [locations.unable("尚未采集或位置已变化")] * len(refs)
        require(len(refs) == len(values), "定位缓存与原文不一致")
        return dict(
            uid=row["uid"],
            live=repo is not None,
            observedAt=data["observedAt"],
            repositories=data["repositories"],
            locations=[{"reported": ref, "checked": hit} for ref, hit in zip(refs, values)],
            note="匹配只核对原片段，不能判断问题是否成立。邻近声明来自文本匹配。",
        )

    def issue_corpus(self, r):
        uid = r["uid"]
        if uid not in self.corpus:
            self.corpus[uid] = fold(json.dumps(r, ensure_ascii=False) + " " + self.excerpt(r))
        return self.corpus[uid]

    @staticmethod
    def matching_ranges(row, filters, line, basis):
        def matches(path, lo, hi):
            if not lo or line is not None and not lo <= line <= hi:
                return False
            return not filters.get("file") or fold(filters["file"].replace("\\", "/")) in fold(path)

        result = []
        for c in row["code"]:
            if filters.get("symbol") and not any(
                fold(filters["symbol"]) in fold(c.get(k, "")) for k in ("symbol", "nearby")
            ):
                continue
            if filters.get("flags") and c["status"] != filters["flags"]:
                continue
            prefix = c["repository"] + "/" if c.get("repository") else ""
            old = basis != "snapshot" and matches(prefix + c["path"], c["lo"], c["hi"])
            now = basis != "reported" and matches(
                prefix + c.get("nowPath", c["path"]), c.get("start"), c.get("end")
            )
            if old or now:
                result.append(dict(c, matched="both" if old and now else "reported" if old else "snapshot"))
        return result

    def search(self, q="", offset=0, limit=20, line=None, basis="either", **filters):
        require(line is None or filters.get("file"), "按行检索时需要同时指定文件")
        require(
            basis == "either" or filters.get("file") or filters.get("symbol"), "限定定位基线时需要文件或符号"
        )
        terms = fold(q).split()
        keys = self.rows.keys()
        for key, value in filters.items():
            if not value:
                continue
            if key == "file":
                value = value.replace("\\", "/")
            hits = set()
            for label, group in self.index.get(key, {}).items():
                if (key in ("topic", "file", "symbol", "agent") and fold(value) in fold(label)) or fold(
                    value
                ) == fold(label):
                    hits.update(group)
            keys = keys & hits
        result = []
        for uid, row in self.rows.items():
            if uid not in keys:
                continue
            if terms and not contains(self.issue_corpus(row), terms):
                continue
            info = summary(row)
            if filters.get("file") or filters.get("symbol"):
                matched = self.matching_ranges(row, filters, line, basis)
                if not matched:
                    continue
                info.update(matchedLocations=matched[:8], rangeCount=len(matched))
            result.append(info)
        if terms:
            priority = fold(q).strip()
            result.sort(
                key=lambda r: (
                    fold(r["uid"]) != priority,
                    not fold(r["uid"]).endswith("/" + priority),
                    not contains(fold(r["title"]), terms),
                )
            )
        return window(result, offset, limit)

    def reports(self, q="", category=None, kind=None, profile=None, offset=0, limit=20):
        terms = fold(q).split()
        hits = []
        for b in self.batches.values():
            batch = b["id"]
            if category and b["category"] != category or kind and b["kind"] != kind:
                continue
            if profile:
                if not b.get("report"):
                    continue
                data = decode(self.payload(batch, "report.json"))
                if data["profile"] != profile:
                    continue
            base = fold(" ".join([b["title"], b["id"], b["summary"], b["kind"], b["note"], *b["tags"]]))
            info = report_summary(b)
            docs = []
            if terms and not contains(base, terms):
                for d in b["documents"]:
                    name = d["path"]
                    if not name.lower().endswith((".md", ".txt")):
                        continue
                    key = (batch, name)
                    if key not in self.doc_words:
                        self.doc_words[key] = fold("\n".join(self.lines(*key)))
                    if contains(base + " " + fold(d["title"]) + " " + self.doc_words[key], terms):
                        lines = self.lines(*key)
                        focus = next((i for i, s in enumerate(lines) if contains(fold(s), terms)), None)
                        if focus is None:
                            focus = next(
                                (i for i, s in enumerate(lines) if any(t in fold(s) for t in terms)), 0
                            )
                        docs.append(
                            dict(
                                document=name,
                                line=focus + 1,
                                excerpt=locate_excerpt(lines[focus] if lines else "", terms),
                                url=d["page"] + f"#L{focus + 1}",
                            )
                        )
                if not docs:
                    continue
            info["matches"] = docs[:4]
            hits.append(info)
        return window(hits, offset, limit)

    def report(self, batch, document=None, start=1, lines=60):
        require(batch in self.batches, "没有找到这个批次")
        b = self.batches[batch]
        if not document:
            return dict(report=b, issues=[row["uid"] for row in self.rows.values() if row["batch"] == batch])
        d = next((d for d in b["documents"] if d["path"] == document), None)
        require(d, "文档必须是该批次登记的正文文件名")
        text = self.lines(batch, document)
        require(1 <= start <= len(text), "起始行超出原文范围")
        last = min(start + lines - 1, len(text))
        body = "\n".join(text[start - 1 : last])
        return dict(
            batch=batch,
            document=document,
            original=d["original"],
            sha256=self.receipts[batch]["files"][document]["sha256"],
            url=d["page"] + f"#L{start}",
            start=start,
            end=last,
            totalLines=len(text),
            text=body[:32000],
            truncated=len(body) > 32000,
            nextLine=last + 1 if last < len(text) else None,
        )
