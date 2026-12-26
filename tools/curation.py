"""Pending submissions, review log and explicit approvals. No callable input or arbitrary file reads."""

from __future__ import annotations
from datetime import datetime
import re
from typing import Literal

from archive_store import (
    add_batch,
    confined,
    digest,
    json_bytes,
    location,
    read_json,
    require,
    validate_payload,
    KEY,
)
from standard import (
    Review,
    Record,
    Evidence,
    UID,
    Hash,
    Label,
    Text,
    Author,
    Relation,
    ZONE,
    MAX_BYTES,
    parse,
    parse_date,
    parse_report,
    token,
    check_text,
    decode,
    canonical,
)
from forms import package
from findings import collect

LOG = "_tracking/review-log.json"
EMPTY = {"schema": 1, "entries": []}


def timestamp():
    return datetime.now(ZONE).isoformat(timespec="microseconds")


class Linked(Relation):
    uid: UID
    reviewer: Author


class Supplement(Record):
    uid: UID
    reviewer: Author
    evidence: Evidence
    caption: Label
    file: str | None = None
    sha256: Hash | None = None
    role: Literal["before", "after", "observation", "validation"] = "observation"


class Correction(Record):
    uid: UID
    eventId: Hash
    reason: Text
    reviewer: Author


TYPES = {"review": Review, "relation": Linked, "evidence": Supplement, "withdraw": Correction}


def safe_input(path, limit=MAX_BYTES):
    from archive_store import unlinked

    unlinked(path)
    require(path.is_file() and path.stat().st_size <= limit, "文件不存在或超过大小上限")
    with path.open("rb") as f:
        data = f.read(limit + 1)
    require(len(data) <= limit, "内容过大")
    return data


def admission(root, events=None):
    p = confined(root, LOG)
    if events is None:
        events = read_json(p) if p.is_file() else EMPTY
    require(
        isinstance(events, dict)
        and set(events) == {"schema", "entries"}
        and events["schema"] == 1
        and isinstance(events["entries"], list),
        "复核历史格式错误",
    )
    return events


def merge(root, rows, log=None, staged=None):
    data = admission(root, log)
    records = {}
    withdrawn = set()
    for item in data["entries"]:
        require(
            isinstance(item, dict)
            and set(item) == {"kind", "at", "id", "data", "previous"}
            and item["kind"] in TYPES,
            "复核事件格式有误",
        )
        kind = item["kind"]
        event_id = item["id"]
        parse_date(item["at"])
        require(item["previous"] == (next(reversed(records)) if records else None), "复核事件顺序断开")
        require(
            event_id == token({k: v for k, v in item.items() if k != "id"}) and event_id not in records,
            "复核记录摘要不符或重复",
        )
        value = parse(TYPES[kind], item["data"])
        require(value.uid in rows, "复核引用的问题不存在")
        if kind == "withdraw":
            ref = value.eventId
            require(
                ref in records
                and ref not in withdrawn
                and records[ref]["kind"] != "withdraw"
                and records[ref]["data"]["uid"] == value.uid,
                "撤回事件与当前记录不匹配",
            )
            withdrawn.add(ref)
        if kind == "evidence":
            require(bool(value.file) == bool(value.sha256), "附件与摘要不配套")
            if value.file:
                require(
                    re.fullmatch(r"_evidence/[0-9a-f]{64}\.(png|jpg|webp|txt|json)", value.file)
                    and value.file.split("/")[1].split(".")[0] == value.sha256,
                    "证据路径需要与内容一致",
                )
                file = confined(root, value.file)
                raw = staged[value.file] if staged and value.file in staged else safe_input(file, 10_000_000)
                require(digest(raw)["sha256"] == value.sha256, "附件摘要不符")
        records[event_id] = item
    for row in rows.values():
        row.update(reviews=[], relations=[], evidenceFiles=[], auditLog=[])
    edges = {}

    def relate(uid, edge, entry=None):
        target = edge["target"]
        require(target in rows and uid != target, "不能关联自身或未知编号")
        key = (uid, target, edge["type"])
        require(key not in edges, "重复的关联，请先撤回需要更正的记录")
        details = dict(type=edge["type"], reason=edge["reason"], source=uid, target=target)
        if entry:
            details["eventId"] = entry
        edges[key] = details
        for current, other in [(uid, target), (target, uid)]:
            rows[current]["relations"].append(dict(details, other=other))

    for uid, row in rows.items():
        for edge in row.get("links", []):
            relate(uid, edge)
    for eid, item in records.items():
        payload = item["data"]
        uid = payload["uid"]
        inactive = eid in withdrawn
        rows[uid]["auditLog"].append(dict(item, withdrawn=inactive))
        if inactive:
            continue
        if item["kind"] == "relation":
            relate(uid, payload, eid)
        elif item["kind"] in ("review", "evidence"):
            key = "reviews" if item["kind"] == "review" else "evidenceFiles"
            rows[uid][key].append(dict(payload, at=item["at"], eventId=eid))
    for uid, row in rows.items():
        # A change in a live code view never invalidates a review revision. Only durable decisions do.
        row["revision"] = token(
            [uid, row["changes"], row["auditLog"], row["relations"], row["title"], row["baseline"]]
        )
    return list(edges.values())


