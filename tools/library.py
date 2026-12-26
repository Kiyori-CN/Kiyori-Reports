"""Offline CLI for an adjacent Kiyori report library. Run with python -B tools/library.py."""

from __future__ import annotations
from contextlib import contextmanager
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import sys
import tempfile
import zipfile
from archive_store import (
    ROOT,
    STATUSES,
    add_batch,
    confined,
    digest,
    input_files,
    json_bytes,
    location,
    read_catalog,
    read_json,
    require,
)
from findings import collect
from publish import generate, verify_links

FOOTPRINT = "_views/generated.json"
LEDGER = "_tracking/events.json"


def write_bytes(root, name, blob, old):
    dest = confined(root, name)
    dest.parent.mkdir(exist_ok=True, parents=True)

    # Replace only known generated content or the exact ledger version we just checked.
    def unchanged():
        return dest.read_bytes() == old if old is not None else not dest.exists()

    require(unchanged(), f"文件在生成中变化 {name}")
    if old == blob:
        return
    with tempfile.NamedTemporaryFile(dir=dest.parent, prefix="write-", suffix=".tmp", delete=False) as tmp:
        tmp.write(blob)
        tmp.flush()
        os.fsync(tmp.fileno())
    temp = Path(tmp.name)
    try:
        require(unchanged(), f"文件在写入前变化 {name}")
        if old is None:
            temp.rename(dest)
        else:
            temp.replace(dest)
    finally:
        if temp.exists():
            temp.unlink()


def plan(root, lib, events, *, log=None, staged=None, snapshot=None):
    outputs, stats, batches, rows = generate(root, lib, events, log=log, staged=staged, snapshot=snapshot)
    stats["checkedLinks"] = verify_links(root, outputs, batches, rows, lib)
    path = confined(root, FOOTPRINT)
    recorded = read_json(path)["files"] if path.exists() else {}
    current = {k: digest(v) for k, v in sorted(outputs.items())}
    from standard import token
    from locations import SNAPSHOT
    from curation import admission

    snapfile = confined(root, SNAPSHOT)
    observed = snapshot if snapshot is not None else read_json(snapfile) if snapfile.is_file() else None
    inputs = {
        "batches": token({key: rec for key, (rec, _) in lib.items()}),
        "events": token(events),
        "reviews": token(admission(root, log)),
        "snapshot": token(observed),
    }
    require(not set(recorded) - set(current), "已有生成文件不再被引用，请先核对清单变更")
    # Save a single write-set after validating every destination. An interrupted rebuild can be run again.
    updates = {}
    for name, blob in {
        **outputs,
        FOOTPRINT: json_bytes(dict(schema=1, files=current, inputs=inputs)),
    }.items():
        p = confined(root, name)
        old = p.read_bytes() if p.exists() else None
        if old == blob:
            continue
        if name != FOOTPRINT and old is not None:
            require(recorded.get(name) == digest(old), f"保护未登记或已手改的文件 {name}，请先保留副本并核对")
        updates[name] = (old, blob)
    return updates, stats


def apply_updates(root, updates):
    for name, (before, after) in updates.items():
        write_bytes(root, name, after, before)


@contextmanager
def locked(root):
    lock = confined(root, "work/library.lock")
    lock.parent.mkdir(exist_ok=True)
    try:
        handle = lock.open("x", encoding="ascii")
    except FileExistsError:
        raise ValueError("资料库正在写入，请稍后再试。遗留锁处理见维护说明") from None
    with handle:
        handle.write(str(os.getpid()))
    try:
        yield
    finally:
        if lock.exists() and lock.read_text(encoding="ascii") == str(os.getpid()):
            lock.unlink()


def materialize(root, lib, events, check=False):
    updates, stats = plan(root, lib, events)
    if check:
        from curation import inspect_store

        stats.update(inspect_store(root, lib))
        require(not updates, "生成内容缺失或过期，请运行 build。涉及 " + ", ".join(list(updates)[:6]))
    else:
        apply_updates(root, updates)
    return dict(stats, written=len(updates))


