"""Read-only archive consistency checks, maintenance metrics and optional source freshness comparison."""

from __future__ import annotations
import argparse
from collections import Counter
from math import ceil
import json
from pathlib import Path
import re
from statistics import median
import sys
from time import perf_counter

from archive_store import ROOT, confined, read_catalog, read_json, require
from service import Service, TOOLS, describe
from query import Catalog
from standard import PROFILES, parse_report, parse, Review
from indexing import code_parts
import curation, forms, locations


def check_examples(root):
    from service import EvidenceInput

    count = 0
    for key in PROFILES:
        data = read_json(confined(root, "_templates/" + key + "/report.json"))
        require(
            data == forms.template(key) and parse_report(data, example=True).example, "模板与当前字段不一致"
        )
        count += 1
    for path, model in [
        ("_specs/report-standard.md", None),
        ("_specs/review-standard.md", Review),
        ("_specs/evidence-standard.md", EvidenceInput),
    ]:
        body = confined(root, path).read_text(encoding="utf8")
        fixtures = re.findall(r"~~~json\n(.*?)\n~~~", body, re.S)
        require(fixtures, "缺少必要的文档示例")
        for raw in fixtures:
            if model is None:
                parse_report(raw, example=True)
            else:
                parse(model, json.loads(raw))
            count += 1
    for name, raw in forms.schemas():
        require(confined(root, name).read_bytes() == raw, "模式定义过期")
    tools = read_json(confined(root, "_specs/tools-v1.json"))
    expected = [dict(describe(k, t), mode=t.mode, needsSource=t.needs_source) for k, t in TOOLS.items()]
    require(tools["tools"] == expected, "工具目录与实际权限不符")
    return count


def observe(catalog):
    current = Counter()
    files = set()
    symbols = set()
    issues = 0
    for uid, r in catalog.rows.items():
        info = catalog.receipts[r["batch"]]["files"][r["document"]]
        require(info["sha256"] == r["originalSha256"], "记录未绑定正确的原文摘要")
        require(r["id"] in catalog.excerpt(r).splitlines()[0], "原文起始行与编号不同")
        paths, names = code_parts(r["code"])
        for group, keys in (("file", paths), ("symbol", names)):
            for key in keys:
                require(uid in catalog.index[group][key], "反向索引不完整")
        files.update(paths)
        symbols.update(names)
        current.update(c["status"] for c in r["code"])
        issues += bool(r["code"])
        require(all(k["uid"] in catalog.rows and k["uid"] != uid for k in r["suggested"]), "存在未知候选")
        if catalog.snapshot and uid in catalog.snapshot["rows"]:
            result = catalog.references(uid)
            require(
                [x["checked"]["status"] for x in result["locations"]] == [x["status"] for x in r["code"]],
                "快照与记录定位不同",
            )
    source = catalog.lookup["source"]
    require(dict(current) == source["counts"] and issues == source["issues"], "定位汇总不一致")
    return dict(
        records=len(catalog.rows),
        issuesWithSource=issues,
        intervals=sum(current.values()),
        files=len(files),
        symbols=len(symbols),
        sameShortIDs=sum(len(v) > 1 for v in catalog.index.get("id", {}).values()),
        locations=dict(current),
    )


def benchmark(root):
    def sample(action, n):
        elapsed = []
        for _ in range(n):
            start = perf_counter()
            action()
            elapsed.append((perf_counter() - start) * 1000)
        return {
            "n": n,
            "medianMs": round(median(elapsed), 3),
            "p95Ms": round(sorted(elapsed)[ceil(0.95 * n) - 1], 3),
        }

    service = Service(root)

    def request(name, **kw):
        return lambda: service.call(name, kw)

    actions = {
        "file": request("issues.search", file="FunctionalPrompts.kt"),
        "id": request("issues.search", q="GROUP-07"),
        "multiTerm": request("issues.search", q="会话 取消", limit=12),
        "detail": request("issues.get", uid="20261218-full/GROUP-07"),
        "document": request("reports.search", q="FunctionalPrompts"),
    }
    results = {"loadIndex": sample(lambda: Catalog(root), 5)}
    for name, action in actions.items():
        action()
        results[name] = sample(action, 25)
    return results


def compare(root, repo):
    from findings import collect
    import library

    c = Catalog(root)
    before = c.snapshot or {"rows": {}, "repositories": {}}
    lib = read_catalog(root)
    records = collect(lib, read_json(confined(root, library.LEDGER)))
    after = locations.snapshot_of(repo, locations.all_refs(lib, records))
    changed = [uid for uid, row in after["rows"].items() if before["rows"].get(uid) != row]
    c.verify_current()
    return dict(
        observedAt=after["observedAt"],
        repositories=after["repositories"],
        sameBaselines=before["repositories"] == after["repositories"],
        changedCount=len(changed),
        changedIDs=changed,
    )


def main():
    ap = argparse.ArgumentParser(description="只读检查示例、索引、权限、位置及查询耗时")
    ap.add_argument("--benchmark", action="store_true")
    ap.add_argument("--compare", action="store_true", help="只读比较已保存快照与当前源码")
    ap.add_argument("--repo", type=Path, default=ROOT.parent / "Kiyori")
    opt = ap.parse_args()
    try:
        root = ROOT
        c = Catalog(root)
        info = dict(
            examples=check_examples(root),
            archive=observe(c),
            inbox=curation.inspect_store(root, read_catalog(root)),
            tools={mode: len(Service(root, mode=mode).tools) for mode in ("read", "submit", "maintain")},
            indexBytes=confined(root, "index.html").stat().st_size,
        )
        if opt.benchmark:
            info["performance"] = benchmark(root)
        if opt.compare:
            info["comparison"] = compare(root, opt.repo)
        c.verify_current()
        print(json.dumps(info, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        sys.exit("检查未通过 · " + str(exc))


if __name__ == "__main__":
    main()