def propose_event(root, lib, history, kind, payload, revision, *, dry_run=False, attachment=None):
    import library

    require(kind in TYPES, "未知的复核事件")
    raw_path = confined(root, LOG)
    raw = raw_path.read_bytes() if raw_path.is_file() else None
    current = admission(root)
    require((raw_path.read_bytes() if raw_path.exists() else None) == raw, "复核文件已更新")
    rows = collect(lib, history)
    merge(root, rows, current)
    require(isinstance(payload, dict), "需要复核对象")
    staged = {}
    if kind == "evidence":
        require("file" not in payload and "sha256" not in payload, "提交内容不接受指定本机文件路径")
        if attachment is not None:
            name, data = checked_attachment(attachment)
            payload = dict(payload, file=name, sha256=digest(data)["sha256"])
            staged[name] = data
    item = parse(TYPES[kind], payload)
    uid = item.uid
    require(uid in rows and revision == rows[uid]["revision"], "编号或记录版本已变化，请重新读取详情")
    entry = dict(
        kind=kind,
        data=item.model_dump(exclude_none=True),
        at=timestamp(),
        previous=current["entries"][-1]["id"] if current["entries"] else None,
    )
    entry["id"] = token(entry)
    updated = dict(schema=1, entries=current["entries"] + [entry])
    changes, stats = library.plan(root, lib, history, log=updated, staged=staged)
    if not dry_run:
        for name, blob in staged.items():
            p = confined(root, name)
            if p.exists():
                require(p.read_bytes() == blob, "已有证据摘要不符")
            else:
                library.write_bytes(root, name, blob, None)
        library.write_bytes(root, LOG, json_bytes(updated), raw)
        library.apply_updates(root, changes)
    return {"uid": uid, "eventId": entry["id"], "dryRun": dry_run, "action": kind}


def checked_attachment(path):
    """Local maintainer explicitly chose the file. Never expose this argument over MCP."""
    raw = safe_input(path, 10_000_000)
    ext = path.suffix.lower().lstrip(".")
    if ext == "jpeg":
        ext = "jpg"
    require(ext in ("png", "jpg", "webp", "txt", "json"), "证据仅支持脱敏 PNG、JPEG、WebP、TXT 或 JSON")
    if ext in ("txt", "json"):
        check_text(raw.decode("utf-8-sig"))
        if ext == "json":
            check_text(decode(raw))
    else:
        signatures = {"png": b"\x89PNG\r\n\x1a\n", "jpg": b"\xff\xd8\xff", "webp": b"RIFF"}
        require(raw.startswith(signatures[ext]) and (ext != "webp" or raw[8:12] == b"WEBP"), "附件格式不符")
        require(
            b"Exif\x00" not in raw and b"eXIf" not in raw and b"EXIF" not in raw,
            "请先移除图片中的 EXIF 私有信息",
        )
        from PIL import Image
        import io

        with Image.open(io.BytesIO(raw)) as im:
            require(
                im.format.lower().replace("jpeg", "jpg") == ext
                and im.width * im.height <= 24_000_000
                and getattr(im, "n_frames", 1) == 1,
                "仅支持单张、2400 万像素以内的证据图片",
            )
            im.verify()
    return "_evidence/" + digest(raw)["sha256"] + "." + ext, raw