def intake(root, lib, events, spec, source, dry_run):
    rec, files = input_files(spec, source)
    key = rec["id"]
    require(key not in lib and not confined(root, location(rec)).exists(), f"批次编号或目标目录已存在 {key}")
    require(all(other in lib for other in rec.get("links", [])), f"关联批次缺失 {key}")
    simulated = dict(rec, files={n: digest(f) for n, f in files.items()})
    projected = dict(lib)
    projected[key] = (simulated, files)
    # Even dry runs validate all proposed pages and hashes. Original files have not yet been published.
    if rec["parser"] == "simple-v1":
        from findings import validate_simple

        validate_simple(rec, files)
    updates, _ = plan(root, projected, events)
    if dry_run:
        return dict(dryRun=True, batch=key, files=len(files), destination=location(rec))
    add_batch(root, rec, files)
    return materialize(root, read_catalog(root), events)


def record(root, lib, args, events, raw):
    from standard import check_text

    check_text([args.note, args.proof, args.task, args.commit])
    rows = collect(lib, events)
    require(args.uid in rows, "请填写包含批次的完整编号")
    require(rows[args.uid]["status"] == args.previous, "前置状态不符，请先读取当前状态")
    require(args.previous != args.to, "状态没有变化，新增观察请使用独立复核")
    event = dict(
        uid=args.uid,
        at=datetime.now().astimezone().isoformat(timespec="seconds"),
        note=args.note,
        proof=args.proof,
        commit=args.commit,
        task=args.task,
        to=args.to,
    )
    event["from"] = args.previous
    new = dict(schema=1, events=events["events"] + [event])
    changes, stats = plan(root, lib, new)
    if args.dry_run:
        return dict(dryRun=True, event=event)
    write_bytes(root, LEDGER, json_bytes(new), raw)
    apply_updates(root, changes)
    return dict(stats, written=len(changes))


def search(lib, events, q):
    parts = q.casefold().split()
    require(parts, "请输入关键词")
    hits = []
    for uid, r in collect(lib, events).items():
        corpus = json.dumps(r, ensure_ascii=False).casefold()
        if all(s in corpus for s in parts):
            hits.append(f"{uid} · {r['title']} · {r['status']} · {r['url']}")
    for rec, files in lib.values():
        for doc in rec["documents"]:
            if doc["path"].lower().endswith((".md", ".txt")):
                text = (
                    rec["title"] + " " + doc["title"] + " " + files[doc["path"]].decode("utf-8-sig")
                ).casefold()
                if all(term in text for term in parts):
                    hits.append(f"{rec['id']} · {doc['title']} · {location(rec)}/{doc['path']}")
    print("\n".join(hits) if hits else "没有匹配的记录")


def command_line():
    ap = argparse.ArgumentParser(description="Kiyori 报告库维护")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="只读校验原件、索引和链接")
    sub.add_parser("build", help="根据原件、清单与跟踪记录更新静态文件")
    sub.add_parser("search", help="查找审查编号、标题与正文").add_argument("query")
    add = sub.add_parser("import", help="校验并复制一个新批次")
    add.add_argument("--spec", type=Path, required=True)
    add.add_argument("--source", type=Path, required=True)
    add.add_argument("--dry-run", action="store_true")
    update = sub.add_parser("track", help="按完整编号追加一条复核记录")
    update.add_argument("uid")
    update.add_argument("--from", dest="previous", choices=STATUSES, required=True)
    update.add_argument("--to", choices=STATUSES, required=True)
    update.add_argument("--note", required=True)
    for k in ("proof", "task", "commit"):
        update.add_argument("--" + k, default="")
    update.add_argument("--dry-run", action="store_true")
    return ap.parse_args()


def run(root, args):
    path = confined(root, LEDGER)
    raw = path.read_bytes()
    events = read_json(path)
    require(path.read_bytes() == raw, "事件记录已变化，请重读")
    lib = read_catalog(root)
    if args.command in ("build", "check"):
        return materialize(root, lib, events, check=args.command == "check")
    if args.command == "search":
        return search(lib, events, args.query)
    if args.command == "import":
        return intake(root, lib, events, args.spec, args.source, args.dry_run)
    return record(root, lib, args, events, raw)


def main():
    args = command_line()
    writing = args.command in ("build", "track", "import") and not getattr(args, "dry_run", False)
    if writing:
        with locked(ROOT):
            result = run(ROOT, args)
    else:
        result = run(ROOT, args)
    if result is not None:
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, TypeError, zipfile.BadZipFile) as error:
        sys.exit(f"无法完成操作 · {error}")
