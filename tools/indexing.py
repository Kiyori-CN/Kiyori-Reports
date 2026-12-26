"""Deterministic offline indexes. Similarity never creates a relationship or changes a verdict."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations
import re
import unicodedata

from archive_store import require
from locations import attach, RESULT

LOOKUP = "_indexes/lookup.json"
UNKNOWN = "未记录"
MAX_NEIGHBORS = 4


def fold(text):
    return unicodedata.normalize("NFKC", text).casefold()


def title_key(text):
    return re.sub(r"[\W_]+", "", fold(text))


def title_terms(title):
    parts = set()
    for run in re.findall(r"[\u3400-\u9fff]+|[a-z0-9_]{2,}", fold(title)):
        if run[0].isascii():
            if len(run) >= 3:
                parts.add(run)
        else:
            parts.update(run[i : i + 2] for i in range(len(run) - 1))
    return parts


def code_parts(code):
    paths = set()
    symbols = set()
    for ref in code:
        prefix = "" if ref.get("repository", "Kiyori") == "Kiyori" else ref["repository"] + "/"
        paths.add(prefix + ref["path"])
        if ref.get("nowPath"):
            paths.add(prefix + ref["nowPath"])
        for key in ("symbol", "nearby"):
            if ref.get(key):
                symbols.add(ref[key])
    return paths, symbols


def feature(title, topic, code):
    paths, _ = code_parts(code)
    symbols = set()
    for c in code:
        for value in (c.get("symbol"), c.get("nearby")):
            if not value or value.lower() in {
                "main",
                "init",
                "run",
                "start",
                "stop",
                "tag",
                "companion",
                "create",
                "dispose",
            }:
                continue
            prefix = "" if c.get("repository", "Kiyori") == "Kiyori" else c["repository"] + "/"
            symbols.add((prefix + c.get("nowPath", c["path"]), value))
    return (title_key(title), title_terms(title), fold(topic), paths, symbols)


def similarity(a, b):
    title, terms, topic, files, symbols = a
    title2, terms2, topic2, files2, symbols2 = b
    if title and title == title2:
        return {"score": 100, "reasons": ["标题一致"]}
    union = terms | terms2
    overlap = len(terms & terms2) / len(union) if union else 0
    score = round(65 * overlap)
    reasons = []
    if overlap >= 0.2:
        reasons.append("标题用词接近")
    common = sorted(files & files2)
    if common:
        score += 30 + min(12, 6 * (len(common) - 1))
        shared = sorted(symbols & symbols2)
        reasons.append("同一文件 " + (shared[0][0] if shared else common[0]).split("/")[-1])
        if shared:
            score += 25
            reasons.append("相同或邻近声明 " + shared[0][1])
    if topic == topic2:
        score += 5
        reasons.append("同一主题")
    if not (overlap >= 0.42 or (common and (overlap >= 0.16 or symbols & symbols2 or len(common) >= 3))):
        return None
    return {"score": min(99, score), "reasons": reasons}


def suggest(rows):
    props = {}
    buckets = defaultdict(list)
    matches = defaultdict(list)
    for uid, row in rows.items():
        attrs = feature(row["title"], row["topic"], row["code"])
        props[uid] = attrs
        key, terms, topic, files, symbols = attrs
        if key:
            buckets["title", key].append(uid)
        for val in terms:
            buckets["term", val].append(uid)
        for val in files:
            buckets["file", val].append(uid)
        for val in symbols:
            buckets["symbol", val].append(uid)
    # Drop high-frequency cues before enumerating pairs. They would produce quadratic noise.
    pairs = set()
    for (kind, _), pool in buckets.items():
        if len(pool) <= (120 if kind != "term" else 50):
            pairs.update(combinations(pool, 2))
    for left, right in pairs:
        score = similarity(props[left], props[right])
        if score:
            matches[left].append(dict(uid=right, **score))
            matches[right].append(dict(uid=left, **score))
    for uid, row in rows.items():
        linked = {r["other"] for r in row["relations"]}
        row["suggested"] = [
            r for r in sorted(matches[uid], key=lambda x: (-x["score"], x["uid"])) if r["uid"] not in linked
        ][:MAX_NEIGHBORS]


def find_candidates(finding, rows):
    code = [dict(repository=v.repository, path=v.path, symbol=v.symbol) for v in finding.locations]
    a = feature(finding.title, finding.module, code)
    ranked = []
    for uid, row in rows.items():
        b = feature(row["title"], row["topic"], row.get("code", []))
        score = similarity(a, b)
        if score:
            ranked.append({"uid": uid, **score})
    return sorted(ranked, key=lambda r: (-r["score"], r["uid"]))[:MAX_NEIGHBORS]


def boundaries(lib, rows):
    sections = defaultdict(list)
    for row in rows.values():
        sections[row["batch"], row["document"]].append(row)
    for (batch, name), group in sections.items():
        rec, files = lib[batch]
        lines = files[name].decode("utf-8-sig").splitlines()
        positions = sorted({r["line"] for r in group} | {len(lines) + 1})
        ends = dict(zip(positions, positions[1:]))
        for r in group:
            at = r["line"]
            start = re.match(r"^(#{1,6})\s", lines[at - 1])
            cutoff = len(start[1]) if start else 2
            # A table finding spans one physical line. Subsequent paragraphs belong to the report.
            end = at if rec["parser"] == "full-audit-20261226" else ends[at] - 1
            fence = None
            for index in range(at, end):
                s = lines[index]
                if m := re.match(r"^ {0,3}(\x60{3,}|~{3,})", s):
                    if fence and m[1].startswith(fence):
                        fence = None
                    elif not fence:
                        fence = m[1]
                if fence:
                    continue
                h = re.match(r"^(#{1,6})\s", s)
                if h and len(h[1]) <= cutoff:
                    end = index
                    break
            while end > at and not lines[end - 1].strip():
                end -= 1
            require(at <= end <= len(lines), "原文分段失败")
            r["endLine"] = end
            r["originalSha256"] = rec["files"][name]["sha256"]


def enrich(root, lib, rows, snapshot=None):
    source = attach(root, lib, rows, snapshot)
    boundaries(lib, rows)
    inverted = defaultdict(lambda: defaultdict(list))

    def add(group, key, uid):
        inverted[group][key].append(uid)

    for uid, r in rows.items():
        rec = lib[r["batch"]][0]
        r["category"] = rec["category"]
        r["format"] = rec["parser"]
        # Keep authorship separate from an archive's delivery channel.
        r["agent"] = r.get("author", {}).get("client") or (
            "Codex"
            if rec["parser"] in ("product-v1", "performance-20261211") and rec["source"].startswith("Codex/")
            else UNKNOWN
        )
        r.setdefault("severity", "unknown")
        r.setdefault("confidence", "unknown")
        r.setdefault("kind", "unknown")
        r.setdefault("effort", "unknown")
        r.setdefault("regressionRisk", "unknown")
        r.setdefault("methods", [])
        r.setdefault("audience", [])
        r["flags"] = sorted({c["status"] for c in r["code"]}) or ["none"]
        paths, symbols = code_parts(r["code"])
        for path in sorted(paths):
            add("file", path, uid)
        for symbol in sorted(symbols):
            add("symbol", symbol, uid)
        for key in (
            "id",
            "category",
            "topic",
            "priority",
            "severity",
            "status",
            "agent",
            "confidence",
            "kind",
            "evidence",
            "batch",
            "effort",
            "regressionRisk",
        ):
            add(key, r[key], uid)
        for key in ("flags", "methods", "audience"):
            for value in r[key]:
                add(key, value, uid)
    suggest(rows)
    return dict(
        schema=1,
        source=source,
        locationLabels={**RESULT, "none": "仅原文"},
        index={group: dict(sorted(values.items())) for group, values in sorted(inverted.items())},
    )