def pending(root, key):
    require(isinstance(key, str) and KEY.fullmatch(key), "批次编号非法")
    return confined(root, "_inbox/" + key + ".json")


def read_pending(root, key):
    obj = decode(safe_input(pending(root, key), MAX_BYTES + 1024))
    require(
        set(obj) == {"report", "digest", "receivedAt", "version"} and obj["version"] == 1, "待审文件结构异常"
    )
    report = parse_report(obj["report"])
    require(report.batch == key and token(obj["report"]) == obj["digest"], "待审内容与摘要或批次不符")
    parse_date(obj["receivedAt"])
    return obj


def decision_file(root, key):
    pending(root, key)
    return confined(root, "_inbox/decisions/" + key + ".json")


class Decision(Record):
    batch: str
    at: Label
    action: Literal["imported", "rejected"]
    digest: Hash
    reason: Text | None = None
    reviewer: Label | None = None
    recovered: bool = False


def save_decision(root, key, expected, reviewer, *, reject=None, recovered=False):
    import library

    value = Decision(
        batch=key,
        at=timestamp(),
        action="rejected" if reject is not None else "imported",
        digest=expected,
        reason=reject,
        reviewer=reviewer,
        recovered=recovered,
    )
    dest = decision_file(root, key)
    library.write_bytes(
        root, dest.relative_to(root).as_posix(), json_bytes(value.model_dump(exclude_none=True)), None
    )


def state(root, lib, key, obj):
    marker = decision_file(root, key)
    decision = None
    if marker.exists():
        decision = parse(Decision, read_json(marker))
        parse_date(decision.at)
        require(decision.batch == key and decision.digest == obj["digest"], "审批回执与提交不符")
    if key in lib:
        rec, files = lib[key]
        require(
            rec["parser"] == "review-v1" and token(decode(files["report.json"])) == obj["digest"],
            "同名批次与待审内容冲突",
        )
        require(not decision or decision.action == "imported", "正式批次已有退回记录")
        return "imported"
    if decision:
        require(
            decision.action == "rejected" and decision.reason, "已有审批记录但缺少正式批次，请按恢复说明核对"
        )
        return "rejected"
    return "pending"


def inbox(root, lib, include_closed=False):
    folder = confined(root, "_inbox")
    result = []
    for file in sorted(folder.glob("*.json"), reverse=True):
        obj = read_pending(root, file.stem)
        status = state(root, lib, file.stem, obj)
        if include_closed or status == "pending":
            result.append(
                dict(
                    batch=file.stem,
                    title=obj["report"]["title"],
                    status=status,
                    digest=obj["digest"],
                    receivedAt=obj["receivedAt"],
                    count=len(obj["report"]["findings"]),
                )
            )
    return result


def prepare(root, lib, history, report):
    import library

    rec, files = package(report)
    validate_payload(rec, files)
    key = report.batch
    require(
        key not in lib and not confined(root, location(rec)).exists(), "批次已存在，请用新编号并关联原批次"
    )
    require(all(k in lib for k in report.related), "关联批次不存在")
    projected = dict(lib)
    projected[key] = (dict(rec, files={f: digest(content) for f, content in files.items()}), files)
    updates, stats = library.plan(root, projected, history)
    return rec, files, updates


def examine(root, lib, history, report):
    rec, files, updates = prepare(root, lib, history, report.model_copy(update={"example": False}))
    seen = collect(lib, history)
    from locations import attach
    from indexing import find_candidates

    attach(root, lib, seen)
    duplicates = []
    warnings = []
    for f in report.findings:
        same = find_candidates(f, seen)
        if same:
            duplicates.append(dict(id=f.id, candidates=same))
        if any(x.source == "reported" for x in f.locations):
            warnings.append(f"{f.id} 的位置为作者申报，未核对内容摘要")
    if not report.baseline.commit:
        warnings.append("没有可核对的 Git 提交")
    if report.example:
        warnings.append("模板仅用于预检，正式提交需更换示例内容和编号")
    return dict(
        valid=True,
        batch=report.batch,
        findings=len(report.findings),
        profile=report.profile,
        destination=location(rec),
        duplicates=duplicates,
        warnings=warnings[:40],
    )


def submit(root, lib, history, value, *, validate_only=False):
    import library

    if isinstance(value, (bytes, str)):
        value = decode(value)
    report = parse_report(value, example=validate_only)
    value = report.model_dump(mode="json", exclude_unset=True)
    key = report.batch
    target = pending(root, key)
    digest_ = token(value)
    if target.exists():
        obj = read_pending(root, key)
        require(obj["digest"] == digest_, "同一编号的提交内容不同，拒绝覆盖")
        return dict(batch=key, digest=digest_, status=state(root, lib, key, obj), existing=True, valid=True)
    result = examine(root, lib, history, report)
    result["digest"] = digest_
    if validate_only:
        result["status"] = "checked"
        return result
    folder = target.parent
    if folder.exists():
        require(len(inbox(root, lib)) < 100, "待审核批次已满，请先处理队列")
    data = dict(version=1, receivedAt=timestamp(), digest=digest_, report=value)
    blob = canonical(data)
    require(len(blob) <= MAX_BYTES, "提交封装后超过 2 MB，请拆分批次")
    library.write_bytes(root, target.relative_to(root).as_posix(), blob, None)
    return dict(result, status="pending", existing=False)


def decide(root, lib, history, key, expected, *, reject=None, dry_run=False, reviewer=None):
    import library

    obj = read_pending(root, key)
    require(obj["digest"] == expected, "审批的摘要与当前内容不同，拒绝处理")
    status = state(root, lib, key, obj)
    if status == "imported" and reject is None:
        # A crash after registration can leave only the derived views incomplete.
        changes, _ = library.plan(root, lib, history)
        if not dry_run:
            if not decision_file(root, key).exists():
                save_decision(root, key, expected, reviewer, recovered=True)
            library.apply_updates(root, changes)
        return dict(batch=key, status=status, existing=True, dryRun=dry_run, recovered=len(changes))
    require(status == "pending", "只能处理待审报告")
    if reject is not None:
        require(isinstance(reject, str) and 0 < len(reject.strip()) <= 1200, "退回需要填写原因")
        check_text(reject)
        if not dry_run:
            require(read_pending(root, key) == obj, "退回期间报告发生变化")
            save_decision(root, key, expected, reviewer, reject=reject)
        return dict(batch=key, status="rejected" if not dry_run else "checked", dryRun=dry_run)
    rec, files, changes = prepare(root, lib, history, parse_report(obj["report"]))
    require(read_pending(root, key) == obj, "审批期间报告发生变化")
    if not dry_run:
        add_batch(root, rec, files)
        save_decision(root, key, expected, reviewer)
        library.apply_updates(root, changes)
    return dict(
        batch=key,
        status="checked" if dry_run else "imported",
        dryRun=dry_run,
        destination=location(rec),
        findings=rec["expected"],
    )


def inspect_store(root, lib):
    """Verify the auxiliary inbox and evidence store separately from article rendering."""
    from archive_store import unlinked
    from collections import Counter

    queue = inbox(root, lib, True)
    decisions = {r["batch"] for r in queue if r["status"] in ("imported", "rejected")}
    enrolled = {key for key, (rec, _) in lib.items() if rec["parser"] == "review-v1"}
    require(
        enrolled == {r["batch"] for r in queue if r["status"] == "imported"},
        "标准批次与收件记录不一致，请查明来源",
    )
    folder = confined(root, "_inbox/decisions")
    files = set()
    if folder.is_dir():
        for marker in folder.glob("*.json"):
            unlinked(marker)
            files.add(marker.stem)
    require(decisions == files, "存在缺失或无匹配的审批回执")
    proof = {
        r["data"]["file"]
        for r in admission(root)["entries"]
        if r["kind"] == "evidence" and r["data"].get("file")
    }
    evidence = confined(root, "_evidence")
    actual = set()
    if evidence.is_dir():
        for p in evidence.iterdir():
            unlinked(p)
            require(p.is_file(), "证据目录中存在未知子目录")
            actual.add("_evidence/" + p.name)
    require(proof == actual, "有证据文件未登记或缺失，请查明来源并妥善保留")
    return {"queue": dict(Counter(r["status"] for r in queue)), "attachments": len(proof)}
